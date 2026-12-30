"""The kit of the castles: each piece is made once, with its near, medium and far view, and looked at once; the objects of fortress.py are put together from them. No objects are written here.
Every building that uses them names `fs` (height of a storey), `ns` (how many)
and, for round work, `uk` (metres of picture to a degree). The stone is a choice (`stone`), its dressed stone goes with it."""
import re
from monument_kit import *

_when = when_
when_ = lambda c, parts: _when(c, [parts] if isinstance(parts, dict) else parts)
RAD, T = 57.2958, 4.8  # T: what one picture of the walls shows
KINDS = (("squared", "Esquadrejada cinza", "Squared, grey", "castle_squared", "castle_trim"), ("gold", "Esquadrejada dourada", "Squared, golden", "castle_squared_gold", "castle_trim_gold"), ("rubble", "Bruta de campo", "Field stone", "castle_rubble", "castle_trim"),
         ("rough", "Pequena e áspera", "Small and rough", "castle_rough", "castle_trim_gold"), ("pale", "Clara lavrada", "Pale, dressed", "castle_pale", "castle_trim_pale"))
WALL = lambda d="squared": choice("stone", "Pedra", "Stone", d, *[(a, b, c) for a, b, c, _, _ in KINDS])
S = lambda tail="": dict(material=[k[3] + ("_dark" if tail == "_dark" else "") for k in KINDS], pick="stone")  # the wall's stone; "_dark": weathered black, for what stands in the rain
Q = lambda tail="": dict(material=[k[4] + tail for k in KINDS], pick="stone")  # the dressed stone that goes with it
STOREY = S()  # the weather is the shader's: a wall is one stone from its foot to its head
stone_ = lambda f, *a, s=None, levels=MID, **k: f(*a, (s or S())["material"], levels, pick=(s or S())["pick"], **k)  # a shape in one of these stones
polar = lambda r, a, y, cx="0", cz="0": [f"({cx}) + ({r}) * sin({a})", y, f"({cz}) + ({r}) * cos({a})"]
lancet = lambda hw, hs: [[f"-({hw})", 0], [hw, 0], [hw, hs], [f"0.72 * ({hw})", f"({hs}) + 0.62 * ({hw})"], ["0", f"({hs}) + 1.25 * ({hw})"], [f"-0.72 * ({hw})", f"({hs}) + 0.62 * ({hw})"], [f"-({hw})", hs]]
cross = lambda a, b, high: [[f"-1.6 * ({a})", 0], [f"1.6 * ({a})", 0], [a, f"2.4 * ({a})"], [a, f"0.52 * ({high})"], [b, f"0.52 * ({high})"], [b, f"0.52 * ({high}) + 2 * ({a})"], [a, f"0.52 * ({high}) + 2 * ({a})"], [a, high], [f"-({a})", high], [f"-({a})", f"0.52 * ({high}) + 2 * ({a})"], [f"-({b})", f"0.52 * ({high}) + 2 * ({a})"], [f"-({b})", f"0.52 * ({high})"], [f"-({a})", f"0.52 * ({high})"], [f"-({a})", f"2.4 * ({a})"]]
lifted = lambda pts, dy: [[x, f"{y} + {dy}"] for x, y in pts]
lift_at = lambda at, dy: [at[0], f"{at[1]} + {dy}", at[2]]
V = lambda y: y  # pictures lie in metres, at their true size


# ------------------------------------------------------------------ walls
def bent_wall(r0, r1, t, a, hw, y0, y1, segs, levels=MID, cx="0", cz="0", s=None, hide=None, **k):
    """A piece of a round wall about (cx, cz): `hw` degrees to each side of the azimuth `a` (0 is the front), from y0 to y1, radius r0 below and r1 above."""
    cs = [f"{2 * j / segs - 1:.5g}" for j in range(segs + 1)]
    path = [[f"({r}) * sin({c} * ({hw}))", y, f"({r}) * cos({c} * ({hw}))"] for y, r in ((y0, r0), (y1, r1)) for c in cs]
    return stone_(lambda m, lv, **q: shell(segs + 1, path, t, [cx, 0, cz], m, lv, **q), s=s or STOREY, levels=levels, points=[[f"(({a}) + {c} * ({hw})) * uk", V(y)] for y in (y0, y1) for c in cs], turn=[0, a, 0], steps=1, hide=hide, **k)


def flat_wall(x0, x1, y0, y1, z, t, yaw="0", levels=MID, cx="0", cz="0", s=None, hide=None, off="0", **k):
    """A piece of a straight wall: its face looks along yaw at the distance z from (cx, cz), x runs to the right on it."""
    corners_ = [(x, y) for y in (y0, y1) for x in (x0, x1)]
    return stone_(lambda m, lv, **q: shell(2, [[x, y, z] for x, y in corners_], t, [cx, 0, cz], m, lv, **q), s=s or STOREY, levels=levels, points=[[f"({x}) + ({off})", V(y)] for x, y in corners_], turn=[0, yaw, 0], steps=1, flat=True, hide=hide, **k)


