"""build.roofs of other lands. Each was drawn from photographs (tools/photos.py). Usage: python3 tools/make.py roofs_world.py
y = 0 is the top of the walls; `w` and `d` are measured over the walls, the eaves come on top."""
import math
import re

from lib import *
from limits import held

M = "Usual sizes: "
W = lambda d=6, lo=2.5, hi=30, pt="Largura (sem o beiral)", en="Width (without eaves)": length("w", pt, en, d, lo, hi, "x")
D = lambda d=4.5, lo=2.5, hi=24, pt="Profundidade (sem o beiral)", en="Depth (without eaves)": length("d", pt, en, d, lo, hi, "z")
H = lambda d, lo, hi, pt="Altura do telhado", en="Roof height": length("h", pt, en, d, lo, hi, "y")
EAVE = lambda d=0.8, lo=0.3, hi=1.8: length("eave", "Beiral", "Eaves", d, lo, hi, step=0.05)
TILES = lambda d, pt="Telhas", en="Tiles", kinds="roofing asia sheet metal": stuff("tile", pt, en, d, kinds)
WOOD = lambda d="oak_smoked", pt="Madeiramento", en="Timber", id="wood", when=None: stuff(id, pt, en, d, "wood paint", when)
WALL = lambda d="wall_white", pt="Parede do oitão", en="Gable wall", id="body", when=None: stuff(id, pt, en, d, "wall wood masonry stone plaster", when)
METAL = lambda d="brass", pt="Remate", en="Finial", id="metal", when=None: stuff(id, pt, en, d, "metal paint asia", when)
sg = ends = "(i == 0 ? -1 : 1)"
sweep = lambda points, path, m, lv=NEAR, at=(0, 0, 0), **k: part("tube", m, lv, at, points=points, path=path, **k)
rect = lambda a, b, x=0, y=0: [[f"{x} - ({a}) / 2", f"{y} - ({b}) / 2"], [f"{x} + ({a}) / 2", f"{y} - ({b}) / 2"], [f"{x} + ({a}) / 2", f"{y} + ({b}) / 2"], [f"{x} - ({a}) / 2", f"{y} + ({b}) / 2"]]
when_ = lambda c, parts: [{**p, "when": f"({p['when']}) && ({c})" if "when" in p else c} for p in flat_list([parts])]


def circle(r, k, x=0, y=0, start=0):
    return [[f"{x} + ({r}) * {math.cos(math.radians(start + 360 * j / k)):.4f}", f"{y} + ({r}) * {math.sin(math.radians(start + 360 * j / k)):.4f}"] for j in range(k)]


def lbox(w, h, d, x, y, z, yaw, m, lv=NEAR, **k):
    """aa box told in the axes of one side of the roof: x along its eaves, z outwards."""
    return box(w, h, d, [f"({x}) * cos({yaw}) + ({z}) * sin({yaw})", y, f"({z}) * cos({yaw}) - ({x}) * sin({yaw})"], m, lv, turn=[0, yaw, 0], **k)


# ------------------------------------------------------------------ curved eaves
# One side of the roof is told in its own axes: `t` metres in from the eaves, `x` along them, `a` metres from the nearer corner. Its height is
# surf(t, a): a hollow slope, and what the corners rise. Because it looks only at t and a, two sides meet along their hip by themselves.
# The side is then turned by `yaw`: every part below is drawn at the front and led round, so its own z points outwards.
surf = lambda t, a: f"(ye + rise * ((1 - hol) * ({t}) / tt + hol * pow(max(0, {t}) / tt, 2)) + up * pow(max(0, 1 - ({a}) / zz), 2.3))"
lift_at = lambda a: f"(up * pow(max(0, 1 - ({a}) / zz), 2.3))"
SPREAD = [-1, -0.88, -0.72, -0.5, 0, 0.5, 0.72, 0.88, 1]
CORNERS = dict(sx="i % 2 == 0 ? -1 : 1", sz="i % 4 < 2 ? -1 : 1")
SIDED = {"P": "sd < 2 ? aa : bb", "Q": "sd < 2 ? bb : aa", "yaw": "sd < 2 ? sd * 180 : sd * 180 - 270"}
four = "(g > 0.05 ? 4 : 2)"


def sides_of(na, nb, tier_=None):
    """Which side copy i is on (`sd`: front, back, right, left) and its place there (`k` of `nk`), with `na` pieces on the long sides and `nb` on the short ones.
    `P`: half the eaves, `Q`: from the middle out to the eaves. `tier_`: the names of a tier, for a roof that has several."""
    one = {"i_": "i"} if tier_ is None else {"i_": f"i % (2 * {na} + 2 * {nb})", **tier_(f"floor(i / (2 * {na} + 2 * {nb}))")}
    return {**one, "sd": f"i_ < 2 * {na} ? floor(i_ / max(1, {na})) : 2 + floor((i_ - 2 * {na}) / max(1, {nb}))", "k": f"sd < 2 ? i_ % max(1, {na}) : (i_ - 2 * {na}) % max(1, {nb})", **SIDED, "nk": f"sd < 2 ? {na} : {nb}"}


def corner_of(per, tier_=None):
    """`per` pieces at each end of each side: `sx` says which end, `k` counts from the corner inwards."""
    one = {"i_": "i"} if tier_ is None else {"i_": f"i % (8 * {per})", **tier_(f"floor(i / (8 * {per}))")}
    return {**one, "sd": f"floor(i_ / (2 * {per}))", "sx": f"floor(i_ / {per}) % 2 == 0 ? -1 : 1", "k": f"i_ % {per}", **SIDED}


BUNDLE = 4  # rows of tiles, or rafters, drawn as one piece where the roof is plain
ARC = [(math.cos(math.radians(a)), math.sin(math.radians(a))) for a in (0, 38, 72, 108, 142, 180)]
DISC = [(math.cos(math.radians(a)), math.sin(math.radians(a))) for a in range(-202, 23, 28)]  # from its left foot, over the bottom, to its right one


def spread_(pitch, tier_, na, nb, half="(P - g)"):
    """The names of a bundle: `b0`..: where one row ends and the next begins; `w0`..: how much the eaves rise there above the bundle's middle."""
    let = {**sides_of(na, nb, tier_), "xc": f"{half} * (2 * (k + 0.5) / nk - 1)", "ps": f"2 * {half} / nk / {BUNDLE}", "ac": "P - abs(xc)"}
    for q in range(BUNDLE + 1):
        let[f"b{q}"] = f"ps * {q - BUNDLE / 2}"  # from the bundle's own middle, `xc`
        let[f"w{q}"] = f"{lift_at(f'P - abs(xc + b{q})')} - {lift_at('ac')}"
    return let


FEW = [(math.cos(math.radians(a)), math.sin(math.radians(a))) for a in (0, 45, 90, 135, 180)]


# an outline swept up a slope stands square to it: what is meant upright is shortened by the slope's cosine, or neighbours would not meet
LEAN = "run_ / sqrt(run_ * run_ + pow(" + surf("run_", "ac") + " - " + surf("0", "ac") + ", 2))"


def tiles(tier_=None, tiers="1", names=("pa", "pb", "ng"), segs=4, pair=1, arc=None, r=0.066, lv=NEAR, when=None, hips=True, plain=True):
    """Round tiles on their flat ones: pieces of four rows in the plain middle of each side, pieces of `pair` rows near the hips, each cut where its middle meets the hip.
    All start at the same line, so that the courses run through. In front of each stands the row of round ends, with the lip of the flat tiles between them."""
    na_, nb_, nq_ = names
    hip_ = "g > 0.05"
    arc = ((1, 0), (0, 1), (-1, 0)) if lv is not NEAR else arc or ARC
    big = 1.12 * r
    ring = [(big * math.cos(math.radians(a)), big * math.sin(math.radians(a))) for a in range(0, 360, 24)]
    low, high = sorted([q for q in ring if q[1] < -0.03]), sorted([q for q in ring if q[1] >= -0.03], reverse=True)

    def outlines(m):
        half = f"ps * {m / 2}"
        c = [f"ps * {q - (m - 1) / 2}" for q in range(m)]
        edge = lambda q: "wa" if q == 0 else "wb" if q == m else f"(w{q - 1} + w{q}) / 2"  # noqa: E731
        line = [[f"-({half}) - 0.025", "wa * lean - 0.07"], [f"{half} + 0.025", "wb * lean - 0.07"], [half, "wb * lean - 0.02"]]  # its foot reaches under its neighbours
        ends_ = []
        for q in range(m - 1, -1, -1):
            line += [[f"{c[q]} + {r * x:.4f}", f"w{q} * lean + {r * y - 0.02:.4f}"] for x, y in arc]
        for q in range(m):
            ends_ += [[f"{c[q]} - ps * 0.5" + (" + 0.0004" if q == 0 else ""), edge(q) + " - 0.09"], [f"{c[q]} - ps * 0.34", f"w{q} * 0.32 + {edge(q)} * 0.68 - 0.088"]] + [[f"{c[q]} + {x:.4f}", f"w{q} + {y:.4f}"] for x, y in low] + [[f"{c[q]} + ps * 0.34", f"w{q} * 0.32 + {edge(q + 1)} * 0.68 - 0.088"]]
        ends_ += [[f"{half} - 0.0004", "wb - 0.09"], [f"{half} - 0.0004", "wb - 0.02"]]
        for q in range(m - 1, -1, -1):
            ends_ += [[f"{c[q]} + {x:.4f}", f"w{q} + {y:.4f}"] for x, y in high] + ([[f"{c[q]} - ps * 0.5", edge(q) + " - 0.02"]] if q else [])
        return line + [[f"-({half})", "wa * lean - 0.02"]], ends_ + [[f"-({half}) + 0.0004", "wa - 0.02"]]

    def heights(m):
        rise_at = lambda off: f"{lift_at(f'P - abs(xc + ps * {off})')} - {lift_at('ac')}"  # noqa: E731
        return {**{f"w{q}": rise_at(q - (m - 1) / 2) for q in range(m)}, "wa": rise_at(-m / 2), "wb": rise_at(m / 2), "at_": surf("0", "ac")}
    middle = {**sides_of(na_, nb_, tier_), "xc": "(P - hz) * (2 * (k + 0.5) / nk - 1)", "ps": f"2 * (P - hz) / nk / {BUNDLE}", "ac": "P - abs(xc)", **heights(BUNDLE), "run_": "sd < 2 ? tt : g", "lean": LEAN}
    near_hip = {**corner_of(nq_, tier_), "ac": f"0.16 + (hz - 0.16) * (k + 0.5) / {nq_}", "ps": f"(hz - 0.16) / {nq_} / {pair}", "xc": "sx * (P - ac)", **heights(pair), "run_": "form == 2 ? tt : max(ac * 0.5, ac - 0.02)", "lean": LEAN}
    out = []
    for m, let, n in ([(BUNDLE, middle, f"({tiers}) * (2 * {na_} + ({hip_} ? 2 * {nb_} : 0))")] if plain else []) + ([(pair, near_hip, f"({tiers}) * ({hip_} ? 8 : 4) * {nq_}")] if hips else []):
        line, ends_ = outlines(m)
        out.append(sweep(line, [[0, surf(f"run_ * {j / segs:.4f}" if j else "-0.03", "ac"), f"Q - run_ * {j / segs:.4f}" if j else "Q + 0.03"] for j in range(segs + 1)], "tile", lv, ["xc * cos(yaw)", 0, "-xc * sin(yaw)"], let=let, count=n, turn=[0, "yaw", 0], when=when, fit=True))
        if lv is NEAR:
            out.append(prism(0.024, ends_, ["xc * cos(yaw) + (Q + 0.042) * sin(yaw)", "at_ - 0.014", "(Q + 0.042) * cos(yaw) - xc * sin(yaw)"], "disc", NEAR, let=let, count=n, turn=[0, "yaw", 0], when=when))
    return out


def shell_(m, drop, lv, cols, bands, count, tier_=None, thick=0.03, from_="0", **k):
    """The bed the single rows lie on, in facets that follow every curve; or, lower, the boards under it all."""
    per = cols * bands
    one = {"i_": "i"} if tier_ is None else {"i_": f"i % {4 * per}", **tier_(f"floor(i / {4 * per})")}
    fr = lambda c: f"(abs({c}) < 0.001 ? 0 : ({c}) * (1.3 - 0.3 * abs({c})))"
    whole = lambda j: f"{from_} + (run - {from_}) * ({j}) / {bands}"
    cut_t = whole if bands < 2 else lambda j: f"cut_ ? ({j} < h_ + 0.5 ? {from_} + (g - {from_}) * ({j}) / h_ : g + (tt - g) * ({j} - h_) / ({bands} - h_)) : {whole(j)}"
    let = {**one, "sd": f"floor(i_ / {per})", "c": f"i_ % {cols}", "j": f"floor(i_ / {cols}) % {bands}", **SIDED, "run": "sd < 2 ? tt : g", "cut_": "sd < 2 && g > 0.05 && g < tt - 0.05 ? 1 : 0", "h_": f"max(1, floor({bands} / 2))", "t1": cut_t("j"), "t2": cut_t("(j + 1)"),
           "p1": "P - min(t1, g)", "p2": "P - min(t2, g)", "f1": fr(f"(c / {cols} * 2 - 1)"), "f2": fr(f"((c + 1) / {cols} * 2 - 1)")}
    q = lambda f, p, t: [f"{f} * {p}", surf(t, f"P - abs({f} * {p})") + f" - {drop}", f"Q - {t}"]
    return sheet(thick, [q("f1", "p1", "t1"), q("f1", "p2", "t2"), q("f2", "p2", "t2"), q("f2", "p1", "t1")], [0, 0, 0], m, lv, let=let, count=count, turn=[0, "yaw", 0], **k)


