"""city.rides: a fairground shooting gallery on its trailer: air rifles chained to the counter, tin ducks and rabbits on endless chains that tip over and come
up again, a turning wheel of targets, and soft toys on every wall. Usage: python tools/families/ride_shooting_gallery.py"""
import math

from lib import *
from ride_mexican_hat import PAINT, SECTION, SIDE, at_, co, lamps, ring, rides_on, si, star
from ride_round_up import strokes

YC, YO, YA, YF = 0.97, 2.60, 2.76, 0.46  # the counter, the top of the opening, the front of the awning, the floor inside
FZ, OUT = "(d / 2 - 0.80)", 0.52  # the plane of the front, and how far the awning reaches beyond it
BZ = "(0 - d / 2 + 0.05)"
TWO = "(i % 2 == 0 ? -1 : 1)"
both = lambda parts: [{**p, "count": 2, "let": lets(j="i")} for p in flat_list([parts])]  # one on the left, one on the right: places speak of SIDE

# ------------------------------------------------------------------ soft toys: about 0.34 m high when they sit, times `s`
PLUSH = ["plush_brown", "plush_pink", "plush_blue", "plush_yellow", "plush_white", "plush_green", "plush_orange", "plush_violet"]
DEEP = ["plush_violet", "plush_orange", "plush_pink", "plush_green"]
BEAR, BUNNY = "k % 3 != 1", "k % 3 == 1"


def toys(many, x, y, z, yaw, s, shift=0, hang=False):
    """Bears and rabbits, `many` of them, at x, y, z (which speak of k) and looking towards `yaw`; hanging ones let their limbs down."""
    m = lambda *v: [round(q * s, 4) for q in v]
    b = lambda size, at, mat, lv=NEAR, rd=0, **k: box(*m(*size), [f"{SIDE} * {m(at[0])[0]}" if "count" in k else m(at[0])[0], *m(*at[1:])], mat, lv, round=m(rd)[0] or None, **k)
    own, tint = dict(pick=f"k * 5 + {shift}"), dict(pick=f"k + {shift}")
    rod_ = lambda q: [m(q * co(22.5 + 45 * e), q * si(22.5 + 45 * e)) for e in range(8)]
    arm, leg, legs = (0.13, (0.100, 0.085, 0.045), [-55, 0, 0]), (0.13, (0.052, 0.034, 0.105), None), ((0.066, 0.06, 0.12), (0.055, 0.0, 0.105))
    if hang:
        arm, leg, legs = (0.14, (0.102, 0.075, 0.015), [-80, 0, 0]), (0.14, (0.047, -0.030, 0.01), [-90, 0, 0]), ((0.064, 0.12, 0.066), (0.048, -0.085, 0.01))
    parts = [
        b((0.17, 0.18, 0.14), (0, 0, 0), PLUSH, MID, 0.062, **own), b((0.155, 0.142, 0.135), (0, 0.155, 0.012), PLUSH, MID, 0.062, **own), prism(*m(0.02), rod_(0.055), [0, *m(0.088, 0.064)], "plush_white", NEAR), b((0.068, 0.052, 0.045), (0, 0.178, 0.082), "plush_white", NEAR, 0.006), b((0.024, 0.018, 0.014), (0, 0.209, 0.105), "plastic_black", NEAR, hide="back"), b((0.017, 0.019, 0.010), (0.036, 0.236, 0.078), "plastic_black", NEAR, count=2, hide="back"),
        prism(*m(0.035), [m(0.034 * co(q * 45 + 22.5), 0.034 * si(q * 45 + 22.5)) for q in range(8)], [f"{SIDE} * {m(0.062)[0]}", *m(0.292, 0.005)], PLUSH, NEAR, count=2, when=BEAR, **own), b((0.036, 0.135, 0.022), (0.036, 0.275, 0.0), PLUSH, NEAR, 0.010, count=2, when=BUNNY, **own), b((0.12, 0.045, 0.03), (0, 0.285, 0.0), PLUSH, [1, 1], when=BEAR, **own), b((0.10, 0.135, 0.022), (0, 0.275, 0.0), PLUSH, [1, 1], when=BUNNY, **own),
        *[prism(*m(long), rod_(thick), [f"{SIDE} * {m(at[0])[0]}", *m(*at[1:])], PLUSH, NEAR, count=2, turn=turned, **own) for (long, at, turned), thick in ((arm, 0.029), (leg, 0.035))], b((0.17, *legs[0][1:]), (0, *legs[1][1:]), PLUSH, [1, 1], **own), b((0.09, 0.034, 0.03), (0, 0.140, 0.070), DEEP, NEAR, 0.006, **tint),
    ]
    if hang:
        parts.append(b((0.008, 0.20, 0.008), (0, 0.29, -0.01), "steel", NEAR))
    return ring(many, yaw, "0", y, parts, mid=(x, z))


