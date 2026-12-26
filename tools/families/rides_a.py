"""city.rides, what swings and falls, and the roller coaster: a closed circuit whose rails, ties and train all follow one line.
The fairground's common pieces come from rides_b.py; what is straight (platforms, fences, legs) is here. Usage: python tools/families/rides_a.py"""
import math
import re

from lib import *
from facade import S, wide_of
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
YOKE = [[-0.1, 0.65], [0.04, 0.73], [0.16, 0.56], [0.19, 0.22], [0.28, 0.22], [0.26, 0.6], [0.08, 0.83], [-0.12, 0.75]]
PIVOT = (-0.1, 0.7)  # what the shoulder bars turn about


def seat(place, m="seat", **k):
    """A shell with its headrest."""
    return [prism(0.44, SEAT, place(0, 0, 0), m, NEAR, **k), box(0.3, 0.035, 0.36, place(0.23, 0.115, 0), "leather_black", NEAR, hide="bottom", **k)]


def yoke(place, m="guard", **k):
    """Two padded bars over the shoulders and the pad across the lap."""
    return [prism(0.07, YOKE, place(0, 0, z), m, NEAR, **k) for z in (-0.13, 0.13)] + [box(0.08, 0.13, 0.36, place(0.24, 0.17, 0), "plastic_black", NEAR, **k)]


# ------------------------------------------------------------------ the coaster's line
def loop_line(steps=24, q=2.6):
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


LIFT, DROP, TURN, HILLS = (0.2, 0.2), (0.3, 0.38), 14, 30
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
FEW = sorted({*range(0, crest + 2), *range(crest + 1, low_end + 1, 2), low_end, loop_in, *range(loop_in, loop_out + 1, 1), *range(loop_out, turn_in + 1), *range(turn_in, turn_out + 1, 2), hills_in, *range(hills_in, hills_out + 1, 1), turn2_in, *range(turn2_in, turn2_out + 1, 2), brakes, *range(brakes, len(line), 2), len(line) - 1})
FEWER = sorted({0, foot, foot + 2, foot + 4, foot + 5, crest - 2, crest, crest + 1, crest + 4, low_end - 6, low_end - 3, low_end, *range(loop_in, loop_out, 3), loop_out, *range(turn_in, turn_out + 1, 4), *range(hills_in, hills_out + 1, 3), *range(turn2_in, turn2_out + 1, 4), brakes, len(line) - 1})


TIE = [[-GAUGE - 0.05, 0.03], [0, 0.06 - DEEP], [GAUGE + 0.05, 0.03], [0, 0.27 - DEEP]]


def ties():
    """The cross pieces: a plate from rail to rail and down to the spine, square to the track."""
    out = []

    def row(many, at, yaw, pitch, **more):  # every other one is drawn from further away too
        for lv, when in ((MID, "i % 2 == 0"), (NEAR, "i % 2 == 1")):
            if many != 1 or lv == MID:
                out.append(prism(0.06, TIE, at, "beam", lv, count=many, let=more or None, when=when, turn=[f"0 - ({pitch})" if pitch != "0" else 0, yaw, 0]))

    def straight(a, b, many):
        p, q = line[a]["at"], line[b]["at"]
        level = p[1] == q[1]
        mid = lambda axis: p[axis] if p[axis] == q[axis] else f"{p[axis]} + ({q[axis]} - ({p[axis]})) * (i + 0.5) / n"
        row(many, [mid(0), mid(1), mid(2)], 90 if line[a]["side"][2] == "1" else -90, "0" if level else f"atan2({q[1]} - ({p[1]}), abs({q[0]} - ({p[0]})))")

    each = lambda length: f"max(1, round(({length}) / 1.25))"
    straight(0, foot, each("ls + 1"))
    straight(foot + 4, foot + 5, each("ll_ * 0.77"))
    for k in (foot + 2, crest - 2, crest + 2, crest + 4, low_end - 5, low_end - 3, low_end - 1):
        straight(k - 1, k, 1)
    for k in (foot, foot + 2, foot + 3, crest - 1, crest, low_end - 7):
        straight(k, k + 1, 1)
    straight(crest + 6, crest + 7, each("ld_ * 0.6"))
    straight(loop_out, turn_in, each("xr - xq - fw"))
    straight(turn2_out, brakes, 5)
    for k in range(brakes, len(line) - 1, 2):
        straight(k, k + 1, 1)
    for first, cx, cz, r in ((0, "xr", "(zq + zb) / 2", "r1"), (180, "xb", "(za + zb) / 2", "r2")):
        row(f"{TURN} * max(1, round(3.1416 * {r} / {TURN} / 1.4))", [f"{cx} + {r} * far_ * sin(a_)", "yv", f"{cz} + {r} * far_ * cos(a_)"], f"90 + {first} + (floor(u_) + 0.5) * {180 / TURN}", "0", u_=f"(i + 0.5) * {TURN} / n", off_=f"(u_ - floor(u_) - 0.5) * {180 / TURN}", a_=f"{first} + u_ * {180 / TURN}", far_=f"{math.cos(math.pi / 2 / TURN):.5f} / cos(off_)")
    row(f"{HILLS} * max(1, round(lb_ / {HILLS} / 1.7))", [f"{HX('t_')}", "ya_ + (ye_ - ya_) * f_", "zb"], -90, f"atan2(ye_ - ya_, lb_ / {HILLS})", t_="(i + 0.5) / n", k_=f"floor(t_ * {HILLS})", f_=f"t_ * {HILLS} - k_", ya_=HY(f"k_ / {HILLS}"), ye_=HY(f"(k_ + 1) / {HILLS}"))
    for k in range(loop_in, loop_out + 1):
        corner = lambda out_, up: beside(line[k], out_, up)
        out.append(sheet(0.05, [corner(-GAUGE, -0.02), corner(-0.13, 0.12 - DEEP), corner(0.13, 0.12 - DEEP), corner(GAUGE, -0.02)], [0, 0, 0], "beam", MID if k % 2 == 0 else NEAR))
    return out


