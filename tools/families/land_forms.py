"""nature.ground: gardens of stone and sand, snow, ice, a cave, lava, an oasis. Usage: python3 tools/families/land_forms.py"""
from math import cos, pi, sin

import numpy as np

from lib import *
from ground import BLADE, FORMS, GRASS, H, M, MOSS, ROCK, SAND, WATER, W, D, fringe, rising, rooted, true_stones, upright
from true_rocks import moss_over, source_of
from parts import on
from lib import *
from crown_kit import arched
from plant_bodies import bowed

sg = "(i % 2 == 0 ? -1 : 1)"


# ------------------------------------------------------------------ a stone lantern
FACET = lambda r, n=6, turn=30: [[f"({r}) * {cos(2 * pi * k / n + turn * pi / 180):.4f}", f"({r}) * {sin(2 * pi * k / n + turn * pi / 180):.4f}"] for k in range(n)]


def slab(r, y, tall, m="stone", lv=ALL, top=None, soft=0.012, **k):
    """A six-sided stone lying flat."""
    return upright(FACET(r), tall, [0, y, 0], m, lv, round=soft, **k)


ROOF = [(0.90, -0.16), (0.985, -0.13), (1.0, 0.0), (0.98, 0.10), (0.66, 0.34), (0.34, 0.72), (0.20, 1.0)]


def roof_of(r, y, tall, lv, up="0.075"):
    """The hat: six faces that sweep up to their corners."""
    n, path = 6 * (4 if lv == NEAR else 2), []
    for q, h_ in ROOF[::-1]:
        for c in range(n + 1):
            a = 2 * pi * c / n + pi / 6
            k = (c / n * 6) % 1
            edge = cos(pi / 6) / cos((k - 0.5) * pi / 3)
            corner = abs(2 * k - 1) ** 3 * q ** 4
            path.append([f"({r}) * {q * edge * cos(a):.4f}", f"{y} + ({tall}) * {h_:.3f} + ({r}) * {float(up) * corner:.4f}", f"({r}) * {q * edge * sin(a):.4f}"])
    return shell(n + 1, path, 0.02, [0, 0, 0], "stone", lv, steps=1, hide="back")


lantern = recipe("stone_lantern", "Stone lantern", M + "Japanese garden lantern: pedestal type 1.20 to 2.50 m, snow-viewing type on low legs 40 to 90 cm high with a broad hat, granite; a candle or a 3 W lamp in its fire box", ["w", "h", "w"],
    [H(1.6, 0.4, 3), length("w", "Largura do chapéu", "Width of the hat", 0.62, 0.3, 1.4, "r"), choice("form", "Tipo", "Type", "post", ("post", "De pedestal", "On a post"), ("snow", "De ver a neve, baixa", "Snow-viewing, low")), switch("lit", "Acesa", "Lit", True), MOSS(0.4), stuff("stone", "Pedra", "Stone", "granite_grey", "rock stone")],
    [on("form == 0", [slab("r * 0.86", 0, "0.05 * h"), slab("r * 0.70", "0.05 * h", "0.05 * h"), lathe([["r * 0.60", 0], ["r * 0.40", "0.035 * h", "0.02"], ["r * 0.36", "0.10 * h"], ["r * 0.33", "0.18 * h"], ["r * 0.41", "0.195 * h", "0.01"], ["r * 0.41", "0.215 * h", "0.01"], ["r * 0.33", "0.23 * h"], ["r * 0.36", "0.33 * h"], ["r * 0.40", "0.40 * h"]], [0, "0.10 * h", 0], "stone", ALL)]),
     on("form == 1", [tube("0.10 * r", [["0.30 * r", "0.42 * h", 0], ["0.62 * r", "0.36 * h", 0], ["0.72 * r", "0.18 * h", 0], ["0.80 * r", 0, 0]], [0, 0, 0], "stone", MID, count=4, turn=[0, "45 + 90 * i", 0], bend="0.12 * r"), bar("0.09 * r", [["0.5 * r", "0.42 * h", 0], ["0.80 * r", 0, 0]], [0, 0, 0], "stone", FAR, count=4, turn=[0, "45 + 90 * i", 0])]),
     slab("yb_r", "yb", "0.07 * h", top=None), slab("yb_r * 0.86", "yb - 0.03 * h", "0.031 * h"),
     # the fire box: six posts, a floor and a lintel, paper or air between them
     *[prism("fb", [["0 - 0.13 * r", "0 - 0.05 * r"], ["0.13 * r", "0 - 0.05 * r"], ["0.11 * r", "0.05 * r"], ["0 - 0.11 * r", "0.05 * r"]], ["fr * cos(i * 60)", "yb + 0.07 * h + fb / 2", "fr * sin(i * 60)"], "stone", MID, turn=[-90, "90 - i * 60", 0], count=6, round=0.006)],
     box("fr * 1.12", "fb * 0.94", "fr * 1.12", [0, "yb + 0.072 * h", 0], ["plastic_white", "opal_glass_lit"], MID, pick="lit ? 1 : 0", round=0.02, turn=[0, 30, 0]),
     slab("fr * 1.18", "yb + 0.07 * h", "fb", lv=FAR), slab("fr * 1.20", "yb + 0.07 * h + fb", "0.03 * h"),
     roof_of("r", "yr", "rt", NEAR), roof_of("r", "yr", "rt", [1, 2]), slab("r * 0.88", "yr - 0.16 * rt", "0.02", lv=MID, soft=None),
     lathe([["r * 0.17", 0], ["r * 0.24", "0.02 * h", "0.01"], ["r * 0.22", "0.045 * h", "0.01"], ["r * 0.12", "0.05 * h"], ["r * 0.15", "0.075 * h", "0.02"], ["r * 0.08", "0.115 * h", "0.02"], [0, "0.135 * h"]], [0, "yr + rt - 0.005", 0], "stone", ALL),
     *[moss_over(n + 1, [[f"r * {q * sin(2 * pi * c / n):.4f}", f"yr + rt * {y} + 0.012", f"r * {q * cos(2 * pi * c / n):.4f}"] for q, y in ((0.84, 0.20), (0.64, 0.37), (0.36, 0.71), (0.22, 0.98)) for c in range(n + 1)], "moss", lv) for n, lv in ((18, NEAR), (9, [1, 2]))]],
    dict(r="w / 2", yb="form == 0 ? 0.50 * h : 0.40 * h", yb_r="r * 0.74", fr="r * 0.52", fb="form == 0 ? 0.17 * h : 0.22 * h", yr="yb + 0.10 * h + fb", rt="h * 0.865 - yr"), over="0.02 + 0.10 * w", loose=True, lights=[dict(at=[0, "yb + 0.07 * h + fb / 2", 0], lumens=180, kelvin=2200, when="lit")], facts=[fact("mass", "Peso, cerca de", "Weight, about", "round(2600 * 0.42 * w * w * h * 0.55)", "kg")])

