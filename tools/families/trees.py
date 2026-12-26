"""The trees that spread: trunk, limbs, branches and a crown. What tells a species from another is its numbers, its leaf and what grows on its trunk."""
from tree_kit import *

IN_BLOOM = "season == 1"


# ------------------------------------------------------------------ what grows on a trunk: each is given its formulas (see `more` in `spreading`)
def round_trunk(t, y, out="0", a="aa"):
    """A point of the bark at the height `y`, `out` metres off it."""
    return [f"{t.tx(y)} + ({t.tr(y)} + {out}) * sin({a})", y, f"{t.tz(y)} + ({t.tr(y)} + {out}) * cos({a})"]


def thorns(t):
    spot = dict(aa="360 * rand(i * 3 + 401)", yt_="bo * (0.12 + 1.05 * rand(i * 3 + 402))", ln="0.035 + 0.035 * rand(i * 3 + 403)")
    return [wood(*round_trunk(t, "yt_", "0 - 0.01"), *round_trunk(t, "yt_", "ln"), "0.45 * ln", "0.001", "bark", NEAR, 64, spot, lap=0)]


def peeling(t):
    """Strips of old bark that hang on the pale new one, most of them near the foot."""
    spot = dict(aa="137.5 * i + 60 * rand(i * 3 + 401)", yb_="0.12 + 0.62 * bo * pow((i + 0.5) / 26, 1.6)", yc_="yb_ + (0.05 + 0.12 * rand(i * 3 + 402)) * bo", rs_="0.10 * r0 * (0.8 + 0.8 * rand(i * 3 + 403))")
    return [wood(*round_trunk(t, "yb_", "0 - 0.62 * rs_"), *round_trunk(t, "yc_", "0 - 0.62 * rs_"), "rs_", "rs_ * 0.7", "peel", MID, 26, spot, lap=0)]


def berries(t):
    """Jabuticaba: the fruit sits on the bare trunk."""
    spot = dict(aa="360 * rand(i * 3 + 401)", yt_="0.15 * bo + (yt - 0.15 * bo) * rand(i * 3 + 402)", rf="0.012 + 0.007 * rand(i * 3 + 403)")
    return [ball("rf", round_trunk(t, "yt_", "0.7 * rf"), "grove_jabuticaba", MID, let=spot, count="kind == 3 ? round(load * min(125, 575 - 410 * dense - nt - 5 * mm)) : 0")]


def old_fig(t):
    """Stems that grew together, plates of root round the foot, and roots that came down from the limbs."""
    plate = dict(aa="a0 + 360 * (i + 0.5 * rand(i + 420)) / 7", lr="min(0.8 * cr, r0 * (3.0 + 2.2 * rand(i + 421)) * (0.6 + 0.6 * age))", hb="min(0.8 * bo, r0 * (2.0 + 2.0 * rand(i + 422)))", sk="sin(aa)", ck="cos(aa)")
    stem = dict(aa="a0 + 25 + 360 * (i + 0.6 * rand(i + 430)) / 4", up_y="bo * (0.92 + 0.12 * rand(i + 431))")
    fall = {"m": "i", **t.limb, "tt": "0.42 + 0.3 * rand(i + 440)", "x9": t.on("tt")[0], "y9": t.on("tt")[1], "z9": t.on("tt")[2]}
    return [sheet("0.05 + 0.12 * r0", [["r0 * sk", "hb", "r0 * ck"], ["r0 * sk", -0.05, "r0 * ck"], ["lr * sk", -0.05, "lr * ck"], ["lr * sk", 0.03, "lr * ck"]], [0, 0, 0], "bark", MID, let=plate, count=7), prism("0.05 + 0.12 * r0", [["r0", -0.05], ["lr", -0.05], ["lr", 0.03], ["r0", "hb"]], [0, 0, 0], "bark", FAR, let=plate, count=7, turn=[0, "aa - 90", 0]),
            wood("1.12 * r0 * sin(aa)", "-0.05", "1.12 * r0 * cos(aa)", f"{t.tx('up_y')} + 0.52 * r0 * sin(aa + 30)", "up_y", f"{t.tz('up_y')} + 0.52 * r0 * cos(aa + 30)", "0.46 * r0", "0.34 * r0", "bark", MID, 4, stem),
            wood("x9", "y9", "z9", "x9 + 0.2 * (rand(i + 441) - 0.5)", "-0.05", "z9 + 0.2 * (rand(i + 442) - 0.5)", "0.10 * r0", "0.13 * r0", "bark", MID, "round(age * mm * 0.9)", fall, lap=0)]


