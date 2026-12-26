"""city.rides: little aeroplanes for children: biplanes for two on arms round a hub, each rising and falling by its own lever and always level.
Usage: python tools/families/ride_flying_planes.py"""
import math

from lib import *
from ride_mexican_hat import PAINT, SECTION, SIDE, at_, co, lamps, leaf, pairs, pipe, ring, rides_on, si, soft, star
from ride_round_up import barriers, strokes

COLOURS = ["pa", "pb", "pc", "pe"]
YP = 0.84  # the axis of a plane at rest
TURN0 = 10  # where the first arm stands
A_K = f"(k * 360 / np + {TURN0})"
arms = lambda parts, id=None: ring("np", A_K, "0", "0", parts, id)  # z outwards, x along the circle
flock = lambda parts, id="plane": ring("np", f"{A_K} + 180", "0 - rp", "0", [{**p, "at": [p["at"][0], f"{YP} + ({p['at'][1]})", p["at"][2]]} for p in flat_list(parts)], id)  # x is forward, z towards the middle, y from the plane's axis

# ------------------------------------------------------------------ the plane
AHEAD, ASTERN, HEAD_IN = [90, 90, 0], [-90, 90, 0], [-90, 270, 0]  # a lathe whose axis is the plane's: its upper half, its lower half; the lower half begun from the inner side
HULL = [(-1.50, 0.09), (-1.32, 0.18), (-1.05, 0.28), (-0.72, 0.37), (-0.30, 0.44), (0.10, 0.47), (0.55, 0.47), (1.02, 0.44)]


def radius(x):
    for (a, p), (b, q) in zip(HULL, HULL[1:]):
        if a <= x <= b:
            return p + (q - p) * (x - a) / (b - a)


def hull(a, b, more=0.0):
    return [(a, radius(a) + more)] + [(x, r + more) for x, r in HULL if a < x < b] + [(b, radius(b) + more)]


back_ = lambda line: [[round(r, 4), round(-x, 4)] for x, r in line[::-1]]  # for a lathe that looks astern
fore = lambda line: [[round(r, 4), round(x, 4)] for x, r in line]
roof = lambda a, b, m, lv=MID, **k: lathe([[0, a], *fore(hull(a, b)), [0, b]], [0, 0, 0], m, lv, sweep=180, turn=AHEAD, **k)  # a piece of the upper half, closed at both ends


def wing(half, chord, x, y, pick):
    """A wing of ribbed cloth: scallops between its ribs, rounded tips, a black edge."""
    n = 9
    top = [[round(half - 2 * half * (q + s) / n, 4), t] for q in range(n) for s, t in ((0, 0.028), (0.5, 0.012))] + [[-half, 0.028]]
    tip = [[round(chord / 2 * co(a), 4), round(half - 0.01 + 0.24 * si(a), 4)] for a in range(0, 181, 30)]
    both = lambda s: tip if s > 0 else [[-p, -q] for p, q in tip]
    edge = [[p, 0, -q] for p, q in both(1) + both(-1)]
    return [prism(chord, [[-half, -0.022], [half, -0.022], *top], [x, y, 0], COLOURS, NEAR, turn=[0, 90, 0], pick=pick), *[prism(0.045, both(s), [x, y, 0], COLOURS, NEAR, turn=[-90, 0, 0], pick=pick) for s in (1, -1)],
            prism(0.045, both(1)[::2] + both(-1)[::2], [x, y, 0], COLOURS, [1, 1], turn=[-90, 0, 0], pick=pick), box(chord, 0.05, 2 * half + 0.4, [x, f"{y} - 0.025", 0], COLOURS, FAR, pick=pick), part("tube", "plastic_black", NEAR, [x, y, 0], points=SECTION(0.026, 4), path=edge + [edge[0]])]


