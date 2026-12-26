"""city.rides: the Mexican hat, a dish of twenty open cars round a giant sombrero. The dish turns on the tip of a boom that leans up to 45 degrees, and the
turntable under the boom goes round the other way, so that the tilt walks round. Usage: python tools/families/ride_mexican_hat.py"""
import math

from lib import *
from facade import S as SHOP_LETTERS

co, si = (lambda a: round(math.cos(math.radians(a)), 4)), (lambda a: round(math.sin(math.radians(a)), 4))
PAINT = lambda id, pt, en, d: stuff(id, pt, en, d, "paint metal")
SIDE = "(j == 0 ? -1 : 1)"
# Heights that never change: the deck, the dish's floor, the boom's hinge, the step that hangs under the dish's rim
DK, YF, YH, YS = 0.48, 1.10, 0.62, 0.80

# ------------------------------------------------------------------ helpers


def ring(many, a, r, y, parts, id=None, more=None, mid=("0", "0")):
    """Parts drawn once, about a point of their own, and set at `many` places of a circle: there x runs along the circle, the way it turns, and z
    outwards. The place is k, `a` its angle from the front (+z) towards +x, `r` its radius, both in k; j tells the copies of one part."""
    out = []
    for p in flat_list(parts):
        q, m, own = dict(p), p.get("count", 1), {l["id"]: l["is"] for l in p.get("let", [])}
        x, h, z = p["at"]
        tx, ty, tz = p.get("turn", [0, 0, 0])
        assert tz in (0, "0"), "a part that rolls about z cannot be set round a circle"
        far = f"({r}) + ({z})" if z not in (0, "0") else f"{r}"
        q["at"] = [f"({mid[0]}) + ({far}) * sa" + (f" + ({x}) * ca" if x not in (0, "0") else ""), f"({y}) + ({h})", f"({mid[1]}) + ({far}) * ca" + (f" - ({x}) * sa" if x not in (0, "0") else "")]
        if p["shape"] not in ("cyl", "ball") or tx not in (0, "0"):
            q["turn"] = [tx, f"a_ + ({ty})" if ty not in (0, "0") else "a_", 0]
        q["let"] = lets(**(dict(k="i") if m == 1 else dict(k=f"floor(i / ({m}))", j=f"i % ({m})")), **(more or {}), a_=a, sa="sin(a_)", ca="cos(a_)", **own)
        q["count"] = many if m == 1 else f"({many}) * ({m})"
        if id:
            q["moves"] = id
        out.append({key: q[key] for key in ("shape", "let", "size", "points", "path", *[c for c in q if c not in ("shape", "let", "size", "points", "path")]) if key in q})
    return out


rides_on = lambda id, *parts: [{**p, "moves": id} for p in flat_list(list(parts))]
at_ = lambda x, y, z, parts, yaw="0": ring(1, yaw, "0", y, parts, mid=(x, z))  # one group of parts set down at a place and turned
pairs = lambda parts: [{**p, "let": lets(j="i")} if p.get("count", 1) != 1 and "let" not in p else p for p in flat_list(parts)]  # j for the copies of what stands on no circle
star = lambda r, inner, tips: [[round((r if q % 2 == 0 else inner) * math.cos(math.radians(90 + q * 180 / tips)), 4), round((r if q % 2 == 0 else inner) * math.sin(math.radians(90 + q * 180 / tips)), 4)] for q in range(2 * tips)]
diamond = lambda a, b: [[0, f"0 - ({b})"], [a, 0], [0, b], [f"0 - ({a})", 0]]


def boom(which, *parts):
    """What belongs to one of the four pieces that the lean moves: 0 the boom, 1 the rams' barrels, 2 their middle stages, 3 their rods."""
    out = []
    for p in flat_list(list(parts)):
        m = p.get("count", 1)
        out.append({**{k: x for k, x in p.items() if k != "count"}, "let": lets(j=f"i % {m}"), "count": 4 * m, "when": f"floor(i / {m}) == {which}", "moves": "lean"})
    return out


def lamps(parts, plain="pd"):
    """Rows of bulbs; with the lights left out, the same bars painted."""
    out = []
    for p in flat_list(list(parts)):
        both = lambda c: f"({p['when']}) && ({c})" if "when" in p else c
        out += [{**p, "fit": True, "when": both("lit")}, {**{k: x for k, x in p.items() if k != "pick"}, "material": plain, "when": both("!lit")}]
    return out


STRIP = [[0, -0.06], [0.06, -0.06], [0.06, 0.06], [-0.06, 0.06], [-0.06, -0.06]]  # a square bar 12 cm wide, a row of bulbs on each of its faces: the outline begins where a bulb stands
bulb_bar = lambda path, at, m="hat_bulbs_gold", lv=MID, **k: part("tube", m, lv, at, points=STRIP, path=path, **k)
band = lambda r, y, m="hat_bulbs_gold", lv=MID: lathe([[f"({r}) - 0.06", 0], [r, 0], [r, 0.12]], [0, y, 0], m, lv)  # a row of bulbs round a drum


def sun(at):
    """A disc of nine bulbs in a painted rim with gold points round it; it looks both ways."""
    return [prism(0.03, star(0.31, 0.22, 14), at, "fair_gold", NEAR), prism(0.05, star(0.215, 0.215, 7), at, "pa", MID), *lamps([prism(0.085, star(0.18, 0.18, 7), at, "hat_bulbs_gold", MID)], "pb")]


def eased_path(path, d):
    """A path with each of its corners taken in two short stretches, `d` before and after it: a bent pipe at a small price."""
    out, step_to = [path[0]], lambda a, b: [q + (w - q) * min(0.45, d / math.dist(a, b)) for q, w in zip(a, b)]
    for a, b, c in zip(path, path[1:], path[2:]):
        u, w = step_to(b, a), step_to(b, c)
        out += [u, [(q + 2 * m + e) / 4 for q, m, e in zip(u, b, w)], w]
    return [[round(q, 4) for q in p] for p in out + [path[-1]]]


SECTION = lambda r, n=5: [[round(r * co(360 * q / n), 5), round(r * si(360 * q / n), 5)] for q in range(n)]
pipe = lambda r, path, at, m, lv=NEAR, d=0.05, **k: part("tube", m, lv, at, points=SECTION(r), path=eased_path(path, d) if d and len(path) > 2 else path, **k)


def soft(points, near=3):
    """An outline whose corners [x, y, radius] are eased by a few points each."""
    out = []
    for q, (x, y, *more) in enumerate(points):
        rad = more[0] if more else 0
        if not rad:
            out.append([x, y])
            continue
        a, b = points[q - 1], points[(q + 1) % len(points)]
        ua, ub = [(a[w] - (x, y)[w]) / math.dist(a[:2], (x, y)) for w in (0, 1)], [(b[w] - (x, y)[w]) / math.dist(b[:2], (x, y)) for w in (0, 1)]
        open_ = math.acos(max(-1, min(1, ua[0] * ub[0] + ua[1] * ub[1])))
        reach = rad / math.tan(open_ / 2)
        for e in range(near):
            f = e / (near - 1)
            out.append([round(x + reach * (ua[0] * (1 - f) ** 2 + ub[0] * f ** 2), 4), round(y + reach * (ua[1] * (1 - f) ** 2 + ub[1] * f ** 2), 4)])
    return out


# ------------------------------------------------------------------ letters: strokes in a cap one unit high
LETTERS = {**SHOP_LETTERS, "C": (0.56, [[[0.56, 1], [0, 1], [0, 0], [0.56, 0]]]), "H": (0.66, [[[0, 0], [0, 1]], [[0.66, 0], [0.66, 1]], [[0, 0.52], [0.66, 0.52]]]), "X": (0.68, [[[0, 0], [0.68, 1]], [[0, 1], [0.68, 0]]])}


