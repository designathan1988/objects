"""More carved ornament, drawn with the tools of carve.py: leafy scrolls, swags of fruit, the key pattern, stars and crosses, arabesque, clouds,
shell heads, shields, folded linen, squared flowers. Run through carve.py: python3 tools/carve.py rinceau swags ..."""
import math

import numpy as np

from scipy.ndimage import gaussian_filter

from carve import Field, bow, curve, drop, grapes, half_round, rows_of, spoon

R = math.radians


def flow(points, n=8):
    """A smooth line through a few points."""
    m = (len(points) - 1) * n
    return [(curve([p[0] for p in points], k / m), curve([p[1] for p in points], k / m)) for k in range(m + 1)]


def spray(f, x, y, way, size, fan=((-58, 0.62), (58, 0.62), (-32, 0.84), (32, 0.84), (0, 1.0)), wide=0.17, low=0.03, bend=0.12):
    """A half leaf of acanthus: spoon-shaped fingers that spread from one point, `way` degrees from up, turning right."""
    for a, long_ in fan:
        b = R(a + way)
        f.stroke(bow((x, y), (x + size * long_ * math.sin(b), y + size * long_ * math.cos(b)), bend * np.sign(a)), [size * wide * v for v in drop], [low, low + 0.16 * size, low + 0.10 * size], spoon(0.62), "most")


def spiral(cx, cy, r0, r1, a0, sweep, n=90):
    """A line that winds inwards round (cx, cy), angles in degrees from the right, turning left."""
    return [(cx + (r0 + (r1 - r0) * t ** 0.8) * math.cos(R(a0 + sweep * t)), cy + (r0 + (r1 - r0) * t ** 0.8) * math.sin(R(a0 + sweep * t))) for t in (k / n for k in range(n + 1))]


def flower(f, x, y, r, petals=6, low=0.05):
    for ring_, (long_, w) in enumerate(((1.0, 0.44), (0.72, 0.40))):
        for k in range(petals):
            a = R(360 / petals * (k + 0.5 * ring_))
            f.stroke(bow((x + 0.1 * r * math.sin(a), y + 0.1 * r * math.cos(a)), (x + r * long_ * math.sin(a), y + r * long_ * math.cos(a)), 0), [r * w * v for v in (0.45, 0.8, 1.0, 1.0, 0.7, 0.25)], [low + 0.03 * ring_, low + (0.16 + 0.10 * ring_) * r, low + 0.10 * r], spoon(0.5), "most")
    q = np.hypot(f.x - x, f.y - y) / (r * 0.24)
    f.put(low + 0.30 * r + 0.24 * r * np.sqrt(np.maximum(0, 1 - q ** 2)), q < 1, "most")