# ------------------------------------------------------------------ figures on an endless chain
def figures(id, many, half, y, z, r, way, start, parts, name, seconds, tilt):
    """Tin figures on a chain that runs over the wheels at both ends: `half` its length between them, y the chain above, r the wheels; `way` 1 runs to the
    right. Each tips back by itself and rises again. The parts are drawn about their foot, looking along +x. Gives (parts, moving, the chain)."""
    arc = f"{16 * math.sin(math.radians(11.25)) * r:.5f}"
    whole = f"(4 * {half} + 2 * {arc})"
    s = f"({whole} * (i + {start}) / {many})"
    an = f"({s} < 2 * {half} ? 0 : {s} < 2 * {half} + {arc} ? ({s} - 2 * {half}) / {arc} * 180 : {s} < 4 * {half} + {arc} ? 180 : 180 + ({s} - 4 * {half} - {arc}) / {arc} * 180)"
    xx = f"({s} < 2 * {half} ? {s} - {half} : {s} < 2 * {half} + {arc} ? {half} : {s} < 4 * {half} + {arc} ? 3 * {half} + {arc} - {s} : 0 - {half})"
    out = []
    for p in flat_list(parts):
        px, py, pz = p["at"]
        out.append({**p, "let": lets(an=an, xx=xx), "count": many, "moves": f"{id}_tip", "at": [f"{way} * (xx + {r} * sin(an) + ({px}) * cos(an) + ({py}) * sin(an))", f"{y - r} + {r} * cos(an) - ({px}) * sin(an) + ({py}) * cos(an)", f"{z} + {pz}"], "turn": [0, 0, "0 - an"] if way > 0 else [0, 180, "an"]})
    bend = lambda end, first: [[f"{way} * ({end} * {half} + {round(r * si(t), 5)})", round(y - r + r * co(t), 5), z] for t in (first + 22.5 * q for q in range(1, 8))]
    path = [[f"{-way} * {half}", y, z], [f"{way} * {half}", y, z], *bend(1, 0), [f"{way} * {half}", y - 2 * r, z], [f"{-way} * {half}", y - 2 * r, z], *bend(-1, 180)]
    path.append(path[0])
    foot = dict(axis=[f"cos({an})", f"0 - {way} * sin({an})", 0], at=[f"{way} * ({xx} + {r} * sin({an}))", f"{y - r} + {r} * cos({an})", z])
    tied, fall = {"with": "ducks"}, two("Alvos que caem", "Falling targets")
    move = [dict(id=id, **({} if id == "ducks" else tied), name=two(*name), kind="track", axis=[0, 0, 1], each=many, at=[0, 0, 0], path=path, start=s, span=0.06, open=whole, seconds=seconds, loop=True),
            dict(id=f"{id}_lean", **tied, name=fall, kind="hinge", each=many, **foot, open=-tilt / 2, seconds=1.5, on=id), dict(id=f"{id}_tip", **tied, name=fall, kind="hinge", each=many, **foot, open=f"(cos(i * 137) > 0 ? 1 : -1) * {tilt / 2}", seconds=round(seconds / 4.5, 2), loop=True, sway=True, on=f"{id}_lean")]
    chain = [part("tube", "graphite", NEAR, [0, 0, 0], points=[[-0.012, -0.006], [0.012, -0.006], [0.012, 0.006], [-0.012, 0.006]], path=[[a, b - 0.006, c] for a, b, c in path]), both(prism(0.03, star(r - 0.01, r - 0.01, 8), [f"{SIDE} * {half}", y - r, z], "steel_brushed", NEAR))]
    return out, move, chain


