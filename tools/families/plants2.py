"""nature.plants: succulents, broad leaves, climbers, what grows in water, mushrooms. Written by plants.py."""
import math

from plants import *
from plant_bodies import bowed, strip
from crown_kit import grown

SKIN = lambda v: stuff("leaf", "Cor da planta", "Plant colour", v, "succulent")


def pointing(r0, long, r1, foot, lean, az, m, levels, own=None, **k):
    """A round pin `long` metres from its foot, leaning `lean` degrees towards `az`."""
    mid = [f"{foot[0]} + pn * sin(lp) * sin(ap)", f"{foot[1]} + pn * cos(lp) - pn", f"{foot[2]} + pn * sin(lp) * cos(ap)"]
    return cyl(r0, "2 * pn", mid, m, levels, top=r1, let=dict(own or {}, lp=lean, ap=az, pn=f"({long}) / 2"), turn=["lp", "ap", 0], **k)


# ------------------------------------------------------------------ agave
BLADE_ = dict(t_="(i + 0.5) / each", az_="i * 137.508 + 14 * (rand(i * 7 + 4) - 0.5)", ln="4 + 62 * pow(t_, 0.85) + 6 * rand(i * 7 + 1)", cu="(10 + 26 * t_) * (0.7 + 0.6 * rand(i * 7 + 5))", lm="ln + cu * 0.5", lg="(0.88 + 0.12 * rand(i * 7 + 2)) / sqrt(pow(sin(lm) * 2 / w, 2) + pow(cos(lm) / (h * 0.95), 2))", hw="lg * wide * (0.9 + 0.2 * rand(i * 7 + 3))", th="clamp(lg * 0.034, 0.006, 0.034)", fo="0.02 + 0.05 * h * (1 - t_)")
RINGS_ = ((0, 0.66, 1.9), (0.12, 0.68, 1.7), (0.35, 0.90, 1.2), (0.55, 1.0, 0.95), (0.80, 0.66, 0.65), (0.97, 0.06, 0.25))
SLIM = ((0, 0.72), (0.12, 0.74), (0.35, 0.96), (0.55, 1.0), (0.80, 0.74), (0.97, 0.12), (1, 0.06))
SUMS, _r, _y = {}, "0", "0"  # the line of a leaf: it leaves its foot by `ln` degrees and leans `cu` more by its tip
for _k in range(1, len(RINGS_)):
    _q, _d = (RINGS_[_k][0] + RINGS_[_k - 1][0]) / 2, RINGS_[_k][0] - RINGS_[_k - 1][0]
    SUMS |= {f"v{_k}": f"cu * {_q:.3f}", f"r{_k}": f"{_r} + {_d:.3f} * lg * sin(v{_k})", f"y{_k}": f"{_y} + {_d:.3f} * lg * cos(v{_k})"}
    _r, _y = f"r{_k}", f"y{_k}"
agave = recipe("agave", "Agave", M + "agave 0.60 to 2.00 m high and 0.80 to 3.00 m wide, 20 to 50 thick leaves 10 to 25 cm wide, toothed edges, tip with a spine of 2 to 5 cm", ["w", "h", "w"],
    [W(1.5, 0.3, 3, "r"), H(1.05, 0.2, 2), DENSE(), ratio("broad", "Largura das folhas", "Leaf breadth", 0.6), switch("striped", "Borda clara nas folhas", "Pale leaf margins", False), SKIN("succulent_blue"), stuff("margin", "Cor da borda", "Margin colour", "succulent_lime", "succulent leaf", "striped")],
    [skin([["0", "0", "0"], *([0, f"y{j}", f"r{j}"] for j in range(1, len(RINGS_)))], [[f"hw * {x}", f"th * {t}", f"th * {round(t * 0.45, 3)}"] for _, x, t in RINGS_], [0, "fo", 0], "leaf", ALL, let={**BLADE_, **SUMS}, count="each", turn=["ln", "az_", 0], cup=-0.34, around=10, steps=2, hide="bottom"),
     bowed("agave_saw", "trunk_fern", "each", BLADE_, [0, "fo", 0], "az_", "hw * 2.24", "lg * 1.03", "ln", "ln + cu", MID, fold=-19, slim=SLIM), bowed("agave_margin", "margin", "each", BLADE_, [0, "fo + th * 0.62", 0], "az_", "hw * 2.04", "lg", "ln", "ln + cu", ALL, fold=-19, slim=SLIM, when="striped"),
     lathe([["w * 0.075", 0], ["w * 0.07", "h * 0.06"], ["w * 0.03", "h * 0.13"], [0.001, "h * 0.15"]], [0, 0, 0], "leaf", ALL)],
    dict(each="clamp(round((16 + 22 * dense) * (0.75 + 0.2 * w)), 14, 50)", wide="0.055 + 0.075 * broad"), over=0.14, loose=True)

# ------------------------------------------------------------------ cactus
ROUND_TOP = [(1, 1.0), (0.92, 0.61), (0.71, 0.29), (0.38, 0.08), (0, 0), (-0.38, 0.08), (-0.71, 0.29), (-0.92, 0.61), (-1, 1.0)]
stadium = lambda R, H_, foot=0.88: [[f"-({R}) * {foot}", 0], [f"({R}) * {foot}", 0], [R, 0.12], *[[f"({R}) * {x}", f"{H_} - ({R}) * {y}"] for x, y in ROUND_TOP], [f"-({R})", 0.12]]
egg = [[f"br * {math.copysign(abs(math.cos(a)) ** 0.8, math.cos(a)):.4f}", f"bh * {0.5 + 0.5 * math.copysign(abs(math.sin(a)) ** 0.8, math.sin(a)):.4f}"] for a in (math.radians(k * 360 / 14) for k in range(14))]
star = [[f"({'ra' if k % 2 == 0 else 'ra * 0.84'}) * {math.cos(math.radians(k * 15)):.4f}", f"({'ra' if k % 2 == 0 else 'ra * 0.84'}) * {math.sin(math.radians(k * 15)):.4f}"] for k in range(24)]
ARM = dict(a_="floor(i / 6)", aa="70 + a_ * 360 / max(1, arms) + 24 * rand(a_ + 11)", ay="h * (0.3 + 0.24 * rand(a_ + 21))", ox="(w / 2 - ra) * (0.8 + 0.2 * rand(a_ + 31))", af="ay + min(0.16, ra * 1.7)", ah="max(ra * 2.4, h * (0.66 + 0.24 * rand(a_ + 41)) - af)")
BARREL = lambda each: dict(b_=f"floor(i / {each})", br="w * (b_ == 0 ? 0.30 : b_ == 1 ? 0.19 : 0.13)", bh="hb * (b_ == 0 ? 1 : b_ == 1 ? 0.62 : 0.42)", bx="w * (b_ == 0 ? -0.18 : b_ == 1 ? 0.29 : 0.07)", bz="w * (b_ == 0 ? -0.03 : b_ == 1 ? 0.10 : 0.36)")