def rinceau():
    """A leafy scroll that runs on: from each bend of the stem a tendril winds in round a flower, half leaves spring from its outside."""
    f = Field(4.0, 2.0, 1024, tile=True)
    f.put(np.full(f.x.shape, -0.10), f.y > -1)
    for k in range(-2, 3):
        x, s = 2 * k + 1, 1 if k % 2 else -1
        line = [(x - 1 + 2 * t, 1 - s * 0.86 * math.sin(math.pi * t) * (1 + 0.04 * math.sin(3 * math.pi * t))) for t in (q / 60 for q in range(61))]
        coil = [(px, 1 + s * (py - 1)) for px, py in spiral(x, 1, 0.86, 0.36, 200, -470)]
        groups = (0.55, 0.80, 1.0, 1.05, 0.86, 0.60)
        for n in range(44):  # fingers of leaf all along the outside, in hands of six, each hand smaller than the last
            t = 0.045 + 0.90 * n / 44
            a, r = 200 - 470 * t, 0.86 - 0.50 * t ** 0.8
            size, lean = (0.42 - 0.24 * t) * groups[n % 6], 66 - 30 * (n % 6) / 5
            b = R(a + 90 - 90 + 0)
            way = R(a) - R(90 - lean) * 1.0  # it leans the way the stem runs
            x0, y0 = r * math.cos(b), r * math.sin(b)
            x1, y1 = x0 + size * math.cos(way), y0 + size * math.sin(way)
            f.stroke([(x + p, 1 + s * q) for p, q in bow((x0, y0), (x1, y1), 0.20)], [size * 0.235 * v for v in drop], [0.02, 0.02 + 0.20 * size, 0.02 + 0.10 * size], spoon(0.62))
        for t in (0.20, 0.42, 0.63, 0.82):  # and a few on the inside
            a, r, size = 200 - 470 * t, 0.86 - 0.50 * t ** 0.8, 0.26 - 0.12 * t
            for k, g in enumerate((0.6, 1.0, 0.8)):
                b, way = R(a + 7 * k), R(a + 180 + 52 + 14 * k)
                x0, y0 = r * math.cos(b), r * math.sin(b)
                f.stroke([(x + p, 1 + s * q) for p, q in bow((x0, y0), (x0 + size * g * math.cos(way), y0 + size * g * math.sin(way)), -0.18)], [size * 0.27 * v for v in drop], [0.02, 0.06, 0.03], spoon(0.62))
        f.stroke(coil, [0.055, 0.050, 0.042, 0.030], [0.05, 0.08, 0.08], lambda d, t: 0.9 * np.sqrt(np.maximum(0, 1 - d ** 2)) - 0.25 * np.exp(-(d / 0.25) ** 2), "most")
        f.stroke(line, [0.066] * 3, [0.06] * 2, lambda d, t: 0.9 * np.sqrt(np.maximum(0, 1 - d ** 2)) - 0.25 * np.exp(-(d / 0.25) ** 2), "most")
        flower(f, x, 1, 0.31, 6)
        for q, way in ((0.13, -1), (0.87, 1)):  # what fills the corner outside the bend
            px, py = x - 1 + 2 * q, 1 - s * 0.86 * math.sin(math.pi * q)
            spray(f, px, py, (180 if s > 0 else 0) + 30 * way * (1 if s < 0 else -1), 0.52, fan=((-60, 0.55), (60, 0.55), (-34, 0.80), (34, 0.80), (0, 1.0)), wide=0.20)
            f.stroke(line, [0.066] * 3, [0.10] * 2, lambda d, t: 0.9 * np.sqrt(np.maximum(0, 1 - d ** 2)) - 0.25 * np.exp(-(d / 0.25) ** 2), "most")
    f.save("rinceau", 1.0, ground=-0.10)


