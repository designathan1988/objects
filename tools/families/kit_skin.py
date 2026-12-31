"""build.facade, skins and signs: metal panels, screen of light, leaves that open and close, neon sign, room in a box. Usage: python tools/families/kit_skin.py"""
import math

from lib import *
from facade import M, METAL, STONE, X, Y, Z, on, sg
from facade_b import S, eased

num = lambda v: f"{v:.4f}".rstrip("0").rstrip(".") or "0"
PAINT = lambda d, pt="Pintura", en="Paint", id="paint", when=None: stuff(id, pt, en, d, "metal paint plastic", when)

# ------------------------------------------------------------------ panels that do not touch: sw wide, a row every py; the odd rows stand half a panel aside
HEX = [(0.5, 1 / 3), (0, 2 / 3), (-0.5, 1 / 3), (-0.5, -1 / 3), (0, -2 / 3), (0.5, -1 / 3)]
DIAMOND = [(0.5, 0), (0, 1), (-0.5, 0), (0, -1)]
SCALE = [(0.5, 1.0), (0, 1.0), (-0.5, 1.0), *[(-0.5 * math.cos(math.radians(a)), -0.25 - 0.75 * math.sin(math.radians(a))) for a in range(0, 181, 18)]]
SQUARE = [(0.5, 0.5), (-0.5, 0.5), (-0.5, -0.5), (0.5, -0.5)]
FORMS = (HEX, DIAMOND, SCALE, SQUARE)
VALUES = dict(b="i + off", r="floor(b / (2 * nx - 1)) * 2 + (b % (2 * nx - 1) >= nx ? 1 : 0)", c="b % (2 * nx - 1) - (r % 2) * nx", px="-w / 2 + sw * (c + 0.5 + 0.5 * (r % 2))", pyy="y0 + py * r", dz="-wave * (0.5 + 0.5 * sin(px * 70 + 40) * cos(pyy * 48))")
inner = lambda q, less=1: [[f"(sw - gap * {less}) * {num(a)}", f"(py - gap * {less} * 0.7) * {num(b)}"] for a, b in q]


def panels(q, k, m, off, many, **own):
    """One form of panel, all the whole ones from number `off` on; `k` the number of the form."""
    lean = dict(turn=["-2.4", 0, 0] if q is SCALE else ["-tl * sin(px * 70 + 40) * sin(pyy * 48)", "-tl * cos(px * 70 + 40) * cos(pyy * 48)", 0])
    if q is SQUARE:
        let = lets(b=f"i + {off}", r="floor(b / nx)", c="b % nx", px="-w / 2 + sw * (c + 0.5)", pyy="y0 + py * r", dz=VALUES["dz"])
    else:
        let = lets(**{**VALUES, "b": f"i + {off}"})
    return [prism(0.028, inner(q), ["px", "pyy", "zf + dz"], m, MID, count=many, let=let, when=f"shape == {k}", round=0.005, **lean, **own)]


