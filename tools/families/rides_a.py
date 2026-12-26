"""city.rides, what swings and falls, and the roller coaster: a closed circuit whose rails, ties and train all follow one line.
The fairground's common pieces come from rides_b.py; what is straight (platforms, fences, legs) is here. Usage: python tools/families/rides_a.py"""
import math
import re

from lib import *
from facade import wide_of, word
from parts import on, v
from rides_b import BULBS, FIRST, FENCE, LIT, LOUD, M, PAINT, SEATS, SECOND, STEEL, at_, booth, bulb, co, polygon, ring, si, star

two_ = "(i % 2 == 0 ? -1 : 1)"  # the first copy of a pair, then the second
r4 = lambda x: f"{x:.4f}".rstrip("0").rstrip(".") if abs(x) > 5e-5 else "0"
SQUARE = lambda r: [[-r, -r], [r, -r], [r, r], [-r, r]]
strip = lambda wide, thick, path, at, m, lv=MID, **k: part("tube", m, lv, at, points=[[-wide / 2, -thick / 2], [wide / 2, -thick / 2], [wide / 2, thick / 2], [-wide / 2, thick / 2]], path=path, **k)  # a flat bar led along a path: 8 triangles to a stretch
rod = lambda r, path, at, m, lv=MID, **k: strip(2 * r, 2 * r, path, at, m, lv, **k)
wheel = lambda r, wide, at, m, lv=NEAR, corners=8, **k: prism(wide, polygon(r, corners, 180 / corners), at, m, lv, **k)  # a wheel in few triangles; its axle along z


# ------------------------------------------------------------------ seats: the rider looks to +x, at the middle of the seat's foot
SEAT = [[-0.1, 0], [0.4, 0], [0.42, 0.13], [0.08, 0.1], [-0.06, 0.62], [-0.02, 0.7], [-0.06, 0.94], [-0.18, 0.92], [-0.2, 0.6]]
YOKE = [[-0.1, 0.65], [0.02, 0.73], [0.13, 0.64], [0.19, 0.45], [0.2, 0.22], [0.28, 0.22], [0.27, 0.49], [0.18, 0.75], [0.02, 0.83], [-0.12, 0.74]]
PIVOT = (-0.1, 0.7)  # what the shoulder bars turn about


def seat(place, m="seat", **k):
    """A shell with its headrest."""
    return [prism(0.44, SEAT, place(0, 0, 0), m, NEAR, **k), box(0.3, 0.035, 0.36, place(0.23, 0.115, 0), "leather_black", NEAR, hide="bottom", **k), box(0.03, 0.42, 0.34, place(0.035, 0.18, 0), "leather_black", NEAR, turn=[0, 0, 15], hide="left", **k)]


def yoke(place, m="guard", **k):
    """Two padded bars over the shoulders and the pad across the lap."""
    return [prism(0.07, YOKE, place(0, 0, z), m, NEAR, **k) for z in (-0.13, 0.13)] + [box(0.08, 0.13, 0.36, place(0.24, 0.17, 0), "plastic_black", NEAR, **k)]


