"""build.fortress: castles and forts. Drawn from the photographs in sheets/work/refs/<id>/. Usage: python3 tools/make.py fortress.py --only id --ways
What stands side by side fits: the same merlons (SPACING, two thirds of it stone), the same parapet (45 cm thick, 1 m high under merlons of 90 cm) and the same wall thickness."""
from monument_kit import *

RAD = 57.2958
SPACING = lambda d=2.4, when=None: length("mp", "Distância entre ameias", "Spacing of the merlons", d, 1.3, 3.2, step=0.05, when=when)
THICK = lambda d=1.4, lo=0.8, hi=3: length("t", "Espessura da parede", "Thickness of the wall", d, lo, hi, step=0.05)
PT, PH, MH = 0.45, 1.0, 0.9  # parapet: thickness, height; height of a merlon on it


# ------------------------------------------------------------------ round work. An azimuth of 0 is the front, 90 the right hand side
def sector(points, a, wide, material, levels=MID, y=0, cx=0, cz=0, **k):
    """An outline (radius, y) turned about the tower's axis: `wide` degrees of it, their middle at azimuth `a`."""
    return lathe(points, [cx, y, cz], material, levels, sweep=wide, turn=[0, f"({a}) - 90 - ({wide}) / 2", 0], **k)


def ring_wall(r0, r1, ri, y0, y1):
    """A round wall from y0 to y1, closed below and above: courses begin at its foot."""
    return [[r0, y0], [r1, y1], [ri, y1], [ri, y0], [r0, y0]]


def coursed(r0, r1, ri, y0, y1):
    """The same, and its courses go on from its neighbours': the texture is measured along the outline, so this one starts with a detour inside the wall that is as long as its foot stands high (in the 4 m of the castle stone)."""
    q = f"(({ri}) + 0.12)"
    s = f"min((({y0}) - ({r0}) + {q}) % 4 / 2 + 0.0005, ({y1}) - ({y0}) - 0.05)"
    return [[q, y0], [q, f"({y0}) + {s}"], [f"{q} - 0.002", y0], [r0, y0], [r1, y1], [ri, y1], [ri, y0]]


polar = lambda r, a, y: [f"({r}) * sin({a})", y, f"({r}) * cos({a})"]
lancet = lambda hw, hs: [[f"-({hw})", 0], [hw, 0], [hw, hs], [f"0.72 * ({hw})", f"({hs}) + 0.62 * ({hw})"], ["0", f"({hs}) + 1.25 * ({hw})"], [f"-0.72 * ({hw})", f"({hs}) + 0.62 * ({hw})"], [f"-({hw})", hs]]
cross = lambda a, b, high: [[f"-1.6 * ({a})", 0], [f"1.6 * ({a})", 0], [a, f"2.4 * ({a})"], [a, f"0.52 * ({high})"], [b, f"0.52 * ({high})"], [b, f"0.52 * ({high}) + 2 * ({a})"], [a, f"0.52 * ({high}) + 2 * ({a})"], [a, high], [f"-({a})", high], [f"-({a})", f"0.52 * ({high}) + 2 * ({a})"], [f"-({b})", f"0.52 * ({high}) + 2 * ({a})"], [f"-({b})", f"0.52 * ({high})"], [f"-({a})", f"0.52 * ({high})"], [f"-({a})", f"2.4 * ({a})"]]
lifted = lambda pts, dy: [[x, f"{y} + {dy}"] for x, y in pts]


def loops(at, turn, count, let):
    """The dressed block of an opening: a lancet window, or a slit with a cross; it fills the gap left in the wall. `at(out)`: its foot, so far before the wall."""
    block = [["-ow / 2 - 0.02", 0], ["ow / 2 + 0.02", 0], ["ow / 2 + 0.02", "oh"], ["-ow / 2 - 0.02", "oh"]]
    k = dict(let=let, count=count, turn=turn)
    return [prism(0.22, block, at("-0.095"), "trim", MID, holes=[lifted(lancet(0.15, "oh - 0.60"), 0.22)], when="opening == 0", **k), prism(0.22, block, at("-0.095"), "trim", MID, holes=[lifted(cross(0.055, 0.24, "oh - 0.4"), 0.2)], when="opening == 1", **k),
            prism(0.07, [["-0.27", 0.12], ["0.27", 0.12], *lifted(lancet(0.27, "oh - 0.60")[2:], 0.16)], at("0.03"), "trim", NEAR, holes=[lifted(lancet(0.20, "oh - 0.60"), 0.20)], when="opening == 0", **k),
            box("ow + 0.4", "oh + 0.4", 0.03, lift_at(at("-0.5"), -0.2), "ebonised", MID, hide="left right top bottom back", **k),
            box("ow - 0.1", 0.08, 0.30, lift_at(at("-0.09"), 0.12), "trim", NEAR, let=let, count=count, turn=turn, round=0.012)]