PXALL = VALUES["px"].replace("0.5 * (r % 2)", "(shape == 3 ? 0 : 0.5 * (r % 2))")
cut_x = lambda q, s: [(a, b) for a, b in q if a * s <= 1e-6]  # what is left of a panel at the right (s = 1) or at the left end
panel = recipe("panel_facade", "Facade of metal panels", M + "panels of 0.40 to 1.50 m in sheet of 2 to 4 mm with folded edges, joints of 10 to 25 mm, air behind of 6 to 20 cm, on pins held by rails", ["w", "h", "d"],
    [X(5, 1.2, 24), Y(3.6, 1.2, 16), Z(0.4, 0.2, 1.2), choice("shape", "Forma", "Shape", "hexagon", ("hexagon", "Hexágonos", "Hexagons"), ("lozenge", "Losangos", "Lozenges"), ("scale", "Escamas", "Scales"), ("square", "Quadrados", "Squares")), length("size", "Largura da placa", "Width of a panel", 0.62, 0.25, 1.6, step=0.02), number("tall", "Proporção da placa", "Tallness of a panel", "ratio", "ratio", 1, 0.6, 2, 0.05), length("gap", "Junta", "Joint", 0.018, 0.006, 0.05, step=0.002), ratio("relief", "Ondulação", "Undulation", 0.6), METAL("alu_natural", "Placas", "Panels"), stuff("back", "Parede atrás", "Wall behind", "graphite", "metal paint render concrete", None)],
    [box("w", "h", 0.05, [0, 0, "-d / 2 + 0.025"], "back", ALL), *[q for k, form in enumerate(FORMS) for q in panels(form, k, "metal", 0, "min(nall, 400)") + panels(form, k, "metal", 400, "clamp(nall - 400, 0, 400)")],
     # halves at both ends of the odd rows, and what closes the foot and the top of the lozenges
     *[prism(0.028, inner(cut_x(q, s)), [f"{s} * w / 2", "y0 + py * (2 * i + 1)", "zf - wave * (0.5 + 0.5 * sin(at[0] * 70 + 40) * cos((y0 + py * (2 * i + 1)) * 48))".replace("at[0]", f"({s} * w / 2)")], "metal", MID, count="floor(ny / 2)", when=f"shape == {k}", round=0.005, **(dict(turn=["-2.4", 0, 0]) if q is SCALE else {})) for k, q in enumerate(FORMS[:3]) for s in (1, -1)],
     prism(0.028, inner([(0.5, 0), (0, 1), (-0.5, 0)]), ["-w / 2 + sw * (i + 1)", "0.004", "zf - wave * (0.5 + 0.5 * sin((-w / 2 + sw * (i + 1)) * 70 + 40))"], "metal", MID, count="nx - 1", when="shape == 1", round=0.004), prism(0.028, inner([(-0.5, 0), (0, -1), (0.5, 0)]), ["-w / 2 + sw * (i + (ny % 2 == 1 ? 1 : 0.5))", "h - 0.004", "zf - wave * (0.5 + 0.5 * sin((-w / 2 + sw * (i + (ny % 2 == 1 ? 1 : 0.5))) * 70 + 40) * cos(h * 48))"], "metal", MID, count="nx - (ny % 2)", when="shape == 1", round=0.004),
     *[prism(0.028, [[f"(sw - gap) * {x}", f"(py - gap * 0.7) * {y}"] for x, y in q], [f"{sx} * w / 2 + {-sx} * 0.004", y0, "zf - wave * 0.5"], "metal", MID, when="shape == 1" + c, round=0.004) for sx, y0, c, q in ((-1, "0.004", "", [(0, 0), (0.5, 0), (0, 1)]), (1, "0.004", "", [(0, 0), (0, 1), (-0.5, 0)]), (-1, "h - 0.004", " && ny % 2 == 1", [(0, 0), (0, -1), (0.5, 0)]), (1, "h - 0.004", " && ny % 2 == 1", [(0, 0), (-0.5, 0), (0, -1)]))],
     box("w", "h", 0.03, [0, 0, "zf - wave * 0.4"], "metal", FAR),
     # rails and pins
     box(0.05, "h - 0.04", 0.04, ["-w / 2 + 0.04 + (w - 0.08) * i / nv", 0.02, "-d / 2 + 0.07"], "galvanised", MID, count="nv + 1", grain="y"), cyl(0.012, "zf + dz + d / 2 - 0.05", ["px", "pyy - (zf + dz + d / 2 - 0.05) / 2", "(zf + dz - d / 2 + 0.05) / 2 - 0.01"], "steel_satin", NEAR, count="min(nall, 200)", turn=[90, 0, 0], hide="top bottom", let=dict(b="i", r="shape == 3 ? floor(i / nx) : " + VALUES["r"], c="shape == 3 ? i % nx : " + VALUES["c"], pyy="y0 + py * r", px=PXALL, dz=VALUES["dz"])),
     # an edge of sheet all round
     box("w", 0.012, "d - wave - 0.02", [0, "i == 0 ? 0 : h - 0.012", "-wave / 2 - 0.01"], "back", MID, count=2), box(0.012, "h", "d - wave - 0.02", [f"{sg} * (w / 2 - 0.006)", 0, "-wave / 2 - 0.01"], "back", MID, count=2)],
    dict(big="max(1, sqrt(w * h / (size * size * tall * 0.6 * 440)))", nx="max(2, round(w / (size * big)))", sw="w / nx", pn="sw * tall * (shape == 0 ? 0.866 : shape == 1 ? 0.6 : shape == 2 ? 0.62 : 1)", ext="shape == 0 ? 0.3333 : shape == 1 ? 1 : shape == 2 ? 1 : 0", ny="max(1, round(h / pn - ext))", py="h / (ny + ext)", y0="py * (shape == 0 ? 0.6667 : shape == 3 ? 0.5 : 1)", nall="shape == 3 ? nx * ny : floor(ny / 2) * (2 * nx - 1) + (ny % 2) * nx", zf="d / 2 - 0.02 - (shape == 2 ? py * 0.05 : relief * 0.055)", tl="shape == 2 ? 0 : relief * min(9, 4.5 / max(sw, py))", wave="relief * max(0, min(d, 0.9) - 0.27 - (shape == 2 ? pn * 0.09 : 0)) * 0.9", nv="max(1, round(w / 1.2))"),
    mount=0.1, over=0.03, facts=[fact("panels", "Placas inteiras", "Whole panels", "nall"), fact("area", "Área", "Area", "w * h", "m2")])

# ------------------------------------------------------------------ a screen of light, flat or bent round a corner
ang = lambda u: f"(({u}) - 0.5) * bend_"
COL = dict(u="(i + 0.5) / nc", a="(u - 0.5) * bend_", ua="i / nc", ub="(i + 1) / nc")
col_at = lambda out=0.0: [f"(rr + {out}) * sin(a)", 0, f"zc + (rr + {out}) * cos(a)"]
wave_ = lambda u, foot, high, turns, phase: f"h * ({foot} + {high} * sin(({u}) * {turns} * 360 + {phase}))"


def hill(m, foot, high, turns, phase, out, low="0", when="1"):
    """A band of the picture whose upper edge is a wave; every column carries its slice of it."""
    e = "cw / 2 + 0.002"
    return prism(0.004, [[f"-({e})", low], [e, low], [e, wave_("ub", foot, high, turns, phase)], [f"-({e})", wave_("ua", foot, high, turns, phase)]], col_at(out), m, ALL, count="nc", let=COL, turn=[0, "a", 0], when=when, hide="bottom")


