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
        return [self.v(p[0]), self.high(p[1]), self.v(p[2])]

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
        path = [[a, 0, neg(b)] for a, b in path]
        return part("tube", m, lv, self.at(at), points=self.rows(profile), path=self.rows(path + path[:1]), **k)

    def petals(self, profile, sweep, count_, m, lv=ALL, at=(0, 0, 0), phase=0, **k):
        """Leaves cut out of a turned shape: each is a slice of it, `sweep` degrees wide, so it follows the bell and curls with it."""
        return self.lathe(profile, m, lv, at, sweep=sweep, count=count_, turn=[0, f"i * 360 / n + {phase - 90 - sweep / 2:g}", 0], **k)

    def leaf(self, spine, count_, m, lv=MID, at=(0, 0, 0), phase=0, rib=0.0, thick=0.03, **k):
        """Pointed leaves round the axis, looking outwards. `spine`: (radius, height, half its width) from foot to tip; `rib`: how far the
        edges fall back behind the middle."""
        out = []
        for (r0, y0, w0), (r1, y1, w1) in zip(spine, spine[1:]):
            for a, b in (((-1, 0), (0, 1)) if rib else ((-1, 1),)):
                q = [[a * w0, y0, r0 - rib * w0 * abs(a)], [b * w0, y0, r0 - rib * w0 * abs(b)], [b * w1, y1, r1 - rib * w1 * abs(b)], [a * w1, y1, r1 - rib * w1 * abs(a)]]
                out.append(sheet(self.v(thick), self.rows(q), self.at(at), m, lv, count=count_, turn=[0, f"i * 360 / n + {phase}", 0], **k))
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


def rod(a, b, r, m, lv=ALL, top=None, names="", **k):
    """A round bar that thins out from a to b, wherever they stand."""
    let = dict(k.pop("let", {}), **{f"d{c}{names}": f"({b[j]}) - ({a[j]})" for j, c in enumerate("xyz")})
    let[f"lg{names}"] = f"sqrt(dx{names} * dx{names} + dy{names} * dy{names} + dz{names} * dz{names})"
    return cyl(r, f"lg{names}", [f"({a[0]}) + dx{names} / 2", f"({a[1]}) + dy{names} / 2 - lg{names} / 2", f"({a[2]}) + dz{names} / 2"], m, lv, top, let=let, turn=[f"atan2(sqrt(dx{names} * dx{names} + dz{names} * dz{names}), dy{names})", f"atan2(dx{names}, dz{names})", 0], **k)


D = Kit("dm")
under = lambda x="w": anchor("under", "hand", [0, 1.1, f"{x} / 2 + 0.1"], 180)
slim = fact("ratio", "Altura em diâmetros", "Height in diameters", "h / dm")
attic = lambda r=0.5: [[r + 0.09, 0.14], *torus(r + 0.09, 0.14, 0.17)[1:], [r + 0.06, 0.34], [r + 0.02, 0.4], [r + 0.03, 0.44], *torus(r + 0.03, 0.44, 0.1, 4)[1:], [r - 0.02, 0.56]]
PLINTH = lambda w=1.36: D.box(w, 0.14, w, "body", ALL, round=0.008)