duck = [prism(0.016, [[-0.085, 0.030], [-0.035, 0.012], [0.045, 0.014], [0.078, 0.050], [0.070, 0.090], [0.088, 0.118], [0.084, 0.150], [0.056, 0.166], [0.026, 0.154], [0.018, 0.122], [0.030, 0.094], [0.000, 0.082], [-0.050, 0.086], [-0.112, 0.110], [-0.108, 0.060]], [0, 0, 0], "plush_yellow", MID),
        prism(0.026, [[-0.060, 0.040], [-0.010, 0.030], [0.034, 0.046], [0.030, 0.066], [-0.020, 0.072], [-0.066, 0.070]], [0, 0, 0], "enamel_orange", NEAR), prism(0.018, [[0.084, 0.124], [0.122, 0.128], [0.120, 0.138], [0.085, 0.146]], [0, 0, 0], "enamel_red", MID), prism(0.024, star(0.009, 0.009, 4), [0.056, 0.142, 0], "plastic_black", NEAR)]
hare = [prism(0.016, [[-0.098, 0.030], [-0.070, 0.010], [-0.030, 0.026], [0.030, 0.024], [0.080, 0.004], [0.096, 0.014], [0.062, 0.050], [0.082, 0.086], [0.112, 0.094], [0.108, 0.118], [0.080, 0.132], [0.040, 0.190], [0.026, 0.186], [0.044, 0.130], [0.012, 0.184], [-0.002, 0.178], [0.030, 0.112], [-0.020, 0.104], [-0.076, 0.088], [-0.108, 0.066]], [0, 0, 0], "enamel_cream", MID),
        prism(0.020, star(0.020, 0.020, 5), [-0.104, 0.060, 0], "plush_white", NEAR), prism(0.024, star(0.008, 0.008, 4), [0.084, 0.108, 0], "plastic_black", NEAR), prism(0.022, star(0.021, 0.021, 7), [-0.005, 0.064, 0], "enamel_red", NEAR)]
Z1, Z2, Z3 = f"({BZ} + 1.02)", f"({BZ} + 0.66)", f"({BZ} + 0.26)"
Y1, Y2, HALF = 1.20, 1.50, "(w / 2 - 0.80)"
ducks, DUCKS, chain1 = figures("ducks", "n1", HALF, Y1, Z1, 0.11, 1, 0.37, duck, ("Alvos", "Targets"), 24, 84)
hares, HARES, chain2 = figures("hares", "n2", HALF, Y2, Z2, 0.11, -1, 0.53, hare, ("Coelhos", "Rabbits"), 18, 84)

# ------------------------------------------------------------------ the scenery before and behind them
waves = lambda n, foot, crest, dip: [["0 - hs", foot], ["hs", foot]] + [[f"hs - 2 * hs * {round((q + e) / n, 4)}", round(crest - dip * v, 4)] for q in range(n) for e, v in ((0, 1), (0.25, 0.3), (0.5, 0), (0.75, 0.3))] + [["0 - hs", crest - dip]]
grass = [["0 - hs", 0.9], ["hs", 0.9]] + [[f"hs - 2 * hs * {round((q + e) / 26, 4)}", 1.46 + v] for q in range(26) for e, v in ((0, 0), (0.5, 0.055 if q % 3 else 0.085))] + [["0 - hs", 1.46]]
WY, WR = 1.89, 0.155
wheel_ = [prism(0.03, star(WR, WR, 12), [0, WY, Z3], "pd", MID), *[prism(0.012, star(r, r, 12), [0, WY, f"{Z3} + {0.018 + 0.004 * q:.3f}"], m, NEAR if q else MID) for q, (r, m) in enumerate(((0.135, "pa"), (0.095, "pd"), (0.055, "pc"), (0.022, "pb")))],
          *[prism(0.02, star(0.036, 0.036, 5), [round(0.19 * si(q * 45), 4), round(WY + 0.19 * co(q * 45), 4), Z3], ["pb", "pa"][q % 2], NEAR) for q in range(8)]]
