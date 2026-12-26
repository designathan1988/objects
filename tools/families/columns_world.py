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
    """Shapes measured in `u`, from the height `y`: a number is so many times `u`, a string is taken as it is."""

    def __init__(self, u, y="0"):
        self.u, self.y = u, y

    def v(self, a):
        return a if isinstance(a, str) else 0 if a == 0 else f"{self.u} * {round(a, 5)}"

    def up(self, y):
        return Kit(self.u, self.high(y))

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


# ------------------------------------------------------------------ Egypt: the shaft is a bundle of stems, the capital the flower
yc = "h - dm * capital"
cap = Kit("dm", yc)
BELL = [[0.435, 0.0], [0.485, 0.34], [0.575, 0.6], [0.69, 0.8], [0.8, 0.94], [0.78, 1.0], [0.28, 1.0]]
half_bud = [[0.12, 0.0], [0.175, 0.14], [0.185, 0.34], [0.14, 0.7], [0.05, 0.98]]
egyptian = recipe("column_egyptian", "Egyptian column", M + "halls with shafts of 0.80 to 3.50 m across and 5 to 21 m high, 4.5 to 7 diameters; the shaft swells just above a low round base and thins out upwards; bands tie the stems under the flower", ["dm * 1.6", "h", "dm * 1.6"],
    [W(0.95, 0.3, 3.5), H(5.4, 1.8, 21), choice("form", "Capitel", "Capital", "papyrus", ("papyrus", "Papiro aberto", "Open papyrus"), ("bud", "Papiro em botão", "Papyrus bud"), ("lotus", "Feixe de lótus", "Lotus bundle"), ("palm", "Palmeira", "Palm")), switch("bands", "Faixas pintadas", "Painted bands", True, "form != 2"), STONE("sandstone"), PAINT("pigment_ochre", "Folhas e faixas", "Leaves and bands"), PAINT("pigment_blue", "Segunda cor", "Second colour", "paint2")],
    [D.lathe([[0.74, 0], [0.76, 0.03], [0.76, 0.16], [0.71, 0.2], [0.3, 0.2]], "body", MID), D.cyl(0.75, 0.2, "body", FAR),
     on("form != 2", [D.lathe([[0.41, 0.19], [0.47, 0.4], [0.5, 0.8], ["dm * 0.43", yc]], "body"),
         D.leaf([(0.425, 0.2, 0.12), (0.482, 0.42, 0.1), (0.502, 0.8, 0.004)], 12, "paint", NEAR), D.leaf([(0.437, 0.2, 0.07), (0.49, 0.42, 0.055), (0.504, 0.64, 0.004)], 12, "paint2", NEAR)]),
     on("form == 2", [D.plan(lobes(0.42, 8, 0.075), f"{yc} - dm * 0.17", "body", MID, (0, 0.19, 0)), D.cyl(0.46, f"{yc} - dm * 0.17", "body", FAR, (0, 0.19, 0)), cap.lathe(half_bud, "body", MID, [f"dm * 0.3 * sin(i * 45 + 22.5)", -0.02, "dm * 0.3 * cos(i * 45 + 22.5)"], count=8), cap.cyl(0.47, 0.98, "body", FAR, top=0.36),
         cap.leaf([(0.44, 0.02, 0.05), (0.5, 0.2, 0.06), (0.5, 0.42, 0.004)], 8, "paint", MID, phase=22.5)]),
     *[cap.lathe([[0.435, y], [0.456, y + 0.015], [0.456, y + 0.075], [0.435, y + 0.09]], "paint", NEAR, when="form != 2") for y in (-0.14, -0.26, -0.38)], cap.lathe([[0.45, -0.38], [0.45, -0.05]], "paint", FROM_MID, when="form != 2"), *[cap.cyl(0.485, 0.09, m, MID, (0, y, 0), when="form == 2") for y, m in ((-0.14, "paint"), (-0.28, "paint2"))],
     on("form == 0", [cap.lathe(BELL, "body", MID), cap.lathe([[0.43, -0.04], [0.52, 0.45], [0.79, 0.94], [0.3, 1.0]], "body", FAR), cap.box(0.62, 0.32, 0.62, "body", ALL, (0, 0.98, 0), round=0.008),
         cap.leaf([(0.445, 0.0, 0.17), (0.465, 0.14, 0.17), (0.508, 0.36, 0.13), (0.595, 0.6, 0.05), (0.62, 0.66, 0.004)], 8, "paint", MID), cap.leaf([(0.452, 0.0, 0.05), (0.468, 0.14, 0.06), (0.512, 0.36, 0.055), (0.597, 0.6, 0.035), (0.7, 0.79, 0.004)], 8, "paint2", MID, phase=22.5)]),
     on("form == 1", [cap.lathe([[0.43, -0.04], [0.53, 0.05], [0.56, 0.22], [0.53, 0.55], [0.42, 0.98], [0.25, 0.98]], "body"), cap.leaf([(0.455, 0.0, 0.14), (0.54, 0.05, 0.16), (0.572, 0.22, 0.13), (0.552, 0.44, 0.004)], 8, "paint", MID), cap.leaf([(0.46, 0.0, 0.06), (0.545, 0.05, 0.07), (0.576, 0.22, 0.06), (0.56, 0.38, 0.004)], 8, "paint2", NEAR, phase=22.5), cap.box(0.86, 0.32, 0.86, "body", ALL, (0, 0.98, 0), round=0.008)]),
     cap.box(0.72, 0.32, 0.72, "body", ALL, (0, 0.98, 0), round=0.008, when="form == 2"),
     on("form == 3", [cap.cyl(0.42, 1.0, "body", ALL, (0, -0.02, 0), top=0.52), cap.petals([[0.44, 0.0], [0.48, 0.4], [0.57, 0.7], [0.7, 0.87], [0.79, 0.85], [0.8, 0.92], [0.72, 0.97], [0.58, 0.88], [0.46, 0.5]], 34, 9, "body", MID), cap.leaf([(0.462, 0.02, 0.02), (0.492, 0.4, 0.02), (0.585, 0.7, 0.02), (0.71, 0.865, 0.015)], 9, "paint", NEAR), cap.lathe([[0.5, 0.6], [0.74, 0.95], [0.4, 0.96]], "body", FAR), cap.box(0.7, 0.32, 0.7, "body", ALL, (0, 0.98, 0), round=0.008)]),
     # painted registers round the shaft: how many is counted from its height
     *[Kit("dm", f"y_").lathe([["r_ + 0.004", 0], [f"r_ + 0.004 - {b} * thin", b]], m, MID, let=dict(y_=f"dm * (1.15 + {t}) + (yl - dm * 1.4) * i / max(nb, 1)", r_=f"dm * 0.5 - (y_ - dm * 0.8) * thin"), count="bands && form != 2 ? nb : 0") for t, b, m in ((0, "dm * 0.1", "paint"), (0.12, "dm * 0.05", "paint2"))]],
    dict(dm="clamp(w, h / 7.5, h / 4.6)", capital="1.3", yl="h - dm * capital", thin="dm * 0.07 / (yl - dm * 0.8)", nb="max(1, round((h - dm * 3.3) / (dm * 1.1)))"), loose=True, over="dm * 0.04", facts=[slim], anchors=[under("dm * 1.5")])

