"""interior.culture, the house of a theatre: boxes in storeys round the hall, or its balcony with rows of seats. Drawn from the photographs of sheets/work/refs/theatre_box:
1 the boxes of Parma, 2 those of Venice, 3 the ring as a whole, 4 a box from inside. The hall is in front (+z): the curve opens towards it; r0 is how far the face of the
parapets stands from the middle of the hall, and everything else is told from there. Usage: python3 tools/make.py public_stage.py"""
from public_kit import *
from public_ornament import RAW, outline, read

Y_ = "(lift + rise * tt)"  # the floor of a storey
HEAD = "(rise - 0.16)"  # from its floor to the soffit over it
MIDONLY = [1, 1]
# where the boxes stand on the ring, counted in widths of a box; the royal box takes the room of 1.7 in the middle
BAY = "(kb - (nn - 1) / 2 + (ry_ ? (kb < nn / 2 ? -0.85 : 0.85) : 0)) * st"
POST = "(ry_ ? (kb < (nn + 2) / 2 ? kb - nn / 2 - 0.85 : kb - 1 - nn / 2 + 0.85) : kb - nn / 2) * st"
bays = lambda parts, r="r0", turn="0", **own: fan("nn * tiers", r, f"{BAY} + {turn}" if turn != "0" else BAY, parts, y=Y_, kb="k % nn", tt="floor(k / nn)", bq="bw", **own)
posts = lambda parts, r="r0", storeys="tiers", y=Y_: fan(f"np_ * {storeys}", r, POST, parts, y=y, kb="k % np_", tt="floor(k / np_)")


def rounds(points, m, lv=MID, y="0", many="nn * tiers", phi=BAY, wide="st", **own):
    """An outline (how far from the face of the parapet towards the wall, height) carried round one box after another, so that the curve stays true however long it is."""
    pts = [[v("r0", a), b] for a, b in points]
    own = own or dict(kb="i % nn", tt="floor(i / nn)")
    return lathe(pts, [0, v(Y_, y), "zc"], m, lv, sweep=wide, count=many, let=lets(**own, f_=phi), turn=[0, f"90 - f_ - ({wide}) / 2", 0])


def relief(name, x, y, z, m="gilt", thick=0.022, mirror=False, lv=NEAR, grow=1.0, middle=True, dx=0.0):
    """A gilt ornament in relief, and its plainer outline for the middle distance."""
    out = []
    for n, l in ((name, lv), (name + "_m", MIDONLY)) if middle else ((name, lv),):
        a, h = outline(n, mirror, grow, dx)
        out.append(prism(thick, a, [x, y, z], m, l, **(dict(holes=h) if h else {})))
    return out


# ------------------------------------------------------------------ the parapet
PARAPET = closed([0.1, -0.14], [0.1, 0.81], [-0.02, 0.81], [0, 0.72], [0, 0.1], [-0.022, 0.085], [-0.022, 0.03], [-0.05, 0.015], [-0.05, -0.045], [-0.03, -0.055], [-0.02, -0.12], [0.0, -0.14])
REST = closed([0.13, 0.81], [0.135, 0.86], [0.1, 0.885], [-0.02, 0.89], [-0.052, 0.87], [-0.052, 0.835], [-0.03, 0.81])
def ridge(line, r, at, m="gilt", lv=NEAR):
    """A stem in relief: a bar of three sides along a flat path, its edge to the front. The interpreter takes the first side square to the first stretch: so the edge is told to the side it looks to."""
    s = 1 if line[1][0] >= line[0][0] else -1
    return part("tube", m, lv, at, points=[[R4(s * a * r), R4(b * r)] for a, b in ((1.1, 0), (-0.6, 1), (-0.6, -1))[::s]], path=[[a, b, 0] for a, b in line])


