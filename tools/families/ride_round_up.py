"""city.rides: the Round Up, a round cage in which people stand with their backs to the wall. It turns level on its hub; then an arm
hinged at the end of its trailer, under the rim, lifts it like a lid: the low rim stays where it was, the far one goes high up. Usage: python tools/families/ride_round_up.py"""
import math

from lib import *
from ride_mexican_hat import LETTERS, PAINT, SECTION, SIDE, at_, co, diamond, eased_path, lamps, leaf, pairs, pipe, ring, rides_on, si, star

# Heights that never change: the wheel's floor and the foot of its spokes, the boom's hinge, the landing
YF, YU, YH, YP = 2.42, 2.22, 1.80, 2.38
WALL = 1.86  # how high the cage is

# ------------------------------------------------------------------ the cage: panels of three places, each bulging outwards between its posts
RP = "(rr - 0.24)"  # the posts stand on this radius
BULGE = ((0, 0), (0.15, 0.60), (0.36, 0.97), (0.64, 0.97), (0.85, 0.60))
BROAD = ((0, 0), (0.28, 0.88), (0.72, 0.88))  # the same for the middle distance


def scallop(more=0.0, y=0.0, cut=(0, 1), deep=0.19, sag=0.0, form=BULGE):
    """A path along the wall of one panel, over its three places, `more` metres outside it. `cut` keeps a part of one place only (the slot is `q_`)."""
    whole = cut == (0, 1)
    out = []
    for s in range(3) if whole else (0,):
        for t, f in form:
            if cut[0] <= t <= cut[1]:
                a = f"da * {round(s - 1.5 + t, 3)}" if whole else f"da * (q_ + {round(t - 0.5, 3)})"
                r = f"({RP} + {round(more + deep * f, 4)})"
                out.append([f"{r} * sin({a})", round(y - sag * f, 4), f"{r} * cos({a})"])
    if whole:
        out.append([f"({RP} + {more}) * sin(da * 1.5)", y, f"({RP} + {more}) * cos(da * 1.5)"])
    return out




def grid(low, high, wires=5):
    """One wire that goes up and down along the wall of a panel: with the hoops across it, the wire mesh."""
    out, line = [], [(s + t, f) for s in range(3) for t, f in BULGE] + [(3, 0)]
    for q in range(3 * wires):
        t = (q + 0.5) / wires
        (t0, f0), (t1, f1) = next((a, b) for a, b in zip(line, line[1:]) if a[0] <= t <= b[0])
        f, a = f0 + (f1 - f0) * (t - t0) / (t1 - t0), f"da * {round(t - 1.5, 4)}"
        out += [[f"({RP} + {round(0.19 * f, 4)}) * sin({a})", y, f"({RP} + {round(0.19 * f, 4)}) * cos({a})"] for y in ((low, high) if q % 2 == 0 else (high, low))]
    return out


slab = lambda thick, high: [[-thick / 2, 0], [thick / 2, 0], [thick / 2, high], [-thick / 2, high]]  # an upright sheet, drawn along a path
swept = lambda section, path, y, m, lv=NEAR, **k: part("tube", m, lv, [0, y, 0], points=section, path=path, **k)
at_post = lambda more, y: [f"({RP} + {more}) * sin(da * (j - 1.5))", y, f"({RP} + {more}) * cos(da * (j - 1.5))"]
SLOT = dict(q_="j - 1")
panel = [
    swept(slab(0.02, 0.40), scallop(form=BROAD), 0.02, ["pa", "pb"], [1, 1], pick="k"),
    swept(SECTION(0.005, 3), grid(0.44, 1.83), 0, ["pa", "pb"], NEAR, pick="k"), swept(slab(0.02, 0.40), scallop(), 0.02, ["pa", "pb"], NEAR, pick="k"),
    swept(SECTION(0.021, 4), scallop(0.012), "j == 0 ? 0.43 : j == 1 ? 0.98 : j == 2 ? 1.42 : 1.84", ["pa", "pb"], NEAR, count=4, pick="k"), swept(SECTION(0.008, 3), scallop(0.004), "0.72 + 0.46 * j", ["pa", "pb"], NEAR, count=2, pick="k"),
    box(0.055, WALL, 0.055, at_post(0, 0), ["pa", "pb"], MID, count=4, pick="k", turn=[0, "da * (j - 1.5)", 0], hide="top bottom"),
    # the board one leans on: painted outside, padded inside
    swept(slab(0.03, 1.12), scallop(-0.03, 0, (0.15, 0.85)), 0.58, ["pc", "pa"], NEAR, count=3, pick="k", let=SLOT), swept(slab(0.05, 1.12), scallop(-0.03, 0, (0.2, 0.8), form=BROAD), 0.58, ["pc", "pa"], [1, 1], count=3, pick="k", let=SLOT), swept(slab(0.06, 1.08), scallop(-0.075, 0, (0.15, 0.85)), 0.60, "seat", NEAR, count=3, let=SLOT),
    # an ornament on the low sheet
    prism(0.02, star(0.155, 0.065, 5), [f"({RP} + 0.202) * sin(da * q_)", 0.22, f"({RP} + 0.202) * cos(da * q_)"], ["pd", "pc"], NEAR, count=3, pick="k", let=SLOT, turn=[0, "da * (j - 1)", 0]),
    # what one holds, and the strap across each place
    part("tube", "chrome", NEAR, at_post(-0.06, 0), points=SECTION(0.016, 3), path=[[0, 0.92, 0], [0, 0.92, -0.10], [0, 1.36, -0.10], [0, 1.36, 0]], count=4, turn=[0, "da * (j - 1.5)", 0]),
    swept(slab(0.008, 0.05), scallop(-0.10, 0.98, (0, 1), -0.05, 0.20), 0, "safety_yellow", NEAR),
]
panel_lamps = lamps([box(0.12, 1.32, 0.12, at_post(0, 0.48), ["bulbs_red", "bulbs_warm", "bulbs_warm", "bulbs_red"], MID, count=4, pick="j", turn=[0, "da * (j - 1.5)", 0], hide="top bottom")], "pd")
crest = [prism(0.03, [["0 - gw", 0], ["gw", 0], ["gw - 0.10", 0.30], [0, 0.40], ["0 - gw + 0.10", 0.30]], [0, 0, 0], ["pa", "pc"], MID, turn=[-24, 0, 0], pick="k")]
crest_lamps = lamps([box("1.92 * gw", 0.12, 0.02, [0, 0.03, 0.02], "bulbs_warm", MID, turn=[-24, 0, 0], hide="back"), box("1.2 * gw", 0.12, 0.02, [0, 0.17, "-0.042"], "bulbs_red", MID, turn=[-24, 0, 0], hide="back")], "pd")
others, group_at = "ng - 1", "(k + 1) * 360 / ng - 90"  # the first panel is left out: the way in, on the left

