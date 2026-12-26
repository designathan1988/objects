"""city.rides: jumping places round a platform with leaning masts: each mast serves the two inflated trampolines beside it, and every harness hangs on rubber
cords between two masts. Usage: python tools/families/ride_bungee_trampoline.py"""
import math

from lib import *
from ride_mexican_hat import PAINT, SECTION, SIDE, at_, co, lamps, leaf, pairs, pipe, ring, rides_on, si, star
from ride_round_up import barriers, strokes

SKIN = ["pa", "pb"]
YD, ZF, YF = 0.90, 1.02, 0.95  # the platform's deck; the foot of a mast: how far out and how high
YB, YR, HIP = 0.55, 1.52, 0.27  # a trampoline's bed; the hip rings of a harness at rest, and how far each is from its middle
RT, TW, TH = 1.32, 0.28, 0.305  # a trampoline: its radius, half the width and half the height of its ring
PLACE, MASTS = "k * 360 / np", "(k + 0.5) * 360 / np"
places = lambda parts, id=None: ring("np", PLACE, "dt", 0, parts, id)
masts = lambda parts: ring("np", MASTS, "0", 0, parts)
SEEN = [0, -90, 0]  # an outline (outwards, up)

# ------------------------------------------------------------------ the masts: from (ZF, YF) to (rm, ht), where the pulleys are
up_ = lambda t, off=0.0: [f"{ZF} + (rm - {ZF}) * ({t}) - {off} * se", f"{YF} + (ht - {YF}) * ({t}) + {off} * ce"]  # a point along the mast (0 to 1), `off` metres towards its inner, upper side
line = lambda a, b, x=0.0, off=0.0: [[x, up_(a, off)[1], up_(a, off)[0]], [x, up_(b, off)[1], up_(b, off)[0]]]
strip = lambda t, off, m: box(0.12, 0.03, "ls", [0, f"{up_(t, off)[1]} - 0.015", up_(t, off)[0]], m, MID, turn=["0 - el", 0, 0], hide="front back")
mast = [
    tube(0.082, line(0, 0.36), [0, 0, 0], "metal", MID), tube(0.072, line(0.36, 0.70), [0, 0, 0], "metal", MID), tube(0.062, line(0.70, 1), [0, 0, 0], "metal", MID), bar(0.07, line(0, 1), [0, 0, 0], "metal", FAR), *[tube(0.108, line(t - 0.007, t + 0.007), [0, 0, 0], "steel_brushed", NEAR) for t in (0.36, 0.70)],
    # its foot: cheeks and pin on the platform
    prism(0.03, [[ZF - 0.24, YD], [ZF + 0.16, YD], [ZF + 0.10, YF + 0.12], [ZF - 0.06, YF + 0.12]], [f"{SIDE} * 0.11", 0, 0], "pc", NEAR, count=2, turn=SEEN), prism(0.32, SECTION(0.035, 8), [0, YF + 0.02, ZF], "steel", NEAR, turn=[0, 90, 0]), box(0.44, 0.03, 0.52, [0, YD, ZF - 0.04], "pc", NEAR),
    # its head: two pulleys in their cases, a pennant
    lathe([[0.03, -0.10], [0.11, -0.085], [0.135, -0.03], [0.135, 0.03], [0.11, 0.085], [0.03, 0.10]], [f"{SIDE} * 0.05", "ht", "rm"], "graphite", MID, count=2, turn=[90, 0, 0]), cyl(0.03, 0.34, [0, "ht", "rm"], "steel", NEAR), bar(0.012, [[0, "ht + 0.1", "rm"], [0, "ht + 0.82", "rm"]], [0, 0, 0], "steel", MID), prism(0.008, [[0.01, 0], [0.52, 0.12], [0.01, 0.26]], [0, "ht + 0.53", "rm"], ["pc", "pb"], MID, pick="k"),
    # ropes from the winches to the head, and the net in the angle
    part("tube", "rope_marine", NEAR, [0, 0, 0], points=SECTION(0.009, 3), path=[[f"{SIDE} * 0.17", YD + 0.17, ZF - 0.36], [f"{SIDE} * 0.06", "ht", "rm - 0.12"]], count=2),
    prism(0.012, [[0.30, YD + 0.04], [ZF - 0.12, YD + 0.04], up_(0.60, 0.09), up_(0.56, 0.12)], [0, 0, 0], "net_blue", ALL, turn=SEEN), part("tube", "pc", MID, [0, 0, 0], points=SECTION(0.016, 4), path=[[0, YD + 0.04, 0.30], [0, up_(0.58, 0.12)[1], up_(0.58, 0.12)[0]]]),
    # winches
    box(0.20, 0.22, 0.24, [f"{SIDE} * 0.22", YD, ZF - 0.42], "graphite", MID, count=2, round=0.012), prism(0.12, SECTION(0.075, 10), [f"{SIDE} * 0.38", YD + 0.12, ZF - 0.42], "steel_brushed", NEAR, count=2, turn=[0, 90, 0]),
    # spare cords in bundles under the head
    *[part("tube", "cord_red", NEAR, [x, "ht - 0.10", f"rm + {z}"], points=SECTION(0.010, 3), path=[[0, 0, 0], [-0.02, -0.6 * y, 0.02], [-0.01, -0.95 * y, 0], [0.03, -y, 0], [0.07, -0.95 * y, 0], [0.08, -0.55 * y, -0.02], [0.04, 0, 0]]) for x, z, y in ((-0.06, 0.16, 1.05), (0.02, 0.18, 1.30))],
]
mast_lamps = lamps([strip(0.52, 0.105, ["bulbs_red", "bulbs_warm"]) | {"pick": "k"}, strip(0.52, -0.105, ["bulbs_warm", "bulbs_red"]) | {"pick": "k"}])
stays = places([part("tube", "steel", NEAR, [0, 0, 0], points=SECTION(0.006, 3), path=[[f"xm * {t}", f"ht + 0.05 - {round(0.34 * (1 - t * t), 3)}", 0] for t in (-1, -0.5, 0, 0.5, 1)])])

