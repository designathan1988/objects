"""build.structure: the columns of other lands and times, and what stands on them. Each was drawn from photographs (tools/photos.py).
Everything carved is written in diameters of its own shaft (`Kit`): the capital keeps its shape, the shaft alone grows between base and capital,
and what repeats along it is counted. Usage: python3 tools/make.py columns_world.py"""
import math
import re

from lib import *

M = "Usual sizes: "
W = lambda d, lo, hi, pt="Diâmetro", en="Diameter", ax="r": length("w", pt, en, d, lo, hi, ax)
H = lambda d, lo, hi, pt="Altura", en="Height": length("h", pt, en, d, lo, hi, "y")
STONE = lambda d, pt="Pedra", en="Stone", id="body", when=None: stuff(id, pt, en, d, "stone wall rock wood", when)
PAINT = lambda d, pt="Pintura", en="Paint", id="paint", when=None: stuff(id, pt, en, d, "paint stone metal wood", when)
WOOD = lambda d, pt="Madeira", en="Wood", id="wood", when=None: stuff(id, pt, en, d, "wood paint bark", when)
sx, sz, sg = "(i % 2 == 0 ? -1 : 1)", "(i < 2 ? -1 : 1)", "(i == 0 ? -1 : 1)"
on = lambda c, parts: [{**p, "when": f"({p['when']}) && ({c})" if "when" in p else c} for p in flat_list(parts)]


class Kit:
    """Shapes measured in `u`, from the height `y`: a number is so many times `u`, a string is taken as it is. `whole`: numbers are
    written as so many whole parts of one; `u` is then that part."""

    def __init__(self, u, y="0", whole=0):
        self.u, self.y, self.whole = u, y, whole
        self.fine = self  # the same, counted in smaller parts, where a face is carved

    def v(self, a):
        return a if isinstance(a, str) else 0 if a == 0 else f"{self.u}*{round(a * self.whole)}" if self.whole else f"{self.u}*{round(a, 4):g}"

    def up(self, y):
        return Kit(self.u, self.high(y), self.whole)

    def high(self, a):
        return self.y if a == 0 else self.v(a) if self.y == "0" else f"{self.y} + {self.v(a)}"

    def at(self, p):
        return [self.v(p[0]), p[1] if isinstance(p[1], str) else self.high(p[1]), self.v(p[2])]

    def more(self, k):
        return {a: self.v(b) if a in ("round", "thick", "bend", "bow", "crown", "sag") else b for a, b in k.items()}

    rows = lambda self, points: [[self.v(a) for a in q] for q in points]
    lathe = lambda self, points, m, lv=ALL, at=(0, 0, 0), **k: lathe(self.rows(points), self.at(at), m, lv, **self.more(k))
    cyl = lambda self, r, h, m, lv=ALL, at=(0, 0, 0), top=None, **k: cyl(self.v(r), self.v(h), self.at(at), m, lv, None if top is None else self.v(top), **self.more(k))
    box = lambda self, w, h, d, m, lv=ALL, at=(0, 0, 0), **k: box(self.v(w), self.v(h), self.v(d), self.at(at), m, lv, **self.more(k))
    puff = lambda self, w, h, d, m, lv=ALL, at=(0, 0, 0), **k: puff(self.v(w), self.v(h), self.v(d), self.at(at), m, lv, **self.more(k))
    ball = lambda self, r, m, lv=ALL, at=(0, 0, 0), **k: ball(self.v(r), self.at(at), m, lv, **k)
    tube = lambda self, r, path, m, lv=ALL, at=(0, 0, 0), **k: tube(self.v(r), self.rows(path), self.at(at), m, lv, **self.more(k))
    prism = lambda self, deep, points, m, lv=ALL, at=(0, 0, 0), **k: prism(self.v(deep), self.rows(points), self.at(at), m, lv, **self.more(k))

    def skin(self, path, rings, m, lv=ALL, at=(0, 0, 0), **k):
        """A smooth body through rings; the fourth number of a ring, how deep its folds go, is a share and keeps its size."""
        return skin(self.rows(path), [[self.v(q[0]), self.v(q[1]), self.v(q[2] if len(q) > 2 else q[1]), *q[3:]] for q in rings], self.at(at), m, lv, **self.more(k))

    def plan(self, points, h, m, lv=ALL, at=(0, 0, 0), **k):
        """An outline seen from above (x, -z), anticlockwise, raised by `h`."""
        x, y, z = self.at(at)
        return prism(self.v(h), self.rows(points), [x, f"{y} + ({self.v(h)}) / 2", z], m, lv, turn=[-90, 0, k.pop("yaw", 0)], **self.more(k))

    def ring(self, profile, path, m, lv=ALL, at=(0, 0, 0), **k):
        """A moulding (outwards, up) led round a plan (x, -z), anticlockwise, and closed."""
        path, mid = [[a, 0, neg(b)] for a, b in path], (min(q[1] for q in profile) + max(q[1] for q in profile)) / 2
        x, y, z = self.at(at)
        return part("tube", m, lv, [x, f"{y} + {self.v(mid)}", z], points=self.rows([[a, b - mid] for a, b in profile]), path=self.rows(path + path[:1]), **k)

    def petals(self, profile, sweep, count_, m, lv=ALL, at=(0, 0, 0), phase=0, **k):
        """Leaves cut out of a turned shape: each is a slice of it, `sweep` degrees wide, so it follows the bell and curls with it."""
        return self.lathe(profile, m, lv, at, sweep=sweep, count=count_, turn=[0, f"i * 360 / n + {phase - 90 - sweep / 2:g}", 0], **k)

    def leaf(self, spine, count_, m, lv=MID, at=(0, 0, 0), phase=0, rib=0.0, thick=0.02, **k):
        """Pointed leaves round the axis, looking outwards. `spine`: (radius, height, half its width) from foot to tip; `rib`: how far the
        edges fall back behind the middle."""
        out = []
        for (r0, y0, w0), (r1, y1, w1) in zip(spine, spine[1:]):
            for a, b in (((-1, 0), (0, 1)) if rib else ((-1, 1),)):
                q = [[a * w0, y0, r0 - rib * w0 * abs(a)], [b * w0, y0, r0 - rib * w0 * abs(b)], [b * w1, y1, r1 - rib * w1 * abs(b)], [a * w1, y1, r1 - rib * w1 * abs(a)]]
                out.append(sheet(self.v(thick), self.rows(q), self.at(at), m, lv if (r1, y1, w1) != spine[-1] or lv[0] else NEAR, count=count_, turn=[0, f"i * 360 / n + {phase}", 0], **k))
        return out

    def studs(self, s, count_, R, y, m, lv=NEAR, phase=0, **k):
        """Small bosses round the axis."""
        return self.round(("box", s, s * 0.6, s), count_, R, y, m, lv, phase=phase, tilt=-90, taper=0.45, hide="top", **k)

    def round(self, what, count_, R, y, m, lv=ALL, phase=0, tilt=0, **k):
        """Things set round the axis, looking outwards: `what` is (shape, sizes...) with +z to the outside."""
        name, *sizes = what
        return getattr(self, name)(*sizes, m, lv, at=[f"{self.v(R)} * sin(i * 360 / n + {phase})", y, f"{self.v(R)} * cos(i * 360 / n + {phase})"], turn=[tilt, f"i * 360 / n + {phase}", 0], count=count_, **k)


A_ = lambda t: math.cos(math.radians(t))
B_ = lambda t: math.sin(math.radians(t))
neg = lambda a: f"-({a})" if isinstance(a, str) else -a
square = lambda a, b=None: [[neg(a), neg(b or a)], [a, neg(b or a)], [a, b or a], [neg(a), b or a]]


def poly(r, n, phase=0.0, **k):
    return [[r * math.cos(math.radians(phase + 360 * j / n)), r * math.sin(math.radians(phase + 360 * j / n))] for j in range(n)]


def lobes(r, n, bow, phase=0.0):
    """A bundle of stems in plan: `n` round lobes on a circle."""
    return [[a, b, 0, bow] for a, b in poly(r, n, phase)]


def fluted(r, n, deep, fillet=0.0):
    """The plan of a fluted shaft: arrises (or fillets) at `r`, channels `deep` below."""
    out = []
    for j in range(n):
        for a, q in ((0, r), *(((fillet, r),) if fillet else ()), (fillet + (1 - fillet) * 0.27, r - deep), (fillet + (1 - fillet) * 0.73, r - deep)):
            t = 2 * math.pi * (j + a) / n
            out.append([q * math.cos(t), q * math.sin(t)])
    return out


