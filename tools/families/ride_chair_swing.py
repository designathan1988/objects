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


def word(text, cap, at, m, r=0.075, lv=MID, sides=4, **k):
    """A word in raised letters, its middle at `at`."""
    out, x = [], -(wide_of(text.replace(" ", "")) + 0.55 * text.count(" ")) / 2
    for c in text:
        if c == " ":
            x += 0.55
            continue
        out += [rod(cap * r, [[R4(cap * (x + a)), R4(cap * b), 0] for a, b in line], m, at, lv, sides, **k) for line in S[c][1]]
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


oval = lambda n=20, r=1.0: [(r * math.cos(2 * math.pi * q / n), r * math.sin(2 * math.pi * q / n)) for q in range(n)]


PAINTINGS = ["lake", "sunset", "meadow"]  # those of the ceiling are painted lighter: they hang in the shade


def picture(sx, sy, oy, lift, pick, lv=MID, of="board"):
    """A landscape behind an oval opening sx by sy (half across, half up): the whole of it on one leaf."""
    return part("card", [f"{of}_{q}" for q in PAINTINGS], lv, (0, f"{oy} - {R4(sy + 0.01)}", lift), size=[f"2 * {sx} + 0.02", R4(2 * sy + 0.02)], fit=True, pick=pick)


hole = lambda n, sx, sy, ox=0, oy=0: scaled(oval(n), sx, sy, ox, oy)


def eased(path, r, steps=2, sharp=()):
    """A path of plain points with its corners rounded; those told in `sharp` by one cut only."""
    out = [path[0]]
    for k_, (a, b, c) in enumerate(zip(path, path[1:], path[2:])):
        cuts_ = 1 if k_ in sharp else steps
        la, lc = math.dist(a, b), math.dist(c, b)
        ea, ec = min(r, la * 0.48) / la, min(r, lc * 0.48) / lc
        p, q = [u + (v - u) * ea for u, v in zip(b, a)], [u + (v - u) * ec for u, v in zip(b, c)]
        out += [[R4((1 - s) ** 2 * x + 2 * s * (1 - s) * y + s * s * z) for x, y, z in zip(p, b, q)] for s in [k / cuts_ for k in range(cuts_ + 1)]]
    return out + [path[-1]]


def curl(x, y, heading, way, size, turns=0.9, steps=4):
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
        half = wide / 2 * (0.42 + 0.58 * math.sin(math.pi * u))
        nx, ny = (ay - by) / l * half, (bx - ax) / l * half
        left.append((x + nx, y + ny))
        right.append((x - nx, y - ny))
    out = right + left[::-1]
    return out if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(out, out[1:] + out[:1])) > 0 else out[::-1]


def flowers(x, y, size, sx, sy, oy, lift, lv=NEAR, seed="k"):
    """A bunch: leaves behind, a round of blooms, their hearts."""
    round_ = lambda shape, many, turn_: [(x + size * q_ * co(turn_ + 360 * (n_ + u) / many), y + size * q_ * si(turn_ + 360 * (n_ + u) / many)) for n_ in range(many) for u, q_ in shape]
    out = [prism(0.008, scaled(round_(((0, 0.35), (0.3, 0.86), (0.5, 1.18)), 4, 10), sx, sy, 0, oy), [0, 0, lift], "paint_wood", lv)]
    out += [prism(0.01, scaled(round_(((0, 0.4), (0.25, 0.72), (0.5, 0.8), (0.75, 0.72)), 5, 0), sx, sy, 0, oy), [0, 0, R4(lift + 0.006)], ["paint_petal", "paint_ivory", "enamel_red", "enamel_yellow"], lv, pick=seed), prism(0.012, scaled(round_(((0, 0.24),), 8, 0), sx, sy, 0, oy), [0, 0, R4(lift + 0.012)], ["enamel_yellow", "enamel_orange"], lv, pick=seed)]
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
drum = lambda r, y, tall, m, lv=MID, bore=None: prism(tall, eight(f"({r}) * {C8}"), [0, f"{y} + ({tall}) / 2", 0], m, lv, turn=[-90, 0, 0], holes=bore and [eight(f"({bore}) * {C8}")])
bay = lambda parts, r, y, half=False, id="spin": ring("ns", f"(k + {0.5 if half else 0}) * 360 / ns", r, y, parts, id)

# ------------------------------------------------------------------ the rounding boards
def crest():
    """The head of a board from its right shoulder to its left: lobes that rise towards the crown in the middle; x in widths of the board, y in metres."""
    out = [(0.455, 1.12)]
    for (ax, ay), (bx, by), high, steps in (((0.455, 1.16), (0.325, 1.2), 0.075, 4), ((0.325, 1.2), (0.205, 1.26), 0.075, 4), ((0.205, 1.26), (0.115, 1.36), 0.06, 3), ((0.115, 1.36), (0.0, 1.62), 0.055, 4)):
        for q in range(0, steps):
            u = q / steps
            out.append((R4(ax + (bx - ax) * u), R4(ay + (by - ay) * u + high * math.sin(math.pi * u))))
    return out + [(0.0, 1.62)] + [(-x, y) for x, y in out[::-1]]