def pad(k):
    """Pad `k` of the prickly pears: it stands on the edge of its parent, up to three pads below it: (its place, the sums of its turn, its turn)."""
    node = lambda j: f"(floor((g_ + 1) / pow(2, max(0, dp - {j}))) - 1 + 20 * s_)"
    own = dict(s_=f"({k}) % stems", g_=f"floor(({k}) / stems)", dp="g_ < 1 ? 0 : g_ < 3 ? 1 : g_ < 7 ? 2 : 3")
    for j in range(4):
        own |= {f"n{j}": node(j), f"t{j}": f"({'6 + 14 * rand(n0 + 1)' if j == 0 else f'(10 + {12 * j} * rand(n{j} * 3 + 1) + {9 * j}) * spread'})", f"z{j}": f"s_ * 360 / stems + 40 * rand(s_ + 9) + {'0' if j == 0 else f'(n{j} % 2 == 0 ? 1 : -1) * (62 + 50 * rand(n{j} * 3 + 2))'}"}
    pick = lambda k: f"dp < 1 ? {k}0 : dp < 2 ? {k}1 : dp < 3 ? {k}2 : {k}3"
    way = dict(x="sin(t{0}) * sin(z{0})", y="cos(t{0})", z="sin(t{0}) * cos(z{0})")
    for a, f in way.items():
        own["p" + a] = (f"w * 0.07 * {'sin' if a == 'x' else 'cos'}(s_ * 360 / stems + 40 * rand(s_ + 9)) + " if a != "y" else "0 + ") + " + ".join(f"(dp > {j} ? {0.94 * 0.93 ** j:.3f} * lp * {f.format(j)} : 0)" for j in range(3))
    own |= dict(ln=pick("t"), az_=pick("z"), size_="lp * pow(0.93, dp) * (0.92 + 0.12 * rand(s_ * 20 + g_ + 50))", ro="180 * rand(s_ * 20 + g_ + 170)")
    sums, turn = along("ln", "az_", "ro")
    return own, sums, turn


STANDS, PAD_SUMS, PAD_TURN = pad("i")
PAD = {**STANDS, **PAD_SUMS}
OVAL = [[0.13, 0], [0.27, 0.12], [0.40, 0.33], [0.45, 0.55], [0.40, 0.78], [0.24, 0.94], [0, 1]]
OVAL = [[f"size_ * 0.72 * {x}", f"size_ * {y}"] for x, y in OVAL + [[-x, y] for x, y in OVAL[-2::-1]]]
FACE_N = ("(xy * yz - xz * yy)", "(xz * yx - xx * yz)", "(xx * yy - xy * yx)")
RIBS = 15
cactus = recipe("cactus", "Cactus", M + "mandacaru and other columnar cacti of 1.00 to 6.00 m, 12 to 40 cm in diameter, ball cactus of 20 to 80 cm, prickly pear of 0.80 to 3.00 m with pads of 20 to 40 cm", ["w", "kind == 1 ? hb : h", "w"],
    [W(1.1, 0.3, 3, "r"), H(1.9, 0.2, 5), choice("kind", "Espécie", "Species", "column", ("column", "Colunar", "Columnar"), ("barrel", "Bola", "Barrel"), ("pear", "Palma", "Prickly pear")), count("arms", "Braços", "Arms", 3, 0, 6, when="kind == 0"), ratio("dense", "Quantidade de raquetes", "Number of pads", 0.6, when="kind == 2"),
     BLOOM(0.5), SKIN("succulent_green"), FLOWER("flower_yellow", "bloom > 0")],
    [# the trunk and its arms: one body each, with ribs, round at the top, and a band of thorns along every rib
     skin([[0, y, 0] for y in ("0", "0.10 * h", "0.5 * h", "h - 1.9 * rc", "h - 0.9 * rc", "h - 0.35 * rc", "h - 0.06 * rc", "h")], [[f"rc * {q}", f"rc * {q}", f"rc * {q}", d] for q, d in ((0.86, 0.16), (0.96, 0.24), (1.02, 0.26), (1.0, 0.26), (0.90, 0.26), (0.62, 0.26), (0.24, 0.3), (0.02, 0))], [0, 0, 0], "leaf", NEAR, folds=RIBS, around=4 * RIBS, steps=2, when="kind == 0", hide="bottom"),
     skin([[0, y, 0] for y in ("0", "0.10 * h", "0.5 * h", "h - 1.9 * rc", "h - 0.9 * rc", "h - 0.35 * rc", "h - 0.06 * rc", "h")], [[f"rc * {q}", f"rc * {q}", f"rc * {q}", d] for q, d in ((0.86, 0.16), (0.96, 0.24), (1.02, 0.26), (1.0, 0.26), (0.90, 0.26), (0.62, 0.26), (0.24, 0.3), (0.02, 0))], [0, 0, 0], "leaf", (1, 1), folds=RIBS, around=2 * RIBS, steps=1, when="kind == 0", hide="bottom"),
     skin([["0", "0", "rc * 0.45"], ["0", "0", "0.62 * ox"], ["0", "0.20 * ra", "0.90 * ox"], ["0", "1.3 * ra", "ox"], ["0", "2.6 * ra", "ox"], ["0", "at_ - 0.9 * ra", "ox"], ["0", "at_ - 0.35 * ra", "ox"], ["0", "at_ - 0.06 * ra", "ox"], ["0", "at_", "ox"]], [[f"ra * {q}", f"ra * {q}", f"ra * {q}", d] for q, d in ((0.80, 0.2), (0.86, 0.24), (0.95, 0.24), (1.0, 0.25), (1.0, 0.26), (0.90, 0.26), (0.62, 0.26), (0.24, 0.3), (0.02, 0))], [0, "ay", 0], "leaf", NEAR, let=dict(ARM, a_="i", at_="af - ay + ah"), count="kind == 0 ? arms : 0", folds=11, around=44, steps=2, turn=[0, "aa", 0], hide="bottom"),
     skin([["0", "0", "rc * 0.45"], ["0", "0", "0.62 * ox"], ["0", "0.20 * ra", "0.90 * ox"], ["0", "1.3 * ra", "ox"], ["0", "2.6 * ra", "ox"], ["0", "at_ - 0.9 * ra", "ox"], ["0", "at_ - 0.35 * ra", "ox"], ["0", "at_ - 0.06 * ra", "ox"], ["0", "at_", "ox"]], [[f"ra * {q}", f"ra * {q}", f"ra * {q}", d] for q, d in ((0.80, 0.2), (0.86, 0.24), (0.95, 0.24), (1.0, 0.25), (1.0, 0.26), (0.90, 0.26), (0.62, 0.26), (0.24, 0.3), (0.02, 0))], [0, "ay", 0], "leaf", (1, 1), let=dict(ARM, a_="i", at_="af - ay + ah"), count="kind == 0 ? arms : 0", folds=11, around=22, steps=1, turn=[0, "aa", 0], hide="bottom"),
     cyl("rc * 0.96", "h - rc * 0.8", [0, 0, 0], "leaf", FAR, when="kind == 0"), ball("rc * 0.94", [0, "h - rc", 0], "leaf", FAR, when="kind == 0"), cyl("ra * 0.96", "ah - ra * 0.8", ["ox * sin(aa)", "af", "ox * cos(aa)"], "leaf", FAR, top="ra * 0.84", count="kind == 0 ? arms : 0", let=dict(ARM, a_="i")), bar("ra * 0.8", [["rc * 0.6 * sin(aa)", 0, "rc * 0.6 * cos(aa)"], ["ox * sin(aa)", 0, "ox * cos(aa)"]], [0, "ay + ra * 0.4", 0], "leaf", FAR, count="kind == 0 ? arms : 0", let=dict(ARM, a_="i")),
     ball("br * 0.96", ["bx", "bh * 0.5", "bz"], "leaf", FAR, count="kind == 1 ? 3 : 0", let=BARREL(1)), card_("cactus_pad", "leaf", "size_ * 0.72", "size_", "kind == 2 ? stems * pads : 0", {}, ["px", "py", "pz"], PAD_TURN, FAR, more=PAD),
     strip("thorn_row", "spine_pale", "thw", [("0", f"lo_ + hi_ * {q}", "rc * 1.035") for q in (0, 0.5, 1)], f"kind == 0 ? {RIBS} * bands : 0", dict(lo_="0.04 + (h - rc * 0.9 - 0.04) * floor(i / %d) / bands" % RIBS, hi_="(h - rc * 0.9 - 0.04) / bands"), [0, 0, 0], NEAR, turn=[0, f"i * {360 / RIBS:.4f} + {90 - 0:.1f}", 0]),
     strip("thorn_row", "spine_pale", "thw * 0.85", [("0", f"af + ra * 0.8 + (ah - ra * 1.7) * {q}", "ra * 1.02") for q in (0, 0.5, 1)], "kind == 0 ? arms * 11 : 0", dict(ARM, a_="floor(i / 11)"), ["ox * sin(aa)", 0, "ox * cos(aa)"], NEAR, turn=[0, f"aa + (i % 11) * {360 / 11:.4f} + 90", 0]),
     # a group of three barrels
     skin([[0, f"bh * {y}", 0] for y in (0.02, 0.14, 0.34, 0.55, 0.76, 0.91, 0.98, 1.0)], [[f"br * {q}", f"br * {q}", f"br * {q}", d] for q, d in ((0.62, 0.10), (0.88, 0.18), (1.0, 0.22), (1.0, 0.22), (0.84, 0.22), (0.54, 0.22), (0.22, 0.2), (0.02, 0))], ["bx", 0, "bz"], "leaf", NEAR, let=BARREL(1), count="kind == 1 ? 3 : 0", folds=20, around=80, steps=2, hide="bottom"),
     skin([[0, f"bh * {y}", 0] for y in (0.02, 0.14, 0.34, 0.55, 0.76, 0.91, 0.98, 1.0)], [[f"br * {q}", f"br * {q}", f"br * {q}", d] for q, d in ((0.62, 0.10), (0.88, 0.18), (1.0, 0.22), (1.0, 0.22), (0.84, 0.22), (0.54, 0.22), (0.22, 0.2), (0.02, 0))], ["bx", 0, "bz"], "leaf", (1, 1), let=BARREL(1), count="kind == 1 ? 3 : 0", folds=20, around=40, steps=1, hide="bottom"),
     strip("thorn_row", "spine_pale", "clamp(br * 0.20, 0.02, 0.06)", [("0", f"bh * {y}", f"br * {q}") for y, q in ((0.10, 0.84), (0.34, 1.025), (0.55, 1.03), (0.76, 0.87), (0.91, 0.57), (0.985, 0.22))], "kind == 1 ? 60 : 0", BARREL(20), ["bx", 0, "bz"], NEAR, turn=[0, "i * 18 + 90", 0]),
     # the prickly pear: pads that stand on pads
     skin([[0, f"size_ * {y}", 0] for y in (0, 0.10, 0.28, 0.50, 0.72, 0.89, 0.97, 1.0)], [[f"size_ * {round(0.72 * x, 3)}", f"clamp(lp * 0.13, 0.018, 0.045) * {t}"] for x, t in ((0.11, 0.42), (0.23, 0.46), (0.385, 0.5), (0.45, 0.5), (0.415, 0.47), (0.27, 0.40), (0.13, 0.28), (0.02, 0.05))], ["px", "py", "pz"], "leaf", NEAR, count="kind == 2 ? stems * pads : 0", let=PAD, turn=PAD_TURN, around=14, steps=2, hide="bottom"), skin([[0, f"size_ * {y}", 0] for y in (0, 0.10, 0.28, 0.50, 0.72, 0.89, 0.97, 1.0)], [[f"size_ * {round(0.72 * x, 3)}", f"clamp(lp * 0.13, 0.018, 0.045) * {t}"] for x, t in ((0.11, 0.42), (0.23, 0.46), (0.385, 0.5), (0.45, 0.5), (0.415, 0.47), (0.27, 0.40), (0.13, 0.28), (0.02, 0.05))], ["px", "py", "pz"], "leaf", (1, 1), count="kind == 2 ? stems * pads : 0", let=PAD, turn=PAD_TURN, around=8, steps=1, hide="bottom"),
     [card_("pad_spines", "spine_pale", "size_ * 0.72", "size_", "kind == 2 ? stems * pads : 0", {}, [f"p{a} + {side} * (clamp(lp * 0.13, 0.018, 0.045) / 2 + 0.002) * {f}" for a, f in zip("xyz", FACE_N)], PAD_TURN, NEAR, more=PAD) for side in (1, -1)],
     # flowers: a ring at each top, or along the edges of the last pads
     lying("daisy", "flower", "kind == 0 ? round(bloom * 7) : 0", {}, ["rc * 0.62 * sin(i * 52)", "h - rc * 0.16", "rc * 0.62 * cos(i * 52)"], "50", "i * 52", "clamp(rc * 0.8, 0.05, 0.1)", MID), lying("daisy", "flower", "kind == 1 ? round(bloom * 8) * 2 : 0", BARREL("(round(bloom * 8) + 0.001)"), ["bx + br * 0.30 * sin(i * 47)", "bh * 0.965", "bz + br * 0.30 * cos(i * 47)"], "70", "i * 47", "clamp(br * 0.42, 0.04, 0.1)", MID),
     lying("daisy", "flower", "kind == 2 ? round(bloom * stems * max(0, pads - 3)) : 0", pad("i + 3 * stems")[0], ["px + size_ * 1.01 * sin(ln) * sin(az_)", "py + size_ * 1.01 * cos(ln)", "pz + size_ * 1.01 * sin(ln) * cos(az_)"], "70", "az_", "clamp(lp * 0.24, 0.05, 0.09)", MID)],
    dict(rc="clamp(min(w * 0.17, h * 0.085), 0.035, 0.2)", ra="rc * 0.74", bands="clamp(ceil(h / 0.9), 1, 6)", thw="clamp(rc * 0.42, 0.024, 0.07)", hb="clamp(h, w * 0.45, w * 0.64)", stems="clamp(round(2 + w * 1.2), 2, 5)", pads="round(4 + 10 * dense)", lp="min(h / 3.55, w * 0.42)", spread="clamp(w / h * 0.75, 0.25, 1.1)"),
    over=0.25, loose=True)

