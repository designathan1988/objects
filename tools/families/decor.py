"""interior.decor, first half: what hangs on a wall or a window, and what is made of cloth. Usage: python3 tools/families/decor.py
decor2.py has what stands on a table or on the floor."""
from facade import S, outlines, whole_
from parts import *
from plants import lying

M = "Market sizes: "
W = lambda d, lo, hi, pt="Largura", en="Width", axis="x", **k: length("w", pt, en, d, lo, hi, axis, **k)
D = lambda d, lo, hi, pt="Profundidade", en="Depth", **k: length("d", pt, en, d, lo, hi, "z", **k)
H = lambda d, lo, hi, pt="Altura", en="Height", **k: length("h", pt, en, d, lo, hi, "y", **k)
FRAME = lambda d="oak_natural", when=None, pt="Moldura", en="Frame": stuff("frame", pt, en, d, "wood metal paint", when)
UP = lambda d, hi, pt="Altura da base ao piso", en="Height above the floor": length("up", pt, en, d, 0, hi, step=0.05)
PAGE = 0.0012  # one layer of colour on another


# ------------------------------------------------------------------ invented pictures
def mitred(L, T, f, deep, at, m, lv=ALL, count=1, let=None, when=None, ease=0.003):
    """A frame of four boards cut at 45 degrees round L x T, f wide; at: its middle. `let` speaks of k, the number of the frame."""
    own = dict(k="floor(i / 4)", **(let or {}), q_="i % 4", lo=f"q_ % 2 == 0 ? {L} : {T}", hi_=f"q_ % 2 == 0 ? {T} : {L}", fw=f)
    return prism(deep, [["-lo / 2", "-hi_ / 2"], ["lo / 2", "-hi_ / 2"], ["lo / 2 - fw", "-hi_ / 2 + fw"], ["-lo / 2 + fw", "-hi_ / 2 + fw"]], at, m, lv, count=f"({count}) * 4", let=own, when=when, turn=[0, 0, "90 * q_"], round=ease, grain="x")


INKS = ["print_coral", "print_sun", "print_night", "print_leaf", "print_sky", "print_sand"]
ON = lambda *grounds: [ink for g in grounds for ink in INKS if ink != g]  # five inks for each ground, never the ground's own
PRINTS = (("shapes", "Formas", "Shapes"), ("horizon", "Horizonte", "Horizon"), ("tiles", "Mosaico", "Tiles"), ("leaves", "Folhagem", "Foliage"), ("strokes", "Pinceladas", "Brush strokes"), ("arcs", "Arcos", "Arcs"))
ART = choice("art", "Imagem", "Picture", "poplars", *PRINTS, ("poplars", "Álamos nos Alpilles", "Poplars in the hills"), ("windmill", "Paisagem com moinho", "Landscape with a windmill"), ("still", "Natureza-morta", "Still life"), ("portrait", "Retrato de dama", "Portrait of a lady"), ("planes", "Plátanos na estrada", "Plane trees by the road"), ("hay", "Campo com carroça de feno", "Field with a hay cart"))


def art(z, spot, count="1", lv=ALL):
    """Abstract pictures, every one invented: thin leaves of colour, one on the other. z: the sheet's face. `spot`: the sums that give, from k, the number of the
    picture, its middle (ax, ay), its size (aw, ah), which of the six it is (kd) and its own chance (sd)."""
    def many(each, kd, own=None, **k):
        k["let"] = dict(k="i" if each == 1 else f"floor(i / {each})", j="0" if each == 1 else f"i % {each}", **spot, **(own or {}))
        k["count"] = count if each == 1 else f"({count}) * {each}"
        k["when"] = f"kd == {kd}" + (f" && ({k['when']})" if "when" in k else "")
        return k

    face = lambda layer: v(z, f"({layer}) * {PAGE}")
    ink = lambda n_: f"floor(rand(sd + {n_}) * 5.99)"
    disc = lambda r_, x, y, layer, m, kd, own=None, each=1, levels=lv, **k: prism(PAGE, [[f"-({r_})", 0, 0, r_], [r_, 0, 0, r_]], [x, y, face(layer)], m, levels, **many(each, kd, own, **k))
    ground = lambda m, kd, **k: box("aw", "ah", 0.0016, ["ax", "ay - ah / 2", face(0)], m, ALL, hide="back left right top bottom", **many(1, kd, **k))
    m_ = "min(aw, ah)"
    afar = [] if lv == ALL else box("aw * 0.7", "ah * 0.42", 0.0016, ["ax", "ay - ah * 0.24", face(1)], ["print_leaf", "print_coral", "print_night"], FAR, count=count, let=dict(k="i", **spot), hide="back left right top bottom", pick="i")
    return [afar, ground(["print_cream", "print_sand", "print_sky"], 0, pick="floor(rand(sd) * 2.99)"), ground(["print_sky", "print_cream", "print_sun"], 1, pick="floor(rand(sd) * 2.99)"), ground("print_cream", 2), ground(["paper_white", "print_sand", "print_cream"], 3, pick="floor(rand(sd) * 2.99)"), ground(["print_sand", "print_night", "print_cream"], 4, pick="floor(rand(sd) * 2.99)"), ground(["print_cream", "print_sky"], 5, pick="floor(rand(sd) * 1.99)"),
        # an arch in an arch, a sun, a table under them
        prism(PAGE, [["-rr_", 0], ["rr_", 0], ["rr_", "ht", "rr_ * 0.99"], ["-rr_", "ht", "rr_ * 0.99"]], ["ax + sd_ * aw * 0.12", "ay - ah / 2 + ah * 0.13", face("1 + j")], ["print_coral", "print_sun", "print_night"], lv, **many(2, 0, dict(rr_="aw * (0.27 - 0.13 * j)", ht="ah * (0.62 - 0.2 * j)", sd_="rand(sd + 5) < 0.5 ? -1 : 1"), pick="floor(rand(sd + 1) * 2.99) + 2 * j")),
        box("aw", "ah * 0.14", PAGE, ["ax", "ay - ah / 2", face(3)], ["print_night", "print_leaf"], lv, hide="back left right bottom", **many(1, 0, pick="floor(rand(sd + 2) * 1.99)")),
        disc(f"{m_} * 0.15", "ax - (rand(sd + 5) < 0.5 ? -1 : 1) * aw * 0.27", "ay + ah * 0.28", 1, ["print_sun", "print_coral", "print_leaf"], 0, pick="floor(rand(sd + 1) * 2.99) + 1"),
        prism(PAGE, [["-rr_", 0], ["rr_", 0, 0, "rr_"]], ["ax - (rand(sd + 5) < 0.5 ? -1 : 1) * aw * 0.27", "ay - ah * 0.365", face(1)], "print_leaf", lv, **many(1, 0, dict(rr_="min(aw * 0.13, ah * 0.3)"))),
        # three hills under a sun
        disc(f"{m_} * 0.17", "ax + aw * (0.5 * rand(sd + 3) - 0.25)", "ay + ah * 0.17", 1, ["print_coral", "print_sun", "print_cream"], 1, pick="floor(rand(sd) * 2.99)"),
        prism(PAGE, [["-aw / 2", 0], ["aw / 2", 0], ["aw / 2", "hr", 0, "sw_"], ["-aw / 2", "hl"]], ["ax", "ay - ah / 2", face("2 + j")], ["print_sand", "print_leaf", "print_night"], lv, **many(3, 1, dict(hl="ah * (0.46 - 0.15 * j + 0.1 * rand(sd + 7 + j))", hr="ah * (0.42 - 0.15 * j + 0.12 * rand(sd + 11 + j))", sw_="ah * 0.07 * (j % 2 == 0 ? 1 : -0.6)"), pick="j")),
        # quarter circles on squares
        box("cw", "ch_", PAGE, ["ax - aw / 2 + cw * (j % nx + 0.5)", "ay - ah / 2 + ch_ * floor(j / nx)", face(1)], INKS, lv, hide="back left right top bottom", **many(16, 2, TILES, when="j < nx * ny", pick="floor(rand(sd + j * 3 + 1) * 5.99)")),
        prism(PAGE, [[0, 0], ["wa", 0, 0, "min(0.2071 * sqrt(wa * wa + wb * wb), 0.45 * min(wa, wb))"], [0, "wb"]], ["ax - aw / 2 + cw * (j % nx + 0.5) + (tq == 0 || tq == 3 ? -1 : 1) * cw / 2", "ay - ah / 2 + ch_ * (floor(j / nx) + 0.5) + (tq < 2 ? -1 : 1) * ch_ / 2", face(2)], INKS, lv, turn=[0, 0, "90 * tq"], **many(16, 2, {**TILES, "tq": "floor(rand(sd + j * 3 + 2) * 3.99)", "wa": "tq % 2 == 0 ? cw : ch_", "wb": "tq % 2 == 0 ? ch_ : cw"}, when="j < nx * ny", pick="floor(rand(sd + j * 3 + 1) * 5.99) + 1 + floor(rand(sd + j * 3) * 4.99)")),
        # a branch before a pale moon
        disc(f"{m_} * 0.3", "ax + aw * 0.08", "ay + ah * 0.12", 1, ["print_sun", "print_coral", "print_sky"], 3, pick=ink(2)), box("max(0.0012, aw * 0.008)", "ah * 0.72", PAGE, ["ax", "ay - ah * 0.42", face(2)], "print_night", lv, hide="back", **many(1, 3)),
        prism(PAGE, [[0, 0, 0, "ll * 0.16"], [0, "ll", 0, "ll * 0.16"]], ["ax", "ay - ah * 0.3 + ah * 0.6 * j / 9", face(3)], ["print_leaf", "print_night", "print_leaf"], lv, turn=[0, 0, "j == 9 ? 0 : (j % 2 == 0 ? -1 : 1) * (62 - 3 * j)"], **many(10, 3, dict(ll="min(aw * 0.42, ah * 0.3) * (1 - 0.05 * j)"), pick="rand(sd + 9) < 0.5 ? 0 : 1")),
        # loaded strokes, side by side
        prism(PAGE, [["-rr_", "-l_ / 2", "rr_ * 0.95"], ["rr_", "-l_ / 2", "rr_ * 0.95"], ["rr_", "l_ / 2", "rr_ * 0.95"], ["-rr_", "l_ / 2", "rr_ * 0.95"]], ["ax + aw * 0.84 * ((j + 0.5) / 7 - 0.5)", "ay + ah * 0.24 * (rand(sd + j + 20) - 0.5)", face(1)], ON("print_sand", "print_night", "print_sand"), lv, **many(7, 4, dict(rr_="aw * 0.046", l_="ah * (0.35 + 0.35 * rand(sd + j + 30))"), pick="5 * floor(rand(sd) * 2.99) + (j + floor(rand(sd) * 5.99)) % 5")),
        # a rainbow of earth colours
        prism(PAGE, [["-rr_", 0], ["rr_", 0, 0, "rr_"]], ["ax", "ay - ah * 0.34", face("1 + j")], ON("print_sand", "print_sky"), lv, **many(5, 5, dict(rr_="min(aw * 0.42, ah * 0.7) * (1 - 0.19 * j)"), pick="5 * floor(rand(sd) * 1.99) + (j + floor(rand(sd) * 5.99)) % 5")), disc(f"{m_} * 0.07", "ax + aw * 0.3", "ay + ah * 0.37", 1, "print_coral", 5)]


PAINTED = {"poplars": 0.7458, "windmill": 1.3971, "still": 1.4608, "portrait": 0.8655, "planes": 1.2535, "hay": 1.9727}  # old paintings of the Cleveland Museum of Art (CC0), and how much wider than high each is
CARPETS = {"lotto": (0.5908, 0.172, 0.119), "turkmen": (1.4814, 0.135, 0.175)}  # old carpets: the same, and how broad the border is, sideways and up


def painted(k, name, z):
    """A painting that fills the field aw_ by ah_: as large as covers it, its middle in the middle, never drawn out."""
    wide = PAINTED[name]
    tall = f"max(aw_ / {wide}, ah_)"
    return shell(2, [[f"({x}) * aw_", f"({y}) * ah_", 0] for y in (-0.5, 0.5) for x in (-0.5, 0.5)], 0.001, [0, "h / 2", z], f"canvas_{name}", ALL, points=[[f"0.5 + ({x}) * aw_ / ({wide} * {tall})", f"0.5 + ({y}) * ah_ / {tall}"] for y in (-0.5, 0.5) for x in (-0.5, 0.5)], steps=1, hide="back left right top bottom", when=f"art == {k}")


