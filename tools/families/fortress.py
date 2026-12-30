"""build.fortress: the pieces a castle or a fort is built of, never the building: a grid and a drawbridge for any gate, a palisade, a ditch and a bank of earth along any line, turrets for the corners of any wall.
Drawn from the photographs in sheets/work/refs/<id>/. Usage: python3 tools/make.py fortress.py --only id --ways"""
from castle_kit import *

WOOD = lambda d="planks_brown", pt="Madeira", en="Timber", when=None: stuff("wood", pt, en, d, "wood", when)


# ------------------------------------------------------------------ gates: what closes an opening in a thick wall
def stone_gate():
    """The stone round a gate that stands in any wall: jambs, an arch or a flat head, on both faces of the wall."""
    side, out = "(i == 0 ? -1 : 1)", []
    for yaw, zf in ((0, "wall / 2"), (180, "wall / 2")):
        dp = "max(0.1, wall / 2 - 0.10)"
        out += [when_("head == 0", [gate_arch("w / 2 - 0.12", "h - w / 2", zf, dp, "w - 0.02", "h", yaw, stones=11, ring_=0.44)[1:], stone_(lambda m_, lv, **q: arch_ring("(w / 2 - 0.12)", "h - w / 2", 0.13, dp, on_face("0", 0, f"{zf} - {dp} / 2 - 0.02", yaw), m_, lv, foot=False, n=12, turn=[0, yaw, 0], **q), s=S(), levels=ALL)]),
                when_("head == 1", [stone_(lambda m_, lv, **q: box("0.12", "h", "max(0.1, wall / 2 - 0.10)", on_face(f"{side} * (w / 2 - 0.06)", 0, f"{zf} - max(0.1, wall / 2 - 0.10) / 2 - 0.02", yaw), m_, lv, turn=[0, yaw, 0], count=2, **q), s=Q()), stone_(lambda m_, lv, **q: box("w - 0.2", 0.12, "max(0.1, wall / 2 - 0.10)", on_face("0", "h - 0.12", f"{zf} - max(0.1, wall / 2 - 0.10) / 2 - 0.02", yaw), m_, lv, turn=[0, yaw, 0], **q), s=Q()),
                                    stone_(lambda m_, lv, **q: box("lg", "h / 6 - 0.012", 0.2, on_face("sd * (w / 2 - 0.12 + lg / 2)", "floor(i / 2) * h / 6", f"{zf} - 0.06", yaw), m_, lv, turn=[0, yaw, 0], let=dict(sd="i % 2 == 0 ? -1 : 1", lg="(floor(i / 2) % 2 == 0 ? 0.62 : 0.38) + 0.06 * rand(i)"), count=12, **q), s=Q(), levels=MID),
                                    stone_(lambda m_, lv, **q: prism(0.2, [["-lw / 2 + (e == 0 ? 0 : 0.05)", 0], ["lw / 2 - (e == 4 ? 0 : 0.05)", 0], ["lw / 2 + (e == 4 ? 0 : 0.05)", 0.44], ["-lw / 2 - (e == 0 ? 0 : 0.05)", 0.44]], on_face("(e - 2) * (lw + 0.008)", "h - 0.12", f"{zf} - 0.06", yaw), m_, lv, turn=[0, yaw, 0], let=dict(e="i", lw="(w + 0.9) / 5"), count=5, **q), s=Q(), levels=MID)])]
    return out


def portcullis_parts():
    z, iron, oak = "0", "style == 0", "style == 1"
    cw, dy = "(w - 0.02) / nx", "(gh - 0.42) / ny"
    X, Y = f"-w / 2 + 0.01 + (i + 0.5) * {cw}", f"0.36 + i * {dy}"
    m = dict(moves="grid")
    shoe = [[-0.045, 0.02], ["0", -0.16], [0.045, 0.02]]
    cross_ = dict(cx=f"-w / 2 + 0.01 + (i % nx + 0.5) * {cw}", cy=f"0.36 + floor(i / nx) * {dy}")
    out = [when_(iron, [box(0.062, "gh - 0.02", 0.014, [X, 0, "-0.012"], "iron", ALL, count="nx", hide="top bottom", **m), box("w - 0.02", 0.062, 0.014, [0, f"{Y} - 0.031", "0.003"], "iron", ALL, count="ny + 1", hide="left right", **m),
                         prism(0.02, [[-0.031, 0.05], [-0.045, 0.0], ["0", -0.17], [0.045, 0.0], [0.031, 0.05]], [X, 0.17, "-0.012"], "iron", MID, count="nx", **m), cyl(0.022, 0.016, ["cx", "cy", "0.008"], "iron", NEAR, let=cross_, count="nx * (ny + 1)", top=0.012, turn=[90, 0, 0], **m)]),
           when_(oak, [box(0.15, "gh - 0.02", 0.075, [X, 0.16, "-0.036"], "wood", ALL, count="nx", grain="y", round=0.008, hide="top", **m), box("w - 0.02", 0.15, 0.075, [0, f"{Y} - 0.075", "0.038"], "wood", ALL, count="ny + 1", grain="x", round=0.008, hide="left right", **m),
                        skin([[0, -0.20, 0], [0, 0.02, 0], [0, 0.12, 0]], [[0.004, 0.004], [0.088, 0.05], [0.082, 0.045]], [X, 0.17, "-0.036"], "iron", MID, square=1, around=8, steps=1, count="nx", **m), box(0.034, 0.034, 0.02, ["cx + (e - 0.5) * 0.07", "cy + (0.5 - e) * 0.07 - 0.017", "0.084"], "iron", NEAR, let={**{k: v.replace("i ", "floor(i / 2) ") for k, v in cross_.items()}, "e": "i % 2"}, count="2 * nx * (ny + 1)", taper=0.5, hide="back", **m)])]
    side = "(i == 0 ? -1 : 1)"
    return out + stone_gate() + [box(0.13, "h - 0.02", 0.19, [f"{side} * (w / 2 - 0.062)", 0, 0.012], "ebonised", NEAR, count=2, hide="top bottom left right"), stone_(lambda m_, lv, **q: box("w - 0.02", 0.03, "wall - 0.04", [0, -0.004, 0], m_, lv, **q), s=Q("_dark"))]


