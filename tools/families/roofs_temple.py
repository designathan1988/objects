"""build.roofs, of temples and domes: temple tower, dome on pendentives, muqarnas, sails. Usage: python3 tools/families/roofs_temple.py"""
import math

from lib import *
from carving import num, plaque, raised, ring, running
from parts import sg
from period import A_, B_, D, H, M, W, on
from period_rooms import GILT
from walls_fine import STONE
from walls_new import METAL
from roofs_free import spun

# ------------------------------------------------------------------ temple tower
def curved(n, x, z, y, w, tall, lv=ALL, count=None, let=None, turn=None, when=None, rough=True, tag="t"):
    """A tower of level courses that follow a gentle curve, three slabs a course that cross, so that its plan has steps. `n` courses; w, tall: formulas."""
    s = lambda k: f"(1 - 0.10 * ({k}) - 0.62 * pow({k}, 2.6))"  # how wide it is at a share k of its height
    q = f"(i % {n} + 0.5) / {n}"
    out = []
    for a, b, d_ in ((1.0, 0.56, 0.0), (0.56, 1.0, 0.0), (0.82, 0.82, 0.0)):
        out.append(box(f"({w}) * {s(q)} * {a} * (i % 3 == 2 ? 0.94 : 1)", f"({tall}) / {n} * 1.02", f"({w}) * {s(q)} * {b} * (i % 3 == 2 ? 0.94 : 1)", [x, f"({y}) + ({tall}) * (i % {n}) / {n}", z], "stone", lv, count=f"{n}" + (f" * ({count})" if count else ""), let=let, turn=turn, when=when, round=0))
    return out


def crown(x, z, y, r, lv=MID, count=None, let=None, when=None, ribs=20):
    """The ribbed stone disc on the neck, with a pot on it: lobes all round a flattened ball."""
    k = dict(let=let, when=when)
    c = {} if count is None else {"count": count}
    prof = [[f"({r}) * 0.62", 0], [f"({r}) * 0.62", f"({r}) * 0.16"], [f"({r}) * 0.90", f"({r}) * 0.24"], [f"({r}) * 1.0", f"({r}) * 0.44"], [f"({r}) * 0.90", f"({r}) * 0.64"], [f"({r}) * 0.50", f"({r}) * 0.72"], [f"({r}) * 0.56", f"({r}) * 0.80"], [f"({r}) * 0.24", f"({r}) * 0.88"], [f"({r}) * 0.20", f"({r}) * 0.96"], [f"({r}) * 0.36", f"({r}) * 1.10"], [f"({r}) * 0.34", f"({r}) * 1.24"], [f"({r}) * 0.12", f"({r}) * 1.34"], [f"({r}) * 0.16", f"({r}) * 1.40"], [0, f"({r}) * 1.62"]]
    return [spun([(a or 0.002, b) for a, b in prof], [x, y, z], "stone", lv, 16 if count is None else 11, **c, **k)]


