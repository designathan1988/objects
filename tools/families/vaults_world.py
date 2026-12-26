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


def sheets(levels, shares):
    """The webs from farther off: each one bent sheet between the arch and the middle, its rows at these shares of the way out; one seen from below, one from above."""
    out = []
    for h, m, more in (("back", None, ""), ("front", "mortar_rough", " + tw - 0.02")):
        for f, (a, b) in enumerate((("wx", "wz"), ("wz", "wx"))):
            a_, b_, r_ = (f"({q}{more})" if more else q for q in (a, b, "ri"))
            net = [[times(a_, -s * v), f"spring + {times(r_, math.sqrt(max(0, 1 - (s * v) ** 2)))} - {times('sag', 1 - v)}", f"{num(v)} * {b_}" + (" + off + lap" if v == 1 and not more else " + lap" if v == 1 else "")] for v in shares for s in (-1, -0.72, 0, 0.72, 1)]
            for mat, c in ((m, None),) if m else (("web", "webs == 0"), ("courses", "webs == 1")):
                out.append(shell(5, net, "tw" if not more else 0.02, ["-gx + px * (b % nx + 0.5)", 0, "-gz + pz * (floor(b / nx) + 0.5)"], mat, levels, let=dict(b="floor(i / 2)"), count="2 * nx * nz", turn=[0, f"{90 * f} + 180 * (i % 2)", 0], hide=h + " left right top" + ("" if h == "back" and levels != FAR else " bottom"), steps=1, when=c))
    return out


def spot(along, g, l):
    """Where an arch has its middle: place `g` in its row, on the line `l`."""
    return [f"-gx + px * ({g} + 0.5)", "spring", f"-gz + pz * {l}"] if along == "x" else [f"-gx + px * {l}", "spring", f"-gz + pz * ({g} + 0.5)"]


def arch(along, levels, width, d_out, d_in, m, steps, out=1, **k):
    """The arches of the grid that span x or z, each one ring. `out`: its inner edge so much farther out, for the chords of a coarse one would show under its stones."""
    h, a, b, turn = GRID[along]
    return prism(width, ring(f"({h} + {d_out})", f"(ri + {d_out})", f"{num(out)} * ({h} - {d_in})", f"{num(out)} * (ri - {d_in})", "0", "180", steps), spot(along, "g", "l"), m, levels, let=dict(g=f"i % {a}", l=f"floor(i / {a})"), count=f"{a} * ({b} + 1)", turn=[0, turn, 0], **k)


def voussoirs(along, m, levels, width, proud, share, **k):
    """The same arches stone by stone, an odd number of them, all of one width; each lies a hair higher or lower than its neighbours."""
    h, a, b, turn = GRID[along]
    ns = "s" + along + "_"
    let = dict(s=f"i % {ns}" if share == 1 else f"2 * (i % {share}) + 1", q=f"floor(i / {ns if share == 1 else share})", g=f"q % {a}", l=f"floor(q / {a})", a0=f"180 * s / {ns} + gap", a1=f"180 * (s + 1) / {ns} - gap", am="(a0 + a1) / 2", e="1 - cos((a1 - a0) / 2)", own="0.007 * (rand(i * 7 + 3) - 0.5)")
    ox, oy, ix, iy = f"({h} + 0.03)", "(ri + 0.03)", f"({h} - ad - {proud} + own)", f"(ri - ad - {proud} + own)"
    bow = lambda x, y: f"e * sqrt(pow({x} * abs(cos(am)), 2) + pow({y} * sin(am), 2))"
    pts = [[f"{ox} * cos(a0)", f"{oy} * sin(a0)"], [f"{ox} * cos(a1)", f"{oy} * sin(a1)"], [f"{ix} * cos(a1)", f"{iy} * sin(a1)", 0, f"-({bow(ix, iy)})"], [f"{ix} * cos(a0)", f"{iy} * sin(a0)"]]
    return prism(f"{width} + 2 * {proud} - 0.006 * rand(i * 5 + 1)", pts, spot(along, "g", "l"), m, levels, let=let, turn=[0, turn, 0], **k)


