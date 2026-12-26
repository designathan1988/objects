"""Pictures for vaults, drawn here from nothing. Usage: python3 tools/make_vault_textures.py [name ...]      writes into objects/textures
vault_courses   the web of a vault: small stones laid in courses, no two alike in length and tone. u runs along the courses (tile_m 1.6: twelve courses of 13 cm).
vault_stones    a rib or an arch: stones one after another. u runs along the arch (tile_m 2.0: five stones of about 40 cm).
vault_plaster   old lime plaster (tile_m 4.8): clouds, repairs, stains, hair cracks; darkest along v = 0, where a web laid with `fit` has its crease.
vault_plaster_even  the same without the dark line, for vaults that have no crease.
worn_stone      dressed stone worn by hands and damp (tile_m 2.4): so uneven in tone that no two stones cut from it are alike.
board_marks     concrete with the marks of its boards (tile_m 2.4: 26 boards), which run along u.
vault_herring   thin glazed tiles of 15 by 30 cm laid in herringbone (tile_m 1.697: 64 tiles), the zigzags run along u; each tile a little tilted, so that they catch the light one by one.
band_checker    the glazed tiles of an arch band in their own colours (tile_m 0.9, lay it on #bcbcbc): two cream tiles in every course, moved by one tile from course to course, on dark green ones.
                u runs across the band, its middle at u = 0; eight courses along v.
fan_panel       one panel of a fan vault, from rib to rib (u) and from ring to ring (v): a slender rib down its middle, two lights with cusped heads, a small quatrefoil above. It is laid by the shell's
                own picture coordinates, so that it narrows with the panel (tile_m 1: once each way).
roof_leads      the small leaded panes of a skylight (tile_m 1.2), in their own colours.
Neutral, but for the two that say so: mean 0.5 in linear light; seamless both ways."""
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


