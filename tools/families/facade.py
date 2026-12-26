"""build.facade. Usage: python tools/families/facade.py"""
import math

from lib import *

M = "Market sizes: "
NBR = "ABNT NBR 14718: railing of 1.10 m, gaps of up to 11 cm; "
X = lambda d, lo, hi, pt="Largura", en="Width", **k: length("w", pt, en, d, lo, hi, "x", **k)
Y = lambda d, lo, hi, pt="Altura", en="Height", **k: length("h", pt, en, d, lo, hi, "y", **k)
Z = lambda d, lo, hi, pt="Avanço", en="Projection", **k: length("d", pt, en, d, lo, hi, "z", **k)
BODY = lambda d="wall_render", pt="Material", en="Material", id="body": stuff(id, pt, en, d, "wall stone masonry wood")
STONE = lambda d="concrete_fair", pt="Material", en="Material", id="stone", when=None: stuff(id, pt, en, d, "stone wall wood clay", when)
METAL = lambda d="graphite", pt="Metal", en="Metal", id="metal", when=None: stuff(id, pt, en, d, "metal paint", when)
GLASS = lambda d="glass", when=None: stuff("glass", "Vidro", "Glass", d, "glass", when)
sg, sx, sz = "(i == 0 ? -1 : 1)", "(i % 2 == 0 ? -1 : 1)", "(i < 2 ? -1 : 1)"
on = lambda c, parts: [{**p, "when": f"({p['when']}) && ({c})" if "when" in p else c} for p in flat_list(parts)]


def guard(w, d, y, h="1.1", kind="guard", m="metal", body="body", z0=None):
    """A guard on three sides of a balcony: bars, glass or a low wall. The back is against the wall."""
    f, s, zc = f"({d}) / 2 - 0.04", f"({w}) / 2 - 0.04", "0"
    nx, nz = f"max(2, min(90, ceil(({w} - 0.08) / 0.115)))", f"max(2, min(50, ceil(({d} - 0.06) / 0.115)))"
    top = f"{y} + {h}"
    return [on(f"{kind} == 0", [cyl(0.0065, f"{h} - 0.14", [f"-({w}) / 2 + 0.04 + ({w} - 0.08) * i / ({nx})", f"{y} + 0.1", f], m, NEAR, count=f"{nx} + 1", hide="top bottom"), cyl(0.0065, f"{h} - 0.14", [f"{sx} * ({s})", f"{y} + 0.1", f"-({d}) / 2 + ({d} - 0.06) * (floor(i / 2) + 0.5) / ({nz})"], m, NEAR, count=f"({nz}) * 2", hide="top bottom"), *[box(wide, f"{h} - 0.14", wide, [f"-({w}) / 2 + 0.04 + ({w} - 0.08) * i / ({nx})", f"{y} + 0.1", f], m, lv, count=f"{nx} + 1", hide="top bottom" + ends) for lv, wide, ends in (([1, 1], 0.0105, ""), (FAR, 0.017, " left right"))],
                                *[box(wide, f"{h} - 0.14", wide, [f"{sx} * ({s})", f"{y} + 0.1", f"-({d}) / 2 + ({d} - 0.06) * (floor(i / 2) + 0.5) / ({nz})"], m, lv, count=f"({nz}) * 2", hide="top bottom" + ends) for lv, wide, ends in (([1, 1], 0.0105, ""), (FAR, 0.017, " front back"))]]),
            on(f"{kind} == 1", [box(f"{w} - 0.1", f"{h} - 0.1", 0.016, [0, f"{y} + 0.06", f], "glass", ALL, hide="left right"), box(0.016, f"{h} - 0.1", f"{d} - 0.06", [f"{sg} * ({s})", f"{y} + 0.06", -0.02], "glass", ALL, count=2, hide="front back")]),
            on(f"{kind} == 2", [box(w, f"{h} - 0.04", 0.12, [0, y, f"({d}) / 2 - 0.06"], body, ALL, joined=True), box(0.12, f"{h} - 0.04", f"{d} - 0.12", [f"{sg} * (({w}) / 2 - 0.06)", y, -0.06], body, ALL, count=2, joined=True), box(f"{w} + 0.03", 0.04, 0.16, [0, f"{top} - 0.04", f"({d}) / 2 - 0.06"], "stone", ALL, round=0.006), box(0.16, 0.04, f"{d} - 0.14", [f"{sg} * (({w}) / 2 - 0.06)", f"{top} - 0.04", -0.07], "stone", ALL, count=2, round=0.006)]),
            on(f"{kind} < 2", [box(f"{w} - 0.03", 0.035, 0.05, [0, f"{top} - 0.035", f], m, ALL, round=0.005), box(0.05, 0.035, f"{d} - 0.06", [f"{sg} * ({s})", f"{top} - 0.035", -0.03], m, ALL, count=2, round=0.005), box(f"{w} - 0.06", 0.025, 0.035, [0, f"{y} + 0.075", f], m, ALL), box(0.035, 0.025, f"{d} - 0.06", [f"{sg} * ({s})", f"{y} + 0.075", -0.03], m, ALL, count=2), box(0.045, h, 0.045, [f"{sg} * ({s})", y, f], m, ALL, count=2, round=0.004, grain="y")])]


