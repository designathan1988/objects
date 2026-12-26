"""city.rides, the carousel ("carrossel"): gallopers three abreast on twisted brass poles, each hung from the throw of a crank, under a round lettered board.
Made from photographs of travelling gallopers. Usage: python tools/families/ride_carousel.py
A horse is drawn from its side (x towards its tail, y up, z towards its near flank), its pole at x = 0."""
import math

from facade import S, wide_of
from lib import *
from ride_chair_swing import R4, bulbs, circle, co, leafwork, oval, ring, rod, scaled, si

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


BODY = [[-0.38, 0.09], [-0.355, -0.07], [-0.26, -0.185], [-0.1, -0.245], [0.1, -0.255], [0.33, -0.205], [0.5, -0.16], [0.7, -0.19], [0.81, -0.06], [0.83, 0.09], [0.76, 0.2], [0.62, 0.245], [0.42, 0.2], [0.2, 0.175], [0.03, 0.22], [-0.12, 0.29], [-0.3, 0.25]]
BARREL = [[-0.33, 0.05], [-0.27, -0.09], [-0.12, -0.165], [0.1, -0.175], [0.36, -0.13], [0.5, -0.02], [0.44, 0.12], [0.2, 0.125], [0.0, 0.16], [-0.2, 0.19]]
HAUNCH = [[0.4, 0.0], [0.5, -0.17], [0.66, -0.2], [0.785, -0.07], [0.79, 0.09], [0.68, 0.19], [0.52, 0.17]]
NECK = [[-0.365, 0.0], [-0.24, -0.12], [-0.05, 0.02], [0.08, 0.2], [0.035, 0.38], [-0.03, 0.55], [-0.125, 0.69], [-0.22, 0.735], [-0.33, 0.62], [-0.345, 0.45], [-0.375, 0.24]]
HEAD = [[-0.2, 0.7], [-0.255, 0.755], [-0.36, 0.725], [-0.47, 0.605], [-0.575, 0.525], [-0.615, 0.48], [-0.6, 0.44], [-0.5, 0.45], [-0.39, 0.445], [-0.28, 0.43], [-0.2, 0.5], [-0.165, 0.6]]
JAW = [[-0.33, 0.47], [-0.45, 0.425], [-0.55, 0.385], [-0.55, 0.35], [-0.49, 0.335], [-0.38, 0.37], [-0.27, 0.42]]
MANE = [[-0.24, 0.79], [-0.235, 0.7], [-0.27, 0.62], [-0.195, 0.6], [-0.225, 0.5], [-0.135, 0.5], [-0.185, 0.38], [-0.09, 0.4], [-0.15, 0.27], [-0.045, 0.31], [-0.09, 0.18], [0.1, 0.22], [0.125, 0.31], [0.075, 0.37], [0.085, 0.47], [0.025, 0.53], [0.025, 0.63], [-0.045, 0.67], [-0.065, 0.755], [-0.14, 0.76]]
TAIL = [[0.78, 0.17], [0.79, 0.05], [0.87, 0.02], [0.9, -0.12], [0.86, -0.27], [0.93, -0.22], [0.95, -0.35], [1.0, -0.22], [1.06, -0.24], [1.03, -0.08], [0.99, 0.09], [0.9, 0.19]]
FORE = [limb((-0.17, -0.08, 0.22), (-0.32, -0.2, 0.145), (-0.49, -0.27, 0.09), (-0.6, -0.4, 0.062), (-0.655, -0.505, 0.07)), limb((-0.15, -0.1, 0.22), (-0.27, -0.26, 0.145), (-0.4, -0.38, 0.09), (-0.47, -0.52, 0.062), (-0.505, -0.63, 0.07))]
HIND = [limb((0.58, -0.02, 0.32), (0.72, -0.19, 0.17), (0.86, -0.31, 0.095), (0.95, -0.44, 0.062), (0.98, -0.54, 0.07)), limb((0.56, -0.02, 0.32), (0.66, -0.24, 0.17), (0.76, -0.39, 0.095), (0.83, -0.53, 0.062), (0.85, -0.63, 0.07))]
HOOVES = [limb((-0.65, -0.49, 0.075), (-0.7, -0.59, 0.11)), limb((-0.5, -0.615, 0.075), (-0.545, -0.715, 0.11)), limb((0.978, -0.525, 0.075), (1.04, -0.615, 0.11)), limb((0.848, -0.615, 0.075), (0.9, -0.71, 0.11))]
CLOTH = [[-0.1, 0.3], [-0.13, 0.12], [-0.1, -0.06], [0.0, -0.13], [0.16, -0.1], [0.31, -0.14], [0.45, -0.08], [0.5, 0.06], [0.5, 0.235], [0.42, 0.215], [0.2, 0.19], [0.03, 0.235]]
FLAP = [[-0.02, 0.3], [0.0, 0.12], [0.07, 0.0], [0.18, -0.045], [0.29, 0.0], [0.355, 0.12], [0.42, 0.29], [0.33, 0.24], [0.2, 0.215], [0.08, 0.245]]
SEAT = [[-0.03, 0.2], [0.4, 0.2], [0.46, 0.35], [0.36, 0.29], [0.2, 0.25], [0.09, 0.28], [0.02, 0.36], [-0.05, 0.34]]
SHADE = [[-0.38, 0.09], [-0.355, -0.07], [-0.26, -0.185], [0.1, -0.255], [0.5, -0.16], [0.7, -0.19], [0.83, 0.09], [0.76, 0.2], [0.2, 0.2], [0.08, 0.26], [-0.03, 0.55], [-0.15, 0.73], [-0.255, 0.755], [-0.36, 0.725], [-0.61, 0.48], [-0.5, 0.35], [-0.31, 0.43]]  # the whole of it from farther away
grown = lambda points, by: (lambda cx, cy: [[R4(x + by * (x - cx) / math.hypot(x - cx, y - cy)), R4(y + by * (y - cy) / math.hypot(x - cx, y - cy))] for x, y in points])(sum(p[0] for p in points) / len(points), sum(p[1] for p in points) / len(points))
CURL = leafwork(1, (0.5, 0.16), [(0.58, 0.19), (0.68, 0.14), (0.72, 0.02), (0.66, -0.1)], (0.55, -0.13), 0.045, 0.045)
BREAST = leafwork(-1, (-0.21, 0.18), [(-0.285, 0.1), (-0.27, -0.02)], (-0.19, -0.1), 0.05, 0.045)
COATS, HAIR = ["horse_cream", "horse_white", "horse_cream", "horse_black", "horse_gold", "horse_cream", "horse_bay"], ["fair_gold", "fair_gold", "paint_ivory", "fair_gold", "paint_ivory"]
CLOTHS = ["cloth_blue", "cloth_green", "cloth_red", "cloth_purple"]

