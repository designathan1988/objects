"""build.roofs. Usage: python tools/families/roofs.py"""
import math

from lib import *
from limits import held

M = "Market sizes: "
TILE = "ABNT NBR 15310-1 (ceramic) and NBR 14513 (metal); usual slopes: pan and cover tile with a 25 to 40% slope, slate and shingle with 35% or more, metal from 5% up; eaves of 50 cm to 1.00 m"
W = lambda d=8, lo=2, hi=60: length("w", "Largura (sem o beiral)", "Width (without eaves)", d, lo, hi, "x")
D = lambda d=6, lo=2, hi=60: length("d", "Profundidade (sem o beiral)", "Depth (without eaves)", d, lo, hi, "z")
H = lambda d, lo=0.3, hi=16, pt="Altura do telhado", en="Roof height": length("h", pt, en, d, lo, hi, "y")
EAVE = lambda d=0.6, hi=1.5: length("eave", "Beiral", "Eaves", d, 0, hi, step=0.05)
COVER = lambda d="tiles": choice("cover", "Cobertura", "Covering", d, ("tiles", "Telhas com canal", "Barrel tiles"), ("flat", "Placas ou chapa lisa", "Flat covering"), ("sheet", "Telha ondulada", "Corrugated sheet"))
TILES = lambda d="roof_clay": stuff("tile", "Telha", "Covering material", d, "roofing sheet metal")
WOOD = lambda d="painted_white", pt="Testeira e forro do beiral", en="Fascia and soffit": stuff("wood", pt, en, d, "wood paint")
WALL = lambda d="wall_render", pt="Oitão", en="Gable wall": stuff("body", pt, en, d, "wall masonry stone wood")
GUT = switch("gutter", "Calha e condutor", "Gutter", True)
sx, sz, sg = "(i % 2 == 0 ? -1 : 1)", "(i < 2 ? -1 : 1)", "(i == 0 ? -1 : 1)"
slope_f = lambda e="h / (d / 2 + eave)": fact("slope", "Inclinação", "Slope", f"({e}) * 100", "%")
T = "0.07"  # what lies between the ceiling and the top of the tiles


def slope(outline, at, lean, yaw="0", m="tile", t=T, lv=ALL, **k):
    """A sloping panel: its outline is drawn in its own plane, y uphill. `at` is the middle of its lower edge, `lean` its pitch in degrees."""
    x, y, z = at
    back = f"({t}) / 2"  # the panel hangs under the line of the tiles
    return prism(t, outline, [f"({x}) - sin({yaw}) * {back} * sin({lean})", f"({y}) - {back} * cos({lean})", f"({z}) - cos({yaw}) * {back} * sin({lean})"], m, lv, turn=[f"({lean}) - 90", yaw, 0], fit=True, **k)


SHADE = 0.36  # how much of a barrel roof lies in the shade of its rows


def rows_of_tiles(wide, long, at, lean, yaw="0", when="cover == 0", lv=NEAR, whole=False, hip=None):
    """The barrel tiles that show their round ends along the eaves; uphill they sink into the slope, unless they go all the way (`whole`). `hip`: half the
    width of the slope at its foot and the run of its hips: each row then ends at the hip."""
    x, y, z = at
    n = f"max(3, min(96, round(({wide}) / 0.28)))"
    u = f"(-({wide}) / 2 + ({wide}) * (i + 0.5) / {n})"
    if hip:
        long, whole = f"min({long}, ({hip[0]} - abs({u})) * {long} / {hip[1]})", True
    cy, sy = f"cos({yaw})", f"sin({yaw})"
    p = lambda s, sunk=0: [f"-{sy} * (({s}) * cos({lean}) + {sunk} * sin({lean}))", f"({s}) * sin({lean}) - {sunk} * cos({lean})", f"-{cy} * (({s}) * cos({lean}) + {sunk} * sin({lean}))"]
    rows = tube(0.07, [p(-0.05), p(f"({long}) - 0.01") if whole else p(f"min(0.6, ({long}) * 0.85)", 0.085)], [f"({x}) + {u} * {cy}", f"({y}) + 0.012", f"({z}) - {u} * {sy}"], "tile", lv, count=n, when=when)
    if not whole:
        return rows
    # from afar the rows are flat, but the shade between them stays: a dark strip a row, so that the roof keeps its tone whatever its colour
    few = f"min({n}, 40)"
    u, mid, off = u.replace(n, few), f"({long.replace(n, few)}) / 2", 0.004
    return [rows, box(f"({wide}) / {few} * {SHADE}", 0.002, f"2 * {mid}", [f"({x}) + {u} * {cy} - {sy} * ({mid} * cos({lean}) - {off} * sin({lean}))", f"({y}) + {mid} * sin({lean}) + {off} * cos({lean}) - 0.001", f"({z}) - {u} * {sy} - {cy} * ({mid} * cos({lean}) - {off} * sin({lean}))"], "roof_shade", FROM_MID, count=few, turn=[lean, yaw, 0], when=when, hide="bottom left right front back", grain="z")]


