"""nature.ground: stones, sand, leaves, water in the open. Usage: python3 tools/families/ground.py
A stone is a ball of flat faces: every corner of its net goes out from the middle until it meets the nearest of eight planes that cut the ball at odd
angles, so that it has the broad faces, the edges and the broken corners of a real one, each different by the seed. `heap` is the same net for what lies in a pile."""
import re, sys
from math import cos, pi, sin

from lib import *
from plants import SPOT, rising
from tree_kit import wood

M = "Medidas usuais: "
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


def reach_of(ux, uy, uz, cut=None):
    """How far a stone goes in the way (ux, uy, uz)."""
    far = "0.94"
    for j in range(SIDES_ + TOPS_):
        far = f"max({far}, {ux} * px{j} + {uy} * py{j} + {uz} * pz{j})"
    return f"1 / max({far}, {cut})" if cut else f"1 / {far}"


def stone(m, lv, many, own, around, rings, low=-42, sharp="0.24", rough="0.05", lean="6", when=None, moss=None, cut=None, thick=0.003):
    """`many` stones. `own` gives, for stone k: ox, oy, oz its middle, sx_, sy_, sz_ its half sizes, yaw_ and sd, a number of its own (they should stand 1000 apart).
    `moss`: how much of what looks up is green; `cut`: a formula of ux, uy, uz, one more plane that takes a part of it away."""
    N, R = around, rings
    let = dict(k=f"floor(i / {N * R})", qa=f"floor((i % {N * R}) / {N})", qb=f"i % {N}", **own, **planes(sharp))
    points = []
    for c, (da, db) in enumerate(((0, 1), (0, 0), (1, 0), (1, 1))):
        let |= {f"a{c}": f"qa + {da}", f"b{c}": f"(qb + {db}) % {N}", f"n{c}": f"sd + 60 + a{c} * {N} + b{c}",
                f"e{c}": f"a{c} > {R - 0.5} ? 90 : {low} + {90 - low} * a{c} / {R} + (a{c} > 0 ? {60 / R:.1f} * (rand(n{c}) - 0.5) : 0)", f"z{c}": f"360 * (b{c} + 0.5 * (rand(n{c} + 300) - 0.5) + 0.25 * (a{c} % 2)) / {N}",
                f"ux{c}": f"cos(e{c}) * sin(z{c})", f"uy{c}": f"sin(e{c})", f"uz{c}": f"cos(e{c}) * cos(z{c})", f"r{c}": f"({reach_of(f'ux{c}', f'uy{c}', f'uz{c}', cut and re.sub('(u[xyz])', chr(92) + 'g<1>' + str(c), cut))}) * (1 + {rough} * (rand(n{c} + 600) - 0.5))"}
        points.append([f"ux{c} * r{c} * sx_", f"uy{c} * r{c} * sy_", f"uz{c} * r{c} * sz_"])
    return sheet(thick, points, ["ox", "oy", "oz"], [m, "moss"] if moss else m, lv, let=let, count=f"({many}) * {N * R}", turn=[f"{lean} * (rand(sd + 41) - 0.5)", "yaw_", f"{lean} * (rand(sd + 42) - 0.5)"], joined=True, when=when,
                 pick=f"rand(sd + 800 + qa * {N} + qb) < ({moss}) * (0.1 + 1.1 * max(0, uy2)) * (0.6 + 0.8 * rand(sd + 799)) ? 1 : 0" if moss else None)


def stones(m, many, own, near=(9, 5), far=(6, 3), **k):
    """The same stones near and from afar."""
    return [stone(m, MID, many, own, *near, **k), stone(m, FAR, many, own, *far, **{**k, "rough": "0.0"})]


def on_stone(picture, m, many, own, each, size, up, levels, seed=0, sharp="0.24", lift="0.004", tilt=22, when=None):
    """Cards laid on stones: moss, lichen, tufts in a crack. `each` cards to a stone, at heights `up` (least, most) in degrees."""
    r = lambda q: f"rand(sd + 700 + {seed} + 7 * (i % ({each})) + {q})"
    let = dict(k=f"floor(i / max(1, {each}))", **own, **planes(sharp), ev=f"{up[0]} + {up[1] - up[0]} * {r(0)}", av=f"137.508 * (i % max(1, {each})) + 80 * {r(1)}", vx="cos(ev) * sin(av)", vy="sin(ev)", vz="cos(ev) * cos(av)", rv=reach_of("vx", "vy", "vz"), cs_=f"({size}) * (0.6 + 0.8 * {r(2)})",
               qx="vx * rv * sx_", qy="vy * rv * sy_", qz="vz * rv * sz_", wx="ox + qx * cos(yaw_) + qz * sin(yaw_)", wz="oz - qx * sin(yaw_) + qz * cos(yaw_)", ta="atan2(vx / sx_, vz / sz_) + yaw_", te=f"atan2(vy / sy_, sqrt(pow(vx / sx_, 2) + pow(vz / sz_, 2))) + {tilt} * ({r(3)} - 0.5)")
    return part("card", m, levels, [f"wx + ({lift}) * cos(te) * sin(ta) + cs_ / 2 * sin(te) * sin(ta)", f"oy + qy + ({lift}) * sin(te) - cs_ / 2 * cos(te)", f"wz + ({lift}) * cos(te) * cos(ta) + cs_ / 2 * sin(te) * cos(ta)"], size=["cs_", "cs_"], let=let, count=f"({many}) * ({each})", when=when, turn=["0 - te", "ta", 0], picture=picture)


def fringe(many, own, rx, rz, long, levels, m="leaf", seed=0, picture="turf", spread="0.5", when=None):
    """Grass standing round the foot of something: rx, rz how far out, `long` the length of the blades."""
    r = lambda q: f"rand(i * 7 + {seed + q})"
    return rising(picture, m, many, {**own, "ga": f"i * 137.508 + 50 * {r(1)}", "gl": f"({long}) * (0.55 + 0.7 * {r(2)})", "gf": f"1 + ({spread}) * ({r(3)} - 0.35)"}, [f"({rx}) * gf * sin(ga)", 0, f"({rz}) * gf * cos(ga)"], f"6 + 26 * {r(4)}", f"ga + 120 * ({r(5)} - 0.5)", f"gl * (0.9 + 0.5 * {r(6)})", "gl", levels, when=when)


# ------------------------------------------------------------------ a heap
def heap(rows, N, m, lv, own=None, many="1", wob=0.1, jag="0.05", when=None, faces=1.0, pick=None, thick=0.003):
    """A pile: rings of flat faces from its foot to its top. `rows`: (how far out, how high), from the outermost to the middle, which must be (0, 1).
    `own`: ox, oz its middle, sx_, sz_, sy_ its sizes, sd its number; `wob` how far its outline wanders, `jag` how rough it is."""
    own = own or dict(ox="0", oz="0", sx_="w / 2", sz_="d / 2", sy_="h", sd="0")
    out = []
    for j, ((t0, y0), (t1, y1)) in enumerate(zip(rows, rows[1:])):
        let, points = dict(k=f"floor(i / {N})", qb=f"i % {N}", **own), []
        for c, (da, db) in enumerate(((0, 1), (0, 0), (1, 0), (1, 1))):
            t, y = ((t0, y0), (t1, y1))[da]
            let |= {f"b{c}": f"(qb + {db}) % {N}", f"n{c}": f"sd + {(j + da) * N} + b{c}", f"z{c}": f"360 * b{c} / {N}", f"f{c}": f"{t} * (1 + {wob} * (sin(2 * z{c} + 360 * rand(sd + 901)) + sin(3 * z{c} + 360 * rand(sd + 902)) - 1) / 2 + {jag} * (rand(n{c} + 300) - 0.5))"}
            points.append([f"f{c} * sx_ * sin(z{c})", f"sy_ * ({y}" + (f" + {jag} * {min(y, 0.6):.2f} * (rand(n{c} + 600) - 0.5))" if 0 < y < 1 else ")"), f"f{c} * sz_ * cos(z{c})"])
        out.append(sheet(thick, points, ["ox", 0, "oz"], m, lv, let=let, count=f"({many}) * {N}", joined=True, when=when, pick=pick))
    return out


SLUMP = ((1, -0.01), (0.93, 0.035), (0.8, 0.12), (0.62, 0.32), (0.44, 0.56), (0.27, 0.79), (0.13, 0.95), (0, 1))  # sand: 33 degrees, a foot that has run out, a blunt top
SLUMP_FAR = ((1, -0.01), (0.78, 0.13), (0.4, 0.62), (0, 1))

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
rocks = recipe("rocks", "Rocks", M + "pedras de jardim de 20 cm a 1,20 m, enterradas em cerca de um décimo da altura; 2.600 kg por metro cúbico", ["w", "h", "d"],
    [W(1.6, 0.5, 5), D(1.6, 0.5, 5), H(0.7, 0.2, 2.6), count("num", "Quantidade", "How many", 7, 1, 13), ratio("apart", "Espalhamento", "Spread", 0.6, when="num > 1"), only("num > 1", FLAT(0.35)), MOSS(), GRASS(), ROCK(), BLADE()],
    [stones("rock", "min(num, 3)", LIE, (10, 6), (6, 3), moss="moss"), stones("rock", "max(0, num - 3)", REST, (6, 3), (5, 2), moss="moss"),
     on_stone("clump", "moss", "min(num, 3)", LIE, "round(14 * moss)", "0.16 * max(sx_, sz_) + 0.02", (18, 88), MID, tilt=50), fringe("round(52 * grass)", {}, "w * 0.40", "d * 0.40", "clamp(0.34 * h, 0.08, 0.3)", MID), fringe("round(16 * grass)", {}, "w * 0.40", "d * 0.40", "clamp(0.4 * h, 0.09, 0.34)", FAR, seed=400)],
    over="0.16 + 0.12 * h", loose=True, below="0.12 * h + 0.05", facts=[fact("stones", "Pedras", "Stones", "num")])