def column(many, x, y, z, a, lv=MID, **more):
    """Columns under the spine at `y`, the height of the rails there, in formulas of k: one post while it is low, two legs with ties between them when it is tall. a: which way the track runs."""
    top = f"({y}) - {DEEP}"
    low = [bar(0.13, [["xk", 0.2, "zk"], ["xk", "tk", "zk"]], [0, 0, 0], "metal", MID, count=many, let=dict(k="i", **more, xk=x, zk=z, tk=top), when="tk <= 5.5"), box(0.85, 0.22, 0.85, ["xk", 0, "zk"], "concrete_fair", MID, count=many, let=dict(k="i", **more, xk=x, zk=z, tk=top), when="tk <= 5.5", hide="bottom")]
    own = dict(k="floor(i / 2)", **more, xk=x, zk=z, tk=top, ak=a, gk=f"{two_} * (0.5 + 0.13 * tk)")
    tall = [bar("0.11 + 0.003 * tk", [["xk + gk * sin(ak)", 0.2, "zk + gk * cos(ak)"], [f"xk + {two_} * 0.07 * sin(ak)", "tk", f"zk + {two_} * 0.07 * cos(ak)"]], [0, 0, 0], "metal", MID, count=f"2 * ({many})", let=own, when="tk > 5.5"), box(1.0, 0.25, 1.0, ["xk + gk * sin(ak)", 0, "zk + gk * cos(ak)"], "concrete_fair", MID, count=f"2 * ({many})", let=own, when="tk > 5.5", hide="bottom", turn=[0, "ak", 0]),
            rod(0.05, [["xk - wk * sin(ak)", "yk", "zk - wk * cos(ak)"], ["xk + wk * sin(ak)", "yk", "zk + wk * cos(ak)"]], [0, 0, 0], "metal", MID, count=f"3 * ({many})", let=dict(k="floor(i / 3)", **more, xk=x, zk=z, tk=top, ak=a, yk="tk * (0.24 + 0.24 * (i % 3))", wk="0.07 + (0.43 + 0.13 * tk) * (1 - yk / tk)"), when="tk > 5.5"),
            rod(0.035, [["xk - w1 * sin(ak)", "tk * 0.24", "zk - w1 * cos(ak)"], ["xk + w2 * sin(ak)", "tk * 0.48", "zk + w2 * cos(ak)"], ["xk - w3 * sin(ak)", "tk * 0.72", "zk - w3 * cos(ak)"]], [0, 0, 0], "metal", NEAR, count=many, let=dict(k="i", **more, xk=x, zk=z, tk=top, ak=a, w1="0.07 + (0.43 + 0.13 * tk) * 0.76", w2="0.07 + (0.43 + 0.13 * tk) * 0.52", w3="0.07 + (0.43 + 0.13 * tk) * 0.28"), when="tk > 5.5")]
    far = box(0.34, "tk", 0.34, ["xk", 0, "zk"], "metal", FAR, count=many, let=dict(k="i", **more, xk=x, zk=z, tk=top), hide="top bottom")
    return low + tall + [far]


def columns():
    """Under every stretch: closer together where the track is high, none in the path of a train."""
    lift = column("nl_", "xl + ll_ * u_", f"yb + (yc - yb) * {1 / 0.8:.4f} * (u_ - 0.1)", "za", "0", u_="0.24 + 0.55 * k / max(nl_ - 1, 1)")
    drop = column(3, "xc_ + ld_ * u_", f"yc - (yc - yv) * {1 / (1 - (DROP[0] + DROP[1]) / 2):.4f} * (u_ - {DROP[0] / 2})", "za", "0", u_="0.33 + 0.135 * k")
    return [lift, column(2, "xc_ - 1.6 + 2.9 * k", "yc - 0.03", "za", "0"), drop, column("4 * hills + 1", HX("u_"), HY("u_"), "zb", "0", u_="k / (4 * hills)"),
            column(5, "xr + r1 * sin(36 * k + 18)", "yv", "(zq + zb) / 2 + r1 * cos(36 * k + 18)", "0"), column(5, "xb - r2 * sin(36 * k + 18)", "yv", "(za + zb) / 2 - r2 * cos(36 * k + 18)", "0"),
            column(3, "k == 0 ? xb + 0.4 : k == 1 ? xb + 5.6 : xl + ll_ * 0.1", "k < 2 ? yv : yb + 0.06 * (yc - yb)", "za", "0"), column("max(2, round((xr - xq - fw) / 5) + 1)", "xq + fw + (xr - xq - fw) * k / (n - 1)", "yv", "zq", "0"), column(1, "xq - 0.3", "yv", "za", "0"),
            box(0.2, f"yb - {DEEP + 0.12}", 0.2, ["xs + (ls + 0.6) * i / 4", 0, "za"], "metal", MID, count=5, hide="top bottom")]