FIN = soft([[-1.00, 0.18], [-1.52, -0.02], [-1.60, 0.20, 0.10], [-1.56, 0.70, 0.18], [-1.20, 0.66, 0.20]][::-1], 5)
LAMP_R = 17 * 0.12 / (2 * math.pi)  # seventeen lamps fit round it
RIM = hull(-0.77, 0.46)
LENGTHS, BANDS = ((-1.50, -0.76), (-0.76, 0.46), (0.46, 1.02)), ((-1.30, -0.76), (-0.76, 0.46), (0.46, 1.02))  # the tail, the cockpits, the nose
plane = [
    # the hull: a boat below, decks over its nose and its tail and a hump between the two seats
    [lathe(back_(hull(*s)), [0, 0, 0], COLOURS, NEAR, sweep=180, turn=ASTERN, pick="k") for s in LENGTHS], [lathe(back_(hull(*s, 0.007)), [0, 0, 0], COLOURS, NEAR, sweep=42, turn=ASTERN, pick="k + 1") for s in BANDS], [lathe(fore(hull(*s, 0.007)), [0, 0, 0], COLOURS, NEAR, sweep=42, turn=HEAD_IN, pick="k + 1") for s in BANDS],
    lathe(back_(hull(-1.50, 1.02)), [0, 0, 0], COLOURS, [1, 1], sweep=180, turn=ASTERN, pick="k"), lathe(back_(hull(-1.30, 1.02, 0.007)), [0, 0, 0], COLOURS, [1, 1], sweep=42, turn=ASTERN, pick="k + 1"),
    lathe([[round(r - 0.028, 4), round(x, 4)] for x, r in hull(-0.76, 0.46)][::-1], [0, 0, 0], "graphite", NEAR, sweep=180, turn=HEAD_IN), *[prism(0.02, [[-round(radius(x) - 0.02, 4), 0.004], *[[round((radius(x) - 0.02) * co(a), 4), round((radius(x) - 0.02) * si(a), 4)] for a in range(180, 361, 30)][1:-1], [round(radius(x) - 0.02, 4), 0.004]], [x, 0, 0], "graphite", NEAR, turn=[0, 90, 0]) for x in (-0.75, 0.45)],
    roof(0.42, 1.02, COLOURS, pick="k"), roof(-0.24, -0.10, COLOURS, pick="k"), roof(-1.50, -0.74, COLOURS, pick="k"),
    # the edge of the cockpits
    *[prism(0.022, ([[x, s * (r + 0.014)] for x, r in RIM] + [[x, s * (r - 0.050)] for x, r in RIM[::-1]])[::-s], [0, 0.008, 0], "plastic_black", MID, turn=[-90, 0, 0]) for s in (-1, 1)],
    box(1.20, 0.02, 0.76, [-0.15, 0, 0], "graphite", [1, 1], hide="bottom"),
    # seats, bars across the lap, levers with red knobs
    prism(0.46, soft([[-0.10, -0.26], [0.26, -0.26], [0.26, -0.18, 0.03], [0.02, -0.19, 0.04], [-0.06, 0.20, 0.03], [-0.12, 0.20]]), ["-0.62 * j", 0, 0], "seat", NEAR, count=2), prism(0.76, SECTION(0.028, 6), ["0.20 - 0.62 * j", 0.035, 0], "chrome", NEAR, count=2),
    pipe(0.012, [[0.40, -0.02, 0], [0.33, 0.12, 0], [0.33, 0.12, 0.10]], ["-0.62 * j", 0, 0], "plastic_black", d=0, count=2), prism(0.07, SECTION(0.032, 6), ["0.33 - 0.62 * j", 0.12, 0.13], "enamel_red", NEAR, count=2),
    # the cowl with its lamps
    lathe([[0.40, 0.96], [0.485, 1.00], [0.515, 1.10], [0.515, 1.28], [0.475, 1.38], [0.40, 1.40], [0.36, 1.36], [0.345, 1.29], [0.0, 1.29]], [0, 0, 0], COLOURS, NEAR, turn=AHEAD, pick="k + 2"), lathe([[0.42, 0.96], [0.515, 1.08], [0.50, 1.36], [0.36, 1.39], [0.0, 1.29]], [0, 0, 0], COLOURS, [1, 1], turn=AHEAD, pick="k + 2"), lathe([[0.482, 1.379], [0.40, 1.408]], [0, 0, 0], "pd", NEAR, turn=AHEAD),
    lamps([lathe([[LAMP_R, 1.245], [LAMP_R, 1.305], [LAMP_R - 0.12, 1.305]], [0, 0, 0], "bulbs_red", MID, turn=AHEAD)]),
    # wings, struts, stays
    wing(1.04, 0.60, 0.66, 0.60, "k + 1"), wing(1.04, 0.56, 0.66, -0.485, "k + 1"),
    pipe(0.017, [[0.44, -0.46, 0], [0.64, 0.58, 0], [0.88, -0.46, 0]], [0, 0, f"{SIDE} * 0.93"], "plastic_black", d=0, count=2), pipe(0.014, [[0.52, 0.40, 0], [0.68, 0.58, 0], [0.92, 0.38, 0]], [0, 0, f"{SIDE} * 0.24"], "plastic_black", d=0, count=2), bar(0.016, [[0.66, -0.46, 0], [0.66, 0.58, 0]], [0, 0, f"{SIDE} * 0.93"], "plastic_black", [1, 1], count=2),
    part("tube", "steel", NEAR, [0, 0, 0], points=SECTION(0.005, 3), path=[[0.66, -0.40, f"{SIDE} * 0.36"], [0.66, 0.58, f"{SIDE} * 0.91"]], count=2), box(0.44, 0.008, 0.36, [0.66, -0.456, -0.70], "plastic_black", NEAR, hide="bottom"),
    # tail
    prism(0.05, FIN, [0, 0, 0], COLOURS, MID, pick="k + 2"), part("tube", "plastic_black", NEAR, [0, 0, 0], points=SECTION(0.028, 4), path=[[x, y, 0] for x, y in FIN if y > 0.17]), prism(0.066, star(0.15, 0.15, 8), [-1.36, 0.42, 0], "pd", MID), prism(0.076, star(0.125, 0.052, 5), [-1.36, 0.42, 0], "enamel_blue", NEAR),
    prism(0.045, soft([[-1.05, -0.30], [-1.02, 0.0], [-1.05, 0.30], [-1.20, 0.56, 0.12], [-1.50, 0.56, 0.12], [-1.50, -0.56, 0.12], [-1.20, -0.56, 0.12]], 4), [0, 0.06, 0], COLOURS, MID, turn=[-90, 0, 0], pick="k + 1"),
    # the yoke that takes the arm and its rods, and the step to get in
    box(0.30, 0.36, 0.05, [0, -0.36, 0.475], "metal", NEAR), box(0.05, 0.34, 0.16, [f"{SIDE} * 0.10", -0.36, 0.55], "metal", NEAR, count=2), pipe(0.013, [[-0.15, -0.38, -0.20], [-0.15, -0.44, -0.44], [0.15, -0.44, -0.44], [0.15, -0.38, -0.20]], [0, 0, 0], "chrome", d=0),
    # far away: a hull and a fin; the wings have their own blocks
    prism(0.80, [[-1.5, 0.0], [-0.9, -0.34], [0.2, -0.46], [1.38, -0.46], [1.38, 0.46], [0.4, 0.44], [-1.5, 0.12]], [0, 0, 0], COLOURS, FAR, pick="k"),
]
screw = [lathe([[0.11, 1.30], [0.10, 1.42], [0.06, 1.50], [0, 1.54]], [0, 0, 0], "plastic_black", NEAR, turn=AHEAD), prism(0.025, [[0.035, -0.10], [0.035, 0.10], [0.08, 0.32], [0.055, 0.50], [0, 0.53], [-0.03, 0.48], [-0.035, 0.10], [-0.035, -0.10], [-0.08, -0.32], [-0.055, -0.50], [0, -0.53], [0.03, -0.48]], [1.43, 0, 0], "pd", MID, turn=[0, 90, 0])]

