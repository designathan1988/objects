"""nature.ground: stones, sand, leaves, water in the open. Usage: python3 tools/families/ground.py
A stone is a ball of flat faces: every corner of its net goes out from the middle until it meets the nearest of eight planes that cut the ball at odd
angles, so that it has the broad faces, the edges and the broken corners of a real one, each different by the seed. `heap` is the same net for what lies in a pile."""
import re, sys
from math import cos, pi, sin

from lib import *
from plants import SPOT, rising
from tree_kit import wood

M = "Usual sizes: "
W = lambda v, lo, hi, axis="x", pt="Largura", en="Width": length("w", pt, en, v, lo, hi, axis)
D = lambda v, lo, hi, pt="Comprimento", en="Length": length("d", pt, en, v, lo, hi, "z")
H = lambda v, lo, hi, pt="Altura", en="Height": length("h", pt, en, v, lo, hi, "y")
ROCK = lambda v="rock_grey", pt="Pedra", en="Stone", id="rock", when=None: stuff(id, pt, en, v, "rock stone", when)
MOSS = lambda v=0.35, when=None: ratio("moss", "Musgo", "Moss", v, when=when)
GRASS = lambda v=0.5, when=None: ratio("grass", "Capim em volta", "Grass around", v, when=when)
BLADE = lambda v="leaf_hedge", when="grass > 0": stuff("leaf", "Cor do capim", "Grass colour", v, "leaf", when)
SAND = lambda v="dune_gold", pt="Areia", en="Sand": stuff("sand", pt, en, v, "sand")
EARTH = lambda v="clay_red", pt="Terra", en="Earth", when=None: stuff("earth", pt, en, v, "earth", when)
WATER = lambda v="water_clear", when=None: stuff("water", "Água", "Water", v, "water", when)
FLAT = lambda v=0.4: ratio("flat", "Achatamento", "Flatness", v)

# ------------------------------------------------------------------ a stone
SIDES_, TOPS_ = 5, 3


def planes(sharp="0.24"):
    """The faces of stone k (its own number `sd`): five round its sides, three over its top. `sharp`: how much nearer the middle some of them pass."""
    out = {}
    for j in range(SIDES_ + TOPS_):
        side = j < SIDES_
        a = f"{72 * j if side else 120 * (j - SIDES_) + 30} + {52 if side else 80} * (rand(sd + {j}) - 0.5)"
        e = f"-14 + 44 * rand(sd + {j + 10})" if side else f"54 + 34 * rand(sd + {j + 10})"
        out |= {f"pa{j}": a, f"pe{j}": e, f"pd{j}": f"1 - ({sharp}) * (0.25 + 0.75 * rand(sd + {j + 20}))", f"px{j}": f"cos(pe{j}) * sin(pa{j}) / pd{j}", f"py{j}": f"sin(pe{j}) / pd{j}", f"pz{j}": f"cos(pe{j}) * cos(pa{j}) / pd{j}"}
    return out


def reach_of(ux, uy, uz):
    """How far a stone goes in the way (ux, uy, uz)."""
    far = "0.94"
    for j in range(SIDES_ + TOPS_):
        far = f"max({far}, {ux} * px{j} + {uy} * py{j} + {uz} * pz{j})"
    return f"1 / {far}"


def stone(m, lv, many, own, around, rings, low=-42, sharp="0.24", rough="0.05", lean="6", when=None, cut=None, thick=0.003):
    """`many` stones. `own` gives, for stone k: ox, oy, oz its middle, sx_, sy_, sz_ its half sizes, yaw_ and sd, a number of its own (they should stand 1000 apart).
    `cut`: (x, y, z, how far), a plane that takes off what lies beyond it."""
    N, R = around, rings
    let = dict(k=f"floor(i / {N * R})", qa=f"floor((i % {N * R}) / {N})", qb=f"i % {N}", **own, **planes(sharp))
    points = []
    for c, (da, db) in enumerate(((0, 1), (0, 0), (1, 0), (1, 1))):
        let |= {f"a{c}": f"qa + {da}", f"b{c}": f"(qb + {db}) % {N}", f"n{c}": f"sd + 60 + a{c} * {N} + b{c}",
                f"e{c}": f"a{c} > {R - 0.5} ? 89.7 : {low} + {90 - low} * a{c} / {R} + (a{c} > 0 ? {60 / R:.1f} * (rand(n{c}) - 0.5) : 0)", f"z{c}": f"360 * (b{c} + 0.5 * (rand(n{c} + 300) - 0.5) + 0.25 * (a{c} % 2)) / {N}",
                f"ux{c}": f"cos(e{c}) * sin(z{c})", f"uy{c}": f"sin(e{c})", f"uz{c}": f"cos(e{c}) * cos(z{c})", f"r{c}": f"({reach_of(f'ux{c}', f'uy{c}', f'uz{c}')}) * (1 + (a{c} < {R} ? {rough} : 0) * (rand(n{c} + 600) - 0.5))"}
        spot = [f"ux{c} * r{c} * sx_", f"uy{c} * r{c} * sy_", f"uz{c} * r{c} * sz_"]
        if cut:
            let[f"o{c}"] = "max(0, " + " + ".join(f"({n}) * {q}" for n, q in zip(cut, spot)) + f" - ({cut[3]}))"
            spot = [f"{q} - o{c} * ({n})" for n, q in zip(cut, spot)]
        points.append(spot)
    # a face that looks clearly along one axis takes its texture from where it stands, so that its neighbours carry it on; one that looks between two axes has its own
    way = {}
    for e, (a, b) in enumerate(((1, 0), (2, 3), (3, 0), (2, 1))):  # its four sides, turned as the stone is
        x, y, z = (f"({points[a][q]} - {points[b][q]})" for q in range(3))
        way |= {f"x_{e}": x, f"z_{e}": z, f"tx{e}": f"x_{e} * cos(yaw_) + z_{e} * sin(yaw_)", f"ty{e}": y, f"tz{e}": f"z_{e} * cos(yaw_) - x_{e} * sin(yaw_)"}
    for c, (e, f) in enumerate(((0, 2), (0, 3), (1, 3), (1, 2))):  # which way each corner looks
        way |= {f"wx{c}": f"abs(ty{e} * tz{f} - tz{e} * ty{f})", f"wy{c}": f"abs(tz{e} * tx{f} - tx{e} * tz{f})", f"wz{c}": f"abs(tx{e} * ty{f} - ty{e} * tx{f})"}
    let |= way | {"clear_": " || ".join("(" + " && ".join(f"w{a}{c} > 1.4 * max(w{b}{c}, w{d}{c})" for c in range(4)) + ")" for a, b, d in ("xyz", "yxz", "zxy"))}
    turn = [f"{lean} * (rand(sd + 41) - 0.5)", "yaw_", f"{lean} * (rand(sd + 42) - 0.5)"]
    return [sheet(thick, points, ["ox", "oy", "oz"], m, lv, let=let, count=f"({many}) * {N * R}", turn=turn, joined=own_ or None, when=f"{'' if own_ else '!'}clear_" + (f" && ({when})" if when else "")) for own_ in (True, False)]


def stones(m, many, own, near=(9, 5), far=(6, 3), **k):
    """The same stones near and from afar."""
    return [stone(m, MID, many, own, *near, **k), stone(m, FAR, many, own, *far, **{**k, "rough": "0.0"})]


def on_stone(picture, m, many, own, each, size, up, levels, seed=0, sharp="0.24", lift="0.004", tilt=22, when=None):
    """Cards laid on stones: moss, lichen, tufts in a crack. `each` cards to a stone, at heights `up` (least, most) in degrees."""
    r = lambda q: f"rand(sd + 700 + {seed} + 7 * (i % ({each})) + {q})"
    let = dict(k=f"floor(i / max(1, {each}))", **own, **planes(sharp), pt=f"floor((i % max(1, {each})) / 3)", ev=f"min(89, {up[0]} + {up[1] - up[0]} * rand(sd + 720 + {seed} + pt) + 12 * ({r(0)} - 0.5))", av=f"137.508 * pt + 80 * rand(sd + 740 + {seed} + pt) + 16 * ({r(1)} - 0.5) / max(0.15, cos(ev))", vx="cos(ev) * sin(av)", vy="sin(ev)", vz="cos(ev) * cos(av)", rv=reach_of("vx", "vy", "vz"), cs_=f"({size}) * (0.6 + 0.8 * {r(2)})",
               qx="vx * rv * sx_", qy="vy * rv * sy_", qz="vz * rv * sz_", wx="ox + qx * cos(yaw_) + qz * sin(yaw_)", wz="oz - qx * sin(yaw_) + qz * cos(yaw_)", ta="atan2(vx / sx_, vz / sz_) + yaw_", te=f"atan2(vy / sy_, sqrt(vx * vx / (sx_ * sx_) + vz * vz / (sz_ * sz_))) + {tilt} * ({r(3)} - 0.5)")
    return part("card", m, levels, [f"wx + ({lift}) * cos(te) * sin(ta) + cs_ / 2 * sin(te) * sin(ta)", f"oy + qy + ({lift}) * sin(te) - cs_ / 2 * cos(te)", f"wz + ({lift}) * cos(te) * cos(ta) + cs_ / 2 * sin(te) * cos(ta)"], size=["cs_", "cs_"], let=let, count=f"({many}) * ({each})", when=when, turn=["0 - te", "ta", 0], picture=picture)


def on_face(picture, m, many, own, each, size, levels, around, rings, low=-42, sharp="0.24", rough="0.05", lean="6", lift="0.006"):
    """Cards laid flat on the topmost faces of coarse stones, in groups of three, the first on a face that looks to the front: where a stone has few faces they lie well inside its round shape, and `on_stone` would leave its cards in the air.
    The rest is what `stone` was given."""
    N, R = around, rings
    r = lambda q: f"rand(sd + 700 + 7 * (i % ({each})) + {q})"
    let = dict(k=f"floor(i / max(1, {each}))", **own, **planes(sharp), pt=f"floor((i % max(1, {each})) / 3)", qb=f"(pt * 2 + {N - 1} + floor(2 * rand(sd + 740))) % {N}")
    for c, (da, db) in enumerate(((0, 1), (0, 0), (1, 0), (1, 1))):  # the corners of the face, as in `stone`
        a = R - 1 + da
        let |= {f"b{c}": f"(qb + {db}) % {N}", f"n{c}": f"sd + 60 + {a * N} + b{c}", f"e{c}": "89.7" if da else f"{low + (90 - low) * a / R:.2f} + {60 / R:.1f} * (rand(n{c}) - 0.5)", f"z{c}": f"360 * (b{c} + 0.5 * (rand(n{c} + 300) - 0.5) + {0.25 * (a % 2)}) / {N}",
                f"ux{c}": f"cos(e{c}) * sin(z{c})", f"uy{c}": f"sin(e{c})", f"uz{c}": f"cos(e{c}) * cos(z{c})", f"r{c}": f"({reach_of(f'ux{c}', f'uy{c}', f'uz{c}')}) * (1 + {0 if da else rough} * (rand(n{c} + 600) - 0.5))"}
        let |= {f"q{q}{c}": f"u{q}{c} * r{c} * s{q}_" for q in "xyz"}
    let |= {"wa": f"0.42 + 0.3 * ({r(0)} - 0.5)", "wb": f"0.5 + 0.4 * ({r(1)} - 0.5)"}  # where in it: up, and across
    let |= {f"m{q}": f"(1 - wa) * ((1 - wb) * q{q}0 + wb * q{q}1) + wa * q{q}2" for q in "xyz"} | {f"{e}{q}": f"q{q}{a} - q{q}{b}" for q in "xyz" for e, a, b in (("f", 1, 0), ("g", 2, 0))}
    let |= dict(hx="fy * gz - fz * gy", hy="fz * gx - fx * gz", hz="fx * gy - fy * gx", way="hy < 0 ? -1 : 1", broad="sqrt(sqrt(hx * hx + hy * hy + hz * hz))", ax_=f"{lean} * (rand(sd + 41) - 0.5)", az_=f"{lean} * (rand(sd + 42) - 0.5)")
    for v_ in "mh":  # turned as the stone is
        let |= {f"{v_}1": f"{v_}y * cos(ax_) - {v_}z * sin(ax_)", f"{v_}2": f"{v_}y * sin(ax_) + {v_}z * cos(ax_)", f"{v_}3": f"{v_}x * cos(yaw_) + {v_}2 * sin(yaw_)", f"{v_}4": f"{v_}2 * cos(yaw_) - {v_}x * sin(yaw_)", f"{v_}5": f"{v_}3 * cos(az_) - {v_}1 * sin(az_)", f"{v_}6": f"{v_}3 * sin(az_) + {v_}1 * cos(az_)"}
    let |= dict(ta="atan2(way * h5, way * h4)", te="atan2(way * h6, sqrt(h5 * h5 + h4 * h4))", cs_=f"min(({size}) * (0.6 + 0.8 * {r(2)}), 0.6 * broad)", up_=f"({lift}) + 0.002 * (i % 3)")
    return part("card", m, levels, ["ox + m5 + up_ * cos(te) * sin(ta) + cs_ / 2 * sin(te) * sin(ta)", "oy + m6 + up_ * sin(te) - cs_ / 2 * cos(te)", "oz + m4 + up_ * cos(te) * cos(ta) + cs_ / 2 * sin(te) * cos(ta)"], size=["cs_", "cs_"], let=let, count=f"({many}) * ({each})", turn=["0 - te", "ta", 0], picture=picture)