def comb(along, m, levels, width, **k):
    """The stones of the second kind of a whole arch in one part, eight of them, joined by a hair along its back: for halls with very many arches."""
    h, a, b, turn = GRID[along]
    p = lambda j, q: [f"({h} {q}) * {num(cos(180 * j / 17))}", f"(ri {q}) * {num(sin(180 * j / 17))}"]
    pts = [p(j * 17 / 10, "+ 0.05") for j in range(11)] + [p(j, "- ad - 0.003" if s % 2 else "+ 0.02") for s in range(16, -1, -1) for j in (s + 1, s)]
    return prism(f"{width} + 0.005", pts, spot(along, "g", "l"), m, levels, let=dict(g=f"i % {a}", l=f"floor(i / {a})"), turn=[0, turn, 0], **k)


def capital(at, a, rn, h, count, let):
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
            prism(0.05, arc, [f"{at[0]} + ({a} - 0.005) * sin(o)", at[1], f"{at[2]} + ({a} - 0.005) * cos(o)"], "stone", NEAR, let={**let, "o": "i % 4 * 90"}, count=f"4 * ({count})", turn=[0, "o", 0], round=0.006, when=f"{COLUMN} && cap == 1 && nx * nz < 13")]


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
        box("2 * ca", "ch + 0.01", "2 * ca", at("yn"), "stone", FROM_MID, taper=0.66, when=COLUMN, **k),
        skin(*rings("yn - 0.34 * rc", ((0, 1.03), (0.2, 1.2), (0.4, 1.03))), at("0"), "stone", NEAR, steps=2, around=16, hide="top bottom", when=COLUMN, **k),
        skin([[0, "1.3 * rc", 0], [0, "yn", 0]], [["1.04 * rc", "1.04 * rc"], ["rc", "rc"]], at("0"), "stone", ALL, steps=1, around=20, hide="top bottom", when=f"{COLUMN} && !({twisted})", **k),
        skin([[0, "1.3 * rc", 0], [0, "0.5 * (yn + 1.3 * rc)", 0], [0, "yn", 0]], [["1.12 * rc", "1.12 * rc", 0, 0.24], ["1.1 * rc", "1.1 * rc", 0, 0.24], ["1.08 * rc", "1.08 * rc", 0, 0.24]], at("0"), "stone", ALL, steps=8, folds=6, twist="min(380, 36 * (yn - 1.3 * rc) / rc)", around=24, hide="top bottom", when=twisted, **k),
        skin(*rings("0", ((0.62, 1.36), (0.84, 1.5), (1.06, 1.2), (1.27, 1.26), (1.42, 1.02))), at("0"), "stone", NEAR, steps=2, around=16, hide="top bottom", when=COLUMN, **k),
        skin(*rings("0", ((0.62, 1.5), (1.42, 1.05))), at("0"), "stone", [1, 1], steps=1, around=12, hide="top bottom", when=COLUMN, **k),
        box("3.1 * rc", "0.34 * rc", "3.1 * rc", at("0.32 * rc"), "stone", MID, when=COLUMN, **k), box("3.7 * rc", "0.34 * rc", "3.7 * rc", at("0"), "stone", MID, round=0.012, when=COLUMN, **k),
        # pier
        box("aw", "spring - 0.4 * ab0", "aw", at("0"), "stone", ALL, round=0.012, hide="top bottom", when=PIER, **k), box("aw + 0.16", 0.34, "aw + 0.16", at("0"), "stone", MID, round=0.02, when=PIER, **k), box("aw + 0.07", 0.42, "aw + 0.07", at("0"), "stone", NEAR, round=0.02, when=PIER, **k)]


