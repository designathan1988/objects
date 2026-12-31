"""What a stone carver cuts and every order shares: the acanthus leaf, the Ionic scroll, eggs and darts, pearls, flowers.
The form is plain and light; the chisel work is a relief picture on it (tools/carve.py), which takes the stone, the wood or the metal of its part.
Lengths are in diameters of the shaft (`dm` in the recipe) and are written as formulas, so a carved piece grows with its column."""
import math

from lib import *

num = lambda v: f"{v:.4f}".rstrip("0").rstrip(".") if abs(v) >= 5e-5 else "0"
D = lambda v: v if isinstance(v, str) else "0" if abs(v) < 5e-5 else f"dm * {num(v)}"
c_, s_ = lambda a: math.cos(math.radians(a)), lambda a: math.sin(math.radians(a))


def through(points, t):
    """A point on the smooth line through `points`, t from 0 to 1."""
    n = len(points) - 1
    a = min(int(t * n), n - 1)
    f = t * n - a
    p = [points[max(0, min(n, a + d))] for d in (-1, 0, 1, 2)]
    return [0.5 * (2 * p[1][i] + (p[2][i] - p[0][i]) * f + (2 * p[0][i] - 5 * p[1][i] + 4 * p[2][i] - p[3][i]) * f * f + (3 * p[1][i] - p[0][i] - 3 * p[2][i] + p[3][i]) * f ** 3) for i in range(len(points[0]))]


def laid(net, uv, across, y, m, picture, lv=NEAR, thick=0.012, hide="left right top bottom", **k):
    """A plain curved face that carries a relief picture: `net` rows of points, `uv` where each lies in the picture, 0 to 1."""
    return shell(across, [[D(a), D(b), D(c)] for row in net for a, b, c in row], thick, [0, y, 0], m, lv, points=[[round(u, 4), round(v, 4)] for row in uv for u, v in row], picture="carved_" + picture, hide=hide, **{"steps": 1, **k})


def acanthus(spine, wide, y, m, count, phase=0.0, foot=0.0, when=None, rows=8, lv=NEAR, over=False, cols=4):
    """A ring of acanthus leaves. `spine`: how far out and how high, from the foot over the bend to the tip that hangs over; `wide`: half its width;
    `foot`: how much of the leaf's own foot is hidden behind what stands before it, 0 to 1. `over`: it lies over something and is looked at from above."""
    def net(rows, cols):
        out, uv = [], []
        for j in range(rows + 1):
            v = (j / rows) ** 0.92
            R, h = through(spine, v)
            line, at = [], []
            for c in range(cols + 1):
                u = 2 * c / cols - 1
                lean = 0.10 * wide * u * u * (0.4 + v)  # its sides stand off from the bell
                a = u * wide / max(0.25, R)
                line.append(((R + lean) * math.sin(a), h - 0.10 * wide * u * u * v, (R + lean) * math.cos(a)))
                at.append(((u + 1) / 2, foot + (1 - foot) * v))
            out.append(line[::-1] if over else line)
            uv.append(at[::-1] if over else at)
        return out, uv
    k = dict(count=count, turn=[0, f"i * {num(360 / count)} + {num(phase)}", 0], **({"when": when} if when else {}))
    return [laid(*net(rows, cols), cols + 1, y, m, "acanthus", lv, **k), *([laid(*net(4, 2), 3, y, m, "acanthus", [1, 1], **k)] if lv == NEAR else [])]


def volutes(x, y, z, r, m, at_y, when=None):
    """The four faces of the Ionic scrolls: `x` how far from the middle, `y` how high, `z` how far forward, `r` their half width. Both faces of the column wind alike as one looks at them."""
    out = []
    for s in (1, -1):
        for f in (1, -1):
            net = [[(-0.66, -0.66), (0, -0.86), (0.74, -0.70)], [(-0.74, 0.0), (0, 0.0), (0.96, 0.0)], [(-0.62, 0.64), (0, 1.0), (0.80, 0.80)]]  # cut close round the scroll, or its empty corners would shade what lies behind
            net = [row if s > 0 else [(-a, b) for a, b in row[::-1]] for row in net]
            out.append(shell(3, [[f"{f} * ({D(s * x)} + {D(a * r)})", D(y + b * r), f"{f} * {D(z)}"] for row in net for a, b in row], 0.002, [0, at_y, 0], m, MID,
                             points=[[round((a * s + 1) / 2, 4), round((b + 1) / 2, 4)] for row in net for a, b in row], picture="carved_volute", steps=1, hide="back left right top bottom", when=when))  # on the left it winds the other way
    return out