cone = lambda r: f"({YF} - 0.03 + (ri - ({r})) * slope)"  # the painted sheets between the spokes, highest at the hub
fans = [lathe([[b, cone(b)], [a, cone(a)]], [0, 0, 0], cols, MID, count="ng", pick=f"i + {n}", sweep="360 / ng", turn=[0, "i * 360 / ng - 90", 0]) for n, (a, b, cols) in enumerate((("0.5", "ri * 0.42", ["pd", "pa", "pc"]), ("ri * 0.42", "ri * 0.66", ["pd", "pa", "pc"]), ("ri * 0.66", "ri * 0.90", ["pd", "pa", "pc"])))]
slots = lambda n: [[[f"0 - gh + 0.03 + (2 * gh - 0.036) * {q} / {n}", 0.10], [f"0 - gh + 0.006 + (2 * gh - 0.036) * {q + 1} / {n}", 0.10], [f"0 - gh + 0.006 + (2 * gh - 0.036) * {q + 1} / {n}", 0.94], [f"0 - gh + 0.03 + (2 * gh - 0.036) * {q} / {n}", 0.94]] for q in range(n)]
plate = [["0 - gh", 0.05], ["gh", 0.05], ["gh", 1.0], ["0 - gh", 1.0]]
truss = lambda a, b, low=0.10: [[a, YU + low], [b, YU + low], [b, f"{cone(b)} - 0.10"], [a, f"{cone(a)} - 0.10"]]
petal = [[-0.10, 0], [0.10, 0], [0.135, 0.30], [0.115, 0.62], [0.06, 0.84], [0, 0.94], [-0.06, 0.84], [-0.115, 0.62], [-0.135, 0.30]]

wheel = [
    # rim, floor and its underside
    lathe([["rr - 0.08", YU], ["rr", YU], ["rr", YF + 0.02], ["rr - 0.08", YF + 0.02], ["rr - 0.08", YU]], [0, 0, 0], "pc", ALL), lamps([lathe([["rr - 0.06", YU + 0.04], ["rr + 0.006", YU + 0.04], ["rr + 0.006", YU + 0.16]], [0, 0, 0], "bulbs_warm", MID)]),
    lathe([["rr - 0.07", YF], ["ri", YF], ["ri", YF - 0.06], ["rr - 0.07", YF - 0.06]], [0, 0, 0], "tread_bright", ALL), lathe([["ri", YF - 0.062], ["rr - 0.07", YF - 0.062]], [0, 0, 0], ["pa", "pb"], ALL, count="ng", pick="i", sweep="360 / ng", turn=[0, "(i + 0.5) * 360 / ng - 180", 0]), lathe([["ri + 0.01", YF + 0.012], ["ri - 0.05", YF + 0.012], ["ri - 0.05", YF - 0.12], ["ri + 0.01", YF - 0.12]], [0, 0, 0], "pc", MID),
    lathe([["rr - 0.07", YF + 0.003], ["rr - 0.13", YF + 0.003]], [0, 0, 0], "safety_yellow", NEAR), lathe([["ri + 0.14", YF + 0.003], ["ri + 0.08", YF + 0.003]], [0, 0, 0], "safety_yellow", NEAR),
    # spokes: plates with openings, a flange beneath, bulbs above and below
    ring("ng", "(k + 0.5) * 360 / ng - 90", 0, 0, [prism(0.05, [[0.4, YU], ["rr - 0.08", YU], ["rr - 0.08", YF - 0.07], ["ri", YF - 0.04], [0.4, f"{cone('0.4')} + 0.03"]], [0, 0, 0], "metal", NEAR, turn=[0, -90, 0], holes=[truss("0.72", "0.44 * ri - 0.04"), truss("0.44 * ri + 0.04", "0.70 * ri - 0.04"), truss("0.70 * ri + 0.04", "0.92 * ri", 0.06)]), box(0.14, 0.014, "rr - 0.5", [0, YU - 0.002, "(rr + 0.32) / 2"], "metal", NEAR), box(0.07, 0.12, "rr - 0.5", [0, YU, "(rr + 0.32) / 2"], "metal", [1, 1], hide="front back")]),
    lamps(ring("ng", "(k + 0.5) * 360 / ng - 90", 0, 0, [box(0.12, 0.03, "(ri - 0.7) / cos(tilt)", [0, f"{cone('(ri + 0.6) / 2')} + 0.03", "(ri + 0.6) / 2"], "bulbs_warm", MID, turn=["tilt", 0, 0], hide="bottom"), box(0.12, 0.014, "ri - 0.62", [0, YU - 0.018, "(ri + 0.62) / 2"], ["bulbs_white", "bulbs_red"], MID, pick="k", hide="top")])),
    fans, lathe([["0.5", f"{cone('0.5')} - 0.012"], ["ri * 0.90", f"{cone('ri * 0.90')} - 0.012"]], [0, 0, 0], "pd", ALL), lathe([["ri * 0.90", cone("ri * 0.90")], ["0.5", cone("0.5")]], [0, 0, 0], "pd", FAR),
    ring("ng", "k * 360 / ng - 90", 0, 0, [bar(0.022, [["0 - 0.62 * ri * tan(180 / ng)", YU + 0.05, "0.62 * ri"], ["0.62 * ri * tan(180 / ng)", YU + 0.05, "0.62 * ri"]], [0, 0, 0], "metal", NEAR)]),
    # hub, tower and its crown of petals, cables to the cage
    lathe([[0.36, YU - 0.09], [0.6, YU - 0.09], [0.6, YU - 0.02], [0.5, YU], [0.5, "yc - 0.02"], [0.6, "yc"], [0.6, "yc + 0.06"], [0.2, "yc + 0.06"]], [0, 0, 0], "metal", MID), ring(8, "k * 45", 0.555, "yc + 0.06", [box(0.035, 0.025, 0.035, [0, 0, 0], "steel", NEAR, hide="bottom")]),
    lathe([[0.27, "yc + 0.06"], [0.24, "yc + 0.16"], [0.44, "yt"], [0.50, "yt + 0.04"], [0.46, "yt + 0.10"], [0, "yt + 0.10"]], [0, 0, 0], "pc", ALL), lathe([[0.43, "yt - 0.04"], [0.49, "yt - 0.02"], [0.49, "yt + 0.05"], [0.42, "yt + 0.07"]], [0, 0, 0], "metal", NEAR), cyl(0.30, 0.80, [0, "yt + 0.08", 0], "pa", NEAR, top=0.24, hide="bottom"),
    ring(12, "k * 30", 0.355, "yt + 0.06", [prism(0.025, petal, [0, 0, 0], "pd", MID, turn=[5, 0, 0])]), lamps(ring(12, "k * 30", 0.375, "yt + 0.10", [box(0.12, 0.72, 0.025, [0, 0, 0.03], ["bulbs_warm", "bulbs_red"], MID, turn=[5, 0, 0], pick="k", hide="back top bottom")])),
    lamps(ring(10, "k * 36", 0, 0, [box(0.12, "(yt - yc - 0.2) / cos(flare)", 0.02, [0, "yc + 0.17", "0.355"], "bulbs_white", MID, turn=["flare", 0, 0], hide="back top bottom")])),
    ring(others, group_at, 0, 0, [part("tube", "graphite", NEAR, [0, 0, 0], points=SECTION(0.008, 3), path=[[0, "yt - 0.02", 0.46], [0, YF + WALL - 0.02, f"{RP} * cos(da / 2)"]])]),
    # the guard round the middle
    ring("ng", "k * 360 / ng - 90", "(ri + 0.04) * cos(180 / ng)", YF, [prism(0.018, plate, [0, 0, 0], "pd", NEAR, holes=slots(9)), prism(0.018, plate, [0, 0, 0], "pd", [1, 1], holes=slots(2)), box("2 * gh", 0.04, 0.05, [0, 1.0, 0], "pd", MID)]), ring("ng", "(k + 0.5) * 360 / ng - 90", "ri + 0.04", YF, [box(0.05, 1.04, 0.05, [0, 0, 0], "pd", NEAR, hide="bottom")]),
    ring(others, group_at, 0, YF, [panel, panel_lamps]), ring(others, group_at, f"{RP} * cos(da * 1.5) + 0.10", YF + WALL + 0.01, [crest, crest_lamps]),
    # far away
    ring(others, group_at, 0, YF, [box("rr * da / 57.3 * 0.62", 1.3, 0.05, [f"{RP} * sin(da * (j - 1))", 0.56, f"{RP} * cos(da * (j - 1))"], ["pc", "pa"], FAR, count=3, pick="k", turn=[0, "da * (j - 1)", 0], hide="left right top bottom"), box("rr * da / 57.3 * 0.2", 1.6, 0.08, [f"{RP} * sin(da * (j - 0.5))", 0.45, f"{RP} * cos(da * (j - 0.5))"], "bulbs_warm", FAR, count=2, turn=[0, "da * (j - 0.5)", 0], hide="left right top bottom"), swept(slab(0.05, 0.4), [[f"{RP} * sin(da * {t})", 0, f"{RP} * cos(da * {t})"] for t in (-1.5, 1.5)], 0, ["pa", "pb"], FAR, pick="k"), swept(slab(0.05, 0.3), [[f"{RP} * sin(da * {t})", 0, f"{RP} * cos(da * {t})"] for t in (-1.5, 1.5)], WALL, ["pa", "pc"], FAR, pick="k")]), lathe([[0.36, "yt"], [0.48, "yt + 0.4"], [0.2, "yt + 1.0"]], [0, 0, 0], "pd", FAR),
]
# the gates of the way in: open while it stands, they close when it starts
XH, ZH = f"({RP} * sin(da * 1.5) - 0.04)", f"({RP} * cos(da * 1.5))"
wing = [prism(0.03, [[0, 0.06], ["lw", 0.06], ["lw", 1.18], [0, 1.30]], [0, 0, 0], "pd", MID, holes=[[[0.05, 0.62], ["lw - 0.05", 0.62], ["lw - 0.05", 1.13], [0.05, 1.24]]]), prism(0.045, star(0.2, 0.085, 5), ["lw / 2", 0.34, 0], "pa", NEAR), bar(0.012, [["lw * (j + 1) / 5", 0.6, 0], ["lw * (j + 1) / 5", 1.2, 0]], [0, 0, 0], "pd", NEAR, count=4), cyl(0.022, 1.36, [0, 0, 0], "steel", NEAR)]
wings = [rides_on(f"wing{q}", at_(f"0 - {ZH}", YF, f"{'0 - ' if q == 0 else ''}{XH}", wing, yaw)) for q, yaw in enumerate(("6", "-6"))]

