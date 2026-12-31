"""build.structure, of our time and of old halls: grid shell, diagrid, turning tower, hammerbeam truss, bridge between towers, sails. Usage: python3 tools/families/structures_free.py"""
import math

from lib import *
from carving import num, plaque, raised, running
from parts import sg
from period import A_, B_, D, H, M, W, on
from walls_fine import STONE
from walls_new import METAL
from walls_world import WOOD as WOOD_
from roofs_free import GLASS, spun

# ------------------------------------------------------------------ grid shell
RX = lambda a: f"1 / max(abs(sin({a})) / (w / 2), abs(cos({a})) / (d / 2))"  # from the middle to the straight edge, in the direction a


def spot(u, v):
    """A knot of the net: u round the yard or across, v from the inner edge to the outer; as x, y, z for the form that is chosen."""
    a = f"(({u}) * 360 / na_)"
    r = f"(ri_ + ({RX(a)} - ri_) * ({v}) / nr_)"
    court = [f"{r} * sin({a})", f"ys_ + rise_ * pow(sin((0.16 + 0.84 * ({v}) / nr_) * 180), 0.9) * (0.8 + 0.2 * cos({a} * 2))", f"{r} * cos({a})"]
    mound = [f"w * (({u}) / na_ - 0.5)", f"ys_ + rise_ * sin(180 * ({u}) / na_) * (0.45 + 0.55 * sin(180 * ({v}) / nr_)) * (1 - tilt * 0.6 * ({v}) / nr_) ", f"d * (0.5 - ({v}) / nr_)"]
    return [f"form == 0 ? {c} : {m}" for c, m in zip(court, mound)]


IJ = dict(k_="i % (nr_ + 1)", j_="floor(i / (nr_ + 1))")
CELL = dict(k_="i % nr_", j_="floor(i / nr_)")
grid = recipe("gridshell", "Grid shell", M + "roofs of 12 to 100 m in triangles of 1.20 to 2.50 m, bars of 60 to 180 mm, panes of 24 to 36 mm with green edges, rising a sixth to a tenth of the span; edge beams that slide on the old cornice", ["w", "h", "d"],
    [W(20, 8, 90), D(16, 8, 70), H(6.5, 3, 24), choice("form", "Forma", "Form", "court", ("court", "Sobre um pátio com miolo redondo", "Over a court with a round middle"), ("mound", "Onda sobre um vão", "A swell over a span")), ratio("swell_", "Quanto sobe", "How far it swells", 0.42, 0.12, 0.8), ratio("inner", "Tamanho do miolo", "Size of the middle", 0.32, 0.12, 0.6) | {"when": "form == 0"}, ratio("tilt", "Queda para o fundo", "Fall to the back", 0.4) | {"when": "form == 1"}, length("cell", "Tamanho dos triângulos", "Size of the triangles", 1.9, 1.2, 4, step=0.1), switch("posts", "Colunas na borda", "Posts at the edge", True), METAL("painted_white", "Barras", "Bars"), GLASS("glass_tint")],
    [# three families of bars, panes in the triangles
     tube("rb_", [spot("j_", "k_"), spot("j_ + 1", "k_")], [0, 0, 0], "metal", ALL, let=IJ, count="na_ * (nr_ + 1)", around=5), tube("rb_", [spot("j_", "k_"), spot("j_", "k_ + 1")], [0, 0, 0], "metal", ALL, let=CELL, count="na_ * nr_", around=5), tube("rb_ * 0.9", [spot("j_", "k_"), spot("j_ + 1", "k_ + 1")], [0, 0, 0], "metal", MID, let=CELL, count="na_ * nr_", around=5), tube("rb_", [spot("na_", "i"), spot("na_", "i + 1")], [0, 0, 0], "metal", ALL, count="form == 1 ? nr_ : 0", around=5),
     *[sheet(0.02, [spot(a[0], a[1]), spot(b[0], b[1]), spot(c[0], c[1]), spot(f"({c[0]}) * 0.998 + ({a[0]}) * 0.002", f"({c[1]}) * 0.998 + ({a[1]}) * 0.002")][::-1], [0, "rb_ * 0.6", 0], "glass", ALL, let=CELL, count="na_ * nr_") for a, b, c in ((("j_", "k_"), ("j_ + 1", "k_"), ("j_ + 1", "k_ + 1")), (("j_", "k_"), ("j_ + 1", "k_ + 1"), ("j_", "k_ + 1")))],
     # the edges: a beam round the outside and round the middle, slim posts
     on("form == 0", [*[box("w + 0.3", 0.30, 0.30, [0, "ys_ + rise_ * 0.0 - 0.28 + yo_", f"({s}) * d / 2"], "metal", ALL, round=0.02) for s in (1, -1)], *[box(0.30, 0.30, "d + 0.3", [f"({s}) * w / 2", "ys_ - 0.28 + yo_", 0], "metal", ALL, round=0.02) for s in (1, -1)], tube(0.14, [[f"ri_ * {num(A_(a))}", f"ys_ + rise_ * 0.504 * (0.8 + 0.2 * {num(B_(2 * a))})", f"ri_ * {num(B_(a))}"] for a in range(0, 361, 15)], [0, 0, 0], "metal", ALL, around=8),
        on("posts", [cyl(0.10, "ys_ - 0.28 + yo_", ["(floor(i / np_) % 2 == 0 ? 1 : 0) * (i < 2 * np_ ? 1 : -1) * w / 2 + (floor(i / np_) % 2 == 0 ? 0 : 1) * w * (i % np_ / np_ - 0.5)", 0, "(floor(i / np_) % 2 == 0 ? 0 : 1) * (i < 2 * np_ ? 1 : -1) * d / 2 + (floor(i / np_) % 2 == 0 ? 1 : 0) * d * (i % np_ / np_ - 0.5)"], "metal", ALL, count="4 * np_"), cyl(0.11, "ys_ + rise_ * 0.504 * (0.8 + 0.2 * cos(i * 90))", ["ri_ * sin(i * 45)", 0, "ri_ * cos(i * 45)"], "metal", ALL, count=8)])]),
     on("form == 1", [*[box(0.26, 0.30, "d + 0.3", [f"({s}) * w / 2", "ys_ - 0.20", 0], "metal", ALL, round=0.02) for s in (1, -1)], cyl(0.10, "ys_ - 0.2", ["(i % 2 == 0 ? -1 : 1) * w / 2", 0, "d * (floor(i / 2) / np_ - 0.5)"], "metal", ALL, count="posts ? 2 * np_ + 2 : 0")])],
    dict(rise_="h * swell_ * 0.9", ys_="h - rise_ - 0.1", ri_="min(w, d) / 2 * inner", rb_="clamp(cell * 0.024, 0.03, 0.10)", yo_="0", cm_="max(cell, sqrt(w * d / 190))", na_="form == 0 ? 4 * max(4, min(12, round((w + d) / 2 / cm_ * 0.75))) : max(4, min(24, round(w * 1.1 / cm_)))", nr_="form == 0 ? max(2, min(10, round((min(w, d) / 2 - ri_) / cm_))) : max(3, min(20, round(d / cm_)))", np_="max(2, round(max(w, d) / 5))"), mount=0, over=0.35, loose=True, facts=[fact("panes", "Vidros", "Panes", "2 * na_ * nr_"), fact("floor", "Área coberta", "Covered floor", "w * d", "m2")])

