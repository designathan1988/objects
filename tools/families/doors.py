"""build.doors. Usage: python tools/families/doors.py"""
from lib import *

SRC = "Market sizes: opening of 80 to 90 cm and leaf of 2.10 m by 35 to 40 mm; NBR 9050 asks for a clear opening of 80 cm and a handle between 80 cm and 1.10 m above the floor"
W = lambda d, lo, hi: length("w", "Largura do vão", "Opening width", d, lo, hi, "x")
H = lambda d=2.1, lo=1.9, hi=3.2: length("h", "Altura do vão", "Opening height", d, lo, hi, "y")
HAND = choice("hand", "Dobradiça", "Hinge side", "left", ("left", "À esquerda", "Left"), ("right", "À direita", "Right"))
WAY = lambda d="in": choice("way", "Abre para", "Opens", d, ("in", "Dentro", "Inwards"), ("out", "Fora", "Outwards"))
LEAF = lambda d="walnut_warm", k="wood paint metal": stuff("leaf", "Folha", "Leaf", d, k)
FRAME = lambda d="painted_white", k="wood paint metal": stuff("frame", "Batente", "Frame", d, k)
METAL = lambda d="steel_brushed": stuff("metal", "Ferragens", "Hardware", d, "metal paint")
TRANSOM = length("transom", "Altura da bandeira (0 = sem)", "Transom height (0 = none)", 0, 0, 0.9, step=0.05)
STYLES = dict(flat=("flat", "Lisa", "Flush"), panels=("panels", "Almofadas", "Panelled"), glass=("glass", "Vidro", "Glazed"), half=("half", "Meio vidro", "Half glazed"), louver=("louver", "Veneziana", "Louvred"), boards=("boards", "Tábuas", "Boarded"))
CUT = dict(cut=dict(w="w", h="h"))

# --- the frame: jambs, head, the stop the leaf shuts on, casings on both faces, a transom above
BASE = dict(fj="0.035", cs="0.06", top="transom > 0 ? h - transom : h", g="0.003")


def frame(casing=True, transom=True, m="frame", stop=True, wide="w", high="h"):
    out = [box("fj", high, "wall", [f"(i == 0 ? -1 : 1) * ({wide} - fj) / 2", 0, 0], m, ALL, count=2, round=0.002, hide="top bottom", grain="y"), box(f"{wide} - 2 * fj", "fj", "wall", [0, f"{high} - fj", 0], m, ALL, round=0.002, hide="left right", grain="x")]
    if casing:
        out += [box("cs", f"{high} + cs - 0.013", 0.012, [f"(i % 2 == 0 ? -1 : 1) * ({wide} / 2 + cs / 2 - 0.012)", 0, "(i < 2 ? 1 : -1) * (wall / 2 + 0.006)"], m, ALL, count=4, round=0.0025, hide="bottom", grain="y"),
                box(f"{wide} - 0.024", "cs", 0.012, [0, f"{high} - 0.012", "(i == 0 ? 1 : -1) * (wall / 2 + 0.006)"], m, ALL, count=2, round=0.0025, hide="left right", grain="x")]
    if stop:
        out += [box(0.012, "top - fj", 0.03, [f"(i == 0 ? -1 : 1) * ({wide} / 2 - fj - 0.006)", 0, "zl - (way == 0 ? -1 : 1) * (lt / 2 + 0.016)"], m, NEAR, count=2, hide="top bottom", grain="y"), box(f"{wide} - 2 * fj", 0.012, 0.03, [0, "top - fj - 0.012", "zl - (way == 0 ? -1 : 1) * (lt / 2 + 0.016)"], m, NEAR, hide="left right", grain="x")]
    if transom:
        out += [box(f"{wide} - 2 * fj", "fj", "wall", [0, "top - fj", 0], m, ALL, when="transom > 0", round=0.002, hide="left right", grain="x"), box(f"{wide} - 2 * fj", "transom - fj", 0.006, [0, "top", 0], "glass", ALL, when="transom > 0", hide="left right top bottom"),
                box(0.02, "transom - fj", 0.03, [f"-{wide} / 2 + fj + ({wide} - 2 * fj) * (i + 1) / ceil(({wide} - 2 * fj) / 0.55)", "top", 0], m, MID, count=f"transom > 0 ? ceil(({wide} - 2 * fj) / 0.55) - 1 : 0", hide="top bottom", round=0.002, grain="y")]
    return out