def band(r0, y0, r1, y1, y, m, picture, times, lv=MID, bulge=0.0, sides=32, when=None):
    """A round moulding that carries a running ornament: from radius r0 at y0 to r1 at y1, the picture `times` times about it."""
    def net(sides, rows):
        out, uv = [], []
        for j in range(rows + 1):
            t = j / rows
            R, h = r0 + (r1 - r0) * t + bulge * math.sin(math.pi * t), y0 + (y1 - y0) * t
            out.append([(R * s_(360 * c / sides), h, R * c_(360 * c / sides)) for c in range(sides + 1)])
            uv.append([(times * c / sides, t) for c in range(sides + 1)])
        return out, uv
    k = dict(when=when)
    return [laid(*net(sides, 3 if bulge else 1), sides + 1, y, m, picture, NEAR, 0.002, "back left right top bottom", **k)] + ([laid(*net(sides // 2, 1), sides // 2 + 1, y, m, picture, [1, 1], 0.002, "back left right top bottom", **k)] if lv != NEAR else [])


def plaque(w, h, at, m, picture, turn=None, lv=NEAR, count=None, u=(0, 1), v=(0, 1), **k):
    """A flat piece of ornament, w wide and h high, its middle at `at`, that looks forward before it is turned. Sizes are formulas."""
    net = [[f"-({w}) / 2", f"-({h}) / 2", 0], [f"({w}) / 2", f"-({h}) / 2", 0], [f"-({w}) / 2", f"({h}) / 2", 0], [f"({w}) / 2", f"({h}) / 2", 0]]
    return shell(2, net, 0.002, at, m, lv, points=[[u[0], v[0]], [u[1], v[0]], [u[0], v[1]], [u[1], v[1]]], picture="carved_" + picture, steps=1, hide="back left right top bottom", turn=turn, count=count, **k)


def strap(path, wide, y, m, count, phase=0.0, thick=0.03, lv=NEAR, pair=None, **k):
    """A band that rises and rolls up into a scroll, hollow along its middle. `path`: (how far out, how high); `pair`: each place has two, so far to either side."""
    n = len(path)
    net = []
    for j, (a, b) in enumerate(path):
        w = wide * (1 - 0.42 * j / (n - 1))
        p, q = path[max(0, j - 1)], path[min(n - 1, j + 1)]
        l = math.hypot(q[0] - p[0], q[1] - p[1]) or 1
        nx, ny = (q[1] - p[1]) / l, -(q[0] - p[0]) / l
        net += [[D(-w), D(b), D(a)], [D(-w * 0.62), D(b + ny * 0.004), D(a + nx * 0.004)], [0, D(b - ny * 0.012), D(a - nx * 0.012)], [D(w * 0.62), D(b + ny * 0.004), D(a + nx * 0.004)], [D(w), D(b), D(a)]]
    turn = f"i * {num(360 / count)} + {num(phase)}" if pair is None else f"floor(i / 2) * {num(720 / count)} + {num(phase)} + (i % 2 == 0 ? -{num(pair)} : {num(pair)})"
    return shell(5, net, D(thick), [0, y, 0], m, lv, steps=1, count=count, turn=[0, turn, 0], hide="bottom", **k)


def rolled(foot, rise, middle, r, turns, seg=10, eye=0.22):
    """The line of a strap: up from `foot` through `rise`, then round `middle` and in upon itself, outwards and down."""
    end = [(middle[0] + r * (eye + (1 - eye) * (1 - t) ** 1.1) * s_(-35 + 360 * turns * t), middle[1] + r * (eye + (1 - eye) * (1 - t) ** 1.1) * c_(-35 + 360 * turns * t)) for t in (k / (seg * turns) for k in range(int(seg * turns) + 1))]
    return [foot, *rise, *end]


def ribbon(lines, m, picture, every, at=(0, 0, 0), lv=NEAR, **k):
    """A running ornament laid along a line: `lines`, two or more of them side by side from its lower edge to its upper one, each a row of places
    (numbers or formulas); `every`: how often the picture comes along the whole of it, a formula."""
    n = len(lines[0])
    return shell(n, [p for line in lines for p in line], 0.002, at, m, lv, points=[[f"({every}) * {num(j / (n - 1))}", round(r / (len(lines) - 1), 4)] for r in range(len(lines)) for j in range(n)], picture="carved_" + picture, steps=1, hide="back left right top bottom", **k)


def wrap(profile, y, m, picture, times, sides=32, flip=False, lv=NEAR, out=0.0, **k):
    """A running ornament all round a turned body: `profile`, two or more places (radius, height) from its lower edge to its upper one, in diameters or
    as formulas; the picture comes `times` times about it. `flip`: its foot is above."""
    f = lambda v: f"({v})" if isinstance(v, str) else D(v)
    runs = [0.0]
    for a, b in zip(profile, profile[1:]):
        runs.append(runs[-1] + (math.dist(a, b) if not any(isinstance(v, str) for v in (*a, *b)) else 1.0))
    net = [[f"({f(r)}{' + ' + D(out) if out else ''}) * {num(s_(360 * c / sides))}", f(h), f"({f(r)}{' + ' + D(out) if out else ''}) * {num(c_(360 * c / sides))}"] for r, h in profile for c in range(sides + 1)]
    uv = [[round((-1 if flip else 1) * times * c / sides, 4), round(1 - q / runs[-1] if flip else q / runs[-1], 4)] for q in runs for c in range(sides + 1)]
    return shell(sides + 1, net, 0.002, [0, y, 0], m, lv, points=uv, picture="carved_" + picture, steps=1, hide="back left right top bottom", **k)


def strip(long_, high, at, m, picture, wide=3.2, turn=None, lv=MID, **k):
    """A straight length of running ornament, `long_` by `high` (formulas), looking forward before it is turned; one picture is `wide` times as long as high."""
    return plaque(long_, high, at, m, picture, turn, lv, u=(0, f"max(1, round(({long_}) / (({high}) * {num(wide)})))"), **k)