portcullis = recipe("portcullis", "Portcullis", M + "openings of 1.80 to 4 m by 2.50 to 5 m, iron bars of 5 to 8 cm by 1 to 2 cm or oak beams of 12 to 18 cm, squares of 20 to 45 cm, pointed shoes of 15 to 30 cm, grooves of 15 to 25 cm in the jambs", ["w + 0.9", "h + 0.36", "wall + 0.1"],
    [length("w", "Largura do vão", "Opening width", 2.8, 1.4, 4.2, "x"), length("h", "Altura do vão", "Opening height", 3.7, 2.65, 6, "y"), {**length("wall", "Espessura da parede", "Wall thickness", 0.9, 0.35, 3, step=0.05), "from": "host"}, choice("style", "Grade", "Grid", "iron", ("iron", "Barras de ferro", "Iron bars"), ("oak", "Vigas de carvalho", "Oak beams")),
     choice("head", "Verga", "Head", "arch", ("arch", "Em arco", "Arch"), ("flat", "Reta", "Flat")), length("gap", "Vão entre barras", "Gap between the bars", 0.32, 0.27, 0.55, step=0.01), WALL("gold"), stuff("iron", "Ferro", "Iron", "iron_wrought", "metal rust"), WOOD(when="style == 1")],
    portcullis_parts(), dict(gh="h + 0.12", nx="max(3, round(w / (gap + (style == 0 ? 0.06 : 0.15))))", ny="max(3, round((gh - 0.42) / (gap + (style == 0 ? 0.06 : 0.15))))"), cut=dict(w="w", h="h", rise="head == 0 ? w / 2 : 0"), clear=dict(front=0.4), over=0.5, loose=True,
    moving=[dict(id="grid", name=two("Grade", "Portcullis"), kind="slide", axis=[0, 1, 0], at=[0, 0, 0], open="h - 0.25", seconds=6, say=dict(pt=["Subir", "Descer"], en=["Raise", "Lower"]))],
    anchors=[anchor("gate", "stand", [0, 0, "wall / 2 + 0.6"], 180)], facts=[fact("bars", "Barras", "Bars", "nx + ny + 1")])

save(portcullis)


# ------------------------------------------------------------------ drawbridge
def drawbridge_parts():
    """A deck that turns at the foot of the gate, two beams over it that turn with it, chains between them. The beams' axle lies on two stone corbels, so that it serves in any wall."""
    m, b = dict(moves="deck"), dict(moves="beams")
    sd, n, xb = "(i == 0 ? -1 : 1)", "max(4, round(long_ / 0.24))", "(dw / 2 - 0.12)"
    out = [box("dw - 0.04", 0.07, f"long_ / {n} - 0.008", [0, "yd - 0.07", f"zh + (i + 0.5) * long_ / {n}"], "wood", MID, count=n, grain="x", **m), box("dw - 0.04", 0.07, "long_", [0, "yd - 0.07", "zh + long_ / 2"], "wood", FAR, grain="x", **m), box(0.17, 0.2, "long_ - 0.05", ["(i / 4 - 0.5) * (dw - 0.3)", "yd - 0.27", "zh + long_ / 2"], "wood", MID, count=5, grain="z", **m),
           box("dw", 0.16, 0.12, [0, "yd - 0.23", "zh + long_ - 0.06"], "wood", ALL, grain="x", **m), box(0.09, 0.012, "long_ - 0.2", [f"{sd} * {xb}", "yd", "zh + long_ / 2"], "iron", MID, count=2, **m), tube(0.02, [[0, -0.02, 0], [0, 0.09, 0], [0, 0.09, 0.12], [0, -0.02, 0.12]], [f"{sd} * {xb}", "yd", "zh + long_ - 0.2"], "iron", NEAR, bend=0.03, count=2, **m),
           cyl(0.06, "dw + 0.1", [0, "yd - 0.12 - (dw + 0.1) / 2", "zh"], "iron", MID, turn=[0, 0, -90]),
           prism(0.24, [["-0.34", -0.15], ["long_ + 0.12", -0.10], ["long_ + 0.12", 0.10], ["-0.34", 0.15]], [f"{sd} * {xb}", "yb", "zh"], "wood", ALL, count=2, turn=[0, -90, 0], grain="x", round=0.012, **b),
           box(0.255, 0.235, 0.06, [f"(i % 2 == 0 ? -1 : 1) * {xb}", "yb - 0.1175", "zh + 0.35 + floor(i / 2) * (long_ - 0.45) / 2"], "iron", NEAR, count=6, **b)]
    links = flat_list(chain(f"(i % 2 == 0 ? -1 : 1) * {xb}", "yd + 0.07", "yb - 0.11", "zh + long_ - 0.14", 2, moves="chains", levels=NEAR))
    out += [{**p, "at": [p["at"][0].replace("i % 2 == 0", "i == 0") if p["levels"] != NEAR else p["at"][0], *p["at"][1:]], "material": "iron"} for p in links]
    # the axle on its two corbels, and the sill the deck turns against
    corbel_ = [["-0.3", 0], ["0", 0], ["0.22", "0.10"], ["0.30", "0.24"], ["0.52", "0.30"], ["0.66", "0.42"], ["0.70", "0.56"], ["0.70", "0.72"], ["-0.3", "0.72"]]
    out += [cyl(0.075, "dw + 0.62", [0, "yb - (dw + 0.62) / 2", "zh"], "iron", ALL, turn=[0, 0, -90]), stone_(lambda m_, lv, **q: prism(0.34, corbel_, [f"{sd} * (dw / 2 + 0.24)", "yb - 0.80", "wall / 2"], m_, lv, count=2, turn=[0, -90, 0], round=0.012, **q), s=Q("_dark"), levels=ALL), stone_(lambda m_, lv, **q: box(0.30, 0.16, 0.10, [f"{sd} * (dw / 2 + 0.24)", "yb - 0.08", f"zh + (i < 1 ? 0.13 : 0.13)"], m_, lv, count=2, **q), s=Q("_dark"), levels=NEAR),
            stone_(lambda m_, lv, **q: box("dw + 0.5", 0.34, "zh - wall / 2 - 0.02 + 0.2", [0, "yd - 0.34", "(wall / 2 - 0.2 + zh - 0.02) / 2"], m_, lv, round=0.02, grain="x", **q), s=Q("_dark"), levels=ALL)]
    return stone_gate() + flat_list(out)