def arc(a, b, bulge, seg=4):
    """Points from a to b along an arc that swells `bulge` to the right of the way (outwards when going up)."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    c = math.hypot(dx, dy)
    return [[a[0] + dx * t + dy / c * 4 * bulge * t * (1 - t), a[1] + dy * t - dx / c * 4 * bulge * t * (1 - t)] for t in (j / seg for j in range(seg + 1))]


def torus(r, y, h, seg=5):
    """A round moulding `h` high whose foot and head stand at the radius r."""
    return [[r + h / 2 * math.sin(math.pi * j / seg), y + h / 2 - h / 2 * math.cos(math.pi * j / seg)] for j in range(seg + 1)]


def times(parts, many, x="0", z="0"):
    """The same assembly `many` times: copy `g` of it is moved by x and z (formulas of g)."""
    out = []
    for p in flat_list(parts):
        each = str(p.get("count", 1))
        turn_i = lambda v: re.sub(r"(?<![\w.])n(?!\w)", f"({each})", re.sub(r"(?<![\w.])i(?!\w)", "own", v)) if isinstance(v, str) else [turn_i(a) for a in v] if isinstance(v, list) else v
        q = {k: v if k in ("shape", "material", "levels", "grain", "hide", "section", "count", "let") else turn_i(v) for k, v in p.items()}
        q["let"] = lets(g=f"floor(i / max({each}, 1))", own=f"i % max({each}, 1)") + [dict(id=l["id"], **{"is": turn_i(l["is"])}) for l in p.get("let", [])]
        q["count"] = f"({many}) * ({each})"
        a = q["at"]
        q["at"] = [f"{a[0]} + ({x})", a[1], f"{a[2]} + ({z})"]
        out.append(q)
    return out


def rod(a, b, r, m, lv=ALL, top=None, **k):
    """A round bar that thins out from a to b, wherever they stand; from afar a plain one."""
    let = {**k.get("let", {}), **{f"d{c}": f"({b[j]}) - ({a[j]})" for j, c in enumerate("xyz")}}
    let["lg"] = "sqrt(dx * dx + dy * dy + dz * dz)"
    near = cyl(r, "lg", [f"({a[0]}) + dx / 2", f"({a[1]}) + dy / 2 - lg / 2", f"({a[2]}) + dz / 2"], m, NEAR, top, **{**k, "let": let}, turn=["atan2(sqrt(dx * dx + dz * dz), dy)", "atan2(dx, dz)", 0])
    return [near, tube(f"(({r}) + ({top or r})) / 2", [a, b], [0, 0, 0], m, FROM_MID, **k)] if lv[1] else [near]


# ------------------------------------------------------------------ carving: true curves, and relief that lies on them
import recipe as interpreter


def smooth(points, *sharp):
    """A turned outline as one flowing curve: every point is eased as far as its neighbours leave room, but those in `sharp` (their places)."""
    n_ = len(points)
    return [[*q[:2], 0 if k in (0, n_ - 1) or k in sharp or k - n_ in sharp else "9"] for k, q in enumerate(points)]


class Bell:
    """The surface a turned outline makes, to lay relief on: the radius at a height, and points on it."""

    def __init__(self, points, *sharp):
        self.line = interpreter.flat([[*map(float, q[:2]), float(q[2])] for q in smooth(points, *sharp)], 0, False)

    def r(self, y):
        for a, b in zip(self.line, self.line[1:]):
            if min(a[1], b[1]) <= y <= max(a[1], b[1]) and abs(b[1] - a[1]) > 1e-9:
                return a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1])
        return self.line[-1][0] if y > self.line[-1][1] else self.line[0][0]

    def lean(self, y, e=0.02):
        """How far the surface leans outwards there, in degrees from upright."""
        return math.degrees(math.atan2(self.r(y + e) - self.r(y - e), 2 * e))

    def at(self, turn, y, off=0.0):
        r = self.r(y) + off
        return [r * B_(turn), y, r * A_(turn)]


def through(points, many=4):
    """A flowing line through the points (Catmull-Rom), `many` pieces between two of them."""
    q = [points[0], *points, points[-1]]
    out = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        for j in range(many):
            t = j / many
            out.append([0.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in range(len(b))])
    return out + [list(points[-1])]


def swing(p, count_, phase=0.0):
    """The place of p = (x, y, z) carried round the axis, copy by copy, in units; for `at`."""
    a = f"(i * 360 / {count_} + {phase:g})"
    return a, lambda K: [f"{K.v(p[0])} * cos({a}) + {K.v(p[2])} * sin({a})", K.high(p[1]), f"{K.v(p[2])} * cos({a}) - {K.v(p[0])} * sin({a})"]


DROP = ((0.0, 0.0), (0.62, 0.14), (1.0, 0.42), (0.72, 0.78), (0.0, 1.0))  # a leaf's lobe: how wide at which part of its length
POINT = ((0.86, 0.0), (1.0, 0.18), (0.72, 0.55), (0.3, 0.86), (0.0, 1.0))  # a sheathing leaf, broad at its foot
PETAL = ((0.5, 0.0), (0.72, 0.3), (1.0, 0.68), (0.72, 0.93), (0.0, 1.0))


def lobe(K, p, d, long_, wide, thin, m, lv=NEAR, count_=8, phase=0.0, form=DROP, flow=True, **k):
    """A swelling leaf, petal or finger of stone from p towards d (x along the surface, y up, z outwards), carried round the axis `count_` times.
    `wide` is half its breadth along the surface, `thin` half its thickness."""
    n_ = math.sqrt(sum(a * a for a in d))
    d = [a / n_ for a in d]
    flat_ = math.hypot(d[0], d[2])
    tilt, yaw = math.degrees(math.atan2(flat_, d[1])), math.degrees(math.atan2(d[0], d[2])) if flat_ > 1e-6 else 0.0
    side = abs(d[0]) / flat_ if flat_ > 1e-6 else 0.0  # 1: it leans along the surface, 0: outwards
    r, across = (thin, wide / thin) if side < 0.7 else (wide, thin / wide)
    line = [[r * a, long_ * b] for a, b in form]
    turn, place = swing(p, count_, phase)
    return K.lathe(smooth(line) if flow else line, m, lv, place(K), oval=across, count=count_, turn=[tilt, f"{turn} + {yaw:.3f}", 0], **k)


def wire(K, path, r, m, lv=NEAR, count_=1, phase=0.0, y=0, **k):
    """A raised line along points in the round (in units), carried round the axis."""
    return K.tube(r, path, m, lv, (0, y, 0), **({"count": count_, "turn": [0, f"i * 360 / n + {phase:g}", 0]} if count_ != 1 or phase else {}), **k)


def acanthus(K, spine, wide, m, count_=8, phase=0.0, lv=MID, thick=0.035, lobes_=4):
    """A leaf of acanthus: a ribbed blade along `spine` (radius, height), pairs of swelling lobes at its edges, and a tip that rolls over."""
    line = through(spine, 6)
    n_ = len(line) - 1
    T = lambda k: (lambda a, b: (b[1] - a[1], b[0] - a[0]))(line[max(0, k - 1)], line[min(n_, k + 1)])  # up, out
    out = [part("tube", m, lv, [0, K.y, 0], points=K.rows([[0.5 * wide, -0.4 * thick], [0.52 * wide, 0.1 * thick], [0.2 * wide, 0.45 * thick], [0.0, thick], [-0.2 * wide, 0.45 * thick], [-0.52 * wide, 0.1 * thick], [-0.5 * wide, -0.4 * thick]]), path=K.rows([[0, y, r] for r, y in line]), count=count_, turn=[0, f"i * 360 / n + {phase:g}", 0])]
    for j in range(lobes_):
        t = (j + 0.35) / (lobes_ + 0.55)
        k = round(t * n_)
        up, over = T(k)
        for s in (-1, 1):
            fan_ = 48 - 10 * j
            out.append(lobe(K, (s * wide * 0.3, line[k][1], line[k][0] + 0.2 * thick), (s * B_(fan_) * 1.2, up / math.hypot(up, over) * A_(fan_), over / math.hypot(up, over) * A_(fan_) + 0.12), wide * (1.12 - 0.1 * j), wide * 0.3, thick * 0.85, m, NEAR if j % 2 else lv, count_, phase))
    return out


def table(rows, y):
    """What stands beside `y` in a table of (y, values...), eased from line to line."""
    if y <= rows[0][0]:
        return rows[0][1:]
    for a, b in zip(rows, rows[1:]):
        if y <= b[0]:
            u = (y - a[0]) / (b[0] - a[0])
            return tuple(p + (q - p) * u for p, q in zip(a[1:], b[1:]))
    return rows[-1][1:]


bell_ = lambda x, s: math.exp(-(x / s) ** 2)
step_ = lambda x: min(1.0, max(0.0, x)) ** 2 * (3 - 2 * min(1.0, max(0.0, x)))
net = lambda K, rows, m, lv=NEAR, thick=0.004, at=(0, 0, 0), **k: shell(len(rows[0]), [q for row in rows for q in K.rows(row)], K.v(thick), K.at(at), m, lv, **{"steps": 1, "hide": "back left right top bottom", **k})  # a carved surface: every point is given


def halves(K, rows, m, **k):
    """The same, cut down the middle: the net of the left half runs the other way, so that on both sides its triangles follow folds that fall to the middle."""
    mid = len(rows[0]) // 2
    return [net(K, [row[mid:] for row in rows], m, **k), net(K, [[row[c] for row in rows] for c in range(mid, -1, -1)], m, **k)]


def eased_(line, between=1):
    """The same outline with more points along its flow: for small things, where true arcs would cost too much."""
    q = [line[0], *line, line[-1]]
    out = []
    for k, (a, b, c, d) in enumerate(zip(q, q[1:], q[2:], q[3:])):
        for j in range(between + 1):
            u = j / (between + 1)
            out.append([max(0.0, 0.5 * (2 * b[n_] + (c[n_] - a[n_]) * u + (2 * a[n_] - 5 * b[n_] + 4 * c[n_] - d[n_]) * u * u + (3 * b[n_] - a[n_] - 3 * c[n_] + d[n_]) * u ** 3)) if n_ == 0 else b[n_] + (c[n_] - b[n_]) * u for n_ in (0, 1)])
    return out + [list(line[-1])]


def blob(K, a, b, line, m, lv=NEAR, wide=(1, 0, 0), across=1.0, flow=None, **k):
    """A turned body from a to b (points in units), as swelling as `line` says: (radius, share of the way). `across`: how much broader it is
    towards `wide` than it is thick."""
    unit_ = lambda v: [c / (math.sqrt(sum(d * d for d in v)) or 1.0) for c in v]
    cross_ = lambda u, v: [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
    long_ = math.dist(a, b)
    y = unit_([q - p for p, q in zip(a, b)])
    z = cross_(wide, y)
    if math.sqrt(sum(c * c for c in z)) < 1e-6:
        z = cross_((0, 0, 1), y) if abs(y[2]) < 0.9 else cross_((1, 0, 0), y)
    z = unit_(z)
    x = cross_(y, z)
    if abs(x[2]) > 0.999999:  # its broad side lies along z: two of the three turns fall together
        turn = [math.degrees(math.atan2(-z[1], y[1])), -90.0 if x[2] > 0 else 90.0, 0.0]
    else:
        turn = [math.degrees(math.atan2(y[2], z[2])), math.degrees(math.asin(max(-1.0, min(1.0, -x[2])))), math.degrees(math.atan2(x[1], x[0]))]
    line = [[r, s_ * long_] for r, s_ in line]
    flow = max(q[0] for q in line) > 0.03 if flow is None else flow
    return K.lathe(smooth(line) if flow else line, m, lv, a, oval=across, turn=[round(v, 4) for v in turn], **k)


def limb(K, points, m, lv=NEAR, many=4, **k):
    """A tapering, bending round thing (a horn, an arm, a lock of hair): `points` are (x, y, z, radius)."""
    line, out = through(points, many), []
    way = [[q[j] - p[j] for j in range(3)] for p, q in zip(line, line[1:])]
    bend = lambda u, v: math.acos(max(-1.0, min(1.0, sum(c * d for c, d in zip(u, v)) / (math.hypot(*u) * math.hypot(*v)))))
    close = max((bend(u, v) for u, v in zip(way, way[1:])), default=0.0) / 2  # how far two pieces must run into each other at their joint
    for a, b in zip(line, line[1:]):
        d = [b[j] - a[j] for j in range(3)]
        L = math.sqrt(sum(c * c for c in d))
        e = math.tan(close) * (a[3] + b[3]) * 1.02
        mid = [(a[j] + b[j]) / 2 for j in range(3)]
        out.append(K.cyl(max(a[3], 0.0008), L + e, m, lv, (mid[0], mid[1] - (L + e) / 2, mid[2]), top=max(b[3], 0.0008), turn=[round(math.degrees(math.atan2(math.hypot(d[0], d[2]), d[1])), 3), round(math.degrees(math.atan2(d[0], d[2])), 3), 0], **k))
    return out


EGG = ((0.0, 0.0), (0.72, 0.12), (1.0, 0.45), (0.8, 0.82), (0.0, 1.0))


D = Kit("dm")
under = lambda x="w": anchor("under", "hand", [0, 1.1, f"{x} / 2 + 0.1"], 180)
slim = fact("ratio", "Altura em diâmetros", "Height in diameters", "h / dm")
attic = lambda r=0.5: [[r + 0.09, 0.14], *torus(r + 0.09, 0.14, 0.17)[1:], [r + 0.06, 0.34], [r + 0.02, 0.4], [r + 0.03, 0.44], *torus(r + 0.03, 0.44, 0.1, 4)[1:], [r - 0.02, 0.56]]
PLINTH = lambda w=1.36: D.box(w, 0.14, w, "body", ALL, round=0.008)

# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.44, 0.45], [0.5, 0.8], [0.58, 0.96], [0.3, 0.97]], m), K.leaf([(0.43, 0.0, 0.15), (0.48, 0.24, 0.17), (0.54, 0.38, 0.12), (0.62, 0.42, 0.06), (0.65, 0.36, 0.03)], rows, m, lv, rib=rib, thick=0.035),
            K.leaf([(0.44, 0.25, 0.12), (0.5, 0.56, 0.14), (0.57, 0.71, 0.1), (0.66, 0.75, 0.05), (0.68, 0.69, 0.025)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.16, -0.16], [0, 0.03, 0.0], [0, 0.05, 0.08]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.round(("cyl", 0.085, 0.13), 4, 0.74, K.high(0.78), m, lv, phase=45, tilt=0, let=dict(a0="i * 90 + 45")) and
            K.cyl(0.085, 0.14, m, lv, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich=True):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    out = [K.lathe([["%s * 0.5" % K.u, K.v(base)], [K.v(0.495), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42), f"{K.v(base)} + {shaft}"]], m, ALL)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.6, 0.15], [0.655, 0.2], [0.655, 0.27], [0.6, 0.32], [0.55, 0.36], [0.59, 0.4], [0.59, 0.45], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.6, 0.38], [0.55, 0.42], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = 20 if order == 1 else 24
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.03, f"({shaft}) * {hi - lo:.3f}", 0.03, m, NEAR, [f"{K.v((a + b) / 2 - 0.001)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.001)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.44, 0.02], [0.44, 0.06], [0.52, 0.17], [0.62, 0.27], [0.635, 0.32], [0.4, 0.33]], m, MID), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.02], [0.45, 0.07], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.44, 0.45], [0.5, 0.8], [0.58, 0.96], [0.3, 0.97]], m), K.leaf([(0.43, 0.0, 0.15), (0.48, 0.24, 0.17), (0.54, 0.38, 0.12), (0.62, 0.42, 0.06), (0.65, 0.36, 0.03)], rows, m, lv, rib=rib, thick=0.035),
            K.leaf([(0.44, 0.25, 0.12), (0.5, 0.56, 0.14), (0.57, 0.71, 0.1), (0.66, 0.75, 0.05), (0.68, 0.69, 0.025)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.16, -0.16], [0, 0.03, 0.0], [0, 0.05, 0.08]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, lv, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich=True):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    out = [K.lathe([["%s * 0.5" % K.u, K.v(base)], [K.v(0.495), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42), f"{K.v(base)} + {shaft}"]], m, ALL)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.6, 0.15], [0.655, 0.2], [0.655, 0.27], [0.6, 0.32], [0.55, 0.36], [0.59, 0.4], [0.59, 0.45], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.6, 0.38], [0.55, 0.42], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = 20 if order == 1 else 24
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.03, f"({shaft}) * {hi - lo:.3f}", 0.03, m, NEAR, [f"{K.v((a + b) / 2 - 0.001)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.001)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.44, 0.02], [0.44, 0.06], [0.52, 0.17], [0.62, 0.27], [0.635, 0.32], [0.4, 0.33]], m, MID), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.02], [0.45, 0.07], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.44, 0.45], [0.5, 0.8], [0.58, 0.96], [0.3, 0.97]], m), K.leaf([(0.43, 0.0, 0.15), (0.48, 0.24, 0.17), (0.54, 0.38, 0.12), (0.62, 0.42, 0.06), (0.65, 0.36, 0.03)], rows, m, lv, rib=rib, thick=0.035),
            K.leaf([(0.44, 0.25, 0.12), (0.5, 0.56, 0.14), (0.57, 0.71, 0.1), (0.66, 0.75, 0.05), (0.68, 0.69, 0.025)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.16, -0.16], [0, 0.03, 0.0], [0, 0.05, 0.08]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, lv, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich=True):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    out = [K.lathe([["%s * 0.5" % K.u, K.v(base)], [K.v(0.495), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42), f"{K.v(base)} + {shaft}"]], m, ALL)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.6, 0.15], [0.655, 0.2], [0.655, 0.27], [0.6, 0.32], [0.55, 0.36], [0.59, 0.4], [0.59, 0.45], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.6, 0.38], [0.55, 0.42], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = 20 if order == 1 else 24
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.03, f"({shaft}) * {hi - lo:.3f}", 0.03, m, NEAR, [f"{K.v((a + b) / 2 - 0.001)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.001)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.44, 0.02], [0.44, 0.06], [0.52, 0.17], [0.62, 0.27], [0.635, 0.32], [0.4, 0.33]], m, MID), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.02], [0.45, 0.07], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.43, 0.0, 0.15), (0.49, 0.28, 0.17), (0.6, 0.42, 0.09), (0.65, 0.35, 0.03)], rows, m, lv, rib=rib, thick=0.035),
            K.leaf([(0.44, 0.25, 0.12), (0.51, 0.6, 0.14), (0.63, 0.75, 0.08), (0.68, 0.68, 0.025)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich=True):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    out = [K.lathe([["%s * 0.5" % K.u, K.v(base)], [K.v(0.495), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42), f"{K.v(base)} + {shaft}"]], m, MID), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = 20 if order == 1 else 24
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.03, f"({shaft}) * {hi - lo:.3f}", 0.03, m, NEAR, [f"{K.v((a + b) / 2 - 0.001)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.001)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.43, 0.0, 0.15), (0.49, 0.28, 0.17), (0.6, 0.42, 0.09), (0.65, 0.35, 0.03)], rows, m, lv, rib=rib, thick=0.035),
            K.leaf([(0.44, 0.25, 0.12), (0.51, 0.6, 0.14), (0.63, 0.75, 0.08), (0.68, 0.68, 0.025)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich=True):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    out = [K.lathe([["%s * 0.5" % K.u, K.v(base)], [K.v(0.495), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42), f"{K.v(base)} + {shaft}"]], m, MID), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = 20 if order == 1 else 24
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.03, f"({shaft}) * {hi - lo:.3f}", 0.03, m, NEAR, [f"{K.v((a + b) / 2 - 0.001)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.001)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.43, 0.0, 0.15), (0.49, 0.28, 0.17), (0.6, 0.42, 0.09), (0.65, 0.35, 0.03)], rows, m, lv, rib=rib, thick=0.035),
            K.leaf([(0.44, 0.25, 0.12), (0.51, 0.6, 0.14), (0.63, 0.75, 0.08), (0.68, 0.68, 0.025)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    out = [K.lathe([["%s * 0.5" % K.u, K.v(base)], [K.v(0.495), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42), f"{K.v(base)} + {shaft}"]], m, MID), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.03, f"({shaft}) * {hi - lo:.3f}", 0.03, m, NEAR, [f"{K.v((a + b) / 2 - 0.001)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.001)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    out = [K.lathe([["%s * 0.5" % K.u, K.v(base)], [K.v(0.495), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42), f"{K.v(base)} + {shaft}"]], m, MID), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.055, f"({shaft}) * {hi - lo:.3f}", 0.03, m, NEAR, [f"{K.v((a + b) / 2 - 0.001)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.001)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    out = [K.lathe([["%s * 0.5" % K.u, K.v(base)], [K.v(0.495), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42), f"{K.v(base)} + {shaft}"]], m, MID), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.055, f"({shaft}) * {hi - lo:.3f}", 0.03, m, NEAR, [f"{K.v((a + b) / 2 - 0.001)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.001)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    out = [K.lathe([["%s * 0.5" % K.u, K.v(base)], [K.v(0.495), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42), f"{K.v(base)} + {shaft}"]], m, MID), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.055, f"({shaft}) * {hi - lo:.3f}", 0.03, m, NEAR, [f"{K.v((a + b) / 2 - 0.001)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.001)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    out = [K.lathe([["%s * 0.5" % K.u, K.v(base)], [K.v(0.495), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42), f"{K.v(base)} + {shaft}"]], m, MID), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.055, f"({shaft}) * {hi - lo:.3f}", 0.03, m, NEAR, [f"{K.v((a + b) / 2 - 0.001)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.001)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 15) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 15) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ what several of them share


def cluster(circles, seg=0):
    """The plan of round shafts grown together, circles (x, y, r) round the origin. `seg`: straight pieces for each arc; 0 leaves true arcs."""
    reach = lambda t, c: (lambda b, q: b + math.sqrt(q) if q >= 0 else -1)(c[0] * math.cos(t) + c[1] * math.sin(t), c[2] ** 2 - (c[0] * math.sin(t) - c[1] * math.cos(t)) ** 2)
    N, best = 2880, []
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        best.append(max(range(len(circles)), key=lambda j: reach(t, circles[j])))
    cuts = [k for k in range(N) if best[k] != best[k - 1]] or [0]
    out = []
    for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
        c = circles[best[a]]
        ends = [(reach(t, c) * math.cos(t) - c[0], reach(t, c) * math.sin(t) - c[1]) for t in (2 * math.pi * a / N, 2 * math.pi * b / N)] if len(cuts) > 1 else [(c[2], 0), (c[2], 0)]
        t0, t1 = (math.atan2(y, x) for x, y in ends)
        turn = (t1 - t0) % (2 * math.pi) or 2 * math.pi
        many = seg or max(1, math.ceil(turn / math.radians(100)))
        for j in range(many):
            t = t0 + turn * j / many
            out.append([c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t)] + ([] if seg else [0, c[2] * (1 - math.cos(turn / many / 2))]))
    return out


def corinthian(K, m="body", rib=0.0, rows=8, lv=MID, high=1.1):
    """A bell with two rows of leaves, four scrolls and a hollow-sided plate; 1.1 high on a shaft of 0.42."""
    abacus = [q for j in range(4) for q in (lambda c, s_: [[0.7 * c - 0.54 * s_, 0.7 * s_ + 0.54 * c, 0, 0], [0.54 * c - 0.7 * s_, 0.54 * s_ + 0.7 * c, 0, -0.09]])(math.cos(math.radians(90 * j)), math.sin(math.radians(90 * j)))]
    return [K.lathe([[0.43, 0], [0.45, 0.6], [0.58, 0.97]], m), K.leaf([(0.45, 0.0, 0.12), (0.51, 0.28, 0.155), (0.62, 0.43, 0.08), (0.68, 0.35, 0.02)], rows, m, lv, rib=max(rib, 0.3), thick=0.035),
            K.leaf([(0.46, 0.25, 0.1), (0.54, 0.62, 0.13), (0.67, 0.77, 0.07), (0.72, 0.69, 0.02)], rows, m, lv, phase=f"{180 / rows}", rib=rib, thick=0.035),
            K.round(("tube", 0.05, [[0, -0.42, -0.24], [0, -0.1, -0.12], [0, 0.04, 0.03]]), 4, 0.72, K.high(0.9), m, NEAR, phase=45, section="flat", thick=0.05), K.cyl(0.085, 0.14, m, NEAR, [f"{K.v(0.74)} * sin(i * 90 + 45)", 0.8, f"{K.v(0.74)} * cos(i * 90 + 45)"], count=4, turn=[0, "i * 90 + 45", 90]), K.plan(abacus, 0.13, m, ALL, (0, 0.97, 0)), K.round(("box", 0.14, 0.13, 0.06), 4, 0.6, K.high(0.97), m, NEAR)]


def order_column(K, tall, order, m="body", rich="1"):
    """A classical column whose foot is at K.y: order 0 plain, 1 Doric, 2 Ionic, 3 Corinthian. `tall` is a formula, the unit its diameter."""
    base = 0 if order == 1 else 0.5
    head = {0: 0.5, 1: 0.52, 2: 0.52, 3: 1.1}[order]
    top_y = f"{K.y} + {tall} - {K.v(head)}"
    T = Kit(K.u, top_y)
    shaft = f"({tall}) - {K.v(base + head)}"
    body = lambda cut: [["%s * %s" % (K.u, 0.5 - cut), K.v(base)], [K.v(0.495 - cut), f"{K.v(base)} + ({shaft}) * 0.35"], [K.v(0.42 - cut), f"{K.v(base)} + {shaft}"]]
    out = [K.lathe(body(0), m, NEAR if order else MID, when=f"!({rich})" if order else None), *([K.lathe(body(0.032), m, NEAR, when=rich), K.lathe(body(0), m, [1, 1])] if order else []), K.cyl(0.49, shaft, m, FAR, (0, base, 0), top=0.42)]
    if base:
        out += [K.box(1.32, 0.15, 1.32, m, ALL, round=0.008), K.lathe([[0.61, 0.15], [0.655, 0.23], [0.61, 0.31], [0.55, 0.36], [0.59, 0.43], [0.5, 0.5]] if order else [[0.6, 0.15], [0.66, 0.22], [0.66, 0.31], [0.57, 0.4], [0.5, 0.5]], m, MID)]
    if order and rich:
        flutes = f"({rich}) ? {20 if order == 1 else 24} : 0"
        for lo, hi, a, b in ((0.0, 0.35, 0.5, 0.495), (0.35, 0.985, 0.495, 0.4215)):
            out.append(K.box(0.05, f"({shaft}) * {hi - lo:.3f}", 0.07, m, NEAR, [f"{K.v((a + b) / 2 - 0.034)} * sin(i * 360 / n)", f"{K.high(base)} + ({shaft}) * {lo}", f"{K.v((a + b) / 2 - 0.034)} * cos(i * 360 / n)"], count=flutes, turn=[f"-atan2({K.v(a - b)}, ({shaft}) * {hi - lo:.3f})", "i * 360 / n", 0], hide="top bottom back"))
    if order < 2:
        out += [T.lathe([[0.42, 0.0], [0.46, 0.03], [0.46, 0.09], [0.43, 0.11], [0.44, 0.16], [0.6, 0.27], [0.62, 0.32], [0.4, 0.33]] if order == 0 else [[0.42, 0.0], [0.445, 0.05], [0.53, 0.17], [0.63, 0.3], [0.5, 0.33]], m, NEAR), T.cyl(0.42, 0.33, m, [1, 1], top=0.62), T.box(1.32, head - 0.32, 1.32, m, ALL, (0, 0.32, 0), round=0.006)]
    if order == 2:
        curl = [[0.2 * (1 - k / 14) * math.cos(math.radians(90 - 50 * k)), 0.2 * (1 - k / 14) * math.sin(math.radians(90 - 50 * k)), 0] for k in range(13)]
        out += [T.lathe([[0.42, 0.0], [0.45, 0.05], [0.43, 0.1], [0.53, 0.22], [0.54, 0.3]], m, MID), T.box(1.08, 0.16, 0.94, m, ALL, (0, 0.27, 0), round=0.006), T.cyl(0.2, 0.96, m, ALL, [f"{sx} * {K.v(0.52)}", -0.25, 0], count=2, turn=[90, 0, 0]),
                *[T.tube(0.022, [[q * a, b, 0] for a, b, _ in curl], m, NEAR, [f"{q} * {K.v(0.52)}", 0.23, f"{sx} * {K.v(0.485)}"], count=2, section="square") for q in (-1, 1)], T.box(1.2, head - 0.42, 1.12, m, ALL, (0, 0.42, 0), round=0.006)]
    if order == 3:
        out += corinthian(T, m)
    return out


# ------------------------------------------------------------------ Egypt: the shaft is a bundle of stems, the capital the flower
yc = "yl"
cap = Kit("dm", yc)
FLARE = Bell([[0.43, -0.02], [0.45, 0.16], [0.475, 0.34], [0.53, 0.52], [0.63, 0.7], [0.78, 0.85], [0.86, 0.905], [0.865, 0.955], [0.82, 1.0], [0.3, 1.005]], 0, 7, 8, 9)
BUD = Bell([[0.43, -0.02], [0.5, 0.0], [0.565, 0.12], [0.58, 0.3], [0.55, 0.55], [0.47, 0.82], [0.42, 1.0], [0.25, 1.0]], 0, 6, 7)


def fan_lines(bell, foot, top, spread, lines_, r=0.0105, off=0.002, steps=5):
    """Ribs that open like the hair of a papyrus head, from one point to the rim."""
    out = []
    for k in range(lines_):
        a = spread * (2 * k / (lines_ - 1) - 1)
        out.append([bell.at(a * (0.12 + 0.88 * (s_ / steps) ** 1.15), foot + (top - foot) * s_ / steps, off) for s_ in range(steps + 1)])
    return out


def papyrus():
    b = FLARE
    out = [cap.lathe(smooth([[q[0], q[1]] for q in ([0.43, -0.02], [0.45, 0.16], [0.475, 0.34], [0.53, 0.52], [0.63, 0.7], [0.78, 0.85], [0.86, 0.905], [0.865, 0.955], [0.82, 1.0], [0.3, 1.005])], 7, 8), "body", MID), cap.lathe([[0.43, -0.02], [0.48, 0.36], [0.62, 0.7], [0.86, 0.92], [0.82, 1.0], [0.3, 1.0]], "body", FAR)]
    # eight great heads of papyrus, their hair fanning out under the rim, and between them the slender buds
    out += [wire(cap, line, 0.0105, "body", NEAR, 8) for k, line in enumerate(fan_lines(b, 0.4, 0.895, 19.5, 11))]
    for ph, foot, high, w_ in ((0, 0.03, 0.47, 0.105), (22.5, 0.0, 0.64, 0.075)):
        lean = b.lean(foot + high * 0.45)
        out.append(lobe(cap, b.at(0, foot, -0.008), (0, A_(lean), B_(lean)), high, w_, 0.034, "paint", MID, 8, ph, form=POINT))
        for q in (0.2, 0.4, 0.6):  # the veins of the sheath, as chevrons
            y, a = foot + high * q, math.degrees(w_ * (1 - q * 0.9) / b.r(foot + high * q))
            out.append(wire(cap, [[b.r(y) * B_(-a), y + 0.0, b.r(y) * A_(a) + 0.012], [0, y + high * 0.16, b.r(y + high * 0.16) + 0.034], [b.r(y) * B_(a), y + 0.0, b.r(y) * A_(a) + 0.012]], 0.0065, "paint", NEAR, 8, ph))
    out += [wire(cap, through([b.at(a, y, 0.006) for a, y in side], 3), 0.013, "paint2", NEAR, 8, 11.25) for side in ([(-1.6, 0.02), (-2.2, 0.3), (-5.5, 0.52), (-11, 0.66)], [(1.6, 0.02), (2.2, 0.3), (5.5, 0.52), (11, 0.66)])]
    return out


def stems(low, high, many=20, r=0.44, size=0.066, m="body"):
    """The stems that rise out of the ties: round reeds side by side."""
    return [cap.cyl(size, high - low, m, MID, [f"dm * {r} * sin(i * {360 / many})", low, f"dm * {r} * cos(i * {360 / many})"], count=many), cap.cyl(r + size * 0.8, high - low, m, FAR, (0, low, 0))]


ties = lambda y, m="body", many=5, r=0.445: [cap.lathe(smooth([[r - 0.03, y + 0.062 * k], [r + 0.026, y + 0.062 * k + 0.004], [r + 0.026, y + 0.062 * k + 0.05], [r - 0.03, y + 0.062 * k + 0.054]]), "paint" if k % 2 else m, NEAR) for k in range(many)] + [cap.cyl(r + 0.02, 0.062 * many, m, FROM_MID, (0, y, 0))]
# signs of the registers, in heights of the band: reeds, a papyrus, birds, a star flower, a vase, a feather; ornament, not writing
SIGN = dict(bird=[[-0.36, 0.3, 0.05], [-0.5, 0.16, 0.02], [-0.3, 0.2, 0.05], [-0.1, 0.14, 0.05], [-0.09, 0.0], [0.02, 0.0], [-0.0, 0.14, 0.05], [0.12, 0.2, 0.1], [0.2, 0.42, 0.08], [0.19, 0.6, 0.05], [0.33, 0.66, 0.01], [0.17, 0.78, 0.08], [0.06, 0.7, 0.06], [0.05, 0.52, 0.08]],
            plant=[[-0.025, 0.0], [0.025, 0.0], [0.03, 0.42, 0.05], [0.1, 0.5, 0.05], [0.27, 0.8, 0.03], [0.0, 0.88, 0.2], [-0.27, 0.8, 0.03], [-0.1, 0.5, 0.05], [-0.03, 0.42, 0.05]],
            vase=[[-0.1, 0.0, 0.02], [0.1, 0.0, 0.02], [0.2, 0.3, 0.15], [0.09, 0.56, 0.08], [0.15, 0.74, 0.01], [-0.15, 0.74, 0.01], [-0.09, 0.56, 0.08], [-0.2, 0.3, 0.15]],
            feather=[[-0.03, 0.0], [0.03, 0.0], [0.12, 0.16, 0.1], [0.13, 0.62, 0.12], [0.02, 0.9, 0.05], [-0.09, 0.8, 0.04], [-0.05, 0.4, 0.1]],
            disc=[[0.0, 0.3, 0, 0.0497 * 2], [0.24, 0.54, 0, 0.0497 * 2], [0.0, 0.78, 0, 0.0497 * 2], [-0.24, 0.54, 0, 0.0497 * 2]])


def register(y, high, names, per, m="body"):
    """A band of relief round the shaft at the height `y` (a formula, `t_` tells which band): signs stand on a line, looking outwards."""
    out = []
    for k, name in enumerate(names):
        out.append(prism("dm * 0.03", [[f"dm * {high * q[0]:.4f}", f"dm * {high * q[1]:.4f}", *[f"dm * {high * v:.4f}" for v in q[2:]]] for q in SIGN[name]], [f"(r_ - dm * 0.003) * sin(q)", "y_", "(r_ - dm * 0.003) * cos(q)"], m, NEAR, let=dict(b="floor(i / %d)" % per, y_=y.replace("t_", "b"), r_=f"rs - (y_ + dm * {high / 2} - ys_) * thin", q=f"(i % {per} + {k / len(names)}) * {360 / per}"), count=f"carved ? regs * {per} : 0", turn=["-atan2(thin, 1)", "q", 0]))
    return out


line_ = lambda dy, r_=0.011, m="body": lathe([["rl - dm * 0.01", f"-dm * {r_}"], [f"rl + dm * {r_ * 0.9}", 0, 9], ["rl - dm * 0.01", f"dm * {r_}"]], [0, f"yb_ + dm * {dy}", 0], m, MID, let=dict(yb_="y1 + step_ * i", rl=f"rs - (yb_ + dm * {dy} - ys_) * thin"), count="carved ? regs : 0")
zig = lambda dy, high: [tube("dm * 0.0095", [[f"(rl + dm * 0.001) * {B_(a):.5f}", f"dm * {dy + (high if k % 2 else 0):.4f}", f"(rl + dm * 0.001) * {A_(a):.5f}"] for k, a in enumerate([-15, -7.5, 0, 7.5, 15])], [0, "yb_", 0], "body", NEAR, let=dict(yb_="y1 + step_ * floor(i / 12)", rl=f"rs - (yb_ + dm * {dy + high / 2} - ys_) * thin"), count="carved ? regs * 12 : 0", turn=[0, "(i % 12) * 30", 0])]
foot_ = Bell([[0.41, 0.2], [0.44, 0.27], [0.49, 0.48], [0.5, 0.72]], 0)
egyptian = recipe("column_egyptian", "Egyptian column", M + "halls with shafts of 0.80 to 3.50 m across and 5 to 21 m high, 4.5 to 7 diameters; the shaft is drawn in at its foot, swells and thins out upwards; five ties hold the stems under the flower, bands of relief run round the shaft", ["dm * 1.73", "h", "dm * 1.73"],
    [W(0.95, 0.3, 3.5), H(5.6, 1.8, 21), choice("form", "Capitel", "Capital", "papyrus", ("papyrus", "Papiro aberto", "Open papyrus"), ("bud", "Papiro em botão", "Papyrus bud"), ("palm", "Palmeira", "Palm")), switch("carved", "Registros em relevo", "Bands of relief", True), STONE("sandstone"), PAINT("sandstone_light", "Bainhas e folhas", "Sheaths and leaves"), PAINT("sandstone_light", "Hastes finas", "Slender stems", "paint2", "form != 1")],
    [D.lathe(smooth([[0.72, 0], [0.76, 0.02], [0.765, 0.17], [0.72, 0.2], [0.3, 0.2]], 1, 2, 3), "body", MID), D.cyl(0.755, 0.2, "body", FAR),
     # the shaft: drawn in at the foot, then one slow line up to the ties
     D.lathe([[0.405, 0.19], [0.44, 0.27, "9"], [0.492, 0.48, "9"], [0.5, 0.8, "9"], ["dm * 0.43", "yl"]], "body", MID, grain="x"), D.lathe([[0.41, 0.19], [0.5, 0.6], ["dm * 0.43", "yl"]], "body", FAR, grain="x"),
     lobe(D, foot_.at(0, 0.2, -0.012), (0, 1, 0.13), 0.66, 0.118, 0.034, "paint", MID, 12, form=POINT), lobe(D, foot_.at(0, 0.2, 0.004), (0, 1, 0.13), 0.42, 0.062, 0.034, "paint", NEAR, 12, form=POINT), lobe(D, foot_.at(0, 0.2, -0.018), (0, 1, 0.13), 0.42, 0.075, 0.034, "body", NEAR, 12, 15, form=POINT),
     # registers of relief, as many as the height has room for
     line_(-0.02), line_(0.02), line_(0.44), line_(0.48), line_(0.6), line_(0.64), zig(0.51, 0.06), register("y1 + step_ * t_ + dm * 0.03", 0.4, ("plant", "bird", "vase", "feather", "bird", "disc"), 4),
     on("form == 0", [papyrus(), stems(-0.36, 0.02), ties(-0.7), cap.box(0.66, 0.36, 0.66, "body", ALL, (0, 0.985, 0), round=0.012)]),
     on("form == 1", [cap.lathe(smooth([[0.43, -0.02], [0.5, 0.0], [0.565, 0.12], [0.58, 0.3], [0.55, 0.55], [0.47, 0.82], [0.42, 1.0], [0.25, 1.0]], 6), "body", MID), cap.lathe([[0.45, 0], [0.58, 0.25], [0.42, 1.0]], "body", FAR), stems(-0.36, 0.02), ties(-0.7),
         [wire(cap, through([BUD.at(a, y, 0.004) for a, y in ((0, 0.02), (0, 0.3), (0, 0.65), (0, 0.98))], 3), 0.02, "body", MID, 16)], *[lobe(cap, BUD.at(0, y0, -0.012), (0, 1, z), q, w_, 0.034, "paint", MID, 8, ph, form=POINT) for y0, z, q, w_, ph in ((0.04, 0.03, 0.5, 0.13, 0), (0.03, 0.04, 0.38, 0.085, 22.5))], cap.box(0.86, 0.36, 0.86, "body", ALL, (0, 0.985, 0), round=0.012)]),
     on("form == 2", [cap.cyl(0.43, 1.0, "body", MID, (0, -0.02, 0), top=0.5), cap.lathe([[0.44, 0], [0.5, 0.55], [0.8, 0.96], [0.4, 0.98]], "body", FAR), ties(-0.34),
         # nine fronds: a rib as thick as a finger, the blade ribbed on both sides, the tip bent over
         [part("tube", "body", MID, [0, cap.y, 0], points=cap.rows([[0.15, -0.012], [0.15, 0.006], [0.03, 0.02], [0.0, 0.05], [-0.03, 0.02], [-0.15, 0.006], [-0.15, -0.012]]), path=cap.rows([[0, y, r] for r, y in through([(0.445, -0.02), (0.462, 0.3), (0.52, 0.6), (0.65, 0.84), (0.78, 0.9), (0.84, 0.82)], 4)]), count=9, turn=[0, "i * 40", 0])],
         [wire(cap, [[s_ * (0.03 + 0.115 * u), y0 + 0.13 * u + 0.0, Bell([[0.445, -0.02], [0.462, 0.3], [0.52, 0.6], [0.65, 0.84], [0.78, 0.9]]).r(y0 + 0.13 * u) + 0.016 - 0.008 * u] for u in (0.0, 0.5, 1.0)], 0.0085, "paint2", NEAR, 9) for s_ in (-1, 1) for y0 in (0.04, 0.13, 0.22, 0.31, 0.4, 0.49, 0.58, 0.67)], cap.box(0.7, 0.36, 0.7, "body", ALL, (0, 0.985, 0), round=0.012)])],
    dict(dm="clamp(w, h / 7.5, h / 4.8)", yl="h - dm * 1.345", thin="dm * 0.07 / (yl - dm * 0.8)", rs="dm * 0.5", ys_="dm * 0.8", y0_="dm * 1.05", yh_="yl - dm * (form == 2 ? 0.5 : 0.85)", regs="max(1, round((yh_ - y0_) / (dm * 0.95)))", step_="(yh_ - y0_) / regs", y1="y0_ + (step_ - dm * 0.66) / 2"), loose=True, over="dm * 0.05", facts=[slim, fact("bands", "Registros", "Bands of relief", "carved ? regs : 0")], anchors=[under("dm * 1.5")])

# ------------------------------------------------------------------ Persia: a bell of leaves, a fluted shaft, drooping leaves, a cup, scrolls on all four sides, and two bulls
def scallop(r, many, deep, fillet=0.16):
    """The plan of a shaft with round flutes and narrow fillets, on true arcs."""
    out = []
    for k in range(many):
        a, b = 360 / many * k, 360 / many * (k + fillet)
        out += [[r * A_(a), r * B_(a), 0, 0], [r * A_(b), r * B_(b), 0, -deep]]
    return out


def half_lobe(K, foot, lean, long_, wide, thick, m, count_, phase=0.0, form=PETAL, lv=NEAR, down=False):
    """A swelling leaf of which only the outer half is carved: its foot at `foot` (radius, height), leaning outwards by `lean` degrees."""
    line = [[thick * a, long_ * b] for a, b in form]
    a = f"(i * 360 / {count_} + {phase:g})"
    return K.lathe(line, m, lv, [f"{K.v(foot[0])} * sin({a})", K.high(foot[1]), f"{K.v(foot[0])} * cos({a})"], sweep=180, oval=wide / thick, count=count_, turn=[-lean, f"{a} + 180", 0])


MUZZLE = ((0.485, 0.06, 0.97, 0.9, 0.87), (0.505, 0.105, 1.005, 0.88, 0.845), (0.54, 0.145, 1.035, 0.86, 0.825), (0.59, 0.166, 1.05, 0.85, 0.8), (0.64, 0.163, 1.045, 0.84, 0.775), (0.7, 0.149, 1.018, 0.82, 0.74), (0.76, 0.157, 1.006, 0.79, 0.7), (0.82, 0.178, 1.01, 0.76, 0.64), (0.88, 0.2, 1.02, 0.74, 0.6), (0.94, 0.222, 1.03, 0.73, 0.58), (1.0, 0.23, 1.035, 0.73, 0.56), (1.06, 0.222, 1.028, 0.73, 0.55), (1.12, 0.19, 0.985, 0.73, 0.55), (1.165, 0.13, 0.9, 0.72, 0.56), (1.19, 0.06, 0.8, 0.72, 0.62))  # the bull's head at each height: half width, front, middle, back
twice = dict(count=2, turn=[0, "i * 180", 0])  # two bulls, back to back


def on_muzzle(q, y, off=0.0):
    """A point of the head, `q` degrees from its front; broad and flat before and at the cheeks."""
    w, f, c, g = table(MUZZLE, y)
    s, k = B_(q), A_(q)
    e = 0.74
    return [c + ((f - c) if k > 0 else (c - g)) * math.copysign(abs(k) ** e, k) + off * k, y, w * math.copysign(abs(s) ** e, s) + off * s]


def bull_head(K, m):
    """One carved surface: brow, eyes in their hollows, cheeks, folds above the muzzle, nostrils, mouth; then lids, horns and ears."""
    heights = (0.485, 0.505, 0.525, 0.538, 0.547, 0.558, 0.578, 0.599, 0.62, 0.643, 0.667, 0.685, 0.702, 0.719, 0.736, 0.753, 0.77, 0.8, 0.86, 0.92, 0.96, 1.0, 1.035, 1.07, 1.12, 1.19)
    half, rows = (0, 12, 23, 33, 43, 53, 63, 75, 90, 108, 130, 155, 180), []
    for y in heights:
        row = []
        for q in [*half[::-1], *[-a for a in half[1:]]]:
            x, _, z = on_muzzle(q, y)
            a, fore = abs(z), step_((A_(q) - 0.1) / 0.5)
            u, v = x - 0.945, y - 0.985
            d = -0.022 * bell_(u, 0.062) * bell_(v, 0.05) * step_(a / 0.1) + 0.02 * bell_(v - 0.072 + 0.3 * abs(u), 0.022) * bell_(u + 0.005, 0.085) * step_(a / 0.1)
            d -= 0.034 * bell_(a - 0.098, 0.027) * bell_(y - 0.618, 0.024) * fore
            d += 0.012 * bell_(a - 0.105, 0.05) * bell_(y - 0.655, 0.022) * fore
            d -= 0.017 * bell_(y - 0.547 - 0.05 * (1.04 - x), 0.009) * step_((x - 0.86) / 0.06)
            d += 0.009 * fore * sum(bell_(y - k + 0.9 * a * a, 0.0095) for k in (0.702, 0.736, 0.77))
            d += 0.016 * bell_(x - 0.77, 0.08) * bell_(y - 0.85, 0.08) * step_(a / 0.12)
            row.append(on_muzzle(q, y, d))
        rows.append(row)
    out = [net(K, rows, m, **twice)]
    S = lambda path, rings, lv=NEAR, **k: out.append(K.skin(path, rings, m, lv, **{**twice, **k}))
    side_ = lambda x, y, off: (lambda q: on_muzzle(q, y, off))(min(range(-0, 95), key=lambda q: abs(on_muzzle(q, y)[0] - x)))
    for s in (-1, 1):
        at = lambda x, y, off: (lambda p: (p[0], p[1], s * p[2]))(side_(x, y, off))
        S([at(0.945, 0.985, -0.03), at(0.945, 0.985, -0.004), at(0.945, 0.984, 0.012)], [[0.046, 0.042], [0.036, 0.034], [0.006, 0.006]], around=12, steps=2, hide="bottom")  # the eye
        for up, w_, line in ((1, 0.011, ((0.885, 0.972), (0.905, 1.017), (0.945, 1.035), (0.985, 1.017), (1.008, 0.972))), (-1, 0.008, ((0.887, 0.972), (0.91, 0.945), (0.945, 0.934), (0.98, 0.945), (1.006, 0.972)))):  # its lids
            S([at(x, y, 0.001) for x, y in line], [[w_ * 0.4, 0.006], [w_, 0.016], [w_ * 1.15, 0.018], [w_, 0.016], [w_ * 0.4, 0.006]], around=6, steps=2, hide="bottom top")
        rim = [on_muzzle(q, y, 0.002) for q, y in ((20, 0.603), (17, 0.625), (23, 0.65), (36, 0.654), (47, 0.637), (50, 0.61))]
        S([(x, y, s * z) for x, y, z in rim], [[0.005, 0.005], [0.011, 0.012], [0.012, 0.014], [0.012, 0.014], [0.011, 0.012], [0.004, 0.005]], around=6, steps=2, hide="bottom top")
        S([at(x, y, 0.0) for x, y in ((0.99, 0.915), (0.985, 0.86), (0.995, 0.8), (1.0, 0.74))], [[0.004, 0.005], [0.0075, 0.009], [0.0075, 0.009], [0.004, 0.005]], around=4, steps=2, hide="bottom top")  # straps of the halter
        S([at(x, y, 0.0) for x, y in ((0.985, 0.86), (0.93, 0.845), (0.86, 0.868), (0.78, 0.872))], [[0.004, 0.005], [0.0075, 0.009], [0.0075, 0.009], [0.004, 0.005]], around=4, steps=2, hide="bottom top")
        S([(0.8, 1.075, s * 0.06), (0.865, 1.105, s * 0.19), (0.935, 1.135, s * 0.288), (1.05, 1.18, s * 0.345), (1.175, 1.245, s * 0.362), (1.275, 1.312, s * 0.352), (1.3, 1.332, s * 0.348)], [[0.08, 0.07], [0.078, 0.072], [0.068, 0.066], [0.05, 0.05], [0.034, 0.034], [0.018, 0.018], [0.004, 0.004]], MID, around=10, steps=2, hide="bottom")  # horn
        shape_ = ((0.036, 0.034, 0.034), (0.038, 0.02, 0.03), (0.066, 0.004, 0.026), (0.074, 0.003, 0.022), (0.044, 0.003, 0.016), (0.004, 0.003, 0.004))  # the ear: thin, its hollow to the outside
        S([(0.765, 1.03, s * 0.17), (0.752, 1.12, s * 0.232), (0.738, 1.2, s * 0.277), (0.72, 1.3, s * 0.32), (0.7, 1.385, s * 0.343), (0.69, 1.425, s * 0.35)], [[w_, *(e if s > 0 else e[::-1])] for w_, *e in shape_], MID, around=10, steps=2, cup=s * 0.8, hide="bottom")
        S([(0.775, 1.045, s * 0.175), (0.785, 1.055, s * 0.232), (0.788, 1.058, s * 0.262)], [[0.046, 0.046], [0.044, 0.044], [0.006, 0.006]], around=10, steps=2, hide="bottom")
    return out


NECK = ((0.02, 0.54, 0.33, 0.31), (0.12, 0.54, 0.385, 0.385), (0.36, 0.55, 0.395, 0.4), (0.58, 0.55, 0.345, 0.36), (0.78, 0.53, 0.3, 0.272), (0.96, 0.525, 0.267, 0.228), (1.1, 0.585, 0.2, 0.185), (1.175, 0.655, 0.1, 0.1))  # breast and neck: height, middle, half length, half width


def turned(K, line, m, lv=MID, around=28, **k):
    """A round moulding with soft edges, (radius, height) from its foot upwards; its ends stand inside other pieces."""
    return K.skin([(0, y, 0) for _, y in line], [[r_, r_] for r_, _ in line], m, lv, **{"around": around, "steps": 1, "hide": "bottom top", **k})


def leaf_ring(K, line, wide, m, count_, phase=0.0, thick=0.045):
    """Rounded leaves with a rib on a turned body. `line`: (radius, height) of that body from the foot of the leaf to its tip; `wide`: half a
    leaf's width at each of these."""
    rows = []
    for k, (r_, y) in enumerate(line):
        end = 0.0 if k in (0, len(line) - 1) else 1.0
        rows.append([[x * wide[k], y, r_ - (x * wide[k]) ** 2 / (2 * r_) + thick * (d * end - 0.12)] for x, d in ((-1, 0.0), (-0.66, 0.78), (0, 1.0), (0.66, 0.78), (1, 0.0))])
    if line[0][1] > line[-1][1]:
        rows.reverse()
    return {**net(K, rows, m, thick=0.02, count=count_, turn=[0, f"i * 360 / {count_} + {phase:g}", 0])}