def species(id, en, source, sizes, leaf, colours, *, season=None, lean=15, dense=0.85, age=0.5, options=(), **shape):
    """`sizes`: (height, crown, first limb), each (as it comes, least, most). `colours`: leaf, bark and, where it blooms, flower. `season` as it comes:
    "leaf", "bloom" or "bare"; None for a tree that is always in leaf. The rest goes to `spreading`."""
    blooms = len(colours) > 2
    given = []
    if season:
        given.append(SEASON(season, blooms))
        shape["bare"] = "season == 2" if blooms else "season == 1"
    in_leaf = f"!({shape['bare']})" if season else None
    if blooms:
        shape["bloom"] = IN_BLOOM
    params = [H(*sizes[0]), W(*sizes[1]), BOLE(*sizes[2]), AGE(age), *given, *options, DENSE(dense, in_leaf), LEAN(0, lean), LEAF(colours[0], "season == 0" if shape.get("blossom", ("", ""))[1] == "2" else in_leaf), *([FLOWER(colours[2], IN_BLOOM)] if blooms else []), BARK(colours[1])]
    return tree(id, en, source, params, spreading(leaf, **shape))


broadleaf = species("tree_broadleaf", "Broadleaf tree", "Medidas usuais: árvore de copa larga de rua, 4 a 15 m de altura, copa de 3 a 12 m, primeiro galho a 1,80 m ou mais sobre a calçada",
                    [(5, 2, 18), (3, 1, 16), (1.7, 0.4, 5)], "bough", ["crown_mid", "bark_brown"], season="leaf")
oak = species("tree_oak", "Oak", "Medidas usuais: carvalho adulto de parque com 8 a 20 m de altura e copa de 8 a 18 m, tronco grosso de 40 a 90 cm e galhos quase deitados",
              [(9, 3, 20), (9.5, 2, 18), (2, 0.6, 5)], "oakleaf", ["crown_mid", "bark_dark"], season="leaf", card=(0.32, 0.23, 0.04, 2.1), thick=0.0165, flare=1.5, roots=5, into=0.38, limbs=(4, 0.5, 8), rise=(0.0, 0.55), arch=0.72, crook=0.17, share=0.66, crown=0.36, low=-0.55, full=1.15)
IPE = dict(thick=0.0095, flare=1.25, roots=2, into=0.5, rise=(0.3, 0.75), arch=0.42, inner=0.68, crook=0.12, crown=0.34, low=-0.25, full=0.95)
ipe_yellow = species("tree_ipe_yellow", "Yellow ipê", "Medidas usuais: ipê-amarelo de calçada com 5 a 12 m de altura, copa de 4 a 8 m, tronco de 20 a 40 cm; floresce sem folhas, de julho a setembro",
                     [(8, 2.5, 16), (6, 1.5, 12), (2.6, 0.8, 6)], "bough", ["crown_mid", "bark_grey", "bloom_yellow"], season="bloom", blossom=("blossom", "2"), **IPE)
ipe_pink = species("tree_ipe_pink", "Pink ipê", "Medidas usuais: ipê-roxo com 8 a 20 m de altura, copa arredondada de 5 a 12 m, tronco reto de 30 a 60 cm; floresce sem folhas, de junho a agosto",
                   [(10, 3, 22), (7.5, 1.5, 14), (3.2, 0.8, 8)], "bough", ["crown_dark", "bark_grey", "bloom_magenta"], season="bloom", blossom=("blossom", "2"), **{**IPE, "low": -0.45, "crown": 0.42, "thick": 0.0105})
jacaranda = species("tree_jacaranda", "Jacaranda", "Medidas usuais: jacarandá-mimoso com 8 a 15 m de altura, copa aberta de 8 a 12 m, tronco de 30 a 50 cm; floresce em lilás de setembro a novembro",
                    [(9, 3, 18), (9, 2, 15), (2.6, 0.8, 6)], "feather", ["crown_fresh", "bark_brown", "bloom_lilac"], season="bloom", blossom=("panicle", "0.80 + 0.2 * v"), thick=0.0095, roots=2, into=0.36, rise=(0.15, 0.75), arch=0.5, inner=0.68, crook=0.2, crown=0.36, low=-0.35, wander=0.03)
