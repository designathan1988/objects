"""city.rides: the Top spin, two rows of seats between two arms that go round, made from photographs. Usage: python tools/families/ride_top_spin.py
Everything turns about two level lines along x: the axle, and the gondola's own pivot at the end of the arms. Whatever turns stays within `sweep` of the axle.
The drawing has its own frames: `still` for what stands, `pair` for what stands on both sides (x outwards), `arms` for the two arms (x outwards, y from the axle),
`gondola` (y from its pivot), `row` for one seat of the two rows (x across it, y up from its floor, z the way it looks)."""
import math

from lib import *
from ride_chair_swing import bulbs as tape
from ride_evolution import GLYPH, g8
from ride_kamikaze import PLATE, add, booth, bulbs, co, drum, odd, rod, si, star, times

M = "Market sizes: "
PAINT = lambda id, pt, en, d: stuff(id, pt, en, d, "paint metal")
flat_ = lambda *p: flat_list(list(p))
own_ = lambda p: {l["id"]: l["is"] for l in p.get("let", [])}
FIELDS = ("shape", "let", "size", "points", "path")
order = lambda q: {key: q[key] for key in (*FIELDS, *[c for c in q if c not in FIELDS]) if key in q}
LAST = "rock3"  # the last of the motions that the gondola is hung on
FLOOR = -1.95  # the gondola's floor, below its pivot


# ------------------------------------------------------------------ the frames
still = lambda *parts: [{**p, "at": [p["at"][0], p["at"][1], add(p["at"][2], "zs")]} for p in flat_(*parts)]


def pair(*parts, y=0, moves=None):
    """The same on both sides, x outwards: the left one is the right one turned about. J is 1 on the right; k counts the copies of one side."""
    out = []
    for p in flat_(*parts):
        q, per = dict(p), p.get("count", 1)
        x, v, z = p["at"]
        a, b, c = p.get("turn", [0, 0, 0])
        q["at"] = [times("J", x), add(v, y), add(times("J", z), "zs")]
        q["turn"] = [a, add(b, "90 - 90 * J"), times("J", c)]
        q["let"] = lets(**{"J": "i < n / 2 ? 1 : -1", **({} if per == 1 else {"k": "i % (n / 2)"}), **own_(p)})
        q["count"] = 2 if per == 1 else f"2 * ({per})"
        out.append(order({**q, **({"moves": moves} if moves else {})}))
    return out


arms = lambda *parts: pair(*parts, y="yc", moves="ease")
gondola = lambda *parts: [{**p, "at": [p["at"][0], add(p["at"][1], "yg"), add(p["at"][2], "zs")], "moves": LAST} for p in flat_(*parts)]
ROWS = ((0.42, 0.0), (-0.64, 0.42))  # front and back row: where, how high its floor


def row(*parts, moves=LAST):
    """One seat, for all of them: the front row first."""
    out = []
    for p in flat_(*parts):
        x, v, z = p["at"]
        q = {**p, "at": [add("(i % seats - (seats - 1) / 2) * 0.5", x), add("yg", FLOOR, v, f"i < seats ? {ROWS[0][1]} : {ROWS[1][1]}"), add("zs", z, f"i < seats ? {ROWS[0][0]} : {ROWS[1][0]}")], "count": "2 * seats", "moves": moves}
        out.append(order(q))
    return out


side = lambda deep, points, x, y, z, m, lv=MID, **k: prism(deep, points, [x, y, z], m, lv, turn=[0, -90, 0], **k)  # an outline (z, y) drawn out along x
face = lambda deep, points, x, y, z, m, lv=MID, **k: prism(deep, points, [x, y, z], m, lv, **k)
wheel = lambda r, long, x, y, z, m, lv=MID, **k: cyl(r, long, [x, add(y, -long / 2) if not isinstance(long, str) else f"({y}) - ({long}) / 2", z], m, lv, turn=[0, 0, 90], **k)  # a cylinder along x
arc = lambda r, a0, a1, many, z=0, y=0: [[add(z, times(co(a0 + (a1 - a0) * q / many), r)), add(y, times(si(a0 + (a1 - a0) * q / many), r))] for q in range(many + 1)]
BANDS = ["enamel_blue", "enamel_green", "enamel_yellow", "enamel_red"]

# ------------------------------------------------------------------ arms
AX = "(gx + 1.28)"  # the middle of an arm
HUB = 0.86
ARM = [*arc(HUB, 200, 340, 9, 0, "0 - reach"), [0.88, -1.0], [0.93, 0], [0.86, 0.9], [0.46, "top - 0.3"], *arc(0.46, 20, 160, 5, 0, "top - 0.1"), [-0.46, "top - 0.3"], [-0.86, 0.9], [-0.93, 0], [-0.88, -1.0]]
edge_low, edge_top = "(reach - 1.9)", "(top - 2.0)"
arm = arms(
    side(0.5, ARM, AX, 0, 0, "metal", MID, round=0.012), side(0.5, [[-0.5, "0 - reach - 0.7"], [0.5, "0 - reach - 0.7"], [0.86, "0 - reach"], [0.93, 0], [0.4, "top"], [-0.4, "top"], [-0.93, 0], [-0.86, "0 - reach"]], AX, 0, 0, "metal", FAR), wheel(0.72, 0.62, AX, 0, 0, "metal", MID, round=0.02), wheel(0.56, 0.68, AX, 0, 0, "graphite", NEAR), box(0.05, 0.05, 0.05, [f"{AX} - 0.325", "0.63 * cos(k * 36) - 0.025", "0.63 * sin(k * 36)"], "steel", NEAR, count=10),
    # the brake drum at the lower end, ribs round it, bolts
    wheel(0.66, 0.58, AX, "0 - reach", 0, "graphite", MID, round=0.02), wheel(0.5, 0.66, AX, "0 - reach", 0, "metal", MID, round=0.02), box(0.6, 0.05, 0.16, [AX, "0 - reach + 0.74 * cos(k * 30 + 90) - 0.025", "0.74 * sin(k * 30 + 90)"], "metal", NEAR, count=7, turn=["k * 30 + 180", 0, 0]), box(0.05, 0.05, 0.05, [f"{AX} - 0.34", "0 - reach + 0.42 * cos(k * 45) - 0.025", "0.42 * sin(k * 45)"], "steel", NEAR, count=8),
    # a bolted joint, a hose down the edge, the two weights
    side(0.6, [[-0.95, -0.05], [0.95, -0.05], [0.95, 0.05], [-0.95, 0.05]], AX, "1.15 - reach", 0, "metal", NEAR), box(0.05, 0.16, 0.05, [f"{AX} + (k % 2 == 0 ? -1 : 1) * 0.27", "1.07 - reach", "(floor(k / 2) - 2) * 0.36"], "steel", NEAR, count=10),
    [wheel(1.0, 0.3, f"{AX} {g} 0.4", "top", 0, "metal", ALL, round=0.03) for g in "+-"], [wheel(0.16, 0.32, f"{AX} {g} 0.41", "top", 0, "graphite", MID) for g in "+-"], wheel(0.3, 0.6, AX, "top", 0, "metal", NEAR),
    # bulbs along both edges and down both faces
    [bulbs(odd(edge_low), [AX, f"0 - 1.1 - {odd(edge_low)}", g * 0.892], "bulbs_white", ALL, turn=[0, 0 if g > 0 else 180, 0]) for g in (1, -1)], [bulbs(odd(edge_top), [AX, f"(top + 0.6) / 2 - {odd(edge_top)} / 2", f"{g} * 0.68"], "bulbs_white", ALL, turn=[f"0 - {g} * atan2(0.4, top - 1.2)", 0 if g > 0 else 180, 0]) for g in (1, -1)],
    [[bulbs(odd("reach - 2.6"), [f"{AX} {'+' if g > 0 else '-'} 0.262", f"0 - 1.2 - {odd('reach - 2.6')}", z], m, MID, turn=[0, 90 * g, 0]) for z, m in ((-0.4, "bulbs_red"), (0, "bulbs_warm"), (0.4, "bulbs_red"))] for g in (1, -1)])
