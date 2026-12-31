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
COLOURS = ["stain_blue", "stain_ruby", "stain_blue", "stain_pearl", "stain_green"]
nose = lambda b, d: [[f"{b} / 2", 0], [f"{b} * 0.2", f"{d} / 2"], [f"-{b} * 0.2", f"{d} / 2"], [f"-{b} / 2", 0], [f"-{b} * 0.2", f"-{d} / 2"], [f"{b} * 0.2", f"-{d} / 2"]]  # a mullion's section: chamfered to a narrow nose on both sides, the glass at its widest
area = lambda e: fact("glass_m2", "Área de vidro", "Glass area", e, "m2")
stool = lambda w_, m="stone", lv=MID: [profile([["-wall / 2 - 0.02", 0], ["wall / 2 + 0.07", 0], ["wall / 2 + 0.07", 0.03], ["zt + 0.04", "min(0.16, 0.07 + wall * 0.2)"], ["-wall / 2 - 0.02", "min(0.16, 0.07 + wall * 0.2)"]], w_, [0, 0, 0], m, lv, joined=True)]  # a sill that slopes to the outside

# ------------------------------------------------------------------ glass in lead, coloured
def lit(picture, x, y, z, w_, h_, n, turn=None, let=None, when=None, lv=ALL, **k):
    """A light filled with a drawn picture of leaded glass (tools/make_openings_textures.py), w_ by h_, from the middle of its foot."""
    return part("card", "glass_picture", lv, [x, y, z], size=[w_, h_], picture=f"glass_{picture}", turn=turn, count=n, let=let, when=when, **k)


def medal(kind, x, y, z, r, n, let=None, when=None, a="0", lv=ALL):
    return lit(f"medal_{kind}" if kind != "eye" else "eye", f"{x} + ({r}) * sin({a})", f"{y} - ({r}) * cos({a})", z, f"2 * ({r})", f"2 * ({r})", n, [0, 0, a], let, when, lv)


# the section of a ring of stone: a roll between two hollows, a softer one behind. b: half its width, d: how far the roll stands out
def roll_ring(x, y, r, b, d, n, let=None, when=None, z="zt", lv=NEAR):
    pts = [(-1, -0.12), (0, -0.7), (1, -0.12), (0.9, 0.2), (0.5, 0.34), (0.3, 0.9), (-0.3, 0.9), (-0.5, 0.34), (-0.9, 0.2), (-1, -0.12)]
    few = [(-1, -0.12), (0, -0.7), (1, -0.12), (0.5, 0.7), (-0.5, 0.7), (-1, -0.12)]
    ring_ = lambda q, l: part("lathe", "stone", l, [x, y, z], points=[[f"({r}) + {num(u)} * ({b})", f"{num(v)} * ({d})"] for u, v in q], turn=[90, 0, 0], count=n, let=let, when=when)
    return [ring_(pts, NEAR), ring_(few, [1, 1])]


def cusped(k, x, y, r, w_, n, let=None, when=None, turn=None, start=90.0, per=10, z="zt", size=1.22, band_=None, edge=(-30, 35, 90, 145, 210), disc_=24):
    """What stands within a ring of radius r: k true round foils, their edge a slender roll, a plate behind it that ends in the points; band_: no plate, the foil stands free and glass fills what it leaves of the circle."""
    shape_ = foils(k, r, per, size, start)
    kw = dict(count=n, let=let, when=when, turn=turn)
    outer = foils(k, f"({r}) + {w_} * 0.7", per, size, start) if band_ else circle(f"({r}) * 1.02", disc_)
    return [prism(0.07, outer, [x, y, f"{z} - 0.012"], "stone", NEAR, holes=[foils(k, f"({r}) - {w_} * (0.3 + {1 if band_ else 0})", per, size, start)], **kw), part("tube", "stone", NEAR, [x, y, f"{z} + 0.02"], points=[[f"{w_} * {num(math.cos(math.radians(q)))}", f"{w_} * {num(math.sin(math.radians(q)))}"] for q in edge], path=[[*q, 0] for q in shape_ + shape_[:1]], **kw), prism(0.08, foils(k, f"({r}) + {w_} * 0.7", 4, size, start) if band_ else circle(f"({r}) * 1.02", 12), [x, y, z], "stone", [1, 1], holes=[foils(k, f"({r}) - {w_}", 4 if band_ else 3, size, start)], **kw)]


HALF = lambda r: [[f"{r} * {num(math.cos(math.radians(q)))}", f"{r} * {num(math.sin(math.radians(q)))}"] for q in (-35, 35, 90, 145, 215)]  # the round of a roll that lies on a plate

# ------------------------------------------------------------------ tracery. All of it is circles that touch: the lights are the great arch made smaller, and what stands on them touches them and it
A = Head("a", "w", ("pointed",), form="0", limits=dict(pointed=(1.02, 1.6, 2.5)))
S = Head("s", "2 * ai / nl", ("pointed",), form="0", rise="figure == 1 ? sqrt(max(0.0001, ri_ * ri_ - pow(ri_ - ai / nl, 2))) : figure == 3 ? hr_ : ri / nl", n=12, limits=dict(pointed=(1.0, 1.7, 9)))
T = Head("t", "2 * ai / nl - 0.9 * b2", ("trefoil",), form="0", rise="0.88 * (sr - b2 * 0.5)", n=20, limits=dict(trefoil=(0.3, 1, 9)))
G = Head("m", "ai", ("pointed",), form="0", rise="ri / 2", n=12, limits=dict(pointed=(1.0, 1.7, 9)))
bar_ = lambda b, d: [[f"{b} * {num(x)}", f"{d} * {num(y)}"] for x, y in ((0.5, -0.1), (0.5, 0.06), (0.34, 0.16), (0.24, 0.38), (0.1, 0.5), (-0.1, 0.5), (-0.24, 0.38), (-0.34, 0.16), (-0.5, 0.06), (-0.5, -0.1), (-0.22, -0.46), (0.22, -0.46))]  # a bar of tracery: a roll between two hollows to the outside, a chamfer to the room, the groove of the glass between
few_ = lambda b, d: [[f"{b} * 0.5", f"-{d} * 0.1"], [f"{b} * 0.2", f"{d} * 0.46"], [f"-{b} * 0.2", f"{d} * 0.46"], [f"-{b} * 0.5", f"-{d} * 0.1"], [0, f"-{d} * 0.46"]]
three_ = lambda b, d: [[f"{b} * 0.5", 0], [f"-{b} * 0.5", 0], [0, f"-{d} * 0.4"]]
rings = "nl == 2 ? 1 : nl == 3 ? 3 : nl == 4 ? 3 : 7"
place = dict(grp="nl == 3 ? 0 : nl == 4 ? (i == 1 ? -1 : i == 2 ? 1 : 0) : nl == 6 ? (i == 0 ? 0 : i < 4 ? -1 : 1) : 0", kk="nl == 3 ? i : nl == 6 ? (i - 1) % 3 : 0", f="grp == 0 && (nl != 6 || i == 0) || nl == 3 ? 1 : 0.5",
             trio="nl == 3 || nl == 6 && i > 0 ? 1 : 0", ex="grp * ai / 2 + (trio ? (kk == 0 ? -1 : kk == 1 ? 1 : 0) * ai / 3 * f : 0)", ey="(trio ? (kk < 2 ? y1 : y2) : y0) * f", er="(trio ? (kk < 2 ? q1 : q2) : q0) * f")
ec = dict(n=f"figure == 0 ? {rings} : 0", let=place)
of_light = "(lf_ - rg_) * (b1 - b2) / 4"  # a light between a stout bar and a slender one is not quite in the middle of its bay
sides_ = lambda k: dict(li=k, lf_="figure == 0 && (li == 0 || nl % 2 == 0 && li == nl / 2) ? 1 : 0", rg_="figure == 0 && (li == nl - 1 || nl % 2 == 0 && li + 1 == nl / 2) ? 1 : 0")
big_ = "!(er < 0.24 * ai || trio)"
xl_ = lambda k: f"(-ai + 2 * ai * (({k}) + 0.5) / nl)"
crossing = lambda sec, lv, n: part("tube", "stone", lv, [0, "spring", "zt"], points=sec, path=[[f"side_ * (xm - ri_ + ri_ * cos({num(k / n)} * fi))", f"-0.002 + ri_ * sin({num(k / n)} * fi)", 0] for k in range(n + 1)], let=dict(side_=side, m_="floor(i / 2) + 1", xm="-ai + 2 * ai * m_ / nl", s_="ai - xm", fi="atan2(sqrt(max(0.0001, 1 - pow((cx + s_ / 2) / ri_, 2))), (cx + s_ / 2) / ri_)"), count="figure == 1 ? 2 * (nl - 1) : 0")
# flowing: every bar goes on as a wave to its neighbours, so that the head fills with cells pointed above and below
net = dict(rw="floor(i / (2 * nl + 2))", q_="i % (2 * nl + 2)", s_="q_ % 2 == 0 ? 1 : -1", x0_="-ai + 2 * ai * (floor(q_ / 2) + (rw % 2) * 0.5) / nl", yb_="hr_ * rw")
wave = lambda sec, lv, n: part("tube", "stone", lv, [0, "spring", "zt"], points=sec, path=[[(lambda y: f"clamp(x0_ + s_ * ai / nl * {num((1 - math.cos(math.pi * k / n)) / 2)}, -max(0, sqrt(ri_ * ri_ - {y} * {y}) - cx), max(0, sqrt(ri_ * ri_ - {y} * {y}) - cx))")(f"min(yb_ + hr_ * {num(k / n)}, ri)"), f"min(yb_ + hr_ * {num(k / n)}, ri - {num(0.001 * (n - k))})", 0] for k in range(n + 1)], let=net, count="figure == 3 ? (2 * nl + 2) * rw_ : 0", when="abs(x0_ + s_ * ai / nl / 2) < sqrt(max(0, ri_ * ri_ - pow(yb_ + hr_ * 0.4, 2))) - cx")
cell_ = dict(rw="floor(i / nl)", q_="i % nl", xo="-ai + 2 * ai * (q_ + (rw % 2) * 0.5 + 0.0) / nl + (rw % 2) * 0", yc_="hr_ * (rw + 1)")
within = "abs(xo) + ai / nl * 0.62 < " + A.reach("yc_ + 0.2 * hr_", 2)
def smooth(p, k=3):
    """A curve through these points (corners where a point is given twice)."""
    out = []
    for a in range(len(p) - 1):
        if p[a] == p[a + 1]:
            continue
        b0, b1, b2, b3 = p[a - 1] if a else p[a], p[a], p[a + 1], p[a + 2] if a + 2 < len(p) else p[a + 1]
        for j in range(k):
            u = j / k
            out.append(tuple(0.5 * (2 * b1[c] + (b2[c] - b0[c]) * u + (2 * b0[c] - 5 * b1[c] + 4 * b2[c] - b3[c]) * u * u + (3 * b1[c] - b0[c] - 3 * b2[c] + b3[c]) * u ** 3) for c in (0, 1)))
    return out + [p[-1]]