# --- a leaf, in as many copies as `n`. k counts leaves; x0 is a leaf's left edge; hs is the side of its handle (1 right, -1 left)
def leaves(n, x0, styles, hs, y0="0.006", z="zl", m="leaf", moves="leaf", handle="lever", sill=0.2, only=None, glass="glass", hinges=True):
    base = lambda per, **more: dict(k=f"floor(i / ({per}))", q=f"i % ({per})", x0=x0, **more)
    on = lambda *names: "0" if not any(s in styles for s in names) else ("1" if len(styles) == 1 else "(" + " || ".join(f"style == {styles.index(s)}" for s in names if s in styles) + ")")
    framed, st = on("panels", "glass", "half", "louver"), "st"
    out = []
    add = lambda cond, p: out.append({**p, "when": f"({p['when']}) && {cond}" if "when" in p and cond != "1" else p.get("when", cond)} if cond != "1" or "when" in p else p) if cond != "0" else None
    y = lambda e: f"{y0} + {e}"
    add(on("flat"), box("lw", "lh", "lt", ["x0 + lw / 2", y0, z], m, NEAR, let=base("1"), count=n, round=0.002, grain="y", moves=moves))
    whole = on("flat", "boards")  # from afar: a slab, or what fills the frame: thin behind the raised panels, thick in place of the slats
    out.append(box(f"{whole} ? lw : lw - 2 * st + 0.004", f"{whole} ? lh : {on('half')} ? ceil(rows / 2) * (ch + mr) : lh - rb - st", f"lt * ({whole} ? 1 : {on('louver')} ? 0.8 : 0.36)", ["x0 + lw / 2", y(f"({whole} ? 0 : rb)"), z], m, FROM_MID, let=base("1"), count=n, grain="y", moves=moves, when=f"!{on('glass')}"))
    add(framed, box(st, "lh", "lt", [f"x0 + (q == 0 ? {st} / 2 : lw - {st} / 2)", y0, z], m, ALL, let=base("2"), count=f"({n}) * 2", round=0.002, grain="y", moves=moves))
    add(framed, box(f"lw - 2 * {st}", "q == 0 ? rb : st", "lt", ["x0 + lw / 2", y("(q == 0 ? 0 : lh - st)"), z], m, ALL, let=base("2"), count=f"({n}) * 2", round=0.002, hide="left right", grain="x", moves=moves))
    cell = dict(r="floor(q / cols)", c="q % cols", ix="x0 + st + (cw + mu) * (c + 0.5) - mu / 2", iy=f"{y0} + rb + (ch + mr) * r")
    if on("panels", "glass", "half") != "0":
        grid = on("panels", "glass", "half")
        add(grid, box(f"lw - 2 * {st}", "mr", "lt * 0.9", ["x0 + lw / 2", y("rb + ch + (ch + mr) * q"), z], m, MID, let=base("max(1, rows - 1)"), count=f"rows > 1 ? ({n}) * (rows - 1) : 0", round=0.002, hide="left right", grain="x", moves=moves))
        add(grid, box("mu", "lh - rb - st", "lt * 0.9", ["x0 + st + cw + mu / 2 + (cw + mu) * q", y("rb"), z], m, MID, let=base("max(1, cols - 1)"), count=f"cols > 1 ? ({n}) * (cols - 1) : 0", round=0.002, hide="top bottom", grain="y", moves=moves))
        solid = on("panels") if on("half") == "0" else f"({on('panels')} || {on('half')} && r < rows / 2)" if on("panels") != "0" else f"({on('half')} && r < rows / 2)"
        clear = on("glass") if on("half") == "0" else f"({on('glass')} || {on('half')} && r >= rows / 2)" if on("glass") != "0" else f"({on('half')} && r >= rows / 2)"
        if on("panels", "half") != "0":
            add(solid, box("cw + 0.008", "ch + 0.008", "lt * 0.36", ["ix", "iy - 0.004", z], m, NEAR, let=base("rows * cols", **cell), count=f"({n}) * rows * cols", hide="left right top bottom", grain="y", moves=moves))
            add(solid, box("max(0.02, cw - 0.07)", "max(0.02, ch - 0.07)", "lt * 0.74", ["ix", "iy + ch / 2 - max(0.02, ch - 0.07) / 2", z], m, MID, let=base("rows * cols", **cell), count=f"({n}) * rows * cols", round=0.006, grain="y", moves=moves))
        if on("glass", "half") != "0":
            add(clear, box("cw + 0.004", "ch + 0.004", 0.006, ["ix", "iy - 0.002", z], glass, NEAR, let=base("rows * cols", **cell), count=f"({n}) * rows * cols", hide="left right top bottom", moves=moves))
            out.append(box("lw - 2 * st + 0.004", "lh - rb - st", 0.006, ["x0 + lw / 2", y("rb"), z], glass, FROM_MID, let=base("1"), count=n, hide="left right top bottom", moves=moves, when=on("glass", "half")))
    if on("louver") != "0":
        slats = "max(4, floor(min((lh - rb - st - 0.07) / 0.048, 200 / (" + n + "))))"
        add(on("louver"), box("lw - 2 * st + 0.004", 0.008, "lt * 1.25", ["x0 + lw / 2", y("rb + (q < ns / 2 ? 0 : 0.07) + (lh - rb - st - 0.07) * (q + 0.5) / ns - 0.004"), z], m, MID, let=base(slats, ns=slats), count=f"({n}) * {slats}", turn=[38, 0, 0], hide="left right", moves=moves))
        add(on("louver"), box("lw - 2 * st", 0.07, "lt", ["x0 + lw / 2", y("rb + (lh - rb - st - 0.07) * ceil(ns / 2) / ns"), z], m, MID, let=base("1", ns=slats), count=n, round=0.002, hide="left right", grain="x", moves=moves))
    if on("boards") != "0":
        nb = "max(3, round(lw / 0.12))"
        add(on("boards"), box(f"lw / {nb} - 0.002", "lh", "lt * 0.65", [f"x0 + lw * (q + 0.5) / {nb}", y0, f"{z} + lt * 0.17"], m, NEAR, let=base(nb), count=f"({n}) * {nb}", round=0.003, grain="y", moves=moves))
        add(on("boards"), box("lw - 0.06", 0.12, "lt * 0.36", ["x0 + lw / 2", y("(q == 0 ? 0.18 : q == 1 ? lh / 2 - 0.06 : lh - 0.3)"), f"{z} - lt * 0.32"], m, NEAR, let=base("3"), count=f"({n}) * 3", round=0.003, grain="x", moves=moves))
    out += hardware(n, x0, hs, y0, z, moves, handle, base, hinges)
    return out


