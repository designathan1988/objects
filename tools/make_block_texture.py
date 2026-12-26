"""The concrete block of 39 x 19 cm (ABNT NBR 6136: module of 40 x 20 cm, joint of 1 cm), drawn here from nothing: `block_39x19`, 1024 x 1024 for 1.60 m, four
blocks by eight courses in half bond. The older `block` picture has stones three times as long as high, which no concrete block is.
Usage: python3 tools/make_block_texture.py"""
import os
import numpy as np
from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "objects", "textures")
N, PX = 1024, 640  # points, points to a metre
rng = np.random.default_rng(39)
srgb = lambda a: np.where(a <= 0.0031308, a * 12.92, 1.055 * np.maximum(a, 0) ** (1 / 2.4) - 0.055)


def small(n):
    """Smooth noise of mean nought that repeats at the edges, n lumps across."""
    a = np.float32(np.tile(rng.random((n, n)), (3, 3)))
    return np.asarray(Image.fromarray(a).resize((N * 3, N * 3), Image.BICUBIC))[N:2 * N, N:2 * N] - 0.5


y, x = np.mgrid[0:N, 0:N] + 0.5
row = np.floor(y / 128).astype(int)
u = (x + (row % 2) * 128) % N
col = np.floor(u / 256).astype(int)
du, dv = u - col * 256, y - row * 128
near = np.minimum(np.minimum(du, 256 - du), np.minimum(dv, 128 - dv)) + small(90) * 1.6 + small(256) * 0.8  # how far from the middle of the joint, with a worn edge
stone = np.clip((near - 3.2) / 2.2, 0, 1)  # 0 in the joint, 1 on the block
tone = rng.normal(0, 0.055, (8, 4))[row, col]
grit, pores = small(512), small(500)
hole = np.clip((pores - 0.36) * 8, 0, 1) * stone  # open pores of a pressed block
face = 0.5 * (1 + tone + small(5) * 0.10 + small(17) * 0.08 + small(80) * 0.07 + grit * 0.2) * (1 - 0.32 * hole)
joint = 0.5 * (0.80 + small(40) * 0.12 + grit * 0.10)
c = joint * (1 - stone) + face * stone
warm = np.dstack([np.ones((N, N)) * k for k in (1.012, 1.0, 0.985)])
c = c[..., None] * warm
c = np.clip(c / c.mean((0, 1)) * 0.5, 0, 1)
h = stone * 3.4 + small(80) * 0.7 + grit * 0.9 * stone - hole * 1.6 + small(9) * 1.2
dx, dy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.34, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.34
v = np.dstack([-dx, dy, np.ones_like(h)])
normal = v / np.linalg.norm(v, axis=2, keepdims=True) * 0.5 + 0.5
ao = np.clip(0.62 + 0.38 * np.clip((near - 2.5) / 6, 0, 1) - 0.25 * hole, 0, 1)
rough = np.full((N, N), 0.5) + grit * 0.04
for tag, a, q, s in (("colour", srgb(c), 90, 0), ("normal", normal, 92, 0), ("orm", np.dstack([ao, rough, np.ones_like(rough)]), 88, 2)):
    Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255 + 0.5)).save(os.path.join(OUT, f"block_39x19_{tag}.jpg"), quality=q, subsampling=s, optimize=True)
print("block_39x19", np.round(c.mean((0, 1)), 3))
