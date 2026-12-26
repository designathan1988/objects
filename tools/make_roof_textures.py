"""Pictures for roofs, drawn here from nothing. Usage: python3 tools/make_roof_textures.py      writes tile_joints, reed_face, reed_ends and palm_fibre, each _{colour,normal,orm}.jpg, into objects/textures
tile_joints: a row of half-round tiles laid one on the other. u runs up the slope, five tiles to a picture (tile_m 1.35 gives courses of 27 cm); each tile begins at its lower end
with a small lip, sinks a little towards its upper end, and is there in the shade of the lip of the next one. The joints wander by a hair, as laid by hand, and no two tiles
have quite the same tone. Neutral: mean 0.5 in linear light; seamless both ways.
reed_face: a dressed coat of water reed seen from outside (tile_m 1.2): the last 3 to 6 cm of many thousand stalks, v up the slope, each one's cut end pale and standing a little out,
the gap under it dark; faint level bands where it was beaten into place. reed_ends: the same stalks cut across, as at the eaves (tile_m 0.4): rings of pale straw, hollow, packed.
palm_fibre: the coarse black-brown fibre of the sugar palm (tile_m 1.6): strands of 10 to 28 cm hanging down the slope in tufts, their ends torn, no two rows level."""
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


def save(name, tone, height, deep, ao, rough):
    """`tone` in linear light, one number or three a point; `height` in shares, `deep` how many pixels one share is high."""
    tone = tone if tone.ndim == 3 else np.repeat(tone[:, :, None], 3, 2)
    tone = np.clip(tone * 0.5 / tone.mean(), 0.01, 0.99)
    dx, dy = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * deep / 2, (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * deep / 2
    n = np.dstack([-dx, dy, np.ones_like(height)])
    n = n / np.linalg.norm(n, axis=2, keepdims=True) * 0.5 + 0.5
    for tag, a in (("colour", srgb(tone)), ("normal", n), ("orm", np.dstack([ao, rough * 0.5 / rough.mean(), np.ones_like(rough)]))):
        Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255 + 0.5)).save(os.path.join(OUT, f"{name}_{tag}.jpg"), quality=90)
    print(f"{name}: mean {tone.mean():.3f} in linear light")


STRAW = np.array([1.12, 1.0, 0.82]), np.array([0.98, 1.0, 1.04])  # golden, and grey: over the material's own colour


def strands(name, seed, metres, many, longs, wides, leaning, pale, relief):
    """A slope of stalks or strands, each lying over those further up. `pale`: how much lighter its lower end is."""
    rng = np.random.default_rng(seed)
    pixel = metres / SIZE
    drift = 0.16 * noise(rng, 5, 7) if pale < 1.1 else np.zeros((SIZE, SIZE))  # tufts lean together
    top, tone = np.full((SIZE, SIZE), -9.0), np.zeros((SIZE, SIZE, 3))
    for _ in range(many):
        long, wide, lean = rng.uniform(*longs) / pixel, rng.uniform(*wides) / pixel, rng.normal(0, leaning)
        u, v = rng.uniform(0, SIZE), rng.uniform(0, SIZE)  # its cut end, the lower one: further down the picture
        lean += drift[int(v), int(u)]
        rows, cols = np.arange(int(v - long) - 1, int(v) + 2), np.arange(int(u - wide - abs(lean) * long) - 1, int(u + wide + abs(lean) * long) + 2)
        along = (v - rows)[:, None] / long  # 0 at the cut end, 1 where it goes under the others
        across = (cols[None, :] - u - lean * (v - rows)[:, None]) / (wide / 2)
        inside = (along >= 0) & (along <= 1) & (np.abs(across) < 1)
        lift = rng.uniform(0, 1.0) + 0.9 * (1 - along) + 0.35 * np.sqrt(np.clip(1 - across ** 2, 0, 1))
        at = np.ix_(rows % SIZE, cols % SIZE)
        seen = inside & (lift > top[at])
        mix, base = rng.beta(2, 1.6), rng.uniform(0.42, 1.3)
        cut = along * long < 3.2  # the cut face catches the light
        shade = base * (0.72 + 0.28 * np.sqrt(np.clip(1 - across ** 2, 0, 1))) * np.where(cut, pale, 1 - 0.55 * along)
        colour = shade[:, :, None] * (STRAW[0] * mix + STRAW[1] * (1 - mix))
        top[at] = np.where(seen, lift, top[at])
        tone[at] = np.where(seen[:, :, None], colour, tone[at])
    low = top.min(where=top > -8, initial=0)
    top = np.where(top < -8, low, top)
    # what lies deep, right under a cut end, is dark
    above = np.maximum.reduce([np.roll(top, k, 0) for k in (1, 3, 5, 8)])  # further up the slope
    gap = np.clip((above - top - 0.3) / 0.8, 0, 1)
    v = np.arange(SIZE)[:, None] / SIZE
    bands = 1 + 0.045 * np.sin(2 * np.pi * (4 * v + 0.05 * noise(rng, 4, 5))) + 0.05 * noise(rng, 7, 3) + 0.05 * noise(rng, 20, 9)
    tone = tone * (1 - 0.8 * gap)[:, :, None] * bands[:, :, None]
    save(name, tone, top, relief, 1 - 0.75 * gap, 0.5 + 0.05 * noise(rng, 30, 30))