AT = f"{TWO} * (0.66 + 0.52 * floor(i / 2))"
stage = [
    prism(0.03, waves(11, 0.62, 1.205, 0.05), [0, 0, f"{Z1} + 0.14"], "pc", ALL), prism(0.024, waves(9, 0.62, 1.13, 0.06), [0, 0, f"{Z1} + 0.18"], "enamel_blue", MID), prism(0.02, waves(13, 0.62, 1.05, 0.05), [0, 0, f"{Z1} + 0.215"], "sky_mat", NEAR), prism(0.03, grass, [0, 0, f"{Z2} + 0.14"], "enamel_green", ALL),
    box("2 * hs", 0.04, 0.34, [0, 1.60, f"{BZ} + 0.24"], "oak_smoked", MID), box("2 * hs", 0.10, 0.02, [0, 1.55, f"{BZ} + 0.42"], "pa", MID), box("2 * hs", 0.66, 0.02, [0, 0.96, f"{BZ} + 0.20"], "enamel_night", MID),
    chain1, chain2, *[cyl(0.036, 0.105, [f"{AT} + {round((c - (2 - r) / 2) * 0.082, 4)}", round(1.64 + 0.107 * r, 3), f"{BZ} + 0.27"], ["steel_brushed", "pb"], NEAR, count="nt", pick=f"i + {c + r}") for r in range(3) for c in range(3 - r)], box(0.20, 0.32, 0.07, [AT, 1.64, f"{BZ} + 0.27"], "steel_brushed", [1, 1], count="nt"),
    # bulbs along the shelf over it, and its two ends
    lamps([box("0.24 * floor(hs / 0.12)", 0.12, 0.03, [0, 2.06, f"{BZ} + 0.435"], "bulbs_warm", MID, hide="back left right")], "pb"), both(box(0.05, 1.52, 1.18, [f"{SIDE} * (hs + 0.03)", 0.62, f"{BZ} + 0.66"], "pa", MID)),
]

