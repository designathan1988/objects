"""Trees of the other climates: of the northern wood, of the Mediterranean, of the savanna, of the desert, of the coast and of the East. Their leaves, twigs and barks are photographs."""
from tree_kit import *
from tree_growth import limbed, tiers
from crown_kit import aimed, boughs, grown, head, skirt
from trees import own_way, species, old_fig
from trees2 import palm, grown as palm_tree, THICK, FRONDS




def folds(many, high=0.85, out=0.70):
    """The folds of an old swollen trunk: ridges that run up it from its foot."""
    def grow(t):
        spot = dict(aa=f"a0 + 360 * (i + 0.5 * rand(i + 420)) / {many}", hf=f"bo * {high} * (0.75 + 0.45 * rand(i + 421))", rf="r0 * (0.26 + 0.10 * rand(i + 422))", kf=f"{out} * r0 * (0.95 + 0.12 * rand(i + 423))")
        return [wood("sin(aa) * kf * 1.18", "-0.05", "cos(aa) * kf * 1.18", f"{t.tx('hf')} + sin(aa + 9) * 0.92 * ({t.tr('hf')} - 0.45 * rf)", "hf", f"{t.tz('hf')} + cos(aa + 9) * 0.92 * ({t.tr('hf')} - 0.45 * rf)", "rf * 1.15", "rf * 0.45", "bark", MID, many, spot, lap=0.1)]
    return grow


# ------------------------------------------------------------------ of the northern wood
maple = species("tree_maple", "Maple", "Published sizes of the Norway maple: 12 to 25 m high, crown of 8 to 15 m, trunk of 40 to 90 cm; leaves of 7 to 14 cm, yellow to red in autumn",
                [(12, 3.5, 26), (9.5, 2, 16), (2.4, 0.6, 7)], "maple", ["crown_scarlet", "bark_maple"], season="leaf", thick=0.0125, into=0.50, limbs=(5, 0.45, 8), rise=(-0.45, 0.72), arch=0.45, crown=0.40, low=-0.85, full=1.1, layer="full", droop=-10)
cherry = species("tree_cherry", "Cherry tree", "Published sizes of the Japanese cherry: 4 to 10 m high, crown of 5 to 10 m, wider than high, trunk of 25 to 60 cm with level pores; it blooms before its leaves, for a week or two in spring",
                 [(6.2, 2.5, 12), (8.2, 2, 13), (1.5, 0.5, 3.5)], "serrate", ["crown_mid", "bark_cherry", "bloom_blush"], season="bloom", dense=1, blossom=("blossom", "2"), thick=0.0165, flare=1.35, roots=3, crooked=0.05, into=0.12, limbs=(5, 0.4, 8), rise=(0.0, 0.62), arch=0.46, inner=0.62, share=0.66, snake=0.07, fork=44, lift=8, spread=0.60, crown=0.42, low=-0.4, full=1.15, layer="full", droop=0, card=(0.36, 0.17, 0.03, 1.5))
birch = species("tree_birch", "Birch", "Published sizes of the silver birch: 15 to 25 m high, light crown of 5 to 9 m, slender trunk of 20 to 40 cm, white with black brows, twigs that hang",
                [(13.5, 4, 28), (6.2, 1.6, 11), (3.2, 0.8, 9)], "serrate", ["crown_mid", "bark_birch"], season="leaf", lean=8, thick=0.0092, flare=1.3, roots=3, crooked=0.02, into=0.80, limbs=(7, 0.4, 9), rise=(-0.75, 0.80), arch=0.56, inner=0.60, share=0.40, fork=40, lift=0, spread=0.56, crown=0.36, low=-0.95, layer="airy", droop=-38, tilt=40, card=(0.36, 0.20, 0.025, 1.5))
beech = species("tree_beech", "Beech", "Published sizes of the European beech: 25 to 35 m high in the open with a crown of 15 to 22 m that comes low, smooth grey trunk of 60 to 150 cm; the copper beech is dark red",
                [(17, 5, 36), (15, 3, 24), (2.6, 0.5, 9)], "serrate", ["crown_mid", "bark_beech"], season="leaf", dense=1, thick=0.0145, flare=1.55, roots=6, crooked=0.02, into=0.55, limbs=(6, 0.3, 9), rise=(-0.55, 0.72), arch=0.55, crown=0.36, low=-0.95, full=1.2, layer="full", droop=-4, tilt=20, card=(0.36, 0.18, 0.03, 2.4))

