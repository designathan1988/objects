"""What is left of a tree: a stump and a fallen trunk."""
from math import cos, pi, sin

import numpy as np

from tree_kit import *
from crown_kit import grown
from true_rocks import moss_over

MOSS = ratio("moss", "Musgo", "Moss", 0.4)
RINGS = "clamp(round(r / 0.018), 6, 24)"


def yearly(r, foot, turn=None):
    """The face of a cut: yearly rings, each disc a hair above the wider one below it. `foot` places the disc whose number is i."""
    return cyl(f"{r} * (1 - 0.97 * i / ({RINGS}))", 0.0012, foot, ["wood_ring", "wood_ring_dark"], MID, count=RINGS, pick="i", turn=turn)


SIDE = "r * (1.02 + 0.32 * pow(1 - ty, 3))"  # how far the bark stands from the middle, at the share ty of the height
ROOT = dict(az="a0 + 360 * (i + 0.5 * rand(i + 20)) / roots", bz="az + 50 * (rand(i + 21) - 0.5)", mz="(az + bz) / 2", lr="r * (2.0 + 0.6 * rand(i + 22))")
stump = recipe("tree_stump", "Tree stump", "Usual sizes: stump 25 to 60 cm high and 30 to 90 cm in diameter at the cut, roots that disappear into the soil; one ring per year", ["2.7 * d", "h", "2.7 * d"],
               [length("h", "Altura", "Height", 0.42, 0.12, 1.2, "y"), length("d", "Diâmetro do corte", "Diameter of the cut", 0.55, 0.2, 1.4, "r"), count("roots", "Raízes", "Roots", 7, 3, 10), MOSS, switch("sprouts", "Brotos", "Sprouts", True), BARK("bark_dark"), LEAF("crown_fresh", "sprouts")],
               [lathe([["r * 1.36", -0.05], ["r * 1.32", "0.03 * h"], ["r * 1.12", "0.28 * h"], ["r * 1.03", "0.7 * h"], ["r", "h - 0.012"], ["r - 0.012", "h"], ["r - 0.026", "h - 0.003"], ["r - 0.034", "h - 0.035"]], [0, 0, 0], "bark", ALL),
                cyl("r - 0.03", 0.01, [0, "h - 0.030", 0], "wood_ring", ALL), yearly("(r - 0.031)", [0, "h - 0.0199 + 0.0007 * i", 0]),
                # checks: they open from the bark towards the middle, and close before it
                prism(0.0008, [["r * (0.12 + 0.3 * rand(i + 50))", 0], ["r - 0.034", "-0.003 - 0.004 * rand(i + 51)"], ["r - 0.034", "0.003 + 0.004 * rand(i + 51)"]], [0, f"h - 0.0180 + 0.0007 * ({RINGS})", 0], "bark", NEAR, let=dict(aa="a0 + 125 * i + 40 * rand(i + 52)"), count=3, turn=[-90, "0 - aa", 0]),
                grown([[f"{q} * r * sin({a})", y, f"{q} * r * cos({a})"] for q, y, a in ((0.55, "min(0.66 * h, 0.9 * r)", "az"), (1.0, "min(0.36 * h, 0.44 * r)", "az"), (1.5, "0.12 * r", "mz"))] + [["0.8 * lr * sin(bz)", "0.0", "0.8 * lr * cos(bz)"], ["lr * sin(bz)", "-0.13 * r", "lr * cos(bz)"]], ["0.42 * r", "0.34 * r", "0.23 * r", "0.13 * r", "0.06 * r"], "bark", MID, "roots", ROOT, around=9, steps=2, hide="bottom"),
                grown([["0.8 * r * sin(az)", "min(0.45 * h, 0.6 * r)", "0.8 * r * cos(az)"], ["1.5 * r * sin(mz)", "0.1 * r", "1.5 * r * cos(mz)"], ["lr * sin(bz)", "-0.13 * r", "lr * cos(bz)"]], ["0.36 * r", "0.22 * r", "0.06 * r"], "bark", FAR, "roots", ROOT, around=5, steps=1, hide="bottom"),
                [moss_over(n + 1, [[f"{SIDE.replace('ty', str(t))} * 1.015 * {sin(2 * pi * c / n):.4f}", f"{t} * h - 0.02", f"{SIDE.replace('ty', str(t))} * 1.015 * {cos(2 * pi * c / n):.4f}"] for t in rows for c in range(n + 1)], "moss", lv) for n, rows, lv in ((24, (0, 0.12, 0.28, 0.5, 0.74), NEAR), (12, (0, 0.2, 0.62), [1, 2]))],
                leaves("bough", "leaf", "s", "s", "sprouts ? 21 : 0", dict(k="floor(i / 7)", q="i % 7", s="sz * (0.8 + 0.5 * rand(i * 5 + 201))", ak="a0 + 97 + 125 * k"), ["(r + 0.02) * sin(ak)", "0.40 * h + 0.08 * sz * q", "(r + 0.02) * cos(ak)"], "ak + (q - 3) * 42", "66 + 34 * rand(i * 5 + 202)", "50 * (rand(i * 5 + 203) - 0.5)", ALL)],
               dict(r="d / 2", a0="360 * rand(3)", sz="min(0.16 + 0.22 * d, 0.25 + 0.6 * h)"), loose=True, over="max(0.1 + 0.1 * d, sprouts * (1.8 * sz - 0.6 * h))", below=0.06, facts=[fact("years", "Anéis no corte", "Rings on the cut", RINGS)], anchors=[anchor("seat", "sit", [0, "h", 0], when="h > 0.3 && h < 0.65")])