media = recipe("media_facade", "Media facade", M + "cabinets of 0.50 or 1.00 m, 8 to 12 cm thick, points of light every 6 to 25 mm, a walkway of 60 to 80 cm behind for repair", ["w", "h", "d"],
    [X(8, 2, 30, "Largura", "Width"), Y(4.5, 1.5, 18), angle("bend", "Curva na esquina", "Bend round a corner", 0, 0, 100), choice("show", "Imagem", "Picture", "dunes", ("dunes", "Morros e sol", "Hills and sun"), ("ocean", "Mar", "Sea"), ("stripes", "Faixas de cor", "Bands of colour")), switch("frame", "Estrutura e passarela atrás", "Frame and walkway behind", True), METAL("graphite", "Estrutura", "Frame"), number("lumens", "Luz", "Light", "number", "lm", 9000, 1000, 40000, 500)],
    [box("cw + 0.001", "h", 0.10, [f"(rr - 0.055) * sin(a)", 0, "zc + (rr - 0.055) * cos(a)"], "metal", ALL, count="nc", let=COL, turn=[0, "a", 0]),
     *[on(f"show == {k}", [box("cw + 0.004", "h - 0.02", 0.006, [f"rr * sin(a)", 0.01, "zc + rr * cos(a)"], sky, ALL, count="nc", let=COL, turn=[0, "a", 0]), *more]) for k, (sky, more) in enumerate((
         ("screen_sun", [hill("screen_orange", 0.60, 0.05, 0.9, 40, "sp + 0.004"), hill("screen_red", 0.44, 0.08, 1.2, 200, "sp + 0.007"), hill("neon_violet", 0.30, 0.07, 1.5, 80, "sp + 0.010"), hill("screen_deep", 0.15, 0.06, 2.0, 0, "sp + 0.013")]),
         ("screen_sky", [hill("screen_white", 0.72, 0.05, 1.5, 0, 0.003), hill("screen_blue", 0.66, 0.05, 1.5, 0, 0.006), hill("neon_blue", 0.42, 0.06, 2.0, 120, 0.009), hill("screen_deep", 0.20, 0.05, 2.5, 60, 0.012)]),
         ("screen_deep", [])))],
     [box("cw * 0.86", "h - 0.02", 0.006, ["(rr + 0.004) * sin(a)", 0.01, "zc + (rr + 0.004) * cos(a)"], m, ALL, count=f"floor((nc + {6 - k}) / 7)", let=dict(j=f"i * 7 + {k}", a="((j + 0.5) / nc - 0.5) * bend_"), turn=[0, "a", 0], when="show == 2") for k, m in enumerate(("neon_pink", "screen_orange", "screen_sun", "screen_green", "screen_sky", "neon_blue", "neon_violet"))],
     # the sun, in slices of its own
     prism(0.004, [["-sr / 20 - 0.006", "-ha"], ["sr / 20 + 0.006", "-hb"], ["sr / 20 + 0.006", "hb"], ["-sr / 20 - 0.006", "ha"]], ["(rr + sp) * sin(a)", "h * 0.70", "zc + (rr + sp) * cos(a)"], "screen_white", ALL, count=20, let=dict(xa="-1 + i / 10", ha="max(0.004, sr * sqrt(max(0, 1 - xa * xa)))", hb="max(0.004, sr * sqrt(max(0, 1 - (xa + 0.1) * (xa + 0.1))))", a="((0.62 + sr * (xa + 0.05) / w) - 0.5) * bend_"), turn=[0, "a", 0], when="show == 0"),
     # joints of the cabinets, and their shadow lines
     box(0.006, "h", 0.018, ["(rr + sp + 0.01) * sin(a)", 0, "zc + (rr + sp + 0.01) * cos(a)"], "graphite", MID, count="nc + 1", let=dict(a="(i / nc - 0.5) * bend_"), turn=[0, "a", 0], hide="back"), box("cw", 0.006, 0.018, ["(rr + sp + 0.01) * sin(a)", "h * (floor(i / nc) + 1) / nr", "zc + (rr + sp + 0.01) * cos(a)"], "graphite", MID, count="nc * (nr - 1)", let=dict(k="i % nc", a="((k + 0.5) / nc - 0.5) * bend_"), turn=[0, "a", 0], hide="back"),
     # edge, frame and walkway
     box("cw + 0.004", 0.05, 0.15, ["(rr - 0.04) * sin(a)", "i < nc ? -0.001 : h - 0.049", "zc + (rr - 0.04) * cos(a)"], "metal", ALL, count="2 * nc", let=dict(k="i % nc", a="((k + 0.5) / nc - 0.5) * bend_"), turn=[0, "a", 0], hide="left right", round=0.006), box(0.05, "h", 0.15, ["(rr - 0.04) * sin(a) - (i == 0 ? -1 : 1) * 0.0", 0, "zc + (rr - 0.04) * cos(a)"], "metal", ALL, count=2, let=dict(a="(i - 0.5) * (bend_ - 0.05 / rr * 57.3)"), turn=[0, "a", 0], round=0.006),
     on("frame", [box(0.10, "h", 0.10, ["(rr - 0.16) * sin(a)", 0, "zc + (rr - 0.16) * cos(a)"], "metal", MID, count="np + 1", let=dict(a="(i / np - 0.5) * bend_ * 0.97"), turn=[0, "a", 0]), box(0.08, 0.08, "dk", ["(rr - 0.21 - dk / 2) * sin(a)", "yk", "zc + (rr - 0.21 - dk / 2) * cos(a)"], "metal", MID, count="(np + 1) * nk", let=dict(k="i % (np + 1)", yk="0.02 + (h - 0.3) * floor(i / (np + 1)) / max(1, nk - 1)", a="(k / np - 0.5) * bend_ * 0.97"), turn=[0, "a", 0]), box("cw * (1 - dk / rr) + 0.02", 0.03, "dk - 0.04", ["(rr - 0.23 - dk / 2) * sin(a)", "yk", "zc + (rr - 0.23 - dk / 2) * cos(a)"], "galvanised", MID, count="nc * nk", let=dict(k="i % nc", yk="0.10 + (h - 0.3) * floor(i / nc) / max(1, nk - 1)", a="((k + 0.5) / nc - 0.5) * bend_"), turn=[0, "a", 0])])],
    dict(bend_="max(bend, 0.4)", rr="w / 2 / sin(bend_ / 2)", nc="max(3, min(44, round((rr * bend_ / 57.2958) / 0.5)))", cw="2 * rr * tan(bend_ / nc / 2)", sag="rr * (1 - cos(bend_ / 2)) + cw * cw / 8 / rr", dk="frame ? 0.7 : 0.02", d="rr + 0.04 + cw * cw / 8 / rr - (rr - (frame ? 0.25 + dk : 0.115)) * cos(bend_ / 2)", zc="d / 2 - 0.04 - cw * cw / 8 / rr - rr", nr="max(2, min(floor(400 / nc), round(h / 0.5)))", np="max(1, round(w / 2))", nk="max(1, min(floor(200 / nc), round(h / 2.4)))", sr="min(h * 0.17, w * 0.12)", sp="0.004 + cw * cw / 8 / rr"),
    fixed="z", mount=3, over=0.12, lights=[dict(at=["(rr + 0.6) * sin(((i + 0.5) / 2 - 0.5) * bend_)", "h / 2", "zc + (rr + 0.6) * cos(((i + 0.5) / 2 - 0.5) * bend_)"], lumens="lumens / 2", kelvin=6500, count=2)], facts=[fact("area", "Área da tela", "Area of the screen", "rr * bend_ / 57.2958 * h", "m2")])