# ------------------------------------------------------------------ a garden of raked gravel and stones
ISLE = dict(k="i", rs_="min(w, d) * (k == 0 ? 0.115 : 0.055 + 0.045 * rand(k + 40))", a_="k * 137.508 + 360 * rand(5)", rr="0.24 + 0.50 * sqrt((k + 0.5) / isles)", ix="(w / 2 - border - 0.5 * rs_) * rr * sin(a_)", iz="(d / 2 - border - 0.5 * rs_) * rr * cos(a_)")
ROCKS = dict(isle="floor(i / 3)", n_="i % 3", **{q: v.replace("k", "isle") for q, v in ISLE.items() if q != "k"}, k="i", sx_="rs_ * (n_ == 0 ? 0.62 : 0.36) * (0.9 + 0.2 * rand(k + 11))", sz_="sx_ * (0.75 + 0.3 * rand(k + 12))", top_="n_ == 0 ? tall * (isle == 0 ? 1 : 0.62) * (0.85 + 0.2 * rand(k + 13)) : sx_ * (0.5 + 0.5 * rand(k + 14))", ox="ix + (n_ == 0 ? 0 : rs_ * 0.52 * cos(n_ * 150 + 360 * rand(isle + 60)))", oz="iz + (n_ == 0 ? 0 : rs_ * 0.52 * sin(n_ * 150 + 360 * rand(isle + 60)))", yaw_="360 * rand(k + 15)", sd="1000 * (k + 3)")
WAVE = 34  # furrows in the width of the bed
zen = recipe("garden_zen", "Zen garden", M + "dry garden: white gravel of 3 to 8 mm raked in furrows 5 to 10 cm apart, rings round groups of three stones, moss at their foot, frame of stone or wood 12 to 25 cm wide", ["w", "0.12 + tall", "d"],
    [W(6, 2, 16), D(4, 2, 12), count("isles", "Grupos de pedras", "Groups of stones", 3, 1, 6), length("tall", "Altura da pedra maior", "Height of the tallest stone", 0.8, 0.2, 2), length("rake", "Distância entre os sulcos", "Distance between furrows", 0.11, 0.05, 0.2, step=0.01), length("border", "Largura da moldura", "Width of the frame", 0.18, 0.08, 0.5), stuff("sand", "Cascalho", "Gravel", "gravel_white", "ground sand"), ROCK("rock_dark"), stuff("frame", "Moldura", "Frame", "granite_grey", "stone wood"), switch("mossy", "Musgo em volta das pedras", "Moss round the stones", True)],
    [box("w", 0.12, "border", [0, 0, f"{sg} * (d - border) / 2"], "frame", ALL, count=2, round=0.008, joined=True), box("border", 0.119, "d - 2 * border", [f"{sg} * (w - border) / 2", 0, 0], "frame", ALL, count=2, round=0.008, hide="front back", joined=True),
     box("w - 2 * border", 0.05, "d - 2 * border", [0, 0, 0], "sand", ALL, hide="bottom left right front back"),
     *[prism("w - 2 * border", [["0 - pitch * 0.5", 0], ["pitch * 0.5", 0], ["pitch * 0.10", f"{0.032 * k}"], ["0 - pitch * 0.10", f"{0.032 * k}"]], [0, 0.0495, "-d / 2 + border + pitch * (i + 0.5)"], "sand", lv, count="lines", turn=[0, 90, 0], hide="front back") for k, lv in ((1, NEAR), (1, [1, 1]))],
     # rings round each island
     lathe([q for j in range(5) for q in ([f"rs_ * 0.98 + pr * {j}", 0.068], [f"rs_ * 0.98 + pr * {j + 0.4}", 0.092], [f"rs_ * 0.98 + pr * {j + 0.6}", 0.092])] + [["rs_ * 0.98 + pr * 5.15", 0.045]], ["ix", 0, "iz"], "sand", MID, let=ISLE, count="isles"), cyl("rs_ * 1.0", 0.070, ["ix", 0, "iz"], "sand", MID, let=ISLE, count="isles"),
     lathe([["rs_ * 0.96", 0.058], ["rs_ * 0.90", 0.080, 0.02], ["rs_ * 0.6", 0.105], [0, 0.12]], ["ix", 0, "iz"], "moss_rock", ALL, let=ISLE, count="mossy ? isles : 0"),
     true_stones("rock", "3 * isles", {**ROCKS, "top_": "0.06 + (" + ROCKS["top_"] + ")"}, FORMS[:4], "n_ == 0 ? floor(rand(sd + 91) * 3) : 3 * floor(rand(sd + 92) * 2)", (1, 2, 3), sink="0.12")],
    dict(lines="max(4, min(60, round((d - 2 * border) / rake)))", pitch="(d - 2 * border) / lines", pr="min(pitch, 0.09)"), over=0.06, below="0.2 * tall", loose=True, fixed="y", facts=[fact("area", "Área", "Area", "w * d", "m2")], anchors=[anchor("view", "sit", [0, 0, "d / 2 + 0.6"], 180)])