ARC = [f"{math.sin(math.radians(a)):.4f}" for a in range(0, 81, 8)], [f"{math.cos(math.radians(a)):.4f}" for a in range(0, 81, 8)]
drawbridge = recipe("drawbridge", "Drawbridge", M + "deck of 2.40 to 4 m by 3 to 6 m of oak planks 6 to 8 cm thick, beams of 25 to 30 cm as long as the deck over a gate of 2 to 3.50 m by 2.80 to 4.50 m", ["w + 1.7", "h + 1.6", "2 * (zh + long_ + 0.1)"],
    [length("w", "Largura do vão", "Opening width", 2.6, 1.6, 4, "x"), length("h", "Altura do vão", "Opening height", 3.4, 2.6, 5, "y"), {**length("wall", "Espessura da parede", "Wall thickness", 0.9, 0.35, 3, step=0.05), "from": "host"}, length("long_", "Comprimento da ponte", "Length of the bridge", 4.2, 2.6, 6, step=0.05), choice("head", "Verga", "Head", "arch", ("arch", "Em arco", "Arch"), ("flat", "Reta", "Flat")), WALL("gold"), WOOD("planks_brown"), stuff("iron", "Ferro", "Iron", "iron_wrought", "metal rust")],
    drawbridge_parts(), dict(dw="w + 0.3", zh="wall / 2 + 0.5", yb="h + 1.25", yd="0.03"), cut=dict(w="w", h="h", rise="head == 0 ? w / 2 : 0"), clear=dict(front="long_"), below=0.32, over="long_ + 1", loose=True, place="opening",
    moving=[dict(id="deck", name=two("Ponte", "Bridge"), kind="hinge", axis=[-1, 0, 0], at=[0, "yd - 0.1", "zh"], open=80, seconds=8, say=dict(pt=["Levantar", "Baixar"], en=["Raise", "Lower"])), {"id": "beams", "with": "deck", "name": two("Vigas", "Beams"), "kind": "hinge", "axis": [-1, 0, 0], "at": [0, "yb", "zh"], "open": 80, "seconds": 8},
            {"id": "chains", "with": "deck", "name": two("Correntes", "Chains"), "kind": "track", "level": True, "axis": [-1, 0, 0], "at": [0, 0, 0], "path": [[0, f"(long_ - 0.14) * {a}", f"zh + (long_ - 0.14) * {b}"] for a, b in zip(*ARC)], "start": 0, "span": 0, "open": f"(long_ - 0.14) * {math.radians(80):.4f}", "seconds": 8}],
    anchors=[anchor("bridge", "stand", [0, "yd", "zh + long_ / 2"], 180), anchor("gate", "stand", [0, 0, "0 - wall / 2 - 0.6"], 0)], facts=[fact("deck", "Tabuleiro", "Deck", "dw * long_", "m2")])

save(drawbridge)


# ------------------------------------------------------------------ palisade: a run of split trunks, a walk behind them, a gate
STAKES = ["trunk_grey", "planks_grey", "trunk_grey", "planks_grey"]


def stakes(count, x, let=None, when=None, z="0.0"):
    """Trunks split in two, sharpened with the axe: none stands quite upright, none is as high as its neighbour. Their rings: foot, middle, shoulder, one cut, the point."""
    L = dict(let or {}, r_="i * 7.3 + 1", wd="sw * (0.94 + 0.16 * rand(r_))", hh="h - 0.42 * rand(r_ + 1)", cut_="0.34 + 0.2 * rand(r_ + 2)", lx="0.13 * (rand(r_ + 3) - 0.5)", lz="0.05 * (rand(r_ + 4) - 0.5)", tx="0.3 * wd * (rand(r_ + 5) - 0.5)", th="0.74 + 0.2 * rand(r_ + 6)")
    pick = "rand(r_ + 7) < 0.62 ? 0 : 1"
    k = dict(let=L, count=count, turn=[0, "(rand(r_ + 8) < 0.5 ? 0 : 180) + 16 * (rand(r_ + 9) - 0.5)", 0], pick=pick, **(dict(when=when) if when else {}))
    path = [[0, 0, 0], ["0.4 * lx + 0.012 * (rand(r_ + 10) - 0.5)", "0.45 * hh", "0.4 * lz"], ["lx", "hh - cut_", "lz"], ["lx + 0.45 * tx", "hh - 0.42 * cut_", "lz"], ["lx + tx", "hh", "lz - 0.02"]]
    ring = [["wd / 2 * 1.04", "wd / 2 * th * 1.03"], ["wd / 2 * (0.95 + 0.07 * rand(r_ + 11))", "wd / 2 * th"], ["wd / 2", "wd / 2 * th * 0.97"], ["wd * 0.27", "wd * 0.24 * th"], ["0.012", "0.010"]]
    return [skin(path, ring, [x, 0, z], STAKES[:2], NEAR, around=9, steps=1, grain="y", **k), skin([path[0], path[2], path[4]], [ring[0], ring[2], ring[4]], [x, 0, z], STAKES[:2], [1, 1], around=6, steps=1, grain="y", **k), skin([path[0], path[2], path[4]], [ring[0], ring[2], ring[4]], [x, 0, z], STAKES[:2], FAR, around=4, steps=1, square=0.2, grain="y", **k)]


