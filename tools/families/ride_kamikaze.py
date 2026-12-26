"""city.rides: the Kamikaze, two pendulums on one axle, made from photographs. Usage: python tools/families/ride_kamikaze.py
The drawing has its own frames: `still` for what stands (z from the tower's axis), `arm` for what turns about the axle (y from the axle, drawn for the front
arm, looking at +z), `half` for one straight half of a gondola (u outwards from its middle, v up from its floor, z from its middle line, + on the outside).
The rear arm is the front one turned half a circle about the tower; the left half of a gondola is the right one mirrored."""
import math

from lib import *

M = "Medidas de mercado: "
SHIFT = -0.65  # the steps stand in front of the deck, so the tower stands behind the middle of the plot
BEND = 13.0  # each half of a gondola and of the sign leans by so much
C, SN = round(math.cos(math.radians(BEND)), 5), round(math.sin(math.radians(BEND)), 5)
ARM, ZA = "beat3", 1.55  # the last of the four motions that make the swing; how far an arm stands from the tower's axis
U0, PITCH, ROOF, WIDE = 0.62, 0.8, 1.76, 0.76  # half a gondola: where it begins, a row, its height, half its width
co, si = (lambda a: round(math.cos(math.radians(a)), 4)), (lambda a: round(math.sin(math.radians(a)), 4))
PAINT = lambda id, pt, en, d: stuff(id, pt, en, d, "paint metal")


def rod(r, path, at, m, lv=MID, **k):
    """A thin bar with four sharp edges."""
    return part("tube", m, lv, at, points=[[r, r], [-r, r], [-r, -r], [r, -r]], path=path, **k)


def add(*t):
    """A sum of numbers and formulas, the numbers added up here."""
    fixed, rest = round(sum(q for q in t if not isinstance(q, str)), 5), [q for q in t if isinstance(q, str)]
    return fixed if not rest else " + ".join([f"({q})" for q in rest] + ([str(fixed)] if fixed else []))


def times(k, q):
    if q == 0 or k == 0:
        return 0
    return round(k * q, 5) if not isinstance(k, str) and not isinstance(q, str) else q if k == 1 else f"({q}) * {k}"


def still(*parts, y=0):
    """What stands: z is told from the tower's axis."""
    return [{**p, "at": [p["at"][0], add(p["at"][1], y), add(p["at"][2], SHIFT)]} for p in flat_list(list(parts))]


def arm(*parts, moves=ARM):
    """What turns about the axle, for both arms. J is 1 in front and -1 behind; k counts the copies of one arm."""
    out = []
    for p in flat_list(list(parts)):
        q, per, own = dict(p), p.get("count", 1), {l["id"]: l["is"] for l in p.get("let", [])}
        x, y, z = p["at"]
        own = {"J": "i < n / 2 ? 1 : -1", **({} if per == 1 else {"k": "i % (n / 2)"}), **own}
        a, b, c = p.get("turn", [0, 0, 0])
        if p["shape"] in ("tube", "sheet"):
            key = "path" if p["shape"] == "tube" else "points"
            q[key] = [[times("J", add(x, u)), add(y, v, "yc"), add(times("J", add(z, w)), SHIFT)] for u, v, w in p[key]]
            q["at"] = [0, 0, 0]
        else:
            q["at"] = [times("J", x), add("yc", y), add(times("J", z), SHIFT)]
            q["turn"] = [a, add(b, "90 - 90 * J"), times("J", c)]
        out.append({**q, "let": lets(**own), "count": 2 if per == 1 else f"2 * ({per})", "moves": moves})
    return out


def half(*parts, moves=ARM):
    """What belongs to the four halves of the gondolas. X is 1 where the half points to +x; k counts the copies of one half.
    Bars and sheets are mirrored. Solid things are turned about, not mirrored: they come alike on both sides of the middle line, or stand on it."""
    out = []
    for p in flat_list(list(parts)):
        q, per, own = dict(p), p.get("count", 1), {l["id"]: l["is"] for l in p.get("let", [])}
        u, v, w = p["at"]
        a, b, c = p.get("turn", [0, 0, 0])
        own = {"J": "i < n / 2 ? 1 : -1", "X": "J * (floor(i * 4 / n) % 2 == 0 ? 1 : -1)", **({} if per == 1 else {"k": "i % (n / 4)"}), **own}
        place = lambda u, v: (times("X", add(times(C, u), times(-SN, v))), add("yb", times(SN, u), times(C, v)))
        if p["shape"] in ("tube", "sheet"):
            key = "path" if p["shape"] == "tube" else "points"
            q[key] = [[*place(add(u, x), add(v, y)), add(times("J", add(w, z, ZA)), SHIFT)] for x, y, z in p[key]]
            q["at"] = [0, 0, 0]
        else:
            lift = p["size"][1] if p["shape"] in ("box", "cyl", "puff") else 0  # these stand on their foot and turn about their middle
            x, y = place(u, add(v, times(0.5, lift)))
            q["at"] = [x, add(y, times(-0.5, lift)), add(times("X", w), SHIFT, f"{ZA} * J")]
            q["turn"] = [a, add(b, "90 - 90 * X"), times("X", add(c, BEND))]
        out.append({**q, "let": lets(**own), "count": 4 if per == 1 else f"4 * ({per})", "moves": moves})
    return out


odd = lambda long: f"(0.12 * (2 * floor((({long}) / 0.12 - 1) / 2) + 1))"  # a strip of bulbs that ends between two bulbs
bulbs = lambda long, at, m, lv=ALL, **k: box(0.12, long, 0.02, at, m, lv, hide="back left right top bottom", fit=True, grain="y", when="lit", **k)
star = lambda r, inner, tips: [[round(r * (1 if q % 2 == 0 else inner) * math.cos(math.radians(90 + q * 180 / tips)), 4), round(r * (1 if q % 2 == 0 else inner) * math.sin(math.radians(90 + q * 180 / tips)), 4)] for q in range(2 * tips)]
drum = lambda r, long, x, y, z, m, lv=MID, **k: cyl(r, long, [x, add(y, -long / 2), z], m, lv, turn=[90, 0, 0], **k)  # a cylinder along the axle
slab = lambda deep, points, y, z, m, lv=ALL, **k: prism(deep, points, [0, y, z], m, lv, **k)
on_fence = lambda p: {**p, "when": "fence"}