# ------------------------------------------------------------------ snow that lies on the ground or on a roof, with its soft edge
def drifted(n, seed=3):
    """The top of a bed of snow, n by n points: (what it has of its height, how much the unevenness moves it, how much the wind heaps it)."""
    r = np.random.default_rng(seed)
    waves = [(r.uniform(1.5, 5), r.uniform(1.5, 5), r.uniform(0, 6.3), r.uniform(0, 6.3)) for _ in range(5)]
    return lambda u, v: (1.0, sum(sin(a * u + p) * sin(b * v + q) for a, b, p, q in waves) / 5 * 1.3 - 0.15, -0.55 * v + 0.12 * sin(5 * u + 1))


def snowfield(n, lv):
    path, top = [], drifted(n)
    for r in range(n)[::-1]:
        for c in range(n):
            ring = min(c, r, n - 1 - c, n - 1 - r)
            u, v = 2 * c / (n - 1) - 1, 2 * r / (n - 1) - 1

            def across(k, axis, other):
                q = min(k, n - 1 - k)
                sign = -1 if k < n / 2 else 1
                if q == 0:
                    return f"{sign} * ({axis} / 2 - (edge == 0 ? {0.9 * ((k * 7 + other * 5) % 11) / 11:.2f} * in_ : 0))"
                if q == 1:
                    return f"{sign} * ({axis} / 2 - (edge == 0 ? {1.15 + 0.9 * ((k * 7 + other * 5) % 11) / 11:.2f} * in_ : 0.001))"
                return f"({axis} / 2 - (edge == 0 ? 3.4 * in_ : 0.0011)) * {(k - (n - 1) / 2) / ((n - 1) / 2 - 1.6):.4f}"
            a, b, c_ = top(u, v)
            full = f"h * (1 + uneven * {b:.3f} + drift * {c_:.3f})"
            path.append([across(c, "w", r), "0" if ring == 0 else f"(edge == 0 ? 0.66 : 1) * {full}" if ring == 1 else full, across(r, "d", c)])
    return shell(n, path, 0.002, [0, "d / 2 * sin(slope)", 0], "snow_soft", lv, steps=1, hide="back", turn=["slope", 0, 0])