CHANNEL = [[-0.06, 0], [0.06, 0], [0.06, 0.085], [0.05, 0.085], [0.05, 0.01], [-0.05, 0.01], [-0.05, 0.095], [-0.06, 0.095]]


def gutter(wide, at, yaw="0", when="gutter"):
    """A gutter along one side, closed at both ends."""
    x, y, z = at
    return [part("tube", "metal_g", ALL, [x, y, z], points=CHANNEL, path=[[f"-({wide}) / 2", 0, 0], [f"({wide}) / 2", 0, 0]], turn=[0, yaw, 0], when=when),
            box(0.006, 0.084, 0.119, [f"({x}) + {sg} * (({wide}) / 2 + 0.002) * cos({yaw})", f"({y}) + 0.0005", f"({z}) - {sg} * (({wide}) / 2 + 0.002) * sin({yaw})"], "metal_g", MID, count=2, turn=[0, yaw, 0], when=when)]


METAL_G = {**stuff("metal_g", "Calha", "Gutter", "alu_white", "metal paint"), "when": "gutter"}
ridge_caps = lambda wide, at, when=None: [tube(0.085, [[f"-({wide}) / 2", 0, 0], [f"({wide}) / 2", 0, 0]], at, "tile", ALL, when=when), tube(0.095, [[-0.03, 0, 0], [0.03, 0, 0]], [f"-({wide}) / 2 + ({wide}) * (i + 0.5) / min(60, max(1, round(({wide}) / 0.38)))", at[1], at[2]], "tile", NEAR, count=f"min(60, max(1, round(({wide}) / 0.38)))", when="cover == 0")]