# a cell between two waves, in shares of half its width and half its height: its outline, and the opening with a cusp at each side above and below
up_side = smooth([(0.86, 0.0), (0.78, 0.17), (0.56, 0.31), (0.3, 0.33), (0.3, 0.33), (0.4, 0.43), (0.33, 0.58), (0.14, 0.74), (0.0, 0.86)])
around = lambda half: half + [(-x, y) for x, y in half[-2::-1]] if half[-1][0] == 0 else half
scaled = lambda p: [[f"ai / nl * {num(x)}", f"hr_ * {num(y)}"] for x, y in p]


def hole_line(halves):
    top = around(up_side)
    return scaled(top if halves == 1 else top[:-1] + [(-x, -y) for x, y in top[:-1]])


def wave_line(halves):
    top = around([((1 + math.cos(math.pi * k / 10)) / 2, k / 10) for k in range(11)])
    return scaled(top if halves == 1 else top[:-1] + [(-x, -y) for x, y in top[:-1]])


tracery = recipe("window_tracery", "Traceried window", M + "lights of 40 to 80 cm between mullions of 12 to 25 cm by 20 to 40 cm, windows of 1 to 6 m by 2.50 to 12 m, glass in lead in pieces of 3 to 12 cm tied to bars every 40 to 60 cm",
    ["w + 0.5", "spring + ar + 0.35", "wall + 0.3"],
    [W(2.6, 0.9, 6), H(4.6, 1.8, 12), SILL(1.0, 5), WALL(0.45), choice("figure", "Rendilhado", "Tracery", "circles", ("circles", "Círculos lobados", "Foiled circles"), ("crossed", "Arcos cruzados", "Crossing arches"), ("panels", "Montantes até o arco", "Mullions up to the arch"), ("flowing", "Ondas", "Flowing")), choice("lights", "Vãos entre montantes", "Lights", "four", ("two", "2", "2"), ("three", "3", "3"), ("four", "4", "4"), ("six", "6", "6")), A.height(0.5), count("bars", "Travessas", "Transoms", 0, 0, 4),
     choice("glazing", "Vidros", "Glazing", "colour", ("clear", "Losangos claros", "Clear lozenges"), ("colour", "Vitral", "Stained glass")), switch("hood", "Moldura e pingadeira por fora", "Label and dripstone outside", True), STONE("limestone"), GLASS("glass_tint", "glazing == 0"), FACE(), INNER()],
    [A.wall("w", "ar", "wall", "spring", "face", NEAR, inside="inner"), A.wall("w", "ar", "wall", "spring", "face", [1, 1], every=2), A.wall("w", "ar", "wall", "spring", "face", FAR, every=4), stool("w"), box("w + 0.36", 0.07, 0.1, [0, -0.045, "wall / 2 + 0.045"], "stone", ALL, round=0.012),
     # the frame: rolls and hollows from the wall's face to the glass, a plain splay to the room
     A.sweep([["0.5 * fr", "-0.12"], ["0.5 * fr", "fz"], ["0.36 * fr", "fz"], ["0.2 * fr", "fz - 0.02"], ["0.12 * fr", "0.78 * fz"], ["0.2 * fr", "0.62 * fz"], ["0.05 * fr", "0.5 * fz + 0.012"], ["-0.1 * fr", "0.5 * fz + 0.012"], ["-0.22 * fr", "0.36 * fz + 0.012"], ["-0.12 * fr", "0.22 * fz + 0.03"], ["-0.3 * fr", 0.075], ["-0.42 * fr", 0.06], ["-0.5 * fr", 0.03], ["-0.5 * fr", -0.05], ["-0.2 * fr", -0.12]], "spring", "stone", NEAR, "-0.5 * fr", "spring - 0.05", let=dict(fz="wall / 2 - zt - 0.004"), z="zt"), A.band("-fr", 0, "0.2", "spring", "zt", "stone", [1, 1], "spring - 0.05", 2), A.band("-fr", 0.14, "wall / 2 - zt + 0.07", "spring", "(wall / 2 + zt) / 2 - 0.025", "stone", FAR, "spring", 4),
     A.band(-0.008, 0.002, "wall / 2 + zt", "spring", "(zt - wall / 2) / 2", "stone", NEAR, "spring", 1), A.band(0, 0.1, 0.02, "spring", "-wall / 2 - 0.008", "stone", MID, "spring", 2),
     when_("hood", [A.band(-0.004, 0.15, 0.03, "spring", "wall / 2 + 0.012", "stone", MID, "spring - 0.03", 1), A.sweep([[-0.035, -0.02], [0.05, -0.02], [0.056, 0.03], [0.03, 0.075], [0.0, 0.088], [-0.02, 0.07], [-0.028, 0.03]], "spring", "stone", NEAR, 0.16, 0.06, z="wall / 2 + 0.012"), A.sweep([[-0.035, -0.02], [0.054, -0.02], [0.03, 0.08], [-0.025, 0.075]], "spring", "stone", [1, 1], 0.16, 0.06, 2, z="wall / 2 + 0.012"), prism(0.1, foils(4, 0.085, 2), [f"{side} * (aa + 0.17)", "spring - 0.09", "wall / 2 + 0.05"], "stone", [1, 1], count=2), prism(0.1, foils(4, 0.085, 6), [f"{side} * (aa + 0.17)", "spring - 0.09", "wall / 2 + 0.05"], "stone", NEAR, count=2, round=0.02)]),
     A.sweep(bar_("b1", "d1"), "spring", "stone", NEAR, "-fr", "spring - 0.06", z="zt"),
     # upright bars, the heads of the lights with their cusps, the arches of the second order
     *[part("tube", "stone", lv, ["-ai + 2 * ai * (i + 1) / nl", 0, "zt"], points=sec("bb", "dd"), path=[[0, 0.06, 0], [0, "spring + up", 0]], let=dict(first="nl % 2 == 0 && i + 1 == nl / 2 || figure > 0 ? 1 : 0", bb="first ? b1 : b2", dd="first ? d1 : d2", x_="abs(-ai + 2 * ai * (i + 1) / nl)", up="figure == 2 ? sqrt(max(0, ri_ * ri_ - pow(x_ + cx, 2))) + 0.02 : 0"), count="nl - 1") for lv, sec in ((NEAR, bar_), ([1, 1], few_))], box("first ? b1 : (b1 + b2) / 2", "spring - 0.05 + up", "d2", ["-ai + 2 * ai * (i + 1) / nl", 0.05, "zt"], "stone", FAR, let=dict(first="nl % 2 == 0 && i + 1 == nl / 2 || figure > 0 ? 1 : 0", x_="abs(-ai + 2 * ai * (i + 1) / nl)", up="figure == 2 ? sqrt(max(0, ri_ * ri_ - pow(x_ + cx, 2))) + 0.02 : 0"), count="nl - 1", hide="top bottom"),
     S.band("-b2 / 2", "b2 / 2", "d2", "spring", "zt", "stone", FAR, "0", 4, x=xl_("i"), count="figure == 1 || figure == 3 ? 0 : nl"), G.band("-b1 / 2", "b1 / 2", "d1", "spring", "zt", "stone", FAR, "0", 4, x="(i == 0 ? -1 : 1) * ai / 2", count="figure == 0 && nl >= 4 ? 2 : 0"),
     S.sweep(bar_("b2", "d2"), "spring", "stone", NEAR, x=xl_("i"), z="zt", count="figure == 1 || figure == 3 ? 0 : nl"), S.sweep(few_("b2", "d2"), "spring", "stone", [1, 1], every=3, x=xl_("i"), z="zt", count="figure == 1 || figure == 3 ? 0 : nl"),
     when_("figure != 3", [prism(0.06, S.line(0) + T.line("b2 * 0.06", 0, 1)[::-1], [xl_("i"), "spring", "zt - 0.008"], "stone", NEAR, count="nl"), prism(0.07, S.line(0, 0, 3) + T.line(0, 0, 5)[::-1], [xl_("i"), "spring", "zt"], "stone", [1, 1], count="nl"), T.sweep([["b2 * 0.17", -0.004], ["b2 * 0.12", "b2 * 0.24"], [0, "b2 * 0.34"], ["-b2 * 0.12", "b2 * 0.24"], ["-b2 * 0.17", -0.004]], "spring", "stone", NEAR, "b2 * 0.12", "0.004", x=xl_("i"), z="zt + 0.022", count="nl")]),
     G.sweep(bar_("b1", "d1"), "spring", "stone", NEAR, x="(i == 0 ? -1 : 1) * ai / 2", z="zt", count="figure == 0 && nl >= 4 ? 2 : 0"), G.sweep(few_("b1", "d1"), "spring", "stone", [1, 1], every=3, x="(i == 0 ? -1 : 1) * ai / 2", z="zt", count="figure == 0 && nl >= 4 ? 2 : 0"),
     crossing(bar_("b1", "d1"), NEAR, 12), crossing(few_("b1", "d1"), [1, 1], 4), crossing(three_("b1", "d1"), FAR, 3), wave(three_("b2 * 1.15", "d1"), FAR, 2), wave(bar_("b2 * 1.15", "d1"), NEAR, 10), wave(few_("b2 * 1.15", "d1"), [1, 1], 6),
     prism(0.06, wave_line(1) + hole_line(1)[::-1], [xl_("i"), "spring", "zt - 0.008"], "stone", NEAR, count="figure == 3 ? nl : 0"), part("tube", "stone", NEAR, [xl_("i"), "spring", "zt + 0.022"], points=HALF("b2 * 0.15"), path=[[*q, 0] for q in hole_line(1)], count="figure == 3 ? nl : 0"),
     when_("figure == 3 && " + within, [prism(0.06, wave_line(2), ["xo", "spring + yc_", "zt - 0.008"], "stone", NEAR, holes=[hole_line(2)], let=cell_, count="nl * rw_"), part("tube", "stone", NEAR, ["xo", "spring + yc_", "zt + 0.022"], points=HALF("b2 * 0.15"), path=[[*q, 0] for q in hole_line(2) + hole_line(2)[:1]], let=cell_, count="nl * rw_")]),
     # mullions up to the arch: a thinner one over every light, and cross bars where they start
     when_("figure == 2", [box("b2 * 0.6", "hi_ - sr + 0.02", 0.1, ["x_", "spring + sr - 0.01", "zt"], "stone", MID, let=dict(x_=xl_("i"), hi_="sqrt(max(0, ri_ * ri_ - pow(abs(x_) + cx, 2)))"), count="nl", hide="top bottom", when="hi_ > sr + 0.06", round=0.012), box("2 * min(ai, sqrt(max(0.01, ri_ * ri_ - yb * yb)) - cx) + 0.03", "b2 * 0.7", 0.104, [0, "spring + yb", "zt"], "stone", ALL, let=dict(yb="sr + (ri - sr) * 0.3 * (i + 1)"), count=2, hide="left right", round=0.012),
         prism(0.05, [["pw_ / 2", 0], ["pw_ / 2", "pw_ * 0.56"], ["-pw_ / 2", "pw_ * 0.56"], ["-pw_ / 2", 0]] + [[f"pw_ * 0.46 * {num(x)}", f"pw_ * 0.5 * {num(y)}"] for x, y in lobes(3, 90, 1.15, 8, 0, 180)][::-1], ["x_", "spring + yb - pw_ * 0.55", "zt - 0.004"], "stone", NEAR, let=dict(rw="floor(i / (2 * nl))", pw_="ai / nl", x_="-ai + ai / nl * (i % (2 * nl) + 0.5)", yb="sr + (ri - sr) * 0.3 * (rw + 1)"), count="4 * nl", when="abs(x_) + pw_ * 0.4 < " + A.reach("yb", 2) + " - fr", joined=True)]),
     # circles: a round moulding, and in it four or six foils
     [{**p, "when": c} if c else p for c, k in ((None, 0), (f"!({big_})", 4), (big_, 6)) for p in (roll_ring("ex", "spring + ey", "er - 0.18 * b2", "0.42 * b2", "0.5 * d1", ec["n"], place) if k == 0 else cusped(k, "ex", "spring + ey", "er - 0.6 * b2", "0.17 * b2", ec["n"], place, per=11 if k == 4 else 9, size=1.14))],
     prism("d2", circle("er", 12), ["ex", "spring + ey", "zt"], "stone", FAR, holes=[circle("er - 1.1 * b2", 12)], let=place, count=ec["n"]),
     part("tube", "stone", NEAR, [0, "0.1 + (spring - 0.1) * (i + 1) / (bars + 1)", "zt"], points=[["-d2 * 0.1", "-0.5 * b2"], ["0.1 * d2", "-0.5 * b2"], ["0.46 * d2", "-0.2 * b2"], ["0.46 * d2", "0.2 * b2"], ["0.1 * d2", "0.5 * b2"], ["-d2 * 0.1", "0.5 * b2"], ["-0.46 * d2", 0]], path=[["-ai - 0.01", 0, 0], ["ai + 0.01", 0, 0]], count="bars"), box("2 * ai + 0.02", "b2", "d2 * 0.9", [0, "0.1 + (spring - 0.1) * (i + 1) / (bars + 1) - b2 / 2", "zt"], "stone", FROM_MID, count="bars", hide="left right"),
     # clear glass: lozenges from edge to edge, their leads carried by bars of iron; the stone's groove hides where they end
     when_("glazing == 0", [box("2 * ai + 0.02", "spring + ri", 0.005, [0, 0.05, "zg"], "glass", FAR, hide="left right top bottom"), A.fill("-0.6 * fr", 0.005, "spring", "zg", "glass", MID, "spring - 0.08", 1),
         box("ll", 0.007, 0.011, ["f_ * (mx_ - ai)", "0.05 + 1.5 * mx_ + c0 - 0.0035", "zg"], "lead_came", NEAR, let=dict(f_="i % 2 == 0 ? 1 : -1", gh="spring + ri - 0.04", c0="-3 * ai + (floor(i / 2) + 0.5) * (gh + 3 * ai) / nlz", xa_="max(0, -c0 / 1.5)", xb_="min(2 * ai, (gh - c0) / 1.5)", mx_="(xa_ + xb_) / 2", ll="(xb_ - xa_) * 1.80278"), count="2 * nlz", when="xb_ - xa_ > 0.02", turn=[0, 0, "f_ * 56.3099"], hide="left right"),
         box("2 * ai", 0.013, 0.018, [0, "0.1 + (spring - 0.1) * (i + 1) / (nsb + 1)", "zg - 0.012"], "iron_black", MID, count="nsb", hide="left right"), box("2 * ai", "spring + ri - 0.07", 0.002, [0, 0.05, "zg + 0.004"], "veil_black", FROM_MID, hide="left right top bottom")]),
     # stained glass: panels one on another in every light, medallions in the circles, a ground of small panes behind the rest
     when_("glazing == 1", [*[lit(f"panel_{c}", f"{xl_('li')} + {of_light}", "0.06 + ph * (i % np)", "zg", "lw_ + 0.02", "ph", "nl * np", let=sides_("floor(i / np)"), when=f"(i % np + floor(i / np)) % 2 == {j}") for j, c in enumerate("ab")], *[lit(c, f"{xl_('li')} + {of_light}", "spring", z, "lw_ + 0.03", h_, "nl", let=sides_("i"), when=w) for c, h_, w in (("head", "sr", "figure != 1"), ("lancet", "sr", "figure == 1")) for z in ("zg", "zg - 0.024")], box("2 * ai", 0.013, 0.02, [0, "0.06 + ph * (i + 1) - 0.0065", "zg + 0.004"], "iron_black", MID, count="np - 1", hide="left right"),
         medal("red", "ex", "spring + ey", "zg + 0.003", "er - 0.35 * b2", ec["n"], place), medal("red", "ex", "spring + ey", "zg - 0.024", "er - 0.35 * b2", ec["n"], place), A.fill("-0.6 * fr", 0.006, "spring", "zg - 0.012", "pane_blue", ALL, "0", 2),
         when_("figure == 3", [medal("blue", "xo", "spring + yc_", "zg", "ai / nl * 0.86", "nl * rw_", cell_, within), medal("blue", "xo", "spring + yc_", "zg - 0.024", "ai / nl * 0.86", "nl * rw_", cell_, within)])])],
    {**A.let, "nl": "lights == 3 ? 6 : lights + 2", "spring": "max(h - ar, 0.5)", "fr": "clamp(w * 0.055, 0.08, 0.24)", "zt": "min(0, max(wall / 2 - 0.2, 0.02 - wall / 2))", "zg": "zt - 0.012", "ai": "aa - fr", "cx": "aq - aa", "ri_": "aq - fr", "ri": "sqrt(ri_ * ri_ - cx * cx)", "b1": "clamp(w * 0.05, 0.07, 0.2)", "b2": "clamp(ai / nl * 0.2, 0.045, 0.14)", "d1": "0.2", "d2": "0.15",
     "hr_": "min(ai / nl * 1.5, ri * 0.6)", "rw_": "clamp(ceil(ri / hr_), 1, 12)", **S.let, **T.let, **G.let, "q0": "(ri_ * ri_ - cx * cx) / (3 * ri_)", "y0": "sqrt(ri_ * q0 + q0 * q0)", "e3": "ai / 3", "q1": "min(e3 * 0.98, (ri_ * ri_ - pow(e3 + cx, 2)) * 3 / (8 * ri_))", "y1": "sqrt(pow(ri_ / 3 + q1, 2) - ri_ * ri_ / 9)", "al": "(ri_ * ri_ - cx * cx - q1 * q1 + y1 * y1 + e3 * e3) / (2 * (ri_ + q1))", "be": "y1 / (ri_ + q1)", "b_": "2 * be * (al - ri_)", "a_": "1 - be * be", "c_": "2 * ri_ * al - (ri_ * ri_ - cx * cx) - al * al", "y2": "(-b_ + sqrt(b_ * b_ - 4 * a_ * c_)) / (2 * a_)", "q2": "max(0.06, al - be * y2)",
     "lw_": "2 * ai / nl - (figure == 0 ? (b1 + b2) / 2 : b1)", "np": "clamp(round((spring - 0.06) / (lw_ * 1.25)), 1, 24)", "ph": "(spring - 0.06) / np", "nlz": "min(250, round((spring + ri + 3 * ai) / 0.24))", "nsb": "max(1, round((spring - 0.1) / 0.45) - 1)"},
    cut=dict(w="w", h="spring + ar"), over="0.4 + wall / 2", loose=True, facts=[fact("lights", "Vãos", "Lights", "nl"), area("2 * ai * spring + ai * ri * 1.3")])

