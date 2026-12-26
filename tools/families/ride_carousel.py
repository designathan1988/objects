"""city.rides, the carousel ("carrossel"): gallopers three abreast on twisted brass poles, each hung from the throw of a crank, under a round lettered board.
Made from photographs of travelling gallopers. Usage: python tools/families/ride_carousel.py
A horse is drawn from its side (x towards its tail, y up, z towards its near flank), its pole at x = 0."""
import math

from lib import *
from parts import on
from ride_chair_swing import R4, bulbs, circle, co, leafwork, oval, ring, rod, scaled, si
from ride_letters import letter, plate, spread

PAINT = lambda id, pt, en, d, when=None: stuff(id, pt, en, d, "paint metal", when)
TARP = lambda id, pt, en, d: stuff(id, pt, en, d, "tarp")
spins = lambda *parts: [{**p, "moves": "spin"} for p in flat_list(list(parts))]


# ------------------------------------------------------------------ the horse
def limb(*spine):
    """The outline of a leg, a neck or a tail from its middle line: points (x, y, how thick there)."""
    left, right = [], []
    for k, (x, y, t) in enumerate(spine):
        (ax, ay, _), (bx, by, _) = spine[max(k - 1, 0)], spine[min(k + 1, len(spine) - 1)]
        l = math.hypot(bx - ax, by - ay)
        nx, ny = (ay - by) / l * t / 2, (bx - ax) / l * t / 2
        left.append([R4(x + nx), R4(y + ny)])
        right.append([R4(x - nx), R4(y - ny)])
    out = right + left[::-1]
    return out if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(out, out[1:] + out[:1])) > 0 else out[::-1]


def evened(points, n):
    """The same shape as a smooth closed line through its points, told again by `n` of them at even steps: a soft edge can then be wide without folding over."""
    many, fine = len(points), []
    for k in range(many):
        a, b, c, d = (points[(k + q) % many] for q in (-1, 0, 1, 2))
        fine += [tuple(0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)) for t in (q / 12 for q in range(12))]
    steps = [math.dist(p, q) for p, q in zip(fine, fine[1:] + fine[:1])]
    whole, out, run, k = sum(steps), [], 0, 0
    for q in range(n):
        while run + steps[k] < whole * q / n:
            run += steps[k]
            k += 1
        t = (whole * q / n - run) / steps[k]
        (ax, ay), (bx, by) = fine[k], fine[(k + 1) % len(fine)]
        out.append([R4(ax + (bx - ax) * t), R4(ay + (by - ay) * t)])
    return out