# ------------------------------------------------------------------ flat ones
flat = recipe("roof_flat", "Flat roof", "ABNT NBR 9575 (waterproofing) and NBR 6118; usual sizes: fall of 1 to 2% towards the drain, membrane, insulation and mechanical protection of 3 cm, parapet of 20 to 60 cm with flashing", ["w", "h", "d"], [W(6), D(5), H(0.55, 0.25, 1.6, "Altura total", "Total height"), length("t", "Espessura da laje", "Slab thickness", 0.15, 0.08, 0.4), length("edge", "Espessura da platibanda", "Parapet thickness", 0.15, 0.1, 0.4), choice("top", "Acabamento", "Finish", "screed", ("screed", "Proteção de concreto", "Screed"), ("gravel", "Pedrisco", "Gravel"), ("membrane", "Manta branca", "White membrane")), count("drains", "Ralos", "Drains", 2, 1, 6), stuff("body", "Platibanda e laje", "Parapet and slab", "wall_render", "wall stone masonry"), stuff("stone", "Rufo", "Coping", "galvanised", "metal stone paint")],
    [box("w", "tt", "d", [0, 0, 0], "body", ALL, joined=True, hide="top"), *[box("w - 2 * edge", 0.05, "d - 2 * edge", [0, "tt", 0], m, ALL, when=f"top == {k}", hide="left right front back bottom", joined=True) for k, m in enumerate(("concrete_fair", "gravel", "alu_white"))], box("w", "h - tt - 0.03", "edge", [0, "tt", f"{sg} * (d - edge) / 2"], "body", ALL, count=2, joined=True, hide="bottom"), box("edge", "h - tt - 0.03", "d - 2 * edge", [f"{sg} * (w - edge) / 2", "tt", 0], "body", ALL, count=2, joined=True, hide="bottom front back"),
     box("w + 0.04", 0.03, "edge + 0.04", [0, "h - 0.03", f"{sg} * (d - edge) / 2"], "stone", ALL, count=2, round=0.003), box("edge + 0.04", 0.03, "d - 2 * edge", [f"{sg} * (w - edge) / 2", "h - 0.03", 0], "stone", ALL, count=2, round=0.003, hide="front back"), box("w - 2 * edge", 0.002, 0.012, [0, "tt + 0.0495", "-d / 2 + edge + (d - 2 * edge) * (i + 1) / nz"], "shadow_gap", NEAR, count="top == 0 ? nz - 1 : 0", hide="bottom"), box(0.012, 0.002, "d - 2 * edge", ["-w / 2 + edge + (w - 2 * edge) * (i + 1) / nx", "tt + 0.0495", 0], "shadow_gap", NEAR, count="top == 0 ? nx - 1 : 0", hide="bottom"),
     lathe([[0.01, 0], [0.09, 0], [0.09, 0.012], [0.06, 0.05], [0.01, 0.06]], ["-w / 2 + edge + 0.25 + (w - 2 * edge - 0.5) * (drains == 1 ? 0.5 : i / max(1, drains - 1))", "tt + 0.045", "d / 2 - edge - 0.25"], "steel", MID, count="drains")],
    dict(tt="min(t, h - 0.12)", nx="max(1, round(w / 2))", nz="max(1, round(d / 2))"), over=0.021, anchors=[anchor("top", "surface", [0, "tt + 0.05", 0])], facts=[fact("area", "Área", "Area", "w * d", "m2")])

