"""Faces of walls, drawn here from nothing: brick laid in patterns, concrete printed in ribbons, pebbles set in concrete, a vase in glazed tile.
Called by tools/make_pattern_textures.py, which writes <name>_{colour,normal,orm}.jpg. Brick pictures are 1.5 m each way: 24 courses of 6.25 cm."""
import math

import numpy as np
from scipy.ndimage import gaussian_filter

from make_pattern_textures import Print, disc, lin
from make_wall_prints import Beast

ROW, HEAD = 0.0625, 0.1875
rnd = lambda a, b, c=0: np.modf(np.abs(np.sin(a * 127.1 + b * 311.7 + c * 74.7) * 43758.5453))[0]
KILN = {"red": ("#8e4a35", "#a2583f", "#7d3e2e", "#96543f"), "dark": ("#3f3230", "#4a3a37", "#352b2b"), "cream": ("#cdb48a", "#d6c29b", "#c0a377"), "buff": ("#b98d5f", "#c49a6c", "#aa7d52")}


def kiln(name, pick):
    c = np.array([lin(q) for q in KILN[name]])
    return c[np.floor(pick * len(c)).astype(int) % len(c)]


def lay(p, u, v, long_, high, ident, colour, joint=0.010, proud=0.0):
    """Bricks: u, v run from 0 inside each brick, `ident` two numbers a brick, `colour` a picture of its paint."""
    e = np.minimum(np.minimum(u, long_ - u), np.minimum(v, high - v)) - joint / 2
    e = e + 0.0007 * p.cloud(0.02, 2)  # edges that crumble a little
    a, b = ident
    body = e > 0
    tone = 0.80 + 0.36 * rnd(a, b, 3)
    grain = p.cloud(0.010, 3)
    c = colour * tone[..., None] * (1 + 0.16 * grain + 0.12 * p.cloud(0.06, 2))[..., None]
    p.c = np.where(body[..., None], c, lin("#b8ab95") * (1 + 0.14 * grain)[..., None])
    lean = (rnd(a, b, 5) - 0.5) * 0.05 * (v - high / 2) + (rnd(a, b, 6) - 0.5) * 0.02 * (u - long_ / 2)
    p.z = np.where(body, 0.0062 * np.clip(e / 0.005, 0, 1) ** 0.55 + lean + 0.0007 * grain + proud, 0.0009 * grain)
    p.o = np.where(body, 0.82 + 0.18 * np.clip(e / 0.006, 0, 1), 0.55)
    p.r = np.where(body, 0.86 + 0.05 * grain, 0.96)


def flemish(p):
    """A long brick and a short one by turns, the short ones over the middle of the long: numbers of each and the place within it."""
    r = np.floor(p.y / ROW)
    x = np.mod(p.x - np.mod(r, 2) * HEAD, 1.5)
    k = np.floor(x / (2 * HEAD)); q = x - k * 2 * HEAD
    short = q > 0.25
    u, l = np.where(short, q - 0.25, q), np.where(short, 0.125, 0.25)
    m = np.where(short, 2 * k + 1, 2 * k) + np.mod(r, 2)  # in steps of 18.75 cm
    return r, m, short, u, p.y - r * ROW, l


def brick_flemish():
    p = Print(1.5, seed=51)
    r, m, short, u, v, l = flemish(p)
    lay(p, u, v, l, ROW, (r % 24, m % 8 + 20 * short), kiln("red", rnd(r % 24, m % 8, 1)))
    p.save("brick_flemish")


def brick_diamonds():
    """Short bricks throughout, burnt ones in lines that cross: a diamond every 75 cm, a single one in the middle of each."""
    p = Print(1.5, seed=52)
    r = np.floor(p.y / ROW); x = np.mod(p.x - np.mod(r, 2) * 0.0625, 1.5); k = np.floor(x / 0.125)
    half = 2 * k + np.mod(r, 2)
    dark = (np.mod(half + r, 12) < 2) | (np.mod(half - r, 12) < 2) | ((np.mod(half, 12) == 6) & (np.mod(r, 12) == 0))
    lay(p, x - k * 0.125, p.y - r * ROW, 0.125, ROW, (r % 24, k), np.where(dark[..., None], kiln("dark", rnd(r % 24, k, 1)), kiln("red", rnd(r % 24, k, 1))))
    p.r = np.where(dark, p.r - 0.35, p.r)
    p.save("brick_diamonds")


