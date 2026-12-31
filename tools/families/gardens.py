"""nature.plants: gardens drawn with plants, and crops grown for their flower, their ear or their grape. Usage: python3 tools/families/gardens.py"""
from math import cos, pi, sin

from plants import *
from plants3 import ROW, ROWS, SOIL, along_row
from plant_bodies import bowed
from lib import only

sg = "(i % 2 == 0 ? -1 : 1)"
GROUND = lambda v="gravel_white", pt="Piso", en="Ground", when=None: stuff("ground_", pt, en, v, "ground sand paving earth", when)


# ------------------------------------------------------------------ corn crops: wheat
wheat = recipe("crop_wheat", "Wheat", M + "wheat 70 cm to 1.20 m high, ears of 6 to 10 cm, rows every 15 to 20 cm, 250 to 400 ears per square metre", ["w", "h", "d"],
    [W(2.4, 0.6, 8), D(2.4, 0.6, 8), H(0.9, 0.4, 1.4), ROW(0.28, 0.18, 0.5), DENSE(0.8), choice("stage", "Época", "Season", "ripe", ("green", "Verde", "Green"), ("ripe", "Maduro", "Ripe"), ("cut", "Colhido", "Harvested")), only("stage == 1", stuff("ear", "Cor da espiga", "Ear colour", "straw_ripe", "leaf hay"))],
    [SOIL, card_("wheat", ["leaf_hedge", "ear"], "h * 0.62", "h * (0.90 + 0.12 * rand(i * 7 + 3))", "stage == 2 ? 0 : rows * each", along_row("each", 0.05), ["x_", 0.024, "z_"], ["-7 * rand(i * 7 + 4)", "360 * rand(i * 7 + 5)", 0], ALL, pick="stage", thin=(1, 0.75, 0.5)),
     card_("tuft", "straw_ripe", "0.20", "0.13 + 0.05 * rand(i * 7 + 3)", "stage == 2 ? rows * each : 0", along_row("each", 0.05), ["x_", 0.02, "z_"], ["-10 * rand(i * 7 + 4)", "360 * rand(i * 7 + 5)", 0], ALL, thin=(1, 0.75, 0.5))],
    dict(ROWS, ends="min(0.2, w * 0.3)", bed="gap * 0.4", ridge="0.02", each="max(2, min(floor(250 / rows), round(w * (4 + 5 * dense))))"), over="0.16 + 0.40 * h", loose=True, facts=[area(), fact("yield", "Colheita, cerca de", "Harvest, about", "round(w * d * 0.3 * 10) / 10", "kg")])

