"""interior.culture, the house of a theatre: boxes in storeys round the hall, with a royal box in the middle, or balconies with rows of seats. Drawn from the photographs of
sheets/work/refs/theatre_box: 1 the boxes of Parma, 2 those of Venice, 3 the ring as a whole, 4 a box from inside. The hall is in front (+z): the curve opens towards it; r0 is
how far the face of the parapets stands from the middle of the hall, and everything else is told from there. Usage: python3 tools/make.py public_stage.py"""
from public_kit import *
from public_ornament import cartouche, great_leaf, leaf, leaf_knot, scallop, scroll, spread

Y_ = "(lift + rise * tt)"  # the floor of a storey
HEAD = "(rise - 0.16)"  # from its floor to the soffit over it
MIDONLY = [1, 1]
# From the middle distance the carving is a picture of itself, drawn from these same bodies by tools/make_gilt_cards.py: what each card covers (left, right, foot, head), in metres
CARD_SCROLL, CARD_MEDAL, CARD_LAMP, CARD_POST, CARD_STAR, CARD_DROP = (-0.02, 0.8, -0.25, 0.23), (-0.16, 0.16, -0.27, 0.25), (-0.24, 0.24, 0.0, 0.68), (-0.11, 0.11), (-0.34, 0.34, 0.2, 0.82), (-0.15, 0.15, -1.98, 0.06)
carved = lambda name, x0, x1, y, high, z, s=1, m="gilt": part("card", m, MIDONLY, [R4(s * (x0 + x1) / 2), y, z], size=[R4(x1 - x0), high], picture=name, turn=[0, 0 if s > 0 else 180, 0])  # `s` -1: seen from behind, the other way round
FEW = "nn * ts_ + 3 * ry_ <= 8"  # a large house leaves out what is hardly seen: the second armchair, the last leaf of a post, the handle in the corridor
sag_ = lambda x: f"({x}) * ({x}) / (2 * r0)"  # how far the curve has come forward, x from the middle of a flat piece
# Where things stand on the ring, in widths of a box from its middle. The royal box takes the room of ROYAL of them; what is over it is one wide box.
ROYAL = 1.7
BAY = f"(kb - (nn - 1) / 2 + (ry_ ? (kb < nn / 2 ? -{ROYAL / 2} : {ROYAL / 2}) : 0)) * st"
POST = f"(ry_ ? (kb < (nn + 2) / 2 ? kb - nn / 2 - {ROYAL / 2} : kb - 1 - nn / 2 + {ROYAL / 2}) : kb - nn / 2) * st"
BOXES = dict(many="nn * ts_", phi=BAY, wide="st", own=dict(kb="K % nn", tt="floor(K / nn)", bq="bw"))
GROUND, ROOF = {**BOXES, "many": "nn", "own": dict(kb="K", tt="0", bq="bw")}, {**BOXES, "many": "nn", "own": dict(kb="K", tt="ts_", bq="bw")}
OVER = dict(many="ry_ ? max(0, ts_ - 2) : 0", phi="0", wide=f"{ROYAL} * st", own=dict(tt="K + 2", bq="bw2"))
KING, KINGROOF = {**OVER, "many": "ry_", "own": dict(tt="0", bq="bw2")}, {**OVER, "many": "ry_", "own": dict(tt="ts_", bq="bw2")}


def flat_at(where, parts, r="r0", turn="0", **more):
    """Parts told about the middle of a box's parapet (x to the right, z towards the hall), set at every box of `where`."""
    own = {a: str(b).replace("K", "k") for a, b in where["own"].items()}
    return fan(where["many"], r, where["phi"] if turn == "0" else f"{where['phi']} + {turn}", parts, y=Y_, **own, **more)


def round_at(where, points, m, lv=MID, y="0"):
    """An outline (how far from the face of the parapet towards the wall, height) carried round one box after another, so that the curve stays true however long it is."""
    own = {a: str(b).replace("K", "i") for a, b in where["own"].items()}
    return lathe([[v("r0", a), b] for a, b in points], [0, v(Y_, y), "zc"], m, lv, sweep=where["wide"], count=where["many"], let=lets(**own, f_=where["phi"]), turn=[0, f"90 - f_ - ({where['wide']}) / 2", 0])


FREE = "!(ry_ && tt < 2 && (kb == nn / 2 || kb == nn / 2 + 1))"  # beside the royal box its pilasters stand in place of the posts
posts = lambda parts, r="r0": on(f"kb > 0 && kb < np_ - 1 && {FREE}", fan("np_ * ts_", r, POST, parts, y=Y_, kb="k % np_", tt="floor(k / np_)"))
# at each end half a post, half a lamp, within the piece: its neighbour in the ring brings the other half. `s`: 1 at the left end, where inside is to the right
halves = lambda make: [on("!(ry_ && nn == 0 && tt < 2)", fan("ts_", "r0", f"{-s} * arc_ / 2", make(s), y=Y_, tt="k")) for s in (1, -1)]


# ------------------------------------------------------------------ the parapet
PARAPET = closed([0.088, -0.14], [0.088, 0.81], [-0.02, 0.81], [0, 0.72], [0, 0.1], [-0.022, 0.085], [-0.022, 0.03], [-0.05, 0.015], [-0.05, -0.045], [-0.03, -0.055], [-0.02, -0.12], [0.0, -0.14])
REST = closed([0.13, 0.81], [0.135, 0.86], [0.1, 0.885], [-0.02, 0.89], [-0.052, 0.87], [-0.052, 0.835], [-0.03, 0.81])
SCROLL_Y, HALF_AT = 0.42, 0.42  # each half of the scroll lies on the curve about its own middle, or its end would sink into the wall


def ribs(where, many, y, high, z, deep=0.02):
    """Small upright ribs in a row: one pleated strip bent to the curve, its hollows behind the face of the wall."""
    pts = [((q + a) / many - 0.5, z + b) for q in range(many) for a, b in ((0.2, -0.03), (0.22, deep / 2), (0.78, deep / 2), (0.8, -0.03))]
    return flat_at(where, [shell(len(pts), [[f"bq * {R4(c)}", h, f"{R4(b)} + qs_ * {round(c * c, 5)}"] for h in (y, R4(y + high)) for c, b in pts], 0.004, [0, 0, 0], "gilt", NEAR, flat=True, hide=["back", "left", "right", "top", "bottom"])], qs_="bq * bq / (2 * r0)")