terrace = recipe("roof_terrace", "Roof terrace", "ABNT NBR 14718: guardrail of 1.10 m; floor on pedestals with a fall of 1 to 2%, decking of 10 to 14 cm with 5 mm joints", ["w", "h", "d"], [W(6), D(5), H(1.4, 1.35, 2.2, "Altura total", "Total height"), choice("floor_k", "Piso", "Floor", "deck", ("deck", "Deck", "Decking"), ("slabs", "Placas", "Slabs"), ("grass", "Grama", "Lawn")), choice("guard", "Guarda-corpo", "Guard", "wall", ("wall", "Mureta", "Parapet"), ("glass", "Vidro", "Glass"), ("bars", "Barras", "Bars")), switch("planters", "Floreiras nos cantos", "Corner planters", True), stuff("wood", "Deck", "Decking", "teak", "wood", "floor_k == 0"), stuff("stone", "Placas e topo", "Slabs and coping", "floor_porcelain_light", "stone paving tile"), stuff("body", "Laje e mureta", "Slab and parapet", "wall_render", "wall stone masonry"), stuff("metal", "Metal", "Metal", "graphite", "metal paint", "guard > 0")],
    [box("w", 0.2, "d", [0, 0, 0], "body", ALL, joined=True), box("w - 0.3", 0.03, "(d - 0.3) / nb - 0.006", [0, 0.22, "-d / 2 + 0.15 + (d - 0.3) * (i + 0.5) / nb"], "wood", MID, count="floor_k == 0 ? nb : 0", grain="x", hide="bottom"), box("w - 0.3", 0.045, "d - 0.3", [0, 0.2, 0], "wood", FAR, when="floor_k == 0", hide="bottom"), box("(w - 0.3) / nx - 0.006", 0.05, "(d - 0.3) / nz - 0.006", ["-w / 2 + 0.15 + (w - 0.3) * (i % nx + 0.5) / nx", 0.2, "-d / 2 + 0.15 + (d - 0.3) * (floor(i / nx) + 0.5) / nz"], "stone", MID, count="floor_k == 1 ? nx * nz : 0", hide="bottom"), box("w - 0.3", 0.045, "d - 0.3", [0, 0.2, 0], "stone", FAR, when="floor_k == 1", hide="bottom"), box("w - 0.3", 0.06, "d - 0.3", [0, 0.2, 0], "grass", ALL, when="floor_k == 2", hide="bottom", joined=True),
     card_("tuft", "leaf_hedge", 0.12, "0.05 + 0.05 * rand(i + 5)", "floor_k == 2 ? min(250, floor(w * d * 14)) : 0", {}, ["(rand(i * 3) - 0.5) * (w - 0.4)", 0.255, "(rand(i * 3 + 1) - 0.5) * (d - 0.4)"], [0, "rand(i * 3 + 2) * 180", 0]),
     box("w", "gh", 0.15, [0, 0.2, f"{sg} * (d / 2 - 0.075)"], "body", ALL, count=2, hide="bottom", joined=True), box(0.15, "gh", "d - 0.3", [f"{sg} * (w / 2 - 0.075)", 0.2, 0], "body", ALL, count=2, hide="bottom front back", joined=True), box("w + 0.04", 0.03, 0.19, [0, "0.2 + gh", f"{sg} * (d / 2 - 0.075)"], "stone", ALL, count=2, round=0.004), box(0.19, 0.03, "d - 0.3", [f"{sg} * (w / 2 - 0.075)", "0.2 + gh", 0], "stone", ALL, count=2, round=0.004, hide="front back"),
     box("w - 0.12", "h - yg - 0.04", 0.016, [0, "yg", f"{sg} * (d / 2 - 0.075)"], "glass", ALL, count="guard == 1 ? 2 : 0", hide="bottom"), box(0.016, "h - yg - 0.04", "d - 0.16", [f"{sg} * (w / 2 - 0.075)", "yg", 0], "glass", ALL, count="guard == 1 ? 2 : 0", hide="bottom"), box("w - 0.1", 0.03, 0.045, [0, "h - 0.03", f"{sg} * (d / 2 - 0.075)"], "metal", ALL, count="guard > 0 ? 2 : 0", round=0.003), box(0.045, 0.03, "d - 0.19", [f"{sg} * (w / 2 - 0.075)", "h - 0.03", 0], "metal", ALL, count="guard > 0 ? 2 : 0", round=0.003, hide="front back"),
     cyl(0.0065, "h - yg - 0.03", ["-w / 2 + 0.075 + (w - 0.15) * floor(i / 2) / na", "yg", f"{sx} * (d / 2 - 0.075)"], "metal", NEAR, count="guard == 2 ? (na + 1) * 2 : 0", hide="top bottom"), cyl(0.0065, "h - yg - 0.03", [f"{sx} * (w / 2 - 0.075)", "yg", "-d / 2 + 0.075 + (d - 0.15) * (floor(i / 2) + 0.5) / nc"], "metal", NEAR, count="guard == 2 ? nc * 2 : 0", hide="top bottom"),
     box(0.7, 0.45, 0.4, [f"{sx} * (w / 2 - 0.55)", 0.25, "-d / 2 + 0.4"], "body", ALL, count="planters ? 2 : 0", round=0.012), box(0.62, 0.02, 0.32, [f"{sx} * (w / 2 - 0.55)", 0.67, "-d / 2 + 0.4"], "soil", MID, count="planters ? 2 : 0", hide="bottom"), card_("clump", "leaf_deep", "0.42 + 0.2 * rand(i)", "0.4 + 0.25 * rand(i + 3)", "planters ? 16 : 0", {}, [f"{sx} * (w / 2 - 0.55) + (rand(i + 11) - 0.5) * 0.4", 0.66, "-d / 2 + 0.4 + (rand(i + 17) - 0.5) * 0.16"], [0, "rand(i + 23) * 180", 0], ALL)],
    dict(gh="guard == 0 ? h - 0.23 : 0.12", yg="0.35", nb="max(4, min(110, round((d - 0.3) / 0.13)))", nx="max(1, round((w - 0.3) / max(0.6, sqrt(w * d / 220))))", nz="max(1, round((d - 0.3) / max(0.6, sqrt(w * d / 220))))", na="min(76, ceil((w - 0.15) / 0.115))", nc="min(76, ceil((d - 0.15) / 0.115))"), over=0.021, anchors=[anchor("top", "surface", [0, 0.25, 0])], facts=[fact("area", "Área útil", "Usable area", "(w - 0.3) * (d - 0.3)", "m2")])