snow = recipe("snow_cover", "Snow cover", M + "fresh snow 5 to 60 cm deep, about 100 kg per cubic metre when new and 300 to 500 when settled; its edge slopes at 35 to 50 degrees; wind heaps it to one side; it slides off roofs steeper than about 60 degrees", ["w", "h * cos(slope) + d * sin(slope)", "d * cos(slope)"],
    [W(4, 0.4, 20), D(4, 0.4, 20), length("h", "Espessura", "Depth", 0.2, 0.03, 1.2, "y"), angle("slope", "Inclinação do telhado", "Slope of the roof", 0, 0, 55), ratio("drift", "Vento, acúmulo de um lado", "Wind, heaped to one side", 0.4), ratio("uneven", "Ondulação", "Unevenness", 0.5), choice("edge", "Beirada", "Edge", "soft", ("soft", "Macia", "Soft"), ("cut", "Cortada, para juntar", "Cut, to join")), only("slope > 8", switch("ice_", "Pingentes na beirada", "Icicles on the lower edge", True))],
    [snowfield(17, NEAR), snowfield(9, [1, 1]), snowfield(5, FAR),
     # lumps that rolled out of it
     ball("lr", ["q_ < 2 ? u_ * w : (q_ == 2 ? 1 : -1) * (w / 2 - in_ * 0.2)", "0.4 * lr + (slope > 3 ? 0.6 * h : 0)", "q_ < 2 ? (q_ == 0 ? 1 : -1) * (d / 2 - in_ * 0.2) : u_ * d"], "snow_soft", MID, let=dict(q_="i % 4", u_="0.94 * (rand(i * 5) - 0.5)", lr="(0.10 + 0.22 * rand(i * 5 + 1)) * min(h, 0.4)"), count="edge == 0 && slope < 3 ? min(80, round((w + d) * 3)) : 0"),
     lathe([[0, "0 - il"], ["0.012 * iw", "0 - il * 0.7"], ["0.020 * iw", "0 - il * 0.3"], ["0.034 * iw", 0], [0, 0.02]], ["-w / 2 + 0.06 + (w - 0.12) * (i + 0.8 * rand(i * 3)) / n", "0.02", "d / 2 * cos(slope) - 0.02"], "ice_clear", MID, let=dict(il="(0.10 + 0.42 * pow(rand(i * 3 + 1), 2)) * clamp(d / 3, 0.4, 1.3)", iw="0.6 + 0.8 * rand(i * 3 + 2)"), count="ice_ && slope > 8 ? min(120, round(w * 9)) : 0")],
    dict(in_="min(0.7 * h, 0.10 * min(w, d))"), below="ice_ && slope > 8 ? 0.7 : 0", over="0.06 + 1.7 * h", loose=True, facts=[fact("mass", "Peso, neve assentada", "Weight, settled snow", "round(w * d * h * 300)", "kg")])