half_scroll = lambda where, s: flat_at(where, [scroll(SCROLL_Y, s < 0, -HALF_AT, bent=True), carved("gilt_scroll", CARD_SCROLL[0] - HALF_AT, CARD_SCROLL[1] - HALF_AT, R4(SCROLL_Y + CARD_SCROLL[2]), R4(CARD_SCROLL[3] - CARD_SCROLL[2]), 0.06, s)], turn=f"{s} * hx_", hx_=f"atan2({HALF_AT}, r0)")
WIDE_X = "(bq / 2 - 0.36)"  # in a wide box a palmette fills what the scroll leaves free at each side
palmettes = lambda where: on("bq > 2.35", [flat_at(where, [scallop(0, SCROLL_Y - 0.01, 0.16, 0.12), spread(0, SCROLL_Y, 0.38, 0.05, body=0.075)], turn=f"{s} * atan2({WIDE_X}, r0)") for s in (1, -1)])
parapet = lambda where, medallion=True: [
    round_at(where, PARAPET, "front", MID), round_at(where, REST, "velvet", MID), round_at({**where, "wide": f"(0.98 * {where['wide']})"}, closed([0.08, -0.13], [0.1, -0.13], [0.1, 0.82], [0.08, 0.82]), "lining", MID),
    round_at(where, closed([0.004, 0.115], [-0.02, 0.112], [-0.034, 0.098], [-0.03, 0.082], [0.004, 0.08]), "gilt", MID), round_at(where, closed([0.004, 0.725], [-0.012, 0.722], [-0.02, 0.712], [-0.012, 0.702], [0.004, 0.698]), "gilt", NEAR),
    ribs(where, 24, 0.733, 0.07, 0.014, 0.03), round_at(where, closed([0.004, 0.795], [-0.032, 0.795], [-0.026, 0.742], [0.004, 0.742]), "gilt", [1, 2]), flat_at(where, [[{**q, "levels": MID} if q["material"] == "medal" else q for q in flat_list(cartouche(SCROLL_Y))], carved("gilt_medal", *CARD_MEDAL[:2], R4(SCROLL_Y + CARD_MEDAL[2]), R4(CARD_MEDAL[3] - CARD_MEDAL[2]), 0.065)]) if medallion else [], half_scroll(where, 1), half_scroll(where, -1), palmettes(where),
    # seen from afar
    round_at(where, closed([0.1, -0.14], [0.1, 0.84], [-0.02, 0.84], [-0.02, -0.14]), "front", FAR), round_at(where, closed([0.1, 0.89], [-0.045, 0.89], [-0.045, 0.8]), "velvet", FAR), round_at(where, closed([0.0, 0.49], [-0.05, 0.47], [-0.05, 0.37], [0.0, 0.35]), "gilt", FAR)]

# ------------------------------------------------------------------ the lamp over each post: an acanthus, five arms that swing down and up again, candles with their flames of glass
ARMS = (-84, -42, 0, 42, 84)
ARM = ((0.0, 0.12, 0.0135), (0.03, 0.082, 0.013), (0.075, 0.06, 0.0125), (0.125, 0.068, 0.012), (0.16, 0.104, 0.011), (0.17, 0.142, 0.0105), (0.17, 0.148, 0.036), (0.17, 0.158, 0.037))
arm_pt = lambda a, r, y, x=0.0: [R4(x + r * si(a)), y, R4(0.095 + r * co(a) * 0.9)]


def lamp_(arms, x=0.0):
    """Stem, hub and arms with their candles; the acanthus behind comes apart."""
    return [skin([[x, 0.33, 0.012], [x, 0.22, 0.022], [x, 0.15, 0.045], [x, 0.115, 0.095]], [[0.012, 0.012], [0.024, 0.02], [0.018, 0.016], [0.014, 0.014]], [0, 0, 0], "gilt", NEAR, around=8, steps=1, hide=["bottom", "top"]),
            skin([[x, 0.045, 0.095], [x, 0.075, 0.095], [x, 0.11, 0.095], [x, 0.145, 0.095]], [[0.008, 0.008], [0.026, 0.026], [0.036, 0.036], [0.014, 0.014]], [0, 0, 0], "gilt", NEAR, around=8, steps=1),
            *[skin([arm_pt(a, r, y, x) for r, y, _ in ARM], [[q, q] for _, _, q in ARM], [0, 0, 0], "gilt", NEAR, around=8, steps=1, hide=["bottom"]) for a in arms],
            *[skin([arm_pt(a, 0.17, y, x) for y in (0.155, 0.228, 0.234, 0.268, 0.326)], [[q, q] for q in (0.0125, 0.0125, 0.009, 0.0215, 0.002)], [0, 0, 0], "bulb_flame", NEAR, around=8, steps=1, hide=["bottom", "top"]) for a in arms]]


lamp = [great_leaf(0, 0.29, 0.006, 0.33), *lamp_(ARMS), carved("gilt_lamp", *CARD_LAMP, 0.08), carved("gilt_flames", *CARD_LAMP, 0.2, m="bulb_flame")]
half_lamp = lambda s: [leaf(R4(s * 0.048), 0.29, 90 - s * 76, 0.165, 0.11, -s * 75, z=0.006, out=0.03, lift=0.03, lobes=1), leaf(R4(s * 0.05), 0.29, 90 - s * 24, 0.24, 0.11, -s * 58, z=0.012, out=0.03, lift=0.03, lobes=2), leaf(R4(s * 0.047), 0.29, 90, 0.33, 0.09, 0, z=0.018, out=0.035, lift=0.045, lobes=3),
                       *lamp_((s * 14, s * 49, s * 84), R4(s * 0.04)), carved("gilt_lamp_half", 0, *CARD_LAMP[1:], 0.08, s), carved("gilt_flames_half", 0, *CARD_LAMP[1:], 0.2, s, "bulb_flame")]

# ------------------------------------------------------------------ the posts, what hangs between them, the soffit
foot_ = curved([(-0.05, 0), (0.075, 0), (0.085, 0.05, 0.02), (0.03, 0.1, 0.03), (0.015, 0.2), (-0.05, 0.2)], 2)
def capital(y, half, high, s=0):
    """The head of a post: ring, hollow, slab in two steps, mitred round its shaft, and a leaf in front. `s`: of a half post at an end, the side where the piece goes on."""
    line = [[-0.012, 0]] + [[R4(half * (b - 1)), R4(high * a)] for a, b in ((0, 1.24), (0.12, 1.24), (0.121, 1.06), (0.4, 1.14), (0.7, 1.52), (0.8, 1.6), (0.801, 1.82), (1, 1.82))] + [[-0.012, high]]
    a, z0, z1 = half - 0.003, R4(-0.1 + half - 0.003), R4(-0.1 - half + 0.003)
    path = [[-a, 0, z0], [a, 0, z0], [a, 0, z1], [-a, 0, z1], [-a, 0, z0]] if not s else [[0.003, 0, z0], [a, 0, z0], [a, 0, z1]] if s > 0 else [[-a, 0, z1], [-a, 0, z0], [-0.003, 0, z0]]
    return [part("tube", "gilt", NEAR, [0, y, 0], points=line, path=path), leaf(R4(s * 0.026), 0, 90, R4(high * 0.8), 0.044 if s else R4(half * 1.5), 0, z=0.0, out=0.02, lift=0.03, rows=4, at=(0, f"{y} + {R4(high * 0.06)}", R4(-0.1 + half * 1.1)))]


