"""nature.plants: what is grown in rows, by area. Written by plants.py."""
from plants import *

ROW = lambda v, lo, hi: length("row", "Distância entre linhas", "Row spacing", v, lo, hi, step=0.05)
SOIL = [box("w", 0.03, "d", [0, 0, 0], "soil", ALL, hide="bottom", joined=True), profile([["-bed", 0], ["bed", 0, 0, "ridge"]], "w - 0.01", [0, 0.0295, "zr"], "soil", MID, let=dict(zr="-d / 2 + gap * (i + 0.5)"), count="rows", joined=True)]
ROWS = dict(rows="max(1, round(d / row))", gap="d / rows")  # `ends` is what the plants leave free at the two ends of a row, for their leaves
along_row = lambda each, wobble=0.12: dict(a_="i % rows", b_="floor(i / rows)", x_=f"((b_ + 0.5 + 0.3 * (rand(i * 7 + 1) - 0.5)) / {each} - 0.5) * (w - ends)", z_=f"-d / 2 + gap * (a_ + 0.5) + {wobble} * (rand(i * 7 + 2) - 0.5)")  # copy i: plant b_ of row a_
FACT = [area(), fact("rows", "Linhas", "Rows", "rows")]


def standing(picture, m, each, wide, tall, az, levels, seed, wobble=0.12, **k):
    """Whole plants as upright cards, one for each place in the rows; `az` is where they look."""
    return card_(picture, m, wide, f"({tall}) * (0.88 + 0.12 * rand(i * 7 + {seed}))", f"rows * {each}", along_row(each, wobble), ["x_", 0.028, "z_"], [f"-6 * rand(i * 7 + {seed + 1})", f"{az} + 180 * floor(2 * rand(i * 7 + {seed + 2}))", 0], levels, thin=(1, 1, 1), **k)


def straps(many, places, foot, wide, long, lean0, lean1, m, **k):
    """Single long leaves that arch out of the stalks, for the near view."""
    own = dict(k_=f"floor(rand(i * 13 + 5) * {places})", a_="k_ % rows", b_="floor(k_ / rows)")
    return arch("strap", m, many, {**own, **foot}, ["x_", "y_", "z_"], "360 * rand(i * 13 + 6)", f"{wide} * (0.8 + 0.4 * rand(i * 13 + 7))", f"{long} * (0.75 + 0.4 * rand(i * 13 + 8))", lean0, lean1, NEAR, **k)