# ------------------------------------------------------------------ lavender: grey cushions in rows, each under its own cloud of flowers
CUSHION = dict(along_row("each", 0.05), s_="size * (0.86 + 0.24 * rand(i * 7 + 3))")
lavender = recipe("lavender_row", "Lavender", M + "lavender cushions 40 to 90 cm wide and as high with their flowers, rows every 1.00 to 1.80 m, one plant every 30 to 50 cm; silver leaves", ["w", "h", "d"],
    [W(3.2, 0.6, 9), D(3.2, 0.6, 9), H(0.62, 0.3, 1.0), length("row", "Distância entre linhas", "Row spacing", 1.05, 0.5, 2.0, step=0.05), DENSE(0.8), switch("bloom", "Florida", "In flower", True), LEAF("leaf_silver"), FLOWER("flower_purple", "bloom"), stuff("bed_", "Terra", "Soil", "clay_ochre", "earth ground")],
    [box("w", 0.03, "d", [0, 0, 0], "bed_", ALL, hide="bottom", joined=True), profile([["-0.34 * gap", 0], ["-0.2 * gap", 0.05], ["0.2 * gap", 0.05], ["0.34 * gap", 0]][::-1], "w - 0.01", [0, 0.0295, "-d / 2 + gap * (i + 0.5)"], "bed_", MID, count="rows", joined=True),
     puff("s_ * 0.92", "s_ * 0.50", "s_ * 0.92", ["x_", 0.03, "z_"], "leaf", MID, let=CUSHION, count="rows * each", round="s_ * 0.24", crown="s_ * 0.06"),
     card_("tuft", "leaf", "s_ * 0.8", "s_ * 0.66", "rows * each * 2", {**CUSHION, "k_": "floor(i / 2)"}, ["(k_ % 2 == 0 ? 1 : 1) * x_", "0.05", "z_"], ["-12 - 30 * rand(i * 7 + 8)", "360 * rand(i * 7 + 5)", 0], NEAR, thin=(0.5, 0.5, 0.5)),
     card_("lavender", "flower", "s_ * 1.5", "h * (0.92 + 0.14 * rand(i * 7 + 4))", "bloom ? rows * each * 3 : 0", {**{k: v.replace("i % rows", "k_ % rows").replace("floor(i / rows)", "floor(k_ / rows)").replace("rand(i * 7", "rand(k_ * 7") for k, v in {"k_": "floor(i / 3)", **CUSHION}.items()}}, ["x_", 0.04, "z_"], ["-4 - 12 * rand(i * 7 + 6)", "i * 120 + 50 * rand(i * 7 + 5)", 0], ALL, thin=(1, 0.67, 0.34)),
     ball("s_ * 0.44", ["x_", "0.03", "z_"], "leaf", FAR, let=CUSHION, count="rows * each")],
    dict(ROWS, size="min(gap * 0.74, h * 1.0)", each="max(1, min(floor(72 / rows), round(w / (size * (1.35 - 0.6 * dense)))))", ends="size * 0.9"), over="0.10 + 0.5 * h", loose=True, facts=[area(), fact("plants", "Plantas", "Plants", "rows * each")])

# ------------------------------------------------------------------ tulips in stripes of colour
TULIP = dict(along_row("each", 0.05), s_="0.062 * (0.85 + 0.3 * rand(i * 7 + 3))", hh="h * (0.84 + 0.18 * rand(i * 7 + 4))", lx="0.05 * (rand(i * 7 + 5) - 0.5)", lz="0.05 * (rand(i * 7 + 6) - 0.5)")
CUP = [[(1, 0.02), (0.92, 0.30), (0.98, 0.62)], (1.0, 0.94)]


def tulip_cup(around, levels, tone):
    """The flower: six petals that close in a cup, their tips standing up one by one."""
    rows = [(0.18, 0.0), (0.92, 0.26), (1.0, 0.62)] if around == 12 else [(0.3, 0.0), (1.0, 0.5)]
    path = [[f"s_ * 0.5 * {q * sin(2 * pi * c / around):.4f}", f"s_ * 1.25 * {y}", f"s_ * 0.5 * {q * cos(2 * pi * c / around):.4f}"] for q, y in rows for c in range(around + 1)]
    path += [[f"s_ * 0.5 * {(0.62 if c % 2 == 0 else 0.86) * sin(2 * pi * c / around):.4f}", f"s_ * 1.25 * {1.08 if c % 2 == 0 else 0.80}", f"s_ * 0.5 * {(0.62 if c % 2 == 0 else 0.86) * cos(2 * pi * c / around):.4f}"] for c in range(around + 1)]
    return shell(around + 1, path, 0.0015, ["x_ + lx", "hh - s_ * 1.2", "z_ + lz"], ["flower", "flower2"], levels, steps=1, let=TULIP, count="rows * each", turn=["8 * (rand(i * 7 + 8) - 0.5)", "60 * rand(i * 7 + 9)", 0], pick=tone, hide="bottom")