# ------------------------------------------------------------------ ice: a frozen pool, or icicles under an edge
RIM = 26
SHORE = lambda k, out: [f"(w / 2 - 0.3 * bank_ + {out}) * {cos(2 * pi * k / RIM):.4f} * (0.86 + 0.14 * rand({k % RIM} + 20))", f"(d / 2 - 0.3 * bank_ + {out}) * {sin(2 * pi * k / RIM):.4f} * (0.86 + 0.14 * rand({k % RIM} + 20))"]
SPIKE = dict(pos="(i + 0.7 * rand(i * 3)) / n", long_="h * (0.18 + 0.78 * pow(rand(i * 3 + 1), 1.6)) * (0.75 + 0.25 * sin(720 * pos + 90))", wide_="0.35 + 0.65 * long_ / h")
ice = recipe("ice_sheet", "Ice", M + "frozen pool with cracked ice, 10 to 30 cm thick, snow on its shore; icicles 10 cm to 1.50 m long and 2 to 10 cm thick at the root, 6 to 12 to the metre", ["w", "form == 0 ? 0.3 : h", "form == 0 ? d : 0.24"],
    [W(5, 0.6, 16), choice("form", "Forma", "Form", "pool", ("pool", "Lago congelado", "Frozen pool"), ("icicles", "Pingentes", "Icicles")), only("form == 0", D(4, 1, 16)), only("form == 1", H(0.7, 0.15, 2, "Comprimento dos pingentes", "Length of the icicles")), only("form == 0", ratio("cracks", "Rachaduras", "Cracks", 0.6)), only("form == 0", switch("blocks_", "Blocos erguidos", "Raised blocks", True)), only("form == 0", length("bank_", "Largura da neve na margem", "Width of the snow on the shore", 0.5, 0.2, 1.5))],
    [on("form == 0", [upright([SHORE(k, "0.12") for k in range(RIM)], 0.03, [0, 0, 0], "ice_lake", ALL),
        shell(RIM + 1, [[*(lambda p: (p[0], y, f"0 - ({p[1]})"))(SHORE(k, out))] for out, y in (("0.30 * bank_", "0"), ("0.22 * bank_", "0.10 + 0.08 * bank_"), ("0", "0.17 + 0.10 * bank_"), ("-0.16 * bank_", "0.10 + 0.07 * bank_"), ("-0.30 * bank_", "0.03")) for k in range(RIM + 1)][::-1], 0.002, [0, 0, 0], "snow_soft", ALL, steps=1, hide="back"),
        # cracks: thin white lines that wander from side to side
        tube("0.003 + 0.006 * rand(i)", [[f"(w * 0.40) * cos(ca) * {t} - 0.24 * w * sin(ca) * (rand(i + 5) - 0.5) + {0.10 if 0 < k < 5 else 0} * (rand(i * 7 + {k}) - 0.5) * min(w, d)", 0.031, f"(d * 0.40) * sin(ca) * {t} + 0.24 * d * cos(ca) * (rand(i + 5) - 0.5) + {0.10 if 0 < k < 5 else 0} * (rand(i * 7 + {k} + 50) - 0.5) * min(w, d)"] for k, t in enumerate((-1, -0.6, -0.2, 0.2, 0.6, 1))], [0, 0, 0], "snow_soft", MID, let=dict(ca="i * 67 + 40 * rand(i)"), count="round(cracks * 7)", section="square"),
        *[prism("0.10 + 0.05 * rand(i + 8)", [["0 - bs", "0 - 0.6 * bs"], ["0.7 * bs", "0 - 0.8 * bs"], ["bs", "0.3 * bs"], ["0.1 * bs", "0.9 * bs"], ["0 - 0.8 * bs", "0.5 * bs"]], ["(w * 0.24) * cos(i * 137.5 + 40)", 0.02, "(d * 0.24) * sin(i * 137.5 + 40)"], "ice_lake", ALL, let=dict(bs="(0.16 + 0.20 * rand(i + 3)) * clamp(min(w, d) / 4, 0.4, 1.4)"), count="blocks_ ? 5 : 0", turn=["-90 + 26 * (rand(i + 1) - 0.3)", "360 * rand(i)", 0], round=0.012)]]),
     on("form == 1", [box("w", "0.10 * h + 0.02", 0.20, [0, "0.90 * h - 0.02", 0], "ice_clear", ALL, round="0.04 * h"),
        *[lathe([[0, 0], ["0.010 * wide_", "0.10 * long_"], ["0.018 * wide_", "0.36 * long_"], ["0.032 * wide_", "0.72 * long_"], ["0.050 * wide_", "0.96 * long_"], ["0.06 * wide_", "long_"]], ["-w / 2 + 0.05 + (w - 0.1) * pos", "h * 0.93 - long_", "0.10 * (rand(i * 3 + 2) - 0.5)"], "ice_clear", lv, let=SPIKE, count=many) for lv, many in ((MID, "min(150, round(w * 11))"), (FAR, "min(40, round(w * 4))"))]])],
    over="form == 0 ? 0.05 + 0.1 * bank_ : 0.03", below=0.12, loose=True, facts=[fact("mass", "Peso do gelo, cerca de", "Weight of the ice, about", "form == 0 ? round(w * d * 0.62 * 0.15 * 917) : round(w * h * 11)", "kg")])