def bulls(K, m="body"):
    """The foreparts of two lying bulls, back to back, with one body: arched necks, deep breasts, forelegs folded under them, the knees in front."""
    out = bull_head(K, m)
    S = lambda path, rings, lv=MID, **k: out.append(K.skin(path, rings, m, lv, **{**twice, **k}))
    S([(x, y, 0) for y, x, _, _ in NECK], [[a, b] for _, _, a, b in NECK], around=20, steps=2, square=0.14)
    out.append(K.skin([(-0.55, 0.385, 0), (-0.2, 0.385, 0), (0.2, 0.385, 0), (0.55, 0.385, 0)], [[0.36, 0.385], [0.375, 0.385], [0.375, 0.385], [0.36, 0.385]], m, MID, around=24, steps=1, square=0.3, hide="bottom top"))
    for s in (-1, 1):
        # the shoulder; the forearm forward to a square knee; the shank back under it to the fetlock; the hoof
        S([(0.27, 0.55, s * 0.33), (0.42, 0.56, s * 0.375), (0.62, 0.5, s * 0.405), (0.82, 0.41, s * 0.41), (0.98, 0.34, s * 0.4)], [[0.03, 0.03], [0.125, 0.05], [0.13, 0.066], [0.09, 0.07], [0.04, 0.04]], NEAR, around=12, steps=2)
        S([(0.45, 0.37, s * 0.35), (0.62, 0.345, s * 0.375), (0.85, 0.3, s * 0.385), (1.06, 0.282, s * 0.385), (1.17, 0.26, s * 0.385), (1.215, 0.235, s * 0.385)], [[0.05, 0.05], [0.105, 0.105], [0.112, 0.125], [0.14, 0.145], [0.128, 0.135], [0.03, 0.04]], around=16, steps=2, square=0.35, hide="bottom")
        S([(1.205, 0.14, s * 0.385), (1.185, 0.135, s * 0.385), (1.13, 0.125, s * 0.385), (1.02, 0.12, s * 0.385), (0.85, 0.112, s * 0.385), (0.66, 0.115, s * 0.385), (0.56, 0.125, s * 0.388), (0.48, 0.14, s * 0.39)], [[0.04, 0.045], [0.09, 0.1], [0.12, 0.134], [0.119, 0.136], [0.088, 0.105], [0.082, 0.098], [0.108, 0.122], [0.09, 0.1]], around=16, steps=1, square=0.3, hide="top")
        S([(0.515, 0.145, s * 0.39), (0.47, 0.15, s * 0.392), (0.4, 0.155, s * 0.395), (0.3, 0.16, s * 0.395), (0.17, 0.162, s * 0.395)], [[0.075, 0.085], [0.098, 0.108], [0.112, 0.12], [0.13, 0.13], [0.142, 0.138]], around=18, steps=1, square=0.42, hide="bottom")
        # what the chisel drew on them: two sinews, two folds round the knee, the cleft of the hoof, dew claws
        for line in (((0.95, 0.215, 0.522), (0.78, 0.208, 0.5), (0.6, 0.215, 0.486)), ((0.95, 0.085, 0.516), (0.78, 0.078, 0.49), (0.6, 0.085, 0.492))):
            S([(x, y, s * z) for x, y, z in line], [[0.006, 0.006], [0.011, 0.013], [0.006, 0.006]], NEAR, around=6, steps=2, hide="bottom top")
        for x, h_ in ((1.06, 0.13), (1.13, 0.125)):
            S([(x - 0.02, 0.27 - h_, s * 0.485), (x + 0.01, 0.27 - 0.45 * h_, s * 0.523), (x + 0.01, 0.27 + 0.45 * h_, s * 0.523), (x - 0.02, 0.27 + h_, s * 0.485)], [[0.004, 0.005], [0.009, 0.01], [0.009, 0.01], [0.004, 0.005]], NEAR, around=6, steps=2, hide="bottom top")
        for y in (0.215, 0.1):
            S([(0.54, y, s * 0.48), (0.51, y + 0.004, s * 0.522), (0.47, y + 0.006, s * 0.518)], [[0.02, 0.02], [0.034, 0.03], [0.006, 0.006]], NEAR, around=6, steps=2, hide="bottom")
    # rows of curls: a collar behind the cheek, a band along the crest, a panel on the breast, a cloth between the hoofs
    boss = lambda x, y, z, nx, ny, nz, r=0.026: S([(x - nx * 0.012, y - ny * 0.012, z - nz * 0.012), (x + nx * 0.012, y + ny * 0.012, z + nz * 0.012)], [[r, r], [r * 0.2, r * 0.2]], NEAR, around=4, steps=1, hide="bottom top")

    def on_neck(x, y):
        c, a, b = table(NECK, y)
        e = 1 - 0.75 * 0.14
        return b * (1 - min(1.0, abs(x - c) / a) ** (2 / e)) ** (e / 2)
    for s in (-1, 1):
        for k in range(8):
            for r_, (cx, cy), a0, a1 in ((0.315, (0.615, 0.8), 183, 82), (0.27, (0.615, 0.8), 183, 82)):
                q = a0 + (a1 - a0) * (k + 0.5 * (r_ < 0.3)) / 8
                x, y = cx + r_ * A_(q), cy + r_ * B_(q)
                boss(x, y, s * on_neck(x, y), 0.6 * A_(q), 0.6 * B_(q), s * 0.8)
        for k in range(7):
            y = 1.05 - 0.042 * k
            x = 0.665 + 0.035 * math.sin(k * 0.5) - 0.004 * k
            boss(x, y, s * (on_neck(x, y) + 0.004), 0, 0, s)
    for k in range(18):
        y = 0.13 + 0.076 * (k // 3)
        c, a, _ = table(NECK, y)
        boss(c + a - 0.002, y, 0.07 * (k % 3 - 1), 1, 0, 0, 0.03)
    out.append(K.skin([(0, 0, -0.012), (0, 0, 0.016)], [[0.026, 0.026], [0.005, 0.005]], m, NEAR, [f"{K.v(0.054)} * (i % 5 - 2)", f"{K.high(0.06)} + {K.v(0.054)} * floor(i % 30 / 5)", f"(i < 30 ? 1 : -1) * {K.v(0.386)}"], around=4, steps=1, hide="bottom top", count=60, turn=[0, "i < 30 ? 0 : 180", 0]))
    return out + [K.box(1.7, 0.62, 0.7, m, FAR, (0, 0.03, 0)), K.box(0.4, 0.8, 0.46, m, FAR, (0.54, 0.3, 0), **twice), K.box(0.24, 0.62, 0.32, m, FAR, (0.88, 0.5, 0), **twice)]


def reeds(wide, high, many=4):
    """`many` rounded reeds with narrow grooves between them: (place across, how far out)."""
    return [(wide * ((k + u) / many - 0.5), high * h_) for k in range(many) for u, h_ in ((0.0, 0.0), (0.22, 1.0), (0.78, 1.0))] + [(wide / 2, 0.0)]


def scroll_roll(K, y, r, wide, m):
    """The scrolls of the four-sided member at one height: the reeds of the panel run round them, a flower of eight petals fills their ends."""
    z, low = 0.248 + r, r - 0.02
    roll = [[[x, y + (low + d) * B_(t), z + (low + d) * A_(t)] for x, d in reeds(wide, 0.02)] for t in range(-180, 181, 30)]
    flower = [[[low * (share if k % 3 else less) * A_(15 * k), low * (share if k % 3 else less) * B_(15 * k), high if k % 3 else 0.0] for k in range(25)] for share, less, high in ((1.0, 1.0, 0.0), (0.9, 0.74, 0.024), (0.36, 0.3, 0.012), (0.0, 0.0, 0.01))]
    side_, turn_ = "(i % 2 == 0 ? 1 : -1)", "floor(i / 2) * 90"
    place = [f"{side_} * {K.v(wide / 2)} * cos({turn_}) + {K.v(z)} * sin({turn_})", K.high(y), f"{K.v(z)} * cos({turn_}) - {side_} * {K.v(wide / 2)} * sin({turn_})"]
    return [net(K, roll, m, thick=0.02, count=4, turn=[0, "i * 90", 0]), {**net(K, flower, m, thick=0.02, count=8, turn=[0, f"{turn_} + {side_} * 90", 0]), "at": place}, K.skin([(0, 0, 0), (0, 0, 0.03), (0, 0, 0.04)], [[0.045, 0.045], [0.04, 0.04], [0.012, 0.012]], m, NEAR, place, around=8, steps=1, hide="bottom", count=8, turn=[0, f"{turn_} + {side_} * 90", 0]), *[K.cyl(r * 0.97, wide, m, [1, 1], (B_(90 * f) * z, y - wide / 2, A_(90 * f) * z), turn=[90, 90 * f + 90, 0]) for f in range(4)]]


vol, cup, ram = Kit("dm", "h - dm * (1.4 + tall_)"), Kit("dm", "h - dm * (2.5 + tall_)"), Kit("dm", "h - dm * 1.4")
persian = recipe("column_persian", "Persian column with bulls", M + "shafts of 0.70 to 1.60 m across and 6 to 20 m high, 9 to 13 diameters, 24 to 48 flutes; above them a ring of drooping leaves, a cup, scrolls on four sides and two bulls back to back, together three to four diameters high; the beam lies between their necks", ["dm * 2.5", "h", "dm * 1.6"],
    [W(0.53, 0.25, 1.7), H(6, 2.4, 20), choice("cap", "Capitel", "Capital", "full", ("full", "Completo, uma voluta em cima e uma embaixo", "Full, a scroll above and one below"), ("double", "Completo, volutas duplas", "Full, double scrolls"), ("short", "Folhas e touros", "Leaves and bulls")), choice("foot", "Base", "Base", "bell", ("bell", "Sino de folhas", "Bell of leaves"), ("steps", "Quadrada em degraus", "Square and stepped")), switch("beam", "Viga entre os touros", "Beam between the bulls", True), STONE("limestone"), WOOD("oak_smoked", "Viga", "Beam", when="beam")],
    [on("foot == 0", [turned(D, [[0.752, 0.0], [0.772, 0.06], [0.745, 0.2], [0.66, 0.42], [0.59, 0.57]], "body"), D.cyl(0.8, 0.56, "body", FAR, top=0.6), leaf_ring(D, [(0.588, 0.565), (0.655, 0.43), (0.735, 0.25), (0.772, 0.1), (0.768, 0.025)], (0.09, 0.128, 0.156, 0.15, 0.09), "body", 14), turned(D, [[0.52, 0.55], [0.6, 0.562], [0.622, 0.6], [0.618, 0.65], [0.57, 0.683], [0.46, 0.69]], "body")]),
     on("foot == 1", [D.box(1.6, 0.22, 1.6, "body", ALL, round=0.012), D.box(1.34, 0.24, 1.34, "body", ALL, (0, 0.215, 0), round=0.012), D.lathe(smooth([[0.52, 0.45], [0.64, 0.47], [0.64, 0.66], [0.54, 0.69], [0.4, 0.69]], 3), "body", MID), D.cyl(0.6, 0.24, "body", FAR, (0, 0.45, 0))]),
     # the shaft: round flutes between narrow fillets, in drums each a hair thinner than the one below
     Kit("dm", "dm * 0.68 + sh * i / n").plan([[f"dm * {a:.5f} * k", f"dm * {b:.5f} * k", 0, f"dm * {w_:.4f}"] for a, b, _, w_ in scallop(0.49, 24, 0.022)], "sh / n", "body", NEAR, let=dict(k="1 - 0.014 * i"), count="max(1, min(5, round(sh / (dm * 5))))"), D.lathe([["dm * 0.482", 0], ["dm * 0.45", "sh"]], "body", FROM_MID, [0, "dm * 0.68", 0]),
     turned(D, [[0.46, 0.68], [0.512, 0.69], [0.518, 0.712], [0.512, 0.735], [0.46, 0.75]], "body", NEAR),
     on("cap < 2", [turned(cup, [[0.36, 0.03], [0.585, 0.045], [0.6, 0.11], [0.58, 0.28], [0.525, 0.46], [0.45, 0.61]], "body"), leaf_ring(cup, [(0.462, 0.605), (0.54, 0.46), (0.592, 0.28), (0.612, 0.11), (0.604, 0.03)], (0.078, 0.104, 0.122, 0.116, 0.07), "body", 15), cup.cyl(0.6, 0.55, "body", FAR, top=0.45),
         turned(cup, [[0.44, 0.6], [0.448, 0.78], [0.485, 0.95], [0.525, 1.05], [0.52, 1.1], [0.3, 1.105]], "body", hide="bottom"), cup.cyl(0.42, 0.55, "body", FAR, (0, 0.56, 0), top=0.52), leaf_ring(cup, [(0.443, 0.61), (0.449, 0.77), (0.484, 0.93), (0.52, 1.03), (0.527, 1.075)], (0.062, 0.088, 0.1, 0.075, 0.02), "body", 14, thick=0.032), turned(cup, [[0.42, 0.565], [0.474, 0.575], [0.486, 0.595], [0.474, 0.615], [0.42, 0.625]], "body", NEAR),
         # the tall member: reeds run up each side and roll over, once or twice above and below
         vol.box(0.5, "dm * tall_", 0.5, "body", ALL), net(vol, [[[x, yy, 0.249 + d] for x, d in reeds(0.48, 0.02)] for yy in ("dm * 0.02", "dm * (tall_ - 0.02)")], "body", thick=0.02, count=4, turn=[0, "i * 90", 0]), ram.box(0.68, 0.06, 0.68, "body", MID, (0, -0.052, 0), round=0.008)]),
     on("cap == 0", [scroll_roll(vol, y, 0.158, 0.48, "body") for y in (0.17, 0.96)]), on("cap == 1", [scroll_roll(vol, y, 0.15, 0.48, "body") for y in (0.155, 0.455, 0.965, 1.265)]),
     on("cap == 2", [turned(Kit("dm", "h - dm * 2.02"), [[0.36, 0.03], [0.585, 0.045], [0.6, 0.11], [0.58, 0.28], [0.525, 0.46], [0.45, 0.61]], "body"), leaf_ring(Kit("dm", "h - dm * 2.02"), [(0.462, 0.605), (0.54, 0.46), (0.592, 0.28), (0.612, 0.11), (0.604, 0.03)], (0.078, 0.104, 0.122, 0.116, 0.07), "body", 15), ram.box(0.9, 0.05, 0.9, "body", ALL, (0, -0.045, 0), round=0.01)]),
     # the bulls share one body
     bulls(ram), ram.box(1.5, 0.1, 0.42, "body", MID, (0, 0.0, 0), round=0.02),
     on("beam", [ram.box(0.23, 0.52, 1.5, "wood", ALL, [f"{sg} * dm * 0.117", 0.655, 0], count=2, round=0.006, grain="z")]), ram.box(0.5, 0.06, 0.56, "body", MID, (0, 0.62, 0), round=0.012)],
    dict(dm="clamp(w, h / 13, h / 7.8)", tall_="cap == 1 ? 1.42 : 1.14", sh="h - dm * (cap < 2 ? 2.48 + tall_ : 2.0) - dm * 0.68"), loose=True, over="dm * 0.06", facts=[slim], anchors=[under("dm * 1.7")])

# ------------------------------------------------------------------ India: turned like wood on a lathe, or cut square, octagon, square again; always the cross of brackets above
top_ = Kit("dm", "h - dm * 0.52")
ROLL = (0.8, 0.185, 0.185)  # the scroll at the end of a bracket: its middle (out, up) and its radius
under_arm = [[0.34, -0.0], [0.42, 0.1], [0.5, 0.2], [0.6, 0.25]]
arm = [*under_arm, [0.8, 0.2], [1.0, 0.26], [1.0, 0.52], [-1.0, 0.52], [-1.0, 0.26], [-0.8, 0.2], *[[-x, y] for x, y in reversed(under_arm)]]
winding = [[ROLL[0] - 0.36, 0.36], [ROLL[0] - 0.2, 0.39], *[[ROLL[0] + ROLL[2] * q * A_(t), ROLL[1] + ROLL[2] * q * B_(t)] for q, t in ((0.98, 78), (0.94, 25), (0.88, -30), (0.8, -90), (0.7, -150), (0.58, -215), (0.44, -290), (0.28, -370))]]
band_ = [[-0.03, -0.028], [0.03, -0.028], [0.03, 0.028], [-0.03, 0.028]]
brackets = [top_.prism(0.48, arm, "body", ALL, count=2, turn=[0, "i * 90", 0], round=0.01), top_.prism(0.48, poly(ROLL[2], 14), "body", MID, [f"dm * {ROLL[0]} * cos(i * 90)", ROLL[1], f"-dm * {ROLL[0]} * sin(i * 90)"], count=4, turn=[0, "i * 90", 0]), top_.box(0.62, 0.515, 0.62, "body", MID, (0, 0.002, 0)),
            *[part("tube", "body", NEAR, [f"dm * {0.24 * q} * sin(i * 90)", top_.high(0), f"dm * {0.24 * q} * cos(i * 90)"], points=top_.rows(band_), path=top_.rows([[x, y, 0] for x, y in winding]), count=4, turn=[0, "i * 90", 0]) for q in (-1, 1)],
            top_.prism(0.54, poly(0.055, 8), "body", NEAR, [f"dm * {ROLL[0]} * cos(i * 90)", ROLL[1], f"-dm * {ROLL[0]} * sin(i * 90)"], count=4, turn=[0, "i * 90", 0]),
            # a pointed leaf on the end of each arm
            top_.round(("prism", 0.05, [[-0.17, 0.12], [-0.12, 0.0], [0.0, -0.1], [0.12, 0.0], [0.17, 0.12], [0.17, 0.2], [-0.17, 0.2]]), 4, 1.0, top_.high(0.29), "body", NEAR, round=0.01)]
unit = Kit("dm", "y1 + (y2 - y1) * i / n")
octa = lambda r: poly(r / math.cos(math.radians(22.5)), 8, 22.5)


def flower(K, z, r, count_=4):
    """A lotus medallion on each face of a square block."""
    return [K.prism(d, poly(q, sides_, 11.25 if sides_ == 16 else 0), "body", lv, [f"dm * {z} * sin(i * 90)", 0, f"dm * {z} * cos(i * 90)"], count=count_, turn=[0, "i * 90", 0]) for q, d, sides_, lv in ((r, 0.05, 16, NEAR), (r * 0.7, 0.085, 12, NEAR), (r * 0.3, 0.12, 8, NEAR))]


indian = recipe("column_indian", "Indian temple column", M + "pillars of 0.35 to 1.00 m across and 2.4 to 7 m high, 4.5 to 8 diameters, on a square block, with a round or square plate and a cross of four brackets as wide as twice the shaft", ["dm * 2.06", "h", "dm * 2.06"],
    [W(0.55, 0.2, 1.4), H(3.2, 1.3, 9), choice("form", "Fuste", "Shaft", "turned", ("turned", "Torneado", "Turned"), ("blocks", "Quadrado e oitavado", "Square and octagon"), ("vase", "Vaso transbordante", "Overflowing vase")), switch("beads", "Colares de contas", "Strings of beads", False), STONE("limestone_grey")],
    [D.box(1.16, 0.12, 1.16, "body", ALL, round=0.006), D.box(1.0, 0.86, 1.0, "body", ALL, (0, 0.11, 0), round=0.012), flower(Kit("dm", "dm * 0.54"), 0.505, 0.3),
     brackets, top_.box(1.24, 0.12, 1.24, "body", ALL, (0, -0.11, 0), round=0.006), top_.lathe([[0.42, -0.5], [0.52, -0.42], [0.79, -0.24], [0.79, -0.12], [0.3, -0.1]], "body", NEAR), top_.lathe([[0.44, -0.5], [0.79, -0.2], [0.3, -0.1]], "body", FROM_MID),
     on("form == 0", [D.lathe([[0.5, 0.96], [0.53, 1.02], [0.42, 1.14], [0.47, 1.26], [0.36, 1.38]], "body", MID), D.cyl(0.42, "y2 - dm * 0.95 + dm * 0.7", "body", FAR, (0, 0.95, 0)),
         unit.lathe([["dm * 0.36", 0], ["dm * 0.37", "u1 * 0.12"], ["dm * 0.45", "u1 * 0.56"], ["dm * 0.35", "u1 * 0.7"], ["dm * 0.42", "u1 * 0.86"], ["dm * 0.36", "u1"]], "body", NEAR, count="units"), unit.lathe([["dm * 0.35", 0], ["dm * 0.45", "u1 * 0.56"], ["dm * 0.35", "u1 * 0.7"], ["dm * 0.41", "u1 * 0.9"]], "body", [1, 1], count="units"),
         top_.lathe([[0.35, -1.1], [0.47, -0.95], [0.49, -0.76], [0.37, -0.58], [0.43, -0.48]], "body", MID)]),
     on("form == 1", [D.plan(octa(0.44), "y2 - dm * 0.35", "body", ALL, (0, 0.95, 0)), Kit("dm", "y1 + (y2 - y1) * (i + 0.5) / n - dm * 0.34").box(0.94, 0.68, 0.94, "body", ALL, count="blocks", round=0.012), [Kit("dm", "y1 + (y2 - y1) * (floor(i / 4) + 0.5) / blocks").prism(d, poly(r, 16, 11.25), "body", lv, [f"dm * 0.475 * sin(i * 90)", 0, f"dm * 0.475 * cos(i * 90)"], count="blocks * 4", turn=[0, "i * 90", 0], round=0.012) for r, d, lv in ((0.25, 0.05, MID), (0.14, 0.09, NEAR))],
         D.ring([[0, 0], [0.05, 0.02], [0.05, 0.08], [0, 0.1]], octa(0.44), "body", MID, (0, 1.0, 0)), top_.ring([[0, 0], [0.05, 0.02], [0.05, 0.08], [0, 0.1]], octa(0.44), "body", MID, (0, -0.68, 0))]),
     on("form == 2", [D.lathe([[0.36, 0.97], [0.36, 1.05], [0.3, 1.09], [0.46, 1.2], [0.52, 1.34], [0.5, 1.48], [0.38, 1.6], [0.36, 1.66], [0.46, 1.72], [0.46, 1.78], [0.3, 1.78]], "body", MID),
         D.leaf([(0.46, 1.8, 0.2), (0.6, 1.78, 0.25), (0.63, 1.62, 0.24), (0.6, 1.42, 0.15), (0.55, 1.24, 0.02)], 4, "body", MID, phase=45, rib=0.3), D.leaf([(0.46, 1.79, 0.16), (0.58, 1.77, 0.18), (0.6, 1.64, 0.14), (0.57, 1.48, 0.02)], 4, "body", MID, rib=0.3), D.plan(poly(0.5, 16, 11.25), "y2 - dm * 1.3", "body", ALL, (0, 1.75, 0)), D.plan(square(0.39), 0.5, "body", ALL, (0, 1.78, 0)), D.ring([[0, 0], [0.045, 0.02], [0.045, 0.1], [0, 0.12]], poly(0.5, 16, 11.25), "body", MID, (0, 2.3, 0)),
         top_.lathe([[0.44, -1.16], [0.5, -1.12], [0.5, -1.06], [0.38, -1.02], [0.5, -0.9], [0.55, -0.76], [0.5, -0.62], [0.4, -0.54], [0.4, -0.48]], "body", MID), top_.leaf([(0.46, -0.48, 0.2), (0.61, -0.52, 0.25), (0.65, -0.68, 0.23), (0.62, -0.86, 0.14), (0.54, -1.02, 0.02)], 4, "body", MID, phase=45, rib=0.3), top_.leaf([(0.46, -0.48, 0.15), (0.59, -0.52, 0.17), (0.61, -0.66, 0.13), (0.59, -0.8, 0.02)], 4, "body", MID, rib=0.3)]),
     D.studs(0.05, "beads ? 24 : 0", "dm * (form == 0 ? 0.42 : form == 1 ? 0.485 : 0.5)", "form == 0 ? dm * 1.18 : form == 1 ? dm * 1.02 : dm * 2.48", "body"), top_.studs(0.05, "beads ? 28 : 0", 0.8, top_.high(-0.23), "body")],
    dict(dm="clamp(w, h / 8.5, h / 5)", y1="dm * 1.38", y2="h - dm * (form == 0 ? 1.6 : 1.1)", units="max(1, round((y2 - y1) / (dm * 1.05)))", u1="(y2 - y1) / units", blocks="max(1, round((y2 - y1) / (dm * 2)))"), loose=True, over="dm * 0.05", facts=[slim], anchors=[under("dm * 1.2")])

# ------------------------------------------------------------------ East Asia: a trunk of timber that never touches the ground, set on a stone
ys = "(foot == 0 ? dm * 0.42 : foot == 1 ? dm * 0.4 : dm * 0.2)"
head_ = Kit("dm", "h - dm * (head == 2 ? 1.02 : head == 1 ? 0.62 : 0)")
queti = [[0, 0.42], [0, 0.0], [0.62, 0.0], [0.66, -0.1, 0, 0.03], [0.86, -0.02], [0.98, 0.08, 0, 0.03], [1.16, 0.16], [1.36, 0.26], [1.42, 0.42]]
lancet = lambda w, h, y=0: [[-w, y], [w, y], [w, h * 0.62], [0, h], [-w, h * 0.62]]
asian = recipe("column_asian", "Timber column on a stone base", M + "round timber of 0.24 to 1.06 m across, 7 to 12 diameters high and rounded in at the head, on a stone of about twice its diameter that keeps the wood 15 to 40 cm off the ground", ["dm * bw", "h", "dm * bw"],
    [W(0.36, 0.14, 1.1), H(3.4, 1.4, 13), choice("foot", "Pedra da base", "Base stone", "drum", ("drum", "Tambor", "Drum"), ("lotus", "Lótus", "Lotus"), ("flat_", "Laje quadrada", "Square slab")), choice("head", "Topo", "Head", "plain", ("plain", "Simples", "Plain"), ("block", "Com bloco", "With a block"), ("arms", "Com braços entalhados", "With carved arms")), switch("band", "Faixa pintada", "Painted band", True), WOOD("lacquer_vermilion"), stuff("base", "Pedra", "Stone", "granite_grey", "stone rock"), WOOD("painted_jade", "Faixa e braços", "Band and arms", "second", "band || head == 2"), stuff("metal", "Metal", "Metal", "brass", "metal paint")],
    [D.box(1.8, 0.1, 1.8, "base", ALL, when="foot < 2", round=0.01), on("foot == 0", [D.lathe([[0.62, 0.09], [0.64, 0.12], [0.76, 0.2], [0.78, 0.27], [0.75, 0.34], [0.66, 0.4], [0.62, 0.42], [0.3, 0.42]], "base", MID), D.cyl(0.7, 0.33, "base", FAR, (0, 0.09, 0)), D.studs(0.05, 24, 0.7, "i % 2 == 0 ? dm * 0.135 : dm * 0.345", "base")]),
     on("foot == 1", [D.lathe([[0.86, 0.09], [0.88, 0.13], [0.8, 0.24], [0.66, 0.32], [0.62, 0.4], [0.3, 0.4]], "base"), D.leaf([(0.885, 0.09, 0.15), (0.9, 0.14, 0.19), (0.83, 0.24, 0.15), (0.69, 0.33, 0.02)], 12, "base", MID, rib=0.12), D.leaf([(0.88, 0.09, 0.1), (0.89, 0.13, 0.12), (0.82, 0.24, 0.1), (0.68, 0.335, 0.02)], 12, "base", NEAR, phase=15)]),
     on("foot == 2", [D.box(1.8, 0.12, 1.8, "base", ALL, round="0.02"), D.lathe([[0.68, 0.11], [0.68, 0.15], [0.62, 0.2], [0.3, 0.2]], "base", MID)]),
     lathe([["dm * 0.47", ys], ["dm * 0.5", f"{ys} + dm * 0.1"], ["dm * 0.5", "yt * 0.62"], ["dm * 0.485", "yt * 0.82"], ["dm * 0.455", "yt - dm * 0.22"], ["dm * 0.42", "yt - dm * 0.06"], ["dm * 0.38", "yt"], [0, "yt"]], [0, 0, 0], "wood", MID, grain="y"), cyl("dm * 0.5", f"yt - {ys}", [0, ys, 0], "wood", FAR, "dm * 0.44"),
     Kit("dm", ys).lathe([[0.48, 0.02], [0.515, 0.02], [0.515, 0.2], [0.48, 0.2]], "metal", MID), Kit("dm", ys).studs(0.04, 12, 0.515, f"{ys} + dm * 0.098", "metal"),
     on("band", [Kit("dm", "yt - dm * 1.0").lathe([["dm * 0.489", 0], ["dm * 0.462", "dm * 0.72"]], "second", ALL, grain="y"), *[Kit("dm", f"yt - dm * {1.0 - y}").lathe([[r - 0.03, 0], [r, 0], [r - 0.002, 0.05], [r - 0.03, 0.05]], "metal", NEAR) for y, r in ((0.02, 0.499), (0.66, 0.474))], Kit("dm", "yt - dm * 0.93").round(("prism", 0.03, lancet(0.085, 0.4)), 8, 0.475, "yt - dm * 0.93", "metal", NEAR, tilt=-2), Kit("dm", "yt - dm * 0.93").round(("prism", 0.03, lancet(0.055, 0.33, 0.03)), 8, 0.482, "yt - dm * 0.93", "wood", NEAR, tilt=-2)]),
     on("head > 0", [head_.box(1.06, 0.26, 1.06, "wood", ALL, taper=0.72), head_.box(1.06, 0.36, 1.06, "wood", ALL, (0, 0.258, 0), round=0.008)]),
     on("head == 2", [head_.prism(0.3, [[a, b + 0.58, *q] for a, b, *q in queti], "second", ALL, turn=[0, "i * 90", 0], count=4, round=0.012), head_.prism(0.33, [[0.0, 0.93], [1.41, 0.93], [1.41, 0.96], [0.0, 0.96]], "metal", NEAR, turn=[0, "i * 90", 0], count=4), head_.box(0.34, 0.42, 0.34, "second", ALL, (0, 0.6, 0))])],
    dict(dm="clamp(w, h / 13, h / 6)", bw="head == 2 ? 2.9 : 1.86", yt="h - dm * (head == 2 ? 1.02 : head == 1 ? 0.62 : 0)"), loose=True, over="dm * 0.05", facts=[slim, fact("clear", "Madeira acima do chão", "Timber above the ground", ys, "m")], anchors=[under("dm * 1.7")])

# ------------------------------------------------------------------ Al-Andalus: a shaft like a wrist, thin rings, and a capital that breaks into tiers of small niches
PITCH = 0.34  # a niche, in diameters: every tier has one more on each side and stands half a niche further out, so its prongs hang over the points below


def cord(K, path, r, m, lv=NEAR, at=(0, 0, 0), flat=False, **k):
    """A thin raised line with a ridge, as a chisel leaves it. `flat`: without a back, for a line that lies on a face looking to +z."""
    line = [[r, 0.0], [0.0, r], [-r, 0.0], [0.0, -r]]
    if flat:  # where the face looks, as the outline of a tube sees it: it depends on the way the path sets out
        X = lambda p, q: [p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0]]
        unit = lambda v: [q / math.hypot(*v) for q in v]
        d = unit([q - w for w, q in zip([*path[0], 0][:3], [*path[1], 0][:3])])
        side = unit(X(d, [0, 0, 1] if abs(d[1]) > 0.95 else [0, 1, 0]))
        a, b = side[2], X(side, d)[2]
        line = [[u * b + v * a, v * b - u * a] for u, v in ((r, -r * 0.3), (0.0, r), (-r, -r * 0.3))]
    return part("tube", m, lv, K.at(at), points=K.rows(line), path=K.rows(path), **k)