post = [box(0.1, f"{HEAD} - 0.88", 0.1, [0, 0.88, -0.1], "front", MID, hide="top bottom"), box(0.1, f"{HEAD} - 0.88", 0.1, [0, 0.88, -0.1], "front", FAR, hide="top bottom back"),
        prism(0.108, foot_, [0, 0.885, -0.08], "gilt", NEAR, turn=[0, -90, 0]), capital(f"{HEAD} - 0.15", 0.053, 0.15), *[leaf_knot(0, R4(1.95 - 0.2 * q), -0.054, 0.2, R4(0.115 - 0.009 * q)) for q in range(3)], on(FEW, leaf_knot(0, 1.35, -0.054, 0.2, 0.088)), carved("gilt_post", *CARD_POST, 0.88, f"{HEAD} - 0.88", -0.03)]
half_knot = lambda s, y, wide: [leaf(R4(s * 0.023), y, -90 + s * 34, 0.144, R4(wide * 0.42), -s * 34, z=-0.054, out=0.016, rows=3), leaf(R4(s * 0.024), R4(y + 0.01), -90, 0.216, R4(wide * 0.4), 0, z=-0.046, out=0.02, rows=4)]
half_post = lambda s: [box(0.05, f"{HEAD} - 0.88", 0.1, [s * 0.025, 0.88, -0.1], "front", ALL, hide="top bottom"), prism(0.05, foot_, [s * 0.029, 0.885, -0.08], "gilt", NEAR, turn=[0, -90, 0]), capital(f"{HEAD} - 0.15", 0.053, 0.15, s),
                       *[half_knot(s, R4(1.95 - 0.2 * q), R4(0.115 - 0.009 * q)) for q in range(3)], on(FEW, half_knot(s, 1.35, 0.088)), carved("gilt_post_half", 0, CARD_POST[1], 0.88, f"{HEAD} - 0.88", -0.03, s)]
LOBES = 5
LW, FALL, BOW = f"((bq - 0.12) / {LOBES})", 0.165, 0.09  # how wide a swag is; how far it hangs at its sides; how much deeper in its middle
FOLDS_AT = (0, 0.02, 0.08, 0.2, 0.295, 0.333, 0.371, 0.5, 0.629, 0.667, 0.705, 0.8, 0.92, 0.98, 1)  # across a swag: closer at its sides, where the edge is steep, and beside its creases at every third
SWAG_AT = [(q, u) for q in range(LOBES) for u in FOLDS_AT[:-1]] + [(LOBES - 1, 1)]
hang = lambda u: R4(FALL + BOW * math.sqrt(max(0, 1 - (2 * u - 1) ** 2)))  # the edge of a swag, u from 0 at one side to 1 at the other
swag_x = lambda q, u: f"{LW} * {R4(q + u - LOBES / 2)}"
fold_ = lambda u, low: R4(0.024 + low * (0.03 * si(180 * u) + 0.05 * abs(math.sin(3 * math.pi * u)) ** 0.75))  # how far the cloth stands out there
net_ = lambda rows_: [[swag_x(q, u), f"{HEAD} - {R4(hang(u) * share + more)}", R4(fold_(u, low) + z)] for share, more, low, z in rows_ for q, u in SWAG_AT]
valance = [shell(len(SWAG_AT), net_(((1, 0, 1, 0), (0.55, 0, 0.8, 0), (0, 0, 0.35, 0))), 0.006, [0, 0, -0.165], "velvet", NEAR, steps=1, hide=["top", "left", "right", "bottom"]), shell(len(SWAG_AT), net_(((1, 0.012, 1, 0.007), (1, -0.012, 1, 0.007))), 0.006, [0, 0, -0.165], "gilt_thread", NEAR, steps=1, hide=["left", "right", "back"]),
           shell(len(SWAG_AT), net_(((1, 0.07, 1, 0.002), (1, 0, 1, 0))), 0.006, [0, 0, -0.164], "gilt_fringe", NEAR, steps=1, grain="y", hide=["top", "bottom", "left", "right"]),
           box("bq - 0.1", 0.17, 0.02, [0, f"{HEAD} - 0.17", -0.15], "velvet", MIDONLY, hide="left right top bottom"), box("bq - 0.1", 0.085, 0.02, [0, f"{HEAD} - 0.255", -0.148], "gilt_fringe", [1, 2], hide="left right top bottom"),
           box("bq - 0.1", 0.17, 0.02, [0, f"{HEAD} - 0.17", -0.16], "velvet", FAR, hide="left right top bottom")]
soffit = lambda where: [round_at(where, closed([0.0, -0.16], [0.24, -0.16], [0.24, -0.13], [0.0, -0.13]), "front", MID, y="rise")]

# ------------------------------------------------------------------ inside a box
DOOR = 0.42
TOP_ = "(rise - 0.139)"
OUT = lambda where: f"((r0 + d) * cos(({where['wide']}) / 2))"  # the outer wall is flat behind each box, its corners on the circle of the outside
WALLS = lambda half, thick, z, m, lv=ALL, top=TOP_: prism(thick, [[f"0 - {half}", -0.14], [half, -0.14], [half, top], [f"0 - {half}", top]], [0, 0, z], m, lv, holes=[[[-DOOR, 0.02], [DOOR, 0.02], [DOOR, 1.98], [-DOOR, 1.98]]])
leaf_ = [box(2 * DOOR - 0.008, 1.955, 0.04, [0, 0.022, 0.05], "leaf_paint", MID), *[q for y, high in ((0.2, 0.7), (1.03, 0.82)) for q in (box(0.58, high, 0.014, [0, y, 0.076], "front", NEAR, hide="back"), box(0.5, R4(high - 0.08), 0.012, [0, R4(y + 0.04), 0.087], "leaf_paint", NEAR, hide="back"), box(0.4, R4(high - 0.18), 0.014, [0, R4(y + 0.09), 0.097], "front", NEAR, hide="back"))],
         box(0.045, 0.17, 0.008, [0.355, 0.9, 0.074], "gilt", NEAR, hide="back"), skin([[0.355, 0.98, q] for q in (0.075, 0.095, 0.11, 0.13, 0.138)], [[0.011, 0.011], [0.01, 0.01], [0.025, 0.025], [0.025, 0.025], [0.008, 0.008]], [0, 0, 0], "gilt", NEAR, around=8, steps=1, hide=["bottom"]), {**box(0.045, 0.045, 0.05, [0.355, 0.96, 0.005], "gilt", NEAR, hide="front"), "when": FEW}]


def floor_(where, y, high, near, back, m, lv=MID):
    """A floor that follows the parapet in front and the flat wall behind."""
    half = f"({where['wide']}) / 2"
    ring = lambda c: [f"(r0 + {near}) * sin({half} * {c})", f"(r0 + {near}) * cos({half} * {c}) - r0"]
    return flat_at(where, [prism(high, [ring(-0.98), ring(-0.33), ring(0.33), ring(0.98), [f"(r0 + d - {back}) * sin({half} * 0.985)", f"(r0 + d - {back}) * cos({half}) - r0"], [f"0 - (r0 + d - {back}) * sin({half} * 0.985)", f"(r0 + d - {back}) * cos({half}) - r0"]], [0, R4(y + high / 2), 0], m, lv, turn=[-90, 0, 0])])


