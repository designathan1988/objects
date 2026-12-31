"""Slabs, roofs and shells over a plan the player shapes: free slab, roof with ridges, hips and valleys, free concrete shell, grid shell, sails. Usage: python3 tools/families/free_forms.py"""
import math

from lib import *
from carving import num
from parts import sg
from period import A_, B_, D, H, M, W, on
from walls_fine import STONE
from walls_new import METAL
from roofs_free import GLASS, spun

# ------------------------------------------------------------------ a free outline: eight reaches from the middle, a smooth line through them
WAYS = [(math.copysign(min(1, abs(math.sin(math.radians(45 * k))) * 1.18), round(math.sin(math.radians(45 * k)), 6)), math.copysign(min(1, abs(math.cos(math.radians(45 * k))) * 1.18), round(math.cos(math.radians(45 * k)), 6))) for k in range(8)]
NAMES = (("frente", "front"), ("frente à direita", "front right"), ("direita", "right"), ("atrás à direita", "back right"), ("fundo", "back"), ("atrás à esquerda", "back left"), ("esquerda", "left"), ("frente à esquerda", "front left"))
REACH = lambda *q: [ratio(f"q{k}", f"Alcance: {NAMES[k][0]}", f"Reach: {NAMES[k][1]}", q[k], 0.25, 1) for k in range(8)]


def smooth(per=3, k=1.0):
    """Points (x, z) of a smooth closed line through the eight reaches, as formulas, anticlockwise seen from above (x, -z)."""
    out = []
    for n in range(8):
        for s in range(per):
            t = s / per
            wt = [(-t ** 3 + 2 * t ** 2 - t) / 2, (3 * t ** 3 - 5 * t ** 2 + 2) / 2, (-3 * t ** 3 + 4 * t ** 2 + t) / 2, (t ** 3 - t ** 2) / 2]
            x, z = ("(" + " + ".join(f"{num(k * wt[j] * WAYS[(n + j - 1) % 8][c])} * q{(n + j - 1) % 8}" for j in range(4) if abs(wt[j] * WAYS[(n + j - 1) % 8][c]) > 1e-6) + ")" or "0" for c in (0, 1))
            out.append((f"w / 2 * {x}" if x != "()" else "0", f"d / 2 * {z}" if z != "()" else "0"))
    return out[::-1]


UP = lambda pts: [[x, f"-({z})"] for x, z in pts][::-1]
line_ = smooth(3)

