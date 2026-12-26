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
GRID = dict(x=("wx", "nx", "nz", 0), z=("wz", "nz", "nx", 90))  # the arches that span x or z: half their span, how many in a row, how many rows less one, how they are turned


def web(levels, kind, **k):
    """The eight half webs of every bay, each from the crown line to the springing, written for the side +z and turned for the others. The ridge of a barrel sinks in a straight line
    towards the middle of the bay, so that the crease is sharp up to the very middle. "stones": rows from the arch inwards, so that courses lie as they are built;
    "plaster": from the crease outwards, where old plaster is darkest. "back": what is seen from above, in rough mortar, a web's thickness higher."""
    out, stones, more = [], kind == "stones", " + tw - 0.02" if kind == "back" else ""
    wide = lambda a: f"({a}{more})" if more else a
    for a, b, grid, w in (("wx", "wz", "hz", 0), ("wz", "wx", "hx", 90)):
        for half in (1, -1):
            net = []
            for t in (0, 0.5, 1) if stones else (1, 0.5, 0):
                line = []
                for d in A5:
                    s = sin(d)
                    z = f"{num(1 - t)} * ({grid} + lap) + {num(t * s)} * {wide(b)}" if t * s else times(f"({grid} + lap)", 1 - t)  # past the middle of the arch, so that no gap opens on the back
                    line.append([times(wide(a), half * s) if s or t == 1 else num(-0.004 * half), f"spring + {times(wide('ri'), cos(d))} + sag * (({z}) / {b} - 1)", z])  # at the crown the two halves lap by a hair
                net += line[::-1] if (half > 0) == stones else line
            out.append(shell(5, net, 0.02 if more else "tw", ["-gx + px * (b % nx + 0.5)", 0, "-gz + pz * (floor(b / nx) + 0.5)"], dict(stones="courses", plaster="web", back="mortar_rough")[kind], levels, let=dict(b="floor(i / 2)"), count="2 * nx * nz", turn=[0, f"{w} + 180 * (i % 2)", 0],
                grain="y" if stones else "x", fit=True if kind == "plaster" else None, hide="front left right top bottom" if more else "back left right " + ("top" if stones else "bottom"), when=dict(stones="webs == 1", plaster="webs == 0", back=None)[kind], **k))
    return out


def sheets(levels, shares, across, sides, half=("wx", "wz"), **k):
    """The webs from farther off: each one bent sheet from the arch to the middle of the bay, its rows at these shares of the way out. Two that meet have the same points along their
    crease and end in the same point in the middle, so nothing gapes. `sides`: seen from below ("back" is hidden), from above, or both. `half`: half a bay each way; without
    arches between them (far) the webs reach the middle of the column."""
    out = []
    for h, m, more in sides:
        for f, (a, b) in enumerate((half, half[::-1])):
            a_, b_, r_ = (f"({q}{more})" if more else q for q in (a, b, "ri"))
            z = lambda v, s: "0" if not v else times(b_, v) + (" + off + lap" if v == 1 and abs(s) < 1 and half[0] == "wx" else "")
            net = [[times(a_, -s * v), f"spring + {times(r_, math.sqrt(max(0, 1 - (s * v) ** 2)))} - {times('sag', 1 - v)}", z(v, s)] for v in shares for s in across]
            for mat, c in ((m, None),) if m else (("web", "webs == 0"), ("courses", "webs == 1")):
                out.append(shell(len(across), net, 0.02, ["-gx + px * (b % nx + 0.5)", 0, "-gz + pz * (floor(b / nx) + 0.5)"], mat, levels, let=dict(b="floor(i / 2)"), count="2 * nx * nz", turn=[0, f"{90 * f} + 180 * (i % 2)", 0], hide=h + " left right top bottom", steps=1, when=c, **k))
    return out


BELOW, ABOVE = ("back", None, ""), ("front", "mortar_rough", " + tw - 0.02")
FEW, MORE = (-1, -0.70711, 0, 0.70711, 1), tuple(num_ * way for way, many in ((-1, (1, 0.86603, 0.5)), (1, (0, 0.5, 0.86603, 1))) for num_ in many)


def spot(along, g, l):
    """Where an arch has its middle: place `g` in its row, on the line `l`."""
    return [f"-gx + px * ({g} + 0.5)", "spring", f"-gz + pz * {l}"] if along == "x" else [f"-gx + px * {l}", "spring", f"-gz + pz * ({g} + 0.5)"]


def arch(along, levels, width, d_out, d_in, m, steps, out=1, **k):
    """The arches of the grid that span x or z, each one ring. `out`: its inner edge so much farther out, for the chords of a coarse one would show under its stones."""
    h, a, b, turn = GRID[along]
    return prism(width, ring(f"({h} + {d_out})", f"(ri + {d_out})", f"{num(out)} * ({h} - {d_in})", f"{num(out)} * (ri - {d_in})", "0", "180", steps), spot(along, "g", "l"), m, levels, let=dict(g=f"i % {a}", l=f"floor(i / {a})"), count=f"{a} * ({b} + 1)", turn=[0, turn, 0], **k)


def voussoirs(along, m, levels, width, **k):
    """The same arches stone by stone, an odd number of them, all of one width; each lies a hair higher or lower than its neighbours."""
    h, a, b, turn = GRID[along]
    ns = "s" + along + "_"
    let = dict(s=f"i % {ns}", q=f"floor(i / {ns})", g=f"q % {a}", l=f"floor(q / {a})", a0=f"180 * s / {ns} + gap", a1=f"180 * (s + 1) / {ns} - gap", am="(a0 + a1) / 2", e="1 - cos((a1 - a0) / 2)", own="0.007 * (rand(i * 7 + 3) - 0.5)")
    ox, oy, ix, iy = f"({h} + 0.03)", "(ri + 0.03)", f"({h} - ad + own)", "(ri - ad + own)"
    bow = f"e * sqrt(pow({ix} * abs(cos(am)), 2) + pow({iy} * sin(am), 2))"
    pts = [[f"{ox} * cos(a0)", f"{oy} * sin(a0)"], [f"{ox} * cos(a1)", f"{oy} * sin(a1)"], [f"{ix} * cos(a1)", f"{iy} * sin(a1)", 0, f"-({bow})"], [f"{ix} * cos(a0)", f"{iy} * sin(a0)"]]
    return prism(f"{width} - 0.006 * rand(i * 5 + 1)", pts, spot(along, "g", "l"), m, levels, let=let, turn=[0, turn, 0], **k)


def comb(along, m, levels, width, stones, **k):
    """The stones of the second kind of a whole arch in one part, every other one of `stones`, joined by a hair along its back: for halls with very many arches, and from farther off."""
    h, a, b, turn = GRID[along]
    p = lambda j, q: [f"({h} {q}) * {num(cos(180 * j / stones))}", f"(ri {q}) * {num(sin(180 * j / stones))}"]
    pts = [p(j * stones / 10, "+ 0.065") for j in range(11)] + [p(j, "- ad - 0.003" if s % 2 else "+ 0") for s in range(stones - 1, -1, -1) for j in (s + 1, s)]
    return prism(f"{width} + 0.005", pts, spot(along, "g", "l"), m, levels, let=dict(g=f"i % {a}", l=f"floor(i / {a})"), turn=[0, turn, 0], **k)


def capital(at, a, rn, h, count, let, few="nx * nz < 13"):
    """A capital between the round of the neck and the square of the slab. Leaves: a basket carved all over, with a leaf curling out under every corner and one at the middle of
    each face. Plain: a cube whose lower part is rounded off, a half disc in relief on each face."""
    def body(m, rows, **k):
        # its plan at a height is a circle held within the square: r = min(rho, a / cos)
        net = []
        for t, wide in rows:
            for d in (-45, -22.5, 0, 22.5, 45):
                r = f"min(({rn} + ({a} * 1.4142 - {rn}) * {num(wide)}), {a} / {num(cos(d))})" if t else rn
                net.append([f"{r} * {num(sin(d))}" if d else "0", times(h, t), f"{r} * {num(cos(d))}"])
        return shell(5, net, 0.02, at, m, NEAR, let={**let, "o": "i % 4 * 90"}, count=f"4 * ({count})", turn=[0, "o", 0], steps=2, hide="back left right top bottom", **k)
    r, up = f"({a} * 0.9)", f"({h} - {a} * 0.05)"
    arc = [[f"-1 * {r}", up], *[[f"{r} * {num(-cos(k * 20))}", f"{up} - {r} * {num(sin(k * 20))}"] for k in range(1, 9)], [r, up]]
    leaf = lambda dist, high, wide, turn: skin([[0, f"0.04 * {high}", f"{dist} * 0.47"], [0, f"0.5 * {high}", f"{dist} * 0.68"], [0, f"0.86 * {high}", f"{dist} * 0.93"], [0, f"0.985 * {high}", f"{dist} * 1.04"], [0, f"0.9 * {high}", f"{dist} * 1.09"]],
        [[f"{q} * {wide}", f"{w} * {wide}"] for q, w in ((0.3, 0.12), (0.56, 0.15), (0.56, 0.19), (0.46, 0.2), (0.3, 0.14))], at, "carving", NEAR, let={**let, "o": f"i % 4 * 90 + {turn}"}, count=f"4 * ({count})", turn=[0, "o", 0], steps=1, around=10, hide="bottom", when=f"{COLUMN} && cap == 0")
    return [body("carving", ((0, 0), (0.3, 0.17), (0.66, 0.45), (1, 0.86)), when=f"{COLUMN} && cap == 0"), leaf(f"({a} * 1.3)", h, f"({a} * 0.62)", 45),
            body("stone", ((0, 0), (0.24, 0.65), (0.5, 0.866), (1, 1)), when=f"{COLUMN} && cap == 1"),
            prism(0.05, arc, [f"{at[0]} + ({a} - 0.005) * sin(o)", at[1], f"{at[2]} + ({a} - 0.005) * cos(o)"], "stone", NEAR, let={**let, "o": "i % 4 * 90"}, count=f"4 * ({count})", turn=[0, "o", 0], round=0.006, when=f"{COLUMN} && cap == 1 && {few}")]


COLUMN, PIER, STANDS = "stand < 2", "stand == 2", "stand < 3"
twisted = "stand == 0 && (k % (nx + 1) + floor(k / (nx + 1))) % 2 == 0"


def column_grid():
    """Columns, or square piers, under every crossing of the grid."""
    n = "(nx + 1) * (nz + 1)"
    let = lambda per=1: dict(k=f"floor(i / {per})", cx="-gx + px * (k % (nx + 1))", cz="-gz + pz * floor(k / (nx + 1))")
    at = lambda y: ["cx", y, "cz"]
    k = dict(let=let(), count=n)
    rings = lambda y0, some: ([[0, f"{y0} + {y} * rc" if y0 != "0" else f"{y} * rc", 0] for y, _ in some], [[f"{r} * rc", f"{r} * rc"] for _, r in some])
    return [
        box("2 * ab", "0.4 * ab0", "2 * ab", at("spring - 0.4 * ab0"), "stone", MID, round=0.012, when=STANDS, **k),
        box("2 * ab - 0.3 * ab0", "si", "2 * ab - 0.3 * ab0", at("spring - 0.4 * ab0 - si"), "carving", MID, taper=0.9, hide="top", when=f"{COLUMN} && cap == 0", **k),
        box("2 * ab - 0.36 * ab0", "si", "2 * ab - 0.36 * ab0", at("spring - 0.4 * ab0 - si"), "stone", MID, round=0.02, hide="top", when=f"{PIER} || {COLUMN} && cap == 1", **k),
        capital(at("yn"), "ca", "rc * 1.04", "ch", n, let(4)),
        [box("2 * ca", "ch + 0.01", "2 * ca", at("yn"), m, [1, 1], taper=0.68, when=f"{COLUMN} && cap == {q}", **k) for q, m in enumerate(("carving", "stone"))],
        # from farther off a plain round shaft from the ground right into the springing
        skin([[0, 0, 0], [0, "yn", 0], [0, "spring + 0.1 * ri", 0]], [["1.1 * rc", "1.1 * rc"], ["1.02 * rc", "1.02 * rc"], ["0.62 * aw", "0.62 * aw"]], at("0"), "stone", FROM_MID, steps=1, around=19, hide="top bottom", when=COLUMN, **k),
        skin(*rings("yn - 0.34 * rc", ((0, 1.03), (0.2, 1.2), (0.4, 1.03))), at("0"), "stone", NEAR, steps=2, around=16, hide="top bottom", when=COLUMN, **k),
        skin([[0, "1.3 * rc", 0], [0, "yn", 0]], [["1.04 * rc", "1.04 * rc"], ["rc", "rc"]], at("0"), "stone", NEAR, steps=1, around=20, hide="top bottom", when=f"{COLUMN} && !({twisted})", **k),
        skin([[0, "1.3 * rc", 0], [0, "0.5 * (yn + 1.3 * rc)", 0], [0, "yn", 0]], [["1.12 * rc", "1.12 * rc", 0, 0.24], ["1.1 * rc", "1.1 * rc", 0, 0.24], ["1.08 * rc", "1.08 * rc", 0, 0.24]], at("0"), "stone", NEAR, steps=8, folds=6, twist="min(380, 36 * (yn - 1.3 * rc) / rc)", around=24, hide="top bottom", when=twisted, **k),
        skin(*rings("0", ((0.62, 1.36), (0.84, 1.5), (1.06, 1.2), (1.27, 1.26), (1.42, 1.02))), at("0"), "stone", MID, steps=2, around=16, hide="top bottom", when=COLUMN, **k),
        box("3.1 * rc", "0.34 * rc", "3.1 * rc", at("0.32 * rc"), "stone", MID, when=COLUMN, **k), box("3.7 * rc", "0.34 * rc", "3.7 * rc", at("0"), "stone", MID, round=0.012, when=COLUMN, **k),
        # pier
        box("aw", "spring - 0.4 * ab0", "aw", at("0"), "stone", ALL, round=0.012, hide="top bottom", when=PIER, **k), box("aw + 0.16", 0.34, "aw + 0.16", at("0"), "stone", MID, round=0.02, when=PIER, **k), box("aw + 0.07", 0.42, "aw + 0.07", at("0"), "stone", NEAR, round=0.02, when=PIER, **k)]


def spandrel(w, many, turn, at, less, levels, angles):
    """The wall between two arches on the outside, over each column; at a corner it goes on to the edge. Its edges lie within the thickness of arch or web."""
    side = [(num(1 - cos(a)), num(sin(a))) for a in angles]
    end, o = f"(arches < 2 ? (as_ - {less}) / 2 : 0.02)", "(arches < 2 ? 0.008 : 0.55 * tw)"
    x, y = lambda c: f"off + {w} * {c} - {o} * (1 - {c})", lambda q: f"(ri + {o}) * {q}"
    last = max(1, len(side) - 1)
    left = [[f"k > 0 ? -1 * ({x(c)}) : -({end})", y(q) if n < last else f"k > 0 ? {y(q)} : 0.003"] for n, (c, q) in enumerate(side)]
    right = [[f"k < {many} ? {x(c)} : {end}", y(q) if n < last else f"k < {many} ? {y(q)} : 0.003"] for n, (c, q) in enumerate(side)]
    return prism(f"arches < 2 ? as_ - {less} : 0.12", left + [[f"k > 0 ? -1 * off - 0.004 : -0.9 * ({end})", 0.002], [f"k < {many} ? off + 0.004 : 0.9 * ({end})", 0.002]] + right[::-1], at, "web", levels, let=dict(k="floor(i / 2)"), count=f"2 * ({many} + 1)", turn=[0, turn, 0])


def lamps(at, top, count, when):
    """A bowl of milky glass on three chains; its light stands under the bowl and reaches the vault past it."""
    x, y, z = at
    k = dict(count=count, when=when)
    return [lathe([[0, 0], [0.09, 0.014], [0.16, 0.06], [0.185, 0.115, 0.004], [0.175, 0.115], [0.15, 0.068], [0.085, 0.026], [0, 0.014]], [x, y, z], "globe_opal", NEAR, **k), cyl(0.1, 0.11, [x, y, z], "globe_opal", [1, 1], top=0.185, **k),
            tube(0.004, [[0, 0.112, 0.176], [0, f"{top} - {y} - 0.02", 0.02]], [q.replace("i ", "j ").replace("(i", "(j") for q in at], "iron_black", NEAR, count=f"3 * {count}", turn=[0, "120 * (i % 3)", 0], let=dict(j="floor(i / 3)"), when=when),
            cyl(0.045, 0.035, [x, f"{top} - 0.035", z], "iron_black", NEAR, **k)]