def palisade_parts():
    out = [stakes("ns_", "x_", let=dict(x_="-len / 2 + (i + 0.5) * len / ns_"), when="!gated || abs(x_) > gw / 2 + 0.17")]
    side = dict(sd="i % 2 == 0 ? -1 : 1", ln="gated ? len / 2 - gw / 2 : len / 2")
    rails = lambda y, lv: box("ln", 0.17, 0.075, ["sd * (len / 2 - ln / 2)", y, "-sw * 0.5 - 0.02"], "planks", lv, let=side, count=2, grain="x", round=0.008)
    out += [rails("0.30 * h", MID), rails("0.72 * h", MID), cyl(0.014, 0.05, ["-len / 2 + (floor(i / 2) + 0.5) * len / ns_", "(i % 2 == 0 ? 0.30 : 0.72) * h + 0.085", "-sw * 0.5 - 0.09"], "iron_wrought", NEAR, count="2 * ns_", turn=[90, 0, 0], when="!gated || abs(-len / 2 + (floor(i / 2) + 0.5) * len / ns_) > gw / 2 + 0.17")]
    # the walk: posts, beams, a deck of split boards; whoever stands on it sees over the points
    np_, zb = "max(2, round(len / 2.2))", "(-sw * 0.5 - 0.08)"
    px = f"-len / 2 + (i + 0.5) * len / {np_}"
    out += when_("walk", [cyl(0.10, "wy - 0.2", [px, 0, f"{zb} - ww + 0.12"], "trunk_grey", ALL, count=np_, top=0.09, grain="y"), box(0.13, 0.16, "ww + 0.05", [px, "wy - 0.22", f"{zb} - ww / 2"], "planks", MID, count=np_, grain="z", round=0.01), bar(0.045, [[0, "wy - 0.95", 0], [0, "wy - 0.20", 0.62]], [px, 0, f"{zb} - ww + 0.14"], "planks", MID, count=np_),
                          box("len / nb - 0.012", 0.05, "ww + 0.08 * (rand(i) - 0.5)", ["-len / 2 + (i + 0.5) * len / nb", "wy - 0.06 + 0.006 * rand(i + 3)", f"{zb} - ww / 2"], "planks", NEAR, count="nb", grain="z"), box("len", 0.05, "ww", [0, "wy - 0.06", f"{zb} - ww / 2"], "planks", [1, 2], grain="z")])
    # the gate between two heavy posts under a beam
    ps, gh = "(i == 0 ? -1 : 1)", "(h - 0.12)"
    out += when_("gated", [skin([[0, 0, 0], [0, "0.5 * h", 0], [0, "h + 0.42", 0], [0, "h + 0.60", 0]], [[0.17, 0.17], [0.16, 0.165], [0.155, 0.155], [0.02, 0.02]], [f"{ps} * (gw / 2 + 0.02)", 0, 0], "trunk_grey", ALL, around=10, steps=1, count=2, grain="y"),
                           box("gw + 0.9", 0.2, 0.2, [0, "h + 0.10", -0.2], "planks", ALL, grain="x", round=0.02)])
    for sgn, mv in ((-1, "leaf_a"), (1, "leaf_b")):
        X = lambda f, s=sgn: f"{s} * (gw / 2 - 0.17) + {-s} * ({f})"
        lw = "(gw / 2 - 0.19)"
        m = dict(moves=mv, when="gated")
        out += [box(f"{lw} / 5 - 0.008", f"{gh} - 0.05 - 0.10 * rand(i + {3 + sgn})", "0.055", [X(f"(i + 0.5) * {lw} / 5"), 0.07, 0], "planks", MID, count=5, grain="y", round=0.006, **m), box(lw, f"{gh} - 0.12", 0.05, [X(f"{lw} / 2"), 0.07, 0], "planks", FAR, grain="y", **m),
                box(f"{lw} - 0.03", 0.15, 0.06, [X(f"{lw} / 2"), f"(i == 0 ? 0.16 : 0.74) * {gh}", -0.055], "planks", MID, count=2, grain="x", **m), prism(0.05, [[X("0.05"), f"0.16 * {gh} + 0.15"], [X("0.22"), f"0.16 * {gh} + 0.15"], [X(f"{lw} - 0.05"), f"0.74 * {gh}"], [X(f"{lw} - 0.22"), f"0.74 * {gh}"]][::-sgn], [0, 0, -0.055], "planks", MID, grain="x", **m),
                box(f"0.8 * {lw}", 0.05, 0.012, [X(f"0.4 * {lw} - 0.03"), f"(i == 0 ? 0.16 : 0.74) * {gh} + 0.05", 0.033], "iron_wrought", MID, count=2, **m), cyl(0.025, 0.14, [X("-0.03"), f"(i == 0 ? 0.16 : 0.74) * {gh} + 0.005", 0.02], "iron_wrought", NEAR, count=2, **m)]
    out.append(box("gw - 0.5", 0.12, 0.1, [0, "0.45 * h", -0.14], "planks", MID, grain="x", round=0.01, when="gated", moves="bolt"))
    out.append(part("tube", "iron_wrought", NEAR, [f"{ps} * 0.3 * gw", "0.45 * h", -0.03], radius=0.012, path=[[0, 0.16, 0.0], [0, 0.16, -0.06], [0, -0.02, -0.06], [0, -0.02, -0.19], [0, 0.1, -0.19]], count=2, when="gated", let=dict(i_="i"), moves="bolt"))
    out += rank("len * 9 * weeds", dict(x_="(rand(i * 3 + 1) - 0.5) * len", o_="(rand(i * 9 + 4) < 0.35 ? -1 : 1) * (sw * 0.5 + 0.08 + 0.22 * rand(i * 5))"), ["x_", "-0.03", "o_"], 0.42, 0.22, 0.2, when="!gated || abs(x_) > gw / 2 + 0.3", wide=0.46)
    return out


