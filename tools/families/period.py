"""interior.period, what burns: wood stove, tiled stove, iron stove, sunken hearth, clay oven, medieval kitchen hearth, torch, brazier, candle wheel, oil lamp, paper lantern;
and the gas lamp of the street. Usage: python3 tools/families/period.py"""
import math

from lib import *
from carving import hung, num, plaque, raised, running
from parts import cuts, fire, sg, sx

M = "Usual sizes: "
W = lambda d, lo, hi, pt="Largura", en="Width": length("w", pt, en, d, lo, hi, "x")
D = lambda d, lo, hi, pt="Profundidade", en="Depth": length("d", pt, en, d, lo, hi, "z")
H = lambda d, lo, hi, pt="Altura", en="Height": length("h", pt, en, d, lo, hi, "y")
LIT = switch("lit", "Aceso", "Lit", True)
on = lambda c, parts: [{**p, "when": f"({p['when']}) && ({c})" if "when" in p else c} for p in flat_list(parts if isinstance(parts, list) else [parts])]
A_, B_ = lambda a: math.sin(math.radians(a)), lambda a: math.cos(math.radians(a))
BODY = lambda d, pt="Alvenaria", en="Masonry", kinds="wall plaster paint concrete stone masonry brick clay", when=None: stuff("body", pt, en, d, kinds, when)


def embers(x, y, z, wide, deep, n=24, seed=0, when=None):
    """A bed of embers and dead coals: red where the fire is lit."""
    return [box("0.03 + 0.03 * rand(i * 5 + %d)" % seed, 0.022, "0.03 + 0.02 * rand(i * 5 + %d)" % (seed + 1), [f"({x}) + (rand(i * 5 + {seed + 2}) - 0.5) * ({wide})", f"({y}) + 0.02 * rand(i * 5 + {seed + 3})", f"({z}) + (rand(i * 5 + {seed + 4}) - 0.5) * ({deep})"], ["ember", "charcoal"], NEAR, count=n, turn=["40 * rand(i)", "360 * rand(i + 40)", 0], pick=f"lit && rand(i + {80 + seed}) < 0.6 ? 0 : 1", when=when, round=0.003),
            box(f"({wide}) * 0.98", 0.014, f"({deep}) * 0.98", [x, y, z], ["ember", "charcoal"], MID, pick="lit ? 0 : 1", when=when)]


def logs(x, y, z, long_, n=3, r=0.04, along="x", seed=0, when=None):
    """Logs laid on one another, the last across the first two."""
    turn = ["(rand(i + 7) - 0.5) * 14", "(rand(i + 3) - 0.5) * 16", 90] if along == "x" else [90, "(rand(i + 3) - 0.5) * 16", 0]
    side = lambda c: ([x, f"({y}) + lr_ * (i < {n - 1} ? 1 : 2.55) - ll_ / 2", f"({z}) + {c}"] if along == "x" else [f"({x}) + {c}", f"({y}) + lr_ * (i < {n - 1} ? 1 : 2.55) - ll_ / 2", z])
    return cyl("lr_", "ll_", side(f"(i < {n - 1} ? (i - {(n - 2) / 2}) * {2.3 * r} : 0)"), "bark", MID, let=dict(lr_=f"{r} * (0.85 + 0.3 * rand(i + {5 + seed}))", ll_=f"({long_}) * (1 - 0.15 * rand(i + {seed}))"), count=n, turn=turn, when=when)


def blaze(x, y, z, wide, tall, n=5, deep=0.12, seed=0, when="lit"):
    """Flames over a bed of `wide`: tall ones and a low sheet between them."""
    return [fire([f"({x}) + ({wide}) * ((q + 0.5) / {n} - 0.5)", y, f"({z}) + (q % 2 - 0.5) * {deep}"], f"({tall}) * 0.62", f"({tall}) * (0.62 + 0.38 * rand(q * 7 + {1 + seed})) * (1 - 1.2 * ((q + 0.5) / {n} - 0.5) * ((q + 0.5) / {n} - 0.5))", n, seed=seed, levels=MID, when=when),
            fire([f"({x}) + ({wide}) * ((q + 0.5) / {2 * n} - 0.5)", y, f"({z}) + (q % 3 - 1) * {deep} * 0.6"], f"({tall}) * 0.52", f"({tall}) * (0.36 + 0.16 * rand(q + {21 + seed}))", 2 * n, seed=seed + 17, levels=NEAR, when=when)]


POT = [[0, 0], [0.095, 0], [0.108, 0.012], [0.112, 0.10], [0.118, 0.104], [0.118, 0.109], [0.106, 0.109], [0.104, 0.016], [0, 0.012]]
LID = [[0.112, 0], [0.114, 0.006], [0.07, 0.022], [0.014, 0.028], [0.012, 0.040], [0.020, 0.046], [0.019, 0.056], [0, 0.060]]
KETTLE = [[0, 0], [0.085, 0], [0.105, 0.018], [0.112, 0.055], [0.098, 0.105], [0.06, 0.130], [0.042, 0.134], [0.042, 0.142], [0.018, 0.150], [0.016, 0.162], [0, 0.166]]
scaled = lambda pts, k: [[round(a * k, 4), round(b * k, 4)] for a, b in pts]


def pot(at, m="alu_natural", k=1.0, lid=True, **q):
    x, y, z = at
    return [lathe(scaled(POT, k), at, m, MID, **q), tube(0.006 * k, [[-0.112 * k, 0.082 * k, -0.03], [-0.142 * k, 0.086 * k, -0.02], [-0.142 * k, 0.086 * k, 0.02], [-0.112 * k, 0.082 * k, 0.03]], at, "iron_black", NEAR, bend=0.014, **q), tube(0.006 * k, [[0.112 * k, 0.082 * k, -0.03], [0.142 * k, 0.086 * k, -0.02], [0.142 * k, 0.086 * k, 0.02], [0.112 * k, 0.082 * k, 0.03]], at, "iron_black", NEAR, bend=0.014, **q)] + ([lathe(scaled(LID, k), [x, f"({y}) + {0.107 * k:.4f}", z], m, MID, **q)] if lid else [])


def kettle(at, m="iron_black", k=1.0, turn=0, **q):
    return [lathe(scaled(KETTLE, k), at, m, MID, **q), skin([[0.09 * k, 0.05 * k, 0], [0.13 * k, 0.075 * k, 0], [0.155 * k, 0.115 * k, 0]], [[0.022 * k, 0.018 * k], [0.013 * k, 0.012 * k], [0.009 * k, 0.009 * k]], at, m, MID, steps=2, around=8, turn=[0, turn, 0], **q), tube(0.005 * k, [[-0.085 * k, 0.115 * k, 0], [-0.075 * k, 0.195 * k, 0], [0.0, 0.225 * k, 0], [0.075 * k, 0.195 * k, 0], [0.085 * k, 0.115 * k, 0]], at, m, MID, bend=0.03 * k, turn=[0, turn, 0], **q)]