# ------------------------------------------------------------------ the arms: u runs from the hinge outwards along the arm at rest, v above it
along = lambda u, v: [f"zh + ({u}) * ct + ({v}) * st", f"yh - ({u}) * st + ({v}) * ct"]
at_arm = lambda x, u, v, less=0.0: [x, f"{along(u, v)[1]} - {less}", along(u, v)[0]]
OUT = [0, -90, 0]  # an outline (outwards, up)
D, FOOT = 1.10, -95  # both ends of a cylinder stand as far from the hinge: then it turns by exactly half of what the arm does
ax, ay = f"(zh + {D * co(FOOT):.4f})", f"(yh + {D * si(FOOT):.4f})"
bx, by = f"(zh + {D} * cos(th + 7))", f"(yh - {D} * sin(th + 7))"
chord = lambda a, b: [[0, f"({a}) * sin(cd)", f"({a}) * cos(cd)"], [0, f"({b}) * sin(cd)", f"({b}) * cos(cd)"]]
arm = [
    prism(0.12, [along(-0.10, -0.10), along("al", -0.055), along("al", 0.055), along(0.9, 0.10), along(-0.10, 0.10)], [0, 0, 0], ["metal", "metal2"], ALL, turn=OUT, pick="k"), prism(0.02, [along(0.5, 0.09), along("al - 0.30", 0.05), along("al - 0.34", 0.24), along(0.52, 0.24)], [0, 0, 0], ["metal2", "metal"], NEAR, turn=OUT, pick="k"),
    prism(0.26, SECTION(0.045, 8), at_arm(0, 0, 0), "steel", NEAR, turn=[0, 90, 0]), prism(0.26, SECTION(0.04, 8), at_arm(0, "al", 0), "steel", NEAR, turn=[0, 90, 0]),
    prism(0.03, [[f"{bx} - 0.10", f"{by} + 0.16"], [f"{bx} - 0.06", f"{by} - 0.05"], [f"{bx} + 0.05", f"{by} - 0.05"], [f"{bx} + 0.20", f"{by} + 0.02"]], [f"{SIDE} * 0.075", 0, 0], "metal", NEAR, count=2, turn=OUT),
]
arm_lamps = lamps([box(0.03, 0.12, "lb", at_arm(0, "lb / 2 + 0.62", 0.165, 0.06), ["bulbs_warm", "bulbs_red", "bulbs_white", "bulbs_blue"], MID, turn=["th", 0, 0], pick="k", hide="front back bottom")])
rods = [part("tube", ["pc", "pb"], NEAR, [f"{SIDE} * 0.155", 0, 0], points=SECTION(0.018, 5), path=[[0, "yh - 0.20", "zh"], [0, f"{YP} - 0.30", "zt"]], count=2, pick="k"), bar(0.02, [[0, "yh - 0.20", "zh"], [0, f"{YP} - 0.30", "zt"]], [0, 0, 0], ["pc", "pb"], [1, 1], pick="k")]
barrel = [tube(0.095, chord(-0.04, "short - 0.05"), [0, ay, ax], "pa", MID), tube(0.108, chord(0.0, 0.07), [0, ay, ax], "steel_brushed", NEAR), tube(0.108, chord("short - 0.11", "short - 0.03"), [0, ay, ax], "steel_brushed", NEAR)]
piston = [tube(0.035, chord("0 - short - 0.01", 0.02), [0, by, bx], "chrome", NEAR), prism(0.12, SECTION(0.055, 8), [0, by, bx], "steel", NEAR, turn=[0, 90, 0])]