# ------------------------------------------------------------------ the platform, its jacks, the sign in the middle
platform = [
    cyl(1.42, 0.05, [0, YD - 0.05, 0], "tread_bright", ALL, hide="bottom"), lathe([[1.40, YD - 0.24], [1.445, YD - 0.24], [1.445, YD - 0.03], [1.40, YD]], [0, 0, 0], "pc", ALL), lamps([lathe([[1.40, YD - 0.20], [1.452, YD - 0.20], [1.452, YD - 0.08]], [0, 0, 0], "bulbs_warm", MID)]), lathe([[0, YD - 0.10], [1.40, YD - 0.10]], [0, 0, 0], "graphite", NEAR),
    masts([box(0.12, 0.14, 1.0, [0, YD - 0.23, 1.45], "metal", MID, hide="back"), cyl(0.05, YD - 0.10, [0, 0.10, 1.88], "steel", MID), cyl(0.07, 0.22, [0, YD - 0.28, 1.88], "pc", NEAR), box(0.32, 0.03, 0.32, [0, 0.08, 1.88], "metal", NEAR), box(0.46, 0.08, 0.46, [0, 0, 1.88], "weathered", NEAR), bar(0.03, [[0, 0.18, 1.80], [0, YD - 0.20, 1.10]], [0, 0, 0], "metal", NEAR)]),
    places([box(1.3, 0.34, 0.22, [0, 0.04, "0 - dt + 1.0"], "concrete_fair", NEAR, round=0.02), box(0.08, YD - 0.2, 0.08, [f"{SIDE} * 0.5", 0, "0 - dt + 1.18"], "metal", NEAR, count=2)]),
    cyl(0.09, 2.3, [0, YD, 0], "pc", MID), cyl(0.24, 0.05, [0, YD, 0], "metal", NEAR), lathe([[0.20, 0], [0.30, 0.10], [0.30, 0.22], [0.20, 0.32], [0, 0.36]], [0, YD + 2.24, 0], "mirror_clean", MID), lathe([[0.31, YD + 2.36], [0.34, YD + 2.40], [0.31, YD + 2.44]], [0, 0, 0], "pb", NEAR),
]
SY, SH = 2.36, 0.54
sign = ring("np", PLACE, "rs", SY, [
    prism(0.07, [["0 - sw", 0], ["sw", 0], ["sw + 0.10", SH, 0, 0.10], ["0 - sw - 0.10", SH]], [0, 0, 0], "pc", ALL), prism(0.09, [["0 - sw + 0.10", 0.10], ["sw - 0.10", 0.10], ["sw - 0.03", SH - 0.06, 0, 0.09], ["0 - sw + 0.03", SH - 0.06]], [0, 0, 0], ["pd", "pb"], MID, pick="k"),
    bar(0.022, [[0, 0.12, "0 - rs"], [0, 0.12, 0]], [0, 0, 0], "metal", NEAR), bar(0.022, [[0, 0.44, "0 - rs"], [0, 0.44, 0]], [0, 0, 0], "metal", NEAR), strokes("BUNGEE", 0.225, 0, 0.17, 0.062, "pa", 0.026, MID)]) + lamps(ring("np", PLACE, "rs", SY, [box("1.92 * sw", 0.12, 0.03, [0, -0.02, 0.04], "bulbs_warm", MID, hide="back left right")]))