# ------------------------------------------------------------------ the wood stove of a farmhouse
arch_hole = lambda x0, x1, y0, y1, r: [[x0, y0], [x1, y0], [x1, f"{y1} - {r}", 0, r], [x0, f"{y1} - {r}"]]
HOLE_X = "-w / 2 + 0.30 + (w - 0.62 - cw_) * (i + 0.5) / holes"
stove = recipe("wood_stove", "Wood-burning stove", M + "masonry bench 75 to 90 cm high and 55 to 80 cm deep, iron plate of 8 to 12 mm with two to six rings, fire mouth of 25 to 35 cm, flue of 25 to 40 cm", ["w", "flue ? hf : top_ + (pots ? 0.25 : 0.02)", "d"],
    [W(1.75, 1.0, 3.6), D(0.72, 0.5, 1.1), length("h", "Altura da chaminé", "Height of the flue", 2.4, 1.5, 4, "y", when="flue"), length("top_", "Altura da bancada", "Height of the bench", 0.84, 0.65, 1.0), count("holes", "Bocas", "Rings", 3, 1, 6), switch("flue", "Chaminé de alvenaria", "Masonry flue", True), LIT, switch("pots", "Panelas", "Pots", True), BODY("cement_red", "Corpo", "Body"), stuff("edge", "Bordas e chaminé", "Edges and flue", "limewash", "wall plaster paint stone masonry"), stuff("plate", "Chapa", "Plate", "iron_black", "metal")],
    [# the bench: a mouth for the fire on the left, a store for wood on the right, both arched
     prism("d - 0.04", [["-w / 2 + 0.02", 0.08], ["w / 2 - 0.02", 0.08], ["w / 2 - 0.02", "top_ - 0.05"], ["-w / 2 + 0.02", "top_ - 0.05"]], [0, 0, -0.02], "body", ALL, holes=[arch_hole("-w / 2 + 0.16", "-w / 2 + 0.16 + mw", "top_ - 0.46", "top_ - 0.11", "0.05"), arch_hole("-w / 2 + 0.16 + mw + 0.14", "w / 2 - 0.16", "0.14", "top_ * 0.66", "0.07")], round=0.006),
     box("w - 0.05", "top_ - 0.10", 0.03, [0, 0.05, "-d / 2 + 0.035"], "soot_wall", MID), box("mw + 0.03", 0.02, "d - 0.06", ["-w / 2 + 0.16 + mw / 2", "top_ - 0.475", -0.02], "brick_fire", MID), box("w - 0.32 - mw - 0.12", 0.02, "d - 0.06", ["(mw + 0.14) / 2", 0.125, -0.02], "body", MID),
     box("w", 0.08, "d", [0, 0, 0], "edge", ALL, round=0.012), *[box("i < 2 ? w : 0.09", 0.05, "i < 2 ? 0.075 : d - 0.15", ["i < 2 ? 0 : (i == 2 ? -1 : 1) * (w / 2 - 0.045)", "top_ - 0.05", "i < 2 ? (i == 0 ? -1 : 1) * (d / 2 - 0.0375) : 0"], "edge", ALL, count=4, round=0.012)], box("w - 0.18", 0.045, "d - 0.15", [0, "top_ - 0.052", 0], "body", ALL),
     # the plate with its rings, a rail before it
     box("w - 0.24 - cw_", 0.012, "d - 0.19", ["-cw_ / 2", "top_ - 0.006", 0], "plate", ALL, round=0.003), lathe([[0, 0.006], [0.030, 0.006], [0.031, 0.003], [0.034, 0.003], [0.035, 0.006], [0.066, 0.006], [0.067, 0.003], [0.070, 0.003], [0.071, 0.006], [0.104, 0.006], [0.105, 0.0], [0.112, 0.0], [0.113, 0.005], [0.120, 0.004], [0.121, 0]], [HOLE_X, "top_ + 0.006", 0], "plate", NEAR, count="holes"), box(0.012, 0.004, 0.03, [HOLE_X, "top_ + 0.0115", 0.05], "shadow_gap", NEAR, count="holes"),
     tube(0.009, [["-w / 2 + 0.10", 0, 0], ["-w / 2 + 0.10", 0, 0.05], ["w / 2 - 0.10", 0, 0.05], ["w / 2 - 0.10", 0, 0]], [0, "top_ - 0.075", "d / 2 - 0.01"], "brass", MID, bend=0.02),
     # the fire, its logs reaching out of the mouth
     cyl("0.040 + 0.012 * rand(i)", "d * 0.80", ["-w / 2 + 0.16 + mw * (i + 0.6) / 3.2 + 0.02 * (rand(i) - 0.5)", "top_ - 0.415 + (i == 1 ? 0.03 : 0) - d * 0.40", "0.05 + 0.05 * rand(i + 4)"], "bark", MID, count=3, turn=["90 + 3 * (rand(i + 6) - 0.5)", "8 * (rand(i + 2) - 0.5)", 0]), embers("-w / 2 + 0.16 + mw / 2", "top_ - 0.452", 0.04, "mw * 0.92", "d * 0.62", 22),
     blaze("-w / 2 + 0.16 + mw / 2", "top_ - 0.44", "d * 0.20", "mw * 0.74", 0.30, 3, 0.14), box(0.06, 0.30, 0.0015, ["-w / 2 + 0.16 + mw / 2 + (i - 1) * mw * 0.3", "top_ - 0.15", "d / 2 - 0.0385"], "soot_wall", NEAR, count=3, when="false") if False else [],
     # wood in its store
     cyl("0.036 + 0.014 * rand(i)", "d * 0.7", ["-w / 2 + 0.16 + mw + 0.20 + (ws_ - 0.12) * ((i % nw) + 0.5 * floor(i / nw % 2)) / nw", "0.19 + 0.078 * floor(i / nw) - d * 0.35", "0.02 + 0.05 * rand(i + 5)"], "bark", MID, count="nw * 4", turn=[90, 0, 0], let=None),
     # the flue
     on("flue", [box("cw_ - 0.03", "hf - top_ - 0.22", "cd_", ["w / 2 - cw_ / 2 - 0.03", "top_ + 0.22", "-d / 2 + cd_ / 2 + 0.02"], "edge", ALL, round=0.012), prism("cw_ - 0.03", [["-d / 2 + 0.02", "top_"], ["d / 2 - 0.12", "top_"], ["d / 2 - 0.12", "top_ + 0.06"], ["-d / 2 + 0.02 + cd_", "top_ + 0.235"], ["-d / 2 + 0.02", "top_ + 0.235"]], ["w / 2 - cw_ / 2 - 0.03", 0, 0], "edge", ALL, turn=[0, -90, 0], round=0.008), box("cw_", 0.05, "cd_ + 0.03", ["w / 2 - cw_ / 2 - 0.03", "hf - 0.12", "-d / 2 + cd_ / 2 + 0.035"], "edge", MID, round=0.012), box(0.14, 0.12, 0.012, ["w / 2 - cw_ / 2 - 0.03", "top_ + 0.55", "-d / 2 + cd_ + 0.024"], "plate", MID, round=0.003), ball(0.012, ["w / 2 - cw_ / 2 + 0.015", "top_ + 0.61", "-d / 2 + cd_ + 0.036"], "brass", NEAR)]),
     # pots
     on("pots", [pot(["-w / 2 + 0.30 + (w - 0.62 - cw_) * 0.5 / holes", "top_ + 0.012", 0], "alu_natural", 1.05), kettle(["-w / 2 + 0.30 + (w - 0.62 - cw_) * 1.5 / holes", "top_ + 0.012", 0], "iron_black", 1.0, 35, when="holes > 1"), pot(["-w / 2 + 0.30 + (w - 0.62 - cw_) * 2.5 / holes", "top_ + 0.012", 0], "iron_black", 0.95, False, when="holes > 2"), pot(["-w / 2 + 0.30 + (w - 0.62 - cw_) * 3.5 / holes", "top_ + 0.012", 0], "copper", 0.9, when="holes > 3")])],
    dict(hf="max(h, top_ + 0.7)", mw="min(0.40, w * 0.26)", cw_="flue ? 0.36 : 0.02", cd_="min(0.34, d * 0.5)", ws_="w - 0.46 - mw", nw="max(2, round((ws_ - 0.12) / 0.09))"), mount=0, against="inside", clear=dict(front=0.9), over=0.06, lights=[dict(at=["-w / 2 + 0.16 + mw / 2", "top_ - 0.22", "d / 2"], lumens=260, kelvin=2000, when="lit")], anchors=[anchor("cook", "stand", [0, 0, "d / 2 + 0.5"], 180), anchor("top", "surface", ["-cw_ / 2", "top_ + 0.012", 0])], facts=[fact("rings", "Bocas", "Rings", "holes")])
stove["params"][2]["still"] = True if False else stove["params"][2].get("still")
stove["params"] = [{k: v for k, v in p.items() if v is not None} for p in stove["params"]]
for p in stove["parts"]:
    if p.get("let") is None:
        p.pop("let", None)