# ------------------------------------------------------------------ tower
FACE = 0.55  # half the tower's depth
edge = lambda y: f"(0.78 - ({y}) * ts)"  # half its width, y above the deck
flames = lambda tall, valley: [[f"0 - {edge(0.02)}", 0.02], [edge(0.02), 0.02], [edge(tall), tall], *[[f"{edge(tall)} * {round(1 - q / 3, 4)}", valley if q % 2 else tall] for q in range(1, 6)], [f"0 - {edge(tall)}", tall]]
flames_side = lambda tall, valley: [[-0.53, 0.02], [0.53, 0.02], *[[round(0.53 * (1 - q / 2), 4), valley if q % 2 else tall] for q in range(5)]]
FLAMES = (("enamel_purple", 2.5, 1.55), ("pa", 1.85, 0.95), ("pb", 1.15, 0.4))
STAY = lambda s: ["0 - lerp(xh + 0.75, 0.75, {0})".format(s), "lerp(dk + 0.22, yc - 1.1, {0})".format(s), 0]
RAM = lambda s, z: [f"lerp(xh - 0.6, {edge('tall * 0.36')} - 0.02, {s})", f"lerp(dk + 0.5, dk + tall * 0.36, {s})", z]
HOOP = f"{edge('2.6 + 0.9 * i')} + 0.17"
tower = still(
    slab(2 * FACE, [[-0.78, 0], [0.78, 0], [0.5, "tall"], [-0.5, "tall"]], "dk", 0, "metal", ALL, round=0.012),
    [slab(0.012, flames(a, b), "dk", g * (FACE + 0.007 + 0.006 * q), m, ALL if q < 2 else MID) for q, (m, a, b) in enumerate(FLAMES) for g in (1, -1)],
    [prism(0.012, flames_side(a, b), [g * (0.787 + 0.006 * q), "dk", 0], m, MID, turn=[0, 90 * g, f"{g} * slope"]) for q, (m, a, b) in enumerate(FLAMES) for g in (1, -1)],
    # foot plate with gussets and bolts, site joint half way up
    box(2.3, 0.05, 1.22, [0, "dk", 0], "graphite", MID, round=0.006), [prism(0.03, [[0, 0], [0.34, 0], [0, 0.5]], [g * 0.8, "dk + 0.05", "(i - 1) * 0.45"], "metal", NEAR, count=3, turn=[0, 0 if g > 0 else 180, 0]) for g in (1, -1)],
    box(0.06, 0.04, 0.06, ["(i % 2 == 0 ? -1 : 1) * 1.07", "dk + 0.05", "(floor(i / 2) - 1.5) * 0.3"], "steel", NEAR, count=8),
    [box(f"2 * {edge('tall * 0.5')} + 0.16", 0.05, 1.18, [0, f"dk + tall * 0.5 + {0.052 * q}", 0], "metal", NEAR, round=0.004) for q in (0, 1)],
    [box(0.05, 0.16, 0.05, [f"(i - 2) * {edge('tall * 0.5')} * 0.45", "dk + tall * 0.5 - 0.03", g * (FACE + 0.02)], "steel", NEAR, count=5) for g in (1, -1)],
    # ladder with hoops up the right side
    [rod(0.02, [[f"{edge(0.2)} + 0.17", "dk + 0.2", 0], [f"{edge('tall')} + 0.17", "yc + 0.15", 0]], [0, 0, z], "steel_brushed", MID) for z in (-0.21, 0.21)],
    box(0.024, 0.024, 0.42, [f"{edge('0.4 + 0.42 * i')} + 0.17", "dk + 0.4 + 0.42 * i", 0], "steel_brushed", NEAR, count="floor((tall - 0.4) / 0.42)", hide="front back"), box(0.18, 0.03, 0.03, [f"{edge('0.6 + 2.4 * floor(i / 2)')} + 0.09", "dk + 0.6 + 2.4 * floor(i / 2)", "i % 2 == 0 ? -0.21 : 0.21"], "steel_brushed", NEAR, count="2 * floor((tall - 0.6) / 2.4)"),
    rod(0.011, [[0, 0, -0.21], [0.3, 0, -0.33], [0.62, 0, -0.2], [0.62, 0, 0.2], [0.3, 0, 0.33], [0, 0, 0.21]], [HOOP, "dk + 2.6 + 0.9 * i", 0], "steel_brushed", NEAR, count="floor((tall - 2.6) / 0.9)"),
    [rod(0.009, [[f"{edge(2.6)} + 0.79", "dk + 2.6", z], [f"{edge('tall')} + 0.79", "dk + tall - 0.3", z]], [0, 0, 0], "steel_brushed", NEAR) for z in (-0.2, 0.2)],
    # the head: a drum, a slewing ring on each face, motors with their brakes, a pump
    drum(0.66, 1.12, 0, "yc", 0, "metal", ALL, round=0.03), drum(0.78, 0.1, 0, "yc", "(i == 0 ? -1 : 1) * 0.61", "arm", MID, count=2, round=0.012), drum(0.6, 0.12, 0, "yc", "(i == 0 ? -1 : 1) * 0.72", "graphite", MID, count=2), drum(0.4, 0.5, 0, "yc", "(i == 0 ? -1 : 1) * 1.0", "steel_brushed", MID, count=2),
    box(0.055, 0.055, 0.04, ["0.7 * cos(floor(i / 2) * 45)", "yc + 0.7 * sin(floor(i / 2) * 45) - 0.028", "(i % 2 == 0 ? -1 : 1) * 0.675"], "steel", NEAR, count=16, turn=[0, 0, "floor(i / 2) * 45"]),
    [[drum(0.17, 0.42, x, f"yc + {y}", -0.16, "graphite", NEAR, round=0.02), drum(0.2, 0.05, x, f"yc + {y}", 0.08, "steel", NEAR), drum(0.13, 0.4, x, f"yc + {y}", 0.3, "arm", NEAR, round=0.02)] for x, y in ((-0.74, 0.34), (-0.8, -0.16), (0.72, 0.42))],
    slab(0.9, [[-0.5, 0], [0.5, 0], [0.5, 0.12, 0.03], [-0.5, 0.12, 0.03]], "yc + 0.6", 0, "metal", NEAR), box(0.5, 0.3, 0.5, [0, "yc + 0.72", 0], "machine_grey", NEAR, round=0.02), tube(0.02, [[-0.2, "yc + 0.84", 0.12], [-1.02, "yc + 0.84", 0.12], [-1.02, "yc - 0.4", 0.3], [f"0 - {edge('tall * 0.8')} - 0.04", "dk + tall * 0.8", 0.3], [f"0 - {edge(0.6)} - 0.04", "dk + 0.6", 0.3]], [0, 0, 0], "rubber", NEAR, bend=0.15),
    # the stay: a telescope with its lock, from the head to the far end of the trailer; two rams that raised the tower
    tube(0.11, [STAY(0), STAY(0.56)], [0, 0, 0], "metal", ALL), tube(0.07, [STAY(0.55), STAY(1.02)], [0, 0, 0], "steel_brushed", ALL), tube(0.14, [STAY(0.53), STAY(0.57)], [0, 0, 0], "arm", NEAR),
    [prism(0.04, [[-0.24, 0], [0.24, 0], [0.12, 0.36, 0.08], [-0.12, 0.36, 0.08]], ["0 - xh - 0.75", "dk", z], "metal", NEAR) for z in (-0.15, 0.15)], box(0.5, 0.26, 0.4, [-0.66, "yc - 1.28", 0], "metal", NEAR, round=0.01),
    [[tube(0.085, [RAM(0, z), RAM(0.55, z)], [0, 0, 0], "arm", MID), tube(0.05, [RAM(0.54, z), RAM(1, z)], [0, 0, 0], "chrome", MID)] for z in (-0.4, 0.4)],
    # lamps on the tower
    [[box(0.34, 0.2, 0.1, [0, "dk + tall * 0.62", g * 0.62], "graphite", NEAR, round=0.01), box(0.3, 0.16, 0.01, [0, "dk + tall * 0.62 + 0.02", g * 0.675], "lamp_cool", NEAR)] for g in (1, -1)])

