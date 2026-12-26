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
AL, RHO, TOP = 4.55, 1.72, 0.85  # from the hinge to the cross, the bend, how far above the hinge the cone begins
far_ = math.hypot(AL - RHO, TOP)
LINE = deg(math.atan2(TOP, AL - RHO)) + deg(math.asin(RHO / far_))  # how steep the straight is
HOOP = [(AL - RHO + RHO * math.cos(rad(a)), TOP + RHO * math.sin(rad(a))) for a in [(LINE + 90) * (1 - q / 13) for q in range(14)]]
HOOP = [(0.0, 0.0), (HOOP[0][0] * 0.5, HOOP[0][1] * 0.5)] + HOOP
way_ = [0.0]
for p, q in zip(HOOP, HOOP[1:]):
    way_.append(way_[-1] + math.dist(p, q))


def hoop(u0, u1):
    """The stretch of the hoop from share u0 to share u1 of its length, as a path."""
    at = lambda u: next(tuple(p[c] + (q[c] - p[c]) * (u * way_[-1] - a) / (b - a) for c in (0, 1)) for p, q, a, b in zip(HOOP, HOOP[1:], way_, way_[1:]) if u * way_[-1] <= b + 1e-9)
    inside = [p for p, w in zip(HOOP, way_) if u0 * way_[-1] + 0.05 < w < u1 * way_[-1] - 0.05]
    return [[0, R4(y), f"{R4(z)} * al" if z else 0] for z, y in [at(u0), *inside, at(u1)]]


WX, WY = 0.21, 0.17  # half the beam's width and half its thickness
BANDS = {"top": lambda n: [[0.06 * n, WY - 0.045], [0.06 * n, WY + 0.015], [-0.06 * n, WY + 0.015], [-0.06 * n, WY - 0.045]], "in": lambda n: [[-0.06 * n, 0.045 - WY], [-0.06 * n, -0.015 - WY], [0.06 * n, -0.015 - WY], [0.06 * n, 0.045 - WY]],
         "right": lambda n: [[WX - 0.045, -0.06 * n], [WX + 0.015, -0.06 * n], [WX + 0.015, 0.06 * n], [WX - 0.045, 0.06 * n]], "left": lambda n: [[0.045 - WX, 0.06 * n], [-0.015 - WX, 0.06 * n], [-0.015 - WX, -0.06 * n], [0.045 - WX, -0.06 * n]]}
band = lambda face, n, u0, u1, m, lv=MID: part("tube", m, lv, (0, 0, 0), points=BANDS[face](n), path=hoop(u0, u1), fit=True, when="lit")
ZE = f"{AL} * al"
CONE = -1.62  # the cross, below the hinge
arm = [
    part("tube", "arm", ALL, (0, 0, 0), points=[[WX, -WY], [WX, WY], [-WX, WY], [-WX, -WY]], path=hoop(0.02, 1)), *[part("tube", "fair_gold", NEAR, (0, 0, 0), points=[[x - 0.02, y - 0.02], [x + 0.02, y - 0.02], [x + 0.02, y + 0.02], [x - 0.02, y + 0.02]], path=hoop(0.03, 1)) for x in (-WX, WX) for y in (-WY, WY)],
    *[band(f, n, a + 0.004, b - 0.004, m) for (a, b, side, top) in ((0.2, 0.44, "bulbs_green", "bulbs_green"), (0.44, 0.7, "bulbs_red", "bulbs_red"), (0.7, 0.99, "bulbs_warm", "bulbs_red")) for f, n, m in (("top", 3, top), ("right", 2, side), ("left", 2, side))], band("in", 2, 0.3, 0.99, "bulbs_white"),
    # the hinge: cheeks, a pin, bolts; the lug of the strut
    *[arm_view(0.05, [(-0.2, -0.16), (0.0, -0.24), (0.3, 0.05), (0.62, 0.5), (0.42, 0.72), (0.1, 0.36), (-0.2, 0.14)], "metal", MID, x=g * 0.245) for g in (1, -1)], prism(0.72, [[R4(0.1 * x), R4(0.1 * y)] for x, y in oval(12)], [0, 0, 0], "steel_brushed", NEAR, turn=[0, 90, 0]),
    # the cone at its end, painted, with a flange at its head and a geared ring at its foot
    prism(0.1, [[R4(0.36 * x), R4(0.32 * y)] for x, y in oval(8)], [0, TOP - 0.02, ZE], "arm", NEAR, turn=[-90, 0, 0], round=0.012), lathe([[0.62, CONE + 0.42], [0.36, TOP - 0.02]], [0, 0, ZE], "pa", ALL), lathe([[0.7, CONE + 0.26], [0.7, CONE + 0.42], [0.58, CONE + 0.46]], [0, 0, ZE], "arm", MID),
    *[q for a in (0, 90, 180, 270) for q in (prism(0.012, [[-0.3, 0], [0.3, 0], [0.18, 1.55], [-0.18, 1.55]], [R4(0.585 * si(a)), CONE + 0.6, f"{ZE} + {R4(0.585 * co(a))}"], "sea_blue", MID, turn=[-6.6, a, 0]), prism(0.02, FISH_ := acw([(-0.2, 0), (-0.12, 0.09), (0.02, 0.13), (0.14, 0.05), (0.24, 0.13), (0.24, -0.13), (0.14, -0.05), (0.02, -0.12), (-0.12, -0.08)]), [R4(0.55 * si(a)), CONE + 1.0, f"{ZE} + {R4(0.55 * co(a))}"], ["enamel_yellow", "enamel_orange", "enamel_pink"], NEAR, turn=[-6.6, a, 0], pick="k"), prism(0.02, star(0.12, 0.45, 5), [R4(0.47 * si(a)), CONE + 1.72, f"{ZE} + {R4(0.47 * co(a))}"], "enamel_yellow", NEAR, turn=[-6.6, a, 0]))],
    *[box(0.07, 0.12, 0.05, [R4(0.7 * si(a)), CONE + 0.28, f"{ZE} + {R4(0.7 * co(a))}"], "steel", NEAR, turn=[0, a, 0]) for a in range(0, 360, 45)],
    # two lamps on the crown of the hoop
    *[box(0.24, 0.18, 0.2, [g * 0.16, TOP + RHO + WY + 0.1, f"{R4(AL - RHO + 0.2)} * al"], "graphite", NEAR, turn=[24, 0, 0]) for g in (1, -1)], *[box(0.2, 0.14, 0.012, [g * 0.16, TOP + RHO + WY + 0.08, f"{R4(AL - RHO + 0.2)} * al + 0.095"], "lamp_cool", NEAR, turn=[24, 0, 0]) for g in (1, -1)], box(0.5, 0.12, 0.12, [0, TOP + RHO + WY - 0.02, f"{R4(AL - RHO + 0.18)} * al"], "graphite", NEAR)]