def word(text, cap, gap=0.42):
    """The straight strokes of a word, its middle at x = 0 and its foot at y = 0: the middle of each, its length and its slope."""
    out, x = [], -(sum(LETTERS[c][0] for c in text) + gap * (len(text) - 1)) / 2
    for c in text:
        for line in LETTERS[c][1]:
            for (x0, y0), (x1, y1) in zip(line, line[1:]):
                out.append((cap * (x + (x0 + x1) / 2), cap * (y0 + y1) / 2, cap * math.dist((x0, y0), (x1, y1)), math.degrees(math.atan2(y1 - y0, x1 - x0))))
        x += LETTERS[c][0] + gap
    return out


def lettered(text, cap, x, y, z, wide, deep, m, lv, bulbs=False):
    """Letters of bars, each a hair before the last one so that no two faces meet; with bulbs a bar is as long as a whole number of them."""
    fits = lambda long: 0.12 * (2 * math.floor((long / 0.12 - 0.95) / 2) + 1) if bulbs else long
    return [box(round(fits(long + wide), 4), wide, deep, [round(x + mx, 4), round(y + my - wide / 2, 4), f"{z} + {0.0008 * (q % 4):.4f}"], m, lv, turn=[0, 0, round(slope, 2)]) for q, (mx, my, long, slope) in enumerate(word(text, cap))]


# ------------------------------------------------------------------ the car: for two, looking along the rim (+x), its middle on the radius rm, y from the dish's floor
BODY = ["pa", "pb", "pc"]
PANEL = soft([[-0.62, 0.02, 0.05], [0.62, 0.02, 0.05], [0.60, 0.20, 0.10], [-0.16, 0.98, 0.16], [-0.60, 1.06, 0.12]])
INSET = soft([[-0.56, 0.08, 0.03], [0.545, 0.08, 0.03], [0.535, 0.18, 0.06], [-0.19, 0.92, 0.12], [-0.545, 0.985, 0.08]])


def to_edge(cx, cy, a):
    """How far the inner edge of the frame is from a point inside it, along the angle a."""
    far, dx, dy = 9, math.cos(math.radians(a)), math.sin(math.radians(a))
    for (x0, y0), (x1, y1) in zip(INSET, INSET[1:] + INSET[:1]):
        cross = dx * (y1 - y0) - dy * (x1 - x0)
        if abs(cross) > 1e-9:
            t, u = ((x0 - cx) * (y1 - y0) - (y0 - cy) * (x1 - x0)) / cross, ((x0 - cx) * dy - (y0 - cy) * dx) / cross
            far = t if t > 0 and -1e-6 <= u <= 1 + 1e-6 and t < far else far
    return far


def fan():
    """The raised fan on the side of a car: seven ribs from its lower back corner to the frame, one outline."""
    cx, cy, out = -0.30, 0.10, [[-0.40, 0.085], [-0.17, 0.085]]
    for a in (7, 26, 46, 66, 87, 107):
        for near, b in ((True, a - 6.5), (False, a - 1.5), (False, a + 1.5), (True, a + 6.5)):
            r_ = 0.13 if near else to_edge(cx, cy, b) + 0.01
            out.append([round(cx + r_ * math.cos(math.radians(b)), 4), round(cy + r_ * math.sin(math.radians(b)), 4)])
    return out


LAP = [[0, 0, 0.572], [0, 0, 0.54], [0.14, 0.12, 0.54], [0.14, 0.12, -0.54], [0, 0, -0.54], [0, 0, -0.572]]
PADDED = soft([[-0.46, 0.30], [0.03, 0.30, 0.04], [0.05, 0.43, 0.05], [-0.33, 0.395, 0.07], [-0.47, 0.98, 0.045], [-0.57, 0.99, 0.04]])
car = [
    prism(0.034, PANEL, [0, 0, 0.585], BODY, NEAR, pick="k"), prism(0.034, [[-0.62, 0.02], [0.62, 0.02], [0.57, 0.24], [-0.16, 0.98], [-0.60, 1.06]], [0, 0, 0.585], BODY, [1, 1], pick="k"),
    prism(0.014, PANEL, [0, 0, 0.608], "pd", NEAR, holes=[INSET]), prism(0.012, fan(), [0, 0, 0.606], "pd", NEAR),
    prism(0.034, soft([[-0.52, 0.02], [0.50, 0.02], [0.48, 0.44, 0.12], [-0.22, 0.60, 0.16], [-0.54, 0.80, 0.08]], 3), [0, 0, -0.585], BODY, MID, pick="k"),
    prism(0.04, soft([[-0.565, 0.02], [0.565, 0.02], [0.565, 1.04, 0.34], [-0.565, 1.04, 0.34]], 6), [-0.42, 0, 0], BODY, MID, pick="k", turn=[-10, 90, 0]),
    prism(0.545, PADDED, [0, 0, f"{SIDE} * 0.275"], "seat", NEAR, count=2), prism(1.1, [[-0.46, 0.30], [0.04, 0.30], [0.04, 0.43], [-0.35, 0.40], [-0.47, 0.98], [-0.57, 0.99]], [0, 0, 0], "seat", [1, 1]),
    box(0.44, 0.30, 1.12, [-0.21, 0.0, 0], BODY, NEAR, pick="k", hide="top bottom left"),
    pipe(0.017, [[-0.56, 0.86, 0.50], [-0.66, 1.17, 0.42], [-0.66, 1.17, -0.42], [-0.56, 0.86, -0.50]], [0, 0, 0], "chrome", d=0.07),
    pipe(0.015, [[-0.02, 0.86, 0.585], [0.10, 0.93, 0.585], [0.50, 0.42, 0.585], [0.60, 0.04, 0.585]], [0, 0, 0], "chrome", d=0.06),
]
lap_bar = [pipe(0.018, LAP, [0, 0.62, 0], "chrome", d=0.03), prism(0.80, SECTION(0.034, 7), [0.14, 0.74, 0], "rubber", NEAR)]

# ------------------------------------------------------------------ the dish and the hat
cone = lambda r: f"({YF} + 0.12 + (r1 - ({r})) * slope)"  # the painted brim's height at a radius
CROWN = [(1.0, 0.0), (0.935, 0.03), (0.885, 0.09), (0.835, 0.18), (0.775, 0.28), (0.715, 0.38), (0.655, 0.48), (0.60, 0.57), (0.545, 0.66), (0.49, 0.745), (0.425, 0.82), (0.34, 0.89), (0.235, 0.945), (0.12, 0.985), (0.0, 1.0)]
crown = lambda *which: [[f"rc * {CROWN[q][0]}", f"hc * {CROWN[q][1]}"] for q in which]
lean_of = lambda a, b: f"0 - atan2(rc * {round(CROWN[a][0] - CROWN[b][0], 4)}, hc * {round(CROWN[b][1] - CROWN[a][1], 4)})"  # how far the crown's side leans in, between two of its points
rope = lambda r, y, thick: lathe([[f"({r}) - {thick * 0.6}", -thick], [f"({r}) + {thick * 0.9}", -thick * 0.5], [f"({r}) + {thick * 0.9}", thick * 0.5], [f"({r}) - {thick * 0.6}", thick]], [0, y, 0], "fair_gold", NEAR)
WAVES = 40
wave = [[f"(rc * {CROWN[7][0]} + 0.02) * {co(q * 360 / WAVES)}", f"hc * {CROWN[7][1]} + 0.06 * {co(q * 3600 / WAVES)}", f"(rc * {CROWN[7][0]} + 0.02) * {si(q * 360 / WAVES)}"] for q in range(WAVES)]
sector = lambda pts, m, lv, many: lathe(pts, [0, 0, 0], m, lv, count=many, pick="i", sweep=f"360 / ({many})", turn=[0, f"(i - 0.5) * 360 / ({many}) - 90", 0])
arm_low = "atan2(0.56, ri - 1.35)"
batten = "(r1 + rc + 0.38) / 2"