# ------------------------------------------------------------------ Egypt: the shaft is a bundle of stems, the capital the flower
yc = "h - dm * capital"
cap = Kit("dm", yc)
PALM = [[0.4, -0.02], [0.44, 0.02], [0.47, 0.4], [0.55, 0.78], [0.7, 0.99], [0.78, 0.97], [0.8, 0.88], [0.76, 0.87], [0.74, 0.92], [0.68, 0.92], [0.56, 0.72], [0.42, 0.4]]
half_bud = [[0.13, 0.0], [0.17, 0.12], [0.185, 0.3], [0.165, 0.6], [0.11, 0.86], [0.05, 0.98]]
egyptian = recipe("column_egyptian", "Egyptian column", M + "halls with shafts of 0.80 to 3.50 m across and 5 to 21 m high, 4.5 to 7 diameters; the shaft swells just above a low round base and thins out upwards; five bands tie the stems under the flower", ["dm * 1.6", "h", "dm * 1.6"],
    [W(0.95, 0.3, 3.5), H(5.4, 1.8, 21), choice("form", "Capitel", "Capital", "papyrus", ("papyrus", "Papiro aberto", "Open papyrus"), ("bud", "Papiro em botão", "Papyrus bud"), ("lotus", "Feixe de lótus", "Lotus bundle"), ("palm", "Palmeira", "Palm")), switch("bands", "Faixas pintadas", "Painted bands", True), STONE("sandstone"), PAINT("pigment_ochre", "Folhas e faixas", "Leaves and bands"), PAINT("pigment_blue", "Segunda cor", "Second colour", "paint2")],
    [D.lathe([[0.72, 0], [0.76, 0.04], [0.76, 0.16], [0.71, 0.2], [0.3, 0.2]], "body"),
     on("form != 2", [D.lathe([[0.41, 0.19], [0.465, 0.36], [0.495, 0.62], [0.5, 0.9], ["dm * 0.43", yc]], "body"),
         D.round(("prism", 0.05, [[-0.12, 0], [0.12, 0], [0.085, 0.3], [0, 0.62]]), 12, 0.408, 0.2, "paint", MID, tilt=8.5, round=0.006), D.round(("prism", 0.05, [[-0.07, 0], [0.07, 0], [0.045, 0.24], [0, 0.46]]), 12, 0.42, 0.2, "paint2", NEAR, tilt=8.5)]),
     on("form == 2", [D.plan(lobes(0.42, 8, 0.075), f"{yc} - dm * 0.19", "body", ALL, (0, 0.19, 0)), cap.lathe(half_bud, "body", MID, [f"dm * 0.3 * sin(i * 45 + 22.5)", -0.02, "dm * 0.3 * cos(i * 45 + 22.5)"], count=8), cap.cyl(0.47, 0.98, "body", FAR, top=0.36),
         cap.round(("prism", 0.03, [[-0.05, 0], [0.05, 0], [0, 0.46]]), 8, 0.487, 0.06, "paint", NEAR, phase=22.5, tilt=1), cap.round(("tube", 0.035, [[0, -0.1, 0], [0, 0.3, 0.015], [0, 0.42, 0.0]]), 8, 0.4, 0.02, "paint2", NEAR)]),
     cap.lathe([[0.43, -0.42], [0.452, -0.41], [0.452, -0.32], [0.43, -0.31], [0.43, -0.28], [0.452, -0.27], [0.452, -0.18], [0.43, -0.17], [0.43, -0.14], [0.452, -0.13], [0.452, -0.04], [0.43, -0.03]], "paint", MID, when="form != 2"), cap.ring([[0, -0.4], [0.03, -0.4], [0.03, -0.06], [0, -0.06]], poly(0.475, 16, 11.25), "paint", MID, when="form == 2"),
     on("form == 0", [cap.lathe([[0.43, -0.04], [0.445, 0.12], [0.49, 0.36], [0.575, 0.6], [0.69, 0.8], [0.775, 0.9], [0.8, 0.95], [0.78, 1.0], [0.28, 1.0]], "body"),
         cap.petals([[0.43, 0.0], [0.462, 0.12], [0.507, 0.36], [0.57, 0.545], [0.53, 0.55]], 30, 8, "paint", MID), cap.petals([[0.43, 0.0], [0.468, 0.12], [0.512, 0.36], [0.592, 0.59], [0.66, 0.715], [0.6, 0.72]], 11, 8, "paint2", NEAR, phase=22.5), cap.petals([[0.45, 0.1], [0.516, 0.36], [0.6, 0.59], [0.72, 0.8], [0.68, 0.82]], 2.5, 16, "paint", NEAR, phase=11.25), cap.box(0.62, 0.32, 0.62, "body", ALL, (0, 0.98, 0), round=0.008)]),
     on("form == 1", [cap.lathe([[0.43, -0.04], [0.52, 0.03], [0.555, 0.14], [0.56, 0.28], [0.53, 0.55], [0.48, 0.8], [0.42, 0.98], [0.25, 0.98]], "body"), cap.petals([[0.45, 0.0], [0.533, 0.03], [0.569, 0.14], [0.574, 0.28], [0.545, 0.5], [0.5, 0.5]], 20, 8, "paint", MID), cap.petals([[0.45, 0.0], [0.533, 0.03], [0.569, 0.14], [0.574, 0.28], [0.55, 0.42], [0.5, 0.42]], 9, 8, "paint2", NEAR, phase=22.5), cap.box(0.86, 0.32, 0.86, "body", ALL, (0, 0.98, 0), round=0.008)]),
     cap.box(0.72, 0.32, 0.72, "body", ALL, (0, 0.98, 0), round=0.008, when="form == 2"),
     on("form == 3", [cap.cyl(0.43, 1.0, "body", ALL, (0, -0.02, 0), top=0.5), cap.petals(PALM, 34, 9, "body", MID), cap.petals([[a + 0.022, b + 0.01] for a, b in PALM[1:7]] + [[0.7, 0.9], [0.5, 0.6]], 5, 9, "paint", NEAR), cap.lathe([[0.5, 0.6], [0.72, 0.93], [0.4, 0.93]], "body", FAR), cap.box(0.7, 0.32, 0.7, "body", ALL, (0, 0.98, 0), round=0.008)]),
     # painted registers round the shaft: how many is counted from its height
     *[Kit("dm", f"dm * 1.15 + ({yc} - dm * 1.9) * (i + {t}) / max(nb, 1)").lathe([["r0 - 0.01", 0], ["r0 + 0.004", 0], ["r0 + 0.004 - dm * 0.0012", b], ["r0 - 0.01", b]], m, MID, let=dict(r0=f"dm * (0.5 - 0.07 * ((i + {t}) / max(nb, 1)) * ({yc} - dm * 1.9) / ({yc} - dm * 0.9) - 0.07 * dm * 0.25 / ({yc} - dm * 0.9))"), count="bands && form != 2 ? nb : 0") for t, b, m in ((0, 0.1, "paint"), (0.12, 0.05, "paint2"))]],
    dict(dm="clamp(w, h / 7.5, h / 4.6)", capital="1.3", nb="max(1, round((h - dm * 3.3) / (dm * 1.1)))"), loose=True, over="dm * 0.04", facts=[slim], anchors=[under("dm * 1.5")])

