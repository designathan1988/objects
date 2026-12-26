"""build.doors, of other lands and times: portals and doors drawn from photographs, with the heads of arches.py. Usage: python3 tools/make.py openings_world.py"""
from arches import *

M = "Usual sizes: "
W = lambda d, lo, hi, pt="Largura do vão", en="Opening width": length("w", pt, en, d, lo, hi, "x")
H = lambda d, lo, hi, pt="Altura do vão", en="Opening height": length("h", pt, en, d, lo, hi, "y")
WALL = lambda d=0.3, hi=1.5: {**wall(d), "max": hi}
STONE = lambda d="limestone", pt="Pedra", en="Stone", id="stone", when=None: stuff(id, pt, en, d, "stone masonry rock wall wood paint", when)
FACE = lambda d="wall_render", when=None: stuff("face", "Parede junto ao arco", "Wall beside the arch", d, "wall stone masonry plaster earth rock paint", when)
INNER = lambda when=None: stuff("inner", "Parede por dentro", "Wall inside", "wall_paint", "wall stone masonry plaster earth rock paint", when)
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
        curl = [[math.sin(math.radians(a)) * f, 1 - math.cos(math.radians(a)) * f] for a, f in ((0, 1), (50, 1), (100, 0.98), (150, 0.93), (205, 0.83), (260, 0.66))]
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
    ["2 * bb + 0.2", "spring + (crown == 2 ? ar + (dd + pier * 0.6 + 0.12) * av12 : y2 + 0.1)", "2 * zf + 0.2"],
    [W(1.9, 1.0, 6), H(2.7, 2.1, 8, "Altura até a verga", "Height to the lintel"), WALL(), count("orders", "Arquivoltas", "Orders of the arch", 3, 1, 6), A.choice("pointed"), A.height(0.35), choice("carve", "Entalhe", "Carving", "tooth", ("tooth", "Pontas de diamante", "Dog-tooth"), ("zigzag", "Zigue-zague", "Zigzag"), ("plain", "Só molduras", "Mouldings only")),
     choice("crown", "Coroamento", "Crown", "gable", ("gable", "Gablete", "Gable"), ("cornice", "Cornija reta", "Level cornice"), ("bare", "Só os arcos", "Arches alone")), switch("relief", "Tímpano esculpido", "Carved tympanum", True), switch("post", "Pilar no meio", "Post in the middle", False), switch("leaves", "Folhas de madeira", "Timber leaves", True), STONE("sandstone"), TIMBER("oak_smoked", "leaves"), IRON(when="leaves")],
    [A.sweep(order, "spring", "stone", NEAR, "(i + 0.5) * st", "spring", let=dict(dep=f"min({zo('i')} - zw, sd + 0.05)"), z=zo("i"), count="orders", joined=True), A.band("i * st", "(i + 1) * st", f"{zo('i')} - zw", "spring", f"({zo('i')} + zw) / 2", "stone", [1, 1], "spring", 2, count="orders", joined=True),
     box("st + 0.03", 0.3, "sd + 0.06", ["s * (aa + (o + 0.5) * st - 0.005)", 0, zo("o") + " + sd / 2 - 0.03"], "stone", MID, let=dict(o="floor(i / 2)", s=side), count="2 * orders", hide="bottom back", joined=True), box("cr * 3", "cr", "cr * 3", ["x", 0.3, "z"], "stone", NEAR, let=nook, count="2 * orders", turn=[180, 0, 0], taper=0.75, hide="back top"),
     box("cr * 3.4", "ch - 0.09", "cr * 3.4", ["x", "spring - ch", "z"], "stone", NEAR, let=nook, count="2 * orders", taper=0.6, hide="top"), box("st + 0.03", 0.09, "sd + 0.06", ["s * (aa + (o + 0.5) * st - 0.005)", "spring - 0.09", zo("o") + " + sd / 2 - 0.02"], "stone", MID, let=dict(o="floor(i / 2)", s=side), count="2 * orders", joined=True, hide="back"),
     A.along("(o + 0.24) * st", lambda x, y, a, let, n: spike("ts", "ts * 0.5", x, f"spring + {y}", zo("o") + " - 0.002", a, "stone", let=let, count=f"carve == 0 ? {n} : 0", **{}), orders="orders", first=1),
     A.along("(o + 0.24) * st", lambda x, y, a, let, n: prism("0.09 * st + 0.02", [["-0.3 * zz", "-0.5 * zz"], ["-0.02 * zz", "-0.5 * zz"], ["0.42 * zz", 0], ["-0.02 * zz", "0.5 * zz"], ["-0.3 * zz", "0.5 * zz"], ["0.12 * zz", 0]], [x, f"spring + {y}", zo("o") + " + 0.045 * st + 0.008"], "stone", NEAR, let={**let, "zz": "min(st * 0.62, seg)"}, turn=[0, 0, a], count=f"carve == 1 ? {n} : 0"), orders="orders", first=0),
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
     box(0.12, "h + (i < 2 ? 0 : 0)", 0.03, [f"{side} * (aa + 0.055)", 0, "-wall / 2 - 0.0145"], "stone", MID, count=2, hide="bottom"), box("2 * aa + 0.23", 0.12, 0.03, [0, "h - 0.005", "-wall / 2 - 0.0145"], "stone", MID),
     pair("lw", "h - 0.07", "0.008", "zl", "0.08", "aa - 0.052")],
    {"zw": "wall / 2", "st": "clamp(w * 0.12, 0.2, 0.42)", "sd": "clamp(w * 0.09, 0.15, 0.34)", "cr": "st * 0.24", "ch": "clamp(st * 1.1, 0.2, 0.42)", "lh": "clamp(w * 0.12, 0.2, 0.5)", "spring": "h + lh", **A.let, "dd": D, "pier": "clamp(w * 0.16, 0.28, 0.6)", "bb": "aa + dd + pier", "zf": zo("orders"), "slope": "crown == 0 ? 1.25 : 0", "y2": f"{top_of} + (crown == 0 ? 0.3 : 0.25)", "y1": "y2 - slope * bb",
     "seg": "(aq * (ae - as) * pi / 180 + st) / 12", "ts": "min(st * 0.4, seg * 0.8)", "nc": "max(3, round(bb * 1.6 / 0.42))", "nd": "max(5, round(2 * bb / 0.24))", "gy": "ar + dd + (y2 - ar - dd) * 0.36", "gr": "form == 2 ? 0 : min((y2 - ar - dd) * 0.26, 0.5)", "nl": "max(3, round((2 * aa - 0.12) / (lh * 0.72)))", "tr": "min(ar * 0.34, aa * 0.4)", "ty": "ar * 0.44", "pw": "clamp(w * 0.12, 0.2, 0.45)", "zl": "-wall / 2 + 0.045", "lw": "aa - 0.054"},
    cut=dict(w="w", h="h"), clear=dict(front=2, back="w / 2"), over="max(0.75, sd * 4)", loose=True, moving=[HUNG("aa - 0.052", "zl - 0.04")], anchors=STAND(), facts=[fact("clear", "Vão livre", "Clear opening", "w - (leaves ? 0.1 : 0) - (post ? pw : 0)", "m"), fact("height", "Altura do portal", "Height of the portal", "spring + (crown == 2 ? ar + dd : y2)", "m")])

def khatam(x, y, z, s, n, let=None, lv=NEAR, when=None, m=("glaze_cream", "glaze_cream", "glaze_turquoise", "gold"), **k):
    """The eight-pointed star of two squares, each a strap that passes over and under the other, round a small rosette. s: half its width, tip to tip."""
    sq = lambda r, a: [[f"({r}) * {num(math.cos(math.radians(a + 90 * j)))}", f"({r}) * {num(math.sin(math.radians(a + 90 * j)))}"] for j in range(4)]
    kw = dict(let=let, count=n, when=when, **k)
    w = f"({s}) * 0.17"
    return [prism(0.014, sq(s, 0), [x, y, f"{z} + 0.007"], m[0], lv, holes=[sq(f"({s}) - {w}", 0)], **kw), prism(0.018, sq(s, 45), [x, y, f"{z} + 0.009"], m[1], lv, holes=[sq(f"({s}) - {w}", 45)], **kw),
            prism(0.008, circle(f"({s}) * 0.6", 8, start=22.5), [x, y, f"{z} + 0.004"], m[2], lv, **kw), prism(0.02, foils(8, f"({s}) * 0.36", 2), [x, y, f"{z} + 0.01"], m[3], NEAR, **kw)]


def scroll(x, y, z, r, a0, way, m, n=1, let=None, lv=NEAR, turns=1.6, thick="0.016", bud=True, **k):
    """A stem in relief that winds in on itself, with leaves on its back. (x, y): where its eye is; a0: where it starts, in degrees; way: 1 or -1."""
    pts = [(1 - 0.8 * j / 34, 360 * turns * j / 34) for j in range(35)]
    path = [[f"({r}) * {num(q)} * cos(({a0}) + ({way}) * {num(b)})", f"({r}) * {num(q)} * sin(({a0}) + ({way}) * {num(b)})", 0] for q, b in pts]
    out = [part("tube", m, lv, [x, y, z], points=[[f"{thick}", f"-{thick}"], [f"{thick} * 0.9", f"{thick} * 0.5"], [0, f"{thick}"], [f"-{thick} * 0.9", f"{thick} * 0.5"], [f"-{thick}", f"-{thick}"]], path=path, count=n, let=let, **k)]
    if bud:
        leaf = [[0, -0.05], [0.16, 0.05, 0, 0.03], [0.4, 0.34], [0.12, 0.26, 0, 0.02], [-0.04, 0.1]]
        for q, b in (pts[3], pts[8], pts[13], pts[19]):
            ang = f"(({a0}) + ({way}) * {num(b)})"
            out.append(part("prism", m, lv, [f"{x} + ({r}) * {num(q)} * cos({ang})", f"{y} + ({r}) * {num(q)} * sin({ang})", z], size=[f"{thick} * 1.4"], points=[[f"({r}) * {num(u[0])}", f"({r}) * {num(u[1])}", 0, f"({r}) * {num(u[3])}"] if len(u) == 4 else [f"({r}) * {num(u[0])}", f"({r}) * {num(u[1])}"] for u in leaf], turn=[0, f"({way}) > 0 ? 0 : 180", f"({way}) > 0 ? {ang} : {ang} + 180"], count=n, let=let, round=f"{thick} * 0.4", **k))
        out.append(part("prism", m, lv, [x, y, z], size=[f"{thick} * 2"], points=foils(5, f"({r}) * 0.2", 3), count=n, let=let, round=f"{thick} * 0.5", **k))
    return out


# ------------------------------------------------------------------ the iwan, from the mosque of Isfahan: a tiled frame, a turquoise cable along the arch, and behind it a half vault of hanging cells under a shell
I, B = Head("a", "w", ("tudor", "pointed"), limits=dict(tudor=(0.8, 1.02, 1.2), pointed=(1.02, 1.25, 1.7))), Head("b", "dw + 0.1", ("tudor",), form="0", rise="(dw + 0.1) * 0.42", n=12, limits=dict(tudor=(0.4, 0.8, 1.2)))
E_ = Head("e", "ew", ("tudor",), form="0", rise="ew * 0.46", n=6, limits=dict(tudor=(0.4, 0.8, 1.2)))
TILE = lambda id, d, pt, en, when=None: stuff(id, pt, en, d, "tile ceramic masonry stone wall clay plaster", when)
BOXED = [["aa", 0], ["aa", "dv"], ["-aa", "dv"], ["-aa", 0]]
BOW = [(-0.945 + 1.945 * math.cos(math.radians(60.9 * k / 3)), 1.945 * math.sin(math.radians(60.9 * k / 3)) / 1.7) for k in range(4)]  # a pointed arch, half its width and its height being 1
RING = lambda r, k=8: [[f"{r} * {num(math.cos(math.radians(360 * j / k + 180 / k)))}", f"{r} * {num(math.sin(math.radians(360 * j / k + 180 / k)))}"] for j in range(k)]
lev = lambda t: f"(-vb + (vb + 0.6 * ar) * pow(({t}) / tiers, 0.94))"


def plan(k, t):
    """The line of a tier seen from above: at the foot it follows the three walls, higher up it draws in to half an oval. wa, da: half its width, how deep."""
    return {f"y{k}": lev(t), f"wa{k}": f"max(0.05, {I.reach(lev(t))} - 0.012)", f"da{k}": f"(dv - 0.03 - 0.46 * cell0) * pow(wa{k} / aa, 0.8)", f"om{k}": f"min(1, 0.12 + 1.1 * ({t}) / tiers)", f"ln{k}": f"2 * (wa{k} + da{k})"}


def spot(name, s, k):
    return {f"x{name}": f"clamp(da{k} + wa{k} - ({s}) * ln{k}, -wa{k}, wa{k}) * (1 - om{k}) + om{k} * wa{k} * cos(180 * ({s}))", f"q{name}": f"min(min(({s}) * ln{k}, da{k}), ln{k} - ({s}) * ln{k}) * (1 - om{k}) + om{k} * da{k} * sin(180 * ({s}))"}


