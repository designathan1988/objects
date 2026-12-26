"""city.rides, the compact looping coaster: a closed circuit folded in four lanes. Its rails, brackets, beam and train all follow one line, worked out here
point by point. Drawn after photographs of travelling loop coasters of the seventies. Usage: python tools/families/ride_roller_coaster.py"""
import json
import math
import re

from lib import *
from facade import S as LETTERS_
from parts import on

M = "Market sizes: "
PAINT = lambda id, pt, en, d, when=None: stuff(id, pt, en, d, "paint metal", when)
co, si = (lambda a: math.cos(math.radians(a))), (lambda a: math.sin(math.radians(a)))
S = {**LETTERS_, "N": (0.68, [[[0, 0], [0, 1]], [[0.05, 0.96], [0.63, 0.04]], [[0.68, 0], [0.68, 1]]]), "M": (0.86, [[[0, 0], [0, 1]], [[0.86, 0], [0.86, 1]], [[0.07, 0.93], [0.43, 0.24], [0.79, 0.93]]]), "X": (0.66, [[[0, 0], [0.66, 1]], [[0, 1], [0.66, 0]]])}
two_ = "(i % 2 == 0 ? -1 : 1)"  # the first copy of a pair, then the second
r4 = lambda x: f"{x:.4f}".rstrip("0").rstrip(".") if abs(x) > 5e-5 else "0"
swept = lambda outline, path, at, m, lv=NEAR, **k: part("tube", m, lv, at, points=outline, path=path, **k)  # an outline (side, up) led along a path
polygon = lambda r, sides, first=0: [[r4(r * co(first + q * 360 / sides)), r4(r * si(first + q * 360 / sides))] for q in range(sides)]
flat = lambda wide, thick: [[-wide / 2, -thick / 2], [wide / 2, -thick / 2], [wide / 2, thick / 2], [-wide / 2, thick / 2]]
rod = lambda r, path, at, m, lv=NEAR, **k: swept(flat(2 * r, 2 * r), path, at, m, lv, **k)
pipe = lambda r, path, at, m, lv=NEAR, sides=10, **k: swept(polygon(r, sides), path, at, m, lv, **k)
post = lambda r, h, at, m, lv=NEAR, sides=12, **k: prism(h, polygon(r, sides), [at[0], f"({at[1]}) + ({h}) / 2", at[2]], m, lv, turn=[-90, 0, 0], **k)  # an upright round bar in few triangles
wheel = lambda r, wide, at, m, lv=NEAR, corners=10, **k: prism(wide, polygon(r, corners, 180 / corners), at, m, lv, **k)


# ------------------------------------------------------------------ the loop, one unit high
TURNS, REF, WIDEST = 48, 0.15, 12


def loop_line(q=2.4, ramp=40, fine=40):
    """A wide curve at the foot, a tight one at the top. It leads to the right all the way, so that the way out passes beside the way in; carried
    round it the train leans a little to the left at its end, and the half turn that follows, climbing, brings it level again. Each point: x, y,
    how far it has led (0 to 1), its way in degrees, and for the lean the numbers that make side and height from lead over height."""
    curve = lambda a: 1 / q + (1 - 1 / q) * ((1 + math.cos(a)) / 2) ** 3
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
line, sums, kept = [], {}, {}  # each point: x, y, z as formulas, which way it goes, its pitch and roll; the sums they share; the names those have


def named(letter, text):
    """A sum kept once under a short name, however many points use it."""
    if text not in kept:
        kept[text] = f"{letter}{len(kept)}"
        sums[kept[text]] = text
    return kept[text]


def point(x, y, z, heading=0, pitch=None, roll=None, plain=False):
    """One point. `heading`: 0 goes to +x, 90 to -z; `pitch` and `roll` (its right side up) are formulas in degrees; `plain`: it lies on a straight and
    only carries a bracket."""
    line.append(dict(at=[x, y, z], heading=heading, pitch=pitch, roll=roll, plain=plain))
    return len(line) - 1


def slope(x0, long, y0, rise, a, b, ts, z, way=1):
    """Points on a slope along x (way 1 or -1), up or down."""
    for t in ts:
        far, steep = ease(t, a, b)
        straight = a + 1e-6 < t < 1 - b - 1e-6
        name = named("p", f"atan2({rise} * {r4(steep)}, {long})" if rise.isalpha() else f"atan2(({rise}) * {r4(steep)}, {long})") if steep > 1e-9 else None
        point(f"{x0} + {long} * {r4(way * t)}", f"{y0} + {rise} * {r4(far)}" if rise.isalpha() else f"{y0} + ({rise}) * {r4(far)}", z, heading=0 if way > 0 else 180, pitch=name, plain=straight)


def bend_of(first, left, cx, cz, r, steps, y0="yv", y1=None, roll=None):
    """Half a turn from the heading `first`, to the left or to the right, level or at an even slope."""
    for q in range(1, steps + 1):
        h = first + (1 if left else -1) * 180 * q / steps
        way = 1 if left else -1
        more = dict(pitch="pt_", roll=f"{roll} * {r4(1 - q / steps)}") if roll else {}
        point(f"{cx} + {r} * {r4(way * si(h))}", f"{y0} + ({y1} - {y0}) * {r4(q / steps)}" if y1 else y0, f"{cz} + {r} * {r4(way * co(h))}", heading=h, **more)