def pierced(x0, x1, y0, y1, z, t, yaw, holes, s=None, levels=ALL, hide="top bottom", cx="0", cz="0"):
    """A straight wall with openings (left, right, sill, head) from left to right, none over another. Its pieces share their edges and hide the faces they turn to one another, so that the finish makes one body of them."""
    out, at = [], x0
    F = lambda a, b, lo, hi, h: flat_wall(a, b, lo, hi, z, t, yaw, levels=levels, s=s, hide=h, let=dict(k="0"), cx=cx, cz=cz)
    side = lambda x, lo, hi, way: stone_(lambda m, lv, **q: shell(2, [[x, y, f"({z}) - ({w} == 0 ? 0 : ({t}))"] for y in (lo, hi) for w in ((0, 1) if way > 0 else (1, 0))], 0.05, [cx, 0, cz], m, lv, **q), s=s or STOREY, levels=levels, points=[[f"({x}) + ({w} == 0 ? 0 : ({t}))", y] for y in (lo, hi) for w in ((0, 1) if way > 0 else (1, 0))], turn=[0, yaw, 0], steps=1, flat=True, hide="back left right top bottom")
    for a, b, lo, hi in holes:
        out.append(F(at, a, y0, y1, hide + " left right"))
        if lo != y0:
            out.append(F(a, b, y0, lo, "bottom left right"))
        if hi != y1:
            out.append(F(a, b, hi, y1, "top left right"))
        out += [side(a, lo, hi, 1), side(b, lo, hi, -1)]
        at = b
    return out + [F(at, x1, y0, y1, hide + " left right")]


def openings(at, turn, count, let, kind="opening"):
    """What fills the gap `ow` by `oh` that the wall leaves: the dressed block with a lancet or a slit with a cross, stones of unequal length bonded into the wall beside it, a sloping sill. `at(out)`: its foot, so far before the wall."""
    block = [["-ow / 2 - 0.03", "-0.03"], ["ow / 2 + 0.03", "-0.03"], ["ow / 2 + 0.03", "oh + 0.03"], ["-ow / 2 - 0.03", "oh + 0.03"]]
    k, n = dict(let=let, count=count, turn=turn), f"(({count}) > 26 ? 3 : 5)"  # a great tower has taller stones
    long_ = "(rand(i * 7 + 3) < 0.5 ? 0.30 : 0.17) + 0.09 * rand(i * 5 + 1)"
    again = lambda q: re.sub(r"\bi\b", "i_", q) if isinstance(q, str) else q
    j = lambda sd: {"i_": f"floor(i / {n})", **{a: again(q) for a, q in let.items()}, "e_": f"i % {n}", "sd": sd, "lg": long_.replace("i *", f"(2 * i + {(sd + 1) // 2}) *")}
    yaw, (x, y, z) = turn[1], at("-0.055")
    side = f"sd * (ow / 2 - 0.02 + lg / 2)"
    dark = [[f"{c} * ow * ({kind} == 1 ? 0.12 : 0.27)", y_, "0.012"] for y_, c in (("oh * 0.10", -1), ("oh * 0.10", 1), ("oh * 0.72", -1), ("oh * 0.72", 1), ("oh * 0.93", -0.05), ("oh * 0.93", 0.05))]
    return [stone_(lambda m, lv, **q: prism(0.24, block, at("-0.135"), m, lv, **q), s=Q(), levels=NEAR, holes=[lifted(lancet(0.15, "oh - 0.60"), 0.22)], when=f"{kind} == 0", **k), stone_(lambda m, lv, **q: prism(0.24, block, at("-0.135"), m, lv, **q), s=Q(), levels=NEAR, holes=[lifted(cross(0.055, 0.24, "oh - 0.4"), 0.2)], when=f"{kind} == 1", **k), stone_(lambda m, lv, **q: box("ow + 0.3", "oh + 0.2", 0.03, lift_at(at("-0.01"), -0.1), m, lv, **q), s=Q(), levels=[1, 1], hide="back left right top bottom", **k),
            *[stone_(lambda m, lv, **q: box("lg", f"oh / {n} - 0.012", 0.16, [f"{x} + ({side}) * cos({yaw})", f"{y} + e_ * oh / {n}", f"{z} - ({side}) * sin({yaw})"], m, lv, **q), s=Q(), levels=NEAR, let=j(sd), count=f"{n} * ({count})", turn=turn, hide="back") for sd in (-1, 1)],
            stone_(lambda m, lv, **q: box("ow + 0.62", 0.16, 0.18, lift_at(at("-0.05"), "oh"), m, lv, **q), s=Q(), levels=NEAR, hide="back", **k), stone_(lambda m, lv, **q: box("ow + 0.24", 0.10, 0.20, lift_at(at("-0.045"), "-0.1"), m, lv, **q), s=Q("_dark"), levels=NEAR, hide="back", **k),
            box("ow + 0.4", "oh + 0.4", 0.03, lift_at(at("-0.55"), -0.2), "ebonised", NEAR, hide="left right top bottom back", **k), shell(2, dark, 0.01, at("0"), "ebonised", [1, 2], flat=True, steps=1, hide="back left right top bottom", **k)]


