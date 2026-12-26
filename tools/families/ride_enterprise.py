"""city.rides, the Enterprise: a spoked wheel of gondolas that spins level and is then lifted on a boom until it stands. Made from photographs.
Frames of the drawing: the hub is at x = 0, z = 0 and everything is moved by `zo` at the end, so that the plot lies about its middle; z looks to the front,
where the boom has its foot. A gondola is drawn about the middle of its hinge: x the way it turns, y up, z away from the hub.
Usage: python tools/families/ride_enterprise.py"""
import math

from lib import *
from parts import on
from ride_chair_swing import S, bulbs, eased, oval, ring, rod, scaled, word

PAINT = lambda id, pt, en, d, when=None: stuff(id, pt, en, d, "paint metal", when)
R4 = lambda x: round(x, 4)
co, si = (lambda a: R4(math.cos(math.radians(a)))), (lambda a: R4(math.sin(math.radians(a))))
turned = lambda id, *parts: [{**p, "moves": id} for p in flat_list(list(parts))]
star = lambda r, inner, tips, first=90: [[R4(r * (1 if q % 2 == 0 else inner) * math.cos(math.radians(first + q * 180 / tips))), R4(r * (1 if q % 2 == 0 else inner) * math.sin(math.radians(first + q * 180 / tips)))] for q in range(2 * tips)]
ANG = "k * 360 / n_"


def shift(*parts):
    """Counted from the hub's axis: every part goes to its place on the plot."""
    return [{**p, "at": [p["at"][0], p["at"][1], f"{p['at'][2]} + zo" if p["at"][2] != 0 else "zo"]} for p in flat_list(list(parts))]


wheel = lambda parts, r=0, y=0, half=False, a=None, many="n_", id="spin", **k: ring(many, a or (f"(k + 0.5) * 360 / n_" if half else ANG), r, y, parts, id, mid=("0", "zo"), **k)
side_view = lambda deep, points, x, m, lv=MID, **k: prism(deep, points, [x, 0, 0], m, lv, turn=[0, -90, 0], **k)  # an outline (z, y) as wide as `deep`
flat_on = lambda thick, points, y, m, lv=MID, z=0, **k: prism(thick, points, [0, f"{y} + {R4(thick / 2)}", z], m, lv, turn=[-90, 0, 0], **k)  # an outline (x, -z) that lies


def row(many, x0, z0, x1, z1, y, parts):
    """Parts set along a straight from (x0, z0) to (x1, z1) in `many` lengths: x runs along it, z to its left when one walks it. `sl` is one length."""
    out = []
    for p in flat_list(parts):
        q, (x, h, z), (tx, ty, tz) = dict(p), p["at"], p.get("turn", [0, 0, 0])
        assert tz == 0
        q["let"] = lets(k="i", dx_=f"({x1}) - ({x0})", dz_=f"({z1}) - ({z0})", sl=f"sqrt(dx_ * dx_ + dz_ * dz_) / ({many})", a_="0 - atan2(dz_, dx_)", sa="sin(a_)", ca="cos(a_)") + p.get("let", [])
        q["at"] = [f"({x0}) + dx_ * (k + 0.5) / ({many}) + ({x}) * ca + ({z}) * sa", f"{y} + {h}", f"({z0}) + dz_ * (k + 0.5) / ({many}) - ({x}) * sa + ({z}) * ca"]
        q["turn"] = [tx, f"a_ + {ty}" if ty != 0 else "a_", 0]
        q["count"] = many
        out.append(q)
    return out


# ------------------------------------------------------------------ a gondola, drawn below its hinge
COLOURS = ["enamel_red", "enamel_yellow", "enamel_blue", "enamel_green", "enamel_orange", "enamel_purple"]
GL, GH = 0.95, 1.7  # half its length, and how far its floor hangs below the hinge
NECK = [(0.6, -0.1), (0.9, -0.1), (0.945, -0.2), (0.93, -0.42), (0.88, -0.66), (0.87, -0.86), (0.93, -1.04), (0.98, -1.2), (0.5, -1.2), (0.62, -1.06), (0.7, -0.88), (0.735, -0.66), (0.745, -0.42), (0.7, -0.24)]
def bend(cx, cy, rx, ry, a0, a1, steps):
    """Points of an arc, from a0 to a1 degrees."""
    return [(R4(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * q / steps))), R4(cy + ry * math.sin(math.radians(a0 + (a1 - a0) * q / steps)))) for q in range(steps + 1)]


HULL = [(-0.6, -1.68), *bend(0.6, -1.3, 0.375, 0.38, -90, 15, 4), (0.82, -1.09), (0.6, -1.13), (0.42, -1.26), (-0.42, -1.26), (-0.6, -1.13), (-0.82, -1.09), *bend(-0.6, -1.3, 0.375, 0.38, 165, 252, 4)]
CHEEK = [(-0.58, -1.62), *bend(0.58, -1.42, 0.3, 0.2, -90, 90, 5), *bend(-0.58, -1.42, 0.3, 0.2, 90, 250, 4)]
acw = lambda pts: [list(q) for q in (pts if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1])) > 0 else pts[::-1])]
grown = lambda pts, sx, sy, oy: acw([(R4(x * sx), R4(oy + (y - oy) * sy)) for x, y in pts])
mirror = lambda pts: acw([(-x, y) for x, y in pts])
roof_plan = lambda a, b, r: [[r - a, -b], [a - r, -b], [R4(a - r * 0.29), R4(r * 0.29 - b)], [a, r - b], [a, b - r], [R4(a - r * 0.29), R4(b - r * 0.29)], [a - r, b], [r - a, b], [R4(r * 0.29 - a), R4(b - r * 0.29)], [-a, b - r], [-a, r - b], [R4(r * 0.29 - a), R4(r * 0.29 - b)]]
NOSE = acw([(0.5, 0.42), (0.5, -0.42), (0.78, -0.42), (0.9, -0.34), (0.965, -0.18), (0.98, 0.0), (0.965, 0.18), (0.9, 0.34), (0.78, 0.42)])


