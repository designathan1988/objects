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
bow = lambda pts: pts
NECK = [(0.6, -0.1), (0.9, -0.1), (0.945, -0.2), (0.93, -0.42), (0.88, -0.66), (0.87, -0.86), (0.93, -1.04), (0.98, -1.2), (0.5, -1.2), (0.62, -1.06), (0.7, -0.88), (0.735, -0.66), (0.745, -0.42), (0.7, -0.24)]
HULL = [(-0.62, -1.68), (0.62, -1.68), (0.84, -1.6), (0.965, -1.42), (0.975, -1.2), (0.86, -1.08), (0.6, -1.12), (0.42, -1.26), (-0.42, -1.26), (-0.6, -1.12), (-0.86, -1.08), (-0.975, -1.2), (-0.965, -1.42), (-0.84, -1.6)]
acw = lambda pts: [list(q) for q in (pts if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1])) > 0 else pts[::-1])]
grown = lambda pts, sx, sy, oy: acw([(R4(x * sx), R4(oy + (y - oy) * sy)) for x, y in pts])
mirror = lambda pts: acw([(-x, y) for x, y in pts])
roof_plan = lambda a, b, r: [[-a, -b, r], [a, -b, r], [a, b, r], [-a, b, r]]
NOSE = acw([(0.5, 0.42), (0.5, -0.42), (0.78, -0.42), (0.9, -0.34), (0.965, -0.18), (0.98, 0.0), (0.965, 0.18), (0.9, 0.34), (0.78, 0.42)])


def cage(z, lv=NEAR):
    """The barred door on one side: a frame, two uprights, three rails, cut from one plate."""
    rows, cols = [(-1.2, -1.0), (-0.96, -0.76), (-0.72, -0.5), (-0.46, -0.22)], [(-0.52, -0.2), (-0.17, 0.17), (0.2, 0.52)]
    return prism(0.022, [[-0.55, -1.24], [0.55, -1.24], [0.64, -0.9], [0.67, -0.18], [-0.67, -0.18], [-0.64, -0.9]], [0, 0, z], "chrome", lv, holes=[[[a, b], [c, b], [c, d], [a, d]] for b, d in rows for a, c in cols])


def seat(x):
    """One of the two shells, looking the way the wheel turns."""
    back = [(-0.3, -1.42), (0.06, -1.46), (0.34, -1.36), (0.36, -1.3), (0.06, -1.36), (-0.14, -1.3), (-0.24, -1.06), (-0.3, -0.72), (-0.33, -0.5), (-0.39, -0.48), (-0.39, -0.7), (-0.35, -1.06)]
    return [prism(0.56, acw([(R4(x + a), b) for a, b in back]), [0, 0, 0], "enamel_yellow", NEAR, round=0.02), prism(0.3, acw([(R4(x + a), b) for a, b in ((-0.34, -0.5), (-0.25, -0.52), (-0.24, -0.32), (-0.33, -0.31))]), [0, 0, 0], "leather_black", NEAR, round=0.015),
            rod(0.016, eased([[x + 0.2, -1.28, -0.3], [x + 0.14, -1.02, -0.24], [x + 0.14, -1.02, 0.24], [x + 0.2, -1.28, 0.3]], 0.08), "enamel_red", lv=NEAR)]


