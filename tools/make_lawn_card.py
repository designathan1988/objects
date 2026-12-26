"""Draws a strip of lawn for `card` into objects/textures: card_lawn.png, blades of grass close together, darker at their foot, lower and thinner towards both ends, so that no end is seen.
From nothing but numbers. Neutral grey whose mean is 0.5 in linear light, the outline in the alpha. Usage: python3 tools/make_lawn_card.py"""
import os
import numpy as np
from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "objects", "textures")
W, H, FINE = 1024, 256, 3
lin = lambda s: np.where(s <= 0.04045, s / 12.92, ((s + 0.055) / 1.055) ** 2.4)
srgb = lambda l: np.where(l <= 0.0031308, l * 12.92, 1.055 * np.clip(l, 0, None) ** (1 / 2.4) - 0.055)


def blade(d, r, x, tall, lean, wide, tone):
    """One blade from its foot at x: it bends over as it rises and ends in a point; a lighter half along its fold."""
    t = np.linspace(0, 1, 9)
    cx, cy = x + lean * t ** 1.9, H - tall * (t - 0.18 * abs(lean) / tall * t ** 3)
    half = wide / 2 * (1 - t ** 2.2) + 0.25
    for off in (0,):
        for sides, shade in (((-1, 1), tone), ((0, 1), tone * 1.13)):
            left, right = [[((cx[k] + s * half[k] + off) * FINE, cy[k] * FINE) for k in range(9)] for s in sides]
            for k in range(8):  # darker at the foot, where the others stand in its light
                g = int(np.clip(shade * (0.52 + 0.48 * min(1, t[k] * tall / 95)), 0, 255))
                d.polygon([left[k], right[k], right[k + 1], left[k + 1]], fill=(g, g, g, 255))


im = Image.new("RGBA", (W * FINE, H * FINE), (120, 120, 120, 0))
d, r = ImageDraw.Draw(im), np.random.default_rng(12)
for row, (many, low, high) in enumerate(((190, 120, 245), (230, 90, 200), (240, 60, 150), (200, 35, 100))):  # the tallest behind
    for x in (np.arange(many) + r.uniform(-0.6, 0.6, many)) * W / many:
        end = min(x, W - x) / W / 0.2  # 0 at the ends of the strip, 1 from a fifth of its length on
        if end < 0.02 or r.uniform() > 0.35 + end: continue
        tall = r.uniform(low, high) * min(1, 0.3 + 0.7 * end)
        blade(d, r, x, tall, r.normal(0, 0.30) * tall, r.uniform(6, 11), r.uniform(150, 232) * (0.9 + 0.035 * row))
a = np.asarray(im.resize((W, H), Image.BOX), float) / 255
alpha, c = a[..., 3], lin(a[..., 0])
c = c * 0.5 / c[alpha > 0.5].mean()
Image.fromarray(np.uint8(np.clip(np.dstack([srgb(c)] * 3 + [alpha]), 0, 1) * 255 + 0.5), "RGBA").save(os.path.join(OUT, "card_lawn.png"), optimize=True)
print(f"card_lawn covers {(alpha > 0.5).mean():.2f}")