# ------------------------------------------------------------------ the hub that turns, with its basket and umbrella
umbrella = lambda lv, many: lathe([[0.71, "h - 0.45"], [0.66, "h - 0.29"], [0.51, "h - 0.135"], [0.28, "h - 0.04"], [0, "h"]], [0, 0, 0], COLOURS, lv, count=many, pick="i", sweep=360 / many, turn=[0, f"i * {360 / many}", 0])
hub = [
    lathe([["zh + 0.16", 0.80], ["zh + 0.20", 0.82], ["zh + 0.20", 0.88], ["zh + 0.12", 0.90], [0.20, 0.90]], [0, 0, 0], "metal", MID), cyl(0.19, "yh - 1.0", [0, 0.88, 0], "metal2", MID, hide="top bottom"),
    lathe([["zh - 0.20", "yh - 0.34"], ["zh - 0.08", "yh - 0.28"], ["zh - 0.08", "yh + 0.13"], ["zh - 0.02", "yh + 0.17"], [0, "yh + 0.17"]], [0, 0, 0], "metal", ALL), arms([prism(0.03, [["zh - 0.12", "yh - 0.26"], ["zh + 0.03", "yh - 0.25"], ["zh + 0.08", "yh"], ["zh + 0.03", "yh + 0.08"], ["zh - 0.12", "yh + 0.10"]], [f"{SIDE} * 0.105", 0, 0], "metal2", NEAR, count=2, turn=OUT), box(0.16, 0.16, 0.14, [0, 0.88, ax], "metal2", NEAR), prism(0.20, SECTION(0.04, 8), [0, ay, ax], "steel", NEAR, turn=[0, 90, 0])]),
    # basket and umbrella
    lathe([[0.36, "yh + 0.15"], [0.40, "yh + 0.17"], [0.54, "yh + 0.46"], [0.57, "yh + 0.50"], [0.50, "yh + 0.50"], [0.38, "yh + 0.22"], [0, "yh + 0.22"]], [0, 0, 0], "pa", ALL), lathe([[0.555, "yh + 0.48"], [0.60, "yh + 0.50"], [0.60, "yh + 0.55"], [0.50, "yh + 0.55"]], [0, 0, 0], "pb", MID),
    ring(8, "k * 45", 0, 0, [part("tube", "pa", MID, [0, 0, 0], points=SECTION(0.018, 4), path=[[0, "yh + 0.52", 0.55], [0, "h - 0.44", 0.66]])]), umbrella(MID, 16), umbrella(FAR, 8), lathe([[0, "h - 0.24"], [0.60, "h - 0.40"], [0.705, "h - 0.455"]][::-1], [0, 0, 0], "pd", MID), lathe([[0.705, "h - 0.46"], [0.735, "h - 0.45"], [0.705, "h - 0.42"]], [0, 0, 0], "pb", NEAR),
    lathe([[0.07, "h - 0.01"], [0.075, "h + 0.06"], [0, "h + 0.12"]], [0, 0, 0], "pa", NEAR), lathe([[0.16, "yh + 0.22"], [0.20, "yh + 0.40"], [0.14, "yh + 0.56"], [0, "yh + 0.60"]], [0, 0, 0], "opal_lit", NEAR),
]
hub_lamps = lamps([lathe([["zh - 0.14", "yh - 0.09"], ["zh - 0.075", "yh - 0.09"], ["zh - 0.075", "yh + 0.03"]], [0, 0, 0], "bulbs_warm", MID)] + ring(8, "k * 45", 0.19, 0, [box(0.12, "0.12 * floor((yh - 1.36) / 0.12)", 0.02, [0, 0.93, 0.01], ["bulbs_white", "bulbs_warm"], MID, pick="k", hide="back top bottom")]))