GUARD = lambda d="bars": choice("guard", "Guarda-corpo", "Railing", d, ("bars", "Barras", "Bars"), ("glass", "Vidro", "Glass"), ("wall", "Alvenaria", "Masonry"))

# ------------------------------------------------------------------ balconies
balcony = recipe("balcony", "Balcony", NBR + "projection of 1.00 to 1.50 m, slab of 10 to 15 cm with a fall of 1% and a drain spout", ["w", "h", "d"], [X(2.6, 1, 8), Y(1.24, 1.15, 1.7, "Altura (laje e guarda-corpo)", "Height (slab and railing)"), Z(1.2, 0.5, 2.5), length("t", "Espessura da laje", "Slab thickness", 0.14, 0.08, 0.3), GUARD(), choice("under", "Por baixo", "Underneath", "brackets", ("plain", "Liso", "Plain"), ("brackets", "Consoles", "Brackets")), BODY("wall_render", "Laje", "Slab"), STONE("floor_porcelain_light", "Piso e topo", "Floor and coping"), only("guard != 2", METAL("iron_black")), GLASS(when="guard == 1")],
    [box("w", "t", "d", [0, 0, 0], "body", ALL, round=0.008, joined=True), box("w - 0.12", 0.012, "d - 0.08", [0, "t - 0.004", -0.03], "stone", ALL, hide="bottom", joined=True), guard("w", "d", "t", "(h - t)"), profile([["-d / 2", -0.32], ["-d / 2 + 0.14", -0.32, 0, "0.05"], ["d * 0.28", -0.06], ["d * 0.28", 0], ["-d / 2", 0]], 0.16, ["-w / 2 + 0.25 + (w - 0.5) * i / (nk - 1)", 0, 0], "body", ALL, count="under == 1 ? nk : 0"), cyl(0.02, 0.09, [f"{sg} * (w / 2 - 0.14)", "t * 0.6 - 0.045", "d / 2 + 0.03"], "galvanised", MID, count=2, turn=[90, 0, 0]), cyl(0.016, 0.001, [f"{sg} * (w / 2 - 0.14)", "t * 0.6 - 0.0005", "d / 2 + 0.0753"], "shadow_gap", NEAR, count=2, turn=[90, 0, 0], hide="bottom")],
    dict(nk="max(2, round(w / 1.1))"), below="under == 1 ? 0.33 : 0", over=0.08, mount=2.7, loose=True, clear=dict(back=0.6), anchors=[anchor("stand", "stand", [0, "t", 0], 0), anchor("floor", "surface", [0, "t + 0.01", 0])], facts=[fact("area", "Área", "Area", "w * d", "m2")])


def door(w, h, y, z, m="metal"):
    """Sliding glass doors: leaves on two tracks."""
    n, lw = f"max(2, 2 * round(({w}) / 1.8))", f"(({w}) / max(2, 2 * round(({w}) / 1.8)))"
    x = f"-({w}) / 2 + {lw} * (k + 0.5)"
    zz = f"({z}) + (k % 2 == 0 ? 0.02 : -0.02)"
    return [box(lw, f"{h} - 0.1", 0.008, [x, f"{y} + 0.05", zz], "glass", ALL, let=dict(k="i"), count=n, hide="left right top bottom", moves="leaf"), box(f"q < 2 ? 0.05 : {lw}", f"q < 2 ? {h} - 0.04 : 0.05", 0.036, [f"{x} + (q == 0 ? -1 : q == 1 ? 1 : 0) * ({lw} / 2 - 0.025)", f"{y} + 0.02 + (q == 3 ? {h} - 0.09 : 0)", zz], m, MID, let=dict(k="floor(i / 4)", q="i % 4"), count=f"({n}) * 4", round=0.002, moves="leaf"), box(w, 0.04, 0.1, [0, f"{y} + {h} - 0.04", z], m, ALL), box(w, 0.02, 0.1, [0, y, z], m, MID)], dict(id="leaf", name=two("Portas", "Doors"), kind="slide", axis=["i % 2 == 0 ? 1 : -1", 0, 0], each=n, open=f"floor(i / 2) * 2 == i ? {lw} - 0.05 : 0", seconds=1.2)