# ------------------------------------------------------------------ Persia: bell base, many shallow flutes, and two bulls that carry the beam between their necks
PERSIAN = [q for a, b in zip(poly(0.49, 32), poly(0.462, 32, 5.625)) for q in (a, b)]
ram = Kit("dm", "h - dm * 1.05")


def bulls():
    """Two foreparts back to back along x. A part is written for the one that looks to +x; the other is turned half round."""
    s = "(i % 2 == 0 ? 1 : -1)"
    out = [ram.box(1.5, 0.52, 0.6, "body", ALL, (0, -0.02, 0), round=0.12)]

    def put(name, *a, at=(0, 0, 0), lean=0, both=False, lv=MID, **k):  # `lean` turns it in its own plane: positive lifts the front
        z = f"{s} * (i < 2 ? 1 : -1) * dm * {at[2]}" if both else 0
        out.append(getattr(ram, name)(*a, "body", lv, at=[f"{s} * dm * {at[0]}", at[1], z], turn=[0, f"{s} > 0 ? 0 : 180", f"{s} * {lean}"], count=4 if both else 2, **k))
    put("box", 0.62, 0.7, 0.66, at=(0.62, 0.0, 0), round=0.22)  # chest
    put("box", 0.42, 0.78, 0.42, at=(0.82, 0.24, 0), lean=-24, round=0.16)  # neck
    put("box", 0.42, 0.27, 0.26, at=(1.06, 0.66, 0), lean=-38, lv=ALL, round="0.018")  # head
    put("box", 0.2, 0.19, 0.2, at=(1.2, 0.54, 0), lean=-38, round="0.018")  # muzzle
    put("box", 0.05, 0.05, 0.03, at=(1.05, 0.83, 0.128), lean=-38, both=True, lv=NEAR)  # eyes
    put("tube", 0.03, [[-0.02, -0.06, 0], [0.01, 0.07, 0], [0.11, 0.12, 0]], at=(0.95, 0.89, 0.09), both=True)  # horns
    put("box", 0.05, 0.14, 0.09, at=(0.9, 0.8, 0.17), lean=30, both=True)  # ears
    put("box", 0.54, 0.2, 0.16, at=(0.62, 0.03, 0.3), lean=14, both=True, round="0.018", lv=ALL)  # folded foreleg, its hoof under the chest
    put("box", 0.42, 0.12, 0.13, at=(0.72, -0.02, 0.33), both=True)
    out.append(ram.box(0.08, 0.08, 0.3, "body", NEAR, [f"{s} * dm * (0.8 - 0.05 * floor(i / 2))", "dm * (0.88 - 0.115 * floor(i / 2)) + (h - dm * 1.05)", 0], count=8, turn=[0, 0, f"{s} * -24"]))  # curls down the mane
    return out


def scroll(y, r=0.155):
    a = f"dm * {0.42 - r:.4f}"
    K = ram.up(y)
    return [K.cyl(q, d, "body", lv, [f"i < 2 ? {sx} * {a} : 0", -d / 2, f"i < 2 ? 0 : {sx} * {a}"], count=4, turn=[90, "i < 2 ? 0 : 90", 0]) for q, d, lv in ((r, 0.8, MID), (r * 0.4, 0.86, NEAR))]