# ------------------------------------------------------------------ the tiled stove
FACE_ = [("front", "nx", "d / 2 - 0.02", 0), ("left", "nz", "w / 2 - 0.02", -90), ("right", "nz", "w / 2 - 0.02", 90)]
def tiles_on(y0, rows, inset, m="tile", when=None):
    """Tiles on the front and both sides of the body between y0 and y0 + rows * th: each a small cushion with a raised edge."""
    out = []
    for _, n, off, turn in FACE_:
        px = "pw" if turn == 0 else "pd"
        half = "w / 2" if turn == 0 else "d / 2"
        u = f"-({half} - {inset}) + {px}_ * (c_ + 0.5)"
        at = [u, f"({y0}) + th * (r_ + 0.5)", f"{off} - {inset} + 0.012"] if turn == 0 else [f"{'-' if turn < 0 else ''}({off} - {inset} + 0.012)", f"({y0}) + th * (r_ + 0.5)", u]
        let = {"c_": f"i % {n}", "r_": f"floor(i / {n})", "pw_": f"(w - 2 * {inset}) / nx", "pd_": f"(d - 2 * {inset}) / nz"}
        free = "!(TURN && r_ >= dr0 && r_ < dr1 && c_ >= dc0 && c_ < dc1)" if turn == 0 else None
        cond = " && ".join(q for q in (when, "(r_ < dr0 || r_ >= dr1 || c_ < dc0 || c_ >= dc1)" if turn == 0 else None) if q) or None
        size = [f"{px}_ - 0.005", "th - 0.005", 0.024]
        out += [box(size[0], size[1], size[2], [at[0], f"({y0}) + th * r_ + 0.0025", at[2]], m, ALL, turn=[0, turn, 0] if turn else None, round=0.008, count=f"{n} * ({rows})", let=let, when=cond)]
        rim_ = [("dish", 0.0), ]
        out += [lathe([[f"min({px}_, th) * 0.36", 0], [f"min({px}_, th) * 0.38", 0.006], [f"min({px}_, th) * 0.34", 0.009], [f"min({px}_, th) * 0.30", 0.004], [f"min({px}_, th) * 0.12", 0.0022], [0, 0.0018]], [at[0], at[1], f"{at[2]} + 0.0115"] if turn == 0 else [f"{at[0]} {'-' if turn < 0 else '+'} 0.0115", at[1], at[2]], m, NEAR, turn=[90, turn, 0], count=f"{n} * ({rows})", let=let, when=f"({cond}) && relief == 1" if cond else "relief == 1"),
                plaque(f"min({px}_, th) * 0.80", f"min({px}_, th) * 0.80", [at[0], at[1], f"{at[2]} + 0.0145"] if turn == 0 else [f"{at[0]} {'-' if turn < 0 else '+'} 0.0145", at[1], at[2]], m, "rosette", turn=[0, turn, 0], lv=NEAR, count=f"{n} * ({rows})", let=let, when=f"({cond}) && relief == 2" if cond else "relief == 2")]
    return out


CORN = [["-cz_", 0], [0, 0], ["0.012", 0.010], ["0.020", 0.034], ["0.046", 0.052], ["0.050", 0.070], ["0.044", 0.082], ["-cz_", 0.082]]
def round_block(points, y, m, inset, lv=MID, up=False, **k):
    """A moulding round the front and both sides of the body."""
    x, z = f"w / 2 - ({inset})", f"d / 2 - ({inset})"
    high = 0.082
    pts = [[f"({a}) - 0", f"{b} - {high / 2}"] for a, b in points]
    return part("tube", m, lv, [0, f"({y}) + {high / 2}", 0], points=[[a.replace("cz_", "0.02") if isinstance(a, str) else a, b] for a, b in pts], path=[[f"-({x})", 0, "-d / 2 + 0.06"], [f"-({x})", 0, z], [x, 0, z], [x, 0, "-d / 2 + 0.06"]], **k)


tiled = recipe("stove_tiled", "Tiled stove", M + "body 60 cm to 1.20 m wide, 50 to 80 cm deep and 1.40 to 2.60 m high, tiles of 18 to 24 cm, fire door of 30 by 30 cm, seat 40 to 45 cm high", ["w + (seat ? 0.70 : 0)", "h", "d + 0.02"],
    [W(0.9, 0.6, 1.6), D(0.72, 0.5, 1.2), H(2.1, 1.3, 3.2), length("tile_", "Tamanho do azulejo", "Size of a tile", 0.2, 0.14, 0.3, step=0.01), choice("relief", "Relevo", "Relief", "dish", ("plain", "Liso", "Plain"), ("dish", "Côncavo", "Dished"), ("rose", "Rosa", "Rose")), switch("seat", "Banco ao lado", "Seat beside it", True), LIT, stuff("tile", "Cerâmica", "Tile", "glaze_moss", "glaze ceramic"), stuff("iron", "Porta", "Door", "iron_black", "metal"), stuff("foot", "Base", "Base", "limestone_grey", "stone wall masonry")],
    [box("w - 0.05", "ym", "d - 0.19", [0, 0.01, -0.085], "undercoat_grey", ALL), box("w - 0.14", "h - ym - 0.04", "d - 0.09", [0, "ym", -0.035], "undercoat_grey", ALL), box("w + 0.03", 0.16, "d + 0.0", [0, 0, 0], "foot", ALL, round=0.012),
     tiles_on("0.16", "nl", 0.0), tiles_on("ym + 0.05", "nu", 0.05),
     # string between the lower and the upper part, cornice, a crest over it
     box("w + 0.02", 0.05, "d - 0.02", [0, "ym", 0.0], "tile", ALL, round=0.016), box("w - 0.06", 0.03, "d - 0.06", [0, "h - 0.15", -0.01], "tile", MID, round=0.010), box("w - 0.02", 0.055, "d - 0.03", [0, "h - 0.12", -0.005], "tile", ALL, round=0.020), box("w + 0.03", 0.040, "d - 0.0", [0, "h - 0.066", 0], "tile", ALL, round=0.014), box("w - 0.06", 0.026, "d - 0.05", [0, "h - 0.026", -0.01], "tile", MID, round=0.010),
     *running("w - 0.10", 0.052, [0, "h - 0.119", "d / 2 - 0.018"], "tile", "egg_dart", "0.008", layers=2, lv=NEAR), raised("w * 0.42", "w * 0.42", [0, "ym + 0.05 + nu * th - w * 0.24", "d / 2 - 0.048 + 0.01"], "tile", "shell_head", "0.03", when="nu > 3 && w > 5") if False else [],
     # the fire door with its glass, an ash door under it
     box("dw_", "dh_", 0.03, ["dx_", "dy_", "d / 2 - 0.012"], "iron", ALL, round=0.005, holes=None) if False else [], prism(0.03, [["-dw_ / 2", 0, 0.01], ["dw_ / 2", 0, 0.01], ["dw_ / 2", "dh_", 0.01], ["-dw_ / 2", "dh_", 0.01]], ["dx_", "dy_", "d / 2 - 0.005"], "iron", ALL, holes=[[["-dw_ / 2 + 0.045", 0.045], ["dw_ / 2 - 0.045", 0.045], ["dw_ / 2 - 0.045", "dh_ - 0.045"], ["-dw_ / 2 + 0.045", "dh_ - 0.045"]]], round=0.004),
     box("dw_ - 0.06", "dh_ - 0.06", 0.004, ["dx_", "dy_ + 0.03", "d / 2 - 0.004"], "glass", MID), box("dw_ - 0.05", "dh_ - 0.05", 0.006, ["dx_", "dy_ + 0.025", "d / 2 - 0.17"], "soot_wall", MID), *[box(a, b, 0.15, [f"dx_ + ({x})", f"dy_ + ({y})", "d / 2 - 0.095"], "brick_fire", MID, count=2) for a, b, x, y in ((0.012, "dh_ - 0.05", f"{sg} * (dw_ / 2 - 0.025)", 0.025), ("dw_ - 0.05", 0.012, 0, "0.025 + i * (dh_ - 0.062)"))],
     embers("dx_", "dy_ + 0.040", "d / 2 - 0.085", "dw_ - 0.10", 0.10, 10), logs("dx_", "dy_ + 0.05", "d / 2 - 0.09", "dw_ - 0.10", 3, 0.022), blaze("dx_", "dy_ + 0.06", "d / 2 - 0.085", "dw_ * 0.62", "dh_ * 0.80", 3, 0.05),
     tube(0.007, [[0, -0.05, 0], [0, -0.05, 0.03], [0, 0.05, 0.03], [0, 0.05, 0]], ["dx_ + dw_ / 2 - 0.022", "dy_ + dh_ / 2", "d / 2 + 0.008"], "brass", NEAR, bend=0.012), cyl(0.008, 0.06, ["dx_ - dw_ / 2 - 0.002", "dy_ + 0.05 + i * (dh_ - 0.16)", "d / 2 + 0.006"], "iron", NEAR, count=2), lathe([[0.03, 0], [0.03, 0.006], [0.012, 0.010], [0.010, 0.016], [0, 0.017]], ["dx_", "dy_ - 0.03", "d / 2 - 0.0"], "brass", NEAR, turn=[90, 0, 0], when="false") if False else [],
     # over it a warming niche behind a pierced door
     box("dw_ - 0.015", "(dr1 - dr0) * th - 0.008", 0.02, ["dx_ * (w - 0.10) / w", "ym + 0.05 + dr0 * th + 0.004", "d / 2 - 0.058"], "iron", ALL, round=0.004), *raised("dw_ - 0.09", "(dr1 - dr0) * th - 0.08", ["dx_ * (w - 0.10) / w", "ym + 0.05 + (dr0 + dr1) / 2 * th", "d / 2 - 0.0475"], "brass", "diaper", 0.006, layers=2, u=(0, 0.75), v=(0, 0.75), lv=MID), ball(0.011, ["dx_ + dw_ / 2 - 0.055", "ym + 0.05 + (dr0 + dr1) / 2 * th", "d / 2 - 0.035"], "brass", NEAR),
     # the seat: a warm bench of the same tile, a board on it
     on("seat", [box(0.62, 0.36, "d - 0.10", ["w / 2 + 0.345", 0.02, -0.04], "undercoat_grey", ALL), box(0.66, 0.10, "d - 0.05", ["w / 2 + 0.345", 0, -0.02], "foot", ALL, round=0.010), box("0.63 / ns_ - 0.005", 0.255, 0.022, ["w / 2 + 0.03 + 0.63 * (i + 0.5) / ns_", 0.105, "d / 2 - 0.085"], "tile", ALL, round=0.008, count="ns_"), box("(d - 0.13) / nb_ - 0.005", 0.255, 0.022, ["w / 2 + 0.655", 0.105, "-d / 2 + 0.03 + (d - 0.13) * (i + 0.5) / nb_"], "tile", ALL, round=0.008, count="nb_", turn=[0, 90, 0]), box(0.69, 0.045, "d - 0.04", ["w / 2 + 0.35", 0.375, -0.02], "oak_natural", ALL, round=0.012)])],
    dict(nx="max(2, round(w / tile_))", nz="max(2, round(d / tile_))", nl="max(2, round((h * 0.46 - 0.16) / tile_))", nu="max(2, round((h - 0.20 - h * 0.46) / tile_))", th="(h - 0.16 - 0.05 - 0.155) / (nl + nu)", ym="0.16 + nl * th", dc0="max(0, floor((nx - 2) / 2))", dc1="dc0 + min(2, nx)", dr0="1", dr1="min(nl, 1 + max(1, round(0.36 / th)))", dw_="(dc1 - dc0) * w / nx", dh_="(dr1 - dr0) * th", dx_="-w / 2 + w / nx * (dc0 + dc1) / 2", dy_="0.16 + dr0 * th", ns_="max(2, round(0.63 / tile_))", nb_="max(2, round((d - 0.13) / tile_))"),
    mount=0, against="inside", clear=dict(front=0.9), over=0.07, lights=[dict(at=["dx_", "dy_ + dh_ / 2", "d / 2 + 0.05"], lumens=240, kelvin=2000, when="lit")], anchors=[anchor("sit", "sit", ["w / 2 + 0.35", 0.42, 0.05], 0)], facts=[fact("tiles", "Azulejos", "Tiles", "(nx + 2 * nz) * (nl + nu) - (dc1 - dc0) * (dr1 - dr0)")])