# ------------------------------------------------------------------ banana plant
FOOT_ = lambda s: dict(s_=s, fx="w * 0.09 * sqrt(s_) * sin(s_ * 137.508 + 200)", fz="w * 0.09 * sqrt(s_) * cos(s_ * 137.508 + 200)", hs="h * (s_ == 0 ? 1 : 0.62 + 0.26 * rand(s_ + 5))", ll="min(w * 0.54, hs * 0.58)", st="hs - ll * 0.86", rs="clamp(hs * 0.036, 0.05, 0.13)")
HANG = [["0", "st - 0.05"], ["0.06", "st + 0.13"], ["0.26", "st + 0.15"], ["0.40", "st - 0.06"], ["0.44", "st - 0.3"], ["0.44", "st - 0.36 - bl"]]
bunch_at = lambda y: ["fx + 0.44 * sin(35)", y, "fz + 0.44 * cos(35)"]
banana = recipe("banana_plant", "Banana plant", M + "banana plant of 2.00 to 6.00 m, false stem of 15 to 30 cm, leaves of 1.50 to 3.00 m by 50 to 70 cm torn by the wind, bunch of 6 to 12 hands measuring 60 cm to 1.20 m", ["w", "h", "w"],
    [W(3.6, 1.2, 5.5, "r"), H(3.7, 1.2, 6), count("feet", "Pés na touceira", "Stems in the clump", 3, 1, 5), DENSE(), switch("bunch", "Cacho", "Bunch", True), ratio("dry", "Folhas secas", "Dead leaves", 0.5), LEAF("leaf_fresh"), stuff("fruit", "Cor das bananas", "Banana colour", "fruit_yellow", "fruit", "bunch")],
    [lathe([["rs * 1.35", 0], ["rs * 1.05", 0.14], ["rs", "st * 0.4"], ["rs * 0.72", "st"], ["rs * 0.3", "st + 0.16"], [0, "st + 0.17"]], ["fx", 0, "fz"], "trunk_banana", MID, count="feet", let=FOOT_("i")), box("rs * 2.1", "st + 0.1", "rs * 2.1", ["fx", 0, "fz"], "trunk_banana", FAR, count="feet", let=FOOT_("i"), turn=[180, 0, 0], taper=0.7),
     lathe([["rs * 1.12", 0], ["rs * 1.02", "st * 0.5"], ["rs * 0.94", "st * 0.5"], ["rs * 0.9", 0]], ["fx", "st * (0.06 + 0.13 * (i % 3))", "fz"], ["leaf_straw", "trunk_banana", "cane_straw"], NEAR, let=FOOT_("floor(i / 3)"), count="3 * feet", sweep=130, turn=[0, "i * 130 + 40 * rand(i + 20)", 0], pick="i % 3"),
     arch("banana", "leaf", "feet * each", dict(FOOT_("i % feet"), k_="floor(i / feet)", t_="(k_ + 0.5) / each"), ["fx", "st + 0.02", "fz"], "k_ * 137.508 + s_ * 70 + 20 * rand(i * 11 + 1)", "ll * 0.3", "ll", "3 + 38 * t_ + 6 * rand(i * 11 + 3)", "l0 + 44 + 48 * t_", ALL),
     arch("banana", "leaf_straw", "round(dry * 3) * feet", dict(FOOT_("i % feet")), ["fx", "st - 0.05", "fz"], "i * 137.508 + 80 + 30 * rand(i + 60)", "ll * 0.2", "min(ll * 0.75, st * 0.8)", "112", "174", MID),
     # the bunch: a stalk that arches over, hands of bananas round it, and the purple bud
     tube(0.022, [[f"{a} * sin(35)", b_, f"{a} * cos(35)"] for a, b_ in HANG], ["fx", 0, "fz"], "cane_green", MID, let=FOOT_("0"), when="bunch", bend=0.08),
     tube("0.02 + 0.002 * rand(i + 30)", [[0, 0, 0.018], [0, "-0.004", "rh * 0.55"], [0, "0.035", "rh * 0.88"], [0, "0.095", "rh"]], bunch_at("st - 0.32 - bl * (floor(i / 11) + 0.5 + 0.12 * rand(i + 31)) / hands"), "fruit", NEAR, let=dict(FOOT_("0"), rh="0.21 - 0.07 * floor(i / 11) / hands"), count="bunch ? hands * 11 : 0", section="square", turn=[0, "(i % 11) * 32.7 + 16 * (floor(i / 11) % 2)", 0]),
     lathe([["rh * 0.3", 0.01], ["rh * 0.75", 0], ["rh", 0.09], ["rh * 0.3", 0.08]], bunch_at("st - 0.36 - bl * (i + 0.5) / hands"), "fruit", [1, 1], let=dict(FOOT_("0"), rh="0.215 - 0.07 * i / hands"), count="bunch ? hands : 0"),
     cyl(0.14, "bl", bunch_at("st - 0.34 - bl"), "fruit", FAR, top=0.2, let=FOOT_("0"), when="bunch"), lathe([[0, 0], [0.035, 0.05], [0.05, 0.11], [0.038, 0.17], [0.012, 0.21]], bunch_at("st - 0.55 - bl"), "cane_purple", MID, let=FOOT_("0"), when="bunch")],
    dict(each="round(6 + 5 * dense)", hands="clamp(round(h * 1.7), 3, 8)", bl="hands * 0.105"), over="0.28 + 0.05 * h", loose=True, anchors=[anchor("pick", "hand", ["w * 0.13", "h * 0.4", 0], 0, when="bunch")])