def round_storeys(r, t, slits, cx="0", cz="0", first=1, bare="0", clear=None):
    """A round tower: storeys of wall with `slits` openings each, half a step further round from storey to storey. `r(y)`: its radius. `clear`: (from, to) degrees left out all the way up, where it runs into another building."""
    step, ha = f"360 / ({slits})", "ha_"
    a, seen = f"(j + 0.5) * {step} + (k % 2) * {step} / 2", None
    if clear:  # an opening that would look into the other building is walled up
        seen = f"(((a - ({clear[0]})) % 360 + 360) % 360) > ((({clear[1]}) - ({clear[0]})) % 360 + 360) % 360"
    l = dict(k=f"floor(i / ({slits})) + {first}", j=f"i % ({slits})", a=a)
    hole = {**l, "a": f"j * {step} + (k % 2) * {step} / 2", "yo": "k * fs + sill"}
    many = f"({slits}) * (ns - {first})"
    out = [*[bent_wall(r("k * fs"), r("(k + 1) * fs"), t, "a", f"{step} / 2 - {ha}", "k * fs", "(k + 1) * fs", n_, levels=lv_, cx=cx, cz=cz, let=l, count=many, hide="top bottom left right" + more) for n_, lv_, more in ((6, NEAR, ""), (4, [1, 1], " back"))],
           bent_wall(r("k * fs"), r("k * fs + sill"), t, "a", ha, "k * fs", "k * fs + sill", 2, cx=cx, cz=cz, let=hole, count=many, hide="bottom left right"),
           bent_wall(r("k * fs + sill + oh"), r("(k + 1) * fs"), t, "a", ha, "k * fs + sill + oh", "(k + 1) * fs", 2, cx=cx, cz=cz, let=hole, count=many, hide="top left right"),
           bent_wall(r("k * fs"), r("(k + 1) * fs"), t, "0", 180, "k * fs", "(k + 1) * fs", 16, levels=FAR, cx=cx, cz=cz, let=dict(k="i"), count="ns", hide="back top bottom"),
           openings(lambda o: polar(f"{r('yo + oh / 2')} + {o}", "a", "yo", cx, cz), [0, "a", 0], many, hole)]
    if seen:
        out[5] = when_(seen, out[5])
        out.append(bent_wall(r("yo"), r("yo + oh"), t, "a", ha, "yo", "yo + oh", 2, cx=cx, cz=cz, let=hole, count=many, hide="top bottom left right", when=f"!({seen})"))
    return out


def flat_storeys(half, z, t, yaw, per, first=1, faces="1", cx="0", cz="0", last="ns"):
    """Straight faces with `per` openings in each storey from the storey `first` on: `half` wide to each side, `z` from the middle, turned by `yaw` (a sum of q, which face). Openings stand half a step aside in every other storey."""
    L = dict(q=f"floor(i / (({per}) + 1)) % ({faces})", k=f"floor(i / ((({per}) + 1) * ({faces}))) + {first}", e=f"i % (({per}) + 1)", hw=half, sp=f"2 * hw / ({per})", sh=f"(({per}) > 1 ? 0.12 : 0.2) * sp * (k % 2 == 0 ? 1 : -1)", x0=f"e == 0 ? -hw : -hw + (e - 0.5) * sp + sh + ow / 2", x1=f"e == ({per}) ? hw : -hw + (e + 0.5) * sp + sh - ow / 2")
    H = dict(q=f"floor(i / ({per})) % ({faces})", k=f"floor(i / (({per}) * ({faces}))) + {first}", e=f"i % ({per})", hw=half, sp=f"2 * hw / ({per})", sh=f"(({per}) > 1 ? 0.12 : 0.2) * sp * (k % 2 == 0 ? 1 : -1)", x="-hw + (e + 0.5) * sp + sh", yo="k * fs + sill")
    piers, holes_, off = f"(({per}) + 1) * ({faces}) * ({last} - {first})", f"({per}) * ({faces}) * ({last} - {first})", "q * 7.3"
    return [flat_wall("x0", "x1", "k * fs", "(k + 1) * fs", z, t, yaw, cx=cx, cz=cz, let=L, count=piers, off=off, hide="top bottom left right"),
            flat_wall("x - ow / 2", "x + ow / 2", "k * fs", "yo", z, t, yaw, cx=cx, cz=cz, let=H, count=holes_, off=off, hide="bottom left right"), flat_wall("x - ow / 2", "x + ow / 2", "yo + oh", "(k + 1) * fs", z, t, yaw, cx=cx, cz=cz, let=H, count=holes_, off=off, hide="top left right"),
            flat_wall(f"-({half})", half, "k * fs", "(k + 1) * fs", z, t, yaw, levels=FAR, cx=cx, cz=cz, let=dict(q=f"i % ({faces})", k=f"floor(i / ({faces})) + {first}"), count=f"({faces}) * ({last} - {first})", off=off, hide="back top bottom left right"),
            openings(lambda o: on_face("x", "yo", f"({z}) + {o}", yaw, cz, cx), [0, yaw, 0], holes_, H)]


def quoins(x, z, y0, y1, cx="0", cz="0", corners4=4, back=False):
    """Corner stones, long and short by turns, a finger proud of the walls."""
    n = f"clamp(round((({y1}) - ({y0})) / 0.38), 2, 36)"
    l = dict(q=f"i % {corners4}", j=f"floor(i / {corners4})", nq=n, ch=f"(({y1}) - ({y0})) / nq", a="(j + q) % 2 == 0 ? 0.62 + 0.1 * rand(i) : 0.36 + 0.06 * rand(i)", b="(j + q) % 2 == 0 ? 0.36 : 0.62", sx="q % 2 == 0 ? -1 : 1", sz="-1" if back else "q < 2 ? 1 : -1")
    return stone_(lambda m, lv, **k: box("a", "ch - 0.014", "b", [f"({cx}) + sx * (({x}) + 0.022 - a / 2)", f"({y0}) + j * ch", f"({cz}) + sz * (({z}) + 0.022 - b / 2)"], m, lv, **k), s=Q(), levels=NEAR, let=l, count=f"{corners4} * {n}", hide="bottom")


