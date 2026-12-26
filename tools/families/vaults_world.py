"""build.roofs: vaults and domes seen from below and from inside. Each was drawn from the photographs in sheets/work/refs. Usage: python3 tools/make.py vaults_world.py
Webs are `shell`s: their points lie on the underside, and ribs, arches, bosses and tiles take their places from the same formulas.
Bays repeat: (nx, nz) of them between grid lines; the copy `i` of a part finds its bay by itself."""
import copy
import math

from lib import *

M = "Usual sizes: "
num = lambda v: f"{v:.5f}".rstrip("0").rstrip(".") if abs(v) > 5e-6 else "0"
on = lambda c, parts: [{**p, "when": f"({p['when']}) && ({c})" if "when" in p else c} for p in flat_list(parts)]
WEB = lambda d, pt="Panos da abóbada", en="Webs of the vault", id="web", when=None: stuff(id, pt, en, d, "plaster wall masonry stone", when)
STONE = lambda d, pt="Pedra", en="Stone", id="stone", when=None: stuff(id, pt, en, d, "stone masonry wall", when)
sin, cos = lambda d: math.sin(math.radians(d)), lambda d: math.cos(math.radians(d))


def times(a, k):
    """A formula so many times over, without idle signs."""
    return "0" if abs(k) < 1e-9 else a if abs(k - 1) < 1e-9 else f"{num(k)} * {a}"


def ring(ax, ay, bx, by, a0, a1, steps):
    """A piece of an elliptic ring between the half axes (ax, ay) outside and (bx, by) inside, from the angle a0 to a1 (formulas): anticlockwise, its edges bowed."""
    out = []
    for x, y, way in ((ax, ay, 1), (bx, by, -1)):
        for k in range(steps + 1) if way > 0 else range(steps, -1, -1):
            a = f"({a0} + {num(k / steps)} * ({a1} - ({a0})))"
            out.append([f"{x} * cos({a})", f"{y} * sin({a})"])
    return out


# ------------------------------------------------------------------ groin vault: two barrels that cross in every bay
A5 = [0, 22.5, 45, 67.5, 90]


def web(levels, **k):
    """The eight half webs of every bay. Written for the side +z (or +x); the other side is the same turned half round."""
    out = []
    for face in (0, 1):
        a, b, w = ("hx", "hz", 0) if face == 0 else ("hz", "hx", 90)  # face 1 is face 0 turned by a quarter: x becomes -z, z becomes x
        for half in (1, -1):
            net = []
            for t in (0, 0.5, 1):
                line = []
                for d in A5:
                    s = sin(d)
                    v = 1 - t * (1 - s)
                    y = f"spring + {times('ri', cos(d))}" + (f" + {times('dome', 1 - v * v)}" if v < 0.99999 else "")
                    line.append([times(a, half * s) if s or t == 1 else num(-0.004 * half), y, times(b, v)])  # at the crown the two halves lap by a hair
                net += line[::-1] if half > 0 else line  # seen from below, with the row's next one nearer the middle: from the right to the left
            out.append(shell(5, net, "tw", ["-gx + px * (b % nx + 0.5)", 0, "-gz + pz * (floor(b / nx) + 0.5)"], "web", levels, let=dict(b="floor(i / 2)"), count="2 * nx * nz", turn=[0, f"{w} + 180 * (i % 2)", 0], grain="y", hide="top left right", **k))
    return out


def spandrel(h, many, turn, at, less, levels, angles):
    """The wall between two arches on the outside, over each column; at a corner it goes on to the edge. Its edges lie within the thickness of arch or web."""
    side = [(num(1 - cos(a)), num(sin(a))) for a in angles]
    end, o = f"(arches < 2 ? (as_ - {less}) / 2 : 0.02)", "(arches < 2 ? 0.008 : 0.55 * tw)"
    x, y = lambda c: f"{h} * {c} - {o} * (1 - {c})", lambda q: f"(ri + {o}) * {q}"
    last = len(side) - 1
    left = [[f"k > 0 ? -1 * ({x(c)}) : -({end})", y(q) if n < last else f"k > 0 ? {y(q)} : 0.003"] for n, (c, q) in enumerate(side)]
    right = [[f"k < {many} ? {x(c)} : {end}", y(q) if n < last else f"k < {many} ? {y(q)} : 0.003"] for n, (c, q) in enumerate(side)]
    return prism(f"arches < 2 ? as_ - {less} : 0.12", left + [[0, 0.002]] + right[::-1], at, "web", levels, let=dict(k="floor(i / 2)"), count=f"2 * ({many} + 1)", turn=[0, turn, 0])


def lamps(at, top, count, let, when):
    """A shallow bronze bowl on a rod that throws its light up on the vault."""
    x, y, z = at
    return on(when, [
        tube(0.008, [[0, f"{y} + 0.05", 0], [0, top, 0]], [x, 0, z], "iron_black", NEAR, let=let, count=count), cyl(0.05, 0.03, [x, f"{top} - 0.03", z], "iron_black", NEAR, let=let, count=count),
        lathe([[0, 0], [0.12, 0.022], [0.2, 0.075], [0.235, 0.14, 0.006], [0.225, 0.14], [0.19, 0.085], [0.11, 0.035], [0, 0.014]], [x, y, z], "iron_black", NEAR, let=let, count=count), cyl(0.1, 0.13, [x, y, z], "iron_black", [1, 1], top=0.235, let=let, count=count),
        lathe([[0.004, 0.02], [0.14, 0.07], [0.16, 0.12, 0.02], [0.004, 0.14]], [x, y, z], "bulb_warm", NEAR, let=let, count=count)])