def hardware(n, x0, hs, y0, z, moves, handle, base, hinges=True):
    side = lambda k: f"(q {k} 1 == 0 ? 1 : -1)"
    hx = f"x0 + ({hs} > 0 ? lw - 0.055 : 0.055)"
    s = "(q % 2 == 0 ? 1 : -1)"
    out = []
    if handle == "lever":
        out += [cyl(0.025, 0.008, [hx, "0.996", f"{z} + {s} * (lt / 2 + 0.004)"], "metal", NEAR, let=base("2"), count=f"({n}) * 2", turn=[90, 0, 0], moves=moves), cyl(0.022, 0.008, [hx, "0.9", f"{z} + {s} * (lt / 2 + 0.004)"], "metal", NEAR, let=base("2"), count=f"({n}) * 2", turn=[90, 0, 0], moves=moves),
                tube(0.009, [[0, 0, 0], [0, 0, f"{s} * 0.05"], [f"-({hs}) * 0.115", 0, f"{s} * 0.05"]], [hx, 1.0, f"{z} + {s} * lt / 2"], "metal", NEAR, let=base("2"), count=f"({n}) * 2", bend=0.014, moves=moves)]
    if handle == "bar":
        bar_y = "max(1.05, min(bar_h, lh - 0.3) / 2 + 0.15)"
        out += [tube(0.014, [[0, "-min(bar_h, lh - 0.3) / 2", 0], [0, "min(bar_h, lh - 0.3) / 2", 0]], [hx, bar_y, f"{z} + {s} * (lt / 2 + 0.045)"], "metal", MID, let=base("2"), count=f"({n}) * 2", moves=moves), cyl(0.007, 0.045, [hx, bar_y + " + (q < 2 ? -1 : 1) * min(bar_h, lh - 0.3) * 0.36 - 0.0225", f"{z} + {s} * (lt / 2 + 0.0225)"], "metal", NEAR, let=base("4"), count=f"({n}) * 4", turn=[90, 0, 0], moves=moves)]
    if handle == "knob":
        out += [lathe([[0, 0], [0.024, 0], [0.024, 0.005], [0.01, 0.008], [0.01, 0.03], [0.027, 0.042], [0.029, 0.054], [0.02, 0.066], [0, 0.068]], [hx, 1.0, f"{z} + {s} * lt / 2"], "metal", NEAR, let=base("2"), count=f"({n}) * 2", turn=[f"{s} * 90", 0, 0], moves=moves)]
    if handle == "push":
        out += [box(0.09, 0.32, 0.003, [hx, 0.95, f"{z} + lt / 2 + 0.0015"], "metal", NEAR, let=base("1"), count=n, round=0.001, moves=moves), tube(0.011, [[0, -0.14, 0], [0, -0.14, -0.05], [0, 0.14, -0.05], [0, 0.14, 0]], [hx, 1.1, f"{z} - lt / 2"], "metal", NEAR, let=base("1"), count=n, bend=0.015, moves=moves)]
    if hinges:
        out += [cyl(0.0075, 0.09, [f"x0 + ({hs} > 0 ? -0.002 : lw + 0.002)", f"{y0} + (q == 0 ? 0.18 : q == 1 ? lh * 0.55 : lh - 0.27)", f"{z} + (way == 0 ? -1 : 1) * (lt / 2 + 0.004)"], "metal", NEAR, let=base("3"), count=f"({n}) * 3")]
    return out