STAGE = choice("stage", "Época", "Season", "green", ("green", "Verde", "Green"), ("ripe", "Madura, seca", "Ripe and dry"))
corn = recipe("crop_corn", "Corn", M + "maize 1.80 to 2.80 m high, rows every 45 to 90 cm, one plant every 20 to 30 cm, leaves of 50 to 90 cm by 5 to 10 cm, ear at 1.00 to 1.30 m", ["w", "h", "d"],
    [W(3.2, 0.8, 8), D(3.2, 0.8, 8), H(2.2, 0.6, 3), ROW(0.8, 0.45, 1.2), DENSE(), STAGE, LEAF("leaf_hedge", "stage == 0"), stuff("fruit", "Cor das espigas", "Ear colour", "fruit_green", "fruit", "stage == 0")],
    [SOIL, standing("corn", ["leaf", "leaf_straw"], "runs", 0.82, "h / 0.96", "26 * (rand(i * 7 + 9) - 0.5)", ALL, 10, pick="stage"), standing("corn_one", ["leaf", "leaf_straw"], "stalks", "min(0.36 * h, gap * 0.95)", "h / 0.96", "90 + 80 * (rand(i * 7 + 19) - 0.5)", ALL, 20, pick="stage"),
     tube("0.010 + 0.003 * rand(i)", [[0, 0, 0], [0, "h * 0.66", 0]], ["x_", 0.028, "z_"], ["leaf", "leaf_straw"], NEAR, let=along_row("stalks"), count="rows * stalks", pick="stage"),
     cyl(0.025, 0.21, ["x_ + 0.036 * sin(az_)", "h * (0.40 + 0.08 * rand(i * 7 + 31))", "z_ + 0.036 * cos(az_)"], ["fruit", "leaf_straw"], NEAR, top=0.008, let=dict(along_row("stalks"), az_="360 * rand(i * 7 + 32)"), count="rows * stalks", when="rand(i * 7 + 33) < 0.8 && h > 1.2", turn=[18, "az_", 0], pick="stage"),
     rising("panicle", "leaf_straw", "rows * stalks", along_row("stalks"), ["x_", "h * 0.80", "z_"], "3 + 8 * rand(i * 7 + 35)", "360 * rand(i * 7 + 36)", "0.09 * h", "h * (0.17 + 0.04 * rand(i * 7 + 37))", ALL, when="h > 1.2"),
     straps("blades", "(rows * stalks)", dict(x_="((b_ + 0.5 + 0.3 * (rand(k_ * 7 + 1) - 0.5)) / stalks - 0.5) * (w - ends)", z_="-d / 2 + gap * (a_ + 0.5) + 0.12 * (rand(k_ * 7 + 2) - 0.5)", y_="h * (0.14 + 0.6 * rand(i * 13 + 9))"), "h * 0.036", "min(min(h * 0.33, gap * 0.5), w * 0.4)", "24 + 16 * rand(i * 13 + 10)", "l0 + 86", ["leaf", "leaf_straw"], pick="stage")],
    dict(ROWS, ends="min(0.5, w * 0.45)", bed="gap * 0.32", ridge="0.05", runs="max(1, min(floor(56 / rows), round(w / 0.55)))", stalks="max(1, min(floor(52 / rows), round(min(w, 25 / rows) * (2.2 + 2.2 * dense))))", blades="clamp(floor((580 - rows * (3 * runs + 8 * stalks)) / 3), 0, 100)"),
    over="0.44 + 0.06 * h", loose=True, facts=FACT + [fact("plants", "Plantas", "Plants", "round(w / 0.25) * rows")])

