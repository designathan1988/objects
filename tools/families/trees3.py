"""Conifers, whose branches leave a straight trunk in rings, and the trees that are cut, trained, fallen or just planted."""
from tree_kit import *
from tree_growth import limbed, tiers
from trees import own_way


pine = tree("tree_pine", "Pine", "Usual sizes: pine 10 to 25 m high, conical crown of 4 to 8 m, straight trunk of 30 to 60 cm, one tier of branches per year",
            [H(11, 1.5, 28), W(5.8, 0.8, 12), BOLE(2.4, 0.2, 14), AGE(0.4), DENSE(0.9), LEAN(0, 8), LEAF("crown_deep"), BARK("bark_pine")],
            own_way(tiers("pine", thick=0.0105, foot=1.45, many="clamp(round(24 + 4.4 * tall), 22, 74)", reach="0.16 + 0.84 * pow(1 - t, 1.05 - 0.55 * age)", rise="lerp(-6, 52, pow(t, 1.4))", bodied="plate", along=((0.34, 0.76), (0.08, 0.52)), roll=70, roots=4, crook=0.12), "tree_pine"))
araucaria = tree("tree_araucaria", "Paraná pine", "Usual sizes: mature araucaria 15 to 35 m high, straight bare trunk of 50 to 120 cm, goblet crown of 8 to 14 m with branches in tiers; the young one is a cone",
                 [H(16, 2, 36), W(12.5, 1.2, 16), BOLE(11.4, 0.2, 26), AGE(0.65), DENSE(0.9), LEAN(0, 6), LEAF("crown_deep"), BARK("bark_oak")],
                 own_way(tiers("monkey", thick=0.0125, foot=1.4, many="clamp(round(26 + 4.5 * tall), 24, 78)", reach="(age < 0.35 ? 0.15 + 0.85 * (1 - t) : 0.94 - 0.36 * t * t)", rise="(age < 0.35 ? 4 : lerp(8, 34, t))", bodied="full", along=((0.60, 0.42), (0.40, 0.34)), roll=60, roots=4, taper=1.4, crook=0.1), "tree_araucaria"))

# ------------------------------------------------------------------ clipped or close-grown: a dark body with leaves all over it
flame = lambda t: f"cr * min(1, 1.84 * pow({t} + 0.03, 0.30 - 0.12 * age) * pow(1 - {t}, 0.98 - 0.3 * age) * (1 - 0.06 * age))"
STEPS = (0.0, 0.06, 0.16, 0.30, 0.46, 0.62, 0.78, 0.90, 0.985)
cypress = recipe("tree_cypress", "Cypress", "Usual sizes: Italian cypress 5 to 15 m high, a column 1 to 2 m wide, foliage almost from the ground up", ["w + 2 * abs(tan(lean)) * h", "h", "w"],
                 [H(8, 1.2, 20), W(1.5, 0.4, 3.5), BOLE(0.06, 0.02, 1.5), AGE(0.4), DENSE(0.9), LEAN(0, 6), LEAF("crown_cypress"), BARK("bark_brown")],
                 [wood("0", "-0.05", "0", "0.1 * off", "0.12 * h", "0", "r0 * 1.2", "r0 * 0.9", "bark", ALL),
                  lathe([[0.001, "bo + 0.02 * tall"]] + [[f"{0.74 if t < 0.7 else 0.55} * ({flame(t)})", f"bo + tall * {max(t, 0.03)}"] for t in STEPS[1:]] + [[0.001, "bo + tall * 0.99"]], [0, 0, 0], "leaf", ALL, turn=[0, 0, "0 - lean"]),
                  *[leaves("plume", "leaf", "s", f"s * {wide}", count, dict(t=f"i < 26 ? 0.012 * rand(i) : 0.96 * pow((i - 26 + rand(i * 5 + {salt + 5})) / max(1, {count} - 26), 0.9)", q=f"rand(i * 5 + {salt})", s=f"cs * {big} * (0.75 + 0.5 * rand(i * 5 + {salt + 1})) * (1 - 0.45 * t - 0.35 * pow(t, 8))", aa="a0 + i * 137.508", rr=f"({flame('t')}) * (0.66 + 0.18 * q)"),
                           ["rr * sin(aa) + off * t", "min(max(0.01, bo + tall * t - 0.12 * s), h - 0.95 * s)", "rr * cos(aa)"], f"aa + 110 * (rand(i * 5 + {salt + 2}) - 0.5)", f"86 + 10 * t + 9 * (rand(i * 5 + {salt + 3}) - 0.5)", f"16 * (rand(i * 5 + {salt + 4}) - 0.5)", levels)
                    for count, big, wide, levels, salt in (("round(dense * 330)", 1, 1.0, MID, 100), ("round(dense * 150)", 0.8, 0.8, NEAR, 900), ("round(dense * 110)", 1.6, 1.0, FAR, 1500))]],
                 dict(bo="min(bole, 0.3 * h)", cr="w / 2", tall="h - bo", r0="0.05 * w + 0.004 * h", off="tan(lean) * h", a0="360 * rand(3)", cs="min(min(0.32 * tall, 2.2 * cr), 0.10 + 0.42 * cr + 0.022 * tall)"), over="0.15 + 0.55 * cs", loose=True, below=0.06, facts=[TRUNK, SHADE])