spruce = tree("tree_spruce", "Spruce", "Published sizes of the Norway spruce: 30 to 50 m high at its full age, 8 to 15 m in a garden, crown of 4 to 9 m that is a cone down to the ground, trunk of 40 to 120 cm; its twigs hang like curtains from the boughs",
              [H(12, 1.5, 45), W(5.8, 0.8, 11), BOLE(0.5, 0.1, 14), AGE(0.4), DENSE(1), ratio("snow", "Neve nos galhos", "Snow on the boughs", 0), LEAN(0, 6), LEAF("crown_deep"), BARK("bark_pine")],
              tiers("fir", thick=0.0115, foot=1.5, many="clamp(round(34 + 4.4 * tall), 32, 82)", reach="0.06 + 0.94 * pow(1 - t, 0.86)", rise="lerp(-16, 46, pow(t, 1.6))", roots=5, snow="snow > 0"))
redwood = tree("tree_redwood", "Giant redwood", "Published sizes of the giant sequoia: 50 to 85 m high, trunk of 5 to 8 m at its foot, bare for a third to a half of its height, red bark up to 60 cm thick, narrow crown of 12 to 20 m with a blunt head",
               [H(46, 6, 90), W(16, 2.5, 24), BOLE(14, 0.5, 45), AGE(0.7), DENSE(1), LEAN(0, 4), LEAF("crown_deep"), BARK("bark_redwood")],
               tiers("cedar", thick=0.0370, foot=1.55, many="clamp(round(40 + 2.0 * tall), 40, 112)", reach="(0.72 + 0.32 * rand(j * 3 + 105)) * (0.36 + 0.64 * pow(1 - t, 0.5)) * (0.72 + 0.28 * min(1, 6 * t))", rise="lerp(-20, 52, t)", bodied="fir", taper=0.95, crook=0.05))

# ------------------------------------------------------------------ of the savanna and the desert
baobab = species("tree_baobab", "Baobab", "Published sizes of the African baobab: 10 to 25 m high, swollen folded trunk of 3 to 9 m across, short thick limbs that look like roots; bare for most of the year",
                 [(12.5, 4, 25), (17, 3, 28), (5.4, 1.5, 12)], "leafy", ["crown_mid", "bark_beech"], season="leaf", lean=6, thick=0.070, flare=1.12, roots=0, crooked=0.004, into=0.10, limbs=(6, 0.2, 8), rise=(-0.10, 0.58), arch=0.40, inner=0.60, share=0.36, snake=0.10, fork=52, lift=8, spread=0.52, crown=0.42, low=-0.5, full=1.35, card=(0.36, 0.13, 0.03, 1.7), stout=(0.30, 0.52, 0.16), more=folds(9), others=20)
bottle = [[0.001, -0.05], ["r0 * 1.16", -0.05], ["r0 * 1.06", "0.10 * bo"], ["r0 * 1.0", "0.30 * bo"], ["r0 * 0.99", "0.55 * bo"], ["r0 * 0.95", "0.80 * bo"], ["r0 * 0.90", "0.97 * bo"], ["r0 * 0.78", "bo + 0.22 * r0"], ["r0 * 0.56", "bo + 0.46 * r0"], [0.001, "bo + 0.62 * r0"]]
baobab["parts"][:1] = [lathe(bottle, [0, 0, 0], "bark", ALL, turn=[0, 0, "0 - lean"], grain="y")]
acacia = species("tree_acacia", "Umbrella thorn", "Published sizes of the umbrella thorn acacia: 5 to 20 m high, flat crown 1 to 2 times as wide as the tree is high, trunk of 20 to 60 cm that forks low",
                 [(6.8, 2.5, 16), (11, 2.5, 20), (2.5, 0.7, 6)], "feather", ["crown_olive", "bark_dark"], lean=14, thick=0.0150, flare=1.35, roots=3, crooked=0.05, into=0.08, limbs=(5, 0.35, 7), rise=(0.10, 0.45), arch=0.46, inner=0.62, share=0.64, snake=0.08, fork=50, lift=6, spread=0.62, crown=0.68, low=-0.12, full=1.9, droop=2, tilt=14, card=(0.36, 0.13, 0.03, 1.5))

