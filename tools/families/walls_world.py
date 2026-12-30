"""build.walls, of other lands and times. Each was drawn from photographs (tools/photos.py). Usage: python3 tools/make.py walls_world.py"""
from lib import *

M = "Usual sizes: "
H = lambda d=2.7, lo=1, hi=6: length("h", "Altura", "Height", d, lo, hi, "y")
T = lambda d, lo, hi, pt="Espessura", en="Thickness": length("t", pt, en, d, lo, hi)
WOOD = lambda d, pt="Madeira", en="Wood", id="wood", when=None: stuff(id, pt, en, d, "wood paint", when)
WALL = lambda d, pt, en, id="infill", when=None: stuff(id, pt, en, d, "wall masonry plaster stone earth", when)
AREA = fact("area", "Área de cada face", "Area of each face", "len * h", "m2")
two_faces = "(i % 2 == 0 ? 1 : -1)"
when_ = lambda c, parts: [{**p, "when": f"({p['when']}) && ({c})" if "when" in p else c} for p in flat_list(parts)]


def slab(t, y, h, m, levels=ALL, x="len", at=0, **k):
    return box(x, h, t, [at, y, 0], m, levels, joined=True, hide="bottom", **k)


def around(t, y, h, m, levels=ALL):
    """What fills the outside of a corner, for a wall that is the same on both faces."""
    return corner(f"({t}) / 2", f"({t}) / 2", y, h, m, levels=levels)


PLINTH = lambda d=0.35: length("plinth", "Altura da base de pedra (0 = sem)", "Height of the stone base (0 = none)", d, 0, 1.2, step=0.05)
BASE = lambda d="stone_rubble": stuff("base", "Base", "Base", d, "masonry stone", "plinth > 0")


def footing_(t):
    return [slab(t, 0, "plinth", "base", when="plinth > 0")], when_("plinth > 0", around(t, 0, "plinth", "base"))