BALLS, CONE, SPIRAL, BENDS = "shape == 0", "shape == 1", "shape == 2", 44
# the balls shrink by 0.78 each, and touch; the spiral is a row of balls that climbs round the stem
TIER = dict(rc="rr * pow(0.78, c)", yc="ys + rr + 1.72 * rr * (1 - pow(0.78, c)) / 0.22")
CONE_R = "(0.05 * wt + 0.45 * wt * (1 - t))"
CLIMB = dict(t=f"k / {BENDS - 1}", rc="wt * (0.24 - 0.17 * t)", ac="a0 + 360 * loops * t", xc="0.24 * wt * (1 - 0.85 * t) * sin(ac)", yc="ys + 0.24 * wt + (h - ys - 0.32 * wt) * t", zc="0.24 * wt * (1 - 0.85 * t) * cos(ac)")


def clad(count, let, middle, away, lift, levels, big, salt, when):
    """Small dense cards on a clipped face: each stands at `middle`, looks towards the azimuth `away` and the elevation `lift`, and strays a little."""
    own = {**let, "aw": away, "li": lift, "up": f"li + (rand(i * 5 + {salt}) < 0.5 ? 90 : -90) + 24 * (rand(i * 5 + {salt + 1}) - 0.5)", "s": f"cs * {big} * (0.8 + 0.4 * rand(i * 5 + {salt + 2}))"}
    return leaves("bush_fine", "leaf", "s", "s", count, own, [f"{middle[0]} - 0.5 * s * cos(up) * sin(aw)", f"{middle[1]} - 0.5 * s * sin(up)", f"{middle[2]} - 0.5 * s * cos(up) * cos(aw)"], "aw", "up", f"50 * (rand(i * 5 + {salt + 3}) - 0.5)", levels, when)


