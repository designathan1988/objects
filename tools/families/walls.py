"""build.walls. Usage: python tools/families/walls.py"""
import math

from lib import *

H = lambda d=2.7, lo=0.5, hi=6: length("h", "Altura", "Height", d, lo, hi, "y")
T = lambda d=0.15, lo=0.08, hi=0.5: length("t", "Espessura", "Thickness", d, lo, hi)
FACE = "wall masonry stone tile wood"
FRONT = lambda d="wall_paint", when=None: stuff("front", "Acabamento da frente", "Front finish", d, FACE, when)
BACK = lambda d="wall_white", when=None: stuff("back", "Acabamento do outro lado", "Back finish", d, FACE, when)
MARKET = "Medidas de mercado: "


def halves(t, y, h, top=0.01, x="len"):
    """A wall in two halves, each with its own finish, its long upper edges eased as plaster is."""
    a, b = f"({t}) / 2", f"-({t}) / 2"
    return [profile([[0, y], [a, y], [a, f"({y}) + ({h})", top], [0, f"({y}) + ({h})"]], x, [0, 0, 0], "front", ALL, joined=True),
            profile([[b, y], [0, y], [0, f"({y}) + ({h})"], [b, f"({y}) + ({h})", top]], x, [0, 0, 0], "back", ALL, joined=True)]


def turn_corner(t, y, h):
    return corner(f"({t}) / 2", f"({t}) / 2", y, h, "front", "back")


def cap(t, y, material, over=0.025, thick=0.03, levels=ALL, when=None):
    """A coping with its drip."""
    e = f"({t}) / 2 + {over}"
    return [profile([[f"-({e})", 0], [e, 0], [e, thick, 0.006], [f"-({e})", thick, 0.006]], "len", [0, y, 0], material, levels, joined=True, when=when)], corner(e, e, y, thick, material, levels=levels) if not when else [
        {**p, "when": f"({p['when']}) && ({when})"} for p in corner(e, e, y, thick, material, levels=levels)]


def foot(t, h, material, thick=0.014, when="base > 0"):
    """Skirting on both faces."""
    out = [box("len", h, thick, [0, 0, f"(i == 0 ? 1 : -1) * (({t}) / 2 + {thick / 2})"], material, MID, count=2, when=when, hide="left right", grain="x")]
    e = f"({t}) / 2 + {thick}"
    return out, [{**p, "when": f"({p['when']}) && ({when})"} for p in corner(e, e, 0, h, material, levels=MID)]


# ------------------------------------------------------------------ the plain walls
JOINT = length("joint", "Junta a cada (0 = sem junta)", "Joint every (0 = none)", 0, 0, 3, step=0.05)
JOINTS = lambda t, h: box(0.012, h, 0.0012, ["-len / 2 + len / joints_n * (floor(i / 2) + 1)", 0, f"(i % 2 == 0 ? 1 : -1) * (({t}) / 2 + 0.0002)"], "shadow_gap", NEAR, count="joint > 0 ? min(200, (joints_n - 1) * 2) : 0")
base, base_c = foot("t", "base", "trim")
top, top_c = cap("t", "h", "coping", when="cap")
solid = recipe("wall_solid", "Straight wall", "Medidas de mercado: parede interna de 10 a 15 cm e externa de 15 a 25 cm acabadas, pé-direito de 2,50 a 2,80 m, junta de movimentação a cada 6 m no máximo (aqui, juntas aparentes de até 3 m)",
    ["len", "h + (cap ? 0.03 : 0)", "t + (cap ? 0.05 : base > 0 ? 0.028 : 0)"],
    [H(), T(), length("base", "Altura do rodapé (0 = sem)", "Skirting height (0 = none)", 0.08, 0, 0.3), switch("cap", "Pingadeira no topo", "Coping", False), JOINT, FRONT(), BACK(), stuff("trim", "Rodapé", "Skirting", "painted_white", "wood stone paint", "base > 0"), stuff("coping", "Pingadeira", "Coping", "granite_grey", "stone clay", "cap")],
    [halves("t", 0, "h"), JOINTS("t", "h"), base, top], dict(joints_n="max(1, round(len / max(joint, 0.1)))"),
    corner=[turn_corner("t", 0, "h"), base_c, top_c], facts=[fact("area", "Área de cada face", "Area of each face", "len * h", "m2")])

R_ = dict(b="max(0.02, abs(bulge) * len / 2)", c_="len / 2", rad="(c_ * c_ + b * b) / (2 * b)", fi="2 * atan2(b, c_)", s="bulge >= 0 ? 1 : -1", ro="rad + t / 2", ri="rad - t / 2")


def arc(r_out, r_in, y, h, material, side, levels=ALL):
    """A curved slab between two radii about the same centre. `side`: 1 bulges to the front, -1 to the back."""
    z = f"(rad - b)"  # the centre stands behind the chord
    p = lambda r, sx: [f"{sx} * ({r}) * sin(fi)", f"-({r}) * cos(fi) + {z}"]
    sag = lambda r: f"({r}) * (1 - cos(fi))"
    a, b, c, d = p(r_out, "-1"), p(r_out, "1"), p(r_in, "1"), p(r_in, "-1")
    if side > 0:  # seen from above with -z up: the front is down
        pts = [[*a, 0, sag(r_out)], b, [*c, 0, f"-{sag(r_in)}"], d]
    else:
        flip = lambda q: [q[0], f"-({q[1]})"]
        pts = [[*flip(b), 0, sag(r_out)], flip(a), [*flip(d), 0, f"-{sag(r_in)}"], flip(c)]
    return upright(pts, h, [0, y, 0], material, levels, when="s > 0" if side > 0 else "s < 0")


curved = recipe("wall_curved", "Curved wall", "Medidas de mercado: raio mínimo de 60 cm para bloco cortado e de 1,20 m para placa de gesso curvada a seco; espessura de 10 a 25 cm",
    ["len", "h", "2 * b + 2 * t"],
    [H(), T(), {**ratio("bulge", "Curva (negativa vira para o outro lado)", "Curve (negative bends the other way)", 0.35, -1, 1)}, length("base", "Altura do rodapé (0 = sem)", "Skirting height (0 = none)", 0.08, 0, 0.3), FRONT("wall_clay"), BACK(), stuff("trim", "Rodapé", "Skirting", "painted_white", "wood stone paint", "base > 0")],
    [[arc("ro", "rad", 0, "h", "front", 1), arc("rad", "ri", 0, "h", "back", 1), arc("ro", "rad", 0, "h", "back", -1), arc("rad", "ri", 0, "h", "front", -1)],
     [{**arc("ro + 0.014", "ro", 0, "base", "trim", k, MID), "when": f"s {'>' if k > 0 else '<'} 0 && base > 0"} for k in (1, -1)] + [{**arc("ri", "ri - 0.014", 0, "base", "trim", k, MID), "when": f"s {'>' if k > 0 else '<'} 0 && base > 0"} for k in (1, -1)]],
    R_, loose=True, over="0.02 + (t / 2 + 0.014) * sin(fi)", corner=turn_corner("t", 0, "h"), facts=[fact("rad", "Raio", "Radius", "rad", "m"), fact("arc", "Comprimento da curva", "Length of the curve", "rad * 2 * fi * pi / 180", "m")])