# ------------------------------------------------------------------ half-timbering: posts, rails and braces let into each other, the panels a finger behind
p, pc = footing_("t + 0.06")
brace = lambda a, b, y0, y1, c, count_, let, bow="0", lv=ALL: prism("t - 0.012", [[f"{a} - e", y0], [f"{a} + e", y0, 0, bow], [f"{b} + e", y1], [f"{b} - e", y1, 0, f"-({bow})"]], [0, 0, 0], "wood", lv, let={**let, "e": f"0.5 * bt * min(1.9, sqrt(1 + pow(abs(({b}) - ({a})) / max(({y1}) - ({y0}), 0.05), 2)))"}, count=count_, when=c, grain="y")
timber = recipe("wall_timber_frame", "Half-timbered wall", M + "oak posts of 14 to 20 cm every 80 cm to 1.20 m, rails at sill and lintel height, panels of daub or brick 1 to 2 cm behind the timber, on a stone base of 30 to 60 cm", ["len", "h", "t + 0.06"],
    [H(2.8, 1.8, 6), T(0.18, 0.12, 0.35), length("bay", "Distância entre esteios", "Distance between posts", 1.0, 0.6, 2, step=0.05), length("pw", "Largura das peças", "Width of the timbers", 0.16, 0.1, 0.26), count("rails", "Travessas", "Rails", 2, 0, 4),
     choice("brace", "Escoras", "Braces", "slant", ("slant", "Inclinadas", "Slanting"), ("cross", "Em cruz", "Crossed"), ("curved", "Curvas", "Curved"), ("none", "Nenhuma", "None")), PLINTH(0.4), WOOD("oak_smoked", "Madeira", "Timber"), WALL("wall_white", "Entre as madeiras", "Between the timbers"), BASE()],
    [p, slab("t - 0.035", "y0", "h - y0 - 0.02", "infill", x="len - 0.03"), box("len", "pw", "t", [0, "i == 0 ? y0 : h - pw", 0], "wood", ALL, count=2, round=0.006, grain="x"),
     box("pw * (0.94 + 0.12 * rand(i))", "tall", "t - 0.004", ["-len / 2 + pw / 2 + (len - pw) * i / bays", "y0 + pw", 0], "wood", ALL, count="bays + 1", round=0.006, grain="y", hide="top bottom"),
     box("(len - pw) / bays - pw + 0.02", "pw * 0.8", "t - 0.008", ["-len / 2 + pw / 2 + (len - pw) * (i % bays + 0.5) / bays", "y0 + pw + tall * (floor(i / bays) + 1) / (nr + 1) - pw * 0.4", 0], "wood", ALL, count="nr * bays", round=0.006, grain="x", hide="left right"),
     # slanting: from the foot of the outer post to the head of the next, mirrored at the other end
     brace("xa", "xb", "y0 + pw * 0.8", "h - pw", "brace == 0 && (b == 0 || b == bays - 1 || b % 4 == 2)", "bays", dict(b="i", l="-len / 2 + pw + (len - pw) * i / bays", r="l + (len - pw) / bays - pw", s="b < bays / 2 ? 1 : 0", xa="s ? l + bt * 0.6 : r - bt * 0.6", xb="s ? r - bt * 0.6 : l + bt * 0.6")),
     # crossed and curved: in the lowest row of panels, two in each
     brace("xa", "xb", "y0 + pw", "ytop", None, "brace == 1 || brace == 2 ? bays * 2 : 0", dict(l="-len / 2 + pw + (len - pw) * floor(i / 2) / bays", r="l + (len - pw) / bays - pw", s="i % 2", xa="s ? l + bt * 0.55 : r - bt * 0.55", xb="s ? r - bt * 0.55 : l + bt * 0.55"), "brace == 2 ? (s ? -1 : 1) * min(0.16 * (ytop - y0), 0.22 * (r - l)) : 0"),
     cyl(0.012, "t + 0.008", ["-len / 2 + pw / 2 + (len - pw) * (floor(i / 2) % (bays + 1)) / bays + (i % 2 == 0 ? -1 : 1) * pw * 0.22", "(i < 2 * (bays + 1) ? y0 + pw * 0.5 : h - pw * 0.5) - t / 2 - 0.004", 0], "oak_natural", NEAR, count="4 * (bays + 1)", turn=[90, 0, 0])],
    dict(y0="plinth", bays="max(1, round((len - pw) / bay))", tall="h - y0 - 2 * pw", bt="pw * 0.75", nr="min(rails, max(0, floor(tall / (pw * 2.4)) - 1))", ytop="y0 + pw + tall / (nr + 1) - (nr > 0 ? pw * 0.4 : 0)"),
    corner=[pc, around("t", "plinth", "h - plinth", "wood")], facts=[AREA, fact("posts", "Esteios", "Posts", "bays + 1")])

# ------------------------------------------------------------------ logs: every log its own thickness, their heads crossing at the corners
row = "(i + 0.5) * h / rows"
fat = "0.5 * h / rows * (1.02 + 0.07 * rand(i * 7 + 3))"
head = lambda k: [cyl(fat, "over_ + t / 2", [f"{x} * (over_ + t / 2) / 2", f"{row} - (over_ + t / 2) / 2", f"{z} * (over_ + t / 2) / 2"], "wood", ALL, count="rows", turn=[0, yaw, -90], when=f"abs(turn) > 0.5 && form == 0") for x, z, yaw in (("1", "0", 0), ("-cos(turn)", "sin(turn)", "turn"))]
log_ = recipe("wall_log", "Log wall", M + "logs of 20 to 35 cm across, or hewn to 15 to 20 cm, heads 20 to 30 cm past the corner, lime or clay between them", ["len", "h", "t * 1.1"],
    [H(2.7, 1, 6), T(0.26, 0.16, 0.42, "Grossura das toras", "Thickness of the logs"), choice("form", "Toras", "Logs", "round_", ("round_", "Roliças", "Round"), ("hewn", "Lavradas", "Hewn")), length("over_", "Quanto passam da esquina", "How far past the corner", 0.28, 0.1, 0.5), switch("chink", "Barro entre as toras", "Clay between the logs", True), WOOD("weathered", "Toras", "Logs"), stuff("clay", "Barro", "Clay", "plaster_old", "plaster wall earth", "chink")],
    [cyl(fat, "len", [0, f"{row} - len / 2", 0], "wood", ALL, count="form == 0 ? rows : 0", turn=[0, 0, 90], hide="top bottom"),
     box("len", "h / rows * (chink ? 0.76 : 0.97)", "t * (0.92 + 0.1 * rand(i * 7 + 3))", [0, "(i + 0.5) * h / rows - h / rows * (chink ? 0.38 : 0.485)", 0], "wood", ALL, count="form == 1 ? rows : 0", round=0.018, grain="x", hide="left right"),
     slab("t * (form == 0 ? 0.62 : 0.8)", "0.03", "h - 0.03 - 0.3 * h / rows", "clay", when="chink"), slab("t * 0.3", "0.03", "h - 0.03 - 0.3 * h / rows", "ebonised", when="!chink")],
    dict(rows="max(3, round(h / (t * 0.98)))"),
    corner=[head(0), when_("form == 1", around("t * 0.9", 0, "h", "wood"))],
    end=[cyl(fat, "over_", ["over_ / 2", f"{row} - over_ / 2", 0], "wood", ALL, count="form == 0 ? rows : 0", turn=[0, 0, 90]), box("over_ - 0.05", "h - 0.03 - 0.3 * h / rows", "t * (form == 0 ? 0.62 : 0.8)", ["over_ / 2 - 0.025", 0.03, 0], "clay", ALL, when="chink"), box("over_ - 0.05", "h - 0.03 - 0.3 * h / rows", "t * 0.3", ["over_ / 2 - 0.025", 0.03, 0], "ebonised", ALL, when="!chink"),
         box("over_ + 0.05", "h / rows * (chink ? 0.76 : 0.97) + 0.002", "t * (0.92 + 0.1 * rand(i * 7 + 3)) + 0.002", ["over_ / 2 - 0.025", "(i + 0.5) * h / rows - h / rows * (chink ? 0.38 : 0.485) - 0.001", 0], "wood", ALL, count="form == 1 ? rows : 0", round=0.018, grain="x")],
    over="0.02", loose=True, facts=[AREA, fact("logs", "Toras", "Logs", "rows")])

