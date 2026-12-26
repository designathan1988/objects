"""build.roofs: vaults and domes seen from below and from inside. Each was drawn from the photographs in sheets/work/refs. Usage: python3 tools/make.py vaults_world.py
Webs are `shell`s: their points lie on the underside, and ribs, arches, bosses and tiles take their places from the same formulas.
Bays repeat: (nx, nz) of them between grid lines; the copy `i` of a part finds its bay by itself."""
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

save(vault_groin)