# ------------------------------------------------------------------ leaves before the glass: they open and close
BLADE = [(0, 0), (0.0, -1.02), *[(0.985 * math.sin(math.radians(t)), -0.98 + 0.985 * math.cos(math.radians(t))) for t in range(52, 1, -10)]]  # one leaf of the iris hangs from its pin: a slice of the hole a little wider than its share, in shares of the hole
kinetic = recipe("kinetic_skin", "Facade that opens and closes", M + "units of 1 to 4 m on a frame 0.5 to 2 m before the glass; in the sun they close, in the shade they fold away", ["w", "h", "d"],
    [X(6, 1.2, 24), Y(4.5, 1.2, 18), Z(0.6, 0.35, 1.6), choice("style", "Sistema", "System", "star", ("star", "Pirâmides que se abrem", "Pyramids that open"), ("iris", "Íris de lâminas", "Iris of thin leaves")), length("size", "Lado do módulo", "Side of a unit", 1.5, 0.8, 4, step=0.05), METAL("alu_white", "Estrutura", "Frame"), PAINT("brass", "Folhas", "Leaves", "leaf"), stuff("glass", "Vidro", "Glass", "glass_blue", "glass")],
    [# the glass behind and its frame
     box("w", "h", 0.02, [0, 0, "-d / 2 + 0.02"], "glass", ALL), box(0.05, "h", 0.06, ["-w / 2 + 0.025 + (w - 0.05) * i / nx", 0, "-d / 2 + 0.03"], "metal", MID, count="nx + 1"), box("w", 0.05, 0.06, [0, "(h - 0.05) * i / ny", "-d / 2 + 0.03"], "metal", MID, count="ny + 1"),
     # arms and the frame in front
     cyl(0.03, "zf + d / 2 - 0.02", ["-w / 2 + 0.05 + (w - 0.1) * (i % (nx + 1)) / nx", "0.05 + (h - 0.1) * floor(i / (nx + 1)) / ny - (zf + d / 2 - 0.02) / 2", "(zf - d / 2 + 0.02) / 2"], "metal", MID, count="(nx + 1) * (ny + 1)", turn=[90, 0, 0]), box(0.07, "h", 0.07, ["-w / 2 + 0.035 + (w - 0.07) * i / nx", 0, "zf"], "metal", ALL, count="nx + 1", round=0.008), box("w", 0.07, 0.07, [0, "(h - 0.07) * i / ny", "zf - 0.002"], "metal", ALL, count="ny + 1", round=0.008),
     # star: four triangles in two folds each, hinged on the four sides of the unit, their points meeting out in the middle
     on("style == 0", [*[prism(0.012, [[f"{s} * ((q % 2 == 0 ? a_ : b_) - 0.012)", 0], ["0", "sqrt((q % 2 == 0 ? b_ * b_ : a_ * a_) + ht * ht) - 0.02"], ["0", 0]][::s], [UX := "-w / 2 + sx * (floor(i / 4) % nx + 0.5) + (q == 1 ? a_ : q == 3 ? -a_ : 0)", UY := "sy * (floor(i / 4 / nx) + 0.5) + (q == 0 ? -b_ : q == 2 ? b_ : 0)", "zf + 0.045"], "leaf", ALL, count="4 * nu", let=dict(q="i % 4"), turn=["atan2(ht, q % 2 == 0 ? b_ : a_)", 0, "q * 90"], moves="leaves", round=0.002) for s in (1, -1)],
        tube(0.016, [["-(q % 2 == 0 ? a_ : b_) + 0.02", 0, 0], ["(q % 2 == 0 ? a_ : b_) - 0.02", 0, 0]], [UX, UY, "zf + 0.045"], "metal", MID, count="4 * nu", let=dict(q="i % 4"), turn=[0, 0, "q * 90"]), ball(0.035, ["-w / 2 + sx * (i % nx + 0.5)", "sy * (floor(i / nx) + 0.5)", "zf + 0.045 + ht"], "metal", MID, count="nu"), tube(0.012, [[0, 0, "zf + 0.045 + ht"], [0, 0, "-d / 2 + 0.05"]], ["-w / 2 + sx * (i % nx + 0.5)", "sy * (floor(i / nx) + 0.5)", 0], "steel_satin", MID, count="nu")]),
     # iris: a plate with a great round hole, a ring round it, eight curved blades that turn about pins on the ring
     on("style == 1", [box("w - 0.05", "h - 0.05", 0.02, [0, 0.025, "zf + 0.01"], "leaf", FAR), *[prism(0.03, [[f"{sx_} * a_", f"{sy_} * b_"], [0, f"{sy_} * b_"], *[[f"{sx_} * ri * {num(math.sin(math.radians(t)))}", f"{sy_} * ri * {num(math.cos(math.radians(t)))}"] for t in range(0, 91, 10)], [f"{sx_} * a_", 0]][::sx_ * sy_], ["-w / 2 + sx * (i % nx + 0.5)", "sy * (floor(i / nx) + 0.5)", "zf + 0.02"], "metal", MID, count="nu") for sx_ in (1, -1) for sy_ in (1, -1)], lathe([["ri - 0.02", 0], ["ri + 0.05", 0], ["ri + 0.05", 0.03], ["ri - 0.02", 0.03], ["ri - 0.02", 0]], ["-w / 2 + sx * (i % nx + 0.5)", "sy * (floor(i / nx) + 0.5)", "zf + 0.035"], "leaf", NEAR, count="nu", turn=[90, 0, 0], around=36),
        prism(0.004, [[f"ri * {num(x)}", f"ri * {num(y)}"] for x, y in BLADE], ["-w / 2 + sx * (u % nx + 0.5) + ri * 0.98 * sin(k * 45)", "sy * (floor(u / nx) + 0.5) + ri * 0.98 * cos(k * 45)", "zf - 0.014 + 0.0025 * k"], "leaf", MID, count="8 * nu", let=dict(u="floor(i / 8)", k="i % 8"), turn=[0, 0, "-k * 45"], moves="blades"),
        cyl(0.02, 0.05, ["-w / 2 + sx * (floor(i / 8) % nx + 0.5) + ri * 0.98 * sin((i % 8) * 45)", "sy * (floor(i / 8 / nx) + 0.5) + ri * 0.98 * cos((i % 8) * 45) - 0.025", "zf + 0.045"], "steel_satin", NEAR, count="8 * nu", turn=[90, 0, 0])])],
    dict(big="max(1, sqrt(w * h / (size * size * 42)))", nx="max(1, round(w / (size * big)))", ny="max(1, round(h / (size * big)))", nu="nx * ny", sx="(w) / nx", sy="h / ny", a_="sx / 2 - 0.035", b_="sy / 2 - 0.035", ht="min(max(a_, b_) * 0.49, d - 0.2)", zf="d / 2 - 0.08 - (style == 0 ? ht : 0.0)", ri="min(a_, b_) * 0.76"),
    mount=0.2, moving=[dict(id="leaves", name=two("Folhas", "Leaves"), kind="hinge", axis=["cos((i % 4) * 90)", "sin((i % 4) * 90)", 0], at=["-w / 2 + sx * (floor(i / 4) % nx + 0.5) + (i % 4 == 1 ? a_ : i % 4 == 3 ? -a_ : 0)", "sy * (floor(i / 4 / nx) + 0.5) + (i % 4 == 0 ? -b_ : i % 4 == 2 ? b_ : 0)", "zf + 0.045"], each="4 * nu", open=58, seconds=6, when="style == 0"), dict(id="blades", name=two("Íris", "Iris"), kind="hinge", axis=[0, 0, 1], at=["-w / 2 + sx * (floor(i / 8) % nx + 0.5) + ri * 0.98 * sin((i % 8) * 45)", "sy * (floor(i / 8 / nx) + 0.5) + ri * 0.98 * cos((i % 8) * 45)", "zf"], each="8 * nu", open=30, seconds=6, when="style == 1")],
    facts=[fact("units", "Módulos", "Units", "nu"), fact("area", "Área", "Area", "w * h", "m2")])
