"""city.rides, the chair swing ("balança que gira"): a canopy with painted boards that turns on a painted column, and chairs on chains that fly out.
Made from photographs of fairground swings. Usage: python tools/families/ride_chair_swing.py"""
import math

from facade import S, wide_of
from lib import *
from parts import on

PAINT = lambda id, pt, en, d, when=None: stuff(id, pt, en, d, "paint metal", when)
R4 = lambda x: round(x, 4)
co, si = (lambda a: R4(math.cos(math.radians(a)))), (lambda a: R4(math.sin(math.radians(a))))
for letter, drawn in {"H": (0.68, [[[0, 0], [0, 1]], [[0.68, 0], [0.68, 1]], [[0, 0.52], [0.68, 0.52]]]), "Y": (0.68, [[[0, 1], [0.34, 0.46], [0.68, 1]], [[0.34, 0.46], [0.34, 0]]]), "G": (0.7, [[[0.68, 0.82], [0.5, 1], [0.2, 1], [0, 0.78], [0, 0.22], [0.2, 0], [0.5, 0], [0.7, 0.2], [0.7, 0.48], [0.42, 0.48]]])}.items():
    S.setdefault(letter, drawn)


# ------------------------------------------------------------------ rods, rows of bulbs, letters
def rod(r, path, m, at=(0, 0, 0), lv=MID, sides=4, **k):
    """A bar drawn along a path with few sides: a chain, a rail, a scroll in relief."""
    ring_ = [[co(45 + q * 360 / sides) if sides == 4 else co(q * 360 / sides), si(45 + q * 360 / sides) if sides == 4 else si(q * 360 / sides)] for q in range(sides)]
    big = 1.414 if sides == 4 else 1
    return part("tube", m, lv, at, points=[[R4(r * big * x), R4(r * big * y)] for x, y in ring_], path=path, **k)


FACE = {"up": [[0.06, 0], [0.06, 0.06], [-0.06, 0.06], [-0.06, 0]], "down": [[-0.06, 0], [-0.06, -0.06], [0.06, -0.06], [0.06, 0]], "right": [[0, -0.06], [0.06, -0.06], [0.06, 0.06], [0, 0.06]], "left": [[0, 0.06], [-0.06, 0.06], [-0.06, -0.06], [0, -0.06]]}


def bulbs(path, face, m="bulbs_warm", rows=1, lv=MID, **k):
    """A row of round lamps in their sockets, one every 12 cm, along a path. `face`: the side they look to: up, down, right or left of a path that runs level."""
    grown = [[x if abs(x) < 0.05 or face in ("right", "left") else R4(x * rows), y if abs(y) < 0.05 or face in ("up", "down") else R4(y * rows)] for x, y in FACE[face]]
    return part("tube", m, lv, (0, 0, 0), points=grown, path=path, fit=True, when="lit", **k)


def word(text, cap, at, m, r=0.075, lv=MID, **k):
    """A word in raised letters, its middle at `at`."""
    out, x = [], -(wide_of(text.replace(" ", "")) + 0.55 * text.count(" ")) / 2
    for c in text:
        if c == " ":
            x += 0.55
            continue
        out += [rod(cap * r, [[R4(cap * (x + a)), R4(cap * b), 0] for a, b in line], m, at, lv, **k) for line in S[c][1]]
        x += S[c][0] + 0.3
    return out


# ------------------------------------------------------------------ a plane that leans, and what is painted on it
def leaning(t, parts):
    """Parts drawn on an upright plane (x across, y up, z towards who looks), turned back or forward about its foot by the sum `t`; s`t` and c`t` hold its sine and cosine."""
    out = []
    for p in flat_list(parts):
        q, (x, y, z) = dict(p), p["at"]
        if p["shape"] in ("box", "cyl"):
            y = f"{y} + ({p['size'][1]}) / 2"
        up = " + ".join([f"({y}) * c{t}"] * (y != 0) + [f"({z}) * (0 - s{t})"] * (z != 0)) or 0
        fore = " + ".join([f"({y}) * s{t}"] * (y != 0) + [f"({z}) * c{t}"] * (z != 0)) or 0
        q["at"] = [x, f"{up} - ({p['size'][1]}) / 2" if p["shape"] in ("box", "cyl") else up, fore]
        q["turn"] = [t if p.get("turn", [0])[0] == 0 else f"{t} + {p['turn'][0]}", 0, 0]
        out.append(q)
    return out


def ring(many, a, r, y, parts, id=None, mid=None, **more):
    """Parts drawn once about a point of their own and set at `many` places of a circle: x runs along it, the way it turns, z outwards. k is the place, a
    its angle from the front (+z) towards +x, r its radius."""
    out = []
    for p in flat_list(parts):
        q, (x, h, z), (tx, ty, tz) = dict(p), p["at"], p.get("turn", [0, 0, 0])
        assert tz == 0, "a part that rolls about z cannot be set round a circle"
        far = f"({r} + {z})" if z != 0 else f"({r})"
        q["at"] = [f"{far} * sa" + (f" + ({x}) * ca" if x != 0 else ""), f"{y} + {h}" if h != 0 else y, f"{far} * ca" + (f" - ({x}) * sa" if x != 0 else "")]
        if mid:
            q["at"] = [f"({mid[0]}) + {q['at'][0]}", q["at"][1], f"({mid[1]}) + {q['at'][2]}"]
        q["turn"] = [tx, f"a_ + {ty}" if ty != 0 else "a_", 0]
        q["let"] = lets(k="i", **more, a_=a, sa="sin(a_)", ca="cos(a_)") + p.get("let", [])
        q["count"] = many
        if id:
            q["moves"] = id
        out.append(q)
    return out


rides_on = lambda id, *parts: [{**p, "moves": id} for p in flat_list(list(parts))]