def cage(g):
    """The barred door on one side: a frame, three rails and an upright, bent out a little like a basket, drawn as one bar that never lifts off."""
    rows = [(-1.22, 0.54, 0.455), (-0.98, 0.605, 0.49), (-0.72, 0.65, 0.505), (-0.46, 0.67, 0.495), (-0.2, 0.67, 0.46)]
    at = lambda q, side: [R4(side * rows[q][1]), rows[q][0], g * rows[q][2]]
    return rod(0.0125, [at(q, -1) for q in range(5)] + [at(q, 1) for q in (4, 3, 2, 1, 0)] + [at(0, -1), at(1, -1), at(1, 1), at(2, 1), at(2, -1), at(3, -1), at(3, 1), at(4, 1), at(4, 0), at(2, 0), at(0, 0)], "chrome", lv=NEAR)


def seat(x):
    """One of the two shells, looking the way the wheel turns."""
    back = [(-0.3, -1.42), (0.06, -1.46), (0.34, -1.36), (0.36, -1.3), (0.06, -1.36), (-0.14, -1.3), (-0.24, -1.06), (-0.3, -0.72), (-0.33, -0.5), (-0.39, -0.48), (-0.39, -0.7), (-0.35, -1.06)]
    return [prism(0.56, acw([(R4(x + a), b) for a, b in back]), [0, 0, 0], "enamel_yellow", NEAR, round=0.02),
            rod(0.016, eased([[x + 0.2, -1.28, -0.3], [x + 0.14, -1.02, -0.24], [x + 0.14, -1.02, 0.24], [x + 0.2, -1.28, 0.3]], 0.08), "enamel_red", lv=NEAR)]


gondola = [
    # the roof board that hangs in the wheel, painted, with a silver lip and a shaft along it
    prism(0.05, roof_plan(0.96, 0.46, 0.12), [0, -0.05, 0], "roof_c", MID, turn=[-90, 0, 0], round=0.012), prism(0.03, roof_plan(0.92, 0.42, 0.1), [0, -0.09, 0], "alu_natural", NEAR, turn=[-90, 0, 0]), rod(0.045, [[-1.02, 0.02, 0], [1.02, 0.02, 0]], "steel", lv=NEAR, sides=6),
    # swan necks that swell into the ends of the hull
    [prism(0.26, side_(NECK), [0, 0, 0], "hull", NEAR, round=0.05) for side_ in (acw, mirror)], [prism(0.26, side_([(0.6, -0.1), (0.92, -0.1), (0.88, -0.8), (0.97, -1.2), (0.5, -1.2), (0.72, -0.8)]), [0, 0, 0], "hull", [1, 1]) for side_ in (acw, mirror)],
    # the hull: two sides with rounded shoulders, closed noses, a floor
    [prism(0.06, grown(HULL, 1, 1, -1.4), [0, 0, g * 0.415], "hull", NEAR, round=0.025) for g in (1, -1)], [prism(0.05, CHEEK, [0, 0, g * 0.45], "hull", NEAR, round=0.022) for g in (1, -1)],
    [prism(0.42, NOSE if g > 0 else mirror(NOSE), [0, -1.4, 0], "hull", NEAR, turn=[-90, 0, 0], round=0.04) for g in (1, -1)], prism(0.86, acw([(-0.62, -1.68), (0.62, -1.68), (0.96, -1.45), (0.96, -1.12), (0.55, -1.12), (0.4, -1.3), (-0.4, -1.3), (-0.55, -1.12), (-0.96, -1.12), (-0.96, -1.45)]), [0, 0, 0], "hull", [1, 1]),
    box(1.5, 0.05, 0.84, [0, -1.69, 0], "hull", NEAR), prism(0.03, [[-0.7, -0.28], [0.7, -0.28], [0.7, 0.28], [-0.7, 0.28]], [0, -1.7, 0], "steel_brushed", NEAR, turn=[-90, 0, 0], holes=[[[-0.62, a], [0.62, a], [0.62, a + 0.13], [-0.62, a + 0.13]] for a in (-0.235, -0.065, 0.105)]),
    # a coloured line round it, lamps at the ends, the cage, the seats
    [box(1.62, 0.055, 0.012, [0, -1.4, g * 0.478], "roof_c", MID, hide="top bottom left right") for g in (1, -1)], box(0.02, 0.12, 0.48, [-0.985, -1.38, 0], "bulbs_red", MID, fit=True, hide="right top bottom front back"), box(0.02, 0.12, 0.48, [0.985, -1.38, 0], "bulbs_white", MID, fit=True, hide="left top bottom front back"),
    cage(1), cage(-1), rod(0.014, [[-0.55, -1.2, 0.47], [-0.64, -0.2, 0.47], [0.64, -0.2, 0.47], [0.55, -1.2, 0.47], [-0.55, -1.2, 0.47]], "chrome", lv=[1, 1], sides=3), seat(-0.28), seat(0.36), box(0.9, 0.5, 0.5, [0.0, -1.3, 0], "enamel_yellow", [1, 1], hide="bottom"),
    prism(0.8, [[-0.7, -1.68], [0.7, -1.68], [0.95, -0.1], [-0.95, -0.1]], [0, 0, 0], "hull", FAR, holes=[[[-0.7, -1.2], [0.7, -1.2], [0.76, -0.12], [-0.76, -0.12]]]), box(1.9, 0.08, 0.9, [0, -0.1, 0], "roof_c", FAR, hide="left right")]


def painted(parts):
    """The roof boards and lines: each gondola its own colour, or all one."""
    out = []
    for p in flat_list(parts):
        if p["material"] == "roof_c":
            out += [{**p, "material": COLOURS, "pick": "k", "when": "paint == 0"}, {**p, "material": "one_", "when": "paint == 1"}]
        else:
            out.append(p)
    return out


gondolas = wheel(painted(gondola), "rr", "yw", half=True, id="fly")

