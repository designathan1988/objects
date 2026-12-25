"""city.waterfront: piers, quays and breakwaters (runs), and what stands on them and on the beach. y = 0 is the water, or the sand; +z looks at the sea.
Pier and quay stop half a width short of a corner or an end: the corner fills the square between two straights, the end carries on to the tip.
Usage: python3 tools/families/waterfront.py"""
from power import *

M = "Medidas de mercado: "
W = lambda d, lo, hi, pt="Largura", en="Width", **k: length("w", pt, en, d, lo, hi, "x", **k)
D = lambda d, lo, hi, pt="Profundidade", en="Depth", **k: length("d", pt, en, d, lo, hi, "z", **k)
H = lambda d, lo, hi, pt="Altura", en="Height", **k: length("h", pt, en, d, lo, hi, "y", **k)
ACROSS = lambda d, lo, hi, pt="Largura", en="Width": length("w", pt, en, d, lo, hi, "z", at=["0", "h", "w / 2"])
TIMBER = lambda d="weathered", pt="Madeira", en="Timber", id="wood", when=None: stuff(id, pt, en, d, "wood paint", when)
STEEL = lambda d="galvanised", pt="Metal", en="Metal", id="metal", when=None: stuff(id, pt, en, d, "metal paint", when)
STONE = lambda d="concrete_fair", pt="Concreto", en="Concrete", id="stone", k="stone masonry", when=None: stuff(id, pt, en, d, k, when)
LIT = switch("lit", "Luzes acesas", "Lights on", True)
ON = "lit ? 0 : 1"
go = lambda id, *parts: [{**p, "moves": id} for p in flat_list(list(parts))]

# ------------------------------------------------------------------ runs with a width: straight, corner, end
LS, T = "max(0.02, len - w)", "clamp(turn, -90, 90)"
XS = lambda q: f"-{LS} / 2 + {LS} * ({q})"


def turned_slab(hw, y, tall, m, lv=ALL, **k):
    """What fills the square between two straights, for any turn up to a right angle; past it a round landing does."""
    e = "(w / 2)"
    return [upright([[f"-{e}", hw], [f"-{e}", f"-({hw})"], [f"({hw}) * tan({T} / 2)", f"-({hw})"], [f"{e} * cos({T}) + ({hw}) * sin({T})", f"{e} * sin({T}) - ({hw}) * cos({T})"], [f"{e} * cos({T}) - ({hw}) * sin({T})", f"{e} * sin({T}) + ({hw}) * cos({T})"], [f"-({hw}) * tan({T} / 2)", hw]], tall, [0, y, 0], m, lv, joined=True, **k), cyl(f"({hw}) * 1.02", f"({tall}) + 0.001", [0, y, 0], m, lv, when="abs(turn) > 90.5")]


def edge_path(zo, s):
    """The way of a rail or a kerb round a corner, `zo` from the middle; s: 1 on the +z side, -1 on the other."""
    return [["-w / 2", 0, f"{s} * ({zo})"], [f"{s} * ({zo}) * tan({T} / 2)", 0, f"{s} * ({zo})"], [f"w / 2 * cos({T}) + {s} * ({zo}) * sin({T})", 0, f"{s} * ({zo}) * cos({T}) - w / 2 * sin({T})"]]


KNEE = lambda zo, s: [f"{s} * ({zo}) * tan({T} / 2)", f"{s} * ({zo})"]


def along(r, zo, y, m, lv=ALL, make=bar, when=None, ends="0"):
    """One rail on both sides of a run: (straight, corner, end)."""
    kw = dict(when=when)
    return ([make(r, [[f"-{LS} / 2", 0, 0], [f"{LS} / 2", 0, 0]], [0, y, f"{sg} * ({zo})"], m, lv, count=2, **kw)], [make(r, edge_path(zo, s), [0, y, 0], m, lv, **kw) for s in ("1", "-1")], [make(r, [["-w / 2", 0, 0], [f"-({ends}) - 0.001", 0, 0]], [0, y, f"{sg} * ({zo})"], m, lv, count=2, **kw)])