def scaled(points, sx, sy, ox=0.0, oy=0.0):
    """Plain points as formulas: x times sx, y times sy, about (ox, oy)."""
    num = lambda c, s, o: f"{R4(c)} * {s} + {o}" if isinstance(s, str) or isinstance(o, str) else R4(c * s + o)
    return [[num(q[0], sx, ox), num(q[1], sy, oy), *q[2:]] for q in points]


def held(points, sides=20):
    """What of an outline lies in the unit circle: a painted thing does not run over the frame of its picture."""
    if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(points, points[1:] + points[:1])) < 0:
        points = points[::-1]
    rim = [(math.cos(2 * math.pi * q / sides), math.sin(2 * math.pi * q / sides)) for q in range(sides)]
    for (ax, ay), (bx, by) in zip(rim, rim[1:] + rim[:1]):
        inside, out = (lambda q: (bx - ax) * (q[1] - ay) - (by - ay) * (q[0] - ax)), []
        for p, q in zip(points, points[1:] + points[:1]):
            u, w = inside(p), inside(q)
            if u >= 0:
                out.append(p)
            if u * w < 0:
                out.append((p[0] + (q[0] - p[0]) * u / (u - w), p[1] + (q[1] - p[1]) * u / (u - w)))
        points = out
    return [q for k, q in enumerate(points) if math.dist(q, points[k - 1]) > 0.012]


oval = lambda n=20, r=1.0: [(r * math.cos(2 * math.pi * q / n), r * math.sin(2 * math.pi * q / n)) for q in range(n)]
blob = lambda x, y, r, n=9, seed=0, flat_=1.0: [(x + r * (1 + 0.16 * math.sin(q * 2.4 + seed)) * math.cos(2 * math.pi * q / n), y + flat_ * r * (1 + 0.16 * math.sin(q * 2.4 + seed)) * math.sin(2 * math.pi * q / n)) for q in range(n)]
wave = lambda y, high, bumps, seed, low=-1.2: [(-1.1, low), (1.1, low)] + [(1.1 - 2.2 * q / 12, y + high * math.sin(bumps * (1 - q / 6) + seed)) for q in range(13)]
tree = lambda x, y, r, tall: [(x - 0.04, y), (x + 0.04, y), (x + 0.03, y + tall - 1.4 * r)] + [(x + r * (1 + 0.17 * math.sin(q * 2.6)) * math.cos(math.radians(-75 + 330 * q / 10)), y + tall - r * 0.6 + r * (1 + 0.17 * math.sin(q * 2.6)) * math.sin(math.radians(-75 + 330 * q / 10))) for q in range(11)] + [(x - 0.03, y + tall - 1.4 * r)]
SCENES = [  # painted from the back to the front: (colour, outline); each fills the oval -1..1
    [("paint_sky", oval()), ("paint_peak", [(-1.1, -0.2), (1.1, -0.2), (1.1, 0.2), (0.72, 0.42), (0.4, 0.12), (0.12, 0.62), (-0.2, 0.2), (-0.62, 0.5), (-1.1, 0.0)]), ("paint_snow", [(0.12, 0.62), (-0.02, 0.43), (0.08, 0.46), (0.14, 0.38), (0.25, 0.44)]), ("paint_lake", wave(-0.14, 0.0, 0, 0)), ("paint_meadow", wave(-0.48, 0.12, 2.2, 1.0)), ("paint_wood", tree(0.54, -0.6, 0.3, 0.9)), ("paint_meadow", blob(0.47, 0.2, 0.14, 8, 1, 0.7)), ("paint_wood", tree(-0.66, -0.55, 0.2, 0.55))],
    [("paint_dusk", oval()), ("paint_snow", oval(12, 0.17)), ("paint_lake", wave(-0.06, 0.0, 0, 0)), ("paint_snow", [(-0.1, -0.26), (0.14, -0.26), (0.18, -0.2), (0.03, -0.19), (0.17, -0.15), (0.0, 0.24), (0.0, -0.19), (-0.16, -0.2)]), ("paint_sand", wave(-0.52, 0.09, 2.5, 0.3)),
     ("paint_wood", [(-0.62, -0.6), (-0.54, -0.6), (-0.42, -0.1), (-0.36, 0.28), (-0.12, 0.12), (-0.02, 0.24), (-0.16, 0.34), (0.02, 0.44), (-0.14, 0.54), (-0.3, 0.42), (-0.36, 0.66), (-0.52, 0.58), (-0.46, 0.42), (-0.68, 0.46), (-0.74, 0.3), (-0.56, 0.32), (-0.64, 0.12), (-0.5, 0.14), (-0.42, 0.22), (-0.48, -0.08)]), ("paint_wood", blob(0.7, -0.4, 0.22, 9, 1, 0.7))],
    [("paint_sky", oval()), ("paint_snow", blob(-0.35, 0.5, 0.19, 10, 1, 0.5)), ("paint_wood", wave(0.06, 0.1, 4.4, 2)), ("paint_meadow", wave(-0.2, 0.1, 2.0, 2.4)), ("paint_ivory", [(-0.5, -0.36), (-0.18, -0.36), (-0.18, -0.02), (-0.5, -0.02)]), ("enamel_red", [(-0.56, -0.02), (-0.12, -0.02), (-0.34, 0.2)]), ("paint_wood", tree(0.5, -0.5, 0.27, 0.8)), ("paint_meadow", blob(0.44, 0.22, 0.12, 8, 1, 0.7))],
]