# the body stands left when there is a seat, so that the whole is in the middle of its box
for p in tiled["parts"]:
    p["at"] = [f"({p['at'][0]}) - (seat ? 0.35 : 0)", *p["at"][1:]]
tiled["lights"][0]["at"][0] = "dx_ - (seat ? 0.35 : 0)"
tiled["anchors"][0]["at"][0] = "w / 2 + 0.35 - 0.35"

# ------------------------------------------------------------------ the iron stove
BELLY = [(0.150, 0.0), (0.165, 0.012), (0.165, 0.045), (0.150, 0.055), (0.140, 0.075), (0.150, 0.11), (0.190, 0.18), (0.215, 0.26), (0.222, 0.30), (0.222, 0.315), (0.232, 0.318), (0.232, 0.335), (0.222, 0.338), (0.218, 0.37), (0.190, 0.45), (0.158, 0.52), (0.146, 0.56), (0.150, 0.575), (0.205, 0.585), (0.210, 0.592), (0.210, 0.603), (0.195, 0.610), (0, 0.612)]
K = "rs"
ironst = recipe("stove_iron", "Iron stove", M + "pot-bellied stove of 35 to 55 cm across and 80 cm to 1.20 m high on legs of 12 to 20 cm, pipe of 12 to 15 cm; box stove of 50 to 90 cm by 45 to 60 cm", ["bw_ + 0.04", "ht", "bd_ + (elbow ? 0.12 : 0.02)"],
    [length("w", "Largura do corpo", "Width of the body", 0.46, 0.34, 0.9, "x"), H(2.3, 1.3, 4, "Altura do cano", "Height of the pipe"), length("tall", "Altura da estufa", "Height of the stove", 0.95, 0.6, 1.3), choice("form", "Tipo", "Kind", "pot", ("pot", "Bojuda", "Pot-bellied"), ("parlour", "De sala, com janelas", "Parlour stove, with windows")), switch("elbow", "Cano sai pela parede", "Pipe turns to the wall", True), LIT, stuff("iron", "Ferro", "Iron", "iron_black_lead", "metal paint"), stuff("trim", "Frisos", "Trim", "chrome", "metal")],
    [# pot-bellied: turned in one, ribbed over its belly
     on("form == 0", [lathe([[f"rs * {num(a / 0.232)}", f"yb + bh * {num(b / 0.612)}"] for a, b in BELLY], [0, 0, 0], "iron", MID), *[skin([[f"rs * {num(a / 0.232)} + 0.001", f"yb + bh * {num(b / 0.612)}", 0] for a, b in BELLY[lo:hi]], [[0.006, 0.007]] * (hi - lo), [0, 0, 0], "iron", NEAR, count=16, turn=[0, "i * 22.5 + 11.25", 0], steps=2, around=6) for lo, hi in ((5, 9), (12, 16))],
        *[skin([[f"rs * 0.52", "yb + 0.03", 0], ["rs * 0.80", "yb - 0.01", 0], ["rs * 0.86", "yb * 0.5", 0], ["rs * 0.80", "0.03", 0], ["rs * 1.0", "0.008", 0]], [[0.026, 0.020], [0.024, 0.018], [0.016, 0.014], [0.014, 0.014], [0.020, 0.010]], [0, 0, 0], "iron", MID, count=4, turn=[0, "i * 90 + 45", 0], steps=4, around=8)],
        # door on the belly, a wheel that lets in the draught, ash door below
        shell(5, [[f"(rs * {num(r)} + 0.012) * {num(A_(a))}", f"yb + bh * {num(y)}", f"(rs * {num(r)} + 0.012) * {num(B_(a))}"] for r, y in ((0.75, 0.24), (0.88, 0.34), (0.95, 0.44)) for a in (-24, -12, 0, 12, 24)], 0.014, [0, 0, 0], "iron", MID, steps=2), lathe([[0.036, 0], [0.036, 0.006], [0.030, 0.009], [0.012, 0.009], [0.010, 0.018], [0, 0.020]], [0, "yb + bh * 0.335", "rs * 0.89 + 0.010"], "trim", NEAR, turn=[78, 0, 0]), box(0.007, 0.024, 0.0016, ["0.022 * sin(i * 60)", "yb + bh * 0.335 + 0.022 * cos(i * 60) - 0.012", "rs * 0.89 + 0.0185"], "mica_glow", NEAR, count=6, turn=[0, 0, "-i * 60"], when="lit"),
        lathe([["rs + 0.030", 0.0], ["rs + 0.036", 0.006], ["rs + 0.030", 0.012], ["rs + 0.024", 0.006], ["rs + 0.030", 0.0]], [0, "yb + bh * 0.52", 0], "trim", MID), box(0.012, 0.012, 0.035, ["(rs + 0.010) * sin(i * 90 + 45)", "yb + bh * 0.52", "(rs + 0.010) * cos(i * 90 + 45)"], "trim", NEAR, count=4, turn=[0, "i * 90 + 45", 0]), box("rs * 0.7", 0.07, 0.03, [0, "yb + 0.012", "rs * 0.66"], "iron", MID, round=0.004), ball(0.011, [0, "yb + 0.047", "rs * 0.66 + 0.022"], "trim", NEAR), lathe([[0.07, 0], [0.07, 0.006], [0.05, 0.012], [0, 0.013]], [0, "yb + bh", "rs * 0.35"], "iron", NEAR), tube(0.004, [[-0.05, 0, 0], [-0.05, 0.02, 0], [0.05, 0.02, 0], [0.05, 0, 0]], [0, "yb + bh + 0.010", "rs * 0.35"], "trim", NEAR, bend=0.01)]),
     # the parlour stove: a box with moulded top and foot, windows of mica in its doors
     on("form == 1", [box("w", "bh - 0.10", "bd_ * 0.86", [0, "yb + 0.05", 0], "iron", ALL, round=0.010), box("w + 0.03", 0.05, "bd_ * 0.86 + 0.03", [0, "yb", 0], "iron", ALL, round=0.016), box("w + 0.03", 0.022, "bd_ * 0.86 + 0.03", [0, "yb + bh - 0.05", 0], "iron", ALL, round=0.008), box("w - 0.02", 0.028, "bd_ * 0.86 - 0.02", [0, "yb + bh - 0.028", 0], "iron", MID, round=0.010),
        prism(0.022, [["-w * 0.42", 0, 0.01], ["w * 0.42", 0, 0.01], ["w * 0.42", "bh - 0.24", 0, "w * 0.10"], ["-w * 0.42", "bh - 0.24"]], [0, "yb + 0.10", "bd_ * 0.43 + 0.008"], "iron", ALL, round=0.004, holes=[[[f"-w * 0.36 + w * 0.255 * {k}", 0.05], [f"-w * 0.36 + w * 0.255 * {k} + w * 0.21", 0.05], [f"-w * 0.36 + w * 0.255 * {k} + w * 0.21", "bh - 0.28"], [f"-w * 0.36 + w * 0.255 * {k}", "bh - 0.28"]] for k in range(3)]), box("w * 0.76", "bh - 0.30", 0.004, [0, "yb + 0.14", "bd_ * 0.43 + 0.004"], ["mica_glow", "glass_smoke"], MID, pick="lit ? 0 : 1"), box("w * 0.80", 0.008, 0.006, [0, "yb + 0.14 + (bh - 0.36) * (i + 0.5) / 2", "bd_ * 0.43 + 0.018"], "trim", NEAR, count=2),
        *raised("w * 0.62", "w * 0.62", [0, "yb + bh + w * 0.26 - 0.01", "0"], "iron", "palmette", "0.02", lv=MID), box("w * 0.7", 0.014, 0.05, [0, "yb + bh - 0.004", 0.0], "iron", MID, round=0.004), tube(0.010, [["-w / 2 - 0.0", 0, 0], ["-w / 2 - 0.0", 0, 0.06], ["w / 2 + 0.0", 0, 0.06], ["w / 2 + 0.0", 0, 0]], [0, "yb + 0.02", "bd_ * 0.43 + 0.012"], "trim", MID, bend=0.02),
        skin([[0, "yb + 0.01", 0], [0.03, "yb * 0.6", 0.03], [0.012, 0.03, 0.012], [0.035, 0.008, 0.035]], [[0.030, 0.026], [0.018, 0.016], [0.014, 0.014], [0.020, 0.010]], [f"{sx} * (w / 2 - 0.04)", 0, "(i < 2 ? -1 : 1) * (bd_ * 0.43 - 0.04)"], "iron", MID, count=4, turn=[0, "i == 3 ? 0 : i == 2 ? -90 : i == 0 ? 180 : 90", 0], steps=3, around=8)]),
     # the pipe with its rings
     cyl(0.062, "pt_ - yb - bh + 0.02", [0, "yb + bh - 0.01", "pz_"], "iron", ALL), *[lathe([[0.062, 0], [0.069, 0.003], [0.069, 0.020], [0.062, 0.023]], [0, f"yb + bh + ({y})", "pz_"], "iron", MID) for y in ("0.0", "(pt_ - yb - bh) * 0.5", "pt_ - yb - bh - 0.04")], box(0.05, 0.008, 0.012, [0, "yb + bh + 0.22", "pz_ + 0.075"], "trim", NEAR, round=0.003), cyl(0.004, 0.03, [0, "yb + bh + 0.209", "pz_ + 0.062"], "trim", NEAR, turn=[90, 0, 0]),
     on("elbow", [tube(0.062, [[0, "pt_ - 0.02", "pz_"], [0, "ht - 0.08", "pz_"], [0, "ht - 0.08", "-bd_ / 2 - 0.05"]], [0, 0, 0], "iron", ALL, bend=0.10), lathe([[0.063, 0], [0.105, 0.0], [0.108, 0.006], [0.066, 0.016]], [0, "ht - 0.08", "-bd_ / 2 - 0.048"], "trim", MID, turn=[90, 0, 0])])],
    dict(rs="w / 2 - 0.036", bw_="w + 0.0", bd_="form == 0 ? w : max(0.36, w * 0.72)", yb="clamp(tall * 0.17, 0.10, 0.2)", bh="tall - yb", pz_="form == 0 ? -rs * 0.25 : -bd_ * 0.16", ht="max(h, tall + 0.4)", pt_="elbow ? ht - 0.20 : ht"), mount=0, fixed="z", clear=dict(front=0.8), over=0.09, lights=[dict(at=[0, "yb + bh * 0.4", "bd_ / 2 + 0.05"], lumens=160, kelvin=1900, when="lit")], facts=[fact("pipe", "Cano", "Pipe", "ht - tall", "m")])