def write(name, tone, height, metres, deep, ao, rough=0.5, own=False):
    """`tone`: linear light (`own`: left as it is); `height` in shares of `deep` metres; `ao` 0 to 1."""
    tone = tone if tone.ndim == 3 else np.repeat(tone[:, :, None], 3, 2)
    tone = np.clip(tone if own else tone * 0.5 / tone.mean((0, 1)), 0.004 if own else 0.02, 0.98)
    kx, ky = (deep / (2 * m / SIZE) for m in (metres if isinstance(metres, tuple) else (metres, metres)))
    dx, dy = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * kx, (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * ky
    n = np.dstack([-dx, dy, np.ones_like(height)])
    n = n / np.linalg.norm(n, axis=2, keepdims=True) * 0.5 + 0.5
    rough = np.broadcast_to(rough, height.shape)
    rough = rough * 0.5 / rough.mean()
    for tag, a in (("colour", srgb(tone)), ("normal", n), ("orm", np.dstack([ao, rough, np.ones_like(rough)]))):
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
    face = smooth(0.0024, 0.0068, far)
    own = rng.normal(0, 1, many)
    tone = (1 + 0.1 * own[which] + 0.07 * noise(rng, 24, 14) + 0.05 * fine + 0.04 * grit + 0.08 * soft) * face + 0.62 * (1 - face)
    pits = np.clip(noise(rng, 230, 230) * noise(rng, 50, 50) - 0.36, 0, 1)
    write("vault_stones", tone * (1 - 0.9 * pits), face + 0.05 * fine + 0.03 * grit - 0.4 * pits, metres, 0.008, 1 - 0.55 * (1 - face) - 0.4 * pits, 0.5 + 0.03 * fine)


def layered(rng, base, share=0.55, steps=6):
    """Noise of many sizes, about -1 to 1."""
    out, most = 0, 0
    for k in range(steps):
        out, most = out + share ** k * noise(rng, base * 2 ** k, base * 2 ** k), most + share ** k
    return out / most * 1.6


def tinted(tone, warm):
    """`warm` above nought: a little more red and less blue."""
    return np.dstack([tone * (1 + 0.055 * warm), tone, tone * (1 - 0.085 * warm)])


def cracks(rng, many, steps, metres, wide):
    """Hair cracks: lines that wander. 1 in the crack."""
    out = np.zeros((SIZE, SIZE))
    for _ in range(many):
        x, y, a = rng.uniform(0, SIZE), rng.uniform(0, SIZE), rng.uniform(0, 2 * np.pi)
        for _ in range(int(rng.uniform(0.4, 1) * steps)):
            a += rng.normal(0, 0.07) + (rng.normal(0, 0.9) if rng.uniform() < 0.03 else 0)
            x, y = x + np.cos(a), y + np.sin(a)
            i, j = int(y) % SIZE, int(x) % SIZE
            out[i, j] = max(out[i, j], rng.uniform(0.5, 1))
    k = np.exp(-(np.arange(-3, 4) / wide) ** 2)
    for axis in (0, 1):
        out = sum(w * np.roll(out, d, axis) for w, d in zip(k, range(-3, 4)))
    return np.clip(out, 0, 1)


def vault_plaster(name="vault_plaster", crease=True):
    rng, metres = np.random.default_rng(31), 4.8
    big, mid, fine, grit = layered(rng, 2, 0.5, 5), layered(rng, 6, 0.5, 5), layered(rng, 40, 0.6, 4), noise(rng, 330, 330)
    tone, warm = 1 + 0.24 * big + 0.1 * mid + 0.055 * fine + 0.03 * grit, 0.8 * layered(rng, 3, 0.45, 4) + 0.2 * mid
    height = 0.5 + 0.3 * mid + 0.18 * fine + 0.05 * grit
    edge = 0.05 * layered(rng, 7, 0.6, 5)
    near = lambda x, c: np.abs((x - c + 0.5) % 1 - 0.5)
    for k in range(7):  # repairs and old damp: broad, each with its own tone, melting into what is round it
        cu, cv, ru, rv = rng.uniform(), rng.uniform(0.15, 0.9), rng.uniform(0.09, 0.2), rng.uniform(0.07, 0.15)
        d = np.sqrt((near(U, cu) / ru) ** 2 + (near(V, cv) / rv) ** 2) - 1 + edge / min(ru, rv) * 1.4
        inside = 1 - smooth(-0.35, 0.3, d)
        tone, warm, height = tone * (1 + (0.1 if k % 3 == 0 else -0.11) * inside), warm + (0.6 if k % 2 else -0.5) * inside, height + 0.12 * inside
    hair = cracks(rng, 4, 330, metres, 0.55)  # few, thin and dark; they are colour alone, so that no light catches on a rim
    tone = tone * (1 - 0.42 * hair)
    far = np.minimum(V, 1 - V) * metres * np.where(V < 0.5, 1, 4)  # metres from the crease
    soot = np.exp(-far / np.clip(0.2 + 0.12 * layered(rng, 7), 0.04, 0.4)) * crease
    tone, warm = tone * (1 - 0.5 * soot), warm - 0.4 * soot
    write(name, tinted(tone, warm), height, metres, 0.012, 1 - 0.2 * hair, 0.5 + 0.03 * fine)


def worn_stone():
    rng, metres = np.random.default_rng(47), 2.4
    big, mid, fine, grit = layered(rng, 5, 0.5, 4), layered(rng, 11), layered(rng, 50, 0.6, 3), noise(rng, 340, 340)
    marks = noise(rng, 26, 26) * np.sin(2 * np.pi * (46 * U + 60 * V + 0.8 * noise(rng, 14, 14)))  # what is left of the mason's strokes
    pits = np.clip(noise(rng, 170, 170) * noise(rng, 44, 44) - 0.3, 0, 1) + 0.8 * np.clip(layered(rng, 22, 0.6, 3) - 0.62, 0, 1)
    tone, warm = 1 + 0.2 * big + 0.1 * mid + 0.06 * fine + 0.03 * grit + 0.03 * marks, 0.9 * layered(rng, 6, 0.5, 3) + 0.3 * mid
    write("worn_stone", tinted(tone * (1 - 0.85 * np.clip(pits, 0, 1)), warm), 0.5 + 0.22 * mid + 0.16 * fine + 0.06 * grit + 0.14 * marks - 0.9 * pits, metres, 0.011, 1 - 0.5 * np.clip(pits, 0, 1), 0.5 + 0.03 * fine)


def board_marks():
    """Concrete as it came from between boards of 8 to 11 cm: a hair of a fin between two boards, the grain of the wood pressed into it, each board a little lighter or darker,
    a few pin holes. The boards run along u."""
    rng, metres, many = np.random.default_rng(8), 2.4, 26
    wide = rng.uniform(0.82, 1.18, many)
    cut = np.concatenate([[0], np.cumsum(wide) / wide.sum()])
    v = (V + 0.0006 * noise(rng, 6, 9)) % 1
    board = np.clip(np.searchsorted(cut, v, side="right") - 1, 0, many - 1)
    far = np.minimum(v - cut[board], cut[board + 1] - v) * metres
    grain = noise(rng, 200, 5) * 0.6 + noise(rng, 340, 9) * 0.4
    fine, grit, big = noise(rng, 90, 90), noise(rng, 330, 330), layered(rng, 3, 0.5, 5)
    fin = np.exp(-(far / 0.0028) ** 2) * (0.6 + 0.4 * noise(rng, 30, 12))
    pins = np.clip(noise(rng, 190, 190) * noise(rng, 40, 40) - 0.46, 0, 1)
    tone = 1 + 0.022 * rng.normal(0, 1, many)[board] + 0.06 * big + 0.01 * grain + 0.02 * fine + 0.018 * grit - 0.07 * np.exp(-(far / 0.006) ** 2)
    write("board_marks", tone * (1 - 0.8 * pins), 0.4 + 0.5 * fin + 0.09 * rng.uniform(-1, 1, many)[board] + 0.05 * grain + 0.03 * grit - 0.6 * pins, metres, 0.006, 1 - 0.4 * pins, 0.5 + 0.03 * fine)


def herring(n, u, v):
    """Tiles of one by two laid in herringbone and turned by 45 degrees, `n` cells of the pattern along v (twice as many along u). Gives the number of the tile, and where in it a point lies:
    across and along, in units, from its middle."""
    x, y = (u * 2 * n + v * 2 * n), (-u * 2 * n + v * 2 * n)  # units: one is the width of a tile; u and v from 0 to 1 cover a square
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    k = (i - j) % 4
    flat = k < 2
    i0, j0 = np.where(k == 1, i - 1, i), np.where(k == 2, j - 1, j)
    along, across = np.where(flat, x - i0 - 1, y - j0 - 1), np.where(flat, y - j0 - 0.5, x - i0 - 0.5)
    # the pattern closes after (2n, 2n) and (2n, -2n): the smallest of all names of the same tile
    a, b = (i0 + j0), (i0 - j0)
    return (a % (4 * n)) * 1000 + (b % (4 * n)) + flat * 500000, along, across


def vault_herring():
    n, unit = 4, 0.15
    metres = unit * 2 * n * np.sqrt(2)
    rng = np.random.default_rng(23)
    wob = 0.0007
    name, along, across = herring(n, U + wob * noise(rng, 26, 26), V + wob * noise(rng, 26, 26))
    _, tile = np.unique(name, return_inverse=True)
    tile = tile.reshape(name.shape)
    many = tile.max() + 1
    far = np.minimum(1 - np.abs(along), 0.5 - np.abs(across)) * unit
    face = smooth(0.0026, 0.0062, far)
    fine, grit, soft = noise(rng, 120, 120), noise(rng, 330, 330), layered(rng, 6, 0.5, 4)
    own, warm = rng.normal(0, 1, many), rng.normal(0, 1, many)
    a, b = rng.uniform(-1, 1, many), rng.uniform(-1, 1, many)
    tone = (1 + 0.15 * own[tile] + 0.09 * soft + 0.04 * fine + 0.02 * grit) * face + 0.42 * (1 - face)
    round_ = 1 - 0.35 * smooth(0.02, 0.0, far)  # the edge of a pressed tile falls off
    height = face * (0.6 * round_ + 0.16 * a[tile] * along + 0.2 * b[tile] * across * 2) + 0.012 * soft
    write("vault_herring", tinted(tone, 0.9 * warm[tile] * face), height, metres, 0.012, 1 - 0.6 * (1 - face), (0.42 + 0.05 * fine) * face + 0.95 * (1 - face))


def band_checker():
    rng, metres, many = np.random.default_rng(64), 0.9, 8
    u, v = U + 0.0008 * noise(rng, 24, 24), V + 0.0008 * noise(rng, 24, 24)
    side = metres / many
    row = np.floor(v * many).astype(int) % many
    shift = np.where(row % 2 == 0, 0.25, -0.25)
    x = u * many + shift + 0.5 * 0
    col = np.floor(x).astype(int) % many
    far = np.minimum(np.minimum(x % 1, 1 - x % 1), np.minimum(v * many % 1, 1 - v * many % 1)) * side
    tile = row * many + col
    face = smooth(0.0016, 0.0044, far)
    own = rng.normal(0, 1, many * many)[tile]
    fine, soft = noise(rng, 90, 90), layered(rng, 9, 0.5, 4)
    cream = ((col == 0) | (col == many - 1))
    pale, green, lime = np.array([0.72, 0.64, 0.46]), np.array([0.012, 0.045, 0.028]), np.array([0.16, 0.145, 0.115])
    colour = np.where(cream[:, :, None], pale * (1 + 0.07 * own + 0.06 * soft)[:, :, None], green * (1 + 0.35 * own + 0.25 * soft)[:, :, None])
    colour = colour * face[:, :, None] + lime * (1 - face)[:, :, None]
    round_ = 1 - 0.5 * smooth(0.016, 0.0, far)
    a = rng.uniform(-1, 1, many * many)[tile]
    write("band_checker", colour, face * (0.7 * round_ + 0.12 * a * (v * many % 1)) + 0.02 * soft + 0.01 * fine, metres, 0.008, 1 - 0.55 * (1 - face), (0.42 + 0.04 * fine) * face + 0.95 * (1 - face), own=True)


def blurred(a, r):
    """A soft mean over about r points, closed both ways."""
    k = np.exp(-(np.arange(-2 * r, 2 * r + 1) / r) ** 2)
    k = np.roll(np.pad(k / k.sum(), (0, SIZE - len(k))), -2 * r)
    for axis in (0, 1):
        a = np.fft.irfft(np.fft.rfft(a, axis=axis) * np.fft.rfft(k).reshape((-1, 1) if axis == 0 else (1, -1)), SIZE, axis=axis)
    return a


def fan_panel():
    rng, wide, high = np.random.default_rng(91), 0.36, 0.8  # what a panel measures in the middle of a fan, in metres: only the slopes ask for it
    x, y = U * wide, (1 - V) * high  # y upwards: towards the crown
    circle = lambda cx, cy, r: np.hypot(x - cx, y - cy) - r

    def light(cx):
        """How far it is to the edge of a light (below nought inside): straight sides, a foot, a head of three foils under a point."""
        a, foot, neck = 0.069, 0.035, 0.545
        body = np.maximum(np.abs(x - cx) - a, np.maximum(foot - y, y - neck))
        side = np.minimum(circle(cx - 0.034, neck + 0.012, 0.0365), circle(cx + 0.034, neck + 0.012, 0.0365))
        r = 0.105  # the point over them: two arcs that meet
        top = np.maximum(np.maximum(circle(cx - r + 0.036, neck + 0.045, r), circle(cx + r - 0.036, neck + 0.045, r)), neck + 0.03 - y)
        heart = np.maximum(np.abs(x - cx) - 0.041, np.abs(y - neck - 0.014) - 0.04)
        return np.minimum(np.minimum(body, heart), np.minimum(side, top))

    lights = np.minimum(light(0.25 * wide + 0.004), light(0.75 * wide - 0.004))
    qx, qy, o = 0.5 * wide, 0.7, 0.0235
    leaf = np.minimum(np.minimum(circle(qx - o, qy, 0.0215), circle(qx + o, qy, 0.0215)), np.minimum(circle(qx, qy - o, 0.0215), circle(qx, qy + o, 0.0215)))
    leaf = np.minimum(leaf, np.abs(x - qx) + np.abs(y - qy) - 0.026)
    small = np.minimum(circle(0.115 * wide, 0.715, 0.0165), circle(0.885 * wide, 0.715, 0.0165))  # a dagger beside it, each in its corner
    small = np.minimum(small, np.minimum(circle(0.16 * wide, 0.742, 0.012), circle(0.84 * wide, 0.742, 0.012)))
    hole = np.minimum(lights, np.minimum(leaf, small))
    face = smooth(-0.013, 0.0, hole)  # a splayed edge
    lip = np.exp(-((hole - 0.0045) / 0.0028) ** 2)  # and a thin roll round every opening
    round_ = lambda d, r: np.sqrt(np.clip(1 - (d / r) ** 2, 0, 1))
    clear = smooth(0.0, 0.006, hole)
    rib = round_(x - wide / 2, 0.011) * (y < 0.655)
    edge = np.maximum(round_(np.minimum(x, wide - x), 0.02), round_(np.minimum(y, high - y), 0.017))
    height = 0.5 * face + 0.14 * lip + 0.42 * np.maximum(rib * clear, edge)
    fine, grit, soft = noise(rng, 150, 150), noise(rng, 330, 330), layered(rng, 3, 0.5, 4)
    joint = np.zeros_like(x)
    for at_, own in ((0.21, 1), (0.47, 1), (0.655, 0.6)):
        joint = np.maximum(joint, own * np.exp(-((y - at_ - 0.0015 * noise(rng, 4, 12)) / 0.0017) ** 2))
    height = height + 0.012 * fine + 0.008 * grit - 0.05 * joint
    sunk = np.clip(blurred(height, 26) - height, 0, 1)
    ao = np.clip(1 - 2.2 * sunk - 0.2 * joint, 0.2, 1)
    low = 1 - smooth(0.02, 0.42, height)  # the ground of an opening lies in shade, darkest under its head
    tone = (1 + 0.05 * soft + 0.03 * fine + 0.022 * grit) * (0.3 + 0.7 * ao) * (1 - 0.28 * joint) * (1 - low * (0.26 + 0.3 * smooth(0.42, 0.6, y)))
    write("fan_panel", tinted(tone, 0.4 * soft), height, (wide, high), 0.03, ao)


def roof_leads():
    rng, metres = np.random.default_rng(77), 1.2
    u, v = U + 0.0012 * noise(rng, 14, 14), V + 0.0012 * noise(rng, 14, 14)
    cols, rows = 12, 8
    far = np.minimum(np.minimum(u * cols % 1, 1 - u * cols % 1) / cols, np.minimum(v * rows % 1, 1 - v * rows % 1) / rows) * metres
    pane = (np.floor(v * rows).astype(int) % rows) * cols + np.floor(u * cols).astype(int) % cols
    own, a, b = rng.normal(0, 1, rows * cols)[pane], rng.uniform(-1, 1, rows * cols)[pane], rng.uniform(-1, 1, rows * cols)[pane]
    glass = smooth(0.0028, 0.0042, far)
    soft = layered(rng, 8, 0.5, 4)
    colour = np.array([0.36, 0.42, 0.56]) * (1 + 0.14 * own + 0.12 * soft)[:, :, None] * glass[:, :, None] + np.array([0.02, 0.02, 0.022]) * (1 - glass)[:, :, None]
    lead = np.sqrt(np.clip(1 - (far / 0.0042) ** 2, 0, 1))
    write("roof_leads", colour, 0.9 * lead + 0.1 * a * (u * cols % 1) + 0.1 * b * (v * rows % 1) + 0.03 * soft, metres, 0.005, 1 - 0.2 * (1 - glass), 0.2 * glass + 0.9 * (1 - glass), own=True)


if __name__ == "__main__":
    every = dict(vault_courses=vault_courses, vault_stones=vault_stones, vault_plaster=vault_plaster, vault_plaster_even=lambda: vault_plaster("vault_plaster_even", False), worn_stone=worn_stone, board_marks=board_marks, vault_herring=vault_herring, band_checker=band_checker, roof_leads=roof_leads, fan_panel=fan_panel)
    for name in sys.argv[1:] or every:
        every[name]()