lift_at = lambda at, dy: [at[0], f"{at[1]} + {dy}", at[2]]


def spiral(cx, cz, top, turns):
    """A stair about its newel, `spt` steps to a storey, with a rail at its outer edge."""
    a = "360 / spt"
    wedge = [["0.03", "-0.09"], [f"rs * cos(0.56 * {a})", f"-rs * sin(0.56 * {a})"], ["rs", "0"], [f"rs * cos(0.56 * {a})", f"rs * sin(0.56 * {a})"], ["0.03", "0.09"]]
    ang, ang2 = f"(i + 0.5) * {a} + sa", f"(2 * i + 0.5) * {a} + sa"
    return [prism(0.17, wedge, [cx, "fl + (i + 1) * rise - 0.085", cz], "trim", NEAR, count=f"spt * ({turns})", turn=[-90, ang, 0]), cyl(0.12, f"{top} - fl", [cx, "fl", cz], "trim", NEAR),
            box(0.03, 0.92, 0.03, [f"({cx}) + (rs - 0.04) * cos({ang2})", "fl + (2 * i + 1) * rise", f"({cz}) - (rs - 0.04) * sin({ang2})"], "iron_black", NEAR, count=f"floor(spt * ({turns}) / 2)", hide="top bottom"),
            tube(0.02, [[f"(rs - 0.04) * cos({ang})", "0", f"-(rs - 0.04) * sin({ang})"], [f"(rs - 0.04) * cos({ang} + {a})", "rise", f"-(rs - 0.04) * sin({ang} + {a})"]], [cx, "fl + (i + 1) * rise + 0.92", cz], "iron_black", NEAR, count=f"spt * ({turns}) - 1", section="square")]


coping = [["-0.05", 0], [f"{PT + 0.05}", 0], [f"{PT + 0.05}", 0.06], [f"{PT / 2}", 0.19], ["-0.05", 0.06]]  # of a merlon, seen from its end
round_cap = lambda ro: [[f"({ro}) + 0.05", 0], [f"({ro}) + 0.05", 0.06], [f"({ro}) - {PT / 2}", 0.19], [f"({ro}) - {PT + 0.05}", 0.06], [f"({ro}) - {PT + 0.05}", 0], [f"({ro}) + 0.05", 0]]
CORBEL = [["-0.1", "yw - 1.12"], ["0.02", "yw - 1.12"], ["0.17", "yw - 1.02"], ["0.19", "yw - 0.84"], ["0.36", "yw - 0.74"], ["0.41", "yw - 0.56"], ["0.41", "yw - 0.48"], ["-0.1", "yw - 0.48"]]  # two rolls
worn = lambda i="i": f"({MH} * (0.93 + 0.10 * rand({i} * 3 + 1)))"  # no two merlons are of one height

# ------------------------------------------------------------------ tower, round or square
RO, SQ = "form == 0", "form == 1"
Ry = lambda y: f"(rb - 0.012 * ({y}))"  # it thins a little upwards
DOOR = [["-dr - 0.32", 0], ["dr + 0.32", 0], ["dr + 0.32", "yd"], ["-dr - 0.32", "yd"]]
flat_ = "back top bottom left right"


