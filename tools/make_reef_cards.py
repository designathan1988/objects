"""Draws each reef of the oceanarium as it is seen from in front, from the very bodies of tools/families/public_sea.py, into objects/textures for `card`, for the medium and the far view: card_reef_1.png to
card_reef_3.png, in the colours of its corals, without the rock they stand on; and each kind of fish from the side, with the skin it wears near: card_fish_jack.png, card_fish_tuna.png, card_fish_reef.png. Usage: python3 tools/make_reef_cards.py"""
import json, os
import numpy as np
from PIL import Image, ImageDraw
from make_gilt_cards import HERE, OUT, faces
import public_sea as S

FINE, DENSE = 3, 200  # points drawn for one kept, points to a metre
RGB = {q[0]: [int(q[2][k:k + 2], 16) for k in (1, 3, 5)] for q in json.load(open(os.path.join(HERE, "materials", "public_world.json"), encoding="utf-8"))["materials"]}

if __name__ == "__main__":
    x0, x1, y0, y1 = S.CARD_REEF
    wide, high = round((x1 - x0) * DENSE), round((y1 - y0) * DENSE)
    for k, parts in enumerate(S.REEFS):
        im = Image.new("RGBA", (wide * FINE, high * FINE), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        todo = [(f, RGB[p["material"]]) for p in S.flat_list(parts) if p["material"].startswith(("coral_", "sponge_", "crust_")) and p["material"] != "coral_rust_deep" for f in faces(p, True)]
        for (corners, light), rgb in sorted(todo, key=lambda f: f[0][0][:, 2].mean()):
            d.polygon([((x - x0) * DENSE * FINE, (y1 - y) * DENSE * FINE) for x, y, _ in corners], fill=tuple(int(min(255, c * light)) for c in rgb) + (255,))
        a = np.asarray(im, float)
        a[..., :3] *= a[..., 3:] / 255
        a = a.reshape(high, FINE, wide, FINE, 4).mean((1, 3))
        a = np.pad(a, ((4, 4), (4, 4), (0, 0)))  # room at the edges: what is moved over one must not come back at the other
        rgb, alpha = a[..., :3] / np.maximum(a[..., 3:] / 255, 1e-3), a[..., 3]
        for _ in range(3):  # each arm a point or so fuller, in its own colour, so that it holds when it is small
            for s in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                near, tone = np.roll(alpha, s, (0, 1)), np.roll(rgb, s, (0, 1))
                rgb, alpha = np.where((near > alpha)[..., None], tone, rgb), np.maximum(alpha, near)
        Image.fromarray(np.uint8(np.clip(np.dstack([rgb, alpha])[4:-4, 4:-4], 0, 255))).save(os.path.join(OUT, f"card_reef_{k + 1}.png"), optimize=True)
    from make_sea_textures import GIRTH
    for kind, (_, rings, sheet) in S.KINDS.items():
        z0, z1, y0, y1 = S.CARD_FISH
        wide, high = 512, round(512 * (y1 - y0) / (z1 - z0))
        fins = Image.new("L", (wide * 3, high * 3), 0)
        ImageDraw.Draw(fins).polygon([((z - z0) / (z1 - z0) * wide * 3, (y1 - y) / (y1 - y0) * high * 3) for z, y in sheet], fill=255)
        alpha = np.asarray(fins.resize((wide, high), Image.LANCZOS), float)
        out = np.ones((high, wide, 3)) * RGB[f"fin_{kind}" if f"fin_{kind}" in RGB else f"fin_{kind}_far"]
        skin = np.asarray(Image.open(os.path.join(OUT, f"fish_{kind}_colour.jpg")).convert("RGB"), float)
        z, y = z0 + (np.arange(wide) + 0.5) / wide * (z1 - z0), y1 - (np.arange(high) + 0.5) / high * (y1 - y0)
        line = sorted(rings)
        up, down = (np.interp(z, [q[0] for q in line], [q[k] for q in line], left=0, right=0)[None, :] for k in (2, 3))
        share = np.where(y[:, None] >= 0, y[:, None] / np.maximum(up, 1e-6), y[:, None] / np.maximum(down, 1e-6))
        inside = np.abs(share) < 1
        turn = np.arcsin(np.clip(share, -1, 1)) / (2 * np.pi) * GIRTH[kind]
        n = skin.shape[0]
        seen = skin[(((1 - turn % GIRTH[kind]) % 1) * n).astype(int) % n, (np.clip(0.5 - z, 0, 0.999)[None, :] * n).astype(int) * np.ones((high, 1), int)] * (0.86 + 0.2 * np.clip(share, -1, 1))[..., None]
        out = np.where(inside[..., None], seen, out)
        Image.fromarray(np.uint8(np.clip(np.dstack([out, np.where(inside, 255, alpha)]), 0, 255))).save(os.path.join(OUT, f"card_fish_{kind}.png"), optimize=True)