def brick_bands():
    p = Print(1.5, seed=53)
    r = np.floor(p.y / ROW); x = np.mod(p.x - np.mod(r, 2) * 0.125, 1.5); k = np.floor(x / 0.25)
    b = np.mod(r, 12)
    paint = np.where((b == 5) | (b == 7), 1, np.where(b == 6, 2, np.where(b == 0, 1, 0)))
    c = np.where((paint == 1)[..., None], kiln("cream", rnd(r % 24, k, 1)), np.where((paint == 2)[..., None], kiln("dark", rnd(r % 24, k, 1)), kiln("red", rnd(r % 24, k, 1))))
    lay(p, x - k * 0.25, p.y - r * ROW, 0.25, ROW, (r % 24, k), c); p.save("brick_bands")


def brick_zigzag():
    p = Print(1.5, seed=54)
    r = np.floor(p.y / ROW); x = np.mod(p.x - np.mod(r, 2) * 0.0625, 1.5); k = np.floor(x / 0.125)
    half = 2 * k + np.mod(r, 2); climb = np.abs(np.mod(r, 12) - 6)
    b = np.mod(half + climb, 12)
    c = np.where((b < 2)[..., None], kiln("cream", rnd(r % 24, k, 1)), np.where(((b >= 6) & (b < 8))[..., None], kiln("dark", rnd(r % 24, k, 1)), kiln("red", rnd(r % 24, k, 1))))
    lay(p, x - k * 0.125, p.y - r * ROW, 0.125, ROW, (r % 24, k), c); p.save("brick_zigzag")


def brick_basket():
    p = Print(1.5, seed=55)
    i, j = np.floor(p.x / 0.25), np.floor(p.y / 0.25)
    up = np.mod(i + j, 2) == 1
    a, b = p.x - i * 0.25, p.y - j * 0.25
    u, w = np.where(up, b, a), np.where(up, a, b)
    n = np.floor(w / ROW)
    c = np.where(up[..., None], kiln("red", rnd(i * 7 + n, j, 1)), kiln("buff", rnd(i * 7 + n, j, 1)))
    lay(p, u, w - n * ROW, 0.25, ROW, (i * 7 + n, j + 11 * up), c); p.save("brick_basket")


def printed_ribbons():
    """Concrete from a nozzle: ribbons of 2 cm that bulge, wander a little and carry the grain of the sand; here and there one is a little proud or late."""
    p = Print(1.0, ground="#a7a49d", seed=61)
    n = 50
    wander = 0.0011 * np.sin(2 * np.pi * (p.x * 3 + 0.3)) + 0.0008 * np.sin(2 * np.pi * (p.x * 7 + 0.1)) + 0.0010 * p.cloud(0.10, 2)
    y = np.mod(p.y + wander, 1.0) / (1.0 / n); r = np.floor(y); f = y - r
    out = (rnd(r, 3) - 0.5) * 0.0030 + 0.0016 * np.sin(2 * np.pi * (p.x * (1 + np.floor(rnd(r, 5) * 3)) + rnd(r, 7)))
    round_ = np.sqrt(np.clip(1 - (2 * f - 1) ** 2, 0, 1))
    grain = p.cloud(0.004, 2)
    p.z = 0.0060 * round_ + out + 0.0005 * grain
    p.o = 0.45 + 0.55 * np.clip(round_ * 1.25, 0, 1)
    p.c = lin("#a7a49d") * (0.62 + 0.38 * np.clip(round_ * 1.2, 0, 1) + 0.10 * (rnd(r, 9) - 0.5) + 0.05 * grain + 0.06 * p.cloud(0.25, 2))[..., None]
    p.r[:] = 0.93
    p.save("printed_ribbons")


