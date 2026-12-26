"""build.doors, of other lands and times: portals and doors drawn from photographs, with the heads of arches.py. Usage: python3 tools/make.py openings_world.py"""
from arches import *

M = "Usual sizes: "
W = lambda d, lo, hi, pt="Largura do vão", en="Opening width": length("w", pt, en, d, lo, hi, "x")
H = lambda d, lo, hi, pt="Altura do vão", en="Opening height": length("h", pt, en, d, lo, hi, "y")
WALL = lambda d=0.3, hi=1.5: {**wall(d), "max": hi}
STONE = lambda d="limestone", pt="Pedra", en="Stone", id="stone", when=None: stuff(id, pt, en, d, "stone masonry rock wall wood paint", when)
FACE = lambda d="wall_render", when=None: stuff("face", "Parede junto ao arco", "Wall beside the arch", d, "wall stone masonry plaster earth rock paint", when)
TIMBER = lambda d="oak_smoked", when=None, pt="Madeira das folhas", en="Wood of the leaves": stuff("leaf", pt, en, d, "wood paint metal", when)
IRON = lambda d="iron_black", when=None: stuff("iron", "Ferragens", "Ironwork", d, "metal paint", when)
STAND = lambda: [anchor("pass", "stand", [0, 0, "(i == 0 ? 1 : -1) * (wall / 2 + 0.7)"], "i == 0 ? 180 : 0", count=2)]
when_ = lambda c, parts: [{**p, "when": f"({p['when']}) && ({c})" if "when" in p else c} for p in flat_list(parts)]
side = "(i % 2 == 0 ? -1 : 1)"
spike = lambda s, tall, x, y, z, a, m, lv=NEAR, **k: box(s, tall, s, [x, f"{y} - ({tall}) / 2", f"{z} + ({tall}) / 2"], m, lv, turn=[-90, 0, a], taper=0.12, hide="top", **k)  # a little pyramid on an upright face, its point to the front


def pair(lw, lh, y0, z, t, xh, straps=True):
    """Two leaves of boards with ledges behind, long strap hinges and a ring: k is the leaf, hinged at -xh and xh. lw, lh, t, z: names or formulas."""
    s, lw, lh = "(k == 0 ? 1 : -1)", f"({lw})", f"({lh})"
    per = lambda n: dict(k=f"floor(i / ({n}))", q=f"i % ({n})", e=f"k == 0 ? -({xh}) : {xh}")
    nb = f"max(3, min(24, round({lw} / 0.18)))"
    out = [box(f"{lw} / {nb} - 0.005", lh, f"{t} * 0.7", [f"e + {s} * {lw} * (q + 0.5) / {nb}", y0, f"{z} + {t} * 0.15"], "leaf", NEAR, let=per(nb), count=f"leaves ? 2 * {nb} : 0", grain="y", moves="leaf"),
           box(lw, lh, f"{t} * 0.5", [f"e + {s} * {lw} / 2", y0, f"{z} + {t} * 0.02"], "leaf", ALL, let=per(1), count="leaves ? 2 : 0", grain="x", moves="leaf"),
           box(f"{lw} - 0.05", 0.16, f"{t} * 0.35", [f"e + {s} * {lw} / 2", f"{y0} + (q == 0 ? 0.2 : q == 1 ? {lh} / 2 - 0.08 : {lh} - 0.4)", f"{z} - {t} * 0.375"], "leaf", MID, let=per(3), count="leaves ? 6 : 0", grain="x", moves="leaf"),
           part("tube", "iron", NEAR, [f"e + {s} * ({lw} - 0.16)", f"{y0} + min(1.05, {lh} * 0.5)", f"{z} + {t} / 2 + 0.024"], points=[[0.009, -0.007], [0.009, 0.007], [-0.009, 0.007], [-0.009, -0.007]], path=[[num(0.085 * math.cos(math.radians(a))), num(0.085 * math.sin(math.radians(a))), 0] for a in range(0, 361, 36)], let=per(1), count="leaves ? 2 : 0", moves="leaf"),
           spike(0.07, 0.034, f"e + {s} * ({lw} - 0.16)", f"{y0} + min(1.05, {lh} * 0.5) + 0.085", f"{z} + {t} / 2", 45, "iron", let=per(1), count="leaves ? 2 : 0", moves="leaf")]
    if straps:
        long_, hy = f"min({lw} * 0.74, 1.6)", f"{y0} + {lh} * (q % 2 == 0 ? 0.14 : 0.84)"
        r = f"clamp({lw} * 0.12, 0.06, 0.16)"
        curl = [[math.sin(math.radians(a)) * f, 1 - math.cos(math.radians(a)) * f] for a, f in ((0, 1), (60, 1), (120, 0.96), (180, 0.88), (250, 0.66))]
        out += [box(long_, 0.06, 0.012, [f"e + {s} * {long_} / 2", f"{hy} - 0.03", f"{z} + {t} / 2 + 0.005"], "iron", MID, let=per(2), count="leaves ? 4 : 0", hide="back", moves="leaf"),
                part("tube", "iron", NEAR, [f"e + {s} * {long_} * 0.9", hy, f"{z} + {t} / 2 + 0.005"], points=[[0.006, -0.018], [0.006, 0.018], [-0.006, 0.018], [-0.006, -0.018]], path=[[f"{num(a)} * {r} * {s}", f"({num(b)}) * {r} * (q < 2 ? 1 : -1)", 0] for a, b in curl], let=per(4), count="leaves ? 8 : 0", moves="leaf")]
    return out


HUNG = lambda xh, z, open_="86": dict(id="leaf", name=two("Folhas", "Leaves"), kind="hinge", axis=[0, 1, 0], each="leaves ? 2 : 0", at=[f"i == 0 ? -({xh}) : {xh}", 0, z], open=f"(i == 0 ? 1 : -1) * {open_}", seconds=1.6)

# ------------------------------------------------------------------ the carved portal: rings that step out of the wall, a shaft in every step
A = Head("a", "w", ("pointed", "round", "ogee"))
D = "orders * st"
zo = lambda o: f"zw + 0.05 + ({o} + 1) * sd"
top_of = "0"
for k_ in range(0, 13):
    x_, y_ = A.at(k_, "dd")
    top_of = f"max({top_of}, {y_} + slope * ({x_}))"