def picture(scene, sx, sy, oy, lift, when, lv=NEAR):
    """A scene in relief: each colour a thin plate over the one behind."""
    return [prism(0.008, scaled(held(list(line)), sx, sy, 0, oy), [0, 0, R4(lift + 0.004 * q)], m, MID if q in (0, len(scene) // 2) else lv, when=when) for q, (m, line) in enumerate(scene)]


def curl(x, y, heading, way, size, turns=0.9, steps=5):
    """A line that arrives at (x, y) going `heading` and rolls itself up: the points of the roll, from the outside in."""
    cx, cy, first = x - way * size * math.sin(math.radians(heading)), y + way * size * math.cos(math.radians(heading)), heading - 90 * way
    return [(cx + size * (1 - 0.72 * q / steps) * math.cos(math.radians(first + way * 360 * turns * q / steps)), cy + size * (1 - 0.72 * q / steps) * math.sin(math.radians(first + way * 360 * turns * q / steps))) for q in range(steps + 1)]


def leafwork(way, start, stem, end, size, wide=0.055):
    """Gilt scrollwork carved from one plate: a stem through the points of `stem` that rolls up at both ends and swells and thins like a leaf. Outline (x, y)."""
    aim = lambda p, q: math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
    middle = [start] + stem + [end]
    path = curl(*start, aim(middle[1], start), way, size)[::-1] + stem + curl(*end, aim(middle[-2], end), -way, size)
    n, left, right = len(path), [], []
    for k, (x, y) in enumerate(path):
        (ax, ay), (bx, by) = path[max(k - 1, 0)], path[min(k + 1, n - 1)]
        l, u = math.hypot(bx - ax, by - ay) or 1, k / (n - 1)
        half = wide / 2 * (0.42 + 0.58 * math.sin(math.pi * u)) * (1.45 if 5 < k < n - 6 and k % 3 == 1 else 0.9)
        nx, ny = (ay - by) / l * half, (bx - ax) / l * half
        left.append((x + nx, y + ny))
        right.append((x - nx, y - ny))
    out = right + left[::-1]
    return out if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(out, out[1:] + out[:1])) > 0 else out[::-1]


def flowers(x, y, size, sx, sy, oy, lift, lv=NEAR, seed="k"):
    """A bunch: leaves behind, a round of blooms, their hearts."""
    round_ = lambda shape, many, turn_: [(x + size * q_ * co(turn_ + 360 * (n_ + u) / many), y + size * q_ * si(turn_ + 360 * (n_ + u) / many)) for n_ in range(many) for u, q_ in shape]
    out = [prism(0.008, scaled(round_(((0, 0.35), (0.3, 0.86), (0.5, 1.18)), 4, 10), sx, sy, 0, oy), [0, 0, lift], "paint_wood", lv)]
    out += [prism(0.01, scaled(round_(((0, 0.4), (0.25, 0.72), (0.5, 0.8), (0.75, 0.72)), 5, 0), sx, sy, 0, oy), [0, 0, R4(lift + 0.006)], ["paint_petal", "enamel_yellow", "paint_ivory"], lv, pick=seed), prism(0.012, scaled(round_(((0, 0.24),), 8, 0), sx, sy, 0, oy), [0, 0, R4(lift + 0.012)], ["enamel_yellow", "enamel_red", "enamel_orange"], lv, pick=seed)]
    return out


def framed(sx, sy, oy, lift, m="fair_gold", lv=MID, r=0.03, n=20):
    """The oval gold frame of a picture."""
    pts = scaled(oval(n), sx, sy, 0, oy)
    return rod(r, [[*q, 0] for q in pts + pts[:1]], m, [0, 0, lift], lv, 3)


def circle(r, y, face="right", m="bulbs_warm", n=36, rows=1, lv=MID, turn_=0, **k):
    """A ring of bulbs, or of any outline, about the axis."""
    return bulbs([[f"({r}) * {si(turn_ + q * 360 / n)}", y, f"({r}) * {co(turn_ + q * 360 / n)}"] for q in range(n)] + [[f"({r}) * {si(turn_)}", y, f"({r}) * {co(turn_)}"]], face, m, rows, lv, **k)


eight = lambda r, first=22.5: [[f"({r}) * {co(first + q * 45)}", f"({r}) * {si(first + q * 45)}"] for q in range(8)]
C8 = 1.0824  # from the middle of a side of the octagon to its corner
drum = lambda r, y, tall, m, lv=MID: prism(tall, eight(f"({r}) * {C8}"), [0, f"{y} + ({tall}) / 2", 0], m, lv, turn=[-90, 0, 0])
bay = lambda parts, r, y, half=False, id="spin": ring("ns", f"(k + {0.5 if half else 0}) * 360 / ns", r, y, parts, id)

# ------------------------------------------------------------------ the rounding boards
LOBES = [(0.455, 0.98), (0.44, 1.05), (0.4, 1.08), (0.345, 1.06), (0.31, 1.14), (0.22, 1.12), (0.18, 1.2), (0.115, 1.18), (0.095, 1.28), (0.055, 1.35)]
LOBES = [(x, R4(y * 1.17)) for x, y in LOBES]
LOBES += [(0.0, 1.62)] + [(-x, y) for x, y in LOBES[::-1]]
SCROLL = [leafwork(1, (0.42, 1.2), [(0.55, 1.19), (0.68, 1.16), (0.8, 1.08), (0.9, 0.97), (0.97, 0.84), (1.0, 0.7), (1.005, 0.56), (0.98, 0.42), (0.92, 0.29), (0.82, 0.18), (0.7, 0.12)], (0.57, 0.1), 0.085, 0.062)]


def board(grow, m, lift, lv, plain=False):
    """One board with its crest cut in lobes; `grow`: how far it stands out behind the one before it."""
    line_ = [q for k, q in enumerate(LOBES) if (k in (0, 9, 18) if plain else k % 2 == 0 or lv == NEAR)]
    rows = [[f"{x} * bw + {R4(grow * (1 if x > 0 else -1 if x < 0 else 0))}", R4(y + grow)] for x, y in line_]
    return prism(0.05, [[f"-0.455 * bw - {grow}", -grow], [f"0.455 * bw + {grow}", -grow], *rows], [0, 0, lift], m, lv)


UX = "bw / 2.35"
boards = leaning("bt", [
    board(0.035, "fair_gold", 0, NEAR), board(0.0, "pa", 0.022, NEAR), board(0.02, "pa", 0.01, [1, 1]), board(0.02, "pa", 0.01, FAR, True), *[picture(s, "bw * 0.315", 0.43, 0.65, 0.05, f"k % 3 == {q}") for q, s in enumerate(SCENES)],
    framed("bw * 0.325", 0.445, 0.65, 0.075, r=0.036, n=24, lv=NEAR), prism(0.03, scaled(oval(16), "bw * 0.345", 0.475, 0, 0.65), [0, 0, 0.035], "fair_gold", [1, 1]), *[prism(0.035, scaled([(way * x, y) for x, y in line_[::way]], UX, 1), [0, 0, 0.062], "fair_gold", NEAR) for line_ in SCROLL for way in (1, -1)],
    prism(0.04, scaled([(0, 0)] + [(q_ * co(a), q_ * si(a)) for a, q_ in [(10 + 160 * q / 12, 0.24 if q % 2 == 0 else 0.17) for q in range(13)]], UX, 1, 0, 1.28), [0, 0, 0.07], "fair_gold", NEAR),
    prism(0.08, [["-0.5 * bw", -0.12], ["0.5 * bw", -0.12], ["0.5 * bw", 0.03], ["-0.5 * bw", 0.03]], [0, 0, 0.03], "pb", ALL), bulbs([["-0.5 * bw", -0.045, 0.06], ["0.5 * bw", -0.045, 0.06]], "right")])
posts = leaning("bt", [
    prism(0.14, [[-0.17, -0.14], [0.17, -0.14], [0.17, 1.3], [0.1, 1.38], [-0.1, 1.38], [-0.17, 1.3]], [0, 0, 0.03], "pb", MID), bulbs([[0, -0.12, 0.06], [0, 1.26, 0.06]], "up", rows=2),
    prism(0.12, [[R4(0.16 * co(24 * q)), R4(0.16 * si(24 * q))] for q in range(15)], [0, 1.43, 0.05], "fair_gold", NEAR), prism(0.03, [[R4((0.11 if q % 2 == 0 else 0.047) * co(90 + 36 * q)), R4((0.11 if q % 2 == 0 else 0.047) * si(90 + 36 * q))] for q in range(10)], [0, 1.43, 0.12], "pb", NEAR)])

# ------------------------------------------------------------------ the painted ceiling and its ribs of lamps
fan = lambda r0, r1, long, less, grow=0.0: [[f"0 - ({r0} * tn - {less})", grow], [f"{r0} * tn - {less}", grow], [f"{r1} * tn - {less}", f"{long} - {grow}"], [f"0 - ({r1} * tn - {less})", f"{long} - {grow}"]]
line = lambda pts, z, r=0.013: rod(r, [[*q, 0] for q in pts + pts[:1]], "fair_gold", [0, 0, z], NEAR, 3)
OY, SY = "(lb - 1.26)", "(la * 0.6)"


def field(r0, r1, long, mid):
    """One field of the ceiling: its scrolls are printed on it, one ornament to the metre, with the middle of one under the picture at height `mid`."""
    return prism(0.03, [[f"0.5 - {r0} * tn", f"0.5 - {mid}"], [f"0.5 + {r0} * tn", f"0.5 - {mid}"], [f"0.5 + {r1} * tn", f"0.5 + {long} - {mid}"], [f"0.5 - {r1} * tn", f"0.5 + {long} - {mid}"]], [-0.5, f"{mid} - 0.5", 0], "pc", ALL, fit=True)


line = lambda pts, z, r=0.013: rod(r, [[*q, 0] for q in pts + pts[:1]], "fair_gold", [0, 0, z], NEAR, 3)
short = leaning("ta", [field("rh", "rm", "la", SY), prism(0.02, scaled(oval(16), 0.27, 0.32, 0, SY), [0, 0, 0.012], "fair_gold", NEAR), prism(0.012, scaled(oval(14), 0.23, 0.28, 0, SY), [0, 0, 0.022], ["paint_ivory", "paint_sky"], NEAR, pick="k"), flowers(0, 0, 0.74, 0.24, 0.29, SY, 0.03, seed="k + 1")[:2]])
long_ = leaning("tb", [field("rm", "rb", "lb", OY), prism(0.012, scaled(oval(16), 0.5, 0.4, 0, OY), [0, 0, 0.02], ["paint_ivory", "paint_sky"], MID, pick="k"), framed(0.51, 0.41, OY, 0.035, r=0.03, lv=NEAR), flowers(0, 0, 0.82, 0.42, 0.36, OY, 0.03)])
WAVE = [("rh", "rm", "yh", "ym", u, o) for u, o in ((0, 0.05), (0.35, 0.13), (0.7, 0.13))] + [("rm", "rb", "ym", "yb", u, o) for u, o in ((0.04, 0.08), (0.24, 0.13), (0.45, 0.2), (0.72, 0.13), (0.985, 0.07))]
RIB = [[0, f"{y0} + ({y1} - {y0}) * {u} - {o}", f"({r0} + ({r1} - {r0}) * {u}) * cf"] for r0, r1, y0, y1, u, o in WAVE]
ribs = [part("tube", "pb", MID, (0, 0, 0), points=[[-0.11, -0.03], [0.11, -0.03], [0.11, 0.2], [-0.11, 0.2]], path=RIB), bulbs(RIB, "down")]


# ------------------------------------------------------------------ the column
E8 = lambda parts, r, y, half=False: ring(8, f"(k + {0.5 if half else 0}) * 45", r, y, parts)


def tier(r, y, tall, colours):
    """Eight sides of the column: an arched field with a lattice over it, a gold line round it, bulbs up every edge."""
    wide, top = R4(r * 0.4142 - 0.15), f"({tall}) - 0.24"
    arch_ = [[-wide, 0.1], [wide, 0.1], [wide, top, 0, 0.1], [-wide, top]]
    zig = lambda way: [[way * wide * (1 if q % 2 == 0 else -1), f"0.1 + ({top} - 0.1) * {q / 4:.4f}", 0] for q in range(5)]
    return [drum(r, y, tall, "pa", ALL), E8([prism(0.02, arch_, [0, 0, 0.006], colours, MID, pick="k"), rod(0.018, [[-wide, 0.1, 0], [wide, 0.1, 0], [wide, top, 0], [wide * 0.6, f"{top} + 0.075", 0], [0, f"{top} + 0.105", 0], [-wide * 0.6, f"{top} + 0.075", 0], [-wide, top, 0], [-wide, 0.1, 0]], "fair_gold", [0, 0, 0.018], NEAR), rod(0.01, zig(1) + zig(-1)[::-1], "fair_gold", [0, 0, 0.022], NEAR, 3)], r, y),
            E8([bulbs([[0, 0.04, 0], [0, f"({tall}) - 0.02", 0]], "up")], r * C8, y, True)]


skirt = leaning("bs", [prism(0.04, [[-0.75, 0.02], [0.75, 0.02], [0.555, 1.06], [-0.555, 1.06]], [0, 0, 0], "pa", ALL), prism(0.016, [[-0.1, 0.09], [1.1, 0.09], [0.95, 0.91], [0.05, 0.91]], [-0.5, 0.04, 0.022], "pc", MID, fit=True), line([[-0.6, 0.13], [0.6, 0.13], [0.45, 0.95], [-0.45, 0.95]], 0.035, 0.018),
                         prism(0.012, scaled(oval(), 0.29, 0.29, 0, 0.54), [0, 0, 0.036], ["paint_ivory", "paint_sky"], NEAR, pick="k"), prism(0.02, scaled(oval(16), 0.33, 0.33, 0, 0.54), [0, 0, 0.028], "fair_gold", NEAR), flowers(0, 0, 0.8, 0.28, 0.28, 0.54, 0.045)[:2]])


# ------------------------------------------------------------------ the cabin at its foot, with whoever runs it
cabin = [
    drum(1.72, "dk", 0.12, "pb", ALL), drum(0.5, "dk", 2.2, "pa"), E8([box(0.16, 2.16, 0.16, [0, 0, 0], "pb", ALL, hide="top bottom")], 1.62 * C8, "dk", True),
    E8([box(1.24, 0.86, 0.05, [0, 0.1, 0], "pa", MID, when="k != 4"), prism(0.02, [[0, 0.15], [1, 0.15], [1, 0.85], [0, 0.85]], [-0.5, 0.03, 0.032], "pc", NEAR, when="k != 4", fit=True), box(1.3, 0.05, 0.2, [0, 0.96, 0], "fair_gold", NEAR, when="k != 4"), box(1.24, 0.86, 0.012, [0, 1.0, 0], "glass", MID, when="k != 4", hide="top bottom left right"), box(1.34, 0.34, 0.08, [0, 1.86, 0], "pb", ALL)], 1.66, "dk"),
    # the door at the back, the desk with its lever and buttons behind the front window
    ring(1, "180", 1.66, "dk", [box(0.2, 1.8, 0.05, [-0.54, 0.08, 0], "pa", MID), box(0.2, 1.8, 0.05, [0.54, 0.08, 0], "pa", MID), box(0.84, 1.76, 0.05, [0, 0.1, 0], "metal", MID, round=0.006), box(0.56, 0.7, 0.012, [0, 1.02, 0.026], "glass_smoke", NEAR), box(0.03, 0.16, 0.05, [0.32, 0.95, 0.045], "chrome", NEAR)]),
    box(1.2, 0.04, 0.42, [0, "dk + 0.88", 1.36], "oak_natural", NEAR), box(0.62, 0.12, 0.3, [0, "dk + 0.92", 1.36], "graphite", NEAR, taper=0.8), *[cyl(0.024, 0.02, [R4(-0.21 + 0.14 * q), "dk + 1.035", 1.38], m, NEAR) for q, m in enumerate(("signal_green", "signal_amber", "signal_red"))], rod(0.012, [[0.24, "dk + 1.0", 1.34], [0.24, "dk + 1.22", 1.4]], "chrome", lv=NEAR), ball(0.03, [0.24, "dk + 1.23", 1.4], "enamel_red", NEAR),
    E8([bulbs([[-0.68, 2.12, 0.04], [0.68, 2.12, 0.04]], "right")], 1.7, "dk"), word("FLYING CHAIRS", 0.105, [0, "dk + 1.95", 1.715], "paint_ivory", r=0.085, lv=NEAR)]

# ------------------------------------------------------------------ the roof
roof = [
    *[lathe([["rb + 0.12", "yb + 0.78"], [0.95, "yb + 1.36"]], [0, 0, 0], ["pa", "pb"], lv, count=many, pick="i", sweep=f"360 / ({many})", turn=[0, f"i * 360 / ({many})", 0]) for lv, many in ((ALL, "ns"),)], lathe([[0.3, "yb + 0.6"], ["rb", "yb + 0.72"]], [0, 0, 0], "pa", NEAR),
    drum(0.86, "yb + 1.28", 0.5, "pb", ALL), *[p for p in ring(8, "k * 45", 0.87, "yb + 1.28", [prism(0.02, scaled(oval(14), 0.22, 0.15, 0, 0.28), [0, 0, 0], "fair_gold", NEAR)])], circle(0.93, "yb + 1.82", n=24), lathe([[0.98, "yb + 1.74"], [1.0, "yb + 1.88"], [0.7, "yb + 1.98"], [0.42, "yb + 2.12"], [0.2, "yb + 2.3"], [0.08, "yb + 2.36"], [0, "yb + 2.37"]], [0, 0, 0], "pc", ALL),
    lathe([[0.1, "yb + 2.34"], [0.05, "yb + 2.4"], [0.11, "yb + 2.47"], [0.13, "yb + 2.53"], [0.1, "yb + 2.6"], [0.03, "yb + 2.65"], [0.02, "yb + 2.86"], [0, "yb + 2.88"]], [0, 0, 0], "fair_gold", MID)]
collar = [
    lathe([[1.24, "yh - 0.52"], [1.5, "yh - 0.42"], [1.65, "yh - 0.18"], ["rh + 0.05", "yh + 0.05"]], [0, 0, 0], "pb", MID), lathe([[1.2, "yh - 0.56"], [1.3, "yh - 0.58"], [1.31, "yh - 0.5"], [1.22, "yh - 0.48"]], [0, 0, 0], "fair_gold", NEAR), circle("rh + 0.13", "yh + 0.0", n=32),
    ring(8, "k * 45", 1.62, "yh - 0.24", flowers(0, 0, 0.19, 1, 1, 0, 0.02)[1:2])]

# ------------------------------------------------------------------ the chairs on their chains
CA, CR = (lambda k: f"({k} < 2 * ns ? {k} * 360 / ns : ({k} - 2 * ns) * 720 / ns)"), (lambda k: f"({k} < ns ? r1 : {k} < 2 * ns ? r1 - 1.3 : r1 - 2.6)")
CEIL = lambda r: f"({r} > rm ? ym + (yb - ym) * ({r} - rm) / (rb - rm) : yh + (ym - yh) * ({r} - rh) / (rm - rh)) - 0.04"
LOOP = [(-0.32, 0.4), (-0.25, 0.03), (-0.19, -0.02), (0.22, -0.02), (0.29, 0.03), (0.305, 0.27), (0.25, 0.33)]
UP = "(hg - 0.94)"  # from the arm rail to the spreader bar


def slotted(wide, tall, rows, at, tilt, m):
    """A strap seat or back: a rounded panel with open slots, its face to the front."""
    a, step_ = wide / 2, (tall - 0.05) / rows
    slots = [[[0.035 - a, R4(0.04 + step_ * q)], [a - 0.035, R4(0.04 + step_ * q)], [a - 0.035, R4(0.02 + step_ * (q + 1))], [0.035 - a, R4(0.02 + step_ * (q + 1))]] for q in range(1, rows)]
    return prism(0.016, [[0.03 - a, 0], [a - 0.03, 0], [a, 0.03], [a, tall - 0.05], [a - 0.05, tall], [0.05 - a, tall], [-a, tall - 0.05], [-a, 0.03]], at, m, NEAR, turn=[tilt, 90, 0], holes=slots)


SIDE = lambda z: [[x, y, z] for x, y in LOOP + LOOP[:1]]
hoses = [[f"0.27 * (1 - 1.15 / {UP})", 1.49], [0.27, 0.36]]
chair = [
    rod(0.018, [[0, "hg", 0], [0, "hg - 0.56", 0]], "steel", lv=NEAR, sides=3), *[rod(0.0095, [[x, y, -0.275], [0, "hg - 0.6", -0.275], [0, "hg - 0.56", -0.25], [0, "hg - 0.56", 0.25], [0, "hg - 0.6", 0.275], [x, y, 0.275]], "steel", lv=lv, sides=3) for x, y, lv in ((0.27, 0.34, MID), (-0.27, 0.41, NEAR))],
    rod(0.02, [[*hoses[0], -0.275], [*hoses[1], -0.275], [*hoses[1], 0.275], [*hoses[0], 0.275]], "enamel_yellow", sides=3), rod(0.014, SIDE(-0.262) + [[-0.36, 0.58, -0.2], [-0.37, 0.61, -0.15], [-0.37, 0.61, 0.15], [-0.36, 0.58, 0.2]] + SIDE(0.262), "chrome", lv=NEAR, sides=3),
    slotted(0.47, 0.46, 2, [-0.215, 0.012, 0], 90, "seat"), slotted(0.44, 0.52, 3, [-0.235, 0.03, 0], -14.5, "seat"), prism(0.48, [[-0.26, -0.02], [0.26, -0.02], [-0.2, 0.05], [-0.36, 0.56]], [0, 0, 0], "seat", [1, 1]), prism(0.5, [[-0.3, 0], [0.3, 0], [-0.36, 0.56]], [0, 0, 0], "seat", FAR), rod(0.03, [[0, "hg", 0], [0, 0.4, 0]], "steel", lv=FAR, sides=3), rod(0.008, [[0.272, 0.35, 0], [0.285, 0.15, 0], [0.25, -0.01, 0]], "steel", lv=NEAR, sides=3)]
chairs = ring("nc", CA("k"), "rk", "seat_y", chair, "fly", rk=CR("k"), hg=f"{CEIL('rk')} - seat_y")

# ------------------------------------------------------------------ deck, fence, gates, the way in
WAY_OUT = -45


def rails(wide, bars, lv, m="pb"):
    """A fence panel cut out of one plate: a frame and upright bars with air between them."""
    gap = [[(q + 0.17) / bars, (q + 0.83) / bars] for q in range(bars)]
    x = lambda u: f"{wide} * {R4(u - 0.5)}"
    return prism(0.03, [[x(0), 0.1], [x(1), 0.1], [x(1), 0.98], [x(0), 0.98]], [0, 0, 0], m, lv, holes=[[[x(a), 0.17], [x(b), 0.17], [x(b), 0.84], [x(a), 0.84]] for a, b in gap])


def fences():
    out = []
    for first, span, many in (("gin", f"(360 + ({WAY_OUT}) - gout - gin)", 17), (f"({WAY_OUT} + gout)", f"(0 - gin - ({WAY_OUT}) - gout)", 2)):
        node, half = (lambda q: f"{first} + {span} * ({q}) / {many}"), f"{span} / {2 * many}"
        out += [ring(many + 1, node("k"), "rf", "dk", [rod(0.035, [[0, 0, 0], [0, 1.08, 0]], "metal", lv=NEAR, sides=6)]),
                ring(many, node("(k + 0.5)"), f"rf * cos({half})", "dk", [rails(f"(2 * rf * sin({half}) - 0.1)", 6, NEAR), rails(f"(2 * rf * sin({half}) - 0.1)", 3, [1, 1]), rod(0.028, [[f"0 - rf * sin({half}) + 0.03", 1.0, 0], [f"rf * sin({half}) - 0.03", 1.0, 0]], "metal", lv=NEAR)]),
                lathe([["rf + 0.02", "dk + 0.1"], ["rf + 0.02", "dk + 1.0"]], [0, 0, 0], "pb", FAR, sweep=span, turn=[0, f"{first} - 90", 0]) if many > 3 else []]
    leaf = [rails("1.12", 7, MID, "pa"), rod(0.026, [[-0.56, 1.0, 0], [0.56, 1.0, 0]], "metal")]
    for k, (x, z, yaw, way) in enumerate(GATES):
        out += rides_on(f"gate{k}", ring(1, yaw, 0, "dk", [{**p, "at": [f"{way} * 0.6", p["at"][1], p["at"][2]]} for p in leaf], mid=(x, z)))
    return on("fence", out)


GATES = [("0 - 1.25", "rf * cos(gin)", "0", 1), ("1.25", "rf * cos(gin)", "0", -1), (f"rf * sin({WAY_OUT} - gout)", f"rf * cos({WAY_OUT} - gout)", str(WAY_OUT), 1)]
deck = [
    lathe([["rf + 0.16", 0], ["rf + 0.16", "dk - 0.03"], ["rf + 0.13", "dk"], ["rf + 0.02", "dk"]], [0, 0, 0], "pb", NEAR), cyl("rf + 0.15", "dk - 0.002", [0, 0, 0], "tread_bright", ALL), circle("rf + 0.17", "dk - 0.11", n=40, lv=NEAR),
    ring("ns / 2", "(k + 0.5) * 720 / ns", 0, "dk - 0.002", [box(0.02, 0.006, "rf - 1.75", [0, 0, "(rf + 1.75) / 2"], "graphite", NEAR, hide="bottom")]), lathe([["rf * 0.58 + 0.012", "dk + 0.003"], ["rf * 0.58 - 0.012", "dk + 0.003"]], [0, 0, 0], "graphite", NEAR),
    box(2.7, "dk / 2", 0.62, [0, 0, "rf + 0.15"], "tread_bright", MID, hide="bottom", round=0.006), box(2.7, 0.012, 0.05, [0, "i == 0 ? dk / 2 - 0.004 : dk - 0.006", "i == 0 ? rf + 0.43 : rf + 0.1"], "safety_yellow", NEAR, count=2, hide="bottom"),
    ring(1, WAY_OUT, "rf + 0.1", 0, [prism(1.36, [[0, 0], ["dk * 8", 0], ["dk * 8", 0.01], [0, "dk - 0.004"]], [0, 0, 0], "tread_bright", MID, turn=[0, -90, 0]), *[prism(0.05, [[0, 0], ["dk * 8", 0], ["dk * 8", 0.05], [0, "dk + 0.04"]], [x, 0, 0], "pb", MID, turn=[0, -90, 0]) for x in (-0.7, 0.7)],
                                   *[rod(0.022, [[x, "dk", 0.05], [x, "dk + 0.95", 0.05], [x, 0.96, "dk * 8 - 0.05"], [x, 0.02, "dk * 8 - 0.05"]], "metal") for x in (-0.7, 0.7)]])]
HEAD = [(-1.75, 0.3), (-1.45, 0.55), (-1.05, 0.7), (-0.75, 0.96), (-0.38, 1.12), (0, 1.17), (0.38, 1.12), (0.75, 0.96), (1.05, 0.7), (1.45, 0.55), (1.75, 0.3)]
gate_sign = ring(1, "0", "rf * cos(gin)", "dk", [
    *[q for x in (-1.42, 1.42) for q in (cyl(0.17, 0.3, [x, 0, 0], "pb", MID), cyl(0.085, 2.5, [x, 0.3, 0], "pa", MID), lathe([[0.085, 0], [0.14, 0.05], [0.16, 0.14], [0.1, 0.18]], [x, 2.6, 0], "fair_gold", NEAR), lathe([[0.13, 0.05], [0.14, 0.15], [0.08, 0.24], [0, 0.26]], [x, 2.76, 0], "opal_glass", NEAR))],
    prism(0.1, [[-1.75, -0.12], [1.75, -0.12], *[[x, y] for x, y in HEAD[::-1]]], [0, 2.72, 0], "fair_gold", ALL), prism(0.05, [[-1.69, -0.06], [1.69, -0.06], *[[x * 0.965, y - 0.055] for x, y in HEAD[::-1]]], [0, 2.72, 0.05], "pc", MID), prism(0.05, [[-1.69, -0.06], [1.69, -0.06], *[[x * 0.965, y - 0.055] for x, y in HEAD[::-1]]], [0, 2.72, -0.05], "pc", MID),
    bulbs([[R4(x * 0.93), R4(2.72 + y - 0.13), 0.04] for x, y in HEAD], "right"), bulbs([[-1.62, 2.74, 0.04], [1.62, 2.74, 0.04]], "right"), word("FLYING", 0.31, [0, 3.22, 0.085], "paint_ivory"), word("CHAIRS", 0.31, [0, 2.8, 0.085], "paint_ivory")])

swing = recipe("chair_swing", "Flying chairs", "Medidas de mercado: balanço giratório de correntes para 40 a 56 pessoas, 18 a 20 m de diâmetro parado e 21 a 22 m com as cadeiras no ar, 9 a 10 m de altura, coroa de 11 a 13 m, cadeira de 50 cm a 55 cm do piso em quatro correntes, uma volta em 6 a 7 s", ["w", "h", "w"],
    [length("w", "Diâmetro com a grade", "Diameter with its fence", 21, 17, 26, "r"), length("h", "Altura", "Height", 9.8, 8.8, 12, "y"), count("rows", "Fileiras de cadeiras", "Rings of chairs", 3, 1, 3), PAINT("pa", "Painéis e coluna", "Boards and column", "enamel_cream"), PAINT("pb", "Nervuras e colar", "Ribs and collar", "enamel_red"), PAINT("pc", "Fundo das pinturas", "Ground of the paintings", "panel_scroll_blue"), stuff("seat", "Assentos", "Seats", "enamel_orange", "paint plastic"), PAINT("metal", "Grade", "Fence rails", "lacquer_white"), switch("lit", "Lâmpadas", "Bulbs", True), switch("fence", "Grade em volta", "Fence round it", True)],
    [deck, fences(), gate_sign, cabin, ring(8, "k * 45", 1.87, "dk + 2.2", skirt), E8([bulbs([[0, 0.02, 0.0], [0, 0.93, -0.535]], "up")], 1.87 * C8, "dk + 2.2", True), E8([bulbs([[-0.77, 0.0, 0.0], [0.77, 0.0, 0.0]], "right", rows=2)], 1.86, "dk + 2.2"),
     tier(1.26, "y1", "tc", ["enamel_pink", "enamel_turquoise"]), tier(1.16, "y1 + tc", "tc", ["enamel_turquoise", "enamel_pink"]), drum(1.31, "y1 + tc - 0.05", 0.1, "pb", ALL), drum(1.36, "y1 - 0.05", 0.12, "fair_gold", MID),
     rides_on("spin", collar, roof), bay(boards, "rb", "yb"), bay(posts, "rb * cf", "yb", True), bay(short, "rh", "yh"), bay(long_, "rm", "ym"), bay(ribs, 0, 0, True), bay([box("2 * rm * tn", 0.12, 0.1, [0, -0.07, 0], "pb", MID, hide="top left right")], "rm", "ym"), chairs],
    dict(rf="w / 2 - 0.8", dk="0.3", rb="rf * 0.6", ns="clamp(2 * round(rb * 1.2), 12, 16)", cf="1 / cos(180 / ns)", tn="tan(180 / ns)", bw="2 * rb * tn", yb="h - 2.88", yh="yb - 0.8", rh="1.55", rm="rh + (rb - rh) * 0.33", ym="yb - 0.36", la="sqrt((ym - yh) * (ym - yh) + (rm - rh) * (rm - rh))", lb="sqrt((yb - ym) * (yb - ym) + (rb - rm) * (rb - rm))",
         ta="90 - atan2(ym - yh, rm - rh)", sta="sin(ta)", cta="cos(ta)", tb="90 - atan2(yb - ym, rb - rm)", stb="sin(tb)", ctb="cos(tb)", bt="13", sbt="sin(bt)", cbt="cos(bt)", bs="-29.9", sbs="sin(bs)", cbs="cos(bs)",
         y1="dk + 2.2 + 0.93", tc="(yh - 0.5 - y1) / 2", seat_y="dk + 0.52", r1="rb - 0.62", rows_="min(rows, r1 > 5 ? 3 : 2)", nc="rows_ == 3 ? 2.5 * ns : rows_ * ns", long_="yb - 0.1 - seat_y", away="rf - 1.45 - r1", tilt_="clamp(atan2(away, sqrt(max(long_ * long_ - away * away, 0.5))), 15, 44)", gin="atan2(1.25, sqrt(rf * rf - 1.5625))", gout="2 * atan2(0.325, rf)"),
    over=0.12, loose=True, clear=dict(front=2),
    moving=[dict(id="spin", name=two("Girar", "Turn"), kind="hinge", axis=[0, 1, 0], at=[0, 0, 0], open=360, seconds=6.5, loop=True), dict(id="fly", **{"with": "spin"}, name=two("Cadeiras voando", "Chairs flying out"), kind="hinge", each="nc", axis=[f"cos({CA('i')})", 0, f"0 - sin({CA('i')})"], at=[f"{CR('i')} * sin({CA('i')})", CEIL(CR("i")), f"{CR('i')} * cos({CA('i')})"], open="0 - tilt_", seconds=6, on="spin"),
            *[dict(id=f"gate{k}", name=two(*(("Entrada, folha esquerda", "Way in, left leaf"), ("Entrada, folha direita", "Way in, right leaf"), ("Saída", "Way out"))[k]), kind="hinge", axis=[0, 1, 0], at=[x, 0, z], open=-88 * way, seconds=1.2, when="fence") for k, (x, z, _, way) in enumerate(GATES)]],
    lights=[dict(moves="spin", at=["rb * 0.62 * sin(i * 90 + 11)", "yb - 1.5", "rb * 0.62 * cos(i * 90 + 11)"], count=4, lumens=2600, kelvin=3000, when="lit"), dict(moves="spin", at=["(rb + 2.2) * sin(i * 90 + 30)", "yb - 0.1", "(rb + 2.2) * cos(i * 90 + 30)"], count=4, lumens=2200, kelvin=3000, when="lit"), dict(at=[0, "dk + 1.8", 1.0], lumens=700, kelvin=3200, when="lit"), dict(at=[0, "dk + 3.4", "rf + 1.6"], lumens=1200, kelvin=3000, when="lit")],
    anchors=[anchor("ride", "sit", [f"{CR('i')} * sin({CA('i')})", "seat_y", f"{CR('i')} * cos({CA('i')})"], f"{CA('i')} + 90", count="nc"), anchor("way_in", "stand", [0, "dk", "rf - 1"], 180), anchor("operator", "hand", [0, "dk + 1.05", 1.3], 0)],
    facts=[fact("seats", "Lugares", "Seats", "nc"), fact("flown", "Diâmetro com as cadeiras no ar", "Diameter with the chairs in the air", "2 * (r1 + long_ * sin(tilt_) + 0.35)", "m"), fact("height", "Altura", "Height", "h", "m")])

if __name__ == "__main__":
    save(swing)