BODY = [[-0.385, 0.08], [-0.33, -0.11], [-0.17, -0.22], [0.05, -0.255], [0.32, -0.205], [0.68, -0.185], [0.815, -0.05], [0.81, 0.12], [0.68, 0.235], [0.5, 0.225], [0.22, 0.175], [-0.12, 0.285], [-0.3, 0.25]]
BULGE = [[-0.335, 0.05], [-0.27, -0.12], [-0.08, -0.2], [0.2, -0.2], [0.42, -0.14], [0.6, -0.165], [0.74, -0.13], [0.775, 0.02], [0.7, 0.16], [0.52, 0.185], [0.18, 0.135], [-0.14, 0.23]]
NECK = [[-0.365, 0.0], [-0.2, -0.1], [0.05, 0.12], [0.07, 0.3], [-0.01, 0.52], [-0.11, 0.69], [-0.22, 0.73], [-0.33, 0.58], [-0.375, 0.26]]
HEAD = [[-0.19, 0.69], [-0.255, 0.755], [-0.36, 0.72], [-0.47, 0.6], [-0.585, 0.525], [-0.62, 0.475], [-0.585, 0.43], [-0.57, 0.375], [-0.51, 0.345], [-0.39, 0.38], [-0.27, 0.42], [-0.18, 0.55]]
MOUTH = [[-0.455, 0.44], [-0.6, 0.432], [-0.58, 0.4], [-0.5, 0.415]]
MANE = [[-0.23, 0.8], [-0.25, 0.66], [-0.155, 0.62], [-0.19, 0.49], [-0.1, 0.48], [-0.13, 0.35], [-0.045, 0.34], [-0.05, 0.2], [0.09, 0.2], [0.115, 0.31], [0.07, 0.5], [-0.01, 0.62], [-0.05, 0.73], [-0.13, 0.78]]
TAIL = [[0.77, 0.17], [0.79, 0.06], [0.89, 0.0], [0.91, -0.25], [0.95, -0.17], [1.0, -0.34], [1.02, -0.18], [1.08, -0.2], [1.04, 0.0], [0.93, 0.16]]
FORE = [limb((-0.16, -0.08, 0.22), (-0.37, -0.19, 0.125), (-0.58, -0.28, 0.075), (-0.71, -0.44, 0.062)), limb((-0.14, -0.1, 0.22), (-0.3, -0.26, 0.125), (-0.47, -0.39, 0.075), (-0.57, -0.555, 0.062))]
HIND = [limb((0.58, -0.02, 0.32), (0.75, -0.19, 0.14), (0.9, -0.31, 0.078), (0.985, -0.46, 0.062)), limb((0.56, -0.02, 0.32), (0.67, -0.24, 0.14), (0.79, -0.4, 0.078), (0.86, -0.555, 0.062))]
HOOVES = [limb((-0.705, -0.43, 0.075), (-0.76, -0.525, 0.105)), limb((-0.565, -0.54, 0.075), (-0.615, -0.64, 0.105)), limb((0.98, -0.445, 0.075), (1.035, -0.54, 0.105)), limb((0.855, -0.54, 0.075), (0.905, -0.64, 0.105))]
CLOTH = [[-0.1, 0.3], [-0.13, 0.12], [-0.1, -0.06], [0.0, -0.13], [0.16, -0.1], [0.31, -0.14], [0.45, -0.08], [0.51, 0.245], [0.24, 0.19]]
SADDLE = [[-0.05, 0.32], [-0.03, 0.12], [0.06, 0.0], [0.18, -0.045], [0.3, 0.0], [0.38, 0.14], [0.48, 0.36], [0.36, 0.29], [0.2, 0.245], [0.07, 0.27]]
TRIM = [[-0.165, 0.12], [-0.14, -0.08], [0.0, -0.165], [0.16, -0.135], [0.31, -0.175], [0.485, -0.105], [0.54, 0.1]]  # the gilt edge under the cloth
SHAPE = [[-0.38, 0.1], [-0.42, -0.13], [-0.64, -0.3], [-0.8, -0.5], [-0.72, -0.55], [-0.56, -0.36], [-0.3, -0.24], [0.02, -0.255], [0.5, -0.155], [0.72, -0.3], [0.9, -0.64], [0.92, -0.6], [0.88, -0.3], [0.82, -0.08], [1.0, -0.2], [0.96, 0.1], [0.72, 0.225], [0.24, 0.18], [0.1, 0.25], [-0.04, 0.6], [-0.2, 0.78], [-0.36, 0.72], [-0.62, 0.48], [-0.51, 0.345], [-0.34, 0.42]]  # the whole of it, from twelve metres on
SHADE = [[-0.38, 0.0], [-0.7, -0.45], [0.0, -0.26], [0.95, -0.6], [0.8, 0.2], [0.0, 0.25], [-0.3, 0.75]]  # and from far away
LEAF = [[0.5, 0.08], [0.5, -0.05], [0.58, -0.11], [0.6, -0.04], [0.67, -0.08], [0.65, -0.01], [0.74, 0.02], [0.62, 0.075]]
EARS = [[-0.06, 0.68], [0.06, 0.68], [0.062, 0.87], [0.022, 0.75], [-0.022, 0.75], [-0.062, 0.87]]  # both at once, seen from the front
COATS, HAIR = ["horse_cream", "horse_white", "horse_cream", "horse_black", "horse_gold", "horse_cream", "horse_bay"], ["fair_gold", "fair_gold", "paint_ivory", "fair_gold", "paint_ivory"]
CLOTHS = ["cloth_blue", "cloth_green", "cloth_red", "cloth_purple"]

# Every section holds three abreast; where a chariot goes it takes the place of the inner two. The horses that ride outside a chariot are told first.
ROW = lambda i: f"({i} < 2 ? 0 : ({i} - 2) % 3)"
SEC = lambda i: f"({i} < 2 ? ({i} < 1 ? 1 : sb_) : floor(({i} - 2) / 3) + (floor(({i} - 2) / 3) >= 1 ? 1 : 0) + (floor(({i} - 2) / 3) + 1 >= sb_ ? 1 : 0))"
PHASE = lambda row, sec: f"({row} * 120 + {sec} * 360 / ns)"  # where the throw of the crank stands
AT = lambda sec: f"(({sec}) + 0.5) * 360 / ns"
HORSE = dict(row=ROW("i"), sec=SEC("i"), ph=PHASE("row", "sec"), a_=AT("sec"), sa="sin(a_)", ca="cos(a_)", rr="r0 - 0.92 * row", px="rr * sa + rc_ * cos(ph) * ca", pz="rr * ca - rc_ * cos(ph) * sa", py="hb + rc_ * sin(ph)")