STRIPE = "stripes ? (floor(i % rows / 2) % 2) : 0"
tulips = recipe("tulip_row", "Tulips", M + "tulips 25 to 55 cm high with one flower of 5 to 7 cm, bulbs every 8 to 15 cm, rows every 15 to 25 cm, two or three broad blue-green leaves", ["w", "h", "d"],
    [W(1.6, 0.4, 5), D(1.6, 0.4, 5), H(0.4, 0.2, 0.7), ROW(0.2, 0.14, 0.4), DENSE(0.7), switch("stripes", "Duas cores em faixas", "Two colours in stripes", True), LEAF("leaf_blue"), FLOWER("flower_red"), FLOWER("flower_yellow", "stripes", "flower2", "Segunda cor", "Second colour")],
    [SOIL, tulip_cup(12, NEAR, STRIPE), tulip_cup(6, [1, 1], STRIPE),
     tube(0.0032, [[0, 0, 0], ["lx * 0.2", "hh * 0.5", "lz * 0.2"], ["lx", "hh - s_ * 1.15", "lz"]], ["x_", 0.03, "z_"], "leaf", NEAR, let=TULIP, count="rows * each", section="square"),
     bowed("paddle", "leaf", "rows * each * 2", {"k_": "floor(i / 2)", **{k: v.replace("i % rows", "k_ % rows").replace("floor(i / rows)", "floor(k_ / rows)").replace("rand(i * 7", "rand(k_ * 7") for k, v in TULIP.items()}}, ["x_", 0.03, "z_"], "i * 180 + 90 * rand(k_ * 7 + 11)", "h * 0.17", "h * (0.62 + 0.2 * rand(i * 7 + 12))", "8 + 10 * rand(i * 7 + 13)", "34 + 24 * rand(i * 7 + 14)", MID, fold=34),
     box("w - 0.06", "h * 0.55", "gap * 0.7", [0, 0.03, "-d / 2 + gap * (i + 0.5)"], "leaf", FAR, count="rows", hide="bottom"), box("w - 0.06", "h * 0.16", "gap * 0.7", [0, "h * 0.84", "-d / 2 + gap * (i + 0.5)"], ["flower", "flower2"], FAR, count="rows", pick="stripes ? floor(i / 2) % 2 : 0", hide="bottom")],
    dict(ROWS, ends="min(0.12, w * 0.2)", bed="gap * 0.4", ridge="0.02", each="max(2, min(floor(84 / rows), round(w * (4 + 7 * dense))))"), over="0.08 + 0.26 * h", loose=True, facts=[area(), fact("flowers", "Flores", "Flowers", "rows * each")])