base, base_c = foot("t", "base", "trim")
top, top_c = cap("t", "h - 0.03", "coping", over=0.02)
half = recipe("half_wall", "Half wall", "Medidas de mercado: 90 cm a 1,20 m de altura, tampo 2 a 4 cm mais largo que a parede; como guarda-corpo, a NBR 14718 pede 1,10 m",
    ["len", "h", "t + 0.04"], [H(1.05, 0.4, 1.6), T(0.12), length("base", "Altura do rodapé (0 = sem)", "Skirting height (0 = none)", 0.08, 0, 0.3), FRONT("wall_paint"), BACK("wall_paint"), stuff("coping", "Tampo", "Top", "oak_natural", "wood stone"), stuff("trim", "Rodapé", "Skirting", "painted_white", "wood stone paint", "base > 0")],
    [halves("t", 0, "h - 0.03", 0), base, top], corner=[turn_corner("t", 0, "h - 0.03"), base_c, top_c], anchors=[anchor("top", "surface", [0, "h", 0])])

# ------------------------------------------------------------------ partitions
def rails(t, h, m="metal", deep=None, tall=0.04, top=True):
    d = deep or f"{t}"
    out = [box("len", tall, d, [0, f"i == 0 ? 0 : ({h}) - {tall}", 0], m, ALL, count=2 if top else 1, hide="left right", grain="x")]
    return out, corner(f"({d}) / 2", f"({d}) / 2", 0, tall, m) + (corner(f"({d}) / 2", f"({d}) / 2", f"({h}) - {tall}", tall, m) if top else [])


POSTS = dict(spans="max(1, round(len / bay))", span="len / spans")
METAL = lambda d="alu_natural", pt="Perfis", en="Profiles": stuff("metal", pt, en, d, "metal paint wood")
drywall = recipe("partition_drywall", "Drywall partition", "ABNT NBR 15758: montantes a cada 40 ou 60 cm, chapa de 12,5 mm; paredes prontas de 7,3 a 12 cm",
    ["len", "h", "t + (base > 0 ? 0.02 : 0)"],
    [H(), T(0.095, 0.073, 0.16), choice("look", "Etapa", "Stage", "done", ("done", "Pronta", "Finished"), ("open", "Um lado sem chapa", "One side open")), choice("pitch", "Montantes a cada", "Studs every", "sixty", ("sixty", "60 cm", "60 cm"), ("forty", "40 cm", "40 cm")), length("base", "Altura do rodapé (0 = sem)", "Skirting height (0 = none)", 0.07, 0, 0.3), switch("joint", "Juntas das chapas à vista", "Visible board joints", True), FRONT("wall_white", "look == 0"), BACK("wall_white"), stuff("trim", "Rodapé", "Skirting", "painted_white", "wood stone paint", "base > 0")],
    [box("len", "h", 0.0125, [0, 0, "t / 2 - 0.00625"], "front", ALL, when="look == 0", hide="left right", joined=True), box("len", "h", 0.0125, [0, 0, "-t / 2 + 0.00625"], "back", ALL, joined=True, hide="left right"),
     box("len", 0.03, "t - 0.025", [0, "i == 0 ? 0 : h - 0.03", 0], "galvanised", MID, count=2, hide="left right", grain="x"),
     box(0.035, "h - 0.004", "t - 0.027", ["-len / 2 + 0.02 + (len - 0.04) * i / studs", 0.002, 0], "galvanised", MID, count="look == 1 ? studs + 1 : 2", when="look == 1", grain="y"),
     puff("(len - 0.04) / studs - 0.04", "h - 0.08", "t - 0.05", ["-len / 2 + 0.02 + (len - 0.04) * (i + 0.5) / studs", 0.04, -0.004], "cloth_sand", MID, count="look == 1 ? studs : 0", round=0.012, crown=0.008),
     box(0.003, "h - 0.01", 0.0008, ["-len / 2 + 1.2 * (i + 1)", 0.005, "t / 2 + 0.0002"], "shadow_gap", NEAR, count="joint && look == 0 ? max(0, ceil(len / 1.2) - 1) : 0"),
     box(0.003, "h - 0.01", 0.0008, ["-len / 2 + 0.6 + 1.2 * i", 0.005, "-t / 2 - 0.0002"], "shadow_gap", NEAR, count="joint ? max(0, ceil((len - 0.6) / 1.2)) : 0"),
     [{**p, "when": p["when"] + " && (i == 1 || look == 0)"} for p in foot("t", "base", "trim", 0.01)[0]]],
    dict(studs="max(1, ceil((len - 0.04) / (pitch == 0 ? 0.6 : 0.4)))"), corner=[turn_corner("t", 0, "h"), foot("t", "base", "trim", 0.01)[1]],
    facts=[fact("studs", "Montantes", "Studs", "studs + 1"), fact("boards", "Chapas por face", "Boards on each face", "ceil(len / 1.2)")])

r, rc = rails("t", "h")
glazed = recipe("partition_glass", "Glass partition", "ABNT NBR 7199: vidro de segurança laminado ou temperado de 10 a 12 mm em divisória até o piso; faixa de sinalização entre 0,90 e 1,00 m (NBR 9050)",
    ["len", "h", "t"],
    [H(2.7, 1.8, 4), length("t", "Largura do perfil", "Profile width", 0.05, 0.03, 0.12), length("bay", "Largura do painel", "Panel width", 1.0, 0.5, 1.8, step=0.05), count("rows", "Travessas", "Cross bars", 0, 0, 5), choice("joint", "Junta entre vidros", "Joint between panes", "clear", ("clear", "Só silicone", "Silicone only"), ("post", "Com montante", "With mullion")), choice("film", "Faixa de sinalização", "Safety band", "band", ("none", "Sem faixa", "None"), ("band", "Uma faixa", "One band"), ("frost", "Jateado até 1,20 m", "Frosted to 1.20 m")), stuff("glass", "Vidro", "Glass", "glass", "glass"), METAL("graphite")],
    [r, box("span - 0.003", "h - 0.06", 0.01, ["-len / 2 + span * (i + 0.5)", 0.03, 0], "glass", ALL, count="spans", hide="top bottom"), box(0.003, "h - 0.08", 0.011, ["-len / 2 + span * (i + 1)", 0.04, 0], "gasket", ALL, count="joint == 0 ? spans - 1 : 0", hide="top bottom"),
     box(0.03, "h - 0.08", "t * 0.8", ["-len / 2 + span * (i + 1)", 0.04, 0], "metal", ALL, count="joint == 1 ? spans - 1 : 0", hide="top bottom", round=0.002, grain="y"), box("len", 0.03, "t * 0.8", [0, "0.04 + (h - 0.08) * (i + 1) / (rows + 1) - 0.015", 0], "metal", ALL, count="rows", hide="left right", grain="x"),
     box("len", "film == 1 ? 0.08 : 1.16", 0.0115, [0, "film == 1 ? 0.92 : 0.04", 0], "glass_frosted", ALL, when="film > 0", hide="left right")],
    POSTS, corner=[rc, box("t", "h - 0.06", "t", [0, 0.03, 0], "metal", ALL, turn=[0, "turn / 2", 0], when="abs(turn) > 0.5", hide="top bottom", round=0.002, grain="y")], end=[box("0.03", "h - 0.06", "t", [-0.015, 0.03, 0], "metal", ALL, hide="top bottom", grain="y")], facts=[fact("panes", "Vidros", "Panes", "spans"), fact("span", "Largura de cada vidro", "Width of each pane", "span", "m")])