flamboyant = species("tree_flamboyant", "Flamboyant", "Medidas usuais: flamboyant com 6 a 12 m de altura e copa em guarda-sol de 8 a 15 m, mais larga que alta, raízes tabulares; floresce de outubro a janeiro",
                     [(6.5, 2.5, 13), (11, 2, 18), (2.1, 0.7, 5)], "feather", ["crown_mid", "bark_smooth", "bloom_flame"], season="bloom", blossom=("bloom", "0.20 + 0.75 * v"), thick=0.013, flare=1.7, roots=6, into=0.22, limbs=(4, 0.5, 8), rise=(0.25, 0.8), arch=0.62, inner=0.7, crook=0.13, crown=0.40, low=-0.12, full=1.25)
quaresmeira = species("tree_quaresmeira", "Quaresmeira", "Medidas usuais: quaresmeira de calçada com 4 a 10 m de altura, copa de 3 a 7 m, tronco fino de 15 a 35 cm; flores roxas de cinco pétalas, duas vezes ao ano",
                      [(6, 2, 12), (5, 1.2, 9), (1.8, 0.5, 4)], "mango", ["crown_deep", "bark_brown", "bloom_purple"], season="bloom", blossom=("bloom", "0.42 + 0.35 * v"), roots=2, limbs=(4, 0.6, 8), crown=0.42, low=-0.75, crook=0.12)
sibipiruna = species("tree_sibipiruna", "Sibipiruna", "Medidas usuais: sibipiruna de rua com 8 a 16 m de altura, copa arredondada de 8 a 14 m, tronco de 30 a 60 cm; espigas amarelas de agosto a novembro",
                     [(10, 3, 20), (9.5, 2, 16), (2.8, 0.8, 7)], "feather", ["crown_mid", "bark_grey", "bloom_yellow"], season="bloom", blossom=("panicle", "0.15 + 0.8 * v"), thick=0.0115, rise=(0.05, 0.65), crown=0.40, low=-0.7, full=1.1)
mango = species("tree_mango", "Mango tree", "Medidas usuais: mangueira adulta com 8 a 20 m de altura, copa densa e redonda de 8 a 15 m, tronco de 50 a 90 cm; manga de 8 a 14 cm",
                [(9.5, 2.5, 20), (10, 1.8, 18), (2, 0.5, 5)], "mango", ["crown_dark", "bark_dark"], dense=1, options=[ratio("load", "Mangas", "Mangoes", 0.6)], card=(0.32, 0.24, 0.04, 2.1), thick=0.015, roots=5, into=0.4, limbs=(4, 0.5, 8), crown=0.36, low=-0.95, full=1.3, crook=0.08,
                fruit=("grove_mango", "0.055", "load * 70"), near=(250, 55, 100))
fruit_tree = species("tree_fruit", "Fruit tree", "Medidas usuais de pomar: laranjeira, limoeiro e goiabeira com 3 a 5 m de altura e copa de 2,50 a 4 m, jabuticabeira com 3 a 8 m; laranja de 7 a 9 cm, limão de 5 a 6 cm, goiaba de 6 a 8 cm, jabuticaba de 2 a 3,5 cm",
                     [(3.6, 1.4, 8), (3.3, 1, 7), (0.9, 0.3, 2)], "smallleaf", ["crown_dark", "bark_smooth"], dense=0.9, more=berries,
                     options=[choice("kind", "Fruta", "Fruit", "orange", ("orange", "Laranja", "Orange"), ("lemon", "Limão", "Lemon"), ("guava", "Goiaba", "Guava"), ("jabuticaba", "Jabuticaba", "Jabuticaba")), ratio("load", "Frutas no pé", "Fruit on the tree", 0.6)],
                     thick=0.0135, roots=2, into=0.45, crown=0.42, low=-0.95, full=1.15, near=(260, 60, 90), fruit=(["grove_orange", "grove_lemon", "grove_guava", "grove_orange"], "kind == 0 ? 0.042 : kind == 1 ? 0.03 : 0.036", "kind == 3 ? 0 : load * 90"))