def fringe(many, own, rx, rz, long, levels, m="leaf", seed=0, picture="arching", spread="0.5", when=None):
    """Tufts of grass round the foot of something, three cards to each: rx, rz how far out, `long` the length of the blades."""
    r = lambda q: f"rand(t_ * 7 + {seed + q})"
    return rising(picture, m, many, {**own, "t_": "floor(i / 3)", "ga": f"t_ * 137.508 + 50 * {r(1)}", "gl": f"({long}) * (0.55 + 0.7 * {r(2)}) * (0.8 + 0.3 * rand(i * 3 + {seed}))", "gf": f"1 + ({spread}) * ({r(3)} - 0.35)"}, [f"({rx}) * gf * sin(ga)", "-0.012 - 0.03 * gl", f"({rz}) * gf * cos(ga)"], f"4 + 16 * rand(i * 3 + {seed + 1})", f"i * 120 + 70 * {r(5)}", "gl * 1.15", "gl", levels, when=when)


def grown(picture, m, many, own, each, long, up, levels, seed=0, sharp="0.24", wide=1.0):
    """Plants rooted on stones, their foot on the stone's own face: `each` to a stone, at heights `up` (least, most) in degrees."""
    r = lambda q: f"rand(sd + 800 + {seed} + 7 * (i % ({each})) + {q})"
    let = dict(k=f"floor(i / max(1, {each}))", **own, **planes(sharp), ev=f"{up[0]} + {up[1] - up[0]} * {r(0)}", av=f"137.508 * (i % max(1, {each})) + 80 * {r(1)}", vx="cos(ev) * sin(av)", vy="sin(ev)", vz="cos(ev) * cos(av)", rv=f"0.95 * ({reach_of('vx', 'vy', 'vz')})", gl=f"({long}) * (0.6 + 0.6 * {r(2)})", qx="vx * rv * sx_", qz="vz * rv * sz_")
    return rising(picture, m, f"({many}) * ({each})", let, ["ox + qx * cos(yaw_) + qz * sin(yaw_)", "oy + vy * rv * sy_ - 0.02", "oz - qx * sin(yaw_) + qz * cos(yaw_)"], f"12 + 30 * {r(3)}", f"av + yaw_ + 60 * ({r(4)} - 0.5)", f"gl * {wide}", "gl", levels)


# ------------------------------------------------------------------ a heap
def heap(rows, N, m, lv, own=None, many="1", wob=0.1, jag="0.05", furrow="0", when=None, joined=True, pick=None, thick=0.003):
    """A pile: rings of flat faces from its foot to its top. `rows`: (how far out, how high), from the outermost to the middle, which must be (0, 1).
    `own`: ox, oz (and oy) its middle, sx_, sz_, sy_ its sizes, sd its number; `wob` how far its outline wanders, `jag` how rough it is, `furrow` how deep the rain has cut it from top to foot."""
    own = own or dict(ox="0", oz="0", sx_="w / 2", sz_="d / 2", sy_="h", sd="0")
    out = []
    for j, ((t0, y0), (t1, y1)) in enumerate(zip(rows, rows[1:])):
        let, points = dict(k=f"floor(i / {N})", qb=f"i % {N}", **own), []
        for c, (da, db) in enumerate(((0, 1), (0, 0), (1, 0), (1, 1))):
            t, y = ((t0, y0), (t1, y1))[da]
            t = max(t, TIP)
            let |= {f"b{c}": f"(qb + {db}) % {N}", f"n{c}": f"sd + {(j + da) * N} + b{c}", f"z{c}": f"360 * b{c} / {N}", f"f{c}": f"{t} * (1 + {wob} * (sin(2 * z{c} + 360 * rand(sd + 901)) + sin(3 * z{c} + 360 * rand(sd + 902)) - 1) / 2 + {jag} * (rand(n{c} + 300) - 0.5) + {furrow} * (rand(sd + 700 + b{c}) - 0.5))"}
            points.append([f"f{c} * sx_ * sin(z{c})", f"sy_ * ({y}" + (f" + {jag} * {min(y, 0.6, 1.6 * (1 - y)):.2f} * (rand(n{c} + 600) - 0.5))" if 0 < y < 1 else ")"), f"f{c} * sz_ * cos(z{c})"])
        out.append(sheet(thick, points, ["ox", own.get("oy", 0), "oz"], m, lv, let=let, count=f"({many}) * {N}", joined=joined or None, when=when, pick=pick))
    return out


TIP = 0.004  # how wide the hole at a top is, against its foot: two corners in one place have no way to look

def low_heap(steps, N, m, lv, own=None, **k):
    """A broad, low pile whose height at the share t of the way out is LOW(t)."""
    return heap([(t, 1 if t == 0 else (1 - t * t) ** 1.4 if t < 1 else -0.02) for t in steps], N, m, lv, own, **k)


LOW = lambda t: f"pow(max(0, 1 - ({t}) * ({t})), 1.4)"
OVER = lambda seed=0: dict(ga=f"i * 137.508 + 360 * rand({seed + 3})", gt="sqrt((i + 0.5) / n)")  # spread over the round of a low heap


def wander(degrees, seed, wob=0.12):
    """How an irregular outline swells and sinks on its way round."""
    return f"(1 + {wob} * (sin(2 * ({degrees}) + 360 * rand({seed})) + sin(3 * ({degrees}) + 360 * rand({seed + 1})) - 1.4) / 2)"


def blot(points, a, b, seed, wob=0.12, out="0"):
    """An irregular outline (x, -z), anticlockwise, of half sizes a and b."""
    return [[f"(({a}) * {wander(f'{360 * k / points:.2f}', seed, wob)} + {out}) * {cos(2 * pi * k / points):.4f}", f"(({b}) * {wander(f'{360 * k / points:.2f}', seed, wob)} + {out}) * {sin(2 * pi * k / points):.4f}"] for k in range(points)]


def flagstone(points, a, b, thick, at, m, lv, many, own, uneven=0.3, soft=0.4, tilt="8", yaw="360 * rand(sd + 22)", **k):
    """A flat stone with an irregular outline, lying; `own` gives sd, its number; `at` is its middle."""
    q = [f"(1 + {uneven} * (rand(sd + {j}) - 0.6))" for j in range(points)]
    line = [[f"({a}) * {cos(2 * pi * j / points):.4f} * {q[j]}", f"({b}) * {sin(2 * pi * j / points):.4f} * {q[j]}"] for j in range(points)]
    return prism("tk", line, at, m, lv, let={**own, "tk": thick}, count=many, turn=[f"-90 + {tilt} * (rand(sd + 21) - 0.5)", yaw, f"{tilt} * (rand(sd + 23) - 0.5)"], round=f"{soft} * tk" if soft else None, **k)


# ------------------------------------------------------------------ rocks: a big one and what lies round it
LIE = dict(big="k == 0 ? 1 : 0", sc="big ? 1 : (0.86 - 0.34 * k / num) * (0.7 + 0.4 * rand(k + 11))", sx_="min(w, d) * 0.29 * sc * (0.9 + 0.35 * rand(k + 12))", sz_="min(w, d) * 0.29 * sc * (0.8 + 0.3 * rand(k + 13))", top_="big ? h : min(h * 0.85, max(sx_, sz_) * (1.5 - 1.0 * flat) * (0.8 + 0.4 * rand(k + 14)))", oy="top_ * 0.36", sy_="top_ * 0.7",
           la="k * 137.508 + 360 * rand(15) + 30 * rand(k + 16)", lr="(big ? 0.35 : 0.72 + 0.28 * rand(k + 17)) * (0.6 + 0.45 * apart)", ox="(w / 2 - sx_) * lr * sin(la)", oz="(d / 2 - sx_) * lr * cos(la)", yaw_="360 * rand(k + 18)", sd="1000 * (k + 1)")


def shifted(own, by):
    """The same stones counted from the one numbered `by`."""
    return {"kk": f"k + {by}", **{a: re.sub(r"\bk\b", "kk", b) for a, b in own.items()}}


REST = shifted(LIE, 3)
rocks = recipe("rocks", "Rocks", M + "garden stones of 20 cm to 1.20 m, buried to about a tenth of their height; 2,600 kg per cubic metre", ["w", "h", "d"],
    [W(1.6, 0.5, 5), D(1.6, 0.5, 5), H(0.7, 0.2, 2.6), count("num", "Quantidade", "How many", 7, 1, 11), ratio("apart", "Espalhamento", "Spread", 0.6, when="num > 1"), only("num > 1", FLAT(0.35)), MOSS(), GRASS(), ROCK(), BLADE()],
    [stones("rock", "min(num, 3)", LIE, (10, 6), (6, 3)), stones("rock", "max(0, num - 3)", REST, (6, 3), (5, 2)),
     on_stone("clump", "moss_rock", "min(num, 3)", LIE, "round(18 * moss)", "0.17 * max(sx_, sz_) + 0.02", (38, 90), ALL, tilt=8), fringe("3 * round(18 * grass)", {}, "w * 0.40", "d * 0.40", "clamp(0.34 * h, 0.08, 0.3)", MID), fringe("3 * round(6 * grass)", {}, "w * 0.40", "d * 0.40", "clamp(0.4 * h, 0.09, 0.34)", FAR, seed=400)],
    over="0.16 + 0.12 * h", loose=True, below="0.12 * h + 0.05", facts=[fact("stones", "Pedras", "Stones", "num")])

# ------------------------------------------------------------------ boulder: one great round block, whole or split by the sun and the rain
HALF = dict(side="k == 0 ? 1 : -1", sx_="w * 0.52", sz_="d * 0.52", sy_="h * 0.66", oy="h * 0.36", ox="split ? (k == 0 ? -1 : 1) * gap : 0", oz="0", yaw_="0", sd="4000")
CHIP = dict(sx_="0.09 * (w + d) / 2 * (0.6 + 0.9 * rand(k + 31))", sz_="sx_ * (0.7 + 0.4 * rand(k + 32))", sy_="sx_ * 0.6", oy="sy_ * 0.45", ca="k * 137.508 + 360 * rand(33)", ox="(w / 2 - sx_) * (1.02 + 0.14 * rand(k + 34)) * sin(ca)", oz="(d / 2 - sx_) * (1.02 + 0.14 * rand(k + 34)) * cos(ca)", yaw_="360 * rand(k + 35)", sd="3000 + 1000 * k")
boulder = recipe("boulder", "Boulder", M + "granite boulder rounded by the rain, of 1 to 6 m, often split in half; 2,650 kg per cubic metre", ["w", "h", "d"],
    [W(2.6, 0.9, 7), D(2.2, 0.9, 7), H(1.7, 0.6, 5), ratio("soft", "Arredondamento", "Roundness", 0.7), switch("split", "Partido ao meio", "Split in two", True), count("chips", "Lascas no chão", "Chips at its foot", 5, 0, 8), MOSS(0.5), GRASS(), ROCK("rock_pale"), BLADE()],
    [stone("rock", MID, "split ? 2 : 1", HALF, 14, 9, sharp="0.4 - 0.32 * soft", rough="0.035", lean="0", cut=("side * 0.96", "side * 0.17", "side * 0.21", "split ? 0 : 100")), stone("rock", FAR, "split ? 2 : 1", HALF, 8, 4, sharp="0.4 - 0.32 * soft", rough="0", lean="0", cut=("side * 0.96", "side * 0.17", "side * 0.21", "split ? 0 : 100")),
     stone("rock", MID, "chips", CHIP, 6, 3), on_stone("clump", "moss_rock", "1", {**HALF, "ox": "0"}, "round(45 * moss)", "0.07 * w + 0.02", (50, 90), ALL, sharp="0.4 - 0.32 * soft", tilt=2, lift="0 - 0.012"), on_stone("clump", "lichen", "1", {**HALF, "ox": "0"}, "14", "0.022 * w + 0.01", (24, 80), NEAR, seed=300, sharp="0.4 - 0.32 * soft", tilt=2, lift="0 - 0.006"),
     fringe("3 * round(20 * grass)", {}, "w * 0.5", "d * 0.5", "clamp(0.2 * h, 0.12, 0.45)", MID, spread="0.25"), fringe("3 * round(6 * grass)", {}, "w * 0.5", "d * 0.5", "clamp(0.24 * h, 0.14, 0.5)", FAR, seed=400, spread="0.25")],
    dict(gap="0.035 * w"), over="0.3 + 0.12 * h + 0.09 * max(w, d)", loose=True, below="0.12 * h + 0.05", facts=[fact("mass", "Peso, cerca de", "Weight, about", "round(w * h * d * 0.52 * 2.65 * 10) / 10", "t")])