def round_tower():
    hole = dict(k="floor(i / slits) + 1", a="(i % slits) * 360 / slits", yo="k * fs + 0.34 * fs", r=Ry("yo"))
    strip = dict(k="floor(i / slits)", a="(i % slits) * 360 / slits", y0="k == 0 ? yd : k * fs + 0.34 * fs + oh", y1="k == ns - 1 ? yw : (k + 1) * fs + 0.34 * fs")
    openings, half_ = "slits * (ns - 1)", "atan2(ow / 2, rb)"
    return [
        # the foot, open at the door; the wall with the door in it; over it one piece from opening to opening, and strips between the openings that stand above one another
        sector([["rb + 0.2", 0], ["rb + 0.17", 0.8], [f"{Ry(1.0)} + 0.004", 0.97], ["rb - 0.4", 0.97], ["rb - 0.4", 0], ["rb + 0.2", 0]], "180", "360 - 2 * da", "foot", MID, grain="x", fit=True),
        sector(coursed(Ry(0), Ry("yd"), "ri", "0", "yd"), "180", "360 - 2 * da", "stone", MID, grain="x", fit=True),
        sector(coursed(Ry("yd"), Ry("yw"), "ri", "yd", "yw"), "(i + 0.5) * 360 / slits", f"360 / slits - 2 * {half_}", "stone", MID, count="slits", grain="x", fit=True),
        sector(coursed(Ry("y0"), Ry("y1"), "ri", "y0", "y1"), "a", f"2 * {half_}", "stone", MID, let=strip, count="slits * ns", grain="x", fit=True),
        loops(lambda out: polar(f"r + {out}", "a", "yo"), [0, "a", 0], openings, hole),
        prism(0.62, DOOR, [0, 0, "rb - 0.24"], "trim", MID, holes=[arch_line("0", "fl - 0.02", "dr", "dh", 12)]), arch_ring("dr + 0.02", "dh", 0.13, 0.09, [0, "fl", "rb + 0.10"], "trim", NEAR, foot=False, n=12),
        cyl("rb", "yw", [0, 0, 0], "stone", FAR, top=Ry("yw"), grain="x"), cyl("rb + 0.2", 0.9, [0, 0, 0], "foot", FAR, top="rb + 0.1", grain="x"),
        box(0.4, "oh * 0.66", 0.1, polar("r", "a", "yo + 0.2"), "ebonised", FAR, let=hole, count=openings, turn=[0, "a", 0], hide=flat_), box("2 * dr", "dh + 0.7 * dr", 0.1, [0, "fl", "rb + 0.2"], "wood", FAR, hide=flat_)]


def round_top():
    """String course, parapet and merlons on the round tower; corbels under them when they are asked for."""
    a, s = "i * 360 / nm", f"mw / rp * {RAD}"
    return [lathe([["rt - 0.05", "yw - 0.44"], ["rt + 0.02", "yw - 0.44"], ["rp + 0.05", "yw - 0.32"], ["rp + 0.10", "yw - 0.29"], ["rp + 0.10", "yw - 0.24"], ["rp", "yw - 0.16"]], [0, 0, 0], "trim", MID, when="!corbels"),
            lathe(ring_wall("rp", "rp", f"rp - {PT}", "yw - 0.2", f"yw + {PH}"), [0, 0, 0], "stone", ALL, grain="x"), lathe(round_cap("rp - 0.02"), [0, f"yw + {PH} - 0.05", 0], "trim", MID),
            sector(ring_wall("rp", "rp", f"rp - {PT}", 0, worn()), a, s, "stone", ALL, y=f"yw + {PH} + 0.06", count="nm", grain="x"), sector(round_cap("rp"), a, f"(mw + 0.1) / rp * {RAD}", "trim", MID, y=f"yw + {PH} + 0.05 + {worn()}", count="nm"),
            prism(0.26, CORBEL, polar("rt", "i * 360 / nc", 0), "trim", MID, count="corbels ? nc : 0", turn=[0, "i * 360 / nc - 90", 0]), lathe(ring_wall("rp + 0.02", "rp + 0.02", "rt - 0.1", "yw - 0.5", "yw - 0.18"), [0, 0, 0], "trim", MID, when="corbels")]