def cells_(n, when):
    """The half vault. Every cell is a small pointed shell. Its foot is a curve seen from below, and it is carried by the trumpet that opens between the two
    cells under it: so each stands over the gap of the last tier and farther out into the light. n: cells of a tier."""
    base = {"t_": f"floor(i / {n + 1})", "c_": f"i % {n + 1}", "o_": "t_ % 2 == 0 ? 0 : -0.5", **plan(0, "t_"), **plan(1, "t_ + 1")}
    s = lambda k: f"((c_ + o_ + {k}) / {n})"
    niche = {**base, **spot("a", s(0), 0), **spot("b", s(1), 0), **spot("c", s(0.5), 1), "wd": "sqrt((xa - xb) * (xa - xb) + (qa - qb) * (qa - qb)) / 2", "yaw": "atan2(qa - qb, xa - xb)", "in_": "(xc - (xa + xb) / 2) * sin(yaw) - (qc - (qa + qb) / 2) * cos(yaw)", "hc": "y1 - y0", "lc": "sqrt(in_ * in_ + hc * hc)"}
    leaf = {**base, **spot("a", s(0), 0), **spot("b", s(1), 0), **spot("c", s(0.5), 1), **spot("d", s(1.5), 1), "w0": "sqrt((xa - xb) * (xa - xb) + (qa - qb) * (qa - qb)) / 2", "wd": "sqrt((xc - xd) * (xc - xd) + (qc - qd) * (qc - qd)) / 2", "yaw": "atan2(qc - qd, xc - xd)", "in_": "((xc + xd) / 2 - xb) * sin(yaw) - ((qc + qd) / 2 - qb) * cos(yaw)", "hc": "y1 - y0", "lc": "sqrt(in_ * in_ + hc * hc)"}
    mine = dict(let=niche, count=f"tiers * {n + 1}", when=f"({when}) && c_ < {n} + (t_ % 2)", turn=["atan2(in_, hc)", "yaw", 0])
    theirs = dict(let=leaf, count=f"tiers * {n + 1}", when=f"({when}) && c_ < {n} - 1 + (t_ % 2)", turn=["atan2(in_, hc)", "yaw", 0])
    at, foot = ["(xa + xb) / 2", "spring + y0", "zv - (qa + qb) / 2"], ["xb", "spring + y0", "zv - qb"]
    flare = lambda x, y, more=0.008: f"(w0 + (wd - w0) * {num(y)} - w0 * {num(x)} + {more})"
    rim = [[f"{num(x)} * wd", f"{num(y)} * lc", 0.004] for x, y in BOW]
    return [part("lathe", "cells", NEAR, at, points=[[f"{num(max(x, 0) * 0.9)} * wd", f"{num(y)} * lc"] for x, y in BOW[::-1]], sweep=180, oval=1.11, **mine),
            part("lathe", "tile", NEAR, foot, points=[[f"{flare(x, y)} * 0.9", f"{num(y)} * lc"] for x, y in BOW[::-1]], sweep=180, oval=1.11, **theirs),
            prism(0.03, [[flare(x, y), f"{num(y)} * lc"] for x, y in BOW] + [[f"-{flare(x, y)}", f"{num(y)} * lc"] for x, y in BOW[::-1]], foot, "tile", [1, 1], **theirs), part("tube", "glaze_cream", NEAR, at, points=[[0.013, -0.006], [0, 0.015], [-0.013, -0.006]], path=rim + [[f"-{x}", y, z] for x, y, z in rim[-2::-1]], **mine),
            part("tube", "glaze_turquoise", NEAR, at, points=[[0.012, -0.008], [0, 0.013], [-0.012, -0.008]], path=[[f"{num(0.985 * math.cos(math.radians(v)))} * wd", 0.0, f"-{num(0.88 * math.sin(math.radians(v)))} * wd"] for v in range(0, 181, 30)], **{**mine, "when": f"({mine['when']}) && t_ > 0"}),
            upright(BOXED + [[f"(clamp(da0 + wa0 - {num(k / n)} * ln0, -wa0, wa0) * (1 - om0) + om0 * wa0 * {num(math.cos(math.pi * k / n))})", f"0.002 + min(min({num(k / n)} * ln0, da0), ln0 - {num(k / n)} * ln0) * (1 - om0) + om0 * da0 * {num(math.sin(math.pi * k / n))}"] for k in range(n, -1, -1)], 0.11, [0, "spring + y0 - 0.11", "zv - 0.004"], "glaze_turquoise", MID, let={"t_": "0", **plan(0, "t_")}, when=when)]


def khatam(x, y, z, s, n, let=None, lv=NEAR, when=None, m=("glaze_cream", "glaze_cream", "glaze_turquoise", "gold"), **k):
    """The eight-pointed star of two squares, each a strap that passes over and under the other, round a small rosette. s: half its width, tip to tip."""
    sq = lambda r, a: [[f"({r}) * {num(math.cos(math.radians(a + 90 * j)))}", f"({r}) * {num(math.sin(math.radians(a + 90 * j)))}"] for j in range(4)]
    kw = dict(let=let, count=n, when=when, **k)
    w = f"({s}) * 0.17"
    return [prism(0.014, sq(s, 0), [x, y, f"{z} + 0.007"], m[0], lv, holes=[sq(f"({s}) - {w}", 0)], **kw), prism(0.018, sq(s, 45), [x, y, f"{z} + 0.009"], m[1], lv, holes=[sq(f"({s}) - {w}", 45)], **kw),
            prism(0.008, circle(f"({s}) * 0.6", 8, start=22.5), [x, y, f"{z} + 0.004"], m[2], lv, **kw), prism(0.02, foils(8, f"({s}) * 0.36", 2), [x, y, f"{z} + 0.01"], m[3], NEAR, **kw)]


def scroll(x, y, z, r, a0, way, m, n=1, let=None, lv=NEAR, turns=1.6, thick="0.016", bud=True, **k):
    """A stem in relief that winds in on itself, with leaves on its back. (x, y): where its eye is; a0: where it starts, in degrees; way: 1 or -1."""
    pts = [(1 - 0.8 * j / 34, 360 * turns * j / 34) for j in range(35)]
    path = [[f"({r}) * {num(q)} * cos(({a0}) + ({way}) * {num(b)})", f"({r}) * {num(q)} * sin(({a0}) + ({way}) * {num(b)})", 0] for q, b in pts]
    out = [part("tube", m, lv, [x, y, z], points=[[f"{thick}", f"-{thick}"], [f"{thick} * 0.9", f"{thick} * 0.5"], [0, f"{thick}"], [f"-{thick} * 0.9", f"{thick} * 0.5"], [f"-{thick}", f"-{thick}"]], path=path, count=n, let=let, **k)]
    if bud:
        leaf = [[0, -0.05], [0.16, 0.05, 0, 0.03], [0.4, 0.34], [0.12, 0.26, 0, 0.02], [-0.04, 0.1]]
        for q, b in (pts[3], pts[8], pts[13], pts[19]):
            ang = f"(({a0}) + ({way}) * {num(b)})"
            out.append(part("prism", m, lv, [f"{x} + ({r}) * {num(q)} * cos({ang})", f"{y} + ({r}) * {num(q)} * sin({ang})", z], size=[f"{thick} * 1.4"], points=[[f"({r}) * {num(u[0])}", f"({r}) * {num(u[1])}", 0, f"({r}) * {num(u[3])}"] if len(u) == 4 else [f"({r}) * {num(u[0])}", f"({r}) * {num(u[1])}"] for u in leaf], turn=[0, f"({way}) > 0 ? 0 : 180", f"({way}) > 0 ? {ang} : {ang} + 180"], count=n, let=let, round=f"{thick} * 0.4", **k))
        out.append(part("prism", m, lv, [x, y, z], size=[f"{thick} * 2"], points=foils(5, f"({r}) * 0.2", 3), count=n, let=let, round=f"{thick} * 0.5", **k))
    return out


# ------------------------------------------------------------------ the iwan, from the mosque of Isfahan: a tiled frame, a turquoise cable along the arch, and behind it a half vault of hanging cells under a shell
I, B = Head("a", "w", ("tudor", "pointed"), limits=dict(tudor=(0.8, 1.02, 1.2), pointed=(1.02, 1.25, 1.7))), Head("b", "dw + 0.1", ("tudor",), form="0", rise="(dw + 0.1) * 0.42", n=12, limits=dict(tudor=(0.4, 0.8, 1.2)))
E_ = Head("e", "ew", ("tudor",), form="0", rise="ew * 0.46", n=6, limits=dict(tudor=(0.4, 0.8, 1.2)))
TILE = lambda id, d, pt, en, when=None: stuff(id, pt, en, d, "tile ceramic masonry stone wall clay plaster", when)
BOXED = [["aa", 0], ["aa", "dv"], ["-aa", "dv"], ["-aa", 0]]
BOW = [(-0.945 + 1.945 * math.cos(math.radians(60.9 * k / 3)), 1.945 * math.sin(math.radians(60.9 * k / 3)) / 1.7) for k in range(4)]  # a pointed arch, half its width and its height being 1
RING = lambda r, k=8: [[f"{r} * {num(math.cos(math.radians(360 * j / k + 180 / k)))}", f"{r} * {num(math.sin(math.radians(360 * j / k + 180 / k)))}"] for j in range(k)]
lev = lambda t: f"(-vb + (vb + 0.6 * ar) * pow(({t}) / tiers, 0.94))"


def plan(k, t):
    """The line of a tier seen from above: at the foot it follows the three walls, higher up it draws in to half an oval. wa, da: half its width, how deep."""
    return {f"y{k}": lev(t), f"wa{k}": f"max(0.05, {I.reach(lev(t))} - 0.012)", f"da{k}": f"(dv - 0.03 - 0.46 * cell0) * pow(wa{k} / aa, 0.8)", f"om{k}": f"min(1, 0.12 + 1.1 * ({t}) / tiers)", f"ln{k}": f"2 * (wa{k} + da{k})"}


def spot(name, s, k):
    return {f"x{name}": f"clamp(da{k} + wa{k} - ({s}) * ln{k}, -wa{k}, wa{k}) * (1 - om{k}) + om{k} * wa{k} * cos(180 * ({s}))", f"q{name}": f"min(min(({s}) * ln{k}, da{k}), ln{k} - ({s}) * ln{k}) * (1 - om{k}) + om{k} * da{k} * sin(180 * ({s}))"}


def cells_(n, when):
    """The half vault. The corners of every tier stand over the crowns of the tier under it and farther in, so each niche leans out over the last;
    between two niches a leaf comes down to a point, and from every point a small foot hangs. n: niches of a tier."""
    base = {"t_": f"floor(i / {n + 1})", "c_": f"i % {n + 1}", "o_": "t_ % 2 == 0 ? 0 : -0.5", **plan(0, "t_"), **plan(1, "t_ + 1")}
    s = lambda k: f"((c_ + o_ + {k}) / {n})"
    niche = {**base, **spot("a", s(0), 0), **spot("b", s(1), 0), **spot("c", s(0.5), 1), "wd": "sqrt((xa - xb) * (xa - xb) + (qa - qb) * (qa - qb)) / 2", "yaw": "atan2(qa - qb, xa - xb)", "in_": "(xc - (xa + xb) / 2) * sin(yaw) - (qc - (qa + qb) / 2) * cos(yaw)", "hc": "y1 - y0", "lc": "sqrt(in_ * in_ + hc * hc)"}
    leaf = {**base, **spot("a", s(0), 0), **spot("b", s(1), 0), **spot("c", s(0.5), 1), **spot("d", s(1.5), 1), "w0": "sqrt((xa - xb) * (xa - xb) + (qa - qb) * (qa - qb)) / 2", "wd": "sqrt((xc - xd) * (xc - xd) + (qc - qd) * (qc - qd)) / 2", "yaw": "atan2(qc - qd, xc - xd)", "in_": "((xc + xd) / 2 - xb) * sin(yaw) - ((qc + qd) / 2 - qb) * cos(yaw)", "hc": "y1 - y0", "lc": "sqrt(in_ * in_ + hc * hc)"}
    mine = dict(let=niche, count=f"tiers * {n + 1}", when=f"({when}) && c_ < {n} + (t_ % 2)", turn=["atan2(in_, hc)", "yaw", 0])
    theirs = dict(let=leaf, count=f"tiers * {n + 1}", when=f"({when}) && c_ < {n} - 1 + (t_ % 2)", turn=["atan2(in_, hc)", "yaw", 0])
    at, foot = ["(xa + xb) / 2", "spring + y0", "zw - (qa + qb) / 2"], ["xb", "spring + y0", "zw - qb"]
    edge_ = lambda s: [[f"{s} * (w0 + (wd - w0) * {num(y)} - w0 * {num(x)} + 0.012)", f"{num(y)} * lc"] for x, y in BOW]
    line_ = lambda pts, m, lv=NEAR, r=0.016: part("tube", m, lv, at, points=[[r, -r], [0, r * 1.1], [-r, -r]], path=pts, **mine)
    out = [part("lathe", "cells", NEAR, at, points=[[f"{num(max(x, 0) * 0.92)} * wd", f"{num(y * 1.03)} * lc"] for x, y in BOW[::-1]], sweep=180, oval=1.15, **mine),
           prism(0.03, edge_(1) + edge_(-1)[::-1], foot, "tile", MID, **theirs),
           line_([[f"{num(x)} * wd", f"{num(y)} * lc", 0.016] for x, y in BOW] + [[f"-{num(x)} * wd", f"{num(y)} * lc", 0.016] for x, y in BOW[-2::-1]], "glaze_cream"),
           box("0.022 + 0.03 * min(1, wd * 3)", "lc * 0.34", 0.045, [foot[0], "spring + y0 - lc * 0.3", f"{foot[2]} + 0.004"], "glaze_cream", NEAR, let=leaf, count=theirs["count"], when=theirs["when"], turn=["atan2(in_, hc) * 0.3", "yaw", 0], taper=0.45, hide="back")]
    ledge = [[f"clamp(da0 + wa0 - {num(k / (2 * n))} * ln0, -wa0, wa0) * (1 - om0) + om0 * wa0 * {num(math.cos(math.pi * k / (2 * n)))}", f"0.002 + min(min({num(k / (2 * n))} * ln0, da0), ln0 - {num(k / (2 * n))} * ln0) * (1 - om0) + om0 * da0 * {num(math.sin(math.pi * k / (2 * n)))}"] for k in range(2 * n, -1, -1)]
    return out + [upright(BOXED + ledge[::2], 0.02, [0, "spring + y0 - 0.014", "zw - 0.004"], "tile", MID, let={"t_": "i", **plan(0, "t_")}, count="tiers", when=when), upright(BOXED + ledge, 0.1, [0, "spring + y0 - 0.1", "zw - 0.004"], "glaze_turquoise", MID, let={"t_": "0", **plan(0, "t_")}, when=when)]


