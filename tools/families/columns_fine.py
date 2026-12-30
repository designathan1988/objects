"""build.structure, columns made again with what they share: moulded bases, shafts with real flutes, capitals carved leaf by leaf. Usage: python tools/families/columns_fine.py"""
import math

from lib import *
from facade import M, METAL, STONE, on
from kit_facade import coil, num

BODY = lambda d="limestone", pt="Pedra", en="Stone", id="body": stuff(id, pt, en, d, "stone wall rock wood clay concrete")
D = lambda v: v if isinstance(v, str) else "0" if v == 0 else f"dm * {num(v)}"
c_, s_ = lambda a: math.cos(math.radians(a)), lambda a: math.sin(math.radians(a))
rows = lambda q: [[D(a), D(b)] for a, b in q]


# ------------------------------------------------------------------ mouldings: each gives points (radius, height) going up, in diameters
def roll(r, y, h, out=None, seg=6):
    """A round bead, `h` high, that stands out half its height."""
    o = h / 2 if out is None else out
    return [(r + o * s_(180 * k / seg), y + h / 2 - h / 2 * c_(180 * k / seg)) for k in range(seg + 1)]


def hollow(r0, y0, r1, y1, deep, seg=6):
    """A hollow between two edges."""
    return [(r0 + (r1 - r0) * t - deep * 4 * t * (1 - t), y0 + (y1 - y0) * t) for t in (k / seg for k in range(seg + 1))]


def swell(r0, y0, r1, y1, seg=6):
    """A quarter round that widens upwards."""
    return [(r0 + (r1 - r0) * s_(90 * k / seg), y0 + (y1 - y0) * (1 - c_(90 * k / seg))) for k in range(seg + 1)]


def turned(points, y, m, lv=MID, **k):
    """A turned body closed at the axis; `y` a formula, its foot."""
    q = [(0, points[0][1]), *points, (0, points[-1][1])]
    q = [a for n, a in enumerate(q) if n == 0 or a != q[n - 1]]
    return lathe(rows(q), [0, y, 0], m, lv, **{"around": 32, **k})


attic = lambda f=1.0: [*roll(0.555, 0.16, 0.17), (0.555, 0.35), *hollow(0.575, 0.36, 0.53, 0.44, 0.035), (0.545, 0.45), *roll(0.53, 0.455, 0.10), (0.525, 0.575), *hollow(0.525, 0.575, 0.5, 0.63, 0)]


def base_(m, y="0", spurs=False):
    out = [box(D(1.36), D(0.16), D(1.36), [0, y, 0], m, ALL, round=0.006), turned(attic(), y, m, NEAR), turned([(0.64, 0.16), (0.64, 0.33), (0.55, 0.38), (0.58, 0.55), (0.5, 0.63)], y, m, [1, 1], around=20), cyl(D(0.6), D(0.47), [0, f"{y} + {D(0.16)}", 0], m, FAR, D(0.5))]
    if spurs:  # a leaf that grips each corner of the plinth
        out.append(skin([[0, D(0.335), D(0.555)], [0, D(0.285), D(0.665)], [0, D(0.215), D(0.745)], [0, D(0.175), D(0.83)], [0, D(0.17), D(0.885)]], [[D(0.045), D(0.02)], [D(0.095), D(0.035), D(0.03)], [D(0.085), D(0.04), D(0.03)], [D(0.05), D(0.03), D(0.02)], [D(0.008), D(0.008)]], [0, y, 0], m, NEAR, count=4, turn=[0, "i * 90 + 45", 0], steps=3, around=10))
    return out


def shaft(m, y0, y1, r0=0.5, r1=0.42, flutes=0, deep=0.028, fillet=0.22, when="1"):
    """A shaft that swells and thins; with flutes each one is a true hollow between two flat edges."""
    r = lambda t: r0 - (r0 - r1) * t ** 1.8
    long = f"({y1} - ({y0}))"
    plain = [["0", y0], *[[D(r(t)), f"{y0} + {long} * {num(t)}"] for t in (0, 0.25, 0.5, 0.75, 1)], ["0", y1]]
    if not flutes:
        return [lathe(plain, [0, 0, 0], m, NEAR, around=32, when=when), lathe(plain, [0, 0, 0], m, [1, 2], around=16, when=when)]
    step, net = 360 / flutes, []
    for t in (0, 0.35, 0.7, 1):
        for q, d in ((0, 0), (fillet, 0), (fillet + (1 - fillet) * 0.22, 0.72), (fillet + (1 - fillet) * 0.5, 1), (fillet + (1 - fillet) * 0.78, 0.72), (1, 0)):
            a, R = (q - 0.5) * step, r(t) - deep * d
            net.append([D(R * s_(a)), f"{y0} + {long} * {num(t)}", D(R * c_(a))])
    end = lambda y, q, up: cyl(D(q), D(0.03), [0, y if up else f"{y} - {D(0.03)}", 0], m, NEAR, when=when)
    return [shell(6, net, 0.012, [0, 0, 0], m, NEAR, count=flutes, turn=[0, f"i * {num(step)}", 0], flat=True, hide="back left right", when=when), end(y0, r0 - 0.002, True), end(y1, r1 - 0.002, False), lathe(plain, [0, 0, 0], m, [1, 2], around=16, when=when)]


# ------------------------------------------------------------------ capitals: y is a formula, the head of the shaft; r the radius there
def ach(spine, wide, y, m, count_, phase=0.0, lv=NEAR, thick=0.03, lobes=4, **k):
    """A ring of carved leaves: `spine` (how far out, how high) from foot to tip, `wide` its greatest half width; the edge has lobes."""
    n, pts = 4 * lobes, []
    def at(t):
        t *= len(spine) - 1
        a = min(int(t), len(spine) - 2)
        f = t - a
        p = [spine[max(0, min(len(spine) - 1, a + d))] for d in (-1, 0, 1, 2)]
        h = lambda i: 0.5 * (2 * p[1][i] + (p[2][i] - p[0][i]) * f + (2 * p[0][i] - 5 * p[1][i] + 4 * p[2][i] - p[3][i]) * f * f + (3 * p[1][i] - p[0][i] - 3 * p[2][i] + p[3][i]) * f ** 3)
        return h(0), h(1)
    path, rings = [], []
    for j in range(n + 1):
        t = j / n
        a, b = at(t)
        full = (0.72 + 0.28 * math.sin(math.pi * min(1, t * 1.15))) * (1 - (max(0, t - 0.55) / 0.45) ** 1.6 * 0.97)
        w = wide * full * (1 - 0.36 * (0.5 + 0.5 * math.cos(2 * math.pi * lobes * t + math.pi)) * (t < 0.93))
        path.append([0, D(b), D(a)])
        rings.append([D(max(0.004, w)), D(thick * (1.1 - 0.8 * t)), D(thick * (0.6 - 0.3 * t)), 0.5 if 0.04 < t < 0.9 else 0.2])
    return skin(path, rings, [0, y, 0], m, lv, count=count_, turn=[0, f"i * {num(360 / count_)} + {num(phase)}", 0], steps=1, around=16, folds=8, **k)


def plate(y, half, high, bow, m, lv=ALL, cut=0.09):
    """The slab on a leafy capital: its sides curve in, its corners are cut."""
    q = []
    for j in range(4):
        for x, z in [(half - cut, half), *[(x, half - bow * (1 - (x / (half - cut)) ** 2)) for x in [(half - cut) * f for f in (0.7, 0.35, 0, -0.35, -0.7)]], (-half + cut, half)]:
            q.append([x * c_(90 * j) - z * s_(90 * j), x * s_(90 * j) + z * c_(90 * j)])
    return prism(D(high), rows(q), [0, f"{y} + {D(high / 2)}", 0], m, lv, turn=[-90, 0, 0], round=0.004)


def corinth(y, m, r=0.42, high=1.1):
    path = [(0.44, 0.52), (0.50, 0.70), (0.60, 0.84), (0.735, 0.93)] + [(0.735 + 0.085 * (1 - 0.13 * k) * s_(50 * k), 0.845 + 0.085 * (1 - 0.13 * k) * c_(50 * k)) for k in range(1, 7)]
    small = [(0.45, 0.60), (0.49, 0.74), (0.535, 0.84)] + [(0.535 + 0.05 * (1 - 0.13 * k) * s_(55 * k), 0.79 + 0.05 * (1 - 0.13 * k) * c_(55 * k)) for k in range(1, 6)]
    ribbon = lambda q, w: [[D(w * (1 - 0.35 * j / len(q))), D(0.018)] for j in range(len(q))]
    return [turned([*roll(r, 0.0, 0.055), (r - 0.012, 0.06), (r - 0.01, 0.5), (r + 0.04, 0.8), (r + 0.13, 0.93), (r + 0.13, 0.96)], y, m, MID, around=24), ach([(0.435, 0.05), (0.455, 0.24), (0.50, 0.38), (0.585, 0.43), (0.615, 0.36)], 0.205, y, m, 8, lv=MID), ach([(0.435, 0.10), (0.46, 0.42), (0.51, 0.64), (0.62, 0.71), (0.655, 0.62)], 0.20, y, m, 8, 22.5, lv=MID),
            skin([[0, D(b), D(a)] for a, b in path], ribbon(path, 0.075), [0, y, 0], m, MID, count=4, turn=[0, "i * 90 + 45", 0], steps=1, around=8), skin([[0, D(b), D(a)] for a, b in small], ribbon(small, 0.045), [0, y, 0], m, NEAR, count=8, turn=[0, "floor(i / 2) * 90 + (i % 2 == 0 ? -13 : 13)", 0], steps=1, around=8),
            ball(D(0.075), [f"{D(0.60)} * sin(i * 90)", f"{y} + {D(1.03)}", f"{D(0.60)} * cos(i * 90)"], m, NEAR, count=4), *[skin([[D(q * s_(72 * k)), D(q * c_(72 * k)), D(z)] for q, z in ((0.02, 0), (0.07, 0.02), (0.10, 0.01))], [[D(0.02), D(0.012)], [D(0.034), D(0.012)], [D(0.01), D(0.008)]], [f"{D(0.655)} * sin(i * 90)", f"{y} + {D(1.03)}", f"{D(0.655)} * cos(i * 90)"], m, NEAR, count=4, turn=[0, "i * 90", 0], steps=2, around=6) for k in range(5)], plate(f"{y} + {D(0.96)}", 0.72, 0.14, 0.13, m)]