# ------------------------------------------------------------------ the wheel: lattice spokes with their lamps, rings, hub
low_, high_ = "yw - 0.62", "yw + 0.3"  # where the chords leave the hub
chord = lambda u, low: [0, f"{low_} + (yw - 0.03 - ({low_})) * {u}" if low else f"{high_} + (yw + 0.03 - ({high_})) * {u}", f"0.95 + (rc - 0.95) * {u}"]
ZIG = [chord(R4(0.06 + 0.8 * q / 9), q % 2 == 0) for q in range(10)]
strip = lambda u0, u1, m: bulbs([[0, f"{chord(u0, False)[1]} + 0.035", chord(u0, False)[2]], [0, f"{chord(u1, False)[1]} + 0.035", chord(u1, False)[2]]], "up", m)
circle_ = lambda r, y, face, m, n=48, **k: bulbs([[f"({r}) * {si(q * 360 / n)}", y, f"({r}) * {co(q * 360 / n)}"] for q in range(n)] + [[0, y, r]], face, m, **k)
tie = lambda u, r: lathe([[f"{chord(u, True)[2]} - {r}", f"{chord(u, True)[1]} - {r}"], [f"{chord(u, True)[2]} + {r}", f"{chord(u, True)[1]} - {r}"], [f"{chord(u, True)[2]} + {r}", f"{chord(u, True)[1]} + {r}"], [f"{chord(u, True)[2]} - {r}", f"{chord(u, True)[1]} + {r}"], [f"{chord(u, True)[2]} - {r}", f"{chord(u, True)[1]} - {r}"]], [0, 0, 0], "metal", MID)
spokes = [
    rod(0.055, [chord(0, False), chord(1, False)], "metal", lv=MID, sides=6), rod(0.05, [chord(0, True), chord(1, True)], "metal", lv=MID, sides=6), rod(0.022, ZIG, "metal", lv=NEAR), rod(0.055, [chord(0, False), chord(1, False)], "metal", lv=FAR, sides=3),
    strip(0.05, 0.36, "bulbs_blue"), strip(0.38, 0.68, "bulbs_red"), strip(0.7, 0.96, "bulbs_warm"), box(0.2, 0.22, 0.24, [0, "yw - 0.11", "rc - 0.04"], "metal", NEAR), box(0.3, 0.06, 0.06, [0, "yw - 0.03", "rc - 0.04"], "steel", NEAR, hide="front back")]
braces = [  # crosses between two spokes, tied by a small plate
    rod(0.018, [["0 - tan(180 / n_) * (0.95 + (rc - 0.95) * 0.45)", chord(0.45, True)[1], chord(0.45, True)[2]], ["tan(180 / n_) * (0.95 + (rc - 0.95) * 0.75)", chord(0.75, True)[1], chord(0.75, True)[2]]], "metal", lv=NEAR, sides=3), rod(0.018, [["tan(180 / n_) * (0.95 + (rc - 0.95) * 0.45)", chord(0.45, True)[1], chord(0.45, True)[2]], ["0 - tan(180 / n_) * (0.95 + (rc - 0.95) * 0.75)", chord(0.75, True)[1], chord(0.75, True)[2]]], "metal", lv=NEAR, sides=3),
    prism(0.014, [[-0.12, 0], [0, -0.12], [0.12, 0], [0, 0.12]], [0, f"{chord(0.585, True)[1]} + 0.012", chord(0.585, True)[2]], "metal", NEAR, turn=[-90, 0, 0])]
lie = lambda pts, y, m, lv=MID, thick=0.012, **k: prism(thick, pts, [0, f"{y} + {R4(thick / 2)}", 0], m, lv, turn=[-90, 0, 0], **k)
CAP = "yw + 0.42"
hub = [
    lathe([[0.72, "yw - 0.8"], [0.98, "yw - 0.78"], [1.0, "yw - 0.6"], [0.8, "yw - 0.52"], [0.74, "yw - 0.1"], [0.86, "yw + 0.12"], [1.0, "yw + 0.2"], [1.02, "yw + 0.38"], [0.98, "yw + 0.42"]], [0, 0, 0], "metal", MID), cyl(1.0, 1.2, [0, "yw - 0.78", 0], "metal", FAR), cyl(0.99, 0.02, [0, "yw + 0.4", 0], "metal", MID), lathe([[1.02, "yw + 0.36"], [1.09, "yw + 0.38"], [1.11, "yw + 0.43"], [1.06, "yw + 0.47"], [0.98, "yw + 0.46"]], [0, 0, 0], "pa", MID),
    circle_(0.92, CAP, "up", "bulbs_warm", n=36), *[lie(star(r, inner, 10), f"{CAP} + {R4(0.012 + 0.012 * q)}", m, ALL if q < 1 else MID, fit=True, when="lit") for q, (m, r, inner) in enumerate((("bulbs_red", 0.84, 0.58), ("bulbs_warm", 0.66, 0.5), ("bulbs_blue", 0.45, 0.5), ("bulbs_white", 0.22, 0.6)))], cyl(0.05, 0.1, [0, f"{CAP} + 0.04", 0], "chrome", NEAR, top=0.02)]
bolts = [box(0.06, 0.05, 0.06, [0, "yw - 0.84", 0.88], "steel", NEAR), box(0.06, 0.05, 0.06, [0, "yw + 0.17", 0.93], "steel", NEAR)]