eucalyptus = species("tree_eucalyptus", "Eucalyptus", "Medidas usuais: eucalipto adulto com 15 a 40 m de altura, copa rala e alta de 5 a 12 m, tronco reto de 30 a 80 cm que solta a casca em tiras",
                     [(20, 5, 36), (7, 1.5, 14), (9, 1.5, 20)], "gum", ["crown_blue", "bark_pale"], lean=8, more=peeling, thick=0.0085, flare=1.4, roots=0, into=0.72, wander=0.008, limbs=(8, 0.5, 12), rise=(0.0, 0.9), arch=0.32, inner=0.6, share=0.36, crown=0.5, low=-0.95, full=1.0, hanging="1.1 * cs + 0.2", swing=95, tips=(16, 3, 34), card=(0.3, 0.2, 0.03, 1.6), near=(280, 70, 100))
willow = species("tree_willow", "Willow", "Medidas usuais: salgueiro-chorão com 6 a 12 m de altura, copa de 6 a 10 m, ramos que pendem de 2 a 5 m até perto do chão",
                 [(8, 2.5, 15), (8.5, 2, 13), (2.4, 0.8, 5)], "willow", ["crown_fresh", "bark_brown"], season="leaf", thick=0.013, into=0.36, rise=(0.25, 0.8), arch=0.95, inner=0.62, crown=0.5, low=-0.12, full=1.0, hanging="min(0.55 * tall, 0.95 * cr)", swing=9, wide=0.25, cap=("gum", 70), card=(0.25, 0.09, 0.03, 1.0), near=(250, 50, 90))
paineira = species("tree_paineira", "Silk floss tree", "Medidas usuais: paineira-rosa com 10 a 20 m de altura, copa de 8 a 14 m, tronco esverdeado, bojudo e com acúleos, de 50 a 120 cm; floresce de fevereiro a maio",
                   [(12, 3.5, 22), (10, 2, 16), (3.4, 1, 7)], "bough", ["crown_mid", "bark_green", "bloom_pink"], season="bloom", blossom=("bloom", "0.62 + 0.2 * v"), more=thorns, near=(270, 30, 100), thick=0.0125, belly=0.42, flare=1.35, roots=4, into=0.45, rise=(0.05, 0.6), arch=0.6, crook=0.14, share=0.5, crown=0.40, low=-0.45)
fig = species("tree_fig", "Fig tree", "Medidas usuais: figueira adulta com 10 a 20 m de altura e copa de 12 a 25 m, vários troncos soldados de 1 a 2 m no conjunto e raízes tabulares de 1 a 3 m",
              [(11.5, 3, 22), (15, 2, 26), (3, 0.6, 5)], "canopy", ["crown_dark", "bark_smooth"], dense=1, lean=8, more=old_fig, thick=0.021, flare=1.5, roots=0, into=0.3, limbs=(3, 0.3, 6), rise=(0.0, 0.55), arch=0.66, inner=0.66, crook=0.14, share=0.62, crown=0.34, low=-0.45, full=1.2, card=(0.28, 0.24, 0.04, 2.7), near=(270, 60, 110))
dead = tree("tree_dead", "Dead tree", "Medidas usuais: árvore seca de 5 a 15 m de altura, sem folhas, madeira acinzentada pelo tempo, galhos quebrados",
            [H(7.5, 2, 18), W(6, 1, 14), BOLE(2.2, 0.5, 5), AGE(0.6), ratio("dense", "Ramos finos", "Fine twigs", 0.6), LEAN(4), BARK("bark_dry")],
            spreading(None, bare="1", thick=0.013, roots=5, into=0.55, rise=(0.05, 0.85), arch=0.45, crook=0.3, share=0.55, crown=0.4, low=-0.35, wander=0.035, tips=(16, 4, 44)))

ALL_TREES = [broadleaf, oak, ipe_yellow, ipe_pink, jacaranda, flamboyant, quaresmeira, sibipiruna, mango, fruit_tree, eucalyptus, willow, paineira, fig, dead]
if __name__ == "__main__":
    save(*ALL_TREES)