DATE = dict(c="i % bunches", ab="a0 + 40 + 360 * c / bunches", bx="off + sin(ab) * (r0 + 0.10)", bz="cos(ab) * (r0 + 0.10)", by="yt - 0.10")
STUB = dict(k="i", ys="yt * (0.12 + 0.86 * (i + 0.5) / 150)", as_="i * 137.508", rt="r0 * lerp(1, 0.9, ys / yt)", xs="off * pow(ys / yt, 1.2)")
own, body = palm(trunk="d / 2", foot=1.25, slim=0.95, rings=0.4, relief=1.03, many="fronds", first=84, last=-52, sag=(10, 20), reach=0.93, leaf_="frond_stiff", fold=(20, 14))
date_palm = palm_tree("tree_date_palm", "Date palm", "Published sizes of the date palm: 15 to 25 m high, trunk of 30 to 50 cm covered with the stubs of old leaves, stiff grey green leaves of 3 to 5 m, 5 to 10 bunches of dates of 8 to 12 kg",
                  [H(11, 3, 25), W(7.6, 3, 10), THICK(0.42, 0.25, 0.6), FRONDS(40, 14, 48), count("bunches", "Cachos de tâmaras", "Bunches of dates", 7, 0, 10), LEAN(2, 12), LEAF("crown_silver"), BARK("bark_palm")], (own, body),
                  parts=[grown([["xs + sin(as_) * rt * 0.80", "ys", "cos(as_) * rt * 0.80"], ["xs + sin(as_) * (rt * 1.16 + 0.02)", "ys + 0.13", "cos(as_) * (rt * 1.16 + 0.02)"]], [0.060, 0.028], "bark", MID, 150, STUB, around=8, steps=1, hide="bottom"),
                         tube(0.013, [["off", "by", "0"], ["bx + 0.35 * sin(ab)", "by + 0.10", "bz + 0.35 * cos(ab)"], ["bx + 0.52 * sin(ab)", "by - 0.35", "bz + 0.52 * cos(ab)"]], [0, 0, 0], "dates", MID, let={"c": "i", **{k: v.replace("i % bunches", "i") for k, v in DATE.items() if k != "c"}}, count="bunches"),
                         ball("0.018 + 0.006 * rand(i + 700)", ["bx + 0.52 * sin(ab) + 0.17 * sqrt(rand(i * 3 + 701)) * sin(i * 137.5) * (0.4 + 0.6 * sin(180 * qd))", "by - 0.34 - 0.62 * qd", "bz + 0.52 * cos(ab) + 0.17 * sqrt(rand(i * 3 + 701)) * cos(i * 137.5) * (0.4 + 0.6 * sin(180 * qd))"], "dates", NEAR, let={**DATE, "qd": "rand(i * 3 + 702)"}, count="bunches * 7"),
                         lathe([[0.001, "0 - 0.34"], [0.10, "0 - 0.24"], [0.145, "0 - 0.06"], [0.12, 0.14], [0.05, 0.28], [0.001, 0.33]], ["bx + 0.52 * sin(ab)", "by - 0.66", "bz + 0.52 * cos(ab)"], "dates", ALL, let={"c": "i", **{k: v for k, v in DATE.items() if k != "c"}}, count="bunches")])


def daggers(t):
    """What the Joshua tree carries: a ball of daggers at the end of every arm, and the dead ones of other years lying back along it."""
    grown_, dead_ = [head(3), head(5)], [skirt(7), skirt(9)]
    way = dict(wx="px - kx", wy="py - ky + 0.4 * hd", wz="pz - kz")
    parts = []
    for n in range(2):
        own = {"j": f"i * 2 + {n}", **t.where, **way, "hd": "min(0.62 + 0.045 * ht, 0.30 * w) * (0.85 + 0.3 * rand(i * 5 + 700))"}
        own = {k: v for k, v in own.items() if k not in way} | way
        pose, turn = aimed("atan2(wx, wz)", "atan2(wy, sqrt(wx * wx + wz * wz))", f"360 * rand(i * 5 + {710 + n})")
        parts += [boughs("yucca", "leaf", "hd", "ceil(nt / 2)", {**own, **pose}, ["px", "py", "pz"], turn, ALL, grown_[n], f"i * 2 + {n} < nt"),
                  boughs("yucca", "dry", "lb * 0.62 * kk", "ceil(nt / 2)", {**own, **pose}, t.out("0.42"), turn, MID, dead_[n], f"i * 2 + {n} < nt && dense > 0.4")]
    return parts