persian = recipe("column_persian", "Persian column with bulls", M + "shafts of 0.90 to 1.60 m across and 6 to 20 m high, 9 to 13 diameters, 32 to 48 shallow flutes, a bell-shaped base; the double bull is about 2.4 diameters long and the beam lies on its back", ["dm * 2.62", "h", "dm * 1.72"],
    [W(0.8, 0.25, 1.7), H(7.4, 2.4, 20), choice("cap", "Capitel", "Capital", "short", ("short", "Só os touros", "The bulls alone"), ("full", "Completo, com volutas", "Full, with scrolls")), choice("foot", "Base", "Base", "steps", ("bell", "Sino", "Bell"), ("steps", "Quadrada em degraus", "Square and stepped")), switch("flutes", "Caneluras", "Flutes", True), STONE("limestone_grey"), PAINT("limestone", "Pétalas e sela", "Petals and saddle")],
    [on("foot == 0", [D.lathe([[0.84, 0], [0.86, 0.12], [0.8, 0.24], [0.69, 0.46], [0.63, 0.62]], "body"), D.leaf([(0.885, 0.06, 0.13), (0.825, 0.25, 0.12), (0.71, 0.47, 0.1), (0.655, 0.6, 0.06)], 16, "paint", NEAR), D.lathe([[0.6, 0.62], *torus(0.58, 0.62, 0.16), [0.46, 0.785]], "body", MID)]),
     on("foot == 1", [D.box(1.7, 0.24, 1.7, "body", ALL, round="0.006"), D.box(1.4, 0.26, 1.4, "body", ALL, (0, 0.23, 0), round="0.006"), D.lathe([*torus(0.52, 0.48, 0.3, 4)[:-1], [0.46, 0.785]], "body", ALL)]),
     D.lathe([[0.51, 0.77], ["dm * 0.485", "dm * 0.84"], ["dm * 0.43", yc]], "body", ALL, when="!flutes"),
     on("flutes", [Kit("dm", "dm * 0.77 + sh * i / n").plan([[f"dm * {a:.4f} * k", f"dm * {b:.4f} * k"] for a, b in PERSIAN], "sh / n", "body", NEAR, let=dict(k="1 - 0.03 * i"), count="max(1, min(6, round(sh / (dm * 5))))"), D.cyl(0.475, "sh", "body", FROM_MID, (0, 0.77, 0), top=0.46)]),
     on("cap == 1", [cap.lathe([[0.46, -0.04], [0.5, 0.0], [0.6, 0.02], [0.62, 0.08], [0.56, 0.3], [0.47, 0.52], [0.4, 0.56]], "body", MID), cap.leaf([(0.62, 0.02, 0.1), (0.645, 0.1, 0.12), (0.585, 0.3, 0.11), (0.5, 0.5, 0.08)], 12, "paint", MID), cap.lathe([[0.38, 0.56], [0.42, 0.62], [0.43, 0.8], [0.5, 1.0], [0.58, 1.1], [0.57, 1.16], [0.3, 1.16]], "body", MID), cap.leaf([(0.44, 0.6, 0.07), (0.45, 0.8, 0.09), (0.52, 1.0, 0.1), (0.6, 1.1, 0.07)], 12, "paint", NEAR, phase=15),
         cap.box(0.62, 1.36, 0.62, "body", MID, (0, 1.14, 0), round=0.01), cap.cyl(0.52, 2.5, "body", FAR), [cap.box(0.09, 1.3, 0.68, "body", NEAR, (f"(i - 1) * dm * 0.2", 1.17, 0), count=3), cap.box(0.68, 1.3, 0.09, "body", NEAR, (0, 1.17, f"(i - 1) * dm * 0.2"), count=3)], [scroll(y) for y in (-0.17, -0.5, -0.93, -1.26)]]),
     on("cap == 0", [cap.lathe([[0.46, -0.03], [0.5, 0.03], [0.6, 0.29], [0.6, 0.35], [0.3, 0.36]], "body", MID), cap.leaf([(0.53, 0.06, 0.1), (0.57, 0.17, 0.12), (0.63, 0.29, 0.09)], 12, "paint", NEAR)]),
     bulls(), ram.box(0.5, 0.06, 0.64, "paint", MID, (0, 0.53, 0), round=0.006), ram.box(0.44, 0.5, 0.36, "body", ALL, (0, 0.55, 0), round=0.006)],
    dict(dm="clamp(w, h / 13, h / 8)", capital="cap == 1 ? 3.55 : 1.4", sh="h - dm * (capital + 0.77)"), loose=True, over="dm * 0.05", facts=[slim], anchors=[under("dm * 1.7")])

