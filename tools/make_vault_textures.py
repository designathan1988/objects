"""Pictures for vaults, drawn here from nothing. Usage: python3 tools/make_vault_textures.py [name ...]      writes into objects/textures
vault_courses   the web of a vault: small stones laid in courses, no two alike in length and tone. u runs along the courses (tile_m 1.6: twelve courses of 13 cm).
vault_stones    a rib or an arch: stones one after another. u runs along the arch (tile_m 2.0: five stones of about 40 cm).
Neutral: mean 0.5 in linear light; seamless both ways."""
import os
import sys

import numpy as np
from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "objects", "textures")
SIZE = 1024
srgb = lambda a: np.where(a <= 0.0031308, a * 12.92, 1.055 * np.maximum(a, 0) ** (1 / 2.4) - 0.055)
smooth = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
V, U = np.meshgrid(np.arange(SIZE) / SIZE, np.arange(SIZE) / SIZE, indexing="ij")


def noise(rng, cells_v, cells_u):
    """Soft noise that closes on itself both ways, -1 to 1."""
    grid = rng.uniform(-1, 1, (cells_v, cells_u))
    v, u = np.arange(SIZE) / SIZE * cells_v, np.arange(SIZE) / SIZE * cells_u
    v0, u0 = v.astype(int), u.astype(int)
    ease = lambda t: t * t * (3 - 2 * t)
    fv, fu = ease(v - v0)[:, None], ease(u - u0)[None, :]
    at = lambda dv, du: grid[np.ix_((v0 + dv) % cells_v, (u0 + du) % cells_u)]
    return (at(0, 0) * (1 - fu) + at(0, 1) * fu) * (1 - fv) + (at(1, 0) * (1 - fu) + at(1, 1) * fu) * fv


def write(name, tone, height, metres, deep, ao, rough=0.5):
    """`tone`: linear light; `height` in shares of `deep` metres; `ao` 0 to 1."""
    tone = np.clip(tone * 0.5 / tone.mean(), 0.02, 0.98)
    k = deep / (2 * metres / SIZE)
    dx, dy = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * k, (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * k
    n = np.dstack([-dx, dy, np.ones_like(height)])
    n = n / np.linalg.norm(n, axis=2, keepdims=True) * 0.5 + 0.5
    rough = np.broadcast_to(rough, tone.shape)
    rough = rough * 0.5 / rough.mean()
    for tag, a in (("colour", np.repeat(srgb(tone)[:, :, None], 3, 2)), ("normal", n), ("orm", np.dstack([ao, rough, np.ones_like(rough)]))):
        Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255 + 0.5)).save(os.path.join(OUT, f"{name}_{tag}.jpg"), quality=90, optimize=True)
    print(f"{name}: mean {tone.mean():.3f} in linear light")


def cells(rng, courses, least, most, wander):
    """Courses across v, each broken into stones along u. Gives for each pixel: which stone, how far it is from the nearest joint, in shares of the picture."""
    heights = rng.uniform(0.86, 1.14, courses)
    edges = np.concatenate([[0], np.cumsum(heights) / heights.sum()])
    v = (V + wander[0]) % 1
    row = np.clip(np.searchsorted(edges, v, side="right") - 1, 0, courses - 1)
    dv = np.minimum(v - edges[row], edges[row + 1] - v)
    stone, du, first = np.zeros_like(row), np.zeros_like(v), 0
    u = (U + wander[1]) % 1
    for r in range(courses):
        k = int(rng.integers(least, most + 1))
        long = rng.uniform(0.7, 1.35, k)
        cut = np.concatenate([[0], np.cumsum(long) / long.sum()])
        place = (u + rng.uniform()) % 1
        which = np.clip(np.searchsorted(cut, place, side="right") - 1, 0, k - 1)
        here = row == r
        stone[here], du[here] = first + which[here], np.minimum(place - cut[which], cut[which + 1] - place)[here]
        first += k
    return stone, dv, du, first


def vault_courses():
    rng, metres = np.random.default_rng(12), 1.6
    wander = [0.0022 * noise(rng, 9, 14) + 0.0009 * noise(rng, 40, 60), 0.0028 * noise(rng, 24, 10) + 0.001 * noise(rng, 60, 50)]
    stone, dv, du, many = cells(rng, 12, 4, 6, wander)
    far = np.minimum(dv, du) * metres  # metres to the nearest joint
    fine, grit, soft = noise(rng, 150, 150), noise(rng, 330, 330), noise(rng, 5, 4)
    face = smooth(0.0022, 0.009, far + 0.0012 * noise(rng, 80, 80))
    own, lean = rng.normal(0, 1, many), rng.uniform(-1, 1, many)
    tone = 1 + 0.115 * own[stone] + 0.05 * noise(rng, 18, 30) + 0.045 * fine + 0.035 * grit + 0.07 * soft
    tone = tone * face + (0.8 + 0.05 * fine + 0.06 * soft) * (1 - face)  # the mortar: it lies in its own shade
    pits = np.clip(noise(rng, 210, 210) * noise(rng, 60, 60) - 0.4, 0, 1)
    height = face * (0.78 + 0.13 * lean[stone]) + 0.05 * fine + 0.035 * grit - 0.5 * pits
    write("vault_courses", tone * (1 - 0.9 * pits), height, metres, 0.0085, 1 - 0.5 * (1 - face) - 0.4 * pits, 0.5 + 0.03 * fine)


def vault_stones():
    rng, metres, many = np.random.default_rng(5), 2.0, 5
    long = rng.uniform(0.88, 1.12, many)
    cut = np.concatenate([[0], np.cumsum(long) / long.sum()])
    u = (U + 0.0009 * noise(rng, 30, 8) + 0.0004 * noise(rng, 90, 40)) % 1
    which = np.clip(np.searchsorted(cut, u, side="right") - 1, 0, many - 1)
    far = np.minimum(u - cut[which], cut[which + 1] - u) * metres
    fine, grit, soft = noise(rng, 130, 130), noise(rng, 320, 320), noise(rng, 6, 5)
    face = smooth(0.0016, 0.0052, far)
    own = rng.normal(0, 1, many)
    tone = (1 + 0.075 * own[which] + 0.05 * noise(rng, 30, 20) + 0.04 * fine + 0.03 * grit + 0.06 * soft) * face + 0.8 * (1 - face)
    pits = np.clip(noise(rng, 230, 230) * noise(rng, 50, 50) - 0.36, 0, 1)
    write("vault_stones", tone * (1 - 0.9 * pits), face + 0.05 * fine + 0.03 * grit - 0.4 * pits, metres, 0.005, 1 - 0.55 * (1 - face) - 0.4 * pits, 0.5 + 0.03 * fine)


if __name__ == "__main__":
    every = dict(vault_courses=vault_courses, vault_stones=vault_stones)
    for name in sys.argv[1:] or every:
        every[name]()