# one order in one drawing: its soffit, its face and the round of its shaft and arch, which stands in the nook before the next order
order = [["-0.5 * st", "-dep"], ["0.5 * st + 0.004", "-0.01"], ["0.5 * st + 0.004", "cr * 1.5"], ["0.5 * st - cr * 0.7", "cr * 2"], ["0.5 * st - cr * 1.8", "cr * 1.4"], ["0.5 * st - cr * 1.8", 0], ["-0.5 * st", 0]]
gable = lambda lv, d, every: prism("zf - zw", [["bb", "-spring"], ["bb", "y1"], [0, "y2"]] + A.right(d, every)[::-1] + [[A.at(0, d)[0], "-spring"]], [0, "spring", "(zf + zw) / 2"], "stone", lv, count=2, turn=[0, "i * 180", 0], when="crown < 2", joined=True)
nook = dict(o="floor(i / 2)", s=side, x="s * (aa + (o + 1) * st - cr - 0.004)", z=zo("o") + " + cr")
carved = recipe("portal_carved", "Carved portal", M + "doorways of 1.20 to 5 m by 2.20 to 7 m under a round or pointed arch; two to six orders stepping out 20 to 40 cm each, a shaft of 8 to 20 cm in every step, a lintel of 30 to 60 cm and a tympanum over it; whole portals of 4 to 12 m",
    ["2 * bb + 0.2", "spring + (crown == 2 ? ar + dd + 0.35 : y2 + 0.1)", "2 * zf + 0.2"],
    [W(1.9, 1.0, 6), H(2.7, 2.1, 8, "Altura até a verga", "Height to the lintel"), WALL(), count("orders", "Arquivoltas", "Orders of the arch", 3, 1, 6), A.choice("pointed"), A.height(0.35), choice("carve", "Entalhe", "Carving", "tooth", ("tooth", "Pontas de diamante", "Dog-tooth"), ("zigzag", "Zigue-zague", "Zigzag"), ("plain", "Só molduras", "Mouldings only")),
     choice("crown", "Coroamento", "Crown", "gable", ("gable", "Gablete", "Gable"), ("cornice", "Cornija reta", "Level cornice"), ("bare", "Só os arcos", "Arches alone")), switch("relief", "Tímpano esculpido", "Carved tympanum", True), switch("post", "Pilar no meio", "Post in the middle", False), switch("leaves", "Folhas de madeira", "Timber leaves", True), STONE("sandstone"), TIMBER("oak_smoked", "leaves"), IRON(when="leaves")],
    [A.sweep(order, "spring", "stone", NEAR, "(i + 0.5) * st", "spring", let=dict(dep=f"min({zo('i')} - zw, sd + 0.05)"), z=zo("i"), count="orders", joined=True), A.band("i * st", "(i + 1) * st", f"{zo('i')} - zw", "spring", f"({zo('i')} + zw) / 2", "stone", [1, 1], "spring", 2, count="orders", joined=True),
     box("st + 0.03", 0.3, "sd + 0.06", ["s * (aa + (o + 0.5) * st - 0.005)", 0, zo("o") + " + sd / 2 - 0.03"], "stone", MID, let=dict(o="floor(i / 2)", s=side), count="2 * orders", hide="bottom back", joined=True), box("cr * 3", "cr", "cr * 3", ["x", 0.3, "z"], "stone", NEAR, let=nook, count="2 * orders", turn=[180, 0, 0], taper=0.75, hide="back top"),
     box("cr * 3.4", "ch - 0.09", "cr * 3.4", ["x", "spring - ch", "z"], "stone", MID, let=nook, count="2 * orders", taper=0.6, hide="top"), box("st + 0.03", 0.09, "sd + 0.06", ["s * (aa + (o + 0.5) * st - 0.005)", "spring - 0.09", zo("o") + " + sd / 2 - 0.02"], "stone", MID, let=dict(o="floor(i / 2)", s=side), count="2 * orders", joined=True, hide="back"),
     A.along("(o + 0.24) * st", lambda x, y, a, let, n: spike("ts", "ts * 0.5", x, f"spring + {y}", zo("o") + " - 0.002", a, "stone", let=let, count=f"carve == 0 ? {n} : 0", **{}), orders="orders", first=1),
     A.along("(o + 0.24) * st", lambda x, y, a, let, n: prism("0.09 * st + 0.02", [["-0.3 * zz", "-0.5 * zz"], ["-0.02 * zz", "-0.5 * zz"], ["0.42 * zz", 0], ["-0.02 * zz", "0.5 * zz"], ["-0.3 * zz", "0.5 * zz"], ["0.12 * zz", 0]], [x, f"spring + {y}", zo("o") + " + 0.045 * st + 0.008"], "stone", let={**let, "zz": "min(st * 0.62, seg)"}, turn=[0, 0, a], count=f"carve == 1 ? {n} : 0"), orders="orders", first=0),
     # the mass they are cut in, its coping, and what stands on it
     gable(NEAR, D, 1), gable([1, 1], D, 2), gable(FAR, "0.5 * orders * st", 4), A.band(D, "dd + pier * 0.6", "zf - zw", "spring", "(zf + zw) / 2", "stone", MID, "spring", 2, when="crown == 2", joined=True), A.band("0.4 * orders * st", "dd + pier * 0.6", "zf - zw", "spring", "(zf + zw) / 2", "stone", FAR, "spring", 4, when="crown == 2"),
     A.sweep([[-0.05, -0.03], [0.08, -0.03], [0.05, 0.07], [-0.03, 0.07]], "spring", "stone", NEAR, "crown == 2 ? dd + pier * 0.6 - 0.03 : dd + 0.045", down=0.05, z="zf"),
     part("tube", "stone", MID, [0, "spring", "(zf + zw) / 2"], points=[["(zw - zf) / 2 - 0.09", -0.01], ["(zf - zw) / 2", -0.01], ["(zf - zw) / 2", 0.12], ["(zw - zf) / 2 - 0.02", 0.12], ["(zw - zf) / 2 - 0.09", 0.06]], path=[["bb + 0.06", "y1 - slope * 0.06", 0], [0, "y2", 0], ["-bb - 0.06", "y1 - slope * 0.06", 0]], when="crown < 2"),
     box(0.09, 0.13, 0.09, ["s * bb * (c + 0.5) / nc", "spring + y1 + (y2 - y1) * (1 - (c + 0.5) / nc) + 0.1", "zf - 0.03"], "stone", NEAR, let=dict(c="floor(i / 2)", s=side), count="crown == 0 ? 2 * nc : 0", turn=[0, 0, "-s * 32"], taper=0.5, hide="bottom"),
     box(0.12, 0.1, 0.07, ["-bb + 2 * bb * (i + 0.5) / nd", "spring + y2 - 0.12", "zf + 0.03"], "stone", NEAR, count="crown == 1 ? nd : 0", round=0.006),
     when_("crown == 0", [box("i == 1 ? 0.28 : 0.16", "i == 2 ? 0.3 : 0.12", "i == 1 ? 0.28 : 0.16", [0, "spring + y2 + (i == 0 ? 0.06 : i == 1 ? 0.18 : 0.3)", "zf - 0.12"], "stone", NEAR, count=3, turn=["i == 2 ? 180 : 0", 0, 0], taper="i == 2 ? 0.1 : i == 0 ? 0.6 : 0.5")]),
     when_("crown == 0", [box("pier * 0.62", "py", "pier * 0.62", [f"{side} * (bb - pier * 0.24)", 0, "zf - pier * 0.31 + 0.09"], "stone", ALL, let=dict(py="spring + y1 + 0.25"), count=2, hide="bottom", joined=True), box("pier * 0.74", 0.1, "pier * 0.74", [f"{side} * (bb - pier * 0.24)", "spring + y1 + 0.25", "zf - pier * 0.31 + 0.09"], "stone", MID, count=2),
         box("pier * 0.56", "pier * 1.7", "pier * 0.56", [f"{side} * (bb - pier * 0.24)", "spring + y1 + 0.35", "zf - pier * 0.31 + 0.09"], "stone", MID, count=2, turn=[180, 0, 0], taper=0.08)]),
     when_("crown == 0 && gr > 0.12", [prism(0.05, circle("gr", 16), [0, "spring + gy", "zf + 0.02"], "stone", NEAR, holes=[foils(4, "gr * 0.82", 4)])]),
     # lintel, tympanum and what is carved on it
     box("2 * aa + 0.06", "lh", "0.16", [0, "h", "zw + 0.085"], "stone", ALL, joined=True), A.fill("0.03", 0.1, "spring", "zw + 0.055", "stone", MID, down="0.01", every=2, joined=True), A.fill("0.03", 0.1, "spring", "zw + 0.055", "stone", FAR, down="0.01", every=6),
     spike("lh * 0.5", 0.045, "-aa + 0.06 + (2 * aa - 0.12) * (i + 0.5) / nl", "h + lh / 2", "zw + 0.163", 45, "stone", count="relief ? nl : 0"),
     when_("relief", [prism(0.07, circle("tr", 18), [0, "spring + ty", "zw + 0.13"], "stone", NEAR, holes=[foils(6, "tr * 0.84", 3)]), spike("tr * 0.5", "tr * 0.24", 0, "spring + ty", "zw + 0.103", "i * 45", "stone", count=2), spike("tr * 0.5", 0.06, "(i == 0 ? -1 : 1) * tr * 1.5", "spring + tr * 0.5", "zw + 0.103", 45, "stone", count=2)]),
     when_("post", [box("pw", "h", "pw * 1.2", [0, 0, "zw - 0.02"], "stone", ALL, round=0.006, hide="bottom", joined=True), box("pw * 1.35", 0.16, "pw * 1.5", [0, "h - 0.16", "zw - 0.02"], "stone", MID, round=0.006), box("pw * 1.3", 0.28, "pw * 1.45", [0, 0, "zw - 0.02"], "stone", MID, round=0.006, hide="bottom")]),
     box("0.05", "h", 0.12, [f"{side} * (aa - 0.025)", 0, "zl + 0.105"], "leaf", MID, count="leaves ? 2 : 0", hide="top bottom", grain="y"), box("w - 0.1", 0.06, 0.12, [0, "h - 0.06", "zl + 0.105"], "leaf", MID, when="leaves", hide="left right"),
     pair("lw", "h - 0.07", "0.008", "zl", "0.08", "aa - 0.052")],
    {"zw": "wall / 2", "st": "clamp(w * 0.12, 0.2, 0.42)", "sd": "clamp(w * 0.09, 0.15, 0.34)", "cr": "st * 0.24", "ch": "clamp(st * 1.1, 0.2, 0.42)", "lh": "clamp(w * 0.12, 0.2, 0.5)", "spring": "h + lh", **A.let, "dd": D, "pier": "clamp(w * 0.16, 0.28, 0.6)", "bb": "aa + dd + pier", "zf": zo("orders"), "slope": "crown == 0 ? 1.25 : 0", "y2": f"{top_of} + (crown == 0 ? 0.3 : 0.25)", "y1": "y2 - slope * bb",
     "seg": "(aq * (ae - as) * pi / 180 + st) / 12", "ts": "min(st * 0.4, seg * 0.8)", "nc": "max(3, round(bb * 1.6 / 0.42))", "nd": "max(5, round(2 * bb / 0.24))", "gy": "ar + dd + (y2 - ar - dd) * 0.36", "gr": "min((y2 - ar - dd) * 0.26, 0.5)", "nl": "max(3, round((2 * aa - 0.12) / (lh * 0.72)))", "tr": "min(ar * 0.34, aa * 0.4)", "ty": "ar * 0.44", "pw": "clamp(w * 0.12, 0.2, 0.45)", "zl": "-wall / 2 + 0.045", "lw": "aa - 0.054"},
    cut=dict(w="w", h="h"), clear=dict(front=2, back="w / 2"), over="max(0.75, sd * 4)", loose=True, moving=[HUNG("aa - 0.052", "zl - 0.04")], anchors=STAND(), facts=[fact("clear", "Vão livre", "Clear opening", "w - (leaves ? 0.1 : 0) - (post ? pw : 0)", "m"), fact("height", "Altura do portal", "Height of the portal", "spring + (crown == 2 ? ar + dd : y2)", "m")])