r, rc = rails("t", "h", tall=0.045)
office = recipe("partition_office", "Office partition", "Medidas de mercado: divisória modulada de 35 mm a 9 cm, módulos de 90 cm a 1,25 m; biombo de 1,20 a 1,60 m; peitoril cego de 90 cm a 1,10 m",
    ["len", "h", "t"],
    [H(2.6, 1.1, 3.2), length("t", "Espessura", "Thickness", 0.06, 0.035, 0.12), length("bay", "Largura do módulo", "Module width", 1.2, 0.6, 1.5, step=0.05), length("low", "Altura da parte cega", "Height of the solid part", 1.0, 0, 2.2, step=0.05), switch("glazed", "Vidro na parte de cima", "Glass above", True), switch("blind", "Persiana entre vidros", "Blinds between panes", False, "glazed"), stuff("front", "Painel", "Panel", "maple", "wood fabric paint"), METAL()],
    [r, box(0.045, "h - 0.09", "t", ["-len / 2 + span * (i + 1)", 0.045, 0], "metal", ALL, count="spans - 1", hide="top bottom", round=0.002, grain="y"), box("len", 0.045, "t", [0, "solid", 0], "metal", ALL, when="solid < h - 0.2 && solid > 0.05", hide="left right", grain="x"),
     box("span - 0.049", "(glazed ? solid : h) - 0.05 - (glazed ? 0 : 0.045)", "t - 0.012", ["-len / 2 + span * (i + 0.5)", 0.048, 0], "front", ALL, count="glazed && solid < 0.1 ? 0 : spans", round=0.002, grain="y"),
     box("span - 0.047", "h - 0.09 - solid", 0.006, ["-len / 2 + span * (floor(i / 2) + 0.5)", "solid + 0.045", "(i % 2 == 0 ? 1 : -1) * (t / 2 - 0.012)"], "glass", ALL, count="glazed && solid < h - 0.2 ? spans * 2 : 0", hide="left right top bottom back"),
     box("span - 0.07", 0.0012, 0.018, ["-len / 2 + span * (floor(i / slats) + 0.5)", "solid + 0.06 + (h - 0.13 - solid) * (i % slats + 0.5) / slats", 0], "alu_white", NEAR, turn=[35, 0, 0], count="glazed && blind && solid < h - 0.2 ? min(480, spans * slats) : 0", hide="left right"),
     box("span - 0.07", "h - 0.13 - solid", 0.004, ["-len / 2 + span * (i + 0.5)", "solid + 0.06", 0], "alu_white", FROM_MID, count="glazed && blind && solid < h - 0.2 ? spans : 0", hide="left right top bottom")],
    dict(**POSTS, solid="min(low, h - 0.05)", slats="max(4, floor(min((h - 0.13 - solid) / 0.024, 460 / spans)))"), corner=[box("t + 0.01", "h", "t + 0.01", [0, 0, 0], "metal", ALL, turn=[0, "turn / 2", 0], round=0.004, grain="y")], end=[box(0.03, "h", "t + 0.004", [-0.015, 0, 0], "metal", ALL, round=0.003, grain="y")], facts=[fact("mods", "Módulos", "Modules", "spans")])

toilet = recipe("partition_toilet", "Toilet partition", "Medidas de mercado: boxe de 80 a 90 cm por 1,20 a 1,60 m, porta de 60 cm, painel de 10 a 18 mm, 15 a 20 cm acima do piso, 1,80 a 2,10 m de altura; boxe acessível pela NBR 9050 tem 1,50 x 1,70 m",
    ["len", "h", "2 * deep + 0.1"],
    [H(2.0, 1.6, 2.4), length("bay", "Largura de cada boxe", "Width of each stall", 0.9, 0.8, 1.7, step=0.05), length("deep", "Profundidade do boxe", "Stall depth", 1.4, 0, 1.9, step=0.05), length("lift", "Vão sob o painel", "Gap under the panel", 0.15, 0.05, 0.3), length("t", "Espessura do painel", "Panel thickness", 0.018, 0.01, 0.03, step=0.001), stuff("front", "Painel", "Panel", "wall_grey", "paint wood stone wall"), METAL("steel_brushed", "Ferragens", "Hardware")],
    [box("len", 0.03, 0.03, [0, "h - 0.03", 0], "metal", ALL, hide="left right", grain="x"),
     box("jamb", "h - lift - 0.03", "t", ["-len / 2 + span * floor(i / 2) + (i % 2 == 0 ? jamb / 2 : span - jamb / 2)", "lift", 0], "front", ALL, count="spans * 2", round=0.0015, grain="y"),
     box("door - 0.006", "h - lift - 0.13", "t", ["-len / 2 + span * (i + 0.5)", "lift + 0.02", 0], "front", ALL, count="spans", round=0.0015, grain="y", moves="door"),
     cyl(0.012, 0.03, ["-len / 2 + span * (i + 0.5) + door / 2 - 0.05", "lift + 0.88", "t / 2 + 0.012"], "metal", NEAR, count="spans", turn=[90, 0, 0], moves="door"),
     box(0.07, 0.045, 0.012, ["-len / 2 + span * (i + 0.5) + door / 2 - 0.045", "lift + 0.95", "-t / 2 - 0.006"], "metal", NEAR, count="spans", round=0.003, moves="door"),
     cyl(0.006, 0.05, ["-len / 2 + span * (floor(i / 2) + 0.5) - door / 2 - 0.003", "i % 2 == 0 ? lift + 0.15 : h - 0.35", "t / 2 + 0.004"], "metal", NEAR, count="spans * 2"),
     cyl(0.012, "lift", ["-len / 2 + span * floor(i / 2) + (i % 2 == 0 ? 0.05 : span - 0.05)", 0, 0], "metal", MID, count="spans * 2"), cyl(0.026, 0.008, ["-len / 2 + span * floor(i / 2) + (i % 2 == 0 ? 0.05 : span - 0.05)", 0, 0], "metal", NEAR, count="spans * 2"),
     box("t", "h - lift - 0.03", "deep", ["-len / 2 + span * i + (i == 0 ? t / 2 : i == spans ? -t / 2 : 0)", "lift", "-deep / 2 - t / 2"], "front", ALL, count="deep > 0.05 ? spans + 1 : 0", round=0.0015, grain="y"), cyl(0.012, "lift", ["-len / 2 + span * i + (i == 0 ? 0.012 : i == spans ? -0.012 : 0)", 0, "-deep + 0.12"], "metal", NEAR, count="deep > 0.3 ? spans + 1 : 0")],
    dict(**POSTS, door="clamp(span - 0.3, 0.55, 0.8)", jamb="(span - door) / 2"), loose=True,
    moving=[dict(id="door", name=two("Portas", "Doors"), kind="hinge", axis=[0, 1, 0], each="spans", at=["-len / 2 + span * (i + 0.5) - door / 2", 0, "t / 2"], open="-100", seconds=0.6)],
    corner=[box(0.05, "h - lift", 0.05, [0, "lift", 0], "metal", ALL, round=0.003, turn=[0, "turn / 2", 0], when="abs(turn) > 0.5")], facts=[fact("stalls", "Boxes", "Stalls", "spans"), fact("door", "Vão da porta", "Door opening", "door", "m")])

