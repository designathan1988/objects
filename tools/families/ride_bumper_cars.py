"""city.rides, the bumper cars ("bate-bate"): a steel floor under a mesh, a walk round it, a waved front board, and dodgems that each go their own way.
Made from photographs of travelling dodgem tracks. Usage: python tools/families/ride_bumper_cars.py
The ways are in ride_bumper_cars_ways.json: closed curves for a floor of 20 x 12 m that cross themselves and one another, and how many cars follow each other on
one at even steps. They were looked for so that the cars pass every crossing in turn and never touch, on floors of every proportion the recipe allows. A car is drawn with its nose along +x; a side of the building along x with z outwards."""
import json
import math
import os

from lib import *
from parts import on
from ride_chair_swing import R4, bulbs, co, leaning, oval, rails, rod, scaled, si
from ride_letters import plate

PAINT = lambda id, pt, en, d, when=None: stuff(id, pt, en, d, "paint metal", when)
TARP = lambda id, pt, en, d: stuff(id, pt, en, d, "tarp")
TRACKS = json.load(open(os.path.join(HERE, "ride_bumper_cars_ways.json")))
WAYS, PER = TRACKS["ways"], TRACKS["per"]
MOST = PER * len(WAYS)
FL, WK, MESH = 0.3, 0.42, 2.9  # top of the floor, of the walk, and the mesh the rods touch
WALK, EAVE = 1.5, 3.12  # width of the walk; the soffit's lower edge
OUT, UP = 0.75, 0.9  # how far the soffit leans out, and its rise
SLOPE = R4(math.hypot(OUT, UP))
BAND = R4(EAVE + UP)
BASE = R4(BAND + 0.37)  # foot of the front board


# ------------------------------------------------------------------ the cars
def told(values, first=0, i="i"):
    """The i-th of some values, as a formula that halves the list until one is left."""
    half = len(values) // 2
    return str(values[0]) if len(values) == 1 else f"({i} < {first + half} ? {told(values[:half], first, i)} : {told(values[half:], first + half, i)})"


def walked(way, ratio, late):
    """A way on a floor whose depth has grown `ratio` times as much as its width: how long it is, and where and how each of its cars starts, `late` of a gap on."""
    points = [(x, z * ratio) for x, z in way]
    points.append(points[0])
    far = [0.0]
    for p, q in zip(points, points[1:]):
        far.append(far[-1] + math.dist(p, q))

    def at(s):
        s %= far[-1]
        k = max(q for q in range(len(way)) if far[q] <= s)
        t = (s - far[k]) / (far[k + 1] - far[k])
        return [points[k][j] + (points[k + 1][j] - points[k][j]) * t for j in (0, 1)]
    out = []
    for slot in range(PER):
        s = far[-1] * (slot + late) / PER
        a, b, here = at(s - 0.4), at(s + 0.4), at(s)
        out.append((*here, b[0] - a[0], b[1] - a[1]))
    return far[-1], out


