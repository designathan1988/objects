"""city.rides, the octopus ("polvo"): arms with a turning cross of four cars at their ends, that rise and fall one after the other. Made from photographs.
An arm is drawn in its own frame: its hinge at (0, 0), z outwards, y up. A car: x the way it goes, y up from its skirt, z outwards.
Usage: python tools/families/ride_octopus.py"""
import math

from lib import *
from parts import on
from ride_chair_swing import S, bulbs, eased, oval, ring, rod, scaled, word
from ride_enterprise import cabin

PAINT = lambda id, pt, en, d, when=None: stuff(id, pt, en, d, "paint metal", when)
R4 = lambda x: round(x, 4)
rad, deg = math.radians, math.degrees
co, si = (lambda a: R4(math.cos(rad(a)))), (lambda a: R4(math.sin(rad(a))))
turned = lambda id, *parts: [{**p, "moves": id} for p in flat_list(list(parts))]
star = lambda r, inner, tips, first=90: [[R4(r * (1 if q % 2 == 0 else inner) * math.cos(rad(first + q * 180 / tips))), R4(r * (1 if q % 2 == 0 else inner) * math.sin(rad(first + q * 180 / tips)))] for q in range(2 * tips)]
acw = lambda pts: [list(q) for q in (pts if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1])) > 0 else pts[::-1])]
flat_on = lambda thick, pts, y, m, lv=MID, **k: prism(thick, acw(pts), [0, f"{y} + {R4(thick / 2)}" if isinstance(y, str) else R4(y + thick / 2), 0], m, lv, turn=[-90, 0, 0], **k)  # an outline (x, -z) that lies
side_view = lambda wide, pts, m, lv=MID, z=0, **k: prism(wide, acw(pts), [0, 0, z], m, lv, **k)  # an outline (x, y) as wide as `wide` along z
arm_view = lambda wide, pts, m, lv=MID, x=0, **k: prism(wide, acw(pts), [x, 0, 0], m, lv, turn=[0, -90, 0], **k)  # an outline (z, y) as wide as `wide` along x
A = lambda i: f"({i}) * 360 / na"

# ------------------------------------------------------------------ the hoop of an arm: a straight from the hinge, a half circle, a cone under its end
AL, RHO, TOP = 4.55, 1.96, 0.62  # from the hinge to the cross, the bend, how far above the hinge the cone begins
far_ = math.hypot(AL - RHO, TOP)
LINE = deg(math.atan2(TOP, AL - RHO)) + deg(math.asin(RHO / far_))  # how steep the straight is
HOOP = [(AL - RHO + RHO * math.cos(rad(a)), TOP + RHO * math.sin(rad(a))) for a in [(LINE + 90) * (1 - q / 12) for q in range(13)]]
HOOP = [(0.0, 0.0), (HOOP[0][0] * 0.5, HOOP[0][1] * 0.5)] + HOOP
way_ = [0.0]
for p, q in zip(HOOP, HOOP[1:]):
    way_.append(way_[-1] + math.dist(p, q))


def hoop(u0, u1):
    """The stretch of the hoop from share u0 to share u1 of its length, as a path."""
    at = lambda u: next(tuple(p[c] + (q[c] - p[c]) * (u * way_[-1] - a) / (b - a) for c in (0, 1)) for p, q, a, b in zip(HOOP, HOOP[1:], way_, way_[1:]) if u * way_[-1] <= b + 1e-9)
    inside = [p for p, w in zip(HOOP, way_) if u0 * way_[-1] + 0.05 < w < u1 * way_[-1] - 0.05]
    return [[0, R4(y), f"{R4(z)} * al" if z else 0] for z, y in [at(u0), *inside, at(u1)]]


WX, WY = 0.34, 0.17  # half the beam's width and half its thickness
BANDS = {"top": lambda n: [[0.06 * n, WY - 0.045], [0.06 * n, WY + 0.015], [-0.06 * n, WY + 0.015], [-0.06 * n, WY - 0.045]], "in": lambda n: [[-0.06 * n, 0.045 - WY], [-0.06 * n, -0.015 - WY], [0.06 * n, -0.015 - WY], [0.06 * n, 0.045 - WY]],
         "right": lambda n: [[WX - 0.045, -0.06 * n], [WX + 0.015, -0.06 * n], [WX + 0.015, 0.06 * n], [WX - 0.045, 0.06 * n]], "left": lambda n: [[0.045 - WX, 0.06 * n], [-0.015 - WX, 0.06 * n], [-0.015 - WX, -0.06 * n], [0.045 - WX, -0.06 * n]]}
COARSE = [hoop(0.02, 1)[q] for q in (0, 2, 4, 6, 8, 10, -1)]
band = lambda face, n, u0, u1, m, lv=NEAR: part("tube", m, lv, (0, 0, 0), points=BANDS[face](n), path=hoop(u0, u1), fit=True, when="lit")
ZE = f"{AL} * al"
CONE = -1.05  # the cross, below the hinge
FISH = acw([(-0.2, 0), (-0.12, 0.09), (0.02, 0.13), (0.14, 0.05), (0.24, 0.13), (0.24, -0.13), (0.14, -0.05), (0.02, -0.12), (-0.12, -0.08)])
on_cone = lambda a, r, y, pts, m, lv, thick, **k: prism(thick, pts, [R4(r * si(a)), CONE + y, f"{ZE} + {R4(r * co(a))}"], m, lv, turn=[-9.7, a, 0], **k)  # a plate on the cone, turned to `a`
arm = [
    part("tube", "arm", NEAR, (0, 0, 0), points=[[WX, -WY], [WX, WY], [-WX, WY], [-WX, -WY]], path=hoop(0.02, 1)),
    *[band(f, n, a + 0.004, b - 0.004, m) for (a, b, side, top) in ((0.2, 0.44, "bulbs_green", "bulbs_green"), (0.44, 0.7, "bulbs_red", "bulbs_red"), (0.7, 0.99, "bulbs_warm", "bulbs_warm")) for f, n, m in (("top", 5, top), ("right", 2, side), ("left", 2, side))], band("in", 5, 0.3, 0.99, "bulbs_white"), part("tube", "arm", FROM_MID, (0, 0, 0), points=[[WX, -WY], [WX, WY], [-WX, WY], [-WX, -WY]], path=COARSE), *[part("tube", m, [1, 1], (0, 0, 0), points=BANDS[f](n), path=COARSE[1:], fit=True, when="lit") for f, n, m in (("top", 5, "bulbs_red"), ("right", 2, "bulbs_warm"), ("left", 2, "bulbs_warm"))],
    # the hinge: cheeks, a pin, bolts; the lug of the strut
    *[arm_view(0.05, [(-0.2, -0.16), (0.0, -0.24), (0.3, 0.05), (0.62, 0.5), (0.42, 0.72), (0.1, 0.36), (-0.2, 0.14)], "metal", MID, x=g * 0.375) for g in (1, -1)], prism(0.92, [[R4(0.1 * x), R4(0.1 * y)] for x, y in oval(12)], [0, 0, 0], "steel_brushed", NEAR, turn=[0, 90, 0]),
    # the cone at its end, painted, with a flange at its head and a geared ring at its foot
    prism(0.1, [[R4(0.53 * x), R4(0.44 * y)] for x, y in oval(8)], [0, TOP - 0.02, ZE], "arm", NEAR, turn=[-90, 0, 0], round=0.012), lathe([[0.72, CONE + 0.42], [0.49, TOP - 0.02]], [0, 0, ZE], "pa", ALL), lathe([[0.8, CONE + 0.26], [0.8, CONE + 0.42], [0.68, CONE + 0.46]], [0, 0, ZE], "arm", NEAR),
    *[q for a in (0, 90, 180, 270) for q in (on_cone(a, 0.665, 0.52, [[-0.24, 0], [0.24, 0], [0.18, 1.0], [-0.18, 1.0]], "sea_blue", MID, 0.07), on_cone(a, 0.65, 0.88, FISH, ["enamel_yellow", "enamel_orange", "enamel_pink"], NEAR, 0.1, pick="k"))],
    # two lamps on the crown of the hoop
    box(0.62, 0.2, 0.2, [0, TOP + RHO + WY + 0.06, f"{R4(AL - RHO + 0.2)} * al"], "graphite", NEAR, turn=[24, 0, 0], round=0.012), box(0.56, 0.15, 0.012, [0, TOP + RHO + WY + 0.05, f"{R4(AL - RHO + 0.2)} * al + 0.095"], "lamp_cool", NEAR, turn=[24, 0, 0])]