# ------------------------------------------------------------------ boards
trim_ = lambda x: box(0.1, "h", "t + 0.07", [x, 0, 0], "trim", ALL, round=0.003, grain="y", hide="bottom")
siding = recipe("wall_siding", "Clapboard wall", M + "boards showing 10 to 20 cm, 12 to 20 mm thick at the butt, corner boards of 9 to 12 cm; battens of 4 to 6 cm over vertical boards; shingles showing 12 to 20 cm", ["len", "h", "t + 0.07"],
    [H(2.7, 1, 6), T(0.14, 0.1, 0.35), choice("form", "Revestimento", "Cladding", "lap", ("lap", "Tábuas sobrepostas", "Lapped boards"), ("batten", "Mata-juntas", "Board and batten"), ("shingle", "Escamas", "Shingles")), length("show", "Largura à vista", "Width showing", 0.15, 0.08, 0.35), switch("both", "Também do outro lado", "On the other side too", False), WOOD("painted_sage", "Tábuas", "Boards"), WOOD("painted_white", "Cantos e arremates", "Trim", "trim"), WALL("wall_paint", "Outro lado", "Other side", "back", "!both")],
    [slab("t", "0", "h - 0.01", "back", when="!both"), slab("t", "0", "h - 0.01", "wood", when="both"),
     box("len", "min(h / rows * 1.12, h - h / rows * r - 0.02)", 0.012, [0, "h / rows * r - 0.004", "f * (t / 2 + 0.011)"], "wood", ALL, let=dict(r="i % rows", f="i < rows ? 1 : -1"), count="form == 1 ? 0 : rows * sides", turn=["-f * tilt", 0, 0], hide="left right top", grain="x", when="r < rows - 0.5"),
     box(0.004, "h / rows - 0.006", 0.003, ["-len / 2 + len * (c + 0.5 + (r % 2) * 0.5 + 0.3 * (rand(i) - 0.5)) / cols", "h / rows * r", "f * (t / 2 + 0.0165)"], "ebonised", NEAR, let=dict(k="i % (rows * cols)", f="i < rows * cols ? 1 : -1", r="floor(k / cols)", c="k % cols"), count="form == 2 ? min(500, rows * cols * sides) : 0", turn=["-f * tilt", 0, 0], when="c + 0.5 + (r % 2) * 0.5 < cols - 0.2", hide="left right top bottom back"),
     box("len", "h - 0.02", 0.014, [0, 0.01, "(i == 0 ? 1 : -1) * (t / 2 + 0.007)"], "wood", ALL, count="form == 1 ? sides : 0", hide="left right", grain="y"),
     box(0.045, "h - 0.28", 0.018, ["-len / 2 + len * (i % slats + 0.5) / slats", 0.16, "(i < slats ? 1 : -1) * (t / 2 + 0.022)"], "wood", ALL, count="form == 1 ? slats * sides : 0", grain="y", hide="top bottom back", round=0.002),
     box("len", 0.16, "t + 0.055", [0, 0, 0], "trim", ALL, round=0.003, grain="x", hide="bottom left right"), box("len", 0.12, "t + 0.055", [0, "h - 0.12", 0], "trim", ALL, round=0.003, grain="x", hide="left right")],
    dict(rows="max(3, round(h / show))", tilt="atan2(0.012, h / rows)", sides="both ? 2 : 1", slats="max(2, round(len / (show * 2)))", cols="max(1, min(floor(500 / (rows * sides)), round(len / 0.14)))"),
    corner=[around("t + 0.066", 0, "h", "trim"), when_("turn > 0.5", [box(0.1, "h", 0.03, [-0.05, 0, "t / 2 + 0.018"], "trim", ALL, grain="y"), box(0.1, "h", 0.03, ["0.05 * cos(turn) + (t / 2 + 0.018) * sin(turn)", 0, "-0.05 * sin(turn) + (t / 2 + 0.018) * cos(turn)"], "trim", ALL, turn=[0, "turn", 0], grain="y")])],
    end=[trim_(-0.045)], facts=[AREA])