SCROLL_Y, HALF_AT = 0.42, 0.44  # each half of the scroll lies on the curve about its own middle, or its end would sink into the wall
LEAVES = [n for n in RAW if n.startswith("leaf")]
half_scroll = lambda s: bays([*[relief(n, 0, SCROLL_Y, 0.017, mirror=s < 0, dx=-HALF_AT, middle=False) for n in LEAVES], prism(0.022, outline("scroll_m", s < 0, 1.0, -HALF_AT)[0], [0, SCROLL_Y, 0.017], "gilt", MIDONLY),
                              *[ridge([[R4(s * (a - HALF_AT)), b] for a, b in line], r, (0, SCROLL_Y, 0.022)) for line, r in zip(read("stems"), (0.0125, 0.0115, 0.0085))]],
                             turn=f"{s} * hx_", hx_=f"atan2({HALF_AT} + max(0, bq - 1.86) * 0.25, r0)")
RIBS = 16
parapet = [
    rounds(PARAPET, "front", MID), rounds(REST, "velvet", MID),
    rounds(closed([0.004, 0.115], [-0.02, 0.112], [-0.034, 0.098], [-0.03, 0.082], [0.004, 0.08]), "gilt", NEAR), rounds(closed([0.004, 0.725], [-0.012, 0.722], [-0.02, 0.712], [-0.012, 0.702], [0.004, 0.698]), "gilt", NEAR),
    bays([box(f"bq / {RIBS} * 0.62", 0.064, 0.016, [f"bq * ((j + 0.5) / {RIBS} - 0.5)", 0.736, f"0.014 + pow(bq * ((j + 0.5) / {RIBS} - 0.5), 2) / (2 * r0)"], "gilt", NEAR, count=RIBS, hide="back top bottom"),
          relief("cart", 0, SCROLL_Y, 0.018, thick=0.034), prism(0.012, [[R4(0.084 * co(q * 24)), R4(0.41 + 0.108 * si(q * 24))] for q in range(15)], [0, 0, 0.012], "medal", NEAR), relief("lyre", 0, 0.41, 0.021, thick=0.014, middle=False)]), half_scroll(1), half_scroll(-1),
    # seen from afar
    rounds(closed([0.1, -0.14], [0.1, 0.89], [-0.03, 0.89], [-0.03, -0.14]), "front", FAR), bays([box("bq * 0.8", 0.12, 0.02, [0, 0.36, 0.04], "gilt", FAR, hide="back left right top bottom")])]

# ------------------------------------------------------------------ the lamp over each post: five arms, candles with their flames of glass
ARMS = (-78, -39, 0, 39, 78)
arm_pt = lambda a, r, y: [R4(r * si(a)), y, R4(0.1 + r * co(a))]
lamp = [relief("bracket", 0, 0.4, 0.014, thick=0.03), rod(0.011, [[0, 0.2, 0.02], [0, 0.13, 0.055], [0, 0.1, 0.11]], "gilt", lv=NEAR), pole(0.026, 0.05, [0, 0.075, 0.105], "gilt", NEAR, 7),
        *[rod(0.0065, [arm_pt(a, 0.0, 0.1), arm_pt(a, 0.09, 0.065), arm_pt(a, 0.15, 0.135)], "gilt", lv=NEAR, sides=3) for a in ARMS],
        *[pole(0.026, 0.008, [arm_pt(a, 0.15, 0)[0], 0.132, arm_pt(a, 0.15, 0)[2]], "gilt", NEAR, 6) for a in ARMS],
        *[pole(0.0085, 0.07, [arm_pt(a, 0.15, 0)[0], 0.14, arm_pt(a, 0.15, 0)[2]], "ivory_", NEAR, 4) for a in ARMS],
        *[pole(0.017, 0.045, [arm_pt(a, 0.15, 0)[0], 0.208, arm_pt(a, 0.15, 0)[2]], "bulb_flame", NEAR, 6) for a in ARMS],
        box(0.3, 0.05, 0.1, [0, 0.2, 0.18], "bulb_flame", MIDONLY, hide="back bottom"), box(0.26, 0.07, 0.03, [0, 0.12, 0.12], "gilt", MIDONLY, hide="back bottom")]