GEO = dict(st="clamp(lw * 0.14, 0.07, 0.12)", rb="style_low", mr="0.07", mu="0.07", cw="(lw - 2 * st - (cols - 1) * mu) / cols", ch="(lh - rb - st - (rows - 1) * mr) / rows")
geo = lambda low="0.2", mr="0.07", **k: {**GEO, "rb": low, "mr": mr, "mu": mr, **k}
MUNTIN = "style == 1 ? 0.08 : 0.028"
ONE = lambda hs="hand == 0 ? 1 : -1": dict(x0="-w / 2 + fj + g", hs=f"({hs})")
hinge = lambda n, x, open_, z="zl", id="leaf", pt="Folhas", en="Leaves", s=0.8: dict(id=id, name=two(pt, en), kind="hinge", axis=[0, 1, 0], each=n, at=[x, 0, f"{z} + (way == 0 ? -1 : 1) * lt / 2"], open=open_, seconds=s)
SIZE = lambda y="0.045", z="0.12": ["w + 2 * cs - 0.024", f"h + cs - 0.012", f"wall + {z}"]
Z = dict(lt="0.038", zl="(way == 0 ? -1 : 1) * (wall / 2 - lt / 2)")
COUNTS = [count("rows", "Divisões na altura", "Divisions upwards", 3, 1, 6, "style > 0"), count("cols", "Divisões na largura", "Divisions across", 2, 1, 4, "style > 0")]
TALK = lambda n="1", lw="lw": [fact("clear", "Vão livre", "Clear opening", f"({n}) * lw", "m")]
HOLD = lambda n="1": [anchor("handle", "hand", ["hand == 0 ? lw / 2 - 0.05 : -lw / 2 + 0.05", 1.0, "i == 0 ? wall / 2 + 0.08 : -wall / 2 - 0.08"], "i == 0 ? 180 : 0", count=2)]
SWING = "(hand == 0 ? 1 : -1) * (way == 0 ? 1 : -1) * 92"