doors, door_moves = door("w - 0.3", "2.2", "0.1", "-d / 2 + 0.06")
loggia = recipe("loggia", "Loggia", NBR + "recess of 1.00 to 2.00 m into the facade, ceiling height of the storey", ["w", "h", "d"], [X(3.2, 1.4, 9), Y(2.7, 2.45, 3.6), Z(1.5, 0.8, 3, "Recuo", "Recess"), GUARD("glass"), switch("lit", "Luz no teto", "Ceiling light", True), BODY("wall_paint", "Paredes e teto", "Walls and ceiling"), STONE("floor_porcelain_light", "Piso", "Floor"), METAL("graphite"), GLASS()],
    [box("w", 0.1, "d", [0, 0, 0], "stone", ALL, joined=True, hide="bottom left right back"), box("w", 0.08, "d", [0, "h - 0.08", 0], "body", ALL, hide="top left right back", joined=True), box(0.06, "h - 0.18", "d", [f"{sg} * (w / 2 - 0.03)", 0.1, 0], "body", ALL, count=2, hide="top bottom", joined=True), box(0.12, "h - 0.18", 0.1, [f"{sg} * (w / 2 - 0.1)", 0.1, "-d / 2 + 0.06"], "body", ALL, count=2, joined=True), box("w - 0.12", "max(0.02, h - 2.38)", 0.1, [0, "h - 0.08 - max(0.02, h - 2.38)", "-d / 2 + 0.06"], "body", ALL, joined=True), box("w - 0.12", "h - 0.18", 0.01, [0, 0.1, "-d / 2 + 0.005"], "shadow_gap", ALL, hide="top bottom left right"), doors,
     on("guard == 0", [cyl(0.0065, 0.96, ["-w / 2 + 0.06 + (w - 0.12) * (i + 0.5) / nb", 0.2, "d / 2 - 0.05"], "metal", NEAR, count="nb", hide="top bottom"), box("w - 0.12", 0.96, 0.006, [0, 0.2, "d / 2 - 0.05"], "screen_mesh", FROM_MID, hide="left right top bottom")]), box("w - 0.13", 1.0, 0.016, [0, 0.16, "d / 2 - 0.05"], "glass", ALL, when="guard == 1", hide="left right"), box("w - 0.12", 1.06, 0.12, [0, 0.1, "d / 2 - 0.06"], "body", ALL, when="guard == 2", joined=True), box("w - 0.12", 0.035, 0.05, [0, 1.165, "d / 2 - 0.05"], "metal", ALL, round=0.005), box("w - 0.12", 0.025, 0.035, [0, 0.17, "d / 2 - 0.05"], "metal", MID, when="guard == 0"), cyl(0.09, 0.03, [0, "h - 0.11", 0], "lamp_strip", MID, when="lit")],
    dict(nb="max(3, ceil((w - 0.12) / 0.115))"), cut=dict(w="w", h="h"), recess=True, mount=0, moving=[door_moves], lights=[dict(at=[0, "h - 0.15", 0], lumens=700, kelvin=3000, when="lit")], anchors=[anchor("stand", "stand", [0, 0.1, 0], 0)], facts=[fact("area", "Área", "Area", "w * d", "m2")])