shaft = [{**p, "at": [p["at"][0], add("yc", p["at"][1]), "zs"], "moves": "ease"} for p in flat_(
    wheel(0.17, f"2 * {AX} - 0.5", 0, 0, 0, "metal", ALL), wheel(0.176, 0.4, f"(i - 5) * (2 * {AX} - 2.2) / 11", 0, 0, BANDS, MID, count=11, pick="abs(i - 5) == 0 ? 3 : abs(i - 5) < 3 ? 2 : abs(i - 5) < 5 ? 1 : 0"), [box(odd(f"2 * {AX} - 2.0"), 0.12, 0.012, [0, "0.183 * cos(i * 90 + 45) - 0.06", "0.183 * sin(i * 90 + 45)"], "bulbs_party", MID, count=4, turn=["0 - i * 90 + 45", 0, 0], hide="back left right top bottom", fit=True, grain="x", when="lit")], wheel(0.25, 0.5, f"(i == 0 ? -1 : 1) * ({AX} - 0.5)", 0, 0, "enamel_blue", MID, count=2, round=0.02), wheel(0.4, 0.08, f"(i == 0 ? -1 : 1) * ({AX} - 0.3)", 0, 0, "enamel_blue", MID, count=2))]

# ------------------------------------------------------------------ the gondola
LONG = "(2 * gx + 1.24)"
BX = "(gx + 0.74)"  # a bracket
fascia = 1.36
shelf = gondola(
    profile([[-1.25, -0.26], [1.18, -0.3], [fascia, -0.28], [fascia, -0.02], [fascia - 0.03, 0], [-1.25, 0]], LONG, [0, FLOOR, 0], "alu_natural", ALL), box(f"{LONG} - 0.02", 0.012, 2.5, [0, FLOOR, 0.04], "steel_tread", NEAR, hide="bottom"), box("2 * gx", 0.42, 1.16, [0, FLOOR, -0.65], "pa", ALL, hide="bottom"), box("2 * gx", 0.012, 1.12, [0, FLOOR + 0.42, -0.65], "steel_tread", NEAR, hide="bottom"),
    # two rows of bulbs along its front, one along the raised row, lamps and bulbs underneath
    [box(odd(f"{LONG} - 0.1"), 0.12, 0.012, [0, FLOOR - 0.14 + y, fascia + 0.007], m, ALL, hide="back left right top bottom", fit=True, grain="x", when="lit") for y, m in ((0, "bulbs_red"), (-0.12, "bulbs_warm"))], box(f"{LONG} / 5 - 0.02", 0.3, 0.02, [f"(i - 2) * {LONG} / 5", FLOOR - 0.3, fascia - 0.008], "alu_natural", NEAR, count=5),
    [box(odd("2 * gx - 0.6"), 0.012, 0.12, [0, FLOOR - 0.294, z], "bulbs_blue", MID, hide="top front back left right", fit=True, grain="x", when="lit") for z in (-0.8, -0.1, 0.6)], cyl(0.1, 0.03, ["(i - 3.5) * gx * 0.26", FLOOR - 0.32, 0.95], "lamp_cool", NEAR, count=8), box(odd("2 * gx - 0.4"), 0.12, 0.012, [0, FLOOR - 0.2, -1.258], "bulbs_warm", MID, turn=[0, 180, 0], hide="back left right top bottom", fit=True, grain="x", when="lit"),
    [box(0.26, 0.05, 0.68, [f"{g} * (gx + 0.73)", FLOOR - 0.05, 0.99], "steel_tread", MID) for g in (1, -1)],
    box(odd("2 * gx - 0.2"), 0.12, 0.012, [0, FLOOR + 0.27, -0.058], "bulbs_blue", MID, hide="back left right top bottom", fit=True, grain="x", when="lit"), box(odd("2 * gx - 0.2"), 0.12, 0.03, [0, FLOOR + 1.27, -1.22], "bulbs_blue", MID, hide="left right top bottom", fit=True, grain="x", when="lit"),
    # end walls, steps up to the raised row, rails
    [side(0.05, [[-1.24, 0], [0.62, 0], [0.62, 0.3], [0.2, 0.95], [-0.2, 1.2], [-0.62, 1.62, 0.1], [-1.02, 1.62, 0.1], [-1.24, 0.9]], f"{g} * (gx + 0.03)", FLOOR, 0, "seat", ALL) for g in (1, -1)], [[box(0.52, 0.03, 0.34, [f"{g} * (gx + 0.34)", FLOOR + 0.14 * (q + 1) - 0.03, 0.42 - 0.34 * q], "steel_tread", MID), box(0.52, 0.034, 0.03, [f"{g} * (gx + 0.34)", FLOOR + 0.14 * (q + 1) - 0.032, 0.58 - 0.34 * q], "safety_yellow", NEAR), box(0.5, 0.14 * (q + 1) - 0.03, 0.02, [f"{g} * (gx + 0.34)", FLOOR, 0.56 - 0.34 * q], "graphite", NEAR)] for g in (1, -1) for q in range(3)],
    [rod(0.018, [["0 - gx - 0.1", y, -1.22], ["gx + 0.1", y, -1.22]], [0, FLOOR, 0], "metal", MID) for y in (0.8, 1.25)], rod(0.016, [[0, 0, -1.22], [0, 1.25, -1.22]], ["(2 * i / floor(seats / 2) - 1) * gx", FLOOR, 0], "metal", MID, count="floor(seats / 2) + 1"),
    # the brackets that carry it, up to its pivot
    [[side(0.24, [[-0.62, -0.28], [0.62, -0.28], [0.5, 0.9], [0.44, 1.95], *arc(0.44, 0, 180, 7, 0, 1.95)[1:-1], [-0.44, 1.95], [-0.5, 0.9]], f"{g} * {BX}", FLOOR, 0, "pa", ALL, round=0.012), wheel(0.32, 0.36, f"{g} * ({BX} + 0.14)", 0, 0, "steel_brushed", MID), wheel(0.3, 0.06, f"{g} * ({BX} - 0.14)", 0, 0, "metal", NEAR), box(0.03, 0.05, 0.05, [f"{g} * ({BX} - 0.18)", "0.22 * cos(i * 60) - 0.025", "0.22 * sin(i * 60)"], "steel", NEAR, count=6)] for g in (1, -1)])