def pointed(x0, x1, y0, y1, half=0, form=((0.0, 0.0), (0.12, 0.42), (0.45, 0.8), (1.0, 1.0))):
    """The line of an arch from (x0, y0) over its point at y1 to (x1, y0); `half` 1 or 2: only its rising or its falling side."""
    mid = x1 if half == 1 else x0 if half == 2 else (x0 + x1) / 2
    up, down = [[x0 + (mid - x0) * u, y0 + (y1 - y0) * v] for u, v in form], [[x1 - (x1 - mid) * u, y0 + (y1 - y0) * v] for u, v in reversed(form)]
    return up if half == 1 else down if half == 2 else up[:-1] + down


def tier(K, y, n_, high, m, back="second", shells=(), cut=False, feet=False):
    """One tier of niches on all four sides. Each niche: a pointed arch between two prongs, behind it a pair of narrow arches with a rib between
    them, and a dark back. `feet`: it stands half a niche further out than what is below. `cut`: the row is moved by
    half a niche, so that a niche is cut in two by each corner. `shells`: which niches hold a shell."""
    a, w_ = n_ * PITCH / 2, 0.02
    foot, spring, point = -0.012, high * 0.42, high * 0.9
    A, whole = a - 0.045, n_ - 1 if cut else n_
    first = -a + PITCH / 2 if cut else -a
    comb = [[a, high], [-a, high]] + (pointed(-a, first - w_, spring, point, 2) + [[first - w_ * 0.6, foot]] if cut else [[-a, foot]])
    inner = [[A, 0.02], [A, high], [-A, high], [-A, 0.02]] if not cut else [[-first - 0.002, 0.02], [-first - 0.002, high], [first + 0.002, high], [first + 0.002, 0.02]]
    for k in range(whole):
        x = first + PITCH * k
        lo, hi = x + w_ + 0.013, x + PITCH - w_ - 0.013
        if not cut:  # beside a corner the pair is narrower, so that the two sides do not run into each other
            lo, hi = max(lo, -A + 0.05), min(hi, A - 0.05)
        p0, p1 = (x + w_, x + PITCH - w_) if cut else (max(x + w_, -a + 0.047), min(x + PITCH - w_, a - 0.047))
        comb += [[max(x + w_ * 0.6, p0 - 0.01), foot], *pointed(p0, p1, spring, point), [min(x + PITCH - w_ * 0.6, p1 + 0.01), foot]]
        if k in shells:  # a shell has the whole niche behind it
            inner += [[x + w_ + 0.004, 0.02], [x + w_ + 0.004, high * 0.88], [x + PITCH - w_ - 0.004, high * 0.88], [x + PITCH - w_ - 0.004, 0.02]]
            continue
        for q0, q1 in ((lo, (lo + hi) / 2 - 0.009), ((lo + hi) / 2 + 0.009, hi)):
            inner += pointed(q0, q1, 0.02, high * 0.8, form=((0.0, 0.0), (0.1, 0.72), (1.0, 1.0)))
    comb += [[-first + w_ * 0.6, foot]] + pointed(-first + w_, a, spring, point, 1) if cut else [[a, foot]]
    c, d = "cos(i * 90)", "sin(i * 90)"
    side = lambda deep, line, z, lv: K.prism(deep, line, m, lv, [f"{K.v(z)} * {d}", K.high(y), f"{K.v(z)} * {c}"], count=4, turn=[0, "i * 90", 0])
    b = a - 0.14
    out = [side(0.045, comb, a - 0.0225, MID), side(0.06, inner, a - 0.075, NEAR), K.box(2 * b, high, 2 * b, back, NEAR, (0, y, 0)), K.box(2 * a - 0.02, 0.018, 2 * a - 0.02, m, NEAR, (0, y + high - 0.02, 0)), K.box(2 * a - 0.1, high, 2 * a - 0.1, back, FROM_MID, (0, y, 0), taper=round((a - 0.14) / (a - 0.05), 3))]
    if not cut:  # behind the last niches of two sides, where they meet
        out.append(K.box(0.1, high, 0.1, back, NEAR, [f"{sx} * {K.v(a - 0.1)}", K.high(y), f"{sz} * {K.v(a - 0.1)}"], count=4, hide="top bottom"))
    if feet:  # under every niche a hollow that runs down to a point between two arches of the tier below; the one at a corner belongs to both sides
        h_, b = PITCH / 2, a - PITCH / 2
        low = ((-h_, -0.1 * high), (-0.5 * h_, -0.2 * high), (0.0, -0.58 * high), (0.5 * h_, -0.2 * high), (h_, -0.1 * high))  # along the arches below
        swing_ = lambda v, k: v * abs(k - 2) / 2 + (1 - abs(k - 2) / 2) * (1 - math.sqrt(1 - (0.98 * v) ** 2.4)) / (1 - math.sqrt(1 - 0.98 ** 2.4))  # hollow in the middle, straight along the edge between two
        for corner in (False, True):
            rows = []
            for v in (0.0, 0.45, 0.8, 1.0):
                row = []
                for k, (x, yy) in enumerate(low):
                    foot_ = (0.0, -x) if corner and k > 2 else (x, 0.0)
                    top_ = ((-h_, h_), (0.0, h_), (h_, h_), (h_, 0.0), (h_, -h_))[k] if corner else (x, h_)
                    row.append([foot_[0] + (top_[0] - foot_[0]) * swing_(v, k), yy + (0.012 - yy) * v, foot_[1] + (top_[1] - foot_[1]) * swing_(v, k)])
                rows.append(row)
            f_, x = ("i * 90", K.v(b)) if corner else (f"floor(i / {n_ - 2}) * 90", f"((i % {n_ - 2} + 1) * {K.v(PITCH)} - {K.v(b)})")
            one_ = net(K, rows, m, thick=0.03, count=4 if corner else 4 * (n_ - 2), turn=[0, f_, 0])
            out.append({**one_, "at": [f"{x} * cos({f_}) + {K.v(b)} * sin({f_})", K.high(y), f"{K.v(b)} * cos({f_}) - {x} * sin({f_})"]})
    if cut:  # the hollow of a corner niche, round the corner itself
        r_ = PITCH / 2 - w_
        out.append(K.lathe([[0.0, point - 0.01], [r_ * 0.55, spring + (point - spring) * 0.8], [r_, spring], [r_, 0.0]], back, NEAR, [f"{sx} * {K.v(a - 0.02)}", K.high(y), f"{sz} * {K.v(a - 0.02)}"], sweep=90, count=4, turn=[0, "i == 0 ? 270 : i == 1 ? 180 : i == 2 ? 0 : 90", 0]))
    if shells:  # ribs that touch, spread from a small knot at the back of the niche
        at_ = "(" + " : ".join([f"i % {len(shells)} == {k} ? {first + PITCH * (q + 0.5):.4f}" for k, q in enumerate(shells[:-1])] + [f"{first + PITCH * (shells[-1] + 0.5):.4f}"]) + ")"
        f_ = f"floor(i / {len(shells)}) * 90"
        place = [f"{K.u} * ({at_} * cos({f_}) + {a - 0.085} * sin({f_}))", K.high(y + high * 0.2), f"{K.u} * ({a - 0.085} * cos({f_}) - {at_} * sin({f_}))"]
        for q in (-65, -39, -13, 13, 39, 65):
            u, v = B_(q), A_(q)
            out.append(K.skin([(0.012 * u, 0.012 * v, 0.004), (0.085 * u, 0.105 * v, 0.022), (0.122 * u, 0.178 * v, 0.05)], [[0.004, 0.006], [0.0235, 0.021], [0.024, 0.005]], m, NEAR, place, around=4, steps=1, hide="bottom top", count=4 * len(shells), turn=[0, f_, 0]))
    return out


def rope(K, y, a, m, many=10, r=0.036):
    """A twisted cord along the four sides, that ends at the corners."""
    A = a - 0.01
    step_ = 2 * A / (many + 0.6)
    f_, spots = f"floor(i / {many}) * 90", f"(i % {many}) * {K.v(step_)} - {K.v(A)}"
    place = [f"({spots}) * cos({f_}) + {K.v(a)} * sin({f_})", K.high(y), f"{K.v(a)} * cos({f_}) - ({spots}) * sin({f_})"]
    return [K.box(2 * a - 0.01, 2 * r, 2 * a - 0.01, m, ALL, (0, y, 0)), K.skin([(0.0, 0.004, -0.004), (step_ * 0.8, r, 0.004), (step_ * 1.6, 2 * r - 0.004, -0.004)], [[0.012, 0.01], [0.03, 0.026], [0.012, 0.01]], m, NEAR, place, around=4, steps=1, hide="bottom top", count=4 * many, turn=[0, f_, 0], when="group < 2")]


def interlace(K, y, high, a, m, many=3, fine=6):
    """A band of knots along the four sides: two cords that pass over and under each other by turns, small lozenges in the loops, a strip at every corner."""
    A = a - 0.04
    half = A / many  # from crossing to crossing
    f_, spots = f"floor(i / {2 * many}) * 90", f"(i % {2 * many}) * {K.v(half)} - {K.v(A)}"
    place = lambda dx=0.0: [f"({spots} + {K.v(dx)}) * cos({f_}) + {K.v(a)} * sin({f_})", K.high(y + high / 2), f"{K.v(a)} * cos({f_}) - ({spots} + {K.v(dx)}) * sin({f_})"]
    out = [K.box(2 * a, high, 2 * a, m, ALL, (0, y, 0)), *[K.box(2 * a + 0.07, 0.035, 2 * a + 0.07, m, MID, (0, y + dy, 0), round="0.002") for dy in (-0.005, high - 0.03)], K.box(0.085, high, 0.085, m, MID, [f"{sx} * {K.v(a - 0.007)}", K.high(y), f"{sz} * {K.v(a - 0.007)}"], count=4)]
    for way in (1, -1):  # one goes up and over, the other down and under
        path = [[half * u, way * (high / 2 - 0.055) * math.sin(math.pi * u), -0.017 + 0.03 * min(1, 1.7 * (u if way > 0 else 1 - u))] for u in (k / fine for k in range(fine + 1))]
        out.append(cord(K, path, 0.03, m, NEAR, place(), flat=True, count=8 * many, turn=[0, f_, 0]))
    out.append(K.skin([(0, 0, -0.004), (0, 0, 0.028)], [[0.07, 0.055], [0.006, 0.005]], m, NEAR, place(half / 2), around=4, steps=1, hide="bottom top", count=8 * many, turn=[0, f_, 0], when="group < 3"))
    return out


def curl(w_, h_, r, foot=0.35):
    """A stem that leaves the ground line at the origin, swings out to `w_` and winds in at the height `h_`, thinning to its eye: (path, rings)."""
    cx, cy, R = 0.58 * w_, 0.62 * h_, 0.42 * w_
    turns = [-90 + 25.5 * k for k in range(15)]
    spiral_ = [(cx + R * (1 - 0.75 * (k / 14) ** 0.85) * A_(t), cy + 0.38 * h_ * (1 - 0.75 * (k / 14) ** 0.85) * B_(t)) for k, t in enumerate(turns)]
    line = [(0.0, spiral_[0][1] - 0.012 * h_), (cx * 0.5, spiral_[0][1] - 0.02 * h_), *spiral_]
    return [[x, yy, 0.0] for x, yy in line], [[r * q, r * q] for q in (foot, 0.8, *(1.05 - 0.55 * k / 14 for k in range(14)), 0.3)]


def carved_neck(K, y, high, m):
    """The round neck: six arched panels, a stem with curling leaves in each."""
    R = 0.5
    on_ = lambda x: math.sqrt(max(0.0, R * R - x * x)) - R + 0.003
    round_ = dict(count=6, turn=[0, "i * 60", 0])
    spot = [f"{K.v(R)} * sin(i * 60)", K.high(y), f"{K.v(R)} * cos(i * 60)"]
    line = lambda pts, r_: cord(K, [[x, yy, on_(x)] for x, yy in pts], r_, m, NEAR, spot, flat=True, **round_)
    out = [K.cyl(R, high + 0.02, m, ALL, (0, y - 0.01, 0)), line([[-0.225, 0.03], *pointed(-0.225, 0.225, high - 0.3, high - 0.015, form=((0.0, 0.0), (0.06, 0.3), (0.2, 0.56), (0.42, 0.77), (0.7, 0.91), (1.0, 1.0))), [0.225, 0.03], [-0.225, 0.03]], 0.022), line([[0, 0.05], [0, high * 0.62]], 0.017)]
    for s in (-1, 1):
        for y0, w_, h_ in ((0.05, 0.185, 0.24), (0.3, 0.155, 0.2)):
            path, rings = curl(w_, h_, 0.018)
            out.append(K.skin([[s * x, y0 + yy, on_(x)] for x, yy, _ in path], rings, m, NEAR, spot, around=4, steps=1, hide="bottom top", when="group < 3", **round_))
    out.append(half_lobe(K, (R - 0.006, y + high * 0.64), 0, high * 0.27, 0.06, 0.032, m, 6, form=((0.3, 0.0), (1.0, 0.4), (0.0, 1.0))))
    return out


def scroll_band(K, y, high, a, m, many=3):
    """A low frieze of curling leaves on the four sides."""
    p = 2 * (a - 0.02) / many
    f_, spots = f"floor(i / {many}) * 90", f"(i % {many} + 0.5) * {K.v(p)} - {K.v(a - 0.02)}"
    place = [f"({spots}) * cos({f_}) + {K.v(a)} * sin({f_})", K.high(y + 0.01), f"{K.v(a)} * cos({f_}) - ({spots}) * sin({f_})"]
    path, rings = curl(p * 0.47, high * 0.86, 0.024)
    return [K.box(2 * a, high, 2 * a, m, ALL, (0, y, 0)), *[K.skin([[s * x, yy, 0.002] for x, yy, _ in path], rings, m, NEAR, place, around=4, steps=1, hide="bottom top", count=4 * many, turn=[0, f_, 0], when="group < 3") for s in (-1, 1)], K.box(2 * a + 0.05, 0.03, 2 * a + 0.05, m, MID, (0, y + high - 0.025, 0))]


def coil(points, centre, R, start, turn, end=0.25, each=25):
    """A tendril: through `points`, then round `centre` from the angle `start` for `turn` degrees, winding in to `end` of its radius."""
    many = round(turn / each)
    near = lambda k: R * (1 - (1 - end) * (k / many) ** 0.9)
    return through(points, 3) + [(centre[0] + near(k) * A_(start + each * k), centre[1] + near(k) * B_(start + each * k)) for k in range(1, many + 1)]


def cube_face(K, y, high, a, b, m="body"):
    """The four leaning faces of a carved cube, in a border: one plant with a stem, two scrolls to each side, a leaf at every parting and a
    palmette of seven leaves that grow from one point."""
    four = dict(count=4, turn=[math.degrees(math.atan2(b - a, high)), "i * 90", 0])
    at = [f"{K.v(a)} * sin(i * 90)", K.high(y), f"{K.v(a)} * cos(i * 90)"]
    wide = lambda yy: a + (b - a) * yy / high - 0.05
    out = [cord(K, [[-wide(0.04), 0.04, 0.004], [-wide(high - 0.04), high - 0.04, 0.004], [wide(high - 0.04), high - 0.04, 0.004], [wide(0.04), 0.04, 0.004], [-wide(0.04), 0.04, 0.004]], 0.022, m, NEAR, at, **four)]
    stem = lambda path, r0, r1: out.append(K.skin([(x, yy, 0.002) for x, yy in path], [[r0 + (r1 - r0) * k / (len(path) - 1)] * 2 for k in range(len(path))], m, NEAR, at, around=6, steps=1, hide="bottom", **four))
    leaf = lambda path, w_, d_=0.03: out.append(K.skin([(x, yy, 0.004 + (0.02 if k == len(path) - 1 else 0)) for k, (x, yy) in enumerate(path)], [[w_ * q, d_ * q ** 0.5] for q in (0.3, 0.85, 1.0, 0.08)], m, NEAR, at, around=8, steps=2, cup=-0.25, hide="bottom", **four))
    stem([(0, 0.05), (0, 0.2), (0, 0.37)], 0.03, 0.02)
    for s in (-1, 1):
        flip = lambda path: [(s * x, yy) for x, yy in path]
        stem(flip(coil([(0.0, 0.1), (0.1, 0.082), (0.2, 0.098), (0.287, 0.126)], (0.26, 0.222), 0.1, -75, 425)), 0.021, 0.012)
        stem(flip(coil([(0.0, 0.24), (0.07, 0.315), (0.17, 0.362), (0.3, 0.354), (0.428, 0.334)], (0.445, 0.436), 0.102, -100, 425)), 0.021, 0.012)
        leaf(flip([(0.02, 0.13), (0.055, 0.18), (0.1, 0.235), (0.125, 0.315)]), 0.034)
        leaf(flip([(0.24, 0.112), (0.35, 0.092), (0.455, 0.12), (0.525, 0.25)]), 0.046)
        leaf(flip([(0.27, 0.36), (0.262, 0.42), (0.27, 0.49), (0.31, 0.585)]), 0.042)
        leaf(flip([(0.45, 0.537), (0.51, 0.55), (0.575, 0.556), (0.645, 0.6)]), 0.032)
        leaf(flip([(0.535, 0.4), (0.565, 0.35), (0.572, 0.31), (0.545, 0.262)]), 0.026)
    for k in range(-3, 4):
        q, long = 27 * k, 0.225 - 0.018 * abs(k)
        leaf([(0.02 * B_(q), 0.365 + 0.02 * A_(q)), (0.36 * long * B_(q), 0.365 + 0.4 * long * A_(q)), (0.66 * long * B_(q * 1.04), 0.365 + 0.7 * long * A_(q * 1.04)), (long * B_(q * 1.16), 0.365 + long * A_(q * 1.16))], 0.031)
    return out


def leafy_neck(K, m):
    """The round neck of the cube: a ribbon that goes up and down round it, and in every loop a leaf of three lobes."""
    R, many = 0.505, 7
    wave = lambda t: math.copysign(abs(math.sin(t)) ** 0.75, math.sin(t))
    out = [K.lathe([[0.47, 0.0], [0.5, 0.1], [0.505, 0.5], [0.56, 0.62]], m, MID), K.skin([((R + 0.006) * B_(360 * k / (16 * many)), 0.315 + 0.2 * wave(2 * math.pi * k / 16), (R + 0.006) * A_(360 * k / (16 * many))) for k in range(16 * many + 1)], [[0.024, 0.02]] * (16 * many + 1), m, NEAR, around=6, steps=1, hide="bottom top")]
    z = lambda x: math.sqrt(R * R - x * x) - R + 0.002
    for up in (1, -1):
        t = f"({'i' if up > 0 else '(i + 0.5)'} * 360 / {many} + {90 / many:.4f})"
        for x1, long, w_ in ((0.0, 0.25, 0.04), (0.07, 0.16, 0.03), (-0.07, 0.16, 0.03)):
            path = [(0.0, 0.0), (x1 * 0.7, long * 0.38), (x1 * 1.05, long * 0.7), (x1 * 1.25, long)]
            out.append(K.skin([(x, up * yy, z(x) + (0.012 if k == 3 else 0)) for k, (x, yy) in enumerate(path)], [[w_ * a, 0.03 * a ** 0.5] for a in (0.35, 0.9, 0.95, 0.08)], m, NEAR, [f"{K.v(R)} * sin({t})", K.high(0.315 - up * 0.13), f"{K.v(R)} * cos({t})"], around=8, steps=2, hide="bottom", count=many, turn=[0, t, 0]))
    return out


mo = Kit("dm", "h - dm * ch")
ring_y = "(h - dm * ch - dm * (0.16 + rings * 0.062))"
one = [D.box(1.36, 0.12, 1.36, "body", ALL, round=0.006), D.skin([(0, y, 0) for y in (0.115, 0.17, 0.26, 0.4, 0.425, 0.47, 0.5, 0.525)], [[q, q] for q in (0.655, 0.668, 0.6, 0.51, 0.535, 0.54, 0.525, 0.48)], "body", MID, around=26, steps=1, hide="top bottom"), D.cyl(0.6, 0.42, "body", FAR, (0, 0.11, 0), top=0.5),
       D.lathe([["dm * 0.48", "dm * 0.52"], ["dm * 0.465", "h - dm * ch"]], "body", MID), D.lathe([["dm * 0.48", "dm * 0.52"], ["dm * 0.465", "h - dm * ch"]], "body", FAR),
       Kit("dm", ring_y + " + dm * 0.062 * i").skin([(0, y, 0) for y in (0.0, 0.016, 0.044, 0.06)], [[q, q] for q in (0.462, 0.502, 0.502, 0.462)], "body", NEAR, around=22, steps=1, hide="bottom top", count="rings"), D.cyl(0.495, "max(0.001, dm * 0.062 * rings)", "body", [1, 1], [0, ring_y, 0], when="rings > 0"),
       mo.lathe([[0.46, -0.13], [0.55, -0.11], [0.585, -0.06], [0.575, -0.015], [0.48, 0.01]], "body", MID),
       on("cap < 2", [carved_neck(mo, 0.0, 0.74, "body"), [tier(mo, 0.8 + 0.29 * k, 3 + k, 0.292, "body", shells=(2,) if k == 2 else (), feet=True) for k in range(4)], rope(mo, 1.962, 1.035, "body"), interlace(mo, 2.034, 0.32, 1.035, "body")]),
       # the second storey rises flush with the band: a frieze of scrolls and two tiers of niches, the lower one cut by the corners
       on("cap == 0", [mo.box(2.12, 0.05, 2.12, "body", ALL, (0, 2.352, 0), round=0.004), scroll_band(mo, 2.4, 0.26, 1.02, "body"), tier(mo, 2.68, 6, 0.302, "body", shells=(0, 2, 4), cut=True), tier(mo, 2.98, 6, 0.302, "body"), mo.box(2.12, 0.1, 2.12, "body", ALL, (0, 3.28, 0), round=0.006), mo.box(2.2, 0.1, 2.2, "body", ALL, (0, 3.38, 0), round=0.006)]),
       on("cap == 1", [mo.box(2.16, 0.12, 2.16, "body", ALL, (0, 2.352, 0), round=0.006)]),
       # the plainer capital of the courts: ribbons round the neck, a carved cube, a block above
       on("cap == 2", [leafy_neck(mo, "body"),
           mo.box(1.5, 0.66, 1.5, "body", ALL, (0, 0.6, 0), taper=0.76), cube_face(mo, 0.6, 0.66, 0.57, 0.75), mo.box(1.56, 0.07, 1.56, "body", ALL, (0, 1.255, 0), round=0.006), interlace(mo, 1.32, 0.4, 0.72, "body", 2, 10), mo.box(1.56, 0.1, 1.56, "body", ALL, (0, 1.71, 0), round=0.006)])]
ax, az = "(group == 1 || group == 3 ? (g % 2 - 0.5) * gap : group == 2 ? (g < 2 ? g - 0.5 : -0.5) * gap : 0)", "(group == 2 ? (g < 2 ? 0.5 : -0.5) * gap : group == 3 ? (g < 2 ? -0.5 : 0.5) * gap : 0)"
bw_, bd_ = "((group == 0 ? 0 : gap) + dm * cw)", "((group > 1 ? gap : 0) + dm * cw)"
moorish = recipe("column_moorish", "Slender Moorish column", M + "marble shafts of 14 to 30 cm across and 1.8 to 3.5 m high, 9 to 14 diameters with the capital, alone, in twos, threes or fours; three to ten thin rings under the capital; capitals of one or two tiers of muqarnas about as wide as two and a half shafts", [bw_, "h", bd_],
    [W(0.2, 0.11, 0.6), H(3.1, 1.5, 7), choice("cap", "Capitel", "Capital", "double", ("double", "Mocárabes em dois andares", "Muqarnas in two storeys"), ("single", "Mocárabes em um andar", "Muqarnas in one storey"), ("cube", "Cubo entrelaçado", "Interlaced cube")), choice("group", "Conjunto", "Set", "one", ("one", "Uma", "One"), ("two", "Par", "Pair"), ("three", "Três em canto", "Three in a corner"), ("four", "Quatro", "Four")), length("space", "Entre eixos", "Between axes", 0.5, 0.24, 1.6, when="group > 0"), count("rings", "Anéis finos sob o capitel", "Thin rings under the capital", 6, 0, 12), STONE("stucco_warm", "Pedra e estuque", "Stone and stucco"), stuff("second", "Fundo dos nichos", "Hollow of the niches", "stucco_shade", "stone plaster wall paint", "cap < 2")],
    [times(one, "many", ax, az), box(f"{bw_} - dm * 0.02", "dm * 0.098", "group == 3 ? %s - dm * 0.02 : dm * cw - dm * 0.02" % bd_, [0, "h - dm * 0.099", "group == 2 ? gap / 2 : 0"], "body", ALL, when="group > 0"), box("dm * cw - dm * 0.02", "dm * 0.098", "gap", ["-gap / 2", "h - dm * 0.099", "-dm * cw / 2 + dm * 0.01"], "body", ALL, when="group == 2")],
    dict(ch="cap == 0 ? 3.48 : cap == 1 ? 2.472 : 1.81", cw="cap == 2 ? 1.57 : 2.21", dm="clamp(w, h / 17, h / (cap == 0 ? 11 : 8.5))", gap="max(space, dm * (cw + 0.03))", many="group + 1"), loose=True, over="dm * 0.06", facts=[slim, fact("shafts", "Fustes", "Shafts", "many")], anchors=[under(bd_)])

# ------------------------------------------------------------------ Baroque: the axis itself winds, so the shaft is a wave from every side
def wind(r, t0, t1, seg, phase=0.0, pitch="pt", rise=0, fall=99):
    """A screw line round the axis, `seg` points to a turn; it comes out of the axis over the first `rise` points and goes back after `fall`."""
    near = lambda k: r * max(0.0, min(1.0, k / rise if rise else 1.0, (seg - k) / (seg - fall) if fall < seg else 1.0))
    return [[f"dm * {near(k) * math.cos(math.radians(phase + 360 * k / seg)):.4f}", f"{pitch} * {k / seg:.4f}", f"dm * {-near(k) * math.sin(math.radians(phase + 360 * k / seg)):.4f}"] for k in range(t0, t1 + 1)]
tw = Kit("dm", "y0 + pt * i")
VINE = [(0.0, 0.0, 0.02), (0.05, 0.08, 0.13), (0.06, 0.2, 0.11), (0.03, 0.32, 0.005)]
twisted = recipe("column_twisted", "Twisted column", M + "shafts of 0.25 to 1.30 m across, 8 to 10 diameters high, five to seven turns; the largest stand over altars at 11 m or more", ["dm * 1.4", "h", "dm * 1.4"],
    [W(0.4, 0.15, 1.8), H(3.6, 1.2, 20), choice("form", "Torção", "Twist", "wave", ("wave", "Salomônica", "Winding shaft"), ("strands", "Cordões trançados", "Twined strands"), ("ribbed", "Estrias em espiral", "Spiral ribs")), length("turn_", "Altura de cada volta", "Height of each turn", 0.75, 0.2, 4), switch("vine", "Videira dourada", "Gilded vine", False, "form == 0"), choice("pedestal", "Pedestal", "Pedestal", "none", ("none", "Sem", "None"), ("block", "Com pedestal", "With a pedestal")), STONE("marble_warm"), stuff("gilt", "Capitel e base", "Capital and base", "marble_warm", "stone metal wood paint")],
    [on("pedestal == 1", [D.box(1.38, 0.16, 1.38, "gilt", ALL, round=0.008), D.box(1.16, 1.02, 1.16, "gilt", ALL, (0, 0.15, 0), round=0.006), D.box(1.38, 0.14, 1.38, "gilt", ALL, (0, 1.16, 0), round=0.008), D.box(0.74, 0.66, 1.2, "body", MID, (0, 0.33, 0), round=0.006), D.box(1.2, 0.66, 0.74, "body", MID, (0, 0.33, 0), round=0.006)]),
     Kit("dm", "yb").box(1.34, 0.15, 1.34, "gilt", ALL, round=0.008), Kit("dm", "yb").lathe([[0.6, 0.15], [0.66, 0.24], [0.57, 0.42], [0.47, 0.53]], "gilt", MID),
     on("form == 0", [tube("dm * 0.39", wind(0.105, -1, 9, 8), tw.at([0, 0, 0]), "body", MID, count="turns", joined=True, grain="y", when="i > 0 && i < turns - 1"), tube("dm * 0.39", wind(0.105, 0, 9, 8, rise=3), tw.at([0, 0, 0]), "body", MID, count="turns", joined=True, grain="y", when="i == 0"), tube("dm * 0.39", wind(0.105, -1, 8, 8, fall=5), tw.at([0, 0, 0]), "body", MID, count="turns", joined=True, grain="y", when="i == turns - 1 && i > 0"), D.cyl(0.42, "sh", "body", FAR, [0, "y0", 0]),
         D.lathe([[0.49, 0.0], [0.5, 0.06], [0.37, 0.09]], "body", NEAR, [0, "y0 - dm * 0.03", 0]),
         tube("dm * 0.03", wind(0.4, 0, 8, 8, 165), tw.at([0, 0, 0]), "gilt", MID, count="vine ? turns : 0"),
         *[sheet("dm * 0.02", [[f"dm * {-a[2]}", f"dm * {a[1]}", f"dm * {a[0]}"], [f"dm * {a[2]}", f"dm * {a[1]}", f"dm * {a[0]}"], [f"dm * {b[2]}", f"dm * {b[1]}", f"dm * {b[0]}"], [f"dm * {-b[2]}", f"dm * {b[1]}", f"dm * {b[0]}"]], ["dm * 0.4 * cos(q)", "y0 + pt * (i + 0.5) / 6 - dm * (i % 2 == 0 ? 0.02 : 0.3)", "-dm * 0.4 * sin(q)"], "gilt", NEAR, let=dict(q="165 + (i + 0.5) * 60"), count="vine ? turns * 6 : 0", turn=[6, "q + 90", 0]) for a, b in zip(VINE, VINE[1:])]]),
     on("form == 1", [tube("dm * 0.24", wind(0.24, 0, 9, 8, ph), tw.at([0, 0, 0]), "body", MID, count="turns", joined=True, grain="y", when="i < turns - 1") for ph in (0, 120, 240)] + [tube("dm * 0.24", wind(0.24, 0, 8, 8, ph), tw.at([0, 0, 0]), "body", MID, count="turns", joined=True, grain="y", when="i == turns - 1") for ph in (0, 120, 240)] + [D.cyl(0.42, "sh", "body", FAR, [0, "y0", 0]), D.cyl(0.46, 0.1, "body", MID, [0, "y0 - dm * 0.04", 0])]),
     on("form == 2", [cyl("dm * 0.44", "sh", [0, "y0", 0], "body", ALL, "dm * 0.41"), *[tube("dm * 0.045", wind(0.415, 0, 6, 12, 60 * j, "(pt * 2)"), ["0", "y0 + pt * i", "0"], "body", MID if j % 2 == 0 else NEAR, count="turns", turn=[0, "i * 180", 0], section="square") for j in range(6)]]),
     Kit("dm", "h - dm * 1.1").lathe([[0.38, -0.09], [0.5, -0.02], [0.4, 0.05]], "gilt", NEAR), corinthian(Kit("dm", "h - dm * 1.1"), "gilt")],
    dict(dm="clamp(w, h / 12, h / (pedestal == 1 ? 8 : 6))", yb="pedestal == 1 ? dm * 1.3 : 0", y0="yb + dm * 0.5", sh="h - y0 - dm * 1.1", turns="max(2, round(sh / clamp(turn_, dm * 1.1, dm * 3)))", pt="sh / turns"), loose=True, over="dm * 0.09", facts=[slim, fact("turns", "Voltas", "Turns", "turns")], anchors=[under("dm * 1.3")])