# ------------------------------------------------------------------ boulder: one great round block, whole or split by the sun and the rain
HALF = dict(sc="1", sx_="w * 0.52", sz_="d * 0.52", sy_="h * 0.66", oy="h * 0.36", ox="split ? (k == 0 ? -1 : 1) * gap : 0", oz="0", yaw_="0", sd="1000")
CHIP = dict(sx_="0.09 * (w + d) / 2 * (0.6 + 0.9 * rand(k + 31))", sz_="sx_ * (0.7 + 0.4 * rand(k + 32))", sy_="sx_ * 0.6", oy="sy_ * 0.45", ca="k * 137.508 + 360 * rand(33)", ox="(w / 2 - sx_) * (0.92 + 0.1 * rand(k + 34)) * sin(ca)", oz="(d / 2 - sx_) * (0.92 + 0.1 * rand(k + 34)) * cos(ca)", yaw_="360 * rand(k + 35)", sd="3000 + 1000 * k")
boulder = recipe("boulder", "Boulder", M + "matacão de granito arredondado pela chuva, de 1 a 6 m, muitas vezes partido ao meio; 2.650 kg por metro cúbico", ["w", "h", "d"],
    [W(2.6, 0.9, 7), D(2.2, 0.9, 7), H(1.7, 0.6, 5), ratio("soft", "Arredondamento", "Roundness", 0.7), switch("split", "Partido ao meio", "Split in two", True), count("chips", "Lascas no chão", "Chips at its foot", 6, 0, 10), MOSS(0.3), GRASS(), ROCK("rock_pale"), BLADE()],
    [stone("rock", MID, "split ? 2 : 1", HALF, 14, 9, sharp="0.4 - 0.32 * soft", rough="0.035", lean="0", cut="split ? (k == 0 ? 1 : -1) * (ux * 0.97 + uy * 0.16 + uz * 0.2) / 0.03 : 0", moss="moss"), stone("rock", FAR, "split ? 2 : 1", HALF, 8, 4, sharp="0.4 - 0.32 * soft", rough="0", lean="0", cut="split ? (k == 0 ? 1 : -1) * (ux * 0.97 + uy * 0.16 + uz * 0.2) / 0.03 : 0", moss="moss"),
     stone("rock", MID, "chips", CHIP, 6, 3), on_stone("clump", "moss", "1", {**HALF, "ox": "0"}, "round(40 * moss)", "0.07 * w + 0.02", (40, 88), MID, sharp="0.4 - 0.32 * soft", tilt=50), on_stone("clump", "lichen", "1", {**HALF, "ox": "0"}, "18", "0.05 * w + 0.02", (0, 70), NEAR, seed=300, sharp="0.4 - 0.32 * soft", tilt=6),
     fringe("round(70 * grass)", {}, "w * 0.5", "d * 0.5", "clamp(0.2 * h, 0.12, 0.45)", MID, spread="0.25"), fringe("round(18 * grass)", {}, "w * 0.5", "d * 0.5", "clamp(0.24 * h, 0.14, 0.5)", FAR, seed=400, spread="0.25")],
    dict(gap="0.02 * w"), over="0.3 + 0.12 * h", loose=True, below="0.12 * h + 0.05", facts=[fact("mass", "Peso, cerca de", "Weight, about", "round(w * h * d * 0.52 * 2.65 * 10) / 10", "t")])

# ------------------------------------------------------------------ a wall of layered rock
LAYER = dict(ly="floor(i / nb)", bx="i % nb", sd="100 * (i + 1)", y0="ly > 0 ? h * (ly + 0.5 * (rand(ly + 41) - 0.5)) / nl : -0.04", y1="h * (ly + 1 + (ly < nl - 1 ? 0.5 * (rand(ly + 42) - 0.5) : 0)) / nl", cut0="bx == 0 ? 0.05 * rand(ly + 43) : (bx + 0.7 * (rand(ly * 9 + bx + 44) - 0.5)) / nb", cut1="bx == nb - 1 ? 1 - 0.05 * rand(ly + 45) : (bx + 1 + 0.7 * (rand(ly * 9 + bx + 45) - 0.5)) / nb",
             x0="-w / 2 + w * cut0 + 0.004", x1="-w / 2 + w * cut1 - 0.004", zf="d / 2 - lean_ * (ly + 0.5) / nl - 0.24 * d * rand(sd + 1) * rough", dp="0.13 * d * rough")
FRONT_ = [(0, 0.0), (0.12, 0.7), (0.3, 1), (0.47, 0.8), (0.63, 1), (0.82, 0.75), (1, 0.05)]
FALLEN = dict(sx_="(0.05 + 0.07 * rand(k + 51)) * min(w, 2.4 * h)", sz_="sx_ * (0.7 + 0.4 * rand(k + 52))", sy_="sx_ * (0.6 + 0.3 * rand(k + 53))", oy="sy_ * 0.45", ox="(w - 2 * sx_) * ((k + 0.5 + 0.8 * (rand(k + 54) - 0.5)) / max(1, fallen) - 0.5)", oz="d / 2 + sz_ * (0.3 + 0.8 * rand(k + 55))", yaw_="360 * rand(k + 56)", sd="1000 * (k + 5)")
rock_wall = recipe("rock_wall", "Rock face", M + "paredão de arenito em camadas de 20 a 60 cm de espessura, com juntas verticais a cada 0,80 a 2,00 m, de 2 a 10 m de altura; blocos caídos no pé", ["w", "h", "d"],
    [W(4.2, 1.5, 14), H(3, 1, 10), length("d", "Profundidade", "Depth", 1.3, 0.6, 4, "z"), length("bed", "Espessura das camadas", "Layer thickness", 0.34, 0.15, 0.8), ratio("rough", "Saliências", "Roughness", 0.6), ratio("batter", "Recuo no alto", "Setback at the top", 0.35), count("fallen", "Blocos caídos", "Fallen blocks", 5, 0, 9), GRASS(), ROCK("rock_ochre"), ROCK("rock_red", "Camadas intercaladas", "Layers between", "band"), BLADE()],
    [prism("y1 - y0 - 0.008", [*[[f"x0 + (x1 - x0) * {t}", f"dp * {1 - o:.2f} * (0.4 + 1.2 * rand(sd + {j + 2})) - zf"] for j, (t, o) in enumerate(FRONT_)], ["x1", "d / 2 - 0.02"], ["x0", "d / 2 - 0.02"]], [0, "(y0 + y1) / 2", 0], ["rock", "band"], MID, let=LAYER, count="nl * nb", turn=[-90, 0, 0], round="min(0.04, (y1 - y0) * 0.2)", joined=True, pick="rand(ly + 60) < 0.3 ? 1 : 0"),
     box("x1 - x0", "y1 - y0", "zf + d / 2 - 0.02 - 0.5 * dp", [ "(x0 + x1) / 2", "y0", "(zf - d / 2 - 0.5 * dp) / 2"], ["rock", "band"], FAR, let=LAYER, count="nl * nb", joined=True, pick="rand(ly + 60) < 0.3 ? 1 : 0", hide="back bottom left right"),
     box("w * 0.86", "h - 0.1", "d * 0.5", [0, 0, "-d * 0.22"], "rock", ALL, hide="bottom"), stone("rock", MID, "fallen", FALLEN, 7, 4), stone("rock", FAR, "fallen", FALLEN, 4, 2, rough="0"),
     rising("arching", "leaf", "round(grass * 11 * w)", dict(gx="(i + rand(i + 71)) / n - 0.5", gl="(0.18 + 0.2 * rand(i + 72)) * min(1.3, 0.6 + 0.2 * h)"), ["gx * w * 0.94", "h - 0.03", "d * (-0.4 + 0.55 * rand(i + 73)) - lean_ * 0.6"], "10 + 30 * rand(i + 74)", "300 * (rand(i + 75) - 0.5)", "gl * 1.2", "gl", ALL),
     rising("arching", "leaf", "round(grass * nl * 1.6)", dict(ly="1 + floor(rand(i + 80) * (nl - 1.01))", gl="0.14 + 0.16 * rand(i + 81)"), ["w * 0.9 * (rand(i + 82) - 0.5)", LAYER["y0"], "d / 2 - lean_ * ly / nl - 0.2 * d * rough"], "40 + 30 * rand(i + 83)", "90 * (rand(i + 84) - 0.5)", "gl * 1.3", "gl", MID),
     rising("turf", "leaf", "round(grass * 9 * w)", dict(gx="(i + rand(i + 91)) / n - 0.5", gl="0.12 + 0.18 * rand(i + 92)"), ["gx * w", 0, "d / 2 + 0.3 * rand(i + 93) - 0.02"], "4 + 20 * rand(i + 94)", "120 * (rand(i + 95) - 0.5)", "gl * 1.4", "gl", ALL)],
    dict(nl="clamp(round(h / bed), 3, 18)", nb="clamp(round(w / 1.5), 2, 8)", lean_="batter * d * 0.6"), over="0.45 + 0.1 * min(w, 2.4 * h)", loose=True, below=0.2, facts=[fact("layers", "Camadas", "Layers", "nl")])