# ------------------------------------------------------------------ the box it stands on, the mat with its runway and clouds
B = 1.06
cloud = lambda s: [[round(s * x, 3), round(s * y, 3)] for x, y in ((-0.62, 0), (0.60, 0), (0.74, 0.12), (0.66, 0.30), (0.44, 0.34), (0.34, 0.52), (0.08, 0.60), (-0.16, 0.50), (-0.24, 0.36), (-0.50, 0.38), (-0.72, 0.24), (-0.74, 0.08))]
base = [
    cyl("rm", 0.012, [0, 0, 0], "sky_mat", ALL, hide="bottom"), lathe([["rm - 0.02", 0.015], ["rm - 0.12", 0.015]], [0, 0, 0], "pd", MID), ring("4 * np", "k * 90 / np", "rp", 0.0135, [box(0.62, 0.004, 0.14, [0, 0, 0], "pd", MID, hide="bottom")]), ring("np", f"(k + 0.5) * 360 / np + {TURN0}", "rp * 0.60", 0.0145, [prism(0.004, cloud(0.62), [0, 0, 0], "pd", NEAR, turn=[-90, 0, 0])]),
    box(2 * B, 0.52, 2 * B, [0, 0.20, 0], "pa", ALL), box(2 * B + 0.08, 0.05, 2 * B + 0.08, [0, 0.72, 0], "pc", MID), box(2 * B + 0.06, 0.05, 2 * B + 0.06, [0, 0.18, 0], "pc", NEAR), cyl("zh + 0.10", 0.05, [0, 0.77, 0], "steel_brushed", MID, hide="bottom"),
    ring(4, "k * 90", B, 0, [prism(0.02, cloud(0.50), ["(j == 0 ? -0.52 : 0.50)", "0.30 + 0.12 * j", 0.008], "pd", NEAR, count=2), prism(0.03, star(0.15, 0.063, 5), [0, 0.46, 0.008], "pb", NEAR)]), lamps(ring(4, "k * 90", B, 0, [box("1.92", 0.12, 0.03, [0, 0.60, 0.006], "bulbs_warm", MID, hide="back left right")]), "pb"),
    # jacks on timber, and the cabinet with its cable
    ring(4, "k * 90 + 45", B * 1.36, 0, [cyl(0.045, 0.34, [0, 0.10, 0], "steel", NEAR), box(0.20, 0.03, 0.20, [0, 0.09, 0], "metal2", NEAR), box(0.34, 0.08, 0.34, [0, 0.01, 0], "weathered", NEAR), bar(0.035, [[0, 0.38, 0], [0, 0.46, -0.20]], [0, 0, 0], "metal2", NEAR)]),
]