folding = recipe("partition_folding", "Folding partition", "Medidas de mercado: painéis de 60 cm a 1,20 m por 8 a 10 cm, trilho no teto, até 4 m de altura; recolhidos ocupam cerca de 10 cm cada um",
    ["len", "h", "pw + 0.12"],
    [H(2.7, 2, 4.5), length("panel", "Largura do painel", "Panel width", 0.9, 0.5, 1.2, step=0.05), length("t", "Espessura do painel", "Panel thickness", 0.075, 0.04, 0.1), ratio("open", "Quanto fica recolhida", "How far folded", 0.15, 0, 0.95), stuff("front", "Painel", "Panel", "cloth_sand", "fabric wood paint"), METAL("alu_natural")],
    [box("len", 0.07, 0.1, [0, "h - 0.07", 0], "metal", ALL, hide="left right", grain="x"), box("len", 0.004, 0.03, [0, 0, 0], "metal", NEAR, hide="left right", grain="x"),
     box("pw - 0.012", "h - 0.1", "t", ["-len / 2 + t / 2 + step_x * (i + 0.5)", 0.02, 0], "front", ALL, turn=[0, "i % 2 == 0 ? -fold : fold", 0], count="panels", round=0.004, grain="y"),
     box(0.012, "h - 0.1", "t + 0.006", ["-len / 2 + t / 2 + step_x * i", 0.02, "(i % 2 == 0 ? -1 : 1) * pw / 2 * sin(fold)"], "metal", MID, count="panels + 1", round=0.002, grain="y"),
     cyl(0.012, 0.05, ["-len / 2 + t / 2 + step_x * (i + 0.5)", "h - 0.09", 0], "metal", NEAR, count="panels")],
    dict(panels="max(2, 2 * round(len / panel / 2))", pw="(len - t) / panels", fold="open * 86", step_x="pw * cos(fold)"), loose=True, corner=[box(0.12, "h", 0.12, [0, 0, 0], "metal", ALL, turn=[0, "turn / 2", 0], round=0.004)], end=[box(0.03, "h", 0.1, [-0.015, 0, 0], "metal", ALL, round=0.003, grain="y")], facts=[fact("panels", "Painéis", "Panels", "panels"), fact("free", "Passagem livre", "Free opening", "max(0, len - t - step_x * panels)", "m")])

# ------------------------------------------------------------------ what covers a wall
CLAD = dict(against="wall")
D = lambda d, lo, hi: length("t", "Espessura", "Thickness", d, lo, hi, step=0.001)
slat = recipe("slat_panel", "Slatted panel", "Medidas de mercado: ripa de 2 a 5 cm por 2 a 4 cm, vão igual à ripa, chapa de fundo de 6 a 15 mm, altura de 2,40 a 2,75 m",
    ["len", "h", "t"],
    [H(2.7, 0.4, 5), length("slat", "Largura da ripa", "Slat width", 0.03, 0.015, 0.12), length("gap", "Vão entre ripas", "Gap", 0.02, 0.005, 0.12), length("t", "Profundidade", "Depth", 0.04, 0.02, 0.12), choice("way", "Direção", "Direction", "up", ("up", "Em pé", "Upright"), ("across", "Deitada", "Level")), stuff("wood", "Ripas", "Slats", "oak_natural", "wood paint"), stuff("backing", "Fundo", "Backing", "felt", "wood paint wall")],
    [box("len", "h", 0.01, [0, 0, "-t / 2 + 0.005"], "backing", ALL, hide="left right back"), box("sw", "h / plates - 0.002", "t - 0.01", ["-len / 2 + pitch * (i % rows + 0.5)", "h / plates * floor(i / rows) + 0.001", 0.005], "wood", MID, count="way == 0 ? rows * plates : 0", round=0.0018, hide="back", grain="y"),
     box("len", "sw", "t - 0.01", [0, "pitch * (i + 0.5) - sw / 2", 0.005], "wood", MID, count="way == 1 ? rows : 0", hide="back left right", grain="x"), box("sw * rows / far_n", "h", "t - 0.01", ["-len / 2 + len * (i + 0.5) / far_n", 0, 0.005], "wood", FAR, count="way == 0 ? far_n : 0", hide="back top bottom", grain="y"), box("len", "sw * rows / far_n", "t - 0.01", [0, "h * (i + 0.5) / far_n - sw * rows / far_n / 2", 0.005], "wood", FAR, count="way == 1 ? far_n : 0", hide="back left right", grain="x")],
    dict(whole="way == 0 ? len : h", plates="ceil(h / 2.75)", rows="clamp(round(whole / (slat + gap)), 1, floor(440 / (way == 0 ? plates : 1)))", pitch="whole / rows", sw="min(slat, pitch * 0.92)", far_n="min(rows, 120)"), **CLAD, corner=corner("t / 2", "t / 2", 0, "h", "wood"), facts=[fact("n_slats", "Ripas", "Slats", "rows")])