palisade = recipe("palisade", "Palisade", M + "trunks of 18 to 35 cm split in two and sharpened, 2.50 to 4 m high above the ground, set close together; walk of 80 cm to 1.20 m about 1.30 m below the points; gate of 2.40 to 3.50 m", ["len", "h", "walk ? 2 * (ww + sw * 0.5 + 0.16) : sw + 0.34"],
    [H_(3, 1.6, 4.5), length("sw", "Largura dos troncos", "Width of the trunks", 0.27, 0.16, 0.4, step=0.01), switch("walk", "Passadiço atrás", "Walk behind", False), length("ww", "Largura do passadiço", "Width of the walk", 1, 0.7, 1.6, step=0.05, when="walk"), switch("gate", "Portão", "Gate", False), length("gw_", "Largura do portão", "Width of the gate", 2.8, 2, 3.6, step=0.1, when="gate"),
     ratio("weeds", "Mato no pé", "Weeds at the foot", 0.5), stuff("planks", "Tábuas", "Boards", "planks_grey", "wood")],
    palisade_parts(), dict(ns_="max(1, round(len / (sw * 0.97)))", nb="max(2, round(len / 0.24))", wy="max(0.5, h - 1.3)", gw="min(gw_, len - 0.9)", gated="gate && len > 2.9"), over=0.62, loose=True,
    corner=[skin([[0, 0, 0], [0, "0.5 * h", 0], [0, "h - 0.52", 0], [0.02, "h - 0.12", 0]], [["sw * 0.53", "sw * 0.53"], ["sw * 0.52", "sw * 0.52"], ["sw * 0.5", "sw * 0.5"], [0.015, 0.015]], [0, 0, 0], "trunk_grey", ALL, around=9, steps=1, grain="y")],
    end=[skin([[0, 0, 0], [0, "0.5 * h", 0], [0, "h - 0.52", 0], [0.02, "h - 0.12", 0]], [["sw * 0.53", "sw * 0.53"], ["sw * 0.52", "sw * 0.52"], ["sw * 0.5", "sw * 0.5"], [0.015, 0.015]], ["-sw * 0.3", 0, 0], "trunk_grey", ALL, around=9, steps=1, grain="y")],
    moving=[dict(id="bolt", name=two("Tranca", "Bar"), kind="slide", axis=[0, 1, 0], at=[0, 0, 0], open=0.16, seconds=0.8, when="gated"), dict(id="leaf_a", name=two("Portão", "Gate"), kind="hinge", axis=[0, 1, 0], at=["-gw / 2 + 0.14", 0, 0], open=95, seconds=2.4, when="gated"), {"id": "leaf_b", "with": "leaf_a", "name": two("Portão", "Gate"), "kind": "hinge", "axis": [0, 1, 0], "at": ["gw / 2 - 0.14", 0, 0], "open": -95, "seconds": 2.4, "when": "gated"}],
    facts=[fact("trunks", "Troncos no trecho", "Trunks in the run", "ns_")])

save(palisade)


# ------------------------------------------------------------------ ditch: along any line, with a wall or a bank on each side, wet or dry
def moat_parts():
    parts, corner = [], []

    def add(got):
        parts.extend(got[0])
        corner.extend(got[1])

    H = "(d / 2)"
    for side, key in ((1, "front"), (-1, "back")):
        walled, banked = f"{key} == 0", f"{key} == 1"
        add(strips([("0 - deep", f"{H} - 0.26"), ("0 - foot", f"{H} - 0.14"), ("0 - foot + 0.2", H), ("0.02", H)], "face", side, True, when=walled))
        add(strips([("0 - deep", f"{H} - bk"), ("0 - 0.42 * deep", f"{H} - 0.40 * bk"), ("0.08", f"{H} + 0.10"), ("0 - 0.07", f"{H} + 0.75")], "grass", side, True, when=banked))
        nc = "max(1, round(len / 0.92))"
        parts.append(box(f"len / {nc} - 0.012", 0.17, 0.6, [f"-len / 2 + (i + 0.5) * len / {nc}", "0 - 0.02", f"{side} * ({H} + 0.24)"], "rim", NEAR, count=nc, grain="x", round=0.02, when=walled))
        parts.append(box("len", 0.17, 0.6, [0, "0 - 0.02", f"{side} * ({H} + 0.24)"], "rim", FROM_MID, joined=True, grain="x", when=walled, hide="left right"))
        corner.append(wedge(f"{H} - 0.06", f"{H} + 0.54", "0 - 0.02", "0.17", "rim", side, when=walled))
        corner += [wedge("0", H, "0 - deep - 0.06", "0.06", "bed", side), wedge("0", f"w_{key}", "0 - wl - 0.03", "0.03", "water", side, when="wet")]
        # what grows on a bank, and in the water at its foot
        u = "rand(i * 3 + 1)"
        slope = dict(x_="(rand(i * 5 + 2) - 0.5) * len", u_=u, z_=f"{side} * ({H} - bk * u_ * (wet ? wl / deep : 0.95))", y_="0 - deep * u_ * (wet ? wl / deep : 0.95) - 0.05")
        parts += [{**p, "when": banked} for p in flat_list(rank("min(850, len * bk * 11 * plants)", slope, ["x_", "y_", "z_"], 0.42, 0.04, 0.06, wide=0.46, green="growth_turf"))]
        parts.append(card_("reed", ["leaf_hedge", "leaf_straw"], "0.6 + 0.3 * rand(i)", "1.0 + 0.7 * rand(i + 4)", "round(len * 3 * plants)", dict(g_="floor(i / 9)", x_="clamp(rand(g_ * 3 + 1) + 0.16 * (rand(i * 3 + 1) - 0.5), 0.02, 0.98) * len - len / 2", o_="bk * (wl / deep) + 0.1 + 0.4 * rand(i * 5 + 3)"), ["x_", "0 - wl - 0.25", f"{side} * ({H} - o_)"], ["8 * (rand(i + 8) - 0.5)", "360 * rand(i * 7 + 2)", 0], levels=MID, pick="rand(i + 6) < 0.25 ? 1 : 0", when=f"{banked} && wet"))
    parts += [box("len", 0.06, "d", [0, "0 - deep - 0.06", 0], "bed", ALL, joined=True, hide="left right bottom"), box("len", 0.03, "w_front + w_back", [0, "0 - wl - 0.03", "(w_front - w_back) / 2"], "water", ALL, joined=True, when="wet", hide="left right bottom"),
              card_("lily_pad", ["leaf_fresh", "leaf_hedge"], "pr * 2", "pr * 2", "round(len * 2.2 * plants)", dict(g_="floor(i / 9)", pr="0.10 + 0.13 * rand(i + 82)", ya="360 * rand(i + 83)", x_="clamp(rand(g_ * 3 + 1) * len - len / 2 + 1.5 * (rand(i * 3 + 1) - 0.5), 0.25 - len / 2, len / 2 - 0.25)", z_="(rand(g_ + 31) - 0.5) * (d - 2 * bk) * 0.8 + 1.0 * (rand(i * 5 + 3) - 0.5)"), ["x_ + pr * sin(ya)", "0 - wl + 0.002 + 0.0007 * (i % 5)", "z_ + pr * cos(ya)"], [-90, "ya", 0], levels=ALL, pick="i % 3 == 0 ? 1 : 0", when="wet && d > 3")]
    # closed where nothing follows
    end = [face([[0, "0 - deep", f"0 - {H} - 0.02"], [0, "0 - deep", f"{H} + 0.02"], [0, "0.02", f"0 - {H} - 0.02"], [0, "0.02", f"{H} + 0.02"]], "face", [[f"0 - {H}", "0 - deep"], [H, "0 - deep"], [f"0 - {H}", 0], [H, 0]], when="shut"), box(0.6, 0.168, "d + 1.08", [0.24, "0 - 0.021", 0], "rim", ALL, joined=True, grain="z", round=0.02, when="shut")]
    return parts, corner, end