slab = recipe("slab_free", "Free-form slab", M + "slabs of 12 to 30 cm on round columns of 15 to 40 cm every 4 to 8 m, edges that overhang 1.50 to 4 m, a soffit thinned to 8 to 12 cm at the edge", ["w", "h", "d"],
    [W(14, 3, 50), D(10, 3, 50), H(3.1, 2.2, 8), length("t", "Espessura", "Thickness", 0.20, 0.10, 0.6, step=0.01), *REACH(0.9, 0.75, 1.0, 0.55, 0.95, 1.0, 0.7, 1.0)[:8], switch("hole", "Abertura redonda", "Round opening", True), stuff("body", "Laje", "Slab", "concrete_white_smooth", "wall concrete wood metal paint stone plaster"), stuff("posts", "Colunas", "Columns", "concrete_white_smooth", "wall concrete metal paint wood stone")],
    [upright([[x, z] for x, z in UP(line_)], "t * 0.55", [0, "h - t * 0.55", 0], "body", ALL, round="t * 0.12", holes=[[[f"hx_ + hr_ * {num(B_(a))}", f"hz_ + hr_ * {num(A_(a))}"] for a in range(0, 360, 20)]], when="hole"), upright([[x, z] for x, z in UP(line_)], "t * 0.55", [0, "h - t * 0.55", 0], "body", ALL, round="t * 0.12", when="!hole"),
     upright([[f"({x}) * 0.93", f"({z}) * 0.93"] for x, z in UP(line_)], "t * 0.5", [0, "h - t", 0], "body", ALL, round="t * 0.2", holes=[[[f"hx_ + hr_ * {num(1.12 * B_(a))}", f"hz_ + hr_ * {num(1.12 * A_(a))}"] for a in range(0, 360, 20)]], when="hole"), upright([[f"({x}) * 0.93", f"({z}) * 0.93"] for x, z in UP(line_)], "t * 0.5", [0, "h - t", 0], "body", ALL, round="t * 0.2", when="!hole"),
     # slim columns that follow the outline, a ring inside where the slab is wide
     *[cyl("rp_", "h - t + 0.01", [f"({line_[::-1][3 * k][0]}) * 0.70", 0, f"({line_[::-1][3 * k][1]}) * 0.70"], "posts", ALL) for k in range(8)], *[cyl("rp_ * 1.9", 0.02, [f"({line_[::-1][3 * k][0]}) * 0.70", 0, f"({line_[::-1][3 * k][1]}) * 0.70"], "posts", MID, round=0.004) for k in range(8)],
     tube("t * 0.06", [[f"hx_ + (hr_ + t * 0.05) * {num(B_(a))}", 0, f"-(hz_ + (hr_ + t * 0.05) * {num(A_(a))})"] for a in range(0, 361, 20)], [0, "h", 0], "body", MID, when="hole", around=6)],
    dict(rp_="clamp(max(w, d) * 0.009, 0.07, 0.25)", qm_="min(1, 1.6 * min(min(min(q0, q1), min(q2, q3)), min(min(q4, q5), min(q6, q7))))", hr_="min(w, d) * 0.11 * qm_", hx_="w * 0.06 * qm_", hz_="d * 0.05 * qm_"), mount=0, over="w * 0.05 + 0.1", loose=True, facts=[fact("reach", "Maior alcance", "Longest reach", "max(w, d) / 2", "m")])

# ------------------------------------------------------------------ a roof over any plan of wings: ridges, hips, valleys
join = lambda a, b, c, k1, k2: " + ".join(q for q in ([a] if a != "0" else []) + ([f"({b}) * {k1}"] if k1 and b != "0" else []) + ([f"({c}) * {k2}"] if k2 and c != "0" else [])) or "0"