# ------------------------------------------------------------------ the booth on its trailer
W0, W1 = "(0 - w * 0.17 - 0.70)", "(0 - w * 0.17 + 0.70)"  # the arch over the two wheels
skirt = [["0 - w / 2", 0.20], [W0, 0.20], [W0, 0.48], [f"{W0} + 0.12", 0.64], [f"{W1} - 0.12", 0.64], [W1, 0.48], [W1, 0.20], ["w / 2", 0.20], ["w / 2", YC - 0.06], ["0 - w / 2", YC - 0.06]]
ray = lambda a, far: [[round(0.10 * co(a - 40), 4), round(max(0, 0.10 * si(a - 40)), 4)], [round(far * co(a), 4), round(far * si(a), 4)], [round(0.10 * co(a + 40), 4), round(max(0, 0.10 * si(a + 40)), 4)]]
RAYS = ((8, "pb"), (30, "enamel_night"), (52, "pd"), (90, "pb"), (128, "pd"), (150, "enamel_night"), (172, "pb"))
DEPTH, MIDDLE = f"({FZ} - {BZ})", f"({FZ} + {BZ}) / 2"
XW, XS = "0 - w * 0.17", "w * 0.23"
CORNERS = [f"{TWO} * (w / 2 - 0.12)", f"(i < 2 ? {FZ} - 0.10 : {BZ} + 0.10)"]
half_disc = lambda r, n: [[round(r * co(180 * q / n), 4), round(r * si(180 * q / n), 4)] for q in range(n + 1)]
booth = [
    box("w - 0.1", 0.08, f"{DEPTH} - 0.1", [0, YF - 0.08, MIDDLE], "tread_dark", MID), both(box(0.09, 0.14, f"{DEPTH} - 0.1", [f"{SIDE} * w * 0.36", 0.24, MIDDLE], "graphite", NEAR)),
    prism(0.04, skirt, [0, 0, f"{FZ} - 0.02"], "pa", ALL), prism(0.04, skirt, [0, 0, f"{BZ} + 0.02"], "pc", ALL), box("w", 2.80 - YC + 0.06, 0.04, [0, YC - 0.06, f"{BZ} + 0.02"], "pc", ALL),
    [[cyl(0.29, 0.20, [f"{XW} + {x}", 0.19, z], "rubber", MID, turn=[90, 0, 0], round=0.02), prism(0.21, star(0.17, 0.17, 8), [f"{XW} + {x}", 0.29, z], "steel_brushed", NEAR), prism(0.22, star(0.05, 0.05, 5), [f"{XW} + {x}", 0.29, z], "graphite", NEAR)] for x in (-0.335, 0.335) for z in (f"{FZ} - 0.17", f"{BZ} + 0.17")],
    # painted sides in stripes; jacks on timber
    [box(0.04, 2.60, f"{DEPTH} / 7", [f"{s} * (w / 2 - 0.02)", 0.20, f"{BZ} + {DEPTH} * (i + 0.5) / 7"], ["pa", "pd"], ALL, count=7, pick="i", hide="front back") for s in (-1, 1)],
    cyl(0.04, 0.24, [CORNERS[0], 0.10, CORNERS[1]], "steel", NEAR, count=4), box(0.30, 0.10, 0.22, [CORNERS[0], 0, CORNERS[1]], "weathered", MID, count=4),
    # the star and the target on the skirt, a row of bulbs under the counter
    [prism(0.02, ray(a, min(0.95, 0.52 / si(a))), [XS, 0.215, f"{FZ} + {0.010 + 0.003 * (n % 2):.3f}"], m, MID) for n, (a, m) in enumerate(RAYS)], prism(0.03, half_disc(0.17, 9), [XS, 0.212, f"{FZ} + 0.012"], "pd", MID), prism(0.04, half_disc(0.105, 7), [XS, 0.212, f"{FZ} + 0.012"], "pa", NEAR),
    [prism(0.012, star(r, r, 12), ["0 - w / 2 + 0.40", 0.50, f"{FZ} + {0.006 + 0.004 * q:.3f}"], m, MID if q < 2 else NEAR) for q, (r, m) in enumerate(((0.24, "pd"), (0.18, "pc"), (0.12, "pd"), (0.06, "pb")))],
    lamps([box("0.24 * floor((w - 0.1) / 0.24)", 0.12, 0.03, [0, YC - 0.19, f"{FZ} + 0.012"], "bulbs_warm", MID, hide="back left right")], "pb"),
    # the counter
    box("w - 0.06", 0.05, 0.62, [0, YC - 0.05, f"{FZ} - 0.21"], "oak_smoked", ALL, round=0.012), box("w - 0.4", 0.44, 0.03, [0, YC - 0.50, f"{FZ} - 0.50"], "oak_smoked", MID),
    # posts, ceiling, roof
    both(box(0.20, YO - YC, 0.12, [f"{SIDE} * (w / 2 - 0.10)", YC, f"{FZ} - 0.06"], "pc", ALL, hide="top bottom")), lamps(both(box(0.12, 1.44, 0.03, [f"{SIDE} * (w / 2 - 0.10)", YC + 0.09, f"{FZ} + 0.008"], "bulbs_red", MID, hide="back top bottom"))), cyl(0.025, YO - YC, ["w * 0.02", YC, f"{FZ} - 0.10"], "steel", NEAR, hide="top bottom"),
    box("w - 0.08", 0.03, f"{DEPTH} - 0.04", [0, YO + 0.02, MIDDLE], "enamel_night", ALL), box("w + 0.04", 0.05, f"{DEPTH} + 0.02", [0, 2.80, MIDDLE], "pd", ALL), box("w", 0.22, 0.04, [0, YO, f"{FZ} - 0.02"], "pa", MID),
    # inside: dark cloth, a drape, the shelf over the stage, three shelves on each side
    box("w - 0.1", 1.55, 0.01, [0, YF, f"{BZ} + 0.046"], "enamel_night", NEAR, hide="back"), box("w - 0.1", 0.61, 0.012, [0, 2.0, f"{BZ} + 0.048"], "pa", MID, hide="back"), box("2 * hs + 0.1", 0.035, 0.36, [0, 2.14, f"{BZ} + 0.24"], "pd", MID), box(0.30, 0.03, "zs", [f"{TWO} * (w / 2 - 0.19)", "1.06 + 0.50 * floor(i / 2)", "zm"], "pd", MID, count=6),
    lamps([box(0.12, 0.03, 0.48, ["(i + 0.5 - nl / 2) * (w - 0.3) / nl", YO - 0.012, f"{FZ} - 0.30"], ["bulbs_warm", "bulbs_white"], MID, count="nl", pick="i", hide="top front back")]),
]
toys_ = [
    toys("nb", "(k + 0.5 - nb / 2) * (2 * hs - 0.05) / nb", 2.175, f"{BZ} + 0.25", "14 * (rand(k * 3 + 1) - 0.5)", 0.98), toys("nh", "(k + 0.5 - nh / 2) * (w - 0.62) / nh", 2.10, f"{FZ} - 0.64 - 0.10 * (k % 2)", "26 * (rand(k * 3 + 2) - 0.5)", 1.0, 3, True),
    toys("6 * ns", "(k % 2 == 0 ? -1 : 1) * (w / 2 - 0.20)", "1.09 + 0.50 * (floor(k / 2) % 3)", "zm + (floor(k / 6) + 0.5 - ns / 2) * zs / ns", "(k % 2 == 0 ? 90 : -90) + 20 * (rand(k * 3 + 5) - 0.5)", 1.0, 1), toys(2, "(k == 0 ? -1 : 1) * (w / 2 - 0.36)", YC, f"{FZ} - 0.36", "(k == 0 ? 24 : -24)", 1.5, 2),
]