S1 = ["flat", "panels", "glass", "half", "louver", "boards"]
door = recipe("door", "Door", SRC, SIZE(), [W(0.95, 0.6, 1.4), H(), wall(), choice("style", "Modelo", "Style", "panels", *[STYLES[s] for s in S1]), *[only("style != 4 && style != 5", c) for c in COUNTS], HAND, WAY(), TRANSOM, LEAF(), FRAME(), METAL()],
    [frame(), leaves("1", ONE()["x0"], S1, "(hand == 0 ? 1 : -1)")], dict(**BASE, **Z, lw="w - 2 * fj - 2 * g", lh="top - fj - g - 0.006", **geo(mr=MUNTIN)), clear=dict(front="w", back="w"), **CUT,
    moving=[hinge("1", "(hand == 0 ? -1 : 1) * (lw / 2 + g / 2)", SWING, pt="Porta", en="Door")], anchors=HOLD(), facts=TALK())

two_x = "-w / 2 + fj + g + (lw + g) * k"
TWO = dict(hs="(k == 0 ? 1 : -1)")
pair_open = "(i == 0 ? 1 : -1) * (way == 0 ? 1 : -1) * 92"
pair_at = "(i == 0 ? -1 : 1) * (w / 2 - fj - g / 2)"
double = recipe("double_door", "Double door", SRC + "; double door of 1.20 to 2.40 m", SIZE(), [W(1.8, 1.1, 2.8), H(), wall(), choice("style", "Modelo", "Style", "half", *[STYLES[s] for s in S1]), *[only("style != 4 && style != 5", c) for c in COUNTS], WAY(), TRANSOM, LEAF("oak_natural"), FRAME(), METAL("brass")],
    [frame(), leaves("2", two_x, S1, TWO["hs"])], dict(**BASE, **Z, lw="(w - 2 * fj - 3 * g) / 2", lh="top - fj - g - 0.006", **geo(mr=MUNTIN)), clear=dict(front="w / 2", back="w / 2"), **CUT,
    moving=[hinge("2", pair_at, pair_open)], anchors=[anchor("handle", "hand", ["i % 2 == 0 ? -0.08 : 0.08", 1.0, "i < 2 ? wall / 2 + 0.08 : -wall / 2 - 0.08"], "i < 2 ? 180 : 0", count=4)], facts=TALK("2"))

# --- openings without a leaf
doorway = recipe("doorway", "Doorway", SRC, ["w + 2 * cs - 0.024", "h + cs - 0.012", "wall + 0.024"], [W(0.95, 0.6, 3), H(2.1, 1.9, 3.5), wall(), length("cs", "Largura da guarnição", "Casing width", 0.07, 0.03, 0.2), choice("crown", "Topo", "Head", "plain", ("plain", "Reto", "Plain"), ("cap", "Com cornija", "With cornice")), switch("sillb", "Soleira de pedra", "Stone threshold", True), FRAME("oak_natural"), stuff("stone", "Soleira", "Threshold", "granite_grey", "stone", "sillb")],
    [frame(transom=False, stop=False), profile([["wall / 2 + 0.012 - 0.03", 0], ["wall / 2 + 0.012", 0], ["wall / 2 + 0.012", 0.02, 0.006], ["wall / 2 + 0.012", 0.02], ["wall / 2 + 0.012", 0.03], ["wall / 2 - 0.018", 0.03]], "w + 2 * cs - 0.03", [0, "h + cs - 0.042", 0], "frame", MID, when="crown == 1", grain="z"), box("w - 2 * fj", 0.012, "wall", [0, 0, 0], "stone", MID, when="sillb", round=0.002, hide="left right bottom")], dict(fj="0.03"), **CUT, facts=[fact("clear", "Vão livre", "Clear opening", "w - 2 * fj", "m")])