# ------------------------------------------------------------------ pebbles, gravel, leaves: what covers the ground
TONES = ["rock_grey", "rock_brown", "rock_pale", "rock_ochre", "marble_white", "marble_white", "rock_pale", "marble_warm", "rock_dark", "granite_black", "rock_dark", "marble_black"]
GRID = dict(gx="i % nx", gz="floor(i / nx)", sd="40 * (i + 3)", px="-w / 2 + (gx + 0.5 + 0.5 * (gz % 2) - 0.25 + 0.5 * (rand(sd + 31) - 0.5)) * w / nx", pz="-d / 2 + (gz + 0.5 + 0.5 * (rand(sd + 32) - 0.5)) * d / nz", q_="max(abs(px) / (w / 2), abs(pz) / (d / 2))", ps="cell * (0.46 + 0.22 * rand(sd + 33))")
pebbles = recipe("pebbles", "Pebbles", M + "seixo rolado de rio de 3 a 15 cm, em camada de 5 a 8 cm sobre manta; cerca de 80 kg por metro quadrado", ["w", "tall", "d"],
    [W(0.95, 0.3, 4), D(0.8, 0.3, 4), length("size", "Tamanho dos seixos", "Pebble size", 0.075, 0.03, 0.2), FLAT(0.45), ratio("loose_", "Soltos em volta", "Stray ones", 0.4), choice("tone", "Cor", "Colour", "river", ("river", "De rio, misturados", "River, mixed"), ("white", "Brancos", "White"), ("black", "Pretos", "Black")), SAND("dune_grey")],
    [upright(blot(18, "w / 2 * 1.02", "d / 2 * 1.02", 5, 0.05), "tall * 0.25", [0, 0, 0], "sand", ALL),
     *[flagstone(points, "ps", "ps * (0.62 + 0.22 * rand(sd + 34))", "ps * (1.15 - 0.7 * flat) * (0.8 + 0.35 * rand(sd + 35))", ["px", "tall * 0.25 + tk * 0.3 + (rand(sd + 36) < 0.22 ? tk * 0.4 : 0)", "pz"], TONES, lv, "nx * nz", {**GRID, **more}, uneven=0.26, soft=soft, tilt="30", pick="tone * 4 + floor(rand(sd + 37) * 3.99)", when="rand(sd + 38) < 0.99 - 0.6 * step(0.93, q_)") for points, lv, soft, more in ((7, NEAR, 0.46, {}), (5, [1, 1], None, {"ps": GRID["ps"] + " * 1.05"}))],
     *[flagstone(5, "ps", "ps * 0.7", "ps * 0.6", ["px", "tall * 0.25 + tk * 0.2", "pz"], TONES, FAR, "min(18, nx * nz)", dict(SPOT, sd="40 * (i + 3)", px="ux * w * 0.92", pz="uz * d * 0.92", ps="cell * 0.7 + 0.03 * sqrt(w * d)"), soft=None, pick="tone * 4 + floor(rand(sd + 37) * 3.99)")],
     flagstone(7, "ps", "ps * 0.7", "ps * 0.7", ["(w / 2 + size * (0.2 + 1.6 * rand(sd + 32))) * sin(sa) * 1.05", "tk * 0.38", "(d / 2 + size * (0.2 + 1.6 * rand(sd + 32))) * cos(sa) * 1.05"], TONES, MID, "round(loose_ * 24)", dict(sd="40 * i + 30000", sa="i * 137.508", ps="size * (0.25 + 0.3 * rand(sd + 33))"), uneven=0.26, soft=0.45, tilt="10", pick="tone * 4 + floor(rand(sd + 37) * 3.99)")],
    dict(cell="max(size, sqrt(w * d / 380))", tall="size * 0.5 + 0.03", nx="max(3, floor(w / cell))", nz="max(3, floor(d / cell))"), over="0.05 + 2.2 * size", loose=True, below=0.02, fixed="y", facts=[fact("mass", "Peso, cerca de", "Weight, about", "round(w * d * 80)", "kg")])

STONES = ["rock_grey", "rock_pale", "rock_dark", "rock_brown"]
gravel = recipe("gravel", "Gravel", M + "brita 1 e 2 de 10 a 25 mm, brita 3 de 25 a 50 mm, cascalho de 5 a 80 mm; 1.500 kg por metro cúbico, talude natural de 35 a 40 graus", ["w", "h", "d"],
    [W(1.8, 0.5, 6), D(1.4, 0.5, 6), H(0.16, 0.03, 0.8), length("size", "Tamanho das pedras", "Stone size", 0.055, 0.02, 0.14), ratio("loose_", "Soltas em volta", "Stray ones", 0.5), switch("earth_mix", "Terra misturada", "Mixed with earth", False), ROCK("rock_grey", "Pedra principal", "Main stone")],
    [low_heap((1, 0.86, 0.68, 0.46, 0.22, 0), 14, ["gravel", "clay_brown"], MID, pick="earth_mix && rand(sd + 500 + i * 7) < 0.45 ? 1 : 0", jag="0.12"), low_heap((1, 0.55, 0), 9, ["gravel", "clay_brown"], FAR, pick="earth_mix && rand(sd + 500 + i * 7) < 0.45 ? 1 : 0", jag="0.02"),
     *[flagstone(5, "ps", "ps * (0.6 + 0.3 * rand(sd + 34))", "ps * (0.6 + 0.6 * rand(sd + 35))", ["gt * gr * w / 2 * sin(ga)", f"h * {LOW('gt')} * (gt > 1 ? 0 : 1) + tk * 0.36", "gt * gr * d / 2 * cos(ga)"], ["rock", *STONES], lv, many, dict(ga="i * 137.508", sd=f"40 * i + {seed}", gt="sqrt((i + 0.5) / n) * (1.06 + 0.28 * loose_ * rand(sd + 30))", gr=f"{0.94}", ps="big * (0.36 + 0.4 * rand(sd + 33))"), uneven=0.5, soft=None, tilt="50", pick="rand(sd + 37) < 0.55 ? 0 : 1 + floor(rand(sd + 38) * 3.99)") for lv, many, seed in ((MID, "min(70, num)", 5000), (NEAR, "max(0, num - 70)", 20000))]],
    dict(big="max(size, sqrt(w * d / 260))", num="clamp(round(w * d / (size * size) * 0.6), 60, 330)"), over="0.06 + 0.2 * max(w, d)", loose=True, below=0.03, facts=[fact("volume", "Volume, cerca de", "Volume, about", "round(w * d * h * 0.35 * 100) / 100", "m3")])

LEAF_TONES = ["leaf_dry", "leaf_ochre", "leaf_umber", "leaf_dry", "leaf_straw"]
FALLEN_LEAF = lambda seed, big: dict(OVER(seed), sd=f"20 * i + {seed}", gq=f"gt * (0.72 + 0.5 * apart * rand(sd + 1))", ls=f"size * {big} * (0.65 + 0.6 * rand(sd + 2))", tilt_="(rand(sd + 3) - 0.35) * 56", ya="360 * rand(sd + 4)", px="gq * w / 2 * sin(ga)", pz="gq * d / 2 * cos(ga)", up_=f"h * {LOW('gq')} * step(gq, 1)")
dry_leaves = recipe("dry_leaves", "Dry leaves", M + "folhas caídas de 5 a 15 cm; monte varrido de 10 a 40 cm de altura; 60 a 100 kg por metro cúbico", ["w", "h", "d"],
    [W(1.7, 0.5, 5), D(1.5, 0.5, 5), H(0.24, 0.03, 0.7), length("size", "Tamanho das folhas", "Leaf size", 0.1, 0.05, 0.2), ratio("many", "Quantidade", "How many", 0.7, 0.2, 1), ratio("apart", "Espalhamento", "Spread", 0.6), ratio("green", "Folhas ainda verdes", "Still green ones", 0.08), count("twigs", "Gravetos", "Twigs", 4, 0, 10)],
    [low_heap((1, 0.8, 0.55, 0.28, 0), 12, ["leaf_dry", "leaf_umber", "leaf_ochre"], ALL, own=dict(ox="0", oz="0", sx_="w * 0.41", sz_="d * 0.41", sy_="h * 0.93", sd="0"), pick="floor(rand(i * 7 + 5) * 2.99)", jag="0.14"),
     *[card_(pic, [*LEAF_TONES, "leaf_fresh"], "ls * 0.86", "ls", much, {}, ["px + ls / 2 * cos(tilt_) * sin(ya)", "up_ + 0.006 + 0.02 * h * rand(sd + 5) + ls * (0.5 + 0.5 * step(0, 0 - tilt_)) * abs(sin(tilt_)) * 0.6", "pz + ls / 2 * cos(tilt_) * cos(ya)"], ["-90 + tilt_", "ya", 0], lv, more=FALLEN_LEAF(seed, big), pick="rand(sd + 6) < green ? 5 : floor(rand(sd + 7) * 4.99)") for pic, lv, much, seed, big in (("leaf", MID, "round(210 * many)", 100, 1.15), ("leaf", NEAR, "round(140 * many)", 9000, 1.0), ("crown_oakleaf", NEAR, "round(16 * many)", 16000, 1.7), ("clump", FAR, "round(46 * many)", 26000, 2.2))],
     tube("0.003 + 0.004 * rand(i + 41)", [["-tl", 0, 0], ["-tl * 0.2", "0.01", "tl * 0.12"], ["tl", 0.004, "-tl * 0.05"]], ["w * 0.36 * sin(i * 137.5 + 40)", f"h * {LOW('0.72')} + 0.02", "d * 0.36 * cos(i * 137.5 + 40)"], "bark_dry", MID, let=dict(tl="0.1 + 0.16 * rand(i + 42)"), count="twigs", turn=[0, "360 * rand(i + 43)", "12 * (rand(i + 44) - 0.5)"])],
    over="0.1 + 0.16 * max(w, d) + size", loose=True, below=0.03)