hat = [
    # the ring that carries the cars: two beams, a floor of tread plate, joists seen from beneath
    lathe([["rr - 0.07", YF - 0.17], ["rr", YF - 0.17], ["rr", YF + 0.015], ["rr - 0.07", YF + 0.015], ["rr - 0.07", YF - 0.17]], [0, 0, 0], "pa", ALL), lamps([band("rr + 0.006", YF - 0.147)]),
    lathe([["ri - 0.03", YF - 0.004], ["ri - 0.03", YF - 0.17], ["ri + 0.03", YF - 0.17], ["ri + 0.03", YF - 0.004]], [0, 0, 0], "metal", MID),
    lathe([["rr - 0.07", YF], ["ri - 0.03", YF], ["ri - 0.03", YF - 0.02], ["rr - 0.07", YF - 0.02]], [0, 0, 0], "tread_bright", MID),
    # the step from which one gets in: it hangs under the rim, all round
    lathe([["rr - 0.24", YS - 0.035], ["rr - 0.24", YS], ["rr - 0.035", YS]][::-1], [0, 0, 0], "tread_bright", MID), lathe([["rr - 0.24", YS - 0.03], ["rr", YS - 0.03]], [0, 0, 0], "metal", MID), lathe([["rr", YS - 0.03], ["rr", YS + 0.004], ["rr - 0.035", YS + 0.004]], [0, 0, 0], "safety_yellow", MID),
    ring("nc", "(k + 0.5) * 360 / nc", "rr - 0.13", 0, [prism(0.03, [[-0.10, YS - 0.03], [0.11, YS - 0.03], [0.11, YS], [-0.04, YS + 0.02], [-0.04, YF - 0.02], [-0.10, YF - 0.02]], [0, 0, 0], "metal", NEAR, turn=[0, -90, 0])]),
    ring("nc", "k * 360 / nc", "(rr + ri) / 2 - 0.02", YF - 0.13, [box(0.05, 0.11, "rr - ri - 0.1", [0, 0, 0], "metal", NEAR, hide="top front back")]),
    # the spokes, tapered; a row of bulbs under each: at night, leaning, one sees nothing else
    ring("na", "k * 360 / na", 0, 0, [prism(0.05, [[0.45, 1.80], ["ri - 0.9", 1.24], ["ri", YF - 0.17], ["ri", YF - 0.02], ["r1", YF + 0.08], [0.45, f"{cone(0.45)} - 0.04"]], [0, 0, 0], "metal", MID, turn=[0, -90, 0]), box(0.15, 0.012, f"(ri - 1.35) / cos({arm_low})", [0, 1.508, "(ri - 0.45) / 2"], "metal", NEAR, turn=[arm_low, 0, 0])]),
    lamps(ring("na", "k * 360 / na", 0, 0, [box(0.12, 0.016, f"(ri - 1.55) / cos({arm_low})", [0, 1.488, "(ri - 0.45) / 2 + 0.02"], ["hat_bulbs_gold", "hat_bulbs_red"], MID, pick="k", hide="top", turn=[arm_low, 0, 0])])),
    lamps(ring("na", "(k + 0.5) * 360 / na", 0, 0, [box(0.12, 0.016, "(r1 - 0.95) / cos(tilt)", [0, f"{cone('(r1 + 0.75) / 2')} - 0.06", "(r1 + 0.75) / 2"], ["hat_bulbs_red", "hat_bulbs_gold"], MID, pick="k", hide="top", turn=["tilt", 0, 0])])),
    # the hub that turns: a drum with its flange and bolts
    lathe([[0.34, 0.98], [0.56, 0.98], [0.56, 1.05], [0.47, 1.05], [0.47, 1.72], [0.56, 1.76], [0.56, 1.84], [0.3, 1.84]], [0, 0, 0], "pa", NEAR), cyl(0.5, 0.86, [0, 0.98, 0], "pa", FROM_MID), ring(16, "k * 22.5", 0.52, 1.05, [box(0.03, 0.02, 0.03, [0, 0, 0], "steel", NEAR, hide="bottom")]),
    # the brim: painted sheets, battens with bulbs on the joints, kites of the first and third colour, a ring of the third at the crown
    sector([["r1", YF + 0.12], ["rc + 0.12", cone("rc + 0.12")]], ["pb", "pd"], MID, "nc"), sector([["r1", YF + 0.12], ["rc", cone("rc")]], ["pb", "pd"], FAR, "na"),
    lathe([[0.02, f"{cone(0.02)} - 0.03"], ["r1", YF + 0.09], ["ri - 0.03", YF - 0.01]], [0, 0, 0], "pb", ALL),
    ring("nc", "k * 360 / nc", 0, 0, [sheet(0.014, [[0, cone("rc + 0.40"), "rc + 0.40"], ["(rc + 0.75) * tan(118 / nc)", cone("rc + 0.75"), "rc + 0.75"], [0, cone("r1 - 0.06"), "r1 - 0.06"], ["0 - (rc + 0.75) * tan(118 / nc)", cone("rc + 0.75"), "rc + 0.75"]], [0, 0.016, 0], ["pa", "pc"], MID, pick="k")]),
    ring("nc", "(k + 0.5) * 360 / nc", 0, 0, [box(0.17, 0.02, "(r1 - rc - 0.42) / cos(tilt)", [0, f"{cone(batten)} + 0.004", batten], "fair_gold", NEAR, turn=["tilt", 0, 0], hide="bottom")]),
    lamps(ring("nc", "(k + 0.5) * 360 / nc", 0, 0, [box(0.12, 0.024, "(r1 - rc - 0.46) / cos(tilt)", [0, f"{cone(batten)} + 0.02", batten], "hat_bulbs_gold", MID, turn=["tilt", 0, 0], hide="bottom")]), "fair_gold"),
    lathe([["rc + 0.42", f"{cone('rc + 0.42')} + 0.02"], ["rc * 0.93", f"{cone('rc * 0.93')} + 0.03"]], [0, 0, 0], "pc", MID), rope("rc + 0.42", f"{cone('rc + 0.42')} + 0.015", 0.045),
    # its edge, rolled up as a sombrero's is, with a braid and pompoms
    lathe([["ri - 0.03", YF - 0.01], ["ri - 0.025", YF + 0.27], ["ri - 0.05", YF + 0.37], ["ri - 0.12", YF + 0.425], ["ri - 0.20", YF + 0.42], ["ri - 0.27", YF + 0.35], ["ri - 0.32", YF + 0.24], ["ri - 0.39", YF + 0.15], ["r1", YF + 0.12]], [0, 0, 0], "pc", MID), rope("ri - 0.15", YF + 0.425, 0.035),
    ring("na", "(k + 0.25) * 360 / na", "ri - 0.15", YF + 0.43, [box(0.13, 0.13, 0.13, [0, 0, 0], ["pa", "pd", "pb"], NEAR, pick="k", round=0.045)]),
    # the crown
    lathe([["rc * 1.05", -0.06], *crown(0, 1, 2)], [0, "yc", 0], "pc", MID), lathe(crown(2, 3), [0, "yc", 0], "pb", MID), lathe(crown(*range(3, 8)), [0, "yc", 0], "pd", MID), lathe(crown(*range(7, 15)), [0, "yc", 0], "pa", MID), part("tube", "fair_gold", NEAR, [0, "yc", 0], points=SECTION(0.04, 6), path=wave + [wave[0]]),
    lathe([["rc * 1.02", -0.06], *crown(2)], [0, "yc", 0], "pc", FAR), lathe(crown(2, 7), [0, "yc", 0], "pd", FAR), lathe(crown(7, 10, 12, 14), [0, "yc", 0], "pa", FAR),
    rope(f"rc * {CROWN[2][0]}", f"yc + hc * {CROWN[2][1]}", 0.045), rope(f"rc * {CROWN[3][0]}", f"yc + hc * {CROWN[3][1]}", 0.045), rope(f"rc * {CROWN[9][0]}", f"yc + hc * {CROWN[9][1]}", 0.03), lathe([[f"rc * {CROWN[8][0]} + 0.012", f"hc * {CROWN[8][1]}"], [f"rc * {CROWN[9][0]} + 0.012", f"hc * {CROWN[9][1]}"]], [0, "yc", 0], "pc", MID),
    # a zigzag of cloth triangles, and the folds that pinch its peak
    ring("2 * nd", "k * 180 / nd", f"rc * {(CROWN[2][0] + CROWN[3][0]) / 2}", f"yc + hc * {(CROWN[2][1] + CROWN[3][1]) / 2}", [prism(0.03, [["0 - rc * sin(90 / nd) * 0.8", "hc * -0.036"], ["rc * sin(90 / nd) * 0.8", "hc * -0.036"], [0, "hc * 0.034"]], [0, 0, 0.004], "pa", NEAR, turn=[lean_of(2, 3), 0, 0])]),
    ring(6, "k * 60 + 15", 0, "yc", [part("tube", "pa", NEAR, [0, 0, 0], points=SECTION(0.045, 6), path=[[0, f"hc * {CROWN[q][1]}", f"rc * {CROWN[q][0]} - {less}"] for q, less in ((13, 0.02), (12, 0.0), (11, 0.005), (10, 0.02), (9, 0.05))])]),
    rope("rc * 1.03", "yc", 0.06), lamps([band(f"rc * {CROWN[1][0]} + 0.03", "yc + hc * 0.045 - 0.05")], "fair_gold"),
    ring("nd", "k * 360 / nd", f"rc * {CROWN[5][0]}", f"yc + hc * {CROWN[5][1]}", [prism(0.05, diamond("dw_ + 0.04", "dw_ * 1.5 + 0.055"), [0, 0, 0], "enamel_night", MID, turn=[lean_of(3, 7), 0, 0]), prism(0.05, diamond("dw_", "dw_ * 1.5"), [0, 0, 0.012], "pa", MID, turn=[lean_of(3, 7), 0, 0])]),
    ring("nd", "(k + 0.5) * 360 / nd", f"rc * {CROWN[4][0]}", f"yc + hc * {CROWN[4][1]}", [prism(0.04, diamond("dw_ * 0.4", "dw_ * 0.6"), [0, 0, 0.002], ["pc", "pb"], NEAR, pick="k", turn=[lean_of(3, 7), 0, 0])]),
    lathe([[0.05, -0.12], [0.13, -0.03], [0.12, 0.06], [0, 0.13]], [0, "yc + hc + 0.08", 0], "pb", MID), rope("0.1", "yc + hc - 0.015", 0.045),
    # far away the cars are a crown of blocks
    ring("nc", "k * 360 / nc", "rm", YF, [prism(1.1, [[-0.60, 0], [0.60, 0], [0.60, 0.2], [-0.16, 0.98], [-0.60, 1.02]], [0, 0, 0], BODY, FAR, pick="k")]),
    ring("nc", "k * 360 / nc", "rm", YF, car),
]