def arch(along, levels, width, d_out, d_in, m, steps, out=1, **k):
    """The arches of the grid that span x (`along` = "x") or z, each one ring. `out`: its inner edge so much farther out, for the chords of a coarse one would show under its stones."""
    h, p, a, b, turn = ("hx", "px", "nx", "nz", 0) if along == "x" else ("hz", "pz", "nz", "nx", 90)
    c = dict(g=f"i % {a}", l=f"floor(i / {a})")
    at = [f"-gx + px * (g + 0.5)", "spring", "-gz + pz * l"] if along == "x" else ["-gx + px * l", "spring", "-gz + pz * (g + 0.5)"]
    return prism(width, ring(f"({h} + {d_out})", f"(ri + {d_out})", f"{num(out)} * ({h} - {d_in})", f"{num(out)} * (ri - {d_in})", "0", "180", steps), at, m, levels, let=c, count=f"{a} * ({b} + 1)", turn=[0, turn, 0], **k)


def voussoirs(along, m, levels, width, proud, share, **k):
    """The same arches stone by stone, an odd number of them."""
    h, a, b, turn, ns = ("hx", "nx", "nz", 0, "sx") if along == "x" else ("hz", "nz", "nx", 90, "sz")
    let = dict(s=f"i % {ns}" if share == 1 else f"2 * (i % {share}) + 1", q=f"floor(i / {ns if share == 1 else share})", g=f"q % {a}", l=f"floor(q / {a})", a0=f"180 * s / {ns} + gap", a1=f"180 * (s + 1) / {ns} - gap", am="(a0 + a1) / 2", e="1 - cos((a1 - a0) / 2)")
    ox, oy, ix, iy = f"({h} + 0.03 + {proud})", f"(ri + 0.03 + {proud})", f"({h} - ad - {proud})", f"(ri - ad - {proud})"
    bow = lambda x, y: f"e * sqrt(pow({x} * abs(cos(am)), 2) + pow({y} * sin(am), 2))"
    pts = [[f"{ox} * cos(a0)", f"{oy} * sin(a0)", 0, bow(ox, oy)], [f"{ox} * cos(a1)", f"{oy} * sin(a1)"], [f"{ix} * cos(a1)", f"{iy} * sin(a1)", 0, f"-({bow(ix, iy)})"], [f"{ix} * cos(a0)", f"{iy} * sin(a0)"]]
    at = ["-gx + px * (g + 0.5)", "spring", "-gz + pz * l"] if along == "x" else ["-gx + px * l", "spring", "-gz + pz * (g + 0.5)"]
    return prism(f"{width} + 2 * {proud}", pts, at, m, levels, let=let, turn=[0, turn, 0], **k)


def comb(along, m, levels, width, **k):
    """The stones of the second kind of a whole arch in one part, eight of them, joined by a hair along its back: for halls with very many arches."""
    h, a, b, turn = ("hx", "nx", "nz", 0) if along == "x" else ("hz", "nz", "nx", 90)
    p = lambda j, q: [f"({h} {q}) * {num(cos(180 * j / 17))}", f"(ri {q}) * {num(sin(180 * j / 17))}"]
    pts = [p(j * 17 / 10, "+ 0.05") for j in range(11)] + [p(j, "- ad - 0.003" if s % 2 else "+ 0.02") for s in range(16, -1, -1) for j in (s + 1, s)]
    at = ["-gx + px * (g + 0.5)", "spring", "-gz + pz * l"] if along == "x" else ["-gx + px * l", "spring", "-gz + pz * (g + 0.5)"]
    return prism(f"{width} + 0.005", pts, at, m, levels, let=dict(g=f"i % {a}", l=f"floor(i / {a})"), turn=[0, turn, 0], **k)


def cushion(at, a, rn, h, m, count, let, when):
    """A cube capital: a cube whose lower part is rounded off into the round of the neck, with a half disc cut in relief on each face."""
    # its plan at a height is a circle held within the square: r = min(rho, a / cos)
    net = []
    for t in (0, 0.24, 0.5, 1):
        rho = f"({rn} + ({a} * 1.4142 - {rn}) * {num(math.sqrt(1 - (1 - t) ** 2))})"
        for d in (-45, -22.5, 0, 22.5, 45):
            r = f"min({rho}, {a} / {num(cos(d))})" if t else rn
            net.append([f"{r} * {num(sin(d))}" if d else "0", times(h, t), f"{r} * {num(cos(d))}"])
    disc = lambda r, y: [[f"-{r}", y], *[[f"-{r} * {num(cos(k * 22.5))}", f"{y} - {r} * {num(sin(k * 22.5))}"] for k in range(1, 8)], [r, y]]
    side = {**let, "o": "i % 4 * 90"}
    out = [shell(5, net, 0.02, at, m, NEAR, let=side, count=f"4 * ({count})", turn=[0, "o", 0], steps=2, hide="back left right top bottom", when=when)]
    for r, z in ((0.88, 0.018),):
        out.append(prism(0.05, disc(f"({a} * {num(r)})", f"({h} - {a} * {num(0.04)})"), [f"{at[0]} + ({a} + {z} - 0.025) * sin(o)", at[1], f"{at[2]} + ({a} + {z} - 0.025) * cos(o)"], m, NEAR, let=side, count=f"4 * ({count})", turn=[0, "o", 0], when=f"{when} && nx * nz < 13"))
    return out