together = lambda *sets: tuple([p for s in sets for p in flat_list(s[k])] for k in range(3))

# ------------------------------------------------------------------ the timber pier
ZP = "(w / 2 - 0.09)"  # the outer piles
PIER_LET = dict(nb=f"max(1, round({LS} / bay))", np_="w > 3.4 ? 3 : 2", zj="(np_ - 1) / 2", ph="rail == 2 ? h + 1.0 : rail == 1 ? h - 0.06 : h + 0.28", yb="h - 0.045", nd=f"max(1, round({LS} / 0.152))", ns="max(3, round(w / 0.65) + 1)", nl="lamps ? max(1, round(nb / 2)) : 0")
PZ = "(i % np_ - zj) / zj * " + ZP


def bent(x, count=1):
    """Two or three round piles with their caps, the pair of beams that clasp them, crossed braces."""
    c = f"({count})"
    pil = f"floor(i / np_)"
    X = lambda q: x.replace("$", q)
    return [cyl(0.105, "ph + deep", [X(pil), "-deep", PZ], "pile", ALL, count=f"{c} * np_", top=0.095, grain="y", when="abs(i % np_ - zj) > 0.4 || rail == 1"), cyl(0.105, "yb - 0.2 + deep", [X(pil), "-deep", PZ], "pile", ALL, count=f"{c} * np_", top=0.1, grain="y", when="abs(i % np_ - zj) < 0.4 && rail != 1"), cyl(0.112, 0.03, [X(pil), "ph", PZ], "metal", MID, count=f"{c} * np_", top=0.05, when="abs(i % np_ - zj) > 0.4 && rail != 1"),
            box(0.055, 0.2, "w - 0.04", [f"{X('floor(i / 2)')} + {sx} * 0.13", "yb - 0.38", 0], "wood", MID, count=f"2 * {c}", round=0.004, grain="z"), rod(0.012, 0.36, [X(pil), "yb - 0.28", PZ], "x", "steel", NEAR, count=f"{c} * np_"),
            box(0.045, 0.14, "sqrt(pow(w - 0.2, 2) + pow(bh_, 2))", [f"{X('floor(i / 2)')} + {sx} * 0.125", "yb - 0.42 - bh_ / 2 - 0.07", 0], "wood", MID, let=dict(bh_="max(0.1, h - 0.75)"), count=f"2 * {c}", when="h > 1.1", turn=[f"{sx} * atan2(bh_, w - 0.2)", 0, 0], grain="z")]


def boards(x0, long, count):
    """The deck over a stretch of the run: planks across, joists under them, a fascia on both sides."""
    q = f"({x0}) - ({long}) / 2 + ({long})"
    return [box(f"({long}) / ({count}) - 0.012", 0.045, "w", [f"{q} * (i + 0.5) / ({count})", "yb", 0], "wood", MID, count=count, round=0.004, grain="z"), box(long, 0.045, "w", [x0, "yb", 0], "wood", FAR, hide="left right", grain="z"), box(long, 0.18, 0.06, [x0, "yb - 0.18", "(w / 2 - 0.24) * (2 * i / (ns - 1) - 1)"], "wood", MID, count="ns", hide="left right", grain="x"), box(long, 0.2, 0.035, [x0, "yb - 0.2", f"{sg} * (w / 2 - 0.0195)"], "wood", ALL, count=2, hide="left right", grain="x", when="rail == 1")]