# ------------------------------------------------------------------ the hearth in the floor
irori = recipe("irori", "Sunken hearth", M + "pit of 70 cm to 1.10 m a side and 30 to 40 cm deep in a wooden rim of 10 to 12 cm, ash of 15 to 25 cm, hook hung over it from the beams, straw seats of 50 to 60 cm", ["w", "h", "d"],
    [W(2.6, 2.0, 5), D(2.4, 2.0, 5), H(2.3, 1.6, 4, "Altura da viga do gancho", "Height of the beam above"), length("pit", "Tamanho da fogueira", "Size of the hearth", 0.9, 0.6, 1.4), count("seats", "Assentos de palha", "Straw seats", 4, 0, 4), LIT, stuff("boards", "Tábuas", "Boards", "oak_smoked", "wood"), stuff("rim", "Moldura", "Rim", "walnut_warm", "wood"), stuff("iron", "Ferro", "Iron", "iron_black", "metal")],
    [# a boarded floor round the pit
     *[box("i < nb_ ? w : w", 0.03, 0.001, [0, 0, 0], "boards", FAR, when="false") for _ in ()],
     *[box(a, 0.09, b, [x, 0, z], "boards", FAR, hide="bottom") for a, b, x, z in (("w", "(d - pit) / 2", 0, "-(d + pit) / 4"), ("w", "(d - pit) / 2", 0, "(d + pit) / 4"), ("(w - pit) / 2", "pit", "-(w + pit) / 4", 0), ("(w - pit) / 2", "pit", "(w + pit) / 4", 0))],
     box("w", 0.09, "(d - pit) / 2 / nb_ - 0.0015", [0, 0, f"{sg.replace('i ==', 'floor(i / nb_) ==')} * (pit / 2 + (d - pit) / 2 * ((i % nb_) + 0.5) / nb_)"], "boards", MID, count="2 * nb_", round=0.002, hide="bottom"), box("(w - pit) / 2", 0.09, "pit / np_ - 0.0015", [f"{sg.replace('i ==', 'floor(i / np_) ==')} * (w + pit) / 4", 0, "-pit / 2 + pit * ((i % np_) + 0.5) / np_"], "boards", MID, count="2 * np_", round=0.002, hide="bottom"),
     *[box("i < 2 ? pit + 0.0 : 0.10", 0.035, "i < 2 ? 0.10 : pit - 0.20", ["i < 2 ? 0 : (i == 2 ? -1 : 1) * (pit / 2 - 0.05)", 0.085, "i < 2 ? (i == 0 ? -1 : 1) * (pit / 2 - 0.05) : 0"], "rim", ALL, count=4, round=0.004)], *[box("i < 2 ? pit - 0.18 : 0.02", 0.09, "i < 2 ? 0.02 : pit - 0.20", ["i < 2 ? 0 : (i == 2 ? -1 : 1) * (pit / 2 - 0.10)", 0.0, "i < 2 ? (i == 0 ? -1 : 1) * (pit / 2 - 0.10) : 0"], "brick_fire", MID, count=4)],
     # ash, raked in rings; embers and a little fire in the middle
     shell(7, [[f"(pit / 2 - 0.10) * {num(-1 + c / 3)}", f"{num(0.045 + 0.022 * math.exp(-((c - 3) ** 2 + (r - 3) ** 2) / 2.2))}", f"(pit / 2 - 0.10) * {num(1 - r / 3)}"] for r in range(7) for c in range(7)], 0.02, [0, 0, 0], "ash_fine", MID, steps=2, hide="bottom back"), *[lathe([[f"pit * {num(q)} - 0.006", 0], [f"pit * {num(q)}", 0.0055], [f"pit * {num(q)} + 0.006", 0]], [0, 0.0505 + 0.012 * (0.36 - q) * 4 * 0.35, 0], "ash_fine", NEAR) for q in (0.23, 0.265, 0.30, 0.335)],
     embers(0, 0.062, 0, "pit * 0.26", "pit * 0.26", 16), cyl(0.013, 0.24, ["0.06 * sin(i * 72)", "0.085 - 0.12", "0.06 * cos(i * 72)"], "bark", MID, count=5, turn=[78, "i * 72", 0]), blaze(0, 0.075, 0, "pit * 0.16", 0.20, 3, 0.05),
     # trivet
     lathe([["pit * 0.15 - 0.006", 0], ["pit * 0.15 + 0.006", 0], ["pit * 0.15 + 0.006", 0.007], ["pit * 0.15 - 0.006", 0.007], ["pit * 0.15 - 0.006", 0]], [0, 0.165, 0], "iron", MID), cyl(0.005, 0.12, ["pit * 0.15 * sin(i * 120)", 0.05, "pit * 0.15 * cos(i * 120)"], "iron", MID, count=3),
     # the hook: a bamboo tube on a rope, a rod in it, a fish of wood that holds the height
     cyl(0.026, "h - yk - 0.52", [0, "yk + 0.50", 0], "bamboo_dry" if False else "oak_natural", ALL), *[lathe([[0.026, -0.006], [0.030, 0], [0.026, 0.006]], [0, f"yk + 0.50 + (h - yk - 0.52) * {q}", 0], "oak_natural", NEAR) for q in (0.12, 0.36, 0.60, 0.84)], cyl(0.007, "0.60", [0, "yk + 0.02", 0], "iron", ALL), tube(0.007, [[0, 0.04, 0], [0, 0, 0], [0.028, -0.03, 0], [0, -0.055, 0], [-0.026, -0.035, 0]], [0, "yk", 0], "iron", MID, bend=0.02), tube(0.006, [[0, "h - 0.02", 0], [0.02, "h - 0.06", 0], [-0.02, "h - 0.10", 0], [0, "h - 0.14", 0]], [0, 0, 0], "rope_sisal", NEAR),
     skin([[-0.13, 0.0, 0], [-0.09, 0.005, 0], [-0.02, 0.012, 0], [0.05, 0.008, 0], [0.09, 0.0, 0], [0.11, 0.0, 0], [0.145, 0.0, 0]], [[0.004, 0.006], [0.020, 0.013], [0.030, 0.016], [0.022, 0.014], [0.010, 0.010], [0.018, 0.007], [0.030, 0.003]], [0.05, "yk + 0.40", 0], "walnut_warm", MID, steps=3, around=10, turn=[0, 0, 10]),
     kettle([0, "yk - 0.285", 0], "iron", 1.05, 30),
     # seats of plaited straw
     *[lathe([[0, 0], ["0.27", 0], [0.285, 0.018], [0.27, 0.036], *[q for k in range(6, 0, -1) for q in ([0.27 * k / 6 - 0.006, 0.040], [0.27 * k / 6 - 0.0225, 0.0335])], [0, 0.038]], ["i == 0 ? 0 : i == 1 ? 0 : (i == 2 ? -1 : 1) * min(pit / 2 + 0.36, w / 2 - 0.29)", 0.09, "(i == 0 ? 1 : i == 1 ? -1 : 0) * min(pit / 2 + 0.36, d / 2 - 0.29)"], "straw_gold", MID, count="seats")]],
    dict(nb_="max(2, round((d - pit) / 2 / 0.2))", np_="max(2, round(pit / 0.2))", yk="0.62"), mount=0, clear=dict(front=0.6), over=0.03, lights=[dict(at=[0, 0.35, 0], lumens=260, kelvin=2000, when="lit")], anchors=[anchor("kneel", "sit", [0, 0.13, "pit / 2 + 0.36"], 180)], facts=[fact("hearth", "Fogueira", "Hearth", "(pit - 0.2) * (pit - 0.2)", "m2")])