def gate_arch(hw, hs, z, deep, W, Hh, yaw="0", cx="0", cz="0", stones=11, ring_=0.42, when=None, y0="0"):
    """The head of an opening in a straight wall that leaves a gap of W by Hh from y0: the block that fills its corners, wedge stones of unequal length, jambs long and short."""
    at = lambda u, y, o: on_face(u, y, f"({z}) + {o}", yaw, cz, cx)
    half, nj = f"180 / {stones}", 5
    w0, w1 = f"tan({90 / stones:.5g}) * ({hw}) - 0.006", f"tan({90 / stones:.5g}) * (({hw}) + rl) - 0.006"
    k = dict(when=when) if when else {}
    return [stone_(lambda m, lv, **q: prism(deep, [[f"-({W}) / 2 - 0.03", -0.12], [f"({W}) / 2 + 0.03", -0.12], [f"({W}) / 2 + 0.03", f"({Hh}) + 0.03"], [f"-({W}) / 2 - 0.03", f"({Hh}) + 0.03"]], at("0", y0, f"-0.03 - ({deep}) / 2"), m, lv, **q), s=S(), turn=[0, yaw, 0], holes=[arch_line("0", "-0.02", hw, f"({hs}) + 0.02", 12)], **k),
            stone_(lambda m, lv, **q: prism(0.26, [[f"-({w0})", hw], [w0, hw], [w1, f"({hw}) + rl"], [f"-({w1})", f"({hw}) + rl"]], at("0", f"({y0}) + ({hs})", "-0.095"), m, lv, **q), s=Q(), levels=NEAR, let=dict(rl=f"{ring_} * (0.88 + 0.3 * rand(i * 3 + 2))"), count=stones, turn=[0, yaw, f"(i - {(stones - 1) / 2}) * {half}"], round=0.014, **k),
            stone_(lambda m, lv, **q: arch_ring(hw, hs, ring_, 0.26, at("0", y0, "-0.095"), m, lv, foot=False, n=12, **q), s=Q(), levels=[1, 1], turn=[0, yaw, 0], **k),
            stone_(lambda m, lv, **q: box("lg", f"({hs}) / {nj} - 0.012", 0.26, at(f"sd * (({hw}) + lg / 2)", f"({y0}) + floor(i / 2) * ({hs}) / {nj}", "-0.095"), m, lv, **q), s=Q(), levels=NEAR, let=dict(sd="i % 2 == 0 ? -1 : 1", lg=f"{ring_} * (floor(i / 2) % 2 == 0 ? 1.25 : 0.8) + 0.08 * rand(i)"), count=2 * nj, turn=[0, yaw, 0], round=0.016, **k)]


def rank(count, let, at, high=0.5, dry=0.3, thorns=0.35, when=None, levels=MID, wide=0.8, green="growth"):
    """Rank growth at the foot of old walls, out of photographed leaves: long and dry grass, brambles, weeds; `let` names where the i-th plant stands."""
    k = dict(levels=levels, **(dict(when=when) if when else {}))
    pic = lambda name, m, share, w, h, seed: card_(name, m, f"{w} * (0.75 + 0.5 * rand(i * 5 + {seed}))", f"{h} * (0.7 + 0.6 * rand(i * 5 + {seed + 1}))", f"round(({count}) * {share:.3f})", {kk: (v.replace("i *", f"(i + {seed * 100}) *") if isinstance(v, str) else v) for kk, v in let.items()}, at, ["6 * (rand(i * 3 + 2) - 0.5)", "360 * rand(i * 7 + 1)", 0], **k)
    g = 1 - thorns
    return [pic("wild_grass_1", green, g * (1 - dry) * 0.6, wide, high, 1), pic("wild_grass_2", green, g * (1 - dry) * 0.4, wide, high * 0.85, 2), pic("wild_grass_dry", "growth", g * dry * 0.8, wide, high * 0.95, 3), pic("wild_weeds", "growth", g * dry * 0.2 + 0.05, wide * 1.1, high * 1.5, 4),
            pic("wild_bramble_1", "growth", thorns * 0.55, wide * 1.15, high * 1.25, 5), pic("wild_bramble_2", "growth", thorns * 0.45, wide * 1.15, high * 1.2, 6)]