# ------------------------------------------------------------------ arms
FRONT = ZA + 0.25 + 0.06  # the face of the white boards
LAST = FRONT + 0.012
COLOURS = ["bulbs_red", "bulbs_warm", "bulbs_blue", "bulbs_white"]
STAR = (("bulbs_red", 0.86, 0.56), ("bulbs_warm", 0.66, 0.5), ("bulbs_blue", 0.44, 0.5), ("bulbs_white", 0.2, 0.6))
low = "(0.54 - y * 0.14 / drop)"  # half the width of the lower arm, y below the axle
chevron = lambda w: [[0, -0.12], [w, f"{w} - 0.12"], [w, f"{w} + 0.24"], [0, 0.24], [f"0 - {w}", f"{w} + 0.24"], [f"0 - {w}", f"{w} - 0.12"]]
hexagon = lambda g: [[-0.4 - g * 0.41, -0.62 - g], [0.4 + g * 0.41, -0.62 - g], [0.7 + g, -0.3 - g * 0.41], [0.7 + g, 0.3 + g * 0.41], [0.4 + g * 0.41, 0.62 + g], [-0.4 - g * 0.41, 0.62 + g], [-0.7 - g, 0.3 + g * 0.41], [-0.7 - g, -0.3 - g * 0.41]]
arms = arm(
    slab(0.5, [[-0.4, "0 - drop"], [0.4, "0 - drop"], [0.54, 0], [0.44, "hx"], [-0.44, "hx"], [-0.54, 0]], 0, ZA, "arm", ALL, round=0.014),
    # site joints with their bolts, a cable along the inside, the hub's collar
    [[box(2 * w + 0.16, 0.12, 0.54, [0, f"{y} - 0.06", ZA - 0.03], "arm", NEAR, round=0.006), box(0.05, 0.18, 0.05, [f"(k % 2 == 0 ? -1 : 1) * {w + 0.045}", f"{y} - 0.09", f"{ZA} + (floor(k / 2) - 0.5) * 0.3"], "steel", NEAR, count=4)] for y, w in (("0 - drop * 0.5", 0.47),)],
    tube(0.022, [[0.12, -0.7, ZA - 0.28], [0.12, "1.2 - drop", ZA - 0.28]], [0, 0, 0], "rubber", NEAR), drum(0.6, 0.3, 0, 0, ZA - 0.38, "arm", MID, round=0.02), box(0.05, 0.05, 0.03, ["0.52 * cos(k * 45)", "0.52 * sin(k * 45) - 0.025", ZA - 0.545], "steel", NEAR, count=8, turn=[0, 0, "k * 45"]),
    # the hub: a disc with nested stars, a painted rim, bulbs round it
    drum(1.0, 0.16, 0, 0, FRONT, "enamel_cream", ALL), lathe([[0.98, -0.1], [1.06, -0.11], [1.11, -0.04], [1.11, 0.05], [1.05, 0.11], [0.99, 0.1]], [0, 0, FRONT], "pa", MID, turn=[90, 0, 0]), [slab(0.01, star(r, inner, 10), 0, FRONT + 0.086 + 0.006 * q, m, ALL if q == 0 else MID, fit=True, when="lit") for q, (m, r, inner) in enumerate(STAR)],
    bulbs(0.36, ["0.925 * cos(k * 22.5)", "0.925 * sin(k * 22.5) - 0.18", FRONT + 0.09], "bulbs_warm", MID, count=16, turn=[0, 0, "k * 22.5"]),
    # boards and bulbs down the arm and up the arm
    slab(0.06, [["0 - 0.42 - 0.056 / drop", "0.4 - drop"], ["0.42 + 0.056 / drop", "0.4 - drop"], ["0.56 - 0.126 / drop", -0.9], ["0.126 / drop - 0.56", -0.9]], 0, FRONT - 0.03, "enamel_cream", ALL), slab(0.06, [["0.09 / hx - 0.56", 0.9], ["0.56 - 0.09 / hx", 0.9], [0.46, "hx - 0.5"], [-0.46, "hx - 0.5"]], 0, FRONT - 0.03, "enamel_cream", ALL),
    bulbs(odd("drop - 1.55"), ["(k == 0 ? -1 : 1) * (0.54 - (drop + 0.6) / 2 * 0.14 / drop - 0.055)", f"0 - (drop + 0.6) / 2 - {odd('drop - 1.55')} / 2", LAST], "bulbs_warm", ALL, count=2, turn=[0, 0, "(k == 0 ? 1 : -1) * atan2(0.14, drop)"]),
    bulbs(odd("hx - 1.6"), ["(k == 0 ? -1 : 1) * 0.43", f"(hx + 0.45) / 2 - {odd('hx - 1.6')} / 2", LAST], "bulbs_warm", ALL, count=2, turn=[0, 0, "(k == 0 ? -1 : 1) * atan2(0.1, hx)"]),
    prism(0.016, chevron("w_"), [0, "0 - y", LAST], COLOURS, MID, let=dict(y="1.56 + 0.36 * k", w_=f"0.06 + 0.12 * max(1, floor(({low} - 0.165) / 0.12))"), count="floor((drop - 2.2) / 0.36) + 1", pick="k", fit=True, when="lit"),
    prism(0.016, chevron("0.3"), [0, "1.2 + 0.36 * k", LAST], COLOURS, MID, count="floor((hx - 2.3) / 0.36) + 1", pick="k + 1", fit=True, when="lit"),
    [box(0.36, f"{d}", 0.02, [0, f"{y} - ({d}) / 2", LAST], m, FAR, hide="back left right top bottom", fit=True, when="lit") for y, d, m in (("0 - drop * 0.36", "drop * 0.24", "bulbs_red"), ("0 - drop * 0.68", "drop * 0.36", "bulbs_warm"), ("hx * 0.52", "hx * 0.4", "bulbs_red"))],
    # the hexagonal weight
    slab(0.54, hexagon(0), "hx", ZA, "arm", ALL, round=0.016), slab(0.05, hexagon(-0.03), "hx", FRONT - 0.025, "enamel_cream", MID), slab(0.012, star(0.5, 0.5, 4), "hx", LAST - 0.004, "bulbs_red", MID, fit=True, when="lit"), slab(0.012, star(0.3, 0.55, 4), "hx", LAST + 0.004, "bulbs_warm", NEAR, fit=True, when="lit"),
    [bulbs(l, [x, f"hx + {round(y - l / 2, 3)}", LAST], "bulbs_blue", MID, turn=[0, 0, t]) for x, y, l, t in ((0, 0.52, 0.6, 90), (0, -0.52, 0.6, 90), (0.6, 0, 0.6, 0), (-0.6, 0, 0.6, 0))],
    # short struts to the sign, and the rods that hold its ends
    box(0.12, 0.66, 0.16, ["(k - 1) * 0.42", "hx + 0.5", ZA], "arm", MID, count=3), [rod(0.026, [[g * 0.45, "hx - 1.4", ZA], [round(g * (2.5 * C - 1.1 * SN), 3), f"up - {round(2.5 * SN + 1.1 * C, 3)}", ZA]], [0, 0, 0], "steel_brushed", MID) for g in (1, -1)],
    # the braces of the gondola
    [tube(0.042, [[g * 0.45, "3 - drop", ZA + z], [round(g * (2.7 * C - 1.77 * SN), 3), f"yb - yc + {round(2.7 * SN + 1.77 * C, 3)}", ZA + z * 2.5]], [0, 0, 0], "pa", MID) for g in (1, -1) for z in (-0.2, 0.2)], [box(0.2, 0.14, 0.5, [g * 0.46, "2.95 - drop", ZA - 0.03], "arm", NEAR, round=0.01) for g in (1, -1)],
    # lamps on the arm
    [[rod(0.018, [[g * 0.47, "0 - drop * 0.3", ZA], [g * 0.72, "0.1 - drop * 0.3", ZA]], [0, 0, 0], "graphite", NEAR), box(0.2, 0.12, 0.3, [g * 0.78, "0.06 - drop * 0.3", ZA], "graphite", NEAR, round=0.012), box(0.17, 0.01, 0.26, [g * 0.78, "0.052 - drop * 0.3", ZA], "lamp_cool", NEAR)] for g in (1, -1)])

# ------------------------------------------------------------------ the sign, which is the counterweight
LS, HS = 3.45, 1.22
bent_ = lambda u, v: (round(u * C + v * SN, 4), round(v * C - u * SN, 4))  # the right half of the sign: u outwards along it, v up from its top edge


def board(grow):
    """The outline of the bent sign, its top at nought, grown by so much."""
    right = [bent_(LS + grow, -HS - grow), bent_(LS + 0.3 + grow, -HS + 0.36 - grow * 0.4), bent_(LS + 0.3 + grow, -0.36 + grow * 0.4), bent_(LS + grow, grow)]
    return [[x, y] for x, y in [(0, round((-HS - grow) / C, 4)), *right, (0, round(grow / C, 4)), *[(-x, y) for x, y in reversed(right)]]]