gondola = [
    # the roof board that hangs in the wheel, painted, with a silver lip and a shaft along it
    prism(0.05, roof_plan(0.96, 0.46, 0.12), [0, -0.05, 0], "roof_c", MID, turn=[-90, 0, 0], round=0.012), prism(0.03, roof_plan(0.92, 0.42, 0.1), [0, -0.09, 0], "alu_natural", NEAR, turn=[-90, 0, 0]), rod(0.045, [[-1.02, 0.02, 0], [1.02, 0.02, 0]], "steel", lv=NEAR, sides=6), box(0.16, 0.1, 0.16, ["(k_ == 0 ? -1 : 1) * 0.8", -0.02, 0], "graphite", NEAR, let=dict(k_="0")),
    # swan necks that swell into the ends of the hull
    [prism(0.26, side_(NECK), [0, 0, 0], "hull", NEAR, round=0.05) for side_ in (acw, mirror)], [prism(0.26, side_([(0.6, -0.1), (0.92, -0.1), (0.88, -0.8), (0.97, -1.2), (0.5, -1.2), (0.72, -0.8)]), [0, 0, 0], "hull", [1, 1]) for side_ in (acw, mirror)],
    # the hull: two sides with rounded shoulders, closed noses, a floor
    [prism(0.06, grown(HULL, 1, 1, -1.4), [0, 0, g * 0.415], "hull", NEAR, round=0.025) for g in (1, -1)], [prism(0.05, grown(HULL[:10], 0.93, 0.8, -1.42), [0, 0, g * 0.45], "hull", NEAR, round=0.022) for g in (1, -1)],
    [prism(0.42, NOSE if g > 0 else mirror(NOSE), [0, -1.4, 0], "hull", NEAR, turn=[-90, 0, 0], round=0.04) for g in (1, -1)], prism(0.86, acw([(-0.62, -1.68), (0.62, -1.68), (0.96, -1.45), (0.96, -1.12), (0.55, -1.12), (0.4, -1.3), (-0.4, -1.3), (-0.55, -1.12), (-0.96, -1.12), (-0.96, -1.45)]), [0, 0, 0], "hull", [1, 1]),
    box(1.5, 0.05, 0.84, [0, -1.69, 0], "hull", NEAR, round=0.012), box(1.3, 0.022, 0.05, [0, -1.712, 0], "steel", NEAR), box(1.3, 0.022, 0.05, [0, -1.712, 0.24], "steel", NEAR), box(1.3, 0.022, 0.05, [0, -1.712, -0.24], "steel", NEAR),
    # a coloured line round it, lamps at the ends, the cage, the seats
    [box(1.62, 0.055, 0.012, [0, -1.4, g * 0.478], "roof_c", MID, hide="top bottom left right") for g in (1, -1)], box(0.02, 0.12, 0.48, [-0.985, -1.38, 0], "bulbs_red", MID, fit=True, hide="right top bottom front back"), box(0.02, 0.12, 0.48, [0.985, -1.38, 0], "bulbs_white", MID, fit=True, hide="left top bottom front back"),
    cage(0.47), cage(-0.47), rod(0.014, [[-0.55, -1.2, 0.47], [-0.64, -0.2, 0.47], [0.64, -0.2, 0.47], [0.55, -1.2, 0.47], [-0.55, -1.2, 0.47]], "chrome", lv=[1, 1], sides=3), seat(-0.28), seat(0.36), box(0.9, 0.5, 0.5, [0.0, -1.3, 0], "enamel_yellow", [1, 1], hide="bottom"),
    prism(0.86, acw([(-0.62, -1.68), (0.62, -1.68), (0.96, -1.2), (-0.96, -1.2)]), [0, 0, 0], "hull", FAR), box(1.9, 0.08, 0.9, [0, -0.1, 0], "roof_c", FAR)]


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
SPOKE = [[-0.5 + 1.4, 0], [0, 0]]
low_, high_ = "yw - 0.62", "yw + 0.3"  # where the chords leave the hub
chord = lambda u, low: [0, f"{low_} + (yw - 0.03 - ({low_})) * {u}" if low else f"{high_} + (yw + 0.03 - ({high_})) * {u}", f"0.95 + (rr - 0.95) * {u}"]
ZIG = [chord(R4(0.06 + 0.8 * q / 9), q % 2 == 0) for q in range(10)]
strip = lambda u0, u1, m: bulbs([[0, f"{chord(u0, False)[1]} + 0.035", chord(u0, False)[2]], [0, f"{chord(u1, False)[1]} + 0.035", chord(u1, False)[2]]], "up", m)
circle_ = lambda r, y, face, m, n=48, **k: bulbs([[f"({r}) * {si(q * 360 / n)}", y, f"({r}) * {co(q * 360 / n)}"] for q in range(n)] + [[0, y, r]], face, m, **k)
tie = lambda u, r: lathe([[f"{chord(u, True)[2]} - {r}", f"{chord(u, True)[1]} - {r}"], [f"{chord(u, True)[2]} + {r}", f"{chord(u, True)[1]} - {r}"], [f"{chord(u, True)[2]} + {r}", f"{chord(u, True)[1]} + {r}"], [f"{chord(u, True)[2]} - {r}", f"{chord(u, True)[1]} + {r}"], [f"{chord(u, True)[2]} - {r}", f"{chord(u, True)[1]} - {r}"]], [0, 0, 0], "metal", MID)
spokes = [
    rod(0.05, [chord(0, False), chord(1, False)], "metal", lv=MID, sides=6), rod(0.045, [chord(0, True), chord(1, True)], "metal", lv=MID, sides=6), rod(0.022, ZIG, "metal", lv=NEAR), rod(0.055, [chord(0, False), chord(1, False)], "metal", lv=FAR, sides=3),
    strip(0.05, 0.36, "bulbs_blue"), strip(0.38, 0.68, "bulbs_red"), strip(0.7, 0.96, "bulbs_warm"), box(0.2, 0.22, 0.24, [0, "yw - 0.11", "rr - 0.04"], "metal", NEAR, round=0.012), box(0.05, 0.05, 0.05, [0.115, "yw - 0.03", "rr - 0.04"], "steel", NEAR), box(0.05, 0.05, 0.05, [-0.115, "yw - 0.03", "rr - 0.04"], "steel", NEAR)]