# ------------------------------------------------------------------ the rose, from the photographs: wheels within wheels, or petals and medallions in a plate of stone
flat_ring = lambda x, y, r, b, n, let=None: part("lathe", "stone", FAR, [x, y, "zt + 0.02"], points=[[f"{r} + {b}", 0], [f"{r} - {b}", 0]], turn=[90, 0, 0], count=n, let=let)  # a ring of stone from afar
ring9 = dict(g="floor(i / 3)", h_="i % 3", a1="90 + 120 * g", a2="90 + 120 * h_", x_="0.536 * rm * cos(a1) + 0.2487 * rm * cos(a2)", y_="cy + 0.536 * rm * sin(a1) + 0.2487 * rm * sin(a2)")
at3 = lambda d, a: (f"{d} * rm * cos({a})", f"cy + {d} * rm * sin({a})")
wheels = [roll_ring(*at3(0.536, "90 + 120 * i"), "0.45 * rm", "0.036 * rm", "0.075 * rm", 3), roll_ring("x_", "y_", "0.198 * rm", "0.024 * rm", "0.05 * rm", 9, ring9), roll_ring(*at3(0.776, "30 + 120 * i"), "0.198 * rm", "0.024 * rm", "0.05 * rm", 3),
          cusped(3, "x_", "y_", "0.168 * rm", "0.0125 * rm", 9, ring9, per=11, size=1.1, band_=True), cusped(3, *at3(0.776, "30 + 120 * i"), "0.168 * rm", "0.0125 * rm", 3, turn=[0, 0, "120 * i - 60"], per=11, size=1.1, band_=True),
          prism(0.1, circle("0.085 * rm", 20), [0, "cy", "zt"], "stone", MID, holes=[circle("0.05 * rm", 16)])]