kinetic["parts"] = flat_list([p for p in kinetic["parts"] if p])

# ------------------------------------------------------------------ neon
LETTERS = {**S, "N": (0.72, [[[0, 0], [0, 1]], [[0.02, 0.96], [0.7, 0.04]], [[0.72, 0], [0.72, 1]]]), "Z": (0.64, [[[0, 1], [0.64, 1]], [[0.62, 0.96], [0.02, 0.04]], [[0, 0], [0.64, 0]]])}
broad = lambda text: sum(LETTERS[c][0] + 0.3 for c in text) - 0.3
NEON = [("hotel", "HOTEL"), ("cafe", "CAFE"), ("diner", "DINER"), ("open", "OPEN"), ("motel", "MOTEL"), ("bar", "BAR"), ("club", "CLUB"), ("pizza", "PIZZA")]
NWIDE = " : ".join(f"text == {k} ? {num(broad(b))}" for k, (_, b) in enumerate(NEON)) + " : 3"


def neon_word(cap, x0, y, z, make):
    """`make(line)` for every stroke of the chosen word; the letters are centred on x0 and stand on y."""
    out = []
    for n, (_, text) in enumerate(NEON):
        x = -broad(text) / 2
        for c in text:
            for line in LETTERS[c][1]:
                out += make([[f"{cap} * {num(x + q[0])}", f"{cap} * {num(q[1])}", 0] for q in eased(line)], [x0, y, z], f"text == {n}")
            x += LETTERS[c][0] + 0.3
    return out