arms = ring("na", A("k"), "rp", "yp", arm, "rock")

# ------------------------------------------------------------------ a strut: barrel and rod, whose two pins stand equally far from the arm's hinge, so that it turns by half of what the arm turns
REACH = 1.86
PIN, LUG = (REACH * math.cos(rad(134)), REACH * math.sin(rad(134))), (REACH * math.cos(rad(LINE + 8)), REACH * math.sin(rad(LINE + 8)))  # (z, y): on the column, on the arm
span_ = math.dist(PIN, LUG)
on_strut = lambda s: [0, R4(PIN[1] + (LUG[1] - PIN[1]) * s / span_), R4(PIN[0] + (LUG[0] - PIN[0]) * s / span_)]
barrels = ring("na", A("k"), "rp", "yp", [tube(0.1, [on_strut(-0.08), on_strut(0.88)], [0, 0, 0], "metal", MID), tube(0.12, [on_strut(0.8), on_strut(0.91)], [0, 0, 0], "graphite", NEAR), prism(0.34, [[R4(0.09 * x), R4(0.09 * y)] for x, y in oval(10)], on_strut(0), "steel_brushed", NEAR, turn=[0, 90, 0])], "barrel")
plungers = ring("na", A("k"), "rp", "yp", [tube(0.055, [on_strut(0.87), on_strut(span_)], [0, 0, 0], "chrome", MID), prism(0.4, [[R4(0.08 * x), R4(0.08 * y)] for x, y in oval(10)], on_strut(span_), "steel_brushed", NEAR, turn=[0, 90, 0])], "plunger")
lugs = ring("na", A("k"), "rp", "yp", [arm_view(0.05, [(LUG[0] - 0.1, LUG[1] + 0.12), (LUG[0] - 0.14, LUG[1] - 0.05), (LUG[0] - 0.02, LUG[1] - 0.42), (LUG[0] + 0.4, LUG[1] + 0.06), (LUG[0] + 0.08, LUG[1] + 0.14)], "arm", MID, x=g * 0.16) for g in (1, -1)], "rock")

# ------------------------------------------------------------------ the cross under a cone
MIDDLE = (f"ra * sin({A('floor(k / 4)')})", f"ra * cos({A('floor(k / 4)')})")
CROSS = f"yp - {-CONE}"
quarter = lambda parts, r=0: ring("4 * na", f"{A('floor(k / 4)')} + (k % 4) * 90 + 45", r, CROSS, parts, "cross", mid=MIDDLE)
GIRDER = [[0.09, -0.08], [0.09, 0.08], [-0.09, 0.08], [-0.09, -0.08]]
girders = quarter([
    part("tube", "pa", MID, (0, 0, 0), points=GIRDER, path=[[0, 0.02, 0.5], [0, 0.02, "rc + 0.3"]]), bulbs([[-0.06, 0.02, 0.74], [-0.06, 0.02, "rc + 0.26"]], "right"), bulbs([[0.06, 0.02, 0.74], [0.06, 0.02, "rc + 0.26"]], "left"),
    rod(0.014, [[0.09, 0.03, 0.72], [0.24, 0.03, 0.82], [0.24, 0.03, "rc - 0.86"], [0.09, 0.03, "rc - 0.78"], [-0.09, 0.03, "rc - 0.78"], [-0.24, 0.03, "rc - 0.86"], [-0.24, 0.03, 0.82], [-0.09, 0.03, 0.72], [0.09, 0.03, 0.72]], "chrome", lv=NEAR, sides=3), prism(0.012, acw([(-0.05, 0.8), (0.05, 0.8), (0.05, 1.9), (0.08, 1.9), (0.0, 2.15), (-0.08, 1.9), (-0.05, 1.9)]), [0, -0.066, 0], "enamel_yellow", NEAR, turn=[90, 0, 0])])
one = lambda parts: ring("na", A("k"), "ra", CROSS, parts, "cross")
hubs = one([
    lathe([[0.73, -0.1], [0.73, 0.15], [0.6, 0.22]], [0, 0, 0], "metal", NEAR), lathe([[0.73, -0.1], [0.73, 0.15]], [0, 0, 0], "metal", FROM_MID), bulbs([[R4(0.75 * si(q * 30)), 0.045, R4(0.75 * co(q * 30))] for q in range(13)], "right", lv=NEAR),
    flat_on(0.012, [[0.62 * x, 0.62 * y] for x, y in oval(16)], -0.112, "sea_deep", NEAR), flat_on(0.014, star(0.52, 0.42, 8), -0.126, "enamel_yellow", NEAR)])

# ------------------------------------------------------------------ a car: a shell curved on every side, open where one gets in, a bumper all round, rails on top
CZ_ = 0.76  # half its width
ENDS = {1: (0.79, 0.22, 20), -1: (0.75, 0.2, 9)}  # nose and tail: how far out, the radius of the corners, half the angle of the bow between them


def bow(way):
    """The bow of an end as a circle that runs into its corners: (radius, its middle, a corner's middle x, z, its radius, half the bow's angle)."""
    out, r, half = ENDS[way]
    big = (CZ_ - r) / math.sin(rad(half)) + r
    return big, out - big, out - big + (big - r) * math.cos(rad(half)), CZ_ - r, r, half