def horse(*parts):
    """What each horse has, set in its place."""
    out = []
    for p in flat_list(parts):
        q, (x, y, z) = dict(p), p["at"]
        q["at"] = [f"px + ({z}) * sa" if z != 0 else f"px + {x} * ca" if x != 0 else "px", f"py + {y}" if y != 0 else "py", f"pz + ({z}) * ca" if z != 0 else f"pz - {x} * sa" if x != 0 else "pz"]
        q["turn"], q["let"], q["count"], q["moves"] = [0, "a_ + 90" if "turn" in p else "a_", 0], lets(**HORSE), "nh", "horse"
        out.append(q)
    return out


LONG, TALL = 0.92, 0.81  # the outlines are drawn larger than the horse is: 1.65 m from fore hoof to hind hoof, 1.2 m from hoof to ear
through = lambda thick, points, m, lv=NEAR, z=0, **k: prism(thick, [[R4(x * LONG), R4(y * TALL)] for x, y in points], [0, 0, z], m, lv, **k)
eight = lambda x, y, r, n=8, first=0: [[R4(x + r * co(first + q * 360 / n)), R4(y + r * si(first + q * 360 / n))] for q in range(n)]
SIDE = (0.1, -0.1)
animals = [
    horse(through(0.33, evened(BODY, 13), COATS, NEAR, round=0.125, pick="i"), through(0.385, evened(BULGE, 12), COATS, round=0.135, pick="i"), through(0.175, evened(NECK, 9), COATS, NEAR, round=0.065, pick="i"), through(0.155, HEAD, COATS, NEAR, round=0.045, pick="i"), through(0.16, MOUTH, "enamel_red"),
          *[through(0.095, leg, COATS, NEAR, z, round=0.032, pick="i") for leg, z in zip(FORE + HIND, SIDE * 2)], *[through(0.1, hoof, "hoof_dark", NEAR, z) for hoof, z in zip(HOOVES, SIDE * 2)],
          through(0.172, MANE, HAIR, NEAR, pick="i"), through(0.1, TAIL, HAIR, NEAR, pick="i"), prism(0.04, [[x, R4(y * TALL)] for x, y in EARS], [-0.185, 0, 0], COATS, NEAR, turn=[0, 90, 0], pick="i"),
          through(0.164, eight(-0.378, 0.634, 0.02, 6), "hoof_dark"), through(0.166, limb((-0.3, 0.75, 0.034), (-0.29, 0.6, 0.034), (-0.38, 0.5, 0.034), (-0.475, 0.44, 0.034), (-0.505, 0.58, 0.034)), "enamel_red"),
          through(0.392, TRIM, "fair_gold"), through(0.404, CLOTH, CLOTHS, MID, round=0.05, pick="i + row"), through(0.424, SADDLE, "enamel_red", round=0.09), through(0.392, LEAF, "fair_gold")),
    # its pole up to the crank, the rod below into the slot of the deck, the plank for the feet
    horse(part("cyl", "twist_brass", MID, (0, 0.14, 0), size=[0.028, "yk - hb - 0.14", 0.028], fit=True), rod(0.02, [[0, "0 - (hb - dk) - 0.22", 0], [0, -0.2, 0]], "graphite", lv=NEAR, sides=3), box(0.3, 0.022, 0.62, [0, -0.27, 0], "enamel_red", NEAR), through(0.26, SHAPE, COATS, [1, 1], pick="i"), through(0.3, SHADE, COATS, FAR, pick="i"))]

# ------------------------------------------------------------------ round the ride, one thing to a section
bays = lambda parts, r, y, off=0.0, many=1, id="spin": ring(f"{many} * ns", f"(k + {off}) * 360 / ({many} * ns)", r, y, parts, id)


def chariot():
    """A carriage for four that faces the way it goes: two benches between carved sides."""
    side = [[-0.92, 0.12], [0.92, 0.12], [1.0, 0.5], [1.02, 0.95], [0.9, 1.2], [0.72, 1.24], [0.6, 1.1], [0.66, 0.96], [0.77, 0.92], [0.8, 0.84], [0.62, 0.72], [0.36, 0.72], [0.14, 0.6], [-0.04, 0.44], [-0.26, 0.42], [-0.42, 0.56], [-0.6, 0.78], [-0.74, 0.88], [-0.82, 1.02], [-0.72, 1.06], [-0.64, 1.0], [-0.58, 1.12], [-0.7, 1.26], [-0.9, 1.24], [-1.02, 1.02], [-1.0, 0.6]]
    side, out = [[R4(x * 0.8), y] for x, y in side], []
    for z in (0.86, -0.86):
        out += [prism(0.06, side, [0, 0, z], "fair_gold", NEAR), prism(0.075, [[R4(x * 0.94), R4(0.6 + (y - 0.6) * 0.93 - 0.02)] for x, y in side], [0, 0, z], "pa", MID), prism(0.09, leafwork(1, (-0.42, 0.5), [(-0.25, 0.3), (0.0, 0.24), (0.25, 0.34)], (0.5, 0.56), 0.09, 0.06), [0, 0, z], "fair_gold", NEAR)]
    out += [box(1.5, 0.05, 1.66, [0, 0.12, 0], "enamel_red", MID)]
    for x, way in ((0.38, 1), (-0.42, -1)):
        out += [box(0.4, 0.27, 1.64, [x, 0.17, 0], "pa", NEAR, hide="bottom"), box(0.4, 0.1, 1.62, [x, 0.44, 0], "leather_red", MID, round=0.011), box(0.09, 0.56, 1.62, [x + way * 0.22, 0.5, 0], "leather_red", MID, round=0.011, turn=[0, 0, -10 * way], faces={"right" if way > 0 else "left": "panel_scroll_red"})]
    return out