def column_grid():
    """Columns with cube capitals, or square piers, under every crossing of the grid."""
    n = "(nx + 1) * (nz + 1)"
    let = lambda per=1: dict(k=f"floor(i / {per})", cx="-gx + px * (k % (nx + 1))", cz="-gz + pz * floor(k / (nx + 1))")
    at = lambda y: ["cx", y, "cz"]
    col, pier = "stand == 0", "stand == 1"
    parts = [
        box("2 * ab", "0.42 * ab0", "2 * ab", at("spring - 0.42 * ab0"), "stone", MID, let=let(), count=n, round=0.012, when="stand < 2"),
        box("2 * ab - 0.36 * ab0", "0.3 * ab0", "2 * ab - 0.36 * ab0", at("spring - 0.72 * ab0"), "stone", NEAR, let=let(), count=n, round=0.02, hide="top", when="stand < 2"),
        # column
        cushion(at("spring - 0.72 * ab0 - ch"), "ca", "rc * 1.04", "ch", "stone", n, let(4), col),
        box("2 * ca", "ch + 0.32 * ab0", "2 * ca", at("spring - 0.72 * ab0 - ch"), "stone", FROM_MID, let=let(), count=n, taper=0.72, when=col),
        skin([[0, "k0", 0], [0, "k0 + 0.25 * rc", 0], [0, "k0 + 0.5 * rc", 0]], [["1.03 * rc", "1.03 * rc"], ["1.2 * rc", "1.2 * rc"], ["1.03 * rc", "1.03 * rc"]], at("0"), "stone", NEAR, let={**let(), "k0": "spring - 0.72 * ab0 - ch - 0.36 * rc"}, count=n, steps=2, around=14, hide="top bottom", when=col),
        skin([[0, "1.3 * rc", 0], [0, "spring - 0.72 * ab0 - ch + 0.1 * rc", 0]], [["1.04 * rc", "1.04 * rc"], ["rc", "rc"]], at("0"), "shaft", ALL, let=let(), count=n, steps=1, around=20, hide="top bottom", when=col),
        skin([[0, f"{y} * rc", 0] for y in (0.62, 0.84, 1.06, 1.27, 1.42)], [[f"{r} * rc", f"{r} * rc"] for r in (1.36, 1.5, 1.2, 1.26, 1.02)], at("0"), "stone", NEAR, let=let(), count=n, steps=2, around=14, hide="top bottom", when=col),
        skin([[0, "0.62 * rc", 0], [0, "1.42 * rc", 0]], [["1.5 * rc", "1.5 * rc"], ["1.05 * rc", "1.05 * rc"]], at("0"), "stone", [1, 1], let=let(), count=n, steps=1, around=16, hide="top bottom", when=col),
        box("3.1 * rc", "0.34 * rc", "3.1 * rc", at("0.32 * rc"), "stone", MID, let=let(), count=n, when=col), box("3.7 * rc", "0.34 * rc", "3.7 * rc", at("0"), "stone", MID, let=let(), count=n, round=0.012, when=col),
        # pier
        box("aw + 0.04", "0.3 * ab0", "aw + 0.04", at("spring - 0.72 * ab0"), "stone", [1, 1], let=let(), count=n, when=pier),
        box("aw", "spring - 0.6 * ab0", "aw", at("0"), "shaft", ALL, let=let(), count=n, round=0.012, hide="top bottom", when=pier), box("aw + 0.16", 0.34, "aw + 0.16", at("0"), "stone", MID, let=let(), count=n, round=0.02, when=pier), box("aw + 0.07", 0.42, "aw + 0.07", at("0"), "stone", MID, let=let(), count=n, round=0.02, when=pier)]
    return parts


groin_let = dict(
    aw="stand < 2 ? max(band, 0.042 * h) : band",  # tall columns are never thin as sticks, and the arches are as broad as they
    # columns or piers stand at the crossings; the box ends at the edge of what is broadest there
    ab0="stand < 2 ? aw * 0.5 : 0.001", ab="aw * (stand == 0 ? 0.8 : 0.66)", edge="stand == 0 ? max(ab, 0.95 * aw) : stand == 1 ? max(ab, aw / 2 + 0.08) : aw / 2",
    gx="w / 2 - edge", gz="d / 2 - edge", big="max(bay, sqrt(4 * gx * gz / 18))", nx="max(1, round(2 * gx / big))", nz="max(1, round(2 * gz / big))", px="2 * gx / nx", pz="2 * gz / nz", hx="px / 2", hz="pz / 2",
    ri="tall * max(hx, hz)", dome="0.05 * ri", tw=0.14, ad="0.46 * aw", low="ri + dome + tw", spring="stand == 2 ? 0 : max(h - low, 1.3 + aw)", rc="0.44 * aw", ca="0.66 * aw", ch="1.15 * aw",
    sx="2 * round(min(8, 0.785 * (hx + ri) / 0.38)) + 1", sz="2 * round(min(8, 0.785 * (hz + ri) / 0.38)) + 1", gap="0.12", many="nx * (nz + 1) * sx + nz * (nx + 1) * sz > 450 ? 1 : 0", as_="aw - 0.012",
    thin="arches < 2 ? 0 : 0.062", ly="spring + 0.25 * ri", ft="1 - sqrt(1 - pow(0.77 - 0.06 / ri, 2))", fx="hx * ft - 0.35 * tw", fz="hz * ft - 0.35 * tw")