# ------------------------------------------------------------------ the fence of eight sides, its gates, the winged sign
hw = "(w / 2 - 0.16)"
SIDE8 = f"({hw} * {2 * math.tan(math.radians(22.5)):.5f})"
GW = 1.28  # a gate and its posts
corner_ = lambda f: (f"{hw} * {math.sin(math.radians(f - 22.5)) / math.cos(math.radians(22.5)):.5f}", f"{hw} * {math.cos(math.radians(f - 22.5)) / math.cos(math.radians(22.5)):.5f}")
beyond = lambda f, d: tuple(f"({c}) + {t:.5f} * ({d})" for c, t in zip(corner_(f), (co(f), -si(f))))  # a point of that side, d from its first corner
fence = [barriers(*corner_(f), f, SIDE8, "nb") for f in (45, 90, 135, 180, 225, 315)] + [barriers(*beyond(f, d), f, f"({SIDE8} - {GW}) / 2", 1) for f in (0, 270) for d in ("0", f"({SIDE8} + {GW}) / 2")]
GATES = [(f, *beyond(f, f"({SIDE8} - {GW}) / 2 + 0.02"), text, name) for f, text, name in ((0, "ENTER", ("Entrada", "Way in")), (270, "EXIT", ("Saída", "Way out")))]
gates = [rides_on(f"gate{q}", at_(x, 0.04, z, leaf(text), str(f))) for q, (f, x, z, text, _) in enumerate(GATES)]
SY = 2.86
feather = lambda s, more=0.0: [[s * x, y] for x, y in ((0.24, 0.05 - more), (1.36, 0.08 - more), (1.56 + more, 0.22), (1.67 + more, 0.47), (1.54, 0.55 + more), (0.24, 0.60 + more))][::s]
sign = [
    *[prism(0.08, feather(s), [0, SY, hw], "pd", ALL) for s in (1, -1)], *[prism(0.06, feather(s, 0.06), [0, SY, hw], "pc", MID) for s in (1, -1)],
    prism(0.16, star(0.40, 0.40, 12), [0, SY + 0.32, hw], "pc", ALL), prism(0.20, star(0.275, 0.275, 10), [0, SY + 0.32, hw], "pd", MID), prism(0.24, star(0.25, 0.105, 5), [0, SY + 0.32, hw], "enamel_blue", MID),
    lamps([lathe([[0.395, -0.03], [0.395, 0.0], [0.275, 0.0]], [0, SY + 0.32, f"{hw} + 0.085"], "bulbs_warm", MID, turn=[90, 0, 0])]), lamps([box(1.20, 0.12, 0.03, [f"{SIDE} * 0.98", SY + 0.655, hw], "bulbs_red", MID, count=2, let=dict(j="i"), hide="left right"), box(1.08, 0.12, 0.03, [f"{SIDE} * 0.92", SY - 0.125, hw], "bulbs_warm", MID, count=2, let=dict(j="i"), hide="left right")], "pb"),
    *[p for text, x in (("FLYING", -0.965), ("PLANES", 0.965)) for p in strokes(text, 0.205, x, SY + 0.22, f"{hw} + 0.055", "pa", 0.021, MID)], box(0.95, 0.2, 0.03, [f"{SIDE} * 0.96", SY + 0.22, f"{hw} + 0.045"], "pa", FAR, count=2, let=dict(j="i")),
    box(0.09, SY + 0.10, 0.09, [f"{SIDE} * 0.74", 0, f"{hw} - 0.08"], "metal", ALL, count=2, let=dict(j="i")), box(0.36, 0.025, 0.5, [f"{SIDE} * 0.74", 0, f"{hw} - 0.08"], "steel", NEAR, count=2, let=dict(j="i")), bar(0.02, [[0, 0.04, -0.28], [0, 1.0, 0]], [f"{SIDE} * 0.74", 0, f"{hw} - 0.10"], "metal", NEAR, count=2, let=dict(j="i")), box(0.36, 0.05, 0.05, [f"{SIDE} * 0.60", SY + 0.30, f"{hw} - 0.06"], "metal", NEAR, count=2, let=dict(j="i")),
]

