"""Patterned floors, walls and cloths, drawn here from nothing: cement tiles, glazed tiles, mosaics, marble inlay, wallpapers, a tapestry, wall paintings,
a painted sky, a prayer rug, rush mats. Each writes <name>_{colour,normal,orm}.jpg into objects/textures; their colours are their own (material colour #bcbcbc).
Usage: python3 tools/make_pattern_textures.py [name ...]"""
import math
import os
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "objects", "textures")
lin = lambda h: np.array([(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5)]) ** 2.2


class Print:
    """A square picture, `side` metres each way, that closes on itself. Colour in linear light, height in metres, x to the right, y up."""

    def __init__(s, side, px=1024, ground="#ffffff", seed=1, over=2):
        s.side, s.px, s.n = side, px, px * over
        a = (np.arange(s.n) + 0.5) / s.n * side
        s.x, s.y = np.meshgrid(a, side - a)
        s.c = np.empty((s.n, s.n, 3)); s.c[:] = lin(ground)
        s.z, s.r, s.o = np.zeros((s.n, s.n)), np.full((s.n, s.n), 0.8), np.ones((s.n, s.n))
        s.rng = np.random.default_rng(seed)

    def cloud(s, size, octaves=3):
        """Soft noise, about -1 to 1, `size` metres to a cloud."""
        out = np.zeros((s.n, s.n))
        for o in range(octaves):
            r = size / 2 ** o / s.side * s.n / 2.5
            small = max(1, int(r / 3))
            g = gaussian_filter(s.rng.standard_normal((s.n // small, s.n // small)), r / small, mode="wrap")
            g = np.asarray(Image.fromarray((g / g.std()).astype(np.float32)).resize((s.n, s.n), Image.BICUBIC))
            out += g * 0.5 ** o
        out -= out.mean()
        return out / out.std() * 0.45

    def fill(s, mask, colour, z=None):
        c = lin(colour) if isinstance(colour, str) else colour
        m = mask[..., None] if mask.ndim == 2 else mask
        s.c = s.c * (1 - m) + c * m if mask.dtype != bool else np.where(m, c, s.c)
        if z is not None:
            s.z = np.where(mask > 0.5, z, s.z)

    def tone(s, by):
        s.c = s.c * (1 + by[..., None])

    def save(s, name, relief=1.0):
        k = s.n // s.px
        small = lambda a: a.reshape(s.px, k, s.px, k, *a.shape[2:]).mean((1, 3))
        c, z, r, o = small(np.clip(s.c, 0.003, 0.97)), small(s.z), small(s.r), small(s.o)
        cell = s.side / s.px
        dx, dy = (np.roll(z, -1, 1) - np.roll(z, 1, 1)) / 2 / cell * relief, (np.roll(z, -1, 0) - np.roll(z, 1, 0)) / 2 / cell * relief
        n = np.dstack([-dx, dy, np.ones_like(z)]); n = n / np.linalg.norm(n, axis=2, keepdims=True) * 0.5 + 0.5
        for tag, a in (("colour", c ** (1 / 2.2)), ("normal", n), ("orm", np.dstack([o, r, np.ones_like(r)]))):
            Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255 + 0.5)).save(os.path.join(OUT, f"{name}_{tag}.jpg"), quality=91)
        print(name, f"mean {c.mean():.2f}")


# ------------------------------------------------------------------ figures: distances, below nought inside
disc = lambda x, y, r: np.hypot(x, y) - r
box_ = lambda x, y, a, b: np.maximum(np.abs(x) - a, np.abs(y) - b)
turned = lambda x, y, a: (x * math.cos(math.radians(a)) + y * math.sin(math.radians(a)), -x * math.sin(math.radians(a)) + y * math.cos(math.radians(a)))
both = np.maximum
either = np.minimum


def petal(x, y, a, r0, r1, wide):
    """A leaf from r0 to r1 out of the middle, `a` degrees from up, `wide` its half width: two arcs."""
    x, y = turned(x, y, -a)
    h, y = (r1 - r0) / 2, y - (r0 + r1) / 2
    R = (h * h + wide * wide) / (2 * wide)
    return both(np.hypot(x - (R - wide), y) - R, np.hypot(x + (R - wide), y) - R)


def star(x, y, points, r, inner, a0=0):
    a = (np.degrees(np.arctan2(x, y)) - a0) % (360 / points)
    a = np.radians(np.minimum(a, 360 / points - a))
    p, q = np.hypot(x, y) * np.cos(a), np.hypot(x, y) * np.sin(a)
    b = math.pi / points
    ax, ay, bx, by = r, 0.0, inner * math.cos(b), inner * math.sin(b)
    return ((p - ax) * (by - ay) - (q - ay) * (bx - ax)) / math.hypot(bx - ax, by - ay)


ring = lambda d, half: np.abs(d) - half


# ------------------------------------------------------------------ tiles of cement and of glaze
def tiles(name, side, many, draw, ground, joint="#6f6a60", gap=0.0011, seed=1, glaze=False, wear=0.05):
    """`many` by `many` tiles to a picture; `draw(p, u, v)` paints them, u and v the distances from the middle of the figure that four tiles make, in tiles."""
    p = Print(side * many, ground=ground, seed=seed)
    t = p.side / many
    u, v = np.abs((p.x / t + 1) % 2 - 1), np.abs((p.y / t + 1) % 2 - 1)
    draw(p, u, v)
    i, j = np.floor(p.x / t).astype(int), np.floor(p.y / t).astype(int)
    own = p.rng.standard_normal((many, many))[j, i]
    e = np.minimum(np.minimum(p.x % t, t - p.x % t), np.minimum(p.y % t, t - p.y % t))
    if glaze:
        p.tone(0.035 * own + 0.05 * p.cloud(0.05))
        lean = p.rng.standard_normal((many, many, 2))[j, i] * 0.004
        p.z = 0.0010 * np.clip(e / 0.0035, 0, 1) ** 0.5 + (p.x % t) * lean[..., 0] + (p.y % t) * lean[..., 1] + 0.00010 * p.cloud(0.03)
        p.r[:] = 0.10 + 0.03 * np.abs(p.cloud(0.04))
        crack = np.abs(p.cloud(0.02, 1)) < 0.006
        p.c = np.where(crack[..., None], p.c * 0.86, p.c)
    else:
        p.tone(0.05 * own + wear * p.cloud(0.16) + 0.03 * p.cloud(0.012))
        p.z = 0.00006 * p.cloud(0.02) + 0.0004 * np.clip(e / 0.0012, 0, 1)
        p.r[:] = 0.62 + 0.10 * np.clip(p.cloud(0.12), -1, 1)
        chip = (e < 0.0022 + 0.0018 * np.clip(p.cloud(0.02), 0, 2))
        p.c = np.where(chip[..., None], p.c * 0.75 + 0.06, p.c)
    m = e < gap
    p.fill(m, joint); p.z = np.where(m, -0.0004, p.z); p.r = np.where(m, 0.95, p.r)
    p.o = np.clip(0.55 + e / 0.0028, 0, 1)
    p.save(name)


def hydraulic_star():
    def draw(p, u, v):
        f = lambda d, c: p.fill(d < 0, c)
        f(disc(u - 1, v - 1, 0.46), "#8d3b2c"); f(ring(disc(u - 1, v - 1, 0.42), 0.02), "#e4dac4"); f(star(u - 1, v - 1, 8, 0.34, 0.15), "#e4dac4"); f(disc(u - 1, v - 1, 0.07), "#33393b")
        f(star(u, v, 8, 0.93, 0.50), "#3a4648"); f(star(u, v, 8, 0.80, 0.43), "#e4dac4"); f(star(u, v, 8, 0.70, 0.36), "#b9843e"); f(disc(u, v, 0.30), "#e4dac4"); f(disc(u, v, 0.265), "#8d3b2c")
        for a in range(0, 360, 45):
            f(petal(u, v, a, 0.05, 0.24, 0.045), "#e4dac4")
    tiles("hydraulic_star", 0.2, 4, draw, "#cfc4ab", seed=3)


def hydraulic_flower():
    def draw(p, u, v):
        f = lambda d, c: p.fill(d < 0, c)
        f(ring(disc(u - 1, v - 1, 0.62), 0.045), "#46595a"); f(disc(u - 1, v - 1, 0.50), "#a9b2a4")
        for a in range(0, 360, 90):
            f(petal(u - 1, v - 1, a + 45, 0.06, 0.48, 0.12), "#46595a"); f(petal(u - 1, v - 1, a + 45, 0.12, 0.42, 0.07), "#e6dfce"); f(petal(u - 1, v - 1, a, 0.06, 0.40, 0.07), "#a44a33")
        for a in range(0, 360, 45):
            f(petal(u, v, a + 22.5, 0.10, 0.62, 0.085), "#c79a4c")
            f(petal(u, v, a, 0.08, 0.80, 0.150), "#a44a33"); f(petal(u, v, a, 0.14, 0.72, 0.100), "#e6dfce"); f(petal(u, v, a, 0.20, 0.60, 0.045), "#46595a")
        f(disc(u, v, 0.15), "#46595a"); f(disc(u, v, 0.09), "#c79a4c")
    tiles("hydraulic_flower", 0.2, 4, draw, "#e6dfce", seed=5)


def hydraulic_circles():
    def draw(p, u, v):
        f = lambda d, c: p.fill(d < 0, c)
        for a, b in ((0, 0), (1, 1)):  # circles that cut one another in four leaves
            pass
        leaf = both(disc(u, v, 1.0), disc(u - 1, v - 1, 1.0))
        f(leaf, "#2f3e4d"); f(leaf + 0.055, "#e8e1d0"); f(leaf + 0.10, "#6d8792")
        for a, b in ((0, 1), (1, 0)):
            f(star(u - a, v - b, 4, 0.40, 0.17, 45), "#b4553a"); f(disc(u - a, v - b, 0.11), "#e8e1d0"); f(disc(u - a, v - b, 0.06), "#2f3e4d")
        for a, b in ((0, 0), (1, 1)):
            f(disc(u - a, v - b, 0.13), "#b4553a"); f(disc(u - a, v - b, 0.075), "#e8e1d0")
    tiles("hydraulic_circles", 0.2, 4, draw, "#e8e1d0", seed=7)


def hydraulic_lattice():
    def draw(p, u, v):
        f = lambda d, c: p.fill(d < 0, c)
        d = np.abs(u + v - 1) / math.sqrt(2)
        f(d - 0.105, "#5a2f2a"); f(d - 0.075, "#dccfae"); f(d - 0.030, "#5a2f2a")
        for a, b in ((0, 0), (1, 1)):
            x, y = u - a, v - b
            quatre = either(either(disc(x - 0.20, y, 0.17), disc(x + 0.20, y, 0.17)), either(disc(x, y - 0.20, 0.17), disc(x, y + 0.20, 0.17)))
            f(quatre, "#7d8a5c" if a == 0 else "#b9803a"); f(quatre + 0.04, "#dccfae"); f(quatre + 0.075, "#7d8a5c" if a == 0 else "#b9803a"); f(star(x, y, 4, 0.20, 0.06), "#dccfae"); f(disc(x, y, 0.05), "#5a2f2a")
        for a, b in ((0, 1), (1, 0)):
            f(box_(*turned(u - a, v - b, 45), 0.12, 0.12), "#5a2f2a"); f(box_(*turned(u - a, v - b, 45), 0.07, 0.07), "#dccfae")
    tiles("hydraulic_lattice", 0.2, 4, draw, "#dccfae", seed=9)


def hydraulic_cubes():
    p = Print(0.8, ground="#d8cfbb", seed=11)
    wide, row = 0.8 / 6, 0.8 / 7 * 1.0
    rows = 8; row = 0.8 / rows; wide = 0.8 / 7  # seven cubes to a row: 1.7320 against 1.7143, nobody sees it
    j = np.floor(p.y / row)
    best = None
    for dj in (0, -1):
        jj = j + dj
        x = (p.x / wide + 0.5 * (jj % 2)) % 1 - 0.5
        y = p.y / row - jj  # 0 at the foot of the cube's row
        top = both(np.abs(x) - 0.5, np.abs(y - 1.0) - (1 / 3) * (1 - 2 * np.abs(x)))
        body = both(np.abs(x) - 0.5, both(y - (1.0 - (1 / 3) * (1 - 2 * np.abs(x))), (0.0 + (2 / 3 if False else 0) + (1 / 3) * (2 * np.abs(x))) - y))
        p.fill(body < 0, "#4b585c"); p.fill((body < 0) & (x > 0), "#a59b86"); p.fill(top < 0, "#ddd4c0")
    own = p.cloud(0.10)
    p.tone(0.06 * own + 0.03 * p.cloud(0.012))
    t = 0.2
    e = np.minimum(np.minimum(p.x % t, t - p.x % t), np.minimum(p.y % t, t - p.y % t))
    p.z = 0.0004 * np.clip(e / 0.0012, 0, 1); m = e < 0.0011
    p.fill(m, "#6f6a60"); p.r[:] = 0.62; p.r[m] = 0.95; p.o = np.clip(0.55 + e / 0.0028, 0, 1)
    p.save("hydraulic_cubes")


def hydraulic_fans():
    def draw(p, u, v):
        f = lambda d, c: p.fill(d < 0, c)
        for r, c in ((0.98, "#2f4a48"), (0.90, "#e3dcc8"), (0.76, "#c0733c"), (0.68, "#e3dcc8"), (0.54, "#2f4a48"), (0.46, "#e3dcc8"), (0.32, "#c0733c"), (0.24, "#e3dcc8")):
            f(disc(u, v, r), c)
        for a in range(0, 360, 30):
            f(petal(u, v, a, 0.70, 0.895, 0.055), "#2f4a48"); f(petal(u, v, a + 15, 0.48, 0.67, 0.045), "#c0733c")
        f(star(u, v, 8, 0.22, 0.10), "#2f4a48")
        f(box_(*turned(u - 1, v - 1, 45), 0.26, 0.26), "#c0733c"); f(box_(*turned(u - 1, v - 1, 45), 0.20, 0.20), "#e3dcc8"); f(star(u - 1, v - 1, 4, 0.20, 0.07, 0), "#2f4a48")
    tiles("hydraulic_fans", 0.2, 4, draw, "#e3dcc8", seed=13)


def hydraulic_border():
    """Runs along x; one tile high. What is above and below in the picture is the same again."""
    p = Print(0.8, ground="#e3dcc8", seed=15)
    t = 0.2
    v = p.y % t / t
    x = p.x / t
    f = lambda d, c: p.fill(d < 0, c)
    f(np.abs(v - 0.5) - 0.44, "#33454b"); f(np.abs(v - 0.5) - 0.40, "#e3dcc8"); f(np.abs(v - 0.5) - 0.36, "#9c4330")
    w = 0.5 + 0.17 * np.sin(2 * math.pi * x)
    f(np.abs(v - w) / np.sqrt(1 + (0.17 * 2 * math.pi * np.cos(2 * math.pi * x)) ** 2) - 0.032, "#e3dcc8")
    for k, s in ((0.25, -1), (0.75, 1)):
        a = (x - k + 0.5) % 1 - 0.5
        for b in (-50, 0, 50):
            f(petal(a, (v - 0.5 - s * 0.03) * -s, b + 180, 0.03, 0.29, 0.055), "#c79a4c" if b == 0 else "#e3dcc8")
        f(disc(a, v - 0.5 - s * 0.03, 0.05), "#33454b")
    e = np.minimum(np.minimum(p.x % t, t - p.x % t), np.minimum(p.y % t, t - p.y % t))
    p.tone(0.05 * p.cloud(0.16) + 0.03 * p.cloud(0.012)); p.z = 0.0004 * np.clip(e / 0.0012, 0, 1); m = e < 0.0011
    p.fill(m, "#6f6a60"); p.r[:] = 0.62; p.r[m] = 0.95; p.o = np.clip(0.55 + e / 0.0028, 0, 1)
    p.save("hydraulic_border")


B, W_, Y = "#143d8a", "#eef0ec", "#d9971f"


def brushed(p, d, colour, edge=0.012, deep=0.22):
    """Glaze colour as a brush lays it: darker along its edge, thin in the middle."""
    m = d < 0
    a = np.clip(1 - deep * np.clip(-d / edge / 3, 0, 1) + 0.10 * p.cloud(0.02), 0.35, 1)
    p.c = np.where(m[..., None], p.c * (1 - a[..., None]) + lin(colour) * a[..., None], p.c)


def azulejo_star():
    def draw(p, u, v):
        f = lambda d, c, **k: brushed(p, d, c, **k)
        f(ring(disc(u - 1, v - 1, 0.50), 0.03), B); f(star(u - 1, v - 1, 8, 0.36, 0.19), B); f(disc(u - 1, v - 1, 0.10), W_, deep=0); f(disc(u - 1, v - 1, 0.06), Y)
        for a in (0, 90, 180, 270):
            f(petal(u, v, a + 45, 0.16, 0.88, 0.135), B); f(petal(u, v, a + 45, 0.26, 0.74, 0.06), W_, deep=0)
            f(petal(u, v, a, 0.14, 0.94, 0.100), B, deep=0.6); f(petal(u, v, a, 0.24, 0.80, 0.040), Y)
        f(disc(u, v, 0.21), B); f(disc(u, v, 0.15), W_, deep=0); f(star(u, v, 8, 0.13, 0.06), B)
    tiles("azulejo_star", 0.14, 4, draw, W_, joint="#c9c6bb", seed=21, glaze=True)


def azulejo_leaves():
    def draw(p, u, v):
        f = lambda d, c, **k: brushed(p, d, c, **k)
        for r in (0.98, 0.86):
            f(ring(disc(u - 1, v - 1, r), 0.018), B)
        for a in range(0, 360, 30):
            f(petal(u - 1, v - 1, a + 15, 0.42, 0.82, 0.075), B, deep=0.5)
        f(ring(disc(u - 1, v - 1, 0.40), 0.022), B)
        for a in range(0, 360, 60):
            f(petal(u - 1, v - 1, a, 0.05, 0.36, 0.085), Y)
        f(disc(u - 1, v - 1, 0.07), B)
        for a in range(0, 360, 45):
            f(petal(u, v, a, 0.03, 0.30, 0.05), B, deep=0.6)
        f(disc(u, v, 0.06), Y)
    tiles("azulejo_leaves", 0.14, 4, draw, W_, joint="#c9c6bb", seed=23, glaze=True)


def azulejo_points():
    G = "#3f7a4d"
    def draw(p, u, v):
        f = lambda d, c, **k: brushed(p, d, c, **k)
        d = (u - v) / math.sqrt(2)
        f(np.where(u > v, -1.0, 1.0), B, deep=0.15)
        f(box_(u - 1, v, 0.30, 0.30), Y, deep=0.2); f(box_(*turned(u - 1, v, 45), 0.28, 0.28), W_, deep=0); f(star(u - 1, v, 8, 0.26, 0.12), G)
        f(box_(u, v - 1, 0.30, 0.30), Y, deep=0.2); f(box_(*turned(u, v - 1, 45), 0.28, 0.28), W_, deep=0); f(star(u, v - 1, 8, 0.26, 0.12), G)
    tiles("azulejo_points", 0.14, 4, draw, W_, joint="#c9c6bb", seed=25, glaze=True)


# ------------------------------------------------------------------ mosaics: every stone lies in a row that follows the drawing
STONE = {"white": "#e4ded0", "black": "#35363a", "red": "#9c4a34", "ochre": "#c49a56", "blue": "#5d7480", "rose": "#c49a86", "green": "#6f7b5c"}


class Mosaic(Print):
    def __init__(s, side, seed):
        super().__init__(side, ground="#8d8474", seed=seed)
        s.own, s.e = np.zeros((s.n, s.n)), np.zeros((s.n, s.n))

    def lay(s, mask, u, v, colour, size=0.0115, k=1):
        """Stones where `mask`, in rows: u runs along them, v across, both in metres. `colour`: one, or colours to pick from by row or by chance."""
        row = np.floor(v / size)
        rnd = lambda a, b, c: np.modf(np.abs(np.sin(a * 127.1 + b * 311.7 + c * 74.7) * 43758.5453))[0]
        u = u / size / (0.9 + 0.25 * rnd(row, k, 1)) + rnd(row, k, 2)
        col = np.floor(u)
        cut = 0.10 * (rnd(row, col, 3) - 0.5)
        fu, fv = u - col - 0.5 - cut * (v / size - row - 0.5), v / size - row - 0.5
        e = (0.5 - np.maximum(np.abs(fu) * (1.03 + 0.06 * rnd(row, col, 4)), np.abs(fv) * (1.03 + 0.08 * rnd(row, col, 5)))) * size
        h = rnd(row, col, 6)
        c = colour(row, col, rnd(row, col, 7)) if callable(colour) else np.broadcast_to(lin(STONE[colour]), (*e.shape, 3))
        gone = rnd(row, col, 8) > 0.988
        joint = (e < 0.0009) | gone
        stone = c * (0.80 + 0.36 * h)[..., None] * (1 + 0.10 * (rnd(row, col, 9)[..., None] - 0.5) * np.array([1.0, 0, -1.0]))
        s.c = np.where(mask[..., None], np.where(joint[..., None], lin("#8d8474") * (0.8 + 0.2 * h)[..., None], stone), s.c)
        lean = (rnd(row, col, 10) - 0.5) * 0.10 * fu * size + (rnd(row, col, 11) - 0.5) * 0.10 * fv * size
        s.z = np.where(mask, np.where(joint, -0.0009, 0.0009 * np.clip(e / 0.0014, 0, 1) ** 0.6 + lean), s.z)
        s.e = np.where(mask, np.where(gone, 0, e), s.e)

    def done(s, name):
        s.tone(0.06 * s.cloud(0.4)); s.r[:] = np.where(s.e < 0.0009, 0.95, 0.42); s.o = np.clip(0.55 + s.e / 0.003, 0, 1); s.save(name)


def mosaic_field():
    """White ground with small crosses, in rows that wander as a hand lays them."""
    m = Mosaic(0.72, 31)
    bend = 0.006 * m.cloud(0.5, 1)
    x, y = m.x + bend, m.y + 0.006 * m.cloud(0.5, 1)
    s = 0.72 / 63
    i, j = np.floor(m.x / s), np.floor((m.y) / s)
    cx, cy = (i % 21) - 10, (j % 21) - 10
    here = (np.abs(cx) + np.abs(cy) <= 2)
    pick = np.where(here[..., None], np.where((np.abs(cx) + np.abs(cy) == 0)[..., None], lin(STONE["ochre"]), lin(STONE["red"])), lin(STONE["white"]))
    m.lay(np.ones_like(here), m.x, m.y, lambda *_: pick, size=s)
    m.done("mosaic_field")


def mosaic_meander():
    """A border: the key pattern between two lines. It runs along x and is 36 cm high, twice in the picture."""
    m = Mosaic(0.72, 33)
    s = 0.72 / 64
    i, j = np.floor(m.x / s).astype(int) % 16, np.floor(m.y / s).astype(int) % 32
    key = np.array([[int(c) for c in r] for r in (
        "1111111111111111", "1111111111111111", "0000000000000011", "0000000000000011", "0011111111110011", "0011111111110011", "0011000000110011", "0011000000110011",
        "0011001100110011", "0011001100110011", "0011001111110011", "0011001111110011", "0011000000000011", "0011000000000011", "0011111111111111", "0011111111111111")])
    band = np.zeros((32, 16), int); band[8:24] = key[::-1]
    line = np.array([1, 1, 0, 2, 2, 0, 1, 1] + [0] * 16 + [1, 1, 0, 2, 2, 0, 1, 1])
    v = band[j, i] + 0
    v = np.where((j < 8) | (j >= 24), line[j], np.where(v == 1, 3, 0))
    pal = np.array([lin(STONE[c]) for c in ("white", "black", "ochre", "red")])
    m.lay(np.ones_like(v, bool), m.x, m.y, lambda *_: pal[v], size=s)
    m.done("mosaic_meander")


def mosaic_plait():
    """A border: two bands plaited, each of five rows of stones that follow it. Along x, 36 cm high, twice in the picture."""
    m = Mosaic(0.72, 35)
    m.lay(np.ones_like(m.x, bool), m.x, m.y, "black", size=0.72 / 64)
    y = m.y % 0.36 - 0.18
    L, A, half = 0.36, 0.075, 0.041
    for lo, hi, c in ((0.135, 0.159, "white"), (0.159, 0.18, "red")):
        m.lay((np.abs(y) > lo) & (np.abs(y) <= hi), m.x, np.abs(y), c)
    for lap in (0, 1):
        for way in (1, -1):
            w = way * A * np.cos(2 * math.pi * m.x / L)
            slope = -way * A * 2 * math.pi / L * np.sin(2 * math.pi * m.x / L)
            d = (y - w) / np.sqrt(1 + slope ** 2)
            over = np.sin(4 * math.pi * m.x / L) * way > 0
            mask = (np.abs(d) < half) & (over if lap else np.ones_like(over))
            tones = [STONE[c] for c in (("black", "red", "rose", "white", "rose", "red", "black") if way > 0 else ("black", "blue", "#8fa3aa" if False else "blue", "white", "blue", "blue", "black"))]
            pal = np.array([lin(t) for t in tones])
            m.lay(mask, m.x * (1 + 0.25 * np.abs(slope)), d + half, lambda row, *_: pal[np.clip(row.astype(int), 0, 6)], size=half * 2 / 7, k=way + 3)
    for k in (0.25, 0.75):
        x = (m.x / L - k + 0.5) % 1 - 0.5
        m.lay(np.hypot(x * L, y) < 0.019, np.arctan2(y, x) * 0.012, np.hypot(x * L, y), "ochre", size=0.0095)
    m.done("mosaic_plait")


def mosaic_medallion():
    """The middle of a floor: rings of rays, waves and leaves about a star. The whole picture is one piece, laid once."""
    m = Mosaic(2.0, 37)
    x, y = m.x - 1, m.y - 1
    r, a = np.hypot(x, y), np.arctan2(y, x)
    m.lay(np.ones_like(r, bool), m.x, m.y, "white", size=0.0145)
    ringed = lambda lo, hi, colour, k: m.lay((r >= lo) & (r < hi), a * round((lo + hi) / 2 * 2 * math.pi / 0.0145) * 0.0145 / (2 * math.pi), r - lo, colour, size=(hi - lo) / max(1, round((hi - lo) / 0.0145)), k=k)
    L = lambda n: lin(STONE[n])
    for lo, hi, c in ((0.955, 0.985, "black"), (0.925, 0.955, "white"), (0.90, 0.925, "red")):
        ringed(lo, hi, c, 3)
    wave = ((a / (2 * math.pi) * 24 + 0.0) % 1)
    crest = r < 0.79 + 0.095 * np.abs(((wave + 0.35 * np.clip((r - 0.76) / 0.14, 0, 1)) % 1) - 0.5) * 2
    ringed(0.76, 0.90, lambda *_: np.where(crest[..., None], L("black"), L("white")), 5)
    ringed(0.73, 0.76, "ochre", 7)
    for k in range(24):  # rays, dark and light
        pass
    ray = np.floor(a / (2 * math.pi) * 48 + (r - 0.45) * 6).astype(int) % 4
    pal = np.array([L("red"), L("rose"), L("white"), L("rose")])
    ringed(0.45, 0.73, lambda *_: pal[ray], 9)
    ringed(0.42, 0.45, "black", 11); ringed(0.39, 0.42, "white", 11)
    p2 = np.where((star(x, y, 8, 0.385, 0.20) < 0)[..., None], L("blue"), L("white")); p2 = np.where((star(x, y, 8, 0.30, 0.15, 22.5) < 0)[..., None], L("ochre"), p2); p2 = np.where((star(x, y, 8, 0.20, 0.10) < 0)[..., None], L("red"), p2); p2 = np.where((r < 0.05)[..., None], L("black"), p2)
    ringed(0.0, 0.39, lambda *_: p2, 13)
    m.done("mosaic_medallion")


# ------------------------------------------------------------------ cut marble
def marbled(p, mask, colour, vein, size=0.25, amount=0.5, seed=0):
    p.rng = np.random.default_rng(400 + seed)
    w = p.cloud(size) + 0.6 * p.cloud(size / 3)
    line = np.exp(-(np.abs(w) / 0.05) ** 1.2) + 0.5 * np.exp(-(np.abs(p.cloud(size / 2) + 0.4) / 0.04) ** 1.2)
    c = lin(colour) * (1 + 0.14 * p.cloud(size * 1.5))[..., None]
    c = c * (1 - amount * line[..., None]) + lin(vein) * amount * line[..., None]
    p.c = np.where(mask[..., None], c, p.c)


def seams(p, d, wide=0.0009, dark="#5e574c"):
    m = np.abs(d) < wide
    p.fill(m, dark); p.z = np.where(m, -0.0004, p.z); p.r = np.where(m, 0.8, p.r); p.o = np.minimum(p.o, np.clip(0.6 + np.abs(d) / 0.003, 0, 1))


MARBLE = dict(white=("#e2ddd2", "#a9a69f"), green=("#33503f", "#9db3a0"), red=("#7a2f2b", "#d3b8a6"), yellow=("#c99b4d", "#8a5a2c"), grey=("#8b9094", "#d9dadb"), black=("#2b2c30", "#c9c6bd"), porphyry=("#5b2730", "#8c5d63"))


def inlay_squares():
    """Bands of white, between them squares on their points with triangles about them, and small squares."""
    p = Print(1.0, seed=41); p.r[:] = 0.14
    marbled(p, np.ones_like(p.x, bool), *MARBLE["white"], seed=1)
    c = 0.5
    u, v = (p.x % c) / c - 0.5, (p.y % c) / c - 0.5
    i = (np.floor(p.x / c) + np.floor(p.y / c)) % 2
    inside = box_(u, v, 0.40, 0.40)
    dia = box_(*turned(u, v, 45), 0.283, 0.283)
    small = box_(u, v, 0.115, 0.115)
    for k, (t, d_, m) in enumerate((("green", "white", "red"), ("red", "yellow", "green"))):
        on = i == k
        marbled(p, on & (inside < 0), *MARBLE[t], seed=2 + k); marbled(p, on & (dia < 0), *MARBLE[d_], seed=4 + k); marbled(p, on & (small < 0), *MARBLE[m], seed=6 + k)
    for d in (inside, np.where(inside < 0, dia, 1), np.where(dia < 0, small, 1)):
        seams(p, d * c)
    seams(p, np.where(inside > 0, np.minimum(np.abs(u - 0.5 * np.sign(u)), 9), 1) * c)
    p.save("inlay_squares", 0.6)


def inlay_loops():
    """Discs of porphyry and serpentine tied by one white band that winds round them, small pieces between."""
    p = Print(1.6, seed=43); p.r[:] = 0.14
    X, Y_ = p.x, p.y % 0.8 - 0.4
    marbled(p, np.ones_like(X, bool), *MARBLE["white"], seed=11)
    c = 0.8
    i = np.floor(X / c).astype(int) % 2
    u = X % c - c / 2
    s = 0.026
    chk = (np.floor(X / s) + np.floor(p.y / s)) % 2 == 0
    field = np.abs(Y_) < 0.36
    marbled(p, field & chk, *MARBLE["red"], seed=12); marbled(p, field & ~chk, *MARBLE["yellow"], seed=13)
    seams(p, np.where(field, np.minimum(np.abs((X / s) % 1 - 0.5) - 0.5, np.abs((p.y / s) % 1 - 0.5) - 0.5), 1) * s, 0.0006)
    d = np.hypot(u, Y_)
    tie = np.abs(np.abs(Y_) - 0.0) + 9
    ringd = np.abs(d - 0.315) - 0.045
    link = np.abs(np.hypot((X + c / 2) % c - c / 2, Y_) - 0.085) - 0.045
    marbled(p, (link < 0), *MARBLE["white"], seed=14); marbled(p, np.hypot((X + c / 2) % c - c / 2, Y_) < 0.04, *MARBLE["green"], seed=15)
    marbled(p, (ringd < 0), *MARBLE["white"], seed=16)
    for k, m in enumerate(("porphyry", "green")):
        marbled(p, (d < 0.27) & (i == k), *MARBLE[m], amount=0.25, seed=17 + k)
    inner = np.abs(d - 0.225) - 0.012
    marbled(p, inner < 0, *MARBLE["white"], seed=19)
    for q in (ringd, inner, np.where(d > 0.36, link, 1), np.where(d > 0.36, np.hypot((X + c / 2) % c - c / 2, Y_) - 0.04, 1), np.abs(Y_) - 0.36):
        seams(p, q)
    p.save("inlay_loops", 0.6)


def inlay_lozenge():
    """Three tones of small lozenges: every one of them reads as a cube."""
    p = Print(1.2, seed=45); p.r[:] = 0.14
    rows = 8; row = 1.2 / rows; wide = 1.2 / 7
    marbled(p, np.ones_like(p.x, bool), *MARBLE["white"], seed=21)
    j = np.floor(p.y / row)
    near = np.full(p.x.shape, 9.0)
    parts = []
    for dj in (0, -1):
        jj = j + dj
        x, y = (p.x / wide + 0.5 * (jj % 2)) % 1 - 0.5, p.y / row - jj
        top = both(np.abs(x) - 0.5, np.abs(y - 1.0) - (1 / 3) * (1 - 2 * np.abs(x)))
        body = both(np.abs(x) - 0.5, both(y - (1.0 - (1 / 3) * (1 - 2 * np.abs(x))), (1 / 3) * (2 * np.abs(x)) - y))
        parts.append((x, top, body))
    dark, mid = np.zeros_like(near, bool), np.zeros_like(near, bool)
    for x, top, body in parts:
        dark |= (body < 0) & (x <= 0); mid |= (body < 0) & (x > 0); dark &= ~(top < 0); mid &= ~(top < 0)
        near = np.minimum(near, np.where(body < 0.02, np.minimum(np.abs(body) * row * 0.8, np.abs(x) * wide), np.where(top < 0.02, np.abs(top) * row * 0.8, 9)))
    marbled(p, dark, *MARBLE["black"], amount=0.3, seed=22); marbled(p, mid, *MARBLE["grey"], amount=0.3, seed=23)
    seams(p, near)
    p.save("inlay_lozenge", 0.6)


# ------------------------------------------------------------------ rush mats
def tatami():
    """Rush woven over cords: a fine rib every 1.4 cm across, the stalks along x. The bindings are parts of the recipe."""
    p = Print(0.45, ground="#c0b48c", seed=51)
    stalk = 0.45 / 260
    v = p.y / stalk
    row = np.floor(v)
    tone = np.random.default_rng(5).normal(0, 1, 300)[row.astype(int) % 260]
    rib = p.x / (0.45 / 30)
    f = (rib % 1) - 0.5
    over = np.where((row + np.floor(rib)) % 2 == 0, 1, -1)
    p.z = 0.00045 * np.cos(math.pi * f * 1.0) * (0.75 + 0.25 * over) + 0.00022 * np.cos(2 * math.pi * (v % 1 - 0.5))
    p.tone(0.09 * tone + 0.10 * np.cos(math.pi * f) - 0.07 + 0.05 * p.cloud(0.2) - 0.12 * (np.abs(f) > 0.44))
    p.r[:] = 0.72; p.o = 0.72 + 0.28 * np.cos(math.pi * f)
    p.save("tatami")


ALL = {n: f for n, f in list(globals().items()) if callable(f) and n.split("_")[0] in ("hydraulic", "azulejo", "mosaic", "inlay", "tatami")}
if __name__ == "__main__":
    sys.modules.setdefault("make_pattern_textures", sys.modules["__main__"])
    try:
        from make_wall_prints import MORE
        ALL.update(MORE)
        from make_wall_skins import SKINS
        ALL.update(SKINS)
    except ImportError:
        pass
    for name in sys.argv[1:] or ALL:
        ALL[name]()