def coat(count, levels, big, salt):
    """The same number of leaves on whichever shape was chosen."""
    round_ = dict(v=f"1 - 2 * (floor(i / tiers) + 0.5) / ceil(({count}) / tiers)", c="i % tiers", **TIER, aq="i * 137.508", fl="sqrt(1 - v * v)")
    slope = "atan2(0.45 * wt, h - ys)"
    climbing = f"round(0.94 * {count})"  # the spiral's body is made of many balls
    return [clad(count, round_, ["rc * 0.90 * fl * sin(aq)", "yc + rc * 0.90 * v", "rc * 0.90 * fl * cos(aq)"], "aq", "atan2(v, fl)", levels, big, salt, BALLS),
            clad(count, dict(t=f"1 - pow(1 - 0.99 * (i + 0.5) / ({count}), 0.62)", aq="i * 137.508"), [f"0.94 * {CONE_R} * sin(aq)", "ys + (h - ys) * 0.97 * t", f"0.94 * {CONE_R} * cos(aq)"], "aq", slope, levels, big, salt, CONE),
            clad(climbing, dict(k=f"floor(pow(i / ({climbing}), 1.9) * {BENDS})", **CLIMB, v=f"2 * rand(i * 5 + {salt + 4}) - 1", aq="ac + 230 * (rand(i * 3 + 70) - 0.5)", fl="sqrt(1 - v * v)"), ["xc + rc * 0.88 * fl * sin(aq)", "yc + rc * 0.88 * v", "zc + rc * 0.88 * fl * cos(aq)"], "aq", "atan2(v, fl)", levels, f"{1.35 * big} * (1 - 0.45 * t)", salt, SPIRAL)]


topiary = recipe("tree_topiary", "Clipped tree", "Usual formal garden sizes: clipped box or privet 0.60 to 3 m high, balls of 25 to 90 cm on a stem, cone or spiral, in a bed or pot", ["wide", "h", "wide"],
                 [H(1.9, 0.6, 4), length("w", "Largura", "Width", 0.8, 0.3, 2, "r"), choice("shape", "Poda", "Trim", "balls", ("balls", "Bolas", "Balls"), ("cone", "Cone", "Cone"), ("spiral", "Espiral", "Spiral")), count("tiers", "Bolas na haste", "Balls on the stem", 3, 1, 4, when=BALLS), length("stem", "Altura da haste", "Stem height", 0.35, 0.05, 1.5, "y", at=[0, 0, 0]), DENSE(0.9),
                  switch("pot", "Em vaso", "In a pot", False), LEAF("crown_dark"), BARK("bark_brown"), stuff("vase", "Vaso", "Pot", "terracotta", "clay ceramic stone", "pot")],
                 [lathe([[0.001, 0], ["pr * 0.72", 0], ["pr", "ph - 0.05"], ["pr * 1.08", "ph - 0.05"], ["pr * 1.08", "ph"], ["pr * 0.94", "ph"], ["pr * 0.90", "ph - 0.06"], [0.001, "ph - 0.06"]], [0, 0, 0], "vase", ALL, when="pot"),
                  cyl("pr * 0.90", 0.02, [0, "ph - 0.065", 0], "soil", MID, when="pot"), lathe([["min(0.14 + 0.26 * wide, 0.47 * wide)", 0.001], ["min(0.10 + 0.22 * wide, 0.36 * wide)", 0.02], [0.001, 0.035]], [0, 0, 0], "soil", MID, when="!pot"), cyl("min(0.14 + 0.26 * wide, 0.47 * wide)", 0.03, [0, 0.001, 0], "soil", FAR, top="min(0.10 + 0.22 * wide, 0.36 * wide)", hide="bottom", when="!pot"),
                  wood("0", "g0 - 0.02", "0", "0", "h - 0.12 * wide", "0", "0.014 + 0.022 * wide", "0.006 + 0.012 * wide", "bark", ALL),
                  ball("rc * 0.90", [0, "yc", 0], "leaf", ALL, let=dict(c="i", **TIER), count="tiers", when=BALLS),
                  lathe([[0.001, "ys"], ["0.44 * wt", "ys + 0.02"], ["0.46 * wt", "ys + 0.05"], ["0.075 * wt", "h - 0.13 * wt"], [0.001, "h - 0.05 * wt"]], [0, 0, 0], "leaf", ALL, when=CONE),
                  ball("rc * 0.90", ["xc", "yc", "zc"], "leaf", ALL, let=dict(k="i", **CLIMB), count=BENDS, when=SPIRAL),
                  coat("round(dense * 330)", MID, 1, 100), coat("round(dense * 160)", NEAR, 0.72, 900), coat("round(dense * 90)", FAR, 1.7, 1700)],
                 dict(wt="min(w, h)", ph="pot ? clamp(0.32 * wt + 0.1, 0.16, 0.6) : 0", g0="pot ? ph - 0.05 : 0", ys="min(g0 + stem, 0.5 * h)", rr="min(wt / 2, (h - ys) / (1 + 1.72 * (1 - pow(0.78, tiers - 1)) / 0.22 + pow(0.78, tiers - 1)))", wide="shape == 0 ? min(wt, 2.5 * rr) : wt", pr="min(0.12 + 0.30 * wide, 0.46 * wide)", loops="clamp(round((h - ys) / wt * 1.5), 1, 5)", a0="360 * rand(3)", cs="0.06 + 0.14 * wide"),
                 over="0.08 + 0.6 * cs", loose=True, below=0.04)