# ------------------------------------------------------------------ a dune: gentle where the wind climbs it, 33 degrees where the sand slides
CREST = lambda u: f"(form == 0 ? d * (-0.06 + 0.44 * {u} * {u}) : d * 0.10 * sin({u} * 210 + 360 * rand(4)))"
TOP = lambda u: f"(h * pow(max(0, 1 - {u} * {u}), 0.8) * (1 + 0.10 * sin({u} * 250 + 360 * rand(5)) - 0.05))"
BACK = lambda u: f"(form == 0 ? d * (-0.5 + 0.88 * pow(abs({u}), 3)) : {CREST(u)} - d * 0.42 * sqrt(max(0, 1 - {u} * {u})))"
WIND, LEE = 6, 3


def dune_at(u, v):
    """A point of the dune: u from side to side, v from the back (0) over the crest (1) to the foot of the slip face (2)."""
    return [f"{u} * w / 2", f"{TOP(u)} * ({v} < 1 ? pow(sin(90 * min(1, {v})), 1.25) : 2 - {v}) - 0.012 * step(0.999, abs({v} - 1))", f"({v} < 1 ? {BACK(u)} + ({CREST(u)} - {BACK(u)}) * {v} : {CREST(u)} + ({v} - 1) * {TOP(u)} * 1.5)"]


def dune_faces(C, wind, lee, lv):
    let, points = dict(q=f"i % {C}", j=f"floor(i / {C})"), []
    for c, (da, db) in enumerate(((0, 0), (0, 1), (1, 1), (1, 0))):
        let |= {f"u{c}": f"sin(90 * ((q + {1 - db}) / {C / 2} - 1))", f"v{c}": f"(j + {da}) < {wind} ? (j + {da}) / {wind} : 1 + (j + {da} - {wind}) / {lee}"}
        x, y, z = dune_at(f"u{c}", f"v{c}")
        let |= {f"x{c}": x, f"y{c}": y, f"z{c}": z}
        points.append([f"x{c}", f"y{c}", f"z{c}"])
    return sheet(0.004, points[::-1], [0, 0, 0], "sand", lv, let=let, count=C * (wind + lee), joined=True)


sand_dune = recipe("sand_dune", "Sand dune", M + "barlavento de 10 a 15 graus, face de deslizamento de 32 a 34 graus, barcana em meia-lua com as pontas a favor do vento; ondulações de 8 a 15 cm", ["w", "h", "d"],
    [W(7, 2, 24), D(6, 2, 20, "Profundidade", "Depth"), H(1.3, 0.25, 6), choice("form", "Forma", "Form", "crescent", ("crescent", "Meia-lua", "Crescent"), ("ridge", "Cordão", "Ridge")), ratio("ripples", "Ondulações do vento", "Wind ripples", 0.7), ratio("grass", "Capim de praia", "Beach grass", 0.4), SAND(), stuff("leaf", "Cor do capim", "Grass colour", "leaf_straw", "leaf", "grass > 0")],
    [dune_faces(16, WIND, LEE, MID), dune_faces(8, 3, 1, FAR),
     tube("0.012 + 0.006 * min(2, h)", [dune_at(f"({u} + ru)", f"(rv + 0.03 * sin({u * 400:.0f} + 90 * i))") for u in (-0.17, -0.1, -0.04, 0.03, 0.1, 0.17)], [0, "-0.004", 0], "sand", NEAR, let=dict(rv="0.24 + 0.7 * ((i % 13) + 0.5) / 13", ru="(floor(i / 13) - 1) * 0.36 + 0.12 * (rand(i + 60) - 0.5)"), count="round(ripples * 39)"),
     *[rising(p, "leaf", many, dict(gc="i % 9", ru="0.9 * (rand(gc + 71) * 2 - 1)", rv="gc % 3 == 0 ? 0.15 + 0.5 * rand(gc + 72) : 1.75 + 0.3 * rand(gc + 73)", gl="(0.35 + 0.35 * rand(i + 74)) * clamp(0.5 + 0.35 * h, 0.4, 1.2)"), [dune_at("ru", "rv")[0] + " + 0.3 * gl * sin(i * 80)", f"max(-0.01, {dune_at('ru', 'rv')[1]}) - 0.02", dune_at("ru", "rv")[2] + " + 0.3 * gl * cos(i * 80)"], "10 + 26 * rand(i + 75)", "i * 137.5", "gl", "gl", lv) for p, many, lv in (("arching", "round(grass * 63)", ALL), ("tuft", "round(grass * 63)", NEAR))]],
    over="0.75 * h + 0.6", loose=True, below=0.05, facts=[fact("volume", "Areia, cerca de", "Sand, about", "round(w * d * h * 0.3 * 10) / 10", "m3")])

# ------------------------------------------------------------------ cliff
MASS = dict(sx_="w / masses * 0.72", sz_="d * 0.34 * (0.9 + 0.3 * rand(k + 11))", top_="h * (0.86 + 0.16 * rand(k + 12))", oy="top_ * 0.42", sy_="top_ * 0.70", ox="-w / 2 + w * (k + 0.5) / masses + 0.05 * w * (rand(k + 13) - 0.5)", oz="d * (0.14 + 0.1 * (k % 2) - 0.05 * rand(k + 14))", yaw_="24 * (rand(k + 15) - 0.5)", sd="1000 * (k + 1)")
SCREE = dict(sx_="(0.05 + 0.08 * rand(k + 51)) * min(w, 1.6 * h)", sz_="sx_ * (0.7 + 0.4 * rand(k + 52))", sy_="sx_ * (0.7 + 0.3 * rand(k + 53))", oy="sy_ * 0.42", ox="(w - 2 * sx_) * ((k + 0.5 + 0.8 * (rand(k + 54) - 0.5)) / 6 - 0.5)", oz="d * 0.5 - sz_ * (0.2 + 0.5 * rand(k + 55))", yaw_="360 * rand(k + 56)", sd="1000 * (k + 9)")
HILL = lambda a, b: [f"w / 2 * (2 * ({a}) - 1) * (0.985 - 0.05 * ({b}) + 0.02 * rand(round(({b}) * 5) * 9 + round(({a}) * 8) + 21))", f"h * (0.93 - 0.05 * rand(round(({a}) * 8) + 31)) * (1 - pow(max(0, ({b}) - 0.32) / 0.68, 1.5)) * (1 - 0.5 * pow(abs(2 * ({a}) - 1), 4) * ({b})) - 0.02", f"d * (0.16 - 0.66 * ({b}))"]
cliff_piece = recipe("cliff_piece", "Cliff", M + "penhasco de 3 a 20 m com fraturas a cada 1 a 3 m, topo com terra e capim, blocos de 30 cm a 1,50 m caídos no pé; encosta atrás para encostar no terreno", ["w", "h", "d"],
    [W(6.5, 2.5, 20), H(4.6, 1.5, 16), length("d", "Profundidade", "Depth", 4.4, 2, 14, "z"), count("masses", "Blocos da face", "Masses in the face", 4, 2, 5), ratio("sharp", "Quinas vivas", "Sharpness", 0.6), switch("scree", "Pedras caídas", "Scree", True), GRASS(0.6), ROCK("rock_brown"), EARTH("clay_red", "Terra da encosta", "Earth of the slope"), BLADE()],
    [stone("rock", MID, "masses", MASS, 12, 7, sharp="0.2 + 0.3 * sharp", rough="0.07", lean="8", low=-46, moss="0.25 * grass"), stone("rock", FAR, "masses", MASS, 7, 3, sharp="0.2 + 0.3 * sharp", rough="0", lean="8", low=-46), stone("rock", MID, "scree ? 6 : 0", SCREE, 6, 3), stone("rock", FAR, "scree ? 6 : 0", SCREE, 4, 2, rough="0"),
     *[sheet(0.02, [HILL(f"qa / {c}", f"(qb + 1) / {r}"), HILL(f"(qa + 1) / {c}", f"(qb + 1) / {r}"), HILL(f"(qa + 1) / {c}", f"qb / {r}"), HILL(f"qa / {c}", f"qb / {r}")][::-1], [0, 0, 0], ["grass", "earth"], lv, let=dict(qa=f"i % {c}", qb=f"floor(i / {c})"), count=c * r, joined=True, pick=f"qb < 1 || rand(i + 61) > 0.35 + 0.65 * grass ? 1 : 0") for c, r, lv in ((8, 5, MID), (4, 3, FAR))],
     *[sheet(0.02, [[f"{s} * w / 2 * (0.985 - 0.05 * b1)", f"{HILL(('1' if s > 0 else '0'), 'b1')[1]}", HILL("0", "b1")[2]], [f"{s} * w / 2 * 0.98", -0.03, HILL("0", "b1")[2]], [f"{s} * w / 2 * 0.98", -0.03, HILL("0", "b0")[2]], [f"{s} * w / 2 * (0.985 - 0.05 * b0)", f"{HILL(('1' if s > 0 else '0'), 'b0')[1]}", HILL("0", "b0")[2]]][::s], [0, 0, 0], "earth", ALL, let=dict(b0="i / 5", b1="(i + 1) / 5"), count=5, joined=True) for s in (1, -1)],
     *[rising(p, "leaf", many, dict(ga="rand(i * 5 + 71)", gb="(0.03 + 0.8 * rand(i * 5 + 72))", gl="(0.22 + 0.24 * rand(i * 5 + 73)) * clamp(0.5 + 0.12 * h, 0.7, 1.6)"), [f"w * 0.92 * (ga - 0.5)", HILL("ga", "gb")[1] + " - 0.05", HILL("ga", "gb")[2]], "8 + 26 * rand(i * 5 + 74)", "360 * rand(i * 5 + 75)", "gl * 1.2", "gl", lv) for p, many, lv in (("arching", "round(grass * 70)", MID), ("tuft", "round(grass * 40)", NEAR), ("arching", "round(grass * 20)", FAR))]],
    over="0.8 + 0.1 * h", loose=True, below="0.15 * h + 0.1", facts=[fact("drop", "Queda", "Drop", "h * 0.9", "m")], anchors=[anchor("view", "stand", [0, "h * 0.93", 0], 0)])