sweep = lambda r, a0, a1, cx, cy, n=8: [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
RA = 0.585  # the bend of the arrow at the left end, in shares of the height of the sign
neon = recipe("neon_sign", "Neon sign", M + "glass tubes of 12 to 15 mm on posts of 4 cm every 30 to 40 cm, letters of 30 to 90 cm in raised troughs of painted sheet, bulbs of 25 W every 10 to 15 cm on the arrow, 2.50 m or more above the pavement", ["w", "h", "d"],
    [X(3.2, 1.4, 8), length("tall", "Altura do letreiro", "Height of the sign", 1.0, 0.5, 2.4, "y"), choice("text", "Palavra", "Word", "diner", *[(k, v, v) for k, v in NEON]), choice("fix", "Fixação", "Fixing", "pole", ("pole", "Em postes", "On poles"), ("wall", "Na parede", "On the wall")), length("up", "Altura livre", "Clear height", 2.6, 0.3, 8, step=0.1, when="fix == 0"), switch("arrow", "Seta com lâmpadas", "Arrow with bulbs", True), PAINT("painted_navy", "Caixa", "Box", "body"), PAINT("painted_red", "Seta e calhas", "Arrow and troughs", "second"), choice("tube_", "Cor do tubo", "Colour of the tube", "pink", ("pink", "Rosa", "Pink"), ("blue", "Azul", "Blue"), ("green", "Verde", "Green"), ("violet", "Violeta", "Violet"))],
    [# the box: sheet on a frame, its edge a bright strip
     prism("dp", [["-w / 2 + ox", "0", "hs * 0.12"], ["w / 2", "0", "hs * 0.12"], ["w / 2", "hb", "hs * 0.12"], ["-w / 2 + ox", "hb", "hs * 0.12"]], [0, "yb", "zb"], "body", ALL, round=0.006), prism("dp + 0.012", [["-w / 2 + ox + 0.03", "0.03", "hs * 0.11"], ["w / 2 - 0.03", "0.03", "hs * 0.11"], ["w / 2 - 0.03", "hb - 0.03", "hs * 0.11"], ["-w / 2 + ox + 0.03", "hb - 0.03", "hs * 0.11"]], [0, "yb", "zb"], "chrome", ALL, holes=[[["-w / 2 + ox + 0.05", "0.05", "hs * 0.10"], ["w / 2 - 0.05", "0.05", "hs * 0.10"], ["w / 2 - 0.05", "hb - 0.05", "hs * 0.10"], ["-w / 2 + ox + 0.05", "hb - 0.05", "hs * 0.10"]]]),
     # the word: a trough of sheet round each stroke, the tube in it
     neon_word("cap", "ox * 0.8", "yb + (hb - cap) / 2", "zb + dp / 2 + 0.022", lambda line, at, when: [tube("cap * 0.085", line, at, "second", ALL, section="square", when=when), tube("cap * 0.066", line, [at[0], at[1], "zb + dp / 2 + 0.024 + cap * 0.022"], "alu_white", MID, section="square", when=when)]),
     *[on(f"tube_ == {k}", neon_word("cap", "ox * 0.8", "yb + (hb - cap) / 2", "zb + dp / 2 + 0.05 + cap * 0.085", lambda line, at, when: [tube(0.0085, line, at, m, ALL, when=when)])) for k, m in enumerate(("neon_pink", "neon_blue", "neon_green", "neon_violet"))],
     # two tubes round the edge
     *[on(f"tube_ == {k}", [part("tube", m, ALL, [0, "yb", "zb + dp / 2 + 0.03"], radius=0.0075, path=[["-w / 2 + ox + 0.10 + hs * 0.06", "0.10", 0], ["w / 2 - 0.10 - hs * 0.06", "0.10", 0], ["w / 2 - 0.10", "0.10 + hs * 0.06", 0], ["w / 2 - 0.10", "hb - 0.10 - hs * 0.06", 0], ["w / 2 - 0.10 - hs * 0.06", "hb - 0.10", 0], ["-w / 2 + ox + 0.10 + hs * 0.06", "hb - 0.10", 0], ["-w / 2 + ox + 0.10", "hb - 0.10 - hs * 0.06", 0], ["-w / 2 + ox + 0.10", "0.10 + hs * 0.06", 0], ["-w / 2 + ox + 0.10 + hs * 0.06", "0.10", 0]])]) for k, m in enumerate(("neon_blue", "neon_pink", "neon_pink", "neon_green"))], cyl(0.006, 0.03, ["-w / 2 + ox + 0.2 + (w - ox - 0.4) * (i % 6) / 5", "yb + (i < 6 ? 0.10 : hb - 0.10) - 0.015", "zb + dp / 2 + 0.012"], "porcelain", NEAR, count=12, turn=[90, 0, 0]),
     # the arrow
     on("arrow", [
        *[prism(0.09, [[x, y] for x, y in ring], [0, "yt", "za"], "second", ALL, round=0.005) for ring in (
            [["-w / 2 + hs * 0.68", "-hs * 0.09"], ["w / 2 - hs * 0.05", "-hs * 0.09"], ["w / 2 - hs * 0.05", "hs * 0.09"], ["-w / 2 + hs * 0.68", "hs * 0.09"]],
            [*[[f"-w / 2 + hs * {num(0.68 + x)}", f"hs * {num(y)}"] for x, y in sweep(RA + 0.09, 90, 270, 0, -RA, 12)], *[[f"-w / 2 + hs * {num(0.68 + x)}", f"hs * {num(y)}"] for x, y in sweep(RA - 0.09, 270, 90, 0, -RA, 12)]],
            [["-w / 2 + hs * 0.68", f"-hs * {num(2 * RA + 0.09)}"], ["-w / 2 + hs * 1.02", f"-hs * {num(2 * RA + 0.09)}"], ["-w / 2 + hs * 1.02", f"-hs * {num(2 * RA + 0.24)}"], ["-w / 2 + hs * 1.40", f"-hs * {num(2 * RA)}"], ["-w / 2 + hs * 1.02", f"-hs * {num(2 * RA - 0.24)}"], ["-w / 2 + hs * 1.02", f"-hs * {num(2 * RA - 0.09)}"], ["-w / 2 + hs * 0.68", f"-hs * {num(2 * RA - 0.09)}"]])],
        *[q for x, y, many, let in (("w / 2 - hs * 0.13 - (w - hs * 0.81) * i / (nb1 - 1)", "0", "nb1", None), (f"-w / 2 + hs * 0.68 - hs * {num(RA)} * sin(180 * (i + 1) / (nb2 + 1))", f"-hs * {num(RA)} + hs * {num(RA)} * cos(180 * (i + 1) / (nb2 + 1))", "nb2", None), ("-w / 2 + hs * 0.68 + hs * 0.66 * i / (nb3 - 1)", f"-hs * {num(2 * RA)}", "nb3", None))
          for q in (cyl(0.026, 0.018, [x, f"yt + {y} - 0.009", "za + 0.054"], "chrome", MID, count=many, turn=[90, 0, 0]), ball(0.026, [x, f"yt + {y}", "za + 0.081"], "lamp_warm_", ALL, count=many))]]),
     # what holds it
     on("fix == 0", [cyl(0.075, "h - 0.05", ["(i == 0 ? -1 : 1) * (w - ox) * 0.3 + ox / 2", 0, "zb - dp / 2 - 0.075"], "graphite", ALL, count=2, round=0.01), cyl(0.15, 0.025, ["(i == 0 ? -1 : 1) * (w - ox) * 0.3 + ox / 2", 0, "zb - dp / 2 - 0.075"], "graphite", MID, count=2), box("(w - ox) * 0.6 + 0.2", 0.06, 0.04, ["ox / 2", "yb + (i == 0 ? 0.12 : hb - 0.2)", "zb - dp / 2 - 0.02"], "graphite", MID, count=2)]), on("fix == 1", [box(0.05, "hb - 0.2", 0.07, ["(i == 0 ? -1 : 1) * (w - ox) * 0.3 + ox / 2", "yb + 0.1", "-d / 2 + 0.035"], "graphite", MID, count=2)])],
    dict(hs="min(tall, w * 0.66)", ox="arrow ? hs * 0.26 : 0", up_="fix == 0 ? up : 0", low="arrow ? hs * 0.42 : 0", yb="up_ + low", hb="hs * 0.92", yt="yb + hb + hs * 0.10", h="yb + hb + (arrow ? hs * 0.19 + 0.03 : 0.0) + 0.02", dp="0.16", d="fix == 0 ? 0.58 : 0.4", zb="d / 2 - 0.12 - dp / 2 - (arrow ? 0.06 : 0)", za="zb + dp / 2 + 0.05", wd=NWIDE, cap="min(hb * 0.52, (w - ox * 1.6 - 0.5) / wd)", nb1="max(3, round((w - hs * 0.81) / 0.13))", nb2="max(3, round(hs * 1.84 / 0.13))", nb3="max(3, round(hs * 0.66 / 0.12))"),
    fixed="z", mount=0, over=0.05, lights=[dict(at=["-w / 4 + w / 2 * i", "yb + hb / 2", "d / 2 + 0.3"], lumens=400, kelvin=3000, count=2)], facts=[fact("clear", "Altura livre", "Clear height", "up_", "m")])

# ------------------------------------------------------------------ a room in a box: it hangs on a wall or a core, beside and above others
ring_ = lambda r, n=28, y="yw": [[f"{r} * {num(math.cos(2 * math.pi * k / n))}", f"{y} + {r} * {num(math.sin(2 * math.pi * k / n))}"] for k in range(n)]
rim = lambda x, y, r: [[f"-w / 2 + {x}", f"{y}", r], [f"w / 2 - {x}", f"{y}", r], [f"w / 2 - {x}", f"h - {y}", r], [f"-w / 2 + {x}", f"h - {y}", r]]
capsule = recipe("capsule", "Room capsule", M + "a room of 2.3 by 3.8 by 2.1 m welded in light steel, one round window of 1.30 m, hung by four bolts on a core, 10 to 30 cm from the next", ["w", "h", "d"],
    [X(2.5, 2.2, 3.6), Y(2.5, 2.3, 3.2), Z(4.0, 3.0, 6), length("rw", "Diâmetro da janela", "Diameter of the window", 1.3, 0.8, 1.8, step=0.05), choice("window", "Janela", "Window", "round", ("round", "Redonda", "Round"), ("square", "Quadrada, cantos redondos", "Square, rounded corners")), switch("blind", "Persiana em leque", "Fan blind", False), PAINT("alu_white", "Casca", "Shell", "shell"), stuff("inside", "Interior", "Inside", "plastic_white", "wood paint plastic laminate"), switch("lit", "Luz acesa", "Light on", True)],
    [# the shell: a tube of plate, its front with the hole, its back
     prism("d - 0.06", rim("0", "0", 0.09), [0, 0, -0.03], "shell", ALL, holes=[rim("0.09", "0.09", 0.05)], round=0.012), *[prism(0.07, rim("0.012", "0.012", 0.08), [0, 0, "d / 2 - 0.045"], "shell", ALL, holes=[hole], when=f"window == {k}", round=0.01) for k, hole in enumerate((ring_("r_"), [["-r_", "yw - r_", 0.16], ["r_", "yw - r_", 0.16], ["r_", "yw + r_", 0.16], ["-r_", "yw + r_", 0.16]]))], box("w - 0.16", "h - 0.16", 0.05, [0, 0.08, "-d / 2 + 0.03"], "inside", ALL),
     # seams of the plates, bolts, brackets
     part("tube", "shell", MID, [0, 0, "-d / 2 + 0.5 + (d - 1.0) * i / 2"], points=[[-0.004, -0.02], [0.008, -0.012], [0.008, 0.012], [-0.004, 0.02]], path=[["-w / 2 + 0.09", 0, 0], ["w / 2 - 0.09", 0, 0], ["w / 2", 0.09, 0], ["w / 2", "h - 0.09", 0], ["w / 2 - 0.09", "h", 0], ["-w / 2 + 0.09", "h", 0], ["-w / 2", "h - 0.09", 0], ["-w / 2", 0.09, 0], ["-w / 2 + 0.09", 0, 0]], count=3), box(0.22, 0.2, 0.16, ["(i % 2 == 0 ? -1 : 1) * (w / 2 - 0.35)", "i < 2 ? -0.10 : h - 0.10", "-d / 2 + 0.08"], "graphite", MID, count=4, round=0.01),
     # the window: ring, glass, gasket
     on("window == 0", [lathe([["r_ - 0.03", 0], ["r_ + 0.05", 0], ["r_ + 0.06", 0.012], ["r_ + 0.05", 0.03], ["r_ - 0.01", 0.034], ["r_ - 0.03", 0.02], ["r_ - 0.03", 0]], [0, "yw", "d / 2 - 0.02"], "graphite", ALL, turn=[90, 0, 0], around=36), cyl("r_ - 0.02", 0.012, [0, "yw - 0.006", "d / 2 - 0.035"], "glass", ALL, turn=[90, 0, 0]), cyl(0.009, 0.01, ["(r_ + 0.03) * sin(i * 30)", "yw + (r_ + 0.03) * cos(i * 30) - 0.005", "d / 2 + 0.013"], "steel_satin", NEAR, count=12, turn=[90, 0, 0])]),
     on("window == 1", [prism(0.035, [["-r_ - 0.05", "yw - r_ - 0.05", 0.2], ["r_ + 0.05", "yw - r_ - 0.05", 0.2], ["r_ + 0.05", "yw + r_ + 0.05", 0.2], ["-r_ - 0.05", "yw + r_ + 0.05", 0.2]], [0, 0, "d / 2 - 0.004"], "graphite", ALL, holes=[[["-r_ + 0.03", "yw - r_ + 0.03", 0.13], ["r_ - 0.03", "yw - r_ + 0.03", 0.13], ["r_ - 0.03", "yw + r_ - 0.03", 0.13], ["-r_ + 0.03", "yw + r_ - 0.03", 0.13]]], round=0.004), prism(0.012, [["-r_", "yw - r_", 0.15], ["r_", "yw - r_", 0.15], ["r_", "yw + r_", 0.15], ["-r_", "yw + r_", 0.15]], [0, 0, "d / 2 - 0.04"], "glass", ALL)]),
     # the blind: a fan of folded paper on the middle of the glass
     on("blind", [prism(0.004, [["0", "0.0"], *[[f"(r_ - 0.05) * {num(math.sin(math.radians(a)))}", f"(r_ - 0.05) * {num(math.cos(math.radians(a)))}"] for a in (7.5, 0, -7.5)]], [0, "yw", "d / 2 - 0.09"], "paper_white", MID, count=24, turn=["(i % 2 == 0 ? 5 : -5)", 0, "i * 15"]), cyl(0.05, 0.02, [0, "yw - 0.01", "d / 2 - 0.085"], "graphite", MID, turn=[90, 0, 0])]),
     # inside: lining, floor, bed under the window, the wall of cupboards with its fold-down desk, the wet cell
     box("w - 0.18", 0.03, "d - 0.14", [0, 0.09, -0.02], "mat_grey", ALL), box(0.012, "h - 0.22", "d - 0.2", [f"{sg} * (w / 2 - 0.098)", 0.11, -0.03], "inside", ALL, count=2), box("w - 0.2", 0.012, "d - 0.2", [0, "h - 0.105", -0.03], "inside", ALL),
     box("w - 0.2", 0.38, 0.95, [0, 0.12, "d / 2 - 0.6"], "inside", MID, round=0.02), box("w - 0.22", 0.14, 0.92, [0, 0.5, "d / 2 - 0.6"], "cotton_white", MID, round=0.05), puff(0.6, 0.12, 0.38, ["-w / 2 + 0.45", 0.62, "d / 2 - 0.6"], "cotton_white", MID), box("w * 0.55", 0.05, 0.94, ["w * 0.18", 0.62, "d / 2 - 0.6"], "cloth_red", MID, round=0.02),
     box(0.45, "h - 0.24", "d - 2.3", ["w / 2 - 0.33", 0.12, "-0.15"], "inside", MID, round=0.012), box(0.012, 0.42, "(d - 2.3) / 3 - 0.02", ["w / 2 - 0.56", "0.2 + 0.47 * floor(i / 3)", "-0.15 + (d - 2.3) * ((i % 3) - 1) / 3"], "shell", NEAR, count=12, round=0.006), box(0.5, 0.03, "(d - 2.3) * 0.6", ["w / 2 - 0.8", 0.84, "-0.15"], "graphite", MID, round=0.006), cyl(0.09, 0.012, ["w / 2 - 0.562", "h - 0.52", "-0.15"], "screen_mist", NEAR, turn=[0, 0, 90]),
     box("1.05", "h - 0.24", 1.05, ["-w / 2 + 0.63", 0.12, "-d / 2 + 0.58"], "shell", MID, round=0.1), cyl(0.12, 0.01, [0, "h - 0.115", 0.1], "lamp_strip", MID, when="lit")],
    dict(r_="min(rw, min(w - 0.5, h - 0.7)) / 2", yw="h * 0.52"),
    over=0.12, mount=0.6, lights=[dict(at=[0, "h - 0.25", 0.1], lumens=900, kelvin=3000, when="lit")], anchors=[anchor("bed", "lie", [0, 0.66, "d / 2 - 0.6"], 0)], facts=[fact("area", "Área interna", "Floor inside", "(w - 0.2) * (d - 0.2)", "m2")])

if __name__ == "__main__":
    save(panel, media, kinetic, neon, capsule)