def loop_legs():
    """Two pairs of legs hold the loop from outside at its shoulders, wide enough apart for a train to pass between them."""
    out = []
    ahead, behind = 9, 17
    for k, way in ((ahead, 1), (behind, -1)):
        x, y, z = beside(line[k], 0, -DEEP)
        foot_ = f"xq + hl * {r4(max(p['x'] for p in LOOP) if way > 0 else min(p['x'] for p in LOOP))} + {way} * (1.1 + hl * 0.12)"
        mid, wide = "(za - lead / 2)", "(3.1 + 0.03 * hl)"
        out += [bar(0.15, [[x, y, z], [foot_, 0.2, f"{mid} + {two_} * {wide}"]], [0, 0, 0], "metal", ALL, count="2 * loop"), box(1.1, 0.25, 1.1, [foot_, 0, f"{mid} + {two_} * {wide}"], "concrete_fair", MID, count="2 * loop", hide="bottom"),
                rod(0.07, [[f"{x} + (({foot_}) - ({x})) * low_", f"({y}) * (1 - low_) + 0.2 * low_", f"{z} + ({mid} - {wide} - ({z})) * low_"], [f"{x} + (({foot_}) - ({x})) * low_", f"({y}) * (1 - low_) + 0.2 * low_", f"{z} + ({mid} + {wide} - ({z})) * low_"]], [0, 0, 0], "metal", MID, count="2 * loop", let=dict(low_="i == 0 ? 0.16 : 0.34"))]
    return out


CAR = lambda x, y, z: [f"xs + 1.4 + 2.3 * kc + ({x})" if x else "xs + 1.4 + 2.3 * kc", f"yb + {y}", f"za + ({z})" if z else "za"]
TUB = [[-1.0, 0.14], [0.96, 0.14], [1.04, 0.3], [1.0, 0.62], [0.84, 0.72], [0.66, 0.56], [0.3, 0.46], [-0.02, 0.6], [-0.3, 0.46], [-0.66, 0.46], [-0.9, 0.7], [-1.02, 0.68]]


def train():
    """Every car: a chassis with wheels over, beside and under the rail, a tub with cut sides, two rows of two seats, shoulder bars; a nose on the first."""
    def car(make, *size, at, m, each=1, lv=NEAR, moves="train", **k):
        own = dict(q="i", kc=f"floor(i / {each})", **k.pop("let", {})) if each > 1 else dict(kc="i")
        own = {a: b for a, b in own.items() if a != "q"}
        return make(*size, CAR(*at), m, lv, let=own, count=f"cars * {each}", moves=moves, **k)

    row, hand, end = "((floor(i / 2) % 2 == 0 ? 0.36 : -0.52))", "((i % 2 == 0 ? -0.26 : 0.26))", "((i % 4 < 2 ? -0.72 : 0.72))"
    place = lambda up: lambda x, y, z: (f"{row} + ({r4(x)})", r4(0.24 + y), f"{hand} + ({r4(z)})")
    out = []
    for p in seat(lambda *q: list(q)) + yoke(lambda *q: list(q)):
        x, y, z = p["at"]
        out.append({**p, "at": CAR(f"{row} + {r4(x)}", r4(0.24 + y), f"{hand} + {r4(z)}"), "let": lets(kc="floor(i / 4)"), "count": "cars * 4", "moves": "bars" if p["material"] in ("guard", "plastic_black") else "train"})
    out += [car(prism, 0.05, TUB, at=(0, 0, "(i % 2 == 0 ? -0.56 : 0.56)"), m="shell", each=2), car(prism, 0.012, [[-0.96, 0.24], [0.99, 0.24], [0.99, 0.34], [-0.98, 0.34]], at=(0, 0, "(i % 2 == 0 ? -0.591 : 0.591)"), m="pb", each=2), car(prism, 1.16, TUB, at=(0, 0, 0), m="shell", lv=[1, 1]), car(box, 1.9, 0.06, 1.08, at=(0, 0.15, 0), m="graphite"),
            car(box, 0.05, 0.5, 1.08, at=(0.95, 0.15, 0), m="shell"), car(box, 0.05, 0.5, 1.08, at=(-0.95, 0.15, 0), m="shell"), car(box, 1.8, 0.1, 0.5, at=(0, 0.04, 0), m="steel"), car(box, 0.5, 0.07, 0.09, at=(-1.15, 0.05, 0), m="graphite", lv=MID),
            car(box, 0.4, 0.7, 0.4, at=(row, 0.5, hand), m="seat", each=4, lv=[1, 1], hide="bottom"), car(box, 2.1, 1.0, 1.1, at=(0, 0.14, 0), m="shell", lv=FAR),
            car(wheel, 0.075, 0.08, at=(end, 0.133, "(i % 2 == 0 ? -0.5 : 0.5)"), m="rubber", each=4), car(wheel, 0.06, 0.07, at=(end, 0, "(i % 2 == 0 ? -0.622 : 0.622)"), m="rubber", each=4, corners=6, turn=[90, 0, 0]),
            car(prism, 0.05, [[-0.2, 0.14], [-0.1, -0.15], [0.1, -0.15], [0.2, 0.14]], at=(end, 0, "(i % 2 == 0 ? -0.7 : 0.7)"), m="steel", each=4)]
    nose = lambda make, *size, at, m, lv=MID, many=1, **k: make(*size, CAR(*at), m, lv, let=dict(kc=f"floor(i / {many})"), count=f"cars * {many}", when="kc == cars - 1", moves="train", **k)
    out += [nose(prism, 1.14, [[0.96, 0.14], [1.3, 0.14], [1.52, 0.26], [1.46, 0.42], [1.2, 0.62], [0.96, 0.7]], at=(0, 0, 0), m="shell", lv=ALL, round=0.03), nose(prism, 0.4, [[1.3, 0.2], [1.5, 0.24], [1.535, 0.27], [1.475, 0.44], [1.2, 0.645], [1.1, 0.67]], at=(0, 0, 0), m="pb", round=0.01), nose(box, 0.06, 0.09, 0.2, at=(1.46, 0.27, "(i % 2 == 0 ? -0.38 : 0.38)"), m="lamp_strip", many=2)]
    return out