# ------------------------------------------------------------------ what crowns them
PT, PH, MH = 0.45, 1.0, 0.9  # parapet: thickness, height; height of a merlon on it
COPING = [["-0.05", 0], [f"{PT + 0.05}", 0], [f"{PT + 0.05}", 0.06], [f"{PT / 2}", 0.19], ["-0.05", 0.06]]  # of a merlon, seen from its end
round_cap = lambda ro: [[f"({ro}) + 0.05", 0], [f"({ro}) + 0.05", 0.06], [f"({ro}) - {PT / 2}", 0.19], [f"({ro}) - {PT + 0.05}", 0.06], [f"({ro}) - {PT + 0.05}", 0], [f"({ro}) + 0.05", 0]]
STEPS = lambda o, h: [["-0.15", 0], [f"0.12 * ({o})", 0], [f"0.30 * ({o})", f"0.10 * ({h})"], [f"0.34 * ({o})", f"0.29 * ({h})"], [f"0.52 * ({o})", f"0.33 * ({h})"], [f"0.66 * ({o})", f"0.44 * ({h})"], [f"0.69 * ({o})", f"0.62 * ({h})"], [f"0.86 * ({o})", f"0.66 * ({h})"], [o, f"0.78 * ({h})"], [o, h], ["-0.15", h]]  # three rounded steps
WEDGE = lambda o, h: [["0", 0], [f"0.25 * ({o})", 0], [o, f"0.72 * ({h})"], [o, h], ["0", h]]  # the same corbel from afar
worn = lambda i="i": f"({MH} * (0.94 + 0.09 * rand({i} * 3 + 1)))"  # no two merlons are of one height
broken = lambda i="i": f"(rand({i} * 5 + 2) < 0.09)"  # some have lost a corner, and their coping with it


def sector(points, a, wide, material, levels=MID, y=0, cx=0, cz=0, **k):
    """An outline (radius, y) turned about the tower's axis: `wide` degrees of it, their middle at azimuth `a`."""
    return lathe(points, [cx, y, cz], material, levels, sweep=wide, turn=[0, f"({a}) - 90 - ({wide}) / 2", 0], **k)


ring_wall = lambda r0, r1, ri, y0, y1: [[r0, y0], [r1, y1], [ri, y1], [ri, y0], [r0, y0]]


def fringe(half, r, at, n, yaw, **k):
    """The small arches between corbels as they look from afar: one plane with their outline."""
    low = [[f"-{half} - 0.01", 0], *arc("0", "0", r, 180, 0, 3), [f"{half} + 0.01", 0]]
    return stone_(lambda m, lv, **q: shell(len(low), [[x, y, 0] for x, y in low] + [[x, f"{r} + 0.14", 0] for x, _ in low], 0.05, at("0"), m, lv, **q), s=Q("_dark"), levels=[1, 1], flat=True, steps=1, count=n, turn=[0, yaw, 0], hide="back left right top bottom", **k)


def machicoles_round(rw, out, y, high, n, cx="0", cz="0"):
    """Corbels in three steps round a tower with small arches between them: what falls through the gaps between them lands at the wall's foot."""
    a, half = f"i * 360 / ({n})", f"3.1416 * (({rw}) + ({out})) / ({n})"
    r = f"({half} - 0.12)"
    return [*[stone_(lambda m, lv, **q: prism(0.26, shape(out, high), polar(rw, a, y, cx, cz), m, lv, **q), s=Q("_dark"), levels=lv_, count=n, turn=[0, f"{a} - 90", 0]) for shape, lv_ in ((STEPS, NEAR), (WEDGE, [1, 1]))],
            fringe(half, r, lambda o: polar(f"({rw}) + ({out}) + {o}", f"(i + 0.5) * 360 / ({n})", f"({y}) + ({high}) - {r} - 0.10", cx, cz), n, f"(i + 0.5) * 360 / ({n})"),
            *[stone_(lambda m, lv, **q: prism(0.24, [[f"-{half} - 0.01", 0], *arc("0", "0", r, 180, 0, na), [f"{half} + 0.01", 0], [f"{half} + 0.01", f"{r} + 0.14"], [f"-{half} - 0.01", f"{r} + 0.14"]], polar(f"({rw}) + ({out}) - 0.13", f"(i + 0.5) * 360 / ({n})", f"({y}) + ({high}) - {r} - 0.10", cx, cz), m, lv, **q), s=Q("_dark"), levels=lv_, count=n, turn=[0, f"(i + 0.5) * 360 / ({n})", 0]) for na, lv_ in ((6, NEAR),)]]


def machicoles_flat(half, z, out, y, high, n, yaw="0", faces="1", cx="0", cz="0"):
    """The same along straight faces, `n` gaps on each."""
    s, per = f"(2 * ({half}) - 0.26) / ({n})", f"(({n}) + 1)"
    r, L = f"({s} / 2 - 0.12)", dict(q=f"floor(i / {per}) % ({faces})", u=f"-({half}) + 0.13 + (i % {per}) * {s}")
    H = dict(q=f"floor(i / ({n})) % ({faces})", u=f"-({half}) + 0.13 + (i % ({n}) + 0.5) * {s}")
    return [*[stone_(lambda m, lv, **q: prism(0.26, shape(out, high), on_face("u", y, z, yaw, cz, cx), m, lv, **q), s=Q("_dark"), levels=lv_, let=L, count=f"{per} * ({faces})", turn=[0, f"({yaw}) - 90", 0]) for shape, lv_ in ((STEPS, NEAR), (WEDGE, [1, 1]))],
            fringe(f"{s} / 2", r, lambda o: on_face("u", f"({y}) + ({high}) - {r} - 0.10", f"({z}) + ({out}) + {o}", yaw, cz, cx), f"({n}) * ({faces})", yaw, let=H),
            *[stone_(lambda m, lv, **q: prism(0.24, [[f"-{s} / 2 - 0.01", 0], *arc("0", "0", r, 180, 0, na), [f"{s} / 2 + 0.01", 0], [f"{s} / 2 + 0.01", f"{r} + 0.14"], [f"-{s} / 2 - 0.01", f"{r} + 0.14"]], on_face("u", f"({y}) + ({high}) - {r} - 0.10", f"({z}) + ({out}) - 0.13", yaw, cz, cx), m, lv, **q), s=Q("_dark"), levels=lv_, let=H, count=f"({n}) * ({faces})", turn=[0, yaw, 0]) for na, lv_ in ((6, NEAR),)]]


