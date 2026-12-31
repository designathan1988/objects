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


CUT_OUT = ("acanthus", "volute", "rosette", "vine", "palmette", "wreath", "shell_head", "shield")


def raised(w, h, at, m, picture, deep, layers=4, u=(0, 1), v=(0, 1), lv=NEAR, **k):
    """Cut-out ornament that stands `deep` out of the ground at `at` and looks forward: the same picture in layers close behind one another, so that
    it has sides and throws a shadow. From twelve metres one of them is enough."""
    x, y, z = at
    picture += "" if picture in CUT_OUT else "~"
    out = [plaque(w, h, [x, y, f"({z}) + ({deep}) * (i + 1) / {layers}"], m, picture, lv=NEAR, count=layers, u=u, v=v, **k)]
    return out + ([plaque(w, h, [x, y, f"({z}) + ({deep}) * 0.5"], m, picture, lv=[1, 1], u=u, v=v, **k)] if lv != NEAR else [])


# picture: how many figures it holds, how many times one of them is as wide as the picture is high
FIGURES = dict(rinceau=(2, 1.0), anthemion=(4, 0.80), swags=(2, 1.25), garlands=(4, 0.667), vine=(2, 2.0), guilloche=(4, 1.0), fret=(4, 0.833), interlace=(1, 3.0), arabesque=(1, 1.0), girih=(2, 0.5), diaper=(4, 0.25), clouds=(3, 1.111), lotus=(4, 0.833), egg_dart=(1, 3.333), beads=(1, 6.0))


def running(long_, high, at, m, picture, deep="0", layers=4, each="1", ground=None, lv=MID, when=None, most=40):
    """A band of ornament that runs on: as many whole figures as the length takes, each its own piece, or several to a piece where there are more than
    `most`. `at` is the middle of its foot, it looks forward. With `deep` it stands that far out of its ground (the material `ground`, or its own) and
    throws a shadow."""
    many, wide = FIGURES[picture]
    all_ = f"max(1, round(({long_}) / (({high}) * {num(wide)} * ({each}))))"
    g = f"ceil({all_} / {most})"
    n = f"max(1, round({all_} / {g}))"
    x, y, z = at
    let = dict(n_=n, g_=g, k_="floor(i / n_)", j_="i % n_", w_=f"({long_}) / n_")
    u = (f"(j_ * g_ % {many}) / {many}", f"(j_ * g_ % {many} + g_) / {many}")
    piece = lambda pic, z_, lv, times, mat: plaque("w_", high, [f"({x}) - ({long_}) / 2 + w_ * (j_ + 0.5)", f"({y}) + ({high}) / 2", z_], mat, pic, lv=lv, count=f"{times} * ({n})", let=let, u=u, when=when)
    if deep == "0":
        return [piece(picture, z, NEAR, 1, m)] + ([piece(picture, z, [1, 1], 1, m)] if lv != NEAR else [])
    out = [] if picture in CUT_OUT else [piece(picture, z, lv, 1, ground or m)]
    proud = picture + ("" if picture in CUT_OUT else "~")
    return out + [piece(proud, f"({z}) + ({deep}) * (k_ + 1) / {layers}", NEAR, layers, m)] + ([piece(proud, f"({z}) + ({deep}) * 0.5", [1, 1], 1, m)] if lv != NEAR else [])