# ------------------------------------------------------------------ diagrid
FACE = [("w", "d", 0, 1), ("d", "w", 90, 1), ("w", "d", 180, 1), ("d", "w", 270, 1)]


def on_face(k, x, y, out="0"):
    """A point on one of the four faces: x along it from its middle, y up, `out` past it."""
    wide, deep, a, _ = FACE[k]
    c, s = round(B_(a)), round(A_(a))
    z = f"({deep} / 2 + ({out}))"
    return [f"({x}) * {c} + {z} * {s}", y, f"{z} * {c} - ({x}) * {s}"]


diag = recipe("diagrid", "Diagrid frame", M + "triangles of 9 to 12 m by three to four storeys in steel cased to 60 to 90 cm, floors every 3.60 to 4.20 m, mullions every 1.20 to 1.50 m behind", ["w + size * 1.3", "h", "d + size * 1.3"],
    [W(24, 6, 70), D(18, 6, 70), H(33, 8, 220), length("tri", "Largura dos triângulos", "Width of the triangles", 8, 3, 16, step=0.5), count("levels_", "Andares por triângulo", "Storeys to a triangle", 3, 1, 6), length("floor_", "Pé-direito", "Storey height", 3.8, 3, 5, step=0.1), length("size", "Largura das barras", "Width of the bars", 0.65, 0.2, 1.2, step=0.05), switch("glazed", "Vidro e lajes", "Glass and floors", True), METAL("steel_satin", "Barras", "Bars"), GLASS("glass_smoke", "glazed"), METAL("alu_bronze", "Montantes", "Mullions", "frame", "glazed")],
    [box("w", "h", "d", [0, 0, 0], ["metal", "glass"], FAR, pick="glazed ? 1 : 0"), box("w + size", "size", "d + size", [0, "(h - size) * i / min(12, tiers_)", 0], "metal", FAR, count="min(12, tiers_) + 1"), box("size", "h", "size", [f"{sg} * w / 2", 0, "(i < 2 ? -1 : 1) * d / 2"], "metal", FAR, count=4), *[f_ for k in range(4) for wide, n in ((FACE[k][0], f"n{FACE[k][0]}_"),) for f_ in [
        # a zigzag on every tier: up and down in turn, and the other way round on the next
        bar("size / 2", [on_face(k, f"-{wide} / 2 + {wide} / {n} * (j_ + (i % 2 == 0 ? 0 : 1))", "th_ * r_", "size * 0.1"), on_face(k, f"-{wide} / 2 + {wide} / {n} * (j_ + 0.5)", "th_ * (r_ + 1)", "size * 0.1")], [0, 0, 0], "metal", MID, let=dict(q_=f"floor(i / 2)", j_=f"q_ % {n}", r_=f"floor(q_ / {n})"), count=f"2 * {n} * tiers_", when="r_ % 2 == 0" ), bar("size / 2", [on_face(k, f"-{wide} / 2 + {wide} / {n} * (j_ + 0.5)", "th_ * r_", "size * 0.1"), on_face(k, f"-{wide} / 2 + {wide} / {n} * (j_ + (i % 2 == 0 ? 0 : 1))", "th_ * (r_ + 1)", "size * 0.1")], [0, 0, 0], "metal", MID, let=dict(q_="floor(i / 2)", j_=f"q_ % {n}", r_=f"floor(q_ / {n})"), count=f"2 * {n} * tiers_", when="r_ % 2 == 1"),
        bar("size * 0.36", [on_face(k, f"-{wide} / 2", "min(h - size * 0.36, max(size * 0.36, th_ * i))", "size * 0.08"), on_face(k, f"{wide} / 2", "min(h - size * 0.36, max(size * 0.36, th_ * i))", "size * 0.08")], [0, 0, 0], "metal", MID, count="tiers_ + 1"),
        box("size * 1.7", "size * 1.3", "size * 1.08", [*[c if m != 1 else "clamp(th_ * r_ - size * 0.65, 0, h - size * 1.3)" for m, c in enumerate(on_face(k, f"-{wide} / 2 + {wide} / {n} * (j_ + (r_ % 2 == 0 ? 0 : 0.5))", "0", "size * 0.1"))]], "metal", MID, let=dict(r_=f"floor(i / ({n} + 1))", j_=f"i % ({n} + 1)"), count=f"({n} + 1) * (tiers_ + 1)", when=f"r_ % 2 == 0 || j_ < {n}", turn=[0, FACE[k][2], 0], round=0.03)]],
     on("glazed", [box("w - 1.1", "h - 0.3", "d - 1.1", [0, 0.1, 0], "glass", ALL), box("w - 1.3", 0.35, "d - 1.3", [0, "floor_ * (i + 1) - 0.35", 0], "concrete_fair", MID, count="nf_ - 1"), box("w - 0.98", 0.28, "d - 0.98", [0, "floor_ * (i + 1) - 0.32", 0], "frame", MID, count="nf_ - 1"), *[box(0.07, "h - 0.4", 0.14, [on_face(k, f"-({FACE[k][0]} - 1.1) / 2 + ({FACE[k][0]} - 1.1) * i / nm{FACE[k][0]}_", "0.1", "-0.52")[0], 0.1, on_face(k, f"-({FACE[k][0]} - 1.1) / 2 + ({FACE[k][0]} - 1.1) * i / nm{FACE[k][0]}_", "0.1", "-0.52")[2]], "frame", MID, count=f"nm{FACE[k][0]}_ + 1", turn=[0, FACE[k][2], 0]) for k in range(4)], box("w - 0.8", 0.4, "d - 0.8", [0, "h - 0.4", 0], "metal", ALL, round=0.03)])],
    dict(th0_="floor_ * levels_", tiers_="max(1, min(11, round(h / th0_)))", th_="h / tiers_", nw_="max(1, min(8, round(w / tri)))", nd_="max(1, min(8, round(d / tri)))", nf_="max(1, min(60, round(h / floor_)))", nmw_="max(2, min(44, round(w / 1.4)))", nmd_="max(2, min(44, round(d / 1.4)))"), mount=0, over="size * 0.6", facts=[fact("storeys", "Andares", "Storeys", "nf_")])