# ------------------------------------------------------------------ the machine: turntable, boom, rams
RAM, LOW, UP = 1.7, -13.6, 16.4  # both ends of a ram stand as far from the hinge: then the ram turns by exactly half of what the boom does
hx = lambda x: f"0 - bl + {round(x, 4)}"
AX, AY, BX, BY = RAM * co(LOW), YH + RAM * si(LOW), RAM * co(UP), YH + RAM * si(UP)
way = (LOW + UP) / 2 + 90
along = lambda a, b: [[round(co(way) * a, 4), round(si(way) * a, 4), 0], [round(co(way) * b, 4), round(si(way) * b, 4), 0]]
beside, cheeks = f"{SIDE} * 0.38", lambda gap: f"(j < 2 ? -1 : 1) * 0.38 + (j % 2 == 0 ? -1 : 1) * {gap}"
turntable = pairs([
    cyl(0.62, 0.05, [0, 0.27, 0], "steel", NEAR, hide="bottom"),
    box("bl + 1.95", 0.24, 0.12, ["(1.71 - bl) / 2", 0.30, f"{SIDE} * 0.60"], "metal", MID, count=2, round=0.006), box("bl + 1.95", 0.022, 0.2, ["(1.71 - bl) / 2", 0.535, f"{SIDE} * 0.60"], "metal", NEAR, count=2, hide="bottom"),
    box(0.16, 0.12, 1.1, ["j == 0 ? -0.42 : 0.42", 0.305, 0], "metal", NEAR, count=2, hide="front back"), box(0.16, 0.2, 1.1, [0.95, 0.30, 0], "metal", NEAR, hide="front back"), box(0.2, 0.1, 1.24, [hx(AX), 0.08, 0], "metal", NEAR), box(0.2, 0.14, 0.05, [hx(AX), 0.16, f"{SIDE} * 0.595"], "metal", NEAR, count=2),
    # the hinge: cheeks, pin and its seat
    prism(0.07, [[-0.32, 0], [0.32, 0], [0.14, 0.27, 0.12], [-0.14, 0.27, 0.12]], [hx(0), 0.52, f"{SIDE} * 0.36"], "metal", NEAR, count=2), cyl(0.065, 1.0, [hx(0), YH - 0.5, 0], "steel", NEAR, turn=[90, 0, 0]), box(0.5, 0.06, 0.34, [hx(0), 0.46, f"{SIDE} * 0.45"], "metal", NEAR, count=2),
    # the rams' feet
    prism(0.03, [[-0.13, -0.1], [0.13, -0.1], [0.09, 0.09, 0.07], [-0.09, 0.09, 0.07]], [hx(AX), AY, cheeks(0.115)], "metal", NEAR, count=4), cyl(0.035, 0.34, [hx(AX), AY - 0.17, beside], "steel", NEAR, count=2, turn=[90, 0, 0]),
    # oil pack and counterweight at the other end
    box(0.62, 0.42, 1.0, [1.36, 0.34, 0], "graphite", MID, round=0.02), box(0.5, 0.05, 0.86, [1.36, 0.76, 0], "steel", NEAR), cyl(0.13, 0.36, [1.36, 0.76, -0.18], "enamel_blue", NEAR, round=0.02, turn=[90, 0, 0]), cyl(0.045, 0.16, [1.5, 0.8, 0.3], "steel", NEAR),
    tube(0.018, [[1.1, 0.7, 0.44], [0.8, 0.60, 0.47], [hx(AX + 0.3), 0.58, 0.49], [hx(AX + 0.05), 0.36, 0.47]], [0, 0, 0], "rubber", NEAR, bend=0.08),
])
machine = [
    # fixed: the foot in its pit
    cyl(0.95, 0.05, [0, 0.03, 0], "graphite", MID, hide="bottom"), cyl(0.72, 0.19, [0, 0.08, 0], "steel_brushed", MID, hide="bottom"), ring(20, "k * 18", 0.86, 0.08, [box(0.035, 0.025, 0.035, [0, 0, 0], "steel", NEAR, hide="bottom")]), box("2 * bl + 0.6", 0.045, 0.2, [0, 0.02, 0], "graphite", NEAR, count=2, turn=[0, "45 + 90 * i", 0]),
    rides_on("table", turntable),
    boom(0,
         prism(0.44, [["0 - bl - 0.16", YH - 0.1, 0.09], ["0 - bl + 0.6", YH - 0.15], [-0.35, YH - 0.17], [-0.35, YH + 0.24], ["0 - bl + 0.9", YH + 0.17], ["0 - bl - 0.16", YH + 0.1, 0.09]], [0, 0, 0], "metal", ALL, round=0.012),
         box("(bl - 1.25) / cos(atan2(0.07, bl - 1.25))", 0.018, 0.56, ["0 - (bl - 0.55) / 2", YH + 0.198, 0], "metal", NEAR, turn=[0, 0, "atan2(0.07, bl - 1.25)"]), box("bl - 1.0", 0.018, 0.56, ["0 - (bl - 0.3) / 2", YH - 0.183, 0], "metal", NEAR), box(0.02, 0.3, 0.52, ["-0.8 - j * 0.35", YH - 0.13, 0], "metal", NEAR, count=3), pipe(0.018, [["1.9 - bl", YH - 0.02, 0.265], ["0 - bl * 0.5", YH + 0.02, 0.275], [-0.5, YH + 0.02, 0.29], [-0.42, YH + 0.06, 0.30]], [0, 0, 0], "rubber", d=0),
         cyl(0.46, 0.44, [0, YH - 0.2, 0], "metal", MID, round=0.015), cyl(0.54, 0.05, [0, YH + 0.24, 0], "steel_brushed", NEAR), cyl(0.42, 0.07, [0, YH + 0.285, 0], "steel_brushed", NEAR, hide="top bottom"),
         cyl(0.12, 0.34, [-0.72, YH + 0.23, f"{SIDE} * 0.13"], "enamel_blue", NEAR, count=2, round=0.02), cyl(0.05, 0.05, [-0.72, YH + 0.57, f"{SIDE} * 0.13"], "steel", NEAR, count=2),
         prism(0.03, [[-0.46, -0.52], [0.46, -0.52], [0.10, 0.06, 0.07], [-0.10, 0.06, 0.07]], [hx(BX), BY, cheeks(0.10)], "metal", NEAR, count=4), cyl(0.045, 0.27, [hx(BX), BY - 0.135, beside], "steel", NEAR, count=2, turn=[90, 0, 0])),
    boom(1, tube(0.08, along(-0.05, 0.78), [hx(AX), AY, beside], "enamel_night", NEAR, count=2), tube(0.092, along(0.72, 0.79), [hx(AX), AY, beside], "steel", NEAR, count=2)),
    boom(2, tube(0.06, along(-0.40, 0.40), [hx((AX + BX) / 2), round((AY + BY) / 2, 4), beside], "chrome", NEAR, count=2), tube(0.068, along(0.35, 0.405), [hx((AX + BX) / 2), round((AY + BY) / 2, 4), beside], "steel", NEAR, count=2)),
    boom(3, tube(0.042, along(-0.80, 0.02), [hx(BX), BY, beside], "chrome", NEAR, count=2), cyl(0.075, 0.13, [hx(BX), BY - 0.065, beside], "steel", NEAR, count=2, turn=[90, 0, 0])),
]


