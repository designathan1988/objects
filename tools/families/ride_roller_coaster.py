"""city.rides, the compact looping coaster: a closed circuit folded in four lanes. Its rails, brackets, beam and train all follow one line, worked out here
point by point. Drawn after photographs of travelling loop coasters of the seventies. Usage: python tools/families/ride_roller_coaster.py"""
import math
import re

from lib import *
from facade import S as LETTERS_
from rides_b import M, PAINT, booth, co, si
from parts import on

S = {**LETTERS_, "X": (0.66, [[[0, 0], [0.66, 1]], [[0, 1], [0.66, 0]]])}
two_ = "(i % 2 == 0 ? -1 : 1)"  # the first copy of a pair, then the second
r4 = lambda x: f"{x:.4f}".rstrip("0").rstrip(".") if abs(x) > 5e-5 else "0"
BRIGHT = ["bulbs_red", "bulbs_warm", "bulbs_green", "bulbs_blue"]
swept = lambda outline, path, at, m, lv=NEAR, **k: part("tube", m, lv, at, points=outline, path=path, **k)  # an outline (side, up) led along a path
polygon = lambda r, sides, first=0: [[r4(r * co(first + q * 360 / sides)), r4(r * si(first + q * 360 / sides))] for q in range(sides)]
flat = lambda wide, thick: [[-wide / 2, -thick / 2], [wide / 2, -thick / 2], [wide / 2, thick / 2], [-wide / 2, thick / 2]]
rod = lambda r, path, at, m, lv=NEAR, **k: swept(flat(2 * r, 2 * r), path, at, m, lv, **k)
pipe = lambda r, path, at, m, lv=NEAR, sides=10, **k: swept(polygon(r, sides), path, at, m, lv, **k)
wheel = lambda r, wide, at, m, lv=NEAR, corners=14, **k: prism(wide, polygon(r, corners, 180 / corners), at, m, lv, **k)


# ------------------------------------------------------------------ the loop, one unit high
TURNS, REF, WIDEST = 48, 0.15, 12