def ionic(y, m, r=0.42):
    """Two scrolls joined by a sagging channel before and behind, cushions between them, eggs below, a small moulded slab."""
    spiral = coil(D(0.205), 2.4, 90, way=-1, end=0.16, seg=14)
    out = [turned([*roll(r, 0.0, 0.05), (r + 0.005, 0.055), *swell(r + 0.005, 0.06, 0.56, 0.20), (0.56, 0.24)], y, m, MID, around=28), skin([[0, D(0.075), D(0.475)], [0, D(0.12), D(0.515)], [0, D(0.17), D(0.545)], [0, D(0.20), D(0.545)]], [[D(0.012), D(0.012)], [D(0.034), D(0.026)], [D(0.042), D(0.030)], [D(0.030), D(0.022)]], [0, y, 0], m, NEAR, count=20, turn=[0, "i * 18 + 9", 0], steps=2, around=8)]
    for s in (1, -1):
        out += [lathe([[D(a), D(b)] for a, b in [(0, -0.50), (0.205, -0.50), (0.205, -0.43), *[(0.205 - 0.075 * s_(180 * k / 8), -0.43 + 0.86 * k / 8) for k in range(1, 8)], (0.205, 0.43), (0.205, 0.50), (0, 0.50)]], [f"{s} * {D(0.52)}", f"{y} + {D(0.115)}", 0], m, MID, turn=[90, 0, 0], around=24), cyl(D(0.2), D(1.0), [f"{s} * {D(0.52)}", f"{y} + {D(0.115 - 0.5)}", 0], m, FAR, turn=[90, 0, 0]),
                lathe(rows([*[(0.13 + 0.018 * s_(180 * k / 4), -0.05 + 0.1 * k / 4) for k in range(5)], (0.12, 0.05), (0.12, -0.05), (0.13, -0.05)]), [f"{s} * {D(0.52)}", f"{y} + {D(0.115)}", 0], m, NEAR, turn=[90, 0, 0], around=20)]
        for f in (1, -1):  # the spirals, wound the same way on both faces as one looks at them
            out += [skin([[f"{s} * ({x})", b, 0] for x, b, _ in spiral], [[D(0.017 * (1 - 0.45 * j / len(spiral))), D(0.02)] for j in range(len(spiral))], [f"{s} * {D(0.52)}", f"{y} + {D(0.115)}", f"{f} * {D(0.50)}"], m, NEAR, steps=1, around=6), ball(D(0.03), [f"{s} * {D(0.52)}", f"{y} + {D(0.115)}", f"{f} * {D(0.505)}"], m, NEAR)]
    for f in (1, -1):
        out += [prism(D(0.055), rows([(-0.52, 0.32), *[(-0.52 + 1.04 * k / 10, 0.20 - 0.045 * s_(180 * k / 10)) for k in range(11)], (0.52, 0.32)]), [0, y, f"{f} * {D(0.468)}"], m, MID)] + [skin([[D(-0.50 + 1.0 * k / 8), D(b0 - 0.045 * s_(180 * k / 8) * dip), 0] for k in range(9)], [[D(0.016), D(0.018)]] * 9, [0, y, f"{f} * {D(0.498)}"], m, NEAR, steps=1, around=6) for b0, dip in ((0.302, 0.0), (0.205, 1.0))]
    return out + [box(D(1.10), D(0.05), D(1.0), [0, f"{y} + {D(0.315)}", 0], m, ALL, round=0.004), part("tube", m, MID, [0, f"{y} + {D(0.405)}", 0], points=rows([(-0.05, -0.04), (0.0, -0.04), (0.012, -0.02), (0.035, 0.0), (0.05, 0.02), (0.05, 0.04), (-0.05, 0.04)]), path=[[D(a), 0, D(b)] for a, b in ((-0.56, 0.53), (0.56, 0.53), (0.56, -0.53), (-0.56, -0.53), (-0.56, 0.53))]), box(D(1.12), D(0.08), D(1.06), [0, f"{y} + {D(0.365)}", 0], m, ALL)]


def doric(y, m, r=0.42, greek=True):
    rings = [p for k in range(3) for p in ((r + 0.012 + 0.012 * k, 0.045 + 0.022 * k), (r + 0.024 + 0.012 * k, 0.05 + 0.022 * k), (r + 0.012 + 0.012 * k, 0.062 + 0.022 * k))]
    q = [(r, 0), (r, 0.04), *rings, (r + 0.045, 0.115), (0.53, 0.20), (0.60, 0.265), (0.61, 0.30), (0.59, 0.325)] if greek else [(r - 0.005, 0), *roll(r, 0.0, 0.05), (r, 0.055), (r, 0.18), *roll(r, 0.18, 0.035), (r + 0.01, 0.22), *swell(r + 0.015, 0.225, 0.585, 0.355), (0.585, 0.365)]
    top = 0.325 if greek else 0.365
    out = [turned(q, y, m, MID, around=32), box(D(1.26), D(0.52 - top), D(1.26), [0, f"{y} + {D(top)}", 0], m, ALL, round=0.005)]
    return out if greek else out + [box(D(1.32), D(0.04), D(1.32), [0, f"{y} + {D(0.48)}", 0], m, MID, round=0.004)]


H = lambda d, lo, hi: length("h", "Altura", "Height", d, lo, hi, "y")
W = lambda d, lo, hi: length("w", "Diâmetro", "Diameter", d, lo, hi, "r")
SEEN = dict(place="structure", loose=True, facts=[fact("ratio", "Altura em diâmetros", "Height in diameters", "h / dm")], anchors=[anchor("under", "hand", [0, 1.1, "dm * 0.75 + 0.1"], 180)])
classic = recipe("classical_column", "Classical column", M + "7 diameters tall for the Tuscan, 5.5 to 8 for the Doric, 9 for the Ionic, 10 for the Corinthian; base half a diameter, 20 or 24 flutes, the shaft a sixth thinner at the top", ["dm * 1.4", "h", "dm * 1.4"],
    [W(0.42, 0.14, 2.4), H(3.6, 1, 20), choice("order", "Ordem", "Order", "ionic", ("tuscan", "Toscana", "Tuscan"), ("doric", "Dórica", "Doric"), ("ionic", "Jônica", "Ionic"), ("corinthian", "Coríntia", "Corinthian")), switch("flutes", "Caneluras", "Flutes", True), BODY("marble_aged")],
    [on("order != 1", base_("body")), *[q for k, (foot, top, n_, dp, fl) in enumerate(((0.63, 0.52, 0, 0, 0), (0, 0.52, 20, 0.036, 0.04), (0.63, 0.48, 24, 0.03, 0.24), (0.63, 1.10, 24, 0.03, 0.24)))
        for q in ([*shaft("body", D(foot), f"h - {D(top)}", flutes=n_, deep=dp, fillet=fl, when=f"order == {k} && flutes"), *shaft("body", D(foot), f"h - {D(top)}", when=f"order == {k} && !flutes")] if n_ else shaft("body", D(foot), f"h - {D(top)}", when=f"order == {k}"))],
     on("order == 0", doric(f"h - {D(0.52)}", "body", greek=False)), on("order == 1", doric(f"h - {D(0.52)}", "body")), on("order == 2", ionic(f"h - {D(0.445)}", "body")), on("order == 3", corinth(f"h - {D(1.10)}", "body"))],
    dict(dm="clamp(w, h / 14, h / 4)"), over="dm * 0.06", **SEEN)

# ------------------------------------------------------------------ round arches: a short stout shaft, a capital cut from a cube, a base with spurs
LEAFY = lambda y, m: [turned([*roll(0.5, 0, 0.07), (0.485, 0.075), (0.50, 0.40), (0.60, 0.72), (0.66, 0.80)], y, m, MID, around=20), ach([(0.505, 0.07), (0.525, 0.26), (0.585, 0.42), (0.70, 0.47), (0.735, 0.38)], 0.235, y, m, 8, lv=MID), ach([(0.505, 0.12), (0.54, 0.44), (0.63, 0.68), (0.80, 0.74), (0.84, 0.64)], 0.25, y, m, 4, 45, lv=MID), ach([(0.51, 0.12), (0.54, 0.44), (0.60, 0.66), (0.70, 0.71), (0.735, 0.63)], 0.215, y, m, 4, 0, lv=MID)]
ABACUS = lambda y, m: [box(D(1.34), D(0.07), D(1.34), [0, f"{y} + {D(0.80)}", 0], m, MID, round=0.004), box(D(1.36), D(0.19), D(1.36), [0, f"{y} + {D(0.80)}", 0], m, FAR), part("tube", m, MID, [0, f"{y} + {D(0.935)}", 0], points=rows([(-0.1, -0.065), (0.0, -0.065), *[(0.09 * s_(90 * k / 5), -0.065 + 0.075 * (1 - c_(90 * k / 5))) for k in range(1, 6)], (0.105, 0.015), (0.105, 0.065), (-0.1, 0.065)]), path=[[D(a), 0, D(b)] for a, b in ((-0.66, 0.66), (0.66, 0.66), (0.66, -0.66), (-0.66, -0.66), (-0.66, 0.66))]), box(D(1.34), D(0.13), D(1.34), [0, f"{y} + {D(0.87)}", 0], m, MID)]