def pivot(foot, trig, a):
    """Where each of the four pieces turns. A rod and its middle stage turn by half of the lean about points of the same circle: right at both ends
    of the stroke, a hand's breadth beside it on the way. `foot`: the hinge; `a`: from there to the ram's foot."""
    far = f"{RAM} * {trig}({UP} + lean / 2)"
    return f"i == 0 ? {foot} : i == 1 ? {foot} + {a} : i == 2 ? {foot} + ({a} - {far}) / 2 : {foot} - {far}"


# ------------------------------------------------------------------ the deck
skirt = lambda lv, many: lathe([["rd + 0.012", 0.03], ["rd + 0.012", DK - 0.15]], [0, 0, 0], BODY, lv, count=many, pick="i", sweep=f"360 / ({many})", turn=[0, f"i * 360 / ({many}) - 90", 0])
nose = lambda q: f"rd + {round(0.94 - 0.3 * q, 3)}"  # where a tread ends
deck = pairs([
    cyl("rr + 0.2", 0.025, [0, 0, 0], "concrete_dark", ALL, hide="bottom"),
    lathe([["rr + 0.17", DK], ["rr + 0.17", 0.02]], [0, 0, 0], "graphite", MID), lathe([["rd", DK], ["rr + 0.17", DK]], [0, 0, 0], "floor_planks", ALL, grain="y"),
    lathe([["rd + 0.02", DK - 0.15], ["rd + 0.05", DK - 0.14], ["rd + 0.05", DK], ["rd - 0.05", DK + 0.006]], [0, 0, 0], "pd", MID), lamps([band("rd + 0.056", DK - 0.133)], "pb"),
    skirt(MID, "nb"), skirt(FAR, 12), ring("nb", "k * 360 / nb", "rd + 0.03", 0, [box(0.07, DK - 0.12, 0.05, [0, 0, 0], "pd", NEAR, hide="top bottom")]),
    ring("nb", "(k + 0.5) * 360 / nb", "rd + 0.03", 0.18, [prism(0.03, diamond(0.42, 0.105), [0, 0, 0], "pd", NEAR), prism(0.04, diamond(0.24, 0.06), [0, 0, 0], ["pc", "pa", "pb"], NEAR, pick="k")]),
    lathe([["rr + 0.24", DK + 0.004], ["rr + 0.17", DK + 0.004]], [0, 0, 0], "safety_yellow", MID),
    # the steps at the front, with their rails
    *[p for q in (1, 2) for p in (box(2.5, 0.03, 0.31, [0, DK / 3 * q - 0.03, f"{nose(q)} - 0.155"], "tread_bright", MID), box(2.5, DK / 3 - 0.03, 0.02, [0, DK / 3 * (q - 1), f"{nose(q)} - 0.02"], "pa", MID, hide="top bottom"), box(2.5, 0.012, 0.04, [0, DK / 3 * q - 0.004, f"{nose(q)} - 0.02"], "safety_yellow", NEAR))],
    prism(0.05, [[0, 0], [0.66, 0], [0.66, 0.14], [0.36, 0.14], [0.36, 0.30], [0.05, 0.30], [0.05, DK - 0.02], [0, DK - 0.02]], [f"{SIDE} * 1.275", 0, "rd"], "metal", NEAR, count=2, turn=[0, -90, 0]),
    pipe(0.024, [[0, 0, 0], [0, 0.95, 0], [0, DK + 0.95, -0.70], [0, DK, -0.70]], [f"{SIDE} * 1.28", 0, "rd + 0.62"], "metal", MID, d=0.12, count=2), pipe(0.016, [[0, 0.5, 0], [0, DK + 0.5, -0.70]], [f"{SIDE} * 1.28", 0, "rd + 0.62"], "metal", NEAR, count=2),
    # the way out: a landing on the left and a long ramp along the deck
    box(1.24, 0.05, 1.3, ["0 - rd - 0.58", DK - 0.052, 0], "tread_bright", MID), box(0.06, DK - 0.05, 0.06, ["0 - rd - 1.14", 0, f"{SIDE} * 0.59"], "metal", NEAR, count=2),
    prism(1.1, [[0.65, DK - 0.054], ["rl + 0.55", 0], ["rl + 0.65", 0.006], [0.65, DK - 0.004]], ["0 - rd - 0.65", 0, 0], "tread_bright", ALL, turn=[0, -90, 0]),
    prism(0.05, [[0.65, 0], ["rl + 0.65", 0], ["rl + 0.65", 0.05], [0.65, DK + 0.03]], ["0 - rd - 0.65 + " + SIDE + " * 0.57", 0, 0], "pa", ALL, count=2, turn=[0, -90, 0]),
    pipe(0.024, [[0, 0, "rl + 0.6"], [0, 0.86, "rl + 0.6"], [0, 0.94, "rl + 0.55"], [0, 0.97, "rl + 0.45"], [0, DK + 0.94, 0.80], [0, DK + 0.93, 0.70], [0, DK + 0.85, 0.66], [0, DK, 0.66]], ["0 - rd - 0.65 + " + SIDE + " * 0.57", 0, 0], "metal", MID, d=0, count=2), pipe(0.016, [[0, 0.5, "rl + 0.6"], [0, DK + 0.5, 0.66]], ["0 - rd - 0.65 + " + SIDE + " * 0.57", 0, 0], "metal", NEAR, count=2),
    box(0.035, 0.93, 0.035, ["0 - rd - 0.65 + (i < 3 ? -0.57 : 0.57)", f"{DK} * (0.75 - (i % 3) / 4)", "0.66 + rl * (i % 3 + 1) / 4"], "metal", NEAR, count=6),
    pipe(0.024, [[0, 0, 0.66], [0, 0.95, 0.66], [0, 0.95, -0.62], [1.14, 0.95, -0.62], [1.14, 0, -0.62]], ["0 - rd - 1.22", DK, 0], "metal", MID, d=0.12), pipe(0.016, [[0, 0.5, 0.66], [0, 0.5, -0.62], [1.14, 0.5, -0.62]], ["0 - rd - 1.22", DK, 0], "metal", NEAR),
])