# ------------------------------------------------------------------ India: turned like wood on a lathe, or cut square, octagon, square again; always the cross of brackets above
top_ = Kit("dm", "h - dm * 0.52")
arm = [[-0.42, 0], [0.42, 0], [0.56, 0.12], [0.72, 0.13], [0.86, 0.14], [0.97, 0.22], [1.0, 0.32], [1.0, 0.52], [-1.0, 0.52], [-1.0, 0.32], [-0.97, 0.22], [-0.86, 0.14], [-0.72, 0.13], [-0.56, 0.12]]
brackets = [top_.prism(0.5, arm, "body", ALL, count=2, turn=[0, "i * 90", 0], round=0.012), top_.prism(0.54, poly(0.085, 10), "body", NEAR, [f"i < 2 ? {sx} * dm * 0.86 : 0", 0.22, f"i < 2 ? 0 : {sx} * dm * 0.86"], count=4, turn=[0, "i < 2 ? 0 : 90", 0]), top_.box(0.6, 0.515, 0.6, "body", MID),
            top_.round(("prism", 0.05, [[-0.13, 0.0], [0.0, -0.11], [0.13, 0.0], [0.13, 0.2], [-0.13, 0.2]]), 4, 1.0, top_.high(0.28), "body", NEAR)]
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
         top_.lathe([[0.35, -1.1], [0.46, -0.96], [0.5, -0.82], [0.46, -0.68], [0.36, -0.58], [0.43, -0.48]], "body", MID)]),
     on("form == 1", [D.plan(octa(0.44), "y2 - dm * 0.35", "body", ALL, (0, 0.95, 0)), Kit("dm", "y1 + (y2 - y1) * (i + 0.5) / n - dm * 0.34").box(0.94, 0.68, 0.94, "body", ALL, count="blocks", round=0.012), [Kit("dm", "y1 + (y2 - y1) * (floor(i / 4) + 0.5) / blocks").prism(d, poly(r, 16, 11.25), "body", lv, [f"dm * 0.475 * sin(i * 90)", 0, f"dm * 0.475 * cos(i * 90)"], count="blocks * 4", turn=[0, "i * 90", 0], round=0.012) for r, d, lv in ((0.25, 0.05, MID), (0.14, 0.09, NEAR))],
         D.ring([[0, 0], [0.05, 0.02], [0.05, 0.08], [0, 0.1]], octa(0.44), "body", MID, (0, 1.0, 0)), top_.ring([[0, 0], [0.05, 0.02], [0.05, 0.08], [0, 0.1]], octa(0.44), "body", MID, (0, -0.68, 0))]),
     on("form == 2", [D.lathe([[0.36, 0.97], [0.36, 1.05], [0.3, 1.09], [0.46, 1.2], [0.52, 1.34], [0.5, 1.48], [0.38, 1.6], [0.36, 1.66], [0.46, 1.72], [0.46, 1.78], [0.3, 1.78]], "body", MID),
         D.leaf([(0.46, 1.8, 0.2), (0.6, 1.78, 0.25), (0.63, 1.62, 0.24), (0.6, 1.42, 0.15), (0.55, 1.24, 0.02)], 4, "body", MID, phase=45, rib=0.3), D.leaf([(0.46, 1.79, 0.16), (0.58, 1.77, 0.18), (0.6, 1.64, 0.14), (0.57, 1.48, 0.02)], 4, "body", MID, rib=0.3), D.plan(poly(0.5, 16, 11.25), "y2 - dm * 1.3", "body", ALL, (0, 1.75, 0)), D.plan(square(0.39), 0.5, "body", ALL, (0, 1.78, 0)), D.ring([[0, 0], [0.045, 0.02], [0.045, 0.1], [0, 0.12]], poly(0.5, 16, 11.25), "body", MID, (0, 2.3, 0)),
         top_.lathe([[0.44, -1.16], [0.5, -1.12], [0.5, -1.06], [0.38, -1.02], [0.5, -0.9], [0.55, -0.76], [0.5, -0.62], [0.4, -0.54], [0.4, -0.48]], "body", MID), top_.leaf([(0.46, -0.48, 0.2), (0.61, -0.52, 0.25), (0.65, -0.68, 0.23), (0.62, -0.86, 0.14), (0.54, -1.02, 0.02)], 4, "body", MID, phase=45, rib=0.3), top_.leaf([(0.46, -0.48, 0.15), (0.59, -0.52, 0.17), (0.61, -0.66, 0.13), (0.59, -0.8, 0.02)], 4, "body", MID, rib=0.3)]),
     D.studs(0.05, "beads ? 24 : 0", "dm * (form == 0 ? 0.42 : form == 1 ? 0.485 : 0.5)", "form == 0 ? dm * 1.18 : form == 1 ? dm * 1.02 : dm * 2.48", "body"), top_.studs(0.05, "beads ? 28 : 0", 0.8, top_.high(-0.23), "body")],
    dict(dm="clamp(w, h / 8.5, h / 5)", y1="dm * 1.38", y2="h - dm * (form == 0 ? 1.6 : 1.1)", units="max(1, round((y2 - y1) / (dm * 0.85)))", u1="(y2 - y1) / units", blocks="max(1, round((y2 - y1) / (dm * 2)))"), loose=True, over="dm * 0.05", facts=[slim], anchors=[under("dm * 1.2")])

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

# ------------------------------------------------------------------ Al-Andalus: a shaft like a wrist, rings under the capital, and the capital breaking into small niches
mo = Kit("dm", "h - dm * 3.1")  # foot of the capital


def cells(K, y, a, n_, high, out, m="body", lv=NEAR):
    """A row of small pointed niches along the four sides of a square of half-side `a`."""
    w = 2 * a / n_
    x = f"(i % {n_} + 0.5) * dm * {w:.4f} - dm * {a}"
    s, c = "sin(floor(i / %d) * 90)" % n_, "cos(floor(i / %d) * 90)" % n_
    return K.prism(out, [[0, 0, 0, 0.02], [w * 0.46, high * 0.55], [w * 0.46, high], [-w * 0.46, high], [-w * 0.46, high * 0.55, 0, 0.02]], m, lv, [f"xx * {c} + dm * {a} * {s}", y, f"-xx * {s} + dm * {a} * {c}"], let=dict(xx=x), count=4 * n_, turn=[0, f"floor(i / {n_}) * 90", 0])