# ------------------------------------------------------------------ stepping stones
STEP = dict(sd="50 * (i + 2)", pz="-d / 2 + d * (i + 0.5) / ns", px="bend_ * sin(360 * (i + 0.5) / ns * 0.75 + 40) + 0.05 * (rand(sd + 41) - 0.5)")
TOPS = "0.012 + rise"
stepping_stones = recipe("stepping_stones", "Stepping stones", M + "placas de 35 a 60 cm, 4 a 8 cm de espessura, 60 a 65 cm de centro a centro (um passo), 1 a 3 cm acima do gramado", ["w", "rise + 0.012", "d"],
    [W(0.8, 0.4, 2.4), D(3.3, 1.2, 12), length("size", "Tamanho das pedras", "Stone size", 0.48, 0.28, 0.9), length("pitch", "Passo", "Pace", 0.63, 0.45, 0.9), length("rise", "Altura acima do chão", "Height above the ground", 0.03, 0.01, 0.12), choice("form", "Tipo", "Kind", "wild", ("wild", "Pedra irregular", "Irregular stone"), ("square", "Placa serrada", "Sawn slab"), ("log", "Fatia de tronco", "Log slice")), GRASS(0.6), only("form < 2", ROCK("rock_pale")), only("form == 2", stuff("bark", "Casca", "Bark", "bark_brown", "bark")), BLADE()],
    [flagstone(11, "sz_ / 2 * 1.16", "sz_ / 2 * 0.98", "rise + 0.05", ["px", "0.012 + rise / 2 - 0.025", "pz"], "rock", MID, "form == 0 ? ns : 0", STEP, uneven=0.3, soft=0.2, tilt="2"), flagstone(7, "sz_ / 2 * 1.16", "sz_ / 2 * 0.98", "rise + 0.05", ["px", "0.012 + rise / 2 - 0.025", "pz"], "rock", FAR, "form == 0 ? ns : 0", STEP, uneven=0.3, soft=None, tilt="2"),
     box("min(w * 0.96, sz_ * 1.5)", "rise + 0.05", "sz_ * 0.84", ["px * 0.3", "-0.038", "pz"], "rock", ALL, let=STEP, count="form == 1 ? ns : 0", round=0.008, turn=[0, "5 * (rand(sd + 42) - 0.5)", 0]),
     cyl("sz_ * 0.5", "rise + 0.05", ["px", "-0.038", "pz"], "bark", ALL, let=STEP, count="form == 2 ? ns : 0", top="sz_ * 0.49", round=0.006, grain="y"), *[cyl(f"sz_ * 0.46 * (1 - q_ / 9)", 0.0012, ["px", f"0.0116 + rise + 0.0006 * q_", "pz"], ["wood_ring", "wood_ring_dark"], lv, let=dict(kk=f"floor(i / {each})", q_=f"i % {each}", **{a: re.sub(r"\bi\b", "kk", b) for a, b in STEP.items()}), count=f"form == 2 ? ns * {each} : 0", pick="i") for lv, each in ((MID, 9), (FAR, 1))],
     *[rising(p, "leaf", many, dict(kk="i % ns", **{a: re.sub(r"\bi\b", "kk", b) for a, b in STEP.items()}, ga="i * 137.508", gl="(0.05 + 0.08 * rand(i * 5 + 73)) * (1 + 3 * rise)", gr="sz_ * (0.56 + 0.12 * rand(i * 5 + 74))"), ["px + gr * 1.12 * sin(ga)", 0, "pz + gr * 0.98 * cos(ga)"], "6 + 30 * rand(i * 5 + 75)", "ga + 90 * (rand(i * 5 + 76) - 0.5)", "gl * 2", "gl", lv) for p, many, lv in (("turf", "round(grass * min(24 * ns, 340))", NEAR), ("tuft", "round(grass * 7 * ns)", ALL))]],
    dict(ns="clamp(round(d / pitch), 2, 22)", sz_="min(size, min(w * 0.8, d / ns * 0.92))", bend_="max(0, (w - sz_ * 1.2) / 2)"), over=0.22, loose=True, below=0.05, facts=[fact("steps", "Pedras", "Stones", "ns"), fact("pace", "Passo", "Pace", "d / ns", "m")], anchors=[anchor("a", "walk", [0, 0, "d / 2 + 0.3"], 180), anchor("b", "walk", [0, 0, "-d / 2 - 0.3"], 0)])