wheel_glass = [medal("red", "x_", "y_", "zg", "0.192 * rm", 9, ring9), medal("blue", *at3(0.776, "30 + 120 * i"), "zg", "0.192 * rm", 3), lit("wheel", at3(0.536, "90 + 120 * i")[0], at3(0.536, "90 + 120 * i")[1] + " - 0.45 * rm", "zg + 0.002", "0.9 * rm", "0.9 * rm", 3), lit("field", 0, "cy - 1.005 * rm", "zg", "2.01 * rm", "2.01 * rm", 1)]

# the other rose, as at Chartres: a plate of stone pierced by petals, circles, quatrefoils and half moons. One slice of it, as many times as there are petals
be_, kr = "(180 / petals)", "petals"
hx = lambda r, a: (f"({r}) * sin({a})", f"({r}) * cos({a})")  # a place in the slice whose middle looks up
PETAL = lambda e, per=6: [[f"0.235 * rm * tan(be_) * 0.62 + {e}", f"0.25 * rm - {e}"]] + [[f"hw * {num(x)} + ({e}) * {num(x)}", f"0.43 * rm + hw * {num(y)} + ({e}) * {num(y)}"] for x, y in [(c, s) for c, s in lobes(3, 90, 1.12, per, 0, 180)]] + [[f"-0.235 * rm * tan(be_) * 0.62 - ({e})", f"0.25 * rm - {e}"]]
def slice_(lv, k, holes):
    side_r = [[f"0.2 * rm * sin(be_)", "0.2 * rm * cos(be_)"]] + [[f"(0.665 * rm - cr * {num(math.cos(math.pi * j / k))}) * sin(be_) - cr * {num(math.sin(math.pi * j / k))} * cos(be_)", f"(0.665 * rm - cr * {num(math.cos(math.pi * j / k))}) * cos(be_) + cr * {num(math.sin(math.pi * j / k))} * sin(be_)"] for j in range(k + 1)] + [[f"(rm - mr * {num(math.cos(math.pi / 2 * j / (k // 2)))}) * sin(be_) - mr * {num(math.sin(math.pi / 2 * j / (k // 2)))} * cos(be_)", f"(rm - mr * {num(math.cos(math.pi / 2 * j / (k // 2)))}) * cos(be_) + mr * {num(math.sin(math.pi / 2 * j / (k // 2)))} * sin(be_)"] for j in range(k // 2 + 1)]
    top_ = [["0.4 * (rm * sin(be_) - mr)", "rm * 1.004"], ["-0.4 * (rm * sin(be_) - mr)", "rm * 1.004"]]
    return prism(0.11, side_r + top_ + [[f"-({x})", y] for x, y in side_r[::-1]], [0, "cy", "zt"], "stone", lv, holes=holes, count=kr, turn=[0, 0, "360 * i / petals"], joined=True)


turned_ = lambda r, half=0: dict(x=f"-({r}) * sin(360 * (i + {half}) / petals)", y=f"cy + ({r}) * cos(360 * (i + {half}) / petals)")
C_, Q_, T_ = turned_("0.665 * rm", 0.5), turned_("0.79 * rm"), dict(turn=[0, 0, "360 * i / petals"])
closed = lambda p: [[*q, 0] for q in p + p[:1]]
chartres = [slice_(NEAR, 8, [PETAL("0"), foils(4, "qr", 5, 1.12, 90.0, "0", "0.79 * rm")]), slice_([1, 1], 4, [PETAL("0", 2)]), prism(0.004, circle("rm * 1.01", 16), [0, "cy", "zg - 0.006"], "stone", FAR, when="glazing == 1"),
            # from afar: flat rings and spokes over the glass, where the plate is
            flat_ring(0, "cy", "0.19 * rm", "0.032 * rm", 1), flat_ring(C_["x"], C_["y"], "cr + 0.014 * rm", "0.024 * rm", kr),
            box("0.055 * rm", "0.36 * rm", 0.02, ["-0.37 * rm * sin(360 * (i + 0.5) / petals)", "cy + 0.37 * rm * cos(360 * (i + 0.5) / petals) - 0.18 * rm", "zt + 0.01"], "stone", FAR, count=kr, turn=[0, 0, "360 * (i + 0.5) / petals"], hide="back top bottom"), box("0.16 * rm", "0.24 * rm", 0.02, ["-0.9 * rm * sin(360 * i / petals)", "cy + 0.9 * rm * cos(360 * i / petals) - 0.12 * rm", "zt + 0.01"], "stone", FAR, count=kr, turn=[0, 0, "360 * i / petals"], hide="back top bottom"),
            part("tube", "stone", NEAR, [0, "cy", "zt + 0.05"], points=HALF("0.017 * rm"), path=closed(PETAL("0.012 * rm")), count=kr, **T_), part("tube", "stone", NEAR, [0, "cy", "zt + 0.05"], points=HALF("0.011 * rm"), path=closed(foils(4, "qr + 0.007 * rm", 5, 1.12, 90.0, "0", "0.79 * rm")), count=kr, **T_),
            part("lathe", "stone", NEAR, [C_["x"], C_["y"], "zt + 0.03"], points=[["cr + 0.034 * rm", 0.015], ["cr + 0.024 * rm", "0.02 * rm + 0.015"], ["cr + 0.01 * rm", "0.02 * rm + 0.015"], ["cr", 0.015], ["cr", -0.07]], turn=[90, 0, 0], count=kr), cusped(8, C_["x"], C_["y"], "cr * 1.0", "0.006 * rm", kr, turn=[0, 0, "360 * (i + 0.5) / petals"], per=4, edge=(-20, 90, 200), disc_=18),
            part("tube", "stone", NEAR, [0, "cy", "zt + 0.05"], points=HALF("0.015 * rm"), path=[[f"(rm - (mr + 0.01 * rm) * {num(math.cos(math.radians(a)))}) * sin(be_) - (mr + 0.01 * rm) * {num(math.sin(math.radians(a)))} * cos(be_)", f"(rm - (mr + 0.01 * rm) * {num(math.cos(math.radians(a)))}) * cos(be_) + (mr + 0.01 * rm) * {num(math.sin(math.radians(a)))} * sin(be_)", 0] for a in range(-96, 97, 12)], count=kr, **T_),
            roll_ring(0, "cy", "0.185 * rm", "0.026 * rm", "0.06 * rm", 1), cusped(12, 0, "cy", "0.165 * rm", "0.007 * rm", 1, per=5, edge=(-20, 50, 130, 200))]
pw_, ph_ = "2.26 * hw", "max(2.26 * 1.42 * hw, 0.302 * rm)"
up_ = lambda r, half=0: dict(x=f"-({r}) * sin(360 * (i + {half}) / petals)", y=f"cy + ({r}) * cos(360 * (i + {half}) / petals)", turn=[0, 0, f"360 * (i + {half}) / petals"])
ch_glass = [lit("petal", z="zg", w_=pw_, h_=ph_, n=kr, **up_(f"0.43 * rm - 0.6475 * {ph_}")), *[medal(c, C_["x"], C_["y"], "zg", "cr * 1.03", kr, when=f"i % 2 == {j}", a="360 * (i + 0.5) / petals") for j, c in enumerate(("blue", "red"))],
            lit("quatre", z="zg", w_="2.1 * qr", h_="2.1 * qr", n=kr, **up_("0.79 * rm - 1.05 * qr")), lit("moon", z="zg", w_="2.12 * mr", h_="1.14 * mr", n=kr, **up_("rm - 1.12 * mr", 0.5)), medal("eye", 0, "cy", "zg", "0.172 * rm", 1)]
RIM = [(1.0, 0, 0.0), (1.0, 0.055, 0), (0.93, 0.085, 0), (0.84, 0.085, 0), (0.8, 0.05, 0), (0.7, 0.028, 0), (0.6, 0.045, 0), (0.56, 0.085, 0), (0.47, 0.115, 0), (0.37, 0.105, 0), (0.32, 0.065, 0), (0.24, 0.03, 0), (0.12, 0.028, 0), (0.05, 0.05, 0), (-0.03, 0.045, 0)]  # shares of the surround, and how far before the wall
rose = recipe("window_rose", "Rose window", M + "roses of 2 to 8 m across, the largest near 13 m; rings of 6 to 24 lights round an eye, rolls of 8 to 20 cm, a deep moulded rim of 30 to 80 cm, glass in pieces of 2 to 10 cm",
    ["w + 2 * rim", "w + rim", "wall + 0.3"],
    [W(3.2, 1.4, 10, "Diâmetro", "Diameter"), {**SILL(1.6, 12), "min": 0.6}, WALL(0.45), choice("style", "Desenho", "Design", "wheels", ("wheels", "Rodas dentro de rodas", "Wheels within wheels"), ("petals_", "Pétalas e medalhões", "Petals and medallions")), count("petals", "Pétalas", "Petals", 12, 8, 16, "style == 1"), length("rim", "Largura da moldura", "Width of the surround", 0.42, 0.16, 0.7), choice("glazing", "Vidros", "Glazing", "colour", ("clear", "Claros", "Clear"), ("colour", "Coloridos", "Coloured")), STONE("limestone"), GLASS("glass_smoke", "glazing == 0")],
    [part("tube", "stone", NEAR, [0, "cy", "wall / 2"], points=[["rim", -0.004], *[[f"{num(u)} * rim", num(v)] for u, v, _ in RIM[1:]], ["-0.012", "-gap_ * 0.28"], ["-fr * 0.1 - 0.012", "-gap_ * 0.45"], ["-fr * 0.3", "-gap_ * 0.62"], ["-fr * 0.7", "0.09 - gap_"], ["-fr - 0.002", "0.05 - gap_"], ["-fr - 0.002", "-0.05 - gap_"], ["-0.014", "-0.14 - gap_"], ["0.002", "-0.14 - gap_"]], path=[[f"rr * {num(math.cos(2 * math.pi * k / 64))}", f"rr * {num(math.sin(2 * math.pi * k / 64))}", 0] for k in range(65)]),
     part("lathe", "stone", NEAR, [0, "cy", 0], points=[["rr - 0.014", "zt - 0.13"], ["rr - 0.014", "-wall / 2 - 0.02"], ["rr + 0.14", "-wall / 2 - 0.02"], ["rr + 0.14", "-wall / 2 + 0.002"]], turn=[90, 0, 0]),
     part("lathe", "stone", [1, 1], [0, "cy", 0], points=[["rr + rim", "wall / 2"], ["rr + rim", "wall / 2 + 0.07"], ["rr + 0.7 * rim", "wall / 2 + 0.03"], ["rr + 0.47 * rim", "wall / 2 + 0.11"], ["rr + 0.2 * rim", "wall / 2 + 0.03"], ["rr", "wall / 2 + 0.045"], ["rm", "zt + 0.05"], ["rm", "zt - 0.05"], ["rr - 0.014", "-wall / 2 - 0.02"], ["rr + 0.14", "-wall / 2 - 0.02"]], turn=[90, 0, 0]), part("tube", "stone", FAR, [0, "cy", "wall / 2"], points=[["rim", -0.004], ["rim", 0.07], ["0.44 * rim", 0.1], ["0.38 * rim", 0.035], ["-0.012", 0.035], ["-fr - 0.002", "0.05 - gap_"], ["0.002", "-0.14 - gap_"]], path=[[f"rr * {num(math.cos(2 * math.pi * k / 20))}", f"rr * {num(math.sin(2 * math.pi * k / 20))}", 0] for k in range(21)]), part("lathe", "stone", FAR, [0, "cy", 0], points=[["rr - 0.014", "zt - 0.13"], ["rr - 0.014", "-wall / 2 - 0.02"], ["rr + 0.14", "-wall / 2 - 0.02"]], turn=[90, 0, 0]),
     when_("style == 0", [wheels, [flat_ring(*at3(0.536, "90 + 120 * i"), "0.45 * rm", "0.036 * rm", 3), flat_ring("x_", "y_", "0.198 * rm", "0.026 * rm", 9, ring9), flat_ring(*at3(0.776, "30 + 120 * i"), "0.198 * rm", "0.026 * rm", 3)]]), when_("style == 1", chartres), when_("style == 0 && glazing == 1", wheel_glass), when_("style == 1 && glazing == 1", ch_glass),
     when_("glazing == 0", [prism(0.006, circle("rm * 1.01", 40), [0, "cy", "zg"], "glass", ALL), box("2 * rm * 0.99", 0.012, 0.014, [0, "cy - 0.006", "zg"], "lead_came", MID, turn=[0, 0, "15 * i + 7.5"], count=12, hide="left right"), *[prism(0.014, circle(f"rm * {f}", 36), [0, "cy", "zg"], "lead_came", NEAR, holes=[circle(f"rm * {f} - 0.011", 36)]) for f in (0.33, 0.55, 0.8)]])],
    {"rr": "w / 2", "cy": "rr", "zt": "min(0.02, max(wall / 2 - 0.2, 0.05 - wall / 2))", "zg": "zt - 0.005", "gap_": "wall / 2 - zt", "fr": "clamp(w * 0.05, 0.06, 0.3)", "rm": "rr - fr", "be_": "180 / petals", "hw": "0.43 * rm * tan(be_) * 0.8", "cr": "min(0.135 * rm, 0.665 * rm * sin(be_) * 0.8)", "qr": "0.062 * rm", "mr": "min(0.175 * rm, rm * sin(be_) * 0.82)"},
    cut=dict(w="w", h="w", rise="w / 2", foot="w / 2"), fixed="y", below="rim", over="0.35 + wall / 2 + rim", loose=True, facts=[fact("lights_", "Luzes", "Lights", "style == 0 ? 13 : 3 * petals + 1"), area("pi * rm * rm * 0.6")])

# ------------------------------------------------------------------ the window of three: an arch between two straight lights, carried by columns
from windows import sash
Z = Head("a", "cw", ("round",), form="0")
cols_x = "(i < 2 ? -1 : 1) * (i % 2 == 0 ? cw / 2 + cr * 1.25 : w / 2 - cr * 1.15)"
palladian = recipe("window_palladian", "Venetian window", M + "windows of 2.20 to 5 m by 2.40 to 4.50 m, the middle light 1.3 to 2 times as wide as the sides, columns of 16 to 30 cm, an entablature of 20 to 40 cm",
    ["w + 0.3", "h + 0.3", "wall + 0.4"],
    [W(3.0, 2.0, 7), H(2.9, 2.0, 6), SILL(0.9, 4), WALL(0.35), ratio("mid", "Largura do vão do meio", "Width of the middle light", 0.44, 0.34, 0.6), choice("order", "Apoios", "Supports", "columns", ("columns", "Colunas", "Columns"), ("piers", "Pilastras", "Pilasters"), ("plain", "Lisos", "Plain")), choice("fan", "Arco", "Arch", "rays", ("rays", "Raios", "Fan"), ("grid", "Quadrícula", "Grid")), count("rows", "Divisões na altura", "Panes upwards", 4, 1, 8), switch("key", "Pedra de fecho", "Keystone", True), STONE("limestone"), WOOD("painted_white", "Caixilho", "Frame", "metal"), GLASS("glass"), FACE(), INNER()],
    [Z.wall("w", "ar", "wall", "spring", "face", NEAR, inside="inner"), Z.wall("w", "ar", "wall", "spring", "face", [1, 1], every=2), Z.wall("w", "ar", "wall", "spring", "face", FAR, every=4), stool("w"), box("w + 0.3", 0.1, 0.16, [0, -0.08, "wall / 2 + 0.05"], "stone", ALL, round=0.012), box(0.1, 0.16, 0.12, ["(i == 0 ? -1 : 1) * (w / 2 - 0.05)", -0.24, "wall / 2 + 0.04"], "stone", NEAR, count=2, round=0.012),
     # entablature over the sides, archivolt over the middle
     box("sw_", "eh * 0.55", "wall * 0.6 + 0.05", [f"{side} * (w + cw) / 4", "spring - eh", "wall * 0.2 + 0.025"], "stone", ALL, count=2, joined=True), box("sw_ + 0.03", "eh * 0.3", "wall * 0.6 + 0.09", [f"{side} * ((w + cw) / 4 + 0.015)", "spring - eh * 0.45", "wall * 0.2 + 0.045"], "stone", MID, count=2, round=0.006), box("sw_ + 0.08", "eh * 0.15", "wall * 0.6 + 0.16", [f"{side} * ((w + cw) / 4 + 0.04)", "spring - eh * 0.15", "wall * 0.2 + 0.08"], "stone", ALL, count=2, round=0.012),
     box("eh * 0.18", "eh * 0.14", 0.05, ["(i % 2 == 0 ? -1 : 1) * (cw / 2 + sw_ * (floor(i / 2) + 0.5) / nd)", "spring - eh * 0.29", "wall / 2 + 0.1"], "stone", NEAR, count="2 * nd", hide="top back"), box("sw_", "eh", "wall * 0.4 + 0.02", [f"{side} * (w + cw) / 4", "spring - eh", "-wall * 0.3 - 0.01"], "stone", MID, count=2, joined=True),
     Z.sweep([["0.18", -0.02], ["0.18", 0.05], ["0.14", 0.07], ["0.11", 0.035], ["0.02", 0.035], ["-0.01", 0.02], ["-0.01", "-0.02"]], "spring", "stone", NEAR, 0, 0.002, z="wall / 2"), Z.band(-0.01, 0.17, 0.05, "spring", "wall / 2 + 0.02", "stone", [1, 1], every=2), Z.band(-0.01, 0.17, 0.05, "spring", "wall / 2 + 0.02", "stone", FAR, every=6), Z.band(-0.012, 0, "wall - 0.01", "spring", 0, "stone", MID, every=2),
     prism(0.13, [[-0.055, 0], [0.055, 0], [0.095, 0.27], [-0.095, 0.27]], [0, "spring + ar - 0.03", "wall / 2 + 0.05"], "stone", MID, when="key", round=0.01),
     # supports
     when_("order == 0", [tube("cr * 0.93", [[0, "0.1 + cr * 1.1", 0], [0, "spring - eh - cr", 0]], [cols_x, 0, "zc"], "stone", MID, count=4), box("cr * 2.6", "cr * 0.6", "cr * 2.6", [cols_x, "0.1", "zc"], "stone", MID, count=4), tube("cr * 1.2", [[0, 0, 0], [0, "cr * 0.5", 0]], [cols_x, "0.1 + cr * 0.6", "zc"], "stone", NEAR, count=4), tube("cr * 1.14", [[0, 0, 0], [0, "cr * 0.4", 0]], [cols_x, "spring - eh - cr * 0.9", "zc"], "stone", NEAR, count=4), tube("cr * 1.03", [[0, 0, 0], [0, 0.03, 0]], [cols_x, "spring - eh - cr * 1.7", "zc"], "stone", NEAR, count=4), box("cr * 2.6", "cr * 0.5", "cr * 2.6", [cols_x, "spring - eh - cr * 0.5", "zc"], "stone", MID, count=4)]),
     when_("order == 1", [box("cr * 2", "ch", "cr * 1.6", [cols_x, "0.16", "zc"], "stone", MID, count=4, hide="top bottom"), box("cr * 1.3", "ch - cr * 4", 0.02, [cols_x, "0.16 + cr * 2.2", "zc + cr * 0.8"], "stone", NEAR, count=4), box("cr * 2.5", "cr * (i < 4 ? 1 : 0.7)", "cr * 2.1", [cols_x.replace("i ", "(i % 4) "), "i < 4 ? 0.12 : 0.16 + ch - cr * 0.7", "zc"], "stone", NEAR, count=8, round=0.008)]),
     box("cr * 2", "spring - eh - 0.1", "wall * 0.5", [cols_x, "0.1", "order == 2 ? 0.02 : -wall * 0.12"], "stone", ALL, count=4, joined=True, hide="top bottom"),
     # glass: the middle in two leaves and a fan, a leaf at each side
     sash("2", "k == 0 ? -mw / 2 : 0.001", "yb", "mw / 2 - 0.001", "spring - yb - 0.02", z="zt", moves="leaf", cols="2", rows="rows", gasket=False, deep="0.045", s="0.042", bt="0.02"), sash("2", "k == 0 ? -xs_ - lw_ / 2 : xs_ - lw_ / 2", "yb", "lw_", "spring - eh - yb", z="zt", moves="sides", cols="lw_ > 0.5 ? 2 : 1", rows="rows", gasket=False, deep="0.045", s="0.042", bt="0.02"),
     box("cw", 0.06, 0.07, [0, "spring - 0.03", "zt"], "metal", ALL, hide="left right"), Z.band(-0.05, 0.005, 0.06, "spring", "zt", "metal", MID, "0", 2), Z.fill(-0.03, 0.006, "spring", "zt", "glass", ALL, "0", 2),
     when_("fan == 0", [tube(0.01, [["0.24 * aa * cos(b)", "0.24 * aa * sin(b)", 0], ["(aa - 0.04) * cos(b)", "(aa - 0.04) * sin(b)", 0]], [0, "spring + 0.02", "zt"], "metal", MID, let=dict(b="180 * (i + 1) / 6"), count=5, section="square"), *[prism(0.026, [[f"{f} * aa * {num(math.cos(math.radians(a)))}", f"{f} * aa * {num(math.sin(math.radians(a)))}"] for a in range(0, 181, 15)] + [[f"({f} * aa - 0.022) * {num(math.cos(math.radians(a)))}", f"({f} * aa - 0.022) * {num(math.sin(math.radians(a)))}"] for a in range(180, -1, -15)], [0, "spring + 0.02", "zt"], "metal", NEAR) for f in (0.26, 0.64)]]),
     when_("fan == 1", [box(0.02, Z.top("x_", 2) + " - 0.03", 0.028, ["x_", "spring + 0.02", "zt"], "metal", MID, let=dict(x_="-aa + 2 * aa * (i + 1) / 4"), count=3, hide="top bottom"), box("2 * (" + Z.reach("ar * (i + 1) / 3", 2) + ") - 0.05", 0.02, 0.03, [0, "spring + ar * (i + 1) / 3", "zt"], "metal", MID, count=2, hide="left right")])],
    {"cw": "min(w * mid, 2 * (h - 1.35))", "eh": "clamp(h * 0.09, 0.18, 0.4)", **Z.let, "spring": "h - ar", "cr": "clamp(w * 0.03, 0.065, 0.16)", "sw_": "(w - cw) / 2", "ch": "spring - eh - 0.16", "zc": "max(0.05, wall / 2 - cr * 1.1)", "zt": "-wall * 0.16", "yb": "0.1 + min(0.06, wall * 0.1)", "mw": "cw - 0.01", "xs_": "(cw / 2 + cr * 2.25 + w / 2 - cr * 2.15) / 2", "lw_": "max(0.12, w / 2 - cw / 2 - cr * 4.4)", "nd": "max(2, round(sw_ / (eh * 0.36)))"},
    cut=dict(w="w", h="h"), clear=dict(back="cw / 2"), over=0.35, loose=True,
    moving=[dict(id="leaf", name=two("Folhas do meio", "Middle leaves"), kind="hinge", axis=[0, 1, 0], each=2, at=[f"{side} * mw / 2", 0, "zt - 0.022"], open="(i == 0 ? 1 : -1) * 86", seconds=0.9), dict(id="sides", name=two("Folhas dos lados", "Side leaves"), kind="hinge", axis=[0, 1, 0], each=2, at=[f"{side} * (xs_ + lw_ / 2)", 0, "zt - 0.022"], open="(i == 0 ? 1 : -1) * 86", seconds=0.9)], facts=[area("cw * spring + 2 * lw_ * (spring - eh)")])

# ------------------------------------------------------------------ the half moon: a wide arch down to its sill
L = Head("a", "w", ("round", "segmental"), limits=dict(segmental=(0.45, 0.62, 0.85)))
lunette = recipe("window_lunette", "Lunette window", M + "half circles of 1.50 to 8 m across, in baths and basilicas up to 15 m, two posts of 20 to 50 cm that part it in three, or a fan of bars of 25 to 45 mm",
    ["w + 0.5", "ar + 0.35", "wall + 0.3"],
    [W(2.6, 1.2, 9), SILL(1.6, 8), WALL(0.35), L.choice("round"), L.height(0.5), choice("style", "Divisão", "Division", "posts", ("posts", "Dois montantes de pedra", "Two stone posts"), ("fan", "Leque", "Fan"), ("grid", "Quadrícula", "Grid")), length("pane", "Tamanho dos vidros", "Size of the panes", 0.4, 0.2, 1.2, step=0.05, when="style != 1"), switch("trim", "Moldura por fora", "Surround outside", True), STONE("limestone"), WOOD("painted_sage", "Caixilho", "Frame", "metal"), GLASS("glass")],
    [stool("w"), box("w + 0.44", 0.08, 0.12, [0, -0.055, "wall / 2 + 0.05"], "stone", ALL, round=0.012), L.band(-0.012, 0.0, "wall - 0.004", 0, 0, "stone", MID, every=1), L.band(-0.01, 0.06, 0.02, 0, "-wall / 2 - 0.008", "stone", NEAR, every=2),
     when_("trim", [L.stones(0, 0.21, 0.05, 0, "wall / 2 + 0.02", "stone", NEAR, each=2, joint=0.007), L.band(-0.012, 0.2, 0.04, 0, "wall / 2 + 0.015", "stone", MID, every=1), prism(0.12, [[-0.075, 0], [0.075, 0], [0.12, 0.31], [-0.12, 0.31]], [0, "ar - 0.02", "wall / 2 + 0.035"], "stone", MID, round=0.012), L.sweep([[-0.02, -0.02], [0.03, -0.02], [0.03, 0.05], [-0.02, 0.07]], 0, "stone", NEAR, 0.22, z="wall / 2")]), L.band(-0.01, "trim ? 0.22 : 0.02", 0.05, 0, "wall / 2 + (trim ? 0.02 : -0.03)", "stone", FAR, every=3),
     # the frame, the panes
     L.band(-0.055, -0.005, 0.07, 0, "zt", "metal", MID, every=1), box("w - 0.06", 0.05, 0.07, [0, "yb - 0.05", "zt"], "metal", MID, hide="left right"), L.fill(-0.03, 0.006, 0, "zt", "glass", MID, 0, 1), L.fill(-0.03, 0.006, 0, "zt", "glass", FAR, 0, 3),
     when_("style == 0", [box("pb", L.top("aa / 3 + pb / 2", 2) + " + pb * 0.35", "wall * 0.62", [f"{side} * (aa / 3)", "0.03", "zt * 0.5 + wall * 0.04"], "stone", ALL, count=2, joined=True, hide="top bottom"), box("pb + 0.05", 0.1, "wall * 0.62 + 0.05", [f"{side} * (aa / 3)", "0.08", "zt * 0.5 + wall * 0.04"], "stone", NEAR, count=2, round=0.008)]),
     when_("style != 1", [box(0.028, L.top("x_") + " - yb - 0.02", 0.036, ["x_", "yb", "zt"], "metal", ALL, let=dict(x_="-aa + 2 * aa * (i + 1) / nv"), count="nv - 1", hide="top bottom", when="style == 2 || abs(abs(x_) - aa / 3) > pb / 2 + 0.03"), box("2 * (" + L.reach("yb + (ar - yb) * (i + 1) / nh") + ") - 0.05", 0.028, 0.038, [0, "yb + (ar - yb) * (i + 1) / nh - 0.014", "zt"], "metal", ALL, count="nh - 1", hide="left right")]),
     when_("style == 1", [*[part("tube", "metal", MID, [0, "yb - 0.02", "zt"], points=[[0.014, -0.018], [0.014, 0.018], [-0.014, 0.018], [-0.014, -0.018]], path=[[f"s_ * 0.24 * ax{k}", f"0.24 * ay{k}", 0], [f"s_ * 0.985 * ax{k}", f"0.985 * ay{k} - yb + 0.02", 0]], let=dict(s_=side), count=1 if k == 12 else 2) for k in (2, 4, 6, 8, 10, 12)], *[prism(0.034, [[f"{f} * ({x})", f"{f} * ({y})"] for x, y in L.line(0, 0, 2)] + [[f"({f} * ({x})) * {g}", f"({f} * ({y})) * {g}"] for x, y in L.line(0, 0, 2)[::-1]], [0, "yb - 0.02", "zt"], "metal", MID) for f, g in ((0.26, 0.86), (0.62, 0.95))]]),
     # the middle of it tilts inwards
     when_("hp", [box("i < 2 ? 0.045 : hw_", "i < 2 ? hh_ : 0.045", 0.05, ["i < 2 ? (i == 0 ? -1 : 1) * (hw_ / 2 - 0.0225) : 0", "i == 3 ? yb + hh_ - 0.045 : yb", "zt - 0.045"], "metal", MID, count=4, moves="hopper"), box(0.1, 0.03, 0.05, [0, "yb + hh_ - 0.05", "zt - 0.08"], "brass", NEAR, round=0.006, moves="hopper"), box("hw_ - 0.08", "max(0.02, hh_ - 0.08)", 0.005, [0, "yb + 0.04", "zt - 0.045"], "glass", NEAR, hide="left right top bottom", moves="hopper")])],
    {**L.let, "zt": "-wall * 0.1", "yb": "min(min(0.16, 0.07 + wall * 0.2) + 0.05, ar * 0.45)", "pb": "clamp(w * 0.07, 0.12, 0.5)", "nv": "3 * max(1, min(12, round(w / pane / 3)))", "nh": "max(2, min(16, round((ar - yb) / pane)))", "hw_": "2 * aa / 3 - (style == 0 ? pb + 0.01 : 0)", "hh_": "(ar - yb) / nh * max(1, floor(nh * 0.6))", "hp": "style != 1 && hh_ > 0.2 ? 1 : 0"},
    cut=dict(w="w", h="ar", rise="ar"), fixed="y", over=0.35, loose=True, moving=[dict(id="hopper", name=two("Basculante", "Hopper"), kind="hinge", axis=[1, 0, 0], each="hp", at=[0, "yb", "zt - 0.05"], open=-32, seconds=0.9)], facts=[area("pi * aa * ar / 2 * 0.9")])

# ------------------------------------------------------------------ glass in lead, between mullions of stone or timber
def leads(n, x0, y0, lw, lh, z, let, moves=None, cond="1", pat="lead"):
    """The leads of n lights whose lower left corner is (x0, y0): lozenges, each line cut where it meets the edge, or small upright panes. `u` is the light."""
    pw_, m = "clamp(pane, lw_ / 9, lw_)", "1.55"
    let = {"u": "floor(i / kn)", "q": "i % kn", **let, "lw_": lw, "lh_": lh}
    lines = f"ceil((({lh}) + {m} * ({lw})) / ({m} * clamp(pane, ({lw}) / 9, {lw})))"
    dia = {"kn": f"2 * {lines}", **let, "f": "q % 2 == 0 ? 1 : -1", "c0": f"-{m} * lw_ + (floor(q / 2) + 0.5) * {m} * {pw_}", "xa": f"max(0, -c0 / {m})", "xb": f"min(lw_, (lh_ - c0) / {m})", "mx": "(xa + xb) / 2", "ll": f"(xb - xa) * sqrt(1 + {m} * {m})"}
    kw = dict(moves=moves) if moves else {}
    grid_ = {"nx": f"max(1, round(({lw}) / pane))", "ny": f"max(1, round(({lh}) / (pane * 1.35)))", "kn": "nx + ny - 2", **let, "up": "q < nx - 1 ? 1 : 0"}
    both = lambda a, b: f"({a}) && ({b})"
    return [box("ll", 0.008, 0.012, [f"{x0} + (f > 0 ? mx : lw_ - mx)", f"{y0} + {m} * mx + c0 - 0.004", z], "lead_came", NEAR, let=dia, count=f"{pat} == 0 && {cond} ? min(512, ({n}) * 2 * {lines}) : 0", when="xb - xa > 0.012", turn=[0, 0, f"f * atan2({m}, 1)"], hide="left right", **kw),
            box("up ? 0.008 : lw_", "up ? lh_ : 0.008", 0.012, [f"{x0} + (up ? lw_ * (q + 1) / nx : lw_ / 2)", f"{y0} + (up ? 0 : lh_ * (q - nx + 2) / ny - 0.004)", z], "lead_came", NEAR, let=grid_, count=f"{pat} == 1 && {cond} ? min(512, ({n}) * (max(1, round(({lw}) / pane)) + max(1, round(({lh}) / (pane * 1.35))) - 2)) : 0", **kw)]


LEAD = lambda when=None: choice("lead", "Desenho do chumbo", "Pattern of the leads", "lozenge", ("lozenge", "Losangos", "Lozenges"), ("panes_", "Retângulos", "Small panes"), when=when)
PANE = length("pane", "Largura de cada vidrinho", "Width of each small pane", 0.13, 0.08, 0.3, step=0.01)
F4 = Head("a", "lw", ("tudor",), form="0", rise="lw * 0.34", n=6)
xl = lambda k="i": f"(-w / 2 + jw + ({k} + 0.5) * (lw + mw) - mw / 2)"
leaded = recipe("window_leaded", "Leaded window", M + "lights of 40 to 60 cm by 60 cm to 1.40 m between mullions of 10 to 15 cm, quarries of 10 to 15 cm in leads of 6 to 10 mm, casements of wrought iron 20 to 30 mm wide",
    ["w + 0.4", "h + 0.3", "wall + 0.25"],
    [W(1.9, 0.5, 6), H(1.5, 0.6, 4), SILL(0.95, 4), WALL(0.3), count("lights", "Vãos na largura", "Lights across", 4, 1, 9), switch("transom", "Travessa e vãos de cima", "Transom and upper lights", True, "h > 1.15"), choice("head", "Topo dos vãos", "Heads of the lights", "flat", ("flat", "Retos", "Flat"), ("arched", "Arco Tudor", "Tudor arch")), LEAD(), PANE, switch("label", "Pingadeira por fora", "Label mould outside", True), STONE("limestone", "Moldura e montantes", "Surround and mullions"), stuff("iron", "Folhas de ferro", "Iron casements", "iron_black", "metal paint wood"), GLASS("glass_tint")],
    [box("jw + 0.12", "h", "wall * 0.5 + 0.02", ["(i == 0 ? -1 : 1) * (w / 2 - jw / 2 + 0.06)", 0, "wall * 0.25 + 0.01"], "stone", ALL, count=2, round=0.004, joined=True, hide="top bottom"), box("w + 0.24", "jw + 0.12", "wall * 0.5 + 0.02", [0, "h - jw", "wall * 0.25 + 0.01"], "stone", ALL, round=0.004, joined=True), box("jw", "h", "wall * 0.5", ["(i == 0 ? -1 : 1) * (w - jw) / 2", 0, "-wall * 0.25"], "stone", MID, count=2, joined=True, hide="top bottom"), box("w", "jw", "wall * 0.5", [0, "h - jw", "-wall * 0.25"], "stone", MID, joined=True), stool("w - 2 * jw + 0.01"), box("w + 0.3", 0.08, 0.12, [0, -0.055, "wall / 2 + 0.045"], "stone", ALL, round=0.012),
     part("tube", "stone", NEAR, [f"{xl('i')} + (lw + mw) / 2", 0, "zt"], points=nose("mw", "min(0.2, wall * 0.8)"), path=[[0, 0.05, 0], [0, "h - jw + 0.01", 0]], count="nl - 1"), box("mw * 0.7", "h - jw - 0.05", "min(0.16, wall * 0.7)", [f"{xl('i')} + (lw + mw) / 2", 0.05, "zt"], "stone", FROM_MID, count="nl - 1", hide="top bottom"),
     *[part("tube", "stone", NEAR, [0, "ym", "zt"], points=[["-min(0.095, wall * 0.38)", 0], ["-min(0.02, wall * 0.1)", "-mw / 2"], ["min(0.02, wall * 0.1)", "-mw / 2"], ["min(0.095, wall * 0.38)", 0], ["min(0.02, wall * 0.1)", "mw / 2"], ["-min(0.02, wall * 0.1)", "mw / 2"]], path=[["-w / 2 + jw - 0.005", 0, 0], ["w / 2 - jw + 0.005", 0, 0]], when="tr_"), box("w - 2 * jw", "mw * 0.8", "min(0.16, wall * 0.7)", [0, "ym - mw * 0.4", "zt"], "stone", FROM_MID, when="tr_", hide="left right")],
     when_("head == 1", [prism("min(0.12, wall * 0.6)", [["lw / 2 + 0.002", 0], ["lw / 2 + 0.002", "ar + 0.004"], [0, "ar + 0.004"]] + F4.right(0)[::-1], [xl("floor(i / 2)"), "h - jw - ar", "zt"], "stone", MID, count="2 * nl", turn=[0, "(i % 2) * 180", 0], joined=True)]),
     when_("label", [part("tube", "stone", MID, [0, 0, "wall / 2 + 0.02"], points=[[-0.02, -0.03], [0.04, -0.03], [0.04, 0.03], [0.0, 0.07], [-0.02, 0.05]], path=[["w / 2 + 0.16", "h - 0.12", 0], ["w / 2 + 0.16", "h + 0.17", 0], ["-w / 2 - 0.16", "h + 0.17", 0], ["-w / 2 - 0.16", "h - 0.12", 0]])]),
     # iron casements below, fixed glass above
     box("j < 2 ? 0.026 : lw - 0.01", "j < 2 ? lh - 0.01 : 0.026", 0.03, [f"{xl('k')} + (j < 2 ? (j == 0 ? -1 : 1) * (lw / 2 - 0.018) : 0)", "j == 3 ? yb + lh - 0.031 : yb + 0.005", "zt"], "iron", MID, let=dict(k="floor(i / 4)", j="i % 4"), count="4 * nl", moves="leaf"), box("lw - 0.05", "lh - 0.05", 0.004, [xl("i"), "yb + 0.025", "zt"], "glass", ALL, count="nl", moves="leaf", hide="left right top bottom"),
     leads("nl", f"{xl('u')} - lw / 2 + 0.03", "yb + 0.03", "lw - 0.06", "lh - 0.06", "zt", {}, "leaf"), box(0.012, 0.1, 0.03, [f"{xl('i')} + (i % 2 == 0 ? 1 : -1) * (lw / 2 - 0.02)", "yb + lh * 0.45", "zt - 0.028"], "iron", NEAR, count="nl", moves="leaf"),
     box("lw + 0.01", "uh + 0.01", 0.004, [xl("i"), "ym + mw / 2 - 0.005", "zt"], "glass", ALL, count="tr_ ? nl : 0", hide="left right top bottom"), leads("nl", f"{xl('u')} - lw / 2", "ym + mw / 2", "lw", "max(0.05, uh)", "zt", {}, None, "tr_")],
    {"jw": "clamp(w * 0.06, 0.07, 0.14)", "nl": "max(1, min(lights, floor((w - 0.2) / 0.32)))", "mw": "0.1", "lw": "(w - 2 * jw - (nl - 1) * mw) / nl", **F4.let, "zt": "0", "yb": "min(0.16, 0.07 + wall * 0.2) - 0.005", "tr_": "transom && h > 1.15 ? 1 : 0", "ym": "tr_ ? yb + (h - jw - yb) * 0.64 : h", "lh": "(tr_ ? ym - mw / 2 : h - jw) - yb", "uh": "h - jw - ym - mw / 2"},
    cut=dict(w="w", h="h"), over=0.15, loose=True, moving=[dict(id="leaf", name=two("Folhas", "Casements"), kind="hinge", axis=[0, 1, 0], each="nl", at=[f"{xl('i')} + (i % 2 == 0 ? -1 : 1) * (lw / 2 - 0.006)", 0, "zt + 0.016"], open="(i % 2 == 0 ? -1 : 1) * 80", seconds=0.9)], facts=[fact("lights", "Vãos", "Lights", "nl * (1 + tr_)"), area("nl * lw * (lh + max(0, uh))")])

# ------------------------------------------------------------------ the arrow loop: a slit outside, a splay within
hole = lambda *q: [list(p) for p in q]
sl, arm, rd = "sl / 2", "arm / 2", "rd"
round_end = lambda cy_, a0, a1, n: [[f"{rd} * {num(math.cos(math.radians(a0 + (a1 - a0) * k / n)))}", f"{cy_} + {rd} * {num(math.sin(math.radians(a0 + (a1 - a0) * k / n)))}"] for k in range(n + 1)]
low_ = round_end("y0", 105, 435, 10)  # a round eye at the foot, open upwards where the slit comes in
SLIT = [[f"-{sl}", "y0"], [sl, "y0"], [sl, "y1"], [f"-{sl}", "y1"]]
CROSS = [[f"-{sl}", "y0"], [sl, "y0"], [sl, "yc - sl / 2"], [arm, "yc - sl / 2"], [arm, "yc + sl / 2"], [sl, "yc + sl / 2"], [sl, "y1"], [f"-{sl}", "y1"], [f"-{sl}", "yc + sl / 2"], [f"-{arm}", "yc + sl / 2"], [f"-{arm}", "yc - sl / 2"], [f"-{sl}", "yc - sl / 2"]]
eye_ = lambda a, b, n: [[f"rd * {num(math.cos(math.radians(a + (b - a) * k / n)))}", f"y0 + rd + rd * {num(math.sin(math.radians(a + (b - a) * k / n)))}"] for k in range(n + 1)]
KEY = eye_(105, 435, 12) + [[sl, "y1"], [f"-{sl}", "y1"]]
E_ = Head("a", "wi", ("segmental",), form="0", rise="wi * 0.22", n=4)
loop = recipe("window_loop", "Arrow loop", M + "slits of 4 to 12 cm by 80 cm to 2 m in walls of 1 to 3 m, splayed inwards to 60 cm to 1.80 m; cross arms of 30 to 60 cm; round eyes of 15 to 30 cm for guns",
    ["wi + 0.1", "h + 0.1", "wall + 0.1"],
    [W(0.95, 0.5, 2.2, "Largura por dentro", "Width inside"), H(1.9, 0.9, 3.2), SILL(0.9, 6), WALL(0.6, 2.5), choice("form", "Forma", "Shape", "cross", ("slit", "Fenda", "Slit"), ("cross", "Em cruz", "Cross"), ("eye", "Com olho redondo", "Round eye"), ("double", "Cruz com olhos", "Cross with eyes")), length("sl", "Largura da fenda", "Width of the slit", 0.07, 0.03, 0.25), switch("frame", "Cantaria em volta", "Dressed stones round it", True), STONE("sandstone"), stuff("lining", "Interior do vão", "Reveal", "stone_ashlar", "stone masonry wall plaster rock")],
    [*[prism("pt", [["-wi / 2 - 0.001", 0], ["wi / 2 + 0.001", 0], ["wi / 2 + 0.001", "h"], ["-wi / 2 - 0.001", "h"]], [0, 0, "wall / 2 - pt / 2 + 0.006"], "stone", ALL if k < 1 else ALL, holes=[q], when=f"form == {k}", joined=True) for k, q in enumerate((SLIT, CROSS, KEY))],
     prism("pt", [["-wi / 2 - 0.001", 0], ["wi / 2 + 0.001", 0], ["wi / 2 + 0.001", "h"], ["-wi / 2 - 0.001", "h"]], [0, 0, "wall / 2 - pt / 2 + 0.006"], "stone", ALL, holes=[eye_(105, 435, 12) + [[sl, "yc - sl / 2"], [arm, "yc - sl / 2"], [arm, "yc + sl / 2"], [sl, "yc + sl / 2"], [sl, "y1"], [f"-{sl}", "y1"], [f"-{sl}", "yc + sl / 2"], [f"-{arm}", "yc + sl / 2"], [f"-{arm}", "yc - sl / 2"], [f"-{sl}", "yc - sl / 2"]]], when="form == 3", joined=True),
     # joints of the dressed stones, and stones that reach beyond the cut
     when_("frame", [box("wi / 2 + (floor(i / 2) % 2 == 0 ? 0.22 : 0.08) - lo", "h / nj - 0.012", 0.05, [f"{side} * ((wi / 2 + (floor(i / 2) % 2 == 0 ? 0.22 : 0.08) - lo) / 2 + lo)", "h * floor(i / 2) / nj + 0.006", "wall / 2 + 0.004"], "stone", MID, count="2 * nj", round=0.008, joined=True), box("wi + 0.3", 0.2, 0.05, [0, "i == 0 ? h + 0.002 : -0.2", "wall / 2 + 0.004"], "stone", MID, count=2, round=0.008)]),
     # the splay: two wedges, a sloping floor, a flat arch inside
     *[upright([["0", "0"], [f"wi / 2 - lo", "0"], [f"wi / 2 - lo", "-0.0 + dp"]] if s > 0 else [["0", "0"], ["-(wi / 2 - lo)", "dp"], ["-(wi / 2 - lo)", "0"]], "h", [f"{s} * lo", 0, "wall / 2 - pt + 0.0"], "lining", ALL, joined=True) for s in (1, -1)],
     profile([["-wall / 2 + 0.002", 0], ["wall / 2 - pt", 0], ["wall / 2 - pt", "y0 + 0.02"], ["-wall / 2 + 0.002", 0.05]], "wi - 0.004", [0, 0, 0], "lining", ALL, joined=True), box("wi - 0.004", "max(0.03, h - y1 - 0.04)", "dp - 0.004", [0, "h - max(0.03, h - y1 - 0.04)", "wall / 2 - pt - dp / 2"], "lining", ALL, joined=True),
     box("0.16", "h / nk - 0.01", 0.04, [f"{side} * (wi / 2 + 0.06 + 0.02 * (floor(i / 2) % 2))", "h * floor(i / 2) / nk + 0.005", "-wall / 2 - 0.012"], "lining", MID, count="frame ? 2 * nk : 0", round=0.008, joined=True), box("wi + 0.34", 0.2, 0.04, [0, "i == 0 ? h - 0.03 : -0.14", "-wall / 2 - 0.012"], "lining", MID, count="frame ? 2 : 0", round=0.008)],
    {"wi": "w", "pt": "clamp(wall * 0.3, 0.05, 0.3)", "dp": "wall - pt - 0.001", "arm": "min(wi * 0.46, max(0.3, sl * 4))", "rd": "clamp(sl * 1.3, 0.07, min(0.17, wi * 0.2))", "lo": "(form == 1 || form == 3) ? arm / 2 + 0.02 : form == 2 ? rd + 0.03 : sl / 2 + 0.01", "y0": "0.14", "y1": "h - 0.16", "yc": "y0 + (y1 - y0) * 0.6", "nj": "max(3, round(h / 0.32))", "nk": "max(3, round(h / 0.4))"},
    cut=dict(w="w", h="h"), over=0.3, loose=True, anchors=[anchor("watch", "stand", [0, "-sill", "-wall / 2 - 0.35"], 0)], facts=[fact("slit", "Largura da fenda", "Width of the slit", "sl", "m")])

if __name__ == "__main__":
    save(tracery, rose, palladian, lunette, leaded, loop)