RISE = dict(rise="clamp(arch, 0.05, min(w / 2, h - 1.2))", spring="h - rise", ro="(w * w / 4 + rise * rise) / (2 * rise)", yc="h - ro", half="atan2(w / 2, spring - yc)")
band = lambda r0, r1, z0, z1, m, lv=ALL, **k: lathe([[r0, z0], [r1, z0], [r1, z1], [r0, z1], [r0, z0]], [0, "yc", 0], m, lv, sweep="2 * half", turn=[90, 0, "90 - half"], **k)
arch_ = recipe("arch", "Arch", "Market sizes: round arch with a rise equal to half the opening; segmental arch with a rise of 15 to 40 cm", ["w + 2 * cs", "h + cs", "wall + 0.024"], [W(1.8, 0.7, 12), H(2.4, 2.0, 12), wall(), length("arch", "Altura do arco", "Arch height", 0.9, 0.05, 6, step=0.05), length("cs", "Largura da moldura", "Surround width", 0.1, 0.02, 0.3), choice("trim", "Moldura", "Surround", "stone", ("none", "Só o vão rebocado", "Plastered only"), ("stone", "Lisa", "Plain"), ("key", "Com pedra de fecho", "With keystone")), only("trim != 0", stuff("frame", "Material da moldura", "Surround material", "concrete_fair", "stone wood paint wall masonry")), stuff("lining", "Interior do vão", "Reveal", "wall_paint", "wall stone wood")],
    [box(0.012, "spring", "wall", ["(i == 0 ? -1 : 1) * (w / 2 - 0.006)", 0, 0], "lining", ALL, count=2, hide="top bottom", joined=True), band("ro - 0.012", "ro", "-wall / 2", "wall / 2", "lining"),
     box("cs", "spring", 0.012, ["(i % 2 == 0 ? -1 : 1) * (w / 2 + cs / 2)", 0, "(i < 2 ? 1 : -1) * (wall / 2 + 0.006)"], "frame", ALL, count="trim > 0 ? 4 : 0", round=0.003, hide="bottom", grain="y"), band("ro", "ro + cs", "wall / 2", "wall / 2 + 0.012", "frame", when="trim > 0"), band("ro", "ro + cs", "-wall / 2 - 0.012", "-wall / 2", "frame", MID, when="trim > 0"),
     prism(0.03, [["-0.06 - cs * 0.2", 0], ["0.06 + cs * 0.2", 0], ["0.1 + cs * 0.3", "cs + 0.09"], ["-0.1 - cs * 0.3", "cs + 0.09"]], [0, "h - 0.012", "(i == 0 ? 1 : -1) * (wall / 2 - 0.003)"], "frame", MID, count=2, when="trim == 2", round=0.003), box("cs + 0.03", 0.09, 0.012, ["(i % 2 == 0 ? -1 : 1) * (w / 2 + cs / 2)", 0, "(i < 2 ? 1 : -1) * (wall / 2 + 0.0061)"], "frame", MID, count="trim > 0 ? 4 : 0", round=0.003, hide="bottom")],
    RISE, over="0.12", loose=True, cut=dict(w="w", h="h", rise="rise"), facts=[fact("clear", "Altura no pé do arco", "Height at the springing", "spring", "m")])
pass_ = recipe("pass", "Open passage", SRC, ["w", "h", "wall + 0.002"], [W(0.95, 0.6, 6), H(2.1, 1.9, 4), wall(), length("ease", "Quina arredondada", "Eased edge", 0.01, 0.002, 0.03, step=0.001), switch("sillb", "Soleira de pedra", "Stone threshold", False), stuff("lining", "Interior do vão", "Reveal", "wall_paint", "wall stone wood paint"), stuff("stone", "Soleira", "Threshold", "granite_grey", "stone", "sillb")],
    [box(0.012, "h", "wall + 0.002", ["(i == 0 ? -1 : 1) * (w / 2 - 0.006)", 0, 0], "lining", ALL, count=2, round="min(ease, 0.0058)", hide="top bottom", joined=True), box("w - 0.024", 0.012, "wall + 0.002", [0, "h - 0.012", 0], "lining", ALL, round="min(ease, 0.0058)", hide="left right", joined=True), box("w - 0.024", 0.01, "wall", [0, 0, 0], "stone", MID, when="sillb", hide="left right bottom"),
     cyl("ease", "h", ["(i % 2 == 0 ? -1 : 1) * (w / 2 - ease)", 0, "(i < 2 ? 1 : -1) * (wall / 2 + 0.001 - ease)"], "lining", NEAR, count=4)], **CUT, facts=[fact("clear", "Vão livre", "Clear opening", "w - 0.024", "m")])