# ------------------------------------------------------------------ Persia: bell base, many shallow flutes, and two bulls that carry the beam between their necks
taper_ = lambda y0, y1, r0, r1, plan, m, count_, lv=NEAR, u="dm": Kit(u, f"{y0} + ({y1} - ({y0})) * i / n").plan([[f"{u} * {a:.4f} * k", f"{u} * {b:.4f} * k"] for a, b in plan], f"({y1} - ({y0})) / n", m, lv, let=dict(k=f"{r0} - ({r0 - r1:.4f}) * pow((i + 0.5) / n, 1.5)"), count=count_)
PERSIAN = [q for a, b in zip(poly(0.49, 32), poly(0.462, 32, 5.625)) for q in (a, b)]
ram = Kit("dm", "h - dm * 1.02")


def bulls():
    """Two foreparts back to back along x. A part is written for the one that looks to +x; the other is turned half round."""
    out, s = [], "(i % 2 == 0 ? 1 : -1)"

    def put(name, *a, at=(0, 0, 0), lean=0, both=False, lv=ALL, **k):  # `lean` turns it in its own plane: positive lifts the front
        z = f"{s} * (i < 2 ? 1 : -1) * dm * {at[2]}" if both else f"{s} * dm * {at[2]}"
        out.append(getattr(ram, name)(*a, "body", lv, at=[f"{s} * dm * {at[0]}", at[1], z], turn=[0, f"{s} > 0 ? 0 : 180", f"{s} * {lean}"], count=4 if both else 2, **k))
    out.append(ram.box(1.5, 0.5, 0.6, "body", ALL, (0, 0.06, 0), round=0.16))
    put("puff", 0.62, 0.66, 0.66, at=(0.62, 0.02, 0), round=0.26, lv=MID)  # chest
    put("puff", 0.42, 0.72, 0.42, at=(0.82, 0.3, 0), lean=-24, round=0.19, lv=MID)  # neck
    put("box", 0.36, 0.72, 0.36, at=(0.82, 0.3, 0), lean=-24, lv=FAR)
    put("box", 0.42, 0.27, 0.26, at=(1.06, 0.66, 0), lean=-38, round=0.09)  # head
    put("box", 0.2, 0.19, 0.2, at=(1.2, 0.54, 0), lean=-38, round=0.07, lv=MID)  # muzzle
    put("ball", 0.032, at=(1.06, 0.84, 0.125), both=True, lv=NEAR)  # eyes
    put("tube", 0.036, [[0, 0, 0], [0.02, 0.06, 0], [0.09, 0.13, 0], [0.13, 0.12, 0]], at=(0.94, 0.88, 0.09), both=True, lv=MID)  # horns
    put("box", 0.05, 0.15, 0.09, at=(0.9, 0.78, 0.19), lean=30, both=True, round=0.02, lv=MID)  # ears
    put("box", 0.56, 0.2, 0.17, at=(0.6, 0.02, 0.3), lean=14, both=True, round=0.06)  # folded foreleg, its hoof under the chest
    put("box", 0.44, 0.12, 0.13, at=(0.66, -0.0, 0.33), both=True, round=0.045)
    out.append(ram.box(0.09, 0.1, 0.44, "body", NEAR, [f"{s} * dm * (0.64 + 0.055 * floor(i / 2))", f"dm * (0.98 - 0.13 * floor(i / 2)) - dm * 0.08", 0], round=0.03, count=10, turn=[0, 0, f"{s} * -24"]))  # curls down the mane
    return out