def square_tower():
    band = dict(q="i % 4", k="floor(i / 4)", y0="k == 0 ? yd : k * fs + 0.34 * fs + oh", y1="k == ns - 1 ? yw : (k + 1) * fs + 0.34 * fs", lw="q % 2 == 0 ? 2 * rb : 2 * ri")
    slot = dict(e="ks + 1", f="floor(i / (4 * e)) + 1", q="floor(i / e) % 4", j="i % e", yo="f * fs + 0.34 * fs", lw="q % 2 == 0 ? 2 * rb : 2 * ri", sp="2 * rb / (ks + 1)", x0="j == 0 ? -lw / 2 : -rb + j * sp + ow / 2", x1="j == ks ? lw / 2 : -rb + (j + 1) * sp - ow / 2")
    hole = dict(f="floor(i / (4 * ks)) + 1", q="floor(i / ks) % 4", yo="f * fs + 0.34 * fs", u="-rb + (i % ks + 1) * 2 * rb / (ks + 1)")
    e, W, wall_ = "(dr + 0.3)", "(rb + 0.2)", dict(joined=True, grain="x")
    openings = "4 * ks * (ns - 1)"
    return [
        part("tube", "foot", MID, [0, 0, 0], points=[[0, 0], ["-0.03", 0.8], ["-0.196", 0.97], ["-0.75", 0.97], ["-0.75", 0]], path=[[e, 0, W], [W, 0, W], [W, 0, f"-{W}"], [f"-{W}", 0, f"-{W}"], [f"-{W}", 0, W], [f"-{e}", 0, W]]),
        box("rb - dr - 0.3", "yd", "t_", ["(i == 0 ? -1 : 1) * (rb + dr + 0.3) / 2", 0, "rb - t_ / 2"], "stone", MID, count=2, hide="bottom", **wall_),
        box("i == 1 ? 2 * rb : 2 * ri", "yd", "t_", on_face(0, 0, "rb - t_ / 2", "(i + 1) * 90"), "stone", MID, count=3, turn=[0, "(i + 1) * 90", 0], hide="bottom", **wall_),
        box("lw", "y1 - y0", "t_", on_face(0, "y0", "rb - t_ / 2", "q * 90"), "stone", MID, let=band, count="4 * ns", turn=[0, "q * 90", 0], **wall_),
        box("x1 - x0", "oh", "t_", on_face("(x0 + x1) / 2", "yo", "rb - t_ / 2", "q * 90"), "stone", MID, let=slot, count="4 * (ks + 1) * (ns - 1)", turn=[0, "q * 90", 0], hide="top bottom", **wall_),
        loops(lambda out: on_face("u", "yo", f"rb + {out}", "q * 90"), [0, "q * 90", 0], openings, hole),
        prism(0.62, DOOR, [0, 0, "rb - 0.24"], "trim", MID, holes=[arch_line("0", "fl - 0.02", "dr", "dh", 12)]), arch_ring("dr + 0.02", "dh", 0.13, 0.09, [0, "fl", "rb + 0.10"], "trim", NEAR, foot=False, n=12),
        # corner stones, long and short by turns
        box("j % 2 == 0 ? 0.62 : 0.40", "ch - 0.028", "j % 2 == 0 ? 0.40 : 0.62", ["(q % 2 == 0 ? -1 : 1) * (rb + 0.035 - (j % 2 == 0 ? 0.31 : 0.20))", "1.06 + j * ch", "(q < 2 ? 1 : -1) * (rb + 0.035 - (j % 2 == 0 ? 0.20 : 0.31))"], "trim", NEAR, let=dict(q="i % 4", j="floor(i / 4)", ch="(yw - 1.6) / nq"), count="4 * nq", hide="top bottom"),
        box("2 * rb", "yw", "2 * rb", [0, 0, 0], "stone", FAR, hide="bottom", **wall_), box("2 * rb + 0.4", 0.85, "2 * rb + 0.4", [0, 0, 0], "foot", FAR, hide="bottom", **wall_),
        box(0.4, "oh * 0.66", 0.1, on_face("u", "yo + 0.2", "rb", "q * 90"), "ebonised", FAR, let=hole, count=openings, turn=[0, "q * 90", 0], hide=flat_), box("2 * dr", "dh + 0.7 * dr", 0.1, [0, "fl", "rb + 0.2"], "wood", FAR, hide=flat_)]