# ------------------------------------------------------------------ Romanesque: a cube that learns to be round on its way down
rc = Kit("dm", "h - dm * 1.2")


def cushion(K, m="cap_", a=0.56, top=0.62, seg=4, wide=3):
    """A cube cut by a ball: a flat half-moon on each side, and between them the piece of ball that leads from the round neck to the corner."""
    R = a * math.sqrt(2)
    radius = lambda y: math.sqrt(R * R - (top - y) ** 2)
    rows, out = [], []
    for j in range(seg + 1):
        y = top * (0.0 if j == 0 else 1 - (1 - j / seg) ** 1.25 * 1.0)
        q = radius(y)
        t0 = math.degrees(math.acos(min(1.0, a / q)))
        rows.append([[q * math.sin(math.radians(t0 + (90 - 2 * t0) * k / wide)), y, q * math.cos(math.radians(t0 + (90 - 2 * t0) * k / wide))] for k in range(wide + 1)])
    for low, high in zip(rows, rows[1:]):
        for k in range(wide):
            out.append(sheet(K.v(0.016), K.rows([low[k], low[k + 1], high[k + 1], high[k]]), K.at((0, 0, 0)), m, MID, count=4, turn=[0, "i * 90", 0]))
    moon = lambda q: [[q * math.cos(math.radians(180 + 18 * k)), top + q * math.sin(math.radians(180 + 18 * k))] for k in range(11)]
    return [out, K.lathe([[0.45, 0.0], [0.6, 0.35], [0.56, top]], m, NEAR), *[K.prism(2 * a, moon(math.sqrt(R * R - a * a)), m, MID, turn=[0, t, 0]) for t in (0, 90)], *[K.prism(2 * a + 0.04, moon(0.44), m, NEAR, turn=[0, t, 0], round=0.012) for t in (0, 90)],
            K.box(2 * a, 0.27, 2 * a, m, ALL, (0, top - 0.005, 0)), K.box(2 * a, top, 2 * a, m, FAR, taper=0.75)]
romanesque = recipe("column_romanesque", "Romanesque column", M + "shafts of 0.18 to 1.00 m across, 4 to 10 diameters high, a base with spurs at its corners, a capital about as high as the shaft is thick, and a bevelled block above", ["dm * 1.6", "h", "dm * 1.6"],
    [W(0.36, 0.14, 2), H(2.4, 1, 10), choice("cap", "Capitel", "Capital", "cushion", ("cushion", "Cúbico", "Cushion"), ("scallop", "Em leques", "Scalloped"), ("leaves", "Folhas", "Leaves"), ("beasts", "Feras inventadas", "Invented beasts")), choice("shaft", "Fuste", "Shaft", "plain", ("plain", "Liso", "Plain"), ("spiral", "Espiral", "Spiral"), ("zigzag", "Ziguezague", "Zigzag")), STONE("limestone"), stuff("cap_", "Capitel e base", "Capital and base", "limestone", "stone wall rock wood")],
    [D.box(1.5, 0.2, 1.5, "cap_", ALL, round=0.01), D.lathe([[0.66, 0.2], [0.74, 0.27], [0.73, 0.36], [0.6, 0.43], [0.64, 0.51], [0.5, 0.58]], "cap_", MID), D.leaf([(0.62, 0.42, 0.1), (0.76, 0.38, 0.14), (0.9, 0.3, 0.1), (1.0, 0.2, 0.03)], 4, "cap_", MID, phase=45, rib=0.45, thick=0.02),
     D.lathe([[0.5, 0.56], ["dm * 0.46", "h - dm * 1.2"]], "body"), D.lathe([[0.45, 0], [0.55, 0.03], [0.55, 0.1], [0.45, 0.13]], "cap_", MID, [0, "h - dm * 1.3", 0]),
     on("shaft == 1", [tube("dm * 0.045", [[f"dm * {(0.485) * math.cos(math.radians(45 * j + 15 * k)):.4f}", f"sp * {k / 6:.4f}", f"dm * {-(0.485) * math.sin(math.radians(45 * j + 15 * k)):.4f}"] for k in range(7)], ["0", "dm * 0.58 + sp * i", "0"], "body", MID if j % 2 else NEAR, count="spn", turn=[0, "i * 90", 0], section="square") for j in range(8)]),
     on("shaft == 2", [Kit("dm", "0").prism(0.06, [[-0.128, 0.0], [0.0, 0.17], [0.128, 0.0], [0.128, 0.09], [0.0, 0.26], [-0.128, 0.09]], "body", NEAR, [f"dm * 0.465 * sin(i * 30)", "dm * 0.66 + (h - dm * 2.2) * floor(i / 12) / zn", "dm * 0.465 * cos(i * 30)"], count="zn * 12", turn=[0, "i * 30", 0])]),
     # the block above
     rc.box(1.3, 0.16, 1.3, "cap_", ALL, (0, 0.88, 0), taper=0.88), rc.box(1.5, 0.165, 1.5, "cap_", ALL, (0, 1.035, 0), round=0.008),
     on("cap == 0", [cushion(rc)]),
     on("cap == 1", [rc.box(1.14, 0.34, 1.14, "cap_", ALL, (0, 0.55, 0)), rc.lathe([[0.46, 0.0], [0.5, 0.3], [0.52, 0.56]], "cap_", MID), rc.box(1.06, 0.56, 1.06, "cap_", FAR, taper=0.8), *[rc.prism(d, [[-0.19, 0.56], [-0.17, 0.42], [-0.1, 0.33], [0, 0.3], [0.1, 0.33], [0.17, 0.42], [0.19, 0.56]], "cap_", MID, [f"i < 3 ? (i - 1) * dm * 0.38 : 0", y, "i < 3 ? 0 : (i - 4) * dm * 0.38"], count=6, turn=[0, "i < 3 ? 0 : 90", 0], round=0.012) for d, y in ((1.142, 0.0), (1.06, -0.1), (0.98, -0.19), (0.9, -0.27))]]),
     on("cap >= 2", [rc.lathe([[0.45, 0], [0.47, 0.3], [0.56, 0.66], [0.64, 0.9]], "cap_"), rc.plan(square(0.6), 0.12, "cap_", MID, (0, 0.78, 0))]),
     on("cap == 2", [rc.leaf([(0.47, 0.02, 0.15), (0.53, 0.3, 0.19), (0.6, 0.48, 0.13), (0.68, 0.52, 0.06), (0.7, 0.45, 0.03)], 8, "cap_", MID, rib=0.18, thick=0.025), rc.leaf([(0.52, 0.3, 0.12), (0.64, 0.62, 0.17), (0.78, 0.8, 0.1), (0.86, 0.78, 0.05), (0.85, 0.68, 0.03)], 4, "cap_", MID, phase=45, rib=0.25, thick=0.025), rc.leaf([(0.5, 0.35, 0.1), (0.57, 0.62, 0.12), (0.66, 0.76, 0.05), (0.68, 0.7, 0.03)], 4, "cap_", MID, rib=0.18, thick=0.025)]),
     on("cap == 3", [rc.leaf([(0.47, 0.02, 0.17), (0.54, 0.24, 0.2), (0.6, 0.36, 0.1), (0.64, 0.33, 0.03)], 8, "cap_", MID, rib=0.18, thick=0.025),
         *[getattr(rc, name)(*a, "cap_", lv, [f"dm * {r} * sin(i * 90 + 45) + dm * {sd} * cos(i * 90 + 45)", y, f"dm * {r} * cos(i * 90 + 45) - dm * {sd} * sin(i * 90 + 45)"], count=4, turn=[t, "i * 90 + 45", 0], **k) for name, a, r, sd, y, t, lv, k in (
             ("puff", (0.4, 0.42, 0.42), 0.6, 0, 0.42, 14, MID, dict(round=0.18)), ("box", (0.24, 0.13, 0.26), 0.82, 0, 0.56, 8, ALL, dict(round=0.05)), ("box", (0.2, 0.07, 0.2), 0.8, 0, 0.45, 24, MID, dict(round=0.02)),
             *[("box", (0.1, 0.09, 0.08), 0.76, q * 0.11, 0.7, 0, NEAR, dict(round=0.03)) for q in (-1, 1)], *[("box", (0.08, 0.2, 0.05), 0.62, q * 0.2, 0.7, -14, MID, dict(round=0.02)) for q in (-1, 1)])],
         rc.puff(0.62, 0.3, 0.2, "cap_", MID, [f"dm * 0.6 * sin(i * 90)", 0.42, "dm * 0.6 * cos(i * 90)"], count=4, turn=[10, "i * 90", 0], round=0.09)])],
    dict(dm="clamp(w, h / 13, h / 4)", spn="max(1, round((h - dm * 1.9) / (dm * 1.5)))", sp="(h - dm * 1.9) / spn", zn="max(1, min(40, round((h - dm * 2) / (dm * 0.3))))"), loose=True, over="dm * 0.05", facts=[slim], anchors=[under("dm * 1.5")])

# ------------------------------------------------------------------ Gothic: shafts grown together, each going to its own rib
ring_ = lambda r, k, q, phase=0: [(r * math.cos(math.radians(phase + 360 * j / k)), r * math.sin(math.radians(phase + 360 * j / k)), q) for j in range(k)]
PIERS = (("four", [(0, 0, 0.34), *ring_(0.345, 4, 0.135)]), ("eight", [(0, 0, 0.36), *ring_(0.375, 4, 0.11), *ring_(0.36, 4, 0.085, 45)]), ("many", [(0, 0, 0.36), *ring_(0.395, 4, 0.09), *ring_(0.375, 4, 0.075, 45), *ring_(0.375, 8, 0.045, 22.5)]))
gt = Kit("dm", "h - dm * ch")


def pier_():
    out = []
    for k, (_, circles) in enumerate(PIERS):
        grown = lambda a: [(x * 1.02, y * 1.02, r + a) for x, y, r in circles]
        plan_, line, line2 = cluster(circles), cluster(circles, 5 if k == 0 else 4 if k == 1 else 3), cluster(circles, 2)
        shafts = [c for c in circles[1:] if c[2] > 0.05]
        out.append(on(f"form == {k}", [D.plan(plan_, "h - dm * 0.5", "body", NEAR, (0, 0.3, 0)), D.plan(line2, "h - dm * 0.5", "body", [1, 1] if k else FROM_MID, (0, 0.3, 0)), *([D.cyl(0.44, "h - dm * 0.5", "body", FAR, (0, 0.3, 0))] if k else []),
            D.plan(cluster([(x, y, r + 0.05) for x, y, r in circles], 3), 0.3, "body", MID, (0, 0.17, 0)), D.ring([[-0.03, 0], [0.05, 0.02], [0.03, 0.09], [-0.03, 0.11]], line2, "body", [1, 1], (0, 0.46, 0)), D.ring([[-0.03, 0], [0.045, 0.0], [0.055, 0.025], [0.045, 0.05], [0.02, 0.07], [0.03, 0.09], [0.0, 0.11], [-0.03, 0.11]], line, "body", NEAR, (0, 0.46, 0)),
            D.ring([[-0.02, 0], [0.028, 0.015], [0.028, 0.045], [-0.02, 0.06]], line, "body", NEAR, [0, "dm * 0.6 + (h - dm * (1.1 + ch)) * (i + 1) / (rings + 1)", 0], count="rings"),
            on("cap < 2", [gt.ring([[-0.02, 0], [0.035, 0.012], [0.035, 0.04], [-0.02, 0.055]], line, "body", NEAR), gt.ring([[-0.02, 0.2], [0.0, 0.2], [0.03, 0.3], [0.075, 0.385], [0.075, 0.42], [-0.02, 0.44]], line, "body", NEAR), gt.ring([[-0.02, 0.2], [0.0, 0.2], [0.075, 0.4], [-0.02, 0.44]], line2, "body", [1, 1])]),
            gt.plan(cluster([(x * 1.05, y * 1.05, r + 0.085) for x, y, r in circles], 3), 0.1, "body", MID, (0, 0.43, 0), when="cap < 2"),
            on("cap == 1", [[sheet("dm * 0.02", [[f"dm * {-w0}", f"dm * {y0}", f"dm * {r0}"], [f"dm * {w0}", f"dm * {y0}", f"dm * {r0}"], [f"dm * {w1}", f"dm * {y1}", f"dm * {r1}"], [f"dm * {-w1}", f"dm * {y1}", f"dm * {r1}"]], gt.at([x, 0, -y]), "body", MID, count=3, turn=[0, f"{math.degrees(math.atan2(y, x)) + 90:.3f} + (i - 1) * 62", 0]) for (r0, y0, w0), (r1, y1, w1) in zip(*(lambda q: (q, q[1:]))([(r + 0.005, 0.06, r * 0.42), (r + 0.03, 0.22, r * 0.55), (r + 0.085, 0.31, r * 0.35), (r + 0.1, 0.27, r * 0.12)]))] for x, y, r in shafts])]))
    return out


clustered = recipe("column_clustered", "Clustered pier", M + "naves with piers of 0.90 to 2.50 m across and 5 to 20 m high to the springing, 4 to 12 widths, 4 to 24 shafts of 12 to 30 cm, high moulded bases and rings where long shafts are joined", ["dm * 1.12", "h", "dm * 1.12"],
    [W(1.0, 0.35, 3, "Largura do pilar", "Width of the pier"), H(6.5, 1.8, 22), choice("form", "Feixe", "Bundle", "eight", ("four", "Quatro fustes", "Four shafts"), ("eight", "Oito fustes", "Eight shafts"), ("many", "Dezesseis fustes", "Sixteen shafts")), choice("cap", "Capitel", "Capital", "moulded", ("moulded", "Moldurado", "Moulded"), ("leaves", "Folhas", "Leaves"), ("none", "Contínuo, sem capitel", "Running on, none")), count("rings", "Anéis no fuste", "Rings on the shafts", 1, 0, 6), STONE("limestone")],
    [D.plan(poly(0.6, 8, 22.5), 0.18, "body", ALL, round=0.01), D.plan(poly(0.56, 8, 22.5), 0.06, "body", MID, (0, 0.17, 0)), D.plan(poly(0.53, 8, 22.5), 0.3, "body", FAR, (0, 0.17, 0)), gt.plan(poly(0.56, 8, 22.5), 0.2, "body", FAR, (0, 0.33, 0), when="cap < 2"), pier_()],
    dict(dm="clamp(w, h / 12, h / 3.6)", ch="cap == 2 ? 0.1 : 0.53"), loose=True, over="dm * 0.05", facts=[fact("ratio", "Altura em larguras", "Height in widths", "h / dm"), fact("shafts", "Fustes", "Shafts", "form == 0 ? 4 : form == 1 ? 8 : 16")], anchors=[under("dm * 1.1")])

# ------------------------------------------------------------------ columns that branch
fi, fj = "(i * 360 / arms + 360 / arms / 2)", "(floor(i / tw) * 360 / arms + 360 / arms / 2)"
tree_ = lambda r, y: [f"{r} * sin(q)", y, f"{r} * cos(q)"]
STAR = [q for a, b in zip(poly(0.5, 10), poly(0.415, 10, 18)) for q in ([*a, 0, 0], [*b, 0, 0])]
branching = recipe("column_branching", "Branching column", M + "trunks of 0.35 to 2.10 m across that part at 45 to 65% of the height into 3 to 6 branches, and these into two or three more, each at 15 to 40 degrees from the vertical; halls of 5 to 20 m", ["w", "h", "w"],
    [length("w", "Abertura no topo", "Spread at the top", 4.2, 1.6, 16, "r"), H(6.5, 2.6, 20), choice("form", "Feitio", "Making", "stone", ("stone", "Pedra, com nós", "Stone, with knots"), ("steel", "Tubos de aço", "Steel tubes"), ("timber", "Madeira curva", "Curved timber")), length("size", "Grossura do tronco", "Thickness of the trunk", 0.62, 0.2, 2.2), ratio("fork", "Altura da forquilha", "Height of the fork", 0.5, 0.3, 0.7), count("arms", "Galhos", "Branches", 4, 3, 6), count("tw", "Ramos por galho", "Twigs on each branch", 2, 2, 3, "form < 2"), stuff("body", "Material", "Material", "limestone", "stone wall metal wood paint"), stuff("joint", "Nós e ponteiras", "Knots and tips", "limestone_grey", "stone metal wood paint")],
    [on("form == 0", [Kit("dm", "0").lathe([[0.8, 0], [0.8, 0.12], [0.58, 0.44], [0.4, 0.47]], "joint", MID), D.plan([[a, b] for a, b, *_ in STAR], "yf * 0.6 - dm * 0.4", "body", ALL, (0, 0.44, 0)), D.plan([[a * 0.95, b * 0.95] for a, b in fluted(0.5, 20, 0.025)], "yf * 0.4", "body", NEAR, [0, "yf * 0.6", 0]), D.cyl(0.46, "yf * 0.4", "body", FROM_MID, [0, "yf * 0.6", 0]), D.plan(poly(0.53, 20), 0.1, "joint", NEAR, [0, "yf * 0.6 - dm * 0.05", 0]),
         D.lathe([[0.42, -0.62], [0.63, -0.3], [0.69, 0.02], [0.6, 0.36], [0.36, 0.6], [0.0, 0.66]], "joint", MID, [0, "yf", 0]), D.ball(0.62, "joint", FAR, [0, "yf", 0]),
         rod(tree_("dm * 0.2", "yf + dm * 0.2"), tree_("r1", "y1"), "dm * 0.24", "body", ALL, "dm * 0.19", let=dict(q=fi), count="arms"), D.lathe([[0.18, -0.28], [0.3, 0.02], [0.0, 0.3]], "joint", NEAR, ["r1 * sin(i * 360 / arms + 180 / arms)", "y1", "r1 * cos(i * 360 / arms + 180 / arms)"], count="arms")]),
     on("form == 1", [cyl("dm * 0.75", 0.05, [0, 0, 0], "joint", ALL, round=0.006), cyl(0.018, 0.03, ["dm * 0.62 * cos(i * 45)", 0.05, "dm * 0.62 * sin(i * 45)"], "joint", NEAR, count=8), *[tube("dm * 0.17", [[0, 0.04, "dm * 0.24"], [0, "yf * 0.96", "dm * 0.24"], [0, "yf + (y1 - yf) * 0.3", "dm * 0.24 + (r1 - dm * 0.24) * 0.16"], [0, "y1", "r1"]], [0, 0, 0], "body", ALL, count="arms", turn=[0, fi, 0], bend="dm")], [cyl("dm * 0.34", 0.04, [0, f"yf * {k}", 0], "joint", MID) for k in (0.33, 0.66)], ball("dm * 0.2", ["r1 * sin(i * 360 / arms + 180 / arms)", "y1", "r1 * cos(i * 360 / arms + 180 / arms)"], "joint", MID, count="arms")]),
     on("form < 2", [rod(["r1 * sin(q)", "y1", "r1 * cos(q)"], ["r2 * sin(q2)", "h - 0.05", "r2 * cos(q2)"], "dm * (form == 0 ? 0.15 : 0.12)", "body", ALL, "dm * (form == 0 ? 0.1 : 0.07)", let=dict(q=fj, k="i % tw - (tw - 1) / 2", q2="q + k * 360 / arms / tw", r2="(tw == 3 && k == 0 ? 0.62 : 1) * (w / 2 - 0.02 - dm * 0.13)"), count="arms * tw"),
         prism(0.07, [[f"(dm * 0.13 + 0.02) * {a:.4f}", f"(dm * 0.13 + 0.02) * {b:.4f}"] for a, b in poly(1, 8, 22.5)], ["r2 * sin(q2)", "h - 0.035", "r2 * cos(q2)"], "joint", MID, turn=[-90, 0, 0], let=dict(q=fj, k="i % tw - (tw - 1) / 2", q2="q + k * 360 / arms / tw", r2="(tw == 3 && k == 0 ? 0.62 : 1) * (w / 2 - 0.02 - dm * 0.13)"), count="arms * tw")]),
     on("form == 2", [lathe([["dm * 0.75", 0], ["dm * 0.75", 0.05], ["dm * 0.62", 0.12], ["dm * 0.62", 0.42], ["dm * 0.5", 0.42]], [0, 0, 0], "joint", MID), part("tube", "body", ALL, [0, 0, 0], points=[["-dm * 0.13", "-dm * 0.11"], ["dm * 0.13", "-dm * 0.11"], ["dm * 0.13", "dm * 0.11"], ["-dm * 0.13", "dm * 0.11"]], path=[[0, 0.03, "dm * 0.34"], [0, "yf * 0.8", "dm * 0.36"], [0, "yf", "dm * 0.4 + ro * 0.02"], [0, "yf + (h - yf) * 0.3", "dm * 0.4 + ro * 0.12"], [0, "yf + (h - yf) * 0.6", "dm * 0.4 + ro * 0.35"], [0, "yf + (h - yf) * 0.84", "dm * 0.4 + ro * 0.68"], [0, "h - dm * 0.12", "dm * 0.4 + ro"]], count="arms * 2", turn=[0, "i * 180 / arms", 0], grain="y"),
         cyl("dm * 0.32", "yf * 0.9", [0, 0.03, 0], "joint", MID), [part("tube", "joint", MID, [0, y, 0], points=[["-0.03", "-dm * 0.06"], ["0.03", "-dm * 0.06"], ["0.03", "dm * 0.06"], ["-0.03", "dm * 0.06"]], path=[[f"({r}) * {math.cos(math.radians(a)):.4f}", 0, f"-({r}) * {math.sin(math.radians(a)):.4f}"] for a in [*range(0, 360, 20), 0]]) for r, y in (("dm * 0.55", "yf * 0.8"), ("dm * 0.62 + ro * 0.35", "yf + (h - yf) * 0.6"))],
         cyl("dm * 0.16", 0.05, ["(w / 2 - dm * 0.16) * sin(i * 180 / arms)", "h - 0.05", "(w / 2 - dm * 0.16) * cos(i * 180 / arms)"], "joint", MID, count="arms * 2")])],
    dict(dm="clamp(size, h / 30, min(h / 5, w / 3.4))", yf="h * fork", y1="yf + (h - yf) * 0.52", r1="w * 0.2", ro="w / 2 - dm * 0.56"), loose=True, over="dm * 0.35 + 0.03", facts=[fact("tips", "Pontos de apoio no topo", "Points held up", "form < 2 ? arms * tw : arms * 2")], anchors=[under("dm * 1.4")])


# ------------------------------------------------------------------ a draped woman, drawn by measure after the maidens of the Erechtheion; the face is nobody's
# every number is a hundredth of the height from her soles to the top of the slab she carries; x to her left, z to the front
class Smooth:
    """What stands beside a height in a table of (height, values...), on a curve that never swings beyond its points."""

    def __init__(self, *rows):
        self.y, self.v = [q[0] for q in rows], [q[1:] for q in rows]
        self.d = []
        for c in range(len(self.v[0])):
            h = [b - a for a, b in zip(self.y, self.y[1:])]
            g = [(b[c] - a[c]) / k for a, b, k in zip(self.v, self.v[1:], h)]
            inner = [0.0 if a * b <= 0 else 3 * (p + q) / ((2 * q + p) / a + (q + 2 * p) / b) for a, b, p, q in zip(g, g[1:], h, h[1:])]
            self.d.append([g[0], *inner, g[-1]])

    def __call__(self, y):
        y = min(self.y[-1], max(self.y[0], y))
        i = next(k for k in range(len(self.y) - 1) if y <= self.y[k + 1])
        h = self.y[i + 1] - self.y[i]
        t = (y - self.y[i]) / h
        a, b, c, e = 2 * t ** 3 - 3 * t * t + 1, (t ** 3 - 2 * t * t + t) * h, 3 * t * t - 2 * t ** 3, (t ** 3 - t * t) * h
        return tuple(a * p + b * self.d[k][i] + c * q + e * self.d[k][i + 1] for k, (p, q) in enumerate(zip(self.v[i], self.v[i + 1])))


# her outline without the arms: height, half width to her right and to her left, depth before and behind, how far the middle stands forward
BODY = Smooth((0, 9.4, 10.1, 7.2, 7.6, 0.2), (6, 9.4, 10.2, 7.1, 7.6, 0.2), (10, 9.5, 10.4, 7.0, 7.6, 0.2), (16, 9.8, 10.4, 6.9, 7.6, 0.2), (22, 9.9, 10.0, 6.9, 7.7, 0.2), (26, 9.9, 9.5, 6.9, 7.8, 0.2), (30, 10.0, 9.9, 6.9, 7.9, 0.2), (34, 10.4, 10.1, 6.9, 8.0, 0.2), (40, 10.5, 10.2, 7.0, 8.2, 0.2), (46, 10.5, 10.0, 7.0, 8.2, 0.2), (50, 10.1, 9.6, 6.9, 7.8, 0.2), (54, 9.4, 9.1, 6.7, 7.2, 0.1), (57, 8.9, 8.8, 6.5, 6.8, 0.0), (60, 8.6, 8.6, 6.3, 6.6, -0.1), (64, 8.5, 8.6, 6.2, 6.9, -0.2), (67, 8.6, 8.8, 6.0, 7.2, -0.3), (69.5, 8.6, 8.9, 5.4, 7.1, -0.4), (71.5, 7.8, 8.5, 4.6, 6.3, -0.4), (73, 6.2, 7.2, 3.9, 5.2, -0.3), (74.3, 4.2, 4.6, 3.4, 4.2, 0.0), (75.3, 3.35, 3.6, 2.9, 3.7, 0.2), (77, 3.05, 3.2, 2.2, 3.6, 0.3), (80, 2.85, 2.95, 1.9, 3.4, 0.2))
LEG = Smooth((0, 5.8, 2.0, 3.1, 0.9), (8, 5.6, 1.5, 3.0, 1.3), (14, 5.4, 1.5, 2.8, 1.6), (20, 5.2, 2.3, 2.6, 1.9), (25, 5.05, 4.0, 2.5, 2.1), (29, 5.0, 4.9, 2.7, 2.1), (34, 4.9, 4.2, 3.2, 1.9), (40, 4.8, 3.3, 3.6, 1.5), (48, 4.7, 1.8, 3.3, 1.0), (56, 4.6, 0.3, 3.4, 0.2))  # the free leg: where, how far forward, how broad, and how deep the valley beside it
BREAST = ((-5.6, 66.3), (5.9, 66.7))


def form(phi, y, off=0.0):
    """A point of the bare body, `phi` degrees from the front towards her left, `off` before its surface."""
    right, left, front, back, z0 = BODY(y)
    s, c = B_(phi), A_(phi)
    e = 0.8 + 0.2 * step_((y - 71) / 4)
    x = (left if s > 0 else right) * math.copysign(abs(s) ** e, s)
    z = z0 + (front if c > 0 else back) * math.copysign(abs(c) ** e, c)
    if c > 0:
        at, out, wide, valley = LEG(y)
        z += (out * bell_(x - at, wide) - valley * bell_(x - at + 4.2, 1.15) - 0.45 * valley * bell_(x - at - 4.0, 1.2) + 0.9 * bell_(x + 0.3, 4.5) * bell_(y - 50.5, 4.5) - 0.5 * bell_(x - 0.1, 1.8) * bell_(y - 66.5, 4.0)) * step_(c / 0.35)
        z += sum(2.1 * bell_(x - bx, 2.6) * bell_(y - by, 3.4 if y > by else 2.5) for bx, by in BREAST) * step_(c / 0.35)
    return [x + off * s, y, z + off * c]


def across(x, y):
    """How many degrees from the front the bare body is `x` wide at this height."""
    right, left, *_ = BODY(y)
    e = 0.8 + 0.2 * step_((y - 71) / 4)
    return math.copysign(math.degrees(math.asin(min(1.0, abs(x) / (left if x > 0 else right)) ** (1 / e))), x)


def line_(*points):
    """A fold from its lower end (0) to its upper end (1): (part of the way, how far across the front, height, how far it stands out); a place
    given in brackets is in degrees from the front."""
    return Smooth(*[(t, x[0] if isinstance(x, tuple) else across(x, y), y, h) for t, x, y, h in points])


HALF = (None, ((0.3, 0.75), (0.7, 0.75)), ((0.5, 1.0),))  # the same for the medium and the far view
FOLD = ((0.2, 0.14), (0.4, 0.95), (0.6, 0.95), (0.8, 0.14))  # across a hollow: how far over, how deep; the ridges stay broad, the walls fall steeply


DRAWN = (NEAR, [1, 1], FAR)  # what is carved apart for each of the three distances