# ------------------------------------------------------------------ a pond: the ground opens along its edge, stones hold it
KP = 26
RHO = lambda t: f"(1 + 0.15 * (sin(2 * ({t}) + 360 * rand(1)) + sin(3 * ({t}) + 360 * rand(2)) - 1.2) / 2)"
EDGE = lambda t, out="0": (f"(({out}) + a * {RHO(t)}) * cos({t})", f"(({out}) + b * {RHO(t)}) * sin({t})")  # (x, -z) of the water's edge
ring_ = lambda n, out="0": [list(EDGE(f"{360 * k / n:.3f}", out)) for k in range(n)]
KERBS = dict(tk_="360 * (k + 0.3 * (rand(k + 21) - 0.5)) / kerbs", sx_="gap_ * (0.52 + 0.18 * rand(k + 22))", sz_="stone_ * (0.42 + 0.2 * rand(k + 23))", sy_="stone_ * (0.34 + 0.22 * rand(k + 24))", oy="sy_ * 0.28", ox=EDGE("tk_", "stone_ * 0.22")[0], oz="0 - " + EDGE("tk_", "stone_ * 0.22")[1], yaw_="tk_ + 90 + 24 * (rand(k + 25) - 0.5)", sd="1000 * (k + 1)")
pond = recipe("pond", "Garden pond", M + "laguinho de 40 a 90 cm de profundidade (60 cm ou mais com peixes), manta de vedação, borda de pedras de 25 a 50 cm, um terço da água coberto por plantas", ["w", "0.2 * stone_ + 0.05", "d"],
    [W(3.6, 1.6, 9), D(2.7, 1.4, 8), length("deep", "Profundidade", "Depth", 0.6, 0.25, 1.4, step=0.05), length("size", "Tamanho das pedras", "Stone size", 0.38, 0.2, 0.8), ratio("pads", "Ninfeias", "Water lilies", 0.5), ratio("rushes", "Juncos", "Rushes", 0.6), MOSS(0.4), ROCK("rock_grey"), WATER("water_deep"), stuff("flower", "Cor das flores", "Flower colour", "flower_pink", "flower", "pads > 0")],
    [upright(ring_(KP, "stone_ * 0.55"), 0.03, [0, -0.012, 0], "clay_dark", ALL, holes=[ring_(KP)]),
     *[sheet(0.02, [["x1_", "y1_", "z1_"], ["x0_", "y1_", "z0_"], ["x0_ * s1_ / s0_", "y0_", "z0_ * s1_ / s0_"], ["x1_ * s1_ / s0_", "y0_", "z1_ * s1_ / s0_"]], [0, 0, 0], "clay_dark", MID, let=dict(ta=f"360 * i / {KP}", tb=f"360 * (i + 1) / {KP}", s0_=str(s0), s1_=str(s1), x0_=f"{EDGE('ta')[0]} * s0_", z0_=f"0 - {EDGE('ta')[1]} * s0_", x1_=f"{EDGE('tb')[0]} * s0_", z1_=f"0 - {EDGE('tb')[1]} * s0_", y1_=y1, y0_=y0), count=KP, joined=True) for s0, s1, y1, y0 in ((1.001, 0.86, "0.01", "-deep * 0.45"), (0.86, 0.6, "-deep * 0.45", "-deep"))],
     upright([[f"{x} * 0.62", f"{y} * 0.62"] for x, y in ring_(KP)], 0.02, [0, "-deep - 0.015", 0], "clay_dark", ALL), upright(ring_(KP, "-0.004"), 0.004, [0, "-0.07 - 0.004", 0], "water", ALL),
     stone("rock", MID, "kerbs", KERBS, 6, 3, low=-50, moss="moss"), upright(ring_(16, "stone_ * 0.55"), "stone_ * 0.3", [0, 0, 0], "rock", FAR, holes=[ring_(16, "-0.05 * stone_")]),
     flagstone(6, "ps", "ps * 0.7", "ps * 0.5", ["0.5 * a * gt * sin(ga)", "tk * 0.4 - deep", "0.5 * b * gt * cos(ga)"], STONES, NEAR, 26, dict(OVER(5), sd="40 * i + 60000", ps="0.05 + 0.08 * rand(sd + 33)"), soft=None, pick="i"),
     card_("lily_pad", "leaf_fresh", "pr * 2", "pr * 2", "npads", {}, ["qx + pr * sin(ya)", "-0.0655 + 0.0006 * (i % 4)", "qz + pr * cos(ya)"], [-90, "ya", 0], ALL, more=dict(gc="i % 3", ga="rand(gc + 81) * 80 + 130 * gc + 60", pr="min(0.15, 0.09 * min(a, b)) * (0.6 + 0.7 * rand(i + 82))", ya="360 * rand(i + 83)", qx=f"{EDGE('ga')[0]} * 0.6 + pr * 2.1 * sqrt(floor(i / 3)) * sin(i * 137.5)", qz=f"0 - {EDGE('ga')[1]} * 0.6 + pr * 2.1 * sqrt(floor(i / 3)) * cos(i * 137.5)")),
     card_("petal", "flower", "0.055", "0.1", "pads > 0 ? 3 * 14 : 0", {}, [f"{EDGE('ga')[0]} * 0.6 + 0.02 * sin(fa)", "-0.06", f"0 - {EDGE('ga')[1]} * 0.6 + 0.02 * cos(fa)"], ["q_ < 8 ? -52 : -22", "fa + 180", 0], MID, more=dict(gc="floor(i / 14)", q_="i % 14", ga="rand(gc + 81) * 80 + 130 * gc + 60", fa="q_ * 45 + (q_ < 8 ? 0 : 20)")), ball(0.016, [f"{EDGE('ga')[0]} * 0.6", "-0.03", f"0 - {EDGE('ga')[1]} * 0.6"], "flower_heart", NEAR, let=dict(ga="rand(i + 81) * 80 + 130 * i + 60"), count="pads > 0 ? 3 : 0"),
     *[rising(p, "leaf_hedge", many, dict(ga=f"{at} + {across} * (rand(i * 5 + {s}) - 0.5)", gl=f"(0.45 + 0.4 * rand(i * 5 + {s + 1})) * {long} * clamp(0.6 + 0.15 * min(w, d), 0.7, 1.3)"), [EDGE("ga", f"stone_ * ({out} + 0.4 * rand(i * 5 + {s + 2}))")[0], low, "0 - " + EDGE("ga", f"stone_ * ({out} + 0.4 * rand(i * 5 + {s + 2}))")[1]], f"4 + 14 * rand(i * 5 + {s + 3})", f"360 * rand(i * 5 + {s + 4})", f"gl * {wide}", "gl", lv) for p, many, lv, at, across, long, out, low, wide, s in (("reed", "round(rushes * 26)", ALL, "110 + 30 * rand(91)", 70, 1.5, -0.7, -0.12, 0.42, 200), ("arching", "round(rushes * 16)", ALL, "215 + 40 * rand(92)", 120, 0.6, 0.3, 0, 1.2, 400), ("turf", "round(rushes * 60)", MID, "180", 360, 0.26, 0.35, 0, 1.6, 600))]],
    dict(stone_="min(size, 0.2 * min(w, d))", a="(w / 2 - stone_ * 0.75) * 1.05", b="(d / 2 - stone_ * 0.75) * 1.05", around_="pi * (1.5 * (a + b) - sqrt(a * b))", kerbs="clamp(round(around_ / (stone_ * 0.95)), 8, 22)", gap_="around_ / kerbs", npads="round(pads * 27)"),
    cut=dict(w="2 * a", d="2 * b"), below="deep + 0.03", over="0.25 + stone_ * 0.5 + 1.1 * step(0.01, rushes)", loose=True, fixed="y", facts=[fact("volume", "Água, cerca de", "Water, about", "round(pi * a * b * deep * 0.6 * 1000 / 100) * 100", "l")], anchors=[anchor("edge", "stand", [0, 0, "d / 2 + 0.4"], 180)])

# ------------------------------------------------------------------ a waterfall: ledges of rock, sheets of water that run, a basin
TIER = dict(tj="floor(k / 3)", side="k % 3 - 1", yl="h * (0.86 - 0.62 * tj / tiers)", zl="-d / 2 + d * (0.24 + 0.42 * tj / tiers)", top_="side == 0 ? yl : yl + h * (0.10 + 0.12 * rand(k + 11)) * (1 + side * 0.3)", sx_="side == 0 ? fw * 0.62 : (w / 2 - fw * 0.44) * 0.66", sz_="side == 0 ? d * 0.19 : d * (0.24 + 0.05 * rand(k + 12))", oy="top_ * 0.42", sy_="top_ * 0.72", ox="side == 0 ? 0 : side * (w / 2 - sx_ * 0.92)", oz="side == 0 ? zl - sz_ * 0.78 : zl - sz_ * 0.45 + 0.05 * d * rand(k + 13)", yaw_="20 * (rand(k + 14) - 0.5)", sd="1000 * (k + 1)")
BASIN = dict(tk_="-8 + 196 * k / 8", sx_="min(w, d) * 0.085 * (0.9 + 0.5 * rand(k + 31))", sz_="sx_ * (0.75 + 0.3 * rand(k + 32))", sy_="sx_ * (0.65 + 0.3 * rand(k + 33))", oy="sy_ * 0.42", ox="(w / 2 - sx_ * 0.9) * cos(tk_)", oz="zp + (d / 2 - zp - sz_ * 0.9) * sin(tk_)", yaw_="tk_ + 90", sd="1000 * (k + 20)")
JET = dict(tj="floor(i / 7)", cj="i % 7", yl="h * (0.86 - 0.62 * tj / tiers)", zl="-d / 2 + d * (0.24 + 0.42 * tj / tiers)", yn="tj + 1 < tiers ? h * (0.86 - 0.62 * (tj + 1) / tiers) : wl", xa="fw * (cj / 7 - 0.5)", xb="fw * ((cj + 1) / 7 - 0.5)", zj="zl + 0.07 + 0.05 * rand(i + 41)")
STREAK = dict(tj="floor(i / (rows_ * 6))", cj="i % 6", rj="floor((i % (rows_ * 6)) / 6)", yl="h * (0.86 - 0.62 * tj / tiers)", zl="-d / 2 + d * (0.24 + 0.42 * tj / tiers)", yn="tj + 1 < tiers ? h * (0.86 - 0.62 * (tj + 1) / tiers) : wl", drop="yl - yn", sl_="drop / rows_", xs="fw * ((cj + 0.5 + 0.7 * (rand(cj + 51) - 0.5)) / 6 - 0.5)", sw_="fw * (0.03 + 0.05 * rand(cj + 52))", yt_="yl - sl_ * (rj + rand(cj + 53) * 0.9)", zs="zl + 0.128 + 0.012 * rand(cj + 54)")
BOWL = [[f"0 - (w / 2 - bs) * {cos(pi * k / 10):.4f}", f"0 - (zp + (d / 2 - zp - bs) * {sin(pi * k / 10):.4f})"] for k in range(11)]
waterfall = recipe("waterfall", "Waterfall", M + "cascata de jardim de 1 a 4 m e cachoeira de 3 a 12 m; lâmina de água de 5 a 20 mm, degraus de 60 cm a 2 m, bacia de 30 a 60 cm no pé", ["w", "h", "d"],
    [W(3.8, 1.6, 12), H(2.7, 1, 10), D(3.6, 1.8, 10, "Profundidade", "Depth"), count("tiers", "Quedas", "Falls", 2, 1, 3), ratio("flow", "Largura da água", "Width of the water", 0.5), MOSS(0.45), ratio("ferns", "Plantas", "Plants", 0.6), ROCK("rock_dark"), WATER("water_clear")],
    [stone("rock", MID, "3 * tiers", TIER, 9, 5, sharp="0.34", rough="0.06", moss="moss"), stone("rock", FAR, "3 * tiers", TIER, 5, 2, sharp="0.34", rough="0", moss="moss * 0.8"), stone("rock", MID, 9, BASIN, 6, 3, moss="moss"), stone("rock", FAR, 9, BASIN, 4, 1, rough="0"),
     upright(BOWL, "wl - 0.01", [0, 0, 0], "clay_dark", ALL), upright(BOWL, 0.006, [0, "wl - 0.004", 0], "water", ALL),
     # over the ledge, down, and the white in it
     sheet(0.004, [["xb", "yl + 0.02", "zl - d * 0.16"], ["xa", "yl + 0.02", "zl - d * 0.16"], ["xa", "yl + 0.012", "zl + 0.03"], ["xb", "yl + 0.012", "zl + 0.03"]][::-1], [0, 0, 0], "water", MID, let=JET, count="7 * tiers", joined=True), sheet(0.004, [["xa", "yl + 0.012", "zl + 0.03"], ["xb", "yl + 0.012", "zl + 0.03"], ["xb", "yl - 0.06", "zj + 0.02"], ["xa", "yl - 0.06", "zj + 0.02"]][::-1], [0, 0, 0], "water_fall", MID, let=JET, count="7 * tiers", joined=True), sheet(0.006, [["xa", "yn - 0.02", "zj + 0.05"], ["xb", "yn - 0.02", "zj + 0.05"], ["xb", "yl - 0.06", "zj + 0.02"], ["xa", "yl - 0.06", "zj + 0.02"]], [0, 0, 0], "water_fall", MID, let=JET, count="7 * tiers"),
     box("fw", "yl - yn", 0.05, [0, "yn", "zl + 0.1"], "water_white", FAR, let={**JET, "tj": "i"}, count="tiers"),
     sheet(0.004, [["xs - sw_ / 2", "yt_ - sl_ * 0.62", "zs + 0.02"], ["xs + sw_ / 2", "yt_ - sl_ * 0.62", "zs + 0.02"], ["xs + sw_ * 0.15", "yt_", "zs + 0.012"], ["xs - sw_ * 0.15", "yt_", "zs + 0.012"]], [0, 0, 0], "water_white", MID, let=STREAK, count="tiers * rows_ * 6", moves="flow"),
     *[ball("fr", ["xf", "yn + fr * 0.1", "zl + 0.17 + 0.16 * rand(i + 63)"], "water_foam", lv, let=dict(tj=f"floor(i / {each})", yn=JET["yn"], zl=JET["zl"], xf=f"fw * 1.08 * ((i % {each} + 0.5 + 0.6 * (rand(i + 61) - 0.5)) / {each} - 0.5)", fr="(0.03 + 0.05 * rand(i + 62)) * clamp(fw, 0.6, 2)"), count=f"{each} * tiers") for lv, each in ((NEAR, 9), ([1, 1], 5))],
     flagstone(9, "rr", "rr * 0.72", 0.003, ["fw * 0.3 * (rand(i + 71) - 0.5)", "wl + 0.0025 + 0.003 * (i % 3)", "zl + 0.3 + 0.22 * i"], "water_foam", MID, 5, dict(sd="i * 60 + 90", tj="tiers - 1", zl=JET["zl"], rr="fw * (0.42 - 0.06 * i)"), uneven=0.7, soft=None, tilt="0"),
     *[rising(p, "leaf_fresh", many, dict(kk="floor(rand(i * 5 + 81) * (3 * tiers - 0.01))", tj="floor(kk / 3)", side="kk % 3 == 1 ? (i % 2 ? 1 : -1) * 0.8 : kk % 3 - 1", yl=TIER["yl"], zl=TIER["zl"], gl="(0.22 + 0.22 * rand(i * 5 + 82)) * clamp(0.6 + 0.15 * h, 0.7, 1.5)"), ["side * (w * (0.2 + 0.24 * rand(i * 5 + 83)) + fw * 0.12)", "yl * (0.75 + 0.2 * rand(i * 5 + 84))", "zl - d * 0.06 * rand(i * 5 + 85)"], "20 + 40 * rand(i * 5 + 86)", "side * 40 + 90 * (rand(i * 5 + 87) - 0.5)", f"gl * {wide}", "gl", lv) for p, many, lv, wide in (("fern_3", "round(ferns * 40)", MID, 0.5), ("arching", "round(ferns * 26)", ALL, 1.2))],
     fringe("round(ferns * 50)", {}, "w * 0.5", "d * 0.5", "0.22", MID, m="leaf_hedge", spread="0.12")],
    dict(fw="w * (0.22 + 0.26 * flow)", wl="0.09 + 0.02 * min(w, d)", bs="min(w, d) * 0.07", zp="-d / 2 + d * (0.24 + 0.42 * (tiers - 1) / tiers)", rows_="clamp(round(h / tiers / 0.45), 2, 7)"),
    moving=[dict(id="flow", name=two("Água", "Water"), kind="slide", axis=[0, -1, 0], at=[0, 0, 0], each="tiers", open="(i + 1 < tiers ? 0.62 * h / tiers : h * (0.86 - 0.62 * i / tiers) - wl) / rows_", seconds=0.35, loop=True, say=dict(pt=["Correr", "Parar"], en=["Run", "Stop"]))], over="0.3 + 0.1 * max(w, h)", loose=True, below="0.2 * h + 0.1", facts=[fact("falls", "Quedas", "Falls", "tiers"), fact("drop", "Altura da maior queda", "Highest fall", "0.62 * h / tiers + (tiers == 1 ? 0.24 * h : 0)", "m")], anchors=[anchor("basin", "water", [0, "wl", "d * 0.3"], 180)])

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
        out.append(sheet(0.02, [bed_at(j, "za"), bed_at(j, "zb"), bed_at(j + 1, "zb"), bed_at(j + 1, "za")][::-1], [0, 0, 0], ["grass", "clay_brown"] if m == "bank" else m, lv, let=dict(za=f"-d / 2 + d * i / {rows}", zb=f"-d / 2 + d * (i + 1) / {rows}"), count=rows, joined=True, pick="rand(i + 900) < 0.5 + 0.5 * grass ? 0 : 1" if m == "bank" else None))
    return out


