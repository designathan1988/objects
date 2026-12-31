"""Statues, colossal figures, carved poles and rain spouts, each measured on a real work of a free licence (tools/sculpt.py). Usage: python3 tools/families/figures.py"""
from lib import *
from parts import sg
from period import H, M, W, on
from sculpted import by, deep_of, measured, source_of, wide_of
from walls_fine import STONE
from walls_world import WOOD


def standing(names, size, y, m="stone", param="form", first=0, **k):
    """One of several measured bodies, whichever the choice says, `size` high on the height y."""
    return [p for n, name in enumerate(names) for p in measured(name, size, [0, y, 0], m, when=f"{param} == {n + first}", **k)]


def plinth(wide, deep, tall, m="second", when=None):
    """A pedestal laid of blocks about 1.20 m long: a foot, a course or more of blocks, a cap. The larger, the more blocks."""
    block = ["(({w}) / nx_ - 0.008)", "((({t}) * 0.76) / ny_ - 0.006)", "(({d}) / nz_ - 0.008)"]
    f = lambda s: s.format(w=wide, t=tall, d=deep)
    ring_ = "i % nx_ == 0 || i % nx_ == nx_ - 1 || floor(i / nx_) % nz_ == 0 || floor(i / nx_) % nz_ == nz_ - 1"
    return [box(f"({wide}) + ({tall}) * 0.16", f"({tall}) * 0.12", f"({deep}) + ({tall}) * 0.16", [0, 0, 0], m, ALL, round=0.012, when=when), box(*map(f, block), [f"-({wide}) / 2 + ({wide}) * (i % nx_ + 0.5) / nx_", f"({tall}) * 0.12 + ({tall}) * 0.76 * floor(i / (nx_ * nz_)) / ny_", f"-({deep}) / 2 + ({deep}) * (floor(i / nx_) % nz_ + 0.5) / nz_"], m, MID, count="min(400, nx_ * nz_ * ny_)", round=0.012, when=f"({ring_})" + (f" && ({when})" if when else "")), box(f"({wide}) - 0.03", f"({tall}) * 0.78", f"({deep}) - 0.03", [0, f"({tall}) * 0.11", 0], m, ALL, when=when),
            box(f"({wide}) + ({tall}) * 0.08", f"({tall}) * 0.05", f"({deep}) + ({tall}) * 0.08", [0, f"({tall}) * 0.87", 0], m, MID, round=0.01, when=when), box(f"({wide}) + ({tall}) * 0.16", f"({tall}) * 0.08", f"({deep}) + ({tall}) * 0.16", [0, f"({tall}) * 0.92", 0], m, ALL, round=0.014, when=when)]


def blocks(wide, deep, tall):
    """How many blocks the pedestal is laid of."""
    return dict(nx_=f"max(1, round(({wide}) / 1.2))", nz_=f"max(1, round(({deep}) / 1.2))", ny_=f"max(1, round((({tall}) - 0.24) / 0.7))")


# ------------------------------------------------------------------ colossus
C_ = ("ramesses_seated", "ramesses_bust", "buddha_standing", "sphinx")
co = recipe("colossus", "Colossal figure", M + "seated figures of 3 to 20 m, broken busts of 2.70 m lying where they fell, standing ones of 5 to 38 m. Measured on: " + source_of(*C_), ["wb_ + bh_ * 0.17", "h", "db_ + bh_ * 0.17"],
    [H(7, 1.5, 24), choice("form", "Figura", "Figure", "seated", ("seated", "Faraó sentado", "Seated pharaoh"), ("bust", "Busto de faraó", "Bust of a pharaoh"), ("standing", "Figura de manto, de pé", "Standing figure in a mantle"), ("sphinx", "Esfinge alada", "Winged sphinx")), length("base", "Altura do pedestal", "Height of the pedestal", 0.9, 0.3, 4, axis="y"), STONE("sandstone_light"), STONE("limestone", "Pedestal", "Pedestal", "second")],
    [standing(C_, "f_", "bh_ - f_ * 0.004"), plinth("wb_", "db_", "bh_")],
    dict(bh_="min(base, h * 0.4)", f_="h - bh_", wb_=f"f_ * {by('form', [wide_of(n) for n in C_])}", db_=f"f_ * {by('form', [deep_of(n) for n in C_])}", **blocks("wb_", "db_", "bh_")), mount=0, fixed="xz", over="h * 0.02 + 0.05", loose=True, facts=[fact("figure", "Altura da figura", "Height of the figure", "f_", "m")])