STALKS = dict(along_row("stalks", 0.5), az_="360 * rand(i * 7 + 41)", ln="(2 + 8 * rand(i * 7 + 42)) * min(1, 1.2 * w / h)", cr_="0.013 + 0.006 * rand(i * 7 + 43)")
cane = recipe("crop_cane", "Sugar cane", M + "sugar cane 2.00 to 4.00 m high, stalks of 2 to 4 cm with nodes every 10 to 20 cm, rows every 1.00 to 1.50 m, leaves of 1.00 to 1.50 m by 3 to 6 cm", ["w", "h", "d"],
    [W(3.2, 1, 8), D(2.8, 1, 8), H(2.9, 1, 4), ROW(1.4, 0.9, 1.8), DENSE(), LEAF("leaf_fresh"), stuff("cane", "Cor dos colmos", "Stalk colour", "cane_purple", "cane")],
    [SOIL, standing("cane", "leaf", "runs", "min(0.5 * h, 0.9 * w)", "h / 0.96", "40 * (rand(i * 7 + 9) - 0.5)", ALL, 10, 0.3), standing("cane", "leaf", "runs", "min(0.42 * h, gap * 1.05)", "h / 0.96", "90 + 50 * (rand(i * 7 + 19) - 0.5)", ALL, 20, 0.2),
     # the bare stalks, joint by joint in their colour, and what is dead at their feet
     tube("cr_", [[0, 0, 0], ["h * 0.5 * sin(ln) * 0.6 * sin(az_)", "h * 0.36", "h * 0.5 * sin(ln) * 0.6 * cos(az_)"], ["h * 0.7 * sin(ln) * sin(az_)", "h * 0.7", "h * 0.7 * sin(ln) * cos(az_)"]], ["x_", 0.028, "z_"], "cane", MID, section="square", let=STALKS, count="rows * stalks"),
     bar("cr_ + 0.0015", [[0, 0, 0], [0, 0.007, 0]], ["x_ + yj * sin(ln) * 0.84 * sin(az_)", "0.028 + yj", "z_ + yj * sin(ln) * 0.84 * cos(az_)"], "cane_joint", NEAR, let=dict(c_="i % (rows * stalks)", **{k: v.replace("i ", "c_ ") for k, v in STALKS.items()}, yj="0.14 + 0.19 * floor(i / (rows * stalks))"), count="rows * stalks * rings"),
     rising("arching", "leaf_straw", "rows * runs", along_row("runs", 0.3), ["x_", 0.028, "z_"], "10 + 30 * rand(i * 7 + 51)", "360 * rand(i * 7 + 52)", "min(0.7, 0.5 * w)", "min(0.3 * h, min(0.6 * w, 0.8 * gap))", MID),
     # and the leaves that spring from the head of each
     rising("arching", "leaf", "rows * stalks * 2", dict(c_="i % (rows * stalks)", **{k: v.replace("i ", "c_ ") for k, v in STALKS.items()}), ["x_ + h * 0.66 * sin(ln) * sin(az_)", "0.02 + h * 0.66", "z_ + h * 0.66 * sin(ln) * cos(az_)"], "3 + 14 * rand(i * 7 + 61)", "az_ + 90 * floor(i / (rows * stalks)) + 40 * rand(i * 7 + 62)", "min(min(0.5 * h, 0.5 * gap), 0.6 * w)", "h * 0.31", MID)],
    dict(ROWS, ends="min(h * 0.36, w * 0.5)", bed="gap * 0.25", ridge="0.07", runs="max(1, min(floor(34 / rows), round(w / 0.55)))", stalks="max(1, min(floor(40 / rows), round(min(w, 10 / rows) * (3 + 5 * dense))))", rings="rows * stalks > 28 ? 1 : 3"),
    over="0.26 + 0.21 * h", loose=True, facts=FACT)