def flight(x, z, y, wide, m="steel_tread"):
    """Steps that come down towards +z from a floor at height y, with their strings and a handrail on each side."""
    n, go = "nst_", 0.28
    return [box(wide, 0.04, go + 0.02, [x, f"({y}) * (1 - (i + 1) / ({n} + 1)) - 0.04", f"{z} + {go} * (i + 0.5)"], m, MID, count=n), *[sheet(0.04, [[0, f"({y}) - 0.24", 0], [0, 0.0, f"{go} * ({n}) - 0.06"], [0, 0.12, f"{go} * ({n}) + 0.04"], [0, f"({y}) - 0.03", 0]], [f"{x} + {two_} * {wide / 2 + 0.03}", 0, z], "pb", MID, count=2)],
            rod(0.022, [[0, y, 0.03], [0, f"({y}) + 0.95", 0.03], [0, 1.0, f"{go} * ({n})"], [0, 0, f"{go} * ({n})"]], [f"{x} + {two_} * {wide / 2 + 0.03}", 0, z], "guard", MID, count=2)]


def rail(x0, x1, y, z, posts, m="guard", lv=MID, when=None):
    """A straight guard rail along x: posts, a rail at 1.05 m, one at half height, a kick plate."""
    long = f"(({x1}) - ({x0}))"
    kw = dict(when=when) if when else {}
    return [box(0.05, 1.03, 0.05, [f"{x0} + 0.025 + ({long} - 0.05) * i / max(1, {posts} - 1)", y, z], m, lv, count=posts, hide="top bottom", **kw), box(long, 0.05, 0.06, [f"(({x0}) + ({x1})) / 2", f"{y} + 1.02", z], m, lv, **kw), box(long, 0.035, 0.035, [f"(({x0}) + ({x1})) / 2", f"{y} + 0.55", z], m, lv, **kw), box(long, 0.1, 0.012, [f"(({x0}) + ({x1})) / 2", f"{y} + 0.01", z], m, NEAR, **kw)]


GX = "(xs + 1.4 + 2.3 * i)"  # the middle of a car at the platform


def name_of(text, cap, at, m, lv=NEAR, **k):
    """A name in flat letters that looks to +z, centred on `at`; `cap` is their height."""
    out, x = [], -wide_of(text) / 2
    for c in text:
        for stroke in S[c][1]:
            out.append(rod(0.08 * cap, [[r4(cap * (x + a)), r4(cap * b), 0] for a, b in stroke], at, m, lv, **k))
        x += S[c][0] + 0.3
    return out


fascia = lambda text, x: name_of(text, 0.42, [x, "yr_ + 0.21", "za + 3.25"], "enamel_cream")