def swags():
    """Heavy garlands of fruit and leaves that hang from bows of ribbon, two to the picture."""
    f = Field(4.0, 1.6, 1024, tile=True)
    f.put(np.full(f.x.shape, -0.08), f.y > -1)
    rnd = np.random.default_rng(7)
    seeds = [tuple(rnd.random(5)) for _ in range(200)]
    for k in range(-1, 2):
        x = 2.0 * k
        rope = lambda t: (x + 2 * t, 1.18 - 0.86 * (1 - (2 * t - 1) ** 2))
        for i in range(46):  # leaves first, looking out of both edges
            t = (i + 0.5) / 46
            fat, p, q, e = 0.09 + 0.15 * math.sin(math.pi * t), rope(t), rope(t + 0.01), seeds[i]
            way = math.degrees(math.atan2(q[0] - p[0], q[1] - p[1])) + (70 if i % 2 else -70) * (1 if t < 0.5 else 1) + 40 * (e[0] - 0.5)
            b = R(way)
            f.stroke(bow(p, (p[0] + 2.0 * fat * math.sin(b), p[1] + 2.0 * fat * math.cos(b)), 0.10 * (1 if i % 2 else -1)), [fat * 0.40 * v for v in (0.4, 0.8, 1.0, 0.9, 0.6, 0.05)], [0.02, 0.05 + 0.02 * e[1], 0.03], lambda d, u: 0.5 * (0.6 - (d - 0.55) ** 2) + 0.35 * np.exp(-(d / 0.10) ** 2), "most")
        for i in range(54):  # fruit
            t = (i + 0.5) / 54
            fat, p, e = 0.09 + 0.15 * math.sin(math.pi * t), rope(t), seeds[60 + i]
            r = fat * (0.36 + 0.24 * e[2])
            gx, gy = p[0] + fat * 1.05 * (e[0] - 0.5), p[1] + fat * 1.5 * (e[1] - 0.5)
            q = np.hypot(f.x - gx, f.y - gy) / r
            seam = 0.05 * r * np.cos(np.arctan2(f.y - gy, f.x - gx) * 5) * (e[3] > 0.6) - 0.35 * r * np.exp(-((q / 0.16) ** 2)) * (e[3] > 0.3)
            f.put(0.05 + 0.10 * fat / 0.24 * (1 - abs(e[1] - 0.5) * 1.4) + r * 0.95 * np.sqrt(np.maximum(0, 1 - q ** 2)) + seam, q < 1, "most")
        for s in (1, -1):  # the ribbon: a loop, a tail that flutters
            f.stroke(flow([(x + s * a, 1.24 + b) for a, b in ((0.02, 0.0), (0.16, 0.16), (0.30, 0.22), (0.36, 0.13), (0.26, 0.03), (0.04, -0.03))]), [0.030, 0.050, 0.055, 0.050, 0.030], [0.10, 0.14, 0.12], lambda d, t: 0.4 * (1 - d ** 4) - 0.3 * np.exp(-((d - 0.6) / 0.2) ** 2), "most")
            f.stroke(flow([(x + s * a, b) for a, b in ((0.03, 1.22), (0.13, 1.02), (0.05, 0.80), (0.15, 0.58), (0.08, 0.36), (0.17, 0.20))]), [0.030, 0.050, 0.055, 0.060, 0.055, 0.060], [0.12, 0.08, 0.10, 0.05, 0.06], lambda d, t: 0.4 * (1 - d ** 4) - 0.3 * np.exp(-((d - 0.6) / 0.2) ** 2), "most")
        flower(f, x, 1.23, 0.13, 6, low=0.12)
    f.save("swags", 1.0, ground=-0.08)


def fret():
    """The key pattern: one raised band that turns in and out again, four times, between two fillets."""
    f = Field(4.0, 1.2, 1024, tile=True)
    f.put(np.full(f.x.shape, -0.07), f.y > -1)
    flat = lambda d, t: 0.9 * np.minimum(1, (1 - d) / 0.16)
    unit = [(0, 0.23), (0, 0.97), (0.80, 0.97), (0.80, 0.42), (0.40, 0.42), (0.40, 0.69), (0.60, 0.69)]
    for k in range(-3, 3):
        f.stroke([(k + a, b) for a, b in unit[:1] + unit[1:]], [0.062] * 2, [0.0] * 2, flat, "most")
        f.stroke([(k - 0.001, 0.23), (k + 0.2 - 0.2, 0.23)], [0.062] * 2, [0.0] * 2, flat, "most")
        f.stroke([(k, 0.23), (k + 1.0, 0.23)], [0.062] * 2, [0.0] * 2, flat, "most")
    for y in (0.045, 1.155):
        f.stroke([(-2.3, y), (2.3, y)], [0.040] * 2, [0.0] * 2, half_round(1.2), "most")
    f.save("fret", 1.0, ground=-0.07)