# ------------------------------------------------------------------ a cave mouth: stones that lean on one another round a dark way in
JAMB = dict(s_="k % 2 == 0 ? -1 : 1", lv_="floor(k / 2)", sx_="(w - gt_) / 4 * (1.12 + 0.12 * rand(k + 1)) * (lv_ == 0 ? 1 : 0.86)", sz_="d * (lv_ == 0 ? 0.42 : 0.38)", top_="lv_ == 0 ? 0.62 * h : 0.92 * h", ox="s_ * (gt_ / 2 + sx_ * (lv_ == 0 ? 0.92 : 0.72))", oz="lv_ == 0 ? 0.05 * d : -0.10 * d", yaw_="180 * (k % 2) + 14 * (rand(k + 2) - 0.5)", sd="1000 * (k + 2)")
CAP = dict(sx_="k == 0 ? gt_ * 0.80 : gt_ * 0.52", sz_="d * (k == 0 ? 0.40 : 0.34)", sy_="k == 0 ? (h - rs_) * 0.56 : (h - rs_) * 0.44", oy="k == 0 ? rs_ + sy_ * 0.86 : h - sy_ * 0.9", ox="k == 0 ? 0 : (k == 1 ? -0.55 : 0.5) * gt_", oz="k == 0 ? 0.04 * d : -0.12 * d", yaw_="180 * (k % 2) + 10 * (rand(k + 6) - 0.5)", sd="1000 * (k + 12)")
ARCH = [(cos(pi * k / 10), sin(pi * k / 10)) for k in range(11)]
cave = recipe("cave_mouth", "Cave mouth", M + "way into a cave 1.60 to 5 m wide and 1.80 to 6 m high between fallen blocks, the passage behind it lost in the dark; forms measured on " + source_of(*FORMS[:4]), ["w", "h", "d"],
    [W(6, 3, 18), H(4.2, 2.4, 12), D(4, 2, 12, "Profundidade", "Depth"), length("gate", "Largura da entrada", "Width of the way in", 2.2, 1, 7), length("rise", "Altura da entrada", "Height of the way in", 2.3, 1.4, 8), MOSS(0.5), GRASS(0.6), ROCK("rock_grey"), BLADE()],
    [true_stones("rock", "4", JAMB, ("rock_layered", "rock_block"), "floor(rand(sd + 91) * 2)", (1, 2, 3), moss="moss"), true_stones("rock", "3", CAP, ("rock_flat", "rock_wedge"), "k == 0 ? 0 : 1", (1, 2, 3), moss="moss"),
     # the passage: an uneven vault, open in front, that ends in the dark
     shell(11, [[f"gw_ * {x * (0.92 + 0.16 * ((k * 7 + r * 5) % 9) / 9):.4f}", f"max(0, gh_ * {y * (0.94 + 0.12 * ((k * 5 + r * 7) % 7) / 7):.4f})", f"d * {z}"] for r, z in list(enumerate((0.36, 0.06, -0.16, -0.34, -0.48)))[::-1] for k, (x, y) in enumerate(ARCH)], 0.02, [0, 0, 0], "rock_dark", ALL, steps=1),
     prism(0.02, [[f"gw_ * {x:.4f}", f"gh_ * {y:.4f}"] for x, y in ARCH], [0, 0, "-0.47 * d"], "iron_black", ALL), box("2 * gw_", 0.02, "0.9 * d", [0, 0, "-0.03 * d"], "clay_dark", ALL, hide="bottom left right"),
     true_stones("rock", "5", dict(k="i", sx_="0.05 * w * (0.7 + 0.7 * rand(k + 41))", sz_="sx_ * (0.8 + 0.3 * rand(k + 42))", top_="sx_ * (0.8 + 0.5 * rand(k + 43))", ox="(k % 2 == 0 ? -1 : 1) * (gt_ * 0.42 + 0.35 * (w - gt_) * rand(k + 44))", oz="d / 2 - sz_ * (0.2 + rand(k + 45))", yaw_="360 * rand(k + 46)", sd="1000 * (k + 30)"), FORMS[1:4], "floor(rand(sd + 91) * 3)", (2, 3, 3), MID),
     rooted("arching", "leaf", "4", JAMB, ("rock_layered", "rock_block"), "floor(rand(sd + 91) * 2)", "round(grass * 6)", "0.3 * clamp(0.5 + 0.1 * h, 0.7, 1.5)", ALL, wide=1.2), rooted("fern_3", "leaf", "4", JAMB, ("rock_layered", "rock_block"), "floor(rand(sd + 91) * 2)", "round(grass * 4)", "0.4 * clamp(0.5 + 0.1 * h, 0.7, 1.5)", MID, wide=0.42, seed=40)],
    dict(rs_="min(rise, 0.62 * h)", gt_="min(gate, w * 0.5)", gw_="min(gt_, w * 0.6) / 2 * 1.28", gh_="min(rs_, h * 0.75) * 1.22"), over="0.5 + 0.14 * max(w, d) + 0.14 * d", loose=True, below="0.1 * h", anchors=[anchor("way_in", "stand", [0, 0, "d / 2 + 0.6"], 180)], facts=[fact("clear", "Altura livre", "Clear height", "min(rs_, h * 0.75)", "m")])