doors, door_moves = door("w - 1.0", "2.2", "t", "-d / 2 + 0.05")
gourmet = recipe("gourmet_balcony", "Terrace with a grill", NBR + "projection of 1.80 to 3.00 m, counter at 90 cm and 60 cm deep, barbecue of 60 to 80 cm, retractable glass enclosure", ["w", "h", "d"], [X(4.4, 3, 9), Y(2.85, 2.6, 3.6), Z(2.1, 1.5, 3.5), choice("side", "Bancada", "Counter", "left", ("left", "À esquerda", "Left"), ("right", "À direita", "Right")), switch("curtain", "Fechamento de vidro", "Glass curtain", False), switch("lit", "Luzes", "Lights", True), BODY("wall_render", "Lajes e parede", "Slabs and wall"), STONE("granite_grey", "Bancada e piso", "Counter and floor"), stuff("brick", "Churrasqueira", "Grill", "brick_red", "masonry wall stone"), METAL("graphite"), GLASS()],
    [box("w", "t", "d", [0, "i == 0 ? 0 : h - t", 0], "body", ALL, count=2, round=0.008, joined=True), box("w - 0.12", 0.012, "d - 0.1", [0, "t - 0.004", -0.03], "stone", ALL, hide="bottom", joined=True), box(0.12, "h - 2 * t", "d - 0.02", ["sd * (w / 2 - 0.06)", "t", -0.01], "body", ALL, joined=True), doors, box("w - 0.2", "h - 2 * t - 2.2", 0.1, [0, "t + 2.2", "-d / 2 + 0.05"], "body", ALL, joined=True), box(0.5, "h - 2 * t", 0.1, [f"{sg} * (w / 2 - 0.25)", "t", "-d / 2 + 0.05"], "body", ALL, count=2, joined=True),
     on("!curtain", [box("w - 0.2", 1.0, 0.016, ["-sd * 0.06", "t + 0.06", "d / 2 - 0.05"], "glass", ALL, hide="left right")]), box("(w - 0.2) / np - 0.004", "h - 2 * t - 0.06", 0.01, ["-w / 2 + 0.05 + (sd > 0 ? 0 : 0.1) + (w - 0.2) / np * (i + 0.5)", "t + 0.03", "d / 2 - 0.05"], "glass", ALL, count="curtain ? np : 0", hide="left right"), box("w - 0.12", 0.035, 0.05, ["-sd * 0.06", "t + 1.065", "d / 2 - 0.05"], "metal", ALL, when="!curtain", round=0.005), box(0.016, 1.0, "d - 0.1", ["-sd * (w / 2 - 0.05)", "t + 0.06", -0.03], "glass", ALL, hide="front back"), box(0.05, 0.035, "d - 0.06", ["-sd * (w / 2 - 0.05)", "t + 1.065", -0.03], "metal", ALL, round=0.005),
     box(0.6, 0.04, "d - 0.35", ["sd * (w / 2 - 0.42)", "t + 0.88", 0.1], "stone", ALL, round=0.004), box(0.56, 0.86, "d - 0.42", ["sd * (w / 2 - 0.4)", "t + 0.02", 0.1], "oak_smoked", ALL, round=0.003), box(0.004, 0.78, 0.0025, ["sd * (w / 2 - 0.682)", "t + 0.05", "-d / 2 + 0.35 + (d - 0.5) * (i + 1) / 4"], "shadow_gap", NEAR, count=3), box(0.012, 0.012, 0.22, ["sd * (w / 2 - 0.69)", "t + 0.76", "-d / 2 + 0.35 + (d - 0.5) * (i + 0.5) / 4"], "metal", NEAR, count=4, round=0.002),
     box(0.6, 0.75, 0.75, ["sd * (w / 2 - 0.42)", "t + 0.92", "d / 2 - 0.65"], "brick", ALL, joined=True, grain="x"), box(0.03, 0.42, 0.55, ["sd * (w / 2 - 0.725)", "t + 1.02", "d / 2 - 0.65"], "lacquer_black", MID), box(0.02, 0.01, 0.56, ["sd * (w / 2 - 0.74)", "t + 1.18", "d / 2 - 0.65"], "steel_brushed", NEAR), box(0.32, "h - t - t - 1.67", 0.32, ["sd * (w / 2 - 0.34)", "t + 1.67", "d / 2 - 0.65"], "brick", ALL, joined=True, grain="x", hide="top bottom"), box(0.34, 0.006, 0.42, ["sd * (w / 2 - 0.42)", "t + 0.918", "-d / 2 + 0.75"], "steel_brushed", MID, round=0.002), tube(0.011, [[0, 0, 0], [0, 0.26, 0], ["-sd * 0.16", 0.26, 0], ["-sd * 0.16", 0.2, 0]], ["sd * (w / 2 - 0.2)", "t + 0.92", "-d / 2 + 0.75"], "steel_brushed", NEAR, bend=0.05), cyl(0.05, 0.012, ["-w / 2 + w * (i + 0.5) / 3", "h - t - 0.012", 0.1], "lamp_strip", MID, count="lit ? 3 : 0")],
    dict(t="0.14", sd="side == 0 ? -1 : 1", np="max(3, round(w / 0.7))"), mount=2.7, over=0.02, moving=[door_moves], lights=[dict(at=["-w / 2 + w * (i + 0.5) / 3", "h - 0.2", 0.1], lumens=500, kelvin=3000, cone=110, count="lit ? 3 : 0")], anchors=[anchor("grill", "hand", ["sd * (w / 2 - 0.75)", "t + 1.1", "d / 2 - 0.65"], "sd * 90"), anchor("counter", "surface", ["sd * (w / 2 - 0.42)", "t + 0.92", 0.05]), anchor("water", "water", ["sd * (w / 2 - 0.42)", "t + 0.92", "-d / 2 + 0.75"]), anchor("stand", "stand", [0, "t", 0], 0)], facts=[fact("area", "Área", "Area", "w * d", "m2")])