# ------------------------------------------------------------------ the trampolines
turn_ = lambda n, c, r, h, y: [[round(c + r * co(360 * q / n - 90), 4), round(y + h * si(360 * q / n - 90), 4)] for q in range(n + 1)]
sector = lambda n, lv: lathe(turn_(n, RT - TW, TW, TH, TH + 0.01), [0, 0, 0], SKIN, lv, count=8, pick="j", sweep=45, turn=[0, "j * 45 - 90 - 22.5", 0])
BED = 0.885
lace = [[round(r * si(q * 7.5), 4), y, round(r * co(q * 7.5), 4)] for q in range(48) for r, y in ((((BED + 0.10), 2 * TH + 0.018) if q % 2 else (BED - 0.05, YB + 0.008)),)]
trampoline = [
    cyl(RT + 0.16, 0.010, [0, 0, 0], "tarp_green", MID, hide="bottom"), sector(14, NEAR), sector(8, [1, 1]), lathe(turn_(5, RT - TW, TW, TH, TH + 0.01), [0, 0, 0], ["pa", "pb"], FAR, count=2, pick="j", sweep=180, turn=[0, "j * 180", 0]),
    lathe([[BED, YB], [BED * 0.55, YB - 0.018], [0, YB - 0.028]], [0, 0, 0], "bed_black", ALL), lathe([[BED - 0.004, YB + 0.004], [BED - 0.07, YB + 0.003]], [0, 0, 0], "pc", NEAR), part("tube", "pd", NEAR, [0, 0, 0], points=SECTION(0.007, 3), path=lace + [lace[0]]), prism(0.05, star(0.26, 0.11, 5), [0, YB - 0.052, 0], "pb", NEAR, turn=[-90, 0, 0]),
    # a valve, handles, two steps to climb in
    cyl(0.035, 0.03, [f"{(RT - 0.01) * si(-60):.3f}", TH, f"{(RT - 0.01) * co(-60):.3f}"], "plastic_black", NEAR), box(0.62, 0.19, 0.32, [0, 0.01, RT + 0.42], "pc", MID, round=0.015), box(0.62, 0.38, 0.28, [0, 0.01, RT + 0.13], "pc", MID, round=0.015), box(0.54, 0.012, 0.22, [0, "j == 0 ? 0.195 : 0.385", f"{RT} + (j == 0 ? 0.43 : 0.14)"], "rubber", NEAR, count=2),
]