def around(way, d=0.0, corner=3, front=2, end=None):
    """The outline of an end from above, (x, z), from one side to the other, `d` outside the shell; it begins at x = `end`."""
    big, mid, cx, cz, r, half = bow(way)
    pts = [(cx + (r + d) * math.cos(rad(a)), cz + (r + d) * math.sin(rad(a))) for a in [90 - (90 - half) * q / corner for q in range(corner + 1)]]
    pts += [(mid + (big + d) * math.cos(rad(half - 2 * half * q / front)), (big + d) * math.sin(rad(half - 2 * half * q / front))) for q in range(1, front)]
    pts += [(x, -z) for x, z in pts[corner::-1]]
    pts = ([(end, CZ_ + d)] if end is not None else []) + pts + ([(end, -CZ_ - d)] if end is not None else [])
    return [(R4(way * x), R4(z)) for x, z in pts]


plan = lambda d, corner, front: acw([(x, -z) for x, z in around(1, d, corner, front) + around(-1, d, corner, 1)[::-1]])
round_the = lambda way, line, m, lv, half: lathe([[R4(bow(way)[0] + d), y] for d, y in line], [R4(way * bow(way)[1]), 0, 0], m, lv, sweep=2 * half, turn=[0, R4((0 if way > 0 else 180) - half), 0])
THICK_ = 0.13  # of the padded shell; its top is rolled over


def shell(ahead, behind):
    """Nose, inner side and tail in one piece, soft at every edge; only the side that looks outwards is open, from `ahead` to `behind` the middle."""
    line = lambda d, corner, front: around(1, d, corner, front, ahead)[:-1] + around(-1, d, corner, front, behind)[-2::-1]
    return flat_on(0.67, acw([(x, -z) for x, z in line(0, 3, 2) + line(-THICK_, 1, 1)[::-1]]), 0.27, "car_c", NEAR, round=0.055)


def rail(way, end, low, high):
    """A bar round the top of an end; it goes down into the shell at the doorway."""
    ring_ = around(way, -0.075, 2, 2, end)
    return rod(0.02, [[ring_[0][0], low, ring_[0][1]], *[[R4(x + (0.05 * way if q in (0, len(ring_) - 1) else 0)), high, z] for q, (x, z) in enumerate(ring_)], [ring_[-1][0], low, ring_[-1][1]]], "lip_red", lv=NEAR, sides=4)


FISH_FINS = acw([(-0.1, 0.1), (0.03, 0.31), (0.1, 0.31), (0.08, 0.08), (0.15, 0.03), (0.28, 0.18), (0.25, 0.0), (0.29, -0.15), (0.15, -0.03), (0.06, -0.1), (0.05, -0.27), (-0.1, -0.1)])
FISH_BODY = [(-0.21, 0.0), (-0.16, 0.075), (-0.06, 0.13), (0.05, 0.1), (0.15, 0.02), (0.15, -0.02), (0.05, -0.1), (-0.06, -0.125), (-0.16, -0.075)]

def fish(z, y, s):
    """A fish in relief on the nose: a body with a belly, its fins and tail behind it, an eye."""
    big, mid = bow(1)[:2]
    a = deg(math.asin(z / big))
    at = lambda d, dz=0.0: [R4(mid + (big + d) * math.cos(rad(a)) - dz * math.sin(rad(a))), y, R4(z + dz * math.cos(rad(a)))]
    return [prism(0.02, [[R4(s * u), R4(s * v)] for u, v in FISH_FINS], at(0.02), "fin_c", NEAR, turn=[0, R4(90 - a), 0]),
            prism(R4(0.12 * s), acw([(R4(s * u), R4(s * v)) for u, v in FISH_BODY]), at(0.03), "fish_c", NEAR, turn=[0, R4(90 - a), 0], round=R4(0.055 * s)),
            prism(0.012, [[R4(0.024 * s * u), R4(0.024 * s * v)] for u, v in oval(6)], [*at(0.03 + 0.06 * s, 0.13 * s)[:1], R4(y + 0.035 * s), at(0.03 + 0.06 * s, 0.13 * s)[2]], "plastic_black", NEAR, turn=[0, R4(90 - a), 0])]


def frame(half, low, high):
    """A bright bead round the dark field, its corners cut; it follows the bow of the nose."""
    big, mid = bow(1)[:2]
    line = [(-half, low + 0.06), (-half, high - 0.06), (2 - half, high), (0, high), (half - 2, high), (half, high - 0.06), (half, low + 0.06), (half - 2, low), (0, low), (2 - half, low), (-half, low + 0.06)]
    return rod(0.02, [[R4(mid + (big + 0.012) * math.cos(rad(u))), y, R4((big + 0.012) * math.sin(rad(u)))] for u, y in line], "fin_c", lv=NEAR, sides=3)


CREAM = "enamel_cream"
car = [
    flat_on(0.27, plan(0.02, 3, 2), 0.05, "silver_lacquer", MID), flat_on(0.012, plan(-0.05, 1, 1), 0.045, "graphite", MID),
    shell(0.16, 0.18), box(0.31, 0.42, 0.05, [-0.01, 0.32, CZ_ - 0.055], "fin_c", NEAR),
    # the nose: a dark field with fishes, two lamps in the bumper
    round_the(1, [(0.006, 0.4), (0.006, 0.86)], "sea_deep", NEAR, 15.6), *[box(0.012, 0.35, 0.07, [R4(bow(1)[1] + bow(1)[0] * math.cos(rad(16.5))), 0.455, R4(g * bow(1)[0] * math.sin(rad(16.5)))], "sea_deep", NEAR, turn=[0, -g * 16.5, 0], hide="top bottom left") for g in (1, -1)], frame(17.5, 0.4, 0.86), *fish(0.02, 0.625, 1.0),
    *[q for g in (1, -1) for q in (prism(0.03, acw([(-0.17, -0.055), (-0.14, -0.08), (0.14, -0.08), (0.17, -0.055), (0.17, 0.055), (0.14, 0.08), (-0.14, 0.08), (-0.17, 0.055)]), [0.777, 0.19, g * 0.36], "plastic_black", NEAR, turn=[0, 90 - g * 11, 0]), box(0.25, 0.09, 0.02, [0.797, 0.145, g * 0.363], "lamp_cool", NEAR, turn=[0, 90 - g * 11, 0], hide="back"))],
    # bench and back, the bar across the knees, a rail round nose and tail
    side_view(1.16, [(-0.6, 0.33), (-0.04, 0.33), (-0.03, 0.5), (-0.44, 0.47), (-0.55, 1.0), (-0.61, 1.0)], "leather_black", NEAR, round=0.02), rod(0.022, [[0.26, 0.86, 0.6], [-0.02, 0.8, 0.5], [-0.02, 0.8, -0.5], [0.26, 0.86, -0.6]], "enamel_yellow", lv=NEAR, sides=4), rail(1, 0.2, 0.9, 1.05), rail(-1, 0.22, 0.9, 1.05),
    # farther off
    flat_on(0.61, plan(0, 1, 1), 0.32, "car_c", [1, 1], holes=[[[-0.55, -0.6], [0.56, -0.6], [0.56, 0.6], [-0.55, 0.6]]]), box(0.5, 0.3, 1.1, [-0.3, 0.32, 0], "leather_black", [1, 1], hide="bottom left"), side_view(1.4, [(-0.74, 0.04), (0.8, 0.04), (0.78, 0.92), (-0.72, 0.92)], "car_c", FAR)]