# ------------------------------------------------------------------ the operator sits in a little control tower; a windsock on its mast
KC = "(w / 2 - 0.98)"
side8 = lambda r: 2 * r * math.tan(math.radians(22.5))
pane = lambda y0, r0, y1, r1, w0, w1: [[-w0, y0, r0], [w0, y0, r0], [w1, y1, r1], [-w1, y1, r1]]
tower = ring(8, "k * 45 + 45", "0", 0, [
    prism(0.05, [[-side8(0.66) / 2, 0.10], [side8(0.66) / 2, 0.10], [side8(0.66) / 2, 1.02], [-side8(0.66) / 2, 1.02]], [0, 0, 0.635], ["pd", "pa"], MID, pick="k"), sheet(0.012, pane(1.06, 0.64, 1.98, 0.84, side8(0.64) / 2 - 0.02, side8(0.84) / 2 - 0.02), [0, 0, 0], "glass", MID),
    part("tube", "pa", MID, [0, 0, 0], points=SECTION(0.03, 4), path=[[side8(0.66) / 2, 1.0, 0.655], [side8(0.86) / 2, 2.0, 0.855]]),
], mid=(KC, KC)) + at_(KC, 0, KC, [
    cyl(0.84, 0.10, [0, 0, 0], "concrete_fair", MID), prism(0.07, star(0.76, 0.76, 4), [0, 1.03, 0], "pc", MID, turn=[-90, 22.5, 0]), lathe([[1.02, 1.98], [1.04, 2.06], [0.98, 2.12], [0.40, 2.24], [0, 2.26]], [0, 0, 0], "pc", ALL), lathe([[0, 1.99], [1.02, 1.985]], [0, 0, 0], "pd", NEAR), lathe([[1.045, 2.03], [1.07, 2.06], [1.03, 2.10]], [0, 0, 0], "pb", NEAR),
    cyl(0.02, 0.9, [0, 2.24, 0], "steel", NEAR), cyl(0.07, 0.12, [0.30, 2.24, 0], "lens_red", NEAR, round=0.03), prism(0.02, [[-0.30, 0], [0.30, 0], [0.24, 0.10], [-0.24, 0.10]], [0, 2.80, 0], "steel_brushed", NEAR), cyl(0.68, 1.95, [0, 0.05, 0], "pd", FAR, top=0.84, hide="top bottom"),
    prism(0.9, [[-0.05, 0], [0.24, 0], [0.24, 0.05], [-0.05, 0.16]], [0, 1.06, 0.34], "graphite", NEAR, turn=[0, 90, 0]), cyl(0.022, 0.02, ["0.24 - 0.12 * j", 1.185, 0.36], ["signal_green", "signal_amber", "signal_red", "led_blue"], NEAR, count=4, pick="j"), cyl(0.17, 0.05, [0, 0.66, -0.08], "plastic_black", NEAR), cyl(0.03, 0.56, [0, 0.10, -0.08], "steel", NEAR, hide="top bottom"), box(0.03, 0.10, 0.04, [0.18, 0.56, -0.67], "brass", NEAR),
], "225")
WX, WZ = f"(0 - {KC} - 0.2)", f"({KC} + 0.2)"
sock = [cyl(0.04, 3.5, [WX, 0, WZ], "pd", ALL), cyl(0.26, 0.10, [WX, 0, WZ], "concrete_fair", NEAR), ball(0.07, [WX, 3.54, WZ], "pa", NEAR), lathe([["0.19 - 0.024 * i", "0.24 * i"], ["0.166 - 0.024 * i", "0.24 * i + 0.24"], ["0.156 - 0.024 * i", "0.24 * i + 0.24"], ["0.18 - 0.024 * i", "0.24 * i"]], [f"{WX} + 0.09", 3.24, WZ], ["enamel_orange", "pd"], ALL, count=5, pick="i", turn=[90, 82, 0]), part("tube", "steel", NEAR, [f"{WX} + 0.09", 3.24, WZ], points=SECTION(0.01, 4), path=[[0.19 * si(q * 45) * 0.12, 0.19 * co(q * 45), 0.19 * si(q * 45)] for q in range(8)] + [[0, 0.19, 0]]), bar(0.012, [[0, 0.19, 0], [-0.10, 0.19, 0]], [f"{WX} + 0.09", 3.24, WZ], "steel", NEAR)]

# ------------------------------------------------------------------ what moves. An arm is lifted, and rides two slow swings of its own that both begin upwards: so it is never lower than at rest, whenever the ride is stopped.
# What hangs on it by a hinge turns back by as much (the plane), and a cylinder turns by half.
ANG = f"(i * 360 / np + {TURN0})"
place = lambda out, up: [f"({out}) * sin({ANG})", up, f"({out}) * cos({ANG})"]
SHARE = dict(lift="0.8 * fly", one="0.64 * fly * (0.5 + 0.5 * cos(i * 150))", two_="0.64 * fly * (0.5 - 0.5 * cos(i * 150))")
CLOCK = dict(lift=dict(seconds=4), one=dict(seconds=16, loop=True, sway=True), two_=dict(seconds=10, loop=True, sway=True))


def chain(ids, start, out, up, part_of, order, name):
    """Three hinges one on the other at one place: the lift and the two swings, each times `part_of`; the last one carries the parts."""
    made, under = [], start
    for key, id in zip(order, ids):
        made.append(dict(id=id, **{"with": "spin"}, name=two(*name), kind="hinge", each="np", axis=[f"cos({ANG})", 0, f"0 - sin({ANG})"], at=place(out, up), open=f"{part_of} * {SHARE[key]}", on=under, **CLOCK[key]))
        under = id
    return made


UPWARD, BACKWARD = ("lift", "one", "two_"), ("two_", "one", "lift")
MOVES = [dict(id="spin", name=two("Voar", "Fly"), kind="hinge", axis=[0, 1, 0], at=[0, 0, 0], open=-360, seconds=11, loop=True),
         *chain(("arm_a", "arm_b", "arm"), "spin", "zh", "yh", -1, UPWARD, ("Braços", "Arms")), *chain(("plane_a", "plane_b", "plane"), "arm", "zt", f"{YP} - 0.10", 1, BACKWARD, ("Aviões", "Planes")), *chain(("rod_a", "rod_b", "rod"), "spin", "zh", "yh - 0.20", -1, UPWARD, ("Hastes", "Rods")),
         *chain(("barrel_a", "barrel_b", "barrel"), "spin", ax, ay, -0.5, UPWARD, ("Cilindros", "Cylinders")), *chain(("piston_a", "piston_b", "piston"), "arm", bx, by, 0.5, BACKWARD, ("Êmbolos", "Pistons")),
         dict(id="screw", **{"with": "spin"}, name=two("Hélices", "Propellers"), kind="hinge", each="np", axis=[f"0 - cos({ANG})", 0, f"sin({ANG})"], at=place("rp", YP), open=360, seconds=1.4, loop=True, on="plane")]