wains = recipe("wainscot", "Wainscot", "Medidas de mercado: régua macho e fêmea de 7 a 14 cm por 8 a 12 mm, meia altura de 90 cm a 1,20 m, rodapé de 10 a 15 cm e arremate no topo",
    ["len", "h", "0.045"],
    [H(1.1, 0.4, 3), length("board", "Largura da régua", "Board width", 0.1, 0.05, 0.25), length("base", "Altura do rodapé", "Skirting height", 0.12, 0.05, 0.3), choice("bead", "Encaixe", "Joint", "vee", ("vee", "Em V", "V joint"), ("bead", "Com friso", "Beaded")), stuff("wood", "Madeira", "Wood", "painted_white", "wood paint")],
    [box("bw - 0.0006", "h - 0.03 - base + 0.01", 0.012, ["-len / 2 + bw * (i + 0.5)", "base - 0.01", -0.0165], "wood", MID, count="n_b", round=0.003, hide="back top bottom", grain="y"), tube(0.003, [[0, "base", 0], [0, "h - 0.035", 0]], ["-len / 2 + bw * (i + 0.5)", 0, -0.0105], "wood", NEAR, count="bead == 1 && n_b < 90 ? n_b : 0"), box("len", "h - 0.03", 0.012, [0, 0, -0.0165], "wood", FAR, hide="left right back", grain="y"),
     profile([[-0.0225, 0], [-0.004, 0], [-0.004, "base - 0.012"], [-0.0105, "base"], [-0.0225, "base"]], "len", [0, 0, 0], "wood", MID, grain="z"), profile([[-0.0225, 0], [0.006, 0, 0.006], [0.0225, 0.014, 0.004], [0.0225, 0.028, 0.004], [-0.0225, 0.028]], "len", [0, "h - 0.028", 0], "wood", ALL, grain="z")],
    dict(n_b="clamp(round(len / board), 1, 300)", bw="len / n_b"), **CLAD, corner=[mitre([[-0.0225, 0], [-0.004, 0], [-0.004, "base - 0.012"], [-0.0105, "base"], [-0.0105, "h - 0.028"], [-0.0225, "h - 0.028"]], 0, "wood"), mitre([[-0.0225, 0], [0.006, 0, 0.006], [0.0225, 0.014, 0.004], [0.0225, 0.028, 0.004], [-0.0225, 0.028]], "h - 0.028", "wood")], facts=[fact("boards", "Réguas", "Boards", "n_b")])

FRAMES = (("low0", "low1", "rl > 0 ? spans : 0"), ("up0", "up1", "spans"))
bois = recipe("boiserie", "Boiserie", "Medidas de mercado: moldura de 2 a 5 cm de largura por 1,5 a 3 cm de relevo, quadros a 8 a 12 cm uns dos outros, régua de meia parede a 80-95 cm",
    ["len", "h", "0.03"],
    [H(2.7, 1, 4.5), length("bay", "Largura do quadro", "Frame width", 0.75, 0.35, 1.6, step=0.05), length("space", "Espaço entre quadros", "Space between frames", 0.1, 0.05, 0.25), length("rail", "Altura da régua (0 = sem)", "Chair rail height (0 = none)", 0.9, 0, 1.4, step=0.05), length("band", "Largura da moldura", "Moulding width", 0.03, 0.015, 0.06), stuff("wood", "Pintura", "Paint", "wall_white", "wall paint wood")],
    [box("len", "h", 0.006, [0, 0, -0.012], "wood", ALL, hide="left right back", joined=True),
     *[box("bd" if up else "fw", f"{y1} - {y0}" if up else "bd", 0.014, [f"-len / 2 + span * (i + 0.5) + {way} * (fw - bd) / 2" if up else "-len / 2 + span * (i + 0.5)", y0 if up or way < 0 else f"{y1} - bd", -0.002], "wood", MID, count=on, round=0.0045, hide="back", grain="y" if up else "x")
       for y0, y1, on in FRAMES for up in (False, True) for way in (-1, 1)],
     *[box("0.007" if up else "fw - 2 * bd - 0.02", f"{y1} - {y0} - 2 * bd - 0.02" if up else "0.007", 0.008, [f"-len / 2 + span * (i + 0.5) + {way} * (fw / 2 - bd - 0.0135)" if up else "-len / 2 + span * (i + 0.5)", f"{y0} + bd + 0.01" if up or way < 0 else f"{y1} - bd - 0.017", -0.005], "wood", NEAR, count=on, round=0.002, hide="back")
       for y0, y1, on in FRAMES for up in (False, True) for way in (-1, 1)],
     profile([[-0.015, 0], [0.002, 0, 0.004], [0.015, 0.02, 0.006], [0.015, 0.034, 0.006], [-0.002, 0.05], [-0.015, 0.05]], "len", [0, "rl - 0.025", 0], "wood", ALL, when="rl > 0", grain="z")],
    dict(**POSTS, sp="min(space, span * 0.4)", fw="span - sp", bd="min(band, fw * 0.25)", low0="sp + 0.08", rl="rail - 2 * sp - 0.105 > 0.2 && h - rail - 2 * sp - 0.025 > 0.2 ? rail : 0", low1="rl - 0.025 - sp", up0="rl > 0 ? rl + 0.025 + sp : sp + 0.08", up1="h - sp"), **CLAD, corner=corner("0.015", "0.015", 0, "h", "wood"), facts=[fact("frames", "Quadros", "Frames", "rl > 0 ? spans * 2 : spans")])

acoustic = recipe("acoustic_panel", "Acoustic panel", "Medidas de mercado: painel de tecido de 60 x 120 cm por 25 a 50 mm, espuma de 50 x 50 cm por 35 a 75 mm, vão de 1 a 3 cm",
    ["len", "h", "t"],
    [H(2.4, 0.5, 5), only("kind != 1", length("bay", "Largura da placa", "Panel width", 0.6, 0.3, 1.5, step=0.05)), only("kind != 1", length("tall", "Altura da placa", "Panel height", 1.2, 0.3, 2.4, step=0.05)), D(0.05, 0.025, 0.1), choice("kind", "Tipo", "Kind", "cloth", ("cloth", "Tecido", "Fabric"), ("wedge", "Espuma em cunha", "Wedge foam"), ("groove", "Madeira ranhurada", "Grooved wood")), only("kind != 1", length("gap", "Vão entre placas", "Gap", 0.015, 0, 0.05)), stuff("front", "Acabamento", "Finish", "cloth_graphite", "fabric wood", "kind != 1 && mix < 1"), stuff("second", "Segunda cor", "Second colour", "cloth_mustard", "fabric wood", "kind != 1"), ratio("mix", "Quanto da segunda cor", "Share of the second colour", 0.25, 0, 1, "kind != 1")],
    [box("len", "h", 0.004, [0, 0, "-t / 2 + 0.002"], "felt", MID, hide="left right back"),
     *[box("pw - gap", "ph - gap", "t - 0.004", ["-len / 2 + pw * (i % cols + 0.5)", "ph * floor(i / cols) + gap / 2", 0.002], m, ALL if m == "front" else ALL, count="kind != 1 ? cols * rows : 0", when=f"rand(i + 40) {'>=' if m == 'front' else '<'} mix", round=0.007, hide="back", grain="y") for m in ("front", "second")],
     box(0.003, "ph - gap - 0.02", 0.0012, ["-len / 2 + pw * (floor(i / ng) % cols + 0.5) + (pw - gap) * ((i % ng + 1) / (ng + 1) - 0.5)", "ph * floor(i / ng / cols) + gap / 2 + 0.01", "t / 2 + 0.0001"], "shadow_gap", NEAR, count="kind == 2 ? cols * rows * ng : 0"),
     upright([["-fw / 8", "t * 0.05"], [0, "-t / 2"], ["fw / 8", "t * 0.05"]], "fh - 0.004", ["-len / 2 + fw * (floor(i / 4) % wc + (i % 4 + 0.5) / 4)", "fh * floor(i / 4 / wc) + 0.002", 0], "rubber", MID, count="kind == 1 ? min(500, wc * wr * 4) : 0", when="(floor(i / 4) % wc + floor(i / 4 / wc)) % 2 == 0"),
     profile([["-t * 0.05", "-fh / 8"], ["t / 2", 0], ["-t * 0.05", "fh / 8"]], "fw - 0.004", ["-len / 2 + fw * (floor(i / 4) % wc + 0.5)", "fh * (floor(i / 4 / wc) + (i % 4 + 0.5) / 4)", 0], "rubber", MID, count="kind == 1 ? min(500, wc * wr * 4) : 0", when="(floor(i / 4) % wc + floor(i / 4 / wc)) % 2 == 1"),
     box("len", "h", "t * 0.45", [0, 0, "-t * 0.275"], "rubber", ALL, when="kind == 1", hide="left right back")],
    dict(big="max(1, sqrt(len * h / (bay * tall * 170)))", cols="max(1, round(len / (bay * big)))", rows="max(1, round(h / (tall * big)))", ng="clamp(floor(560 / (cols * rows)) - 1, 1, 7)", pw="len / cols", ph="h / rows", cell_f="max(0.4, sqrt(len * h / 110))", wc="max(1, round(len / cell_f))", wr="max(1, round(h / cell_f))", fw="len / wc", fh="h / wr"), **CLAD, corner=corner("t / 2", "t / 2", 0, "h", "felt"), facts=[fact("panels", "Placas", "Panels", "kind == 1 ? wc * wr : cols * rows")])