post_ = lambda x, z, **k: box(0.1, 1.25, 0.1, [x, "h - 0.22", z], "wood", ALL, round=0.006, hide="bottom", grain="y", **k)
sag = lambda a, b: [[f"lerp({a}, {b}, {t})", f"-{0.13 * (1 - (2 * t - 1) ** 2):.4f}", 0] for t in (0, 0.2, 0.4, 0.6, 0.8, 1)]
rails_ = together(along(0.045, ZP, "h + 1.02", "wood", make=lambda r, p, at, m, lv, **k: part("tube", m, lv, at, points=[[-0.07, 0], [0.07, 0], [0.07, 0.045, 0.005], [-0.07, 0.045, 0.005]], path=p, grain="x", **k), when="rail == 1"), along(0.03, ZP, "h + 0.62", "wood", when="rail == 1"), along(0.03, ZP, "h + 0.24", "wood", when="rail == 1"))
rope_run = [tube(0.019, sag("0.09", f"{LS} / nb - 0.09"), [f"-{LS} / 2 + {LS} / nb * floor(i / 4)", "h + (i % 4 < 2 ? 0.86 : 0.44)", f"{sx} * {ZP}"], "rope_marine", MID, count="4 * nb", when="rail == 2")]
lamp_at = lambda x, z, count, **k: [box(0.13, 0.2, 0.13, [x, "ph + (rail == 1 ? 1.11 : 0.03)", z], ["lamp_strip", "glass_frosted"], MID, count=count, pick=ON, round=0.006, **k), box(0.17, 0.025, 0.17, [x, "ph + (rail == 1 ? 1.31 : 0.23)", z], "metal", MID, count=count, round=0.005, **k), box(0.15, 0.02, 0.15, [x, "ph + (rail == 1 ? 1.1 : 0.028)", z], "metal", NEAR, count=count, **k)]
cleat = lambda x, z, count=1, m="metal", y="h", **k: [box(0.05, 0.05, 0.05, [f"{x.replace('$', 'floor(i / 2)')} + {sx} * 0.06", y, z.replace("$", "floor(i / 2)")], m, NEAR, count=f"2 * ({count})", round=0.004, **k), tube(0.016, [[-0.15, 0.012, 0], [-0.1, 0, 0], [0.1, 0, 0], [0.15, 0.012, 0]], [x.replace("$", "i"), f"{y} + 0.06", z.replace("$", "i")], m, MID, count=count, **k)]
square = "abs(turn) < 0.5 || abs(abs(turn) - 90) < 0.5"  # the corner is a plain square: whole boards fit it
rope_bit = lambda ax, az, bx, bz, s: [tube(0.019, [[ax, 0, az], [f"lerp({ax}, {bx}, 0.5)", -0.07, f"lerp({az}, {bz}, 0.5)"], [bx, 0, bz]], [0, f"h + {y}", 0], "rope_marine", MID, when=f"rail == 2 && {KNEE(ZP, s)[0]} + w / 2 > 0.3") for y in (0.86, 0.44)]


def pier_corner(s):
    """The pile or the post on one side of a corner, and the ropes that reach it."""
    (kx, kz), (_, _, (bx, _, bz)) = KNEE(ZP, s), edge_path(ZP, s)
    return [on("rail != 1", [cyl(0.105, "ph + deep", [kx, "-deep", kz], "pile", ALL, top=0.095, grain="y"), cyl(0.112, 0.03, [kx, "ph", kz], "metal", MID, top=0.05)]), post_(kx, kz, when="rail == 1"), rope_bit("-w / 2 + 0.09", kz, f"{kx} - 0.1", kz, s), rope_bit(f"{kx} + 0.1 * cos({T})", f"{kz} - 0.1 * sin({T})", f"{bx} - 0.09 * cos({T})", f"{bz} + 0.09 * sin({T})", s)]