ride = recipe("flying_planes", "Little aeroplanes", "Market sizes: children's plane ride (Mini Jet type) with 6 planes on 11 m or 8 planes on 12.5 m, 5.2 turns per minute, 4.2 m high at work. From photographs: biplanes for two, 2.9 m long and 2.2 m across the wings, umbrella 3.2 to 3.4 m up",
    ["w", "max(h + 0.12, 3.64)", "w"],
    [length("w", "Largura com a grade", "Width with the fence", 11.0, 10.8, 15, "r"), length("h", "Altura do guarda-sol", "Height of the umbrella", 3.4, 3.35, 3.6, "y"), angle("fly", "Quanto os aviões sobem", "How far the planes rise", 40, 26, 42),
     PAINT("pa", "Primeira cor", "First colour", "enamel_red"), PAINT("pb", "Segunda cor", "Second colour", "enamel_yellow"), PAINT("pc", "Terceira cor", "Third colour", "enamel_green"), PAINT("pe", "Quarta cor", "Fourth colour", "enamel_purple"), PAINT("pd", "Cor clara", "Light colour", "enamel_cream"),
     stuff("seat", "Assentos", "Seats", "leather_black", "leather plastic fabric"), PAINT("metal", "Braços", "Arms", "enamel_purple"), PAINT("metal2", "Braços, segunda cor", "Arms, second colour", "enamel_red"), PAINT("bars", "Grade", "Fence", "galvanised"), switch("lit", "Luzes", "Lights", True)],
    [base, rides_on("spin", [hub, hub_lamps]), arms(arm, "arm"), arms(arm_lamps, "arm"), arms(rods, "rod"), arms(barrel, "barrel"), arms(piston, "piston"), flock(plane), flock(screw, "screw"), fence, gates, sign, tower, sock],
    dict(rp="w / 2 - 2.36", np="floor(2 * pi * rp / 3.28)", zh="max(0.45, 0.07 * np)", yh="h - 1.24", zt="rp - 0.55", al=f"sqrt((zt - zh) * (zt - zh) + (yh - {YP - 0.10:.2f}) * (yh - {YP - 0.10:.2f}))", th=f"atan2(yh - {YP - 0.10:.2f}, zt - zh)", ct="cos(th)", st="sin(th)", cd=f"({FOOT} - th - 7) / 2 + 90", short=f"min(1.03, {2 * D} * sin(({-FOOT} - th - 7) / 2))", lb="0.12 * floor((al - 1.0) / 0.12)", rm="w / 2 - 0.62", nb=f"round({SIDE8} / 2.2)"),
    over=0.16, loose=True, clear=dict(front=2),
    moving=[*MOVES, *[dict(id=f"gate{q}", name=two(*name), kind="hinge", axis=[0, 1, 0], at=[x, 0, z], open=92, seconds=1.2) for q, (_, x, z, _, name) in enumerate(GATES)]],
    lights=[dict(at=[0, "h + 0.6", 0], lumens=1500, kelvin=3000, when="lit"), dict(at=["2.0 * sin(i * 120)", 2.6, "2.0 * cos(i * 120)"], count=3, lumens=1500, kelvin=2900, when="lit"), dict(at=[0, 3.0, f"{hw} + 1.1"], lumens=900, kelvin=2900, when="lit"), dict(at=[KC, 1.8, KC], lumens=400, kelvin=3000, when="lit")],
    anchors=[anchor("seat", "sit", [f"rp * sin(aa_) + (floor(i / np) * 0.62 - 0.08) * cos(aa_)".replace("aa_", f"(i % np * 360 / np + {TURN0})"), YP - 0.20, f"rp * cos(aa_) - (floor(i / np) * 0.62 - 0.08) * sin(aa_)".replace("aa_", f"(i % np * 360 / np + {TURN0})")], f"(i % np * 360 / np + {TURN0}) - 90", count="2 * np"), anchor("way_in", "stand", [0, 0, f"{hw} - 0.8"], 180), anchor("operator", "hand", [f"{KC} - 0.24", 1.1, f"{KC} - 0.24"], 225)],
    facts=[fact("planes", "Aviões", "Planes", "np"), fact("seats", "Lugares", "Seats", "2 * np"), fact("high", "Altura das asas no ponto mais alto", "Wings at the highest", f"yh + al * sin(1.44 * fly - th) + {0.10 + 0.63:.2f}", "m")])

if __name__ == "__main__":
    save(ride)
