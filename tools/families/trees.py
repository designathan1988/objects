"""The trees that spread: trunk, limbs, branches and a crown. What tells a species from another is its numbers, its leaf and what grows on its trunk."""
from tree_kit import *
from tree_growth import limbed

IN_BLOOM = "season == 1"


# ------------------------------------------------------------------ what grows on a trunk: each is given its formulas (see `more` in `limbed`)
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
    return [ball("rf", round_trunk(t, "yt_", "0.7 * rf"), "grove_jabuticaba", MID, let=spot, count="kind == 3 ? round(load * 90) : 0")]


def old_fig(t):
    """Stems that grew together, plates of root round the foot, and roots that came down from the limbs."""
    plate = dict(aa="a0 + 360 * (i + 0.5 * rand(i + 420)) / 7", lr="min(0.8 * cr, r0 * (3.0 + 2.2 * rand(i + 421)) * (0.6 + 0.6 * age))", hb="min(0.8 * bo, r0 * (2.0 + 2.0 * rand(i + 422)))", sk="sin(aa)", ck="cos(aa)")
    stem = dict(aa="a0 + 25 + 360 * (i + 0.6 * rand(i + 430)) / 4", up_y="bo * (0.92 + 0.12 * rand(i + 431))")
    fall = {"m": "i", **t.limb, "tt": "0.42 + 0.3 * rand(i + 440)", "x9": t.on("tt")[0], "y9": t.on("tt")[1], "z9": t.on("tt")[2]}
    fin = [["0.4 * r0", -0.05], ["lr", -0.05], ["0.97 * lr", 0.02], *([f"r0 + (lr - r0) * {q}", f"0.03 + hb * {(1 - q) ** 2.6:.3f}"] for q in (0.6, 0.32, 0.12)), ["0.86 * r0", "1.05 * hb"]]  # high at the trunk, and long and low where it runs out
    return [prism("0.05 + 0.16 * r0", fin, [0, 0, 0], "bark", ALL, let=plate, count=7, turn=[0, "aa - 90", 0], round="0.012 + 0.03 * r0"),
            wood("1.12 * r0 * sin(aa)", "-0.05", "1.12 * r0 * cos(aa)", f"{t.tx('up_y')} + 0.52 * r0 * sin(aa + 30)", "up_y", f"{t.tz('up_y')} + 0.52 * r0 * cos(aa + 30)", "0.46 * r0", "0.34 * r0", "bark", MID, 4, stem),
            wood("x9", "y9", "z9", "x9 + 0.2 * (rand(i + 441) - 0.5)", "-0.05", "z9 + 0.2 * (rand(i + 442) - 0.5)", "0.10 * r0", "0.13 * r0", "bark", MID, "round(age * mm * 0.9)", fall, lap=0)]


def own_way(made, id):
    """Every kind draws its own lots: else all of them would carry the same limbs in the same places."""
    first = sum((n + 1) * ord(c) for n, c in enumerate(id)) % 900 + 11
    say = lambda q: q.replace("rand(", f"rand({first} + ") if isinstance(q, str) else [say(v) for v in q] if isinstance(q, (list, tuple)) else {k: say(v) for k, v in q.items()} if isinstance(q, dict) else q
    return say(made)


def species(id, en, source, sizes, leaf, colours, *, season=None, lean=15, dense=0.85, age=0.5, options=(), over=None, **shape):
    """`sizes`: (height, crown, first limb), each (as it comes, least, most). `colours`: leaf, bark and, where it blooms, flower. `season` as it comes:
    "leaf", "bloom" or "bare"; None for a tree that is always in leaf. The rest goes to `limbed`."""
    blooms = len(colours) > 2
    given = []
    if season:
        given.append(SEASON(season, blooms))
        shape["bare"] = "season == 2" if blooms else "season == 1"
    in_leaf = f"!({shape['bare']})" if season else None
    if blooms:
        shape["bloom"] = IN_BLOOM
    params = [H(*sizes[0]), W(*sizes[1]), BOLE(*sizes[2]), AGE(age), *given, *options, DENSE(dense, in_leaf), LEAN(0, lean), LEAF(colours[0], "season == 0" if shape.get("blossom", ("", ""))[1] == "2" else in_leaf), *([FLOWER(colours[2], IN_BLOOM)] if blooms else []), BARK(colours[1])]
    return tree(id, en, source, params, own_way(limbed(leaf, **shape), id), **(dict(over=over) if over else {}))