BANKS = dict(side="k % 2 == 0 ? -1 : 1", oz="-d / 2 + d * (floor(k / 2) + 0.5 + 0.6 * (rand(k + 21) - 0.5)) / ceil(num / 2)", sx_="size * (0.4 + 0.35 * rand(k + 22))", sz_="size * (0.4 + 0.45 * rand(k + 23))", sy_="size * (0.3 + 0.3 * rand(k + 24))", mid_="rand(k + 25) < 0.22 ? 0.25 : 1.05 + 0.3 * rand(k + 26)", ox=f"{MEANDER('oz')} + side * {WET('oz', 1)} * mid_", oy="0 - deep * (mid_ < 0.5 ? 0.72 : 0.42) + sy_ * 0.3", yaw_="360 * rand(k + 27)", sd="1000 * (k + 1)")
WATER_AT = lambda s, z: [f"{MEANDER(z)} + {s} * {WET(z, max(0, s))} * 1.12", "wl", z]
stream_bed = recipe("stream_bed", "Stream bed", M + "riacho de 60 cm a 3 m de largura e 15 a 50 cm de água, leito de cascalho e seixo, pedras de 20 a 60 cm nas margens", ["w", 0.06, "d"],
    [W(2.8, 1.2, 8, pt="Largura com as margens", en="Width with its banks"), D(5, 2, 16), length("wet_w", "Largura da água", "Width of the water", 1.2, 0.4, 4, step=0.05), length("deep", "Profundidade do leito", "Depth of the bed", 0.4, 0.2, 1), ratio("bend", "Curvas", "Bends", 0.6), length("size", "Tamanho das pedras", "Stone size", 0.36, 0.15, 0.8), GRASS(0.6), ROCK("rock_grey"), SAND("dune_grey"), WATER("water_clear")],
    [bed(12, MID), bed(5, FAR), box("w", "deep * 1.1", 0.03, [0, "-deep * 1.1 - 0.004", "(i == 0 ? -1 : 1) * (d / 2 + 0.016)"], "clay_brown", ALL, count=2, hide="bottom"),
     *[sheet(0.004, [WATER_AT(-1, "za"), WATER_AT(-1, "zb"), WATER_AT(1, "zb"), WATER_AT(1, "za")][::-1], [0, 0, 0], "water", lv, let=dict(za=f"-d / 2 + d * i / {r}", zb=f"-d / 2 + d * (i + 1) / {r}"), count=r, joined=True) for r, lv in ((12, MID), (5, FAR))],
     stone("rock", MID, "num", BANKS, 6, 3, moss="0.3"), stone("rock", FAR, "num", BANKS, 4, 1, rough="0"),
     *[flagstone(6, "ps", "ps * 0.72", "ps * 0.5", ["px", "0 - deep * (abs(pq) > 0.8 ? 0.55 - 0.1 * (abs(pq) - 0.8) : 0.94 - 0.42 * pow(abs(pq), 1.5)) + tk * 0.3", "pz"], TONES, lv, many, dict(sd=f"40 * i + {s}", pz="d * 0.97 * ((i + rand(sd + 31)) / n - 0.5)", pq="2.5 * (rand(sd + 32) - 0.5)", px=f"{MEANDER('pz')} + pq * {WET('pz', 1)}", ps="(0.03 + 0.06 * rand(sd + 33)) * (0.7 + 0.8 * size)"), soft=soft, tilt="24", pick="floor(rand(sd + 34) * 3.99)") for lv, many, s, soft in ((MID, 36, 50000, None), (NEAR, 56, 80000, 0.4))],
     # white water behind the stones and in the narrows, carried along
     sheet(0.003, [["fx - fw_", "wl + 0.004", "fz - fl_ * 0.5"], ["fx - fw_ * 0.3", "wl + 0.004", "fz + fl_"], ["fx + fw_ * 0.5", "wl + 0.004", "fz + fl_ * 0.7"], ["fx + fw_", "wl + 0.004", "fz - fl_ * 0.2"]], [0, 0, 0], "water_foam", MID, let=dict(k="i % num", **BANKS, fz="oz + sz_ * (0.6 + 0.5 * (i >= num))", fx=f"i >= num ? {MEANDER('fz')} + wet * 0.5 * (rand(i + 61) - 0.5) : ox - side * sx_ * 0.4", fw_="0.02 + 0.05 * rand(i + 62)", fl_="0.10 + 0.24 * rand(i + 63)"), count="round(num * 1.8)", moves="flow"),
     *[rising(p, "leaf_hedge", many, dict(side="i % 2 ? 1 : -1", gz="(d - 0.2) * (rand(i * 5 + 71) - 0.5)", gx=f"{MEANDER('gz')} + side * {WET('gz', 1)} * (1.45 + 0.5 * rand(i * 5 + 72))", gl=f"(0.16 + 0.2 * rand(i * 5 + 73)) * {t}"), ["clamp(gx, 0 - w / 2, w / 2)", "0 - deep * 0.3 * clamp((w / 2 - abs(gx)) / max(0.05, w / 2 - 1.35 * wet / 2), 0, 1) - 0.02", "gz"], "6 + 24 * rand(i * 5 + 74)", "360 * rand(i * 5 + 75)", "gl * 1.3", "gl", lv) for p, many, lv, t in (("turf", "round(grass * 110)", MID, 1), ("arching", "round(grass * 34)", ALL, 1.5))]],
    dict(long_="max(3.2, d / round(d / 4.5 + 0.2))", wet="min(wet_w, w * 0.52)", wl="0 - deep * 0.36", num="clamp(2 * round(d / 0.62), 6, 20)"),
    moving=[dict(id="flow", name=two("Água", "Water"), kind="slide", axis=[0, 0, 1], at=[0, 0, 0], each=1, open=0.22, seconds=0.9, loop=True, say=dict(pt=["Correr", "Parar"], en=["Run", "Stop"]))],
    cut=dict(w="w", d="d"), below="1.12 * deep + 0.02", over=0.6, loose=True, fixed="y", anchors=[anchor("bank", "water", ["0", "wl", 0], 90)])