# ------------------------------------------------------------------ small ones
bonsai_let, bonsai_parts = own_way(limbed("tiny", high="h - g0", first=dict(tw="clamp(0.62 * w, 0.12, 0.6)", td="clamp(0.42 * w, 0.09, 0.42)", th="clamp(0.10 * h + 0.012, 0.03, 0.09)", g0="th + 0.006"),
                                          thick=0.029, flare=1.6, roots=4, sprawl=0.45, crooked=0.10, into=0.42, limbs=(5, 0, 6), rise=(-0.7, 0.6), arch=0.55, inner=0.62, share=0.5, snake=0.10, per=5, fork=52, lift=2, crown=0.42, low=-0.6, twigs=3, others=16, droop=4, tilt=12, card=(0.40, 0.05, 0.04, 0.22)), "bonsai")
ROUND = "tray == 1"
bonsai = recipe("bonsai", "Bonsai", "Usual sizes: bonsai 20 to 80 cm high with the pot, trunk thick for its height, shallow tray of 3 to 9 cm", ["w + 2 * abs(tan(lean)) * h", "h", "w"],
                [H(0.46, 0.2, 0.8), W(0.46, 0.2, 0.8), length("bole", "Altura do primeiro galho", "Height of the first limb", 0.13, 0.04, 0.3, "y", at=[0, 0, 0]), AGE(0.7), DENSE(0.8), LEAN(10, 25), choice("tray", "Bandeja", "Tray", "rect", ("rect", "Retangular", "Rectangular"), ("round", "Redonda", "Round")), LEAF("crown_dark"), BARK("bark_grey"), stuff("vase", "Vaso", "Pot", "ceramic_blue", "ceramic clay stone")],
                [lifted(bonsai_parts, "g0"),
                 box("tw * 0.96", "th - 0.012", "td * 0.96", [0, 0.006, 0], "vase", ALL, taper=0.9, round=0.004, when=f"!({ROUND})"), box("tw", 0.009, "td", [0, "th - 0.010", 0], "vase", MID, round=0.003, when=f"!({ROUND})"),
                 box("tw * 0.12", 0.0065, "td * 0.7", ["(i * 2 - 1) * tw * 0.36", 0, 0], "vase", MID, count=2, when=f"!({ROUND})"), box("tw * 0.93", 0.004, "td * 0.90", [0, "th - 0.0012", 0], "soil", ALL, when=f"!({ROUND})"),
                 lathe([[0.001, 0], ["td * 0.40", 0], ["td * 0.56", "th - 0.012"], ["td * 0.60", "th - 0.010"], ["td * 0.60", "th - 0.001"], ["td * 0.55", "th - 0.001"], ["td * 0.54", "th - 0.006"], [0.001, "th - 0.006"]], [0, 0, 0], "vase", ALL, when=ROUND), cyl("td * 0.54", 0.008, [0, "th - 0.0055", 0], "soil", ALL, when=ROUND),
                 lathe([["rm", 0], ["rm * 0.92", "0.45 * hm"], ["rm * 0.66", "0.85 * hm"], ["rm * 0.3", "hm"], [0.001, "hm"]], ["tw * 0.27 * (i % 2 ? 1 : -1) * (0.5 + 0.6 * rand(i + 84)) * (tray == 1 ? 0.7 : 1)", "th - 0.006", "td * 0.24 * (i % 4 < 2 ? 1 : -1) * (0.7 + 0.5 * rand(i + 85))"], "moss", MID, let=dict(rm="td * (0.10 + 0.12 * rand(i + 81))", hm="0.008 + 0.35 * rm"), count=6, turn=[0, "360 * rand(i + 82)", 0], oval=1.3)],
                bonsai_let, over="0.065 + 0.9 * cs", loose=True, facts=[TRUNK])

