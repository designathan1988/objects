"""How a broad-leaved tree grows: a trunk that is never quite straight opens into a few thick limbs; branches leave each limb by turns to one side and the other; twigs leave each branch by turns; and the leaves
stand in layers on the twigs. So its wood is seen where it is seen in nature: from below, through the gaps, and as the lines that carry every tuft. All of it is formulas of the recipe: a child finds its start on
its parent with the parent's own formulas, and a crown that is dragged wider or higher is grown again, with leaves of the same size.
Drawn after trees that were scanned and modelled from life (Poly Haven, CC0: jacaranda_tree, tree_small_02, island_tree_01 to 03)."""
from types import SimpleNamespace
from lib import *
from tree_kit import leaves
from crown_kit import aimed, arched, boughs, fir_bough, fringe, grown, head, plate, skirt

chance = lambda k, a=0, b=1: f"({a} + ({b} - ({a})) * rand({k}))"
bow = lambda a, g, b, t: f"((1 - {t}) * (1 - {t}) * {a} + 2 * {t} * (1 - {t}) * {g} + {t} * {t} * {b})"  # a point of a curve from a to b, drawn towards g
slope = lambda a, g, b, t: f"((1 - {t}) * ({g} - {a}) + {t} * ({b} - {g}))"  # which way it goes there
AXIS = ("sa_ * ce_", "se_", "ca_ * ce_")
LAYERS = {
    "plate": ([plate(3), plate(11)], [plate(5, 4, 1, bent=False, size=0.62), plate(17, 4, 1, bent=False, size=0.62)]),
    "full": ([plate(19, 7, 6, size=0.56, lift=34), plate(23, 7, 6, size=0.56, lift=34)], [plate(29, 4, 3, bent=False, size=0.68, lift=34), plate(31, 4, 3, bent=False, size=0.68, lift=34)]),
    "airy": ([plate(37, 5, 2, size=0.56), plate(41, 5, 2, size=0.56)], [plate(43, 3, 1, bent=False, size=0.66), plate(47, 3, 1, bent=False, size=0.66)]),
    "fringe": ([fringe(53), fringe(59)], [fringe(61, 4, rows=3, wide=0.62), fringe(67, 4, rows=3, wide=0.62)]),
    "fir": ([fir_bough(73), fir_bough(79)], [fir_bough(83, 2, 3, bent=False), fir_bough(89, 2, 3, bent=False)]),
    "flat": ([fir_bough(97, 4, 0), fir_bough(101, 4, 0)], [fir_bough(103, 2, 0, bent=False), fir_bough(107, 2, 0, bent=False)])}