joshua = tree("tree_joshua", "Joshua tree", "Published sizes of the Joshua tree: 5 to 12 m high, trunk of 30 to 90 cm clad in dead leaves, arms that fork and fork again, heads of stiff dagger leaves of 15 to 35 cm at every end",
              [H(6.2, 1.8, 13), W(5.8, 1.4, 10), BOLE(1.9, 0.4, 4), AGE(0.5), DENSE(0.9), LEAN(3, 12), LEAF("crown_agave"), stuff("dry", "Folhas secas", "Dead leaves", "leaf_straw", "leaf"), BARK("bark_oak")],
              own_way(limbed(None, leafless=True, more=daggers, thick=0.021, flare=1.5, roots=0, crooked=0.03, into=0.16, limbs=(4, 0.4, 6), rise=(-0.25, 0.72), arch=0.40, inner=0.52, share=0.70, snake=0.10, per=5, fork=52, lift=26, spread=0.46, crown=0.42, low=-0.6, stout=(0.62, 0.78, 0.80), card=(0.30, 0.16, 0.03, 1.2)), "tree_joshua"))

# ------------------------------------------------------------------ of the Mediterranean
olive = species("tree_olive", "Olive tree", "Published sizes of the olive tree: 4 to 10 m high, crown of 4 to 9 m, short twisted trunk of 40 to 150 cm in old trees; narrow leaves of 4 to 10 cm, grey green above and silver below",
                [(5.2, 1.6, 12), (5.8, 1.4, 11), (1.25, 0.4, 3)], "olive", ["crown_silver", "bark_oak"], lean=16, age=0.8, thick=0.0215, flare=1.45, roots=4, sprawl=0.7, crooked=0.085, into=0.10, limbs=(5, 0.5, 7), rise=(-0.25, 0.70), arch=0.46, share=0.66, snake=0.12, fork=48, lift=14, crown=0.38, low=-0.65, more=folds(5, 0.95, 0.66), others=16, card=(0.36, 0.18, 0.035, 1.5), droop=6, tilt=40)
stone_pine = species("tree_stone_pine", "Stone pine", "Published sizes of the stone pine: 12 to 25 m high, bare trunk of 40 to 100 cm for two thirds of it, crown like an open umbrella of 8 to 16 m",
                     [(15, 4, 26), (12.5, 2.5, 20), (9.6, 1.2, 18)], "pine", ["crown_deep", "bark_pine"], lean=14, thick=0.0105, flare=1.35, roots=4, crooked=0.010, into=0.10, limbs=(6, 0.35, 8), rise=(0.0, 0.50), arch=0.40, inner=0.64, share=0.50, fork=48, lift=16, spread=0.58, crown=0.45, low=-0.15, full=1.55, layer="full", droop=16, tilt=34, card=(0.36, 0.15, 0.03, 1.8))

# ------------------------------------------------------------------ in rows
poplar = tree("tree_poplar", "Lombardy poplar", "Published sizes of the Lombardy poplar: 20 to 35 m high, a column of 3 to 5 m whose limbs all climb beside the trunk, leaves almost from the ground, trunk of 40 to 100 cm; planted 3 to 5 m apart along roads",
              [H(19, 4, 36), W(3.9, 1, 7), BOLE(1.5, 0.3, 6), AGE(0.5), DENSE(1), LEAN(0, 5), LEAF("crown_mid"), BARK("bark_oak")],
              tiers("heart", thick=0.0125, foot=1.4, many="clamp(round(26 + 3.4 * tall), 32, 80)", reach="(0.66 + 0.34 * sin(180 * pow(t, 0.75))) * (1 - 0.62 * pow(t, 4))", rise="68", bodied="full", along=((0.30, 0.66), (0.0, 0.52)), roll=80, roots=4, taper=1.0, crook=0.2))