# ------------------------------------------------------------------ boom and rams, in the plane x = 0; u runs from the hinge towards the hub
RAM, LOW, HIGH = 2.2, -30, 6  # both ends of a ram stand as far from the hinge: then the ram turns by exactly half of what the boom does
AU, AY, BU, BY = RAM * co(LOW), YH + RAM * si(LOW), RAM * co(HIGH), YH + RAM * si(HIGH)
way = (LOW + HIGH) / 2 + 90
on_ram = lambda a, b: [[0, round(si(way) * a, 4), round(-co(way) * a, 4)], [0, round(si(way) * b, 4), round(-co(way) * b, 4)]]
hz = lambda u: f"bl - {round(u, 4)}"
beside, cheeks = f"{SIDE} * 0.37", lambda gap: f"(j < 2 ? -1 : 1) * 0.37 + (j % 2 == 0 ? -1 : 1) * {gap}"
SIDEWAYS = [0, 90, 0]  # an outline (u, y) drawn along x
lifted = [
    prism(0.40, [[-0.17, YH - 0.13, 0.10], [0.5, YH - 0.18], ["bl - 0.35", YH - 0.20], ["bl - 0.35", YH + 0.18], [0.7, YH + 0.18], [-0.17, YH + 0.13, 0.10]], [0, 0, "bl"], "pd", ALL, turn=SIDEWAYS, round=0.012),
    box(0.50, 0.018, "bl - 1.0", [0, f"j == 0 ? {YH - 0.212} : {YH + 0.176}", "bl / 2 - 0.1"], "pd", NEAR, count=2), prism(0.42, SECTION(0.075, 8), ["0", YH, "0.8 + j * (bl - 1.6) / 2"], "graphite", NEAR, count=3, turn=SIDEWAYS),
    cyl(0.44, 0.40, [0, YH - 0.17, 0], "metal", MID, round=0.015), cyl(0.54, 0.06, [0, YH + 0.23, 0], "steel_brushed", NEAR), cyl(0.36, 0.05, [0, YH + 0.285, 0], "steel", NEAR, hide="top bottom"),
    # the motor hangs under the hub, with its fins and belt cover
    cyl(0.24, 0.46, [0, YH - 0.63, 0], "steel_brushed", MID, round=0.02), cyl(0.255, 0.02, [0, f"{YH - 0.56} + 0.075 * j", 0], "steel", NEAR, count=5), cyl(0.15, 0.05, [0, YH - 0.68, 0], "graphite", NEAR),
    prism(0.03, [[-0.42, -0.34], [0.42, -0.34], [0.10, 0.06, 0.06], [-0.10, 0.06, 0.06]], [cheeks(0.10), BY, hz(BU)], "metal", NEAR, count=4, turn=SIDEWAYS), prism(0.27, SECTION(0.045, 8), [beside, BY, hz(BU)], "steel", NEAR, count=2, turn=SIDEWAYS), box(0.20, 0.06, 0.8, [f"{SIDE} * 0.27", BY - 0.34, hz(BU)], "metal", NEAR, count=2),
    pipe(0.018, [[0.22, YH - 0.05, "bl - 0.2"], [0.225, YH - 0.02, "bl / 2"], [0.225, YH - 0.05, 0.5]], [0, 0, 0], "rubber", d=0),
]
machine = [
    rides_on("lean", pairs(lifted)),
    rides_on("barrel", pairs([tube(0.08, on_ram(-0.06, 1.22), [beside, AY, hz(AU)], "enamel_night", NEAR, count=2), tube(0.092, on_ram(1.15, 1.23), [beside, AY, hz(AU)], "steel", NEAR, count=2)])),
    rides_on("stage", pairs([tube(0.06, on_ram(-0.63, 0.63), [beside, round((AY + BY) / 2, 4), hz((AU + BU) / 2)], "chrome", NEAR, count=2), tube(0.068, on_ram(0.57, 0.635), [beside, round((AY + BY) / 2, 4), hz((AU + BU) / 2)], "steel", NEAR, count=2)])),
    rides_on("rod", pairs([tube(0.042, on_ram(-1.26, 0.02), [beside, BY, hz(BU)], "chrome", NEAR, count=2), prism(0.13, SECTION(0.075, 8), [beside, BY, hz(BU)], "steel", NEAR, count=2, turn=SIDEWAYS)])),
]
spread = f"{(HIGH - LOW) / 2}"
MOVES = [dict(id="spin", name=two("Girar", "Turn"), kind="hinge", axis=[0, 1, 0], at=[0, 0, 0], open=360, seconds=4, loop=True, on="lean"),
         dict(id="lean", **{"with": "spin"}, name=two("Levantar", "Lift"), kind="hinge", axis=[1, 0, 0], at=[0, YH, "bl"], open="lean", seconds=9),
         dict(id="barrel", **{"with": "spin"}, name=two("Pistões", "Rams"), kind="hinge", axis=[1, 0, 0], at=[0, round(AY, 4), hz(AU)], open="lean / 2", seconds=9),
         dict(id="stage", **{"with": "spin"}, name=two("Pistões, meio", "Rams, middle stage"), kind="slide", axis=[0, si(way), -co(way)], open=f"{RAM} * (sin({spread} + lean / 2) - sin({spread}))", seconds=9, on="barrel"),
         dict(id="rod", **{"with": "spin"}, name=two("Hastes", "Rods"), kind="hinge", axis=[1, 0, 0], at=[0, round(BY, 4), hz(BU)], open="0 - lean / 2", seconds=9, on="lean"),
         *[dict(id=f"wing{q}", **{"with": "spin"}, name=two("Portinhola da gaiola", "Gate of the cage"), kind="hinge", axis=[0, 1, 0], at=[f"0 - {ZH}", 0, f"{'0 - ' if q == 0 else ''}{XH}"], open=o, seconds=2, on="spin") for q, o in enumerate((-96, 96))]]