def framed(x, y, wide, tall, z, n, field, when=None, arch=True, let=None, lv=MID, turn=None, **k):
    """A panel of tile: a cream fillet, a border, and in the field a blind arch edged in cream and turquoise. (x, y): the middle of its foot."""
    kw = dict(count=n, when=when, let=let, turn=turn)
    rect = lambda d: [[f"({wide}) / 2 - {d}", d], [f"({wide}) / 2 - {d}", f"({tall}) - {d}"], [f"-({wide}) / 2 + {d}", f"({tall}) - {d}"], [f"-({wide}) / 2 + {d}", d]]
    return [prism(0.026, rect(0), [x, y, z], "glaze_cream", lv, holes=[rect(0.022)], **kw), prism(0.012, rect(0.02), [x, y, z], "tile_medallion", lv, holes=[rect(0.1)], **kw), prism(0.026, rect(0.1), [x, y, z], "glaze_turquoise", NEAR, holes=[rect(0.116)], **kw), prism(0.012, rect(0.11), [x, y, z], field, lv, **kw)]


def rosette(x, y, z, r, n):
    """A round of painted leaves (tools/make_openings_textures.py), in a rim of glaze that stands a little out."""
    return [part("card", "tile_picture", ALL, [x, f"{y} - ({r})", f"{z} + 0.012"], size=[f"2 * ({r})", f"2 * ({r})"], picture="tile_medallion", count=n)]


line3 = [[0.014, -0.014], [0.014, 0.014], [-0.014, 0.014], [-0.014, -0.014]]
half_frame = lambda every, d, lv, m, z, t_, off, top_="hh": prism(t_, [[f"hw - ({off})", "-spring"], [f"hw - ({off})", f"({top_}) - spring"], [0, f"({top_}) - spring"]] + I.right(d, every)[::-1] + [[I.at(0, d)[0], "-spring"]], [0, "spring", z], m, lv, count=2, turn=[0, "i * 180", 0], joined=True)
spandrel = lambda every, lv: prism(0.02, [["sx", "-0.02"], ["sx", "sy - spring"], [0, "sy - spring"]] + I.right(0.13, every)[::-1] + [[I.at(0, 0.13)[0], "-0.02"]], [0, "spring", "zf + 0.01"], "tile", lv, count=2, turn=[0, "i * 180", 0], joined=True)
iwan = recipe("portal_iwan", "Iwan portal", M + "arches of 3 to 12 m by 5 to 20 m in a frame that rises 1 to 3 m over them, niches 2 to 6 m deep, four to nine tiers of cells in the half vault, a door of 1.20 to 2.20 m at the back",
    ["2 * hw + 0.1", "hh + 0.3", "wall + 2 * depth"],
    [W(4.0, 2.6, 8, "Largura do arco", "Width of the arch"), H(5.6, 4.0, 12, "Altura do arco", "Height of the arch"), WALL(0.3), length("depth", "Profundidade do nicho", "Depth of the niche", 1.45, 1.1, 4), length("fw", "Largura da moldura", "Width of the frame", 1.0, 0.5, 2.5, step=0.05), I.choice("tudor"), I.height(0.6),
     choice("vault", "Meia abóbada", "Half vault", "cells", ("cells", "Mocárabes", "Muqarnas"), ("smooth", "Lisa, com nervuras", "Smooth, ribbed")), count("tiers", "Fiadas de mocárabes", "Tiers of cells", 5, 3, 6, "vault == 0"), switch("leaves", "Folhas da porta", "Leaves of the door", True),
     TILE("tile", "tile_arabesque", "Azulejo", "Tile"), TILE("cells", "tile_arabesque_pale", "Azulejo das células", "Tile of the cells", "vault == 0"), TILE("body", "brick_fire", "Corpo e avesso", "Body and back"), STONE("travertine", "Rodapé de pedra", "Stone dado"), TIMBER("walnut_warm", "leaves")],
    [half_frame(1, 0, NEAR, "body", "zf - 0.045", 0.09, 0), half_frame(2, 0, [1, 1], "body", "zf - 0.045", 0.09, 0), box("hw - aa - 0.03", "hh", "fd - 0.08", [f"{side} * (hw + aa + 0.03) / 2", 0, "zw + (fd - 0.08) / 2"], "body", MID, count=2, hide="bottom", joined=True), box("2 * aa + 0.08", "hh - hi - 0.06", "fd - 0.08", [0, "hi + 0.06", "zw + (fd - 0.08) / 2"], "body", MID, joined=True, hide="left right"), half_frame(4, 0, FAR, "tile", "zw + fd / 2", "fd", 0), I.band(-0.014, 0.004, 0.1, "spring", "zf - 0.052", "glaze_turquoise", NEAR, "spring"),
     # the frame: a border along the top, spandrels, panels one over another at the sides
     spandrel(1, NEAR), spandrel(2, [1, 1]), box("2 * hw - 0.1", "fb", 0.02, [0, "hh - fb - 0.07", "zf + 0.01"], "tile_medallion", MID, joined=True), box("2 * hw - 0.02", 0.035, 0.05, [0, "i == 0 ? hh - 0.07 : hh - fb - 0.105", "zf + 0.022"], "glaze_turquoise", MID, count=2), box("2 * hw - 0.02", 0.022, 0.034, [0, "i == 0 ? hh - 0.035 : hh - fb - 0.127", "zf + 0.014"], "glaze_cream", NEAR, count=2),
     box("2 * hw + 0.1", 0.09, "fd + 0.1", [0, "hh", "zw + fd / 2 + 0.03"], "body", ALL, round=0.012), box("2 * hw + 0.02", 0.05, "fd + 0.04", [0, "hh + 0.09", "zw + fd / 2 + 0.01"], "glaze_turquoise", MID, round=0.01),
     I.sweep(line3, "spring", "glaze_cream", NEAR, 0.128, "spring - 1", z="zf + 0.012"), box(0.03, "sy - 1", 0.034, [f"{side} * (sx + 0.008)", 1, "zf + 0.014"], "glaze_cream", MID, count=2, hide="top bottom back"),
     framed(f"{side} * (sx + hw + 0.0) / 2", "1.0 + ph_ * floor(i / 2) + 0.02", "hw - sx - 0.07", "ph_ - 0.04", "zf + 0.014", "2 * np_", "tile", "hw - sx > 0.36"),
     when_("ew > 0.12", [E_.sweep([[0.014, -0.012], [0, 0.014], [-0.014, -0.012]], "1.0 + ph_ * (floor(i / 2) + 1) - 0.17 - er", "glaze_cream", NEAR, down="ph_ - 0.34 - er", every=2, x=f"{side} * (sx + hw) / 2", z="zf + 0.022", count="2 * np_"), rosette(f"{side} * (sx + hw) / 2", "1.0 + ph_ * (floor(i / 2) + 0.48)", "zf + 0.02", "min(ew * 0.38, ph_ * 0.2)", "2 * np_")]),
     rosette(f"{side} * xs", "ys", "zf + 0.02", "rs", 2),
     # the cable: a twisted cord of glazed tile
     part("tube", "cable_turquoise", NEAR, [0, "spring", "zf + 0.014"], radius="rp", path=[[*q, 0] for q in I.line(0.045, "spring - 1.1")]), I.band(-0.01, 0.1, 0.09, "spring", "zf + 0.02", "glaze_turquoise", FROM_MID, "spring - 1.1", 2),
     # the foot of the frame: slabs of stone, a turned vase under each end of the cable
     box("hw - ax0 - 0.17", 0.96, 0.05, [f"{side} * (hw + ax0 + 0.17) / 2", 0, "zf + 0.022"], "stone", ALL, count=2, hide="bottom back", joined=True), box("hw - ax0 + 0.02", 0.14, 0.09, [f"{side} * (hw + ax0 + 0.01) / 2", 0, "zf + 0.04"], "stone", NEAR, count=2, hide="bottom back"), box(0.2, 0.5, 0.18, [f"{side} * (ax0 + 0.05)", 0, "zf + 0.01"], "stone", MID, count=2, hide="bottom"),
     lathe([[0.085, 0], [0.06, 0.05], [0.1, 0.17], [0.113, 0.3], [0.055, 0.48], [0.085, 0.55], [0.085, 0.6]], [f"{side} * (ax0 + 0.05)", 0.5, "zf + 0.01"], "stone", NEAR, count=2),
     # the niche: a box of masonry whose inside is lined
     box(0.2, "hi + 0.25", "depth", [f"{side} * (aa + 0.1)", 0, "zb + depth / 2"], "body", ALL, count=2, hide="bottom", joined=True), box("2 * aa + 0.4", 0.2, "depth + 0.2", [0, "hi + 0.05", "zb + depth / 2 - 0.1"], "body", ALL, joined=True), box("aa - dw / 2 + 0.15", "hi + 0.05", 0.2, [f"{side} * (aa + 0.25 + dw / 2) / 2", 0, "zb - 0.1"], "body", ALL, count=2, hide="bottom", joined=True), box("dw + 0.1", "hi + 0.05 - dh - br", 0.2, [0, "dh + br", "zb - 0.1"], "body", ALL, joined=True, hide="left right"), B.wall("dw + 0.1", "br", 0.2, "dh", "body", NEAR, z="zb - 0.1"),
     box(0.03, "hi - 1", "dv - 0.002", [f"{side} * (aa + 0.013)", 1, "zb + dv / 2"], "tile", MID, count=2, joined=True, hide="top bottom"), box("aa - dw / 2 - 0.05", "hi - 1", 0.03, [f"{side} * (aa + dw / 2 + 0.05) / 2", 1, "zb + 0.013"], "tile", MID, count=2, joined=True, hide="top bottom"), box("dw + 0.1", "hi - dh - br", 0.03, [0, "dh + br", "zb + 0.013"], "tile", MID, joined=True, hide="top bottom"), B.wall("dw + 0.1", "br", 0.03, "dh", "tile", NEAR, z="zb + 0.013"), box("2 * aa + 0.02", 0.03, "dv - 0.01", [0, "hi + 0.026", "zb + dv / 2"], "tile", MID, hide="left right front back"),
     # the running border under the vault, on the three walls, and its fillets
     box("2 * aa", "bh_", 0.02, [0, "yb_", "zb + 0.036"], "tile_medallion", MID, joined=True), box(0.02, "bh_", "dv - 0.03", [f"{side} * (aa - 0.01)", "yb_", "zb + dv / 2"], "tile_medallion", MID, count=2, joined=True), box("2 * aa - 0.06", 0.022, 0.04, [0, "yb_ + (i == 0 ? -0.02 : bh_)", "zb + 0.045"], "glaze_cream", NEAR, count=2), box(0.04, 0.022, "dv - 0.03", [f"{side} * (aa - 0.012)", "yb_ + (i < 2 ? -0.02 : bh_)", "zb + dv / 2"], "glaze_cream", NEAR, count=4),
     framed(f"{side} * (aa + dw / 2 + 0.24) / 2", 1.06, "aa - dw / 2 - 0.34", "yb_ - 1.14", "zb + 0.036", 2, "tile", "yb_ > 1.7"), framed(f"{side} * (aa - 0.01)", 1.06, "dv - 0.3", "yb_ - 1.14", "zb + dv / 2", 2, "tile", "yb_ > 1.7", turn=[0, 90, 0]),
     box(0.05, 1.0, "dv - 0.002", [f"{side} * (aa - 0.0)", 0, "zb + dv / 2"], "stone", MID, count=2, joined=True, hide="bottom"), box("aa - dw / 2 - 0.2", 1.0, 0.05, [f"{side} * (aa + dw / 2 + 0.2) / 2", 0, "zb + 0.025"], "stone", MID, count=2, joined=True, hide="bottom"), box(0.075, 0.12, "dv - 0.004", [f"{side} * (aa - 0.012)", 0, "zb + dv / 2"], "stone", NEAR, count=2, hide="bottom"), box("aa - dw / 2 - 0.2", 0.12, 0.075, [f"{side} * (aa + dw / 2 + 0.2) / 2", 0, "zb + 0.0375"], "stone", NEAR, count=2, hide="bottom"),
     # the door: a pointed arch of tile edged in turquoise, a wooden frame, two panelled leaves
     B.band(0.0, 0.15, 0.06, "dh", "zb + 0.045", "tile_medallion", NEAR, "dh"), B.sweep([[f"0.022 * {num(math.cos(math.radians(a)))}", f"0.022 * {num(math.sin(math.radians(a)))}"] for a in range(0, 360, 60)], "dh", "glaze_turquoise", NEAR, 0.16, "dh", z="zb + 0.07"), B.sweep(line3, "dh", "glaze_cream", NEAR, 0.004, "dh", z="zb + 0.07"), B.fill(-0.0, 0.05, "dh", "zb - 0.03", "tile", MID, 0.0, 1),
     box(0.09, "dh", 0.16, [f"{side} * (dw / 2 + 0.005)", 0, "zb - 0.06"], "leaf", MID, count=2, hide="top bottom", round=0.006, grain="y"), box("dw + 0.1", 0.1, 0.17, [0, "dh - 0.06", "zb - 0.06"], "leaf", MID, round=0.006, grain="x"),
     box("dw / 2 - 0.042", "dh - 0.075", 0.05, ["(i == 0 ? -1 : 1) * (dw / 4 - 0.02)", 0.01, "zb - 0.08"], "leaf", ALL, count="leaves ? 2 : 0", moves="leaf", grain="y"),
     *[box("dw / 2 - 0.2", h_, 0.07, ["(i == 0 ? -1 : 1) * (dw / 4 - 0.02)", y_, "zb - 0.08"], "leaf", NEAR, count="leaves ? 2 : 0", round=0.012, moves="leaf", grain="y") for y_, h_ in ((0.14, "dh * 0.24"), ("dh * 0.76", "dh * 0.17"))], box("dw / 2 - 0.2", "dh * 0.3", 0.07, ["(i == 0 ? -1 : 1) * (dw / 4 - 0.02)", "dh * 0.42", "zb - 0.08"], "leaf", NEAR, count="leaves ? 2 : 0", round=0.012, moves="leaf", grain="y"),
     box(0.045, "dh - 0.09", 0.02, [0.004, 0.02, "zb - 0.045"], "leaf", NEAR, count="leaves ? 2 : 0", when="i == 1", moves="leaf", round=0.004, grain="y"), part("tube", "brass", NEAR, ["(i % 2 == 0 ? -1 : 1) * 0.1", 1.12, "zb - 0.03"], points=RING(0.008, 4), path=[[num(0.05 * math.cos(math.radians(a))), num(0.05 * math.sin(math.radians(a))), 0.012] for a in range(0, 361, 30)], count="leaves ? 2 : 0", moves="leaf"),
     # the vault
     cells_(10, "vault == 0 && w < 4.7"), cells_(13, "vault == 0 && w >= 4.7 && w < 6.2"), cells_(17, "vault == 0 && w >= 6.2"),
     part("lathe", "tile_rays", NEAR, [0, "spring + st_", "zv"], points=[[f"{num(max(math.sin(math.radians(v)), 0.001))} * sd_", f"{num(math.cos(math.radians(v)))} * (ar * 0.97 - st_)"] for v in range(0, 91, 15)], sweep=180, oval="sa_ / sd_", when="vault == 0", grain="y"), part("lathe", "tile", FROM_MID, [0, "spring - vb", "zv"], points=[["max(ax12, 0)", "ar + vb"], ["ax9 * dv / aa", "ay9 + vb"], ["ax6 * dv / aa", "ay6 + vb"], ["ax3 * dv / aa", "ay3 + vb"], ["dv", 0]], sweep=180, oval="aa / dv", when="vault == 0", grain="x"),
     part("tube", "glaze_turquoise", NEAR, [0, "spring + st_", "zv"], points=[[0.024, -0.02], [0.024, 0.02], [-0.024, 0.02], [-0.024, -0.02]], path=[[f"sa_ * {num(0.985 * math.cos(math.radians(a)))}", 0, f"-sd_ * {num(0.985 * math.sin(math.radians(a)))} - 0.002"] for a in range(0, 181, 10)], when="vault == 0"),
     part("tube", "glaze_cream", NEAR, [0, "spring + st_", "zv"], points=[[0.014, -0.012], [0, 0.018], [-0.014, -0.012]], path=[[f"{num(math.sin(math.radians(v)))} * sa_ * 0.985 * cos(b)", f"{num(math.cos(math.radians(v)))} * (ar * 0.97 - st_) * 0.985", f"-{num(math.sin(math.radians(v)))} * sd_ * 0.985 * sin(b)"] for v in range(4, 91, 14)], let=dict(b="180 * i / 12"), count=13, when="vault == 0"), lathe([[0.02, -0.09], [0.1, -0.06], [0.16, 0.0], [0.16, 0.02]], [0, "spring + ar * 0.96", "zv - 0.16"], "glaze_turquoise", NEAR, when="vault == 0"),
     when_("vault == 1", [part("lathe", "tile", MID, [0, "spring", "zv"], points=[[f"max(ax{k}, 0) * (dv - 0.04) / aa", f"ay{k}"] for k in range(12, -1, -1)], sweep=180, oval="aa * 0.995 / (dv - 0.04)"), part("tube", "glaze_cream", NEAR, [0, "spring", "zv"], points=[[0.03, -0.02], [0.03, 0.02], [-0.03, 0.02], [-0.03, -0.02]], path=[[f"max(ax{k}, 0.03) * 0.985 * cos(b)", f"ay{k} - 0.01", f"-max(ax{k}, 0.03) * 0.985 * (dv - 0.04) / aa * sin(b)"] for k in range(0, 13)], let=dict(b="180 * (i + 0.5) / 9"), count=9), upright(BOXED + [[f"aa * 0.985 * {num(math.cos(math.radians(a)))}", f"0.002 + (dv - 0.05) * {num(math.sin(math.radians(a)))}"] for a in range(180, -1, -9)], 0.1, [0, "spring - 0.08", "zv - 0.004"], "glaze_turquoise", MID)])],
    {"zw": "wall / 2", "fd": "0.32", "zf": "zw + fd", "zb": "zw - depth", "zv": "zf - 0.095", "dv": "zv - zb", "hw": "w / 2 + fw", **I.let, "vb": "vault == 0 ? 0.3 * ar : 0", "hi": "max(h, ar + vb + 2.75)", "hh": "hi + clamp(fw * 1.1, 0.7, 2.2)", "spring": "hi - ar", "cell0": "2 * (w / 2 + depth) / (w < 4.7 ? 10 : w < 6.2 ? 13 : 17)", "fb": "clamp(fw * 0.42, 0.24, 0.8)", "sx": "max(aa + 0.2, min(hw - 0.05, aa + 0.2))", "sy": "hh - fb - 0.12", "np_": "clamp(round((sy - 1) / ((hw - sx) * 1.9 + 0.2)), 1, 6)", "ph_": "(sy - 1) / np_", "ew": "max(0.05, hw - sx - 0.34)", **E_.let,
     "xi": "sx - 0.04", "yi": "sy - 0.03", "rs": "clamp(0.13 * aa, 0.1, 0.5)", "xs": "xi - rs * 1.5", "ys": "yi - rs * 1.5", "rp": "clamp(w * 0.016, 0.06, 0.12)", "dw": "clamp(w * 0.32, 1.1, 2.2)", **B.let, "bh_": "clamp(hi * 0.055, 0.22, 0.6)", "yb_": "spring - vb - 0.14 - bh_", "dh": "min(yb_ - br - 0.24, dw * 1.75)",
     "st_": f"{lev('tiers')}", "sa_": f"max(0.05, {I.reach(lev('tiers'))} - 0.012)", "sd_": "(dv - 0.03 - 0.46 * cell0) * pow(sa_ / aa, 0.8)"},
    cut=dict(w="w", h="hi"), clear=dict(front=2, back="depth"), over=0.7, loose=True, moving=[HUNG("dw / 2 - 0.04", "zb - 0.105")], anchors=[anchor("niche", "stand", [0, 0, "zw - depth * 0.45"], 180)], facts=[fact("clear", "Vão da porta", "Door opening", "dw - 0.1", "m"), fact("height", "Altura do pórtico", "Height of the portal", "hh", "m")])