def battlements_round(rp, y, n, cx="0", cz="0", share=0.68):
    """A round parapet from y up, its merlons with their coping. rp: its outer face."""
    a, s = f"i * 360 / ({n})", f"360 / ({n}) * {share}"
    half, chip = f"{s} / 2", "0.34 * brk"
    cs = ("-1", "-0.4", "0.4", "1")
    path = [[f"({rp}) * sin({c} * ({half}))", h_, f"({rp}) * cos({c} * ({half}))"] for h_, c in [*[("0", c) for c in cs], (f"hm * (1 - {chip} * sd1)", "-1"), (f"hm * (1 - 0.3 * {chip} * sd1)", "-0.4"), (f"hm * (1 - 0.3 * {chip} * (1 - sd1))", "0.4"), (f"hm * (1 - {chip} * (1 - sd1))", "1")]]
    pts = [[f"(({a}) + {c} * ({half})) * {T} / 45", v_] for v_ in ("0", "1.1") for c in cs]
    L = dict(hm=worn(), brk=broken(), sd1="rand(i * 11) < 0.5")
    return [stone_(lambda m, lv, **q: lathe(ring_wall(rp, rp, f"({rp}) - {PT}", f"({y}) - 0.2", f"({y}) + {PH}"), [cx, 0, cz], m, lv, **q), s=S("_dark"), levels=ALL, grain="x"), stone_(lambda m, lv, **q: lathe(round_cap(f"({rp}) - 0.01"), [cx, f"({y}) + {PH} - 0.05", cz], m, lv, **q), s=Q("_dark"), levels=NEAR),
            stone_(lambda m, lv, **q: shell(4, path, PT, [cx, f"({y}) + {PH} - 0.03", cz], m, lv, **q), s=S("_dark"), levels=NEAR, points=pts, let=L, count=n, turn=[0, a, 0], steps=1, hide="bottom"),
            stone_(lambda m, lv, **q: shell(2, [[f"({rp}) * sin({c} * ({half}))", h_, f"({rp}) * cos({c} * ({half}))"] for h_ in ("0", "hm + (brk ? 0 : 0.14)") for c in ("-1", "1")], PT, [cx, f"({y}) + {PH} - 0.03", cz], m, lv, **q), s=S("_dark"), levels=[1, 2], points=[[f"(({a}) + {c} * ({half})) * {T} / 45", v_] for v_ in ("0", "1.1") for c in ("-1", "1")], let=L, count=n, turn=[0, a, 0], steps=1, hide="bottom left right"),
            stone_(lambda m, lv, **q: sector(round_cap(rp), a, f"{s} + 2.2 / ({rp}) * 2", m, lv, y=f"({y}) + {PH} - 0.035 + {worn()}", cx=cx, cz=cz, **q), s=Q("_dark"), levels=NEAR, count=n, when=f"!{broken()}")]


def battlements_flat(half, z, y, n, yaw="0", faces="1", cx="0", cz="0", share=0.68, ends=True, inner=None):
    """A straight parapet from y up on faces turned by `yaw`, z from the middle to its outer face, `n` merlons, the first and the last at its ends. `inner`: half its length on the odd faces, which end against the others."""
    mw = f"(2 * ({half}) / (({n}) - {1 - share}) * {share})"
    hw = f"(({faces}) > 1 && q % 2 == 1 ? ({inner or half}) : ({half}))"
    L = dict(q=f"floor(i / ({n})) % ({faces})", u=f"(i % ({n}) / max(1, ({n}) - 1) - 0.5) * (2 * ({half}) - {mw})", hm=worn(), brk=broken(), s1="rand(i * 11) < 0.5")
    out = [[f"-{mw} / 2", 0], [f"{mw} / 2", 0], [f"{mw} / 2", "hm * (1 - 0.45 * brk * s1)"], [f"{mw} * 0.16", "hm * (1 - 0.12 * brk)"], [f"-{mw} * 0.16", "hm * (1 - 0.12 * brk)"], [f"-{mw} / 2", "hm * (1 - 0.45 * brk * (1 - s1))"]]
    return [stone_(lambda m, lv, **q: box(f"2 * {hw}", f"{PH} + 0.2", PT, on_face("0", f"({y}) - 0.2", f"({z}) - {PT / 2}", yaw, cz, cx), m, lv, **q), s=S("_dark"), levels=ALL, let=dict(q="i"), count=faces, turn=[0, yaw, 0], joined=True, grain="x", hide="bottom"),
            stone_(lambda m, lv, **q: prism(f"2 * {hw} + 0.06", COPING, on_face("0", f"({y}) + {PH} - 0.05", f"({z}) - {PT}", yaw, cz, cx), m, lv, **q), s=Q("_dark"), let=dict(q="i"), count=faces, turn=[0, f"({yaw}) - 90", 0]),
            stone_(lambda m, lv, **q: prism(PT, out, on_face("u", f"({y}) + {PH} + 0.05", f"({z}) - {PT / 2}", yaw, cz, cx), m, lv, **q), s=S("_dark"), levels=NEAR, let=L, count=f"({n}) * ({faces})", turn=[0, yaw, 0]), stone_(lambda m, lv, **q: box(mw, "hm + (brk ? 0.02 : 0.16)", PT, on_face("u", f"({y}) + {PH} - 0.02", f"({z}) - {PT / 2}", yaw, cz, cx), m, lv, **q), s=S("_dark"), levels=[1, 2], let=L, count=f"({n}) * ({faces})", turn=[0, yaw, 0], hide="bottom left right"),
            stone_(lambda m, lv, **q: prism(f"{mw} + 0.1", COPING, on_face("u", f"({y}) + {PH} + 0.045 + hm", f"({z}) - {PT}", yaw, cz, cx), m, lv, **q), s=Q("_dark"), levels=NEAR, let=L, count=f"({n}) * ({faces})", turn=[0, f"({yaw}) - 90", 0], when="!brk")]