# ------------------------------------------------------------------ slopes
G = dict(ww="w + 2 * eave", dd="d + 2 * eave", pit="atan2(h - 0.09, dd / 2)", sl="sqrt((h - 0.09) * (h - 0.09) + dd * dd / 4)")
pan = lambda wide, long: [[f"-({wide}) / 2", 0], [f"({wide}) / 2", 0], [f"({wide}) / 2", long], [f"-({wide}) / 2", long]]
Y0 = "0.07"
rafters = lambda n, x, side, lean="pit": box(0.05, 0.09, "min(eave + 0.12, 1.4)", [x, f"{Y0} - 0.045 + min(eave + 0.12, 1.4) / 2 * sin({lean}) - 0.12 * cos({lean})", f"{side} * (dd / 2 - 0.05 - min(eave + 0.12, 1.4) / 2 * cos({lean}) - 0.12 * sin({lean}))"], "wood", MID, count=n, turn=[f"{side} * ({lean})", 0, 0], grain="z", when="eave > 0.15")

gable = recipe("roof_gable", "Gable roof", TILE, ["ww", "h", "dd"], [W(), D(), H(1.7), EAVE(), COVER(), GUT, TILES(), WOOD(), WALL(), METAL_G],
    [slope(pan("ww", "sl"), [0, Y0, "dd / 2"], "pit"), slope(pan("ww", "sl"), [0, Y0, "-dd / 2"], "pit", "180"), rows_of_tiles("ww", "sl", [0, Y0, "dd / 2"], "pit", whole=True), rows_of_tiles("ww", "sl", [0, Y0, "-dd / 2"], "pit", "180", whole=True), ridge_caps("ww", [0, "h - (cover == 0 ? 0.01 : 0.095)", 0]),
     prism(0.16, [["-d / 2", 0], ["d / 2", 0], ["d / 2", "eave * tan(pit)"], [0, "h - 0.1 - 0.075 / cos(pit)"], ["-d / 2", "eave * tan(pit)"]], [f"{sg} * (w / 2 - 0.08)", 0, 0], "body", ALL, count=2, turn=[0, 90, 0], joined=True), *[box(0.03, 0.17, "sl", [f"{sg} * (ww / 2 - 0.013)", "0.07 + (h - 0.09) / 2 - 0.13", f"{s} * dd / 4"], "wood", ALL, count=2, turn=[f"{s} * pit", 0, 0], round=0.003, grain="z") for s in ("1", "-1")], box("ww", 0.15, 0.025, [0, "-0.09", f"{sg} * (dd / 2 - 0.035)"], "wood", ALL, count=2, round=0.003), rafters("nr * 2", f"-ww / 2 + 0.1 + (ww - 0.2) * floor(i / 2) / (nr - 1)", sx),
     gutter("ww", [0, -0.03, "dd / 2 + 0.045"]), gutter("ww", [0, -0.03, "-dd / 2 - 0.045"], "180")],
    dict(**G, nr="max(2, min(60, round(ww / 0.6)))"), below=0.1, over=0.16, facts=[slope_f(), fact("area", "Área de telha", "Covering area", "2 * ww * sl", "m2")])

