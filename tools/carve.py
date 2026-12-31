"""Carved ornament as relief pictures: objects/textures/carved_<name>.png, one picture for every stone, wood or metal that carries it.
   red, green: which way the surface looks (a normal map, y up)      blue: how open it lies, 0 in a drilled hole      alpha: where there is stone at all
Each ornament is worked out as a field of heights at twice its size, as a carver would lay it out: strokes with a hollow or a ridge along them,
the later over the earlier. Usage: python3 tools/carve.py [name ...]      Needs numpy, scipy and Pillow, only to make the pictures."""
import math
import os
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "objects", "textures")
NONE = -9.0


class Field:
    """Heights over a rectangle `wide` by `high` (any unit; heights in the same one)."""

    def __init__(s, wide, high, px, tile=False):
        s.wide, s.high, s.tile, s.k = wide, high, tile, 2 * px / max(wide, high)
        s.w, s.h = round(wide * s.k), round(high * s.k)
        s.x, s.y = np.meshgrid((np.arange(s.w) + 0.5) / s.k - wide / 2, high - (np.arange(s.h) + 0.5) / s.k)
        s.z = np.full((s.h, s.w), NONE)

    def put(s, z, mask, how="over"):
        z = np.where(mask, z, NONE)
        s.z = np.where(mask & (z > NONE), z, s.z) if how == "over" else np.maximum(s.z, z)

    def stroke(s, line, wide, foot, body, how="over"):
        """A stroke along `line`: `wide` its half widths, `foot` its height along it, `body(across 0..1, along)` what is added across it, in half widths."""
        more = max(wide) + 2 / s.k
        xs, ys = [p[0] for p in line], [p[1] for p in line]
        c0, c1 = max(0, int((min(xs) - more + s.wide / 2) * s.k)), min(s.w, int((max(xs) + more + s.wide / 2) * s.k) + 1)
        r0, r1 = max(0, int((s.high - max(ys) - more) * s.k)), min(s.h, int((s.high - min(ys) + more) * s.k) + 1)
        if c1 <= c0 or r1 <= r0:
            return
        x, y = s.x[r0:r1, c0:c1], s.y[r0:r1, c0:c1]
        best, along = np.full(x.shape, 1e9), np.zeros(x.shape)
        lens = [0.0]
        for a, b in zip(line, line[1:]):
            lens.append(lens[-1] + math.dist(a, b))
        for k, (a, b) in enumerate(zip(line, line[1:])):
            ux, uy = b[0] - a[0], b[1] - a[1]
            t = np.clip(((x - a[0]) * ux + (y - a[1]) * uy) / (ux * ux + uy * uy or 1e-12), 0, 1)
            d = np.hypot(x - a[0] - t * ux, y - a[1] - t * uy)
            closer = d < best
            best, along = np.where(closer, d, best), np.where(closer, (lens[k] + t * (lens[k + 1] - lens[k])) / lens[-1], along)
        along = np.clip(gaussian_filter(along, 2.5, mode="nearest"), 0, 1)
        smooth = lambda v: np.interp(along, np.linspace(0, 1, 60), [curve(v, q / 59) for q in range(60)]) if len(v) < 60 else np.interp(along, np.linspace(0, 1, len(v)), v)
        half = np.maximum(smooth(wide), 1e-6)
        d = best / half
        z = np.where(d < 1, smooth(foot) + body(np.minimum(d, 1), along) * half, NONE)
        here = s.z[r0:r1, c0:c1]
        s.z[r0:r1, c0:c1] = np.where(z > NONE, z, here) if how == "over" else np.maximum(here, z)

    def save(s, name, deep=1.0, ground=None, hollow=1.0):
        """`ground`: the height of the block behind, where nothing stands; without it the picture is cut out."""
        solid = s.z > NONE + 1
        z = np.where(solid, s.z, ground if ground is not None else 0)
        if ground is None:  # the edge of what is cut out goes on outwards, or the slope there would be a cliff
            w = gaussian_filter(solid.astype(float), 6 * s.k / 200) + 1e-6
            z = np.where(solid, z, gaussian_filter(z * solid, 6 * s.k / 200) / w)
        mode = "wrap" if s.tile else "nearest"
        z = gaussian_filter(z, 1.1, mode=mode)
        gy, gx = (np.roll(z, 1, 0) - np.roll(z, -1, 0)) / 2 * s.k, (np.roll(z, -1, 1) - np.roll(z, 1, 1)) / 2 * s.k
        if not s.tile:
            gx[:, [0, -1]] = 0
        gy[[0, -1]] = 0
        nx, ny = -gx * deep, -gy * deep
        l = np.sqrt(nx * nx + ny * ny + 1)
        open_ = np.zeros_like(z)
        for size, share in ((0.012, 0.30), (0.03, 0.40), (0.07, 0.30)):
            r = size * max(s.wide, s.high) * s.k
            open_ += share * np.clip((gaussian_filter(z, r, mode=mode) - z) * s.k / r * 1.15 * hollow, 0, 1)
        out = np.stack([nx / l * 0.5 + 0.5, ny / l * 0.5 + 0.5, 1 - 0.92 * np.clip(open_, 0, 1), (solid if ground is None else np.ones_like(solid)).astype(float)], -1)
        im = Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA").resize((s.w // 2, s.h // 2), Image.LANCZOS)
        im.save(os.path.join(OUT, f"carved_{name}.png"), optimize=True)
        print(name, im.size, os.path.getsize(os.path.join(OUT, f"carved_{name}.png")) // 1024, "kB")


def curve(v, t):
    """A smooth line through the numbers v, t from 0 to 1."""
    n = len(v) - 1
    a = min(int(t * n), n - 1)
    f, p = t * n - a, [v[max(0, min(n, a + d))] for d in (-1, 0, 1, 2)]
    return 0.5 * (2 * p[1] + (p[2] - p[0]) * f + (2 * p[0] - 5 * p[1] + 4 * p[2] - p[3]) * f * f + (3 * p[1] - p[0] - 3 * p[2] + p[3]) * f ** 3)


def bow(a, b, bend, n=26):
    """A curved line from a to b that swings out by `bend` of its length."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    return [(a[0] + dx * t - dy * bend * 4 * t * (1 - t), a[1] + dy * t + dx * bend * 4 * t * (1 - t)) for t in (k / n for k in range(n + 1))]


spoon = lambda deep: lambda d, t: deep * (d ** 2 - 0.55) * np.minimum(1, (1 - t) * 6) - 0.55 * np.maximum(0, d - 0.86) / 0.14 * 0.5
ridge = lambda high: lambda d, t: high * np.sqrt(np.maximum(0, 1 - d ** 2))
drop = [0.10, 0.52, 0.80, 0.96, 1.0, 0.95, 0.80, 0.55, 0.26, 0.02]  # a finger: slender where it springs, full, then a point


def acanthus():
    """One leaf, 1 wide and 2 high: three lobes to a side and a crown, each a hand of spoon-shaped fingers; a pipe runs down from each to the foot, an eye is drilled where two lobes meet."""
    f = Field(1.0, 2.0, 1024)
    round_ = lambda high: lambda d, t: high * np.sqrt(np.maximum(0, 1 - d ** 2))
    f.stroke([(0, -0.05), (0, 0.9), (0, 1.6)], [0.44, 0.40, 0.30, 0.18], [-0.05, 0.0, 0.02], lambda d, t: -0.10 * d ** 2)
    lobes = [((0.215, 0.24), 0.34), ((0.225, 0.68), 0.36), ((0.195, 1.12), 0.34)]
    for s in (1, -1):  # pipes, the lowest lobe's on the outside; each runs in under its lobe
        for k, ((x, y), size) in enumerate(lobes):
            at = 0.335 - 0.105 * k
            f.stroke([(s * at, -0.03), (s * (at - 0.005), y * 0.45), (s * (at * 0.55 + x * 0.42), y * 0.86), (s * (x - 0.03), y + 0.10)], [0.052, 0.054, 0.066 + 0.010 * k, 0.070], [0.02, 0.04, 0.05, 0.02], round_(0.85), "most")
    # the crown first, the lobes over it from the top down: each covers the foot of the one above
    for a, long_, wide in ((-66, 0.36, 0.080), (66, 0.36, 0.080), (-43, 0.45, 0.094), (43, 0.45, 0.094), (-20, 0.52, 0.100), (20, 0.52, 0.100), (0, 0.57, 0.108)):
        a = math.radians(a)
        f.stroke(bow((0.0, 1.33), (long_ * math.sin(a) * 0.86, 1.33 + long_ * 1.14 * math.cos(a)), 0.10 * np.sign(a)), [wide * v for v in drop], [0.04, 0.12, 0.10], spoon(0.60))
    for (x, y), size in lobes[::-1]:
        for s in (1, -1):
            for a, long_, wide in ((-24, 0.58, 0.066), (96, 0.80, 0.070), (4, 0.80, 0.080), (74, 1.10, 0.086), (28, 0.98, 0.088), (51, 1.10, 0.094)):
                a = math.radians(a)
                tip = (s * min(0.488, x + size * long_ * 0.86 * math.cos(a)), y + size * long_ * 1.08 * math.sin(a))
                f.stroke(bow((s * (x - 0.045), y - 0.055), tip, s * (0.11 if a < 1.2 else 0.02)), [wide * v for v in drop], [0.05, 0.13, 0.10], spoon(0.62))
    for s in (1, -1):
        for (x, y), size in lobes:
            r = np.hypot((f.x - s * (x + 0.050)) / 0.024, (f.y - y - 0.325) / 0.055)
            f.z = np.where((r < 1) & (f.z > NONE + 1), np.minimum(f.z, -0.22), f.z)
    f.stroke([(0, -0.03), (0, 0.8), (0, 1.42)], [0.050, 0.046, 0.036, 0.010], [0.05, 0.10, 0.12], round_(1.0), "most")
    f.save("acanthus", 1.0, hollow=1.1)


def rows_of(f, one, many):
    """The same figure side by side, `many` times across the picture, whole again at its edges."""
    step = f.wide / many
    for k in range(-1, many + 1):
        one(-f.wide / 2 + step * (k + 0.5), step)


def egg_dart():
    """Eggs in their shells and darts between them, four to a picture that goes on at both ends. The block behind is left standing."""
    f = Field(4.0, 1.2, 1024, tile=True)
    f.put(np.full(f.x.shape, -0.10), f.y > -1)

    def one(x, w):
        shell_ = [(x - 0.40, 1.30), (x - 0.395, 0.85), (x - 0.34, 0.48), (x - 0.20, 0.20), (x, 0.08), (x + 0.20, 0.20), (x + 0.34, 0.48), (x + 0.395, 0.85), (x + 0.40, 1.30)]
        line = [(curve([p[0] for p in shell_], t / 60), curve([p[1] for p in shell_], t / 60)) for t in range(61)]
        f.stroke(line, [0.062] * 3, [0.10] * 2, lambda d, t: 0.9 * np.sqrt(np.maximum(0, 1 - d ** 2)), "most")
        q = np.hypot((f.x - x) / np.where(f.y < 0.62, 0.265, 0.275), (f.y - 0.62) / np.where(f.y < 0.62, 0.46, 1.10))
        f.put(-0.05 + 0.42 * np.sqrt(np.maximum(0, 1 - q ** 2)), q < 1, "most")
        d = x + w / 2
        f.stroke([(d, 1.3), (d, 0.42)], [0.022, 0.024, 0.030, 0.052], [0.12, 0.10], lambda a, t: 1.1 * (1 - a), "most")
        f.stroke([(d, 0.50), (d, 0.02)], [0.02, 0.085, 0.060, 0.005], [0.06, 0.04], lambda a, t: 1.1 * (1 - a), "most")

    rows_of(f, one, 4)
    f.save("egg_dart", 1.0, ground=-0.10)


def beads():
    """Pearls and reels on a cord."""
    f = Field(6.0, 1.0, 1024, tile=True)
    f.put(np.full(f.x.shape, -0.10), f.y > -1)

    def one(x, w):
        q = np.hypot((f.x - x + w * 0.14) / 0.46, (f.y - 0.5) / 0.40)
        f.put(-0.05 + 0.40 * np.sqrt(np.maximum(0, 1 - q ** 2)), q < 1, "most")
        for a in (0.27, 0.41):
            q = np.hypot((f.x - x - w * a) / 0.085, (f.y - 0.5) / 0.40)
            f.put(-0.05 + 0.33 * np.maximum(0, 1 - q ** 4) ** 0.5, q < 1, "most")

    rows_of(f, one, 4)
    f.save("beads", 1.0, ground=-0.10)


def volute():
    """The face of an Ionic scroll: a hollow channel between two fillets, two turns and a half about its eye. It starts at the top and winds to the right, inwards."""
    f = Field(2.0, 2.0, 1024)
    x, y = f.x, f.y - 1.0
    turns, eye = 2.75, 0.13
    a = (90 - np.degrees(np.arctan2(y, x))) % 360 / 360  # clockwise from the top
    rad = np.hypot(x, y)
    R = lambda t: 0.985 * (eye + (1 - eye) * (1 - np.clip(t / turns, 0, 1)) ** 1.22)
    z, solid = np.full(x.shape, -0.05), rad < R(a)
    for k in range(3):
        t = a + k
        outer, inner = R(t), np.where(t + 1 <= turns, R(t + 1), eye)
        band = np.maximum(outer - inner, 1e-3)
        q = (outer - rad) / band
        fil = 0.20
        prof = np.where(q < fil, 0.075 * np.sqrt(np.maximum(0, 1 - ((q - fil / 2) / (fil / 2)) ** 4)), -0.085 * np.sin(np.pi * np.clip((q - fil) / (1 - fil), 0, 1)) ** 0.8)
        z = np.where((rad <= outer) & (rad > inner) & (t <= turns), prof * (0.45 + 0.55 * np.sqrt(band / 0.35)), z)
    e = rad / (eye * 1.02)
    z = np.where(e < 1, 0.03 + 0.10 * np.sqrt(np.maximum(0, 1 - e ** 2)), z)
    f.put(z, solid)
    f.save("volute", 1.0)


def rosette():
    """A flower of five broad petals over five narrow ones, a knob in its middle."""
    f = Field(2.0, 2.0, 512)
    for ring_, (long_, wide, turn_, high) in enumerate(((0.97, 0.20, 36, 0.0), (0.93, 0.31, 0, 0.05))):
        for k in range(5):
            a = math.radians(72 * k + turn_)
            f.stroke(bow((0.10 * math.sin(a), 1 + 0.10 * math.cos(a)), (long_ * math.sin(a), 1 + long_ * math.cos(a)), 0.0), [wide * v for v in (0.45, 0.80, 0.98, 1.05, 0.98, 0.72, 0.30)], [high + 0.05, high + 0.16, high + 0.10], lambda d, t: 0.42 * (d ** 2 - 0.5) - 0.5 * np.maximum(0, d - 0.86) / 0.14 + 0.16 * np.exp(-(d / 0.12) ** 2))
    q = np.hypot(f.x, f.y - 1) / 0.21
    f.put(0.10 + 0.20 * np.sqrt(np.maximum(0, 1 - q ** 2)) - 0.03 * np.cos(np.pi * 6 * q) * (q < 0.9), q < 1)
    f.save("rosette", 1.0)


half_round = lambda high: lambda d, t: high * np.sqrt(np.maximum(0, 1 - d ** 2))


def vine_leaf(f, x, y, size, turn_, low=0.02):
    """A vine leaf of five lobes, veins raised, its blade hollow between them."""
    for a, long_, wide in ((-128, 0.62, 0.26), (128, 0.62, 0.26), (-66, 0.88, 0.32), (66, 0.88, 0.32), (0, 1.05, 0.36)):
        b = math.radians(a + turn_)
        f.stroke(bow((x, y), (x + size * long_ * math.sin(b), y + size * long_ * math.cos(b)), 0.0), [size * wide * v for v in (0.30, 0.72, 0.98, 1.0, 0.72, 0.40, 0.03)], [low + 0.02, low + 0.10 * size * 3, low + 0.03],
                 lambda d, t: 0.36 * (0.7 - (d - 0.55) ** 2 * 1.4) - 0.35 * np.maximum(0, d - 0.88) / 0.12 + 0.22 * np.exp(-(d / 0.10) ** 2) - 0.10 * np.exp(-((d - 0.24) / 0.12) ** 2), "most")


def grapes(f, x, y, size, low=0.04):
    for row, many in enumerate((3, 4, 3, 2, 1)):
        for k in range(many):
            gx, gy = x + (k - (many - 1) / 2) * size * 0.40, y - row * size * 0.34
            q = np.hypot(f.x - gx, f.y - gy) / (size * 0.235)
            f.put(low + 0.05 * (row in (1, 2)) + size * 0.24 * np.sqrt(np.maximum(0, 1 - q ** 2)), q < 1, "most")


def vine():
    """A vine that runs on: a waving stem, a leaf or a bunch of grapes in each bend, tendrils. Cut out, so that it lies on whatever it climbs."""
    f = Field(4.0, 1.0, 1024, tile=True)
    wave = lambda x: 0.5 + 0.25 * math.sin(math.pi * x)
    line = [(-2.4 + 4.8 * k / 120, wave(-2.4 + 4.8 * k / 120)) for k in range(121)]
    for k in range(-1, 5):  # one bend: a leaf above, grapes below, and the other way about
        x = -1.5 + k
        up = math.sin(math.pi * x) < 0
        c = (x, 0.70 if up else 0.32)
        if up:
            f.stroke(bow((x - 0.42, wave(x - 0.42)), (x + 0.02, 0.60), 0.18), [0.022, 0.018, 0.016], [0.03, 0.05], half_round(1.0), "most")
            vine_leaf(f, x + 0.02, 0.60, 0.33, 28 if k % 2 else -10)
        else:
            f.stroke(bow((x - 0.42, wave(x - 0.42)), (x, 0.50), -0.18), [0.022, 0.018, 0.016], [0.03, 0.05], half_round(1.0), "most")
            grapes(f, x, 0.46, 0.27)
            vine_leaf(f, x + 0.30, 0.37, 0.17, 120)
        s_ = 1 if up else -1
        curl = [(x + 0.42 + 0.085 * math.cos(a) * (1 - a / 14), wave(x + 0.42) + s_ * (0.16 + 0.085 * math.sin(a) * (1 - a / 14))) for a in (q * 0.42 for q in range(26))]
        f.stroke([(x + 0.30, wave(x + 0.30))] + curl, [0.014, 0.012, 0.008], [0.03, 0.04], half_round(1.0), "most")
    f.stroke(line, [0.040] * 3, [0.05] * 2, lambda d, t: 1.0 * np.sqrt(np.maximum(0, 1 - d ** 2)) + 0.12 * np.sin(t * 260 + d * 3), "most")
    f.save("vine", 1.1)


def anthemion():
    """Palmettes and lotus flowers by turns, joined by scrolls, over a small cord."""
    f = Field(4.0, 1.25, 1024, tile=True)
    f.put(np.full(f.x.shape, -0.06), f.y > -1)

    def one(x, w):
        for a, long_, wide in ((-78, 0.50, 0.050), (78, 0.50, 0.050), (-52, 0.63, 0.058), (52, 0.63, 0.058), (-26, 0.76, 0.064), (26, 0.76, 0.064), (0, 0.82, 0.072)):
            b = math.radians(a)
            f.stroke(bow((x + 0.05 * math.sin(b), 0.30), (x + long_ * 0.80 * math.sin(b), 0.30 + long_ * (0.62 + 0.38 * math.cos(b))), 0.16 * np.sign(a)), [wide * v for v in (0.5, 0.62, 0.8, 1.0, 1.15, 1.05, 0.5)], [0.02, 0.05, 0.06], lambda d, t: 0.75 * (0.75 - (d - 0.6) ** 2 * 1.6) - 0.4 * np.maximum(0, d - 0.86) / 0.14, "most")
        d = x + w / 2
        for a, long_, wide in ((-34, 0.80, 0.085), (34, 0.80, 0.085), (-15, 0.70, 0.075), (15, 0.70, 0.075), (0, 0.76, 0.090)):
            b = math.radians(a)
            f.stroke(bow((d, 0.30), (d + long_ * math.sin(b), 0.30 + long_ * math.cos(b)), -0.14 * np.sign(a)), [wide * v for v in drop], [0.02, 0.05, 0.04], spoon(0.6), "most")
        for s in (1, -1):
            curl = [(x + s * (0.235 + (0.12 - 0.0080 * q) * math.cos(0.45 * q - 2.6)), 0.20 + (0.12 - 0.0080 * q) * math.sin(0.45 * q - 2.6)) for q in range(14)]
            f.stroke([(x + s * 0.03, 0.27)] + curl, [0.030, 0.028, 0.020], [0.02, 0.05], half_round(1.0), "most")
            f.stroke(bow((d - s * 0.03, 0.27), (x + s * (w - 0.24) if s < 0 else d - 0.26, 0.10), 0.0) if False else bow((d + s * 0.02, 0.27), (d + s * 0.25, 0.085), s * 0.20), [0.028, 0.024], [0.03, 0.03], half_round(1.0), "most")
        q = np.hypot((f.x - x) / 0.075, (f.y - 0.29) / 0.085)
        f.put(0.04 + 0.09 * np.sqrt(np.maximum(0, 1 - q ** 2)), q < 1, "most")

    rows_of(f, one, 4)
    f.stroke([(-2.2, 0.035), (2.2, 0.035)], [0.034] * 2, [0.0] * 2, half_round(1.2), "most")
    f.save("anthemion", 1.0, ground=-0.06)


def guilloche():
    """Two bands plaited round a row of buttons."""
    f = Field(4.0, 1.0, 1024, tile=True)
    f.put(np.full(f.x.shape, -0.08), f.y > -1)
    at = [-2.6 + 5.2 * q / 260 for q in range(261)]
    for way in (1, -1):  # over at one crossing, under at the next
        f.stroke([(x, 0.5 + way * 0.335 * math.cos(math.pi * x)) for x in at], [0.125] * 2, [0.03 + way * 0.045 * math.sin(math.pi * x) for x in at], lambda d, t: 0.42 * np.sqrt(np.maximum(0, 1 - d ** 4)) - 0.30 * np.exp(-((d - 0.42) / 0.14) ** 2), "most")
    for k in range(-3, 4):
        q = np.hypot(f.x - k, f.y - 0.5) / 0.135
        f.put(0.0 + 0.13 * np.sqrt(np.maximum(0, 1 - q ** 2)) + 0.02 * np.cos(q * 9), q < 1, "most")
    f.save("guilloche", 1.0, ground=-0.08)


def lotus():
    """Lotus petals side by side, a second row looking out between them, each with a raised rim and a rib."""
    f = Field(4.0, 1.2, 1024, tile=True)
    f.put(np.full(f.x.shape, -0.10), f.y > -1)
    petal = lambda x, low: f.stroke([(x, -0.10), (x, 0.55), (x, 1.13)], [0.36, 0.43, 0.49, 0.50, 0.44, 0.27, 0.02], [low, low + 0.10, low + 0.06], lambda d, t: 0.16 * np.exp(-((d - 0.84) / 0.10) ** 2) + 0.20 * (1 - d ** 2) * (1 - 0.4 * t) + 0.05 * np.exp(-(d / 0.05) ** 2) - 0.25 * np.maximum(0, d - 0.93) / 0.07)
    rows_of(f, lambda x, w: petal(x + w / 2, -0.02), 4)
    rows_of(f, lambda x, w: petal(x, 0.06), 4)
    f.save("lotus", 1.0, ground=-0.10)


def interlace():
    """A plait of four cords, each cord grooved: the Celtic and the Romanesque carver's border."""
    f = Field(3.0, 1.0, 1024, tile=True)
    f.put(np.full(f.x.shape, -0.08), f.y > -1)
    tri = lambda u: 2 * abs(2 * (u - math.floor(u + 0.5))) - 1
    at = [-1.7 + 3.4 * q / 400 for q in range(401)]
    for k in range(4):  # three crossings on the way up, three on the way down, over and under by turns
        u = [x * 2 / 3 + k / 4 for x in at]
        f.stroke([(x, 0.5 + 0.37 * math.sin(math.pi / 2 * tri(v))) for x, v in zip(at, u)], [0.070] * 2, [0.03 + 0.032 * math.sin(6 * math.pi * v) for v in u], lambda d, t: 0.60 * np.sqrt(np.maximum(0, 1 - d ** 4)) - 0.34 * np.exp(-(d / 0.20) ** 2), "most")
    f.save("interlace", 1.0, ground=-0.08)


ALL = dict(acanthus=acanthus, egg_dart=egg_dart, beads=beads, volute=volute, rosette=rosette, vine=vine, anthemion=anthemion, guilloche=guilloche, lotus=lotus, interlace=interlace)
if __name__ == "__main__":
    for name in sys.argv[1:] or ALL:
        ALL[name]()