class Wing:
    """A wing whose ridge runs from k0 to k1 (each x, z) in the direction `way`. What it meets at its ends: 'free' (a hip or a gable, as chosen), 1 or -1 (it turns left or right into
    the next wing), 'tee' (it runs into the side of another). `parted`: how far along each side, left and right, another wing runs into it."""

    def __init__(s, cond, k0, k1, way, t0="free", t1="free", parted=(None, None)):
        s.cond, s.k, s.way, s.t, s.parted, s.left = cond, (k0, k1), way, (t0, t1), parted, (way[1], -way[0])

    def at(s, end, du, v):
        """`du` metres past the end 0 or 1 along the way, `v` to its left."""
        k = s.k[end]
        return tuple(join(k[c], du, v, s.way[c], s.left[c]) for c in (0, 1))

    def parts(s):
        out = []
        frees = [e for e in (0, 1) if s.t[e] == "free"]
        for ends in ((0, 1) if frees else (None,)):  # hipped, gabled; or neither where no end is free
            c = f"({s.cond}) && ends == {ends}" if frees else s.cond
            back = "we_" if ends == 0 else "0"
            inward = lambda e: {0: back, 1: f"-({back})" if back != "0" else "0"}[e] if s.t[e] == "free" else "0"
            r0, r1 = s.at(0, inward(0), "0"), s.at(1, inward(1), "0")
            for side in (1, -1):
                def eave(e):
                    t = s.t[e]
                    if t == "free":
                        return "0"
                    if t == "tee":
                        return "we_" if e == 0 else "-we_"
                    k = side * t * (1 if e == 0 else -1)
                    return "we_" if k > 0 else "-we_"
                v = "we_" if side > 0 else "-we_"
                a, b = s.at(0, eave(0), v), s.at(1, eave(1), v)
                p = s.parted[0 if side > 0 else 1]
                runs = [(a, b, r1, r0)] if p is None else [(a, s.at(0, f"{p} - we_", v), s.at(0, p, "0"), r0), (s.at(0, f"{p} + we_", v), b, r1, s.at(0, p, "0"))]
                for a_, b_, c_, d_ in runs:
                    out += [plane(c, *((a_, b_, c_, d_) if side < 0 else (b_, a_, d_, c_))), *eaves(c, a_, b_)]
                for e in (0, 1):  # a hip outside, a valley inside, where it turns; two valleys where it runs into another
                    if s.t[e] == "tee" or (s.t[e] in (1, -1) and e == 1):
                        inner = s.t[e] == "tee" or side * s.t[e] > 0
                        out.append(cap(c, s.at(e, eave(e), v), s.at(e, "0", "0"), valley=inner))
            out.append(cap(c, r0, r1, level=True))
            for e in frees:
                w = 1 if e == 1 else -1
                l, r = s.at(e, "0", "we_"), s.at(e, "0", "-we_")
                if ends == 0:
                    t = s.at(e, inward(e), "0"); t2 = s.at(e, inward(e), "0.003" if w > 0 else "-0.003")
                    out += [plane(c, *((r, l, t2, t) if w > 0 else (l, r, t2, t))), *eaves(c, l, r), cap(c, l, t), cap(c, r, t)]
                else:
                    g = s.at(e, f"{-w} * (eave + 0.12)", "0")
                    dx, dz = s.way[0] * w, s.way[1] * w
                    out.append(prism(0.20, [["-wg_", 0], ["wg_", 0], ["wg_", 0.02], ["0", "wg_ * tan(pitch)"], ["-wg_", 0.02]], [g[0], "ye_ - 0.04 + eave * tan(pitch)", g[1]], "oitao", ALL, turn=[0, {(1, 0): 90, (-1, 0): -90, (0, 1): 0, (0, -1): 180}[(dx, dz)], 0], when=c))
                    top = s.at(e, "0", "0")
                    out += [bar(0.055, [[q[0], "ye_ - 0.06", q[1]], [top[0], "yr_ - 0.06", top[1]]], [0, 0, 0], "wood", ALL, when=c) for q in (l, r)] + [cap(c, q, top) for q in (l, r)]
        return out


def plane(cond, a, b, c, d):
    """One plane of tiles: eave from a to b, ridge from c back to d, seen from outside a is on the left. The tiles are laid in metres along the eave and up the slope, so none is drawn askew."""
    axis = 0 if a[1] == b[1] else 1
    u = lambda p: p[axis]
    return shell(2, [[a[0], "ye_", a[1]], [b[0], "ye_", b[1]], [d[0], "yr_", d[1]], [c[0], "yr_", c[1]]], 0.10, [0, 0, 0], "tile", ALL, when=cond, steps=1, flat=True, points=[[u(a), 0], [u(b), 0], [u(d), "we_ / cos(pitch)"], [u(c), "we_ / cos(pitch)"]])


eaves = lambda cond, a, b: [bar(0.05, [[a[0], "ye_ - 0.07", a[1]], [b[0], "ye_ - 0.07", b[1]]], [0, 0, 0], "wood", ALL, when=cond), tube(0.06, [[a[0], "ye_ - 0.01", a[1]], [b[0], "ye_ - 0.01", b[1]]], [0, 0, 0], "gutter", MID, around=8, when=f"({cond}) && gutters")]


def cap(cond, p, q, level=False, valley=False):
    """A row of half-round tiles along a ridge or up a hip, a strip of sheet metal down a valley."""
    y0 = "yr_ + 0.04" if level else "ye_ + 0.04"
    if valley:
        return tube(0.012, [[p[0], "ye_ + 0.018", p[1]], [q[0], "yr_ + 0.018", q[1]]], [0, 0, 0], "tin_old", MID, section="flat", thick=0.34, when=cond)
    return tube(0.085, [[p[0], y0, p[1]], [q[0], "yr_ + 0.04", q[1]]], [0, 0, 0], "tile", MID, around=8, when=cond)