def seated(parts):
    """The chariot stands across the two inner rows; its parts may roll about their own z, which `ring` does not allow."""
    out = []
    for p in flat_list(parts):
        q, (x, y, z) = dict(p), p["at"]
        q["at"], q["turn"] = [f"(rch + {z}) * sa + {x} * ca", f"dk + {y}", f"(rch + {z}) * ca - {x} * sa"], [0, "a_", p.get("turn", [0, 0, 0])[2]]
        q["let"], q["count"], q["moves"] = lets(a_=AT("(i < 1 ? 1 : sb_)"), sa="sin(a_)", ca="cos(a_)", rch="r0 - 1.38"), 2, "spin"
        out.append(q)
    return out


# ------------------------------------------------------------------ the rounding boards: a round band with lettered panels, a waved crest, gilt droppers
WORDS = ["GALLOPING", "HORSES", "ALL THE", "FUN OF", "THE FAIR", "ON THE", "GOLDEN", "GALLOPERS", "HOLD ON", "TIGHT", "COME ALONG", "AND RIDE"]
CAP = 0.315


def lettered(text, bay):
    """A word round the band: each letter stands square to the radius at its own angle."""
    return [ring(1, f"{bay + 1} * 360 / ns + {R4(CAP * mid * 57.2958)} / (rb + 0.05)", "rb", "yb", [letter(c, CAP, [0, 0.225, 0.045], "fair_gold", MID, when=f"{bay} < ns")], "spin") for c, mid in spread(text)]


def crest(rise, grow, m, lift, lv):
    """Half a section of the crest, from the dip at its left to the peak at its right or the other way round; x in widths of the facet."""
    top = [[0.5, 0.77, 0, 0.045], [0.12, 0.64, 0, -0.04], [-0.3, 0.46, 0, 0.0], [-0.5, 0.43]] if rise else [[0.5, 0.43], [0.3, 0.46, 0, -0.04], [-0.12, 0.64, 0, 0.045], [-0.5, 0.77]]
    return prism(0.03, [[0, 0], ["fw", 0], *[[f"{R4(x + 0.5)} * fw", R4(y + grow), *more] for x, y, *more in top]], ["-0.5 * fw", 0, lift], m, lv, fit=True)


star = lambda y, r: [[R4((r if q % 2 == 0 else 0.41 * r) * co(90 + 36 * q)), R4(y + (r if q % 2 == 0 else 0.41 * r) * si(90 + 36 * q))] for q in range(10)]
PALM = [[0.0, 0.1], [0.1, 0.17]] + [[R4(q_ * co(a)), R4(0.36 + q_ * si(a))] for a, q_ in [(-28 + 236 * q / 12, 0.3 if q % 2 == 0 else 0.2) for q in range(13)]] + [[-0.1, 0.17]]
DROP = [[-0.5, 0.1]] + [[R4(-0.5 + (q + u) / 4), y] for q in range(4) for u, y in ((0.0, -0.04), (0.13, -0.17), (0.5, -0.28), (0.87, -0.17))] + [[0.5, -0.04], [0.5, 0.1]]
boards = [
    spins(lathe([["rb - 0.05", 0.75], ["rb - 0.05", 0], ["rb", 0], ["rb", 0.75]], [0, "yb", 0], "pa", ALL), lathe([["rb", -0.03], ["rb + 0.075", 0.03], ["rb + 0.01", 0.09]], [0, "yb", 0], "fair_gold", MID), lathe([["rb + 0.01", 0.67], ["rb + 0.075", 0.74], ["rb", 0.79]], [0, "yb", 0], "fair_gold", NEAR)),
    spins(lathe([["rb + 0.022", 0.125], ["rb + 0.022", 0.635]], [0, "yb", 0], "pb", ALL, count="ns", sweep="246 / ns", turn=[0, "(i + 1) * 360 / ns - 123 / ns - 90", 0])),
    [lettered(w, k) for k, w in enumerate(WORDS)],
    bays([prism(0.05, PALM, [0, 0, 0.02], "fair_gold", NEAR)], "rb", "yb", 0.5),
    # crest: a facet to each side of a panel's middle
    *[bays([crest(rise, 0, "pd", 0, MID), crest(rise, 0.035, "fair_gold", -0.015, NEAR)], "rb * cos(90 / ns) - 0.01", "yb + 0.78", 0.75 if rise else 0.25) for rise in (True, False)],
    bays([prism(0.06, eight(0, 0.48, 0.2, 12), [0, 0, 0.03], "enamel_blue", NEAR), prism(0.08, star(0.48, 0.18), [0, 0, 0.035], "fair_gold", NEAR)], "rb", "yb + 0.78"),
    # droppers, and the rows of lamps over them and at the foot of the crest
    bays([prism(0.03, [[f"{x} * fw", y] for x, y in DROP], [0, 0, -0.03], "fair_gold", NEAR)], "rb * cos(90 / ns)", "yb - 0.06", 0.5, 2),
    spins(lathe([["rb - 0.01", 0.78], ["rb - 0.01", 1.38]], [0, "yb", 0], "pd", FAR), lathe([["rb - 0.02", -0.14], ["rb - 0.02", 0.0]], [0, "yb", 0], "fair_gold", [1, 1]), circle("rb + 0.085", "yb + 0.02", "right", n=36), circle("rb + 0.085", "yb + 0.74", "right", n=36, lv=NEAR), circle("rb - 0.12", "yb - 0.02", "down", n=36, lv=NEAR))]