def platform():
    deck_y = "yp"
    out = [box("ls - 0.3", 0.05, 2.2, ["xs + ls / 2", "yp - 0.05", "za + 1.82"], "steel_tread", ALL, hide="bottom"), box("(ls - 0.3) / np_", "yp - 0.12", 0.03, ["xs + 0.15 + (ls - 0.3) * (i + 0.5) / np_", 0.06, "za + 2.88"], ["pa", "pb"], MID, count="np_", pick="i", hide="left right"), box(0.03, "yp - 0.12", 2.1, [f"xs + ls / 2 + {two_} * (ls / 2 - 0.18)", 0.06, "za + 1.82"], "pa", MID, count=2), box("ls - 0.3", 0.06, 0.05, ["xs + ls / 2", "yp - 0.052", "za + 0.745"], "safety_yellow", MID),
           box(0.1, "yp - 0.05", 0.1, ["xs + 0.4 + (ls - 0.8) * i / 4", 0, "za + 0.85"], "metal", NEAR, count=5, hide="top bottom"),
           # the guard along the train, with a gate at every car
           rail("xs + 0.15", "xs + 0.62", deck_y, "za + 1.05", 2), rail("xs + 1.4 + 2.3 * (cars - 1) + 0.78", "xs + ls - 0.15", deck_y, "za + 1.05", "max(2, round((ls - 2.3 * cars) / 1.6) + 1)"),
           [box(0.05, 1.03, 0.05, [f"xs + 1.4 + 2.3 * floor(i / 2) + (i % 2 == 0 ? 0.805 : 1.495)", deck_y, "za + 1.05"], "guard", MID, count="2 * (cars - 1)", hide="top bottom"), box(0.74, 0.05, 0.06, ["xs + 2.55 + 2.3 * i", f"{deck_y} + 1.02", "za + 1.05"], "guard", MID, count="cars - 1"), box(0.64, 0.6, 0.02, ["xs + 2.55 + 2.3 * i", f"{deck_y} + 0.2", "za + 1.05"], ["pb", "pa"], MID, count="cars - 1", pick="i")],
           [box(1.5, 0.04, 0.04, [GX, f"yp + {y}", "za + 1.05"], "pa", MID, count="cars", moves="gates") for y in (0.16, 0.96)], box(0.04, 0.8, 0.04, [f"xs + 1.4 + 2.3 * floor(i / 5) - 0.73 + 0.365 * (i % 5)", "yp + 0.18", "za + 1.05"], "pa", NEAR, count="5 * cars", moves="gates", hide="top bottom"),
           # the outer guard, open at the steps and at the ramp
           rail("xs + 0.15", "xm - 0.95", deck_y, "za + 2.86", "max(2, round((ls / 2 - 1) / 1.5) + 1)"), rail("xm + 0.95", "xs + ls - 0.15", deck_y, "za + 2.86", "max(2, round((ls / 2 - 1) / 1.5) + 1)"), flight("xm", "za + 2.92", "yp", 1.8),
           box(0.05, 1.03, 0.05, ["xs + ls - 0.18", deck_y, "za + 1.05 + 1.81 * i / 2"], "guard", MID, count=3, hide="top bottom"), box(0.05, 0.05, 1.8, ["xs + ls - 0.18", "yp + (i == 0 ? 0.54 : 1.02)", "za + 1.95"], "guard", MID, count=2), box(0.05, 0.05, 0.42, ["xs + 0.18", "yp + (i == 0 ? 0.54 : 1.02)", "za + 1.24"], "guard", MID, count=2),
           # the ramp, one in twelve, along the brakes
           prism(1.35, [[0.15, 0], [0.15, "yp - 0.002"], ["0.15 - 12 * yp", 0.01], ["0.15 - 12 * yp", 0]], ["xs", 0, "za + 2.18"], "steel_tread", MID), rod(0.024, [["0.15 - 12 * yp", 0, 0], ["0.15 - 12 * yp", 0.98, 0], [0.15, "yp + 1.04", 0], [0.15, "yp", 0]], ["xs", 0, f"za + 2.18 + {two_} * 0.7"], "guard", MID, count=2), sheet(0.02, [["0.1 - 12 * yp", 0.5, 0], [0.12, "yp + 0.54", 0], [0.12, "yp + 0.58", 0], ["0.1 - 12 * yp", 0.54, 0]], ["xs", 0, f"za + 2.18 + {two_} * 0.7"], "guard", MID, count=2),
           rod(0.02, [[0, 0, 0], [0, "yk_ + 1.0", 0]], ["xs + 0.15 - 12 * yp * (floor(i / 2) + 1) / 5", "0", f"za + 2.18 + {two_} * 0.7"], "guard", MID, let=dict(yk_="yp * (1 - (floor(i / 2) + 1) / 5)"), count=8),
           # the roof: a striped vault on round-headed frames, a sign along its front
           box(0.14, "yr_ - (i % 2 == 0 ? yp : 0.1)", 0.14, ["xs + 0.5 + (ls - 1) * floor(i / 2) / (nf_ - 1)", "i % 2 == 0 ? yp : 0.1", "za + (i % 2 == 0 ? 2.72 : -1.15)"], "metal", ALL, count="2 * nf_", hide="top bottom"), box(0.6, 0.12, 0.6, ["xs + 0.5 + (ls - 1) * i / (nf_ - 1)", 0, "za - 1.15"], "concrete_fair", MID, count="nf_", hide="bottom"),
           box("ls", 0.16, 0.12, ["xs + ls / 2", "yr_ - 0.04", "za + (i == 0 ? 2.72 : -1.15)"], "metal", MID, count=2)]
    arc = [(q, 0.95 * math.sin(math.radians(q)), 2.36 * math.cos(math.radians(q))) for q in range(0, 181, 30)]
    out += [profile([[r4(0.785 + z), r4(y)] for _, y, z in arc] + [[r4(0.785 + z * 0.975), r4(y * 0.93 - 0.02)] for _, y, z in arc[::-1]], "(ls + 0.2) / ns_", ["xs - 0.1 + (ls + 0.2) * (i + 0.5) / ns_", "yr_ + 0.12", "za"], ["pa", "enamel_cream"], MID, count="ns_", pick="i"), profile([[-1.5, 0], [3.1, 0], [2.2, 0.75], [0.785, 0.95], [-0.7, 0.75]], "ls + 0.2", ["xs + ls / 2", "yr_ + 0.12", "za"], "pa", FAR),
            tube(0.05, [[0, r4(y * 0.96 - 0.03), r4(0.785 + z * 0.96)] for _, y, z in arc], ["xs + 0.5 + (ls - 1) * i / (nf_ - 1)", "yr_ + 0.12", "za"], "metal", NEAR, count="nf_", section="square", when="i == 0 || i == nf_ - 1"),
            box("min(ls, 10.2)", 0.86, 0.08, ["xs + ls / 2", "yr_ + 0.0", "za + 3.2"], "pb", ALL), box("min(ls, 10.2) - 0.16", 0.7, 0.03, ["xs + ls / 2", "yr_ + 0.08", "za + 3.24"], "enamel_night", MID, hide="back"), rod(0.03, [[0, 0, 0], [0, 0, 0.5]], ["xs + ls / 2 + (i - 1) * 4", "yr_ + 0.1", "za + 2.7"], "metal", MID, count=3),
            fascia("MONTANHA", "xs + ls / 2 - 1.62"), fascia("RUSSA", "xs + ls / 2 + 3.05"), bulb(["xs + ls / 2 - min(ls, 10.2) / 2 + 0.06 + (min(ls, 10.2) - 0.12) * floor(i / 2) / 15", "yr_ + 0.05 + 0.76 * (i % 2)", "za + 3.262"], 0.06, NEAR, BULBS, count=32, pick="floor(i / 2) + i % 2"),
            box(1.3, 0.05, 0.1, ["xs + 1.5 + (ls - 3) * i / 2", "yr_ + 0.02", "za + 1.7"], "lamp_strip", MID, count=3, when="lit")]
    return out