def reed_ends():
    rng = np.random.default_rng(32)
    pixel, step = 0.4 / SIZE, 15  # a stalk every 6 mm
    many = SIZE // step
    pitch = SIZE / many
    v, u = np.meshgrid(np.arange(SIZE) + 0.5, np.arange(SIZE) + 0.5, indexing="ij")
    best, tone, height = np.full((SIZE, SIZE), 9.0), np.zeros((SIZE, SIZE, 3)), np.zeros((SIZE, SIZE))
    for r in range(many):
        for c in range(many):
            y, x = (r + 0.5 + rng.uniform(-0.3, 0.3)) * pitch, (c + 0.5 + 0.5 * (r % 2) + rng.uniform(-0.3, 0.3)) * pitch
            size, deep, base, mix = pitch * rng.uniform(0.5, 0.78), rng.uniform(0, 1), rng.uniform(0.45, 1.1), rng.beta(2.4, 1.4)
            rows, cols = np.arange(int(y - size) - 1, int(y + size) + 2), np.arange(int(x - size) - 1, int(x + size) + 2)
            far = np.hypot(rows[:, None] + 0.5 - y, (cols[None, :] + 0.5 - x) * rng.uniform(0.85, 1.2)) / size
            at = np.ix_(rows % SIZE, cols % SIZE)
            seen = (far < 1) & (far + (1 - deep) * 0.5 < best[at])
            ring = np.where(far < 0.3, 0.45, 1.15) * np.clip((1 - far) * 6, 0.35, 1)
            best[at] = np.where(seen, far + (1 - deep) * 0.5, best[at])
            tone[at] = np.where(seen[:, :, None], (base * ring)[:, :, None] * (STRAW[0] * mix + STRAW[1] * (1 - mix)), tone[at])
            height[at] = np.where(seen, 0.5 + 0.9 * deep - 0.4 * (far < 0.3) - 0.5 * np.clip(far - 0.75, 0, 1), height[at])
    dark = best > 8
    tone = np.where(dark[:, :, None], 0.1, tone) * (1 + 0.16 * noise(rng, 9, 9) + 0.1 * noise(rng, 24, 24))[:, :, None]
    save("reed_ends", tone, height, 4.5, np.where(dark, 0.3, 1.0) * (0.7 + 0.3 * np.clip(height, 0, 1)), 0.5 + 0.05 * noise(rng, 30, 30))


def main():
    rng = np.random.default_rng(27)
    v, u = np.meshgrid(np.arange(SIZE) / SIZE, np.arange(SIZE) / SIZE, indexing="ij")
    wander = 0.012 * np.sin(2 * np.pi * (3 * v + 0.13)) + 0.008 * np.sin(2 * np.pi * (5 * v + 0.6))  # shares of a tile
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
    strands("reed_face", 31, 1.2, 26000, (0.03, 0.062), (0.0045, 0.0072), 0.09, 1.3, 3.4)
    strands("palm_fibre", 33, 1.6, 15000, (0.1, 0.28), (0.004, 0.0085), 0.07, 1.05, 3.0)
    reed_ends()
