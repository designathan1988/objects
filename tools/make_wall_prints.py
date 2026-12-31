"""Wallpapers, a woven hanging, wall paintings, a painted sky, a prayer rug: own drawings, with the tools of make_pattern_textures.py (through which it is run) and carve.py."""
import math
import os

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

import carve
import carve_world
from make_pattern_textures import OUT, Print, both, box_, disc, lin, petal, ring, star, turned

R = math.radians


def captured(draw):
    """The heights of a carved ornament, before they become a picture."""
    kept, save = {}, carve.Field.save
    carve.Field.save = lambda f, name, *a, **k: kept.update(z=np.where(f.z > carve.NONE + 1, f.z, np.nan), f=f)
    try:
        draw()
    finally:
        carve.Field.save = save
    return kept["z"]


def fit(a, n):
    return np.asarray(Image.fromarray(np.nan_to_num(a, nan=-9).astype(np.float32)).resize((n, n), Image.BILINEAR))


def dab(p, cx, cy, reach, paint):
    """`paint(x, y, slice)` for the part of the picture about (cx, cy), again wherever it runs over an edge."""
    k = p.n / p.side
    for ox in (-p.side, 0, p.side):
        for oy in (-p.side, 0, p.side):
            x0, y0 = cx + ox, cy + oy
            c0, c1 = max(0, int((x0 - reach) * k)), min(p.n, int((x0 + reach) * k) + 1)
            r0, r1 = max(0, int((p.side - y0 - reach) * k)), min(p.n, int((p.side - y0 + reach) * k) + 1)
            if c1 > c0 and r1 > r0:
                s = (slice(r0, r1), slice(c0, c1))
                paint(p.x[s] - x0, p.y[s] - y0, s)


def leaf(p, x, y, way, long_, wide, colour, vein, edge=None, bend=0.0, veins=6):
    """A painted leaf from its foot at (x, y), `way` degrees from up: a dark edge, a light rib, slanting veins, lighter to one side."""
    def paint(u, v, s):
        u, v = turned(u, v, -way)
        t = v / long_
        u = u - bend * long_ * 4 * t * (1 - t)
        half = wide * np.sin(np.pi * np.clip(t, 0, 1) ** 0.8) ** 0.9 + 1e-9
        q = np.abs(u) / half
        m = (t > 0) & (t < 1) & (q < 1)
        c = lin(colour) * (0.92 + 0.20 * (u > 0) + 0.10 * (1 - q))[..., None]
        slant = np.abs(((t - 0.35 * q * wide / long_ * 2) * veins) % 1 - 0.5) * 2
        rib = (np.abs(u) < 0.0011 + wide * 0.03) | ((slant > 0.90) & (q < 0.85))
        c = np.where(rib[..., None], lin(vein), c)
        if edge:
            c = np.where((q > 1 - min(0.35, 0.0016 / wide))[..., None], lin(edge), c)
        p.c[s] = np.where(m[..., None], c, p.c[s])
    dab(p, x, y, long_ * (1.05 + abs(bend)), paint)


def bloom(p, x, y, r, petals, colour, heart, edge=None, turn=0.0, inner=None):
    def paint(u, v, s):
        for lap, (rr, c, a0) in enumerate(((r, colour, 0), (r * 0.62, inner or colour, 180 / petals))):
            for k in range(petals):
                d = petal(u, v, 360 / petals * k + turn + a0, 0.02 * r, rr, rr * 1.75 / petals)
                m = d < 0
                q = np.hypot(u, v) / rr
                p.c[s] = np.where(m[..., None], lin(c) * (0.72 + 0.42 * q)[..., None], p.c[s])
                if edge:
                    p.c[s] = np.where((m & (d > -0.0011))[..., None], lin(edge), p.c[s])
        d = np.hypot(u, v) - r * 0.17
        p.c[s] = np.where((d < 0)[..., None], lin(heart), p.c[s])
    dab(p, x, y, r * 1.1, paint)


def line(p, points, wide, colour, end=None):
    """A painted line through places (x, y) in metres."""
    n = len(points) - 1
    for k in range(n):
        (x0, y0), (x1, y1) = points[k], points[k + 1]
        w = wide if end is None else wide + (end - wide) * k / n
        mx, my, l = (x0 + x1) / 2, (y0 + y1) / 2, math.hypot(x1 - x0, y1 - y0)
        def paint(u, v, s):
            ux, uy = (x1 - x0) / (l + 1e-9), (y1 - y0) / (l + 1e-9)
            t = np.clip(u * ux + v * uy, -l / 2, l / 2)
            m = np.hypot(u - t * ux, v - t * uy) < w
            p.c[s] = np.where(m[..., None], lin(colour), p.c[s])
        dab(p, mx, my, l / 2 + w * 2, paint)


def smooth(points, n=10):
    m = (len(points) - 1) * n
    return [(carve.curve([q[0] for q in points], k / m), carve.curve([q[1] for q in points], k / m)) for k in range(m + 1)]


def papered(p, name, rough=0.82, weave=False):
    p.tone(0.025 * p.cloud(0.25)); p.r[:] = rough
    if weave:
        t = 0.0009
        p.z = 0.00008 * (np.sin(2 * np.pi * p.x / t / 2) * np.sin(2 * np.pi * p.y / t / 2))
    else:
        p.z = 0.00004 * p.cloud(0.004, 2)
    p.save(name)


# ------------------------------------------------------------------ wallpapers
def wallpaper_damask():
    """One colour, the figure lighter than its ground and drawn in with a darker line."""
    z = fit(captured(carve_world.arabesque), 2048)
    p = Print(0.64, ground="#40594f", seed=61)
    m = z > -0.085
    gy, gx = np.gradient(gaussian_filter(np.where(m, z, -0.1), 3))
    slope = np.hypot(gx, gy)
    p.fill(m, "#7f9684"); p.c = np.where((m & (slope > np.percentile(slope[m], 78)))[..., None], lin("#4e6a5d"), p.c); p.c = np.where((m & (z > 0.10))[..., None], lin("#93a896"), p.c)
    p.r[:] = np.where(m, 0.45, 0.8); q = p.r.copy(); papered(p, "wallpaper_damask"); p.r = q


def wallpaper_leaves():
    """Long leaves that lie over one another on winding stems, a pale flower here and there."""
    p = Print(0.53, ground="#23332c", seed=63)
    rng = np.random.default_rng(63)
    greens = (("#5d7350", "#a8b48a", "#1a2620"), ("#46613f", "#93a578", "#1a2620"), ("#75855a", "#c0c597", "#1a2620"), ("#3d5650", "#86a094", "#1a2620"))
    for i in range(70):  # leaves far behind
        leaf(p, *rng.uniform(0, 0.53, 2), rng.uniform(0, 360), rng.uniform(0.05, 0.08), rng.uniform(0.010, 0.015), "#31473b", "#46604f", None, rng.uniform(-0.1, 0.1))
    for s in range(3):
        x0 = 0.53 / 3 * (s + 0.5)
        stem = [(x0 + 0.055 * math.sin(2 * math.pi * (t + s / 3)), 0.53 * t) for t in (k / 60 for k in range(-3, 64))]
        line(p, stem, 0.0026, "#8a7a4e")
        for k in range(15):
            t = (k + 0.5 * s) / 15
            x, y = x0 + 0.055 * math.sin(2 * math.pi * (t + s / 3)), 0.53 * t
            side = 1 if k % 2 else -1
            g = greens[(k + s) % 4]
            leaf(p, x, y, side * (48 + 20 * rng.random()) + 24 * math.cos(2 * math.pi * (t + s / 3)), 0.092 + 0.022 * rng.random(), 0.0165 + 0.004 * rng.random(), *g, bend=-side * 0.12, veins=9)
        for k in range(3):
            t = (k + 0.33 * s + 0.2) / 3
            bloom(p, x0 + 0.055 * math.sin(2 * math.pi * (t + s / 3)) + 0.012, 0.53 * t, 0.026, 6, "#d9c7a4", "#b0713a", "#5a4630", turn=20 * k, inner="#e9dcc0")
    papered(p, "wallpaper_leaves")