# ------------------------------------------------------------------ a tower that turns, thins and swells
tower = recipe("tower_shape", "Shaped tower body", M + "towers of 20 to 60 m across; blocks of 4 to 6 storeys parted by gaps of 1.50 to 2.50 m, 90 to 120 degrees of turn from foot to head, storeys of 3.40 to 4 m", ["max(w, d) * 1.05 * max(1, max(swell, 1 - 0.0))", "h", "max(w, d) * 1.05 * max(1, max(swell, 1 - 0.0))"],
    [W(20, 6, 60), D(20, 6, 60), H(92, 12, 320), number("twist", "Giro do pé ao topo", "Turn from foot to head", "angle", "deg", 90, 0, 360, 5), ratio("taper_", "Largura no topo", "Width at the head", 0.8, 0.3, 1.4), ratio("swell", "Largura no meio", "Width in the middle", 1.0, 0.7, 1.4), count("blocks", "Blocos", "Blocks", 6, 1, 24), choice("face", "Fachada", "Face", "windows", ("windows", "Janelas em fileiras", "Rows of windows"), ("bands", "Faixas de vidro", "Bands of glass")), switch("spine", "Espinha de aço por fora", "Steel spine outside", True), stuff("skin_", "Painéis", "Panels", "concrete_white_smooth", "metal wall concrete stone paint"), GLASS("glass_smoke", "face == 1"), METAL("steel_satin", "Aço", "Steel")],
    [# floor by floor: a slab of panels, a band of glass set back; each a little turned and scaled
    ],
    dict(nf_="1"), mount=0, over="w * 0.12 + 0.5", loose=True, facts=[fact("storeys", "Andares", "Storeys", "nf_")])