ginkgo = species("tree_ginkgo", "Ginkgo", "Published sizes of the ginkgo: 15 to 30 m high, upright crown of 7 to 12 m, straight trunk of 40 to 100 cm; leaves like fans of 5 to 8 cm that all turn yellow at once",
                 [(13, 3.5, 32), (7.6, 1.8, 15), (2.6, 0.6, 7)], "ginkgo", ["crown_yellow", "bark_oak"], season="leaf", lean=6, thick=0.0120, flare=1.35, crooked=0.018, into=0.72, limbs=(7, 0.4, 9), rise=(-0.70, 0.76), arch=0.42, inner=0.56, share=0.46, fork=38, lift=16, spread=0.52, crown=0.34, low=-0.97, layer="full", card=(0.36, 0.18, 0.03, 1.6))


# ------------------------------------------------------------------ that stand on roots
def pillars(t):
    """Roots that came down from the limbs, reached the ground and grew into trunks, and those that still hang."""
    down = {"m": "i % mm", "qq": "floor(i / mm)", **t.limb, "tt": "0.34 + 0.24 * qq + 0.12 * rand(i + 440)", "x9": t.on("tt")[0], "y9": t.on("tt")[1], "z9": t.on("tt")[2], "xg": "x9 + 0.04 * w * (rand(i + 441) - 0.5)", "zg": "z9 + 0.04 * w * (rand(i + 442) - 0.5)", "rg": "r0 * (0.13 + 0.17 * rand(i + 443)) * (0.6 + 0.8 * roots)"}
    thin = {"m": "i % mm", **t.limb, "tt": "0.25 + 0.72 * rand(i * 3 + 460)", "x9": t.on("tt")[0], "y9": t.on("tt")[1], "z9": t.on("tt")[2], "lh": "(0.35 + 0.55 * rand(i * 3 + 461)) * (y9 - 0.3)"}
    foot = {"m": "floor(i / 3) % mm", "qq": "floor(floor(i / 3) / mm)", **t.limb, "k3": "floor(i / 3)", "tt": "0.34 + 0.24 * qq + 0.12 * rand(k3 + 440)", "xg": f"({t.on('tt')[0]}) + 0.04 * w * (rand(k3 + 441) - 0.5)", "zg": f"({t.on('tt')[2]}) + 0.04 * w * (rand(k3 + 442) - 0.5)", "rg": "r0 * (0.13 + 0.17 * rand(k3 + 443)) * (0.6 + 0.8 * roots)", "a3": "i * 120 + 50 * rand(i + 470)"}
    n = "round(roots * mm * 2.0)"
    return [*old_fig(t)[:2],
            wood("x9", "y9", "z9", "lerp(x9, xg, 0.5) + 0.3 * rg", "y9 * 0.45", "lerp(z9, zg, 0.5)", "rg * 0.75", "rg * 0.85", "bark", ALL, n, down, lap=0.2), wood("lerp(x9, xg, 0.5) + 0.3 * rg", "y9 * 0.45", "lerp(z9, zg, 0.5)", "xg", "-0.05", "zg", "rg * 0.85", "rg * 1.25", "bark", ALL, n, down, lap=0.2),
            wood("xg", "1.6 * rg", "zg", "xg + 2.4 * rg * sin(a3)", "-0.05", "zg + 2.4 * rg * cos(a3)", "rg * 0.5", "rg * 0.22", "bark", NEAR, f"3 * {n}", foot, lap=0.1),
            tube("0.010 + 0.02 * rand(i + 480)", [["x9", "y9", "z9"], ["x9 + 0.06", "y9 - 0.5 * lh", "z9 + 0.05"], ["x9 - 0.03", "y9 - lh", "z9"]], [0, 0, 0], "bark", MID, let=thin, count="round(roots * 30)")]