def cushion(y, m):
    """A cube whose four sides are half discs: below, it goes over into the round of the shaft."""
    net, n = [], 5
    for v in range(9):  # from the shaft (0) up to where the sides are plumb (1)
        t = v / 8
        out = s_(90 * t)
        for k in range(8 * 4 + 1):
            a = 45 + 360 * k / 32
            sq = 0.64 / max(abs(c_(a)), abs(s_(a)))  # the square
            r = min(0.5 + (0.9051 - 0.5) * out, sq)
            net.append([D(r * s_(a)), D(0.06 + 0.52 * (1 - c_(90 * t))), D(r * c_(a))])
    shield = [(0.58 * c_(a), 0.58 - 0.47 * s_(a)) for a in range(0, 181, 12)]
    return [turned(roll(0.5, 0, 0.075), y, m, MID, around=28), shell(33, net, 0.02, [0, y, 0], m, MID, flat=True, hide="back"), box(D(1.28), D(0.22), D(1.28), [0, f"{y} + {D(0.58)}", 0], m, ALL), cyl(D(0.5), D(0.58), [0, y, 0], m, FAR, D(0.72)),
            skin([[D(a), D(b), D(0.648)] for a, b in shield], [[D(0.016), D(0.014)]] * len(shield), [0, y, 0], m, NEAR, count=4, turn=[0, "i * 90", 0], steps=1, around=6), skin([[D(0.80 * a), D(0.58 - (0.58 - b) * 0.80), D(0.646)] for a, b in shield], [[D(0.010), D(0.010)]] * len(shield), [0, y, 0], m, NEAR, count=4, turn=[0, "i * 90", 0], steps=1, around=6),
            *[skin([[0, 0, 0], [D(0.16 * s_(a)), D(-0.16 * c_(a)), D(0.03)], [D(0.30 * s_(a)), D(-0.30 * c_(a)), D(0.012)]], [[D(0.03), D(0.02)], [D(0.05), D(0.03)], [D(0.012), D(0.012)]], [0, f"{y} + {D(0.60)}", D(0.64)], m, NEAR, count=4, turn=[0, "i * 90", 0], steps=2, around=8) for a in (-60, -30, 0, 30, 60)]]


def scalloped(y, m):
    """The same block cut into cones, three to a side, each with its half disc above."""
    cone = lambda x: skin([[D(x * 0.72), D(0.06), D(0.44)], [D(x * 0.86), D(0.26), D(0.50)], [D(x), D(0.56), D(0.49)]], [[D(0.05), D(0.05)], [D(0.12), D(0.11)], [D(0.205), D(0.16)]], [0, y, 0], m, MID, count=4, turn=[0, "i * 90", 0], steps=3, around=14)
    return [turned(roll(0.5, 0, 0.075), y, m, MID, around=28), turned([(0.49, 0.06), (0.50, 0.3), (0.60, 0.56)], y, m, MID, around=20), *[cone(x) for x in (-0.43, 0, 0.43)], box(D(1.28), D(0.24), D(1.28), [0, f"{y} + {D(0.56)}", 0], m, ALL, round=0.006), *[skin([[D(x + 0.2 * c_(a)), D(0.56 - 0.13 * s_(a)), D(0.645)] for a in range(0, 181, 18)], [[D(0.014), D(0.012)]] * 11, [0, y, 0], m, NEAR, count=4, turn=[0, "i * 90", 0], steps=1, around=6) for x in (-0.43, 0, 0.43)]]


def interlace(y, m):
    """Three cords that pass over and under one another round the block, two rolls above and below them."""
    out = [turned([*roll(0.5, 0, 0.075), (0.49, 0.08), (0.51, 0.3), (0.56, 0.55), (0.63, 0.8)], y, m, MID, around=28), turned(roll(0.505, 0.115, 0.05), y, m, NEAR, around=28), turned(roll(0.60, 0.72, 0.055), y, m, NEAR, around=28)]
    turns, n = 7, 126
    for k in range(3):
        path = []
        for j in range(n + 1):
            a = 360 * j / n
            q = a * turns + 120 * k
            v = 0.445 + 0.205 * s_(q)
            R = 0.515 + 0.085 * ((v - 0.15) / 0.6) ** 1.6 + 0.02 * c_(2 * q)
            path.append([D(R * s_(a)), D(v), D(R * c_(a))])
        out.append(part("tube", m, NEAR, [0, y, 0], points=rows([(-0.024, -0.042), (0.012, -0.042), (0.026, -0.022), (0.026, 0.022), (0.012, 0.042), (-0.024, 0.042)]), path=path))
    return out


SPIRAL = lambda y0, y1: [skin([[0, f"{y0} + ({y1} - ({y0})) * {num(j / 7)}", 0] for j in range(8)], [[D(0.515), D(0.515), D(0.515), 0.16 if 0 < j < 7 else 0.05] for j in range(8)], [0, 0, 0], "body", MID, folds=8, twist="tw_", steps=8, around=32)]
romanesque = recipe("column_romanesque", "Romanesque column", M + "shafts of 5 to 9 diameters, capital about one diameter high under a slab of 15 to 20 cm, base of two rings with a leaf at each corner", ["dm * 1.6", "h", "dm * 1.6"],
    [W(0.36, 0.14, 2), H(2.4, 1, 10), choice("cap", "Capitel", "Capital", "leaves", ("cushion", "Cúbico", "Cushion"), ("scallop", "Em leques", "Scalloped"), ("leaves", "Folhas", "Leaves"), ("interlace", "Laçaria", "Interlace")), choice("shaft", "Fuste", "Shaft", "plain", ("plain", "Liso", "Plain"), ("spiral", "Espiral", "Spiral"), ("zigzag", "Ziguezague", "Zigzag")), BODY("limestone"), stuff("cap_", "Capitel e base", "Capital and base", "limestone", "stone wall rock wood")],
    [base_("cap_", spurs=True), shaft("body", D(0.63), "yc", r1=0.5, when="shaft != 1"), on("shaft == 1", [SPIRAL(D(0.63), "yc"), cyl(D(0.5), f"yc - {D(0.63)}", [0, D(0.63), 0], "body", FAR)]),
     # zigzags: bands of chevrons cut round the shaft, one over the other
     on("shaft == 2", [part("tube", "body", NEAR, [0, f"{D(0.63)} + zs * (i + 0.5)", 0], points=rows([(-0.02, -0.035), (0.018, -0.018), (0.024, 0.0), (0.018, 0.018), (-0.02, 0.035)]), path=[[D(0.5 * s_(360 * j / 24)), f"zs * {num(0.30 if j % 2 else -0.30)}", D(0.5 * c_(360 * j / 24))] for j in range(25)], count="zn")]),
     on("cap == 0", cushion("yc", "cap_")), on("cap == 1", scalloped("yc", "cap_")), on("cap == 2", LEAFY("yc", "cap_")), on("cap == 3", interlace("yc", "cap_")), ABACUS("yc", "cap_")],
    dict(dm="clamp(w, h / 13, h / 4)", yc="h - dm", zn="max(1, min(36, round((yc - dm * 0.63) / (dm * 0.24))))", zs="(yc - dm * 0.63) / zn", tw_="360 * (yc - dm * 0.63) / (dm * 3.4)"), over="dm * 0.2", **SEEN)

# ------------------------------------------------------------------ twisted
PEDESTAL = [box(D(1.36), "pd", D(1.36), [0, 0, 0], "body", ALL, when="pd > 0.01", round=0.006), box(D(1.5), D(0.14), D(1.5), [0, 0, 0], "body", MID, when="pd > 0.01", round=0.008), box(D(1.5), D(0.12), D(1.5), [0, f"pd - {D(0.12)}", 0], "body", MID, when="pd > 0.01", round=0.01), *[box(D(0.92), f"pd - {D(0.56)}", D(0.03), [f"{D(0.68)} * sin(i * 90)", D(0.28), f"{D(0.68)} * cos(i * 90)"], "body", NEAR, count=4, turn=[0, "i * 90", 0], when="pd > 0.01", round=0.006)]]
TW = 24  # rings of the wavy body
SPAN = f"(yc - y0)"
twisted = recipe("column_twisted", "Twisted column", M + "shafts of 6 to 10 diameters that wind three to six times about themselves, a third of the lower part often grooved; bases and capitals as on a straight one", ["dm * 1.55", "h", "dm * 1.55"],
    [W(0.4, 0.12, 2), H(3.6, 1, 14), choice("form", "Forma", "Form", "wave", ("wave", "Salomônica", "Winding"), ("strands", "Cordões torcidos", "Twisted strands"), ("ribbed", "Caneluras em espiral", "Spiral flutes")), length("turn_", "Altura de uma volta", "Height of one turn", 0.75, 0.3, 3, step=0.05), switch("vine", "Videira na garganta", "Vine in the hollow", True, when="form == 0"), choice("pedestal", "Pedestal", "Pedestal", "none", ("none", "Nenhum", "None"), ("block", "Bloco com painéis", "Block with panels")), BODY("marble_warm"), stuff("gilt", "Capitel, base e videira", "Capital, base and vine", "marble_warm", "stone metal wood wall")],
    [PEDESTAL, base_("gilt", "pd"), corinth("yc", "gilt"),
     on("form == 0", [skin([[f"am * {num(min(1, 4 * j / TW, 4 * (TW - j) / TW))} * sin(tu * 360 * {num(j / TW)})", f"y0 + {SPAN} * {num(j / TW)}", f"am * {num(min(1, 4 * j / TW, 4 * (TW - j) / TW))} * cos(tu * 360 * {num(j / TW)})"] for j in range(TW + 1)], [[D(0.42 - 0.04 * j / TW)] * 2 for j in range(TW + 1)], [0, 0, 0], "body", MID, steps=4, around=20)]),
     on("form == 1", [skin([[0, f"y0 + {SPAN} * {num(j / 8)}", 0] for j in range(9)], [[D(0.47), D(0.47), D(0.47), 0.42] for j in range(9)], [0, 0, 0], "body", MID, folds=3, twist="min(tu * 360, 2600)", steps=8, around=24)]),
     on("form == 2", [skin([[0, f"y0 + {SPAN} * {num(j / 8)}", 0] for j in range(9)], [[D(0.49 - 0.05 * j / 8)] * 3 + [0.2 if 0 < j < 8 else 0.04] for j in range(9)], [0, 0, 0], "body", MID, folds=8, twist="min(tu * 360, 1500)", steps=8, around=32)]),
     cyl(D(0.44), SPAN, [0, "y0", 0], "body", FAR, D(0.40)),
     # a vine that climbs in the hollow, its leaves and grapes
     on("vine && form == 0", [skin([[f"vr * sin(tu * 360 * {num(j / 48)} + va)", f"y0 + {SPAN} * {num(j / 48)}", f"vr * cos(tu * 360 * {num(j / 48)} + va)"] for j in range(49)], [[D(0.02), D(0.02)]] * 49, [0, 0, 0], "gilt", NEAR, steps=1, around=6),
        skin([[0, 0, 0], [0, D(0.06), D(0.03)], [0, D(0.14), D(0.035)], [0, D(0.21), D(0.0)]], [[D(0.02), D(0.012)], [D(0.085), D(0.014), D(0.01), 0.3], [D(0.07), D(0.014), D(0.01), 0.3], [D(0.01), D(0.01)]], ["(vr + dm * 0.02) * sin(lt)", f"y0 + {SPAN} * (i + 0.5) / n", "(vr + dm * 0.02) * cos(lt)"], "gilt", NEAR, count="nl", let=dict(lt="tu * 360 * (i + 0.5) / n + va"), turn=[0, "lt", "i % 2 == 0 ? 70 : -110"], steps=2, around=8),
        skin([[0, D(b), 0] for b in (-0.028, -0.016, 0.012, 0.028)], [[D(b)] * 2 for b in (0.008, 0.026, 0.028, 0.008)], ["(vr + dm * (0.03 + 0.012 * (q % 2))) * sin(lt + (q < 3 ? q - 1 : q < 5 ? q - 3.5 : 0) * 4)", f"y0 + {SPAN} * (g + 1) / (nl / 2 + 1) - dm * (q < 3 ? 0 : q < 5 ? 0.045 : 0.09)", "(vr + dm * (0.03 + 0.012 * (q % 2))) * cos(lt + (q < 3 ? q - 1 : q < 5 ? q - 3.5 : 0) * 4)"], "gilt", NEAR, steps=1, around=8, count="6 * floor(nl / 2)", let=dict(g="floor(i / 6)", q="i % 6", lt="tu * 360 * (g + 1) / (nl / 2 + 1) + va + 14"))])],
    dict(dm="clamp(w, h / 16, h / 4.4)", pd="pedestal == 1 ? min(h * 0.22, dm * 1.7) : 0", y0="pd + dm * 0.6", yc="h - dm * 1.1", tu="max(1, min(8, round((yc - y0) / turn_)))", am="dm * 0.11", vr="dm * 0.36", va="180", nl="max(4, min(60, 2 * round(tu * 4)))"), over="dm * 0.12", **SEEN)