def room(where, half, door, top=TOP_):
    """Floor, back wall with its door cased on both sides, the ceiling of what is below."""
    a, b = DOOR - 0.015, DOOR + 0.1
    casing = lambda z, lv: prism(0.035, [[b, 0], [b, 2.05], [-b, 2.05], [-b, 0], [-a, 0], [-a, 1.955], [a, 1.955], [a, 0]], [0, 0, z], "front", lv)
    return [floor_(where, -0.02, 0.02, 0.05, 0.08, "carpet_wine"), floor_(where, -0.16, 0.14, 0.05, 0.06, "front"), floor_(where, -0.16, 0.16, 0.07, 0.05, "carpet_wine", FAR),
            flat_at(where, [WALLS(f"({half} - 0.08 * tan(({where['wide']}) / 2))", 0.08, 0.04, "front", top=top), WALLS(f"({half} - 0.03 - 0.1 * tan(({where['wide']}) / 2))", 0.02, 0.09, "lining", MID, top=top), casing(0.115, MID), casing(-0.012, NEAR), box(1.12, 0.05, 0.06, [0, 2.05, 0.125], "front", NEAR, hide="back"),
                            box(f"2 * ({half} - 0.08)", f"{top} + 0.14", 0.01, [0, -0.14, 0.098], "lining", FAR, hide="back left right top bottom"), box(1.0, 2.0, 0.01, [0, 0.02, 0.112], "leaf_paint", FAR, hide="back left right top bottom")], r=OUT(where)),
            moves_(door, flat_at(where, leaf_, r=OUT(where)))]


partition = [box(0.07, f"{HEAD}", "d - 0.17", [0, 0, "0 - (d - 0.17) / 2 - 0.13"], "lining", ALL, hide="top bottom")]


def armchair(x, z):
    """Curved armchair of photograph 4: painted frame, back with a hollow top rail, arms that run down into the front legs and roll over at their ends."""
    back = curved([(-0.2, 0.42), (0.2, 0.42), (0.25, 0.965, 0.03), (0.14, 0.94), (0.0, 0.93), (-0.14, 0.94), (-0.25, 0.965, 0.03)], 2)
    side = acw_([(-0.27, 0), (-0.235, 0), (-0.19, 0.36), (0.165, 0.36), (0.18, 0), (0.21, 0), (0.205, 0.4), (0.17, 0.55), (0.2, 0.63), (0.235, 0.655), (0.22, 0.7), (0.17, 0.705), (0.0, 0.7), (-0.235, 0.73), (-0.225, 0.69), (0.0, 0.665), (0.14, 0.655), (0.13, 0.56), (0.165, 0.41), (-0.22, 0.42)])
    out = [box(0.46, 0.09, 0.42, [0, 0.4, 0.0], "velvet", NEAR), prism(0.03, back, [0, 0, -0.17], "front", NEAR, holes=[[[-0.165, 0.52], [0.165, 0.52], [0.2, 0.885], [-0.2, 0.885]]], turn=[-7, 0, 0]), prism(0.045, [[-0.17, 0.515], [0.17, 0.515], [0.205, 0.89], [-0.205, 0.89]], [0, 0, -0.17], "velvet", NEAR, turn=[-7, 0, 0]),
           *[prism(0.032, side, [s * 0.236, 0, 0], "front", NEAR, turn=[0, -90, 0]) for s in (1, -1)], prism(0.46, [[-0.22, 0.37], [0.2, 0.37], [0.2, 0.49], [-0.13, 0.49], [-0.19, 0.9], [-0.25, 0.9]], [0, 0, 0], "velvet", MIDONLY, turn=[0, -90, 0]), box(0.5, 0.06, 0.05, [0, 0.89, -0.215], "front", MIDONLY, hide="bottom")]
    return shifted_(x, 0, z, out)


CHAIRS = [armchair(-0.42, -0.62), on(FEW, armchair(0.42, -0.62))]

# ------------------------------------------------------------------ the cornice over the last storey, the ends, the wall under the first
crown = lambda where: [round_at(where, closed([-0.05, -0.02], ["d", -0.02], ["d", 0.3], [-0.12, 0.3], [-0.12, 0.25], [-0.09, 0.22], [-0.03, 0.2], [-0.02, 0.06], [-0.05, 0.04]), "front", ALL, y="-0.14"),
                       round_at(where, closed([-0.012, 0.075], [-0.034, 0.07], [-0.04, 0.056], [-0.012, 0.05]), "gilt", NEAR, y="-0.14"), round_at(where, closed([-0.11, 0.29], [-0.135, 0.285], [-0.14, 0.27], [-0.11, 0.26]), "gilt", NEAR, y="-0.14"), ribs(where, 20, -0.05, 0.095, 0.03, 0.04), round_at(where, closed([-0.015, 0.035], [-0.05, 0.035], [-0.045, -0.04], [-0.015, -0.04]), "gilt", [1, 2])]
ends = [q for s in (1, -1) for q in (fan("1", "r0", f"{-s} * arc_ / 2", [box(0.03, "h_ - 0.012", "d - 0.145", [s * 0.015, 0, "0 - (d - 0.145) / 2 - 0.14"], "front", ALL, hide="bottom")], y="0"),
                                     fan("ts_", "r0", f"{-s} * arc_ / 2", [box(0.05, 0.945, 0.06, [s * 0.025, -0.14, -0.115], "front", MID, hide="bottom"), box(0.018, HEAD, "d - 0.24", [s * 0.036, 0, "0 - (d - 0.24) / 2 - 0.145"], "lining", ALL, hide="top bottom")], y=Y_, tt="k"))]
EDGE = "(bq / 2 - 0.16)"
frame_pt = lambda c, y: [f"{EDGE} * {R4(c)}", y, f"{sag_(EDGE)} * {R4(c * c)}"]
FRAME = [frame_pt(c, "0.2 - lift") for c in (-1, -0.5, 0, 0.5, 1)] + [frame_pt(c, "-0.24") for c in (1, 0.5, 0, -0.5, -1)] + [frame_pt(-1, "0.2 - lift")]
base = lambda where: [round_at(where, closed([0.03, "0 - lift"], ["d", "0 - lift"], ["d", -0.14], [0.03, -0.14]), "front", ALL), round_at(where, closed([0.0, "0 - lift"], [0.05, "0 - lift"], [0.05, "0.12 - lift"], [0.018, "0.12 - lift"], [0.0, "0.1 - lift"]), "front", NEAR),
                      on("lift > 0.5", flat_at(where, [rod(0.012, FRAME, "gilt", (0, 0, -0.018), NEAR), rod(0.016, [FRAME[q] for q in (0, 2, 4, 5, 7, 9, 10)], "gilt", (0, 0, 0.02), MIDONLY)]))]