# ------------------------------------------------------------------ the board over it and the awning
H0 = 2.70
moved = lambda parts, x: [{**p, "at": [f"{p['at'][0]} + {x}", *p["at"][1:]]} for p in parts]
LEFT, RIGHT = "0 - (w / 2 - 0.27 + 0.30) / 2", "(w / 2 - 0.27 + 0.30) / 2"  # the middle of what lies between the target and the bulbs at the end
board = [
    prism(0.12, [["0 - w / 2", H0], ["w / 2", H0], ["w / 2", "h - 0.10"], [0, "h"], ["0 - w / 2", "h - 0.10"]], [0, 0, f"{FZ} - 0.02"], "pc", ALL), prism(0.02, [["0 - w / 2 + 0.27", H0 + 0.05], ["w / 2 - 0.27", H0 + 0.05], ["w / 2 - 0.27", "h - 0.34"], [0, "h - 0.25"], ["0 - w / 2 + 0.27", "h - 0.34"]], [0, 0, f"{FZ} + 0.05"], "pd", MID),
    lamps([*[q for x in (0.07, 0.19) for q in both(box(0.12, "0.24 * floor((h - 3.02) / 0.24) + 0.12", 0.03, [f"{SIDE} * (w / 2 - {x})", H0 + 0.05, f"{FZ} + 0.055"], "bulbs_party", MID, hide="back top bottom left right"))], *[q for y in (0.18, 0.30) for q in both(box("0.24 * floor((w / 2 - 0.02) / 0.24 - 0.5) + 0.12", 0.12, 0.03, [f"{SIDE} * w / 4", f"h - {y}", f"{FZ} + 0.058"], "bulbs_warm", MID, turn=[0, 0, f"0 - {SIDE} * rake"], hide="back top bottom left right"))]]),
    moved(strokes("SHOOTING", 0.245, 0, "h - 0.65", f"{FZ} + 0.085", "pa", 0.027, MID), LEFT), moved(strokes("GALLERY", 0.245, 0, "h - 0.65", f"{FZ} + 0.085", "pa", 0.027, MID), RIGHT), box("w / 2 - 0.70", 0.24, 0.02, [f"{TWO} * (w / 2 + 0.03) / 2", "h - 0.65", f"{FZ} + 0.07"], "pa", FAR, count=2),
    [prism(0.014, star(r, r, 14), [0, "h - 0.55", f"{FZ} + {0.066 + 0.005 * q:.3f}"], m, MID if q < 3 else NEAR) for q, (r, m) in enumerate(((0.250, "enamel_night"), (0.230, "pd"), (0.175, "pa"), (0.120, "pd"), (0.068, "pa"), (0.024, "pb")))],
    both([box(0.05, "h - 2.95", 0.05, [f"{SIDE} * w * 0.30", 2.85, f"{FZ} - 0.12"], "metal", NEAR), bar(0.02, [[0, "h - 0.20", f"{FZ} - 0.10"], [0, 2.85, f"{FZ} - 1.0"]], [f"{SIDE} * w * 0.30", 0, 0], "metal", NEAR)]),
]
ZE, Y0 = f"({FZ} + {OUT})", 2.70
awning = [
    sheet(0.035, [["w / 2 - 0.02", Y0, FZ], ["0 - w / 2 + 0.02", Y0, FZ], ["0 - w / 2 + 0.02", YA, ZE], ["w / 2 - 0.02", YA, ZE]], [0, 0, 0], "graphite", ALL), box("w", 0.15, 0.05, [0, YA - 0.09, ZE], "pa", ALL), lamps([box("0.24 * floor((w - 0.06) / 0.24)", 0.12, 0.03, [0, YA - 0.075, f"{ZE} + 0.03"], "bulbs_warm", MID, hide="back left right top bottom")], "pd"),
    prism(0.012, [["0 - w / 2 / nv", 0], ["0 - w / 2 / nv", -0.04], ["0 - 0.35 * w / nv", -0.10], ["0 - 0.18 * w / nv", -0.13], ["0.18 * w / nv", -0.13], ["0.35 * w / nv", -0.10], ["w / 2 / nv", -0.04], ["w / 2 / nv", 0]], ["(i + 0.5 - nv / 2) * w / nv", YA - 0.08, f"{ZE} - 0.02"], ["pb", "pa"], ALL, count="nv", pick="i"),
    lamps([box(0.12, 0.03, 0.44, ["(i + 0.5 - nl / 2) * (w - 0.3) / nl", round((Y0 + YA) / 2 - 0.05, 4), f"{FZ} + {OUT / 2}"], ["bulbs_warm", "bulbs_white"], MID, count="nl", pick="i", turn=[round(-math.degrees(math.atan2(YA - Y0, OUT)), 2), 0, 0], hide="top front back")]),
    both([tube(0.016, [[0, 1.95, f"{FZ} + 0.02"], [0, 2.35, f"{FZ} + 0.23"]], [f"{SIDE} * (w / 2 - 0.10)", 0, 0], "graphite", MID), tube(0.010, [[0, 2.35, f"{FZ} + 0.23"], [0, 2.72, f"{FZ} + 0.42"]], [f"{SIDE} * (w / 2 - 0.10)", 0, 0], "chrome", MID)]),
]