# ------------------------------------------------------------------ a wall of layered rock
LAYER = dict(ly="floor(i / nb)", bx="i % nb", sd="100 * (i + 1)", y0="ly > 0 ? h * (ly + 0.9 * (rand(ly + 41) - 0.5)) / nl : -0.08 - 0.5 * w * abs(tan(dip))", y1="h * (ly + 1 + (ly < nl - 1 ? 0.9 * (rand(ly + 42) - 0.5) : 0)) / nl", cut0="bx == 0 ? (0.03 + 0.11 * ly / nl) * rand(ly * 3 + 43) * 1.6 : (bx + 0.7 * (rand(ly * 9 + bx + 44) - 0.5)) / nb", cut1="bx == nb - 1 ? 1 - (0.03 + 0.11 * ly / nl) * rand(ly * 3 + 45) * 1.6 : (bx + 1 + 0.7 * (rand(ly * 9 + bx + 45) - 0.5)) / nb",
             x0="-w / 2 + w * cut0 + 0.004", x1="-w / 2 + w * cut1 - 0.004", zf="d / 2 - lean_ * (ly + 0.5) / nl - d * rough * (0.30 * rand(ly * 5 + 7) + 0.16 * rand(sd + 1))", dp="d * (0.03 + 0.26 * rough)", warp="0.55 + 1.1 * rand(ly * 5 + bx + 9)")
FRONT_ = [(0, 0), (0.03, 0.55), (0.09, 0.8), (0.13, 0.35), (0.2, 0.95), (0.29, 1), (0.33, 0.6), (0.4, 0.8), (0.46, 0.25), (0.5, 0.9), (0.6, 1), (0.67, 0.7), (0.71, 0.15), (0.77, 0.9), (0.88, 1), (0.93, 0.6), (0.97, 0.75), (1, 0)]
FALLEN = dict(sx_="(0.05 + 0.07 * rand(k + 51)) * min(5, min(w, 2.4 * h))", sz_="sx_ * (0.7 + 0.4 * rand(k + 52))", sy_="sx_ * (0.6 + 0.3 * rand(k + 53))", oy="sy_ * 0.45", ox="(w - 2 * sx_) * ((k + 0.5 + 0.8 * (rand(k + 54) - 0.5)) / max(1, fallen) - 0.5)", oz="d / 2 + sz_ * (0.3 + 0.8 * rand(k + 55))", yaw_="360 * rand(k + 56)", sd="1000 * (k + 5)")
rock_wall = recipe("rock_wall", "Rock face", M + "sandstone cliff in layers 10 to 60 cm thick, tilted 2 to 6 degrees, some projecting and others recessed, 2 to 10 m high; fallen blocks at the foot", ["w", "h", "d"],
    [W(4.2, 1.5, 14), H(3, 1, 10), length("d", "Profundidade", "Depth", 1.3, 0.6, 4, "z"), length("bed", "Espessura das camadas", "Layer thickness", 0.24, 0.12, 0.8), ratio("rough", "Saliências", "Roughness", 0.6), ratio("batter", "Recuo no alto", "Setback at the top", 0.35), count("fallen", "Blocos caídos", "Fallen blocks", 5, 0, 7), GRASS(), ROCK("rock_ochre"), ROCK("rock_brown", "Camadas intercaladas", "Layers between", "band"), BLADE()],
    [prism("y1 - y0 - 0.008", [*[[f"x0 + (x1 - x0) * pow({t}, warp)", f"min(d / 2 - 0.1 - 0.12 * d * rough, dp * {1 - o:.2f} * (0.3 + 1.6 * rand(sd + {j + 2})) - zf)"] for j, (t, o) in enumerate(FRONT_)], ["x1", "d / 2 - 0.06"], *[[f"x1 + (x0 - x1) * {t}", f"d / 2 - 0.02 - 0.12 * d * rough * rand(sd + {60 + j})"] for j, t in enumerate((0.12, 0.31, 0.45, 0.64, 0.8, 0.93))], ["x0", "d / 2 - 0.06"]], [0, "(y0 + y1) / 2", 0], ["rock", "band"], MID, let=LAYER, count="nl * nb", turn=[-90, 0, "dip"], round="min(0.03, (y1 - y0) * 0.2)", pick="rand(ly + 60) < 0.3 ? 1 : 0"),
     box("x1 - x0", "y1 - y0", "max(0.1, zf + d / 2 - 0.02 - 0.5 * dp)", ["(x0 + x1) / 2 * cos(dip)", "(y0 + y1) / 2 + (x0 + x1) / 2 * sin(dip) - (y1 - y0) / 2", "(zf - d / 2 - 0.5 * dp) / 2"], ["rock", "band"], FAR, let=LAYER, count="nl * nb", turn=[0, 0, "dip"], pick="rand(ly + 60) < 0.3 ? 1 : 0", hide="back bottom left right"),
     box("w * 0.70", "h * 0.86", "d * 0.2", [0, 0, "-d * 0.2"], "rock", ALL, hide="bottom", turn=[0, 0, "dip"]), stone("rock", MID, "fallen", FALLEN, 6, 3), stone("rock", FAR, "fallen", FALLEN, 4, 1, rough="0"),
     rising("arching", "leaf", "round(grass * 9 * min(w, 8))", dict(gx="(i + rand(i + 71)) / n - 0.5", gl="(0.18 + 0.2 * rand(i + 72)) * min(1.3, 0.6 + 0.2 * h)"), ["gx * w * 0.66", "h - 0.06 + gx * w * 0.66 * tan(dip)", "d * (-0.4 + 0.55 * rand(i + 73)) - lean_ * 0.6"], "10 + 30 * rand(i + 74)", "300 * (rand(i + 75) - 0.5)", "gl * 1.2", "gl", ALL),
     rising("arching", "leaf", "round(grass * nl * 1.2)", dict(ly="1 + floor(rand(i + 80) * (nl - 1.01))", gl="0.14 + 0.16 * rand(i + 81)"), ["w * 0.9 * (rand(i + 82) - 0.5)", LAYER["y0"], "d / 2 - lean_ * ly / nl - 0.2 * d * rough"], "40 + 30 * rand(i + 83)", "90 * (rand(i + 84) - 0.5)", "gl * 1.3", "gl", MID),
     rising("arching", "leaf", "round(grass * 8 * min(w, 8))", dict(gx="(floor(i / 2) + rand(floor(i / 2) + 91)) / ceil(n / 2) - 0.5", gl="0.12 + 0.18 * rand(i + 92)"), ["gx * w", -0.02, "d / 2 + 0.3 * rand(floor(i / 2) + 93) - 0.02"], "4 + 20 * rand(i + 94)", "90 * i + 60 * (rand(i + 95) - 0.5)", "gl * 1.4", "gl", ALL)],
    dict(dip="(rand(3) > 0.5 ? 1 : -1) * min(6, atan2(0.25 * h, w))", nl="clamp(round(h / bed), 4, 24)", nb="clamp(round(w / 5), 1, 3)", lean_="batter * d * 0.5"), over="0.45 + 0.12 * d + 0.17 * min(5, min(w, 2.4 * h))", loose=True, below="0.3 + 0.5 * w * abs(tan(dip))", facts=[fact("layers", "Camadas", "Layers", "nl")])

# ------------------------------------------------------------------ pebbles, gravel, leaves: what covers the ground
TONES = ["pebble_grey", "pebble_brown", "pebble_pale", "pebble_ochre", "marble_white", "pebble_pale", "marble_warm", "marble_white", "pebble_dark", "granite_black", "pebble_dark", "marble_black"]
GRID = dict(gx="i % nx", gz="floor(i / nx)", sd="40 * (i + 3)", px="-w / 2 + (gx + 0.5 + 0.5 * (gz % 2) - 0.25 + 0.5 * (rand(sd + 31) - 0.5)) * w / nx", pz="-d / 2 + (gz + 0.5 + 0.5 * (rand(sd + 32) - 0.5)) * d / nz", q_="max(abs(px) / (w / 2), abs(pz) / (d / 2))", ps="cell * (0.52 + 0.2 * rand(sd + 33))")
pebbles = recipe("pebbles", "Pebbles", M + "rounded river pebble of 3 to 15 cm, in a layer of 5 to 8 cm on a membrane; about 80 kg per square metre", ["w", "tall", "d"],
    [W(0.9, 0.3, 3), D(0.75, 0.3, 3), length("size", "Tamanho dos seixos", "Pebble size", 0.085, 0.03, 0.2), FLAT(0.45), ratio("loose_", "Soltos em volta", "Stray ones", 0.4), choice("tone", "Cor", "Colour", "river", ("river", "De rio, misturados", "River, mixed"), ("white", "Brancos", "White"), ("black", "Pretos", "Black")), SAND("dune_grey")],
    [upright(blot(18, "w / 2 * 0.98", "d / 2 * 0.98", 5, 0.05), "tall * 0.12", [0, 0, 0], "sand", ALL),
     *[flagstone(points, "ps", "ps * (0.62 + 0.22 * rand(sd + 34))", "ps * (1.15 - 0.7 * flat) * (0.8 + 0.35 * rand(sd + 35))", ["px", "tall * 0.12 + tk * 0.3 + (rand(sd + 36) < 0.22 ? tk * 0.4 : 0)", "pz"], TONES, lv, "nx * nz", GRID, uneven=0.12, soft=0.47, tilt="30", pick="tone * 4 + floor(rand(sd + 37) * 3.99)", when=f"{share} && rand(sd + 38) < 0.99 - 0.6 * step(0.93, q_)") for points, lv, share in ((8, MID, "rand(sd + 39) < 0.78"), (10, NEAR, "rand(sd + 39) >= 0.78"))],
     *[flagstone(5, "ps", "ps * 0.7", "ps * 0.6", ["px", "tall * 0.12 + tk * 0.2", "pz"], TONES, FAR, "min(13, nx * nz)", dict(SPOT, sd="40 * (i + 3)", px="ux * w * 0.92", pz="uz * d * 0.92", ps="cell * 0.6 + 0.06 * sqrt(w * d)"), soft=None, pick="tone * 4 + floor(rand(sd + 37) * 3.99)")],
     flagstone(10, "ps", "ps * 0.7", "ps * 0.7", ["(w / 2 + size * (0.2 + 1.6 * rand(sd + 32))) * sin(sa) * 1.05", "tk * 0.38", "(d / 2 + size * (0.2 + 1.6 * rand(sd + 32))) * cos(sa) * 1.05"], TONES, NEAR, "round(loose_ * 24)", dict(sd="40 * i + 30000", sa="i * 137.508", ps="size * (0.25 + 0.3 * rand(sd + 33))"), uneven=0.12, soft=0.47, tilt="10", pick="tone * 4 + floor(rand(sd + 37) * 3.99)")],
    dict(cell="max(size, sqrt(w * d / 380))", tall="size * 0.5 + 0.03", nx="max(3, floor(w / cell))", nz="max(3, floor(d / cell))"), over="0.05 + 2.2 * size + 0.04 * max(w, d)", loose=True, below=0.02, fixed="y", facts=[fact("mass", "Peso, cerca de", "Weight, about", "round(w * d * 80)", "kg")])

STONES = ["rock_grey", "rock_pale", "rock_pale", "rock_brown"]
gravel = recipe("gravel", "Gravel", M + "crushed stone no. 1 and 2 of 10 to 25 mm, no. 3 of 25 to 50 mm, gravel of 5 to 80 mm; 1,500 kg per cubic metre, natural slope of 35 to 40 degrees", ["w", "h", "d"],
    [W(1.3, 0.5, 6), D(1.05, 0.5, 6), H(0.13, 0.03, 0.8), length("size", "Tamanho das pedras", "Stone size", 0.055, 0.02, 0.14), ratio("loose_", "Soltas em volta", "Stray ones", 0.5), switch("earth_mix", "Terra misturada", "Mixed with earth", False), ROCK("rock_grey", "Pedra principal", "Main stone")],
    [low_heap((1, 0.86, 0.68, 0.46, 0.22, 0), 14, ["crushed", "clay_brown"], MID, pick="earth_mix && rand(sd + 500 + i * 7) < 0.45 ? 1 : 0", jag="0.12"), *[upright(blot(12, f"w / 2 * {t}", f"d / 2 * {t}", 901, 0.1), f"h * {y}", [0, 0, 0], "crushed", FAR) for t, y in ((0.98, 0.22), (0.78, 0.58), (0.45, 0.95))],
     *[flagstone(5, "ps", "ps * (0.6 + 0.3 * rand(sd + 34))", "ps * (0.45 + 0.5 * rand(sd + 35))", ["gt * gr * w / 2 * sin(ga)", f"h * {LOW('gt')} * (gt > 1 ? 0 : 1) + tk * 0.36", "gt * gr * d / 2 * cos(ga)"], ["rock", *STONES], lv, many, dict(ga="i * 137.508", sd=f"40 * i + {seed}", gt="sqrt((i + 0.5) / n) * (1.06 + 0.28 * loose_ * rand(sd + 30))", gr=f"{0.94}", ps="size * (0.36 + 0.4 * rand(sd + 33))"), uneven=0.7, soft=None, tilt="70", pick="rand(sd + 37) < 0.55 ? 0 : 1 + floor(rand(sd + 38) * 3.99)") for lv, many, seed in ((MID, "min(100, num)", 5000), (NEAR, "max(0, num - 100)", 20000))]],
    dict(num="clamp(round(w * d / (size * size) * 0.6), 60, 330)"), over="0.06 + 0.2 * max(w, d)", loose=True, below=0.03, facts=[fact("volume", "Volume, cerca de", "Volume, about", "round(w * d * h * 0.35 * 100) / 100", "m3")])