one = [D.box(1.5, 0.2, 1.5, "body", ALL, round=0.008), D.lathe([[0.64, 0.2], [0.72, 0.3], [0.55, 0.42], [0.62, 0.5], [0.5, 0.58]], "body", MID), D.lathe([[0.48, 0.56], ["dm * 0.45", "h - dm * 3.1"]], "body"),
       [Kit("dm", "h - dm * (3.72 - 0.2 * i)").lathe([[0.44, 0], [0.55, 0.06], [0.44, 0.12]], "body", NEAR, count="rings")],
       mo.lathe([[0.46, -0.02], [0.58, 0.05], [0.5, 0.14], [0.52, 0.62], [0.62, 0.7]], "body", MID), mo.leaf([(0.52, 0.12, 0.13), (0.55, 0.4, 0.15), (0.62, 0.58, 0.09), (0.68, 0.6, 0.02)], 8, "body", NEAR),
       on("cap == 1", [mo.box(1.24, 0.78, 1.24, "body", ALL, (0, 0.68, 0), taper=0.86), mo.leaf([(0.6, 0.72, 0.2), (0.66, 1.0, 0.24), (0.7, 1.24, 0.16), (0.78, 1.34, 0.03)], 4, "body", NEAR, rib=0.15), mo.leaf([(0.78, 0.72, 0.12), (0.86, 1.05, 0.16), (0.94, 1.3, 0.09), (1.0, 1.26, 0.03)], 4, "body", MID, phase=45, rib=0.3)]),
       on("cap == 0", [mo.box(1.24, 0.78, 1.24, "body", ALL, (0, 0.68, 0), taper=0.8), cells(mo, 0.7, 0.54, 3, 0.3, 0.16), cells(mo, 0.94, 0.58, 4, 0.28, 0.16), cells(mo, 1.16, 0.62, 3, 0.29, 0.14)]),
       on("cap == 2", [mo.box(1.24, 0.78, 1.24, "body", ALL, (0, 0.68, 0), taper=0.84), mo.box(0.9, 0.5, 1.26, "body", MID, (0, 0.86, 0), taper=0.9), mo.box(1.26, 0.5, 0.9, "body", MID, (0, 0.86, 0), taper=0.9)])]
ax, az = "(group == 1 || group == 3 ? (g % 2 - 0.5) * gap : group == 2 ? (g < 2 ? g - 0.5 : -0.5) * gap : 0)", "(group == 2 ? (g < 2 ? 0.5 : -0.5) * gap : group == 3 ? (g < 2 ? -0.5 : 0.5) * gap : 0)"
bw_, bd_ = "((group == 0 ? 0 : gap) + dm * 1.5)", "((group > 1 ? gap : 0) + dm * 1.5)"
moorish = recipe("column_moorish", "Slender Moorish column", M + "marble shafts of 14 to 30 cm across and 1.8 to 3.5 m high, 9 to 13 diameters with the capital, alone, in twos, threes or fours, up to six rings under the capital, an impost block of stucco above", [bw_, "h", bd_],
    [W(0.2, 0.11, 0.55), H(2.6, 1.3, 6.5), choice("group", "Conjunto", "Set", "one", ("one", "Uma", "One"), ("two", "Par", "Pair"), ("three", "Três em canto", "Three in a corner"), ("four", "Quatro", "Four")), length("space", "Entre eixos", "Between axes", 0.42, 0.24, 1.2, when="group > 0"), choice("cap", "Capitel", "Capital", "niches", ("niches", "Mocárabes", "Muqarnas"), ("leaves", "Folhas", "Leaves"), ("cube", "Cúbico liso", "Plain block")), count("rings", "Anéis sob o capitel", "Rings under the capital", 2, 0, 3), STONE("marble_warm"), stuff("impost", "Imposta de estuque", "Stucco impost", "limestone", "stone plaster wall")],
    [times(one, "many", ax, az), mo.box(f"{bw_} - dm * 0.02", 0.14, f"{bd_} - dm * 0.02", "body", ALL, (0, 1.45, 0), round=0.006), mo.box(f"{bw_} - dm * 0.3", 1.38, f"{bd_} - dm * 0.3", "impost", ALL, (0, 1.58, 0)), mo.box(bw_, 0.16, bd_, "impost", ALL, (0, 2.94, 0), round=0.006),
     *[box(f"{bw_} - dm * {0.3 - q}", "dm * 0.07", f"{bd_} - dm * {0.3 - q}", [0, f"h - dm * {3.1 - y}", 0], "impost", MID) for y, q in ((1.68, 0.05), (2.78, 0.1))],
     # a net of lozenges on the impost, cut to its faces
     prism("dm * 0.05", [[0, "-dm * 0.33"], ["dm * 0.21", 0], [0, "dm * 0.33"], ["-dm * 0.21", 0]], ["((floor(i / 2) + 0.5) / nx - 0.5) * (%s - dm * 0.36)" % bw_, "h - dm * 0.88", f"{sx} * ({bd_} / 2 - dm * 0.15)"], "impost", MID, count="nx * 2", holes=[[[0, "-dm * 0.2"], ["dm * 0.12", 0], [0, "dm * 0.2"], ["-dm * 0.12", 0]]]),
     prism("dm * 0.05", [[0, "-dm * 0.33"], ["dm * 0.21", 0], [0, "dm * 0.33"], ["-dm * 0.21", 0]], [f"{sx} * ({bw_} / 2 - dm * 0.15)", "h - dm * 0.88", "((floor(i / 2) + 0.5) / nz - 0.5) * (%s - dm * 0.36)" % bd_], "impost", MID, count="nz * 2", turn=[0, 90, 0], holes=[[[0, "-dm * 0.2"], ["dm * 0.12", 0], [0, "dm * 0.2"], ["-dm * 0.12", 0]]])],
    dict(dm="clamp(w, h / 16, h / 8.5)", gap="max(space, dm * 1.75)", many="group + 1", nx=f"max(2, round(({bw_} - dm * 0.36) / (dm * 0.5)))", nz=f"max(2, round(({bd_} - dm * 0.36) / (dm * 0.5)))"), loose=True, over="dm * 0.06", facts=[slim, fact("shafts", "Fustes", "Shafts", "many")], anchors=[under(bd_)])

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