def drape(K, m, lines, hollows, parts, inner=FOLD, more=None, lip=False, lv=NEAR, steps=2):
    """Cloth as one carved surface. `lines` are its ridges, side by side; between two of them the stone is hollowed out as deep as `hollows`
    says, in the shape `inner`. `parts`: where along the folds the rows lie. `more(phi, y)`: what is carved
    across them. `lip`: the lower edge turns in to the body."""
    rows = []
    for t in parts:
        row, at = [], [l(t) for l in lines]
        for i, (p, y, h) in enumerate(at):
            row.append((p, y, h))
            if inner and i + 1 < len(at):
                q, z, g = at[i + 1]
                d = hollows[i](t)[0]
                row += [(p + (q - p) * u, y + (z - y) * u, h + (g - h) * u - d * share) for u, share in inner]
        rows.append([form(p, y, h + (more(p, y) if more else 0.0)) for p, y, h in row])
        if lip and t == parts[0]:
            rows[-1:] = [[form(p, y + up, min(h - 0.8, -0.9) if turn is None else h + (more(p, y) if more else 0.0) + turn) for p, y, h in row] for up, turn in ((0.4, None), (0.02, -0.4), (0.0, -0.05), (0.2, 0.14))]
    return net(K, rows, m, lv, 0.3, steps=steps)


evenly = lambda many, a=0.0, b=1.0: [a + (b - a) * k / (many - 1) for k in range(many)]