def loop_line(q=2.2, ramp=40, fine=40):
    """A wide curve at the foot, a tight one at the top. It leads to the right all the way, so that the way out passes beside the way in; carried
    round it the train leans a little to the left at its end, and the half turn that follows, climbing, brings it level again. Each point: x, y,
    how far it has led (0 to 1), its way in degrees, and for the lean the numbers that make side and height from lead over height."""
    curve = lambda a: 1 / q + (1 - 1 / q) * (1 + math.cos(a)) / 2
    ease_ = lambda a: min(1, a / math.radians(ramp), (2 * math.pi - a) / math.radians(ramp))
    cross = lambda a, b: [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
    dot = lambda a, b: sum(x * y for x, y in zip(a, b))
    unit = lambda a: [x / math.sqrt(dot(a, a)) for x in a]

    def drawn(lead):  # `lead`: how far it goes aside over its height
        at, out = [0.0, 0.0, 0.0], [(0.0, 0.0, 0.0)]
        for k in range(TURNS * fine):
            a = (k + 0.5) * 2 * math.pi / TURNS / fine
            ds = curve(a) * 2 * math.pi / TURNS / fine
            at = [at[0] + math.cos(a) * ds, at[1] + math.sin(a) * ds, at[2] + ease_(a) * ds]
            if (k + 1) % fine == 0:
                out.append(tuple(at))
        tall = max(p[1] for p in out)
        line = [(x / tall, y / tall, z / at[2] * lead) for x, y, z in out]
        ways = [[1.0, 0.0, 0.0]] + [unit([b - a for a, b in zip(p, n)]) for p, n in zip(line, line[1:])] + [[1.0, 0.0, 0.0]]
        s, sides = [0.0, 0.0, 1.0], [[0.0, 0.0, 1.0]]
        for a, b in zip(ways, ways[1:]):
            axis, c = cross(a, b), dot(a, b)
            w, g = cross(axis, s), dot(axis, s) / (1 + c)
            s = unit([x * c + y + u * g for x, y, u in zip(s, w, axis)])
            sides.append(s)
        out = []
        for k, p in enumerate(line):
            t, side = unit([a + b for a, b in zip(ways[k], ways[k + 1])]), unit([a + b for a, b in zip(sides[k], sides[k + 1])])
            out.append((p, side, cross(side, t), t))
        return out

    right, level, left = drawn(REF), drawn(1e-9), drawn(-REF)
    result = []
    for k, (a, m, b) in enumerate(zip(right, level, left)):
        fit = lambda w, axis: (m[w][axis], (a[w][axis] - b[w][axis]) / 2, (a[w][axis] + b[w][axis]) / 2 - m[w][axis])
        aim = 360 * k / TURNS
        height = [-si(aim), co(aim), 0]
        result.append(dict(x=a[0][0], y=a[0][1], led=a[0][2] / REF, aim=aim, side=[fit(1, w) for w in range(3)], up=[fit(2, w) for w in range(3)],
                           slant=math.degrees(math.asin(a[3][2])), roll=math.degrees(math.asin(dot(a[1], height)))))
    return result


LOOP = loop_line()
FORWARD, WIDE, BACK, ROLL = LOOP[-1]["x"], max(p["x"] for p in LOOP), min(p["x"] for p in LOOP), LOOP[-1]["roll"]


def ease(t, a, b):
    """How far up a slope is at t (0 to 1), and how steep there: eased over the share a of its length at its start, b at its end."""
    top = 1 / (1 - (a + b) / 2)
    if t < a:
        return top * t * t / 2 / a, top * t / a
    if t > 1 - b:
        return 1 - top * (1 - t) ** 2 / 2 / b, top * (1 - t) / b
    return top * (t - a / 2), top


# ------------------------------------------------------------------ the line of the whole circuit
GAUGE, RAIL, BEAM, FOOT = 0.5, 0.06, 0.52, 0.74  # half the gauge, a rail's radius, how deep the beam's middle and its underside lie
line, sums = [], {}  # each point: x, y, z, the way to its right and its height, as formulas


def named(name, text):
    """A formula kept under a name when it is more than a name itself."""
    if re.search(r"[-+*/?(]", text):
        sums[name] = text
        return name
    return text


def point(x, y, z, side=None, up=None, heading=0, pitch=None, roll=None):
    """One point. `heading`: 0 goes to +x, 90 to -z; `pitch` and `roll` (its right side up) are formulas in degrees."""
    k = len(line)
    at = [named(f"{a}{k}_", q) for a, q in zip("xyz", (x, y, z))]
    if side is None:
        c, s = co(heading), si(heading)
        cp, sp = ("1", "0") if pitch is None else (f"cos({pitch})", f"sin({pitch})")
        plain, high = [r4(s), "0", r4(c)], [f"{r4(-c)} * {sp}", cp, f"{r4(s)} * {sp}"]
        if pitch is None:
            high = ["0", "1", "0"]
        if roll is None:
            side, up = plain, high
        else:
            side = [f"{plain[w]} * cos({roll}) + {high[w]} * sin({roll})" for w in range(3)]
            up = [f"{high[w]} * cos({roll}) - {plain[w]} * sin({roll})" for w in range(3)]
    line.append(dict(at=at, side=[tidy_(q) for q in side], up=[tidy_(q) for q in up], heading=heading))
    return k


def tidy_(q):
    return "0" if re.fullmatch(r"-?0 \* .*", q) and " + " not in q and " - " not in q else q


def slope(x0, long, y0, rise, a, b, ts, z, way=1):
    """Points on a slope along x (way 1 or -1), up or down."""
    for t in ts:
        far, steep = ease(t, a, b)
        name = f"p{len(line)}_"
        sums[name] = f"atan2(({rise}) * {r4(steep)}, {long})"
        point(f"{x0} + {long} * {r4(way * t)}", f"{y0} + ({rise}) * {r4(far)}", z, heading=0 if way > 0 else 180, pitch=name)


def bend_of(first, left, cx, cz, r, steps, y0="yv", y1=None, roll=None):
    """Half a turn from the heading `first`, to the left or to the right, level or at an even slope."""
    for q in range(1, steps + 1):
        h = first + (1 if left else -1) * 180 * q / steps
        way = 1 if left else -1
        more = dict(pitch="pt_", roll=f"({roll} * {r4(1 - q / steps)})") if roll else {}
        point(f"{cx} + {r} * {r4(way * si(h))}", f"{y0} + ({y1} - {y0}) * {r4(q / steps)}" if y1 else y0, f"{cz} + {r} * {r4(way * co(h))}", heading=h, **more)


def hills(x0, long, y0, highs, z, way, steps):
    """Camelbacks one after the other."""
    n = len(highs)
    for q in range(1, n * steps + 1):
        k, t = min((q - 1) // steps, n - 1), q / steps
        t -= k
        name = f"p{len(line)}_"
        sums[name] = f"atan2({highs[k]} * {r4(180 * math.radians(1) * si(360 * t))}, {long} / {n})"
        point(f"{x0} + {long} * {r4(way * q / n / steps)}", f"{y0} + {highs[k]} * {r4(0.5 - 0.5 * co(360 * t))}", z, heading=0 if way > 0 else 180, pitch=name)


steps_of = lambda a, b, n, m: [a * q / n for q in range(1, n + 1)] + [1 - b + b * q / m for q in range(m + 1)]
LIFT, DIP, DROP, TURN, STEP = (0.14, 0.16), (0.4, 0.4), (0.3, 0.36), 16, 20
at = {}  # where each stretch begins and ends
at["station"] = point("xs", "yb", "za")
at["foot"] = point("xl", "yb", "za")
slope("xl", "ll_", "yb", "yc - yb", *LIFT, steps_of(*LIFT, 5, 7), "za")
at["crest"] = len(line) - 1
point("xc_", "yc", "za")
slope("xc_", "5", "yc", "yt - yc", *DIP, [q / 8 for q in range(1, 9)], "za")
at["turn1"] = point("xr", "yt", "za")
bend_of(0, True, "xr", "(za + zb) / 2", "r1", 2 * TURN, "yt")
at["drop"] = point("xd", "yt", "zb", heading=180)
slope("xd", "ld_", "yt", "yv - yt", *DROP, steps_of(*DROP, 7, 9), "zb", -1)
at["low"] = len(line) - 1
hills("(xd - ld_)", "la_", "yv", ["ha_"], "zb", -1, 32)
at["loop"] = point("xq", "yv", "zb", heading=180)
for q, p in enumerate(LOOP[1:], 1):
    u = q / TURNS
    if q == TURNS:
        point("xq - fw", "yv", "zo", heading=180, roll="rl_")
        break
    lean = lambda three, way: f"({r4(way * three[0])} + {r4(way * three[1])} * lr_ + {r4(way * three[2])} * lr_ * lr_)"
    tilt = f"(0 - {r4(math.degrees(math.atan(math.pi * 0.26 * si(360 * u))))})"
    plain = dict(side=["0", "0", "-1"], up=[f"sin({tilt[5:-1]})", f"cos({tilt[5:-1]})", "0"])
    point(f"xq - (loop ? hl * {r4(p['x'])} : fw * {r4(u)})", f"yv + (loop ? hl * {r4(p['y'])} : fw * {r4(0.13 - 0.13 * co(360 * u))})", f"zb - lead * {r4(p['led'])}",
          side=[f"(loop ? {lean(p['side'][w], -1 if w != 1 else 1)} : {plain['side'][w]})" for w in range(3)], up=[f"(loop ? {lean(p['up'][w], -1 if w != 1 else 1)} : {plain['up'][w]})" for w in range(3)])
at["out"] = len(line) - 1
at["turn2"] = point("x2", "yv", "zo", heading=180, roll="rl_")
bend_of(180, True, "x2", "(zo + zc) / 2", "r2", TURN, "yv", "yh", "rl_")
at["lane3"] = point("x2 + 1.5", "yh", "zc")
hills("(x2 + 1.5)", "lc_", "yh", ["hb_", "0.86 * hb_", "0.72 * hb_"], "zc", 1, STEP)
at["turn3"] = point("x3", "yh", "zc")
bend_of(360, False, "x3", "(zc + zd) / 2", "r2", TURN, "yh")
at["lane4"] = point("x3 - 1.5", "yh", "zd", heading=180)
hills("(x3 - 1.5)", "le_", "yh", ["0.62 * hb_", "0.54 * hb_", "0.46 * hb_"], "zd", -1, STEP)
at["turn4"] = point("x4", "yh", "zd", heading=180)
bend_of(180, True, "x4", "(zd + za) / 2", "r2", TURN, "yh")
at["brakes"] = len(line) - 1
at["down"] = point("x4 + 7", "yh", "za")
slope("x4 + 7", "5", "yh", "yb - yh", 0.45, 0.45, [q / 8 for q in range(1, 8)], "za")
line.append(line[0])
END = len(line) - 1


def beside(p, out=0, up=0):
    """A point of the line moved to its right and up, as formulas."""
    result = []
    for axis in range(3):
        text = p["at"][axis]
        for far, way in ((out, p["side"][axis]), (up, p["up"][axis])):
            if not far or way == "0":
                continue
            if re.fullmatch(r"-?[\d.]+", way):
                text += f" + {r4(far * float(way))}"
            elif isinstance(far, str):
                text += f" + ({far}) * ({way})"
            else:
                text += f" + {r4(far)} * ({way})"
        result.append(text.replace("+ -", "- "))
    return result


led = lambda out=0, up=0, ks=range(END + 1): [beside(line[k], out, up) for k in ks]



# ------------------------------------------------------------------ track
TIE = [(-0.52, -0.03), (-0.44, -0.12), (-0.21, -0.33), (0.21, -0.33), (0.44, -0.12), (0.52, -0.03), (0.4, 0.0), (0.16, -0.19), (-0.16, -0.19), (-0.4, 0.0)]  # a bracket from rail to rail, down to the beam
half_of = lambda path: sorted({0, END, *range(0, END, 2), *(k for k in at.values())})
FEW = half_of(line)
FEWER = sorted({0, END, at["foot"], at["foot"] + 3, at["foot"] + 6, at["crest"] - 3, at["crest"], at["crest"] + 1, at["turn1"], *range(at["turn1"] + 4, at["drop"] - 1, 4), at["drop"], at["drop"] + 4, at["drop"] + 9, at["drop"] + 13, at["low"], *range(at["low"] + 4, at["loop"] - 1, 4), at["loop"], *range(at["loop"] + 4, at["out"], 4), at["out"],
                *range(at["turn2"] + 4, at["lane3"] - 1, 4), at["lane3"], *range(at["lane3"] + 5, at["turn3"] - 1, 5), at["turn3"], *range(at["turn3"] + 4, at["lane4"] - 1, 4), at["lane4"], *range(at["lane4"] + 5, at["turn4"] - 1, 5), at["turn4"], *range(at["turn4"] + 4, at["brakes"], 4), at["brakes"], at["down"], at["down"] + 4})


def ties():
    """The brackets, square to the track, one to a metre or so."""
    out = []

    def row(many, place, yaw, pitch="0", roll=None, **more):
        shape = TIE if roll is None else [(f"{a} * c_ + {b} * s_", f"{b} * c_ - {a} * s_") for a, b in TIE]
        own = {**more, **(dict(c_=f"cos({roll})", s_=f"sin({roll})") if roll else {})}
        put = lambda outline, lv, when=None: prism(0.09, [list(q) for q in outline], place, "beam", lv, count=many, let=own or None, when=when, turn=[f"0 - ({pitch})" if pitch != "0" else 0, yaw, 0])
        out.append(put(shape, NEAR))
        out.append(put([shape[k] for k in (0, 2, 3, 5)], [1, 1], "i % 2 == 0" if many != 1 else None))

    def straight(a, b, many=1):
        p, q = line[a], line[b]
        mid = [u if u == w else f"{u} + ({w} - ({u})) * (i + 0.5) / n" for u, w in zip(p["at"], q["at"])]
        (x0, y0, _), (x1, y1, _) = p["at"], q["at"]
        row(many, mid, 90 + p["heading"], "0" if y0 == y1 else f"atan2({y1} - ({y0}), abs({x1} - ({x0})))")

    each = lambda long: f"max(1, round(({long}) / 1.1))"
    longs = {at["station"]: each("ls + 1.2"), at["foot"] + 5: each(f"ll_ * {r4(1 - sum(LIFT))}"), at["drop"] + 7: each(f"ld_ * {r4(1 - sum(DROP))}"), at["brakes"]: 7, at["crest"]: 2}
    for k in [*range(0, at["turn1"]), *range(at["drop"], at["low"]), at["brakes"], *range(at["down"], END)]:
        straight(k, k + 1, longs.get(k, 1))
    for k in (at["turn2"] - 1,):
        row(1, [f"({line[k]['at'][0]} + x2) / 2", "yv", "zo"], 270, roll="rl_")
    for first, left, cx, cz, r, n, y in ((0, True, "xr", "(za + zb) / 2", "r1", 2 * TURN, "yt"), (360, False, "x3", "(zc + zd) / 2", "r2", TURN, "yh"), (180, True, "x4", "(zd + za) / 2", "r2", TURN, "yh")):
        way, bit = 1 if left else -1, 180 / n
        row(n, [f"{cx} + {r} * {r4(way * co(bit / 2))} * sin(h_)", y, f"{cz} + {r} * {r4(way * co(bit / 2))} * cos(h_)"], "90 + h_", h_=f"{first} + {r4(way * bit)} * (i + 0.5)")
    row(TURN, [f"x2 + r2 * {r4(co(90 / TURN))} * sin(h_)", f"yv + (yh - yv) * (i + 0.5) / {TURN}", f"(zo + zc) / 2 + r2 * {r4(co(90 / TURN))} * cos(h_)"], "90 + h_", "pt_", f"(rl_ * (1 - (i + 0.5) / {TURN}))", h_=f"180 + {180 / TURN} * (i + 0.5)")
    for x0, long, y0, highs, z, way, n in (("(xd - ld_)", "la_", "yv", ["ha_"], "zb", -1, 32), ("(x2 + 1.5)", "lc_", "yh", ["hb_", "0.86 * hb_", "0.72 * hb_"], "zc", 1, STEP), ("(x3 - 1.5)", "le_", "yh", ["0.62 * hb_", "0.54 * hb_", "0.46 * hb_"], "zd", -1, STEP)):
        for k, high in enumerate(highs):
            lift = lambda t: f"{high} * (0.5 - 0.5 * cos({360 / n} * ({t})))"
            row(n, [f"{x0} + {long} * {r4(way / len(highs))} * ({k} + (i + 0.5) / {n})", f"{y0} + (u_ + w_) / 2", z], 90 if way > 0 else 270, f"atan2(w_ - u_, {long} / {n * len(highs)})", u_=lift("i"), w_=lift("i + 1"))
    for k in range(at["loop"], at["out"]):
        p = LOOP[k - at["loop"]]
        own = dict(c_=f"loop ? cos({r4(p['roll'])} * lr_) : 1", s_=f"loop ? sin({r4(p['roll'])} * lr_) : 0")
        shape = lambda pick: [[f"{TIE[q][0]} * c_ + {TIE[q][1]} * s_", f"{TIE[q][1]} * c_ - {TIE[q][0]} * s_"] for q in pick]
        turn = [0, f"loop ? 270 - {r4(p['slant'])} * lr_ : 270", f"loop ? {r4(-p['aim'])} : {r4(-math.degrees(math.atan(math.pi * 0.26 * si(360 * (k - at['loop']) / TURNS))))}"]
        out += [prism(0.09, shape(range(10)), line[k]["at"], "beam", NEAR, let=own, turn=turn)] + ([prism(0.09, shape((0, 2, 3, 5)), line[k]["at"], "beam", [1, 1], let=own, turn=turn)] if k % 3 == 0 else [])
    return out


def track():
    first, last = at["loop"] + 6, at["out"] - 6  # where the loop's own girder takes over from the beam
    low, high = range(0, first + 1), range(last, END + 1)
    thick = [[-0.2, -0.19], [0.2, -0.19], [0.2, 0.17], [-0.2, 0.17]]
    return [*[swept(polygon(RAIL, 10), led(way * GAUGE), [0, 0, 0], "rail", NEAR) for way in (-1, 1)], *[rod(RAIL * 0.9, led(way * GAUGE, 0, FEW), [0, 0, 0], "rail", [1, 1]) for way in (-1, 1)], swept(flat(1.1, 0.4), led(0, -0.3, FEWER), [0, 0, 0], "beam", FAR),
            *[swept(thick, led(0, -BEAM, ks), [0, 0, 0], "beam", lv) for part_ in (low, high) for ks, lv in ((part_, NEAR), ([k for k in FEW if k in part_], [1, 1]))], *on("loop == 0", [swept(thick, led(0, -BEAM, range(first, last + 1)), [0, 0, 0], "beam", MID)]), ties()]


# ------------------------------------------------------------------ what carries it
def bents(many, x, y, z, h, out_=None, low=3.2, **more):
    """Columns under the beam where the rails are at height y, all in formulas of k: a post on its plate while they are low; higher up two slim legs that
    open downwards, bolted together of lengths, with ties. h: which way the track goes."""
    top = f"({y}) - {FOOT + 0.05}"
    own = dict(k="i", **more, xk=x, zk=z, tk=top, hk=h, r_="0.11 + 0.0035 * tk", o_="0.4 + 0.105 * tk")
    if out_:
        own["xk"], own["zk"] = f"{x} + ({out_}) * sin({h})", f"{z} + ({out_}) * cos({h})"
    post, tall = f"tk <= {low}", f"tk > {low}"
    leg = lambda way, t, r="0": [f"xk + {way} * (0.2 + (o_ - 0.2) * {r4(1 - t)}) * sin(hk)", f"tk * {t} + ({r})" if t else f"0.28 + ({r})", f"zk + {way} * (0.2 + (o_ - 0.2) * {r4(1 - t)}) * cos(hk)"]
    kw = lambda when, n=1: dict(count=many if n == 1 else f"({many}) * {n}", when=when, let=own if n == 1 else {**own, "k": f"floor(i / {n})", "q_": f"i % {n}"})
    out = [cyl(0.13, "tk - 0.26", ["xk", 0.28, "zk"], "metal", NEAR, hide="top bottom", **kw(post)), box(0.24, "tk", 0.24, ["xk", 0, "zk"], "metal", FROM_MID, hide="top bottom", **kw(post)), box(0.5, 0.03, 0.5, ["xk", 0.25, "zk"], "metal", NEAR, turn=[0, "hk", 0], hide="bottom", **kw(post)), box(0.8, 0.25, 0.8, ["xk", 0, "zk"], "concrete_fair", MID, turn=[0, "hk", 0], hide="bottom", round=0.02, **kw(post)),
           box(0.5, 0.07, 0.62, ["xk", "tk - 0.02", "zk"], "metal", MID, turn=[0, "hk + 90", 0], round=0.006, **kw("1"))]
    for way in (-1, 1):
        out += [swept([[f"r_ * {r4(co(a))}", f"r_ * {r4(si(a))}"] for a in range(0, 360, 30)], [leg(way, 0), leg(way, 1)], [0, 0, 0], "metal", NEAR, **kw(tall)), swept([["0 - r_", "0 - r_"], ["r_", "0 - r_"], ["r_", "r_"], ["0 - r_", "r_"]], [leg(way, 0), leg(way, 1)], [0, 0, 0], "metal", [1, 1], **kw(tall)),
                box(0.9, 0.25, 0.9, [leg(way, 0)[0], 0, leg(way, 0)[2]], "concrete_fair", MID, turn=[0, "hk", 0], hide="bottom", round=0.02, **kw(tall)), cyl("r_ + 0.13", 0.035, [leg(way, 0)[0], 0.25, leg(way, 0)[2]], "metal", NEAR, hide="bottom", **kw(tall))]
        for t in (0.3, 0.64):  # the flanges where two lengths are bolted
            out.append(swept([[f"(r_ + 0.055) * {r4(co(a))}", f"(r_ + 0.055) * {r4(si(a))}"] for a in range(0, 360, 36)], [leg(way, t), leg(way, t, "0.09")], [0, 0, 0], "metal", NEAR, **kw("tk > 7")))
    for t, when in ((0.34, "tk > 4.5"), (0.68, "tk > 10")):
        out.append(pipe(0.07, [leg(-1, t), leg(1, t)], [0, 0, 0], "metal", MID, 8, **kw(when)))
    out.append(box("tk > 6 ? 0.5 : 0.3", "tk", 0.2, ["xk", 0, "zk"], "metal", FAR, turn=[0, "hk + 90", 0], hide="top bottom", **kw(tall)))
    return out


def supports():
    """Under every stretch, closer where it is high. No leg stands in the way of a train."""
    lift_y = f"yb + (yc - yb) * {r4(ease(0.5, *LIFT)[1])} * (u_ - {LIFT[0] / 2})"
    drop_y = f"yt - (yt - yv) * {r4(ease(0.5, *DROP)[1])} * (u_ - {DROP[0] / 2})"
    around = lambda many, cx, cz, r, first, way, y, **k: bents(many, f"{cx} + {way} * {r} * sin(h_)", y, f"{cz} + {way} * {r} * cos(h_)", "h_", h_=f"{first} + {way} * 180 * (k + 0.5) / {many}", **k)
    wave = lambda x0, long, n, highs, z, way, per: [bents(per + (k == n - 1), f"{x0} + {way} * {long} * ({k} + u_) / {n}", f"{'yv' if z == 'zb' else 'yh'} + {highs[k]} * (0.5 - 0.5 * cos(360 * u_))", z, 0, u_=f"k / {per}") for k in range(n)]
    return [bents("nl_", "xl + ll_ * u_", lift_y, "za", 0, u_="0.16 + 0.66 * k / (nl_ - 1)"), bents(1, "xl + ll_ * 0.05", "yb + 0.05", "za", 0), bents(2, "xc_ - 1.4 + 5.6 * k", "k == 0 ? yc : yt + 0.02", "za", 0),
            around(6, "xr", "(za + zb) / 2", "r1", 0, 1, "yt"), bents(4, "xd - ld_ * u_", drop_y, "zb", 180, u_="0.31 + 0.11 * k"), bents(1, "xd - ld_ * 0.86", "yv + 0.035 * (yt - yv)", "zb", 180), wave("(xd - ld_)", "la_", 1, ["ha_"], "zb", -1, 8),
            bents(1, "x2 + 0.5", "yv", "zo", 180, out_="0 - 0.74 * sin(rl_)"), around(3, "x2", "(zo + zc) / 2", "r2", 180, 1, "yv + (yh - yv) * (k + 0.5) / 3", out_="0.74 * sin(rl_ * (1 - (k + 0.5) / 3))"),
            wave("(x2 + 1.5)", "lc_", 3, ["hb_", "(0.86 * hb_)", "(0.72 * hb_)"], "zc", 1, 4), around(3, "x3", "(zc + zd) / 2", "r2", 360, -1, "yh"), wave("(x3 - 1.5)", "le_", 3, ["(0.62 * hb_)", "(0.54 * hb_)", "(0.46 * hb_)"], "zd", -1, 4), around(3, "x4", "(zd + za) / 2", "r2", 180, 1, "yh"),
            bents(3, "x4 + 0.6 + 3.2 * k", "yh", "za", 0), bents(1, "x4 + 9.4", "(yh + yb) / 2 + 0.05", "za", 0),
            box(0.3, "yb - 0.7", 0.5, ["xs + 0.4 + (ls + 0.4) * i / 5", 0, "za"], "concrete_fair", MID, count=6, hide="top bottom")]


# ------------------------------------------------------------------ the loop's girder, its legs, its name
def ring_girder():
    ks, few = range(at["loop"] + 5, at["out"] - 4), sorted({*range(at["loop"] + 5, at["out"] - 4, 2), at["out"] - 5})
    out = []
    face = lambda way, x, y, wide: [[way * x, y - way * wide / 2], [way * x, y + way * wide / 2], [way * (x - 0.02), y + way * wide / 2], [way * (x - 0.02), y - way * wide / 2]]  # the first edge is the one that is seen
    for lv, some in ((NEAR, ks), ([1, 1], few)):
        whole_ = led(0, 0, some)
        out += [swept([[-0.4, -0.96], [0.4, -0.96], [0.4, -0.4], [-0.4, -0.4]], whole_, [0, 0, 0], "ring", lv), *[swept([[way * 0.425 - 0.025, -1.06], [way * 0.425 + 0.025, -1.06], [way * 0.425 + 0.025, -0.3], [way * 0.425 - 0.025, -0.3]], whole_, [0, 0, 0], "ring", lv) for way in (-1, 1)]]
        out += [swept(face(way, 0.462, y, 0.12), whole_, [0, 0, 0], "bulbs_warm", lv, fit=True, when="lit") for way in (-1, 1) for y in (-0.99, -0.37)]
        out.append(swept([[0.36, -0.975], [-0.36, -0.975], [-0.36, -0.955], [0.36, -0.955]], whole_, [0, 0, 0], "bulbs_warm", lv, fit=True, when="lit"))
    out.append(swept(flat(0.95, 0.75), led(0, -0.68, sorted({*few[::2], few[-1]})), [0, 0, 0], "ring", FAR))
    for k in range(at["loop"] + 5, at["out"] - 5):  # a pattern of diamonds between the two rows of lamps
        q = k - at["loop"]
        aim = (LOOP[q]["aim"] + LOOP[q + 1]["aim"]) / 2
        for way in (-1, 1):
            a, b = beside(line[k], way * 0.455, -0.68), beside(line[k + 1], way * 0.455, -0.68)
            out.append(prism(0.02, [["0 - hl * 0.026", 0], [0, -0.21], ["hl * 0.026", 0], [0, 0.21]], [f"(({u}) + ({w})) / 2" for u, w in zip(a, b)], "pb" if q % 2 == 0 else "pa", NEAR, turn=[0, f"{r4(LOOP[q]['slant'])} * lr_", r4(-aim)]))
    for k in (WIDEST - 5, WIDEST + 5, TURNS - WIDEST - 5, TURNS - WIDEST + 5, TURNS // 2):  # collars where the ring is bolted together
        p, spot = LOOP[k], beside(line[at["loop"] + k], 0, -0.68)
        out.append(prism(0.3, [["(-0.5) * c_ - 0.42 * s_", "0 - 0.42 * c_ + 0.5 * s_"], ["0.5 * c_ - 0.42 * s_", "0 - 0.42 * c_ - 0.5 * s_"], ["0.5 * c_ + 0.42 * s_", "0.42 * c_ - 0.5 * s_"], ["(-0.5) * c_ + 0.42 * s_", "0.42 * c_ + 0.5 * s_"]], spot, "ring", MID, let=dict(c_=f"cos({r4(p['roll'])} * lr_)", s_=f"sin({r4(p['roll'])} * lr_)"), turn=[0, f"270 - {r4(p['slant'])} * lr_", r4(-p["aim"])], round=0.02))
    return on("loop", out)


def ring_legs():
    """At its widest points the girder goes on straight down to a long plinth; a web and a strut tie it to the ring."""
    out = []
    for k, way in ((WIDEST, -1), (TURNS - WIDEST, 1)):  # the first leg stands ahead, towards -x
        p = at["loop"] + k
        x, y, z = beside(line[p], 0, -0.68)
        xl, yl, zl = f"lx{k}_", f"ly{k}_", f"lz{k}_"
        sums.update({xl: x, yl: y, zl: z})
        out += [box(0.56, f"{yl} - 0.55", 0.8, [xl, 0.55, zl], "ring", ALL, hide="bottom"), *[box(0.78, f"{yl} - 0.6", 0.05, [xl, 0.6, f"{zl} + {two_} * 0.425"], "ring", MID, count=2)], *[box(0.12, f"{yl} - 0.75", 0.02, [f"{xl} + {q} * 0.31", 0.7, f"{zl} + {two_} * 0.457"], "bulbs_warm", MID, count=2, fit=True, when="lit") for q in (-1, 1)], box(0.02, f"{yl} - 0.75", 0.72, [f"{xl} + {way} * 0.285", 0.7, zl], "bulbs_warm", MID, fit=True, when="lit"),
                prism(0.02, [[0, -0.3], [0.2, 0], [0, 0.3], [-0.2, 0]], [xl, f"1.4 + ({yl} - 2) * floor(i / 2) / 7", f"{zl} + {two_} * 0.455"], ["pb", "pa"], NEAR, count=14, pick="floor(i / 2)"), box(1.3, 0.12, 1.3, [xl, 0.5, zl], "ring", MID, round=0.015), *[cyl(0.035, 0.06, [f"{xl} + {two_} * 0.55", 0.62, f"{zl} + (i < 2 ? -1 : 1) * 0.55"], "steel", NEAR, count=4)]]
        ring_ = [beside(line[at["loop"] + (k - q if k == WIDEST else k + q)], 0, -0.9) for q in (1, 2, 3, 4)]  # the ring's outer face, going down
        inner = f"{xl} + {-way} * 0.2"
        web = [[inner, ring_[3][1]], [ring_[3][0], ring_[3][1]], [ring_[2][0], ring_[2][1]], [ring_[1][0], ring_[1][1]], [ring_[0][0], ring_[0][1]], [inner, ring_[0][1]]]
        out.append(prism(0.5, web if way < 0 else web[::-1], [0, 0, zl], "ring", MID))
        low = beside(line[at["loop"] + (k - 6 if k == WIDEST else k + 6)], 0, -0.8)
        out.append(box(f"abs({low[0]} - {xl})", 0.4, 0.5, [f"({low[0]} + {xl}) / 2", f"{low[1]} - 0.2", zl], "ring", MID, hide="left right"))
    out += [box("lx36_ - lx12_ + 2.4", 0.5, "lead + 2.4", ["(lx12_ + lx36_) / 2", 0, "zb - lead / 2"], "panel_scroll_red", ALL, fit=True, hide="bottom"), box("lx36_ - lx12_ + 2.6", 0.06, "lead + 2.6", ["(lx12_ + lx36_) / 2", 0.47, "zb - lead / 2"], "concrete_fair", MID)]
    for k in (3, 6, TURNS - 6, TURNS - 3):  # short stools from the plinth to the foot of the ring
        x, y, z = beside(line[at["loop"] + k], 0, -0.72)
        out.append(box(0.4, f"{y} - 0.5", 0.5, [x, 0.5, z], "ring", MID, hide="top bottom"))
    return on("loop", out)


def lamps_name(text, cap, x, y, z, plate, m, lv=MID, when=None, wide=0.24):
    """A name in capitals made of lamps, on a plate a little wider; each stroke is a bar. `cap` is a formula."""
    out, along, n = [], -(sum(S[c][0] for c in text) + 0.34 * (len(text) - 1)) / 2, 0
    for c in text:
        for stroke in S[c][1]:
            for (a0, b0), (a1, b1) in zip(stroke, stroke[1:]):
                long, aim = math.hypot(a1 - a0, b1 - b0), math.degrees(math.atan2(b1 - b0, a1 - a0))
                mx, my, n = along + (a0 + a1) / 2, (b0 + b1) / 2, n + 1
                kw = dict(turn=[0, 0, r4(aim)], **({"when": when} if when else {}))
                out += [box(f"({cap}) * {r4(long)} + {wide + 0.12}", wide + 0.12, 0.1, [f"{x} + ({cap}) * {r4(mx)}", f"{y} + ({cap}) * {r4(my)} - {wide / 2 + 0.06}", f"{z} + {0.002 * (n % 3)}"], plate, lv, **kw),
                        box(f"({cap}) * {r4(long)} + {wide * 0.8:.3f}", wide, 0.03, [f"{x} + ({cap}) * {r4(mx)}", f"{y} + ({cap}) * {r4(my)} - {wide / 2}", f"{z} + {0.062 + 0.003 * (n % 3)}"], m, lv, fit=True, hide="back", **kw)]
        along += S[c][0] + 0.34
    return out


def plain_name(text, cap, x, y, z, m, lv=NEAR):
    """A word in flat painted capitals that looks to +z."""
    out, along = [], -(sum(S[c][0] for c in text) + 0.34 * (len(text) - 1)) / 2
    for c in text:
        out += [swept(flat(0.05, 0.05), [[r4(cap * (along + a)), r4(cap * b), 0] for a, b in stroke], [x, y, z], m, lv) for stroke in S[c][1]]
        along += S[c][0] + 0.34
    return out


def loop_name():
    """The name over the loop on its light frame, one lamp beside the other."""
    top, mid = "(yv + hl + 1.05)", f"(xq - hl * {r4((WIDE + BACK) / 2)})"
    cap = "(hl * 0.135)"
    out = lamps_name("COMET", cap, mid, f"{top} + 0.45", "(zb - lead / 2 + 0.16)", "pa", "bulbs_warm")
    for k in range(TURNS // 2 - 8, TURNS // 2 + 9, 2):
        x, y, z = beside(line[at["loop"] + k], 0, -1.0)
        out.append(bar(0.035, [[x, y, "zb - lead / 2"], [x, f"{top} + 0.3 + {cap}", "zb - lead / 2"]], [0, 0, 0], "metal", MID))
        out.append(rod(0.025, [[x, y, "zb - lead / 2"], [x, f"{top} + 0.3 + {cap}", "zb - lead / 2 - 0.03"], [x, y, "zb - lead / 2 - 0.4"]], [0, 0, 0], "metal", NEAR))
    out += [bar(0.03, [[f"{mid} - {cap} * 2.6", f"{top} + 0.32 + {cap} * {q}", "zb - lead / 2"], [f"{mid} + {cap} * 2.6", f"{top} + 0.32 + {cap} * {q}", "zb - lead / 2"]], [0, 0, 0], "metal", MID) for q in (0, 0.55, 1.1)]
    out.append(box(f"{cap} * 4.9", cap, 0.1, [mid, f"{top} + 0.45", "zb - lead / 2"], "pa", FAR))
    return on("loop && sign", out)


# ------------------------------------------------------------------ the lift: chain, walkway, white band, pennants
def lift():
    ks = range(at["foot"], at["crest"] + 2)
    some = led(0, 0, ks)
    walk = lambda out_, up: [[x, f"{y} + {up}", f"za + {out_}"] for x, y, _ in some]
    t0, t1 = LIFT[0], 1 - LIFT[1]
    y_at = lambda u: f"(yb + (yc - yb) * {r4(ease(0.5, *LIFT)[1])} * ({u} - {LIFT[0] / 2}))"
    out = [swept(flat(0.26, 0.08), led(0, -0.2, ks), [0, 0, 0], "graphite", MID), rod(0.03, led(0, -0.13, ks), [0, 0, 0], "steel_brushed", NEAR), swept(flat(0.62, 0.05), walk(1.12, -0.1), [0, 0, 0], "steel_tread", ALL),
           *[pipe(0.024, walk(1.42, up), [0, 0, 0], "enamel_cream", NEAR, 6) for up in (0.45, 1.0)], rod(0.024, walk(1.42, 1.0), [0, 0, 0], "enamel_cream", [1, 1]), swept(flat(0.025, 0.3), walk(1.42, 0.7), [0, 0, 0], "enamel_cream", MID), swept(flat(0.012, 0.16), walk(1.435, 0.7), [0, 0, 0], "pa", MID),
           *[swept([[way * 0.215, -way * 0.06], [way * 0.215, way * 0.06], [way * 0.2, way * 0.06], [way * 0.2, -way * 0.06]], led(0, -BEAM, ks), [0, 0, 0], "bulbs_warm", MID, fit=True, when="lit") for way in (-1, 1)],
           bar(0.022, [["x_", "y_ - 0.12", "za + 1.42"], ["x_", "y_ + 1.0", "za + 1.42"]], [0, 0, 0], "enamel_cream", NEAR, count="nr_ + 1", let=dict(u_=f"{t0} + {r4(t1 - t0)} * i / nr_", x_="xl + ll_ * u_", y_=y_at("u_"))), rod(0.04, [["x_", "y_ - 0.17", "za + 1.42"], ["x_", "y_ - 0.17", "za + 0.45"], ["x_", "y_ - 0.55", "za + 0.18"]], [0, 0, 0], "beam", NEAR, count="nr_ + 1", let=dict(u_=f"{t0} + {r4(t1 - t0)} * i / nr_", x_="xl + ll_ * u_", y_=y_at("u_")))]
    # treads across the steep walkway
    out.append(box(0.05, 0.05, 0.6, ["x_", "y_ - 0.09", "za + 1.12"], "safety_yellow", NEAR, count="3 * nr_", let=dict(u_=f"{t0} + {r4(t1 - t0)} * (i + 0.5) / (3 * nr_)", x_="xl + ll_ * u_", y_=y_at("u_"))))
    flag = dict(k="floor(i / 1)", u_="(k + 0.4) / nf_", x_="k < nf_ ? xl + ll_ * u_ : xc_ + 0.3", y_=f"k < nf_ ? {y_at('clamp(u_, 0.1, 0.9)')} : yc")
    out += [cyl(0.035, 3.3, ["x_", "y_ - 0.15", "za + 1.5"], "enamel_cream", MID, count="nf_ + 1", let=flag, top=0.022), ball(0.05, ["x_", "y_ + 3.18", "za + 1.5"], "sign_gold", NEAR, count="nf_ + 1", let=flag),
            sheet(0.012, [[0.03, "3.05 + y_", 0], [0.03, "2.35 + y_", 0], [0.62, "2.5 + y_", 0.1], [0.62, "2.9 + y_", 0.1]], ["x_", 0, "za + 1.5"], ["pa", "pb"], ALL, count="nf_ + 1", let=flag, pick="i"), prism(0.012, [[0, -0.2], [0.55, 0], [0, 0.2]], ["x_ + 0.62", "y_ + 2.7", "za + 1.6"], ["pa", "pb"], ALL, count="nf_ + 1", let=flag, pick="i", turn=[0, 12, 0])]
    # the drive at the crest, on its stage, with its wheel, its motor and a guard
    out += [box(2.6, 0.06, 1.5, ["xc_ + 0.5", "yc - 0.85", "za - 1.35"], "steel_tread", MID), box(0.1, 0.12, 2.4, ["xc_ - 0.5 + 2 * i", "yc - 0.96", "za - 0.8"], "metal", MID, count=2), wheel(0.36, 0.08, ["xc_ + 0.2", "yc - 0.52", "za"], "graphite", NEAR, 18), cyl(0.05, 1.3, ["xc_ + 0.2", "yc - 0.52 - 0.65", "za - 0.6"], "steel_brushed", NEAR, turn=[90, 0, 0]), box(0.5, 0.6, 0.4, ["xc_ + 0.2", "yc - 0.79", "za - 1.1"], "enamel_blue", NEAR, round=0.03), cyl(0.2, 0.7, ["xc_ + 0.75", "yc - 0.9", "za - 1.15"], "enamel_blue", NEAR, turn=[0, 0, 90], round=0.02),
            *[pipe(0.024, [["xc_ - 0.78", "yc - 0.8", "za - 0.65"], ["xc_ - 0.78", f"yc - 0.8 + {up}", "za - 0.65"], ["xc_ - 0.78", f"yc - 0.8 + {up}", "za - 2.08"], ["xc_ + 1.78", f"yc - 0.8 + {up}", "za - 2.08"], ["xc_ + 1.78", f"yc - 0.8 + {up}", "za - 0.65"], ["xc_ + 1.78", "yc - 0.8", "za - 0.65"]], [0, 0, 0], "enamel_cream", MID if up > 1 else NEAR, 6) for up in (0.55, 1.05)], box(0.04, 1.05, 0.04, ["xc_ - 0.78 + 0.64 * i", "yc - 0.8", "za - 2.08"], "enamel_cream", NEAR, count=5)]
    # brakes: fins between the rails, a box of air beside them; tyres that push the train out of the station
    out += [box(1.7, 0.18, 0.035, ["x4 + 1.4 + 2 * floor(i / 2)", "yh - 0.16", f"za + {two_} * 0.1"], "enamel_yellow", MID, count=6), box(1.5, 0.12, 0.34, ["x4 + 1.4 + 2 * i", "yh - 0.3", "za"], "graphite", NEAR, count=3), cyl(0.12, 0.9, ["x4 + 3.4", "yh - 0.95", "za - 0.7"], "enamel_blue", NEAR, turn=[0, 0, 90], round=0.03), wheel(0.2, 0.16, ["xs + 1.2 + (ls - 2) * i / 4", "yb - 0.13", "za"], "rubber", NEAR, 16, count=5), wheel(0.1, 0.18, ["xs + 1.2 + (ls - 2) * i / 4", "yb - 0.13", "za"], "enamel_red", NEAR, 10, count=5)]
    return out


# ------------------------------------------------------------------ the train
CARX = "xs + 1.35 + 2.5 * kc"
ROWS = (0.44, -0.62)
BLOCK = [[-0.5, 0.0], [0.4, 0.0], [0.5, 0.1], [0.47, 0.3], [0.38, 0.42], [0.1, 0.36], [-0.12, 0.38], [-0.3, 0.52], [-0.5, 0.6], [-0.56, 0.5]]  # a tub's flank: cut low beside the rider, high behind the back
SHELL = [[-0.32, 0.0], [0.1, 0.02], [0.13, 0.1], [0.08, 0.16], [-0.14, 0.13], [-0.24, 0.5], [-0.22, 0.6], [-0.26, 0.86], [-0.37, 0.86], [-0.4, 0.5]]
HARNESS = [[-0.28, 0.62, 0], [-0.2, 0.74, 0], [-0.06, 0.72, 0], [0.05, 0.56, 0], [0.09, 0.34, 0], [0.06, 0.22, 0]]
SIT = 0.36  # the seat's foot over the rail


def train():
    """Each car: a black tray on two sets of wheels that hold the rail from above, beside and below; two stepped tubs with striped flanks; four high-backed
    seats with bars over the shoulders. The first has a round nose with lamps, the last a flat tail."""
    out = []

    def car(make, *size, x=0, y=0, z=0, m, each=1, lv=NEAR, moves="train", when=None, **k):
        own = {"kc": "i" if each == 1 else f"floor(i / {each})", **k.pop("let", {})}
        out.append(make(*size, [f"{CARX} + ({x})" if x else CARX, f"yb + {y}" if y else "yb", f"za + ({z})" if z else "za"], m, lv, let=own, count="cars" if each == 1 else f"cars * {each}", moves=moves, **({"when": when} if when else {}), **k))

    row, hand, end = f"((floor(i / 2) % 2 == 0 ? {ROWS[0]} : {ROWS[1]}))", "((i % 2 == 0 ? -0.29 : 0.29))", "((i % 4 < 2 ? -0.82 : 0.82))"
    rowx, sides = f"((floor(i / 2) % 2 == 0 ? {ROWS[0]} : {ROWS[1]}))", "((i % 2 == 0 ? -0.62 : 0.62))"
    one = f"((i % 2 == 0 ? {ROWS[0]} : {ROWS[1]}))"
    # tray and running gear
    car(prism, 1.12, [[-1.16, 0.17], [1.16, 0.17], [1.16, 0.32], [-1.16, 0.32]], m="plastic_black", lv=MID)
    car(prism, 0.05, [[-1.17, 0.14], [1.1, 0.14], [1.17, 0.2], [1.17, 0.36], [-1.17, 0.36]], z="((i % 2 == 0 ? -0.6 : 0.6))", m="plastic_black", each=2, round=0.012)
    car(box, 0.5, 0.08, 0.1, x=-1.25, y=0.2, m="graphite", lv=MID)
    car(cyl, 0.05, 1.3, x="((i % 2 == 0 ? -0.82 : 0.82))", y=-0.45, m="steel_brushed", each=2, turn=[90, 0, 0])
    car(prism, 0.06, [[-0.36, 0.1], [-0.3, -0.06], [-0.14, -0.2], [0.14, -0.2], [0.3, -0.06], [0.36, 0.1], [0.16, 0.26], [-0.16, 0.26]], x=end, z="((i % 2 == 0 ? -0.74 : 0.74))", m="graphite", each=4, round=0.01)
    wheels = "((i % 8 < 4 ? -0.82 : 0.82) + (floor(i / 2) % 2 == 0 ? -0.19 : 0.19))"
    car(wheel, 0.115, 0.075, x=wheels, y=0.177, z="((i % 2 == 0 ? -0.5 : 0.5))", m="rubber", each=8)
    car(wheel, 0.06, 0.09, x=wheels, y=0.177, z="((i % 2 == 0 ? -0.51 : 0.51))", m="enamel_red", each=8, corners=8)
    for place, r, y, z, turn in (("under", 0.075, -0.137, 0.5, None), ("beside", 0.075, 0, 0.638, [90, 0, 0])):
        car(wheel, r, 0.07, x=end, y=y, z=f"((i % 2 == 0 ? {-z} : {z}))", m="rubber", each=4, corners=12, turn=turn)
    # the tubs
    car(prism, 0.05, BLOCK, x=rowx, y=0.33, z=sides, m="shell", each=4, round=0.015)
    for low, high, m in ((0.07, 0.13, "pb"), (0.17, 0.2, "enamel_cream")):
        car(prism, 0.012, [[-0.49, low], [0.46, low], [0.47, high], [-0.51, high]], x=rowx, y=0.33, z="((i % 2 == 0 ? -0.648 : 0.648))", m=m, each=4)
    car(prism, 1.2, [[0.38, 0.0], [0.5, 0.1], [0.47, 0.3], [0.38, 0.42], [0.27, 0.44], [0.24, 0.38], [0.36, 0.28], [0.38, 0.12], [0.32, 0.03]], x=one, y=0.33, m="shell", each=2, round=0.015)
    car(prism, 1.2, [[-0.5, 0.02], [-0.44, 0.02], [-0.46, 0.58], [-0.5, 0.6], [-0.56, 0.5]], x=one, y=0.33, m="shell", each=2)
    car(prism, 1.24, [[-1.12, 0.33], [0.9, 0.33], [0.94, 0.6], [0.6, 0.72], [0.0, 0.7], [-0.06, 0.92], [-0.12, 0.7], [-1.06, 0.7], [-1.16, 0.93]], m="shell", lv=[1, 1])
    car(prism, 1.2, [[-1.16, 0.15], [1.1, 0.15], [1.0, 0.7], [-1.1, 0.95]], m="shell", lv=FAR)
    # the riders' places
    car(prism, 0.46, SHELL, x=row, y=SIT, z=hand, m="seat", each=4, round=0.03)
    car(prism, 0.36, [[-0.12, 0.15], [0.07, 0.17], [0.1, 0.15], [0.07, 0.2], [-0.12, 0.185]], x=row, y=SIT, z=hand, m="leather_black", each=4)
    car(box, 0.05, 0.34, 0.34, x=f"{row} - 0.185", y=SIT + 0.17, z=hand, m="leather_black", each=4, turn=[0, 0, 15], round=0.015)
    car(box, 0.07, 0.2, 0.26, x=f"{row} - 0.225", y=SIT + 0.65, z=hand, m="leather_black", each=4, turn=[0, 0, 8], round=0.02)
    car(box, 0.4, 0.62, 1.0, x=one, y=SIT + 0.1, m="seat", each=2, lv=[1, 1], hide="bottom")
    beside_ = lambda far: f"((floor(i / 2) % 2 == 0 ? -0.29 : 0.29) + (i % 2 == 0 ? -{far} : {far}))"
    pair = f"((floor(i / 4) % 2 == 0 ? {ROWS[0]} : {ROWS[1]}))"
    out.append(pipe(0.022, HARNESS, [f"{CARX} + {pair}", f"yb + {SIT}", f"za + {beside_(0.13)}"], "guard", NEAR, 7, let=dict(kc="floor(i / 8)"), count="cars * 8", moves="bars"))
    out.append(pipe(0.045, HARNESS[1:5], [f"{CARX} + {pair}", f"yb + {SIT}", f"za + {beside_(0.13)}"], "leather_black", NEAR, 7, let=dict(kc="floor(i / 8)"), count="cars * 8", moves="bars"))
    car(box, 0.07, 0.09, 0.36, x=f"{row} + 0.07", y=SIT + 0.19, z=hand, m="guard", each=4, moves="bars", round=0.02)
    # nose and tail
    head = dict(when="kc == cars - 1")
    car(lathe, [[0.5, 0.15], [0.62, 0.22], [0.63, 0.42], [0.58, 0.6], [0.44, 0.72], [0.2, 0.78], [0, 0.79]], x=0.93, m="shell", lv=NEAR, sweep=180, turn=[0, -90, 0], **head)
    car(lathe, [[0.5, 0.15], [0.62, 0.4], [0.4, 0.74], [0, 0.79]], x=0.93, m="shell", lv=FROM_MID, sweep=180, turn=[0, -90, 0], **head)
    car(lathe, [[0.635, 0.4], [0.641, 0.4], [0.638, 0.46], [0.63, 0.46]], x=0.93, m="pb", sweep=180, turn=[0, -90, 0], **head)
    car(lathe, [[0.63, 0.5], [0.622, 0.5], [0.615, 0.53], [0.6, 0.53]][::-1], x=0.93, m="enamel_cream", sweep=180, turn=[0, -90, 0], **head)
    car(cyl, 0.085, 0.05, x="0.93 + 0.56", y=0.27, z="(i % 2 == 0 ? -0.24 : 0.24)", m="lamp_strip", each=2, turn=[0, "i % 2 == 0 ? 22 : -22", -90], when="kc == cars - 1")
    car(cyl, 0.1, 0.045, x="0.93 + 0.55", y=0.27, z="(i % 2 == 0 ? -0.24 : 0.24)", m="steel_brushed", each=2, turn=[0, "i % 2 == 0 ? 22 : -22", -90], when="kc == cars - 1")
    car(box, 0.04, 0.09, 0.14, x=-1.19, y=0.5, z="(i % 2 == 0 ? -0.42 : 0.42)", m="signal_red", each=2, when="kc == 0")
    return out


# ------------------------------------------------------------------ the station
FRONT = "(za + 3.9)"  # the deck's edge towards the public
GX = "(xs + 1.35 + 2.5 * i)"


def drum(x, y, z, when="1"):
    """A pillar's head of coloured lamps, ring over ring."""
    out = []
    for k, m in enumerate(("bulbs_red", "bulbs_green", "bulbs_warm", "bulbs_blue")):
        out += [lathe([[0.36, 0], [0.36, 0.12]], [x, f"{y} + {0.14 * k}", z], m, NEAR, fit=True), lathe([[0.33, 0], [0.33, 0.14]], [x, f"{y} + {0.14 * k}", z], "metal", NEAR)]
    return out + [cyl(0.4, 0.04, [x, f"{y} - 0.04", z], "enamel_cream", MID), cyl(0.4, 0.05, [x, f"{y} + 0.56", z], "enamel_cream", MID, round=0.01), cyl(0.36, 0.56, [x, y, z], "bulbs_warm", [1, 1], fit=True)]


def railing(x0, x1, y, z, bays):
    """A painted railing along x: framed panels under a rounded rail."""
    long = f"(({x1}) - ({x0}))"
    step_ = f"({long} / ({bays}))"
    mid = f"{x0} + {step_} * (i + 0.5)"
    return [box(0.07, 1.08, 0.07, [f"{x0} + {step_} * i", y, z], "enamel_cream", MID, count=f"{bays} + 1", round=0.006), box(long, 0.06, 0.1, [f"(({x0}) + ({x1})) / 2", f"{y} + 1.06", z], "enamel_cream", MID, round=0.015), box(f"{step_} - 0.14", 0.05, 0.05, [mid, f"{y} + 0.14", z], "enamel_cream", MID, count=bays), box(f"{step_} - 0.14", 0.05, 0.05, [mid, f"{y} + 0.9", z], "enamel_cream", MID, count=bays),
            box(f"{step_} - 0.26", 0.58, 0.03, [mid, f"{y} + 0.25", z], ["pa", "pb"], MID, count=bays, pick="i"), prism(0.045, [["0 - (stp_ - 0.5) / 2", 0], [0, -0.21], ["(stp_ - 0.5) / 2", 0], [0, 0.21]], [mid, f"{y} + 0.54", z], "enamel_cream", NEAR, count=bays, let=dict(stp_=step_))]


def hexes(x, y, z, many, turn=0, **more):
    """The fascia's hexagons: a coloured cell in a pale rim with a ring of small lamps and one large lamp."""
    kw = dict(count=many, let=more or None)
    shift = lambda far: [x if not turn else f"{x} + {far}", y, z if turn else f"{z} + {far}"]
    turn_ = [0, turn, 0] if turn else None
    return [prism(0.06, polygon(0.33, 6), shift(0.03), "enamel_cream", MID, turn=turn_, **kw), prism(0.05, polygon(0.26, 6), shift(0.05), ["enamel_red", "enamel_yellow", "enamel_green", "enamel_blue"], MID, turn=turn_, pick="i", **kw), prism(0.03, polygon(0.17, 12), shift(0.075), "enamel_cream", NEAR, turn=turn_, **kw), ball(0.1, shift(0.1), ["bulb_warm", "bulb_amber"], NEAR, pick="i", **kw)]


def station_():
    dx, dl = "(xs + ls / 2)", "(ls - 0.2)"
    out = [# the deck, its striped skirt, its edge along the train
           box(dl, 0.06, 3.12, [dx, "yp - 0.06", "za + 2.34"], "floor_planks", ALL, hide="bottom", grain="x"), box(dl, 0.12, 0.05, [dx, "yp - 0.13", "za + 0.77"], "safety_yellow", MID),
           *[box(dl, "(yp - 0.06) / 3", 0.04, [dx, f"(yp - 0.06) / 3 * {k}", f"za + 3.88 + {0.012 * (k % 2)}"], m, MID) for k, m in enumerate(("pa", "enamel_cream", "pa"))], box(0.04, "yp - 0.07", 3.0, [f"{dx} + {two_} * (ls / 2 - 0.12)", 0, "za + 2.38"], "pa", MID, count=2), box(dl, 0.14, 0.02, [dx, "yp - 0.1", "za + 3.92"], "bulbs_warm", MID, fit=True, when="lit"), box(0.12, "yp - 0.06", 0.12, ["xs + 0.4 + (ls - 0.8) * i / 6", 0, "za + 0.95"], "metal", NEAR, count=7),
           # the guard along the train: gates at the cars, panels between
           box(0.07, 1.08, 0.07, [f"xs + 1.35 + 2.5 * floor(i / 2) + {two_} * 0.87", "yp", "za + 1.12"], "enamel_cream", MID, count="2 * cars", round=0.006), box(0.76, 0.06, 0.08, [f"{GX} + 1.25", "yp + 1.05", "za + 1.12"], "enamel_cream", MID, count="cars - 1", round=0.01), box(0.68, 0.62, 0.03, [f"{GX} + 1.25", "yp + 0.22", "za + 1.12"], "pb", MID, count="cars - 1"), box("xs + ls - 0.1 - (xs + 1.35 + 2.5 * (cars - 1) + 0.9)", 0.06, 0.08, ["(xs + ls - 0.1 + xs + 1.35 + 2.5 * (cars - 1) + 0.9) / 2", "yp + 1.05", "za + 1.12"], "enamel_cream", MID, round=0.01), box("max(0.1, ls - 2.5 * cars - 0.2)", 0.62, 0.03, ["(xs + ls - 0.1 + xs + 1.35 + 2.5 * (cars - 1) + 0.9) / 2", "yp + 0.22", "za + 1.12"], "pb", MID),
           pipe(0.022, [[-0.8, 0.12, 0], [-0.8, 1.02, 0], [0.8, 1.02, 0], [0.8, 0.12, 0], [-0.8, 0.12, 0]], [GX, "yp", "za + 1.12"], "guard", MID, 6, count="cars", moves="gates"), box(0.024, 0.88, 0.024, ["xs + 1.35 + 2.5 * floor(i / 7) - 0.6 + 0.2 * (i % 7)", "yp + 0.13", "za + 1.12"], "guard", NEAR, count="7 * cars", moves="gates", hide="top bottom"), prism(0.02, polygon(0.17, 16), [GX, "yp + 0.6", "za + 1.12"], ["enamel_red"], NEAR, count="cars", moves="gates"),
           # the outer railing, open at both ends: the stairs in at the right, the ramp out at the left
           railing("xs + 0.15", "xs + ls - 0.15", "yp", "za + 3.82", "nb_"), box(0.07, 1.08, 0.07, [f"{dx} + {two_} * (ls / 2 - 0.15)", "yp", "za + 2.05"], "enamel_cream", MID, count=2), box(0.07, 0.06, 0.9, [f"{dx} + {two_} * (ls / 2 - 0.15)", "yp + 1.05", "za + 1.6"], "enamel_cream", MID, count=2), box(0.03, 0.62, 0.8, [f"{dx} + {two_} * (ls / 2 - 0.15)", "yp + 0.22", "za + 1.6"], "pb", MID, count=2),
           # stairs down to the right
           box(0.32, 0.045, 1.64, ["xs + ls - 0.1 + 0.3 * (i + 0.5)", "yp * (1 - (i + 1) / 7) - 0.045", "za + 2.94"], "steel_tread", MID, count=6), box(0.03, 0.046, 1.64, ["xs + ls - 0.1 + 0.3 * (i + 1) + 0.005", "yp * (1 - (i + 1) / 7) - 0.045", "za + 2.94"], "safety_yellow", NEAR, count=6), prism(0.05, [[0, "yp"], [0, "yp - 0.3"], [1.7, 0], [2.0, 0], [2.0, "yp / 7 + 0.05"]], ["xs + ls - 0.1", 0, f"za + 2.94 + {two_} * 0.86"], "pa", MID, count=2),
           pipe(0.026, [[0, "yp", 0], [0, "yp + 1.0", 0], [1.85, 1.1, 0], [1.85, 0.12, 0]], ["xs + ls - 0.08", 0, f"za + 2.94 + {two_} * 0.86"], "enamel_cream", MID, 8, count=2), pipe(0.018, [[0, "yp + 0.5", 0], [1.85, 0.6, 0]], ["xs + ls - 0.08", 0, f"za + 2.94 + {two_} * 0.86"], "enamel_cream", NEAR, 6, count=2),
           # the ramp out, one in twelve
           prism(1.5, [[0.1, 0], [0.1, "yp - 0.002"], ["0.1 - 11.6 * yp", 0.012], ["0.1 - 11.6 * yp", 0]], ["xs", 0, "za + 2.94"], "steel_tread", MID), *[pipe(r_, [["0.1 - 11.6 * yp", f"{h_}", 0], [0.1, f"yp + {h_}", 0]], ["xs", 0, f"za + 2.94 + {two_} * 0.76"], "enamel_cream", lv, 8, count=2) for r_, h_, lv in ((0.026, 1.0, MID), (0.018, 0.55, NEAR))], box(0.05, "yp * (1 - q_) + 1.0", 0.05, ["xs + 0.1 - 11.6 * yp * q_", 0, f"za + 2.94 + {two_} * 0.76"], "enamel_cream", MID, count=16, let=dict(q_="(floor(i / 2) + 0.5) / 7.6")),
           # posts and roof
           cyl(0.085, "yr_ - (i % 2 == 0 ? yp : 0)", ["xs + 0.6 + (ls - 1.2) * floor(i / 2) / (np_ - 1)", "i % 2 == 0 ? yp : 0", "za + (i % 2 == 0 ? 3.6 : -1.5)"], "enamel_cream", MID, count="2 * np_"), cyl(0.15, 0.1, ["xs + 0.6 + (ls - 1.2) * i / (np_ - 1)", "yp", "za + 3.6"], "sign_gold", NEAR, count="np_"), cyl(0.09, 0.16, ["xs + 0.6 + (ls - 1.2) * i / (np_ - 1)", "yr_ - 0.16", "za + 3.6"], "sign_gold", NEAR, count="np_", top=0.17), box(0.7, 0.2, 0.7, ["xs + 0.6 + (ls - 1.2) * i / (np_ - 1)", 0, "za - 1.5"], "concrete_fair", MID, count="np_"),
           box("ls + 0.9", 0.09, 6.2, [dx, "yr_", "za + 1.25"], "enamel_cream", ALL), box("ls + 0.7", 0.1, 6.0, [dx, "yr_ + 0.42", "za + 1.25"], "sheet_white", MID), box(0.1, 0.16, 5.6, ["xs + 0.6 + (ls - 1.2) * i / (np_ - 1)", "yr_ - 0.16", "za + 1.1"], "enamel_cream", NEAR, count="np_"),
           box("ls + 0.96", 0.74, 0.1, [dx, "yr_ - 0.04", "za + (i == 0 ? 4.35 : -1.85)"], "pa", ALL, count=2), box(0.1, 0.74, 6.2, [f"{dx} + {two_} * (ls / 2 + 0.43)", "yr_ - 0.04", "za + 1.25"], "pa", ALL, count=2),
           hexes("xs - 0.45 + (ls + 0.9) * (i + 0.5) / nh_", "yr_ + 0.33", "za + 4.4", "nh_"), hexes("xs + ls + 0.48", "yr_ + 0.33", "za - 1.85 + 6.2 * (i + 0.5) / 8", 8, 90), *[box("ls + 0.98", 0.12, 0.03, [dx, f"yr_ + {y}", "za + 4.41"], m, MID, fit=True, when="lit") for y, m in ((-0.16, "bulbs_red"), (0.7, "bulbs_warm"))], *[box(0.03, 0.12, 6.3, [f"{dx} + {two_} * (ls / 2 + 0.49)", f"yr_ + {y}", "za + 1.27"], m, MID, count=2, fit=True, when="lit") for y, m in ((-0.16, "bulbs_red"), (0.7, "bulbs_warm"))], box("ls * 0.8", 0.02, 0.24, [dx, "yr_ - 0.02", "za + (i == 0 ? 2.4 : 0.4)"], "bulbs_white", MID, count=2, fit=True, when="lit"),
           # the pillars of lamps at the stairs and at the ramp
           *[q for x in ("xs + ls + 1.95", "xs - 11.6 * yp - 0.15") for q in ([cyl(0.11, 2.9, [x, 0, "za + 4.25"], "enamel_cream", MID), box(0.02, 2.5, 0.12, [f"{x} + 0.105", 0.3, "za + 4.25"], "bulbs_warm", NEAR, fit=True, when="lit"), box(0.12, 2.5, 0.02, [x, 0.3, "za + 4.355"], "bulbs_warm", MID, fit=True, when="lit"), cyl(0.26, 0.14, [x, 0, "za + 4.25"], "pa", MID, round=0.02)] + drum(x, "2.94", "za + 4.25"))]]
    out += on("sign", [*lamps_name("TURBO", "(ls * 0.075)", f"{dx} - ls * 0.215", "yr_ + 1.0", "za + 4.2", "pa", "bulbs_white", wide=0.12), *lamps_name("COMET", "(ls * 0.075)", f"{dx} + ls * 0.21", "yr_ + 1.0", "za + 4.2", "pa", "bulbs_white", wide=0.12), bar(0.03, [["xs + ls * 0.06", 0, 0], ["xs + ls * 0.94", 0, 0]], [0, "yr_ + 0.95 + i * ls * 0.076", "za + 4.14"], "metal", MID, count=2), bar(0.03, [[0, "yr_ + 0.5", 0], [0, "yr_ + 1.0 + ls * 0.076", 0], [0, "yr_ + 0.5", -0.8]], ["xs + ls * (0.08 + 0.168 * i)", 0, "za + 4.12"], "metal", MID, count=6)])
    # the operator's booth across the track, on a stage of its own
    out += [{**p, "at": [p["at"][0], f"yp - 0.2 + ({p['at'][1]})", p["at"][2]]} for p in booth("xs + ls - 1.4", "za - 2.4", "0", roof="pa", wall="enamel_cream")] + [box(2.6, 0.08, 2.0, ["xs + ls - 1.0", "yp - 0.28", "za - 2.5"], "steel_tread", ALL), box(0.1, "yp - 0.28", 0.1, ["xs + ls - 1.0 + (i % 2 == 0 ? -1.2 : 1.2)", 0, "za - 2.5 + (i < 2 ? -0.9 : 0.9)"], "metal", MID, count=4), box(0.3, 0.04, 1.0, ["xs + ls + 0.45 + 0.28 * i", "(yp - 0.2) * (1 - (i + 1) / 5) - 0.04", "za - 2.9"], "steel_tread", MID, count=4)]
    return out


def yard():
    """A fence of painted frames filled with wire mesh all round, with a gate before the stairs and one at the foot of the ramp."""
    out = []

    def side(axis, a, b, other, bays):
        long, spot = f"(({b}) - ({a}))", lambda t, y: [t, y, other] if axis == "x" else [other, y, t]
        size = lambda l, h, t: (l, h, t) if axis == "x" else (t, h, l)
        mid = f"(({a}) + ({b})) / 2"
        out.extend([box(*size(long, 0.05, 0.05), spot(mid, 1.12), "metal", MID), box(*size(long, 0.04, 0.04), spot(mid, 0.12), "metal", NEAR), box(*size(long, 0.94, 0.006), spot(mid, 0.17), "veil_black", MID), box(0.06, 1.2, 0.06, spot(f"{a} + {long} * i / ({bays})", 0), "metal", NEAR, count=f"{bays} + 1", hide="bottom"), box(*size(long, 0.12, 0.03), spot(mid, 1.18), "pa", MID)])

    x0, x1, z0, z1 = "(0.06 - w / 2)", "(w / 2 - 0.06)", "(0.06 - d / 2)", "(d / 2 - 0.06)"
    side("x", x0, x1, z0, "round(w / 3)")
    for a, b, bays in ((x0, "gl_ - 0.9", "3"), ("gl_ + 0.9", "gr_ - 1.0", "round((gr_ - gl_ - 2) / 3)"), ("gr_ + 1.0", x1, "round((w / 2 - gr_ - 1) / 3)")):
        side("x", a, b, z1, bays)
    for x in (x0, x1):
        side("z", z0, z1, x, "round(d / 3)")
    out += [box(0.12, 1.35, 0.12, ["i == 0 ? gl_ - 0.9 : i == 1 ? gl_ + 0.9 : i == 2 ? gr_ - 1 : gr_ + 1", 0, z1], "pa", MID, count=4, round=0.01), ball(0.09, ["i == 0 ? gl_ - 0.9 : i == 1 ? gl_ + 0.9 : i == 2 ? gr_ - 1 : gr_ + 1", 1.42, z1], "sign_gold", NEAR, count=4)]
    for text, x, m, back in (("ENTER", "gr_", "enamel_cream", "enamel_green"), ("EXIT", "gl_", "enamel_cream", "enamel_red")):  # a board over each gate
        out += [cyl(0.05, 2.75, [f"{x} + {two_} * {1.0 if x == 'gr_' else 0.9}", 0, z1], "enamel_cream", MID, count=2), box(2.1, 0.52, 0.08, [x, 2.4, z1], back, ALL, round=0.02), box(2.0, 0.12, 0.03, [x, 2.94, z1], "bulbs_warm", MID, fit=True, when="lit"), *plain_name(text, 0.3, x, 2.51, f"{z1} + 0.05", m)]
    leaf = "(i < 2 ? 0.8 : 0.9)"
    out += [box(leaf, 0.05, 0.04, ["i == 0 ? gl_ - 0.42 : i == 1 ? gl_ + 0.42 : i == 2 ? gr_ - 0.47 : gr_ + 0.47", y, z1], "enamel_cream", MID, count=4, moves="doors") for y in (0.15, 1.05)] + [box(leaf, 0.7, 0.02, ["i == 0 ? gl_ - 0.42 : i == 1 ? gl_ + 0.42 : i == 2 ? gr_ - 0.47 : gr_ + 0.47", 0.27, z1], "pb", MID, count=4, moves="doors")]
    return on("fence", out)


far_of = " + ".join(f"sqrt({' + '.join(f'pow(abs({b} - ({a})), 2)' for a, b in zip(p['at'], q['at']) if a != b)})" for p, q in zip(line, line[1:]))


SUMS = dict(za="d / 2 - 5.4", zb="3.4 - d / 2", lead="loop ? 2.1 : 0", zo="zb - lead", r1="(za - zb) / 2", r2="(za - zo) / 6", zc="zo + 2 * r2", zd="zc + 2 * r2", yb="1", yh="2.2", x2="2 + r2 - w / 2", x4="x2", xs="x4 + 12", ls="max(11.7, 2.5 * cars + 2.2)", xl="xs + ls + 1.2", xr="w / 2 - 3.4 - r1", x3="xr + 1.5",
            ll_="xr - 7.2 - xl", xc_="xl + ll_ + 1.6", yc="min(h - 3.6, yb + ll_ / 1.5)", yt="yc - 1.8", hl="0.62 * yc", lr_=f"lead / hl / {REF}", rl_=f"{r4(ROLL)} * lr_", pt_="0 - atan2(rl_, sqrt(32400 - rl_ * rl_))", yv="yh - pi * r2 * tan(pt_)", xd="xr - 0.8", ld_="1.02 * (yt - yv)", fw=f"loop ? hl * {r4(FORWARD)} : 12", xq="x2 + 1.2 + fw", la_="xd - ld_ - xq - 1", ha_="min(0.46 * yc, 0.3 * la_)", lc_="x3 - x2 - 2.5", le_="x3 - 2.5 - x4", hb_="min(0.42 * yc, 0.08 * lc_)", yp="yb + 0.2", yr_="yp + 2.75", nl_="max(4, round(ll_ * 0.66 / 4.2) + 1)", nr_="round(ll_ / 1.7)", nf_="max(4, round(ll_ / 4.6))", nb_="round(ls / 1.5)", np_="max(3, round(ls / 4) + 1)", nh_="round((ls + 0.9) / 0.72)", gl_="xs - 11.6 * yp + 0.4", gr_="xs + ls + 3.2")

coaster = recipe("roller_coaster_track", "Looping roller coaster", M + "montanha-russa desmontável com volta completa: 77 x 31,5 m, 24,5 m de altura, volta de 14 m, subida por corrente, 77 km/h, trens de 5 a 7 carros de 4 lugares; bitola de 1,00 m, colunas a cada 4 a 8 m, rampa de 1:12", ["w", "yc + 3.6", "d"],
    [length("w", "Comprimento", "Length", 88, 84, 112, "x"), length("d", "Largura", "Width", 34, 32, 40, "z"), length("h", "Altura com as bandeiras", "Height with its flags", 25, 17, 34, "y"), switch("loop", "Volta completa (looping)", "Vertical loop", True), count("cars", "Carros do trem", "Cars in the train", 5, 3, 6), PAINT("rail", "Trilhos", "Rails", "enamel_yellow"), PAINT("beam", "Viga do trilho", "Track beam", "enamel_yellow"), PAINT("ring", "Anel da volta", "Loop girder", "enamel_blue", "loop"), PAINT("metal", "Colunas", "Columns", "enamel_cream"), PAINT("shell", "Carros", "Cars", "enamel_red"),
     stuff("seat", "Assentos", "Seats", "plastic_black", "paint plastic"), PAINT("guard", "Travas e portões", "Restraints and gates", "enamel_yellow"), PAINT("pa", "Painéis", "Panels", "enamel_red"), PAINT("pb", "Painéis, segunda cor", "Panels, second colour", "enamel_yellow"), switch("sign", "Letreiros", "Signs", True), switch("lit", "Lâmpadas", "Bulbs", True), switch("fence", "Grade em volta", "Fence round it", True)],
    [track(), supports(), ring_girder(), ring_legs(), loop_name(), lift(), station_(), yard(), train()],
    {**SUMS, **sums}, over=0.6, loose=True, clear=dict(front=3), moving=[dict(id="train", name=two("Trem", "Train"), kind="track", axis=[0, 0, 1], each="cars", at=[0, 0, 0], path=[p["at"] for p in line], start="1.35 + 2.5 * i", span=1.64, open="1", seconds="26 + 0.2 * w + yc", loop=True, fall=True),
        dict(id="bars", name=two("Travas", "Shoulder bars"), kind="hinge", axis=[0, 0, 1], each="2 * cars", at=[f"xs + 1.35 + 2.5 * floor(i / 2) + (i % 2 == 0 ? {ROWS[0]} : {ROWS[1]}) - 0.3", f"yb + {SIT + 0.62}", "za"], open=78, seconds=1.4, on="train", say=dict(pt=["Abrir travas", "Fechar travas"], en=["Open the bars", "Close the bars"])),
        dict(id="gates", name=two("Portões da plataforma", "Platform gates"), kind="hinge", axis=[0, 1, 0], each="cars", at=["xs + 1.35 + 2.5 * i - 0.83", 0, "za + 1.12"], open=-88, seconds=1), dict(id="doors", name=two("Portões da grade", "Fence gates"), kind="hinge", axis=[0, 1, 0], each=4, at=["i == 0 ? gl_ - 0.84 : i == 1 ? gl_ + 0.84 : i == 2 ? gr_ - 0.94 : gr_ + 0.94", 0, "d / 2 - 0.06"], open="i % 2 == 0 ? -92 : 92", seconds=1.2, when="fence")],
    lights=[dict(at=["xs + 2 + (ls - 4) * i / 2", "yr_ - 0.1", "za + 2.2"], count=3, lumens=2600, kelvin=3300, when="lit"), dict(at=["xs + ls / 2 + 4 * (i - 0.5)", "yr_ + 1.2", "za + 6"], count=2, lumens=1500, kelvin=2900, when="lit"), dict(at=[f"xq - hl * {r4((WIDE + BACK) / 2)}", "yv + hl * (0.35 + 0.75 * i)", "zb + 3"], count=2, lumens=5000, kelvin=2800, when="lit && loop")],
    anchors=[anchor("seat", "sit", [f"xs + 1.35 + 2.5 * floor(i / 4) + (floor(i / 2) % 2 == 0 ? {ROWS[0]} : {ROWS[1]})", f"yb + {SIT + 0.17}", "za + (i % 2 == 0 ? -0.29 : 0.29)"], 90, count="4 * cars"), anchor("platform", "stand", ["xs + ls / 2", "yp", "za + 2.4"], 180), anchor("way_in", "walk", ["xs + ls + 2.4", 0, "za + 2.94"], 270), anchor("operator", "hand", ["xs + ls - 1.4", "yp + 0.8", "za - 2.1"], 0)],
    facts=[fact("length", "Comprimento do trilho", "Track length", far_of, "m"), fact("height", "Altura do ponto mais alto", "Highest point", "yc", "m"), fact("loop_height", "Altura da volta", "Height of the loop", "hl", "m", when="loop"), fact("seats", "Lugares", "Seats", "4 * cars")])
if __name__ == "__main__":
    save(coaster)