stone = recipe("stone_cladding", "Stone cladding", "Medidas de mercado: filete (canjiquinha) de 2 a 5 cm de altura, pedra serrada de 10 a 20 cm por 20 a 60 cm, relevo de 1 a 4 cm",
    ["len", "h", "t"],
    [H(2.7, 0.4, 5), length("tall", "Altura da pedra", "Stone height", 0.15, 0.08, 0.4), length("long", "Comprimento da pedra", "Stone length", 0.45, 0.15, 1.0, step=0.05), D(0.05, 0.025, 0.1), ratio("rough", "Relevo", "Relief", 0.6, 0, 1), choice("lay", "Assentamento", "Laying", "random", ("random", "Irregular", "Random"), ("regular", "Regular", "Regular")), stuff("front", "Pedra", "Stone", "granite_beige", "stone clay"), stuff("second", "Segunda pedra", "Second stone", "travertine", "stone clay"), ratio("mix", "Quanto da segunda pedra", "Share of the second stone", 0.35)],
    [box("len", "h", "t * 0.45", [0, 0, "-t * 0.275"], "front", ALL, hide="left right back", joined=True),
     *[box("x1 - x0 - 0.004", "sh - 0.004", "deep", ["-len / 2 + (x0 + x1) / 2", "sh * r + 0.002", "-t / 2 + deep / 2"], m, MID, let=dict(r="floor(i / cols)", k="i % cols", wob="lay == 0 ? 0.34 : 0", x0="k == 0 ? 0 : sl * (k + (r % 2) * 0.5 - 0.25 + wob * (rand(i) - 0.5) * 2)", x1="k == cols - 1 ? len : sl * (k + 1 + (r % 2) * 0.5 - 0.25 + wob * (rand(i + 1) - 0.5) * 2)", deep="t * (0.98 - 0.42 * rough * rand(i + 900))"), count="cols * rows", when=f"rand(i + 1700) {w} mix", round=0.004, hide="back") for m, w in (("front", ">="), ("second", "<"))]],
    dict(area="len * h", k0="max(1, sqrt(area / (430 * tall * long)))", rows="max(1, round(h / (tall * k0)))", sh="h / rows", cols="max(1, min(floor(500 / rows), round(len / (long * k0))))", sl="len / cols"), **CLAD, corner=corner("t / 2", "t / 2", 0, "h", "front"), facts=[fact("stones", "Pedras", "Stones", "cols * rows")])

# ------------------------------------------------------------------ hollow blocks
GRID = dict(size_b="max(block, sqrt(len * h / 440))", cols="max(1, round(len / size_b))", rows="max(1, round(h / size_b))", bw="len / cols", bh="h / rows")
sq = lambda a: [[f"-{a}", f"-{a}"], [a, f"-{a}"], [a, a], [f"-{a}", a]]
ring = lambda r, n=12: [[f"{r} * {math.cos(math.radians((k + 0.5) * 360 / n)):.5f}", f"{r} * {math.sin(math.radians((k + 0.5) * 360 / n)):.5f}"] for k in range(n)]
edge = [["-bw / 2 + 0.003", "-bh / 2 + 0.003"], ["bw / 2 - 0.003", "-bh / 2 + 0.003"], ["bw / 2 - 0.003", "bh / 2 - 0.003"], ["-bw / 2 + 0.003", "bh / 2 - 0.003"]]
CELL = ["-len / 2 + bw * (i % cols + 0.5)", "bh * (floor(i / cols) + 0.5)", 0]
half_b = "min(bw, bh) / 2 - rim"
leaf_hole = lambda sx: [[f"{sx} * -hb", "-hb"], *([[f"{sx} * (hb * {a})", f"hb * {b}"] for a, b in ((-0.25, -0.92), (0.62, -0.62), (0.92, 0.25))]), [f"{sx} * hb", "hb"], *([[f"{sx} * (hb * {a})", f"hb * {b}"] for a, b in ((0.25, 0.92), (-0.62, 0.62), (-0.92, -0.25))])]
cobogo = recipe("cobogo_wall", "Breeze-block wall", "Medidas de mercado: cobogó de 20 x 20 a 40 x 40 cm por 6 a 10 cm, junta de 8 a 10 mm",
    ["len", "h", "t"],
    [H(2.5, 0.4, 4), length("block", "Tamanho do bloco", "Block size", 0.25, 0.2, 0.5, step=0.01), D(0.08, 0.05, 0.15), choice("figure", "Desenho", "Pattern", "round", ("square", "Quadrado", "Square"), ("round", "Redondo", "Round"), ("diamond", "Losango", "Diamond"), ("leaf", "Folha", "Leaf"), ("slats", "Lâminas", "Slats")), length("rim", "Espessura da borda", "Rim", 0.03, 0.015, 0.06), stuff("front", "Material", "Material", "terracotta", "clay stone paint")],
    [box("len", 0.012, "t - 0.014", [0, "bh * i - (i == 0 ? 0 : i == rows ? 0.012 : 0.006)", 0], "concrete_fair", MID, count="rows + 1", hide="left right"), box(0.012, "h", "t - 0.014", ["-len / 2 + bw * i + (i == 0 ? 0.006 : i == cols ? -0.006 : 0)", 0, 0], "concrete_fair", MID, count="cols + 1", hide="top bottom"),
     *[prism("t", edge, CELL, "front", NEAR, holes=[hole], count=f"figure == {k} ? cols * rows : 0", let=dict(hb=half_b), when=w) for k, hole, w in ((1, ring("hb"), None), (2, [["-hb", 0], [0, "-hb"], ["hb", 0], [0, "hb"]], None), (3, leaf_hole("1"), "(i % cols + floor(i / cols)) % 2 == 0"), (3, leaf_hole("-1")[::-1], "(i % cols + floor(i / cols)) % 2 == 1"))],
     box("rim * 2 - 0.006", "h", "t", ["-len / 2 + bw * i + (i == 0 ? 1 : i == cols ? -1 : 0) * (rim - 0.003)", 0, 0], "front", NEAR, count="figure == 0 || figure == 4 ? cols + 1 : 0", hide="top bottom", grain="y"), box("len", "rim * 2 - 0.006", "t - 0.001", [0, "clamp(bh * i - rim + 0.003, 0, h - rim * 2 + 0.006)", 0], "front", NEAR, count="figure == 0 || figure == 4 ? rows + 1 : 0", hide="left right"),
     box("len", 0.012, "t * 0.9", [0, "bh * (floor(i / 3) + (i % 3 + 1) / 4) - 0.006", 0], "front", NEAR, count="figure == 4 ? rows * 3 : 0", turn=[28, 0, 0], hide="left right"),
     box("rim * 2.6", "h", "t", ["-len / 2 + bw * i + (i == 0 ? rim * 1.3 : i == cols ? -rim * 1.3 : 0)", 0, 0], "front", FROM_MID, count="cols + 1", hide="top bottom"), box("len", "rim * 2.6", "t * 0.98", [0, "clamp(bh * i - rim * 1.3, 0, h - rim * 2.6)", 0], "front", FROM_MID, count="rows + 1", hide="left right")],
    GRID, corner=[box("t", "h", "t", [0, 0, 0], "front", ALL, turn=[0, "turn / 2", 0], when="abs(turn) > 0.5", round=0.006)], facts=[fact("blocks", "Blocos", "Blocks", "cols * rows")])