# ------------------------------------------------------------------ the trailer under it
TW, TF, TB = 1.16, "(bl + 0.46)", "(0 - rr + 0.45)"  # half its width; its front and its back end
long_, mid_ = f"({TF} - {TB})", f"(({TF} + {TB}) / 2)"
teeth = lambda n, high: [[f"0 - {long_} / 2", -0.03], [f"{long_} / 2", -0.03]] + [[f"{long_} / 2 - {long_} * {q} / {2 * n}", 0 if q % 2 == 0 else high] for q in range(2 * n + 1)]
wheels_at = "0 - rr * 0.62 - (j % 2) * 0.86"
strut = lambda s, z: [tube(0.045, [[s * 1.1, 1.05, z], [s * 2.72, 0.20, z]], [0, 0, 0], "metal", NEAR), tube(0.032, [[s * 1.0, 0.50, z], [s * 2.62, 0.22, z]], [0, 0, 0], "metal", NEAR), cyl(0.045, 0.22, [s * 2.72, 0.17, z], "steel", NEAR), box(0.34, 0.03, 0.34, [s * 2.72, 0.16, z], "metal", NEAR), box(0.62, 0.08, 0.16, [s * 2.72, 0.08, f"{z} + 0.2 * (i - 0.5)"], "weathered", NEAR, count=2), box(0.16, 0.08, 0.62, [f"{s * 2.72} + 0.2 * (i - 0.5)", 0, z], "weathered", NEAR, count=2),
                      bar(0.05, [[s * 1.1, 1.05, z], [s * 2.72, 0.1, z]], [0, 0, 0], "metal", FROM_MID)]