scroll = lambda y, r: [ram.up(y).cyl(r, 0.8, "body", MID, [f"{sx} * dm * (0.4 - {r} + 0.02)", -0.4, f"{sz} * 0"], count=2, turn=[90, 0, 0]), ram.up(y).cyl(r, 0.8, "body", MID, [0, -0.4, f"{sx} * dm * (0.4 - {r} + 0.02)"], count=2, turn=[90, 90, 0])]
eyes = lambda y, r: ram.up(y).cyl(r * 0.36, 0.86, "body", NEAR, [f"i < 2 ? {sx} * dm * (0.42 - {r}) : 0", -0.43, f"i < 2 ? 0 : {sx} * dm * (0.42 - {r})"], count=4, turn=[90, "i < 2 ? 0 : 90", 0])
persian = recipe("column_persian", "Persian column with bulls", M + "shafts of 0.90 to 1.60 m across and 6 to 20 m high, 9 to 13 diameters, 32 to 48 shallow flutes, a bell-shaped base; the double bull is about 2.2 diameters long and the beam lies on its back", ["dm * 2.62", "h", "dm * 1.72"],
    [W(0.8, 0.25, 1.7), H(7.4, 2.4, 20), choice("cap", "Capitel", "Capital", "short", ("short", "Só os touros", "The bulls alone"), ("full", "Completo, com volutas", "Full, with scrolls")), choice("foot", "Base", "Base", "bell", ("bell", "Sino", "Bell"), ("steps", "Quadrada em degraus", "Square and stepped")), switch("flutes", "Caneluras", "Flutes", True), STONE("limestone_grey"), PAINT("limestone", "Pétalas e selas", "Petals and saddle")],
    [on("foot == 0", [D.lathe([[0.82, 0], [0.86, 0.05], [0.86, 0.12], [0.8, 0.24], [0.69, 0.46], [0.63, 0.62]], "body"), D.petals([[0.8, 0.1], [0.882, 0.12], [0.822, 0.25], [0.712, 0.47], [0.655, 0.58], [0.6, 0.58]], 15, 16, "paint", NEAR), D.lathe([[0.6, 0.62], *torus(0.58, 0.62, 0.16)], "body", MID)]),
     on("foot == 1", [D.box(1.7, 0.24, 1.7, "body", ALL, round=0.01), D.box(1.4, 0.26, 1.4, "body", ALL, (0, 0.23, 0), round=0.01), D.lathe([[0.5, 0.48], *torus(0.54, 0.48, 0.28)], "body", ALL)]),
     D.lathe([[0.54, 0.76], [0.485, 0.84], ["dm * 0.485", "dm * 0.84 + 0.001"], ["dm * 0.43", yc]], "body", ALL, when="!flutes"), D.lathe([[0.54, 0.76], [0.485, 0.84], [0.3, 0.84]], "body", ALL, when="flutes"),
     on("flutes", [taper_("dm * 0.83", yc, 1, 0.88, PERSIAN, "body", "max(3, min(6, round(sh / (dm * 2))))"), D.cyl(0.475, f"{yc} - dm * 0.83", "body", FROM_MID, (0, 0.83, 0), top=0.42)]),
     cap.lathe([[0.42, -0.05], [0.47, -0.04], [0.47, 0.03], [0.42, 0.05], [0.42, 0.06]], "body", MID),
     on("cap == 1", [cap.lathe([[0.42, 0.02], [0.6, 0.02], [0.62, 0.08], [0.56, 0.3], [0.47, 0.52], [0.4, 0.56]], "body"), cap.petals([[0.55, 0.0], [0.635, 0.05], [0.64, 0.1], [0.58, 0.3], [0.5, 0.48], [0.4, 0.5]], 22, 12, "paint", MID), cap.lathe([[0.38, 0.56], [0.42, 0.62], [0.43, 0.8], [0.5, 1.0], [0.58, 1.1], [0.57, 1.16], [0.3, 1.16]], "body"), cap.petals([[0.42, 0.6], [0.45, 0.8], [0.52, 0.99], [0.61, 1.09], [0.5, 1.09]], 16, 12, "paint", NEAR, phase=15),
         cap.box(0.6, 1.36, 0.6, "body", ALL, (0, 1.14, 0), round=0.01), [cap.box(0.09, 1.3, 0.66, "body", NEAR, (f"(i - 1) * dm * 0.2", 1.17, 0), round=0.02, count=3), cap.box(0.66, 1.3, 0.09, "body", NEAR, (0, 1.17, f"(i - 1) * dm * 0.2"), round=0.02, count=3)], scroll(-0.17, 0.155), scroll(-0.5, 0.155), scroll(-0.93, 0.155), scroll(-1.26, 0.155), eyes(-0.17, 0.155), eyes(-0.5, 0.155), eyes(-0.93, 0.155), eyes(-1.26, 0.155)]),
     on("cap == 0", [cap.lathe([[0.42, 0.04], [0.46, 0.1], [0.56, 0.24], [0.62, 0.32], [0.6, 0.36], [0.3, 0.36]], "body"), cap.round(("ball", 0.12), 12, 0.5, 0.26, "paint", NEAR)]),
     bulls(), ram.box(0.5, 0.06, 0.64, "paint", MID, (0, 0.53, 0), round=0.02), ram.box(0.44, 0.5, 0.36, "body", ALL, (0, 0.53, 0), round=0.01)],
    dict(dm="clamp(w, h / 13, h / 8)", capital="cap == 1 ? 3.52 : 1.36", sh="h - dm * (capital + 0.83)"), loose=True, over="dm * 0.05", facts=[slim], anchors=[under("dm * 1.7")])