# ------------------------------------------------------------------ balconies: rows of seats on steps in place of the boxes
seat_line = curved([(-0.09, 0.36), (0.38, 0.38, 0.03), (0.4, 0.47, 0.04), (0.02, 0.45, 0.03), (-0.035, 0.6), (-0.1, 0.96, 0.03), (-0.165, 0.94, 0.02), (-0.14, 0.7)], 3)
seat_ = [prism(0.47, seat_line, [0, 0, 0], "velvet", NEAR, turn=[0, -90, 0]), prism(0.47, [[-0.09, 0.36], [0.4, 0.38], [0.4, 0.47], [0.0, 0.46], [-0.1, 0.96], [-0.165, 0.94]], [0, 0, 0], "velvet", MIDONLY, turn=[0, -90, 0])]
arm_ = [prism(0.045, curved([(-0.12, 0), (0.1, 0), (0.08, 0.4), (0.34, 0.56, 0.05), (0.33, 0.62, 0.03), (-0.1, 0.63)], 2), [0, 0, 0], "leaf_paint", NEAR, turn=[0, -90, 0])]
STEP_Y = f"{Y_} + 0.2 * kr"
rows = [  # the rows in front run from end to end; the last one leaves the doors free
    *[fan(f"({many}) * nf_ * ts_", "r0 + 0.95 + rw * kr", f"(kc - ({many} - 1) / 2) * rowarc_ / ns", what, y=STEP_Y, kc=f"k % ({many})", kr=f"floor(k / ({many})) % nf_", tt=f"floor(k / (({many}) * nf_))") for many, what in (("ns", seat_), ("(ns + 1)", arm_))],
    *[on("nb_ > 0 && nn > 1", fan(f"(nn - 1) * ({many}) * ts_", "rl_", f"(kb + 1 - nn / 2) * st + (kc - ({many} - 1) / 2) * sa_", what, y=STEP_Y, kc=f"k % ({many})", kb=f"floor(k / ({many})) % max(1, nn - 1)", kr="nr - 1", tt=f"floor(k / (({many}) * max(1, nn - 1)))")) for many, what in (("max(1, nb_)", seat_), ("(nb_ + 1)", arm_))],
    *[on("nh_ > 0", fan(f"2 * ({many}) * ts_", "rl_", f"(kb == 0 ? -1 : 1) * (arc_ / 2 - (kc + {start}) * sa_)", what, y=STEP_Y, kc=f"k % ({many})", kb=f"floor(k / ({many})) % 2", kr="nr - 1", tt=f"floor(k / (2 * ({many})))")) for many, what, start in (("max(1, nh_)", seat_, 0.67), ("(nh_ + 1)", arm_, 0.17))],
    *[on(f"nr > {q}", floor_(BOXES, 0, R4(0.2 * q), f"0.48 + rw * {q}", 0.09, "carpet_wine")) for q in (1, 2, 3)]]

# ------------------------------------------------------------------ the royal box: two storeys high between pilasters, a crowned canopy, curtains tied back, a lustre. Its front is straight.
KX, TOP2, FZ = "(fw_ / 2 - 0.25)", "(2 * rise - 0.7)", "fz_"  # where its pilasters stand; the underside of its beam; its front, before the curve of the ring; fw_ is how wide it is there
MORE, SIDE = "(nn > 0 ? 0.06 : 0)", "(nn > 0 ? 0 : 0.29 * tan(0.85 * st) - 0.012)"  # how far its beam may reach over the boxes beside it; what closes it at the sides where it stands alone
cloth_ = lambda path, rings, folds, around, **k: skin(path, rings, [0, 0, 0], "velvet", MID, folds=folds, around=around, **k)
curtain = lambda s: [cloth_([[f"{s} * fw_ * {a}", y, f"{FZ} - {R4(z)}"] for a, y, z in ((0.06, f"{TOP2} - 0.02", 0.16), (0.17, f"{TOP2} - 0.35", 0.13), (0.28, f"{TOP2} - 1.0", 0.13), (0.345, "1.66", 0.14), (0.35, "1.34", 0.14), (0.345, "0.86", 0.13))],
                            [[0.24, 0.06, 0.05, 0.5], [0.27, 0.075, 0.06, 0.6], [0.2, 0.085, 0.06, 0.65], [0.08, 0.07, 0.06, 0.6], [0.12, 0.075, 0.06, 0.7], [0.15, 0.085, 0.07, 0.75]], 9, 32, steps=3),
                     skin([[f"{s} * fw_ * 0.346", 1.55, f"{FZ} - 0.14"], [f"{s} * fw_ * 0.346", 1.6, f"{FZ} - 0.14"], [f"{s} * fw_ * 0.346", 1.65, f"{FZ} - 0.14"]], [[0.085, 0.078, 0.07], [0.1, 0.09, 0.08], [0.085, 0.078, 0.07]], [0, 0, 0], "gilt", NEAR, around=16, steps=1)]
swag = lambda x, wide, y, drop: cloth_([[f"fw_ * {R4(x + wide * a)}", f"{TOP2} - {R4(y + drop * b)}", f"{FZ} - {c}"] for a, b, c in ((-1, 0, 0.09), (-0.55, 0.72, 0.06), (0, 1, 0.045), (0.55, 0.72, 0.06), (1, 0, 0.09))],
                                       [[0.05, 0.04, 0.03, 0.3], [0.13, 0.06, 0.03, 0.6], [0.17, 0.07, 0.03, 0.7], [0.13, 0.06, 0.03, 0.6], [0.05, 0.04, 0.03, 0.3]], 8, 24, steps=3)
CY, CZ = f"({TOP2} + 0.62)", f"({FZ} + 0.02)"
up_cy, in_cz = (lambda y: f"{CY} + {R4(y)}"), (lambda z: f"{CZ} + {R4(z)}")
regalia = [lathe(closed([0.27, 0], [0.3, 0.02], [0.285, 0.05], [0.3, 0.11], [0.27, 0.12]), [0, CY, CZ], "gilt", NEAR), lathe([[0.265, 0.02], [0.265, 0.1], [0.2, 0.2], [0, 0.22]], [0, CY, CZ], "velvet", NEAR),
           *[skin([[R4(r * si(a)), up_cy(y), in_cz(r * co(a))] for r, y in ((0.28, 0.1), (0.335, 0.2), (0.32, 0.31), (0.2, 0.395), (0.02, 0.385))], [[0.028, 0.012], [0.024, 0.012], [0.022, 0.012], [0.02, 0.012], [0.016, 0.01]], [0, 0, 0], "gilt", NEAR, around=8, steps=1) for a in range(0, 360, 45)],
           *[skin([[R4(0.295 * si(a)), up_cy(0.1), in_cz(0.295 * co(a))], [R4(0.305 * si(a)), up_cy(0.17), in_cz(0.305 * co(a))], [R4(0.3 * si(a)), up_cy(0.25), in_cz(0.3 * co(a))]], [[0.03, 0.01], [0.05, 0.014], [0.004, 0.004]], [0, 0, 0], "gilt", NEAR, around=8, steps=1) for a in range(22, 360, 45)],
           ball(0.045, [0, up_cy(0.425), CZ], "gilt", NEAR), skin([[0, up_cy(y), CZ] for y in (0.0, 0.11, 0.2, 0.31, 0.4)], [[q, q] for q in (0.29, 0.29, 0.34, 0.31, 0.1)], [0, 0, 0], "gilt", [1, 2], around=16, steps=1, hide=["bottom"])]