def girih():
    """Eight-pointed stars and the crosses between them, each with its own leafwork: the tiled and plastered walls of Persia and Granada."""
    f = Field(4.0, 4.0, 1024, tile=True)
    f.put(np.full(f.x.shape, -0.10), f.y > -1)
    for i in range(-2, 3):
        for j in range(-1, 4):
            x, y = 2.0 * i, 2.0 * j + 1
            u, v = np.abs(f.x - x), np.abs(f.y - y)
            star = np.minimum(np.maximum(u, v), (u + v) / math.sqrt(2)) / 0.707  # two squares, one turned
            inside = star < 0.945
            f.put(0.10 * np.clip((0.945 - star) / 0.03, 0, 1) - 0.13 * np.clip((0.84 - star) / 0.03, 0, 1), inside, "most")
            f.put(np.where(star < 0.82, -0.03, -1), star < 0.82, "most")
            for k in range(8):
                a = R(45 * k)
                f.stroke(bow((x + 0.12 * math.sin(a), y + 0.12 * math.cos(a)), (x + 0.66 * math.sin(a), y + 0.66 * math.cos(a)), 0), [0.13 * q for q in (0.35, 0.75, 1.0, 0.95, 0.6, 0.05)], [0.0, 0.05, 0.02], spoon(0.55), "most")
                a = R(45 * k + 22.5)
                f.stroke([(x + 0.12 * math.sin(a), y + 0.12 * math.cos(a)), (x + 0.44 * math.sin(a), y + 0.44 * math.cos(a))], [0.022] * 2, [0.0] * 2, half_round(1.2), "most")
            q = np.hypot(f.x - x, f.y - y) / 0.15
            f.put(0.05 + 0.10 * np.sqrt(np.maximum(0, 1 - q ** 2)), q < 1, "most")
            x, y = x + 1, y + 1  # the cross: what four stars leave
            u, v = np.abs(f.x - x), np.abs(f.y - y)
            off = 9.0
            for a, b in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
                p, q = np.abs(f.x - x - a), np.abs(f.y - y - b)
                off = np.minimum(off, np.minimum(np.maximum(p, q), (p + q) / math.sqrt(2)) / 0.707)
            near = (u < 1) & (v < 1)
            f.put(0.10 * np.clip((off - 1.055) / 0.03, 0, 1) - 0.13 * np.clip((off - 1.17) / 0.03, 0, 1), near & (off > 1.055), "most")
            for k in range(4):
                a = R(90 * k)
                f.stroke(bow((x + 0.05 * math.sin(a), y + 0.05 * math.cos(a)), (x + 0.74 * math.sin(a), y + 0.74 * math.cos(a)), 0), [0.13 * q for q in (0.3, 0.7, 1.0, 1.05, 0.8, 0.45, 0.04)], [0.0, 0.05, 0.02], spoon(0.55), "most")
                f.stroke([(x + 0.10 * math.sin(a), y + 0.10 * math.cos(a)), (x + 0.60 * math.sin(a), y + 0.60 * math.cos(a))], [0.018, 0.014, 0.004], [0.03] * 2, half_round(1.2), "most")
            flower(f, x, y, 0.15, 6, low=0.02)
    f.save("girih", 1.0, ground=-0.10)


