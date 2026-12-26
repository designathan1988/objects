"""What is left of a tree: a stump and a fallen trunk."""
from tree_kit import *

MOSS = ratio("moss", "Musgo", "Moss", 0.4)
RINGS = "clamp(round(r / 0.018), 6, 24)"


def yearly(r, foot, turn=None):
    """The face of a cut: yearly rings, each disc a hair above the wider one below it. `foot` places the disc whose number is i."""
    return cyl(f"{r} * (1 - 0.97 * i / ({RINGS}))", 0.0012, foot, ["wood_ring", "wood_ring_dark"], MID, count=RINGS, pick="i", turn=turn)


SIDE = "r * (1.02 + 0.32 * pow(1 - ty, 3))"  # how far the bark stands from the middle, at the share ty of the height
ROOT = dict(az="a0 + 360 * (i + 0.5 * rand(i + 20)) / roots", bz="az + 50 * (rand(i + 21) - 0.5)", mz="(az + bz) / 2", lr="r * (2.0 + 0.6 * rand(i + 22))")
stump = recipe("tree_stump", "Tree stump", "Medidas usuais: toco de 25 a 60 cm de altura e 30 a 90 cm de diâmetro no corte, raízes que somem na terra; um anel por ano", ["2.7 * d", "h", "2.7 * d"],
               [length("h", "Altura", "Height", 0.42, 0.12, 1.2, "y"), length("d", "Diâmetro do corte", "Diameter of the cut", 0.55, 0.2, 1.4, "r"), count("roots", "Raízes", "Roots", 7, 3, 10), MOSS, switch("sprouts", "Brotos", "Sprouts", True), BARK("bark_dark"), LEAF("crown_fresh", "sprouts")],
               [lathe([["r * 1.36", -0.05], ["r * 1.32", "0.03 * h"], ["r * 1.12", "0.28 * h"], ["r * 1.03", "0.7 * h"], ["r", "h - 0.012"], ["r - 0.012", "h"], ["r - 0.026", "h - 0.003"], ["r - 0.034", "h - 0.035"]], [0, 0, 0], "bark", ALL),
                cyl("r - 0.03", 0.01, [0, "h - 0.030", 0], "wood_ring", ALL), yearly("(r - 0.031)", [0, "h - 0.0199 + 0.0007 * i", 0]),
                # checks: they open from the bark towards the middle, and close before it
                prism(0.0008, [["r * (0.12 + 0.3 * rand(i + 50))", 0], ["r - 0.034", "-0.003 - 0.004 * rand(i + 51)"], ["r - 0.034", "0.003 + 0.004 * rand(i + 51)"]], [0, f"h - 0.0180 + 0.0007 * ({RINGS})", 0], "bark", NEAR, let=dict(aa="a0 + 125 * i + 40 * rand(i + 52)"), count=3, turn=[-90, "0 - aa", 0]),
                wood("0.62 * r * sin(az)", "min(0.5 * h, 0.75 * r)", "0.62 * r * cos(az)", "1.5 * r * sin(mz)", "0.05 * r", "1.5 * r * cos(mz)", "0.32 * r", "0.17 * r", "bark", ALL, "roots", ROOT),
                wood("1.5 * r * sin(mz)", "0.05 * r", "1.5 * r * cos(mz)", "lr * sin(bz)", "-0.12 * r", "lr * cos(bz)", "0.17 * r", "0.07 * r", "bark", ALL, "roots", ROOT),
                leaves("clump", "moss", "s", "s", "round(moss * 90)", dict(k="i % 5", ty="0.95 * pow(rand(i * 5 + 100), 1.5)", s="(0.05 + 0.24 * r * rand(i * 5 + 101)) * (1.2 - 0.7 * ty)", aa="a0 + 52 * k + 30 * rand(k + 96) + 44 * (rand(i * 5 + 102) - 0.5)"), [f"({SIDE} + 0.004) * sin(aa)", "max(0, ty * h - 0.4 * s)", f"({SIDE} + 0.004) * cos(aa)"], "aa", "90 + 14 * rand(i * 5 + 103)", "20 * (rand(i * 5 + 104) - 0.5)", MID),
                leaves("bough", "leaf", "s", "s", "sprouts ? 21 : 0", dict(k="floor(i / 7)", q="i % 7", s="sz * (0.8 + 0.5 * rand(i * 5 + 201))", ak="a0 + 97 + 125 * k"), ["(r + 0.02) * sin(ak)", "0.40 * h + 0.08 * sz * q", "(r + 0.02) * cos(ak)"], "ak + (q - 3) * 34", "q % 2 ? 30 * rand(i * 5 + 202) - 25 : 62 + 40 * rand(i * 5 + 202)", "50 * (rand(i * 5 + 203) - 0.5)", ALL)],
               dict(r="d / 2", a0="360 * rand(3)", sz="min(0.16 + 0.22 * d, 0.25 + 0.6 * h)"), loose=True, over="max(0.1 + 0.1 * d, sprouts * (1.8 * sz - 0.6 * h))", below=0.06, facts=[fact("years", "Anéis no corte", "Rings on the cut", RINGS)], anchors=[anchor("seat", "sit", [0, "h", 0], when="h > 0.3 && h < 0.65")])