# ------------------------------------------------------------------ statues on a pedestal
def statue_of(id, en, sizes, figures, tall, stone="marble_ivory"):
    """Statues of one kind on a pedestal: `figures` [(measured body, id of the choice, name in Portuguese, name in English)]."""
    names = [f[0] for f in figures]
    return recipe(id, en, M + sizes + ". Measured on: " + source_of(*names), ["wb_ + bh_ * 0.17", "h", "db_ + bh_ * 0.17"],
        [H(*tall, "Altura total", "Overall height"), choice("form", "Figura", "Figure", figures[0][1], *[f[1:] for f in figures]), length("ph", "Altura do pedestal", "Height of the pedestal", 1.2, 0.25, 4, axis="y"), number("face_", "Virada no pedestal", "Turn on the pedestal", "angle", "deg", 0, -180, 180, 15), stuff("stone", "Figura", "Figure", stone, "stone masonry metal paint wood"), STONE("granite_grey", "Pedestal", "Pedestal", "second")],
        [standing(names, "f_", "bh_ - f_ * 0.004", turn=[0, "face_", 0]), plinth("wb_", "db_", "bh_")],
        dict(bh_="min(ph, h * 0.55)", f_="h - bh_", wf_=f"f_ * {by('form', [wide_of(n) for n in names])}", df_=f"f_ * {by('form', [deep_of(n) for n in names])}", wb_="abs(cos(face_)) * wf_ + abs(sin(face_)) * df_", db_="abs(cos(face_)) * df_ + abs(sin(face_)) * wf_", **blocks("wb_", "db_", "bh_")),
        fixed="xz", loose=True, over="h * 0.02 + 0.05", anchors=[anchor("look", "stand", [0, 0, "db_ / 2 + bh_ * 0.1 + 0.9"], 180)], facts=[fact("piece", "Altura da figura", "Height of the figure", "f_", "m")])


statue = statue_of("statue", "Statue", "figures of 1.50 to 3.50 m on pedestals of 60 cm to 4 m; garden pieces of 60 cm to 1.60 m", [("angel", "angel", "Anjo", "Angel"), ("venus", "venus", "Vênus", "Venus"), ("saint", "saint", "Santa", "Saint"), ("our_lady", "lady", "Nossa Senhora", "Our Lady"), ("pieta", "pieta", "Pietà", "Pietà"), ("aztec_figure", "aztec", "Figura asteca", "Aztec figure")], (3.2, 0.8, 9))
beasts = statue_of("statue_beast", "Animal statue", "lions and eagles of 80 cm to 3 m on pedestals of 50 cm to 3 m, in pairs at gates and stairs", [("lion_shield", "lion", "Leão com escudo", "Lion with a shield"), ("lion_seated", "sitting_lion", "Leão sentado", "Seated lion"), ("eagle", "eagle", "Águia", "Eagle"), ("guardian_lion", "guardian", "Leão guardião chinês", "Chinese guardian lion"), ("sphinx", "sphinx", "Esfinge", "Sphinx")], (2.4, 0.6, 7), "limestone")
riders = statue_of("statue_rider", "Equestrian statue", "riders one and a half times life size, 3 to 5 m high, on pedestals of 2 to 6 m", [("rider", "rider", "Cavaleiro", "Rider"), ("horse_tamer", "tamer", "Domador e cavalo", "Horse and tamer"), ("mounted_knight", "knight", "Cavaleiro de armadura", "Knight in armour")], (5.4, 1.2, 12), "bronze_rubbed")