# ------------------------------------------------------------------ India: turned on a great lathe, or cut in blocks
def lathe_line(*steps):
    """Mouldings one over the other: ("bead", radius, height), ("disc", radius, height), ("bell", r0, r1, height), ("neck", radius, height). Gives points and the height reached."""
    out, y = [], 0
    for kind, *v in steps:
        if kind == "bead":
            out += roll(v[0] - v[1] / 2, y, v[1]); y += v[1]
        elif kind == "disc":  # a thin sharp wheel
            out += [(v[0] - v[1] * 0.9, y), (v[0], y + v[1] * 0.4), (v[0], y + v[1] * 0.6), (v[0] - v[1] * 0.9, y + v[1])]; y += v[1]
        elif kind == "bell":  # hollow going up from r0 to r1
            out += hollow(v[0], y, v[1], y + v[2], (v[3] if len(v) > 3 else 0.05), 8); y += v[2]
        elif kind == "pot":  # full in the middle
            out += [(v[0] + (v[1] - v[0]) * s_(180 * k / 10) ** 0.8, y + v[2] * (1 - c_(180 * k / 10)) / 2) for k in range(11)]; y += v[2]
        else:
            out += [(v[0], y), (v[0], y + v[1])]; y += v[1]
    return out, y


LOW, LOW_Y = lathe_line(("bead", 0.60, 0.07), ("disc", 0.55, 0.035), ("bell", 0.50, 0.44, 0.34, 0.03), ("disc", 0.50, 0.03), ("bead", 0.50, 0.05), ("disc", 0.56, 0.035), ("bead", 0.50, 0.05), ("disc", 0.50, 0.03))
TOP_, TOP_Y = lathe_line(("disc", 0.50, 0.03), ("bead", 0.51, 0.06), ("disc", 0.57, 0.035), ("bell", 0.42, 0.36, 0.10, 0.02), ("disc", 0.47, 0.03), ("pot", 0.38, 0.62, 0.40), ("disc", 0.46, 0.03), ("bell", 0.40, 0.44, 0.08, 0.02), ("disc", 0.60, 0.04), ("bell", 0.52, 0.80, 0.16, 0.05), ("disc", 0.86, 0.05))
star = lambda r, n, deep: [[D(q * c_(a)), D(q * s_(a))] for j in range(n) for a, q in ((360 * j / n, r), (360 * (j + 0.5) / n, r * (1 - deep)))]
SCROLL = [(0, 0), (0.44, 0), (0.44, 0.10), (0.64, 0.12), (0.80, 0.18), (0.90, 0.28), (0.98, 0.30), (0.98, 0.50), (0, 0.50)]
ARM = lambda y, m: [prism(D(0.42), rows(SCROLL), [0, y, 0], m, MID, count=4, turn=[0, "i * 90", 0], round=0.006), box(D(1.96), D(0.5), D(0.42), [0, y, 0], m, FAR), box(D(0.42), D(0.5), D(1.96), [0, y, 0], m, FAR), *[skin([[x, b, 0] for x, b, _ in coil(D(0.095), 1.9, -60, way=1, end=0.2, seg=10)], [[D(0.014), D(0.014)]] * 20, [f"{D(0.80)} * cos(i * 90) + {D(0.215 * f)} * sin(i * 90)", f"{y} + {D(0.35)}", f"-{D(0.80)} * sin(i * 90) + {D(0.215 * f)} * cos(i * 90)"], m, NEAR, count=4, turn=[0, "i * 90", 0], steps=1, around=6) for f in (1, -1)]]


def lotus(m, y, r, half):
    """An open flower on each side of a block."""
    one = [f"{D(half)} * sin(i * 90)", y, f"{D(half)} * cos(i * 90)"]
    petal = lambda a: skin([[D(q * r * s_(a)), D(q * r * c_(a)), D(z * r)] for q, z in ((0.24, 0), (0.62, 0.10), (0.96, 0.02))], [[D(0.09 * r), D(0.05 * r)], [D(0.20 * r), D(0.08 * r)], [D(0.02 * r), D(0.03 * r)]], one, m, NEAR, steps=2, around=8, count=4, turn=[0, "i * 90", 0])
    return [*[petal(36 * k) for k in range(10)], ball(D(0.17 * r), one, m, NEAR, count=4),
            skin([[D(r * 1.12 * c_(a)), D(r * 1.12 * s_(a)), 0] for a in range(0, 361, 20)], [[D(0.05 * r), D(0.05 * r)]] * 19, one, m, NEAR, steps=1, around=6, count=4, turn=[0, "i * 90", 0])]


CUT = [("sq", 0.26), ("oct", 0.20), ("sq", 0.22), ("x16", 0.14), ("sq", 0.18)]  # blocks up the shaft, as shares of it
def blocks():
    out, t = [], 0
    for kind, share in CUT:
        y, hh = f"y0 + sh * {num(t)}", f"sh * {num(share)}"
        if kind == "sq":
            out += [box(D(0.96), f"{hh} - {D(0.05)}", D(0.96), [0, f"{y} + {D(0.025)}", 0], "body", ALL, round=0.006), *lotus("body", f"{y} + ({hh}) / 2", 0.27, 0.48), *[box(D(1.02), D(0.045), D(1.02), [0, f"{y} + {a}", 0], "body", MID, round=0.004) for a in ("0", f"{hh} - {D(0.045)}")]]
        else:
            n = 8 if kind == "oct" else 16
            R = 0.5 / c_(180 / n)
            out += [prism(hh, [[D(R * c_(360 * (k + 0.5) / n)), D(R * s_(360 * (k + 0.5) / n))] for k in range(n)], [0, f"{y} + ({hh}) / 2", 0], "body", ALL, turn=[-90, 0, 0]), turned([*roll(R - 0.012, -0.035, 0.07)], f"{y} + ({hh}) / 2", "body", NEAR), turned([*roll(R - 0.012, -0.025, 0.05)], f"{y} + ({hh}) * 0.24", "body", NEAR), turned([*roll(R - 0.012, -0.025, 0.05)], f"{y} + ({hh}) * 0.76", "body", NEAR)]
        t += share
    return out