HIP = dict(ww="w + 2 * eave", dd="d + 2 * eave", mm="min(ww, dd) / 2", rx="max(0.004, ww / 2 - mm)", rz="max(0.004, dd / 2 - mm)", hh="h - 0.09", pit="atan2(hh, mm)", sl="sqrt(hh * hh + mm * mm)")
trap = lambda b, t, l: [[f"-({b}) / 2", 0], [f"({b}) / 2", 0], [t, l], [f"-({t})", l]]
hip = recipe("roof_hip", "Hip roof", TILE, ["ww", "h", "dd"], [W(), D(), H(1.6), EAVE(), COVER(), GUT, TILES(), WOOD(), METAL_G],
    [slope(trap("ww", "rx", "sl"), [0, Y0, "dd / 2"], "pit"), slope(trap("ww", "rx", "sl"), [0, Y0, "-dd / 2"], "pit", "180"), slope(trap("dd", "rz", "sl"), ["ww / 2", Y0, 0], "pit", "90"), slope(trap("dd", "rz", "sl"), ["-ww / 2", Y0, 0], "pit", "-90"), rows_of_tiles("ww - 0.3", "sl", [0, Y0, "dd / 2"], "pit", hip=("ww / 2", "mm")), rows_of_tiles("ww - 0.3", "sl", [0, Y0, "-dd / 2"], "pit", "180", hip=("ww / 2", "mm")), rows_of_tiles("dd - 0.3", "sl", ["ww / 2", Y0, 0], "pit", "90", hip=("dd / 2", "mm")), rows_of_tiles("dd - 0.3", "sl", ["-ww / 2", Y0, 0], "pit", "-90", hip=("dd / 2", "mm")),
     tube(0.08, [[f"{sx} * ww / 2", "cover == 0 ? 0.1 : 0.06", f"{sz} * dd / 2"], [f"{sx} * rx", "h + (cover == 0 ? 0.01 : -0.08)", f"{sz} * rz"]], [0, 0, 0], "tile", ALL, count=4), tube(0.085, [["-rx", 0, "-rz"], ["rx", 0, "rz"]], [0, "h + (cover == 0 ? 0.01 : -0.085)", 0], "tile", ALL, when="max(rx, rz) > 0.05"), box("ww", 0.15, 0.025, [0, -0.09, f"{sg} * (dd / 2 - 0.035)"], "wood", ALL, count=2, round=0.003), box(0.025, 0.15, "dd - 0.12", [f"{sg} * (ww / 2 - 0.035)", -0.09, 0], "wood", ALL, count=2, round=0.003, hide="front back"), box("ww - 0.1", 0.012, "dd - 0.1", [0, -0.03, 0], "wood", ALL, when="eave > 0.05", hide="top"),
     part("tube", "metal_g", ALL, [0, -0.03, 0], points=CHANNEL, path=[[f"{a} * (ww / 2 + 0.045)", 0, f"{b} * (dd / 2 + 0.045)"] for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1), (-1, 1))], when="gutter")],
    HIP, below=0.1, over=0.16, facts=[slope_f("hh / mm"), fact("area", "Área de telha", "Covering area", "ww * dd / cos(pit)", "m2")])

shed = recipe("roof_shed", "Shed roof", TILE + "; single pitch", ["ww", "h", "dd"], [W(6), D(4.5), H(0.9, 0.2, 5), EAVE(0.5), COVER("sheet"), GUT, TILES("sheet_galvanised"), WOOD("graphite"), WALL(pt="Paredes altas", en="Upper walls"), METAL_G],
    [slope(pan("ww", "sl"), [0, Y0, "dd / 2"], "pit"), rows_of_tiles("ww", "sl", [0, Y0, "dd / 2"], "pit", whole=True), prism(0.16, [["-d / 2", 0], ["d / 2", 0], ["d / 2", "(d + eave) * tan(pit) - 0.02"], ["-d / 2", "max(0.005, eave * tan(pit) - 0.02)"]], [f"{sg} * (w / 2 - 0.08)", 0, 0], "body", ALL, count=2, turn=[0, 90, 0], joined=True), box("w - 0.32", "(d + eave) * tan(pit) - 0.03", 0.16, [0, 0, "-d / 2 + 0.08"], "body", ALL, hide="left right", joined=True),
     box(0.03, 0.17, "sl", [f"{sg} * (ww / 2 - 0.013)", "0.07 + hh / 2 - 0.13", 0], "wood", ALL, count=2, turn=["pit", 0, 0], round=0.003, grain="z"), box("ww", 0.15, 0.025, [0, "i == 0 ? -0.09 : h - 0.17", "i == 0 ? dd / 2 - 0.035 : -dd / 2 + 0.02"], "wood", ALL, count=2, round=0.003), box(0.05, 0.09, "sl - 0.1", ["-ww / 2 + 0.1 + (ww - 0.2) * i / (nr - 1)", "0.07 + hh / 2 - 0.12", 0], "wood", MID, count="nr", turn=["pit", 0, 0], grain="z", hide="top"), gutter("ww", [0, -0.03, "dd / 2 + 0.045"])],
    dict(ww="w + 2 * eave", dd="d + 2 * eave", hh="h - 0.09", pit="atan2(hh, dd)", sl="sqrt(hh * hh + dd * dd)", nr="max(2, min(40, round(ww / 0.8)))"), below=0.1, over=0.16, facts=[slope_f("hh / dd"), fact("area", "Área de telha", "Covering area", "ww * sl", "m2")])