def spandrel(w, many, turn, at, less, levels, angles):
    """The wall between two arches on the outside, over each column; at a corner it goes on to the edge. Its edges lie within the thickness of arch or web."""
    side = [(num(1 - cos(a)), num(sin(a))) for a in angles]
    end, o = f"(arches < 2 ? (as_ - {less}) / 2 : 0.02)", "(arches < 2 ? 0.008 : 0.55 * tw)"
    x, y = lambda c: f"off + {w} * {c} - {o} * (1 - {c})", lambda q: f"(ri + {o}) * {q}"
    last = len(side) - 1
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
     [sheets([1, 1], (1, 0.92, 0.7, 0.36, 0.01)), sheets(FAR, (1, 0.02))],
     on(ARCHES, [[arch(a, lv, "as_ - 0.02", "0.03", "(ad - 0.012)", "stone", st, o, when=c.replace("LAST", dict(x="nz", z="nx")[a]) if c else None) for a in "xz"
          for lv, st, o, c in ((NEAR, 8, 1 / cos(11.25), None), ([1, 1], 12, 1, "!many"), ([1, 1], 7, 1, "many"), (FAR, 3, 1, "l == 0 || l == LAST"))],
         [voussoirs(a, ["stone", "second"], NEAR, "as_", "0", 1, pick="arches == 1 ? s % 2 : 0", count=f"many ? 0 : {c}", round=0.01) for a, c in (("x", "nx * (nz + 1) * sx_"), ("z", "nz * (nx + 1) * sz_"))],
         [voussoirs(a, "second", [1, 1], "as_", "0.004", f"(({s} - 1) / 2)", count=f"arches == 1 && !many ? {c} * ({s} - 1) / 2 : 0") for a, s, c in (("x", "sx_", "nx * (nz + 1)"), ("z", "sz_", "nz * (nx + 1)"))],
         [comb(a, "second", MID, "as_", count=f"arches == 1 && many ? {c} : 0") for a, c in (("x", "nx * (nz + 1)"), ("z", "nz * (nx + 1)"))]]),
     # outside, the wall between two arches
     [[spandrel("wx", "nx", 0, ["-gx + px * k", "spring", "(i % 2 == 0 ? 1 : -1) * (gz - thin)"], 0.03, lv, an), spandrel("wz", "nz", 90, ["(i % 2 == 0 ? 1 : -1) * (gx - thin)", "spring", "gz - pz * k"], 0.038, lv, an)] for lv, an in ((MID, (52, 44, 36, 28, 20)), (FAR, (52, 28)))],
     # where no arch is, the webs grow out of one block over each support
     box("0.96 * aw", "0.55 * ri", "0.96 * aw", ["-gx + px * (i % (nx + 1))", "spring", "-gz + pz * floor(i / (nx + 1))"], "stone", ALL, count="(nx + 1) * (nz + 1)", round=0.01, when="arches == 2"),
     # seen from above: rubble and mortar fill the pockets level with the wall strips, and the outer arches are covered up to the backs of the webs
     box("x1 - x0", 0.12, "z1 - z0", ["(x0 + x1) / 2", "spring + yf - 0.108", "(z0 + z1) / 2"], "mortar_rough", MID, joined=True, let=dict(cx="-gx + px * (i % (nx + 1))", cz="-gz + pz * floor(i / (nx + 1))", x0="max(-gx - rim, cx - fx)", x1="min(gx + rim, cx + fx)", z0="max(-gz - rim, cz - fz)", z1="min(gz + rim, cz + fz)"), count="(nx + 1) * (nz + 1)"),
     [arch(a, MID, "2 * rim + 0.02", "tw + 0.022", "-0.01", "mortar_rough", 12, when=f"arches < 2 && (l == 0 || l == {last})") for a, last in (("x", "nz"), ("z", "nx"))],
     on(STANDS, column_grid()), lamps(LAMP, "top_", "nx * lz_", "lamp")],
    groin_let, over=0.05, loose=True, lights=[dict(at=[LAMP[0], "ly - 0.07", LAMP[2]], lumens="2600 * max(1, hx * hz / 2.4)", kelvin=3300, count="nx * lz_", when="lamp")], facts=[fact("bays", "Tramos", "Bays", "nx * nz"), fact("spring", "Altura do nascimento", "Height of the springing", "spring", "m")])