def arabesque():
    """Stems that wind and part, split leaves and buds, the same to the left and to the right, over the whole ground."""
    f = Field(4.0, 4.0, 1024, tile=True)
    f.put(np.full(f.x.shape, -0.10), f.y > -1)
    stem = lambda line, w=0.040: f.stroke(line, [w, w * 1.05, w * 0.9, w * 0.7], [0.05, 0.07, 0.05], half_round(1.0), "most")

    def split(ox, oy, s, x, y, way, size):
        """The split leaf: a long half and a short one that turn away from each other, a bud between."""
        for b, long_, w, turn_ in ((-34, 0.66, 0.17, -0.20), (22, 1.0, 0.21, 0.24), (-6, 0.52, 0.12, 0.0)):
            c = R(way + b)
            f.stroke([(ox + s * px, oy + py) for px, py in bow((x, y), (x + size * long_ * math.sin(c), y + size * long_ * math.cos(c)), -turn_)], [size * w * v for v in drop], [0.02, 0.03 + 0.10 * size, 0.04], spoon(0.6))

    for ox, oy in [(a, b) for a in (-4, 0, 4) for b in (-4, 0, 4)] + [(a, b) for a in (-2, 2) for b in (-2, 2, 6)]:
        for s in (1, -1):
            big, small = spiral(0.96, 1.00, 0.70, 0.17, 190, -500), spiral(1.00, 2.22, 0.50, 0.13, 250, 430)
            for n in range(13):
                t = 0.06 + 0.86 * n / 12
                a, r = 190 - 500 * t, 0.70 - 0.53 * t ** 0.8
                side = 1 if n % 2 == 0 else -1
                split(ox, oy, s, 0.96 + r * math.cos(R(a)), 1.00 + r * math.sin(R(a)), 90 - a + (56 if side > 0 else 124), (0.52 - 0.26 * t) * (1 if side > 0 else 0.66))
            for n in range(9):
                t = 0.10 + 0.80 * n / 8
                a, r = 250 + 430 * t, 0.50 - 0.37 * t ** 0.8
                side = 1 if n % 2 == 0 else -1
                split(ox, oy, s, 1.00 + r * math.cos(R(a)), 2.22 + r * math.sin(R(a)), 90 - a - (56 if side > 0 else 124), (0.40 - 0.18 * t) * (1 if side > 0 else 0.7))
            stem([(ox + s * px, oy + py) for px, py in flow([(0.0, 0.02), (0.10, 0.36), (0.20, 0.70)] + big[4::5], 5)])
            stem([(ox + s * px, oy + py) for px, py in flow([(0.0, 1.98), (0.36, 1.84), (0.66, 1.80)] + small[6::5], 5)], 0.034)
            flower(f, ox + s * 0.96, oy + 1.00, 0.19, 5, low=0.04)
            flower(f, ox + s * 1.00, oy + 2.22, 0.15, 5, low=0.04)
        for a, long_ in ((-52, 0.40), (52, 0.40), (-26, 0.54), (26, 0.54), (0, 0.62)):  # a palmette on the middle line
            f.stroke(bow((ox, oy + 1.28), (ox + long_ * 0.9 * math.sin(R(a)), oy + 1.28 + long_ * math.cos(R(a))), 0.12 * np.sign(a)), [0.085 * v for v in drop], [0.04, 0.09, 0.06], spoon(0.6), "most")
        for low, size, fan in ((0.02, 1.55, ((-40, 0.62), (40, 0.62), (-27, 0.84), (27, 0.84), (-13, 0.98), (13, 0.98), (0, 1.04))), (0.10, 0.98, ((-46, 0.66), (46, 0.66), (-22, 0.90), (22, 0.90), (0, 1.0))), (0.18, 0.52, ((-34, 0.8), (34, 0.8), (0, 1.0)))):  # a great blossom in the field above
            for b, long_ in fan:
                c = R(b)
                f.stroke(bow((ox + 0.04 * np.sign(b), oy + 2.14), (ox + size * long_ * 0.80 * math.sin(c), oy + 2.14 + size * long_ * math.cos(c)), 0.24 * np.sign(b)), [(0.13 + 0.03 * size) * v for v in drop], [low, low + 0.05, low + 0.02], spoon(0.55))
        for b, long_ in ((-24, 0.42), (24, 0.42), (0, 0.60)):  # a bud where the stems part
            c = R(b)
            f.stroke(bow((ox, oy + 0.34), (ox + long_ * math.sin(c), oy + 0.34 + long_ * math.cos(c)), 0.16 * np.sign(b)), [0.075 * v for v in drop], [0.03, 0.08, 0.05], spoon(0.6), "most")
        q = np.hypot((f.x - ox) / 0.10, (f.y - oy - 1.27) / 0.10)
        f.put(0.06 + 0.08 * np.sqrt(np.maximum(0, 1 - q ** 2)), q < 1, "most")
    f.save("arabesque", 1.0, ground=-0.10)