hatch = recipe("hatch", "Serving hatch", "Market sizes: counter at 90 cm-1.10 m, opening of 80 cm to 1.80 m by 60 cm to 1.10 m, top of 30 to 45 cm; accessible service at 85 cm (NBR 9050)", ["w + 0.1", "h + 0.05", "max(shelf, wall + 0.024)"],
    [W(1.4, 0.6, 3), length("h", "Altura do vão", "Opening height", 1.0, 0.5, 1.5, "y"), length("sill", "Altura do balcão", "Counter height", 0.95, 0.7, 1.2, "y", at=[0, 0, 0], moves="place", step=0.001), wall(), length("shelf", "Profundidade do tampo", "Counter depth", 0.4, 0.2, 0.7), choice("shut", "Fechamento", "Closure", "slide", ("none", "Aberto", "Open"), ("slide", "Portas de correr", "Sliding doors"), ("fold", "Venezianas", "Shutters")), stuff("top", "Tampo", "Counter", "oak_natural", "wood stone"), FRAME(), stuff("leaf", "Portas", "Doors", "painted_white", "wood paint glass", "shut > 0")],
    [box("w + 0.1", 0.035, "shelf", [0, 0, 0], "top", ALL, round=0.004), box(0.03, "h - 0.035", "wall", ["(i == 0 ? -1 : 1) * (w / 2 - 0.015)", 0.035, 0], "frame", ALL, count=2, hide="top bottom", grain="y"), box("w - 0.06", 0.03, "wall", [0, "h - 0.03", 0], "frame", ALL, hide="left right"),
     box(0.05, "h + 0.015", 0.012, ["(i % 2 == 0 ? -1 : 1) * (w / 2 + 0.018)", 0.035, "(i < 2 ? 1 : -1) * (wall / 2 + 0.006)"], "frame", MID, count=4, round=0.002, grain="y"), box("w - 0.014", 0.05, 0.012, [0, "h", "(i == 0 ? 1 : -1) * (wall / 2 + 0.006)"], "frame", MID, count=2, round=0.002, hide="left right"),
     box("sw", "h - 0.071", 0.018, ["-w / 2 + 0.03 + sw / 2 + (sw - 0.03) * i", 0.037, "i % 2 == 0 ? 0.012 : -0.012"], "leaf", ALL, count="shut == 1 ? 2 : 0", round=0.002, grain="y", moves="leaf"), cyl(0.018, 0.003, ["-w / 2 + 0.03 + sw / 2 + (sw - 0.03) * i + (i == 0 ? -1 : 1) * (sw / 2 - 0.06)", "h / 2", "i % 2 == 0 ? 0.0215 : -0.0025"], "steel_brushed", NEAR, count="shut == 1 ? 2 : 0", turn=[90, 0, 0], moves="leaf"),
     box("fw - 0.003", "h - 0.071", 0.02, ["-w / 2 + 0.03 + fw * (i + 0.5)", 0.037, "wall / 2 - 0.012"], "leaf", ALL, count="shut == 2 ? 4 : 0", round=0.002, grain="y", moves="shutter"), box("fw - 0.07", 0.006, 0.026, ["-w / 2 + 0.03 + fw * (floor(i / 14) + 0.5)", "0.09 + (h - 0.18) * (i % 14) / 13", "wall / 2 - 0.012"], "leaf", NEAR, count="shut == 2 ? 56 : 0", turn=[25, 0, 0], hide="left right", moves="shutter")],
    dict(sw="(w - 0.06) / 2 + 0.015", fw="(w - 0.06) / 4"), over="0.02", cut=dict(w="w", h="h"), clear=dict(front=0.6), loose=True,
    moving=[dict(id="leaf", name=two("Portas", "Doors"), kind="slide", axis=["i == 0 ? 1 : -1", 0, 0], each="shut == 1 ? 2 : 0", open="i == 0 ? sw - 0.03 : 0", seconds=0.8), dict(id="shutter", name=two("Venezianas", "Shutters"), kind="hinge", axis=[0, 1, 0], each="shut == 2 ? 4 : 0", at=["i < 2 ? -w / 2 + 0.03 : w / 2 - 0.03", 0, "wall / 2"], open="i < 2 ? -100 : 100", seconds=1)],
    anchors=[anchor("counter", "surface", [0, 0.035, 0]), anchor("serve", "stand", [0, "-sill", "(i == 0 ? 1 : -1) * (shelf / 2 + 0.35)"], "i == 0 ? 180 : 0", count=2)])
if __name__ == "__main__":
    sys.modules["doors"] = sys.modules["__main__"]
    import doors2
    save(door, double, doorway, arch_, pass_, hatch, *doors2.ALL_DOORS)
