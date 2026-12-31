"""Eight old paintings on gold for a wall of icons, cut from photographs of the Cleveland Museum of Art (CC0). The photographs lie in sheets/work/icons/<number of the work>.jpg (git does not keep them).
Usage: python3 tools/make_icons.py"""
import os

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEPT, OUT = os.path.join(ROOT, "sheets", "work", "icons"), os.path.join(ROOT, "objects", "textures")
WIDE, HIGH = 512, 768
# the work, and where the piece begins: left, top, and how wide it is, in shares of the photograph
PIECES = [("142475", 0.02, 0.012, 0.96), ("142473", 0.045, 0.05, 0.93), ("142474", 0.085, 0.522, 0.40), ("168322", 0.075, 0.035, 0.845), ("142474", 0.47, 0.522, 0.45), ("142475", 0.03, 0.535, 0.47), ("129219", 0.03, 0.02, 0.95), ("142475", 0.50, 0.535, 0.47)]


def gold_corners(p):
    """The grey wall behind a panel with cut corners becomes the gold beside it."""
    from scipy import ndimage as nd
    a = np.asarray(p, np.float32)
    grey = (a.max(-1) - a.min(-1) < 26) & (a.mean(-1) > 60)
    named, _ = nd.label(nd.binary_closing(grey, iterations=2))
    rim = {n for y in (slice(0, 24), slice(-24, None)) for x in (slice(0, 24), slice(-24, None)) for n in np.unique(named[y, x])} - {0}
    wall = nd.binary_dilation(np.isin(named, list(rim)), iterations=6) if rim else np.zeros(a.shape[:2], bool)
    if wall.any():
        at = nd.distance_transform_edt(wall, return_distances=False, return_indices=True)
        soft = nd.gaussian_filter(a[tuple(at)], (3, 3, 0))
        a[wall] = soft[wall]
    return Image.fromarray(a.astype(np.uint8))


for k, (work, x, y, wide) in enumerate(PIECES):
    im = Image.open(os.path.join(KEPT, work + ".jpg")).convert("RGB")
    w, h = im.size
    x0, y0, w0 = x * w, y * h, wide * w
    p = im.crop((round(x0), round(y0), round(x0 + w0), round(min(y0 + w0 * HIGH / WIDE, h)))).resize((WIDE, HIGH), Image.LANCZOS)
    gold_corners(p).quantize(256, method=Image.Quantize.MAXCOVERAGE, dither=Image.Dither.FLOYDSTEINBERG).convert("RGB").quantize(256).save(os.path.join(OUT, f"card_icon_{k + 1}.png"), optimize=True)
    print(f"card_icon_{k + 1}", os.path.getsize(os.path.join(OUT, f"card_icon_{k + 1}.png")) // 1024, "KB")