def far_side(m, drop, count, tier_=None, cols=6, bands=4, thick=0.1, lv=FAR, **k):
    """One whole side of the roof in one smooth surface, for the far level. (A `sheet` is drawn from both sides there and would lie in its own shadow.)"""
    one = {"i_": "i"} if tier_ is None else {"i_": "i % 4", **tier_("floor(i / 4)")}
    let = {**one, "sd": "i_", **SIDED, "run": "sd < 2 ? tt : g", "cut_": "sd < 2 && g > 0.05 && g < tt - 0.05 ? 1 : 0"}
    for j in range(bands + 1):
        u, half = j / bands, max(1, bands // 2)
        broken = f"cut_ ? ({f'g * {j / half:.4f}' if j <= half else f'g + (tt - g) * {(j - half) / max(1, bands - half):.4f}'}) : " if bands > 1 else ""
        let |= {f"t{j}": f"{broken}run * {u:.4f}", f"p{j}": f"P - min(t{j}, g)"}
    f = [round(x * (1.3 - 0.3 * abs(x)), 4) for x in (2 * c / cols - 1 for c in range(cols + 1))]
    path = [[f"{x} * p{j}", surf(f"t{j}", f"P - abs({x}) * p{j}") + f" - {drop}", f"Q - t{j}"] for j in range(bands + 1) for x in f]
    return shell(cols + 1, path, thick, [0, 0, 0], m, lv, let=let, count=count, turn=[0, "yaw", 0], steps=1, fit=True, **k)


def far_ring(m, drop, count, tier_, thick, lv=FAR, **k):
    """All four sides of a storey's roof in one surface that goes round."""
    q = lambda t: [p for sd in range(4) for f in (-1, -0.55, 0.55) for p in [_on(sd, f, t)]] + [_on(0, -1, t)]  # noqa: E731

    def _on(sd, f, t):
        P_, Q_ = ("aa", "bb") if sd % 2 == 0 else ("bb", "aa")
        along, out, y = f"{f} * ({P_} - {t})", f"({Q_} - {t})", surf(t, f"{P_} - abs({f}) * ({P_} - {t})") + f" - {drop}"
        return [[along, y, out], [out, y, f"-({along})"], [f"-({along})", y, f"-{out}"], [f"-{out}", y, along]][sd]
    return shell(13, q("0") + q("tt"), thick, [0, 0, 0], m, lv, let=tier_("i"), count=count, steps=1, flat=True, **k)


def through(count, m, lv, tier_, n_, x, w_, y, h_, out="0", **k):
    """Boxes that run right through a storey, so that each shows on two sides: `n_` from front to back, `n_` from side to side."""
    let = {**tier_(f"floor(i / (2 * {n_}))"), "sd": f"floor(i / {n_}) % 2 == 0 ? 0 : 2", "k": f"i % {n_}", "hx": "sd < 1 ? hw : hd", "dz": "sd < 1 ? hd : hw", **WALL_K, "x": x}
    return box(w_, h_, f"2 * (dz + {out})", ["sd < 1 ? x : 0", y, "sd < 1 ? 0 : x"], m, lv, let=let, count=count, turn=[0, "sd < 1 ? 0 : 90", 0], **k)


def low_through(count):
    """The bracket sets of a tower as they look from farther off: one timber through the storey for two of them, that comes out under the eaves on both sides."""
    let = {**tier("floor(i / (2 * ns))"), "sd": "floor(i / ns) % 2 == 0 ? 0 : 2", "k": "i % ns", "dz": "sd < 1 ? hd : hw", "x": "(k - (ns - 1) / 2) * sp * (sd < 1 ? hw : hd)"}
    return prism("0.42 * qs", [["-dz - 0.12", 0], ["dz + 0.12", 0], ["dz + reach + 0.25 * qs", "bk * 0.6"], ["dz + reach + 0.25 * qs", "bk"], ["-(dz + reach + 0.25 * qs)", "bk"], ["-(dz + reach + 0.25 * qs)", "bk * 0.6"]], ["sd < 1 ? x : 0", "by", "sd < 1 ? 0 : x"], "wood", FROM_MID, let=let, count=count, turn=[0, "sd < 1 ? -90 : 0", 0])


edge_ring = lambda t: [p for sd in range(4) for f in (-1, -0.6, 0, 0.6) for p in [_edge(sd, f, t)]] + [_edge(0, -1, t)]  # noqa: E731


def _edge(sd, f, t):
    P_, Q_ = ("aa", "bb") if sd % 2 == 0 else ("bb", "aa")
    along, out, y = f"{f} * ({P_} - {t})", f"({Q_} - {t})", surf(t, f"{P_} - abs({f}) * ({P_} - {t})") + " - 0.105"
    return [[along, y, out], [out, y, f"-({along})"], [f"-({along})", y, f"-{out}"], [f"-{out}", y, along]][sd]


def low_sets(count, m, lv, tier_=None, na="(bx + 1)", nb="(bz + 1)", at_="-(P - e) + 2 * (P - e) * k / max(1, nk - 1)"):
    """A bracket set as it looks from farther off: narrow on the beam, broad under the eaves."""
    return box("0.84 * qs", "bk", "2 * reach + 0.12", ["x * cos(yaw) + (Q - e) * sin(yaw)", "by", "(Q - e) * cos(yaw) - x * sin(yaw)"], m, lv, let={**sides_of(na, nb, tier_), "x": at_}, count=count, turn=[0, "yaw", 0], taper=0.3, hide="top")


along_ = lambda t, drop, over_="0": [[f"{f} * (P - ({t}) + {over_})", surf(t, f"P - abs({f}) * (P - ({t}))") + f" - {drop}", f"Q - ({t})"] for f in SPREAD]


def comb(t0, t1, drop, teeth, m, tier_=None, tiers="1", lv=NEAR, thick=None, web=0.018, when=None):
    """Four rafters and the boards that lie on them, in one piece. `teeth`: the outline of one of them, hanging from the boards, (x, y) from left to right.
    They run from `t0`, near the eaves, to `t1`. `thick`: only a slice of them, at the outer end: their painted heads."""
    let = {**spread_("ps", tier_, "na", "nb", "(P - cz)"), "tm": f"(({t0}) + ({t1})) / 2", "lean": f"atan2({surf(t1, 'ac')} - {surf(t0, 'ac')}, ({t1}) - ({t0}))", "lg": f"(({t1}) - ({t0})) / cos(lean)"}
    pts = [["b0", f"w0 - {web}"]]
    for q in range(BUNDLE):
        pts += [[f"(b{q} + b{q + 1}) / 2 + ({x})", f"(w{q} + w{q + 1}) / 2 - {web} + ({y})"] for x, y in teeth]
    pts += [[f"b{BUNDLE}", f"w{BUNDLE} - {web}"]] + [[f"b{q}", f"w{q}"] for q in range(BUNDLE, -1, -1)]
    off = "0" if thick is None else f"(lg / 2 + {thick} / 2)"
    return prism("lg" if thick is None else thick, pts, [f"xc * cos(yaw) + (Q - tm + {off} * cos(lean)) * sin(yaw)", f"({surf(t0, 'ac')} + {surf(t1, 'ac')}) / 2 - {drop} - {off} * sin(lean)", f"(Q - tm + {off} * cos(lean)) * cos(yaw) - xc * sin(yaw)"], m, lv, let=let, count=f"({tiers}) * (2 * na + ({'g > 0.05' if tier_ is None else '1'} ? 2 * nb : 0))", turn=["lean", "yaw", 0], when=when)


ROUND_ = lambda r: [[f"{r * x:.5f}", f"{r * y:.5f}"] for x, y in ((-1, 0), (-1, -0.8), (-0.6, -1.5), (0, -1.68), (0.6, -1.5), (1, -0.8), (1, 0))]
SQUARE_ = lambda w, h: [[-w / 2, 0], [-w / 2, -h], [w / 2, -h], [w / 2, 0]]


def fan(t0, t1, drop, m, tier_=None, tiers="1", square=None, r=0.045, lv=NEAR, when=None):
    """Near a corner the rafters turn, one by one, towards the hip. They all lie on lines from the wall's corner to the eaves; `t0` to `t1` is the stretch drawn."""
    let = {**corner_of("nf", tier_), "ao": "cz * (k + 0.75) / (nf + 0.25)", "ti": "e + 0.1", "ai": "ti + 0.16 + (cz - ti - 0.16) * (k + 0.75) / (nf + 0.25)", "s0": f"({t0}) / ti", "s1": f"({t1}) / ti"}
    q = lambda s, t: [f"sx * (P - (ao + (ai - ao) * {s}))", surf(t, f"ao + (ai - ao) * {s}") + f" - {drop}", f"Q - ({t})"]
    path, n = [q("s0", t0), q("s1", t1)], f"{'g > 0.05' if tier_ is None else '1'} ? ({tiers}) * 8 * nf : 0"
    return sweep(rect(*square), path, m, lv, let=let, count=n, turn=[0, "yaw", 0], when=when) if square else sweep(circle(r, 6), path, m, lv, let=let, count=n, turn=[0, "yaw", 0], when=when)


def eaves_below(tier_=None, tiers="1", two="1", when=None):
    """What one sees from under the eaves: the board the tiles stop at, square flying rafters with painted heads, round rafters below them, the fan at each corner."""
    k = dict(tier_=tier_, tiers=tiers, when=when)
    edge = dict(let=sides_of("1", "1", tier_), count=f"({tiers}) * {four}", turn=[0, "yaw", 0], when=when)
    return [sweep(rect(0.05, 0.07), along_("0.05", "0.115"), "wood", MID, **edge),
            comb("0.08", "e * 0.8", 0.09, SQUARE_(0.075, 0.095), "second", **k), comb("0.08", "e * 0.8", 0.093, SQUARE_(0.068, 0.088), "tips", thick=0.012, web=0.006, **k),
            comb("e * 0.42", "e + 0.4", 0.205, ROUND_(0.05), "second", **k),
            fan("0.08", "e * 0.8", 0.158, "second", square=(0.075, 0.095), **k), fan("0.066", "0.082", 0.158, "tips", square=(0.066, 0.085), **k), fan("e * 0.42", "e + 0.1", 0.285, "second", r=0.05, **k)]


def inset(points, by):
    """The same outline, `by` further in all round (an anticlockwise one)."""
    out, n = [], len(points)
    for k in range(n):
        (ax, ay), (bx, by_), (cx, cy) = points[k - 1], points[k], points[(k + 1) % n]
        la, lb = math.hypot(bx - ax, by_ - ay), math.hypot(cx - bx, cy - by_)
        na, nb = ((by_ - ay) / la, (ax - bx) / la), ((cy - by_) / lb, (bx - cx) / lb)
        m = by / max(0.35, 1 + na[0] * nb[0] + na[1] * nb[1])
        out.append((bx - (na[0] + nb[0]) * m, by_ - (na[1] + nb[1]) * m))
    return out


mirrored = lambda right: right + [(-x, y) for x, y in reversed(right)]
BOAT = lambda wide: mirrored([(wide / 2 - 0.2, 0), (wide / 2 - 0.1, 0.018), (wide / 2 - 0.035, 0.05), (wide / 2 - 0.004, 0.1), (wide / 2, 0.13)])  # an arm: hollowed towards its ends
BLOCKS = lambda wide: [(-wide / 2 - 0.02, 0.07), *[q for c in (-wide / 2 + 0.055, 0, wide / 2 - 0.055) for q in ((c - 0.075, 0.055), (c - 0.05, 0), (c + 0.05, 0), (c + 0.075, 0.055))], (wide / 2 + 0.02, 0.07)]  # three bearing blocks under a thin board


def bracket_sets(count, tier_=None, na="(bx + 1)", nb="(bz + 1)", lv=NEAR, base="by", light=None):
    """Bracket sets as a carpenter puts them together. On the wall's beam a bearing block; in it, crossing at right angles, an arm along the wall and an arm that comes
    out; a small block on each end; on those the next arms, longer; and so on out to the purlin. Air stays between the arms. Each arm shows a light edge round its
    dark face. `jumps` is how many times they step out, `qs` their scale: one storey of arms is 0.2 high."""
    let = {**sides_of(na, nb, tier_), "x": "-(P - e) + 2 * (P - e) * k / max(1, nk - 1)", "z0": "Q - e"}
    at = lambda z, y=0: [f"x * cos(yaw) + (z0 + {z}) * sin(yaw)", f"{base} + {y} * qs", f"(z0 + {z}) * cos(yaw) - x * sin(yaw)"]
    size = lambda pts: [[x if isinstance(x, str) else f"{x:.4f} * qs", f"{y:.4f} * qs"] for x, y in pts]
    piece = lambda t, pts, z, y, m, when, turn="yaw": prism(f"{t} * qs", size(pts), at(z, y), m, lv, let=let, count=count, turn=[0, turn, 0], when=when)

    def across(wide, y, z, when=None, rim=True):
        body = [piece(0.075, inset(BOAT(wide), 0.0055), z, y, "second", when), piece(0.062, BOAT(wide), z, y, "tips", when)] if rim else [piece(0.07, BOAT(wide), z, y, "second", when)]
        return body + [piece(0.11, BLOCKS(wide), z, y + 0.131, "second", when)]

    def out(reach_, y, tip, when):
        """An arm that comes out as far as `reach_`: its end is drawn at the origin and the rest runs back into the wall. `tip`: the outline of its end."""
        far, root = 0.4, f"-({reach_}) - 0.1"  # the root, just behind the wall's face, is put in after the edge line is drawn
        pts = [(-far, 0.0), *tip, (-far, 0.13)]
        rooted = lambda line: [(root if x < -far + 0.02 else x, v) for x, v in line]
        return [piece(0.075, rooted(inset(pts, 0.0055)), reach_, y, "second", when, "yaw - 90"), piece(0.062, rooted(pts), reach_, y, "tips", when, "yaw - 90")]
    r1, r2 = "reach * 0.5", "reach"
    plain = [(-0.2, 0), (-0.1, 0.018), (-0.03, 0.05), (0.0, 0.1), (0.04, 0.13)]
    beak = [(-0.12, 0), (-0.03, 0.015), (0.08, -0.025), (0.16, -0.06), (0.185, -0.045), (0.13, 0.03), (0.07, 0.09), (0.05, 0.13)]
    head = [(0.1, 0), (0.16, 0.03), (0.15, 0.07), (0.21, 0.085), (0.19, 0.13)]
    foot = piece(0.22, mirrored([(0.075, 0), (0.115, 0.07), (0.115, 0.15)]), "0", 0, "second", None)
    one, two_ = "jumps == 1", "jumps == 2"
    if light:  # high up on a tower, or where there are very many: arms and their blocks cut in one piece, all of one wood, one step out
        whole = lambda wide: mirrored([(wide / 2 - 0.2, 0), (wide / 2 - 0.07, 0.025), (wide / 2 - 0.01, 0.085), (wide / 2 + 0.02, 0.155), (wide / 2 + 0.02, 0.2), (wide / 2 - 0.12, 0.2), (wide / 2 - 0.11, 0.125), (0.055, 0.125), (0.07, 0.2)])  # noqa: E731
        root = f"-({r2}) - 0.1"
        return [piece(0.22, mirrored([(0.075, 0), (0.115, 0.07), (0.115, 0.15)]), "0", 0, light, None), piece(0.1, whole(0.9), "0", 0.12, light, None), prism("0.1 * qs", size(whole(0.8)), [at(r2)[0], f"{base} + bk - 0.2 * qs", at(r2)[2]], light, lv, let=let, count=count, turn=[0, "yaw", 0]),
                prism("0.11 * qs", [[root, "0.1 * qs"], ["-0.2 * qs", "0.1 * qs"], ["-0.07 * qs", "0.125 * qs"], ["0.01 * qs", "0.2 * qs"], ["0.05 * qs", "bk - 0.22 * qs"], ["0.22 * qs", "bk - 0.22 * qs"], ["0.26 * qs", "bk - 0.17 * qs"], ["0.22 * qs", "bk - 0.08 * qs"], [root, "bk - 0.08 * qs"]], at(r2), light, lv, let=let, count=count, turn=[0, "yaw - 90", 0])]
    return [foot, across(0.62, 0.1, "0", None, False), across(0.92, 0.3, "0", None, False)[:1], across(0.62, 0.3, r2, one), out(r2, 0.1, plain, one), out(r2, 0.3, head, one),
            across(0.62, 0.3, r1, two_, False), across(0.92, 0.5, r1, two_, False)[:1], across(0.66, 0.5, r2, two_), out(r1, 0.1, plain, two_), out(r2, 0.3, beak, two_), out(r2, 0.5, head, two_)]


TALL = [[-0.16, -0.14], [0.16, -0.14], [0.15, 0.02], [0.11, 0.035], [0.11, 0.09], [0.135, 0.1], [0.135, 0.125], [0.1, 0.14], [0.09, 0.2], [0.055, 0.25], [0.0, 0.265]]
RIDGE = [[f"{x} * rs", f"{y} * rs"] for x, y in TALL] + [[f"{-x} * rs", f"{y} * rs"] for x, y in reversed(TALL[2:-1])]
LOW = [[-0.115, -0.2], [0.115, -0.2], [0.095, 0.03], [0.095, 0.055], [0.115, 0.065], [0.075, 0.095], [0.05, 0.15], [0, 0.168]]
HIPCAP = LOW + [[-x, y] for x, y in reversed(LOW[2:-1])]
HIPQ = [["-0.14", "-0.2 * hq"], ["0.14", "-0.2 * hq"]] + [[f"{x} * hq", f"{y} * hq"] for x, y in HIPCAP[2:]]  # its foot, of mortar, is wide enough to cover the cut ends of the tiles


def smooth(points, k=3):
    """A closed outline drawn through its points without corners (Catmull-Rom)."""
    out, n = [], len(points)
    for i in range(n):
        p0, p1, p2, p3 = (points[(i + j) % n] for j in (-1, 0, 1, 2))
        for j in range(k):
            t = j / k
            out.append(tuple(round(0.5 * (2 * p1[q] + (p2[q] - p0[q]) * t + (2 * p0[q] - 5 * p1[q] + 4 * p2[q] - p3[q]) * t * t + (3 * p1[q] - p0[q] - 3 * p2[q] + p3[q]) * t ** 3), 4) for q in (0, 1)))
    return out


# what stands on the ends of a ridge: a tail that sweeps up and curls inwards, a plate with a raised body on it. No animal's face: an old, general shape.
TAIL_S = smooth([(-0.42, -0.02), (0.1, -0.03), (0.32, 0.2), (0.3, 0.58), (0.05, 0.93), (-0.25, 0.92), (-0.31, 0.7), (-0.17, 0.72), (0.0, 0.66), (-0.08, 0.36), (-0.42, 0.22)], 2)
TAIL = smooth([(-0.42, -0.02), (-0.1, -0.03), (0.2, -0.02), (0.3, 0.14), (0.335, 0.34), (0.3, 0.58), (0.18, 0.8), (0.0, 0.94), (-0.18, 0.96), (-0.3, 0.87), (-0.33, 0.75), (-0.27, 0.67), (-0.18, 0.69), (-0.16, 0.77), (-0.07, 0.77), (0.01, 0.64), (0.0, 0.48), (-0.1, 0.35), (-0.26, 0.26), (-0.42, 0.22)], 2)
TAIL_IN = smooth([(-0.36, 0.02), (0.0, 0.0), (0.16, 0.03), (0.24, 0.2), (0.255, 0.38), (0.2, 0.6), (0.07, 0.78), (0.09, 0.6), (0.06, 0.42), (-0.03, 0.28), (-0.18, 0.18), (-0.36, 0.14)], 2)
# the carved pendant under a gable's peak: one solid board; a turnip below the boss, a wing down each edge board with a lobed lower edge
_wing = [(0.12, 0.17), (0.24, 0.07), (0.4, -0.09), (0.6, -0.27), (0.82, -0.47), (1.02, -0.66), (1.0, -0.76), (0.9, -0.74), (0.84, -0.64), (0.76, -0.7), (0.66, -0.68), (0.62, -0.55), (0.55, -0.5), (0.47, -0.57), (0.37, -0.54), (0.33, -0.4), (0.24, -0.36), (0.2, -0.46), (0.27, -0.58), (0.22, -0.72), (0.1, -0.8), (0.05, -0.94)]
PENDANT = [(0, -1.02)] + [(x, y) for x, y in reversed(_wing)] + [(0, 0.22)] + [(-x, y) for x, y in _wing]


def tails(at, yaw, scale, count, let=None, when=None, small=False):
    return [prism(f"{w} * {scale}", [[f"{x} * {scale}", f"{y} * {scale}"] for x, y in line], at, "disc", lv, turn=[0, yaw, 0], count=count, round=f"{r} * {scale}" if r else None, let=let, when=when) for w, line, lv, r in (((0.16, TAIL_S, NEAR, 0),) if small else ((0.13, TAIL, MID, 0), (0.22, TAIL_IN, NEAR, 0)))]


asian = recipe("roof_asian", "Curved-eaves roof", M + "eaves of 80 cm to 2 m, bays of 3 to 5 m, round tiles every 22 to 34 cm, slopes hollow from 25 degrees at the eaves to 45 degrees at the ridge, corners raised 20 to 90 cm, two rows of rafters of 8 to 12 cm (China, Korea, Japan, Vietnam)", ["2 * aa", "h", "2 * bb"],
    [W(3.2), D(2.4, 2.2), H(2.7, 2.6, 12), choice("form", "Forma", "Form", "hip_gable", ("hip_gable", "Quatro águas com oitão", "Hip and gable"), ("hip", "Quatro águas", "Hipped"), ("gable", "Duas águas", "Gabled")), EAVE(0.85, 0.7, 2.2), length("lift", "Quanto os cantos sobem", "How far the corners rise", 0.45, 0, 1.2, step=0.05), ratio("curve", "Curva da água", "Hollow of the slope", 0.6),
     choice("carry", "Mísulas", "Brackets", "simple", ("none", "Nenhuma", "None"), ("simple", "De um passo", "One step"), ("double", "De dois passos", "Two steps")), switch("figures", "Enfeites das cumeeiras", "Ridge ornaments", True), stuff("tile", "Telhas", "Tiles", "asia_grey", "asia roofing"), stuff("disc", "Pontas das telhas e enfeites", "Tile ends and ornaments", "asia_grey_plain", "asia_plain roofing metal"), WOOD("beam_red", "Vigas e tábuas", "Beams and boards"), WOOD("beam_green", "Caibros e braços", "Rafters and arms", "second"), stuff("tips", "Filetes, pontas e entalhe", "Edge lines, ends and carving", "edge_ochre", "paint wood metal"), WALL("beam_red", "Oitão e entre as mísulas", "Gable and between the brackets", "frieze")],
    [tiles(segs=4, hips=False), tiles(segs=2, plain=False, when="form == 0"), tiles(segs=4, plain=False, when="form > 0"), tiles(segs=3, lv=[1, 1]), shell_("tile", 0.1, NEAR, 6, 4, f"24 * {four}", when="c < 1.5 || c > 3.5 || form == 1", fit=True), shell_("tile", 0.084, [1, 1], 6, 4, f"24 * {four}", fit=True), far_side("tile", 0.06, four, None, 5, hide=["left", "right", "top"]), far_side("second", 0.2, "form == 2 ? 2 : 0", None, 6, 4, 0.02, FROM_MID, hide=["front", "left", "right", "top", "bottom"]), eaves_below(), shell_("wood", "dk", NEAR, 3, 2, f"6 * {four}", thick=0.02, from_="(e + 0.25)"),
     *[sweep(rect(*size), [[f"sx * (aa - ({t}))", surf(t, f"max(0, {t})") + f" - {drop}", f"sz * (bb - ({t}))"] for t in ts], "wood", MID, let=CORNERS, count="g > 0.05 ? 4 : 0") for size, drop, ts in (((0.15, 0.17), 0.235, ("0.02", "(e * 0.4)", "(e * 0.85)")), ((0.17, 0.2), 0.35, ("(e * 0.42)", "(e * 0.75)", "(e + 0.15)")))],
     # the wall's beam, its plate, the brackets on it, the purlin they carry, what fills the wall between them
     *[box(a, b, c, at, m, MID, count=2, round=0.008, grain=gr) for a, b, c, at, m, gr in (("2 * (aa - e) + 0.26", 0.24, 0.2, [0, 0, f"{sg} * (bb - e)"], "wood", "x"), (0.2, 0.236, "2 * (bb - e) + 0.262", [f"{sg} * (aa - e)", 0, 0], "wood", "z"), ("2 * (aa - e) + 0.32", 0.07, 0.3, [0, 0.241, f"{sg} * (bb - e)"], "second", "x"), (0.3, 0.068, "2 * (bb - e) + 0.322", [f"{sg} * (aa - e)", 0.241, 0], "second", "z"))],
     bracket_sets("jumps > 0 && many < 32.5 ? many : 0"), bracket_sets("jumps > 0 && many > 32.5 ? many : 0", light="second"), low_sets("jumps > 0 ? many : 0", "second", FROM_MID),
     sweep(circle("pole", 6, 0, 0, 30), along_("e - reach", "0.31 - pole", "reach * 0.5"), "wood", NEAR, let=sides_of("1", "1"), count=four, turn=[0, "yaw", 0]),
     prism(0.08, [["-(P - e)", 0.3], ["P - e", 0.3]] + [[f"{f} * (P - e)", surf("e", f"P - abs({f}) * (P - e)") + " - 0.27"] for f in reversed(SPREAD)], ["(Q - e - 0.09) * sin(yaw)", 0, "(Q - e - 0.09) * cos(yaw)"], "frieze", MID, let=sides_of("1", "1"), count=four, turn=[0, "yaw", 0]),
     box("w - 0.02", "ye + 0.1", "d - 0.02", [0, 0, 0], "frieze", FAR, hide="top bottom"), box("w + 0.2", 0.07, "d + 0.2", [0, 0.241, 0], "second", FAR),
     # the ridge in its courses, rising towards its ends
     sweep(RIDGE, [[f"{f} * rl", surf("tt", f"aa - abs({f}) * rl") + f" + {abs(f) ** 3:.3f} * 0.16 * rs + 0.05", 0] for f in (-1, -0.86, -0.68, -0.42, 0, 0.42, 0.68, 0.86, 1)], "tile", MID, when="rl > 0.25"), sweep(rect("0.28 * rs", "0.62 * rs", 0, "-0.02 * rs"), [[f"{f} * rl", surf("tt", f"aa - abs({f}) * rl") + f" + {abs(f) ** 3:.3f} * 0.16 * rs", 0] for f in (-1, -0.7, -0.35, 0.35, 0.7, 1)], "tile", FAR, when="rl > 0.25"),
     prism("0.12 * rs", [[f"{x} * rs", f"{y} * rs"] for x, y in ((-0.12, -0.1), (0.16, -0.1), (0.24, 0.2), (0.2, 0.46), (0.06, 0.56), (-0.08, 0.46), (0.06, 0.42), (0.1, 0.24))], ["(i == 0 ? 1 : -1) * (rl - 0.12 * rs)", surf("tt", "aa - rl") + " + 0.24 * rs", 0], "disc", FAR, turn=[0, "i * 180", 0], count="figures && rl > 0.6 ? 2 : 0"),
     prism("0.2 * rs", [["-(rl - 0.03)", surf("tt", "aa") + " - 0.3"], ["rl - 0.03", surf("tt", "aa") + " - 0.3"]] + [[f"{f} * (rl - 0.03)", surf("tt", f"aa - abs({f}) * rl") + f" + {abs(f) ** 3:.3f} * 0.16 * rs"] for f in (1, 0.86, 0.68, 0.42, 0, -0.42, -0.68, -0.86, -1)], [0, 0, 0], "disc", MID, when="rl > 0.25"),
     tails(["(i == 0 ? 1 : -1) * (rl - 0.12 * rs)", surf("tt", "aa - rl") + " + 0.2 * rs", 0], "i * 180", "(rs * 0.72)", "figures && rl > 0.6 ? 2 : 0"),
     lathe([[0, 0], ["0.3 * rs", 0], ["0.31 * rs", "0.1 * rs"], ["0.2 * rs", "0.15 * rs"], ["0.16 * rs", "0.24 * rs"], ["0.24 * rs", "0.38 * rs"], ["0.26 * rs", "0.52 * rs"], ["0.19 * rs", "0.66 * rs"], ["0.08 * rs", "0.76 * rs"], ["0.05 * rs", "0.86 * rs"], [0, "1.0 * rs"]], [0, surf("tt", "aa - rl") + " - 0.03", 0], "disc", MID, when="rl <= 0.6"),
     # the ridge that comes down the gable's edge, turns at its foot and runs out along the hip, in one piece
     sweep(HIPQ, [[f"sx * {x}", y + " + 0.075 * hq", f"sz * {z}"] for x, y, z in [("(rl - 0.1)", surf(t, "g + 0.1"), f"(bb - {t})") for t in ("(tt - 0.1)", "(g + (tt - g) * 0.66)", "(g + (tt - g) * 0.33)", "(g + 0.2)")] + [(f"(aa - {t})", surf(t, t), f"(bb - {t})") for t in ("(g * 0.95)", "(g * 0.7)", "(g * 0.46)", "(g * 0.26)", "(g * 0.1)")] + [("(aa + 0.02)", surf("0", "0"), "(bb + 0.02)")]], "tile", NEAR, let=CORNERS, count="form == 0 ? 4 : 0"),
     sweep(rect(0.24, "0.36 * hq", 0, "-0.02 * hq"), [[f"sx * {x}", y + " + 0.075 * hq", f"sz * {z}"] for x, y, z in [("(rl - 0.1)", surf(t, "g + 0.1"), f"(bb - {t})") for t in ("(tt - 0.1)", "(g + (tt - g) * 0.66)", "(g + (tt - g) * 0.33)", "(g + 0.2)")] + [(f"(aa - {t})", surf(t, t), f"(bb - {t})") for t in ("(g * 0.95)", "(g * 0.7)", "(g * 0.46)", "(g * 0.26)", "(g * 0.1)")] + [("(aa + 0.02)", surf("0", "0"), "(bb + 0.02)")]], "tile", [1, 1], let=CORNERS, count="form == 0 ? 4 : 0"),
     sweep(HIPQ, [[f"sx * (aa - {t})", surf(t, f"max(0, {t})") + " + 0.075 * hq", f"sz * (bb - {t})"] for t in ("(tt * 0.985)", "(tt * 0.85)", "(tt * 0.7)", "(tt * 0.55)", "(tt * 0.4)", "(tt * 0.28)", "(tt * 0.17)", "(tt * 0.08)", "(-0.02)")], "tile", MID, let=CORNERS, count="form == 1 ? 4 : 0"),
     sweep(HIPQ, [["sx * (rl - 0.13)", surf(t, "0.13") + " + 0.075 * hq", f"sz * (bb - {t})"] for t in ("(tt - 0.1)", "(tt * 0.8)", "(tt * 0.6)", "(tt * 0.42)", "(tt * 0.26)", "(tt * 0.12)", "(-0.02)")], "tile", MID, let=CORNERS, count="form == 2 ? 4 : 0"),
     tails(["sx * (form == 2 ? rl - 0.13 : aa - 0.16)", surf("(form == 2 ? 0.2 : 0.16)", "(form == 2 ? 0.13 : 0.16)") + " + 0.2 * hq", "sz * (bb - (form == 2 ? 0.2 : 0.16))"], "form == 2 ? -90 * sz : atan2(-sz, sx)", "0.42 * os_", "figures ? 4 : 0", CORNERS, small=True),
     tails(["sx * (rl - 0.13)", surf("(g + (tt - g) * 0.2)", "g + 0.13") + " + 0.2 * hq", "sz * (bb - (g + (tt - g) * 0.2))"], "-90 * sz", "0.44 * os_", "figures && form == 0 ? 4 : 0", CORNERS, small=True),
     sweep(rect(0.26, 0.44, 0, -0.04), [[f"sx * (aa - {t})", surf(t, f"max(0, {t})") + " + 0.06", f"sz * (bb - {t})"] for t in ("g", "(g * 0.6)", "(g * 0.25)", "(-0.02)")], "tile", FAR, let=CORNERS, count="g > 0.05 ? 4 : 0"),
     # where the lower roof meets the gable wall: a course of ridge tiles against it
     sweep(HIPQ, [["sx * (aa - g + 0.06)", surf("g", "g") + " + 0.05", "-(bb - g) + 0.1"], ["sx * (aa - g + 0.06)", surf("g", "g") + " + 0.05", "(bb - g) - 0.1"]], "tile", MID, let=CORNERS, count="form == 0 ? 2 : 0"),
     # the gable: closed with boards and battens under a sill, broad curved edge boards, one carved pendant under the peak
     prism(0.1, [["-(bb - gz)", "gy"], ["bb - gz", "gy"]] + [[f"{s}(bb - {t})", surf(t, "aa - gx") + " - 0.11"] for s, ts in (("", ("gz", "(gz + (tt - gz) * 0.2)", "(gz + (tt - gz) * 0.4)", "(gz + (tt - gz) * 0.6)", "(gz + (tt - gz) * 0.8)", "tt")), ("-", ("(gz + (tt - gz) * 0.8)", "(gz + (tt - gz) * 0.6)", "(gz + (tt - gz) * 0.4)", "(gz + (tt - gz) * 0.2)", "gz"))) for t in ts], [f"{sg} * gx", 0, 0], "frieze", ALL, turn=[0, 90, 0], grain="y", count="form == 1 ? 0 : 2"),
     box(0.03, "max(0.05, " + surf("(bb - abs(z_))", "aa - gx") + " - 0.2 - y_)", 0.045, ["(i < ngb ? -1 : 1) * (gx + 0.06)", "y_", "z_"], "wood", NEAR, let=dict(z_="(bb - gz - 0.12) * ((i % ngb + 0.5) / ngb * 2 - 1)", y_="max(gy, 0.3)"), hide="top bottom", grain="y", count="form == 1 ? 0 : 2 * ngb"),
     box(0.07, 0.13, "max(0.1, 2 * min(bb - gz, bb - gt(max(gy, 0.3) + 0.3)) - 0.5)", [f"{ends} * (gx + 0.06)", "max(gy, 0.3) + 0.12", 0], "wood", MID, count="form == 1 ? 0 : 2", grain="z"),
     sweep([[-0.03, -0.36], [0.03, -0.36], [0.045, -0.33], [0.03, -0.3], [0.03, -0.13], [0.045, -0.1], [-0.03, -0.1]], [["sx * (rl - 0.11)", surf(t, "aa - rl"), f"sz * (bb - {t})"] for t in ("(g0 + 0.06)", "(g0 + (tt - g0) * 0.2)", "(g0 + (tt - g0) * 0.4)", "(g0 + (tt - g0) * 0.6)", "(g0 + (tt - g0) * 0.8)", "tt")], "wood", MID, let={**CORNERS, "g0": "g > 0.05 ? g : 0"}, count="form == 1 ? 0 : 4"),
     *[prism(t_, [[f"{x} * gc", f"{y} * gc"] for x, y in smooth(PENDANT, k_)], [f"{sg} * (rl - 0.015 + {t_} / 2)", surf("tt", "aa - rl") + " - 0.34 * gc", 0], "tips", lv_, turn=[0, 90, 0], count="form == 1 ? 0 : 2") for t_, k_, lv_ in ((0.06, 2, NEAR), (0.06, 1, [1, 1]))],
     prism(0.06, [[f"{x} * gc", f"{y} * gc"] for x, y in ((0, -0.98), (0.2, -0.52), (0.56, -0.62), (0, 0.22), (-0.56, -0.62), (-0.2, -0.52))], [f"{sg} * (rl - 0.015 + 0.03)", surf("tt", "aa - rl") + " - 0.34 * gc", 0], "tips", FAR, turn=[0, 90, 0], count="form == 1 ? 0 : 2"),
     *[prism(t_, circle(f"{r_} * gc", 18), [f"{sg} * (rl + 0.04 + {t_} / 2)", surf("tt", "aa - rl") + " - 0.4 * gc", 0], "tips", NEAR, turn=[0, 90, 0], count="form == 1 ? 0 : 2") for r_, t_ in ((0.13, 0.04), (0.06, 0.07))],
     # what one sees from inside: the beam under the ridge, the purlins half way up, the ties and the king posts
     *[tube(0.085, [["-lb_", y, z], ["lb_", y, z]], [0, 0, 0], "wood", NEAR, let=dict(lb_="form == 0 ? gx - 0.05 : rl - 0.1"), when="rl > 0.4") for z, y in (("0", surf("tt", "aa") + " - 0.24"), ("(tt - tq)", surf("tq", "aa") + " - 0.2"), ("-(tt - tq)", surf("tq", "aa") + " - 0.2"))],
     box(0.16, 0.2, "2 * (bb - e) - 0.36", ["xk", 0.31, 0], "wood", NEAR, let=dict(xk="(aa - e) * ((i + 1) / (nt + 1) * 2 - 1)"), count="nt", grain="z"), box(0.13, surf("tt", "aa") + " - 0.8", 0.13, ["(aa - e) * ((i + 1) / (nt + 1) * 2 - 1)", 0.5, 0], "wood", NEAR, count="nt", when="abs((aa - e) * ((i + 1) / (nt + 1) * 2 - 1)) < rl", grain="y")],
    dict(e="min(eave, d * 0.32)", aa="w / 2 + e", bb="d / 2 + e", tt="bb", hol="curve * 0.6", jumps="carry", qs="clamp(min(e / 1.35, h / 3.9), 0.6, 1.7)", pole="0.045 + 0.03 * qs", bk="carry == 0 ? 0.1 : carry == 1 ? 0.5 * qs : 0.7 * qs", rs="clamp(h / 4, 0.6, 2.2)", os_="clamp(h / 4, 0.55, 2.2)", hq="clamp(h / 4.2, 0.72, 1.6)", reach="carry == 0 ? 0.0001 : min(e * 0.42, carry == 1 ? 0.42 * qs : 0.62 * qs)", fr="(1 - hol) * (e - reach) / tt + hol * pow((e - reach) / tt, 2)",
         rt="0.265 * rs + 0.05 + 0.16 * rs", rise="min((h - rt - 0.62 - 2 * pole - bk) / (1 - fr), h - rt - 0.45)", ye="h - rt - rise", by="ye + rise * fr - 0.31 - 2 * pole - bk", zz="max(e * 1.7, bb * 0.72)", up="min(lift, bb * 0.24)", g="form == 0 ? max(e + 0.3, tt * 0.5) : form == 1 ? tt : 0", rl="form == 1 ? aa - tt : aa - g",
         gx="form == 0 ? rl - 0.4 : w / 2 - 0.05", gz="form == 0 ? g : e", gy="form == 0 ? ye + rise * ((1 - hol) * g / tt + hol * pow(g / tt, 2)) - 0.05 : 0", gtop="ye + rise - 0.2", gc="clamp((gtop - max(gy, 0.3)) * 0.42, 0.25, 1)", ngb="max(4, min(16, round(2 * (bb - gz) / 0.26)))", tq="tt * 0.62", dk="0.14 + hol * rise * 0.1 + up * 0.2",
         pt="max(0.3, 2 * (aa + bb) / 100)", hz="form == 2 ? min(aa * 0.5, 6 * pt + 0.16) : g", pa="aa - hz > 0.3 ? max(1, round(2 * (aa - hz) / (4 * pt))) : 0", pb="form == 0 ? max(1, round(2 * (bb - g) / (4 * pt))) : 0", ng="form == 2 ? max(2, round((hz - 0.16) / pt)) : max(1, min(12, round(g / pt - 0.12)))",
         cz="g > 0.05 ? e + 0.55 : 0.1", rp="max(0.28, 2 * (aa + bb) / 95)", na="max(1, round(2 * (aa - cz) / (4 * rp)))", nb="max(1, round(2 * (bb - cz) / (4 * rp)))", nf="max(4, min(9, round(cz / rp)))", bx="max(1, round(w / (1.08 * max(1, qs))))", bz="max(1, round(d / (1.08 * max(1, qs))))", many="2 * (bx + 1) + (g > 0.05 ? 2 * (bz + 1) : 0)", nt="max(1, min(8, round(w / 2.6)))"),
    over=2.4, below=0.05, loose=True, facts=[fact("slope", "Inclinação média", "Mean slope", "rise / tt * 100", "%"), fact("rows", "Fileiras de telhas", "Rows of tiles", "8 * pa + 8 * pb + 8 * ng")])
# gt(y): how far in the roof has reached the height y, on the gable (the hollow slope read backwards)
asian = eval(re.sub(r"\bgt\(((?:[^()]|\([^()]*\))*)\)", r"(tt * (sqrt(max(0, (1 - hol) * (1 - hol) + 4 * max(hol, 0.001) * clamp(((\1) - ye) / rise, 0, 1))) - (1 - hol)) / (2 * max(hol, 0.001)))", repr(asian)))
held(asian, "d", "min(d, w)")


disc_ = lambda r, h, at, m, lv=NEAR, k=8, **more: prism(h, circle(r, k), [at[0], f"{at[1]} + ({h}) / 2", at[2]], m, lv, turn=[-90, 0, 0], **more)

# ------------------------------------------------------------------ tiers: the same side, told for each storey
def tier(k):
    """The names the pieces above look for, for storey number `kk`: 0 the lowest. Its roof runs up to the balcony of the next one; the last closes in a point."""
    half = lambda side, q: f"({side} / 2 * (1 - thin * ({q}) / max(tiers - 1, 1)))"
    return dict(kk=k, last="kk > tiers - 1.5 ? 1 : 0", e="ev * (1 - 0.18 * kk / tiers)", hw=half("w", "kk"), hd=half("d", "kk"), aa="hw + e", bb="hd + e", tt=f"last ? bb : e + hw - {half('w', 'kk + 1')} - bal", g="tt", hol="style == 0 && last ? 0.3 : 0", rise="last ? tt * sl1 * 1.15 : tt * sl1", ye="y00 + kk * st", zz="e * 1.75", up="lift * (1 - 0.3 * kk / tiers)",
                tprev=f"ev * (1 - 0.18 * (kk - 1) / tiers) + {half('w', 'kk - 1')} - hw - bal", fe="(1 - hol) * e / tt + hol * pow(e / tt, 2)", fr="(1 - hol) * (e - reach) / tt + hol * pow((e - reach) / tt, 2)", by="ye + rise * fr - 0.425 - bk - hol * rise * pow(e / tt, 2) * 0.3", sag_="hol * rise * pow(e / tt, 2) * 0.3")


only_last = lambda k: {**tier("tiers - 1"), "q_": k}
upto = lambda k: tier(k)
T_CORNER = lambda k="floor(i / 4)": {**tier(k), **CORNERS}
SOCKET = "0.16"
tiled, wide_ = "style < 2", "(sd < 2 ? hw : hd)"
flat_side = {**sides_of("1", "1", tier), "hx": wide_, "z0": "Q - e"}
face = lambda deep, points, y, m, lv=NEAR, out="0", let=None, **k: prism(deep, points, [f"(z0 + {out}) * sin(yaw)", y, f"(z0 + {out}) * cos(yaw)"], m, lv, let={**flat_side, **(let or {})}, turn=[0, "yaw", 0], **k)
slots = lambda half, y0, y1, k, bar_=0.36: [[[f"{half} * {2 * (j + bar_ / 2) / k - 1:.4f}", y0], [f"{half} * {2 * (j + 1 - bar_ / 2) / k - 1:.4f}", y0], [f"{half} * {2 * (j + 1 - bar_ / 2) / k - 1:.4f}", y1], [f"{half} * {2 * (j + bar_ / 2) / k - 1:.4f}", y1]] for j in range(k)]
ring_path = lambda a, b: [[f"-({a})", 0, b], [a, 0, b], [a, 0, f"-({b})"], [f"-({a})", 0, f"-({b})"], [f"-({a})", 0, b]]  # anticlockwise from above: an outline's x then points outwards
hoop = lambda r, y, thick, m, lv=NEAR, k=20, **more: tube(thick, [[f"({r}) * {math.sin(2 * math.pi * j / k):.4f}", 0, f"({r}) * {math.cos(2 * math.pi * j / k):.4f}"] for j in range(k)] + [[0, 0, r]], [0, y, 0], m, lv, **more)

# where a storey's wall stands: from the roof below up to its own rafters; the window over a sill
WALL_K = {"wb_": "kk < 0.5 ? 0 : ye - st + (tprev * sl1) - 0.06", "wt_": "ye + rise * fe - 0.16", "hh_": "max(0.1, by - wb_)", "ws_": "clamp(min(rh_ + 0.22, hh_ - 0.4), 0.03, 0.9)", "wh_": "max(0.03, hh_ - ws_ - 0.15)", "hy": "sp * (sd < 2 ? hw : hd) / 2 - 0.06"}
RAIL = [[f"(hx + bal - 0.06) * {x}", f"rh_ * {y}"] for x, y in ((-1, 0), (1, 0), (1, 1), (0.94, 1), (0.94, 0.68), (0.37, 0.68), (0.37, 1), (0.31, 1), (0.31, 0.68), (-0.31, 0.68), (-0.31, 1), (-0.37, 1), (-0.37, 0.68), (-0.94, 0.68), (-0.94, 1), (-1, 1))]
FRET = [[["(hx + bal - 0.06) * %.4f" % a, "rh_ * %.3f" % b], ["(hx + bal - 0.06) * %.4f" % c, "rh_ * %.3f" % b], ["(hx + bal - 0.06) * %.4f" % c, "rh_ * %.3f" % d], ["(hx + bal - 0.06) * %.4f" % a, "rh_ * %.3f" % d]]
        for a, c, b, d in ((-0.97, -0.36, 0.09, 0.3), (-0.97, -0.68, 0.39, 0.6), (-0.65, -0.36, 0.39, 0.6), (-0.32, 0.32, 0.39, 0.6), (-0.32, -0.02, 0.09, 0.3), (0.02, 0.32, 0.09, 0.3), (0.36, 0.97, 0.09, 0.3), (0.36, 0.65, 0.39, 0.6), (0.68, 0.97, 0.39, 0.6))]


# a tower's roofs: everything stands on one grid from corner to corner, so that near the hips a row is only shorter, never of another width
CAP_T = [[-0.15, -0.17], [0.15, -0.17], [0.1, 0.05], [0.1, 0.09], [0.05, 0.15], [-0.05, 0.15], [-0.1, 0.09], [-0.1, 0.05]]
COARSE = [-1, -0.8, 0, 0.8, 1]
along_s = lambda t, drop, spread: [[f"{f} * (P - ({t}))", surf(t, f"P - abs({f}) * (P - ({t}))") + f" - {drop}", f"Q - ({t})"] for f in spread]


SIX = 6  # rows of tiles in one surface
base_ = lambda t: f"ye + rise * ((1 - hol) * ({t}) / tt + hol * pow(({t}) / tt, 2))"


def pitch(tier_, tiers, bends, lv=NEAR, arc=((-1, 0), (-0.74, 0.7), (0, 1), (0.74, 0.7), (1, 0)), six=SIX, np_="np"):
    """The rows of tiles of a tower's roof: round ones with the flat ones hung between them, as one surface for every six rows. Every column of points runs from the eaves
    straight up, to the storey above or to where it meets the hip, so nothing stands out beside the hips. `bends`: how many times it bends on the way."""
    rr_ = "rr" if np_ == "np" else f"(P / {six} * 0.5)"
    let = {**sides_of(np_, np_, tier_), "ps": f"2 * P / ({six} * {np_})", "xm": f"{six} * ps * (k + 0.5 - {np_} / 2)"}
    columns = [(f"xm - {six / 2} * ps", "0")]
    for r in range(six):
        columns += [(f"xm + {r - (six - 1) / 2} * ps + {x} * {rr_}", f"{y} * {rr_}" if y else "0") for x, y in arc]
    columns.append((f"xm + {six / 2} * ps", "0"))
    for c, (x, _) in enumerate(columns):
        let |= {f"x{c}": x, f"v{c}": lift_at(f"P - abs(x{c})"), f"t{c}": f"max(0.02, min(tt, P - abs(x{c})))"}
    path = [[f"x{c}", base_(f"t{c} * {b / bends:.4f}" if b else "-0.03") + f" + v{c} - 0.02 + {y}", f"Q - t{c} * {b / bends:.4f}" if b else "Q + 0.03"] for b in range(bends + 1) for c, (_, y) in enumerate(columns)]
    return shell(len(columns), path, 0.03, [0, 0, 0], "tile", lv, let=let, count=f"({tiers}) * 4 * {np_}", turn=[0, "yaw", 0], steps=1, hide=["back", "left", "right", "top", "bottom"], grain="y", fit=True)


def heads(tier_, tiers):
    """The round ends of six rows at the eaves, and the thin lip between them, in one flat face."""
    let = {**sides_of("np", "np", tier_), "ps": f"2 * P / ({SIX} * np)", "xm": f"{SIX} * ps * (k + 0.5 - np / 2)", "yo": base_("-0.03") + " - 0.02", "rh": "rr * 1.12"}
    low, high = [], []
    for r in range(SIX):
        let |= {f"x{r}": f"xm + {r - (SIX - 1) / 2} * ps", f"v{r}": "yo + " + lift_at(f"P - abs(x{r})")}
        for x in (-1, -0.866, -0.5, 0, 0.5, 0.866, 1):
            y = math.sqrt(1 - x * x)
            low.append([f"x{r} + {x} * rh", f"v{r} - {y:.3f} * rh" if y else f"v{r} - 0.032", 0])
            high.append([f"x{r} + {x} * rh", f"v{r} + {y:.3f} * rh" if y else f"v{r} + 0.004", 0])
    return shell(len(low), low + high, 0.03, ["(Q + 0.034) * sin(yaw)", 0, "(Q + 0.034) * cos(yaw)"], "disc", NEAR, let=let, count=f"({tiers}) * 4 * np", turn=[0, "yaw", 0], steps=1, flat=True, hide=["back", "left", "right", "top", "bottom"])


def rafters_(tiers):
    """Straight rafters, parallel right to the corner beam; each a beam with its painted end; the boards that lie on them."""
    lean = {"lean": f"atan2({surf('t9', 'ac')} - {surf('0.08', 'ac')}, t9 - 0.08)", "lg": "(t9 - 0.08) / cos(lean)", "tm": "(t9 + 0.08) / 2"}
    let = {**sides_of("nraf", "nraf", tier), "xc": "(P - 0.14) * (2 * (k + 0.5) / nraf - 1)", "ac": "P - abs(xc)", "t9": "min(e + 0.1, ac - 0.03)", **lean}
    beam = box(0.095, 0.13, "lg", ["xc * cos(yaw) + (Q - tm) * sin(yaw)", f"({surf('t9', 'ac')} + {surf('0.08', 'ac')}) / 2 - 0.255 - sag_", "(Q - tm) * cos(yaw) - xc * sin(yaw)"], "wood", NEAR, let=let, count=f"({tiers}) * 4 * nraf", turn=["lean", "yaw", 0], hide="top back", faces=dict(front="tips"), grain="z")
    return [beam, side_("wood", "(0.118 + 0.08 * up + sag_)", ("0.04", "(e + 0.1)"), tiers, MID, thick=0.012, under=True)]


def side_(m, drop, ts, tiers, lv, thick=0.03, under=False, **k):
    """One side of a tower's roof as one surface that follows the lift of its corners, `drop` below the line of the tiles, through the distances `ts` from the eaves; `under`: only what is seen from below."""
    return shell(7, [[f"{f} * (P - {t})", surf(t, f"P - abs({f}) * (P - {t})") + f" - {drop}", f"Q - {t}"] for t in ts for f in ((1, 0.82, 0.58, 0, -0.58, -0.82, -1) if under else (-1, -0.82, -0.58, 0, 0.58, 0.82, 1))], thick, [0, 0, 0], m, lv, let=sides_of("1", "1", tier), count=f"({tiers}) * 4", turn=[0, "yaw", 0], steps=1, flat=True, hide=["back", "left", "right", "top"], **k)


PURLIN = 0.17  # its height; it lies right under the rafters


def tower_sets(count):
    """What carries the eaves of a tower. Over every post a bearing block with an arm along the wall; two beams one over the other that come out of it, a block between
    them; at the end of the upper one a block with its own arm; on all of these one purlin that runs right round under the rafters. Over the corner the same, longer, on the slant."""
    let = {**sides_of("ns", "ns", tier), "x": "(k - (ns - 1) / 2) * sp * (P - e)", "z0": "Q - e"}
    at = lambda z, y: [f"x * cos(yaw) + (z0 + {z}) * sin(yaw)", f"by + {y}", f"(z0 + {z}) * cos(yaw) - x * sin(yaw)"]  # noqa: E731
    size = lambda pts: [[f"{x} * qs", f"{y} * qs"] for x, y in pts]  # noqa: E731
    row = dict(let=let, count=f"({count}) * 4 * ns")
    slant = dict(let={**T_CORNER(), "far": "reach * 1.4142", "top_": surf("(e - reach)", "(e - reach)") + f" - 0.255 - sag_ - {PURLIN}"}, count=f"({count}) * 4", turn=[0, "atan2(sx, sz)", 0])
    out = lambda d: [f"sx * (hw + ({d}) * 0.7071)", f"sz * (hd + ({d}) * 0.7071)"]  # noqa: E731
    slanting = lambda w, h, l, d, y, **k: box(w, h, l, [out(d)[0], y, out(d)[1]], "wood", NEAR, **slant, **k)  # noqa: E731
    painted = dict(hide="back", faces=dict(front="tips"), grain="z")
    return [prism("0.13 * qs", size(mirrored([(0.08, 0), (0.12, 0.06), (0.12, 0.14), (0.27, 0.15), (0.39, 0.21), (0.43, 0.33), (0.28, 0.33), (0.27, 0.25)])), at("0", 0), "wood", NEAR, turn=[0, "yaw", 0], **row),
            box("0.12 * qs", "0.13 * qs", "reach * 0.5 + 0.22 * qs", at("(reach * 0.5 + 0.02 * qs) / 2", "0.03 * qs"), "wood", NEAR, turn=[0, "yaw", 0], **painted, **row), box("0.17 * qs", "0.08 * qs", "0.17 * qs", at("reach * 0.5", "0.16 * qs"), "wood", NEAR, turn=[0, "yaw", 0], hide="top bottom", **row),
            box("0.13 * qs", "0.18 * qs", "reach + 0.32 * qs", at("(reach + 0.12 * qs) / 2", "0.24 * qs"), "wood", NEAR, turn=[0, "yaw", 0], **painted, **row),
            prism("0.17 * qs", size(mirrored([(0.09, 0), (0.12, 0.04), (0.3, 0.03), (0.4, 0.09), (0.42, 0.18), (0.27, 0.18), (0.26, 0.12), (0.1, 0.12), (0.1, 0.18)])), at("reach", "0.42 * qs"), "wood", NEAR, turn=[0, "yaw", 0], **row),
            slanting("0.15 * qs", "0.19 * qs", "far + 0.42 * qs", "(far + 0.22 * qs) / 2", "by + 0.26 * qs", **painted), slanting("0.14 * qs", "0.15 * qs", "far * 0.5 + 0.3 * qs", "(far * 0.5 + 0.1 * qs) / 2", "by + 0.02 * qs", **painted),
            slanting("0.2 * qs", "0.09 * qs", "0.2 * qs", "far * 0.5", "by + 0.17 * qs", hide="top bottom"), slanting("0.26 * qs", "max(0.04, top_ - by - 0.45 * qs)", "0.26 * qs", "far", "by + 0.45 * qs", hide="top bottom")]


tiers_ = recipe("roof_tier", "Tiered pagoda roof", M + "3 to 7 storeys in East Asia, each a tenth to a sixth narrower, eaves that reach 2 to 4 m out, a mast of nine rings a fifth to a third of the height; 2 to 5 tiers on slanting struts in Nepal; 3 to 11 close tiers of palm fibre in Bali", ["2 * (w / 2 + ev)", "h", "2 * (d / 2 + ev)"],
    [W(2.6, 2.2, 12, "Largura da torre", "Width of the tower"), D(2.6, 2.2, 12, "Profundidade da torre", "Depth of the tower"), H(7.2, 5.5, 36, "Altura total", "Total height"), choice("style", "Tradição", "Tradition", "pagoda", ("pagoda", "Pagode de telhas", "Tiled pagoda"), ("nepal", "Nepalesa, com escoras", "Nepalese, on struts"), ("bali", "Balinesa, de fibra", "Balinese, palm fibre")), count("tiers", "Andares", "Storeys", 3, 2, 9), EAVE(1.4, 0.6, 3.5), ratio("thin", "Quanto afina para cima", "How much it narrows", 0.35, 0.1, 0.6), length("lift", "Quanto os cantos sobem", "How far the corners rise", 0.2, 0, 0.5, step=0.05, when="style < 2"),
     only("style < 2", stuff("tile", "Telhas", "Tiles", "asia_grey", "asia roofing")), only("style < 2", stuff("disc", "Pontas das telhas", "Tile ends", "asia_grey_plain", "asia_plain roofing metal")), stuff("fibre", "Fibra", "Fibre", "straw_black", "straw", "style == 2"), WOOD("beam_old", "Vigas, caibros e mísulas", "Beams, rafters and brackets"), WOOD("beam_red", "Guarda-corpo, janelas e painéis", "Railing, windows and panels", "second"), stuff("tips", "Pontas pintadas", "Painted ends", "bronze_old", "paint wood metal", "style < 2"), only("style < 2", WALL("wall_white", "Paredes", "Walls")), METAL("bronze_old", "Mastro e sinos", "Mast and bells")],
    [# tiles: the skirts of the lower storeys, then the closed roof on top
     *[pitch(k_, n_, b_, lv_, **a_) for lv_, a_ in ((NEAR, {}), ([1, 1], {"arc": ((-1, 0), (0, 1), (1, 0)), "six": 16, "np_": "1"})) for k_, n_, b_ in ((tier, "tiled_ * (tiers - 1)", 1), (only_last, "tiled_", 2))], heads(tier, "tiled_ * tiers"),
     far_ring("tile", 0.0, "tiled_ * tiers", tier, 0.2, hide=["back", "top"]), far_ring("wood", 0.2, "tiled_ * tiers", tier, 0.02, hide=["front", "top", "bottom"]),
     *[sweep(shape_, [[f"sx * (aa - {t})", surf(t, f"max(0, {t})") + " + 0.07", f"sz * (bb - {t})"] for t in ts], "tile", lv_, let=T_CORNER(), count="tiled_ * tiers * 4") for shape_, lv_, ts in ((CAP_T, NEAR, ("(tt - 0.03)", "(tt * 0.62)", "(tt * 0.32)", "(tt * 0.12)", "(-0.02)")), (rect(0.2, 0.46, 0, -0.1), [1, 1], ("(tt - 0.03)", "(tt * 0.35)", "(-0.02)")))],
     sweep(CAP_T, ring_path("aa - tt + 0.03", "bb - tt + 0.03"), "tile", NEAR, [0, "ye + rise + 0.05", 0], let=tier("i"), count="style < 2 ? tiers - 1 : 0"), sweep(CAP_T, [["-(aa - bb) - 0.1", "ye + rise + 0.08", 0], ["aa - bb + 0.1", "ye + rise + 0.08", 0]], "tile", MID, let=tier("tiers - 1"), when="style < 2 && aa - bb > 0.15"),
     # under them: a board at the edge, rafters and boards, the corner beam, the purlin, and a bronze bell at every corner
     when_(tiled, [*[sweep(rect(*size), along_s(t_, drop, (-1, -0.85, -0.6, 0, 0.6, 0.85, 1) if t_ == "0.03" else COARSE), "wood", lv_, let=sides_of("1", "1", tier), count="tiers * 4" if t_ == "0.03" else "tiers < 7 ? tiers * 4 : 0", turn=[0, "yaw", 0]) for size, t_, drop, lv_ in (((0.05, 0.095), "0.03", "0.102", NEAR), ((0.14, PURLIN), "(e - reach)", f"({0.255 + PURLIN / 2} + sag_)", MID))],
         *rafters_("tiers"), sweep(rect(0.15, 0.2), [[f"sx * (aa - {t})", surf(t, f"max(0, {t})") + " - 0.26 - sag_", f"sz * (bb - {t})"] for t in ("(-0.06)", "(e * 0.5)", "(e + 0.05)")], "wood", MID, let=T_CORNER(), count="tiers * 4"),
         tube(None, [[0, 0, 0], [0, 0.19, 0]], ["sx * (aa - 0.1)", surf("0.1", "0.1") + " - 0.57", "sz * (bb - 0.1)"], "metal", NEAR, points=circle(0.062, 10), let=T_CORNER(), count="tiers < 8 ? tiers * 4 : 0"), box(0.012, 0.32, 0.012, ["sx * (aa - 0.1)", surf("0.1", "0.1") + " - 0.67", "sz * (bb - 0.1)"], "metal", NEAR, let=T_CORNER(), count="tiers < 5 ? tiers * 4 : 0", hide="top bottom"),
         prism(0.006, [[-0.1, 0.02], [-0.04, -0.02], [0.04, -0.02], [0.1, 0.02], [0.03, 0.05], [-0.03, 0.05]], ["sx * (aa - 0.1)", surf("0.1", "0.1") + " - 0.68", "sz * (bb - 0.1)"], "metal", NEAR, let=T_CORNER(), count="tiers < 5 ? tiers * 4 : 0", turn=[0, "atan2(sx, sz)", 0])]),
     tower_sets("style == 0 && tiers < 7 ? tiers : 0"), low_through("style == 0 && tiers < 7 ? tiers * 2 * ns : 0"),
     box("0.17 * qs", "0.34 * qs", "2 * (1.4142 * (hw + reach) + 0.3 * qs)", [0, "by + 0.1 * qs", 0], "wood", [1, 1], let=tier("floor(i / 2)"), count="style == 0 && tiers < 7 ? tiers * 2 : 0", turn=[0, "i % 2 == 0 ? 45 : -45", 0]),
     sweep(rect(0.05, 0.2), edge_ring("0.03"), "wood", [1, 1], let=tier("i"), count="tiled_ * tiers"),
     shell(17, [[x, f"{y} + {up}", z] for up in ("0.02", "0.085 + max(aa, bb) / 32 * 0.96") for x, y, z in edge_ring("(-0.02)")], 0.02, [0, 0, 0], "disc", [1, 1], let=tier("i"), count="tiled_ * tiers", steps=1, flat=True, hide=["back", "top", "bottom"]),
     sweep(rect(0.09, 0.09), [["x", "ye - min(0.9, st * 0.35)", "Q - e + 0.03"], ["x", surf("e * 0.4", "P - abs(x)") + " - 0.24", "Q - e * 0.4"]], "second", FAR, let={**sides_of("3", "3", tier), "x": "(k - 1) * (P - e - 0.06)"}, count="style == 1 ? tiers * 12 : 0", turn=[0, "yaw", 0], when="kk > 0"),
     # Nepal: carved struts that lean out from the wall and hold the eaves
     sweep([[-0.05, -0.05], [0.05, -0.05], [0.05, 0.04], [0.02, 0.07], [-0.02, 0.07], [-0.05, 0.04]], [["x", "ye - min(0.9, st * 0.35)", "Q - e + 0.03"], ["x", "ye - min(0.9, st * 0.35) * 0.45", "Q - e * 0.72"], ["x", surf("e * 0.4", "P - abs(x)") + " - 0.24", "Q - e * 0.4"]], "second", MID, let={**sides_of("5", "5", tier), "x": "(k - 2) / 2 * (P - e - 0.06)"}, count="style == 1 ? tiers * 20 : 0", turn=[0, "yaw", 0], when="kk > 0"),
     # palm fibre: one thick combed coat a tier, its edge cut square, soft at the rim
     skin([[0, y, 0] for y in ("-th_ * 0.85", "-th_ - 0.02", "-th_ * 0.62", "-th_ * 0.12", "0.05", "rise * 0.5 + 0.03", "rise + 0.03")], [[f"aa - {x}", f"bb - {x}"] for x in ("e * 0.8", "0.1", "0.0", "0.03", "0.17", "tt * 0.52", "tt * 0.985")], [0, "ye", 0], "fibre", MID, let=tier("i"), count="style == 2 ? tiers : 0", square=0.82, steps=2),
     sweep([["-0.3", "-th_"], [0, "-th_"], [-0.03, 0], ["-tt + 0.01", "rise + 0.02"]], ring_path("aa", "bb"), "fibre", FAR, [0, "ye", 0], let=tier("i"), count="style == 2 ? tiers : 0"),
     sweep([["-0.26", "-th_ - 0.055"], [-0.03, "-th_ - 0.02"], [-0.03, "-th_ + 0.01"], ["-0.26", "-th_"]], ring_path("aa - e * 0.3", "bb - e * 0.3"), "wood", MID, [0, "ye", 0], let=tier("i"), count="style == 2 ? tiers : 0"),
     # each storey: a plastered wall between posts and beams, a latticed window on every side, a railing round it
     box("2 * hw - 0.06", "wt_ - wb_", "2 * hd - 0.06", [0, "wb_", 0], "body", MID, let={**tier("i"), "sd": "0", **WALL_K}, count="style < 2 ? tiers : 0", hide="top bottom", joined=True), box("2 * hw - 0.06", "wt_ - wb_", "2 * hd - 0.06", [0, "wb_", 0], "wood", FAR, let={**tier("i"), "sd": "0", **WALL_K}, count="tiers", hide="top bottom"),
     box("2 * hw - 0.02", "wh_", "2 * hd - 0.02", [0, "wb_ + ws_", 0], "body", FAR, let={**tier("i + 1"), "sd": "0", **WALL_K}, count="style < 2 ? tiers - 1 : 0", hide="top bottom"),
     through("style < 2 ? (tiers - 1) * 2 : 0", "second", FROM_MID, lambda k: tier(f"1 + {k}"), 1, "0", "2 * hy", "wb_ + ws_", "wh_", "0.002", hide="top bottom left right"),
     through("style < 2 && tiers < 6 ? (tiers - 1) * 4 : 0", "ebonised", [1, 1], lambda k: tier(f"1 + {k}"), 2, "(k - 0.5) * hy * 0.8", "hy * 0.4", "wb_ + ws_ + 0.05", "max(0.02, wh_ - 0.1)", "0.004", hide="top bottom left right"),
     box("2 * hw - 0.02", "wh_", "2 * hd - 0.02", [0, "wb_ + ws_", 0], "second", FAR, let={**tier("i"), "sd": "0", **WALL_K}, count="style == 2 ? tiers : 0", hide="top bottom"),
     *[lbox("2 * hx + 0.1", "0.14 * qs", 0.12, 0, f"by + {y} * qs", "z0 - 0.045", "yaw", "wood", MID, let={**flat_side, **WALL_K}, count="style == 0 ? tiers * 4 : 0", hide="left right back", grain="x", when="kk > 0") for y in (0.19, 0.5, 0.8)], box("2 * hw + 0.02", "wt_ - 0.1", "2 * hd + 0.02", [0, 0.1, 0], "wood", MID, let={**tier("i"), "sd": "0", **WALL_K}, when="style == 0", hide="top bottom"), box("2 * hw - 0.03", "wt_ - wb_", "2 * hd - 0.03", [0, "wb_", 0], "second", MID, let={**tier("i"), "sd": "0", **WALL_K}, count="style == 2 ? tiers : 0", hide="top bottom"),
     box("2 * hw + 0.2", 0.2, "2 * hd + 0.2", [0, 0, 0], "wood", MID, let=tier("0")),
     # the timber frame of a side in one piece: posts, the beam under the brackets, boards as high as the railing; plaster shows in its outer bays, the window in the middle one
     face(0.13, [["-hx - 0.05", 0], ["hx + 0.05", 0], ["hx + 0.05", "hh_"], ["-hx - 0.05", "hh_"]], "wb_", "wood", MID, "-0.045", WALL_K, count="tiers * 4", when="kk > 0", holes=[[["-hy", "ws_"], ["hy", "ws_"], ["hy", "ws_ + wh_"], ["-hy", "ws_ + wh_"]]] + [[[f"{a_} + {b_}", "ws_"], [f"{c_} + {d_}", "ws_"], [f"{c_} + {d_}", "ws_ + wh_"], [f"{a_} + {b_}", "ws_ + wh_"]] for a_, b_, c_, d_ in (("hy", 0.12, "hx", -0.1), ("-hx", 0.1, "-hy", -0.12))], grain="x"),
     lbox("2 * hy", "wh_", 0.03, 0, "wb_ + ws_", "z0 - 0.02", "yaw", "ebonised", MID, let={**flat_side, **WALL_K}, count="style < 2 ? tiers * 4 : 0", when="kk > 0", hide="top bottom left right back"),
     face(0.05, [["-hy", 0], ["hy", 0], ["hy", "wh_"], ["-hy", "wh_"]], "wb_ + ws_", "second", NEAR, "-0.02", WALL_K, count="style < 2 ? tiers * 4 : 0", when="kk > 0 && wh_ > 0.12", holes=slots("(hy - 0.035)", 0.04, "wh_ - 0.04", 6)),
     # the railing: two rails, a panel of upright and level bars between them, posts that pass the top rail
     when_("bal > 0.05", [box("2 * (hw + bal) - 0.04", 0.06, "2 * (hd + bal) - 0.04", [0, "wb_ + 0.08", 0], "wood", MID, let={**tier("i + 1"), "sd": "0", **WALL_K}, count="tiers - 1"),
         face(0.035, RAIL, "wb_ + 0.15", "second", NEAR, "bal - 0.07", {**flat_side, **sides_of("1", "1", lambda k: tier(f"1 + {k}")), "hx": wide_, "z0": "Q - e", **WALL_K}, count="(tiers - 1) * 4", holes=FRET),
         sweep(rect(0.045, 0.045), [["-(hx + bal + 0.1)", 0, 0], ["hx + bal + 0.1", 0, 0]], "second", MID, ["(z0 + bal - 0.07) * sin(yaw)", "wb_ + 0.15 + rh_", "(z0 + bal - 0.07) * cos(yaw)"], let={**sides_of("1", "1", lambda k: tier(f"1 + {k}")), "hx": wide_, "z0": "Q - e", **WALL_K}, turn=[0, "yaw", 0], count="(tiers - 1) * 4")]),
     *[box("2 * (hw + bal)", f"rh_ * {h_}", "2 * (hd + bal)", [0, f"wb_ + 0.13 + rh_ * {y_}", 0], "second", FAR, let={**tier("i + 1"), "sd": "0", **WALL_K}, count="style == 0 ? tiers - 1 : 0", hide="bottom") for h_, y_ in ((0.62, 0.0),)],
     *[sweep(rect(0.035, 0.045), ring_path("hw + bal - 0.07", "hd + bal - 0.07"), "second", [1, 1], [0, f"wb_ + 0.15 + rh_ * {y_}", 0], let={**tier("i + 1"), "sd": "0", **WALL_K}, count="style == 0 && tiers < %d ? tiers - 1 : 0" % n_) for y_, n_ in ((0.5, 99),)],
     # the mast: a square base, a bowl, nine rings, an openwork flame, two jewels
     box("0.62 * sc", "0.3 * sc", "0.62 * sc", [0, "yt - 0.12 * sc", 0], "metal", MID, round=0.012, when="style == 0"), box("0.74 * sc", "0.05 * sc", "0.74 * sc", [0, "yt + 0.18 * sc", 0], "metal", MID, when="style == 0"), lathe([["0.26 * sc", 0], ["0.23 * sc", "0.11 * sc"], ["0.07 * sc", "0.19 * sc"], ["0.2 * sc", "0.31 * sc"], ["0.05 * sc", "0.33 * sc"]], [0, "yt + 0.23 * sc", 0], "metal", MID, when="style == 0"),
     cyl("0.045 * sc", "hs * 0.96", [0, "yt", 0], "metal", ALL, top="0.018 * sc"),
     tube(None, [[f"(0.21 - 0.009 * i) * sc * {math.sin(math.pi * k / 8):.4f}", 0, f"(0.21 - 0.009 * i) * sc * {math.cos(math.pi * k / 8):.4f}"] for k in range(16)] + [[0, 0, "(0.21 - 0.009 * i) * sc"]], [0, "yt + 0.2 * hs + 0.056 * hs * i", 0], "metal", NEAR, points=[[f"{x} * sc", f"{y} * hs"] for x, y in rect(0.014, 0.022)], count="style == 0 ? 9 : 0"),
     lathe([p for r in range(9) for p in ([0.05, f"{0.186 + 0.056 * r:.3f} * hs"], [f"{0.21 - 0.009 * r:.3f} * sc", f"{0.2 + 0.056 * r:.3f} * hs"])] + [[0.05, "0.67 * hs"]], [0, "yt", 0], "metal", [1, 1], when="style == 0"), cyl("0.17 * sc", "hs * 0.52", [0, "yt + hs * 0.16", 0], "metal", FAR, when="style == 0", top="0.1 * sc"), box("0.7 * sc", "0.42 * sc", "0.7 * sc", [0, "yt - 0.14 * sc", 0], "metal", FAR, when="style == 0", hide="bottom"), cyl("0.29 * sc", "0.4 * sc", [0, "yt - 0.08 * sc", 0], "metal", FAR, when="style > 0", top="0.12 * sc"),
     box("(0.4 - 0.018 * floor(i / 2)) * sc", "0.016 * sc", "0.022 * sc", [0, "yt + 0.2 * hs + 0.056 * hs * floor(i / 2) - 0.008 * sc", 0], "metal", NEAR, turn=[0, "i * 90 + floor(i / 2) * 45", 0], count="style == 0 ? 18 : 0", hide="left right"),
     *[prism("0.012 * sc", [[f"{x} * sc", f"{y} * hs"] for x, y in smooth([(0.02, 0.72), (0.13, 0.735), (0.17, 0.77), (0.12, 0.79), (0.15, 0.83), (0.09, 0.85), (0.1, 0.885), (0.02, 0.915)], 2)], [0, "yt", 0], "metal", NEAR, turn=[0, "i * 90", 0], count="style == 0 ? 4 : 0", holes=[[[f"{x} * sc", f"{y} * hs"] for x, y in q] for q in (((0.05, 0.745), (0.11, 0.755), (0.12, 0.775), (0.05, 0.78)), ((0.05, 0.8), (0.1, 0.805), (0.09, 0.835), (0.05, 0.84)))])],
     prism("0.012 * sc", [[f"{x} * sc", f"{y} * hs"] for x, y in [(0.02, 0.72), (0.13, 0.735), (0.17, 0.77), (0.12, 0.79), (0.15, 0.83), (0.09, 0.85), (0.1, 0.885), (0.02, 0.915)]], [0, "yt", 0], "metal", [1, 1], turn=[0, "i * 90", 0], count="style == 0 ? 4 : 0"),
     *[lathe([[0, 0], ["0.055 * sc", "0.03 * sc"], ["0.06 * sc", "0.07 * sc"], ["0.03 * sc", "0.12 * sc"], [0, f"{top_} * sc"]], [0, f"yt + hs * {y_}", 0], "metal", NEAR if y_ < 0.95 else MID, when=w_) for y_, top_, w_ in ((0.91, 0.14, "style == 0"), (0.965, 0.2, None))],
     lathe([[0, 0], ["0.3 * sc", 0], ["0.3 * sc", "0.08 * sc"], ["0.24 * sc", "0.12 * sc"], ["0.25 * sc", "0.22 * sc"], ["0.18 * sc", "0.34 * sc"], ["0.05 * sc", "0.4 * sc"]], [0, "yt - 0.08 * sc", 0], "metal", MID, when="style > 0")],
    dict(tiled_="style < 2 ? 1 : 0", ev="min(eave, w * 0.62)", bal="style == 0 ? 0.26 : 0", hs="h * (style == 0 ? 0.24 : 0.1)", qs="clamp(ev / 1.9, 0.5, 1.15)", jumps="style == 0 ? 1 : 0", reach="style == 0 ? min(ev * 0.45, 1.2) : 0.0001", bk="style == 0 ? 0.6 * qs : 0.05", y00="0.36 + bk * 0.7", tl_="min(w, d) / 2 * (1 - thin) + ev * 0.82", sl1="min(style == 0 ? 0.42 : style == 1 ? 0.72 : 0.8, 0.5 * (h - hs - y00) / (tiers * (ev + 0.2)))", st="(h - hs - y00 - tl_ * sl1 * 1.15 - 0.05) / (tiers - 1)", yt="h - hs", th_="min(0.32, st * 0.3)", sc="clamp(h / 11, 0.62, 2)", rh_="clamp(st * 0.2, 0.15, 0.42)",
         ns="w > 5.5 && tiers < 5 ? 4 : 2", sp="2 / (ns + 0.78)", np="max(2, min(round((w + 2 * ev) / 1.86), floor(52 / tiers)))", rr="clamp((w + 2 * ev) / np / 6 * 0.24, 0.06, 0.1)",
         nraf="max(5, min(floor(125 / tiers), min(round((w + 2 * ev) / 0.29), floor((1335 / tiers - 8 * np - (style == 1 ? 90 : tiers > 8 ? 64 : tiers > 7 ? 60 : tiers > 6 ? 66 : ns > 3 ? 178 : 128)) / 4))))"),
    over="style == 2 ? ev + w : 2.6", loose=True, facts=[fact("tiers_n", "Andares", "Storeys", "tiers"), fact("mast", "Altura do mastro", "Height of the mast", "hs", "m")])
held(tiers_, "d", "clamp(d, w * 0.6, w)")
held(tiers_, "h", "clamp(h, tiers * 1.35 + 1.6, tiers * 3.4 + 4.5)")

# ------------------------------------------------------------------ straight slopes laid in courses
def profile_(name, line, t):
    """A profile (z, y) from one eaves to the other, and the same one `t` further in, mitred: `let` sums and the closed outline for a prism turned to run along x."""
    let, inner = {}, []
    for k, ((a, b), (c, e)) in enumerate(zip(line, line[1:])):
        let[f"{name}l{k}"] = f"sqrt((({c}) - ({a})) * (({c}) - ({a})) + (({e}) - ({b})) * (({e}) - ({b})))"
        let[f"{name}u{k}"], let[f"{name}v{k}"] = f"(({e}) - ({b})) / {name}l{k}", f"(({a}) - ({c})) / {name}l{k}"  # outwards
    last = len(line) - 2
    for k, (a, b) in enumerate(line):
        p, q = max(k - 1, 0), min(k, last)
        let[f"{name}m{k}"] = f"({t}) / (1 + {name}u{p} * {name}u{q} + {name}v{p} * {name}v{q})"
        inner.append([f"({a}) - ({name}u{p} + {name}u{q}) * {name}m{k}", f"({b}) - ({name}v{p} + {name}v{q}) * {name}m{k}"])
    return let, inner


mirror = lambda half: half + [[f"-({z})", y] for z, y in reversed(half[:-1])]
COURSE = 0.3


def courses(z1, y1, z2, y2, half, m="tile", cond="1", step=COURSE, lv=NEAR, both=2, most=24, x="0", yaw="0"):
    """Courses of tiles or shingles from (z1, y1) at the eaves to (z2, y2), each lying on the one below. `half`: half the width at the share `u` of the way."""
    let = dict(l_=f"sqrt((({z1}) - ({z2})) * (({z1}) - ({z2})) + (({y2}) - ({y1})) * (({y2}) - ({y1})))", c_=f"max(2, min({most}, round(l_ / {step})))", j="i % c_", s=f"i < c_ ? 1 : -1", u="(j + 0.42) / c_", lean=f"atan2(({y2}) - ({y1}), ({z1}) - ({z2}))",
               z_=f"({z1}) + (({z2}) - ({z1})) * u + 0.016 * sin(lean)", y_=f"({y1}) + (({y2}) - ({y1})) * u + 0.016 * cos(lean)")
    return box(f"2 * ({half})", 0.024, "l_ / c_ * 1.12", [f"({x}) * cos({yaw}) + s * z_ * sin({yaw})", "y_ - 0.012", f"s * z_ * cos({yaw}) - ({x}) * sin({yaw})"], m, lv, let=let, count=f"({cond}) ? {both} * max(2, min({most}, round(sqrt((({z1}) - ({z2})) * (({z1}) - ({z2})) + (({y2}) - ({y1})) * (({y2}) - ({y1}))) / {step}))) : 0", turn=["s * (lean - 2.6)", yaw, 0], hide="bottom", grain="x")


def ribs(line, half, m="tile", cond="1", gap=0.45):
    """The standing seams of a metal roof, up one side and down the other."""
    c = f"min(60, max(2, round(2 * ({half}) / {gap})))"
    return sweep(rect(0.022, 0.05, 0, 0.02), [[0, y, z] for z, y in line], m, NEAR, [f"-({half}) + 0.02 + (2 * ({half}) - 0.04) * i / {c}", 0, 0], count=f"({cond}) ? {c} + 1 : 0")


SKIN = lambda d="shingle": choice("cover", "Cobertura", "Covering", d, ("shingle", "Telhas em fiadas", "Tiles in courses"), ("seam", "Metal com emendas", "Standing-seam metal"))
ends = "(i == 0 ? -1 : 1)"


def gable_door(y, wide, tall, x):
    """A pair of leaves in each gable; the wall has a hole there."""
    let = dict(s_="i < 2 ? -1 : 1", q_="i % 2 == 0 ? -1 : 1")
    leaf = lambda w, h, d, dz, dy, m, **k: box(d, h, w, [f"s_ * ({x} + 0.02)", f"{y} + {dy}", f"q_ * ({dz})"], m, MID, let=let, moves="door", **k)
    return [leaf(f"{wide} / 2 - 0.006", f"{tall}", 0.035, f"{wide} / 4", "0", "trim", count=4, grain="y"), *[leaf(f"{wide} / 2 - 0.02", 0.09, 0.055, f"{wide} / 4", dy, "body", count=4) for dy in ("0.05", f"{tall} - 0.14")],
            *[box(0.05, h_, w_, [f"{ends} * ({x} + 0.03)", y_, z_], "trim", MID, count=2) for h_, w_, y_, z_ in ((0.1, f"{wide} + 0.2", f"{y} + {tall}", 0), (0.1, f"{wide} + 0.2", f"{y} - 0.1", 0), (tall, 0.1, y, f"{wide} / 2 + 0.05"), (tall, 0.1, y, f"-({wide} / 2 + 0.05)"))]]


door_moves = lambda x, y, wide, name=("Portas do oitão", "Gable doors"): dict(id="door", name=two(*name), kind="hinge", axis=[0, 1, 0], at=[f"(i < 2 ? -1 : 1) * ({x} + 0.02)", y, f"(i % 2 == 0 ? -1 : 1) * {wide} / 2"], open="(i == 0 || i == 3 ? 1 : -1) * 105", seconds=1.2, each=4)

G_HALF = [["bo", "0.1"], ["z1", "y1"], ["zb", "yb"], ["0", "h - 0.06"]]
g_let, g_in = profile_("a", mirror(G_HALF), "0.05")
b_let, b_in = profile_("b", mirror(G_HALF), "0.09")
gam_y = lambda z: f"(abs({z}) < zb ? yb + (h - 0.06 - yb) * (1 - abs({z}) / zb) : y1 + (yb - y1) * (z1 - abs({z})) / max(0.05, z1 - zb))"
gambrel = recipe("roof_gambrel", "Gambrel roof", M + "lower slope of 55 to 70 degrees, upper slope of 20 to 35 degrees, the break at 55 to 70% of the height; hay door of 1.20 to 2.40 m (barns, Dutch colonial houses)", ["ww", "h", "2 * bo"],
    [W(6, 3, 40), D(5, 3, 18), H(3.3, 1.8, 11), ratio("brk", "Altura da quebra", "Height of the break", 0.6, 0.4, 0.75), length("eave", "Beiral", "Eaves", 0.35, 0.1, 1, step=0.05), switch("flare", "Beiral arrebitado", "Flared eaves", True), SKIN(), switch("hay", "Portas do feno", "Hay doors", True), TILES("shake_grey"), WALL("painted_red", "Tábuas do oitão", "Gable boards"), WOOD("painted_white", "Arremates", "Trim", "trim"), WOOD("weathered", "Estrutura", "Frame")],
    [prism("ww", [*mirror(G_HALF), *reversed(g_in)], [0, 0, 0], "tile", ALL, turn=[0, 90, 0], grain="z", fit=True), prism("ww - 0.04", [*g_in, *reversed(b_in)], [0, -0.001, 0], "wood", NEAR, turn=[0, 90, 0], grain="z"),
     *[courses(*a, *b, "ww / 2", cond="cover == 0") for a, b in zip(G_HALF, G_HALF[1:])], ribs(mirror(G_HALF), "ww / 2", cond="cover == 1"),
     sweep(rect(0.2, 0.05, 0, 0.03), [["-ww / 2", "h - 0.06", 0], ["ww / 2", "h - 0.06", 0]], "tile", ALL),
     # boards along the edges of the gable, and along the eaves
     sweep(rect(0.032, 0.22, 0, -0.13), [[0, y, z] for z, y in mirror(G_HALF)], "trim", ALL, [f"{sg} * (ww / 2 - 0.018)", 0, 0], count=2), box("ww - 0.08", 0.14, 0.03, [0, -0.02, f"{sg} * (bo - 0.05)"], "trim", ALL, count=2),
     # the gable, its battens and its doors
     prism(0.1, [["-d / 2", 0], ["d / 2", 0], *[[f"{s}{z}", y] for s, z, y in (("", "d / 2", gam_y("(d / 2)") + " - 0.16"), ("", "zb", "yb - 0.13"), ("", "0", "h - 0.17"), ("-", "zb", "yb - 0.13"), ("-", "d / 2", gam_y("(d / 2)") + " - 0.16"))]], [f"{ends} * (w / 2 - 0.05)", 0, 0], "body", ALL, count="hay ? 0 : 2", turn=[0, 90, 0], grain="y", joined=True),
     prism(0.1, [["-d / 2", 0], ["d / 2", 0], *[[f"{s}{z}", y] for s, z, y in (("", "d / 2", gam_y("(d / 2)") + " - 0.16"), ("", "zb", "yb - 0.13"), ("", "0", "h - 0.17"), ("-", "zb", "yb - 0.13"), ("-", "d / 2", gam_y("(d / 2)") + " - 0.16"))]], [f"{ends} * (w / 2 - 0.05)", 0, 0], "body", ALL, count="hay ? 2 : 0", turn=[0, 90, 0], grain="y", joined=True, holes=[[["-dw / 2", "dy"], ["dw / 2", "dy"], ["dw / 2", "dy + dt_"], ["-dw / 2", "dy + dt_"]]]),
     box(0.022, "max(0.05, top_ - lo_)", 0.045, ["(i < nb ? -1 : 1) * (w / 2 + 0.01)", "lo_", "z_"], "body", NEAR, let=dict(z_="-d / 2 + d * (i % nb + 0.5) / nb", top_=gam_y("z_") + " - 0.2", in_="hay && abs(z_) < dw / 2 + 0.12 ? 1 : 0", lo_="in_ ? dy + dt_ + 0.1 : 0.02"), count="nb * 2", hide="top bottom", grain="y"),
     when_("hay", gable_door("dy", "dw", "dt_", "w / 2")),
     # inside: one frame every bay, a tie at the break
     sweep(rect(0.08, 0.16), [[0, 0.06, "d / 2 - 0.16"], *[[0, y, z] for z, y in b_in[1:-1]], [0, 0.06, "-d / 2 + 0.16"]], "wood", MID, ["-w / 2 + 0.2 + (w - 0.4) * i / nf", -0.085, 0], count="nf + 1"), box(0.07, 0.16, "2 * zb - 0.1", ["-w / 2 + 0.2 + (w - 0.4) * i / nf + 0.075", "yb - 0.33", 0], "wood", MID, count="nf + 1", grain="z"), box("w - 0.1", 0.14, 0.12, [0, 0, f"{sg} * (d / 2 - 0.08)"], "wood", MID, count=2, grain="x")],
    {**dict(ww="w + 2 * min(eave, 0.45)", bo="d / 2 + eave", zb="d / 2 * 0.62", yb="h * brk", z1="flare ? d / 2 - 0.12 : (bo + zb) / 2", y1="flare ? 0.1 + (eave + 0.12) * 0.7 : 0.1 + (yb - 0.1) * 0.5", dy="h * 0.14", dt_="min(2.1, h * 0.5)", dw="min(2, d * 0.32)", nb="max(6, min(60, round(d / 0.3)))", nf="max(1, min(20, round((w - 0.4) / 1.5)))"), **g_let, **b_let},
    over=0.5, below=0.2, loose=True, moving=[{**door_moves("w / 2", "dy", "dw"), "when": "hay"}], facts=[fact("upper", "Inclinação de cima", "Upper slope", "atan2(h - 0.06 - yb, zb)", "deg"), fact("lower", "Inclinação de baixo", "Lower slope", "atan2(yb - 0.1, bo - zb)", "deg")])
held(gambrel, "h", "min(h, d * 1.35)")

# ------------------------------------------------------------------ a gable whose peak is cut by a small hip
hh_w = "(yv < yc ? ww / 2 : ww / 2 - (yv - yc) / tp)"
hh = recipe("roof_half_hip", "Half-hipped roof", M + "slopes of 45 to 55 degrees, the hip taking the upper quarter to half of the gable, plain tiles showing 15 cm, eaves of 40 to 80 cm (Germany, France, England)", ["ww", "h", "dd"],
    [W(7, 3, 30), D(5.6, 3, 16), H(3.3, 1.5, 10), ratio("clip", "Quanto o oitão é cortado", "How much of the gable is cut", 0.4, 0.15, 0.8), EAVE(0.5, 0.2, 1.2), choice("face", "Oitão", "Gable", "timber", ("timber", "Enxaimel", "Half-timbered"), ("plain", "Rebocado", "Plain"), ("boards", "Tábuas", "Boarded")), switch("window", "Janela no oitão", "Window in the gable", True), TILES("tile_plain_red"), WALL("wall_white"), WOOD("oak_smoked", "Madeira", "Timber")],
    [*[prism(0.06, [["-ww / 2", 0], ["ww / 2", 0], ["ww / 2", "yc / sp"], ["rx", "hh / sp"], ["-rx", "hh / sp"], ["-ww / 2", "yc / sp"]], [0, "y0 - 0.03 * cp", f"{s} * (dd / 2 - 0.03 * sp)"], m, lv, turn=["pit - 90", 90 - 90 * s, 0], fit=True, hide=None) for s in (1, -1) for m, lv in (("tile", ALL),)],
     *[prism(0.06, [["-zc", 0], ["zc", 0], [0.001, "zc / cp"], [-0.001, "zc / cp"]], [f"{s} * (ww / 2 - 0.03 * sp)", "y0 + yc - 0.03 * cp", 0], "tile", ALL, turn=["pit - 90", 90 * s, 0], fit=True) for s in (1, -1)],
     courses("dd / 2", "y0", "0", "y0 + hh", hh_w.replace("yv", "(hh * (j + 0.9) / c_)") , cond="1"),
     courses("ww / 2", "y0 + yc", "ww / 2 - zc / tp * tp", "y0 + hh", "zc * (1 - (j + 0.88) / c_)", yaw="90"),
     *[sweep([[-0.14, -0.05], [0.14, -0.05], [0.12, 0.03], [0.05, 0.075], [-0.05, 0.075], [-0.12, 0.03]], p, "tile", ALL, **k) for p, k in (([["-rx", "y0 + hh", 0], ["rx", "y0 + hh", 0]], {}), ([["sx * ww / 2", "y0 + yc", "sz * zc"], ["sx * rx", "y0 + hh", 0]], dict(let=CORNERS, count=4)))],
     # boards along the edges, rafters, plates
     sweep(rect(0.03, 0.2, 0, -0.14), [["sx * (ww / 2 - 0.016)", "y0", "sz * dd / 2"], ["sx * (ww / 2 - 0.016)", "y0 + yc", "sz * zc"]], "wood", ALL, let=CORNERS, count=4), sweep(rect(0.03, 0.18, 0, -0.13), [["sx * (ww / 2 - 0.02)", "y0 + yc", "-zc"], ["sx * (ww / 2 - 0.02)", "y0 + yc", "zc"]], "wood", ALL, let=CORNERS, count=2),
     sweep(rect(0.08, 0.13), [["-ww / 2 + 0.12 + (ww - 0.24) * floor(i / 2) / nr", "y0 - 0.135 / cp + 0.07 * sp", "sz * (dd / 2 - 0.07)"], ["-ww / 2 + 0.12 + (ww - 0.24) * floor(i / 2) / nr", "min(y0 + hh, y0 + (ww / 2 - abs(-ww / 2 + 0.12 + (ww - 0.24) * floor(i / 2) / nr)) * tp + yc) - 0.135 / cp", "sz * (dd / 2 - (min(y0 + hh, y0 + (ww / 2 - abs(-ww / 2 + 0.12 + (ww - 0.24) * floor(i / 2) / nr)) * tp + yc) - y0) / tp + 0.02)"]], "wood", MID, let=dict(sz="i % 2 == 0 ? -1 : 1"), count="2 * nr + 2"),
     box("w - 0.32", 0.16, 0.16, [0, 0, f"{sg} * (d / 2 - 0.09)"], "wood", MID, count=2, grain="x"), box("ww - 0.3", 0.16, 0.12, [0, "y0 + yp", f"{sg} * (dd / 2 - yp / tp - 0.26)"], "wood", MID, count=2, grain="x"), box(0.1, 0.15, "2 * (dd / 2 - yp / tp - 0.2)", ["-w / 2 + 0.5 + (w - 1) * i / nt", "y0 + yp - 0.151", 0], "wood", MID, count="nt + 1", grain="z"), box(0.1, "y0 + yp - 0.15", 0.1, ["-w / 2 + 0.5 + (w - 1) * floor(i / 2) / nt", 0, "(i % 2 == 0 ? -1 : 1) * (dd / 2 - yp / tp - 0.3)"], "wood", MID, count="2 * nt + 2", grain="y"),
     box(0.12, 0.16, "d - 0.2", ["-w / 2 + 0.5 + (w - 1) * i / nt", 0, 0], "wood", MID, count="nt + 1", grain="z"),
     # the gable
     *[prism(0.14, [["-d / 2", 0], ["d / 2", 0], ["d / 2", "yw(d / 2)"], ["zc + eave * 0.0", "ytop"], ["-zc", "ytop"], ["-d / 2", "yw(d / 2)"]], [f"{ends} * (w / 2 - 0.08)", 0, 0], "body", ALL, count=f"window == {k} ? 2 : 0", turn=[0, 90, 0], joined=True, **x) for k, x in ((0, {}), (1, dict(holes=[[["-0.5 * gw", "wy"], ["0.5 * gw", "wy"], ["0.5 * gw", "wy + gh_"], ["-0.5 * gw", "wy + gh_"]]])))],
     when_("face == 0", [box(0.05, 0.16, "2 * (dd / 2 - (yy + 0.2 - y0) / tp) - 0.1", [f"{ends} * (w / 2 + 0.006)", "yy", 0], "wood", ALL, let=dict(yy=y), count=2, grain="z", round=0.004) for y in ("0.0", "wy - 0.17", "wy + gh_ + 0.01")]),
     box(0.05, "max(0.05, min(ytop, yw(abs(z_))) - 0.02)", 0.15, ["(i < np ? -1 : 1) * (w / 2 + 0.004)", 0, "z_"], "wood", ALL, let=dict(z_="-(d / 2 - 0.08) + (d - 0.16) * (i % np) / (np - 1)"), count="face == 0 ? np * 2 : 0", hide="top bottom", when="abs(z_) > gw / 2 + 0.05 || window == 0", grain="y", round=0.004),
     *[sweep(rect(0.05, 0.13), [[f"{ends} * (w / 2 + 0.003)", 0.1, f"{s} * (d / 2 - 0.15)"], [f"{ends} * (w / 2 + 0.003)", "wy - 0.1", f"{s} * (d / 2 - 0.15 - (d - 0.16) / (np - 1) * 0.8)"]], "wood", MID, count="face == 0 ? 2 : 0") for s in (1, -1)],
     box(0.03, "max(0.05, hi_ - lo_)", "d / nb * 0.88", ["(i % (2 * nb) < nb ? -1 : 1) * (w / 2 + 0.006)", "lo_", "z_"], "wood", MID, let=dict(z_="-d / 2 + d * (i % nb + 0.5) / nb", in_="window && abs(z_) < gw / 2 + 0.05 ? 1 : 0", up_="i >= 2 * nb ? 1 : 0", lo_="up_ ? wy + gh_ + 0.01 : 0.01", hi_="in_ && !up_ ? wy - 0.01 : min(ytop, yw(abs(z_))) - 0.02"), count="face == 2 ? nb * 4 : 0", when="up_ ? in_ && hi_ > lo_ + 0.05 : 1", grain="y"),
     when_("window", [*[box(0.09, a, b, [f"{ends} * (w / 2 - 0.01)", y, z], "trim", MID, count=2, round=0.004) for a, b, y, z in ((0.07, "gw", "wy", 0), (0.07, "gw", "wy + gh_ - 0.07", 0), ("gh_", 0.07, "wy", "gw / 2 - 0.035"), ("gh_", 0.07, "wy", "0.035 - gw / 2"))],
        *[box(a, b, c, ["(i < 2 ? -1 : 1) * (w / 2 + 0.005)", y, f"(i % 2 == 0 ? -1 : 1) * ({z})"], m, MID, count=4, moves="leaf") for a, b, c, y, z, m in ((0.045, 0.05, "gw / 2 - 0.075", "wy + 0.075", "gw / 4 - 0.018", "trim"), (0.045, 0.05, "gw / 2 - 0.075", "wy + gh_ - 0.125", "gw / 4 - 0.018", "trim"), (0.045, "gh_ - 0.15", 0.045, "wy + 0.075", "0.026", "trim"), (0.045, "gh_ - 0.15", 0.045, "wy + 0.075", "gw / 2 - 0.095", "trim"), (0.03, 0.025, "gw / 2 - 0.1", "wy + gh_ * 0.5", "gw / 4 - 0.018", "trim"), (0.008, "gh_ - 0.16", "gw / 2 - 0.09", "wy + 0.08", "gw / 4 - 0.018", "glass"))]])],
    dict(ww="w + 2 * min(eave, 0.6)", dd="d + 2 * eave", y0="0.16", hh="h - y0 - 0.06", pit="atan2(hh, dd / 2)", sp="sin(pit)", cp="cos(pit)", tp="hh / (dd / 2)", yc="hh * (1 - min(clip, 0.85 * ww / dd))", zc="(hh - yc) / tp", rx="ww / 2 - zc", nr="max(3, min(40, round(ww / 0.75)))", yp="hh * 0.52", nt="max(1, min(14, round((w - 1) / 3)))", ytop="y0 + yc - 0.2",
         gw="min(1.3, d * 0.3)", gh_="clamp((ytop) * 0.52, 0.4, 1.3)", wy="clamp((ytop) * 0.3, 0.2, 1.1)", np="max(4, 2 * round(d / 2.2) + 2)", nb="max(8, min(50, round(d / 0.2)))"),
    over=0.4, below=0.2, moving=[dict(id="leaf", name=two("Janela", "Window"), kind="hinge", axis=[0, 1, 0], at=["(i < 2 ? -1 : 1) * (w / 2 + 0.028)", "wy", "(i % 2 == 0 ? -1 : 1) * (gw / 2 - 0.072)"], open="(i == 0 || i == 3 ? 1 : -1) * 95", seconds=0.9, each=4, when="window")], facts=[fact("slope", "Inclinação", "Slope", "tp * 100", "%"), fact("area", "Área de telha", "Covering area", "ww * dd / cp", "m2")])
hh["params"].append(WOOD("painted_white", "Janela", "Window frames", "trim", "window"))
hh = eval(re.sub(r"yw\(((?:[^()]|\([^()]*\))*)\)", r"(y0 + (dd / 2 - (\1)) * tp - 0.09 / cp)", repr(hh)))
held(hh, "h", "min(h, d * 1.2)")

# ------------------------------------------------------------------ on a polygon
NB = 8
def poly_pt(j):
    """Radius (as a share) and height (as a share) of ring j of the profile: straight, hollow like a bell, or an ogee."""
    u = j / NB
    ogee = [(1, 0), (0.93, 0.09), (0.83, 0.2), (0.7, 0.32), (0.53, 0.44), (0.35, 0.55), (0.19, 0.68), (0.08, 0.84), (0.015, 1)][j]
    return f"(form == 0 ? {max(1 - u, 0.012):.3f} : form == 1 ? {max((1 - u) ** 1.0, 0.012):.3f} : {ogee[0]})", f"(form == 0 ? {u:.3f} : form == 1 ? {0.45 * u + 0.55 * u ** 2.6:.4f} : {ogee[1]})"


pick_ = lambda j, which: " : ".join([f"{j} < {k + 0.5} ? {poly_pt(k)[which]}" for k in range(NB)] + [poly_pt(NB)[which]])
polygon = recipe("roof_polygon", "Polygonal roof", M + "6, 8 or 12 sides, 4 to 14 m across, slope of 25 to 45 degrees, eaves of 40 to 90 cm (pavilions, chapter houses, bandstands)", ["w + 2 * eave", "h + ht", "w + 2 * eave"],
    [length("w", "Largura entre cantos (sem o beiral)", "Width between corners (without eaves)", 4.4, 2, 24, "r"), H(1.9, 0.6, 14), count("faces", "Lados", "Sides", 8, 5, 14), EAVE(0.5, 0.2, 1.5), choice("form", "Perfil", "Profile", "bell", ("straight", "Reto", "Straight"), ("bell", "Sino", "Bell-cast"), ("ogee", "Em S", "Ogee")), choice("cover", "Cobertura", "Covering", "seam", ("shingle", "Telhas em fiadas", "Tiles in courses"), ("seam", "Metal com emendas", "Standing-seam metal")), switch("valance", "Lambrequim", "Scalloped valance", True), choice("top", "No alto", "At the top", "ball", ("ball", "Esfera e ponta", "Ball and spike"), ("lantern", "Lanternim", "Lantern")),
     TILES("copper"), WOOD("painted_white", "Beiral e vigas", "Eaves and beams"), METAL("brass", "Remate", "Finial")],
    [sheet(0.03, [["f2", "ya", "ap * ra"], ["f1", "ya", "ap * ra"], ["f1b", "yb_", "ap * rb"], ["f2b", "yb_", "ap * rb"]], [0, 0, 0], "tile", ALL, let=dict(b=f"i % {NB}", f="floor(i / %d)" % NB, ra=pick_("b", 0), rb=pick_("(b + 1)", 0), ya=f"yo + hr * ({pick_('b', 1)}) + (cover == 0 ? 0.03 : 0)", yb_=f"yo + hr * ({pick_('(b + 1)', 1)})", f1="-hf * ra", f2="hf * ra", f1b="-hf * rb", f2b="hf * rb"), when="cover == 0", count=f"faces * {NB}", turn=[0, "f * 360 / faces", 0]), shell(2, [[f"{q} * hf * ({poly_pt(j)[0]})", f"yo + hr * ({poly_pt(j)[1]})", f"ap * ({poly_pt(j)[0]})"] for j in range(NB + 1) for q in (-1, 1)], 0.03, [0, 0, 0], "tile", ALL, steps=2, when="cover == 1", count="faces", turn=[0, "i * 360 / faces", 0]),
     sweep([[-0.045, -0.03], [0.045, -0.03], [0.03, 0.05], [-0.03, 0.05]], [[f"-re * ({poly_pt(j)[0]})", f"yo + hr * ({poly_pt(j)[1]}) + 0.01", 0] for j in range(NB + 1)], "tile", MID, turn=[0, "90 + (i + 0.5) * 360 / faces", 0], count="faces"),
     *[sweep(rect(0.02, 0.045, 0, 0.02), [[f"min({x} * hf, hf * ({poly_pt(j)[0]}) - 0.02)" if x > 0 else f"max({x} * hf, 0.02 - hf * ({poly_pt(j)[0]}))", f"yo + hr * ({poly_pt(j)[1]})", f"ap * ({poly_pt(j)[0]})"] for j in range(m)], "tile", NEAR, turn=[0, "i * 360 / faces", 0], count="cover == 1 ? faces : 0") for x, m in ((0.0001, NB + 1), (0.5, 5), (-0.5, 5))],
     # below: a board along the eaves, a ceiling of boards, rafters, the ring that lies on the posts or the wall
     lbox("2 * hf - 0.03", 0.15, 0.03, 0, "yo - 0.14", "ap - 0.03", "i * 360 / faces", "wood", ALL, count="faces"), lbox("2 * hw_ + 0.06", "0.24", 0.16, 0, 0, "aw - 0.08", "i * 360 / faces", "wood", ALL, count="faces", round=0.006),
     sheet(0.015, [["hf - 0.02", "yo - 0.05", "ap - 0.05"], ["-hf + 0.02", "yo - 0.05", "ap - 0.05"], ["-hw_ * 0.8", "yo - 0.05 + hc", "aw * 0.8"], ["hw_ * 0.8", "yo - 0.05 + hc", "aw * 0.8"]], [0, 0, 0], "wood", MID, turn=[0, "i * 360 / faces", 0], count="faces"),
     sheet(0.015, [["hw_ * 0.8", "yo - 0.05 + hc", "aw * 0.8"], ["-hw_ * 0.8", "yo - 0.05 + hc", "aw * 0.8"], ["-hw_ * 0.05", "yo + hr * 0.4", "aw * 0.05"], ["hw_ * 0.05", "yo + hr * 0.4", "aw * 0.05"]], [0, 0, 0], "wood", NEAR, turn=[0, "i * 360 / faces", 0], count="faces"),
     sweep(rect(0.07, 0.1), [["-re + 0.08", "yo - 0.12", 0], ["-rw * 0.8", "yo - 0.12 + hc", 0], ["-0.05", "yo + hr * 0.4 - 0.07", 0]], "wood", MID, turn=[0, "90 + (i + 0.5) * 360 / faces", 0], count="faces"),
     prism(0.02, [["x_ - sw_ / 2 + 0.004", "yo - 0.13"], ["x_ - sw_ / 2 + 0.004", "yo - 0.2"], ["x_ - sw_ * 0.3", "yo - 0.24"], ["x_", "yo - 0.3"], ["x_ + sw_ * 0.3", "yo - 0.24"], ["x_ + sw_ / 2 - 0.004", "yo - 0.2"], ["x_ + sw_ / 2 - 0.004", "yo - 0.13"]], ["(ap - 0.03) * sin(yaw)", 0, "(ap - 0.03) * cos(yaw)"], "wood", NEAR, let=dict(yaw="floor(i / ns_) * 360 / faces", sw_="(2 * hf - 0.04) / ns_", x_="-hf + 0.02 + sw_ * (i % ns_ + 0.5)"), count="valance ? faces * ns_ : 0", turn=[0, "yaw", 0]),
     # the top
     lathe([[0, -0.06], ["0.2 * sc", -0.04], ["0.16 * sc", "0.05 * sc"], ["0.06 * sc", "0.12 * sc"], ["0.05 * sc", "0.2 * sc"], ["0.13 * sc", "0.27 * sc"], ["0.15 * sc", "0.36 * sc"], ["0.1 * sc", "0.46 * sc"], ["0.03 * sc", "0.56 * sc"], [0, "0.95 * sc"]], [0, "h - 0.05", 0], "metal", MID, when="top == 0"), cyl("0.12 * sc", "0.5 * sc", [0, "h - 0.05", 0], "metal", FAR, when="top == 0", top="0.02 * sc"),
     when_("top == 1", [disc_("lr * 1.12", "lr * 0.9", [0, "ly - lr * 0.5", 0], "wood", ALL), disc_("lr * 0.86", "lr * 1.7", [0, "ly + 0.08", 0], "glass_smoke", ALL), disc_("lr * 1.15", 0.08, [0, "ly + 0.08 + lr * 1.7", 0], "wood", ALL), box("lr * 0.16", "lr * 1.7", "lr * 0.16", ["lr * 0.9 * cos(i * 45)", "ly + 0.08", "lr * 0.9 * sin(i * 45)"], "wood", MID, count=8, turn=[0, "-i * 45", 0]), cyl("lr * 1.3", "lr * 0.9", [0, "ly + 0.16 + lr * 1.7", 0], "tile", ALL, top="0.03"), lathe([[0, 0], ["0.09 * sc", "0.05 * sc"], ["0.09 * sc", "0.14 * sc"], ["0.02 * sc", "0.24 * sc"], [0, "0.45 * sc"]], [0, "ly + 0.12 + lr * 2.6", 0], "metal", MID)])],
    dict(re="w / 2 + eave", rw="w / 2", ap="re * cos(180 / faces)", hf="re * sin(180 / faces)", aw="rw * cos(180 / faces)", hw_="rw * sin(180 / faces)", yo="0.32", hr="h - yo", sc="clamp(w / 6, 0.7, 2)", hc="hr * (form == 1 ? 0.5 : 0.7) * (1 - 0.8 * rw / re)", ns_="max(3, min(floor(230 / faces), round(2 * hf / 0.22)))", lr="clamp(w * 0.09, 0.25, 1.2)", ly="h - hr * (form == 0 ? lr / re : form == 1 ? 2 * lr / re : 0.3) - 0.1", ht="top == 0 ? 0.9 * sc : max(0, ly + 0.12 + lr * 2.6 + 0.45 * sc - h)"),
    over=0.25, loose=True, facts=[fact("area", "Área coberta", "Covered area", "faces * ap * hf", "m2")])

# ------------------------------------------------------------------ a raised strip of windows along the ridge
def plate(z1, y1, z2, y2, half, m, t=0.05, lv=ALL, x=None, **k):
    """A flat slope from its eaves (z1, y1) up to (z2, y2), on both sides."""
    let = dict(s="i % 2 == 0 ? 1 : -1", l_=f"sqrt((({z1}) - ({z2})) * (({z1}) - ({z2})) + (({y2}) - ({y1})) * (({y2}) - ({y1})))", lean=f"atan2(({y2}) - ({y1}), ({z1}) - ({z2}))")
    return prism(t, [[f"-({half})", 0], [half, 0], [half, "l_"], [f"-({half})", "l_"]], [x or 0, f"({y1}) - ({t}) / 2 * cos(lean)", f"s * (({z1}) - ({t}) / 2 * sin(lean))"], m, lv, let=let, count=2, turn=["lean - 90", "i % 2 == 0 ? 0 : 180", 0], fit=True, **k)


WX_ = dict(ws="i % 2 == 0 ? 1 : -1", wx="-ww / 2 + 0.03 + (ww - 0.06) * (floor(i / 2) + 0.5) / nw")
disc_ends = lambda r_, t, m: prism(t, circle(r_, 10, 0, "oy"), [f"{ends} * (ww / 2 + (ends_ == 0 ? 0.121 : -0.06))", 0, 0], m, MID, count=2, turn=[0, 90, 0])
COPE = [["d / 2 + 0.03", "ys(d / 2) + 0.24"], ["mz + 0.132", "ys(mz) + 0.25"], ["mz + 0.132", "yt + 0.3"], ["0", "h + 0.21"], ["-(mz + 0.132)", "yt + 0.3"], ["-(mz + 0.132)", "ys(mz) + 0.25"], ["-(d / 2 + 0.03)", "ys(d / 2) + 0.24"]]
member = lambda pts, a=0.07, b=0.07, lv=NEAR, m="steel_": sweep(rect(a, b), pts, m, lv, ["-w / 2 + 0.25 + (w - 0.5) * i / nf", 0, 0], count="nf + 1")
both = lambda pts, *a, **k: [member([[0, y, f"{s}({z})"] for z, y in pts], *a, **k) for s in ("", "-")]
MON_WALL = [["-d / 2", 0], ["d / 2", 0], ["d / 2", "ys(d / 2) + up_"], ["mz + up_ * 0.6", "ys(mz) + up_"], ["mz + up_ * 0.6", "yt + 0.06 + up_"], [0, "h - 0.03 + up_"], ["-mz - up_ * 0.6", "yt + 0.06 + up_"], ["-mz - up_ * 0.6", "ys(mz) + up_"], ["-d / 2", "ys(d / 2) + up_"]]
monitor = recipe("roof_monitor", "Monitor roof", M + "monitor a quarter to a third of the span wide, 1 to 2.50 m high, trusses every 3 to 6 m, slope of 10 to 25 degrees (factories, stations, warehouses)", ["ww", "h", "dd"],
    [W(9, 4, 60), D(8, 4, 30), H(3.4, 1.9, 9), ratio("wide", "Largura do lanternim", "Width of the monitor", 0.35, 0.2, 0.6), length("mh", "Altura das janelas", "Height of the windows", 1.0, 0.5, 2.5, step=0.05), choice("side", "Lados do lanternim", "Sides of the monitor", "glass", ("glass", "Vidros que abrem", "Opening lights"), ("louvre", "Venezianas", "Louvres")), choice("ends_", "Pontas", "Ends", "brick", ("brick", "Parede de tijolo", "Brick wall"), ("sheet", "Chapa", "Metal sheet"), ("open", "Abertas", "Open")), EAVE(0.4, 0.1, 1.2), stuff("tile", "Telhas", "Covering", "sheet_grey", "sheet roofing metal"), WALL("brick_red", "Paredes das pontas", "End walls", when="ends_ == 0"), METAL("bridge_green", "Tesouras e caixilhos", "Trusses and glazing bars", "steel_")],
    [plate("bo", "y0", "mz - 0.02", "ys(mz - 0.02)", "ww / 2", "tile"), plate("mz + 0.3", "yt - 0.3 * tp + 0.06", "0", "yt + 0.06 + mz * tp", "ww / 2", "tile"),
     sweep([["-0.22", "-0.22 * tp - 0.015"], ["0", "-0.015"], ["0.22", "-0.22 * tp - 0.015"], ["0.22", "-0.22 * tp + 0.012"], ["0", "0.02"], ["-0.22", "-0.22 * tp + 0.012"]], [["-ww / 2", "yt + 0.07 + mz * tp", 0], ["ww / 2", "yt + 0.07 + mz * tp", 0]], "tile", ALL),
     box("ww", 0.1, 0.09, [0, "ys(mz) - 0.02", f"{sg} * (mz + 0.02)"], "steel_", ALL, count=2), box("ww", 0.09, 0.08, [0, "yt - 0.09", f"{sg} * mz"], "steel_", ALL, count=2), box("ww", 0.1, 0.02, [0, "y0 - 0.1", f"{sg} * (bo - 0.012)"], "steel_", ALL, count=2),
     box("ww", 0.1, 0.02, [0, "yt - 0.3 * tp - 0.04", f"{sg} * (mz + 0.29)"], "steel_", ALL, count=2),
     box(0.05, "gh - 0.02", 0.07, ["-ww / 2 + 0.03 + (ww - 0.06) * floor(i / 2) / nw", "gy", f"(i % 2 == 0 ? 1 : -1) * mz"], "steel_", MID, count="2 * nw + 2", hide="top bottom", grain="y"),
     when_("side == 0", [box("gw", "gh - 0.03", 0.008, ["wx", "gy + 0.01", "ws * (mz + 0.015)"], "glass_smoke", MID, let=WX_, count="2 * nw", moves="vent"), box("ww - 0.06", "gh", 0.03, [0, "gy", f"{sg} * mz"], "glass_smoke", FAR, count=2, hide="top bottom left right"), *[box(a, b, 0.035, [f"wx + {x}", y, "ws * (mz + 0.015)"], "steel_", MID, let=WX_, count="2 * nw", moves="vent") for a, b, x, y in (("gw", 0.035, "0", "gy + 0.005"), ("gw", 0.035, "0", "gy + gh - 0.05"), (0.03, "gh - 0.04", "gw / 2 - 0.015", "gy + 0.005"), (0.03, "gh - 0.04", "0.015 - gw / 2", "gy + 0.005"), (0.02, "gh - 0.04", "0", "gy + 0.005"))]]),
     when_("side == 1", [box("ww - 0.06", 0.016, "gh / nl_ * 1.25", [0, "gy + gh * (floor(i / 2) + 0.5) / nl_", "(i % 2 == 0 ? 1 : -1) * (mz + 0.01)"], "steel_", MID, count="2 * nl_", turn=["(i % 2 == 0 ? 1 : -1) * 38", 0, 0]), box("ww - 0.06", "gh", 0.02, [0, "gy", f"{sg} * (mz - 0.02)"], "shadow_gap", FAR, count=2)]) ,
     # the trusses, and the purlins they carry
     both([["d / 2 - 0.1", "ys(d / 2 - 0.1) - 0.24"], ["mz", "ys(mz) - 0.24"], ["0.02", "ys(0) - 0.24"]], 0.09, 0.11, MID), member([[0, 0.09, "-d / 2 + 0.1"], [0, 0.09, "d / 2 - 0.1"]], 0.09, 0.1, MID), both([["mz", "ys(mz) - 0.2"], ["mz", "yt - 0.05"], ["0.02", "yt + mz * tp - 0.05"]]), member([[0, "ys(mz) - 0.2", "-mz"], [0, "ys(mz) - 0.2", "mz"]]),
     both([["mz", "0.1"], ["mz", "ys(mz) - 0.25"]], 0.05, 0.05), both([["(mz + d / 2) / 2", "ys((mz + d / 2) / 2) - 0.26"], ["mz", "0.12"]], 0.05, 0.05), both([["(mz + d / 2) / 2", "0.1"], ["(mz + d / 2) / 2", "ys((mz + d / 2) / 2) - 0.26"]], 0.05, 0.05), both([["mz", "ys(mz) - 0.26"], ["0.02", "0.12"]], 0.05, 0.05), both([["d / 2 - 0.14", 0], ["d / 2 - 0.14", "0.2"]], 0.2, 0.16),
     box("ww - 0.06", 0.1, 0.05, [0, "ys(z_) - 0.155", "(i % 2 == 0 ? 1 : -1) * z_"], "steel_", NEAR, let=dict(z_="mz + 0.12 + (bo - mz - 0.35) * floor(i / 2) / (np - 1)"), count="2 * np"),
     # the ends
     *[prism(tk, [[a, b.replace("up_", u) if isinstance(b, str) else b] if not isinstance(a, str) else [a.replace("up_", u), b.replace("up_", u) if isinstance(b, str) else b] for a, b in MON_WALL], [f"{ends} * ({x})", 0, 0], m, ALL, count=f"ends_ == {k} ? 2 : 0", turn=[0, 90, 0], joined=True, holes=[circle("or_", 10, 0, "oy")]) for k, u, m, tk, x in ((0, "0.22", "body", 0.24, "ww / 2 + 0.121"), (1, "(-0.06)", "tile", 0.04, "ww / 2 - 0.06"))],
     when_("ends_ < 2", [disc_ends("or_ - 0.01", 0.01, "glass_smoke"), sweep(rect(0.06, "ends_ == 0 ? 0.3 : 0.1"), [[0, f"oy + or_ * {math.sin(math.radians(36 * j)):.4f}", f"or_ * {math.cos(math.radians(36 * j)):.4f}"] for j in range(11)], "steel_", MID, [f"{ends} * (ww / 2 + (ends_ == 0 ? 0.121 : -0.06))", 0, 0], count=2), box(0.03, "2 * or_", 0.03, [f"{ends} * (ww / 2 + (ends_ == 0 ? 0.121 : -0.06))", "oy - or_", 0], "steel_", MID, count=2), box(0.03, 0.03, "2 * or_", [f"{ends} * (ww / 2 + (ends_ == 0 ? 0.121 : -0.06))", "oy - 0.015", 0], "steel_", MID, count=2)]),
     when_("ends_ == 0", [sweep(rect(0.34, 0.07), [[0, y, z] for z, y in COPE], "concrete_fair", MID, [f"{ends} * (ww / 2 + 0.121)", 0, 0], count=2)])],
    dict(ww="w", bo="d / 2 + eave", dd="d + 2 * eave", mz="wide * d / 2", y0="0.42", mw_="max(0.45, min(mh, h - y0 - 0.12 - 0.12 * bo))", tp="(h - 0.1 - y0 - mw_) / bo", yt="ys(mz) + mw_", gy="ys(mz) + 0.08", gh="mw_ - 0.17", nw="max(2, min(22, round(ww / 1.1)))", gw="(ww - 0.06) / nw - 0.055", nf="max(1, min(14, round((w - 0.5) / 4)))", np="max(2, round((bo - mz) / 1.3) + 1)", nl_="max(3, round(gh / 0.13))", or_="clamp(h * 0.09, 0.2, 0.7)", oy="ys(mz) * 0.72 + 0.05"),
    over=1, loose=True, moving=[dict(id="vent", name=two("Janelas do lanternim", "Monitor lights"), kind="hinge", axis=[1, 0, 0], at=[0, "gy + gh - 0.02", "(i % 2 == 0 ? 1 : -1) * (mz + 0.015)"], open="(i % 2 == 0 ? -1 : 1) * 38", seconds=1.6, each="2 * nw", when="side == 0")], facts=[fact("slope", "Inclinação", "Slope", "tp * 100", "%"), fact("trusses", "Tesouras", "Trusses", "nf + 1")])
monitor = eval(re.sub(r"ys\(((?:[^()]|\([^()]*\))*)\)", r"(y0 + (bo - (\1)) * tp)", repr(monitor)))
held(monitor, "h", "max(h, 1.1 + 0.13 * (d / 2 + eave))")

# ------------------------------------------------------------------ ridges that rise into horns: cloth hung between its points
# The roof is a set of saddles. Number 0 is the one in the middle, with a horn at each end; the next ones, right and left, come out from under it, a step higher, and rise
# to a horn of their own. On a saddle `t` goes from its low inner end (0) to the horn (1), `v` from the eaves (0) to the ridge (1). Ridge and verge run together at t = 1:
# the ridge climbs ever steeper, the breadth goes faster than the height, and what is left at the top is a spike as thick as an arm.
def saddle_(k):
    return dict(kk=k, X="xr0 + kk * dxs", x0="kk == 0 ? 0 : X - dxs - lean_ - 0.4", yv="kk == 0 ? yv0 : kk == 1 ? yv0 + hh_ * ka - sink_ : yv0 + hh_ * (ka + kb) - 2 * sink_", in_="kk == 0 ? 0 : 0.36", dk="bb * pow(0.9, kk)", ye_="y0 + step_ * kk")


climb = lambda t: f"(horned ? 0.5 * pow({t}, 2.6) + 0.5 * pow({t}, 12) : pow({t}, 2.2))"
ridge_y = lambda t: f"(yv + hh_ * {climb(t)})"
eaves_y = lambda t: f"(ye_ + re_ * pow({t}, 2.6))"
half_z = lambda t, v: f"(dk * (1 - taper_ * pow({t}, 3)) * (1 - {v}) * (1 - 0.25 * {v}) * (1 - 0.97 * horned * pow({t}, 3) * pow({v}, 2.2)) + er * (0.8 - 0.4 * horned * pow({t}, 6)))"
inner = lambda v: f"(x0 + in_ * pow(1 - {v}, 3))"  # where a saddle begins
long_x = lambda t, v: f"({inner(v)} + (X - lean_ * pow(1 - {v}, 1.6) - {inner(v)}) * ({t}))"
high_y = lambda t, v: f"({eaves_y(t)} + ({ridge_y(t)} - {eaves_y(t)}) * {v})"
T_HALF = (0, 0.24, 0.45, 0.62, 0.75, 0.84, 0.905, 0.95, 0.98, 1)
LAYERS = [(0, 0.3, 0.15)]  # where the fringe hangs, and how far the coat stands out there


def uneven(t, v, sx, side):
    """How far the coat stands out here or sinks in, in metres: up to about 5 cm, nothing at the ridge, the verge and the horn."""
    wave = 0.5 * math.sin(9.3 * t * sx + 13 * v + 2.1 * side) + 0.35 * math.sin(21 * t - 8 * v * sx + 0.7 * side) + 0.3 * math.sin(5 * t + 23 * v + sx)
    return 0.05 * wave * (1 - t ** 3) * min(1, 5 * (1 - v)) * min(1, 0.35 + 4 * v)


def net(ts, vs, k, whole, lifts=None, sides=(1, -1), over=True, rough=False):
    """The points of a saddle, row over row from the eaves of the first side; with `over` it goes on across the ridge. `lifts`: how far each row stands out."""
    columns = [(-1, t) for t in reversed(ts[1:])] + [(1, t) for t in ts] if whole else [(1, t) for t in ts]
    let = {**saddle_(k)}
    for c, t in enumerate(ts):
        let |= {f"R{c}": ridge_y(t), f"E{c}": eaves_y(t), f"D{c}": f"dk * (1 - taper_ * {t ** 3:.4f})", f"H{c}": f"0.97 * horned * {t ** 3:.4f}", f"N{c}": f"er * (0.8 - 0.4 * horned * {t ** 6:.4f})"}
    if sides[0] < 0:
        columns = columns[::-1]
    path = []
    for row, (side, v) in enumerate([(sides[0], v) for v in vs] + ([(sides[1], v) for v in vs[-2::-1]] if over else [])):
        for sx, t in columns:
            c, u, up = ts.index(t), 1 - v, lifts[row] * (1 - t ** 6) if lifts else 0
            up = round(up + 0.15 * max(0, 1 - v / 0.34) ** 1.6 * (1 - t ** 6) + uneven(t, v, sx, side), 4) if rough else up
            path.append([f"{sx} * (x0 + in_ * {u ** 3:.4f} + (X - lean_ * {u ** 1.6:.4f} - x0 - in_ * {u ** 3:.4f}) * {t})", f"E{c} + (R{c} - E{c}) * {v}" + (f" + {up * 0.75:.4f}" if up else ""), f"{side} * (D{c} * {u * (1 - 0.25 * v):.4f} * (1 - H{c} * {v ** 2.2:.4f}) + N{c}" + (f" + {up * 0.65:.4f}" if up else "") + ")" if u else 0])
    return let, len(columns), path


def cloth(ts, vs, k, thick, lv, count_, whole=False, m="tile", **more):
    let, across, path = net(ts, vs, k, whole)
    return shell(across, path, thick, [0, 0, 0], m, lv, let=let, count=count_, turn=None if whole else [0, "i % 2 * 180", 0], **more)


BOTH = "1 + floor(i / 2)"


MOSS = ("palm_moss_1", "palm_moss_2", "palm_moss_3", "palm_moss_4", "tile")  # from the eaves up; the same strands in every picture, so that nothing shows where one ends
BANDS = [(0, 0.05, 0.1), (0.1, 0.24), (0.24, 0.42), (0.42, 0.62), (0.62, 0.76, 0.9, 1)]
T_IN, T_OUT = (0, 0.12, 0.24), (0.24, 0.45, 0.62, 0.75, 0.84, 0.905, 0.95, 0.98, 1)


def coat_of(bands, inner_, outer_, whole_, lv, steps, when, thick="1.25 * er", plain=False):
    """The fibre over all the roof. `inner_`: the columns of an outer saddle that lie in the valley beside the next one: moss climbs one band higher there."""
    parts = []
    for n_, vs in enumerate(bands):
        bare = dict(steps=steps, grain="z", fit=True, hide=["back"] + (["left", "right"] if lv == NEAR else []) + ["top"] + (["bottom"] if n_ else []))  # `fit`: the picture lies where the roof lies, so that the strands run on from band to band
        m = lambda up: "tile" if plain else MOSS[max(0, min(len(MOSS) - 1, n_ * (len(MOSS) // len(bands)) - up))]  # noqa: B023,E731
        let, across, path = net(whole_, vs, "0", True, over=False, rough=True)
        parts.append(shell(across, path, 0.14 if n_ == 0 else thick, [0, 0, 0], m(0), lv, let=let, turn=[0, "i * 180", 0], count=2, when=when, **bare))
        for ts, up in ((inner_, 1), (outer_, 0)) if inner_ else ((outer_, 0),):
            for sd in (1, -1):
                let, across, path = net(ts, vs, BOTH, False, sides=(sd, sd), over=False, rough=True)
                parts.append(shell(across, path, 0.14 if n_ == 0 else thick, [0, 0, 0], m(up), lv, let=let, turn=[0, "i % 2 * 180", 0], count="2 * (pairs_ - 1)", when=when, **bare))
    return parts


def fringe(n_, m, k, count_, per, long_, slant, out=0.0, seed=0, when=None):
    v = LAYERS[n_][0]
    let = {"per_": per, **saddle_(k), "it": "i % (4 * per_)", "e_": "it % 2 == 0 ? 1 : -1", "sd": "floor(it / 2) % 2 == 0 ? 1 : -1", "t": f"(floor(it / 4) + 0.5 + 0.3 * (rand(i * 7 + {seed}) - 0.5)) / per_ * tmax_", "wide_": f"({long_x('tmax_', v)} - x0) / per_ * 1.6", "slope_": f"atan2({high_y('t', v + 0.12)} - {high_y('t', v)}, {half_z('t', v)} - {half_z('t', v + 0.12)})",
           "roll": f"e_ * atan2({high_y('(t + 0.02)', v)} - {high_y('(t - 0.02)', v)}, {long_x('(t + 0.02)', v)} - {long_x('(t - 0.02)', v)})"}
    lift, up = LAYERS[n_][2], "0" if n_ == 0 else f"(0.045 + 0.03 * rand(i * 7 + {seed + 4}))"
    vu = v if n_ == 0 else f"({v} + {up})"
    return part("card", m, NEAR, [f"e_ * {long_x('t', vu)}", f"{high_y('t', vu)} + {lift * (0.45 if n_ == 0 else 0.8) + (0 if n_ == 0 else 0.03):.4f}", f"sd * ({half_z('t', vu)} + {lift * (0.4 if n_ == 0 else 0.7) + out:.4f})"], size=["wide_", f"{long_} * (0.86 + 0.28 * rand(i * 7 + {seed + 1}))"], let=let,
                turn=[f"90 - ({slant}) - 7 * (rand(i * 7 + {seed + 2}) - 0.5)", "sd > 0 ? 0 : 180", f"180 + roll + 14 * (rand(i * 7 + {seed + 3}) - 0.5)"], picture="palm_fringe", fit=True, count=count_, when=when)


END_ = {**saddle_("pairs_ - 1"), "xw": "X - lean_ - 0.45"}  # the gable stands under the outermost saddle, `xw` from the middle
at_wall = lambda v: f"clamp((xw - {inner(v)}) / max(0.1, X - lean_ * pow(1 - {v}, 1.6) - {inner(v)}), 0, 1)"
ENDS_AT = f"kk == nh_ ? (X - lean_ - 0.4 - {inner(0)}) / max(0.1, X - lean_ - {inner(0)}) : 1"
WALL_V = (0.02, 0.2, 0.4, 0.6, 0.8, 0.93)
VERGE_V = (0, 0.11, 0.22, 0.33, 0.44, 0.55, 0.65, 0.74, 0.82, 0.89, 0.95, 1)  # the same for the verge and for the lining that ends in it, so that they never part
RINGS_ = [(1.02, -0.17), (0.98, -0.06), (0.74, 0.04), (0.34, 0.1), (0.16, 0.13)] + [q for y, r in ((0.17, 0.46), (0.27, 0.42), (0.37, 0.37), (0.47, 0.32), (0.57, 0.28), (0.66, 0.24)) for q in ((r * 0.6, y), (r, y + 0.022), (r * 0.6, y + 0.044), (0.13, y + 0.055))] + [(0.1, 0.8), (0.22, 0.84), (0.16, 0.88), (0, 1.0)]  # breadths in shares of `er`
FINE = (0, 0.3, 0.5, 0.66, 0.79, 0.9, 1)
STEM = [(k / 6 - 0.5, round(-0.37 * math.sin(math.pi * k / 6), 4)) for k in range(7)]  # one swing of the vine across its cell: shares of the cell and of the band's height
CURL = [(0, -0.12)] + [(round(r * math.cos(math.radians(a)), 4), round(0.05 + r / 0.3 * math.sin(math.radians(a)), 4)) for a, r in [(225 + 46 * k, 0.108 - 0.009 * k) for k in range(10)]]  # out of the vine, then round and inwards
ROUNDED = [[0, "-0.018 * cs"], ["0.017 * cs", 0], [0, "0.018 * cs"], ["-0.012 * cs", 0]]
CARVE = {**END_, "rw": "floor(i / 2) < 14 ? 0 : floor(i / 2) < 25 ? 1 : floor(i / 2) < 32 ? 2 : 3", "q_": "floor(i / 2) - (rw == 0 ? 0 : rw == 1 ? 14 : rw == 2 ? 25 : 32)", "nq": "rw == 0 ? 14 : rw == 1 ? 11 : rw == 2 ? 7 : 3", "vv": "0.15 + 0.2 * rw", "tv": at_wall("vv"), "hz_": half_z("tv", "vv") + " - 0.16", "rh_": high_y("tv", "(vv + 0.1)") + " - " + high_y("tv", "(vv - 0.1)"), "bh_": "clamp(rh_ - 0.17, 0.12, 0.66)", "cs": "bh_ / 0.3", "fl_": "q_ % 2 == 0 ? 1 : -1", "fit": "clamp(floor(2 * hz_ / (0.45 * cs)), 0, nq)", "ym": high_y("tv", "vv") + " - 0.13", "cw": "2 * hz_ / max(1, fit)", "zm": "(q_ - (fit - 1) / 2) * cw"}
OUT_ = "q_ < fit"  # those for which there is no room are left out
horn = recipe("roof_horn", "Horned roof", M + "Minangkabau houses of 12 to 30 m with 4 to 6 horns of palm fibre 20 to 30 cm thick, ends 1.5 to 3 m above the middle of the ridge, each outer roof 20 to 50 cm higher than the next; Toraja houses with one ridge like a boat, ends 3 to 5 m out", ["w", "h", "2 * bb"],
    [W(8.4, 5, 32, "Comprimento", "Length"), D(4.6, 3, 12, "Largura", "Width"), H(5.4, 3, 14, "Altura até as pontas", "Height to the tips"), choice("form", "Tradição", "Tradition", "horns", ("horns", "Várias pontas", "Several horns"), ("boat", "Em barco", "Boat-shaped")), count("pairs", "Pares de pontas", "Pairs of horns", 2, 1, 3, "form == 0"), ratio("sweep_", "Quanto as pontas sobem", "How far the tips rise", 0.6, 0.35, 0.7), stuff("tile", "Cobertura", "Covering", "fibre_grey", "straw"), switch("aged", "Musgo e sol", "Moss and sun", True), WOOD("painted_red", "Oitão e testeiras", "Gable and fascia"), stuff("second", "Entalhe e faixas", "Carving and bands", "sign_gold", "paint wood metal"), METAL("tin_old", "Ponteiras", "Tips", when="form == 0")],
    [# the lining, seen from below; over it the fibre in four layers, each with its ragged foot
     cloth(T_HALF, VERGE_V, "0", "0.25 * er", MID, 1, True, "fibre_dark", steps=1, hide=["front", "left", "right", "top", "bottom"]), cloth(T_HALF, VERGE_V, BOTH, "0.25 * er", MID, "2 * (pairs_ - 1)", False, "fibre_dark", steps=1, hide=["front", "left", "right", "top", "bottom"]),
     coat_of(BANDS, T_IN, T_OUT, T_HALF, NEAR, 2, "aged"), coat_of([(0, 0.05, 0.1), (0.1, 0.24, 0.42, 0.62, 0.8, 0.92, 1)], None, T_HALF, T_HALF, NEAR, 2, "!aged", plain=True),
     *[fringe(0, m, k, c, per, long_, slant, out, seed, w_) for m, w_ in ((["fibre_moss", "fibre_moss", "fibre_grey"], "aged"), ("tile", "!aged")) for k, c, per in (("0", "4 * ca", "ca"), ("1 + floor(i / (4 * per_))", "4 * cb * (pairs_ - 1)", "cb")) for long_, slant, out, seed in ((0.27, "(slope_ + 22)", 0.02, 21), (0.24, "82", -0.06, 25))],
     # from farther off: the same, with fewer points
     coat_of([(0, 0.1), (0.1, 0.24), (0.24, 0.42), (0.42, 0.62), (0.62, 0.86, 1)], None, T_HALF, T_HALF, [1, 1], 1, "aged"), coat_of([(0, 0.1), (0.1, 0.42, 0.7, 0.88, 1)], None, T_HALF, T_HALF, [1, 1], 1, "!aged", plain=True),
     *[shell(across, path, "1.3 * er", [0, 0, 0], m, FAR, let=let, turn=[0, way, 0], count=n_, when=w_, steps=1, grain="z", fit=True, hide=["top"] if vs[0] == 0 else ["top", "bottom"]) for vs, moss in (((0, 0.34), "palm_moss_2"), ((0.315, 0.7, 1), "tile")) for m, w_ in ([(moss, "aged"), ("tile", "!aged")] if moss != "tile" else [("tile", None)])
       for k, whole, sides, n_, way in (("0", True, (1, 1), 2, "i * 180"), (BOTH, False, (1, 1), "2 * (pairs_ - 1)", "i % 2 * 180"), (BOTH, False, (-1, -1), "2 * (pairs_ - 1)", "i % 2 * 180")) for let, across, path in [net((0, 0.34, 0.68, 0.88, 1), vs, k, whole, sides=sides, over=False)]],
     # the verges, bound tight and near black, that run together into the spike; small bands of tin on them, no two alike
     *[skin([[f"{long_x('1', v)} - 0.4 * er", f"{high_y('1', v)}" + (" - 0.5 * er" if v < 0.9 else ""), f"{sd} * ({half_z('1', v)} - 0.3 * er)"] for v in VERGE_V], [[f"er * {0.7 - 0.12 * v:.3f}", f"er * {0.7 - 0.12 * v:.3f}"] for v in VERGE_V], [0, 0, 0], "fibre_dark", MID, let=saddle_("floor(i / 2)"), turn=[0, "i % 2 * 180", 0], count="2 * pairs_", steps=1, around=8) for sd in (1, -1)],
     tube(None, [[f"{long_x('1', v)} - 0.4 * er", f"{high_y('1', v)} - 0.5 * er", f"sd * ({half_z('1', v)} - 0.3 * er)"] for v in ("(vq - dv_)", "(vq + dv_)")], [0, 0, 0], "metal", NEAR, points=circle("er * (0.8 - 0.12 * vq)", 8), let={**saddle_("floor(i / 2) % pairs_"), "sd": "floor(i / (2 * pairs_)) % 2 == 0 ? 1 : -1", "vq": "0.07 + 0.2 * floor(i / (4 * pairs_)) + 0.12 * rand(i)", "dv_": "(0.018 + 0.03 * rand(i + 50)) / (hh_ + 1)"}, turn=[0, "i % 2 * 180", 0], count="horned ? 16 * pairs_ : 0"),
     # the points: a slim sheath of tin and small rings one over another
     skin([[0, f"{y} * tip_", 0] for r, y in RINGS_], [[f"{r} * er", f"{r} * er"] for r, y in RINGS_], ["e_ * (X - 0.4 * er)", ridge_y("1"), 0], "metal", NEAR, let={**saddle_("floor(i / 2)"), "e_": "i % 2 == 0 ? -1 : 1"}, count="horned ? 2 * pairs_ : 0", steps=1, around=6, hide="bottom"),
     cyl("0.7 * er", "1.2 * tip_", ["e_ * (X - 0.4 * er)", ridge_y("1") + " - 0.24 * tip_", 0], "metal", FROM_MID, top="0.12 * er", let={**saddle_("floor(i / 2)"), "e_": "i % 2 == 0 ? -1 : 1"}, count="horned ? 2 * pairs_ : 0"),
     # the gable: boards that follow the roof from the plate up, mouldings across, a carved vine between them
     prism(0.09, [["-(" + half_z("T0", 0.02) + " - 0.1)", 0.16], [half_z("T0", 0.02) + " - 0.1", 0.16]] + [[half_z(f"T{c}", v) + " - 0.06", high_y(f"T{c}", v) + " - 0.15"] for c, v in enumerate(WALL_V)] + [[0, high_y("T5", 0.97) + " - 0.3"]] + [["-(" + half_z(f"T{c}", v) + " - 0.06)", high_y(f"T{c}", v) + " - 0.15"] for c, v in reversed(list(enumerate(WALL_V)))], ["(i == 0 ? -1 : 1) * xw", 0, 0], "wood", NEAR, let={**END_, **{f"T{c}": at_wall(v) for c, v in enumerate(WALL_V)}}, turn=[0, 90, 0], count=2, grain="y"),
     prism(0.09, [["-(" + half_z("T0", 0.02) + " - 0.1)", 0.16], [half_z("T0", 0.02) + " - 0.1", 0.16]] + [[half_z(f"T{c}", v) + " - 0.06", high_y(f"T{c}", v) + " - 0.15"] for c, v in enumerate(WALL_V)] + [[0, high_y("T5", 0.97) + " - 0.3"]] + [["-(" + half_z(f"T{c}", v) + " - 0.06)", high_y(f"T{c}", v) + " - 0.15"] for c, v in reversed(list(enumerate(WALL_V)))], ["(i == 0 ? -1 : 1) * xw", 0, 0], "scroll_gable", FROM_MID, let={**END_, **{f"T{c}": at_wall(v) for c, v in enumerate(WALL_V)}}, turn=[0, 90, 0], count=2, grain="y"),
     box(0.07, 0.075, "2 * hz_ - 0.04", ["(i % 2 == 0 ? -1 : 1) * (xw + 0.07)", high_y("tv", "vv") + " - 0.17", 0], "second", MID, let={**END_, "vv": "0.05 + 0.2 * floor(i / 2)", "tv": at_wall("vv"), "hz_": half_z("tv", "vv") + " - 0.04"}, count=8, grain="z"),
     *[box(0.05, 0.03, "2 * hz_ - 0.1", ["(i % 2 == 0 ? -1 : 1) * (xw + 0.06)", high_y("tv", "vv") + f" - 0.17 + {dy}", 0], "wood", NEAR, let={**END_, "vv": "0.05 + 0.2 * floor(i / 2)", "tv": at_wall("vv"), "hz_": half_z("tv", "vv") + " - 0.04"}, count=8, grain="z") for dy in (-0.05, 0.095)],
     # one vine to a band: it swings below one curl and above the next, and each curl grows out of it and rolls up in the bend; between them a leaf
     tube(None, [[f"{x} * cw", f"{y} * bh_ * fl_", 0] for x, y in STEM], ["(i % 2 == 0 ? -1 : 1) * (xw + 0.05)", "ym", "zm"], "second", NEAR, points=ROUNDED, let=CARVE, count="2 * nc_", turn=[0, "i % 2 == 0 ? -90 : 90", 0], when=OUT_),
     tube(None, [[f"{x} * cs" if k else "-0.4 * cw", f"{y} * bh_ * fl_", 0] for k, (x, y) in enumerate(CURL)], ["(i % 2 == 0 ? -1 : 1) * (xw + 0.055)", "ym", "zm"], "second", NEAR, points=ROUNDED, let=CARVE, count="2 * nc_", turn=[0, "i % 2 == 0 ? -90 : 90", 0], when=OUT_),
     skin([[f"{x} * cw", f"{y} * bh_ * fl_", f"{z} * cs"] for x, y, z in ((0.34, -0.26, 0), (0.41, -0.06, 0.02), (0.46, 0.16, 0.028), (0.52, 0.36, 0.012))], [[f"{a} * cs", f"{b} * cs"] for a, b in ((0.008, 0.008), (0.03, 0.013), (0.024, 0.011), (0.003, 0.003))], ["(i % 2 == 0 ? -1 : 1) * (xw + 0.045)", "ym", "zm"], "second", NEAR, let=CARVE, count="2 * nc_", turn=[0, "i % 2 == 0 ? -90 : 90", 0], steps=1, around=6, when=OUT_),
     # the fascia, well back in the shade of the fringe; under the higher roofs the wall goes up with them, in painted panels
     *[sweep(rect(a, f"{b} * gs"), [[f"{sx} * {long_x(t, 0)}", f"{eaves_y(t)} - {dy} * gs", f"{half_z(t, 0)} - 0.3 - {dz}"] for sx, t in ([(-1, f"({u} * tw_)") for u in FINE[:0:-1]] + [(1, f"({u} * tw_)") for u in FINE])], m, MID, let={**saddle_("0"), "tw_": ENDS_AT}, turn=[0, "i * 180", 0], count=2) for a, b, dy, dz, m in ((0.05, 0.2, 0.2, 0.03, "wood"), (0.03, 0.04, 0.2, 0.0, "second"))],
     *[sweep(rect(a, f"{b} * gs"), [[long_x(t, 0), f"{eaves_y(t)} - {dy} * gs", f"sd * ({half_z(t, 0)} - 0.3 - {dz})"] for t in [f"({u} * tw_)" for u in FINE]], m, MID, let={**saddle_("1 + floor(i / 4)"), "tw_": ENDS_AT, "sd": "i % 4 < 2 ? 1 : -1"}, turn=[0, "i % 2 * 180", 0], count="4 * (pairs_ - 1)") for a, b, dy, dz, m in ((0.05, 0.2, 0.2, 0.03, "wood"), (0.03, 0.04, 0.2, 0.0, "second"))],
     box("xo_ - xi_", "ye_ + 0.06", 0.06, ["(i % 2 == 0 ? 1 : -1) * (xi_ + xo_) / 2", 0.1, "(i % 4 < 2 ? 1 : -1) * (d / 2 - 0.06)"], "panels_painted", ALL, let={**saddle_("1 + floor(i / 4)"), "xi_": "X - dxs - lean_ - 0.2", "xo_": "kk == nh_ ? X - lean_ - 0.42 : X - lean_ - 0.2"}, count="4 * nh_", joined=True),
     prism(0.06, [["-xe_", 0.1], ["xe_", 0.1]] + [[f"{sx} * xe_ * {u}", f"{eaves_y(f'(xe_ * {u} / (X - lean_))')} - 0.02"] for sx, u in [(1, 1), (1, 0.88), (1, 0.75), (1, 0.6), (1, 0.45), (1, 0.25), (1, 0), (-1, 0.25), (-1, 0.45), (-1, 0.6), (-1, 0.75), (-1, 0.88), (-1, 1)]], [0, 0, f"{sg} * (d / 2 - 0.06)"], "panels_painted", ALL, let={**saddle_("0"), "xe_": "nh_ > 0 ? X - lean_ - 0.1 : X - lean_ - 0.42"}, count=2, joined=True),
     box(0.03, eaves_y("T0") + " - 0.2", "2 * hz_", ["(i == 0 ? -1 : 1) * (xw + 0.045)", 0.18, 0], "scroll_painted", MID, let={**END_, "T0": at_wall(0.02), "hz_": "min(d / 2 - 0.08, " + half_z("T0", 0.02) + " - 0.12)"}, count=2, when=eaves_y("T0") + " > 0.45", joined=True),
     box(0.13, "ye_ - 0.05", 0.13, ["(i % 2 == 0 ? 1 : -1) * (X - lean_ - (kk == nh_ ? 0.47 : 0.15))", 0.15, "(i % 4 < 2 ? 1 : -1) * (d / 2 - 0.05)"], "fibre_post", MID, let=saddle_("floor(i / 4)"), count="4 * pairs_", grain="y"),
     box("xo_ - xi_", 0.04, 0.03, ["(i % 2 == 0 ? 1 : -1) * (xi_ + xo_) / 2", "i % 8 < 4 ? 0.22 : ye_ - 0.12", "(floor(i / 2) % 2 == 0 ? 1 : -1) * (d / 2 - 0.02)"], "second", NEAR, let={**saddle_("1 + floor(i / 8)"), "xi_": "X - dxs - lean_ - 0.2", "xo_": "kk == nh_ ? X - lean_ - 0.42 : X - lean_ - 0.2"}, count="8 * nh_", grain="x"),
     # from below: rafters, the ridge beam, plates and ties
     sweep(rect("0.07 * gs", "0.08 * gs"), [[long_x("ss", v), f"{high_y('ss', v)} - 0.12 * gs - 0.02 * h", f"sd * {half_z('ss', v)}"] for v in (0.06, 0.32, 0.58, 0.82)], "beam_old", NEAR, let={**saddle_("floor(i / 24)"), "sd": "i % 2 == 0 ? 1 : -1", "ss": "kk == 0 ? (floor(i / 4) % 6) / (horned ? 6.6 : 11) : 0.3 + (floor(i / 4) % 6) / 11"}, turn=[0, "i % 4 < 2 ? 0 : 180", 0], count="24 * pairs_"),
     sweep(rect(0.12, 0.16), [[f"{sx} * {long_x(t, 1)}", f"{ridge_y(t)} - 0.2 - 0.03 * h", 0] for sx, t in ([(-1, u) for u in (0.68, 0.45, 0.25)] + [(1, u) for u in (0, 0.25, 0.45, 0.68)])], "beam_old", MID, let=saddle_("0")),
     box("2 * wl", 0.18, 0.18, [0, 0, f"{sg} * (d / 2 - 0.09)"], "weathered", MID, count=2, grain="x"), box(0.14, 0.18, "d - 0.3", ["wl * (2 * i / nt - 1) * 0.985", 0, 0], "weathered", MID, count="nt + 1", grain="z"), box(0.12, "yv0 - 0.5", 0.12, ["wl * (2 * i / nt - 1) * 0.985", 0.17, 0], "weathered", MID, count="nt + 1", when="abs(2 * i / nt - 1) < 0.99", grain="y")],
    dict(horned="form == 0 ? 1 : 0", gs="clamp(h / 7, 0.55, 1.4)", sink_="0.2 * gs", er="clamp(h * 0.0115, 0.05, 0.12)", pairs_="form == 0 ? min(pairs, max(1, floor(w / 3.6))) : 1", nh_="pairs_ - 1", step_="0.37 * gs", bb="d / 2 + 0.13 * d + 0.12", y0="0.18 + 0.2 * gs", tip_="form == 0 ? clamp(h * 0.14, 0.42, 1.5) : 0.01", dxs="w / 2 * (nh_ > 0 ? 0.92 / (nh_ + 1) : 0.4)", xr0="w / 2 - nh_ * dxs",
         lean_="form == 0 ? min(0.34 * dxs + 0.1, clamp(h * 0.1, 0.3, 1.2)) : w * 0.2", taper_="form == 0 ? 0.03 : 0.3", re_="form == 0 ? 0.02 * h : 0.27 * h", ta_="nh_ > 0 ? max(0.05, (xr0 - lean_ - 0.4) / xr0) : 0", tb_="nh_ > 1 ? dxs / (dxs + lean_ + 0.4) : 0", ka="nh_ > 0 ? 0.5 * pow(ta_, 2.6) + 0.5 * pow(ta_, 12) : 0", kb="nh_ > 1 ? 0.5 * pow(tb_, 2.6) + 0.5 * pow(tb_, 12) : 0",
         top_="h - tip_ - 0.02", yv0="y0 + (top_ - y0) * (1 - sweep_)", hh_="(top_ - yv0 + sink_ * nh_) / (1 + ka + kb)", wl="w / 2 - lean_ - 0.45", nt="max(2, round(w / 3))", nc_="35", tmax_="horned ? 0.84 : 0.5", ca="clamp(round(xr0 / 0.5), 3, 10)", cb="clamp(round((dxs + lean_) / 0.5), 3, 8)"), over=0.75, loose=True, facts=[fact("horns_n", "Pontas", "Horns", "2 * pairs_")])

# ------------------------------------------------------------------ roofs laid over one another, like the leaves of a fan
# Everything is told for the side that looks forward (z > 0) and turned round for the other. `kl` is the layer (0 the longest and lowest), `j` the slope (0 at the ridge),
# `e_` the end. On a gable a place is told by `a`, metres down the slope from its upper edge, and `b`, metres square to it, upwards.
def lay(k, j):
    return dict(kl=k, j=j, ln_="ww / 2 - kl * stepx", yp="ytop - (layers - 1 - kl) * stepy", zi="j == 0 ? 0 : (j == 1 ? b1_ : b2_) * bo - 0.15", zo="(j == 0 ? b1_ : j == 1 ? b2_ : 1) * bo", sj="s0 * (j == 0 ? 1 : j == 1 ? 0.82 : 0.68)",
                yi="yp - (j == 0 ? 0 : j == 1 ? d1_ + st_ - 0.15 * sj : d1_ + d2_ + 2 * st_ - 0.15 * sj)", yo="yi - (zo - zi) * sj", lean="atan2(sj, 1)", lg="(zo - zi) / cos(lean)")


PIECES = "layers * 2 * slopes * 2"  # one to every layer, end, slope and side
EACH = {**lay("floor(i / (4 * slopes))", "floor(i / 4) % slopes"), "e_": "i % 2 == 0 ? -1 : 1"}
TURNED = [0, "floor(i / 2) % 2 * 180", 0]
on_gable = lambda x, a, b: [f"e_ * (ln_ + {x})", f"yi - ({a}) * sin(lean) + ({b}) * cos(lean)", f"zi + ({a}) * cos(lean) + ({b}) * sin(lean)"]
ROWS_OF = {"middle": 6, "ends": 3}  # rows of tiles in one surface
STRETCH = {  # the middle layer from end to end; the others only where they come out from under the next
    "middle": ({**lay("layers - 1", "floor(i / (2 * nc_)) % slopes"), "xa": "-ln_ + 0.1", "xb": "ln_ - 0.1", "nq": "nc_", "q_": "i % nc_"}, "2 * slopes * nc_", [0, "floor(i / nc_) % 2 * 180", 0]),
    "ends": ({**lay("floor(i / (4 * slopes * nw_))", "floor(i / (4 * nw_)) % slopes"), "e_": "floor(i / nw_) % 2 == 0 ? -1 : 1", "xa": "e_ > 0 ? ww / 2 - (kl + 1) * stepx - 0.12 : -(ln_ - 0.1)", "xb": "e_ > 0 ? ln_ - 0.1 : -(ww / 2 - (kl + 1) * stepx - 0.12)", "nq": "nw_", "q_": "i % nw_"}, "(layers - 1) * 4 * slopes * nw_", [0, "floor(i / (2 * nw_)) % 2 * 180", 0])}
WHOLE = {  # the same stretches, each in one piece: what lies under the tiles, and the roof from afar
    "middle": ({**STRETCH["middle"][0], "j": "floor(i / 2) % slopes"}, "2 * slopes", [0, "i % 2 * 180", 0]),
    "ends": ({**STRETCH["ends"][0], "kl": "floor(i / (4 * slopes))", "j": "floor(i / 4) % slopes", "e_": "i % 2 == 0 ? -1 : 1"}, "(layers - 1) * 4 * slopes", [0, "floor(i / 2) % 2 * 180", 0])}


def thai_rows(which):
    """Rows of half-round tiles with the flat ones between them; the leaf that closes each row at the eaves; the red boards and the fascia under them."""
    (let, count_, turn), rows_n = STRETCH[which], ROWS_OF[which]
    let = {**let, "ps": f"(xb - xa) / nq / {rows_n}", "x0": f"xa + q_ * {rows_n} * ps"}
    across = [("x0", 0)] + [(f"x0 + {r + 0.5} * ps + {x} * rr", y) for r in range(rows_n) for x, y in ((-1, 0), (-0.72, 0.7), (0, 1), (0.72, 0.7), (1, 0))] + [(f"x0 + {rows_n} * ps", 0)]
    tiles_ = [[x, f"{y} + {h} * 1.25 * rr" if h else y, z] for y, z in (("yo", "zo + 0.02"), ("yi", "zi")) for x, h in across]
    leaf = [(-0.5, 0.0, 0), (-0.25, 0.64, 0.018), (0, 1.12, 0.036), (0.25, 0.64, 0.018), (0.5, 0.0, 0)]  # a leaf with a drawn-up tip
    points = [(f"x0 + ({r + 0.5} + {0.74 * x:.3f}) * ps", h, z) for r in range(rows_n) for x, h, z in leaf]
    one, n_, way = WHOLE[which]
    sd = "i % 2 == 0 ? 1 : -1" if which == "middle" else "floor(i / 2) % 2 == 0 ? 1 : -1"
    whole = [["xa", "yo", "zo + 0.02"], ["xb", "yo", "zo + 0.02"], ["xa", "yi", "zi"], ["xb", "yi", "zi"]]
    under = [[x, f"{y} - 0.075", z] for x, y, z in whole]
    bare = ["left", "right", "top", "bottom"]
    return [shell(len(across), tiles_, 0.03, [0, 0, 0], "tile", MID, let=let, count=count_, turn=turn, steps=1, hide=["back", *bare], grain="y", fit=True),
            shell(len(points), [[x, "yo - 0.07", f"zo + 0.035 + {z}"] for x, _, z in points] + [[x, f"yo - 0.06 + {h} * lh_", f"zo + 0.035 + {z} + {h} * 0.02"] for x, h, z in points], 0.012, [0, 0, 0], "tile_end", NEAR, let=let, count=count_, turn=turn, steps=1, flat=True, hide=["back", *bare]),
            *[shell(2, [[x, y, "zo + 0.026"] for y in ("yo - 0.075", top_) for x in ("xa", "xb")], 0.01, [0, 0, 0], "tile_end", lv_, let=one, count=n_, turn=way, steps=1, flat=True, hide=["back", *bare]) for lv_, top_ in ((NEAR, "yo + 0.03"), ([1, 1], "yo + 0.085"))],
            shell(2, whole, 0.09, [0, 0, 0], "tile_end", FAR, let=one, count=n_, turn=way, steps=1, hide=["back", "left", "right", "top"], grain="y"),
            shell(2, under, 0.02, [0, 0, 0], "wood", ALL, let=one, count=n_, turn=way, steps=1, hide=["front", *bare]),
            box("xb - xa", 0.17, 0.045, [f"({sd}) * (xa + xb) / 2", "yo - 0.235", f"({sd}) * (zo - 0.02)"], "wood", ALL, let=one, count=n_, turn=way, grain="x", hide="top left right"), box("xb - xa", 0.025, 0.02, [f"({sd}) * (xa + xb) / 2", "yo - 0.17", f"({sd}) * (zo + 0.008)"], "gold", NEAR, let=one, count=n_, turn=way, hide="back left right", grain="x")]


# the board of a gable: straight above, then it winds like a serpent; below each slope it rears up in flames
# The gilded board, in shares of `fl`: (along the slope, up from its line, half the width). A flat band, broad on the flanks of each wave and narrow at the turns: on the upper slope it runs
# straight and lets its tail hang in a round hook, then two waves follow, each from a block of its own; on the lower slopes a short tail and one wave.
TAIL = [(0, -0.12, 0.1), (1.15, -0.12, 0.11), (1.38, -0.15, 0.12), (1.56, -0.26, 0.13), (1.69, -0.4, 0.12), (1.8, -0.52, 0.1), (1.92, -0.585, 0.085), (2.03, -0.57, 0.065), (2.09, -0.5, 0.035)]
SHORT = [(0, -0.12, 0.1), (0.2, -0.12, 0.105), (0.34, -0.2, 0.115), (0.42, -0.33, 0.11), (0.5, -0.44, 0.09), (0.6, -0.47, 0.065), (0.66, -0.41, 0.035)]
WAVE = [(0, -0.33, 0.085), (0.07, -0.2, 0.09), (0.16, -0.07, 0.1), (0.29, -0.05, 0.11), (0.4, -0.16, 0.13), (0.49, -0.32, 0.135), (0.6, -0.43, 0.12), (0.72, -0.43, 0.105), (0.8, -0.35, 0.095)]
UPPER, LOWER, FINS_TO = 3.45, 1.3, 0.2  # how long those slopes are, and the straight line up to which the fins reach
UPPER_WAVES, LOWER_WAVES, FIN = (1.8, 2.6), (0.5,), 0.086  # where the waves begin; how far apart the fins stand


def rounded(line, many):
    """The same line through the same points, drawn as a curve and kept at the `many` points that tell most of it."""
    fine = []
    for a, b, c, d in zip([line[0], *line], line, line[1:], [*line[2:], line[-1]]):
        fine += [tuple(0.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - o) * t * t + (3 * q - p - 3 * r + o) * t ** 3) for p, q, r, o in zip(a, b, c, d)) for t in (0, 0.2, 0.4, 0.6, 0.8)]
    fine.append(line[-1])
    kept = [0, len(fine) - 1]
    while len(kept) < many:
        worst = (0, None)
        for i, j in zip(kept, kept[1:]):
            (x0, y0, _), (x1, y1, _) = fine[i], fine[j]
            for k in range(i + 1, j):
                off = abs((fine[k][0] - x0) * (y1 - y0) - (fine[k][1] - y0) * (x1 - x0)) / max(math.hypot(x1 - x0, y1 - y0), 1e-6)
                worst = max(worst, (off, k), key=lambda w: w[0])
        kept = sorted([*kept, worst[1]])
    return [fine[k] for k in kept]


wave_at = lambda u0: [(u0 + u, v, half) for u, v, half in WAVE]
# The inner boards are as deep as the outer one: they are lifted (`dv_`) until their hooks hang just over the tiles of the next roof. `a0_`: where the two boards of a gable meet at the ridge.
WINDS = {**EACH, "dv_": "kl == 0 ? 0 : clamp(0.63 * fl - stepy * cos(lean) + 0.03, 0, 0.42 * fl)", "a0_": "j == 0 ? (0.12 * fl - dv_) * sin(lean) / cos(lean) : 0"}
either = lambda a, b: str(a) if a == b else f"(e_ > 0 ? {b} : {a})"  # noqa: E731  seen from outside the points run down the slope at one end of the roof and up it at the other


def from_outside(rows, long):
    """Rows of (along, up, out) in shares of `fl`, as points of a surface whose front looks outwards at both ends."""
    return [on_gable(f"0.02 + {either(round(p[2], 3), round(o[2], 3))}", f"a0_ + (lg - a0_) * {either(round(p[0] / long, 4), round(o[0] / long, 4))}", f"dv_ + {either(round(p[1], 3), round(o[1], 3))} * fl") for row in rows for p, o in zip(row, row[::-1])]


def serpent(line, long, when):
    side = []
    for n_, (u, v, half) in enumerate(line):
        (u0, v0, _), (u1, v1, _) = line[max(n_ - 1, 0)], line[min(n_ + 1, len(line) - 1)]
        far = math.hypot(u1 - u0, v1 - v0)
        side.append((-(v1 - v0) / far * half, (u1 - u0) / far * half))
    rows = [[(u + k * a, v + k * b, out) for (u, v, _), (a, b) in zip(line, side)] for k, out in ((-1, 0.04), (-0.88, 0.105), (-0.62, 0.062), (0.62, 0.062), (0.88, 0.105), (1, 0.04))]  # flat, with a raised edge
    return shell(len(line), from_outside(rows, long), 0.07, [0, 0, 0], "gold", NEAR, let=WINDS, turn=TURNED, count=PIECES, when=when, steps=1, hide=["back"])


def under(lines, u):
    """How high the serpent lies at `u`: its middle, the higher one where two lie over one another."""
    at = [v0 + (v1 - v0) * (u - u0) / (u1 - u0) for line in lines for (u0, v0, _), (u1, v1, _) in zip(line, line[1:]) if u1 > u0 and u0 <= u <= u1]
    return max(at) if at else -0.12


def comb_of(lines, long, first, last, when, fin=((0.0, 0.8, 0.0), (0.3, 0.97, 0.026), (0.66, 1.0, 0.04), (0.95, 0.87, 0.046))):
    """Fins that lie over one another like feathers, from the serpent up to one straight line, their round tips leaning up the slope."""
    many, foot, tips = round((last - first) / FIN), [], []
    for n_ in range(many):
        for share, high, out in (*fin, *(((1.02, 0.8, 0.0),) if n_ == many - 1 else ())):
            u = v = None
            top = first + (n_ + share) * (last - first) / many
            for k in range(200):  # down along the fin until it meets the serpent
                u, v = top + 0.42 * k * 0.005, FINS_TO - k * 0.005
                if v <= under(lines, min(max(u, 0), long)):
                    break
            foot.append((min(u, long), v, out))
            tips.append((top + 0.042 * (1 - high), FINS_TO - 0.12 * (1 - high), out))
    return shell(len(foot), from_outside([foot, tips], long), 0.022, [0, 0, 0], "gold", NEAR, let=WINDS, turn=TURNED, count=PIECES, when=when, steps=1, flat=True, hide=["left", "right", "bottom"])


# from farther off the whole board is one picture, cut out along its edge (tools/make_roof_textures.py draws it from the lines above); it is seen from both sides
BOARD_LOW, BOARD_HIGH = -0.7, 0.24
far_board = lambda picture, long, when: part("card", "gilt_card", FROM_MID, ["e_ * (ln_ + 0.07)", f"yi - (a0_ + lg) / 2 * sin(lean) + (dv_ + {BOARD_LOW} * fl) * cos(lean)", f"sd_ * (zi + (a0_ + lg) / 2 * cos(lean) + (dv_ + {BOARD_LOW} * fl) * sin(lean))"], size=["lg - a0_", f"{BOARD_HIGH - BOARD_LOW:.2f} * fl"],  # noqa: E731
                                             let={**WINDS, "sd_": "floor(i / 2) % 2 == 0 ? 1 : -1"}, turn=["sd_ * 90", "sd_ * (90 - lean)", 90], picture=picture, count=PIECES, when=when)


def flame_(points, dz=0.0, dy=0.0, lv=NEAR, when="flames", **k):
    """A flame that rises from the end of a board: points (outwards, up, half its breadth, half its thickness), in shares of `fl`."""
    return skin([["e_ * (ln_ + 0.02)", f"yo + dv_ * cos(lean) + {dy + y:.3f} * fl", f"zo + dv_ * sin(lean) + {dz + z:.3f} * fl"] for z, y, _, _ in points], [[f"{t} * fl", f"{b} * fl"] for _, _, b, t in points], [0, 0, 0], "gold", lv, let=WINDS, turn=TURNED, count=PIECES, when=when, steps=1, **k)


TALL_FLAME = [(-0.1, -0.15, 0.06, 0.04), (0.07, -0.15, 0.115, 0.06), (0.2, 0.0, 0.1, 0.055), (0.15, 0.2, 0.075, 0.042), (0.18, 0.39, 0.052, 0.032), (0.27, 0.55, 0.026, 0.02), (0.29, 0.7, 0.003, 0.003)]
LOW_FLAME = [(0, -0.02, 0.075, 0.045), (0.085, 0.1, 0.07, 0.042), (0.05, 0.24, 0.046, 0.03), (0.09, 0.37, 0.022, 0.018), (0.13, 0.46, 0.003, 0.003)]
# the finial: a bulb, a slender neck that leans out, a beak, and a long blade that turns back at the tip: (outwards, up, half its breadth, half its thickness)
FINIAL = [(-0.04, -0.42, 0.075, 0.06), (0, -0.06, 0.085, 0.07), (0.0, 0.08, 0.115, 0.095), (0.0, 0.19, 0.09, 0.075), (0.03, 0.33, 0.052, 0.046), (0.1, 0.48, 0.05, 0.043), (0.16, 0.6, 0.055, 0.04), (0.18, 0.74, 0.04, 0.032), (0.185, 0.95, 0.032, 0.026), (0.165, 1.14, 0.025, 0.02), (0.11, 1.3, 0.016, 0.013), (0.03, 1.4, 0.003, 0.003)]
LAYER_END = {**lay("floor(i / 2)", "0"), "e_": "i % 2 == 0 ? -1 : 1"}
finial_ = lambda points, lv, **k: skin([[f"e_ * (ln_ + 0.02 + {o} * fs)", f"yp + ridge_ + (kl > 0 ? lift_ : 0) + {y} * fs", 0] for o, y, _, _ in points], [[f"{b} * fs", f"{t} * fs"] for _, _, b, t in points], [0, 0, 0], "gold", lv, let=LAYER_END, count="flames ? layers * 2 : 0", **k)
GABLE_AT = {"xg": "w / 2 - 0.3", **lay("0", "0"), "ys_": "yo - 0.13"}  # the wall of the outermost gable; `ys_`: where the straight lines of its field end
WHEEL = {**GABLE_AT, "bw_": "b1_ * bo - 0.22", "ylo_": "ys_ + 0.12", "yhi_": "yp - 0.36", "yw_": "ylo_ + 0.36 * (yhi_ - ylo_)", "wh_": "min((yhi_ - ylo_) * 0.157, bw_ * 0.209) / 0.53"}  # the carved panel, and the wheel that stands in its ring
LOWER_LET = {**GABLE_AT, "dw_": "d / 2 - 0.12"}
LOWER_FIELD = [["-dw_", 0.27], ["-zc_", 0.27], ["zc_", 0.27], ["dw_", 0.27], ["-dw_", "yb_"], ["-zc_", "ys_ - 0.06"], ["zc_", "ys_ - 0.06"], ["dw_", "yb_"]]
OUT2 = "(i == 0 ? -1 : 1)"
under_ = lambda z: f"(({z}) < b1_ * bo ? yp - ({z}) * s0 : ({z}) < b2_ * bo ? yp - d1_ - st_ - (({z}) - b1_ * bo) * s0 * 0.82 : yp - d1_ - d2_ - 2 * st_ - (({z}) - b2_ * bo) * s0 * 0.68)"
LOWER_LET.update({"yb_": "min(" + under_("d / 2") + " - 0.25, ys_ - 0.08)", "zc_": "min(b1_ * bo - 0.05, d / 2 - 0.16)"})
thai = recipe("roof_thai", "Overlapping Thai roof", M + "2 to 4 layers stepping down 30 to 80 cm towards the ends, each slope broken 2 or 3 times, 50 to 60 degrees at the ridge and 30 to 40 at the eaves, half-round glazed tiles every 20 to 28 cm, finials of 1 to 2 m (Thailand, Laos)", ["ww", "h", "2 * bo"],
    [W(8, 4, 40, "Comprimento", "Length"), D(5, 3, 18, "Largura (sem o beiral)", "Width (without eaves)"), H(5.6, 3.6, 18), count("layers", "Camadas", "Layers", 2, 1, 4), count("slopes", "Quebras de cada água", "Breaks in each slope", 3, 2, 3), EAVE(0.8, 0.4, 1.5), switch("flames", "Pontas e chamas", "Finials and flames", True), TILES("asia_orange", kinds="asia"), stuff("tile_end", "Folhas do beiral", "Leaves at the eaves", "asia_orange_plain", "asia_plain"), stuff("trim", "Cumeeiras e bordas", "Ridges and borders", "wall_white", "wall plaster"), stuff("gold", "Douração", "Gilding", "gilt_pale", "metal paint"), WOOD("painted_red", "Vigas e testeiras", "Beams and fascias")],
    [thai_rows("middle"), thai_rows("ends"),
     # white cement: the ridges, that sweep up to their finials, and a border along every gable
     sweep([[-0.13, -0.16], [0.13, -0.16], [0.13, -0.03], [0.09, 0.02], [0.085, 0.14], [0.05, 0.19], [-0.05, 0.19], [-0.085, 0.14], [-0.09, 0.02], [-0.13, -0.03]], [[f"{f} * (ln_ - 0.02)", f"yp + 0.05 + {abs(f) ** 5:.4f} * (ridge_ - 0.16)", 0] for f in (-1, -0.94, -0.82, -0.6, 0.6, 0.82, 0.94, 1)], "trim", MID, let=lay("i", "0"), count="layers"),
     sweep(rect(0.2, 0.36), [[f"{f} * (ln_ - 0.02)", f"yp + 0.05 + {abs(f) ** 5:.4f} * (ridge_ - 0.16)", 0] for f in (-1, -0.8, 0.8, 1)], "trim", FAR, let=lay("i", "0"), count="layers"),
     sweep(rect(0.2, 0.09, 0, 0.03), [["e_ * (ln_ - 0.1)", y, z] for y, z in (("yo + 0.02", "zo + 0.03"), ("yi + 0.02", "zi"))], "trim", MID, let=EACH, turn=TURNED, count=PIECES),
     # the gilded edge of every gable
     serpent([TAIL[0], *rounded(TAIL[1:], 13)], UPPER, "flames && j == 0"), *[serpent(rounded(wave_at(u), 15), UPPER, "flames && j == 0") for u in UPPER_WAVES], serpent(rounded(SHORT, 10), LOWER, "flames && j > 0"), *[serpent(rounded(wave_at(u), 13), LOWER, "flames && j > 0") for u in LOWER_WAVES],
     tube(None, [on_gable(0.03, "0", "-0.03 * fl"), on_gable(0.03, "lg", "-0.03 * fl")], [0, 0, 0], "gold", MID, points=[[-0.05, "-0.16 * fl"], [0.03, "-0.16 * fl"], [0.045, "-0.1 * fl"], [0.02, "-0.07 * fl"], [0.02, "0.06 * fl"], [0.05, "0.09 * fl"], [0.05, "0.15 * fl"], [-0.05, "0.15 * fl"]], let=EACH, turn=TURNED, count=PIECES, when="!flames"),
     shell(2, [on_gable(-0.02, a, b) for b in ("-0.3 * fl", "dv_") for a in (either("a0_", "lg"), either("lg", "a0_"))], 0.03, [0, 0, 0], "wood", ALL, let=WINDS, turn=TURNED, count=PIECES, when="flames && kl > 0", steps=1, flat=True, hide=["back", "left", "right", "top", "bottom"]),
     far_board("gilt_board_upper", UPPER, "flames && j == 0"), far_board("gilt_board_lower", LOWER, "flames && j > 0"),
     shell(2, [on_gable(0.06, a, b) for b in ("-0.2 * fl", "0.08 * fl") for a in (0, "lg")], 0.09, [0, 0, 0], "gold", FAR, let=EACH, turn=TURNED, count=PIECES, steps=1, hide=["left", "bottom"], when="!flames"),
     prism(0.07, [[f"zo + dv_ * sin(lean) + {z} * fl", f"yo + dv_ * cos(lean) + {y} * fl"] for z, y in ((-0.1, -0.18), (0.16, -0.16), (0.25, 0.62))], ["e_ * (ln_ + 0.02)", 0, 0], "gold", FAR, let={**WINDS, **lay("floor(i / 4)", "0")}, turn=[0, "floor(i / 2) % 2 * 180 - 90", 0], count="flames ? layers * 4 : 0"),
     *[comb_of((TAIL, *map(wave_at, UPPER_WAVES)), UPPER, a, b, "flames && j == 0") for a, b in ((-0.3, 1.42), (1.42, 3.2))], comb_of((SHORT, *map(wave_at, LOWER_WAVES)), LOWER, 0.02, 1.12, "flames && j > 0", ((0.0, 0.8, 0.0), (0.42, 1.0, 0.03), (0.93, 0.88, 0.046))),
     flame_(TALL_FLAME, around=5), *[flame_([(z * big, y * big, b, t) for z, y, b, t in LOW_FLAME], dz, dy, when=w_, around=5) for dz, dy, big, w_ in ((0.03, 0.02, 1.15, "flames"), (-0.12, 0.05, 0.85, "flames && layers < 4"))],
     flame_([(-0.02, -0.15, 0.17, 0.05), (0.16, 0.02, 0.15, 0.05), (0.13, 0.22, 0.09, 0.04), (0.2, 0.44, 0.045, 0.03), (0.29, 0.7, 0.003, 0.003)], 0, 0, [1, 1], around=5),
     finial_(FINIAL, NEAR, steps=2, around=8), finial_([(0.14, 0.61, 0.03, 0.022), (0.25, 0.575, 0.02, 0.016), (0.32, 0.61, 0.003, 0.003)], NEAR, steps=1, around=5), finial_([FINIAL[k] for k in (0, 2, 4, 7, 11)], [1, 1], steps=1, around=6), finial_([FINIAL[k] for k in (0, 6, 11)], FAR, steps=1, around=8),
     # red boards that close each gable down to the roof under it
     prism(0.05, [["zi", "yi - 0.1"], ["zi", "yi - 0.12 - stepy - 0.1"], ["zo - 0.06", "yo - 0.12 - stepy - 0.1"], ["zo - 0.06", "yo - 0.1"]], ["e_ * (ln_ - 0.3)", 0, 0], "wood", MID, let={**EACH, **lay("1 + floor(i / (4 * slopes))", "floor(i / 4) % slopes")}, turn=[0, "floor(i / 2) % 2 * 180 - 90", 0], count="(layers - 1) * 4 * slopes"),
     shell(2, [["e_ * (ln_ - 0.28)", y, z] for y, z in (("yo - 0.12 - stepy - 0.1", "e_ > 0 ? zo - 0.06 : zi"), ("yo - 0.12 - stepy - 0.1", "e_ > 0 ? zi : zo - 0.06"), ("e_ > 0 ? yo - 0.1 : yi - 0.1", "e_ > 0 ? zo - 0.06 : zi"), ("e_ > 0 ? yi - 0.1 : yo - 0.1", "e_ > 0 ? zi : zo - 0.06"))], 0.03, [0, 0, 0], "wood", FAR, let={**EACH, **lay("1 + floor(i / (4 * slopes))", "floor(i / 4) % slopes")}, turn=TURNED, count="(layers - 1) * 4 * slopes", steps=1, flat=True, hide=["back", "left", "right", "top", "bottom"]),
     shell(2, [[f"e_ > 0 ? ln_ - {0.0 if right else 0.2} : -(ln_ - {0.2 if right else 0.0})", y, z] for y, z in (("yo + 0.06", "zo + 0.04"), ("yi + 0.06", "zi")) for right in (0, 1)], 0.03, [0, 0, 0], "trim", FAR, let=EACH, turn=TURNED, count=PIECES, steps=1, flat=True, hide=["back", "left", "right", "top", "bottom"]),
     box(0.28, "st_ + 0.27", 0.36, ["sd_ * e_ * (ln_ - 0.1)", "yo - st_ - 0.18", "sd_ * (zo - 0.11)"], "wood", ALL, let={"sd_": "floor(i / 2) % 2 == 0 ? 1 : -1", **lay("floor(i / (4 * (slopes - 1)))", "floor(i / 4) % (slopes - 1)"), "e_": "i % 2 == 0 ? -1 : 1"}, turn=TURNED, count="layers * 4 * (slopes - 1)", hide="top back"),
     # the outermost gables: a wall, over it a field of gilded scrolls in mouldings, a wheel in its middle
     prism(0.12, [["-d / 2", 0], ["d / 2", 0], ["d / 2", under_("d / 2") + " - 0.13"], ["min(b1_ * bo, d / 2 - 0.02)", "yo - st_ - 0.13"], ["min(b1_ * bo, d / 2 - 0.02) - 0.1", "yo - 0.1"], [0, "yp - 0.13"], ["0.1 - min(b1_ * bo, d / 2 - 0.02)", "yo - 0.1"], ["-min(b1_ * bo, d / 2 - 0.02)", "yo - st_ - 0.13"], ["-d / 2", under_("d / 2") + " - 0.13"]], [f"{OUT2} * xg", 0, 0], "wood", ALL, let=GABLE_AT, count=2, turn=[0, 90, 0]),
     shell(2, [["-bw_", "ylo_", "xg + 0.1"], ["bw_", "ylo_", "xg + 0.1"], [0, "yhi_", "xg + 0.1"], [0, "yhi_", "xg + 0.1"]], 0.03, [0, 0, 0], "gable_upper", ALL, points=[[0, 0], [1, 0], [0.5, 1], [0.5, 1]], let=WHEEL, count=2, turn=[0, "i == 0 ? -90 : 90", 0], steps=1, flat=True, hide=["back"]),
     shell(4, [[x, y, "xg + 0.1"] for x, y in LOWER_FIELD], 0.03, [0, 0, 0], "gable_lower", ALL, points=[[f"0.5 + ({x}) / (2 * dw_)", f"(({y}) - 0.27) / (ys_ - 0.33)"] for x, y in LOWER_FIELD], let=LOWER_LET, count=2, turn=[0, "i == 0 ? -90 : 90", 0], steps=1, flat=True, hide=["back"], when="yb_ > 0.42"),
     *[box(dx, dy, f"2 * ({hz})", [f"{OUT2} * (xg + 0.09)", y, 0], "gold", lv, let=GABLE_AT, count=2, grain="z") for y, dy, dx, hz, lv in (("ys_ + 0.02", 0.05, 0.12, "b1_ * bo - 0.1", ALL), ("ys_ + 0.09", 0.03, 0.08, "b1_ * bo - 0.16", NEAR), ("ys_ - 0.04", 0.03, 0.08, "b1_ * bo - 0.14", NEAR), (0.2, 0.06, 0.12, "d / 2 - 0.02", MID), (0.28, 0.025, 0.08, "d / 2 - 0.05", NEAR))],
     tube(None, [["(i % 2 == 0 ? -1 : 1) * (xg + 0.085)", "ys_ + 0.1", "(i < 2 ? -1 : 1) * (b1_ * bo - 0.2)"], ["(i % 2 == 0 ? -1 : 1) * (xg + 0.085)", "yp - 0.33", 0]], [0, 0, 0], "gold", MID, points=[[-0.04, -0.03], [0.04, -0.03], [0.05, 0.0], [0.03, 0.035], [-0.03, 0.035], [-0.05, 0]], let=GABLE_AT, count=4),
     lathe([["0.53 * wh_", 0], ["0.5 * wh_", 0.045], ["0.43 * wh_", 0.045], ["0.4 * wh_", 0]], [f"{OUT2} * (xg + 0.08)", "yw_", 0], "gold", MID, let=WHEEL, count=2, turn=[0, 0, "i == 0 ? 90 : -90"]), lathe([["0.13 * wh_", 0], ["0.1 * wh_", 0.06], [0, 0.08]], [f"{OUT2} * (xg + 0.08)", "yw_", 0], "gold", MID, let=WHEEL, count=2, turn=[0, 0, "i == 0 ? 90 : -90"]),
     skin([["ex * (xg + 0.09)", f"yw_ + {r} * wh_ * sin(an)", f"{r} * wh_ * cos(an)"] for r in (0.09, 0.2, 0.32, 0.38, 0.4)], [[f"{b} * wh_", f"{b} * wh_ * 0.5"] for b in (0.02, 0.046, 0.068, 0.045, 0.006)], [0, 0, 0], "gold", NEAR, let={**WHEEL, "ex": "i < 12 ? -1 : 1", "an": "i * 30"}, count=24, steps=1, around=4),
     # timbers seen from below
     box("w - 0.7", 0.16, 0.16, [0, 0, f"{sg} * (d / 2 - 0.08)"], "wood", MID, count=2, grain="x"), box(0.14, 0.18, "d - 0.1", ["(w - 1.1) * (i / nt - 0.5)", 0.02, 0], "wood", NEAR, count="nt + 1", grain="z"), box(0.14, "max(0.05, ytop - (layers - 1) * stepy - 0.55)", 0.14, ["(w - 1.1) * (i / nt - 0.5)", 0.2, 0], "wood", NEAR, count="nt + 1", grain="y", when="ytop - (layers - 1) * stepy > 0.8"), box("w - 0.8", 0.18, 0.12, [0, "ytop - (layers - 1) * stepy - 0.42", 0], "wood", NEAR, grain="x", when="ytop - (layers - 1) * stepy > 0.8")],
    dict(ww="w + 0.9", bo="d / 2 + eave", fs="clamp(h / 5.2, 0.75, 2)", fl="clamp((d / 2 + eave) / 3.3, 0.65, 1.5)", ridge_="0.34 * (0.6 + 0.4 * fl)", stepx="clamp(w * 0.11, 0.7, 2.6)", stepy="clamp(h * 0.08, 0.3, 0.8)", lift_="layers > 1 ? clamp((0.63 * fl - stepy * 0.6) * 1.15, 0, h * 0.13) : 0", ytop="h - (flames ? ridge_ + lift_ + 1.41 * fs : 0.3)", st_="0.2 * (0.5 + 0.5 * fl)", b1_="slopes == 3 ? 0.58 : 0.66", b2_="slopes == 3 ? 0.8 : 1",
         s0="(ytop - (layers - 1) * stepy - 0.3 - st_ * (slopes - 1)) / (bo * (b1_ + 0.82 * (b2_ - b1_) + 0.68 * (1 - b2_)))", d1_="b1_ * bo * s0", d2_="(b2_ - b1_) * bo * s0 * 0.82", nc_="max(1, min(layers > 3 ? 15 : layers > 2 ? 18 : 23, round((ww - 2 * (layers - 1) * stepx - 0.2) / 1.5)))", nw_="max(1, round((stepx + 0.02) / 0.75))", rr="0.06", lh_="0.2", nt="max(1, min(12, round((w - 1.1) / 2.6)))"),
    over="0.75 + 0.05 * h", below=0.05, loose=True, facts=[fact("slope", "Inclinação na cumeeira", "Slope at the ridge", "atan2(s0, 1)", "deg"), fact("leaves", "Lâminas de telhado", "Roof leaves", "(2 * layers - 1) * slopes * 2")])
ALL_OF = [asian, tiers_, gambrel, hh, polygon, monitor, horn, thai]
if __name__ == "__main__":
    save(*ALL_OF)