def hills(x0, long, y0, highs, z, way, steps, bit):
    """Camelbacks one after the other; `bit`: the sum that is one step along."""
    n = len(highs)
    for q in range(1, n * steps + 1):
        k, t = min((q - 1) // steps, n - 1), q / steps
        t -= k
        bend = 180 * math.radians(1) * si(360 * t)
        name = named("p", f"atan2({highs[k][1]} * {r4(highs[k][0] * abs(bend) * n)}, {long})") if abs(bend) > 1e-9 else None
        name = f"0 - {name}" if name and bend < 0 else name
        point(f"{x0} {'+' if way > 0 else '-'} {bit} * {q}", f"{y0} + {highs[k][1]} * {r4(highs[k][0] * (0.5 - 0.5 * co(360 * t)))}", z, heading=0 if way > 0 else 180, pitch=name)


steps_of = lambda a, b, n, m, mid: [a * q / n for q in range(1, n)] + [a + (1 - a - b) * q / mid for q in range(mid + 1)] + [1 - b + b * q / m for q in range(1, m + 1)]
LIFT, DIP, DROP, TURN, STEP = (0.14, 0.16), (0.4, 0.4), (0.3, 0.36), 14, 22
at = {}  # where each stretch begins and ends


def level(x0, x1, y, z, many, heading=0, roll=None):
    """Points along a level straight, its first one among them, its last one not."""
    first = len(line)
    for q in range(many):
        point(f"{x0} + ({x1} - ({x0})) * {r4(q / many)}" if q else x0, y, z, heading=heading, roll=roll, plain=q > 0)
    return first


at["station"] = level("xs", "xl", "yb", "za", 9)
at["foot"] = point("xl", "yb", "za")
slope("xl", "ll_", "yb", "up", *LIFT, steps_of(*LIFT, 4, 6, 13), "za")
at["crest"] = len(line) - 1
point("xc_", "yc", "za")
slope("xc_", "5", "yc", "yt - yc", *DIP, [q / 6 for q in range(1, 7)], "za")
at["turn1"] = point("xr", "yt", "za")
bend_of(0, True, "xr", "zm", "r1", 26, "yt")
at["drop"] = point("xd", "yt", "zb", heading=180)
slope("xd", "ld_", "yt", "dn", *DROP, steps_of(*DROP, 5, 7, 6), "zb", -1)
at["low"] = len(line) - 1
hills("xf_", "la_", "yv", [(1, "ha_")], "zb", -1, 28, "da")
at["loop"] = point("xq", "yv", "zb", heading=180)
for q, p in enumerate(LOOP[1:], 1):
    u = q / TURNS
    if q == TURNS:
        point("xq - fw", "yv", "zo", heading=180, roll="rl_")
        break
    point(named("x", f"xq - (loop ? hl * {r4(p['x'])} : fw * {r4(u)})"), named("y", f"yv + (loop ? hl * {r4(p['y'])} : fw * {r4(0.13 - 0.13 * co(360 * u))})"), named("z", f"zb - lead * {r4(p['led'])}"), heading=180)
at["out"] = len(line) - 1
at["turn2"] = point("x2", "yv", "zo", heading=180, roll="rl_")
bend_of(180, True, "x2", "ze", "r2", TURN, "yv", "yh", "rl_")
at["lane3"] = point("x2 + 1.5", "yh", "zc")
hills("xg", "lc_", "yh", [(q, "hb_") for q in (1, 0.86, 0.72)], "zc", 1, STEP, "dc")
at["turn3"] = point("x3", "yh", "zc")
bend_of(360, False, "x3", "zf", "r2", TURN, "yh")
at["lane4"] = point("x3 - 1.5", "yh", "zd", heading=180)
hills("xh", "le_", "yh", [(q, "hb_") for q in (0.62, 0.54, 0.46)], "zd", -1, STEP, "de")
at["turn4"] = point("x4", "yh", "zd", heading=180)
bend_of(180, True, "x4", "zg", "r2", TURN, "yh")
at["brakes"] = len(line) - 1
for q in range(1, 6):
    point(f"x4 + {r4(7 * q / 6)}", "yh", "za", plain=True)
at["down"] = point("x4 + 7", "yh", "za")
slope("x4 + 7", "5", "yh", "yb - yh", 0.45, 0.45, [q / 6 for q in range(1, 6)], "za")
line.append(line[0])
END = len(line) - 1


def add(text, *more):
    """A formula and what is added to it: plain numbers together, then (number, factor) pairs."""
    plain = sum(q for q in more if not isinstance(q, tuple))
    out = [text] + ([r4(plain)] if abs(plain) > 5e-5 else []) + [r4(a) if f == "1" else f"{r4(a)} * {f}" for a, f in (q for q in more if isinstance(q, tuple)) if abs(a) > 5e-5]
    return " + ".join(out).replace("+ -", "- ")


def beside(k, out=0, up=0):
    """A point of the line moved to its right and along its height, as formulas."""
    p = line[k]
    (x, y, z), c, s = p["at"], co(p["heading"]), si(p["heading"])
    if at["loop"] < k < at["out"]:
        q = LOOP[k - at["loop"]]
        flat_, more = zip(*[(out * q["side"][w][0] + up * q["up"][w][0], out * q["side"][w][1] + up * q["up"][w][1]) for w in range(3)])
        return [add(x, -flat_[0], (-more[0], "lr_")), add(y, flat_[1], (more[1], "lr_")), add(z, -flat_[2], (-more[2], "lr_"))]
    cp, sp = (f"cos({p['pitch']})", f"sin({p['pitch']})") if p["pitch"] else ("1", None)
    if p["roll"]:
        cr, sr = named("c", f"cos({p['roll']})"), named("s", f"sin({p['roll']})")
        return [add(x, (out * s, cr), (up * -s, sr)), add(y, (out, sr), (up, cr)), add(z, (out * c, cr), (up * -c, sr))]
    slope_ = [(-up * c, sp)] if sp else []
    return [add(x, out * s, *slope_), add(y, *([(up, cp)] if sp else [up])), add(z, out * c)]


# ------------------------------------------------------------------ track: all of it is led along the one line, each piece beside it as its outline says
FEW = sorted({0, END, *range(0, END, 2), *at.values()})
FEWER = sorted({0, END, *range(at["foot"], at["crest"] + 1, 5), at["crest"], *(k for q, k in enumerate(range(at["turn1"], END)) if q % 4 == 0 and k not in range(at["brakes"] - 1, END)), *(at[k] for k in ("turn1", "low", "loop", "out", "lane3", "lane4", "brakes", "down"))})
way_ = lambda ks: [line[k]["at"] for k in ks if not line[k]["plain"]]
aside = lambda outline, out, up=0: [[r4(float(a) + out), r4(float(b) + up)] for a, b in outline]


REACH = 1.5  # how far the half turns three and four go on straight past their end
BENDS = dict(way=two_ + " * -1", cx="i % 2 == 0 ? x3 : x4", cz="i % 2 == 0 ? zf : zg")  # the two half turns are one drawn twice, the other way round
WAVES = dict(h="floor(i / 3)", way="h == 0 ? 1 : -1", x="h == 0 ? xg + dc * %d * (i %% 3) : xh - de * %d * (i %% 3)" % (STEP, STEP), dx="h == 0 ? dc : 0 - de", ak="hb_ * (h == 0 ? 1 - 0.14 * (i % 3) : 0.62 - 0.08 * (i % 3))", z="h == 0 ? zc : zd")  # and the six low hills one hill six times


def bends():
    """One of the two half turns: its points, and its brackets as (left rail, beam, right rail)."""
    spot = lambda t, out: [f"cx + way * (r2 {'+' if out >= 0 else '-'} {abs(out)}) * {r4(si(t))}" if out else f"cx + way * r2 * {r4(si(t))}", "yh", f"cz - (r2 {'+' if out >= 0 else '-'} {abs(out)}) * {r4(co(t))}" if out else f"cz - r2 * {r4(co(t))}"]
    turns = [180 * q / TURN for q in range(TURN + 1)]
    path = [["cx - way", "yh", "cz - r2"], *[spot(t, 0) for t in turns], [f"cx - way * {REACH}", "yh", "cz + r2"]]
    return path, [[spot(t, -GAUGE), [*spot(t, 0)[:1], f"yh - {BEAM - 0.14}", spot(t, 0)[2]], spot(t, GAUGE)] for t in turns]


def waves():
    """One of the low hills, the same way."""
    path, across = [], []
    for q in range(STEP + 1):
        t = 360 * q / STEP
        x, y, steep = f"x + dx * {q}", f"yh + ak * {r4(0.5 - 0.5 * co(t))}", f"atan2(ak * {r4(math.pi * si(t))}, dx * {STEP} * way) * way"
        path.append([x, y, "z"])
        across.append([[x, y, f"z - {GAUGE}"], [f"{x} + {BEAM - 0.14} * sin({steep})", f"{y} - {BEAM - 0.14} * cos({steep})", "z"] if abs(si(t)) > 1e-9 else [x, f"{y} - {BEAM - 0.14}", "z"], [x, y, f"z + {GAUGE}"]])
    return path, across[:-1]


def ties():
    """The brackets, one at each point: a bar bent down from rail to rail over the beam, then along inside the rail to the next one."""
    hump = lambda k, out, up: (lambda t: [add(line[k]["at"][0], up * si(t)), add(line[k]["at"][1], up * co(t)), add(line[k]["at"][2], -out)])(math.degrees(math.atan(math.pi * 0.26 * si(360 * (k - at["loop"]) / TURNS))))
    laced = lambda across: [p for q, three in enumerate(across) for p in (three if q % 2 == 0 else three[::-1])]
    bracket = lambda path, **kw: swept(polygon(0.062, 3, 90), path, [0, 0, 0], "beam", NEAR, **kw)
    out = [bracket(laced(bends()[1]), count=2, let=BENDS), bracket(laced(waves()[1]), count=6, let=WAVES)]
    for ks, place, when, lv in ((range(0, at["loop"] + 1), beside, None, MID), (range(at["loop"], at["out"] + 1), beside, "loop", MID), (range(at["loop"], at["out"] + 1), hump, "loop == 0", MID), (range(at["out"], at["lane3"] + 1), beside, None, NEAR), (range(at["brakes"] + 1, END), beside, None, NEAR), (range(at["out"], END), beside, None, [1, 1])):
        kw = dict(when=when) if when else {}
        if lv != [1, 1]:
            out.append(bracket(laced([[place(k, -GAUGE, 0), place(k, 0, 0.14 - BEAM), place(k, GAUGE, 0)] for k in ks]), **kw))
        if lv != NEAR:
            out.append(swept(polygon(0.065, 3, 90), [place(k, a, b) for k in ks if k % 6 == 0 for a, b in ((0, -BEAM), (-GAUGE, 0), (GAUGE, 0))], [0, 0, 0], "beam", [1, 1], **kw))
    return out


def track():
    last = [f"x4 + {REACH}", "yh", "za"]
    pieces = ((way_(range(at["lane3"] + 1)), 1, None), (bends()[0], 2, BENDS), (waves()[0], 6, WAVES), ([last, *way_(range(at["down"], END + 1))], 1, None))
    medium, thick = way_(FEW), [[-0.2, -0.71], [0.2, -0.71], [0.2, -0.35], [-0.2, -0.35]]
    rails = lambda r, n, path, lv, many=1, let=None: swept([[f"g - 0.5 + {a}", b] for a, b in polygon(r, n, 90)], path, [0, 0, 0], "rail", lv, count=2 * many, let={**{k: re.sub(r"\bi\b", "j", v) for k, v in (let or {}).items()}, "g": f"floor(i / {many})"} if many == 1 else dict([("j", f"i % {many}"), ("g", f"floor(i / {many})"), *((k, re.sub(r"\bi\b", "j", v)) for k, v in let.items())]))
    return [*[q for path, many, let in pieces for q in (rails(RAIL, 9, path, NEAR, many, let), swept(thick, path, [0, 0, 0], "beam", NEAR, count=many, let=let))],
            rails(RAIL * 1.1, 3, medium, [1, 1]), swept(thick, medium, [0, 0, 0], "beam", [1, 1]), swept(aside(flat(1.1, 0.4), 0, -0.3), way_(FEWER), [0, 0, 0], "beam", FAR), ties()]


# ------------------------------------------------------------------ what carries it
def bents(many, x, y, z, h, kind="both", steep="0", push=None, **more):
    """Columns under the beam where the rails are at height y, all in formulas of k: a post on its plate while they are low; higher up two slim legs that
    open downwards, bolted together of lengths, with ties. h: which way the track goes; steep: how it climbs there; push: how far a rolled beam moves its foot aside."""
    level_, away = steep == "0", h in (0, 180)  # `away`: the track runs along x, so the legs spread along z alone
    own = dict(more) if away else dict(**more, hk=h)
    if not level_:
        own["pk"] = steep
    drop = f"{FOOT + 0.05}"
    own.update(xk=x if level_ else f"({x}) {'-' if h == 180 else '+'} {drop} * sin(pk)" if away else f"({x}) + {drop} * sin(pk) * cos(hk)", zk=z, tk=f"({y}) - {drop}" if level_ else f"({y}) - {drop} * cos(pk)")
    if push:
        own["xk"], own["zk"] = f"({x}) + ({push}) * sin(hk)", f"({z}) + ({push}) * cos(hk)"

    def leg(way, t, r=0):
        out_ = "ok" if t == 0 else "0.2" if t == 1 else f"(0.2 + (ok - 0.2) * {r4(1 - t)})"
        sign_ = "+" if way > 0 else "-"
        return ["xk" if away else f"xk {sign_} {out_} * sin(hk)", (f"tk * {t} + {r}" if r else f"tk * {t}" if t != 1 else "tk") if t else "0.25", f"zk {sign_} {out_}" if away else f"zk {sign_} {out_} * cos(hk)"]

    def kw(when, k="i", n=1):
        let = {"k": k, **own}
        if when == "high" or when.startswith("tk"):
            let.update(rk="0.11 + 0.0035 * tk", ok="0.4 + 0.105 * tk")
        test = {"low": "tk <= 3.2", "high": "tk > 3.2"}.get(when, when)
        return dict(count=many if n == 1 else f"({many}) * {n}", let=let, **({} if when == "all" or (kind != "both" and when == kind) else {"when": test}))

    yaw = None if away else [0, "hk", 0]
    out = [box(0.62, 0.07, 0.5, ["xk", "tk - 0.02", "zk"], "metal", NEAR, turn=yaw if level_ else [0, 0, "0 - pk" if h == 180 else "pk"] if away else [0, "hk", "pk * cos(hk)"], **kw("all"))]
    if kind != "high":
        out += [prism("tk - 0.2", polygon(0.13, 6), ["xk", "0.2 + (tk - 0.2) / 2", "zk"], "metal", MID, turn=[-90, 0, 0], **kw("low")), box(0.8, 0.25, 0.8, ["xk", 0, "zk"], "concrete_fair", MID, turn=yaw, hide="bottom", **kw("low"))]
    if kind != "low":
        frame = [leg(-1, 0), leg(-1, 1), leg(1, 1), leg(1, 0)]
        out += [tube("rk", frame, [0, 0, 0], "metal", MID, **kw("high")), box(0.95, 0.25, 0.95, ["xk", 0, f"zk + {two_} * ok"] if away else [f"xk + {two_} * ok * sin(hk)", 0, f"zk + {two_} * ok * cos(hk)"], "concrete_fair", MID, turn=yaw, hide="bottom", **kw("high", "floor(i / 2)", 2)),
                *[tube("rk + 0.06", [leg(way, 0.5), leg(way, 0.5, 0.1)], [0, 0, 0], "metal", NEAR, **kw("tk > 8")) for way in (-1, 1)], *[bar(0.06, [leg(-1, t), leg(1, t)], [0, 0, 0], "metal", NEAR, **kw(when)) for t, when in ((0.36, "tk > 4.5"), (0.7, "tk > 11"))]]
    return out + [box("tk > 6 ? 0.5 : 0.28", "tk", 0.24, ["xk", 0, "zk"], "metal", FAR, turn=yaw, hide="top bottom", **kw("tk > 1.7"))]


def supports():
    """Under every stretch, closer where it is high. No leg stands in the way of a train."""
    lift_y = f"yb + (yc - yb) * {r4(ease(0.5, *LIFT)[1])} * (u - {LIFT[0] / 2})"
    drop_y = f"yt - (yt - yv) * {r4(ease(0.5, *DROP)[1])} * (u - {DROP[0] / 2})"
    around = lambda many, cx, cz, r, first, way, y, kind="low", **k: bents(many, f"{cx} + {way} * {r} * sin(hk)", y, f"{cz} + {way} * {r} * cos(hk)", f"{first} + {way} * 180 * (k + 0.5) / {many}", kind, **k)
    wave = lambda x0, long, n, high, foot, z, way, per: bents(n * per + 1, f"{x0} + {way} * {long} * k / {n * per}", f"{foot} + ak * (0.5 - 0.5 * cos(uk))", z, 0 if way > 0 else 180, ak=high, uk=f"360 * k / {per}", steep=f"atan2(ak * {r4(3.1416 * n)} * sin(uk), {long})")
    pick = lambda *q: "".join(f"k == {n} ? {a} : " for n, a in enumerate(q[:-1])) + q[-1]
    return [bents("nl_", "xl + ll_ * u", lift_y, "za", 0, "high", steep=f"atan2((yc - yb) * {r4(ease(0.5, *LIFT)[1])}, ll_)", u="0.16 + 0.66 * k / (nl_ - 1)"),
            bents("nd_", "xd - ld_ * u", drop_y, "zb", 180, steep=f"atan2((yv - yt) * {r4(ease(0.5, *DROP)[1])}, ld_)", u="0.31 + 0.33 * k / (nd_ - 1)"),
            bents(5, pick("xl + ll_ * 0.05", "xc_ - 1.4", "xc_ + 4.2", "xd - ld_ * 0.86", "x2 + 0.5"), pick("yb + 0.05", "yc", "yt + 0.02", f"yt + (yv - yt) * {r4(ease(0.86, *DROP)[0])}", "yv"), pick("za", "za", "za", "zb", "zo"), "k < 3 ? 0 : 180", steep=pick("0", "0", "0", f"atan2((yv - yt) * {r4(ease(0.86, *DROP)[1])}, ld_)", "0"), push="k == 4 ? 0 - 0.74 * sin(rl_) : 0"),
            bents(3, "x4 + 0.8 + 4.3 * k", "k == 2 ? (yh + yb) / 2 + 0.05 : yh", "za", 0, "low"), around(5, "xr", "zm", "r1", 0, 1, "yt", "high"), wave("xf_", "la_", 1, "ha_", "yv", "zb", -1, 6),
            around(3, "x2", "ze", "r2", 180, 1, "yv + (yh - yv) * (k + 0.5) / 3", push="0.74 * sin(rl_ * (1 - (k + 0.5) / 3))"), around(3, "x3", "zf", "r2", 360, -1, "yh"), around(3, "x4", "zg", "r2", 180, 1, "yh"),
            wave("xg", "lc_", 3, "hb_ * (1 - 0.14 * min(floor(k / 3), 2))", "yh", "zc", 1, 3), wave("xh", "le_", 3, "hb_ * (0.62 - 0.08 * min(floor(k / 3), 2))", "yh", "zd", -1, 3),
            box(0.3, "yb - 0.7", 0.5, ["xs + 0.4 + (ls + 0.4) * i / 4", 0, "za"], "concrete_fair", MID, count=5, hide="top bottom")]


# ------------------------------------------------------------------ the loop's girder, its legs, its name
def ring_girder():
    ks, few = range(at["loop"], at["out"] + 1), range(at["loop"], at["out"] + 1, 2)
    out = []
    face = flank(0.462, "y")
    for lv, some in ((NEAR, ks), ([1, 1], few)):
        whole_, near_ = way_(some), lv == NEAR
        out.append(swept([[-0.4, -0.96], [0.4, -0.96], [0.4, -0.34], [-0.4, -0.34]] if near_ else [[-0.45, -1.06], [0.45, -1.06], [0.45, -0.32], [-0.45, -0.32]], whole_, [0, 0, 0], "ring", lv))
        if near_:  # the raised rims
            out.append(swept([[f"i * 0.85 - {a}", b] for a, b in ((0.45, -1.06), (0.4, -1.06), (0.4, -0.3), (0.45, -0.3))], whole_, [0, 0, 0], "ring", lv, count=2))
        out.append(swept(face if lv == NEAR else face[1:], whole_, [0, 0, 0], "bulbs_warm", lv, fit=True, when="lit", count=4, let=dict(s=two_, y="i < 2 ? -0.99 : -0.37")))
        if near_:
            out.append(swept(lit([0.36, -0.975], [-0.36, -0.975]), whole_, [0, 0, 0], "bulbs_warm", lv, fit=True, when="lit"))
    out.append(swept(aside(flat(0.95, 0.75), 0, -0.68), way_(few[::2]), [0, 0, 0], "ring", FAR))
    for k in range(at["loop"] + 1, at["out"] - 2, 2):  # a pattern of diamonds between the two rows of lamps
        q = k - at["loop"]
        aim = LOOP[q + 1]["aim"]
        x, y, z = beside(k + 1, 0, -0.68)
        out.append(prism(0.02, [["0 - hl * 0.045", 0], [0, -0.21], ["hl * 0.045", 0], [0, 0.21]], [x, y, f"{z} + {two_} * 0.457"], "pb" if q % 4 == 1 else "pa", NEAR, count=2, turn=[0, f"{r4(LOOP[q]['slant'])} * lr_", r4(-aim)]))
    for k in (WIDEST - 5, WIDEST + 5, TURNS - WIDEST - 5, TURNS - WIDEST + 5, TURNS // 2):  # collars where the ring is bolted together
        p, spot = LOOP[k], beside(at["loop"] + k, 0, -0.71)
        out.append(prism(0.3, [["(-0.5) * c_ - 0.36 * s_", "0 - 0.36 * c_ + 0.5 * s_"], ["0.5 * c_ - 0.36 * s_", "0 - 0.36 * c_ - 0.5 * s_"], ["0.5 * c_ + 0.36 * s_", "0.36 * c_ - 0.5 * s_"], ["(-0.5) * c_ + 0.36 * s_", "0.36 * c_ + 0.5 * s_"]], spot, "ring", MID, let=dict(c_=f"cos({r4(p['roll'])} * lr_)", s_=f"sin({r4(p['roll'])} * lr_)"), turn=[0, f"270 - {r4(p['slant'])} * lr_", r4(-p["aim"])], round=0.02))
    return on("loop", out)


def ring_legs():
    """At its widest points the girder goes on straight down to a long plinth; a web and a strut tie it to the ring."""
    out = []
    for k in (WIDEST, TURNS - WIDEST):
        sums.update(zip((f"lx{k}", f"ly{k}", f"lz{k}"), beside(at["loop"] + k, 0, -0.68)))
    leg = dict(q="floor(i / 2)", xq_=f"q == 0 ? lx{WIDEST} : lx{TURNS - WIDEST}", yq=f"q == 0 ? ly{WIDEST} : ly{TURNS - WIDEST}", zq=f"q == 0 ? lz{WIDEST} : lz{TURNS - WIDEST}")
    one, pair = dict(count=2, let={**leg, "q": "i"}), dict(count=4, let=leg)
    out += [box(0.56, "yq - 0.55", 0.64, ["xq_", 0.55, "zq"], "ring", ALL, hide="bottom", **one), box(0.78, "yq - 0.6", 0.05, ["xq_", 0.6, f"zq + {two_} * 0.345"], "ring", MID, **pair), *[box(0.12, "yq - 0.75", 0.02, [f"xq_ + {side} * 0.31", 0.7, f"zq + {two_} * 0.377"], "bulbs_warm", MID, fit=True, when="lit", **pair) for side in (-1, 1)], box(0.02, "yq - 0.75", 0.6, ["xq_ + (q == 0 ? -0.285 : 0.285)", 0.7, "zq"], "bulbs_warm", MID, fit=True, when="lit", **one),
            prism(0.02, [[0, -0.3], [0.2, 0], [0, 0.3], [-0.2, 0]], ["xq_", "1.4 + (yq - 2) * (floor(i / 2) % 4) / 3", f"zq + {two_} * 0.375"], ["pb", "pa"], NEAR, count=16, let={**leg, "q": "floor(i / 8)"}, pick="floor(i / 2)"), box(1.3, 0.12, 1.3, ["xq_", 0.5, "zq"], "ring", MID, round=0.015, **one)]
    for k, way in ((WIDEST, -1), (TURNS - WIDEST, 1)):  # the first leg stands ahead, towards -x
        xl, yl, zl = f"lx{k}", f"ly{k}", f"lz{k}"
        ring_ = [beside(at["loop"] + (k - q if k == WIDEST else k + q), 0, -0.62) for q in (1, 2, 3, 4)]  # along the ring, going down
        inner = xl
        web = [[inner, ring_[3][1]], [ring_[3][0], ring_[3][1]], [ring_[2][0], ring_[2][1]], [ring_[1][0], ring_[1][1]], [ring_[0][0], ring_[0][1]], [inner, ring_[0][1]]]
        out.append(prism(0.5, web if way < 0 else web[::-1], [0, 0, zl], "ring", MID))
        low = beside(at["loop"] + (k - 6 if k == WIDEST else k + 6), 0, -0.8)
        out.append(box(f"abs({low[0]} - {xl})", 0.4, 0.5, [f"({low[0]} + {xl}) / 2", f"{low[1]} - 0.2", zl], "ring", MID, hide="left right"))
    out += [box("lx36 - lx12 + 2.6", 0.5, "lead + 2.4", ["(lx12 + lx36) / 2", 0, "zb - lead / 2"], "panel_scroll_red", ALL, fit=True, hide="bottom"), box("lx36 - lx12 + 2.8", 0.06, "lead + 2.6", ["(lx12 + lx36) / 2", 0.47, "zb - lead / 2"], "concrete_fair", MID)]
    for k in (0, 3, 6, TURNS - 6, TURNS - 3, TURNS):  # stools from the plinth to the foot of the ring
        x, y, z = beside(at["loop"] + k, 0, -0.9)
        out.append(box(0.4, f"{y} - 0.5", 0.6, [x, 0.5, z], "ring", MID, hide="top bottom"))
    return on("loop", out)


def lit(a, b, deep=0.06):
    """The outline (anticlockwise) of a strip of lamps whose lit face runs from a to b, a multiple of 12 cm. It begins on a bulb and is a multiple of
    12 cm round, so that no bulb is cut in two."""
    wide = math.dist(a, b)
    x, y = (b[0] - a[0]) / wide, (b[1] - a[1]) / wide
    first = (0.5 if round(wide / 0.12) % 2 else 0.5 - 0.06 / wide) * wide
    return [[round(q, 4) for q in p] for p in ([a[0] + x * first, a[1] + y * first], b, [b[0] - y * deep, b[1] + x * deep], [a[0] - y * deep, a[1] + x * deep], a)]


def flank(far, up, s="s"):
    """The same for one row that looks aside, on the side s (-1 or 1) of a beam: `far` out, `up` high."""
    y = lambda d: f"{up} {'+' if d > 0 else '-'} {s} * {abs(d)}" if d else up
    return [[f"{s} * {far}", y(0)], [f"{s} * {far}", y(0.06)], [f"{s} * ({far} - 0.06)", y(0.06)], [f"{s} * ({far} - 0.06)", y(-0.06)], [f"{s} * {far}", y(-0.06)]]


def facing(stroke, wide, thick, front, lamps=False):
    """The outline of a flat bar for a stroke that looks to +z. The side it starts from hangs on the way the stroke sets out."""
    (a0, b0), (a1, b1) = stroke[0], stroke[1]
    w = wide / 2
    if abs(b1 - b0) > 0.95 * math.hypot(a1 - a0, b1 - b0):  # it sets out straight up or down: the height of the outline looks to the front
        a, b = [w, front], [-w, front]
    else:
        way = 1 if a1 > a0 else -1
        a, b = [way * front, -way * w], [way * front, way * w]
    return lit(a, b) if lamps else lit(a, b, thick)[1:]


def lamps_name(text, cap, x, y, z, plate, m, lv=MID, wide=0.24):
    """A name in capitals made of lamps, each stroke a bar with its rows of bulbs, on a plate a little wider (or on a board, without). `cap` is a formula."""
    out, along = [], -(sum(S[c][0] for c in text) + 0.34 * (len(text) - 1)) / 2
    for c in text:
        for q, stroke in enumerate(S[c][1]):
            if stroke[0] != stroke[-1]:  # an open stroke goes on by half its own width, so that all feet stand on one line
                on_ = lambda p, q: [p[k] + (p[k] - q[k]) / math.dist(p, q) * 0.055 for k in (0, 1)]
                stroke = [on_(stroke[0], stroke[1]), *stroke[1:-1], on_(stroke[-1], stroke[-2])]
            path = [[f"{cap} * {r4(along + a)}", f"{cap} * {r4(b)}", 0] for a, b in stroke]
            out.append(swept(facing(stroke, wide, 0.06, 0.09 + 0.006 * q, lamps=True), path, [x, y, z], m, lv, fit=True))
            if plate:
                out.append(swept(facing(stroke, wide + 0.14, 0.1, 0.06 + 0.006 * q), path, [x, y, z], plate, lv))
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
    cap = "cb"
    out = lamps_name("COMET", cap, mid, f"{top} + 0.45", "(zb - lead / 2 + 0.16)", "pa", "bulbs_warm")
    for k in range(TURNS // 2 - 6, TURNS // 2 + 7, 2):
        x, y, z = beside(at["loop"] + k, 0, -1.0)
        out.append(bar(0.035, [[x, y, "zb - lead / 2"], [x, f"{top} + 0.3 + {cap}", "zb - lead / 2"]], [0, 0, 0], "metal", MID))
        if k % 4 == 0:
            out.append(rod(0.025, [[x, y, "zb - lead / 2"], [x, f"{top} + 0.3 + {cap}", "zb - lead / 2 - 0.03"], [x, y, "zb - lead / 2 - 0.4"]], [0, 0, 0], "metal", NEAR))
    out += [bar(0.03, [[f"{mid} - {cap} * 2.75", f"{top} + 0.32 + {cap} * {q}", "zb - lead / 2"], [f"{mid} + {cap} * 2.75", f"{top} + 0.32 + {cap} * {q}", "zb - lead / 2"]], [0, 0, 0], "metal", MID) for q in (0, 0.55, 1.1)]
    out.append(box(f"{cap} * 4.9", cap, 0.1, [mid, f"{top} + 0.45", "zb - lead / 2"], "pa", FAR))
    return on("loop && sign", out)


# ------------------------------------------------------------------ the lift: chain, walkway, white band, pennants
def lift():
    ks = range(at["foot"], at["crest"] + 2)
    climb = way_(ks)
    t0, t1 = LIFT[0], 1 - LIFT[1]
    y_at = lambda u: f"(yb + (yc - yb) * {r4(ease(0.5, *LIFT)[1])} * ({u} - {LIFT[0] / 2}))"
    out = [swept(aside(flat(0.26, 0.08), 0, -0.2), climb, [0, 0, 0], "graphite", NEAR), swept(aside(flat(0.06, 0.06), 0, -0.13), climb, [0, 0, 0], "steel_brushed", NEAR), swept(flat(0.62, 0.05), climb, [0, -0.1, 1.12], "steel_tread", ALL),
           pipe(0.024, climb, [0, "0.45 + 0.55 * i", 1.42], "enamel_cream", NEAR, 6, count=2), rod(0.024, climb, [0, 1.0, 1.42], "enamel_cream", [1, 1]), swept(flat(0.025, 0.3), climb, [0, 0.7, 1.42], "enamel_cream", NEAR), swept(flat(0.012, 0.16), climb, [0, 0.7, 1.435], "pa", NEAR), swept(flat(0.03, 0.3), climb[::2] + climb[-1:] if len(climb) % 2 == 0 else climb[::2], [0, 0.7, 1.42], "pa", [1, 1]),
           swept(flank(0.215, f"{-BEAM}"), climb, [0, 0, 0], "bulbs_warm", NEAR, fit=True, when="lit", count=2, let=dict(s=two_)),
           bar(0.022, [["x_", "y_ - 0.12", "za + 1.42"], ["x_", "y_ + 1.0", "za + 1.42"]], [0, 0, 0], "enamel_cream", NEAR, count="nr_ + 1", let=dict(u_=f"{t0} + {r4(t1 - t0)} * i / nr_", x_="xl + ll_ * u_", y_=y_at("u_"))), rod(0.04, [["x_", "y_ - 0.17", "za + 1.42"], ["x_", "y_ - 0.17", "za + 0.68"], ["x_", "y_ - 0.62", "za + 0.18"]], [0, 0, 0], "beam", NEAR, count="ceil(nr_ / 2) + 1", let=dict(u_=f"{t0} + {r4(t1 - t0)} * i / (n - 1)", x_="xl + ll_ * u_", y_=y_at("u_")))]
    flag = dict(k="floor(i / 1)", u_="(k + 0.4) / nf_", x_="k < nf_ ? xl + ll_ * u_ : xc_ + 0.3", y_=f"k < nf_ ? {y_at('clamp(u_, 0.1, 0.9)')} : yc")
    out += [post(0.032, 3.3, ["x_", "y_ - 0.15", "za + 1.5"], "enamel_cream", MID, 6, count="nf_ + 1", let=flag),
            sheet(0.012, [[0.03, "3.05 + y_", 0], [0.03, "2.35 + y_", 0], [0.62, "2.5 + y_", 0.1], [0.62, "2.9 + y_", 0.1]], ["x_", 0, "za + 1.5"], ["pa", "pb"], MID, count="nf_ + 1", let=flag, pick="i"), prism(0.012, [[0, -0.2], [0.55, 0], [0, 0.2]], ["x_ + 0.62", "y_ + 2.7", "za + 1.6"], ["pa", "pb"], MID, count="nf_ + 1", let=flag, pick="i", turn=[0, 12, 0])]
    # the drive at the crest, on its stage, with its wheel, its motor and a guard
    out += [box(2.6, 0.06, 1.5, ["xc_ + 0.5", "yc - 0.85", "za - 1.8"], "steel_tread", MID), box(0.1, 0.12, 2.6, ["xc_ - 0.5 + 1.2 * i", "yc - 0.98", "za - 1.2"], "metal", MID, count=2), wheel(0.36, 0.08, ["xc_ + 0.2", "yc - 0.52", "za"], "graphite", NEAR, 18), prism(1.3, polygon(0.05, 8), ["xc_ + 0.2", "yc - 0.52", "za - 0.6"], "steel_brushed", NEAR), box(0.5, 0.6, 0.4, ["xc_ + 0.2", "yc - 0.79", "za - 1.4"], "enamel_blue", NEAR, round=0.03), prism(0.7, polygon(0.2, 14), ["xc_ + 0.8", "yc - 0.58", "za - 1.5"], "enamel_blue", NEAR, turn=[0, 90, 0], round=0.02),
            *[pipe(0.024, [["xc_ - 0.78", "yc - 0.8", "za - 1.08"], ["xc_ - 0.78", f"yc - 0.8 + {up}", "za - 1.08"], ["xc_ - 0.78", f"yc - 0.8 + {up}", "za - 2.52"], ["xc_ + 1.78", f"yc - 0.8 + {up}", "za - 2.52"], ["xc_ + 1.78", f"yc - 0.8 + {up}", "za - 1.08"], ["xc_ + 1.78", "yc - 0.8", "za - 1.08"]], [0, 0, 0], "enamel_cream", MID if up > 1 else NEAR, 6) for up in (0.55, 1.05)], box(0.04, 1.05, 0.04, ["xc_ - 0.78 + 0.64 * i", "yc - 0.8", "za - 2.52"], "enamel_cream", NEAR, count=5)]
    # brakes: fins between the rails, a box of air beside them; tyres that push the train out of the station
    out += [box(2.7, 0.18, 0.035, ["x4 + 1.8 + 3 * floor(i / 2)", "yh - 0.16", f"za + {two_} * 0.1"], "enamel_yellow", MID, count=4), box(1.5, 0.12, 0.34, ["x4 + 1.4 + 2 * i", "yh - 0.3", "za"], "graphite", NEAR, count=3), prism(0.9, polygon(0.12, 12), ["x4 + 3.4", "yh - 0.5", "za - 0.7"], "enamel_blue", NEAR, turn=[0, 90, 0], round=0.03), wheel(0.2, 0.16, ["xs + 1.2 + (ls - 2) * i / 3", "yb - 0.13", "za"], "rubber", NEAR, 14, count=4)]
    return out


# ------------------------------------------------------------------ the train
CARX = "xs + 1.35 + 2.5 * kc"
ROWS = (0.44, -0.62)
BLOCK = [[-0.5, 0.0], [0.4, 0.0], [0.5, 0.1], [0.47, 0.3], [0.38, 0.42], [0.1, 0.36], [-0.12, 0.38], [-0.3, 0.52], [-0.5, 0.6], [-0.56, 0.5]]  # a tub's flank: cut low beside the rider, high behind the back
SHELL = [[-0.32, 0.0], [0.1, 0.02], [0.13, 0.1], [0.08, 0.16], [-0.14, 0.13], [-0.24, 0.5], [-0.24, 0.6], [-0.3, 0.67], [-0.37, 0.62], [-0.4, 0.5]]
HARNESS = [[-0.28, 0.62, 0], [-0.18, 0.75, 0], [-0.03, 0.69, 0], [0.08, 0.46, 0], [0.07, 0.22, 0]]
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
    car(prism, 0.05, [[-1.17, 0.22], [1.12, 0.22], [1.17, 0.27], [1.17, 0.38], [-1.17, 0.38]], z="((i % 2 == 0 ? -0.6 : 0.6))", m="plastic_black", each=2, round=0.012)
    car(box, 0.5, 0.08, 0.1, x=-1.25, y=0.2, m="graphite", lv=MID)
    car(prism, 0.06, [[-0.31, 0.15], [-0.07, 0.12], [-0.06, -0.12], [-0.03, -0.17], [0.03, -0.17], [0.06, -0.12], [0.07, 0.12], [0.31, 0.15], [0.31, 0.21], [0.1, 0.25], [-0.1, 0.25], [-0.31, 0.21]], x=end, z="((i % 2 == 0 ? -0.72 : 0.72))", m="steel_brushed", each=4)
    wheels = "((i % 8 < 4 ? -0.82 : 0.82) + (floor(i / 2) % 2 == 0 ? -0.19 : 0.19))"
    car(wheel, 0.115, 0.075, x=wheels, y=0.177, z="((i % 2 == 0 ? -0.5 : 0.5))", m="rubber", each=8)
    for place, r, y, z, turn in (("under", 0.075, -0.137, 0.5, None), ("beside", 0.075, 0, 0.638, [90, 0, 0])):
        car(wheel, r, 0.07, x=end, y=y, z=f"((i % 2 == 0 ? {-z} : {z}))", m="rubber", each=4, corners=8, turn=turn)
    # the tubs
    car(prism, 0.05, BLOCK, x=rowx, y=0.33, z=sides, m="shell", each=4)
    for low, high, m in ((0.06, 0.12, "pb"), (0.155, 0.185, "enamel_cream")):
        car(prism, 0.012, [[-0.49, low], [0.46, low], [0.47, high], [-0.51, high]], x=rowx, y=0.33, z="((i % 2 == 0 ? -0.648 : 0.648))", m=m, each=4)
    car(prism, 1.2, [[-0.565, -0.08], [0.495, -0.08], [0.5, 0.1], [0.47, 0.3], [0.38, 0.42], [0.27, 0.44], [0.24, 0.38], [0.36, 0.28], [0.37, 0.1], [0.3, 0.0], [-0.42, 0.0], [-0.44, 0.58], [-0.5, 0.6], [-0.56, 0.5]], x=one, y=0.33, m="shell", each=2)
    car(prism, 1.24, [[-1.12, 0.33], [0.9, 0.33], [0.94, 0.6], [0.6, 0.72], [0.0, 0.7], [-0.06, 0.92], [-0.12, 0.7], [-1.06, 0.7], [-1.16, 0.93]], m="shell", lv=[1, 1])
    car(prism, 1.2, [[-1.16, 0.15], [1.1, 0.15], [1.0, 0.7], [-1.1, 0.95]], m="shell", lv=FAR)
    # the riders' places
    car(prism, 0.46, SHELL, x=row, y=SIT, z=hand, m="seat", each=4)
    car(prism, 0.29, [[-0.16, 0.14], [0.06, 0.16], [0.11, 0.13], [0.09, 0.2], [-0.1, 0.19], [-0.2, 0.52], [-0.17, 0.64], [-0.18, 0.84], [-0.23, 0.9], [-0.3, 0.86], [-0.3, 0.6]], x=row, y=SIT, z=hand, m="leather_black", each=4)
    car(prism, 1.0, [[-1.0, 0.5], [0.4, 0.5], [0.4, 0.72], [0.2, 1.2], [0.05, 1.2], [0.05, 0.72], [-0.66, 0.72], [-0.86, 1.2], [-1.01, 1.2]], m="seat", lv=[1, 1])
    arch = [[x, y, -0.13] for x, y, _ in HARNESS] + [[x, y, 0.13] for x, y, _ in HARNESS[::-1]]
    car(pipe, 0.032, arch, x=row, y=SIT, z=hand, m="guard", each=4, moves="bars", sides=5)
    car(prism, 0.4, [[-0.02, 0.17], [0.07, 0.15], [0.12, 0.2], [0.13, 0.38], [0.09, 0.42], [0.04, 0.36], [0.03, 0.25]], x=row, y=SIT, z=hand, m="plastic_black", each=4, moves="bars")
    # nose and tail
    head = dict(when="kc == cars - 1")
    car(lathe, [[0.5, 0.15], [0.62, 0.22], [0.63, 0.42], [0.58, 0.6], [0.44, 0.72], [0.2, 0.78], [0, 0.79]], x=0.93, m="shell", lv=NEAR, sweep=180, turn=[0, -90, 0], **head)
    car(lathe, [[0.5, 0.15], [0.62, 0.4], [0.4, 0.74], [0, 0.79]], x=0.93, m="shell", lv=FROM_MID, sweep=180, turn=[0, -90, 0], **head)
    car(lathe, [[0.635, 0.4], [0.641, 0.4], [0.638, 0.46], [0.63, 0.46]], x=0.93, m="pb", sweep=180, turn=[0, -90, 0], **head)
    car(lathe, [[0.63, 0.5], [0.622, 0.5], [0.615, 0.53], [0.6, 0.53]][::-1], x=0.93, m="enamel_cream", sweep=180, turn=[0, -90, 0], **head)
    car(prism, 0.05, polygon(0.085, 12), x="0.93 + 0.575", y=0.32, z="(i % 2 == 0 ? -0.24 : 0.24)", m="lamp_strip", each=2, turn=[0, "i % 2 == 0 ? 112 : 68", 0], when="kc == cars - 1")
    car(prism, 0.06, polygon(0.105, 12), x="0.93 + 0.56", y=0.32, z="(i % 2 == 0 ? -0.24 : 0.24)", m="steel_brushed", each=2, turn=[0, "i % 2 == 0 ? 112 : 68", 0], when="kc == cars - 1")
    car(box, 0.04, 0.09, 0.14, x=-1.19, y=0.5, z="(i % 2 == 0 ? -0.42 : 0.42)", m="signal_red", each=2, when="kc == 0")
    return out


# ------------------------------------------------------------------ the station
GX = "(xs + 1.35 + 2.5 * i)"


def drum(x, y, z, when="1"):
    """A pillar's head of coloured lamps, ring over ring."""
    out = []
    for k, m in enumerate(("bulbs_red", "bulbs_green", "bulbs_warm", "bulbs_blue")):
        out.append(prism(0.13, polygon(0.36, 18), [x, f"{y} + {0.14 * k + 0.065}", z], m, NEAR, turn=[-90, 0, 0], fit=True))
    return out + [post(0.33, 0.56, [x, y, z], "metal", NEAR, 18), post(0.42, 0.05, [x, f"{y} - 0.05", z], "enamel_cream", MID, 18), post(0.42, 0.06, [x, f"{y} + 0.56", z], "enamel_cream", MID, 18), post(0.36, 0.56, [x, y, z], "bulbs_warm", [1, 1], 8, fit=True)]


def railing(x0, x1, y, z, bays):
    """A painted railing along x: framed panels under a rounded rail."""
    long = f"(({x1}) - ({x0}))"
    step_ = f"({long} / ({bays}))"
    mid = f"{x0} + {step_} * (i + 0.5)"
    return [box(0.07, 1.08, 0.07, [f"{x0} + {step_} * i", y, z], "enamel_cream", MID, count=f"{bays} + 1"), box(long, 0.06, 0.1, [f"(({x0}) + ({x1})) / 2", f"{y} + 1.06", z], "enamel_cream", MID, round=0.015), box(f"{step_} - 0.14", 0.05, 0.05, [mid, f"{y} + 0.14", z], "enamel_cream", MID, count=bays), box(f"{step_} - 0.14", 0.05, 0.05, [mid, f"{y} + 0.9", z], "enamel_cream", MID, count=bays),
            box(f"{step_} - 0.26", 0.58, 0.03, [mid, f"{y} + 0.25", z], ["pa", "pb"], MID, count=bays, pick="i"), prism(0.045, [["0 - (stp_ - 0.5) / 2", 0], [0, -0.21], ["(stp_ - 0.5) / 2", 0], [0, 0.21]], [mid, f"{y} + 0.54", z], "enamel_cream", NEAR, count=bays, let=dict(stp_=step_))]


def hexes(x, y, z, many, turn=0, **more):
    """The fascia's hexagons: a coloured cell in a pale rim with a ring of small lamps and one large lamp."""
    kw = dict(count=many, let=more or None)
    shift = lambda far: [x if not turn else f"{x} + {far}", y, z if turn else f"{z} + {far}"]
    turn_ = [0, turn, 0] if turn else None
    return [prism(0.06, polygon(0.36, 6), shift(0.03), "enamel_cream", NEAR, turn=turn_, **kw), prism(0.05, polygon(0.29, 6), shift(0.05), ["enamel_red", "enamel_yellow", "enamel_green", "enamel_blue"], MID, turn=turn_, pick="i", **kw), prism(0.09, polygon(0.12, 8), shift(0.09), ["bulb_warm", "bulb_amber"], NEAR, turn=turn_, pick="i", round=0.04, **kw)]


def booth(x, y, z):
    """The operator's booth, its window towards the train: a painted body, glass on three sides, a desk with its buttons, a door behind, a roof with an eave."""
    at_ = lambda a, b, c: [f"{x} + ({a})" if a else x, f"{y} + {b}" if b else y, f"{z} + ({c})" if c else z]
    return [box(1.7, 0.06, 1.5, at_(0, 0, 0), "graphite", MID, hide="bottom"), box(1.6, 0.86, 0.05, at_(0, 0.06, 0.675), "pa", MID, round=0.008), box(0.05, 0.86, 1.3, at_(f"{two_} * 0.775", 0.06, 0), "pa", MID, count=2), box(1.62, 0.05, 0.07, at_(0, 0.92, 0.68), "enamel_cream", NEAR), box(0.07, 1.3, 0.07, at_(f"{two_} * 0.765", 0.92, "(i < 2 ? 1 : -1) * 0.665"), "enamel_cream", MID, count=4),
            box(1.46, 1.02, 0.012, at_(0, 0.97, 0.67), "glass", MID, hide="left right top bottom"), box(0.012, 1.02, 1.26, at_(f"{two_} * 0.77", 0.97, 0), "glass", MID, count=2, hide="front back top bottom"), box(1.6, 0.26, 0.06, at_(0, 1.98, 0.67), "enamel_cream", MID), box(0.05, 0.26, 1.3, at_(f"{two_} * 0.775", 1.98, 0), "enamel_cream", NEAR, count=2), box(0.4, 2.16, 0.05, at_(f"{two_} * 0.6", 0.06, -0.67), "pa", MID, count=2), box(0.8, 2.12, 0.04, at_(0, 0.08, -0.68), "enamel_cream", MID, round=0.005), box(0.5, 0.6, 0.012, at_(0, 1.3, -0.705), "glass_smoke", NEAR),
            prism(1.96, [[-1.0, 0], [1.0, 0], [1.02, 0.08], [0.9, 0.16], [-0.9, 0.16], [-1.02, 0.08]], at_(0, 2.24, 0.06), "pa", MID), box(1.94, 0.12, 0.03, at_(0, 2.27, 1.045), "bulbs_warm", MID, fit=True, when="lit"), prism(1.3, [[-0.34, 0], [0.2, 0], [0.2, 0.06], [-0.34, 0.16]], at_(0, 0.86, 0.36), "graphite", NEAR, turn=[0, 90, 0]), prism(0.03, polygon(0.035, 8), at_("-0.3 + 0.2 * i", 1.0, 0.35), ["signal_green", "signal_amber", "signal_red"], NEAR, count=3, pick="i", turn=[-78, 0, 0])]


def station_():
    dx, dl = "(xs + ls / 2)", "(ls - 0.2)"
    out = [# the deck, its striped skirt, its edge along the train
           box(dl, 0.06, 3.12, [dx, "yp - 0.06", "za + 2.34"], "floor_planks", ALL, hide="bottom", grain="x"), box(dl, 0.12, 0.05, [dx, "yp - 0.13", "za + 0.77"], "safety_yellow", MID),
           *[box(dl, "(yp - 0.06) / 3", 0.04, [dx, f"(yp - 0.06) / 3 * {k}", f"za + 3.88 + {0.012 * (k % 2)}"], m, MID) for k, m in enumerate(("pa", "enamel_cream", "pa"))], box(0.04, "yp - 0.07", 3.0, [f"{dx} + {two_} * (ls / 2 - 0.12)", 0, "za + 2.38"], "pa", MID, count=2), box(dl, 0.14, 0.02, [dx, "yp - 0.1", "za + 3.92"], "bulbs_warm", MID, fit=True, when="lit"),
           # the guard along the train: gates at the cars, panels between
           box(0.07, 1.08, 0.07, [f"xs + 1.35 + 2.5 * floor(i / 2) + {two_} * 0.87", "yp", "za + 1.12"], "enamel_cream", MID, count="2 * cars"), box(0.76, 0.06, 0.08, [f"{GX} + 1.25", "yp + 1.05", "za + 1.12"], "enamel_cream", MID, count="cars - 1"), box(0.68, 0.62, 0.03, [f"{GX} + 1.25", "yp + 0.22", "za + 1.12"], "pb", MID, count="cars - 1"), box("xs + ls - 0.1 - (xs + 1.35 + 2.5 * (cars - 1) + 0.9)", 0.06, 0.08, ["(xs + ls - 0.1 + xs + 1.35 + 2.5 * (cars - 1) + 0.9) / 2", "yp + 1.05", "za + 1.12"], "enamel_cream", MID, round=0.01), box("max(0.1, ls - 2.5 * cars - 0.2)", 0.62, 0.03, ["(xs + ls - 0.1 + xs + 1.35 + 2.5 * (cars - 1) + 0.9) / 2", "yp + 0.22", "za + 1.12"], "pb", MID),
           pipe(0.022, [[-0.8, 0.12, 0], [-0.8, 1.02, 0], [0.8, 1.02, 0], [0.8, 0.12, 0], [-0.8, 0.12, 0]], [GX, "yp", "za + 1.12"], "guard", NEAR, 5, count="cars", moves="gates"), box(1.6, 0.9, 0.02, [GX, "yp + 0.12", "za + 1.12"], "guard", [1, 1], count="cars", moves="gates"), pipe(0.012, [[r4(-0.6 + 0.2 * (q // 2)), (0.12, 1.02, 1.02, 0.12)[q % 4], 0] for q in range(14)], [GX, "yp", "za + 1.12"], "guard", NEAR, 5, count="cars", moves="gates"), prism(0.02, polygon(0.17, 16), [GX, "yp + 0.6", "za + 1.12"], ["enamel_red"], NEAR, count="cars", moves="gates"),
           # the outer railing, open at both ends: the stairs in at the right, the ramp out at the left
           railing("xs + 0.15", "xs + ls - 0.15", "yp", "za + 3.82", "nb_"), box(0.07, 1.08, 0.07, [f"{dx} + {two_} * (ls / 2 - 0.15)", "yp", "za + 2.05"], "enamel_cream", MID, count=2), box(0.07, 0.06, 0.9, [f"{dx} + {two_} * (ls / 2 - 0.15)", "yp + 1.05", "za + 1.6"], "enamel_cream", MID, count=2), box(0.03, 0.62, 0.8, [f"{dx} + {two_} * (ls / 2 - 0.15)", "yp + 0.22", "za + 1.6"], "pb", MID, count=2),
           # stairs down to the right
           box(0.32, 0.045, 1.64, ["xs + ls - 0.1 + 0.3 * (i + 0.5)", "yp * (1 - (i + 1) / 7) - 0.045", "za + 2.94"], "steel_tread", MID, count=6), prism(0.05, [[0, "yp"], [0, "yp - 0.3"], [1.7, 0], [2.0, 0], [2.0, "yp / 7 + 0.05"]], ["xs + ls - 0.1", 0, f"za + 2.94 + {two_} * 0.86"], "pa", MID, count=2),
           pipe(0.026, [[0, "yp", 0], [0, "yp + 1.0", 0], [1.85, 1.1, 0], [1.85, 0.12, 0]], ["xs + ls - 0.08", 0, f"za + 2.94 + {two_} * 0.86"], "enamel_cream", MID, 8, count=2), pipe(0.018, [[0, "yp + 0.5", 0], [1.85, 0.6, 0]], ["xs + ls - 0.08", 0, f"za + 2.94 + {two_} * 0.86"], "enamel_cream", NEAR, 6, count=2),
           # the ramp out, one in twelve
           prism(1.5, [[0.1, 0], [0.1, "yp - 0.002"], ["0.1 - 11.6 * yp", 0.012], ["0.1 - 11.6 * yp", 0]], ["xs", 0, "za + 2.94"], "steel_tread", MID), *[pipe(r_, [["0.1 - 11.6 * yp", f"{h_}", 0], [0.1, f"yp + {h_}", 0]], ["xs", 0, f"za + 2.94 + {two_} * 0.76"], "enamel_cream", lv, 8, count=2) for r_, h_, lv in ((0.026, 1.0, MID), (0.018, 0.55, NEAR))], box(0.05, "yp * (1 - q_) + 1.0", 0.05, ["xs + 0.1 - 11.6 * yp * q_", 0, f"za + 2.94 + {two_} * 0.76"], "enamel_cream", NEAR, count=6, let=dict(q_="(floor(i / 2) + 0.7) / 3")),
           # posts and roof
           post(0.085, "yr_ - (i % 2 == 0 ? yp : 0)", ["xs + 0.6 + (ls - 1.2) * floor(i / 2) / (np_ - 1)", "i % 2 == 0 ? yp : 0", "za + (i % 2 == 0 ? 3.6 : -1.5)"], "enamel_cream", MID, 8, count="2 * np_"), box(0.7, 0.2, 0.7, ["xs + 0.6 + (ls - 1.2) * i / (np_ - 1)", 0, "za - 1.5"], "concrete_fair", MID, count="np_"),
           box(0.25, "yr_ - yp", 0.25, [f"{dx} + {two_} * (ls / 2 - 0.6)", "yp", "za + (i < 2 ? 3.6 : -1.5)"], "enamel_cream", FAR, count=4, hide="top bottom"), box(dl, "yp", 3.1, [dx, 0, "za + 2.34"], "pa", FAR, hide="top bottom"), box(dl, 1, 0.1, [dx, "yp", "za + 3.82"], "pb", FAR), box("ls * 0.95", "ls * 0.075 + 0.42", 0.1, [dx, "yr_ + 0.8", "za + 4.2"], "enamel_night", FAR, when="sign"),
           box("ls + 0.9", 0.09, 6.2, [dx, "yr_", "za + 1.25"], "enamel_cream", ALL), box("ls + 0.7", 0.1, 6.0, [dx, "yr_ + 0.42", "za + 1.25"], "sheet_white", MID), box(0.1, 0.16, 5.6, ["xs + 0.6 + (ls - 1.2) * i / (np_ - 1)", "yr_ - 0.16", "za + 1.1"], "enamel_cream", NEAR, count="np_"),
           box("ls + 0.96", 0.74, 0.1, [dx, "yr_ - 0.04", "za + (i == 0 ? 4.35 : -1.85)"], "pa", ALL, count=2), box(0.1, 0.74, 6.2, [f"{dx} + {two_} * (ls / 2 + 0.43)", "yr_ - 0.04", "za + 1.25"], "pa", ALL, count=2),
           hexes("xs - 0.45 + (ls + 0.9) * (i + 0.5) / nh_", "yr_ + 0.33", "za + 4.4", "nh_"), hexes("xs + ls + 0.48", "yr_ + 0.33", "za - 1.85 + 6.2 * (i + 0.5) / 5", 5, 90), *[box("ls + 0.98", 0.12, 0.03, [dx, f"yr_ + {y}", "za + 4.41"], m, MID, fit=True, when="lit") for y, m in ((-0.16, "bulbs_red"), (0.7, "bulbs_warm"))], *[box(0.03, 0.12, 6.3, [f"{dx} + {two_} * (ls / 2 + 0.49)", f"yr_ + {y}", "za + 1.27"], m, MID, count=2, fit=True, when="lit") for y, m in ((-0.16, "bulbs_red"), (0.7, "bulbs_warm"))], box("ls * 0.8", 0.02, 0.24, [dx, "yr_ - 0.02", "za + (i == 0 ? 2.4 : 0.4)"], "bulbs_white", MID, count=2, fit=True, when="lit"),
           # the pillars of lamps at the stairs and at the ramp
           *[q for x in ("xs + ls + 1.95", "xs - 11.6 * yp - 0.15") for q in ([post(0.11, 2.9, [x, 0, "za + 4.25"], "enamel_cream", MID), box(0.02, 2.5, 0.12, [f"{x} + 0.105", 0.3, "za + 4.25"], "bulbs_warm", NEAR, fit=True, when="lit"), box(0.12, 2.5, 0.02, [x, 0.3, "za + 4.355"], "bulbs_warm", MID, fit=True, when="lit"), post(0.26, 0.14, [x, 0, "za + 4.25"], "pa", MID, 16)] + drum(x, "2.94", "za + 4.25"))]]
    out += on("sign", [box("ls * 0.95", "ls * 0.075 + 0.42", 0.08, [dx, "yr_ + 0.8", "za + 4.2"], "pa", MID, round=0.02), box("ls * 0.95 - 0.12", "ls * 0.075 + 0.3", 0.03, [dx, "yr_ + 0.86", "za + 4.235"], "enamel_night", MID, hide="back"), *lamps_name("TURBO", "ca", f"{dx} - ls * 0.215", "yr_ + 1.0", "za + 4.24", None, "bulbs_white", wide=0.12), *lamps_name("COMET", "ca", f"{dx} + ls * 0.21", "yr_ + 1.0", "za + 4.24", None, "bulbs_white", wide=0.12), bar(0.03, [["xs + ls * 0.06", 0, 0], ["xs + ls * 0.94", 0, 0]], [0, "yr_ + 0.95 + i * ls * 0.076", "za + 4.14"], "metal", MID, count=2), bar(0.03, [[0, "yr_ + 0.5", 0], [0, "yr_ + 1.0 + ls * 0.076", 0], [0, "yr_ + 0.5", -0.8]], ["xs + ls * (0.08 + 0.168 * i)", 0, "za + 4.12"], "metal", NEAR, count=6)])
    # the operator's booth across the track, on a stage of its own
    out += booth("xs + ls - 1.4", "yp - 0.2", "za - 2.4") + [box(2.6, 0.08, 2.0, ["xs + ls - 1.0", "yp - 0.28", "za - 2.5"], "steel_tread", ALL), box(0.1, "yp - 0.28", 0.1, ["xs + ls - 1.0 + (i % 2 == 0 ? -1.2 : 1.2)", 0, "za - 2.5 + (i < 2 ? -0.9 : 0.9)"], "metal", MID, count=4), box(0.3, 0.04, 1.0, ["xs + ls + 0.45 + 0.28 * i", "(yp - 0.2) * (1 - (i + 1) / 5) - 0.04", "za - 2.9"], "steel_tread", MID, count=4)]
    return out


def yard():
    """A fence of painted frames and rails all round, with a gate before the stairs and one at the foot of the ramp."""
    x0, x1, z0, z1 = "0 - fx", "fx", "0 - fz", "fz"
    round_, front = [["gr_ + 1", 0, z1], [x1, 0, z1], [x1, 0, z0], [x0, 0, z0], [x0, 0, z1], ["gl_ - 0.9", 0, z1]], [["gl_ + 0.9", 0, z1], ["gr_ - 1", 0, z1]]
    out = [box("w - 0.12", 0.03, "d - 0.12", [0, 0, 0], "gravel", ALL, hide="bottom", joined=True)]
    for path in (round_, front):
        out += [rod(0.02, path, [0, "i == 0 ? 1.12 : 0.12 + 0.25 * (i - 1)", 0], "metal", NEAR, count=5), rod(0.025, path, [0, 1.12, 0], "metal", [1, 1]), swept(flat(0.03, 0.12), path, [0, 1.24, 0], "pa", MID), swept(lit([0.03, -0.06], [0.03, 0.06]), path, [0, 1.24, 0], "bulbs_warm", MID, fit=True, when="lit")]
    stakes = lambda bays, x, z: rod(0.028, [[x(k / bays), y, z(k / bays)] for k in range(bays + 1) for y in ((0, 1.12) if k % 2 == 0 else (1.12, 0))], [0, 0, 0], "metal", NEAR)
    whole_ = lambda half: lambda t: f"{half} * {r4(2 * t - 1)}"
    out += [stakes(17, whole_("fx"), lambda t: "0 - fz"), *[stakes(7, lambda t, side=side: side, whole_("fz")) for side in ("fx", "0 - fx")], stakes(9, lambda t: f"fx - (fx - gr_ - 1) * {r4(t)}", lambda t: "fz"), stakes(6, lambda t: f"gl_ + 0.9 + (gr_ - gl_ - 1.9) * {r4(t)}", lambda t: "fz"), stakes(1, lambda t: f"(gl_ - 0.9 + fx) * {r4(t)} - fx", lambda t: "fz")]
    out += [box(0.12, 1.35, 0.12, ["i == 0 ? gl_ - 0.9 : i == 1 ? gl_ + 0.9 : i == 2 ? gr_ - 1 : gr_ + 1", 0, z1], "pa", MID, count=4, round=0.01)]
    for text, x, m, back in (("ENTER", "gr_", "enamel_cream", "enamel_green"), ("EXIT", "gl_", "enamel_cream", "enamel_red")):  # a board over each gate
        out += [post(0.05, 2.75, [f"{x} + {two_} * {1.0 if x == 'gr_' else 0.9}", 0, z1], "enamel_cream", MID, count=2), box(2.1, 0.52, 0.08, [x, 2.4, z1], back, MID, round=0.02), box(2.0, 0.12, 0.03, [x, 2.94, z1], "bulbs_warm", MID, fit=True, when="lit"), *plain_name(text, 0.3, x, 2.51, f"{z1} + 0.05", m)]
    leaf = "(i < 2 ? 0.8 : 0.9)"
    out += [box(leaf, 0.05, 0.04, ["i == 0 ? gl_ - 0.42 : i == 1 ? gl_ + 0.42 : i == 2 ? gr_ - 0.47 : gr_ + 0.47", y, z1], "enamel_cream", MID, count=4, moves="doors") for y in (0.15, 1.05)] + [box(leaf, 0.7, 0.02, ["i == 0 ? gl_ - 0.42 : i == 1 ? gl_ + 0.42 : i == 2 ? gr_ - 0.47 : gr_ + 0.47", 0.27, z1], "pb", MID, count=4, moves="doors")]
    return on("fence", out)


far_of = "(xc_ - xl) + 0.31 * (yc - yb) + 14.9 + ls + 5.5 + pi * (r1 + 3 * r2) + ld_ + 0.55 * (yt - yv) + la_ + 2.2 * ha_ * ha_ / la_ + (loop ? 3.32 * hl : 13) + lc_ + le_ + 18 * hb_ * hb_ / lc_ + 8"


SUMS = dict(za="d / 2 - 5.4", zb="3.4 - d / 2", lead="loop ? 2.5 : 0", zo="zb - lead", r1="(za - zb) / 2", r2="(za - zo) / 6", zc="zo + 2 * r2", zd="zc + 2 * r2", zm="(za + zb) / 2", ze="(zo + zc) / 2", zf="(zc + zd) / 2", zg="(zd + za) / 2", yb="1", yh="2.2", x2="2 + r2 - w / 2", x4="x2", xs="x4 + 12", ls="max(11.7, 2.5 * cars + 2.2)", xl="xs + ls + 1.2", xr="w / 2 - 3.4 - r1", x3="xr + 1.5",
            ll_="xr - 7.2 - xl", xc_="xl + ll_ + 1.6", yc="min(h - 3.6, yb + ll_ / 1.5)", yt="yc - 2.4", up="yc - yb", xg="x2 + 1.5", xh="x3 - 1.5", hl="0.8 * yc", lr_=f"lead / hl / {REF}", rl_=f"{r4(ROLL)} * lr_", pt_="0 - atan2(rl_, sqrt(32400 - rl_ * rl_))", yv="yh - pi * r2 * tan(pt_)", xd="xr - 0.8", dn="yv - yt", ld_="1.02 * (yt - yv)", fw=f"loop ? hl * {r4(FORWARD)} : 12", xf_="xd - ld_", xq="x2 + 1.2 + fw", la_="xd - ld_ - xq - 1", ha_="min(0.46 * yc, 0.3 * la_, 0.66 * yt - yv)", lc_="x3 - x2 - 2.5", le_="x3 - 2.5 - x4", da="la_ / 28", dc=f"lc_ / {3 * STEP}", de=f"le_ / {3 * STEP}", hb_="min(0.42 * yc, 0.072 * lc_)", fx="w / 2 - 0.06", fz="d / 2 - 0.06", ca="ls * 0.075", cb="hl * 0.108", yp="yb + 0.2", yr_="yp + 2.75", nd_="clamp(round(ld_ / 5), 2, 4)", nl_="max(4, round(ll_ * 0.66 / 4.2) + 1)", nr_="round(ll_ / 3)", nf_="max(4, round(ll_ / 5.2))", nb_="round(ls / 2.4)", np_="max(3, round(ls / 4.6) + 1)", nh_="round((ls + 0.9) / 1.2)", gl_="xs - 11.6 * yp + 0.4", gr_="xs + ls + 3.2")

coaster = recipe("roller_coaster_track", "Looping roller coaster", M + "transportable roller coaster with a full loop: 77 x 31.5 m, 24.5 m high, loop of 14 m, chain lift, 77 km/h, trains of 5 to 7 cars of 4 seats; gauge of 1.00 m, columns every 4 to 8 m, ramp of 1:12", ["w", "max(yc + 3.6, loop && sign ? yv + 1.7 + 1.16 * hl : 0)", "d"],
    [length("w", "Comprimento", "Length", 88, 84, 104, "x"), length("d", "Largura", "Width", 34, 32, 40, "z"), length("h", "Altura com as bandeiras", "Height with its flags", 25, 17, 32, "y"), switch("loop", "Volta completa (looping)", "Vertical loop", True), count("cars", "Carros do trem", "Cars in the train", 5, 3, 6), PAINT("rail", "Trilhos", "Rails", "enamel_yellow"), PAINT("beam", "Viga do trilho", "Track beam", "enamel_yellow"), PAINT("ring", "Anel da volta", "Loop girder", "enamel_blue", "loop"), PAINT("metal", "Colunas", "Columns", "enamel_cream"), PAINT("shell", "Carros", "Cars", "enamel_red"),
     stuff("seat", "Assentos", "Seats", "plastic_black", "paint plastic"), PAINT("guard", "Travas e portões", "Restraints and gates", "enamel_yellow"), PAINT("pa", "Painéis", "Panels", "enamel_red"), PAINT("pb", "Painéis, segunda cor", "Panels, second colour", "enamel_yellow"), switch("sign", "Letreiros", "Signs", True), switch("lit", "Lâmpadas", "Bulbs", True), switch("fence", "Grade em volta", "Fence round it", True)],
    [track(), supports(), ring_girder(), ring_legs(), loop_name(), lift(), station_(), yard(), train()],
    {**SUMS, **sums}, over=0.6, loose=True, clear=dict(front=3), moving=[dict(id="train", name=two("Trem", "Train"), kind="track", axis=[0, 0, 1], each="cars", at=[0, 0, 0], path=way_(range(END + 1)), start="1.35 + 2.5 * i", span=1.64, open="1", seconds="26 + 0.2 * w + yc", loop=True, fall=True),
        dict(id="bars", name=two("Travas", "Shoulder bars"), kind="hinge", axis=[0, 0, 1], each="2 * cars", at=[f"xs + 1.35 + 2.5 * floor(i / 2) + (i % 2 == 0 ? {ROWS[0]} : {ROWS[1]}) - 0.3", f"yb + {SIT + 0.62}", "za"], open=78, seconds=1.4, on="train", say=dict(pt=["Abrir travas", "Fechar travas"], en=["Open the bars", "Close the bars"])),
        dict(id="gates", name=two("Portões da plataforma", "Platform gates"), kind="hinge", axis=[0, 1, 0], each="cars", at=["xs + 1.35 + 2.5 * i - 0.83", 0, "za + 1.12"], open=-88, seconds=1), dict(id="doors", name=two("Portões da grade", "Fence gates"), kind="hinge", axis=[0, 1, 0], each=4, at=["i == 0 ? gl_ - 0.84 : i == 1 ? gl_ + 0.84 : i == 2 ? gr_ - 0.94 : gr_ + 0.94", 0, "d / 2 - 0.06"], open="i % 2 == 0 ? -92 : 92", seconds=1.2, when="fence")],
    lights=[dict(at=["xs + 2 + (ls - 4) * i / 2", "yr_ - 0.1", "za + 2.2"], count=3, lumens=2600, kelvin=3300, when="lit"), dict(at=["xs + ls / 2 + 4 * (i - 0.5)", "yr_ + 3.5", "za + 8.5"], count=2, lumens=1500, kelvin=2900, when="lit"), dict(at=[f"xq - hl * {r4((WIDE + BACK) / 2)}", "yv + hl * (0.35 + 0.75 * i)", "zb + 3"], count=2, lumens=5000, kelvin=2800, when="lit && loop")],
    anchors=[anchor("seat", "sit", [f"xs + 1.35 + 2.5 * floor(i / 4) + (floor(i / 2) % 2 == 0 ? {ROWS[0]} : {ROWS[1]})", f"yb + {SIT + 0.17}", "za + (i % 2 == 0 ? -0.29 : 0.29)"], 90, count="4 * cars"), anchor("platform", "stand", ["xs + ls / 2", "yp", "za + 2.4"], 180), anchor("way_in", "walk", ["xs + ls + 2.4", 0, "za + 2.94"], 270), anchor("operator", "hand", ["xs + ls - 1.4", "yp + 0.8", "za - 2.1"], 0)],
    facts=[fact("length", "Comprimento do trilho", "Track length", far_of, "m"), fact("height", "Altura do ponto mais alto", "Highest point", "yc", "m"), fact("loop_height", "Altura da volta", "Height of the loop", "hl", "m", when="loop"), fact("seats", "Lugares", "Seats", "4 * cars")])


def slim(r):
    """The recipe with its formulas written short: no blanks, no double brackets, a number as a number. With so many points it halves the file."""
    def short(x):
        if isinstance(x, (list, dict)):
            return [short(q) for q in x] if isinstance(x, list) else {k: short(v) for k, v in x.items()}
        if not isinstance(x, str):
            return round(x, 4) if isinstance(x, float) else x
        x = re.sub(r"\s+", "", x)
        for a, b in ((r"\(\(([^()]*)\)\)", r"(\1)"), (r"(?<![a-z0-9])\((\w+)\)", r"\1"), (r"\+-1\*", "-"), (r"(?<![\w.*/])1\*(?=[a-z(])", ""), (r"\+\(([\w.]+(?:\*[\w.]+)*)\)(?=$|[-+])", r"+\1")):
            x = re.sub(a, b, x)
        return float(x) if re.fullmatch(r"-?\d+\.\d+", x) else int(x) if re.fullmatch(r"-?\d+", x) else x

    def used(p):
        while "let" in p:
            rest = json.dumps(p)
            keep = [l for l in p["let"] if len(re.findall(rf"\b{l['id']}\b", rest)) > 1]
            if len(keep) == len(p["let"]):
                break
            p = {**p, "let": keep} if keep else {k: v for k, v in p.items() if k != "let"}
        return p

    r = {**r, "parts": [used(p) for p in r["parts"]]}
    return {**r, "let": short(r["let"]), "parts": short(r["parts"]), "moving": [{k: v if k in ("name", "say") else short(v) for k, v in m.items()} for m in r["moving"]]}


if __name__ == "__main__":
    save(slim(coaster))