LUSTRE = f"({TOP2} - 1.0)"
lustre = [rod(0.008, [[0, 0.3, 0], [0, 0.98, 0]], "gilt", at=(0, LUSTRE, -0.9), lv=NEAR), lathe([[0, 0], [0.05, 0.02], [0.03, 0.08], [0.06, 0.14], [0.02, 0.24], [0, 0.32]], [0, LUSTRE, -0.9], "glass_lens_clear", NEAR),
          *[rod(0.007, [[R4(0.03 * si(a)), 0.1, R4(0.03 * co(a))], [R4(0.14 * si(a)), 0.04, R4(0.14 * co(a))], [R4(0.23 * si(a)), 0.12, R4(0.23 * co(a))]], "gilt", at=(0, LUSTRE, -0.9), lv=NEAR) for a in range(0, 360, 45)],
          *[skin([[R4(0.23 * si(a)), f"{LUSTRE} + {y}", R4(-0.9 + 0.23 * co(a))] for y in (0.12, 0.2, 0.225, 0.28)], [[0.012, 0.012], [0.012, 0.012], [0.021, 0.021], [0.002, 0.002]], [0, 0, 0], "bulb_flame", NEAR, around=8, steps=1) for a in range(0, 360, 45)], skin([[0, f"{LUSTRE} + {y}", -0.9] for y in (0.02, 0.12)], [[0.06, 0.06], [0.23, 0.23]], [0, 0, 0], "gilt", MIDONLY, around=16, steps=1), *[box(0.02, 0.12, 0.02, [R4(0.21 * si(a)), f"{LUSTRE} + 0.14", R4(-0.9 + 0.21 * co(a))], "bulb_flame", MIDONLY, hide="bottom") for a in range(30, 390, 60)]]
KL = 7
KLW = f"((2 * {KX} - 0.36) / {KL})"
GATE, GH = 0.8, 2.25
GATED = "(lift >= 2.7 && fw_ > 2.8)"
BACK_Z = "(r0 - (r0 + d) * cos(0.85 * st))"
WAY = f"({FZ} - {BACK_Z} - 0.04)"  # the passage under it, from front to back
gate_wall = lambda z, half: prism(0.2, [[f"0 - {half}", 0], [half, 0], [half, "lift - 0.14"], [f"0 - {half}", "lift - 0.14"]], [0, "0 - lift", z], "front", ALL, holes=[[[-GATE, 0.004], [GATE, 0.004], [GATE, GH], [-GATE, GH]]])
DROP = [leaf_knot(0, R4(-0.32 * q), 0.0, 0.32, R4(0.24 - 0.018 * q)) for q in range(6)]  # down each of its pilasters
STAR = [scallop(0, 0.5, 0.42, 0.27, z=0.0, at=(0, 0, f"{FZ} + 0.06")), *[leaf(0, 0.52, a, 0.3, 0.11, c, at=(0, 0, f"{FZ} + 0.055")) for a, c in ((-8, 50), (188, -50), (-50, 40), (230, -40))]]  # on the hanging of the royal box
gate_leaf = lambda s: [box(GATE - 0.004, GH - 0.02, 0.05, [f"{s} * {GATE / 2}", "0.01 - lift", f"{FZ} - 0.16"], "leaf_paint", ALL), rod(0.012, [[0, 0, 0], [0, 0, 0.05], [0, 0.3, 0.05], [0, 0.3, 0]], "gilt", at=(f"{s} * 0.09", "0.9 - lift", f"{FZ} - 0.135"), lv=NEAR),
                       *[box(R4(GATE - 0.24 - less), R4(high - less), 0.014, [f"{s} * {GATE / 2}", f"{R4(y + less / 2)} - lift", f"{FZ} - {z}"], m, NEAR, hide="back") for y, high in ((0.2, 0.55), (0.9, 1.15)) for less, z, m in ((0, 0.128, "front"), (0.12, 0.116, "leaf_paint"))]]
gate = flat_at(KING, [gate_wall(f"{FZ} - 0.1", "(fw_ / 2)"), gate_wall(f"{BACK_Z} + 0.1", "(wb2 - 0.03)"), *[box(0.12, GH, WAY, [f"{s} * {GATE + 0.06}", "0 - lift", f"{FZ} - {WAY} / 2 - 0.02"], "front", MID, hide="bottom") for s in (1, -1)], box(2 * GATE + 0.24, 0.1, WAY, [0, f"{GH} - lift", f"{FZ} - {WAY} / 2 - 0.02"], "front", MID),
                      *[q for s in (1, -1) for q in (box(0.3, GH, 0.1, [f"{s} * {GATE + 0.16}", "0 - lift", f"{FZ} + 0.05"], "front", MID, hide="bottom back"), box(0.36, 0.22, 0.14, [f"{s} * {GATE + 0.16}", "0 - lift", f"{FZ} + 0.06"], "front", NEAR, hide="bottom back"), box(0.36, 0.1, 0.14, [f"{s} * {GATE + 0.16}", f"{GH} - 0.1 - lift", f"{FZ} + 0.06"], "gilt", NEAR, hide="back"))],
                      box(2 * GATE + 0.7, 0.16, 0.12, [0, f"{GH} - lift", f"{FZ} + 0.06"], "front", MID, hide="back"), box(2 * GATE + 0.86, 0.06, 0.2, [0, f"{GH} + 0.16 - lift", f"{FZ} + 0.09"], "gilt", MID, hide="back"),
                      moves_("gate0", gate_leaf(1)), moves_("gate1", gate_leaf(-1))])