def workings():
    """What makes it go and stop: the chain in its channel, the drive on its stage at the crest, tyres in the station, the brakes' fins; and the walkway up the lift."""
    climb = range(foot, crest + 2)
    walk = [[x, y, "za - 1.14"] for x, y, _ in led(0, 0, climb)]
    rise = lambda far: [[x, f"{y} + {far}", "za - 1.42"] for x, y, _ in led(0, 0, climb)]
    return [strip(0.2, 0.05, led(0, -0.2, climb), [0, 0, 0], "graphite", MID), strip(0.07, 0.035, led(0, -0.13, climb), [0, 0, 0], "steel", NEAR), strip(0.56, 0.05, walk, [0, 0, 0], "steel_tread", ALL), rod(0.024, rise(1.05), [0, 0, 0], "guard", MID), rod(0.018, rise(0.55), [0, 0, 0], "guard", NEAR),
            *[[rod(0.02, [[0, -0.06, -0.28], [0, 1.05, -0.28]], [x, y, "za - 1.14"], "guard", NEAR, count=n_, let=dict(u_=u)), rod(0.035, [[0, -0.05, 0.82], [0, -0.06, -0.3]], [x, y, "za - 1.14"], "metal", NEAR, count=n_, let=dict(u_=u), when="i % 2 == 0")] for x, y, n_, u in (("xl + ll_ * u_", f"yb + (yc - yb) * {1 / 0.8:.4f} * (u_ - 0.1)", "max(4, round(ll_ * 0.6 / 1.6))", "0.2 + 0.6 * i / (n - 1)"), ("xc_ + 2 * u_", "yc", 2, "i"))],
            box(0.6, "yb - 0.1", 0.56, ["xl - 0.3", 0, "za - 1.14"], "steel_tread", MID), box(0.3, "(yb - 0.1) / 2", 0.56, ["xl - 0.75", 0, "za - 1.14"], "steel_tread", MID),
            box(1.9, 0.06, 1.3, ["xc_ + 0.95", "yc - 0.92", "za - 1.0"], "steel_tread", MID), box(0.8, 0.5, 0.5, ["xc_ + 0.7", "yc - 0.86", "za - 1.2"], "enamel_blue", MID, round=0.02), wheel(0.34, 0.07, ["xc_ + 0.3", "yc - 0.48", "za"], "graphite", NEAR, 12), rod(0.05, [["xc_ + 0.3", "yc - 0.48", "za - 1"], ["xc_ + 0.3", "yc - 0.48", "za + 0.1"]], [0, 0, 0], "steel", NEAR), rod(0.05, [[0, "yc - 0.9", "za - 0.4"], [0, "yc - 0.9", "za + 0.05"]], ["xc_ + 0.2 + 1.5 * i", 0, 0], "metal", MID, count=2),
            box(0.62, 0.16, 0.03, ["xb + 0.6 + 0.74 * floor(i / 2)", "yv - 0.12", f"za + {two_} * 0.09"], "enamel_yellow", MID, count=14), box(5.4, 0.05, 0.3, ["xb + 2.9", "yv - 0.17", "za"], "graphite", NEAR), wheel(0.17, 0.16, ["xs + 1.2 + (ls - 2) * i / 3", "yb - 0.14", "za"], "rubber", NEAR, 10, count=4)]