banyan = species("tree_banyan", "Banyan", "Published sizes of the banyan: 15 to 30 m high, crown of 20 to 40 m and far more in old trees, carried by hundreds of roots that came down from its limbs and became trunks of 20 to 60 cm",
                 [(13.5, 4, 28), (21, 4, 40), (3.6, 1, 7)], "canopy", ["crown_dark", "bark_smooth"], dense=1, lean=5, options=[ratio("roots", "Raízes aéreas", "Hanging roots", 0.75, 0, 1)], more=pillars, others=170, thick=0.024, flare=1.5, roots=0, crooked=0.01, into=0.12, limbs=(6, 0.12, 8), rise=(-0.10, 0.36), arch=0.56, inner=0.70, share=0.50, fork=46, spread=0.46, crown=0.40, low=-0.35, full=1.5, twigs=4, layer="full", card=(0.36, 0.14, 0.04, 2.8))

STILT = dict(aa="a0 + i * 137.508 + 25 * (rand(i + 500) - 0.5)", yu="st * (0.42 + 0.85 * (i + 0.5) / props) + 0.15", rq="min(st * (0.50 + 0.75 * (i + 0.5) / props) * (0.85 + 0.3 * rand(i + 501)) + r0, 0.42 * w)", rr="r0 * (0.17 + 0.13 * rand(i + 502))", sk="sin(aa)", ck="cos(aa)")
mangrove = species("tree_mangrove", "Mangrove", "Published sizes of the red mangrove: 5 to 20 m high, trunk of 15 to 40 cm that stands 1 to 3 m above the mud on arched roots; it grows in the tide",
                   [(6.0, 2, 18), (6.2, 1.8, 12), (0.8, 0.3, 5)], "leafy", ["crown_dark", "bark_red"], lean=8, options=[length("stilt", "Altura das raízes", "Height of the roots", 1.5, 0.4, 4, "y", at=[0, 0, 0], step=0.05), count("props", "Raízes de apoio", "Prop roots", 24, 8, 34)], others=104, high="h - st", first=dict(st="min(stilt, 0.4 * h)"), thick=0.0145, flare=1.0, roots=0, crooked=0.05, into=0.22, limbs=(5, 0.4, 7), rise=(-0.35, 0.66), arch=0.5, snake=0.09, crown=0.40, low=-0.9, full=1.15, twigs=5, layer="full")
arch = lambda turn, far, high: [[f"0 + 0.4 * r0 * sin(aa)", "yu", "0.4 * r0 * cos(aa)"], [f"sin(aa + {0.3 * turn}) * rq * {0.34 * far}", f"yu * {1.03 * high}", f"cos(aa + {0.3 * turn}) * rq * {0.34 * far}"], [f"sin(aa + {0.7 * turn}) * rq * {0.70 * far}", f"yu * {0.80 * high}", f"cos(aa + {0.7 * turn}) * rq * {0.70 * far}"],
                                [f"sin(aa + {0.9 * turn}) * rq * {0.90 * far}", f"yu * {0.42 * high}", f"cos(aa + {0.9 * turn}) * rq * {0.90 * far}"], [f"sin(aa + {turn}) * rq * {far}", "-0.10", f"cos(aa + {turn}) * rq * {far}"]]
mangrove["parts"] = [*lifted(mangrove["parts"], "st"),
                     grown([["0", "st + 0.25 * r0", "0"], ["0", "0.72 * st", "0"], ["0", "0.44 * st", "0"], ["0", "0.30 * st", "0"]], ["r0 * 1.0", "r0 * 0.86", "r0 * 0.60", "r0 * 0.12"], "bark", ALL, around=12, steps=2, hide="top"),
                     grown(arch(0, 1, 1), ["rr", "rr * 0.92", "rr * 0.80", "rr * 0.68", "rr * 0.55"], "bark", ALL, "props", STILT, around=8, steps=2, hide="bottom top"),
                     grown(arch(30, 1.12, 0.86)[1:], ["rr * 0.62", "rr * 0.58", "rr * 0.5", "rr * 0.42"], "bark", MID, "props", STILT, around=8, steps=2, hide="top"),
                     grown(arch(-28, 1.10, 0.66)[1:], ["rr * 0.52", "rr * 0.48", "rr * 0.42", "rr * 0.36"], "bark", NEAR, "props", STILT, around=8, steps=2, hide="top")]

FAR_TREES = [maple, cherry, birch, beech, spruce, redwood, baobab, acacia, date_palm, joshua, olive, stone_pine, poplar, ginkgo, banyan, mangrove]
if __name__ == "__main__":
    save(*FAR_TREES)