# ------------------------------------------------------------------ letters made of strokes: a cap is one unit high
S = {"A": (0.72, [[[0, 0], [0.36, 1], [0.72, 0]], [[0.14, 0.36], [0.58, 0.36]]]), "B": (0.62, [[[0, 0.53], [0, 1], [0.42, 1], [0.56, 0.88], [0.56, 0.66], [0.42, 0.53], [0, 0.53]], [[0, 0.53], [0, 0], [0.46, 0], [0.62, 0.14], [0.62, 0.4], [0.42, 0.53]]]), "C": (0.68, [[[0.68, 0.82], [0.5, 1], [0.2, 1], [0, 0.78], [0, 0.22], [0.2, 0], [0.5, 0], [0.68, 0.18]]]), "D": (0.68, [[[0, 0], [0, 1], [0.42, 1], [0.68, 0.76], [0.68, 0.24], [0.42, 0], [0, 0.0001]]]), "E": (0.56, [[[0.56, 1], [0, 1], [0, 0], [0.56, 0]], [[0, 0.52], [0.46, 0.52]]]), "F": (0.54, [[[0.54, 1], [0, 1], [0, 0]], [[0, 0.52], [0.44, 0.52]]]),
     "I": (0.0, [[[0, 0], [0, 1]]]), "J": (0.5, [[[0.5, 1], [0.5, 0.2], [0.34, 0], [0.12, 0], [0, 0.16]]]), "L": (0.52, [[[0, 1], [0, 0], [0.52, 0]]]), "M": (0.82, [[[0, 0], [0, 1], [0.41, 0.35], [0.82, 1], [0.82, 0]]]), "N": (0.68, [[[0, 0], [0, 1], [0.68, 0], [0.68, 1]]]), "O": (0.74, [[[0.24, 0], [0, 0.24], [0, 0.76], [0.24, 1], [0.5, 1], [0.74, 0.76], [0.74, 0.24], [0.5, 0], [0.24, 0]]]), "P": (0.6, [[[0, 0], [0, 1], [0.42, 1], [0.6, 0.86], [0.6, 0.6], [0.42, 0.46], [0, 0.46]]]), "R": (0.62, [[[0, 0], [0, 1], [0.42, 1], [0.6, 0.86], [0.6, 0.6], [0.42, 0.46], [0, 0.46]], [[0.3, 0.46], [0.62, 0]]]),
     "S": (0.58, [[[0.56, 0.84], [0.42, 1], [0.16, 1], [0, 0.84], [0, 0.66], [0.14, 0.54], [0.44, 0.46], [0.58, 0.34], [0.58, 0.16], [0.42, 0], [0.14, 0], [0, 0.16]]]), "T": (0.64, [[[0, 1], [0.64, 1]], [[0.32, 1], [0.32, 0]]]), "U": (0.66, [[[0, 1], [0, 0.22], [0.2, 0], [0.46, 0], [0.66, 0.22], [0.66, 1]]]), "V": (0.7, [[[0, 1], [0.35, 0], [0.7, 1]]])}