ON_ROW = lambda seed: dict(a_="i % rows", x_=f"(rand(i * 11 + {seed}) - 0.5) * (w - min(0.9 * w, max(ends, size_ * 1.25) + 0.4 * size_))", side_=f"2 * rand(i * 11 + {seed + 1}) - 1", z_="-d / 2 + gap * (a_ + 0.5) + side_ * hw", y_=f"max(size_ * 0.34, 0.04 + (h - 0.06 - size_ * 0.2) * (1 - 0.72 * side_ * side_) * (0.8 + 0.2 * rand(i * 11 + {seed + 2})))")
soy = recipe("crop_soy", "Soya", M + "soybean 60 cm to 1.10 m high, rows every 40 to 60 cm, leaves of three leaflets of 5 to 10 cm, pods of 3 to 6 cm; turns yellow and sheds its leaves when ripe", ["w", "h", "d"],
    [W(2.4, 0.6, 7), D(2.4, 0.6, 7), H(0.8, 0.25, 1.2), ROW(0.5, 0.4, 0.9), DENSE(0.8), STAGE, LEAF("leaf_fresh", "stage == 0"), stuff("dry", "Cor das vagens", "Pod colour", "leaf_straw", "leaf cane", "stage == 1")],
    [SOIL, lying("soy", "leaf", "stage == 0 ? many : 0", ON_ROW(0), ["x_", "y_", "z_"], "58 - 40 * abs(side_) + 60 * (rand(i * 11 + 3) - 0.5)", "(side_ > 0 ? 0 : 180) + 90 * (rand(i * 11 + 4) - 0.5)", "size_ * (0.85 + 0.3 * rand(i * 11 + 5))", MID),
     # from afar fewer of them, and the plants they belong to
     lying("soy", "leaf", "stage == 0 ? round(many * 0.4) : 0", ON_ROW(0), ["x_", "y_", "z_"], "58 - 40 * abs(side_) + 60 * (rand(i * 11 + 3) - 0.5)", "(side_ > 0 ? 0 : 180) + 90 * (rand(i * 11 + 4) - 0.5)", "size_ * 1.1", FAR),
     rising("crown_bough", "leaf", "stage == 0 ? rows * far_ : 0", along_row("far_", 0.05), ["x_", "0.03", "z_"], "4 * min(1, 0.8 * w / h)", "180 * floor(2 * rand(i * 11 + 22)) + 60 * (rand(i * 11 + 24) - 0.5)", "min(min(1.6 * (w - ends) / far_, 0.6 * w), min(1.1 * h, 0.7))", "h * 0.9", FAR),
     lying("soy", "leaf", "stage == 0 ? round(many * 1.1) : 0", ON_ROW(300), ["x_", "y_ * 0.96 + 0.02", "z_"], "60 - 44 * abs(side_) + 40 * (rand(i * 11 + 303) - 0.5)", "(side_ > 0 ? 0 : 180) + 130 * (rand(i * 11 + 304) - 0.5)", "size_ * (0.55 + 0.25 * rand(i * 11 + 305))", NEAR),
     rising("crown_bough", "leaf", "stage == 0 ? rows * stalks : 0", along_row("stalks", 0.05), ["x_", "0.03 + 0.02 * h", "z_"], "(4 + 14 * rand(i * 11 + 21)) * min(1, 0.8 * w / h)", "360 * rand(i * 11 + 22)", "min(min(h * 0.75, gap), 0.6 * w)", "h * (0.76 + 0.16 * rand(i * 11 + 23))", MID),
     tube(0.004, [[0, 0, 0], ["0.02 * sin(i * 70)", "h * 0.6", "0.02 * cos(i * 70)"]], ["x_", 0.03, "z_"], ["leaf_hedge", "dry"], NEAR, let=along_row("stalks", 0.05), count="rows * stalks", pick="stage"),
     rising("pods", "dry", "stage == 1 ? many : 0", along_row("max(1, ceil(many / rows))", 0.1), ["x_", 0.03, "z_"], "2 + 12 * room * rand(i * 11 + 6)", "360 * rand(i * 11 + 7)", "min(h * 0.62, pod)", "h * (0.85 + 0.15 * rand(i * 11 + 8))", ALL), rising("pods", "dry", "stage == 1 ? many : 0", along_row("max(1, ceil(many / rows))", 0.16), ["x_", 0.03, "z_"], "2 + 18 * room * rand(i * 11 + 16)", "360 * rand(i * 11 + 17)", "min(h * 0.55, pod)", "h * (0.7 + 0.2 * rand(i * 11 + 18))", NEAR)],
    dict(ROWS, ends="min(0.4, w * 0.4)", bed="gap * 0.3", ridge="0.04", pod="min(gap * 1.2, w * 0.6)", room="min(1, 1.4 * pod / h)", many="clamp(round(min(w * d, 6.66) * (13 + 14 * dense)), 12, 135)", size_="clamp(sqrt(w * d / many) * 1.25, 0.2, min(0.6, h * 0.65))", hw="min(gap * 0.46, 0.3) * clamp(1.3 - size_, 0.5, 1)", stalks="max(1, min(floor(90 / rows), round(w / 0.2)))", far_="max(1, min(floor(46 / rows), round(w / 0.3)))"), over="0.05 + max(0.46 * size_, stage * h * 0.17)", loose=True, facts=FACT)