groin_let = dict(
    aw="stand < 3 ? max(band, 0.042 * h) : band",  # tall columns are never thin as sticks, and the arches are as broad as they
    # columns or piers stand at the crossings; the box ends at the edge of what is broadest there
    ab0="stand < 3 ? aw * 0.5 : 0.001", ab="aw * (stand < 2 ? 0.8 : 0.66)", edge="stand < 2 ? max(ab, 0.95 * aw) : stand == 2 ? max(ab, aw / 2 + 0.08) : aw / 2",
    gx="w / 2 - edge", gz="d / 2 - edge", big="max(bay, sqrt(4 * gx * gz / 18))", nx="max(1, round(2 * gx / big))", nz="max(1, round(2 * gz / big))", px="2 * gx / nx", pz="2 * gz / nz", hx="px / 2", hz="pz / 2",
    # an arch stands out from the web by `ad`; the webs spring from beside the middle of the column, by `off`
    ad="clamp(0.3 * aw, 0.09, 0.24)", off="arches < 2 ? aw / 2 - ad : 0", wx="hx - off", wz="hz - off",
    ri="tall * max(wx, wz)", sag="0.12 * ri", tw=0.14, lap="tw * sag / min(wx, wz) + 0.004", low="ri + tw + 0.03 + sag * (off + lap) / min(wx, wz)", spring="stand == 3 ? 0 : max(h - low, 1.3 + aw)", rc="0.42 * aw", ca="0.66 * aw", ch="1.05 * aw", si="stand < 2 && cap == 0 ? 0.32 * aw : 0.15 * aw", yn="spring - 0.4 * ab0 - si - ch",
    sx_="2 * round(min(9, 0.785 * (wx + ri) / 0.35)) + 1", sz_="2 * round(min(9, 0.785 * (wz + ri) / 0.35)) + 1", gap="0.24 / ri", many="nx * (nz + 1) * (sx_ + 4) + nz * (nx + 1) * (sz_ + 4) + 32 * nx * nz + 18 * (nx + 1) * (nz + 1) > 1310 ? 1 : 0", as_="aw - 0.012",
    thin="arches < 2 ? 0 : 0.062", yf="0.788 * (ri + (arches < 2 ? 0.008 : 0.55 * tw))", ft="1 - sqrt(1 - pow((yf - 0.11) / ri, 2))", fx="off + wx * ft - 0.012", fz="off + wz * ft - 0.012", rim="arches < 2 ? as_ / 2 - 0.035 : -0.01",
    # lamps hang under the arches between one bay and the next, so that light comes from the side and shows the creases
    lz_="max(1, nz - 1)", top_="spring + ri - (nz > 1 && arches < 2 ? ad : nz > 1 ? 0 : sag)", ly="max(spring + 0.02, top_ - 1.1)")
LAMP = ["-gx + px * (i % nx + 0.5)", "ly", "nz > 1 ? -gz + pz * (floor(i / nx) + 1) : 0"]
ARCHES = "arches < 2"
vault_groin = recipe("vault_groin", "Groin vault", M + "crypts and aisles with bays of 2.5 to 5 m, halls and churches of 6 to 12 m; arches of 35 to 80 cm between the bays, webs of 12 to 30 cm; columns of 2 to 3 m in a crypt",
    ["w", "stand == 3 ? low : spring + low", "d"],
    [length("w", "Largura", "Width", 3.9, 3, 24, "x"), length("d", "Comprimento", "Length", 7, 3, 36, "z"), length("h", "Altura", "Height", 4.3, 3, 14, "y", when=STANDS), length("bay", "Tamanho de cada tramo", "Size of each bay", 3.1, 2.4, 7.5, step=0.05), ratio("tall", "Curva (1 = meio círculo)", "Curve (1 = half circle)", 1, 0.55, 1.3),
     length("band", "Largura dos arcos", "Width of the arches", 0.42, 0.28, 0.9), choice("arches", "Arcos entre os tramos", "Arches between the bays", "one", ("one", "Uma pedra", "One stone"), ("two", "Duas pedras alternadas", "Two stones by turns"), ("none", "Sem arcos", "None")),
     choice("webs", "Panos da abóbada", "Webs of the vault", "plaster", ("plaster", "Rebocados", "Plastered"), ("stones", "Pedra à vista", "Bare stone")),
     choice("stand", "Apoio", "Stands on", "mixed", ("mixed", "Colunas torcidas e lisas", "Twisted and plain columns"), ("columns", "Colunas lisas", "Plain columns"), ("piers", "Pilares", "Piers"), ("none", "Nada: para as suas paredes", "Nothing: for your own walls")),
     choice("cap", "Capitel", "Capital", "leaves", ("leaves", "Folhas entalhadas", "Carved leaves"), ("cube", "Cubo liso", "Plain cube"), when=COLUMN), switch("lamp", "Luminárias pendentes", "Hanging lamps", False),
     WEB("vault_plaster_old", "Reboco", "Plaster"), stuff("courses", "Pedra dos panos", "Stone of the webs", "vault_stone_gold", "masonry stone", "webs == 1"), STONE("worn_stone_brown", "Arcos e colunas", "Arches and columns"), STONE("worn_stone_red", "Segunda pedra", "Second stone", "second", "arches == 1"), stuff("carving", "Pedra entalhada", "Carved stone", "carved_brown", "carved stone", f"{COLUMN} && cap == 0")],
    [[web(NEAR, s, steps=2) for s in ("plaster", "stones", "back")],
     # farther off: the same points with straight pieces between them, seen from below; larger sheets from above, and for both beyond
     [[web([1, 1], s, steps=1) for s in ("plaster", "stones")], sheets([1, 1], (1, 0.8, 0.45, 0), MORE, [ABOVE]), sheets(FAR, (1, 0.62, 0), FEW, [ABOVE], ("hx", "hz"), flat=True),
      on("nx * nz < 11", sheets(FAR, (1, 0.62, 0), FEW, [BELOW], ("hx", "hz"), flat=True)), on("nx * nz > 10", sheets(FAR, (1, 0), FEW, [BELOW], ("hx", "hz"), flat=True))],
     on(ARCHES, [[arch(a, lv, "as_ - 0.02", "0.03" if lv != FAR else "0.12", "(ad - 0.012)", "stone", st, o, when=c.replace("LAST", dict(x="nz", z="nx")[a]) if c else None) for a in "xz"
          for lv, st, o, c in ((MID, 10, 1 / cos(9), "!many"), (MID, 8, 1, "many"), (FAR, 4, 1, "l == 0 || l == LAST"))],
         [voussoirs(a, ["stone", "second"], NEAR, "as_", pick="arches == 1 ? s % 2 : 0", count=f"many ? 0 : {c}", round=0.01) for a, c in (("x", "nx * (nz + 1) * sx_"), ("z", "nz * (nx + 1) * sz_"))],
         [comb(a, "second", lv, "as_", n_, count=f"{c} ? {q} : 0") for a, q in (("x", "nx * (nz + 1)"), ("z", "nz * (nx + 1)")) for lv, n_, c in ((NEAR, 17, "arches == 1 && many"), ([1, 1], 11, "arches == 1"))]]),
     # outside, the wall between two arches
     [[spandrel("wx", "nx", 0, ["-gx + px * k", "spring", "(i % 2 == 0 ? 1 : -1) * (gz - thin)"], 0.03, lv, an), spandrel("wz", "nz", 90, ["(i % 2 == 0 ? 1 : -1) * (gx - thin)", "spring", "gz - pz * k"], 0.038, lv, an)] for lv, an in ((MID, (52, 44, 36, 28, 20)), (FAR, (45,)))],
     # where no arch is, the webs grow out of one block over each support
     box("0.96 * aw", "0.55 * ri", "0.96 * aw", ["-gx + px * (i % (nx + 1))", "spring", "-gz + pz * floor(i / (nx + 1))"], "stone", ALL, count="(nx + 1) * (nz + 1)", round=0.01, when="arches == 2"),
     # seen from above: rubble and mortar fill the pockets level with the wall strips, and the outer arches are covered up to the backs of the webs
     box("x1 - x0", 0.12, "z1 - z0", ["(x0 + x1) / 2", "spring + yf - 0.108", "(z0 + z1) / 2"], "mortar_rough", MID, joined=True, let=dict(cx="-gx + px * (i % (nx + 1))", cz="-gz + pz * floor(i / (nx + 1))", x0="max(-gx - rim, cx - fx)", x1="min(gx + rim, cx + fx)", z0="max(-gz - rim, cz - fz)", z1="min(gz + rim, cz + fz)"), count="(nx + 1) * (nz + 1)"),
     [arch(a, MID, "2 * rim + 0.02", "tw + 0.024", "-0.01", "mortar_rough", 10, when=f"arches < 2 && (l == 0 || l == {last})") for a, last in (("x", "nz"), ("z", "nx"))],
     on(STANDS, column_grid()), lamps(LAMP, "top_", "nx * lz_", "lamp")],
    groin_let, over=0.05, loose=True, lights=[dict(at=[LAMP[0], "ly - 0.07", LAMP[2]], lumens="2600 * max(1, hx * hz / 2.4)", kelvin=3300, count="nx * lz_", when="lamp")], facts=[fact("bays", "Tramos", "Bays", "nx * nz"), fact("spring", "Altura do nascimento", "Height of the springing", "spring", "m")])

# ------------------------------------------------------------------ rib vault: arcs that spring together from every support, webs from rib to rib
class Arc:
    """A rib's curve: from the springing at (x, z), straight up, an arc of a circle to its crown `rise` higher at (x1, z1). Points `k` = 0 to 4 on it, and
    a section laid round it: `a` to the side, `b` outwards (below nought: hanging under the web). Its names go into the recipe's sums (`let`)."""

    halves = False

    def __init__(self, p, x, z, x1, z1, rise, also=()):
        self.p, self.x, self.z, self.flipped = p, x, z, False
        self.let = {f"{p}c": f"sqrt(({x1} - ({x})) * ({x1} - ({x})) + ({z1} - ({z})) * ({z1} - ({z})))", f"{p}u": f"({x1} - ({x})) / {p}c", f"{p}w": f"({z1} - ({z})) / {p}c", f"{p}h": rise,
                    f"{p}r": f"({p}c * {p}c + {p}h * {p}h) / (2 * {p}c)", f"{p}e": f"atan2({p}h, {p}r - {p}c)", f"{p}f": f"min({p}r / {p}h, 1.7)", **{f"{p}{f}{str(k).replace('.', '')}": f"{g}({p}e * {k / 4})" for k in (1, 2, 3, *also) for f, g in (("k", "cos"), ("s", "sin"))}}

    def out(self, k, b="0"):
        """How far along, and how high above the springing."""
        r = f"{self.p}r" if b in ("0", 0) else f"({self.p}r + {b})"
        if k == 4:
            return f"{self.p}c", f"{self.p}h" if b in ("0", 0) else f"{self.p}h + ({b}) * {self.p}f"
        if k == 0:
            return ("0", "0") if b in ("0", 0) else (f"-1 * ({b})", "0")
        n = str(k).replace(".", "")
        return f"({self.p}r - {r} * {self.p}k{n})", f"{r} * {self.p}s{n}"

    def at(self, k, a="0", b="0"):
        s, y = self.out(k, b)
        side = a not in ("0", 0)
        x, z = f"{self.x} + {self.p}u * {s}" + (f" + {self.p}w * {a}" if side else ""), f"{self.z} + {self.p}w * {s}" + (f" - {self.p}u * {a}" if side else "")
        return [x, f"spring + {y}", f"-1 * ({z})" if self.flipped else z]

    def rib(self, section, unit, at, m, levels, steps=2, rows=(0, 1, 2, 3, 4), **k):
        """The moulded rib: `section` runs from its one side under it to the other, in shares of `unit`."""
        net = [self.at(r, f"{num(a)} * {unit}" if a else "0", f"{num(b)} * {unit}") for r in rows for a, b in (section[::-1] if self.flipped else section)]
        return shell(len(section), net, 0.02, at, m, levels, steps=steps, grain="y", hide="back top bottom left right", **k)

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


def between(*arcs, levels, count, at, turn, rows=(4, 3, 2, 1, 0), above=False, skin_=0.02, **k):
    """A web that hangs from arc to arc: rows from the ridge down to the springing, the stones in courses from rib to rib. The arcs are named so that its front looks down.
    `above`: its back, in rough mortar, a web's thickness farther out: there two webs meet on the ridge without a gap."""
    arcs = arcs[::-1] if arcs[0].flipped else arcs
    crown = lambda q: [x if n != 1 else f"{x} + 1.12 * (tw - 0.02)" for n, x in enumerate(q.at(4))]  # one height for all, or a crack opens where they meet
    return shell(len(arcs), [(crown(q) if r == 4 else q.at(r, "0", "(tw - 0.02)")) if above else q.at(r) for r in rows for q in arcs], skin_ if above else "tw", at, "mortar_rough" if above else "web", levels, count=count, turn=turn, hide="front top bottom left right" if above else "back top left right", **k)