S.update({"G": (0.7, [[[0.68, 0.82], [0.5, 1], [0.2, 1], [0, 0.78], [0, 0.22], [0.2, 0], [0.52, 0], [0.7, 0.18], [0.7, 0.46], [0.4, 0.46]]]), "H": (0.66, [[[0, 0], [0, 1]], [[0.66, 0], [0.66, 1]], [[0, 0.52], [0.66, 0.52]]]), "K": (0.64, [[[0, 0], [0, 1]], [[0.6, 1], [0.03, 0.4]], [[0.22, 0.6], [0.64, 0]]]), "W": (1.0, [[[0, 1], [0.25, 0], [0.5, 0.8], [0.75, 0], [1, 1]]]), "X": (0.68, [[[0, 0], [0.68, 1]], [[0, 1], [0.68, 0]]]), "Y": (0.7, [[[0, 1], [0.35, 0.46], [0.7, 1]], [[0.35, 0.46], [0.35, 0]]])})
DIGIT = {0: [[[0.18, 0], [0, 0.2], [0, 0.8], [0.18, 1], [0.38, 1], [0.56, 0.8], [0.56, 0.2], [0.38, 0], [0.18, 0]]], 1: [[[0.12, 0.78], [0.34, 1], [0.34, 0]]], 2: [[[0, 0.78], [0.16, 1], [0.4, 1], [0.56, 0.82], [0.56, 0.62], [0, 0], [0.56, 0]]], 3: [[[0.02, 1], [0.54, 1], [0.24, 0.6], [0.42, 0.58], [0.56, 0.42], [0.56, 0.18], [0.4, 0], [0.16, 0], [0, 0.16]]], 4: [[[0.4, 0], [0.4, 1], [0, 0.3], [0.56, 0.3]]], 5: [[[0.52, 1], [0.08, 1], [0.04, 0.54], [0.36, 0.6], [0.56, 0.42], [0.56, 0.18], [0.4, 0], [0.14, 0], [0, 0.14]]], 6: [[[0.48, 0.98], [0.2, 0.74], [0, 0.36], [0, 0.18], [0.18, 0], [0.38, 0], [0.56, 0.18], [0.56, 0.38], [0.38, 0.54], [0.16, 0.52], [0.02, 0.36]]], 7: [[[0, 1], [0.56, 1], [0.2, 0]]], 8: [[[0.18, 0.54], [0.04, 0.7], [0.04, 0.86], [0.18, 1], [0.38, 1], [0.52, 0.86], [0.52, 0.7], [0.38, 0.54], [0.18, 0.54]], [[0.18, 0.54], [0, 0.36], [0, 0.16], [0.18, 0], [0.38, 0], [0.56, 0.16], [0.56, 0.36], [0.38, 0.54]]], 9: [[[0.08, 0.02], [0.36, 0.26], [0.56, 0.64], [0.56, 0.82], [0.38, 1], [0.18, 1], [0, 0.82], [0, 0.62], [0.18, 0.46], [0.4, 0.48], [0.54, 0.64]]]}
wide_of = lambda word: sum(S[c][0] for c in word) + 0.3 * (len(word) - 1)


def outlines(lines, half, legs_=3):
    """The outlines of strokes `half` wide on each side, mitred at their corners and cut in pieces of a few legs, so that no outline crosses itself."""
    out = []
    for line in lines:
        ring = math.dist(line[0], line[-1]) < 0.01
        pts = line[:-1] if ring else line
        n, edge = len(pts), []
        legs = [(pts[i], pts[(i + 1) % n]) for i in range(n if ring else n - 1)]
        side = [((a[1] - b[1]) / math.dist(a, b), (b[0] - a[0]) / math.dist(a, b)) for a, b in legs]
        for i in range(n + 1 if ring else n):
            a, b = (side[(i - 1) % n], side[i % n]) if ring else (side[max(i - 1, 0)], side[min(i, n - 2)])
            (x, y), both = pts[i % n], math.hypot(a[0] + b[0], a[1] + b[1])
            inner, outer = 2 * half / both, min(2 * half / both, 1.7 * half)  # a sharp corner is cut short outside, so that it grows no spike
            right, left = (outer, inner) if a[0] * b[1] > a[1] * b[0] else (inner, outer)
            u, v_ = (a[0] + b[0]) / both, (a[1] + b[1]) / both
            edge.append(((x - u * right, y - v_ * right), (x + u * left, y + v_ * left)))
        for i in range(0, len(edge) - 1, legs_):
            some = edge[i:i + legs_ + 1]
            out.append([q for q, _ in some] + [q for _, q in some[::-1]])
    return out


whole_ = lambda c: 2 if c == "4" else 4 if c in "BDOPRÔÓ0689" else 12  # how many legs of a letter one outline may hold without touching itself


def blunt(line, cut=0.05):
    """A stroke with its sharp corners cut across, so that an A, M, N, V or W grows no spike."""
    out = [line[0]]
    for a, b, c in zip(line, line[1:], line[2:]):
        u, v_ = [((q[0] - b[0]) / math.dist(q, b), (q[1] - b[1]) / math.dist(q, b)) for q in (a, c)]
        out += [(b[0] + cut * q[0], b[1] + cut * q[1]) for q in (u, v_)] if u[0] * v_[0] + u[1] * v_[1] > 0.5 else [b]
    return out + [line[-1]]


def word(text, cap, at, m, r="0.055", when=None, lv=MID, **k):
    """Raised letters, centred on `at`; `cap` is their height. Sharp corners are cut short, so that no A, M, N or W grows a spike."""
    x, out = -wide_of(text) / 2, []
    for c in text:
        out += [prism(f"({cap}) * {2 * float(r)}", [[f"({cap}) * {x + a:.4f}", f"({cap}) * {b:.4f}"] for a, b in q], list(at), m, lv, when=when, **k) for q in outlines(S[c][1], float(r), whole_(c))]
        x += S[c][0] + 0.3
    return out