parts, corner, end = moat_parts()
moat = recipe("moat", "Moat", M + "ditches of 4 to 25 m wide and 1.50 to 5 m deep, water 40 to 90 cm below the ground, walls that stand straight in it on a sloping foot, banks at 35 to 45 degrees", ["len", "0.2", "d + 1.2"],
    [length("d", "Largura", "Width", 7, 1.2, 20, "z", step=0.1), length("deep", "Profundidade", "Depth", 2.4, 0.5, 6, step=0.1), choice("front", "Margem da frente", "Front side", "bank", ("wall", "Muro", "Wall"), ("bank", "Barranco de relva", "Grass bank")), choice("back", "Margem de trás", "Back side", "wall", ("wall", "Muro", "Wall"), ("bank", "Barranco de relva", "Grass bank")), switch("wet", "Com água", "Wet", True), length("low", "Água abaixo do chão", "Water below the ground", 0.6, 0.1, 4, step=0.05, when="wet"), switch("shut", "Fechar as pontas", "Close the ends", True), ratio("plants", "Vegetação", "Plants", 0.5),
     stuff("face", "Muro", "Wall", "castle_rubble_dark", "masonry concrete", "front == 0 || back == 0 || shut"), stuff("rim", "Borda", "Rim", "castle_trim_dark", "masonry concrete stone", "front == 0 || back == 0 || shut"), stuff("grass", "Barranco", "Bank", "turf_old", "ground", "front == 1 || back == 1"), stuff("bed", "Fundo", "Bed", "clay_dark", "earth ground masonry concrete", "!wet"), stuff("water", "Água", "Water", "water_green", "water", "wet")],
    parts, dict(wl="wet ? min(low, 0.7 * deep) : 0.5 * deep", foot="min(wl + 0.12, 0.8 * deep)", bk="min(0.42 * d, 1.25 * deep)", shore="wl < 0.42 * deep ? 0.40 * bk * wl / (0.42 * deep) : bk * (0.40 + 0.60 * (wl - 0.42 * deep) / (0.58 * deep))", w_front="d / 2 - (front == 0 ? 0.02 : shore - 0.06)", w_back="d / 2 - (back == 0 ? 0.02 : shore - 0.06)"), corner=corner, end=end, cut=dict(w="len", d="d"), below="deep + 0.1", over=1.6, loose=True, fixed="y", place="run", facts=[fact("area", "Área", "Area", "len * d", "m2"), fact("earth", "Terra tirada", "Earth dug", "len * deep * (d - bk * ((front == 1 ? 0.5 : 0) + (back == 1 ? 0.5 : 0)))", "m3")])

save(moat)


# ------------------------------------------------------------------ a bank of earth along any line
def bank_parts():
    t2 = "(t / 2)"
    parts, corner = [], []
    for side, k in ((1, "sf"), (-1, "sb")):
        p, c = strips([("0 - 0.05", f"{t2} + (h + 0.05) * {k}"), ("0.5 * h", f"{t2} + 0.5 * h * {k}"), ("h", t2)], "grass", side)
        parts += p
        corner += c + [wedge("0", t2, "h - 0.1", "0.1", "top", side)]
    parts.append(box("len", 0.1, "t", [0, "h - 0.1", 0], "top", ALL, joined=True, hide="left right front back bottom"))
    grown = dict(x_="(rand(i * 5 + 2) - 0.5) * len", s_=f"(0 - {t2} - h * sb) + rand(i * 3 + 1) * (t + h * (sf + sb))", y_=f"s_ > {t2} ? h - (s_ - {t2}) / sf : s_ < 0 - {t2} ? h - (0 - s_ - {t2}) / sb : h")
    parts += flat_list(rank("min(850, len * (t + h * (sf + sb)) * 9 * plants)", grown, ["x_", "y_ - 0.05", "s_"], 0.36, 0.04, 0.05, wide=0.40, green="growth_turf"))
    # its end runs down as its sides do: a quarter of a cone on each side of a slope
    n = 6
    first, last = "(turn > 90 ? sb : sf)", "(turn > 90 ? sf : sb)"  # at the start of the run front and back have changed places
    foot, crest = [], []
    for z, k, a0 in ((f"{t2}", first, 0), (f"0 - {t2}", last, 90)):
        for q in range(n + 1):
            a = math.radians(a0 + 90 * q / n)
            foot.append([f"{math.sin(a):.4f} * (h + 0.05) * max(sf, sb)", "0 - 0.05", f"({z}) + {math.cos(a):.4f} * (h + 0.05) * {k}"])
            crest.append([0, "h", z])
    uv = [[f"{q} * h * 0.32", 0] for q in range(2 * n + 2)] + [[f"{q} * h * 0.32", "h * 1.5"] for q in range(2 * n + 2)]
    end = [shell(2 * n + 2, foot + crest, 0.05, [0, 0, 0], "grass", ALL, points=uv, steps=1, flat=True, hide="back left right top bottom")]
    return parts, corner, end