# ------------------------------------------------------------------ under the canvas: swifts, ring beams with lamps, cranks; and the canvas itself
RT = 0.95  # the lantern on top
CRANK = [("1.1", None)] + [q for row in (2, 1, 0) for q in ((f"r0 - {0.92 * row} - 0.11", None), (f"r0 - {0.92 * row} - 0.11", row), (f"r0 - {0.92 * row} + 0.11", row), (f"r0 - {0.92 * row} + 0.11", None))] + [("rb - 0.08", None)]
crank = part("tube", "steel", NEAR, (0, 0, 0), points=[[0.03, 0], [-0.015, 0.026], [-0.015, -0.026]], path=[[f"({r}) * sa", "yk", f"({r}) * ca"] if row is None else [f"({r}) * sa + rc_ * cos({PHASE(row, 'i')}) * ca", f"yk + rc_ * sin({PHASE(row, 'i')})", f"({r}) * ca - rc_ * cos({PHASE(row, 'i')}) * sa"] for r, row in CRANK], let=dict(sa=f"sin({AT('i')})", ca=f"cos({AT('i')})"), count="ns", moves="crank")
canvas = lambda lift, under=False: [[r, f"{y} + {lift}"] for r, y in ([("rb - 0.005", "yb + 0.76"), (RT, "yt")][:: -1 if under else 1])]
stripes = lambda points, lv: lathe(points, [0, 0, 0], "canvas_a", lv, count="ns", sweep="180 / ns", turn=[0, "(i + 0.25) * 360 / ns", 0])
over_head = [
    crank, spins(lathe(canvas(0), [0, 0, 0], "canvas_b", ALL), stripes(canvas(0.03), ALL), lathe(canvas(-0.01, True), [0, 0, 0], "canvas_b", MID), stripes(canvas(-0.04, True), NEAR)),
    bays([box(0.1, 0.16, "rb - 0.75", [0, 0.06, "(rb + 0.6) / 2"], "oak_natural", MID), rod(0.028, [[0, 0.2, "rb - 0.3"], [0, "(yt - yb) * 0.42 + 0.35", "rb * 0.6"], [0, 0.2, "rb * 0.45"], [0, "(yt - yb) * 0.72 + 0.2", "rb * 0.3"]], "oak_natural", lv=NEAR), bulbs([[0, 0.055, "rc"], [0, 0.055, "rb - 0.2"]], "down")], 0, "yb"),
    *[spins(lathe([[f"{r} - 0.05", "yb + 0.2"], [f"{r} - 0.05", "yb + 0.05"], [f"{r} + 0.05", "yb + 0.05"], [f"{r} + 0.05", "yb + 0.2"]], [0, 0, 0], "oak_natural", NEAR), circle(r, "yb + 0.045", "down", n=30, lv=NEAR)) for r in ("(r0 - 0.46)", "(r0 - 1.38)")],
    # oval shields that hang at the rim, between the horses
    bays([prism(0.03, scaled(oval(14), 0.27, 0.34, 0, -0.42), [0, 0, 0], "fair_gold", NEAR), prism(0.04, scaled(oval(14), 0.22, 0.29, 0, -0.42), [0, 0, 0], ["cloth_blue", "cloth_green", "cloth_purple"], NEAR, pick="k", fit=True)], "rb - 0.55", "yb + 0.05", 0.25),
    # the lantern: lights all round, a cap in leaves, a ball and a flag
    spins(cyl(RT, 0.42, [0, "yt - 0.05", 0], "pa", ALL), lathe([[RT + 0.12, "yt + 0.37"], [RT * 0.6, "yt + 0.66"], [0.2, "yt + 0.88"], [0, "yt + 1.02"]], [0, 0, 0], "canvas_a", ALL), circle(RT + 0.06, "yt + 0.32", n=18, lv=NEAR), lathe([[0.05, "yt + 0.92"], [0.17, "yt + 1.1"], [0.05, "yt + 1.24"]], [0, 0, 0], "fair_gold", NEAR),
          cyl(0.014, "h - yt - 1.2", [0, "yt + 1.2", 0], "fair_gold", MID), prism(0.008, [[0.012, -0.3], [0.28, -0.24], [0.56, -0.16], [0.28, -0.08], [0.012, -0.02]], [0, "h", 0], "pa", MID))]