shik = recipe("roof_shikhara", "Temple tower roof", M + "towers of 6 to 15 m a side and 10 to 35 m high over the sanctum, 20 to 40 fine courses, four to eighty smaller copies of itself leaning on it, a ribbed disc a third as wide as the foot", ["w", "h", "w"],
    [W(7, 2.5, 18), H(15, 5, 45), count("clusters", "Fileiras de cópias menores", "Rows of smaller copies", 3, 0, 4), switch("balcony", "Sacadas com beiral", "Balconies with eaves", True), length("base", "Altura do embasamento", "Height of the mouldings", 1.6, 0.5, 5, step=0.05), STONE("sandstone_gold"), stuff("tip", "Remate", "Finial", "gilt_leaf", "metal stone")],
    [# the base: bands of deep mouldings, one over another, a row of diamonds and a row of leaves
     *[box(f"w * {a}", f"hb_ * {num(t)}", f"w * {b}", [0, f"hb_ * {num(y)}", 0], "stone", ALL, round=f"hb_ * {r}") for a, b in ((1.0, 0.60), (0.60, 1.0), (0.86, 0.86)) for y, t, r in ((0, 0.20, 0.02), (0.30, 0.12, 0.05), (0.52, 0.10, 0.02), (0.72, 0.13, 0.05), (0.90, 0.10, 0.03))], *[box(f"w * {num(a * 0.94)}", "hb_", f"w * {num(b * 0.94)}", [0, 0, 0], "stone", ALL) for a, b in ((1.0, 0.60), (0.60, 1.0), (0.86, 0.86))],
     *[f_ for k in range(4) for f_ in [plaque("w * 0.56", "hb_ * 0.10", [f"w * 0.471 * {num(A_(90 * k))}", "hb_ * 0.25", f"w * 0.471 * {num(B_(90 * k))}"], "stone", "diaper", turn=[0, 90 * k, 0], u=(0, "round(w * 0.56 / (hb_ * 0.10)) / 4"), v=(0, 0.25), lv=NEAR), plaque("w * 0.56", "hb_ * 0.10", [f"w * 0.471 * {num(A_(90 * k))}", "hb_ * 0.67", f"w * 0.471 * {num(B_(90 * k))}"], "stone", "lotus", turn=[0, 90 * k, 0], u=(0, "round(w * 0.56 / (hb_ * 0.10) / 0.833) / 4"), lv=NEAR)]],
     # the great tower, its disc and pot
     *curved(26, 0, 0, "hb_", "w * 0.88", "ht_"), *crown(0, 0, "hb_ + ht_ - 0.02", "w * 0.155", ALL), lathe([["w * 0.030", 0], ["w * 0.052", "w * 0.02"], ["w * 0.050", "w * 0.045"], ["w * 0.015", "w * 0.065"], ["w * 0.020", "w * 0.075"], [0, "w * 0.12"]], [0, "hb_ + ht_ + w * 0.235", 0], "tip", MID),
     # smaller copies: on each face in rows that climb, and on the corners
     *[f_ for r, (off, up, sc, tl) in enumerate(((0.37, 0.0, 0.40, 0.56), (0.30, 0.20, 0.36, 0.52), (0.215, 0.42, 0.30, 0.42), (0.150, 0.60, 0.22, 0.32))) for f_ in on(f"clusters > {r}", [*curved(12, f"w * {off} * sin(floor(i / 12) * 90)", f"w * {off} * cos(floor(i / 12) * 90)", f"hb_ + ht_ * {up}", f"w * {sc}", f"ht_ * {tl}", MID, count="4"), *crown(f"w * {off} * sin(i * 90)", f"w * {off} * cos(i * 90)", f"hb_ + ht_ * {num(up + tl)} - 0.01", f"w * {num(sc * 0.18)}", count=4)])],
     *[f_ for r, (off, up, sc, tl) in enumerate(((0.335, 0.0, 0.24, 0.30), (0.280, 0.24, 0.20, 0.26))) for f_ in on(f"clusters > {r}", [*curved(9, f"w * {num(off * 1.0)} * (floor(i / 9) % 2 == 0 ? 1 : -1)", f"w * {off} * (floor(i / 9) < 2 ? 1 : -1)", f"hb_ + ht_ * {up}", f"w * {sc}", f"ht_ * {tl}", MID, count="4"), *crown(f"w * {off} * (i % 2 == 0 ? 1 : -1)", f"w * {off} * (i < 2 ? 1 : -1)", f"hb_ + ht_ * {num(up + tl)} - 0.01", f"w * {num(sc * 0.18)}", count=4)])],
     # balconies on three faces: a floor, small columns, a sloping eave, a low pyramid
     on("balcony", [box("w * 0.34", "hb_ * 0.10", "w * 0.12", ["w * 0.50 * sin(i * 90)", "hb_ * 1.0", "w * 0.50 * cos(i * 90)"], "stone", ALL, count=4, turn=[0, "i * 90", 0], round=0.03), box("w * 0.32", "w * 0.045", "w * 0.02", ["w * 0.55 * sin(i * 90)", "hb_ * 1.10", "w * 0.55 * cos(i * 90)"], "stone", MID, count=4, turn=[0, "i * 90", 0], round=0.02), spun([["w * 0.018", 0], ["w * 0.018", "w * 0.015"], ["w * 0.012", "w * 0.025"], ["w * 0.012", "w * 0.10"], ["w * 0.022", "w * 0.125"], ["w * 0.022", "w * 0.14"]], ["w * (0.545 * sin(floor(i / 4) * 90) + 0.045 * (2 * (i % 4) - 3) * cos(floor(i / 4) * 90))", "hb_ * 1.10", "w * (0.545 * cos(floor(i / 4) * 90) - 0.045 * (2 * (i % 4) - 3) * sin(floor(i / 4) * 90))"], "stone", MID, 8, count=16),
        prism("w * 0.38", [[0, "w * 0.05"], ["w * 0.02", 0], ["w * 0.14", "-w * 0.035"], ["w * 0.145", "-w * 0.022"], ["w * 0.04", "w * 0.05"]], ["w * 0.455 * sin(i * 90)", "hb_ * 1.10 + w * 0.145", "w * 0.455 * cos(i * 90)"], "stone", ALL, count=4, turn=[0, "i * 90 - 90", 0], round=0.01), *[box(f"w * {num(0.30 - 0.07 * k)}", "w * 0.026", f"w * {num(0.13 - 0.025 * k)}", ["w * 0.50 * sin(i * 90)", f"hb_ * 1.10 + w * {num(0.185 + 0.026 * k)}", "w * 0.50 * cos(i * 90)"], "stone", MID, count=4, turn=[0, "i * 90", 0], round=0.03) for k in range(4)]])],
    dict(hb_="min(base, h * 0.3)", ht_="h - min(base, h * 0.3) - w * 0.355"), mount=0, fixed="z", over=1.9, loose=True, facts=[fact("foot", "Largura do corpo", "Width of the body", "w * 0.88", "m")])