def carpet(k, name, along):
    """A carpet laid out rw by d: its border keeps its breadth all round, of its field as much is seen as the size asks for. `along`: its length lies along x."""
    wide, bu, bv = CARPETS[name]
    u, v = ("d", "rw") if along else ("rw", "d")
    tall = f"max({u} / {wide}, {v})"
    bx, by = f"({bu} * {wide} * {tall})", f"({bv} * {tall})"  # the border in metres
    U = [(f"0 - {u} / 2", "0"), (f"{bx} - {u} / 2", str(bu)), (f"{u} / 2 - {bx}", str(round(1 - bu, 4))), (f"{u} / 2", "1")]
    V = [(f"0 - {v} / 2", "0"), (f"{by} - {v} / 2", str(bv)), (f"{v} / 2 - {by}", str(round(1 - bv, 4))), (f"{v} / 2", "1")]
    fields = []
    for i in range(3):
        for j in range(3):
            lo, hi = (lambda q, long, b, whole: (q[1], q[2]) if q[0] != 1 else (f"0.5 - ({long} - 2 * {b}) / (2 * {whole})", f"0.5 + ({long} - 2 * {b}) / (2 * {whole})"))((i, U[i][1], U[i + 1][1]), u, bx, f"({wide} * {tall})")
            under, over = (lambda q, long, b, whole: (q[1], q[2]) if q[0] != 1 else (f"0.5 - ({long} - 2 * {b}) / (2 * {whole})", f"0.5 + ({long} - 2 * {b}) / (2 * {whole})"))((j, V[j][1], V[j + 1][1]), v, by, tall)
            corners = [(a, b) for b in (V[j][0], V[j + 1][0]) for a in (U[i][0], U[i + 1][0])]
            place = [[b, 0, a] if along else [a, 0, f"0 - ({b})"] for a, b in corners]
            spots = [[p, q] for q in (under, over) for p in (lo, hi)]
            fields.append(shell(2, place, 0.001, [0, "pile + 0.0012", 0], f"pile_{name}", ALL, points=spots, steps=1, hide="back left right top bottom", when=f"weave == {k}"))
    return fields


TILES = dict(nx="clamp(round(aw / sqrt(aw * ah / 12)), 2, 5)", ny="clamp(floor(16 / nx), 1, max(1, round(ah / aw * nx)))", cw="aw / nx", ch_="ah / ny")
face_z = "-d / 2 + deep - 0.011"
picture = recipe("picture", "Picture", M + "pictures of 20 x 30 cm to 1.00 x 1.50 m, frame 1 to 5 cm wide by 2 to 4 cm deep, mount of 4 to 10 cm, unframed canvas of 2 to 4 cm, glass of 2 mm; centre at 1.55 m above the floor. The paintings: Cleveland Museum of Art, CC0, 1958.32, 1967.19, 2018.258, 1987.136, 1947.209, 1975.20", ["w", "h", "d"],
    [W(0.6, 0.12, 2), H(0.8, 0.12, 2), D(0.03, 0.018, 0.06, "Espessura", "Depth"), choice("style", "Montagem", "Build", "mount", ("mount", "Moldura e passe-partout", "Frame and mount"), ("frame", "Só moldura", "Frame only"), ("float", "Tela em moldura flutuante", "Canvas in a floating frame"), ("canvas", "Tela sem moldura", "Bare canvas")), length("rim", "Largura da moldura", "Frame width", 0.02, 0.008, 0.08, when="style < 2"), length("mat", "Largura do passe-partout", "Mount width", 0.07, 0.02, 0.2, when="style == 0"), ART, switch("glazed", "Vidro", "Glass", True, when="style < 2"), FRAME("oak_natural", "style < 3")],
    [mitred("w", "h", "fr", "d", [0, "h / 2", 0], "frame", when="style < 3"), box("w - 0.012", "h - 0.012", "deep - 0.012", [0, 0.006, "-d / 2 + (deep - 0.012) / 2 + 0.0005"], ["laminate", "linen"], ALL, pick="style < 2 ? 0 : 1", when="style < 2"),
     box("w - 2 * inset", "h - 2 * inset", "deep - 0.0115", [0, "inset", "-d / 2 + (deep - 0.0115) / 2 + 0.0005"], "linen", ALL, when="style > 1", round=0.0015), box("w - 0.004", "h - 0.004", 0.004, [0, 0.002, "-d / 2 + 0.003"], "frame", ALL, when="style == 2"),
     prism(0.0025, [["-w / 2 + fr - 0.003", "fr - 0.003"], ["w / 2 - fr + 0.003", "fr - 0.003"], ["w / 2 - fr + 0.003", "h - fr + 0.003"], ["-w / 2 + fr - 0.003", "h - fr + 0.003"]], [0, 0, face_z + " + 0.0015"], "paper_white", ALL, holes=[[["-aw_ / 2", "h / 2 - ah_ / 2"], ["aw_ / 2", "h / 2 - ah_ / 2"], ["aw_ / 2", "h / 2 + ah_ / 2"], ["-aw_ / 2", "h / 2 + ah_ / 2"]]], when="style == 0"),
     art(face_z, dict(ax="0", ay="h / 2", aw="aw_", ah="ah_", kd="art", sd="17")), *[painted(6 + n, who, face_z + " + 0.0012") for n, who in enumerate(PAINTED)], box("w - 2 * fr + 0.004", "h - 2 * fr + 0.004", 0.002, [0, "fr - 0.002", "d / 2 - 0.0035"], "glass", NEAR, when="style < 2 && glazed", hide="left right top bottom")],
    dict(fr="style == 0 || style == 1 ? min(rim, min(w, h) * 0.2) : 0.007", inset="style == 2 ? 0.016 : 0", deep="style == 2 ? d - 0.003 + 0.007 : style == 3 ? d + 0.007 : d", mt="style == 0 ? min(mat, min(w, h) * 0.24) : 0", aw_="style < 2 ? w - 2 * (fr + mt) : w - 2 * inset - 0.003", ah_="style < 2 ? h - 2 * (fr + mt) : h - 2 * inset - 0.003"),
    against="inside", mount="max(0.1, 1.55 - h / 2)", facts=[fact("art", "Área da imagem", "Picture area", "aw_ * ah_", "m2")])

# ------------------------------------------------------------------ a wall of pictures
WEIGH = lambda q: f"(rows < 2 ? 1 : ({q}) % rows == 0 ? 1.3 : ({q}) % rows == 1 ? 0.7 : 1)"
CELL = dict(c_="k % cols", r_="floor(k / cols)", tall="h - gp * (rows - 1)", cwide="(w - gp * (cols - 1)) / cols",
            wt=WEIGH("r_ + c_"), before=f"r_ == 0 ? 0 : r_ == 1 ? {WEIGH('c_')} : {WEIGH('c_')} + {WEIGH('c_ + 1')}",
            oh="lay == 0 ? tall / rows : rows < 2 ? h * (c_ % 2 == 0 ? 1 : 0.68) : tall * wt / rows", oy="lay == 0 ? (tall / rows + gp) * r_ + oh / 2 : rows < 2 ? h / 2 : tall * before / rows + gp * r_ + oh / 2", ow="cwide", ox="-w / 2 + (cwide + gp) * c_ + cwide / 2")
SPOT = dict(CELL, mt_="min(mat, min(ow, oh) * 0.22)", ax="ox", ay="oy", aw="ow - 2 * (fr + mt_)", ah="oh - 2 * (fr + mt_)", kd="(k * 5 + first + (cols == 6 ? 2 * r_ : 0)) % 6", sd="17 + k * 101")
picture_set = recipe("picture_set", "Set of pictures", M + "sets of 3 to 12 pictures of 20 x 30 cm to 50 x 70 cm, with 4 to 8 cm between them; centre of the set at 1.55 m above the floor", ["w", "h", 0.024],
    [W(1.5, 0.5, 3.6), H(1.0, 0.25, 2), count("cols", "Colunas", "Columns", 3, 2, 6), count("rows", "Fileiras", "Rows", 2, 1, 3), choice("lay", "Arranjo", "Layout", "mixed", ("grid", "Alinhado", "Grid"), ("mixed", "Desencontrado", "Staggered")), length("gap", "Espaço entre os quadros", "Gap", 0.05, 0.02, 0.12), length("rim", "Largura da moldura", "Frame width", 0.014, 0.008, 0.04), length("mat", "Largura do passe-partout", "Mount width", 0.045, 0, 0.1), count("first", "Ordem das estampas", "Order of the pictures", 1, 0, 5), FRAME("walnut_warm")],
    [mitred("ow", "oh", "fr", 0.024, ["ox", "oy", 0], "frame", count="cols * rows", let=CELL, ease=0.002), box("ow - 2 * fr + 0.004", "oh - 2 * fr + 0.004", 0.0155, ["ox", "oy - oh / 2 + fr - 0.002", "-0.012 + 0.0083"], "paper_white", ALL, let=dict(k="i", **CELL), count="cols * rows", hide="left right top bottom back"), art("0.0045", SPOT, "cols * rows", MID)],
    dict(gp="min(gap, 0.3 * min(w / cols, h / rows))", fr="min(rim, 0.12 * min(w / cols, h / rows))"), fixed="z", against="inside", mount="max(0.1, 1.55 - h / 2)", facts=[fact("pictures", "Quadros", "Pictures", "cols * rows")])

# ------------------------------------------------------------------ mirror
OUT = lambda e: [[f"-w / 2 + ({e})", e, f"max(0.003, rb - ({e}))"], [f"w / 2 - ({e})", e, f"max(0.003, rb - ({e}))"], [f"w / 2 - ({e})", f"h - ({e})", f"max(0.003, rt - ({e}))"], [f"-w / 2 + ({e})", f"h - ({e})", f"max(0.003, rt - ({e}))"]]
RAY = dict(a_="i * 360 / rays", cx="cos(a_)", cy="sin(a_)", far_="1 / sqrt(cx * cx / (w * w / 4) + cy * cy / (h * h / 4)) * (i % 2 == 0 ? 1 : 0.8) - 0.006", r0="core + 0.012")
mirror = recipe("mirror", "Mirror", M + "wall mirror of 40 cm to 1.20 m, glass of 4 mm with a bevel of 1 to 2 cm, frame of 1 to 6 cm by 2 to 4 cm deep, centre at 1.55-1.60 m above the floor", ["w", "h", 0.032],
    [W(0.75, 0.3, 1.8), H(0.75, 0.3, 1.8), choice("form", "Formato", "Shape", "sun", ("round", "Redondo", "Round"), ("arch", "Arco", "Arch"), ("rect", "Retangular", "Rectangular"), ("sun", "Sol", "Sunburst"), ("window", "Janela", "Window")), length("rim", "Largura da moldura", "Frame width", 0.025, 0.01, 0.08, when="form != 3"), length("disc", "Vidro do sol", "Glass of the sun", 0.34, 0.15, 0.7, when="form == 3"), switch("bevel", "Borda bisotada", "Bevelled edge", True, when="form != 4"), FRAME("brass")],
    [prism(0.032, OUT("0"), [0, 0, 0], "frame", ALL, holes=[OUT("fr")], round=0.005, when="form != 3"), prism(0.004, OUT("fr - 0.003"), [0, 0, "0.002 - 0.004"], "mirror_clean", ALL, when="form != 3"), prism(0.012, OUT("0.006"), [0, 0, -0.0095], "laminate", MID, when="form != 3"),
     prism(0.001, OUT("fr + 0.001"), [0, 0, 0.0004], "glass_frosted", NEAR, holes=[OUT("fr + bv")], when="form != 3 && form != 4 && bevel"),
     on("form == 4", [box(0.014, "h - 2 * fr", 0.012, ["-w / 2 + fr + (w - 2 * fr) * (i + 1) / panes", "fr", 0.0065], "frame", ALL, count="panes - 1", round=0.003, hide="top bottom", grain="y"), box("w - 2 * fr", 0.014, 0.011, [0, "h * 0.34 * (i + 1) - 0.007 + 0.05", 0.0062], "frame", ALL, count="h > 0.8 ? 2 : 1", round=0.003, hide="left right", grain="x")]),
     on("form == 3", [cyl("core + 0.022", 0.014, [0, "h / 2 - 0.007", -0.006], "frame", ALL, turn=[90, 0, 0], round=0.003), lathe([["core - 0.004", 0.0], ["core + 0.026", 0.0], ["core + 0.026", 0.008, 0.004], ["core + 0.011", 0.014, 0.006], ["core - 0.004", 0.008]], [0, "h / 2", 0.0012], "frame", MID, turn=[90, 0, 0]), cyl("core", 0.004, [0, "h / 2 - 0.002", 0.0035], "mirror_clean", ALL, turn=[90, 0, 0]), lathe([["core - 0.016", 0.0], ["core - 0.003", 0.0], ["core - 0.003", 0.001], ["core - 0.016", 0.0012]], [0, "h / 2", 0.0055], "glass_frosted", NEAR, turn=[90, 0, 0], when="bevel"),
                      prism(0.006, [["-0.004", "r0"], [0.004, "r0"], ["0.0045 + 0.007 * (i % 2 == 0 ? 1 : 0)", "far_ - 0.02"], [0, "far_"], ["-0.0045 - 0.007 * (i % 2 == 0 ? 1 : 0)", "far_ - 0.02"]], [0, "h / 2", "-0.006 - 0.003 * (i % 2)"], "frame", MID, let=RAY, count="rays", turn=[0, 0, "a_ - 90"], round="0.001"),
                      sheet(0.004, [["-0.004 * cy + r0 * cx", "h / 2 + 0.004 * cx + r0 * cy", -0.004], ["0.004 * cy + r0 * cx", "h / 2 - 0.004 * cx + r0 * cy", -0.004], ["0.008 * cy + far_ * cx", "h / 2 - 0.008 * cx + far_ * cy", -0.004], ["-0.008 * cy + far_ * cx", "h / 2 + 0.008 * cx + far_ * cy", -0.004]], [0, 0, 0], "frame", FAR, let=RAY, count="rays")])],
    dict(fr="min(rim, min(w, h) * 0.2)", rt="form == 2 || form == 4 ? 0.006 : form == 1 ? w / 2 - 0.001 : min(w, h) / 2 - 0.001", rb="form == 0 ? min(w, h) / 2 - 0.001 : 0.006", bv="min(0.018, min(w, h) * 0.05)", panes="max(2, round(w / 0.28))", core="min(disc, min(w, h) * 0.6) / 2", rays="2 * round(clamp(core * 110, 10, 24))"),
    fixed="z", over=0.03, loose=True, against="inside", mount="max(0.1, 1.55 - h / 2)", clear=dict(front=0.5), anchors=[anchor("look", "stand", [0, 0, 0.6], 180)])