# ------------------------------------------------------------------ rammed earth: every lift its own height and its own earth
edge = lambda k: f"(({k}) <= 0 ? 0 : ({k}) >= lifts ? 1 : (({k}) + 0.5 * (rand(({k}) * 13 + 5) - 0.5)) / lifts)"
rammed = recipe("wall_rammed", "Rammed-earth wall", M + "walls of 30 to 60 cm, lifts of 8 to 15 cm of rammed earth, forms of 60 to 90 cm held by ties whose holes stay, on a stone base and under a coping that keeps the rain off", ["len", "h", "t + (cap == 1 ? 0.28 : cap == 0 ? 0.12 : pb > 0 ? 0.05 : 0)"],
    [H(2.7, 1, 6), T(0.4, 0.25, 0.9), length("lift", "Altura de cada camada", "Height of each lift", 0.13, 0.07, 0.3), switch("holes", "Furos das fôrmas", "Holes of the forms", True), choice("cap", "Topo", "Top", "slab", ("slab", "Laje", "Slab"), ("tiles", "Telhas", "Tiles"), ("none", "Nu", "Bare")), PLINTH(0.3), stuff("earth", "Terra", "Earth", "rammed_ochre", "earth wall"), stuff("second", "Terra das outras camadas", "Earth of the other lifts", "rammed_sand", "earth wall"), BASE(), stuff("coping", "Material do topo", "Material of the top", "sandstone", "stone clay roofing wood", "cap != 2")],
    [slab("t + 0.05", 0, "pb", "base", when="pb > 0"), box("len", "hy - ly", "t - 0.012 * rand(i * 5 + 2)", [0, "ly", 0], ["earth", "second", "earth", "earth", "second"], ALL, let=dict(ly=f"pb + room * {edge('i')}", hy=f"pb + room * {edge('i + 1')}"), pick="floor(rand(i * 3 + 1) * 5)", count="lifts", joined=True, grain="x"),
     cyl(0.014, "t + 0.002", ["-len / 2 + len * (c + 0.5) / hc", "pb + room * (floor(i / hc) + 0.5) / hr - t / 2 - 0.001", 0], "ebonised", NEAR, let=dict(c="i % hc"), count="holes ? hc * hr : 0", turn=[90, 0, 0]),
     slab("t + 0.12", "h - top", "top", "coping", when="cap == 0", round=0.01),
     when_("cap == 1", [profile([["-t / 2 - 0.05", "h - top"], ["t / 2 + 0.05", "h - top"], [0, "h - 0.03"]], "len", [0, 0, 0], "earth", ALL, hide="left right"),
         *[tube(0.075, [["x", f"h - top + 0.03", f"{s} * (t / 2 + 0.058)"], ["x", "h - 0.085", f"{s} * 0.03"]], [0, 0, 0], "coping", ALL if k == 0 else ALL, let=dict(x="-len / 2 + 0.09 + (len - 0.18) * i / max(tiles - 1, 1)"), count="tiles", section="flat", thick=0.02) for k, s in enumerate(("1", "-1"))],
         cyl(0.07, "len", [0, "h - 0.072 - len / 2", 0], "coping", ALL, turn=[0, 0, 90])])],
    dict(pb="min(plinth, h - 0.55 - t * 0.22)", top="cap == 0 ? 0.07 : cap == 1 ? 0.14 + t * 0.22 : 0", room="h - pb - top", lifts="max(2, round(room / lift))", hc="max(1, round(len / 0.9))", hr="max(1, round(room / 0.8))", tiles="max(2, round(len / 0.17))"),
    corner=[when_("pb > 0", around("t + 0.05", 0, "pb", "base")), corner("t / 2 - 0.006 * rand(i * 5 + 2)", "t / 2 - 0.006 * rand(i * 5 + 2)", "ly", "hy - ly", ["earth", "second", "earth", "earth", "second"], let=dict(ly=f"pb + room * {edge('i')}", hy=f"pb + room * {edge('i + 1')}"), pick="floor(rand(i * 3 + 1) * 5)", count="lifts"), when_("cap == 0", around("t + 0.12", "h - top", "top", "coping")), when_("cap == 1", around("t * 0.6", "h - top", "top * 0.75", "coping"))], over=0.03, facts=[AREA, fact("lifts", "Camadas", "Lifts", "lifts")])