# ------------------------------------------------------------------ rib vault: arcs that spring together from every support, webs from rib to rib
class Arc:
    """A rib's curve: from the springing at (x, z), straight up, an arc of a circle to its crown `rise` higher at (x1, z1). Points `k` = 0 to 4 on it, and
    a section laid round it: `a` to the side, `b` outwards (below nought: hanging under the web). Its names go into the recipe's sums (`let`)."""

    def __init__(self, p, x, z, x1, z1, rise, half=False):
        self.p, self.x, self.z, self.flipped = p, x, z, False
        self.let = {f"{p}c": f"sqrt(({x1} - ({x})) * ({x1} - ({x})) + ({z1} - ({z})) * ({z1} - ({z})))", f"{p}u": f"({x1} - ({x})) / {p}c", f"{p}w": f"({z1} - ({z})) / {p}c", f"{p}h": rise,
                    f"{p}r": f"({p}c * {p}c + {p}h * {p}h) / (2 * {p}c)", f"{p}e": f"atan2({p}h, {p}r - {p}c)", f"{p}f": f"min({p}r / {p}h, 1.7)", **{f"{p}{f}{str(k).replace('.', '')}": f"{g}({p}e * {k / 4})" for k in ((1, 2, 3, 3.5) if half else (1, 2, 3)) for f, g in (("k", "cos"), ("s", "sin"))}}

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


def between(*arcs, levels, count, at, turn, rows=(4, 3, 2, 1, 0), above=False, **k):
    """A web that hangs from arc to arc: rows from the ridge down to the springing, the stones in courses from rib to rib. The arcs are named so that its front looks down.
    `above`: its back, in rough mortar, a web's thickness farther out: there two webs meet on the ridge without a gap."""
    arcs = arcs[::-1] if arcs[0].flipped else arcs
    crown = lambda q: [x if n != 1 else f"{x} + 1.12 * (tw - 0.02)" for n, x in enumerate(q.at(4))]  # one height for all, or a crack opens where they meet
    return shell(len(arcs), [(crown(q) if r == 4 else q.at(r, "0", "(tw - 0.02)")) if above else q.at(r) for r in rows for q in arcs], 0.02 if above else "tw", at, "mortar_rough" if above else "web", levels, count=count, turn=turn, hide="front top bottom left right" if above else "back top left right", **k)


def crocket(m, levels, h, r, out, wide, at, yaw, count, let, **k):
    """A leaf of a Gothic capital: it climbs the bell, leans out and curls over at its end."""
    path = [[0, "0", f"{r} - 0.12 * {wide}"], [0, f"0.45 * {h}", f"{r} + 0.12 * {out}"], [0, f"0.86 * {h}", f"{r} + 0.62 * {out}"], [0, f"1.02 * {h}", f"{r} + {out}"], [0, f"0.84 * {h}", f"{r} + 1.22 * {out}"]]
    rings = [[f"{a} * {wide}", f"{b} * {wide}"] for a, b in ((0.55, 0.16), (0.5, 0.18), (0.36, 0.18), (0.4, 0.24), (0.2, 0.18))]
    return skin(path, rings, at, m, levels, count=count, let=let, turn=[0, yaw, 0], steps=1, hide="bottom", **k)