pier = recipe("pier_wood", "Timber pier", M + "píer de 1,20 a 6,00 m de largura, tábuas de 14 a 15 cm por 4,5 cm com fresta de 1 cm, estacas de 20 a 22 cm a cada 2,50 a 3,50 m, contraventadas em X; guarda-corpo de 1,10 m (NBR 9050 pede piso firme e largura livre de 1,20 m)", ["len", "ph + (lamps ? (rail == 1 ? 1.34 : 0.26) : rail == 1 ? 1.13 : 0.03)", "w"],
    [H(1.5, 0.7, 3.5, "Altura do piso sobre a água", "Deck height over the water"), ACROSS(2.2, 1.2, 6), length("bay", "Distância entre estacas", "Pile spacing", 2.6, 1.8, 4), choice("rail", "Guarda-corpo", "Railing", "rope", ("none", "Sem", "None"), ("wood", "Madeira", "Timber"), ("rope", "Corda entre as estacas", "Rope between piles")), switch("lamps", "Luminárias nas estacas", "Lamps on the piles", True), only("lamps", LIT), length("deep", "Estacas abaixo da água", "Piles below the water", 1.5, 0.5, 6, step=0.1), switch("cleats", "Cunhos de amarração", "Mooring cleats", True), TIMBER(), TIMBER("pile_tar", "Estacas", "Piles", "pile"), STEEL("graphite")],
    [bent(f"-{LS} / 2 + {LS} * ($) / nb", "nb + 1"), boards("0", LS, "nd"), rails_[0], rope_run, post_(f"-{LS} / 2 + {LS} * floor(i / 2) / (2 * nb)", f"{sx} * {ZP}", count="4 * nb + 2", when="rail == 1"), lamp_at(f"-{LS} / 2 + {LS} / nb * min(nb, 2 * i)", ZP, "nl"), on("cleats", cleat(XS("($ + 0.5) / nb"), "($ % 2 == 0 ? 1 : -1) * (w / 2 - 0.2)", "nb"))],
    PIER_LET,
    corner=[on(square, boards("0", "w", "max(3, round(w / 0.152))")), on(f"!({square})", turned_slab("w / 2", "yb", 0.045, "wood")), rails_[1], pier_corner("1"), pier_corner("-1")],
    end=[boards("-w / 4", "w / 2", "max(2, round(w / 0.304))"), box(0.04, 0.24, "w", [0.018, "yb - 0.2", 0], "wood", ALL, grain="z", round=0.004), rails_[2], bent("-0.13"), post_("-0.05", f"{sg} * {ZP}", count=2, when="rail == 1"), tube(0.019, sag("-w / 2 + 0.09", "-0.23"), [0, "h + (i < 2 ? 0.86 : 0.44)", f"{sx} * {ZP}"], "rope_marine", MID, count=4, when="rail == 2"), on("cleats", cleat("-0.5", "($ == 0 ? 1 : -1) * (w / 2 - 0.24)", 2))],
    below="deep", over=0.1, loose=True)