string_round = lambda r, y, cx=0, cz=0: [stone_(lambda m, lv, **q: lathe([[f"({r}) + 0.02", f"({y}) - 0.24"], [f"({r}) + 0.15", f"({y}) - 0.06"], [f"({r}) - 0.05", f"({y}) + 0.07"]], [cx, 0, cz], m, lv, **q), s=Q("_dark"), levels=[1, 1]), stone_(lambda m, lv, **q: lathe([[f"({r}) - 0.05", f"({y}) - 0.24"], [f"({r}) + 0.02", f"({y}) - 0.24"], [f"({r}) + 0.10", f"({y}) - 0.12"], [f"({r}) + 0.15", f"({y}) - 0.09"], [f"({r}) + 0.15", f"({y}) - 0.03"], [f"({r}) - 0.05", f"({y}) + 0.07"]], [cx, 0, cz], m, lv, **q), s=Q("_dark"), levels=NEAR)]
string_flat = lambda x, z, y, cx=0, cz=0: stone_(lambda m, lv, **q: moulding([["-0.05", "-0.24"], ["0.02", "-0.24"], ["0.10", "-0.12"], ["0.15", "-0.09"], ["0.15", "-0.03"], ["-0.05", "0.07"]], x, z, m, lv, y, cz=cz, cx=cx, **q), s=Q("_dark"))


# ------------------------------------------------------------------ timber and iron
def lantern(at, count=None, let=None, face="0", **k):
    """An iron lantern on a bracket, for a wall that looks along `face`."""
    k = {**dict(count=count, let=let), **k}
    p = lambda o, y: [f"{at[0]} + ({o}) * sin({face})", f"{at[1]} + {y}", f"{at[2]} + ({o}) * cos({face})"]
    return [box(0.05, 0.22, 0.02, p("0.01", "0"), "iron_wrought", NEAR, turn=[0, face, 0], **k), box(0.03, 0.03, 0.26, p("0.13", "0.16"), "iron_wrought", NEAR, turn=[0, face, 0], **k), box(0.14, 0.2, 0.14, p("0.24", "-0.09"), "bulb_warm", NEAR, turn=[0, face, 0], taper=1.15, **k),
            box(0.19, 0.03, 0.19, p("0.24", "-0.12"), "iron_wrought", NEAR, turn=[0, face, 0], **k), cyl(0.15, 0.09, p("0.24", "0.11"), "iron_wrought", NEAR, top=0.02, **k)]


def leaf_of_planks(w, y0, y1, z, n, material="wood", t=0.07, straps=3, moves=None, x0="0", side=1, arch=None, levels=MID, each=None):
    """A leaf of a gate, from its hinge at x0 to the right (side 1) or to the left (-1): upright planks, iron straps with nails, ledges behind. `arch`: (half width, springing) of the arch it closes."""
    top = f"({y1})" if not arch else f"({arch[1]}) + sqrt(max(0.0004, pow({arch[0]}, 2) - pow(max(0, ({arch[0]}) - (i + ({'0' if side == 1 else '1'})) * ({w}) / {n} * 1), 2)))"
    k = dict(moves=moves) if moves else {}
    sx = "" if side == 1 else "-"
    out = []
    if arch:
        hw, hs = arch
        pts = [[0, y0], [f"{sx}({w})", y0], [f"{sx}({w})", f"({hs}) + ({hw})"], *[[f"{sx}({hw}) * {1 - math.cos(math.radians(a)):.4f}", f"({hs}) + ({hw}) * {math.sin(math.radians(a)):.4f}"] for a in (75, 60, 45, 30, 15, 0)]]
        out.append(prism(t, pts if side == 1 else pts[::-1], [x0, 0, z], material, levels, grain="y", **k))
        out.append(box(0.012, f"({hs}) + ({hw}) * sqrt(max(0.01, 1 - pow(1 - min(1, (i + 1) * ({w}) / {n} / ({hw})), 2))) - ({y0}) - 0.03", 0.004, [f"{x0} + {sx}(i + 1) * ({w}) / {n}", y0, f"{z} + {t / 2 + 0.001}"], "ebonised", NEAR, count=n - 1, hide="back top bottom", **k))
    else:
        out.append(box(w, f"({y1}) - ({y0})", t, [f"{x0} + {sx}({w}) / 2", y0, z], material, levels, grain="y", **k))
    hi = f"({arch[1]})" if arch else f"({y1})"
    sy = f"({y0}) + (i + 0.35) * ({hi} - ({y0})) / {straps}"
    return out + [box(f"0.88 * ({w})", 0.08, 0.014, [f"{x0} + {sx}0.44 * ({w})", sy, f"{z} + {t / 2 + 0.006}"], "iron_wrought", MID, count=straps, round=0.003, hide="back", **k),
                  box(0.032, 0.032, 0.02, [f"{x0} + {sx}({w}) * (0.08 + 0.15 * (i % 6))", f"({y0}) + (floor(i / 6) + 0.35) * ({hi} - ({y0})) / {straps} + 0.024", f"{z} + {t / 2 + 0.012}"], "iron_wrought", NEAR, count=6 * straps, taper=0.5, hide="back", **k)]