# Every section holds three abreast; where a chariot goes it takes the place of the inner two. The horses that ride outside a chariot are told first.
SA, SB = "(cars > 0 ? 1 : 99)", "(cars > 1 ? 1 + floor(ns / 2) : 99)"
ROW = lambda i: f"({i} < cars ? 0 : ({i} - cars) % 3)"
SEC = lambda i: f"({i} < cars ? ({i} < 1 ? sa_ : sb_) : floor(({i} - cars) / 3) + (floor(({i} - cars) / 3) >= sa_ ? 1 : 0) + (floor(({i} - cars) / 3) + 1 >= sb_ ? 1 : 0))"
PHASE = lambda row, sec: f"({row} * 120 + {sec} * 75)"  # where the throw of the crank stands
AT = lambda sec: f"(({sec}) + 0.5) * 360 / ns"
HORSE = dict(row=ROW("i"), sec=SEC("i"), ph=PHASE("row", "sec"), a_=AT("sec"), sa="sin(a_)", ca="cos(a_)", rr="r0 - 0.98 * row", px="rr * sa + rc_ * cos(ph) * ca", pz="rr * ca - rc_ * cos(ph) * sa", py="hb + rc_ * sin(ph)")


def horse(*parts, id="horse", still=False):
    """What each horse has. `still`: it stays on the deck, under the middle of the horse's way."""
    out = []
    for p in flat_list(parts):
        q, (x, y, z) = dict(p), p["at"]
        assert x == 0 or still
        px, pz = ("rr * sa", "rr * ca") if still else ("px", "pz")
        q["at"] = [f"{px} + ({z}) * sa" if z != 0 else px, y if still else f"py + {y}" if y != 0 else "py", f"{pz} + ({z}) * ca" if z != 0 else pz]
        q["turn"], q["let"], q["count"], q["moves"] = [0, "a_", 0], lets(**HORSE), "nh", "spin" if still else id
        out.append(q)
    return out