gblock = recipe("glass_block_wall", "Glass block wall", "Medidas de mercado: bloco de 19 x 19 x 8 cm, junta de 10 mm, até 6 m sem apoio lateral",
    ["len", "h", "t"],
    [H(2.5, 0.4, 4), length("block", "Tamanho do bloco", "Block size", 0.2, 0.19, 0.3, step=0.01), D(0.08, 0.06, 0.1), stuff("glass", "Vidro", "Glass", "glass_block", "glass"), stuff("grout", "Junta", "Grout", "wall_white", "wall stone")],
    [box("bw - 0.01", "bh - 0.01", "t", ["-len / 2 + bw * (i % cols + 0.5)", "bh * floor(i / cols) + 0.005", 0], "glass", NEAR, count="cols * rows", round=0.006, hide="left right top bottom"), box("len", "h", "t * 0.9", [0, 0, 0], "glass", FROM_MID, hide="left right top bottom"),
     box("(bw - 0.01) * 0.72", "(bh - 0.01) * 0.72", "t * 0.5", ["-len / 2 + bw * (i % cols + 0.5)", "bh * (floor(i / cols) + 0.14) + 0.0036", 0], "glass_frosted", NEAR, count="cols * rows <= 200 ? cols * rows : 0", hide="left right top bottom back"),
     box("len", 0.01, "t - 0.012", [0, "clamp(bh * i - 0.005, 0, h - 0.01)", 0], "grout", ALL, count="rows + 1", hide="left right"), box(0.01, "h", "t - 0.012", ["clamp(-len / 2 + bw * i, -len / 2 + 0.005, len / 2 - 0.005)", 0, 0], "grout", ALL, count="cols + 1", hide="top bottom")],
    dict(size_b="max(block, sqrt(len * h / 270))", cols="max(1, round(len / size_b))", rows="max(1, round(h / size_b))", bw="len / cols", bh="h / rows"), corner=[box("t", "h", "t", [0, 0, 0], "grout", ALL, turn=[0, "turn / 2", 0], when="abs(turn) > 0.5", round=0.006)], facts=[fact("blocks", "Blocos", "Blocks", "cols * rows")])

niche = recipe("wall_niche", "Wall niche", "Medidas de mercado: nicho de 30 a 60 cm de largura, 20 a 40 cm de altura e 10 a 20 cm de profundidade, com borda de pedra de 2 cm",
    ["len", "h", "t"],
    [H(2.7, 1.2, 4), T(0.25, 0.15, 0.5), length("from_y", "Altura do primeiro nicho", "Height of the first niche", 0.9, 0.1, 2.5, step=0.05), length("nw", "Largura do nicho", "Niche width", 0.6, 0.25, 1.5, step=0.05), length("nh", "Altura do nicho", "Niche height", 0.35, 0.15, 1.2, step=0.05), count("rows", "Fileiras", "Rows", 2, 1, 4), switch("led", "Fita de luz", "Light strip", True), FRONT("wall_paint"), BACK(), stuff("lining", "Borda do nicho", "Niche lining", "granite_beige", "stone wood paint")],
    [box("len", "h", "t * 0.4", [0, 0, "-t * 0.3"], "back", ALL, hide="left right", joined=True),
     box("len", "y0", "t * 0.6", [0, 0, "t * 0.2"], "front", ALL, hide="left right", joined=True), box("len", "h - y0 - rows_n * (tall + 0.1) + 0.1", "t * 0.6", [0, "y0 + rows_n * (tall + 0.1) - 0.1", "t * 0.2"], "front", ALL, hide="left right", joined=True), box("len", 0.1, "t * 0.6", [0, "y0 + (tall + 0.1) * (i + 1) - 0.1", "t * 0.2"], "front", ALL, count="rows_n - 1", hide="left right", joined=True),
     box("i == 0 || i == cols ? (pitch - wide) / 2 : pitch - wide", "rows_n * (tall + 0.1) - 0.1", "t * 0.6", ["i == 0 ? -len / 2 + (pitch - wide) / 4 : i == cols ? len / 2 - (pitch - wide) / 4 : -len / 2 + pitch * i", "y0", "t * 0.2"], "front", ALL, count="cols + 1", hide="top bottom", joined=True),
     box("wide", 0.02, "t * 0.6 + 0.01", [ "cx", "cy + (k == 0 ? 0 : tall - 0.02)", "t * 0.2 + 0.005"], "lining", MID, let=dict(cell="floor(i / 2)", k="i % 2", cx="-len / 2 + pitch * (cell % cols + 0.5)", cy="y0 + (tall + 0.1) * floor(cell / cols)"), count="cols * rows_n * 2", round=0.002), box(0.02, "tall", "t * 0.6 + 0.01", ["cx + (k == 0 ? -1 : 1) * (wide / 2 - 0.01)", "cy", "t * 0.2 + 0.005"], "lining", MID, let=dict(cell="floor(i / 2)", k="i % 2", cx="-len / 2 + pitch * (cell % cols + 0.5)", cy="y0 + (tall + 0.1) * floor(cell / cols)"), count="cols * rows_n * 2", round=0.002, grain="y"),
     box("wide - 0.04", "tall - 0.04", 0.006, ["-len / 2 + pitch * (i % cols + 0.5)", "y0 + (tall + 0.1) * floor(i / cols) + 0.02", "-t * 0.1 + 0.003"], "lining", ALL, count="cols * rows_n", hide="left right top bottom back"),
     box("wide - 0.06", 0.006, 0.01, ["-len / 2 + pitch * (i % cols + 0.5)", "y0 + (tall + 0.1) * floor(i / cols) + tall - 0.026", "-t * 0.1 + 0.02"], "lamp_strip", NEAR, count="led ? cols * rows_n : 0")],
    dict(wide="min(nw, len * 0.8)", rows_n="clamp(rows, 1, floor((h - 0.2) / (nh + 0.1)))", tall="min(nh, h - 0.3)", y0="clamp(from_y, 0.1, h - 0.1 - rows_n * (tall + 0.1))", cols="max(1, floor(len / (wide + 0.25)))", pitch="len / cols"),
    lights=[dict(at=["-len / 2 + pitch * (i + 0.5)", "y0 + tall * 0.8", "t * 0.3"], lumens=180, kelvin=3000, count="led ? min(cols, 4) : 0")], corner=turn_corner("t", 0, "h"), anchors=[anchor("shelf", "surface", ["-len / 2 + pitch * (i % cols + 0.5)", "y0 + (tall + 0.1) * floor(i / cols) + 0.02", "t * 0.2"], count="cols * rows_n")], facts=[fact("niches", "Nichos", "Niches", "cols * rows_n")])