# ------------------------------------------------------------------ adobe: thick, soft at every edge, the beams of the roof coming through
soft = [[f"-t / 2", 0], ["t / 2", 0], ["t / 2 - lean", "h", "0.42 * t"], ["-t / 2 + lean", "h", "0.42 * t"]]
adobe = recipe("wall_adobe", "Adobe wall", M + "walls of 35 to 80 cm that thin out upwards, bricks of 25 x 35 x 10 cm under mud plaster renewed every few years, beams of 15 to 25 cm every 60 to 90 cm", ["len", "h", "t + (beams ? 2 * out : 0)"],
    [H(3, 1, 6), T(0.5, 0.3, 1.2), ratio("batter", "Quanto afina para cima", "How much it thins out", 0.4), switch("beams", "Vigas aparentes", "Beams coming through", True), length("out", "Quanto as vigas saem", "How far the beams come out", 0.35, 0.1, 0.9, when="beams"), length("bay", "Distância entre vigas", "Distance between beams", 0.8, 0.5, 1.6, step=0.05, when="beams"), length("drop", "Do topo às vigas", "From the top to the beams", 0.6, 0.35, 1.2, step=0.05, when="beams"),
     stuff("front", "Reboco de barro", "Mud plaster", "mud_plaster", "wall earth plaster"), WOOD("weathered", "Vigas", "Beams", when="beams")],
    [profile(soft, "len", [0, 0, 0], "front", ALL, joined=True, grain="x"),
     cyl("0.085 + 0.02 * rand(i)", "2 * z1", ["-len / 2 + len * (i + 0.5) / nb", "yb - z1", 0], "wood", ALL, let=dict(z1="t / 2 + out * (0.88 + 0.12 * rand(i * 3 + 1))"), top="0.08 + 0.015 * rand(i)", count="beams ? nb : 0", turn=[90, 0, 0], round=0.012)],
    dict(lean="batter * min(t * 0.25, h * 0.05)", nb="max(1, round(len / bay))", yb="h - min(drop, h - 0.5)"),
    corner=[part("lathe", "front", ALL, [0, 0, 0], points=[[0, 0], ["t / 2", 0], ["t / 2 - lean", "h", "0.42 * t"], [0, "h"]], when="abs(turn) > 0.5")],
    end=[part("lathe", "front", ALL, [0, 0, 0], points=[[0, 0], ["t / 2", 0], ["t / 2 - lean", "h", "0.42 * t"], [0, "h"]])], over=0.03, facts=[AREA])