# ------------------------------------------------------------------ bird of paradise
STALK = dict(t_="sqrt((i + 0.5) / many)", az_="i * 137.508 + 20 * rand(i * 7 + 1)", ln="(4 + 26 * t_) * (0.7 + 0.4 * rand(i * 7 + 2)) * open_", sl="(h * (0.72 - 0.12 * t_) - 0.02) * (0.8 + 0.2 * rand(i * 7 + 3))", px="w * 0.13 * t_ * sin(az_)", pz="w * 0.13 * t_ * cos(az_)", tx="px + sl * sin(ln) * sin(az_)", ty="sl * cos(ln)", tz="pz + sl * sin(ln) * cos(az_)")
BIRD = dict(az_="i * 137.508 + 60", ln="(6 + 12 * rand(i + 40)) * room", sl="h * (0.8 + 0.1 * rand(i + 41))", fx="w * 0.1 * sin(az_)", fz="w * 0.1 * cos(az_)", tx="fx + sl * sin(ln) * sin(az_)", ty="sl * cos(ln)", tz="fz + sl * sin(ln) * cos(az_)")
SEPAL = dict(b_="floor(i / 5)", **{k: v.replace("i ", "b_ ") for k, v in BIRD.items()}, k_="i % 5")
fan, fan_turn = along("(k_ < 3 ? -26 + 26 * k_ : 22 + 24 * (k_ - 3)) + 4", "az_", "90")
lance = lambda wide, long: [[0, 0], [wide, f"{long} * 0.35"], [f"({wide}) * 0.7", f"{long} * 0.75"], [0, long], [f"-({wide}) * 0.7", f"{long} * 0.75"], [f"-({wide})", f"{long} * 0.35"]]
strelitzia = recipe("bird_of_paradise", "Bird of paradise", M + "bird of paradise 0.90 to 1.60 m high, leaves of 25 to 50 cm by 10 to 20 cm on stalks of 50 cm to 1.00 m, flower with a beak of 12 to 20 cm", ["w", "h", "w"],
    [W(1.3, 0.5, 2.6, "r"), H(1.25, 0.6, 2), DENSE(), BLOOM(0.7), LEAF("leaf_blue"), FLOWER("flower_orange", "bloom > 0")],
    [tube("clamp(h * 0.0055, 0.004, 0.01)", [["px", 0, "pz"], ["px + sl * 0.5 * sin(ln * 0.6) * sin(az_)", "sl * 0.5", "pz + sl * 0.5 * sin(ln * 0.6) * cos(az_)"], ["tx", "ty", "tz"]], [0, 0, 0], "cane_green", MID, let=STALK, count="many"),
     bowed("paddle", "leaf", "many", dict(STALK, bl="min(h, w) * (0.32 + 0.07 * rand(i * 7 + 5))"), ["tx", "ty - 0.012", "tz"], "az_", "bl * 0.52", "bl", "ln * 1.4", "ln * 1.5 + (26 + 30 * t_ + 20 * rand(i * 7 + 6)) * open_", ALL, fold=20), rising("reed", "cane_green", 6, {}, [0, 0, 0], "9", "i * 60", "w * 0.36", "h * 0.7", FAR),
     # the flower: a beak that lies on its stalk, a fan of three sepals and two more, a blue tongue
     tube("clamp(h * 0.006, 0.005, 0.01)", [["fx", 0, "fz"], ["fx + sl * 0.5 * sin(ln * 0.7) * sin(az_)", "sl * 0.5", "fz + sl * 0.5 * sin(ln * 0.7) * cos(az_)"], ["tx", "ty", "tz"]], [0, 0, 0], "cane_green", MID, let=BIRD, count="birds"),
     pointing("bk * 0.1", "bk", "0.0015", ["tx - 0.012 * sin(az_)", "ty", "tz - 0.012 * cos(az_)"], "80", "az_", "cane_purple", MID, BIRD, count="birds"),
     prism(0.0025, lance("bk * 0.12", "(bk * (0.78 + 0.1 * (k_ % 2)))"), ["tx + (0.008 + 0.009 * k_) * sin(az_)", "ty + 0.01", "tz + (0.008 + 0.009 * k_) * cos(az_)"], "flower", MID, let={**SEPAL, **fan}, turn=fan_turn, count="birds * 5"), card_("petal", "flower", "bk * 0.6", "bk", "birds * 2", {}, ["tx + 0.01 * sin(az_)", "ty", "tz + 0.01 * cos(az_)"], ["-10 - 34 * (i % 2)", "az_ + 90 * (i % 2)", 0], FAR, more={k: v.replace("i ", "floor(i / 2) ") for k, v in BIRD.items()}),
     prism(0.004, lance("bk * 0.055", "(bk * 0.62)"), ["tx + 0.03 * sin(az_)", "ty + 0.012", "tz + 0.03 * cos(az_)"], "flower_blue", MID, let={**BIRD, **(tongue := along("52", "az_", "90"))[0]}, turn=tongue[1], count="birds")],
    dict(many="clamp(round((12 + 22 * dense) * (0.4 + 0.45 * w)), 10, 90)", birds="round(bloom * (3 + 5 * w))", open_="clamp(w / h * 0.8, 0.2, 1)", room="min(1, w / h * 1.1)", bk="min(clamp(h * 0.15, 0.09, 0.2), w * 0.3)"), over="0.05 + 1.4 * bk", loose=True)