def chain(x, y0, y1, z, count=1, let=None, moves=None, r=0.016, link=0.13, levels=NEAR):
    """A hanging chain: links by turns across and along; from afar one bar."""
    n = f"clamp(floor((({y1}) - ({y0})) / {link * 0.78:.4f}), 2, 90)"
    k = dict(moves=moves) if moves else {}
    ring_ = [[f"{a:.4f}", f"{b:.4f}", 0] for a, b in [(0.034 * math.cos(math.radians(t)), (0.034 * math.sin(math.radians(t)) + (0.031 if 0 < t < 180 else -0.031 if 180 < t < 360 else 0))) for t in (0, 50, 90, 130, 180, 230, 270, 310, 360)]]
    return [tube(r / 1.6, ring_, [x, f"({y0}) + (floor(i / {count}) + 0.5) * (({y1}) - ({y0})) / ({n})", z], "iron_wrought", levels, count=f"{count} * ({n})", let=let, turn=[0, f"floor(i / {count}) % 2 * 90", 0], **k), box(0.035, f"({y1}) - ({y0})", 0.035, [x, y0, z], "iron_wrought", FROM_MID, count=count, let=let, hide="top bottom", **k)]


# ------------------------------------------------------------------ what every run needs at its corners
TH = "min(abs(turn), 150)"
T_ = f"min(tan({TH} / 2), 2.4)"  # how far the mitre of a corner runs on, for each metre from the line
UP = ("turn > 0.5", 1), ("turn < -0.5", -1)  # which side is the outer one: the front where the line turns to the left


def mitre(z, side, k):
    """A point of an outer corner, `z` from the line on the outer side. k: 0 where the straight ends, 1 on the mitre, 2 where the next one begins. Gives x, z."""
    return [("0", f"{side} * ({z})"), (f"({z}) * {T_}", f"{side} * ({z})"), (f"({z}) * sin({TH})", f"{side} * ({z}) * cos({TH})")][k]


def face(path, m, uv, levels=ALL, **k):
    """A flat piece of a wall's skin: four points, seen from its front left to right, below first."""
    return shell(2, path, 0.05, [0, 0, 0], m, levels, points=uv, steps=1, flat=True, hide="back left right top bottom", **k)


def wedge(z0, z1, y0, high, m, side=1, levels=ALL, when=None, **k):
    """What a band between z0 and z1 beside the line needs on the outside of a corner."""
    p = [mitre(z0, side, 0), mitre(z1, side, 0), mitre(z1, side, 1), mitre(z1, side, 2), mitre(z0, side, 2), mitre(z0, side, 1)]
    p = [[x, f"0 - ({z})"] for x, z in p]
    w = f"({UP[0][0] if side > 0 else UP[1][0]})" + (f" && ({when})" if when else "")
    return prism(high, p if side > 0 else p[::-1], [0, f"({y0}) + ({high}) / 2", 0], m, levels, turn=[-90, 0, 0], when=w, joined=True, **k)


def strips(line, m, side=1, inward=False, levels=ALL, when=None):
    """A skin all along a run, through points (height, distance from the line) from below up: its straights, and on the outside of the corners on to the mitre and back. Gives parts, corner."""
    parts, corner = [], []
    for (y0, z0), (y1, z1) in zip(line, line[1:]):
        far = f"sqrt(pow(({y1}) - ({y0}), 2) + pow(({z1}) - ({z0}), 2))"
        a, b = ("-len / 2", "len / 2") if (side > 0) != inward else ("len / 2", "-len / 2")
        w = dict(when=when) if when else {}
        parts.append(face([[a, y0, f"{side} * ({z0})"], [b, y0, f"{side} * ({z0})"], [a, y1, f"{side} * ({z1})"], [b, y1, f"{side} * ({z1})"]], m, [[a, y0], [b, y0], [a, f"({y0}) + {far}"], [b, f"({y0}) + {far}"]], levels, **w))
        turned = UP[0] if side > 0 else UP[1]
        for q in (0, 1):
            i, j = (q, q + 1) if (side > 0) != inward else (q + 1, q)
            P = lambda z, y, n: [mitre(z, side, n)[0], y, mitre(z, side, n)[1]]
            along = lambda z, n: {0: "0", 1: f"({z}) * {T_}" if q == 0 else f"0 - ({z}) * {T_}", 2: "0"}[n]
            corner.append(face([P(z0, y0, i), P(z0, y0, j), P(z1, y1, i), P(z1, y1, j)], m, [[along(z0, i), y0], [along(z0, j), y0], [along(z1, i), f"({y0}) + {far}"], [along(z1, j), f"({y0}) + {far}"]], levels, when=f"({turned[0]})" + (f" && ({when})" if when else "")))
    return parts, corner