# ------------------------------------------------------------------ a vineyard: posts, wires, trunks, a wall of leaves and the grapes in its foot
VINE = dict(a_="i % rows", b_="floor(i / rows)", z_="-d / 2 + gap * (a_ + 0.5)")
LEAFY = dict(VINE, x_="(rand(i * 9 + 1) - 0.5) * (w - 0.1)", y_="0.50 * h + (h * 0.52) * rand(i * 9 + 2)", sd_="i % 2 == 0 ? 1 : -1", s_="(0.30 + 0.16 * rand(i * 9 + 3)) * clamp(h / 1.8, 0.7, 1.2) * big_")
vines = recipe("vineyard_row", "Vineyard", M + "trellised vines 1.60 to 2.10 m high, rows every 2.00 to 2.80 m, one vine every 1.00 to 1.50 m, posts every 5 to 6 m, first wire at 70 to 90 cm, bunches of 12 to 20 cm", ["w", "h", "d"],
    [W(5, 1.5, 14), H(1.8, 1.2, 2.4), D(2.3, 1, 8, ), length("row", "Distância entre fileiras", "Row spacing", 2.3, 1.4, 3.5, step=0.05), DENSE(0.75), switch("bare", "Sem folhas, inverno", "Bare, in winter", False), only("!bare", switch("grapes", "Uvas", "Grapes", True)), only("!bare", LEAF("leaf_hedge")), only("!bare && grapes", stuff("fruit", "Cor da uva", "Grape colour", "fruit_purple", "fruit")), stuff("post", "Mourões", "Posts", "bark_dry", "wood bark metal")],
    [box("w", 0.03, "d", [0, 0, 0], "lawn_ground", ALL, hide="bottom", joined=True), box("w", 0.02, 0.5, [0, 0.0295, "-d / 2 + gap * (i + 0.5)"], "soil", ALL, count="rows", hide="bottom", joined=True),
     cyl(0.045, "h + 0.05", ["-w / 2 + 0.08 + (w - 0.16) * b_ / (np - 1)", 0.02, "z_"], "post", ALL, let=VINE, count="rows * np", top=0.040), bar(0.0025, [["-w / 2 + 0.08", 0, 0], ["w / 2 - 0.08", 0, 0]], [0, "h * (b_ == 0 ? 0.46 : b_ == 1 ? 0.70 : 0.96)", "z_"], "galvanised", MID, let=VINE, count="rows * 3"),

     tube("0.026 + 0.008 * rand(i)", [[0, 0, 0], ["0.03 * cos(i * 77)", "0.16 * h", "0.03 * sin(i * 77)"], ["0.05 * cos(i * 131)", "0.32 * h", "0.03 * sin(i * 91)"], [0, "0.455 * h", 0]], ["-w / 2 + w * (b_ + 0.5) / nv", 0.03, "z_"], "bark_dark", MID, let=VINE, count="rows * nv", bend=0.08),
     tube(0.013, [["-0.5 * w / nv", "0.01", 0], ["-0.2 * w / nv", "0.02 * sin(i * 50)", "0.01"], ["0.2 * w / nv", "0.02 * cos(i * 70)", "-0.01"], ["0.5 * w / nv", "0.01", 0]], ["-w / 2 + w * (b_ + 0.5) / nv", "0.46 * h + 0.02", "z_"], "bark_dark", MID, let=VINE, count="rows * nv", bend=0.05, section="square"),
     tube(0.0045, [[0, 0, 0], ["0.05 * (rand(i) - 0.5)", "0.26 * h", "0.03"], ["0.12 * (rand(i + 3) - 0.5)", "0.52 * h", "0.02 * (rand(i + 7) - 0.5)"]], ["-w / 2 + 0.1 + (w - 0.2) * (b_ + rand(i + 5)) / shoots", "0.47 * h", "z_"], "bark_dark", [0, 1], let=VINE, count="bare ? rows * shoots : 0", section="square"),
     card_("crown_maple", "leaf", "s_", "s_", "bare ? 0 : rows * leaves", LEAFY, ["x_ - s_ / 2 * sin(ro_)", "y_ - s_ / 2 * cos(ro_)", "z_ + sd_ * (0.09 + 0.14 * rand(i * 9 + 4))"], ["(sd_ > 0 ? 1 : 1) * (-14 + 22 * rand(i * 9 + 5))", "(sd_ > 0 ? 0 : 180) + 60 * (rand(i * 9 + 6) - 0.5)", "0 - ro_"], MID, more=dict(ro_="(rand(i * 9 + 7) - 0.5) * 150"), as_="thin_pad", thin=(1, 0.6, 1)),
     box("w - 0.06", "0.52 * h", 0.26, [0, "0.50 * h", "-d / 2 + gap * (i + 0.5)"], "leaf", FAR, count="bare ? 0 : rows"), box("w - 0.10", "0.44 * h", 0.04, [0, "0.52 * h", "-d / 2 + gap * (i + 0.5)"], "leaf_deep", MID, count="bare ? 0 : rows"),
     card_("tomatoes", "fruit", "0.15 + 0.03 * rand(i * 9 + 5)", "0.24 + 0.05 * rand(i * 9 + 6)", "!bare && grapes ? rows * bunches : 0", dict(VINE, x_="(rand(i * 9 + 1) - 0.5) * (w - 0.4)", sd_="i % 2 == 0 ? 1 : -1"), ["x_", "0.58 * h * (0.88 + 0.12 * rand(i * 9 + 2))", "z_ + sd_ * 0.20"], [180, "(sd_ > 0 ? 0 : 180) + 60 * (rand(i * 9 + 3) - 0.5)", 0], MID, as_="head")],
    dict(rows="max(1, round(d / row))", gap="d / rows", np="max(2, ceil((w - 0.16) / 5.5) + 1)", nv="max(1, min(floor(24 / rows), round(w / 1.2)))", leaves="min(floor(196 / rows), round(w * (22 + 20 * dense)))", big_="clamp(sqrt(w * (22 + 20 * dense) / leaves), 1, 1.8)", bunches="min(floor(48 / rows), round(w * 5))", shoots="min(floor(60 / rows), round(w * 6))"), over="0.5 + 0.1 * h", loose=True, facts=[area(), fact("vines", "Videiras", "Vines", "rows * nv")])