# ------------------------------------------------------------------ the iwan: a tall frame, a niche behind it, a half vault that steps in, tier over tier
I, B = Head("a", "w", ("pointed", "tudor"), limits=dict(pointed=(1.02, 1.25, 1.7), tudor=(0.75, 0.95, 1.15))), Head("b", "dw", ("pointed",), form="0", rise="dw * 0.62", n=6)
TILE = lambda id, d, pt, en: stuff(id, pt, en, d, "tile ceramic masonry stone wall clay plaster")


def star(cells):
    """The inner edge of a tier seen from above: teeth and hollows round half an oval, moved by half a tooth from tier to tier."""
    out = []
    for k in range(2 * cells, -1, -1):
        a = math.radians(90 * k / cells)
        tip = f"((i + {k}) % 2 == 0 ? 0.84 : 1)" if 0 < k < 2 * cells else "1"
        out.append([f"at_ * {num(math.cos(a))} * {tip}", f"0.002 + dt_ * {num(math.sin(a))} * {tip}"])
    return out


tier = lambda t: {"y0": f"ar * 0.96 * ({t}) / tiers", "ht": "ar * 0.96 / tiers", "at_": "max(0.06, " + I.reach("y0 + ht * 0.4") + ")", "dt_": "max(0.05, (depth - 0.03) * pow(at_ / aa, 0.8))"}
cell = [["cw", 0], ["cw", "ht"], ["-cw", "ht"], ["-cw", 0], ["-0.74 * cw", 0], ["-0.66 * cw", "0.42 * ht"], [0, "0.84 * ht"], ["0.66 * cw", "0.42 * ht"], ["0.74 * cw", 0]]
BOXED = [["aa", 0], ["aa", "depth"], ["-aa", "depth"], ["-aa", 0]]