def skirt(K, m, level=0, wash=None, foot=0.0):
    """Before: over the standing leg eight deep flutes, uneven; a channel between the legs; the free thigh and knee smooth, thin creases drawn from
    them to the hip; below the knee the cloth falls straight and heavy. Behind: broad flutes. `wash`: its stone, with what the rain has left on it. `foot`: how far up it begins, a share of its height."""
    F = lambda *x, h=(0.2, 0.2, 0.2): line_(*[(y / 58, q, 0.35 + y * 57.65 / 58, h[0] + (h[1] - h[0]) * min(1, y / 29) + (h[2] - h[1]) * max(0, (y - 29) / 29)) for y, q in zip((0, 10, 20, 30, 40, 50, 58), x)])
    D = lambda low, mid, top: Smooth((0, low * 1.5), (0.35, mid * 1.6), (0.7, mid * 1.5), (1, top * 1.6))
    front = [(F((-99,), (-99,), (-99,), (-99,), (-99,), (-99,), (-99,), h=(-0.4, -0.4, -0.8)), D(0.3, 0.3, 0.2)),
             (F(-9.0, -9.15, -9.4, -9.6, -9.75, -9.6, -8.6, h=(0.3, 0.25, 0.1)), D(0.75, 0.8, 0.3)),
             (F(-7.9, -8.05, -8.2, -8.45, -8.5, -8.3, -7.6, h=(0.45, 0.4, 0.3)), D(0.9, 1.15, 0.5)),
             (F(-7.0, -7.1, -7.3, -7.45, -7.5, -7.3, -6.7, h=(0.0, -0.15, 0.0)), D(0.5, 0.45, 0.3)),
             (F(-5.9, -6.1, -6.3, -6.5, -6.55, -6.35, -5.8, h=(0.5, 0.45, 0.35)), D(1.2, 1.5, 0.6)),
             (F(-4.3, -4.4, -4.5, -4.7, -4.75, -4.6, -4.4, h=(0.6, 0.5, 0.4)), D(0.45, 0.4, 0.3)),
             (F(-3.0, -3.2, -3.35, -3.45, -3.45, -3.35, -3.3, h=(0.45, 0.45, 0.4)), D(1.0, 1.35, 0.6)),
             (F(-1.95, -2.2, -2.35, -2.4, -2.4, -2.35, -2.3, h=(0.1, -0.1, 0.1)), D(0.5, 0.45, 0.3)),
             (F(-0.4, -0.75, -1.05, -1.3, -1.45, -1.4, -1.2, h=(0.7, 0.6, 0.45)), D(1.7, 2.0, 0.9)),
             (F(2.5, 2.0, 1.5, 1.05, 0.85, 0.75, 0.5, h=(0.6, 0.35, 0.3)), D(0.5, 0.2, 0.3)),
             (F(4.6, 3.9, 3.2, 3.1, 4.0, 5.0, 4.2, h=(0.5, 0.05, 0.15)), D(0.75, 0.08, 0.35)),
             (F(6.7, 6.1, 5.2, 5.0, 5.9, 6.8, 5.6, h=(0.5, 0.05, 0.15)), D(0.8, 0.08, 0.35)),
             (F(8.2, 7.8, 7.2, 6.8, 7.4, 7.9, 6.4, h=(0.4, 0.05, 0.15)), D(0.7, 0.14, 0.3)),
             (F(9.3, 9.2, 8.9, 8.6, 8.8, 8.7, 7.2, h=(0.45, 0.35, 0.2)), D(0.6, 0.7, 0.3)),
             (F((99,), (99,), (99,), (99,), (99,), (99,), (99,), h=(-0.4, -0.4, -0.8)), None)]
    ts = ([0, 0.07, 0.18, 0.32, 0.46, 0.58, 0.72, 0.86, 1], [0, 0.18, 0.36, 0.5, 0.65, 0.82, 1], [0, 0.5, 0.78, 1])[level]
    ts = [foot + (1 - foot) * t for t in (ts if foot == 0 else (0, 0.4, 1))]
    k = dict(lv=DRAWN[level], inner=((0.17, 0.12), (0.35, 0.8), (0.5, 1.0), (0.65, 0.8), (0.83, 0.12)) if level == 0 else HALF[level], steps=1 if level else 2)
    behind = [82, 101, 121, 134, 152, 170, 183, 201, 216, 234, 247, 263, 279]
    back = [F(*[(q + 2.2 * math.sin(y * 0.09 + q),) for y in (0, 10, 20, 30, 40, 50, 58)], h=(0.3 + 0.2 * math.sin(q), 0.25 + 0.2 * math.sin(q), -1.2)) for q in behind]
    sides = ([q for q, _ in front], [d for _, d in front[:-1]]), (back, [D(0.9 + 0.3 * math.sin(q * 2), 1.0 + 0.4 * math.sin(q * 2), 0.4) for q in behind[:-1]])
    if level == 2:  # from far off half as many folds behind
        sides = sides[0], (back[::2], [D(1.3, 1.4, 0.5)] * (len(back) // 2))
    return [{**drape(K, wash or m, lines, hollows, ts, **k), "fit": True} for lines, hollows in sides]


CREASES = [(((-4.7, 73.6), (-2.9, 70.2), (-1.3, 68.95), (0.1, 68.45), (1.5, 68.9), (3.2, 70.4), (5.0, 73.6)), 1.6, 0.72), (((-5.0, 73.0), (-3.2, 69.0), (-1.5, 67.5), (-0.1, 66.95), (1.3, 67.3), (3.2, 68.9), (5.4, 72.8)), 1.0, 0.75),
           (((-4.4, 72.2), (-2.6, 68.0), (-1.1, 65.2), (0.3, 64.0)), 0.75, 0.62), (((-5.0, 61.2), (-2.2, 62.0), (0.8, 63.4), (3.6, 66.2)), 0.5, 0.62), (((-3.6, 60.2), (-1.0, 61.0), (2.4, 63.0), (4.6, 65.4)), 0.42, 0.58), (((-1.0, 65.0), (1.6, 66.0), (4.4, 69.8)), 0.34, 0.6), (((-5.4, 64.6), (-3.6, 63.6), (-1.2, 63.9)), 0.3, 0.55), (((2.6, 59.4), (4.2, 62.0), (5.4, 66.0)), 0.34, 0.5)]
CREASES = [(line[0][0], line[-1][0], Smooth(*line), high, wide) for line, high, wide in CREASES]


def on_chest(phi, y, least=0.0):
    """What is carved across the cloth of the breast: a long fold that hangs in a U from pin to pin, a second under it, a few drawn aslant. Each
    is a ridge with a groove above it and dies out at its ends. `least`: none narrower than this, for a coarse net."""
    if abs(phi) > 60 or y < 58.5:
        return 0.0
    right, left, *_ = BODY(y)
    x = (left if phi > 0 else right) * math.copysign(abs(B_(phi)) ** (0.8 + 0.2 * step_((y - 71) / 4)), phi)
    d = 0.42 * step_((73.9 - 3.3 * max(0.0, 1 - (abs(x - 0.4) / 4.7) ** 2.3) - y) / 0.45) - 0.3  # above this line her neck is bare
    for a, b, line, high, narrow in CREASES:
        if a <= x <= b:
            y0, wide = line(x)[0], max(least, narrow)
            high *= narrow / wide
            t = (y - y0) / math.hypot(1, (line(x + 0.05)[0] - y0) / 0.05) / wide
            d += high * math.sin(math.pi * (x - a) / (b - a)) ** 0.6 * (math.exp(-t * t) - 0.75 * math.exp(-((t - 1.6) / 1.05) ** 2))
    return d


def breast_cloth(K, m, level=0):
    """The calm sheet over the breast, from pin to pin. On her right its edge rolls over beside the long folds, on her left it is lost under them;
    below it turns back with a small round lip, crooked, and goes round into the folds."""
    hem = lambda x: 58.35 + 0.42 * math.sin(0.93 * x + 0.9) + 0.26 * math.sin(2.1 * x + 0.4) + 0.18 * math.sin(3.7 * x * (1 + 0.03 * x) + 2) - 0.9 * step_((-x - 3.9) / 1.6) - 1.2 * step_((x - 4.2) / 2.0)
    wave = lambda y: 0.18 * math.sin(y * 1.3 + 1) + 0.12 * math.sin(y * 2.9) - 0.15 * bell_(y - 64.5, 2.2)  # how crooked the edge is
    spots = [(-5.85, -5.2, 72.0, -0.45, 1.0), (-5.8, -5.15, 72.0, 0.75, 1.0), (-5.5, -5.05, 72.1, 1.35, 1.0), (-5.05, -4.9, 72.3, 1.15, 0.9)]  # across below and above, top, how it stands beside the sheet, how much of the wave it takes
    spots += [(-4.6 + 11.2 * u, -4.5 + 10.0 * u, 72.8 + 1.6 * min(1, 4 * u + 0.3, 5 * (1 - u)) ** 0.6, 1.0, max(0.0, 0.7 - 5 * u)) for u in evenly((34, 20, 5)[level])]
    lines = []
    for x, x1, top, stand, part_ in spots:
        lines.append(Smooth(*[(t, across(a - part_ * wave(y), y), y, h * stand if stand > 0 else stand) for t, a, y, h in ((0, x, hem(x), 1.5), (0.14, x, 60.9, 1.15), (0.3, x * 0.95 + x1 * 0.05, 62.8, 0.85), (0.5, x * 0.85 + x1 * 0.15, 65.6, 0.6), (0.75, x * 0.5 + x1 * 0.5, 65.6 + (top - 65.6) * 0.5, 0.35), (1, x1, top, 0.12))]))
    return [drape(K, m, lines, [None] * len(lines), ([0, 0.015, 0.045, *evenly(42, 0.08, 1.0)], evenly(27), evenly(4))[level], inner=(), more=(on_chest, lambda phi, y: on_chest(phi, y, 1.05), None)[level], lip=level == 0, lv=DRAWN[level], steps=1)]


def falls(K, m, level=0):
    """To both sides of it: long narrow folds from the shoulder past the hip, each ending lower than the one before."""
    L = lambda phi, low, top, h0, h1, h2: line_((0, (phi[0],), low, h0), (0.3, (phi[1],), low + (top - low) * 0.3, h0 * 0.9 + h1 * 0.1), (0.6, (phi[2],), low + (top - low) * 0.6, h1), (1, (phi[3],), top, h2))
    D = lambda low, mid, top: Smooth((0, low * 1.25), (0.45, mid * 1.3), (0.8, top * 2.2), (1, top))
    right = [(L((-126, -124, -118, -108), 44.5, 70.5, -0.5, -0.4, -0.5), D(0.8, 0.7, 0.1)), (L((-113, -112, -107, -99), 42.6, 70.2, 1.6, 0.7, -0.2), D(1.5, 1.0, 0.2)), (L((-100, -100, -97, -90), 42.2, 70.0, 2.5, 0.8, 0.0), D(1.8, 1.1, 0.2)),
             (L((-88, -89, -87, -80), 44.6, 70.3, 3.0, 0.9, 0.1), D(1.9, 1.1, 0.25)), (L((-77, -78, -77, -71), 47.4, 70.7, 2.7, 0.95, 0.1), D(1.8, 1.2, 0.3)), (L((-66, -67, -67, -63), 50.6, 71.2, 2.3, 0.95, 0.15), D(1.7, 1.2, 0.3)),
             (L((-55, -56, -58, -56), 53.6, 71.8, 2.1, 0.9, 0.15), D(1.6, 1.3, 0.3)), (L((-45, -45, -46, -45), 56.2, 72.2, 1.5, 0.75, 0.1), D(1.2, 0.8, 0.2)), (L((-34, -33, -34, -34), 57.6, 72.6, 0.9, 0.35, 0.0), D(0.2, 0.2, 0.1)), (L((-22, -22, -22, -22), 58.2, 72.6, -0.3, -0.3, -0.3), None)]
    left = [(L((34, 34, 36, 40), 57.6, 72.9, 0.2, -0.1, -0.3), D(0.0, 0.0, 0.0)), (L((38, 38, 40, 43), 57.0, 72.9, 1.75, 0.95, 0.2), D(1.1, 0.9, 0.2)), (L((43, 44, 46, 46), 56.0, 72.8, 1.6, 0.8, 0.1), D(1.4, 1.1, 0.3)), (L((52, 53, 54, 53), 53.6, 72.6, 2.0, 0.9, 0.15), D(1.5, 1.2, 0.3)), (L((62, 63, 63, 60), 50.8, 72.0, 1.9, 0.9, 0.15), D(1.6, 1.2, 0.3)), (L((72, 73, 72, 68), 48.6, 71.5, 1.7, 0.9, 0.1), D(1.5, 1.1, 0.25)),
            (L((82, 82, 81, 76), 45.4, 71.0, 1.35, 0.8, 0.1), D(1.3, 1.0, 0.2)), (L((92, 92, 90, 85), 41.6, 70.8, 1.3, 0.8, 0.0), D(1.2, 0.9, 0.2)), (L((102, 102, 100, 94), 39.8, 70.8, 1.2, 0.7, -0.2), D(1.0, 0.8, 0.2)), (L((113, 112, 109, 102), 41.4, 71.0, -0.5, -0.4, -0.5), None)]
    ts = ([0, 0.06, 0.16, 0.3, 0.46, 0.63, 0.8, 1], [0, 0.15, 0.35, 0.65, 1], [0, 0.5, 1])[level]
    k = dict(steps=2, lip=True) if level == 0 else dict(lv=DRAWN[level], steps=1, inner=HALF[1] if level == 1 else (), lip=True)
    close = lambda line: (lambda t: (lambda p, y, h: (p, y, h * 0.4))(*line(t))) if level == 2 else line  # from far off they lie against the body
    return [drape(K, m, [close(q) for q, _ in side], [d for _, d in side[:-1]], ts, **k) for side in (right, left)]


def bunch(K, m, level=0):
    """What is drawn up over the belt and falls out under the upper cloth: deep folds that cross, its edge highest a little right of the middle."""
    spots = [((-80,), 49.8, (-84,), -2.2, 0.0), (-7.0, 51.6, -7.9, 0.1, 1.0), (-5.7, 53.0, -6.3, 0.3, 0.9), (-4.4, 54.1, -4.6, 0.1, 0.5), (-3.2, 54.7, -3.0, 0.3, 0.35), (-1.8, 55.1, -1.5, 0.1, 0.5), (-0.5, 55.3, 0.1, 0.35, 0.8), (0.8, 55.1, 1.6, 0.1, 0.9), (2.0, 54.5, 3.1, 0.35, 1.0), (3.3, 53.4, 4.7, 0.1, 1.0), (4.6, 52.0, 6.3, 0.35, 1.0), (6.0, 50.3, 7.7, 0.1, 0.9), (7.2, 48.6, 8.8, 0.2, 0.8), ((78,), 47.0, (88,), -2.2, 0.0)]
    place = lambda q, y: q[0] if isinstance(q, tuple) else across(q, y)
    lines = []
    for n_, (x0, y0, x1, h, _) in enumerate(spots):
        slant = 1.6 * math.sin(n_ * 2.4)
        y0 += 0.35 * math.sin(n_ * 1.9)
        a, b = place(x0, 61.2), place(x1, y0)
        lines.append(Smooth((0, b, y0 + 0.35, 0.25 + h), (0.28, b * 0.9 + a * 0.1 + slant, y0 + (61.2 - y0) * 0.2, 2.2 + h), (0.65, (a + b) / 2, y0 + (61.2 - y0) * 0.58, 0.95 + h * 0.5), (1, a, 61.2, -0.3)))
    hollows = [Smooth((0, d * 0.6), (0.3, d * 1.0), (0.7, d * 0.6), (1, 0.1)) for *_, d in spots[:-1]]

    bows = [(-8.0, 4.6, Smooth((-8.0, 52.6), (-5.6, 54.3), (-2.4, 56.0), (1.2, 57.3), (4.6, 58.6)), 1.05), (-5.2, 6.4, Smooth((-5.2, 58.9), (-3.4, 56.9), (-0.9, 55.9), (1.9, 56.1), (4.4, 57.4), (6.4, 59.0)), 1.15), (-2.6, 8.8, Smooth((-2.6, 58.8), (0.6, 57.6), (3.6, 55.4), (6.4, 52.4), (8.8, 48.9)), 1.05), (-4.4, 0.6, Smooth((-4.4, 58.9), (-3.4, 57.7), (-1.9, 57.3), (-0.4, 57.9), (0.6, 58.9)), 0.7)]  # from where to where across, along which line, how high

    def swag(phi, y):  # folds that hang from hip to hip and cross
        right, left, *_ = BODY(y)
        x, d = (left if phi > 0 else right) * math.copysign(abs(B_(phi)) ** 0.8, phi), 0.0
        for a, b, line, high in bows:
            if a <= x <= b:
                y0 = line(x)[0]
                t = (y - y0) / math.hypot(1, (line(x + 0.05)[0] - y0) / 0.05) / 0.62
                d = max(d, high * math.sin(math.pi * (x - a) / (b - a)) ** 0.5 * math.exp(-abs(t) ** 2.4)) - 0.55 * high * math.sin(math.pi * (x - a) / (b - a)) * bell_(t + 1.7, 0.7)
        return d
    ts = ([0, 0.07, 0.17, 0.28, 0.4, 0.52, 0.64, 0.8, 1], [0, 0.15, 0.3, 0.5, 0.75], [0, 0.25, 0.7])[level]
    k = dict(steps=2, more=swag, lip=True) if level == 0 else dict(lv=DRAWN[level], steps=1, inner=HALF[level], more=swag if level == 1 else None, lip=level == 1)
    return [drape(K, m, lines, hollows, ts, **k)]


def mantle_back(K, m, level=0):
    """Behind: fine folds over the shoulders that fall in one sweep to a hem that goes up and down with them."""
    lines, hollows = [], []
    for i in range(17):
        u = i / 8 - 1  # from her left to her right
        low, wave = 45.6 - 1.6 * u * u + 0.7 * math.sin(i * 2.1), 0.25 * math.sin(i * 1.7)
        phi0, phi1 = 180 + 76 * u, 180 + (62 + 20 * abs(u)) * u
        lines.append(Smooth((0, phi0, low, 1.3 + wave + 0.5 * abs(u)), (0.4, phi0 * 0.8 + phi1 * 0.2, low + 11, 0.8 + wave), (0.8, phi0 * 0.2 + phi1 * 0.8, 67.5, 0.5 + wave * 0.6), (1, phi1, 74.4 - 3.0 * abs(u) ** 1.5, -0.1)))
        hollows.append(Smooth((0, 1.0 + 0.4 * math.sin(i * 2.9)), (0.5, 1.0 + 0.4 * math.sin(i * 2.9)), (0.85, 0.6), (1, 0.15)))
    ts = ([0, 0.2, 0.45, 0.68, 0.86, 1], [0, 0.3, 0.65, 0.85, 1], [0, 0.6, 1])[level]
    k = dict(steps=2, lip=True, inner=((0.27, 0.6), (0.5, 1.0), (0.73, 0.6))) if level == 0 else dict(lv=DRAWN[level], steps=1, inner=((0.5, 0.9),), lip=level == 1)
    return [drape(K, m, lines, hollows[:-1], ts, **k)]


def arms(K, m, raised=False):
    """The upper arms, whole at the shoulder, a little flat towards the body, going back into the cloth behind the elbow; or both raised, one body
    from the shoulder to the finger tips, the palms under the front corners of the slab."""
    both = lambda path, rings, **k: [K.skin(path, rings, m, MID, steps=3, around=36, **k), K.skin(path, rings, m, FAR, steps=1, around=20)]
    if not raised:
        return [*both([(-5.0, 70.4, -0.7), (-7.3, 70.3, -0.9), (-8.75, 67.8, -1.0), (-9.15, 63.5, -1.1), (-9.65, 59.3, -1.3), (-9.9, 56.6, -1.6), (-9.35, 54.2, -2.6), (-8.2, 51.5, -3.6)], [[1.9, 2.4], [2.1, 2.7], [2.15, 2.8], [2.35, 2.8], [2.5, 2.75], [2.2, 2.5], [2.0, 2.3], [1.7, 1.9]]),
                *both([(5.4, 72.0, -0.7), (7.9, 71.6, -0.9), (9.35, 68.8, -1.0), (9.6, 64.0, -1.1), (10.1, 59.4, -1.3), (10.45, 56.4, -1.7), (9.7, 54.0, -2.8), (8.4, 51.5, -3.7)], [[1.9, 2.4], [2.1, 2.7], [2.2, 2.8], [2.4, 2.8], [2.5, 2.75], [2.4, 2.5], [2.0, 2.3], [1.7, 1.9]])]
    rings = [[2.0, 2.5], [2.5, 2.9], [2.75, 3.0], [2.5, 2.6], [2.15, 2.3], [2.2, 2.3], [2.25, 2.35], [1.75, 1.75], [1.3, 1.45], [1.2, 1.8], [1.0, 2.0, 2.0, 0.0], [0.72, 1.95, 1.95, 0.25], [0.6, 1.7, 1.7, 0.4], [0.3, 1.2, 1.2, 0.4]]
    return [q for s, up in ((-1, 0.0), (1, 0.3)) for q in both([(s * x, y + up, z) for x, y, z in ((5.0, 69.6, -0.8), (8.2, 70.4, -0.8), (10.6, 73.2, -0.2), (12.4, 77.2, 1.0), (13.5, 80.6, 2.2), (13.6, 82.8, 3.0), (13.1, 85.6, 4.2), (12.0, 89.4, 5.6), (11.1, 92.0, 6.5), (10.4, 93.3, 7.0), (9.4, 94.2, 7.4), (8.2, 94.6, 7.7), (7.0, 94.75, 7.9), (5.9, 94.85, 8.1))], rings, folds=8)]


def feet(K, m):
    """Both feet under the hem, toes apart; the free one a little turned out."""
    out = []
    for x, z, a, way in ((-3.4, 6.2, -8, 1), (7.6, 6.2, 12, -1)):
        path = lambda q: [(x + far * B_(a) + side * A_(a), y, z + far * A_(a) - side * B_(a)) for far, side, y in q]
        out.append(K.skin(path(((-1, 0, 1.7), (1.4, 0, 1.45), (2.9, 0, 1.0), (3.7, 0, 0.8))), [[1.6, 1.5], [1.9, 1.15, 1.4], [1.95, 0.7, 0.95], [1.7, 0.4, 0.7]], m, MID, around=18, steps=2))
        for j in range(5):
            side, big, long_ = way * (1.42 - 0.71 * j), 0.5 if j == 0 else 0.4 - 0.02 * j, 4.75 - 0.05 * j - 0.09 * j * j
            out.append(K.skin(path(((3.0, side, 0.85), (long_ - 0.6, side, 0.75), (long_ - 0.1, side, 0.62), (long_ + 0.15, side, 0.5))), [[big, 0.42], [big, 0.46], [big * 0.9, 0.4], [big * 0.3, 0.12]], m, NEAR, around=8, steps=2, hide="bottom"))
    return out


def body(K, m):
    """From the hips to the neck: what falls, what is drawn up, the sheet over the breast, the back; and the bare neck and shoulders under it."""
    out = [q for part_ in (falls, bunch, breast_cloth, mantle_back) for level in range(3) for q in part_(K, m, level)]
    bare = lambda heights, every: [[form(q, y, 0.0 if y > 72 or abs(q) < 30 else -0.7) for q in range(-180, 181, every)] for y in heights]
    out += [net(K, bare((66, 69, 71.5, 73.4, 74.4, 75.5, 77, 81), 20), m, NEAR, 0.3, steps=2), net(K, [[[x * 1.02, y, z * 1.05] for x, y, z in row] for row in bare((64, 69, 71.5, 73.4, 74.6, 77, 81), 30)], m, [1, 1], 0.3), net(K, bare((60, 71, 74.4, 80), 60), m, FAR, 0.3)]
    rings = [[0.5, 0.5, 0.5, 0.3], [0.78, 0.75, 0.75, 0.38], [0.75, 0.72, 0.72, 0.38], [0.75, 0.72, 0.72, 0.38], [0.9, 0.9, 0.9, 0.4], [1.05, 1.0, 1.0, 0.42], [1.0, 0.95, 0.95, 0.42], [0.85, 0.8, 0.8, 0.4], [0.3, 0.3, 0.3, 0.3]]
    for path in (((-3.6, 81.2, -1.7), (-3.75, 79.4, -1.9), (-3.45, 77.6, -1.9), (-3.4, 75.8, -1.8), (-4.15, 74.3, -0.8), (-5.4, 73.6, 1.2), (-6.9, 72.3, 2.6), (-8.0, 70.4, 2.7), (-8.5, 68.6, 2.2)), ((3.65, 81.2, -1.7), (3.85, 79.4, -1.9), (3.6, 77.7, -1.9), (3.6, 76.1, -1.8), (4.55, 74.9, -0.8), (6.1, 74.0, 1.2), (7.9, 72.5, 2.4), (8.8, 70.4, 2.9), (8.9, 68.3, 2.9))):  # the twisted lock over each shoulder
        out.append(K.skin(path, rings, m, MID, folds=3, twist=-1500, steps=4, around=12))
    return out


def pillar(K, m):
    """Instead of legs: a post that tapers downwards, a sunk panel with a moulding on each face, and a head on which the cloth lies."""
    high, foot, wide, deep_ = 35.2, 0.6, 8.6, 8.0
    out = [K.box(2 * wide - 0.8, high, 2 * deep_ - 0.8, m, ALL, taper=foot), K.box(23.4, 2.6, 23.4, m, ALL, (0, 37.0, 0.6), round="u * 50"), K.box(20.0, 2.4, 19.4, m, MID, (0, 34.9, 0.6), round="u * 50")]
    for w, far, turn_ in ((wide, deep_, 0), (deep_, wide, 90)):
        at_ = lambda y: foot * w + (1 - foot) * w * y / high
        hole = [[-at_(3.4) + 1.7, 3.4], [at_(3.4) - 1.7, 3.4], [at_(31.0) - 1.7, 31.0], [-at_(31.0) + 1.7, 31.0]]
        place = dict(count=2, turn=[round(math.degrees(math.atan2(far * (1 - foot), high)), 3), f"i * 180 + {turn_}", 0])
        spot = [f"{K.v(foot * far - 0.3)} * sin(i * 180 + {turn_})", K.high(0), f"{K.v(foot * far - 0.3)} * cos(i * 180 + {turn_})"]
        out += [K.prism(0.75, [[-foot * w, 0.0], [foot * w, 0.0], [w, high], [-w, high]], m, MID, spot, holes=[K.rows(hole)], **place), cord(K, [[x, y, 0.3] for x, y in hole + hole[:1]], 0.55, m, NEAR, spot, flat=True, **place)]
    return out


def figure(K, m="body", wash=None):
    """She stands with her weight on her right leg, whose folds fall straight like flutes; the left knee comes forward through the cloth. `wash`:
    the stone of the skirt, where rain has left its colour. The pieces stand alone for other poses."""
    return [q for level in range(3) for q in skirt(K, m, level, wash)] + feet(K, wash or m) + body(K, m) + arms(K, m) + head(K, m)


# ---- the head: drawn by the measures of well kept ancient heads seen level, the features nobody's. Its own measure is a thousandth of the way from
# the hairline (0) down to the chin (1000): x across from the middle, z forward from a line through the temples
FACE_UNIT, HAIR_AT, FACE_Z = 0.00873, 85.35, 3.35
at_face = lambda x, t, z: (x * FACE_UNIT, HAIR_AT - t * FACE_UNIT, FACE_Z + z * FACE_UNIT)
# an egg, its narrow end down. At every height an oval: half its width, how far forward its middle stands without the features, where it is widest, where it ends behind
OVAL_ = Smooth((-60, 338, 270, -330, -760), (0, 350, 284, -340, -760), (100, 360, 285, -350, -760), (200, 365, 281, -360, -760), (262, 367, 268, -365, -760), (300, 368, 215, -370, -760), (360, 369, 176, -375, -760), (440, 369, 160, -380, -760), (520, 367, 142, -380, -740), (600, 356, 116, -375, -700), (700, 333, 88, -355, -600), (770, 311, 72, -330, -520), (800, 299, 70, -315, -480), (850, 269, 72, -275, -412), (900, 222, 86, -215, -345), (935, 178, 86, -160, -292), (960, 139, 77, -112, -240), (980, 98, 62, -70, -188), (993, 58, 44, -45, -142), (1000, 26, 12, -40, -98))
PROFILE = Smooth((140, 284), (200, 282), (235, 278), (262, 271), (300, 260), (350, 253), (420, 262), (500, 276), (560, 289), (605, 297), (632, 294), (652, 279), (668, 246), (681, 204), (698, 160), (722, 125))  # the line of the nose, nearly upright from the forehead
BROW = Smooth((0, 352), (45, 346), (58, 328), (76, 300), (100, 279), (145, 259), (195, 254), (250, 261), (300, 281), (345, 312), (400, 350))  # the edge of the brow at each place across: it runs down into the side of the nose
SOCKET = Smooth((0, 140), (50, 100), (80, 74), (105, 62), (145, 62), (190, 62), (240, 40), (285, 0), (330, -72), (360, -170), (400, -400))  # how far forward the hollow under it stands
BALL = (170, 357, 122, -42)  # the ball of the eye: across, height, its radius, where its middle lies


def oval(q, t):
    """The bare egg at the share `q` of its half width: (across, forward)."""
    w, front, wide, _ = OVAL_(t)
    e = 2.25 - 0.32 * step_((t - 480) / 270)
    return q * w, wide + (front - wide) * max(0.0, 1 - min(1.0, abs(q)) ** e) ** (1 / e)


def features(x, t, z):
    """What is carved on the egg at (x, t), where it stands `z` forward."""
    a = abs(x)
    soft_max = lambda p, q, k: k * math.log(math.exp(p / k) + math.exp(q / k)) if abs(p - q) < 40 * k else max(p, q)
    if 215 < t < 560:  # under the brow it falls back at once and comes out again slowly on the cheek
        edge = BROW(a)[0]
        over = oval(a / OVAL_(t)[0], min(t, 262))[1] if a < OVAL_(t)[0] else z
        over -= max(0.0, 270 - PROFILE(t)[0]) * (1 - step_((a - 55) / 70)) if t > 262 else 0.0  # between the brows the forehead goes down into the nose
        low = z + (min(z, SOCKET(a)[0]) - z) * (1 - step_((t - 392) / 120))
        cut_ = step_((t - edge + 10) / (48 + 26 * step_((a - 80) / 90) + 45 * step_((125 - a) / 50)))
        z = (over + 6 * bell_(t - edge + 12, 20) * step_((330 - a) / 120) * step_((a - 60) / 60)) * (1 - cut_) + low * cut_
        far = math.hypot((a - BALL[0]) * 0.98, (t - BALL[1]) * 1.25)
        if far < BALL[2]:  # the skin over the ball
            z = soft_max(z, BALL[3] + math.sqrt(BALL[2] ** 2 - far * far) - 2, 6.0) if cut_ > 0.5 else z
    z += 10 * bell_(a - 215, 95) * bell_(t - 470, 80)  # cheekbone
    # the mouth lies on a barrel; the lips are two soft rolls, their corners sunk in the cheek
    z += 100 * bell_(a, 90) * (bell_(t - 735, 120) if t < 735 else bell_(t - 735, 150))
    m = min(1.0, a / 130)
    line = 769 - 5 * bell_(a, 22) + 5 * m ** 2
    top, bottom = line - (33 + 5 * bell_(a - 30, 20) - 4 * bell_(a, 12)) * (1 - m ** 2.2), line + 58 * (1 - min(1.0, a / 116) ** 2.4)
    fade = step_((130 - a) / 60)
    if top - 10 < t <= line:  # full just above its edge, running out softly into the skin
        q = (line - t) / (line - top + 10)
        z += 13 * fade * (math.sqrt(max(0.0, 1 - (1 - q / 0.55) ** 2)) if q < 0.55 else 1 - step_((q - 0.55) / 0.45))
    elif line < t < bottom:
        q = (t - line) / (bottom - line)
        z += 13 * fade * (math.sqrt(max(0.0, 1 - (1 - q / 0.46) ** 2)) if q < 0.46 else 1 - step_((q - 0.46) / 0.54))
    z -= 15 * bell_(t - line, 4.5) * step_((132 - a) / 60) + 15 * bell_(a - 131, 24) * bell_(t - 774, 22)
    z -= 7 * bell_(a, 10) * bell_(t - 712, 20)  # the furrow above it
    z -= 15 * bell_(a, 88) * bell_(t - 839, 18)
    z += 14 * bell_(a, 82) * bell_(t - 895, 40)  # the ball of the chin
    # the nose
    if 150 < t < 725:
        c = 58 + 12 * step_((t - 330) / 260) + 30 * bell_(t - 250, 50)  # broad where the brows run into it
        lift = max(0.0, PROFILE(t + 26 * min(1.0, a / 66) ** 2)[0] - 9 * min(1.0, a / 50) ** 2 - z)
        ridge = lift / (1 + (a / c) ** 4.2) * step_((t - 150) / 60) * step_((725 - t) / 40)
        d2 = 1 - ((a - 84) / 34) ** 2 - ((t - 612) / (44 if t < 612 else 33)) ** 2
        wing = max(0.0, 172 - z) * max(0.0, d2) ** 0.55
        z += (ridge ** 3 + wing ** 3) ** (1 / 3)
        z -= 15 * bell_(a - 126, 11) * step_((t - 570) / 40) * step_((680 - t) / 40) + 20 * bell_(a - 42, 15) * bell_(t - 666, 9)
    return z


def on_face(x, y, carved=True):
    """How far forward the face stands at (x, y), in hundredths of the figure's height."""
    t = (HAIR_AT - y) / FACE_UNIT
    q = x / FACE_UNIT / OVAL_(t)[0]
    a, z = oval(max(-1.0, min(1.0, q)), t)
    return FACE_Z + FACE_UNIT * (features(a, t, z) if carved else z)


def lids(p):
    """Where the edges of the lids lie, `p` of the way from the inner corner of the eye to the outer: across, upper, lower."""
    u, t = min(1.0, max(0.0, p)), 369 - 9 * p
    return 99 + 186 * p, t - 45 * math.sin(math.pi * u ** 0.9) ** 0.85, t + 31 * math.sin(math.pi * u ** 1.1) ** 0.9


def eye(K, m, s):
    """An eye on her right (-1) or left (1): the ball, and two thin ribbons round it, the upper one over the lower at the outer corner."""
    columns, rows = [-0.06, -0.01, 0.05, 0.14, 0.26, 0.39, 0.52, 0.65, 0.78, 0.89, 0.97, 1.02, 1.08], []
    ball = lambda x, t, off: BALL[3] + math.sqrt(max(0.0, (BALL[2] + off) ** 2 - ((x - BALL[0]) * 0.98) ** 2 - ((t - BALL[1]) * 1.25) ** 2))
    for part_, off, out in ((-1, 24, -24), (-1, 17, 3), (-1, 12, 11), (-1, 2, 12), (-1, 0, 5), (-1, -1, -3), (0, 0.25, 0), (0, 0.5, 0), (0, 0.75, 0), (1, 2, -3), (1, 1.5, 9), (1, 0, 16), (1, -9, 17), (1, -15, 13), (1, -19, 6), (1, -27, -7)):
        row = []
        for p in columns:
            x, up, down = lids(p)
            ends = math.sin(math.pi * min(1.0, max(0.0, (p + 0.08) / 1.18))) ** 0.5
            t = up + off * (0.45 + 0.55 * ends) if part_ > 0 else down + off * (0.45 + 0.55 * ends) if part_ < 0 else down + (up - down) * off
            base = ball(x, t, 0) if t > up - 12 and t < down + 6 else max(ball(x, t, 0), features(x, t, oval(x / OVAL_(t)[0], t)[1]))  # outside them the lids lie on the skin
            row.append(at_face(s * x, t, base + (out if out < 0 else out * ends) - (9 if p in (columns[0], columns[-1]) else 0)))
        rows.append(row if s > 0 else row[::-1])
    return net(K, rows, m, NEAR, 0.1)


def face(K, m, level=0):
    """The face in one carved surface, from under the chin to the hairline and round to behind the ears; the eyes lie in it."""
    places = (0, 0.03, 0.06, 0.095, 0.13, 0.165, 0.2, 0.235, 0.27, 0.305, 0.34, 0.375, 0.415, 0.46, 0.51, 0.56, 0.61, 0.66, 0.71, 0.76, 0.81, 0.86, 0.91, 0.95, 0.98, 1.0)
    rows_ = (1000, 993, 980, 960, 935, 912, 893, 875, 858, 846, 836, 827, 818, 809, 799, 789, 780, 774, 770, 766, 761, 755, 748, 741, 734, 726, 716, 704, 692, 682, 674, 667, 660, 652, 643, 633, 621, 608, 592, 572, 548, 520, 490, 462, 438, 420, 406, 394, 383, 371, 358, 345, 333, 322, 312, 302, 292, 282, 272, 262, 252, 240, 218, 165, 80, -45)
    behind = (112, 145)
    if level:
        places, rows_, behind = (0, 0.08, 0.17, 0.26, 0.36, 0.5, 0.65, 0.8, 0.93, 1.0), (1000, 980, 935, 890, 845, 805, 770, 742, 700, 668, 625, 560, 470, 410, 360, 315, 275, 235, 120, -20), (125,)
    rows = []
    for t in rows_:
        w, _, wide, end = OVAL_(t)
        half = []
        for q in places:
            x, z = oval(q, t)
            if level == 0:
                p = (x - 99) / 186  # room for the eye
                _, up, down = lids(p)
                room = 34 * step_(min(t - up + 12, down - t + 8) / 10) * step_((p + 0.02) / 0.12) * step_((1.03 - p) / 0.12)
            else:
                room = 0.0
            half.append((x, features(x, t, z) - room))
        half += [(w * B_(v), wide + (wide - end) * A_(v)) for v in behind]
        rows.append([at_face(-x, t, z) for x, z in half[:0:-1]] + [at_face(x, t, z) for x, z in half])
    rows.insert(0, [at_face(0, 1002, -45)] * len(rows[0]))
    if level == 0:
        return [*halves(K, rows, m, thick=0.1), eye(K, m, -1), eye(K, m, 1)]
    # from further off: the lids and the line of the mouth, drawn in a darker stone
    mark = lambda points, w: K.skin([at_face(x, t, features(x, t, oval(x / OVAL_(t)[0], t)[1]) + 12) for x, t in points], [[0.04, 0.04], *[[w, w]] * (len(points) - 2), [0.04, 0.04]], "marble_shade", [1, 1], steps=1, around=6, hide="bottom top")
    drawn = [mark([(s * x, t) for x, t in points], w) for s in (-1, 1) for points, w in ((((96, 368), (145, 326), (200, 324), (285, 360)), 0.12), (((110, 378), (160, 398), (215, 397), (275, 372)), 0.07))]
    return [net(K, rows, m, [1, 1], 0.1), *drawn, mark([(-125, 773), (-45, 767), (45, 767), (125, 773)], 0.13)]


# the hair, told along its length from the parting (0) to the ear (1): its line on the face, in the measure of the face; what it swells towards; where it
# goes in behind, both in hundredths of the figure's height
HAIRLINE = Smooth((0, 0, -4), (0.2, 122, 38), (0.4, 242, 122), (0.6, 332, 236), (0.78, 364, 355), (0.9, 369, 465), (1, 364, 505))
SWELL = Smooth((0, 0.0, 87.7, 7.3), (0.25, 2.9, 87.5, 6.9), (0.5, 5.2, 86.1, 5.0), (0.75, 6.1, 83.4, 2.4), (0.9, 5.1, 81.3, 0.5), (1, 3.6, 81.1, -0.9))
BEHIND = Smooth((0, 0.0, 87.5, 5.4), (0.25, 2.8, 87.1, 4.5), (0.5, 4.2, 85.7, 0.6), (0.75, 3.7, 83.2, -1.7), (0.9, 3.1, 81.8, -1.9), (1, 2.8, 81.3, -1.8))


def hair(K, m, level=0):
    """Parted in the middle and drawn back over the ears in fine even waves, each a long S; shallow, so that the mass stays one."""
    out, locks, many = [], (8, 5)[level], (31, 16)[level]
    end = 2 * locks + 5  # so many rows would reach right in behind; those under the cushion are left out
    for s in (-1, 1):
        def bare(u, v):
            (x, t), c, b = HAIRLINE(u), SWELL(u), BEHIND(u)
            x, t, z = oval(x / OVAL_(t)[0], t)[0], t, features(x, t, oval(x / OVAL_(t)[0], t)[1])
            return [i * (1 - v) ** 2 + 2 * j * v * (1 - v) + k * v * v for i, j, k in zip(at_face(x, t, z - 16), c, b)]
        rows = []
        for r in [*range(2 * locks + 1), end]:  # every second row is a crest and follows its strand
            row = []
            for u in evenly(many):
                sway = 0.62 * math.sin(2 * math.pi * (5 * u + 0.012 * r)) * step_(u / 0.12) * step_(r / 1.5) * step_((2 * locks - r) / 4)
                v = min(1.0, max(0.0, ((r + sway) / end) ** 1.3))
                p, d1, d2 = bare(u, v), [q - w for q, w in zip(bare(min(1, u + 0.01), v), bare(max(0, u - 0.01), v))], [q - w for q, w in zip(bare(u, min(1, v + 0.01)), bare(u, max(0, v - 0.01)))]
                n = [d1[1] * d2[2] - d1[2] * d2[1], d1[2] * d2[0] - d1[0] * d2[2], d1[0] * d2[1] - d1[1] * d2[0]]
                h = (0.19 if r % 2 else 0.0) * step_((1 - u) / 0.1) * step_((2 * locks - r) / 5) - 0.22 * bell_(u, 0.025)
                q = [i + h * j / (math.hypot(*n) or 1.0) for i, j in zip(p, n)]
                row.append([s * max(0.0, q[0]), q[1], q[2]])
            rows.append(row if s > 0 else row[::-1])
        out.append(net(K, rows, m, DRAWN[level], 0.2, steps=1 if level else 2))
        if level == 0:  # the lobe of the ear under it
            out.append(K.skin([(s * 3.05, 81.6, -1.1), (s * 3.12, 80.9, -1.05), (s * 3.1, 80.3, -0.9), (s * 3.02, 79.85, -0.75), (s * 2.95, 79.5, -0.65)], [[0.2, 0.5], [0.27, 0.6], [0.27, 0.48], [0.22, 0.36], [0.05, 0.1]], m, NEAR, steps=2, around=10))
    return out


TAIL = Smooth((71.3, 1.2, -6.2, 1.6), (72.6, 1.8, -5.6, 2.2), (75.0, 2.75, -3.6, 2.9), (78.0, 3.5, -2.4, 3.3), (81.0, 3.8, -2.5, 3.1), (83.4, 3.6, -2.6, 2.7), (84.6, 3.2, -2.6, 2.3))  # height, half width, where it lies on the neck, how thick
CURLS = Smooth((59.3, 2.95, -7.0, 1.75), (60.2, 3.1, -7.0, 1.95), (62.0, 3.25, -7.0, 2.2), (66.0, 3.0, -7.3, 2.1), (69.5, 2.2, -7.2, 1.7), (71.2, 1.3, -6.9, 1.1))


def tail(K, m, level=0, combed_="hair"):
    """Behind: a roll under the cushion, below it a broad tail, a tie, and a flat sheaf. Their bodies are smooth; the picture of `combed_` lays the
    fine strands on them, its left half on the tail, its right half on the sheaf."""
    band, laid = [], []
    for k, y in enumerate((83.8, 84.6, 85.4, 86.2, 87.0)):  # two rolls that sink into the hair at both ends
        for c in range(9):
            q, sunk = 76 + 26 * c, 0.75 * bell_(min(c, 8 - c), 0.8)
            band.append([(4.3 + 0.6 * (k % 2) - sunk) * B_(q), y, 0.3 + (4.65 + 0.6 * (k % 2) - sunk) * A_(q)])
            laid.append([0.03 + 0.05 * k, round(0.12 * c, 2)])
    out = [net(K, [band[9 * k:9 * k + 9] for k in range(5)], combed_, DRAWN[level], 0.2, steps=1 if level else 2, points=laid)]
    if level == 0:
        out.append(K.skin([(1.45 * B_(q), 71.3, -7.0 + 1.25 * A_(q)) for q in range(0, 361, 30)], [[0.33, 0.33]] * 13, m, MID, steps=1, around=6, hide="bottom top"))
    for left, table_, heights in ((0.0, TAIL, evenly((9, 6)[level], 71.3, 84.6)), (0.5, CURLS, [59.28, *evenly((7, 5)[level], 59.3, 71.2)])):
        rows, laid = [], []
        for y in heights:
            row, (w, z0, thick) = [], table_(y)
            for u in ((-1, -0.93, -0.75, -0.5, -0.25, 0, 0.25, 0.5, 0.75, 0.93, 1), (-1, -0.8, -0.4, 0, 0.4, 0.8, 1))[level]:
                groove = 0.16 * bell_(u, 0.12) if left == 0 else 0.0  # the tail is parted down its middle
                row.append([-u * w * (1 + (0.05 * math.sin(y * 2.1 + (1 if u > 0 else 0)) if left == 0 else 0)), y, z0 + 1.2 if y < 59.29 else z0 - thick * (1 - abs(u) ** 2.6) ** 0.55 + groove])
                laid.append([round(left + 0.25 + 0.245 * u, 4), round(0.005 + 0.99 * (y - heights[0]) / (heights[-1] - heights[0]), 4)])
            for k, side in ((0, 1), (-1, -1)):  # its sides go in to the neck
                laid.insert(len(laid) if side < 0 else len(laid) - len(row), laid[-1 if side < 0 else -len(row)])
            row = [[0.6 * w, y, z0 + 2.2], *row, [-0.6 * w, y, z0 + 2.2]]
            rows.append(row)
        out.append(net(K, rows, combed_, DRAWN[level], 0.2, steps=1 if level else 2, points=laid))
    return out


def head(K, m, combed="hair"):
    """The head without likeness, for the three distances: carved, carved coarsely, and a plain form with its mass of hair. `combed`: the stone of the
    hair behind, with its strands."""
    out = [K.skin([(0.0, 76.2, -1.0), (0.0, 78.4, -1.2), (0.0, 80.5, -1.3), (0.0, 83.0, -0.9), (0.0, 85.5, -0.2), (0.0, 88.0, 0.4)], [[2.7, 1.8, 2.4], [2.8, 1.3, 2.4], [3.1, 1.1, 2.9], [4.0, 1.5, 3.5], [4.4, 2.4, 4.0], [3.6, 3.6, 3.8]], m, MID, steps=2, around=20)]
    out += [q for level in (0, 1) for part_ in (face, hair, tail) for q in (part_(K.fine, m, level) if part_ is face else part_(K, m, level, combed) if part_ is tail else part_(K, m, level))]
    out.append(K.skin([(0, y, 0.4) for y in (76.6, 77.5, 79.0, 81.0, 83.6, 86.0)], [[1.7, 4.5, 1.0], [2.9, 5.1, 2.0], [3.5, 5.4, 3.0], [3.75, 5.7, 3.5], [3.7, 5.6, 3.5], [2.7, 4.9, 3.0]], m, FAR, steps=1, around=32, hide="top"))  # an egg with a chin
    out.append(K.skin([(0, y, 0.2) for y in (79.8, 82.6, 85.0, 87.2)], [[4.5, 1.8, 5.0], [5.3, 2.9, 5.4], [5.1, 6.0, 5.1], [3.7, 6.8, 4.4]], m, FAR, steps=1, around=32, hide="top"))  # the hair, a cap round it
    out.append(K.skin([(0, 59.3, -7.4), (0, 64, -7.4), (0, 71, -6.8), (0, 77, -4.0), (0, 84, -3.0)], [[2.2, 0.8, 1.2], [3.1, 1.0, 1.9], [1.3, 1.0, 1.0], [3.3, 1.2, 1.9], [3.3, 1.0, 2.2]], m, FAR, steps=1, around=16, hide="top"))
    return out


def basket(K, m="body"):
    """What she carries: a cushion that rests on her hair, a string of beads, eggs in their shells with slim darts between on a swelling bowl, and a square slab with a hollow edge."""
    bowl = Bell([[7.95, 90.4], [8.35, 91.8], [8.85, 93.2], [9.25, 94.5], [9.35, 95.4]], 0, 4)
    out = [K.skin([(0, y, 0) for y in (84.7, 85.0, 85.8, 86.8, 87.9, 89.0, 89.9, 91.8, 93.2, 94.5, 95.4)], [[q, q] for q in (3.0, 5.0, 5.95, 6.6, 7.15, 7.6, 7.85, 8.3, 8.8, 9.2, 9.3)], m, MID, around=36, steps=1, hide="top bottom"), K.cyl(6.2, 10.5, m, FAR, (0, 85, 0), top=9.2)]
    long, low = 4.65, 90.75
    wide = lambda v: 1.36 * math.sin(math.pi * v ** 1.45) ** 0.62 if 0 < v < 1 else 0.03
    rows = [[[wide(v) * B_(q), low + long * v, bowl.r(low + long * v) - 0.13 + 0.8 * wide(v) * A_(q)] for q in (-90, -58, -28, 0, 28, 58, 90)] for v in (0, 0.07, 0.2, 0.38, 0.56, 0.74, 0.88, 0.96, 1)]
    out.append(net(K, rows, m, thick=0.3, count=12, turn=[0, "i * 30", 0]))
    out.append(net(K, [[q for q in row[::2]] for row in (rows[0], rows[2], rows[5], rows[8])], m, [1, 1], 0.3, count=12, turn=[0, "i * 30", 0]))
    edge = [(1.8, 95.3), (1.87, 93.75), (1.74, 92.5), (1.48, 91.45), (1.1, 90.7), (0.58, 90.2)]
    out.append(cord(K, [bowl.at(math.degrees(math.asin(x / bowl.r(y))), y, 0.08) for x, y in [(-x, y) for x, y in edge] + [(0, 90.05)] + edge[::-1]], 0.33, m, NEAR, flat=True, count=12, turn=[0, "i * 30", 0]))
    out.append(K.skin([bowl.at(0, y, 0.0) for y in (90.3, 92.4, 95.3)], [[0.1, 0.13], [0.3, 0.43], [0.36, 0.52]], m, NEAR, around=4, steps=1, hide="top bottom", count=12, turn=[0, "i * 30 + 15", 0]))
    out.append(K.lathe([[7.5, 89.35], [8.2, 89.6], [8.2, 90.2], [7.6, 90.5]], m, NEAR))
    # the slab: fillet, hollow, fillet
    out += [K.ring([[-1.7, 95.3], [0.3, 95.45], [0.3, 96.3], [0.45, 97.3], [0.85, 98.1], [1.4, 98.5], [-1.7, 98.6]], C_SQUARE(9.0), m, MID), K.box(17.4, 3.4, 17.4, m, ALL, (0, 95.35, 0)), K.box(20.4, 1.5, 20.4, m, ALL, (0, 98.5, 0), round="0.003")]
    return out


C_SQUARE = lambda a: [[-a, -a], [a, -a], [a, a], [-a, a]]
fg = Kit("u", "yp", whole=100)  # u is a hundredth of a hundredth of her height, so that the many points of the cloth are written as whole numbers
fg.fine = Kit("v", "yp", whole=1000)
figured = recipe("column_figure", "Figure as a column", M + "draped figures of 1.80 to 3.50 m under a slab of 0.50 to 0.90 m, on a block of 15 to 60 cm; terms that grow out of a tapering post from the Renaissance on", ["bw", "h", "bw"],
    [H(2.6, 1.2, 6.5), length("w", "Largura da base", "Width of the base", 0.72, 0.36, 2.4, "r"), choice("pose", "Figura", "Figure", "robe", ("robe", "Cariátide, em repouso", "Caryatid, at rest"), ("atlas", "Braços erguidos à carga", "Arms raised to the load"), ("term", "Sobre pilastra", "On a tapering post")), length("plinth", "Altura do pedestal", "Height of the pedestal", 0.2, 0.08, 1.2, step=0.02), STONE("marble_aged"), STONE("marble_combed", "Pedra do cabelo", "Stone of the hair", "hair"), STONE("marble_washed", "Pedra da saia", "Stone of the skirt", "wash", "pose != 2")],
    [box("bw", "yp + 0.001", "bw", [0, 0, 0], "body", ALL, round=0.012), body(fg, "body"), head(fg, "body"), basket(fg), on("pose != 1", arms(fg, "body")), on("pose == 1", arms(fg, "body", True)),
     on("pose < 2", [*[skirt(fg, "body", level, "wash") for level in range(3)], feet(fg, "wash")]), on("pose == 2", [pillar(fg, "body"), *[skirt(fg, "body", level, "body", 0.665) for level in range(3)]])],
    dict(yp="min(plinth, h * 0.35)", u="(h - yp) / 10000", v="u / 10", bw="max(clamp(w, u * 2760, u * 3400), pose == 1 ? u * 3200 : 0)"), loose=True, over="u * 100", facts=[fact("figure", "Altura da figura", "Height of the figure", "u * 8800", "m")], anchors=[under("bw")])

# ------------------------------------------------------------------ a tree trunk with the bark off, as it grew
lr = lambda k: f"(1 - 0.16 * {k} / 7 + 0.09 * (rand({k * 13 + 5}) - 0.5))"
log_post = recipe("column_log", "Round timber post", M + "peeled trunks of 15 to 50 cm across and 2.2 to 6 m high, thicker at the foot, cut flat, forked or under a carved bolster of 0.80 to 1.60 m, on a stone that keeps the damp away", ["top == 2 ? max(dm * 2, bl) : dm * (top == 1 ? 3.1 : 2)", "h", "dm * 2"],
    [W(0.28, 0.1, 0.8), H(2.8, 1, 9), choice("top", "Topo", "Top", "flat_", ("flat_", "Cortado", "Cut flat"), ("fork", "Forquilha", "Forked"), ("bolster", "Com sapata", "With a bolster")), choice("foot", "Pé", "Foot", "stone", ("stone", "Sobre pedra", "On a stone"), ("ground", "Fincado no chão", "Set in the ground")), count("knots", "Nós e tocos", "Knots and stubs", 4, 0, 12), switch("brace", "Mãos-francesas", "Braces", False, "top == 2"), WOOD("drift_grey", "Tronco", "Trunk"), stuff("base", "Pedra", "Stone", "rock_grey", "stone rock", "foot == 0")],
    [lathe([[f"dm / 2 * {lr(k)}", f"y0 + (yt - y0) * {k} / 7"] for k in range(8)], [0, 0, 0], "wood", ALL, grain="y"), lathe([[f"dm / 2 * {lr(7)}", 0], [f"dm / 2 * {lr(7)} - 0.012", "0.01"], [0, 0.011]], [0, "yt", 0], "drift_root", MID, when="top == 0"), 
     cyl("dm * 0.085", "dm * 0.24", ["dm * 0.42 * sin(q)", "y0 + (yt - y0) * (i + 0.4 + 0.5 * rand(i * 5 + 2)) / n", "dm * 0.42 * cos(q)"], "wood", MID, "dm * 0.06", let=dict(q="i * 137 + 60 * rand(i)"), count="knots", turn=["62", "q", 0], round=0.01), cyl("dm * 0.045", 0.004, ["dm * 0.52 * sin(q)", "y0 + (yt - y0) * (i + 0.4 + 0.5 * rand(i * 5 + 2)) / n + dm * 0.165", "dm * 0.52 * cos(q)"], "drift_root", NEAR, let=dict(q="i * 137 + 60 * rand(i)"), count="knots", turn=["62", "q", 0]),
     box("0.002 + dm * 0.01", "ln", 0.02, ["rr * sin(q)", "ym - ln / 2", "rr * cos(q)"], "bark_dark", NEAR, let=dict(q="i * 83 + 40 * rand(i + 9)", ln="(yt - y0) * (0.12 + 0.12 * rand(i * 3 + 1))", ym="y0 + (yt - y0) * (0.2 + 0.6 * rand(i * 11 + 4))", rr="dm / 2 * (0.985 - 0.16 * (ym - y0) / (yt - y0)) - 0.01"), count=6, turn=["-atan2(dm * 0.08, yt)", "q", 0], hide="top bottom back"),
     on("foot == 0", [prism("st * 0.6", [[f"dm * {a * (0.93 + 0.0):.3f} * (0.93 + 0.12 * rand({j * 7 + 3}))", f"dm * {b * 0.93:.3f} * (0.93 + 0.12 * rand({j * 5 + 4}))"] for j, (a, b) in enumerate(poly(1.0, 9, 10))], [0, "st * 0.3", 0], "base", ALL, turn=[-90, 0, 0], round="st * 0.16"), prism("st * 0.5", [[f"dm * {a * 0.72:.3f} * (0.93 + 0.12 * rand({j * 7 + 31}))", f"dm * {b * 0.72:.3f} * (0.93 + 0.12 * rand({j * 5 + 41}))"] for j, (a, b) in enumerate(poly(1.0, 8, 30))], [0, "st * 0.79", 0], "base", ALL, turn=[-90, 0, 0], round="st * 0.13")]),
     on("foot == 1", [lathe([["dm * 0.95", 0], ["dm * 0.75", "0.03"], ["dm * 0.4", "0.05"]], [0, 0, 0], "soil", MID)]),
     on("top == 1", [rod([f"{sg} * dm * 0.08", "yt - dm * 0.35", 0], [f"{sg} * dm * 1.1", "h - dm * 0.06", "dm * 0.12 * (rand(i) - 0.5)"], "dm * 0.36", "wood", ALL, "dm * 0.24", count=2, grain="y"), lathe([["dm * 0.42", 0], ["dm * 0.45", "dm * 0.2"], ["dm * 0.3", "dm * 0.45"], [0, "dm * 0.5"]], [0, "yt - dm * 0.1", 0], "wood", MID)]),
     on("top == 2", [prism("dm * 0.86", [["-bl * 0.24", 0], ["bl * 0.24", 0], ["bl * 0.3", "bh * 0.3", 0, 0], ["bl * 0.39", "bh * 0.34"], ["bl * 0.43", "bh * 0.62"], ["bl / 2", "bh * 0.68"], ["bl / 2", "bh"], ["-bl / 2", "bh"], ["-bl / 2", "bh * 0.68"], ["-bl * 0.43", "bh * 0.62"], ["-bl * 0.39", "bh * 0.34"], ["-bl * 0.3", "bh * 0.3"]], [0, "yt", 0], "wood", ALL, round=0.008, grain="x"),
         tube("dm * 0.17", [[f"{sg} * dm * 0.3", "yt - bl * 0.42", 0], [f"{sg} * bl * 0.36", "yt + bh * 0.42", 0]], [0, 0, 0], "wood", ALL, count="brace ? 2 : 0"), cyl(0.012, "dm * 0.92", [f"{sg} * bl * 0.14", "yt + bh * 0.5 - dm * 0.46", 0], "bark_dark", NEAR, count=2, turn=[90, 0, 0])])],
    dict(dm="clamp(w, h / 24, h / 6)", st="clamp(dm * 0.75, 0.1, 0.24)", y0="foot == 0 ? st : 0", bh="dm * 0.72", bl="dm * 4.2", yt="top == 0 ? h - 0.011 : top == 1 ? h - dm * 1.5 : h - bh"), loose=True, over="dm * 0.25", facts=[fact("taper", "Diâmetro no topo", "Diameter at the top", "dm * 0.84", "m")], anchors=[under("dm * 1.8")])


# ------------------------------------------------------------------ stones stood up before there were wheels
def boulder(x, y, z, w, h, t, seed, m="stone", count_=1, turn=None, lv=ALL, lean=0.04, **k):
    """A great stone seen from the front: an uneven outline with soft edges, a second, smaller one through it that gives its faces their belly."""
    r = lambda a, by: f"({by}) * (rand({seed} + i * 41 + {a}) - 0.5)"
    shape = [(-0.46, 0.0), (0.46, 0.0), (0.5, 0.3), (0.47, 0.68), (0.41, 0.93), (0.3, 1.0), (-0.28, 0.995), (-0.42, 0.9), (-0.49, 0.62), (-0.5, 0.26)]
    line = lambda k0, s: [[f"({w}) * ({a * s:.3f} + {r(k0 + j * 2, 0.05)})", f"({h}) * {0.5 + (b - 0.5) * (s if b not in (0.0,) else 1):.3f}" + (f" + ({h}) * {r(k0 + j * 2 + 1, 0.05)}" if 0.1 < b < 0.95 else "")] for j, (a, b) in enumerate(shape)]
    return [prism(f"({t}) * 0.78", line(0, 1), [x, y, z], m, lv, count=count_, turn=turn, round=f"min(0.12, ({t}) * 0.2)", grain="y", **k), prism(t, line(50, 0.8), [x, y, z], m, MID, count=count_, turn=turn, round=f"min(0.14, ({t}) * 0.24)", grain="y", **k)]


slab_ = lambda x, y, w, h, t, seed, **k: boulder(x, y, 0, w, h, t, seed, **k)
rock_ring = lambda rx, rz, seed, n_=11, s=1.0: [[f"({rx}) * {math.cos(2 * math.pi * j / n_) * s:.3f} * (0.9 + 0.2 * rand({seed + j}))", f"({rz}) * {math.sin(2 * math.pi * j / n_) * s:.3f} * (0.9 + 0.2 * rand({seed + j}))"] for j in range(n_)]
megalith = recipe("column_megalith", "Megalithic post and lintel", M + "uprights of 1.5 to 2.2 m by 0.8 to 1.2 m and 2 to 7 m high above the ground, lintels of 0.7 to 1.0 m thick, gaps of 0.5 to 1.5 m; dolmens under a single slab of 2 to 5 m", ["form == 3 ? sw : ww", "h", "form == 2 ? ww * 0.8 : d"],
    [length("w", "Comprimento", "Length", 3.6, 1.4, 16, "x", when="form != 3"), H(3.6, 1.2, 8), length("d", "Espessura das pedras", "Thickness of the stones", 0.9, 0.4, 1.8, "z"), choice("form", "Arranjo", "Arrangement", "trilithon", ("trilithon", "Pilares e verga", "Posts and lintel"), ("row", "Fileira de vergas", "Row of lintels"), ("dolmen", "Dólmen", "Dolmen"), ("menhir", "Menir", "Standing stone")), length("gap", "Vão entre pedras", "Gap between stones", 0.9, 0.4, 2.4, when="form < 2"), stuff("stone", "Pedra", "Stone", "rock_grey", "rock stone"), stuff("small", "Pedras miúdas", "Small stones", "rock_dark", "rock stone earth")],
    [on("form < 2", [slab_("-ww / 2 + sw * 0.52 + (ww - sw * 1.04) * i / (np - 1)", 0, "sw", "h - lh + 0.02", "d", 7, count_="np"), boulder("-ww / 2 + ll * (i + 0.5)", "h - lh", 0, "ll * 0.985", "lh", "d * 0.98", 23, count_="nl")]),
     on("form == 2", [[prism(f"min(d, ww * 0.36) * {t}", [[f"pw * ({a} + 0.06 * (rand({j * 3 + 7 * q}) - 0.5))", f"(h - lh * 0.72) * {b}"] for j, (a, b) in enumerate(((-0.5, 0), (0.5, 0), (0.48, 0.5), (0.36, 0.96), (0.1, 1.0), (-0.32, 0.97), (-0.47, 0.55)))], [f"ww * {x}", 0, f"ww * {z}"], "stone", ALL, turn=[0, yaw, 0], round="min(d, ww * 0.36) * 0.14", grain="y") for q, (x, z, yaw, t) in enumerate(((0.0, -0.25, 4, 0.6), (-0.27, 0.06, 74, 0.55), (0.27, 0.08, -70, 0.6)))],
         upright(rock_ring("ww * 0.46", "ww * 0.36", 5), "lh * 0.6", [0, "h - lh * 0.75", 0], "stone", ALL, round="lh * 0.2"), upright(rock_ring("ww * 0.46", "ww * 0.36", 5, s=0.8), "lh", [0, "h - lh", 0], "stone", MID, round="lh * 0.25")]),
     on("form == 3", [prism("d * 0.8", [[f"sw * ({a} + 0.05 * (rand({j * 3 + 7}) - 0.5))", f"h * {b}"] for j, (a, b) in enumerate(((-0.46, 0), (0.46, 0), (0.49, 0.25), (0.42, 0.6), (0.3, 0.86), (0.1, 0.995), (-0.06, 1.0), (-0.26, 0.88), (-0.41, 0.62), (-0.49, 0.28)))], [0, 0, 0], "stone", ALL, round="d * 0.16", grain="y"), prism("d", [[f"sw * {a * 0.78}", f"h * {b * 0.9}"] for a, b in ((-0.46, 0), (0.46, 0), (0.49, 0.25), (0.4, 0.6), (0.24, 0.88), (0.0, 0.98), (-0.26, 0.86), (-0.41, 0.62), (-0.49, 0.28))], [0, 0, 0], "stone", MID, round="d * 0.22", grain="y")]),
     upright(rock_ring("0.16 + 0.14 * rand(i)", "0.13 + 0.1 * rand(i + 4)", 3, 7), "0.08 + 0.1 * rand(i + 2)", ["(rand(i * 7 + 1) - 0.5) * (form == 3 ? sw : ww) * 0.9", "0", f"{sx} * (form == 2 ? ww * 0.3 : d * 0.5 - 0.05)"], "small", MID, count="form == 3 ? 3 : 5", round=0.03)],
    dict(ww="form == 0 ? min(w, 6.5) : w", lh="clamp(h * 0.24, 0.35, 1.1)", sw="form == 3 ? clamp(h * 0.36, 0.5, 2.4) : clamp((ww - (form == 1 ? round(ww / 2.6) : 1) * gap) / (form == 1 ? round(ww / 2.6) + 1 : 2), 0.4, 3)", np="form == 1 ? max(2, floor((ww + gap) / (sw + gap) + 0.001)) : 2", nl="np - 1", ll="ww / nl", pw="clamp(ww * 0.36, 0.5, 1.8)"), loose=True, over=0.25, facts=[fact("gap_", "Vão livre", "Clear gap", "form < 2 ? (ww - np * sw) / max(np - 1, 1) : 0", "m")], anchors=[anchor("pass", "walk", [0, 0, "d / 2 + 0.6"], 180)])

# ------------------------------------------------------------------ dougong: arms let into one another, each tier further out, small blocks at their ends, and what they carry
# measured in q, the width of an arm: a tier is 2 q high, a jump 3 q long
Q = Kit("q", "y0")


def inset(points, e):
    """The outline drawn in (or, below nought, let out) by e all round; corners only."""
    out, n_ = [], len(points)
    for k in range(n_):
        a, b, c = points[k - 1], points[k], points[(k + 1) % n_]
        u, v = (b[0] - a[0], b[1] - a[1]), (c[0] - b[0], c[1] - b[1])
        lu, lv_ = math.hypot(*u) or 1.0, math.hypot(*v) or 1.0
        nu, nv = (-u[1] / lu, u[0] / lu), (-v[1] / lv_, v[0] / lv_)  # to the inside of an anticlockwise outline
        d = max(0.35, 1 + nu[0] * nv[0] + nu[1] * nv[1])
        out.append([b[0] + e * (nu[0] + nv[0]) / d, b[1] + e * (nu[1] + nv[1]) / d])
    return out


def lined(shape, wide, m, at, turn, line="line", e=0.1, both=True, count_=None, lv=MID, far=True):
    """A piece of painted timber: its colour, with every edge drawn by a lighter line. `shape` (along, up) is seen from its broad side."""
    k = dict(turn=turn, grain="x", **({"count": count_} if count_ else {}))
    P = lambda w_, pts, mat, l: Q.prism(w_, pts, mat, l, at, **k)
    return [P(wide, shape, line, NEAR), P(wide + 0.03, inset(shape, e), m, NEAR), P(wide - 2 * e, inset(shape, -0.016), m, NEAR), P(wide, shape, m, [1, 1])] + ([Q.box(max(q[0] for q in shape) - min(q[0] for q in shape), max(q[1] for q in shape), wide, m, FAR, [at[0] if turn is None else 0, Q.high(at[1]), Q.v(at[2]) if turn is None else Q.v((max(q[0] for q in shape) + min(q[0] for q in shape)) / 2)], turn=[0, 0, 0] if turn is None else [0, 90, 0])] if far else [])


def curve_in(a, b, bulge, seg=5):
    return arc(a, b, bulge, seg)[1:-1]


def arm_(L, high=1.4):
    """An arm across: its ends rounded underneath, its back hollowed between the blocks."""
    h_ = L / 2
    right = [[h_ - 1.75, 0.0], *curve_in((h_ - 1.75, 0.0), (h_, 0.86), 0.3), [h_, 0.86], [h_, high], [h_ - 1.35, high], [h_ - 1.75, high - 0.34], [0.72, high - 0.34], [0.5, high]]
    return right + [[-x, y] for x, y in reversed(right)]


def out_arm(front, back, tip="round"):
    """A piece that goes out, `front` and `back` from the wall line: rounded under its end, or drawn down into a beak."""
    tail = [[-back, 2.0], [-back, 0.86], *[[-x, y] for x, y in reversed(curve_in((back - 1.75, 0.0), (back, 0.86), 0.3))], [-back + 1.75, 0.0]]
    if tip == "beak":
        nose = [[front - 1.1, 0.0], [front - 0.3, -0.3], [front + 3.05, -1.62], [front + 3.35, -1.18], [front + 1.9, -0.12], [front + 0.95, 0.72], [front + 0.75, 1.4], [front - 0.75, 1.4], [front - 0.95, 2.0]]
    elif tip == "head":
        nose = [[front - 0.2, 0.0], [front + 1.5, 0.0], [front + 1.62, 0.42], [front + 2.0, 0.5], [front + 2.45, 0.95], [front + 2.4, 1.2], [front + 1.0, 2.0]]
    else:
        nose = [[front - 1.75, 0.0], *curve_in((front - 1.75, 0.0), (front, 0.86), 0.3), [front, 0.86], [front, 1.4], [front - 0.75, 1.4], [front - 0.95, 2.0]]
    return tail + nose


BLOCK = [[-0.48, 0.0], [0.48, 0.0], [0.56, 0.12], [0.75, 0.4], [0.75, 1.0], [-0.75, 1.0], [-0.75, 0.4], [-0.56, 0.12]]
SEAT = [[-1.1, 0.0], [1.1, 0.0], [1.2, 0.24], [1.6, 0.8], [1.6, 2.0], [-1.6, 2.0], [-1.6, 0.8], [-1.2, 0.24]]
tone = lambda k: "wood" if k % 2 else "blocks"  # neighbours change colour


def painted(S):
    """The whole cluster for `S` jumps, as in the north of China: arms across at every jump, first a short one and then a long one, a beam on that."""
    base, J, out, beams = 1.2, 3.0, [], []
    y = lambda t: base + 2.0 * t
    z_turn = [0, -90, 0]  # (along, up) goes to the front
    out += lined(SEAT, 3.2, "blocks", (0, 0, 0), None, e=0.14)
    for t in range(S):  # what goes out, tier by tier; the front turns to a beak from the second on
        out += lined(out_arm((t + 1) * J, (t + 1) * J, "beak" if t else "round"), 1.0, tone(t), (0, y(t), 0), z_turn)
        for q in (-1, 1):
            out += lined(BLOCK, 1.7, tone(t + 1), (0, y(t) + 1.4, q * (t + 1) * J), None, e=0.09, far=False)
    out += lined(out_arm(S * J, S * J + 0.6, "head"), 1.0, tone(S), (0, y(S), 0), z_turn)
    for jump in range(-S, S + 1):
        k = abs(jump)
        arms = [(k, 6.2), (k + 1, 9.2)] if k < S else [(k, 7.2)]
        for t, L in arms:
            out += lined(arm_(L), 0.96, tone(t + k), (0, y(t), jump * J), None)
            out += [q for s_ in (-1, 1) for q in lined(BLOCK, 1.5, tone(t + k + 1), (s_ * (L / 2 - 0.72), y(t) + 1.4, jump * J), None, e=0.09, far=False)]
        top_ = arms[-1][0] + 1
        # the beams that run from cluster to cluster, one on the other up to the roof
        for t in range(top_, S + 2 if k else S + 3):
            beams += [box("w", "q * 1.96", "q * 0.96", [0, f"y0 + q * {y(t):.3f}", f"q * {jump * J}"], tone(t + k), ALL, grain="x")] + [box("w + 0.002", "q * 0.12", "q * 1.0", [0, f"y0 + q * {y(t) + dy:.3f}", f"q * {jump * J}"], "line", NEAR, grain="x") for dy in (0.0, 1.84)]
    out.append(box("q", "q * 2", f"q * {2 * S * J + 1.6}", [0, f"y0 + q * {y(S + 1):.3f}", 0], tone(S + 1), ALL, grain="z"))
    # red boards close the wall line between the arms
    beams.append(box("w - 0.01", f"q * {y(2) - 0.02:.3f}", "q * 0.3", [0, "y0", 0], "red", ALL))
    # the round purlins, painted in lengths
    for z, r_ in ((S * J, 1.7), (-S * J, 1.7), (0, 1.9)):
        yy = f"y0 + q * {(y(S + 2) if z else y(S + 3)) + r_ - 0.12:.3f}"
        beams += [cyl(f"q * {r_}", "w", [0, f"{yy} - w / 2", f"q * {z}"], "blocks", ALL, turn=[0, 0, 90], grain="y")]
        for a, b, m, up_ in ((0.0, 0.2, "wood", 0.02), (0.2, 0.225, "line", 0.035), (0.34, 0.36, "line", 0.03), (0.36, 0.4, "wood", 0.02), (0.4, 0.42, "line", 0.03)):
            for s_ in ((1,) if a == 0 else (1, -1)):
                long_ = f"w * {2 * b if a == 0 else b - a:.3f}"
                beams.append(cyl(f"q * {r_ + up_}", long_, [f"{s_} * w * {0 if a == 0 else (a + b) / 2:.4f}", f"{yy} - ({long_}) / 2", f"q * {z}"], m, NEAR, turn=[0, 0, 90]))
        beams += [cyl(f"q * {r_ * k}", 0.004 + 0.002 * j, [f"{sg} * (w / 2 + {0.001 + 0.001 * j})", f"{yy} - {0.002 + 0.001 * j}", f"q * {z}"], m, NEAR, count=2, turn=[0, 0, 90]) for j, (k, m) in enumerate(((0.9, "line"), (0.8, "wood"), (0.4, "line")))]
    return [times(out, "nc", "(g - (nc - 1) / 2) * w / nc"), beams]


def plain(S):
    """The other way, of the great gates of Nara: the arms go through the column one over the other, each longer than the one below, a block on
    each end; long beams run through them, and the last carries the eave on an arm across."""
    out, J = [], 2.6
    y = lambda t: 0.4 + 2.2 * t
    W_ = lambda shape, wide, at, turn=None, lv=ALL: Q.prism(wide, shape, "old_", lv, at, turn=turn, grain="x", round=0.09)
    n_ = S + 2
    for t in range(n_):
        front = (t + 1) * J + 0.4
        out.append(W_(out_arm(front, 3.2), 1.25, (0, y(t), 0), [0, -90, 0]))
        out.append(W_(BLOCK, 1.75, (0, y(t) + 1.4, front - 0.75)))
        if t % 2 == 1 or t == n_ - 1:  # a beam through every second arm
            out.append(box("w", "q * 1.7", "q * 1.1", [0, f"y0 + q * {y(t) + 2.15:.3f}", f"q * {front - 0.75}"], "old_", ALL, grain="x", round=0.008))
    z = n_ * J - 0.35
    out.append(W_(arm_(8.6), 1.2, (0, y(n_) + 1.55, z)))
    out += [W_(BLOCK, 1.75, (x, y(n_) + 2.95, z)) for x in (-3.58, 0, 3.58)]
    out += [box("w", "q * 1.8", "q * 1.5", [0, f"y0 + q * {y(n_) + 3.7:.3f}", f"q * {z}"], "old_", ALL, grain="x", round=0.008), box("w", "q * 1.7", "q * 1.1", [0, f"y0 + q * {y(1) + 0.1:.3f}", 0], "old_", ALL, grain="x", round=0.008), box("w", "q * 1.7", "q * 1.1", [0, f"y0 + q * {y(n_) + 0.2:.3f}", 0], "old_", ALL, grain="x", round=0.008)]
    out.append(cyl("q * 2.1", f"q * {y(n_) + 5.4:.3f}", [0, "y0", 0], "old_", ALL, grain="y"))
    # rafters of the eave lie on it all
    out.append(box("q * 1.0", "q * 1.2", f"q * {z + 7.5}", [f"((i + 0.5) / n - 0.5) * w", f"y0 + q * {y(n_) + 5.5:.3f}", f"q * {(z + 4.5) / 2 - 0.4}"], "old_", ALL, count="max(2, round(w / (q * 2.6)))", grain="z"))
    return out


def beam_paint():
    """The painting of the beam, front and back, one field to each side of the column: chevrons, every colour edged by a line, clouds in the middle."""
    out, B = [], Kit("q", "yb + bh / 2")
    field = lambda a, b, e: [[f"-pl * {a} - {b} * bh", 0], [f"-pl * {a}", f"-bh * {e}"], [f"pl * {a}", f"-bh * {e}"], [f"pl * {a} + {b} * bh", 0], [f"pl * {a}", f"bh * {e}"], [f"-pl * {a}", f"bh * {e}"]]
    for k, (a, b, e, m) in enumerate(((0.36, 0.26, 0.46, "line"), (0.355, 0.235, 0.435, "wood"), (0.3, 0.25, 0.4, "line"), (0.295, 0.225, 0.375, "blocks"), (0.22, 0.24, 0.33, "line"), (0.215, 0.215, 0.305, "wood"))):
        out.append(prism(f"q * {3.02 + 0.04 * k}", field(a, b, e), [f"{sg} * pc", "yb + bh / 2", 0], m, NEAR, count=2))
    for z in (-1, 1):  # clouds: two curls to each side of a round flower
        for s in (-1, 1):
            for x0, w_, h_, up in ((0.4, 1.05, 1.0, 1), (1.45, 0.85, 0.85, -1)):
                path, rings = curl(w_, h_, 0.085)
                out.append(B.skin([[s * (x0 + x), up * yy, 0.0] for x, yy, _ in path], rings, "line", NEAR, (f"{sg} * pc", -0.3 * up, z * 1.62), around=4, steps=1, hide="bottom top", count=2, when="pl > q * 7"))
        out.append(B.prism(0.12, [[0.34 * a, 0.34 * b, 0, 0.1] for a, b in poly(1, 8)], "line", NEAR, (f"{sg} * pc", 0, z * 1.64), count=2))
    return out


HEAD = [[-4.6, 0.6], [-4.2, 0.0], [-3.3, 0.0], [-2.9, 0.5], [2.9, 0.5], [3.3, 0.0], [4.2, 0.0], [4.6, 0.6], [4.35, 1.1], [4.75, 1.7], [4.6, 2.5], [4.0, 2.9], [3.4, 4.2], [-3.4, 4.2], [-4.0, 2.9], [-4.6, 2.5], [-4.75, 1.7], [-4.35, 1.1]]
tall_ = "(style == 0 ? 2 * steps + 11.2 : 2.2 * steps + 11.6)"
dougong = recipe("bracket_dougong", "Bracket cluster (dougong)", M + "arms 5 to 13 cm wide in late buildings and up to 22 cm in the great early ones, tiers twice as high, jumps of about three widths, one to five of them; a cluster on each column and one to six between", ["w", "under + q * tall", "max(q * 7, dz)"],
    [length("w", "Comprimento das vigas", "Length of the beams", 2.3, 0.7, 6, "x"), length("module", "Largura de um braço", "Width of an arm", 0.1, 0.05, 0.24, step=0.005), count("steps", "Avanços", "Jumps", 2, 1, 5), count("row", "Conjuntos lado a lado", "Clusters side by side", 1, 1, 4, "style == 0"), length("under", "Coluna e viga abaixo", "Column and beam below", 1.2, 0, 6, "y"), choice("style", "Feitio", "Making", "painted", ("painted", "Pintado, com bicos inclinados", "Painted, with slanting beaks"), ("plain", "Braços através da coluna", "Arms through the column")), WOOD("painted_azure", "Primeira cor", "First colour", when="style == 0"), WOOD("painted_jade", "Segunda cor", "Second colour", "blocks", "style == 0"), stuff("line", "Filetes", "Edge lines", "gilt_paint", "metal paint", "style == 0"), WOOD("lacquer_vermilion", "Coluna e tábuas", "Column and boards", "red", "style == 0"), WOOD("vermilion_worn", "Madeira", "Timber", "old_", "style == 1")],
    [*[on(f"style == 0 && steps == {k}", painted(k)) for k in range(1, 6)], *[on(f"style == 1 && steps == {k}", plain(k)) for k in range(1, 6)],
     # where it sits: a flat plate, the painted beam between the columns, the head of the column
     on("style == 0 && under > 0.05", [box("w", "min(under, q * 1.7)", "q * 3.4", [0, "under - min(under, q * 1.7)", 0], "wood", ALL, grain="x"), *[box("w + 0.002", "q * 0.12", "q * 3.44", [0, f"under - {dy}", 0], "line", NEAR, grain="x", when="under > q * 1.8") for dy in ("q * 0.12", "q * 1.7")]]),
     on("style == 0 && bh > q * 2", [box("w", "bh", "q * 3", [0, "yb", 0], "blocks", ALL, grain="x"), beam_paint()]), on("under > q * 1.8", [cyl("q * 2.35", "under - q * 1.7", [0, 0, 0], "red", ALL, "q * 2.2", when="style == 0", grain="y"), cyl("q * 2.1", "under + 0.01", [0, 0, 0], "old_", ALL, when="style == 1", grain="y")]),
     # the carved end of the cross beam comes out through the column
     on("style == 0 && bh > q * 4", [Kit("q", "yb").prism(w_, inset(HEAD, e), m, NEAR, (0, 0.35, 0), turn=[0, -90, 0]) for w_, e, m in ((2.1, 0.0, "line"), (2.14, 0.13, "wood"), (1.86, -0.02, "wood"), (2.18, 0.62, "line"), (2.22, 0.74, "blocks"))])],
    dict(nc="min(row, steps > 3 ? 1 : steps > 1 ? 3 : 4)", q="min(module, w / nc / (style == 0 ? 10.6 : 11.5))", pc="(w / 2 + q * 2.4) / 2", pl="w / 2 - q * 2.4", tall=tall_, y0="under", bh="min(q * 5, max(0.001, under - q * 1.7))", yb="under - q * 1.7 - bh", dz="q * (style == 0 ? 6 * steps + 9 : 5.2 * steps + 22)"), fixed="z", loose=True, over="q * 1.2", facts=[fact("reach", "Balanço da frente", "Reach to the front", "q * (style == 0 ? 3 * steps : 2.6 * steps + 5)", "m"), fact("tiers", "Camadas", "Tiers", "steps + 2")])

# ------------------------------------------------------------------ the entablature: it runs over the columns and turns its ends
en = Kit("h", "hc")
half_x, half_z = "(w / 2 - pr)", "(d / 2 - pr)"


def band(profile, m="body", lv=ALL, **k):
    """A moulding round all four sides; `profile` in heights of the entablature, outwards from the face of the architrave."""
    mid = (min(q[1] for q in profile) + max(q[1] for q in profile)) / 2
    return part("tube", m, lv, [0, f"hc + h * {mid}", 0], points=[[f"h * {a}" if not isinstance(a, str) else f"h * ({a})", f"h * {b - mid:.4f}"] for a, b in profile], path=[[f"-{half_x}", 0, half_z], [half_x, 0, half_z], [half_x, 0, f"-{half_z}"], [f"-{half_x}", 0, f"-{half_z}"], [f"-{half_x}", 0, half_z]], **k)


def round_it(what, along, deep, y, out, m, nx, nz, lv=MID, **k):
    """The same thing along the front and the back, then along the ends: `nx` and `nz` say how many."""
    x = f"-{half_x} + {along} + (2 * {half_x} - 2 * {along}) * k / max({nx} - 1, 1)"
    z = f"-{half_z} + {along} + (2 * {half_z} - 2 * {along}) * k / max({nz} - 1, 1)"
    return [what([x, y, f"{sx} * ({half_z} + {out})"], m, lv, let=dict(k="floor(i / 2)"), count=f"2 * ({nx})", turn=[0, "i % 2 == 0 ? 180 : 0", 0], **k), what([f"{sx} * ({half_x} + {out})", y, z], m, lv, let=dict(k="floor(i / 2)"), count=f"2 * ({nz})", turn=[0, "i % 2 == 0 ? -90 : 90", 0], **k)]


tri_plan = [[-0.5, -0.5], [0.5, -0.5], [0.5, 0.2], [0.4, 0.5], [0.3, 0.5], [0.18, 0.05], [0.06, 0.5], [-0.06, 0.5], [-0.18, 0.05], [-0.3, 0.5], [-0.4, 0.5], [-0.5, 0.2]]
triglyph = lambda at, m, lv, **k: prism("h * 0.33", [[f"h * 0.3 * {a}", f"-h * 0.09 * {b}"] for a, b in reversed(tri_plan)], [at[0], f"{at[1]} + h * 0.165", at[2]], m, lv, **{**k, "turn": [-90, k["turn"][1], 0]})
block_ = lambda w_, h_, d_: (lambda at, m, lv, **k: box(f"h * {w_}", f"h * {h_}", f"h * {d_}", at, m, lv, **k))
cols = lambda order: times(order_column(Kit("cd", "0"), "hc", order, rich="bays < 4"), "cols ? bays + 1 : 0", f"-{half_x} + ins + (2 * {half_x} - 2 * ins) * g / bays", "0")
entablature = recipe("entablature", "Entablature", M + "height a quarter to a fifth of the column below, 0.50 to 2.50 m; architrave, frieze and cornice at about 3, 3 and 2 parts; triglyphs over each column and between two, half as wide as the shaft", ["w", "hc + h", "d"],
    [length("w", "Comprimento", "Length", 6.4, 1.2, 24, "x"), length("h", "Altura do entablamento", "Height of the entablature", 0.95, 0.3, 2.6, "y"), length("d", "Largura com a cornija", "Width with the cornice", 1.5, 0.5, 4, "z"), choice("form", "Friso", "Frieze", "triglyph", ("triglyph", "Tríglifos e métopas", "Triglyphs and metopes"), ("plain", "Liso", "Plain"), ("dentil", "Dentículos", "Dentils")), switch("cols", "Com colunas", "With columns", True), length("under_", "Altura das colunas", "Height of the columns", 5, 1.2, 15, step=0.05, when="cols"), length("bay", "Entre eixos das colunas", "Between column axes", 2.3, 0.8, 7, step=0.05), STONE("marble_warm")],
    [box(f"2 * {half_x} - 0.02", "h - 0.006", f"2 * {half_z} - 0.02", [0, "hc + 0.004", 0], "body", ALL),
     band([[-0.05, 0], [0, 0], [0, 0.29], [0.03, 0.3], [0.03, 0.35], [-0.05, 0.35]], when="form == 0"), band([[-0.05, 0], [0, 0], [0, 0.1], [0.015, 0.105], [0.015, 0.21], [0.03, 0.215], [0.03, 0.3], [0.06, 0.34], [0.06, 0.37], [-0.05, 0.37]], when="form > 0"),
     band([[-0.05, 0.35], [-0.002, 0.35], [-0.002, 0.69], [-0.05, 0.69]], lv=MID, when="form == 0"), band([[-0.05, 0.37], [0.0, 0.37], [0.0, 0.62], [-0.05, 0.62]], when="form > 0"),
     band([[-0.05, 0.69], [0.05, 0.69], [0.05, 0.75], ["pr / h - 0.03", 0.77], ["pr / h - 0.03", 0.88], ["pr / h - 0.015", 0.89], ["pr / h", 0.97], ["pr / h", 1.0], [-0.05, 1.0]], when="form == 0"),
     band([[-0.05, 0.62], [0.02, 0.62], [0.045, 0.66], [0.045, 0.75], [0.09, 0.78], ["pr / h - 0.05", 0.79], ["pr / h - 0.05", 0.89], ["pr / h - 0.03", 0.9], ["pr / h", 0.97], ["pr / h", 1.0], [-0.05, 1.0]], when="form > 0"),
     on("form == 0", [round_it(triglyph, "h * 0.15", 0, "hc + h * 0.35", "h * 0.01", "body", "2 * bays + 1", "nz", NEAR), round_it(block_(0.3, 0.33, 0.09), "h * 0.15", 0, "hc + h * 0.35", "h * 0.01", "body", "2 * bays + 1", "nz", [1, 1], hide="back top bottom"), round_it(block_(0.3, 0.035, 0.05), "h * 0.15", 0, "hc + h * 0.265", "h * 0.022", "body", "2 * bays + 1", "nz", NEAR), round_it(block_(0.29, 0.028, 0.15), "h * 0.15", 0, "hc + h * 0.735", "h * 0.13", "body", "4 * bays + 1", "2 * nz - 1", NEAR)]),
     on("form == 2", [round_it(block_(0.055, 0.08, 0.06), "h * 0.05", 0, "hc + h * 0.665", "h * 0.07", "body", "ndx", "ndz", NEAR, hide="top back"), band([[0.03, 0.675], [0.085, 0.675], [0.085, 0.745], [0.03, 0.745]], lv=[1, 1])]),
     on("form == 0", cols(1)), on("form == 1", cols(0)), on("form == 2", cols(2))],
    dict(pr="min(h * 0.3, min(d, w) * 0.22)", bays=f"max(1, min(12, round((w - 2 * pr - h * 0.6) / clamp(bay, h * 1.1, h * 4))))", cmax="min(d - 2 * pr, min(h * 0.95, (w - 2 * pr - h * 0.3) / bays * 0.45))", hc="cols ? min(under_, cmax * 10.5) : 0", cd="max(0.02, min(cmax, hc / 5.4))", ins="max(h * 0.15, cd * 0.62)", nz=f"max(2, 1 + round((d - 2 * pr - h * 0.3) / (h * 0.9)))", ndx=f"max(2, min(90, round((w - 2 * pr) / (h * 0.11))))", ndz=f"max(2, min(30, round((d - 2 * pr) / (h * 0.11))))"), mount="cols ? 0 : 4", loose=True, over="0.04 + h * 0.15", facts=[fact("columns", "Colunas", "Columns", "cols ? bays + 1 : 0"), fact("bays", "Vãos", "Bays", "bays")])


if __name__ == "__main__":
    save(egyptian, persian, indian, asian, moorish, twisted, romanesque, clustered, branching, figured, log_post, megalith, dougong, entablature)