LEAF_TONES = ["leaf_dry", "leaf_ochre", "leaf_umber", "leaf_dry", "leaf_straw"]
FALLEN_LEAF = lambda seed, big: dict(OVER(seed), sd=f"20 * i + {seed}", gq=f"gt * (0.72 + 0.5 * apart * rand(sd + 1))", ls=f"size * {big} * (0.65 + 0.6 * rand(sd + 2))", tilt_="(rand(sd + 3) - 0.4) * (gq < 0.8 ? 46 : 14)", ya="360 * rand(sd + 4)", px="gq * w / 2 * sin(ga)", pz="gq * d / 2 * cos(ga)", up_=f"h * 0.93 * {LOW('gq / 0.86')}")
dry_leaves = recipe("dry_leaves", "Dry leaves", M + "fallen leaves of 5 to 15 cm; swept pile 10 to 40 cm high; 60 to 100 kg per cubic metre", ["w", "h", "d"],
    [W(1.7, 0.5, 5), D(1.5, 0.5, 5), H(0.24, 0.03, 0.7), length("size", "Tamanho das folhas", "Leaf size", 0.1, 0.05, 0.2), ratio("many", "Quantidade", "How many", 0.7, 0.2, 1), ratio("apart", "Espalhamento", "Spread", 0.6), ratio("green", "Folhas ainda verdes", "Still green ones", 0.05), count("twigs", "Gravetos", "Twigs", 4, 0, 10)],
    [*[low_heap((1, 0.8, 0.55, 0.28, 0), 12, m, lv, own=dict(ox="0", oz="0", sx_="w * 0.43", sz_="d * 0.43", sy_="h * 0.93", sd="0"), jag="0.05") for m, lv in (("leaf_umber", MID), ("leaf_litter", FAR))],
     *[card_(pic, [*LEAF_TONES, "leaf_fresh"], "ls * 0.86", "ls", much, {}, ["px + ls / 2 * cos(tilt_) * sin(ya)", "up_ + 0.004 + 0.03 * h * rand(sd + 5) + ls * step(0, 0 - tilt_) * abs(sin(tilt_)) * 0.9", "pz + ls / 2 * cos(tilt_) * cos(ya)"], ["-90 + tilt_", "ya", 0], lv, more=FALLEN_LEAF(seed, big), pick="rand(sd + 6) < green ? 5 : floor(rand(sd + 7) * 4.99)") for pic, lv, much, seed, big in (("leaf", MID, "round(255 * many)", 100, 1.15), ("leaf", NEAR, "round(180 * many)", 9000, 1.05), ("clump", FAR, "round(50 * many)", 26000, 1.9))],
     tube("0.003 + 0.004 * rand(i + 41)", [["-tl", 0, 0], ["-tl * 0.2", "0.01", "tl * 0.12"], ["tl", 0.004, "-tl * 0.05"]], ["w * 0.36 * sin(i * 137.5 + 40)", f"h * {LOW('0.72')} + 0.02", "d * 0.36 * cos(i * 137.5 + 40)"], "bark_dry", MID, let=dict(tl="0.1 + 0.16 * rand(i + 42)"), count="twigs", turn=[0, "360 * rand(i + 43)", "12 * (rand(i + 44) - 0.5)"])],
    over="0.1 + 0.16 * max(w, d) + size", loose=True, below=0.03)

# ------------------------------------------------------------------ a dune: gentle where the wind climbs it, 33 degrees where the sand slides
CREST = lambda u: f"(form == 0 ? d * (-0.06 + 0.44 * {u} * {u}) : d * 0.10 * sin({u} * 210 + 360 * rand(4)))"
TOP = lambda u: f"(hs * pow(max(0, 1 - {u} * {u}), 0.8) * (1 + 0.10 * sin({u} * 250 + 360 * rand(5)) - 0.05))"
BACK = lambda u: f"(form == 0 ? d * (-0.5 + 0.88 * pow(abs({u}), 3)) : {CREST(u)} - d * 0.42 * sqrt(max(0, 1 - {u} * {u})))"
WIND, LEE = 15, 3  # rows of its two sides near by


def dune_at(u, v):
    """A point of the dune: u from side to side, v from the back (0) over the crest (1) to the foot of the slip face (2)."""
    return [f"{u} * w / 2", f"{TOP(u)} * ({v} < 1 ? pow(sin(90 * min(1, {v})), 1.25) : 2 - {v}) - 0.03 * step(0.999, abs({v} - 1)) - 0.06 * step(0.999, abs({u}))", f"({v} < 1 ? {BACK(u)} + ({CREST(u)} - {BACK(u)}) * {v} : {CREST(u)} + ({v} - 1) * {TOP(u)} * 1.5)"]


def dune_faces(C, wind, lee, lv):
    let, points = dict(q=f"i % {C}", j=f"floor(i / {C})"), []
    for c, (da, db) in enumerate(((0, 0), (0, 1), (1, 1), (1, 0))):
        let |= {f"u{c}": f"sin(90 * ((q + {1 - db}) / {C / 2} - 1))", f"v{c}": f"(j + {da}) < {wind} ? (j + {da}) / {wind} : 1 + (j + {da} - {wind}) / {lee}"}
        x, y, z = dune_at(f"u{c}", f"v{c}")
        let |= {f"x{c}": x, f"y{c}": y, f"z{c}": z}
        points.append([f"x{c}", f"y{c}", f"z{c}"])
    return sheet(0.004, points[::-1], [0, 0, 0], "sand", lv, let=let, count=C * (wind + lee), joined=True)


sand_dune = recipe("sand_dune", "Sand dune", M + "windward side of 10 to 15 degrees, slip face of 32 to 34 degrees, crescent-shaped barchan with the horns pointing downwind; ripples of 8 to 15 cm", ["w", "hs", "d"],
    [W(7, 2, 24), D(6, 3, 20, "Profundidade", "Depth"), H(1.3, 0.25, 4), choice("form", "Forma", "Form", "crescent", ("crescent", "Meia-lua", "Crescent"), ("ridge", "Cordão", "Ridge")), ratio("grass", "Capim de praia", "Beach grass", 0.4), SAND("dune_gold_wind"), stuff("leaf", "Cor do capim", "Grass colour", "leaf_straw", "leaf", "grass > 0")],
    [dune_faces(20, WIND, LEE, NEAR), dune_faces(12, 7, 2, [1, 1]), dune_faces(10, 4, 1, FAR),
     *[rising(p, "leaf", many, dict(gc="i % 9", ru="0.9 * (rand(gc + 71) * 2 - 1)", rv="gc % 3 == 0 ? 0.15 + 0.5 * rand(gc + 72) : 1.75 + 0.3 * rand(gc + 73)", gl="(0.35 + 0.35 * rand(i + 74)) * clamp(0.5 + 0.35 * h, 0.4, 1.2)"), [dune_at("ru", "rv")[0] + " + 0.3 * gl * sin(i * 80)", f"max(-0.01, {dune_at('ru', 'rv')[1]}) - 0.02", dune_at("ru", "rv")[2] + " + 0.3 * gl * cos(i * 80)"], "10 + 26 * rand(i + 75)", "i * 137.5", "gl", "gl", lv) for p, many, lv in (("arching", "round(grass * 36)", ALL), ("arching", "round(grass * 27)", MID), ("tuft", "round(grass * 17)", NEAR))]],
    dict(hs="min(h, 0.27 * d)"), over="0.3 * hs + 0.6", loose=True, below=0.05, facts=[fact("volume", "Areia, cerca de", "Sand, about", "round(w * d * hs * 0.3 * 10) / 10", "m3")])

# ------------------------------------------------------------------ cliff
SCREE = dict(sx_="(0.05 + 0.08 * rand(k + 51)) * min(w, 1.6 * h)", sz_="sx_ * (0.7 + 0.4 * rand(k + 52))", sy_="sx_ * (0.7 + 0.3 * rand(k + 53))", oy="sy_ * 0.42", ox="(w - 2 * sx_) * ((k + 0.5 + 0.8 * (rand(k + 54) - 0.5)) / 6 - 0.5)", oz="d * 0.5 - sz_ * (0.2 + 0.5 * rand(k + 55))", yaw_="360 * rand(k + 56)", sd="1000 * (k + 9)")
ROUND = lambda a, r: [f"(w / 2 * ({r}) * (({a}) < 0 ? -1 : 1) * pow(abs(sin({a})), 0.85))", f"(0.18 * d + ({r}) * (abs({a}) < 90 ? 0.32 * d : -0.68 * d) * pow(abs(cos({a})), 0.85))"]  # (x, z)


def eased_rim(a):
    """How high the rock's edge stands at the angle a from the front: it dies away into the hill behind."""
    t = f"clamp((116 - abs({a})) / 50, 0, 1)"
    return f"(0.90 * h * {t} * {t} * (3 - 2 * {t}) * (1 + 0.04 * sin(3 * ({a}) + 360 * rand(3))))"


CRACK = lambda e, C: f"(128 * (2 * ({e}) / {C} - 1) + (({e}) > 0.5 && ({e}) < {C} - 0.5 ? 130 / {C} * (rand(({e}) * 13 + 20) - 0.5) : 0))"  # the angle of crack e
BED = lambda l, S: f"(({l}) < 0.5 ? -0.04 : ({l}) > {S} - 0.5 ? 1 : (({l}) + 0.7 * (rand(({l}) * 7 + 60) - 0.5)) / {S})"  # the share of the height at which bed l ends
OUT = lambda c, s, S: f"(1 - 0.13 * ({s}) / {S} - (0.07 + 0.21 * sharp) * (({s}) > {S} - 1.5 ? 0.35 : 1) * (0.55 * rand(({c}) * 31 + ({s}) * 7 + 100) + 0.2 * rand(({c}) * 11 + 400) + 0.25 * rand(({s}) * 17 + 500)))"  # how far out the block in column c and bed s stands


def crag(C, S, lv):
    """One closed face of blocks: every bed and every column stands at its own depth, and what lies between two of them is a ledge or the side of a crack."""
    let, points = dict(qa=f"i % (2 * {C} - 1)", qb=f"floor(i / (2 * {C} - 1))"), []
    for k, (da, db) in enumerate(((0, 0), (0, 1), (1, 1), (1, 0))):
        let |= {f"a{k}": f"qa + {da}", f"b{k}": f"qb + {db}", f"c{k}": f"floor(a{k} / 2)", f"s{k}": f"min(floor(b{k} / 2), {S} - 1)", f"g{k}": CRACK(f"(c{k} + a{k} % 2)", C) + f" + (a{k} % 2 ? -0.7 : 0.7)",  # a crack is a hand wide
                
                f"r{k}": f"b{k} > 2 * {S} - 0.5 ? 0.6 : {OUT(f'c{k}', f's{k}', S)} + 0.04 * (rand(a{k} * 9 + b{k} * 41 + 700) - 0.5)", f"y{k}": f"max({eased_rim(f'g{k}')}, 0.05 * h) * {BED(f'min(s{k} + b{k} % 2 + (b{k} > 2 * {S} - 0.5 ? 1 : 0), {S})', S)} + 0.02 * h * (rand(floor((a{k} + 1) / 2) * 5 + floor((b{k} + 1) / 2) * 23 + 900) - 0.5) + (b{k} % 2 ? -0.008 : 0.008) * h - 0.02"}
        x, z = ROUND(f"g{k}", f"r{k}")
        points.append([x, f"y{k}", z])
    return sheet(0.003, points, [0, 0, 0], "rock", lv, let=let, count=f"(2 * {C} - 1) * 2 * {S}", joined=True)


def on_hill(a, q):
    """A point of the turf: q from the top (0) to its edge (1), which lies on the rock in front and on the ground behind."""
    rim = f"({eased_rim(a)})"
    return [ROUND(a, f"({q}) * (1 - 0.24 * min(1, {rim} / (0.15 * h)))")[0], f"({rim} + (0.98 * h - {rim}) * (0.5 + 0.5 * cos(180 * clamp((({q}) - 0.04) / 0.96, 0, 1))) + (({q}) > 0.99 ? -0.05 - {rim} * ({rim} < 0.35 * h ? 1 : 0.1) : 0.05 * ({q}) * min(1, {rim} / (0.5 * h))))", ROUND(a, f"({q}) * (1 - 0.24 * min(1, {rim} / (0.15 * h)))")[1]]