# ------------------------------------------------------------------ the clay oven
tandoor = recipe("tandoor", "Clay oven", M + "jar of 50 to 80 cm at the belly and 60 cm to 1 m high, mouth of 25 to 40 cm, walls of 3 to 5 cm, set in clay or in a tiled block of 80 cm to 1.10 m", ["w", "h", "w"],
    [W(0.86, 0.6, 1.4), H(0.84, 0.55, 1.2), choice("form", "Bloco", "Block", "clay", ("clay", "Barro redondo", "Round clay"), ("tiled", "Quadrado, com azulejo", "Square, tiled")), LIT, count("breads", "Pães na parede", "Breads on the wall", 5, 0, 10), switch("lid", "Tampa ao lado", "Lid beside it", True), stuff("clay", "Barro", "Clay", "mud_plaster", "wall clay plaster"), stuff("tile", "Azulejo", "Tile", "azulejo_star", "azulejo hydraulic ceramic", "form == 1")],
    [on("form == 0", lathe([["w / 2 - 0.02", 0], ["w / 2", 0.03], ["w / 2 - 0.005", "h * 0.45"], ["w / 2 - 0.05", "h * 0.80"], ["mr + 0.12", "h - 0.055"], ["mr + 0.055", "h - 0.03"]], [0, 0, 0], "clay", ALL)), on("form == 1", [box("w - 0.02", "h - 0.10", "w - 0.02", [0, 0.05, 0], "tile", ALL, joined=True), box("w", 0.06, "w", [0, 0, 0], "clay", ALL, round=0.012), prism(0.05, [["-w / 2", "-w / 2"], ["w / 2", "-w / 2"], ["w / 2", "w / 2"], ["-w / 2", "w / 2"]], [0, "h - 0.045", 0], "limestone_grey", ALL, turn=[90, 0, 0], round=0.008, holes=[[[f"(mr + 0.04) * {num(a)}", f"(mr + 0.04) * {num(b)}"] for a, b in cuts(20)]])]),
     # the jar: a thick rounded mouth, dark inside
     lathe([["mr + 0.065", "h - 0.05"], ["mr + 0.055", "h - 0.018"], ["mr + 0.030", "h"], ["mr + 0.004", "h - 0.012"], ["mr", "h - 0.05"], ["mr + 0.05", "h - 0.20"], ["rb_", "h * 0.42"], ["rb_ - 0.03", 0.16], ["rb_ - 0.10", 0.10], [0, 0.09]], [0, 0, 0], "clay", MID), lathe([["mr - 0.0015", "h - 0.06"], ["mr + 0.047", "h - 0.20"], ["rb_ - 0.003", "h * 0.42"], ["rb_ - 0.033", 0.165], [0, 0.105]], [0, 0, 0], "soot_wall", NEAR),
     box(0.004, "0.05 + 0.09 * rand(i)", 0.0018, ["(mr + 0.058) * sin(i * 47)", "h - 0.075 - 0.05 * rand(i + 3)", "(mr + 0.058) * cos(i * 47)"], "shadow_gap", NEAR, count=0),
     embers(0, 0.11, 0, "rb_ * 1.2", "rb_ * 1.2", 22), blaze(0, 0.13, 0, "rb_ * 0.8", "h * 0.66", 3, 0.10),
     # flat breads that stick to the wall inside
     puff(0.17, 0.025, 0.12, ["(rb_ - 0.02 - 0.03) * sin(i * 360 / max(1, breads) + 20)", "h * 0.58 + 0.05 * (i % 2)", "(rb_ - 0.02 - 0.03) * cos(i * 360 / max(1, breads) + 20)"], "food_bread" if False else "food_bread", NEAR, count="breads", turn=[84, "i * 360 / max(1, breads) + 20", 0], round=0.01),
     # hooks that stand in the mouth, the lid leaning on the block
     tube(0.004, [[0, 0, 0], [0, "h * 0.62", "mr * 0.7"], [0, "h * 0.62 + 0.10", "mr * 0.7 + 0.02"], [0, "h * 0.62 + 0.135", "mr * 0.7 - 0.01"], [0, "h * 0.62 + 0.10", "mr * 0.7 - 0.022"]], [f"{sg} * 0.05", "h * 0.40", 0], "steel", MID, count=2, bend=0.012, turn=[0, "i * 40 + 70", 0]),
     on("lid", [lathe([[0, 0], ["mr + 0.02", 0], ["mr + 0.02", 0.014], ["mr - 0.01", 0.026], [0.03, 0.036], [0.022, 0.060], [0.030, 0.072], [0.022, 0.082], [0, 0.084]], ["-w / 2 + 0.03", "mr * 0.98", "w / 2 - 0.02"], "clay", MID, turn=[72, -35, 0])]) if False else lathe([[0, 0], ["mr + 0.02", 0], ["mr + 0.02", 0.014], ["mr - 0.01", 0.026], [0.03, 0.036], [0.022, 0.060], [0.030, 0.072], [0.022, 0.082], [0, 0.084]], ["w * 0.24", "h - 0.018", "-w * 0.22"], "clay", MID, when="lid && form == 1 && w > 0.8")],
    dict(mr="clamp(w * 0.19, 0.12, 0.22)", rb_="min(w / 2 - 0.09, mr + 0.16)"), mount=0, fixed="z", clear=dict(front=0.8), over="0.012 + (form == 1 ? 0.07 : 0) + h * 0.16 + 0.05", lights=[dict(at=[0, "h * 0.7", 0], lumens=140, kelvin=1900, when="lit")], facts=[fact("mouth", "Boca", "Mouth", "2 * mr", "m")])