WHEN_ARCH = "arches < 2"
OTHER = "lamp && (i % nx + floor(i / nx) + (nx * nz > 1 ? 1 : 0)) % 2 == 0"  # a lamp in every other bay: light from the side shows the creases of its neighbours
vault_groin = recipe("vault_groin", "Groin vault", M + "crypts and aisles with bays of 2.5 to 5 m, halls and churches of 6 to 12 m; arches of 35 to 80 cm between the bays, webs of 12 to 30 cm; columns of 2 to 3 m in a crypt",
    ["w", "stand == 2 ? low : spring + low", "d"],
    [length("w", "Largura", "Width", 7, 3, 24, "x"), length("d", "Comprimento", "Length", 7, 3, 36, "z"), length("h", "Altura", "Height", 4.3, 3, 14, "y", when="stand < 2"), length("bay", "Tamanho de cada tramo", "Size of each bay", 3.1, 2.4, 9, step=0.05), ratio("tall", "Curva (1 = meio círculo)", "Curve (1 = half circle)", 1, 0.55, 1.3),
     length("band", "Largura dos arcos", "Width of the arches", 0.42, 0.28, 0.9), choice("arches", "Arcos entre os tramos", "Arches between the bays", "one", ("one", "Uma pedra", "One stone"), ("two", "Duas pedras alternadas", "Two stones by turns"), ("none", "Sem arcos", "None")),
     choice("stand", "Apoio", "Stands on", "columns", ("columns", "Colunas", "Columns"), ("piers", "Pilares", "Piers"), ("none", "Nada: para as suas paredes", "Nothing: for your own walls")),
     switch("lamp", "Luminárias pendentes", "Hanging lamps", False), WEB("plaster_old"), STONE("sandstone", "Arcos e capitéis", "Arches and capitals"), STONE("sandstone_red", "Segunda pedra", "Second stone", "second", "arches == 1"), STONE("sandstone_light", "Colunas", "Columns", "shaft", "stand < 2")],
    [web(NEAR, steps=2), web([1, 1], steps=1),
     # from afar: each web one bent sheet
     [shell(5, [q for v in (1, 0.02) for q in [[times("hx" if f == 0 else "hz", -s * v), f"spring + {times('ri', math.sqrt(max(0, 1 - (s * v) ** 2)))} + {times('dome', 1 - v * v)}", times("hz" if f == 0 else "hx", v)] for s in (-1, -0.72, 0, 0.72, 1)]], "tw", ["-gx + px * (b % nx + 0.5)", 0, "-gz + pz * (floor(b / nx) + 0.5)"], "web", FAR, let=dict(b="floor(i / 2)"), count="2 * nx * nz", turn=[0, f"{90 * f} + 180 * (i % 2)", 0], hide="left right top bottom", flat=True) for f in (0, 1)],
     on(WHEN_ARCH, [[arch(a, lv, "as_ - 0.012", "0.03", "(ad - 0.006)", "stone", st, o, when=c.replace("LAST", dict(x="nz", z="nx")[a]) if c else None) for a in "xz"
          for lv, st, o, c in ((NEAR, 8, 1 / cos(11.25), None), ([1, 1], 12, 1, "!many"), ([1, 1], 7, 1, "many"), (FAR, 3, 1, "l == 0 || l == LAST"))],
         [voussoirs(a, ["stone", "second"], NEAR, "as_", "0", 1, pick="arches == 1 ? s % 2 : 0", count=f"many ? 0 : {c}", round=0.005) for a, c in (("x", "nx * (nz + 1) * sx"), ("z", "nz * (nx + 1) * sz"))],
         [voussoirs(a, "second", [1, 1], "as_", "0.002", f"(({s} - 1) / 2)", count=f"arches == 1 && !many ? {c} * ({s} - 1) / 2 : 0") for a, s, c in (("x", "sx", "nx * (nz + 1)"), ("z", "sz", "nz * (nx + 1)"))],
         [comb(a, "second", MID, "as_", count=f"arches == 1 && many ? {c} : 0") for a, c in (("x", "nx * (nz + 1)"), ("z", "nz * (nx + 1)"))]]),
     # outside, the wall between two arches
     [[spandrel("hx", "nx", 0, ["-gx + px * k", "spring", "(i % 2 == 0 ? 1 : -1) * (gz - thin)"], 0.03, lv, an), spandrel("hz", "nz", 90, ["(i % 2 == 0 ? 1 : -1) * (gx - thin)", "spring", "gz - pz * k"], 0.038, lv, an)] for lv, an in ((MID, (56, 47, 38, 29, 20)), (FAR, (56, 30)))],
     # where no arch is, the webs grow out of one block over each support
     box("0.96 * aw", "0.55 * ri", "0.96 * aw", ["-gx + px * (i % (nx + 1))", "spring", "-gz + pz * floor(i / (nx + 1))"], "stone", ALL, count="(nx + 1) * (nz + 1)", round=0.01, when="arches == 2"),
     # rubble over the haunches: seen from above, the pockets are closed
     box("x1 - x0", 0.12, "z1 - z0", ["(x0 + x1) / 2", "spring + 0.77 * ri - 0.06", "(z0 + z1) / 2"], "web", MID, let=dict(cx="-gx + px * (i % (nx + 1))", cz="-gz + pz * floor(i / (nx + 1))", x0="max(-gx, cx - fx)", x1="min(gx, cx + fx)", z0="max(-gz, cz - fz)", z1="min(gz, cz + fz)"), count="(nx + 1) * (nz + 1)"),
     on("stand < 2", column_grid()), lamps(["-gx + px * (i % nx + 0.5)", "ly", "-gz + pz * (floor(i / nx) + 0.5)"], "spring + ri + dome", "nx * nz", None, OTHER)],
    groin_let, over=0.05, loose=True, lights=[dict(at=["-gx + px * (i % nx + 0.5)", "ly + 0.2", "-gz + pz * (floor(i / nx) + 0.5)"], lumens="3600 * max(1, hx * hz / 2.4)", kelvin=2800, count="nx * nz", when=OTHER)], facts=[fact("bays", "Tramos", "Bays", "nx * nz"), fact("spring", "Altura do nascimento", "Height of the springing", "spring", "m")])