trailer = pairs([
    box(0.12, 0.30, long_, [f"{SIDE} * 0.66", 0.94, mid_], "graphite", MID, count=2), box(0.24, 0.022, long_, [f"{SIDE} * 0.66", 1.24, mid_], "graphite", NEAR, count=2), box(1.24, 0.16, 0.12, [0, 0.96, f"{TB} + 0.3 + j * ({long_} - 0.6) / 5"], "graphite", NEAR, count=2), box(1.24, 0.16, 0.12, [0, 0.96, f"{TB} + 1.7"], "graphite", NEAR),
    box("2 * 1.12", 0.02, f"0 - {TB} - 1.0", [0, 1.263, f"({TB} - 1.0) / 2"], "tread_dark", MID), box(0.44, 0.02, long_, [f"{SIDE} * 0.94", 1.262, mid_], "tread_dark", MID, count=2),
    # its painted skirts: teeth of two colours
    box(0.03, 1.20, long_, [f"{SIDE} * {TW}", 0.06, mid_], "pc", ALL, count=2), prism(0.02, teeth(6, 1.02), [f"{SIDE} * {TW + 0.022}", 0.11, mid_], "pd", MID, count=2, turn=SIDEWAYS), box(0.05, 0.06, long_, [f"{SIDE} * {TW + 0.01}", 1.24, mid_], "pa", MID, count=2), box(0.05, 0.05, long_, [f"{SIDE} * {TW + 0.01}", 0.05, mid_], "pa", NEAR, count=2),
    box(2 * TW, 1.20, 0.03, [0, 0.06, f"j == 0 ? {TB} : {TF}"], "pc", ALL, count=2), prism(0.02, [[-1.0, 0], [0, 0], [-0.5, 0.90]], ["j * 1.0", 0.23, f"{TF} + 0.022"], "pd", NEAR, count=2), prism(0.02, [[-1.0, 0], [0, 0], [-0.5, 0.90]], ["j * 1.0", 0.23, f"{TB} - 0.022"], "pd", NEAR, count=2), prism(0.03, star(0.17, 0.07, 5), [0, 0.86, f"j == 0 ? {TB} - 0.02 : {TF} + 0.02"], "pb", NEAR, count=2),
    box(0.16, 0.10, 0.03, [f"{SIDE} * 0.85", 1.10, f"{TB} - 0.03"], "lens_red", NEAR, count=2),
    # the wider housing round the hinge
    box(2.84, 1.02, 0.03, [0, 0.12, f"{TF} + 0.03"], "pc", ALL), box(0.03, 1.02, 1.3, [f"{SIDE} * 1.405", 0.12, f"{TF} - 0.62"], "pc", ALL, count=2), box(0.26, 0.03, 1.33, [f"{SIDE} * 1.29", 1.14, f"{TF} - 0.62"], "tread_dark", MID, count=2), box(0.05, 0.06, 1.34, [f"{SIDE} * 1.41", 1.12, f"{TF} - 0.61"], "pa", MID, count=2), prism(0.02, [[-0.62, 0], [0.62, 0], [0, 0.90]], [f"{SIDE} * 1.43", 0.17, f"{TF} - 0.62"], "pd", MID, count=2, turn=SIDEWAYS),
    # wheels, jacks, drawbar
    prism(0.012, SECTION(0.47, 16), [f"(j < 2 ? -1 : 1) * {TW + 0.04}", 0.46, wheels_at], "shadow_gap", MID, count=4, turn=SIDEWAYS), cyl(0.40, 0.24, ["(j < 2 ? -1 : 1) * 1.14", 0.28, wheels_at], "rubber", MID, count=4, turn=[0, 0, 90]), cyl(0.21, 0.26, ["(j < 2 ? -1 : 1) * 1.14", 0.27, wheels_at], "pb", NEAR, count=4, turn=[0, 0, 90]), cyl(0.05, 2.0, [0, -0.60, "0 - rr * 0.62 - j * 0.86"], "graphite", NEAR, count=2, turn=[0, 0, 90]),
    bar(0.05, [[f"{SIDE} * 0.60", 0.72, TB], [f"{SIDE} * 0.05", 0.66, f"{TB} - 0.85"]], [0, 0, 0], "metal", MID, count=2), cyl(0.075, 0.09, [0, 0.62, f"{TB} - 0.92"], "steel", NEAR), cyl(0.04, 0.70, [0, 0.02, f"{TB} - 0.55"], "steel", NEAR), box(0.2, 0.02, 0.2, [0, 0, f"{TB} - 0.55"], "steel", NEAR),
    # the hinge of the boom, and the rams' feet
    prism(0.08, [[-0.30, 0], [0.45, 0], [0.12, 0.67, 0.11], [-0.12, 0.67, 0.11]], [f"{SIDE} * 0.31", 1.23, "bl"], "metal", NEAR, count=2, turn=SIDEWAYS), box(1.44, 0.10, 0.70, [0, 1.16, "bl - 0.05"], "metal", NEAR), prism(0.94, SECTION(0.07, 10), [0, YH, "bl"], "steel", NEAR, turn=SIDEWAYS), box(0.5, 0.42, 0.3, [f"{SIDE} * 0.45", 0.82, "bl"], "metal", NEAR, count=2),
    box(1.32, 0.12, 0.2, [0, 0.42, hz(AU)], "metal", NEAR), box(0.06, 0.55, 0.2, [f"{SIDE} * 0.63", 0.42, hz(AU)], "metal", NEAR, count=2), prism(0.03, [[-0.13, -0.16], [0.13, -0.16], [0.09, 0.09, 0.06], [-0.09, 0.09, 0.06]], [cheeks(0.115), AY, hz(AU)], "metal", NEAR, count=4, turn=SIDEWAYS), prism(0.34, SECTION(0.035, 8), [beside, AY, hz(AU)], "steel", NEAR, count=2, turn=SIDEWAYS),
    # power pack on its back: tank, motor, cabinet
    box(0.72, 0.50, 0.9, [-0.62, 1.28, "0 - rr * 0.62"], "pa", MID, round=0.02), box(0.5, 0.36, 0.02, [-0.62, 1.35, "0 - rr * 0.62 + 0.455"], "graphite", NEAR), cyl(0.15, 0.42, [-0.62, 1.42, "0 - rr * 0.62"], "steel_brushed", NEAR, round=0.02, turn=[90, 0, 0]) | {"at": [-0.62, 1.63, "0 - rr * 0.62"]},
    box(0.7, 0.60, 0.5, [0.6, 1.28, "0 - rr * 0.62 - 0.1"], "steel_brushed", MID, round=0.015), box(0.6, 0.5, 0.012, [0.6, 1.33, "0 - rr * 0.62 + 0.156"], "pd", NEAR), cyl(0.11, 0.85, [0.6, 1.00, "0 - rr * 0.62 + 0.75"], "pa", NEAR, round=0.03, turn=[90, 0, 0]),
    [strut(s, z) for s in (-1, 1) for z in ("(bl - 1.15)", "(bl - 4.2)", "(0 - rr * 0.80)")],
])

# ------------------------------------------------------------------ the landing on the left, steps to it from the front and away from it to the back
XL = "(0 - rr - 0.80)"
TREADS = 12
going, rise = 0.265, YP / (TREADS + 1)
far_end = 1.25 + going * TREADS


def stair(s):
    """A flight that runs along z from the landing's end: s = 1 to the front, -1 to the back."""
    yaw, side = 0 if s > 0 else 180, f"{SIDE} * 0.60"
    line = [[0, 0, going * TREADS + 0.02], [0, 0.95, going * TREADS + 0.02], [0, YP + 0.95, 0.02]]
    return at_(XL, 0, str(s * 1.25), [
        box(1.16, 0.03, going + 0.02, [0, f"{YP - rise - 0.03} - {rise} * j", f"{going} * (j + 0.5)"], "tread_bright", MID, count=TREADS), box(1.16, 0.02, 0.035, [0, f"{YP - rise - 0.008} - {rise} * j", f"{going} * (j + 1)"], "safety_yellow", NEAR, count=TREADS, hide="bottom"),
        sheet(0.02, [[-0.58, 0.1, going * TREADS], [0.58, 0.1, going * TREADS], [0.58, YP - 0.08, 0], [-0.58, YP - 0.08, 0]], [0, 0, 0], "tread_bright", FAR),
        prism(0.05, [[0, YP - 0.30], [going * TREADS - 0.25, 0], [going * TREADS + 0.04, 0], [going * TREADS + 0.04, 0.12], [0, YP - 0.02]], [side, 0, 0], "pc", ALL, count=2, turn=[0, -90, 0]),
        pipe(0.022, line, [side, 0, 0], "chrome", MID, d=0.12, count=2), pipe(0.015, [[0, 0.5, going * TREADS + 0.02], [0, YP + 0.5, 0.02]], [side, 0, 0], "chrome", NEAR, count=2), box(0.03, 0.95, 0.03, [f"(j % 2 == 0 ? -1 : 1) * 0.60", f"{YP} * (1 - (floor(j / 2) + 1) / 4)", f"{going * TREADS} * (floor(j / 2) + 1) / 4"], "chrome", NEAR, count=6),
    ], str(yaw))