# ------------------------------------------------------------------ curtain
def fold_line(t, b):
    """A strip of cloth seen from above, one whole wave, `2 * t` thick: its ends are cut square to the cloth, where its slope is (fc, -fs), so that the next strip goes on with no edge between them."""
    at = lambda x, y, s: [f"{x} + {2 * t} * {s} * fs", f"{y} + {2 * t} * fc"]  # the other face of the cloth
    front = [["-sw / 2 - 0.0005 * fc", f"0.0005 * fs - {t}"], ["0", f"-{t}"], ["sw / 2 + 0.0005 * fc", f"-0.0005 * fs - {t}"]]
    return [[*front[0], 0, b], [*front[1], 0, f"-({b})"], front[2], [*at(*front[2], 1), 0, b], [*at(*front[1], -1), 0, f"-({b})"], at(*front[0], 1)]


zigzag = lambda t: [["-sw / 2", f"-{t}"], ["-sw / 4", f"-{t} - bw"], ["sw / 4", f"bw - {t}"], ["sw / 2", f"-{t}"], ["sw / 2", t], ["sw / 4", f"bw + {t}"], ["-sw / 4", f"{t} - bw"], ["-sw / 2", t]]  # the same wave from farther off
WEDGE = [["-sw / 2", "bw"], [0, "-bw"], ["sw / 2", "bw"]]  # and from very far


def drape(side, id, when):
    """One leaf of a curtain: `ns` strips, each a whole wave of the cloth, that close on one another like a concertina; its rings follow. side: -1 hangs from the left end, 1 from the right."""
    mid = f"{side} * (half - sw * (i + 0.5))"
    mine = lambda c=None: dict(count="2 * ns", when=f"({when}) && i < ns" + (f" && ({c})" if c else ""), moves=id)
    parts = [[upright(cloth_, "ct - 0.012 - hem_", [mid, "0.012 + hem_", "zc"], "cloth", lv, **mine()), upright(hem, "hem_", [mid, 0.012, "zc"], ["trim", "cloth"], lv, pick="band > 0.02 ? 0 : 1", **mine())] for cloth_, hem, lv in ((fold_line(0.0015, "bw"), fold_line(0.0024, "bw"), NEAR), (zigzag(0.0015), zigzag(0.0024), [1, 1]))] + [
             upright(WEDGE, "ct - 0.012 - hem_", [mid, "0.012 + hem_", "zc"], "cloth", FAR, **mine()), upright(WEDGE, "hem_", [mid, 0.012, "zc"], ["trim", "cloth"], FAR, pick="band > 0.02 ? 0 : 1", **mine()),
             cyl(0.004, "top_ - ct + 0.02", [f"{side} * (half - sw * i)", "ct - 0.012", "zc"], "plastic_white", NEAR, **mine("i % 2 == 0 && hang == 1")),
             tube(0.0024, [[0, f"{0.0205 * c:.4f}", f"{0.0205 * s_:.4f}"] for c, s_ in cuts(10)] + [[0, 0.0205, 0]], [f"{side} * (half - sw * (i - ns))", "ring_y", "zc"], "metal", NEAR, count="2 * ns", when=f"({when}) && i >= ns && i % 2 == 0 && hang == 0", moves=id)]
    move = lambda **k: dict(id=id, name=two(*{"left": ("Folha esquerda", "Left curtain"), "right": ("Folha direita", "Right curtain")}[id]), kind="fold", each="2 * ns", open=-80 * side, seconds=1.6, **k)
    return parts, [move(axis=[0, 1, 0], at=[f"{side} * (half - sw * i)", 0, "zc"], width=f"{-side} * sw", when=f"({when}) && i < ns"), move(axis=[1, 0, 0], at=[f"{side} * (half - sw * (i - ns))", "ring_y", "zc"], width=f"{-side} * sw * (i - ns) / max(i, 1)", when=f"({when}) && i >= ns")]


left, left_moves = drape(-1, "left", "1")
right, right_moves = drape(1, "right", "leaves == 0")
BRACKET = dict(brk="-(w / 2 - 0.075) + (w - 0.15) * i / (nb - 1)")
curtain = recipe("curtain", "Curtain", M + "curtain 1.20 to 5.00 m wide and 2.20 to 2.80 m high, fabric with twice the width in pleats, hem of 8 to 10 cm at 1 cm above the floor, rod of 19 to 28 mm at 8-10 cm from the wall with rings, a bracket every 1.50 to 2.00 m", ["w", "h", 0.14],
    [W(2.0, 0.6, 5), H(2.35, 0.8, 3.2), UP(0, 1.6, "Altura da bainha ao piso", "Hem above the floor"), choice("hang", "Suporte", "Hung from", "rod", ("rod", "Varão com argolas", "Rod with rings"), ("rail", "Trilho", "Rail")), choice("leaves", "Folhas", "Curtains", "two", ("two", "Duas, abrem para os lados", "Two, open to the sides"), ("one", "Uma, abre para a esquerda", "One, opens to the left")), ratio("full", "Franzido", "Fullness", 0.6), length("band", "Barra de outra cor", "Band of another colour", 0.3, 0, 0.8, step=0.05), switch("sheer", "Voil por trás", "Sheer behind", True), CLOTH("cloth_petrol"), CLOTH("cloth_sand", "Tecido da barra", "Band fabric", "trim", "band > 0.02"), METAL("brass", "Varão ou trilho", "Rod or rail")],
    [left, right, cyl(0.024, 0.005, ["brk", "top_ - 0.016", -0.0675], "metal", NEAR, let=BRACKET, count="nb", turn=[90, 0, 0], round=0.0015, when="hang == 0"),
     on("hang == 0", [cyl(0.0125, "w - 0.05", [0, "top_ - (w - 0.05) / 2", "zc"], "metal", ALL, turn=[0, 0, 90], grain="y"), ball(0.022, [f"{sg} * (w / 2 - 0.022)", "top_", "zc"], "metal", NEAR, count=2), cyl(0.02, 0.036, [f"{sg} * (w / 2 - 0.022)", "top_ - 0.018", "zc"], "metal", FROM_MID, count=2, turn=[0, 0, 90]), cyl(0.0155, 0.012, [f"{sg} * (w / 2 - 0.044)", "top_ - 0.006", "zc"], "metal", NEAR, count=2, turn=[0, 0, 90]), bar(0.005, [["brk", "top_ - 0.018", -0.068], ["brk", "top_ - 0.018", "zc + 0.014"], ["brk", "top_ - 0.002", "zc + 0.018"]], [0, 0, 0], "metal", MID, let=BRACKET, count="nb")]),
     on("hang == 1", [box("w", 0.022, 0.026, [0, "h - 0.022", "zc"], "metal", ALL, round=0.002), box(0.008, 0.012, "w", [0, "h - 0.0255", "zc"], "shadow_gap", NEAR, turn=[0, 90, 0], hide="top"), box(0.03, 0.006, 0.09, ["brk", "h - 0.007", -0.025], "metal", MID, let=BRACKET, count="nb", round=0.001)]),
     on("sheer", [upright([["-w / 2 + 0.07 + q0", 0, 0, 0.009], ["-w / 2 + 0.07 + q0 + vw / 2", 0, 0, -0.009], ["-w / 2 + 0.0708 + q0 + vw", 0], ["-w / 2 + 0.0708 + q0 + vw", 0.0014, 0, 0.009], ["-w / 2 + 0.07 + q0 + vw / 2", 0.0014, 0, -0.009], ["-w / 2 + 0.07 + q0", 0.0014]], "ct - 0.03", [0, 0.015, -0.035], "voile", NEAR, let=dict(q0="vw * i"), count="nv"), box("w - 0.14", "ct - 0.03", 0.004, [0, 0.015, -0.035], "voile", FROM_MID, hide="top bottom left right"), cyl(0.005, "w - 0.1", [0, "ct - 0.012 - (w - 0.1) / 2", -0.035], "metal", NEAR, turn=[0, 0, 90]), box(0.012, 0.012, 0.033, [f"{sg} * (w / 2 - 0.056)", "ct - 0.018", -0.0535], "metal", NEAR, count=2, round=0.002)])],
    dict(zc="0.028", half="w / 2 - (hang == 0 ? 0.052 : 0.012)", top_="h - 0.024", ring_y="top_ - 0.0055", ct="hang == 0 ? ring_y - 0.021 : h - 0.03", leaf="leaves == 0 ? half : 2 * half", ns="2 * max(1, round(leaf / (0.36 - 0.12 * full)))", sw="leaf / ns", bw="min(0.01 + 0.026 * full, sw * 0.2)", fs="sin(2 * atan2(4 * bw, sw))", fc="cos(2 * atan2(4 * bw, sw))", hem_="band > 0.02 ? min(band, h * 0.5) : 0.09", nb="max(2, ceil((w - 0.15) / 1.8) + 1)", nv="max(2, round((w - 0.14) / 0.28))", vw="(w - 0.14) / nv"),
    fixed="z", against="inside", mount="up", over=0.02, moving=left_moves + right_moves, anchors=[anchor("pull", "hand", [0, "min(h * 0.6, 1.2)", 0.05], 180)], facts=[fact("cloth", "Tecido", "Cloth", "2 * w * h", "m2")])

# ------------------------------------------------------------------ blinds
CHAIN = lambda x, top, long, z: [tube(0.0016, [[x, top, v(z, -0.012)], [x, v(top, f"-({long})"), v(z, -0.012)], [x, v(top, f"-({long})", -0.012), z], [x, v(top, f"-({long})"), v(z, 0.012)], [x, top, v(z, 0.012)]], [0, 0, 0], "plastic_white", MID, section="square")]
strip = dict(count="ns", moves="blind")
roller = recipe("blind_roller", "Roller blind", M + "roller blind 60 cm to 3.00 m wide and up to 3.00 m high, tube of 38 to 45 mm, fabric of 0.5 mm, bands of 7.5 cm on the day-and-night kind, weight of 25 mm in the hem, bead chain", ["w", "h", 0.09],
    [W(1.4, 0.4, 3), H(1.5, 0.5, 3), UP(0.9, 1.6), choice("weave", "Tecido", "Fabric type", "plain", ("plain", "Liso", "Plain"), ("zebra", "Dia e noite, em faixas", "Day and night, banded"), ("striped", "Listrado", "Striped")), choice("side", "Corrente", "Chain", "right", ("left", "À esquerda", "Left"), ("right", "À direita", "Right")), switch("cover", "Caixa em volta do rolo", "Cassette round the roll", False), CLOTH("cloth_sand"), CLOTH("cloth_terracotta", "Tecido das listras", "Stripe fabric", "trim", "weave == 2"), METAL("alu_white", "Suportes e barra", "Brackets and bar")],
    [box("w - 0.05", "sh + (i == ns - 1 ? 0.004 : 0)", 0.0016, [0, "0.02 + sh * i", "zc"], ["cloth", "voile", "trim"], ALL, pick="i % 2 == 0 ? 0 : weave == 0 ? 0 : weave", hide="top bottom", joined=True, **strip),
     box("w - 0.046", 0.024, 0.014, [0, 0, "zc"], "metal", ALL, when="i == 0", round=0.004, **strip), box(0.005, 0.02, 0.0155, [f"{sg} * (w - 0.044) / 2", 0.002, "zc"], "plastic_grey", NEAR, count="2 * ns", when="i < 2", moves="blind", round=0.001),
     cyl("rr - 0.001", "w - 0.05", [0, "h - 0.04 - (w - 0.05) / 2", "zc - rr"], "cloth", ALL, turn=[0, 0, 90]), cyl(0.013, "w - 0.016", [0, "h - 0.04 - (w - 0.016) / 2", "zc - rr"], "metal", NEAR, turn=[0, 0, 90]), box(0.004, 0.074, 0.075, [f"{sg} * (w / 2 - 0.003)", "h - 0.079", -0.007], "metal", MID, count=2, round=0.0015),
     CHAIN("sd * (w / 2 - 0.014)", "h - 0.04", "min(1.1, h * 0.7)", "zc - rr"), cyl(0.0145, 0.008, ["sd * (w / 2 - 0.013)", "h - 0.044", "zc - rr"], "plastic_white", NEAR, turn=[0, 0, 90]),
     on("cover", [box("w - 0.008", 0.0035, 0.082, [0, "h - 0.004", 0.0], "metal", MID, round=0.001), box("w - 0.008", 0.082, 0.0035, [0, "h - 0.0825", 0.0425], "metal", ALL, round=0.001)])],
    dict(sd="side == 0 ? -1 : 1", ch="h - 0.06", ns="max(4, round(ch / 0.075))", sh="ch / ns", rr="0.018 + 0.0022 * h", zc="0.022"),
    fixed="z", against="inside", mount="up", over=0.02, moving=[dict(id="blind", name=two("Persiana", "Blind"), say=dict(pt=["Subir", "Descer"], en=["Raise", "Lower"]), kind="track", axis=[1, 0, 0], each="ns", at=[0, "0.02 + sh * (i + 0.5)", "zc"], start="0.02 + sh * (i + 0.5)", span="sh", path=[[0, 0, "zc"], [0, "h - 0.04", "zc"], [0, "h - 0.04 + rr * 0.7", "zc - rr * 0.3"], [0, "h - 0.04 + rr * 0.7", "zc - rr * 0.6"]], open="ch - sh - 0.02", seconds=2.5)], anchors=[anchor("chain", "hand", ["sd * (w / 2 - 0.013)", "h * 0.4", 0], 180)])

