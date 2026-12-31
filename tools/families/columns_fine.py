"""build.structure, columns made again with what they share: moulded bases, shafts with real flutes, capitals carved leaf by leaf. Usage: python tools/families/columns_fine.py"""
import math

from lib import *
from facade import M, METAL, STONE, on
from kit_facade import coil
from carving import D, through, acanthus, band, c_, num, plaque, ribbon, rolled, s_, strap, volutes, wrap

BODY = lambda d="limestone", pt="Pedra", en="Stone", id="body": stuff(id, pt, en, d, "stone wall rock wood clay concrete")
rows = rows_ = lambda q: [[D(a), D(b)] for a, b in q]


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


attic = lambda f=6: [*roll(0.555, 0.16, 0.17, seg=f), (0.555, 0.35), *hollow(0.575, 0.36, 0.53, 0.44, 0.030, seg=3), (0.545, 0.45), *roll(0.53, 0.455, 0.10, seg=f), (0.525, 0.575), (0.51, 0.60), (0.5, 0.63)]


def base_(m, y="0", spurs=False, fine=6):
    out = [box(D(1.36), D(0.16), D(1.36), [0, y, 0], m, ALL, round=0.006), turned(attic(fine), y, m, NEAR), turned([(0.64, 0.16), (0.64, 0.33), (0.55, 0.38), (0.58, 0.55), (0.5, 0.63)], y, m, [1, 1], around=20), cyl(D(0.6), D(0.47), [0, f"{y} + {D(0.16)}", 0], m, FAR, D(0.5))]
    if spurs:  # a leaf that grips each corner of the plinth
        out += acanthus([(0.515, 0.36), (0.585, 0.335), (0.655, 0.27), (0.72, 0.21), (0.80, 0.185), (0.90, 0.172)], 0.15, y, m, 4, 45, foot=0.42, rows=5, over=True)
    return out


def shaft(m, y0, y1, r0=0.5, r1=0.42, flutes=0, deep=0.028, fillet=0.22, when="1"):
    """A shaft that swells and thins; with flutes each one is a true hollow between two flat edges."""
    r = lambda t: r0 - (r0 - r1) * t ** 1.8
    long = f"({y1} - ({y0}))"
    plain = [["0", y0], *[[D(r(t)), f"{y0} + {long} * {num(t)}"] for t in (0, 0.25, 0.5, 0.75, 1)], ["0", y1]]
    if not flutes:
        return [lathe(plain, [0, 0, 0], m, NEAR, around=32, when=when), lathe(plain, [0, 0, 0], m, [1, 2], around=16, when=when)]
    step = 360 / flutes
    def net(cuts):
        return [[D((r(t) - deep * d) * s_((q - 0.5) * step)), f"{y0} + {long} * {num(t)}", D((r(t) - deep * d) * c_((q - 0.5) * step))] for t in (0, 0.5, 1) for q, d in cuts]
    k = dict(count=flutes, turn=[0, f"i * {num(step)}", 0], steps=1, hide="back left right top bottom", when=when)
    return [shell(5, net([(fillet, 0), (fillet + (1 - fillet) * 0.18, 0.72), (fillet + (1 - fillet) * 0.5, 1.0), (fillet + (1 - fillet) * 0.82, 0.72), (1, 0)]), 0.004, [0, 0, 0], m, NEAR, **k), shell(2, net([(0, 0), (fillet, 0)]), 0.004, [0, 0, 0], m, NEAR, **k), lathe(plain, [0, 0, 0], m, [1, 2], when=when)]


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
    return skin(path, rings, [0, y, 0], m, lv, count=count_, turn=[0, f"i * {num(360 / count_)} + {num(phase)}", 0], **{"steps": 1, "around": 16, "folds": 8, **k})


def plate(y, half, high, bow, m, lv=ALL, cut=0.09):
    """The slab on a leafy capital: its sides curve in, its corners are cut."""
    q = []
    for j in range(4):
        for x, z in [(half - cut, half), *[(x, half - bow * (1 - (x / (half - cut)) ** 2)) for x in [(half - cut) * f for f in (0.7, 0.35, 0, -0.35, -0.7)]], (-half + cut, half)]:
            q.append([x * c_(90 * j) - z * s_(90 * j), x * s_(90 * j) + z * c_(90 * j)])
    return prism(D(high), rows(q), [0, f"{y} + {D(high / 2)}", 0], m, lv, turn=[-90, 0, 0], round=0.004)