# ------------------------------------------------------------------ the quay
QF = lambda s="1": [["-w / 2", 0, f"{s} * (w / 2)"], [f"{s} * (w / 2) * tan({T} / 2)", 0, f"{s} * (w / 2)"], [f"w / 2 * cos({T}) + {s} * (w / 2) * sin({T})", 0, f"{s} * (w / 2) * cos({T}) - w / 2 * sin({T})"]]
COPE = [[-0.45, 0.001], [0.07, 0.001], [0.07, 0.38, 0.03], [-0.45, 0.38]]
KERB = [[-0.36, 0.38], [-0.1, 0.38], [-0.12, 0.55, 0.02], [-0.34, 0.55, 0.02]]
sweep_ = lambda pts, path, m, lv=ALL, **k: part("tube", m, lv, [0, "h - 0.38", 0], points=pts, path=path, joined=True, **k)
SHEET = [[-0.6, 0], [0.6, 0], [0.6, -0.26], [0.36, -0.26], [0.22, -0.04], [-0.22, -0.04], [-0.36, -0.26], [-0.6, -0.26]][::-1]
BITT = [[0.2, 0], [0.2, 0.03], [0.125, 0.06], [0.11, 0.26], [0.17, 0.34], [0.2, 0.39], [0.17, 0.44], [0.07, 0.47], [0, 0.47]]
bitt_at = lambda x, y, z, count, m="iron_black": [lathe(BITT, [x, y, z], m, MID, count=count), cyl(0.18, 0.44, [x, y, z], m, FAR, count=count), cyl(0.205, 0.05, [x, v(y, 0.36), z], "safety_yellow", NEAR, count=count)]
quay = recipe("dock_wall", "Quay wall", M + "cais de 2,00 a 8,00 m de altura à vista, viga de coroamento de 50 x 40 cm, guarda-rodas de 17 cm, defensas de borracha e cabeços a cada 5 a 15 m, escada de marinheiro a cada 30 m com degraus a cada 28 cm; estaca-prancha em U de 60 cm por perfil", ["len", "h + 0.17", "w"],
    [H(2.8, 1.5, 7, "Altura sobre a água", "Height over the water"), ACROSS(3.2, 1.6, 8), length("bay", "Módulo das defensas", "Fender spacing", 3, 1.8, 8, step=0.1), choice("kind", "Parede", "Wall", "piles", ("blocks", "Blocos", "Blocks"), ("piles", "Estacas-prancha", "Sheet piles")), choice("fender", "Defensas", "Fenders", "tyres", ("none", "Sem", "None"), ("tyres", "Pneus pendurados", "Hung tyres"), ("arch", "Perfil de borracha", "Rubber arch")), switch("bits", "Cabeços", "Bollards", True), switch("steps_", "Escada de marinheiro", "Ladder", True), only("kind == 0", STONE("stone_ashlar", "Blocos", "Blocks", "wallm", "masonry stone")), only("kind == 1", STEEL("rust_dark", "Estacas-prancha", "Sheet piles", "pile")), STONE("concrete_fair", "Piso e viga", "Deck and beam")],
    [box(LS, "h - 0.38", "w - 0.62", [0, 0, 0], "stone", ALL, when="kind == 1", hide="left right", joined=True), box(LS, "h - 0.38", "w - 0.06", [0, 0, 0], "wallm", ALL, when="kind == 0", hide="left right", joined=True), box(LS, 0.38, "w - 0.9", [0, "h - 0.38", 0], "stone", ALL, hide="left right", joined=True),
     upright([[f"{LS} / np_ * {x / 1.2:.4f}", y] for x, y in SHEET], "h - 0.375", [XS("(i + 0.5) / np_"), 0, "w / 2 - 0.29"], "pile", ALL, count="kind == 1 ? np_ : 0", grain="y"), box(LS, "h - 0.38", 0.24, [0, 0, "-w / 2 + 0.2"], "pile", ALL, when="kind == 1", hide="left right", grain="y", joined=True),
     profile([[f"w / 2 + ({a})", b, *r] for a, b, *r in COPE], LS, [0, "h - 0.38", 0], "stone", ALL, joined=True), profile([[f"-w / 2 - ({a})", b, *r] for a, b, *r in COPE[::-1]], LS, [0, "h - 0.38", 0], "stone", ALL, joined=True), profile([[f"w / 2 + ({a})", b, *r] for a, b, *r in KERB], LS, [0, "h - 0.38", 0], "safety_yellow", ALL, joined=True), box(0.012, 0.004, "w - 0.5", [XS("(i + 0.5) / nb"), "h - 0.002", -0.22], "shadow_gap", NEAR, count="nb"),
     on("fender == 1", [rod("0.36", 0.2, [XS("(k + 0.5) / nb"), "h - 0.95 - 0.76 * q", "w / 2 + 0.17"], "z", "rubber", ALL, let=dict(k="i % nb", q="floor(i / nb)"), count="nb * nt", round=0.05), rod(0.19, 0.206, [XS("(k + 0.5) / nb"), "h - 0.95 - 0.76 * q", "w / 2 + 0.17"], "z", "shadow_gap", MID, let=dict(k="i % nb", q="floor(i / nb)"), count="nb * nt"), bar(0.012, [[0, 0, 0], [0, "-0.6", 0.05]], [f"{XS('(floor(i / 2) + 0.5) / nb')} + {sx} * 0.12", "h - 0.1", "w / 2 + 0.085"], "steel", NEAR, count="2 * nb")]),
     on("fender == 2", [upright([[-0.2, 0], [-0.12, -0.3, 0.05], [0.12, -0.3, 0.05], [0.2, 0]], "min(1.6, h - 0.55)", [XS("(i + 0.5) / nb"), "h - 0.4 - min(1.6, h - 0.55)", "w / 2 - 0.02"], "rubber", ALL, count="nb"), box(0.5, 0.05, 0.05, [XS("(i % nb + 0.5) / nb"), "h - 0.5 - (min(1.6, h - 0.55) - 0.3) * floor(i / nb)", "w / 2 + 0.005"], "steel", NEAR, count="2 * nb")]),
     on("bits", bitt_at(XS("(i + 0.5) / nk"), "h", "w / 2 - 0.72", "nk")),
     on(f"steps_ && {LS} > 1.2", [bar(0.022, [[0, 0.1, 0], [0, "h + 0.75", 0], [0, "h + 0.75", -0.7], [0, "h", -0.7]], [f"{XS('1 / nb')} + {sg} * 0.23", 0, "w / 2 + 0.2"], "safety_yellow", MID, count=2), bar(0.014, [[-0.23, 0, 0], [0.23, 0, 0]], [XS("1 / nb"), "0.25 + 0.28 * i", "w / 2 + 0.2"], "safety_yellow", MID, count="floor((h - 0.2) / 0.28)"), bar(0.016, [[0, 0, 0.2], [0, 0, "-0.05"]], [f"{XS('1 / nb')} + {sx} * 0.23", "i < 2 ? 0.4 : h - 0.2", "w / 2"], "safety_yellow", NEAR, count=4)])],
    dict(nb=f"max(1, round({LS} / bay))", nk=f"max(1, round({LS} / 5))", np_=f"max(1, round({LS} / 1.2))", nt="clamp(floor((h - 0.6) / 0.76), 1, 3)"),
    corner=[on("kind == 0", turned_slab("w / 2 - 0.03", 0, "h - 0.38", "wallm")), on("kind == 1", turned_slab("w / 2 - 0.09", 0, "h - 0.38", "pile", grain="y")), turned_slab("w / 2 - 0.44", "h - 0.38", 0.38, "stone"), *[sweep_(q, QF(), m) for q, m in ((COPE, "stone"), (KERB, "safety_yellow"))], sweep_([[-a, b, *r] for a, b, *r in COPE[::-1]], QF("-1"), "stone")],
    end=[box("w / 2 - 0.03", "h - 0.38", "w - 0.06", ["-w / 4 - 0.015", 0, 0], "wallm", ALL, when="kind == 0", joined=True), box("w / 2 - 0.09", "h - 0.38", "w - 0.18", ["-w / 4 - 0.045", 0, 0], "pile", ALL, when="kind == 1", joined=True, grain="y"), box("w / 2 - 0.4", 0.38, "w - 0.88", ["-w / 4 - 0.2", "h - 0.38", 0], "stone", ALL, joined=True), sweep_(COPE, [["-w / 2", 0, "w / 2"], [0, 0, "w / 2"], [0, 0, "-w / 2"], ["-w / 2", 0, "-w / 2"]], "stone"), box(0.22, 0.17, "w - 0.5", [-0.23, "h", 0], "safety_yellow", ALL, round=0.02)],
    over=0.7, loose=True, facts=[fact("bays", "Módulos no trecho", "Bays in the run", "nb")])