# ------------------------------------------------------------------ rib vault: arcs that spring together from every support, webs from rib to rib
class Arc:
    """A rib's curve: from the springing at (x, z), straight up, an arc of a circle to its crown `rise` higher at (x1, z1). Points `k` = 0 to 4 on it, and
    a section laid round it: `a` to the side, `b` outwards (below nought: hanging under the web). Its names go into the recipe's sums (`let`)."""

    def __init__(self, p, x, z, x1, z1, rise):
        self.p, self.x, self.z, self.flipped = p, x, z, False
        self.let = {f"{p}c": f"sqrt(({x1} - ({x})) * ({x1} - ({x})) + ({z1} - ({z})) * ({z1} - ({z})))", f"{p}u": f"({x1} - ({x})) / {p}c", f"{p}w": f"({z1} - ({z})) / {p}c", f"{p}h": rise,
                    f"{p}r": f"({p}c * {p}c + {p}h * {p}h) / (2 * {p}c)", f"{p}e": f"atan2({p}h, {p}r - {p}c)", **{f"{p}{f}{k}": f"{g}({p}e * {k / 4})" for k in (1, 2, 3) for f, g in (("k", "cos"), ("s", "sin"))}}

    def out(self, k, b="0"):
        """How far along, and how high above the springing."""
        r = f"{self.p}r" if b in ("0", 0) else f"({self.p}r + {b})"
        if k == 4:
            return f"{self.p}c", f"{self.p}h" if b in ("0", 0) else f"sqrt(pow({r}, 2) - pow({self.p}r - {self.p}c, 2))"
        if k == 0:
            return ("0", "0") if b in ("0", 0) else (f"-1 * ({b})", "0")
        return f"({self.p}r - {r} * {self.p}k{k})", f"{r} * {self.p}s{k}"

    def at(self, k, a="0", b="0"):
        s, y = self.out(k, b)
        side = a not in ("0", 0)
        x, z = f"{self.x} + {self.p}u * {s}" + (f" + {self.p}w * {a}" if side else ""), f"{self.z} + {self.p}w * {s}" + (f" - {self.p}u * {a}" if side else "")
        return [x, f"spring + {y}", f"-1 * ({z})" if self.flipped else z]

    def rib(self, section, unit, at, m, levels, steps=2, rows=(0, 1, 2, 3, 4), **k):
        """The moulded rib: `section` runs from its one side under it to the other, in shares of `unit`."""
        net = [self.at(r, f"{num(a)} * {unit}" if a else "0", f"{num(b)} * {unit}") for r in rows for a, b in (section[::-1] if self.flipped else section)]
        return shell(len(section), net, 0.02, at, m, levels, steps=steps, hide="back top bottom left right", **k)

    def mirror(self):
        """The same curve on the other side of the bay (z the other way)."""
        m = copy.copy(self)
        m.flipped = not self.flipped
        return m

    def back(self, h):
        """How far out it is at the height `h` above the springing."""
        return f"({self.p}r - sqrt(pow({self.p}r, 2) - pow({h}, 2)))"


both = lambda half: [(-a, b) for a, b in half] + [(a, b) for a, b in reversed(half) if a]
ROLLS = both([(0.47, 0.08), (0.5, -0.22), (0.38, -0.38), (0.22, -0.4), (0.215, -0.62), (0.13, -0.81), (0, -0.87)])  # three rolls with hollows between
ROLL = both([(0.44, 0.1), (0.42, -0.2), (0.24, -0.42), (0.36, -0.74), (0, -1.0)])  # one roll on a neck
PLAIN = both([(0.45, 0.1), (0.42, -0.45), (0, -0.92)])


def between(*arcs, levels, count, at, turn, rows=(4, 3, 2, 1, 0), **k):
    """A web that hangs from arc to arc: rows from the ridge down to the springing, the stones in courses from rib to rib. The arcs are named so that its front looks down."""
    arcs = arcs[::-1] if arcs[0].flipped else arcs
    return shell(len(arcs), [q.at(r) for r in rows for q in arcs], "tw", at, "web", levels, count=count, turn=turn, **k)


def crocket(m, levels, h, r, out, wide, at, yaw, count, let, **k):
    """A leaf of a Gothic capital: it climbs the bell, leans out and curls over at its end."""
    path = [[0, "0", f"{r} - 0.12 * {wide}"], [0, f"0.45 * {h}", f"{r} + 0.12 * {out}"], [0, f"0.86 * {h}", f"{r} + 0.62 * {out}"], [0, f"1.02 * {h}", f"{r} + {out}"], [0, f"0.84 * {h}", f"{r} + 1.22 * {out}"]]
    rings = [[f"{a} * {wide}", f"{b} * {wide}"] for a, b in ((0.55, 0.16), (0.5, 0.18), (0.36, 0.18), (0.4, 0.24), (0.2, 0.18))]
    return skin(path, rings, at, m, levels, count=count, let=let, turn=[0, yaw, 0], steps=1, hide="bottom", **k)


QUAD, SEXT, STAR = "form == 0", "form == 1", "form == 2"
AR = Arc("a", "gx", "lz", "0", "lz", "ha")  # the arch across, between two bays
DI = Arc("d", "gx", "(lz - 0.4 * bt)", "0", "0", "hc")  # the diagonal
WA = Arc("w", "gx", "(lz - 0.66 * bt)", "gx", "zw", "ha")  # along the wall
MI = Arc("m", "gx", "0", "0", "0", "hc")  # six parts: the rib in the middle
WB = Arc("v", "gx", "(0.5 * bt)", "gx", "zw", "ha")
QA, QW, QM = (Arc(p, "gx", z, x1, z1, "((ha + hc) / 2 + 0.02 * lz)") for p, z, x1, z1 in (("p", "(lz - 0.2 * bt)", "0", "(lz / 2)"), ("q", "(lz - 0.53 * bt)", "(gx / 2)", "(zw / 2)"), ("o", "(0.25 * bt)", "(gx / 2)", "(zw / 2)")))
A0 = copy.copy(AR)
A0.z = "0"
# the shafts of a pier, in widths of the arch across: how far out of the wall, how far to the side, how thick
SHAFTS = [(-0.42, 0, 0.4), (-0.2, 0.5, 0.2), (-0.2, -0.5, 0.2), (0.06, 0.82, 0.15), (0.06, -0.82, 0.15)]