# ------------------------------------------------------------------ India: turned like wood on a lathe, or cut square, octagon, square again; always the cross of brackets above
top_ = Kit("dm", "h - dm * 0.52")
arm = [[-0.42, 0], [0.42, 0], [0.5, 0.02], [0.56, 0.12], [0.7, 0.13], [0.86, 0.14], [0.97, 0.22], [1.0, 0.32], [1.0, 0.52], [-1.0, 0.52], [-1.0, 0.32], [-0.97, 0.22], [-0.86, 0.14], [-0.7, 0.13], [-0.56, 0.12], [-0.5, 0.02]]
brackets = [top_.prism(0.5, arm, "body", ALL, count=2, turn=[0, "i * 90", 0], round=0.012), top_.cyl(0.085, 0.54, "body", MID, [f"i < 2 ? {sx} * dm * 0.86 : 0", -0.05, f"i < 2 ? 0 : {sx} * dm * 0.86"], count=4, turn=[90, "i < 2 ? 0 : 90", 0], round=0.012), top_.box(0.62, 0.52, 0.62, "body", ALL, round=0.01),
            top_.round(("prism", 0.05, [[-0.13, 0.0], [0.0, -0.11], [0.13, 0.0], [0.13, 0.2], [-0.13, 0.2]]), 4, 1.0, 0.28, "body", NEAR, round=0.01)]