# ------------------------------------------------------------------ the coaster's line
def loop_line(steps=26, q=2.6):
    """A loop one unit high: a wide curve at its foot, a tight one at its top, and a sideways lead that keeps the way out clear of the way in.
    The lead leans one way low down and the other way at the top, so that a train carried round it is level again at its end. Gives, for each point,
    x, y, the lead z (1 where the two ways cross), and how far the side and the height of the train lean for each unit of lead over height."""
    fine = 40
    curve = lambda a: 1 / q + (1 - 1 / q) * (1 + math.cos(a)) / 2

    def drawn(c0, lead):
        lean = lambda a: c0 + math.cos(a) - 0.6 * math.cos(2 * a) - 0.4 * math.cos(3 * a)
        at, out = [0.0, 0.0, 0.0], [(0.0, 0.0, 0.0)]
        for k in range(steps * fine):
            a = (k + 0.5) * 2 * math.pi / steps / fine
            ds = curve(a) * 2 * math.pi / steps / fine
            at = [at[0] + math.cos(a) * ds, at[1] + math.sin(a) * ds, at[2] + lean(a) * ds * lead]
            if (k + 1) % fine == 0:
                out.append(tuple(at))
        tall = max(p[1] for p in out)
        return [tuple(x / tall for x in p) for p in out]

    def carried(line):
        cross = lambda a, b: [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
        dot = lambda a, b: sum(x * y for x, y in zip(a, b))
        unit = lambda a: [x / math.sqrt(dot(a, a)) for x in a]
        ways = [[1.0, 0.0, 0.0]] + [unit([b - a for a, b in zip(p, n)]) for p, n in zip(line, line[1:])] + [[1.0, 0.0, 0.0]]
        s, sides = [0.0, 0.0, 1.0], [[0.0, 0.0, 1.0]]
        for a, b in zip(ways, ways[1:]):
            axis, c = cross(a, b), dot(a, b)
            w, g = cross(axis, s), dot(axis, s) / (1 + c)
            s = unit([x * c + y + u * g for x, y, u in zip(s, w, axis)])
            sides.append(s)
        return ways, sides

    lead, low, high = 0.27, -0.3, 0.3
    left = lambda c0: carried(drawn(c0, lead))[1][-1][1]  # how far from level the train comes out
    way = 1 if left(high) > left(low) else -1
    for _ in range(40):
        c0 = (low + high) / 2
        low, high = (low, c0) if left(c0) * way > 0 else (c0, high)
    line = drawn(c0, lead)
    ways, sides = carried(line)
    rise, fall = line[: steps // 2 + 1], line[steps // 2:][::-1]
    height = lambda half, x: next(((a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0])), a[2] + (b[2] - a[2]) * (x - a[0]) / (b[0] - a[0])) for a, b in zip(half, half[1:]) if min(a[0], b[0]) <= x <= max(a[0], b[0]))
    middle = line[-1][0] / 2
    apart = abs(height(fall, middle)[1] - height(rise, middle)[1])
    out = []
    for k, p in enumerate(line):
        s = [(a + b) / 2 for a, b in zip(sides[k], sides[k + 1])]
        t = [a + b for a, b in zip(ways[k], ways[k + 1])]
        size = math.sqrt(sum(x * x for x in t))
        t = [x / size for x in t]
        u = [s[1] * t[2] - s[2] * t[1], s[2] * t[0] - s[0] * t[2], s[0] * t[1] - s[1] * t[0]]
        out.append(dict(x=p[0], y=p[1], z=p[2] / apart, sx=s[0] / apart, sy=s[1] / apart, ux=u[0], uy=u[1], uz=u[2] / apart))
    return out


LOOP = loop_line()
FORWARD, LEAD = LOOP[-1]["x"], LOOP[-1]["z"]


def ease(t, a, b):
    """How far up a slope is at t (0 to 1), and how steep there: its foot is eased over the share a of its length, its head over b."""
    top = 1 / (1 - (a + b) / 2)
    if t < a:
        return top * t * t / 2 / a, top * t / a
    if t > 1 - b:
        return 1 - top * (1 - t) ** 2 / 2 / b, top * (1 - t) / b
    return top * (t - a / 2), top


GAUGE, DEEP = 0.5, 0.46  # from the middle to a rail, and down to the middle of the spine
line, sums = [], {}  # each point: x, y, z, the rail's side and the height of the train there, as formulas


def point(x, y, z, side=("0", "0", "1"), up=("0", "1", "0")):
    k = len(line)
    out = []
    for a, q in zip("xyz", (x, y, z)):
        if any(c in q for c in "*+/?"):
            sums[f"{a}{k}_"] = q
            q = f"{a}{k}_"
        out.append(q)
    line.append(dict(at=out, side=side, up=up))
    return k


def slope(x0, long, y0, rise, a, b, ts):
    """Points on a slope along +x, up or down; the train's height leans with the steepness there."""
    for t in ts:
        far, steep = ease(t, a, b)
        name = f"p{len(line)}_"
        sums[name] = f"atan2(({rise}) * {r4(steep)}, {long})"
        point(f"{x0} + {long} * {r4(t)}", f"{y0} + ({rise}) * {r4(far)}", "za", up=(f"0 - sin({name})", f"cos({name})", "0"))


def bend_of(first, cx, cz, r, y, steps, skip_last=False):
    """Half a turn on the level, from `first` degrees (0: heading +x at the front of the circle)."""
    for q in range(1, steps + 1 - skip_last):
        a = first + 180 * q / steps
        point(f"{cx} + {r} * {r4(si(a))}", y, f"{cz} + {r} * {r4(co(a))}", side=(r4(si(a)), "0", r4(co(a))))