S_ = "(1 + (taper_ - 1) * q_ + (swell - (1 + taper_) / 2) * 4 * q_ * (1 - q_))"
corner_ = lambda k, o="0", r="w * 0.12": [[f"{sx_} * (w / 2 * s_ + ({o}))", f"{sz_} * (d / 2 * s_ + ({o}))", r] for sx_, sz_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
fl = dict(q_="(i + 0.5) / nf_", s_=S_, b_="floor(i / per_)", gap_="i % per_ == per_ - 1 && blocks > 1 ? 1 : 0")
spin = "-twist * (blocks > 1 ? (b_ + 0.5) / blocks * 0.8 + q_ * 0.2 : q_)"
flr = lambda h_, y, m, o, lv=MID, when=None, **k: prism(h_, corner_(0, o), [0, f"fh_ * i + {y} + ({h_}) / 2", 0], m, lv, count="nf_", let=fl, turn=["-90", spin, 0], when=when, **k)
tower["parts"] = flat_list([
    prism("0.6", [[f"{a} * w * 0.52", f"{b} * d * 0.52", "w * 0.12"] for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [0, 0.3, 0], "concrete_fair", ALL, turn=[-90, 0, 0]),
    flr("fh_ * 0.40", "0", "skin_", "0", when="face == 1 && !gap_"), flr("fh_ * 0.62", "fh_ * 0.39", "glass", "-0.18", when="face == 1 && !gap_"), flr("fh_ * 1.002", "0", "skin_", "0", when="face == 0 && !gap_"), flr("fh_ * 0.45", "0", "skin_", "0", when="gap_"), flr("fh_ * 0.56", "fh_ * 0.445", "window_dark", "-1.1", when="gap_"),
    prism("h / blocks", [[f"{a} * w / 2 * s_", f"{b} * d / 2 * s_"] for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [0, "h * (i + 0.5) / blocks", 0], "skin_", FAR, count="blocks > 1 ? blocks : 0", let=dict(q_="(i + 0.5) / blocks", s_=S_), turn=[-90, "-twist * q_", 0]), prism("h / 8", [[f"{a} * w / 2 * s_", f"{b} * d / 2 * s_"] for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [0, "h * (i + 0.5) / 8", 0], "skin_", FAR, count="blocks > 1 ? 0 : 8", let=dict(q_="(i + 0.5) / 8", s_=S_), turn=[-90, "-twist * q_", 0]),
    # windows in rows on the four faces, and on the panels between them thin joints
    *[box(f"{wd} * s_ * 0.76 / nw_ * 0.56", "fh_ * 0.46", 0.10, [f"({dp} / 2 * s_ + 0.0) * sin(t_) + {wd} * s_ * 0.76 * ((i % nw_ + 0.5) / nw_ - 0.5) * cos(t_)", "fh_ * (f_ + 0.30)", f"({dp} / 2 * s_ + 0.0) * cos(t_) - {wd} * s_ * 0.76 * ((i % nw_ + 0.5) / nw_ - 0.5) * sin(t_)"], "window_dark", MID, count="face == 0 ? nf_ * nw_ : 0", let=dict(f_="floor(i / nw_)", q_="(f_ + 0.5) / nf_", s_=S_, b_="floor(f_ / per_)", t_=f"{spin} + {90 * k}"), when="!(f_ % per_ == per_ - 1 && blocks > 1)", turn=[0, "t_", 0]) for k, (wd, dp) in enumerate((("w", "d"), ("d", "w"), ("w", "d"), ("d", "w")))],
    # a column of steel beyond one corner, struts to every block
    on("spine", [tube("w * 0.022", [pt0, pt1], [0, 0, 0], "metal", ALL, count="blocks", let=dict(j_="i", q_="(j_ + 0.5) / blocks", s_=S_, q2_="min(1, (j_ + 1.5) / blocks)", s2_="(1 + (taper_ - 1) * q2_ + (swell - (1 + taper_) / 2) * 4 * q2_ * (1 - q2_))", t0_="-twist * (j_ + 0.5) / blocks + 45", t1_="-twist * min(blocks, j_ + 1.5) / blocks + 45"), around=8) for pt0, pt1 in ((["rs_ * s_ * sin(t0_)", "j_ == 0 ? 0 : h * (j_ + 0.5) / blocks", "rs_ * s_ * cos(t0_)"], ["rs_ * s2_ * sin(t1_)", "h * min(blocks, j_ + 1.5) / blocks - (j_ + 1.5 > blocks ? 0.3 : 0)", "rs_ * s2_ * cos(t1_)"]),)] + [tube("w * 0.011", [["rs_ * s_ * sin(t0_)", "h * (j_ + 0.5) / blocks", "rs_ * s_ * cos(t0_)"], [f"rs_ * 0.80 * s_ * sin(t0_ + {o})", f"h * (j_ + {e}) / blocks", f"rs_ * 0.80 * s_ * cos(t0_ + {o})"]], [0, 0, 0], "metal", MID, count="blocks", let=dict(j_="i", q_="(j_ + 0.5) / blocks", s_=S_, t0_="-twist * (j_ + 0.5) / blocks + 45"), around=6) for o, e in ((-22, 0.15), (22, 0.15), (-22, 0.75), (22, 0.75))]), prism(0.5, [[f"{a} * w * 0.49 * taper_", f"{b} * d * 0.49 * taper_", "w * 0.1"] for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [0, "h - 0.25", 0], "metal", ALL, turn=["-90", "-twist", 0])])
tower["let"] = lets(nf_="max(blocks, min(100, round(h / 3.7)))", per_="blocks > 1 ? max(2, round(nf_ / blocks)) : 9999", fh_="(h - 0.4) / nf_", nw_="max(2, min(8, floor(280 / nf_)))", rs_="sqrt(w * w + d * d) / 2 * 0.98")
tower["box"] = ["2 * rs_ * max(1, max(swell, taper_))", "h", "2 * rs_ * max(1, max(swell, taper_))"]

# ------------------------------------------------------------------ hammerbeam truss
ZT = "-d / 2 + 0.2 + (d - 0.4) * i / max(1, nt_ - 1)"
SD = "(i % 2 == 0 ? -1 : 1)"
ZT2 = "-d / 2 + 0.2 + (d - 0.4) * floor(i / 2) / max(1, nt_ - 1)"
def rib(points, wide, deep, lv=ALL, m="wood", both=True, moulded=False):
    """A timber cut to a curve, in the plane of every truss, on both sides of the middle: a flat band of `deep` that follows the points (x, y), `wide` thick."""
    out = []
    for s in ((1, -1) if both else (1,)):
        pts = [[f"({s}) * ({x})", y, 0] for x, y in points]
        out.append(tube(f"({deep}) / 2", pts, [0, 0, ZT], m, lv, section="square", count="nt_") if not moulded else tube(f"({deep}) / 2", pts, [0, 0, ZT], m, lv, around=8, count="nt_"))
    return out


xw, hb = "w / 2", "w / 4"
hammer = recipe("truss_hammerbeam", "Hammerbeam truss", M + "spans of 6 to 21 m, trusses every 3 to 6 m, short beams a quarter of the span long standing on curved braces from corbels 2 to 6 m below, timbers of 25 to 60 cm, pitch of 45 to 60 degrees", ["w + 0.3", "yr_ + 0.5", "d"],
    [W(9, 4, 22), D(8, 1, 40), number("pitch", "Inclinação do telhado", "Pitch of the roof", "angle", "deg", 52, 35, 65, 1), length("bay", "Distância entre tesouras", "Distance between trusses", 3.6, 2, 7, step=0.1), length("drop", "Altura das mísulas até a viga", "From the corbels to the beam", 2.0, 0.8, 5, step=0.1), length("size", "Largura das peças", "Width of the timbers", 0.24, 0.12, 0.6, step=0.01), switch("tracery", "Montantes nos vãos", "Open panels", True), switch("cover", "Caibros e tábuas", "Rafters and boards", True), WOOD_("oak_smoked"), STONE("limestone", "Mísulas", "Corbels", "corbel_")],
    [# the corbel in the wall, a wall post, the short beam with its carved end, a post on it
     prism("size * 1.3", [[0, 0], ["size * 0.4", "size * 0.25"], ["size * 0.9", "size * 1.1", 0, "size * 0.1"], ["size * 1.5", "size * 1.5"], ["size * 1.5", "size * 1.9"], [0, "size * 1.9"]], [f"{SD} * w / 2", "0", ZT2], "corbel_", MID, count="2 * nt_", turn=[0, "i % 2 == 0 ? 0 : 180", 0], round=0.02), box("size", "yh_ - size * 1.9", "size", [f"{SD} * (w / 2 - size * 0.62)", "size * 1.9", ZT2], "wood", ALL, count="2 * nt_", round=0.012, grain="y"), box("w / 4 + size * 0.2", "size * 1.2", "size", [f"{SD} * (w / 2 - w / 8 - size * 0.1)", "yh_", ZT2], "wood", ALL, count="2 * nt_", round=0.014), *[plaque("size * 0.9", "size * 1.1", [f"({s}) * (w / 4 - size * 0.202)", "yh_ + size * 0.6", ZT], "gilt_leaf", "shield", turn=[0, -90 * s, 0], count="nt_", lv=NEAR) for s in (1, -1)], *[{**p, "count": "2 * nt_"} for p in raised("size * 1.0", "size * 1.2", [f"{SD} * (w / 4 + size * 0.35)", "yh_ + size * 0.6", f"{ZT2} + size * 0.505"], "wood", "rosette", "0", layers=1, lv=NEAR)[:1]],
     box("size * 0.9", "yp_ - yh_ - size * 1.2", "size * 0.9", [f"{SD} * (w / 4 + size * 0.15)", "yh_ + size * 1.2", ZT2], "wood", ALL, count="2 * nt_", round=0.012, grain="y"),
     # principals along the slopes, the collar, a post to the ridge
     *[bar("size * 0.55", [[f"({s}) * (w / 2 - 0.02)", "yh_ + size * 1.2", 0], [0, "yr_", 0]], [0, 0, ZT], "wood", ALL, count="nt_") for s in (1, -1)], box("w / 2 * (yr_ - yc_) / (yr_ - yh_ - size * 1.2) * 2", "size * 1.1", "size * 0.95", [0, "yc_", ZT], "wood", ALL, count="nt_", round=0.014), box("size * 0.7", "yr_ - yc_ - size * 1.4", "size * 0.7", [0, "yc_ + size * 1.1", ZT], "wood", ALL, count="nt_", round=0.01, grain="y"),
     # the curved braces: under the beam, from its end up to the collar, and the great arch across all
     *[tube("size * 0.34", [[f"({s}) * (w / 2 - size * 1.1 - (w / 4 - size * 1.3) * {num(1 - B_(a))})", f"size * 2.2 + (yh_ - size * 2.3) * {num(A_(a))}", 0] for a in range(0, 91, 15)], [0, 0, ZT], "wood", MID, count="nt_", section="square") for s in (1, -1)], *[tube("size * 0.34", [[f"({s}) * (w / 4 - size * 0.4) * {num(B_(a))}", f"yh_ + size * 1.5 + (yc_ - yh_ - size * 1.6) * {num(A_(a) ** 0.92)}", 0] for a in range(0, 91, 10)], [0, 0, ZT], "wood", MID, count="nt_", section="square") for s in (1, -1)], *[tube("size * 0.15", [[f"({s}) * (w / 2 - size * 1.2) * {num(B_(a))}", f"size * 2.0 + (yc_ - size * 2.1) * {num(A_(a) ** 0.90)}", 0] for a in range(0, 91, 9)], [0, 0, f"{ZT} + ({q}) * size * 0.42"], "wood", MID, count="nt_", around=7) for s in (1, -1) for q in (1, -1)],
     # thin uprights between the post, the slope and the collar
     on("tracery", [box("size * 0.22", "max(0.02, min(yc_, yh_ + size * 1.2 + (w / 2 - xk_) * tan(pitch) - size * 0.7) - yh_ - size * 1.2)", "size * 0.40", ["(i % 2 == 0 ? -1 : 1) * xk_", "yh_ + size * 1.2", "-d / 2 + 0.2 + (d - 0.4) * floor(i / (2 * nu_)) / max(1, nt_ - 1)"], "wood", NEAR, count="2 * nu_ * nt_", let=dict(xk_="w / 4 + size * 0.7 + (w / 4 - size * 1.5) * (floor(i / 2) % nu_ + 0.6) / nu_"), round=0.006, grain="y"), box("size * 0.22", "max(0.02, (yr_ - yc_ - size * 1.1) * (1 - abs(xk_) / wc_) - size * 0.4)", "size * 0.40", ["xk_", "yc_ + size * 1.1", "-d / 2 + 0.2 + (d - 0.4) * floor(i / nv_) / max(1, nt_ - 1)"], "wood", NEAR, count="nv_ * nt_", let=dict(xk_="wc_ * 0.86 * (2 * (i % nv_ + 0.5) / nv_ - 1)"), round=0.006, grain="y")]),
     # purlins, rafters and boards over all
     *[bar("size * 0.38", [[f"({s}) * (w / 2 - (w / 2) * {q})", f"yh_ + size * 1.2 + (yr_ - yh_ - size * 1.2) * {q} + size * 0.45", "-d / 2"], [f"({s}) * (w / 2 - (w / 2) * {q})", f"yh_ + size * 1.2 + (yr_ - yh_ - size * 1.2) * {q} + size * 0.45", "d / 2"]], [0, 0, 0], "wood", ALL) for s in (1, -1) for q in (0.04, 0.36, 0.68)], bar("size * 0.40", [[0, "yr_ + size * 0.4", "-d / 2"], [0, "yr_ + size * 0.4", "d / 2"]], [0, 0, 0], "wood", ALL),
     on("cover", [*[bar(0.045, [[f"({s}) * (w / 2 + 0.08)", "yh_ + size * 1.2 + size * 0.85 - 0.08 * tan(pitch)", 0], [0, "yr_ + size * 0.85", 0]], [0, 0, "-d / 2 + 0.05 + (d - 0.1) * i / nr_"], "wood", MID, count="nr_ + 1") for s in (1, -1)], *[sheet(0.03, [[f"({s}) * (w / 2 + 0.12)", "yh_ + size * 2.05 + 0.05 - 0.12 * tan(pitch)", f"({s}) * d / 2"], [f"({s}) * (w / 2 + 0.12)", "yh_ + size * 2.05 + 0.05 - 0.12 * tan(pitch)", f"-({s}) * d / 2"], [0, "yr_ + size * 0.85 + 0.05", f"-({s}) * d / 2"], [0, "yr_ + size * 0.85 + 0.05", f"({s}) * d / 2"]], [0, 0, 0], "wood", ALL) for s in (1, -1)]])],
    dict(nt_="max(1, round(d / bay) + (d > bay * 0.7 ? 1 : 0))", yh_="drop + size * 1.0", yr_="yh_ + size * 1.2 + w / 2 * tan(pitch)", yp_="yh_ + size * 1.2 + w / 4 * tan(pitch) - size * 0.5", yc_="yh_ + size * 1.2 + (yr_ - yh_ - size * 1.2) * 0.56", wc_="w / 2 * 0.44", nu_="max(2, round(w / 4 / 0.34))", nv_="max(3, round(w * 0.44 / 0.34))", nr_="max(1, round(d / 0.45))"), mount=2.6, fixed="y", over=0.45, loose=True, facts=[fact("clear", "Altura livre no meio", "Clear height in the middle", "yc_", "m")])

# ------------------------------------------------------------------ a bridge between two towers
bridge = recipe("sky_bridge", "Bridge between towers", M + "bridges of 20 to 60 m by 3 to 5 m, one or two floors of 3.50 to 4.20 m, trusses in the walls with bays of 3 to 5 m, legs from a ball joint 20 to 40 m below, bearings that let each end slide 10 to 25 cm", ["w", "h", "d"],
    [W(28, 6, 80), D(4.2, 2.4, 9), count("floors_", "Andares", "Floors", 2, 1, 3), length("fh_", "Pé-direito", "Storey height", 3.8, 2.8, 5, step=0.1), length("bay", "Módulo da treliça", "Bay of the truss", 3.5, 2, 6, step=0.1), switch("legs", "Pernas inclinadas", "Slanting legs", True), length("down", "Altura das pernas", "Height of the legs", 9, 3, 40, step=0.5, when="legs"), switch("lit", "Luz no teto", "Ceiling lights", True), METAL("alu_white", "Estrutura", "Frame"), GLASS("glass_tint"), METAL("steel_satin", "Painéis", "Panels", "panel_"), stuff("floor_", "Piso", "Floor", "granite_grey", "stone wood carpet concrete tile")],
    [# floors with their edges, a roof, joints at both ends
     box("w", 0.34, "d", [0, "yb_ + fh_ * i", 0], "panel_", ALL, count="floors_", round=0.02), box("w - 0.2", 0.02, "d - 0.4", [0, "yb_ + fh_ * i + 0.335", 0], "floor_", ALL, count="floors_"), box("w", 0.40, "d + 0.16", [0, "yb_ + fh_ * floors_", 0], "panel_", ALL, round=0.03), cyl(0.0001 + 0.16, "w * 0.86", ["0", "yb_ + fh_ * floors_ + 0.40 - w * 0.43", 0], "panel_", MID, turn=[0, 0, 90]), *[f_ for s in (1, -1) for f_ in [*[box(0.18, "fh_ * floors_ + 0.5", 0.14, [f"({s}) * (w / 2 - 0.35)", "yb_ - 0.06", f"({q}) * (d / 2 + 0.04)"], "gasket", MID) for q in (1, -1)], *[box(0.18, 0.10, "d + 0.22", [f"({s}) * (w / 2 - 0.35)", y, 0], "gasket", MID) for y in ("yb_ - 0.06", "yb_ + fh_ * floors_ + 0.36")]]],
     # the walls: posts, slanting bars, glass before them with thin mullions, handrails
     *[f_ for s in (1, -1) for f_ in [box(0.20, "fh_ * floors_", 0.20, ["-w / 2 + 0.6 + (w - 1.2) * i / nb_", "yb_ + 0.2", f"({s}) * (d / 2 - 0.30)"], "metal", ALL, count="nb_ + 1", round=0.01), bar(0.08, [["-w / 2 + 0.6 + (w - 1.2) * (j_ + (i % 2 == 0 ? 0 : 1)) / nb_", "yb_ + fh_ * f_ + 0.34", f"({s}) * (d / 2 - 0.30)"], ["-w / 2 + 0.6 + (w - 1.2) * (j_ + 0.5) / nb_", "yb_ + fh_ * (f_ + 1)", f"({s}) * (d / 2 - 0.30)"]], [0, 0, 0], "metal", ALL, count="2 * nb_ * floors_", let=dict(f_="floor(i / (2 * nb_))", j_="floor(i / 2) % nb_")), box("w - 0.5", "fh_ - 0.34", 0.02, [0, "yb_ + fh_ * i + 0.34", f"({s}) * (d / 2 - 0.06)"], "glass", ALL, count="floors_", hide="left right top bottom"), box(0.05, "fh_ - 0.34", 0.09, ["-w / 2 + 0.3 + (w - 0.6) * (i % (nm_ + 1)) / nm_", "yb_ + fh_ * floor(i / (nm_ + 1)) + 0.34", f"({s}) * (d / 2 - 0.06)"], "metal", MID, count="(nm_ + 1) * floors_"), box("w - 0.5", 0.05, 0.08, [0, "yb_ + fh_ * floor(i / 2) + 0.34 + (i % 2 == 0 ? 1.0 : fh_ * 0.68)", f"({s}) * (d / 2 - 0.06)"], "metal", MID, count="2 * floors_"), cyl(0.022, "w - 1.6", [0, "yb_ + fh_ * i + 1.30 - (w - 1.6) / 2", f"({s}) * (d / 2 - 0.50)"], "steel_satin", MID, count="floors_", turn=[0, 0, 90]), bar(0.012, [[0, 0, 0], [0, 0.05, f"({s}) * 0.16"]], ["-w / 2 + 0.9 + (w - 1.8) * (i % (nb_ + 1)) / nb_", "yb_ + fh_ * floor(i / (nb_ + 1)) + 1.24", f"({s}) * (d / 2 - 0.50)"], "steel_satin", NEAR, count="(nb_ + 1) * floors_")]],
     # ceiling: a round duct along the middle, lines of light
     cyl(0.20, "w - 2", [0, "yb_ + fh_ * (i + 1) - 0.32 - (w - 2) / 2", 0], "galvanised", MID, count="floors_", turn=[0, 0, 90]), box("w - 2", 0.04, 0.10, [0, "yb_ + fh_ * (floor(i / 2) + 1) - 0.06", "(i % 2 == 0 ? -1 : 1) * d * 0.22"], ["lamp_strip", "plastic_white"], MID, pick="lit ? 0 : 1", count="2 * floors_"),
     # legs that lean from a ball joint on the tower to the middle of the bridge
     on("legs", [tube(0.32, [[f"({s}) * (w / 2 - 0.1)", 0.5, 0], [f"({s}) * w * 0.12", "yb_ - 0.15", 0]], [0, 0, f"({q}) * d * 0.30"], "metal", ALL, around=14) for s in (1, -1) for q in (1, -1)] + [ball(0.55, [f"({s}) * (w / 2 - 0.1)", 0.5, f"({q}) * d * 0.30"], "steel_satin", ALL) for s in (1, -1) for q in (1, -1)] + [box(0.5, 1.0, "d * 0.6 + 1.2", [f"({s}) * (w / 2 + 0.22)", 0, 0], "panel_", ALL, round=0.03) for s in (1, -1)] + [box(1.4, 0.30, "d * 0.8", [f"({s}) * w * 0.12", "yb_ - 0.28", 0], "metal", ALL, round=0.03) for s in (1, -1)])],
    dict(yb_="legs ? down : 0.06", h="yb_ + fh_ * floors_ + 0.56", nb_="max(2, round((w - 1.2) / bay))", nm_="max(3, min(60, round(w / 1.3)))"), mount=0, fixed="y", over=0.5, loose=True, lights=[dict(at=["-w / 2 + w * (i + 0.5) / 4", "yb_ + fh_ - 0.3", 0], lumens=2200, kelvin=4000, count=4, when="lit")], anchors=[anchor("walk", "walk", [0, "yb_ + 0.36", 0], 90)], facts=[fact("floor", "Área de piso", "Floor area", "w * d * floors_", "m2")])

# ------------------------------------------------------------------ sails
def sail_net(side, rows=6, cols=6):
    """Half a sail: ribs that fan out from its foot, `side` of the middle, up to the ridge; every rib lies on one ball."""
    out = []
    for r in range(rows + 1):  # along a rib, from the foot to the ridge
        t = r / rows
        for c in range(cols + 1):  # from the mouth to the heel of the ridge
            q = c / cols
            # the ridge: from the tip over the mouth, back and down
            gy, gz = f"(hs_ * {num(math.cos(math.radians(72 * q)) ** 0.75)})", f"(ds_ * ({num(0.52 - 0.06 * q)} - {num(1.02 * math.sin(math.radians(90 * q)))}))"
            swell = math.sin(math.pi * t)
            out.append([f"({side}) * w / 2 * k_ * ({num((1 - t) * (1 - 0.10 * q))} + {num(0.20 * swell)})", f"{gy} * {num(t)} + hs_ * {num(0.16 * swell * (1 - 0.4 * q))}", f"zc_ + ds_ * {num(0.10 * (1 - t))} + {gz} * {num(t ** 1.1 if t else 0)}"])
    return out


SL = dict(k_="1 - fall * i", hs_="h * k_", ds_="d / (0.45 + 0.62 * sails) * k_ * 1.0", zc_="d / 2 - d / (0.45 + 0.62 * sails) * (0.52 + 0.62 * i)")
flipped = lambda net, cols=6: [net[r * (cols + 1) + cols - c] for r in range(len(net) // (cols + 1)) for c in range(cols + 1)]
sails = recipe("roof_shell_sail", "Sail roof", M + "sails of 12 to 50 m cut from one ball of 75 m radius, ribs of concrete that fan from two feet, tiles of 12 cm in lids of 2.30 m, glass hung in the mouths in bays of 1.20 to 2.40 m", ["w", "h", "d"],
    [W(16, 5, 60), D(26, 6, 90), H(13, 4, 60), count("sails", "Velas", "Sails", 3, 1, 5), ratio("fall", "Quanto cada vela diminui", "How much each is smaller", 0.16, 0, 0.19), switch("glazed", "Vidro nas bocas", "Glass in the mouths", True), stuff("skin_", "Revestimento", "Skin", "glaze_ivory", "ceramic tile wall concrete metal paint azulejo"), stuff("rib_", "Nervuras e bordas", "Ribs and edges", "concrete_white_smooth", "wall concrete paint metal"), GLASS("glass_smoke", "glazed"), METAL("alu_bronze", "Montantes", "Mullions", "frame", "glazed")],
    [*[shell(7, sail_net(s) if s < 0 else flipped(sail_net(s)), 0.30, [0, 0, 0], "skin_", ALL, count="sails", let=SL, steps=2) for s in (1, -1)],
     # the edge of the mouth, the ridge, joints that fan out
     *[tube("0.22", sail_net(s)[0::7], [0, 0, 0], "rib_", ALL, count="sails", let=SL, around=8, bend=1.0) for s in (1, -1)], tube("0.16", sail_net(1)[42:], [0, 0.05, 0], "rib_", ALL, count="sails", let=SL, around=8), *[tube("0.03", [[x, f"{y} + 0.12", z] for x, y, z in sail_net(s, 8, 12)[c::13]], [f"({s}) * 0.10", 0, 0], "steel_gap", NEAR, count="sails", let=SL, around=4) for s in (1, -1) for c in (2, 4, 6, 8, 10)], *[tube("0.03", [[x, f"{y} + 0.12", z] for x, y, z in sail_net(s, 8, 12)[r * 13: r * 13 + 13]], [f"({s}) * 0.10", 0, 0], "steel_gap", NEAR, count="sails", let=SL, around=4) for s in (1, -1) for r in (3, 5)],
     spun([["min(0.9, w * 0.055)", 0], ["min(0.8, w * 0.05)", "min(0.5, h * 0.04)"], ["min(0.45, w * 0.028)", "min(0.7, h * 0.06)"]], ["(floor(i / 2) * 0 + (i % 2 == 0 ? -1 : 1)) * w / 2 * kk_", 0, "d / 2 - d / (0.45 + 0.62 * sails) * (0.52 + 0.62 * floor(i / 2)) + d / (0.45 + 0.62 * sails) * kk_ * 0.10"], "rib_", MID, 12, count="2 * sails", let=dict(kk_="1 - fall * floor(i / 2)")),
     # glass hung in every mouth a little back, mullions, a dark hall within
     on("glazed", [shell(9, [[f"({x}) * 0.95 * {num(1)}", y, f"{z} - 0.35 - ds_ * 0.05 * {num(1 - v)}"] for v in (0.0, 0.5, 1.0) for x, y, z in [[f"(w / 2 * k_ * {num(2 * u - 1)})", f"{num(v)} * hs_ * {num(max(0.02, (1 - abs(2 * u - 1) ** 1.35)))}", f"zc_ + ds_ * ({num(0.10 * abs(2 * u - 1))} + {num(0.52 * v * (1 - abs(2 * u - 1)))})"] for u in [c / 8 for c in range(9)]]], 0.02, [0, 0, 0], "glass", ALL, count="sails", let=SL, steps=2), *[bar(0.06, [[f"w / 2 * k_ * 0.95 * {num(x)}", 0.02, f"zc_ + ds_ * {num(0.10 * abs(x))} - 0.35 - ds_ * 0.05"], [f"w / 2 * k_ * 0.95 * {num(x)}", f"hs_ * {num(1 - abs(x) ** 1.35)}", f"zc_ + ds_ * ({num(0.10 * abs(x))} + {num(0.52 * (1 - abs(x)))}) - 0.35"]], [0, 0, 0], "frame", MID, count="sails", let=SL) for x in (-0.75, -0.6, -0.45, -0.3, -0.15, 0, 0.15, 0.3, 0.45, 0.6, 0.75)]])],
    None, mount=0, over="max(w, d) * 0.14 + 0.2", loose=True, facts=[fact("floor", "Área coberta", "Covered floor", "w * d * 0.62", "m2")])

if __name__ == "__main__":
    save(grid, diag, tower, hammer, bridge, sails)