def turf(A, rows, lv):
    let, points, share = dict(qa=f"i % {A}", qb=f"floor(i / {A})"), [], lambda b: " : ".join(f"({b}) < {k + 0.5} ? {q}" for k, q in enumerate(rows[:-1])) + f" : {rows[-1]}"
    for k, (da, db) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        let |= {f"g{k}": f"360 * (qa + {da}) / {A} - 180", f"q{k}": share(f"qb + {db}")}
        points.append(on_hill(f"g{k}", f"q{k}"))
    return sheet(0.004, points, [0, 0, 0], ["grass", "earth"], lv, let=let, count=A * (len(rows) - 1), joined=True, pick=f"grass < 0.2 || qb > {len(rows) - 2.5} && abs(g0 + {180 / A}) < 125 ? 1 : 0")  # a lip of bare earth over the rock


cliff_piece = recipe("cliff_piece", "Cliff", M + "crag of 3 to 20 m in beds of 0.5 to 1.5 m with fractures every 1 to 3 m, top with soil and grass, blocks of 30 cm to 1.50 m fallen at the foot; hill behind that runs out into the terrain", ["w", "h", "d"],
    [W(6.5, 2.5, 20), H(4.6, 1.5, 16), length("d", "Profundidade com a encosta", "Depth with its hill", 8, 2.5, 20, "z"), count("masses", "Fendas", "Cracks", 4, 2, 4), ratio("sharp", "Relevo da face", "Relief of the face", 0.6), switch("scree", "Pedras caídas", "Scree", True), GRASS(0.6), ROCK("rock_brown"), EARTH("clay_brown", "Terra", "Earth"), BLADE()],
    [crag("cols", "beds_", MID), crag("7", "2", FAR), stone("rock", MID, "scree ? 6 : 0", SCREE, 5, 2), box("1.6 * sx_", "1.35 * sy_", "1.6 * sz_", ["ox", -0.05, "oz"], "rock", FAR, let=dict(k="i", **SCREE), count="scree ? 6 : 0", turn=[180, "yaw_", 0], taper=0.7, hide="top"), turf(22, (TIP, 0.22, 0.42, 0.6, 0.78, 0.93, 1), MID), turf(14, (TIP, 0.45, 0.93, 1), FAR),
     *[rising(p, "leaf", many, dict(ga="i < n / 2 ? 230 * (rand(i * 5 + 71) - 0.5) : 360 * rand(i * 5 + 71) - 180", gq="i < n / 2 ? 0.93 : 0.2 + 0.7 * rand(i * 5 + 72)", gl="(0.2 + 0.2 * rand(i * 5 + 73)) * clamp(0.5 + 0.12 * h, 0.7, 1.6)"), [on_hill("ga", "gq")[0], on_hill("ga", "gq")[1] + " - 0.03", on_hill("ga", "gq")[2]], "4 + 20 * rand(i * 5 + 74)", "360 * rand(i * 5 + 75)", "gl * 1.15", "gl", lv) for p, many, lv in (("arching", "round(grass * 44)", MID), ("tuft", "round(grass * 26)", NEAR), ("arching", "round(grass * 10)", FAR))],
     # and what has taken root on the ledges
     rising("arching", "leaf", "round(grass * 22)", dict(c_="floor(cols * (0.12 + 0.76 * rand(i * 5 + 81)))", s_="floor((beds_ - 1) * 0.999 * rand(i * 5 + 82))", ga=CRACK("(c_ + 0.2 + 0.6 * rand(i * 5 + 83))", "cols"), gr=f"{OUT('c_', 's_', 'beds_')} - 0.025", gl="(0.14 + 0.16 * rand(i * 5 + 84)) * clamp(0.5 + 0.12 * h, 0.7, 1.6)"), [ROUND("ga", "gr")[0], f"{eased_rim('ga')} * {BED('(s_ + 1)', 'beds_')} - 0.05", ROUND("ga", "gr")[1]], "20 + 25 * rand(i * 5 + 85)", "ga + 60 * (rand(i * 5 + 86) - 0.5)", "gl * 1.2", "gl", MID, when=f"{OUT('c_', 's_', 'beds_')} > {OUT('c_', '(s_ + 1)', 'beds_')} + 0.03")],
    dict(cols="2 * masses + 3", beds_="clamp(round(h / 0.95), 3, 5)"),
    over="0.8 + 0.1 * h", loose=True, below="0.15 * h + 0.1", facts=[fact("drop", "Queda", "Drop", "round(h * 9) / 10", "m")], anchors=[anchor("view", "stand", [0, "h * 0.97", "0.18 * d"], 0)])

# ------------------------------------------------------------------ stepping stones
STEP = dict(sd="50 * (i + 2)", pz="-d / 2 + d * (i + 0.5) / ns", px="bend_ * sin(360 * (i + 0.5) / ns * 0.75 + 40) + 0.05 * (rand(sd + 41) - 0.5)")
stepping_stones = recipe("stepping_stones", "Stepping stones", M + "slabs of 35 to 60 cm, 4 to 8 cm thick, 60 to 65 cm from centre to centre (one step), 1 to 3 cm above the lawn", ["w", "rise + 0.012", "d"],
    [W(0.8, 0.4, 2.4), D(3.3, 1.2, 12), length("size", "Tamanho das pedras", "Stone size", 0.48, 0.28, 0.9), length("pitch", "Passo", "Pace", 0.63, 0.45, 0.9), length("rise", "Altura acima do chão", "Height above the ground", 0.03, 0.01, 0.12, "y"), choice("form", "Tipo", "Kind", "wild", ("wild", "Pedra irregular", "Irregular stone"), ("square", "Placa serrada", "Sawn slab"), ("log", "Fatia de tronco", "Log slice")), GRASS(0.6), only("form < 2", ROCK("rock_pale")), only("form == 2", stuff("bark", "Casca", "Bark", "bark_brown", "bark")), BLADE()],
    [flagstone(11, "sz_ / 2 * 1.16", "sz_ / 2 * 0.98", "rise + 0.05", ["px", "0.012 + rise / 2 - 0.025", "pz"], "rock", MID, "form == 0 ? ns : 0", STEP, uneven=0.3, soft=0.2, tilt="2"), flagstone(7, "sz_ / 2 * 1.16", "sz_ / 2 * 0.98", "rise + 0.05", ["px", "0.012 + rise / 2 - 0.025", "pz"], "rock", FAR, "form == 0 ? ns : 0", STEP, uneven=0.3, soft=None, tilt="2"),
     box("min(w * 0.96, sz_ * 1.5)", "rise + 0.05", "sz_ * 0.84", ["px * 0.3", "-0.038", "pz"], "rock", ALL, let=STEP, count="form == 1 ? ns : 0", round=0.008, turn=[0, "5 * (rand(sd + 42) - 0.5)", 0]),
     cyl("sz_ * 0.5", "rise + 0.05", ["px", "-0.038", "pz"], "wood_ring", FAR, let=STEP, count="form == 2 ? ns : 0"), cyl("sz_ * 0.5", "rise + 0.05", ["px", "-0.038", "pz"], "bark", MID, let=STEP, count="form == 2 ? ns : 0", top="sz_ * 0.49", round=0.006, grain="y"), *[cyl(f"sz_ * 0.46 * (1 - q_ / 7)", 0.0012, ["px", f"0.0116 + rise + 0.0006 * q_", "pz"], ["wood_ring", "wood_ring_dark"], lv, let=dict(kk=f"floor(i / {each})", q_=f"i % {each}", **{a: re.sub(r"\bi\b", "kk", b) for a, b in STEP.items()}), count=f"form == 2 ? ns * {each} : 0", pick="i") for lv, each in ((NEAR, 6), ([1, 1], 1))],
     *[rising(p, "leaf", many, dict(kk="i % ns", **{a: re.sub(r"\bi\b", "kk", b) for a, b in STEP.items()}, ga="i * 137.5", gl="(0.07 + 0.07 * rand(i * 5 + 73)) * (1 + 3 * rise)", gr="sz_ * (0.53 + 0.10 * rand(i * 5 + 74))"), ["px + gr * 1.12 * sin(ga)", -0.01, "pz + gr * 0.98 * cos(ga)"], "6 + 24 * rand(i * 5 + 75)", "360 * rand(i * 5 + 76)", "gl * 1.2", "gl", lv) for p, many, lv in (("tuft", "round(grass * min(34 * ns, 230))", NEAR), ("arching", "round(grass * min(20 * ns, 140))", ALL))]],
    dict(ns="clamp(round(d / pitch), 2, 19)", sz_="min(size, min(w * 0.8, d / ns * 0.92))", bend_="max(0, (w - sz_ * 1.2) / 2)"), over=0.22, loose=True, below=0.05, facts=[fact("steps", "Pedras", "Stones", "ns"), fact("pace", "Passo", "Pace", "d / ns", "m")], anchors=[anchor("a", "walk", [0, 0, "d / 2 + 0.3"], 180), anchor("b", "walk", [0, 0, "-d / 2 - 0.3"], 0)])

# ------------------------------------------------------------------ a pond: the ground opens along its edge, stones hold it
KP = 22
RHO = lambda t: f"(1 + 0.15 * (sin(2 * ({t}) + 360 * rand(1)) + sin(3 * ({t}) + 360 * rand(2)) - 1.2) / 2)"
EDGE = lambda t, out="0": (f"(({out}) + a * {RHO(t)}) * cos({t})", f"(({out}) + b * {RHO(t)}) * sin({t})")  # (x, -z) of the water's edge
ring_ = lambda n, out="0": [list(EDGE(f"{360 * k / n:.3f}", out)) for k in range(n)]
KERBS = dict(tk_="360 * (k + 0.3 * (rand(k + 21) - 0.5)) / kerbs", sx_="gap_ * (0.52 + 0.18 * rand(k + 22))", sz_="max(stone_, gap_ * 0.62) * (0.42 + 0.2 * rand(k + 23))", sy_="max(stone_, gap_ * 0.62) * (0.34 + 0.22 * rand(k + 24))", oy="sy_ * 0.28", ox=EDGE("tk_", "stone_ * 0.22")[0], oz="0 - " + EDGE("tk_", "stone_ * 0.22")[1], yaw_="tk_ + 90 + 24 * (rand(k + 25) - 0.5)", sd="1000 * (k + 1)")
pond = recipe("pond", "Garden pond", M + "small pond 40 to 90 cm deep (60 cm or more with fish), waterproof liner, border of stones of 25 to 50 cm, a third of the water covered by plants", ["w", "0.2 * stone_ + 0.05", "d"],
    [W(3.6, 1.6, 9), D(2.7, 1.4, 8), length("deep", "Profundidade", "Depth", 0.6, 0.25, 1.4, step=0.05), length("size", "Tamanho das pedras", "Stone size", 0.38, 0.2, 0.8), ratio("pads", "Ninfeias", "Water lilies", 0.5), ratio("rushes", "Juncos", "Rushes", 0.6), MOSS(0.4), ROCK("rock_grey"), WATER("water_deep"), stuff("flower", "Cor das flores", "Flower colour", "flower_pink", "flower", "pads > 0")],
    [upright(ring_(KP, "stone_ * 0.55"), 0.03, [0, -0.012, 0], "clay_dark", MID, holes=[ring_(KP)]),
     *[sheet(0.02, [["x1_", "y1_", "z1_"], ["x0_", "y1_", "z0_"], ["x0_ * s1_ / s0_", "y0_", "z0_ * s1_ / s0_"], ["x1_ * s1_ / s0_", "y0_", "z1_ * s1_ / s0_"]], [0, 0, 0], "clay_dark", MID, let=dict(ta=f"360 * i / {KP}", tb=f"360 * (i + 1) / {KP}", s0_=str(s0), s1_=str(s1), x0_=f"{EDGE('ta')[0]} * s0_", z0_=f"0 - {EDGE('ta')[1]} * s0_", x1_=f"{EDGE('tb')[0]} * s0_", z1_=f"0 - {EDGE('tb')[1]} * s0_", y1_=y1, y0_=y0), count=KP, joined=True) for s0, s1, y1, y0 in ((1.001, 0.86, "0.01", "-deep * 0.45"), (0.86, 0.6, "-deep * 0.45", "-deep"))],
     upright([[f"{x} * 0.62", f"{y} * 0.62"] for x, y in ring_(KP)], 0.02, [0, "-deep - 0.015", 0], "clay_dark", MID), upright(ring_(KP, "-0.004"), 0.004, [0, "-0.07 - 0.004", 0], "water", MID), upright(ring_(12), 0.02, [0, "-0.3 * deep", 0], "clay_dark", FAR), upright(ring_(12), 0.004, [0, "-0.074", 0], "water", FAR),
     stone("rock", MID, "kerbs > 16 ? 0 : kerbs", KERBS, 6, 3, low=-50), stone("rock", MID, "kerbs > 16 ? kerbs : 0", KERBS, 5, 3, low=-50), on_stone("clump", "moss_rock", "kerbs", KERBS, "min(round(3 * moss), kerbs > 16 ? 1 : 3)", "0.4 * stone_", (45, 90), MID, tilt=10), upright(ring_(12, "stone_ * 0.55"), "stone_ * 0.3", [0, 0, 0], "rock", FAR, holes=[ring_(12, "-0.05 * stone_")]),
     flagstone(6, "ps", "ps * 0.7", "ps * 0.5", ["0.5 * a * gt * sin(ga)", "tk * 0.4 - deep", "0.5 * b * gt * cos(ga)"], STONES, NEAR, 26, dict(OVER(5), sd="40 * i + 60000", ps="0.05 + 0.08 * rand(sd + 33)"), soft=None, pick="i"),
     card_("lily_pad", "leaf_fresh", "pr * 2", "pr * 2", "npads", {}, ["qx + pr * sin(ya)", "-0.0655 + 0.0006 * (i % 4)", "qz + pr * cos(ya)"], [-90, "ya", 0], ALL, more=dict(gc="i % 3", ga="rand(gc + 81) * 80 + 130 * gc + 60", pr="min(0.2, 0.13 * min(a, b)) * (0.6 + 0.7 * rand(i + 82))", ya="360 * rand(i + 83)", gp="floor(i / 3)", gt_="ga + 21 * (gp % 3 - 1) + 6 * (rand(i + 84) - 0.5)", gr_="0.6 + 0.19 * (floor(gp / 3) - 1) + 0.04 * (rand(i + 85) - 0.5)", qx=f"{EDGE('gt_')[0]} * gr_", qz=f"0 - {EDGE('gt_')[1]} * gr_")),
     card_("petal", "flower", "0.055", "0.1", "pads > 0 ? 3 * 14 : 0", {}, [f"{EDGE('ga')[0]} * 0.6 + 0.02 * sin(fa)", "-0.06", f"0 - {EDGE('ga')[1]} * 0.6 + 0.02 * cos(fa)"], ["q_ < 8 ? -52 : -22", "fa + 180", 0], MID, more=dict(gc="floor(i / 14)", q_="i % 14", ga="rand(gc + 81) * 80 + 130 * gc + 60", fa="q_ * 45 + (q_ < 8 ? 0 : 20)")), ball(0.016, [f"{EDGE('ga')[0]} * 0.6", "-0.03", f"0 - {EDGE('ga')[1]} * 0.6"], "flower_heart", NEAR, let=dict(ga="rand(i + 81) * 80 + 130 * i + 60"), count="pads > 0 ? 3 : 0"),
     *[rising(p, "leaf_hedge", many, dict(ga=f"{at} + {across} * (rand(i * 5 + {s}) - 0.5)", gl=f"(0.45 + 0.4 * rand(i * 5 + {s + 1})) * {long} * clamp(0.6 + 0.15 * min(w, d), 0.7, 1.3)"), [EDGE("ga", f"stone_ * ({out} + 0.4 * rand(i * 5 + {s + 2}))")[0], low, "0 - " + EDGE("ga", f"stone_ * ({out} + 0.4 * rand(i * 5 + {s + 2}))")[1]], f"4 + 14 * rand(i * 5 + {s + 3})", f"360 * rand(i * 5 + {s + 4})", f"gl * {wide}", "gl", lv) for p, many, lv, at, across, long, out, low, wide, s in (("reed", "round(rushes * 26)", ALL, "110 + 30 * rand(91)", 70, 1.5, -0.75, -0.34, 0.42, 200), ("arching", "round(rushes * 16)", ALL, "215 + 40 * rand(92)", 120, 0.6, 0.3, 0, 1.2, 400), ("tuft", "round(rushes * 60)", MID, "180", 360, 0.26, 0.35, -0.02, 1.0, 600))]],
    dict(stone_="min(size, 0.2 * min(w, d))", a="(w / 2 - stone_ * 0.75) * 1.05", b="(d / 2 - stone_ * 0.75) * 1.05", around_="pi * (1.5 * (a + b) - sqrt(a * b))", kerbs="around_ > 28 * stone_ ? min(21, round(around_ / (stone_ * 1.6))) : clamp(round(around_ / (stone_ * 0.95)), 8, 16)", gap_="around_ / kerbs", npads="round(pads * 27)"),
    cut=dict(w="2 * a", d="2 * b"), below="deep + 0.03", over="0.25 + stone_ * 0.5 + 0.05 * max(w, d) + 1.1 * step(0.01, rushes)", loose=True, fixed="y", facts=[fact("volume", "Água, cerca de", "Water, about", "round(pi * a * b * deep * 0.6 * 1000 / 100) * 100", "l")], anchors=[anchor("edge", "stand", [0, 0, "d / 2 + 0.4"], 180)])

