"""build.windows, of other lands and times: tracery, roses, bays and screens drawn from photographs, with the heads of arches.py. Usage: python3 tools/make.py openings_world2.py"""
from arches import *

M = "Usual sizes: "
W = lambda d, lo, hi, pt="Largura do vão", en="Opening width": length("w", pt, en, d, lo, hi, "x")
H = lambda d, lo, hi, pt="Altura do vão", en="Opening height": length("h", pt, en, d, lo, hi, "y")
SILL = lambda d=1.0, hi=4.0: length("sill", "Peitoril (altura do piso)", "Sill height", d, 0, hi, "y", at=[0, 0, 0], moves="place")
WALL = lambda d=0.3, hi=1.5: {**wall(d), "max": hi}
STONE = lambda d="limestone", pt="Pedra", en="Stone", id="stone", when=None: stuff(id, pt, en, d, "stone masonry rock wall wood paint", when)
FACE = lambda when=None: stuff("face", "Parede junto ao arco", "Wall beside the arch", "wall_render", "wall stone masonry plaster earth rock paint", when)
INNER = lambda when=None: stuff("inner", "Parede por dentro", "Wall inside", "wall_paint", "wall stone masonry plaster earth rock paint", when)
WOOD = lambda d, pt="Madeira", en="Wood", id="wood", when=None: stuff(id, pt, en, d, "wood paint metal", when)
GLASS = lambda d="glass_tint", when=None: stuff("glass", "Vidro", "Glass", d, "glass", when)
when_ = lambda c, parts: [{**p, "when": f"({p['when']}) && ({c})" if "when" in p else c} for p in flat_list(parts)]
side = "(i % 2 == 0 ? -1 : 1)"
spike = lambda s, tall, x, y, z, a, m, lv=NEAR, **k: box(s, tall, s, [x, f"{y} - ({tall}) / 2", f"{z} + ({tall}) / 2"], m, lv, turn=[-90, 0, a], taper=0.12, hide="top", **k)
COLOURS = ["glass_cobalt", "glass_ruby", "glass_cobalt", "glass_amber", "glass_green"]
nose = lambda b, d: [[f"{b} / 2", 0], [f"{b} * 0.2", f"{d} / 2"], [f"-{b} * 0.2", f"{d} / 2"], [f"-{b} / 2", 0], [f"-{b} * 0.2", f"-{d} / 2"], [f"{b} * 0.2", f"-{d} / 2"]]  # a mullion's section: chamfered to a narrow nose on both sides, the glass at its widest
area = lambda e: fact("glass_m2", "Área de vidro", "Glass area", e, "m2")
stool = lambda w_, m="stone", lv=MID: [profile([["-wall / 2 - 0.02", 0], ["wall / 2 + 0.07", 0], ["wall / 2 + 0.07", 0.03], ["zt + 0.04", "min(0.16, 0.07 + wall * 0.2)"], ["-wall / 2 - 0.02", "min(0.16, 0.07 + wall * 0.2)"]], w_, [0, 0, 0], m, lv, joined=True)]  # a sill that slopes to the outside

# ------------------------------------------------------------------ tracery. All of it is circles that touch: the lights are the great arch made smaller, and what stands on them touches them and it
A = Head("a", "w", ("pointed",), form="0", limits=dict(pointed=(1.02, 1.6, 2.5)))
S = Head("s", "2 * ai / nl", ("pointed",), form="0", rise="figure == 1 ? sqrt(max(0.0001, ri_ * ri_ - pow(ri_ - ai / nl, 2))) : ri / nl", n=8, limits=dict(pointed=(1.0, 1.7, 9)))
T = Head("t", "2 * ai / nl - 1.1 * b2", ("trefoil",), form="0", rise="0.86 * (sr - b2 * 0.6)", n=8, limits=dict(trefoil=(0.3, 1, 9)))
G = Head("m", "ai", ("pointed",), form="0", rise="ri / 2", n=8, limits=dict(pointed=(1.0, 1.7, 9)))
arc = [[f"side_ * (xm - ri_ + ri_ * cos({num(k / 7)} * fi))", f"ri_ * sin({num(k / 7)} * fi)", 0] for k in range(8)]
three = "(nl == 3 || nl == 6)"
eye = dict(  # the i-th circle: its middle and its radius. First those of the great arch, then those of its two halves, half the size
    half="nl == 4 && i > 0 || nl == 6 && i > 2 ? 1 : 0", j="nl == 4 ? 0 : nl == 6 ? (i == 6 ? 0 : (i - (half ? 0 : 0)) % 3) : i", g="nl == 6 && half ? floor((i - 1) / 3) : i - 1")
