"""Patterned floors out of the wood pictures already here: herringbone, squares and end boards that close on themselves.
Usage: python tools/make_parquet.py"""
import os
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = os.path.join(ROOT, "objects", "textures")
S = 1024
rng = np.random.default_rng(5)
lin = lambda s: np.where(s <= 0.04045, s / 12.92, ((s + 0.055) / 1.055) ** 2.4)
srgb = lambda l: np.where(l <= 0.0031308, l * 12.92, 1.055 * np.clip(l, 0, None) ** (1 / 2.4) - 0.055)
wood = lin(np.asarray(Image.open(os.path.join(T, "wood_oak_colour.jpg")).convert("RGB"), np.float32) / 255)


def save(name, c, edge):
    """`edge`: how far each point is from its board's edge, 0 at the joint and 1 on the board."""
    c = c * (0.35 + 0.65 * edge[..., None])
    c = np.clip(c * 0.5 / c.mean((0, 1)), 0, 1)
    gy, gx = np.gradient(edge)
    n = np.dstack([-gx * 1.6, gy * 1.6, np.ones_like(edge)])
    n = n / np.linalg.norm(n, axis=2, keepdims=True) * 0.5 + 0.5
    orm = np.dstack([0.55 + 0.45 * edge, np.clip(0.62 - 0.12 * edge, 0, 1), np.ones_like(edge)])
    for tag, a in (("colour", srgb(c)), ("normal", n), ("orm", orm)):
        Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255 + 0.5)).save(os.path.join(T, f"{name}_{tag}.jpg"), quality=90, subsampling=0 if tag != "orm" else 2, optimize=True)
    print(name)


def boards(label, u, v, long, wide):
    """Every board takes its own cut of the wood; u runs along it, v across, in points of the picture."""
    k = label.astype(np.int64)
    r = np.random.default_rng(9).random((k.max() + 1, 3))
    x = (u * 1.0 + r[k, 0] * S).astype(np.int64) % S
    y = (v * 1.0 + r[k, 1] * S).astype(np.int64) % S
    c = wood[y, x] * (0.80 + 0.4 * r[k, 2])[..., None]
    edge = np.clip(np.minimum(np.minimum(u, long - 1 - u), np.minimum(v, wide - 1 - v)) / 2.2, 0, 1)
    return c, edge


y, x = np.mgrid[0:S, 0:S]
W = S // 16  # herringbone: boards of 4 by 1, square to the picture, 16 widths across; it closes every 8 widths
i, j = x // W, y // W
level = (i + j) % 8 < 4  # a board that lies, or one that stands
# a lying board covers (i..i+3) along a row; its first cell is where (i + j) % 8 == 0 going back
back = (i + j) % 8
start_i = np.where(level, i - back, i)
start_j = np.where(level, j, j - (back - 4))
u = np.where(level, x - start_i * W, y - start_j * W)
v = np.where(level, y - j * W, x - i * W)
label = np.where(level, (start_i % 16) * 16 + start_j % 16, 256 + (start_i % 16) * 16 + start_j % 16)
c, e = boards(label, u, v, 4 * W, W)
save("parquet_herringbone", c, e)

Q, N = S // 4, 5  # squares of five strips, turned one after the other
i, j = x // Q, y // Q
lies = (i + j) % 2 == 0
strip = Q / N
a, b = np.where(lies, x % Q, y % Q), np.where(lies, y % Q, x % Q)
k = np.minimum((b / strip).astype(int), N - 1)
c, e = boards((i * 4 + j) * N + k, a, b - k * strip, Q, strip)
save("parquet_squares", c, e)