TALL, Y_I = "(h - 0.085)", "(0.04 + pitch * (i + 0.5))"
arc_slat = [["-hb * co - th * si", "hb * si - th * co", 0, "-cr"], ["hb * co - th * si", "-hb * si - th * co"], ["hb * co + th * si", "-hb * si + th * co", 0, "cr"], ["-hb * co + th * si", "hb * si + th * co"]]
venetian = recipe("blind_venetian", "Venetian blind", M + "horizontal blind with aluminium slats of 25 mm or wooden slats of 50 mm, one every 21 or 42 mm, rail of 40 x 40 mm, cord up to 70 cm, 40 cm to 2.40 m wide", ["w", "h", 0.07],
    [W(1.4, 0.35, 2.4), H(1.4, 0.4, 2.4), UP(0.95, 1.6), choice("slat", "Lâmina", "Slat", "wide", ("narrow", "25 mm", "25 mm"), ("wide", "50 mm", "50 mm")), angle("tilt", "Inclinação das lâminas", "Slat angle", 22, 0, 60), switch("tape", "Fita larga nos cordões", "Wide tapes", False, when="slat == 1"), choice("side", "Comandos", "Controls", "left", ("left", "À esquerda", "Left"), ("right", "À direita", "Right")), stuff("slats", "Lâminas", "Slats", "oak_natural", "wood paint metal"), stuff("rail", "Trilho", "Rail", "oak_natural", "wood paint metal")],
    [prism("w - 0.012", arc_slat, [0, Y_I, "zs"], "slats", MID, count="ns", turn=[0, -90, 0], moves="tilt", grain="z"), box("w - 0.012", f"{TALL} * 0.085", 0.012, [0, f"0.04 + {TALL} / 8 * (i + 0.2)", "zs"], "slats", FAR, count=8, hide="top bottom left right", moves="lift", grain="x"), box("w - 0.012", f"{TALL} / 8", 0.006, [0, f"0.04 + {TALL} / 8 * i", "zs"], "shadow_gap", FAR, count=8, hide="top bottom left right", moves="lift"),
     box("w - 0.01", 0.02, "2 * hb", [0, 0.004, "zs"], "rail", ALL, count="ns", when="i == 0", round=0.003, moves="lift", grain="x"), box("w", 0.042, 0.052, [0, "h - 0.042", -0.008], "rail", ALL, round=0.002, grain="x"), box("w - 0.02", 0.004, 0.02, [0, "h - 0.0435", "zs"], "shadow_gap", NEAR, hide="top"),
     box("wide_ ? 0.022 : 0.0016", "pitch", 0.0009, ["-w / 2 + tl + (w - 2 * tl) * (i % nc) / (nc - 1)", "0.04 + pitch * floor(i / nc)", "zs + hb + 0.002"], "linen", MID, count="ns * nc", hide="top bottom", moves="lift"),
     tube(0.004, [["sd * (w / 2 - 0.07)", "h - 0.045", "zs + 0.018"], ["sd * (w / 2 - 0.072)", "h * 0.42", "zs + 0.031"]], [0, 0, 0], "rail", MID), tube(0.0014, [["sd * (w / 2 - 0.12) + 0.004 * i", "h - 0.045", "zs + 0.018"], ["sd * (w / 2 - 0.12)", "h * 0.5", "zs + 0.032"]], [0, 0, 0], "linen", NEAR, count=2, section="square"), lathe([[0, -0.045], [0.009, -0.043, 0.004], [0.004, 0.0], [0, 0.002]], ["sd * (w / 2 - 0.12)", "h * 0.5", "zs + 0.032"], "rail", NEAR)],
    dict(b="slat == 0 ? 0.025 : 0.05", hb="b / 2", ns=f"clamp(round({TALL} / (b * 0.85)), 8, 100)", pitch=f"{TALL} / ns", nc="w > 1.5 ? 3 : 2", tl="min(0.16, w * 0.2)", wide_="slat == 1 && tape", co="cos(tilt)", si="sin(tilt)", th="slat == 0 ? 0.0004 : 0.0011", cr="slat == 0 ? 0.0022 : 0.0012", zs="0.006", sd="side == 0 ? -1 : 1"),
    fixed="z", against="inside", mount="up", over=0.02, moving=[dict(id="tilt", name=two("Lâminas", "Slats"), say=dict(pt=["Fechar", "Abrir"], en=["Close", "Open"]), kind="hinge", axis=[1, 0, 0], each="ns", at=[0, Y_I, "zs"], open="74 - tilt", seconds=0.8, on="lift"), dict(id="lift", name=two("Persiana", "Blind"), say=dict(pt=["Subir", "Descer"], en=["Raise", "Lower"]), kind="slide", axis=[0, 1, 0], each="ns", open=f"h - 0.05 - (ns - i) * (th * 2 + 0.0012) - hb * si - {Y_I}", seconds=2.2)],
    anchors=[anchor("cord", "hand", ["sd * (w / 2 - 0.12)", "h * 0.5", 0.03], 180)], facts=[fact("slats", "Lâminas", "Slats", "ns")])

X_I = "(-w / 2 + pv * (i + 0.5))"
vertical = recipe("blind_vertical", "Vertical blind", M + "vertical blind with fabric vanes of 89 or 127 mm and 0.5 mm, overlapping 1 to 2 cm, weight of 3 cm at the foot, rail of 40 x 25 mm, up to 5.00 m wide and 3.00 m high", ["w", "h", "bv * 0.9 + 0.02"],
    [W(2.0, 0.6, 5), H(2.3, 0.8, 3), UP(0, 1.6), choice("vane", "Lâmina", "Vane", "wide", ("narrow", "89 mm", "89 mm"), ("wide", "127 mm", "127 mm")), angle("tilt", "Ângulo das lâminas", "Vane angle", 28, 12, 60), choice("side", "Recolhe para", "Gathers to the", "left", ("left", "Esquerda", "Left"), ("right", "Direita", "Right")), CLOTH("cloth_cream", "Lâminas", "Vanes"), METAL("alu_white", "Trilho", "Rail")],
    [box("bv", "h - 0.075", 0.0018, [X_I, 0.012, "zv"], "cloth", ALL, count="nv", turn=[0, "tilt", 0], moves="tilt_", hide="top bottom"), box("bv - 0.006", 0.028, 0.0034, [X_I, 0.013, "zv"], "cloth", NEAR, count="nv", turn=[0, "tilt", 0], moves="tilt_", round=0.0008), box("bv * 0.5", 0.02, 0.0042, [X_I, "h - 0.074", "zv"], "plastic_white", NEAR, count="nv", turn=[0, "tilt", 0], moves="tilt_", round=0.001),
     cyl(0.003, 0.03, [X_I, "h - 0.056", "zv"], "plastic_white", NEAR, count="nv", moves="draw"), box("w", 0.026, 0.042, [0, "h - 0.026", "zv"], "metal", ALL, round=0.002, grain="x"), box("w - 0.02", 0.003, 0.012, [0, "h - 0.0275", "zv"], "shadow_gap", NEAR, hide="top"), box(0.03, 0.004, "zv + dd / 2 - 0.002", ["-(w / 2 - 0.1) + (w - 0.2) * i / (nk - 1)", "h - 0.0025", "(zv - dd / 2) / 2"], "metal", MID, count="nk", round=0.001),
     CHAIN("sd * (w / 2 - 0.004)", "h - 0.02", "min(1.3, h * 0.65)", "zv + 0.024"), box(0.012, 0.05, 0.028, ["sd * (w / 2 - 0.004)", "h - 0.045 - min(1.3, h * 0.65)", "zv + 0.024"], "plastic_white", NEAR, round=0.003)],
    dict(bv="vane == 0 ? 0.089 : 0.127", nv="max(4, round(w / (bv * 0.87)))", pv="w / nv", dd="bv * 0.9 + 0.02", zv="0.01", sd="side == 0 ? -1 : 1", nk="max(2, ceil(w / 1.2))"),
    fixed="z", against="inside", mount="up", over=0.04, moving=[dict(id="tilt_", name=two("Lâminas", "Vanes"), say=dict(pt=["Girar", "Voltar"], en=["Turn", "Turn back"]), kind="hinge", axis=[0, 1, 0], each="nv", at=[X_I, 0, "zv"], open="86 - tilt", seconds=0.8, on="draw"), dict(id="draw", name=two("Persiana", "Blind"), kind="slide", axis=[1, 0, 0], each="nv", open=f"(side == 0 ? -w / 2 + 0.05 + 0.014 * i : w / 2 - 0.05 - 0.014 * (nv - 1 - i)) - {X_I}", seconds=2)],
    anchors=[anchor("cord", "hand", ["sd * (w / 2)", "h * 0.45", "zv + 0.03"], 180)], facts=[fact("vanes", "Lâminas", "Vanes", "nv")])


# ------------------------------------------------------------------ rugs
WOOL = lambda id, pt, en, d, when=None: stuff(id, pt, en, d, "carpet fabric", when)
THREE = lambda a, b, c, when=None: [WOOL("ground", "Cor do fundo", "Ground colour", a), WOOL("second", "Segunda cor", "Second colour", b, when), WOOL("third", "Terceira cor", "Third colour", c, when)]
PILE = length("pile", "Altura do pelo", "Pile height", 0.014, 0.006, 0.04, "y", step=0.001)


def knot(points, lift, m, at=("0", "0"), lv=ALL, **k):
    """A figure of the rug, carved a hair above what lies under it. points: (x, -z) from `at`."""
    return upright(points, f"0.003 + {lift} * {PAGE}", [at[0], "pile - 0.003", at[1]], m, lv, **k)