# ------------------------------------------------------------------ the posts, what hangs between them, the soffit
foot_ = curved([(-0.05, 0), (0.075, 0), (0.085, 0.05, 0.02), (0.03, 0.1, 0.03), (0.015, 0.2), (-0.05, 0.2)], 3)
post = [box(0.1, f"{HEAD} - 0.88", 0.1, [0, 0.88, -0.1], "front", MID, hide="top bottom"), box(0.1, f"{HEAD} - 0.88", 0.1, [0, 0.88, -0.1], "front", FAR, hide="top bottom back"),
        prism(0.108, foot_, [0, 0.885, -0.08], "gilt", NEAR, turn=[0, -90, 0]), box(0.15, 0.035, 0.15, [0, f"{HEAD} - 0.04", -0.09], "gilt", NEAR, hide="top"), box(0.125, 0.07, 0.125, [0, f"{HEAD} - 0.108", -0.1], "gilt", NEAR, hide="top", taper=0.8),
        relief("drop", 0, 1.06, -0.042, thick=0.02)]
LOBES = 7
XV = lambda c: f"(bq - 0.12) * {R4(c)}"
scallops = lambda deep, lift_, n=3: [[XV(-0.5), f"{HEAD}"], *[[XV(-0.5 + (q + 0.5 - 0.5 * co(180 * s / n)) / LOBES), f"{HEAD} - {R4(deep + lift_ * si(180 * s / n))}"] for q in range(LOBES) for s in range(n)], [XV(0.5), f"{HEAD} - {deep}"], [XV(0.5), f"{HEAD}"]]
valance = [prism(0.02, scallops(0.17, 0.075), [0, 0, -0.16], "velvet", NEAR), prism(0.02, scallops(0.17, 0.09, 2), [0, 0, -0.16], "velvet", MIDONLY), prism(0.012, scallops(0.185, 0.085), [0, 0, -0.168], "gilt", NEAR),
           box(0.016, 0.27, 0.012, [f"(bq - 0.12) * ((j + 1) / {LOBES} - 0.5)", f"{HEAD} - 0.27", -0.144], "gilt", NEAR, count=LOBES - 1, hide="back top"),
           box("bq - 0.1", 0.2, 0.02, [0, f"{HEAD} - 0.2", -0.16], "velvet", FAR, hide="left right top bottom")]
soffit = [rounds(closed([0.0, -0.16], [0.24, -0.16], [0.24, -0.13], [0.0, -0.13]), "front", MID, y="rise")]

# ------------------------------------------------------------------ inside a box
DOOR = 0.42
WALLS = lambda half, thick, z, m, lv=ALL: prism(thick, [[f"0 - {half}", -0.14], [half, -0.14], [half, HEAD], [f"0 - {half}", HEAD]], [0, 0, z], m, lv, holes=[[[-DOOR, 0.02], [DOOR, 0.02], [DOOR, 1.98], [-DOOR, 1.98]]])
room = [rounds([["d", -0.02], ["d", 0], [0.05, 0], [0.05, -0.02]], "carpet_wine", MID), rounds(closed([0.05, -0.16], ["d", -0.16], ["d", -0.02], [0.05, -0.02]), "front", MID), rounds(closed([0.0, -0.16], ["d", -0.16], ["d", 0], [0.0, 0]), "velvet", FAR),
        bays([WALLS("wb", 0.08, 0.06, "front"), WALLS("(wb - 0.02)", 0.02, 0.11, "lining", MID),
              *[box(0.09, 1.99, 0.03, [f"{s} * {DOOR + 0.035}", 0, 0.13], "front", MID, hide="back bottom") for s in (1, -1)], box(1.1, 0.12, 0.04, [0, 1.99, 0.135], "front", MID, hide="back"), box(0.86, 1.96, 0.02, [0, 0.02, 0.11], "leaf_paint", FAR, hide="back left right top bottom")], r="r0 + d"),
        moves_("door", bays([box(2 * DOOR - 0.01, 1.95, 0.04, [0, 0.025, 0.07], "leaf_paint", MID), box(0.56, 0.7, 0.012, [0, "0.2 + 0.88 * j", 0.092], "front", NEAR, count=2, hide="back"), box(0.04, 0.04, 0.05, [0.33, 0.98, 0.1], "gilt", NEAR, hide="back")], r="r0 + d"))]
partition = [box(0.07, f"{HEAD}", "d - 0.24", [0, 0, "0 - (d - 0.24) / 2 - 0.13"], "lining", ALL, hide="top bottom")]