# ------------------------------------------------------------------ the great door: nails in rows, a small door in the large one
G, K = Head("a", "w - 0.02", ("round", "segmental", "pointed", "horseshoe", "flat")), Head("b", "ww", ("segmental",), form="0", rise="ww * 0.16", n=4)
wicket = lambda d: [[f"wx + ww / 2 + {d}", f"wy - {d}"], *[[f"wx + {x}", f"wy + wh - br + {y}"] for x, y in K.line(d)], [f"wx - ww / 2 - {d}", f"wy - {d}"]]
flip = lambda pts: [[f"-({x})", y] for x, y in pts][::-1]
leaf_right = [["0.004", "0.02 - spring"], [G.at(0, -0.02)[0], "0.02 - spring"]] + G.right(-0.02)[:-1] + [["0.004", "ar - 0.02 * av12"]]
NAIL = "clamp(lw * 0.045, 0.03, 0.075)"
monumental = recipe("door_monumental", "Monumental door", M + "openings of 2 to 5 m by 3 to 8 m, leaves of 8 to 15 cm of boards on a frame, nails of 3 to 8 cm in rows every 40 to 70 cm, a wicket of 65 to 90 cm by 1.60 to 1.90 m",
    ["w + 2 * sw + 0.1", "hi + sw * av12 + 0.1", "wall + 0.3"],
    [W(2.6, 1.6, 6), H(3.9, 2.4, 9), WALL(0.4), G.choice("round"), G.height(0.5), choice("style", "Folhas", "Leaves", "nails", ("nails", "Cravos em fiadas", "Rows of nails"), ("straps", "Ferragens forjadas", "Wrought straps"), ("panels", "Almofadas", "Raised panels")), switch("door", "Porta pequena na folha", "Wicket in the leaf", True, "w >= 2.2"), length("sw", "Largura da moldura de pedra", "Width of the stone surround", 0.32, 0.12, 0.9), TIMBER("oak_smoked"), IRON(), STONE("sandstone", "Moldura", "Surround"), FACE(when="form != 4"), INNER("form != 4")],
    [G.wall("w", "ar", "wall", "spring", "face", NEAR, inside="inner"), G.wall("w", "ar", "wall", "spring", "face", [1, 1], every=2), box("aa - ax0 + 0.012", "spring", "wall", [f"{side} * (aa + ax0 + 0.012) / 2", 0, 0], "face", ALL, count=2, when="aa - ax0 > 0.004", hide="bottom", joined=True), G.wall("w", "ar", "wall", "spring", "face", FAR, every=4),
     G.stones(0, "sw", 0.1, "spring", "wall / 2 + 0.02", "stone", NEAR, each=2, joint=0.008, round=0.006), box("sw * (floor(i / 2) % 2 == 0 ? 1 : 0.72)", "spring / nq - 0.008", 0.1, [f"{side} * (ax0 + sw * (floor(i / 2) % 2 == 0 ? 1 : 0.72) / 2)", "spring * floor(i / 2) / nq + 0.004", "wall / 2 + 0.02"], "stone", NEAR, count="2 * nq", round=0.006), G.band(0, "sw * 0.7", 0.09, "spring", "wall / 2 + 0.018", "stone", NEAR, "spring - 0.002"), G.band(0, "sw * 0.9", 0.1, "spring", "wall / 2 + 0.02", "stone", [1, 1], "spring", 2), G.band(0, "sw * 0.9", 0.1, "spring", "wall / 2 + 0.02", "stone", FAR, "spring", 6),
     G.band(-0.012, 0.002, "wall - 0.004", "spring", 0, "stone", MID, "spring", 2), G.band(0, 0.1, 0.02, "spring", "-wall / 2 - 0.01", "stone", MID, "spring", 2),
     # each leaf in one piece; the left one is cut for the wicket
     prism("lt", leaf_right, [0, "spring", "zl"], "leaf", MID, moves="leaf", count=2, when="i == 1 || !has", turn=[0, "i == 0 ? 180 : 0", 0], grain="y"), prism("lt", flip(leaf_right), [0, "spring", "zl"], "leaf", MID, holes=[[[x, f"{y} - spring"] for x, y in wicket("0.004")]], when="has", moves="leaf", grain="y"),
     prism("lt * 0.86", wicket("-0.004"), [0, 0, "zl"], "leaf", MID, when="has", moves="wicket", grain="y"), prism("lt * 0.2", wicket(0.02), [0, 0, "zl - lt * 0.6"], "leaf", NEAR, when="has", moves="wicket", grain="y"), box("2 * ax0 - 0.04", "hi - 0.3", "lt", [0, 0.02, "zl"], "leaf", FAR),
     box(0.007, "spring + top_ - 0.09 - yb", "lt + 0.004", ["x", "yb", "zl"], "ebonised", NEAR, let=dict(k="floor(i / (nb - 1))", x="(k == 0 ? -1 : 1) * lw * (i % (nb - 1) + 1) / nb", top_=G.top("x"), yb="has && k == 0 && abs(x - wx) < ww / 2 + 0.03 ? wy + wh + 0.02 : 0.03"), count="style == 2 ? 0 : 2 * (nb - 1)", moves="leaf", hide="left right top bottom"),
     tube(0.01, [["0", 0, 0], ["0", "wh - 0.12", 0]], ["wx - ww / 2 + ww * (i + 1) / 4", "wy + 0.03", "zl + lt * 0.43 - 0.007"], "ebonised", NEAR, count="has && style != 2 ? 3 : 0", section="square", moves="wicket"),
     # rows of nails, in pairs, and one all round
     when_("style == 0", [spike("nail", "nail * 0.6", "x", "y", "zl + lt / 2 - 0.001", 0, "iron", let=dict(k="floor(i / (rows_ * cols_))", q="i % (rows_ * cols_)", r="floor(q / cols_)", x="(k == 0 ? -1 : 1) * (0.09 + (lw - 0.18) * (q % cols_ + 0.5) / cols_)", y="0.16 + (spring - 0.2) * floor(r / 2) / max(rows_ / 2 - 1, 1) + (r % 2 == 0 ? 0 : 1.5) * nail"), count="2 * rows_ * cols_", when="!has || k == 1 || abs(x - wx) > ww / 2 + nail || y > wy + wh + nail || y < wy - nail", moves="leaf"),
         spike("nail", "nail * 0.6", "wx + ww * ((i % 4) / 3 - 0.5) * 0.8", "wy + 0.1 + (wh - br - 0.16) * floor(i / 4) / 3", "zl + lt * 0.43 - 0.001", 0, "iron", count="has ? 16 : 0", moves="wicket"), G.along("-0.02 - 1.6 * nail", lambda x, y, a, let, n: spike("nail", "nail * 0.6", x, f"spring + {y}", "zl + lt / 2 - 0.001", a, "iron", let=let, count=n, moves="leaf"), first=1, crown=False)]),
     when_("style == 1", [box("lw * 0.8", "0.02 + nail", 0.014, ["(k == 0 ? -1 : 1) * (lw * 0.6 - 0.02)", "spring * (q + 0.5) / nst", "zl + lt / 2 + 0.006"], "iron", MID, let=dict(k="floor(i / nst)", q="i % nst"), count="2 * nst", when="k == 1 || !has", moves="leaf", hide="back"), box("has ? lw - 0.06 - abs(wx) - ww / 2 : 0.1", "0.02 + nail", 0.014, ["-lw + 0.02 + (lw - 0.06 - abs(wx) - ww / 2) / 2", "spring * (i + 0.5) / nst", "zl + lt / 2 + 0.006"], "iron", MID, count="has ? nst : 0", moves="leaf", hide="back"),
         part("tube", "iron", NEAR, ["(k == 0 ? -1 : 1) * lw * (0.3 + 0.34 * (floor(q / 2) % 2))", "spring * (floor(q / 4) + 0.5) / nst", "zl + lt / 2 + 0.006"], points=[[0.007, "-0.3 * nail"], [0.007, "0.3 * nail"], [-0.007, "0.3 * nail"], [-0.007, "-0.3 * nail"]], path=[[f"{num(math.sin(math.radians(a)) * f)} * cr_ * (k == 0 ? 1 : -1)", f"{num(1 - math.cos(math.radians(a)) * f)} * cr_ * (q % 2 == 0 ? 1 : -1)", 0] for a, f in ((0, 1), (40, 1), (80, 1), (120, 0.97), (160, 0.92), (200, 0.84), (240, 0.73), (280, 0.6))], let=dict(k="floor(i / (4 * nst))", q="i % (4 * nst)", cr_="min(lw * 0.13, spring * 0.36 / nst)"), count="8 * nst", when="k == 1 || !has", moves="leaf")]),
     when_("style == 2", [box("pw_", "ph_", 0.05, ["(k == 0 ? -1 : 1) * (0.1 + (lw - 0.2) * (q % 2 + 0.5) / 2)", "0.12 + (spring - 0.16) * floor(q / 2) / np_", "zl + (f == 0 ? 1 : -1) * lt / 2"], "leaf", NEAR, let=dict(k="floor(i / (4 * np_))", f="floor((i % (4 * np_)) / (2 * np_))", q="i % (2 * np_)", pw_="(lw - 0.2) / 2 - 0.05", ph_="(spring - 0.16) / np_ - 0.06"), count="8 * np_", when="!has || k == 1", round=0.018, moves="leaf")]),
     prism("lt + 0.05", [[0.12, 0.02], [G.at(0, "-0.16")[0], 0.02]] + G.right("-0.16")[1:-2] + [[0.12, G.top(0.12, 2) + " - 0.22"]], [0, "spring", "zl"], "leaf", NEAR, count="style == 2 && form != 4 && ar > 0.6 ? 2 : 0", turn=[0, "i == 0 ? 180 : 0", 0], round=0.018, moves="leaf", grain="y"),
     box("ww * 0.72", "wh * 0.27", 0.04, ["wx", "wy + 0.1 + (wh - 0.2) * (i % 3) / 3", "zl + (i < 3 ? 1 : -1) * lt * 0.43"], "leaf", NEAR, count="has && style == 2 ? 6 : 0", round=0.014, moves="wicket"),
     # behind: rails, and the ring of each leaf in front
     box("lw - 0.1", "clamp(lw * 0.14, 0.12, 0.24)", 0.05, ["(k == 0 ? -1 : 1) * lw / 2", "0.1 + (spring - 0.4) * (i % 3) / 2", "zl - lt / 2 - 0.02"], "leaf", MID, let=dict(k="floor(i / 3)"), count="style == 2 ? 0 : 6", when="!has || k == 1 || i == 0", moves="leaf", hide="front"), box("ww - 0.14", 0.1, 0.04, ["wx", "wy + 0.12 + (wh - 0.5) * i", "zl - lt * 0.43 - 0.015"], "leaf", NEAR, count="has && style != 2 ? 2 : 0", moves="wicket", hide="front"),
     *[tube(0.011, [[f"0.085 * {num(math.cos(math.radians(a)))}", f"0.085 * {num(math.sin(math.radians(a)))}", 0] for a in range(0, 361, 36)], [x, y, "zl + lt / 2 + 0.03"], "iron", NEAR, moves=mv, **k) for x, y, mv, k in ((f"{side} * 0.2", "ry", "leaf", dict(count=2, when="i == 1 || !has")), ("wx + ww * 0.3", "wy + 0.9", "wicket", dict(when="has")))],
     *[spike(0.085, 0.045, x, y, "zl + lt / 2 - 0.004", 45, "iron", moves=mv, **k) for x, y, mv, k in ((f"{side} * 0.2", "ry + 0.085", "leaf", dict(count=2, when="i == 1 || !has")), ("wx + ww * 0.3", "wy + 0.985", "wicket", dict(when="has")))]],
    {**G.let, "hi": "max(h, ar + 1.95)", "spring": "hi - ar", "lt": "0.09", "zl": "-wall / 2 + 0.07", "lw": "ax0 - 0.012", "has": "door && w >= 2.2 ? 1 : 0", "ww": "clamp(lw * 0.62, 0.6, 0.85)", "wh": "min(1.85, spring - 0.3)", "wx": "-lw * 0.5", "wy": "0.16", **K.let, "nail": NAIL, "nb": "max(3, min(16, round(lw / 0.22)))", "cols_": "max(3, min(8, round((lw - 0.18) / (nail * 2.9))))", "rows_": "2 * clamp(round(spring / 0.62), 2, 6)", "nst": "clamp(round(spring / 1.0), 2, 6)", "ry": "style == 1 ? spring / nst * max(1, round(1.2 * nst / spring)) : min(1.25, spring * 0.5)", "np_": "clamp(round(spring / 0.75), 2, 8)", "nq": "max(3, round(spring / 0.42))"},
    cut=dict(w="w", h="hi"), clear=dict(front=1.5, back="w / 2"), over=0.35, loose=True,
    moving=[{**HUNG("ax0", "zl - lt / 2"), "each": 2}, dict(id="wicket", name=two("Porta pequena", "Wicket"), kind="hinge", axis=[0, 1, 0], each="has ? 1 : 0", at=["wx - ww / 2", 0, "zl - lt / 2"], open=88, seconds=0.9, on="leaf")], anchors=STAND(), facts=[fact("clear", "Vão livre", "Clear opening", "2 * ax0", "m"), fact("nails", "Cravos", "Nails", "style == 0 ? 2 * rows_ * cols_ : 0")])