# ------------------------------------------------------------------ ivy
WALL = dict(SPOT, x_="ux * (w - max(0.24, mat * 0.8))", top_="h * (0.70 + 0.12 * sin(x_ * 150 + 360 * rand(1)) + 0.10 * sin(x_ * 340 + 360 * rand(2)))", y_="mat * 0.42 + (uz + 0.5) * (top_ - mat * 0.5)")
FLOOR = dict(SPOT, x_="ux * (w - max(0.2, mat * 0.8))", z_="uz * (d - max(0.2, mat * 0.8))")



def mats(many, size, seed, levels):
    rnd = lambda k: f"rand(i * 11 + {seed + k})"
    return [lying("ivy", "leaf", f"on == 0 ? {many} : 0", FLOOR, ["x_", f"0.04 + (thick_ - 0.09) * {rnd(1)}", "z_"], f"60 + 28 * {rnd(2)}", f"360 * {rnd(3)}", f"mat * {size} * (0.85 + 0.35 * {rnd(4)})", levels),
            lying("ivy", "leaf", f"on == 1 ? {many} : 0", WALL, ["x_", "y_", f"0.012 + 0.035 * {rnd(1)}"], f"1 + 7 * {rnd(2)}", f"16 * ({rnd(3)} - 0.5)", f"mat * {size} * (0.85 + 0.35 * {rnd(4)})", levels, spin=f"140 * ({rnd(5)} - 0.5)")]


ivy = recipe("ivy", "Ivy", M + "ivy with leaves of 4 to 10 cm, layer of 10 to 25 cm on the ground or of 5 to 20 cm on a wall, grows up to 3.00 m or more", ["w", "on == 1 ? h : thick_", "on == 1 ? 0.34 : d"],
    [choice("on", "Cobre", "Covers", "wall", ("ground", "O chão", "The ground"), ("wall", "Um muro", "A wall")), W(2.4, 0.6, 6), D(1.6, 0.6, 6) | dict(when="on == 0"), H(2.1, 0.6, 4) | dict(when="on == 1"), switch("own", "Com o muro", "With its wall", True, when="on == 1"), DENSE(0.8), LEAF("leaf_deep"), stuff("stone", "Muro", "Wall", "brick_red", "masonry stone wall", "on == 1 && own")],
    [box("w - 0.1", "wall_h", 0.14, [0, 0, -0.09], "stone", ALL, when="on == 1 && own", joined=True), box("w - 0.04", 0.05, 0.2, [0, "wall_h", -0.09], "concrete_fair", ALL, when="on == 1 && own", round=0.008),
     mats("many", 1.15, 0, ALL), mats("round(many * 1.5)", 0.8, 400, NEAR),
     # what creeps on ahead: up over the top of the wall, and out over the ground
     lying("ivy_trail", "leaf", "on == 1 ? trails : 0", {**WALL, "ux": "(i + 0.5) / trails - 0.5", "q_": "0.5 + 0.6 * rand(i * 7 + 200)"}, ["x_", "min(top_ * (0.55 + 0.5 * q_) + 0.1, h - 0.16)", "0.02 + 0.03 * rand(i * 7 + 201)"], "8", "0", "0.34 + 0.16 * rand(i * 7 + 202)", ALL, spin="70 * (rand(i * 7 + 203) - 0.5)"),
     rising("ivy_trail", "leaf", "on == 0 ? 2 * trails : 0", dict(a_="i * 137.508 + 30 * rand(i + 210)", r_="1 / max(abs(sin(a_)), abs(cos(a_)))"), ["(w / 2 - 0.3) * clamp(r_ * sin(a_), -1, 1)", 0.03, "(d / 2 - 0.3) * clamp(r_ * cos(a_), -1, 1)"], "78", "a_", "0.4", "0.4", ALL),
     tube("0.005 + 0.004 * rand(i + 220)", [[0, 0, 0], ["0.07 * sin(i * 80)", "top_ * 0.3", 0.004], ["-0.06 * sin(i * 80)", "top_ * 0.6", 0], ["0.09 * sin(i * 50)", "top_ * 0.9", 0.004]], ["x_", 0, "-0.012"], "bark", NEAR, let={**WALL, "ux": "(i + 0.3 + 0.4 * rand(i + 221)) / trails - 0.5"}, count="on == 1 ? trails : 0")],
    dict(thick_="0.24", wall_h="h * 0.86", cover="on == 1 ? w * h * 0.75 : w * d", many="clamp(round(min(cover, 5) * (18 + 16 * dense)), 14, 106)", mat="sqrt(cover / many) * 1.75", trails="clamp(round(w * 4), 3, 24)"), over="0.2 + 0.5 * mat", loose=True, facts=[area("cover")])

# ------------------------------------------------------------------ a climber on its support
# along the support: `u_` from one foot to the other, on the flat of the trellis or round the arch
ON_IT = dict(ux="(i * 0.7548776662 + rand(91)) % 1", uz="(i * 0.5698402910 + rand(92)) % 1 - 0.5")


def climbing(picture, m, many, size, seed, levels, reach="0.05 + 0.07 * ", **k):
    rnd = lambda q: f"rand(i * 11 + {seed + q})"
    flat = dict(ON_IT, y_=f"0.12 + (h - 0.16 - 0.4 * size_) * pow(uz + 0.5, 0.85) * (0.62 + 0.38 * abs(sin(ux * 400 + 360 * rand(3))))", side_=f"{rnd(1)} < 0.72 ? 1 : -1")
    round_ = dict(ON_IT, u_="ux * run_", th="clamp((u_ - leg) / ((run_ - 2 * leg)) * 180, 0, 180)", x_="u_ < leg ? -ar : u_ > leg + (run_ - 2 * leg) ? ar : -ar * cos(th)", y_="max(0.14, u_ < leg ? u_ : u_ > leg + (run_ - 2 * leg) ? run_ - u_ : leg + av * sin(th))", out_=f"{reach}{rnd(2)}", nx="u_ < leg ? -1 : u_ > leg + (run_ - 2 * leg) ? 1 : -cos(th)", ny="u_ < leg || u_ > leg + (run_ - 2 * leg) ? 0 : sin(th)", face_=f"{rnd(1)} < 0.7 ? 0 : 1")
    return [lying(picture, m, f"support == 0 ? {many} : 0", flat, ["(ux - 0.5) * (w - max(0.24, size_ * 0.9))", "y_", f"side_ * ({reach}{rnd(2)})"], f"12 + 38 * {rnd(3)}", f"(side_ > 0 ? 0 : 180) + 90 * ({rnd(4)} - 0.5)", f"({size}) * (0.8 + 0.4 * {rnd(5)})", levels, **k),
            lying(picture, m, f"support == 1 ? {many} : 0", round_, ["x_ + nx * out_ * (1 - face_)", "y_ + ny * out_ * (1 - face_)", "uz * (d - 0.16) + face_ * (uz > 0 ? 1 : -1) * 0.02"], f"face_ > 0 ? 14 + 30 * {rnd(3)} : 12 + 60 * ny + 24 * ({rnd(3)} - 0.3)", f"face_ > 0 ? (uz > 0 ? 0 : 180) + 60 * ({rnd(4)} - 0.5) : (nx > 0 ? 90 : 270) + 80 * ({rnd(4)} - 0.5)", f"({size}) * (0.8 + 0.4 * {rnd(5)})", levels, **k)]