QUAD, SEXT, STAR = "form == 0", "form == 1", "form == 2"
AR = Arc("a", "gx", "lz", "0", "lz", "ha")  # the arch across, between two bays
DI = Arc("d", "gx", "(lz - 0.4 * bt)", "0", "0", "hc", True)  # the diagonal
WA = Arc("w", "gx", "(lz - 0.66 * bt)", "gx", "zw", "ha")  # along the wall
MI = Arc("m", "gx", "0", "0", "0", "hc")  # six parts: the rib in the middle
WB = Arc("v", "gx", "(0.66 * bt)", "gx", "zw", "ha")
QA, QW, QM = (Arc(p, "gx", z, x1, z1, "((ha + hc) / 2 + 0.02 * lz)", p != "o") for p, z, x1, z1 in (("p", "(lz - 0.2 * bt)", "0", "(lz / 2)"), ("q", "(lz - 0.53 * bt)", "(gx / 2)", "(zw / 2)"), ("o", "(0.33 * bt)", "(gx / 2)", "(zw / 2)")))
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
    middle = lambda p, q: [f"0.5 * ({a}) + 0.5 * ({b})" for a, b in zip(p.at(3.5), q.at(3.5))]
    star = [[q.rib(PLAIN, "bs", m="stone", levels=NEAR, **bay) for q in (QA, QA.mirror(), QW, QW.mirror())],
            [tube(0.01, path, material="stone", levels=MID, points=line, **bay) for path in ([DI.at(4), QA.at(4), AR.at(4)], [DI.at(4), QW.at(4), WA.at(4)])],
            [tube(0.01, [q.at(4), middle(q, d), d.at(3)], material="stone", levels=NEAR, points=line, bend="0.35 * lz", **bay) for q, d in ((QA, DI), (QA.mirror(), DI.mirror()), (QW, DI), (QW.mirror(), DI.mirror()))],
            [skin([[0, f"{num(b)} * bs", 0] for b, _ in knob], [[f"{num(r)} * bs"] * 2 for _, r in knob], [f"(i % 2 == 0 ? 1 : -1) * ({x})", y, f"-gz + 2 * lz * (floor(i / 2) + 0.5) + (i % 2 == 0 ? 1 : -1) * ({z})"], "stone", NEAR, steps=1, around=10, count="2 * nv") for x, y, z in (QA.at(4), QW.at(4), DI.at(3), DI.mirror().at(3))]]
    return [on(STAR, star), webs(NEAR, steps=2), webs([1, 1], steps=1), webs(FAR, True, steps=1, rows=(4, 2, 0)),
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
            skin([[0, "0", 0], [0, "0.45 * hk", 0], [0, "0.85 * hk", 0], [0, "hk", 0]], [[f"{num(q)} * {R}"] * 2 for q in (1.0, 1.1, 1.36, 1.6)], at(dx, "spring - 0.28 * bt - hk", dz), "carving", NEAR, steps=1, around=14 if r > 0.3 else 10, hide="top bottom", **k),
            skin(*ring("spring - 0.28 * bt - hk - 0.06 * bt", 1.2, "0.09 * bt"), at(dx, "0", dz), "stone", NEAR, steps=1, around=12 if r > 0.3 else 8, hide="top bottom", **k)]
        shown = {**k, "when": "stand == 0"}
        out += [skin([[0, "0", 0], [0, "0.1 * bt", 0], [0, "0.18 * bt", 0], [0, "0.27 * bt", 0], [0, "0.34 * bt", 0]], [[f"{R} + {num(q)} * bt"] * 2 for q in (0.1, 0.11, 0.03, 0.07, 0.0)], at(dx, "0.3 * bt", dz), "stone", NEAR, steps=1, around=14 if r > 0.3 else 10, hide="top bottom", **shown),
                skin(*ring("0.42 * spring", 1.28, "0.24 * bt"), at(dx, "0", dz), "stone", NEAR, steps=1, around=12 if r > 0.3 else 8, hide="top bottom", **{**k, "when": "stand == 0 && spring > 3.6"})]
        turns = (-66, -22, 22, 66) if r > 0.3 else (-38, 38) if dx < 0 else (-52 if dz < 0 else 52,)
        many = len(turns)
        pick = turns[0] if many == 1 else f"{num(turns[0])} + {num(turns[1] - turns[0])} * (i % {many})"
        cl = dict(o=f"floor(i / {many})", side="o % 2 == 0 ? 1 : -1", zk="-gz + 2 * gz * floor(o / 2) / ns", yaw=f"o % 2 * 180 - 90 + {pick}")
        out.append(crocket("carving", NEAR, "hk", f"1.12 * {R}", "0.17 * bt" if r > 0.3 else "0.11 * bt", "0.4 * bt" if r > 0.3 else "0.25 * bt", at(dx, "spring - 0.28 * bt - hk", dz), "yaw", f"{many} * {n}", cl, around=6, when="stand < 2"))
    plinth = lambda e, y, h, lv, **k: prism(h, plan(e), ["side * gx", f"{y} + ({h}) / 2", "zk"], "stone", lv, let=c, count=n, turn=[-90, "yaw", 0], **k)
    out += on("stand == 0", [plinth(0.02, "0", "0.3 * bt", MID, round=0.012), plinth(0.1, "0", "0.16 * bt", NEAR, round=0.012), box("0.95 * bt + wt", "spring", "1.4 * bt", ["side * (gx + (wt - 0.95 * bt) / 2)", 0, "zk"], "stone", FAR, let=c, count=n)])
    out.append(box("wt + 0.3 * bt", "spring - 0.2 * bt", "1.5 * bt", ["side * (gx + (wt - 0.3 * bt) / 2)", 0, "zk"], "stone", MID, let=c, count=n, when="stand == 0"))
    # a corbel: the cluster is gathered into one drop
    out += on("stand == 1", [skin([[0, "0", 0], [0, "0.25 * bt", 0], [0, "0.6 * bt", 0], [0, "1.0 * bt", 0], [0, "1.12 * bt", 0]], [["0.12 * bt", "0.1 * bt", "0.1 * bt"], ["0.34 * bt", "0.3 * bt", "0.2 * bt"], ["0.72 * bt", "0.66 * bt", "0.2 * bt"], ["1.0 * bt", "0.92 * bt", "0.2 * bt"], ["1.0 * bt", "0.92 * bt", "0.2 * bt"]], ["side * gx", "spring - 0.28 * bt - hk - 2.15 * bt", "zk"], "stone", MID, let=c, count=n, turn=[0, "yaw - 90", 0], steps=2, around=16)])
    return out