STROKES = {  # how wide a letter is, and of each stroke: its middle, its bulbs, its lean. Letters are 0.84 high
    "K": (0.54, [(0, 0.42, 7, 0), (0.31, 0.6, 5, -45), (0.31, 0.24, 5, 45)]), "A": (0.56, [(0.14, 0.42, 7, -19), (0.42, 0.42, 7, 19), (0.28, 0.27, 3, 90)]), "M": (0.72, [(0, 0.42, 7, 0), (0.72, 0.42, 7, 0), (0.19, 0.56, 5, 33), (0.53, 0.56, 5, -33)]),
    "I": (0.02, [(0, 0.42, 7, 0)]), "Z": (0.56, [(0.28, 0.78, 5, 90), (0.28, 0.06, 5, 90), (0.28, 0.42, 5, -36)]), "E": (0.42, [(0, 0.42, 7, 0), (0.24, 0.78, 3, 90), (0.24, 0.42, 3, 90), (0.24, 0.06, 3, 90)])}


def letters(text, s):
    """Letters of bulbs on dark strokes, along one half of the sign: s is -1 for the left half."""
    out, gap = [], 0.3
    long = sum(STROKES[c][0] for c in text) + gap * (len(text) - 1)
    x = 0.36 if s > 0 else -0.36 - long
    for c in text:
        for a, b, many, lean in STROKES[c][1]:
            u, v, long, over_ = x + a, -HS / 2 - 0.42 + b, many * 0.12, 0.001 * (len(out) % 5)
            px, py, turn = round(u * C + s * v * SN, 4), v * C - s * u * SN, round(lean - s * BEND, 3)
            out += [box(0.2, long + 0.08, 0.012, [px, f"up + {round(py - long / 2 - 0.04, 4)}", LAST - 0.006 + over_], "enamel_night", ALL, turn=[0, 0, turn], hide="back"), bulbs(long, [px, f"up + {round(py - long / 2, 4)}", LAST + 0.006 + over_], "bulbs_blue", MID, turn=[0, 0, turn])]
        x += STROKES[c][0] + gap
    return out


rim = lambda u, v, many, lean: [bulbs(many * 0.12, [g * bent_(u, v)[0], f"up + {round(bent_(u, v)[1] - many * 0.06, 4)}", LAST], "bulbs_warm", MID, turn=[0, 0, round(g * (lean - BEND), 3)]) for g in (1, -1)]
sign = arm(slab(0.44, board(0), "up", ZA, "arm", ALL, round=0.016), slab(0.09, board(-0.03), "up", FRONT - 0.045, "enamel_cream", ALL), slab(0.03, board(0.03), "up", ZA + 0.2, "pa", NEAR), rim(LS / 2 + 0.06, -0.09, 27, 90), rim(LS / 2 + 0.17, -HS + 0.085, 25, 90), rim(LS + 0.2, -HS / 2, 3, 0), letters("KAMI", -1), letters("KAZE", 1),
           box(0.05, 0.05, 0.05, ["(k - 1) * 1.6", f"up - 0.75 - abs(k - 1) * {round(1.6 * SN / C, 3)}", ZA - 0.23], "steel", NEAR, count=3), [prism(0.03, [[-0.06, 0], [0.06, 0], [0.06, 0.8], [-0.06, 0.8]], [x, f"up - {round(1.0 + abs(x) * SN / C, 3)}", ZA - 0.23], "arm", NEAR) for x in (-1.65, -0.55, 0.55, 1.65)])

# ------------------------------------------------------------------ gondolas
SHOULDER = [(WIDE, 1.3), (0.5, ROOF)]  # the cage bends in here (z, v)
NOSE = [(0.46, 0.62), (0.46, 1.08), (0.32, 1.3)]  # the frame at its end
rib = lambda u: [[u, v, z] for z, v in [(WIDE, 0.3), *SHOULDER, *[(-z, v) for z, v in SHOULDER[::-1]], (-WIDE, 0.3)]]
side_bars = [(WIDE, round(0.42 + 0.145 * q, 3), 0.46, round(0.62 + 0.076 * q, 3)) for q in range(1, 7)] + [(0.63, 1.53, 0.39, 1.19)]
roof_bars = [(z, ROOF, round(z * 0.64, 3), 1.3) for z in (-0.3, -0.1, 0.1, 0.3)]
bar_ = lambda z, v, z1, v1: rod(0.011, [[U0, v, z], ["ul", v, z], ["ua", v1, z1]], [0, 0, 0], "metal", MID)
SEAT = [[-0.27, 0.34], [0.1, 0.27], [0.25, 0.33, 0.04], [0.37, 1.02], [0.36, 1.16], [0.29, 1.16], [0.24, 0.98], [0.13, 0.5], [-0.24, 0.47], [-0.31, 0.42]]
SIDE = [[-0.3, 0.14], [0.22, 0.14], [0.3, 0.36], [0.4, 0.92], [0.33, 0.96], [0.22, 0.68], [0.08, 0.56], [-0.24, 0.55], [-0.35, 0.46]]
PAD = [[-0.27, 0.48], [0.12, 0.5], [0.23, 0.98], [0.29, 1.12], [0.32, 1.33], [0.27, 1.37], [0.21, 1.33], [0.19, 1.14], [0.11, 0.98], [0.03, 0.62], [-0.02, 0.57], [-0.24, 0.55], [-0.29, 0.52]]  # seat, back and headrest
long_, middle = f"(ul - {U0})", f"(ul + {U0}) / 2"
pair, side = "(k % 2 == 0 ? -1 : 1)", "(k == 0 ? -1 : 1)"
seat_u, row_u = f"{U0 + 0.62} + {PITCH} * floor(k / 2)", f"{U0 + 0.62} + {PITCH} * k"
LINE = odd(f"{long_} - 0.1")
gondola = half(
    # hull, painted skirt, nose
    prism(1.48, [[U0, 0], ["ul", 0], ["ul", 0.13], [U0, 0.13]], [0, 0, 0], "metal", ALL), sheet(0.02, [["ul", 0, -WIDE], ["ul", 0, WIDE], ["ua", 0.4, 0.46], ["ua", 0.4, -0.46]], [0, 0, 0], "metal", ALL), prism(0.014, star(0.52, 0.45, 5), [f"{U0} + {long_} * (0.27 + 0.46 * k)", -0.006, 0], ["arm", "pa"], MID, count=2, pick="k", turn=[90, 0, 0]), box(long_, 0.012, 1.44, [middle, 0.131, 0], "steel_tread", NEAR, hide="bottom"),
    prism(0.05, [[U0, -0.02], ["ul", -0.02], ["ul", 0.42], [U0, 0.42]], [0, 0, f"{side} * {WIDE}"], "enamel_cream", ALL, count=2), prism(0.012, [[-0.36, 0], [0.04, 0], [0.36, 0.18], [-0.04, 0.18]], [f"{U0 + 0.4} + {PITCH} * k", 0.02, f"J * X * {WIDE + 0.031}"], ["pa", "arm"], MID, count="rows", pick="k"),
    bulbs(LINE, [middle, f"0.32 - {LINE} / 2", f"{side} * {WIDE + 0.037}"], "bulbs_white", ALL, count=2, turn=[0, "k == 0 ? 180 : 0", 90]),
    [sheet(0.03, [["ul", -0.02, g * WIDE], ["ua", 0.4, g * 0.46], ["ua", 0.62, g * 0.46], ["ul", 0.42, g * WIDE]], [0, 0, 0], "pa", ALL) for g in (1, -1)], box(0.03, 0.24, 0.94, ["ua", 0.39, 0], "pb", ALL, round=0.004), prism(0.02, [[-0.3, -0.09], [0.3, -0.09], [0, 0.1]], ["ua + 0.022", 0.51, 0], "pa", NEAR, turn=[0, 90, 0]),
    # cage: ribs at every row, bars along the inner side, the roof and the nose
    rod(0.022, rib(row_u.replace(str(U0 + 0.62), str(U0 + 0.03))), [0, 0, 0], "metal", MID, count="rows + 1"), rod(0.022, rib("ul"), [0, 0, 0], "metal", MID), rod(0.018, [["ua", v, z] for z, v in [*NOSE, *[(-z, v) for z, v in NOSE[::-1]]]], [0, 0, 0], "metal", MID),
    [bar_(-z, v, -z1, v1) for z, v, z1, v1 in side_bars], [bar_(z, v, z1, v1) for z, v, z1, v1 in roof_bars], [rod(0.011, [["ul", v, z], ["ua", v1, z1]], [0, 0, 0], "metal", MID) for z, v, z1, v1 in side_bars], rod(0.011, [["ua", "0.7 + 0.13 * k", -0.46], ["ua", "0.7 + 0.13 * k", 0.46]], [0, 0, 0], "metal", NEAR, count=4),
    [rod(0.026, [[U0, ROOF, z], ["ul", ROOF, z], ["ua", 1.3, z * 0.64]], [0, 0, 0], "metal", MID) for z in (-0.5, 0.5)], box(long_, 0.04, 0.05, [middle, 0.42, f"{side} * {WIDE}"], "metal", MID, count=2, round=0.004),
    # seats: a moulded shell with its side plates and stars, one pad from the seat to the headrest
    prism(0.47, SEAT, [seat_u, 0.13, f"{pair} * 0.27"], "seat", NEAR, count="2 * rows", round=0.005), prism(0.035, SIDE, [row_u, 0.13, "J * X * 0.53"], "seat", NEAR, count="rows"), prism(0.01, star(0.09, 0.45, 5), [f"{row_u} - 0.03", 0.46, "J * X * 0.553"], "enamel_cream", NEAR, count="rows"), prism(0.38, PAD, [seat_u, 0.13, f"{pair} * 0.27"], "plastic_black", NEAR, count="2 * rows", round=0.006),
    prism(1.04, [[-0.27, 0.16], [0.24, 0.16], [0.38, 1.12], [0.28, 1.12], [0.12, 0.5], [-0.28, 0.5]], [row_u, 0.13, 0], "seat", [1, 1], count="rows"), box(f"{PITCH} * rows", 0.7, 1.04, [f"{U0 + 0.3} + {PITCH / 2} * rows", 0.2, 0], "seat", FAR, hide="bottom"), box(long_, 0.05, 1.0, [middle, ROOF - 0.03, 0], "metal", FAR), box(0.07, 1.3, 0.07, ["k == 0 ? ul : " + middle, 0.42, "J * X * 0.7"], "metal", FAR, count=2, hide="top bottom"))