# ------------------------------------------------------------------ the middle: shutters with mirrors, lit windows above
C8 = 1.0824  # from the middle of a side of the octagon to its corner
drum = lambda r, y, tall, m, lv=MID: prism(tall, [[f"({r}) * {R4(C8 * co(22.5 + q * 45))}", f"({r}) * {R4(C8 * si(22.5 + q * 45))}"] for q in range(8)], [0, f"{y} + ({tall}) / 2", 0], m, lv, turn=[-90, 0, 0])
E8 = lambda parts, r, y, half=False: ring(8, f"(k + {0.5 if half else 0}) * 45", r, y, parts, "spin")
T1 = 2.05  # how tall the shutters are
CROWN = [(-0.5, 0.0), (0.5, 0.0), (0.5, 0.1), (0.4, 0.2), (0.3, 0.2), (0.2, 0.3), (0.1, 0.42), (0.0, 0.46), (-0.1, 0.42), (-0.2, 0.3), (-0.3, 0.2), (-0.4, 0.2), (-0.5, 0.1)]
middle = [
    spins(drum("rc", "dk", T1, "pc", ALL), drum("rc + 0.05", "dk", 0.16, "pa"), drum("rc + 0.06", f"dk + {T1}", 0.09, "fair_gold"), drum("rc - 0.4", f"dk + {T1}", f"yb + 0.3 - dk - {T1}", "pa", ALL)),
    E8([prism(0.03, scaled(oval(16), "cw * 0.33", 0.42, 0, 1.38), [0, 0, 0.0], "fair_gold", NEAR), prism(0.04, scaled(oval(16), "(cw * 0.33 - 0.06)", 0.36, 0, 1.38), [0, 0, 0.004], "mirror_clean", NEAR), prism(0.024, [["-0.4 * cw", 0.24], ["0.4 * cw", 0.24], ["0.4 * cw", 0.86], ["-0.4 * cw", 0.86]], [0, 0, 0], ["pa", "cloth_blue", "cloth_green", "cloth_blue"], MID, pick="k"),
        prism(0.05, scaled(CROWN, "cw", 1, 0, T1 + 0.08), [0, 0, 0.03], "pa", NEAR), bulbs([["-0.48 * cw", T1 + 0.04, 0.08], ["0.48 * cw", T1 + 0.04, 0.08]], "right")], "rc", "dk"),
    E8([box(0.2, T1, 0.1, [0, 0, -0.02], "pa", MID, hide="top bottom"), bulbs([[0, 0.18, 0.03], [0, T1 - 0.05, 0.03]], "up")], f"rc * {C8}", "dk", True),
    E8([prism(0.03, [["-0.3 * cw", 0.45], ["0.3 * cw", 0.45], ["0.3 * cw", "wt - 0.35"], ["-0.3 * cw", "wt - 0.35"]], [0, 0, 0], "fair_gold", NEAR), prism(0.04, [["-0.3 * cw + 0.06", 0.5], ["0.3 * cw - 0.06", 0.5], ["0.3 * cw - 0.06", "wt - 0.41"], ["-0.3 * cw + 0.06", "wt - 0.41"]], [0, 0, 0.004], ["cloth_blue", "cloth_green"], NEAR, pick="k")], "rc - 0.4", f"dk + {T1}"),
    E8([bulbs([[0, 0.12, 0.0], [0, "wt - 0.1", 0.0]], "up", rows=2)], f"(rc - 0.4) * {C8}", f"dk + {T1}", True)]

