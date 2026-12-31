"""Popcorn seen from above, close together: popcorn_colour, _normal and _orm (30 cm to a side, without a seam). Every one is a bunch of little domes round a yellow heart; the light between them is worked out from their height.
From nothing but numbers. Usage: python3 tools/make_popcorn_texture.py"""
import os
import numpy as np
from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "objects", "textures")
SIDE, MANY = 1024, 620
r = np.random.default_rng(8)
high, own, heart = np.zeros((SIDE, SIDE)), np.zeros((SIDE, SIDE)), np.zeros((SIDE, SIDE))
px = SIDE / 0.30  # dots to a metre
for k in range(MANY):
    x, y, up, tint = *(r.random(2) * SIDE), 0.010 * r.random(), r.random()
    lobes = r.integers(4, 8); turn = r.random() * 7
    for j in range(lobes + 1):
        a = turn + j * 2 * np.pi / lobes + 0.4 * r.random()
        far = 0 if j == lobes else (0.0055 + 0.003 * r.random()) * px
        wide = (0.0062 if j == lobes else 0.0048 + 0.0028 * r.random()) * px
        cx, cy = x + far * np.cos(a), y + far * np.sin(a)
        n = int(wide) + 2
        ix, iy = np.arange(int(cx) - n, int(cx) + n + 1), np.arange(int(cy) - n, int(cy) + n + 1)
        d = np.hypot(ix[None] - cx, iy[:, None] - cy) / wide
        z = np.where(d < 1, up * px + wide * np.sqrt(np.maximum(0, 1 - d * d)) + (0.0012 * px if j == lobes else 0), 0)
        spot = np.ix_(iy % SIDE, ix % SIDE); over = z > high[spot]
        high[spot] = np.where(over, z, high[spot]); own[spot] = np.where(over, tint, own[spot]); heart[spot] = np.where(over, np.clip(1.15 - d, 0, 1) if j == lobes and tint > 0.45 else 0, heart[spot])


def soft(v, n):
    f = np.fft.fft2(v); q = np.fft.fftfreq(SIDE) ** 2
    return np.real(np.fft.ifft2(f * np.exp(-2 * (np.pi * n) ** 2 * (q[:, None] + q[None]))))


fine = soft(high, 1.2)
shade = np.clip(1 - 0.075 * np.maximum(0, soft(high, 9) - high) - 0.035 * np.maximum(0, soft(high, 26) - high), 0.18, 1)
gx, gy = (np.roll(fine, -1, 1) - np.roll(fine, 1, 1)) / 2, (np.roll(fine, -1, 0) - np.roll(fine, 1, 0)) / 2
normal = np.dstack([-gx, gy, np.ones_like(gx) * 1.1]); normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
white, straw = np.array([250, 244, 226]) / 255, np.array([232, 178, 84]) / 255
colour = (white * (0.90 + 0.10 * own[..., None]) * (1 - 0.75 * heart[..., None]) + straw * 0.75 * heart[..., None]) * (0.45 + 0.55 * shade[..., None])
save = lambda v, n: Image.fromarray(np.uint8(np.clip(v, 0, 1) * 255 + 0.5)).save(os.path.join(OUT, f"popcorn_{n}.jpg"), quality=90)
save(colour, "colour"); save(normal / 2 + 0.5, "normal"); save(np.dstack([shade, np.full_like(shade, 0.82), np.zeros_like(shade)]), "orm")
print(f"popcorn covers {(high > 0).mean():.2f}")