def cells_(n, when):
    """The half vault with n teeth to a tier: the stepped rings, and before every hollow a small pointed niche from tooth to tooth."""
    at = lambda s: f"(90 * ({s}) / {n})"
    let = {"t_": f"floor(i / {n})", "c_": f"i % {n}", **tier("t_"), "ka": "2 * c_ + (t_ % 2 == 0 ? 0 : 1)", "xa": f"at_ * 0.85 * cos({at('ka')})", "qa": f"dt_ * 0.85 * sin({at('ka')})", "xb": f"at_ * 0.85 * cos({at('ka + 2')})", "qb": f"dt_ * 0.85 * sin({at('ka + 2')})", "cw": "0.5 * sqrt((xa - xb) * (xa - xb) + (qa - qb) * (qa - qb))"}
    ring_ = lambda lv, pts: upright(BOXED + pts, "ht", [0, "spring + y0", "zw - 0.001"], ["tile", "second"], lv, let=tier("i"), count="tiers", joined=True, when=when)
    return [ring_(NEAR, star(n)), prism(0.03, cell, ["(xa + xb) / 2", "spring + y0", "zw - (qa + qb) / 2"], ["tile_cream", "tile", "tile_gilt", "second", "tile"], NEAR, let=let, count=f"tiers * {n}", when=f"({when}) && ka + 2 < {2 * n} + 0.5", turn=[0, "atan2(qa - qb, xa - xb)", 0], pick="t_ * 2 + c_")]


