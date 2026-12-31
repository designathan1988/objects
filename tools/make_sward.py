"""Draws a lawn as slices for flat `shell`s one above the other: card_sward_1.png to card_sward_4.png, what a saw would show at 16, 38, 62 and 86 hundredths of the height of the same fifteen thousand blades.
Laid at those heights they stand as thick as real grass does, for two triangles a slice. The picture covers 60 cm and goes on without a seam.
From nothing but numbers. Neutral grey whose mean is 0.5 in linear light, the outline in the alpha. Usage: python3 tools/make_sward.py"""
import os
import numpy as np
from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "objects", "textures")
SIDE, FINE, BLADES, TALL = 1024, 2, 15000, 0.07 / 0.6 * 1024  # dots to a side, how much finer it is drawn, blades, and the height of the grass in dots
r = np.random.default_rng(12)
base, way = r.random((BLADES, 2)) * SIDE, r.random(BLADES) * 2 * np.pi
high, lean, wide, tint = 1 - 0.55 * r.random(BLADES) ** 1.6, TALL * (0.25 + 0.95 * r.random(BLADES)), 2.6 + 1.6 * r.random(BLADES), 0.62 + 0.72 * r.random(BLADES)
srgb = lambda c: np.where(c <= 0.0031308, c * 12.92, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - 0.055)

for n, z in enumerate((0.16, 0.38, 0.62, 0.86), 1):
    n_ = SIDE * FINE
    ink, cover = Image.new("L", (n_, n_), 0), Image.new("L", (n_, n_), 0)
    a, b = ImageDraw.Draw(ink), ImageDraw.Draw(cover)
    for k in np.argsort(high):
        if high[k] <= z:
            continue
        at = lambda t: base[k] + lean[k] * (max(0, min(t, high[k])) / high[k]) ** 1.7 * np.array([np.cos(way[k]), np.sin(way[k])])
        line = [at(z + t) for t in (-0.2, -0.07, 0.06, 0.2)]
        turn_ = 0.5 * (r.random() - 0.5) * lean[k] * np.array([-np.sin(way[k]), np.cos(way[k])])
        line = [q + turn_ * t for q, t in zip(line, (0, 0.2, 0.55, 1))]
        w = max(1, round(FINE * wide[k] * (1 - 0.75 * (z / high[k]) ** 2)))
        light = int(255 * min(1, (0.16 + 0.72 * z) * tint[k]))
        for dx in (-SIDE, 0, SIDE):
            for dy in (-SIDE, 0, SIDE):
                l = [((q[0] + dx) * FINE, (q[1] + dy) * FINE) for q in line]
                if max(q[0] for q in l) < -9 or min(q[0] for q in l) > n_ + 9 or max(q[1] for q in l) < -9 or min(q[1] for q in l) > n_ + 9:
                    continue
                for j in range(3):  # thinner and lighter towards the tip
                    v = max(1, round(w * (1.15 - 0.3 * j)))
                    a.line(l[j:j + 2], fill=min(255, int(light * (0.82 + 0.18 * j))), width=v); b.line(l[j:j + 2], fill=255, width=v)
    ink, cover = [np.asarray(q, float).reshape(SIDE, FINE, SIDE, FINE).mean((1, 3)) / 255 for q in (ink, cover)]
    c = np.where(cover > 0.02, ink / np.maximum(cover, 0.02), 0.5 * (0.16 + 0.72 * z))
    Image.fromarray(np.uint8(np.clip(np.dstack([srgb(c * 0.95)] * 3 + [np.clip(cover * 1.25, 0, 1)]), 0, 1) * 255 + 0.5), "RGBA").save(os.path.join(OUT, f"card_sward_{n}.png"), optimize=True)
    print(f"card_sward_{n} covers {(cover > 0.4).mean():.2f}")