# ------------------------------------------------------------------ a draped figure, of our own design: no face, no likeness
def pleats(K, m, folds, low, high, lv=MID, bump=None):
    """Cloth in folds between two rings; a ring is (height, half width, half depth, how deep the folds are, x, z of its middle). `bump`:
    (angle, how far) pushes a knee through the cloth at one of the two rings."""
    def spot(k, ring, push):
        y, rx, rz, deep, cx, cz = ring
        q = f"(1 - (({k}) % 2) * {deep / rx:.4f} + 0.05 * (rand(({k}) % (2 * n0) + {round(rx * 1000)}) - 0.5)" + (f" + {push / rx:.4f} * pow(max(0, cos(({k}) * 180 / n0 - {bump[0]})), 9)" if push else "") + ")"
        return [f"{K.u} * ({cx} + {rx} * {q} * cos(({k}) * 180 / n0))", K.v(y), f"{K.u} * ({cz} + {rz} * {q} * sin(({k}) * 180 / n0))"]
    a, b = (bump[1:] if bump else (0, 0))
    return sheet(K.v(0.004), [spot("i + 1", low, a), spot("i", low, a), spot("i", high, b), spot("i + 1", high, b)], K.at((0, 0, 0)), m, lv, count=2 * folds, let=dict(n0=str(folds)))


def figure(K, m="body", pose="robe", lv=MID):
    """A standing figure one unit high, looking to +z, clothed from neck to foot and veiled. Poses: robe (arms at rest), book (one arm
    folded with a closed book), atlas (both arms raised to the load), term (it grows out of a tapering post)."""
    out = []
    waist = (0.6, 0.085, 0.068, 0.013, 0, 0)
    if pose == "term":
        out += [K.box(0.2, 0.44, 0.17, m, ALL, (0, 0, 0), taper=0.62, round="0.006"), K.box(0.235, 0.03, 0.2, m, ALL, (0, 0.435, 0), round="0.006"), K.box(0.1, 0.34, 0.176, m, NEAR, (0, 0.05, 0), taper=0.62), pleats(K, m, 12, (0.46, 0.103, 0.088, 0.014, 0, 0), waist), K.lathe([[0.09, 0.46], [0.066, 0.6], [0.09, 0.72], [0.04, 0.81]], m, FAR, oval=1.2)]
    else:
        out += [K.box(0.3, 0.022, 0.25, m, ALL, round="0.006"), pleats(K, m, 15, (0.024, 0.128, 0.108, 0.032, 0, 0), (0.27, 0.106, 0.09, 0.024, 0, 0.002), bump=(58, 0.0, 0.032)), pleats(K, m, 15, (0.27, 0.106, 0.09, 0.024, 0, 0.002), (0.5, 0.088, 0.072, 0.008, 0.004, 0), bump=(58, 0.032, 0.006)),
                pleats(K, m, 11, (0.44, 0.124, 0.102, 0.03, 0.004, 0), waist), K.box(0.045, 0.026, 0.1, m, MID, [f"(i * 2 - 1) * {K.v(0.045)}", K.high(0.018), f"{K.v(0.085)} + i * {K.v(0.02)}"], count=2, round="0.012", turn=[0, "i * 16", 0]),
                K.lathe([[0.1, 0.02], [0.085, 0.3], [0.088, 0.5], [0.066, 0.6], [0.09, 0.72], [0.04, 0.81]], m, FAR, oval=1.2)]
    out += [pleats(K, m, 11, (0.6, 0.087, 0.07, 0.014, 0, 0), (0.7, 0.113, 0.09, 0.016, 0, 0.004)), pleats(K, m, 11, (0.7, 0.113, 0.09, 0.016, 0, 0.004), (0.775, 0.088, 0.056, 0.005, 0, 0)), pleats(K, m, 6, (0.775, 0.088, 0.056, 0.005, 0, 0), (0.812, 0.027, 0.026, 0.001, 0, 0.004), NEAR)]
    # the mantle: a rolled edge from the shoulder across the breast to the hip
    out += [K.tube(r_, [[0.095 - e, 0.785, 0.02], [0.06 - e, 0.735, 0.08 + e * 0.3], [0.0, 0.68 - e, 0.098], [-0.07, 0.62 - e, 0.075], [-0.105, 0.575 - e, 0.0], [-0.08, 0.55 - e, -0.065]], m, l, **({"section": "square"} if e else {})) for r_, e, l in ((0.0115, 0.0, MID), (0.0085, 0.022, NEAR))]
    arms = {"robe": ([[-0.108, 0.752, 0], [-0.142, 0.615, -0.004], [-0.13, 0.47, 0.035]], [[0.108, 0.752, 0], [0.146, 0.615, -0.008], [0.135, 0.47, 0.03]]), "book": ([[-0.108, 0.752, 0], [-0.142, 0.62, 0.004], [-0.03, 0.655, 0.115]], [[0.108, 0.752, 0], [0.146, 0.615, -0.008], [0.135, 0.47, 0.03]]),
            "atlas": ([[-0.108, 0.75, 0], [-0.19, 0.84, 0.01], [-0.125, 0.985, 0.0]], [[0.108, 0.75, 0], [0.19, 0.84, 0.01], [0.125, 0.985, 0.0]]), "term": ([[-0.108, 0.752, 0], [-0.142, 0.62, 0.004], [-0.02, 0.6, 0.105]], [[0.108, 0.752, 0], [0.142, 0.62, 0.004], [0.02, 0.625, 0.112]])}[pose]
    for path in arms:
        a, b, c = path
        out += [K.tube(0.024, [[b[k] + (a[k] - b[k]) * 0.1 for k in range(3)], c], m, ALL), rod([K.v(a[0] * 0.74), K.high(a[1] - (0.03 if pose == "atlas" else 0)), K.v(a[2])], [K.v(b[0]), K.high(b[1]), K.v(b[2])], K.v(0.034), m, MID, K.v(0.04))]
        if pose != "atlas":
            d = [c[k] + (c[k] - b[k]) * 0.3 for k in range(3)]
            out.append(K.tube(0.015, [c, d], m, MID, section="square"))
    if pose == "book":
        out.append(K.box(0.075, 0.1, 0.022, m, MID, (-0.012, 0.6, 0.118), turn=[-14, 0, 8], round="0.004"))
    # neck and head, and the veil that falls from the crown over the shoulders
    out += [K.cyl(0.028, 0.08, m, NEAR, (0, 0.78, 0.004)), K.lathe([[0.0, 0.838], [0.026, 0.848], [0.042, 0.895], [0.038, 0.945], [0.0, 0.97]], m, MID, (0, 0, 0.008), oval=0.9),
            K.lathe([[0.121, 0.725], [0.106, 0.785], [0.063, 0.832], [0.052, 0.88], [0.047, 0.94], [0.03, 0.977], [0.0, 0.985]], m, MID, (0, 0, -0.002), sweep=212, turn=[0, -16, 0]), K.lathe([[0.042, 0.86], [0.044, 0.93], [0.0, 0.978]], m, NEAR, (0, 0, 0.006), sweep=250, turn=[0, -35, 0])]
    return out