# ------------------------------------------------------------------ the moon gate: a circle whose foot is cut by the floor
N = Head("a", "w", ("horseshoe",), form="0", rise="w - sink", n=24, limits=dict(horseshoe=(1.2, 1.9, 1.985)), legs=False)
R8 = "(aa / cos(22.5))"
eight = lambda d: [[f"({R8} + ({d}) * 1.0824) * {num(math.cos(math.radians(a)))}", f"({R8} + ({d}) * 1.0824) * {num(math.sin(math.radians(a)))}"] for a in [22.5 + 45 * k for k in range(8)]]
moon = recipe("door_moon", "Moon gate", M + "circles of 1.60 to 3 m across, their foot 5 to 25 cm under the floor so that one steps over a short sill; ring of grey brick or stone of 8 to 25 cm standing 2 to 6 cm out of both faces; also as an octagon",
    ["w + 2 * rim", "w - sink + rim", "wall + 0.12"],
    [W(2.3, 1.4, 5, "Diâmetro", "Diameter"), length("sink", "Quanto o piso corta o círculo", "How much the floor cuts off", 0.14, 0.04, 0.6), WALL(0.3), choice("shape", "Forma", "Shape", "moon", ("moon", "Lua cheia", "Full moon"), ("eight", "Octógono", "Octagon")), length("rim", "Largura do aro", "Width of the ring", 0.16, 0.06, 0.4), choice("trim", "Aro", "Ring", "smooth", ("smooth", "Pedra lisa", "Smooth stone"), ("brick", "Tijolos em leque", "Fanned bricks"), ("round_", "Bordão", "Rounded")), switch("leaves", "Duas folhas de madeira", "Two timber leaves", False), STONE("limestone_grey", "Aro e soleira", "Ring and sill"), TIMBER("lacquer_vermilion", "leaves"), FACE(), INNER("shape == 0")],
    [when_("shape == 0", [N.wall("w", "ar", "wall", 0, "face", NEAR, inside="inner"), N.wall("w", "ar", "wall", 0, "face", FROM_MID, every=4),
        N.band(-0.02, "trim == 0 ? rim : 0.03", "wall + (trim == 0 ? 0.08 : 0.02)", 0, 0, "stone", NEAR), N.band(-0.02, "rim", "wall + 0.08", 0, 0, "stone", [1, 1], every=2), N.band(-0.02, "rim", "wall + 0.08", 0, 0, "stone", FAR, every=4),
        *[N.sweep([["q_", 0], ["q_ * 0.87", f"{s} * q_ * 0.5"], ["q_ * 0.5", f"{s} * q_ * 0.87"], [0, f"{s} * q_"], ["-0.5 * q_", f"{s} * q_ * 0.87"], ["-0.87 * q_", f"{s} * q_ * 0.5"], ["-q_", 0]][::int(s)], 0, "stone", NEAR, "rim / 2 + 0.01", let=dict(q_="rim / 2"), z=f"{s} * (wall / 2 - 0.004)", when="trim == 2") for s in ("1", "-1")],
        when_("trim == 1", N.stones(0.0, "rim", "wall + 0.07", 0, 0, "stone", NEAR, each=1, joint=0.008)),
        N.half(-0.024, 0.05, 0.003, 0, 0, "leaf", ALL, count="leaves ? 2 : 0", moves="leaf", every=2, grain="y"), box(0.006, "ao + hc - 0.03 - yb", 0.056, ["x", "yb", 0], "ebonised", NEAR, let=dict(k="floor(i / 6)", x="(k == 0 ? -1 : 1) * aa * (i % 6 + 1) / 7", hc="sqrt(aa * aa - x * x) - 0.024", yb="max(0.012, ao - hc)"), count="leaves ? 12 : 0", moves="leaf", hide="left right top bottom"),
        box("aa * 0.62", 0.09, 0.078, ["(i < 2 ? -1 : 1) * aa * 0.36", "ao + (i % 2 == 0 ? -0.5 : 0.42) * aa", 0], "leaf", NEAR, count="leaves ? 4 : 0", round=0.005, moves="leaf")]),
     when_("shape == 1", [prism("wall", [["aa + 0.002", "0.4142 * aa"], ["aa + 0.002", "aa + 0.002"], ["0.4142 * aa", "aa + 0.002"]], [0, "ao", 0], "face", ALL, count=2, turn=[0, "i * 180", 0], joined=True), prism("wall", [["0.4142 * aa + aa - ao", "-ao"], ["aa + 0.002", "-ao"], ["aa + 0.002", "-0.4142 * aa"]], [0, "ao", 0], "face", ALL, count=2, turn=[0, "i * 180", 0], joined=True),
        prism("wall + 0.08", eight("rim"), [0, "ao", 0], "stone", ALL, holes=[eight(-0.02)], round="trim == 2 ? 0.03 : 0.006"), prism(0.05, [["0.003", "-ao + 0.012"], ["0.4142 * aa + aa - ao - 0.03", "-ao + 0.012"], ["aa - 0.026", "-0.4142 * aa"], ["aa - 0.026", "0.4142 * aa"], ["0.4142 * aa", "aa - 0.026"], ["0.003", "aa - 0.026"]], [0, "ao", 0], "leaf", ALL, count="leaves ? 2 : 0", turn=[0, "i == 0 ? 180 : 0", 0], moves="leaf", grain="y")]),
     lathe([[0.05, -0.008], [0.064, 0], [0.05, 0.008], [0.036, 0], [0.05, -0.008]], ["(i < 2 ? -1 : 1) * 0.12", "ao", "i % 2 == 0 ? 0.045 : -0.045"], "brass", NEAR, count="leaves ? 4 : 0", turn=[90, 0, 0], moves="leaf"),
     box("2 * ax0 + 0.07", 0.032, "wall + 0.1", [0, -0.012, 0], "stone", MID, round=0.004)],
    {**N.let}, cut=dict(w="w", h="ar"), below="sink + rim", fixed="y", over=0.2, loose=True, clear=dict(front=1, back=1), moving=[{**HUNG("aa - 0.03", 0, "88"), "each": "leaves ? 2 : 0"}], anchors=STAND(), facts=[fact("clear", "Passagem no piso", "Passage at the floor", "2 * ax0", "m")])