# ------------------------------------------------------------------ polygonal stone: neighbours share their corners, so every joint closes
X = lambda r, u: f"(({u}) <= 0 ? -len / 2 : ({u}) >= 2 * m ? len / 2 : -len / 2 + len * ({u}) / (2 * m) + wild * 0.3 * len / m * (rand(({r}) * 97 + ({u}) * 7 + 11) - 0.5))"
Y = lambda r, u: f"(({r}) <= 0 ? 0 : ({r}) >= rows ? h : h * ({r}) / rows + wild * 0.52 * h / rows * (rand(({r}) * 89 + ({u}) * 5 + 23) - 0.5))"


def stones(odd):
    u0, u1 = ("c == 0 ? 0 : 2 * c - 1", "c == m ? 2 * m : 2 * c + 1") if odd else ("2 * c", "2 * c + 2")
    let = dict(r="floor(i / %s) * 2 + %d" % ("(m + 1)" if odd else "m", odd), c="i %% %s" % ("(m + 1)" if odd else "m"), a=u0, b=u1, half="b - a < 1.5 ? 1 : 0", q="half ? a : a + 1")
    for name, rr in (("d", "r"), ("e", "r + 1")):
        for k, u in (("0", "a"), ("1", "q"), ("2", "b")):
            let[f"x{name}{k}"], let[f"y{name}{k}"] = X(rr, u), Y(rr, u)
        let[f"xm{name}"], let[f"ym{name}"] = f"half ? (x{name}0 + x{name}2) / 2 : x{name}1", f"half ? (y{name}0 + y{name}2) / 2 : y{name}1"
    g = "0.004"
    pts = [[f"xd0 + {g}", f"yd0 + {g}"], ["xmd", f"ymd + {g}"], [f"xd2 - {g}", f"yd2 + {g}"], [f"xe2 - {g}", f"ye2 - {g}"], ["xme", f"yme - {g}"], [f"xe0 + {g}", f"ye0 - {g}"]]
    for name in ("d", "e"):
        del let[f"x{name}1"], let[f"y{name}1"]
        let[f"xm{name}"], let[f"ym{name}"] = f"half ? (x{name}0 + x{name}2) / 2 : {X('r' if name == 'd' else 'r + 1', 'q')}", f"half ? (y{name}0 + y{name}2) / 2 : {Y('r' if name == 'd' else 'r + 1', 'q')}"
    n = "floor((rows + %d) / 2) * %s" % (0 if odd else 1, "(m + 1)" if odd else "m")
    return prism("t - 0.03 * rand(i * 11 + 2)", pts, [0, 0, 0], ["stone", "stone", "second"], MID, let=let, pick="floor(rand(i * 17 + 3) * 3)", count=n, round="0.026", grain="x")


polygonal = recipe("wall_polygonal", "Polygonal stone wall", M + "Inca and Mycenaean walls: stones of 40 cm to 1.50 m cut to fit without mortar, faces left swollen and edges eased", ["len", "h", "t"],
    [H(2.8, 1, 6), T(0.6, 0.35, 1.5), length("size", "Tamanho das pedras", "Size of the stones", 0.6, 0.4, 1.5, step=0.05), ratio("wild", "Irregularidade", "Irregularity", 0.8), stuff("stone", "Pedra", "Stone", "cut_andesite", "rock stone"), stuff("second", "Outras pedras", "Other stones", "cut_granite_warm", "rock stone")],
    [stones(0), stones(1), slab("t - 0.1", "0.02", "h - 0.06", "ebonised", MID, x="len - 0.12"), slab("t - 0.02", "0", "h", "stone", FAR)],
    dict(m="max(1, min(24, round(len / size)))", rows="max(2, min(floor(500 / (m + 1)), round(h / (size * 0.78))))"), corner=[corner("t / 2 - 0.004", "t / 2 - 0.004", "h * i / rows + 0.004", "h / rows - 0.008", ["stone", "second", "stone"], levels=MID, pick="floor(rand(i * 5 + 77) * 3)", count="rows", round=0.02), when_("1", around("t - 0.03", 0, "h", "stone", FAR))], over=0.02, facts=[AREA, fact("stones", "Pedras", "Stones", "rows * m + floor(rows / 2)")])