edge = [[f"0 - {XL} - (rr + 0.10) * cos(asn * {t})", f"0 - (rr + 0.10) * sin(asn * {t})"] for t in (-1, -0.6, -0.2, 0.2, 0.6, 1)]  # the side that follows the wheel
# an awning over it: two slopes of stripes and a scalloped edge
STRIPES = 9
awning = [
    box(0.05, 2.30, 0.05, [f"{XL} + (j % 2 == 0 ? -0.62 : 0.62)", YP, "(j < 2 ? -1 : 1) * 1.18"], "chrome", ALL, count=4, hide="top bottom"),
    *[sheet(0.012, [[f"{XL} + {s * 0.72}", 0, f"-1.3 + {2.6 / STRIPES} * i"], [f"{XL} + {s * 0.72}", 0, f"-1.3 + {2.6 / STRIPES} * (i + 1)"], [XL, 0.42, f"-1.3 + {2.6 / STRIPES} * (i + 1)"], [XL, 0.42, f"-1.3 + {2.6 / STRIPES} * i"]][::s], [0, YP + 2.28, 0], ["pa", "pb"], ALL, count=STRIPES, pick="i") for s in (-1, 1)],
    *[prism(0.012, [[-0.144, 0], [-0.11, -0.13], [0, -0.19], [0.11, -0.13], [0.144, 0]], [f"{XL} + {x}", YP + 2.29, f"-1.3 + {2.6 / STRIPES} * (i + 0.5)"], ["pa", "pb"], MID, count=STRIPES, pick="i", turn=[0, 90, 0]) for x in (-0.725, 0.725)],
    *[prism(0.012, [[-0.72, 0], [0.72, 0], [0, 0.42]], [XL, YP + 2.28, z], "pa", MID) for z in (-1.3, 1.3)],
]
landing = [
    prism(0.05, [[-0.56, 1.25], [-0.56, -1.25], *[[x, y] for x, y in edge[::-1]]], [XL, YP - 0.025, 0], "tread_bright", ALL, turn=[-90, 0, 0]), prism(0.12, [[-0.56, 1.25], [-0.56, -1.25], [0.40, -1.25], [0.40, 1.25]], [XL, YP - 0.115, 0], "pc", MID, turn=[-90, 0, 0]),
    box(0.07, YP - 0.1, 0.07, [f"{XL} + (j % 2 == 0 ? -0.52 : 0.38)", 0, "(j < 2 ? -1 : 1) * 1.2"], "metal", ALL, count=4, hide="top"), box(0.2, 0.02, 0.2, [f"{XL} + (j % 2 == 0 ? -0.52 : 0.38)", 0, "(j < 2 ? -1 : 1) * 1.2"], "steel", NEAR, count=4), *[bar(0.018, [[x, 0.15, z0], [x, YP - 0.2, -z0]], [XL, 0, 0], "metal", NEAR) for x in (-0.52, 0.38) for z0 in (-1.2, 1.2)],
    pipe(0.022, [[0, 0, -1.22], [0, 1.02, -1.22], [0, 1.02, 1.22], [0, 0, 1.22]], [f"{XL} - 0.58", YP, 0], "chrome", MID, d=0.1), prism(0.018, [["0 - gl", 0.05], ["gl", 0.05], ["gl", 0.98], ["0 - gl", 0.98]], [f"{XL} - 0.58", YP, 0], "chrome", NEAR, turn=[0, 90, 0], holes=[[[round(-1.15 + 2.3 * q / 16 + 0.02, 4), 0.1], [round(-1.15 + 2.3 * (q + 1) / 16, 4), 0.1], [round(-1.15 + 2.3 * (q + 1) / 16, 4), 0.93], [round(-1.15 + 2.3 * q / 16 + 0.02, 4), 0.93]] for q in range(16)]),
    awning, lamps([box(0.03, 0.12, 2.52, [f"{XL} + {SIDE} * 0.70", YP + 2.10, 0], "bulbs_warm", MID, count=2, let=dict(j="i"))]),
]
landing = pairs(landing) + stair(1) + stair(-1)


# ------------------------------------------------------------------ crowd barriers round it, with medallions, and two gates
def barriers(x, z, yaw, long, many):
    """A straight of `many` barriers over `long`, from (x, z) along the heading `yaw` (0 looks to the front and runs to the right)."""
    step, own = f"({long}) / ({many})", dict(hb=f"({long}) / ({many}) / 2 - 0.02", gone=f"({long}) / ({many}) * (i + 0.5)")
    at = [f"{x} + gone * {co(yaw)}", 0, f"{z} - gone * {si(yaw)}"]
    frame = [["0 - hb", 0, 0], ["0 - hb", 0.98, 0], ["0 - hb + 0.02", 1.06, 0], ["0 - hb + 0.10", 1.09, 0], ["hb - 0.10", 1.09, 0], ["hb - 0.02", 1.06, 0], ["hb", 0.98, 0], ["hb", 0, 0]]
    gap = lambda q, n: [[f"0 - hb + 0.012 + (2 * hb - 0.012) * {q} / {n}", 0.24], [f"0 - hb + (2 * hb - 0.012) * {q + 1} / {n}", 0.24], [f"0 - hb + (2 * hb - 0.012) * {q + 1} / {n}", 1.05], [f"0 - hb + 0.012 + (2 * hb - 0.012) * {q} / {n}", 1.05]]
    bars = prism(0.014, [["0 - hb", 0.2], ["hb", 0.2], ["hb", 1.07], ["0 - hb", 1.07]], at, "bars", NEAR, count=many, let=own, turn=[0, yaw, 0], holes=[gap(q, 13) for q in range(13)])
    disc = lambda r, deep, m, lv=NEAR: prism(deep, star(r, r, 8), [at[0], 0.66, at[2]], m, lv, count=many, let=own, turn=[0, yaw, 0], pick="i")
    return [pipe(0.021, frame, at, "bars", MID, d=0, count=many, let=own, turn=[0, yaw, 0]), bars, box(f"({long})", 0.84, 0.012, [f"{x} + ({long}) / 2 * {co(yaw)}", 0.22, f"{z} - ({long}) / 2 * {si(yaw)}"], "cage_mesh", FROM_MID, turn=[0, yaw, 0], hide="top bottom left right"), box(0.06, 0.03, 0.5, [f"{at[0]} + {SIDE_K} * hb * 0.8 * {co(yaw)}", 0, f"{at[2]} - {SIDE_K} * hb * 0.8 * {si(yaw)}"], "bars", NEAR, count=f"2 * ({many})", let=dict(hb=own["hb"], gone=f"{step} * (floor(i / 2) + 0.5)"), turn=[0, yaw, 0]),
            disc(0.21, 0.03, "pb", MID), prism(0.05, star(0.19, 0.08, 5), [at[0], 0.66, at[2]], ["pc", "pa"], MID, count=many, let=own, turn=[0, yaw, 0], pick="i"),
            box(f"({long})", 0.06, 0.03, [f"{x} + ({long}) / 2 * {co(yaw)}", 1.04, f"{z} - ({long}) / 2 * {si(yaw)}"], "bars", FAR, turn=[0, yaw, 0])]


SIDE_K = "(i % 2 == 0 ? -1 : 1)"
hw = "(w / 2 - 0.16)"
rest = f"({hw} - {XL} - 0.66)"  # from the gate to the corner
fence = [barriers(f"{XL} + 0.66", hw, 0, rest, "round(rest_ / 2.3)"), barriers(f"0 - {hw}", hw, 0, f"({hw} + {XL} - 0.66)", 1), barriers(hw, hw, 90, f"2 * {hw}", "round(w / 2.4)"), barriers(f"0 - {hw}", f"0 - {hw}", -90, f"2 * {hw}", "round(w / 2.4)"), barriers(hw, f"0 - {hw}", 180, rest, "round(rest_ / 2.3)"), barriers(f"{XL} - 0.66", f"0 - {hw}", 180, f"({hw} + {XL} - 0.66)", 1)]
GATES = [(f"{XL} - 0.62", hw, 0, "ENTER", ("Entrada", "Way in")), (f"{XL} + 0.62", f"0 - {hw}", 180, "EXIT", ("Saída", "Way out"))]
gates = [rides_on(f"gate{q}", at_(x, 0.04, z, leaf(text), str(yaw))) for q, (x, z, yaw, text, _) in enumerate(GATES)]