# ------------------------------------------------------------------ paper leaves in grooves
of_ = lambda per: dict(k=f"floor(i / ({per}))", j=f"i % ({per})", z="(k % 2 == 0 ? 1 : -1) * 0.0185", x="-w / 2 + jw + (k + 0.5) * (iw / nl) + (k % 2 == 0 ? 0.5 : -0.5) * lap")
paper = recipe("door_paper", "Sliding paper door", M + "leaves of 80 to 95 cm by 1.75 to 2.10 m and 28 to 32 mm thick on two grooves, bars of 6 to 9 mm every 15 to 30 cm, a board of 30 to 45 cm at the foot, lintel board of 9 to 12 cm, transom of 30 to 50 cm over it",
    ["w + 0.08", "h + 0.11", "wall + 0.06"],
    [W(1.8, 1.2, 7.2), H(2.0, 1.75, 3.2), WALL(0.12, 0.5), choice("style", "Folhas", "Leaves", "board", ("grid", "Papel e varetas", "Paper and bars"), ("board", "Tábua no pé", "Board at the foot"), ("view", "Vidro no pé", "Glass at the foot"), ("solid", "Papel cego", "Solid paper")), length("leaf_w", "Largura de cada folha", "Width of each leaf", 0.9, 0.6, 1.3, step=0.05), count("cols", "Varetas em pé", "Upright bars", 3, 1, 8, "style != 3"), count("rows", "Varetas deitadas", "Level bars", 6, 1, 14, "style != 3"), length("transom", "Altura da bandeira (0 = sem)", "Transom height (0 = none)", 0, 0, 0.8, step=0.05), stuff("wood", "Madeira", "Wood", "oak_natural", "wood paint"), stuff("paper", "Papel", "Paper", "paper_shoji", "paper fabric glass"), stuff("rim_", "Aro das folhas", "Rim of the leaves", "ebonised", "wood paint", "style == 3")],
    [box("jw", "h", "wall + 0.02", [f"{side} * (w - jw) / 2", 0, 0], "wood", ALL, count=2, round=0.002, hide="bottom", grain="y"), box("iw", 0.03, "wall + 0.02", [0, 0, 0], "wood", ALL, hide="left right bottom", grain="x"), box("iw", 0.045, "max(0.09, wall * 0.9)", [0, "dh", 0], "wood", ALL, hide="left right", grain="x", round=0.002), box("iw", 0.045, "wall + 0.02", [0, "h - 0.045", 0], "wood", ALL, hide="left right", grain="x", round=0.002, when="tr > 0"),
     box("w + 0.08", 0.1, 0.024, [0, "dh + 0.012", "(i == 0 ? 1 : -1) * (wall / 2 + 0.016)"], "wood", ALL, count=2, round=0.003, grain="x"), box(0.055, "h - dh - 0.11", 0.018, [f"{side} * (w / 2 - 0.0)", "dh + 0.112", "(i < 2 ? 1 : -1) * (wall / 2 + 0.015)"], "wood", MID, count="tr > 0 ? 4 : 0", grain="y"), box(0.055, "dh + 0.01", 0.018, [f"{side} * (w / 2 - 0.0)", 0, "(i < 2 ? 1 : -1) * (wall / 2 + 0.015)"], "wood", MID, count=4, grain="y", hide="bottom"),
     box("iw", 0.006, 0.014, [0, 0.0285, "(i == 0 ? 1 : -1) * 0.0185"], "ebonised", NEAR, count=2, hide="left right bottom"),
     # the leaves: frame, bars, paper behind the bars
     box("lw - 0.05", "lh - low - 0.05", 0.003, ["x", "0.034 + low", "z - 0.004"], "paper", ALL, let=of_(1), count="style == 3 ? 0 : nl", hide="left right top bottom", moves="leaf"), box("lw - 0.02", "lh - 0.02", 0.02, ["x", 0.044, "z"], "paper", ALL, let=of_(1), count="style == 3 ? nl : 0", moves="leaf", grain="y"),
     box(0.034, "lh", 0.028, ["x + (j == 0 ? -1 : 1) * (lw / 2 - 0.017)", 0.034, "z"], "wood", ALL, let=of_(2), count="style == 3 ? 0 : 2 * nl", round=0.002, hide="top bottom", moves="leaf", grain="y"), box("lw - 0.068", "j == 0 ? 0.055 : 0.04", 0.028, ["x", "j == 0 ? 0.034 : j == 1 ? 0.034 + lh - 0.04 : 0.034 + low - 0.03", "z"], "wood", ALL, let=of_(3), count="style == 3 ? 0 : 3 * nl", when="j < 2 || style > 0", round=0.002, hide="left right", moves="leaf", grain="x"),
     box(0.014, "lh", 0.028, ["x + (j == 0 ? -1 : 1) * (lw / 2 - 0.007)", 0.034, "z"], "rim_", ALL, let=of_(2), count="style == 3 ? 2 * nl : 0", round=0.003, moves="leaf", grain="y"), box("lw - 0.028", 0.014, 0.028, ["x", "0.034 + j * (lh - 0.014)", "z"], "rim_", ALL, let=of_(2), count="style == 3 ? 2 * nl : 0", hide="left right", moves="leaf", grain="x"),
     box(0.008, "lh - low - 0.05", 0.012, ["x - lw / 2 + 0.034 + (lw - 0.068) * (j + 1) / (cols + 1)", "0.034 + low", "z + 0.004"], "wood", MID, let=of_("cols"), count="style == 3 ? 0 : min(480, nl * cols)", hide="top bottom back", moves="leaf", grain="y"), box("lw - 0.068", 0.008, 0.011, ["x", "0.034 + low + (lh - low - 0.04) * (j + 1) / (rows + 1)", "z + 0.0042"], "wood", MID, let=of_("rows"), count="style == 3 ? 0 : min(480, nl * rows)", hide="left right back", moves="leaf", grain="x"),
     box("lw - 0.06", "low - 0.07", 0.009, ["x", 0.075, "z"], "wood", ALL, let=of_(1), count="style == 1 ? nl : 0", hide="left right top bottom", moves="leaf", grain="x"), box("lw - 0.06", "low - 0.07", 0.004, ["x", 0.075, "z"], "glass", ALL, let=of_(1), count="style == 2 ? nl : 0", hide="left right top bottom", moves="leaf"),
     cyl(0.027, "style == 3 ? 0.022 : 0.03", ["x + (k % 2 == 0 ? -1 : 1) * (lw / 2 - (style == 3 ? 0.07 : 0.017))", "0.92 - 0.012", "z"], "iron_black", NEAR, let=of_(1), count="style == 3 ? nl : 0", turn=[90, 0, 0], moves="leaf"), box(0.016, 0.07, 0.03, ["x + (k % 2 == 0 ? -1 : 1) * (lw / 2 - 0.017)", 0.9, "z"], "ebonised", NEAR, let=of_(1), count="style == 3 ? 0 : nl", moves="leaf"),
     # the light over the lintel
     box("iw", "tr", 0.004, [0, "dh + 0.045", -0.006], "paper", ALL, when="tr > 0", hide="left right top bottom"), box(0.009, "tr", 0.016, ["-iw / 2 + iw * (i + 1) / nt", "dh + 0.045", 0.004], "wood", MID, count="tr > 0 ? nt - 1 : 0", hide="top bottom", grain="y"), box("iw", 0.009, 0.015, [0, "dh + 0.045 + tr * (i + 1) / 3 - 0.0045", 0.0042], "wood", MID, count="tr > 0 ? 2 : 0", hide="left right", grain="x")],
    dict(jw="0.045", iw="w - 2 * jw", nl="2 * max(1, round(iw / (2 * leaf_w)))", lap="0.034", lw="iw / nl + lap", tr="transom > 0.1 ? min(transom, h - 1.75) : 0", dh="tr > 0.05 ? h - tr - 0.09 : h - 0.045", lh="dh - 0.03", low="style == 1 ? 0.4 : style == 2 ? min(0.7, lh * 0.36) : 0.05", nt="max(4, round(iw / 0.12))"),
    cut=dict(w="w", h="h"), clear=dict(front=0.6, back=0.6), over=0.06, loose=True,
    moving=[dict(id="leaf", name=two("Folhas", "Leaves"), kind="slide", axis=[1, 0, 0], each="nl", open="(floor(i / 2) % 2 == 0 ? (i % 2 == 1 ? -1 : 0) : (i % 2 == 0 ? 1 : 0)) * (lw - lap - 0.02)", seconds=0.9)], anchors=STAND(), facts=[fact("leaves", "Folhas", "Leaves", "nl"), fact("clear", "Vão livre", "Clear opening", "iw / 2", "m")])
paper["parts"] = [{**p, "when": f"({p.get('when', '1')}) && tr > 0.05" if p.get("when") == "tr > 0" else p["when"]} if "when" in p else p for p in paper["parts"]]

# ------------------------------------------------------------------ the round door: one disc of boards on long hinges
Q = Head("a", "w", ("horseshoe",), form="0", rise="w - sink", n=24, limits=dict(horseshoe=(1.2, 1.9, 1.985)), legs=False)
chord = "sqrt(max(0.0001, rl * rl - x * x))"
round_ = recipe("door_round", "Round door", M + "circles of 1.20 to 2.10 m, leaf of 5 to 8 cm of boards on ledges with a rim of bent wood, casing of 12 to 20 cm; the foot of the circle 3 to 12 cm under the floor",
    ["w + 2 * rim", "w - sink + rim", "wall + 0.3"],
    [W(1.75, 1.2, 3, "Diâmetro", "Diameter"), length("sink", "Quanto o piso corta o círculo", "How much the floor cuts off", 0.08, 0.03, 0.35), WALL(0.3), length("rim", "Largura do aro", "Width of the casing", 0.15, 0.06, 0.35), choice("style", "Folha", "Leaf", "boards", ("boards", "Tábuas em pé", "Upright boards"), ("rays", "Em raios", "Rays")), switch("glazed", "Olho de vidro", "Glazed eye", False), choice("hand", "Dobradiça", "Hinge side", "left", ("left", "À esquerda", "Left"), ("right", "À direita", "Right")), TIMBER("painted_jade", None, "Cor da folha", "Colour of the leaf"), stuff("frame", "Aro", "Casing", "oak_natural", "wood paint stone masonry"), IRON("iron_black"), FACE(), INNER()],
    [Q.wall("w", "ar", "wall", 0, "face", NEAR, inside="inner"), Q.wall("w", "ar", "wall", 0, "face", FROM_MID, every=4), Q.band(-0.035, 0.012, "wall + 0.03", 0, 0, "frame", NEAR), Q.band(-0.035, "rim", 0.05, 0, "wall / 2 + 0.025", "frame", NEAR), Q.band(-0.035, "rim", 0.05, 0, "wall / 2 + 0.025", "frame", [1, 1], every=2), Q.band(-0.08, -0.02, 0.03, 0, "zl + 0.052", "frame", NEAR), Q.band(0.0, "rim * 0.7", 0.03, 0, "-wall / 2 - 0.015", "frame", MID, every=2), Q.band(-0.035, "rim", "wall + 0.08", 0, 0.01, "frame", FAR, every=6),
     Q.sweep([[0.024, 0], [0.012, 0.02], [-0.012, 0.02], [-0.024, 0]], 0, "frame", NEAR, "rim - 0.03", z="wall / 2 + 0.049"), box("2 * ax0 + 0.03", 0.03, "wall + 0.06", [0, -0.01, 0], "frame", MID, hide="bottom"),
     when_("!glazed", [Q.fill(-0.045, 0.045, 0.026, "zl", "leaf", MID, every=2, moves="leaf", grain="y")]), prism(0.045, Q.line(-0.045, every=2), [0, 0.026, "zl"], "leaf", MID, holes=[circle("eye", 16, "0", "ao")], when="glazed", moves="leaf", grain="y"), Q.fill(-0.045, 0.05, 0.026, "zl", "leaf", FAR, every=6, moves="leaf", grain="y"),
     Q.band(-0.13, -0.045, 0.062, 0.026, "zl", "leaf", NEAR, moves="leaf"),
     box(0.006, "2 * hc - (cutl > 0 ? cutl : 0)", 0.048, ["x", "ao + 0.026 - hc + (cutl > 0 ? cutl : 0)", "zl"], "ebonised", NEAR, let=dict(rl="aa - 0.12", x="-rl + 2 * rl * (i + 1) / nb", hc=chord, cutl="hc - ao + 0.09"), count="style == 0 ? nb - 1 : 0", when="!glazed || abs(x) > eye + 0.03", hide="left right top bottom", moves="leaf"),
     box("rl - in_", 0.009, 0.048, ["cos(b) * (rl + in_) / 2", "ao + 0.026 + sin(b) * (rl + in_) / 2 - 0.0045", "zl"], "ebonised", NEAR, let=dict(b="i * 22.5 + 11.25", in_="glazed ? eye + 0.03 : 0.1", rl="abs(sin(b)) > 0.01 && sin(b) < 0 ? min(aa - 0.12, (ao - 0.08) / -sin(b)) : aa - 0.12"), count="style == 1 ? 16 : 0", turn=[0, 0, "b"], hide="left right top bottom", moves="leaf"),
     # behind: ledges and a brace; in front: straps from the hinge, a pull in the middle
     box("2 * hw_ - 0.03", 0.14, 0.03, [0, "ao + (i - 1) * aa * 0.52 - 0.07 + 0.026", "zl - 0.0365"], "leaf", MID, let=dict(hw_="sqrt(max(0.01, (aa - 0.13) * (aa - 0.13) - pow(aa * 0.52 * abs(i - 1) + 0.07, 2)))"), count=3, when="i != 1 || !glazed", moves="leaf", round=0.004),
     box("long_ + 0.1", 0.05, 0.008, ["hs * (-(xs_) + (long_ - 0.1) / 2)", "ao + (i == 0 ? -1 : 1) * aa * 0.45", "zl + 0.0345"], "iron", MID, let=dict(xs_="aa * 0.86", long_="aa * 1.05"), count=2, moves="leaf", round=0.002),
     part("tube", "iron", NEAR, ["hs * aa * 0.17", "ao + (floor(i / 2) == 0 ? -1 : 1) * aa * 0.45 + 0.025", "zl + 0.0345"], points=[[0.004, -0.016], [0.004, 0.016], [-0.004, 0.016], [-0.004, -0.016]], path=[[f"{num(math.sin(math.radians(a)) * f)} * 0.1 * aa * hs", f"{num(1 - math.cos(math.radians(a)) * f)} * 0.1 * aa * (i % 2 == 0 ? 1 : -1)", 0] for a, f in ((0, 1), (40, 1), (80, 1), (120, 0.97), (160, 0.92), (200, 0.84), (240, 0.73), (280, 0.6))], count=4, moves="leaf"),
     cyl(0.016, 0.14, ["-hs * (aa - 0.055)", "ao + (i == 0 ? -1 : 1) * aa * 0.45 - 0.045", "zl + 0.04"], "iron", NEAR, count=2),
     lathe([[0, 0], [0.05, 0], [0.05, 0.008], [0.018, 0.014], [0.018, 0.04], [0.05, 0.056], [0.052, 0.074], [0, 0.092]], ["glazed ? hs * (aa * 0.62) : 0", "ao + 0.026", "zl + 0.0225"], "brass", NEAR, turn=[90, 0, 0], moves="leaf"), lathe([[0, 0], [0.03, 0], [0.012, 0.012], [0.012, 0.03], [0.03, 0.04], [0, 0.058]], ["hs * aa * 0.72", "ao + 0.026", "zl - 0.0225"], "brass", NEAR, turn=[-90, 0, 0], moves="leaf"),
     when_("glazed", [cyl("eye + 0.004", 0.008, [0, "ao - 0.004", "zl"], "glass", ALL, turn=[90, 0, 0], moves="leaf"), prism(0.07, circle("eye + 0.045", 20), [0, "ao", "zl"], "frame", MID, holes=[circle("eye - 0.012", 16)], moves="leaf"), box("2 * eye", 0.02, 0.04, [0, "ao - 0.01", "zl"], "frame", NEAR, count=2, turn=[0, 0, "i * 90"], moves="leaf")])],
    {**Q.let, "zl": "wall / 2 - 0.1", "hs": "hand == 0 ? 1 : -1", "nb": "max(5, round((2 * aa - 0.24) / 0.15))", "eye": "clamp(aa * 0.2, 0.12, 0.3)"},
    cut=dict(w="w", h="ar"), below="sink + rim", fixed="y", over=0.2, loose=True, clear=dict(front=1, back="w"), moving=[dict(id="leaf", name=two("Porta", "Door"), kind="hinge", axis=[0, 1, 0], at=["-hs * (aa - 0.05)", 0, "zl - 0.0225"], open="hs * 88", seconds=1.2)],
    anchors=[*STAND(), anchor("handle", "hand", [0, "ao", "(i == 0 ? 1 : -1) * (wall / 2 + 0.05)"], "i == 0 ? 180 : 0", count=2)], facts=[fact("clear", "Passagem no piso", "Passage at the floor", "2 * ax0", "m")])