indian = recipe("column_indian", "Indian column", M + "turned pillars of 45 to 70 cm at Belur and Halebidu, with sharp rings, a bell and a cushion under a square slab; blocks of 4, 8 and 16 sides one over the other at Hampi; four arms that carry the beams", ["dm * 2.06", "h", "dm * 2.06"],
    [W(0.55, 0.2, 2), H(3.2, 1.4, 12), choice("form", "Forma", "Form", "turned", ("turned", "Torneada", "Turned"), ("blocks", "Em blocos", "In blocks"), ("star", "Em estrela", "Star-shaped")), switch("beads", "Cordões de contas", "Strings of beads", True, when="form == 0"), switch("arms", "Braços sob as vigas", "Arms under the beams", True), BODY("limestone_grey")],
    [# foot
     box(D(1.36), D(0.10), D(1.36), [0, 0, 0], "body", ALL, round=0.006), box(D(1.24), D(0.40), D(1.24), [0, D(0.10), 0], "body", ALL, round=0.006), box(D(1.30), D(0.05), D(1.30), [0, D(0.45), 0], "body", MID, round=0.005), *lotus("body", D(0.28), 0.14, 0.62),
     on("form == 0", [turned(LOW, D(0.5), "body", NEAR, around=32), turned([(0.60, 0), (0.60, 0.07), (0.50, 0.12), (0.44, 0.42), (0.55, 0.52), (0.50, 0.64)], D(0.5), "body", [1, 1], around=20),
        # the turned shaft: a repeat of bell, wheels and hollow
        lathe([["0", 0], [D(0.45), 0], [D(0.40), "us * 0.45"], [D(0.45), f"us - {D(0.24)}"], [D(0.50), f"us - {D(0.21)}"], [D(0.42), f"us - {D(0.18)}"], [D(0.42), f"us - {D(0.16)}"], [D(0.545), f"us - {D(0.13)}"], [D(0.545), f"us - {D(0.115)}"], [D(0.42), f"us - {D(0.085)}"], [D(0.42), f"us - {D(0.065)}"], [D(0.50), f"us - {D(0.035)}"], [D(0.45), "us"], ["0", "us"]], [0, "y0 + us * i", 0], "body", MID, count="nu", around=32), cyl(D(0.45), "sh", [0, "y0", 0], "body", FAR),
        # the wheel with teeth, cords of beads
        box(D(0.05), D(0.035), D(0.05), [f"{D(0.555)} * sin((i % 32) * 11.25)", f"y0 + us * (floor(i / 32) + 1) - {D(0.14)}", f"{D(0.555)} * cos((i % 32) * 11.25)"], "body", NEAR, count="32 * nu", turn=[0, "(i % 32) * 11.25", 0]),
        skin([[f"{D(0.415)} * sin({num(q * 22.5)})", f"us * 0.40 - {D(0.085)} * {num(1 - (2 * q - 1) ** 2)}", f"{D(0.415)} * cos({num(q * 22.5)})"] for q in (0, 0.2, 0.4, 0.6, 0.8, 1)], [[D(0.010), D(0.012)], *[[D(0.017), D(0.018)]] * 4, [D(0.010), D(0.012)]], [0, "y0 + us * floor(i / 16)", 0], "body", NEAR, count="16 * nu", turn=[0, "(i % 16) * 22.5", 0], steps=1, around=6, when="beads"), skin([[0, D(0.03), 0], [0, 0, D(0.012)], [0, D(-0.05), D(0.004)], [0, D(-0.075), 0]], [[D(0.008), D(0.01)], [D(0.02), D(0.018)], [D(0.024), D(0.02)], [D(0.005), D(0.005)]], [f"{D(0.41)} * sin((i % 16) * 22.5)", "y0 + us * (floor(i / 16) + 0.40)", f"{D(0.41)} * cos((i % 16) * 22.5)"], "body", NEAR, count="16 * nu", turn=[0, "(i % 16) * 22.5", 0], steps=1, around=8, when="beads")]),
     on("form == 1", blocks()),
     on("form == 2", [turned(LOW, D(0.5), "body", NEAR, around=32), turned([(0.60, 0), (0.50, 0.12), (0.44, 0.42), (0.50, 0.64)], D(0.5), "body", [1, 1], around=20), prism("sh", star(0.52, 16, 0.12), [0, "y0 + sh / 2", 0], "body", MID, turn=[-90, 0, 0]), cyl(D(0.49), "sh", [0, "y0", 0], "body", FAR), *[turned([*roll(0.475, -0.05, 0.05), *roll(0.50, 0.0, 0.07), *roll(0.475, 0.07, 0.05)], f"y0 + sh * {t}", "body", MID, around=32) for t in (0.28, 0.72)], prism(D(0.10), star(0.60, 32, 0.07), [0, "y0 + sh * 0.5", 0], "body", MID, turn=[-90, 0, 0])]),
     # head: rings, cushion, slab, arms
     turned(TOP_, "yt", "body", NEAR, around=36), turned([(0.55, 0), (0.45, 0.16), (0.40, 0.26), (0.62, 0.46), (0.42, 0.68), (0.56, 0.78), (0.86, 0.98)], "yt", "body", [1, 2], around=16), box(D(1.5), D(0.10), D(1.5), [0, f"yt + {D(TOP_Y)}", 0], "body", ALL, round=0.006), on("arms", ARM(f"h - {D(0.5)}", "body")), box(D(1.0), D(0.02), D(1.0), [0, f"yt + {D(TOP_Y + 0.10)}", 0], "body", MID, when="!arms")],
    dict(dm="clamp(w, h / 12, h / 4.2)", yt=f"h - (arms ? {D(0.5)} : {D(0.02)}) - {D(TOP_Y + 0.10)}", y0=f"form == 1 ? {D(0.5)} : {D(0.5 + LOW_Y)}", sh="yt - y0", nu="max(1, min(12, round(sh / (dm * 0.95))))", us="sh / nu"), over="dm * 0.12", **SEEN)

# ------------------------------------------------------------------ Egypt: bundles of stems turned to stone, written over from foot to neck
oval_ = lambda rx, ry, cx=0, cy=0, n=12: [(cx + rx * c_(360 * k / n), cy + ry * s_(360 * k / n)) for k in range(n)]
ZIG = lambda y, t=0.07: [(-0.42 + 0.84 * k / 8, y + (0.07 if k % 2 else -0.07)) for k in range(9)] + [(0.42 - 0.84 * k / 8, y + t + (0.07 if k % 2 else -0.07)) for k in range(9)]
bar_ = lambda x0, x1, y0, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
SIGNS = [  # outlines in a field of 1 by 1, each with its holes
    [(oval_(0.20, 0.27, 0, 0.27), [oval_(0.10, 0.16, 0, 0.27)[::-1]]), (bar_(-0.33, 0.33, -0.07, 0.05), None), (bar_(-0.06, 0.06, -0.5, -0.06), None)],  # life
    [(oval_(0.30, 0.30, 0, 0.12), [oval_(0.20, 0.20, 0, 0.12)[::-1]]), (oval_(0.08, 0.08, 0, 0.12, 8), None), (bar_(-0.34, 0.34, -0.40, -0.30), None)],  # the sun
    [(ZIG(0.20), None), (ZIG(-0.05), None), (ZIG(-0.30), None)],  # water
    [([(-0.05, -0.5), (0.05, -0.5), (0.06, -0.22), (0.20, 0.05), (0.16, 0.36), (-0.02, 0.5), (-0.14, 0.2), (-0.10, -0.15)], None)],  # a reed
    [([(-0.45, 0.02), (-0.2, -0.14), (0.1, -0.16), (0.42, 0.02), (0.1, 0.17), (-0.2, 0.16)], [[(-0.30, 0.02), (-0.18, 0.09), (0.05, 0.10), (0.26, 0.02), (0.05, -0.08), (-0.18, -0.07)]]), (oval_(0.09, 0.09, -0.03, 0.01, 8), None), ([(-0.45, 0.22), (-0.15, 0.32), (0.2, 0.31), (0.46, 0.2), (0.2, 0.39), (-0.15, 0.40)], None), ([(0.02, -0.15), (0.10, -0.15), (0.06, -0.42), (0.0, -0.42)], None)],  # the eye
    [(bar_(-0.09, 0.09, -0.5, 0.1), None), (bar_(-0.26, 0.26, 0.02, 0.10), None), (bar_(-0.26, 0.26, 0.15, 0.23), None), (bar_(-0.26, 0.26, 0.28, 0.36), None), (bar_(-0.09, 0.09, 0.09, 0.48), None), (bar_(-0.24, 0.24, -0.5, -0.41), None)],  # the pillar
    [([(-0.40, 0.10), *[(-0.40 * c_(a), 0.10 - 0.34 * s_(a)) for a in range(20, 170, 20)], (0.40, 0.10)], None), (bar_(-0.42, 0.42, 0.14, 0.21), None)],  # a basket
    [([(-0.44, 0.05), (-0.30, 0.20), (-0.20, 0.36), (-0.10, 0.44), (0.0, 0.40), (0.02, 0.30), (0.14, 0.18), (0.44, -0.08), (0.18, -0.12), (0.06, -0.14), (0.06, -0.38), (0.16, -0.44), (-0.10, -0.44), (-0.02, -0.38), (-0.02, -0.14), (-0.18, -0.08), (-0.26, 0.10)][::-1], None), ],  # a bird
]
COLS = 14
GRID = lambda k: dict(g=f"i * 8 + {k}", row=f"floor(g / {COLS})", col=f"(g + row * 3) % {COLS}", ang=f"(col + 0.5) * {num(360 / COLS)}", yy="y0_ + step_ * floor(row / 3) + dm * 0.17 + sg_ * (2 - row % 3 + 0.5)", rr_="rs_ - thin * (yy - dm * 0.7)")


def ccw(q):
    a = sum(q[k][0] * q[(k + 1) % len(q)][1] - q[(k + 1) % len(q)][0] * q[k][1] for k in range(len(q)))
    return q if a > 0 else q[::-1]