# ------------------------------------------------------------------ on the counter: the rifles on their rests, chained; baskets; the steps before it
XR = "(w - 1.15) / nr"
rifle = ring("nr", "9 * (rand(k * 7 + 3) - 0.5)", "0", YC, [
    prism(0.040, [[-0.52, -0.105], [-0.27, -0.035], [-0.20, -0.050], [-0.17, -0.045], [-0.13, -0.012], [0.22, -0.012], [0.25, 0.018], [-0.15, 0.022], [-0.22, 0.010], [-0.51, 0.016]], [0, 0.150, 0], "walnut_warm", MID, turn=[0, 90, 0]), prism(0.044, [[-0.535, -0.108], [-0.518, -0.110], [-0.508, 0.018], [-0.525, 0.018]], [0, 0.150, 0], "rubber", NEAR, turn=[0, 90, 0]), part("tube", "graphite", MID, [0, 0.150, 0], points=SECTION(0.013, 6), path=[[0, 0.034, 0.18], [0, 0.034, -0.56]]), part("tube", "steel_brushed", NEAR, [0, 0.150, 0], points=SECTION(0.018, 8), path=[[0, 0.032, 0.16], [0, 0.032, -0.10]]),
    part("tube", "graphite", NEAR, [0, 0.150, 0], points=SECTION(0.004, 4), path=[[0, -0.020, 0.13], [0, -0.052, 0.12], [0, -0.052, 0.075], [0, -0.014, 0.06]]), box(0.006, 0.026, 0.022, [0, 0.195, -0.54], "graphite", NEAR), box(0.022, 0.018, 0.03, [0, 0.198, -0.02], "graphite", NEAR),
    prism(0.03, [[-0.05, 0], [0.05, 0], [0.034, 0.148], [0.018, 0.120], [-0.018, 0.120], [-0.034, 0.148]], [0, 0, "-0.18 + 0.30 * j"], "oak_natural", NEAR, count=2), part("tube", "chrome", NEAR, [0, 0, 0], points=SECTION(0.005, 3), path=[[0.02, 0.10, 0.09], [0.07, 0.03, 0.05], [0.12, 0.008, -0.02], [0.17, 0.008, -0.10]]), cyl(0.018, 0.012, [0.17, 0, -0.10], "steel", NEAR),
], mid=(f"(k + 0.5 - nr / 2) * {XR}", f"{FZ} - 0.20"))
basket = ring("nr - 1", "0", "0", YC, [lathe([[0.055, 0], [0.075, 0.07], [0.082, 0.072], [0.079, 0.08], [0.068, 0.078], [0.050, 0.012], [0, 0.012]], [0, 0, 0], ["pb", "pc"], NEAR, pick="k"), cyl(0.058, 0.035, [0, 0.012, 0], "graphite", NEAR, top=0.064, hide="bottom")], mid=(f"(k + 1 - nr / 2) * {XR}", f"{FZ} - 0.38"))
rail = lambda path: part("tube", "alu_white", MID, [0, 0, 0], points=SECTION(0.013, 5), path=path)
stool = lambda x, z, yaw: at_(x, 0, z, [*[rail(path) for s in (-1, 1) for path in ([[s * 0.22, 0, 0.24], [s * 0.20, 0.50, 0.02], [s * 0.19, 0.86, -0.06], [s * 0.12, 0.90, -0.07], [0, 0.90, -0.07]], [[s * 0.22, 0, -0.26], [s * 0.19, 0.50, -0.02]])], box(0.40, 0.03, 0.22, [0, 0.47, -0.02], "rubber", MID, round=0.006), box(0.41, 0.03, 0.16, [0, 0.23, 0.15], "rubber", MID, round=0.006)], yaw)
card = lambda x, text, yaw: at_(x, YC, f"{FZ} + 0.02", [prism(0.012, [[-0.19, 0], [0.19, 0], [0.19, 0.20], [0, 0.25], [-0.19, 0.20]], [0, 0, 0], "pb", MID), strokes(text, 0.10, 0, 0.06, 0.012, "pa", 0.010, NEAR)], yaw)