# ------------------------------------------------------------------ the mouth of a cave and what closes it
V = Head("a", "w - 0.5", ("elliptical",), form="0", rise="min((w - 0.5) * 0.36, h * 0.38)")
rough = lambda d, amp, salt, every=1: [[f"{x} + {amp} * (rand({salt} + {k}) - 0.5)" if x != "0" else f"{amp} * (rand({salt} + {k}) - 0.5)", f"{y} + {amp} * (rand({salt} + {k} + 40) - 0.5)"] for k, (x, y) in enumerate(V.line(d, 0, every))]
legs = lambda d, amp, salt: ([[f"{V.at(0, d)[0]} + {amp} * (rand({salt} + {k}) - 0.5)", f"-spring * {f}"] for k, f in ((90, 1), (91, 0.66), (92, 0.33))], [[f"-({V.at(0, d)[0]}) + {amp} * (rand({salt} + {k}) - 0.5)", f"-spring * {f}"] for k, f in ((93, 0.33), (94, 0.66), (95, 1))])
mouth = lambda d, amp, salt, every=1: legs(d, amp, salt)[0] + rough(d, amp, salt, every) + legs(d, amp, salt)[1]
DOOR_ = [["dw / 2", 0], ["dw / 2", "dh - 0.14"], ["dw * 0.27", "dh - 0.035"], [0, "dh"], ["-dw * 0.27", "dh - 0.035"], ["-dw / 2", "dh - 0.14"], ["-dw / 2", 0]]
bite = [[f"dx + {x}", f"{y} - spring" if y else "-spring"] for x, y in DOOR_]
square = lambda x, y, w_, h_: [[f"{x} - {w_}", f"{y} - {h_}"], [f"{x} + {w_}", f"{y} - {h_}"], [f"{x} + {w_}", f"{y} + {h_}"], [f"{x} - {w_}", f"{y} + {h_}"]]
front_ = lambda deep, z, m, lv, **k: prism(deep, legs(0.06, 0, 0)[0][:1] + V.line(0.06, 0) + legs(0.06, 0, 0)[1][-1:] + bite[::-1], [0, "spring", z], m, lv, joined=True, **k)
cave = recipe("door_cave", "Cave front", M + "mouths of 2 to 5 m by 2.20 to 4 m closed by a wall of 25 to 60 cm of cut stone with a door of 80 cm to 1.10 m by 1.90 to 2.10 m and a small barred window; fronts of boards; rolling stones of 1.20 to 1.80 m across and 30 to 50 cm thick",
    ["w + 0.9", "h + 0.45", "wall + 0.6"],
    [W(3.2, 2.2, 7), H(2.9, 2.5, 6), WALL(0.5), choice("shut", "Fechamento", "Closing", "wall_", ("wall_", "Parede de pedra", "Stone wall"), ("boards", "Tábuas", "Boards"), ("disc", "Pedra de rolar", "Rolling stone")), length("lip", "Quanto a rocha avança", "How far the rock stands out", 0.22, 0.08, 0.6), stuff("rock_", "Rocha", "Rock", "rock_ochre", "rock stone earth"), STONE("stone_ashlar", "Parede da frente", "Front wall", when="shut == 0"), TIMBER("painted_sage", "shut < 2", "Porta", "Door"), stuff("boards_", "Tábuas", "Boards", "weathered", "wood paint", "shut == 1"), FACE(), INNER()],
    [# the corners of the cut, and the rock round the mouth: outside a swollen lip, inside the bare cut
     *[prism(deep, [["w / 2 + 0.002", "-spring"], ["w / 2 + 0.002", "h - spring"], [0, "h - spring"]] + V.right(0.12)[::-1] + [["aa + 0.12", "-spring"]], [0, "spring", z], m, MID, count=2, turn=[0, "i * 180", 0], joined=True) for deep, z, m in (("wall - 0.02", 0.01, "face"), (0.02, "0.01 - wall / 2", "inner"))],
     prism("wall + lip - 0.02", mouth(0.36, 0.2, 7) + mouth(0, 0.12, 300)[::-1], [0, "spring", "lip / 2 + 0.01"], "rock_", NEAR, round=0.07), prism("wall + lip - 0.02", mouth(0.36, 0.2, 7, 2) + mouth(0, 0.12, 300, 2)[::-1], [0, "spring", "lip / 2 + 0.01"], "rock_", FROM_MID),
     prism("wall * 0.7 + lip", mouth(0.5, 0.26, 507, 2) + mouth(0.2, 0.1, 700, 2)[::-1], [0, "spring", "lip * 0.35 + wall * 0.15"], "rock_", NEAR, round=0.1),
     *[box(f"0.34 + 0.24 * rand({k} + 60)", f"0.24 + 0.3 * rand({k} + 70)", f"0.3 + 0.16 * rand({k} + 80)", [f"{s} * (aa + 0.26 + 0.12 * rand({k}))", -0.02, "wall / 2 + lip * 0.7"], "rock_", NEAR, turn=[f"8 * rand({k} + 3)", f"50 * rand({k} + 5)", f"9 * rand({k} + 9)"], round=0.06, taper=0.98) for k, s in ((1, 1), (2, -1))],
     # a wall of cut stone
     when_("shut == 0", [front_("wt", "zs", "stone", MID, holes=[square("wx", "wy - spring", "ws", "ws")], when="lit_"), front_("wt", "zs", "stone", MID, when="!lit_"),
         *[box(a, b, 0.05, [c, d_, "zs + wt / 2 + 0.01"], "limestone", MID, count=n, round=0.005, joined=True) for a, b, c, d_, n in ((0.13, "dh - 0.02", f"dx + {side} * (dw / 2 + 0.055)", 0, 2), ("dw + 0.36", 0.16, "dx", "dh - 0.03", 1))], prism(0.05, [["dw / 2 + 0.01", "dh - 0.16"], ["dw / 2 + 0.01", "dh"], ["-dw / 2 - 0.01", "dh"], ["-dw / 2 - 0.01", "dh - 0.16"], ["-dw / 2", "dh - 0.14"], ["-dw * 0.27", "dh - 0.035"], [0, "dh - 0.001"], ["dw * 0.27", "dh - 0.035"], ["dw / 2", "dh - 0.14"]], ["dx", 0, "zs + wt / 2 + 0.009"], "limestone", NEAR, count=0) if False else [],
         box("i < 2 ? 2 * ws + 0.2 : 0.09", "i < 2 ? 0.09 : 2 * ws", 0.05, ["wx + (i < 2 ? 0 : i == 2 ? -1 : 1) * (ws + 0.045)", "i == 0 ? wy - ws - 0.09 : i == 1 ? wy + ws : wy - ws", "zs + wt / 2 + 0.01"], "limestone", NEAR, count="lit_ ? 4 : 0", round=0.005), cyl(0.009, "2 * ws", ["wx + (i - 1) * ws * 0.6", "wy - ws", "zs + wt * 0.3"], "iron_black", NEAR, count="lit_ ? 3 : 0"), box("2 * ws", 0.02, 0.012, ["wx", "wy - 0.01", "zs + wt * 0.3"], "iron_black", NEAR, when="lit_"), box("2 * ws", "2 * ws", 0.006, ["wx", "wy - ws", "zs - wt * 0.2"], "glass_smoke", MID, when="lit_", hide="left right top bottom")]),
     # two leaves of a painted door
     when_("shut == 0", [prism(0.045, [["0.002", 0.012], ["dw / 2 - 0.004", 0.012], ["dw / 2 - 0.004", "dh - 0.146"], ["dw * 0.27", "dh - 0.042"], ["0.002", "dh - 0.006"]], ["dx", 0, "zd"], "leaf", ALL, count=2, turn=[0, "i == 0 ? 180 : 0", 0], moves="leaf", grain="y"),
         box("dw / 2 - 0.16", "(dh - 0.4) / 3 - 0.07", 0.063, ["dx + (i < 3 ? -1 : 1) * (dw / 4)", "0.1 + (dh - 0.36) * (i % 3) / 3", "zd"], "leaf", NEAR, count=6, round=0.009, moves="leaf"), box(0.03, "dh - 0.1", 0.02, ["dx + 0.004", 0.02, "zd + 0.03"], "leaf", NEAR, moves="leaf", count=2, when="i == 1"), box(0.02, 0.14, 0.09, ["dx + 0.05", 0.98, "zd"], "iron_black", NEAR, count=2, when="i == 1", moves="leaf")]),
     # a front of boards, the door among them
     when_("shut == 1", [box("(2 * aa + 0.1) / np - 0.006", "spring + top_ + 0.03 - yb", "0.035 + 0.012 * rand(i)", ["x", "yb", "zs"], "boards_", MID, let=dict(x="-aa - 0.05 + (2 * aa + 0.1) * (i + 0.5) / np", top_=V.top("min(abs(x) + 0.0, aa)"), yb="abs(x - dx) < dw / 2 ? dh + 0.03 : 0"), count="np", grain="y"), box("2 * aa + 0.06", "h - 0.45", 0.03, [0, 0, "zs - 0.04"], "boards_", FAR),
         box(0.12, "dh + 0.12", 0.12, [f"dx + {side} * (dw / 2 + 0.06)", 0, "zs"], "boards_", MID, count=2, round=0.005, grain="y"), box("2 * aa", 0.12, 0.13, [0, "dh", "zs"], "boards_", MID, round=0.005, grain="x"), box("i == 0 ? aa + dx - dw / 2 - 0.12 : aa - dx - dw / 2 - 0.12", 0.12, 0.05, ["i == 0 ? (-aa + dx - dw / 2 - 0.12) / 2 : (aa + dx + dw / 2 + 0.12) / 2", 0.5, "zs - 0.045"], "boards_", NEAR, count=2, grain="x"),
         box("dw / 5 - 0.005", "dh - 0.03", 0.035, ["dx - dw / 2 + dw * (i + 0.5) / 5", 0.015, "zs"], "leaf", MID, count=5, moves="wicket", grain="y"), box("dw - 0.06", 0.12, 0.03, ["dx", "0.25 + i * (dh - 0.6)", "zs - 0.032"], "leaf", NEAR, count=2, moves="wicket", grain="x"), box("dw * 0.7", 0.05, 0.008, ["dx - dw * 0.15", "0.28 + i * (dh - 0.6)", "zs + 0.021"], "iron_black", NEAR, count=2, moves="wicket"), box(0.03, 0.2, 0.05, ["dx + dw / 2 - 0.09", 0.95, "zs + 0.035"], "iron_black", NEAR, moves="wicket", round=0.008)]),
     # a wall of rock with a low passage, and the stone that rolls before it
     when_("shut == 2", [front_("wt", "zs", "rock_", MID), prism("rt", circle("rr", 26), ["rx", "rr + 0.02", "zr"], "rock_", MID, holes=[circle("rr * 0.14", 12)], round=0.03, moves="roll"), prism("rt", circle("rr", 12), ["rx", "rr + 0.02", "zr"], "rock_", FAR, moves="roll"), prism("rt + 0.03", circle("rr * 0.3", 16), ["rx", "rr + 0.02", "zr"], "rock_", NEAR, holes=[circle("rr * 0.15", 12)], round=0.012, moves="roll"),
         box("2 * rr + 1.1 * dw + 0.3", 0.12, 0.1, ["rx + dw * 0.55", 0, "zr + rt / 2 + 0.07"], "rock_", MID, round=0.025), box(0.24, "rr * 0.5", "rt + 0.14", ["rx - rr - 0.02", 0, "zr + 0.02"], "rock_", NEAR, round=0.03)])],
    {**V.let, "spring": "h - 0.12 - ar", "wt": "min(0.45, wall * 0.62)", "zs": "wall / 2 - 0.06 - wt / 2 - (shut == 2 ? 0.0 : 0)", "zd": "zs - wt / 2 + 0.06", "dw": "clamp(w * 0.3, 0.85, 1.15)", "dh": "shut == 2 ? min(1.75, h * 0.6) : min(2.05, h - 0.45)", "dx": "w > 2.7 && shut < 2 ? -aa * 0.24 : shut == 2 ? -aa * 0.2 : 0", "lit_": "w > 2.7 ? 1 : 0", "ws": "0.17", "wx": "(dx + dw / 2 + aa) / 2 + 0.02", "wy": "1.5", "np": "max(8, round((2 * aa + 0.1) / 0.17))", "rr": "dh * 0.5 + 0.07", "rt": "0.26", "zr": "zs + wt / 2 + rt / 2 + 0.02", "rx": "dx"},
    cut=dict(w="w", h="h"), clear=dict(front=1.2, back=1), over=1.2, loose=True,
    moving=[dict(id="leaf", name=two("Porta", "Door"), kind="hinge", axis=[0, 1, 0], each="shut == 0 ? 2 : 0", at=[f"dx + {side} * dw / 2", 0, "zd - 0.022"], open="(i == 0 ? 1 : -1) * 88", seconds=1), dict(id="wicket", name=two("Porta", "Door"), kind="hinge", axis=[0, 1, 0], each="shut == 1 ? 1 : 0", at=["dx - dw / 2", 0, "zs - 0.02"], open=88, seconds=1),
            dict(id="push", name=two("Pedra", "Stone"), kind="slide", axis=[1, 0, 0], each="shut == 2 ? 1 : 0", open="dw * 1.05", seconds=3), dict(id="roll", name=two("Giro da pedra", "Turn of the stone"), kind="hinge", axis=[0, 0, 1], each="shut == 2 ? 1 : 0", at=["rx", "rr + 0.02", 0], open="-dw * 1.05 / rr * 180 / pi", seconds=3, on="push", **{"with": "push"})],
    anchors=STAND(), facts=[fact("clear", "Vão da porta", "Door opening", "dw", "m")])

