"""Fallen leaves seen from above, several deep: litter_leaves_colour, _normal and _orm (60 cm to a side, without a seam). Each is an ovate blade with a midrib, side veins and a curl of its own; those below lie in the shade of those above.
From nothing but numbers. Usage: python3 tools/make_leaf_litter.py"""
import os
import numpy as np
from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "objects", "textures")
SIDE, MANY = 1024, 900
TONES = np.array([[96, 58, 34], [128, 78, 42], [156, 104, 52], [178, 128, 66], [112, 74, 48], [82, 52, 36], [150, 86, 40], [166, 140, 84]]) / 255
r = np.random.default_rng(21)
high, colour, layer = np.zeros((SIDE, SIDE)), np.tile(np.array([0.13, 0.09, 0.06]), (SIDE, SIDE, 1)), np.zeros((SIDE, SIDE))
px = SIDE / 0.60
for k in range(MANY):
    long, wide = (0.055 + 0.05 * r.random()) * px / 2, 0
    wide = long * (0.42 + 0.2 * r.random())
    cx, cy, a = r.random() * SIDE, r.random() * SIDE, r.random() * 2 * np.pi
    n = int(long * 1.2) + 2
    ix, iy = np.arange(int(cx) - n, int(cx) + n + 1), np.arange(int(cy) - n, int(cy) + n + 1)
    x, y = ix[None] - cx, iy[:, None] - cy
    u, v = (x * np.cos(a) + y * np.sin(a)) / long, (-x * np.sin(a) + y * np.cos(a)) / wide
    v = v + 0.25 * (r.random() - 0.5) * (u * u - 0.3)  # none is quite straight
    edge = np.where(np.abs(u) < 1, (1 - np.abs(u) ** 2.2) ** 0.8 * (1 - 0.35 * u), 0)
    inside = (np.abs(v) < edge) | ((u < -0.92) & (u > -1.18) & (np.abs(v) < 0.045))
    curl, tip = 5 * r.random(), 9 * (r.random() - 0.3)
    vein = np.minimum(1, np.abs(v) * wide / 1.6)
    side = np.abs(((u * 7 - np.abs(v) * 1.8) % 1) - 0.5) * 2
    z = 10 * k / MANY + 4 + curl * (v / np.maximum(edge, 0.05)) ** 2 + tip * u * u - 1.6 * (1 - vein) + 0.5 * np.clip(side * 4, 0, 1)
    spot = np.ix_(iy % SIDE, ix % SIDE)
    tone = TONES[r.integers(len(TONES))] * (0.8 + 0.4 * r.random())
    paint = tone * (0.86 + 0.14 * np.clip(side * 4, 0, 1))[..., None] * (1.18 - 0.18 * vein)[..., None] * (1 - 0.22 * np.clip((np.abs(v) / np.maximum(edge, 0.05) - 0.75) * 4, 0, 1))[..., None]
    colour[spot] = np.where(inside[..., None], paint, colour[spot]); high[spot] = np.where(inside, z, high[spot]); layer[spot] = np.where(inside, k / MANY, layer[spot])


def soft(v, n):
    f = np.fft.fft2(v); q = np.fft.fftfreq(SIDE) ** 2
    return np.real(np.fft.ifft2(f * np.exp(-2 * (np.pi * n) ** 2 * (q[:, None] + q[None]))))


shade = np.clip(1 - 0.10 * np.maximum(0, soft(high, 5) - high) - 0.05 * np.maximum(0, soft(high, 16) - high), 0.2, 1)
fine = soft(high, 0.9)
gx, gy = (np.roll(fine, -1, 1) - np.roll(fine, 1, 1)) / 2, (np.roll(fine, -1, 0) - np.roll(fine, 1, 0)) / 2
normal = np.dstack([-gx, gy, np.ones_like(gx) * 1.6]); normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
save = lambda v, n: Image.fromarray(np.uint8(np.clip(v, 0, 1) * 255 + 0.5)).save(os.path.join(OUT, f"litter_leaves_{n}.jpg"), quality=90)
save(colour * (0.35 + 0.65 * shade[..., None]) * 1.12, "colour"); save(normal / 2 + 0.5, "normal"); save(np.dstack([shade, np.full_like(shade, 0.78), np.zeros_like(shade)]), "orm")
print("litter_leaves drawn, mean colour", (colour * (0.35 + 0.65 * shade[..., None]) * 1.12).mean((0, 1)).round(3))