# ------------------------------------------------------------------ dome on pendentives
a_ = 0.5  # half the square, everything in widths of it
RS = a_ * math.sqrt(2)


def pend():
    """One of the four curved triangles between the arches: rows from the point on the pier up to a quarter of the ring."""
    rows, out = 7, []
    for r in range(rows + 1):
        y = a_ * math.sin(math.radians(90 * r / rows)) * 0.999
        rad = math.sqrt(RS * RS - y * y)
        half_ = math.radians(45) - math.acos(min(1, a_ / rad))
        for c in range(7):
            t = math.radians(45) + half_ * (c / 3 - 1)
            out.append([f"w * {num(rad * math.sin(t))}", f"yp_ + w * {num(y)}", f"w * {num(rad * math.cos(t))}"])
    return out


arc_ = lambda r, m0=0, m1=180, s=12: [[f"w * {num(r * B_(a))}", f"w * {num(r * A_(a))}"] for a in range(m0, m1 + 1, s)]
dome_ = lambda r, tall, y, n=8: [[f"{r} * {num(B_(90 * k / n))}", f"{y} + {tall} * {num(A_(90 * k / n))}"] for k in range(n + 1)]
pen = recipe("dome_pendentive", "Dome on pendentives", M + "domes of 6 to 31 m on four arches as wide as the dome, rings of 12 to 40 windows, drums of a quarter to half the width, ribs of 20 to 60 cm, lead sheets of 60 cm with rolls", ["w + 3.34 * tw_", "hh_", "w + 3.34 * tw_"],
    [W(9, 4, 30, "Vão entre os pilares", "Span between the piers"), H(17, 7, 60), count("windows", "Janelas do tambor", "Windows of the drum", 16, 8, 32), ratio("drum", "Altura do tambor", "Height of the drum", 0.28, 0.12, 0.6), choice("top", "No alto", "At the top", "lantern", ("closed", "Fechada", "Closed"), ("eye", "Olho aberto", "Open eye"), ("lantern", "Lanterna", "Lantern")), switch("piers", "Pilares até o chão", "Piers down to the floor", True), stuff("inner", "Por dentro", "Inside", "wall_white", "plaster wall paint stone mosaic"), STONE("limestone", "Arcos, nervuras e pilares", "Arches, ribs and piers"), GILT("gilt_leaf"), stuff("tile", "Cobertura", "Covering", "copper_green", "metal roofing stone clay")],
    [# piers, four arches with a rolled edge, pendentives with a roundel in each
     on("piers", [box("tw_ * 1.8", "yp_", "tw_ * 1.8", ["(i % 2 == 0 ? -1 : 1) * (w / 2 + tw_ * 0.62)", 0, "(i < 2 ? -1 : 1) * (w / 2 + tw_ * 0.62)"], "stone", ALL, count=4, round=0.03), *[box(f"tw_ * {num(1.8 + o)}", f"tw_ * {t}", f"tw_ * {num(1.8 + o)}", ["(i % 2 == 0 ? -1 : 1) * (w / 2 + tw_ * 0.62)", y, "(i < 2 ? -1 : 1) * (w / 2 + tw_ * 0.62)"], "stone", ALL, count=4, round=f"tw_ * {r}") for o, t, y, r in ((0.24, 0.40, "0", 0.05), (0.16, 0.14, "tw_ * 0.40", 0.06), (0.14, 0.12, "yp_ - tw_ * 0.42", 0.04), (0.30, 0.22, "yp_ - tw_ * 0.24", 0.08))]]),
     *[prism("tw_ * 1.7", [[f"w * {num(0.5 * B_(a))}", f"w * {num(0.5 * A_(a))}"] for a in range(180, -1, -10)][::-1][::-1] + [["w / 2", "w / 2 + tw_ * 0.7"], ["-w / 2", "w / 2 + tw_ * 0.7"]], [f"(w / 2 + tw_ * 0.62) * {num(A_(90 * k))}", "yp_", f"(w / 2 + tw_ * 0.62) * {num(B_(90 * k))}"], "stone", ALL, turn=[0, 90 * k, 0], joined=True) for k in range(4)], *[tube("tw_ * 0.10", [[f"w * {num(0.503 * B_(a))}", f"w * {num(0.503 * A_(a))}", 0] for a in range(0, 181, 12)], [f"(w / 2 - tw_ * 0.18) * {num(A_(90 * k))}", "yp_", f"(w / 2 - tw_ * 0.18) * {num(B_(90 * k))}"], "stone", MID, turn=[0, 90 * k, 0], around=8) for k in range(4)], box("tw_ * 1.75", "w / 2 + tw_ * 0.7", "tw_ * 1.75", ["(i % 2 == 0 ? -1 : 1) * (w / 2 + tw_ * 0.62)", "yp_", "(i < 2 ? -1 : 1) * (w / 2 + tw_ * 0.62)"], "stone", ALL, count=4, joined=True),
     *[shell(7, [pend()[r * 7 + 6 - c] for r in range(8) for c in range(7)], 0.10, [0, 0, 0], "inner", ALL, turn=[0, 90 * k, 0], steps=2) for k in range(4)], *[f_ for k in range(4) for f_ in [{**p, "turn": [-30, 45 + 90 * k + 180, 0]} for p in raised("w * 0.16", "w * 0.16", [f"w * {num(0.560 * A_(45 + 90 * k))}", "yp_ + w * 0.300", f"w * {num(0.560 * B_(45 + 90 * k))}"], "gilt", "wreath", "w * 0.008", layers=2, lv=MID)]],
     prism(0.12, [["-(w / 2 + tw_ * 0.6)", "-(w / 2 + tw_ * 0.6)"], ["w / 2 + tw_ * 0.6", "-(w / 2 + tw_ * 0.6)"], ["w / 2 + tw_ * 0.6", "w / 2 + tw_ * 0.6"], ["-(w / 2 + tw_ * 0.6)", "w / 2 + tw_ * 0.6"]], [0, "yp_ + w / 2 + tw_ * 0.7 - 0.07", 0], "stone", ALL, turn=[-90, 0, 0], holes=[[[f"w * {num(0.5 * B_(a))}", f"w * {num(0.5 * A_(a))}"] for a in range(0, 360, 15)]]),
     # the ring, the drum with its windows in and out, a cornice
     lathe([["w * 0.485", 0], ["w * 0.470", "w * 0.012"], ["w * 0.478", "w * 0.03"], ["w * 0.462", "w * 0.05"], ["w * 0.500", "w * 0.05"]], [0, "yr_ - w * 0.05", 0], "stone", ALL),
     *[prism("w * 0.055", [["-sw_ / 2", 0], ["sw_ / 2", 0], ["sw_ / 2", "hd_"], ["-sw_ / 2", "hd_"]], ["(w * 0.515) * sin(i * 360 / windows)", "yr_", "(w * 0.515) * cos(i * 360 / windows)"], "inner", ALL, count="windows", turn=[0, "i * 360 / windows", 0], joined=True, holes=[[["-sw_ * 0.27", "hd_ * 0.16"], ["sw_ * 0.27", "hd_ * 0.16"], *[[f"sw_ * 0.27 * {num(B_(a))}", f"hd_ * 0.86 - sw_ * 0.27 + sw_ * 0.27 * {num(A_(a))}"] for a in range(0, 181, 30)]]])],
     prism(0.02, [["-sw_ * 0.27", "hd_ * 0.16"], ["sw_ * 0.27", "hd_ * 0.16"], *[[f"sw_ * 0.27 * {num(B_(a))}", f"hd_ * 0.86 - sw_ * 0.27 + sw_ * 0.27 * {num(A_(a))}"] for a in range(0, 181, 30)]], ["(w * 0.520) * sin(i * 360 / windows)", "yr_", "(w * 0.520) * cos(i * 360 / windows)"], "glass_tint", ALL, count="windows", turn=[0, "i * 360 / windows", 0]), box("sw_ * 0.03", "hd_ * 0.68", "w * 0.008", ["(w * 0.520) * sin(i * 360 / windows)", "yr_ + hd_ * 0.17", "(w * 0.520) * cos(i * 360 / windows)"], "stone", NEAR, count="windows", turn=[0, "i * 360 / windows", 0]), box("sw_ * 0.54", "sw_ * 0.03", "w * 0.008", ["(w * 0.520) * sin(floor(i / 3) * 360 / windows)", "yr_ + hd_ * (0.32 + 0.15 * (i % 3))", "(w * 0.520) * cos(floor(i / 3) * 360 / windows)"], "stone", NEAR, count="3 * windows", turn=[0, "floor(i / 3) * 360 / windows", 0]),
     lathe([["sw_ * 0.10", 0], ["sw_ * 0.07", "hd_ * 0.07"], ["sw_ * 0.065", "hd_ * 0.82"], ["sw_ * 0.10", "hd_ * 0.94"]], ["(w * 0.565) * sin((i + 0.5) * 360 / windows)", "yr_", "(w * 0.565) * cos((i + 0.5) * 360 / windows)"], "stone", MID, count="windows"), lathe([["w * 0.485", 0], ["w * 0.590", 0], ["w * 0.610", "w * 0.014"], ["w * 0.610", "w * 0.026"], ["w * 0.575", "w * 0.040"], ["w * 0.485", "w * 0.040"]], [0, "yr_ + hd_ - w * 0.02", 0], "stone", ALL), lathe([["w * 0.590", 0], ["w * 0.590", "w * 0.02"], ["w * 0.52", "w * 0.03"]], [0, "yr_ - w * 0.02", 0], "stone", MID),
     # the dome: inside with ribs, outside in sheets with rolls, an eye or a lantern
     shell(25, [[f"w * {num(0.488 * math.cos(math.radians(p)) * math.sin(math.radians(t)))}", f"hc_ * {num(math.sin(math.radians(p)))}", f"w * {num(0.488 * math.cos(math.radians(p)) * math.cos(math.radians(t)))}"] for p in (0, 20, 40, 60, 80) for t in range(0, 361, 15)], 0.02, [0, "yd_", 0], "inner", ALL, steps=2), *[shell(2, [[f"({s}) * sw_ * 0.10 * {num(max(0.25, B_(p)))}", f"hc_ * {num(A_(p))} - w * 0.010", f"w * {num(0.478 * B_(p))}"] for p in (0, 16, 32, 48, 64, 79) for s in (1, -1)], 0.04, [0, "yd_", 0], "stone", MID, count="windows", turn=[0, "(i + 0.5) * 360 / windows", 0], steps=2)],
     shell(25, [[f"w * {num(0.525 * math.cos(math.radians(p)) * math.sin(math.radians(t)))}", f"(hc_ + w * 0.03) * {num(math.sin(math.radians(p)))}", f"w * {num(0.525 * math.cos(math.radians(p)) * math.cos(math.radians(t)))}"] for p in (0, 20, 40, 60, 80) for t in range(0, 361, 15)][::1], 0.06, [0, "yd_", 0], "tile", ALL, steps=2), *[tube("w * 0.0055", [[0, f"(hc_ + w * 0.034) * {num(A_(p))}", f"w * {num(0.529 * B_(p))}"] for p in range(0, 81, 16)], [0, "yd_", 0], "tile", MID, count="2 * windows", turn=[0, "i * 180 / windows", 0], around=5)],
     lathe([["w * 0.075", 0], ["w * 0.105", 0], ["w * 0.110", "w * 0.02"], ["w * 0.105", "w * 0.035"], ["w * 0.075", "w * 0.035"], ["w * 0.075", 0]], [0, "yd_ + hc_ * 0.985 + w * 0.016", 0], "stone", ALL), on("top == 0", lathe([[0, 0], ["w * 0.08", 0], ["w * 0.10", "w * 0.02"], ["w * 0.05", "w * 0.05"], ["w * 0.02", "w * 0.07"], ["w * 0.03", "w * 0.09"], [0, "w * 0.13"]], [0, "yd_ + hc_ * 0.985 + w * 0.04", 0], "gilt", ALL)),
     on("top == 2", [box("w * 0.020", "hl_ * 0.55", "w * 0.020", ["w * 0.085 * sin(i * 45 + 22.5)", "yl_", "w * 0.085 * cos(i * 45 + 22.5)"], "stone", ALL, count=8, turn=[0, "i * 45 + 22.5", 0], round=0.01), lathe([["w * 0.078", 0], ["w * 0.110", 0], ["w * 0.118", "w * 0.012"], ["w * 0.085", "w * 0.025"]], [0, "yl_ + hl_ * 0.55", 0], "stone", ALL), lathe([["w * 0.105", 0], ["w * 0.098", "hl_ * 0.12"], ["w * 0.070", "hl_ * 0.22"], ["w * 0.022", "hl_ * 0.29"], ["w * 0.012", "hl_ * 0.33"], ["w * 0.022", "hl_ * 0.36"], ["w * 0.006", "hl_ * 0.40"], [0, "hl_ * 0.45"]], [0, "yl_ + hl_ * 0.55 + w * 0.012", 0], "tile", ALL), cyl("w * 0.076", "hl_ * 0.55", [0, "yl_", 0], "glass_tint", ALL)])],
    dict(tw_="w * 0.10", hd_="w * drum", hc_="w * 0.44", hl_="top == 2 ? w * 0.24 : top == 0 ? w * 0.17 : w * 0.055", hh_="max(h, w * (1.05 + drum + (top == 2 ? 0.24 : top == 0 ? 0.17 : 0.055)) + 2)", yp_="max(0.05, hh_ - w * 0.5 - w * 0.05 - w * drum - w * 0.02 - w * 0.44 - (top == 2 ? w * 0.24 : top == 0 ? w * 0.17 : w * 0.055) - w * 0.04)", yr_="yp_ + w * 0.55", yd_="yr_ + hd_ + w * 0.02", yl_="yd_ + hc_ * 0.985 + w * 0.05", sw_="2 * w * 0.515 * tan(180 / windows)"), mount=0, fixed="z", over=0.5, loose=True, facts=[fact("clear", "Altura livre no centro", "Clear height in the middle", "yd_ + hc_", "m")])