def rib_parts():
    bay = dict(count="2 * nv", at=[0, 0, "-gz + 2 * lz * (floor(i / 2) + 0.5)"], turn=[0, "180 * (i % 2)", 0])
    webs = lambda levels, **k: [
        [between(*q, levels=levels, hide="top left right", **bay, **k) for q in ((AR, QA, DI), (AR.mirror(), QA.mirror(), DI.mirror()), (DI, QW, WA), (DI.mirror(), QW.mirror(), WA.mirror()))],
        on(SEXT, [between(*q, levels=levels, hide="top left right", **bay, **k) for q in ((WB, QM, MI), (WB.mirror(), QM.mirror(), MI.mirror()))])]
    ribs = lambda section, levels, pick, **k: [
        A0.rib(section[0], "bt", ["0", 0, "-gz + 2 * lz * floor(i / 2)"], "stone", levels, count="2 * (nv + 1)", turn=[0, "180 * (i % 2)", 0], **k),
        [q.rib(section[1], "bd", m=pick, levels=levels, **bay, **k) for q in (DI, DI.mirror())], [q.rib(section[2], "bw", m=pick, levels=levels, **bay, **k) for q in (WA, WA.mirror())],
        on(SEXT, [MI.rib(section[1], "bd", m=pick, levels=levels, **bay, **k), [q.rib(section[2], "bw", m=pick, levels=levels, **bay, **k) for q in (WB, WB.mirror())]])]
    return [webs(NEAR, steps=2), webs([1, 1], steps=1),
            ribs((ROLLS, ROLL, PLAIN), NEAR, "stone"), ribs((PLAIN, PLAIN, PLAIN), [1, 1], "stone", steps=1)]


def supports():
    """Clusters of slim shafts under every springing, each with its bell of leaves, one slab over all of them; or the same capitals on a corbel in the wall."""
    n, c = "2 * (ns + 1)", dict(side="i % 2 == 0 ? 1 : -1", zk="-gz + 2 * gz * floor(i / 2) / ns", yaw="i % 2 * 180")
    at = lambda dx, y, dz: [f"side * (gx + {num(dx)} * bt)" if dx else "side * gx", y, f"zk + side * {num(dz)} * bt" if dz else "zk"]
    plan = lambda e: [[f"wt + {num(e)} * bt" if False else "wt", f"-{num(1.02 + e)} * bt"], ["wt", f"{num(1.02 + e)} * bt"], ["-0.1 * bt", f"{num(1.02 + e)} * bt"], [f"-{num(0.5 + e)} * bt", f"{num(0.72 + e)} * bt"], [f"-{num(0.9 + e)} * bt", f"{num(0.34 + e / 2)} * bt"], [f"-{num(0.9 + e)} * bt", f"-{num(0.34 + e / 2)} * bt"], [f"-{num(0.5 + e)} * bt", f"-{num(0.72 + e)} * bt"], ["-0.1 * bt", f"-{num(1.02 + e)} * bt"]]
    slab_ = lambda e, y, h, lv, **k: prism(h, plan(e), ["side * gx", f"{y} + ({h}) / 2", "zk"], "stone", lv, let=c, count=n, turn=[-90, "yaw", 0], **k)
    low = "(stand == 1 ? spring - 0.28 * bt - hk - 1.1 * bt : 0.62 * bt)"
    out = [slab_(0.1, "spring - 0.16 * bt", "0.16 * bt", ALL, round=0.012), slab_(0.0, "spring - 0.28 * bt", "0.13 * bt", MID, round=0.02)]
    for dx, dz, r in SHAFTS:
        R = f"{num(r)} * bt"
        ring = lambda y, a, h: ([[0, f"{y}", 0], [0, f"{y} + 0.5 * {h}", 0], [0, f"{y} + {h}", 0]], [[f"{num(q)} * {R}"] * 2 for q in (1.0, a, 1.0)])
        k = dict(let=c, count=n, when="stand < 2")
        out += [
            skin([[0, low, 0], [0, "spring - 0.28 * bt - hk", 0]], [[R, R], [R, R]], at(dx, "0", dz), "stone", MID, steps=1, around=14 if r > 0.3 else 10, hide="top bottom", **k),
            skin([[0, "0", 0], [0, "0.45 * hk", 0], [0, "0.85 * hk", 0], [0, "hk", 0]], [[f"{num(q)} * {R}"] * 2 for q in (1.0, 1.06, 1.3, 1.5)], at(dx, "spring - 0.28 * bt - hk", dz), "stone", NEAR, steps=1, around=12 if r > 0.3 else 8, hide="top bottom", **k),
            skin(*ring("spring - 0.28 * bt - hk - 0.06 * bt", 1.2, "0.09 * bt"), at(dx, "0", dz), "stone", NEAR, steps=1, around=12 if r > 0.3 else 8, hide="top bottom", **k)]
        shown = {**k, "when": "stand == 0"}
        out += [skin([[0, "0", 0], [0, "0.1 * bt", 0], [0, "0.18 * bt", 0], [0, "0.27 * bt", 0], [0, "0.34 * bt", 0]], [[f"{R} + {num(q)} * bt"] * 2 for q in (0.1, 0.11, 0.03, 0.07, 0.0)], at(dx, "0.3 * bt", dz), "stone", NEAR, steps=1, around=14 if r > 0.3 else 10, hide="top bottom", **shown),
                skin(*ring("0.42 * spring", 1.28, "0.24 * bt"), at(dx, "0", dz), "stone", NEAR, steps=1, around=12 if r > 0.3 else 8, hide="top bottom", **{**k, "when": "stand == 0 && spring > 3.6"})]
        turns = (-66, -22, 22, 66) if r > 0.3 else (-38, 38) if dx < 0 else (-52 if dz < 0 else 52,)
        many = len(turns)
        pick = turns[0] if many == 1 else f"{num(turns[0])} + {num(turns[1] - turns[0])} * (i % {many})"
        cl = dict(o=f"floor(i / {many})", side="o % 2 == 0 ? 1 : -1", zk="-gz + 2 * gz * floor(o / 2) / ns", yaw=f"o % 2 * 180 - 90 + {pick}")
        out.append(crocket("stone", NEAR, "hk", f"1.06 * {R}", "0.17 * bt" if r > 0.3 else "0.11 * bt", "0.4 * bt" if r > 0.3 else "0.25 * bt", at(dx, "spring - 0.28 * bt - hk", dz), "yaw", f"{many} * {n}", cl, around=6, when="stand < 2"))
        if r > 0.3:  # the lower row, smaller, between them
            cl = {**cl, "yaw": "o % 2 * 180 - 90 - 44 + 44 * (i % 3)", "o": "floor(i / 3)"}
            out.append(crocket("stone", NEAR, "0.55 * hk", f"1.0 * {R}", "0.1 * bt", "0.36 * bt", at(dx, "spring - 0.28 * bt - hk", dz), "yaw", f"3 * {n}", cl, around=6, when="stand < 2"))
    plinth = lambda e, y, h, lv, **k: prism(h, plan(e), ["side * gx", f"{y} + ({h}) / 2", "zk"], "stone", lv, let=c, count=n, turn=[-90, "yaw", 0], **k)
    out += on("stand == 0", [plinth(0.02, "0", "0.3 * bt", MID, round=0.012), plinth(0.1, "0", "0.16 * bt", NEAR, round=0.012), box("0.95 * bt + wt", "spring", "1.4 * bt", ["side * (gx + (wt - 0.95 * bt) / 2)", 0, "zk"], "stone", FAR, let=c, count=n)])
    out.append(box("wt + 0.3 * bt", "spring - 0.2 * bt", "1.5 * bt", ["side * (gx + (wt - 0.3 * bt) / 2)", 0, "zk"], "stone", MID, let=c, count=n, when="stand == 0"))
    # a corbel: the cluster is gathered into one drop
    out += on("stand == 1", [skin([[0, "0", 0], [0, "0.25 * bt", 0], [0, "0.6 * bt", 0], [0, "1.0 * bt", 0], [0, "1.12 * bt", 0]], [["0.12 * bt", "0.1 * bt", "0.1 * bt"], ["0.34 * bt", "0.3 * bt", "0.2 * bt"], ["0.72 * bt", "0.66 * bt", "0.2 * bt"], ["1.0 * bt", "0.92 * bt", "0.2 * bt"], ["1.0 * bt", "0.92 * bt", "0.2 * bt"]], ["side * gx", "spring - 0.28 * bt - hk - 2.15 * bt", "zk"], "stone", MID, let=c, count=n, turn=[0, "yaw - 90", 0], steps=2, around=16)])
    return out