def pebbles_set():
    """Round pebbles washed out of the face of a concrete panel."""
    p = Print(0.8, ground="#9c968b", seed=62, over=2)
    rng = np.random.default_rng(6)
    grain = p.cloud(0.005, 2)
    p.c = p.c * (1 + 0.12 * grain)[..., None]
    paint = ["#b9ab93", "#8d8172", "#cfc6b5", "#6f675f", "#a98f73", "#9aa09c", "#d9d2c4", "#7d6a58"]
    cell = p.side / p.n
    top = np.zeros_like(p.z)
    for k in range(1500):
        x, y, a = rng.random() * p.side, rng.random() * p.side, rng.random() * math.pi
        r1 = 0.0055 + 0.0085 * rng.random() ** 1.6; r2 = r1 * (0.62 + 0.3 * rng.random()); w = int(r1 / cell) + 2
        ix, iy = np.arange(int(x / cell) - w, int(x / cell) + w) % p.n, np.arange(int((p.side - y) / cell) - w, int((p.side - y) / cell) + w) % p.n
        dx = (np.arange(-w, w) + 0.5) * cell; X, Y = np.meshgrid(dx, dx)
        q = np.sqrt(((X * math.cos(a) + Y * math.sin(a)) / r1) ** 2 + ((-X * math.sin(a) + Y * math.cos(a)) / r2) ** 2)
        h = r2 * 0.55 * np.sqrt(np.clip(1 - q ** 2, 0, 1))
        s = np.ix_(iy, ix); m = h > np.maximum(top[s], 1e-5)
        c = lin(paint[rng.integers(len(paint))]) * (0.8 + 0.4 * rng.random())
        p.c[s] = np.where(m[..., None], c * (0.8 + 0.25 * np.clip(1 - q, 0, 1))[..., None], p.c[s]); top[s] = np.where(m, h, top[s]); p.r[s] = np.where(m, 0.55, p.r[s])
    p.z = top + 0.0004 * grain
    p.o = 0.5 + 0.5 * np.clip(top / 0.003, 0, 1)
    p.save("pebbles_set")


def scroll(b, x, y, r, turns, a0, sense, w, colour, ink):
    """A C-shaped scroll that ends in an eye."""
    pts = [(x + r * (1 - 0.80 * t) * math.cos(a0 + sense * turns * 2 * math.pi * t), y + r * (1 - 0.80 * t) * math.sin(a0 + sense * turns * 2 * math.pi * t)) for t in (k / 14 for k in range(15))]
    b.stroke(pts, [w, w * 0.9, w * 0.5], colour, 0.25, ink); b.dot(*pts[-1], w * 1.3, ink)