# ------------------------------------------------------------------ a paddy: earth banks, a sheet of water, tufts of rice in their lines
rice = recipe("rice_paddy", "Rice paddy", M + "flooded field with 5 to 15 cm of water between earth banks 25 to 40 cm wide and 20 to 30 cm high; tufts every 20 to 30 cm; rice 40 cm to 1.10 m high", ["w", "h", "d"],
    [W(4, 1.4, 12), D(4, 1.4, 12), H(0.55, 0.12, 1.2, "Altura do arroz", "Rice height"), length("row", "Distância entre as mudas", "Spacing of the tufts", 0.3, 0.2, 0.5, step=0.01), choice("stage", "Época", "Season", "green", ("young", "Mudas novas", "Seedlings"), ("green", "Verde", "Green"), ("ripe", "Maduro, seco", "Ripe and dry")), only("stage == 2", stuff("ear", "Cor do arroz maduro", "Colour of the ripe rice", "straw_ripe", "leaf hay")), only("stage < 2", LEAF("leaf_lime")), only("stage < 2", stuff("water", "Água", "Water", "water_brown", "water")), stuff("earth", "Terra", "Earth", "clay_dark", "earth ground")],
    [box("w - 0.3", 0.03, "d - 0.3", [0, 0, 0], "earth", ALL, hide="bottom left right front back", joined=True), box("w - 0.34", 0.004, "d - 0.34", [0, 0.09, 0], "water", ALL, when="stage < 2", hide="bottom left right front back"),
     *[prism(long, [["0.17", 0], ["0.09", 0.19], ["-0.09", 0.19], ["-0.17", 0]], at, "earth", ALL, turn=[0, y, 0], round=0.02, joined=True) for long, at, y in (("w", [0, 0, "d / 2 - 0.17"], 90), ("w", [0, 0, "0.17 - d / 2"], 90), ("d", ["w / 2 - 0.17", 0, 0], 0), ("d", ["0.17 - w / 2", 0, 0], 0))],
     card_("tuft", "leaf_fresh", "0.2 + 0.1 * rand(i * 5)", "0.1 + 0.1 * rand(i * 5 + 1)", "min(70, round((w + d) * 7))", dict(q_="i % 4", u_="rand(i * 5 + 2) - 0.5", e_="0.17 + 0.10 * (rand(i * 5 + 3) - 0.5)"), ["q_ < 2 ? u_ * (w - 0.2) : (q_ == 2 ? 1 : -1) * (w / 2 - e_)", 0.165, "q_ < 2 ? (q_ == 0 ? 1 : -1) * (d / 2 - e_) : u_ * (d - 0.2)"], ["-8 - 20 * rand(i * 5 + 4)", "360 * rand(i * 5)", 0], MID),
     *[card_(picture, m, wide, tall, f"stage == {k} ? nx * nz : 0", dict(gx="i % nx", gz="floor(i / nx)"), ["-w / 2 + 0.36 + (w - 0.72) * (gx + 0.5) / nx + 0.03 * (rand(i * 7) - 0.5)", 0.02, "-d / 2 + 0.36 + (d - 0.72) * (gz + 0.5) / nz + 0.03 * (rand(i * 7 + 1) - 0.5)"], ["-6 * rand(i * 7 + 2)", "360 * rand(i * 7 + 3)", 0], ALL, thin=thin) for k, picture, m, wide, tall, thin in ((0, "tuft", "leaf", 0.16, 0.24, (1, 0.8, 0.4)), (1, "tuft", "leaf", "min(row_ * 1.7, h * 0.95)", "(h + 0.06) * (0.9 + 0.14 * rand(i * 7 + 4))", (1, 0.8, 0.4)), (2, "rice", "ear", "min(row_ * 2.1, h * 0.8)", "(h + 0.06) * (0.92 + 0.14 * rand(i * 7 + 4))", (1, 0.8, 0.4)))]],
    dict(row_="max(row, sqrt((w - 0.72) * (d - 0.72) / 205))", nx="max(1, round((w - 0.72) / row_))", nz="max(1, round((d - 0.72) / row_))"), over="0.28 + 0.3 * h", loose=True, facts=[area(), fact("water", "Água, cerca de", "Water, about", "stage < 2 ? round((w - 0.34) * (d - 0.34) * 60) : 0", "l")])