def limbed(leaf, *, thick=0.013, flare=1.45, belly=0, roots=4, sprawl=1, crooked=0.032, into=0.50, limbs=(4, 0.45, 8), rise=(-0.15, 0.72), arch=0.45, inner=0.60, share=0.62, snake=0.05,
           per=6, fork=46, lift=10, spread=0.56, crown=0.40, low=-0.6, full=1.0, twigs=4, card=(0.36, 0.17, 0.03, 1.9), layer="plate", droop=-6, tilt=30, size=None, high="h", first=None, more=None, hanging=False,
           bare=None, bloom=None, blossom=None, fruit=None, naked=False, others=0, stout=(0.22, 0.56, 0.18), leafless=False):
    """Gives (let, parts). The recipe has h, w, bole, age, dense, lean and the materials leaf, bark (and flower).
    trunk: `thick` its radius for each metre of height and crown, `flare` of its foot, `belly` of a swollen one, `roots` and their `sprawl`, `crooked` how far it wanders (share of the height), `into` how far up the crown it runs;
    limbs: `limbs` (least, more for each metre of the crown's radius, most), `rise` how high the lowest and the highest end (-1 to 1 of the crown), `arch` under 0.5 they spread and then climb, over it they climb and then spread, `inner` how far
    out they come, `share` of the trunk's radius, `snake` how much they wind;
    branches: `per` limb, `fork` the angle at which they leave it, `lift` how much they turn up, `spread` how long they are for the crown's radius;
    crown: `crown` where it is widest, `low` how far under that branches go, `full` over 1 for a flat top and straight sides;
    leaves: `leaf` the picture, `twigs` on a branch, `card` a twig's length (for the crown's radius up to 0.90 m, for each metre of it, for each metre of its height, most), `layer` how they stand (LAYERS), `droop` and `tilt` how the twigs
    lie (degrees); `hanging`: its twigs hang down in strands;
    season: `bare` and `bloom`, tests; `naked`: always bare; `blossom` (picture, the share of the twigs it takes: a formula of v, the height in the crown); `fruit` (material, radius, how many);
    `stout`: what is left of a limb's thickness at its end, how thick a branch is for its limb, what is left of it at its end; `leafless`: `more` gives the leaves; `others`: how many parts `more` and `fruit` add; `more`: a function that is given the formulas of the trunk (tx, tz, tr at a height) and of a limb, and gives what else grows on them."""
    let = dict(**(first or {}), ht=high, bo="min(bole, 0.6 * ht)", cr="w / 2", tall="ht - bo", cs=f"min({card[3]}, 0.40 * tall, 0.6 * cr, {card[0]} * min(1, cr / 0.9) + {card[1]} * cr + {card[2]} * tall)", r0=f"min({thick} * (ht + 0.8 * w) * (0.5 + age), 0.15 * w)", off="tan(lean) * ht",
               yt=f"bo + {into} * tall", p1="360 * rand(1)", p2="360 * rand(2)", wa=f"min({crooked} * (0.6 + 0.8 * age) * ht, 0.10 * w)", yb=f"bo + tall * {crown}", up_="max(0.1, ht - yb - 0.62 * cs)", dn=f"max(0.1, {-low} * (yb - bo) + 0.1 * cs)", rin="cr - 0.75 * cs", cx="off * 0.75",
               mm=f"clamp(round({limbs[0]} + {limbs[1]} * cr + age), 3, {limbs[2]})", nt=f"(mm + 1) * {per}", a0="360 * rand(3)", fine="min(0.004, 0.012 * cr)")
    wave = lambda y, p, q: f"(sin(({y}) / ht * 250 + {p}) - sin({p}) + 0.45 * sin(({y}) / ht * 640 + {q}) - 0.45 * sin({q}))"
    tx, tz = lambda y: f"(off * ({y}) / ht + wa * {wave(y, 'p1', 'p2')})", lambda y: f"(wa * {wave(y, 'p2', 'p1')})"
    tr = lambda y: f"(r0 * (1 - 0.20 * min({y}, bo) / bo - 0.46 * max(0, {y} - bo) / (yt - bo)" + (f" + {belly} * sin(180 * min(1, ({y}) / (1.1 * bo)))" if belly else "") + "))"
    ys = ["0 - 0.05", "0.20 * r0", "min(1.1 * r0, 0.2 * bo)", "0.30 * bo", "0.55 * bo", "0.80 * bo", "bo", "bo + 0.33 * (yt - bo)", "bo + 0.66 * (yt - bo)", "yt"]
    parts = [grown([[tx(y) if n > 1 else "0", y, tz(y) if n > 1 else "0"] for n, y in enumerate(ys)], [f"r0 * {1 + 1.15 * (flare - 1):.3f}", f"r0 * {1 + 0.62 * (flare - 1):.3f}", f"{1 + 0.16 * (flare - 1):.3f} * {tr(ys[2])}", *(tr(y) for y in ys[3:])], "bark", ALL, around=14, steps=2, hide="bottom")]
    if roots:  # they run out of the foot low down and sink into the ground
        run = lambda k: (f"sin(aa + bend_ * {k}) * r0 * ", f"cos(aa + bend_ * {k}) * r0 * ")
        parts.append(grown([[run(k)[0] + str(d), f"r0 * {y}", run(k)[1] + str(d)] for k, d, y in ((0, 0.55, 0.62), (0, 0.98, 0.30), (0.5, 1.45, 0.08))] + [["sin(aa + bend_) * ro", "0 - 0.16 * r0 - 0.03", "cos(aa + bend_) * ro"]], ["r0 * 0.40", "r0 * 0.33", "r0 * 0.21", "r0 * 0.07"], "bark", MID, f"{roots} + round(2 * age)",
                           dict(aa=f"a0 + 360 * (i + 0.6 * rand(i + 20)) / ({roots} + round(2 * age))", bend_="50 * (rand(i + 21) - 0.5)", ro=f"min(r0 * ({flare} + {sprawl} * (0.5 + (0.4 + 0.9 * age) * rand(i + 40))), 0.5 * w)"), around=8, steps=2, hide="bottom"))

    # a limb: from the trunk out to a place of its own in the crown; the last one carries the trunk on to the top
    limb = dict(top="m >= mm", am=f"a0 + 360 * m / mm + {chance('m * 5 + 51', -24, 24)}", y0="top ? yt - 0.04 * tall : bo + (yt - bo) * (m * 0.618 % 1) * 0.86", lx=tx("y0"), lz=tz("y0"),
                ev=f"top ? {min(0.8, rise[1] + 0.08)} : {rise[0]} + {rise[1] - rise[0]} * ((m * 0.618 + 0.35) % 1) - 0.12 * age", er=f"rin * (top ? 0.16 : {inner} * sqrt(1 - 0.75 * ev * ev) * {chance('m * 5 + 52', 0.86, 1.10)})", ey="yb + ev * (ev > 0 ? up_ : dn)", ex="cx + er * sin(am)", ez="er * cos(am)",
                gx="lx + (ex - lx) * 0.48", gy=f"y0 + (ey - y0) * {arch}", gz="lz + (ez - lz) * 0.48", rl=f"(top ? 0.94 : {share}) * {tr('y0')}", wv=f"{snake} * (0.6 + 0.8 * age) * sqrt((ex - lx) * (ex - lx) + (ez - lz) * (ez - lz) + (ey - y0) * (ey - y0)) * (rand(m * 5 + 55) < 0.5 ? -1 : 1)")
    wind = lambda t: f"wv * sin(470 * {t}) * (1 - 0.6 * {t})"
    on = lambda t: [f"({bow('lx', 'gx', 'ex', t)} + {wind(t)} * cos(am))", f"({bow('y0', 'gy', 'ey', t)} + 0.7 * {wind(t)})", f"({bow('lz', 'gz', 'ez', t)} - {wind(t)} * sin(am))"]
    ends = (0, 0.10, 0.28, 0.46, 0.64, 0.82, 1)
    parts.append(grown([on(str(t)) for t in ends], [f"max(fine, rl * {k})" for k in (1.12, *(round(1 - (1 - stout[0]) * q ** 0.9, 3) for q in ends[1:]))], "bark", ALL, "mm + 1", {"m": "i", **limb}, around=8, steps=2, hide="bottom top"))

    # a branch: it leaves its limb to one side, the next one to the other; the last carries the limb on. Where it would grow out of the crown it stops at its outline
    half = f"{2 * full:.2f}"
    where = dict(m=f"floor(j / {per})", k_=f"j % {per}", **limb, end_=f"k_ >= {per - 1}", ts=f"end_ ? 0.96 : 0.24 + 0.68 * (k_ + 0.7 * rand(j * 3 + 203)) / {per - 1}", sx=on("ts")[0], sy=on("ts")[1], sz=on("ts")[2],
                 qx=slope("lx", "gx", "ex", "ts"), qy=slope("y0", "gy", "ey", "ts"), qz=slope("lz", "gz", "ez", "ts"), qh="sqrt(qx * qx + qz * qz)",
                 ab=f"top ? a0 + j * 137.508 : atan2(qx, qz) + (end_ ? 24 * (rand(j * 3 + 201) - 0.5) : (k_ % 2 == 0 ? 1 : -1) * ({fork} + 34 * (rand(j * 3 + 201) - 0.5)))", eb=f"clamp(atan2(qy, qh) * 0.45 + {lift} + (top && !end_ ? 0 - 14 : 0) + 34 * (rand(j * 3 + 202) - 0.5), -35, 80)",
                 lb=f"(top ? 0.8 : 1) * {spread} * cr * (1.12 - 0.50 * ts) * (0.80 + 0.36 * rand(j * 3 + 204))", nx="sx + lb * sin(ab) * cos(eb)", ny="sy + lb * sin(eb)", nz="sz + lb * cos(ab) * cos(eb)",
                 hr="sqrt((nx - cx) * (nx - cx) + nz * nz) / rin", vr="(ny - yb) / (ny > yb ? up_ : dn)", kk=f"1 / max(1, pow(pow(hr, {half}) + pow(abs(vr), {half}), {1 / (2 * full):.4f}))", px="cx + (nx - cx) * kk", py="yb + (ny - yb) * kk", pz="nz * kk", v="(py - yb) / (py > yb ? up_ : dn)",
                 kx="(sx + px) / 2 + 0.10 * lb * (rand(j * 3 + 205) - 0.5)", ky="(sy + py) / 2 + 0.09 * lb", kz="(sz + pz) / 2 + 0.10 * lb * (rand(j * 3 + 206) - 0.5)", rs=f"rl * (end_ ? {stout[0] + 0.04} : {stout[1]} * (1 - {round((1 - stout[0]) * 0.8, 3)} * ts))")
    out = lambda t: [bow("sx", "kx", "px", t), bow("sy", "ky", "py", t), bow("sz", "kz", "pz", t)]
    parts.append(grown([["sx", "sy", "sz"], out(0.25), out(0.5), out(0.75), ["px", "py", "pz"]], [f"max(fine, rs * {k})" for k in (round(1 - (1 - stout[2]) * q, 3) for q in (0, 0.25, 0.5, 0.75, 1))], "bark", MID, "nt", {"j": "i", **where}, around=8, steps=1, hide="bottom top"))
    if more:
        parts += more(SimpleNamespace(tx=tx, tz=tz, tr=tr, limb=limb, on=on, where=where, out=out))
    if leafless:
        return let, parts

    # twigs on the branch, by turns to both sides, and the leaves on them
    def twig(n):
        rnd = lambda q: f"rand(i * 7 + {1001 + 100 * n + q})"
        own = {"j": f"(i * 2 + {n}) % nt", "q": f"floor((i * 2 + {n}) / nt)", **where, "u": f"q < 1 ? 0.97 : 0.22 + 0.72 * (q - 1 + {rnd(0)}) / {twigs - 1}", "fx": out("u")[0], "fy": out("u")[1], "fz": out("u")[2]}
        if hanging:
            own["s"] = f"min(cs * (0.75 + 0.45 * {rnd(1)}), max(0.1, (fy - 0.1) / 3.1))"
            pose, turn = aimed(f"atan2(px - kx, pz - kz) + (q < 1 ? 0 : (q % 2 == 0 ? 1 : -1) * (40 + 26 * {rnd(2)}))", f"4 + 14 * {rnd(5)}", f"16 * ({rnd(4)} - 0.5)")
        else:
            own["s"] = f"min(cs * (0.72 + 0.46 * {rnd(1)}) * (q < 1 ? 1.05 : 0.92), max(0.15, fy * 1.4))"
            pose, turn = aimed(f"atan2(px - kx, pz - kz) + (q < 1 ? 0 : (q % 2 == 0 ? 1 : -1) * (40 + 26 * {rnd(2)}))", f"q < 1 ? eb * 0.5 + {droop} + 16 * {rnd(5)} : {droop} + 30 * ({rnd(5)} - 0.35) + 26 * max(0, v)", f"{2 * tilt} * ({rnd(4)} - 0.5)")
        return own, pose, turn
    foot = ["fx", "fy", "fz"]
    # no tree is made of more than 600 parts, all its levels together: a twig stands in two of them, and every second in the third
    let["nb"] = f"min((dense * 0.75 + 0.25) * nt * {twigs}, (582 - {others} - {roots} - 2 * age - mm - nt) / 2.5) / 2"
    many = "round(nb)"
    for picture, m, taken in [(leaf, "leaf", blossom and f"!({bloom} && LOT < {blossom[1]})")] * (not naked) + ([(blossom[0], "flower", f"{bloom} && LOT < {blossom[1]}")] if blossom else []) + ([("twig", "bark", None)] if bare or naked else []):
        for n in range(2):
            own, pose, turn = twig(n)
            test = " && ".join(x for x in (None if naked or not bare else bare if picture == "twig" else f"!({bare})", taken and taken.replace("LOT", f"rand(i * 7 + {1007 + 100 * n})")) if x) or None
            kind = LAYERS["fringe" if hanging and m == "leaf" else "airy" if picture == "twig" else layer]
            for levels, faces in zip((NEAR, (1, 1)), kind):
                parts.append(boughs(picture, m, "s", many, {**own, **pose}, foot, turn, levels, faces[n], test))
            parts.append(part("card", m, FAR, foot, size=["1.55 * s", "1.25 * s"], let={**own, **pose, "ro_": f"180 + 140 * (rand(i * 7 + {1011 + 100 * n}) - 0.5)"}, count="round(nb / 2)", when=test, picture=f"crown_{picture}", turn=turn))
    if fruit:
        material, size_, how = fruit
        size_ = f"({size_})"
        for part_, levels, salt in ((0.5, MID, 301), (0.5, NEAR, 601)):
            own = {"j": f"floor(nt * rand(i * 5 + {salt}))", **where, "u": chance(f"i * 5 + {salt + 1}", 0.45, 1), "ao": f"360 * rand(i * 5 + {salt + 2})", "ro": f"0.30 * cs * sqrt(rand(i * 5 + {salt + 3}))"}
            parts.append(ball(size_, [f"{out('u')[0]} + ro * sin(ao)", f"max(0.1, {out('u')[1]} - {size_} - 0.10 * cs - 0.15 * cs * rand(i * 5 + {salt + 4}))", f"{out('u')[2]} + ro * cos(ao)"], material, levels, let=own, count=f"round({part_} * ({how}))", **({"pick": "kind"} if isinstance(material, list) else {})))
    return let, parts