SHELL = [[-0.24, 0], [0.02, 0], [0.06, 0.34], [0.3, 0.4], [0.33, 0.46], [0.28, 0.5], [0.0, 0.48], [-0.12, 0.95], [-0.18, 1.24], [-0.28, 1.24], [-0.31, 1.1]]
PAD = [[0.0, 0.49], [0.27, 0.51], [0.29, 0.55], [0.26, 0.58], [0.04, 0.57], [-0.05, 0.92], [-0.08, 1.14], [-0.16, 1.14], [-0.13, 0.93], [-0.03, 0.56]]
profile_ = lambda deep, points, m, lv=NEAR, **k: prism(deep, points, [0, 0, 0], m, lv, turn=[0, -90, 0], **k)
OVER = [[-0.17, 1.2, -0.2], [-0.18, 1.36, -0.08], [-0.18, 1.3, 0.08], [-0.17, 1.05, 0.19], [-0.13, 0.84, 0.23]]  # one side of a shoulder bar
seats = [
    *row(profile_(0.46, SHELL, "seat", NEAR), profile_(0.34, PAD, "plastic_black", NEAR), face(0.11, [[-0.15, 1.12], [0.15, 1.12], [0.115, 1.55], [0.08, 1.58], [-0.08, 1.58], [-0.115, 1.55]], 0, 0, -0.17, "plastic_black", NEAR, round=0.008), rod(0.019, [[0, 0.76, 0.26], [0, 0.0, 0.56]], [0, 0, 0], "metal", NEAR)),
    *[{**p, "at": [0, add("yg", FLOOR, v), add("zs", z)], "moves": LAST} for z, v in ROWS for p in (prism("2 * gx - 0.1", [[-0.24, 0], [0.02, 0], [0.06, 0.34], [0.33, 0.4], [0.3, 0.56], [0.04, 0.57], [-0.08, 1.2], [-0.31, 1.2]], [0, 0, 0], "seat", [1, 2], turn=[0, -90, 0]),)],
    *[{**p, "at": [p["at"][0], add("yg", FLOOR, v + 1.16), add("zs", z - 0.18)], "moves": LAST} for z, v in ROWS for p in (box(0.26, 0.4, 0.1, ["(i - (seats - 1) / 2) * 0.5", 0, 0], "plastic_black", [1, 1], count="seats", hide="bottom"), box("2 * gx - 0.3", 0.36, 0.1, [0, 0, 0], "plastic_black", FAR, hide="bottom"))]]
harness = row(part("tube", "bars", NEAR, [0, 0, 0], points=[[round(0.036 * co(60 * q), 4), round(0.036 * si(60 * q), 4)] for q in range(6)], path=[*OVER, *[[-x, y, z] for x, y, z in OVER[::-1]]]), face(0.09, [[-0.19, 0.7], [0.19, 0.7], [0.19, 0.79], [0.09, 0.83], [0.075, 0.97], [-0.075, 0.97], [-0.09, 0.83], [-0.19, 0.79]], 0, 0, 0.235, "bars", NEAR), moves="harness")