LIT = dict(at=["(i % 2 == 0 ? 1 : -1) * (gx - 0.82 * bt)", "spring + 0.02", "-gz + 2 * gz * floor(i / 2) / ns"], count="2 * (ns + 1)", when="lamp")


def spots():
    """A small lamp on the slab of each capital, that throws its light up into the vault."""
    x, y, z = LIT["at"]
    k = dict(count=LIT["count"], when="lamp")
    return [cyl(0.05, 0.09, [x, "spring", z], "iron_black", NEAR, top=0.065, **k), cyl(0.056, 0.006, [x, "spring + 0.088", z], "bulb_warm", NEAR, **k)]


def rib_backs():
    """What closes it from outside: the wall between two windows and beside the end arches, and rubble in the pockets."""
    hs = [0.82, 0.64, 0.46, 0.26]
    zs = lambda q: f"(0.66 * bt + {WA.back(f'{q} * ha')})"
    n = "2 * (ns + 1)"
    side = dict(side="i % 2 == 0 ? 1 : -1", k="floor(i / 2)", fore="side > 0 ? k < ns : k > 0", aft="side > 0 ? k > 0 : k < ns")  # turned half round on the other side
    left = [[f"(aft ? -1 * {zs(q)} : -0.4 * bt)", f"{q} * ha"] for q in hs] + [["(aft ? -0.68 * bt : -0.4 * bt)", "0"]]
    right = [["(fore ? 0.68 * bt : 0.4 * bt)", "0"]] + [[f"(fore ? {zs(q)} : 0.4 * bt)", f"{q} * ha"] for q in hs[::-1]]
    out = [prism("wt - 0.02", [[x, y] for x, y in left + right], ["side * (gx + wt / 2)", "spring", "-gz + 2 * gz * k / ns"], "web", MID, let=side, count=n, turn=[0, "90 * side + 180", 0], grain="x")]
    # beside the first and the last arch
    out.append(prism("0.7 * bt", [["-1 * wt + 0.012", "0"], ["0.02 * bt", "0"], *[[AR.back(f"{q} * ha"), f"{q} * ha"] for q in hs[::-1]], ["-1 * wt + 0.012", f"{hs[0]} * ha"]], ["(i < 2 ? -1 : 1) * gx", "spring", "(i % 3 == 0 ? 1 : -1) * gz"], "web", ALL, count=4, turn=[0, "i < 2 ? 0 : 180", 0], grain="x"))
    pick = lambda line: [line[j] for j in (0, 2, 4)]
    out.append(prism("wt - 0.02", pick(left) + right[:1] + pick(right[::-1])[:2][::-1], ["side * (gx + wt / 2)", "spring", "-gz + 2 * gz * k / ns"], "web", FAR, let=side, count=n, turn=[0, "90 * side + 180", 0]))
    # over the arch along the wall, and over the first and the last one, a ring of stone closes the vault
    def ring_(arc, inner, outer, deep, at, turn, count, let, **k):
        """Near and medium with its arcs, far with straight pieces."""
        r, e = f"{arc.p}r", f"{arc.p}e"
        bow = lambda b, way: f"{way} * ({r} + {b}) * (1 - cos({e} / 8))"
        pts = [[*arc.out(j, inner), 0, bow(inner, -1) if j < 4 else 0] for j in range(5)] + [[*arc.out(j, outer), 0, bow(outer, 1) if j else 0] for j in range(4, -1, -1)]
        far = [arc.out(j, inner) for j in (0, 2, 4)] + [arc.out(j, outer) for j in (4, 2, 0)]
        return [prism(deep, q, at, "stone", lv, turn=turn, count=count, let=let, **k) for q, lv in ((pts, MID), (far, FAR))]
    out.append(ring_(AR, "-0.12 * bt", "1.3 * tw", "0.9 * bt", ["(i < 2 ? -1 : 1) * gx", "spring", "(i % 3 == 0 ? 1 : -1) * gz"], [0, "i < 2 ? 0 : 180", 0], 4, None))
    four = dict(sd="i % 4 < 2 ? 1 : -1", up="i % 2 == 0 ? 1 : -1", zc="-gz + 2 * lz * (floor(i / 4) + 0.5)")
    out.append(ring_(WA, "-0.02", "1.2 * tw", "wt", ["sd * (gx + wt / 2 - 0.004)", "spring", "zc + up * (lz - 0.66 * bt)"], [0, "90 * up", 0], "4 * nv", four))
    out.append(ring_(WB, "-0.02", "1.2 * tw", "wt", ["sd * (gx + wt / 2 - 0.004)", "spring", "zc + up * 0.66 * bt"], [0, "-90 * up", 0], "4 * nv", four, when=SEXT))
    # rubble and mortar fill the pockets over each support, level with the wall strips
    top, low = f"{hs[0]} * ha", f"({hs[0]} * ha - 0.1)"
    dg, ac, edge_ = f"0.95 * {DI.back(low)}", f"({AR.back(low)} - 0.02)", "0.33 * bt"
    zc = f"(0.66 * bt + {WA.back(low)} - 0.02)"
    side_ = lambda on_, way: [[f"{on_} ? gx / dc * {dg} : {ac}", f"{way} * ({on_} ? 0.4 * bt + (lz - 0.4 * bt) / dc * {dg} : {edge_})"]]
    wall_ = [["0.02 - wt", f"-1 * (bk ? {zc} : {edge_})"], ["0.02 - wt", f"fw ? {zc} : {edge_}"]]
    lid = dict(side="i % 2 == 0 ? 1 : -1", k="floor(i / 2)", mid="form == 1 && k % 2 == 1 ? 1 : 0", fw="side > 0 ? k > 0 : k < ns", bk="side > 0 ? k < ns : k > 0")
    where = ["side * gx", f"spring + {top} + 0.012 - 0.06", "-gz + 2 * gz * k / ns"]
    for pts, c in ((wall_ + side_("fw", 1) + [[ac, "0"]] + side_("bk", -1), "!mid"), (wall_ + [[f"0.97 * {MI.back(low)}", "0"]], "mid")):
        out.append(prism(0.12, [[f"-1 * ({x})", y] for x, y in pts], where, "mortar_rough", MID, let=lid, count=n, turn=[-90, "side > 0 ? 0 : 180", 0], when=c))
    return out