# ------------------------------------------------------------------ the harness at rest, its hip rings YR over the ground
THIGH = [[round(0.105 + 0.092 * co(q * 36), 4), round(-0.215 + 0.105 * co(q * 36), 4), round(0.112 * si(q * 36), 4)] for q in range(10)]  # a leg loop: high at the hip, low between the legs
mirror = lambda path, s: [[round(s * x, 4), y, z] for x, y, z in path]
webbing = lambda path, m="plastic_black", wide=0.021, lv=NEAR: part("tube", m, lv, [0, YR, 0], points=[[-0.004, -wide], [0.004, -wide], [0.004, wide], [-0.004, wide]], path=path)
harness = [
    # a padded belt, higher at the back, with its strap and buckle
    lathe([[0.148, -0.060], [0.172, -0.052], [0.180, 0.0], [0.172, 0.052], [0.148, 0.060], [0.142, 0.0], [0.148, -0.060]], [0, YR, 0], "belt", MID), lathe([[0.150, 0.03], [0.176, 0.03], [0.172, 0.135], [0.158, 0.150], [0.146, 0.135], [0.150, 0.03]], [0, YR, 0], "belt", MID, sweep=150, turn=[0, 15, 0]), lathe([[0.177, -0.026], [0.187, -0.02], [0.187, 0.02], [0.177, 0.026]], [0, YR, 0], "plastic_black", NEAR), box(0.085, 0.062, 0.018, [0, YR - 0.031, 0.188], "chrome", NEAR, round=0.004), webbing([[0.03, -0.02, 0.195], [0.036, -0.12, 0.200], [0.030, -0.20, 0.196]]),
    # two loops for the legs, the straps that hold them, the webbing out to the hip rings
    *[p for s in (-1, 1) for p in (part("tube", "belt", MID, [0, YR, 0], points=[[-0.012, -0.030], [0.012, -0.030], [0.012, 0.030], [-0.012, 0.030]], path=(lambda q: q + [q[0]])(mirror(THIGH, s))), webbing(mirror([[0.10, -0.03, 0.150], [0.115, -0.20, 0.122]], s)), webbing(mirror([[0.10, -0.03, -0.150], [0.115, -0.20, -0.122]], s)), webbing(mirror([[0.176, 0.0, 0], [0.198, -0.10, 0]], s)))], webbing([[-0.012, -0.315, 0], [0.012, -0.315, 0]], "plastic_black", 0.030),
    box(0.10, 0.045, 0.012, [f"{SIDE} * 0.225", YR - 0.022, 0], "plastic_black", NEAR, count=2), lathe([[0.022, -0.006], [0.034, -0.006], [0.034, 0.006], [0.022, 0.006]], [f"{SIDE} * {HIP}", YR, 0], "chrome", NEAR, count=2, turn=[90, 0, 0]), box(0.40, 0.46, 0.32, [0, YR - 0.34, 0], "belt", FAR, hide="top"),
]
# the cords: the lower rope turns about the hip ring and rides with the harness; the upper bundle slides along it, its head in the pulley
ray = lambda a, b: [[f"{SIDE} * sin(pr) * ({a})", f"cos(pr) * ({a})", 0], [f"{SIDE} * sin(pr) * ({b})", f"cos(pr) * ({b})", 0]]
hip = [f"{SIDE} * {HIP}", YR, 0]
rope = [tube(0.015, ray(0.03, "lr"), hip, "cord_red", MID, count=2), tube(0.034, ray(0.10, 0.17), hip, "pvc_white", NEAR, count=2), tube(0.018, ray(0.02, 0.11), hip, "steel", NEAR, count=2), bar(0.018, ray(0.03, "l0"), hip, "cord_red", FAR, count=2)]
bundle = [tube(0.022, ray("l0 - lb", "l0 - 0.02"), hip, "cord_red", MID, count=2), tube(0.027, ray("l0 - lb - 0.02", "l0 - lb + 0.06"), hip, "plastic_black", NEAR, count=2), tube(0.027, ray("l0 - lb * 0.5", "l0 - lb * 0.5 + 0.05"), hip, "plastic_black", NEAR, count=2)]
cords = lambda parts, id: rides_on(id, places(parts))