# ------------------------------------------------------------------ muqarnas
T = 9  # the most tiers a vault may have
muq = recipe("muqarnas", "Muqarnas vault", M + "vaults of 3 to 8 m over a room of eight sides, 5 to 9 rings of cells of 15 to 40 cm, thousands of prisms of plaster cast in seven shapes, painted blue, green, red and gold in their hollows", ["w", "h", "w"],
    [W(4.6, 2, 10), H(3.2, 1.2, 8), count("tiers", "Fileiras de células", "Rings of cells", 7, 4, T), count("sides", "Lados da estrela", "Points of the star", 8, 6, 12), switch("drops", "Pingentes", "Drops", True), stuff("body", "Gesso", "Plaster", "limewash", "plaster wall stone paint"), stuff("deep", "Cor nos vãos", "Colour in the hollows", "painted_azure", "paint plaster wall azulejo"), GILT("gilt_leaf")],
    [# the shell that carries them, seen from outside: an eight-sided box with a plain dome
     *[box("w / 2 * 0.8284 + 0.1", "0.35", 0.12, [f"(w / 2 - 0.06) * {num(A_(45 * k))}", 0, f"(w / 2 - 0.06) * {num(B_(45 * k))}"], "body", ALL, turn=[0, 45 * k, 0]) for k in range(8)], shell(25, [[f"(w / 2 + 0.02) * {num(math.cos(math.radians(p)) ** 0.8 * math.sin(math.radians(t)))}", f"0.30 + (h - 0.30) * {num(math.sin(math.radians(p)) ** 0.95 if p else 0)}", f"(w / 2 + 0.02) * {num(math.cos(math.radians(p)) ** 0.8 * math.cos(math.radians(t)))}"] for p in (0, 22, 45, 68, 86) for t in range(0, 361, 15)], 0.05, [0, 0, 0], "body", ALL, steps=1)],
    dict(hr_="h - 0.30"), mount=0, fixed="z", over=0.2, facts=[fact("cells", "Células", "Cells", "sides * tiers * (tiers + 5) / 2")])