def corinth(y, m, r=0.42, lean=False):
    """Two rings of eight acanthus leaves round a bell, stalks between them whose scrolls carry the corners and meet in the middle of each side, a slab with hollow sides. `lean`: one of many in a row."""
    fine = dict(rows=5, cols=2) if lean else {}
    first = [(0.440, 0.05), (0.446, 0.17), (0.462, 0.29), (0.505, 0.375), (0.568, 0.405), (0.618, 0.372), (0.620, 0.315)]
    second = [(0.440, 0.05), (0.450, 0.26), (0.470, 0.45), (0.522, 0.595), (0.600, 0.648), (0.665, 0.612), (0.668, 0.540)]
    third = [(0.452, 0.42), (0.466, 0.58), (0.500, 0.70), (0.560, 0.762), (0.612, 0.745), (0.618, 0.705)]
    corner, inner = rolled((0.455, 0.56), [(0.475, 0.66), (0.545, 0.785)], (0.705, 0.845), 0.10, 1.35), rolled((0.455, 0.60), [(0.468, 0.70), (0.488, 0.79)], (0.545, 0.858), 0.062, 1.2)
    return [turned([*roll(r, 0.0, 0.055, seg=4), (r - 0.008, 0.06), (r, 0.5), (r + 0.03, 0.78), (r + 0.11, 0.915), (r + 0.13, 0.93), (r + 0.13, 0.955)], y, m, MID),
            *acanthus(first, 0.180, y, m, 8, foot=0.30, **fine), *acanthus(second, 0.182, y, m, 8, 22.5, **fine), *acanthus(third, 0.120, y, m, 8, 0, foot=0.32, **(fine or dict(rows=6))),
            strap(corner[::2] + corner[-1:] if lean else corner, 0.062, y, m, 4, 45), strap(corner[::3] + corner[-1:], 0.062, y, m, 4, 45, lv=[1, 1]), strap(inner[::2] + inner[-1:] if lean else inner, 0.042, y, m, 8, 0, thick=0.022, pair=13),
            plate(f"{y} + {D(0.955)}", 0.695, 0.055, 0.115, m), plate(f"{y} + {D(1.01)}", 0.735, 0.09, 0.125, m),
            plaque(D(0.21), D(0.21), [f"{D(0.632)} * sin(i * 90)", f"{y} + {D(1.03)}", f"{D(0.632)} * cos(i * 90)"], m, "rosette", [0, "i * 90", 0], MID, 4)]


def ionic(y, m, r=0.42):
    """A scroll on each side of both faces, its hollow channel running over from one to the other; eggs and darts below it, cushions at the sides, a moulded slab."""
    R, X, Y, Z = 0.215, 0.545, 0.105, 0.50  # the scroll: how wide, how far from the middle, how high, how far forward
    out = [lathe(rows_([(0.34, 0.001), (r + 0.02, 0.001)]), [0, y, 0], m, NEAR), turned([(r, 0.0), (r, 0.05), (0.445, 0.052), (0.462, 0.20), (0.462, 0.26)], y, m, [1, 1]), *band(r + 0.018, 0.0, r + 0.018, 0.052, y, m, "beads", 7, bulge=0.016), *band(0.446, 0.052, 0.478, 0.215, y, m, "egg_dart", 5, bulge=0.020)]
    for s in (1, -1):  # the cushion between its two scrolls, drawn in at its waist by a strap
        out.append(lathe([[D(a), D(b)] for a, b in [(R * 0.84, -Z + 0.004), (R * 0.70, -0.26), (R * 0.61, -0.075), (R * 0.73, -0.066), (R * 0.73, 0.066), (R * 0.61, 0.075), (R * 0.70, 0.26), (R * 0.84, Z - 0.004)]], [f"{s} * {D(X + R * 0.07)}", f"{y} + {D(Y + R * 0.10)}", 0], m, MID, turn=[90, 0, 0]))
        out.append(cyl(D(0.19), D(2 * Z), [f"{s} * {D(X)}", f"{y} + {D(Y - Z)}", 0], m, FAR, turn=[90, 0, 0]))
    out += volutes(X, Y, Z + 0.004, R, m, y)
    for f in (0, 1):  # the channel from scroll to scroll, sagging a little over the eggs
        rows = []
        for b0, z, sag in ((0.198, 0.016, 1.0), (0.222, 0.019, 1.0), (0.240, 0.002, 0.8), (0.285, 0.002, 0.3), (0.300, 0.019, 0.0), (0.324, 0.017, 0.0)):
            rows += [[D(x), D(b0 - 0.030 * sag * math.cos(math.pi * x / 1.1)), D(Z + z - 0.021)] for x in (-X, -0.36, -0.18, 0, 0.18, 0.36, X)]
        out.append(shell(7, rows, D(0.05), [0, y, 0], m, MID, steps=1, turn=[0, 180 * f, 0], hide="back left right"))
    slab_ = [(-0.05, -0.05), (0.0, -0.05), (0.010, -0.036), *[(0.010 + 0.045 * s_(a), 0.012 - 0.044 * c_(a)) for a in (15, 45, 75)], (0.056, 0.022), (0.056, 0.04), (-0.05, 0.04)]
    return out + [box(D(1.16), D(0.05), D(0.98), [0, f"{y} + {D(0.275)}", 0], m, ALL), part("tube", m, MID, [0, f"{y} + {D(0.375)}", 0], points=rows_(slab_), path=[[D(a), 0, D(b)] for a, b in ((-0.57, 0.53), (0.57, 0.53), (0.57, -0.53), (-0.57, -0.53), (-0.57, 0.53))]), box(D(1.13), D(0.088), D(1.05), [0, f"{y} + {D(0.326)}", 0], m, ALL)]