def wallpaper_sprig():
    """Small sprigs in a half drop on cream, a fine dotted line between."""
    p = Print(0.53, ground="#eee6d3", seed=65)
    c = 0.53 / 6
    for i in range(6):
        for j in range(6):
            x, y = (i + 0.5) * c, (j + 0.5 * (i % 2) + 0.4) * c
            f = 1 if (i + j) % 2 else -1
            line(p, smooth([(x - 0.010 * f, y - 0.024), (x - 0.002 * f, y - 0.008), (x, y + 0.010)]), 0.0008, "#6f7c57")
            for a, l, h in ((-58, 0.016, -0.014), (52, 0.017, -0.008), (-40, 0.013, -0.002)):
                leaf(p, x - 0.004 * f, y + h, a * f, l, 0.0034, "#7d8c64", "#a3ad86", None, 0.08 * f, 4)
            bloom(p, x, y + 0.013, 0.0105, 5, ("#b5655a", "#5f7fa0", "#c79a4c")[(i // 2 + j) % 3], "#efe3b8", inner="#dcb0a0" if (i // 2 + j) % 3 == 0 else None)
            bloom(p, x + 0.014 * f, y - 0.004, 0.0052, 5, "#c98b7c", "#efe3b8")
    for i in range(6):
        for k in range(24):
            y = 0.53 * (k + 0.5) / 24
            dab(p, i * c, y, 0.002, lambda u, v, s: p.c.__setitem__(s, np.where((np.hypot(u, v) < 0.0009)[..., None], lin("#b9a988"), p.c[s])))
    papered(p, "wallpaper_sprig")


def wallpaper_stripe():
    """Broad stripes, on every second one a garland that climbs."""
    p = Print(0.53, ground="#e9e2d2", seed=67)
    c = 0.53 / 4
    k = np.floor(p.x / (c / 2)).astype(int) % 2
    p.fill(k == 0, "#8fa3a3")
    e = np.minimum(p.x % (c / 2), c / 2 - p.x % (c / 2))
    p.fill((e > 0.0035) & (e < 0.0048) & (k == 0), "#e9e2d2"); p.fill((e > 0.0035) & (e < 0.0044) & (k == 1), "#5f7676")
    for i in range(4):
        x0 = (i + 0.75) * c
        line(p, [(x0 + 0.009 * math.sin(2 * math.pi * 3 * t + i), 0.53 * t) for t in (q / 90 for q in range(-2, 93))], 0.0010, "#6b7a56")
        for q in range(24):
            t = (q + 0.5) / 24
            s = 1 if q % 2 else -1
            leaf(p, x0 + 0.009 * math.sin(2 * math.pi * 3 * t + i), 0.53 * t, s * 58, 0.017, 0.0040, "#74855c", "#a2ad82", None, -0.10 * s, 4)
        for q in range(6):
            t = (q + 0.5) / 6 + 0.04
            bloom(p, x0 + 0.009 * math.sin(2 * math.pi * 3 * t + i), 0.53 * t, 0.0115, 7, "#b46a5c", "#e8d9a8", "#8b4a40", inner="#cf9384")
    papered(p, "wallpaper_stripe")


def wallpaper_fans():
    """Fans of gilt lines, scale over scale, on dark blue-green: the nineteen-twenties."""
    p = Print(0.6, ground="#173338", seed=69)
    w, h = 0.6 / 6, 0.6 / 14
    done = np.zeros((p.n, p.n), bool)
    gold = np.zeros((p.n, p.n), bool)
    for j in range(-2, 16):  # the lower ones lie over the upper ones
        jj = np.full((p.n, p.n), j)
        x = (p.x / w + 0.5 * (j % 2)) % 1 - 0.5
        y = p.y - j * h
        r = np.hypot(x * w, y)
        m = (r < w * 0.565) & (y > -0.0) & ~done
        a = np.degrees(np.arctan2(x * w, y + 1e-9))
        rays = np.abs(((a + 90) / 15) % 1 - 0.5) < 0.5 - 0.5 + 0.055 * (w * 0.5 / np.maximum(r, 0.012))
        rim = (r > w * 0.565 - 0.0022) | (np.abs(r - w * 0.46) < 0.0008) | ((rays) & (r > w * 0.10) & (r < w * 0.46)) | (np.abs(r - w * 0.10) < 0.0009)
        tone = 0.75 + 0.7 * r / w
        p.c = np.where(m[..., None], np.where(rim[..., None], lin("#c6a560"), lin("#1f454a") * tone[..., None]), p.c)
        gold |= m & rim
        done |= m
    p.tone(0.03 * p.cloud(0.2)); p.r[:] = np.where(gold, 0.35, 0.7); p.z = np.where(gold, 0.00012, 0) + 0.00003 * p.cloud(0.004, 2)
    p.save("wallpaper_fans")


def bird(p, x, y, size, face=1, body="#5e7f94", wing="#3d5a70", breast="#d9b27a", way=0.0):
    """A small bird that sits, seen from the side."""
    def paint(u, v, s):
        u, v = turned(u * face, v, way); u, v = u / size, v / size
        put = lambda d, c, shade=0.0: p.c.__setitem__(s, np.where((d < 0)[..., None], lin(c) * (1 + shade * np.clip(v * 2, -0.6, 0.6))[..., None], p.c[s]))
        put(petal(u + 0.30, v + 0.06, -68, 0.05, 0.95, 0.075), wing)  # tail
        put(np.hypot((u * 0.94 + v * 0.34) / 0.44, (-u * 0.34 + v * 0.94) / 0.25) - 1, body, 0.35)
        put(np.hypot((u - 0.10) / 0.27, (v + 0.10) / 0.19) - 1, breast, 0.3)
        put(np.hypot((u - 0.37) / 0.17, (v - 0.27) / 0.155) - 1, body, 0.35)
        put(petal(u + 0.02 - 0.18, v - 0.10, -108, 0.0, 0.66, 0.13), wing, 0.3)
        for k in range(3):
            put(petal(u + 0.02 - 0.18, v - 0.07 + 0.05 * k, -112 - 5 * k, 0.12, 0.60 - 0.06 * k, 0.018), "#a9bfca")
        put(petal(u - 0.51, v - 0.275, 96, 0.0, 0.17, 0.030), "#54483a")  # beak
        put(np.hypot(u - 0.42, v - 0.31) - 0.026, "#16181a")
        for k in (0.04, 0.12):
            put(both(np.abs(u - k) - 0.012, np.abs(v + 0.34) - 0.11), "#54483a")
    dab(p, x, y, size * 1.4, paint)


def blossomed(p, seed, x0, y0, way, long_, wide, depth=0, bark="#6b5545", petals=("#e9d3cc", "#dfb6ad"), heart="#a8543c", leaves="#7b8b62"):
    """A branch that forks, blossom and buds along it."""
    rng = np.random.default_rng(seed)
    pts, a, x, y = [(x0, y0)], way, x0, y0
    n = 9
    for k in range(n):
        a += rng.normal(0, 13)
        x, y = x + long_ / n * math.sin(R(a)), y + long_ / n * math.cos(R(a))
        pts.append((x, y))
        if depth < 2 and k in (2, 4, 6):
            blossomed(p, seed * 7 + k + depth, x, y, a + (42 if (k // 2) % 2 else -42) + rng.normal(0, 8), long_ * (0.50 - 0.02 * k), wide * 0.55, depth + 1, bark, petals, heart, leaves)
    line(p, smooth(pts, 5), wide, bark, wide * 0.3)
    for k in range(2, n + 1):
        px, py = pts[k]
        if rng.random() < 0.72:
            leaf(p, px, py, a + rng.uniform(-80, 80), 0.022, 0.0052, leaves, "#a9b48c", None, 0.08, 4)
        if rng.random() < 0.62:
            bloom(p, px + rng.normal(0, 0.004), py + rng.normal(0, 0.004), rng.uniform(0.010, 0.0155), 5, petals[0], heart, "#b98d84", turn=rng.uniform(0, 72), inner=petals[1])


def wallpaper_birds():
    """Flowering branches and small birds on a pale blue-green ground, in the Chinese manner."""
    p = Print(0.80, ground="#b9c9c0", seed=71)
    blossomed(p, 5, 0.12, -0.04, 12, 0.62, 0.0052); blossomed(p, 9, 0.44, -0.06, 14, 0.66, 0.0050); blossomed(p, 12, 0.76, -0.06, -14, 0.50, 0.0044)
    bird(p, 0.235, 0.335, 0.052, 1); bird(p, 0.585, 0.565, 0.050, -1, "#a4664e", "#6b4236", "#e0c49a"); bird(p, 0.655, 0.235, 0.046, 1, "#c2a24e", "#7d6a35", "#eadfae")
    papered(p, "wallpaper_birds", weave=True)


# ------------------------------------------------------------------ a woven hanging: its flowery ground, and what stands on it
def woven(c, size=0.0042, n=1024, side=1.0, seed=3):
    """Weft: every line goes over and under the warp; colour changes by whole threads."""
    k = max(2, round(size / side * n))
    rows = np.arange(n) // (k // 2) * (k // 2)
    cols = np.arange(n)
    return c[np.clip(rows, 0, n - 1)][:, cols]


def millefleurs():
    p = Print(1.0, ground="#26343a", seed=73)
    rng = np.random.default_rng(73)
    grid = [(i, j) for i in range(9) for j in range(9)]
    pal = (("#c4574a", "#e2b25a"), ("#d9cba6", "#c98a3c"), ("#7b93ab", "#e2d9b8"), ("#cf8f7e", "#e2b25a"), ("#c9a24e", "#8c4a33"))
    for i, j in grid:
        x, y = (i + 0.5 + 0.5 * (j % 2) + rng.normal(0, 0.12)) / 9, (j + 0.5 + rng.normal(0, 0.12)) / 9
        c, h = pal[rng.integers(5)]
        kind = rng.integers(3)
        for a, l in ((-62, 0.036), (58, 0.034), (-24, 0.044), (22, 0.040)):
            leaf(p, x, y - 0.024, a + rng.normal(0, 8), l, 0.0072, "#5f7757", "#93a27a", "#1c272a", 0.06, 4)
        if kind == 0:
            line(p, [(x, y - 0.024), (x, y + 0.012)], 0.0011, "#6b8062"); bloom(p, x, y + 0.018, 0.019, 6, c, h, "#1c272a")
        elif kind == 1:
            for dx, dy, r in ((0, 0.024, 0.012), (-0.017, 0.010, 0.0105), (0.017, 0.012, 0.0105)):
                line(p, [(x, y - 0.024), (x + dx, y + dy)], 0.0010, "#6b8062"); bloom(p, x + dx, y + dy, r, 5, c, h, "#1c272a")
        else:
            for k in range(5):
                line(p, [(x, y - 0.024), (x + 0.004, y + 0.034)], 0.0010, "#6b8062"); bloom(p, x + 0.0055 * (-1) ** k, y - 0.006 + 0.0105 * k, 0.0082 - 0.0008 * k, 5, c, h)
    fibre(p, "millefleurs")


def fibre(p, name, fade=0.16):
    """Turns a painting into wool: colour by whole threads, ribs of the warp, faded unevenly."""
    n, rib, weft = p.n, p.side / 230, p.side / 460
    k = max(1, int(round(weft / p.side * n)))
    r = (np.arange(n) // k * k + k // 2).clip(0, n - 1)
    p.c = p.c[r]
    p.c = p.c * (1 - fade) + fade * p.c.mean((0, 1)) * 1.1
    p.tone(0.07 * p.rng.standard_normal(n // k + 2)[np.arange(n) // k][:, None] * np.ones((1, n)) + 0.09 * p.cloud(p.side * 0.4) + 0.05 * p.cloud(p.side * 0.01, 2))
    a = np.cos(2 * np.pi * p.x / rib)
    b = np.cos(2 * np.pi * p.y / weft)
    p.z = 0.00032 * a + 0.00018 * b
    p.o = 0.80 + 0.20 * (a * 0.5 + 0.5); p.tone(0.05 * a); p.r[:] = 0.93
    p.save(name)


class Beast:
    """An animal of a woven hanging, drawn in strokes of changing width; the later lie over the earlier."""

    def __init__(s, wide, high, px=1024):
        s.wide, s.high, s.k = wide, high, 2 * px / max(wide, high)
        s.w, s.h = round(wide * s.k), round(high * s.k)
        s.x, s.y = np.meshgrid((np.arange(s.w) + 0.5) / s.k, high - (np.arange(s.h) + 0.5) / s.k)
        s.c, s.a = np.zeros((s.h, s.w, 3)), np.zeros((s.h, s.w), bool)

    def stroke(s, points, widths, colour, light=0.30, edge="#2a211c", hatch=0.0, open_=0.0):
        pts = smooth(points, 10) if len(points) > 2 else [(points[0][0] + (points[1][0] - points[0][0]) * t, points[0][1] + (points[1][1] - points[0][1]) * t) for t in (k / 10 for k in range(11))]
        n = len(pts)
        ws = [carve.curve(widths, k / (n - 1)) for k in range(n)]
        g = max(ws) + 0.01  # only the part of the picture the stroke crosses
        cut = lambda v, lo, hi: slice(max(0, int(lo * s.k)), max(0, min(v, int(hi * s.k) + 2)))
        win = (cut(s.h, s.high - max(q[1] for q in pts) - g, s.high - min(q[1] for q in pts) + g), cut(s.w, min(q[0] for q in pts) - g, max(q[0] for q in pts) + g))
        X, Y, old, was = s.x[win], s.y[win], s.c[win], s.a[win]
        if not X.size:
            return
        best, at, off, far = np.full(X.shape, 9.0), np.zeros(X.shape), np.zeros(X.shape), np.zeros(X.shape)
        for k in range(n - 1):
            (x0, y0), (x1, y1) = pts[k], pts[k + 1]
            l = math.hypot(x1 - x0, y1 - y0) + 1e-9
            ux, uy = (x1 - x0) / l, (y1 - y0) / l
            t = np.clip((X - x0) * ux + (Y - y0) * uy, 0, l)
            dx, dy = X - x0 - t * ux, Y - y0 - t * uy
            w = ws[k] + (ws[k + 1] - ws[k]) * t / l
            q = np.hypot(dx, dy) / np.maximum(w, 1e-4)
            m = q < best
            best = np.where(m, q, best); at = np.where(m, dy / np.maximum(w, 1e-4) - 0.25 * dx / np.maximum(w, 1e-4), at); off = np.where(m, w * (1 - q), off); far = np.where(m, (k + t / l) / (n - 1), far)
        m = best < 1
        step = np.round(np.clip(at, -1, 1) * 3) / 3  # the weaver has a few shades, no more
        c = lin(colour) * (1 + light * step)[..., None]
        if hatch:
            c = c * (1 - hatch * (np.sin((X * 0.6 + Y) * 170) > 0.55))[..., None]
        c = np.where(((off < 0.0065) & (far >= open_))[..., None], lin(edge), c)
        if open_:  # where a limb grows out of the body its shade runs into the body's
            soft = np.clip(1 - far / open_, 0, 1) * np.clip(1 - off / (max(widths) * 0.8), 0, 1)
            c = np.where((was & m)[..., None], c * (1 - soft[..., None]) + old * soft[..., None], c)
        s.c[win], s.a[win] = np.where(m[..., None], c, old), was | m

    def dot(s, x, y, r, colour):
        m = np.hypot(s.x - x, s.y - y) < r
        s.c, s.a = np.where(m[..., None], lin(colour), s.c), s.a | m

    def save(s, name):
        rng = np.random.default_rng(1)
        k = 6
        r = (np.arange(s.h) // k * k + k // 2).clip(0, s.h - 1)
        c, a = s.c[r], s.a[r]
        c = c * (0.88 + 0.08 * rng.standard_normal(s.h // k + 2)[np.arange(s.h) // k])[:, None, None] * 1.0
        c = c * (0.93 + 0.07 * np.cos(2 * np.pi * np.arange(s.w) / 9))[None, :, None]
        mean = c[a].mean(0)
        c = np.where(a[..., None], c * 0.86 + 0.14 * mean, mean)
        im = np.dstack([np.clip(c, 0, 0.97) ** (1 / 2.2), a.astype(float)])
        im = Image.fromarray(np.uint8(im * 255 + 0.5), "RGBA").resize((s.w // 2, s.h // 2), Image.LANCZOS)
        im.save(os.path.join(OUT, f"card_woven_{name}.png"), optimize=True); print("card_woven_" + name, im.size)


def woven_stag():
    b = Beast(1.5, 1.5)
    hide, dark, pale = "#a8683c", "#7c4a2c", "#d8b483"
    for x, dx in ((0.52, -0.03), (1.00, 0.05)):  # the legs that stand behind
        b.stroke([(x + 0.02, 0.62), (x + 0.03 + dx, 0.40), (x + 0.01 + dx, 0.24), (x + 0.02 + dx, 0.06)], [0.075, 0.042, 0.026, 0.022], dark); b.stroke([(x + 0.01 + dx, 0.05), (x + 0.05 + dx, 0.035)], [0.026, 0.020], "#2e2620")
    b.stroke([(0.36, 0.78), (0.28, 0.80), (0.25, 0.73)], [0.030, 0.034, 0.012], pale)  # tail
    b.stroke([(0.44, 0.74), (0.62, 0.74), (0.80, 0.73), (0.98, 0.76), (1.05, 0.80)], [0.125, 0.150, 0.135, 0.150, 0.120], hide)
    b.stroke([(1.00, 0.78), (1.10, 0.92), (1.17, 1.05)], [0.140, 0.095, 0.070], hide, open_=0.5)
    b.stroke([(0.56, 0.625), (0.76, 0.605), (0.92, 0.640)], [0.02, 0.034, 0.02], pale, edge=pale)
    b.stroke([(1.04, 0.72), (1.12, 0.86), (1.20, 0.98)], [0.030, 0.034, 0.024], pale, edge=pale)
    for x, k in ((0.42, 0), (1.05, 1)):  # those in front, the fore one lifted
        if k == 0:
            b.stroke([(x + 0.02, 0.72), (x - 0.03, 0.50), (x - 0.06, 0.34), (x - 0.02, 0.20), (x - 0.02, 0.06)], [0.125, 0.070, 0.036, 0.026, 0.023], hide, open_=0.42); b.stroke([(x - 0.02, 0.05), (x + 0.03, 0.035)], [0.028, 0.020], "#2e2620")
        else:
            b.stroke([(x, 0.70), (x + 0.07, 0.52), (x + 0.17, 0.46), (x + 0.15, 0.32), (x + 0.12, 0.25)], [0.090, 0.050, 0.030, 0.023, 0.020], hide, open_=0.40); b.stroke([(x + 0.12, 0.245), (x + 0.11, 0.21)], [0.026, 0.020], "#2e2620")
    b.stroke([(1.13, 1.08), (1.22, 1.09), (1.33, 1.045), (1.37, 1.03)], [0.068, 0.070, 0.046, 0.034], hide)  # head
    b.stroke([(1.24, 1.055), (1.35, 1.015)], [0.022, 0.022], pale, edge=pale); b.dot(1.385, 1.035, 0.018, "#2e2620"); b.dot(1.235, 1.115, 0.016, "#1d1814"); b.dot(1.239, 1.119, 0.005, "#e8dcc0")
    b.stroke([(1.12, 1.12), (1.05, 1.165), (1.01, 1.17)], [0.022, 0.030, 0.008], pale)  # ear
    horn = "#cdb283"
    for s_, x0 in ((-0.75, 1.150), (0.9, 1.195)):  # antlers: a beam that sweeps back and up, tines from its fore side
        beam = [(x0, 1.15), (x0 - 0.05 + 0.04 * s_, 1.23), (x0 - 0.07 + 0.10 * s_, 1.33), (x0 - 0.02 + 0.13 * s_, 1.44)]
        b.stroke(beam, [0.017, 0.016, 0.013, 0.005], horn, 0.2)
        for k, l in ((0.18, 0.10), (0.45, 0.12), (0.72, 0.10)):
            n = 3 * k
            a = min(2, int(n)); f = n - a
            px, py = (beam[a][q] + (beam[a + 1][q] - beam[a][q]) * f for q in (0, 1))
            b.stroke([(px, py), (px + 0.6 * l, py + 0.10 * l), (px + l, py + 0.75 * l)], [0.012, 0.010, 0.003], horn, 0.2)
    b.save("stag")


def woven_unicorn():
    b = Beast(1.5, 1.5)
    hide, dark, pale = "#e6dcc3", "#b9ae98", "#f2ecdc"
    for x, dx in ((0.50, -0.02), (0.96, 0.06)):
        b.stroke([(x + 0.02, 0.60), (x + 0.03 + dx, 0.40), (x + 0.01 + dx, 0.24), (x + 0.02 + dx, 0.07)], [0.080, 0.045, 0.030, 0.026], dark, 0.2); b.stroke([(x + 0.0 + dx, 0.05), (x + 0.06 + dx, 0.035)], [0.030, 0.024], "#6b5b45")
    for k in range(4):  # a lion's tail
        b.stroke([(0.34, 0.80), (0.20, 0.84 + 0.02 * k), (0.13, 0.70 + 0.02 * k), (0.17 - 0.03 * k, 0.55 + 0.03 * k)], [0.016, 0.016, 0.018, 0.010], pale, 0.2)
    b.stroke([(0.42, 0.74), (0.60, 0.75), (0.80, 0.73), (0.97, 0.76), (1.04, 0.81)], [0.145, 0.160, 0.145, 0.155, 0.130], hide, 0.22)
    b.stroke([(1.00, 0.80), (1.09, 0.95), (1.14, 1.08)], [0.150, 0.110, 0.080], hide, 0.22, open_=0.5)
    b.stroke([(0.42, 0.70), (0.38, 0.48), (0.35, 0.34), (0.40, 0.20), (0.40, 0.07)], [0.140, 0.080, 0.042, 0.030, 0.027], hide, 0.22, open_=0.42); b.stroke([(0.39, 0.05), (0.45, 0.035)], [0.032, 0.024], "#6b5b45")
    b.stroke([(1.04, 0.70), (1.12, 0.54), (1.23, 0.50), (1.22, 0.36), (1.18, 0.29)], [0.100, 0.056, 0.035, 0.027, 0.024], hide, 0.22, open_=0.40); b.stroke([(1.18, 0.285), (1.165, 0.24)], [0.031, 0.024], "#6b5b45")
    b.stroke([(1.09, 1.10), (1.18, 1.12), (1.29, 1.05), (1.34, 1.01)], [0.075, 0.080, 0.056, 0.046], hide, 0.22)
    b.dot(1.365, 1.015, 0.014, "#8c7c68"); b.dot(1.205, 1.145, 0.017, "#22303a"); b.dot(1.209, 1.150, 0.005, "#ffffff")
    b.stroke([(1.30, 0.97), (1.29, 0.92), (1.31, 0.88)], [0.016, 0.014, 0.004], pale, 0.2)
    b.stroke([(1.10, 1.17), (1.06, 1.24), (1.055, 1.27)], [0.022, 0.026, 0.006], pale, 0.2)
    for k in range(7):  # the mane in curls
        t = k / 6
        x, y = 1.10 - 0.14 * t, 1.17 - 0.32 * t
        b.stroke([(x, y), (x - 0.07, y - 0.01), (x - 0.10, y - 0.07), (x - 0.06, y - 0.11)], [0.020, 0.026, 0.022, 0.006], pale if k % 2 else "#d8ccb0", 0.25)
    b.stroke([(1.17, 1.19), (1.27, 1.47)], [0.024, 0.005], "#e9d9a6", 0.3)
    for k in range(7):
        t = k / 7
        b.stroke([(1.155 + 0.10 * t, 1.215 + 0.28 * t), (1.19 + 0.092 * t, 1.205 + 0.275 * t)], [0.005, 0.005], "#9c8650", 0, "#9c8650")
    b.save("unicorn")


def woven_hound():
    b = Beast(1.2, 0.9)
    hide, dark = "#ddd0b4", "#a4937a"
    for x in (0.36, 0.80):
        b.stroke([(x, 0.42), (x + 0.03, 0.26), (x - 0.02, 0.17), (x, 0.045)], [0.060, 0.032, 0.020, 0.018], dark, 0.2); b.stroke([(x, 0.035), (x + 0.045, 0.03)], [0.020, 0.018], dark, 0.2)
    b.stroke([(0.27, 0.52), (0.16, 0.58), (0.09, 0.70), (0.13, 0.76)], [0.022, 0.018, 0.014, 0.004], hide)
    b.stroke([(0.31, 0.49), (0.46, 0.50), (0.62, 0.48), (0.78, 0.50), (0.84, 0.53)], [0.090, 0.088, 0.090, 0.112, 0.085], hide)
    b.stroke([(0.82, 0.53), (0.90, 0.62), (0.94, 0.68)], [0.080, 0.055, 0.050], hide, open_=0.5)
    b.stroke([(0.29, 0.48), (0.26, 0.32), (0.22, 0.22), (0.27, 0.13), (0.27, 0.045)], [0.085, 0.052, 0.028, 0.020, 0.018], hide, open_=0.42); b.stroke([(0.27, 0.035), (0.32, 0.03)], [0.020, 0.018], hide)
    b.stroke([(0.83, 0.48), (0.90, 0.33), (0.99, 0.28), (1.00, 0.20)], [0.066, 0.036, 0.022, 0.018], hide, open_=0.40)
    b.stroke([(0.92, 0.70), (0.99, 0.71), (1.09, 0.67), (1.12, 0.655)], [0.052, 0.050, 0.030, 0.022], hide); b.dot(1.135, 0.660, 0.012, "#2e2620"); b.dot(1.005, 0.735, 0.011, "#1d1814")
    b.stroke([(0.93, 0.74), (0.885, 0.70), (0.88, 0.63)], [0.020, 0.030, 0.014], "#a37a4f")
    b.stroke([(0.845, 0.640), (0.905, 0.585)], [0.020, 0.020], "#9c3b30", 0.2)
    b.stroke([(0.50, 0.56), (0.58, 0.56)], [0.05, 0.035], "#a37a4f", 0.2, "#a37a4f")
    b.save("hound")


def woven_tree():
    """An orange tree: a slender trunk, a round head of leaves, fruit among them."""
    p = Print(1.0, seed=79)
    a = np.zeros((p.n, p.n), bool)
    p.c[:] = -1
    rng = np.random.default_rng(79)
    line(p, smooth([(0.50, 0.03), (0.49, 0.18), (0.51, 0.34), (0.50, 0.50)]), 0.022, "#4d3a2c", 0.014); line(p, smooth([(0.494, 0.035), (0.485, 0.18), (0.505, 0.34)]), 0.009, "#8a6a4c", 0.005)
    for s in (1, -1):
        line(p, smooth([(0.50, 0.40), (0.50 + 0.10 * s, 0.52), (0.50 + 0.20 * s, 0.62)]), 0.012, "#4d3a2c", 0.006)
    for i in range(330):
        t = i / 330
        r, b = 0.35 * math.sqrt(1 - t) * (0.90 + 0.16 * rng.random()), rng.uniform(0, 2 * math.pi)
        x, y = 0.5 + 1.12 * r * math.cos(b), 0.645 + 0.80 * r * math.sin(b)
        g = (("#3c5747", "#6d8468"), ("#4f6d50", "#879a70"), ("#6b8259", "#a3ae80"))[min(2, int(t * 2.2 + rng.random()))]
        leaf(p, x, y, math.degrees(math.atan2(math.cos(b), math.sin(b))) + rng.normal(0, 45), 0.066, 0.0135, *g, "#1c2a26", 0.06, 5)
    for i in range(26):
        b, r = rng.uniform(0, 2 * math.pi), 0.33 * math.sqrt(rng.random())
        x, y = 0.5 + 1.08 * r * math.cos(b), 0.645 + 0.80 * r * math.sin(b)
        dab(p, x, y, 0.03, lambda u, v, s: p.c.__setitem__(s, np.where((np.hypot(u, v) < 0.021)[..., None], np.where((np.hypot(u, v) > 0.0185)[..., None], lin("#5a3320"), lin("#d08a35") * (1 + 0.5 * np.clip(v / 0.02 - u / 0.03, -0.8, 0.8))[..., None]), p.c[s])))
    a = p.c[..., 0] >= 0
    k = p.n // p.px
    mean = p.c[a].mean(0)
    c = np.where(a[..., None], p.c, mean)
    r = (np.arange(p.n) // 5 * 5 + 2).clip(0, p.n - 1)
    c, a = c[r] * (0.94 + 0.06 * np.random.default_rng(2).standard_normal(p.n // 5 + 2)[np.arange(p.n) // 5])[:, None, None], a[r]
    small = lambda q: q.reshape(p.px, k, p.px, k, *q.shape[2:]).mean((1, 3))
    im = np.dstack([np.clip(small(c), 0, 0.97) ** (1 / 2.2), small(a.astype(float))])
    Image.fromarray(np.uint8(im * 255 + 0.5), "RGBA").save(os.path.join(OUT, "card_woven_tree.png"), optimize=True); print("card_woven_tree")


def tapestry_border():
    """The border of the hanging: a stem with flowers and fruit between two bands. Along x; the picture holds it four times one above the other."""
    p = Print(1.0, ground="#6d2f2b", seed=81)
    h = 0.25
    for j in range(4):
        y0 = j * h
        for y, w, c in ((0.0, 0.018, "#c5a55c"), (0.024, 0.005, "#26343a"), (h, 0.018, "#c5a55c"), (h - 0.024, 0.005, "#26343a")):
            p.fill(np.abs(p.y - y0 - y) < w, c)
        line(p, [(t, y0 + h / 2 + 0.035 * math.sin(4 * math.pi * t)) for t in (k / 80 for k in range(-2, 83))], 0.0042, "#7f8c5e")
        for k in range(16):
            t = (k + 0.5) / 16
            s = 1 if k % 2 else -1
            leaf(p, t, y0 + h / 2 + 0.035 * math.sin(4 * math.pi * t), (62 if s > 0 else 118), 0.062, 0.0135, "#6f8560", "#a9b384", "#2b2420", 0.10 * s, 5)
        for k in range(4):
            t = (k + 0.5) / 4
            c = ("#d9cba6", "#c9813f", "#7b93ab", "#cf8f7e")[k]
            bloom(p, t, y0 + h / 2 + 0.035 * math.sin(4 * math.pi * t), 0.042, 7, c, "#e2b25a", "#2b2420", inner="#e8dcb8")
    fibre(p, "tapestry_border", 0.12)


# ------------------------------------------------------------------ paintings on plaster
def plastered(p, name, lost=0.0, pale="#ddd3be"):
    """Lime plaster under it: chalky, a net of fine cracks, the colour rubbed thin."""
    crack = np.abs(p.cloud(p.side * 0.16, 2)) < 0.0035
    thin = np.clip(p.cloud(p.side * 0.22) - 0.35, 0, 1) * 0.20 + np.clip(p.cloud(p.side * 0.03) - 0.75, 0, 1) * 0.30
    p.c = p.c * (1 - thin[..., None]) + lin(pale) * thin[..., None]
    p.tone(0.09 * p.cloud(p.side * 0.10) + 0.03 * p.cloud(p.side * 0.008, 2))
    p.z = 0.0005 * p.cloud(p.side * 0.12, 3) - 0.0009 * crack
    p.c = np.where(crack[..., None], p.c * 0.55, p.c); p.r[:] = 0.9
    p.save(name)


def fresco_garden():
    """A painted garden: shrubs with fruit and flowers before a pale sky, birds among them. It runs on to both sides; its height is the wall's."""
    p = Print(2.4, ground="#8fb0ae", seed=83)
    rng = np.random.default_rng(83)
    sky = np.clip((p.y - 1.0) / 1.4, 0, 1)
    p.c = lin("#7f9f94") * (1 - sky[..., None]) + lin("#a9c3c4") * sky[..., None]
    crest = lambda hi, lap: hi * (0.62 + 0.30 * np.abs(np.sin(2 * math.pi * p.x / 2.4 * 2 + lap)) + 0.08 * np.sin(2 * math.pi * p.x / 2.4 * 7))
    for hi, lap, c in ((1.75, 0, "#6c9080"), (1.55, 1, "#46695a"), (1.25, 2, "#2b4a3f")):  # the mass of the shrubs, one behind the other
        p.c = np.where((p.y < crest(hi, lap) * 0.94 + 0.03 * p.cloud(0.06, 2))[..., None], lin(c) * (0.85 + 0.15 * np.clip(p.y / hi, 0, 1))[..., None], p.c)
    for lap, (many, hi, size, tones) in enumerate(((420, 1.75, 0.10, ("#6f9384", "#7ba08d")), (520, 1.55, 0.095, ("#4d7560", "#5f8768")), (560, 1.25, 0.10, ("#33584a", "#456d50", "#5c7f4f")))):
        for i in range(many):
            x = rng.uniform(0, 2.4)
            top = hi * (0.62 + 0.30 * abs(math.sin(2 * math.pi * x / 2.4 * 2 + lap)) + 0.08 * math.sin(2 * math.pi * x / 2.4 * 7))
            y = top * rng.random() ** 0.6
            c = tones[rng.integers(len(tones))]
            leaf(p, x, y, rng.normal(0, 60), size * rng.uniform(0.7, 1.2), size * 0.17, c, "#a3b48a" if lap == 2 else "#8aa892", None, rng.uniform(-0.1, 0.1), 5)
        for i in range((18, 34, 46)[lap]):
            x = rng.uniform(0, 2.4); top = hi * (0.62 + 0.30 * abs(math.sin(2 * math.pi * x / 2.4 * 2 + lap)))
            y = top * rng.uniform(0.25, 0.95)
            if i % 3 == 0:
                dab(p, x, y, 0.05, lambda u, v, s: p.c.__setitem__(s, np.where((np.hypot(u, v) < 0.034)[..., None], lin("#c9862f") * (1 + 0.45 * np.clip(v / 0.034 - u / 0.05, -0.8, 0.8))[..., None], p.c[s])))
            else:
                bloom(p, x, y, 0.036, 6, "#dcb8a8" if i % 3 == 1 else "#e3ddc6", "#b98a3c")
    bird(p, 0.52, 1.36, 0.13, 1, "#6c6a5c", "#494a44", "#c98b52"); bird(p, 1.42, 1.52, 0.12, -1, "#3f5e78", "#2b4258", "#cdb48a"); bird(p, 2.02, 1.06, 0.13, 1, "#8b5a3c", "#5a3a2a", "#dfc79c"); bird(p, 1.02, 0.86, 0.12, -1, "#77806a", "#4e5748", "#d7c08e")
    plastered(p, "fresco_garden")


def fresco_red():
    p = Print(1.2, ground="#8e2f22", seed=85); plastered(p, "fresco_red")


def fresco_ochre():
    p = Print(1.2, ground="#c7973f", seed=87); plastered(p, "fresco_ochre")


def fresco_black():
    p = Print(1.2, ground="#2a2726", seed=89); plastered(p, "fresco_black")


def painted_garland():
    """What is painted on the coloured panels: a thin garland hung from ribbons, for a shell or a card: card_painted_garland.png, twice as wide as high."""
    from make_pattern_textures import Print as P_
    p = P_(1.0, seed=91); p.c[:] = -1
    rope = lambda t: (t, 0.42 - 0.20 * math.sin(math.pi * t))
    line(p, [rope(k / 60) for k in range(61)], 0.0045, "#6d7a4e")
    for k in range(40):
        t = (k + 0.5) / 40
        x, y = rope(t)
        s = 1 if k % 2 else -1
        leaf(p, x, y, (90 if t < 0.5 else 90) + s * 55 - (0.5 - t) * 60, 0.040, 0.0085, "#6f8250", "#a9b27c", None, 0.08 * s, 4)
    for k in range(7):
        x, y = rope((k + 0.5) / 7); bloom(p, x, y, 0.021, 6, ("#e4d4b0", "#cf7a5c")[k % 2], "#c79a3c")
    for x, s in ((0.02, 1), (0.98, -1)):
        line(p, smooth([(x, 0.42), (x + 0.02 * s, 0.34), (x, 0.26), (x + 0.03 * s, 0.17)]), 0.0065, "#e4d4b0", 0.004)
    a = p.c[..., 0] >= 0
    c = np.where(a[..., None], p.c, p.c[a].mean(0))[p.n // 2:]
    a = a[p.n // 2:].astype(float) * np.clip(1.25 + p.cloud(0.05)[p.n // 2:], 0, 1)
    k = 2
    small = lambda q: q.reshape(q.shape[0] // k, k, q.shape[1] // k, k, *q.shape[2:]).mean((1, 3))
    im = np.dstack([np.clip(small(c), 0, 0.97) ** (1 / 2.2), small(a)])
    Image.fromarray(np.uint8(im * 255 + 0.5), "RGBA").save(os.path.join(OUT, "card_painted_garland.png"), optimize=True); print("card_painted_garland")


def sky_painted():
    """A painted sky: heaped clouds lit from one side, thin ones between."""
    p = Print(4.0, ground="#7ea6c4", seed=93)
    a, b = p.cloud(0.85, 7), p.cloud(2.4, 2)
    d = a * 1.25 + b * 0.55 - 0.18
    m = np.clip(d / 0.42, 0, 1) ** 0.8
    lit = np.clip(0.62 + 0.9 * (d - np.roll(d, 26, 0) * 0.5 - np.roll(d, 40, 0) * 0.5) + 0.25 * (np.roll(d, 26, 1) - d), 0, 1)
    cloud_ = lin("#c9b9b0") * (1 - lit[..., None]) + lin("#f6efe2") * lit[..., None]
    p.c = p.c * (1 + 0.20 * b[..., None])
    p.c = p.c * (1 - m[..., None]) + cloud_ * m[..., None]
    p.tone(0.02 * p.cloud(0.05, 2)); p.r[:] = 0.88; p.z = 0.0002 * p.cloud(0.03, 2)
    p.save("sky_painted")


# ------------------------------------------------------------------ the prayer rug
def prayer_rug():
    """The field of a prayer rug: an arch on red, a lamp that hangs in it, flowers over it. 0.8 by 1.2 m of it are used."""
    p = Print(1.2, ground="#2b3a4f", seed=95)
    x, y = p.x - 0.4, p.y
    s = 0.0055
    X, Y = np.floor(p.x / s) * s + s / 2 - 0.4, np.floor(p.y / s) * s + s / 2  # the weaver counts knots
    f = lambda m, c: p.fill(m, c)
    b = lambda d: np.maximum(np.abs(X) - (0.4 - d), np.abs(Y - 0.6) - (0.6 - d)) < 0
    f(np.ones_like(X, bool), "#1f2836"); f(b(0.012), "#c9b48a"); f(b(0.020), "#7a2a24")
    run = lambda u, v: None
    for d0, w, ground, a, c in ((0.020, 0.036, "#7a2a24", "#c9b48a", "#2b3a4f"), (0.060, 0.090, "#c9a864", "#7a2a24", "#2b3a4f")):
        inner = b(d0) & ~b(d0 + w)
        side = np.abs(X) - 0.4 > np.abs(Y - 0.6) - 0.6
        v = np.where(side, 0.4 - np.abs(X), 0.6 - np.abs(Y - 0.6)) - d0 - w / 2
        u = np.where(side, Y - 0.6, X)
        f(inner, ground)
        t = w * 1.05
        q = (u / t + 0.5) % 1 - 0.5
        i = np.floor(u / t + 0.5)
        for k in range(4):
            f(inner & (petal(q * t, v, 90 * k, 0.004, w * 0.46, w * 0.15) < 0), a)
        f(inner & (petal(q * t, v, 45, 0.0, w * 0.36, w * 0.09) < 0), c); f(inner & (petal(q * t, v, -45, 0.0, w * 0.36, w * 0.09) < 0), c); f(inner & (petal(q * t, v, 135, 0.0, w * 0.36, w * 0.09) < 0), c); f(inner & (petal(q * t, v, 225, 0.0, w * 0.36, w * 0.09) < 0), c)
        f(inner & (np.hypot(q * t, v) < w * 0.09), "#e0d3ae")
    f(b(0.054) & ~b(0.060), "#c9b48a"); f(b(0.150) & ~b(0.158), "#c9b48a")
    field = b(0.158)
    f(field, "#2b3a4f")
    top = 1.0 - 0.158 + 0.0
    step = np.floor(np.abs(X) / 0.022) * 0.022
    arch = field & (Y < 0.93 - step * 1.05) & (np.abs(X) < 0.205)
    f(field & (Y < 0.955 - step * 1.05) & (np.abs(X) < 0.226) & ~arch, "#c9b48a"); f(arch, "#8b2b22")
    spandrel = field & ~arch & (Y > 0.70)
    for cx, cy in ((-0.155, 0.985), (0.155, 0.985), (-0.19, 0.885), (0.19, 0.885), (0, 1.01)):
        for k in range(8):
            f(field & ~arch & (petal(X - cx, Y - cy, 45 * k, 0.004, 0.034, 0.010) < 0), "#c9b48a" if k % 2 else "#b5623f")
        f(field & ~arch & (np.hypot(X - cx, Y - cy) < 0.008), "#e0d3ae")
    f(arch & (np.abs(X) < 0.0035) & (Y > 0.72), "#c9b48a")  # the lamp
    lamp = np.interp(np.clip(Y, 0.50, 0.73), [0.50, 0.52, 0.535, 0.58, 0.62, 0.655, 0.70, 0.73], [0.030, 0.034, 0.018, 0.058, 0.050, 0.022, 0.044, 0.050])
    f(arch & (np.abs(X) < lamp) & (Y > 0.50) & (Y < 0.73), "#c9a864"); f(arch & (np.abs(X) < lamp - 0.011) & (Y > 0.545) & (Y < 0.72), "#2b3a4f")
    for k in range(6):
        f(arch & (petal(X, Y - 0.592, 60 * k, 0.0, 0.030, 0.009) < 0), "#e0d3ae")
    for cx in (-0.125, 0.125):  # a stem with flowers on either side
        f(arch & (np.abs(X - cx) < 0.003) & (Y > 0.18) & (Y < 0.70), "#c9b48a")
        for k in range(6):
            yy = 0.22 + 0.09 * k
            for sgn in (1, -1):
                f(arch & (petal(X - cx, Y - yy, sgn * 55, 0.0, 0.050, 0.010) < 0), "#4f6f63")
            for q in range(6):
                f(arch & (petal(X - cx, Y - yy - 0.045, 60 * q, 0.0, 0.021, 0.007) < 0), ("#e0d3ae", "#c98a4c")[k % 2])
    p.tone(0.11 * np.random.default_rng(4).standard_normal((p.n // 11 + 2, p.n // 11 + 2))[(p.y / s).astype(int) % (p.n // 11), (p.x / s).astype(int) % (p.n // 11)] * 0.6 + 0.10 * np.random.default_rng(6).standard_normal(400)[(p.y / 0.011).astype(int) % 400] * 0.5 + 0.05 * p.cloud(0.4))
    p.z = 0.0006 * np.abs(np.cos(np.pi * p.y / s)) + 0.0003 * np.abs(np.cos(np.pi * p.x / s)); p.o = 0.75 + 0.25 * np.abs(np.cos(np.pi * p.y / s)); p.r[:] = 0.95
    p.save("prayer_rug")


# ------------------------------------------------------------------ paintings of folding screens and scrolls
def leafed(p, tone="#c9a24e", side=0.112):
    """A ground of gold leaf, square by square, each a little unlike the next, a darker line where two overlap."""
    i, j = np.floor(p.x / side).astype(int), np.floor(p.y / side).astype(int)
    n = int(round(p.side / side))
    own = p.rng.standard_normal((n + 1, n + 1))[j % n, i % n]
    p.c[:] = lin(tone); p.tone(0.07 * own + 0.06 * p.cloud(0.3) + 0.03 * p.cloud(0.02))
    e = np.minimum(p.x % side, p.y % side)
    p.tone(-0.16 * (e < 0.0035)); p.r[:] = 0.42 + 0.05 * p.cloud(0.1)


def screen_irises():
    """Irises in clumps on gold: blades of leaf and blue flowers, nothing else."""
    p = Print(16 * 0.112, seed=101); leafed(p)
    rng = np.random.default_rng(101)
    for k in range(9):
        x0, y0 = 1.792 * (k + 0.5) / 9 + rng.normal(0, 0.04), 0.14 + 0.16 * abs(math.sin(k * 1.9)) + (k % 3) * 0.05
        for i in range(17):
            a = rng.normal(0, 13)
            leaf(p, x0 + rng.normal(0, 0.055), y0 - 0.10, a, rng.uniform(0.34, 0.58), rng.uniform(0.0075, 0.0115), ("#3f6b4a", "#2f5540", "#567f4f")[i % 3], "#86a573", "#25402f", rng.normal(0, 0.05), 1)
        for i in range(4):
            x, y = x0 + rng.normal(0, 0.075), y0 + rng.uniform(0.34, 0.50)
            line(p, smooth([(x0 + rng.normal(0, 0.03), y0), (x + 0.01, y - 0.12), (x, y)]), 0.0028, "#4a7450")
            for a, l, w, c in ((-128, 0.060, 0.021, "#2f4f9c"), (128, 0.060, 0.021, "#2f4f9c"), (180, 0.058, 0.021, "#28428a"), (-32, 0.050, 0.014, "#4a69b4"), (32, 0.050, 0.014, "#4a69b4"), (0, 0.054, 0.015, "#5c7bc0")):
                leaf(p, x, y, a + rng.normal(0, 6), l, w, c, "#9db0dc", "#1e2f66", 0.10 * np.sign(a), 5)
            for a in (-128, 128, 180):
                leaf(p, x, y, a, 0.026, 0.0045, "#dfb544", "#f0d68a", None, 0, 1)
    p.z = 0.00005 * p.cloud(0.01, 2); p.save("screen_irises")


def screen_pines():
    """An old pine on gold, its needles in flat clouds, blue water below."""
    p = Print(16 * 0.112, seed=103); leafed(p, "#cda654")
    rng = np.random.default_rng(103)
    wave = 0.24 + 0.05 * np.sin(2 * np.pi * p.x / 1.792) + 0.02 * np.sin(2 * np.pi * p.x / 1.792 * 3)
    p.fill(p.y < wave, "#2f5876")
    for k in range(7):
        q = np.abs((p.y - wave + 0.028 * k + 0.012 * np.sin(2 * np.pi * p.x / 0.224 + k * 1.3)))
        p.fill((q < 0.0016) & (p.y < wave - 0.01), "#9fb8c4")
    p.fill(np.abs(p.y - wave) < 0.004, "#e4d6ac")
    bank = ((p.x - 0.42) / 0.36) ** 2 + ((p.y - 0.10) / 0.15) ** 2
    p.fill(bank < 1.04, "#e4d6ac"); p.fill(bank < 1, "#4a6b48"); p.fill((bank < 0.72) & (bank > 0.66), "#7f9a66")
    trunk = smooth([(0.40, 0.16), (0.50, 0.42), (0.38, 0.66), (0.56, 0.90), (0.74, 1.06), (0.98, 1.12), (1.22, 1.24), (1.44, 1.20)], 9)
    line(p, trunk, 0.052, "#4b382c", 0.012); line(p, [(x - 0.012, y + 0.010) for x, y in trunk], 0.024, "#6f5542", 0.005)
    for i in range(60):
        x, y = trunk[int(rng.integers(4, 48))]
        dab(p, x + rng.normal(0, 0.018), y + rng.normal(0, 0.018), 0.02, lambda u, v, s: p.c.__setitem__(s, np.where((np.abs(np.hypot(u, v) - 0.009) < 0.0014)[..., None], lin("#3a2a20"), p.c[s])))
    for pts in ([(0.44, 0.60), (0.26, 0.74), (0.12, 0.72)], [(0.60, 0.94), (0.52, 1.16), (0.36, 1.26)], [(0.98, 1.12), (1.02, 0.94), (1.18, 0.86)], [(1.22, 1.24), (1.26, 1.42), (1.42, 1.50)]):
        line(p, smooth(pts), 0.015, "#4b382c", 0.006)
    for cx, cy, w in ((0.10, 0.78, 0.20), (0.32, 1.33, 0.22), (0.62, 1.26, 0.16), (1.20, 0.92, 0.19), (1.46, 1.57, 0.21), (1.52, 1.27, 0.20), (0.92, 1.24, 0.17), (1.02, 1.42, 0.14), (0.20, 1.02, 0.15)):
        for lap, (dy, f, c, d) in enumerate(((-0.018, 1.0, "#23463a", "#55806a"), (0.012, 0.94, "#356350", "#7ba087"))):
            for k in range(7):
                x, y = cx + w * f * (k / 3 - 1) * 0.82, cy + dy + 0.045 * (1 - (k / 3 - 1) ** 2)
                def tuft(u, v, s, r=0.066 * f):
                    h = np.hypot(u, v * 1.25)
                    a = np.degrees(np.arctan2(u, v))
                    m = (h < r) & (v > -0.018)
                    rays = np.abs((a / 7.5) % 1 - 0.5) < 0.13 + 0.10 * (1 - h / r)
                    p.c[s] = np.where(m[..., None], np.where(rays[..., None], lin(d), lin(c)), p.c[s])
                dab(p, x, y, 0.075, tuft)
    p.z = 0.00005 * p.cloud(0.01, 2); p.save("screen_pines")


def screen_bamboo():
    """Bamboo in ink on paper: stems with their joints, leaves in all tones from black to mist."""
    p = Print(1.8, ground="#e2d8c0", seed=105)
    rng = np.random.default_rng(105)
    p.tone(0.04 * p.cloud(0.6))
    for lap, (many, ink, wide) in enumerate(((7, "#b5ad9b", 0.017), (5, "#857f72", 0.020), (4, "#3a3733", 0.018))):
        for k in range(many):
            x, a = 1.8 * (k + rng.random() * 0.7) / many, rng.normal(0, 3.5)
            y, n = -0.06, 0
            while y < 1.9:
                l = 0.15 + 0.035 * n * 0.4 + rng.uniform(0, 0.03)
                x1, y1 = x + l * math.sin(R(a)), y + l
                line(p, [(x, y + 0.006), (x1, y1 - 0.004)], wide * (1 - 0.12 * n / 6), ink); line(p, [(x1 - wide * 1.1, y1), (x1 + wide * 1.1, y1 + 0.002)], 0.0030, ink)
                if n > 2 and rng.random() < 0.75:
                    s = rng.choice((-1, 1)); bx, by = x1 + s * 0.17, y1 + 0.10
                    line(p, smooth([(x1, y1), (x1 + s * 0.09, y1 + 0.07), (bx, by)]), 0.0030, ink)
                    for q in range(6):
                        leaf(p, bx + rng.normal(0, 0.02), by + rng.normal(0, 0.02), s * 105 + rng.normal(0, 32), rng.uniform(0.09, 0.16), rng.uniform(0.0085, 0.0125), ink, ink, None, rng.normal(0, 0.06), 1)
                x, y, n = x1, y1, n + 1
    p.z = 0.00006 * p.cloud(0.006, 2); p.r[:] = 0.92; p.save("screen_bamboo")


def lace():
    """Crocheted lace, the fringe of a hammock and of an altar cloth: a net of lozenges, a row of wheels, points with a tassel. card_lace.png, twice as wide as high; it repeats sideways."""
    n = 1024
    x, y = np.meshgrid((np.arange(2 * n) + 0.5) / n, 1 - (np.arange(n) + 0.5) / n)  # 0 to 2, 0 to 1
    u = (x % 0.5) - 0.25
    foot = 0.30 - 0.26 * (1 - np.abs(u) / 0.25)  # where the points end
    a = np.zeros_like(x, bool)
    net = np.minimum(np.abs(((x + y) / 0.0625) % 1 - 0.5), np.abs(((x - y) / 0.0625) % 1 - 0.5)) < 0.13
    a |= net & (y > foot) & (y < 0.96)
    r = np.hypot(u, y - 0.50)
    ang = np.degrees(np.arctan2(u, y - 0.50))
    a &= ~(r < 0.16)
    a |= (np.abs(r - 0.155) < 0.013) | (np.abs(r - 0.045) < 0.013) | ((np.abs((ang / 30) % 1 - 0.5) > 0.5 - 0.055 * 0.10 / np.maximum(r, 0.03)) & (r < 0.155) & (r > 0.04))
    a |= np.abs(y - foot) < 0.030
    a |= (y > 0.94) | (np.abs(y - 0.75) < 0.012)
    a &= y > foot - 0.032
    thread = 0.86 + 0.10 * np.sin((x + y) * 420) * np.sin((x - y) * 420)
    im = np.dstack([np.repeat((0.5 * thread)[..., None], 3, 2) ** (1 / 2.2), a.astype(float)])
    Image.fromarray(np.uint8(np.clip(im, 0, 1) * 255 + 0.5), "RGBA").resize((1024, 512), Image.LANCZOS).save(os.path.join(OUT, "card_lace.png"), optimize=True); print("card_lace")


def pierced_star():
    """Sheet metal cut through in stars, drops and dots: card_pierced_star.png, one piece from edge to edge."""
    n = 1024
    x, y = np.meshgrid((np.arange(n) + 0.5) / n, 1 - (np.arange(n) + 0.5) / n)
    hole = np.zeros_like(x, bool)
    for cy in (0.27, 0.73):
        u, v = x - 0.5, y - cy
        hole |= (star(u, v, 8, 0.115, 0.055) < 0)
        for k in range(8):
            hole |= petal(u, v, 45 * k + 22.5, 0.105, 0.185, 0.020) < 0
            a = R(45 * k)
            hole |= np.hypot(u - 0.155 * math.sin(a), v - 0.155 * math.cos(a)) < 0.013
    for cx in (0.13, 0.87):
        for cy in (0.12, 0.27, 0.42, 0.58, 0.73, 0.88):
            hole |= star(x - cx, y - cy, 6, 0.052, 0.026) < 0
    for cx in (0.34, 0.5, 0.66):
        for cy in (0.045, 0.5, 0.955):
            hole |= np.hypot(x - cx, y - cy) < 0.017
    edge = gaussian_filter(hole.astype(float), 5)
    tone = 0.50 * (1 - 0.45 * edge) * (1 + 0.05 * gaussian_filter(np.random.default_rng(1).standard_normal((n, n)), 3) * 6)
    im = np.dstack([np.repeat(np.clip(tone, 0.02, 1)[..., None], 3, 2) ** (1 / 2.2), (~hole).astype(float)])
    Image.fromarray(np.uint8(np.clip(im, 0, 1) * 255 + 0.5), "RGBA").resize((512, 512), Image.LANCZOS).save(os.path.join(OUT, "card_pierced_star.png"), optimize=True); print("card_pierced_star")


def icons():
    """Three small paintings on gold for a wall of icons: robed figures seen from in front, flat, with a round light behind the head. Our own; no picture is copied."""
    for k, (robe, cloak, fold, hair) in enumerate((("#7a2f2b", "#2f4a6e", "#8fa9c4", "#4a3323"), ("#2f4a6e", "#6d2a3a", "#c98f8a", "#5a4a3c"), ("#b8893f", "#3f5f4a", "#a9c09a", "#b9b1a4"))):
        b = Beast(1.0, 1.5)
        b.a[:] = True
        rng = np.random.default_rng(k)
        n = gaussian_filter(rng.standard_normal(b.x.shape), 40); n /= n.std()
        b.c[:] = lin("#c79a45"); b.c *= (1 + 0.06 * n)[..., None]
        ink = "#3a2a1c"
        halo = np.hypot(b.x - 0.5, b.y - 1.16)
        b.c = np.where((halo < 0.215)[..., None], lin("#e0bb62") * (1 + 0.05 * n)[..., None], b.c); b.c = np.where((np.abs(halo - 0.212) < 0.006)[..., None], lin("#8a3a26"), b.c)
        b.stroke([(0.5, -0.05), (0.5, 0.35), (0.5, 0.80), (0.5, 0.92)], [0.30, 0.27, 0.23, 0.13], robe, 0.18, ink)
        for q in (-0.16, -0.06, 0.05, 0.15):
            b.stroke([(0.5 + q * 1.3, 0.0), (0.5 + q * 1.1, 0.4), (0.5 + q * 0.7, 0.78)], [0.006, 0.007, 0.003], ink, 0, ink)
        for s in (1, -1):  # the cloak falls from both shoulders
            b.stroke([(0.5 + s * 0.28, -0.05), (0.5 + s * 0.27, 0.40), (0.5 + s * 0.25, 0.78), (0.5 + s * 0.10, 0.93)], [0.12, 0.11, 0.09, 0.05], cloak, 0.22, ink)
            for q in (-0.04, 0.02, 0.06):
                b.stroke([(0.5 + s * (0.28 + q), 0.0), (0.5 + s * (0.27 + q * 0.8), 0.42), (0.5 + s * (0.235 + q * 0.5), 0.80)], [0.004, 0.006, 0.002], fold, 0, fold)
        b.stroke([(0.62, 0.55), (0.56, 0.66), (0.535, 0.74)], [0.055, 0.045, 0.030], robe, 0.2, ink); b.stroke([(0.535, 0.74), (0.525, 0.80), (0.522, 0.84)], [0.028, 0.026, 0.010], "#c08a5c", 0.15, ink)  # a hand raised before the breast
        b.stroke([(0.34, 0.56), (0.40, 0.60)], [0.05, 0.035], "#c08a5c", 0.15, ink); b.stroke([(0.33, 0.52), (0.33, 0.70)], [0.050, 0.050], ("#8a3a26", "#e4d6ac", "#5d4a86")[k], 0.1, ink)  # a book or a scroll
        b.stroke([(0.5, 0.92), (0.5, 0.99)], [0.045, 0.042], "#b27e52", 0.1, ink)
        b.stroke([(0.5, 1.07), (0.5, 1.17), (0.5, 1.27)], [0.105, 0.128, 0.112], hair, 0.15, ink)
        b.stroke([(0.5, 1.035), (0.5, 1.10), (0.5, 1.19), (0.5, 1.235)], [0.042, 0.070, 0.079, 0.060], "#c99566", 0.10, ink)
        if k != 1:
            b.stroke([(0.5, 0.985), (0.5, 1.045), (0.5, 1.072)], [0.030, 0.052, 0.040], hair, 0.15, ink); b.stroke([(0.475, 1.068), (0.5, 1.062), (0.525, 1.068)], [0.004, 0.006, 0.004], "#8a4a36", 0, "#8a4a36")
        else:
            b.stroke([(0.478, 1.068), (0.5, 1.062), (0.522, 1.068)], [0.004, 0.007, 0.004], "#8a4a36", 0, "#8a4a36")
        for s in (1, -1):
            b.stroke([(0.5 + s * 0.052, 1.158), (0.5 + s * 0.032, 1.165), (0.5 + s * 0.014, 1.156)], [0.003, 0.008, 0.003], "#f0e2c8", 0, ink); b.dot(0.5 + s * 0.032, 1.160, 0.0065, "#241a12"); b.stroke([(0.5 + s * 0.060, 1.182), (0.5 + s * 0.035, 1.192), (0.5 + s * 0.010, 1.184)], [0.003, 0.0045, 0.003], ink, 0, ink)
        b.stroke([(0.5, 1.175), (0.497, 1.13), (0.503, 1.10)], [0.004, 0.005, 0.009], "#a06d44", 0, "#a06d44")
        e = np.minimum(np.minimum(b.x, 1 - b.x), np.minimum(b.y, 1.5 - b.y))
        b.c = np.where((e < 0.030)[..., None], lin("#7a2f2b"), b.c); b.c = np.where((np.abs(e - 0.036) < 0.006)[..., None], lin("#e0bb62"), b.c)
        crack = np.abs(gaussian_filter(rng.standard_normal(b.x.shape), 22)); crack /= crack.std()
        b.c = np.where((crack < 0.012)[..., None], b.c * 0.6, b.c)
        im = Image.fromarray(np.uint8(np.clip(b.c, 0, 0.97) ** (1 / 2.2) * 255 + 0.5)).resize((b.w // 2, b.h // 2), Image.LANCZOS).convert("RGBA")
        im.save(os.path.join(OUT, f"card_icon_{k + 1}.png"), optimize=True); print(f"card_icon_{k + 1}", im.size)


MORE = {n: f for n, f in list(globals().items()) if callable(f) and (n.startswith(("wallpaper_", "woven_", "fresco_", "screen_")) or n in ("millefleurs", "tapestry_border", "painted_garland", "sky_painted", "prayer_rug", "lace", "pierced_star", "icons"))}