# ------------------------------------------------------------------ the fence: slats between posts, a sun in the middle of each bay; masts and arches of bulbs over it
slot = lambda q, n: [f"0 - bw + 0.03 + (2 * bw - 0.036) * {q} / {n}", f"0 - bw + 0.006 + (2 * bw - 0.036) * {q + 1} / {n}"]
bay = lambda n, lv: prism(0.02, [["0 - bw", 0.08], ["bw", 0.08], ["bw", 1.02], ["0 - bw", 1.02]], [0, 0, 0], "bars", lv, holes=[[[a, 0.12], [b, 0.12], [b, 0.86], [a, 0.86]] for a, b in (slot(q, n) for q in range(n))])
MAST = 2.45
over_ = [[f"(rf + 0.1) * sin(am + da * {q} / 8)", round(MAST - 0.06 + 0.55 * si(22.5 * q), 4), f"(rf + 0.1) * cos(am + da * {q} / 8)"] for q in range(9)]
fence, masts = [], []
for first, span, bays, stretches in (("gin", "(270 - gout - gin)", "n1", "m1"), ("(270 + gout)", "(90 - gout - gin)", "n2", "m2")):
    fence += [ring(bays, f"{first} + {span} * (k + 0.5) / {bays}", f"rf * cos({span} / {bays} / 2)", DK, [bay(14, NEAR), bay(3, [1, 1]), box("2 * bw", 0.04, 0.06, [0, 1.02, 0], "bars", MID, hide="left right"), prism(0.03, star(0.2, 0.11, 8), [0, 0.5, 0.012], ["pa", "pb", "pc"], NEAR, pick="k"), prism(0.03, star(0.16, 0.16, 3), [0, 0.5, 0.012], ["pa", "pb", "pc"], [1, 1], pick="k"), prism(0.045, star(0.078, 0.078, 5), [0, 0.5, 0.018], "pd", NEAR)], more=dict(bw=f"rf * sin({span} / {bays} / 2) - 0.03")),
              ring(f"{bays} + 1", f"{first} + {span} * k / {bays}", "rf", DK, [box(0.065, 1.08, 0.065, [0, 0, 0], "bars", MID, hide="top bottom"), prism(0.07, star(0.055, 0.055, 4), [0, 1.13, 0], "fair_gold", NEAR)]),
              lathe([["rf + 0.02", 0.96], ["rf + 0.02", 1.06], ["rf - 0.02", 1.06], ["rf - 0.02", 0.96]], [0, DK, 0], "bars", FAR, sweep=span, turn=[0, f"{first} - 90", 0])]
    masts += [ring(f"{stretches} + 1", f"{first} + {span} * k / {stretches}", "rf + 0.1", DK, [box(0.16, 0.02, 0.16, [0, 0, 0], "steel", NEAR), box(0.07, 1.25, 0.07, [0, 0, 0], "pd", MID, hide="top bottom"), *sun([0, MAST + 0.2, 0.05])]),
              lamps(ring(f"{stretches} + 1", f"{first} + {span} * k / {stretches}", "rf + 0.1", DK, [box(0.12, MAST - 1.2, 0.12, [0, 1.2, 0], "hat_bulbs_party", ALL, hide="bottom")])),
              lamps([bulb_bar(over_[::step], [0, DK, 0], "hat_bulbs_gold", lv, count=stretches, let=dict(da=f"{span} / {stretches}", am=f"{first} + {span} * i / {stretches}")) for step, lv in ((1, MID), (4, FAR))])]
masts = [{**p, "when": f"({p['when']}) && arches" if "when" in p else "arches"} for p in flat_list(masts)]

LEAF = [[0.04, 0.10], [1.2, 0.10], [1.2, 0.92], [0.62, 1.12], [0.04, 0.92]]
leaf = lambda text: [prism(0.03, LEAF, [0, 0, 0], "pa", ALL), prism(0.04, LEAF, [0, 0, 0], "pd", NEAR, holes=[[[0.09, 0.15], [1.15, 0.15], [1.15, 0.89], [0.62, 1.06], [0.09, 0.89]]]),
                     [part("tube", "pb", NEAR, [round(0.62 + mx, 4), round(0.48 + my, 4), 0.022 + 0.0008 * (q % 4)], points=SECTION(0.022, 4), path=[[round(-long / 2 * co(a), 4), round(-long / 2 * si(a), 4), 0], [round(long / 2 * co(a), 4), round(long / 2 * si(a), 4), 0]]) for q, (mx, my, long, a) in enumerate(word(text, 0.2))] if text else [prism(0.05, star(0.24, 0.13, 10), [0.62, 0.56, 0], "pb", NEAR), prism(0.06, star(0.1, 0.1, 9), [0.62, 0.56, 0], "pc", NEAR)],
                     cyl(0.02, 0.09, [0.03, "0.2 + 0.56 * j", 0], "steel", NEAR, count=2), box(0.05, 0.1, 0.07, [1.17, 0.6, 0], "steel", NEAR)]
GATES = [("0 - 1.25", "rf * cos(gin)", "0", "ENTER", 92, ("Entrada, folha esquerda", "Way in, left leaf")), ("1.25", "rf * cos(gin)", "180", None, -92, ("Entrada, folha direita", "Way in, right leaf")), ("0 - rf * cos(gout)", "0 - 0.62", "-90", "EXIT", -92, ("Saída", "Way out"))]
gates = [rides_on(f"gate{q}", at_(x, DK, z, leaf(text), yaw)) for q, (x, z, yaw, text, _, _) in enumerate(GATES)]

# ------------------------------------------------------------------ the sign over the steps
ZS, SL, ST = "(rd + 0.36)", 2.4, 1.98  # its plane, its foot and how tall its board is
BOARD = [[-2.05, 0], [2.05, 0], [2.42, ST, 0, -0.16], [-2.42, ST]]
HEAD = [[x, round(ST - 0.16 * (1 - (x / 2.42) ** 2), 4), 0] for x in (2.42, 1.6, 0.8, 0, -0.8, -1.6, -2.42)]
SLANT = math.degrees(math.atan2(ST, 0.37))
horn = lambda s: [[s * 2.42, ST, 0], [s * 2.42, ST + 0.16, 0], [s * 2.38, ST + 0.32, 0], [s * 2.43, ST + 0.46, 0]]
leg = lambda s: [[s * 1.62, 0.02, 0], [s * 1.60, 0.8, 0], [s * 1.62, 1.5, 0], [s * 1.74, 2.1, 0], [s * 1.98, SL + 0.02, 0]]
EMBLEM = [[-0.86, 0.10, 0.05], [-0.62, 0.0], [0.62, 0.0], [0.86, 0.10, 0.05], [0.80, 0.22, 0.05], [0.40, 0.15], [0.24, 0.55, 0.06], [0, 0.72, 0.08], [-0.24, 0.55, 0.06], [-0.40, 0.15], [-0.80, 0.22, 0.05]]
back, top = "rf * cos(gin)", SL + 0.4
strokes = lambda text, cap, y: [lettered(text, cap, 0, y, f"{ZS} + 0.12", 0.17, 0.17, "pa", MID), lamps(lettered(text, cap, 0, y, f"{ZS} + 0.17", 0.12, 0.12, "hat_bulbs_gold", MID, True), "pb")]
sign = [
    prism(0.2, BOARD, [0, SL, ZS], "enamel_night", ALL), prism(0.24, [[-1.92, 0.12], [1.92, 0.12], [2.22, ST - 0.17, 0, -0.14], [-2.22, ST - 0.17]], [0, SL, ZS], "pc", ALL), box("i == 0 ? 3.4 : 1.3", 0.42, 0.05, [0, f"{SL} + (i == 0 ? 1.06 : 0.28)", f"{ZS} + 0.15"], "pb", FAR, count=2, hide="back left right top bottom"), lamps([bulb_bar(HEAD, [0, SL, f"{ZS} + 0.08"]), box(4.2, 0.12, 0.12, [0, SL - 0.06, f"{ZS} + 0.081"], "hat_bulbs_gold", MID), box(2.04, 0.12, 0.12, [f"{SIDE} * 2.235", SL + ST / 2 - 0.06, f"{ZS} + 0.082"], "hat_bulbs_gold", MID, count=2, let=dict(j="i"), turn=[0, 0, f"{SIDE} * {SLANT:.2f}"])], "pb"),
    strokes("MEXICAN", 0.57, SL + 0.98), strokes("HAT", 0.5, SL + 0.24), prism(0.06, star(0.17, 0.08, 8), [f"{SIDE} * 1.25", SL + 0.50, f"{ZS} + 0.14"], "pb", MID, count=2, let=dict(j="i")),
    *[p for s in (-1, 1) for p in (lamps([bulb_bar(horn(s), [0, SL, ZS], "hat_bulbs_party", ALL), bulb_bar(leg(s), [0, 0, ZS], "hat_bulbs_party", ALL)]), sun([s * 2.5, SL + ST + 0.61, ZS]), box(0.34, 0.025, 0.34, [s * 1.62, 0, ZS], "steel", NEAR),
                                   bar(0.03, [[s * 1.3, DK, back], [s * 1.3, top, back], [s * 1.85, top, f"{ZS} - 0.08"]], [0, 0, 0], "pd", MID), bar(0.022, [[s * 1.3, 1.7, back], [s * 1.85, SL + 0.3, f"{ZS} - 0.08"]], [0, 0, 0], "pd", NEAR), bar(0.018, [[s * 1.3, top, back], [s * -1.85, top, f"{ZS} - 0.08"]], [0, 0, 0], "pd", NEAR))],
    bar(0.022, [[-1.3, top, back], [1.3, top, back]], [0, 0, 0], "pd", NEAR),
    # a small sombrero sits on the board
    prism(0.14, EMBLEM, [0, SL + ST - 0.13, ZS], "pb", ALL), prism(0.17, [[-0.36, 0.17], [0.36, 0.17], [0.31, 0.29], [-0.31, 0.29]], [0, SL + ST - 0.13, ZS], "pa", MID), prism(0.17, [[-0.70, 0.07], [0.70, 0.07], [0.66, 0.11], [-0.66, 0.11]], [0, SL + ST - 0.13, ZS], "pc", NEAR), prism(0.17, diamond(0.05, 0.07), ["0.12 * (i - 1)", SL + ST + 0.28, ZS], "pa", NEAR, count=3),
]