def square_top():
    m = dict(q="floor(i / (nk + 1))", u="(i % (nk + 1) / nk - 0.5) * (2 * rp - mw)")
    many = dict(let=m, count="4 * (nk + 1)")
    return [cornice("yw - 0.5", 0.32, "rp - rt + 0.1", "rt", "rt", "trim", when="!corbels"),
            box(f"i % 2 == 0 ? 2 * rp : 2 * rp - {2 * PT}", f"{PH} + 0.2", PT, on_face(0, "yw - 0.2", f"rp - {PT / 2}", "i * 90"), "stone", ALL, count=4, turn=[0, "i * 90", 0], joined=True, grain="x"),
            moulding([[0.03, 0], [0.03, 0.05], [f"-{PT / 2}", 0.12], [f"-{PT + 0.03}", 0.05], [f"-{PT + 0.03}", 0]], "rp", "rp", "trim", MID, f"yw + {PH} - 0.03"),
            box("mw", worn(), PT, on_face("u", f"yw + {PH} + 0.05", f"rp - {PT / 2}", "q * 90"), "stone", ALL, turn=[0, "q * 90", 0], joined=True, grain="x", hide="bottom", **many),
            prism("mw + 0.1", coping, on_face("u", f"yw + {PH} + 0.045 + {worn()}", f"rp - {PT}", "q * 90"), "trim", MID, turn=[0, "q * 90 - 90", 0], **many),
            prism(0.26, CORBEL, on_face("((i % nd) / (nd - 1) - 0.5) * (2 * rt - 0.3)", 0, "rt", "floor(i / nd) * 90"), "trim", MID, count="corbels ? 4 * nd : 0", turn=[0, "floor(i / nd) * 90 - 90", 0]), box("2 * rp + 0.04", 0.32, "2 * rp + 0.04", [0, "yw - 0.5", 0], "trim", MID, when="corbels")]


def insides():
    """Floors of boards on beams, the stair in its corner, the wall walk, the door."""
    hole = [arc("xs", "-zs", "rs + 0.05", 0, 337.5, 15)]
    plans = ((arc("0", "0", "ri + 0.06", 0, 345, 23), RO), ([[f"{a} * (ri + 0.06)", f"{b} * (ri + 0.06)"] for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], SQ))
    out = []
    for pts, w in plans:
        out += [prism(0.09, pts, [0, "(i + 1) * fs - 0.045", 0], "wood", NEAR, count="nfl - (top == 1 ? 0 : 1)", turn=[-90, 0, 0], holes=hole, when=w), prism(0.3, pts, [0, "yw - 0.15", 0], "stone", MID, turn=[-90, 0, 0], holes=hole, when=f"({w}) && top != 1"), upright(pts, "fl", [0, 0, 0], "trim", MID, when=w)]
    return out + [
        box(0.2, 0.26, "2 * sqrt(max(0.05, pow(ri + 0.1, 2) - (form == 0 ? pow(x, 2) : 0)))", ["x", "(floor(i / 4) + 1) * fs - 0.35", 0], "wood", NEAR, let=dict(x="ri * (-0.72 + 0.36 * (i % 4))"), count="4 * (nfl - (top == 1 ? 0 : 1))", hide="front back", when="abs(x - xs) > rs + 0.12"),
        spiral("xs", "zs", "nfl * fs + (top == 1 ? 1 : 0.9)", "nfl"),
        prism(0.08, arch_line("0", "0.0", "dr - 0.012", "dh", 12), [0, "fl", "rb - 0.46"], "wood", MID, moves="door", grain="y"),
        box(0.01, "dh + 0.86 * sqrt(max(0.01, dr * dr - pow(abs(i - 2) * 0.33 * dr, 2))) - 0.04", 0.004, ["(i - 2) * 0.33 * dr", "fl + 0.02", "rb - 0.4185"], "ebonised", NEAR, count=5, moves="door", hide="back top bottom"),
        box("1.55 * dr", 0.075, 0.014, ["-0.2 * dr", "fl + (i == 0 ? 0.25 : 0.9) * dh", "rb - 0.412"], "iron_black", NEAR, count=2, moves="door", round=0.003), cyl(0.05, 0.03, ["0.66 * dr", "fl + 1.0", "rb - 0.405"], "iron_black", NEAR, moves="door", turn=[90, 0, 0]),
        box("2 * dr + 0.9", "fl * 0.55", 0.45, [0, 0, "rb + 0.4"], "trim", MID, round=0.02, hide="bottom")]