# ------------------------------------------------------------------ towers, struts, ballast
TX = "(gx + 2.35)"  # the middle of a tower
HEAD = 1.08
tower_outline = [[-1.05, 0], [1.05, 0], [0.78, 2.6], [0.68, "yc - 2.2"], [0.98, "yc - 1.0"], *arc(HEAD, -28, 208, 13, 0, "yc"), [-0.98, "yc - 1.0"], [-0.68, "yc - 2.2"], [-0.78, 2.6]]
STRUT = lambda g, s: [0, f"lerp(yc * 0.6, 0.42, {s})", f"{g} * lerp(0.62, 3.55, {s})"]
strut_bands = ["enamel_pink", "enamel_yellow", "enamel_green", "enamel_blue", "enamel_blue", "enamel_green", "enamel_yellow"]
TIER = "((yc - 0.4 - 3.45) / 4)"
tower = pair(
    side(0.62, tower_outline, TX, 0, 0, "pa", MID, round=0.014), side(0.62, [[-1.05, 0], [1.05, 0], [0.7, 2.6], [1.05, "yc"], [0.5, "yc + 1"], [-0.5, "yc + 1"], [-1.05, "yc"], [-0.7, 2.6]], TX, 0, 0, "pa", FAR),
    # flanges down its edges, plates across, a base with ribs and bolts
    [side(0.78, [[g * 0.84 - 0.03, 2.5], [g * 0.84 + 0.03, 2.5], [g * 0.71 + 0.03, "yc - 2.25"], [g * 0.71 - 0.03, "yc - 2.25"]], TX, 0, 0, "pa", NEAR) for g in (1, -1)], [box(0.8, 0.07, 2 * z, [TX, y, 0], "pa", NEAR, round=0.006) for y, z in ((2.55, 0.86), ("yc - 2.25", 0.76))], box(0.8, 0.5, 0.06, [TX, 0.36, "(k - 2) * 0.45"], "pa", NEAR, count=5), box(1.0, 0.06, 2.5, [TX, 0.3, 0], "graphite", MID),
    # the ring it turns in, bolts, the two motors with their gearboxes, junction boxes and hoses
    wheel(0.98, 0.14, "(gx + 1.9)", "yc", 0, "pb", MID, round=0.02), wheel(0.8, 0.42, "(gx + 1.75)", "yc", 0, "steel_brushed", MID), box(0.05, 0.05, 0.05, ["(gx + 1.82)", "yc + 0.9 * cos(k * 30) - 0.025", "0.9 * sin(k * 30)"], "steel", NEAR, count=12), wheel(0.7, 0.12, f"{TX} + 0.36", "yc", 0, "graphite", MID, round=0.02), wheel(0.4, 0.2, f"{TX} + 0.4", "yc", 0, "pa", NEAR, round=0.02),
    [[cyl(0.22, 1.0, [TX, "yc - 2.6", g * 1.02], "pa", MID, round=0.03), cyl(0.24, 0.04, [TX, "yc - 2.4 + 0.3 * k", g * 1.02], "pa", NEAR, count=3), box(0.46, 0.52, 0.42, [TX, "yc - 1.6", g * 1.0], "pa", MID, round=0.02), box(0.26, 0.3, 0.14, [f"{TX} + 0.3", "yc - 2.3", g * 1.02], "machine_grey", NEAR, round=0.01), tube(0.018, [[0.3, "yc - 2.3", g * 1.02], [0.36, "yc - 2.9", g * 0.9], [0.36, 0.8, g * 0.8]], [TX, 0, 0], "rubber", NEAR, bend=0.1)] for g in (1, -1)],
    # a jib crane on its head, with its winch and hook
    box(0.22, 0.44, 0.22, [TX, "yc + 1.0", 0], "pa", MID, round=0.01), box(1.7, 0.16, 0.14, [f"{TX} + 0.55", "yc + 1.4", 0], "pa", MID, round=0.01), wheel(0.13, 0.3, f"{TX} - 0.05", "yc + 1.66", 0, "graphite", NEAR), rod(0.008, [[0, 0, 0], [0, -0.42, 0]], [f"{TX} + 1.3", "yc + 1.42", 0], "steel", NEAR), rod(0.008, [[-1.45, 0.24, 0], [0, 0.02, 0]], [f"{TX} + 1.3", "yc + 1.56", 0], "steel", NEAR),
    # ladder on its back
    [rod(0.018, [[z, 0.9, 0], [z, "yc - 0.6", 0]], [TX, 0, "J * -1.34"], "steel_brushed", MID) for z in (-0.2, 0.2)], box(0.38, 0.022, 0.022, [TX, "1.1 + 0.36 * k", "J * -1.34"], "steel_brushed", NEAR, count="floor((yc - 1.8) / 0.36)"), box(0.03, 0.03, 0.5, [f"{TX} + (k % 2 == 0 ? -0.2 : 0.2)", "1.4 + floor(k / 2) * (yc - 2.6) / 2", "J * -1.1"], "steel_brushed", NEAR, count=6),
    # striped struts before and behind, their shoes
    [[tube(0.15, [STRUT(g, 0), STRUT(g, 1)], [TX, 0, 0], "metal", ALL), [tube(0.156, [STRUT(g, round(0.06 + 0.132 * q, 3)), STRUT(g, round(0.126 + 0.132 * q, 3))], [TX, 0, 0], m, MID) for q, m in enumerate(strut_bands)], box(0.5, 0.3, 0.6, [TX, 0.3, g * 3.6], "pa", MID, taper=0.8), box(0.4, 0.4, 0.3, [TX, "yc * 0.6 - 0.2", g * 0.66], "pa", NEAR, round=0.02)] for g in (1, -1)],
    # the frame on the ground: a beam along, two out under the tank, a ram that holds it
    box(0.5, 0.3, 8.0, [TX, 0, 0], "pa", ALL, round=0.01), [box(f"tx - {TX} + 1.2", 0.26, 0.3, [f"(tx + {TX} + 1.2) / 2", 0, z], "pa", MID, round=0.01) for z in (-1.1, 1.1)], tube(0.1, [[0.3, 1.7, 1.42], [f"tx - {TX} + 1.0", 0.42, 1.42]], [TX, 0, 0], "pa", MID), tube(0.13, [[0.3, 1.7, 1.42], [1.0, "1.7 - 0.7 * 1.28 / (tx - gx - 1.65)", 1.42]], [TX, 0, 0], "pa", NEAR), box(0.9, 0.05, 0.9, [TX, 0, "(k == 0 ? -1 : 1) * 3.6"], "graphite", MID, count=2),
    # the ballast tank: a square foot, a flange on brackets, four cylinders, a lid with lugs
    box(2.4, 2.9, 2.4, ["tx", 0.28, 0], "metal", ALL, round=0.02), [prism(0.016, pts, ["tx", 0.28, f"{g} * 1.206"], m, MID) for g in (1, -1) for m, pts in (("pa", [[-1.2, 0], [0, 0], [-1.2, 1.45]]), ("pb", [[0, 0], [1.2, 0], [1.2, 1.45]]), ("enamel_turquoise", [[0, 0.12], [0.98, 1.45], [0, 2.78], [-0.98, 1.45]]))], prism(0.016, star(0.5, 0.45, 8), ["tx", 1.73, "(k == 0 ? -1 : 1) * 1.216"], "pb", MID, count=2), cyl(1.42, 0.1, ["tx", 3.2, 0], "metal", MID, round=0.01), prism(0.03, [[0, 0], [0.28, 0.3], [0, 0.3]], ["tx + 1.16 * sin(k * 45 + 22.5)", 2.9, "1.16 * cos(k * 45 + 22.5)"], "metal", NEAR, count=8, turn=[0, "k * 45 + 22.5 - 90", 0]),
    cyl("1.22 - 0.045 * k", f"{TIER} + 0.02", ["tx", f"3.3 + {TIER} * k", 0], "metal", MID, count=4), cyl(1.2, f"{TIER} * 4", ["tx", 3.3, 0], "metal", FAR, top=1.08), cyl("1.26 - 0.045 * k", 0.05, ["tx", f"3.28 + {TIER} * (k + 1)", 0], "metal", NEAR, count=4), cyl(1.0, 0.16, ["tx", f"3.3 + {TIER} * 4", 0], "metal", MID, top=0.2),
    # bulbs up and down it, two lit rings, a crown
    bulbs(odd(f"{TIER} * 4 - 0.9"), ["tx + 1.262 * sin(k * 36)", 3.42, "1.262 * cos(k * 36)"], "bulbs_white", ALL, count=10, turn=[0, "k * 36", 0]), cyl(1.3, 0.42, ["tx", f"3.3 + {TIER} * 4 - 0.4", 0], "pa", ALL), [box(0.36, 0.12, 0.012, ["tx + 1.312 * sin(k * 16.3636)", f"3.3 + {TIER} * 4 {y}", "1.312 * cos(k * 16.3636)"], m, MID, count=22, turn=[0, "k * 16.3636", 0], hide="back left right top bottom", fit=True, grain="x", when="lit") for y, m in (("- 0.36", "bulbs_pink"), ("- 0.12", "bulbs_blue"))],
    box(0.17, 0.85, 0.17, ["tx + 1.18 * sin(k * 36 + 18)", f"3.3 + {TIER} * 4 - 0.02", "1.18 * cos(k * 36 + 18)"], "pb", MID, count=10, taper=0.04, turn=[180, "k * 36 + 18", 0]))