royal = [on(f"!({GATED})", base(KING)), on(GATED, gate), room(KING, "wb2", "rdoor", "(2 * rise - 0.139)"),
         flat_at(KING, [
             # the parapet, and the cloth that hangs over it
             box("fw_", 1.0, 0.12, [0, -0.14, f"{FZ} - 0.06"], "front", ALL, hide="bottom"), box("fw_", 0.12, f"{FZ} + 0.1", [0, -0.14, f"({FZ} - 0.1) / 2"], "front", ALL), box("fw_ - 0.1", 0.07, 0.2, [0, 0.85, f"{FZ} - 0.05"], "velvet", MID, round=0.02),
             skin([[f"{KLW} * (j + 0.5 - {KL / 2})", y, f"{FZ} + 0.012"] for y in (0.88, 0.8, 0.45, 0.24, 0.16, 0.11)], [[f"{KLW} * 0.5", 0.03, 0.01, 0.15], [f"{KLW} * 0.5", 0.035, 0.01, 0.3], [f"{KLW} * 0.51", 0.045, 0.01, 0.45], [f"{KLW} * 0.51", 0.05, 0.01, 0.45], [f"{KLW} * 0.36", 0.045, 0.01, 0.4], [f"{KLW} * 0.08", 0.03, 0.01, 0.2]], [0, 0, 0], "velvet", NEAR, count=KL, folds=8, around=24, steps=1),
             box(f"2 * {KX} - 0.36", 0.7, 0.03, [0, 0.16, f"{FZ} + 0.02"], "velvet", [1, 2], hide="back"),
             shell(8 * KL + 1, [[f"{KLW} * {R4(q + 0.5 - 0.5 * co(22.5 * s) - KL / 2)}", R4(0.235 - 0.12 * si(22.5 * s) - low), f"{FZ} + {R4(0.03 + 0.02 * si(22.5 * s) + low * 0.1)}"] for low in (0.075, 0) for q, s in [(q, s) for q in range(KL) for s in range(8)] + [(KL - 1, 8)]], 0.006, [0, 0, 0], "gilt_fringe", NEAR, steps=1, grain="y", hide=["top", "bottom", "left", "right"]),
             box(f"2 * {KX} - 0.36", 0.08, 0.01, [0, 0.12, f"{FZ} + 0.045"], "gilt_fringe", [1, 2], hide="back left right top bottom"), {**carved("gilt_star", *CARD_STAR[:2], CARD_STAR[2], R4(CARD_STAR[3] - CARD_STAR[2]), f"{FZ} + 0.06"), "levels": [1, 2]},
             *STAR,
             *[box(f"0.1 + {SIDE}", f"{TOP2} + 0.7", 0.1, [f"{s} * (fw_ / 2 - 0.05 + {SIDE} / 2)", -0.14, f"{FZ} - 0.09"], "front", MID, hide="bottom") for s in (1, -1)],
             # pilasters, their drops and capitals, the beam with its frieze
             *[q for s in (1, -1) for q in (box(0.34, f"{TOP2} + 0.14", 0.2, [f"{s} * {KX}", -0.14, f"{FZ} - 0.02"], "front", ALL, hide="top bottom"), box(0.42, 0.14, 0.28, [f"{s} * {KX}", 0.8, f"{FZ} - 0.02"], "gilt", MID), box(0.44, 0.2, 0.3, [f"{s} * {KX}", f"{TOP2} - 0.2", f"{FZ} - 0.02"], "gilt", [1, 2], hide="top"),
                                               skin([[f"{s} * {KX}", f"{TOP2} - {R4(0.26 * (1 - a))}", f"{FZ} - 0.02"] for a in (0, 0.12, 0.2, 0.6, 0.82, 0.84, 1)], [[R4(0.175 * a), R4(0.106 * a)] for a in (1.0, 1.1, 1.02, 1.08, 1.3, 1.4, 1.4)], [0, 0, 0], "gilt", NEAR, square=1, around=16, steps=1),
                                               *[leaf(0, 0, a, 0.2, 0.1, c, at=(f"{s} * {KX}", f"{TOP2} - 0.24", f"{FZ} + 0.08"), lift=0.05) for a, c in ((65, 20), (115, -20), (90, 0))],
                                               *[{**k, "at": [f"{s} * {KX}", f"{TOP2} - 0.42", f"{FZ} + 0.082"]} for k in flat_list(DROP)], {**carved("gilt_drop", *CARD_DROP[:2], f"{TOP2} - {R4(0.42 - CARD_DROP[2])}", R4(CARD_DROP[3] - CARD_DROP[2]), f"{FZ} + 0.1"), "at": [f"{s} * {KX}", f"{TOP2} - {R4(0.42 - CARD_DROP[2])}", f"{FZ} + 0.1"]})],
             box(f"fw_ + {MORE}", 0.52, f"{FZ} + 0.3", [0, TOP2, f"({FZ} - 0.1) / 2"], "front", ALL), box(f"fw_ + {MORE} * 2", 0.06, f"{FZ} + 0.38", [0, f"{TOP2} + 0.52", f"({FZ} - 0.1) / 2 + 0.02"], "gilt", MID), box(f"fw_ + {MORE} * 1.5", 0.045, f"{FZ} + 0.33", [0, f"{TOP2} + 0.03", f"({FZ} - 0.1) / 2 + 0.01"], "gilt", NEAR),
             *[q for s in (1, -1) for q in [{**p, "at": [p["at"][0], f"{TOP2} + 0.29", f"{FZ} + 0.1"]} for p in flat_list(scroll(0, s < 0))]], *[carved("gilt_scroll", *CARD_SCROLL[:2], f"{TOP2} + {R4(0.29 + CARD_SCROLL[2])}", R4(CARD_SCROLL[3] - CARD_SCROLL[2]), f"{FZ} + 0.12", s) for s in (1, -1)],
             *[{**q, "at": [v(q["at"][0], f"{s} * {KX}"), v(q["at"][1], "0.05"), v(q["at"][2], f"{FZ} + 0.08")]} for s in (1, -1) for q in flat_list(lamp)],
             curtain(1), curtain(-1), swag(-0.17, 0.17, 0.04, 0.42), swag(0.17, 0.17, 0.04, 0.42), regalia, lustre,
             *[box(0.07, f"2 * {HEAD} + 0.16", "d - 0.24", [f"{s} * (bw2 / 2 + 0.02)", 0, "0 - (d - 0.24) / 2 - 0.13"], "lining", ALL, hide="top bottom", when="nn > 0") for s in (1, -1)],
             *[armchair(x, z) for x, z in ((-0.95, -0.7), (-0.32, -0.62), (0.32, -0.62), (0.95, -0.7))]])]
returns = [fan("ry_", "r0", f"{-s} * {ROYAL / 2} * st", [box(0.05, f"{TOP2} + 0.56 + ({GATED} ? lift : 0.14)", f"(r0 - (r0 - fz_ + 0.03) / cos(0.85 * st)) + 0.14", [s * 0.025, f"{GATED} ? 0 - lift : -0.14", f"((r0 - (r0 - fz_ + 0.03) / cos(0.85 * st)) - 0.14) / 2"], "front", ALL)], y=Y_, tt="0") for s in (1, -1)]  # its sides, from its front back to the walls
over_royal = [parapet(OVER, False), flat_at(OVER, valance), soffit(OVER), room(OVER, "wb2", "odoor"), flat_at(OVER, CHAIRS)]