# ------------------------------------------------------------------ the breakwater: a mound of stones, straights that cross and a round mound over each corner
SL = "1.5"  # metres out for each metre down
WB = "(cw / 2 + 1.5 * h)"
ROCKS = ["rock_grey", "rock_dark", "rock_brown", "rock_grey"]


def boulders(where, count, lv=MID, seed=0, most=1.0):
    """Quarry stones thrown on a slope. `where` gives, for the k-th, how far along (px), how far from the middle (pr) and which way it faces (pa)."""
    r = lambda k: f"rand(i * 7 + {k + seed})"
    return [box(f"st * (0.8 + 0.5 * {r(1)})", f"st * (0.6 + 0.35 * {r(2)})", f"st * (0.7 + 0.5 * {r(3)})", ["px", "py - st * 0.3", "pz"], ROCKS, lv, let=where, count=count, pick="floor(rand(i * 5) * 3.99)", turn=[f"(rand(i * 7 + 4) - 0.5) * 50", f"360 * {r(5)}", f"({r(6)} - 0.5) * 50"], taper=0.72, round="st * 0.09")]


def tetrapods(where, count):
    """Concrete units of four legs that lock into one another."""
    out = []
    for n_, turn_ in enumerate(([0, 0], [109.5, 0], [109.5, 120], [109.5, 240])):
        a, b = math.radians(turn_[0]), math.radians(turn_[1])
        d = (math.sin(a) * math.sin(b), math.cos(a), math.sin(a) * math.cos(b))
        at = [f"px + st * 0.36 * ({d[0]:.4f} * cos(yaw_) + {d[2]:.4f} * sin(yaw_))", f"py + st * (0.36 * {d[1]:.4f} - 0.39 + 0.1)", f"pz + st * 0.36 * ({d[2]:.4f} * cos(yaw_) - {d[0]:.4f} * sin(yaw_))"]
        kw = dict(let=dict(where, yaw_="120 * rand(i * 7 + 5)"), count=count, turn=[turn_[0], f"{turn_[1]} + yaw_", 0])
        out += [cyl("st * 0.3", "st * 0.78", at, "stone", NEAR, top="st * 0.17", **kw), box("st * 0.44", "st * 0.78", "st * 0.44", at, "stone", [1, 1] if n_ in (1, 2) else FROM_MID, **kw)]
    return out