# ------------------------------------------------------------------ the boom, its board, its rams
girder = [
    side_view(0.86, [[-0.95, "yp - 0.18"], ["bl - 1.1", "yp - 0.42"], ["bl + 0.05", "yp - 0.4"], ["bl + 0.05", "yp + 0.3"], ["bl - 1.1", "yp + 0.32"], [-0.95, "yp + 0.3"]], 0, "boom", ALL, round=0.014),
    side_view(1.0, [[-1.0, "yp - 0.21"], ["bl - 1.1", "yp - 0.455"], ["bl - 0.5", "yp - 0.45"], ["bl - 0.5", "yp - 0.415"], ["bl - 1.1", "yp - 0.42"], [-1.0, "yp - 0.175"]], 0, "boom", NEAR), side_view(1.0, [[-1.0, "yp + 0.295"], ["bl - 0.5", "yp + 0.315"], ["bl - 0.5", "yp + 0.345"], [-1.0, "yp + 0.325"]], 0, "boom", NEAR),
    *[box(0.05, 0.5, 0.05, [g * 0.45, "yp - 0.2", "0.9 + i * (bl - 2.4) / 5"], "boom", NEAR, count=6) for g in (1, -1)],
    *[prism(0.012, [[x - 0.05, "0.12 - bl * 0.5"], [x + 0.05, "0.12 - bl * 0.5"], [x + 0.05, "bl * 0.5 - 0.62"], [x - 0.05, "bl * 0.5 - 0.62"]], [0, "yp - 0.3", "bl * 0.5 - 0.6"], "enamel_cream", MID, turn=["sl_ - 90", 0, 0], let=dict(sl_="atan2(0.24, bl)")) for x in (-0.36, 0.36)],
    prism(0.014, star(0.3, 0.45, 5), [0, "yp - 0.3 - 0.24 * (i * 1.45 + 1.6) / bl", "i * 1.45 + 0.4"], ["enamel_yellow", "enamel_red"], MID, count="floor((bl - 2.4) / 1.45) + 1", pick="i", turn=[-88.5, 0, 0]),
    cyl(0.44, 0.9, [0, "yp - 0.45", "bl"], "boom", MID, turn=[0, 0, 90], round=0.02), cyl(0.2, 1.56, [0, "yp - 0.78", "bl"], "steel_brushed", MID, turn=[0, 0, 90]),
    # the seat of the wheel: a turntable, its ring of bolts, two motors with their gears, hoses along the girder
    lathe([[0.62, "yp + 0.3"], [0.72, "yp + 0.36"], [0.72, "yw - 1.02"], [0.94, "yw - 1.0"], [0.94, "yw - 0.86"], [0.7, "yw - 0.84"]], [0, 0, 0], "boom", ALL), cyl(0.86, 0.05, [0, "yw - 0.86", 0], "graphite", NEAR),
    *[q for x in (-1, 1) for q in (cyl(0.19, 0.5, [x * 1.0, "yw - 1.62", -0.42], "graphite", MID, round=0.02), cyl(0.23, 0.06, [x * 1.0, "yw - 1.1", -0.42], "steel", NEAR), box(0.42, 0.12, 0.42, [x * 0.86, "yw - 1.02", -0.42], "boom", NEAR, round=0.01))],
    *[tube(0.022, [[x, "yp - 0.1", "bl - 0.7"], [x, "yp - 0.1", 1.0], [x * 0.9, "yp + 0.1", 0.8], [x * 0.7, "yw - 1.3", 0.62]], [0, 0, 0], "rubber", NEAR) for x in (-0.5, 0.5)],
    *[box(0.16, 0.18, 0.3, [g * 0.52, "yp - 0.46", "bl - 0.725"], "boom", NEAR) for g in (1, -1)], rod(0.05, [[-0.8, "yp - 0.34", "bl - 0.725"], [0.8, "yp - 0.34", "bl - 0.725"]], "steel", lv=NEAR, sides=6)]
WIDE = 0.84
chevron = lambda w: [[0, 0], [w, -w], [w, 0.24 - w], [0, 0.24], [-w, 0.24 - w], [-w, -w]]
board = [  # lies flush with the deck while the boom is down, and is its painted face when it stands
    flat_on(0.05, [[-WIDE, "0 - bl - 0.2"], [WIDE, "0 - bl - 0.2"], [WIDE, 1.5], [-WIDE, 1.5]], "dk - 0.05", "boom", ALL), flat_on(0.008, [[-WIDE + 0.04, "0 - bl - 0.15"], [WIDE - 0.04, "0 - bl - 0.15"], [WIDE - 0.04, "0 - rr + 1.3"], [0.04 - WIDE, "0 - rr + 1.3"]], "dk", "steel_tread", MID),
    *[bulbs([[x, "dk - 0.05", 1.2], [x, "dk - 0.05", "rr - 1.5"]], "up") for x in (-0.76, 0.76)], prism(0.012, chevron(0.54), [0, "dk + 0.006", "1.75 + 0.36 * i"], ["bulbs_red", "bulbs_warm", "bulbs_blue", "bulbs_white"], MID, count="max(2, floor((rr - 3.4) / 0.36))", pick="i", turn=[-90, 0, 0], fit=True, when="lit"), box(1.2, 0.012, "rr - 2.6", [0, "dk", "rr / 2"], "bulbs_warm", FAR, hide="bottom left right front back", fit=True, when="lit"),
    *[flat_on(0.012, star(r, 0.45, 5), f"dk + {R4(0.006 * q)}", m, NEAR, z=-1.22) for q, (r, m) in enumerate(((0.24, "enamel_yellow"), (0.13, "enamel_red")))]]
RAM = 0.8  # from the boom's pin to either end of a ram; the ram turns by half of what the boom turns
PX, PY, BX, BY = R4(RAM * math.cos(math.radians(25))), R4(RAM * math.sin(math.radians(25))), R4(RAM * math.cos(math.radians(87))), R4(RAM * math.sin(math.radians(87)))
DX, DY = (PX - BX) / (2 * RAM * math.sin(math.radians(31))), (PY - BY) / (2 * RAM * math.sin(math.radians(31)))  # which way a ram points, towards the hub and down
along = lambda x, s: [x, f"yp - {R4(BY + DY * s)}", f"bl - {R4(BX + DX * s)}"]
barrel = [tube(0.1, [along(x, 0.03), along(x, 0.78)], [0, 0, 0], "boom", MID) for x in (-0.7, 0.7)] + [tube(0.115, [along(x, 0.7), along(x, 0.79)], [0, 0, 0], "graphite", NEAR) for x in (-0.7, 0.7)]
plunger = [tube(0.06, [along(x, 0.05), along(x, R4(2 * RAM * math.sin(math.radians(31))))], [0, 0, 0], "chrome", MID) for x in (-0.7, 0.7)]