def doric(y, m, r=0.42, greek=True):
    rings = [p for k in range(3) for p in ((r + 0.012 + 0.012 * k, 0.045 + 0.022 * k), (r + 0.024 + 0.012 * k, 0.05 + 0.022 * k), (r + 0.012 + 0.012 * k, 0.062 + 0.022 * k))]
    q = [(r, 0), (r, 0.04), *rings, (r + 0.045, 0.115), (0.53, 0.20), (0.60, 0.265), (0.61, 0.30), (0.59, 0.325)] if greek else [(r - 0.005, 0), *roll(r, 0.0, 0.05), (r, 0.055), (r, 0.18), *roll(r, 0.18, 0.035), (r + 0.01, 0.22), *swell(r + 0.015, 0.225, 0.585, 0.355), (0.585, 0.365)]
    top = 0.325 if greek else 0.365
    out = [turned(q, y, m, MID, around=32), box(D(1.26), D(0.52 - top), D(1.26), [0, f"{y} + {D(top)}", 0], m, ALL, round=0.005)]
    return out if greek else out + [box(D(1.32), D(0.04), D(1.32), [0, f"{y} + {D(0.48)}", 0], m, MID, round=0.004)]


H = lambda d, lo, hi: length("h", "Altura", "Height", d, lo, hi, "y")
W = lambda d, lo, hi: length("w", "Diâmetro", "Diameter", d, lo, hi, "r")
SEEN = dict(place="structure", loose=True, facts=[fact("ratio", "Altura em diâmetros", "Height in diameters", "h / dm")], anchors=[anchor("under", "hand", [0, 1.1, "dm * 0.75 + 0.1"], 180)])
classic = recipe("classical_column", "Classical column", M + "7 diameters tall for the Tuscan, 5.5 to 8 for the Doric, 9 for the Ionic, 10 for the Corinthian; base half a diameter, 20 or 24 flutes, the shaft a sixth thinner at the top", ["dm * 1.54", "h", "dm * 1.4"],
    [W(0.42, 0.14, 2.4), H(3.6, 1, 20), choice("order", "Ordem", "Order", "ionic", ("tuscan", "Toscana", "Tuscan"), ("doric", "Dórica", "Doric"), ("ionic", "Jônica", "Ionic"), ("corinthian", "Coríntia", "Corinthian")), switch("flutes", "Caneluras", "Flutes", True), BODY("marble_aged")],
    [on("order != 1", base_("body", fine=5)), *[q for k, (foot, top, n_, dp, fl) in enumerate(((0.63, 0.52, 0, 0, 0), (0, 0.52, 20, 0.040, 0.04), (0.63, 0.445, 24, 0.045, 0.24), (0.63, 1.10, 24, 0.045, 0.24)))
        for q in ([*shaft("body", D(foot), f"h - {D(top)}", flutes=n_, deep=dp, fillet=fl, when=f"order == {k} && flutes"), *shaft("body", D(foot), f"h - {D(top)}", when=f"order == {k} && !flutes")] if n_ else shaft("body", D(foot), f"h - {D(top)}", when=f"order == {k}"))],
     on("order == 0", doric(f"h - {D(0.52)}", "body", greek=False)), on("order == 1", doric(f"h - {D(0.52)}", "body")), on("order == 2", ionic(f"h - {D(0.445)}", "body")), on("order == 3", corinth(f"h - {D(1.10)}", "body"))],
    dict(dm="clamp(w, h / 14, h / 4)"), over="dm * 0.06", **SEEN)