rings = "nl == 1 ? 0 : nl == 2 ? 1 : nl == 3 ? 3 : nl == 4 ? 3 : 7"
place = dict(top="nl == 2 || i == 0 && nl != 3 ? 1 : 0",  # one alone on two arches
             grp="nl == 3 ? 0 : nl == 4 ? (i == 1 ? -1 : i == 2 ? 1 : 0) : nl == 6 ? (i == 0 ? 0 : i < 4 ? -1 : 1) : 0", kk="nl == 3 ? i : nl == 6 ? (i - 1) % 3 : 0", f="grp == 0 && (nl != 6 || i == 0) || nl == 3 ? 1 : 0.5",
             trio="nl == 3 || nl == 6 && i > 0 ? 1 : 0", ex="grp * ai / 2 + (trio ? (kk == 0 ? -1 : kk == 1 ? 1 : 0) * ai / 3 * f : 0)", ey="(trio ? (kk < 2 ? y1 : y2) : y0) * f", er="(trio ? (kk < 2 ? q1 : q2) : q0) * f")
eyes = lambda shape_, m, lv, z, c, **k: shape_(["ex", "spring + ey", z], m, lv, let=place, count=f"figure == 0 ? {rings} : 0", when=c, **k)
tracery = recipe("window_tracery", "Traceried window", M + "lights of 40 to 80 cm between mullions of 12 to 25 cm by 20 to 40 cm, windows of 1 to 6 m by 2.50 to 12 m, glass in lead of 3 to 8 cm panes tied to bars every 40 to 60 cm",
    ["w + 0.5", "h + 0.35", "wall + 0.3"],
    [W(2.2, 0.8, 6), H(4.2, 1.8, 12), SILL(1.0, 5), WALL(0.4), choice("figure", "Rendilhado", "Tracery", "circles", ("circles", "Círculos lobados", "Foiled circles"), ("crossed", "Arcos cruzados", "Crossing arches"), ("panels", "Montantes até o arco", "Mullions up to the arch")), choice("lights", "Vãos entre montantes", "Lights", "three", ("two", "2", "2"), ("three", "3", "3"), ("four", "4", "4"), ("six", "6", "6")), A.height(0.5), count("bars", "Travessas", "Transoms", 0, 0, 4),
     choice("glazing", "Vidros", "Glazing", "colour", ("clear", "Claros", "Clear"), ("colour", "Coloridos", "Coloured")), switch("hood", "Moldura e pingadeira por fora", "Label and dripstone outside", True), STONE("limestone"), GLASS("glass_smoke", "glazing == 0"), FACE(), INNER()],
    [A.wall("w", "ar", "wall", "spring", "face", NEAR, inside="inner"), A.wall("w", "ar", "wall", "spring", "face", [1, 1], every=2), A.wall("w", "ar", "wall", "spring", "face", FAR, every=6), stool("w"),
     # the frame, moulded, and the reveal
     A.sweep([["0.5 * fr", "-0.1"], ["0.5 * fr", "fz"], ["0.2 * fr", "fz"], ["-0.1 * fr", "0.6 * fz"], ["-0.1 * fr", "0.35 * fz"], ["-0.5 * fr", "0.03"], ["-0.5 * fr", "-0.06"], ["-0.2 * fr", "-0.1"]], "spring", "stone", NEAR, "-0.5 * fr", "spring - 0.05", let=dict(fz="wall / 2 - zt - 0.004"), z="zt"), A.band("-fr", 0, "0.2", "spring", "zt", "stone", [1, 1], "spring - 0.05", 2), A.band("-fr", 0.14, "0.2", "spring", "wall / 2 - 0.09", "stone", FAR, "spring", 6),
     A.band(-0.008, 0.002, "wall / 2 + zt", "spring", "(zt - wall / 2) / 2", "stone", NEAR, "spring", 2),
     when_("hood", [A.band(0, 0.15, 0.03, "spring", "wall / 2 + 0.012", "stone", MID, "spring - 0.03", 2), A.sweep([[-0.035, -0.02], [0.05, -0.02], [0.05, 0.05], [-0.01, 0.09], [-0.035, 0.06]], "spring", "stone", NEAR, 0.16, 0.06, z="wall / 2 + 0.012"), box(0.13, 0.13, 0.1, [f"{side} * (aa + 0.165)", "spring - 0.17", "wall / 2 + 0.05"], "stone", NEAR, count=2, round=0.012)]),
     # upright bars, the heads of the lights, the arches of the second order
     part("tube", "stone", NEAR, ["-ai + 2 * ai * (i + 1) / nl", 0, "zt"], points=nose("bb", "dd"), path=[[0, 0.06, 0], [0, "spring + up", 0]], let=dict(first="nl % 2 == 0 && i + 1 == nl / 2 || figure > 0 ? 1 : 0", bb="first ? b1 : b2", dd="first ? d1 : d2", x_="abs(-ai + 2 * ai * (i + 1) / nl)", up="figure == 2 ? sqrt(max(0, ri_ * ri_ - pow(x_ + cx, 2))) : 0"), count="nl - 1"),
     box("b2 * 0.6", "spring - 0.05 + up", "d2", ["-ai + 2 * ai * (i + 1) / nl", 0.05, "zt"], "stone", FROM_MID, let=dict(x_="abs(-ai + 2 * ai * (i + 1) / nl)", up="figure == 2 ? sqrt(max(0, ri_ * ri_ - pow(x_ + cx, 2))) : 0"), count="nl - 1", hide="top bottom"),
     *[S.sweep(nose("b2", "d2"), "spring", "stone", NEAR, x="-ai + 2 * ai * (i + 0.5) / nl", z="zt", count="figure == 1 ? 0 : nl"), S.band("-0.3 * b2", "0.3 * b2", "d2", "spring", "zt", "stone", [1, 1], every=2, x="-ai + 2 * ai * (i + 0.5) / nl", count="figure == 1 ? 0 : nl")],
     S.between(T, 0, 0, 0.06, "spring", "zt", "stone", NEAR, x="-ai + 2 * ai * (i + 0.5) / nl", count="nl"),
     G.sweep(nose("b1", "d1"), "spring", "stone", NEAR, x="(i == 0 ? -1 : 1) * ai / 2", z="zt", count="figure == 0 && nl >= 4 ? 2 : 0"), G.band("-0.3 * b1", "0.3 * b1", "d1", "spring", "zt", "stone", [1, 1], every=2, x="(i == 0 ? -1 : 1) * ai / 2", count="figure == 0 && nl >= 4 ? 2 : 0"),
     part("tube", "stone", NEAR, [0, "spring", "zt"], points=nose("b1", "d1"), path=[[f"side_ * (xm - ri_ + ri_ * cos({num(k / 7)} * fi))", f"-0.002 + ri_ * sin({num(k / 7)} * fi)", 0] for k in range(8)], let=dict(side_=side, m_="floor(i / 2) + 1", xm="-ai + 2 * ai * m_ / nl", s_="ai - xm", fi="atan2(sqrt(max(0.0001, 1 - pow((cx + s_ / 2) / ri_, 2))), (cx + s_ / 2) / ri_)"), count="figure == 1 ? 2 * (nl - 1) : 0"),
     part("tube", "stone", FROM_MID, [0, "spring", "zt"], points=[["b1 * 0.3", "-d1 * 0.4"], ["b1 * 0.3", "d1 * 0.4"], ["-b1 * 0.3", "d1 * 0.4"], ["-b1 * 0.3", "-d1 * 0.4"]], path=[[f"side_ * (xm - ri_ + ri_ * cos({num(k / 3)} * fi))", f"-0.002 + ri_ * sin({num(k / 3)} * fi)", 0] for k in range(4)], let=dict(side_=side, m_="floor(i / 2) + 1", xm="-ai + 2 * ai * m_ / nl", s_="ai - xm", fi="atan2(sqrt(max(0.0001, 1 - pow((cx + s_ / 2) / ri_, 2))), (cx + s_ / 2) / ri_)"), count="figure == 1 ? 2 * (nl - 1) : 0"),
     # mullions up to the arch: a thinner one over every light, and a cross bar where they start
     when_("figure == 2", [box("b2 * 0.55", "hi_ - sr", "d2 * 0.8", ["x_", "spring + sr - 0.01", "zt"], "stone", MID, let=dict(x_="-ai + 2 * ai * (i + 0.5) / nl", hi_="sqrt(max(0, ri_ * ri_ - pow(abs(x_) + cx, 2)))"), count="nl", hide="top bottom", when="hi_ > sr + 0.06"), box("2 * min(ai, sqrt(max(0.01, ri_ * ri_ - yb * yb)) - cx)", "b2 * 0.6", "d2 * 0.9", [0, "spring + yb", "zt"], "stone", MID, let=dict(yb="sr + (ri - sr) * 0.3 * (i + 1) - 0.0"), count=2, hide="left right")]),
     # circles
     eyes(lambda at, m, lv, **k: prism("i == 0 ? d1 : d2", circle("er + 0.012", 20), at, m, lv, holes=[circle("er - 0.62 * b2", 20)], **k), "stone", NEAR, "zt", "1"), eyes(lambda at, m, lv, **k: prism(0.055, circle("er - 0.4 * b2", 16), at, m, lv, holes=[foils(4, "er - 0.95 * b2", 4)], **k), "stone", NEAR, "zt", "er < 0.24 * ai || trio"), eyes(lambda at, m, lv, **k: prism(0.055, circle("er - 0.4 * b2", 16), at, m, lv, holes=[foils(6, "er - 0.95 * b2", 4)], **k), "stone", NEAR, "zt", "!(er < 0.24 * ai || trio)"),
     eyes(lambda at, m, lv, **k: prism("d2", circle("er", 10), at, m, lv, holes=[circle("er - 1.1 * b2", 10)], **k), "stone", [1, 1], "zt", "1"), eyes(lambda at, m, lv, **k: prism("d2", circle("er", 6), at, m, lv, holes=[circle("er - 1.1 * b2", 6)], **k), "stone", FAR, "zt", "i == 0"),
     box("2 * ai + 0.02", "b2", "d2 * 0.95", [0, "0.1 + (spring - 0.1) * (i + 1) / (bars + 1)", "zt"], "stone", ALL, count="bars", hide="left right"),
     # glass: one clear sheet and its leads; or panes of colour, light by light, with the colour of night over them
     A.fill("-0.6 * fr", 0.006, "spring", "zt", "glass", MID, "spring - 0.08", 2, when="glazing == 0"), A.fill("-0.6 * fr", 0.006, "spring", "zt", "glass_cobalt", MID, "0", 2, when="glazing == 1"), box("2 * ai", "spring", 0.006, [0, 0.05, "zt"], ["glass_cobalt"], [1, 1], when="glazing == 1", hide="left right top bottom"), A.fill("-0.6 * fr", 0.006, "spring", "zt", "glass", FAR, "spring - 0.08", 6, when="glazing == 0"), A.fill("-0.6 * fr", 0.006, "spring", "zt", "glass_cobalt", FAR, "spring - 0.08", 6, when="glazing == 1"),
     box("(lw_ - 0.02) / 2 - 0.004", "ph - 0.008", 0.005, ["-ai + 2 * ai * (q + 0.5) / nl + ((i % 2) - 0.5) * (lw_ - 0.02) / 2", "0.1 + ph * floor((i % (2 * np)) / 2) + 0.004", "zt"], COLOURS, NEAR, let=dict(q="floor(i / (2 * np))"), count="glazing == 1 ? nl * np * 2 : 0", pick="floor((i % (2 * np)) / 2) % 5 + (i % 2) * 2 + q", hide="left right top bottom"),
     box("min(lw_, ph) * 0.5", "min(lw_, ph) * 0.5", 0.008, ["-ai + 2 * ai * (floor(i / np) + 0.5) / nl", "0.1 + ph * (i % np + 0.5) - min(lw_, ph) * 0.25", "zt"], ["glass_amber", "glass_ruby", "glass_green"], NEAR, count="glazing == 1 ? nl * np : 0", turn=[0, 0, 45], pick="i % np + floor(i / np)", hide="left right top bottom"),
     box("2 * ai", 0.01, 0.014, [0, "0.1 + ph * i - 0.005", "zt"], "lead_came", NEAR, count="np + 1", hide="left right"), box(0.01, "spring - 0.1", 0.014, ["-ai + 2 * ai * (floor(i / nc) + 0.5) / nl + (nc == 1 ? 0 : (i % nc - (nc - 1) / 2) * lw_ / (nc + 1))", 0.1, "zt"], "lead_came", NEAR, count="nl * nc", hide="top bottom")],
    {**A.let, "nl": "lights == 3 ? 6 : lights + 2", "spring": "max(h - ar, 0.5)", "fr": "clamp(w * 0.05, 0.07, 0.2)", "zt": "min(0, max(wall / 2 - 0.16, 0.02 - wall / 2))", "ai": "aa - fr", "cx": "aq - aa", "ri_": "aq - fr", "ri": "sqrt(ri_ * ri_ - cx * cx)", "b1": "clamp(w * 0.055, 0.07, 0.2)", "b2": "clamp(ai / nl * 0.17, 0.045, 0.13)", "d1": "0.2", "d2": "0.15",
     **S.let, **T.let, **G.let, "q0": "(ri_ * ri_ - cx * cx) / (3 * ri_)", "y0": "sqrt(ri_ * q0 + q0 * q0)", "e3": "ai / 3", "q1": "min(e3 * 0.98, (ri_ * ri_ - pow(e3 + cx, 2)) * 3 / (8 * ri_))", "y1": "sqrt(pow(ri_ / 3 + q1, 2) - ri_ * ri_ / 9)", "al": "(ri_ * ri_ - cx * cx - q1 * q1 + y1 * y1 + e3 * e3) / (2 * (ri_ + q1))", "be": "y1 / (ri_ + q1)", "b_": "2 * be * (al - ri_)", "a_": "1 - be * be", "c_": "2 * ri_ * al - (ri_ * ri_ - cx * cx) - al * al", "y2": "(-b_ + sqrt(b_ * b_ - 4 * a_ * c_)) / (2 * a_)", "q2": "max(0.06, al - be * y2)",
     "lw_": "2 * ai / nl - b2", "np": "clamp(round((spring - 0.1) / max(0.3, lw_ * 0.8)), 2, 14)", "ph": "(spring - 0.1) / np", "nc": "glazing == 1 ? 1 : max(1, round(lw_ / 0.16) - 1)"},
    cut=dict(w="w", h="spring + ar"), over=0.4, loose=True, facts=[fact("lights", "Vãos", "Lights", "nl"), area("2 * ai * spring + ai * ri * 1.3")])

if __name__ == "__main__":
    save(tracery)