def clouds():
    """Curling clouds in the Chinese manner: heads of three scrolls, long tails drawn out behind them."""
    f = Field(4.0, 1.2, 1024, tile=True)
    f.put(np.full(f.x.shape, -0.08), f.y > -1)
    body = lambda d, t: 0.55 * np.sqrt(np.maximum(0, 1 - d ** 4)) - 0.40 * np.exp(-((d - 0.35) / 0.18) ** 2)

    def one(x, w):
        y = 0.56
        for s in (1, -1):
            f.stroke([(x + s * (px - x), py) for px, py in spiral(x + 0.26, y - 0.06, 0.24, 0.05, 205, 500)], [0.052, 0.056, 0.050, 0.036], [0.05, 0.08, 0.08], body, "most")
            f.stroke(flow([(x + s * a, y + b) for a, b in ((0.02, -0.33), (0.20, -0.42), (0.38, -0.34), (0.54, -0.42), (0.74, -0.36))]), [0.052, 0.050, 0.042, 0.030, 0.008], [0.03, 0.05, 0.02], body, "most")
            f.stroke([(x + s * (px - x), py) for px, py in spiral(x + 0.13, y + 0.28, 0.17, 0.045, 270, 440)], [0.046, 0.050, 0.046, 0.034], [0.09, 0.12, 0.10], body, "most")
        q = np.hypot((f.x - x) / 0.07, (f.y - y + 0.02) / 0.09)
        f.put(0.10 + 0.07 * np.sqrt(np.maximum(0, 1 - q ** 2)), q < 1, "most")

        for s in (1, -1):  # little ones that drift between
            px = x + s * 0.667
            f.stroke(flow([(px - 0.26, y + 0.24), (px - 0.10, y + 0.30), (px + 0.06, y + 0.23), (px + 0.24, y + 0.27)]), [0.010, 0.032, 0.042, 0.010], [0.02, 0.06, 0.02], body, "most")
            f.stroke(spiral(px + 0.02, y + 0.36, 0.085, 0.02, 230, 400), [0.030, 0.032, 0.022], [0.05, 0.08, 0.06], body, "most")

    for k in range(-2, 3):
        one(k * 1.333 + 0.667 - 0.667, 1.333)
    f.save("clouds", 1.0, ground=-0.08)


def shell_head():
    """The head of a niche: a scallop, its ribs spread from a small scroll at the foot. Cut out to the half round."""
    f = Field(2.0, 1.0, 1024)
    r, a = np.hypot(f.x, f.y), np.degrees(np.arctan2(f.x, f.y))
    n = 13
    c = (a / (180 / n) + 0.5 * 0) % 1 if n % 2 == 0 else ((a + 90) / (180 / n)) % 1
    rib = np.sqrt(np.maximum(0, 1 - (2 * c - 1) ** 2))
    edge = 0.955 + 0.040 * rib  # scalloped along the outside
    f.put(0.05 + 0.10 * r * rib + 0.10 * r - 0.16 * np.maximum(0, r - 0.90) / 0.10, (r < edge) & (r > 0.10), "most")
    for s in (1, -1):
        f.stroke(spiral(s * 0.11, 0.085, 0.085, 0.02, 90 + s * 90, -s * 420), [0.030, 0.026, 0.018], [0.16, 0.16], half_round(1.0), "most")
    q = np.hypot(f.x / 0.10, f.y / 0.16)
    f.put(0.12 + 0.12 * np.sqrt(np.maximum(0, 1 - q ** 2)), q < 1, "most")
    f.save("shell_head", 1.0)