arms = ring("na", A("k"), "rp", "yp", arm, "rock")

# ------------------------------------------------------------------ a strut: barrel and rod, whose two pins stand equally far from the arm's hinge, so that it turns by half of what the arm turns
REACH = 1.86
PIN, LUG = (REACH * math.cos(rad(134)), REACH * math.sin(rad(134))), (REACH * math.cos(rad(LINE + 8)), REACH * math.sin(rad(LINE + 8)))  # (z, y): on the column, on the arm
span_ = math.dist(PIN, LUG)
on_strut = lambda s: [0, R4(PIN[1] + (LUG[1] - PIN[1]) * s / span_), R4(PIN[0] + (LUG[0] - PIN[0]) * s / span_)]
barrels = ring("na", A("k"), "rp", "yp", [tube(0.1, [on_strut(-0.08), on_strut(1.2)], [0, 0, 0], "metal", MID), tube(0.12, [on_strut(1.1), on_strut(1.22)], [0, 0, 0], "graphite", NEAR), prism(0.34, [[R4(0.09 * x), R4(0.09 * y)] for x, y in oval(10)], on_strut(0), "steel_brushed", NEAR, turn=[0, 90, 0])], "barrel")
plungers = ring("na", A("k"), "rp", "yp", [tube(0.055, [on_strut(1.02), on_strut(span_)], [0, 0, 0], "chrome", MID), prism(0.4, [[R4(0.08 * x), R4(0.08 * y)] for x, y in oval(10)], on_strut(span_), "steel_brushed", NEAR, turn=[0, 90, 0])], "plunger")
lugs = ring("na", A("k"), "rp", "yp", [arm_view(0.05, [(LUG[0] - 0.1, LUG[1] + 0.12), (LUG[0] - 0.14, LUG[1] - 0.05), (LUG[0] - 0.02, LUG[1] - 0.42), (LUG[0] + 0.4, LUG[1] + 0.06), (LUG[0] + 0.08, LUG[1] + 0.14)], "arm", MID, x=g * 0.16) for g in (1, -1)], "rock")