young_let, young_parts = own_way(limbed("leafy", first=dict(lean="0"), thick=0.0052, flare=1.15, roots=0, crooked=0.010, into=0.6, limbs=(4, 0, 6), rise=(-0.4, 0.7), arch=0.42, crown=0.42, low=-0.7, per=4, twigs=4, others=20, layer="full", card=(0.50, 0.05, 0.03, 0.5)), "tree_young")
STAKED = "i < stakes"
young = tree("tree_young", "Young tree", "Usual sizes for pavement tree planting: sapling 1.50 to 3 m high and 2 to 3 cm in diameter, wooden stake tied in a figure of eight, cleared planting pit of 60 cm or more",
             [H(2.4, 1, 4.5), W(1.0, 0.4, 2.2), BOLE(1.25, 0.4, 2.2), AGE(0.5), DENSE(0.9), count("stakes", "Tutores", "Stakes", 1, 0, 3), LEAF("crown_fresh"), BARK("bark_brown"), stuff("wood", "Tutor", "Stake", "pine", "wood", "stakes > 0")], (young_let, young_parts),
             let=dict(sh_="0.92 * bo + 0.12", sr="0.16"),
             parts=[bar("0.016", [["sr * sin(at_)", -0.05, "sr * cos(at_)"], ["sr * sin(at_)", "sh_", "sr * cos(at_)"]], [0, 0, 0], "wood", ALL, let=dict(at_="a0 + 360 * i / max(1, stakes)"), count="stakes"),
                    tube(0.006, [["ox - 0.021 * ck", 0, "oz + 0.021 * sk"], ["(sr + 0.018) * sk - 0.021 * ck", 0.012, "(sr + 0.018) * ck + 0.021 * sk"], ["(sr + 0.018) * sk + 0.021 * ck", 0.0, "(sr + 0.018) * ck - 0.021 * sk"], ["ox + 0.021 * ck", 0.012, "oz - 0.021 * sk"], ["ox - 0.021 * sk", 0.006, "oz - 0.021 * ck"], ["ox - 0.021 * ck", 0, "oz + 0.021 * sk"]], [0, "sh_ - 0.10 - 0.42 * bo * floor(i / stakes)", 0], "tie", MID,
                         let=dict(at_="a0 + 360 * i / max(1, stakes)", sk="sin(at_)", ck="cos(at_)", yk="sh_ - 0.10 - 0.42 * bo * floor(i / max(1, stakes))", ox="wa * (sin(yk / ht * 250 + p1) - sin(p1) + 0.45 * sin(yk / ht * 640 + p2) - 0.45 * sin(p2))", oz="wa * (sin(yk / ht * 250 + p2) - sin(p2) + 0.45 * sin(yk / ht * 640 + p1) - 0.45 * sin(p1))"), count="stakes * 2"),
                    lathe([[0.36, 0.001], [0.33, 0.035], [0.27, 0.045], [0.22, 0.018], [0.001, 0.012]], [0, 0, 0], "soil", MID), cyl(0.21, 0.012, [0, 0.012, 0], "mulch_bed", MID), cyl(0.36, 0.03, [0, 0.001, 0], "soil", FAR, top=0.24, hide="bottom")])

if __name__ == "__main__":
    save(pine, araucaria, cypress, topiary, bonsai, young)