def shield():
    """A shield bulging in a frame of rolled straps, leaves about it, a shell on top. What it bears is left to the player."""
    f = Field(2.0, 2.0, 1024)
    for a, x, y, size in ((-118, 0.50, 0.52, 0.46), (-84, 0.62, 0.84, 0.36), (-60, 0.62, 1.16, 0.34), (-150, 0.26, 0.34, 0.36)):
        for s in (1, -1):
            spray(f, s * x, y, -s * a, size, low=0.02)
    u, v = np.abs(f.x) / 0.56, (f.y - 0.98) / 0.70
    side = np.where(v > -0.1, 1 - 0.10 * np.sin(np.pi * np.clip((v + 0.1) / 1.0, 0, 1)), np.sqrt(np.maximum(0, 1 - (np.maximum(0, -v - 0.1) / 0.92) ** 1.7)))
    d = np.maximum(u / np.maximum(side, 1e-3), v / 0.92)
    f.put(0.16 + 0.14 * gaussian_filter(np.sqrt(np.maximum(0, 1 - np.clip(d, 0, 1) ** 2.4)), 30) - 0.05 * ((d > 0.86) & (d < 0.92)), (d < 1) & (v > -1.02), "most")
    for s in (1, -1):
        band = lambda pts, w: f.stroke([(s * a, b) for a, b in pts] if len(pts) > 60 else flow([(s * a, b) for a, b in pts]), w, [0.12, 0.20, 0.16], lambda d, t: 0.55 * np.sqrt(np.maximum(0, 1 - d ** 4)) - 0.35 * np.exp(-(d / 0.35) ** 2), "most")
        band(flow([(-0.02, 0.17), (0.26, 0.24), (0.50, 0.46), (0.63, 0.80)] + spiral(0.72, 0.94, 0.15, 0.04, 250, 400)[8::5], 5), [0.075, 0.080, 0.075, 0.062, 0.040])
        band(flow([(0.0, 1.70), (0.24, 1.75), (0.44, 1.72)] + spiral(0.66, 1.52, 0.17, 0.04, 112, -420)[2::5], 5), [0.070, 0.075, 0.070, 0.058, 0.038])
        band([(0.58, 1.34), (0.56, 1.20), (0.62, 1.08)], [0.05, 0.05, 0.04])
    for k in range(9):
        a = R(-72 + 18 * k)
        f.stroke([(0.05 * math.sin(a), 1.66 + 0.05 * math.cos(a)), (0.25 * math.sin(a), 1.66 + 0.27 * math.cos(a))], [0.016, 0.034, 0.048], [0.20, 0.24, 0.18], half_round(1.0), "most")
    q = np.hypot(f.x / 0.07, (f.y - 1.66) / 0.06)
    f.put(0.26 + 0.05 * np.sqrt(np.maximum(0, 1 - q ** 2)), q < 1, "most")
    f.save("shield", 1.0)


def linenfold():
    """A panel carved like a hanging cloth in upright folds, its hem curling at the top and the foot."""
    f = Field(1.0, 2.0, 1024)
    x = f.x / 0.44
    fold = lambda x: 0.055 * np.abs(np.cos(np.pi * 2.0 * x)) ** 0.7 + 0.030 * np.cos(np.pi * 4.0 * x) + 0.05 * np.exp(-(x / 0.10) ** 2) + 0.03 * (1 - x ** 2)
    hem = 0.085 * np.abs(np.sin(np.pi * 2.0 * x)) + 0.05 * (1 - np.abs(x)) + 0.03 * np.exp(-(x / 0.12) ** 2)
    high = np.minimum(1.90 + hem * 0.55 - 0.02, 1.97)
    low = 2 - high
    inside = (np.abs(x) < 1) & (f.y < high) & (f.y > low)
    lip = np.exp(-((np.minimum(high - f.y, f.y - low) - 0.03) / 0.016) ** 2)
    f.put(np.full(f.x.shape, -0.05), f.y > -1)
    f.put(0.02 + fold(x) + 0.014 * lip, inside)
    for s in (1, -1):
        f.stroke([(s * 0.475, 0.0), (s * 0.475, 2.0)], [0.022] * 2, [-0.03] * 2, half_round(1.4), "most")
    for y in (0.025, 1.975):
        f.stroke([(-0.5, y), (0.5, y)], [0.022] * 2, [-0.03] * 2, half_round(1.4), "most")
    f.save("linenfold", 1.0, ground=-0.05)