# ------------------------------------------------------------------ a waterfall: ledges of rock, sheets of water that run, a basin
TIER = dict(tj="floor(k / 3)", side="k % 3 - 1", yl="h * (0.86 - 0.62 * tj / tiers)", zl="-d / 2 + d * (0.24 + 0.42 * tj / tiers)", top_="side == 0 ? 1.1 * yl : yl + h * (0.10 + 0.12 * rand(k + 11)) * (1 + side * 0.3)", sx_="side == 0 ? fw * 0.62 : (w / 2 - fw * 0.44) * 0.66", sz_="side == 0 ? d * 0.19 : d * (0.24 + 0.05 * rand(k + 12))", oy="top_ * 0.42", sy_="top_ * 0.72", ox="side == 0 ? 0 : side * (w / 2 - sx_ * 0.92)", oz="side == 0 ? zl + 0.04 - sz_ * 1.03 : zl - sz_ * 0.45 + 0.05 * d * rand(k + 13)", yaw_="20 * (rand(k + 14) - 0.5)", sd="1000 * (k + 1)")
BASIN = dict(tk_="-8 + 196 * k / 5", sx_="min(w, d) * 0.135 * (0.9 + 0.5 * rand(k + 31))", sz_="sx_ * (0.75 + 0.3 * rand(k + 32))", sy_="min(sx_ * (0.65 + 0.3 * rand(k + 33)), 0.3 * h)", oy="sy_ * 0.42", ox="(w / 2 - sx_ * 0.9) * cos(tk_)", oz="zp + (d / 2 - zp - sz_ * 0.9) * sin(tk_)", yaw_="tk_ + 90", sd="1000 * (k + 20)")
SIDE = {"kt": "floor(k / 2) * 3 + (k % 2) * 2", **{a: re.sub(r"\bk\b", "kt", b) for a, b in TIER.items()}}
JET = dict(tj="floor(i / 10)", cj="i % 10", yl="h * (0.86 - 0.62 * tj / tiers)", zl="-d / 2 + d * (0.24 + 0.42 * tj / tiers)", yn="tj + 1 < tiers ? h * (0.86 - 0.62 * (tj + 1) / tiers) : wl", hw="fw * (0.007 + 0.022 * pow(rand(i + 45), 2))")
WAVES = [(-1, 0.0), (-0.8, 0.028), (-0.58, 0.012), (-0.36, 0.034), (-0.1, 0.02), (0.14, 0.036), (0.36, 0.014), (0.6, 0.03), (0.82, 0.024), (1, 0.0)]
VEIL = [[f"{x} * fw / 2", f"{y} * clamp(fw, 0.6, 2.2) * (0.6 + 0.8 * rand(i * 20 + {k}))"] for k, (x, y) in enumerate(WAVES)] + [[f"{x} * fw / 2", f"{y} * 0.4 - 0.012"] for x, y in WAVES[::-1]]
STRAND = [[f"{x} * hw", f"{1 - x * x:.3f} * 0.4 * hw"] for x in (-1, -0.6, -0.2, 0.2, 0.6, 1)] + [["0", "-0.01"]]
STREAK = dict(tj="floor(i / (rows_ * 5))", cj="i % 5", rj="floor((i % (rows_ * 5)) / 5)", yl="h * (0.86 - 0.62 * tj / tiers)", zl="-d / 2 + d * (0.24 + 0.42 * tj / tiers)", yn="tj + 1 < tiers ? h * (0.86 - 0.62 * (tj + 1) / tiers) : wl", drop="yl - yn", sl_="drop / rows_", xs="fw * ((cj + 0.5 + 0.7 * (rand(cj + 51) - 0.5)) / 5 - 0.5)", sw_="fw * (0.01 + 0.014 * rand(cj + 52))", yt_="yl - sl_ * (rj + rand(cj + 53) * 0.9)", zs="zl + 0.175 + 0.012 * rand(cj + 54) + 0.055 * (1 - (yt_ - yn) / drop)")
BOWL = [[f"0 - (w / 2 - bs) * {cos(pi * k / 10):.4f}", f"0 - (zp + (d / 2 - zp - bs) * {sin(pi * k / 10):.4f})"] for k in range(11)]
waterfall = recipe("waterfall", "Waterfall", M + "garden cascade of 1 to 4 m and waterfall of 3 to 12 m; sheet of water of 5 to 20 mm, steps of 60 cm to 2 m, basin of 30 to 60 cm at the foot", ["w", "h", "d"],
    [W(3.8, 1.6, 12), H(2.7, 1, 10), D(3.6, 1.8, 10, "Profundidade", "Depth"), count("tiers", "Quedas", "Falls", 2, 1, 3), ratio("flow", "Largura da água", "Width of the water", 0.5), MOSS(0.45), ratio("ferns", "Plantas", "Plants", 0.6), ROCK("rock_dark"), WATER("water_clear")],
    [stone("rock", MID, "3 * tiers", TIER, 6, 4, sharp="0.34", rough="0.06"), stone("rock", FAR, "3 * tiers", TIER, 4, 2, sharp="0.34", rough="0"), stone("rock", MID, 6, BASIN, 5, 3), stone("rock", FAR, 6, BASIN, 4, 1, rough="0"),
     upright(BOWL, "wl - 0.01", [0, 0, 0], "rock", ALL), upright(BOWL, 0.006, [0, "wl - 0.004", 0], "water", ALL),
     # over the ledge and down in one bend: a broad sheet and two veils before it; then what breaks white, and the froth where it lands
     *[part("tube", m, lv, at, points=[[f"0 - ({x})", y] for x, y in line][::-1], path=[[0, "yl + 0.016", "0 - d * 0.1"], [0, "yl + 0.012", 0.09], [0, "yn - 0.03", 0.15]], let=let, count=n, bend="min(0.07, 0.2 * (yl - yn))")
       for m, lv, at, line, let, n in (("water_fall", MID, [0, 0, "zl"], VEIL, {**JET, "tj": "i"}, "tiers"), ("water_foam", NEAR, ["fw * ((cj + 0.5 + 0.7 * (rand(i + 40) - 0.5)) / 10 - 0.5)", 0, "zl + 0.012 + 0.01 * (cj % 2)"], STRAND, JET, "10 * tiers"))],
     box("fw", "yl - yn", 0.05, [0, "yn", "zl + 0.1"], "water_white", FAR, let={**JET, "tj": "i"}, count="tiers"),
     # from the middle distance the same white in plain strips, 
     box("2 * hw", "yl - yn", 0.006, ["fw * ((cj + 0.5 + 0.7 * (rand(i + 40) - 0.5)) / 10 - 0.5)", "yn", "zl + 0.165"], "water_white", [1, 1], let=JET, count="10 * tiers", hide="bottom back"),
     prism(0.004, [[0, "0 - sl_ * 0.96"], ["sw_ * 0.5", "0 - sl_ * 0.6"], ["sw_ * 0.4", "0 - sl_ * 0.2"], [0, 0], ["0 - sw_ * 0.4", "0 - sl_ * 0.3"], ["0 - sw_ * 0.5", "0 - sl_ * 0.7"]], ["xs", "yt_", "zs"], "water_white", NEAR, let=STREAK, count="tiers * rows_ * 5", turn=[-2, 0, 0], moves="flow"),
     card_("foam_run", "foam_white", "fw * (i + 1 < tiers ? 0.9 : 1.2)", "run_", "tiers", {}, [0, "yn + (i + 1 < tiers ? 0.02 : 0.012)", "zl + 0.1 + run_"], [-90, 0, 0], ALL, more={**JET, "tj": "i", "run_": "i + 1 < tiers ? min(0.45, 0.24 * d / tiers) : 0.62 * (d / 2 - zp)"}),
     card_("foam_patch", "foam_white", "ps", "ps", 4, {}, ["(i % 2 ? 1 : -1) * fw * (0.25 + 0.25 * rand(i + 71)) + ps / 2 * sin(ya)", "wl + 0.016 + 0.002 * i", "zp + (d / 2 - zp) * (0.42 + 0.1 * i) + ps / 2 * cos(ya)"], [-90, "ya", 0], MID, more=dict(ps="fw * (0.45 + 0.25 * rand(i + 72))", ya="360 * rand(i + 73)")),
     *[grown(p, "leaf_fresh", "2 * tiers", SIDE, f"round(ferns * {each})", long, (52, 86), lv, seed=q, sharp="0.34", wide=wide) for p, each, long, lv, q, wide in (("arching", 4, "0.3 * clamp(0.6 + 0.15 * h, 0.7, 1.8)", ALL, 0, 1.2), ("fern_3", 3, "0.3 * clamp(0.6 + 0.15 * h, 0.7, 1.8)", MID, 40, 0.42))], on_face("clump", "moss_rock", "2 * tiers", SIDE, "round(6 * moss)", "min(0.6, 0.1 * min(w, 1.6 * h))", MID, 6, 4, sharp="0.34", rough="0.06"),
     fringe("3 * round(ferns * 5)", {}, "w * 0.5", "d * 0.5", "0.22", MID, m="leaf_hedge", spread="0.12")],
    dict(fw="w * (0.22 + 0.26 * flow)", wl="0.09 + 0.02 * min(w, d)", bs="min(w, d) * 0.07", zp="-d / 2 + d * (0.24 + 0.42 * (tiers - 1) / tiers)", rows_="clamp(round(h / tiers / 0.45), 2, tiers == 1 ? 8 : tiers == 2 ? 5 : 2)"),
    moving=[dict(id="flow", name=two("Água", "Water"), kind="slide", axis=[0, -1, 0], at=[0, 0, 0], each="tiers", open="(i + 1 < tiers ? 0.62 * h / tiers : h * (0.86 - 0.62 * i / tiers) - wl) / rows_", seconds=0.35, loop=True, say=dict(pt=["Correr", "Parar"], en=["Run", "Stop"]))], over="0.3 + 0.21 * max(w, max(d, h)) + 0.1 * tiers * h", loose=True, below="0.2 * h + 0.1", facts=[fact("falls", "Quedas", "Falls", "tiers"), fact("drop", "Altura da maior queda", "Highest fall", "0.62 * h / tiers + (tiers == 1 ? 0.24 * h : 0)", "m")], anchors=[anchor("basin", "water", [0, "wl", "d * 0.3"], 180)])