# ------------------------------------------------------------------ the operator's hut, of adobe, tiled; its window looks to +z, its door is behind
HW, HD, HF, HH = 2.0, 1.8, 0.32, 2.15
hole = lambda w, y, h, t=0: [[-w / 2 - t, y - t], [w / 2 + t, y - t], [w / 2 + t, y + h, 0, w * 0.42 + t], [-w / 2 - t, y + h]]
face = lambda w: [[-w / 2, 0], [w / 2, 0], [w / 2, HH], [-w / 2, HH]]
EAVE = HD / 2 + 0.3
hut = [
    box(HW + 0.3, HF, HD + 0.3, [0, 0, 0], "stone_rubble", MID, hide="bottom", round=0.012), box(0.9, HF / 2, 0.3, [0, 0, -HD / 2 - 0.29], "stone_rubble", NEAR, hide="bottom", round=0.01),
    prism(0.14, face(HW), [0, HF, HD / 2 - 0.07], "adobe", MID, holes=[hole(1.3, 0.95, 0.56)]), prism(0.03, hole(1.3, 0.95, 0.56, 0.07), [0, HF, HD / 2 + 0.01], "pc", NEAR, holes=[hole(1.3, 0.95, 0.56)]),
    prism(0.14, face(HD - 0.28), [f"{SIDE} * {HW / 2 - 0.07}", HF, 0], "adobe", MID, count=2, turn=[0, 90, 0], holes=[hole(0.8, 0.95, 0.70)]), prism(0.03, hole(0.8, 0.95, 0.70, 0.07), [f"{SIDE} * {HW / 2 + 0.01}", HF, 0], "pc", NEAR, count=2, turn=[0, 90, 0], holes=[hole(0.8, 0.95, 0.70)]),
    prism(0.14, face(HW), [0, HF, -HD / 2 + 0.07], "adobe", MID, holes=[hole(0.86, 0.02, 1.65)]), prism(0.05, hole(0.84, 0.03, 1.64), [0, HF, -HD / 2 + 0.05], "painted_navy", MID), box(0.012, 1.7, 0.06, ["0.21 * (j - 1)", HF + 0.05, -HD / 2 + 0.05], "shadow_gap", NEAR, count=3), cyl(0.022, 0.05, [0.32, HF + 0.92, -HD / 2 - 0.01], "brass", NEAR, turn=[90, 0, 0]),
    box(HW - 0.28, 0.02, HD - 0.28, [0, HF, 0], "roof_clay_pale", NEAR, hide="bottom"), box(HW - 0.2, 0.05, 0.5, [0, HF + 0.90, HD / 2 - 0.16], "oak_smoked", MID, round=0.008), prism(0.8, [[0, 0], [0.32, 0], [0.32, 0.05], [0, 0.16]], [0, HF + 0.95, HD / 2 - 0.40], "graphite", NEAR, turn=[0, -90, 0]), cyl(0.024, 0.02, ["0.24 - 0.12 * j", HF + 1.045, HD / 2 - 0.28], ["signal_green", "signal_amber", "signal_red", "led_blue"], NEAR, count=4, pick="j"), box(0.03, 0.16, 0.03, [-0.3, HF + 1.02, HD / 2 - 0.24], "enamel_red", NEAR),
    cyl(0.17, 0.05, [0, HF + 0.62, -0.05], "oak_smoked", NEAR), cyl(0.03, 0.60, [0, HF + 0.02, -0.05], "steel", NEAR, hide="top bottom"),
    # gables, beams that stand out of the wall, the two slopes and their ridge
    prism(0.14, [[-HD / 2, 0], [HD / 2, 0], [0, 0.42]], [f"{SIDE} * {HW / 2 - 0.07}", HF + HH, 0], "adobe", MID, count=2, turn=[0, 90, 0]), prism(0.34, SECTION(0.058, 8), [f"{-HW / 2 + 0.2} + {(HW - 0.4) / 5} * (j % 6)", HF + HH - 0.29, f"(j < 6 ? 1 : -1) * {HD / 2 + 0.05}"], "oak_smoked", NEAR, count=12),
    *[sheet(0.05, [[s * (-HW / 2 - 0.22), 0, s * EAVE], [s * (HW / 2 + 0.22), 0, s * EAVE], [s * (HW / 2 + 0.22), 0.62, 0], [s * (-HW / 2 - 0.22), 0.62, 0]], [0, HF + HH - 0.13, 0], "roof_clay", MID, fit=True) for s in (1, -1)],
    prism(HW + 0.5, [[-0.11, -0.05], [0.11, -0.05], [0.07, 0.04], [0, 0.07], [-0.07, 0.04]], [0, HF + HH + 0.52, 0], "terracotta", MID, turn=[0, 90, 0]),
    box(HW, HF + HH, HD, [0, 0, 0], "adobe", FAR, hide="bottom top"), prism(HW + 0.4, [[-EAVE, 0], [EAVE, 0], [0, 0.62]], [0, HF + HH - 0.1, 0], "roof_clay", FAR, turn=[0, 90, 0]),
]
hut = at_("hx_", 0, "hx_", hut, "225") + lamps(at_("hx_", 0, "hx_", [box(HW + 0.4, 0.12, 0.03, [0, HF + HH - 0.22, f"{SIDE} * {EAVE + 0.01}"], "hat_bulbs_gold", MID, count=2)], "225"), "pb")