def ring(rx, ry, half, bulge, at, m, picture, times, sides=56, lv=MID, a0=0, a1=360, **k):
    """Running ornament laid round a ring, an oval or an arch that looks forward: `rx`, `ry` its middle line, `half` its half width, `bulge` how far
    its middle stands out (formulas), the picture `times` times from a0 to a1 degrees, counted from the right, turning left."""
    def one(sides, lv, rows=((-1, 0.0), (-0.62, 0.72), (0, 1.0), (0.62, 0.72), (1, 0.0))):
        net, uv = [], []
        for j, (q, z) in enumerate(rows):
            for c in range(sides + 1):
                a = a1 + (a0 - a1) * c / sides
                net.append([f"(({rx}) + ({half}) * {num(q)}) * {num(c_(a))}", f"(({ry}) + ({half}) * {num(q)}) * {num(s_(a))}", f"({bulge}) * {num(z)}"])
                uv.append([f"({times}) * {num(c / sides)}", (q + 1) / 2])
        return shell(sides + 1, net, 0.002, at, m, lv, points=uv, picture="carved_" + picture, steps=1, hide="back left right top bottom", **k)
    return [one(sides, NEAR)] + ([one(sides // 2, [1, 1], ((-1, 0.0), (0, 1.0), (1, 0.0)))] if lv != NEAR else [])


def leaf_out(w, h, at, m, out, foot=0.0, lv=NEAR, rows=6, turn=None, **k):
    """One leaf of acanthus on a flat wall: `w` wide and `h` high from its foot at `at`, standing up against the wall and bending over by `out` (formulas)."""
    spine = [(0.00, 0.00), (0.10, 0.30), (0.22, 0.60), (0.48, 0.86), (0.82, 0.97), (1.0, 0.90), (0.98, 0.78)]
    net, uv = [], []
    for j in range(rows + 1):
        z, y = through(spine, j / rows)
        for q in (-1, -0.5, 0, 0.5, 1):
            net.append([f"({w}) * {num(q / 2)}", f"({h}) * {num(y)}", f"({out}) * {num(z - 0.10 * q * q * (0.4 + j / rows) + 0.06)}"])
            uv.append([(q + 1) / 2, round(foot + (1 - foot) * j / rows, 4)])
    return shell(5, net, 0.003, at, m, lv, points=uv, picture="carved_acanthus", steps=1, hide="left right top bottom", turn=turn, **k)


def scroll_eye(x, y, z, r, m, count=2, lv=MID, **k):
    """A pair of scrolls that wind outwards, one on each side of the middle: `x` how far out, `r` their half width (formulas)."""
    out = []
    for s in (1, -1):
        net = [[(-0.66, -0.66), (0, -0.86), (0.74, -0.70)], [(-0.74, 0.0), (0, 0.0), (0.96, 0.0)], [(-0.62, 0.64), (0, 1.0), (0.80, 0.80)]]
        net = [row if s > 0 else [(-a, b) for a, b in row[::-1]] for row in net]
        out.append(shell(3, [[f"{s} * ({x}) + ({r}) * {num(a)}", f"({r}) * {num(b)}", 0] for row in net for a, b in row], 0.002, [0, y, z], m, lv, points=[[round((a * s + 1) / 2, 4), round((b + 1) / 2, 4)] for row in net for a, b in row], picture="carved_volute", steps=1, hide="back left right top bottom", **k))
    return out


def hung(w, h, at, m, picture, deep, many="1", layers=3, let=None, when=None, turn=0, lv=NEAR, u=(0, 1), v=(0, 1)):
    """Ornament on a ceiling: it looks down, `deep` out of the ground at `at`, `many` times (`j_` counts them, for `at` and `let`)."""
    x, y, z = at
    picture += "" if picture in CUT_OUT else "~"
    own = lambda n: dict(j_=f"floor(i / {n})", **(let or {}))
    out = [plaque(w, h, [x, f"({y}) - ({deep}) * (i % {layers} + 1) / {layers}", z], m, picture, turn=[90, turn, 0], count=f"{layers} * ({many})", let=own(layers), when=when, u=u, v=v)]
    return out + ([plaque(w, h, [x, f"({y}) - ({deep}) * 0.5", z], m, picture, turn=[90, turn, 0], lv=[1, 1], count=many, let=own(1), when=when, u=u, v=v)] if lv != NEAR else [])


def round_room(points, reach, high, m, w="w", d="d", y=0, lv=MID, **k):
    """A moulding that goes round a room under its ceiling: `points` (in from the wall, up; the top of the wall is nought), `reach` in and `high` down in all."""
    a, b = f"(({w}) - ({reach})) / 2", f"(({d}) - ({reach})) / 2"
    path = [[f"-{a}", 0, f"-{b}"], [a, 0, f"-{b}"], [a, 0, b], [f"-{a}", 0, b], [f"-{a}", 0, f"-{b}"]]
    return part("tube", m, lv, [0, f"({y}) - ({high}) / 2", 0], points=[[f"{p[0]} - ({reach}) / 2", f"{p[1]} + ({high}) / 2"] for p in points], path=path, **k)


def edge_run(high, m, picture, inset, y, lean, deep="0.012", w="w", d="d", lv=NEAR, when=None, each="1", layers=2):
    """Running ornament on the four sides of a room: a band `high`, its middle `inset` from the wall and at height y, leaning by `lean` degrees (0 upright, 90 it looks down)."""
    many, wide = FIGURES[picture]
    proud = picture + ("" if picture in CUT_OUT else "~")
    out = []
    for q, (long_, off) in enumerate(((f"({w}) - 2 * ({inset})", f"({d}) / 2 - ({inset})"), (f"({d}) - 2 * ({inset})", f"({w}) / 2 - ({inset})"))):
        all_ = f"max(1, round(({long_}) / (({high}) * {num(wide)} * ({each}))))"
        g = f"ceil({all_} / 30)"
        n = f"max(1, round({all_} / {g}))"
        let = dict(n_=n, g_=g, s_="floor(i / n_) % 2 == 0 ? 1 : -1", l_="floor(i / (2 * n_))", j_="i % n_", x_=f"(j_ + 0.5 - n_ / 2) * ({long_}) / n_", o_=f"({off}) - ({deep}) * (l_ + 1) / {layers} * {num(c_(lean))}")
        # it stands on the wall at o_ and looks into the room
        at = [f"s_ * x_", f"({y}) - ({deep}) * (l_ + 1) / {layers} * {num(s_(lean))}", "-s_ * o_"] if q == 0 else ["-s_ * o_", f"({y}) - ({deep}) * (l_ + 1) / {layers} * {num(s_(lean))}", "-s_ * x_"]
        turn = [lean, "s_ > 0 ? 0 : 180", 0] if q == 0 else [lean, "s_ > 0 ? 90 : -90", 0]
        out.append(plaque(f"({long_}) / n_", high, at, m, proud, turn=turn, lv=lv, count=f"{2 * layers} * ({n})", let=let, when=when, u=(f"(j_ * g_ % {many}) / {many}", f"(j_ * g_ % {many} + g_) / {many}")))
    return out