# ------------------------------------------------------------------ deck with its star, chequered risers, poles at its edge
deck = [
    spins(cyl("rd - 0.02", 0.12, [0, "dk - 0.121", 0], "paint_ivory", ALL), lathe([["rd", "dk - 0.27"], ["rd", "dk"]], [0, 0, 0], "steps", ALL, fit=True), lathe([["rd", "dk - 0.03"], ["rd + 0.035", "dk - 0.015"], ["rd + 0.02", "dk + 0.008"], ["rd - 0.06", "dk + 0.003"]], [0, 0, 0], "steel_brushed", NEAR)),
    bays([prism(0.006, [["rc * tan(180 / ns)", "0 - rc"], [0, "0 - rd + 0.08"], ["0 - rc * tan(180 / ns)", "0 - rc"]][::-1], [0, 0.003, 0], "pa", MID, turn=[-90, 0, 0])], 0, "dk"),
    *[spins(lathe([[f"{r} + 0.03", "dk + 0.004"], [f"{r} - 0.03", "dk + 0.004"]], [0, 0, 0], "graphite", NEAR)) for r in ("r0", "(r0 - 0.92)", "(r0 - 1.84)")],  # the slots the rods run in
    lathe([["rs", 0.012], ["rs", 0.282]], [0, 0, 0], "steps", ALL, fit=True), lathe([["rs + 0.03", 0.262], ["rs + 0.03", 0.284], ["rd - 0.1", 0.286]], [0, 0, 0], "enamel_red", ALL), cyl("rs - 0.06", 0.05, [0, 0, 0], "graphite", NEAR),
    bays([part("cyl", "twist_brass_wide", MID, (0, 0, 0), size=[0.036, "yb - dk + 0.06", 0.036], fit=True), box(0.17, 0.045, 0.17, [0, 0, 0], "fair_gold", NEAR, taper=0.8), rod(0.03, [[0, 0, 0], [0, "yb - dk", 0]], "fair_gold", lv=FAR, sides=3)], "rd - 0.13", "dk")]

# ------------------------------------------------------------------ the pay box in the corner beside it
BR = 0.78
PX = PZ = "(rs + 1.25) * 0.7071"


def kiosk(px, pz, face, sign, wall="pc", trim="pa", roofs=("canvas_b", "canvas_a"), base=0):
    """An octagonal box with a window on every side and a striped roof; its counter and its sign look to the angle `face`."""
    sides = lambda parts, r, half=False: ring(8, f"(k + {0.5 if half else 0}) * 45", r, base, parts, mid=(px, pz))
    stands = lambda *parts: [{**p, "at": [px, p["at"][1] if base == 0 else f"{base} + {p['at'][1]}", pz]} for p in parts]
    block = lambda r, y, tall, m, lv=MID: prism(tall, [[R4(r * C8 * co(22.5 + q * 45)), R4(r * C8 * si(22.5 + q * 45))] for q in range(8)], [0, R4(y + tall / 2), 0], m, lv, turn=[-90, 0, 0])
    return [
        stands(block(BR + 0.12, 0, 0.12, "graphite"), block(BR, 0.12, 0.95, wall, ALL), block(BR + 0.06, 1.05, 0.05, "oak_natural"), block(BR - 0.05, 1.1, 0.95, "glass_smoke", ALL), block(BR + 0.03, 2.05, 0.32, trim, ALL), lathe([[BR + 0.24, 2.33], [0.42, 2.72], [0.0, 3.05]], [0, 0, 0], roofs[0], ALL), lathe([[0.05, 3.0], [0.1, 3.08], [0.05, 3.16], [0, 3.17]], [0, 0, 0], "fair_gold", NEAR),
               lathe([[BR + 0.27, 2.335], [0.43, 2.745], [0.05, 3.045]], [0, 0, 0], roofs[1], MID, count=8, sweep=22.5, turn=[0, "i * 45", 0])),
        sides([box(0.09, 0.95, 0.09, [0, 1.1, -0.05], trim, MID, hide="top bottom")], R4(BR * C8), True), sides([prism(0.03, scaled(oval(14), 0.18, 0.26, 0, 0.58), [0, 0, 0], ["cloth_blue", "cloth_green"], NEAR, pick="k"), bulbs([[-0.33, 2.27, 0.05], [0.33, 2.27, 0.05]], "right")], BR),
        ring(1, face, BR, base, [box(0.62, 0.03, 0.22, [0, 1.12, 0.12], "oak_natural", NEAR, round=0.006)] + plate(sign, 0.13, [0, 2.072, 0.045], "opal_lit", deep=0.02), mid=(px, pz))]