LOW = 0.8  # the boards are kept low, so that the crown looks light: 1.3 m to the top of their crest
LOBES = [(x, R4(y * LOW)) for x, y in crest()]
SCROLL = [leafwork(1, (0.42, 1.2), [(0.62, 1.18), (0.82, 1.07), (0.95, 0.9), (1.01, 0.7), (1.0, 0.5), (0.92, 0.29), (0.76, 0.14)], (0.57, 0.1), 0.085, 0.062)]


def board(grow, m, lift, lv, plain=False, open_=0):
    """One board with its crest cut in lobes; `grow`: how far it stands out behind the one before it."""
    line_ = [q for k, q in enumerate(LOBES) if (k in (0, len(LOBES) // 2, len(LOBES) - 1) if plain else k % 4 == 0 or lv == NEAR)]
    rows = [[f"{x} * bw + {R4(grow * (1 if x > 0 else -1 if x < 0 else 0))}", R4(y + grow)] for x, y in line_]
    return prism(0.05, [[f"-0.455 * bw - {grow}", -grow], [f"0.455 * bw + {grow}", -grow], *rows], [0, 0, lift], m, lv, fit=True, holes=[hole(open_, "bw * 0.28", 0.345, 0, 0.52)] if open_ else None)


UX = "bw / 2.35"
boards = leaning("bt", [
    board(0.035, "fair_gold", 0, NEAR), board(0.0, "pa", 0.022, NEAR, open_=24), board(0.02, "pa", 0.01, [1, 1], open_=10), board(0.02, "pa", 0.01, FAR, True), picture("bw * 0.28", 0.345, 0.52, 0.032, "k"), box("bw * 0.58", 0.72, 0.01, [0, 0.16, 0.02], "fair_gold", [1, 1], hide="front left right top bottom"), prism(0.03, scaled(oval(6), "bw * 0.28", 0.36, 0, 0.52), [0, 0, 0.04], ["paint_lake", "paint_dusk", "paint_meadow"], FAR, pick="k"),
    framed("bw * 0.285", 0.355, 0.52, 0.055, r=0.042, n=26, lv=NEAR), framed("bw * 0.285", 0.355, 0.52, 0.05, r=0.042, n=10, lv=[1, 1]), *[prism(0.035, scaled([(way * x, y * LOW) for x, y in line_[::way]], UX, 1), [0, 0, 0.062], "fair_gold", NEAR) for line_ in SCROLL for way in (1, -1)],
    prism(0.04, scaled([(0, 0)] + [(q_ * co(a), q_ * si(a)) for a, q_ in [(10 + 160 * q / 12, 0.24 if q % 2 == 0 else 0.17) for q in range(13)]], UX, 0.85, 0, 1.03), [0, 0, 0.07], "fair_gold", NEAR),
    prism(0.08, [["-0.5 * bw", -0.12], ["0.5 * bw", -0.12], ["0.5 * bw", 0.03], ["-0.5 * bw", 0.03]], [0, 0, 0.03], "pb", ALL), bulbs([["-0.5 * bw", -0.045, 0.06], ["0.5 * bw", -0.045, 0.06]], "right")])
posts = leaning("bt", [
    prism(0.14, [[-0.17, -0.14], [0.17, -0.14], [0.17, 1.03], [0.1, 1.1], [-0.1, 1.1], [-0.17, 1.03]], [0, 0, 0.03], "pb", MID), bulbs([[0, -0.12, 0.06], [0, 1.02, 0.06]], "up", rows=2),
    prism(0.12, [[R4(0.16 * co(24 * q)), R4(0.16 * si(24 * q))] for q in range(15)], [0, 1.15, 0.05], "fair_gold", NEAR), prism(0.03, [[R4((0.11 if q % 2 == 0 else 0.047) * co(90 + 36 * q)), R4((0.11 if q % 2 == 0 else 0.047) * si(90 + 36 * q))] for q in range(10)], [0, 1.15, 0.12], "pb", NEAR)])

# ------------------------------------------------------------------ the painted ceiling and its ribs of lamps
fan = lambda r0, r1, long, less, grow=0.0: [[f"0 - ({r0} * tn - {less})", grow], [f"{r0} * tn - {less}", grow], [f"{r1} * tn - {less}", f"{long} - {grow}"], [f"0 - ({r1} * tn - {less})", f"{long} - {grow}"]]
line = lambda pts, z, r=0.013: rod(r, [[*q, 0] for q in pts + pts[:1]], "fair_gold", [0, 0, z], NEAR, 3)
OY, SY = "(lb - 1.12)", "(la * 0.6)"


def field(r0, r1, long, mid, sx, sy, n, lv):
    """One field of the ceiling: its scrolls are printed on it, one ornament to the metre, with the middle of one under the picture at height `mid`."""
    return prism(0.03, [[f"0.5 - {r0} * tn", f"0.5 - {mid}"], [f"0.5 + {r0} * tn", f"0.5 - {mid}"], [f"0.5 + {r1} * tn", f"0.5 + {long} - {mid}"], [f"0.5 - {r1} * tn", f"0.5 + {long} - {mid}"]], [-0.5, f"{mid} - 0.5", 0], "pa", lv, fit=True, holes=[hole(n, sx, sy, 0.5, 0.5)])


line = lambda pts, z, r=0.013: rod(r, [[*q, 0] for q in pts + pts[:1]], "fair_gold", [0, 0, z], NEAR, 3)
short = leaning("ta", [field("rh", "rm", "la", SY, 0.33, 0.25, 16, NEAR), field("rh", "rm", "la", SY, 0.33, 0.25, 8, [1, 1]), picture(0.33, 0.25, SY, 0.004, "k + 1", of="ceiling"), framed(0.34, 0.26, SY, 0.02, r=0.024, n=16, lv=NEAR)])
long_ = leaning("tb", [field("rm", "rb", "lb", OY, 0.94, 0.56, 20, NEAR), field("rm", "rb", "lb", OY, 0.94, 0.56, 8, [1, 1]), picture(0.94, 0.56, OY, 0.004, "k + 2", of="ceiling"), framed(0.96, 0.58, OY, 0.02, r=0.045, n=18, lv=NEAR)])
WAVE = [("rh", "rm", "yh", "ym", u, o) for u, o in ((0, 0.05), (0.35, 0.13), (0.7, 0.13))] + [("rm", "rb", "ym", "yb", u, o) for u, o in ((0.04, 0.08), (0.24, 0.13), (0.45, 0.2), (0.72, 0.13), (0.985, 0.07))]
RIB = [[0, f"{y0} + ({y1} - {y0}) * {u} - {o}", f"({r0} + ({r1} - {r0}) * {u}) * cf"] for r0, r1, y0, y1, u, o in WAVE]
ribs = [part("tube", "pb", MID, (0, 0, 0), points=[[-0.11, -0.03], [0.11, -0.03], [0.11, 0.2], [-0.11, 0.2]], path=RIB), bulbs(RIB, "down")]


# ------------------------------------------------------------------ the column
E8 = lambda parts, r, y, half=False: ring(8, f"(k + {0.5 if half else 0}) * 45", r, y, parts)


def tier(r, y, tall, colours, bore=None):
    """Eight sides of the column: an arched field with a lattice over it, a gold line round it, bulbs up every edge."""
    wide, top = R4(r * 0.4142 - 0.15), f"({tall}) - 0.24"
    arch_ = [[-wide, 0.1], [wide, 0.1], [wide, top, 0, 0.1], [-wide, top]]
    zig = lambda way: [[way * wide * (1 if q % 2 == 0 else -1), f"0.1 + ({top} - 0.1) * {q / 4:.4f}", 0] for q in range(5)]
    return [*([drum(r, y, tall, "pa", MID, bore), drum(r, y, tall, "pa", FAR)] if bore else [drum(r, y, tall, "pa", ALL)]), E8([prism(0.02, arch_, [0, 0, 0.006], colours, MID, pick="k"), rod(0.018, [[-wide, 0.1, 0], [wide, 0.1, 0], [wide, top, 0], [wide * 0.6, f"{top} + 0.075", 0], [0, f"{top} + 0.105", 0], [-wide * 0.6, f"{top} + 0.075", 0], [-wide, top, 0], [-wide, 0.1, 0]], "fair_gold", [0, 0, 0.018], NEAR), rod(0.01, zig(1) + zig(-1)[::-1], "fair_gold", [0, 0, 0.022], NEAR, 3)], r, y),
            E8([bulbs([[0, 0.04, 0], [0, f"({tall}) - 0.02", 0]], "up")], r * C8, y, True)]


skirt = leaning("bs", [prism(0.04, [[-0.715, 0.02], [0.715, 0.02], [0.555, 1.0], [-0.555, 1.0]], [0, 0, 0], "pa", ALL), *[prism(0.016, [[-0.08, 0.11], [1.08, 0.11], [0.95, 0.9], [0.05, 0.9]], [-0.5, 0.01, 0.022], "pc", lv_, fit=True, holes=[hole(n_, 0.41, 0.265, 0.5, 0.5)]) for n_, lv_ in ((18, NEAR), (10, [1, 1]))], line([[-0.58, 0.12], [0.58, 0.12], [0.45, 0.91], [-0.45, 0.91]], 0.035, 0.018), picture(0.41, 0.265, 0.51, 0.0255, "k"), framed(0.42, 0.275, 0.51, 0.035, r=0.024, n=22, lv=NEAR)])


# ------------------------------------------------------------------ the cabin at its foot, with whoever runs it
cabin = [
    drum(1.58, "dk", 1.0, "pc", FAR), drum(1.5, "dk + 1.0", 0.86, "glass_smoke", FAR),
    drum(1.62, "dk", 0.12, "pb", ALL), drum(0.5, "dk", 2.2, "pa"), E8([box(0.16, 2.16, 0.16, [0, 0, 0], "pb", MID, hide="top bottom")], 1.52 * C8, "dk", True),
    E8([box(1.16, 0.86, 0.05, [0, 0.1, 0], "pa", MID, when="k != 4"), prism(0.02, [[0, 0.15], [1, 0.15], [1, 0.85], [0, 0.85]], [-0.5, 0.03, 0.032], "pc", MID, when="k != 4", fit=True), box(1.16, 0.86, 0.012, [0, 1.0, 0], "glass", MID, when="k != 4", hide="top bottom left right"), box(1.26, 0.34, 0.08, [0, 1.86, 0], "pb", ALL)], 1.56, "dk"),
    # the door at the back, the desk with its lever and buttons behind the front window
    ring(1, "180", 1.56, "dk", [box(0.17, 1.8, 0.05, [-0.51, 0.08, 0], "pa", MID), box(0.17, 1.8, 0.05, [0.51, 0.08, 0], "pa", MID), box(0.84, 1.76, 0.05, [0, 0.1, 0], "metal", MID, round=0.006), box(0.56, 0.7, 0.012, [0, 1.02, 0.026], "glass_smoke", NEAR), box(0.03, 0.16, 0.05, [0.32, 0.95, 0.045], "chrome", NEAR)]),
    part("tube", "oak_natural", MID, (0, 0, 0), points=[[-0.16, 0], [0.16, 0], [0.16, 0.05], [-0.16, 0.05]], path=[[R4(1.48 * C8 * si(22.5 + 45 * q)), "dk + 0.96", R4(1.48 * C8 * co(22.5 + 45 * q))] for q in list(range(8)) + [0]]), box(0.62, 0.1, 0.3, [0, "dk + 1.0", 1.26], "graphite", NEAR, taper=0.8), *[cyl(0.024, 0.02, [R4(-0.21 + 0.14 * q), "dk + 1.095", 1.28], m, NEAR) for q, m in enumerate(("signal_green", "signal_amber", "signal_red"))], rod(0.012, [[0.24, "dk + 1.08", 1.24], [0.24, "dk + 1.28", 1.3]], "chrome", lv=NEAR), ball(0.03, [0.24, "dk + 1.29", 1.3], "enamel_red", NEAR),
    E8([bulbs([[-0.64, 2.12, 0.04], [0.64, 2.12, 0.04]], "right")], 1.58, "dk"), word("FLYING CHAIRS", 0.105, [0, "dk + 1.9", 1.615], "opal_lit", r=0.085, lv=NEAR)]

# ------------------------------------------------------------------ the column that comes out of the column
def stage(r, top, tall, colours):
    """One length of the inner column: painted fields with a string of lozenges, bulbs up its edges, bright guide rails beside them, a gold lip on top."""
    y, wide = f"{top} - ({tall})", R4(r * 0.4142 - 0.1)
    gems = [[R4(s_ * wide * 0.8 * (1 if q % 2 else 0.12)), f"0.1 + (({tall}) - 0.24) * {q / 6:.4f}"] for s_, order in ((1, range(7)), (-1, range(6, -1, -1))) for q in order]
    return [drum(r, y, tall, "pa", ALL), E8([prism(0.016, [[-wide, 0.06], [wide, 0.06], [wide, f"({tall}) - 0.1"], [-wide, f"({tall}) - 0.1"]], [0, 0, 0.004], colours, MID, pick="k"), prism(0.012, gems, [0, 0, 0.016], "paint_ivory", NEAR)], r, y),
            E8([bulbs([[0, 0.04, -0.02], [0, f"({tall}) - 0.08", -0.02]], "up")], r * C8, y, True), ring(8, "(k + 0.5) * 45 + 6", R4(r * C8 - 0.012), y, [rod(0.013, [[0, 0.03, 0], [0, f"({tall}) - 0.06", 0]], "chrome", lv=NEAR)]), drum(r + 0.035, f"{top} - 0.07", 0.07, "fair_gold", MID)]


OUTER = "(yh - 0.68)"  # the top of the outer column
telescope = [rides_on("lift_a", stage(1.03, f"{OUTER} + 0.03", "up_ / 2 + 0.42", ["enamel_turquoise", "enamel_pink"])), rides_on("lift", stage(0.9, "yh - 0.3", "up_ / 2 + 0.72", ["enamel_pink", "enamel_turquoise"]), lathe([[0.9, "yh - 0.3"], [0.8, "yh - 0.12"], [0.5, "yh + 0.02"], [0, "yh + 0.06"]], [0, 0, 0], "steel_brushed", NEAR)),
             drum(1.5, "dk + 2.16", 0.06, "pb", MID), drum(1.2, f"{OUTER} - 0.03", 0.06, "fair_gold", MID, 1.105)]  # a collar: the middle tube slides through it

# ------------------------------------------------------------------ the roof
roof = [
    *[lathe([["rb + 0.12", "yb + 0.62"], [0.95, "yb + 1.36"]], [0, 0, 0], ["paint_ivory", "pb"], lv, count=many, pick="i", sweep=f"360 / ({many})", turn=[0, f"i * 360 / ({many})", 0]) for lv, many in ((ALL, "ns"),)], lathe([[0.3, "yb + 0.6"], ["rb", "yb + 0.56"]], [0, 0, 0], "pa", NEAR),
    drum(0.86, "yb + 1.28", 0.5, "pb", ALL), *[p for p in ring(8, "k * 45", 0.87, "yb + 1.28", [prism(0.02, scaled(oval(14), 0.22, 0.15, 0, 0.28), [0, 0, 0], "fair_gold", NEAR)])], circle(0.93, "yb + 1.82", n=24), lathe([[0.98, "yb + 1.74"], [1.0, "yb + 1.88"], [0.42, "yb + 2.1"], [0.08, "yb + 2.36"], [0, "yb + 2.37"]], [0, 0, 0], "pc", ALL),
    lathe([[0.1, "yb + 2.34"], [0.05, "yb + 2.4"], [0.11, "yb + 2.47"], [0.13, "yb + 2.53"], [0.1, "yb + 2.6"], [0.03, "yb + 2.65"], [0.02, "yb + 2.86"], [0, "yb + 2.88"]], [0, 0, 0], "fair_gold", MID)]
collar = [
    drum(1.45, "yh - 0.52", 0.5, "pb", FAR), lathe([["rh", "yh"], ["rb", "yb"]], [0, 0, 0], "pc", FAR),
    lathe([[1.24, "yh - 0.52"], [1.5, "yh - 0.42"], [1.65, "yh - 0.18"], ["rh + 0.05", "yh + 0.05"]], [0, 0, 0], "pb", MID), lathe([[1.2, "yh - 0.56"], [1.3, "yh - 0.58"], [1.31, "yh - 0.5"], [1.22, "yh - 0.48"]], [0, 0, 0], "fair_gold", NEAR), circle("rh + 0.13", "yh + 0.0", n=32),
    ring(8, "k * 45", 1.62, "yh - 0.24", flowers(0, 0, 0.19, 1, 1, 0, 0.02)[1:2])]

# ------------------------------------------------------------------ the chairs on their chains
# The outer ring has two chairs to a bay, a quarter of it from its middle; the next one hangs under the ribs, the inner one in the middle of the bays:
# seen from anywhere the chairs stand at even angles, four to a bay.
CA = lambda k: f"({k} < 2 * ns ? ({k} + 0.5) * 180 / ns : {k} < 3 * ns ? ({k} + 0.5) * 360 / ns : {k} * 360 / ns)"
CR = lambda k: f"({k} < 2 * ns ? r1 : {k} < 3 * ns ? r1 - step_ : r1 - 2 * step_)"
CEIL = lambda r: f"({r} > rm ? ym + (yb - ym) * ({r} - rm) / (rb - rm) : yh + (ym - yh) * ({r} - rh) / (rm - rh)) - 0.04"
HANG = lambda k: f"({CEIL(CR(k))} - ({k} >= 2 * ns && {k} < 3 * ns ? 0.24 : 0))"  # the middle ring hangs from under the ribs
UP = "(hg - 0.94)"  # from the arm rail to the spreader bar


def slotted(wide, tall, rows, at, tilt, m):
    """A strap seat or back: a rounded panel with open slots, its face to the front."""
    a = wide / 2
    slots = [[[0.04 - a, R4(tall * q / (rows + 1) - 0.014)], [a - 0.04, R4(tall * q / (rows + 1) - 0.014)], [a - 0.04, R4(tall * q / (rows + 1) + 0.014)], [0.04 - a, R4(tall * q / (rows + 1) + 0.014)]] for q in range(1, rows + 1)]
    return prism(0.016, [[0.03 - a, 0], [a - 0.03, 0], [a, 0.03], [a, tall - 0.05], [a - 0.05, tall], [0.05 - a, tall], [-a, tall - 0.05], [-a, 0.03]], at, m, NEAR, turn=[tilt, 90, 0], holes=slots)


J = (-0.33, 0.42)  # where the hoop over the back meets the arm rail
SIDE = lambda z: [[*J, z], [-0.235, -0.02, z], [0.29, -0.02, z], [0.315, 0.335, z], [*J, z]]
TUBES = eased(SIDE(-0.262), 0.09, sharp=(0,)) + eased([[*J, -0.262], [-0.375, 0.62, -0.235], [-0.375, 0.62, 0.235], [*J, 0.262]], 0.09)[1:-1] + eased(SIDE(0.262), 0.09, sharp=(0,))
hoses = [[f"0.27 * (1 - 1.15 / {UP})", 1.49], [0.27, 0.36]]
chair = [
    # two bars in one line each: chain, spreader bar, chain; the one behind goes up to the ceiling and back on its way
    rod(0.0095, [[0.27, 0.34, -0.275], [0, "hg - 0.6", -0.275], [0, "hg - 0.56", -0.25], [0, "hg - 0.56", 0.25], [0, "hg - 0.6", 0.275], [0.27, 0.34, 0.275]], "steel", sides=3),
    rod(0.0095, [[-0.27, 0.41, -0.275], [0, "hg - 0.6", -0.275], [0, "hg - 0.56", -0.25], [0, "hg - 0.555", -0.014], [0, "hg", -0.014], [0, "hg", 0.014], [0, "hg - 0.555", 0.014], [0, "hg - 0.56", 0.25], [0, "hg - 0.6", 0.275], [-0.27, 0.41, 0.275]], "steel", lv=NEAR, sides=3),
    rod(0.02, [[*hoses[0], -0.275], [*hoses[1], -0.275], [*hoses[1], 0.275], [*hoses[0], 0.275]], "enamel_yellow", sides=3), rod(0.015, TUBES, "chrome", lv=NEAR, sides=5),
    slotted(0.47, 0.46, 1, [-0.215, 0.012, 0], 90, "seat"), slotted(0.44, 0.52, 2, [-0.235, 0.03, 0], -14.5, "seat"), prism(0.48, [[-0.26, -0.02], [0.26, -0.02], [-0.2, 0.05], [-0.36, 0.56]], [0, 0, 0], "seat", [1, 1]), prism(0.5, [[-0.3, 0], [0.3, 0], [-0.36, 0.56]], [0, 0, 0], "seat", FAR), rod(0.03, [[0, "hg", 0], [0, 0.4, 0]], "steel", lv=FAR, sides=3, when="k < 2 * ns"), rod(0.008, [[0.272, 0.35, 0], [0.285, 0.15, 0], [0.25, -0.01, 0]], "steel", lv=NEAR, sides=3)]
chairs = ring("nc", CA("k"), "rk", "seat_y", chair, "fly", rk=CR("k"), hg=f"{HANG('k')} - seat_y")

# ------------------------------------------------------------------ deck, fence, gates, the way in
WAY_OUT = -45


def rails(wide, bars, lv, m="pb"):
    """A fence panel cut out of one plate: a frame and upright bars with air between them."""
    gap = [[(q + 0.13) / bars, (q + 0.87) / bars] for q in range(bars)]
    x = lambda u: f"{wide} * {R4(u - 0.5)}"
    return prism(0.03, [[x(0), 0.1], [x(1), 0.1], [x(1), 0.98], [x(0), 0.98]], [0, 0, 0], m, lv, holes=[[[x(a), 0.16], [x(b), 0.16], [x(b), 0.9], [x(a), 0.9]] for a, b in gap])


def fences():
    out = []
    for first, span, many in (("gin", f"(360 + ({WAY_OUT}) - gout - gin)", 17), (f"({WAY_OUT} + gout)", f"(0 - gin - ({WAY_OUT}) - gout)", 2)):
        node, half = (lambda q: f"{first} + {span} * ({q}) / {many}"), f"{span} / {2 * many}"
        out += [ring(many + 1, node("k"), "rf", "dk", [rod(0.035, [[0, 0, 0], [0, 1.08, 0]], "metal", lv=NEAR, sides=6)]),
                ring(many, node("(k + 0.5)"), f"rf * cos({half})", "dk", [rails(f"(2 * rf * sin({half}) - 0.1)", 4, NEAR), rails(f"(2 * rf * sin({half}) - 0.1)", 2, [1, 1]), rod(0.028, [[f"0 - rf * sin({half}) + 0.03", 1.0, 0], [f"rf * sin({half}) - 0.03", 1.0, 0]], "metal", lv=NEAR)]),
                lathe([["rf + 0.02", "dk + 0.1"], ["rf + 0.02", "dk + 1.0"], ["rf - 0.02", "dk + 1.0"], ["rf - 0.02", "dk + 0.1"]], [0, 0, 0], "pb", FAR, sweep=span, turn=[0, f"{first} - 90", 0])]
    leaf = [rails("1.12", 7, MID, "paint_ivory"), rod(0.026, [[-0.56, 1.0, 0], [0.56, 1.0, 0]], "metal")]
    for k, (x, z, yaw, way) in enumerate(GATES):
        out += rides_on(f"gate{k}", ring(1, yaw, 0, "dk", [{**p, "at": [f"{way} * 0.6", p["at"][1], p["at"][2]]} for p in leaf], mid=(x, z)))
    return on("fence", out)


GATES = [("0 - 1.25", "rf * cos(gin)", "0", 1), ("1.25", "rf * cos(gin)", "0", -1), (f"rf * sin({WAY_OUT} - gout)", f"rf * cos({WAY_OUT} - gout)", str(WAY_OUT), 1)]
deck = [
    lathe([["rf + 0.16", 0], ["rf + 0.16", "dk - 0.03"], ["rf + 0.13", "dk"], ["rf + 0.02", "dk"]], [0, 0, 0], "pb", MID), cyl("rf + 0.15", "dk - 0.002", [0, 0, 0], "tread_bright", ALL), circle("rf + 0.17", "dk - 0.11", n=40, lv=NEAR),
    ring(6, "(k + 0.5) * 60", 0, "dk - 0.002", [box(0.02, 0.006, "rf - 1.75", [0, 0, "(rf + 1.75) / 2"], "graphite", NEAR, hide="bottom")]), lathe([["rf * 0.58 + 0.012", "dk + 0.003"], ["rf * 0.58 - 0.012", "dk + 0.003"]], [0, 0, 0], "graphite", NEAR),
    box(2.7, "dk / 2", 0.62, [0, 0, "rf + 0.15"], "tread_bright", MID, hide="bottom", round=0.006), box(2.7, 0.012, 0.05, [0, "i == 0 ? dk / 2 - 0.004 : dk - 0.006", "i == 0 ? rf + 0.43 : rf + 0.1"], "safety_yellow", NEAR, count=2, hide="bottom"),
    ring(1, WAY_OUT, "rf + 0.1", 0, [prism(1.36, [[0, 0], ["dk * 8", 0], ["dk * 8", 0.01], [0, "dk - 0.004"]], [0, 0, 0], "tread_bright", MID, turn=[0, -90, 0]), *[prism(0.05, [[0, 0], ["dk * 8", 0], ["dk * 8", 0.05], [0, "dk + 0.04"]], [x, 0, 0], "pb", MID, turn=[0, -90, 0]) for x in (-0.7, 0.7)],
                                   *[rod(0.022, [[x, "dk", 0.05], [x, "dk + 0.95", 0.05], [x, 0.96, "dk * 8 - 0.05"], [x, 0.02, "dk * 8 - 0.05"]], "metal") for x in (-0.7, 0.7)]])]
HEAD = [(-1.75, 0.3), (-1.45, 0.55), (-1.05, 0.7), (-0.75, 0.96), (-0.38, 1.12), (0, 1.17), (0.38, 1.12), (0.75, 0.96), (1.05, 0.7), (1.45, 0.55), (1.75, 0.3)]
gate_sign = ring(1, "0", "rf * cos(gin)", "dk", [
    *[q for x in (-1.42, 1.42) for q in (cyl(0.17, 0.3, [x, 0, 0], "pb", MID), cyl(0.085, 2.12, [x, 0.3, 0], "pa", MID), lathe([[0.085, 0], [0.14, 0.05], [0.16, 0.14], [0.1, 0.18]], [x, 2.22, 0], "fair_gold", NEAR), lathe([[0.13, 0.05], [0.14, 0.15], [0.08, 0.24], [0, 0.26]], [x, 2.38, 0], "opal_glass", NEAR))],
    prism(0.1, [[-1.75, -0.12], [1.75, -0.12], *[[x, y] for x, y in HEAD[::-1]]], [0, 2.34, 0], "fair_gold", MID), prism(0.05, [[-1.69, -0.06], [1.69, -0.06], *[[x * 0.965, y - 0.055] for x, y in HEAD[::-1]]], [0, 2.34, 0.05], "pc", ALL), prism(0.05, [[-1.69, -0.06], [1.69, -0.06], *[[x * 0.965, y - 0.055] for x, y in HEAD[::-1]]], [0, 2.34, -0.05], "pc", MID),
    bulbs([[R4(x * 0.93), R4(2.34 + y - 0.13), 0.04] for x, y in HEAD], "right"), bulbs([[-1.62, 2.36, 0.04], [1.62, 2.36, 0.04]], "right"), word("FLYING", 0.31, [0, 2.84, 0.085], "opal_lit"), word("CHAIRS", 0.31, [0, 2.42, 0.085], "opal_lit")])

LEAN, FLIGHT = 8, 40  # how far the crown leans while it runs, how far the chairs fly out from it: the chains must still hang most of the way down

swing = recipe("chair_swing", "Flying chairs", "Market sizes: rotating chain swing for 40 to 56 people, 18 to 20 m in diameter at rest and 21 to 22 m with the chairs in the air, 9 to 10 m high at rest, crown of 11 to 13 m that rises 1 to 3 m and leans while it turns; here with chains of 5 to 9 m, chair of 50 cm at 55 cm above the floor on four chains, one turn in 6 to 7 s", ["w", "top_", "w"],
    [length("w", "Diâmetro com a grade", "Diameter with its fence", 22.4, 20, 26, "r"), length("chains", "Correntes", "Chains", 8, 5, 9, "y", at=["0", "h_", "0"]), length("rise", "Subida da coroa", "Rise of the crown", 3.4, 3.2, 4.5), count("rows", "Fileiras de cadeiras", "Rings of chairs", 3, 1, 3), PAINT("pa", "Painéis e coluna", "Boards and column", "scroll_ivory"), PAINT("pb", "Nervuras e colar", "Ribs and collar", "enamel_red"), PAINT("pc", "Fundo das pinturas", "Ground of the paintings", "panel_scroll_blue"), stuff("seat", "Assentos", "Seats", "enamel_orange", "paint plastic"), PAINT("metal", "Grade", "Fence rails", "lacquer_white"), switch("lit", "Lâmpadas", "Bulbs", True), switch("fence", "Grade em volta", "Fence round it", True)],
    [deck, fences(), gate_sign, cabin, ring(8, "k * 45", 1.77, "dk + 2.2", skirt), E8([bulbs([[0, 0.13, -0.05], [0, 0.93, -0.444]], "up")], 1.77 * C8, "dk + 2.2", True), E8([bulbs([[-0.75, 0.0, 0.0], [0.75, 0.0, 0.0]], "right", rows=2)], 1.76, "dk + 2.2"),
     tier(1.26, "y1", "tc", ["enamel_pink", "enamel_turquoise"]), tier(1.16, "y1 + tc", "tc", ["enamel_turquoise", "enamel_pink"], 1.105), drum(1.31, "y1 + tc - 0.05", 0.1, "pb", ALL), drum(1.36, "y1 - 0.05", 0.12, "fair_gold", MID), telescope,
     rides_on("spin", collar, roof), bay(boards, "rb", "yb"), bay(posts, "rb * cf", "yb", True), bay(short, "rh", "yh"), bay(long_, "rm", "ym"), bay(ribs, 0, 0, True), bay([box("2 * rm * tn", 0.12, 0.1, [0, -0.07, 0], "pb", MID, hide="top left right")], "rm", "ym"), chairs],
    dict(rf="w / 2 - 0.8", dk="0.3", rb="rf * 0.55", ns="clamp(2 * round(rb), 10, 14)", cf="1 / cos(180 / ns)", tn="tan(180 / ns)", bw="2 * rb * tn", yb="chains + 1.86", h_="yb + 2.88", yh="yb - 0.8", rh="1.55", rm="rh + (rb - rh) * 0.33", ym="yb - 0.36", la="sqrt((ym - yh) * (ym - yh) + (rm - rh) * (rm - rh))", lb="sqrt((yb - ym) * (yb - ym) + (rb - rm) * (rb - rm))",
         ta="90 - atan2(ym - yh, rm - rh)", sta="sin(ta)", cta="cos(ta)", tb="90 - atan2(yb - ym, rb - rm)", stb="sin(tb)", ctb="cos(tb)", bt="13", sbt="sin(bt)", cbt="cos(bt)", bs="-23.8", sbs="sin(bs)", cbs="cos(bs)",
         y1="dk + 2.2 + 0.93", tc="(yh - 0.68 - y1) / 2", seat_y="dk + 0.52", r1="rb - 0.62", nc="(rows + 1) * ns", step_="min(1.25, (r1 - 2.68) / 2)", long_="yb - 0.1 - seat_y", up_="rise", top_=f"yh - 0.3 + up_ + max((h_ - yh + 0.3) * {co(LEAN)}, (yb - yh + 1.7) * {co(LEAN)} + (rb + 0.5) * {si(LEAN)}) + 0.08", far=f"r1 + long_ * sin({FLIGHT + LEAN}) + 0.35", gin="atan2(1.25, sqrt(rf * rf - 1.5625))", gout="2 * atan2(0.325, rf)"),
    over=0.12, loose=True, clear=dict(front="max(2, far + 0.5 - w / 2)", **{q: "max(0.6, far + 0.5 - w / 2)" for q in ("back", "left", "right")}),
    moving=[dict(id="spin", name=two("Girar", "Turn"), kind="hinge", axis=[0, 1, 0], at=[0, 0, 0], open=360, seconds=6.5, loop=True, on="lean"),
            # it climbs first, so that the chairs are high up before they swing out over the sign and the fence; then it leans, and the low side wanders round against the turn; chairs and lean take the same time, so that no chair hangs back towards the column
            dict(id="lift", **{"with": "spin"}, name=two("Coroa subindo", "Crown rising"), kind="slide", axis=[0, 1, 0], open="up_", seconds=6.5), dict(id="lift_a", **{"with": "spin"}, name=two("Coluna subindo", "Column rising"), kind="slide", axis=[0, 1, 0], open="up_ / 2", seconds=6.5),
            dict(id="wander", **{"with": "spin"}, name=two("Onda", "Wave"), kind="hinge", axis=[0, 1, 0], at=[0, 0, 0], open=-360, seconds=22, loop=True, on="lift"), dict(id="lean", **{"with": "spin"}, name=two("Coroa inclinando", "Crown leaning"), kind="hinge", axis=[1, 0, 0], at=[0, "yh - 0.3", 0], open=LEAN, seconds=10, on="wander"), dict(id="fly", **{"with": "spin"}, name=two("Cadeiras voando", "Chairs flying out"), kind="hinge", each="nc", axis=[f"cos({CA('i')})", 0, f"0 - sin({CA('i')})"], at=[f"{CR('i')} * sin({CA('i')})", HANG("i"), f"{CR('i')} * cos({CA('i')})"], open=-FLIGHT, seconds=10, on="spin"),
            *[dict(id=f"gate{k}", name=two(*(("Entrada, folha esquerda", "Way in, left leaf"), ("Entrada, folha direita", "Way in, right leaf"), ("Saída", "Way out"))[k]), kind="hinge", axis=[0, 1, 0], at=[x, 0, z], open=-88 * way, seconds=1.2, when="fence") for k, (x, z, _, way) in enumerate(GATES)]],
    lights=[dict(moves="spin", at=["rb * 0.62 * sin(i * 90 + 11)", "yb - 1.5", "rb * 0.62 * cos(i * 90 + 11)"], count=4, lumens=2600, kelvin=3000, when="lit"), dict(moves="spin", at=["(rb + 2.2) * sin(i * 90 + 30)", "yb - 0.1", "(rb + 2.2) * cos(i * 90 + 30)"], count=4, lumens=3000, kelvin=3200, when="lit"), dict(at=[0, "dk + 1.8", 1.0], lumens=700, kelvin=3200, when="lit"), dict(at=[0, "dk + 3.4", "rf + 1.6"], lumens=1200, kelvin=3000, when="lit")],
    anchors=[anchor("ride", "sit", [f"{CR('i')} * sin({CA('i')})", "seat_y", f"{CR('i')} * cos({CA('i')})"], f"{CA('i')} + 90", count="nc"), anchor("way_in", "stand", [0, "dk", "rf - 1"], 180), anchor("operator", "hand", [0, "dk + 1.05", 1.3], 0)],
    facts=[fact("seats", "Lugares", "Seats", "nc"), fact("flown", "Diâmetro com as cadeiras no ar", "Diameter with the chairs in the air", "2 * far", "m"), fact("height", "Altura parado", "Height standing", "h_", "m"), fact("raised", "Altura com a coroa erguida", "Height with the crown raised", "top_", "m")])

if __name__ == "__main__":
    save(swing)