band_ = lambda off, wide, thick, m, lv: [box(wide, f"hh - ({off})", thick, [f"{side} * (hw - ({off}) - ({wide}) / 2)", 0, "zf"], m, lv, count=2, hide="bottom back", joined=True), box(f"2 * hw - 2 * ({off}) - 2 * ({wide})", wide, thick, [0, f"hh - ({off}) - ({wide})", "zf"], m, lv, hide="back left right", joined=True)]
frame_half = lambda every, d, lv, m, z, t, off: prism(t, [[f"hw - ({off})", "-spring"], [f"hw - ({off})", f"hh - ({off}) - spring"], [0, f"hh - ({off}) - spring"]] + I.right(d, every)[::-1] + [[I.at(0, d)[0], "-spring"]], [0, "spring", z], m, lv, count=2, turn=[0, "i * 180", 0], joined=True)
iwan = recipe("portal_iwan", "Iwan portal", M + "arches of 3 to 12 m by 5 to 20 m in a frame that rises 1 to 3 m over them, niches 2 to 6 m deep, five to nine tiers of cells in the half vault, a door of 1.20 to 2.20 m at the back",
    ["2 * hw + 0.1", "hh + 0.3", "wall + 2 * depth"],
    [W(4.2, 2.4, 8, "Largura do arco", "Width of the arch"), H(5.6, 3.6, 12, "Altura do arco", "Height of the arch"), WALL(0.3), length("depth", "Profundidade do nicho", "Depth of the niche", 1.9, 1.0, 4), length("fw", "Largura da moldura", "Width of the frame", 0.95, 0.5, 2.5, step=0.05), I.choice("pointed"), I.height(0.5),
     choice("vault", "Meia abóbada", "Half vault", "cells", ("cells", "Mocárabes", "Muqarnas"), ("smooth", "Lisa", "Smooth")), count("tiers", "Fiadas de mocárabes", "Tiers of cells", 5, 3, 8, "vault == 0"), switch("leaves", "Porta no fundo", "Door at the back", True),
     TILE("tile", "tile_lapis", "Azulejo principal", "Main tile"), TILE("second", "tile_turquoise", "Azulejo das faixas", "Tile of the bands"), TILE("body", "brick_fire", "Corpo e avesso", "Body and back"), STONE("travertine", "Rodapé de pedra", "Stone dado"), TIMBER("walnut_warm", "leaves")],
    [frame_half(1, 0, [0, 1], "tile", "zw + fd / 2", "fd", 0), frame_half(3, 0, FAR, "tile", "zw + fd / 2", "fd", 0), frame_half(1, 0.11, NEAR, "tile", "zf + 0.012", 0.024, "0.16 + fb + 0.06"), frame_half(2, 0.11, [1, 1], "tile", "zf + 0.012", 0.024, "0.16 + fb + 0.06"),
     band_("0.04", 0.12, 0.05, "second", MID), band_("0.16", "fb", 0.02, "tile_night", MID), band_("0.16 + fb", 0.06, 0.05, "second", MID),
     # the band in the middle carries stars, never words
     spike("fb * 0.46", 0.02, f"{side} * (hw - 0.16 - fb / 2)", "1.1 + (hh - 1.36 - fb) * (floor(i / 4) + 0.5) / nv", "zf + 0.019", "45 * floor((i % 4) / 2)", ["tile_cream"] * 4 + ["tile_gilt"] * 4, count="4 * nv"), spike("fb * 0.46", 0.02, "(floor(i / 2) - (nh - 1) / 2) * (2 * hw - 0.4) / nh", "hh - 0.16 - fb / 2", "zf + 0.019", "45 * (i % 2)", ["tile_cream", "tile_cream", "tile_gilt", "tile_gilt"], count="2 * nh"),
     spike("fb * 0.16", 0.015, f"{side} * (hw - 0.16 - fb / 2) + ((floor(i / 2) % 2) - 0.5) * fb * 0.62", "1.1 + (hh - 1.36 - fb) * (floor(i / 4) + 1) / nv", "zf + 0.019", 45, "second", count="4 * (nv - 1)"),
     # a roundel in each spandrel
     prism(0.03, circle("rs", 20), [f"{side} * xs", "ys", "zf + 0.036"], "second", NEAR, holes=[foils(8, "rs * 0.86", 2)], count=2), spike("rs * 0.9", 0.03, f"{side} * xs", "ys", "zf + 0.022", "45 * floor(i / 2)", ["tile_gilt", "tile_gilt", "tile_cream", "tile_cream"], count=4),
     I.sweep([[0.06, -0.02], [0.06, 0.03], [0.02, 0.07], [-0.04, 0.05], [-0.05, 0], [-0.04, -0.03]], "spring", "second", NEAR, 0.045, "spring - 1.1", z="zf"), I.band(-0.004, 0.1, 0.05, "spring", "zf + 0.02", "second", [1, 1], "spring - 1.1", 2),
     cyl(0.11, 0.16, [f"{side} * (ax0 + 0.045)", 0.94, "zf"], "stone", NEAR, count=2, top=0.06), box(0.24, 0.94, 0.12, [f"{side} * (ax0 + 0.06)", 0, "zf + 0.02"], "stone", MID, count=2, hide="bottom"), box("2 * hw + 0.08", 0.16, "fd + 0.1", [0, "hh", "zw + fd / 2 + 0.01"], "second", MID, round=0.02), box("2 * hw", 0.16, "fd", [0, "hh", "zw + fd / 2"], "second", FAR),
     box("hw - ax0 - 0.17", 0.92, 0.05, [f"{side} * (hw + ax0 + 0.17) / 2", 0, "zf + 0.02"], "stone", MID, count=2, hide="bottom back", joined=True),
     # the niche: a box of masonry whose inside is lined
     box(0.2, "h + 0.25", "depth", [f"{side} * (aa + 0.1)", 0, "zb + depth / 2"], "body", ALL, count=2, hide="bottom", joined=True), box("2 * aa + 0.4", 0.2, "depth + 0.2", [0, "h + 0.05", "zb + depth / 2 - 0.1"], "body", ALL, joined=True), box("aa - dw / 2 + 0.2", "h + 0.05", 0.2, [f"{side} * (aa + 0.2 + dw / 2) / 2", 0, "zb - 0.1"], "body", ALL, count=2, hide="bottom", joined=True), box("dw", "h + 0.05 - dh", 0.2, [0, "dh", "zb - 0.1"], "body", ALL, joined=True, hide="left right"),
     B.wall("dw", "bp", 0.2, "dh - bp", "stone", MID, z="zb - 0.1"),
     box(0.03, "spring - 1.05", "depth - 0.04", [f"{side} * (aa - 0.015)", 1.05, "zb + depth / 2"], "tile", MID, count=2, joined=True, hide="top bottom"), box(0.05, 1.0, "depth - 0.02", [f"{side} * (aa - 0.025)", 0, "zb + depth / 2"], "stone", MID, count=2, joined=True, hide="bottom"), box(0.045, 0.06, "depth - 0.03", [f"{side} * (aa - 0.0225)", "i < 2 ? 1.0 : spring - 0.1", "zb + depth / 2"], "second", NEAR, count=4),
     box("aa - dw / 2 - 0.2", "spring - 1.05", 0.03, [f"{side} * (aa + dw / 2 + 0.2) / 2", 1.05, "zb + 0.015"], "tile", MID, count=2, joined=True, hide="top bottom"), box("2 * aa", "max(0.02, spring - dh - 0.2)", 0.024, [0, "dh + 0.2", "zb + 0.012"], "tile", MID, joined=True), box("aa - dw / 2 - 0.2", 1.0, 0.05, [f"{side} * (aa + dw / 2 + 0.2) / 2", 0, "zb + 0.025"], "stone", MID, count=2, joined=True, hide="bottom"), box("aa - dw / 2 - 0.2", 0.06, 0.045, [f"{side} * (aa + dw / 2 + 0.2) / 2", 1.0, "zb + 0.0225"], "second", NEAR, count=2), box("2 * aa", 0.06, 0.045, [0, "spring - 0.1", "zb + 0.0225"], "second", NEAR),
     box(0.05, "0.6 * (spring - 1.2)", 0.012, ["(i % 2 == 0 ? -1 : 1) * ((aa + dw / 2 + 0.2) / 2 + (i < 2 ? -1 : 1) * (aa - dw / 2 - 0.2) * 0.34)", "1.2 + 0.16 * (spring - 1.2)", "zb + 0.034"], "second", NEAR, count=4), box("(aa - dw / 2 - 0.2) * 0.68 + 0.05", 0.05, 0.012, [f"{side} * (aa + dw / 2 + 0.2) / 2", "1.2 + (i < 2 ? 0.16 : 0.76) * (spring - 1.2)", "zb + 0.034"], "second", NEAR, count=4), spike("(aa - dw / 2 - 0.2) * 0.36", 0.02, f"{side} * (aa + dw / 2 + 0.2) / 2", "1.2 + 0.46 * (spring - 1.2)", "zb + 0.028", "45 * floor(i / 2)", ["tile_white", "tile_white", "tile_gilt", "tile_gilt"], count=4),
     box(0.2, "dh + 0.2", 0.09, [f"{side} * (dw / 2 + 0.1)", 0, "zb + 0.045"], "stone", MID, count=2, hide="bottom back"), box("dw", 0.2, 0.09, [0, "dh", "zb + 0.045"], "stone", MID, hide="back left right"),
     # the vault
     cells_(7, "vault == 0 && w < 5"), cells_(11, "vault == 0 && w >= 5"), upright(BOXED + [[f"at_ * 0.92 * {num(math.cos(math.radians(a)))}", f"0.002 + dt_ * 0.92 * {num(math.sin(math.radians(a)))}"] for a in range(180, -1, -36)], "ht", [0, "spring + y0", "zw - 0.001"], ["tile", "second"], [1, 1], let=tier("i"), count="tiers", joined=True, when="vault == 0"),
     when_("vault == 1", [part("lathe", "tile", MID, [0, "spring", "zw"], points=[[f"max(ax{k}, 0) * depth / aa", f"ay{k}"] for k in range(12, -1, -2)], sweep=180, oval="aa / depth"), upright([["aa", 0], ["aa", "depth"], ["-aa", "depth"], ["-aa", 0]] + [[f"aa * 0.995 * {num(math.cos(math.radians(a)))}", f"0.002 + depth * 0.99 * {num(math.sin(math.radians(a)))}"] for a in range(180, -1, -15)], 0.06, [0, "spring - 0.03", "zw"], "second", MID)]),
     box("dw", "dh - 0.1", 0.06, [0, 0, "zb - 0.06"], "leaf", FAR, when="leaves"), B.half(-0.006, 0.06, 0.003, "dh - bp", "zb - 0.06", "leaf", MID, down="dh - bp - 0.006", count="leaves ? 2 : 0", moves="leaf"), box("dw / 2 - 0.2", "0.36 * (dh - bp)", 0.09, [f"{side} * dw / 4", "0.1 * dh + floor(i / 2) * 0.46 * (dh - bp)", "zb - 0.06"], "leaf", NEAR, count="leaves ? 4 : 0", round=0.012, moves="leaf"), box(0.03, 0.2, 0.12, [f"{side} * 0.06", 1.0, "zb - 0.06"], "brass", NEAR, count="leaves ? 2 : 0", round=0.006, moves="leaf")],
    {"zw": "wall / 2", "fd": "0.35", "zf": "zw + fd", "zb": "zw - depth", "hw": "w / 2 + fw", "hh": "h + fw * 0.95", **I.let, "spring": "h - ar", "fb": "clamp(fw - 0.42, 0.1, 0.7)", "nv": "max(3, round((hh - 1.3 - fb) / (fb * 1.1 + 0.1)))", "nh": "max(3, round(2 * hw / (fb * 1.1 + 0.1)))", "xi": "hw - 0.22 - fb", "yi": "hh - 0.22 - fb", "rs": "clamp(0.2 * aa, 0.1, 0.7)", "xs": "xi - rs * 1.35", "ys": "yi - rs * 1.35", "dw": "clamp(w * 0.34, 1, 2.2)", "dh": "min(spring - 0.35, dw * 1.9)", **B.let, "bp": "br"},
    cut=dict(w="w", h="h"), clear=dict(front=2, back="depth"), over=0.3, loose=True, moving=[HUNG("dw / 2", "zb - 0.09")], anchors=[anchor("niche", "stand", [0, 0, "zw - depth * 0.45"], 180)], facts=[fact("clear", "Vão da porta", "Door opening", "dw", "m"), fact("height", "Altura do pórtico", "Height of the portal", "hh", "m")])