HOLD = [[0.27, 1.16, 0.13], [0.12, 1.29, 0.14], [-0.04, 1.27, 0.15], [-0.13, 1.12, 0.16], [-0.15, 0.78, 0.15], [-0.17, 0.72, 0.08]]  # one side of a shoulder bar
harness = half(part("tube", "bars", NEAR, [seat_u, 0.06, f"{pair} * 0.27"], points=[[round(0.036 * co(60 * q), 4), round(0.036 * si(60 * q), 4)] for q in range(6)], path=[*[[x, y, -z] for x, y, z in HOLD], *HOLD[::-1]], count="2 * rows"), moves="harness")
FRAME = [(WIDE + 0.03, 0.47), (WIDE + 0.03, 1.32), (0.53, ROOF + 0.02)]
grille = half([rod(0.011, [[U0 + 0.05, v, z + 0.03], ["ul - 0.02", v, z + 0.03]], [0, 0, 0], "metal", MID) for z, v, _, _ in side_bars], [rod(0.018, [[u, v, z] for z, v in FRAME], [0, 0, 0], "bars", MID) for u in (U0 + 0.06, "ul - 0.03", middle)], rod(0.018, [[U0 + 0.06, 0.47, WIDE + 0.03], ["ul - 0.03", 0.47, WIDE + 0.03]], [0, 0, 0], "bars", MID), moves="grille")
F = lambda u, v: [round(u * C - v * SN, 3), round(u * SN + v * C, 3)]
YOKE = "0 - drop - 1.95"
yoke = arm(slab(1.62, [[-F(U0, 0)[0], F(U0, -0.03)[1]], [0, -0.03], [F(U0, 0)[0], F(U0, -0.03)[1]], [F(U0, ROOF)[0] + 0.02, 1.92], [-F(U0, ROOF)[0] - 0.02, 1.92]], YOKE, ZA, "pa", ALL, round=0.016), slab(0.012, [[0, 0.3], [0.2, 0.85], [0, 1.4], [-0.2, 0.85]], YOKE, ZA + 0.817, "pb", MID), slab(0.012, star(0.13, 0.45, 5), "0 - drop - 1.1", ZA + 0.828, "enamel_cream", NEAR),
           box(1.24, 0.14, 1.2, [0, "0 - drop - 0.12", ZA], "arm", MID, round=0.012), box(0.06, 0.05, 0.06, ["(k % 2 == 0 ? -1 : 1) * 0.54", "0.02 - drop", f"{ZA} + (floor(k / 2) - 1) * 0.42"], "steel", NEAR, count=6), [prism(0.04, [[0, 0], [0.18, 0], [0, 0.5]], [g * 0.39, "0.02 - drop", ZA + z], "arm", NEAR, turn=[0, 0 if g > 0 else 180, 0]) for g in (1, -1) for z in (-0.16, 0.16)])

# ------------------------------------------------------------------ the base: trailer, wells, deck, fence, steps
zf, IN, WELL = "(dd / 2)", 0.62, 2.55
WAY_IN, WAY_OUT = "(0 - wd * 0.33)", "(wd * 0.19)"
SIDES_ = ("front", "back", "left", "right", "top", "bottom")