ride = recipe("shooting_gallery", "Shooting gallery", "Market sizes: fairground shooting gallery on a trailer, 4 to 8 m long and 2.2 to 2.6 m deep. From photographs: 5.3 m long, counter at 0.96 m, opening up to 2.6 m, board up to 3.6 m, awning of about 0.5 m at 2.76 m. The ducks and rabbits on chains have no photograph behind them: they are made as such machines are known to work",
    ["w", "h", "d"],
    [length("w", "Comprimento", "Length", 5.3, 5.0, 6.4, "x"), length("h", "Altura do letreiro", "Height of the board", 3.6, 3.5, 4.0, "y"), length("d", "Profundidade com o toldo", "Depth with the awning", 3.3, 3.2, 3.8, "z"),
     PAINT("pa", "Primeira cor", "First colour", "enamel_red"), PAINT("pb", "Segunda cor", "Second colour", "enamel_yellow"), PAINT("pc", "Terceira cor", "Third colour", "enamel_turquoise"), PAINT("pd", "Cor clara", "Light colour", "enamel_cream"), PAINT("metal", "Estrutura", "Structure", "galvanised"), switch("lit", "Luzes", "Lights", True)],
    [booth, stage, ducks, hares, rides_on("wheel", wheel_), board, awning, toys_, rifle, basket, stool("0 - w * 0.33", f"{FZ} + 0.48", "160"), stool("w * 0.40", f"{FZ} + 0.46", "200"), card("0 - w / 2 + 0.34", "WIN", "12"), card("w / 2 - 0.34", "AIM", "-12")],
    dict(hs="w / 2 - 0.42", zs=f"{DEPTH} - 1.84", zm=f"{BZ} + 1.28 + zs / 2", n1=f"round((4 * {HALF} + 0.69) / 0.42)", n2=f"round((4 * {HALF} + 0.69) / 0.50)", nt="2 * floor((w / 2 - 0.82) / 0.52)", nb="min(14, floor((2 * hs - 0.05) / 0.32))", nh="min(15, floor((w - 0.62) / 0.32))", ns="max(2, floor(zs / 0.36))", nr="floor((w - 1.15) / 0.68)", nv="2 * round(w / 0.76)", nl="round(w / 0.46)", rake="atan2(0.10, w / 2)"),
    over=0.12, loose=True, clear=dict(front=1.5),
    moving=[*DUCKS, *HARES, dict(id="wheel", **{"with": "ducks"}, name=two("Roda de alvos", "Wheel of targets"), kind="hinge", axis=[0, 0, 1], at=[0, WY, Z3], open=-360, seconds=8, loop=True)],
    lights=[dict(at=["(i - 0.5) * w * 0.44", 2.45, f"{FZ} - 0.45"], count=2, lumens=1900, kelvin=3100, when="lit"), dict(at=[0, 1.95, f"{BZ} + 1.25"], lumens=1200, kelvin=2900, when="lit"), dict(at=["(i - 0.5) * w * 0.6", 2.5, f"{FZ} + 0.7"], count=2, lumens=900, kelvin=2900, when="lit")],
    anchors=[anchor("shoot", "hand", [f"(i + 0.5 - nr / 2) * {XR}", YC + 0.15, f"{FZ} + 0.2"], 180, count="nr"), anchor("player", "stand", [f"(i + 0.5 - nr / 2) * {XR}", 0, f"{FZ} + 0.6"], 180, count="nr"), anchor("keeper", "stand", [0, YF, f"{FZ} - 0.8"], 0), anchor("counter", "surface", [0, YC, f"{FZ} - 0.2"])],
    facts=[fact("rifles", "Espingardas", "Rifles", "nr"), fact("targets", "Alvos em movimento", "Moving targets", "n1 + n2"), fact("prizes", "Prêmios de pelúcia", "Soft toys", "nb + nh + 6 * ns + 2")])

if __name__ == "__main__":
    save(ride)