# ------------------------------------------------------------------ the bed of a stream, let into the ground
MEANDER = lambda z: f"(bend * w * 0.16 * sin(({z}) / long_ * 360 + 360 * rand(1)))"
WET = lambda z, s: f"(wet / 2 * (1 + 0.22 * sin(({z}) * 2.3 + {90 + 80 * s} + 360 * rand({3 + s}))))"
SECTION = ((-1, "edge", 0.0), (-1, 1.35, 0.35), (-1, 1.0, 0.62), (0, 0.45, 1.0), (1, 1.0, 0.62), (1, 1.35, 0.35), (1, "edge", 0.0))


def bed_at(j, z):
    """Point j of the stream's cross section at z."""
    side, far, low = SECTION[j]
    x = f"{side} * w / 2" if far == "edge" else f"{MEANDER(z)} + {side if side else -0.4} * {WET(z, max(0, side))} * {far}"
    return [x, f"-deep * {low} * (1 + {0.0 if far == 'edge' else 0.16} * (rand(round(({z}) * 40) + {500 + j}) - 0.5))" + (" - 0.002" if far == "edge" else ""), z]


def bed(rows, lv):
    out = []
    for j, m in enumerate(("bank", "sand", "gravel", "gravel", "sand", "bank")):
        if m == "bank" and lv == FAR:  # a block of ground: from afar a sheet lies in its own shadow
            shore, s = [bed_at(1 if j == 0 else 5, f"d * {q / rows - 0.5}")[0] for q in range(rows + 1)], -1 if j == 0 else 1
            rim = [[x, f"d * {0.5 - q / rows}"] for q, x in enumerate(shore)]
            out.append(upright([[f"{s} * w / 2", "0 - d / 2"], *rim[::-1], [f"{s} * w / 2", "d / 2"]][::-s], "0.3 * deep", [0, "0 - 0.36 * deep", 0], ["grass", "clay_brown"], FAR, pick="grass < 0.15 ? 1 : 0"))
            continue
        out.append(sheet(0.02, [bed_at(j, "za"), bed_at(j, "zb"), bed_at(j + 1, "zb"), bed_at(j + 1, "za")][::-1], [0, 0, 0], ["grass", "clay_brown"] if m == "bank" else m, lv, let=dict(za=f"-d / 2 + d * i / {rows}", zb=f"-d / 2 + d * (i + 1) / {rows}"), count=rows, joined=True, pick="grass < 0.15 ? 1 : 0" if m == "bank" else None))
    return out


BANKS = dict(side="k % 2 == 0 ? -1 : 1", oz="-d / 2 + d * (floor(k / 2) + 0.5 + 0.6 * (rand(k + 21) - 0.5)) / ceil(num / 2)", sx_="size * (0.4 + 0.35 * rand(k + 22))", sz_="size * (0.4 + 0.45 * rand(k + 23))", sy_="size * (0.42 + 0.3 * rand(k + 24))", mid_="rand(k + 25) < 0.3 ? 0.25 : 1.05 + 0.3 * rand(k + 26)", ox=f"{MEANDER('oz')} + side * {WET('oz', 1)} * mid_", oy="0 - deep * (mid_ < 0.5 ? 0.72 : 0.42) + sy_ * 0.3", yaw_="360 * rand(k + 27)", sd="1000 * (k + 1)")
WATER_AT = lambda s, z: [f"{MEANDER(z)} + {s} * {WET(z, max(0, s))} * 1.12", "wl", z]
stream_bed = recipe("stream_bed", "Stream bed", M + "stream 60 cm to 3 m wide with 15 to 50 cm of water, bed of gravel and pebble, stones of 20 to 60 cm on the banks", ["w", 0.06, "d"],
    [W(2.8, 1.2, 8, pt="Largura com as margens", en="Width with its banks"), D(5, 2, 16), length("wet_w", "Largura da água", "Width of the water", 1.2, 0.4, 4, step=0.05), length("deep", "Profundidade do leito", "Depth of the bed", 0.4, 0.2, 1), ratio("bend", "Curvas", "Bends", 0.6), length("size", "Tamanho das pedras", "Stone size", 0.36, 0.15, 0.8), GRASS(0.6), ROCK("rock_grey"), SAND("dune_grey"), WATER("water_clear")],
    [bed(10, MID), bed(4, FAR), box("w", "deep * 1.1", 0.03, [0, "-deep * 1.1 - 0.004", "(i == 0 ? -1 : 1) * (d / 2 + 0.016)"], "clay_brown", ALL, count=2, hide="bottom"),
     *[sheet(0.004, [WATER_AT(-1, "za"), WATER_AT(-1, "zb"), WATER_AT(1, "zb"), WATER_AT(1, "za")][::-1], [0, 0, 0], "water", lv, let=dict(za=f"-d / 2 + d * i / {r}", zb=f"-d / 2 + d * (i + 1) / {r}"), count=r, joined=True) for r, lv in ((10, MID), (4, FAR))],
     stone("rock", MID, "num", BANKS, 5, 3), stone("rock", FAR, "num", BANKS, 4, 1, rough="0"),
     *[flagstone(6, "ps", "ps * 0.72", "ps * 0.5", ["px", "0 - deep * (abs(pq) > 0.8 ? 0.55 - 0.1 * (abs(pq) - 0.8) : 0.94 - 0.42 * pow(abs(pq), 1.5)) + tk * 0.3", "pz"], TONES, lv, many, dict(sd=f"40 * i + {s}", pz="d * 0.97 * ((i + rand(sd + 31)) / n - 0.5)", pq="2.5 * (rand(sd + 32) - 0.5)", px=f"{MEANDER('pz')} + pq * {WET('pz', 1)}", ps="(0.03 + 0.06 * rand(sd + 33)) * (0.7 + 0.8 * size)"), soft=soft, tilt="24", pick="floor(rand(sd + 34) * 3.99)") for lv, many, s, soft in ((MID, 17, 50000, None), (NEAR, 56, 80000, 0.4))],
     # white water behind the stones and in the narrows, carried along
     card_("foam_run", "water_foam", "fw_", "fl_", "num", {}, ["fx + fl_ * sin(way_)", "wl + 0.012 + 0.0008 * (i % 5)", "fz + fl_ * cos(way_)"], [-90, "way_", 0], ALL, moves="flow", when=f"reach_ > 0.35 * sx_ && abs(fx - ox) + 0.5 * fw_ < 0.9 * sx_ && fz + fl_ < d / 2 - 0.24 && abs(fx + fl_ * sin(way_) - {MEANDER('(fz + fl_)')}) + 0.4 * fw_ < 0.5 * wet",
           more={"k": "i", **{q: BANKS[q] for q in ("side", "oz", "mid_", "ox", "sx_", "sz_")}, "fw_": "min((mid_ < 0.5 ? 1.4 : 0.8) * sx_, 0.5 * wet)", "fl_": "min(sx_, 0.3 * wet) * (3 + 1.5 * rand(i + 35))", "fz": "oz - 0.1 * sz_", "zm": "fz + fl_ / 2", "reach_": f"mid_ < 0.5 ? 1 : {WET('oz', 1)} - (side * (ox - {MEANDER('oz')}) - sx_)",
                 "fx": f"clamp(mid_ < 0.5 ? ox : ox - side * 0.45 * sx_, {MEANDER('oz')} - 0.44 * wet + 0.5 * fw_, {MEANDER('oz')} + 0.44 * wet - 0.5 * fw_)", "way_": f"atan2({MEANDER('(zm + 0.2)')} - {MEANDER('(zm - 0.2)')}, 0.4)"}),
     card_("foam_patch", "water_foam", "ps", "2.6 * ps", "round(d * 2.4)", {}, ["fx + 2.6 * ps * sin(way_)", "wl + 0.016 + 0.0008 * (i % 5)", "fz + 2.6 * ps * cos(way_)"], [-90, "way_", 0], ALL, moves="flow",
           more={"ps": "min(wet, 0.45 * d) * (0.12 + 0.10 * rand(i + 61))", "fz": "(d - 2.6 * ps - 0.5) * ((i + rand(i + 62)) / n - 0.5) - 0.12 - 1.3 * ps", "zm": "fz + 1.3 * ps", "fx": f"{MEANDER('zm')} + wet * 0.3 * (2 * rand(i + 63) - 1)", "way_": f"atan2({MEANDER('(zm + 0.2)')} - {MEANDER('(zm - 0.2)')}, 0.4)"}),
     *[rising(p, "leaf_hedge", many, dict(side="i % 2 ? 1 : -1", gz="(d - 0.2) * (rand(i * 5 + 71) - 0.5)", gx=f"{MEANDER('gz')} + side * {WET('gz', 1)} * (1.45 + 0.5 * rand(i * 5 + 72))", gl=f"(0.16 + 0.2 * rand(i * 5 + 73)) * {t}"), ["clamp(gx, 0 - w / 2, w / 2)", "0 - deep * 0.3 * clamp((w / 2 - abs(gx)) / max(0.05, w / 2 - 1.35 * wet / 2), 0, 1) - 0.02", "gz"], "6 + 24 * rand(i * 5 + 74)", "360 * rand(i * 5 + 75)", "gl * 1.3", "gl", lv) for p, many, lv, t in (("tuft", "round(grass * 80)", MID, 1), ("arching", "round(grass * 24)", ALL, 1.5))]],
    dict(long_="max(3.2, d / round(d / 4.5 + 0.2))", wet="min(wet_w, w * 0.52)", wl="0 - deep * 0.36", num="clamp(2 * round(d / 0.7), 6, 14)"),
    moving=[dict(id="flow", name=two("Água", "Water"), kind="slide", axis=[0, 0, 1], at=[0, 0, 0], each=1, open=0.22, seconds=0.9, loop=True, say=dict(pt=["Correr", "Parar"], en=["Run", "Stop"]))],
    cut=dict(w="w", d="d"), below="1.12 * deep + 0.02", over=0.6, loose=True, fixed="y", anchors=[anchor("bank", "water", ["0", "wl", 0], 90)])

# ------------------------------------------------------------------ driftwood
FLARE = lambda t: f"pow(max(0, 1 - 5.5 * max(0, {t})), 2)"  # how much of the butt's swelling is left at the share t of the trunk
RAD = lambda t: f"(thk / 2 * (0.94 - 0.5 * pow(clamp({t}, 0, 1), 0.9)) * (1 + 0.5 * {FLARE(t)}))"
AXIS = lambda t: [f"l_ * (({t}) - 0.5) + shift_", f"(thk * (0.26 - 0.1 * ({t})) + 0.8 * h * lift * pow(max(0, ({t}) - 0.45) / 0.55, 2))", f"(0.13 * d * (sin(({t}) * 210 + 360 * rand(2)) - sin(360 * rand(2))))"]
RINGS = ((-0.03, 0.02), (-0.035, 0.5), (-0.005, 0.92), (0.05, 1), (0.13, 1), (0.25, 1), (0.42, 1), (0.61, 1), (0.81, 1), (1.0, 0.95), (1.004, 0.02))