# ------------------------------------------------------------------ paper: posts, a beam the leaves run under, and leaves on two tracks
side = "-len / 2 + pw + (len - pw) * floor(k / 2) / bays + (k % 2 == 0 ? lw / 2 : (len - pw) / bays - pw - lw / 2)"
leaf = dict(k="i", z="(i % 2 == 0 ? 1 : -1) * 0.018", x=side)
of_leaf = lambda per: dict(k=f"floor(i / ({per}))", j=f"i % ({per})", z="(k % 2 == 0 ? 1 : -1) * 0.018", x=side)
paper = recipe("wall_paper", "Sliding paper wall", M + "leaves of 90 cm by 1.80 m, 30 mm thick, on two grooves of 21 mm; posts of 10 to 12 cm every 1.80 m; bars of 6 to 9 mm; transom of 30 to 60 cm above the beam", ["len", "h", "t"],
    [H(2.5, 1.9, 4), T(0.115, 0.09, 0.2, "Largura dos esteios", "Width of the posts"), choice("form", "Folhas", "Leaves", "bars", ("bars", "Papel e varetas", "Paper and bars"), ("solid", "Papel cego", "Solid paper"), ("low", "Varetas e tábua embaixo", "Bars, board below")), length("beam", "Altura da passagem", "Height under the beam", 1.85, 1.7, 2.6, step=0.05), count("cols", "Varetas em pé", "Upright bars", 3, 1, 8, "form != 1"), count("rows", "Varetas deitadas", "Level bars", 7, 1, 14, "form != 1"), WOOD("oak_natural", "Madeira", "Wood"), stuff("paper", "Papel", "Paper", "paper_shoji", "paper fabric glass"), WALL("wall_white", "Acima da viga", "Above the beam", "upper")],
    [box("pw", "h", "pw", ["-len / 2 + pw / 2 + (len - pw) * i / bays", 0, 0], "wood", ALL, count="bays + 1", round=0.003, grain="y", hide="bottom"), box("len", 0.04, "t * 0.92", [0, 0, 0], "wood", ALL, grain="x", round=0.002, hide="left right bottom"), box("len", 0.05, "t * 0.92", [0, "door + 0.04", 0], "wood", ALL, grain="x", round=0.002, hide="left right"), box("len", 0.09, "t * 0.8", [0, "h - 0.09", 0], "wood", ALL, grain="x", round=0.002, hide="left right"),
     slab("t * 0.45", "door + 0.09", "h - door - 0.18", "upper", x="len - pw", when="h - door > 0.25"),
     box("lw - 0.03", "door - 0.03", 0.004, ["x", 0.035, "z"], "paper", ALL, let=leaf, count="leaves", hide="left right top bottom", moves="leaf"),
     box("lw", 0.035, 0.028, ["x", "j == 0 ? 0.03 : door + 0.005", "z"], "wood", ALL, let=of_leaf(2), count="leaves * 2", moves="leaf", grain="x", round=0.002, hide="left right"), box(0.032, "door - 0.02", 0.028, ["x + (j == 0 ? -1 : 1) * (lw / 2 - 0.016)", 0.035, "z"], "wood", ALL, let=of_leaf(2), count="leaves * 2", moves="leaf", grain="y", round=0.002, hide="top bottom"),
     box(0.009, "door - low - 0.02", 0.014, ["x - lw / 2 + lw * (j + 1) / (cols + 1)", "0.035 + low", "z"], "wood", MID, let=of_leaf("cols"), count="form == 1 ? 0 : min(500, leaves * cols)", moves="leaf", grain="y", hide="top bottom"), box("lw - 0.05", 0.009, 0.014, ["x", "0.035 + low + (door - low) * (j + 1) / (rows + 1)", "z"], "wood", MID, let=of_leaf("rows"), count="form == 1 ? 0 : min(500, leaves * rows)", moves="leaf", grain="x", hide="left right"),
     box("lw - 0.05", "low", 0.012, ["x", 0.05, "z"], "wood", ALL, let=leaf, count="form == 2 ? leaves : 0", moves="leaf", grain="x", hide="left right top bottom"), cyl(0.024, 0.0315, ["x + (k % 2 == 0 ? -1 : 1) * (lw / 2 - 0.09)", "min(0.95, door * 0.5) - 0.016", "z"], "iron_black", NEAR, let=leaf, count="form == 1 ? leaves : 0", turn=[90, 0, 0], moves="leaf")],
    dict(pw="min(t, len * 0.3)", bays="max(1, round((len - pw) / 1.84))", leaves="bays * 2", lw="((len - pw) / bays - pw) / 2 + 0.018", door="min(beam, h - 0.14) - 0.04", low="form == 2 ? 0.42 : 0.02"),
    moving=[dict(id="leaf", name=two("Folhas", "Leaves"), kind="slide", axis=[1, 0, 0], each="leaves", open="(i % 2 == 0 ? 1 : 0) * (lw - 0.05)", seconds=0.9)],
    corner=[box("t", "h", "t", [0, 0, 0], "wood", ALL, turn=[0, "turn / 2", 0], when="abs(turn) > 0.5", grain="y", round=0.003)], facts=[AREA, fact("leaves", "Folhas", "Leaves", "leaves")])