arc = [[f"-ar * cos({k * 18})", f"leg + av * sin({k * 18})", 0] for k in range(11)]
climber = recipe("climbing_plant", "Climbing plant", M + "trellis of 1.00 to 2.40 m with slats every 15 to 25 cm, garden arch of 1.20 to 2.00 m by 2.10 to 2.60 m, bougainvillea, allamanda or jasmine with leaves of 3 to 8 cm", ["w", "h", "support == 0 ? 0.36 : d"],
    [W(1.5, 0.7, 4), H(2.2, 1.2, 3.2), D(0.6, 0.3, 2) | dict(when="support == 1"), choice("support", "Apoio", "Support", "trellis", ("trellis", "Treliça", "Trellis"), ("arch", "Arco", "Arch")), choice("kind", "Flor", "Flower", "bracts", ("bracts", "Em cachos", "In bunches"), ("trumpet", "Grandes", "Large")), DENSE(), BLOOM(0.6), LEAF("leaf_hedge"), FLOWER("flower_magenta", "bloom > 0"), stuff("wood", "Material do apoio", "Support material", "painted_white", "wood paint metal")],
    [box(0.05, "h - 0.02", 0.05, ["(i == 0 ? 1 : -1) * (w / 2 - 0.045)", 0, 0], "wood", ALL, count="support == 0 ? 2 : 0", round=0.004, grain="y"), box("w - 0.04", 0.012, 0.03, [0, "0.16 + (h - 0.22) * i / (bars_h - 1)", 0.019], "wood", MID, count="support == 0 ? bars_h : 0", round=0.002, grain="x", hide="back"), box(0.03, "h - 0.1", 0.012, ["-w / 2 + 0.045 + (w - 0.09) * (i + 1) / (bars_v + 1)", 0.06, 0.006], "wood", MID, count="support == 0 ? bars_v : 0", round=0.002, grain="y"),
     bar(0.016, [["-ar", 0, 0], *arc, ["ar", 0, 0]], [0, 0, "(i == 0 ? 1 : -1) * (d / 2 - 0.02)"], "wood", ALL, count="support == 1 ? 2 : 0"), box("0.014", "0.014", "d - 0.07", ["u_ < leg ? -ar : u_ > leg + (run_ - 2 * leg) ? ar : -ar * cos(th)", "(u_ < leg ? u_ : u_ > leg + (run_ - 2 * leg) ? run_ - u_ : leg + av * sin(th)) - 0.007", 0], "wood", MID, count="support == 1 ? rungs : 0", let=dict(u_="0.2 + (run_ - 0.4) * i / (rungs - 1)", th="clamp((u_ - leg) / ((run_ - 2 * leg)) * 180, 0, 180)"), grain="z", hide="front back"),
     tube("0.008 + 0.006 * rand(i + 230)", [[0, 0, 0], [0.03, "h * 0.2", 0.02], [-0.04, "h * 0.42", 0.02], [0.05, "h * 0.62", 0.01]], ["support == 0 ? (i / 3 - 0.5) * (w - 0.5) : (i % 2 == 0 ? 1 : -1) * ar", 0, "support == 0 ? 0.045 : (i < 2 ? 1 : -1) * (d / 2 - 0.1)"], "bark", MID, count=4),
     climbing("bush", "leaf", "many", "size_", 0, ALL), climbing("bush", "leaf", "round(many * 1.3)", "size_ * 0.72", 300, NEAR, "0.07 + 0.09 * "),
     [[climbing("posy", "flower", "kind == 0 ? heads : 0", 0.30, 600, ALL, "0.13 + 0.06 * ", as_="loose"), climbing("posy", "flower", "kind == 0 ? heads : 0", 0.20, 700, NEAR, "0.14 + 0.06 * ", as_="loose"), climbing("hibiscus", "flower", "kind == 1 ? heads : 0", 0.13, 600, ALL, "0.14 + 0.05 * ")]]],
    dict(ar="w / 2 - 0.08", av="min(ar, h - 0.5)", leg="h - 0.1 - av", run_="2 * leg + pi * (ar + av) / 2", rungs="max(4, round(run_ / 0.3))", bars_h="max(3, round((h - 0.22) / 0.24) + 1)", bars_v="max(1, round((w - 0.09) / 0.22) - 1)", cover="support == 0 ? 1.5 * w * h * 0.8 : run_ * (d + 0.5)", many="clamp(round(min(cover, 5) * (18 + 16 * dense)), 24, 92)", size_="clamp(sqrt(cover / many) * 1.5, 0.22, 0.6)", heads="round(bloom * clamp(cover * 9, 10, 36))"),
    over="0.04 + 0.68 * size_", loose=True, anchors=[anchor("under", "walk", [0, 0, 0], 0, when="support == 1")])

# ------------------------------------------------------------------ clover
OVAL_AT = lambda many, x="w", z="d", less=0.12: dict(q_=f"sqrt((i + 0.5) / ({many}))", px=f"({x} / 2 - {less}) * q_ * sin(i * 137.508)", pz=f"({z} / 2 - {less}) * q_ * cos(i * 137.508)")  # evenly over an oval, from its middle out
clover = recipe("clover", "Clover", M + "white clover 5 to 20 cm high, leaflets of 1 to 2.5 cm, ball-shaped flowers of 1.5 to 2 cm", ["w", "h", "d"],
    [W(0.9, 0.3, 4), D(0.8, 0.3, 4), H(0.12, 0.06, 0.25), DENSE(0.8), BLOOM(0.4), LEAF("leaf_fresh"), FLOWER("flower_white", "bloom > 0")],
    [lying("clovers", "leaf", "many", OVAL_AT("many", less="max(0.1, size_ * 0.4)"), ["px", "h * (0.60 - 0.3 * pow(q_, 6)) + 0.14 * h * rand(i * 11 + 1)", "pz"], "88 - (24 * pow(q_, 6) + 7 * rand(i * 11 + 2)) * tip_", "atan2(px, pz)", "size_ * (0.9 + 0.3 * rand(i * 11 + 3))", ALL),
     lying("clovers", "leaf", "round(many * 1.6)", OVAL_AT("round(many * 1.6)", less="max(0.08, size_ * 0.3)"), ["px", "h * (0.84 - 0.36 * pow(q_, 6)) - 0.14 * h * rand(i * 11 + 4)", "pz"], "87 - (30 * pow(q_, 6) + 14 * rand(i * 11 + 5)) * tip_", "atan2(px, pz) + 200 * (rand(i * 11 + 6) - 0.5)", "size_ * (0.55 + 0.25 * rand(i * 11 + 7))", NEAR),
     tube(0.001, [[0, 0, 0], [0.004, "h * 0.97 - 0.01", 0]], ["px", 0, "pz"], "leaf_fresh", NEAR, let=OVAL_AT("heads"), count="heads"),
     [lying("pompom", "flower", "heads", OVAL_AT("heads"), ["px + 0.004", f"h * 1.04 - {0.002 + 0.004 * k}", "pz"], f"{84 - 46 * k}", f"i * 77 + {k} * 180", "clamp(h * 0.24, 0.022, 0.034)", lv) for k, lv in ((0, MID), (1, NEAR))]],
    dict(many="clamp(round(min(w * d, 1.66) * (45 + 45 * dense)), 12, 84)", size_="clamp(sqrt(w * d / many) * 2.1, 0.12, 0.74)", tip_="clamp(h * 1.4 / size_, 0.15, 1)", heads="round(bloom * clamp(w * d * 60, 6, 44))"), over="0.1 + 0.55 * size_", loose=True, facts=[area("pi * w * d / 4")])