writing = [prism(D(0.03), [[f"sg_ * {num(0.86 * x)}", f"sg_ * {num(0.86 * y)}"] for x, y in ccw(q)], ["(rr_ - dm * 0.001) * sin(ang)", "yy", "(rr_ - dm * 0.001) * cos(ang)"], "paint", NEAR, count=f"floor(({COLS} * 3 * regs - {k} - 1) / 8) + 1", let=GRID(k), turn=[0, "ang", 0], when="carved", hide="back", **({"holes": [[[f"sg_ * {num(0.86 * x)}", f"sg_ * {num(0.86 * y)}"] for x, y in h] for h in holes]} if holes else {})) for k, sign in enumerate(SIGNS) for q, holes in sign]
ring = lambda y, h_: lathe([["rq - dm * 0.03", 0], ["rq + dm * 0.012", 0], ["rq + dm * 0.012", h_], ["rq - dm * 0.03", h_], ["rq - dm * 0.03", 0]], [0, y, 0], "body", NEAR, count="regs", let=dict(rq=f"rs_ - thin * ({y} - dm * 0.7)"), around=32, when="carved")
BELL = [(0.40, 0.0), (0.385, 0.10), (0.40, 0.28), (0.45, 0.48), (0.55, 0.66), (0.70, 0.80), (0.83, 0.88), (0.86, 0.93), (0.83, 0.97), (0.30, 0.985)]
on_bell = lambda t: next(((a[0] + (b[0] - a[0]) * (t - a[1]) / (b[1] - a[1])) for a, b in zip(BELL, BELL[1:]) if a[1] <= t <= b[1]), 0.83)
stalk = lambda t0, t1, r, n, out=0.0: skin([[0, D(t0 + (t1 - t0) * k / n), D(on_bell(t0 + (t1 - t0) * k / n) + out)] for k in range(n + 1)], [[D(r), D(r)] for _ in range(n + 1)], [0, "yl", 0], "paint2", NEAR, count=48, turn=[0, "i * 7.5", 0], steps=1, around=6, when="form == 0")
sepal = lambda count_, phase, high, wide, m, lv=MID: skin([[0, D(high * t), D(on_bell(high * t) + 0.004)] for t in (0.0, 0.35, 0.7, 1.0)], [[D(wide * w), D(0.022), D(0.03)] for w in (0.9, 1.0, 0.62, 0.05)], [0, "yl", 0], m, lv, count=count_, turn=[0, f"i * {num(360 / count_)} + {phase}", 0], steps=2, around=10, when="form == 0")
egyptian = recipe("column_egyptian", "Egyptian column", M + "halls with shafts of 0.80 to 3.50 m across and 5 to 21 m high, 4.5 to 7 diameters; the shaft is drawn in at its foot, swells and thins out upwards; five ties hold the stems under the flower, the shaft is written over in columns", ["dm * 1.73", "h", "dm * 1.73"],
    [W(0.95, 0.3, 3.5), H(5.6, 1.8, 21), choice("form", "Capitel", "Capital", "papyrus", ("papyrus", "Papiro aberto", "Open papyrus"), ("bud", "Botão de papiro", "Papyrus bud"), ("palm", "Palmeira", "Palm")), switch("carved", "Escrita gravada", "Carved writing", True), BODY("sandstone"), stuff("paint", "Sinais e folhas", "Signs and leaves", "sandstone_light", "stone wall rock paint"), stuff("paint2", "Hastes finas", "Slender stems", "sandstone_light", "stone wall rock paint", "form == 0")],
    [turned([(0.82, 0), (0.865, 0.03), (0.865, 0.17), (0.84, 0.20)], "0", "body", ALL, around=36),
     lathe([["0", D(0.19)], [D(0.40), D(0.19)], [D(0.455), D(0.30)], [D(0.49), D(0.48)], [D(0.50), D(0.70)], [f"rs_ - thin * (yl - dm * 0.7) / 2", f"(yl + {D(0.70)}) / 2"], ["rs_ - thin * (yl - dm * 0.7)", "yl - dm * 0.38"], ["rs_ - thin * (yl - dm * 0.7)", "yl + dm * 0.02"], ["0", "yl + dm * 0.02"]], [0, 0, 0], "body", MID, around=36), cyl(D(0.48), "yl", [0, 0, 0], "body", FAR, D(0.42)),
     # sheaths round the foot, two rows of them
     *[skin([[0, D(0.19), D(r_ - 0.09)], [0, D(0.30), D(r_ - 0.035)], [0, D(0.45), D(r_)], [0, D(top), D(r_ + 0.002)]], [[D(0.10), D(0.012), D(0.03)], [D(0.115), D(0.016), D(0.03)], [D(0.085), D(0.016), D(0.03)], [D(0.006), D(0.01), D(0.02)]], [0, 0, 0], "paint", NEAR, count=12, turn=[0, f"i * 30 + {ph}", 0], steps=2, around=10) for ph, top, r_ in ((0, 0.80, 0.492), (15, 0.64, 0.496))],
     # lines above and below each field of writing, uprights between its columns
     ring("y0_ + step_ * i + dm * 0.07", D(0.022)), ring("y0_ + step_ * i + dm * 0.115", D(0.022)), ring("y0_ + step_ * (i + 1) - dm * 0.02", D(0.022)), box(D(0.012), "step_ - dm * 0.16", D(0.05), ["(rs_ - thin * (y0_ + step_ * (floor(i / COLS) + 0.5) - dm * 0.7) - dm * 0.017) * sin(i * 360 / COLS)".replace("COLS", str(COLS)), f"y0_ + step_ * floor(i / {COLS}) + dm * 0.135", "(rs_ - thin * (y0_ + step_ * (floor(i / COLS) + 0.5) - dm * 0.7) - dm * 0.017) * cos(i * 360 / COLS)".replace("COLS", str(COLS))], "body", NEAR, count=f"{COLS} * regs", turn=[0, f"i * 360 / {COLS}", 0], when="carved", hide="back top bottom"), writing,
     # five ties
     *[turned(roll(0.425, 0, 0.066), f"yl - {D(0.36 - 0.07 * k)}", "body", MID, around=32) for k in range(5)],
     # an open flower of papyrus: bell, sheaths, slender stems, small open flowers at the rim
     on("form == 0", [turned(BELL, "yl", "body", ALL, around=40)]), sepal(8, 0, 0.62, 0.155, "paint"), sepal(8, 22.5, 0.44, 0.10, "paint"), stalk(0.30, 0.86, 0.011, 6),
     # a closed bud: eight stems bound together
     on("form == 1", [skin([[0, D(y), 0] for y in (0.0, 0.12, 0.40, 0.75, 0.98)], [[D(r)] * 3 + [f] for r, f in ((0.44, 0.12), (0.54, 0.16), (0.565, 0.14), (0.48, 0.10), (0.40, 0.06))], [0, "yl", 0], "body", ALL, folds=8, steps=4, around=32), *[skin([[0, D(0.02), D(0.475)], [0, D(0.18), D(0.575)], [0, D(top), D(0.565)]], [[D(0.10), D(0.012), D(0.04)], [D(0.085), D(0.014), D(0.04)], [D(0.006), D(0.01), D(0.02)]], [0, "yl", 0], "paint", NEAR, count=8, turn=[0, f"i * 45 + {ph}", 0], steps=2, around=8) for ph, top in ((0, 0.52), (22.5, 0.36))]]),
     # palm: nine fronds that rise and bend over
     on("form == 2", [turned([(0.42, 0), (0.42, 0.6), (0.52, 0.86), (0.62, 0.985)], "yl", "body", ALL, around=28), skin([[0, D(y), D(z)] for y, z in ((0.0, 0.40), (0.35, 0.435), (0.65, 0.51), (0.85, 0.64), (0.93, 0.76), (0.88, 0.835), (0.80, 0.845))], [[D(a), D(0.045 - 0.004 * k), D(0.03), 0.35 if k < 5 else 0.1] for k, a in enumerate((0.135, 0.15, 0.175, 0.205, 0.19, 0.12, 0.02))], [0, "yl", 0], "paint", MID, count=9, turn=[0, "i * 40", 0], steps=2, around=16, folds=8), skin([[0, D(y), D(z)] for y, z in ((0.02, 0.44), (0.35, 0.475), (0.65, 0.55), (0.85, 0.68), (0.95, 0.77))], [[D(0.016), D(0.012)]] * 4 + [[D(0.006), D(0.008)]], [0, "yl", 0], "paint", NEAR, count=9, turn=[0, "i * 40", 0], steps=2, around=6)]),
     box(D(0.92), D(0.36), D(0.92), [0, f"h - {D(0.36)}", 0], "body", ALL, round=0.01)],
    dict(dm="clamp(w, h / 7.5, h / 4.2)", yl=f"h - {D(0.36 + 0.98)}", rs_=D(0.5), thin="dm * 0.075 / (yl - dm * 0.7)", y0_="dm * 0.86", yh_="yl - dm * 0.44", regs="max(1, min(8, round((yh_ - y0_) / (dm * 0.80))))", step_="(yh_ - y0_) / regs", sg_="(step_ - dm * 0.21) / 3"), over="dm * 0.1", **SEEN)