# coffee: each bush is copy after copy of the same few parts
BUSH = lambda each, seed: dict(p_="i % bushes", k_="floor(i / bushes)", a_="p_ % rows", b_="floor(p_ / rows)", x0="((b_ + 0.5) / per - 0.5) * (w - min(rad * 1.1, w * 0.72))", z0="-d / 2 + gap * (a_ + 0.5) + 0.1 * (rand(p_ * 7 + 2) - 0.5)", hb="h * (0.86 + 0.14 * rand(p_ * 7 + 3))", q_=f"(k_ + rand(i * 11 + {seed})) / {each}", az_=f"k_ * 137.508 + p_ * 50 + 30 * rand(i * 11 + {seed + 1})", rb="rad * (q_ < 0.25 ? 0.82 + 0.72 * q_ : 1 - pow((q_ - 0.25) / 0.75, 1.7) * 0.72)")
coffee = recipe("crop_coffee", "Coffee", M + "coffee bush 1.50 to 3.00 m high with a canopy of 1.20 to 1.80 m, plants every 50 cm to 1.00 m in rows every 2.00 to 3.80 m, leaves of 8 to 15 cm, fruit of 1 to 1.5 cm", ["w", "h", "d"],
    [W(3.4, 1, 9), D(4.2, 1, 9), H(1.9, 0.6, 3), ROW(2.1, 1.5, 4), DENSE(), choice("stage", "Época", "Season", "fruit", ("green", "Só folhas", "Leaves only"), ("flower", "Florada", "In flower"), ("fruit", "Com frutos", "With fruit")), LEAF("leaf_deep"), stuff("fruit", "Cor dos frutos", "Berry colour", "fruit_red", "fruit", "stage == 2"), FLOWER("flower_white", "stage == 1")],
    [SOIL, cyl("0.018 + 0.006 * rand(i)", "h * 0.8", ["x0", 0.028, "z0"], "bark", MID, let=BUSH(1, 0), count="bushes"), lathe([[0, 0], ["0.26 * rad", 0], ["0.36 * rad", "0.16 * hb"], ["0.30 * rad", "0.42 * hb"], ["0.14 * rad", "0.64 * hb"], [0, "0.7 * hb"]], ["x0", 0.16, "z0"], "leaf", NEAR, let=BUSH(1, 0), count="bushes"), box("rad * 1.1", "hb * 0.7", "rad * 1.1", ["x0", 0.2, "z0"], "leaf", FROM_MID, let=BUSH(1, 0), count="bushes", turn=[180, "45 * rand(i + 5)", 0], taper=0.25),
     [lying("coffee", "leaf", f"bushes * {each}", BUSH(each, s), ["x0 + rb * 0.62 * sin(az_)", "size_ * 0.52 + (hb - 0.14 - size_ * 0.52) * q_", "z0 + rb * 0.62 * cos(az_)"], f"(24 + 42 * q_) + 30 * (rand(i * 11 + {s + 2}) - 0.5)", f"az_ + 40 * (rand(i * 11 + {s + 3}) - 0.5)", f"size_ * {k} * (0.85 + 0.3 * rand(i * 11 + {s + 4})) * (1.05 - 0.3 * q_)", lv, spin=f"180 + 70 * (rand(i * 11 + {s + 5}) - 0.5)") for each, s, k, lv in (("few", 0, 1.2, ALL), ("fine", 400, 0.85, NEAR))],
     [lying(pic, m, f"stage == {st} ? bushes * hung : 0", BUSH("hung", 800), ["x0 + 0.88 * rb * sin(az_)", "0.18 + (hb - 0.42) * q_", "z0 + 0.88 * rb * cos(az_)"], "30 + 30 * rand(i * 11 + 802)", "az_", size, MID, spin="180 + 80 * (rand(i * 11 + 803) - 0.5)", as_="loose") for pic, m, st, size in (("berries", "fruit", 2, "min(0.24, w * 0.08)"), ("posy", "flower", 1, 0.13))]],
    dict(ROWS, bed="0.45", ridge="0.06", per="max(1, min(floor(24 / rows), round(w / 0.85)))", bushes="rows * per", rad="min(min(gap * 0.46, 0.78), min(h * 0.42, w * 0.55))", few="clamp(floor(84 / bushes), 5, 26)", hung="clamp(floor(56 / bushes), 1, 14)", fine="clamp(floor(min(120 + 170 * dense, 585 - rows - bushes * (3 + 3 * few + 2 * hung)) / bushes), 2, 44)", size_="rad * 0.72 * clamp(sqrt(22 / few), 0.9, 1.25)"),
    over="0.14 + 0.52 * size_", loose=True, facts=FACT + [fact("plants", "Cafeeiros", "Coffee plants", "bushes")])