AT_BAY, AT_POST, AT_SEAT = BAY.replace("kb", "(i % nn)"), POST.replace("kb", "(i % np_)"), BAY.replace("kb", "(floor(i / 2) % nn)")
hinge_at = lambda p, where: [f"({OUT(where)} - 0.05) * sin({p}) - {DOOR} * cos({p})", 0, f"zc - ({OUT(where)} - 0.05) * cos({p}) - {DOOR} * sin({p})"]
theatre = recipe("theatre_box", "Theatre boxes and balconies", M + "boxes of 1.60 to 2.20 m for 4 to 6 people, storeys of 2.40 to 3 m, parapets of 80 to 90 cm with a padded rest, passage doors of 70 to 85 cm; balcony rows of 80 to 95 cm, seats of 50 to 56 cm", ["w", "h_", "dd"],
    [W(5.3, 3.4, 9), D(2.2, 1.7, 4, "Profundidade dos camarotes", "Depth of the boxes", at=["0", "h_ / 2", "dd / 2"]), angle("arc", "Curva da sala", "Curve of the house", 40, 1, 120), count("tiers", "Andares", "Storeys", 2, 1, 4), length("rise", "Altura de cada andar", "Height of each storey", 2.5, 2.35, 3.2, "y"), length("lift", "Altura do primeiro piso", "Height of the first floor", 0.6, 0.2, 4.5, step=0.05),
     choice("form", "Montagem", "Layout", "boxes", ("boxes", "Camarotes", "Boxes"), ("royal", "Com camarote real", "With a royal box"), ("balcony", "Balcões com fileiras", "Balconies with rows")),
     stuff("front", "Parapeito", "Parapet", "enamel_cream", "paint wood stone"), stuff("gilt", "Talha", "Carving", "gilt_leaf", "metal paint"), stuff("velvet", "Veludo", "Velvet", "velvet_red", "fabric leather"), stuff("lining", "Forro das paredes", "Lining of the walls", "velvet_dark", "fabric wall paint wood plaster")],
    [parapet(BOXES), posts(lamp), halves(half_lamp), soffit(BOXES), room(BOXES, "wb", "door"), crown(ROOF), ends, base(GROUND), on("form != 2", [posts(post), halves(half_post), posts(partition), flat_at(BOXES, valance), flat_at(BOXES, CHAIRS)]), on("form == 2", rows), on("ry_", [royal, returns, over_royal, crown(KINGROOF)])],
    dict(ts_="form == 1 ? max(2, tiers) : tiers", most_="w / (2 * max(d + 3, 2.2 * d))", arc_="min(arc, 2 * atan2(most_, sqrt(1 - most_ * most_)))",  # no tighter than leaves room for a box behind the parapet
         r0="w / (2 * sin(arc_ / 2)) - d", dd="r0 + d - r0 * cos(arc_ / 2) + 0.3 * min(1, arc_ / 20)", zc="r0 + d - dd / 2", long_="r0 * arc_ * pi / 180", ry_="form == 1 ? 1 : 0", nn=f"ry_ ? 2 * max(0, floor((long_ / 1.75 - {ROYAL}) / 2)) : max(1, min(floor(long_ / 1.68), floor(12 / ts_)))", np_="nn + 1 + ry_", st=f"arc_ / (nn + {ROYAL} * ry_)", bw="2 * r0 * sin(st / 2)", bw2=f"2 * r0 * sin({ROYAL / 2} * st)", fz_="bw2 * bw2 / (8 * r0) + 0.03", fw_=f"nn > 0 ? bw2 : 2 * (r0 - fz_ - 0.2) * tan({ROYAL / 2} * st)",
         wb="(r0 + d) * sin(st / 2)", wb2=f"(r0 + d) * sin({ROYAL / 2} * st)", rw="0.85", nr="clamp(floor((d - 0.4) / rw), 1, floor(7 / ts_))", nf_="max(1, nr - 1)", rowarc_="arc_ - 2 * atan2(0.09, r0)", ns="max(2, floor((r0 + 0.5) * rowarc_ * pi / 180 / 0.55))", rl_="r0 + 0.95 + rw * (nr - 1)", sa_="0.55 * 180 / (pi * rl_)", nb_="nr > 1 ? max(0, floor((st * pi / 180 * rl_ - 1.3) / 0.55)) : 0", nh_="nr > 1 ? max(0, floor((st * pi / 360 * rl_ - 0.75) / 0.55)) : 0", h_="lift + ts_ * rise + 0.17"),
    over=0.4, loose=True, clear=dict(back=0.8),
    moving=[dict(id="door", name=two("Portas", "Doors"), kind="hinge", axis=[0, 1, 0], each="max(1, nn * ts_)", at=hinge_at(AT_BAY, BOXES), open=86, seconds=0.9, when="nn > 0"),
            dict(id="rdoor", name=two("Porta do camarote real", "Door of the royal box"), kind="hinge", axis=[0, 1, 0], at=hinge_at("0", KING), open=86, seconds=0.9, when="ry_"), dict(id="odoor", name=two("Portas de cima", "Doors above it"), kind="hinge", axis=[0, 1, 0], each="max(1, ts_ - 2)", at=hinge_at("0", KING), open=86, seconds=0.9, when="ry_ && ts_ > 2"),
            *[dict(id=f"gate{g}", name=two("Porta da sala", "Door of the hall"), kind="hinge", axis=[0, 1, 0], at=[f"{s} * {GATE}", 0, f"zc - r0 + {FZ} - 0.16"], open=-86 * s, seconds=1.4, when=f"ry_ && {GATED}") for g, s in enumerate((1, -1))]],
    lights=[dict(at=[f"(r0 - 0.42) * sin({AT_POST})", "lift + rise * floor(i / np_) + 0.36", f"zc - (r0 - 0.42) * cos({AT_POST})"], count="min(8 - ry_, np_ * ts_)", lumens=300, kelvin=2700), dict(at=[0, f"lift + {LUSTRE} + 0.05", "zc - r0 - 0.6"], lumens=700, kelvin=2700, when="ry_")],
    anchors=[anchor("seat", "sit", [f"(r0 + 0.62) * sin({AT_SEAT}) + (i % 2 == 0 ? -0.42 : 0.42) * cos({AT_SEAT})", "lift + rise * floor(i / 2 / nn) + 0.47", f"zc - (r0 + 0.62) * cos({AT_SEAT}) + (i % 2 == 0 ? -0.42 : 0.42) * sin({AT_SEAT})"], f"0 - {AT_SEAT}", count="form == 2 ? 0 : 2 * nn * ts_", when="i % 2 == 0 || nn * ts_ + 3 * ry_ <= 8"),
             anchor("row", "sit", ["(r0 + 0.8 + rw * (floor(i / ns) % nf_)) * sin(((i % ns) - (ns - 1) / 2) * rowarc_ / ns)", "lift + rise * floor(i / (ns * nf_)) + 0.2 * (floor(i / ns) % nf_) + 0.46", "zc - (r0 + 0.8 + rw * (floor(i / ns) % nf_)) * cos(((i % ns) - (ns - 1) / 2) * rowarc_ / ns)"], "0 - ((i % ns) - (ns - 1) / 2) * rowarc_ / ns", count="form == 2 ? ns * nf_ * ts_ : 0")],
    facts=[fact("boxes", "Camarotes", "Boxes", "form == 2 ? 0 : nn * ts_ + (ry_ ? ts_ - 1 : 0)"), fact("seats", "Lugares", "Seats", "form == 2 ? (ns * nf_ + (nn - 1) * nb_ + 2 * nh_) * ts_ : (nn * ts_ + 3 * ry_ <= 8 ? 2 : 1) * nn * ts_ + (ry_ ? 4 + (nn * ts_ + 3 * ry_ <= 8 ? 2 : 1) * (ts_ - 2) : 0)")])

if __name__ == "__main__":
    save(theatre)