def turret():
    """The head of the stair: a small round house on the wall walk, open towards the middle, with a stone cap."""
    r, at = "(rs + 0.30)", dict(cx="xs", cz="zs")
    return [sector(ring_wall(r, r, "rs + 0.04", 0, 2.0), "ta", "280", "stone", MID, y="yw", grain="x", **at), lathe(ring_wall(r, r, "rs + 0.04", 2.0, 2.98), ["xs", "yw", "zs"], "stone", MID, grain="x"),
            lathe([[f"{r} - 0.02", 2.88], [f"{r} + 0.07", 2.96], [f"{r} + 0.07", 3.02], [f"{r} - 0.02", 3.07], [0.10, 3.46], [0, 3.5]], ["xs", "yw", "zs"], "trim", MID),
            lathe([[0.42, 0], [0.42, 0.5], [0.36, 0.56], [0.36, 2.55], [0.44, 2.62], [0.44, 2.76], [0.36, 2.82], [0.36, 3.12], [0.42, 3.16], [0.42, 3.26], [0.22, 3.26], [0.22, 2.5], [0, 2.5]], polar("rp - 0.95", "ta - 70", "yw"), "trim", MID), cyl(0.38, 3.26, polar("rp - 0.95", "ta - 70", "yw"), "trim", FAR),
            cyl(r, 2.98, ["xs", "yw", "zs"], "stone", FAR), cyl(f"{r} + 0.05", 0.5, ["xs", "yw + 2.95", "zs"], "trim", FAR, top=0.1)]


def cone(y, re, square):
    """A steep roof of plain tiles in courses, each a little over the one below, with a kick at the eaves; a lead cap and a spike."""
    r = lambda s: f"(({re}) * (1 - ({s})) + 0.035 * hr * (pow(1 - ({s}), 7) - (1 - ({s}))) + 0.05)"
    n = "max(6, round(hr / 0.62))"
    f = dict(nr=n, s0="i / nr * 0.97", s1="(i + 1) / nr * 0.97", r0=r("s0") + " + 0.025", r1=r("s1"))
    at, k = [0, f"{y} + s0 * hr", 0], dict(let=f, count=n, grain="x")
    if square:
        body = [box("2 * r0", "(s1 - s0) * hr + 0.02", "2 * r0", at, "tiles", MID, taper="r1 / r0", turn=[180, 0, 0], **k), box(f"2 * ({re})", "hr", f"2 * ({re})", [0, y, 0], "tiles", FAR, taper=0.04, turn=[180, 0, 0], grain="x")]
    else:
        body = [cyl("r0", "(s1 - s0) * hr + 0.02", at, "tiles", MID, top="r1", **k), cyl(re, "hr", [0, y, 0], "tiles", FAR, top=0.1, grain="x")]
    return body + [lathe([[0.30, 0], [0.24, 0.14], [0.10, 0.42], [0.05, 0.5]], [0, f"{y} + 0.945 * hr", 0], "lead_sheets", MID), cyl(0.022, 0.85, [0, f"{y} + hr", 0], "iron_black", ALL, top=0.012), ball(0.07, [0, f"{y} + hr + 0.3", 0], "iron_black", NEAR)]