PLATE = "rr * 0.5"
braces = [  # crosses between two spokes, tied by a small plate
    rod(0.018, [["0 - tan(180 / n_) * (0.95 + (rr - 0.95) * 0.45)", chord(0.45, True)[1], chord(0.45, True)[2]], ["tan(180 / n_) * (0.95 + (rr - 0.95) * 0.75)", chord(0.75, True)[1], chord(0.75, True)[2]]], "metal", lv=NEAR, sides=3), rod(0.018, [["tan(180 / n_) * (0.95 + (rr - 0.95) * 0.45)", chord(0.45, True)[1], chord(0.45, True)[2]], ["0 - tan(180 / n_) * (0.95 + (rr - 0.95) * 0.75)", chord(0.75, True)[1], chord(0.75, True)[2]]], "metal", lv=NEAR, sides=3),
    prism(0.014, [[-0.12, 0], [0, -0.12], [0.12, 0], [0, 0.12]], [0, f"{chord(0.585, True)[1]} + 0.012", chord(0.585, True)[2]], "metal", NEAR, turn=[-90, 0, 0])]
lie = lambda pts, y, m, lv=MID, thick=0.012, **k: prism(thick, pts, [0, f"{y} + {R4(thick / 2)}", 0], m, lv, turn=[-90, 0, 0], **k)
CAP = "yw + 0.42"
hub = [
    lathe([[0.72, "yw - 0.8"], [0.98, "yw - 0.78"], [1.0, "yw - 0.6"], [0.8, "yw - 0.52"], [0.74, "yw - 0.1"], [0.86, "yw + 0.12"], [1.0, "yw + 0.2"], [1.02, "yw + 0.38"], [0.98, "yw + 0.42"]], [0, 0, 0], "metal", ALL), cyl(0.99, 0.02, [0, "yw + 0.4", 0], "metal", MID), lathe([[1.02, "yw + 0.36"], [1.09, "yw + 0.38"], [1.11, "yw + 0.43"], [1.06, "yw + 0.47"], [0.98, "yw + 0.46"]], [0, 0, 0], "pa", MID),
    circle_(0.92, CAP, "up", "bulbs_warm", n=36), *[lie(star(r, inner, 10), f"{CAP} + {R4(0.012 + 0.012 * q)}", m, ALL if q < 2 else MID, fit=True, when="lit") for q, (m, r, inner) in enumerate((("bulbs_red", 0.84, 0.58), ("bulbs_warm", 0.66, 0.5), ("bulbs_blue", 0.45, 0.5), ("bulbs_white", 0.22, 0.6)))], cyl(0.05, 0.1, [0, f"{CAP} + 0.04", 0], "chrome", NEAR, top=0.02)]