# ------------------------------------------------------------------ a trunk that parts into branches
AN = "360 / arms * i + 360 / arms / 2"
TW_ = dict(k="floor(i / tw)", t="i % tw", a0="360 / arms * k + 360 / arms / 2", a1="a0 + (t - (tw - 1) / 2) * min(70, 300 / arms) / max(1, tw - 1)", x0="r1 * sin(a0)", z0="r1 * cos(a0)", x1="ro * sin(a1)", z1="ro * cos(a1)")
lerp = lambda a, b, q: f"{a} + ({b} - ({a})) * {num(q)}"
branching = recipe("column_branching", "Branching column", M + "trunks of 0.35 to 2.10 m across that part at 45 to 65% of the height into 3 to 6 branches, and these into two or three more, each at 15 to 40 degrees from the vertical; halls of 5 to 20 m", ["w", "h", "w"],
    [length("w", "Abertura no topo", "Spread at the top", 4.2, 1.6, 16, "r"), H(6.5, 2.6, 20), choice("form", "Construção", "Making", "stone", ("stone", "Pedra, com nós", "Stone, with knots"), ("steel", "Tubos de aço", "Steel tubes"), ("timber", "Madeira curva", "Curved timber")), length("size", "Espessura do tronco", "Thickness of the trunk", 0.62, 0.2, 2.2), ratio("fork", "Altura da forquilha", "Height of the fork", 0.5, 0.3, 0.7), count("arms", "Ramos", "Branches", 4, 3, 6), count("tw", "Galhos em cada ramo", "Twigs on each branch", 2, 2, 3, "form < 2"), stuff("body", "Material", "Material", "limestone", "stone metal wood wall paint concrete"), stuff("joint", "Nós e pontas", "Knots and tips", "limestone", "stone metal wood wall paint concrete"), switch("lamps", "Lâmpadas no nó", "Lamps in the knot", True, when="form == 0")],
    [# stone: foot, trunk whose grooves fade out upwards, knot like an egg, branches and twigs, each with a knot
     on("form == 0", [skin([[0, 0, 0], [0, D(0.10), 0], [0, D(0.26), 0], [0, D(0.40), 0]], [[D(0.80)] * 2, [D(0.80)] * 2, [D(0.64)] * 2, [D(0.52)] * 2], [0, 0, 0], "joint", ALL, steps=3, around=24), skin([[0, lerp(D(0.34), f"yf - {D(0.35)}", q), 0] for q in (0, 0.33, 0.66, 1)], [[D(r)] * 3 + [f] for r, f in ((0.5, 0.18), (0.485, 0.16), (0.465, 0.12), (0.45, 0.06))], [0, 0, 0], "body", ALL, folds=10, steps=4, around=30), turned(roll(0.47, 0, 0.09), "yf * 0.62", "joint", MID),
        skin([[0, D(y), 0] for y in (-0.80, -0.55, -0.2, 0.2, 0.55, 0.85, 1.02)], [[D(r)] * 2 for r in (0.44, 0.55, 0.67, 0.70, 0.60, 0.38, 0.12)], [0, "yf", 0], "joint", ALL, steps=4, around=24), lathe([[f"dm * {num(r)}", f"dm * {num(y)}"] for r, y in ((0.22, 0), (0.31, 0), (0.32, 0.03), (0.27, 0.06), (0.22, 0.04), (0.22, 0))], ["dm * 0.68 * sin(360 / arms * i)", "yf + dm * 0.02", "dm * 0.68 * cos(360 / arms * i)"], "joint", MID, count="arms", turn=[90, "360 / arms * i", 0], around=20, oval=0.68), puff(D(0.31), D(0.46), D(0.08), ["dm * 0.705 * sin(360 / arms * i)", f"yf + dm * 0.02 - {D(0.23)}", "dm * 0.705 * cos(360 / arms * i)"], "lamp_strip", MID, count="lamps ? arms : 0", turn=[0, "360 / arms * i", 0]),
        skin([[0, D(0.20), D(0.12)], [0, "(y1 - yf) * 0.4", f"r1 * 0.42 + {D(0.06)}"], [0, "(y1 - yf) * 0.75", "r1 * 0.78"], [0, "y1 - yf", "r1"]], [[D(0.27)] * 3 + [0.12], [D(0.235)] * 3 + [0.14], [D(0.215)] * 3 + [0.08], [D(0.20)] * 3 + [0.0]], [0, "yf", 0], "body", ALL, folds=6, steps=3, around=18, count="arms", turn=[0, AN, 0])]),
     on("form == 0", [skin([[0, D(y), 0] for y in (-0.46, -0.28, -0.02, 0.22, 0.42, 0.52)], [[D(r)] * 2 for r in (0.18, 0.25, 0.305, 0.28, 0.17, 0.05)], [f"r1 * sin({AN})", "y1", f"r1 * cos({AN})"], "joint", ALL, count="arms", steps=3, around=16), skin([[lerp("x0", "x1", q ** 1.15), lerp("y1", f"h - {D(0.10)}", q), lerp("z0", "z1", q ** 1.15)] for q in (0, 0.35, 0.7, 1)], [[D(r)] * 2 for r in (0.17, 0.145, 0.125, 0.115)], [0, 0, 0], "body", ALL, steps=3, around=14, count="arms * tw", let=TW_), lathe(rows([(0, -0.10), (0.12, -0.10), (0.13, -0.07), (0.19, -0.03), (0.24, 0.0), (0.24, 0.06), (0, 0.06)]), ["x1", f"h - {D(0.06)}", "z1"], "joint", ALL, count="arms * tw", let=TW_, around=16)]),
     # steel: straight tubes, cast knots smooth as skin, pins at the ends
     on("form == 1", [cyl(D(0.62), 0.05, [0, 0, 0], "joint", ALL), cyl(0.022, 0.05, [f"{D(0.52)} * sin(i * 45)", 0.05, f"{D(0.52)} * cos(i * 45)"], "steel_satin", NEAR, count=8), cyl(D(0.38), f"yf - {D(0.2)} - 0.05", [0, 0.05, 0], "body", ALL), skin([[0, D(y), 0] for y in (-0.42, -0.22, 0.05, 0.30, 0.42)], [[D(r)] * 2 for r in (0.385, 0.39, 0.42, 0.30, 0.10)], [0, "yf", 0], "joint", ALL, steps=4, around=20), tube(D(0.17), [[0, "yf", 0], [f"r1 * sin({AN})", "y1", f"r1 * cos({AN})"]], [0, 0, 0], "body", ALL, count="arms"), skin([[0, 0, 0], [f"r1 * 0.22 * sin({AN})", "(y1 - yf) * 0.22", f"r1 * 0.22 * cos({AN})"], [f"r1 * 0.30 * sin({AN})", "(y1 - yf) * 0.30", f"r1 * 0.30 * cos({AN})"]], [[D(0.27)] * 2, [D(0.205)] * 2, [D(0.178)] * 2], [0, "yf", 0], "joint", MID, count="arms", steps=3, around=16),
        ball(D(0.23), [f"r1 * sin({AN})", "y1", f"r1 * cos({AN})"], "joint", ALL, count="arms"), tube(D(0.095), [["x0", "y1", "z0"], ["x1", f"h - {D(0.14)}", "z1"]], [0, 0, 0], "body", ALL, count="arms * tw", let=TW_), skin([[lerp("x0", "x1", q), lerp("y1", f"h - {D(0.14)}", q), lerp("z0", "z1", q)] for q in (0.0, 0.12, 0.22)], [[D(0.17)] * 2, [D(0.125)] * 2, [D(0.10)] * 2], [0, 0, 0], "joint", MID, count="arms * tw", let=TW_, steps=3, around=14), cyl(D(0.17), D(0.05), ["x1", f"h - {D(0.05)}", "z1"], "joint", ALL, count="arms * tw", let=TW_), cyl(D(0.07), D(0.11), ["x1", f"h - {D(0.16)}", "z1"], "joint", MID, D(0.12), count="arms * tw", let=TW_)]),
     # timber: ribs of glued boards that stand side by side and bend outwards
     on("form == 2", [tube("bt", [[f"({D(0.22)} + (ro - {D(0.22)}) * {num(q)}) * sin({AN})", y, f"({D(0.22)} + (ro - {D(0.22)}) * {num(q)}) * cos({AN})"] for q, y in ((0, 0.12), (0.0, "yf * 0.8"), (0.035, "yf"), (0.13, lerp("yf", "h", 0.2)), (0.29, lerp("yf", "h", 0.42)), (0.52, lerp("yf", "h", 0.66)), (0.78, lerp("yf", "h", 0.86)), (1.0, "h - bt * 0.9"))], [0, 0, 0], "body", ALL, count="arms", section="square"), cyl(D(0.46), 0.14, [0, 0, 0], "joint", ALL, round=0.01), cyl(D(0.62), 0.03, [0, 0, 0], "joint", MID), *[turned([(0.38, 0), (0.40, 0), (0.40, 0.14), (0.38, 0.14)], f"yf * {t}", "joint", MID) for t in (0.35, 0.76)], box("bt * 2.6", 0.03, "bt * 2.6", [f"ro * sin({AN})", "h - 0.03", f"ro * cos({AN})"], "joint", MID, count="arms", turn=[0, AN, 0])])],
    dict(dm="clamp(size, h / 30, min(h / 5, w / 3.4))", yf="h * fork", y1="yf + (h - yf) * 0.50", r1="w * 0.2", ro="w / 2 - dm * 0.28 - (form == 2 ? dm * 0.1 : 0)", bt="dm * 0.13"), place="structure", loose=True, over="dm * 0.4", lights=[dict(at=["dm * 0.9 * sin(360 / arms * i)", "yf", "dm * 0.9 * cos(360 / arms * i)"], lumens=300, kelvin=3000, count="form == 0 && lamps ? arms : 0")], anchors=[anchor("under", "hand", [0, 1.1, "dm * 0.9"], 180)], facts=[fact("clear", "Altura livre sob os ramos", "Clear height under the branches", "yf", "m")])

# ------------------------------------------------------------------ a trunk with its bark off
wob = lambda k, q: f"{D(q)} * (rand({k}) - 0.5)"
RT = lambda q: f"(rt_ - {D(0.08)} * {num(q)})"
Q_ = (0, 0.06, 0.25, 0.5, 0.75, 1)
MID_ = [[wob(3 + 2 * k, 0.09 if 0 < k < 5 else 0), f"y0 + (yt - y0) * {num(q)}", wob(4 + 2 * k, 0.09 if 0 < k < 5 else 0)] for k, q in enumerate(Q_)]
log = recipe("column_log", "Log post", M + "peeled trunks of 15 to 50 cm across and 2.2 to 6 m high, thicker at the foot, cut flat, forked or under a carved bolster of 0.80 to 1.60 m, on a stone that keeps the damp away", ["top == 2 ? max(dm * 2, bl) : dm * (top == 1 ? 3.1 : 2)", "h", "dm * 2"],
    [W(0.28, 0.1, 0.8), H(2.8, 1, 9), choice("top", "Topo", "Top", "bolster", ("flat_", "Cortado reto", "Cut flat"), ("fork", "Forquilha", "Forked"), ("bolster", "Com sapata", "With a bolster")), choice("foot", "Pé", "Foot", "stone", ("stone", "Sobre pedra", "On a stone"), ("ground", "Fincado no chão", "Set in the ground")), count("knots", "Nós", "Knots", 5, 0, 12), switch("brace", "Mãos-francesas", "Braces", False, when="top == 2"), stuff("wood", "Tronco", "Trunk", "drift_grey", "wood bark paint"), stuff("base", "Pedra", "Stone", "rock_grey", "rock stone masonry", "foot == 0")],
    [skin(MID_, [[f"({RT(q)}) * {num(f)} * (0.97 + 0.06 * rand({20 + k}))", f"({RT(q)}) * {num(f)} * (0.97 + 0.06 * rand({30 + k}))", f"({RT(q)}) * {num(f)}", 0.05] for k, (q, f) in enumerate(zip(Q_, (1.10, 1.03, 1.0, 1.0, 1.0, 1.0)))], [0, 0, 0], "wood", ALL, steps=4, around=20, folds=5),
     # knots lie flush: a dark oval in a raised ring of grain
     lathe(rows([(0, -0.03), (0.17, -0.03), (0.14, 0.004), (0.09, 0.022), (0.045, 0.028), (0, 0.029)]), ["kr * sin(ka)", "ky", "kr * cos(ka)"], "wood", NEAR, count="knots", let=dict(ka="360 * rand(i * 5 + 41)", ky="y0 + (yt - y0) * (0.1 + 0.8 * (i + rand(i * 5 + 42)) / max(1, knots))", kr=f"rt_ - {D(0.08)} * (ky - y0) / (yt - y0) - dm * 0.02"), turn=[90, "ka", 0], around=14, oval=0.7), lathe(rows([(0, 0.01), (0.045, 0.01), (0.038, 0.0295), (0, 0.032)]), ["kr * sin(ka)", "ky", "kr * cos(ka)"], "drift_root", NEAR, count="knots", let=dict(ka="360 * rand(i * 5 + 41)", ky="y0 + (yt - y0) * (0.1 + 0.8 * (i + rand(i * 5 + 42)) / max(1, knots))", kr=f"rt_ - {D(0.08)} * (ky - y0) / (yt - y0) - dm * 0.02"), turn=[90, "ka", 0], around=12, oval=0.7),
     # a drying crack
     prism(D(0.05), rows([(-0.004, -1.5), (0.012, -0.6), (0.016, 0.2), (0.002, 1.5), (-0.012, 0.4), (-0.014, -0.7)]), [f"(rt_ - {D(0.05)}) * sin(25)", "y0 + (yt - y0) * 0.45", f"(rt_ - {D(0.05)}) * cos(25)"], "shadow_gap", NEAR, turn=[0, 25, 0]),
     # the fork
     on("top == 1", [skin([[0, f"yt - {D(0.5)}", 0], [f"{s} * {D(0.18)}", f"yt + {D(0.1)}", 0], [f"{s} * {D(0.62)}", f"yt + {D(0.62)}", 0], [f"{s} * {D(0.98)}", f"h - {D(0.05)}", 0], [f"{s} * {D(1.0)}", "h - 0.005", 0]], [[D(0.36), D(0.42)], [D(0.33), D(0.36)], [D(0.29), D(0.30)], [D(0.26), D(0.27)], [D(0.25), D(0.26)]], [0, 0, 0], "wood", ALL, steps=4, around=16) for s in (1, -1)]),
     # the bolster, its ends carved in a double curve
     on("top == 2", [prism(D(0.92), [["bl / 2", "bh * 0.52", 0.01], ["bl / 2", "bh", 0.008], ["-bl / 2", "bh", 0.008], ["-bl / 2", "bh * 0.52", 0.01], *[[f"-bl / 2 + bl * {num(0.03 + 0.12 * k / 6)}", f"bh * {num(0.40 - 0.16 * s_(180 * k / 6) * 0.5 - 0.14 * k / 6)}"] for k in range(7)], [f"-bl * 0.30", "bh * 0.10"], ["-bl * 0.22", "0"], ["bl * 0.22", "0"], ["bl * 0.30", "bh * 0.10"], *[[f"bl / 2 - bl * {num(0.03 + 0.12 * k / 6)}", f"bh * {num(0.40 - 0.16 * s_(180 * k / 6) * 0.5 - 0.14 * k / 6)}"] for k in range(6, -1, -1)]], [0, "h - bh", 0], "wood", ALL, round=0.012, grain="x"), cyl(D(0.035), D(1.0), [f"(i == 0 ? -1 : 1) * {D(0.22)}", f"h - bh * 0.45 - {D(0.5)}", 0], "walnut", NEAR, count=2, turn=[90, 0, 0]),
        *[on("brace", [skin([[f"{s} * {D(0.30)}", f"h - bh - {D(2.0)}", 0], [f"{s} * {D(0.55)}", f"h - bh - {D(1.45)}", 0], [f"{s} * {D(1.05)}", f"h - bh - {D(0.65)}", 0], [f"{s} * {D(1.62)}", "h - bh * 0.72", 0]], [[D(0.19), D(0.19)]] * 4, [0, 0, 0], "wood", ALL, steps=3, around=12)]) for s in (1, -1)]]),
     # what it stands on
     on("foot == 0", [skin([[0, 0, 0], [0, "st * 0.35", 0], [0, "st * 0.8", 0], [0, "st", 0]], [[f"{D(0.88)} * (0.94 + 0.12 * rand(51))", f"{D(0.86)} * (0.94 + 0.12 * rand(52))", D(0.90)], [f"{D(0.92)} * (0.94 + 0.12 * rand(53))", D(0.88), f"{D(0.9)} * (0.94 + 0.1 * rand(54))"], [D(0.80), D(0.80), D(0.78)], [D(0.66), D(0.68), D(0.64)]], [0, 0, 0], "base", ALL, steps=3, around=16, square=0.45)]), on("foot == 1", [skin([[f"{D(0.80)} * sin(i * 51)", "-0.01", f"{D(0.80)} * cos(i * 51)"], [f"{D(0.77)} * sin(i * 51 + 4)", D(0.13), f"{D(0.77)} * cos(i * 51 + 4)"], [f"{D(0.72)} * sin(i * 51 + 4)", D(0.22), f"{D(0.72)} * cos(i * 51 + 4)"]], [[f"{D(0.24)} * (0.7 + 0.5 * rand(i + 61))", D(0.20)], [f"{D(0.26)} * (0.7 + 0.5 * rand(i + 61))", D(0.21)], [D(0.08), D(0.07)]], [0, 0, 0], "rock_dark", MID, count=7, steps=2, around=10)])],
    dict(dm="clamp(w, h / 24, h / 6)", rt_=D(0.5), st="clamp(dm * 0.75, 0.1, 0.24)", y0="foot == 0 ? st - 0.015 : 0", bh="dm * 0.72", bl="dm * 4.2", yt="top == 0 ? h : top == 1 ? h - dm * 1.5 : h - bh + 0.01"), over="dm * 0.3", **SEEN)