tower_round = recipe("tower_round", "Castle tower", M + "towers of 6 to 14 m across and 12 to 35 m high, walls of 1.20 to 3 m, storeys of 3.50 to 5 m, merlons of 1 to 2 m with gaps of 60 to 90 cm, slits of 5 to 15 cm outside", ["w", "h", "w"],
    [length("w", "Largura", "Width", 9.4, 4.6, 16, "r"), H_(19.5, 9, 40), choice("form", "Planta", "Plan", "round", ("round", "Redonda", "Round"), ("square", "Quadrada", "Square")),
     choice("top", "Topo", "Top", "battlements", ("battlements", "Ameias", "Battlements"), ("roof", "Telhado cônico", "Pointed roof"), ("both", "Ameias e telhado", "Battlements and roof")),
     choice("opening", "Aberturas", "Openings", "lancet", ("lancet", "Janelas estreitas", "Narrow windows"), ("cross", "Seteiras em cruz", "Slits with a cross")), count("slits", "Aberturas por andar", "Openings on each storey", 5, 3, 8, RO),
     THICK(), SPACING(2.4, "top != 1"), switch("corbels", "Parapeito sobre mísulas", "Parapet on corbels", False, "top != 1"), switch("turret", "Torrinha da escada e chaminé", "Stair turret and chimney", True, "top == 0"),
     STONE("castle_green"), STONE("dressed_green", "Cantaria", "Dressed stone", "trim"), STONE("castle_wet", "Pedra do pé", "Stone of the foot", "foot"), stuff("tiles", "Telhas", "Tiles", "tile_plain_old", "roofing clay", "top > 0"), stuff("wood", "Porta e pisos", "Door and floors", "oak_smoked", "wood")],
    [when_(RO, round_tower()), when_(RO + " && top != 1", round_top()), when_(SQ, square_tower()), when_(SQ + " && top != 1", square_top()), insides(), when_("top == 0 && turret", turret()),
     when_("top == 1 && form == 0", [lathe([["rt - 0.05", "yw - 0.42"], ["rt + 0.02", "yw - 0.42"], ["rt + 0.12", "yw - 0.26"], ["rt + 0.24", "yw - 0.16"], ["rt + 0.24", "yw"], ["rt - 0.3", "yw"]], [0, 0, 0], "trim", MID), cone("yw", "rt + 0.42", False)]),
     when_("top == 1 && form == 1", [cornice("yw - 0.42", 0.42, 0.24, "rt", "rt", "trim"), cone("yw", "rt + 0.42", True)]),
     when_("top == 2 && form == 0", [lathe(ring_wall("rd", "rd", "rd - 0.4", "yw", "yw + 1.75"), [0, 0, 0], "stone", ALL, grain="x"), cone("yw + 1.7", "rd + 0.32", False)]),
     when_("top == 2 && form == 1", [box("2 * rd", 1.75, "2 * rd", [0, "yw", 0], "stone", ALL, joined=True, grain="x", hide="bottom top"), cone("yw + 1.7", "rd + 0.32", True)])],
    dict(mar="corbels && top != 1 ? 0.5 : 0.2", rb="w / 2 - mar", fl="0.2", hr="top == 0 ? 1 : min(0.70 * w, 0.40 * h, h - 6.95)", above=f"top == 0 ? (turret ? 3.5 : {PH + MH * 1.03 + 0.24}) : top == 1 ? hr + 0.85 : hr + 2.55", yw="h - above",
         rt="form == 0 ? rb - 0.012 * yw : rb", rp="rt + (corbels ? 0.42 : 0.15)", t_="min(t, 0.36 * rb)", ri="rt - t_", ns="max(1, round(yw / 4.1))", fs="yw / ns", nfl="top == 1 ? ns - 1 : ns", dr="clamp(0.075 * w, 0.5, 0.75)", dh="1.55", yd="fl + dh + dr + 0.42", da="atan2(dr + 0.3, rb)",
         ow="0.60", oh="clamp(0.42 * fs, 1.4, 1.95)", ks="w < 7.5 ? 1 : 2", nq="clamp(round((yw - 1.6) / 0.36), 2, 52)", nk="max(1, round(2 * rp / mp - 0.68))", nm="max(5, round(6.2832 * rp / mp))", mw="form == 0 ? 6.2832 * rp / nm * 0.68 : 2 * rp / (nk + 0.68) * 0.68", nc="max(12, round(6.2832 * rt / 0.72))", nd="ceil(nc / 4)",
         rs="clamp(0.36 * ri, 0.62, 1.05)", spt="max(12, round(fs / 0.2))", rise="(fs * nfl - fl) / max(1, spt * nfl)", ta="form == 1 ? 135 : 360 / slits * (floor(130 * slits / 360) + 0.5)", ds="form == 1 ? 1.4142 * (ri - rs - 0.03) : ri - rs - 0.03", xs="ds * sin(ta)", zs="ds * cos(ta)", sa="270 - ta", rd=f"max(ri + 0.05, rp - {PT} - 0.95)"),
    moving=[dict(id="door", name=two("Porta", "Door"), kind="hinge", axis=[0, 1, 0], at=["-dr", 0, "rb - 0.46"], open=95, seconds=1.6)],
    anchors=[anchor("door", "stand", [0, 0, "w / 2 + 0.6"], 180), anchor("walk", "stand", [0, "yw", "rt - 0.9"], 0, when="top != 1")],
    facts=[fact("floors", "Andares", "Storeys", "ns"), fact("walk", "Altura do caminho de ronda", "Height of the wall walk", "yw", "m", when="top != 1"), fact("merlons", "Ameias", "Merlons", "form == 0 ? nm : 4 * nk", when="top != 1")],
    over=1.1, loose=True)  # the foot of the square one is a swept outline, which the checker counts on every side of its path; its stone stays in the box

save(tower_round)