W_, D_, rw, rd = "w / 2", "d / 2", "(w / 2 - we_)", "(d / 2 - we_)"
neg = lambda q: f"-{q}" if q.startswith("(") else f"-({q})"
back_, right_, front_, left_ = (0, -1), (1, 0), (0, 1), (-1, 0)
wings = [Wing("plan == 0", (neg(W_), "0"), (W_, "0"), right_),
         Wing("plan == 1", (neg(rw), D_), (neg(rw), neg(rd)), back_, "free", -1), Wing("plan == 1", (neg(rw), neg(rd)), (W_, neg(rd)), right_, -1, "free"),
         Wing("plan == 2", (neg(W_), neg(rd)), (W_, neg(rd)), right_, parted=(None, "w / 2")), Wing("plan == 2", ("0", neg(rd)), ("0", D_), front_, "tee", "free"),
         Wing("plan == 3", (neg(rw), D_), (neg(rw), neg(rd)), back_, "free", -1), Wing("plan == 3", (neg(rw), neg(rd)), (rw, neg(rd)), right_, -1, -1), Wing("plan == 3", (rw, neg(rd)), (rw, D_), front_, -1, "free"),
         Wing("plan == 4", (neg(W_), "0"), (W_, "0"), right_, parted=("w / 2", "w / 2")), Wing("plan == 4", ("0", "0"), ("0", D_), front_, "tee", "free"), Wing("plan == 4", ("0", "0"), ("0", neg(D_)), back_, "tee", "free"),
         Wing("plan == 5", (neg(rw), rd), (neg(rw), neg(rd)), back_, -1, -1), Wing("plan == 5", (neg(rw), neg(rd)), (rw, neg(rd)), right_, -1, -1), Wing("plan == 5", (rw, neg(rd)), (rw, rd), front_, -1, -1), Wing("plan == 5", (rw, rd), (neg(rw), rd), left_, -1, -1)]
rfree = recipe("roof_free", "Roof over any plan", M + "wings of 5 to 12 m, pitches of 25 to 45 degrees in tile and 35 to 55 in slate, eaves of 30 to 80 cm, ridges and hips of half-round tiles 18 to 22 cm wide, valleys of lead or zinc 30 to 40 cm wide", ["w", "yr_ + 0.12", "plan == 0 ? 2 * we_ : d"],
    [W(14, 5, 60), D(11, 5, 60), choice("plan", "Planta", "Plan", "ell", ("bar", "Retângulo", "Rectangle"), ("ell", "L", "L"), ("tee", "T", "T"), ("you", "U", "U"), ("cross", "Cruz", "Cross"), ("court", "Em volta de um pátio", "Round a courtyard")), length("wing_w", "Largura das alas com beiral", "Width of the wings with the eaves", 5, 2.5, 14, step=0.1), number("pitch", "Inclinação", "Pitch", "angle", "deg", 32, 15, 60, 1), choice("ends", "Pontas", "Ends", "hip", ("hip", "Em água", "Hipped"), ("gable", "Oitão", "Gabled"), when="plan != 5"), length("eave", "Beiral", "Eaves", 0.5, 0.05, 1.5, step=0.05), switch("gutters", "Calhas", "Gutters", True), stuff("tile", "Telhas", "Tiles", "roof_clay", "roofing clay metal stone"), stuff("oitao", "Oitão", "Gable wall", "wall_render", "wall masonry wood stone plaster paint", "ends == 1 && plan != 5"), stuff("wood", "Beiral de madeira", "Eave boards", "painted_white", "wood paint"), METAL("galvanised", "Calhas", "Gutters", "gutter", "gutters")],
    [p for w_ in wings for p in w_.parts()],
    dict(we_="min(wing_w / 2, (plan == 0 ? 0.5 : plan == 5 || plan == 3 ? 0.24 : plan == 4 || plan == 2 ? 0.30 : 0.35) * min(w, d))", wg_="max(0.3, we_ - eave)", ye_="0.14", yr_="0.14 + tan(pitch) * we_"), mount=0, fixed="y", over=0.25, loose=True, facts=[fact("ridge", "Altura da cumeeira", "Height of the ridge", "yr_", "m")])