COLOURS = ["enamel_orange", "octo_blue", "enamel_yellow", "enamel_purple", "enamel_green"]
FINS = ["enamel_yellow", "enamel_orange", "enamel_red", "enamel_yellow", "enamel_orange"]
FISHES = ["enamel_green", "enamel_yellow", "enamel_orange", "enamel_green", "enamel_yellow"]


def painted(parts):
    """Every arm's cars in a colour of their own, or all in one."""
    out = []
    for p in flat_list(parts):
        if p["material"] in ("car_c", "fin_c", "fish_c"):
            many, one_ = {"car_c": (COLOURS, "one_"), "fin_c": (FINS, "enamel_yellow"), "fish_c": (FISHES, "enamel_green")}[p["material"]]
            out += [{**p, "material": many, "pick": "floor(k / 4)", "when": "paint == 0"}, {**p, "material": one_, "when": "paint == 1"}]
        else:
            out.append(p)
    return out


cars = ring("4 * na", f"{A('floor(k / 4)')} + (k % 4) * 90 + 45", "rc", f"{CROSS} + 0.1", painted(car), "cross", mid=MIDDLE)

# ------------------------------------------------------------------ the middle: a painted wall that stands, a column that turns, the octopus on it
RW = 2.35  # the wall round the middle
CREST = [(-0.5, 0.0), (-0.42, 0.16), (-0.28, 0.24), (-0.12, 0.2), (-0.08, 0.1), (-0.17, 0.06), (-0.12, 0.01), (0.0, 0.0), (0.08, 0.16), (0.22, 0.24), (0.38, 0.2), (0.42, 0.1), (0.33, 0.06), (0.38, 0.01), (0.5, 0.0)]  # two breakers, over a width of one
wide_ = 2 * RW * math.tan(rad(18))
SEA = lambda k_, pts, m, x=0.0, y=0.0, z=0.0, lv=NEAR, s=1.0, thick=0.02, **k: prism(thick, [[R4(s * a), R4(s * b)] for a, b in acw(pts)], [x, y, z], m, lv, when=f"k % 5 == {k_}", **k)
WEED = [(-0.05, 0), (0.05, 0), (0.09, 0.16), (0.03, 0.3), (0.1, 0.46), (0.02, 0.62), (0.0, 0.44), (-0.06, 0.3), (0.01, 0.16)]
SHELL = [(0, -0.14), (0.07, -0.12), (0.18, 0.02), (0.15, 0.1), (0.08, 0.13), (0, 0.15), (-0.08, 0.13), (-0.15, 0.1), (-0.18, 0.02), (-0.07, -0.12)]
WHALE = [(-0.44, 0.02), (-0.34, 0.16), (-0.1, 0.2), (0.12, 0.1), (0.3, 0.05), (0.36, 0.2), (0.46, 0.22), (0.42, 0.06), (0.46, -0.06), (0.34, -0.04), (0.14, -0.08), (-0.2, -0.12), (-0.4, -0.08)]
wall = [
    ring(10, "k * 36", RW, "dk", [
        prism(0.06, [[-wide_ / 2, 0], [wide_ / 2, 0], *[[R4(x * wide_), R4(1.05 + y)] for x, y in CREST[::-1]]], [0, 0, 0], "sea_green", MID), prism(0.02, [[-wide_ / 2 + 0.05, 0.12], [wide_ / 2 - 0.05, 0.12], [wide_ / 2 - 0.05, 0.86], [-wide_ / 2 + 0.05, 0.86]], [0, 0, 0.035], "sea_deep", MID),
        rod(0.018, [[R4(x * wide_ * 0.98), R4(1.02 + y), 0] for x, y in CREST], "sea_foam", [0, 0, 0.035], NEAR, 3), bulbs([[-wide_ / 2 + 0.02, 0.945, 0.0], [wide_ / 2 - 0.02, 0.945, 0.0]], "right", "bulbs_white"), bulbs([[-wide_ / 2 + 0.02, 0.06, 0.0], [wide_ / 2 - 0.02, 0.06, 0.0]], "right", "bulbs_warm"),
        prism(0.02, acw([(-wide_ / 2 + 0.06, 0.13), (wide_ / 2 - 0.06, 0.13), (wide_ / 2 - 0.06, 0.24), (0.2, 0.3), (-0.2, 0.2), (-wide_ / 2 + 0.06, 0.27)]), [0, 0, 0.045], "sea_sand", NEAR), prism(0.02, WEED, [0.58, 0.2, 0.05], ["enamel_green", "enamel_orange"], NEAR, pick="k"),
        SEA(0, WHALE, "enamel_night", 0.0, 0.58, 0.05, s=1.15), SEA(1, FISH, "enamel_yellow", 0.16, 0.6, 0.05, s=1.3), SEA(1, FISH, "enamel_pink", -0.3, 0.44, 0.05, s=0.8), SEA(2, star(0.2, 0.45, 5), "enamel_red", 0.0, 0.52, 0.05), SEA(2, SHELL, "enamel_cream", 0.36, 0.34, 0.05), SEA(3, FISH, "enamel_orange", -0.1, 0.62, 0.05, s=1.5), SEA(4, SHELL, "enamel_pink", 0.0, 0.5, 0.05, s=1.5)]),
    ring(10, "(k + 0.5) * 36", R4(RW / math.cos(rad(18))), "dk", [box(0.16, 1.22, 0.12, [0, 0, 0], "sea_blue", MID, hide="bottom"), bulbs([[0, 0.08, 0.02], [0, 1.16, 0.02]], "up", "bulbs_blue")]), cyl(RW - 0.1, 0.03, [0, "dk", 0], "graphite", MID)]