# ------------------------------------------------------------------ great stones set up
R9 = lambda k, a=0.12: f"(1 - {a} + {2 * a} * rand(i * 13 + {k}))"


def standing(x, wide, deep, high, m="stone", lv=ALL, **k):
    """A stone that was dragged there and set up: wider at the foot, leaning a little, no face flat, no two alike."""
    Q = ((-0.02, 0.98), (0.12, 1.04), (0.34, 1.0), (0.56, 0.93), (0.78, 0.88), (0.93, 0.80), (1.0, 0.64))
    return skin([[f"({x}) + min(({wide}) * 0.10, ({high}) * 0.03) * (rand(i * 13 + {n + 1}) - 0.5) * {num(min(1, q + 0.2))}", f"({high}) * {num(q)}", f"min(({deep}) * 0.14, ({high}) * 0.03) * (rand(i * 13 + {n + 9}) - 0.5) * {num(min(1, q + 0.2))}"] for n, (q, _) in enumerate(Q)],
                [[f"({wide}) / 2 * {num(f * 0.97)} * {R9(n + 20, 0.05)}", f"({deep}) / 2 * {num(f * 0.95)} * {R9(n + 30, 0.09)}", f"({deep}) / 2 * {num(f * 0.95)} * {R9(n + 40, 0.09)}"] for n, (_, f) in enumerate(Q)], [0, 0, 0], m, lv, steps=3, around=20, square=0.72, **k)


def lying(x, y, long, thick, deep, m="stone", **k):
    Q = ((-0.5, 0.62), (-0.44, 0.88), (-0.2, 1.0), (0.12, 0.96), (0.42, 0.92), (0.5, 0.66))
    return skin([[f"({x}) + ({long}) * {num(q)}", f"({y}) + ({thick}) / 2 * (1 + 0.04 * (rand(i * 13 + {n + 51}) - 0.5)) + ({thick}) * {num(0.05 - 0.2 * q * q)}", f"min({deep} * 0.05, {long} * 0.015) * (rand(i * 13 + {n + 60}) - 0.5)"] for n, (q, _) in enumerate(Q)],
                [[f"({thick}) / 2 * {num(f)} * {R9(n + 70, 0.05)}", f"({deep}) / 2 * {num(f * 0.97)} * {R9(n + 80, 0.06)}", f"({deep}) / 2 * {num(f * 0.97)} * {R9(n + 90, 0.06)}"] for n, (_, f) in enumerate(Q)], [0, 0, 0], m, ALL, steps=3, around=20, square=0.7, **k)


PXS = "-ww / 2 + sw / 2 + (ww - sw) * i / (np - 1)"
megalith = recipe("column_megalith", "Standing stones", M + "uprights of 1.5 to 2.2 m by 0.8 to 1.2 m and 2 to 7 m high above the ground, lintels of 0.7 to 1.0 m thick, gaps of 0.5 to 1.5 m; dolmens under a single slab of 2 to 5 m", ["form == 3 ? sw : ww", "h", "form == 2 ? ww * 0.8 : d"],
    [length("w", "Comprimento", "Length", 3.6, 1.4, 16, "x", when="form != 3"), length("h", "Altura", "Height", 3.6, 1.2, 8, "y"), length("d", "Espessura das pedras", "Thickness of the stones", 0.9, 0.4, 1.8, "z"), choice("form", "Arranjo", "Arrangement", "trilithon", ("trilithon", "Dois pilares e lintel", "Posts and lintel"), ("row", "Fileira de lintéis", "Row of lintels"), ("dolmen", "Dólmen", "Dolmen"), ("menhir", "Pedra em pé", "Standing stone")), length("gap", "Vão entre as pedras", "Gap between stones", 0.9, 0.4, 2.4, when="form < 2"), stuff("stone", "Pedra", "Stone", "rock_grey", "rock stone"), stuff("small", "Pedras miúdas", "Small stones", "rock_dark", "rock stone")],
    [on("form < 2", [standing(PXS, "sw * 0.94", "d * 0.92", "h - lh * 0.94", count="np"), lying("-ww / 2 + ll * (i + 0.5)", "h - lh * 1.02", "ll * 0.985", "lh * 1.0", "d * 0.94", count="nl")]), on("form == 3", [standing("0", "sw * 0.9", "d * 0.9", "h * 0.995")]),
     on("form == 2", [standing("(i == 0 ? -1 : 1) * (ww / 2 - pw * 0.42)", "pw * 0.62", "ww * 0.62", "h - lh * 1.02", count=2), standing("0", "ww * 0.5", "pw * 0.5", "h - lh * 1.05", turn=[0, 0, 0]), lying("0", "h - lh * 1.05", "ww * 0.97", "lh * 1.02", "ww * 0.76")]),
     # small stones packed round the feet
     skin([[0, "-0.03", 0], [0, "sr * 0.35", 0], [0, "sr * 0.75", 0], [0, "sr", 0]], [["sr * 0.75", "sr * 0.65"], ["sr", "sr * 0.8"], ["sr * 0.7", "sr * 0.62"], ["sr * 0.2", "sr * 0.18"]], ["form == 3 ? (rand(i + 101) - 0.5) * sw * 1.05 : -ww / 2 + sw / 2 + (ww - sw) * (i % np_) / max(1, np_ - 1) + (rand(i + 101) - 0.5) * sw * 0.95", 0, "(i % 2 == 0 ? 1 : -1) * (d * 0.42 + sr * 0.35)"], "small", MID, count="min(24, np_ * 4)", let=dict(sr="0.09 + 0.10 * rand(i + 111)"), turn=[0, "360 * rand(i + 121)", 0], steps=2, around=10, square=0.4)],
    dict(ww="form == 0 ? min(w, 6.5) : w", lh="clamp(h * 0.24, 0.35, 1.1)", sw="form == 3 ? clamp(h * 0.36, 0.5, 2.4) : clamp((ww - (form == 1 ? round(ww / 2.6) : 1) * gap) / (form == 1 ? round(ww / 2.6) + 1 : 2), 0.4, 3)", np="form == 1 ? max(2, floor((ww + gap) / (sw + gap) + 0.001)) : 2", np_="form == 3 ? 1 : np", nl="np - 1", ll="ww / nl", pw="clamp(ww * 0.36, 0.5, 1.8)"), place="structure", over="0.3 + ww * 0.12", loose=True, anchors=[anchor("under", "hand", [0, 1.1, "d / 2 + 0.2"], 180)], facts=[fact("clear", "Altura livre", "Clear height", "form == 3 ? 0 : h - lh", "m")])

if __name__ == "__main__":
    save(classic, romanesque, twisted, indian, egyptian, branching, log, megalith)