# ------------------------------------------------------------------ lava: a tongue of it between banks of its own crust, hot or cold
FLOW = lambda t: f"(0.20 * w * sin(280 * {t} + 60) * bend_)"
HALFW = lambda t: f"(w * hot_w * (0.75 + 0.35 * sin(400 * {t} + 20)))"
STEPS = [round(k / 12, 4) for k in range(13)]
CRUST = dict(k="i", t_="(k + 0.5) / n", side="k % 2 == 0 ? -1 : 1", sx_="(w / 2 - w * hot_w) * (0.30 + 0.24 * rand(k + 1))", sz_="min(d / n * (1.3 + 0.8 * rand(k + 2)), 1.7 * sx_)", top_="h * (0.35 + 0.65 * rand(k + 3))", oz="d * (t_ - 0.5)", ox=f"{FLOW('t_')} + side * ({HALFW('t_')} + sx_ * (0.90 + 0.5 * rand(k + 4)))", yaw_="360 * rand(k + 5)", sd="1000 * (k + 1)")
lava = recipe("lava_rock", "Lava", M + "basalt lava: tongue 1 to 10 m wide and 20 cm to 2 m thick, at 1,000 to 1,200 degrees when it glows, black crust that breaks into plates as it cools; banks of clinker stones", ["w", "h", "d"],
    [W(5, 1.5, 16), D(6, 1.5, 20), H(0.8, 0.2, 3, "Altura das margens", "Height of the banks"), choice("heat", "Estado", "State", "hot", ("cold", "Fria e negra", "Cold and black"), ("crust", "Com crosta, em brasa", "Crusted, glowing"), ("hot", "Derretida", "Molten")), ratio("hot_", "Largura da corrente", "Width of the stream", 0.5, 0.1), ratio("bend_", "Curva", "Bend", 0.6), count("stones_", "Blocos nas margens", "Blocks on the banks", 16, 4, 26)],
    [prism(0.12, [["0 - w / 2 * 0.96", "0 - d / 2"], ["w / 2 * 0.90", "0 - d / 2"], ["w / 2", "0 - d * 0.2"], ["w / 2 * 0.92", "d * 0.15"], ["w / 2 * 0.98", "d / 2"], ["0 - w / 2 * 0.88", "d / 2"], ["0 - w / 2", "d * 0.1"], ["0 - w / 2 * 0.90", "0 - d * 0.22"]], [0, 0, 0], "rock_black", ALL, turn=[-90, 0, 0], round=0.03),
     *[shell(5, [[f"{FLOW(t)} + {HALFW(t)} * {u}", f"0.10 + 0.16 * h * {1 - u * u:.3f} * (1 + 0.35 * sin(1100 * {t} + 200 * {u}))", f"d * {t - 0.5:.4f}"] for t in STEPS[::st][::-1] for u in (-1.15, -0.6, 0, 0.6, 1.15)], 0.002, [0, 0, 0], ["rock_black", "lava_crust", "lava_hot"], lv, steps=1, hide="back", pick="heat") for st, lv in ((1, NEAR), (2, [1, 1]), (4, FAR))],
     true_stones("rock_black", "stones_", CRUST, FORMS[1:4], "floor(rand(sd + 91) * 3)", (2, 3, 3)),
     # plates of crust that ride on the stream
     prism("0.05 + 0.04 * rand(i + 3)", [["0 - bs", "0 - 0.5 * bs"], ["0.5 * bs", "0 - 0.8 * bs"], ["bs", "0.2 * bs"], ["0.2 * bs", "0.8 * bs"], ["0 - 0.7 * bs", "0.6 * bs"]], [f"{FLOW('t_')} + {HALFW('t_')} * 0.9 * (rand(i + 1) - 0.5)", "0.10 + 0.14 * h", "d * (t_ - 0.5)"], "rock_black", MID, let=dict(t_="(i + 0.5) / n", bs="w * hot_w * (0.22 + 0.24 * rand(i + 2))"), count="heat == 1 ? 14 : 9", turn=["-90 + 12 * (rand(i + 4) - 0.5)", "360 * rand(i + 5)", 0], round=0.012)],
    dict(hot_w="0.10 + 0.30 * hot_"), over="0.3 + 0.28 * max(w, d)", loose=True, below="0.12 * h", lights=[dict(at=[0, 0.8, "d * (i - 1) / 3.2"], lumens=1500, kelvin=1800, count=3, when="heat > 0")], facts=[fact("heat", "Temperatura", "Temperature", "heat == 0 ? 25 : heat == 1 ? 700 : 1100", "count")])