YE = "yp + 1.9"  # the octopus sits so high
column = [
    lathe([[1.5, "yp - 0.62"], [1.95, "yp - 0.56"], [1.95, "yp - 0.4"], [1.4, "yp - 0.3"], [0.9, "yp - 0.2"], [0.96, "yp + 0.3"], [0.9, "yp + 0.75"], [0.6, "yp + 1.02"], [0.42, "yp + 1.1"], [0.42, YE]], [0, 0, 0], "sea_deep", MID), *[bulbs([[R4(x * si(q * 30)), f"yp + {y}", R4(x * co(q * 30))] for q in range(13)], "right", m, lv=NEAR) for x, y, m in ((0.95, 0.42, "bulbs_white"), (0.87, 0.75, "bulbs_blue"))], cyl(0.5, "yp + 2 - dk", [0, "dk", 0], "metal", FAR), lathe([[0.34, f"yp + {R4(PIN[1] - 0.2)}"], [0.52, f"yp + {R4(PIN[1] - 0.16)}"], [0.52, f"yp + {R4(PIN[1] + 0.16)}"], [0.34, f"yp + {R4(PIN[1] + 0.2)}"]], [0, 0, 0], "graphite", MID),
    ring("na", A("k"), "rp", "yp", [box(0.62, 0.3, 0.5, [0, -0.44, -0.12], "metal", NEAR), *[arm_view(0.06, [(-0.34, -0.42), (0.26, -0.42), (0.14, 0.1), (-0.1, 0.14)], "metal", NEAR, x=g * 0.31) for g in (1, -1)]])]
eccentric = [cyl(0.62, 0.14, [0.1, f"yp + {R4(PIN[1] + 0.24)}", 0], "enamel_yellow", MID), *[box(0.07, 0.05, 0.07, [R4(0.1 + 0.52 * co(a)), f"yp + {R4(PIN[1] + 0.38)}", R4(0.52 * si(a))], "steel", NEAR) for a in range(0, 360, 180)]]
OZ = lambda v: f"{R4(v)} * oz"
OX = lambda v: OZ(v * 0.86)  # across: it is slimmer than it was drawn
up_ = lambda v: f"yo + {R4(v)} * oz"
HEAD = [(0.45, 0.0), (0.92, 0.02), (1.03, 0.12), (1.0, 0.28), (0.84, 0.5), (0.7, 0.74), (0.66, 0.94), (0.76, 1.14), (0.93, 1.38), (1.05, 1.68), (1.09, 1.98), (1.04, 2.3), (0.89, 2.6), (0.64, 2.84), (0.34, 2.97), (0.0, 3.0)]
skin = lambda y: next(a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) for a, b in zip(HEAD[1:], HEAD[2:]) if a[1] <= y <= b[1])  # the radius of its skin at a height
band_of = lambda y, m: bulbs([[OX(R4((skin(y) - 0.02) * si(q * 15))), up_(y), OX(R4((skin(y) - 0.02) * co(q * 15)))] for q in range(25)], "right", m)
on_skin = lambda a, y, d=0.0: [OX((skin(y) + d) * math.sin(rad(a))), up_(y), OX((skin(y) + d) * math.cos(rad(a)))]
gem = lambda a, y, r, m, lv=NEAR, d=-0.02, n=10: prism(0.05, [[R4(r * x), R4(r * v)] for x, v in oval(n)], on_skin(a, y, d), m, lv, turn=[0, a, 0])
FACE = [
    *[q for g in (1, -1) for q in (ball(OZ(0.27), on_skin(g * 24, 1.86, -0.05), "enamel_cream", MID), gem(g * 22, 1.86, 0.17, "octo_shade", MID, 0.24, 16), gem(g * 21.5, 1.87, 0.1, "plastic_black", NEAR, 0.265, 12), gem(g * 21 + 4, 1.95, 0.045, "enamel_cream", NEAR, 0.29, 8), gem(g * 47, 1.42, 0.13, "enamel_pink", d=-0.01),
                                rod(0.045, [on_skin(g * 24 + x, y, 0.2) for x, y in ((-17, 2.2), (-6, 2.3), (6, 2.29), (17, 2.17))], "octo_shade", lv=NEAR, sides=6))],
    rod(0.055, [on_skin(a, 1.24 + 0.16 * (abs(a) / 34) ** 2, 0.02) for a in range(-34, 35, 8)] + [on_skin(34, 1.4, 0.02)], "lip_red", lv=NEAR, sides=6), rod(0.05, [on_skin(-34, 1.4, 0.02), on_skin(-39, 1.47, 0.02)], "lip_red", lv=NEAR, sides=6), rod(0.05, [on_skin(34, 1.4, 0.02), on_skin(39, 1.47, 0.02)], "lip_red", lv=NEAR, sides=6)]
TENT = [(0.7, 0.3), (1.15, 0.16), (1.6, 0.22), (1.95, 0.52), (2.1, 0.95), (2.08, 1.45), (2.05, 1.95), (2.16, 2.45), (2.45, 2.82), (2.82, 2.92), (3.1, 2.7), (3.08, 2.38), (2.84, 2.26), (2.68, 2.42)]
THICK = [0.27, 0.255, 0.24, 0.222, 0.204, 0.186, 0.168, 0.15, 0.132, 0.114, 0.096, 0.078, 0.06, 0.05]


def tentacle():
    """A limb that curls up, thinner from one joint to the next; lamps for suckers on its lower side."""
    out, mid = [], lambda p, q: ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
    for k in range(0, len(TENT), 2):
        path = ([mid(TENT[k - 1], TENT[k])] if k else []) + TENT[k:k + 2] + ([mid(TENT[k + 1], TENT[k + 2])] if k + 2 < len(TENT) else [])
        path, t = [[0, OZ(y), OZ(z)] for z, y in eased(path, 0.25, 1)], THICK[k]
        out.append(tube(t, path, [0, 0, 0], "octo", NEAR) if k < 9 else rod(t, path, "octo", lv=NEAR, sides=9))
        if k < 11:
            out.append(part("tube", "bulbs_white", NEAR, (0, 0, 0), points=[[-0.06, 0.05 - t], [-0.06, -0.01 - t], [0.06, -0.01 - t], [0.06, 0.05 - t]], path=path, fit=True, when="lit"))
    return out + [rod(0.17, [[0, OZ(y), OZ(z)] for z, y in [TENT[q] for q in (0, 2, 4, 6, 8, 10)]], "octo", lv=FROM_MID, sides=4)]


octopus = [lathe([[OX(r), up_(y)] for r, y in HEAD], [0, 0, 0], "octo", NEAR), lathe([[OX(r), up_(y)] for r, y in (HEAD[1], HEAD[3], HEAD[6], HEAD[9], HEAD[11], HEAD[13], HEAD[15])], [0, 0, 0], "octo", FROM_MID), band_of(0.16, "bulbs_blue"), band_of(0.86, "bulbs_warm"), band_of(2.62, "bulbs_blue"), FACE, [gem(a, y, r, "octo_pale", d=0.0 if y < 2 else -0.03) for a, y, r in ((80, 2.0, 0.17), (104, 1.6, 0.13), (130, 2.1, 0.19), (165, 1.7, 0.15), (205, 2.15, 0.18), (250, 1.9, 0.17))],
           lathe([[0.5, "yo - 0.32"], *[[0.62 if q % 2 else 0.5, f"yo - {R4(0.28 - 0.056 * q)}"] for q in (0, 1, 3)]], [0, 0, 0], "rubber", NEAR)]
tentacles = ring("na", f"(k + 0.5) * 360 / na", 0, "yo", tentacle(), "spin")