# ------------------------------------------------------------------ round it: barriers, gates, cones, the counter under its parasol
hw = "(w / 2 - 0.16)"
XE = f"(0 - {hw} + 1.30)"  # the middle of the way in, and of the way out at the back
fence = [barriers(f"{XE} + 0.64", hw, 0, f"(2 * {hw} - 1.94)", "round((w - 2.2) / 2.3)"), barriers(f"0 - {hw}", hw, 0, "0.66", 1), barriers(hw, hw, 90, f"2 * {hw}", "round(w / 2.35)"), barriers(f"0 - {hw}", f"0 - {hw}", -90, f"2 * {hw}", "round(w / 2.35)"), barriers(hw, f"0 - {hw}", 180, f"(2 * {hw} - 1.94)", "round((w - 2.2) / 2.3)"), barriers(f"{XE} - 0.64", f"0 - {hw}", 180, "0.66", 1)]
GATES = [(f"{XE} - 0.62", hw, 0, "ENTER", ("Entrada", "Way in")), (f"{XE} + 0.62", f"0 - {hw}", 180, "EXIT", ("Saída", "Way out"))]
gates = [rides_on(f"gate{q}", at_(x, 0.04, z, leaf(text), str(yaw))) for q, (x, z, yaw, text, _) in enumerate(GATES)]
cones = masts([box(0.36, 0.03, 0.36, [0, 0, "dt + 1.55"], "enamel_orange", MID), cyl(0.13, 0.52, [0, 0.03, "dt + 1.55"], "enamel_orange", ALL, top=0.03, hide="bottom"), lathe([[0.099, 0.20], [0.074, 0.34]], [0, 0, "dt + 1.55"], "pd", NEAR)])
KX, KZ, CR = "(w / 2 - 1.42)", "(w / 2 - 1.42)", 0.82
kiosk = at_(KX, 0, KZ, [
    cyl(CR + 0.10, 0.06, [0, 0, 0], "tread_dark", MID), lathe([[CR - 0.03, 0.06], [CR, 0.06], [CR, 1.0], [CR - 0.03, 1.0]], [0, 0, 0], ["pa", "pd"], MID, count=10, pick="j", sweep=29.5, turn=[0, "j * 29.5 - 57", 0]), lathe([[CR - 0.26, 1.0], [CR + 0.06, 1.0], [CR + 0.08, 1.025], [CR + 0.06, 1.05], [CR - 0.26, 1.05]], [0, 0, 0], "pc", ALL, sweep=295, turn=[0, -57, 0]),
    lathe([[CR, 0.02], [CR, 1.0]], [0, 0, 0], "pa", FAR, sweep=295, turn=[0, -57, 0]), bar(0.035, [[0, 0.06, 0], [0, 2.3, 0]], [0, 0, 0], "steel", FAR), cyl(0.035, 2.50, [0, 0.06, 0], "steel", MID), cyl(0.18, 0.08, [0, 0.06, 0], "graphite", NEAR), lathe([[1.22, 2.22], [0.95, 2.42], [0.50, 2.60], [0.05, 2.70]], [0, 0, 0], ["pa", "pb"], MID, count=12, pick="j", sweep=30, turn=[0, "j * 30", 0]), lathe([[0.05, 2.68], [1.215, 2.20]], [0, 0, 0], "pd", NEAR), lathe([[1.22, 2.22], [0.05, 2.70]], [0, 0, 0], "pa", FAR), prism(0.010, [[-0.31, 0], [-0.22, -0.13], [0, -0.18], [0.22, -0.13], [0.31, 0]], [f"1.205 * sin(j * 30 + 15)", 2.225, "1.205 * cos(j * 30 + 15)"], ["pb", "pa"], NEAR, count=12, pick="j", turn=[0, "j * 30 + 15", 0]), lathe([[0.05, 2.69], [0.06, 2.78], [0, 2.82]], [0, 0, 0], "pc", NEAR),
    prism(0.56, [[-0.12, 0], [0.13, 0], [0.13, 0.04], [-0.12, 0.13]], [0, 1.05, CR - 0.12], "graphite", NEAR, turn=[0, 90, 0]), cyl(0.024, 0.02, ["0.18 - 0.12 * j", 1.14, CR - 0.10], ["signal_green", "signal_amber", "signal_red", "led_blue"], NEAR, count=4, pick="j"), cyl(0.17, 0.05, [0.05, 0.64, -0.26], "plastic_black", NEAR), cyl(0.03, 0.58, [0.05, 0.06, -0.26], "steel", NEAR, hide="top bottom"),
], "225") + at_(KX, 0, KZ, [
    prism(0.04, [[-0.44, 0], [0.44, 0], [0.44, 0.30], [-0.44, 0.30]], [0, 1.05, CR + 0.01], "pc", MID), strokes("TICKETS", 0.135, 0, 1.13, CR + 0.036, "pb", 0.013, NEAR),
], "0")