def on_trunk(q, j, b, N, rings):
    """Corner b of ring j of the log's net, as names that end in q and the point they make. Ridges and grooves keep their place from ring to ring."""
    of = lambda k: "(" + " : ".join(f"j{q}_ == {n} ? {r[k]}" for n, r in enumerate(rings[:-1])) + f" : {rings[-1][k]})"
    let = {f"j{q}_": j, f"b{q}_": f"({b}) % {N}", f"t{q}": of(0), f"a{q}": f"360 * (b{q}_ + 0.25 * (rand(b{q}_ + 210) - 0.5)) / {N}",
           f"r{q}": f"{RAD(f't{q}')} * {of(1)} * (1 + 0.05 * (rand(b{q}_ + 230) - 0.5) - (b{q}_ % 5 == 2 ? 0.045 : 0) + 0.04 * (rand(j{q}_ * {N} + b{q}_ + 300) - 0.5) + 0.03 * sin(2 * a{q} + 200 * t{q}) + 0.2 * {FLARE(f't{q}')} * sin(3 * a{q} + 40))"}
    x, y, z = AXIS(f"t{q}")
    return let, [f"{x} + (j{q}_ == {len(rings) - 2} ? 0.45 * thk * (rand(b{q}_ + 270) - 0.5) : t{q} < 0 ? 0.07 * thk * (rand(b{q}_ + 5 * j{q}_ + 290) - 0.5) : 0)", f"{y} + r{q} * sin(a{q})", f"{z} + r{q} * cos(a{q})"]


def trunk(N, rings, lv):
    """The log: one net of flat faces from its butt to its broken end, so that the grain runs through."""
    let, points = dict(j0=f"floor(i / {N})", b0=f"i % {N}"), []
    for q, (da, db) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        names, spot = on_trunk(q, f"j0 + {da}", f"b0 + {db}", N, rings)
        let |= names
        points.append(spot)
    return sheet(0.003, points, [0, 0, 0], ["bark", "root_m"], lv, let=let, count=N * (len(rings) - 1), joined=True, pick="roots && j0 < 2 ? 1 : 0")


def splits(N, many):
    """Dry splits along the grain: each follows one ridge of the net over three of its faces."""
    let, path = dict(j0="3 + floor(3.99 * rand(i + 51))", b0=f"floor({N} * (0.03 + 0.44 * rand(i + 52)))"), []
    for q in range(4):
        names, spot = on_trunk(q, f"j0 + {q}", "b0", N, RINGS)
        let |= {**names, f"r{q}": f"0.985 * ({names[f'r{q}']})"}
        path.append(spot)
    return bar("0.0012 + 0.009 * thk * rand(i + 53)", path, [0, 0, 0], "drift_split", NEAR, let=let, count=many)


# root r_: it leaves the butt at the angle ra, swings round by rs and leans away from the trunk or back over it; its reach is the box's
ROOT = dict(ra="r_ * 137.508 + 78", rs="(rand(r_ + 31) - 0.5) * 95", rf="(r_ == 0 ? 0.97 : 0.55 + 0.42 * rand(r_ + 32))", rx="thk * (rand(r_ + 33) < 0.3 ? 0.5 : 0 - 0.35 - 1.0 * rand(r_ + 34))", rr="thk * (0.24 - 0.009 * r_) * (0.8 + 0.4 * rand(r_ + 35))", low_="sin(ra) < 0 ? 0.55 : 1")
SPREAD = lambda q: f"(({q}) * (1.3 - 0.3 * ({q})) * rf)"
TURN = lambda q: f"(ra + rs * ({q}) * ({q}) + 8 * sin(({q}) * 380 + 80 * r_))"
ROOT_AT = lambda q: [f"shift_ - l_ / 2 + 0.22 * thk + rx * pow({q}, 1.4)", f"max(0 - 0.35 * rr, {AXIS('0')[1]} + {SPREAD(q)} * low_ * (h - {AXIS('0')[1]}) * sin{TURN(q)})", f"{AXIS('0')[2]} + {SPREAD(q)} * d / 2 * cos{TURN(q)}"]
THIN = lambda q: f"rr * (1 - 0.68 * ({q})) * (1 + 0.45 * pow(1 - ({q}), 3)) * (1 + 0.12 * sin(({q}) * 900 + 70 * r_))"
# a fork of root r_, from the share fs of its length, the other way round
FORK = dict(**ROOT, fs="0.34 + 0.3 * rand(r_ + 41)", fl="(0.35 + 0.35 * rand(r_ + 42)) * min(h, d / 2)", fa="ra - (rs > 0 ? 1 : -1) * (35 + 40 * rand(r_ + 43))", fx="0.8 * (rand(r_ + 44) - 0.6)")
FORK_AT = lambda q: [f"{ROOT_AT('fs')[0]} + fl * fx * ({q})", f"max(0 - 0.2 * rr, {ROOT_AT('fs')[1]} + fl * ({q}) * sin(fa + 40 * ({q}) * (rand(r_ + 45) - 0.5)))", f"{ROOT_AT('fs')[2]} + fl * ({q}) * cos(fa + 60 * ({q}) * (rand(r_ + 45) - 0.5))"]
FORK_R = lambda q: f"{THIN('fs')} * (0.75 - 0.42 * ({q})) * (1 + 0.1 * sin(({q}) * 700))"
# limb r_, broken off
LIMB = dict(ts="0.3 + 0.55 * (r_ + 0.6 * rand(r_ + 21)) / max(1, arms)", bl="(0.24 + 0.26 * rand(r_ + 22)) * min(l_ * 0.6, d)", ba="(r_ % 2 ? 1 : -1) * (25 + 40 * rand(r_ + 23))", bu="0.25 + 0.75 * rand(r_ + 24)", rb=f"{RAD('ts')} * (0.42 + 0.12 * rand(r_ + 25))")
LIMB_AT = lambda q: [f"{AXIS('ts')[0]} + bl * ({q}) * cos(ba)", f"{AXIS('ts')[1]} + min(bl * bu, 0.9 * h - {AXIS('ts')[1]}) * ({q}) * (1.35 - 0.35 * ({q}))", f"{AXIS('ts')[2]} + bl * sin(ba) * ({q}) + 0.07 * bl * sin(({q}) * 300 + 90 * r_)"]
LIMB_R = lambda q: f"rb * (1 - 0.5 * ({q})) * (1 + 0.4 * pow(1 - ({q}), 6)) * (1 + 0.08 * sin(({q}) * 900 + 50 * r_))"


def limb(at, thin, own, many, pieces, lv, m="root_m"):
    """A bent piece of wood from thick to thin, in `pieces` that share their direction and overlap; the last one ends blunt, a little hollow."""
    out = []
    for last, count, r_, k in ((False, f"({many}) * {pieces - 1}", f"floor(i / {max(1, pieces - 1)})", f"i % {max(1, pieces - 1)}"), (True, many, "i", str(pieces - 1))):
        names = {"r_": r_, **own, "qa_": f"({k}) / {pieces}", "qb_": f"qa_ + 1 / {pieces}", "ra_": thin("qa_"), "rb_": thin("qb_"), **{f"{c}0_": v for c, v in zip("xyz", at("qa_"))}, **{f"d{c}_": f"{v} - {c}0_" for c, v in zip("xyz", at("qb_"))}, "flat_": "sqrt(dx_ * dx_ + dz_ * dz_)", "dl_": "max(0.002, sqrt(flat_ * flat_ + dy_ * dy_))"}
        line = [["ra_", "0 - 0.33 * ra_"], ["rb_", "dl_"], ["0", "dl_ - 0.35 * rb_"]] if last else [["ra_", "0 - 0.33 * ra_"], ["rb_", "dl_ + 0.32 * rb_"]]
        if last or pieces > 1:
            out.append(lathe(line, ["x0_", "y0_", "z0_"], m, lv, let=names, count=count, turn=["atan2(flat_, dy_)", "atan2(dx_, dz_)", 0], grain="y"))
    return out


def far_limb(at, thin, own, many, m="root_m"):
    return tube(thin("0.6"), [at("0"), at("0.5"), at("1")], [0, 0, 0], m, FAR, let={"r_": "i", **own}, count=many)


driftwood = recipe("driftwood", "Driftwood", M + "trunk with its root carried by the river or the sea, of 80 cm to 6 m, 12 to 60 cm thick, without bark, silver-grey, cracks along the grain, roots of 2 to 12 cm broken to a blunt end, half buried", ["l", "h", "d"],
    [length("l", "Comprimento", "Length", 2.6, 0.7, 6, "x"), H(1, 0.25, 2.4), D(1.4, 0.4, 3, "Largura", "Width"), length("thick", "Grossura do tronco", "Thickness of the trunk", 0.34, 0.08, 0.7), count("arms", "Galhos quebrados", "Broken limbs", 2, 0, 6), switch("roots", "Raízes", "Roots", True), ratio("lift", "Ponta erguida", "Raised end", 0), stuff("bark", "Madeira", "Wood", "drift_grey", "bark wood"), only("roots", stuff("root_m", "Madeira das raízes", "Wood of the roots", "drift_root", "bark wood"))],
    [trunk(20, RINGS, NEAR), trunk(10, RINGS[:2] + RINGS[3:], [1, 1]), splits(20, 6),
     *[[limb(ROOT_AT, THIN, ROOT, "roots ? 11 : 0", a, lv), limb(FORK_AT, FORK_R, FORK, f"roots ? {f} : 0", b, lv), limb(LIMB_AT, LIMB_R, LIMB, "arms", c, lv, "bark")] for a, b, c, f, lv in ((5, 3, 4, 8, NEAR), (3, 2, 2, 5, [1, 1]))],
     wood(*AXIS("ta"), *AXIS("tb"), f"0.92 * {RAD('ta')}", f"0.92 * {RAD('tb')}", "bark", FAR, 3, dict(ta="i / 3", tb="(i + 1) / 3"), lap=0.1), far_limb(ROOT_AT, THIN, ROOT, "roots ? 11 : 0"), far_limb(LIMB_AT, LIMB_R, LIMB, "arms", "bark")],
    dict(thk="min(thick, min(0.55 * h, 0.3 * l))", l_="max(0.3, l - (roots ? 1.1 : 0.1) * thk)", shift_="roots ? 0.55 * thk : 0"), over="0.15 + 0.9 * thk", loose=True, below="0.05 + 0.75 * thk", anchors=[anchor("seat", "sit", ["0", "thk * 0.65", 0], when="thk > 0.4")])

# ------------------------------------------------------------------ termite mound
SPIRE = ((1.0, -0.02), (0.88, 0.09), (0.79, 0.24), (0.72, 0.42), (0.64, 0.6), (0.52, 0.77), (0.36, 0.9), (0.17, 0.98), (0, 1))
SPIRES = dict(sc="k == 0 ? 1 : 0.42 + 0.3 * rand(k + 11)", sy_="k == 0 ? h : h * sc", sx_="w / 2 * (k == 0 ? 0.86 : 0.5 * (0.8 + 0.4 * rand(k + 12)))", sz_="d / 2 * (k == 0 ? 0.86 : 0.5 * (0.8 + 0.4 * rand(k + 12)))", la="k * 137.5 + 360 * rand(13)", ox="k == 0 ? 0 : (w / 2 - sx_) * sin(la)", oz="k == 0 ? 0 : (d / 2 - sz_) * cos(la)", sd="2000 * (k + 1)")
CLOD = dict(sx_="0.045 * (w + d) / 2 * (0.7 + 0.8 * rand(k + 31))", sz_="sx_ * 0.8", sy_="sx_ * 0.6", oy="sy_ * 0.4", ca="k * 137.508 + 360 * rand(33)", ox="(w / 2 + sx_ * rand(k + 34)) * sin(ca)", oz="(d / 2 + sx_ * rand(k + 34)) * cos(ca)", yaw_="360 * rand(k + 35)", sd="50000 + 1000 * k")
termite_mound = recipe("termite_mound", "Termite mound", M + "cerrado termite mound 40 cm to 2.50 m high and 0.60 to 2 m at the base, hardened red earth, rain furrows, smaller towers leaning against it", ["w", "h", "d"],
    [W(1.15, 0.4, 3.5), H(1.25, 0.3, 4), D(1.05, 0.4, 3.5), count("spires", "Torres", "Spires", 3, 1, 3), ratio("rough", "Sulcos da chuva", "Rain furrows", 0.55), count("clods", "Torrões no chão", "Clods at its foot", 5, 0, 8), GRASS(0.6), EARTH("clay_red"), BLADE("leaf_straw")],
    [heap(SPIRE, 12, "earth", MID, SPIRES, "spires", wob="0.22", jag="(0.05 + 0.16 * rough)", furrow="0.5 * rough", joined=False), heap(((1.0, -0.02), (0.74, 0.4), (0.5, 0.8), (0, 1)), 7, "earth", FAR, SPIRES, "spires", wob="0.22", jag="0.0", joined=False), stone("earth", MID, "clods", CLOD, 5, 2),
     fringe("3 * round(23 * grass)", {}, "w * 0.46", "d * 0.46", "clamp(0.24 * h, 0.12, 0.2 + 0.2 * w)", MID, spread="0.2"), fringe("3 * round(7 * grass)", {}, "w * 0.46", "d * 0.46", "clamp(0.28 * h, 0.14, 0.22 + 0.2 * w)", FAR, seed=400, spread="0.2")],
    over="0.3 + 0.16 * max(w, d)", loose=True, below=0.06)

if __name__ == "__main__":
    save(rocks, boulder, rock_wall, pebbles, gravel, dry_leaves, sand_dune, cliff_piece, stepping_stones, pond, waterfall, stream_bed, driftwood, termite_mound)