muq = {k: v for k, v in muq.items() if v is not None}


def ring_cells(k):
    """The cells of the ring k: `2 * sides` near the wall, fewer towards the star; every other ring half a step round."""
    s = lambda q: f"(({q}) / tiers)"
    rr = lambda q: f"(w / 2 - 0.10) * pow(cos({s(q)} * 86), 0.85)"  # how far from the middle, and how high, a ring stands
    yy = lambda q: f"0.02 + (h - 0.14) * pow(sin({s(q)} * 86), 0.95)"
    n = f"sides * (tiers - {k} > {T // 2} ? 4 : tiers - {k} > 2 ? 2 : 1)"
    half_ = f"180 / ({n})"
    ang = f"(i + {0.5 if k % 2 else 0}) * 360 / ({n})"
    r0, r1, y0, y1 = rr(k), rr(k + 1), yy(k), yy(k + 1)
    out = []
    # the hollow: a net of 5 by 4, its middle drawn back, its head curving in to the ring above
    net = []
    for v, (f0, back, sq) in enumerate(((0.0, 0.10, 0.96), (0.38, 0.34, 0.90), (0.74, 0.30, 0.62), (1.0, 0.0, 0.06))):
        for c in range(5):
            u = c / 2 - 1
            r = f"(({r0}) + (({r1}) - ({r0})) * {num(f0 ** 1.7)} + (({r0}) - ({r1})) * {num(back * (1 - u * u))})"
            net.append([f"{r} * sin({half_} * {num(u * sq)})", f"({y0}) + (({y1}) - ({y0})) * {num(f0 + (0.10 * (1 - abs(u)) if 0 < f0 < 1 else 0))}", f"{r} * cos({half_} * {num(u * sq)})"])
    flip = [net[r * 5 + 4 - c] for r in range(4) for c in range(5)]
    out.append(shell(5, flip, 0.02, [0, 0, 0], ["body", "deep", "body"], MID, pick=f"(i + {k}) % 3", count=n, turn=[0, ang, 0], steps=1, hide="left right top bottom"))
    # the kite between two cells, standing out to a point that hangs a little
    kite = [[f"({r1}) * sin({half_} * {q})", y1, f"({r1}) * cos({half_} * {q})"] for q in (-0.55, 0.55)]
    out.append(shell(3, [["0", f"({y0}) - (({y1}) - ({y0})) * 0.10", f"({r0}) - 0.004"], ["0", f"({y0}) - (({y1}) - ({y0})) * 0.10", f"({r0}) - 0.004"], ["0", f"({y0}) - (({y1}) - ({y0})) * 0.10", f"({r0}) - 0.004"], [f"({r1}) * sin({half_} * 0.62)", y1, f"({r1}) * cos({half_} * 0.62) + 0.01"], ["0", f"({y0}) + (({y1}) - ({y0})) * 0.80", f"({r1}) + (({r0}) - ({r1})) * 0.10"], [f"-({r1}) * sin({half_} * 0.62)", y1, f"({r1}) * cos({half_} * 0.62) + 0.01"]], 0.02, [0, 0, 0], ["body", "gilt", "body", "body"], MID, pick=f"(i + {k}) % 4", count=n, turn=[0, f"{ang} + {half_}", 0], steps=1, flat=True))
    if k % 2 == 1:
        out.append(skin([[0, -0.16, 0], [0, -0.10, 0], [0, -0.06, 0], [0, -0.02, 0], [0, 0.02, 0]], [[0.006] * 2, [0.030] * 2, [0.021] * 2, [0.036] * 2, [0.030] * 2], [f"(({r0}) - 0.03) * sin({ang} + {half_})", f"({y0}) - (({y1}) - ({y0})) * 0.06", f"(({r0}) - 0.03) * cos({ang} + {half_})"], "gilt", NEAR, count=n, when="drops", steps=1, around=7))
    return out


muq["parts"] += flat_list([on(f"tiers > {k}", ring_cells(k)) for k in range(T)]) + [prism(0.03, [[f"w * {num((0.075 if q % 2 else 0.035) * math.sin(math.radians(22.5 * q)))}", f"w * {num((0.075 if q % 2 else 0.035) * math.cos(math.radians(22.5 * q)))}"] for q in range(16)][::-1], [0, "h - 0.16", 0], "gilt", ALL, turn=[90, 0, 0])]

if __name__ == "__main__":
    save(shik, pen, muq)