fg = Kit("fh", "yp")
figured = recipe("column_figure", "Figure as a column", M + "draped figures of 1.80 to 3.50 m under a plate of 0.60 to 1.00 m, on a block of 15 to 60 cm; terms that grow out of a tapering post from the Renaissance on", ["fh * 0.42", "h", "fh * 0.42"],
    [H(2.8, 1.2, 6.5), length("w", "Largura da base", "Width of the base", 0.8, 0.4, 2.2, "r"), choice("pose", "Figura", "Figure", "robe", ("robe", "Em pé, braços soltos", "Standing, arms at rest"), ("atlas", "Braços erguidos", "Arms raised"), ("term", "Sobre pilastra", "On a tapering post")), length("plinth", "Altura do pedestal", "Height of the pedestal", 0.2, 0.1, 1.2, step=0.05), STONE("limestone")],
    [box("bw", "yp + 0.002 - bs", "bw", [0, 0, 0], "body", ALL, round=0.01), box("bw * 0.9", "bs", "bw * 0.9", [0, "yp - bs", 0], "body", MID), *[on(f"pose == {k}", figure(fg, "body", q)) for k, q in enumerate(("robe", "atlas", "term"))],
     fg.lathe([[0.05, 0.965], [0.055, 0.99], [0.1, 1.05]], "body", NEAR), fg.box(0.19, 0.09, 0.19, "body", FROM_MID, (0, 0.96, 0), taper=0.6), fg.box(0.27, 0.05, 0.27, "body", ALL, (0, 1.045, 0), round=0.006), fg.box(0.3, 0.035, 0.3, "body", ALL, (0, 1.09, 0), round=0.006)],
    dict(yp="min(plinth, h * 0.35)", fh="(h - yp) / 1.125", bw="clamp(w, fh * 0.34, fh * 0.42)", bs="min(bw * 0.05, yp * 0.35)"), loose=True, over="fh * 0.05", facts=[fact("figure", "Altura da figura", "Height of the figure", "fh", "m")], anchors=[under("bw")])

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

# ------------------------------------------------------------------ dougong: every tier one jump further out, every arm let into the block below
def tiers_of(k):
    """Which tier and which jump the k-th arm across belongs to: one, three, five... up to the last jump, then as many again on every tier above."""
    return dict(low="(jumps + 1) * (jumps + 1)", up=f"{k} >= low ? 1 : 0", tt=f"up ? jumps + 1 + floor(({k} - low) / (2 * jumps + 1)) : floor(sqrt({k}))", j=f"up ? ({k} - low) % (2 * jumps + 1) - jumps : {k} - tt * tt - tt", yy="(0.57 + tt) * tr", arm_l="abs(j) == tt || abs(j) == jumps && tt == jumps + 1 ? wa * 0.66 : wa * 0.985")