def armchair(x, z):
    """Curved armchair of photograph 4: painted frame, back with a hollow top rail, arms that roll over at their ends."""
    lean = lambda y: R4(-0.2 - 0.12 * max(0, y - 0.44))
    back = curved([(-0.2, 0.46), (0.2, 0.46), (0.245, 0.93, 0.0), (0.21, 0.955), (0.0, 0.92), (-0.21, 0.955), (-0.245, 0.93)], 2)
    out = [box(0.47, 0.07, 0.44, [0, 0.41, 0.01], "velvet", NEAR), box(0.5, 0.05, 0.47, [0, 0.365, 0], "front", NEAR, hide="top"),
           prism(0.03, back, [0, 0, -0.03], "front", NEAR, holes=[[[-0.165, 0.52], [0.165, 0.52], [0.2, 0.885], [-0.2, 0.885]]], turn=[-7, 0, 0]), prism(0.045, [[-0.17, 0.515], [0.17, 0.515], [0.205, 0.89], [-0.205, 0.89]], [0, 0, -0.03], "velvet", NEAR, turn=[-7, 0, 0]),
           *[rod(0.014, [[s * 0.225, 0.7, lean(0.7) + 0.04], [s * 0.265, 0.685, 0.02], [s * 0.265, 0.66, 0.15], [s * 0.255, 0.6, 0.13], [s * 0.24, 0.41, 0.12]], "front", lv=NEAR, sides=3) for s in (1, -1)],
           box(0.036, 0.37, 0.036, [f"{sx.replace('i', 'j')} * 0.225", 0, f"{sz.replace('i', 'j')} * 0.21"], "front", NEAR, count=4, hide="top bottom", taper=0.6),
           box(0.46, 0.5, 0.42, [0, 0.4, -0.02], "velvet", MIDONLY, hide="bottom")]
    return shifted_(x, 0, z, out)


CHAIRS = ((-0.42, -0.62), (0.42, -0.62))
ONE, TOP = dict(many="nn", kb="i", tt="0"), dict(many="nn", kb="i", tt="tiers")
crown = [rounds(closed([-0.05, -0.02], ["d", -0.02], ["d", 0.3], [-0.12, 0.3], [-0.12, 0.25], [-0.09, 0.22], [-0.03, 0.2], [-0.02, 0.06], [-0.05, 0.04]), "front", ALL, y="-0.14", **TOP),
         rounds(closed([-0.012, 0.075], [-0.034, 0.07], [-0.04, 0.056], [-0.012, 0.05]), "gilt", NEAR, y="-0.14", **TOP), rounds(closed([-0.11, 0.29], [-0.135, 0.285], [-0.14, 0.27], [-0.11, 0.26]), "gilt", NEAR, y="-0.14", **TOP),
         fan("nn", "r0", BAY, [box(f"bw / {RIBS} * 0.62", 0.1, 0.03, [f"bw * ((j + 0.5) / {RIBS} - 0.5)", -0.045, f"0.022 + pow(bw * ((j + 0.5) / {RIBS} - 0.5), 2) / (2 * r0)"], "gilt", NEAR, count=RIBS, hide="back top bottom")], y="lift + rise * tiers", kb="k")]
ends = fan("2", "r0", "(k == 0 ? -1 : 1) * arc / 2", [box(0.05, "h_ - 0.012", "d - 0.02", ["(k == 0 ? -1 : 1) * 0.02", 0, "0 - (d - 0.02) / 2 - 0.02"], "front", ALL, hide="bottom")], y="0")
# under the first boxes: a wall with a plinth and one framed panel to a box
SAG = "(bw / 2 - 0.16) * (bw / 2 - 0.16) / (2 * r0)"
FRAME = [["0 - bw / 2 + 0.16", "0.2", SAG], ["bw / 2 - 0.16", "0.2", SAG], ["bw / 2 - 0.16", "lift - 0.24", SAG], ["0 - bw / 2 + 0.16", "lift - 0.24", SAG], ["0 - bw / 2 + 0.16", "0.2", SAG]]
base = [rounds(closed([0.03, "0 - lift"], ["d", "0 - lift"], ["d", -0.14], [0.03, -0.14]), "front", ALL, **ONE), rounds(closed([0.0, "0 - lift"], [0.05, "0 - lift"], [0.05, "0.12 - lift"], [0.018, "0.12 - lift"], [0.0, "0.1 - lift"]), "front", NEAR, **ONE),
        on("lift > 0.5", fan("nn", "r0", BAY, [rod(0.011, FRAME, "gilt", (0, 0, -0.026), NEAR)], y="0", kb="k"))]