# ------------------------------------------------------------------ what moves: a lift and two swings of their own time, for the harness, the ropes that turn on it and the bundles that slide on the ropes
AP, AC = "(i * 360 / np)", "(floor(i / 2) * 360 / np)"  # the place of a harness, of a cord
S_ = "(i % 2 == 0 ? -1 : 1)"
PART = lambda w: dict(lift="0.55", jump=f"0.45 * ({w})", hop=f"0.45 * (1 - ({w}))")
# the quick swing has at most a third of the jump and the slow one takes 4.6 s: so no harness dips into its trampoline even when it is stopped as soon as it is started
W1, W2 = "0.35 * (0.5 + 0.5 * cos(i * 137))", "0.35 * (0.5 + 0.5 * cos(floor(i / 2) * 137))"
TIMES = dict(lift=dict(seconds=2), jump=dict(seconds=2.6, loop=True, sway=True), hop=dict(seconds=4.6, loop=True, sway=True))
WITH = {"with": "jump"}
MOVES = []
for under, key in ((None, "jump"), ("jump", "lift"), ("lift", "hop")):
    MOVES.append(dict(id=key, **({} if key == "jump" else WITH), name=two("Pular", "Jump"), kind="slide", axis=[0, 1, 0], each="np", open=f"rise * {PART(W1)[key]}", **TIMES[key], **({"on": under} if under else {})))
under = "hop"
for key in ("jump", "lift", "hop"):
    MOVES.append(dict(id=f"rope_{key}", **WITH, name=two("Cordas", "Ropes"), kind="hinge", each="2 * np", axis=[f"sin({AC})", 0, f"cos({AC})"], at=[f"dt * sin({AC}) + {S_} * {HIP} * cos({AC})", YR, f"dt * cos({AC}) - {S_} * {HIP} * sin({AC})"], open=f"0 - {S_} * (p1 - p0) * {PART(W2)[key]}", on=under, **TIMES[key]))
    under = f"rope_{key}"
for key in ("jump", "lift", "hop"):
    MOVES.append(dict(id=f"bundle_{key}", **WITH, name=two("Elásticos", "Rubber cords"), kind="slide", each="2 * np", axis=[f"{S_} * sin(pr) * cos({AC})", "cos(pr)", f"0 - {S_} * sin(pr) * sin({AC})"], open=f"(l1 - l2) * {PART(W2)[key]}", on=under, **TIMES[key]))
    under = f"bundle_{key}"