# ------------------------------------------------------------------ the cross under a cone
MIDDLE = (f"ra * sin({A('floor(k / 4)')})", f"ra * cos({A('floor(k / 4)')})")
CROSS = f"yp - {-CONE}"
quarter = lambda parts, r=0: ring("4 * na", f"{A('floor(k / 4)')} + (k % 4) * 90 + 45", r, CROSS, parts, "cross", mid=MIDDLE)
GIRDER = [[0.09, -0.08], [0.09, 0.08], [-0.09, 0.08], [-0.09, -0.08]]
girders = quarter([
    part("tube", "metal", MID, (0, 0, 0), points=GIRDER, path=[[0, 0.02, 0.5], [0, 0.02, "rc + 0.3"]]), bulbs([[0.075, 0.02, 0.76], [0.075, 0.02, "rc - 0.72"]], "right"), bulbs([[-0.075, 0.02, 0.76], [-0.075, 0.02, "rc - 0.72"]], "left"),
    rod(0.014, eased([[-0.24, 0.03, 0.8], [-0.24, 0.03, 1.36], [-0.09, 0.03, 1.46]], 0.1), "chrome", lv=NEAR, sides=4), rod(0.014, eased([[0.24, 0.03, 0.8], [0.24, 0.03, 1.36], [0.09, 0.03, 1.46]], 0.1), "chrome", lv=NEAR, sides=4), rod(0.014, [[-0.24, 0.03, 0.8], [-0.09, 0.03, 0.72]], "chrome", lv=NEAR), rod(0.014, [[0.24, 0.03, 0.8], [0.09, 0.03, 0.72]], "chrome", lv=NEAR),
    *[prism(0.012, [[0, 0.07], [-0.07, 0], [-0.07, -0.05], [0, 0.02], [0.07, -0.05], [0.07, 0]], [0, -0.066, z], "enamel_yellow", NEAR, turn=[90, 0, 0]) for z in (0.86, 1.06, 1.26)], box(1.0, 0.07, 0.16, [0, 0.09, "rc - 0.3"], "graphite", NEAR), box(1.0, 0.07, 0.16, [0, 0.09, "rc + 0.24"], "graphite", NEAR)])
one = lambda parts: ring("na", A("k"), "ra", CROSS, parts, "cross")
hubs = one([
    lathe([[0, -0.1], [0.62, -0.1], [0.72, -0.05], [0.72, 0.14], [0.62, 0.22]], [0, 0, 0], "metal", ALL), bulbs([[R4(0.71 * si(q * 18)), 0.045, R4(0.71 * co(q * 18))] for q in range(21)], "right"),
    flat_on(0.012, [[0.58 * x, 0.58 * y] for x, y in oval(20)], -0.112, "sea_deep", MID), flat_on(0.014, star(0.5, 0.42, 8), -0.126, "enamel_yellow", NEAR), flat_on(0.016, star(0.28, 0.45, 5), -0.142, "enamel_red", NEAR)])

# ------------------------------------------------------------------ a car: a tub with the face of a fish
CX_, CZ_ = 0.74, 0.76  # half its length and half its width
bowed = lambda z: 0.1 * (1 - (z / CZ_) ** 2)


def plan(grow=0.0, front=3, back=2):
    """The outline of a car from above, (x, -z): a bowed nose with soft corners, a square tail."""
    out, r, b = [], 0.3, 0.16
    for cx, cz, q0, q1, rr, n in ((CX_ - r, CZ_ - r, 90, 0, r, front), (CX_ - r, r - CZ_, 0, -90, r, front), (b - CX_, b - CZ_, 270, 180, b, back), (b - CX_, CZ_ - b, 180, 90, b, back)):
        for q in range(n + 1):
            a = rad(q0 + (q1 - q0) * q / n)
            x, z = cx + (rr + grow) * math.cos(a), cz + (rr + grow) * math.sin(a)
            out.append((x + (bowed(z) if x > 0.3 else 0), -z))
        if cx > 0 and cz > 0:
            out.append((CX_ + grow + 0.1, 0.0))
    return acw([(R4(x), R4(y)) for x, y in out])