unit = Kit("dm", "y1 + (y2 - y1) * i / n")
octa = lambda r: poly(r / math.cos(math.radians(22.5)), 8, 22.5)
flower = lambda y, z, r=0.2, m="body": [Kit("dm", y).round(("cyl", r, 0.05), 4, z, f"-dm * 0.025", m, MID, tilt=90, round=0.012), Kit("dm", y).round(("cyl", r * 0.35, 0.09), 4, z, f"-dm * 0.045", m, NEAR, tilt=90, round=0.012)]
indian = recipe("column_indian", "Indian temple column", M + "pillars of 0.35 to 1.00 m across and 2.4 to 7 m high, 4.5 to 8 diameters, on a square block, with a round or square plate and a cross of four brackets as wide as twice the shaft", ["dm * 2.06", "h", "dm * 2.06"],
    [W(0.55, 0.2, 1.4), H(3.4, 1.3, 9), choice("form", "Fuste", "Shaft", "turned", ("turned", "Torneado", "Turned"), ("blocks", "Quadrado e oitavado", "Square and octagon"), ("vase", "Vaso transbordante", "Overflowing vase")), switch("beads", "Colares de contas", "Strings of beads", True), STONE("schist_dark")],
    [D.box(1.16, 0.12, 1.16, "body", ALL, round=0.008), D.box(1.0, 0.86, 1.0, "body", ALL, (0, 0.11, 0), round=0.012), flower("dm * 0.54", 0.505, 0.26),
     brackets, top_.box(1.24, 0.12, 1.24, "body", ALL, (0, -0.11, 0), round=0.01), top_.lathe([[0.4, -0.52], [0.44, -0.5], [0.5, -0.4], [0.76, -0.27], [0.8, -0.22], [0.8, -0.16], [0.74, -0.1], [0.3, -0.1]], "body"),
     on("form == 0", [D.lathe([[0.5, 0.96], [0.53, 1.0], [0.53, 1.07], [0.42, 1.12], [0.4, 1.2], [0.47, 1.26], [0.47, 1.31], [0.36, 1.36], [0.36, 1.4]], "body"), D.cyl(0.42, "y2 - dm * 0.95", "body", FAR, (0, 0.95, 0)),
         unit.lathe([["dm * 0.38", 0], ["dm * 0.36", "u1 * 0.06"], ["dm * 0.4", "u1 * 0.3"], ["dm * 0.45", "u1 * 0.52"], ["dm * 0.455", "u1 * 0.6"], ["dm * 0.36", "u1 * 0.68"], ["dm * 0.35", "u1 * 0.76"], ["dm * 0.42", "u1 * 0.84"], ["dm * 0.42", "u1 * 0.94"], ["dm * 0.38", "u1"]], "body", MID, count="units"),
         top_.lathe([[0.36, -1.12], [0.34, -1.08], [0.44, -0.98], [0.5, -0.84], [0.49, -0.74], [0.4, -0.62], [0.36, -0.58], [0.44, -0.54], [0.44, -0.48]], "body", MID)]),
     on("form == 1", [D.plan(octa(0.44), "y2 - dm * 0.95 + dm * 0.6", "body", ALL, (0, 0.95, 0)), Kit("dm", "y1 + (y2 - y1) * (i + 0.5) / n - dm * 0.34").box(0.94, 0.68, 0.94, "body", ALL, count="blocks", round=0.012), [Kit("dm", "y1 + (y2 - y1) * (floor(i / 4) + 0.5) / blocks").cyl(r, d, "body", lv, [f"dm * 0.475 * sin(i * 90)", -d / 2, f"dm * 0.475 * cos(i * 90)"], count="blocks * 4", turn=[90, "i * 90", 0], round=0.012) for r, d, lv in ((0.25, 0.05, MID), (0.09, 0.1, NEAR))],
         D.ring([[0, 0], [0.05, 0.02], [0.05, 0.08], [0, 0.1]], octa(0.44), "body", MID, (0, 1.0, 0)), top_.ring([[0, 0], [0.05, 0.02], [0.05, 0.08], [0, 0.1]], octa(0.44), "body", MID, (0, -0.68, 0))]),
     on("form == 2", [D.lathe([[0.3, 0.97], [0.36, 1.0], [0.36, 1.05], [0.3, 1.09], [0.46, 1.2], [0.52, 1.34], [0.5, 1.48], [0.38, 1.6], [0.36, 1.66], [0.46, 1.72], [0.46, 1.78], [0.3, 1.78]], "body"), D.petals([[0.42, 1.74], [0.52, 1.8], [0.6, 1.76], [0.64, 1.62], [0.6, 1.46], [0.53, 1.38], [0.5, 1.42], [0.55, 1.5], [0.57, 1.62], [0.53, 1.7]], 30, 4, "body", MID, phase=45), D.petals([[0.42, 1.74], [0.5, 1.8], [0.56, 1.74], [0.57, 1.62], [0.53, 1.62], [0.5, 1.7]], 26, 4, "body", MID),
         D.plan([[a, b] for a, b in poly(0.5, 16, 11.25)], "y2 - dm * 1.7", "body", ALL, (0, 1.75, 0)), D.plan(square(0.39), 0.5, "body", ALL, (0, 1.78, 0)), D.ring([[0, 0], [0.045, 0.02], [0.045, 0.1], [0, 0.12]], poly(0.5, 16, 11.25), "body", MID, (0, 2.3, 0)),
         top_.lathe([[0.44, -1.16], [0.5, -1.12], [0.5, -1.06], [0.38, -1.02], [0.5, -0.9], [0.55, -0.76], [0.5, -0.62], [0.4, -0.54], [0.4, -0.48]], "body", MID), top_.petals([[0.42, -0.5], [0.56, -0.48], [0.64, -0.58], [0.66, -0.72], [0.61, -0.84], [0.58, -0.8], [0.6, -0.68], [0.54, -0.58]], 30, 4, "body", MID, phase=45)]),
     D.round(("ball", 0.035), "beads ? 24 : 0", "dm * (form == 0 ? 0.42 : form == 1 ? 0.48 : 0.5)", "form == 0 ? dm * 1.165 : form == 1 ? dm * 1.05 : dm * 2.36", "body", NEAR), top_.round(("ball", 0.032), "beads ? 28 : 0", 0.79, -0.19, "body", NEAR)],
    dict(dm="clamp(w, h / 8.5, h / 5)", y1="dm * 1.38", y2="h - dm * (form == 0 ? 1.62 : 1.1)", units="max(1, round((y2 - y1) / (dm * 0.62)))", u1="(y2 - y1) / units", blocks="max(1, round((y2 - y1) / (dm * 2)))"), loose=True, over="dm * 0.05", facts=[slim], anchors=[under("dm * 1.2")])