# ------------------------------------------------------------------ the ground: deck, fence, steps
DX = "(gx + 1.98)"  # half the deck
SX, SW = "(gx - 0.95)", 1.5  # the two stairs: where, how wide
HANG = [[u, v] for arc_ in ([(q / 8, 1.0 - 0.86 * math.sin(math.pi * q / 8) ** 0.6) for q in range(9)], [(0.86 - 0.72 * q / 8, 1.0 - 0.6 * math.sin(math.pi * q / 8) ** 0.6) for q in range(9)]) for u, v in arc_]


def rail(p0, p1, bays, cond="1"):
    """A fence on the deck's edge from p0 to p1 (x, z): posts, two rails, thin bars, and arcs that hang from the top rail between them."""
    along_x = p0[1] == p1[1]
    L = dict(b0=p0[0] if along_x else p0[1], b1=p1[0] if along_x else p1[1], bay=f"(b1 - b0) / max(1, {bays})")
    at = lambda p, y: [p, y, p0[1]] if along_x else [p0[0], y, p]
    pt = lambda p, y: [p, y, 0] if along_x else [0, y, p]
    comb = [pt(f"bay * {round((q // 2 + 1) / 15, 4)}", 0.98 if (q // 2 + q) % 2 else 0.14) for q in range(28)]
    parts = [rod(0.012, [pt(f"bay * {round(0.03 + 0.94 * u, 4)}", round(v, 3)) for u, v in HANG], at("b0 + bay * i", "dk"), "metal", NEAR, let=L, count=bays), rod(0.007, comb, at("b0 + bay * i", "dk"), "metal", NEAR, let=L, count=bays), *[rod(0.02, [pt("b0", y), pt("b1", y)], at(0, "dk"), "metal", lv, let=L) for y, lv in ((0.12, MID), (1.0, ALL))], rod(0.02, [pt("b0", 0.55), pt("b1", 0.55)], at(0, "dk"), "metal", [1, 1], let=L), box(0.06, 1.12, 0.06, at("b0 + bay * i", "dk"), "metal", MID, let=L, count=f"({bays}) + 1", hide="bottom")]
    return [{**p, "when": f"fence && ({cond})"} for p in parts]


def stair(x):
    """Five risers, stringers, rails, and over its foot a lit board on two posts."""
    tread = "zf + 1.12 - 0.28 * i"
    return [box(SW - 0.1, 0.04, 0.3, [x, "dk * (i + 1) / 5 - 0.04", f"{tread} - 0.02"], "steel_tread", MID, count=4), box(SW - 0.1, 0.03, 0.03, [x, "dk * (i + 1) / 5 - 0.034", f"{tread} + 0.132"], "safety_yellow", NEAR, count=4), box(SW, "dk - 0.1", 0.04, [x, 0.04, "zf - 0.03"], "graphite", MID),
            [[prism(0.05, [[0, 0], [1.22, 0], [1.22, 0.1], [0.1, "dk"], [0, "dk"]], [f"{x} + {g * SW / 2}", 0, "zf"], "pa", ALL, turn=[0, -90, 0]), tube(0.022, [[0, "dk", -0.02], [0, "dk + 1.0", -0.02], [0, "dk + 1.0", 0.1], [0, 1.0, 1.14], [0, 0.04, 1.18]], [f"{x} + {g * SW / 2}", 0, "zf"], "metal", MID, bend=0.08), rod(0.012, [[0, "dk + 0.5", 0], [0, 0.5, 1.15]], [f"{x} + {g * SW / 2}", 0, "zf"], "metal", NEAR)] for g in (-1, 1)]]


STROKES = {**PLATE, "C": (0.56, [[[0.56, 0.82], [0.42, 1], [0.14, 1], [0, 0.82], [0, 0.18], [0.14, 0], [0.42, 0], [0.56, 0.18]]]), "K": (0.56, [[[0, 0], [0, 1]], [[0.54, 1], [0, 0.42]], [[0.18, 0.62], [0.56, 0]]]), "S": (0.54, [[[0.54, 0.84], [0.4, 1], [0.14, 1], [0, 0.86], [0, 0.64], [0.14, 0.52], [0.4, 0.48], [0.54, 0.36], [0.54, 0.14], [0.4, 0], [0.14, 0], [0, 0.16]]])}


def text_(text, cap, at, m="enamel_night", r_=0.022):
    """A word in raised letters, its middle at `at`."""
    out, x = [], -(sum(STROKES[c][0] for c in text) + 0.3 * (len(text) - 1)) / 2
    for c in text:
        out += [rod(r_, [[round((x + a) * cap, 4), round(b * cap, 4), 0] for a, b in line], at, m, MID) for line in STROKES[c][1]]
        x += STROKES[c][0] + 0.3
    return out


def way(x, text):
    """The lit board over a stair: a bowed board between two posts, its word, bulbs above and below."""
    z = "zf + 1.42"
    bow_ = lambda grow: [[-0.95 - grow, -0.24 - grow], [0.95 + grow, -0.24 - grow], [0.95 + grow, 0.24 + grow, 0, 0.12], [-0.95 - grow, 0.24 + grow]]
    return [cyl(0.05, 3.0, [f"{x} + (i == 0 ? -1 : 1) * 0.9", 0.02, z], "pa", ALL, count=2), box(0.3, 0.03, 0.3, [f"{x} + (i == 0 ? -1 : 1) * 0.9", 0, z], "graphite", NEAR, count=2), prism(0.12, bow_(0.06), [x, 2.79, z], "pa", ALL, round=0.01), prism(0.03, bow_(-0.07), [x, 2.79, f"{z} + 0.063"], "enamel_yellow", MID), box(1.8, 0.12, 0.012, [x, 2.5, f"{z} + 0.068"], "bulbs_warm", ALL, hide="back left right top bottom", fit=True, grain="x", when="lit"), text_(text, 0.26, [x, 2.66, f"{z} + 0.085"])]


ground = still(
    box(f"2 * {DX}", 0.06, "zf + zb - 0.3", [0, "dk - 0.06", "(zf - zb + 0.3) / 2"], "steel_tread", ALL), [box(f"2 * {DX}", 0.2, 0.12, [0, "dk - 0.26", f"{z}"], "graphite", MID) for z in ("zf - 1.2", "0", "0 - zb * 0.55")], box(f"2 * {DX} - 0.1", "dk - 0.2", 0.04, [0, 0.1, "0 - zb + 0.34"], "graphite", MID), [box(0.04, "dk - 0.14", "zf + zb - 0.4", [f"{g} * ({DX} - 0.03)", 0.06, "(zf - zb + 0.3) / 2"], "pa", ALL) for g in (1, -1)],
    # its front edge: a yellow board with red chevrons, a row of bulbs above
    box(f"2 * {DX}", "dk - 0.24", 0.04, [0, 0.1, "zf - 0.02"], "pb", ALL), prism(0.012, [[-0.2, -0.24], [0, -0.24], [0.2, 0], [0, 0.24], [-0.2, 0.24], [0, 0]], [f"((i + 0.5) / n * 2 - 1) * {DX}", "dk / 2 - 0.02", "zf + 0.007"], "enamel_red", MID, count=f"floor(2 * {DX} / 0.62)"), box(f"2 * {DX}", 0.13, 0.05, [0, "dk - 0.135", "zf - 0.02"], "metal", MID), box(odd(f"2 * {DX} - 0.05"), 0.12, 0.012, [0, "dk - 0.13", "zf + 0.012"], "bulbs_warm", ALL, hide="back left right top bottom", fit=True, grain="x", when="lit"),
    box(0.1, "dk - 0.06", 0.1, [f"(i / 6 * 2 - 1) * ({DX} - 0.1)", 0, "zf - 0.1"], "graphite", NEAR, count=7),
    rail((f"0 - {SX} + {SW / 2}", "zf - 0.05"), (f"{SX} - {SW / 2}", "zf - 0.05"), "nf"), [rail((f"{g} * ({SX} + {SW / 2})", "zf - 0.05"), (f"{g} * {DX}", "zf - 0.05"), "1") for g in (1, -1)], [rail((f"{g} * {DX}", "1.35"), (f"{g} * {DX}", "zf - 0.05"), "ns") for g in (1, -1)], [rail((f"{g} * {DX}", "0 - zb + 0.35"), (f"{g} * {DX}", "-1.4"), "nb") for g in (1, -1)],
    stair(f"(0 - {SX})"), stair(SX), way(f"(0 - {SX})", "ENTER"), way(SX, "EXIT"),
    # where one steps over to the gondola: a stand at each end of it, under the arms, with a stair of its own
    [[box(0.96, 0.05, 2.5, [f"{g} * (gx + 1.47)", "stand - 0.05", 0.95], "steel_tread", MID), box(0.92, 0.12, 0.04, [f"{g} * (gx + 1.47)", "stand - 0.17", 2.17], "pa", MID), [box(0.04, 0.12, 2.5, [f"{g} * (gx + {x})", "stand - 0.17", 0.95], "pa", MID) for x in (1.01, 1.93)], box(0.07, "stand - dk - 0.05", 0.07, [f"{g} * (gx + (i % 2 == 0 ? 1.03 : 1.91))", "dk", "i < 2 ? -0.2 : 2.1"], "graphite", MID, count=4),
      box(0.88, 0.04, 0.28, [f"{g} * (gx + 1.47)", "dk + (stand - dk) * (i + 1) / 9 - 0.04", "4.14 - 0.26 * i"], "steel_tread", MID, count=8), box(0.88, 0.03, 0.03, [f"{g} * (gx + 1.47)", "dk + (stand - dk) * (i + 1) / 9 - 0.034", "4.275 - 0.26 * i"], "safety_yellow", NEAR, count=8, hide="bottom back"), [prism(0.04, [[0, 0], [2.14, 0], [2.14, 0.12], [0.08, "stand - dk"], [0, "stand - dk"]], [f"{g} * (gx + {x})", "dk", 2.19], "pa", MID, turn=[0, -90, 0]) for x in (1.01, 1.93)],
      [rod(0.02, line, [f"{g} * (gx + {x})", "stand", 0], "metal", MID) for x, line in ((1.93, [[0, 0, -0.26], [0, 0.88, -0.26], [0, 0.88, 2.2], [0, "dk - stand + 0.9", 4.3], [0, "dk - stand", 4.32]]), (1.01, [[0, 0, 1.5], [0, 0.88, 1.5], [0, 0.88, 2.2], [0, "dk - stand + 0.9", 4.3], [0, "dk - stand", 4.32]]))], rod(0.014, [[0, 0.45, -0.26], [0, 0.45, 2.2], [0, "dk - stand + 0.45", 4.31]], [f"{g} * (gx + 1.93)", "stand", 0], "metal", NEAR), rod(0.02, [[-0.46, 0.88, 0], [0.46, 0.88, 0]], [f"{g} * (gx + 1.47)", "stand", -0.26], "metal", MID)] for g in (1, -1)],
    # floodlights on low posts in the corners, turned up at the gondola
    [[cyl(0.045, 1.6, [f"{g} * ({DX} - 1.5)", "dk", "zf - 0.35"], "metal", MID), box(0.34, 0.26, 0.14, [f"{g} * ({DX} - 1.5)", "dk + 1.6", "zf - 0.35"], "graphite", MID, turn=[35, 180, 0], round=0.012), box(0.3, 0.22, 0.012, [f"{g} * ({DX} - 1.5)", "dk + 1.65", "zf - 0.42"], "lamp_cool", NEAR, turn=[35, 180, 0])] for g in (1, -1)])

# ------------------------------------------------------------------ the painted arch behind, with the name
AW, A0 = "(gx + 2.3)", 0.7  # half its width; where its curve begins
bend_ = lambda t, less: [times(co(t), f"{AW} - {less}"), add(A0, times(si(t), f"ah - {A0} - {less}"))]
band_ = lambda out_, in_, many=24: [*[bend_(180 * q / many, out_) for q in range(many + 1)], *[bend_(180 - 180 * q / many, in_) for q in range(many + 1)]]
Z0 = "0 - zb"
rays = ["enamel_blue", "enamel_turquoise", "enamel_blue", "enamel_purple"]
P_, S_ = (5, g8((0, 0), (2, 0), (2, 3), (5, 3), (5, 8), (0, 8)), g8((2, 5), (3, 5), (3, 6), (2, 6))), (5, g8((0, 0), (5, 0), (5, 5), (2, 5), (2, 6), (5, 6), (5, 8), (0, 8), (0, 3), (3, 3), (3, 2), (0, 2)), None)
SIGNS = {**GLYPH, "P": P_, "S": S_}


def name(text, y, z, unit=0.12, gap=0.16, space=0.42):
    """Letters of bulbs, two bulbs thick and eight high."""
    out, x = [], -(sum(SIGNS[c][0] * unit + gap if c != " " else space - gap for c in text) - gap) / 2
    for c in text:
        if c == " ":
            x += space - gap
            continue
        wide, line, hole = SIGNS[c]
        out.append(prism(0.03, line, [round(x - 0.06, 4), y, z], "bulbs_red", ALL, fit=True, when="lit", **({"holes": [hole]} if hole else {})))
        x += wide * unit + gap
    return out


scroll = lambda g: [[-3.0 - g, -0.7 - g], [3.0 + g, -0.7 - g], [3.3 + g, -0.3, 0.2], [3.05 + g, 0.15, 0.2], [2.4, 0.62 + g, 0, 0.12], [0.9, 0.7 + g, 0, 0.14], [-0.9, 0.7 + g, 0, 0.12], [-2.4, 0.62 + g], [-3.05 - g, 0.15, 0.2], [-3.3 - g, -0.3, 0.2]]
wall_ = [{**p, "when": f"({p['when']}) && back" if "when" in p else "back"} for p in still(
    prism(0.08, [[f"0 - {AW}", 0.12], [AW, 0.12], *[bend_(180 * q / 24, 0) for q in range(25)]], [0, 0, Z0], "enamel_night", ALL), [prism(0.014, [[0, A0], bend_(180 * q / 14 + 0.01, 0.62), bend_(180 * (q + 0.5) / 14, 0.62), bend_(180 * (q + 1) / 14, 0.62)], [0, 0, f"{Z0} + 0.05"], rays[q % 4], ALL) for q in range(14)],
    # rainbow of bulbs round it, a sun of bulbs in its middle, stars
    [{**tape([[*bend_(180 - 180 * q / 22, less), 0] for q in range(23)], "up", m), "at": [0, 0, f"{Z0} + 0.03"]} for less, m in ((0.1, "bulbs_red"), (0.28, "bulbs_warm"), (0.46, "bulbs_green"))], prism(0.02, band_(0.02, 0.58, 8), [0, 0, f"{Z0} + 0.055"], "bulbs_warm", FAR, fit=True, when="lit"),
    prism(0.03, [[1.35, 0], *[[round(1.35 * co(a), 3), round(1.35 * si(a), 3)] for a in range(15, 180, 15)], [-1.35, 0]], [0, A0, f"{Z0} + 0.07"], "pb", ALL), prism(0.012, [[1.14, 0.06], *[[round(1.14 * co(a), 3), round(0.06 + 1.1 * si(a), 3)] for a in range(20, 180, 20)], [-1.14, 0.06]], [0, A0, f"{Z0} + 0.09"], "bulbs_warm", MID, fit=True, when="lit"), prism(0.012, [[0.6, 0.06], *[[round(0.6 * co(a), 3), round(0.06 + 0.56 * si(a), 3)] for a in range(30, 180, 30)], [-0.6, 0.06]], [0, A0, f"{Z0} + 0.098"], "bulbs_red", NEAR, fit=True, when="lit"),
    prism(0.012, star(0.26, 0.42, 5), [f"(i % 2 == 0 ? -1 : 1) * {AW} * (0.36 + 0.2 * floor(i / 2))", f"ah * (0.62 - 0.17 * floor(i / 2))", f"{Z0} + 0.066"], "enamel_yellow", MID, count=6),
    # the board on top, the name, two lit wheels, props behind
    [prism(d, scroll(g), [0, "ah + 0.42", f"{Z0} + {z}"], m, lv, round=0.01 if g > 0 else None) for d, g, z, m, lv in ((0.12, 0.06, 0.1, "pa", MID), (0.03, -0.05, 0.17, "enamel_cream", ALL))], name("TOP SPIN", "ah + 0.38", f"{Z0} + 0.2"), [box(5.88, 0.12, 0.012, [0, f"ah + 0.42 + {y}", f"{Z0} + 0.193"], "bulbs_warm", MID, hide="back left right top bottom", fit=True, grain="x", when="lit") for y in (-0.72,)],
    [[drum(0.62, 0.12, g * 3.75, "ah + 0.2", f"{Z0} + 0.16", "pa", MID, round=0.02), prism(0.012, star(0.56, 0.5, 8), [g * 3.75, "ah + 0.2", f"{Z0} + 0.226"], "bulbs_red", MID, fit=True, when="lit"), prism(0.012, star(0.3, 0.5, 8), [g * 3.75, "ah + 0.2", f"{Z0} + 0.233"], "bulbs_white", NEAR, fit=True, when="lit")] for g in (1, -1)],
    [[rod(0.045, [[0, 0.1, 0], [0, f"ah * {f}", 0]], [f"{x} * {AW}", 0, f"{Z0} - 0.09"], "graphite", MID), rod(0.035, [[0, f"ah * {f} * 0.8", -0.09], [0, 0.1, -0.85]], [f"{x} * {AW}", 0, Z0], "graphite", MID), box(0.3, 0.1, 1.0, [f"{x} * {AW}", 0, f"{Z0} - 0.42"], "graphite", NEAR)] for x, f in ((-0.8, 0.55), (-0.3, 0.95), (0.3, 0.95), (0.8, 0.55))])]

CX, CZ = "(w / 2 - 1.15)", "(zf - 0.4)"
SWAP = {"arm": "metal", "pb": "pa", "pa": "pa"}  # the cabin takes the colours of this ride
cabin = still([{**p, "material": SWAP.get(p["material"], p["material"]) if isinstance(p["material"], str) else p["material"]} for p in flat_(booth(CX, CZ))], prism(0.1, [[-0.8, 0], [0.8, 0], [0.8, 0.44, 0, 0.1], [-0.8, 0.44]], [CX, 2.5, f"{CZ} + 0.74"], "pb", MID, round=0.008), text_("TICKETS", 0.2, [CX, 2.7, f"{CZ} + 0.8"]),
              [prism(0.014, [[x, 0], [x + 0.24, 0], [x + 0.5, 0.86], [x + 0.26, 0.86]], [CX, 0.11, f"{CZ} + 0.742"], m, MID) for x, m in ((-0.62, "pa"), (-0.28, "enamel_turquoise"), (0.06, "pb"))])

# ------------------------------------------------------------------ how it goes
# The arms go over three times in a round, slowly at first and at last. The gondola, let go and held again, hangs level, rocks 42 degrees one way and 117 the other,
# then turns over itself four times. It hangs on the arms, so their turn is taken off its own.
ROUND = 52
ARMS_GO, GO_K = (1080, -120), 4
axle, pivot = dict(kind="hinge", axis=[1, 0, 0], at=[0, "yc", "zs"]), dict(kind="hinge", axis=[1, 0, 0], at=[0, "yg", "zs"])
loop = lambda id, pt, en, where, open_, many, on_, sway=True: dict(id=id, name=two(pt, en), **where, open=open_, seconds=round(ROUND / many, 4), loop=True, **({"sway": True} if sway else {}), on=on_, **{"with": "run"})
moving = [dict(id="run", name=two("Girar", "Ride"), **axle, open=ARMS_GO[0], seconds=ROUND, loop=True), loop("ease", "Embalo dos braços", "The arms' pace", axle, ARMS_GO[1], 1, "run"), loop("roll", "Gôndola", "Gondola", pivot, 360 * GO_K - ARMS_GO[0], 1, "ease", False),
          loop("rock1", "Balanço 1", "Rocking 1", pivot, -350 - ARMS_GO[1], 1, "roll"), loop("rock2", "Balanço 2", "Rocking 2", pivot, 49, 4, "rock1"), loop("rock3", "Balanço 3", "Rocking 3", pivot, 40, 3, "rock2"),
          dict(id="harness", name=two("Travas de ombro", "Shoulder bars"), kind="hinge", axis=[1, 0, 0], each=2, at=[0, f"yg + {FLOOR + 1.2} + (i == 0 ? {ROWS[0][1]} : {ROWS[1][1]})", f"zs - 0.2 + (i == 0 ? {ROWS[0][0]} : {ROWS[1][0]})"], open=-62, seconds=1.8, on=LAST)]

top_spin = recipe("top_spin", "Top spin", M + "top spin with 40 seats in two rows of 20 (28 to 40 here), about 20 m at its highest, two arms with counterweights turned by motors, a gondola that has only brakes, water ballast in both towers; other sizes taken from photographs, with the seats' pitch of 50 cm for scale",
    ["w", "h", "deep"],
    [length("w", "Largura", "Width", 21.2, 18.2, 21.2, "x"), length("d", "Profundidade", "Depth", 15.6, 15, 19, "z"), length("h", "Altura parado", "Height at rest", 16.4, 14.5, 17.4, "y"),
     PAINT("pa", "Torres", "Towers", "enamel_purple"), PAINT("pb", "Detalhes", "Details", "enamel_yellow"), PAINT("metal", "Braços e lastros", "Arms and ballast", "lacquer_white"), stuff("seat", "Assentos", "Seats", "enamel_blue", "paint plastic"), stuff("bars", "Travas de ombro", "Shoulder bars", "enamel_turquoise", "paint plastic metal"), switch("back", "Painel de fundo", "Painted arch", True), switch("lit", "Lâmpadas", "Bulbs", True), switch("fence", "Grade", "Fence", True)],
    [ground, wall_, cabin, tower, arm, shaft, shelf, seats, harness],
    dict(dk="0.9", seats="clamp(floor((w - 11.1) / 0.5 + 0.001), 14, 20)", gx="seats * 0.25 + 0.12", reach="(h - 5.56) / 1.89", top="0.89 * reach", sweep="reach + 2.66", yc="sweep + 1.0 + dk", yg="yc - reach", stand=f"yg - {-FLOOR}", tx="w / 2 - 1.42", ah="5.0",
         zb="sqrt(max(1, pow(sweep + 0.4, 2) - pow(yc - 6.35, 2)))", need="sqrt(max(1, pow(sweep + 0.3, 2) - pow(yc - 2.05, 2))) + 0.1", deep="max(d, zb + 2.75 + max(need, 4.95))", zf="deep - zb - 2.75", zs="(zb + 1.0 - zf - 1.75) / 2", nf=f"max(3, round(2 * ({SX} - {SW / 2}) / 1.7))", ns="max(1, round((zf - 1.4) / 1.7))", nb="max(2, round((zb - 1.75) / 1.7))"),
    over=0.12, loose=True, clear=dict(front=2), moving=moving,
    lights=[dict(moves=LAST, at=["(i == 0 ? -1 : 1) * gx * 0.5", "yg - 0.3", "zs + 2.6"], count=2, lumens=1100, kelvin=3200, when="lit"), dict(at=["(i == 0 ? -1 : 1) * gx * 0.6", 3.2, "zs - zb + 3.2"], count=2, lumens=1500, kelvin=3000, when="lit && back"), dict(at=[f"(i == 0 ? -1 : 1) * ({DX} - 1.5)", "dk + 2.0", "zs + zf - 0.6"], count=2, lumens=3800, kelvin=4300, when="lit"), dict(at=[f"(i == 0 ? -1 : 1) * {SX}", 2.4, "zs + zf + 1.9"], count=2, lumens=700, kelvin=2700, when="lit")],
    anchors=[anchor("ride", "sit", ["(i % seats - (seats - 1) / 2) * 0.5", f"yg + {FLOOR + 0.55} + (i < seats ? {ROWS[0][1]} : {ROWS[1][1]})", f"zs + 0.1 + (i < seats ? {ROWS[0][0]} : {ROWS[1][0]})"], 0, count="2 * seats"), anchor("way_in", "stand", [f"0 - {SX}", "dk", "zs + zf - 0.6"], 180), anchor("operator", "hand", ["w / 2 - 1.3", 1.0, "zs + zf - 0.4"], 270)],
    facts=[fact("seats", "Lugares", "Seats", "2 * seats"), fact("top", "Altura no ponto mais alto", "Height at its highest", "yc + sweep", "m")])

if __name__ == "__main__":
    save(top_spin)