# ------------------------------------------------------------------ a parterre: low clipped hedges that draw a figure on gravel, flowers within
def clipped(line, count, own, m="leaf", when=None, soft=True, high="eh", lv=ALL):
    """A low clipped hedge along `line` [(x, z)], as wide as `ew`: one rounded body, its leaves in the picture of its material."""
    ring = [["ew / 2", 0], [f"ew / 2", f"{high} * 0.86"], ["ew * 0.36", high], ["-ew * 0.36", high], ["-ew / 2", f"{high} * 0.86"], ["-ew / 2", 0]]
    return part("tube", m, lv, [0, 0.03, 0], points=ring, path=[[x, 0, z] for x, z in line], count=count, let=own, when=when)


QUART = dict(qx="i % 2 == 0 ? 1 : -1", qz="i < 2 ? 1 : -1")
CURL = [(0.52 + (0.38 - 0.0125 * k) * cos(2 * pi * k / 16 + 2.2), 0.52 + (0.38 - 0.0125 * k) * sin(2 * pi * k / 16 + 2.2)) for k in range(23)]
inner = lambda u, axis: f"q{axis} * (path_ / 2 + ({u}) * b{axis})"
FLOWERY = dict(q_="i % 4", qx="q_ % 2 == 0 ? 1 : -1", qz="q_ < 2 ? 1 : -1", a_="rand(i * 7 + 1)", b_="rand(i * 7 + 2)", r_="0.22 * sqrt(a_)", s_="(0.20 + 0.08 * rand(i * 7 + 3)) * clamp(0.13 * min(w, d), 0.6, 1.8)",
               u_="form == 0 ? 0.5 + 0.30 * (a_ - b_) : form == 1 ? 0.5 + r_ * cos(360 * b_) : 0.10 + 0.80 * a_", v_="form == 0 ? 0.5 + 0.30 * (a_ + b_ - 1) : form == 1 ? 0.5 + r_ * sin(360 * b_) : (floor(i / 4) % 2 == 0 ? 0.10 : 0.90) + 0.05 * (b_ - 0.5)")
