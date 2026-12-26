"""What the trees share: a bent trunk that thins out, limbs that leave it, branches that leave the limbs, and leaves at the ends of the branches.
All of it is formulas of the recipe. A child finds its start on its parent with the parent's own formulas, so nothing floats. A spreading crown is made
from the outside in: the tips of the branches are spread evenly over its outline, each hangs from the limb of its own sector, and the leaves stand
round the tips. `ht` is the tree's own height and `bo` its first limb's: the recipe's `h` and `bole`, held to what a tree can do."""
from types import SimpleNamespace
from lib import *

chance = lambda k, a=0, b=1: f"({a} + ({b} - ({a})) * rand({k}))"
bow = lambda a, g, b, t: f"((1 - {t}) * (1 - {t}) * {a} + 2 * {t} * (1 - {t}) * {g} + {t} * {t} * {b})"  # a point of a curve from a to b, drawn towards g


def wood(x0, y0, z0, x1, y1, z1, r0, r1, material, levels, count=1, let=None, when=None, lap=0.25, **k):
    """A tapered piece from one point to another, `lap` of its radius longer at each end, so that a bend shows no gap."""
    own = {**(let or {}), "x0_": x0, "y0_": y0, "z0_": z0, "dx_": f"{x1} - x0_", "dy_": f"{y1} - y0_", "dz_": f"{z1} - z0_", "ra_": r0, "rb_": r1,
           "flat_": "sqrt(dx_ * dx_ + dz_ * dz_)", "dl_": f"max(0.002, sqrt(flat_ * flat_ + dy_ * dy_)) + {lap} * (ra_ + rb_)"}
    return cyl("ra_", "dl_", ["x0_ + dx_ / 2", "y0_ + dy_ / 2 - dl_ / 2", "z0_ + dz_ / 2"], material, levels, top="rb_", let=own, count=count, when=when, turn=["atan2(flat_, dy_)", "atan2(dx_, dz_)", 0], grain="y", **k)


def leaves(picture, m, long, wide, count, let, foot, az, el, roll, levels=NEAR, when=None):
    """Cards whose foot is at `foot` and whose tip points to the azimuth `az` (0 is +z, 90 is +x) at the elevation `el`, turned by `roll` about their
    own stem. The face that looks up is the lit one: from outside, tips that hang (below 0) or lean back over the crown (above 90) show it.
    `picture`: one of tools/make_leaves.py, without its crown_, or the common "clump"."""
    pose = dict(az_=az, el_=el, ro_=roll, ca_="cos(az_)", sa_="sin(az_)", ce_="cos(el_)", se_="sin(el_)", cr_="cos(ro_)", sr_="sin(ro_)", rx_="ca_ * cr_ + sa_ * se_ * sr_", ry_="0 - ce_ * sr_", rz_="ca_ * se_ * sr_ - sa_ * cr_")
    return part("card", m, levels, foot, size=[wide, long], let={**let, **pose}, count=count, when=when, picture=picture if picture == "clump" else f"crown_{picture}",
                turn=["atan2(ce_ * ca_, ca_ * se_ * cr_ + sa_ * sr_)", "atan2(0 - rz_, sqrt(rx_ * rx_ + ry_ * ry_))", "atan2(ry_, rx_)"])


def facing(el, az, spin="0"):
    """A card that looks `el` degrees up towards `az`, turned by `spin` in its own plane: (its sums, its turn). Its up is (yx, yy, yz)."""
    return dict(ce=f"cos({el})", se=f"sin({el})", ca=f"cos({az})", sa=f"sin({az})", cf=f"cos({spin})", sf=f"sin({spin})",
                xx="ca * cf - se * sa * sf", xy="ce * sf", xz="-sa * cf - se * ca * sf", yx="-se * sa * cf - ca * sf", yy="ce * cf", yz="sa * sf - se * ca * cf"), ["atan2(yz, ce * ca)", "atan2(-xz, sqrt(xx * xx + xy * xy))", "atan2(xy, xx)"]