SLOPE_ = dict(q="i % nr_", c="floor(i / nr_)", s_="c % 2 == 0 ? 1 : -1", cc_="floor(c / 2)", u="(q + 0.35 + 0.3 * rand(i * 3)) / nr_", pz="s_ * (cw / 2 + 0.1 + 1.5 * h * u)", py="h - 0.15 - (h - 0.1) * u", px=f"-len / 2 + len * (cc_ + 0.5 + 0.5 * (q % 2 - 0.5) + 0.3 * (rand(i * 3 + 1) - 0.5)) / nx_")
RING_ = dict(q="i % nr_", c="floor(i / nr_)", u="(q + 0.35 + 0.3 * rand(i * 3)) / nr_", ba="360 * (c + 0.5 * (q % 2) + 0.4 * rand(i * 3 + 1)) / nq_", br="cw / 2 + 0.1 + 1.5 * h * u", px="br * sin(ba)", pz="br * cos(ba)", py="h - 0.15 - (h - 0.1) * u")
HALF = dict(RING_, ba="180 * (c + 0.25 + 0.5 * (q % 2) + 0.3 * (rand(i * 3 + 1) - 0.5)) / nq_", px="br * sin(ba) - 0.02")
breakwater = recipe("breakwater", "Breakwater", M + "molhe de enrocamento com talude de 1:1,5, crista de 2,50 a 6,00 m de largura a 1,50 a 6,00 m acima da água, pedras de carapaça de 1 a 8 t (75 cm a 1,60 m) ou tetrápodes de concreto, passeio de concreto na crista", ["len", "h + 0.2", f"2 * {WB} + st"],
    [H(2.2, 1.2, 6, "Altura sobre a água", "Height over the water"), length("cw", "Largura da crista", "Crest width", 2.6, 1.6, 6, "z", at=["0", "h", "cw / 2"]), length("size_", "Tamanho das pedras", "Stone size", 0.85, 0.6, 1.8, step=0.05), choice("armour", "Carapaça", "Armour", "rock", ("rock", "Pedras", "Rocks"), ("tetra", "Tetrápodes", "Tetrapods")), switch("walk", "Passeio na crista", "Walkway on the crest", True), only("walk || armour == 1", STONE("concrete_fair"))],
    [profile([[f"-{WB} + 0.2", 0], [f"{WB} - 0.2", 0], ["cw / 2 - 0.05", "h - 0.25"], ["-cw / 2 + 0.05", "h - 0.25"]], "len", [0, 0, 0], "rock_dark", ALL, joined=True), on("armour == 0", boulders(SLOPE_, "min(320, 2 * nx_ * nr_)")), on("armour == 1", tetrapods(SLOPE_, "min(100, 2 * nx_ * nr_)")),
     boulders(dict(px="-len / 2 + len * (floor(i / 2) + 0.5) / nf_", pz=f"{sx} * (cw / 2 + 1.5 * h * (0.25 + 0.6 * rand(i + 40)))", py="h - 0.15 - (h - 0.1) * (0.25 + 0.6 * rand(i + 40))"), "armour == 0 ? 2 * nf_ : 0", FAR), box("len", 0.42, "cw - 0.3", [0, "h - 0.3", 0], "stone", ALL, when="walk", hide="left right", joined=True, round=0.02), box(0.015, 0.004, "cw - 0.32", ["-len / 2 + len * (i + 0.5) / max(1, round(len / 2.5))", "h + 0.118", 0], "shadow_gap", NEAR, count="walk ? max(1, round(len / 2.5)) : 0"),
     box("st * 0.9", "st * 0.6", "cw / 2 - 0.02", ["-len / 2 + len * (floor(i / 2) + 0.5) / max(1, round(len / (st * 0.95)))", "h - 0.42", f"{sx} * cw / 4"], ROCKS, ALL, count="walk ? 0 : 2 * max(1, round(len / (st * 0.95)))", pick="floor(rand(i * 5) * 3.99)", turn=["(rand(i) - 0.5) * 9", "(rand(i + 9) - 0.5) * 16", "(rand(i + 5) - 0.5) * 9"], taper=0.85, round="st * 0.07")],
    dict(st=f"max(size_ * (armour == 1 ? 1.35 : 1), sqrt(10 * h * 1.803 * 2 / (armour == 1 ? 70 : 240)))", nr_="max(2, round(h * 1.803 / (st * 0.86)))", nx_="max(1, round(len / (st * 0.95)))", nq_="max(5, round(2 * pi * (cw / 2 + h * 0.75) / (st * 1.05)))", nf_="max(1, round(len / 1.6))"),
    corner=[on("abs(turn) > 0.5", [lathe([[WB + " - 0.2", 0], ["cw / 2 - 0.05", "h - 0.25"], [0, "h - 0.25"]], [0, 0, 0], "rock_dark", ALL), on("armour == 0", boulders(RING_, "min(180, nq_ * nr_)", ALL)), on("armour == 1", tetrapods(RING_, "min(100, nq_ * nr_)")), cyl("cw / 2 - 0.15", 0.425, [0, "h - 0.3", 0], "stone", ALL, when="walk", round=0.02)])],
    end=[lathe([[WB + " - 0.2", 0], ["cw / 2 - 0.05", "h - 0.25"], [0, "h - 0.25"]], [0, 0, 0], "rock_dark", ALL, sweep=180, turn=[0, -90, 0]), on("armour == 0", boulders(HALF, "min(120, ceil(nq_ / 2) * nr_)", ALL)), on("armour == 1", tetrapods(HALF, "min(60, ceil(nq_ / 2) * nr_)")), cyl("cw / 2 - 0.15", 0.425, [0, "h - 0.3", 0], "stone", ALL, when="walk", round=0.02), *[box(0.1, 0.9, 0.1, [0.2, "h + 0.1", 0], "safety_red", ALL, when="walk", round=0.01), cyl(0.09, 0.2, [0.2, "h + 1.0", 0], "led_red", ALL, when="walk", round=0.03)]],
    over="st", loose=True, facts=[fact("volume", "Volume de pedra", "Volume of stone", "len * h * (cw + 1.5 * h)", "m3")])

if __name__ == "__main__":
    save(pier, quay, breakwater)