parterre = recipe("parterre", "Parterre", M + "French garden: clipped box edgings 20 to 35 cm wide and 20 to 45 cm high, paths of 80 cm to 2 m, beds of flowers of one colour, figure mirrored about two axes", ["w", "h", "d"],
    [W(8, 3, 24), D(8, 3, 24), length("h", "Altura das bordas", "Height of the edgings", 0.34, 0.15, 0.8, "y"), choice("form", "Desenho", "Figure", "diamond", ("diamond", "Losangos", "Diamonds"), ("circle", "Círculos", "Circles"), ("scroll", "Volutas", "Scrolls")), length("path_", "Largura dos caminhos", "Width of the paths", 1.2, 0.6, 3), choice("middle", "No centro", "In the middle", "ball", ("none", "Livre", "Open"), ("ball", "Buxo em bola", "Box ball"), ("cone", "Buxo em cone", "Box cone")), LEAF("leaf_hedge"), FLOWER("flower_red"), FLOWER("flower_yellow", None, "flower2", "Segunda flor", "Second flower"), GROUND("gravel_warm")],
    [box("w", 0.03, "d", [0, 0, 0], "ground_", ALL, hide="bottom", joined=True), box("bx - ew * 0.6", 0.012, "bz - ew * 0.6", ["qx * (path_ / 2 + bx / 2)", 0.029, "qz * (path_ / 2 + bz / 2)"], ["soil", "ground_"], ALL, let=QUART, count=4, hide="bottom", pick="form == 2 ? 1 : 0"),
     clipped([(inner(a, "x"), inner(b, "z")) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1), (0, 0))], 4, QUART),
     clipped([(inner(a, "x"), inner(b, "z")) for a, b in ((0.5, 0.06), (0.94, 0.5), (0.5, 0.94), (0.06, 0.5), (0.5, 0.06))], 4, QUART, when="form == 0"),
     *[clipped([(inner(f"{0.5 + 0.34 * cos(2 * pi * k / n):.4f}", "x"), inner(f"{0.5 + 0.34 * sin(2 * pi * k / n):.4f}", "z")) for k in range(n + 1)], 4, QUART, when="form == 1", lv=lv) for n, lv in ((24, NEAR), (14, [1, 1]), (8, FAR))],
     *[clipped([(inner(f"{a:.4f}", "x"), inner(f"{b:.4f}", "z")) for a, b in CURL[::step]], 4, QUART, when="form == 2", lv=lv) for step, lv in ((1, NEAR), (2, [1, 1]), (3, FAR))],
     *[ball("bx_ * 0.5", ["qx * (path_ / 2 + bx * %s)" % u, "0.03 + eh * 0.9", "qz * (path_ / 2 + bz * %s)" % v_], "leaf", MID, let=dict(QUART, bx_="min(0.55, 0.16 * bx)"), count=4) for u, v_ in ((0, 0), (1, 1))],
     ball("0.30 * path_", [0, "0.03 + 0.28 * path_", 0], "leaf", ALL, when="middle == 1"), cyl("0.26 * path_", "0.95 * path_", [0, 0.03, 0], "leaf", ALL, top="0.02", when="middle == 2"), lathe([["0.36 * path_", 0], ["0.36 * path_", 0.12], ["0.32 * path_", 0.12], ["0.32 * path_", 0.02]], [0, 0.03, 0], "limestone", MID, when="middle > 0"),
     card_("posy", ["flower", "flower2"], "s_", "s_", "many", FLOWERY, ["qx * (path_ / 2 + bx * u_)", "0.03 + eh * 0.52", "qz * (path_ / 2 + bz * v_) + s_ / 2"], [-86, "360 * rand(i * 7 + 5) * 0", 0], ALL, pick="form == 0 ? (abs(a_ - 0.5) < 0.25 && abs(b_ - 0.5) < 0.25 ? 1 : 0) : form == 1 ? (a_ < 0.3 ? 1 : 0) : floor(i / 4) % 2", thin=(1, 0.7, 0.5)),
     card_("bush_fine", "leaf_fresh", "s_ * 1.1", "s_ * 1.1", "many", FLOWERY, ["qx * (path_ / 2 + bx * u_)", "0.02 + eh * 0.36", "qz * (path_ / 2 + bz * v_) + s_ * 0.55"], [-88, 0, 0], NEAR, thin=(1, 1, 1))],
    dict(ew="clamp(0.03 * min(w, d), 0.16, 0.36)", bx="(w - path_) / 2 - ew / 2 - 0.05", bz="(d - path_) / 2 - ew / 2 - 0.05", eh="h", many="clamp(round(w * d * 2.4), 60, 164)"), over="0.2 + 0.95 * path_", loose=True, facts=[area()])