# ------------------------------------------------------------------ the great door: nails in rows, a small door in the large one
G, K = Head("a", "w - 0.02", ("round", "segmental", "pointed", "horseshoe", "flat")), Head("b", "ww", ("segmental",), form="0", rise="ww * 0.16", n=4)
wicket = lambda d: [["wx + ww / 2 + " + d, "wy - " + d], *[[f"wx + {x}", f"wy + wh - br + {y}"] for x, y in K.line(d)], ["wx - ww / 2 - " + d, "wy - " + d]]
flip = lambda pts: [[f"-({x})", y] for x, y in pts][::-1]
leaf_right = [["0.004", "0.02 - spring"], [G.at(0, -0.02)[0], "0.02 - spring"]] + G.right(-0.02)[:-1] + [["0.004", "ar - 0.02 * av12"]]
NAIL = "clamp(lw * 0.045, 0.03, 0.075)"
monumental = recipe("door_monumental", "Monumental door", M + "openings of 2 to 5 m by 3 to 8 m, leaves of 8 to 15 cm of boards on a frame, nails of 3 to 8 cm in rows every 40 to 70 cm, a wicket of 65 to 90 cm by 1.60 to 1.90 m",
    ["w + 2 * sw + 0.1", "h + sw + 0.1", "wall + 0.3"],
    [W(2.6, 1.6, 6), H(3.9, 2.4, 9), WALL(0.4), G.choice("round"), G.height(0.5), choice("style", "Folhas", "Leaves", "nails", ("nails", "Cravos em fiadas", "Rows of nails"), ("straps", "Ferragens forjadas", "Wrought straps"), ("panels", "Almofadas", "Raised panels")), switch("door", "Porta pequena na folha", "Wicket in the leaf", True, "w >= 2.2 && h - ar > 2.1"), length("sw", "Largura da moldura de pedra", "Width of the stone surround", 0.32, 0.12, 0.9), TIMBER("oak_smoked"), IRON(), STONE("sandstone", "Moldura", "Surround"), FACE()],
    [G.wall("w", "h - spring", "wall", "spring", "face", MID, every=1), box("aa - ax0 + 0.012", "spring", "wall", [f"{side} * (aa + ax0 + 0.012) / 2", 0, 0], "face", ALL, count=2, when="aa - ax0 > 0.004", hide="bottom", joined=True), G.wall("w", "h - spring", "wall", "spring", "face", FAR, every=4),
     G.stones(0, "sw", 0.1, "spring", "wall / 2 + 0.02", "stone", NEAR, each=2, joint=0.008, round=0.006), box("sw * (floor(i / 2) % 2 == 0 ? 1 : 0.72)", "spring / nq - 0.008", 0.1, [f"{side} * (ax0 + sw * (floor(i / 2) % 2 == 0 ? 1 : 0.72) / 2)", "spring * floor(i / 2) / nq + 0.004", "wall / 2 + 0.02"], "stone", NEAR, count="2 * nq", round=0.006), G.band(0, "sw * 0.9", 0.09, "spring", "wall / 2 + 0.018", "stone", NEAR, "spring - 0.002"), G.band(0, "sw * 0.9", 0.1, "spring", "wall / 2 + 0.02", "stone", [1, 1], "spring", 2), G.band(0, "sw * 0.9", 0.1, "spring", "wall / 2 + 0.02", "stone", FAR, "spring", 6),
     G.band(-0.012, 0.002, "wall - 0.004", "spring", 0, "stone", MID, "spring", 2), G.band(0, 0.1, 0.02, "spring", "-wall / 2 - 0.01", "stone", MID, "spring", 2),
     # each leaf in one piece; the left one is cut for the wicket
     prism("lt", leaf_right, [0, "spring", "zl"], "leaf", MID, moves="leaf", count=2, when="i == 1 || !has", turn=[0, "i == 0 ? 180 : 0", 0], grain="y"), prism("lt", flip(leaf_right), [0, "spring", "zl"], "leaf", MID, holes=[[[x, f"{y} - spring"] for x, y in wicket("0.004")]], when="has", moves="leaf", grain="y"),
     prism("lt * 0.86", wicket("-0.004"), [0, 0, "zl"], "leaf", MID, when="has", moves="wicket", grain="y"), box("2 * ax0 - 0.04", "h - 0.3", "lt", [0, 0.02, "zl"], "leaf", FAR),
     box(0.007, "bh", "lt + 0.004", ["x", 0.03, "zl"], "ebonised", NEAR, let=dict(k="floor(i / (nb - 1))", x="(k == 0 ? -1 : 1) * lw * (i % (nb - 1) + 1) / nb", bh="spring + " + G.top("x") + " - 0.09"), count="style == 2 ? 0 : 2 * (nb - 1)", when="!has || k == 1 || abs(x - wx) > ww / 2 + 0.03", moves="leaf", hide="left right top bottom"),
     tube(0.01, [["0", 0, 0], ["0", "wh - 0.12", 0]], ["wx - ww / 2 + ww * (i + 1) / 4", "wy + 0.03", "zl + lt * 0.43 - 0.007"], "ebonised", NEAR, count="has && style != 2 ? 3 : 0", section="square", moves="wicket"),
     # rows of nails, in pairs, and one all round
     when_("style == 0", [spike("nail", "nail * 0.6", "x", "y", "zl + lt / 2 - 0.001", 0, "iron", let=dict(k="floor(i / (rows_ * cols_))", q="i % (rows_ * cols_)", r="floor(q / cols_)", x="(k == 0 ? -1 : 1) * (0.09 + (lw - 0.18) * (q % cols_ + 0.5) / cols_)", y="0.16 + (spring - 0.2) * floor(r / 2) / max(rows_ / 2 - 1, 1) + (r % 2 == 0 ? 0 : 1.5) * nail"), count="2 * rows_ * cols_", when="!has || k == 1 || abs(x - wx) > ww / 2 + nail || y > wy + wh + nail || y < wy - nail", moves="leaf"),
         spike("nail", "nail * 0.6", "wx + ww * ((i % 4) / 3 - 0.5) * 0.8", "wy + 0.1 + (wh - br - 0.16) * floor(i / 4) / 3", "zl + lt * 0.43 - 0.001", 0, "iron", count="has ? 16 : 0", moves="wicket"), G.along("-0.02 - 1.6 * nail", lambda x, y, a, let, n: spike("nail", "nail * 0.6", x, f"spring + {y}", "zl + lt / 2 - 0.001", a, "iron", let=let, count=n, moves="leaf"), first=1, crown=False)]),
     when_("style == 1", [box("lw * 0.8", "0.02 + nail", 0.014, ["(k == 0 ? -1 : 1) * (lw * 0.6 - 0.02)", "spring * (q + 0.5) / nst", "zl + lt / 2 + 0.006"], "iron", MID, let=dict(k="floor(i / nst)", q="i % nst"), count="2 * nst", when="k == 1 || !has", moves="leaf", hide="back"), box("has ? lw - 0.06 - abs(wx) - ww / 2 : 0.1", "0.02 + nail", 0.014, ["-lw + 0.02 + (lw - 0.06 - abs(wx) - ww / 2) / 2", "spring * (i + 0.5) / nst", "zl + lt / 2 + 0.006"], "iron", MID, count="has ? nst : 0", moves="leaf", hide="back"),
         part("tube", "iron", NEAR, ["(k == 0 ? -1 : 1) * lw * (0.3 + 0.34 * (floor(q / 2) % 2))", "spring * (floor(q / 4) + 0.5) / nst", "zl + lt / 2 + 0.006"], points=[[0.007, "-0.3 * nail"], [0.007, "0.3 * nail"], [-0.007, "0.3 * nail"], [-0.007, "-0.3 * nail"]], path=[[f"{num(math.sin(math.radians(a)) * f)} * cr_ * (k == 0 ? 1 : -1)", f"{num(1 - math.cos(math.radians(a)) * f)} * cr_ * (q % 2 == 0 ? 1 : -1)", 0] for a, f in ((0, 1), (60, 1), (120, 0.96), (180, 0.88), (250, 0.66))], let=dict(k="floor(i / (4 * nst))", q="i % (4 * nst)", cr_="min(lw * 0.13, spring * 0.36 / nst)"), count="8 * nst", when="k == 1 || !has", moves="leaf")]),
     when_("style == 2", [box("pw_", "ph_", 0.05, ["(k == 0 ? -1 : 1) * (0.1 + (lw - 0.2) * (q % 2 + 0.5) / 2)", "0.12 + (spring - 0.16) * floor(q / 2) / np_", "zl + (f == 0 ? 1 : -1) * lt / 2"], "leaf", NEAR, let=dict(k="floor(i / (4 * np_))", f="floor((i % (4 * np_)) / (2 * np_))", q="i % (2 * np_)", pw_="(lw - 0.2) / 2 - 0.05", ph_="(spring - 0.16) / np_ - 0.06"), count="8 * np_", when="!has || k == 1", round=0.018, moves="leaf")]),
     box("ww * 0.72", "wh * 0.27", 0.04, ["wx", "wy + 0.1 + (wh - 0.2) * (i % 3) / 3", "zl + (i < 3 ? 1 : -1) * lt * 0.43"], "leaf", NEAR, count="has && style == 2 ? 6 : 0", round=0.014, moves="wicket"),
     # behind: rails, and the ring of each leaf in front
     box("lw - 0.1", "clamp(lw * 0.14, 0.12, 0.24)", 0.05, ["(k == 0 ? -1 : 1) * lw / 2", "0.1 + (spring - 0.4) * (i % 3) / 2", "zl - lt / 2 - 0.02"], "leaf", MID, let=dict(k="floor(i / 3)"), count="style == 2 ? 0 : 6", when="!has || k == 1 || i == 0", moves="leaf", hide="front"), box("ww - 0.14", 0.1, 0.04, ["wx", "wy + 0.12 + (wh - 0.5) * i", "zl - lt * 0.43 - 0.015"], "leaf", NEAR, count="has && style != 2 ? 2 : 0", moves="wicket", hide="front"),
     lathe([[0.075, -0.012], [0.09, 0], [0.075, 0.012], [0.062, 0], [0.075, -0.012]], ["i == 0 && has ? wx + ww * 0.24 : (i == 0 ? -1 : 1) * 0.17", "i == 0 && has ? wy + 0.95 : min(1.25, spring * 0.5)", "zl + lt / 2 + 0.03"], "iron", NEAR, count="has ? 1 : 2", when="1", turn=[90, 0, 0], moves="ringer") if False else [],
     *[tube(0.011, [[f"0.085 * {num(math.cos(math.radians(a)))}", f"0.085 * {num(math.sin(math.radians(a)))}", 0] for a in range(0, 361, 36)], [x, y, "zl + lt / 2 + 0.03"], "iron", NEAR, moves=mv, **k) for x, y, mv, k in ((f"{side} * 0.2", "min(1.25, spring * 0.5)", "leaf", dict(count=2, when="i == 1 || !has")), ("wx + ww * 0.3", "wy + 0.9", "wicket", dict(when="has")))],
     *[spike(0.085, 0.045, x, y, "zl + lt / 2 - 0.004", 45, "iron", moves=mv, **k) for x, y, mv, k in ((f"{side} * 0.2", "min(1.25, spring * 0.5) + 0.085", "leaf", dict(count=2, when="i == 1 || !has")), ("wx + ww * 0.3", "wy + 0.985", "wicket", dict(when="has")))]],
    {**G.let, "spring": "h - ar", "lt": "0.09", "zl": "-wall / 2 + 0.07", "lw": "ax0 - 0.012", "has": "door && w >= 2.2 && spring > 2.1 ? 1 : 0", "ww": "clamp(lw * 0.62, 0.6, 0.85)", "wh": "min(1.85, spring - 0.35)", "wx": "-lw * 0.5", "wy": "0.16", **K.let, "nail": NAIL, "nb": "max(3, min(16, round(lw / 0.22)))", "cols_": "max(3, min(8, round((lw - 0.18) / (nail * 2.9))))", "rows_": "2 * clamp(round(spring / 0.62), 2, 6)", "nst": "clamp(round(spring / 1.0), 2, 6)", "np_": "clamp(round(spring / 0.75), 2, 8)", "nq": "max(3, round(spring / 0.42))"},
    cut=dict(w="w", h="h"), clear=dict(front=1.5, back="w / 2"), over=0.35, loose=True,
    moving=[{**HUNG("ax0", "zl - lt / 2"), "each": 2}, dict(id="wicket", name=two("Porta pequena", "Wicket"), kind="hinge", axis=[0, 1, 0], each="has ? 1 : 0", at=["wx - ww / 2", 0, "zl - lt / 2"], open=88, seconds=0.9, on="leaf")], anchors=STAND(), facts=[fact("clear", "Vão livre", "Clear opening", "2 * ax0", "m"), fact("nails", "Cravos", "Nails", "style == 0 ? 2 * rows_ * cols_ : 0")])