def bosses():
    """Where ribs cross: a moulded ring round a bud, among eight broad leaves."""
    x, y, z = "0", "spring + (form == 1 ? min(under, hc - bd * mf) : under)", "-gz + 2 * lz * (i + 0.5)"
    leaf = dict(o="floor(i / 8)")
    body = [[0, -0.34], [0.2, -0.32], [0.33, -0.2], [0.42, -0.13], [0.56, -0.24], [0.74, -0.22], [0.86, -0.06], [0.84, 0.5]]
    return [skin([[0, f"{num(b)} * bd", 0] for _, b in body], [[f"{num(max(a, 0.03))} * bd"] * 2 for a, _ in body], [x, y, z], "stone", NEAR, steps=1, around=18, count="nv"),
            skin([[0, "0.12 * bd", "0.6 * bd"], [0, "-0.14 * bd", "0.86 * bd"], [0, "-0.2 * bd", "1.2 * bd"], [0, "-0.04 * bd", "1.52 * bd"]], [["0.26 * bd", "0.1 * bd"], ["0.36 * bd", "0.12 * bd"], ["0.38 * bd", "0.12 * bd"], ["0.1 * bd", "0.06 * bd"]], [x, y, "-gz + 2 * lz * (o + 0.5)"], "stone", NEAR, let=leaf, count="8 * nv", turn=[0, "45 * i + 22.5", 0], steps=2, around=8, hide="bottom"),
            cyl("0.6 * bd", "0.8 * bd", [x, f"{y} - 0.3 * bd", z], "stone", [1, 1], top="1.1 * bd", count="nv")]