bolts = [box(0.06, 0.05, 0.06, [0, "yw - 0.84", 0.88], "steel", NEAR), box(0.06, 0.05, 0.06, [0, "yw + 0.17", 0.93], "steel", NEAR)]

# ------------------------------------------------------------------ the boom, its board, its rams
BACK = "yp - 0.36"
girder = [
    side_view(0.86, [[-0.95, "yp - 0.18"], ["bl - 1.1", "yp - 0.42"], ["bl + 0.05", "yp - 0.4"], ["bl + 0.05", "yp + 0.3"], ["bl - 1.1", "yp + 0.32"], [-0.95, "yp + 0.3"]], 0, "boom", ALL, round=0.014),
    side_view(1.0, [[-1.0, "yp - 0.21"], ["bl - 1.1", "yp - 0.455"], ["bl - 0.5", "yp - 0.45"], ["bl - 0.5", "yp - 0.415"], ["bl - 1.1", "yp - 0.42"], [-1.0, "yp - 0.175"]], 0, "boom", NEAR), side_view(1.0, [[-1.0, "yp + 0.295"], ["bl - 0.5", "yp + 0.315"], ["bl - 0.5", "yp + 0.345"], [-1.0, "yp + 0.325"]], 0, "boom", NEAR),
    *[box(0.05, 0.5, 0.05, [g * 0.45, "yp - 0.2", "0.9 + i * (bl - 2.4) / 5"], "boom", NEAR, count=6) for g in (1, -1)],
    cyl(0.44, 0.9, [0, "yp - 0.45", "bl"], "boom", MID, turn=[0, 0, 90], round=0.02), cyl(0.2, 1.56, [0, "yp - 0.78", "bl"], "steel_brushed", MID, turn=[0, 0, 90]),
    # the seat of the wheel: a turntable, its ring of bolts, two motors with their gears, hoses along the girder
    lathe([[0.62, "yp + 0.3"], [0.72, "yp + 0.36"], [0.72, "yw - 1.02"], [0.94, "yw - 1.0"], [0.94, "yw - 0.86"], [0.7, "yw - 0.84"]], [0, 0, 0], "boom", ALL), cyl(0.86, 0.05, [0, "yw - 0.86", 0], "graphite", NEAR),
    *[q for x in (-1, 1) for q in (cyl(0.19, 0.5, [x * 1.0, "yw - 1.62", -0.42], "graphite", MID, round=0.02), cyl(0.23, 0.06, [x * 1.0, "yw - 1.1", -0.42], "steel", NEAR), box(0.42, 0.12, 0.42, [x * 0.86, "yw - 1.02", -0.42], "boom", NEAR, round=0.01))],
    *[tube(0.022, eased([[x, "yp - 0.1", "bl - 0.7"], [x, "yp - 0.1", 0.9], [x, "yw - 1.4", 0.68]], 0.2) if False else [[x, "yp - 0.1", "bl - 0.7"], [x, "yp - 0.1", 1.0], [x * 0.9, "yp + 0.1", 0.8], [x * 0.7, "yw - 1.3", 0.62]], [0, 0, 0], "rubber", NEAR) for x in (-0.5, 0.5)],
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