# ------------------------------------------------------------------ cattail
HEAD = dict(SPOT, px="ux * (w - 0.3)", pz="uz * (d - 0.3)", az_="360 * rand(i * 7 + 30)", ln="1 + 6 * rand(i * 7 + 31)", sl="h * (0.70 + 0.12 * rand(i * 7 + 32))", hl="clamp(h * 0.09, 0.09, 0.22)", hr="clamp(h * 0.0075, 0.009, 0.017)", tx="px + sl * sin(ln) * sin(az_)", ty="sl * cos(ln)", tz="pz + sl * sin(ln) * cos(az_)")
reeds = recipe("reeds", "Cattail", M + "cattail 1.20 to 3.00 m high, leaves 1 to 2 cm wide, spikes of 12 to 25 cm by 2 to 3.5 cm, at the water's edge", ["w", "h", "d"],
    [W(1.5, 0.5, 5), D(1.1, 0.4, 5), H(2, 0.9, 3), DENSE(), ratio("heads", "Espigas", "Seed heads", 0.6), ratio("dry", "Folhas secas", "Dead leaves", 0.15), LEAF("leaf_hedge"), stuff("ear", "Cor das espigas", "Seed head colour", "reed_head", "plume", "heads > 0")],
    [rising("reed", ["leaf", "leaf_straw"], "many", dict(SPOT, s_="h * (0.72 + 0.26 * rand(i * 11 + 1))"), ["ux * (w - min(0.65, w * 0.7))", 0, "uz * (d - min(0.65, d * 0.7))"], "1 + 8 * open_ * rand(i * 11 + 2)", "360 * rand(i * 11 + 3)", "min(s_ * 0.34, min(w, d) * 0.7)", "s_", ALL, pick="rand(i * 11 + 9) < dry ? 1 : 0"),
     rising("reed", ["leaf", "leaf_straw"], "round(many * 1.3)", dict(ux="(i * 0.7548776662 + rand(93)) % 1 - 0.5", uz="(i * 0.5698402910 + rand(94)) % 1 - 0.5", s_="h * (0.5 + 0.4 * rand(i * 11 + 4))"), ["ux * (w - min(0.8, w * 0.6))", 0, "uz * (d - min(0.8, d * 0.6))"], "2 + 12 * open_ * rand(i * 11 + 5)", "360 * rand(i * 11 + 6)", "min(s_ * 0.36, min(w, d) * 0.6)", "s_", NEAR, pick="rand(i * 11 + 10) < dry * 1.4 ? 1 : 0"),
     tube(0.004, [["px", 0, "pz"], ["tx", "ty", "tz"]], [0, 0, 0], "cane_green", ALL, let=HEAD, count="ears"), pointing("hr", "hl", "hr * 0.96", ["tx", "ty", "tz"], "ln", "az_", "ear", ALL, HEAD, count="ears", round=0.006), pointing("hr * 0.3", "hl * 0.7", "0.0012", ["tx + hl * sin(ln) * sin(az_)", "ty + hl * cos(ln) - 0.002", "tz + hl * sin(ln) * cos(az_)"], "ln", "az_", "cane_straw", MID, HEAD, count="ears")],
    dict(many="clamp(round(min(w * d, 3.95) * (24 + 24 * dense)), 12, 104)", ears="round(heads * (3 + clamp(w * d * 6, 1, 26)))", open_="clamp(min(w, d) / h * 1.4, 0.2, 1)"), over="0.3 + 0.1 * h", loose=True, facts=[area()])

# ------------------------------------------------------------------ giant water lily
PAD_AT = dict(cx="i % gx", cz="floor(i / gx)", rp="cell * (0.36 + 0.11 * rand(i * 7 + 1))", play="cell * 0.49 - rp", px="((cx + 0.5) / gx - 0.5) * w + play * (2 * rand(i * 7 + 2) - 1)", pz="((cz + 0.5) / gz - 0.5) * d + play * (2 * rand(i * 7 + 3) - 1)")
KNOT = lambda k="i", step=2, first=0: dict(k_=f"{step} * ({k}) + {first}", kx="((k_ % (gx + 1)) / gx - 0.5) * w", kz="(floor(k_ / (gx + 1)) / gz - 0.5) * d", ro_="clamp(cell * 0.16, 0.05, 0.18)", px="clamp(kx, -w / 2 + 0.3 * ro_, w / 2 - 0.3 * ro_)", pz="clamp(kz, -d / 2 + 0.3 * ro_, d / 2 - 0.3 * ro_)")  # where four pads leave a gap


def flower_ring(petals, lean, long, first):
    return card_("petal", "flower", "ro_ * 0.55", f"ro_ * {long}", f"flowers * {petals}", {}, ["px + 0.012 * sin(az_)", f"{first}", "pz + 0.012 * cos(az_)"], [f"-{lean}", "az_ + 180", 0], {11: ALL, 9: MID, 6: NEAR}[petals], more=dict(KNOT(f"floor(i / {petals})"), az_=f"i * {360 / petals:.3f} + {lean}"))