# ------------------------------------------------------------------ a fallen trunk, along x: it lies on its under side, so its axis falls as it thins
K = 5
RT = lambda t: f"(r * (1 - 0.30 * {t}))"
AXIS = lambda t: [f"l * ({t} - 0.5)", f"({RT(t)} - 0.02)", f"(sway * sin(180 * {t}))"]
END = "atan2(l / 5, sway * sin(36))"  # which way the first piece looks
ON = dict(ts=f"0.16 + 0.70 * (i + rand(i + 60)) / max(1, stubs)", up="75 * (rand(i + 61) - 0.5) * 2", ls="(0.6 + 1.2 * rand(i + 62)) * r + 0.06", x0=AXIS("ts")[0], y0=AXIS("ts")[1], z0=AXIS("ts")[2], ux="0.45", uy="cos(up)", uz="sin(up)", rs="r * (0.20 + 0.14 * rand(i + 63))", reach="r + ls")
log = recipe("tree_log", "Fallen trunk", "Usual sizes: fallen or sawn trunk 1.50 to 6 m long and 25 to 80 cm in diameter, thinner at the tip; at 40 cm high it serves as a bench", ["l", "d", "d"],
             [length("l", "Comprimento", "Length", 3, 1, 8, "x", step=0.01), length("d", "Diâmetro", "Diameter", 0.46, 0.18, 1.2, "y"), count("stubs", "Galhos cortados", "Cut branches", 3, 0, 6), switch("snapped", "Ponta quebrada", "Broken end", False), MOSS, BARK("bark_brown")],
             [wood(*AXIS("ta"), *AXIS("tb"), RT("ta"), RT("tb"), "bark", ALL, K, dict(ta=f"i / {K}", tb=f"(i + 1) / {K}"), lap=0.01),
              yearly("(r * 0.93)", [f"l * -0.5 - (0.0085 + 0.0007 * i) * sin({END})", "r - 0.02 - 0.0006", f"0 - (0.0085 + 0.0007 * i) * cos({END})"], [90, END, 0]), cyl("r * 0.94", 0.003, [f"l * -0.5 - 0.0068 * sin({END})", "r - 0.0215", f"0 - 0.0068 * cos({END})"], "wood_ring", FAR, turn=[90, END, 0]),
              cyl("0.70 * r * 0.94", 0.003, [f"l * 0.5 + 0.0058 * sin({END})", "0.70 * r - 0.0215", f"0 - 0.0058 * cos({END})"], "wood_ring", FAR, when="!snapped", turn=[90, f"0 - {END}", 0]),
              {**yearly("(0.70 * r * 0.93)", [f"l * 0.5 + (0.0065 + 0.0007 * i) * sin({END})", "0.70 * r - 0.0206", f"0 - (0.0065 + 0.0007 * i) * cos({END})"], [90, f"0 - {END}", 0]), "when": "!snapped"},
              wood("l * 0.5 - 0.05", "0.70 * r - 0.02 + q * cos(aa)", "q * sin(aa)", "l * 0.5 + r * (0.15 + 0.9 * rand(i + 91))", "0.70 * r - 0.02 + 1.06 * q * cos(aa)", "1.06 * q * sin(aa)", "0.13 * r", "0.012 * r", "wood_ring", MID, "snapped ? 26 : 0", dict(aa="i * 137.5", q="0.60 * r * sqrt((i + 0.5) / 26)"), lap=0),
              wood("x0", "y0", "z0", "x0 + ux * reach", "y0 + uy * reach", "z0 + uz * reach", "rs * 1.25", "rs", "bark", ALL, "stubs", ON, lap=0),
              wood("x0 + ux * reach", "y0 + uy * reach", "z0 + uz * reach", "x0 + ux * (reach + 0.004)", "y0 + uy * (reach + 0.004)", "z0 + uz * (reach + 0.004)", "rs * 0.88", "rs * 0.88", "wood_ring", ALL, "stubs", ON, lap=0),
              [moss_over(across, [[x, f"({y}) + ({r_}) * {1.02 * cos(a * pi / 180):.4f}", f"({z}) + ({r_}) * {1.02 * sin(a * pi / 180):.4f}"] for t in ts for (x, y, z), r_ in [(AXIS(t), RT(t))] for a in np.linspace(-64, 78, across)], "moss", lv, turns=0.5) for across, ts, lv in ((9, [round(0.03 + 0.94 * k / 10, 3) for k in range(11)], NEAR), (5, (0.03, 0.26, 0.5, 0.74, 0.97), [1, 2]))]],
             dict(r="d / 2", sway="0.02 * l * (rand(2) - 0.3)"), fixed="z", loose=True, over="0.12 + d", below=0.03, anchors=[anchor("seat", "sit", ["l * ((i + 0.5) / max(1, floor(l / 0.7)) - 0.5)", f"2 * r * (1 - 0.30 * (i + 0.5) / max(1, floor(l / 0.7)))", "sway * 0.7"], count="floor(l / 0.7)", when="d > 0.34 && d < 0.62")])

if __name__ == "__main__":
    save(stump, log)