rib_let = dict(
    bt="stand < 2 ? max(rib, 0.022 * h) : rib", bd="0.62 * bt", bw="0.5 * bt", bs="0.44 * bt", tw="clamp(0.02 * w, 0.12, 0.25)", wt="max(0.42 * bt, 1.35 * tw)", gx="w / 2 - wt", gz="d / 2 - 1.12 * bt",
    nv="max(1, round(2 * gz / (form == 1 ? 2 * bay : bay)))", lz="gz / nv", zw="form == 1 ? lz / 2 : 0",
    hc="tall * sqrt(gx * gx + pow(lz - 0.4 * bt, 2))", ha="max(0.955 * hc, max(gx, lz) * 1.002)", low="hc + 1.4 * tw + 0.02", spring="stand == 2 ? 0.28 * bt : max(h - low, 1.5 + bt)",
    ns="form == 1 ? 2 * nv : nv", hk="1.05 * bt", **AR.let, **DI.let, under="hc - bd * df", **WA.let, **MI.let, **WB.let, **QA.let, **QW.let, **QM.let)

vault_rib = recipe("vault_rib", "Rib vault", M + "naves of 6 to 15 m between the walls, aisles of 4 to 7 m, bays of 4 to 8 m; ribs across of 30 to 80 cm, diagonal ones a third thinner, webs of 12 to 30 cm; springing 4 to 25 m above the floor",
    ["w", "spring + low", "d"],
    [length("w", "Vão da nave", "Span of the nave", 7, 4, 16, "x"), length("d", "Comprimento", "Length", 9, 4, 60, "z"), length("h", "Altura", "Height", 9, 5, 36, "y", when="stand < 2"), length("bay", "Distância entre apoios", "Distance between supports", 4, 2.6, 9, step=0.05), ratio("tall", "Ponta dos arcos", "Point of the arches", 1.3, 1, 1.5),
     length("rib", "Largura dos arcos", "Width of the arches", 0.42, 0.26, 0.9), choice("form", "Desenho", "Pattern", "four", ("four", "Quatro panos", "Four parts"), ("six", "Seis panos", "Six parts"), ("star", "Estrela", "Star")),
     choice("stand", "Apoio", "Stands on", "shafts", ("shafts", "Feixes de colunas", "Clusters of shafts"), ("corbels", "Mísulas na parede", "Corbels on the wall"), ("none", "Nada: para as suas paredes", "Nothing: for your own walls")), switch("lamp", "Luzes sobre os capitéis", "Lights on the capitals", False),
     WEB("vault_stone_grey"), STONE("rib_stone_grey", "Nervuras e colunas", "Ribs and shafts"), stuff("carving", "Pedra entalhada", "Carved stone", "carved_grey", "carved stone", "stand < 2")],
    [rib_parts(), supports(), rib_backs(), bosses(), spots()], rib_let, over=0.05, loose=True, lights=[dict(at=["(i % 2 == 0 ? 1 : -1) * (gx - 1.7 * bt)", "spring + 0.35", LIT["at"][2]], lumens="2900 * max(1, gx * lz / 7)", kelvin=5000, count=LIT["count"], when="lamp")], facts=[fact("bays", "Tramos", "Bays", "nv"), fact("spring", "Altura do nascimento", "Height of the springing", "spring", "m")])

save(vault_groin, vault_rib)