def azulejo_vase():
    """Twelve by twelve tiles, 1.68 m: a vase of flowers in a frame of scrolls, cobalt on milk white, one drawing over all of them."""
    b = Beast(1.68, 1.68, 1024)
    ink, mid, pale = "#1c3a7a", "#4f74b4", "#a9bfdc"
    b.c[:] = lin("#e6e9e6"); b.a[:] = True
    c = 0.84
    for s in (-1, 1):  # sprigs, back to front
        X = lambda v: c + s * v
        for pts in (((0.02, 0.80), (0.12, 1.00), (0.24, 1.12)), ((0.03, 0.80), (0.20, 0.92), (0.33, 0.96)), ((0.01, 0.80), (0.05, 1.06), (0.10, 1.22)), ((0.04, 0.80), (0.22, 0.82), (0.34, 0.76))):
            b.stroke([(X(q), y) for q, y in pts], [0.009, 0.007, 0.005], mid, 0.1, ink)
            for t in (0.35, 0.6, 0.8):
                (x0, y0), (x1, y1), (x2, y2) = pts
                qx, qy = (1 - t) ** 2 * x0 + 2 * t * (1 - t) * x1 + t * t * x2, (1 - t) ** 2 * y0 + 2 * t * (1 - t) * y1 + t * t * y2
                for up in (-1, 1):
                    b.stroke([(X(qx), qy), (X(qx + 0.030 * up), qy + 0.030), (X(qx + 0.055 * up), qy + 0.034)], [0.004, 0.015, 0.003], pale if up > 0 else mid, 0.35, ink)
        for x, y, r in ((0.25, 1.14, 0.070), (0.35, 0.975, 0.062), (0.10, 1.245, 0.060), (0.355, 0.755, 0.052)):  # flowers
            for a in range(0, 360, 60):
                t = math.radians(a + 13); b.stroke([(X(x + 0.2 * r * math.cos(t)), y + 0.2 * r * math.sin(t)), (X(x + 0.62 * r * math.cos(t)), y + 0.62 * r * math.sin(t)), (X(x + r * math.cos(t)), y + r * math.sin(t))], [0.010, r * 0.34, r * 0.12], pale, 0.45, ink)
            b.dot(X(x), y, r * 0.30, ink); b.dot(X(x), y, r * 0.20, "#e6e9e6"); b.dot(X(x), y, r * 0.10, mid)
        # frame: scrolls up the side, leaves on them
        scroll(b, X(0.50), 0.36, 0.105, 0.95, math.pi / 2, -s, 0.020, mid, ink); scroll(b, X(0.52), 1.30, 0.095, 0.95, -math.pi / 2, s, 0.018, mid, ink)
        b.stroke([(X(0.50), 0.47), (X(0.56), 0.70), (X(0.50), 0.92), (X(0.52), 1.20)], [0.016, 0.022, 0.020, 0.014], pale, 0.4, ink)
        for y, d in ((0.60, 1), (0.76, -1), (0.92, 1), (1.06, -1)):
            b.stroke([(X(0.53), y), (X(0.53 + 0.05 * d), y + 0.03), (X(0.53 + 0.075 * d), y + 0.10)], [0.012, 0.024, 0.004], mid, 0.4, ink)
        scroll(b, X(0.20), 0.27, 0.085, 0.9, math.pi if s > 0 else 0, s, 0.017, mid, ink); b.stroke([(X(0.02), 0.255), (X(0.14), 0.21), (X(0.36), 0.225), (X(0.47), 0.27)], [0.012, 0.018, 0.016, 0.008], pale, 0.4, ink)
        scroll(b, X(0.22), 1.42, 0.070, 0.9, math.pi if s > 0 else 0, -s, 0.015, mid, ink); b.stroke([(X(0.02), 1.445), (X(0.15), 1.475), (X(0.34), 1.45), (X(0.45), 1.39)], [0.012, 0.018, 0.016, 0.008], pale, 0.4, ink)
    b.stroke([(c, 0.80), (c, 0.90), (c, 1.00)], [0.009, 0.008, 0.007], mid, 0.1, ink)
    for a in range(0, 360, 45):
        t = math.radians(a); b.stroke([(c + 0.02 * math.cos(t), 1.02 + 0.02 * math.sin(t)), (c + 0.06 * math.cos(t), 1.02 + 0.06 * math.sin(t)), (c + 0.105 * math.cos(t), 1.02 + 0.105 * math.sin(t))], [0.012, 0.034, 0.012], pale, 0.45, ink)
    b.dot(c, 1.02, 0.032, ink); b.dot(c, 1.02, 0.022, "#e6e9e6"); b.dot(c, 1.02, 0.010, mid)
    # the vase
    b.stroke([(c - 0.10, 0.335), (c + 0.10, 0.335)], [0.022, 0.022], mid, 0.3, ink); b.stroke([(c, 0.35), (c, 0.41)], [0.045, 0.030], pale, 0.35, ink)
    b.stroke([(c, 0.44), (c, 0.53), (c, 0.63), (c, 0.70)], [0.065, 0.145, 0.135, 0.062], pale, 0.35, ink); b.stroke([(c, 0.70), (c, 0.75), (c, 0.79)], [0.044, 0.050, 0.030], pale, 0.35, ink); b.stroke([(c - 0.085, 0.80), (c + 0.085, 0.80)], [0.015, 0.015], mid, 0.3, ink)
    for s in (-1, 1):
        b.stroke([(c + s * 0.06, 0.76), (c + s * 0.17, 0.77), (c + s * 0.19, 0.67), (c + s * 0.125, 0.60)], [0.011, 0.013, 0.012, 0.008], mid, 0.3, ink)
        b.stroke([(c + s * 0.02, 0.55), (c + s * 0.07, 0.60), (c + s * 0.10, 0.555), (c + s * 0.06, 0.53)], [0.006, 0.012, 0.010, 0.004], mid, 0.3, ink)
    b.dot(c, 0.585, 0.026, mid); b.dot(c, 0.585, 0.014, "#e6e9e6")
    p = Print(1.68, ground="#e6e9e6", seed=63)
    f = np.asarray(b.c); k = p.n
    iy, ix = (np.arange(k) * f.shape[0] / k).astype(int), (np.arange(k) * f.shape[1] / k).astype(int)
    paint = f[np.ix_(iy, ix)]
    wash = 1 + 0.16 * p.cloud(0.05, 3) + 0.08 * np.sin((p.x * 0.8 + p.y) * 260 + 3 * p.cloud(0.2, 1))  # a brush's thick and thin
    blue = np.clip((lin("#e6e9e6") - paint)[..., 0] * 1.6, 0, 1)
    paint = paint * (1 + (wash - 1) * blue)[..., None]
    # the border: two lines and leaves that run all round
    e = np.minimum(np.minimum(p.x, 1.68 - p.x), np.minimum(p.y, 1.68 - p.y))
    along = np.where(np.minimum(p.x, 1.68 - p.x) < np.minimum(p.y, 1.68 - p.y), p.y, p.x)
    wave = 0.070 + 0.022 * np.sin(2 * np.pi * along / 0.28)
    for d, w, col in ((np.abs(e - 0.012), 0.006, ink), (np.abs(e - 0.128), 0.006, ink), (np.abs(e - 0.116), 0.002, mid), (np.abs(e - 0.024), 0.002, mid), (np.abs(e - wave), 0.004, ink)):
        paint = np.where((d < w)[..., None], lin(col) * wash[..., None], paint)
    t = np.mod(along / 0.14 + 0.25, 1) - 0.5; side = np.where(np.mod(np.floor(along / 0.14 + 0.25), 2) == 0, 1, -1)
    leaf = np.hypot(t * 0.14 / 0.034, (e - 0.070 + side * 0.020) / 0.015)
    paint = np.where((leaf < 1)[..., None], np.where((leaf > 0.74)[..., None], lin(ink), lin(mid)) * wash[..., None], paint)
    tx, ty = np.floor(p.x / 0.14), np.floor(p.y / 0.14)
    u, v = p.x - tx * 0.14, p.y - ty * 0.14
    q = np.minimum(np.minimum(u, 0.14 - u), np.minimum(v, 0.14 - v)) + 0.0005 * p.cloud(0.012, 2)
    paint = paint * (0.95 + 0.09 * rnd(tx, ty, 1))[..., None] * np.stack([1 + 0.02 * (rnd(tx, ty, 2) - 0.5), np.ones_like(u), 1 + 0.05 * (rnd(tx, ty, 3) - 0.5)], -1)
    p.c = np.where((q < 0.0010)[..., None], lin("#b9b4a6"), paint)
    p.z = np.where(q < 0.0010, -0.0008, 0.0010 * np.clip(q / 0.004, 0, 1) ** 0.5 + 0.00025 * p.cloud(0.05, 2)) + 0.012 * ((rnd(tx, ty, 4) - 0.5) * (u - 0.07) + (rnd(tx, ty, 5) - 0.5) * (v - 0.07))
    p.r = np.where(q < 0.0010, 0.9, 0.13 + 0.05 * np.clip(p.cloud(0.03, 2), 0, 1))
    p.save("azulejo_vase")


SKINS = {n: f for n, f in list(globals().items()) if callable(f) and n in ("brick_flemish", "brick_diamonds", "brick_bands", "brick_zigzag", "brick_basket", "printed_ribbons", "pebbles_set", "azulejo_vase")}