through = lambda thick, points, m, lv=NEAR, z=0, y=0, **k: prism(thick, points, [0, y, z], m, lv, **k)
eight = lambda x, y, r, n=8, first=0: [[R4(x + r * co(first + q * 360 / n)), R4(y + r * si(first + q * 360 / n))] for q in range(n)]
SIDE = (0.1, -0.1)
animals = [
    horse(through(0.3, BODY, COATS, MID, round=0.12, pick="i"), through(0.4, BARREL, COATS, round=0.1, pick="i"), through(0.4, HAUNCH, COATS, round=0.09, pick="i"), through(0.18, NECK, COATS, MID, round=0.05, pick="i"), through(0.155, HEAD, COATS, MID, round=0.045, pick="i"), through(0.11, JAW, COATS, round=0.02, pick="i"),
          *[through(0.095, leg, COATS, MID, z, round=0.034, pick="i") for leg, z in zip(FORE + HIND, SIDE * 2)], *[through(0.1, hoof, "hoof_dark", MID, z) for hoof, z in zip(HOOVES, SIDE * 2)],
          through(0.19, MANE, HAIR, MID, pick="i"), through(0.1, TAIL, HAIR, MID, round=0.03, pick="i"), *[through(0.03, [[-0.215, 0.73], [-0.165, 0.72], [-0.17, 0.79], [-0.215, 0.86]], COATS, NEAR, z, pick="i") for z in (0.05, -0.05)],
          through(0.12, [[-0.36, 0.46], [-0.52, 0.47], [-0.575, 0.41], [-0.48, 0.4]], "enamel_red"), through(0.16, eight(-0.375, 0.635, 0.026), "white"), through(0.164, eight(-0.38, 0.634, 0.016), "hoof_dark"), through(0.15, eight(-0.572, 0.482, 0.02, 6), "enamel_red"),
          through(0.166, limb((-0.3, 0.75, 0.034), (-0.29, 0.6, 0.034), (-0.38, 0.5, 0.034), (-0.475, 0.455, 0.034), (-0.5, 0.59, 0.034)), "enamel_red"), through(0.176, eight(-0.292, 0.6, 0.036, 10), "fair_gold"),
          through(0.408, grown(CLOTH, 0.028), "fair_gold", round=0.06), through(0.424, CLOTH, CLOTHS, MID, round=0.06, pick="i + row"), through(0.438, FLAP, "enamel_red", round=0.05), through(0.24, SEAT, "enamel_red", MID, round=0.05), through(0.422, CURL, "fair_gold"), through(0.41, BREAST, "fair_gold")),
    # its pole up to the crank, the rod below into the slot of the deck, the plank for the feet
    horse(part("cyl", "twist_brass", MID, (0, 0.2, 0), size=[0.028, "yk - hb - 0.2", 0.028], fit=True), cyl(0.017, "hb - dk + 0.0", [0, "0 - (hb - dk) - 0.22", 0], "graphite", NEAR), box(0.3, 0.022, 0.62, [0, -0.36, 0], "enamel_red", NEAR), rod(0.018, [[0, -0.35, 0], [0, -0.2, 0]], "graphite")),
    horse(box("2 * rc_ + 0.08", 0.006, 0.06, [0, "dk + 0.001", 0], "graphite", NEAR, hide="bottom"), still=True),
    horse(through(0.3, SHADE, COATS, FAR, pick="i"), rod(0.03, [[0, 0.2, 0], [0, "yk - hb", 0]], "fair_gold", lv=FAR, sides=3))]

HEADINGS = dict(carousel=None)