LIFT, DROP, TURN, HILLS = (0.2, 0.2), (0.3, 0.38), 16, 30
steps_of = lambda a, b, n, m: [a * q / n for q in range(1, n + 1)] + [1 - b + b * q / m for q in range(m + 1)]
station = point("xs", "yb", "za")
foot = point("xl", "yb", "za")
slope("xl", "ll_", "yb", "yc - yb", *LIFT, steps_of(*LIFT, 4, 4))
crest = len(line) - 1
point("xc_", "yc", "za")
slope("xc_", "ld_", "yc", "yv - yc", *DROP, steps_of(*DROP, 5, 6))
low_end = len(line) - 1
loop_in = point("xq", "yv", "za")
for q, p in enumerate(LOOP[1:], 1):
    u = q / (len(LOOP) - 1)
    lean = [f"{r4(p[a])} * lean_" if abs(p[a]) > 5e-5 else "0" for a in ("sx", "sy", "uz")]
    slant = f"atan2(0.28 * 180 * {r4(si(360 * u))} * 3.14159 / 180, 1)"
    point(f"xq + (loop ? hl * {r4(p['x'])} : lo * {r4(u)})", f"yv + (loop ? hl * {r4(p['y'])} : lo * {r4(0.14 - 0.14 * co(360 * u))})", f"za - lead * {r4(p['z'])}",
          side=(lean[0], lean[1], "1"), up=(f"(loop ? {r4(p['ux'])} : {r4(-math.sin(math.atan(0.14 * 2 * math.pi * si(360 * u))))})", f"(loop ? {r4(p['uy'])} : {r4(math.cos(math.atan(0.14 * 2 * math.pi * si(360 * u))))})", lean[2]))
loop_out = len(line) - 1
turn_in = point("xr", "yv", "zq")
bend_of(0, "xr", "(zq + zb) / 2", "r1", "yv", TURN)
turn_out = len(line) - 1
hills_in = point("xr - 1.5", "yv", "zb", side=("0", "0", "-1"))
HX, HY = lambda t: f"(xr - 1.5 - lb_ * ({t}))", lambda t: f"(yv + hill * (1 - 0.17 * min(floor(({t}) * hills), hills - 1)) * (0.5 - 0.5 * cos(360 * hills * ({t}))))"
for q in range(1, HILLS + 1):
    t = r4(q / HILLS)
    name = f"p{len(line)}_"
    sums[name] = f"atan2(hill * (1 - 0.17 * min(floor({t} * hills), hills - 1)) * hills * 3.1416 * sin(360 * hills * {t}), lb_)"
    point(HX(t), HY(t), "zb", side=("0", "0", "-1"), up=(f"sin({name})", f"cos({name})", "0"))
hills_out = len(line) - 1
turn2_in = point("xb", "yv", "zb", side=("0", "0", "-1"))
bend_of(180, "xb", "(za + zb) / 2", "r2", "yv", TURN)
turn2_out = len(line) - 1
brakes = point("xb + 6", "yv", "za")
for q in range(1, 6):
    t = q / 6
    name = f"p{len(line)}_"
    sums[name] = f"atan2((yb - yv) * {r4(math.pi / 2 * si(180 * t))}, 4.5)"
    point(f"xb + 6 + 4.5 * {r4(t)}", f"yv + (yb - yv) * {r4(0.5 - 0.5 * co(180 * t))}", "za", up=(f"0 - sin({name})", f"cos({name})", "0"))
line.append(line[0])


def beside(p, out, up):
    """A point of the line moved towards the rail's side and along the train's height, as formulas."""
    result = []
    for axis in range(3):
        text = p["at"][axis]
        for far, way in ((out, p["side"][axis]), (up, p["up"][axis])):
            if far and way not in ("0",):
                text += f" + {r4(far)}" if way == "1" else f" + {r4(-far)}" if way == "-1" else f" + {r4(far * float(way))}" if re.fullmatch(r"-?[\d.]+", way) else f" + {r4(far)} * ({way})"
        result.append(text.replace("+ -", "- "))
    return result


led = lambda out=0, up=0, ks=range(len(line)): [beside(line[k], out, up) for k in ks]