# ------------------------------------------------------------------ the deck, painted with waves
def rollers(r, high, many, first, y, m, lv=MID):
    """A field of the deck whose edge runs in waves: as wide as `r`, a sum of rf, and with crests so high."""
    pts = [(math.cos(rad(a)), math.sin(rad(a)), high * (0.6 * math.sin(rad(many * a + first)) + 0.4 * math.sin(rad(2 * many * a + first + 60)))) for a in range(0, 360, 8)]
    return prism(0.004, [[f"({r} + {R4(h)}) * {R4(x)}", f"({r} + {R4(h)}) * {R4(y_)}"] for x, y_, h in pts], [0, f"dk + {y}", 0], m, lv, turn=[-90, 0, 0])


deck = [
    cyl("rf + 0.15", "dk - 0.002", [0, 0, 0], "tread_bright", ALL), lathe([["rf + 0.18", 0], ["rf + 0.18", "dk - 0.02"], ["rf + 0.1", "dk"]], [0, 0, 0], "pb", MID), bulbs([[f"(rf + 0.17) * {si(q * 9)}", "dk - 0.12", f"(rf + 0.17) * {co(q * 9)}"] for q in range(41)], "right", lv=NEAR),
    rollers("rf * 0.9", 0.28, 7, 0, 0.0, "deck_blue"), rollers("rf * 0.83", 0.34, 6, 40, 0.002, "deck_white"), rollers("rf * 0.76", 0.34, 6, 70, 0.004, "deck_teal"), rollers("rf * 0.56", 0.34, 5, 20, 0.006, "deck_white"), rollers("rf * 0.5", 0.3, 5, 50, 0.008, "deck_blue"), rollers("rf * 0.33", 0.16, 5, 10, 0.01, "deck_white", NEAR),
    ring(10, "k * 36 + 18", 0, "dk + 0.012", [box(0.02, 0.004, f"rf - {RW + 0.1}", [0, 0, f"(rf + {RW + 0.1}) / 2"], "graphite", NEAR, hide="bottom")])]