def arc_ring(arc, inner, outer, deep, at, turn, count, let, beyond=(0, 2, 4), **k):
    """Half an arch as one piece between two distances from its curve: near and medium with its arcs, far with straight pieces
    between the points `beyond` (all five, where a web of five rows lies on it)."""
    r, e = f"{arc.p}r", f"{arc.p}e"
    bow = lambda b, way: f"{way} * ({r} + {b}) * (1 - cos({e} / 8))"
    if arc.halves:  # no circle: twice the points in place of bows
        pts = [arc.out(j / 2 if j % 2 else j // 2, d) for d, line in ((inner, range(9)), (outer, range(8, -1, -1))) for j in line]
    else:
        pts = [[*arc.out(j, inner), 0, bow(inner, -1) if j < 4 else 0] for j in range(5)] + [[*arc.out(j, outer), 0, bow(outer, 1) if j else 0] for j in range(4, -1, -1)]
    far = [arc.out(j, inner) for j in beyond] + [arc.out(j, outer) for j in beyond[::-1]]
    return [prism(deep, q, at, "stone", lv, turn=turn, count=count, let=let, **k) for q, lv in ((pts, MID), (far, FAR))]


def crocket(m, levels, h, r, out, wide, at, yaw, count, let, **k):
    """A leaf of a Gothic capital: it climbs the bell, leans out and curls over at its end."""
    path = [[0, "0", f"{r} - 0.12 * {wide}"], [0, f"0.45 * {h}", f"{r} + 0.12 * {out}"], [0, f"0.86 * {h}", f"{r} + 0.62 * {out}"], [0, f"1.02 * {h}", f"{r} + {out}"], [0, f"0.84 * {h}", f"{r} + 1.22 * {out}"]]
    rings = [[f"{a} * {wide}", f"{b} * {wide}"] for a, b in ((0.55, 0.16), (0.5, 0.18), (0.36, 0.18), (0.4, 0.24), (0.2, 0.18))]
    return skin(path, rings, at, m, levels, count=count, let=let, turn=[0, yaw, 0], steps=1, hide="bottom", **k)


QUAD, SEXT, STAR = "form == 0", "form == 1", "form == 2"
AR = Arc("a", "gx", "lz", "0", "lz", "ha")  # the arch across, between two bays
DI = Arc("d", "gx", "(lz - 0.4 * bt)", "0", "0", "hc", (3.25, 3.5, 3.75))  # the diagonal
WA = Arc("w", "gx", "(lz - 0.66 * bt)", "gx", "zw", "ha")  # along the wall
MI = Arc("m", "gx", "0", "0", "0", "hc")  # six parts: the rib in the middle
WB = Arc("v", "gx", "(0.66 * bt)", "gx", "zw", "ha")
QA, QW, QM = (Arc(p, "gx", z, x1, z1, "((ha + hc) / 2 + 0.02 * lz)", () if p == "o" else (3.25, 3.5, 3.75)) for p, z, x1, z1 in (("p", "(lz - 0.2 * bt)", "0", "(lz / 2)"), ("q", "(lz - 0.53 * bt)", "(gx / 2)", "(zw / 2)"), ("o", "(0.33 * bt)", "(gx / 2)", "(zw / 2)")))
A0 = copy.copy(AR)
A0.z = "0"
# the shafts of a pier, in widths of the arch across: how far out of the wall, how far to the side, how thick
SHAFTS = [(-0.42, 0, 0.4), (-0.2, 0.5, 0.2), (-0.2, -0.5, 0.2), (0.06, 0.82, 0.15), (0.06, -0.82, 0.15)]


knob = ((-1.16, 0.12), (-1.1, 0.42), (-0.92, 0.66), (-0.72, 0.6), (-0.6, 0.72), (-0.1, 0.62))


def rib_parts():
    bay = dict(count="2 * nv", at=[0, 0, "-gz + 2 * lz * (floor(i / 2) + 0.5)"], turn=[0, "180 * (i % 2)", 0])
    webs = lambda levels, thin=False, **k: [[
        [between(*(q[0], q[2]) if thin else q, levels=levels, above=up, **bay, **k) for q in ((AR, QA, DI), (AR.mirror(), QA.mirror(), DI.mirror()), (DI, QW, WA), (DI.mirror(), QW.mirror(), WA.mirror()))],
        on(SEXT, [between(*(q[0], q[2]) if thin else q, levels=levels, above=up, **bay, **k) for q in ((WB, QM, MI), (WB.mirror(), QM.mirror(), MI.mirror()))])] for up in (False, True)]
    ribs = lambda section, levels, pick, **k: [
        A0.rib(section[0], "bt", ["0", 0, "-gz + 2 * lz * floor(i / 2)"], "stone", levels, count="2 * (nv + 1)", turn=[0, "180 * (i % 2)", 0], **k),
        [q.rib(section[1], "bd", m=pick, levels=levels, **bay, **k) for q in (DI, DI.mirror())], [q.rib(section[2], "bw", m=pick, levels=levels, **bay, **k) for q in (WA, WA.mirror())],
        on(SEXT, [MI.rib(section[1], "bd", m=pick, levels=levels, **bay, **k), [q.rib(section[2], "bw", m=pick, levels=levels, **bay, **k) for q in (WB, WB.mirror())]])]
    # the star: a rib more to the middle of each ridge, ribs along the ridges, short ones from them to the diagonals, a boss at every crossing
    line = [["-0.42 * bs", "0.1 * bs"], ["-0.38 * bs", "-0.4 * bs"], [0, "-0.84 * bs"], ["0.38 * bs", "-0.4 * bs"], ["0.42 * bs", "0.1 * bs"]]
    def short(q, d):
        """The short rib from the crown of `q` to the third point of the diagonal: straight in plan; at three places between it takes its height from the web, along the course of stones that lies there."""
        let, path = {}, []
        for a, v in (("qx", q.at(4)[0]), ("qz", q.at(4)[2]), ("ex", d.at(3)[0]), ("ez", d.at(3)[2])):
            let[a] = v
        for n, r in enumerate((3.75, 3.5, 3.25)):
            for a, p in (("a", q), ("b", d)):
                let.update({f"{a}{c}{n}": v for c, v in zip("xyz", p.at(r))})
            let.update({f"mx{n}": f"lerp(qx, ex, {(n + 1) / 4})", f"mz{n}": f"lerp(qz, ez, {(n + 1) / 4})", f"gx{n}": f"bx{n} - ax{n}", f"gz{n}": f"bz{n} - az{n}"})
            let[f"u{n}"] = f"((mx{n} - ax{n}) * gx{n} + (mz{n} - az{n}) * gz{n}) / (gx{n} * gx{n} + gz{n} * gz{n})"
            path.append([f"mx{n}", f"lerp(ay{n}, by{n}, u{n})", f"mz{n}"])
        return tube(0.01, [q.at(4), *path, d.at(3)], material="stone", levels=NEAR, points=line, let=let, **bay)
    star = [[q.rib(PLAIN, "bs", m="stone", levels=NEAR, **bay) for q in (QA, QA.mirror(), QW, QW.mirror())],
            [tube(0.01, path, material="stone", levels=MID, points=line, **bay) for path in ([DI.at(4), QA.at(4), AR.at(4)], [DI.at(4), QW.at(4), WA.at(4)])],
            [short(q, d) for q, d in ((QA, DI), (QA.mirror(), DI.mirror()), (QW, DI), (QW.mirror(), DI.mirror()))],
            [skin([[0, f"{num(b)} * {u}", 0] for b, _ in knob], [[f"{num(r)} * {u}"] * 2 for _, r in knob], [f"(i % 2 == 0 ? 1 : -1) * ({x})", y, f"-gz + 2 * lz * (floor(i / 2) + 0.5) + (i % 2 == 0 ? 1 : -1) * ({z})"], "stone", NEAR, steps=1, around=12, count="2 * nv")
             for (x, y, z), u in ((QA.at(4), "1.15 * bs"), (QW.at(4), "1.15 * bs"), (DI.at(3), "bd"), (DI.mirror().at(3), "bd"))]]
    return [on(STAR, star), webs(NEAR, steps=2), webs([1, 1], steps=1), webs(FAR, True, steps=1, rows=(4, 2, 0)),
            ribs((ROLLS, ROLL, PLAIN), NEAR, "stone"), ribs((PLAIN, PLAIN, PLAIN), [1, 1], "stone", steps=1)]


def supports():
    """Clusters of slim shafts under every springing, each with its bell of leaves, one slab over all of them; or the same capitals on a corbel in the wall."""
    n, c = "2 * (ns + 1)", dict(side="i % 2 == 0 ? 1 : -1", zk="-gz + 2 * gz * floor(i / 2) / ns", yaw="i % 2 * 180")
    at = lambda dx, y, dz: [f"side * (gx + {num(dx)} * bt)" if dx else "side * gx", y, f"zk + side * {num(dz)} * bt" if dz else "zk"]
    plan = lambda e: [["wt", f"-{num(1.02 + e)} * bt"], ["wt", f"{num(1.02 + e)} * bt"], ["-0.1 * bt", f"{num(1.02 + e)} * bt"], [f"-{num(0.5 + e)} * bt", f"{num(0.72 + e)} * bt"], [f"-{num(0.9 + e)} * bt", f"{num(0.34 + e / 2)} * bt"], [f"-{num(0.9 + e)} * bt", f"-{num(0.34 + e / 2)} * bt"], [f"-{num(0.5 + e)} * bt", f"-{num(0.72 + e)} * bt"], ["-0.1 * bt", f"-{num(1.02 + e)} * bt"]]
    slab_ = lambda e, y, h, lv, **k: prism(h, plan(e), ["side * gx", f"{y} + ({h}) / 2", "zk"], "stone", lv, let=c, count=n, turn=[-90, "yaw", 0], **k)
    low = "(stand == 1 ? spring - 0.28 * bt - hk - 1.1 * bt : 0.62 * bt)"
    out = [slab_(0.1, "spring - 0.16 * bt", "0.16 * bt", ALL, round=0.012), slab_(0.0, "spring - 0.28 * bt", "0.13 * bt", MID, round=0.02)]
    for dx, dz, r in SHAFTS:
        R, n_ = f"{num(r)} * bt", 14 if r > 0.3 else 10
        k = dict(let=c, count=n, steps=1, hide="top bottom")
        neck = "(spring - 0.28 * bt - hk)"
        # one turned body: base in two rolls, shaft, ring half way up, neck; on a corbel the shaft and its neck alone
        line = [("0.3 * bt", 0.1), ("0.4 * bt", 0.11), ("0.48 * bt", 0.03), ("0.57 * bt", 0.07), ("0.64 * bt", 0), ("0.42 * spring", 0), ("0.42 * spring + 0.1 * bt", 0.07 if r > 0.3 else 0.045), ("0.42 * spring + 0.2 * bt", 0)]
        top_ = [(f"{neck} - 0.07 * bt", 0), (f"{neck} - 0.02 * bt", 0.05 if r > 0.3 else 0.035), (f"{neck} + 0.03 * bt", 0)]
        body = lambda q: ([[0, y, 0] for y, _ in q], [[f"{R} + {num(o)} * bt" if o else R] * 2 for _, o in q])
        out += [skin(*body(line + top_), at(dx, "0", dz), "stone", NEAR, around=n_, when="stand == 0", **k), skin(*body([(low, 0)] + top_), at(dx, "0", dz), "stone", NEAR, around=n_, when="stand == 1", **k),
                skin(*body([(low, 0), (f"{neck} + 0.03 * bt", 0)]), at(dx, "0", dz), "stone", [1, 1], around=n_, when="stand < 2", **k),
                skin([[0, "0", 0], [0, "0.45 * hk", 0], [0, "0.85 * hk", 0], [0, "hk", 0]], [[f"{num(q)} * {R}"] * 2 for q in (1.0, 1.1, 1.36, 1.6)], at(dx, "spring - 0.28 * bt - hk", dz), "carving", MID, around=n_, when="stand < 2", **k)]
        turns = (-66, -22, 22, 66) if r > 0.3 else (-38, 38) if dx < 0 else (-52 if dz < 0 else 52,)
        many = len(turns)
        pick = turns[0] if many == 1 else f"{num(turns[0])} + {num(turns[1] - turns[0])} * (i % {many})"
        cl = dict(o=f"floor(i / {many})", side="o % 2 == 0 ? 1 : -1", zk="-gz + 2 * gz * floor(o / 2) / ns", yaw=f"o % 2 * 180 - 90 + {pick}")
        out.append(crocket("carving", NEAR, "hk", f"1.12 * {R}", "0.17 * bt" if r > 0.3 else "0.11 * bt", "0.4 * bt" if r > 0.3 else "0.25 * bt", at(dx, "spring - 0.28 * bt - hk", dz), "yaw", f"{many} * {n}", cl, around=6, when="stand < 2"))
    plinth = lambda e, y, h, lv, **k: prism(h, plan(e), ["side * gx", f"{y} + ({h}) / 2", "zk"], "stone", lv, let=c, count=n, turn=[-90, "yaw", 0], **k)
    out += on("stand == 0", [plinth(0.02, "0", "0.3 * bt", MID, round=0.012), plinth(0.1, "0", "0.16 * bt", NEAR, round=0.012), box("0.95 * bt + wt", "spring", "1.4 * bt", ["side * (gx + (wt - 0.95 * bt) / 2)", 0, "zk"], "stone", FAR, let=c, count=n)])
    out.append(box("wt + 0.3 * bt", "spring - 0.2 * bt", "1.5 * bt", ["side * (gx + (wt - 0.3 * bt) / 2)", 0, "zk"], "stone", MID, let=c, count=n, when="stand == 0"))
    # a corbel: the cluster is gathered into one drop
    drop = ((0, 0.07, 0.07), (0.09, 0.17, 0.16), (0.18, 0.1, 0.1), (0.28, 0.26, 0.24), (0.38, 0.3, 0.27), (0.62, 0.52, 0.48), (0.88, 0.96, 0.88), (1.0, 1.04, 0.95), (1.12, 1.0, 0.92))
    foot = "spring - 0.28 * bt - hk - 2.15 * bt"
    out += on("stand == 1", [skin([[0, f"{num(y)} * bt", 0] for y, _, _ in drop], [[f"{num(x)} * bt", f"{num(z)} * bt", "0.2 * bt"] for _, x, z in drop], ["side * gx", foot, "zk"], "stone", MID, let=c, count=n, turn=[0, "yaw - 90", 0], steps=2, around=16),
        crocket("carving", NEAR, "0.62 * bt", "0.29 * bt", "0.42 * bt", "0.62 * bt", ["side * gx", f"{foot} + 0.3 * bt", "zk"], "yaw", f"3 * {n}", dict(o="floor(i / 3)", side="o % 2 == 0 ? 1 : -1", zk="-gz + 2 * gz * floor(o / 2) / ns", yaw="o % 2 * 180 - 90 - 58 + 58 * (i % 3)"), around=8)])
    return out


LIT = dict(at=["(i % 2 == 0 ? 1 : -1) * (gx - 0.82 * bt)", "spring", "-gz + 2 * gz * floor(i / 2) / ns"], count="2 * (ns + 1)")


def lamps_up(at, count):
    """A small lamp on the slab of each capital, that throws its light up into the vault."""
    x, y, z = at
    k = dict(count=count, when="lamp")
    return [cyl(0.05, 0.09, [x, y, z], "iron_black", NEAR, top=0.065, **k), cyl(0.056, 0.006, [x, f"{y} + 0.088", z], "bulb_warm", NEAR, **k)]


def rib_backs(ar, wa, wb, mi, di, ow, od, rise, base, round_=False, plain="web"):
    """What closes it from outside: the wall between two windows and beside the end arches, and rubble in the pockets. Of the arcs: across, along the wall (two, where a middle rib `mi`
    stands between), the diagonal; `ow`, `od`: how far beside the support the last two spring; `rise`: how high the wall between them goes; `round_`: the pockets are round (trumpets); `plain`: what the walls are made of."""
    ends_ = dict(beyond=(0, 1, 2, 3, 4)) if round_ else {}
    hs = [0.82, 0.64, 0.46, 0.26]
    zs = lambda q: f"({ow} + {wa.back(f'{q} * {rise}')})"
    n = "2 * (ns + 1)"
    side = dict(side="i % 2 == 0 ? 1 : -1", k="floor(i / 2)", fore="side > 0 ? k < ns : k > 0", aft="side > 0 ? k > 0 : k < ns")  # turned half round on the other side
    left = [[f"(aft ? -1 * {zs(q)} : -0.4 * bt)", f"{q} * {rise}"] for q in hs] + [[f"(aft ? -{base} : -0.4 * bt)", "0"]]
    right = [[f"(fore ? {base} : 0.4 * bt)", "0"]] + [[f"(fore ? {zs(q)} : 0.4 * bt)", f"{q} * {rise}"] for q in hs[::-1]]
    out = [prism("wt - 0.02", [[x, y] for x, y in left + right], ["side * (gx + wt / 2)", "spring", "-gz + 2 * gz * k / ns"], plain, MID, let=side, count=n, turn=[0, "90 * side + 180", 0], grain="x")]
    # beside the first and the last arch
    out.append(prism("0.7 * bt", [["-1 * wt + 0.012", "0"], ["0.02 * bt", "0"], *[[ar.back(f"{q} * {rise}"), f"{q} * {rise}"] for q in hs[::-1]], ["-1 * wt + 0.012", f"{hs[0]} * {rise}"]], ["(i < 2 ? -1 : 1) * gx", "spring", "(i % 3 == 0 ? 1 : -1) * gz"], plain, ALL, count=4, turn=[0, "i < 2 ? 0 : 180", 0], grain="x"))
    pick = lambda line: [line[j] for j in (0, 2, 4)]
    out.append(prism("wt - 0.02", pick(left) + right[:1] + pick(right[::-1])[:2][::-1], ["side * (gx + wt / 2)", "spring", "-gz + 2 * gz * k / ns"], plain, FAR, let=side, count=n, turn=[0, "90 * side + 180", 0]))
    # over the arch along the wall, and over the first and the last one, a ring of stone closes the vault
    out.append(arc_ring(ar, "-0.12 * bt", "1.3 * tw", "0.9 * bt", ["(i < 2 ? -1 : 1) * gx", "spring", "(i % 3 == 0 ? 1 : -1) * gz"], [0, "i < 2 ? 0 : 180", 0], 4, None, **ends_))
    four = dict(sd="i % 4 < 2 ? 1 : -1", up="i % 2 == 0 ? 1 : -1", zc="-gz + 2 * lz * (floor(i / 4) + 0.5)")
    out.append(arc_ring(wa, "-0.02", "1.2 * tw", "wt", ["sd * (gx + wt / 2 - 0.004)", "spring", f"zc + up * (lz - {ow})"], [0, "90 * up", 0], "4 * nv", four, **ends_))
    if wb:
        out.append(arc_ring(wb, "-0.02", "1.2 * tw", "wt", ["sd * (gx + wt / 2 - 0.004)", "spring", f"zc + up * {ow}"], [0, "-90 * up", 0], "4 * nv", four, when=SEXT))
    # rubble and mortar fill the pockets over each support, level with the wall strips
    top, low = f"{hs[0]} * {rise}", f"({hs[0]} * {rise} - 0.1)"
    dg, ac, edge_ = f"0.95 * {di.back(low)}", f"({ar.back(low)} - 0.02)", "0.33 * bt"
    zc = f"({ow} + {wa.back(low)} - 0.02)"
    side_ = lambda on_, way: [[f"{on_} ? gx / {di.p}c * {dg} : {ac}", f"{way} * ({on_} ? {od} + (lz - {od}) / {di.p}c * {dg} : {edge_})"]]
    if round_:
        side_ = lambda on_, way: [[f"{on_} ? {num(cos(t))} * {ar.back(low)} : {ar.back(low)}", f"{way} * ({on_} ? {num(sin(t))} * {ar.back(low)} : {num(0.2 + t / 1000)} * bt)"] for t in ((75, 60, 45, 30, 15) if way > 0 else (15, 30, 45, 60, 75))]
    wall_ = [["0.02 - wt", f"-1 * (bk ? {zc} : {edge_})"], ["0.02 - wt", f"fw ? {zc} : {edge_}"]]
    lid = dict(side="i % 2 == 0 ? 1 : -1", k="floor(i / 2)", mid="form == 1 && k % 2 == 1 ? 1 : 0", fw="side > 0 ? k > 0 : k < ns", bk="side > 0 ? k < ns : k > 0")
    where = ["side * gx", f"spring + {top} + 0.012 - 0.06", "-gz + 2 * gz * k / ns"]
    whole = wall_ + side_("fw", 1) + [[ac, "0"]] + side_("bk", -1)
    for pts, c in ((whole, "!mid"), (wall_ + [[f"0.97 * {mi.back(low)}", "0"]], "mid")) if mi else ((whole, None),):
        out.append(prism(0.12, [[f"-1 * ({x})", y] for x, y in pts], where, "mortar_rough", MID, let=lid, count=n, turn=[-90, "side > 0 ? 0 : 180", 0], when=c))
    if round_:  # and from far a plain one, as wide as the coarse trumpets are at that height
        r_ = lambda q: f"({low} < 0.57 * fh ? 1.12 : 0.97) * {ar.back(low)}"
        far_ = lambda on_, way: [f"{on_} ? {r_(di)} * gx / {di.p}c : {r_(ar)}", f"{way} * ({on_} ? {r_(di)} * lz / {di.p}c : 0.25 * bt)"]
        side_ = lambda on_, way: ["0.02 - wt", f"{way} * ({on_} ? {r_(wa)} : {edge_})"]
        out.append(prism(0.12, [[f"-1 * ({x})", y] for x, y in [side_("bk", -1), side_("fw", 1), far_("fw", 1), [r_(ar), "0"], far_("bk", -1)]], where, "mortar_rough", FAR, let=lid, count=n, turn=[-90, "side > 0 ? 0 : 180", 0]))
    return out


def bosses():
    """Where the diagonals cross: a moulded ring round a hollow eye, in a collar of eight curling leaves."""
    x, y, z = "0", "spring + (form == 1 ? min(under, hc - bd * mf) : under)", "-gz + 2 * lz * (i + 0.5)"
    ring_ = ((0.84, 0.6), (0.96, 0.02), (0.86, -0.26), (0.66, -0.38), (0.48, -0.28), (0.4, 0.1), (0, 0.14))
    net = [[f"{num(r * cos(k * 22.5))} * bd" if r and abs(cos(k * 22.5)) > 1e-9 else "0", f"{num(h)} * bd", f"{num(r * sin(k * 22.5))} * bd" if r and abs(sin(k * 22.5)) > 1e-9 else "0"] for r, h in ring_ for k in range(17)]
    leaf = [(0.2, 0.7, 0.24, 0.1), (-0.12, 0.98, 0.36, 0.13), (-0.2, 1.26, 0.34, 0.15), (-0.06, 1.44, 0.26, 0.14), (0.1, 1.42, 0.12, 0.08)]
    return [shell(17, net, 0.02, [x, y, z], "stone", NEAR, steps=1, hide="back bottom", count="nv"),
            skin([[0, f"{num(h)} * bd", f"{num(r)} * bd"] for h, r, _, _ in leaf], [[f"{num(w)} * bd", f"{num(t)} * bd"] for _, _, w, t in leaf], [x, y, "-gz + 2 * lz * (floor(i / 8) + 0.5)"], "stone", NEAR, count="8 * nv", turn=[0, "45 * i + 22.5", 0], steps=1, around=8, hide="bottom"),
            cyl("0.6 * bd", "0.8 * bd", [x, f"{y} - 0.3 * bd", z], "stone", [1, 1], top="1.1 * bd", count="nv")]


rib_let = dict(
    bt="stand < 2 ? max(rib, 0.022 * h) : rib", bd="0.62 * bt", bw="0.5 * bt", bs="0.44 * bt", tw="clamp(0.02 * w, 0.12, 0.25)", wt="max(0.42 * bt, 1.35 * tw)", gx="w / 2 - wt", gz="d / 2 - 1.12 * bt",
    big="max(bay, 2 * gz / (form == 2 ? 6 : 8))", nv="max(1, round(2 * gz / (form == 1 ? 2 * big : big)))", lz="gz / nv", zw="form == 1 ? lz / 2 : 0",
    hc="tall * sqrt(gx * gx + pow(lz - 0.4 * bt, 2))", ha="max(0.955 * hc, max(gx, lz) * 1.002)", 
    ns="form == 1 ? 2 * nv : nv", hk="1.05 * bt", **AR.let, **DI.let, under="hc - bd * df", **WA.let, **MI.let, **WB.let, **QA.let, **QW.let, **QM.let,
    low="max(hc + 1.4 * tw, ha + 1.3 * tw * max(af, max(wf, vf))) + 0.02", spring="stand == 2 ? 0.28 * bt : max(h - low, stand == 1 ? 3.6 * bt : 1.5 + bt)")

vault_rib = recipe("vault_rib", "Rib vault", M + "naves of 6 to 15 m between the walls, aisles of 4 to 7 m, bays of 4 to 8 m; ribs across of 30 to 80 cm, diagonal ones a third thinner, webs of 12 to 30 cm; springing 4 to 25 m above the floor",
    ["w", "spring + low", "d"],
    [length("w", "Vão da nave", "Span of the nave", 7, 4, 16, "x"), length("d", "Comprimento", "Length", 9, 4, 48, "z"), length("h", "Altura", "Height", 9, 5, 36, "y", when="stand < 2"), length("bay", "Distância entre apoios", "Distance between supports", 4, 2.6, 9, step=0.05), ratio("tall", "Ponta dos arcos", "Point of the arches", 1.3, 1, 1.5),
     length("rib", "Largura dos arcos", "Width of the arches", 0.42, 0.26, 0.9), choice("form", "Desenho", "Pattern", "four", ("four", "Quatro panos", "Four parts"), ("six", "Seis panos", "Six parts"), ("star", "Estrela", "Star")),
     choice("stand", "Apoio", "Stands on", "shafts", ("shafts", "Feixes de colunas", "Clusters of shafts"), ("corbels", "Mísulas na parede", "Corbels on the wall"), ("none", "Nada: para as suas paredes", "Nothing: for your own walls")), switch("lamp", "Luzes sobre os capitéis", "Lights on the capitals", False),
     WEB("vault_stone_grey"), STONE("rib_stone_grey", "Nervuras e colunas", "Ribs and shafts"), stuff("carving", "Pedra entalhada", "Carved stone", "carved_warm", "carved stone", "stand < 2")],
    [rib_parts(), supports(), rib_backs(AR, WA, WB, MI, DI, "0.66 * bt", "0.4 * bt", "ha", "0.68 * bt"), bosses(), lamps_up(LIT["at"], LIT["count"])], rib_let, over="form == 2 ? 0.05 + 0.4 * bs : 0.05", loose=True, lights=[dict(at=["(i % 2 == 0 ? 1 : -1) * (gx - 1.7 * bt)", "spring + 0.35", LIT["at"][2]], lumens="2200 * max(1, gx * lz / 7)", kelvin=5800, count=LIT["count"], when="lamp")], facts=[fact("bays", "Tramos", "Bays", "nv"), fact("spring", "Altura do nascimento", "Height of the springing", "spring", "m")])

# ------------------------------------------------------------------ hyperbolic paraboloids of thin concrete: a flower of lobes, umbrellas on columns, a saddle on two points
# The flower, in each lobe (r along its axis, s across it): y = y0 + a r^2 - b s^2. With s = c r tan(half) that is y0 + q(c) r^2, and the free edge lies in a plane that leans
# out, r = r0 + m y, which gives r(c) in one step. c^2 is bent to 1 - (1 - c^2)^1.65, which is level in
# the valleys: one lobe goes over into the next without a fold.
# The glass stands under it and takes its height from the same surface.
FLOWER, UMBRELLA, SADDLE, GLAZED = "form == 0", "form == 1", "form == 2", "form == 0 && glazed"
ROUND = tuple(-c for c in (1.06, 0.82, 0.58, 0.34, 0.17, 0.07)) + (0, 0.07, 0.17, 0.34, 0.58, 0.82, 1.06)  # a lobe goes a hand beyond its valleys: there it lies in its neighbour, and no seam shows
FEWER = lambda end: (-end, -0.72, -0.36, -0.14, 0, 0.14, 0.36, 0.72, end)  # for the levels farther off
REACH = sorted({abs(c) for c in ROUND + FEWER(1) + FEWER(1.06)})
steep = lambda c: f"(fa - {num(1 - max(0, 1 - c * c) ** 1.65)} * fb)" if c else "fa"
reach = lambda c: f"reach{REACH.index(abs(c))}"
# the glass: `t` from -1 to 1 along its line, which begins and ends in the valleys where the shell is a hand high, and bulges a little outwards between them
glass_r = lambda t: f"(re + bu * (1 - {t} * {t}))"
under_shell = lambda r, s_: f"y0 + {r} * {r} * (fa - fb * (1 - pow(1 - {s_} * {s_} / ({r} * {r} * ft * ft), 1.65)))"
over_glass = lambda t: under_shell(glass_r(t), f"(sw * {t})")
glass_at = lambda t, o="o": (f"sw * {t} * cos({o}) + {glass_r(t)} * sin({o})", f"{glass_r(t)} * cos({o}) - sw * {t} * sin({o})")


def pane(k):
    """Which pane copy `k` is, and its four corners: `t` where its two uprights stand, `h` how high the shell is there."""
    return dict(l=f"floor({k} / np)", f=f"{k} % np", o="360 * l / lobes", t0="2 * f / np - 1", t1="2 * (f + 1) / np - 1", h0=over_glass("t0"), h1=over_glass("t1"), way="f == (np - 1) / 2 && (l * dn) % lobes < dn ? 1 : 0", mr=f"({glass_r('t0')} + {glass_r('t1')}) / 2", ms="sw * (t0 + t1) / 2", x0=glass_at("t0")[0], z0=glass_at("t0")[1], x1=glass_at("t1")[0], z1=glass_at("t1")[1])


def flower():
    net = lambda shares, across: [[f"{num(c * t)} * ft * {reach(c)}" if c * t else "0", f"y0 + {num(t * t)} * {steep(c)} * {reach(c)} * {reach(c)}" if t else "y0", f"{num(t)} * {reach(c)}" if t else "0"] for t in shares for c in across]
    whole = dict(count="lobes", turn=[0, "360 * i / lobes", 0])
    return [[shell(len(across), net(shares, across), "thick", [0, 0, 0], m, lv, steps=st, grain=g, hide=h + " left right bottom", **whole) for m, h, g in (("under", "back top", "y"), ("concrete", "front", None))]
            for lv, st, shares, across in ((NEAR, 4, (0, 0.36, 0.7, 1), ROUND), ([1, 1], 2, (0, 0.36, 0.7, 1), FEWER(1.06)), (FAR, 1, (0, 0.5, 1), FEWER(1)))]


def glass_front():
    """Flat panes between uprights under every lobe, level bars from upright to upright or as far as the shell lets them, two leaves of a door in the middle pane."""
    # a level bar goes from upright to upright, or into the shell: where that comes down to it, by the pane's middle and its ends
    def cut_(end, other, far):
        t = f"({end} >= yl ? 0 : hm >= yl ? 0.5 * (yl - {end}) / max(hm - {end}, 0.0001) - 0.03 : 0.47 + 0.5 * (yl - hm) / max({other} - hm, 0.0001))"
        return f"1 - {t}" if far else t
    bars = dict(j="floor(i / nl)", e="i % nl", **pane("j"), yl="e == 0 ? 0.03 : e * rows_", hm=under_shell("mr", "ms"), ta=cut_("h0", "h1", False), tb=cut_("h1", "h0", True),
                xa="x0 + (x1 - x0) * ta", za="z0 + (z1 - z0) * ta", xb="x0 + (x1 - x0) * tb", zb="z0 + (z1 - z0) * tb")
    parts = [
        # its head follows the curve of the shell: three points to a pane
        *[shell(3, [["x0", "low", "z0"], ["(x0 + x1) / 2", "low", "(z0 + z1) / 2"], ["x1", "low", "z1"], ["x0", "max(h0, low) + 0.05", "z0"], ["(x0 + x1) / 2", under_shell("mr", "ms") + " + 0.05", "(z0 + z1) / 2"], ["x1", "max(h1, low) + 0.05", "z1"]], 0.012, [0, 0, 0], "glass", lv,
              let={**pane("i"), "low": "way ? dh + 0.06 : 0.05"}, count="np * lobes", steps=st, hide="left right top bottom") for lv, st in ((NEAR, 3), ([1, 1], 1))],
        box(0.055, "tall_ + 0.05", 0.13, [glass_at("t")[0], 0, glass_at("t")[1]], "frame", MID, let=dict(t="2 * (i % (np + 1)) / np - 1", o="360 * floor(i / (np + 1)) / lobes", tall_=over_glass("t")), count="(np + 1) * lobes", turn=[0, "o + atan2(2 * bu * t, sw)", 0], hide="top bottom", when="i % (np + 1) > 0"),
        box("max(0.001, sqrt((xb - xa) * (xb - xa) + (zb - za) * (zb - za)))", 0.05, 0.1, ["(xa + xb) / 2", "yl - 0.025", "(za + zb) / 2"], "frame", MID, let=bars, count="np * lobes * nl", turn=[0, "atan2(xb - xa, zb - za) - 90", 0], hide="left right", when="max(hm, max(h0, h1)) > yl + 0.03 && tb - ta > 0.02 && !(e == 0 && way)"),
        shell(5, [[f"{num(k)} * sw" if k else "0", over_glass(num(k)) if up else "0", glass_r(num(k))] for up in (0, 1) for k in (-0.88, -0.5, 0, 0.5, 0.88)], 0.05, [0, 0, 0], "glass", FAR, count="lobes", turn=[0, "360 * i / lobes", 0], flat=True, hide="back left right top bottom")]
    side = "(i % 2 == 0 ? -1 : 1)"

    def bit(u, y, w_, h_, deep, m="frame", n=1, v="0", lv=MID, **k):
        """A piece of a door: `u` along the pane, `v` out of it; `n` of them to each door."""
        o = f"(360 * ceil(floor(i / {n}) * lobes / max(dn, 1)) / lobes)"
        return box(w_, h_, deep, [f"(rd + {v}) * sin{o} + ({u}) * cos{o}", y, f"(rd + {v}) * cos{o} - ({u}) * sin{o}"], m, lv, count=f"dn * {n}", turn=[0, o, 0], **k)
    leaf = dict(moves="door", n=2)
    parts += [bit(f"{side} * (dw / 2 + 0.03)", "0", 0.06, "dh + 0.06", 0.15, n=2, round=0.003), bit("0", "dh", "dw + 0.12", 0.07, 0.15, round=0.003),
              bit(f"{side} * dw / 4", 0.09, "dw / 2 - 0.09", "dh - 0.17", 0.012, "glass", **leaf), bit(f"{side} * dw / 4", 0.012, "dw / 2 - 0.008", 0.1, 0.045, **leaf), bit(f"{side} * dw / 4", "dh - 0.1", "dw / 2 - 0.008", 0.09, 0.045, **leaf),
              bit("(i % 4 < 2 ? -1 : 1) * dw / 4 + (i % 2 == 0 ? -1 : 1) * (dw / 4 - 0.034)", 0.012, 0.06, "dh - 0.022", 0.045, n=4, moves="door"), bit(f"{side} * 0.09", 0.75, 0.024, 0.6, 0.024, "steel_satin", v="0.055", lv=NEAR, **leaf)]
    return parts


def umbrellas():
    """Four saddles each, low over the column and level all round; the rain runs down inside the column."""
    n, at = "nux * nuz", ["-w / 2 + ux * (2 * (i % nux) + 1)", 0, "-d / 2 + uz * (2 * floor(i / nux) + 1)"]
    twice = [a.replace("i % nux", "floor(i / 2) % nux").replace("floor(i / nux)", "floor(floor(i / 2) / nux)") if isinstance(a, str) else a for a in at]
    a, b = "(ux - 0.01)", "(uz - 0.01)"
    k = dict(count=f"2 * {n}", turn=[0, "180 * (i % 2)", 0], steps=5)
    quarter = ([[0, "yu", 0], [a, "yh", 0], [0, "yh", b], [a, "yh", b]], [[0, "yh", f"-1 * {b}"], [a, "yh", f"-1 * {b}"], [0, "yu", 0], [a, "yh", 0]])
    return [[shell(2, net, "thick", twice, m, ALL, hide=f"{h} left right top bottom", **k) for net in quarter for m, h in (("under", "back"), ("concrete", "front"))],
            # the edge turned up all round
            box(f"2 * {a}", "0.16 + thick", 0.12, [twice[0], "yh - 0.01", f"{twice[2]} + (i % 2 == 0 ? 1 : -1) * ({b} - 0.06)"], "concrete", MID, count=f"2 * {n}", round=0.012), box(0.12, "0.16 + thick", f"2 * {b} - 0.24", [f"{twice[0]} + (i % 2 == 0 ? 1 : -1) * ({a} - 0.06)", "yh - 0.01", twice[2]], "concrete", MID, count=f"2 * {n}", round=0.012),
            # the column goes up into the fold of the shell, where a dome of wire keeps leaves out of the pipe
            skin([[0, 0, 0], [0, "0.5 * yu", 0], [0, "yh - (yh - yu) * (1 - 0.5 * cw / ux) * (1 - 0.5 * cw / uz) + 0.03", 0]], [["0.4 * cw", "0.4 * cw"], ["0.44 * cw", "0.44 * cw"], ["0.5 * cw", "0.5 * cw"]], at, "concrete", ALL, count=n, square=0.94, around=16, steps=1),
            lathe([["0.3 * cw", 0], ["0.29 * cw", "0.12 * cw", "0.1 * cw"], [0, "0.22 * cw"]], [at[0], "yh - (yh - yu) * (1 - 0.5 * cw / ux) * (1 - 0.5 * cw / uz) + 0.02", at[2]], "galvanised", NEAR, count=n),
            box("1.3 * cw", 0.1, "1.3 * cw", at, "concrete", MID, count=n, round=0.02)]


def saddle():
    """One sheet of straight lines between four corners, two on the ground and two in the air, its edges stiffened."""
    x, z, hi = "(w / 2 - 0.5 * eb)", "(d / 2 - 0.5 * eb)", "(h - thick - 0.25 * eb)"
    low, a = "0.55", lambda sx, y, sz: [f"{sx} * {x}", y, f"{sz} * {z}"]
    corners = [a(-1, hi, -1), a(1, low, -1), a(-1, low, 1), a(1, hi, 1)]
    rim = tube("0.5 * eb", [corners[k] for k in (0, 1, 3, 2, 0)], [0, "0.5 * thick", 0], "concrete", ALL, section="flat", thick="thick + 0.24 * eb")
    return [[shell(2, corners, "thick", [0, 0, 0], m, ALL, steps=8, hide=f"{h} left right top bottom") for m, h in (("under", "back"), ("concrete", "front"))], rim,
            # the two feet: broad below, and as high as the corner they carry
            prism("2 * eb", [["-1.9 * eb", -0.05], ["1.9 * eb", -0.05], ["1.9 * eb", 0.16], ["0.85 * eb", 0.78], ["-0.85 * eb", 0.78], ["-1.9 * eb", 0.16]], [f"(i == 0 ? 1 : -1) * ({x} - 0.45 * eb)", 0, f"(i == 0 ? -1 : 1) * ({z} - 0.45 * eb)"], "concrete", ALL, count=2, turn=[0, f"atan2({z}, {x})", 0], round=0.02)]


shell_hypar = recipe("shell_hypar", "Hyperbolic paraboloid shell", M + "flowers of eight lobes of 20 to 45 m across and 6 to 13 m high in concrete of 4 to 12 cm; umbrellas of 6 to 14 m a side on one column of 4 to 8 m; saddles of 10 to 30 m on two points",
    ["w", "h", "form == 0 ? w : d"],
    [choice("form", "Forma", "Form", "flower", ("flower", "Flor de lóbulos", "Flower of lobes"), ("umbrella", "Guarda-chuvas", "Umbrellas"), ("saddle", "Sela sobre dois pontos", "Saddle on two points")),
     length("w", "Largura", "Width", 20, 7, 48, "x"), length("d", "Comprimento", "Length", 16, 6, 48, "z", when="form > 0"), length("h", "Altura", "Height", 8, 3.6, 18, "y"), count("lobes", "Lóbulos", "Lobes", 8, 4, 12, FLOWER), angle("lean", "Quanto as bordas se inclinam para fora", "How far the edges lean out", 20, 0, 40, FLOWER),
     ratio("waist", "Altura do meio", "Height of the middle", 0.45, 0.3, 0.8, "form < 2"), length("module", "Lado de cada guarda-chuva", "Side of each umbrella", 8, 5, 16, step=0.1, when=UMBRELLA), length("thick", "Espessura da casca", "Thickness of the shell", 0.12, 0.06, 0.25),
     switch("glazed", "Vidro sob os lóbulos", "Glass under the lobes", True, FLOWER), count("doors", "Portas", "Doors", 2, 0, 12, GLAZED), stuff("concrete", "Concreto por cima", "Concrete above", "concrete_white_smooth", "stone wall plaster"), stuff("under", "Concreto por baixo", "Concrete below", "concrete_boarded_white", "stone wall plaster"), stuff("glass", "Vidro", "Glass", "glass_deep", "glass", GLAZED), stuff("frame", "Caixilhos", "Frames", "graphite", "metal paint", GLAZED)],
    [on(FLOWER, flower()), on(GLAZED, glass_front()), on(UMBRELLA, umbrellas()), on(SADDLE, saddle())],
    dict(ht="h - thick", half="180 / lobes", ft="tan(half)", fm="min(tan(lean), 0.36 * w / 2 * cos(half) / ht)",
         rt="min(w / 2 - 0.02, (w / 2 - 0.05) * cos(half) * 0.96 + fm * ht)", r0="rt - fm * ht",  # the tips or the feet, whichever stand farther out, fill the width
         y0="waist * ht", sk="0.04 * ht + 0.25", rf="r0 - fm * sk", fa="(ht - y0) / (rt * rt)", fb="fa + (y0 + sk) / (rf * rf)", fc="r0 + fm * y0",
         **{f"reach{k}": f"2 * fc / (1 + sqrt(1 - 4 * fm * {steep(c)} * fc))" for k, c in enumerate(REACH)}, ff="rf / cos(half)",
         re="rf * sqrt((y0 - 0.06) / (y0 + sk))", sw="re * ft", bu="min(re * (1 / cos(half) - 1), 0.4 * (rt - re))", np="2 * max(1, floor(sw / 1.25 + 0.2)) + 1", ym="y0 + fa * (re + bu) * (re + bu)",
         dn="glazed ? min(doors, lobes) : 0", dh="min(2.3, 0.72 * ym)", rows_="max(dh + 0.085, ym / 5)", nl="1 + min(min(4, floor(500 / (np * lobes)) - 1), floor((ym - 0.6) / rows_))", rd="re + bu * (1 - 1 / (np * np))", dw="min(1.8, 2 * sw / np - 0.2)",
         nux="max(1, round(w / module))", nuz="max(1, round(d / module))", ux="w / nux / 2", uz="d / nuz / 2", yh="h - thick - 0.17", yu="yh - max(0.25, min((1 - waist) * 0.55 * yh, 0.42 * min(ux, uz)))", cw="clamp(0.07 * min(ux, uz) + 0.2, 0.32, 0.8)", eb="clamp(0.022 * max(w, d), 0.22, 0.6)"),
    moving=[dict(id="door", name=two("Portas", "Doors"), kind="hinge", axis=[0, 1, 0], at=[f"rd * {f}(360 * ceil(floor(i / 2) * lobes / max(dn, 1)) / lobes) {s} (i % 2 == 0 ? -1 : 1) * dw / 2 * {g}(360 * ceil(floor(i / 2) * lobes / max(dn, 1)) / lobes)" if f else 0 for f, s, g in (("sin", "+", "cos"), (None, "", ""), ("cos", "-", "sin"))], each="2 * dn", open="i % 2 == 0 ? -88 : 88", seconds=1.2, when=FLOWER)],
    below="form == 0 ? sk + 0.1 : 0.06", over="form == 2 ? 1.6 * eb : 0.06", loose=True, facts=[fact("area", "Área coberta", "Area covered", "form == 0 ? 3.1416 * ff * ff : w * d", "m2")])
# ------------------------------------------------------------------ barrel vault: one curve all along the nave, a square arch of cut stone at every bay, on half columns before the wall
BA = Arc("b", "gx", "0", "0", "0", "hc", (3.98,))
OA = Arc("g", "-1 * ow", "0", "0", "0", "oh")  # the openings in the side walls: x runs along the wall there
WALLED = "stand < 2 && walls < 2"
of_side = dict(side="i % 2 == 0 ? 1 : -1")
on_line = dict(**of_side, zl="-gz + bz * floor(i / 2)")


def arc_stones(arc, ns, inner, outer, deep, at, turn, count, let, **k):
    """Half an arch stone by stone, `ns` of them, from its springing to the joint at its crown; each a hair higher or lower than its neighbours."""
    r, e = f"{arc.p}r", f"{arc.p}e"
    own = dict(s=f"i % {ns}", q=f"floor(i / {ns})", t0=f"{e} * s / {ns} + 0.24 / {r}", t1=f"{e} * (s + 1) / {ns} - 0.24 / {r}", last=f"s > {ns} - 1.5", own="0.008 * (rand(i * 7 + 3) - 0.5)")
    foot = lambda b: [f"{r} - ({r} + {b}) * cos(t0)", f"({r} + {b}) * sin(t0)"]
    head = lambda b: [f"last ? {arc.p}c - 0.003 : {r} - ({r} + {b}) * cos(t1)", f"last ? {arc.p}h + ({b}) * {arc.p}f : ({r} + {b}) * sin(t1)"]
    low = f"({inner} + own)"
    return prism(f"{deep} - 0.006 * rand(i * 5 + 1)", [[*foot(low), 0, f"-1 * ({r} + {low}) * (1 - cos((t1 - t0) / 2))"], head(low), head(outer), foot(outer)], at, "stone", NEAR, let={**own, **let}, turn=turn, count=f"{ns} * {count}", round=0.01, **k)


def barrel():
    def sheet_(b, m, hide, when=None):
        """One sheet from springing to springing and from end to end, so that plaster and courses run on over the crown; a pointed one keeps its fold between two rows close to it."""
        half_ = [BA.at(r, "0", b)[:2] for r in (0, 1, 2, 3, 3.98)]
        line = half_ + [[f"-1 * ({x})", y] for x, y in half_[::-1]]
        return shell(2, [[x, y, z] for x, y in line for z in ("0.012 - d / 2", "d / 2 - 0.012")], "tw" if b == "0" else 0.02, [0, 0, 0], m, ALL, steps=4, hide=hide, when=when)
    out = [sheet_("0", "web", "back bottom top", "webs == 0"), sheet_("0", "courses", "back bottom top", "webs == 1"), sheet_("(tw - 0.02)", "mortar_rough", "front left right bottom top")]
    # the arches: a mortar bed with its stones before it
    across = dict(at=["side * gx", "spring", "zl"], turn=[0, "90 + 90 * side", 0], count="2 * (nb + 1)")
    out += [arc_ring(BA, "0.012 - ad", "0.03", "aw - 0.03", let=on_line, beyond=(0, 1, 2, 3, 4), **across),
            arc_stones(BA, "ns_", "-1 * ad", "0.03", "aw", **{**across, "count": "2 * (nb + 1)"}, let=dict(side="q % 2 == 0 ? 1 : -1", zl="-gz + bz * floor(q / 2)"))]
    # the shoulders: wall outside, rubble up to the back of the vault
    back = lambda b, y: f"(sqrt((br + {b}) * (br + {b}) - {y} * {y}) - br)"
    line = [["0", "0"], ["wt", "0"], ["wt", "yf"], [back("0.8 * tw", "yf"), "yf"], *[[back("0.5 * tw", f"({num(q)} * yf)"), f"{num(q)} * yf"] for q in (0.78, 0.54, 0.28)]]
    out += [prism("d - 0.06", line, ["side * gx", "spring", 0], "wall_", ALL, let=of_side, count=2, turn=[0, "90 - 90 * side", 0], joined=True, grain="z"),
            box(f"wt - {back('0.7 * tw', 'yf')} - 0.03", 0.05, "d - 0.08", [f"side * (gx + (wt + {back('0.7 * tw', 'yf')}) / 2)", "spring + yf - 0.03", 0], "mortar_rough", ALL, let=of_side, count=2)]
    # the moulding on which it springs
    out.append(prism("d - 0.1", [["0.03", -0.22], ["0.03", 0], [-0.13, 0], [-0.13, -0.05], [-0.1, -0.062], [-0.055, -0.15], [-0.035, -0.17], [-0.035, -0.22]], ["side * gx", "spring", 0], "stone", MID, let=of_side, count=2, turn=[0, "90 - 90 * side", 0], grain="z"))
    return out


def side_walls():
    bay_ = dict(side="i % 2 == 0 ? 1 : -1", zc="-gz + bz * (floor(i / 2) + 0.5)")
    at, turn = ["side * (gx + wt / 2 + 0.0075)", 0, "zc"], [0, 90, 0]  # its outer face goes on in that of the shoulder above
    top = "spring"
    bow = "-1 * gr * (1 - cos(ge / 8))"
    rise = [[f"({x}) - ow", f"os_ + {y}"] for x, y in (OA.out(k) for k in range(5))]
    arch_ = [[x, y, 0, bow] for x, y in rise] + [[f"-1 * ({x})", y, 0, bow] for x, y in rise[3:0:-1]] + [["ow", "os_"]]
    wall = lambda opening: [["-0.5 * bz", 0], ["-1 * ow", 0], *opening, ["ow", 0], ["0.5 * bz", 0], ["0.5 * bz", top], ["-0.5 * bz", top]]
    far = [q[:2] for q in arch_[::2]]
    k = dict(joined=True, grain="z")
    return on(WALLED, [
        [prism("wt - 0.015", wall(q), at, "wall_", lv, let=bay_, count="walls == 0 ? 2 * nb : 0", turn=turn, **k) for q, lv in ((arch_, MID), (far, FAR))],
        box("wt - 0.015", top, "bz", at, "wall_", ALL, let=bay_, count="walls == 1 ? 2 * nb : 0", hide="top bottom", **k),
        box("wt - 0.015", top, "aw / 2 - 0.03", ["(i % 2 == 0 ? 1 : -1) * (gx + wt / 2 + 0.0075)", 0, "(i < 2 ? 1 : -1) * (gz + aw / 4 - 0.015)"], "wall_", ALL, count=4, hide="top bottom", **k),
        # the openings: a ring of stones, an impost at its springing
        on("walls == 0", [arc_stones(OA, "no_", "-0.03", "0.32", "wt + 0.03", ["side * (gx + wt / 2)", "os_", "zc + up * ow"], [0, "90 * up", 0], "4 * nb", dict(up="q % 2 == 0 ? 1 : -1", side="floor(q / 2) % 2 == 0 ? 1 : -1", zc="-gz + bz * (floor(q / 4) + 0.5)")),
            arc_ring(OA, "-0.02", "0.31", "wt + 0.018", ["side * (gx + wt / 2)", "os_", "zc + up * ow"], [0, "90 * up", 0], "4 * nb", dict(up="i % 2 == 0 ? 1 : -1", side="floor(i / 2) % 2 == 0 ? 1 : -1", zc="-gz + bz * (floor(i / 4) + 0.5)")),
            box("wt + 0.1", 0.16, 0.2, ["side * (gx + wt / 2)", "os_ - 0.16", "zc + up * (ow + 0.03)"], "stone", MID, round=0.015, count="4 * nb", let=dict(up="i % 2 == 0 ? 1 : -1", side="floor(i / 2) % 2 == 0 ? 1 : -1", zc="-gz + bz * (floor(i / 4) + 0.5)"))])])


def half_columns():
    """At every arch a half column before a flat pier, from the floor or from a corbel."""
    n, at = "2 * (nb + 1)", lambda y: ["side * cc", y, "zl"]
    k = dict(let=on_line, count=n)
    rings = lambda y0, some: ([[0, f"{y0} + {y} * rc" if y0 else f"{y} * rc", 0] for y, _ in some], [[f"{r} * rc", f"{r} * rc"] for _, r in some])
    drop = ((0, 0.1), (0.1, 0.24), (0.2, 0.15), (0.32, 0.36), (0.44, 0.4), (0.7, 0.66), (0.95, 0.98), (1.1, 1.08), (1.22, 1.0))
    four = dict(side="floor(i / 4) % 2 == 0 ? 1 : -1", zl="-gz + bz * floor(i / 8)")
    return on(COLUMN, [
        box("2 * ab", "sl", "2 * ab", at("spring - sl"), "stone", MID, round=0.012, **k),
        box("2 * ab - 0.12 * aw", "si", "2 * ab - 0.12 * aw", at("spring - sl - si"), "carving", MID, taper=0.92, hide="top", when="cap == 0", **k), box("2 * ab - 0.12 * aw", "si", "2 * ab - 0.12 * aw", at("spring - sl - si"), "stone", MID, round=0.02, hide="top", when="cap == 1", **k),
        capital(at("yn"), "ca", "rc * 1.04", "ch", n, four, few="nb < 9"),
        [box("2 * ca", "ch + 0.01", "2 * ca", at("yn"), m, [1, 1], taper=0.7, when=f"cap == {q}", **k) for q, m in enumerate(("carving", "stone"))],
        skin(*rings("yn - 0.34 * rc", ((0, 1.03), (0.2, 1.2), (0.4, 1.03))), at("0"), "stone", NEAR, steps=2, around=18, hide="top bottom", **k),
        on("stand == 0", [
            skin([[0, "1.3 * rc", 0], [0, "yn", 0]], [["1.03 * rc", "1.03 * rc"], ["rc", "rc"]], at("0"), "stone", NEAR, steps=1, around=22, hide="top bottom", **k),
            skin([[0, 0, 0], [0, "yn", 0], [0, "spring", 0]], [["1.08 * rc", "1.08 * rc"], ["rc", "rc"], ["ab", "ab"]], at("0"), "stone", FROM_MID, steps=1, around=20, hide="top bottom", **k),
            skin(*rings("", ((0.62, 1.36), (0.84, 1.5), (1.06, 1.2), (1.27, 1.26), (1.42, 1.02))), at("0"), "stone", MID, steps=2, around=16, hide="top bottom", **k),
            box("3.1 * rc", "0.34 * rc", "3.1 * rc", at("0.32 * rc"), "stone", MID, **k), box("3.7 * rc", "0.34 * rc", "3.7 * rc", at("0"), "stone", MID, round=0.012, **k),
            # the flat pier behind it
            box("0.24", "spring - 0.2", "1.16 * aw", ["side * (gx + 0.03)", 0, "zl"], "stone", ALL, round=0.01, hide="top bottom", **k)]),
        on("stand == 1", [skin([[0, f"yn - 0.3 * rc - {num(1.8 * (1.22 - y))} * rc", 0] for y, _ in drop], [[f"{num(r)} * rc"] * 2 for _, r in drop], at("0"), "stone", MID, steps=2, around=18, hide="top", **k), box("1.4 * rc", "2.4 * rc", "1.4 * rc", at("yn - 2.2 * rc"), "stone", FAR, **k),
            crocket("carving", NEAR, "1.1 * rc", "0.42 * rc", "0.45 * rc", "0.75 * rc", at("yn - 1.75 * rc"), "90 * side + 180 - 50 + 50 * (i % 3)", f"3 * {n}", dict(side="floor(i / 3) % 2 == 0 ? 1 : -1", zl="-gz + bz * floor(i / 6)"), around=8)])])


vault_barrel = recipe("vault_barrel", "Barrel vault", M + "naves of 5 to 12 m and passages of 2.5 to 4 m; square arches of 40 to 90 cm every 3 to 7 m, vaults of 15 to 30 cm; springing 3 to 14 m above the floor on walls of 60 cm to 1.50 m",
    ["w", "spring + low", "d"],
    [length("w", "Largura", "Width", 8.4, 3.2, 16, "x"), length("d", "Comprimento", "Length", 9, 3, 48, "z"), length("h", "Altura", "Height", 9, 3.6, 26, "y", when="stand < 2"), length("bay", "Distância entre arcos", "Distance between arches", 4.2, 2, 9, step=0.05),
     choice("form", "Curva", "Curve", "pointed", ("pointed", "Apontada", "Pointed"), ("round", "Meio círculo", "Half circle")), ratio("tall", "Ponta da curva", "Point of the curve", 1.15, 1.02, 1.6, "form == 0"), length("band", "Largura dos arcos", "Width of the arches", 0.6, 0.3, 1.1),
     choice("webs", "Superfície da abóbada", "Face of the vault", "plaster", ("plaster", "Rebocada", "Plastered"), ("stones", "Pedra à vista", "Bare stone")),
     choice("stand", "Os arcos descem em", "The arches stand on", "columns", ("columns", "Meias colunas", "Half columns"), ("corbels", "Mísulas", "Corbels"), ("none", "Nada: para as suas paredes", "Nothing: for your own walls")),
     choice("walls", "Paredes dos lados", "Side walls", "arcade", ("arcade", "Com arcos abertos", "With open arches"), ("solid", "Fechadas", "Closed"), ("none", "Sem paredes", "None"), when=COLUMN), choice("cap", "Capitel", "Capital", "leaves", ("leaves", "Folhas entalhadas", "Carved leaves"), ("cube", "Cubo liso", "Plain cube"), when=COLUMN),
     switch("lamp", "Luzes sobre os capitéis", "Lights on the capitals", False, COLUMN),
     only("webs == 0", WEB("vault_plaster_light", "Reboco", "Plaster")), stuff("courses", "Pedra da abóbada", "Stone of the vault", "vault_stone_pale", "masonry stone", "webs == 1"), STONE("worn_stone_pale", "Arcos e colunas", "Arches and columns"), stuff("wall_", "Paredes", "Walls", "ashlar_bodiam", "masonry stone wall plaster"), stuff("carving", "Pedra entalhada", "Carved stone", "carved_warm", "carved stone", f"{COLUMN} && cap == 0")],
    [barrel(), side_walls(), half_columns(), on("stand < 2", lamps_up(["(i % 2 == 0 ? 1 : -1) * (gx - 0.46 * aw)", "spring", "-gz + bz * floor(i / 2)"], "2 * (nb + 1)"))],
    dict(aw="min(stand < 2 ? max(band, 0.03 * h) : band, 0.19 * w)", ad="0.34 * aw", tw="clamp(0.025 * w, 0.14, 0.3)", wt="max(clamp(0.07 * w + 0.2, 0.42, 1.2), 0.66 * aw)", gx="w / 2 - wt", gz="d / 2 - aw / 2", big="max(bay, 2 * gz / 9)", nb="max(1, round(2 * gz / big))", bz="2 * gz / nb",
         hc="gx * (form == 0 ? tall : 1.0005)", **BA.let, low="hc + tw * bf + 0.04", spring="stand == 2 ? 0.24 : max(h - low, 2.7)", yf="0.6 * hc", ns_="clamp(round(br * be * 0.01745 / 0.42), 3, floor(500 / (2 * nb + 2)))",
         rc="0.4 * aw", ca="0.56 * aw", ch="0.95 * aw", ab="0.62 * aw", sl="0.16 * aw", si="0.24 * aw", yn="spring - sl - si - ch", cc="gx + 0.02 * aw",
         ow="min(bz / 2 - max(0.62 * aw + 0.36, 0.15 * bz), (spring - 2.2) / 1.25)", oh="ow * (form == 0 ? 1.2 : 1.0005)", os_="min(spring - 0.8 - oh, 0.6 * spring)", **OA.let, no_="clamp(round(gr * ge * 0.01745 / 0.36), 2, floor(300 / (4 * nb)))"),
    over="0.26 * aw + 0.02", loose=True, lights=[dict(at=["(i % 2 == 0 ? 1 : -1) * (gx - 1.2 * aw)", "spring + 0.3", "-gz + bz * floor(i / 2)"], lumens="1150 * max(1, gx * bz / 14)", kelvin=4400, count="2 * (nb + 1)", when="lamp && stand < 2")], facts=[fact("bays", "Tramos", "Bays", "nb"), fact("spring", "Altura do nascimento", "Height of the springing", "spring", "m")])

# ------------------------------------------------------------------ fan vault: half trumpets that open from every shaft, all their ribs alike, crossed by rings of small arches
class FanLine(Arc):
    """A line up the trumpet of a shaft at (gx, lz), in the direction `turn` (0: across the nave, 90: along the wall), as far as the next trumpet or the middle of the nave.
    The trumpet is a quarter of an ellipse turned about the shaft: y = fh * sin(f) at the distance fa * (1 - cos(f)). Points and offsets as in `Arc`."""

    def __init__(self, p, turn, fine=False):
        self.p, self.x, self.z, self.flipped, self.halves = p, "gx", "lz", False, fine
        steps = (0.5, 1, 1.5, 2, 2.5, 3, 3.5) if fine else (1, 2, 3)
        self.let = {f"{p}g": turn, f"{p}c": f"min(gx / max(cos({p}g), 0.0001), lz / max(sin({p}g), 0.0001))", f"{p}u": f"-1 * cos({p}g)", f"{p}w": f"-1 * sin({p}g)", f"{p}e": f"atan2(sqrt(1 - (1 - {p}c / fa) * (1 - {p}c / fa)), 1 - {p}c / fa)", f"{p}h": f"fh * sin({p}e)",
                    f"{p}f": f"min(sqrt(fh * fh * cos({p}e) * cos({p}e) + fa * fa * sin({p}e) * sin({p}e)) / (fa * sin({p}e)), 1.7)"}
        for k in steps:
            n = str(k).replace(".", "")
            self.let.update({f"{p}k{n}": f"cos({p}e * {k / 4})", f"{p}s{n}": f"sin({p}e * {k / 4})", f"{p}n{n}": f"1 / sqrt(fh * fh * {p}k{n} * {p}k{n} + fa * fa * {p}s{n} * {p}s{n})"})

    def out(self, k, b="0"):
        p, n, off = self.p, str(k).replace(".", ""), b not in ("0", 0)
        if k == 4:
            return f"{p}c", f"{p}h + ({b}) * {p}f" if off else f"{p}h"
        if k == 0:
            return (f"-1 * ({b})", "0") if off else ("0", "0")
        return f"(fa * (1 - {p}k{n})" + (f" - fh * {p}k{n} * ({b}) * {p}n{n})" if off else ")"), f"(fh * {p}s{n}" + (f" + fa * {p}s{n} * ({b}) * {p}n{n})" if off else ")")

    def back(self, h):
        return f"(fa * (1 - sqrt(1 - pow({h} / fh, 2))))"

    def stones(self, section, unit, n, at, m, count, let, half, **k):
        """The moulded arch stone by stone, `n` of them from the springing to the crown, each with its joint square to the arch. `half`: what the copy `i` does with floor(i / n)."""
        p, own = self.p, dict(s_=f"i % {n}", q_=f"floor(i / {n})", top_=f"i % {n} > {n} - 1.5", **{f"{f}{r}": f"{g}({self.p}e * (i % {n} + {r}) / {n})" for r in (0, 1) for f, g in (("ck", "cos"), ("cs", "sin"))}, **{f"cn{r}": f"1 / sqrt(fh * fh * ck{r} * ck{r} + fa * fa * cs{r} * cs{r})" for r in (0, 1)})
        net = []
        for r in (0, 1):
            for a, b in (section[::-1] if self.flipped else section):
                a, b = f"{num(a)} * {unit}", f"{num(b)} * {unit}"
                far, y = f"(fa * (1 - ck{r}) - fh * ck{r} * ({b}) * cn{r})", f"(fh * cs{r} + fa * cs{r} * ({b}) * cn{r})"
                if r:  # the last one is cut upright, where the two halves meet
                    far, y = f"(top_ ? {p}c : {far})", f"(top_ ? {p}h + ({b}) * {p}f : {y})"
                z = f"{self.z} + {p}w * {far} - {p}u * {a}"
                net.append([f"{self.x} + {p}u * {far} + {p}w * {a}", f"spring + {y}", f"-1 * ({z})" if self.flipped else z])
        return shell(len(section), net, 0.02, at, m, NEAR, steps=1, grain="y", fit=True, hide="back top bottom left right", count=f"{n} * ({count})", let={**own, **let}, turn=[0, f"180 * ({half})", 0], **k)


TC = "atan2(lz, gx)"
FAN = [FanLine("a", "0", True), FanLine("p", f"{TC} / 3"), FanLine("q", f"2 * {TC} / 3"), FanLine("d", TC), FanLine("y", f"(2 * {TC} + 90) / 3"), FanLine("v", f"({TC} + 180) / 3"), FanLine("w", "90", True)]
RINGS = (0.4, 0.6, 0.77, 0.94)  # where the rings run, in shares of the way up to the middle of the bay
ZONES = ((0, 0.4, 2, "nr"), (0.4, 0.6, 2, "nr"), (0.6, 1.1, 5.882, "(2 * nr)"))  # from where to where the picture of a panel is laid how many times upwards, how many times across: twice as many above the second ring
WAYS = 12  # directions up a quarter trumpet, the diagonal of the bay among them
TILES = {f"{n}{j}": v for j in range(WAYS + 1) for n, v in (("tq", f"{TC} * {num(j * 2 / WAYS)}" if j <= WAYS / 2 else f"{TC} + (90 - {TC}) * {num(j * 2 / WAYS - 1)}"), ("cq", f"cos(tq{j})"), ("sq", f"sin(tq{j})"), ("gq", f"min(gx / max(cq{j}, 0.0001), lz / max(sq{j}, 0.0001))"), ("eq", f"atan2(sqrt(1 - (1 - gq{j} / fa) * (1 - gq{j} / fa)), 1 - gq{j} / fa)"))}
SMOOTH = [(0.5, 0.12), (0.5, -0.1), (0.43, -0.14), (0.4, -0.24), (0.44, -0.31), (0.41, -0.41), (0.31, -0.45), (0.26, -0.56), (0.285, -0.66), (0.22, -0.71), (0.15, -0.76), (0.135, -0.87), (0.17, -0.97), (0.1, -1.08), (0, -1.1)]
GREAT = both(SMOOTH)  # the arch between two bays: fillet, hollow, roll, hollow, fillet, hollow, and the roll below
SMALL = both([(0.5, 0.14), (0.5, -0.2), (0.36, -0.3), (0.3, -0.52), (0.34, -0.68), (0.2, -0.9), (0, -0.96)])
SLIM = both([(0.5, 0.12), (0.42, -0.42), (0.18, -0.95), (0, -1.05)])
# a quarter trumpet by number: `k` counts them, two to a side; (sx, sz) say which way it opens
quarter = lambda k: dict(sx=f"{k} % 2 == 0 ? 1 : -1", sz=f"floor({k} / 2) % 2 == 0 ? 1 : -1", zc=f"-gz + 2 * lz * (floor({k} / 4) + 0.5)")
on_fan = lambda f, t: [f"sx * (gx - fa * (1 - cos({f})) * cos({t}))", f"spring + fh * sin({f})", f"zc + sz * (lz - fa * (1 - cos({f})) * sin({t}))"]



def fan_webs():
    """The trumpets from below, in three zones between rings, each a quarter round: on every one the picture of a panel lies from rib to rib and from ring to ring. And their backs."""
    bay = dict(count="2 * nv", at=[0, "spring", "-gz + 2 * lz * (floor(i / 2) + 0.5)"], turn=[0, "180 * (i % 2)", 0])
    out = []
    for levels, cols, rows in ((NEAR, 1, (6, 4, 8)), ([1, 1], 2, (3, 2, 3)), (FAR, 6, (1, 1, 2))):
        for (lo, hi, up, across), m in zip(ZONES, rows):
            for mirrored in (False, True):
                ways = range(0, WAYS + 1, cols) if mirrored else range(WAYS, -1, -cols)
                net, lay = [], []
                for r in range(m + 1):
                    for j in ways:
                        f = f"min({num(lo + (hi - lo) * r / m)} * de, eq{j})" if hi < 1 else f"(min({lo} * de, eq{j}) + {num(r / m)} * (eq{j} - min({lo} * de, eq{j})))"
                        far = f"fa * (1 - cos({f}))" if r or lo else "0"
                        z = f"lz - {far} * sq{j}"
                        net.append([f"gx - {far} * cq{j}", f"fh * sin({f})" if r or lo else "0", f"-1 * ({z})" if mirrored else z])
                        lay.append([f"{across} * {'' if mirrored else '-1 * '}tq{j} / 90", f"({f} / de - {lo}) * {num(up / (hi - lo))}"])
                out.append(shell(len(ways), net, "tw", bay["at"], "web", levels, count=bay["count"], turn=bay["turn"], steps=1, hide="back top bottom left right", points=lay))
    whole = lambda levels, lines, **k: [between(*(q.mirror() if m else q for q in part_), levels=levels, above=True, skin_=0.004, **{**bay, "at": [0, 0, bay["at"][2]]}, **k) for part_ in lines for m in (False, True)]
    # from far the back follows the coarse trumpets, a web's thickness behind them
    low = lambda r, j: f"min({r} * de, eq{j})"
    for mirrored in (False, True):
        ways, net = (WAYS, 6, 0) if mirrored else (0, 6, WAYS), []
        for r in range(5):
            for j in ways:
                f = ("0", low(0.4, j), low(0.6, j), f"(0.5 * {low(0.6, j)} + 0.5 * eq{j})", f"eq{j}")[r]
                far, y = ("-1 * tw", "0") if r == 0 else (f"gq{j}", f"fh * sin({f}) + tw * min(1 / sin({f}), 1.7)") if r == 4 else (f"(fa * (1 - cos({f})) - tw * cos({f}))", f"fh * sin({f}) + tw * sin({f})")
                z = f"lz - {far} * sq{j}"
                net.append([f"gx - {far} * cq{j}", y, f"-1 * ({z})" if mirrored else z])
        out.append(shell(3, net, 0.004, bay["at"], "mortar_rough", FAR, count=bay["count"], turn=bay["turn"], steps=1, hide="back top bottom left right"))
    return [out, whole(NEAR, (FAN[:4], FAN[3:]), steps=2), whole([1, 1], (FAN[:4], FAN[3:]), steps=1)]


def fan_ribs():
    bay = dict(count="2 * nv", at=[0, 0, "-gz + 2 * lz * (floor(i / 2) + 0.5)"], turn=[0, "180 * (i % 2)", 0])
    T, W = copy.copy(FAN[0]), FAN[6]
    T.z = "0"
    where = ["0", 0, "-gz + 2 * lz * floor(q_ / 2)"]
    out = [T.stones(GREAT, "bt", "na_", where, "stone", "2 * (nv + 1)", {}, f"floor(i / na_) % 2"), T.rib(SLIM, "bt", ["0", 0, "-gz + 2 * lz * floor(i / 2)"], "stone", [1, 1], steps=1, count="2 * (nv + 1)", turn=[0, "180 * (i % 2)", 0])]
    out += [q.stones(SMALL, "bw", "nw_", ["0", 0, "-gz + 2 * lz * (floor(q_ / 2) + 0.5)"], "stone", "2 * nv", {}, "floor(i / nw_) % 2") for q in (W, W.mirror())]
    out += [q.rib(PLAIN, "bw", m="stone", levels=[1, 1], steps=1, **bay) for q in (W, W.mirror())]
    wedge = lambda u, deep=1.0: [[f"-0.5 * {u}", f"0.25 * {u}"], [f"-0.42 * {u}", f"-{num(0.3 * deep)} * {u}"], [f"-0.2 * {u}", f"-{num(0.9 * deep)} * {u}"], [f"0.2 * {u}", f"-{num(0.9 * deep)} * {u}"], [f"0.42 * {u}", f"-{num(0.3 * deep)} * {u}"], [f"0.5 * {u}", f"0.25 * {u}"]]
    thin = lambda u: [[f"-0.5 * {u}", f"0.2 * {u}"], [0, f"-1 * {u}"], [f"0.5 * {u}", f"0.2 * {u}"]]
    square = lambda u: [[f"-0.5 * {u}", f"0.2 * {u}"], [f"-0.34 * {u}", f"-0.9 * {u}"], [f"0.34 * {u}", f"-0.9 * {u}"], [f"0.5 * {u}", f"0.2 * {u}"]]
    reach_ = "atan2(sqrt(1 - (1 - far_ / fa) * (1 - far_ / fa)), 1 - far_ / fa)"
    # the ribs that open like the sticks of a fan
    stick = dict(**quarter("floor(i / (nr - 1))"), t="90 * (i % (nr - 1) + 1) / nr", far_="min(gx / cos(t), lz / sin(t))", e=reach_)
    out += [tube(0.01, [on_fan(f"(e * {num(s)})", "t") for s in shares], [0, 0, 0], "ribs_", lv, points=line, let=stick, count="4 * nv * (nr - 1)") for shares, line, lv in (((1, 0.84, 0.66, 0.46, 0.24, 0), wedge("br"), NEAR), ((1, 0.66, 0.33, 0), square("br"), [1, 1]))]
    # and those that begin between them at the second ring
    half = dict(**quarter("floor(i / nr)"), t="90 * (i % nr + 0.5) / nr", far_="min(gx / cos(t), lz / sin(t))", e=reach_, f0=f"{RINGS[1]} * de")
    out.append(tube(0.01, [on_fan(f"(e + (f0 - e) * {num(s)})", "t") for s in (0, 0.18, 0.37, 0.57, 0.78, 1)], [0, 0, 0], "ribs_", NEAR, points=square("0.86 * br"), let=half, count="4 * nv * nr", when="e > f0 + 3"))
    # the rings, cut where the next trumpet begins
    for n, r in enumerate(RINGS):
        cut_ = dict(**quarter("i"), f=f"{r} * de", ro="fa * (1 - cos(f))", ta="ro > gx ? atan2(sqrt(ro * ro - gx * gx), gx) : 0", tb="ro > lz ? atan2(lz, sqrt(ro * ro - lz * lz)) : 90")
        in_ = lambda q, m: [q[0].replace("sx * (gx - ", "sx * (gx - 0.018 * fa - "), q[1] + " - 0.018 * fa", q[2]] if m in (5, 8) else q  # the coarse trumpets of the middle distance lie a little lower
        out += [tube(0.01, [in_(on_fan("f", f"(ta + (tb - ta) * {num(s / (m - 1))})"), m) for s in range(m)], [0, 0, 0], "ribs_", lv, points=line, let=cut_, count="4 * nv", when="tb > ta + 1") for m, line, lv in ((9 if n < 2 else 7, wedge("br", 0.8), NEAR), (5 if n < 2 else 8, [["-0.5 * br", "0.5 * br"], ["-0.36 * br", "-0.9 * br"], ["0.36 * br", "-0.9 * br"], ["0.5 * br", "0.5 * br"]], [1, 1]))]
    # ribs along the two ridges, where the trumpets meet
    ridge = lambda path, lv, **k: tube(0.01, path, [0, 0, "-gz + 2 * lz * (floor(i / 2) + 0.5)"], "ribs_", lv, points=wedge("(1.5 * br)", 0.9), count="2 * nv", turn=[0, "180 * (i % 2)", 0], **k)
    high = lambda x, z: f"spring + fh * sqrt(1 - pow(abs(1 - sqrt(({x}) * ({x}) + ({z}) * ({z})) / fa), 2))"
    along = [["0", high("gx", f"{num(s)} * lz"), f"{num(1 - s)} * lz"] for s in (1, 0.75, 0.5, 0.25, 0)]
    across = [[f"{num(1 - s)} * gx", high(f"{num(s)} * gx", "lz"), "0"] for s in (1, 0.85, 0.65, 0.42, 0.2, 0)]
    out += [ridge(along, MID), ridge(across, MID)]
    return out


def great_boss():
    """What hangs in the middle of every bay, as deep as it is wide: a moulded neck, a carved bell that opens downwards into a crown of leaves, a rosette under it and a small pendant."""
    y, z = "spring + dh", "-gz + 2 * lz * (i + 0.5)"
    body = lambda rows, m, lv, n: skin([[0, f"{num(h)} * bb", 0] for _, h in rows], [[f"{num(r)} * bb"] * 2 for r, _ in rows], [0, y, z], m, lv, steps=1, around=n, count="nv", hide="top bottom")
    ring_ = lambda n, off: dict(count=f"{n} * nv", at=[0, y, f"-gz + 2 * lz * (floor(i / {n}) + 0.5)"], turn=[0, f"{num(360 / n)} * (i % {n}) + {off}", 0])
    leaf = lambda path, rings, n, off, **k: skin([[0, f"{num(h)} * bb", f"{num(r)} * bb"] for r, h in path], [[f"{num(a)} * bb", f"{num(b)} * bb"] for a, b in rings], ring_(n, off)["at"], "stone", NEAR, steps=2, around=6, count=ring_(n, off)["count"], turn=ring_(n, off)["turn"], hide="top", **k)
    return [body(((0.62, 0.12), (0.62, -0.1), (0.74, -0.14), (0.78, -0.22), (0.7, -0.3), (0.58, -0.34)), "stone", MID, 20), body(((0.58, -0.32), (0.56, -0.55), (0.64, -0.8), (0.76, -0.98)), "carving", MID, 20),
            body(((0.74, -0.94), (0.84, -1.0), (0.86, -1.08), (0.78, -1.16), (0.6, -1.14), (0.42, -1.2), (0.24, -1.26), (0.15, -1.36), (0.2, -1.46), (0.21, -1.54), (0.13, -1.66), (0.02, -1.74)), "stone", MID, 20),
            leaf(((0.6, -0.46), (0.68, -0.7), (0.86, -0.92), (1.02, -0.98), (1.04, -0.84)), ((0.05, 0.05), (0.15, 0.06), (0.14, 0.07), (0.1, 0.07), (0.05, 0.05)), 10, 0),
            leaf(((0.2, -1.2), (0.42, -1.24), (0.62, -1.2), (0.76, -1.12)), ((0.05, 0.05), (0.14, 0.06), (0.15, 0.06), (0.05, 0.05)), 8, 22.5)]


vault_fan = recipe("vault_fan", "Fan vault", M + "chapels and cloisters of 4 to 13 m between the walls, bays of 3 to 7.5 m; ribs of 5 to 12 cm on cones that open from a shaft, arches of 30 to 70 cm between the bays, bosses of 40 cm to 1.10 m; springing 3 to 15 m above the floor",
    ["w", "spring + low", "d"],
    [length("w", "Vão entre as paredes", "Span between the walls", 8, 3.6, 15, "x"), length("d", "Comprimento", "Length", 5.3, 3.6, 28, "z"), length("h", "Altura", "Height", 9, 4.4, 28, "y", when="stand < 2"), length("bay", "Distância entre apoios", "Distance between supports", 4.4, 2.6, 8, step=0.05), ratio("tall", "Altura dos leques", "Rise of the fans", 0.78, 0.5, 1.2),
     count("ribs", "Nervuras em cada quarto de leque", "Ribs in each quarter of a fan", 7, 3, 9), length("rib", "Largura dos arcos", "Width of the arches", 0.32, 0.2, 0.7),
     choice("stand", "Apoio", "Stands on", "shafts", ("shafts", "Feixes de colunas", "Clusters of shafts"), ("corbels", "Mísulas na parede", "Corbels on the wall"), ("none", "Nada: para as suas paredes", "Nothing: for your own walls")), switch("lamp", "Luzes sobre os capitéis", "Lights on the capitals", False),
     stuff("web", "Painéis", "Panels", "fan_panel", "tracery"), stuff("ribs_", "Nervuras", "Ribs", "fan_stone_fine", "stone"), STONE("fan_stone_light", "Arcos e colunas", "Arches and shafts"), stuff("carving", "Pedra entalhada", "Carved stone", "carved_fan", "carved stone", "stand < 2")],
    [fan_webs(), fan_ribs(), supports(), rib_backs(FAN[0], FAN[6], None, None, FAN[3], "0", "0", "wh", "0.02 * bt", True, "stone"), great_boss(), lamps_up(LIT["at"], LIT["count"])],
    dict(form="0", bt="stand < 2 ? max(rib, 0.02 * h) : rib", bw="0.62 * bt", tw="clamp(0.018 * w, 0.12, 0.22)", wt="max(0.42 * bt, 1.35 * tw)", gx="w / 2 - wt", gz="d / 2 - 1.12 * bt", big="max(bay, 2 * gz / 3.4)", nv="max(1, round(2 * gz / big))", ns="nv", lz="gz / nv", hk="1.05 * bt", nr="ribs", br="clamp(0.0075 * w + 0.014, 0.045, 0.12)", bb="0.035 * w + 0.12",
         fa="1.05 * sqrt(gx * gx + lz * lz)", fh="tall * fa / 1.05", **TILES, **{k: v for q in FAN for k, v in q.let.items()}, na_="clamp(round(1.06 * sqrt(ac * ac + ah * ah) / 0.36), 7, 18)", nw_="clamp(round(1.06 * sqrt(wc * wc + wh * wh) / 0.36), 5, 14)", low="dh + 1.4 * tw + 0.02", spring="stand == 2 ? max(0.28 * bt, 1.1 * br) : max(h - low, stand == 1 ? 3.6 * bt : 1.5 + bt)"),
    over=0.05, loose=True, lights=[dict(at=["(i % 2 == 0 ? 1 : -1) * (gx - 1.7 * bt)", "spring + 0.35", LIT["at"][2]], lumens="1250 * max(1, gx * lz / 7)", kelvin=5700, count=LIT["count"], when="lamp")], facts=[fact("bays", "Tramos", "Bays", "nv"), fact("spring", "Altura do nascimento", "Height of the springing", "spring", "m")])


# ------------------------------------------------------------------ thin tile vault: shallow sails of glazed tile between flat arches, their edges trimmed; some bays open to the sky
def swell(t, s):
    """How far the vault rises over a plain barrel, in shares of the height of the arch along the wall: at the angle `t` from the springing (0 to 180), at `s` (-1 to 1) of the way from arch to arch.
    At the wall it follows the round arch there, over the middle it is a flat sail."""
    c = abs(cos(t))
    return (0.4 + 0.6 * c ** 4) * max(0, 1 - s * s) ** (0.5 + 0.5 * min(1, 1.6 * sin(t)))


def on_tile(t, s, low=0.0, z="lw"):
    """A point on the underside; `low`: that much nearer to the middle of the room."""
    lift, tail = swell(t, s), f" - {num(low)}" if low else ""
    return [times(f"(gx{tail})", cos(t)) if abs(cos(t)) > 1e-9 else "0", f"{times(f'(ha{tail})', sin(t)) if sin(t) > 1e-9 else '0'} + {num(lift)} * hw", times(z, s) if s else "0"]


OVAL = lambda a, t: [times(f"(gx - {a})", cos(t)) if abs(cos(t)) > 1e-9 else "0", times(f"(ha - {a})", sin(t)) if sin(t) > 1e-9 else "0"]
T_NEAR, T_FAR = [15 * k for k in range(13)], [0, 30, 60, 90, 120, 150, 180]
ACROSS = lambda n: [-cos(180 * k / n) for k in range(n + 1)]
OPEN, PLAIN_BAY, SKY_BAY = "stand > 0", dict(zc="-gz + bz * ((sky == 0 ? i : 2 * i) + 0.5)"), dict(zc="-gz + bz * (so + ss * i + 0.5)")
PANES, POSTS = ((31, 67), (73, 107), (113, 149)), ((67, 73), (107, 113))
# the back is cut at the same angles as the curbs of the skylights, so that nothing gapes between them
B_NEAR, B_FAR = [0, 10, 20, *[a + (b - a) * q / 3 for a, b in PANES for q in range(4)], 160, 170, 180], [0, *[q for pane_ in PANES for q in pane_], 180]


def tile_webs():
    patch = lambda ts, ss, m, lv, **k: shell(len(ss), [on_tile(t, s) for t in ts for s in ss], 0.03, [0, "spring", "zc"], m, lv, hide="back left right top bottom", **k)
    out = []
    for ts, ss, lv, st in ((T_NEAR, ACROSS(6), NEAR, 2), (T_NEAR, ACROSS(6), [1, 1], 1), (T_FAR, ACROSS(2), FAR, 1)):
        out.append(patch(ts, ss, "web", lv, steps=st, count="nb - ns", let=PLAIN_BAY))
        low = [t for t in ts if t < 31] + [31] if st > 1 else [0, 15, 31] if lv[0] == 1 else [0, 31]
        out += [patch(part_, ss, "web", lv, steps=st, count="ns", let=SKY_BAY) for part_ in (low, [180 - t for t in low[::-1]])]
    return out


def skylights():
    k = dict(count="ns", let=SKY_BAY)
    at, out = [0, "spring", "zc"], []
    side = [-1, -0.75, -0.4, 0, 0.4, 0.75, 1]
    for a, b in PANES:
        ts = [a + (b - a) * q / 3 for q in range(4)]
        for lv, s_, t_, st in ((NEAR, side, ts, 2), ([1, 1], side, ts, 1), (FAR, (-1, 0, 1), (a, b), 1)):
            out.append(shell(len(s_), [on_tile(t, s, -0.05) for t in t_ for s in s_], 0.02, at, "roof_leads", lv, steps=st, hide="left right top bottom", **k))
        mid, wide = (a + b) / 2, (b - a) / 2
        line = lambda pts, r=0.016, lv=NEAR: tube(r, [on_tile(mid + wide * u, v, -0.022) for u, v in pts], at, "lead_came", lv, section="square", **k)
        circle = [(0.5 * cos(x), 0.42 * sin(x)) for x in range(0, 361, 20)]
        out += [line(circle), line([(q, 0) for q in (-1, -0.5, 0, 0.5, 1)]), line([(0, q) for q in (-1, -0.66, -0.33, 0, 0.33, 0.66, 1)])]
        out += [line([(p * (0.98 - 0.9 * math.sin(math.radians(x))), q * (0.98 - 0.565 * (1 - math.cos(math.radians(x))))) for x in (0, 22, 45, 68, 90)]) for p in (-1, 1) for q in (-1, 1)]
        out += [line([(p * 0.985, 0.98 * q) for q in (-1, -0.6, -0.2, 0.2, 0.6, 1)], 0.028, MID) for p in (-1, 1)]
        # the curb round the glass, up to the back of the vault: along both sides, then towards both arches
        curb = lambda rows, lv: shell(2, [p for r in rows for p in r], 0.03, at, "mortar_rough", lv, steps=1, hide="back left right top bottom", **k)
        for lv, s_, t_ in ((MID, side, ts), (FAR, (-1, 0, 1), (a, b))):
            out += [curb([(on_tile(t, s), back_of(t, s)) for s in s_][::way], lv) for t, way in ((31, -1), (149, 1)) if t in (a, b)]
            out += [curb([(on_tile(t, 0.995 * s), back_of(t, s)) for t in t_][::way], lv) for s, way in ((-1, 1), (1, -1))]
    for a, b in POSTS:  # the tiled strips between them
        out += [shell(2, [on_tile(t, s, 0.03) for s in s_ for t in (b, a)], 0.09, at, "band", lv, steps=1, hide="top bottom", points=[[f"{q} * pw", times("lw", s) if s else "0"] for s in s_ for q in (-0.5, 0.5)], **k) for lv, s_ in ((MID, side), (FAR, (-1, 0, 1)))]
        out += [shell(2, [back_of(t, s) for s in s_ for t in (a, b)], 0.06, at, "mortar_rough", lv, steps=1, hide="back top bottom", **k) for lv, s_ in ((MID, side), (FAR, (-1, 0, 1)))]
        out += [shell(2, [p for s in s_[::-w] for p in (on_tile(t, s, -0.02), back_of(t, s))], 0.03, at, "mortar_rough", lv, steps=1, hide="back left right top bottom", **k) for t, w in ((a, -1), (b, 1)) for lv, s_ in ((MID, side), (FAR, (-1, 0, 1)))]
    return out


def back_of(t, s):
    """The same on the back: smoother than below, thickest beside the arches."""
    c = abs(cos(t))
    lift = 0.4 + 0.6 * c ** 4 - 0.16 * sin(t) * s * s
    return [times("(gx + tb)", cos(t)) if abs(cos(t)) > 1e-9 else "0", f"{times('ha', sin(t)) if sin(t) > 1e-9 else '0'} + {num(lift)} * hw + tb", times("(bz / 2)", s) if s else "0"]


def tile_backs():
    out = []
    for ts, ss, lv in ((B_NEAR, (1, 0.5, 0, -0.5, -1), MID), (B_FAR, (1, 0, -1), FAR)):
        net = lambda part_: [back_of(t, s) for t in part_ for s in ss]
        k = dict(steps=1, hide="back left right top bottom")
        out.append(shell(len(ss), net(ts), 0.03, [0, "spring", "zc"], "mortar_rough", lv, count="nb - ns", let=PLAIN_BAY, **k))
        low = [t for t in ts if t <= 31]
        edge = (1, 0.75, 0.4, 0, -0.4, -0.75, -1) if lv is MID else ss  # as the curb that meets it
        out += [shell(len(edge), [back_of(t, s) for t in part_ for s in edge], 0.03, [0, "spring", "zc"], "mortar_rough", lv, count="ns", let=SKY_BAY, **k) for part_ in (low, [180 - t for t in low[::-1]])]
    # over the first and the last arch it runs on to the end
    out += [shell(2, [[*back_of(t, 1)[:2], z] for t in ts for z in ("0.5 * bw", "-0.03")], 0.03, [0, "spring", "side * gz"], "mortar_rough", lv, steps=1, count=2, let=of_side, turn=[0, "90 - 90 * side", 0], hide="back left right top bottom") for ts, lv in ((B_NEAR, MID), (B_FAR, FAR))]
    # the shoulders: a flat bed of mortar out to the walls
    out.append(box("wt - tb + 0.02", 0.05, "d - 0.02", ["side * (w / 2 - (wt - tb + 0.02) / 2 - 0.01)", "spring + hw + tb - 0.045", 0], "mortar_rough", ALL, count=2, let=of_side))
    return out


def tile_arches():
    at, k = [0, "spring", "-gz + bz * i"], dict(count="nb + 1")
    out = []
    for ts, lv, st in ((T_NEAR, NEAR, 2), (T_NEAR, [1, 1], 1), (T_FAR, FAR, 1)):
        plain = dict(steps=st, hide="back left right top bottom", **k)
        out.append(shell(2, [[*OVAL("bd", t), z] for t in ts for z in ("-0.5 * bw", "0.5 * bw")], 0.03, at, "band", lv, points=[[u, times("la", t / 180) if t else "0"] for t in ts for u in ("-0.5 * bw", "0.5 * bw")], **plain))
    # its cheeks between two bays, and the ends of the whole: bricks on end that all point to the middle
    for ts, lv, st in ((T_NEAR, NEAR, 2), (T_NEAR, [1, 1], 1), (T_FAR, FAR, 1)):
        for way in (1, -1):
            edge = [("bd", "0"), ("-0.12", "bd + 0.12")][::way]
            out.append(shell(2, [[*OVAL(e, t), f"{way} * 0.5 * bw"] for t in ts for e, _ in edge], 0.03, at, "trim", lv, steps=st, points=[[u if way > 0 else f"-1 * ({u})", times("la", t / 180) if t else "0"] for t in ts for _, u in edge], hide="back left right top bottom", **k))
    for ts, bs, lv in ((T_NEAR, B_NEAR, MID), (T_FAR, B_FAR, FAR)):
        outer = [["gx + rd + 0.02", "0"], ["gx + rd + 0.02", "hw + tb - 0.04"], *[back_of(t, 1)[:2] for t in bs[1:-1]], ["-1 * (gx + rd + 0.02)", "hw + tb - 0.04"], ["-1 * (gx + rd + 0.02)", "0"]]
        out.append(prism("0.35 * bw", outer + [OVAL("0.004", t) for t in ts[::-1]], [0, "spring", "side * (gz + 0.325 * bw - 0.012)"], "wall_", lv, count=2, let=of_side, joined=True, grain="z"))
    return out


def tile_walls():
    """Along the walls: a niche in every bay under an arch of its own, or an opening from the floor; what stands below."""
    k = dict(count="2 * nb", let=dict(side="i % 2 == 0 ? 1 : -1", zc="-gz + bz * (floor(i / 2) + 0.5)"))
    at, turn = lambda x: [f"side * ({x})", "spring", "zc"], [0, "90 - 90 * side", 0]
    arc = lambda a, p: [times(f"(lw - tr + {a})" if a != "0" else "(lw - tr)", cos(p)) if abs(cos(p)) > 1e-9 else "0", times(f"(hb + {a})" if a != "0" else "hb", sin(p)) if sin(p) > 1e-9 else "0"]
    out = []
    for n, lv, st in ((6, NEAR, 2), (6, [1, 1], 1), (4, FAR, 1)):
        ps = [180 * q / n for q in range(n + 1)]
        # written for the wall at +x: the ring faces -x, the soffit the middle of the arch
        out.append(shell(2, [[0, arc(a, p)[1], arc(a, p)[0]] for p in ps for a in ("0", "(tr + 0.02)")], 0.03, at("gx - 0.014"), "trim", lv, steps=st, points=[[u, times("ln", p / 180) if p else "0"] for p in ps for u in ("0", "tr + 0.02")], turn=turn, hide="back left right top bottom", **k))
        out.append(shell(2, [[x, arc("0", p)[1], arc("0", p)[0]] for p in ps for x in ("deep", "-0.014")], 0.03, at("gx"), "trim", lv, steps=st, points=[[u, times("ln", p / 180) if p else "0"] for p in ps for u in ("-1 * deep", "0")], turn=turn, hide="back left right top bottom", **k))
        out.append(shell(2, [[0, arc(a, p)[1], arc(a, p)[0]] for p in ps for a in ("tr", "0")], 0.03, at("w / 2 + 0.012"), "trim", lv, steps=st, points=[[u, times("ln", p / 180) if p else "0"] for p in ps for u in ("-1 * tr", "0")], turn=turn, hide="back", when=OPEN, **k))
        hole = [[x, f"spring + {y}"] for x, y in (arc("0.004", p) for p in ps[::-1])]
        out.append(prism("wo", [["-0.5 * bz", "0"], ["-1 * (lw - tr + 0.004)", "0"], *hole, ["lw - tr + 0.004", "0"], ["0.5 * bz", "0"], ["0.5 * bz", "spring + hw + tb - 0.02"], ["-0.5 * bz", "spring + hw + tb - 0.02"]], ["side * (w / 2 - wo / 2)", 0, "zc"], "wall_", lv if lv != NEAR else NEAR, turn=[0, 90, 0], joined=True, grain="z", when=OPEN, **k))
    ends = dict(count=4, let=dict(side="i % 2 == 0 ? 1 : -1", far_="i < 2 ? 1 : -1"))
    out.append(box("wo", "spring + hw + tb - 0.02", "0.5 * bw - 0.012", ["side * (w / 2 - wo / 2)", 0, "far_ * (gz + 0.25 * bw - 0.006)"], "wall_", ALL, joined=True, grain="z", when=OPEN, hide="bottom", **ends))
    two_ = dict(count=2, let=of_side)
    out += on("stand == 0", [box("wo", "spring + hw + tb - 0.02", "d - 0.024", ["side * (w / 2 - wo / 2)", 0, 0], "wall_", ALL, joined=True, grain="z", hide="bottom", **two_),
        box("bd + rd + 0.02", "spring - 0.1", "d - 0.024", ["side * (gx + (rd + 0.02 - bd) / 2)", 0, 0], "wall_", ALL, joined=True, grain="z", hide="bottom top", **two_),
        prism("d", [["0.05 - rd - 0.05", "0"], ["bd - 0.02", "0"], ["bd + 0.015", "0.02"], ["bd + 0.04", "0.045"], ["bd + 0.045", "0.085"], ["bd + 0.03", "0.1"], ["0.05 - rd - 0.05", "0.1"]], ["side * gx", "spring - 0.1", 0], "ledge", MID, turn=[0, "90 + 90 * side", 0], **two_),
        box("bd + 0.045 + rd", 0.1, "d", ["side * (gx + (rd - bd - 0.045) / 2)", "spring - 0.1", 0], "ledge", FAR, **two_)])
    pier = dict(count="2 * (nb + 1)", let=dict(side="i % 2 == 0 ? 1 : -1", g="floor(i / 2)", z0="g == 0 ? -0.5 * bw + 0.012 : -0.5 * bw - tr", z1="g == nb ? 0.5 * bw - 0.012 : 0.5 * bw + tr"))
    z = "-gz + bz * g + (z0 + z1) / 2"
    out += on("stand == 1", [box("bd + rd + 0.02", "spring - 0.1", "z1 - z0", ["side * (gx + (rd + 0.02 - bd) / 2)", 0, z], "wall_", ALL, joined=True, grain="z", hide="bottom top", **pier),
        box("bd + rd + 0.06", 0.12, "z1 - z0 + 0.08", ["side * (gx + (rd - bd - 0.02) / 2)", "spring - 0.12", z], "ledge", ALL, round=0.02, **pier),
        box("wt + bd + 0.05", 0.3, "z1 - z0 + 0.06", ["side * (gx + (wt - bd) / 2)", 0, z], "ledge", ALL, round=0.012, hide="bottom", **pier)])
    return out


def bowl_lamp():
    """The lamp of such halls: a turned body on a rod, four bent arms, bare bulbs that hang."""
    crown = "(spring + ha + 0.4 * hw)"
    at = lambda y: [0, f"{crown} - drop + {y}", "zc"]
    k = dict(count="nb - ns", let=PLAIN_BAY)
    arm = [(0.1, 0.02), (0.24, 0.0), (0.36, 0.09), (0.47, 0.13), (0.56, 0.07), (0.58, -0.02)]
    four = dict(count="4 * (nb - ns)", let=dict(yaw="45 + 90 * (i % 4)", zc="-gz + bz * ((sky == 0 ? floor(i / 4) : 2 * floor(i / 4)) + 0.5)"))
    tip = lambda y: [f"{num(0.58)} * lk * cos(yaw)", f"{crown} - drop + {y}", f"zc - {num(0.58)} * lk * sin(yaw)"]
    body = [[0, -0.2], [0.05, -0.19], [0.08, -0.15], [0.1, -0.13, 0.01], [0.16, -0.06], [0.175, 0.02], [0.15, 0.1], [0.07, 0.15], [0.085, 0.18], [0.04, 0.2], [0.03, 0.3], [0, 0.3]]
    drop_ = [[0, 0.0], [0.02, -0.005], [0.034, -0.05], [0.03, -0.085], [0, -0.105]]
    scale = lambda pts: [[f"{x} * lk", f"{y} * lk", *r] for x, y, *r in pts]
    return on("lamp", [lathe(scale(body), at("0"), "metal", MID, **k), box("0.3 * lk", "0.4 * lk", "0.3 * lk", at("-0.18 * lk"), "metal", FAR, **k), cyl("0.018 * lk + 0.004", "drop - 0.28 * lk", at("0.28 * lk"), "metal", ALL, **k), lathe(scale([[0, -0.06], [0.05, -0.055], [0.11, -0.02], [0.13, 0.03], [0, 0.03]]), [0, crown, "zc"], "metal", MID, **k),
        tube("0.016 * lk", [[f"{x} * lk", f"{y} * lk", 0] for x, y in arm], [0, f"{crown} - drop", "zc"], "metal", MID, turn=[0, "yaw", 0], bend=0.1, **four),
        lathe(scale([[0.0, 0.02], [0.03, 0.015], [0.036, -0.04], [0.0, -0.04]]), tip("-0.02 * lk"), "metal", NEAR, **four), lathe(scale(drop_), tip("-0.06 * lk"), "bulb_warm", MID, **four), lathe(scale(drop_), at("-0.2 * lk"), "bulb_warm", MID, **k)])


vault_catalan = recipe("vault_catalan", "Thin tile vault", M + "halls and stations of 5 to 15 m between the walls, shallow vaults of two to four layers of tiles of 15 by 30 cm, 8 to 20 cm together; tiled arches of 40 to 80 cm every 3 to 6 m; springing 1.2 to 4 m above the floor",
    ["w", "spring + low", "d"],
    [length("w", "Largura", "Width", 9, 4.5, 16, "x"), length("d", "Comprimento", "Length", 9.4, 3.2, 40, "z"), length("h", "Altura", "Height", 5.7, 3.2, 14, "y", when="stand < 2"), length("bay", "Distância entre os arcos", "Distance between the arches", 4.4, 2.6, 7, step=0.05), length("bw", "Largura dos arcos", "Width of the arches", 0.55, 0.35, 0.9), ratio("tall", "Curvatura", "Rise", 0.75, 0.3, 1),
     choice("stand", "Laterais", "Sides", "walls", ("walls", "Paredes com nichos", "Walls with niches"), ("piers", "Pilares e arcos abertos", "Piers and open arches"), ("none", "Nada: para os seus pilares", "Nothing: for your own piers")),
     choice("sky", "Claraboias", "Skylights", "some", ("none", "Nenhuma", "None"), ("some", "Um tramo sim, outro não", "Every other bay"), ("all", "Em todos os tramos", "In every bay")), switch("lamp", "Lustres", "Hanging lamps", True),
     stuff("web", "Tijoleta", "Vault tiles", "herring_brown", "tile masonry"), stuff("band", "Face dos arcos", "Face of the arches", "band_checker", "tile masonry plaster"), stuff("trim", "Bordas", "Edges", "brick_umber", "masonry tile plaster"), stuff("wall_", "Paredes", "Walls", "brick_buff", "masonry stone plaster"), stuff("ledge", "Soleira", "Ledge", "rib_stone_pale", "stone", "stand < 2"), stuff("metal", "Lustre", "Lamp", "brass", "metal paint", "lamp")],
    [tile_webs(), skylights(), tile_backs(), tile_arches(), tile_walls(), bowl_lamp()],
    dict(wt="clamp(0.03 * w + 0.25, 0.4, 0.75)", rd="0.45 * wt", wo="wt - rd", deep="stand == 0 ? rd + 0.01 : wt + 0.012", gx="w / 2 - wt", gz="(d - bw) / 2", nb="clamp(round(2 * gz / bay), 1, 9)", bz="2 * gz / nb", lw="(bz - bw) / 2", bd="0.1 + 0.18 * bw", tr="clamp(0.09 * lw, 0.1, 0.24)", tb="0.14",
         ha="tall * gx", hb="min(0.8 * (lw - tr), 0.5 * ha)", hw="hb + tr", la="pi * sqrt((gx * gx + ha * ha) / 2)", pw="0.105 * (gx + ha) / 2", ln="pi * sqrt(((lw - tr) * (lw - tr) + hb * hb) / 2)", low="ha + 0.4 * hw + tb", spring="stand == 2 ? 0.02 : max(h - low, 0.9)", ns="sky == 0 ? 0 : sky == 2 ? nb : max(1, floor(nb / 2))", so="sky == 2 || nb == 1 ? 0 : 1", ss="sky == 2 ? 1 : 2", lk="clamp(0.09 * w, 0.6, 1.15)", drop="clamp(0.32 * (spring + ha), 0.75 * lk, 2.2)"),
    over=0.06, loose=True, lights=[dict(at=[0, "spring + ha + 0.4 * hw - drop - 0.42 * lk", PLAIN_BAY["zc"]], lumens="1900 * max(0.6, gx * bz / 18)", kelvin=5000, count="nb - ns", when="lamp")], facts=[fact("bays", "Tramos", "Bays", "nb"), fact("spring", "Altura do nascimento", "Height of the springing", "spring", "m")])


save(vault_groin, vault_rib, shell_hypar, vault_barrel, vault_fan, vault_catalan)