# ------------------------------------------------------------------ a fallen trunk, along x: it lies on its under side, so its axis falls as it thins
K = 5
RT = lambda t: f"(r * (1 - 0.30 * {t}))"
AXIS = lambda t: [f"l * ({t} - 0.5)", f"({RT(t)} - 0.02)", f"(sway * sin(180 * {t}))"]
END = "atan2(l / 5, sway * sin(36))"  # which way the first piece looks
ON = dict(ts=f"0.16 + 0.70 * (i + rand(i + 60)) / max(1, stubs)", up="75 * (rand(i + 61) - 0.5) * 2", ls="(0.6 + 1.2 * rand(i + 62)) * r + 0.06", x0=AXIS("ts")[0], y0=AXIS("ts")[1], z0=AXIS("ts")[2], ux="0.45", uy="cos(up)", uz="sin(up)", rs="r * (0.20 + 0.14 * rand(i + 63))", reach="r + ls")
log = recipe("tree_log", "Fallen trunk", "Medidas usuais: tronco caído ou serrado de 1,50 a 6 m de comprimento e 25 a 80 cm de diâmetro, mais fino na ponta; a 40 cm de altura serve de banco", ["l", "d", "d"],
             [length("l", "Comprimento", "Length", 3, 1, 8, "x", step=0.01), length("d", "Diâmetro", "Diameter", 0.46, 0.18, 1.2, "y"), count("stubs", "Galhos cortados", "Cut branches", 3, 0, 6), switch("snapped", "Ponta quebrada", "Broken end", False), MOSS, BARK("bark_brown")],
             [wood(*AXIS("ta"), *AXIS("tb"), RT("ta"), RT("tb"), "bark", ALL, K, dict(ta=f"i / {K}", tb=f"(i + 1) / {K}"), lap=0.01),
              yearly("(r * 0.93)", [f"l * -0.5 - (0.0085 + 0.0007 * i) * sin({END})", "r - 0.02 - 0.0006", f"0 - (0.0085 + 0.0007 * i) * cos({END})"], [90, END, 0]), cyl("r * 0.94", 0.003, [f"l * -0.5 - 0.0068 * sin({END})", "r - 0.0215", f"0 - 0.0068 * cos({END})"], "wood_ring", FAR, turn=[90, END, 0]),
              cyl("0.70 * r * 0.94", 0.003, [f"l * 0.5 + 0.0058 * sin({END})", "0.70 * r - 0.0215", f"0 - 0.0058 * cos({END})"], "wood_ring", FAR, when="!snapped", turn=[90, f"0 - {END}", 0]),
              {**yearly("(0.70 * r * 0.93)", [f"l * 0.5 + (0.0065 + 0.0007 * i) * sin({END})", "0.70 * r - 0.0206", f"0 - (0.0065 + 0.0007 * i) * cos({END})"], [90, f"0 - {END}", 0]), "when": "!snapped"},
              wood("l * 0.5 - 0.05", "0.70 * r - 0.02 + q * cos(aa)", "q * sin(aa)", "l * 0.5 + r * (0.15 + 0.9 * rand(i + 91))", "0.70 * r - 0.02 + 1.06 * q * cos(aa)", "1.06 * q * sin(aa)", "0.13 * r", "0.012 * r", "wood_ring", MID, "snapped ? 26 : 0", dict(aa="i * 137.5", q="0.60 * r * sqrt((i + 0.5) / 26)"), lap=0),
              wood("x0", "y0", "z0", "x0 + ux * reach", "y0 + uy * reach", "z0 + uz * reach", "rs * 1.25", "rs", "bark", ALL, "stubs", ON, lap=0),
              wood("x0 + ux * reach", "y0 + uy * reach", "z0 + uz * reach", "x0 + ux * (reach + 0.004)", "y0 + uy * (reach + 0.004)", "z0 + uz * (reach + 0.004)", "rs * 0.88", "rs * 0.88", "wood_ring", ALL, "stubs", ON, lap=0),
              leaves("clump", "moss", "s", "s", "round(moss * 200)", dict(k="i % 6", far="rand(i * 5 + 104)", ts="clamp(0.10 + 0.15 * k + 0.06 * rand(k + 90) + 0.17 * (rand(i * 5 + 100) - 0.5), 0.02, 0.95)", s="(0.05 + 0.52 * r * (0.5 + 0.8 * rand(i * 5 + 101))) * (1.15 - 0.7 * far)", fi="25 + 70 * (rand(k + 96) - 0.5) + 110 * (far - 0.5) * (i % 4 < 2 ? 1 : 0.4)", rr=f"{RT('ts')} + 0.004 + 0.008 * rand(i * 5 + 103)"), [f"l * (ts - 0.5) - s / 2", f"{RT('ts')} - 0.02 + rr * cos(fi)", "sway * sin(180 * ts) + rr * sin(fi)"], "90", "0", "0 - fi", ALL)],
             dict(r="d / 2", sway="0.02 * l * (rand(2) - 0.3)"), fixed="z", loose=True, over="0.12 + d", below=0.03, anchors=[anchor("seat", "sit", ["l * ((i + 0.5) / max(1, floor(l / 0.7)) - 0.5)", f"2 * r * (1 - 0.30 * (i + 0.5) / max(1, floor(l / 0.7)))", "sway * 0.7"], count="floor(l / 0.7)", when="d > 0.34 && d < 0.62")])

if __name__ == "__main__":
    save(stump, log)