def rib_backs():
    """What closes it from outside: the wall between two windows and beside the end arches, rubble in the pockets, a ridge of mortar where two webs meet."""
    hs = [0.82, 0.64, 0.46, 0.26]
    zs = lambda q: f"(0.66 * bt + {WA.back(f'{q} * ha')})"
    n = "2 * (ns + 1)"
    side = dict(side="i % 2 == 0 ? 1 : -1", k="floor(i / 2)", fore="side > 0 ? k < ns : k > 0", aft="side > 0 ? k > 0 : k < ns")  # turned half round on the other side
    left = [[f"(aft ? -1 * {zs(q)} : -0.4 * bt)", f"{q} * ha"] for q in hs] + [["(aft ? -0.68 * bt : -0.4 * bt)", "0"]]
    right = [["(fore ? 0.68 * bt : 0.4 * bt)", "0"]] + [[f"(fore ? {zs(q)} : 0.4 * bt)", f"{q} * ha"] for q in hs[::-1]]
    out = [prism("wt - 0.02", [[x, y] for x, y in left + right], ["side * (gx + wt / 2)", "spring", "-gz + 2 * gz * k / ns"], "web", ALL, let=side, count=n, turn=[0, "90 * side + 180", 0], grain="x")]
    # beside the first and the last arch
    out.append(prism("0.7 * bt", [["-1 * wt + 0.012", "0"], ["0.02 * bt", "0"], *[[AR.back(f"{q} * ha"), f"{q} * ha"] for q in hs[::-1]], ["-1 * wt + 0.012", f"{hs[0]} * ha"]], ["(i < 2 ? -1 : 1) * gx", "spring", "(i % 3 == 0 ? 1 : -1) * gz"], "web", ALL, count=4, turn=[0, "i < 2 ? 0 : 180", 0], grain="x"))
    # over the arch along the wall, and over the first and the last one, a ring of stone closes the vault
    def ring_(arc, inner, outer, deep, at, turn, count, let, **k):
        r, e = f"{arc.p}r", f"{arc.p}e"
        bow = lambda b, way: f"{way} * ({r} + {b}) * (1 - cos({e} / 8))"
        pts = [[*arc.out(j, inner), 0, bow(inner, -1) if j < 4 else 0] for j in range(5)] + [[*arc.out(j, outer), 0, bow(outer, 1) if j else 0] for j in range(4, -1, -1)]
        return prism(deep, pts, at, "stone", ALL, turn=turn, count=count, let=let, **k)
    out.append(ring_(AR, "-0.12 * bt", "1.3 * tw", "0.9 * bt", ["(i < 2 ? -1 : 1) * gx", "spring", "(i % 3 == 0 ? 1 : -1) * gz"], [0, "i < 2 ? 0 : 180", 0], 4, None))
    four = dict(sd="i % 4 < 2 ? 1 : -1", up="i % 2 == 0 ? 1 : -1", zc="-gz + 2 * lz * (floor(i / 4) + 0.5)")
    out.append(ring_(WA, "-0.02", "1.2 * tw", "wt", ["sd * (gx + wt / 2 - 0.004)", "spring", "zc + up * (lz - 0.66 * bt)"], [0, "90 * up", 0], "4 * nv", four))
    out.append(ring_(WB, "-0.02", "1.2 * tw", "wt", ["sd * (gx + wt / 2 - 0.004)", "spring", "zc + up * 0.5 * bt"], [0, "-90 * up", 0], "4 * nv", four, when=SEXT))
    q = "0.72 * ha"
    corner_ = f"{DI.back(q)}"
    pts = [["0", f"-1 * bk * {zs('0.72')}"], ["0", f"fw * {zs('0.72')}"], [f"du * {corner_}", f"fw * (0.4 * bt + dv * {corner_})"], [AR.back(q), "0"], [f"du * {corner_}", f"-1 * bk * (0.4 * bt + dv * {corner_})"]]
    lid = dict(side="i % 2 == 0 ? 1 : -1", k="floor(i / 2)", mid="form == 1 && k % 2 == 1", up="side > 0 ? k < ns : k > 0", dn="side > 0 ? k > 0 : k < ns", fw="dn ? 1 : 0.02", bk="up ? 1 : 0.02", du="gx / dc", dv="(lz - 0.4 * bt) / dc")
    out.append(prism(0.16, [[f"-0.9 * ({x})" if x != "0" else "0", y] for x, y in pts], ["side * gx", "spring + 0.72 * ha", "-gz + 2 * gz * k / ns"], "web", MID, let=lid, count=n, turn=[-90, "side > 0 ? 0 : 180", 0], when="!mid"))
    # ridges
    bay = dict(at=[0, "0.72 * tw", "-gz + 2 * lz * (floor(i / 2) + 0.5)"], turn=[0, "180 * (i % 2)", 0])
    out.append(tube("0.62 * tw", [AR.at(4), QA.at(4), DI.at(4)], material="web", levels=MID, count="2 * nv", **bay))
    out.append(tube("0.62 * tw", [WA.at(4), QW.at(4), DI.at(4)], material="web", levels=MID, count="2 * nv", **bay))
    out.append(tube("0.62 * tw", [WA.mirror().at(4), QW.mirror().at(4), DI.at(4)], material="web", levels=MID, count="2 * nv", when=SEXT, **bay))
    return out