# ------------------------------------------------------------------ driftwood
SEG = 8
CURVE = lambda t: [f"l_ * (({t}) - 0.5)", f"(rk(TT) + h * lift * pow(({t}), 2) + 0.05 * h * sin(({t}) * 300 + 360 * rand(1)))", f"(d * 0.22 * sin(({t}) * 230 + 360 * rand(2)) - d * 0.11 * sin(360 * rand(2)))"]


def on_curve(t):
    x, y, z = CURVE(t)
    return [x, y.replace("rk(TT)", RAD(t)), z]


RAD = lambda t: f"(thick / 2 * (1.05 - 0.72 * ({t})) * (1 + 0.10 * sin(({t}) * 700)))"
BRANCH = dict(ts="0.22 + 0.62 * (i0 + 0.5 * rand(i0 + 21)) / max(1, arms)", side="i0 % 2 ? 1 : -1", bl="(0.34 + 0.3 * rand(i0 + 22)) * min(l_ * 0.55, d * 1.3)", ba="side * (28 + 36 * rand(i0 + 23))", bu="0.25 + 0.55 * rand(i0 + 24)", rb=f"{RAD('ts')} * 0.62", x0=on_curve("ts")[0], y0=on_curve("ts")[1], z0=on_curve("ts")[2])
BP = lambda q: [f"x0 + bl * {q} * cos(ba)", f"y0 + (min(h * 0.92 - y0, bl * bu) * {q}) * (1.5 - 0.5 * {q}) * (i0 % 3 == 2 ? 0 : 1)", f"z0 + bl * {q} * sin(ba) * (0.7 + 0.3 * {q}) + 0.06 * bl * sin({q} * 400 + 90 * i0)"]
driftwood = recipe("driftwood", "Driftwood", M + "galho lavado pelo mar ou pelo rio, de 80 cm a 5 m, 8 a 35 cm de grossura na base, sem casca, cinza-claro, pontas gastas", ["l", "h", "d"],
    [length("l", "Comprimento", "Length", 2.3, 0.7, 6, "x"), H(0.75, 0.25, 2.4), D(1.1, 0.4, 3, "Largura", "Width"), length("thick", "Grossura na base", "Thickness at the root", 0.2, 0.06, 0.5), count("arms", "Galhos", "Branches", 5, 0, 8), switch("roots", "Raízes", "Roots", True), ratio("lift", "Ponta erguida", "Raised end", 0.45), stuff("bark", "Madeira", "Wood", "bark_pale", "bark wood")],
    [wood(*on_curve("ta"), *on_curve("tb"), RAD("ta"), RAD("tb"), "bark", ALL, SEG, dict(ta=f"i / {SEG}", tb=f"(i + 1) / {SEG}"), lap=0.1),
     wood(*BP("qa"), *BP("qb"), "rb * (1 - 0.8 * qa)", "rb * (1 - 0.8 * qb)", "bark", ALL, "arms * 4", {"i0": "floor(i / 4)", **BRANCH, "qa": "(i % 4) / 4", "qb": "(i % 4 + 1) / 4"}, lap=0.12),
     wood(*BP("0.55"), "x0 + bl * 0.55 * cos(ba) + bl * 0.34 * cos(ba - side * 50)", f"{BP('0.55')[1]} + 0.10 * bl", "z0 + bl * 0.6 * sin(ba) + bl * 0.34 * sin(ba - side * 50)", "rb * 0.45", "rb * 0.10", "bark", MID, "arms", {"i0": "i", **BRANCH}, lap=0),
     wood("0 - l_ / 2 + 0.06", "thick * 0.5", on_curve("0")[2], "0 - l_ / 2 - thick * (0.35 + 0.7 * rand(i + 41))", "thick * 0.5 + thick * (0.95 + 0.9 * rand(i + 42)) * sin(ra_a) * (sin(ra_a) > 0 ? 1.1 : 0.42)", f"{on_curve('0')[2]} + thick * (0.95 + 0.9 * rand(i + 42)) * cos(ra_a)", "thick * 0.30", "thick * 0.05", "bark", MID, "roots ? 9 : 0", dict(ra_a="i * 40 + 24 * rand(i + 43)"), lap=0.02),
     # grain opened by the sun
     bar("0.0014 + 0.006 * thick", [[f"{x}{o}" for x, o in zip(on_curve(f"(tc + {q})"), ("", f" + {RAD(f'(tc + {q})')} * sin(ca) * 0.985", f" + {RAD(f'(tc + {q})')} * cos(ca) * 0.985"))] for q in (0, 0.06, 0.12)], [0, 0, 0], "bark_dark", NEAR, let=dict(tc="0.04 + 0.76 * rand(i + 51)", ca="15 + 150 * rand(i + 52)"), count=14)],
    dict(l_="max(0.4, l - thick * (roots ? 1.7 : 0.4))"), over="0.3 + 0.75 * thick + 0.25 * d", loose=True, below="0.05 + 0.3 * thick", anchors=[anchor("seat", "sit", ["0 - l_ * 0.2", "thick * 0.9", 0], when="thick > 0.3 && thick < 0.5")])

# ------------------------------------------------------------------ termite mound
SPIRE = ((1.0, -0.02), (0.84, 0.07), (0.7, 0.2), (0.61, 0.35), (0.53, 0.5), (0.45, 0.65), (0.35, 0.8), (0.21, 0.93), (0, 1))
SPIRES = dict(sc="k == 0 ? 1 : 0.42 + 0.3 * rand(k + 11)", sy_="k == 0 ? h : h * sc", sx_="w / 2 * (k == 0 ? 0.86 : 0.5 * (0.8 + 0.4 * rand(k + 12)))", sz_="d / 2 * (k == 0 ? 0.86 : 0.5 * (0.8 + 0.4 * rand(k + 12)))", la="k * 137.5 + 360 * rand(13)", ox="k == 0 ? 0 : (w / 2 - sx_) * sin(la)", oz="k == 0 ? 0 : (d / 2 - sz_) * cos(la)", sd="2000 * (k + 1)")
CLOD = dict(sx_="0.045 * (w + d) / 2 * (0.7 + 0.8 * rand(k + 31))", sz_="sx_ * 0.8", sy_="sx_ * 0.6", oy="sy_ * 0.4", ca="k * 137.508 + 360 * rand(33)", ox="(w / 2 + sx_ * rand(k + 34)) * sin(ca)", oz="(d / 2 + sx_ * rand(k + 34)) * cos(ca)", yaw_="360 * rand(k + 35)", sd="50000 + 1000 * k")
WALL_ = "(0.53 + 0.36 * (0.5 - hq))"
termite_mound = recipe("termite_mound", "Termite mound", M + "cupinzeiro do cerrado de 40 cm a 2,50 m de altura e 0,60 a 2 m de base, terra vermelha endurecida, sulcos de chuva, torres menores encostadas", ["w", "h", "d"],
    [W(1.15, 0.4, 3.5), H(1.25, 0.3, 4), D(1.05, 0.4, 3.5), count("spires", "Torres", "Spires", 3, 1, 4), ratio("rough", "Sulcos da chuva", "Rain furrows", 0.55), count("clods", "Torrões no chão", "Clods at its foot", 6, 0, 10), GRASS(0.6), EARTH("clay_red"), BLADE("leaf_straw")],
    [heap(SPIRE, 13, "earth", MID, SPIRES, "spires", wob="0.26", jag="(0.07 + 0.26 * rough)"), heap(((1.0, -0.02), (0.72, 0.18), (0.5, 0.58), (0, 1)), 7, "earth", FAR, SPIRES, "spires", wob="0.26", jag="0.0"), stone("earth", MID, "clods", CLOD, 5, 2),
     fringe("round(70 * grass)", {}, "w * 0.46", "d * 0.46", "clamp(0.24 * h, 0.12, 0.42)", MID, picture="arching", spread="0.2"), fringe("round(20 * grass)", {}, "w * 0.46", "d * 0.46", "clamp(0.28 * h, 0.14, 0.46)", FAR, seed=400, picture="arching", spread="0.2")],
    over="0.3 + 0.16 * max(w, d)", loose=True, below=0.06)

if __name__ == "__main__":
    save(rocks, boulder, rock_wall, pebbles, gravel, dry_leaves, sand_dune, cliff_piece, stepping_stones, pond, waterfall, stream_bed, driftwood, termite_mound)