# ------------------------------------------------------------------ the sign: a lit board low in front of the wheel, its frame full of bulbs
ZS, SW, SH, SY = "(bl + 0.80)", 3.2, 1.56, 0.60  # its plane; how wide and tall it is; its foot


def strokes(text, cap, x, y, z, m, r, lv):
    """Letters drawn in one stroke each, with mitred corners."""
    out, gap = [], 0.40
    at = x - cap * (sum(LETTERS[c][0] for c in text) + gap * (len(text) - 1)) / 2
    for c in text:
        out += [part("tube", m, lv, [round(at, 4), y, z], points=[[-r, -r], [r, -r], [r, r], [-r, r]], path=[[round(cap * a, 4), round(cap * b, 4), 0] for a, b in line]) for line in LETTERS[c][1]]
        at += cap * (LETTERS[c][0] + gap)
    return out


LETTERS = {**LETTERS, "N": (0.68, [[[0, 0], [0, 1]], [[0.05, 1], [0.63, 0]], [[0.68, 0], [0.68, 1]]]), "O": (0.74, [[[0.37, 0], [0.18, 0], [0, 0.2], [0, 0.8], [0.18, 1], [0.56, 1], [0.74, 0.8], [0.74, 0.2], [0.56, 0], [0.37, 0]]]), "D": (0.70, [[[0.3, 0], [0, 0], [0, 1], [0.42, 1], [0.70, 0.74], [0.70, 0.26], [0.42, 0], [0.3, 0]]]), "P": (0.64, [[[0, 0], [0, 1], [0.44, 1], [0.64, 0.84], [0.64, 0.58], [0.44, 0.42], [0.06, 0.42]]]),
           "R": (0.66, [[[0, 0], [0, 1], [0.44, 1], [0.64, 0.84], [0.64, 0.60], [0.44, 0.44], [0.06, 0.44]], [[0.34, 0.42], [0.66, 0]]])}
name = lambda dx, dy, dz, m, r, lv: strokes("ROUND", 0.47, dx, SY + 0.86 + dy, f"{ZS} + {dz}", m, r, lv) + strokes("UP", 0.47, dx, SY + 0.24 + dy, f"{ZS} + {dz}", m, r, lv)
sign = [
    box(SW, SH, 0.24, [0, SY, ZS], "pa", ALL, round=0.02), box(SW - 0.34, SH - 0.34, 0.03, [0, SY + 0.17, f"{ZS} + 0.12"], "sign_glow", ALL, hide="back"),
    lamps([box(SW - 0.24, 0.12, 0.03, [0, f"{SY + 0.03} + {SH - 0.18} * j", f"{ZS} + 0.128"], ["bulbs_warm", "bulbs_party"], MID, count=2, let=dict(j="i"), hide="back"), box(0.12, SH - 0.12, 0.03, [f"{SIDE} * {SW / 2 - 0.09}", SY + 0.06, f"{ZS} + 0.130"], "bulbs_warm", MID, count=2, let=dict(j="i"), hide="back")]),
    box("i == 0 ? 2.1 : 0.9", 0.4, 0.04, [0, f"{SY} + (i == 0 ? 0.90 : 0.28)", f"{ZS} + 0.14"], "pa", FAR, count=2, hide="back left right top bottom"), name(0.035, -0.035, 0.145, "enamel_night", 0.056, MID), name(0, 0, 0.18, "pa", 0.052, MID),
    *[prism(0.05, star(r, r * 0.42, 5), [x, SY + y, f"{ZS} + 0.15"], m, NEAR) for x, y, r, m in ((-0.98, 0.48, 0.17, "pc"), (0.98, 0.48, 0.17, "pc"), (-0.66, 0.33, 0.08, "pd"), (0.66, 0.33, 0.08, "pd"), (-1.30, 0.62, 0.07, "pa"), (1.30, 0.62, 0.07, "pa"), (-1.26, 0.28, 0.08, "pd"), (1.26, 0.28, 0.08, "pd"))],
    box(0.12, SY + 0.1, 0.12, [f"{SIDE} * 1.25", 0, ZS], "metal", ALL, count=2, let=dict(j="i")), box(0.5, 0.03, 0.7, [f"{SIDE} * 1.25", 0, ZS], "steel", NEAR, count=2, let=dict(j="i")), bar(0.025, [[0, 0.05, -0.32], [0, SY + 0.7, -0.12]], [f"{SIDE} * 1.25", 0, ZS], "metal", NEAR, count=2, let=dict(j="i")),
]