# ------------------------------------------------------------------ round arches: a short stout shaft, a capital cut from a cube, a base with spurs
LEAFY = lambda y, m: [turned([*roll(0.5, 0, 0.07, seg=4), (0.49, 0.075), (0.505, 0.40), (0.60, 0.72), (0.66, 0.80)], y, m, MID), *acanthus([(0.512, 0.07), (0.522, 0.20), (0.548, 0.34), (0.602, 0.435), (0.680, 0.462), (0.735, 0.430), (0.738, 0.375)], 0.205, y, m, 8, foot=0.28),
    *acanthus([(0.512, 0.07), (0.530, 0.30), (0.570, 0.52), (0.650, 0.690), (0.760, 0.755), (0.840, 0.715), (0.842, 0.640)], 0.215, y, m, 8, 22.5), *acanthus([(0.545, 0.40), (0.575, 0.58), (0.640, 0.715), (0.740, 0.765), (0.800, 0.735), (0.800, 0.690)], 0.13, y, m, 4, 45, foot=0.3, rows=6)]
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

# ------------------------------------------------------------------ the Gothic pier: shafts about a core, each with its own base, rings and capital
GO = dict(sh_="form == 0 ? 4 : form == 1 ? 8 : 16", a_="360 / sh_ * i", big="form == 0 ? 1 : i % (sh_ / 4) == 0 ? 1 : form == 1 ? 0.74 : i % 2 == 0 ? 0.74 : 0.56", rg="dm * (form == 2 ? 0.105 : 0.128) * big", ax="dm * 0.40 * sin(a_)", az="dm * 0.40 * cos(a_)")
each = dict(count="form == 0 ? 4 : form == 1 ? 8 : 16", let=GO)
R_ = lambda q: "0" if q == 0 else f"rg * {num(q)}"
def on_shaft(points, y, coarse=(), **k):
    """The same moulding on every shaft; `coarse`: which of its points are enough from twelve metres."""
    one = lambda q, lv: lathe([[R_(a), b if isinstance(b, str) else D(b)] for a, b in q], ["ax", y, "az"], "body", lv, **{**each, **k})
    return [one(points, NEAR), one([points[n] for n in coarse], [1, 1])]


def laid_leaf(spine, wide, many, phase, foot, rows=5):
    """Leaves round the head of each shaft: `spine` in radii of the shaft (out) and in diameters of the pier (up)."""
    net, uv = [], []
    for j in range(rows + 1):
        v = j / rows
        R, h = through(spine, v)
        for q in (-1, 0, 1):
            a = f"(b_ + {num(math.degrees(q * wide / max(0.9, R)))})"
            net.append([f"rg * {num(R + 0.10 * abs(q) * (0.3 + v))} * sin({a})", D(h), f"rg * {num(R + 0.10 * abs(q) * (0.3 + v))} * cos({a})"])
            uv.append([(q + 1) / 2, round(foot + (1 - foot) * v, 4)])
    let = {"p": f"floor(i / {many})", "b_": f"(i % {many}) * {num(360 / many)} + {num(phase)} + a_", **{k: v.replace("i ", "p ").replace("* i", "* p") for k, v in GO.items()}}
    let = {k: let[k] for k in ("p", "sh_", "a_", "b_", "big", "rg", "ax", "az")}
    return shell(3, net, 0.004, ["ax", "yc", "az"], "body", NEAR, points=uv, picture="carved_acanthus", steps=1, hide="left right top bottom", count=f"(form == 0 ? 4 : form == 1 ? 8 : 16) * {many}", let=let, when="cap == 1")