saw = recipe("roof_sawtooth", "Sawtooth roof", M + "warehouse sawtooth roof: teeth every 4 to 8 m, glass face to the south in the southern hemisphere, slope of 15 to 30 degrees", ["w", "h", "d"], [W(9, 3, 40), D(6), H(1.6, 0.6, 4), length("tooth", "Largura do dente", "Tooth width", 3, 1.5, 8, step=0.1), angle("lean_g", "Inclinação do vidro", "Glass lean", 10, 0, 30), TILES("sheet_galvanised"), stuff("metal", "Caixilhos e rufos", "Glazing bars", "graphite", "metal paint"), WALL(pt="Fechamento dos lados", en="Side walls"), switch("opens", "Vidros que abrem", "Opening lights", True)],
    [prism("d + 0.1", [["-pw / 2 + gx", "h - 0.03"], ["-pw / 2 + gx", "h - 0.11"], ["pw / 2", 0], ["pw / 2", 0.08]], ["-w / 2 + pw * (i + 0.5)", 0, 0], "tile", ALL, count="nt", grain="x"), prism(0.12, [["-pw / 2", 0], ["pw / 2", 0], ["-pw / 2 + gx", "h - 0.1"]], ["-w / 2 + pw * (floor(i / 2) + 0.5)", 0, f"{sx} * (d / 2 - 0.06)"], "body", ALL, count="nt * 2", joined=True), box(0.07, 0.12, "d", ["-w / 2 + pw * i + 0.035", 0, 0], "metal", ALL, count="nt", round=0.003), box(0.07, 0.09, "d + 0.1", ["-w / 2 + pw * i + gx + 0.01", "h - 0.12", 0], "metal", ALL, count="nt", round=0.003),
     sheet(0.01, [["-w / 2 + pw * i + 0.02 + 0.02 * gx", 0.12, "-d / 2 + 0.12"], ["-w / 2 + pw * i + 0.02 + 0.02 * gx", 0.12, "d / 2 - 0.12"], ["-w / 2 + pw * i + gx", "h - 0.12", "d / 2 - 0.12"], ["-w / 2 + pw * i + gx", "h - 0.12", "-d / 2 + 0.12"]], [0, 0, 0], "glass", ALL, count="nt", when="!opens"), box(0.012, "gl", "gp - 0.05", ["-w / 2 + pw * floor(i / ng) + 0.03 + gx / 2", "0.12 + (h - 0.24) / 2 - gl / 2", "-d / 2 + 0.12 + gp * (i % ng + 0.5)"], "glass", ALL, count="opens ? nt * ng : 0", turn=[0, 0, "-lean_"], hide="top bottom front back", moves="lights"), box(0.05, "gl", 0.04, ["-w / 2 + pw * floor(i / (ng + 1)) + 0.03 + gx / 2", "0.12 + (h - 0.24) / 2 - gl / 2", "-d / 2 + 0.12 + gp * (i % (ng + 1))"], "metal", MID, count="nt * (ng + 1)", turn=[0, 0, "-lean_"], grain="y"), box(0.02, 0.04, "gp - 0.05", ["-w / 2 + pw * floor(i / 2 / ng) + 0.03 + gx / 2 + (i % 2 == 0 ? -1 : 1) * (gl / 2 - 0.02) * sin(lean_)", "0.12 + (h - 0.24) / 2 + (i % 2 == 0 ? -1 : 1) * (gl / 2 - 0.02) * cos(lean_) - 0.02", "-d / 2 + 0.12 + gp * (floor(i / 2) % ng + 0.5)"], "metal", MID, count="opens ? nt * ng * 2 : 0", turn=[0, 0, "-lean_"], moves="lights")],
    dict(nt="max(1, min(10, round(w / tooth)))", pw="w / nt", gx="min(pw * 0.3, (h - 0.12) * tan(lean_g))", lean_="atan2(gx, h - 0.12)", ng="max(1, min(10, round((d - 0.24) / 1.2)))", gp="(d - 0.24) / ng", gl="(h - 0.26) / cos(lean_)"), over=0.06, loose=True, moving=[dict(id="lights", name=two("Vidros", "Lights"), kind="hinge", axis=[0, 0, 1], each="opens ? nt * ng : 0", at=["-w / 2 + pw * floor(i / ng) + gx + 0.02", "h - 0.13", 0], open=-28, seconds=1.5)], facts=[fact("teeth", "Dentes", "Teeth", "nt"), slope_f("(h - 0.1) / (pw - gx)")])