def diaper():
    """Small square flowers side by side over the whole ground, a fillet round each: the Gothic carver's wall."""
    f = Field(4.0, 4.0, 1024, tile=True)
    f.put(np.full(f.x.shape, -0.08), f.y > -1)
    for i in range(-3, 4):
        for j in range(-1, 6):
            x, y = i + 0.5, j + 0.5
            if not (-3 < x < 3):
                continue
            for k in range(4):
                a = R(90 * k + 45)
                f.stroke(bow((x + 0.05 * math.sin(a), y + 0.05 * math.cos(a)), (x + 0.52 * math.sin(a), y + 0.52 * math.cos(a)), 0), [0.17 * v for v in (0.4, 0.8, 1.05, 1.0, 0.6, 0.1)], [0.0, 0.05, 0.02], spoon(0.6), "most")
                a = R(90 * k)
                f.stroke([(x + 0.05 * math.sin(a), y + 0.05 * math.cos(a)), (x + 0.32 * math.sin(a), y + 0.32 * math.cos(a))], [0.05, 0.06, 0.02], [0.01, 0.0], half_round(0.9), "most")
            q = np.hypot(f.x - x, f.y - y) / 0.09
            f.put(0.05 + 0.07 * np.sqrt(np.maximum(0, 1 - q ** 2)), q < 1, "most")
    for k in range(-2, 3):
        f.stroke([(k, -0.2), (k, 4.2)], [0.045] * 2, [-0.01] * 2, half_round(1.1), "most")
        f.stroke([(-2.2, k + 2), (2.2, k + 2)], [0.045] * 2, [-0.01] * 2, half_round(1.1), "most")
    f.save("diaper", 1.0, ground=-0.08)


def festoon(which):
    """A straight thick garland that runs on, to be bent round a ring or an arch: its leaves and its fruit as two pictures, so that each has its own colour."""
    f = Field(4.0, 1.0, 1024, tile=True)
    e = np.random.default_rng(11).random((120, 5))
    if which == "leaves":
        for lap in range(-1, 2):
            for i in range(60):
                x, side = (i + 0.5) / 60 * 4 - 2 + 4 * lap, (-1, 1, 0)[i % 3]
                y, way = 0.5 + 0.10 * side, 90 - side * (52 + 22 * (e[i, 0] - 0.5)) + 14 * (e[i, 1] - 0.5)
                long_, c = 0.44 + 0.06 * e[i, 2] - 0.06 * (side == 0), R(way)
                f.stroke(bow((x, y), (x + long_ * math.sin(c), y + long_ * math.cos(c)), 0.10 * side), [0.085 * v for v in (0.3, 0.8, 1.05, 1.0, 0.75, 0.40, 0.03)], [0.02, 0.07 + 0.03 * e[i, 3], 0.05], lambda d, t: 0.50 * (0.65 - (d - 0.55) ** 2 * 1.3) - 0.30 * np.maximum(0, d - 0.86) / 0.14 + 0.35 * np.exp(-(d / 0.10) ** 2))
    else:
        for lap in range(-1, 2):
            for k in range(6):
                x = (k + 0.5) / 6 * 4 - 2 + 4 * lap
                if k % 3 == 1:
                    grapes(f, x, 0.70, 0.30, low=0.06)
                    continue
                for n, (dx, dy, r) in enumerate(((-0.13, 0.08, 0.135), (0.13, 0.11, 0.115), (0.02, -0.14, 0.145)) if k % 3 == 0 else ((-0.12, -0.05, 0.125), (0.10, 0.03, 0.155), (0.0, 0.22, 0.085), (0.02, -0.22, 0.085))):
                    gx, gy = f.x - x - dx, f.y - 0.5 - dy
                    q = np.hypot(gx, gy * (0.86 if n == 1 else 1)) / r
                    seam = -0.05 * r * np.abs(np.cos(np.arctan2(gy, gx) * 2.5)) ** 6 * (n % 2) - 0.45 * r * np.exp(-((q / 0.14) ** 2)) * (n != 1)
                    f.put(0.06 + r * np.sqrt(np.maximum(0, 1 - q ** 2)) + seam, q < 1, "most")
    f.save("festoon_" + which, 1.0)


MORE = dict(rinceau=rinceau, swags=swags, fret=fret, girih=girih, arabesque=arabesque, clouds=clouds, shell_head=shell_head, shield=shield, linenfold=linenfold, diaper=diaper, festoon_leaves=lambda: festoon("leaves"), festoon_fruit=lambda: festoon("fruit"))