def yard():
    """The fence round it all, open before the steps and the ramp, with a gate for each."""
    side_ = lambda x: [box(0.05, 0.05, "d - 0.2", [x, 1.02, 0], "guard", MID), box(0.035, 0.035, "d - 0.2", [x, 0.4, 0], "guard", MID)]
    front = lambda a, b: [box(f"({b}) - ({a})", 0.05, 0.05, [f"(({a}) + ({b})) / 2", 1.02, "d / 2 - 0.1"], "guard", MID), box(f"({b}) - ({a})", 0.035, 0.035, [f"(({a}) + ({b})) / 2", 0.4, "d / 2 - 0.1"], "guard", MID)]
    return on("fence", [side_("0.1 - w / 2"), side_("w / 2 - 0.1"), box("w - 0.2", 0.05, 0.05, [0, 1.02, "0.1 - d / 2"], "guard", MID), box("w - 0.2", 0.035, 0.035, [0, 0.4, "0.1 - d / 2"], "guard", MID), front("0.1 - w / 2", "xw - 1.6"), front("xw + 0.1", "xm - 1"), front("xm + 1", "w / 2 - 0.1"),
                       box(0.05, 1.05, 0.05, ["0.1 - w / 2 + (w - 0.2) * i / nx_", 0, "0.1 - d / 2"], "guard", NEAR, count="nx_ + 1", hide="top bottom"), box(0.05, 1.05, 0.05, ["0.1 - w / 2 + (w - 0.2) * i / nx_", 0, "d / 2 - 0.1"], "guard", NEAR, count="nx_ + 1", hide="top bottom", let=dict(xf="0.1 - w / 2 + (w - 0.2) * i / nx_"), when="abs(xf - xm) > 1.1 && abs(xf - xw + 0.75) > 0.95"), box(0.05, 1.05, 0.05, [f"{two_} * (w / 2 - 0.1)", 0, "0.1 - d / 2 + (d - 0.2) * (floor(i / 2) + 1) / nz_"], "guard", NEAR, count="2 * (nz_ - 1)", hide="top bottom"),
                       box(0.07, 1.12, 0.07, ["i < 2 ? xm - 1 + 2 * i : xw - 1.6 + 1.7 * (i - 2)", 0, "d / 2 - 0.1"], "pa", MID, count=4), box("i == 2 ? 1.6 : 0.95", 0.7, 0.025, ["i == 0 ? xm - 0.5 : i == 1 ? xm + 0.5 : xw - 0.75", 0.2, "d / 2 - 0.1"], "pa", MID, count=3, moves="doors"), box("i == 2 ? 1.6 : 0.95", 0.05, 0.05, ["i == 0 ? xm - 0.5 : i == 1 ? xm + 0.5 : xw - 0.75", 1.0, "d / 2 - 0.1"], "guard", MID, count=3, moves="doors")])


desk = lambda x, z, yaw: [p for p in booth(x, z, yaw) if p["shape"] != "cyl"]  # the operator's booth without its smallest things
raised = lambda parts, y: [{**p, "at": [p["at"][0], f"{y} + {p['at'][1]}", p["at"][2]]} for p in parts]
far_of = " + ".join(f"sqrt({' + '.join(f'pow(abs({b} - ({a})), 2)' for a, b in zip(p['at'], q['at']) if a != b)})" for p, q in zip(line, line[1:]))