# ------------------------------------------------------------------ the doors of a hangar
def sheeted(k, n, mv, when):
    """Leaves of ribbed sheet on their frame. k: which one, from the copy `u`; n: how many; the one numbered dk has a door for people in it."""
    P = lambda per: dict(u=f"floor(i / ({per}))", q=f"i % ({per})", k=k, px="kind == 0 ? 0 : -iw / 2 + iw * (k + 0.5) / np", py="kind == 0 ? 0.03 + (1 - k) * ih / 2 : 0.05", zp="kind == 1 ? 0.03 - 0.2 * min(k, np - 1 - k) : 0.04")
    sheet_ = lambda x, y, w_, h_, count_, let, c: box(w_, h_, 0.045, [x, y, "zp"], "skin", MID, let=let, count=count_, moves=mv, when=c, grain="x", joined=True)
    return when_(when, [box("pw", "ph", 0.045, ["px", "py", "zp"], "skin", FAR, let=P(1), count=n, moves=mv, grain="x", joined=True),
        sheet_("px", "py", "pw", "ph - (k < gk ? gb : 0)", n, P(1), "k != dk"), sheet_("px", "py + ph - gt", "pw", "gt", f"gb > 0 ? {n} : 0", P(1), "k < gk"), box("pw - 0.1", "gb - gt", 0.012, ["px", "py + ph - gb", "zp"], "glass_smoke", MID, let=P(1), count=f"gb > 0 ? {n} : 0", when="k < gk", moves=mv, hide="left right top bottom"),
        sheet_("q == 0 ? (px - pw / 2 + dx - 0.47) / 2 : q == 1 ? (dx + 0.47 + px + pw / 2) / 2 : dx", "q == 2 ? py + 2.1 : py", "q == 0 ? max(0.01, dx - 0.47 - px + pw / 2) : q == 1 ? max(0.01, px + pw / 2 - dx - 0.47) : 0.94", "q == 2 ? max(0.01, ph - (k < gk ? gb : 0) - 2.1) : ph - (k < gk ? gb : 0)", f"dk >= 0 ? 3 * ({n}) : 0", P(3), "k == dk"),
        box("q < 2 ? pw : 0.09", "q < 2 ? 0.11 : ph - 0.22", "fdp", ["q < 2 ? px : px + (q == 2 ? -1 : 1) * (pw / 2 - 0.045)", "q == 0 ? py : q == 1 ? py + ph - 0.11 : py + 0.11", "zp - 0.022 - fdp / 2"], "steel_", MID, let=P(4), count=f"4 * ({n})", moves=mv),
        box(0.08, "ph - 0.22", "fdp * 0.9", ["px - pw / 2 + pw * (q + 1) / (nm + 1)", "py + 0.11", "zp - 0.022 - fdp * 0.45"], "steel_", MID, let=P("nm"), count=f"min(400, ({n}) * nm)", when="k != dk || abs(px - pw / 2 + pw * (q + 1) / (nm + 1) - dx) > 0.55", moves=mv, hide="top bottom"), box("pw - 0.18", 0.07, "fdp * 0.8", ["px", "py + ph * (q + 1) / (nr + 1) - 0.035", "zp - 0.022 - fdp * 0.4"], "steel_", MID, let=P("nr"), count=f"({n}) * nr", when="k != dk || py + ph * (q + 1) / (nr + 1) > 2.3", moves=mv, hide="left right"),
        box("k == dk ? dx - 0.52 - px + pw / 2 : pw", 0.2, 0.004, ["k == dk ? (px - pw / 2 + dx - 0.52) / 2 : px", "py + 0.03", "zp + 0.0246"], "safety_yellow", ALL, let=P(1), count=f"stripes ? {n} : 0", when="kind != 0 || k == 1", moves=mv),
        box("max(0.01, px + pw / 2 - dx - 0.52)", 0.2, 0.004, ["(px + pw / 2 + dx + 0.52) / 2", "py + 0.03", "zp + 0.0246"], "safety_yellow", MID, let=P(1), count=f"stripes && dk >= 0 ? {n} : 0", when="k == dk", moves=mv),
        prism(0.003, [[0, 0], [0.12, 0], [0.32, 0.2], [0.2, 0.2]], ["dx + 0.55 + 0.4 * q", "py + 0.03", "zp + 0.028"], "black", NEAR, let=P("ns"), count=f"stripes && dk >= 0 ? min(480, ({n}) * ns) : 0", when="k == dk && dx + 0.92 + 0.4 * q < px + pw / 2", moves=mv),
        prism(0.003, [[0, 0], [0.12, 0], [0.32, 0.2], [0.2, 0.2]], ["px - pw / 2 + 0.03 + 0.4 * q", "py + 0.03", "zp + 0.028"], "black", NEAR, let=P("ns"), count=f"stripes ? min(480, ({n}) * ns) : 0", when="(kind != 0 || k == 1) && 0.4 * q + 0.36 < (k == dk ? dx - 0.52 - px + pw / 2 : pw)", moves=mv)])


def for_people(mv, holder, when):
    return when_(when, [box(0.9, 2.04, 0.045, ["dx", 0.09, 0.03], "steel_", ALL, moves=mv), box("i < 2 ? 0.05 : 1.0", "i < 2 ? 2.13 : 0.05", 0.09, ["dx + (i == 0 ? -0.485 : i == 1 ? 0.485 : 0)", "i < 2 ? 0.05 : 2.14", 0.015], "steel_", MID, count=3, moves=holder), box(0.13, 0.022, 0.13, ["dx + 0.35", 1.05, 0.03], "steel_brushed", NEAR, moves=mv), box(0.4, 0.5, 0.055, ["dx", 1.4, 0.03], "glass_smoke", NEAR, moves=mv), box(0.92, 0.04, 0.09, ["dx", 0.05, 0.015], "safety_yellow", NEAR, moves=holder)])


zg = "-wall / 2 - (kind == 1 ? 0.1 * np : 0.15) - 0.2"
hang = recipe("door_industrial", "Hangar door", M + "openings of 9 to 30 m by 4 to 12 m; two panels that fold up on belts, leaves of 3 to 6 m on parallel floor rails, or concertina leaves of 1 to 1.50 m; ribbed sheet on a frame of steel tube of 80 to 200 mm, a door of 90 cm by 2.10 m for people",
    ["w + 0.7", "h + 0.75", "wall + 1.6"],
    [W(10, 4, 36), H(5, 3.2, 14), WALL(0.25, 0.6), choice("kind", "Como abre", "How it opens", "lift", ("lift", "Dobra para cima", "Folds upwards"), ("slide", "Folhas de correr", "Sliding leaves"), ("fold", "Sanfonada", "Concertina")), length("leaf_w", "Largura de cada folha", "Width of each leaf", 2.5, 1.2, 6, step=0.1, when="kind == 1"), switch("lights_", "Faixa de vidro", "Band of glass", True), switch("door", "Porta para pessoas", "Door for people", True, "kind == 1 || kind == 0 && h > 4.9"), switch("stripes", "Faixas de aviso", "Warning stripes", True), stuff("skin", "Chapa", "Sheet", "sheet_blue", "sheet metal paint wood"), stuff("steel_", "Estrutura", "Frame", "machine_grey", "metal paint")],
    [box(0.36, "h", "wall + 0.16", [f"{side} * (w / 2 - 0.01)", 0, 0], "steel_", ALL, count=2, hide="bottom"), box("w + 0.34", 0.3, "wall + 0.16", [0, "h - 0.05", 0], "steel_", ALL),
     box("w + 0.3", 0.12, 0.12, [0, "h + (i == 0 ? 0.0 : 0.55)", zg], "steel_", MID, count=2), box("sqrt(gs * gs + 0.2)", 0.07, 0.07, ["-w / 2 + gs * (i + 0.5)", "h + 0.3", zg], "steel_", NEAR, count="ng", turn=[0, 0, "(i % 2 == 0 ? 1 : -1) * atan2(0.43, gs)"], hide="left right"), box(0.14, 0.12, f"abs({zg}) - wall / 2 + 0.05", [f"{side} * (w / 2 + 0.04)", "h + (i < 2 ? 0 : 0.0)", f"({zg} - wall / 2) / 2"], "steel_", MID, count=2),
     sheeted("0", "1", "upper", "kind == 0"), sheeted("1", "1", "lower", "kind == 0"), sheeted("u", "np", "leaf", "kind == 1"), sheeted("u", "np / 2", "left", "kind == 2"), sheeted("np - 1 - u", "np / 2", "right", "kind == 2"),
     for_people("wicket", "lower", "dk >= 0 && kind == 0"), for_people("side_door", None, "dk >= 0 && kind == 1"),
     when_("kind == 0", [cyl(0.05, "w - 0.5", [0, "h - 0.1 - (w - 0.5) / 2", "-wall / 2 - 0.32"], "steel_brushed", MID, turn=[0, 0, 90], hide="top bottom"), cyl(0.13, 0.14, ["-w / 2 + w * (i + 0.5) / nbelt", "h - 0.17", "-wall / 2 - 0.32"], "steel_", NEAR, count="nbelt", turn=[0, 0, 90]), box(0.06, 0.2, "wall * 0.5 + 0.3", ["-w / 2 + w * (i + 0.5) / nbelt + 0.13", "h - 0.18", "-wall * 0.25 - 0.2"], "steel_", NEAR, count="nbelt"), box(0.5, 0.4, 0.4, ["-w / 2 + 0.6", "h - 0.3", "-wall / 2 - 0.34"], "safety_yellow", MID, round=0.03),
         *[box(0.09, y1, 0.008, ["-w / 2 + w * (i + 0.5) / nbelt", y0, -0.09], "safety_yellow", MID, count="nbelt", moves=mv, hide="left right top bottom") for y0, y1, mv in ((0.03, "ih / 2 - 0.02", "lower"), ("0.03 + ih / 2", "ih / 2 - 0.02", "upper"))]]),
     when_("kind == 1", [box("iw", 0.03, 0.05, [0, 0, "-0.042 - 0.2 * i"], "steel_brushed", MID, count="np / 2", hide="bottom left right"), box("iw", 0.12, 0.05, [0, "ih - 0.02", "0.055 - 0.2 * i"], "steel_", MID, count="np / 2 + 1", hide="left right"), cyl(0.05, 0.04, ["-iw / 2 + iw * (floor(i / 2) + 0.5) / np + (i % 2 == 0 ? -1 : 1) * (pw / 2 - 0.4)", 0.03, "-0.042 - 0.2 * min(floor(i / 2), np - 1 - floor(i / 2))"], "iron_black", NEAR, count="2 * np", turn=[90, 0, 0], moves="leaf")]),
     when_("kind == 2", [box("iw", 0.1, 0.12, [0, "ih - 0.0", 0.01], "steel_", MID, hide="left right"), box("iw", 0.025, 0.07, [0, 0, 0.01], "steel_brushed", MID, hide="bottom left right")])],
    dict(iw="w - 0.38", ih="h - 0.06", np="kind == 0 ? 2 : kind == 1 ? 2 * clamp(round(iw / (2 * leaf_w)), 1, 6) : 4 * clamp(round(iw / 5), 1, 6)", pw="kind == 0 ? iw - 0.04 : kind == 1 ? iw / np + 0.06 : iw / np - 0.012", ph="kind == 0 ? ih / 2 - 0.02 : ih - 0.07", fdp="kind == 2 ? 0.05 : 0.1", nm="kind == 0 ? max(1, round(iw / 1.6)) - 1 : kind == 1 ? max(0, round(iw / np / 1.5) - 1) : 0", nr="kind == 0 ? max(1, round(ih / 3) - 1) : max(1, round(ih / 1.6) - 1)", gb="lights_ ? (kind == 0 ? clamp(ih * 0.2, 0.6, 1.3) : min(1.5, ih * 0.26)) : 0", gt="gb * 0.35", gk="kind == 0 ? 1 : np",
         dk="door && kind == 0 && ph > 2.35 ? 1 : door && kind == 1 ? 0 : -1", dx="kind == 0 ? iw * 0.28 : -iw / 2 + iw / np * 0.55", ng="2 * max(2, round(w / 1.6))", gs="w / ng", nbelt="max(2, round(w / 3))", ns="floor(pw / 0.4)"),
    cut=dict(w="w", h="h"), clear=dict(front="kind == 0 ? h / 2 : 1", back=1.2), over=2.2, loose=True,
    moving=[dict(id="upper", name=two("Porta", "Door"), kind="hinge", axis=[1, 0, 0], each="kind == 0 ? 1 : 0", at=[0, "0.02 + ih", -0.09], open=-80, seconds=8), dict(id="lower", name=two("Folha de baixo", "Lower panel"), kind="hinge", axis=[1, 0, 0], each="kind == 0 ? 1 : 0", at=[0, "0.02 + ih / 2", -0.09], open=160, seconds=8, on="upper", **{"with": "upper"}),
            dict(id="leaf", name=two("Folhas", "Leaves"), kind="slide", axis=[1, 0, 0], each="kind == 1 ? np : 0", open="(i < np / 2 ? -i : np - 1 - i) * iw / np", seconds=6), *[dict(id=id_, name=two(a, b), kind="fold", axis=[0, 1, 0], each="kind == 2 ? np / 2 : 0", at=[f"{s} * (-iw / 2 + iw / np * i)", 0, 0.01], width=f"{s} * iw / np", open=f"{s} * 80", seconds=6) for id_, a, b, s in (("left", "Lado esquerdo", "Left side", "1"), ("right", "Lado direito", "Right side", "-1"))],
            dict(id="wicket", name=two("Porta para pessoas", "Door for people"), kind="hinge", axis=[0, 1, 0], each="dk >= 0 && kind == 0 ? 1 : 0", at=["dx - 0.45", 0, 0.007], open=85, seconds=0.9, on="lower"), dict(id="side_door", name=two("Porta para pessoas", "Door for people"), kind="hinge", axis=[0, 1, 0], each="dk >= 0 && kind == 1 ? 1 : 0", at=["dx - 0.45", 0, 0.052], open=-85, seconds=0.9)],
    anchors=STAND(), facts=[fact("leaves", "Folhas", "Leaves", "np"), fact("clear", "Vão com tudo aberto", "Opening with all open", "kind == 0 ? iw : kind == 1 ? iw - 2 * iw / np : iw * 0.8", "m")])

if __name__ == "__main__":
    save(carved, iwan, monumental, moon, paper, round_, cave, hang)