# ------------------------------------------------------------------ a free shell of concrete on feet
def dish(rows, cols, k=1.0, lift="0", low=0.0):
    """The shell as a net: rows from the middle outwards, columns round it; it comes down to the ground on its feet and lifts between them."""
    out = []
    for r in range(rows + 1):
        t = low + (1 - low) * r / rows
        for c in range(cols + 1):
            a = 360 * c / cols
            arch_ = f"pow(abs(sin(({num(a)} - 90) * feet / 2)), 1.4)"
            rad = f"{num(t * k)} * (1 + lean * {num(0.35 * t * B_(a))}) * (1 - pinch * {num(t ** 3)} * (1 - {arch_}) * 0.0 + flare_ * {num(t ** 4)} * {arch_})"
            out.append([f"w / 2.3 * {rad} * {num(A_(a))}", f"hs_ * {num((1 - t * t) ** 0.72 if t < 1 else 0)} + rise_ * {num(t ** 5)} * {arch_} + {lift}", f"d / 2.3 * {rad} * {num(B_(a))}"])
    return out


shell_ = recipe("shell_free", "Free concrete shell", M + "shells of 15 to 60 m and 8 to 20 cm thick on three to eight feet, edges that rise 3 to 9 m between them, glass hung in the openings with posts every 1.50 to 2.50 m", ["w", "h", "d"],
    [W(22, 6, 70), D(20, 6, 70), H(8, 3, 26), count("feet", "Apoios", "Feet", 4, 3, 8), ratio("edge", "Altura das aberturas", "Height of the openings", 0.55, 0.15, 0.95), ratio("flare_", "Aba nas aberturas", "Flare over the openings", 0.18, 0, 0.3), ratio("lean", "Assimetria", "Lopsidedness", 0.25, 0, 0.8), switch("joints", "Juntas dos painéis", "Joints of the panels", True), switch("glazed", "Vidro nas aberturas", "Glass in the openings", True), stuff("skin_", "Casca", "Shell", "concrete_white_smooth", "wall concrete metal paint plaster stone"), GLASS("glass_tint", "glazed"), METAL("alu_white", "Montantes", "Posts", "frame", "glazed")],
    [shell(49, [q for q in dish(7, 48)][::1], 0.16, [0, 0, 0], "skin_", ALL, steps=2),
     *[tube(0.022, [q for n_, q in enumerate(dish(8, 24, lift="0.045")) if n_ % 25 == c], [0, 0, 0], "steel_gap", NEAR, around=4, when="joints") for c in range(24)], *[tube(0.022, dish(8, 48, lift="0.045")[r * 49: r * 49 + 49], [0, 0, 0], "steel_gap", NEAR, around=4, when="joints") for r in (2, 4, 6)],
     tube(0.10, dish(1, 48)[49:], [0, 0, 0], "skin_", MID, around=6),
     # glass from the edge of the shell down to the ground, a little within
     on("glazed", [shell(49, [[x, y_, z] for y_, row in (("0", dish(1, 48, 0.90)[49:]), ("top", dish(1, 48, 0.90, "-0.12", 0.90)[: 49])) for x, y, z in row for y_ in ([y] if y_ == "top" else ["0"])], 0.012, [0, 0, 0], "glass", ALL, steps=1), *[bar(0.035, [[x0, 0, z0], [x1, f"max(0.05, {y1})", z1]], [0, 0, 0], "frame", MID) for (x0, _, z0), (x1, y1, z1) in zip(dish(1, 48, 0.90)[49:97], dish(1, 48, 0.90, "-0.14", 0.90)[:48])], tube(0.04, [[x, "0.04", z] for x, _, z in dish(1, 48, 0.90)[49:]], [0, 0, 0], "frame", MID, around=5)])],
    dict(hs_="h - 0.02", rise_="h * edge * 0.8", pinch="0"), mount=0, over="max(w, d) * 0.2 + 0.3", loose=True, facts=[fact("floor", "Área coberta", "Covered floor", "pi * w * d / 5.3", "m2")])

if __name__ == "__main__":
    save(slab, rfree, shell_)