def spreading(leaf, *, thick=0.012, flare=1.4, belly=0, roots=4, sprawl=1, wander=0.02, into=0.45, limbs=(3, 0.55, 8), rise=(0.05, 0.6), arch=0.7, inner=0.62, crook=0.10, share=0.62,
              crown=0.42, low=-0.5, full=1.0, tips=(22, 5, 56), card=(0.27, 0.17, 0.035, 1.6), wide=1.0, high="h", first=None, lean="lean", more=None, near=(370, 90, 110), hanging=None, swing=8, cap=None, airy=0.55, others=0, pads=0, massed=False, held=False, shoots=None, bare=None, bloom=None, blossom=None, fruit=None):
    """A tree that spreads. Gives (let, parts). The recipe has h, w, bole, age, dense, lean and the materials leaf, bark (and flower).
    trunk: `thick` radius for each metre of height and crown, `flare` of its foot, `belly` of a swollen one, `roots` and how far they `sprawl`, `wander`
    how much it bends, `into` how far up the crown it still runs;
    limbs: `limbs` (least, more for each metre of the crown's radius, most), `rise` how high they end, `arch` over 0.5 they rise and then spread and under
    it the other way round, `inner` how near the outline they come, `crook` how crooked, `share` of the trunk's radius;
    crown: a narrow one leans with the trunk (`slant`), a wide one stands level over it; `crown` where it is widest, `low` how far under that the branches go (-1: down to the first limb), `full` over 1 for a square outline, `tips` how
    many branches, as `limbs`;
    leaves: `leaf` the picture, `card` their size (for the crown's radius up to 0.90 m, for each metre of it, for each metre of its height, most), `near` how
    many (near and medium, near alone, far), `hanging` the length of strands that hang, `swing` how far from straight, `wide` for its length,
    `airy` the share of the sprays that reach out (the others close the crown like a coat), `cap` (picture, how many) the leaves that close the top over them;
    season: `bare` and `bloom`, tests (bare "1": a dead tree, whose `dense` counts its twigs); `blossom` (picture, the share of the leaves it takes, a
    formula of v, the height in the crown, and "stands" for spikes that stand upright); `fruit` (material, radius, how many);
    `massed`: the leaf's picture shows a whole bough: the cards stand in clumps at the ends of the branches, the light ones look outwards, the dark ones (the picture's _in) cross behind them; `held`: each of these boughs grows out of its branch, foot on wood, for open crowns in which a loose one is seen; `shoots` (material, how many) tufts of young leaves of another colour on them; `pads`: the leaves lie in flat clouds on the ends of the limbs, of this share of the crown's radius (a bonsai); `others`: how many parts `more`, `cap` and `fruit` add; `high` and `first`: the tree's own height, and what must be worked out before it; `lean`, its lean; `more`: a function that is given the formulas of
    the trunk (tx, tz, tr at a height) and of a limb, and gives what else grows on them."""
    even = "-0.95 + 1.5 * (m + 0.3 * rand(m * 5 + 52)) / mm"  # pads stand one over the other
    let = dict(**(first or {}), ht=high, bo="min(bole, 0.6 * ht)", cr="w / 2", tall="ht - bo", cs=f"min({card[3]}, 0.36 * tall, 0.6 * cr, {card[0]} * min(1, cr / 0.9) + {card[1]} * cr + {card[2]} * tall)", r0=f"min({thick} * (ht + 0.8 * w) * (0.5 + age), 0.15 * w)", off=f"tan({lean}) * ht",
               yt=f"bo + {into} * tall", p1="360 * rand(1)", p2="360 * rand(2)", wa=f"min({wander} * (0.5 + age) * ht, 0.06 * w)", yb=f"bo + tall * {crown}", up_="ht - yb - 0.68 * cs", under="yb - bo + 0.2 * cs", cx="off * 0.75", slant="off * clamp(1.4 - 2 * w / tall, 0, 1)", rin="cr - 0.66 * cs",
               mm=f"clamp(round({limbs[0]} + {limbs[1]} * cr + 2 * age), 3, {limbs[2]})", nt=f"clamp(round({tips[0]} + {tips[1]} * cr), 10, {tips[2]})", a0="360 * rand(3)", fine="min(0.004, 0.012 * cr)", dig="min(0.05, 0.1 * bo)", yf="min(0.25 * bo, 0.3 * r0 + 0.12 * bo)")
    if leaf:  # no tree is made of more than 600 parts: where there is much wood there are fewer leaves
        let["lots"] = f"min({near[0]}, ({570 - others - roots - (6 if belly else 5) - (60 if blossom and blossom[1] == '2' else 0)} - nt - 5 * mm - 4 * age) / dense - {near[1] + near[2]})"
    tx, tz = lambda y: f"(off * ({y}) / ht + wa * (sin(({y}) / ht * 200 + p1) - sin(p1)))", lambda y: f"(wa * (sin(({y}) / ht * 180 + p2) - sin(p2)))"
    tr = lambda y: f"(r0 * (1 - 0.22 * min({y}, bo) / bo - 0.42 * max(0, {y} - bo) / (yt - bo)" + (f" + {belly} * sin(180 * min(1, ({y}) / (1.1 * bo)))" if belly else "") + "))"
    node, NT, S = lambda k: f"(yf + (yt - yf) * ({k}) / {NT})", 6 if belly else 5, 4
    parts = [wood("0", "0 - dig", "0", tx("yf"), "yf", tz("yf"), f"r0 * {flare}", tr("yf"), "bark", ALL, lap=0.05),
             wood(tx("ya"), "ya", tz("ya"), tx("yz"), "yz", tz("yz"), tr("ya"), tr("yz"), "bark", ALL, NT, dict(ya=node("i"), yz=node("i + 1")), lap=0.12)]
    if roots:
        parts.append(wood("sin(aa) * r0 * 0.42", "r0 * (0.9 + (0.3 + 0.9 * age) * rand(i + 30))", "cos(aa) * r0 * 0.42", "sin(aa) * ro", "0 - dig", "cos(aa) * ro", "r0 * 0.52", "r0 * 0.17", "bark", MID, f"{roots} + round(3 * age)", dict(aa=f"a0 + 360 * (i + 0.6 * rand(i + 20)) / ({roots} + round(3 * age))", ro=f"min(r0 * ({flare} + {sprawl} * (0.3 + (0.4 + 1.2 * age) * rand(i + 40))), 0.5 * w)")))

    # a limb: from the trunk to a point well inside the crown, along a bow. An old one lies lower and is more crooked
    limb = dict(top="m >= mm", am=f"a0 + 360 * m / mm + {chance('m * 5 + 51', -20, 20)}", y0="top ? yt : bo + (yt - bo) * (m * 0.618 % 1) * 0.9", lx=tx("y0"), lz=tz("y0"),
                ev=f"top ? 0.95 : {even}" if pads else f"top ? 0.62 : (1.2 - 0.4 * age) * {chance('m * 5 + 52', *rise)}", er=f"rin * (top ? 0.12 : {inner} * sqrt(1 - ev * ev))", ey="yb + ev * up_", ex="cx + slant * (ey / ht - 0.75) + er * sin(am)", ez="er * cos(am)",
                gx=f"lx + (ex - lx) * 0.45 + {crook} * (0.5 + age) * min(tall, w) * (rand(m * 5 + 53) - 0.5)", gy=f"y0 + (ey - y0) * ({arch} + 0.2 * (age - 0.5))", gz=f"lz + (ez - lz) * 0.45 + {crook} * (0.5 + age) * min(tall, w) * (rand(m * 5 + 54) - 0.5)", rl=f"(top ? 0.98 : {share}) * {tr('y0')}")
    thin = 0.90 if massed else 0.68  # of its radius a limb loses this share: under small leaves its end is seen
    on = lambda t: [bow("lx", "gx", "ex", t), bow("y0", "gy", "ey", t), bow("lz", "gz", "ez", t)]
    parts += [wood(*on("ta"), *on("tb"), f"max(fine, rl * (1 - {thin} * ta))", f"max(fine, rl * (1 - {thin} * tb))", "bark", MID, f"(mm + 1) * {S}", {"m": f"floor(i / {S})", **limb, "ta": f"(i % {S}) / {S}", "tb": f"ta + {1 / S}"}),
              wood("lx", "y0", "lz", "ex", "ey", "ez", "max(fine, rl)", "max(fine, rl * 0.3)", "bark", FAR, "mm + 1", {"m": "i", **limb}, lap=0)]

    # a branch: from a limb to a tip on the crown's outline
    where = dict(v=f"0.96 - {0.96 - low} * (j + 0.5) / nt", aj="a0 + j * 137.508 + 16 * (rand(j * 3 + 201) - 0.5)", rho="0.78 + 0.28 * rand(j * 3 + 202)", ring=f"pow(1 - pow(abs(v), {2 * full}), {0.5 / full})", py="yb + rho * v * (v > 0 ? up_ : under)", px="cx + slant * (py / ht - 0.75) + rho * rin * ring * sin(aj)", pz="rho * rin * ring * cos(aj)",
                 m="v > 0.80 ? mm : floor(((aj - a0 + 180 / mm) % 360) / (360 / mm))", **limb, ts=chance("j * 3 + 203", 0.34, 0.95), sx=on("ts")[0], sy=on("ts")[1], sz=on("ts")[2],
                 kx="(sx + px) / 2 + 0.16 * cs * (rand(j * 3 + 204) - 0.5)", ky="(sy + py) / 2 + 0.10 * abs(px - sx) + 0.10 * abs(pz - sz)", kz="(sz + pz) / 2 + 0.16 * cs * (rand(j * 3 + 205) - 0.5)", rs="rl * (1 - 0.68 * ts) * 0.5")
    if pads:
        where = dict(m="j % (mm + 1)", v="0.7", **limb, aj="a0 + j * 137.508", pq="sqrt(rand(j * 3 + 201))", pd=f"rin * {pads} * (0.8 + 0.35 * rand(m + 211))", px="ex + pd * pq * sin(aj)", py="ey + 0.42 * pd * (1 - pq * pq)", pz="ez + pd * pq * cos(aj)", ts="0.94", sx="ex", sy="ey - 0.02 * ht", sz="ez", kx="(ex + px) / 2", ky="ey - 0.01 * ht", kz="(ez + pz) / 2", rs="rl * 0.3")
    out = lambda t: [bow("sx", "kx", "px", t), bow("sy", "ky", "py", t), bow("sz", "kz", "pz", t)]
    if bare != "1":
        parts.append(tube("max(fine, rs * 0.55)", [["sx", "sy", "sz"], out(0.35), out(0.7), ["px", "py", "pz"]], [0, 0, 0], "bark", MID, let={"j": "i", **where}, count="nt", when=bare and f"!({bare})"))
    fine_twigs = (lambda many: f"round(dense * {many})") if bare == "1" else (lambda many: many)
    if bare:  # nothing hides them: they thin out, and twigs grow on them
        parts += [wood(*out("ta"), *out("tb"), "max(fine, rs * (1 - 0.75 * ta))", "max(fine * 0.75, rs * (1 - 0.75 * tb))", "bark", MID, "nt * 2", {"j": "floor(i / 2)", **where, "ta": "(i % 2) / 2", "tb": "ta + 0.5"}, bare),
                  wood("ux", "uy", "uz", "ux + s * cos(el) * sin(az)", "uy + s * sin(el)", "uz + s * cos(el) * cos(az)", "max(fine * 0.75, rs * 0.22)", "max(0.0006, fine * 0.4)", "bark", NEAR, fine_twigs(260),
                       {"j": "i % nt", **where, "u": chance("i * 7 + 7001", 0.25, 1), "ux": out("u")[0], "uy": out("u")[1], "uz": out("u")[2], "az": "aj + 150 * (rand(i * 7 + 7002) - 0.5)", "el": "v * 40 + 25 + 70 * (rand(i * 7 + 7003) - 0.5)", "s": f"cs * {chance('i * 7 + 7004', 0.45, 0.95)}"}, bare, lap=0),
                  leaves("twig", "bark", "s", "s", fine_twigs(100), {"j": "i % nt", **where, "u": chance("i * 7 + 8001", 0.55, 1), "s": f"cs * {chance('i * 7 + 8002', 0.8, 1.3)}"}, out("u"), "aj + 90 * (rand(i * 7 + 8003) - 0.5)", "v * 40 + 20 + 40 * (rand(i * 7 + 8004) - 0.5)", "180 * rand(i * 7 + 8005)", ALL, bare)]
    if blossom and blossom[1] == "2":  # it blooms without a leaf: its bare twigs are seen between the flowers
        parts.append(leaves("twig", "bark", "s", "s", 60, {"j": "i % nt", **where, "u": chance("i * 7 + 8101", 0.3, 0.9), "s": f"cs * {chance('i * 7 + 8102', 0.8, 1.2)}"}, out("u"), "aj + 110 * (rand(i * 7 + 8103) - 0.5)", "v * 50 + 10 + 50 * (rand(i * 7 + 8104) - 0.5)", "180 * rand(i * 7 + 8105)", MID, bloom))
    if more:
        parts += more(SimpleNamespace(tx=tx, tz=tz, tr=tr, limb=limb, on=on))
    if bare == "1":
        parts.append(tube("max(fine, rs * 0.6)", [["sx", "sy", "sz"], out(0.5), ["px", "py", "pz"]], [0, 0, 0], "bark", FAR, let={"j": "i", **where}, count="nt"))
        return let, parts

    # leaves round the outer part of each branch, and flowers in the place of some of them
    def cards(picture, m, many, levels, salt, big, back, tip, when, hanging=hanging, wide=wide, stands=False, swing=swing):
        own = {"j": "i % nt", "q": "floor(i / nt)", **where, "u": f"q < 1 ? {tip} : {chance(f'i * 7 + {salt}', back, tip)}", "fy": out("u")[1]}
        if hanging:
            own["s"] = f"min({hanging} * {0.8 + 0.2 * big} * {chance(f'i * 7 + {salt + 1}', 0.7, 1.15)}, max(0.2, fy - 0.15))"
            turned = [f"aj + 200 * (rand(i * 7 + {salt + 2}) - 0.5)", f"-90 + {swing} * rand(i * 7 + {salt + 3}) + 30 * max(0, v - 0.3) * rand(i * 7 + {salt + 5})", f"120 * (rand(i * 7 + {salt + 4}) - 0.5)"]
        elif stands:
            own["s"] = f"cs * {big} * {chance(f'i * 7 + {salt + 1}', 0.72, 1.12)}"
            turned = [f"aj + 125 * (rand(i * 7 + {salt + 2}) - 0.5)", f"58 + 26 * v + 40 * (rand(i * 7 + {salt + 3}) - 0.5)", f"180 * rand(i * 7 + {salt + 4})"]
        else:
            own["sort_"] = f"rand(i * 7 + {salt + 5})"  # a spray that reaches out, one that hangs before the crown, one that leans back over it
            own["s"] = f"min(cs * {big} * {chance(f'i * 7 + {salt + 1}', 0.72, 1.12)}, max(0.4 * cs, fy))"
            turned = [f"aj + 150 * (rand(i * 7 + {salt + 2}) - 0.5)", f"(sort_ < {airy} ? lerp(-44, 0, clamp(0.35 + 0.65 * v, 0, 1)) : sort_ < {0.45 + 0.55 * airy + 0.05:.3f} ? min(-20, 40 * v - 72) : 90 + max(6, 44 * v + 14)) + 44 * (rand(i * 7 + {salt + 3}) - 0.5)", f"70 * (rand(i * 7 + {salt + 4}) - 0.5)"]
        tests = [t for t in ((bare and f"!({bare})"), when and when.replace("LOT", f"rand(i * 7 + {salt + 6})")) if t]
        return leaves(picture, m, "s", f"s * {wide * big if hanging else wide}", f"round(dense * {many})", own, [out("u")[0], "fy", out("u")[2]], *turned, levels, " && ".join(tests) or None)
    for picture, m, taken, stands in [(leaf, "leaf", blossom and f"!({bloom} && LOT < {blossom[1]})", False)] + ([(blossom[0], "flower", f"{bloom} && LOT < {blossom[1]}", blossom[2:] == ("stands",))] if blossom else []):
        if massed and m == "leaf":
            for many, levels, salt, big, end in (("lots", MID, 1001, 1, "1"), (near[1], NEAR, 5001, 0.8, "1"), (near[2], FAR, 9001, 1.55, "0.76")):  # the large ones stand further in
                rnd = lambda q: f"rand(i * 7 + {salt + q})"
                own = {"j": "i % nt", **where, "s": f"cs * {big} * {chance(f'i * 7 + {salt + 1}', 0.75, 1.15)}"}
                tests = " && ".join(x for x in ((bare and f"!({bare})"), taken and taken.replace("LOT", rnd(6))) if x)
                ring_ = f"0.42 * s * sqrt({rnd(3)})"  # how far from the branch's end it stands
                sums, turn = facing("up_", "to_", f"150 * ({rnd(4)} - 0.5)")
                own_ = {**own, "to_": f"aj + 130 * ({rnd(2)} - 0.5)", "up_": f"{'62' if pads else '6 + 42 * v'} + 70 * ({rnd(5)} - 0.5)", "ro_": ring_, **sums}
                at_ = [f"{out(end)[0]} + ro_ * sin(360 * {rnd(7)}) - s / 2 * yx", f"max({out(end)[1]} + {0.35 if pads else 0.6} * ro_ * cos(360 * {rnd(7)}) - s / 2 * yy, 0.05)", f"{out(end)[2]} + ro_ * cos(500 * {rnd(7)}) - s / 2 * yz"]
                if held:
                    lift = f"(-12 + 46 * v + 60 * ({rnd(5)} - 0.5))"  # from afar no branch is drawn: there their feet stand among the inner ones
                    own_ = {"j": "i % nt", **where, "u": "0.5" if levels == FAR else f"i < nt ? 1 : {chance(f'i * 7 + {salt + 3}', 0.45, 1)}", "s": f"min({1.12 if levels == FAR else 1} * ({own['s']}), max(0.2 * cs, ht + 0.3 * cs - {out('u')[1]}) / max(0.3, sin({lift}) + 0.5 * cos({lift})))"}
                    parts.append(leaves(picture, "leaf", "s", "s", f"round(dense * 0.55 * {many})", own_, [out("u")[0], f"max({out('u')[1]}, 0.1)", out("u")[2]], f"aj + 150 * ({rnd(2)} - 0.5)", lift, f"150 * ({rnd(4)} - 0.5)", levels, tests or None))
                else:
                    parts.append(part("card", "leaf", levels, at_, size=["s", "s"], let=own_, count=f"round(dense * 0.58 * {many})", when=tests or None, picture=f"crown_{picture}", turn=turn))
                if shoots and levels != NEAR:
                    parts.append(part("card", shoots[0], levels, at_, size=["s", "s"], let={**own_, "j": "i * 7 % nt", "to_": f"aj + 90 * ({rnd(22)} - 0.5)", "ro_": f"0.45 * s * sqrt({rnd(23)})"}, count=shoots[1], when="v > -0.1", picture="crown_shoots", turn=turn))
                up = f"({'8' if pads else 'max(-10, 50 * v)'} + 80 * (rand(i * 7 + {salt + 13}) - 0.5))"
                inner = {"j": "i % nt", **where, "u": chance(f"i * 7 + {salt + 11}", *((0.0, 0.5 if levels == FAR else 0.6) if held else (0.25, 0.80))), "s": f"min(cs * {min(big, 1.1)} * {chance(f'i * 7 + {salt + 1}', 0.75, 1.15)}, max(0.2 * cs, ht + 0.4 * cs - {out('u')[1]}) / max(0.15, sin({up})))"}
                parts.append(leaves(f"{picture}_in", "leaf", "s", "s", f"round(dense * 0.42 * {many})", inner, [out("u")[0], f"max({out('u')[1]}, 0.1)", out("u")[2]], f"aj + 150 * (rand(i * 7 + {salt + 12}) - 0.5)", up, f"180 * rand(i * 7 + {salt + 14})", levels, tests or None))
            continue
        parts += [cards(picture, m, "lots", MID, 1001, 1, 0.45, 0.97, taken, stands=stands), cards(picture, m, near[1], NEAR, 5001, 0.75, 0.2, 1, taken, stands=stands), cards(picture, m, near[2], FAR, 9001, 1.5, 0.3, 0.82, taken, stands=stands)]
    if cap:
        parts.append(cards(cap[0], "leaf", cap[1], ALL, 7001, 1.4, 0.3, 0.95, "v > 0.05", "1.35 * cs", 0.32, swing=52))
    if fruit:
        material, size, many = fruit
        for share, levels, salt in ((0.4, MID, 301), (0.6, NEAR, 601)):
            parts.append(ball(size, [f"{out('u')[0]} + 0.3 * cs * (rand(i * 5 + {salt + 1}) - 0.5)", f"{out('u')[1]} - ({size}) - 0.25 * cs * rand(i * 5 + {salt + 2})", f"{out('u')[2]} + 0.3 * cs * (rand(i * 5 + {salt + 3}) - 0.5)"], material, levels, let={"j": f"(i * 7 + {salt}) % nt", **where, "u": chance(f"i * 5 + {salt}", 0.8, 1.05)},
                              count=f"round({share} * ({many}))", **({"pick": "kind"} if isinstance(material, list) else {})))
    return let, parts