patch = lambda a, b, x, z, lift, m, lv=ALL, **k: box(a, f"0.003 + {lift} * {PAGE}", b, [x, "pile - 0.003", z], m, lv, hide="bottom", **k)
DIAMOND = lambda a, b: [[0, f"-({b})"], [a, 0], [0, b], [f"-({a})", 0]]
CELLS = dict(cx_="-fw / 2 + fw / gx * (i % gx + 0.5)", cz_="-fd / 2 + fd / gz * (floor(i / gx) + 0.5)")
rug = recipe("rug", "Rug", M + "rugs of 1.40 x 2.00, 2.00 x 2.50 and 2.50 x 3.50 m, pile of 6 to 30 mm, border of 15 to 30 cm, fringe of 5 to 8 cm on the short sides. The old carpets: Cleveland Museum of Art, CC0, 2015.61 and 2008.223", ["w", "pile + 0.006", "d"],
    [W(2.3, 0.6, 5, "Comprimento", "Length"), D(1.6, 0.5, 4, "Largura", "Width"), PILE, choice("weave", "Estampa", "Pattern", "lotto", ("border", "Barra e medalhão", "Border and medallion"), ("kilim", "Losangos", "Diamonds"), ("stripes", "Listras", "Stripes"), ("abstract", "Formas soltas", "Loose shapes"), ("plain", "Liso com relevo", "Plain, carved"), ("lotto", "Turco de arabescos", "Turkish arabesques"), ("turkmen", "Turcomano", "Turkmen")), length("fringe", "Franja", "Fringe", 0.06, 0, 0.12, step=0.01), *THREE("carpet_wine", "carpet_cream", "carpet_navy", "weave != 4")],
    [box("rw", "pile", "d", [0, 0, 0], ["ground", "ground", "ground", "ground", "second", "ground", "ground"], ALL, pick="weave", round=0.004),
     box("max(fringe, 0.005) + 0.006", 0.0022, 0.0055, [f"{sx} * (rw / 2 + fringe / 2 - 0.003)", 0.0006, "-d / 2 + 0.012 + (d - 0.024) * floor(i / 2) / max(nf - 1, 1)"], "second", NEAR, count="fringe > 0.005 ? 2 * nf : 0", turn=[0, f"14 * rand(i) - 7", 0], hide="bottom left right"), box("max(fringe, 0.005)", 0.002, "d - 0.02", [f"{sg} * (rw / 2 + fringe / 2)", 0.0006, 0], "second", FROM_MID, count="fringe > 0.005 ? 2 : 0", hide="bottom"),
     # a border, a field, a medallion in its middle and a quarter of it in each corner
     on("weave == 0", [patch("rw - 0.05", "d - 0.05", 0, 0, 0.8, "third", round=0.0015), patch("rw - 2 * bd", "d - 2 * bd", 0, 0, 1.6, "second", round=0.0015), patch("rw - 2 * bd - 0.03", "d - 2 * bd - 0.03", 0, 0, 2.4, "ground", round=0.0015),
                        knot(DIAMOND("(bd * 0.3)", "(bd * 0.3)"), 1.6, ["second", "ground"], ("i < 2 * bx ? -rw / 2 + bd / 2 + 0.0125 + (rw - bd - 0.025) * floor(i / 2) / (bx - 1) : (i % 2 == 0 ? -1 : 1) * (rw / 2 - bd / 2 - 0.0125)", "i < 2 * bx ? (i % 2 == 0 ? -1 : 1) * (d / 2 - bd / 2 - 0.0125) : -d / 2 + bd / 2 + 0.0125 + (d - bd - 0.025) * (floor((i - 2 * bx) / 2) + 1) / (bz + 1)"), MID, count="2 * bx + 2 * bz", pick="floor(i / 2)"),
                        [knot(DIAMOND(f"(mw * {k})", f"(mh * {k})"), 3.2 + 0.8 * j, m) for j, (k, m) in enumerate(((1, "third"), (0.86, "second"), (0.72, "ground"), (0.4, "second"), (0.24, "third")))],
                        [knot(DIAMOND(f"(mh * {k})", f"(mh * {k})"), 3.2 + 0.8 * j, m, (f"{sg} * (mw + (rw / 2 - bd - mw) * 0.42)", 0), MID, count=2) for j, (k, m) in enumerate(((0.2, "second"), (0.12, "third")))], knot(DIAMOND("(mh * 0.07)", "(mh * 0.07)"), 3.2, "second", (f"{sx} * mw * 0.72", f"{sz} * mh * 0.74"), MID, count=4),
                        knot([[0, 0], ["sx_ * mw * 0.62", 0], [0, "sz_ * mh * 0.62"]], 3.2, "third", ("-sx_ * (rw / 2 - bd - 0.022)", "sz_ * (d / 2 - bd - 0.022)"), let=dict(sx_=sg, sz_=sg), count=2), knot([[0, 0], [0, "-sz_ * mh * 0.62"], ["sx_ * mw * 0.62", 0]], 3.2, "third", ("-sx_ * (rw / 2 - bd - 0.022)", "-sz_ * (d / 2 - bd - 0.022)"), let=dict(sx_=sg, sz_=sg), count=2)]),
     # diamonds in rows between two bands
     on("weave == 1", [patch("bd * 0.5", "d - 0.004", f"{sg} * (rw / 2 - bd * 0.6)", 0, 0.8, "third", count=2, round=0.0015), patch("0.03", "d - 0.004", f"{sg} * (rw / 2 - bd * 1.05)", 0, 0.8, "second", count=2, round=0.0015), knot(DIAMOND("(fw / gx * 0.49)", "(fd / gz * 0.49)"), 0.8, ["second", "third"], ("cx_", "cz_"), let=CELLS, count="gx * gz", pick="(i % gx + floor(i / gx)) % 2"), knot(DIAMOND("(fw / gx * 0.33)", "(fd / gz * 0.33)"), 1.6, "ground", ("cx_", "cz_"), MID, let=CELLS, count="gx * gz"), knot(DIAMOND("(fw / gx * 0.17)", "(fd / gz * 0.17)"), 2.4, ["third", "second"], ("cx_", "cz_"), MID, let=CELLS, count="gx * gz", pick="(i % gx + floor(i / gx)) % 2")]),
     on("weave == 2", [patch("rw / nl * (0.3 + 0.5 * rand(i * 3 + 1))", "d - 0.004", "-rw / 2 + rw / nl * (i + 0.5)", 0, 0.8, ["second", "third", "second"], count="nl", pick="floor(rand(i * 3 + 2) * 2.99)", round=0.0015), patch(0.012, "d - 0.004", "-rw / 2 + rw / nl * (i + 1)", 0, 0.8, "second", MID, count="nl - 1")]),
     # what a painter would leave on it
     on("weave == 3", [knot([["-s_", 0], ["s_", 0, 0, "s_"]], 0.8, "second", ("-rw * 0.2", "d / 2 - 0.02"), let=dict(s_="min(rw * 0.28, d * 0.85)")), knot([["-s_", 0, 0, "s_"], ["s_", 0, 0, "s_"]], 1.6, "third", ("-rw * 0.2 + s_ * 0.9", "d / 2 - 0.02 - s_ * 2.0"), let=dict(s_="min(rw * 0.13, d * 0.21)")), knot([["-rw * 0.2", "-d * 0.12", 0, "-min(d * 0.1, rw * 0.12)"], ["rw * 0.24", "-d * 0.2", "0.03"], ["rw * 0.24", "-d * 0.02", 0, "min(d * 0.1, rw * 0.12)"], ["-rw * 0.2", "d * 0.04"]], 0.8, "third", ("rw * 0.24", "d * 0.12")),
                        knot([[0, "-s_"], [0, "s_", 0, "s_"]], 0.8, "second", ("rw / 2 - 0.02", "-d * 0.18"), let=dict(s_="min(d * 0.26, rw * 0.2)")), patch("rw * 0.3", 0.02, "rw * 0.02", "-d * 0.36 + 0.05 * i", 2.4, "second", MID, count=3)]),
     # old carpets, as they were photographed
     carpet(5, "lotto", True), carpet(6, "turkmen", False),
     on("weave == 4", [patch("rw / nl - 0.012", "d - 0.006", "-rw / 2 + rw / nl * (i + 0.5)", 0, 3, "ground", count="nl", round=0.003)])],
    dict(rw="w - 2 * fringe", bd="clamp(min(rw, d) * 0.12, 0.06, 0.26)", fw="rw - 2.3 * bd", fd="d - 0.03", mw="(rw - 2 * bd) * 0.34", mh="(d - 2 * bd) * 0.42", bx="max(2, round((rw - bd) / (bd * 0.95)))", bz="max(1, round((d - bd) / (bd * 0.95)) - 1)", gx="clamp(round(fw / 0.36), 1, 11)", gz="clamp(round(fd / 0.36), 1, 8)", nl="clamp(round(rw / 0.13), 3, 40)", nf="clamp(round(d / 0.018), 10, 130)"),
    over=0.012, anchors=[anchor("stand", "stand", [0, "pile", 0], 0)], facts=[fact("area", "Área", "Area", "rw * d", "m2")])

PETAL = lambda long, lift, m, lv=ALL: prism(f"0.003 + {lift} * {PAGE}", [["re * 0.1", 0, 0, f"{long} * 0.2"], [f"re * 0.1 + {long}", 0, 0, f"{long} * 0.2"]], [0, f"pile - 0.003 + (0.003 + {lift} * {PAGE}) / 2", 0], m, lv, count="petals", turn=[-90, "i * 360 / petals", 0])
BRAID, COIL = ["ground", "ground", "second", "ground", "third"], dict(r1="bw_ * (i + 1) + 0.03")
rug_round = recipe("rug_round", "Round rug", M + "round rugs of 1.00 to 2.50 m, sisal or jute in a braid of 4 to 6 cm sewn in a spiral, wool with a pile of 10 to 25 mm, fringe of 4 to 8 cm all round", ["w", "pile + 0.005", "w"],
    [W(1.8, 0.5, 4, "Diâmetro", "Diameter", "r"), PILE, choice("weave", "Tipo", "Kind", "braid", ("braid", "Trança em voltas", "Coiled braid"), ("mandala", "Flor em relevo", "Carved flower"), ("sun", "Meia-lua", "Half moon")), length("fringe", "Franja", "Fringe", 0.05, 0, 0.12, step=0.01, when="weave != 0"), *THREE("carpet_sand", "carpet_terracotta", "carpet_navy")],
    [lathe([["r1", "pile * 0.2"], ["r1 - bw_ * 0.28", "pile + 0.003"], ["r1 - bw_ * 0.72", "pile + 0.003"], ["r1 - bw_", "pile * 0.2"]], [0, 0, 0], BRAID, NEAR, let=COIL, count="weave == 0 ? turns : 0", pick="i % 5"), lathe([["r1", "pile * 0.2"], ["r1 - bw_ / 2", "pile + 0.003"], ["r1 - bw_", "pile * 0.2"]], [0, 0, 0], BRAID, [1, 1], let=COIL, count="weave == 0 ? turns : 0", pick="i % 5"),
     lathe([["r1 - bg", "pile"], ["r1", "pile"], ["r1", 0]][::-1], [0, 0, 0], ["second", "ground", "third", "ground"], FAR, let=dict(bg="(re - 0.03) / 4", r1="bg * (i + 1) + 0.03"), count="weave == 0 ? 4 : 0", pick="i"), cyl(0.031, "pile + 0.001", [0, 0, 0], "third", ALL, when="weave == 0"),
     on("weave != 0", [cyl("re", "pile", [0, 0, 0], "ground", ALL, round=0.005), box(0.006, 0.0022, "max(fringe, 0.005) + 0.008", ["(re + fringe / 2 - 0.004) * sin(a_)", 0.0006, "(re + fringe / 2 - 0.004) * cos(a_)"], "second", NEAR, let=dict(a_="i * 360 / nf + 4 * rand(i)"), count="fringe > 0.005 ? nf : 0", turn=[0, "a_", 0], hide="bottom front back"), cyl("re + fringe * 0.9", 0.002, [0, 0.0006, 0], "second", FROM_MID, when="fringe > 0.005")]),
     on("weave == 1", [cyl("re - 0.04", 0.004, [0, "pile - 0.003", 0], "second", ALL), cyl("re - 0.07", 0.0052, [0, "pile - 0.003", 0], "ground", ALL), PETAL("re * 0.68", 3, "third"), PETAL("re * 0.46", 4, "second", MID), knot([["-re * 0.075", 0, 0, "re * 0.075"], ["re * 0.075", 0, 0, "re * 0.075"]], 2.4, "second", ("re * 0.76 * sin((i + 0.5) * 360 / petals)", "re * 0.76 * cos((i + 0.5) * 360 / petals)"), MID, count="petals"), cyl("re * 0.2", 0.0085, [0, "pile - 0.003", 0], "third", MID, round=0.001), cyl("re * 0.13", 0.0095, [0, "pile - 0.003", 0], "ground", MID, round=0.001)]),
     on("weave == 2", [knot([["-re + 0.03", 0, 0, "re - 0.03"], ["re - 0.03", 0]], 0.8, "second"), [knot([[f"-re * {k}", 0], [f"re * {k}", 0, 0, f"re * {k}"]], 1.6 + 0.8 * j, m) for j, (k, m) in enumerate(((0.7, "third"), (0.5, "second"), (0.3, "ground")))], patch("re * 0.02 + 0.006", "re * 0.2", "re * 0.62 * sin(a_)", "re * 0.62 * cos(a_)", 1.6, "ground", MID, let=dict(a_="-72 + 24 * i"), count=7, turn=[0, "a_", 0])])],
    dict(re="w / 2 - (weave == 0 ? 0 : fringe)", turns="clamp(round((re - 0.03) / 0.062), 3, 28)", bw_="(re - 0.03) / turns", nf="clamp(round(re * 6.28 / 0.028), 24, 260)", petals="2 * round(clamp(re * 7, 4, 8))"),
    over=0.012, anchors=[anchor("stand", "stand", [0, "pile", 0], 0)], facts=[fact("area", "Área", "Area", "3.1416 * re * re", "m2")])