ride = recipe("bungee_trampoline", "Bungee trampoline", "Market sizes: portable bungee trampoline for 4 jumpers (5 or 6 with more masts), on about 10 x 10 m, masts of 6 to 7 m. From photographs: mast heads 4.4 m from the middle and 5.8 m up, trampolines 2.6 m across and 0.6 m high, 3.1 m from the middle",
    ["w", "h + 0.86", "w"],
    [length("w", "Largura com a grade", "Width with the fence", 11.6, 11.2, 14, "r"), length("h", "Altura dos mastros", "Height of the masts", 6.0, 5.6, 6.8, "y"), count("np", "Lugares para pular", "Jumping places", 4, 4, 6), ratio("bounce", "Altura do pulo", "Height of the jump", 0.8, 0.4, 1),
     PAINT("pa", "Primeira cor (trampolins)", "First colour (trampolines)", "enamel_blue"), PAINT("pb", "Segunda cor (trampolins)", "Second colour (trampolines)", "enamel_yellow"), PAINT("pc", "Terceira cor (base, letreiro)", "Third colour (base, sign)", "enamel_red"), PAINT("pd", "Cor clara", "Light colour", "enamel_cream"),
     stuff("belt", "Cintos", "Harnesses", "cloth_terracotta", "fabric leather plastic"), PAINT("metal", "Mastros", "Masts", "alu_natural"), PAINT("bars", "Grade", "Fence", "galvanised"), switch("lit", "Luzes", "Lights", True)],
    [platform, masts(mast), masts(mast_lamps), stays, sign, places(trampoline), rides_on("hop", places(harness)), cords(rope, "rope_hop"), cords(bundle, "bundle_hop"), fence, gates, cones, kiosk],
    dict(dt="w / 2 - 2.70", rm="dt / cos(180 / np)", xm="dt * tan(180 / np)", ht="h - 0.17", el=f"atan2(ht - {YF}, rm - {ZF})", se="sin(el)", ce="cos(el)", lm=f"(rm - {ZF}) / cos(el)", ls="0.12 * floor(lm * 0.74 / 0.12)", rs="0.92 / tan(180 / np)", sw=0.84,
         xc=f"xm - {HIP}", y0=f"ht - {YR}", l2="sqrt(xc * xc + y0 * y0)", rise="min(bounce * (y0 - 1.3), y0 - sqrt(max((l2 + 0.60) * (l2 + 0.60) / 4 - xc * xc, 1)))", p0="atan2(xc, y0)", p1="atan2(xc, y0 - rise)", pr="p0 + (atan2(xc, y0 - rise / 2) - (p0 + p1) / 2) / 2", l1="sqrt(xc * xc + (y0 - rise) * (y0 - rise))", l0="l2", lr="l1 - 0.12", lb="min(l0 - lr + 0.25, l1 - 0.35)"),
    over=0.16, loose=True, clear=dict(front=2),
    moving=[*MOVES, *[dict(id=f"gate{q}", name=two(*name), kind="hinge", axis=[0, 1, 0], at=[x, 0, z], open=92, seconds=1.2) for q, (x, z, _, _, name) in enumerate(GATES)]],
    lights=[dict(at=[0, "ht * 0.72", 0], lumens=3200, kelvin=3000, when="lit"), dict(at=["dt * sin(i * 360 / np)", 3.4, "dt * cos(i * 360 / np)"], count="np", lumens=700, kelvin=2900, when="lit"), dict(at=[KX, 2.0, KZ], lumens=500, kelvin=3000, when="lit")],
    anchors=[anchor("jump", "stand", ["dt * sin(i * 360 / np)", YB, "dt * cos(i * 360 / np)"], "i * 360 / np", count="np"), anchor("way_in", "stand", [XE, 0, f"{hw} - 0.8"], 180), anchor("operator", "hand", [f"{KX} - 0.4", 1.1, f"{KZ} - 0.4"], 45)],
    facts=[fact("places", "Lugares para pular", "Jumping places", "np"), fact("jump", "Altura do pulo", "Height of the jump", "rise", "m"), fact("masts", "Altura dos mastros", "Height of the masts", "h", "m")])

if __name__ == "__main__":
    save(ride)