coaster = recipe("roller_coaster_track", "Roller coaster", M + "montanha-russa compacta com volta completa: 40 a 90 m por 18 a 30 m, subida de 12 a 25 m puxada por corrente, volta de até 0,7 da altura da subida, bitola de 0,90 a 1,20 m, colunas a cada 4 a 8 m, trem de 2 a 6 carros de 4 lugares com travas nos ombros, 45 a 70 km/h", ["w", "yc + 1.3", "d"],
    [length("w", "Comprimento", "Length", 90, 84, 130, "x"), length("d", "Largura", "Width", 20, 17, 26, "z"), length("h", "Altura da subida", "Height of the lift hill", 17, 12, 26, "y"), switch("loop", "Volta completa (looping)", "Vertical loop", True), count("cars", "Carros do trem", "Cars in the train", 3, 2, 6), PAINT("rail_", "Trilhos", "Rails", "enamel_red"), PAINT("beam", "Viga e travessas", "Spine and ties", "enamel_yellow"), PAINT("metal", "Colunas", "Columns", "enamel_cream"), PAINT("shell", "Carros", "Cars", "enamel_blue"), SEATS("enamel_red"), PAINT("guard", "Travas e grades", "Restraints and rails", "enamel_yellow"), FIRST("enamel_red"), SECOND("enamel_yellow"), LIT, FENCE],
    [*[strip(0.11, 0.11, led(out, 0, ks), [0, 0, 0], "rail_", lv) for out in (-GAUGE, GAUGE) for ks, lv in ((range(len(line)), NEAR), (FEW, [1, 1]))], *[strip(0.26, 0.32, led(0, -DEEP, ks), [0, 0, 0], "beam", lv) for ks, lv in ((range(len(line)), NEAR), (FEW, [1, 1]))], strip(1.0, 0.36, led(0, -0.2, FEWER), [0, 0, 0], "beam", FAR), ties(), columns(), loop_legs(), workings(), platform(), raised(desk("xs + ls + 1.3", "za + 2.1", "-90"), "yp - 0.1"), box(1.7, "yp - 0.1", 1.7, ["xs + ls + 1.3", 0, "za + 2.1"], "pb", MID, hide="bottom"), box(0.62, "(yp - 0.1) / 2", 0.9, ["xs + ls + 2.45", 0, "za + 2.1"], "steel_tread", MID), yard(), train()],
    dict(za="d / 2 - 4.6", zb="1.6 - d / 2", lead="loop ? 1.5 : 0", zq=f"za - lead * {r4(LEAD)}", r1="(zq - zb) / 2", r2="(za - zb) / 2", yb="0.76", yv="2.1", yp="yb + 0.16", ls="max(10.6, 2.3 * cars + 2)", xb="1.6 + r2 - w / 2", xs="xb + 10.5", xl="xs + ls + 1", xr="w / 2 - 1.6 - r1", room="xr - xl - 5", fh=f"loop ? {0.66 * FORWARD:.4f} : 1", yc="min(h - 1.3, (room + 1.55 * yb + 1.05 * yv) / (2.6 + fh))", spare="max(0, room - (2.6 + fh) * yc + 1.55 * yb + 1.05 * yv)", ll_="1.55 * (yc - yb) + 0.4 * spare", ld_="1.05 * (yc - yv) + 0.2 * spare", xc_="xl + ll_ + 2", xq="xc_ + ld_ + 1", hl="0.66 * yc", lo="yc", fw=f"loop ? hl * {r4(FORWARD)} : lo", lean_="lead / hl",
         lb_="xr - 3 - xb", hills="clamp(round(lb_ / 23), 1, 4)", hill="min(0.44 * yc, lb_ / hills * 0.34)", nl_="max(3, round(ll_ * 0.6 / 4.4))", xm="xs + ls * 0.62", xw="xs + 0.15 - 12 * yp + 1.5", nst_="4", np_="round(ls / 1.2)", nf_="max(3, round(ls / 3.4) + 1)", ns_="2 * round(ls / 2.2) + 1", yr_="yp + 2.7", nx_="round(w / 5)", nz_="round(d / 5)", **sums),
    over=0.35, loose=True, clear=dict(front=2), moving=[dict(id="train", name=two("Trem", "Train"), kind="track", axis=[0, 0, 1], each="cars", at=[0, 0, 0], path=[p["at"] for p in line], start="1.4 + 2.3 * i", span=1.5, open="1", seconds="16 + 0.12 * w + 1.2 * yc", loop=True, fall=True),
        dict(id="bars", name=two("Travas", "Shoulder bars"), kind="hinge", axis=[0, 0, 1], each="2 * cars", at=["xs + 1.4 + 2.3 * floor(i / 2) + (i % 2 == 0 ? 0.36 : -0.52) - 0.1", f"yb + {0.24 + PIVOT[1]}", "za"], open=72, seconds=1.4, on="train", say=dict(pt=["Abrir travas", "Fechar travas"], en=["Open the bars", "Close the bars"])),
        dict(id="gates", name=two("Portões da plataforma", "Platform gates"), kind="hinge", axis=[0, 1, 0], each="cars", at=["xs + 1.4 + 2.3 * i - 0.75", 0, "za + 1.05"], open=-88, seconds=1), dict(id="doors", name=two("Portões da grade", "Fence gates"), kind="hinge", axis=[0, 1, 0], each=3, at=["i == 0 ? xm - 1 : i == 1 ? xm + 1 : xw - 1.6", 0, "d / 2 - 0.1"], open="i == 1 ? 90 : -90", seconds=1.2, when="fence")],
    lights=[dict(at=["xs + 1.5 + (ls - 3) * i / 2", "yr_ - 0.1", "za + 1.7"], count=3, lumens=1800, kelvin=3500, when="lit"), dict(at=["xs + ls / 2 + 3 * (i - 0.5)", "yr_ + 0.4", "za + 4.4"], count=2, lumens=900, kelvin=2900, when="lit")],
    anchors=[anchor("seat", "sit", ["xs + 1.4 + 2.3 * floor(i / 4) + (floor(i / 2) % 2 == 0 ? 0.36 : -0.52) + 0.15", "yb + 0.36", "za + (i % 2 == 0 ? -0.26 : 0.26)"], 90, count="4 * cars"), anchor("platform", "stand", ["xs + ls / 2", "yp", "za + 2"], 180), anchor("operator", "hand", ["xs + ls + 0.9", "yp + 1.0", "za + 2.1"], 270)],
    facts=[fact("length", "Comprimento do trilho", "Track length", far_of, "m"), fact("height", "Altura do ponto mais alto", "Highest point", "yc", "m"), fact("loop_height", "Altura da volta", "Height of the loop", "hl", "m", when="loop"), fact("seats", "Lugares", "Seats", "4 * cars")])

if __name__ == "__main__":
    save(coaster)