# ------------------------------------------------------------------ fence, gates, painted back wall
OUT_AT, HOLD = -52, 118  # where the way out is; where the back wall takes over from the fence
ARCS = [("gin", f"({HOLD} - gin)", 8, "1"), (f"({OUT_AT} + gout)", f"(0 - gin - ({OUT_AT}) - gout)", 2, "1"), (f"({-HOLD})", f"({HOLD} + {OUT_AT} - gout)", 5, "1"), (str(HOLD), str(360 - 2 * HOLD), 9, "!back")]
over_ = lambda y: [[f"sl * {R4(x)}", R4(y + 0.9 * h)] for x, h in CREST]
bay = [
    prism(0.03, [["-0.5 * sl", 0.5], ["0.5 * sl", 0.5], *over_(0.86)[::-1]], [0, 0, 0], ["sea_green", "sea_blue"], NEAR, pick="k"), prism(0.03, [["-0.5 * sl", 0.5], ["0.5 * sl", 0.5], ["0.5 * sl", 0.98], ["-0.5 * sl", 0.98]], [0, 0, 0], ["sea_green", "sea_blue"], FROM_MID, pick="k"), rod(0.016, [[x, y, 0] for x, y in over_(0.86)], "sea_foam", [0, 0, 0.012], NEAR, 3),
    *[prism(0.05, [[R4(1.1 * a), R4(1.1 * b)] for a, b in q], [f"sl * {x}", 0.72, 0], m, NEAR, when=f"k % 3 == {n_}") for n_, (q, m, x) in enumerate(((FISH, "enamel_yellow", 0.1), (star(0.13, 0.45, 5), "enamel_red", -0.2), (acw(SHELL), "enamel_cream", 0.2)))],
    rod(0.012, [[f"sl * {R4((q // 2 + 0.5) / 7 - 0.5)}", 0.1 if (q + 1) // 2 % 2 == 0 else 0.52, 0] for q in range(14)], "metal", lv=NEAR, sides=3)]
post = [box(0.09, 1.06, 0.09, [0, 0, 0], "metal", MID, hide="bottom"), prism(0.09, [[R4(0.1 * x), R4(0.1 * y)] for x, y in oval(10)], [0, 1.13, 0], "bulbs_blue", MID, fit=True)]
fences = []
for first, span, many, cond in ARCS:
    node = lambda q: f"{first} + {span} * ({q}) / {many}"
    chord = f"rf * cos({span} / {2 * many})"
    fences += [on(f"fence && {cond}", [ring(many, node("(k + 0.5)"), chord, "dk", bay, sl=f"2 * rf * sin({span} / {2 * many}) - 0.09"), ring(many + 1, node("k"), "rf", "dk", post)])]
leaf = lambda way, long, text: [prism(0.03, [[way * 0.03, 0.4], [way * long, 0.4], [way * long, 0.98], [way * 0.03, 0.98]][::way], [0, 0, 0], "enamel_yellow", MID), rod(0.022, [[way * 0.03, 0.1, 0], [way * long, 0.1, 0], [way * long, 1.0, 0], [way * 0.03, 1.0, 0], [way * 0.03, 0.1, 0]], "metal"), *[rod(0.012, [[way * long * u, 0.1, 0], [way * long * u, 0.42, 0]], "metal", lv=NEAR) for u in (0.2, 0.4, 0.6, 0.8)], word(text, 0.17, [way * long / 2, 0.61, 0.02], "enamel_night", r=0.1, lv=NEAR, sides=3)]
GATES = [("0 - 1.3", "rf * cos(gin)", "0", 1, 1.27, "ENTER", "Entrada, folha esquerda", "Way in, left leaf"), ("1.3", "rf * cos(gin)", "0", -1, 1.27, "ENTER", "Entrada, folha direita", "Way in, right leaf"), (f"rf * sin({OUT_AT} - gout)", f"rf * cos({OUT_AT} - gout)", str(OUT_AT), 1, 1.36, "EXIT", "Saída", "Way out")]
gates = on("fence", [turned(f"gate{q}", ring(1, yaw, 0, "dk", leaf(way, long, text), mid=(x, z))) for q, (x, z, yaw, way, long, text, _, _) in enumerate(GATES)])
ways_in = [
    box(2.9, "dk / 2", 0.42, [0, 0, "rf + 0.3"], "tread_bright", MID, hide="bottom"), box(2.9, 0.012, 0.05, [0, "dk / 2 - 0.004", "rf + 0.48"], "enamel_yellow", NEAR), ring(1, OUT_AT, "rf + 0.1", 0, [prism(1.42, [[0, 0], ["dk * 7", 0], ["dk * 7", 0.01], [0, "dk - 0.004"]], [0, 0, 0], "tread_bright", MID, turn=[0, -90, 0]), *[rod(0.024, [[x, "dk", 0.05], [x, "dk + 0.95", 0.05], [x, 0.96, "dk * 7 - 0.05"], [x, 0.02, "dk * 7 - 0.05"]], "metal") for x in (-0.72, 0.72)]])]
PANELS = 8
half_ = R4((180 - HOLD) / PANELS)
PW = f"(2 * rf * sin({half_}))"
over_wall = lambda pts, y: [[f"{PW} * {R4(x)}", R4(y + h)] for x, h in pts]
PALM = [(-0.05, 0), (0.05, 0), (0.12, 0.5), (0.2, 0.98), (0.42, 0.92), (0.62, 0.66), (0.5, 1.02), (0.3, 1.12), (0.5, 1.28), (0.72, 1.24), (0.44, 1.42), (0.2, 1.24), (0.1, 1.46), (-0.16, 1.46), (0.04, 1.22), (-0.2, 1.24), (-0.4, 1.0), (-0.1, 1.08), (0.1, 1.0), (0.02, 0.5)]
scene = [
    prism(0.06, [["-0.5 * " + PW, 0.0], ["0.5 * " + PW, 0.0], *over_wall([(x, 0.55 * h) for x, h in CREST[::-1]], 3.05)], [0, 0, 0], "sea_sky", MID), prism(0.06, [["-0.5 * " + PW, 0.0], ["0.5 * " + PW, 0.0], ["0.5 * " + PW, 3.1], ["-0.5 * " + PW, 3.1]], [0, 0, 0], "sea_sky", FAR), prism(0.02, [[R4(0.42 * x), R4(0.42 * y)] for x, y in oval(16)], [0.3, 2.25, 0.035], "enamel_yellow", MID, when="k % 4 == 1"),
    prism(0.03, acw([(-1.0, 1.1), (1.0, 1.1), (0.7, 1.5), (0.1, 1.66), (-0.5, 1.5)]), [0, 0, 0.04], "sea_sand", MID, when="k % 2 == 0"), prism(0.03, acw(PALM), [-0.2, 1.5, 0.05], "enamel_green", MID, when="k % 2 == 0"),
    *[prism(0.03, [["-0.5 * " + PW, 0.0], ["0.5 * " + PW, 0.0], *over_wall([((x * g), h) for x, h in CREST[::-g]], y)], [0, 0, R4(0.055 + 0.022 * q)], m, MID if q < 1 else NEAR) for q, (y, g, m) in enumerate(((1.12, 1, "sea_blue"), (0.72, -1, "sea_green"), (0.3, 1, "sea_deep")))],
    prism(0.03, [[R4(2.0 * a), R4(2.0 * b)] for a, b in FISH], [0.3, 0.8, 0.09], ["enamel_orange", "enamel_yellow", "enamel_red"], NEAR, pick="k", when="k % 2 == 1"), bulbs([["-0.5 * " + PW, 0.1, 0.1], ["0.5 * " + PW, 0.1, 0.1]], "right", "bulbs_warm")]
SIGN = 3.75  # the foot of the board with the name
sign = [
    prism(0.16, acw([(-3.5, 0.0), (3.5, 0.0), (3.75, 0.5), (3.5, 1.2), (2.2, 1.45), (0.9, 1.62), (-0.9, 1.62), (-2.2, 1.45), (-3.5, 1.2), (-3.75, 0.5)]), [0, SIGN, "0 - rf"], "pb", ALL, round=0.02), prism(0.03, acw([(-3.3, 0.14), (3.3, 0.14), (3.54, 0.52), (3.32, 1.08), (2.16, 1.31), (0.86, 1.48), (-0.86, 1.48), (-2.16, 1.31), (-3.32, 1.08), (-3.54, 0.52)]), [0, SIGN, "0 - rf + 0.09"], "sea_deep", MID),
    word("OCTOPUS", 0.86, [0, SIGN + 0.32, "0 - rf + 0.17"], "opal_lit", r=0.09), bulbs([[R4(x), R4(SIGN + y), "0 - rf + 0.04"] for x, y in ((-3.42, 0.07), (3.42, 0.07))], "right"), bulbs([[x, R4(SIGN + y), "0 - rf + 0.04"] for x, y in ((-3.42, 1.14), (-2.18, 1.38), (-0.88, 1.55), (0.88, 1.55), (2.18, 1.38), (3.42, 1.14))], "right"),
    *[rod(0.07, [[x, "dk", "0 - rf - 0.16"], [x, SIGN + 1.0, "0 - rf - 0.16"]], "metal") for x in (-2.6, 0, 2.6)]]
back = on("back", [
    ring(PANELS, f"{HOLD - 180} + (k + 0.5) * {2 * half_}", f"0 - rf * cos({half_})", "dk", scene), ring(PANELS + 1, f"{HOLD - 180} + k * {2 * half_}", "0 - rf", "dk", [box(0.18, 3.3, 0.16, [0, 0, 0], "pa", MID, hide="bottom"), bulbs([[0, 0.1, 0.04], [0, 3.24, 0.04]], "up", "bulbs_party"), rod(0.035, [[0, 2.4, -0.06], [0, "0 - dk", -0.62]], "metal", lv=NEAR, sides=3)]), sign])
MAST = [rod(0.05, [[0, 0, 0], [0, 5.4, 0]], "metal"), *[q for q in (box(1.2, 0.26, 0.18, [0, 5.32, 0], "graphite", MID, turn=[-24, 0, 0]), box(1.1, 0.2, 0.012, [0, 5.32, -0.095], "lamp_cool", NEAR, turn=[-24, 0, 0]))]]
masts = [ring(1, a, "rf - 0.22", "dk", MAST) for a in ("58", "0 - 82", "112", "0 - 112")]
cabin_ = [prism("dk - 0.004", [[R4(1.24 * x), R4(1.24 * y)] for x, y in oval(16)], ["rf - 1.45", "(dk - 0.004) / 2", "bl - 0.9"], "tread_bright", ALL, turn=[-90, 0, 0]), box(0.9, "dk / 2", 0.34, ["rf - 1.45 + 0.95", 0, "bl - 0.9 + 0.95"], "tread_bright", MID, turn=[0, 45, 0]), cabin]

# ------------------------------------------------------------------ how it moves
SWING, MEAN, WAVE_ = 14, 18, 0.03  # an arm goes so many degrees up and down about so many above its rest; the cam's wave is so many metres long
SLOPE = math.tan(rad(SWING))
CAM = [(WAVE_ * q / 16, WAVE_ * SLOPE / (2 * math.pi) * math.sin(2 * math.pi * q / 16)) for q in range(37)]
ROUND_ = sum(math.dist(p, q) for p, q in zip(CAM[:16], CAM[1:17]))


def rocking(id, base, y, z, part_, carrier, pt, en):
    """Three things for each arm, all about the pin (y, z) of its own frame: it is raised while the ride runs, and rocked by a cam, each arm a little later
    than the one before. The cam is a wave of three centimetres that the pin runs along, turned as the wave slopes; a slide takes back what it goes forward.
    `part_`: which share of the arm's own angle."""
    a, r_ = A("i"), f"(rp + {R4(z)})"
    x0, y0, z0 = f"{r_} * sin({a})", f"yp + {R4(y)}", f"{r_} * cos({a})"
    slope = abs(part_) * SLOPE
    sign_ = 1 if part_ > 0 else -1
    cam = [(d, sign_ * h * abs(part_)) for d, h in CAM]
    long = sum(math.dist(p, q) for p, q in zip(cam[:16], cam[1:17]))
    late = "(i / na)"
    common = {"with": "spin", "each": "na"}
    return [
        dict(id=base + "_up", **common, name=two(pt + " subindo", en + " rising"), kind="hinge", axis=[f"cos({a})", 0, f"0 - sin({a})"], at=[x0, y0, z0], open=f"0 - ({R4(part_)} * {MEAN} + {sign_} * atan2({slope:.5f} * cos(360 * {late}), 1))", seconds=4, on=carrier),
        dict(id=base + "_back", **common, name=two(pt + " na came", en + " on its cam"), kind="slide", axis=[f"sin({a})", 0, f"cos({a})"], open=-WAVE_, seconds=7.5, loop=True, on=base + "_up"),
        dict(id=id, **common, name=two(pt + " subindo e descendo", en + " rising and falling"), kind="track", axis=[0, 1, 0], at=[0, 0, 0], path=[[f"({r_} + {d:.6f}) * sin({a})", f"{y0} + {h:.8f}", f"({r_} + {d:.6f}) * cos({a})"] for d, h in cam], start=f"{0.02 * long:.7f} + {long:.7f} * {late}", span=round(long / 16, 7), open=round(long, 7), seconds=7.5, loop=True, on=base + "_back")]


ride = recipe("octopus_ride", "Octopus", "Market sizes: five arms with a turning cross of four cars for 2 people each, circle of flight 18 m, plot of 22 x 22 m, 6 to 7.4 m high; sizes and motion taken from photographs", ["w", "h", "w"],
    [length("w", "Largura", "Width", 23, 22, 25, "r"), length("h", "Altura do polvo", "Height of the octopus", 7.4, 6.8, 8.6, "y"), choice("paint", "Cores dos carros", "Car colours", "many", ("many", "Várias", "Several"), ("one", "Uma só", "One")), PAINT("one_", "Carros", "Cars", "enamel_turquoise", "paint == 1"), PAINT("octo", "Polvo", "Octopus", "octo_blue"), PAINT("arm", "Braços", "Arms", "enamel_turquoise"), PAINT("metal", "Estrutura", "Structure", "lacquer_white"), PAINT("pa", "Cones e postes", "Cones and posts", "enamel_blue"), PAINT("pb", "Placa e cabine", "Sign and cabin", "enamel_red"), switch("back", "Painel de fundo", "Painted back wall", True), switch("lit", "Lâmpadas", "Bulbs", True), switch("fence", "Grade em volta", "Fence round it", True)],
    [deck, wall, fences, gates, ways_in, back, masts, cabin_, turned("spin", column, octopus), tentacles, turned("eccentric", eccentric), arms, lugs, barrels, plungers, girders, hubs, cars],
    dict(rf="w / 2 - 0.95", dk="0.35", rc="clamp(2.3 - (23 - w) * 0.08, 2.2, 2.3)", ra="rf - clamp(1.4 - (23 - w) * 0.35, 1.05, 1.4) - rc - 0.95", rp="1.75", yp="dk + 1.3", al=f"(ra - rp) / {AL}", na="5", yo=YE, oz="(h - yo) / 3.05", gin="atan2(1.3, sqrt(rf * rf - 1.69))", gout="2 * atan2(0.35, rf)", bl="sqrt((rf + 1.3) * (rf + 1.3) - (rf - 1.45) * (rf - 1.45)) + 0.9"),
    over=0.2, loose=True, clear=dict(front=2),
    moving=[dict(id="spin", name=two("Girar", "Turn"), kind="hinge", axis=[0, 1, 0], at=[0, 0, 0], open=360, seconds=8, loop=True), dict(id="eccentric", **{"with": "spin"}, name=two("Excêntrico", "Eccentric"), kind="hinge", axis=[0, 1, 0], at=[0, 0, 0], open=-360, seconds=7.5, loop=True, on="spin"),
            *rocking("rock", "arm", 0, 0, 1, "spin", "Braço", "Arm"), *rocking("barrel", "strut", PIN[1], PIN[0], 0.5, "spin", "Cilindro", "Strut"), *rocking("plunger", "rod", LUG[1], LUG[0], -0.5, "rock", "Haste", "Strut rod"),
            dict(id="cross", **{"with": "spin"}, name=two("Cruz girando", "Cross turning"), kind="hinge", each="na", axis=[0, 1, 0], at=[f"ra * sin({A('i')})", 0, f"ra * cos({A('i')})"], open=-360, seconds=4.6, loop=True, on="rock"),
            *[dict(id=f"gate{q}", name=two(pt, en), kind="hinge", axis=[0, 1, 0], at=[x, 0, z], open=-88 * way, seconds=1.2, when="fence") for q, (x, z, _, way, _, _, pt, en) in enumerate(GATES)]],
    lights=[dict(at=[f"(rf - 0.8) * sin({a})", 5.4, f"(rf - 0.8) * cos({a})"], lumens=4200, kelvin=4400, when="lit") for a in (58, -82, 112, -112)] + [dict(moves="spin", at=["3.2 * sin(i * 120 + 36)", "yo + 0.6", "3.2 * cos(i * 120 + 36)"], count=3, lumens=2200, kelvin=3400, when="lit"), dict(at=[0, SIGN + 0.8, "2 - rf"], lumens=1800, kelvin=3400, when="lit && back")],
    anchors=[anchor("ride", "sit", [f"ra * sin({A('floor(i / 8)')}) + (rc + (i % 2 == 0 ? 0.3 : -0.3)) * sin({A('floor(i / 8)')} + floor((i % 8) / 2) * 90 + 45)", "yp - 0.45", f"ra * cos({A('floor(i / 8)')}) + (rc + (i % 2 == 0 ? 0.3 : -0.3)) * cos({A('floor(i / 8)')} + floor((i % 8) / 2) * 90 + 45)"], f"{A('floor(i / 8)')} + floor((i % 8) / 2) * 90 + 135", count="8 * na"), anchor("way_in", "stand", [0, "dk", "rf - 0.8"], 180), anchor("operator", "hand", ["rf - 1.75", "dk + 1.05", "bl - 1.35"], 220)],
    facts=[fact("arms", "Braços", "Arms", "na"), fact("seats", "Lugares", "Seats", "8 * na"), fact("flight", "Círculo de voo", "Circle of flight", "2 * (ra + rc + 1)", "m")])

if __name__ == "__main__":
    save(ride)