H = lambda d, a, b: length("h", "Altura", "Height", d, a, b, "y", step=0.01)
W = lambda d, a, b: length("w", "Largura da copa", "Crown width", d, a, b, "r", step=0.01)
BOLE = lambda d, a, b: length("bole", "Altura do primeiro galho", "Height of the first limb", d, a, b, "y", at=[0, 0, 0], step=0.01)
AGE = lambda d=0.5: ratio("age", "Idade", "Age", d)
DENSE = lambda d=0.85, when=None: ratio("dense", "Folhagem", "Foliage", d, 0.3, 1, when=when)
LEAN = lambda d=0, top=15: angle("lean", "Inclinação", "Lean", d, 0, top)
LEAF = lambda d, when=None: stuff("leaf", "Folha", "Leaf", d, "crown", when)
FLOWER = lambda d, when=None: stuff("flower", "Flor", "Flower", d, "blossom", when)
BARK = lambda d: stuff("bark", "Casca", "Bark", d, "bark")
SEASON = lambda d, bloom=True: choice("season", "Estação", "Season", d, ("leaf", "Com folhas", "In leaf"), *([("bloom", "Florida", "In bloom")] if bloom else []), ("bare", "Sem folhas", "Bare"))


def lifted(parts, by):
    """The same parts, standing `by` higher."""
    return [{**p, "at": [p["at"][0], f"{p['at'][1]} + {by}", p["at"][2]]} for p in flat_list(parts)]


TRUNK = fact("trunk", "Diâmetro do tronco", "Trunk diameter", "2 * r0", "m")
SHADE = fact("shade", "Sombra ao meio-dia", "Shade at noon", "pi * w * w / 4", "m2")


def tree(id, en, source, params, made, let=None, parts=(), **more):
    own, body = made
    return recipe(id, en, source, ["w + 2 * abs(tan(lean)) * h" if any(p["id"] == "lean" for p in params) else "w", "h", "w"], params, [body, list(parts)], {**own, **(let or {})}, **{**dict(over="0.3 + 0.65 * cs", loose=True, below=0.06, facts=[TRUNK, SHADE]), **more})