parts, corner, end = bank_parts()
earth_bank = recipe("earth_bank", "Earth bank", M + "banks and ramparts of earth 0.50 to 8 m high, their crest 0.50 to 12 m wide, sides at 30 to 45 degrees, the outer one of a rampart up to 60 where turf holds it", ["len", "h", "t + 2 * h * max(sf, sb)"],
    [length("h", "Altura", "Height", 2, 0.3, 9, "y", step=0.05), length("t", "Largura da crista", "Width of the crest", 1.6, 0.2, 14, "z", step=0.1), angle("front", "Inclinação da frente", "Slope of the front", 40, 15, 65), angle("back", "Inclinação de trás", "Slope of the back", 34, 15, 65), ratio("plants", "Vegetação", "Plants", 0.5), stuff("grass", "Taludes", "Sides", "turf_old", "ground earth"), stuff("top", "Crista", "Crest", "turf_old", "ground earth")],
    parts, dict(sf="1 / tan(front)", sb="1 / tan(back)"), corner=corner, end=end, below=0.05, over=0.9, loose=True, place="run", facts=[fact("foot", "Largura no pé", "Width at the foot", "t + h * (sf + sb)", "m"), fact("volume", "Terra por metro", "Earth in each metre", "h * (t + h * (sf + sb) / 2)", "m3")])

save(earth_bank)


# ------------------------------------------------------------------ turrets for the corners of any wall
def turret(base):
    """A turret of stone, its door on the azimuth `base`. Every height and width as the photograph gives them, in shares of the body's radius (reference/sheets/corner_turret.json)."""
    F_ = dict(material=["stone"], pick="0")
    step = "(360 - 2 * hd) / (ns_ + 1)"
    R = lambda *pairs, base="0": [[f"{a} * r" if a else 0, f"{base} + ({b} * r)"] for a, b in pairs]
    # the roll at its foot and the corbel in rings below it
    low = R((0, -2.62), (0.10, -2.50), (0.16, -2.22), (0.24, -2.08), (0.42, -1.98), (0.62, -1.62), (0.66, -1.50), (0.80, -1.46), (0.84, -1.36), (0.98, -1.30), (1.14, -1.04), (1.22, -0.98), (1.22, -0.84), (1.28, -0.70), (1.42, -0.56), (1.47, -0.38), (1.44, -0.20), (1.30, -0.05), (1.12, 0.0), (1.12, 0.06), (0.9, 0.06))
    # cornice, dome, finial
    head = [["r - 0.05", "hb - 0.62 * r"], *R((1.0, -0.62), (1.05, -0.58), (1.05, -0.50), (1.12, -0.46), (1.12, -0.40), (1.20, -0.35), (1.26, -0.24), (1.27, -0.12), (1.20, -0.04), (1.08, 0.0), (1.03, 0.03), (1.03, 0.10), (1.02, 0.26), (0.94, 0.50), (0.80, 0.70), (0.60, 0.86), (0.38, 0.95), (0.30, 0.97), (0.30, 1.05), (0.22, 1.09), (0.20, 1.20), (0.13, 1.25), (0.11, 1.37), (0.0, 1.38), base="hb")]
    seg, hole = dict(k="0", a=f"{base} + hd + (i + 0.5) * {step}"), dict(k="0", a=f"{base} + hd + (i + 1) * {step}")
    W = lambda a, hw, y0, y1, segs, **k: bent_wall("r", "r", "0.24 * r", a, hw, y0, y1, segs, s=F_, hide=k.pop("hide", "top bottom left right"), **k)
    top = "(hb - 0.55 * r)"
    far_low, far_head = R((0, -2.62), (0.62, -1.62), (1.22, -0.92), (1.45, -0.35), (1.12, 0.0)), [["r - 0.05", "hb - 0.62 * r"], *R((1.05, -0.55), (1.27, -0.18), (1.03, 0.05), (0.94, 0.50), (0.60, 0.86), (0.28, 1.0), (0.12, 1.3), (0.14, 1.5), (0.0, 1.62), base="hb")]
    return [*[stone_(lambda m, lv, **q: lathe(line, [0, 0, 0], m, lv, **q), s=F_, levels=lv_) for line, lv_ in ((low, MID), (head, MID), (far_low, FAR), (far_head, FAR))], stone_(lambda m, lv, **q: ball("0.125 * r", [0, "hb + 1.50 * r", 0], m, lv, **q), s=F_, levels=MID),
            W("a", f"{step} / 2 - ha_", "0", top, 6, let=seg, count="ns_ + 1"), W("a", "ha_", "0", "wy", 1, let=hole, count="ns_", hide="bottom left right"), W("a", "ha_", "wy + sl", top, 1, let=hole, count="ns_", hide="top left right"), W(base, "hd", "dr_", top, 3, let=dict(k="0"), hide="top left right"), bent_wall("r", "r", "0.24 * r", 0, 180, "0", "hb", 14, s=F_, levels=FAR, let=dict(k="0"), hide="top bottom back"),
            # a stone frame, a finger proud, round each opening and the door; two weathered courses at its foot
            *[stone_(lambda m, lv, **q: box("2 * r * sin(ha_) + 0.16", 0.07, "0.10", polar("r - 0.02", "a", y), m, lv, turn=[0, "a", 0], **q), s=F_, levels=NEAR, let=hole, count="ns_") for y in ("wy - 0.07", "wy + sl")],
            stone_(lambda m, lv, **q: lathe([["r - 0.05", 0.0], ["1.09 * r", 0.0], ["1.085 * r", "0.40 * r"], ["1.04 * r", "0.44 * r"], ["1.035 * r", "1.42 * r"], ["r - 0.004", "1.50 * r"], ["r - 0.05", "1.50 * r"]], [0, 0, 0], m, lv, sweep="360 - 2 * hd", turn=[0, f"{base} - 90 + hd", 0], **q), s=F_),
            box("0.24 * r", "sl", 0.02, polar("r + 0.006", "a", "wy"), "ebonised", FAR, let=hole, count="ns_", turn=[0, "a", 0], hide="back left right top bottom"), box("2 * r * sin(hd)", "dr_", 0.02, polar("r * cos(hd) + 0.13", base, "0"), "ebonised", FAR, turn=[0, base, 0], hide="back left right top bottom"),
            stone_(lambda m, lv, **q: cyl("r - 0.05", 0.12, [0, "-0.12", 0], m, lv, **q), s=F_)]