# ------------------------------------------------------------------ the operator's kiosk: eight sides under a tent roof; its window looks to the wheel
KR, KF, KT = 1.02, 0.18, 2.30
flat8 = KR * math.cos(math.radians(22.5))
wide8 = 2 * KR * math.sin(math.radians(22.5))
kiosk = [
    prism(KF, [[(KR + 0.16) * co(22.5 + 45 * q), (KR + 0.16) * si(22.5 + 45 * q)] for q in range(8)], [0, KF / 2, 0], "concrete_fair", MID, turn=[-90, 0, 0]), prism(KT, [[KR * co(22.5 + 45 * q), KR * si(22.5 + 45 * q)] for q in range(8)], [0, KF + KT / 2, 0], "pb", FAR, turn=[-90, 0, 0]),
]
sides8 = ring(8, "k * 45", flat8 - 0.03, KF, [box(0.08, KT, 0.08, [wide8 / 2, 0, 0.0], "pb", MID, turn=[0, 22.5, 0], hide="top bottom")], mid=("kx", "0 - kx")) + [{**p, "when": "k != 3"} for p in ring(8, "k * 45", flat8 - 0.04, KF, [box(wide8 - 0.05, 0.92, 0.05, [0, 0, 0], ["pa", "pc"], MID, pick="k", hide="left right"), prism(0.02, star(0.2, 0.085, 5), [0, 0.48, 0.032], "pd", NEAR), box(wide8 - 0.05, 0.05, 0.09, [0, 0.92, 0], "pb", NEAR), box(wide8 - 0.07, KT - 1.22, 0.012, [0, 0.98, 0], "glass", MID, hide="left right top bottom")], mid=("kx", "0 - kx"))]
sides8 += ring(1, "135", flat8 - 0.04, KF, [box(wide8 - 0.09, KT - 0.28, 0.04, [0, 0.02, 0], "pc", MID, round=0.006), box(0.4, 0.6, 0.05, [0, 1.2, 0], "glass_smoke", NEAR), cyl(0.02, 0.05, [0.24, 0.95, 0.04], "brass", NEAR, turn=[90, 0, 0])], mid=("kx", "0 - kx")) + ring(8, "k * 45", flat8 - 0.03, KF, [box(wide8 - 0.04, 0.24, 0.07, [0, KT - 0.24, 0], ["pc", "pa"], MID, pick="k", hide="left right")], mid=("kx", "0 - kx"))
kiosk = at_("kx", 0, "0 - kx", kiosk) + sides8 + at_("kx", KF, "0 - kx", [
    box(1.2, 0.05, 0.42, [0, 0.93, 0.62], "oak_smoked", NEAR, round=0.006), prism(0.7, [[0, 0], [0.30, 0], [0.30, 0.05], [0, 0.15]], [0, 0.98, 0.50], "graphite", NEAR, turn=[0, -90, 0]), cyl(0.024, 0.02, ["0.22 - 0.11 * j", 1.075, 0.62], ["signal_green", "signal_amber", "signal_red", "led_blue"], NEAR, count=4, pick="j"), box(0.03, 0.18, 0.03, [-0.28, 1.04, 0.62], "enamel_red", NEAR), cyl(0.17, 0.05, [0, 0.62, 0.05], "plastic_black", NEAR), cyl(0.03, 0.6, [0, 0.02, 0.05], "steel", NEAR, hide="top bottom"),
], "315") + [
    lathe([[KR + 0.28, KF + KT], [0.62, KF + KT + 0.34], [0.30, KF + KT + 0.72], [0.05, KF + KT + 1.12]], ["kx", 0, "0 - kx"], ["pa", "pb"], MID, count=16, pick="i", sweep=22.5, turn=[0, "i * 22.5", 0]), lathe([[KR + 0.28, KF + KT], [0.05, KF + KT + 1.12]], ["kx", 0, "0 - kx"], "pa", FAR), lathe([[0.1, KF + KT + 0.02], [KR + 0.27, KF + KT - 0.005]], ["kx", 0, "0 - kx"], "pb", NEAR),
    ball(0.09, ["kx", KF + KT + 1.16, "0 - kx"], "pd", NEAR), cyl(0.012, 0.6, ["kx", KF + KT + 1.2, "0 - kx"], "steel", NEAR), prism(0.008, [[0, 0], [0.42, 0.12], [0, 0.26]], ["kx + 0.01", KF + KT + 1.5, "0 - kx"], "pc", MID),
] + ring(16, "(k + 0.5) * 22.5 + 90", KR + 0.275, KF + KT, [prism(0.012, [[-0.253, 0], [-0.19, -0.12], [0, -0.18], [0.19, -0.12], [0.253, 0]], [0, 0.005, -0.02], ["pa", "pb"], NEAR, pick="k")], mid=("kx", "0 - kx")) + lamps(ring(8, "k * 45", flat8, KF, [box(0.60, 0.12, 0.03, [0, KT - 0.19, 0.025], "bulbs_warm", MID, hide="back left right")], mid=("kx", "0 - kx")))

spot = f"{group_at.replace('k', 'floor(i / 3)')} + da * (i % 3 - 1)"
ride = recipe("round_up", "Round up", "Market sizes: Round-Up type ride (Meteor, Zero Gravity) for 30 to 42 people standing, carried on one trailer. From photographs: cage of 9 to 10 m by 2.1 m high, places of 75 to 85 cm, wheel floor about 2.3 m over the ground, arm as long as the wheel's radius, hinged at the end of the trailer; about 50 degrees, 14 to 18 turns per minute", ["w", "h", "w"],
    [length("w", "Largura com a grade", "Width with the fence", 15.6, 14, 16.6, "r"), length("h", "Altura da torre", "Height of the tower", 5.1, 5.0, 5.7, "y"), angle("lean", "Inclinação máxima", "Most it leans", 50, 35, 65),
     PAINT("pa", "Primeira cor (gaiola, letreiro)", "First colour (cage, sign)", "enamel_red"), PAINT("pb", "Segunda cor (gaiola)", "Second colour (cage)", "enamel_cream"), PAINT("pc", "Terceira cor (aro, reboque)", "Third colour (rim, trailer)", "enamel_blue"), PAINT("pd", "Quarta cor (coroa, guarda)", "Fourth colour (crown, guard)", "enamel_yellow"),
     stuff("seat", "Encostos", "Padding", "leather_black", "leather plastic fabric"), PAINT("metal", "Lança e raios", "Boom and spokes", "enamel_blue"), PAINT("bars", "Grade", "Fence", "galvanised"), switch("lit", "Luzes", "Lights", True)],
    [trailer, machine, rides_on("spin", wheel), wings, landing, fence, gates, sign, kiosk],
    dict(rr="w / 2 - 3.3", ri="rr - 1.55", ng="clamp(round(2 * pi * rr / 2.4), 9, 12)", da="120 / ng", bl="rr + 0.32", yc=f"{YF} + 0.52", slope="0.55 / (ri - 0.5)", tilt="atan2(0.55, ri - 0.5)", yt="h - 1.02", flare="atan2(0.2, yt - yc - 0.16)",
         gw=f"{RP} * sin(da * 1.5) * 0.985", gh="(ri + 0.04) * sin(180 / ng) - 0.03", lw=f"{XH} - 0.03", asn="atan2(1.25, sqrt((rr + 0.10) * (rr + 0.10) - 1.5625))", gl="1.18", rest_=rest, kx="w / 2 - 1.62"),
    over=0.16, loose=True, clear=dict(front=2),
    moving=[*MOVES, *[dict(id=f"gate{q}", name=two(*what), kind="hinge", axis=[0, 1, 0], at=[x, 0, z], open=92, seconds=1.2) for q, (x, z, _, _, what) in enumerate(GATES)]],
    lights=[dict(moves="spin", at=["ri * 0.8 * sin(i * 120)", 3.1, "ri * 0.8 * cos(i * 120)"], count=3, lumens=2600, kelvin=2900, when="lit"), dict(moves="spin", at=["ri * 0.6 * sin(i * 180)", 1.4, "ri * 0.6 * cos(i * 180)"], count=2, lumens=1500, kelvin=2900, when="lit"), dict(at=[0, 2.0, "bl + 2.6"], lumens=1200, kelvin=2900, when="lit"), dict(at=[XL, YP + 1.9, 0], lumens=900, kelvin=2900, when="lit"), dict(at=["kx", 2.2, "0 - kx"], lumens=600, kelvin=2900, when="lit")],
    anchors=[anchor("ride", "stand", [f"({RP} - 0.25) * sin({spot})", YF, f"({RP} - 0.25) * cos({spot})"], f"{spot} + 180", count="3 * (ng - 1)"), anchor("way_in", "stand", [XL, YP, 0.6], 90), anchor("operator", "hand", ["kx - 0.45", KF + 1.0, "0.45 - kx"], 315)],
    facts=[fact("places", "Lugares em pé", "Standing places", "3 * (ng - 1)"), fact("wheel", "Diâmetro da roda", "Diameter of the wheel", "2 * rr", "m"), fact("raised", "Altura com a roda levantada", "Height with the wheel lifted", f"{YH} + (bl + rr) * sin(lean) + {round(YF + WALL + 0.3 - YH, 2)} * cos(lean)", "m")])

if __name__ == "__main__":
    save(ride)
