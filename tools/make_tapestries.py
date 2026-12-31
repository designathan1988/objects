"""Old tapestries as cloth to hang: photographs of the Cleveland Museum of Art (CC0), cut free of their edges, with the ribs of the weave as relief. The photographs lie in sheets/work/tapestry/<number>.jpg (git does not keep them).
Usage: python3 tools/make_tapestries.py"""
import os

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEPT, OUT, SIDE = os.path.join(ROOT, "sheets", "work", "tapestry"), os.path.join(ROOT, "objects", "textures"), 1024
Image.MAX_IMAGE_PIXELS = None
# the work, and what of its photograph is kept: left, top, right, bottom, in shares
PIECES = {"garden": ("136290", 0.035, 0.035, 0.965, 0.955), "harvest": ("130167", 0.075, 0.055, 0.945, 0.925), "skating": ("130169", 0.045, 0.055, 0.955, 0.935), "music": ("136289", 0.045, 0.045, 0.955, 0.945), "flowers": ("122570", 0.36, 0.13, 0.64, 0.87)}


def tapestry(name):
    from scipy import ndimage as nd
    work, x0, y0, x1, y1 = PIECES[name]
    im = Image.open(os.path.join(KEPT, work + ".jpg")).convert("RGB")
    w, h = im.size
    cut = im.crop((round(x0 * w), round(y0 * h), round(x1 * w), round(y1 * h)))
    a = np.asarray(cut.resize((SIDE, SIDE), Image.LANCZOS), np.float32) / 255
    a = np.clip((a - 0.02) * 1.04, 0, 1)
    grey = a.mean(-1)
    y, x = np.mgrid[:SIDE, :SIDE]
    ribs = 0.5 + 0.5 * np.sin(2 * np.pi * y / 5.0)  # the warp lies under the wool as fine ribs
    high = 0.55 * ribs + 1.6 * (grey - nd.gaussian_filter(grey, 6, mode="nearest"))
    gy, gx = np.gradient(high)
    n = np.dstack([-gx * 0.5, gy * 0.5, np.ones_like(high)]); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    save = lambda end, q, quality: Image.fromarray((np.clip(q, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, f"wool_{name}_{end}.jpg"), quality=quality)
    save("colour", a, 88), save("normal", n * 0.5 + 0.5, 82), save("orm", np.dstack([0.86 + 0.14 * ribs, np.full_like(high, 0.94), np.zeros_like(high)]), 78)
    print(f"wool_{name}: {round(cut.size[0] / cut.size[1], 4)} times as wide as high")


for k in PIECES:
    tapestry(k)