for p in tandoor["parts"]:
    pass
tandoor["parts"] = [p for p in tandoor["parts"] if p.get("count") != 0]

# ------------------------------------------------------------------ the great hearth of a medieval kitchen
hearth = recipe("hearth_kitchen", "Kitchen hearth", M + "opening of 1.60 to 4 m by 1.40 to 2 m, 80 cm to 1.40 m deep, arch or beam of stone, hood above; spit of 1.20 to 2 m on two racks, cauldron of 30 to 60 cm on a crane", ["w", "ht", "d"],
    [W(2.9, 1.8, 5), D(1.15, 0.8, 1.8), H(3.0, 2.2, 5), length("open_", "Altura do vão", "Height of the opening", 1.55, 1.2, 2.4), choice("head", "Verga", "Head", "arch", ("arch", "Arco de pedra", "Stone arch"), ("beam", "Viga de madeira", "Timber beam")), LIT, switch("spit", "Espeto com suportes", "Spit on racks", True), switch("crane", "Caldeirão no guindaste", "Cauldron on a crane", True), stuff("body", "Pedra", "Stone", "castle_squared_grey" if False else "castle_grey", "masonry stone wall brick"), stuff("beam", "Viga", "Beam", "oak_smoked", "wood", "head == 1"), stuff("iron", "Ferro", "Iron", "iron_forged", "metal")],
    [# piers, back, the head and the hood that narrows upwards
     box("pw", "open_ + 0.02", "d - 0.10", [f"{sg} * (w / 2 - pw / 2)", 0, -0.05], "body", ALL, count=2, joined=True), box("w - 0.02", "ht - 0.02", 0.12, [0, 0, "-d / 2 + 0.06"], "body", ALL, joined=True), box("w - 2 * pw", "open_ + 0.3", 0.01, [0, 0.02, "-d / 2 + 0.124"], "soot_wall", MID), box("0.01", "open_", "d - 0.24", [f"{sg} * (w / 2 - pw - 0.004)", 0.02, -0.02], "soot_wall", NEAR, count=2, when="false") if False else [],
     prism("d - 0.10", [["w / 2", "open_"], ["w / 2", "open_ + 0.40"], ["-w / 2", "open_ + 0.40"], ["-w / 2", "open_"], ["-w / 2 + pw - 0.02", "open_"]] + [[f"-(w / 2 - pw + 0.02) * {num(B_(a))}", f"open_ - 0.0 + rise * {num(A_(a) )}"] for a in range(15, 180, 15)] + [["w / 2 - pw + 0.02", "open_"]], [0, 0, -0.05], "body", ALL, when="head == 0", joined=True) if False else [],
     *[box("w - 0.0", 0.34, 0.30, [0, "open_", "d / 2 - 0.25"], "beam", ALL, when="head == 1", round=0.02), box("w", 0.12, "d - 0.42", [0, "open_ + 0.0", -0.21 + 0.0], "body", MID, when="head == 1")],
     on("head == 0", [prism("d - 0.10", [["-w / 2", 0], [f"-w / 2 + pw", 0]] + [[f"-(w / 2 - pw) * {num(B_(a))}", f"rise * {num(A_(a))}"] for a in range(15, 180, 15)] + [["w / 2 - pw", 0], ["w / 2", 0], ["w / 2", "rise + 0.24"], ["-w / 2", "rise + 0.24"]], [0, "open_ - rise", -0.05], "body", ALL, joined=True),
        # the ring of cut stones
        *[prism("d - 0.06", [[f"((w / 2 - pw) * cos(a0) + 0.006 * sin(a0))", "rise * sin(a0) + 0.0"], [f"(w / 2 - pw + 0.24) * cos(a0)", "(rise + 0.24) * sin(a0) + 0.004"], ["(w / 2 - pw + 0.24) * cos(a1)", "(rise + 0.24) * sin(a1) - 0.004"], ["(w / 2 - pw) * cos(a1)", "rise * sin(a1)"]], [0, "open_ - rise", -0.03], "limestone_grey", MID, let=dict(a0="180 * i / nv + 0.35", a1="180 * (i + 1) / nv - 0.35"), count="nv", round=0.010)]]),
     prism("w - 0.02", [["-d / 2 + 0.02", 0], ["d / 2 - 0.12", 0], ["d / 2 - 0.12", 0.10], ["-d / 2 + 0.52", "hh_"], ["-d / 2 + 0.02", "hh_"]], [0, "ht - hh_", 0], "body", ALL, turn=[0, -90, 0], joined=True), box("w + 0.0", 0.09, "d - 0.06", [0, "ht - hh_ - 0.005", -0.03], "limestone_grey", ALL, round=0.02),
     box("w", 0.06, "d", [0, 0, 0], "limestone_grey", ALL, round=0.012),
     # iron plate behind the fire, dogs, logs, fire
     prism(0.03, [["-w * 0.16", 0], ["w * 0.16", 0], ["w * 0.16", 0.55, 0, "w * 0.05"], ["-w * 0.16", 0.55]], [0, 0.10, "-d / 2 + 0.15"], "iron", MID, round=0.006), *raised("w * 0.22", "w * 0.22", [0, "0.42", "-d / 2 + 0.166"], "iron", "shield", "0.02", lv=NEAR),
     bar(0.016, [[0, 0, 0.34], [0, 0.10, 0.34], [0, 0.10, -0.30], [0, 0, -0.30]], [f"{sg} * bw * 0.36", 0.06, 0], "iron", MID, count=2), cyl(0.016, 0.36, [f"{sg} * bw * 0.36", 0.06, 0.35], "iron", MID, count=2), ball(0.028, [f"{sg} * bw * 0.36", 0.44, 0.35], "iron", NEAR, count=2), embers(0, 0.066, 0, "bw * 0.86", 0.42, 34), logs(0, 0.17, 0, "bw * 0.96", 4, 0.062), blaze(0, 0.16, 0, "bw * 0.78", 0.62, 6, 0.18),
     # wood stacked on either side
     cyl("0.045 + 0.018 * rand(i)", 0.42, ["(i < 9 ? -1 : 1) * (w / 2 - pw - 0.16) + 0.10 * ((i % 9) % 3 - 1)", "0.11 + 0.10 * floor((i % 9) / 3) - 0.21", "-d / 2 + 0.36"], "bark", MID, count=18, turn=[90, 0, 0], when="w - 2 * pw > 1.5"),
     # racks with notches, the spit with its crank and a joint on it
     on("spit", [bar(0.018, [[0, 0, "0.28"], [0, "open_ * 0.62", "-0.02"]], [f"{sg} * (bw * 0.5 + 0.12)", 0.06, "d / 2 - 0.46"], "iron", MID, count=2), bar(0.012, [[0, 0, 0], [0, 0.02, 0.05], [0, 0.05, 0.06]], [f"{sg} * (bw * 0.5 + 0.12)", "0.06 + open_ * 0.62 * (j_ + 1.2) / 5", "d / 2 - 0.46 + 0.28 - 0.30 * (j_ + 1.2) / 5"], "iron", NEAR, count=8, let=dict(j_="floor(i / 2)", i_="i % 2")), cyl(0.010, "bw + 0.60", [0, "yp - (bw + 0.60) / 2", "zp"], "iron", MID, turn=[0, 0, 90]), tube(0.010, [[0, 0, 0], [0.0, -0.16, 0], [0.12, -0.16, 0]], ["bw / 2 + 0.30", "yp", "zp"], "iron", MID, bend=0.012), cyl(0.016, 0.10, ["bw / 2 + 0.37", "yp - 0.16 - 0.05", "zp"], "oak_smoked", NEAR, turn=[0, 0, 90]),
        skin([[-0.30, 0, 0], [-0.24, 0, 0], [-0.15, 0.005, 0], [0.0, 0.01, 0], [0.12, 0.0, 0], [0.20, 0, 0], [0.26, 0.01, 0]], [[0.03, 0.03], [0.075, 0.07], [0.115, 0.10], [0.105, 0.095], [0.085, 0.08], [0.045, 0.045], [0.02, 0.02]], [0, "yp", "zp"], "food_meat", MID, steps=3, around=14, folds=5), tube(0.004, [[0, 0.10, 0.0], [0, 0.0, 0.10], [0, -0.10, 0.0], [0, 0.0, -0.10], [0, 0.10, 0.0]], ["-0.16 + 0.105 * i", "yp", "zp"], "rope_sisal", NEAR, bend=0.05, count=4), box("bw * 0.7", 0.03, 0.22, [0, 0.065, "zp + 0.02"], "iron", MID, round=0.006, when="d > 0.95")]),
     # the crane that carries the cauldron
     on("crane", [cyl(0.022, "open_ * 0.86", ["-w / 2 + pw + 0.06", 0.06, "-d / 2 + 0.22"], "iron", MID), bar(0.018, [[0, 0, 0], ["w * 0.30", 0, 0.16]], ["-w / 2 + pw + 0.06", "open_ * 0.84", "-d / 2 + 0.22"], "iron", MID), bar(0.013, [[0, "-open_ * 0.26", 0], ["w * 0.22", 0, 0.117]], ["-w / 2 + pw + 0.06", "open_ * 0.84", "-d / 2 + 0.22"], "iron", MID), cyl(0.008, "open_ * 0.84 - yc_ - 0.32", ["xc_", "yc_ + 0.32", "zc_"], "iron", MID), tube(0.008, [[-0.165, 0, 0], [-0.12, 0.20, 0], [0, 0.29, 0], [0.12, 0.20, 0], [0.165, 0, 0]], ["xc_", "yc_ + 0.03", "zc_"], "iron", MID, bend=0.06),
        lathe([[0, -0.20], [0.10, -0.185], [0.165, -0.12], [0.185, -0.03], [0.170, 0.03], [0.160, 0.045], [0.180, 0.055], [0.182, 0.065], [0.150, 0.062], [0.160, -0.02], [0.14, -0.10], [0, -0.05]], ["xc_", "yc_", "zc_"], "iron", ALL), skin([[0, -0.15, 0], [0.012, -0.21, 0], [0.02, -0.25, 0]], [[0.016, 0.016], [0.012, 0.012], [0.014, 0.010]], ["xc_ + 0.11 * sin(i * 120)", "yc_", "zc_ + 0.11 * cos(i * 120)"], "iron", NEAR, count=3, around=6)]),
     # ladles on the front
     bar(0.007, [["-0.42", 0, 0], ["0.42", 0, 0]], [0, "open_ + 0.29", "d / 2 - 0.04 + (head == 1 ? -0.04 : 0)"], "iron", NEAR), tube(0.005, [[0, 0.02, 0], [0, 0, 0.012], [0, -0.26, 0.012]], ["-0.33 + 0.165 * i", "open_ + 0.29", "d / 2 - 0.036 + (head == 1 ? -0.04 : 0)"], ["iron", "copper", "brass"], NEAR, count=5, pick="i % 3"), lathe([[0, 0], [0.036, 0.008], [0.044, 0.026], [0.041, 0.026], [0.033, 0.012], [0, 0.005]], ["-0.33 + 0.165 * i", "open_ - 0.0", "d / 2 + 0.010 + (head == 1 ? -0.04 : 0)"], ["iron", "copper", "brass"], NEAR, count=5, pick="i % 3")],
    dict(ht="max(h, open_ + 0.76)", pw="clamp(w * 0.13, 0.22, 0.5)", rise="min(0.42, (w / 2 - pw) * 0.45)", hh_="max(0.4, ht - open_ - (head == 0 ? 0.24 : 0.34))", bw="min(1.5, (w - 2 * pw) * 0.56)", nv="2 * round((w - 2 * pw) * 1.25 / 0.30 / 2) + 1", yp="0.06 + open_ * 0.62 * 0.64", zp="d / 2 - 0.46 + 0.28 - 0.30 * 0.64 + 0.045", xc_="-w / 2 + pw + 0.06 + w * 0.26", yc_="open_ * 0.46", zc_="-d / 2 + 0.36"), mount=0, against="inside", clear=dict(front=1.2), over=0.14, lights=[dict(at=[0, 0.7, "d / 2"], lumens=700, kelvin=2000, when="lit")], anchors=[anchor("cook", "stand", [0, 0, "d / 2 + 0.6"], 180)], facts=[fact("opening", "Abertura", "Opening", "(w - 2 * pw) * open_", "m2")])

if __name__ == "__main__":
    save(stove, tiled, ironst, irori, tandoor, hearth)