def cactus(x, z, s):
    """A saguaro of painted fibreglass in a pot of clay: ribbed trunk, two arms, flowers."""
    ribs = lambda r: [[round((r if q % 2 == 0 else r * 0.8) * co(q * 18), 4), round((r if q % 2 == 0 else r * 0.8) * si(q * 18), 4)] for q in range(20)]
    dome = lambda r, dx, y: [lathe([[r * 0.95, 0], [r * 0.72, r * 0.62], [0, r * 0.95]], [f"{x} + {round(dx, 3)}", y, z], "enamel_green", NEAR), box(0.09, 0.07, 0.09, [f"{x} + {round(dx, 3)}", y + r * 0.85, z], "enamel_pink", NEAR, turn=[0, 45, 0], hide="bottom")]
    limb = lambda out_, y, up: [part("tube", "enamel_green", MID, [x, 0, z], points=ribs(0.105), path=[[0, y * s, 0], [out_ * s, (y + 0.03) * s, 0], [out_ * 1.25 * s, (y + 0.14) * s, 0], [out_ * 1.25 * s, (y + up) * s, 0]]), dome(0.1, out_ * 1.25 * s, (y + up) * s)]
    return [cyl(0.27, 0.46, [x, 0, z], "terracotta", ALL, top=0.40), cyl(0.45, 0.09, [x, 0.45, z], "terracotta", MID), part("tube", "enamel_green", ALL, [x, 0, z], points=ribs(0.17), path=[[0, 0.5, 0], [0, 2.1 * s, 0]]), dome(0.165, 0, 2.1 * s), limb(0.34, 1.05, 0.62), limb(-0.30, 1.3, 0.5)]


garden = [cactus("0 - w / 2 + 1.35", "w / 2 - 0.62", 1.15), cactus("w / 2 - 1.1", "1.0 - w / 2", 1.3)]

car_at = "floor(i / 2) * 360 / nc"
ride = recipe("mexican_hat", "Mexican hat", "Medidas de mercado: brinquedo tipo Trabant (chapéu mexicano) com 20 carros para dois, 40 lugares; a placa de um deles diz lança até 45 graus, disco até 22 voltas por minuto e base até 11 no sentido contrário. Pelas fotografias: disco de 9 a 10 m, piso com grade de 13 a 15 m, copa do chapéu de 2,5 a 3,5 m",
    ["w", "h", "w"],
    [length("w", "Largura com piso e escadas", "Width with deck and steps", 16.5, 14, 18, "r"), length("h", "Altura do chapéu", "Height of the hat", 5.4, 5.2, 6.6, "y"), angle("lean", "Inclinação máxima", "Most it leans", 42, 25, 45),
     PAINT("pa", "Primeira cor (copa, aro, carros)", "First colour (crown, rim, cars)", "enamel_red"), PAINT("pb", "Segunda cor (aba, carros)", "Second colour (brim, cars)", "enamel_yellow"), PAINT("pc", "Terceira cor (borda, carros)", "Third colour (edge, cars)", "enamel_turquoise"), PAINT("pd", "Cor clara (copa, molduras)", "Light colour (crown, frames)", "enamel_cream"),
     stuff("seat", "Assentos", "Seats", "leather_black", "leather plastic fabric"), PAINT("metal", "Estrutura", "Structure", "enamel_blue"), PAINT("bars", "Grade", "Fence", "iron_black"), switch("arches", "Arcos de lâmpadas", "Arches of bulbs", True), switch("lit", "Luzes", "Lights", True)],
    [deck, machine, rides_on("spin", hat), ring("nc", "k * 360 / nc", "rm", YF, lap_bar, "bar"), fence, masts, gates, sign, hut, garden],
    dict(rd="w / 2 - 1.28", rf="rd - 0.1", rr="rd - 2.07", ri="rr - 1.30", rm="rr - 0.655", r1="ri - 0.5", rc="0.315 * rr", rise="0.17 * rr", slope="(rise - 0.12) / (r1 - rc)", tilt="atan2(rise - 0.12, r1 - rc)", yc=f"{YF} + rise", hc="h - yc - 0.21",
         nc="2 * round(pi * rm / 1.33)", na="nc / 2", nd="clamp(round(2 * pi * rc * 0.72 / 0.88), 6, 10)", dw_="0.23 * rc / 1.55", bl=f"clamp(rr - ({YH} + {round(YS - 0.03 - YH, 3)} * cos(lean) - 0.23) / sin(lean), rr * 0.62, rr - 0.7)",
         gin="atan2(1.25, sqrt(rf * rf - 1.5625))", gout="atan2(0.65, sqrt(rf * rf - 0.4225))", nb="round(2 * pi * rd / 2.4)", n1="round(pi * rf * (270 - gout - gin) / 180 / 2.1)", n2="round(pi * rf * (90 - gout - gin) / 180 / 2.1)", m1="round(n1 / 2)", m2="2", rl=f"min({DK} * 12, w / 2 - 0.85)", hx_="w / 2 - 1.75"),
    over=0.14, loose=True, clear=dict(front=2),
    moving=[dict(id="spin", name=two("Girar", "Turn"), kind="hinge", axis=[0, 1, 0], at=[0, 0, 0], open=360, seconds=4, loop=True, on="lean"), dict(id="lean", name=two("Inclinar", "Lean"), say=dict(pt=["Inclinar", "Baixar"], en=["Tilt", "Lower"]), kind="hinge", each=4, axis=[0, 0, 1], at=[pivot("0 - bl", "cos", round(RAM * co(LOW), 4)), pivot(YH, "sin", round(RAM * si(LOW), 4)), 0], open="i == 0 ? lean : lean / 2", seconds=7, on="table"),
            dict(id="table", **{"with": "spin"}, name=two("Base girando", "Turntable"), kind="hinge", axis=[0, 1, 0], at=[0, 0, 0], open=-360, seconds=8, loop=True),
            dict(id="bar", name=two("Travas", "Lap bars"), say=dict(pt=["Levantar", "Baixar"], en=["Raise", "Lower"]), kind="hinge", each="nc", axis=["sin(i * 360 / nc)", 0, "cos(i * 360 / nc)"], at=["rm * sin(i * 360 / nc)", YF + 0.62, "rm * cos(i * 360 / nc)"], open=62, seconds=1.5, on="spin"),
            *[dict(id=f"gate{q}", name=two(*name), kind="hinge", axis=[0, 1, 0], at=[x, 0, z], open=o, seconds=1.2) for q, (x, z, _, _, o, name) in enumerate(GATES)]],
    lights=[dict(moves="spin", at=["r1 * 0.62 * sin(i * 120)", 0.9, "r1 * 0.62 * cos(i * 120)"], count=3, lumens=2600, kelvin=2700, when="lit"), dict(moves="spin", at=["r1 * sin(i * 120 + 60)", "yc + 1.3", "r1 * cos(i * 120 + 60)"], count=3, lumens=2600, kelvin=2800, when="lit"), dict(at=[0, 3.2, "rd + 1.6"], lumens=2200, kelvin=2800, when="lit"), dict(at=["hx_", 2.1, "hx_"], lumens=700, kelvin=2900, when="lit")],
    anchors=[anchor("ride", "sit", [f"(rm + (i % 2 == 0 ? -0.27 : 0.27)) * sin({car_at}) - 0.15 * cos({car_at})", YF + 0.42, f"(rm + (i % 2 == 0 ? -0.27 : 0.27)) * cos({car_at}) + 0.15 * sin({car_at})"], f"{car_at} + 90", count="2 * nc"), anchor("way_in", "stand", [0, DK, "rf - 0.6"], 180), anchor("way_out", "stand", ["0 - rf + 0.6", DK, 0], -90), anchor("operator", "hand", ["hx_ - 0.35", HF + 1.0, "hx_ - 0.35"], 225)],
    facts=[fact("seats", "Lugares", "Seats", "2 * nc"), fact("cars", "Carros", "Cars", "nc"), fact("dish", "Diâmetro do disco", "Diameter of the dish", "2 * rr", "m"), fact("raised", "Altura do carro mais alto, inclinado", "Highest car when it leans", f"{YH} + (bl + rr) * sin(lean) + 1.5 * cos(lean)", "m")])

if __name__ == "__main__":
    save(ride)