WORDS = [("cafe", "CAFE"), ("bakery", "BAKERY"), ("books", "BOOKS"), ("flowers", "FLOWERS"), ("market", "MARKET"), ("fashion", "FASHION")]
WORD = lambda d="cafe": choice("text", "Palavra", "Word", d, *[(a, b.capitalize(), b.capitalize()) for a, b in WORDS])
words = lambda cap, at, m, **k: [word(b, f"min({cap}, room / {wide_of(b) + 0.12:.3f})", at, m, when=f"text == {n}", **k) for n, (a, b) in enumerate(WORDS)]

shop = recipe("shopfront", "Shopfront", M + "shop window of 2.50 to 6.00 m by 2.60 to 3.20 m, base of 15 to 45 cm, sign of 50 to 80 cm, door of 90 cm or more, laminated glass (NBR 7199)", ["w", "h", "d"], [X(4.6, 2.2, 12), Y(3.1, 2.6, 4.5), Z(0.9, 0.4, 2, "Profundidade", "Depth"), length("low", "Altura do embasamento", "Stall riser height", 0.35, 0, 0.9, step=0.05), length("fascia", "Altura do letreiro", "Sign height", 0.55, 0.3, 1.1, step=0.05), choice("door_", "Porta", "Door", "right", ("left", "À esquerda", "Left"), ("middle", "No meio", "Middle"), ("right", "À direita", "Right")), WORD("books"), stuff("frame", "Caixilho e letreiro", "Frame and fascia", "painted_navy", "wood paint metal"), STONE("granite_grey", "Embasamento e piso", "Riser and floor"), stuff("gold", "Letras", "Letters", "brass", "metal paint")],
    [box("w", "h - 0.04", 0.02, [0, 0.02, "-d / 2 + 0.01"], "wall_paint_deep", ALL, hide="back"), box("w", 0.04, "d", [0, 0, 0], "stone", ALL, hide="bottom", joined=True), box("w", 0.06, "d", [0, "h - 0.06", 0], "wall_white", ALL, hide="top"), box(0.05, "h", "d", [f"{sg} * (w / 2 - 0.025)", 0, 0], "frame", ALL, count=2, hide="bottom", grain="y"), box("w", "fs", 0.1, [0, "h - fs", "d / 2 - 0.05"], "frame", ALL, round=0.004), box("w + 0.06", 0.05, 0.18, [0, "i == 0 ? h - 0.05 : h - fs - 0.02", "d / 2 - 0.04"], "frame", ALL, count=2, round=0.012), box("(w - dw) / np", "lw", 0.08, ["xp", 0, "d / 2 - 0.08"], "stone", ALL, let=dict(k="i", xp="-w / 2 + (w - dw) / np * (k + 0.5) + (k >= before ? dw : 0)"), count="lw > 0.03 ? np : 0", joined=True, hide="bottom"),
     box("(w - dw) / np - 0.05", "h - fs - lw - 0.05", 0.012, ["xp", "lw + 0.03", "d / 2 - 0.08"], "glass", ALL, let=dict(k="i", xp="-w / 2 + (w - dw) / np * (k + 0.5) + (k >= before ? dw : 0)"), count="np", hide="left right top bottom"), box(0.06, "h - fs - 0.02", 0.08, ["-w / 2 + (w - dw) / np * i + (i > before ? dw : 0)", 0.02, "d / 2 - 0.08"], "frame", ALL, count="np + 1", round=0.003, grain="y"), box(0.06, "h - fs - 0.02", 0.08, ["xd + dw / 2", 0.02, "d / 2 - 0.08"], "frame", ALL, round=0.003, grain="y"), box("w - 0.1", 0.06, 0.08, [0, "h - fs - 0.06", "d / 2 - 0.08"], "frame", ALL, round=0.003), box("(w - dw) / np", 0.05, 0.09, ["xp", "lw", "d / 2 - 0.08"], "frame", MID, let=dict(k="i", xp="-w / 2 + (w - dw) / np * (k + 0.5) + (k >= before ? dw : 0)"), count="np", round=0.003),
     box("dw - 0.07", "dh", 0.01, ["xd", 0.05, "d / 2 - 0.08"], "glass", ALL, hide="left right top bottom", moves="door"), box("i < 2 ? 0.07 : dw - 0.07", "i < 2 ? dh : 0.1", 0.045, ["xd + (i < 2 ? (i == 0 ? -1 : 1) * (dw / 2 - 0.068) : 0)", "0.05 + (i == 3 ? dh - 0.1 : 0)", "d / 2 - 0.08"], "frame", ALL, count=4, round=0.003, moves="door"), tube(0.012, [[0, 0, 0], [0, 0, 0.05], [0, 0.4, 0.05], [0, 0.4, 0]], ["xd + dw / 2 - 0.075", 0.85, "d / 2 - 0.055"], "gold", NEAR, bend=0.02, moves="door"), box("dw", "h - fs - dh - 0.12", 0.01, ["xd", "dh + 0.08", "d / 2 - 0.08"], "glass", ALL, when="h - fs - dh > 0.2", hide="left right top bottom"), box("dw", 0.05, 0.08, ["xd", "dh + 0.055", "d / 2 - 0.08"], "frame", ALL),
     words("fs * 0.5", [0, "h - fs * 0.74", "d / 2 + 0.012"], "gold"), box("(w - dw) / np - 0.2", "0.12 + 0.16 * (k % 2)", "max(0.15, d - 0.35)", ["xp", "max(lw - 0.05, 0.04)", "-0.05"], "wall_white", MID, let=dict(k="i", xp="-w / 2 + (w - dw) / np * (k + 0.5) + (k >= before ? dw : 0)"), count="np", round=0.004), box("0.14 + 0.1 * rand(i * 3)", "0.16 + 0.26 * rand(i * 3 + 1)", "0.03 + 0.16 * rand(i * 3 + 2)", ["-w / 2 + (w - dw) / np * (k + (i % 4 + 0.7) / 5.4) + (k >= before ? dw : 0)", "max(lw - 0.05, 0.04) + 0.12 + 0.16 * (k % 2)", "0.02 * (i % 3)"], ["cloth_terracotta", "cloth_navy", "cloth_mustard", "cloth_olive", "oak_natural"], NEAR, let=dict(k="floor(i / 4)"), count="text == 2 ? 0 : np * 4", pick="floor(rand(i + 77) * 4.99)", round=0.004, turn=[0, "(rand(i + 31) - 0.5) * 40", 0]),
     box("0.15 + 0.05 * rand(i * 3)", "0.21 + 0.08 * rand(i * 3 + 1)", "0.025 + 0.025 * rand(i * 3 + 2)", ["-w / 2 + (w - dw) / np * (k + (i % 6 + 0.75) / 6.5) + (k >= before ? dw : 0)", "max(lw - 0.05, 0.04) + 0.12 + 0.16 * (k % 2)", "0.06 * (i % 2)"], ["book_teal", "book_navy", "book_rust", "book_ochre", "book_wine", "book_slate"], NEAR, let=dict(k="floor(i / 6)"), count="text == 2 ? np * 6 : 0", pick="floor(rand(i + 77) * 5.99)", faces=dict(top="book_page", right="book_page"), label=dict(material=["label_cream", "label_gold"], at=[0.14, 0.58, 0.86, 0.84]), turn=[0, "(rand(i + 31) - 0.5) * 34", 0]), cyl(0.045, 0.05, ["-w / 2 + w * (i + 0.5) / nl", "h - 0.11", "d / 2 - 0.25"], "lamp_strip", MID, count="nl")],
    dict(fs="fascia", lw="min(low, h - fs - 1.2)", dw="0.98", dh="min(2.1, h - fs - 0.12)", np="max(1, round((w - dw) / 1.5))", before="door_ == 0 ? 0 : door_ == 1 ? floor(np / 2) : np", xd="-w / 2 + (w - dw) / np * before + dw / 2", nl="max(2, round(w / 0.9))", room="w - 0.4"), cut=dict(w="w", h="h"), recess=True, mount=0, over=0.08, clear=dict(front=1.2), moving=[dict(id="door", name=two("Porta", "Door"), kind="hinge", axis=[0, 1, 0], each=1, at=["xd - dw / 2 + 0.035", 0, "d / 2 - 0.1"], open=90, seconds=1)], lights=[dict(at=["-w / 2 + w * (i + 0.5) / nl", "h - 0.15", "d / 2 - 0.25"], lumens=500, kelvin=3000, cone=80, count="min(nl, 6)")], anchors=[anchor("enter", "walk", ["xd", 0, "d / 2 + 0.6"], 180), anchor("look", "stand", [0, 0, "d / 2 + 0.7"], 180)], facts=[fact("panes", "Vidros", "Panes", "np")])

if __name__ == "__main__":
    sys.modules["facade"] = sys.modules["__main__"]
    import facade2

    save(balcony, loggia, gourmet, shop, *facade2.MORE)