def turrets():
    out = f"({TH} / 2)"
    cx, cz = mitre("zo", 1, 1)
    placed = [{**p, "at": [f"({p['at'][0]}) + {cx}", p["at"][1], f"({p['at'][2]}) + {cz}"], "when": f"({p['when']}) && turn >= sharp" if "when" in p else "turn >= sharp"} for p in flat_list(turret(f"(180 + {out})"))]
    way = [[0, 0, "zo"], [cx, 0, cz], [mitre("zo", 1, 2)[0], 0, mitre("zo", 1, 2)[1]]]
    parts = []
    for points, w, lv in ((arc("0.02", "0", "0.27 * r", -90, 90, 8) + [["-0.1", "0.27 * r"], ["-0.1", "-0.27 * r"]], "line == 0", MID), (arc("0.02", "0", "0.27 * r", -90, 90, 2) + [["-0.1", "0.27 * r"], ["-0.1", "-0.27 * r"]], "line == 0", FAR), ([["-0.1", "-0.22 * r"], ["0.10", "-0.22 * r"], ["0.12", "-0.18 * r"], ["0.12", "0.16 * r"], ["-0.1", "0.27 * r"]], "line == 1", ALL)):
        parts.append(part("tube", "stone", lv, [0, "-0.36 * r", 0], points=points, path=[["-len / 2", 0, "zo"], ["len / 2", 0, "zo"]], when=w))
        placed.append(part("tube", "stone", lv, [0, "-0.36 * r", 0], points=points, path=way, when=f"{w} && turn > 0.5"))
    return parts, placed


parts, corner = turrets()
corner_turret = recipe("corner_turret", "Corner turrets", M + "stone turrets 1.60 to 3 m across and 3 to 6 m high on a corbel in rings, walls of 20 to 35 cm, slits of 10 to 25 cm; the roll at their foot runs on along the wall", ["len", "h", "2 * zo + 1"],
    [length("w", "Largura", "Width", 2.4, 1.3, 4, step=0.05), length("h", "Altura", "Height", 4.4, 2.9, 6.5, "y"), length("zo", "Face do muro até a linha", "Face of the wall from the line", 0.6, 0, 3, step=0.05), count("ns_", "Seteiras", "Slits", 5, 3, 7), angle("sharp", "Só em cantos a partir de", "At corners from", 40, 10, 80), choice("line", "Ao longo do muro", "Along the wall", "roll", ("roll", "Cordão redondo", "Round roll"), ("band", "Faixa lisa", "Plain band")), stuff("stone", "Pedra", "Stone", "fort_render_dark", "masonry concrete stone")],
    parts, dict(r="w / 2.94", hb="h - 1.63 * r", wy="max(1.1, 1.7 * r)", hd="atan2(0.36, r)", dr_="min(1.95, hb - 0.75 * r)", sl="clamp(0.70 * r, 0.25, hb - 0.6 * r - wy - 0.1)", ha_="atan2(0.12 * r, r)", uk="6.2832 * r / 360"), corner=corner, rest="top", below="2.7 * r", over=1.6, loose=True, place="run", facts=[fact("across", "Corpo", "Body", "2 * r", "m")])

save(corner_turret)


# ------------------------------------------------------------------ a sentry box of boards
def board_sentry():
    t, a = 0.035, "(0.5 * bw)"
    posts = box(0.09, "bh", 0.09, [f"(i % 2 == 0 ? -1 : 1) * ({a} - 0.045)", 0.12, f"(i < 2 ? 1 : -1) * ({a} - 0.045)"], "wood", ALL, count=4, grain="y", round=0.006)
    planks = [box(t, "bh - 0.06", "bw - 0.10", [f"(i == 0 ? -1 : 1) * ({a} - 0.02)", 0.12, 0], "wood", ALL, count=2, grain="y"), box("bw - 0.10", "bh - 0.06", t, [0, 0.12, f"-({a} - 0.02)"], "wood", ALL, grain="y"), box("0.17", "bh - 0.06", t, [f"(i == 0 ? -1 : 1) * ({a} - 0.13)", 0.12, f"{a} - 0.02"], "wood", ALL, count=2, grain="y"), box("bw - 0.1", 0.3, t, [0, "bh - 0.18", f"{a} - 0.02"], "wood", ALL, grain="x"),
              box(0.008, "bh - 0.12", 0.004, [f"(i % 2 == 0 ? -1 : 1) * ({a} + 0.0005)", 0.16, f"(floor(i / 2) - 3) * bw / 7.4"], "ebonised", NEAR, count=14, turn=[0, "i % 2 == 0 ? -90 : 90", 0], hide="back top bottom")]
    R, yr = "(0.5 * bw + 0.17)", "0.12 + bh"
    roof = [sheet(0.05, [[f"-{R}", yr, R], [R, yr, R], [0.03, "h - 0.22", 0.03], [-0.03, "h - 0.22", 0.03]], [0, 0, 0], "shingles", ALL, count=4, turn=[0, "i * 90", 0]), box(f"2 * {R} - 0.04", 0.05, f"2 * {R} - 0.04", [0, f"{yr} - 0.03", 0], "wood", ALL), cyl(0.05, 0.16, [0, "h - 0.27", 0], "wood", MID, top=0.03), ball(0.055, [0, "h - 0.075", 0], "wood", MID)]
    return [box("bw + 0.06", 0.12, "bw + 0.06", [0, 0, 0], "wood", ALL, grain="x", round=0.01), posts, planks, roof, box(0.16, 0.16, 0.02, [f"(i == 0 ? -1 : 1) * ({a} + 0.006)", 1.6, 0], "ebonised", MID, count=2, turn=[0, "i == 0 ? -90 : 90", 0], hide="back left right top bottom"), box("bw - 0.12", 0.04, 0.3, [0, 0.55, f"-({a} - 0.19)"], "wood", NEAR, grain="x")]


sentry_box = recipe("sentry_box", "Sentry box", M + "boxes of boards of 90 cm to 1.20 m square and 2.40 to 3 m high", ["w", "h", "w"],
    [length("w", "Largura", "Width", 1.5, 1.25, 2, "r"), length("h", "Altura", "Height", 3.0, 2.6, 3.8, "y"), WOOD(), stuff("shingles", "Telhado", "Roof", "shingles_old", "roofing slate")],
    board_sentry(), dict(bw="min(w - 0.36, 1.25)", bh="h - 0.12 - 0.55 * bw - 0.22"), over=0.3, loose=True, anchors=[anchor("guard", "stand", [0, 0.12, 0], 0)])

save(sentry_box)