# What a way is worth at six proportions of the floor; between them a curve is laid through those six.
RATIOS = (0.58, 0.7, 0.87, 1.05, 1.28, 1.58)
KNOWN = [[walked(w, r, c / len(WAYS)) for r in RATIOS] for c, w in enumerate(WAYS)]
NODES = {f"q{k}_": " * ".join(f"(ro_ - {b}) / {R4(a - b)}" for b in RATIOS if b != a) for k, a in enumerate(RATIOS)}
through_ = lambda values: " + ".join(f"{R4(v)} * q{k}_" for k, v in enumerate(values))
# car i goes on way i % ways, in place floor(i / ways)
WHO = [(i % len(WAYS), i // len(WAYS)) for i in range(MOST)]
LONG = {f"lw{c}_": f"sx_ * ({through_([k[0] for k in KNOWN[c]])})" for c in range(len(WAYS))}
STAND = {}
for i_, (c_, slot_) in enumerate(WHO):
    for name_, j_ in (("cx", 0), ("cz", 1), ("ux", 2), ("uz", 3)):
        STAND[f"{name_}{i_}_"] = f"sx_ * ({through_([k[1][slot_][j_] for k in KNOWN[c_]])})"
    STAND[f"hd{i_}_"] = f"atan2(0 - uz{i_}_, ux{i_}_)"
name = lambda q: told([f"{q}{i}_" for i in range(MOST)])
CAR = dict(x0=name("cx"), z0=name("cz"), hd=name("hd"), ch="cos(hd)", sh="sin(hd)")
BODY = ["enamel_red", "enamel_blue", "enamel_yellow", "enamel_green", "enamel_orange", "enamel_purple", "enamel_turquoise", "enamel_pink"]
SECOND = ["enamel_yellow", "enamel_orange", "enamel_red", "enamel_yellow", "enamel_blue", "enamel_turquoise", "paint_ivory", "enamel_night"]


def car(*parts):
    """What every car has. A part turned by 90 about y looks along the car."""
    out = []
    for p in flat_list(list(parts)):
        (x, y, z), (tx, ty, _) = p["at"], p.get("turn", [0, 0, 0])
        px = "x0" + (f" + {x} * ch" if x != 0 else "") + (f" + {z} * sh" if z != 0 else "")
        pz = "z0" + (f" - {x} * sh" if x != 0 else "") + (f" + {z} * ch" if z != 0 else "")
        out.append({**p, "at": [px, R4(y + FL + 0.02) if not isinstance(y, str) else f"{y} + {FL + 0.02}", pz], "turn": [tx, f"hd + {ty}" if ty != 0 else "hd", 0], "let": lets(**CAR), "count": "nc", "moves": "cars"})
    return out


def rounded(a, b, n=20, power=3.2):
    """A long rounded shape seen from above, half a by half b."""
    out = []
    for q in range(n):
        c, s = math.cos(2 * math.pi * (q + 0.5) / n), math.sin(2 * math.pi * (q + 0.5) / n)
        out.append([R4(math.copysign(abs(c) ** (2 / power) * a, c)), R4(math.copysign(abs(s) ** (2 / power) * b, s))])
    return out


flat_ = lambda outline, y, tall, m, lv=MID, **k: prism(tall, outline, [0, R4(y + tall / 2), 0], m, lv, turn=[-90, 0, 0], **k)
side = lambda thick, points, m, lv=NEAR, z=0, **k: prism(thick, points, [0, 0, z], m, lv, **k)
HOOD = [[0.0, 0.3], [0.774, 0.29], [0.819, 0.36], [0.801, 0.46], [0.72, 0.565], [0.468, 0.69], [0.234, 0.765], [0.09, 0.73], [0.027, 0.56]]
TAIL = [[-0.81, 0.32], [-0.738, 0.29], [-0.45, 0.29], [-0.45, 0.5], [-0.522, 0.8], [-0.594, 0.92], [-0.738, 0.9], [-0.801, 0.76], [-0.828, 0.52]]
SILL = [[-0.54, 0.31], [0.225, 0.31], [0.225, 0.68], [0.108, 0.62], [0.0, 0.55], [-0.324, 0.54], [-0.45, 0.64], [-0.54, 0.82]]
FLASH = [[-0.765, 0.5], [-0.558, 0.4], [-0.45, 0.36], [0.018, 0.33], [0.36, 0.38], [0.702, 0.49], [0.36, 0.46], [0.018, 0.41], [-0.45, 0.425], [-0.558, 0.5]]
ROD = MESH - FL - 0.05
cars = car(
    flat_(rounded(0.98, 0.6), 0.07, 0.19, "rubber", MID, round=0.06), flat_(rounded(0.9, 0.52, 14), 0.2, 0.12, "graphite", NEAR),
    side(0.95, HOOD, BODY, MID, round=0.13, pick="i"), side(0.95, TAIL, BODY, MID, round=0.12, pick="i"), *[side(0.11, SILL, BODY, MID, z, round=0.03, pick="i") for z in (0.4, -0.4)], side(0.965, FLASH, SECOND, NEAR, pick="i"),
    side(0.5, [[0.797, 0.49], [0.72, 0.585], [0.468, 0.71], [0.243, 0.785], [0.234, 0.74], [0.468, 0.66], [0.7, 0.54]], SECOND, NEAR, pick="i"),
    side(0.78, [[-0.5, 0.27], [0.1, 0.27], [0.1, 0.43], [-0.5, 0.43]], "graphite"), side(0.74, [[-0.5, 0.4], [-0.1, 0.4], [-0.05, 0.47], [-0.12, 0.53], [-0.42, 0.5], [-0.5, 0.55]], "leather_black", MID, round=0.02),
    *[side(0.35, [[-0.46, 0.46], [-0.34, 0.5], [-0.44, 0.74], [-0.5, 1.02], [-0.56, 1.06], [-0.61, 1.01], [-0.58, 0.72]], "leather_black", NEAR, z, round=0.045) for z in (0.2, -0.2)],
    side(0.78, [[0.0, 0.56], [0.3, 0.56], [0.3, 0.775], [0.14, 0.8], [0.02, 0.7]], "leather_black", NEAR, round=0.03), rod(0.02, [[R4(-0.06 + 0.055 * co(q * 45)), R4(0.8 + 0.13 * co(q * 45)), R4(0.15 * si(q * 45))] for q in range(8)] + [[-0.005, 0.93, 0]], "graphite", lv=NEAR), rod(0.02, [[-0.06, 0.8, 0], [0.12, 0.7, 0]], "steel", lv=NEAR), box(0.03, 0.035, 0.28, [-0.06, 0.785, 0], "steel", NEAR),
    *[prism(0.05, scaled(oval(10), 0.13, 0.062), [0.79, 0.46, z], "lamp_cool", NEAR, turn=[0, 90, 0]) for z in (0.27, -0.27)], prism(0.04, [[-0.4, -0.05], [0.4, -0.05], [0.36, 0.05], [-0.36, 0.05]], [-0.81, 0.62, 0], "led_red", NEAR, turn=[0, 90, 0]), prism(0.04, [[-0.16, -0.05], [0.16, -0.05], [0.13, 0.05], [-0.13, 0.05]], [0.8, 0.385, 0], "graphite", NEAR, turn=[0, 90, 0]),
    # the rod to the mesh, its trailing shoe, a pennant
    rod(0.022, [[-0.66, 0.85, 0], [-0.66, R4(ROD - 0.16), 0], [-0.8, R4(ROD - 0.02), 0]], "graphite", sides=4), box(0.24, 0.025, 0.06, [-0.8, R4(ROD - 0.025), 0], "brass", NEAR), side(0.01, [[-0.68, 2.15], [-0.98, 2.02], [-0.68, 1.9]], SECOND, MID, pick="i"),
    # from far away: its outline over a dark foot
    side(0.95, [[-0.82, 0.28], [0.8, 0.28], [0.8, 0.5], [0.1, 0.72], [-0.3, 0.55], [-0.5, 1.0], [-0.8, 0.9]], BODY, FAR, pick="i"), box(1.9, 0.2, 1.1, [0, 0.07, 0], "rubber", FAR, hide="bottom"))


# ------------------------------------------------------------------ four sides
def sided(k, make):
    """A side of the building: 0 the front, 1 the right, 2 the back, 3 the left. `make` is given the name of half its length; its parts have z outwards from the posts."""
    half, far = ("ax", "bz") if k % 2 == 0 else ("bz", "ax")
    out = []
    for p in flat_list([make(half)]):
        (x, y, z), t = p["at"], p.get("turn", [0, 0, 0])
        assert t[2] == 0
        away, minus = f"{far} + {z}" if z != 0 else far, lambda v: f"0 - ({v})" if v != 0 else 0
        at = [(x, y, away), (away, y, minus(x)), (minus(x), y, f"0 - ({away})"), (f"0 - ({away})", y, x)][k]
        yaw = [0, 90, 180, -90][k]
        out.append({**p, "at": list(at), "turn": [t[0], t[1] + yaw if not isinstance(t[1], str) else f"{t[1]} + {yaw}", 0]})
    return out


around = lambda make, sides=(0, 1, 2, 3): [sided(k, make) for k in sides]
shown = lambda make: around(make, (0, 1, 3))

# ------------------------------------------------------------------ floor, kerb, walk and steps
W_ = WALK
ground = [
    box("fw", 0.05, "fd", [0, FL - 0.05, 0], "rink_steel", ALL, fit=True, hide="bottom"), box("2 * ax - 0.1", FL - 0.06, "2 * bz - 0.1", [0, 0, 0], "graphite", ALL, hide="top bottom"),
    around(lambda L: [box(f"2 * {L}" if L == "ax" else f"2 * {L} - {2 * W_}", WK - 0.05, W_, [0, 0.05, -W_ / 2], "tread_bright", ALL, round=0.006), box(f"2 * {L} + 1.7" if L == "ax" else f"2 * {L}", 0.17, 0.85, [0, 0.05, 0.425], "tread_bright", ALL), box(f"2 * {L}", 0.012, 0.05, [0, WK - 0.004, -0.04], "safety_yellow", NEAR, hide="bottom"),
                      # the rubber kerb between the floor and the walk
                      box(f"2 * {L} - {2 * W_}", 0.2, 0.17, [0, FL - 0.01, -W_ - 0.085], "rubber", ALL, round=0.05), box(f"2 * {L} - {2 * W_} - 0.3", 0.05, 0.02, [0, FL + 0.06, -W_ - 0.178], "enamel_yellow", MID)]),
    shown(lambda L: bulbs([[f"0 - {L} + 0.05", WK - 0.075, 0.015], [f"{L} - 0.05", WK - 0.075, 0.015]], "right", "bulbs_red"))]

# ------------------------------------------------------------------ posts, pillars, rails, back wall
panel_ = lambda x, wide, y0, y1, z, m, lv=MID, **k: prism(0.03, [[f"0 - {wide} / 2", y0], [f"{wide} / 2", y0], [f"{wide} / 2", y1], [f"0 - {wide} / 2", y1]], [x, 0, z], m, lv, **k)
star = lambda x, y, r: [[R4(x + (r if q % 2 == 0 else 0.42 * r) * co(90 + 36 * q)), R4(y + (r if q % 2 == 0 else 0.42 * r) * si(90 + 36 * q))] for q in range(10)]


def pillar(x):
    """A painted pillar with a star, lamps up both its edges."""
    return [box(0.62, EAVE - WK, 0.34, [x, WK, -0.3], "pb", ALL, round=0.01), box(0.74, 0.16, 0.44, [x, WK, -0.3], "pc", MID, round=0.01), box(0.74, 0.14, 0.44, [x, EAVE - 0.16, -0.3], "pc", MID, round=0.01), panel_(x, 0.38, WK + 0.35, EAVE - 0.4, -0.13, "panel_scroll_blue", NEAR), prism(0.03, star(0, 2.1, 0.17), [x, 0, -0.11], "enamel_yellow", MID),
            *[bulbs([[f"{x} + {q}", WK + 0.26, -0.13], [f"{x} + {q}", EAVE - 0.26, -0.13]], "up", "bulbs_warm") for q in (-0.25, 0.25)]]


corner_posts = [part("cyl", "steel_brushed", ALL, (f"{s} * (ax - 0.12)", WK, f"{t} * (bz - 0.12)"), size=[0.06, EAVE - WK, 0.06]) for s in (1, -1) for t in (1, -1)]
NOTICES = ("ONE WAY ROUND", "NO HEAD ON BUMPS")
wall = sided(2, lambda L: [
    box(f"2 * {L} - 0.4", EAVE - WK, 0.06, [0, WK, -0.12], "board_navy", ALL), panel_(0, f"(2 * {L} - 0.5)", WK + 0.05, 1.0, -0.17, "pc", MID), panel_(0, f"(2 * {L} - 0.5)", 2.4, 2.86, -0.17, "paint_ivory", MID)]) + [
    # what the drivers see on it, from the inside
    {**p, "at": [p["at"][0], p["at"][1], f"0 - bz + {R4(p['at'][2] + 0.19)}"]} for p in flat_list([
        plate("DODGEMS", 1.0, [0, 1.2, 0.03], "enamel_red", MID), plate("DODGEMS", 1.0, [-0.05, 1.25, 0.0], "enamel_yellow", MID), *[plate(t, 0.27, [x, 2.5, 0.03], "enamel_red", NEAR) for t, x in zip(NOTICES, ("0 - ax * 0.5", "ax * 0.5"))],
        *[prism(0.03, [[s * 0.0, -0.34], [s * 0.5, 0.0], [s * 0.0, 0.34], [s * 0.14, 0.0]][:: s], [f"{s} * (ax * 0.36 + {R4(0.62 * q)})", 1.75, 0.02], ["enamel_orange", "enamel_yellow", "enamel_red"], MID, pick=str(q)) for s in (1, -1) for q in range(4)],
        *[bulbs([["0 - ax + 0.5", y, 0.02], ["ax - 0.5", y, 0.02]], "right", "bulbs_warm") for y in (2.34, 2.92)], bulbs([["0 - ax + 0.5", 1.06, 0.02], ["ax - 0.5", 1.06, 0.02]], "right", "bulbs_party")])]
fences = [sided(k, lambda L, k=k: [{**p, "at": [f"{1 if k == 1 else -1} * ({L} - 0.35 - (i + 0.5) * lr_)", WK, -0.12], "count": "nr_"} for p in [rails("(lr_ - 0.09)", 9, NEAR, "metal"), rails("(lr_ - 0.09)", 3, [1, 1], "metal"), rod(0.03, [["0 - lr_ / 2", 0, 0], ["0 - lr_ / 2", 1.05, 0]], "metal", lv=NEAR)]]) for k in (1, 3)]

# ------------------------------------------------------------------ mesh, girders, canvas
BAR = R4(MESH + 0.1)
above = [
    box("2 * ax - 0.5", 0.012, "2 * bz - 0.5", [0, MESH, 0], "dodgem_mesh", [1, 1]), part("card", "galvanised", NEAR, ["0 - ax + 0.25 + (i % mx_ + 0.5) * (2 * ax - 0.5) / mx_", MESH + 0.006, "0 - bz + 0.25 + (floor(i / mx_) + 1) * (2 * bz - 0.5) / mz_"], size=["(2 * ax - 0.5) / mx_", "(2 * bz - 0.5) / mz_"], count="mx_ * mz_", turn=[-90, 0, 0], picture="mesh"), box("2 * ax - 0.5", 0.02, 0.03, [0, MESH + 0.012, "0 - bz + 0.35 + (i + 0.5) * (2 * bz - 0.7) / nm_"], "steel", NEAR, count="nm_", hide="top"), box(0.03, 0.02, "2 * bz - 0.5", ["0 - ax + 0.35 + (i + 0.5) * (2 * ax - 0.7) / (2 * ng_)", MESH + 0.034, 0], "steel", NEAR, count="2 * ng_", hide="top"),
    *[{**p, "count": "ng_ + 1", "at": ["0 - ax + 0.25 + i * (2 * ax - 0.5) / ng_", 0, 0]} for p in (rod(0.04, [[0, BAR, "0 - bz + 0.12"], [0, BAR, "bz - 0.12"]], "metal"), rod(0.035, [[0, BAND - 0.1, "0 - bz + 0.12"], [0, "yr_ - 0.16", 0], [0, BAND - 0.1, "bz - 0.12"]], "metal"), rod(0.018, [[0, BAR if q % 2 == 0 else f"{R4(BAND - 0.1)} + (yr_ - {R4(BAND + 0.06)}) * {R4(1 - abs(q - 6) / 6)}", f"(bz - 0.12) * {R4((q - 6) / 6)}"] for q in range(13)], "metal", lv=NEAR, sides=3), bulbs([[0, BAR + 0.05, "0 - bz + 0.6"], [0, BAR + 0.05, "bz - 0.6"]], "right", "bulbs_party", lv=NEAR))],
    *[sheet(0.02, [["0 - wr_ / 2", BAND - 0.05, f"{s} * (bz + 0.5)"], ["wr_ / 2", BAND - 0.05, f"{s} * (bz + 0.5)"], ["wr_ / 2", "yr_", 0], ["0 - wr_ / 2", "yr_", 0]][:: s], ["0 - ax - 0.5 + (i + 0.5) * wr_", 0, 0], ["canvas_a", "canvas_b"], ALL, count="nr2_", pick="i") for s in (1, -1)],
    *[prism(0.03, [["0 - bz - 0.5", BAND - 0.05], ["bz + 0.5", BAND - 0.05], [0, "yr_ - 0.02"]], [f"{s} * (ax + 0.47)", 0, 0], "canvas_a", MID, turn=[0, 90, 0]) for s in (1, -1)]]


# ------------------------------------------------------------------ soffit, band and front board
def comet(grow=0.0, turned=1):
    """A swirl that bites its own tail and shoots an arrow."""
    ring_ = [(0.36 + grow, a) for a in range(-150, 91, 24)]
    inner = [(0.36 - (0.03 + 0.21 * (a + 150) / 240) - grow, a) for a in range(90, -151, -24)]
    points = [(r * co(a), r * si(a)) for r, a in ring_] + [(0.0, 0.52 + grow), (-0.42 - grow, 0.24), (0.0, -0.02 - grow)] + [(r * co(a), r * si(a)) for r, a in inner]
    out = [[R4(turned * x * 1.6), R4(y * 0.95 + SLOPE / 2 - 0.05)] for x, y in points]
    return out if turned > 0 else out[::-1]


raised = lambda parts: [{**p, "at": [p["at"][0], f"{EAVE} + {p['at'][1]}" if p["at"][1] != 0 else EAVE, p["at"][2]]} for p in parts]


def soffit(L):
    many = f"max(3, round({L} * 0.5))"
    x = lambda off: f"((2 * i + {off} + 0.5) / (2 * {many}) * 2 - 1) * {L}"
    return raised(leaning("tt", [prism(0.04, [[f"0 - {L}", 0], [L, 0], [f"{L} + {OUT}", SLOPE], [f"0 - {L} - {OUT}", SLOPE]], [0, 0, 0], "soffit", ALL),
                          {**prism(0.02, comet(0.0, 1), [x(0), 0, 0.022], "enamel_orange", MID), "count": many}, {**prism(0.02, comet(0.0, -1), [x(1), 0, 0.022], "enamel_yellow", MID), "count": many},
                          bulbs([[f"0 - {L} - 0.03", 0.07, 0.01], [f"{L} + 0.03", 0.07, 0.01]], "right", "bulbs_party")]))


def band(L):
    """Three rows of lamps whose colour runs from the corners to the middle."""
    E = f"({L} + {OUT + 0.06})"
    stops = [(-1, -0.62, "bulbs_red"), (-0.62, -0.3, "bulbs_warm"), (-0.3, 0.3, "bulbs_green"), (0.3, 0.62, "bulbs_warm"), (0.62, 1, "bulbs_red")]
    return [box(f"2 * {E}", 0.37, 0.1, [0, BAND, OUT + 0.01], "pb", ALL)] + [bulbs([[f"{a} * {E}", BAND + 0.185, OUT + 0.06], [f"{b} * {E}", BAND + 0.185, OUT + 0.06]], "right", m, rows=3) for a, b, m in stops]


ARCH_HALF = {0: 3.2, 1: 2.85, 3: 2.85}  # half the width of the arch over the name, on each side
FALL = [(0.0, 1.0), (0.22, 0.87), (0.55, 0.78), (1.0, 0.73), (1.45, 0.67), (1.85, 0.56), (2.2, 0.39), (2.5, 0.2), (2.75, 0.06), (2.95, 0.0)]  # from the peak at the corner: metres along, share of its height
WAVE = [(3.15, 1.33), (3.35, 1.38), (3.55, 1.34), (3.75, 1.18), (3.88, 1.06)]
ARCH = [(1.0, 1.05), (0.98, 1.4), (0.9, 1.66), (0.72, 1.86), (0.45, 1.98), (0.15, 2.03)]


def edge(L, wide, low=0.0):
    """The upper edge of a board from its right corner to its left, with an arch `wide` to each side; `low`: a line that keeps so far below it."""
    right = [[f"{L} + {R4(OUT + 0.02 - dx)}", f"1.28 + (pk - 1.28) * {v} - {low}" if low else f"1.28 + (pk - 1.28) * {v}"] for dx, v in FALL] + [[f"{L} + {R4(OUT + 0.02 - dx)}", R4(y - low)] for dx, y in WAVE] + [[R4(wide * u), R4(y - low)] for u, y in ARCH]
    return right + [[f"0 - ({x})" if isinstance(x, str) else -x, y] for x, y in right[::-1]]


FLAMES = [("board_red", 3.0, 0.97, 0.0), ("board_orange", 2.35, 0.8, 0.01), ("board_yellow", 1.5, 0.55, 0.02), ("board_red", 0.8, 0.33, 0.03)]


def flame(L, s, m, long, share, lift):
    """Tongues that leap out of a corner, one within the other."""
    pts = [(0.0, 0.05), (long, 0.05), (long * 0.74, 0.12), (long * 0.86, 0.27), (long * 0.58, 0.24), (long * 0.66, 0.46), (long * 0.4, 0.4), (long * 0.42, 0.66), (long * 0.2, 0.55), (long * 0.17, 0.76), (long * 0.08, 0.68), (0.0, 1.0)]
    out = [[f"{s} * ({L} + {OUT - 0.02} - {R4(dx)})", f"0.03 + (pk - 0.12) * {R4(v * share)}" if v > 0.06 else R4(v)] for dx, v in pts]
    return prism(0.03, out if s < 0 else out[::-1], [0, BASE, OUT + 0.04 + lift], m, MID)


def board(k, name, cap, foot, L):
    stars = [(3.55, 0.72, 0.42, "enamel_pink"), (4.35, 0.42, 0.26, "enamel_turquoise"), (2.85, 0.98, 0.2, "enamel_green")]
    out = [prism(0.1, [[f"0 - {L} - {OUT + 0.02}", 0], [f"{L} + {OUT + 0.02}", 0], *edge(L, ARCH_HALF[k])], [0, BASE, OUT], "ground_", ALL), bulbs([[x, f"{BASE} + {y}" if isinstance(y, str) else R4(BASE + y), OUT + 0.055] for x, y in edge(L, ARCH_HALF[k], 0.075)][::-1], "right", "bulbs_warm")]
    out += [flame(L, s, *f) for s in (1, -1) for f in FLAMES]
    for s in (1, -1):
        for dx, y, r, m in stars:
            out += [prism(0.02, star(0, 0, r), [f"{s} * ({L} + {OUT} - {dx})", BASE + y, OUT + 0.06], "paint_ivory", NEAR), prism(0.03, star(0, 0, R4(r * 0.8)), [f"{s} * ({L} + {OUT} - {dx})", BASE + y, OUT + 0.065], m, MID)]
    out += [prism(0.03, [[f"{s} * ({L} + {OUT - 0.02})", 0.04], [f"{s} * ({L} + {OUT - 2.4})", 0.04], [f"{s} * ({L} + {OUT - 0.02})", "pk - 0.3"]][:: -s], [0, BASE, OUT + 0.04], "board_orange", FAR) for s in (1, -1)]
    if k == 0:  # the name as whole shapes, without the holes in its letters
        out += [{**p, "holes": None} for p in plate(name, cap, [0, BASE + foot, OUT + 0.06], "board_yellow", FAR)]
    return [{a: b for a, b in p.items() if b is not None} for p in flat_list(out)] + [plate(name, cap, [0.05, R4(BASE + foot - 0.05), OUT + 0.065], "board_red", NEAR), plate(name, cap, [0, BASE + foot, OUT + 0.085], "board_yellow", MID)]


front = [
    sided(0, lambda L: board(0, "DODGEMS", 1.0, 0.36, L)), *[sided(k, lambda L, k=k: board(k, "BUMPER CARS", 0.6, 0.5, L)) for k in (1, 3)],
    sided(2, lambda L: [box(f"2 * {L} + {2 * OUT}", 1.25, 0.08, [0, BASE, OUT], "ground_", ALL), box(f"2 * {L} + {2 * OUT}", 0.37, 0.1, [0, BAND, OUT + 0.01], "pb", ALL), *raised(leaning("tt", [prism(0.04, [[f"0 - {L}", 0], [L, 0], [f"{L} + {OUT}", SLOPE], [f"0 - {L} - {OUT}", SLOPE]], [0, 0, 0], "soffit", ALL)]))]),
    shown(soffit), shown(band),
    # a bar of lamps up each corner
    *[q for s in (1, -1) for q in (box(0.2, "pk + 0.1", 0.2, [f"{s} * (ax + {OUT})", BASE - 0.02, f"bz + {OUT}"], "pc", ALL), bulbs([[f"{s} * (ax + {OUT})", BASE + 0.06, f"bz + {OUT + 0.105}"], [f"{s} * (ax + {OUT})", f"{BASE} + pk", f"bz + {OUT + 0.105}"]], "up", "bulbs_white"), {**bulbs([[0, BASE + 0.06, 0], [0, f"{BASE} + pk", 0]], "up", "bulbs_white"), "at": [f"{s} * (ax + {OUT + 0.105})", 0, f"bz + {OUT}"], "turn": [0, 90 * s, 0]})]]

# ------------------------------------------------------------------ the pay booth on the walk
KX, KZ = "(0 - ax * 0.36 - 1.35)", "(bz - 0.78)"
booth = [{**p, "at": [f"{KX} + {p['at'][0]}" if p["at"][0] != 0 else KX, R4(p["at"][1] + WK), f"{KZ} + {p['at'][2]}" if p["at"][2] != 0 else KZ]} for p in flat_list([
    box(1.7, 1.0, 1.1, [0, 0, 0], "pc", ALL, round=0.01), box(1.72, 0.9, 0.02, [0, 0.05, 0.55], "panel_scroll_cream", NEAR, fit=True), box(1.72, 0.12, 1.14, [0, 0, 0], "graphite", MID), box(1.84, 0.05, 1.26, [0, 1.0, 0], "steel_brushed", MID, round=0.006), box(1.58, 1.0, 0.98, [0, 1.05, 0], "glass_smoke", ALL), *[box(0.09, 1.02, 0.09, [x, 1.04, z], "pb", MID, hide="top bottom") for x in (-0.8, 0.8) for z in (-0.5, 0.5)],
    box(1.9, 0.42, 1.3, [0, 2.05, 0], "pb", ALL, round=0.02), plate("TOKENS", 0.24, [0, 2.16, 0.66], "opal_lit", NEAR), bulbs([[-0.9, 2.08, 0.65], [0.9, 2.08, 0.65]], "right", "bulbs_warm", lv=NEAR), box(0.5, 0.2, 0.3, [0.3, 1.05, 0.1], "graphite", NEAR, taper=0.7)])]

NUM = f"i % {len(WAYS)}"
WAY = [[f"{told([w[q % len(w)][0] for w in WAYS], 0, 'wn_')} * sx_".replace("wn_", f"({NUM})"), FL, f"{told([w[q % len(w)][1] for w in WAYS], 0, 'wn_')} * sz_".replace("wn_", f"({NUM})")] for q in range(len(WAYS[0]) + 1)]
LW = told([f"lw{c}_" for c in range(len(WAYS))], 0, f"({NUM})")
rink = recipe("bumper_car_rink", "Bumper cars", "Market sizes: travelling dodgem track of 21 to 33 m by 14 to 21 m over its walk, floor of steel sheets, one car for every 13 to 16 m2, car of 1.95 x 1.20 m with a rubber ring all round, mesh at 2.6 m above the floor that feeds the cars through a rod, front board of 7 to 8.5 m, cars at 1.5 to 2 m/s", ["w", "h", "d"],
    [length("w", "Largura", "Width", 25, 22, 33, "x"), length("d", "Profundidade", "Depth", 17, 14.8, 21, "z"), length("h", "Altura da testeira", "Height of the front board", 7.7, 7, 8.6, "y"), count("many", "Carros (0 = automático)", "Cars (0 = automatic)", 0, 0, MOST), PAINT("ground_", "Fundo da testeira", "Ground of the front board", "board_navy"), PAINT("soffit", "Beiral", "Soffit", "enamel_blue"), PAINT("pb", "Pilares e faixas", "Pillars and bands", "enamel_red"), PAINT("pc", "Molduras e bilheteria", "Mouldings and pay booth", "enamel_yellow"), PAINT("metal", "Treliças e grades", "Girders and rails", "lacquer_white"), TARP("canvas_a", "Lona", "Canvas", "sheer_yellow"), TARP("canvas_b", "Listras da lona", "Stripes of the canvas", "sheer_red"), switch("lit", "Lâmpadas", "Bulbs", True)],
    [ground, cars, corner_posts, [sided(0, lambda L: [pillar(f"{s} * ax * 0.36") for s in (1, -1)])], wall, fences, above, front, booth],
    dict(fw=f"w - {R4(2 * (WALK + OUT + 0.17))}", fd=f"d - {R4(2 * (WALK + OUT + 0.17))}", ax=f"fw / 2 + {WALK}", bz=f"fd / 2 + {WALK}", sx_="fw / 20", sz_="fd / 12", ro_="sz_ / sx_", **NODES, **LONG, **STAND, nc=f"many > 0 ? many : clamp(round(fw * fd / 15), 9, {MOST})", pk=f"h - {BASE} - 0.1", tt=R4(math.degrees(math.atan2(OUT, UP))), stt="sin(tt)", ctt="cos(tt)", yr_="5.3", mx_="round(ax / 0.95)", mz_="round(bz / 0.95)", ng_="round(ax / 1.3)", nm_="round(bz / 0.7)", nr2_="2 * round((ax + 0.5) / 1.6) + 1", wr_="(2 * ax + 1) / nr2_", nr_="round((bz - 0.6) / 2.1)", lr_="(bz - 0.6) / nr_"),
    over=0.12, clear=dict(front=2, left=1, right=1),
    moving=[dict(id="cars", name=two("Carros", "Cars"), kind="track", axis=[0, 1, 0], each="nc", at=[0, 0, 0], path=WAY, start=f"i / {len(WAYS)} * ({LW}) / {PER}", span=0.8, open=LW, seconds=28, loop=True)],
    lights=[dict(at=["(i % 2 == 0 ? -1 : 1) * ax * 0.5", MESH - 0.25, "(i < 2 ? -1 : 1) * bz * 0.4"], count=4, lumens=5200, kelvin=4200, when="lit"), dict(at=["(i - 1) * ax * 0.8", BASE + 0.8, "bz + 3"], count=3, lumens=3200, kelvin=3200, when="lit")],
    anchors=[anchor("way_in", "stand", [0, WK, "bz - 0.7"], 180), anchor("drive", "sit", [name("cx"), FL + 0.5, name("cz")], f"{name('hd')} + 90", count="nc"), anchor("cashier", "stand", [KX, WK, KZ], 0)],
    facts=[fact("cars", "Carros", "Cars", "nc"), fact("seats", "Lugares", "Seats", "2 * nc"), fact("area", "Área da pista", "Floor", "fw * fd", "m2")])

if __name__ == "__main__":
    save(rink)