def bosses():
    """Where ribs cross: a moulded ring round a bud, among eight broad leaves."""
    x, y, z = "0", "spring + hc - bd", "-gz + 2 * lz * (i + 0.5)"
    leaf = dict(o="floor(i / 8)")
    body = [[0, -0.34], [0.2, -0.32], [0.33, -0.2], [0.42, -0.13], [0.56, -0.24], [0.74, -0.22], [0.86, -0.06], [0.84, 0.5]]
    return [lathe([[f"{num(a)} * bd", f"{num(b)} * bd"] for a, b in body], [x, y, z], "stone", NEAR, count="nv"),
            skin([[0, "0.12 * bd", "0.6 * bd"], [0, "-0.14 * bd", "0.86 * bd"], [0, "-0.2 * bd", "1.2 * bd"], [0, "-0.04 * bd", "1.52 * bd"]], [["0.26 * bd", "0.1 * bd"], ["0.36 * bd", "0.12 * bd"], ["0.38 * bd", "0.12 * bd"], ["0.1 * bd", "0.06 * bd"]], [x, y, "-gz + 2 * lz * (o + 0.5)"], "stone", NEAR, let=leaf, count="8 * nv", turn=[0, "45 * i + 22.5", 0], steps=2, around=8, hide="bottom"),
            cyl("0.6 * bd", "0.8 * bd", [x, f"{y} - 0.3 * bd", z], "stone", [1, 1], top="1.1 * bd", count="nv")]


rib_let = dict(
    bt="rib", bd="0.62 * rib", bw="0.5 * rib", tw="clamp(0.02 * w, 0.12, 0.25)", wt="max(0.2, 0.42 * bt)", gx="w / 2 - wt", gz="d / 2 - bt",
    nv="max(1, round(2 * gz / (form == 1 ? 2 * bay : bay)))", lz="gz / nv", zw="form == 1 ? lz / 2 : 0",
    hc="tall * sqrt(gx * gx + pow(lz - 0.4 * bt, 2))", ha="max(0.955 * hc, max(gx, lz) * 1.002)", low="hc + 1.9 * tw", spring="stand == 2 ? 0.28 * bt : max(h - low, 1.5 + bt)",
    ns="form == 1 ? 2 * nv : nv", hk="1.05 * bt", **AR.let, **DI.let, **WA.let, **MI.let, **WB.let, **QA.let, **QW.let, **QM.let)

vault_rib = recipe("vault_rib", "Rib vault", M + "naves of 6 to 15 m between the walls, aisles of 4 to 7 m, bays of 4 to 8 m; ribs across of 30 to 80 cm, diagonal ones a third thinner, webs of 12 to 30 cm; springing 4 to 25 m above the floor",
    ["w", "spring + low", "d"],
    [length("w", "Vão da nave", "Span of the nave", 7, 4, 16, "x"), length("d", "Comprimento", "Length", 9, 4, 60, "z"), length("h", "Altura", "Height", 9, 5, 36, "y", when="stand < 2"), length("bay", "Distância entre apoios", "Distance between supports", 4, 2.6, 9, step=0.05), ratio("tall", "Ponta dos arcos", "Point of the arches", 1.15, 1, 1.5),
     length("rib", "Largura dos arcos", "Width of the arches", 0.42, 0.26, 0.9), choice("form", "Desenho", "Pattern", "four", ("four", "Quatro panos", "Four parts"), ("six", "Seis panos", "Six parts"), ("star", "Estrela", "Star")),
     choice("stand", "Apoio", "Stands on", "shafts", ("shafts", "Feixes de colunas", "Clusters of shafts"), ("corbels", "Mísulas na parede", "Corbels on the wall"), ("none", "Nada: para as suas paredes", "Nothing: for your own walls")),
     WEB("vault_stone_grey"), STONE("rib_stone_grey", "Nervuras e colunas", "Ribs and shafts")],
    [rib_parts(), supports(), rib_backs(), bosses()], rib_let, over=0.05, loose=True, facts=[fact("bays", "Tramos", "Bays", "nv"), fact("spring", "Altura do nascimento", "Height of the springing", "spring", "m")])

save(vault_groin, vault_rib)