octagon = lambda r, h, y, lv=ALL, **k: prism(h if isinstance(h, str) else D(h), [[D(r * c_(22.5 + 45 * n)), D(r * s_(22.5 + 45 * n))] for n in range(8)], [0, f"{y if isinstance(y, str) else D(y)} + ({h if isinstance(h, str) else D(h)}) / 2", 0], "body", lv, turn=[-90, 0, 0], **k)
clustered = recipe("column_clustered", "Clustered pier", M + "naves with piers of 0.90 to 2.50 m across and 5 to 20 m high to the springing, 4 to 12 widths, 4 to 24 shafts of 12 to 30 cm, high moulded bases and rings where long shafts are joined", ["dm * 1.3", "h", "dm * 1.3"],
    [length("w", "Largura do pilar", "Width of the pier", 1.0, 0.35, 3, "r"), H(6.5, 1.8, 22), choice("form", "Feixe", "Bundle", "eight", ("four", "Quatro fustes", "Four shafts"), ("eight", "Oito fustes", "Eight shafts"), ("many", "Dezesseis fustes", "Sixteen shafts")), choice("cap", "Capitel", "Capital", "leaves", ("moulded", "Moldurado", "Moulded"), ("leaves", "Folhas", "Leaves"), ("none", "Contínuo, sem capitel", "Running on, none")), count("rings", "Anéis no fuste", "Rings on the shafts", 1, 0, 6), BODY("limestone")],
    [octagon(0.62, 0.10, 0, round=0.012), octagon(0.59, 0.24, 0.098, MID, round=0.01), octagon(0.565, 0.24, 0.098, FAR), turned([(0.545, 0), (0.575, 0.012), (0.575, 0.03), (0.54, 0.052)], D(0.336), "body", NEAR),
     # the core between the shafts, hollowed from one to the next
     prism(f"h - {D(0.38)}", [[D(0.40 * c_(45 * n + 22.5 * q) * (0.86 if q else 1)), D(0.40 * s_(45 * n + 22.5 * q) * (0.86 if q else 1))] for n in range(8) for q in (0, 1)], [0, f"(h + {D(0.38)}) / 2 - {D(0.01)}", 0], "body", ALL, turn=[-90, 0, 0]),
     # each shaft with its base: a drum, a hollow between two rolls
     skin([["ax", v, "az"] for v in ("dm * 0.36", "dm * 0.72", "h * 0.35", "h * 0.65", "h - dm * 0.72", "h - dm * 0.02")], [["rg", "rg"]] * 6, [0, 0, 0], "body", NEAR, steps=1, around=22, hide="bottom top", **each), lathe([["rg", D(0.36)], ["rg", f"h - {D(0.02)}"]], ["ax", 0, "az"], "body", FROM_MID, **each), on_shaft([(1.42, 0.0), (1.46, 0.03), (1.42, 0.06), (1.26, 0.075), (1.20, 0.095), (1.24, 0.115), (1.30, 0.125), (1.32, 0.145), (1.26, 0.165), (1.0, 0.18)], D(0.37), (0, 2, 4, 7, 9)),
     # rings
     lathe([[R_(q), D(y)] for q, y in ((1.0, -0.042), (1.16, -0.036), (1.24, -0.018), (1.24, 0.004), (1.14, 0.022), (1.10, 0.030), (1.0, 0.046))], ["ax", "dm * 0.55 + (yc - dm * 0.55) * (floor(j / sh_) + 1) / (rings + 1)", "az"], "body", NEAR, count="rings * (form == 0 ? 4 : form == 1 ? 8 : 16)", let={"j": "i", "sh_": GO["sh_"], **{k: v.replace("% ", "% ").replace("i %", "j %").replace("* i", "* j") for k, v in GO.items() if k != "sh_"}}),
     # capitals: a bell under a round slab, leaves about it or deep mouldings
     on_shaft([(1.0, 0.0), (1.20, 0.008), (1.24, 0.026), (1.18, 0.042), (1.0, 0.05), (1.02, 0.20), (1.14, 0.30), (1.36, 0.36)], "yc", (0, 2, 4, 5, 7), when="cap == 1"), laid_leaf([(1.06, 0.055), (1.10, 0.13), (1.22, 0.195), (1.46, 0.225), (1.62, 0.195), (1.60, 0.155)], 0.62, 6, 0, 0.34), laid_leaf([(1.05, 0.055), (1.08, 0.18), (1.20, 0.285), (1.50, 0.335), (1.74, 0.305), (1.74, 0.250)], 0.62, 6, 30, 0.10),
     on_shaft([(1.0, 0.0), (1.20, 0.008), (1.24, 0.026), (1.18, 0.042), (1.0, 0.05), (1.0, 0.13), (1.05, 0.19), (1.16, 0.235), (1.30, 0.255), (1.36, 0.275), (1.30, 0.293), (1.24, 0.298), (1.30, 0.310), (1.46, 0.322), (1.54, 0.345), (1.48, 0.365)], "yc", (0, 2, 5, 9, 12, 15), when="cap == 0"),
     on_shaft([(1.40, 0.36), (1.46, 0.362), (1.50, 0.385), (1.46, 0.405), (1.52, 0.415), (1.72, 0.430), (1.78, 0.455), (1.78, 0.485), (1.66, 0.50), (0, 0.50)], "yc", (0, 4, 6, 7, 9), when="cap < 2"), cyl(R_(1.6), D(0.2), ["ax", f"yc + {D(0.3)}", "az"], "body", FAR, when="cap < 2", **each),
     octagon(0.50, 0.14, f"h - {D(0.14)}", ALL, when="cap < 2")],
    dict(dm="clamp(w, h / 12, h / 3.6)", yc=f"h - {D(0.50)}"), over="dm * 0.06", **{**SEEN, "facts": [fact("ratio", "Altura em larguras", "Height in widths", "h / dm"), fact("shafts", "Fustes", "Shafts", "form == 0 ? 4 : form == 1 ? 8 : 16")]})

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
     # a vine that climbs in the hollow
     on("vine && form == 0", [ribbon([[[f"(vr + {D(o)}) * sin(tu * 360 * {num(j / 48)} + va) + ({D(q)}) * -vs * cos(tu * 360 * {num(j / 48)} + va)", f"y0 + {SPAN} * {num(j / 48)} + ({D(q)}) * vc", f"(vr + {D(o)}) * cos(tu * 360 * {num(j / 48)} + va) + ({D(q)}) * vs * sin(tu * 360 * {num(j / 48)} + va)"] for j in range(49)] for q, o in ((-0.17, 0.075), (0, 0), (0.17, 0.075))], "gilt", "vine", f"max(1, round({SPAN} / (dm * 1.0)))")])],
    dict(dm="clamp(w, h / 16, h / 4.4)", pd="pedestal == 1 ? min(h * 0.22, dm * 1.7) : 0", y0="pd + dm * 0.6", yc="h - dm * 1.1", tu="max(1, min(8, round((yc - y0) / turn_)))", am="dm * 0.11", vr="dm * 0.335", va="180", vs=f"sin(atan2({SPAN}, tu * 6.2832 * vr))", vc=f"cos(atan2({SPAN}, tu * 6.2832 * vr))"), over="dm * 0.12", **SEEN)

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
_at = lathe_line(("disc", 0.50, 0.03), ("bead", 0.51, 0.06), ("disc", 0.57, 0.035), ("bell", 0.42, 0.36, 0.10, 0.02), ("disc", 0.47, 0.03))[1]
POT = [(0.38 + 0.24 * s_(180 * k / 10) ** 0.8, _at + 0.40 * (1 - c_(180 * k / 10)) / 2) for k in range(1, 10)]
_at = lathe_line(("disc", 0.50, 0.03), ("bead", 0.51, 0.06), ("disc", 0.57, 0.035), ("bell", 0.42, 0.36, 0.10, 0.02), ("disc", 0.47, 0.03), ("pot", 0.38, 0.62, 0.40), ("disc", 0.46, 0.03), ("bell", 0.40, 0.44, 0.08, 0.02), ("disc", 0.60, 0.04))[1]
FLARE = hollow(0.52, _at, 0.80, _at + 0.16, 0.05, 4)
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
     box(D(1.36), D(0.10), D(1.36), [0, 0, 0], "body", ALL, round=0.006), box(D(1.24), D(0.40), D(1.24), [0, D(0.10), 0], "body", ALL, round=0.006), box(D(1.30), D(0.05), D(1.30), [0, D(0.45), 0], "body", MID, round=0.005), plaque(D(0.36), D(0.36), [f"{D(0.625)} * sin(i * 90)", D(0.28), f"{D(0.625)} * cos(i * 90)"], "body", "rosette", [0, "i * 90", 0], count=4),
     on("form == 0", [turned(LOW, D(0.5), "body", NEAR, around=32), turned([(0.60, 0), (0.60, 0.07), (0.50, 0.12), (0.44, 0.42), (0.55, 0.52), (0.50, 0.64)], D(0.5), "body", [1, 1], around=20),
        # the turned shaft: a repeat of bell, wheels and hollow
        lathe([["0", 0], [D(0.45), 0], [D(0.40), "us * 0.45"], [D(0.45), f"us - {D(0.24)}"], [D(0.50), f"us - {D(0.21)}"], [D(0.42), f"us - {D(0.18)}"], [D(0.42), f"us - {D(0.16)}"], [D(0.545), f"us - {D(0.13)}"], [D(0.545), f"us - {D(0.115)}"], [D(0.42), f"us - {D(0.085)}"], [D(0.42), f"us - {D(0.065)}"], [D(0.50), f"us - {D(0.035)}"], [D(0.45), "us"], ["0", "us"]], [0, "y0 + us * i", 0], "body", MID, count="nu", around=32), cyl(D(0.45), "sh", [0, "y0", 0], "body", FAR),
        # the wheel with teeth, garlands of pearls hung about each length
        box(D(0.05), D(0.035), D(0.05), [f"{D(0.555)} * sin((i % 32) * 11.25)", f"y0 + us * (floor(i / 32) + 1) - {D(0.14)}", f"{D(0.555)} * cos((i % 32) * 11.25)"], "body", NEAR, count="32 * nu", turn=[0, "(i % 32) * 11.25", 0]),
        wrap([("dm * 0.445", f"us * 0.45 - {D(0.36)}"), ("dm * 0.409", "us * 0.45"), ("dm * 0.445", f"us - {D(0.26)}")], "y0 + us * i", "body", "garlands", 3, 32, count="nu", when="beads")]),
     on("form == 1", blocks()),
     on("form == 2", [turned(LOW, D(0.5), "body", NEAR, around=32), turned([(0.60, 0), (0.50, 0.12), (0.44, 0.42), (0.50, 0.64)], D(0.5), "body", [1, 1], around=20), prism("sh", star(0.52, 16, 0.12), [0, "y0 + sh / 2", 0], "body", MID, turn=[-90, 0, 0]), cyl(D(0.49), "sh", [0, "y0", 0], "body", FAR), *[turned([*roll(0.475, -0.05, 0.05), *roll(0.50, 0.0, 0.07), *roll(0.475, 0.07, 0.05)], f"y0 + sh * {t}", "body", MID, around=32) for t in (0.28, 0.72)], prism(D(0.10), star(0.60, 32, 0.07), [0, "y0 + sh * 0.5", 0], "body", MID, turn=[-90, 0, 0])]),
     # head: rings, cushion, slab, arms
     turned(TOP_, "yt", "body", NEAR), wrap(POT, "yt", "body", "gadroons", 4, 40, out=0.012), wrap(FLARE, "yt", "body", "lotus", 5, 40, out=0.008), wrap([(0.52, 0.045), (0.52, 0.095)], "yt", "body", "beads", 8, 32), turned([(0.55, 0), (0.45, 0.16), (0.40, 0.26), (0.62, 0.46), (0.42, 0.68), (0.56, 0.78), (0.86, 0.98)], "yt", "body", [1, 2], around=16), box(D(1.5), D(0.10), D(1.5), [0, f"yt + {D(TOP_Y)}", 0], "body", ALL, round=0.006), on("arms", ARM(f"h - {D(0.5)}", "body")), box(D(1.0), D(0.02), D(1.0), [0, f"yt + {D(TOP_Y + 0.10)}", 0], "body", MID, when="!arms")],
    dict(dm="clamp(w, h / 12, h / 4.2)", yt=f"h - (arms ? {D(0.5)} : {D(0.02)}) - {D(TOP_Y + 0.10)}", y0=f"form == 1 ? {D(0.5)} : {D(0.5 + LOW_Y)}", sh="yt - y0", nu="max(1, min(12, round(sh / (dm * 0.95))))", us="sh / nu"), over="dm * 0.12", **SEEN)