broadleaf = species("tree_broadleaf", "Broadleaf tree", "Usual sizes: broad-crowned street tree, 4 to 15 m high, crown of 3 to 12 m, first branch 1.80 m or more above the pavement",
                    [(5, 2, 18), (3, 1, 16), (1.7, 0.4, 5)], "leafy", ["crown_mid", "bark_brown"], season="leaf", into=0.42, rise=(-0.20, 0.70), layer="full")
oak = species("tree_oak", "Oak", "Usual sizes: mature park oak 8 to 20 m high with a crown of 8 to 18 m, thick trunk of 40 to 90 cm and almost horizontal branches",
              [(9, 3, 20), (9.5, 2, 18), (1.6, 0.6, 5)], "oakleaf", ["crown_mid", "bark_oak"], season="leaf", thick=0.0165, flare=1.5, roots=5, into=0.34, limbs=(4, 0.5, 8), rise=(-0.25, 0.62), arch=0.5, share=0.68, crown=0.38, low=-0.75, full=1.15, snake=0.07)
ipe_yellow = species("tree_ipe_yellow", "Yellow ipê", "Usual sizes: pavement yellow ipê 5 to 12 m high, crown of 4 to 8 m, trunk of 20 to 40 cm; flowers without leaves, from July to September",
                     [(8, 2.5, 16), (6, 1.5, 12), (2.6, 0.8, 6)], "bough", ["crown_mid", "bark_grey", "bloom_yellow"], season="bloom", blossom=("blossom", "2"), thick=0.0105, flare=1.25, roots=2, into=0.36, limbs=(4, 0.5, 7), rise=(0.05, 0.72), arch=0.40, fork=40, lift=20, crown=0.36, low=-0.45, layer="full", droop=8, card=(0.36, 0.16, 0.03, 1.4))
ipe_pink = species("tree_ipe_pink", "Pink ipê", "Usual sizes: pink ipê 8 to 20 m high, rounded crown of 5 to 12 m, straight trunk of 30 to 60 cm; flowers without leaves, from June to August",
                   [(10, 3, 22), (7.5, 1.5, 14), (3.2, 0.8, 8)], "bough", ["crown_dark", "bark_grey", "bloom_magenta"], season="bloom", blossom=("blossom", "2"), thick=0.0110, flare=1.25, roots=2, into=0.45, limbs=(4, 0.5, 8), rise=(-0.10, 0.75), arch=0.42, fork=40, lift=18, crown=0.40, low=-0.6, layer="full", droop=8, card=(0.36, 0.16, 0.03, 1.5))
jacaranda = species("tree_jacaranda", "Jacaranda", "Usual sizes: blue jacaranda 8 to 15 m high, open crown of 8 to 12 m, trunk of 30 to 50 cm; flowers in lilac from September to November",
                    [(9, 3, 18), (9, 2, 15), (2.6, 0.8, 6)], "feather", ["crown_fresh", "bark_brown", "bloom_lilac"], season="bloom", blossom=("panicle", "0.80 + 0.2 * v"), thick=0.0145, roots=3, crooked=0.045, into=0.18, limbs=(4, 0.45, 7), rise=(0.0, 0.70), arch=0.44, fork=44, lift=12, spread=0.60, share=0.66, crown=0.36, low=-0.5, snake=0.07, droop=0, tilt=20)