# ------------------------------------------------------------------ the lines along floor and ceiling
def strip(id, en, src, choices, shapes, h, d, pt_extra=(), rest=None, light=None):
    params = [length("h", "Altura", "Height", *h, "y"), length("t", "Espessura", "Depth", *d, step=0.001), choice("form", "Perfil", "Profile", choices[0][0], *choices), *pt_extra, stuff("wood", "Material", "Material", "painted_white", "wood paint stone wall")]
    parts, corners_, ends_ = [], [], []
    for k, pts in enumerate(shapes):
        # a straight stops half its thickness short: the corner's mitre, or the end, makes up for it, so that nothing sticks out past an outer corner
        parts.append(profile(pts, "max(0.001, len - t)", [0, 0, 0], "wood", ALL, when=f"form == {k}", grain="z"))
        corners_.append(part("tube", "wood", ALL, [0, 0, 0], points=pts, path=[["-t / 2", 0, 0], [0, 0, 0], ["t / 2 * cos(turn)", 0, "-t / 2 * sin(turn)"]], when=f"form == {k}"))
        ends_.append(part("tube", "wood", ALL, [0, 0, 0], points=pts, path=[["turn > 90 ? 0 : -t / 2", 0, 0], ["turn > 90 ? -t / 2 : 0", 0, 0]], when=f"form == {k}"))  # led the other way at the start, so that its face stays on the same side
    extra = {}
    if light:
        parts += light[0]
        extra["lights"] = light[1]
    return recipe(id, en, src, ["len", "h", "t"], params, parts, corner=corners_, end=ends_, against="wall", **({"rest": rest} if rest else {}), **extra)


z0, z1 = "-t / 2", "t / 2"
skirt = strip("skirting", "Skirting", "Medidas de mercado: rodapé de 7 a 20 cm de altura por 12 a 20 mm", [("flat", "Reto", "Flat"), ("round", "Boleado", "Rounded"), ("classic", "Clássico", "Classic"), ("groove", "Com friso", "Grooved")],
    [[[z0, 0], [z1, 0], [z1, "h", 0.002], [z0, "h"]], [[z0, 0], [z1, 0], [z1, "h", "t * 0.8"], [z0, "h"]], [[z0, 0], [z1, 0], [z1, "h * 0.66"], ["t * 0.3", "h * 0.7", 0.003], ["t * 0.3", "h * 0.78"], ["t * 0.05", "h * 0.84", 0.004], ["-t * 0.1", "h", 0.003], [z0, "h"]], [[z0, 0], [z1, 0], [z1, "h * 0.7"], ["t * 0.2", "h * 0.71"], ["t * 0.2", "h * 0.75"], [z1, "h * 0.76"], [z1, "h", 0.003], [z0, "h"]]], (0.1, 0.03, 0.3), (0.015, 0.008, 0.04))
crown = strip("crown_moulding", "Crown moulding", "Medidas de mercado: rodateto de 5 a 15 cm; sanca com fita de luz de 8 a 12 cm afastada do teto", [("cove", "Meia-cana", "Cove"), ("steps", "Escalonado", "Stepped"), ("classic", "Clássico", "Classic")],
    [[[z0, 0], ["-t / 2 + 0.008", 0], ["-t / 2 + 0.008", "h * 0.12", 0, "-min(h, t) * 0.24"], [z1, "h - 0.008"], [z1, "h"], [z0, "h"]], [[z0, 0], ["-t * 0.25", 0], ["-t * 0.25", "h * 0.33"], [0, "h * 0.33"], [0, "h * 0.66"], ["t * 0.25", "h * 0.66"], ["t * 0.25", "h * 0.86"], [z1, "h * 0.86"], [z1, "h"], [z0, "h"]],
     [[z0, 0], ["-t * 0.38", 0], ["-t * 0.38", "h * 0.1"], ["-t * 0.3", "h * 0.16", 0.004], ["-t * 0.3", "h * 0.24"], ["-t * 0.1", "h * 0.52", 0, "h * 0.05"], ["t * 0.26", "h * 0.72", 0, "-h * 0.03"], ["t * 0.4", "h * 0.86"], [z1, "h * 0.88"], [z1, "h"], [z0, "h"]]], (0.1, 0.04, 0.3), (0.09, 0.03, 0.25), rest="ceiling",
    pt_extra=(switch("led", "Fita de luz no topo", "Light strip on top", False),), light=([box("len", 0.004, 0.01, [0, "h - 0.001", "t / 2 - 0.012"], "lamp_strip", NEAR, when="led", hide="left right")], [dict(at=["-len / 2 + 0.5 + i", "h * 0.6", "t / 2 + 0.05"], lumens=250, kelvin=3000, count="led ? min(4, max(1, floor(len))) : 0")]))

if __name__ == "__main__":
    save(solid, curved, half, drywall, glazed, office, toilet, folding, slat, wains, bois, acoustic, stone, cobogo, gblock, niche, skirt, crown)