# ------------------------------------------------------------------ the pit and the boom's foot
PIT = -1.3
HOLE = lambda x, z0, z1: [[-x, f"0 - ({z1})"], [x, f"0 - ({z1})"], [x, z0], [-x, z0]]
cheek = [["bl - 0.62", PIT], ["bl + 0.5", PIT], ["bl + 0.5", PIT + 0.12], ["bl + 0.34", "yp - 0.12"], ["bl + 0.3", "yp + 0.16"], ["bl + 0.14", "yp + 0.31"], ["bl - 0.14", "yp + 0.31"], ["bl - 0.3", "yp + 0.16"], ["bl - 0.34", "yp - 0.12"], ["bl - 0.62", PIT + 0.12]]
pit = [
    prism(0.1, HOLE(1.2, 1.75, "bl + 0.94"), [0, -0.05, 0], "concrete_fair", ALL, turn=[-90, 0, 0], holes=[HOLE(0.9, 1.45, "bl + 0.64")]),
    *[box(0.12, 1.3, "bl + 2.09", [x, PIT, "(bl - 0.81) / 2"], "concrete_dark", MID, joined=True) for x in (-0.96, 0.96)], *[box(1.8, 1.3, 0.12, [0, PIT, z], "concrete_dark", MID, joined=True) for z in ("bl + 0.7", -1.51)], box(2.04, 0.1, "bl + 2.34", [0, PIT - 0.1, "(bl - 0.81) / 2"], "concrete_dark", MID),
    *[side_view(0.09, cheek, x, "boom", MID, round=0.008) for x in (-0.52, 0.52)], *[cyl(0.24, 0.1, [x, "yp - 0.05", "bl"], "steel_brushed", NEAR, turn=[0, 0, 90], round=0.01) for x in (-0.6, 0.6)], *[box(0.2, 0.34, 0.24, [x, PIT, f"bl - {BX}"], "boom", NEAR) for x in (-0.7, 0.7)], box(1.7, 0.1, 0.3, [0, PIT, "bl - 0.7"], "graphite", NEAR), box(0.7, 0.5, 0.9, [0, PIT, "bl - 3"], "machine_grey", NEAR, round=0.02)]

# ------------------------------------------------------------------ the deck, low enough to walk on to, and what stands round it
ARC = 24
OUT = lambda g=0.0: [(f"0 - (rf - 1 + {g})", f"zf + {g}"), (f"rf - 1 + {g}", f"zf + {g}"), (f"rf + {g}", f"zf - 1 + {g}"), *[(f"(rf + {g}) * {si(a)}", f"(rf + {g}) * {co(a)}") for a in [90 + 180 * q / ARC for q in range(ARC + 1)]], (f"0 - (rf + {g})", f"zf - 1 + {g}")]
edge = lambda y, g=0.0: [[x, y, z] for x, z in OUT(g) + OUT(g)[:1]]
GAP_ = lambda r: f"atan2(0.92, sqrt(({r}) * ({r}) - 0.8464))"  # half the angle that the slot takes out of a ring painted on the deck
ringed = lambda r, w, y, m, lv=NEAR: lathe([[f"{r} + {w}", y], [f"{r} - {w}", y]], [0, 0, 0], m, lv, sweep=f"360 - 2 * {GAP_(f'{r} - {w}')}", turn=[0, f"270 + {GAP_(f'{r} - {w}')}", 0])
deck = [
    prism("dk - 0.002", [[x, f"0 - ({z})"] for x, z in OUT(0.12)], [0, "(dk - 0.002) / 2", 0], "tread_bright", ALL, turn=[-90, 0, 0], holes=[HOLE(0.87, 1.53, "bl + 0.64")]), bulbs(edge("dk - 0.06", 0.12), "right"), rod(0.03, edge("dk - 0.02", 0.15), "pa", lv=NEAR),
    ringed("rr + 0.78", 0.05, "dk + 0.003", "enamel_yellow", MID), ringed("rr - 0.78", 0.05, "dk + 0.003", "enamel_yellow", MID), ringed("rr * 0.55", 0.24, "dk + 0.002", "pb", MID), ringed("rr * 0.55 - 0.4", 0.07, "dk + 0.002", "pa", NEAR),
    ring(12, "k * 30 + 15", "rr * 0.72", "dk", [prism(0.006, star(0.3, 0.45, 5), [0, 0.003, 0], ["enamel_yellow", "enamel_cream"], NEAR, turn=[-90, 0, 0], pick="k")]),
    # steps and a ramp at the two gates
    box(2.7, "dk / 2", 0.4, [4.4, 0, "zf + 0.32"], "tread_bright", MID, hide="bottom"), box(2.7, 0.012, 0.05, [4.4, "dk / 2 - 0.004", "zf + 0.49"], "enamel_yellow", NEAR), side_view(1.3, [["zf + 0.1", 0], ["zf + 0.55 + dk * 4", 0], ["zf + 0.55 + dk * 4", 0.008], ["zf + 0.1", "dk - 0.004"]], -1.2, "tread_bright", MID)]