LIP = lambda y, dip, z1: [[R4(CX_ + 0.02 + bowed(z) - (0.05 if abs(z) > z1 - 0.1 else 0)), R4(y + dip * (1 - (z / z1) ** 2)), R4(z)] for z in [z1 * (1 - q / 4) for q in range(9)]]
tilted = lambda x, y, z: dict(at=[x, y, z], turn=[58, 90, 0])  # a round thing that looks forward and up
nose_disc = lambda r, thick, x, y, z, m, lv=NEAR, n=14: prism(thick, [[R4(r * a), R4(r * b)] for a, b in oval(n)], [x, y, z], m, lv, turn=[-34, 90, 0])
CREAM = "enamel_cream"
car = [
    flat_on(0.06, plan(-0.06, 2, 1), 0.02, "graphite", NEAR), flat_on(0.24, plan(0.025), 0.05, "silver_lacquer", NEAR, round=0.03), flat_on(0.05, plan(0.035), 0.285, "fair_gold", NEAR),
    flat_on(0.44, plan(), 0.32, "car_c", NEAR, round=0.045, holes=[[[-0.56, -0.62], [0.2, -0.62], [0.2, 0.62], [-0.56, 0.62]]]), flat_on(0.72, plan(0, 1, 1), 0.04, "car_c", [1, 1], holes=[[[-0.56, -0.62], [0.2, -0.62], [0.2, 0.62], [-0.56, 0.62]]]), box(0.76, 0.02, 1.24, [-0.18, 0.3, 0], "rubber", MID, hide="bottom left right front back"),
    # the brow with its eyes, the lips
    side_view(1.24, [(0.2, 0.74), (0.74, 0.74), (0.72, 0.84), (0.56, 0.96), (0.34, 1.0), (0.2, 0.98)], "car_c", NEAR, round=0.05), side_view(1.24, [(0.2, 0.74), (0.74, 0.74), (0.5, 0.99), (0.2, 0.99)], "car_c", [1, 1]),
    *[q for g in (1, -1) for q in (nose_disc(0.17, 0.09, 0.66, 0.93, g * 0.37, "chrome", MID, 14), nose_disc(0.135, 0.04, 0.7, 0.955, g * 0.37, "lamp_cool", MID, 12), nose_disc(0.06, 0.02, 0.725, 0.968, g * 0.35, "plastic_black", NEAR, 8))],
    rod(0.05, LIP(0.62, 0.035, 0.6), "lip_red", lv=NEAR, sides=5), rod(0.05, LIP(0.52, -0.06, 0.6), "lip_red", lv=NEAR, sides=5), rod(0.07, [LIP(0.57, 0, 0.55)[q] for q in (0, 4, 8)], "lip_red", lv=[1, 1], sides=4),
    # fins, a tail, a shell on each side
    *[prism(0.03, acw([(0.12, 0.4), (-0.06, 0.62), (-0.34, 0.66), (-0.24, 0.52), (-0.4, 0.42), (-0.22, 0.38), (-0.28, 0.27)]), [0, 0, g * (CZ_ + 0.008)], "fin_c", MID) for g in (1, -1)], side_view(0.05, [(-0.72, 0.5), (-0.98, 0.98), (-0.88, 0.7), (-1.0, 0.36)], "fin_c", NEAR, round=0.012),
    # bench and back, the shell behind it, rails and bar
    side_view(1.16, [(-0.5, 0.33), (0.02, 0.33), (0.02, 0.5), (-0.04, 0.54), (-0.4, 0.49), (-0.5, 0.49)], "leather_black", NEAR, round=0.03), side_view(1.14, [(-0.52, 0.5), (-0.4, 0.49), (-0.54, 1.12), (-0.62, 1.12)], "leather_black", MID, round=0.025), prism(0.08, acw([(-0.68, 0.7), (0.68, 0.7), (0.68, 1.0), (0.6, 1.12), (0.4, 1.17), (-0.4, 1.17), (-0.6, 1.12), (-0.68, 1.0)]), [-0.665, 0, 0], "car_c", MID, turn=[0, 90, 0], round=0.02),
    *[rod(0.018, eased([[-0.6, 0.98, g * 0.66], [-0.5, 1.06, g * 0.69], [0.12, 0.98, g * 0.69], [0.2, 0.75, g * 0.69]], 0.08), "enamel_red", lv=NEAR, sides=4) for g in (1, -1)], rod(0.022, eased([[0.18, 0.78, 0.5], [-0.06, 0.8, 0.5], [-0.06, 0.8, -0.5], [0.18, 0.78, -0.5]], 0.1), "enamel_yellow", lv=NEAR, sides=5), box(0.07, 0.06, 0.8, [-0.06, 0.77, 0], "leather_black", NEAR),
    flat_on(0.7, plan(0, 1, 1), 0.04, "car_c", FAR), box(0.1, 0.42, 1.2, [-0.62, 0.74, 0], "car_c", FAR, hide="bottom left right")]
COLOURS = ["enamel_red", "octo_blue", "enamel_yellow", "enamel_purple", "enamel_green", "enamel_orange"]
FINS = ["enamel_yellow", "enamel_orange", "enamel_red", "enamel_yellow", "enamel_yellow", "octo_blue"]


def painted(parts):
    """Every arm's cars in a colour of their own, or all in one."""
    out = []
    for p in flat_list(parts):
        if p["material"] in ("car_c", "fin_c"):
            many, one_ = (COLOURS, "one_") if p["material"] == "car_c" else (FINS, "enamel_yellow")
            out += [{**p, "material": many, "pick": "floor(k / 4)", "when": "paint == 0"}, {**p, "material": one_, "when": "paint == 1"}]
        else:
            out.append(p)
    return out


cars = ring("4 * na", f"{A('floor(k / 4)')} + (k % 4) * 90 + 45", "rc", f"{CROSS} + 0.1", painted(car), "cross", mid=MIDDLE)