# ------------------------------------------------------------------ bamboo
culm = lambda s: f"({s}) * (0.86 + 0.24 * rand(i * 5 + 1))"
bamboo = recipe("wall_bamboo", "Bamboo wall", M + "culms of 6 to 12 cm set side by side, tied to rails every 80 cm to 1.20 m; split culms laid flat, or a mat of strips in a frame", ["len", "h", "t"],
    [H(2.5, 1, 5), T(0.12, 0.09, 0.25), choice("form", "Montagem", "Making", "whole", ("whole", "Varas inteiras", "Whole culms"), ("mat", "Esteira trançada", "Woven mat")), length("size", "Grossura das varas", "Thickness of the culms", 0.11, 0.06, 0.14), length("bay", "Distância entre esteios", "Distance between posts", 1.6, 0.8, 3, step=0.1, when="form == 1"), stuff("cane", "Bambu", "Bamboo", "cane_aged", "cane wood"), stuff("mat", "Esteira", "Mat", "mat_straw", "wicker cane fabric", "form == 1"), stuff("rope", "Amarração", "Lashing", "rope_sisal", "rope fabric wood")],
    [tube("0.5 * d", [[0, 0.001, 0], [0, "tall", 0]], ["-len / 2 + len * (i + 0.5) / n_", 0, 0], "cane", ALL, let=dict(d=culm("len / n_"), tall="h - 0.05 * rand(i * 3 + 2)"), count="form == 0 ? n_ : 0"),
     tube("0.5 * len / n_ * (0.875 + 0.24 * rand(c * 5 + 1))", [[0, 0, 0], [0, 0.012, 0]], ["-len / 2 + len * (c + 0.5) / n_", "h * (floor(i / n_) + 0.25 + 0.5 * rand(c * 9 + floor(i / n_))) / knots", 0], "cane_node", NEAR, let=dict(c="i % n_"), count="form == 0 ? min(300, n_ * knots) : 0"),
     box("len", "h - 0.12", 0.014, [0, 0.06, 0], "mat", ALL, when="form == 1", hide="left right", joined=True),
     cyl("pr", "h", ["-len / 2 + pr + (len - 2 * pr) * i / bays", 0, "form == 0 ? -t / 2 + pr : 0"], "cane", ALL, count="form == 0 ? 0 : bays + 1"),
     cyl("rr", "len", [0, "ry - len / 2", "i % 2 == 0 ? t / 2 - rr : -t / 2 + rr"], "cane", MID, let=dict(ry="0.12 + (h - 0.24) * floor(i / 2) / (levels_ - 1)"), count="levels_ * 2", turn=[0, 0, 90]),
     box(0.045, "2.5 * rr", "t * 0.98", ["-len / 2 + len * (i % ties + 0.5) / ties", "0.12 + (h - 0.24) * floor(i / ties) / (levels_ - 1) - 1.25 * rr", 0], "rope", MID, count="ties * levels_", round=0.006)],
    dict(n_="max(3, min(110, round(len / size)))", bays="max(1, round(len / bay))", pr="t * 0.36", rr="clamp((t - size * 1.05) / 4 + 0.012, 0.016, 0.03)", levels_="max(2, round(h / 1.0) + 1)", knots="max(1, min(3, round(h / 0.7)))", ties="max(2, round(len / 0.8))"),
    corner=[cyl("t * 0.5", "h", [0, 0, 0], "cane", ALL, when="abs(turn) > 0.5")], end=[cyl("t * 0.5", "h", [0, 0, 0], "cane", ALL)], over=0.09, facts=[AREA])

save(timber, log_, siding, rammed, adobe, polygonal, paper, bamboo)
