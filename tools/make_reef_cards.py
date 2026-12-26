"""Draws each reef of the oceanarium as it is seen from in front, from the very bodies of tools/families/public_sea.py, into objects/textures for `card`, for the medium and the far view: card_reef_1.png to
card_reef_3.png, in the colours of its corals, without the rock they stand on. Usage: python3 tools/make_reef_cards.py"""
import json, os
import numpy as np
from PIL import Image, ImageDraw
from make_gilt_cards import HERE, OUT, faces
import public_sea as S

FINE, DENSE = 3, 200  # points drawn for one kept, points to a metre
RGB = {q[0]: [int(q[2][k:k + 2], 16) for k in (1, 3, 5)] for q in json.load(open(os.path.join(HERE, "materials", "public_world.json"), encoding="utf-8"))["materials"]}

if __name__ == "__main__":
    x0, x1, y0, y1 = S.CARD_REEF  # (the grooves of a brain coral are too fine for the picture: their dark goes into its colour)
    wide, high = round((x1 - x0) * DENSE), round((y1 - y0) * DENSE)
    for k, parts in enumerate(S.REEFS):
        im = Image.new("RGBA", (wide * FINE, high * FINE), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        todo = [(f, [c * (0.72 if p["material"] in ("coral_orange", "coral_moss") else 1) for c in RGB[p["material"]]]) for p in S.flat_list(parts) if p["material"].startswith("coral_") for f in faces(p)]
        for (corners, light), rgb in sorted(todo, key=lambda f: f[0][0][:, 2].mean()):
            d.polygon([((x - x0) * DENSE * FINE, (y1 - y) * DENSE * FINE) for x, y, _ in corners], fill=tuple(int(min(255, c * light)) for c in rgb) + (255,))
        a = np.asarray(im, float)
        a[..., :3] *= a[..., 3:] / 255
        a = a.reshape(high, FINE, wide, FINE, 4).mean((1, 3))
        rgb, alpha = a[..., :3] / np.maximum(a[..., 3:] / 255, 1e-3), a[..., 3]
        for _ in range(3):  # each arm a point or so fuller, in its own colour, so that it holds when it is small
            for s in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                near, tone = np.roll(alpha, s, (0, 1)), np.roll(rgb, s, (0, 1))
                rgb, alpha = np.where((near > alpha)[..., None], tone, rgb), np.maximum(alpha, near)
        Image.fromarray(np.uint8(np.clip(np.dstack([rgb, alpha]), 0, 255))).save(os.path.join(OUT, f"card_reef_{k + 1}.png"), optimize=True)
