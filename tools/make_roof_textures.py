"""Pictures for roofs, drawn here from nothing. Usage: python3 tools/make_roof_textures.py      writes tile_joints_{colour,normal,orm}.jpg into objects/textures
tile_joints: a row of half-round tiles laid one on the other. u runs up the slope, five tiles to a picture (tile_m 1.35 gives courses of 27 cm); each tile begins at its lower end
with a small lip, sinks a little towards its upper end, and is there in the shade of the lip of the next one. The joints wander by a finger's breadth from row to row, as laid by hand,
and no two tiles have quite the same tone. Neutral: mean 0.5 in linear light; seamless both ways."""
import os

import numpy as np
from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "objects", "textures")
SIZE, TILES, METRES = 1024, 5, 1.35
srgb = lambda a: np.where(a <= 0.0031308, a * 12.92, 1.055 * np.maximum(a, 0) ** (1 / 2.4) - 0.055)


def noise(rng, cells_v, cells_u):
    """Soft noise that closes on itself both ways, -1 to 1."""
    grid = rng.uniform(-1, 1, (cells_v, cells_u))
    v, u = np.arange(SIZE) / SIZE * cells_v, np.arange(SIZE) / SIZE * cells_u
    v0, u0 = v.astype(int), u.astype(int)
    ease = lambda t: t * t * (3 - 2 * t)
    fv, fu = ease(v - v0)[:, None], ease(u - u0)[None, :]
    at = lambda dv, du: grid[np.ix_((v0 + dv) % cells_v, (u0 + du) % cells_u)]
    return (at(0, 0) * (1 - fu) + at(0, 1) * fu) * (1 - fv) + (at(1, 0) * (1 - fu) + at(1, 1) * fu) * fv


def main():
    rng = np.random.default_rng(27)
    v, u = np.meshgrid(np.arange(SIZE) / SIZE, np.arange(SIZE) / SIZE, indexing="ij")
    wander = 0.045 * np.sin(2 * np.pi * (3 * v + 0.13)) + 0.02 * np.sin(2 * np.pi * (5 * v + 0.6)) + 0.006 * np.sin(2 * np.pi * (8 * v + 0.35))  # shares of a tile
    place = u * TILES + wander
    tile, s = np.floor(place).astype(int) % TILES, place % 1
    smooth = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
    lip = smooth(0, 0.018, s) * (1 - smooth(0.05, 0.1, s))
    height = 0.62 * (1 - s) * smooth(0, 0.012, s) + 0.38 * lip  # in shares of the lip
    fine = 0.5 * noise(rng, 96, 96) + 0.5 * noise(rng, 220, 220)
    height = height + 0.018 * fine
    shade = smooth(0.93, 0.995, s)
    # tone: each tile its own, in broad bands across the rows; stains that run down; a paler worn lip; the joint dark
    bands = rng.uniform(-1, 1, (9, TILES))
    soft = noise(rng, 14, 6)
    tone = 1 + 0.13 * bands[(v * 9).astype(int) % 9, tile] * (0.6 + 0.4 * np.cos(2 * np.pi * (v * 9 % 1 - 0.5))) + 0.10 * soft + 0.07 * noise(rng, 40, 12) + 0.05 * fine
    tone = tone * (1 + 0.16 * lip) * (1 - 0.62 * shade)
    tone = np.clip(tone * 0.5 / tone.mean(), 0.02, 0.98)
    pixel = METRES / SIZE
    deep = 0.011 / (2 * pixel)
    dx, dy = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * deep, (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * deep
    n = np.dstack([-dx, dy, np.ones_like(height)])
    n = n / np.linalg.norm(n, axis=2, keepdims=True) * 0.5 + 0.5
    ao = 1 - 0.65 * shade
    rough = 0.5 + 0.06 * soft + 0.05 * fine - 0.05 * lip
    rough = rough * 0.5 / rough.mean()
    for tag, a in (("colour", np.repeat(srgb(tone)[:, :, None], 3, 2)), ("normal", n), ("orm", np.dstack([ao, rough, np.ones_like(rough)]))):
        Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255 + 0.5)).save(os.path.join(OUT, f"tile_joints_{tag}.jpg"), quality=90)
    print(f"tile_joints: mean {tone.mean():.3f} in linear light")


if __name__ == "__main__":
    main()