PLAIN = [["rp - 0.03", 0], ["rp", "rim_h"], ["rp - 0.007", "rim_h"], ["rp - 0.03", 0.011]]
lily_ = recipe("water_lily", "Giant water lily", M + "giant water lily with leaves of 1.00 to 2.50 m in diameter and a raised rim of 5 to 15 cm, flowers of 20 to 35 cm, new leaves of 20 to 40 cm; floats on the surface, at y = 0", ["w", "rim_h + 0.06", "d"],
    [W(3.6, 0.7, 12), D(2.6, 0.7, 12), length("size", "Diâmetro das folhas", "Leaf diameter", 1.1, 0.4, 2.4, step=0.05), length("rim_h", "Altura da borda", "Rim height", 0.09, 0.03, 0.18, "y", still="floor", at=[0, "rim_h", 0]), BLOOM(0.6), SKIN("succulent_green"), stuff("rim", "Cor da borda", "Rim colour", "pad_rim", "succulent mushroom flower"), FLOWER("flower_white", "bloom > 0")],
    [lathe([[0, 0], ["rp - 0.03", 0], ["rp - 0.004", 0.014], ["rp", "rim_h"], ["rp - 0.007", "rim_h"], ["rp - 0.013", 0.022], ["rp - 0.034", 0.011]], ["px", 0, "pz"], "leaf", NEAR, let=PAD_AT, count="pads > 14 ? 0 : pads"), lathe(PLAIN, ["px", 0, "pz"], "leaf", NEAR, let=PAD_AT, count="pads > 14 ? pads : 0"), lathe([["rp - 0.002", 0.018], ["rp + 0.0035", "rim_h - 0.007"], ["rp + 0.0015", "rim_h - 0.007"]], ["px", 0, "pz"], "rim", NEAR, let=PAD_AT, count="pads"),
     lathe(PLAIN, ["px", 0, "pz"], "leaf", [1, 1], let=PAD_AT, count="pads"), lathe([["rp - 0.03", 0], ["rp", "rim_h"]], ["px", 0, "pz"], "leaf", FAR, let=PAD_AT, count="min(20, pads)"),
     lying("lily_pad", "leaf", "pads", PAD_AT, ["px", 0.0128, "pz"], "90", "0", "2 * (rp - 0.026) / 0.98", ALL, spin="90 * floor(4 * rand(i + 9))"),
     lathe([["rn - 0.012", 0], ["rn", 0.016], ["rn - 0.006", 0.016], ["rn - 0.016", 0.007]], ["px", 0, "pz"], "leaf", NEAR, let=dict(KNOT("i", 2, 1), rn="ro_ * (0.7 + 0.3 * rand(i + 60))"), count="young"), lying("lily_pad", "leaf", "young", KNOT("i", 2, 1), ["px", 0.0075, "pz"], "90", "0", "2 * (ro_ * (0.7 + 0.3 * rand(i + 60)) - 0.014)", MID, spin="0"),
     flower_ring(11, 66, 1, 0.012), flower_ring(9, 40, 0.92, 0.014), flower_ring(6, 16, 0.75, 0.016), cyl("ro_ * 0.16", 0.03, ["px", 0.012, "pz"], "flower_heart", MID, top="ro_ * 0.22", let=KNOT(), count="flowers")],
    dict(gx="clamp(round(w / (size * 1.06)), 1, 7)", gz="clamp(round(d / (size * 1.06)), 1, 7)", pads="gx * gz", cell="min(w / gx, d / gz)", knots="(gx + 1) * (gz + 1)", flowers="min(8, round(bloom * ceil(knots / 2)))", young="min(16, floor(knots / 2))"), over="0.03 + 0.7 * clamp(cell * 0.16, 0.05, 0.18)", loose=True, facts=[fact("leaves", "Folhas", "Leaves", "pads"), area()])

# ------------------------------------------------------------------ mushrooms
CAP = dict(q_="sqrt((i + 0.3) / many)", sc="(1 - 0.5 * q_) * (0.84 + 0.22 * rand(i * 7 + 1))", cr="min(w * (many < 2 ? 0.44 : 0.62) / (1 + sqrt(many)), h * (kind == 2 ? 0.26 : 0.75)) * sc * (kind == 2 ? 0.75 : 1)", ch="cr * (kind == 0 ? 0.92 : kind == 1 ? 0.62 : 1.5)", px="(w / 2 - cr) * q_ * sin(i * 137.508 + 50)", pz="(w / 2 - cr) * q_ * cos(i * 137.508 + 50)", sy="max(0.012, (h - 0.012) * sc / (1.06 - 0.5 * 0.55 / sqrt(many)) - ch)", cy_="0.01 + sy")
bell = lambda pts: [[f"cr * {x}", f"ch * {y}"] for x, y in pts]
DOMES = ([(0.90, -0.05), (0.98, 0.06), (1, 0.18), (0.94, 0.42), (0.78, 0.66), (0.54, 0.85), (0.28, 0.96), (0, 1)], [(0.93, -0.06), (1, 0.06), (0.97, 0.24), (0.84, 0.52), (0.62, 0.77), (0.34, 0.94), (0, 1)], [(1.0, 0), (0.98, 0.06), (0.80, 0.30), (0.56, 0.58), (0.34, 0.80), (0.16, 0.95), (0, 1)])
DOT = {k: v.replace("(i ", "(m_ ") for k, v in CAP.items()}  # the same sums for the cap that carries a spot
mushrooms = recipe("mushrooms", "Mushrooms", M + "mushrooms 4 to 25 cm high, cap of 2 to 18 cm, in groups of 3 to 20, the largest in the middle", ["w", "h", "w"],
    [W(0.5, 0.12, 1.2, "r"), H(0.2, 0.05, 0.4), count("many", "Cogumelos", "Mushrooms", 7, 1, 24), choice("kind", "Espécie", "Species", "fly", ("round", "Redondos", "Round"), ("fly", "Com pintas", "Spotted"), ("slender", "Finos", "Slender")), stuff("cap", "Cor do chapéu", "Cap colour", "cap_red", "mushroom"), switch("ground", "Musgo em volta", "Moss around", True)],
    [lathe([[0, 0], ["w * 0.41", 0], ["w * 0.37", 0.008], ["w * 0.28", 0.013], [0, 0.016]], [0, 0, 0], "moss", MID, when="ground"), cyl("w * 0.41", 0.012, [0, 0, 0], "moss", FAR, when="ground"), rising("turf", "leaf_fresh", "ground ? 26 : 0", {}, ["w * 0.38 * sin(i * 137.5)", 0, "w * 0.38 * cos(i * 137.5)"], "26 + 30 * rand(i + 90)", "i * 137.5", "min(h, w * 0.5) * 0.4", "min(h, w * 0.5) * (0.24 + 0.14 * rand(i + 91))", MID),
     lathe([["cr * st_ * 1.35", 0], ["cr * st_ * 1.4", "sy * 0.12"], ["cr * st_", "sy * 0.4"], ["cr * st_ * 0.86", "sy + ch * 0.1"]], ["px", 0.008, "pz"], "mushroom_flesh", MID, let=CAP, count="many"), cyl("cr * st_ * 1.3", "sy + 0.01", ["px", 0.008, "pz"], "mushroom_flesh", FAR, let=CAP, count="many"), cyl("cr", "ch * 0.86", ["px", "cy_", "pz"], "cap", FAR, top="cr * (kind == 2 ? 0.2 : 0.5)", let=CAP, count="many"),
     [lathe(bell(d_), ["px", "cy_", "pz"], "cap", MID, let=CAP, count=f"kind == {k} ? many : 0") for k, d_ in enumerate(DOMES)], lathe([["cr * 0.1", "ch * 0.16"], ["cr * 0.6", "ch * 0.04"], ["cr * 0.92", "ch * -0.04"]], ["px", "cy_", "pz"], "mushroom_flesh", NEAR, let=CAP, count="many"),
     lathe([["cr * st_ * 1.36", "sy * 0.60"], ["cr * st_ * 1.44", "sy * 0.60"], ["cr * st_ * 0.9", "sy * 0.77"]], ["px", 0.008, "pz"], "mushroom_flesh", NEAR, let=CAP, count="kind == 1 ? many : 0"),
     # the pale spots: small discs that lie on the cap
     cyl("cr * (0.07 + 0.05 * rand(i * 3 + 300))", "cr * 0.05", ["px + cr * 0.96 * cos(el_) * sin(a_)", "cy_ + ch * (0.06 + 0.92 * sin(el_)) - cr * 0.025", "pz + cr * 0.96 * cos(el_) * cos(a_)"], "mushroom_flesh", NEAR, let=dict(m_="floor(i / 11)", **DOT, j_="i % 11", el_="j_ < 1 ? 86 : j_ < 5 ? 56 + 10 * rand(i) : 24 + 14 * rand(i)", a_="(j_ < 5 ? 90 : 60) * j_ + 40 * rand(i + 400) + m_ * 30"), count="kind == 1 ? min(22, many) * 11 : 0", when="cr > 0.011", turn=["90 - el_", "a_", 0])],
    dict(st_="kind == 0 ? 0.36 : kind == 1 ? 0.2 : 0.16"), over="0.03 + 0.08 * w", loose=True, facts=[fact("caps", "Cogumelos", "Mushrooms", "many")])

MORE = [agave, cactus, banana, strelitzia, ivy, climber, clover, reeds, lily_, mushrooms]