# ------------------------------------------------------------------ the moon gate: a circle whose foot is cut by the floor
N = Head("a", "w", ("horseshoe",), form="0", rise="w - sink", n=24, limits=dict(horseshoe=(1.2, 1.9, 1.985)))
R8 = "(aa / cos(22.5))"
eight = lambda d: [[f"({R8} + ({d}) * 1.0824) * {num(math.cos(math.radians(a)))}", f"({R8} + ({d}) * 1.0824) * {num(math.sin(math.radians(a)))}"] for a in [22.5 + 45 * k for k in range(8)]]
moon = recipe("door_moon", "Moon gate", M + "circles of 1.60 to 3 m across, their foot 5 to 25 cm under the floor so that one steps over a short sill; ring of grey brick or stone of 8 to 25 cm standing 2 to 6 cm out of both faces; also as an octagon",
    ["w + 2 * rim", "w - sink + rim", "wall + 0.12"],
    [W(2.3, 1.4, 5, "Diâmetro", "Diameter"), length("sink", "Quanto o piso corta o círculo", "How much the floor cuts off", 0.14, 0.04, 0.6), WALL(0.3), choice("shape", "Forma", "Shape", "moon", ("moon", "Lua cheia", "Full moon"), ("eight", "Octógono", "Octagon")), length("rim", "Largura do aro", "Width of the ring", 0.16, 0.06, 0.4), choice("trim", "Aro", "Ring", "smooth", ("smooth", "Pedra lisa", "Smooth stone"), ("brick", "Tijolos em leque", "Fanned bricks"), ("round_", "Bordão", "Rounded")), switch("leaves", "Duas folhas de madeira", "Two timber leaves", False), STONE("limestone_grey", "Aro e soleira", "Ring and sill"), TIMBER("lacquer_vermilion", "leaves"), FACE("wall_white")],
    [when_("shape == 0", [N.wall("w", "ar", "wall", 0, "face", NEAR), N.wall("w", "ar", "wall", 0, "face", FROM_MID, every=4),
        N.band(-0.02, "trim == 0 ? rim : 0.03", "wall + (trim == 0 ? 0.08 : 0.02)", 0, 0, "stone", NEAR), N.band(-0.02, "rim", "wall + 0.08", 0, 0, "stone", [1, 1], every=2), N.band(-0.02, "rim", "wall + 0.08", 0, 0, "stone", FAR, every=4),
        *[N.sweep([["q_", 0], ["q_ * 0.87", f"{s} * q_ * 0.5"], ["q_ * 0.5", f"{s} * q_ * 0.87"], [0, f"{s} * q_"], ["-0.5 * q_", f"{s} * q_ * 0.87"], ["-0.87 * q_", f"{s} * q_ * 0.5"], ["-q_", 0]][::int(s)], 0, "stone", NEAR, "rim / 2 + 0.01", let=dict(q_="rim / 2"), z=f"{s} * (wall / 2 - 0.004)", when="trim == 2") for s in ("1", "-1")],
        when_("trim == 1", N.stones(0.0, "rim", "wall + 0.07", 0, 0, "stone", NEAR, each=1, joint=0.008)),
        N.half(-0.024, 0.05, 0.003, 0, 0, "leaf", ALL, count="leaves ? 2 : 0", moves="leaf", every=2, grain="y"), box(0.006, "bh - 0.1", 0.056, ["x", 0.05, 0], "ebonised", NEAR, let=dict(k="floor(i / 5)", x="(k == 0 ? -1 : 1) * ax0 * 0.98 * (i % 5 + 1) / 6", bh=N.top("x", 2)), count="leaves ? 10 : 0", moves="leaf", hide="left right top bottom"),
        box("aa * 0.62", 0.09, 0.078, [f"{side} * aa * 0.36", "ao + (i < 2 ? -0.5 : 0.42) * aa", 0], "leaf", NEAR, count="leaves ? 4 : 0", round=0.005, moves="leaf")]),
     when_("shape == 1", [upright([[0, 0], ["0.5858 * aa", 0], [0, "0.5858 * aa"]], "wall", [0, 0, 0], "face", ALL, count=0) if False else [], prism("wall", [["aa + 0.002", "0.4142 * aa"], ["aa + 0.002", "aa + 0.002"], ["0.4142 * aa", "aa + 0.002"]], [0, "ao", 0], "face", ALL, count=2, turn=[0, "i * 180", 0], joined=True), prism("wall", [["0.4142 * aa + aa - ao", "-ao"], ["aa + 0.002", "-ao"], ["aa + 0.002", "-0.4142 * aa"]], [0, "ao", 0], "face", ALL, count=2, turn=[0, "i * 180", 0], joined=True),
        prism("wall + 0.08", eight("rim"), [0, "ao", 0], "stone", ALL, holes=[eight(-0.02)], round="trim == 2 ? 0.03 : 0.006"), prism(0.05, [["0.003", "-ao + 0.012"], ["0.4142 * aa + aa - ao - 0.03", "-ao + 0.012"], ["aa - 0.026", "-0.4142 * aa"], ["aa - 0.026", "0.4142 * aa"], ["0.4142 * aa", "aa - 0.026"], ["0.003", "aa - 0.026"]], [0, "ao", 0], "leaf", ALL, count="leaves ? 2 : 0", turn=[0, "i == 0 ? 180 : 0", 0], moves="leaf", grain="y")]),
     lathe([[0.05, -0.008], [0.064, 0], [0.05, 0.008], [0.036, 0], [0.05, -0.008]], [f"{side} * 0.12", "ao", "i < 2 ? 0.045 : -0.045"], "brass", NEAR, count="leaves ? 4 : 0", turn=[90, 0, 0], moves="leaf"),
     box("2 * ax0 - 0.02", 0.03, "wall + 0.02", [0, -0.012, 0], "stone", MID, round=0.004)],
    {**N.let}, cut=dict(w="w", h="ar"), below=0.6, over=0.2, loose=True, clear=dict(front=1, back=1), moving=[{**HUNG("ax0 * 0 + aa - 0.03", 0, "88"), "each": "leaves ? 2 : 0"}], anchors=STAND(), facts=[fact("clear", "Passagem no piso", "Passage at the floor", "2 * ax0", "m")])

if __name__ == "__main__":
    save(carved, iwan, monumental, moon)