flamboyant = species("tree_flamboyant", "Flamboyant", "Usual sizes: flamboyant 6 to 12 m high with a parasol crown of 8 to 15 m, wider than high, buttress roots; flowers from October to January",
                     [(6.5, 2.5, 13), (12.4, 2, 18), (1.75, 0.7, 5)], "feather", ["crown_mid", "bark_smooth", "bloom_flame"], season="bloom", blossom=("bloom", "0.62 + 0.5 * v"), thick=0.018, flare=1.5, roots=6, into=0.12, limbs=(5, 0.4, 8), rise=(0.05, 0.52), arch=0.60, inner=0.62, fork=48, lift=4, spread=0.60, share=0.62, crown=0.46, low=-0.25, full=1.4, droop=-4, tilt=18)
quaresmeira = species("tree_quaresmeira", "Quaresmeira", "Usual sizes: pavement quaresmeira 4 to 10 m high, crown of 3 to 9 m, slender trunk of 15 to 35 cm; purple flowers with five petals, twice a year",
                      [(6, 2, 12), (8.2, 1.2, 10), (1.4, 0.5, 4)], "smallleaf", ["crown_deep", "bark_brown", "bloom_purple"], season="bloom", blossom=("bloom", "0.72 + 0.35 * v"), roots=2, into=0.26, limbs=(5, 0.5, 8), rise=(-0.35, 0.62), arch=0.5, crown=0.42, low=-0.8, layer="full")
sibipiruna = species("tree_sibipiruna", "Sibipiruna", "Usual sizes: street sibipiruna 8 to 16 m high, rounded crown of 8 to 14 m, trunk of 30 to 60 cm; yellow spikes from August to November",
                     [(10, 3, 20), (9.5, 2, 16), (2.8, 0.8, 7)], "feather", ["crown_mid", "bark_grey", "bloom_yellow"], season="bloom", blossom=("spike", "0.25 + 0.75 * v"), thick=0.0125, into=0.36, limbs=(5, 0.45, 8), rise=(-0.20, 0.66), crown=0.40, low=-0.7, full=1.1)
mango = species("tree_mango", "Mango tree", "Usual sizes: mature mango tree 8 to 20 m high, dense round crown of 8 to 15 m, trunk of 50 to 90 cm; mango of 8 to 14 cm",
                [(9.5, 2.5, 20), (14, 1.8, 18), (2, 0.5, 5)], "mango", ["crown_dark", "bark_dark"], dense=1, options=[ratio("load", "Mangas", "Mangoes", 0.6)], fruit=("grove_mango", "0.06", "load * 40"), others=40, thick=0.015, roots=5, into=0.36, limbs=(5, 0.45, 8), rise=(-0.40, 0.62), arch=0.55, crown=0.36, low=-0.9, full=1.15, twigs=5, layer="full", card=(0.36, 0.17, 0.03, 2.0))
fruit_tree = species("tree_fruit", "Fruit tree", "Usual orchard sizes: orange, lemon and guava trees 3 to 5 m high with a crown of 2.50 to 4 m, jabuticaba tree of 3 to 8 m; orange of 7 to 9 cm, lemon of 5 to 6 cm, guava of 6 to 8 cm, jabuticaba of 2 to 3.5 cm",
                     [(3.6, 1.4, 8), (3.3, 1, 7), (0.9, 0.3, 2)], "tiny", ["crown_dark", "bark_smooth"], dense=0.95, more=berries,
                     options=[choice("kind", "Fruta", "Fruit", "orange", ("orange", "Laranja", "Orange"), ("lemon", "Limão", "Lemon"), ("guava", "Goiaba", "Guava"), ("jabuticaba", "Jabuticaba", "Jabuticaba")), ratio("load", "Frutas no pé", "Fruit on the tree", 0.6)],
                     fruit=(["grove_orange", "grove_lemon", "grove_guava", "grove_orange"], "kind == 0 ? 0.042 : kind == 1 ? 0.03 : 0.036", "kind == 3 ? 0 : load * 70"), others=100, thick=0.0145, roots=2, into=0.30, limbs=(5, 0.5, 7), rise=(-0.45, 0.66), arch=0.5, crown=0.42, low=-0.95, full=1.1, twigs=5, layer="full")