HELLO = [upright([[f"tl_ * {x + a:.4f}", f"tl_ * {b - 0.5:.4f}"] for a, b in q], 0.004, [0, "h - 0.0025", 0], "ink", ALL, when="kind == 0") for x, c in zip((-2.26, -1.2, -0.28, 0.6), "HELL") for q in outlines(S[c][1], 0.1, whole_(c))]
OVAL = lambda a, b: [[f"-tl_ * {a}", f"-tl_ * {b - a:.3f}", 0, f"tl_ * {a}"], [f"tl_ * {a}", f"-tl_ * {b - a:.3f}"], [f"tl_ * {a}", f"tl_ * {b - a:.3f}", 0, f"tl_ * {a}"], [f"-tl_ * {a}", f"tl_ * {b - a:.3f}"]]
HELLO.append(prism(0.004, OVAL(0.47, 0.6), ["tl_ * 1.85", "h - 0.0005", 0], "ink", ALL, holes=[OVAL(0.27, 0.4)], turn=[-90, 0, 0], when="kind == 0"))
doormat = recipe("doormat", "Doormat", M + "doormats of 40 x 60, 50 x 80 and 60 x 90 cm, coconut fibre of 15 to 20 mm on rubber, openwork rubber of 10 to 16 mm", ["w", "h", "d"],
    [W(0.7, 0.4, 1.6), D(0.45, 0.3, 1), H(0.017, 0.01, 0.03, "Espessura", "Thickness"), choice("kind", "Tipo", "Kind", "word", ("word", "Coco com palavra", "Coir with a word"), ("chevron", "Coco em zigue-zague", "Zigzag coir"), ("strips", "Escovas em trilhos", "Brushes in rails"), ("holes", "Borracha vazada", "Open rubber")), stuff("mat_", "Fibra", "Fibre", "coir", "carpet", "kind != 3"), stuff("ink", "Cor do desenho", "Pattern colour", "carpet_graphite", "carpet", "kind < 3")],
    [on("kind < 2", [box("w", 0.004, "d", [0, 0, 0], "rubber", ALL, round=0.001), box("w - 0.012", "h - 0.004", "d - 0.012", [0, 0.0035, 0], "mat_", ALL, round=0.003, hide="bottom")]),
     # a word in thick letters, and a line round it
     on("kind == 0", [box("i < 2 ? w - 0.07 : 0.01", 0.003, "i < 2 ? 0.01 : d - 0.09", ["i < 2 ? 0 : (i == 2 ? -1 : 1) * (w / 2 - 0.04)", "h - 0.0015", "i < 2 ? (i == 0 ? -1 : 1) * (d / 2 - 0.04) : 0"], "ink", MID, count=4, hide="bottom")]),
     HELLO,
     on("kind == 1", [upright([["xs", "-zz"], ["xs + zp / 2", "-zz - zh"], ["xs + zp", "-zz"], ["xs + zp", "-zz + zt_"], ["xs + zp / 2", "-zz - zh + zt_"], ["xs", "-zz + zt_"]], 0.0035, [0, "h - 0.0022", 0], "ink", MID, let=dict(zp="(w - 0.05) / za", zh="zp * 0.42", zt_="(d - 0.06) / zr * 0.36", xs="-w / 2 + 0.025 + zp * (i % za)", zz="-d / 2 + 0.03 + zt_ + (d - 0.06 - zt_ - zh) * floor(i / za) / (zr - 1)"), count="za * zr"), box("w - 0.05", 0.0035, "(d - 0.06) / zr * 0.4", [0, "h - 0.004", "-d / 2 + 0.03 + (d - 0.06) * (i + 0.5) / zr"], "ink", FAR, count="zr", hide="bottom left right front back")]),
     on("kind == 2", [box("w - 0.012", "h - 0.0065", "d / nb * 0.6", [0, 0.004, "-d / 2 + d / nb * (i + 0.5)"], ["mat_", "ink"], ALL, count="nb", pick="i % 4 == 2 ? 1 : 0", round=0.002, hide="bottom left right"), box("w - 0.004", "h", 0.005, [0, 0, "-d / 2 + 0.0025 + (d - 0.005) * i / nb"], "alu_natural", ALL, count="nb + 1", round=0.001, hide="bottom", grain="x"), box("w - 0.006", 0.004, "d - 0.006", [0, 0.0005, 0], "rubber", MID), box(0.005, "h", "d", [f"{sg} * (w / 2 - 0.0025)", 0, 0], "alu_natural", MID, count=2, round=0.001, hide="bottom", grain="z")]),
     on("kind == 3", [box("w", "h", 0.02, [0, 0, f"{sg} * (d / 2 - 0.01)"], "rubber", ALL, count=2, round=0.003, hide="bottom"), box(0.02, "h", "d - 0.04", [f"{sg} * (w / 2 - 0.01)", 0, 0], "rubber", ALL, count=2, round=0.003, hide="bottom front back"), prism("h - 0.002", [["-xr / 2", "-zr_ / 2"], ["xr / 2", "-zr_ / 2"], ["xr / 2", "zr_ / 2"], ["-xr / 2", "zr_ / 2"]], ["-w / 2 + 0.02 + xr * (i % nx + 0.5)", "h / 2 - 0.0005", "-d / 2 + 0.02 + zr_ * (floor(i / nx) + 0.5)"], "rubber", NEAR, holes=[[["-ho", 0, 0, "ho"], ["ho", 0, 0, "ho"]]], count="nx * nz", turn=[-90, 0, 0], let=dict(ho="min(xr, zr_) * 0.36")), box("w - 0.04", "h * 0.8", "d - 0.04", [0, 0, 0], "rubber", FROM_MID, hide="bottom left right front back")])],
    dict(tl_="min((w - 0.15) / 4.75, (d - 0.13) / 1.3)", za="clamp(round(w / 0.1), 4, 14)", zr="clamp(round(d / 0.085), 3, 10)", nb="max(6, round(d / 0.032))", hole="max(0.062, sqrt(w * d / 220))", nx="max(4, round((w - 0.04) / hole))", nz="max(3, round((d - 0.04) / hole))", xr="(w - 0.04) / nx", zr_="(d - 0.04) / nz"),
    over=0.006, anchors=[anchor("stand", "stand", [0, "h", 0], 180)])