stage_box = recipe("theatre_box", "Theatre boxes", M + "boxes of 1.60 to 2.20 m for 4 to 6 people, storeys of 2.40 to 3 m, parapets of 80 to 90 cm with a padded rest, passage doors of 70 to 85 cm", ["w", "h_", "dd"],
    [W(7.6, 3.4, 12), D(2.2, 1.7, 4, "Profundidade dos camarotes", "Depth of the boxes", at=["0", "h_ / 2", "dd / 2"]), angle("arc", "Curva da sala", "Curve of the house", 48, 1, 120), count("tiers", "Andares", "Storeys", 2, 1, 4), length("rise", "Altura de cada andar", "Height of each storey", 2.5, 2.35, 3.2, "y"), length("lift", "Altura do primeiro piso", "Height of the first floor", 0.6, 0.2, 4.5, step=0.05),
     stuff("front", "Parapeito", "Parapet", "enamel_cream", "paint wood stone"), stuff("gilt", "Talha", "Carving", "gilt_leaf", "metal paint"), stuff("velvet", "Veludo", "Velvet", "velvet_red", "fabric leather"), stuff("lining", "Forro das paredes", "Lining of the walls", "velvet_dark", "fabric wall paint wood plaster")],
    [parapet, posts([*post, *lamp]), bays(valance), soffit, room, posts(partition), bays([armchair(x, z) for x, z in CHAIRS]), crown, ends, base],
    dict(r0="w / (2 * sin(arc / 2)) - d", dd="r0 + d - r0 * cos(arc / 2) + 0.3 * min(1, arc / 20)", zc="r0 + d - dd / 2", long_="r0 * arc * pi / 180", ry_="0", nn="max(1, floor(long_ / 1.8))", np_="nn + 1", st="arc / nn", bw="2 * r0 * sin(st / 2)", wb="(r0 + d - 0.1) * tan(st / 2)", h_="lift + tiers * rise + 0.17"),
    over=0.35, loose=True, clear=dict(back=0.8),
    moving=[dict(id="door", name=two("Portas", "Doors"), kind="hinge", axis=[0, 1, 0], each="nn * tiers", at=["(r0 + d - 0.07) * sin(p_) - 0.42 * cos(p_)".replace("p_", "((i % nn) - (nn - 1) / 2) * st"), 0, "zc - (r0 + d - 0.07) * cos(p_) - 0.42 * sin(p_)".replace("p_", "((i % nn) - (nn - 1) / 2) * st")], open=86, seconds=0.9)],
    lights=[dict(at=["(r0 - 0.4) * sin(p_)".replace("p_", "((i % (nn + 1)) - nn / 2) * st"), "lift + rise * floor(i / (nn + 1)) + 0.35", "zc - (r0 - 0.4) * cos(p_)".replace("p_", "((i % (nn + 1)) - nn / 2) * st")], count="min(8, (nn + 1) * tiers)", lumens=260, kelvin=2700)],
    anchors=[anchor("seat", "sit", ["(r0 + 0.62) * sin(p_) + (i % 2 == 0 ? -0.42 : 0.42) * cos(p_)".replace("p_", "((floor(i / 2) % nn) - (nn - 1) / 2) * st"), "lift + rise * floor(i / 2 / nn) + 0.47", "zc - (r0 + 0.62) * cos(p_) + (i % 2 == 0 ? -0.42 : 0.42) * sin(p_)".replace("p_", "((floor(i / 2) % nn) - (nn - 1) / 2) * st")], "0 - ((floor(i / 2) % nn) - (nn - 1) / 2) * st", count="2 * nn * tiers")],
    facts=[fact("boxes", "Camarotes", "Boxes", "nn * tiers"), fact("seats", "Lugares", "Seats", "2 * nn * tiers")])

if __name__ == "__main__":
    save(stage_box)