# ------------------------------------------------------------------ totem pole
totem = recipe("totem_pole", "Totem pole", M + "poles of 3 to 25 m cut from one cedar, 60 cm to 1.50 m across, their creatures one on another, the topmost often with its wings spread. Measured on: " + source_of("thunderbird_pole", "haida_section"), [f"max(form == 0 ? f_ * {wide_of('thunderbird_pole')} : sh_ * {wide_of('haida_section')}, form == 0 ? w * 1.3 : 0)", "h", f"max(f_ * {deep_of('thunderbird_pole')} * (form == 0 ? 1 : 0), sh_ * 1.04)"],
    [H(6.4, 1.6, 22), W(0.95, 0.4, 1.8, "Diâmetro do tronco", "Diameter of the trunk") | {"when": "form == 1"}, choice("form", "Entalhe", "Carving", "bird", ("bird", "Pássaro-trovão, urso e peixe", "Thunderbird, bear and fish"), ("beaver", "Castores empilhados", "Beavers one on another")), WOOD("weathered", "Cedro", "Cedar"), STONE("limestone_grey", "Base", "Base", "second")],
    [measured("thunderbird_pole", "f_", [0, 0.13, 0], "wood", when="form == 0"), *[{**p, "at": [0, "0.13 + sh_ * i", 0], "count": "many_"} for p in measured("haida_section", "sh_ * 1.012", [0, 0, 0], "wood", when="form == 1")], cyl("sh_ * 0.30", "f_ - 0.06", [0, 0.13, "-sh_ * 0.21"], "wood", ALL, when="form == 1", top="sh_ * 0.29"), lathe([["sh_ * 0.31", 0], ["sh_ * 0.33", "0.03"], ["sh_ * 0.28", "0.10"], [0, "0.11"]], [0, "h - 0.12", "-sh_ * 0.17"], "wood", ALL, when="form == 1"), box("form == 0 ? w * 1.3 : sh_ * 0.8", 0.14, "form == 0 ? w * 1.3 : sh_ * 1.0", [0, 0, 0], "second", ALL, round=0.03)],
    dict(f_="h - 0.13 - (form == 1 ? 0.06 : 0)", many_=f"max(1, min(6, round(f_ / (w / {wide_of('haida_section')}))))", sh_="f_ / many_"), mount=0, fixed="z", over="w * 0.3 + 0.1", loose=True, facts=[fact("creatures", "Figuras", "Creatures", "form == 0 ? 3 : many_")])

# ------------------------------------------------------------------ gargoyle
G_ = ("spout_beast", "crouching_beast", "chimera", "griffin")
back = lambda n: round(-min(0, __import__("sculpted").reach_of(n)[2]), 3)
garg = recipe("gargoyle", "Gargoyle", M + "spouts that throw the rain 0.60 to 2.00 m clear of the wall; crouching beasts of 60 cm to 1.50 m on their corbels. Measured on: " + source_of(*G_), [f"max(f_ * {by('beast', [wide_of(n) for n in G_])}, f_ * 0.7)", "h", "dz_"],
    [H(0.75, 0.35, 2.4), choice("beast", "Criatura", "Creature", "spout", ("spout", "Bica alada", "Winged spout"), ("crouching", "Fera agachada", "Crouching beast"), ("chimera", "Quimera sentada", "Seated chimera"), ("griffin", "Grifo com escudo", "Griffin with a shield")), switch("rain", "Jorrando água", "Spouting water", False, "beast == 0"), STONE("limestone_grey")],
    [p for n, name in enumerate(G_) for p in measured(name, "f_", [0, "cb_", f"-dz_ / 2 + f_ * {back(name)} + {0.02 if n == 0 else 0.0}"], "stone", when=f"beast == {n}")] + [
     # the block the spout grows from, or the corbel the others sit on
     box("f_ * 0.62", "f_ * 0.62", 0.10, [0, "f_ * 0.22", "-dz_ / 2 + 0.05"], "stone", ALL, round=0.012, when="beast == 0"), *[box(f"f_ * {a}", f"cb_ * {t}", f"dz_ * {q}", [0, f"cb_ * {y}", f"-dz_ / 2 + dz_ * {q / 2}"], "stone", ALL if k != 1 else MID, round=0.012, when="beast > 0") for k, (a, t, y, q) in enumerate(((0.70, 0.26, 0.74, 0.98), (0.62, 0.24, 0.50, 0.80), (0.52, 0.26, 0.25, 0.58), (0.40, 0.26, 0.0, 0.34)))],
     on("beast == 0 && rain", [tube("f_ * 0.045", [[0, f"cb_ + f_ * {y}", f"dz_ / 2 - f_ * 0.10 + f_ * {z}"] for y, z in ((0.17, 0.0), (0.14, 0.22), (0.02, 0.48), (-0.20, 0.70))], [0, 0, 0], "water", MID, around=8)])],
    dict(cb_="beast == 0 ? 0 : h * 0.22", f_="h - cb_", dz_=f"f_ * {by('beast', [deep_of(n) for n in G_])} + 0.02"), mount=3.2, fixed="xz", over="f_ * 0.8", loose=True, facts=[fact("clear", "Distância da parede", "Clear of the wall", "dz_", "m")])

if __name__ == "__main__":
    save(co, statue, beasts, riders, totem, garg)