# ------------------------------------------------------------------ East Asia: a trunk of timber that never touches the ground, set on a stone
ys = "(foot == 0 ? dm * 0.42 : foot == 1 ? dm * 0.4 : dm * 0.2)"
head_ = Kit("dm", "h - dm * (head == 2 ? 1.02 : head == 1 ? 0.62 : 0)")
queti = [[0, 0.42], [0, 0.0], [0.62, 0.0], [0.66, -0.1, 0, 0.03], [0.86, -0.02], [0.98, 0.08, 0, 0.03], [1.16, 0.16], [1.36, 0.26], [1.42, 0.42]]
asian = recipe("column_asian", "Timber column on a stone base", M + "round timber of 0.24 to 1.06 m across, 7 to 12 diameters high and rounded in at the head, on a stone of about twice its diameter that keeps the wood 15 to 40 cm off the ground", ["dm * bw", "h", "dm * bw"],
    [W(0.36, 0.14, 1.1), H(3.4, 1.4, 13), choice("foot", "Pedra da base", "Base stone", "drum", ("drum", "Tambor", "Drum"), ("lotus", "Lótus", "Lotus"), ("flat_", "Laje quadrada", "Square slab")), choice("head", "Topo", "Head", "plain", ("plain", "Simples", "Plain"), ("block", "Com bloco", "With a block"), ("arms", "Com braços entalhados", "With carved arms")), switch("band", "Faixa pintada", "Painted band", True), WOOD("lacquer_vermilion"), stuff("base", "Pedra", "Stone", "granite_grey", "stone rock"), WOOD("painted_jade", "Faixa e braços", "Band and arms", "second", "band || head == 2"), stuff("metal", "Metal", "Metal", "brass", "metal paint")],
    [D.box(1.8, 0.1, 1.8, "base", ALL, when="foot < 2", round=0.01), on("foot == 0", [D.lathe([[0.62, 0.09], [0.64, 0.12], [0.76, 0.2], [0.78, 0.27], [0.75, 0.34], [0.66, 0.4], [0.62, 0.42], [0.3, 0.42]], "base"), D.round(("ball", 0.03), 24, 0.68, "i % 2 == 0 ? dm * 0.15 : dm * 0.39", "base", NEAR)]),
     on("foot == 1", [D.lathe([[0.86, 0.09], [0.88, 0.13], [0.8, 0.24], [0.66, 0.32], [0.66, 0.36], [0.62, 0.4], [0.3, 0.4]], "base"), D.petals([[0.8, 0.1], [0.9, 0.11], [0.915, 0.15], [0.84, 0.25], [0.7, 0.32], [0.62, 0.32]], 24, 12, "base", MID), D.petals([[0.8, 0.1], [0.88, 0.11], [0.9, 0.14], [0.82, 0.25], [0.68, 0.335], [0.62, 0.33]], 8, 12, "base", NEAR, phase=15)]),
     on("foot == 2", [D.box(1.8, 0.12, 1.8, "base", ALL, round=0.03), D.lathe([[0.68, 0.11], [0.68, 0.15], [0.62, 0.2], [0.3, 0.2]], "base")]),
     lathe([["dm * 0.47", ys], ["dm * 0.5", f"{ys} + dm * 0.1"], ["dm * 0.5", "yt * 0.62"], ["dm * 0.485", "yt * 0.82"], ["dm * 0.455", "yt - dm * 0.22"], ["dm * 0.42", "yt - dm * 0.06"], ["dm * 0.38", "yt"], [0, "yt"]], [0, 0, 0], "wood", ALL, grain="y"),
     Kit("dm", ys).lathe([[0.48, 0.02], [0.515, 0.02], [0.515, 0.2], [0.48, 0.2]], "metal", MID), Kit("dm", ys).round(("ball", 0.022), 12, 0.512, 0.11, "metal", NEAR),
     on("band", [Kit("dm", "yt - dm * 1.0").lathe([["dm * 0.455", 0], ["dm * 0.489", 0], ["dm * 0.462", "dm * 0.72"], ["dm * 0.44", "dm * 0.72"]], "second", ALL, grain="y"), *[Kit("dm", f"yt - dm * {1.0 - y}").lathe([[r - 0.04, 0], [r, 0], [r - 0.002, 0.05], [r - 0.04, 0.05]], "metal", MID) for y, r in ((0.02, 0.499), (0.66, 0.474))], Kit("dm", "yt - dm * 0.93").round(("prism", 0.03, [[-0.085, 0.0], [0.085, 0.0], [0.085, 0.24], [0, 0.4], [-0.085, 0.24]]), 8, 0.475, 0, "metal", NEAR, tilt=-2), Kit("dm", "yt - dm * 0.93").round(("prism", 0.03, [[-0.055, 0.03], [0.055, 0.03], [0.055, 0.22], [0, 0.33], [-0.055, 0.22]]), 8, 0.482, 0, "wood", NEAR, tilt=-2)]),
     on("head > 0", [head_.box(1.06, 0.26, 1.06, "wood", ALL, taper=0.72), head_.box(1.06, 0.36, 1.06, "wood", ALL, (0, 0.258, 0), round=0.008)]),
     on("head == 2", [head_.prism(0.3, [[a, b + 0.6, *q] for a, b, *q in queti], "second", ALL, turn=[0, "i * 90", 0], count=4, round=0.012), head_.prism(0.32, [[0.0, 0.94], [1.36, 0.94], [1.36, 0.995], [0.0, 0.995]], "metal", NEAR, turn=[0, "i * 90", 0], count=4), head_.box(0.34, 0.44, 0.34, "second", ALL, (0, 0.58, 0))])],
    dict(dm="clamp(w, h / 13, h / 6)", bw="head == 2 ? 2.9 : 1.9", yt="h - dm * (head == 2 ? 1.02 : head == 1 ? 0.62 : 0)"), loose=True, over="dm * 0.05", facts=[slim, fact("clear", "Madeira acima do chão", "Timber above the ground", ys, "m")], anchors=[under("dm * 1.7")])


if __name__ == "__main__":
    save(egyptian, persian, indian, asian)