FULL = R4(32 * math.sin(math.pi / 16))  # the way round a circle of sixteen sides, its radius 1
carousel = recipe("carousel", "Carousel", "Market sizes: travelling gallopers of 12 to 16 m in diameter and 7 to 9 m high, 9 to 12 sections of three horses abreast and two chariots, horse of 1.6 m that rises and falls 30 to 40 cm on a crank, deck at 55 cm in two steps, one turn in 10 to 13 s", ["w", "h", "w"],
    [length("w", "Diâmetro com o degrau", "Diameter with the step", 13.7, 12, 15, "r"), length("h", "Altura", "Height", 7.8, 7.2, 9, "y"), length("rc_", "Meia altura do galope", "Half the height of the gallop", 0.17, 0.1, 0.2), PAINT("pa", "Testeira e carruagens", "Rounding boards and chariots", "enamel_red"), PAINT("pb", "Fundo do letreiro", "Ground of the lettering", "paint_ivory"), PAINT("pd", "Coroa", "Crest", "crest_sage"), PAINT("pc", "Painéis do centro", "Middle panels", "scroll_ivory"), PAINT("steps", "Degraus", "Steps", "checks_red"), TARP("canvas_a", "Lona", "Canvas", "canvas_red"), TARP("canvas_b", "Listras da lona", "Stripes of the canvas", "canvas_yellow"), switch("lit", "Lâmpadas", "Bulbs", True), switch("booth", "Bilheteria", "Pay box", True)],
    [deck, animals, seated(chariot()), boards, over_head, middle, on("booth", kiosk(PX, PZ, "45", "TICKETS"))],
    dict(rd="round((w / 2 - 0.5) * 23.271) / 23.271", rs="rd + 9 / 23.271", dk="0.555", rb="rd + 0.36", yb="3.72 + (h - 7.8) * 0.3", yt="h - 1.75", yk="yb + 0.36", hb="dk + 0.84", r0="rd - 0.66", ns="clamp(floor((r0 - 1.84) * 3.2), 9, 12)", nh="3 * ns - 4", sb_="1 + floor(ns / 2)", rc="clamp(r0 - 1.84 - 1.35, 1.6, 2.6)", cw="rc * 0.8284", wt=f"yb + 0.05 - dk - {T1}", fw="2 * rb * tan(90 / ns)"),
    over=0.12, loose=True, clear=dict(front=1.5, back=1.5, left=1.5, right=1.5),
    moving=[dict(id="spin", name=two("Girar", "Turn"), kind="hinge", axis=[0, 1, 0], at=[0, 0, 0], open=-360, seconds=11.5, loop=True),
            dict(id="crank", **{"with": "spin"}, name=two("Virabrequins", "Cranks"), kind="hinge", axis=[f"sin({AT('i')})", 0, f"cos({AT('i')})"], at=[0, "yk", 0], each="ns", open=360, seconds=2.8, loop=True, on="spin"),
            dict(id="horse", **{"with": "spin"}, name=two("Cavalos galopando", "Horses galloping"), kind="track", axis=[0, 1, 0], each="nh", at=[0, 0, 0], path=[[f"rc_ * {co(q * 22.5)} * cos({AT(SEC('i'))})", f"rc_ * {si(q * 22.5)}", f"0 - rc_ * {co(q * 22.5)} * sin({AT(SEC('i'))})"] for q in range(17)], start=f"{PHASE(ROW('i'), SEC('i'))} % 360 / 360 * {FULL} * rc_", span=0.02, open=f"{FULL} * rc_", level=True, seconds=2.8, loop=True, on="spin")],
    lights=[dict(moves="spin", at=["rb * 0.6 * sin(i * 90 + 30)", "yb - 0.35", "rb * 0.6 * cos(i * 90 + 30)"], count=4, lumens=2600, kelvin=2700, when="lit"), dict(moves="spin", at=["(rb + 2.2) * sin(i * 72)", "yb + 0.3", "(rb + 2.2) * cos(i * 72)"], count=5, lumens=2600, kelvin=2900, when="lit"), dict(at=[PX, 1.9, PZ], lumens=500, kelvin=3000, when="lit && booth")],
    anchors=[anchor("ride", "sit", [f"(r0 - 0.92 * {ROW('i')}) * sin({AT(SEC('i'))})", "hb + 0.2", f"(r0 - 0.92 * {ROW('i')}) * cos({AT(SEC('i'))})"], f"{AT(SEC('i'))} - 90", count="nh"), anchor("way_in", "stand", [0, "dk", "rd - 0.25"], 180), anchor("operator", "stand", [PX, 0.12, PZ], 45)],
    facts=[fact("horses", "Cavalos", "Horses", "nh"), fact("seats", "Lugares", "Seats", "nh + 8"), fact("sections", "Seções", "Sections", "ns"), fact("deck", "Altura do piso", "Height of the deck", "dk", "m")])

if __name__ == "__main__":
    save(carousel)