butter = recipe("roof_butterfly", "Butterfly roof", TILE + "; central gutter of 30 cm or more with two downpipes", ["ww", "h", "dd"], [W(8), D(6), H(1.1, 0.3, 4), EAVE(0.6), ratio("valley", "Posição da calha", "Valley position", 0.5, 0.25, 0.75), TILES("sheet_white"), WOOD("graphite"), WALL(pt="Paredes altas", en="Upper walls")],
    [slope(pan("dd", "sa"), ["vx - 0.14", Y0, 0], "pa", "90"), slope(pan("dd", "sb"), ["vx + 0.14", Y0, 0], "pb", "-90"), box(0.3, 0.02, "dd - 0.02", ["vx", 0, 0], "galvanised", ALL), box(0.015, 0.09, "dd - 0.02", [f"vx + {sg} * 0.145", 0, 0], "galvanised", ALL, count=2), cyl(0.05, 0.12, ["vx", -0.1, f"{sg} * (dd / 2 - 0.1)"], "galvanised", MID, count=2),
     *[box("sl_", 0.17, 0.03, [f"vx {'-' if s < 0 else '+'} (0.14 + rn / 2)", "0.07 + hh / 2 - 0.13", f"{sg} * (dd / 2 - 0.015)"], "wood", ALL, let=dict(rn="vx - 0.14 + ww / 2" if s < 0 else "ww / 2 - vx - 0.14", sl_="sa" if s < 0 else "sb"), count=2, turn=[0, 0, "-pa" if s < 0 else "pb"], round=0.003, grain="x") for s in (-1, 1)], box(0.025, 0.17, "dd", [f"{sg} * (ww / 2 - 0.015)", "h - 0.18", 0], "wood", ALL, count=2, round=0.003), prism(0.16, [["-w / 2", 0], ["w / 2", 0], ["w / 2", "max(0.01, (w / 2 - vx - 0.14) * tan(pb))"], ["vx", 0.004], ["-w / 2", "max(0.01, (vx - 0.14 + w / 2) * tan(pa))"]], [0, 0, f"{sg} * (d / 2 - 0.08)"], "body", ALL, count=2, joined=True)],
    dict(ww="w + 2 * eave", dd="d + 2 * eave", hh="h - 0.09", vx="(valley - 0.5) * w", pa="atan2(hh, vx - 0.14 + ww / 2)", pb="atan2(hh, ww / 2 - vx - 0.14)", sa="hh / sin(pa)", sb="hh / sin(pb)"), below=0.1, over=0.09, facts=[slope_f("tan(pa)")])

# the steepest that is built: 65 degrees on two and four slopes, 45 on one
held(gable, "h", "min(h, (d + 2 * eave) * 1.07)")
held(hip, "h", "min(h, (min(w, d) + 2 * eave) * 1.07)")
held(shed, "h", "min(h, d + 2 * eave)")
held(butter, "h", "min(h, (w + 2 * eave) * 0.3)")

if __name__ == "__main__":
    sys.modules["roofs"] = sys.modules["__main__"]
    import roofs2

    save(flat, terrace, gable, hip, shed, saw, butter, *roofs2.MORE)