def tiers(leaf, *, thick, foot, many, reach, rise, bodied="fir", along=((0.02, 1.06),), roots=0, top=3, taper=1.1, crook=0.0, roll=36, snow=None, near_far=1.0):
    """A tree whose trunk runs to the top. One bough after another leaves it, each at the golden angle to the one before, so that no two stand over each other. With t from 0 (the lowest) to 1:
    `reach`, how far a bough goes as a share of the crown's radius; `rise`, its elevation in degrees; `bodied`, which body it has (LAYERS); `along`, where on the branch they stand and how long they are, as
    shares of it; `foot`, how much the trunk widens at the ground; `snow`: a test, for the snow on them. Gives (let, parts)."""
    let = dict(ht="h", cr="w / 2", bo="max(min(bole, 0.8 * h), 0.30 * cr)" if bodied == "fir" else "min(bole, 0.8 * h)", tall="ht - bo", r0=f"min({thick} * (ht + 0.6 * w) * (0.5 + age), 0.2 * w)", off="tan(lean) * ht", a0="360 * rand(3)", nb=many, cs="0.3 * cr")
    tr = lambda y: f"(r0 * (1 - 0.95 * pow({y} / ht, {taper})))"
    bends = lambda y: f"{crook} * r0 * sin(({y}) / ht * 400 + 360 * rand(1))" if crook else "0"
    heights = [("0", 1), ("0.10 * ht", 1), ("0.25 * ht", 1), ("0.42 * ht", 1), ("0.60 * ht", 1), ("0.80 * ht", 1), ("0.985 * ht", 1)]
    tx, tz = lambda y: f"(off * ({y}) / ht + {bends(y)})", lambda y: f"({bends(y)})"
    rings = [["0", "-0.05", "0"], ["0", "0.45 * r0", "0"], ["0", "1.3 * r0", "0"], [tx("low_"), "low_", tz("low_")], *([tx(y), y, tz(y)] for y, _ in heights[2:])]
    let["low_"] = "max(3.2 * r0, 0.12 * ht)"
    parts = [grown(rings, [f"r0 * {foot}", f"{1 + 0.58 * (foot - 1):.3f} * {tr('(0.45 * r0)')}", f"{1 + 0.24 * (foot - 1):.3f} * {tr('(1.3 * r0)')}", tr("low_"), *(tr(y) for y, _ in heights[2:-1]), "max(0.004, 0.03 * r0)"], "bark", ALL, around=14, steps=2, hide="bottom")]
    if roots:
        parts.append(grown([["sin(aa) * r0 * 0.55", "r0 * 0.66", "cos(aa) * r0 * 0.55"], ["sin(aa) * r0 * 1.0", "r0 * 0.30", "cos(aa) * r0 * 1.0"], ["sin(aa + 12) * r0 * 1.45", "r0 * 0.07", "cos(aa + 12) * r0 * 1.45"], ["sin(aa + 20) * ro", "0 - 0.16 * r0 - 0.03", "cos(aa + 20) * ro"]], ["r0 * 0.40", "r0 * 0.33", "r0 * 0.21", "r0 * 0.07"], "bark", MID, roots,
                            dict(aa=f"a0 + 360 * (i + 0.6 * rand(i + 20)) / {roots}", ro="r0 * (1.8 + 0.9 * rand(i + 40))"), around=8, steps=2, hide="bottom"))
    b = dict(t="clamp((j + 0.5 + 2.4 * (rand(j * 3 + 101) - 0.5)) / nb, 0, 1)", ab="a0 + j * 137.508 + 22 * (rand(j * 3 + 102) - 0.5)", eb=f"{rise} + 12 * (rand(j * 3 + 104) - 0.5)", y0="bo + 0.965 * tall * t", lb=f"min(cr * ({reach}) * (0.80 + 0.20 * rand(j * 3 + 103)) / max(0.5, cos(eb)), max(0.05 * cr, 0.88 * (ht - y0) / max(0.2, sin(eb))))",
             dd="clamp(y0 - 0.36 * lb, -0.8 * lb, 0.8 * lb)", ec="max(eb, 0 - atan2(dd, sqrt(max(0.01, lb * lb - dd * dd))))", sx=tx("y0"), sz=tz("y0"), hx="sin(ab) * cos(ec)", hy="sin(ec)", hz="cos(ab) * cos(ec)", rb=f"max(0.006, min(0.34 * {tr('y0')}, 0.030 * lb))")
    on = lambda u: [f"sx + hx * lb * {u}", f"max(0.05, y0 + hy * lb * {u})", f"sz + hz * lb * {u}"]
    parts += [grown([on("0"), on("0.35"), on("0.75")], ["rb", "rb * 0.66", "rb * 0.22"], "bark", MID, "nb", {"j": "i", **b}, around=8, steps=1, hide="bottom top")]
    said = lambda own: {**own, **b}
    for n, (u, size) in enumerate(along):
        for levels, kinds in zip((NEAR, (1, 1)), LAYERS[bodied]):
            for q, faces in enumerate(kinds):
                rnd = lambda k: f"rand(i * 7 + {1001 + 200 * n + 100 * q + k})"
                pose, turn = aimed(f"ab + {60 * n} * ({rnd(1)} - 0.5)", f"ec - 2 + {14 * n} * ({rnd(2)} - 0.5)", f"{roll} * ({rnd(3)} - 0.5)")
                own = {"j": f"i * 2 + {q}", **b, "s": f"lb * {size} * (0.92 + 0.18 * {rnd(4)})"}
                parts.append(boughs(leaf, "leaf", "s", "round(dense * nb / 2)", {**own, **pose}, on(str(u)), turn, levels, faces))
                if snow:
                    parts.append(boughs("snow", "snow_bough", "s", "round(snow * dense * nb / 2)", {**own, **pose}, [on(str(u))[0], f"{on(str(u))[1]} + 0.025 * lb + 0.01", on(str(u))[2]], turn, levels, LAYERS["flat"][levels[0]][q], snow))
    u, size = along[0]
    far = [leaves(leaf, "leaf", f"lb * {size * near_far}", f"lb * {size * near_far} * 0.85", "round(dense * nb)", {"j": "i", **b}, on(str(u)), "ab", "ec - 2", "40 * (rand(i * 5 + 1001) - 0.5)", FAR), leaves(leaf, "leaf", f"lb * {0.62 * size * near_far}", f"lb * {0.62 * size * near_far}", "round(dense * nb)", {"j": "i", **b}, on("0.45"), "ab + 90", "-80", "0", FAR)]
    if snow:
        far = [{**far[0], "when": f"!({snow})"}, {**far[0], "material": "snow_bough", "picture": "crown_snow", "when": snow}, far[1]]
    parts += far
    if top:
        parts.append(leaves(leaf, "leaf", "0.55 * lt", "0.42 * lt", top, dict(lt="min(0.9 * cr, 0.2 * tall)"), [tx("0.95 * ht"), "ht - 0.53 * lt", tz("0.95 * ht")], f"i * {360 / top}", "86", "0", ALL))
    return let, parts