hand = lambda L: [[f"-({L}) / 2 + tr * 0.52", 0], [f"({L}) / 2 - tr * 0.52", 0], [f"({L}) / 2 - tr * 0.3", "tr * 0.06"], [f"({L}) / 2 - tr * 0.12", "tr * 0.17"], [f"({L}) / 2 - tr * 0.02", "tr * 0.32"], [f"({L}) / 2", "tr * 0.46"], [f"({L}) / 2", "tr * 0.714"], [f"-({L}) / 2", "tr * 0.714"], [f"-({L}) / 2", "tr * 0.46"], [f"-({L}) / 2 + tr * 0.02", "tr * 0.32"], [f"-({L}) / 2 + tr * 0.12", "tr * 0.17"], [f"-({L}) / 2 + tr * 0.3", "tr * 0.06"]]
out_l = "2 * min(i + 1, jumps) * jump + tr * (i < jumps ? 0.62 : 0.94)"


def dou(count_, x, y, z, let, s=0.76, high=0.476, **k):
    """A bearing block: square above, drawn in below."""
    a, b = s / 2, s / 2 - high * 0.3
    return [box(f"tr * {s}", f"tr * {high}", f"tr * {s}", [x, y, z], "blocks", [1, 1], let=let, count=count_, taper=0.8, hide="top bottom", **k), prism(f"tr * {s}", [[f"tr * {q}", f"tr * {v}"] for q, v in ((-b, 0), (b, 0), (a, high * 0.42), (a, high), (-a, high), (-a, high * 0.42))], [x, y, z], "blocks", NEAR, let=let, count=count_, grain="x", **k)]


arms_n = "(tiers <= jumps + 1 ? tiers * tiers : (jumps + 1) * (jumps + 1) + (tiers - jumps - 1) * (2 * jumps + 1))"
dougong = recipe("bracket_dougong", "Bracket cluster (dougong)", M + "arms of 10 to 22 cm by 15 to 30 cm, tiers of 20 to 42 cm, jumps of 25 to 45 cm, one to five of them; a cluster on each column and one or two between", ["wa", "h", "da + (ends == 1 ? tr * 1.7 : 0)"],
    [length("w", "Largura", "Width", 1.3, 0.6, 3.6, "x"), length("d", "Balanço total", "Depth, front to back", 1.9, 0.6, 6, "z"), H(1.05, 0.6, 2.8), count("steps", "Avanços", "Jumps", 2, 1, 5), length("tier", "Altura de cada camada", "Height of each tier", 0.28, 0.22, 0.45), choice("ends", "Pontas", "Tips", "curled", ("curled", "Curvas", "Curved"), ("beak", "Bico inclinado", "Slanting beak")), WOOD("painted_azure", "Braços", "Arms"), WOOD("painted_jade", "Blocos", "Blocks", "blocks")],
    [dou(1, 0, "0", 0, {}, 1.5, 0.95), box("tr * 1.4", "tr * 0.9", "tr * 1.4", [0, 0, 0], "blocks", FAR),
     # arms across, each tier one jump wider
     prism("tr * 0.476", hand("arm_l"), [0, "yy", "j * jump"], "wood", MID, let=tiers_of("i"), count=arms_n, round="tiers > 5 ? 0 : 0.005", grain="x"), box("arm_l", "tr * 0.6", "tr * 0.476", [0, "yy + tr * 0.11", "j * jump"], "wood", FAR, let=tiers_of("i"), count=arms_n, grain="x"),
     # arms going out, let into those across at half their height
     prism("tr * 0.48", hand(out_l), [0, "(0.57 + i) * tr + 0.002", 0], "wood", MID, count="tiers", turn=[0, 90, 0], round="tiers > 5 ? 0 : 0.005", grain="x"), box("tr * 0.48", "tr * 0.6", out_l, [0, "(0.68 + i) * tr", 0], "wood", FAR, count="tiers", grain="z"),
     dou(f"3 * {arms_n}", "(i % 3 - 1) * (arm_l / 2 - tr * 0.38)", "yy + tr * 0.71", "j * jump", dict(k="floor(i / 3)", **tiers_of("k"))),
     dou("2 * jumps", 0, "(1.278 + floor(i / 2)) * tr", f"{sx} * (floor(i / 2) + 1) * jump", {}, 0.764),
     prism("tr * 0.44", [["-tr * 0.2", "tr * 0.12"], ["tr * 0.3", "-tr * 0.04"], ["tr * 1.02", "-tr * 0.42"], ["tr * 1.12", "-tr * 0.3"], ["tr * 0.62", "tr * 0.22"], ["tr * 0.3", "tr * 0.5"], ["-tr * 0.2", "tr * 0.66"]], [0, "(0.57 + i) * tr", "(i + 1) * jump + tr * 0.2"], "wood", ALL, count="ends == 1 ? jumps : 0", turn=[0, -90, 0], round=0.005, grain="x")],
    dict(jumps="min(steps, max(1, round(h / tier - 0.76) - 1))", tiers="min(jumps + 3, max(2, round(h / tier - 0.76)))", tr="h / (tiers + 0.76)", da="clamp(d, tr * (1.9 * jumps + 1.6), tr * (4 * jumps + 1.6))", wa="clamp(w, tr * 3.75, tr * 5.6)", jump="(da - tr * 1.6) / 2 / jumps"), loose=True, over="0.03", facts=[fact("reach", "Balanço da frente", "Reach to the front", "jumps * jump", "m"), fact("tiers", "Camadas", "Tiers", "tiers")])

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
cols = lambda order: times(order_column(Kit("cd", "0"), "hc", order, rich="bays < 5"), "cols ? bays + 1 : 0", f"-{half_x} + ins + (2 * {half_x} - 2 * ins) * g / bays", "0")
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