def straight(face, x0, z0, x1, z1, bays):
    """One straight of the deck's edge, its outside at `face`: fence, posts with lit boxes, skirt with stripes, a row of bulbs, jacks on pads."""
    level = face in ("front", "back")
    L = dict(b0=x0 if level else z0, b1=x1 if level else z1, bay=f"(b1 - b0) / ({bays})")
    fixed, way = z0 if level else x0, 1 if face in ("front", "right") else -1
    at = lambda p, y, off: [p, y, f"{fixed} + {round(way * off, 4)}"] if level else [f"{fixed} + {round(way * off, 4)}", y, p]
    size = lambda long, tall, thick: (long, tall, thick) if level else (thick, tall, long)
    point = lambda p, y: [p, y, 0] if level else [0, y, p]
    post, mid_, posts = "b0 + bay * i", "b0 + bay * (i + 0.5)", f"({bays}) + 1"
    shown = [s for s in SIDES_ if s != face]
    comb = [point(f"bay * {round((q // 2 + 1) / 13, 4)}", 1.02 if (q // 2 + q) % 2 else 0.12) for q in range(24)]  # twelve upright bars, bent from one rod
    rails = [rod(0.009, comb, at(post, "dk", -0.06), "metal", NEAR, let=L, count=bays), *[rod(0.02, [point("b0", y), point("b1", y)], at(0, "dk", -0.06), "metal", MID, let=L) for y in (0.12, 1.02)], rod(0.02, [point("b0", 1.12), point("b1", 1.12)], at(0, "dk", -0.06), "bars", ALL, let=L), box(0.06, 1.14, 0.06, at(post, "dk", -0.06), "metal", MID, let=L, count=posts, hide="bottom"),
             rod(0.03, [point("b0", 0.57), point("b1", 0.57)], at(0, "dk", -0.06), "metal", [1, 1], let=L), *([box(*size(0.2, 0.66, 0.13), at(post, "dk + 0.36", 0.03), "pa", MID, let=L, count=posts, round=0.012)] if face != "back" else [])]
    return [[on_fence(p) for p in rails], [{**box(*size(0.12, 0.6, 0.012), at(post, "dk + 0.38", 0.101), "bulbs_red", MID, let=L, count=posts, fit=True, grain="y", hide=shown), "when": "fence && lit"}] if face != "back" else [],
            box(*size("bay - 0.05", 0.5, 0.04), at(mid_, 0.13, -0.03), "enamel_cream", MID, let=L, count=bays), *[box(*size("b1 - b0 - 0.04", 0.07, 0.012), at("(b0 + b1) / 2", y, -0.003), m, MID, let=L) for y, m in ((0.2, "pa"), (0.32, "arm"), (0.44, "pa"))], box(*size("b1 - b0", 0.5, 0.04), at("(b0 + b1) / 2", 0.13, -0.03), "enamel_cream", FAR, let=L),
            box(*size("b1 - b0", 0.12, 0.05), at("(b0 + b1) / 2", "dk - 0.13", 0), "metal", MID, let=L), {**box(*size("bay - 0.06", 0.12, 0.012), at(mid_, "dk - 0.13", 0.032), "bulbs_warm", ALL, let=L, count=bays, fit=True, grain="x" if level else "z", hide=shown), "when": "lit"},
            prism(0.14, [[-0.14, 0], [0.14, 0], [0.14, 0.03], [0.045, 0.07], [0.045, "dk - 0.14"], [-0.045, "dk - 0.14"], [-0.045, 0.07], [-0.14, 0.03]], at(post, 0, -0.14), "graphite", NEAR, let=L, count=posts)]


def steps(x):
    """Five risers up to the deck, stringers, two rails at each hand."""
    tread = f"{zf} + 1.15 - 0.285 * i"
    return [box(1.36, 0.04, 0.3, [x, "dk * (i + 1) / 5 - 0.04", f"{tread} - 0.02"], "steel_tread", MID, count=4), box(1.36, 0.03, 0.03, [x, "dk * (i + 1) / 5 - 0.034", f"{tread} + 0.135"], "bars", NEAR, count=4), box(1.44, "dk - 0.2", 0.04, [x, 0.1, f"{zf} - 0.05"], "graphite", MID), box(1.5, 0.12, 0.05, [x, "dk - 0.13", zf], "metal", MID),
            [[prism(0.05, [[0, 0], [1.24, 0], [1.24, 0.08], [0.1, "dk"], [0, "dk"]], [f"{x} + {g * 0.72}", 0, f"{zf} + 0.03"], "pa", ALL, turn=[0, -90, 0]), tube(0.02, [[0, "dk", -0.05], [0, "dk + 1.0", -0.05], [0, "dk + 1.0", 0.12], [0, 0.98, 1.16], [0, 0.03, 1.2]], [f"{x} + {g * 0.72}", 0, zf], "metal", MID, bend=0.08), rod(0.014, [[0, "dk + 0.5", -0.05], [0, "dk + 0.5", 0.1], [0, 0.5, 1.17]], [f"{x} + {g * 0.72}", 0, zf], "metal", NEAR)] for g in (-1, 1)]]


PLATE = {"E": (0.54, [[[0.54, 1], [0, 1], [0, 0], [0.54, 0]], [[0, 0.5], [0.44, 0.5]]]), "N": (0.62, [[[0, 0], [0, 1], [0.62, 0], [0.62, 1]]]), "T": (0.6, [[[0, 1], [0.6, 1]], [[0.3, 1], [0.3, 0]]]), "R": (0.58, [[[0, 0], [0, 1], [0.44, 1], [0.58, 0.86], [0.58, 0.64], [0.44, 0.5], [0, 0.5]], [[0.3, 0.5], [0.6, 0]]]), "X": (0.6, [[[0, 0], [0.6, 1]], [[0, 1], [0.6, 0]]]), "I": (0, [[[0, 0], [0, 1]]])}  # letters of the plates, one high


def plate(text, leaf, at, cap=0.12):
    """A word on the plate of one leaf of the gates."""
    out, x = [], -(sum(PLATE[c][0] for c in text) + 0.3 * (len(text) - 1)) / 2
    for c in text:
        out += [{**rod(0.0075, [[round((x + a) * cap, 4), round(b * cap, 4), 0] for a, b in line], at, "enamel_cream", NEAR), "count": 4, "moves": "gate", "when": f"fence && i == {leaf}"} for line in PLATE[c][1]]
        x += PLATE[c][0] + 0.3
    return out


def gates():
    """Two leaves at the head of each stair, hinged at the posts; they open towards the deck. A plate on each pair says which way."""
    hung, way = "(i < 2 ? {0} : {1}) + (i % 2 == 0 ? -0.68 : 0.68)".format(WAY_IN, WAY_OUT), "(i % 2 == 0 ? 1 : -1)"
    leaf = [[0.03, 0.14], [0.64, 0.14], [0.64, 1.0], [0.03, 1.0], [0.03, 0.14]]
    comb = [[0.03 + 0.1 * (q // 2 + 1), 1.0 if (q // 2 + q) % 2 else 0.14] for q in range(10)]
    return [{**q, "count": 4, "moves": "gate", "when": "fence"} for q in (*[rod(r, [[f"{way} * {round(x, 3)}", y, 0] for x, y in line], [hung, "dk", f"{zf} - 0.07"], "bars" if r > 0.01 else "metal", lv) for r, line, lv in ((0.018, leaf, MID), (0.008, comb, NEAR))], box(0.4, 0.26, 0.02, [f"{hung} + {way} * 0.33", "dk + 0.46", f"{zf} - 0.045"], "pa", MID, round=0.004))] + [q for text, leaf in (("ENTER", 1), ("EXIT", 3)) for q in plate(text, leaf, [f"{hung} + {way} * 0.33", "dk + 0.53", f"{zf} - 0.032"])]


def pole(x, z, yaw):
    """A mast with two floodlights that look down at the ride."""
    c, s = co(yaw), si(yaw)
    return [cyl(0.055, 4.6, [x, "dk", z], "metal", MID, top=0.04), box(0.26, 0.02, 0.26, [x, "dk", z], "steel", NEAR), box(0.7, 0.05, 0.05, [x, "dk + 4.55", z], "metal", MID, turn=[0, yaw, 0]),
            [[box(0.32, 0.24, 0.12, [f"{x} + {round(q * 0.24 * c, 4)}", "dk + 4.62", f"{z} + {round(-q * 0.24 * s, 4)}"], "graphite", MID, turn=[32, yaw, 0], round=0.012), box(0.28, 0.2, 0.01, [f"{x} + {round(q * 0.24 * c + 0.056 * s, 4)}", "dk + 4.606", f"{z} + {round(-q * 0.24 * s + 0.056 * c, 4)}"], "lamp_cool", NEAR, turn=[32, yaw, 0])] for q in (-1, 1)]]


beam = lambda x0, x1, z: [box(f"({x1}) - ({x0})", tall, wide, [f"(({x0}) + ({x1})) / 2", y, z], "graphite", MID) for tall, wide, y in ((0.03, 0.2, 0.36), (0.03, 0.2, 0.66), (0.27, 0.025, 0.39))]
wheel = lambda x, z: [lathe([[0.25, -0.13], [0.42, -0.13], [0.45, -0.09], [0.45, 0.09], [0.42, 0.13], [0.25, 0.13]], [x, 0.45, z], "rubber", MID, turn=[90, 0, 0]), lathe([[0.26, -0.1], [0.26, 0.11], [0.22, 0.05], [0.12, 0.04], [0.1, 0.13], [0, 0.13]], [x, 0.45, z], "lacquer_white", NEAR, turn=[90 if z > 0 else -90, 0, 0])]
base = still(
    # wells under the gondolas with their walls, the spine of the trailer between them, cross beams
    box("2 * xh", 0.04, 2 * WELL, [0, 0.05, 0], "steel_tread", MID, round=0.004), box("2 * xh", "dk - 0.1", 2 * IN, [0, 0.09, 0], "galvanised", ALL, hide="bottom"), box("2 * xh", 0.03, 2 * IN + 0.02, [0, "dk - 0.03", 0], "steel_tread", NEAR), [box("2 * xh", "dk - 0.1", 0.04, [0, 0.05, g * WELL], "galvanised", MID) for g in (-1, 1)], [box(0.04, "dk - 0.1", WELL - IN, [f"{g} * xh", 0.05, q * (WELL + IN) / 2], "galvanised", MID) for g in (-1, 1) for q in (-1, 1)],
    box(0.1, 0.012, 1.86, ["(floor(i / 2) - 0.5) * xh", 0.092, f"(i % 2 == 0 ? -1 : 1) * {(WELL + IN) / 2}"], "safety_yellow", NEAR, count=4, hide="bottom"),
    [beam("0 - wd / 2 - 0.9", "0 - xh", g * 0.5) for g in (-1, 1)], [beam("xh", "wd / 2 + 0.75", g * 0.5) for g in (-1, 1)],
    # its wheels and lamps at one end, its coupling and legs at the other
    [wheel("0 - wd / 2 - 0.5", g * z) for g in (-1, 1) for z in (0.82, 1.12)], drum(0.07, 2.0, "0 - wd / 2 - 0.5", 0.45, 0, "graphite", NEAR), [lathe([[0.49, -0.33], [0.505, -0.33], [0.505, 0.33], [0.49, 0.33]], ["0 - wd / 2 - 0.5", 0.45, g * 0.97], "graphite", NEAR, sweep=160, turn=[90, 0, 10]) for g in (-1, 1)],
    box(0.08, 0.16, 2.5, ["0 - wd / 2 - 0.88", 0.2, 0], "bars", MID, round=0.01), box(0.05, 0.3, 0.06, ["0 - wd / 2 - 0.88", 0.3, "(i == 0 ? -1 : 1) * 0.5"], "graphite", NEAR, count=2), [[box(0.03, 0.1, 0.24, ["0 - wd / 2 - 0.93", 0.23, g * 1.05], "lens_red", NEAR), box(0.03, 0.1, 0.1, ["0 - wd / 2 - 0.93", 0.23, g * 0.86], "lens_amber", NEAR)] for g in (-1, 1)],
    prism(0.9, [[0, 0], [0.84, 0.2], [0.84, 0.32], [0, 0.32]], ["wd / 2 + 0.06", 0.36, 0], "graphite", MID), cyl(0.05, 0.14, ["wd / 2 + 0.7", 0.42, 0], "steel", NEAR), [[box(0.12, 0.5, 0.12, ["wd / 2 + 0.3", 0.04, g * 0.62], "graphite", MID), box(0.32, 0.04, 0.32, ["wd / 2 + 0.3", 0, g * 0.62], "steel", NEAR)] for g in (-1, 1)],
    # deck: plates in front, behind and at both ends, a yellow line along the wells
    [box("wd", 0.06, f"{zf} - {WELL}", [0, "dk - 0.06", f"{g} * ({zf} + {WELL}) / 2"], "steel_tread", ALL) for g in (-1, 1)], [box("wd / 2 - xh", 0.06, 2 * WELL, [f"{g} * (wd / 2 + xh) / 2", "dk - 0.06", 0], "steel_tread", ALL, hide="front back") for g in (-1, 1)], [box("2 * xh", 0.004, 0.1, [0, "dk", g * (WELL + 0.09)], "safety_yellow", NEAR, hide="bottom") for g in (-1, 1)], box("wd - 0.3", "dk - 0.2", f"{zf} * 2 - 0.4", [0, 0.1, 0], "graphite", FAR, hide="bottom top"),
    # blocks to step on where the gondolas' ends stand higher
    [[box("xb - 1.75", 0.22, 0.62, [f"{g} * (xb + 1.75) / 2", "dk", q * (WELL + 0.5)], "galvanised", MID, round=0.006), box("xb - 1.79", 0.012, 0.58, [f"{g} * (xb + 1.75) / 2", "dk + 0.22", q * (WELL + 0.5)], "steel_tread", NEAR, hide="bottom"), box("xb - 1.75", 0.025, 0.03, [f"{g} * (xb + 1.75) / 2", "dk + 0.2", q * (WELL + 0.82)], "safety_yellow", NEAR)] for g in (-1, 1) for q in (-1, 1)],
    # control gear on the spine
    box(0.9, 0.52, 0.8, [-2.2, "dk", 0], "machine_grey", MID, round=0.012), box(0.7, 0.3, 0.02, [-2.2, "dk + 0.12", 0.41], "graphite", NEAR), prism(0.02, [[-0.11, -0.09], [0.11, -0.09], [0, 0.1]], [-2.42, "dk + 0.26", 0.428], "safety_yellow", NEAR), box(0.6, 0.62, 0.9, ["xh - 0.45", "dk", 0], "machine_grey", MID, round=0.012),
    straight("front", "0 - wd / 2", zf, f"{WAY_IN} - 0.75", zf, "1"), straight("front", f"{WAY_IN} + 0.75", zf, f"{WAY_OUT} - 0.75", zf, "nf"), straight("front", f"{WAY_OUT} + 0.75", zf, "wd / 2", zf, "nc"), straight("back", "0 - wd / 2", f"0 - {zf}", "wd / 2", f"0 - {zf}", "nx"), straight("left", "0 - wd / 2", f"0 - {zf}", "0 - wd / 2", zf, "nz"), straight("right", "wd / 2", f"0 - {zf}", "wd / 2", zf, "nz"),
    steps(WAY_IN), steps(WAY_OUT), gates(), [pole(*q) for q in (("0 - wd / 2 + 0.24", f"{zf} - 0.3", 135), ("wd / 2 - 0.24", f"{zf} - 0.3", 225), ("0 - wd / 2 + 0.24", f"0.3 - {zf}", 45), ("wd / 2 - 0.24", f"0.3 - {zf}", -45))])


def booth(x, z, W=1.5, D=1.5, H=2.25):
    """The operator's cabin at the corner of the deck: glass on three sides, a bowed roof, the door behind."""
    walls = lambda tall, y, m, lv=MID, t=0.04: [box(W - 0.14, tall, t, [x, y, f"{z} + (i == 0 ? -1 : 1) * {D / 2 - 0.035}"], m, lv, count=2, hide="left right"), box(t, tall, D - 0.14, [f"{x} - {W / 2 - 0.035}", y, z], m, lv, hide="front back")]
    return [box(W + 0.1, 0.06, D + 0.1, [x, 0, z], "graphite", MID, round=0.01), box(0.07, H, 0.07, [f"{x} + (i % 2 == 0 ? -1 : 1) * {W / 2 - 0.035}", 0.06, f"{z} + (i < 2 ? -1 : 1) * {D / 2 - 0.035}"], "metal", MID, count=4, round=0.01), walls(0.95, 0.06, "arm"), walls(0.1, 0.5, "pb", NEAR, 0.05), walls(0.96, 1.03, "glass", MID, 0.012), walls(0.05, 1.0, "metal", NEAR, 0.06), walls(0.3, 2.0, "arm"),
            box(0.04, H - 0.1, 0.78, [f"{x} + {W / 2 - 0.03}", 0.08, f"{z} + 0.2"], "metal", MID, round=0.006), box(0.012, 0.8, 0.5, [f"{x} + {W / 2 - 0.004}", 1.2, f"{z} + 0.2"], "glass_smoke", NEAR), box(0.05, 0.14, 0.03, [f"{x} + {W / 2}", 1.02, f"{z} - 0.1"], "steel_brushed", NEAR), box(0.04, H, D - 0.92, [f"{x} + {W / 2 - 0.035}", 0.06, f"{z} - {D / 2 - 0.36}"], "arm", MID, hide="front back"),
            prism(D + 0.3, [[-W / 2 - 0.15, 0], [W / 2 + 0.15, 0], [W / 2 + 0.15, 0.14, 0, 0.16], [-W / 2 - 0.15, 0.14]], [x, H + 0.06, z], "pa", ALL, round=0.01), [bulbs(1.56, [x, H + 0.13 - 0.78, f"{z} + {g * (D / 2 + 0.161)}"], "bulbs_warm", MID, turn=[0, 0 if g > 0 else 180, 90]) for g in (1, -1)],
            # inside: a slanting desk with buttons and two levers, a stool
            prism(1.2, [[-0.2, 0], [0.24, 0], [0.24, 0.72], [-0.2, 0.86]], [f"{x} - 0.42", 0.06, z], "graphite", NEAR), cyl(0.026, 0.03, [f"{x} - 0.36", 0.84, f"{z} - 0.4 + 0.18 * i"], ["signal_green", "signal_amber", "signal_red", "bulb_sky"], NEAR, count=4, pick="i"), box(0.03, 0.2, 0.03, [f"{x} - 0.5", 0.88, f"{z} + 0.42 + 0.1 * i"], "pa", NEAR, count=2, turn=[0, 0, 12]), cyl(0.18, 0.07, [f"{x} + 0.2", 0.6, z], "plastic_black", NEAR, round=0.02), cyl(0.03, 0.54, [f"{x} + 0.2", 0.06, z], "steel", NEAR), box(W, H, D, [x, 0.05, z], "arm", FAR, hide="bottom top")]


cabin = still(booth("(wd / 2 - 1.4)", f"({zf} - 0.97)"), y="dk")

# ------------------------------------------------------------------ the swing
# A slow turn and three beats on it, one button for all: 42 degrees one way, 117 the other, then over the top, faster below than above, and back to rest.
ROUND, WAY = 52, "(i == 0 ? 1 : -1)"
about = dict(kind="hinge", axis=[0, 0, 1], at=[0, "yc", 0], each=2)
moving = [dict(id="run", name=two("Girar", "Ride"), **about, open=f"{WAY} * 1440", seconds=ROUND, loop=True)]
for q, (many, wide) in enumerate(((1, -350), (4, 49), (3, 40)), 1):
    moving.append(dict(id=f"beat{q}", name=two(f"Balanço {q}", f"Swing {q}"), **about, open=f"{WAY} * {wide}", seconds=round(ROUND / many, 4), loop=True, sway=True, on="run" if q == 1 else f"beat{q - 1}", **{"with": "run"}))
FACING = "((i * 4 / n) % 2 < 1 ? 1 : -1) * (i < n / 2 ? 1 : -1)"  # 1 where a half points to +x, as X is
hinge_at = lambda u, v: [f"{FACING} * ({add(times(C, u), times(-SN, v))})", add("yb", times(SN, u), times(C, v))]
own_u = f"({U0 + 0.62} + {PITCH} * floor((i % (2 * rows)) / 2))"
moving += [dict(id="gate", name=two("Portões", "Gates"), kind="hinge", axis=[0, 1, 0], each=4, at=[f"(i < 2 ? {WAY_IN} : {WAY_OUT}) + (i % 2 == 0 ? -0.68 : 0.68)", 0, f"dd / 2 - 0.07 + {SHIFT}"], open="(i % 2 == 0 ? 1 : -1) * 92", seconds=1.2, when="fence"),
           dict(id="harness", name=two("Travas de ombro", "Shoulder bars"), kind="hinge", axis=[0, 0, 1], each="4 * rows", at=[*hinge_at(f"{U0 + 0.91} + {PITCH} * (i % rows)", 1.21), 0], open=f"{FACING} * -52", seconds=1.6, on=ARM),
           dict(id="grille", name=two("Grades da gôndola", "Cage doors"), kind="hinge", axis=[f"{FACING} * {C}", SN, 0], each=4, at=[*hinge_at(U0, ROOF + 0.02), f"(i < 2 ? 1 : -1) * {ZA + 0.53} + {SHIFT}"], open="(i % 2 == 0 ? -1 : 1) * 100", seconds=2.4, on=ARM)]

kamikaze = recipe("kamikaze", "Kamikaze (two pendulums)", M + "kamikaze de dois braços: 32 lugares em duas gôndolas de 16 (24 a 40 aqui), cerca de 17 m de altura parado e 20 m com a gôndola no alto, eixo a 10 m, até 14 voltas por minuto, estrado a 80 cm do chão sobre uma carreta; medidas tiradas de fotografias, com pessoas e grades por escala",
    ["w", "h", "d"],
    [length("w", "Comprimento do estrado", "Length of the deck", 17, 16, 21, "x"), length("d", "Profundidade com a escada", "Depth with its steps", 12.4, 11.8, 15, "z"), length("h", "Altura parado", "Height at rest", 17, 14.5, 19, "y"), count("rows", "Fileiras em cada metade da gôndola", "Rows in each half of a gondola", 4, 3, 5),
     PAINT("metal", "Torre e gaiolas", "Tower and cages", "lacquer_white"), PAINT("arm", "Braços", "Arms", "enamel_blue"), PAINT("pa", "Pintura, primeira cor", "Paint, first colour", "enamel_red"), PAINT("pb", "Pintura, segunda cor", "Paint, second colour", "enamel_yellow"), stuff("seat", "Assentos", "Seats", "enamel_turquoise", "paint plastic"), stuff("bars", "Travas e corrimãos", "Shoulder bars and rails", "safety_yellow", "paint plastic metal"), switch("lit", "Lâmpadas", "Bulbs", True), switch("fence", "Grade em volta", "Fence round it", True)],
    [base, cabin, tower, arms, sign, gondola, harness, grille, yoke],
    dict(dk="0.8", wd="w - 1.92", dd="d - 1.3", ul=f"{U0} + {PITCH} * rows + 0.3", ua="ul + 0.6", rg="(h - 0.4) / 1.72", rs=f"max(rg, sqrt(pow(ul * {C}, 2) + pow(rg - ul * {SN}, 2)))", yc="rs + 0.36", yb="yc - rg", up="h - yc", hx=f"up - {round(HS / C + 0.36 + 0.62, 3)}", drop="rg - 1.95", tall="yc - 0.3 - dk", ts="0.28 / tall", slope="atan2(0.28, tall)", xh="ua + 0.1", xb="min(xh, wd / 2 - 2)",
         nf="max(2, round((wd * 0.52 - 1.5) / 2.1))", nc="max(1, round((wd * 0.31 - 0.75) / 2.1))", nx="round(wd / 2.1)", nz="round(dd / 2.1)"),
    over=0.16, loose=True, clear=dict(left="max(0, rs - w / 2)", right="max(0, rs - w / 2)", front=2), moving=moving,
    lights=[dict(moves=ARM, at=[0, "yc - drop * 0.5", f"(i == 0 ? 1 : -1) * {ZA + 1.5} + {SHIFT}"], count=2, lumens=1100, kelvin=2800, when="lit"), dict(moves=ARM, at=[0, "h - 0.6", f"(i == 0 ? 1 : -1) * {ZA + 1.4} + {SHIFT}"], count=2, lumens=500, kelvin=3200, when="lit"),
            dict(at=["(i % 2 == 0 ? -1 : 1) * (wd / 2 - 0.5)", "dk + 4.4", f"(i < 2 ? -1 : 1) * (dd / 2 - 0.6) + {SHIFT}"], count=4, lumens=5200, kelvin=4300, when="lit"), dict(at=["(i == 0 ? -1 : 1) * wd * 0.25", 1.3, f"dd / 2 + 1.0 + {SHIFT}"], count=2, lumens=900, kelvin=2700, when="lit")],
    anchors=[anchor("ride", "sit", [f"{FACING} * {own_u} * {C}", f"yb + 0.62 + {SN} * {own_u}", f"(i < n / 2 ? 1 : -1) * {ZA} + (i % 2 == 0 ? -0.27 : 0.27) + {SHIFT}"], f"{FACING} * -90", count="8 * rows"), anchor("way_in", "stand", [WAY_IN, "dk", f"dd / 2 - 0.6 + {SHIFT}"], 180), anchor("operator", "hand", ["wd / 2 - 1.5", "dk + 1.0", f"dd / 2 - 1.0 + {SHIFT}"], 270)],
    facts=[fact("seats", "Lugares", "Seats", "8 * rows"), fact("top", "Altura com a gôndola no alto", "Height with a gondola at the top", "yc + rs", "m"), fact("across", "Largura do giro", "Width of the swing", "2 * rs", "m")])

if __name__ == "__main__":
    save(kamikaze)