# ------------------------------------------------------------------ an oasis: clear water in the sand, reeds, stones, young date palms
POOL = 24
WATERS = lambda k, q="1": [f"(w * 0.30) * ({q}) * {cos(2 * pi * k / POOL):.4f} * (0.84 + 0.22 * rand({k % POOL} + 20))", f"(d * 0.30) * ({q}) * {sin(2 * pi * k / POOL):.4f} * (0.84 + 0.22 * rand({k % POOL} + 20))"]
PALM = dict(p_="floor(i / 13)", pa="p_ * 137.508 + 200 * rand(3) + 30", px="w * 0.40 * cos(pa)", pz="d * 0.40 * sin(pa)", ph="tall * (0.62 + 0.38 * rand(p_ + 31))", lx="0.10 * ph * cos(pa + 40)", lz="0.10 * ph * sin(pa + 40)")
oasis = recipe("oasis_pool", "Oasis", M + "spring pool in the desert 2 to 12 m across and 40 cm to 1.50 m deep, sand round it, date palms of 2 to 12 m, reeds at the water's edge", ["w", "tall", "d"],
    [W(8, 3, 20), D(7, 3, 20), length("deep", "Profundidade da água", "Depth of the water", 0.6, 0.3, 1.5), count("palms", "Tamareiras", "Date palms", 3, 0, 6), only("palms > 0", length("tall", "Altura das palmeiras", "Height of the palms", 4, 1.5, 9, "y")), ratio("rushes", "Juncos", "Rushes", 0.6), count("stones_", "Pedras", "Stones", 7, 0, 14), SAND("dune_gold"), WATER("water_clear")],
    [# the sand falls to the water and goes on under it
     *[shell(POOL + 1, [[p[0], y, f"0 - ({p[1]})"] for q, y in (("1.68", "0"), ("1.50", "0.07 + 0.05 * rand(%d)"), ("1.22", "0.10 + 0.04 * rand(%d)"), ("1.0", "0.0"), ("0.7", "0 - 0.55 * deep"), ("0.35", "0 - deep"), ("0.01", "0 - deep")) for k in range(POOL + 1) for p in (WATERS(k, q),) for y in ((y % (k % POOL)) if "%" in y else y,)][::-1], 0.002, [0, 0.01, 0], "sand", lv, steps=1, hide="back") for lv in (ALL,)],
     upright([WATERS(k, "1.06") for k in range(POOL)], 0.004, [0, "-0.03", 0], "water", ALL),
     true_stones("rock_ochre", "stones_", dict(k="i", sa_="k * 137.508 + 360 * rand(7)", sx_="0.035 * (w + d) / 2 * (0.6 + 0.9 * rand(k + 1))", sz_="sx_ * (0.75 + 0.3 * rand(k + 2))", top_="sx_ * (0.7 + 0.5 * rand(k + 3))", ox="w * 0.30 * (1.02 + 0.22 * rand(k + 4)) * cos(sa_)", oz="d * 0.30 * (1.02 + 0.22 * rand(k + 4)) * sin(sa_)", yaw_="360 * rand(k + 5)", sd="1000 * (k + 1)"), FORMS[:4], "floor(rand(sd + 91) * 4)", (2, 3, 3), MID),
     *[rising(p, "leaf_hedge", f"round(rushes * {many})", dict(ga=f"{at} + 70 * (rand(i * 5 + {s_}) - 0.5)", gl=f"{long} * (0.6 + 0.5 * rand(i * 5 + {s_ + 1}))", gr=f"0.30 * ({out} + 0.12 * rand(i * 5 + {s_ + 2}))"), ["w * gr * cos(ga)", low, "d * gr * sin(ga)"], f"4 + 14 * rand(i * 5 + {s_ + 3})", f"360 * rand(i * 5 + {s_ + 4})", f"gl * {wide}", "gl", lv) for p, many, at, long, out, low, wide, s_, lv in (("reed", 26, 200, 1.1, 0.94, "-0.12", 0.5, 0, ALL), ("reed", 20, 60, 0.9, 0.94, "-0.12", 0.5, 300, ALL), ("arching", 34, "i * 137.5", 0.4, 1.1, "0.03", 1.1, 600, MID))],
     skin([[0, "-0.1", 0], ["0.25 * lx", "0.3 * ph", "0.25 * lz"], ["0.62 * lx", "0.66 * ph", "0.62 * lz"], ["lx", "ph", "lz"]], [["0.17 * pr", "0.17 * pr"], ["0.125 * pr", "0.125 * pr"], ["0.115 * pr", "0.115 * pr"], ["0.13 * pr", "0.13 * pr"]], ["px", 0, "pz"], "bark_palm", ALL, let={**{k: v.replace("p_", "i") for k, v in PALM.items() if k != "p_"}, "pr": "clamp(ph / 4, 0.5, 1.4)"}, count="palms", around=10, steps=3),
     bowed("crown_frond_stiff", "leaf_blue", "palms * 26", {**{k: (v if k != "p_" else "floor(i / 26)") for k, v in PALM.items()}, "f_": "i % 26", "tt": "(f_ + 0.5) / 26", "fl": "clamp(ph * 0.52, 0.8, 2.6) * (0.85 + 0.2 * rand(i))"}, ["px + lx", "ph - 0.05", "pz + lz"], "f_ * 137.508", "fl * 0.30", "fl", "4 + 88 * tt", "34 + 118 * tt", ALL, fold=30)],
    dict(), over="palms > 0 ? 0.5 * tall : 0.5", loose=True, below="deep + 0.1", cut=dict(w="w * 0.6", d="d * 0.6"), facts=[fact("water", "Água, cerca de", "Water, about", "round(pi * w * d * 0.09 * deep * 0.5 * 10) / 10", "m3")], anchors=[anchor("drink", "stand", [0, 0, "d * 0.42"], 180)])

if __name__ == "__main__":
    save(lantern, zen, snow, ice, cave, lava, oasis)