eucalyptus = species("tree_eucalyptus", "Eucalyptus", "Usual sizes: mature eucalyptus 15 to 40 m high, sparse high crown of 5 to 15 m, straight trunk of 30 to 80 cm that sheds its bark in strips",
                     [(18, 5, 36), (14.8, 1.5, 16), (6.6, 1.5, 20)], "gum", ["crown_blue", "bark_plane"], lean=8, more=peeling, others=26, thick=0.0115, flare=1.35, roots=0, crooked=0.018, into=0.55, limbs=(6, 0.4, 8), rise=(-0.55, 0.80), arch=0.36, inner=0.56, share=0.50, fork=36, lift=24, spread=0.50, crown=0.45, low=-0.9, layer="airy", droop=-26, tilt=50, card=(0.36, 0.20, 0.03, 1.9))
willow = species("tree_willow", "Willow", "Usual sizes: weeping willow 6 to 12 m high, crown of 6 to 10 m, branches that hang 2 to 5 m almost to the ground",
                 [(8, 2.5, 15), (6.8, 2, 13), (1.9, 0.8, 5)], "willow", ["crown_mid", "bark_oak"], season="leaf", thick=0.0145, into=0.20, limbs=(5, 0.5, 8), rise=(0.10, 0.70), arch=0.80, inner=0.58, fork=44, lift=4, crown=0.50, low=-0.35, hanging=True, card=(0.36, 0.18, 0.03, 1.4), over="0.5 + 0.98 * cs")
paineira = species("tree_paineira", "Silk floss tree", "Usual sizes: pink silk floss tree 10 to 20 m high, crown of 8 to 14 m, greenish, bulging, prickly trunk of 50 to 120 cm; flowers from February to May",
                   [(12, 3.5, 22), (11.5, 2, 16), (3.4, 1, 7)], "leafy", ["crown_mid", "bark_green", "bloom_pink"], season="bloom", blossom=("bloom", "0.78 + 0.2 * v"), more=thorns, others=64, thick=0.0130, belly=0.40, flare=1.30, roots=4, into=0.40, limbs=(4, 0.45, 8), rise=(-0.15, 0.66), share=0.50, snake=0.07, crown=0.40, low=-0.55)
fig = species("tree_fig", "Fig tree", "Usual sizes: mature fig tree 10 to 20 m high with a crown of 12 to 25 m, several fused trunks of 1 to 2 m together and buttress roots of 1 to 3 m",
              [(11.5, 3, 22), (15, 2, 26), (3, 0.6, 5)], "canopy", ["crown_dark", "bark_smooth"], dense=1, lean=8, more=old_fig, others=22, thick=0.021, flare=1.5, roots=0, into=0.20, limbs=(5, 0.26, 8), rise=(-0.20, 0.52), arch=0.60, inner=0.62, share=0.60, spread=0.58, crown=0.34, low=-0.6, full=1.3, twigs=5, layer="full", card=(0.36, 0.17, 0.03, 2.4))
dead = tree("tree_dead", "Dead tree", "Usual sizes: dead tree 5 to 15 m high, without leaves, wood greyed by the weather, broken branches",
            [H(7.5, 2, 18), W(6, 1, 14), BOLE(2.2, 0.5, 5), AGE(0.6), ratio("dense", "Ramos finos", "Fine twigs", 0.6), LEAN(4), BARK("bark_dry")],
            limbed(None, naked=True, thick=0.014, roots=5, crooked=0.05, into=0.42, limbs=(4, 0.5, 8), rise=(-0.1, 0.78), arch=0.42, share=0.58, snake=0.09, fork=50, lift=14, crown=0.4, low=-0.5))

ALL_TREES = [broadleaf, oak, ipe_yellow, ipe_pink, jacaranda, flamboyant, quaresmeira, sibipiruna, mango, fruit_tree, eucalyptus, willow, paineira, fig, dead]
if __name__ == "__main__":
    save(*ALL_TREES)