# vegetables: each row has its own; a plant is made of `each` parts
KIND = dict(a_="s_ % rows", b_="floor(s_ / rows)", kind_="crop > 0 ? crop - 1 : a_ < 1 ? 3 : (a_ - 1) % 3", x_="-w / 2 + w * (b_ + 0.5 + 0.12 * (rand(s_ * 7 + 1) - 0.5)) / per", z_="-d / 2 + gap * (a_ + 0.5)", big="0.85 + 0.25 * rand(s_ * 7 + 2)")
PLANT = dict(s_="i % slots", k_="floor(i / slots)", **KIND)
ONE = dict(s_="i", **KIND)
CARROT = dict(PLANT, xk="x_ + 0.1 * (k_ % 3 - 1)")
TOPS = (["xk", "0.03 + ridge - 0.004", "z_ + 0.02 * (rand(i * 5 + 4) - 0.5)"], "4 + 18 * rand(i * 5 + 5)", "360 * rand(i * 5 + 6)", "0.24 * big", "0.29 * big")
VINE = dict(PLANT, y_="0.1 + ridge + (h - ridge - 0.28) * ((k_ * 0.618 + 0.2 * rand(i * 5 + 10)) % 1)", tz_="k_ * 137.508 + s_ * 60")
garden = recipe("vegetable_rows", "Vegetable garden", M + "beds with 30 to 50 cm between rows and soil raised 10 to 15 cm; lettuce of 25 to 30 cm, cabbage of 30 to 45 cm, carrot with leaves of 25 to 35 cm, tomato plant of 1.00 to 1.80 m on stakes", ["w", "crop == 0 || crop == 4 ? h : 0.42", "d"],
    [W(2.6, 0.6, 6), D(2.2, 0.4, 6), H(1.3, 0.7, 1.9, "Altura dos tomateiros", "Tomato height") | dict(when="crop == 0 || crop == 4"), choice("crop", "Hortaliça", "Vegetable", "mixed", ("mixed", "Variadas", "Mixed"), ("lettuce", "Alface", "Lettuce"), ("carrot", "Cenoura", "Carrot"), ("cabbage", "Repolho", "Cabbage"), ("tomato", "Tomate", "Tomato")), ROW(0.44, 0.35, 0.7), LEAF("leaf_fresh"), stuff("fruit", "Cor dos tomates", "Tomato colour", "fruit_red", "fruit", "crop == 0 || crop == 4")],
    [box("w", 0.03, "d", [0, 0, 0], "soil", ALL, hide="bottom", joined=True), profile([["-gap * 0.36", 0], ["-gap * 0.22", "ridge"], ["gap * 0.22", "ridge"], ["gap * 0.36", 0]][::-1], "w - 0.02", [0, 0.0295, "-d / 2 + gap * (i + 0.5)"], "soil", ALL, count="rows", joined=True),
     # lettuce: rings of waved leaves; from afar its rosette
     rising("lettuce", "leaf", "slots * each", dict(PLANT, t_="(k_ + 0.5) / each"), ["x_", "0.03 + ridge - 0.006", "z_"], "14 + 56 * t_ + 8 * rand(i * 5 + 3)", "k_ * 137.508 + s_ * 40", "0.17 * big * (0.75 + 0.35 * t_)", "0.19 * big * (0.8 + 0.3 * t_)", MID, when="kind_ == 0"),
     lying("rosette", "leaf", "slots", ONE, ["x_", "0.03 + ridge + 0.06", "z_"], "80", "0", "0.27 * big", ALL, when="kind_ == 0"), lying("rosette", "leaf_silver", "slots", ONE, ["x_", "0.03 + ridge + 0.1", "z_"], "80", "0", "0.36 * big", FROM_MID, when="kind_ == 2"),
     rising("feathers", "leaf", "slots * 3", CARROT, *TOPS, ALL, when="kind_ == 1"), rising("feathers", "leaf", "slots * (each > 6 ? each - 5 : 1)", {**CARROT, "k_": "floor(i / slots) + 3"}, *TOPS, NEAR, when="kind_ == 1"),
     bar(0.012, [[0, 0, 0], [0, 0.026, 0]], ["x_ + 0.1 * (k_ % 3 - 1)", "ridge + 0.018", "z_"], "fruit_orange", NEAR, let=PLANT, count="slots * (each > 6 ? 3 : 1)", when="kind_ == 1"),
     lathe([[0.05, 0.01], [0.094, 0.07], [0.07, 0.14], [0, 0.166]], ["x_", "0.03 + ridge + 0.015", "z_"], "leaf_silver", NEAR, let=ONE, count="slots", when="kind_ == 2"),
     rising("cabbage", "leaf_silver", "slots * (each - 1)", dict(PLANT, t_="(k_ + 0.5) / (each - 1)"), ["x_ + 0.045 * sin(k_ * 137.508)", "0.03 + ridge - 0.004", "z_ + 0.045 * cos(k_ * 137.508)"], "22 + 44 * t_", "k_ * 137.508", "0.2 * big", "0.21 * big * (0.9 + 0.25 * t_)", MID, when="kind_ == 2"),
     # tomatoes on canes
     cyl(0.009, "h - ridge - 0.04", ["x_", "ridge + 0.02", "z_ - 0.03"], "cane_straw", MID, let=ONE, count="slots", when="kind_ == 3"), box(0.02, "h - ridge - 0.04", 0.02, ["x_", "ridge + 0.02", "z_ - 0.03"], "cane_straw", FAR, let=ONE, count="slots", when="kind_ == 3", hide="top bottom left right"),
     [lying("tomato", "leaf", many, own, ["x_ + 0.1 * sin(tz_)", "y_", "z_ + 0.1 * cos(tz_)"], "28 + 26 * rand(i * 5 + 11)", "tz_", "0.42 * big", lv, spin="180 + 60 * (rand(i * 5 + 12) - 0.5)", when="kind_ == 3") for many, own, lv in (("slots * min(5, vines)", VINE, ALL), ("slots * max(0, vines - 5)", {**VINE, "k_": "floor(i / slots) + 5"}, MID))],
     lying("tomatoes", "fruit", "slots * (each > 7 ? 2 : 1)", VINE, ["x_ + 0.14 * sin(tz_ + 60)", "0.16 + ridge + (h - ridge - 0.5) * (k_ + rand(i * 5 + 16)) / 2", "z_ + 0.14 * cos(tz_ + 60)"], "30", "tz_ + 60", 0.25, MID, spin="180 + 40 * (rand(i * 5 + 17) - 0.5)", as_="head", when="kind_ == 3"),
     ball("0.028 + 0.01 * rand(i * 5 + 13)", ["x_ + 0.15 * sin(tz_)", "0.14 + ridge + (h - ridge - 0.42) * rand(i * 5 + 14)", "z_ + 0.15 * cos(tz_)"], "fruit", NEAR, let=dict(PLANT, tz_="k_ * 100 + s_ * 77 + 40 * rand(i * 5 + 15)"), count="slots", when="kind_ == 3")],
    dict(ROWS, ridge="0.09", per="max(1, min(floor(82 / rows), round(w / 0.32)))", slots="rows * per", each="clamp(floor(410 / slots), 4, 10)", vines="max(2, each - 4)"), over=0.25, loose=True, facts=FACT + [fact("plants", "Mudas", "Seedlings", "slots")])

CROPS = [corn, soy, cane, coffee, garden]