# ------------------------------------------------------------------ a maze: every cell opens to one of two neighbours, by lot, so that there is one way and only one from any place to any other
CELL = dict(cx="i % nx", cz="floor(i / nx)", px="-w / 2 + th / 2 + cw * cx", pz="-d / 2 + th / 2 + cd * cz", east="cz == 0 || (cx < nx - 1 && rand(i * 13 + 5) < 0.5)")
maze = recipe("hedge_maze", "Hedge maze", M + "hedges 1.80 to 2.20 m high and 50 to 80 cm thick, paths of 1.20 to 2.00 m; one entrance, one way out, one way through", ["w", "h", "d"],
    [W(18, 6, 46), D(18, 6, 46), H(2.0, 0.6, 3.2), length("way", "Largura do caminho", "Width of the path", 1.5, 0.9, 3), length("thick", "Espessura da sebe", "Thickness of the hedge", 0.6, 0.3, 1.2), LEAF("leaf_hedge"), GROUND("gravel_warm")],
    [box("w", 0.03, "d", [0, 0, 0], "ground_", ALL, hide="bottom", joined=True),
     # the outer hedge, open where one enters and where one leaves
     box("w - cw", "h", "th", ["(i == 0 ? 1 : -1) * cw / 2", 0.02, "(i == 0 ? 1 : -1) * (d - th) / 2"], "leaf", ALL, count=2, round="min(0.07, th * 0.2)", hide="bottom", joined=True), box("th", "h - 0.002", "d - th", [f"{sg} * (w - th) / 2", 0.02, 0], "leaf", ALL, count=2, round="min(0.07, th * 0.2)", hide="bottom", joined=True),
     # inside: a cell whose way is not east has a hedge on its east side, one whose way is not north has it on its north side
     box("th", "h - 0.004", "cd + th", ["px + cw", 0.02, "pz + cd / 2"], "leaf", ALL, let=CELL, count="nx * nz", when="cx < nx - 1 && !east", round="min(0.07, th * 0.2)", hide="bottom", joined=True),
     box("cw + th", "h - 0.006", "th", ["px + cw / 2", 0.02, "pz"], "leaf", ALL, let=CELL, count="nx * nz", when="cz > 0 && east", round="min(0.07, th * 0.2)", hide="bottom", joined=True),
     *[card_("clump", "leaf", "s_", "s_", many, dict(s_="0.55 * (0.7 + 0.5 * rand(i * 7 + 3))", y_="0.06 + (h - 0.5) * rand(i * 7 + 2)", o_="i % 2 == 0 ? 1 : -1", **own), at, turn, NEAR, as_="thin_pad", thin=(1, 1, 1), when=when) for many, own, at, turn, when in (
         ("min(110, round((w + d) * 4))", dict(q_="i % 4", u_="rand(i * 7 + 1) - 0.5"), ["q_ < 2 ? u_ * (w - cw - 0.8) + (q_ == 0 ? 1 : -1) * cw / 2 : (q_ == 2 ? 1 : -1) * (w / 2 - 0.02)", "y_", "q_ < 2 ? (q_ == 0 ? 1 : -1) * (d / 2 - 0.02) : u_ * (d - 0.8)"], [-3, "q_ == 0 ? 0 : q_ == 1 ? 180 : q_ == 2 ? 90 : -90", "360 * rand(i * 7 + 4)"], None),
         ("min(250, nx * nz * 6)", dict(c_="i % (nx * nz)", u_="rand(i * 7 + 1)", **{k: v.replace("i % nx", "c_ % nx").replace("floor(i / nx)", "floor(c_ / nx)").replace("rand(i * 13", "rand(c_ * 13") for k, v in CELL.items()}), ["east ? px + u_ * cw : px + cw + o_ * (th / 2 - 0.01)", "y_", "east ? pz + o_ * (th / 2 - 0.01) : pz + u_ * cd"], [-3, "east ? (o_ > 0 ? 0 : 180) : o_ * 90", "360 * rand(i * 7 + 4)"], "cz > 0 && east || cx < nx - 1 && !east"))]],
    dict(th="min(thick, way * 0.8)", nx="clamp(floor((w - th) / (way + th)), 2, 14)", nz="clamp(floor((d - th) / (way + th)), 2, 14)", cw="(w - th) / nx", cd="(d - th) / nz"), over=0.65, loose=True, facts=[area(), fact("cells", "Casas", "Cells", "nx * nz")], anchors=[anchor("way_in", "stand", ["-w / 2 + cw / 2", 0, "d / 2 + 0.5"], 180)])

if __name__ == "__main__":
    save(wheat, lavender, tulips, vines, rice, parterre, maze)