BAR = lambda bars, top=0.98, low=0.14: [[f"sl * {R4((q // 2 + 0.5) / bars - 0.5)}", low if (q + 1) // 2 % 2 == 0 else top, 0] for q in range(2 * bars)]
fence_bay = [
    rod(0.012, BAR(8), "metal", lv=NEAR), rod(0.014, BAR(5), "metal", lv=[1, 1], sides=3), rod(0.026, [["0 - sl / 2", 1.04, 0], ["sl / 2", 1.04, 0]], "pb", lv=MID), rod(0.016, [["0 - sl / 2", 0.12, 0], ["sl / 2", 0.12, 0]], "metal", lv=NEAR), box("sl", 0.5, 0.02, [0, 0.45, 0], "pb", FAR, hide="top bottom left right"),
    box(0.09, 1.12, 0.09, ["0 - sl / 2", 0, 0], "metal", MID, hide="bottom"), box(0.12, 0.48, 0.02, ["0 - sl / 2", 0.5, 0.056], "bulbs_red", MID, fit=True, when="lit", hide="back left right top bottom"), box(0.15, 0.03, 0.15, ["0 - sl / 2", 1.12, 0], "pa", NEAR)]
runs = [("0 - rf + 1", "zf", -1.9, "zf", 3), (-0.5, "zf", 3.1, "zf", 2), (5.7, "zf", "rf - 1", "zf", 1), ("rf - 1", "zf", "rf", "zf - 1", 1), ("rf", "zf - 1", "rf", 0, 6), ("0 - rf", 0, "0 - rf", "zf - 1", 6), ("0 - rf", "zf - 1", "1 - rf", "zf", 1)]
leaf = lambda way, long, text: [rod(0.012, [[way * (0.06 + (long - 0.12) * (q // 2) / 7), 0.14 if (q + 1) // 2 % 2 == 0 else 0.98, 0] for q in range(16)], "enamel_yellow", lv=NEAR), rod(0.022, [[way * 0.03, 0.1, 0], [way * long, 0.1, 0], [way * long, 1.02, 0], [way * 0.03, 1.02, 0], [way * 0.03, 0.1, 0]], "enamel_yellow"), box(0.5, 0.24, 0.05, [way * long / 2, 0.5, 0], "pa", MID), word(text, 0.092, [way * long / 2, 0.575, 0.028], "enamel_cream", r=0.09, lv=NEAR, sides=3)]
GATES = [(3.12, 1, 1.24, "Entrada, folha esquerda", "Way in, left leaf"), (5.68, -1, 1.24, "Entrada, folha direita", "Way in, right leaf"), (-1.88, 1, 1.32, "Saída", "Way out")]


def lintel(text, x, wide):
    """A board over a gate: its word between two posts, lamps along it."""
    return [*[box(0.1, 2.75, 0.1, [R4(x + g * (wide / 2 + 0.06)), "dk", "zf"], "metal", MID, round=0.008) for g in (1, -1)], prism(0.1, [[-wide / 2 - 0.2, 0], [wide / 2 + 0.2, 0], [wide / 2 + 0.2, 0.46], [wide / 2 - 0.1, 0.6], [0.1 - wide / 2, 0.6], [-wide / 2 - 0.2, 0.46]], [x, "dk + 2.42", "zf"], "pb", MID, round=0.012),
            word(text, min(0.24, (wide - 0.1) / 6.2), [x, "dk + 2.58", "zf + 0.058"], "opal_lit", lv=NEAR), bulbs([[R4(x - wide / 2 - 0.14), "dk + 2.42", "zf"], [R4(x + wide / 2 + 0.14), "dk + 2.42", "zf"]], "down")]


fences = on("fence", [
    ring(10, "99 + k * 18", f"rf * {co(9)}", "dk", [{**p, "let": lets(sl=f"2 * rf * {si(9)}") + p.get("let", [])} for p in fence_bay]), *[row(many, x0, z0, x1, z1, "dk", fence_bay) for x0, z0, x1, z1, many in runs],
    *[{**p, "moves": f"gate{q}"} for q, (x, way, long, _, _) in enumerate(GATES) for p in flat_list([{**p, "at": [f"{x} + {p['at'][0]}", f"dk + {p['at'][1]}", f"zf + {p['at'][2]}" if p["at"][2] else "zf"]} for p in flat_list(leaf(way, long, "EXIT" if q == 2 else "ENTER"))])],
    lintel("ENTER", 4.4, 2.6), lintel("EXIT", -1.2, 1.4)])

# the operator's cabin: eight sides, glass above, a domed roof
CX, CZ = "(rf - 1.45)", "(bl - 0.9)"
hut = lambda parts, r, y: ring(8, "k * 45", r, y, parts, mid=(CX, CZ))
octagon = lambda r: [[R4(r * 1.0824 * co(22.5 + q * 45)), R4(r * 1.0824 * si(22.5 + q * 45))] for q in range(8)]
solid = lambda r, y, tall, m, lv=MID: prism(tall, octagon(r), [CX, f"{y} + {R4(tall / 2)}", CZ], m, lv, turn=[-90, 0, 0])
cabin = [
    solid(0.98, "dk", 0.1, "graphite"), hut([box(0.74, 0.84, 0.04, [0, 0.1, 0], "pb", MID, when="k != 1"), box(0.6, 0.06, 0.012, [0, 0.66, 0.026], "pa", NEAR, when="k != 1"), prism(0.012, star(0.17, 0.45, 5), [0, 0.38, 0.026], "enamel_yellow", NEAR, when="k != 1"), box(0.72, 0.98, 0.012, [0, 0.96, 0], "glass", MID, when="k != 1", hide="left right top bottom"), box(0.7, 1.86, 0.04, [0, 0.1, 0], "enamel_cream", MID, when="k == 1"), box(0.44, 0.7, 0.012, [0, 1.1, 0.026], "glass_smoke", NEAR, when="k == 1"), box(0.03, 0.16, 0.05, [0.27, 0.98, 0.04], "chrome", NEAR, when="k == 1"), box(0.8, 0.26, 0.06, [0, 1.94, 0], "enamel_cream", MID)], 0.93, "dk"),
    ring(8, "(k + 0.5) * 45", 0.985, "dk", [box(0.09, 2.1, 0.09, [0, 0.1, 0], "metal", MID, hide="top bottom")], mid=(CX, CZ)), lathe([[1.14, 0], [1.16, 0.06], [1.0, 0.24], [0.7, 0.42], [0.34, 0.53], [0, 0.56]], [CX, "dk + 2.2", CZ], "pa", ALL), lathe([[0.9, 0.0], [1.14, 0]], [CX, "dk + 2.2", CZ], "enamel_cream", NEAR),
    [{**p, "at": [CX, 0, CZ]} for p in [circle_("1.15", "dk + 2.2", "right", "bulbs_warm", n=24)]], lathe([[0.05, 0], [0.12, 0.08], [0.12, 0.2], [0.05, 0.28], [0, 0.29]], [CX, "dk + 2.74", CZ], "signal_red", NEAR), solid(0.9, "dk", 2.2, "glass_smoke", FAR),
    box(1.0, 0.05, 0.5, [f"{CX} - 0.3", "dk + 0.9", f"{CZ} - 0.45"], "enamel_cream", NEAR, turn=[0, 40, 0]), box(0.7, 0.1, 0.32, [f"{CX} - 0.3", "dk + 0.95", f"{CZ} - 0.45"], "graphite", NEAR, turn=[0, 40, 0], taper=0.8), *[box(0.05, 0.02, 0.05, [f"{CX} - {R4(0.3 + 0.2 - 0.14 * q)}", "dk + 1.05", f"{CZ} - {R4(0.45 - 0.12 * (q - 1.5))}"], m, NEAR) for q, m in enumerate(("signal_green", "signal_amber", "signal_red", "neon_blue"))], cyl(0.17, 0.05, [CX, "dk + 0.62", CZ], "leather_black", NEAR, round=0.01), rod(0.03, [[CX, "dk + 0.1", CZ], [CX, "dk + 0.62", CZ]], "steel", lv=NEAR, sides=6)]

# masts with two lamps each
mast = lambda x, z: [rod(0.055, [[x, "dk", z], [x, 5.6, z]], "metal", sides=6), box(0.3, 0.03, 0.3, [x, "dk", z], "graphite", NEAR), rod(0.03, [[f"{x} - 0.42", 5.5, z], [f"{x} + 0.42", 5.5, z]], "metal", lv=NEAR), *[q for g in (1, -1) for q in (box(0.38, 0.26, 0.2, [f"{x} + {g * 0.4}", 5.5, z], "graphite", MID, turn=["fl_", 0, 0], let=dict(fl_=f"({z}) > 0 ? 200 : -20"), round=0.012), box(0.34, 0.22, 0.012, [f"{x} + {g * 0.4}", 5.52, f"{z} + (({z}) > 0 ? -0.1 : 0.1)"], "lamp_cool", NEAR, turn=["fl_", 0, 0], let=dict(fl_=f"({z}) > 0 ? 200 : -20")))]]
MASTS = [("rf - 0.6", "zf - 0.6 + 0.1"), ("0 - (rf - 0.6)", "zf - 0.6 + 0.1"), (f"(rf - 0.02) * {si(126)}", f"(rf - 0.02) * {co(126)}"), (f"0 - (rf - 0.02) * {si(126)}", f"(rf - 0.02) * {co(126)}")]

# the sign: a planet with its ring of lamps, stars, and the ride's name across it
SX, SY = "(1.1 - rf + 2.45)", "(h - 1.5)"
sign = [
    *[rod(0.09, [[f"{SX} + {x}", "dk", "zf - 0.24"], [f"{SX} + {x}", f"{SY} - 0.3", "zf - 0.24"]], "metal", sides=6) for x in (-1.5, 1.5)], *[box(0.4, 0.04, 0.4, [f"{SX} + {x}", "dk", "zf - 0.24"], "graphite", NEAR) for x in (-1.5, 1.5)], *[rod(0.05, [[f"{SX} + {x}", "dk + 0.05", "zf - 0.72"], [f"{SX} + {x}", f"{SY} * 0.62", "zf - 0.3"]], "metal", lv=NEAR) for x in (-1.5, 1.5)],
    *[{**p, "at": [SX, f"{SY} + {p['at'][1]}", f"zf - 0.12 + {p['at'][2]}"]} for p in flat_list([
        prism(0.16, [[1.42 * x, 1.42 * y] for x, y in oval(40)], [0, 0, 0], "pb", ALL, round=0.02), prism(0.02, [[R4(1.24 * x), R4(1.24 * y)] for x, y in oval(36)], [0, 0, 0.09], "enamel_night", MID), part("tube", "bulbs_warm", MID, (0, 0, 0.09), points=[[0, 0.06], [-0.05, 0.06], [-0.05, -0.06], [0, -0.06]], path=[[R4(1.33 * si(q * 10)), R4(1.33 * co(q * 10)), 0] for q in range(37)], fit=True, when="lit"),
        *[prism(0.016, [[R4(x + a), R4(y + b)] for a, b in star(r_, 0.4, 4 + q % 2)], [0, 0, 0.105], m, MID if q < 3 else NEAR) for q, (x, y, r_, m) in enumerate(((-0.72, 0.72, 0.24, "enamel_yellow"), (0.66, 0.82, 0.16, "enamel_cream"), (0.4, -0.88, 0.2, "enamel_yellow"), (-0.5, -0.86, 0.12, "enamel_cream"), (0.02, 1.02, 0.1, "enamel_cream"), (-1.0, 0.45, 0.09, "enamel_cream")))],
        prism(0.02, [[R4(0.55 * x + 0.1), R4(0.55 * y + 0.62)] for x, y in oval(24)][0:13] + [], [0, 0, 0.105], "enamel_orange", NEAR),
        # the board with the name
        prism(0.14, [[-2.4, -0.36], [2.3, -0.36], [2.55, 0.0], [2.3, 0.44], [-2.4, 0.44], [-2.2, 0.04]], [0, 0, 0.14], "pa", ALL, round=0.014), prism(0.02, [[-2.18, -0.26], [2.24, -0.26], [2.42, 0.0], [2.24, 0.34], [-2.18, 0.34], [-2.04, 0.04]], [0, 0, 0.22], "enamel_cream", MID), word("ENTERPRISE", 0.42, [0.06, -0.17, 0.245], "enamel_blue", r=0.095),
        bulbs([[-2.26, -0.31, 0.2], [2.2, -0.31, 0.2]], "right"), bulbs([[-2.26, 0.39, 0.2], [2.2, 0.39, 0.2]], "right")])]]

ride = recipe("enterprise", "Enterprise", "Market sizes: wheel of 15 m with 20 gondolas for 2 people, 18.4 m high with the boom raised, plot of 21.7 x 18.4 m, boom that turns up to 90 degrees, about 13 turns per minute", ["w", "h", "dd"],
    [length("w", "Largura com a grade", "Width with its fence", 19, 16.5, 20.6, "r"), length("h", "Altura da placa", "Height of the sign", 6.4, 5.9, 8, "y"), choice("paint", "Cores das gôndolas", "Gondola colours", "many", ("many", "Várias", "Several"), ("one", "Uma só", "One")), PAINT("one_", "Gôndolas", "Gondolas", "enamel_turquoise", "paint == 1"), PAINT("hull", "Corpo das gôndolas", "Gondola bodies", "silver_lacquer"), PAINT("metal", "Roda e grade", "Wheel and rails", "lacquer_white"), PAINT("boom", "Lança", "Boom", "enamel_blue"), PAINT("pa", "Placas", "Signs", "enamel_red"), PAINT("pb", "Placas, segunda cor", "Signs, second colour", "enamel_blue"), switch("lit", "Lâmpadas", "Bulbs", True), switch("fence", "Grade em volta", "Fence round it", True)],
    [shift(pit, deck, fences, cabin, [mast(x, z) for x, z in MASTS], sign), turned("boom", shift(girder, board)), turned("ram", shift(barrel)), turned("rod_", shift(plunger)),
     turned("spin", shift(hub, tie(0.45, 0.03), tie(0.75, 0.03), circle_("0.95 + (rc - 0.95) * 0.69", f"{chord(0.69, False)[1]} + 0.05", "up", "bulbs_white", n=60), circle_("0.95 + (rc - 0.95) * 0.37", f"{chord(0.37, False)[1]} + 0.05", "up", "bulbs_pink", n=48))),
     wheel(spokes), wheel(braces, half=True), wheel(bolts, a="k * 30", many="12"), gondolas],
    dict(rf="w / 2 - 0.25", rr="rf - 2.35", n_="clamp(2 * floor(pi * rr / 2.15), 16, 20)", rc="rr / cos(180 / n_)", dk="0.16", yp="-0.35", yw="dk + 0.26 + 1.72", bl="rr + 3.7", zf="bl + yw - yp + 1.4", dd="rf + zf + 1.55", zo="(rf + 0.25 - zf - 1.3) / 2"),
    cut=dict(w=1.8, d="dd"), clear=dict(front=2), below=1.4, over=0.12, loose=True,
    moving=[dict(id="spin", name=two("Girar", "Turn"), kind="hinge", axis=[0, 1, 0], at=[0, 0, "zo"], open=360, seconds=4.6, loop=True, on="boom"), dict(id="fly", **{"with": "spin"}, name=two("Gôndolas para fora", "Gondolas swinging out"), kind="hinge", each="n_", axis=["cos((i + 0.5) * 360 / n_)", 0, "0 - sin((i + 0.5) * 360 / n_)"], at=["rr * sin((i + 0.5) * 360 / n_)", "yw", "rr * cos((i + 0.5) * 360 / n_) + zo"], open=-88, seconds=5, on="spin"),
            dict(id="boom", **{"with": "spin"}, name=two("Lança", "Boom"), kind="hinge", axis=[1, 0, 0], at=[0, "yp", "bl + zo"], open=87, seconds=14), dict(id="ram", **{"with": "spin"}, name=two("Cilindros", "Rams"), kind="hinge", axis=[1, 0, 0], at=[0, f"yp - {BY}", f"bl - {BX} + zo"], open=43.5, seconds=14), dict(id="rod_", **{"with": "spin"}, name=two("Hastes", "Ram rods"), kind="hinge", axis=[1, 0, 0], at=[0, f"yp - {PY}", f"bl - {PX} + zo"], open=-43.5, seconds=14, on="boom"),
            *[dict(id=f"gate{q}", name=two(pt, en), kind="hinge", axis=[0, 1, 0], at=[x, 0, "zf + zo"], open=-88 * way, seconds=1.2, when="fence") for q, (x, way, _, pt, en) in enumerate(GATES)]],
    lights=[dict(moves="spin", at=["rr * 0.95 * sin(i * 90 + 20)", "yw + 2.4", "rr * 0.95 * cos(i * 90 + 20) + zo"], count=4, lumens=3600, kelvin=3400, when="lit"), dict(at=["(i == 0 ? 1 : -1) * (rf - 1.2)", 5.3, "zf - 1.2 + zo"], count=2, lumens=5200, kelvin=4200, when="lit"), dict(at=["(i == 0 ? 1 : -1) * (rf - 1.4) * 0.8", 5.3, "0 - (rf - 1.4) * 0.6 + zo"], count=2, lumens=4200, kelvin=4200, when="lit"), dict(at=[f"{SX}", f"{SY} + 0.4", "zf + 1.6 + zo"], lumens=1400, kelvin=3200, when="lit")],
    anchors=[anchor("ride", "sit", ["rr * sin((floor(i / 2) + 0.5) * 360 / n_)", "yw - 1.3", "rr * cos((floor(i / 2) + 0.5) * 360 / n_) + zo"], "(floor(i / 2) + 0.5) * 360 / n_ + 90", count="2 * n_"), anchor("way_in", "stand", [4.4, "dk", "zf - 1 + zo"], 180), anchor("operator", "hand", [f"{CX} - 0.3", "dk + 1.05", f"{CZ} - 0.45 + zo"], 220)],
    facts=[fact("gondolas", "Gôndolas", "Gondolas", "n_"), fact("seats", "Lugares", "Seats", "2 * n_"), fact("top", "Altura com a lança erguida", "Height with the boom up", "yp + bl + rr + 1.74", "m")])

if __name__ == "__main__":
    save(ride)