# ------------------------------------------------------------------ Egypt: bundles of stems turned to stone, written over from foot to neck
field = lambda y: f"(rs_ - thin * ({y} - dm * 0.7) + dm * 0.004)"
BELL = [(0.40, 0.0), (0.385, 0.10), (0.40, 0.28), (0.45, 0.48), (0.55, 0.66), (0.70, 0.80), (0.83, 0.88), (0.86, 0.93), (0.83, 0.97), (0.30, 0.985)]
egyptian = recipe("column_egyptian", "Egyptian column", M + "halls with shafts of 0.80 to 3.50 m across and 5 to 21 m high, 4.5 to 7 diameters; the shaft is drawn in at its foot, swells and thins out upwards; five ties hold the stems under the flower, the shaft is written over in columns", ["dm * 1.73", "h", "dm * 1.73"],
    [W(0.95, 0.3, 3.5), H(5.6, 1.8, 21), choice("form", "Capitel", "Capital", "papyrus", ("papyrus", "Papiro aberto", "Open papyrus"), ("bud", "Botão de papiro", "Papyrus bud"), ("palm", "Palmeira", "Palm")), switch("carved", "Escrita gravada", "Carved writing", True), BODY("sandstone"), stuff("paint", "Folhas", "Leaves", "sandstone_light", "stone wall rock paint"), stuff("paint2", "Flor de papiro", "Papyrus flower", "sandstone_light", "stone wall rock paint", "form == 0")],
    [turned([(0.82, 0), (0.865, 0.03), (0.865, 0.17), (0.84, 0.20)], "0", "body", ALL, around=36),
     lathe([["0", D(0.19)], [D(0.40), D(0.19)], [D(0.455), D(0.30)], [D(0.49), D(0.48)], [D(0.50), D(0.70)], [f"rs_ - thin * (yl - dm * 0.7) / 2", f"(yl + {D(0.70)}) / 2"], ["rs_ - thin * (yl - dm * 0.7)", "yl - dm * 0.38"], ["rs_ - thin * (yl - dm * 0.7)", "yl + dm * 0.02"], ["0", "yl + dm * 0.02"]], [0, 0, 0], "body", MID, around=36), cyl(D(0.48), "yl", [0, 0, 0], "body", FAR, D(0.42)),
     # sheaths round the foot, two rows of them
     *[skin([[0, D(0.19), D(r_ - 0.09)], [0, D(0.30), D(r_ - 0.035)], [0, D(0.45), D(r_)], [0, D(top), D(r_ + 0.002)]], [[D(0.10), D(0.012), D(0.03)], [D(0.115), D(0.016), D(0.03)], [D(0.085), D(0.016), D(0.03)], [D(0.006), D(0.01), D(0.02)]], [0, 0, 0], "paint", NEAR, count=12, turn=[0, f"i * 30 + {ph}", 0], steps=2, around=10) for ph, top, r_ in ((0, 0.80, 0.492), (15, 0.64, 0.496))],
     # fields of writing, one over the other, sunk into the shaft
     wrap([(field("(y0_ + step_ * i + dm * 0.06)"), "y0_ + step_ * i + dm * 0.06"), (field("(y0_ + step_ * (i + 1) - dm * 0.03)"), "y0_ + step_ * (i + 1) - dm * 0.03")], "0", "body", "hieroglyphs", 2, 36, count="regs", when="carved"),
     # five ties
     *[turned(roll(0.425, 0, 0.066), f"yl - {D(0.36 - 0.07 * k)}", "body", MID, around=32) for k in range(5)],
     # an open flower of papyrus: bell, sheaths, slender stems, small open flowers at the rim
     on("form == 0", [turned(BELL, "yl", "body", ALL), wrap(BELL[:8], "yl", "paint2", "papyrus", 2, 40, out=0.006), wrap([BELL[k] for k in (0, 3, 5, 7)], "yl", "paint2", "papyrus", 2, 20, out=0.008, lv=[1, 1])]),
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
    save(classic, clustered, romanesque, twisted, indian, egyptian, branching, log, megalith)