# ------------------------------------------------------------------ clock
TICK = lambda long, wide, m, when, every=1, lv=MID: box(wide, long, 0.0016, [f"tr_ * sin(a_)", f"w / 2 + tr_ * cos(a_) - ({long}) / 2", "zd + 0.0012"], m, lv, let=dict(a_=f"{6 * every} * i", tr_=f"rd * 0.93 - ({long}) / 2"), count=60 // every, turn=[0, 0, "-a_"], when=when, hide="back")
STROKES = [(12, (("X", -0.055), ("I", 0.03), ("I", 0.07))), (3, (("I", -0.04), ("I", 0), ("I", 0.04))), (6, (("V", -0.03), ("I", 0.05))), (9, (("I", -0.055), ("X", 0.02)))]


def numerals():
    """XII, III, VI and IX, stroke by stroke."""
    out = []
    for hour, signs in STROKES:
        x0, y0 = 0.7 * math.sin(math.radians(hour * 30)), 0.7 * math.cos(math.radians(hour * 30))
        for sign, dx in signs:
            for lean, off, wide in {"I": ((0, 0, 0.022),), "X": ((26, 0, 0.024), (-26, 0, 0.012)), "V": ((13, -0.021, 0.024), (-13, 0.021, 0.012))}[sign]:
                out.append((x0 + dx + off, y0, wide, lean))
    return [box(f"rd * {wide}", "rd * 0.19", 0.0016, [f"rd * {x:.4f}", f"w / 2 + rd * {y - 0.095:.4f}", f"zd + 0.0012 + {k % 2} * 0.0004"], "marks", MID, turn=[0, 0, lean], hide="back", when="style == 1 || style == 2") for k, (x, y, wide, lean) in enumerate(out)]


HAND = lambda long, wide, z, m, turned, id_, **k: prism(0.0016, [[f"-({wide})", f"-({long}) * 0.18"], [wide, f"-({long}) * 0.18"], [f"({wide}) * 0.7", f"({long}) * 0.97"], [0, long], [f"-({wide}) * 0.7", f"({long}) * 0.97"]], [0, "w / 2", z], m, count=3, when=f"i == {id_}" + (f" && {k['when']}" if "when" in k else ""), levels=k.get("lv", ALL), turn=[0, 0, turned], moves="hands")
clock = recipe("wall_clock", "Wall clock", M + "wall clock 25 to 60 cm in diameter and 3 to 5 cm deep, hands at 65 and 90 per cent of the radius, centre at 1.80-2.10 m above the floor", ["w", "w", 0.046],
    [length("w", "Diâmetro", "Diameter", 0.36, 0.18, 1.2, "x"), choice("style", "Modelo", "Style", "roman", ("station", "Estação", "Station"), ("roman", "Romano, com moldura", "Roman, framed"), ("open_", "Vazado em ferro", "Open iron"), ("disc", "Disco liso", "Plain disc")), count("hour", "Hora", "Hour", 10, 1, 12), count("minute", "Minuto", "Minute", 9, 0, 59), switch("second", "Ponteiro de segundos", "Second hand", True), FRAME("walnut_warm", pt="Aro", en="Rim"), stuff("dial", "Mostrador", "Dial", "lacquer_white", "paint wood stone", "style != 2"), stuff("marks", "Marcas", "Marks", "lacquer_black", "paint metal"), METAL("lacquer_black", "Ponteiros", "Hands", "hand")],
    [cyl("w / 2 - 0.006", 0.018, [0, "w / 2 - 0.009", -0.0135], "plastic_black", MID, turn=[90, 0, 0], when="style < 2"), cyl("rd + 0.002", 0.008, [0, "w / 2 - 0.004", "zd - 0.0045"], "dial", ALL, turn=[90, 0, 0], when="style < 2"), cyl("w / 2", 0.02, [0, "w / 2 - 0.01", "zd - 0.0095"], "dial", ALL, turn=[90, 0, 0], round=0.004, when="style == 3"), cyl("w * 0.3", 0.02, [0, "w / 2 - 0.01", -0.0125], "frame", MID, turn=[90, 0, 0], when="style == 3"),
     lathe([["w / 2 - rm", -0.02], ["w / 2", -0.02], ["w / 2", 0.004, 0.012], ["w / 2 - rm * 0.4", 0.021, 0.01], ["w / 2 - rm", 0.012, 0.003], ["w / 2 - rm", -0.02]], [0, "w / 2", 0], "frame", ALL, turn=[90, 0, 0], when="style < 2"), cyl("rd - 0.001", 0.0015, [0, "w / 2 - 0.00075", 0.0125], "glass", NEAR, turn=[90, 0, 0], when="style < 2"),
     on("style == 2", [lathe([["r0 - 0.006", -0.006], ["r0 + 0.006", -0.006], ["r0 + 0.006", 0.004, 0.002], ["r0 - 0.006", 0.004, 0.002], ["r0 - 0.006", -0.006]], [0, "w / 2", 0], "frame", ALL, let=dict(r0="i == 0 ? w / 2 - 0.0065 : w * 0.27"), count=2, turn=[90, 0, 0]), box(0.008, "w * 0.23 - 0.014", 0.008, ["(w * 0.385 - 0.0035) * sin(30 * i)", "w / 2 + (w * 0.385 - 0.0035) * cos(30 * i) - (w * 0.23 - 0.014) / 2", -0.002], "frame", MID, count=12, when="i % 3 != 0", turn=[0, 0, "-30 * i"], round=0.0015), box("w * 0.54", 0.01, 0.005, [0, "w / 2 - 0.005", -0.003], "frame", ALL, turn=[0, 0, "90 * i"], count=2), cyl("w * 0.035 + 0.006", 0.026, [0, "w / 2 - 0.013", -0.01], "frame", MID, turn=[90, 0, 0], round=0.003), box(0.012, 0.012, 0.02, ["(w / 2 - 0.0065) * (i - 1)", "i == 1 ? w - 0.0125 : w / 2 - 0.006", -0.014], "frame", NEAR, count=3)]),
     TICK("rd * 0.17", "rd * 0.045", "marks", "style == 0", 5), TICK("rd * 0.06", "rd * 0.014", "marks", "style == 0 && i % 5 != 0", 1, NEAR), TICK("rd * 0.055", "rd * 0.012", "marks", "style == 1", 5, NEAR), cyl("rd * 0.024 * (i % 3 == 0 ? 1.7 : 1)", 0.002, ["rd * 0.86 * sin(30 * i)", "w / 2 + rd * 0.86 * cos(30 * i) - 0.001", "zd + 0.001"], "marks", MID, count=12, turn=[90, 0, 0], when="style == 3"), numerals(),
     HAND("rd * 0.56", "rd * 0.026", "zd + 0.0045", "hand", "-(hour * 30 + minute / 2)", 0), HAND("rd * 0.84", "rd * 0.018", "zd + 0.0068", "hand", "-minute * 6", 1), HAND("rd * 0.86", "rd * 0.007", "zd + 0.0089", "safety_red", "-150", 2, when="second", lv=NEAR), cyl("rd * 0.045", 0.0076, [0, "w / 2 - 0.0038", "zd + 0.0066"], "hand", MID, turn=[90, 0, 0], round=0.001)],
    dict(rm="clamp(w * 0.06, 0.012, 0.035)", rd="style == 3 ? w / 2 - 0.006 : style == 2 ? w * 0.5 - 0.012 : w / 2 - rm", zd="style == 3 ? 0.006 : 0"), fixed="yz", against="inside", mount="max(0.3, 1.95 - w / 2)",
    moving=[dict(id="hands", name=two("Ponteiros", "Hands"), kind="hinge", axis=[0, 0, 1], at=[0, "w / 2", 0], each=3, open="i == 0 ? -360 : i == 1 ? -4320 : -259200", seconds=43200, loop=True)])

# ------------------------------------------------------------------ a panel in relief
FINS = [0, 0.125, 0.25, 0.375, 0.5, 0.625, 0.75, 0.875, 1]
wave_z = lambda q: f"0.012 + (d - 0.014) * (0.5 + 0.26 * sin(x_ * 210 + {q} * h * 190) + 0.22 * sin(x_ * 95 - {q} * h * 260 + 80))"
PLACE = dict(c_="i % nx", r_="floor(i / nx)", bw_="w / nx", bh_="h / ny", x_="-w / 2 + bw_ * (c_ + 0.5)", y_="bh_ * r_")
panel = recipe("wall_art_panel", "Decorative wall panel", M + "decorative panel of 1.00 to 3.00 m by 60 cm to 2.40 m, modules of 12 to 20 cm with a relief of 2 to 6 cm, slats of 15 to 20 mm, moss picture 4 to 8 cm deep, LED strip of 3000 K behind", ["w", "h", "thick_"],
    [W(1.8, 0.6, 4), H(1.2, 0.4, 2.6), D(0.09, 0.04, 0.16, "Relevo", "Relief", when="kind != 2"), choice("kind", "Desenho", "Design", "waves", ("waves", "Ondas em ripas", "Waves in slats"), ("blocks", "Mosaico de tacos", "Block mosaic"), ("scales", "Escamas", "Scales"), ("moss", "Jardim de musgo", "Moss garden")), switch("halo", "Luz por trás", "Light behind", True), FRAME("oak_natural", pt="Madeira ou metal", en="Wood or metal"), stuff("tint", "Segunda cor", "Second colour", "walnut_warm", "wood paint metal", "kind == 1 || kind == 2"), stuff("leaf", "Cor do musgo", "Moss colour", "leaf_fresh", "leaf", "kind == 3")],
    [box("w - 0.1", "h - 0.1", 0.014, [0, 0.05, "zb - 0.0065"], "lacquer_graphite", ALL), box("i < 2 ? w - 0.084 : 0.008", "i < 2 ? 0.008 : h - 0.1", 0.006, ["i < 2 ? 0 : (i == 2 ? -1 : 1) * (w / 2 - 0.0455)", "i == 0 ? 0.0415 : i == 1 ? h - 0.0495 : 0.05", "zb - 0.0065"], "bulb_warm", MID, count=4, when="halo"),
     prism("fw_", [[wave_z(q), f"h * {q}"] for q in FINS] + [[0, "h"], [0, 0]], ["x_", 0, "zb"], "frame", NEAR, count="kind == 0 ? nf : 0", let=dict(x_="-w / 2 + fw_ / 2 + (w - fw_) * i / (nf - 1)"), turn=[0, -90, 0], grain="y"), box("fw_", "h", "d * 0.55", ["-w / 2 + fw_ / 2 + (w - fw_) * i / (nf - 1)", 0, "zb + d * 0.275"], "frame", FROM_MID, count="kind == 0 ? nf : 0", hide="top bottom back", grain="y"),
     box("bw_ - 0.002", "bh_ - 0.002", "dq", ["x_", "y_ + 0.001", "zb + dq / 2"], ["frame", "tint", "frame", "oak_smoked"], MID, let=dict(PLACE, dq="d * (0.35 + 0.63 * rand(i * 7 + 1))"), count="kind == 1 ? nx * ny : 0", pick="floor(rand(i * 7 + 2) * 3.99)", round="nx * ny > 70 ? 0 : 0.0025", hide="back"), box("bw_", "bh_", "d * 0.65", ["x_", "y_", "zb + d * 0.325"], ["frame", "tint", "frame", "oak_smoked"], FAR, let=PLACE, count="kind == 1 ? nx * ny : 0", pick="floor(rand(i * 7 + 2) * 3.99)", hide="back left right top bottom"),
     on("kind == 2", [box("w", "h", 0.008, [0, 0, "zb + 0.0045"], "tint", ALL, round=0.001), prism(0.006, [["-sr", 0], ["-sr", "-sr * 0.001"], ["sr", "-sr * 0.001"], ["sr", 0, 0, "sr"]], ["sx_0", "sy_0", "zb + 0.012 + 0.0011 * (ny_ - r_)"], ["frame", "tint"], MID, let=dict(r_="floor(i / nx_)", c_="i % nx_", odd="r_ % 2", sx_0="-w / 2 + sr * (1 + 2 * c_ + odd)", sy_0="sr * 0.98 * r_"), count="nx_ * ny_", when="c_ < nx_ - odd", pick="(floor(i / nx_) + i % nx_) % 3 == 1 ? 1 : 0"), box("w", "h - 0.001", 0.02, [0, 0, "zb + 0.0125"], "frame", FAR), prism(0.0012, [["-sr * 0.62", 0], ["sr * 0.62", 0, 0, "sr * 0.62"]], ["sx_0", "sy_0 + 0.001", "zb + 0.0152 + 0.0011 * (ny_ - r_)"], ["tint", "frame"], NEAR, let=dict(r_="floor(i / nx_)", c_="i % nx_", odd="r_ % 2", sx_0="-w / 2 + sr * (1 + 2 * c_ + odd)", sy_0="sr * 0.98 * r_"), count="nx_ * ny_", when="c_ < nx_ - odd", pick="(floor(i / nx_) + i % nx_) % 3 == 1 ? 1 : 0")]),
     on("kind == 3", [mitred("w", "h", "0.024", "d", [0, "h / 2", "zb + d / 2"], "frame"), box("w - 0.044", "h - 0.044", 0.012, [0, 0.022, "zb + 0.0065"], "moss", ALL, hide="back"),
                      lathe([["lr", 0], ["lr * 0.86", "d * 0.36", 0.02], ["lr * 0.45", "d * 0.66", 0.02], [0, "d * 0.72"]], ["(w - 0.07 - 2 * lr) * (rand(i * 7 + 1) - 0.5)", "0.035 + lr + (h - 0.07 - 2 * lr) * rand(i * 7 + 2)", "zb + 0.008"], ["moss", "leaf"], MID, let=dict(lr="min(min(w, h) * 0.2, 0.05 + 0.09 * rand(i * 7 + 3))"), count="lumps", turn=[90, 0, 0], pick="i % 2"),
                      lying("clump", ["leaf", "leaf_hedge", "leaf_lime"], "tufts", dict(cs_="min(0.24, min(w, h) * 0.4) * (0.7 + 0.4 * rand(i * 11 + 3))", px="(w - 0.05 - cs_) * ((i * 0.7548776662 + rand(91)) % 1 - 0.5)", py="0.025 + cs_ / 2 + (h - 0.05 - cs_) * ((i * 0.5698402910 + rand(92)) % 1)"), ["px", "py", "zb + d * 0.45 + d * 0.4 * rand(i * 11 + 4)"], "14 + 16 * rand(i * 11 + 5)", "40 * (rand(i * 11 + 6) - 0.5)", "cs_", ALL, pick="floor(rand(i * 11 + 7) * 2.99)", as_="thin_pad")])],
    dict(thick_="kind == 2 ? 0.05 : d + 0.014", zb="-thick_ / 2 + 0.014", nf="clamp(round(w / 0.042), 6, 80)", fw_="0.018", nx="clamp(round(w / 0.15), 3, 20)", ny="clamp(round(h / 0.15), 2, 14)", nx_="max(2, round(w / max(0.23, 2 * sqrt(w * h / 250))))", sr="w / nx_ / 2", ny_="max(1, floor((h - sr) / (sr * 0.98)) + 1)", lumps="clamp(round(w * h * 11), 4, 26)", tufts="clamp(round(w * h * 52), 10, 160)"),
    against="inside", over=0.14, mount="max(0.1, 1.5 - h / 2)", lights=[dict(at=[0, "i == 0 ? 0.02 : h - 0.02", "zb"], lumens="250 * w", kelvin=3000, count=2, when="halo")], anchors=[anchor("plug", "power", [0, "h / 2", "-thick_ / 2"], 0, when="halo")], facts=[fact("area", "Área", "Area", "w * h", "m2")])

# ------------------------------------------------------------------ cushion
# the cushion is made lying back by `lean`; a point u across, r up from its middle, q out of its face stands at:
at_ = lambda u, r, q: [u, v("mid", f"({r}) * cos(lean)", f"({q}) * sin(lean)"), v("zm", f"-({r}) * sin(lean)", f"({q}) * cos(lean)")]
centred = lambda p, tall: [p[0], v(p[1], f"-({tall}) / 2"), p[2]]
laid = dict(turn=["-lean", 0, 0])
BANDS = [[(0, 0.55)], [(0, 0.13), (0.2, 0.33), (0.4, 0.53)]]  # a sash, or three stripes, between two lines of the pillow's own mesh
SWELL = 2.6 - 0.44 / 0.46


def skin_(across, step_, face):
    """A point of the plump face of the pillow, `across` from its middle, at one of the five heights where its mesh bends."""
    up = (-1, -0.55, 0, 0.55, 1)[step_]
    fa, fb = [f"(1 - pow({abs(q)} * ({s} - 2 * rn) / {s}, {SWELL:.4f}))" for q, s in ((across, "ww"), (up, "hh"))]
    if across not in (0, 0.55):  # flat between the two lines
        fa = f"(1 - {across / 0.55:.4f} * pow(0.55 * (ww - 2 * rn) / ww, {SWELL:.4f}))"
    return f"{across} * (ww / 2 - rn) * (1 - 0.067 * (1 - {up * up}))", f"{up} * (hh / 2 - rn) * (1 - 0.067 * (1 - {across * across}))", f"{face} * (d / 2 - d * 0.44 * (1 - {fa} * {fb}) + 0.003)"


cushion_ = recipe("cushion", "Cushion", M + "cushion of 45 x 45, 50 x 50 and 30 x 50 cm with 12 to 18 cm in the middle, round one of 40 cm, bolster of 15 to 20 cm by 45 to 60 cm, fringe or tassels of 5 to 8 cm", ["w", "bh_", "bd_"],
    [W(0.48, 0.25, 0.9), H(0.48, 0.2, 0.8, "Altura ou diâmetro", "Height or diameter", when="form != 1"), D(0.15, 0.08, 0.24, "Espessura", "Thickness", when="form < 2"), choice("form", "Formato", "Shape", "square", ("square", "Quadrada ou retangular", "Square or oblong"), ("round_", "Redonda, com botão", "Round, buttoned"), ("roll", "Rolo", "Bolster")), angle("lean", "Encostada", "Leaning back", 22, 0, 90, "form < 2"), choice("trim", "Acabamento", "Trim", "fringe", ("cord", "Vivo", "Piping"), ("fringe", "Franja", "Fringe"), ("tassels", "Borlas", "Tassels"), when="form == 0"), choice("print", "Estampa", "Pattern", "plain", ("plain", "Lisa", "Plain"), ("sash", "Faixa", "Sash"), ("stripes", "Listras", "Stripes"), when="form != 1"), CLOTH("cloth_terracotta"), CLOTH("cloth_cream", "Segunda cor", "Second fabric", "trim_", "form != 0 || trim > 0 || print > 0")],
    [on("form == 0", [puff("ww", "hh", "d", centred(at_(0, 0, 0), "hh"), "cloth", NEAR, round="rn", crown="d * 0.44", seam="trim == 0 ? 0.0036 : 0", **laid), puff("ww * 0.97", "hh * 0.97", "d * 0.56", centred(at_(0, 0, 0), "hh * 0.97"), "cloth", FROM_MID, round="d * 0.2", crown="d * 0.1", **laid), box("ww + out", "hh + out * 0.5", 0.002, centred(at_(0, "out * 0.25", 0), "hh + out * 0.5"), "trim_", FROM_MID, when="trim == 1", **laid),
                      [sheet(0.0016, [at_(*skin_(a_, b_, face)) for a_, b_ in ((lo, up), (hi, up), (hi, up + 1), (lo, up + 1))], [0, 0, 0], "trim_", NEAR, sag=0, when=f"print == {1 if len(BANDS[k]) == 1 else 2}") for k in (0, 1) for lo, hi in BANDS[k] for up in range(4) for face in (1, -1)],
                      box("ww * (print == 1 ? 0.27 : 0.07)", "hh * 0.97", "d * 0.56 + 0.004", centred(at_("ww * (print == 1 ? 0.137 : 0.035 + 0.1 * i)", 0, 0), "hh * 0.97"), "trim_", FROM_MID, count="print == 1 ? 1 : print == 2 ? 3 : 0", **laid),
                      *[tube(0.0024, [at_(*((f"{a_} * ww / 2", f"{s_} * (hh / 2 * {1 - 0.067 * (1 - a_ * a_):.5f} - 0.0005)") if across else (f"{s_} * (ww / 2 * {1 - 0.067 * (1 - a_ * a_):.5f} - 0.0005)", f"{a_} * hh / 2")), 0) for a_ in (-0.985, -0.75, -0.5, -0.25, 0, 0.25, 0.5, 0.75, 0.985)], [0, 0, 0], "trim_", NEAR, when="trim == 1", section="square") for across in (True, False) for s_ in (-1, 1)],
                      # the fringe: two rows of yarns that hang a little; below the cushion they lie on the floor
                      card_("fringe", "trim_", "wide_ / nt * 1.04", "out * 1.08", "trim == 1 ? 8 * nt : 0", dict(q_="floor(i / (2 * nt))", back_="i % (2 * nt) >= nt", k_="i % nt", wide_="q_ < 2 ? ww : hh", al="2 * ((k_ + 0.5) / nt - 0.5)", roll_="(q_ == 2 ? 1 : -1) * (back_ ? 95 : 90) + 3 * (rand(i + 9) - 0.5)", inn="1 - 0.067 * (1 - al * al)"),
                            at_("q_ < 2 ? al * ww * 0.5 : (q_ == 2 ? -1 : 1) * (ww / 2 * inn - 0.004)", "q_ < 2 ? (q_ == 0 ? 1 : -1) * (hh / 2 * inn - 0.004) : al * hh * 0.5", "back_ ? -0.003 : 0.003"),
                            ["q_ == 1 ? -91 - (back_ ? 0 : 3) - 2 * rand(i) : q_ == 0 ? -lean - (back_ ? 34 : 12) - 5 * rand(i) : atan2(0 - cos(roll_) * sin(lean), cos(lean))", "q_ == 0 ? 0 : q_ == 1 ? 180 : atan2(sin(roll_) * sin(lean), sqrt(1 - sin(roll_) * sin(roll_) * sin(lean) * sin(lean)))", "q_ == 0 ? 3 * (rand(i + 9) - 0.5) : q_ == 1 ? 0 : atan2(sin(roll_) * cos(lean), cos(roll_))"], NEAR),
                      # tassels: the two below lie on the floor, the two above hang down beside the cushion, each from its cord
                      tube("i < 4 ? 0.0085 : 0.004", [at_(f"{sx} * (w / 2 - out + (i % 4 < 2 ? ({low}) : ({x_})))", f"i % 4 < 2 ? 0.009 - hh / 2 : h / 2 - out + ({y_})", 0) for low, x_, y_ in (("i < 4 ? 0.014 : -0.004", "i < 4 ? 0.013 : -0.004", "i < 4 ? 0.005 : -0.004"), ("i < 4 ? 0.057 : 0.017", "i < 4 ? 0.019 : 0.0135", "i < 4 ? -0.05 : 0.002"))], [0, 0, 0], "trim_", MID, count="trim == 2 ? 8 : 0")]),
     on("form == 1", [lathe([[0, "-d * 0.38"], ["w * 0.16", "-d / 2", "w * 0.08"], ["w * 0.42", "-d * 0.4", "d * 0.3"], ["w / 2", 0, "d * 0.35"], ["w * 0.42", "d * 0.4", "d * 0.3"], ["w * 0.16", "d / 2", "w * 0.08"], [0, "d * 0.3"]], at_(0, 0, 0), "cloth", ALL, turn=["90 - lean", 0, 0]),
                      tube(0.0036, [[f"(w / 2 + 0.0005) * {c:.4f}", 0, f"(w / 2 + 0.0005) * {s_:.4f}"] for c, s_ in cuts(24)] + [["w / 2 + 0.0005", 0, 0]], at_(0, 0, 0), "trim_", NEAR, turn=["90 - lean", 0, 0]), cyl(0.017, 0.012, centred(at_(0, 0, "d * 0.33"), 0.012), "trim_", NEAR, turn=["90 - lean", 0, 0], round=0.004),
                      tube(0.0022, [["0.012 * cos(30 * i)", "d * 0.36", "0.012 * sin(30 * i)"], ["w * 0.13 * cos(30 * i)", "d * 0.473", "w * 0.13 * sin(30 * i)"], ["w * 0.24 * cos(30 * i)", "d * 0.482", "w * 0.24 * sin(30 * i)"]], at_(0, 0, 0), "cloth", NEAR, count=12, turn=["90 - lean", 0, 0])]),
     on("form == 2", [lathe([[0, "-w / 2 + 0.006"], ["h / 2 - 0.02", "-w / 2"], ["h / 2 - 0.004", "-w / 2 + 0.004", 0.014], ["h / 2", "-w / 4", "w * 0.1"], ["h / 2", "w / 4", "w * 0.1"], ["h / 2 - 0.004", "w / 2 - 0.004", 0.014], ["h / 2 - 0.02", "w / 2"], [0, "w / 2 - 0.006"]], [0, "h / 2", 0], "cloth", ALL, turn=[0, 0, 90]), cyl("h / 2 + 0.0015", "w * (print == 1 ? 0.3 : 0.05)", ["(print == 1 ? 0 : w * 0.15 * (i - 1.5))", "h / 2 - w * (print == 1 ? 0.15 : 0.025)", 0], "trim_", ALL, count="print == 0 ? 0 : print == 1 ? 1 : 4", turn=[0, 0, 90], round=0.001),
                      tube(0.0036, [[0, f"(h / 2 - 0.009) * {c:.4f}", f"(h / 2 - 0.009) * {s_:.4f}"] for c, s_ in cuts(20)] + [[0, "h / 2 - 0.009", 0]], [f"{sg} * (w / 2 - 0.0045)", "h / 2", 0], "trim_", NEAR, count=2), cyl(0.016, 0.01, [f"{sg} * (w / 2 - 0.0035)", "h / 2 - 0.005", 0], "trim_", NEAR, count=2, turn=[0, 0, 90], round=0.004)])],
    dict(out="form == 0 && trim > 0 ? (trim == 1 ? 0.035 : 0.042) : 0", hf="form == 1 ? w : h - 2 * out", s1="min(1, hf * cos(lean) / max(2 * d * sin(lean), 0.001))", s2="min(1, hf * sin(lean) / max(2 * d * cos(lean), 0.001))", mid="form == 2 ? h / 2 : hf / 2 * s1 * cos(lean) + d / 2 * (1 - s1 * s1) * sin(lean) + 0.004", bh_="form == 2 ? h : 2 * mid + out * cos(lean)", bd_="form == 2 ? h : hf * s2 * sin(lean) + d * (1 - s2 * s2) * cos(lean) + 0.008 + 2 * out * sin(lean)", zm="0", ww="w - 2 * out", hh="h - 2 * out", rn="min(0.008, d * 0.1)", nt="max(3, round(max(w, h) / 0.07))"),
    over="d / 2 + 0.02", loose=True)

# ------------------------------------------------------------------ throw
OVER = [[0, 0.006, "zs_"], [0, 0.006, "zb_"], [0, "back", "zb_ - back * tan(9)"], [0, "back", "zb_ - 0.13 - back * tan(9)"], [0, "back - fl", "zb_ - 0.15 - back * tan(9)"]]  # over the seat, up its back and down behind it
throw = recipe("throw", "Throw", M + "throw of 1.30 x 1.70 m and 1.50 x 2.00 m, 5 to 8 mm thick; folded it is 45 x 35 cm and 1.5 to 2 cm per fold; fringe of 6 to 10 cm", ["w", "form == 0 ? 0.021 * layers + 0.006 : form == 1 ? roll : back + 0.02", "form == 0 ? d : form == 1 ? roll : zlen"],
    [W(0.5, 0.3, 1.6), D(0.36, 0.25, 0.7, when="form != 1"), choice("form", "Caimento", "Drape", "folded", ("folded", "Dobrada", "Folded"), ("rolled", "Enrolada", "Rolled"), ("draped", "Sobre o assento e o encosto", "Over a seat and its back")), count("layers", "Dobras", "Folds", 4, 2, 8, when="form == 0"), length("roll", "Diâmetro do rolo", "Roll diameter", 0.16, 0.1, 0.26, when="form == 1"), length("back", "Altura do encosto", "Height of the back", 0.42, 0.25, 0.7, when="form == 2"), length("fall", "Queda atrás do encosto", "Drop behind the back", 0.24, 0.1, 0.4, when="form == 2"), switch("fringe", "Franja", "Fringe", True), CLOTH("cloth_mustard"), CLOTH("cloth_cream", "Listras e franja", "Stripes and fringe", "trim")],
    [on("form == 0", [puff("w - 0.012 * rand(i + 3)", 0.026, "d - 0.02 - 0.014 * rand(i + 5)", ["0.006 * (rand(i + 7) - 0.5)", "0.021 * i", "-0.004 * rand(i + 5)"], "cloth", ALL, count="layers", round=0.011, crown=0.003), tube(0.013, [[0, 0.0262, "-d / 2 + 0.03"], [0, 0.0262, "d / 2 - 0.0085"], [0, 0.008, "d / 2 - 0.0085"]], ["w * 0.5 - 0.09 - 0.05 * i", "0.021 * (layers - 1)", 0], "trim", ALL, count=3, bend=0.009, section="flat", thick=0.002),
                      card_("fringe", "trim", "(w - 0.03) / nk * 1.03", "fl_ * (i < nk ? 1.05 : 0.9)", "fringe ? 2 * nk : 0", {}, ["-w / 2 + 0.015 + (w - 0.03) / nk * (i % nk + 0.5)", "0.021 * layers - 0.003", "d / 2 - 0.008 + (i < nk ? 0.004 : 0)"], ["-(i < nk ? 8 : 3) - 5 * rand(i)", 0, "180 + 3 * (rand(i + 3) - 0.5)"], NEAR), box("w - 0.03", "fl_", 0.004, [0, "0.021 * layers - 0.006 - fl_", "d / 2 - 0.0055"], "trim", FROM_MID, when="fringe", hide="back")]),
     on("form == 1", [lathe([[0, "-w / 2 + ex"], ["roll / 2 - 0.012", "-w / 2 + ex"], ["roll / 2", "-w / 2 + ex + 0.004", 0.012], ["roll / 2", "w / 2 - ex - 0.004", 0.012], ["roll / 2 - 0.012", "w / 2 - ex"], [0, "w / 2 - ex"]], [0, "roll / 2", 0], "cloth", ALL, turn=[0, 0, 90]), tube(0.0035, [[0, f"roll * {0.42 * (1 - k / 34):.4f} * {math.cos(math.radians(30 * k)):.4f}", f"roll * {0.42 * (1 - k / 34):.4f} * {math.sin(math.radians(30 * k)):.4f}"] for k in range(29)], [f"{sg} * (w / 2 - ex + 0.001)", "roll / 2", 0], "trim", NEAR, count=2, section="square"),
                      cyl("roll / 2 + 0.002", 0.022, [f"{sg} * w * 0.2", "roll / 2 - 0.011", 0], "leather_brown", ALL, count=2, turn=[0, 0, 90], round=0.0015), box(0.03, 0.006, 0.026, [f"{sg} * w * 0.2", "roll - 0.0005", 0.01], "brass", NEAR, count=2, round=0.002),
                      box(0.05, 0.0022, 0.0045, [f"{sx} * (w / 2 - 0.022)", "roll / 2 + roll * 0.485 * cos(a_)", "roll * 0.485 * sin(a_)"], "trim", NEAR, let=dict(a_="floor(i / 2) * 360 / nr"), count="fringe ? 2 * nr : 0", turn=["a_", 0, 0])]),
     on("form == 2", [tube("w / 2", OVER, [0, 0, 0], "cloth", ALL, bend=0.045, section="flat", thick=0.007),
                      box("w + 0.002", 0.0085, 0.03, [0, 0.0015, "zs_ - 0.05 - 0.055 * i"], "trim", ALL, count=3, round=0.002), box("w + 0.002", 0.03, 0.0085, [0, "back - fl + 0.035 + 0.055 * i", "zb_ - 0.15 - back * tan(9) + 0.02 * (0.05 + 0.055 * i) / fl"], "trim", MID, count="min(3, floor((fl - 0.08) / 0.055) + 1)", round=0.002, turn=["atan2(0.02, fl)", 0, 0]),
                      card_("fringe", "trim", "w / nk * 1.03", 0.072, "fringe ? nk : 0", {}, ["-w / 2 + w / nk * (i + 0.5)", 0.007, "zs_ - 0.004"], ["-92 - 1.5 * rand(i)", 180, 0], NEAR), box("w - 0.01", 0.002, 0.066, [0, 0.0035, "zs_ + 0.033"], "trim", FROM_MID, when="fringe"), card_("fringe", "trim", "w / nk * 1.03", 0.072, "fringe ? nk : 0", {}, ["-w / 2 + w / nk * (i + 0.5)", "back - fl + 0.005", "zb_ - 0.15 - back * tan(9)"], ["4 * rand(i)", 180, "180 + 3 * (rand(i + 5) - 0.5)"], NEAR)])],
    dict(fl="min(fall, back - 0.09)", ex="fringe ? 0.045 : 0", fl_="min(0.05, 0.021 * layers - 0.014)", nk="max(3, round(w / 0.07))", nr="clamp(round(roll * 170), 14, 40)", zlen="d + 0.17 + back * tan(9) + (fringe ? 0.066 : 0)", zs_="zlen / 2 - (fringe ? 0.066 : 0)", zb_="zs_ - d"),
    fixed="y", over="form == 2 ? w / 2 + 0.02 : 0.02", loose=True)

if __name__ == "__main__":
    save(picture, picture_set, mirror, curtain, roller, venetian, vertical, rug, rug_round, doormat, clock, panel, cushion_, throw)
