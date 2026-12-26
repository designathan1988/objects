"""build.roofs of other lands. Each was drawn from photographs (tools/photos.py). Usage: python3 tools/make.py roofs_world.py
y = 0 is the top of the walls; `w` and `d` are measured over the walls, the eaves come on top."""
import math
import re

from lib import *
from limits import held

M = "Usual sizes: "
W = lambda d=6, lo=2.5, hi=30, pt="Largura (sem o beiral)", en="Width (without eaves)": length("w", pt, en, d, lo, hi, "x")
D = lambda d=4.5, lo=2.5, hi=24, pt="Profundidade (sem o beiral)", en="Depth (without eaves)": length("d", pt, en, d, lo, hi, "z")
H = lambda d, lo, hi, pt="Altura do telhado", en="Roof height": length("h", pt, en, d, lo, hi, "y")
EAVE = lambda d=0.8, lo=0.3, hi=1.8: length("eave", "Beiral", "Eaves", d, lo, hi, step=0.05)
TILES = lambda d, pt="Telhas", en="Tiles", kinds="roofing asia sheet metal": stuff("tile", pt, en, d, kinds)
WOOD = lambda d="oak_smoked", pt="Madeiramento", en="Timber", id="wood", when=None: stuff(id, pt, en, d, "wood paint", when)
WALL = lambda d="wall_white", pt="Parede do oitão", en="Gable wall", id="body", when=None: stuff(id, pt, en, d, "wall wood masonry stone plaster", when)
METAL = lambda d="brass", pt="Remate", en="Finial", id="metal", when=None: stuff(id, pt, en, d, "metal paint asia", when)
sg = "(i == 0 ? -1 : 1)"
sweep = lambda points, path, m, lv=NEAR, at=(0, 0, 0), **k: part("tube", m, lv, at, points=points, path=path, **k)
rect = lambda a, b, x=0, y=0: [[f"{x} - ({a}) / 2", f"{y} - ({b}) / 2"], [f"{x} + ({a}) / 2", f"{y} - ({b}) / 2"], [f"{x} + ({a}) / 2", f"{y} + ({b}) / 2"], [f"{x} - ({a}) / 2", f"{y} + ({b}) / 2"]]
when_ = lambda c, parts: [{**p, "when": f"({p['when']}) && ({c})" if "when" in p else c} for p in flat_list([parts])]


def circle(r, k, x=0, y=0, start=0):
    return [[f"{x} + ({r}) * {math.cos(math.radians(start + 360 * j / k)):.4f}", f"{y} + ({r}) * {math.sin(math.radians(start + 360 * j / k)):.4f}"] for j in range(k)]


def lbox(w, h, d, x, y, z, yaw, m, lv=NEAR, **k):
    """aa box told in the axes of one side of the roof: x along its eaves, z outwards."""
    return box(w, h, d, [f"({x}) * cos({yaw}) + ({z}) * sin({yaw})", y, f"({z}) * cos({yaw}) - ({x}) * sin({yaw})"], m, lv, turn=[0, yaw, 0], **k)


# ------------------------------------------------------------------ curved eaves
# One side of the roof is told in its own axes: `t` metres in from the eaves, `x` along them, `a` metres from the nearer corner. Its height is
# surf(t, a): a hollow slope, and what the corners rise. Because it looks only at t and a, two sides meet along their hip by themselves.
surf = lambda t, a: f"(ye + rise * ((1 - hol) * ({t}) / tt + hol * pow(({t}) / tt, 2)) + up * pow(max(0, 1 - ({a}) / zz), 2))"
SPREAD = [-1, -0.72, -0.4, 0, 0.4, 0.72, 1]
frac = lambda m, cols: f"(({m}) / {cols / 2} - 1) * (1.24 - 0.24 * abs(({m}) / {cols / 2} - 1))"
PAN = [["-px / 2 - 0.02", "-0.045 - kx * (px / 2 + 0.02)"], ["px / 2 + 0.02", "-0.045 + kx * (px / 2 + 0.02)"], [0.085, "kx * 0.085"], [0.045, "0.08 + kx * 0.045"], [-0.045, "0.08 - kx * 0.045"], [-0.085, "-kx * 0.085"]]  # leaning as the eaves rise, so that no gap opens


def curved_side(rows_let, rows, disc=True, segs=4, tile="tile", rafters=True):
    """Rows of round tiles, each one running up its side as far as the hip, the ridge or the gable. `rows_let` gives, for copy i: `yaw`, `P` (half the eaves),
    `Q` (from the middle to the eaves), `x`, `px` and `tm` (how far the row runs)."""
    let = {**rows_let, "a": "P - abs(x)", "kx": "(x < 0 ? -1 : 1) * 2 * up / zz * max(0, 1 - a / zz)"}
    out = [sweep(PAN, [["x", surf(f"tm * {j / segs}", "a"), f"Q - tm * {j / segs}"] for j in range(segs + 1)], tile, NEAR, let=let, count=rows, turn=[0, "yaw", 0])]
    if disc:
        out.append(prism(0.03, circle(0.092, 6, "x", surf(0, "a") + " + 0.02", 0), ["(Q + 0.012) * sin(yaw)", 0, "(Q + 0.012) * cos(yaw)"], "disc", NEAR, let=let, count=f"({rows}) > 130 ? 0 : {rows}", turn=[0, "yaw", 0]))
    return out


BY_ROW = dict(sd="i < 2 * nx ? floor(i / nx) : 2 + floor((i - 2 * nx) / nz)", k="sd < 2 ? i % nx : (i - 2 * nx) % nz", P="sd < 2 ? aa : bb", Q="sd < 2 ? bb : aa", px="2 * P / (sd < 2 ? nx : nz)", yaw="sd < 2 ? sd * 180 : sd * 180 - 270", x="-P + px * (k + 0.5)", tm="sd < 2 ? (P - abs(x) < g ? P - abs(x) : tt) : min(g, P - abs(x))")
SIDE = dict(yaw="i < 2 ? i * 180 : i * 180 - 270", P="i < 2 ? aa : bb", Q="i < 2 ? bb : aa")
sides_ = "(g > 0.05 ? 4 : 2)"


def panels(m, drop, lv, bands=3, cols=4):
    """The deck under the tiles, or the tiles themselves seen from further away."""
    let = dict(e="floor(i / %d)" % (cols * bands), yaw="e < 2 ? e * 180 : e * 180 - 270", P="e < 2 ? aa : bb", Q="e < 2 ? bb : aa", c=f"i % {cols}", j=f"floor(i / {cols}) % {bands}",
               run="e < 2 ? tt : g", cut_="e < 2 && g > 0.05 && g < tt - 0.05 ? 1 : 0", t1="cut_ ? (j == 0 ? 0 : j == 1 ? g : (g + tt) / 2) : run * j / 3", t2="cut_ ? (j == 0 ? g : j == 1 ? (g + tt) / 2 : tt) : run * (j + 1) / 3",
               p1="P - min(t1, g)", p2="P - min(t2, g)", f1=frac("c", cols), f2=frac("c + 1", cols))
    q = lambda f, p, t: [f"{f} * {p}", surf(t, f"P - abs({f} * {p})") + f" - {drop}", f"Q - {t}"]
    return sheet(0.02, [q("f2", "p1", "t1"), q("f1", "p1", "t1"), q("f1", "p2", "t2"), q("f2", "p2", "t2")], [0, 0, 0], m, lv, let=let, count=f"{cols * bands} * {sides_}", turn=[0, "yaw", 0])


edge_ = lambda drop, back, frac_=SPREAD: [[f"{f} * (P - {back})", surf(back, f"P - abs({f}) * P") + f" - {drop}", f"Q - {back}"] for f in frac_]


def timber(gap="0.44"):
    """What is seen from below: the board along the eaves, the rafters, the beam under each hip, the wall's plate."""
    r = {**SIDE_OF_RAFTER, "a": "P - abs(x)", "tr": "min(eave + 0.25, a - 0.05)"}
    q = lambda t: ["x", surf(t, "a") + " - dk - 0.075", f"Q - {t}"]
    return [sweep(rect(0.05, "dk + 0.02"), edge_("(0.05 + dk / 2)", 0.035), "wood", MID, let=SIDE, count=sides_, turn=[0, "yaw", 0]),
            sweep(rect(0.08, 0.1), [q("0.07"), q("tr")], "wood", NEAR, let=r, count=f"nrx * 2 + (g > 0.05 ? nrz * 2 : 0)", when="a > 0.35", turn=[0, "yaw", 0]),
            sweep(rect(0.14, 0.18), [[f"sx * (aa - {t})", surf(t, t) + " - dk - 0.12", f"sz * (bb - {t})"] for t in ("0.06", "(eave * 0.5)", "(eave + 0.2)")], "wood", MID, let=CORNERS, count="g > 0.05 ? 4 : 0"),
            prism(0.16, [["-(P - eave)", 0], ["P - eave", 0]] + [[f"{f} * (P - eave)", surf("eave", f"P - abs({f}) * (P - eave)") + " - dk - 0.02"] for f in reversed(SPREAD)], ["(Q - eave - 0.08) * sin(yaw)", 0, "(Q - eave - 0.08) * cos(yaw)"], "frieze", MID, let=SIDE, count=sides_, turn=[0, "yaw", 0]),
            box("w - 0.02", "0.2 + bk", "d - 0.02", [0, 0, 0], "frieze", FAR, hide="top bottom")]


SIDE_OF_RAFTER = dict(sd="i < 2 * nrx ? floor(i / nrx) : 2 + floor((i - 2 * nrx) / nrz)", k="sd < 2 ? i % nrx : (i - 2 * nrx) % nrz", P="sd < 2 ? aa : bb", Q="sd < 2 ? bb : aa", yaw="sd < 2 ? sd * 180 : sd * 180 - 270", x="-P + 2 * P * (k + 0.5) / (sd < 2 ? nrx : nrz)")
CORNERS = dict(sx="i % 2 == 0 ? -1 : 1", sz="i < 2 ? -1 : 1")


def brackets():
    """Blocks and arms, one on the other, that carry the eaves out from the wall (dougong). They stand in front of the plate, one set a bay."""
    let = dict(sd="i < 2 * (bx + 1) ? floor(i / (bx + 1)) : 2 + floor((i - 2 * bx - 2) / max(1, bz - 1))", k="sd < 2 ? i % (bx + 1) : 1 + (i - 2 * bx - 2) % max(1, bz - 1)", P="(sd < 2 ? aa : bb) - eave - 0.12", Q="(sd < 2 ? bb : aa) - eave", yaw="sd < 2 ? sd * 180 : sd * 180 - 270", x="-P + 2 * P * k / (sd < 2 ? bx : bz)")
    n = "make_ > 0 ? 2 * (bx + 1) + (g > 0.05 && bz > 1 ? 2 * (bz - 1) : 0) : 0"
    u = "bk / 5"
    y = lambda k: f"by + {u} * {k}"
    arm = lambda w, lo: [[f"x - {w} * 0.3", y(lo)], [f"x + {w} * 0.3", y(lo)], [f"x + {w} * 0.5", y(lo + 0.6)], [f"x + {w} * 0.5", y(lo + 1.7)], [f"x + {w} * 0.5 - 0.17", y(lo + 1.7)], [f"x + {w} * 0.5 - 0.2", y(lo + 1)], [f"x - {w} * 0.5 + 0.2", y(lo + 1)], [f"x - {w} * 0.5 + 0.17", y(lo + 1.7)], [f"x - {w} * 0.5", y(lo + 1.7)], [f"x - {w} * 0.5", y(lo + 0.6)]]
    across = lambda w, lo, z, m: prism(0.13, arm(w, lo), [f"({z}) * sin(yaw)", 0, f"({z}) * cos(yaw)"], m, NEAR, let=let, count=n, turn=[0, "yaw", 0])
    return [lbox(0.26, f"{u} * 1.1", 0.28, "x", "by", "Q + 0.14", "yaw", "wood", NEAR, let=let, count=n), across(0.72, 1.15, "Q + 0.14", "second"), across(0.86, 2.95, "Q + reach * 0.92", "second"),
            prism(0.12, [["Q", y(1.1)], ["Q + reach * 0.5", y(1.1)], ["Q + reach * 0.62", y(1.6)], ["Q + reach * 0.62", y(2.7)], ["Q + reach * 0.95", y(2.7)], ["Q + reach * 1.06", y(3.2)], ["Q + reach * 1.06", y(3.8)], ["Q", y(3.8)]], ["x * cos(yaw)", 0, "-x * sin(yaw)"], "second", NEAR, let=let, count=n, turn=[0, "yaw - 90", 0]),
            sweep(rect(0.13, 0.13), [[f"{f} * (P - eave + reach * 0.92)", surf("(eave - reach * 0.92)", f"P - abs({f}) * (P - eave + reach * 0.92)") + " - dk - 0.195", "Q - eave + reach * 0.92"] for f in SPREAD], "second", MID, let=SIDE, count=f"make_ > 0 ? {sides_} : 0", turn=[0, "yaw", 0])]


RIDGE = [["-0.17 * rs", -0.14], ["0.17 * rs", -0.14], ["0.15 * rs", "0.07 * rs"], ["0.09 * rs", "0.1 * rs"], ["0.09 * rs", "0.22 * rs"], ["0.12 * rs", "0.25 * rs"], ["0.07 * rs", "0.33 * rs"], ["-0.07 * rs", "0.33 * rs"], ["-0.12 * rs", "0.25 * rs"], ["-0.09 * rs", "0.22 * rs"], ["-0.09 * rs", "0.1 * rs"], ["-0.15 * rs", "0.07 * rs"]]
HIPCAP = [[-0.13, -0.12], [0.13, -0.12], [0.11, 0.07], [0.05, 0.17], [-0.05, 0.17], [-0.11, 0.07]]
CURL = [[-0.26, 0], [0.13, 0], [0.24, 0.2], [0.25, 0.46], [0.15, 0.68], [-0.02, 0.77], [-0.18, 0.71], [-0.23, 0.55], [-0.1, 0.52], [-0.04, 0.6], [0.06, 0.52], [0.05, 0.32], [-0.12, 0.2]]
LEAF = [[0, -0.42], [0.08, -0.22], [0.2, -0.18], [0.19, 0], [0.08, 0.08], [-0.08, 0.08], [-0.19, 0], [-0.2, -0.18], [-0.08, -0.22]]

asian = recipe("roof_asian", "Curved-eaves roof", M + "eaves of 80 cm to 1.80 m, bays of 3 to 5 m, round tiles every 25 to 36 cm, slopes hollow from 25 degrees at the eaves to 45 degrees at the ridge, corners raised 20 to 90 cm (China, Korea, Japan, Vietnam)", ["2 * aa", "h", "2 * bb"],
    [W(4), D(3), H(2.7, 2.2, 11), choice("form", "Forma", "Form", "hip_gable", ("hip_gable", "Quatro águas com oitão", "Hip and gable"), ("hip", "Quatro águas", "Hipped"), ("gable", "Duas águas", "Gabled")), EAVE(0.85, 0.6), length("lift", "Quanto os cantos sobem", "How far the corners rise", 0.45, 0, 1.2, step=0.05), ratio("curve", "Curva da água", "Hollow of the slope", 0.6),
     choice("carry", "Mísulas", "Brackets", "simple", ("none", "Nenhuma", "None"), ("simple", "Simples", "Simple"), ("double", "Duplas", "Double")), switch("figures", "Enfeites da cumeeira", "Ridge ornaments", True), TILES("asia_grey", kinds="asia roofing"), WOOD("painted_red", "Vigas e caibros", "Beams and rafters"), WOOD("painted_sage", "Braços das mísulas", "Bracket arms", "second", "carry != 0"), WALL("wall_white", "Oitão e friso", "Gable and frieze", "frieze")],
    [curved_side(BY_ROW, f"2 * nx + (g > 0.05 ? 2 * nz : 0)"), panels("wood", "dk", NEAR, cols=6), panels("tile", -0.01, FROM_MID),
     sweep([[-0.08, 0], [0.08, 0], [0.05, 0.075], [-0.05, 0.075]], [["x", surf(f"tm * {t}", "P - abs(x)"), f"Q - tm * {t}"] for t in (0, 0.5, 1)], "tile", [1, 1], let={**{a: b.replace("nx", "min(nx, 10)").replace("nz", "min(nz, 7)") for a, b in BY_ROW.items()}}, count="2 * min(nx, 10) + (g > 0.05 ? 2 * min(nz, 7) : 0)", turn=[0, "yaw", 0]),
     timber(), brackets(),
     # the ridge, and what stands on its ends
     sweep(RIDGE, [[f"{f} * rl", surf("tt", f"aa - abs({f}) * rl") + f" + {abs(f) ** 3:.3f} * 0.16", 0] for f in (-1, -0.7, -0.35, 0, 0.35, 0.7, 1)], "tile", MID, when="rl > 0.25"),
     sweep(rect("0.28 * rs", "0.36 * rs", 0, "0.12 * rs"), [[f"{f} * rl", surf("tt", f"aa - abs({f}) * rl") + f" + {abs(f) * 0.16}", 0] for f in (-1, 0, 1)], "tile", FAR, when="rl > 0.25"),
     prism("0.14 * rs", [[f"{x} * rs * 0.9", f"{y} * rs * 0.9", *[f"{r} * rs * 0.9" for r in q]] for x, y, *q in CURL], ["(i == 0 ? 1 : -1) * (rl - 0.1 * rs)", surf("tt", "aa - rl") + " + 0.27", 0], "disc", MID, turn=[0, "i * 180", 0], count="figures && rl > 0.6 ? 2 : 0", round=0.02),
     lathe([[0, 0], [0.24, 0], [0.26, 0.1], [0.12, 0.16], [0.16, 0.3], [0.2, 0.42], [0.12, 0.56], [0.04, 0.68], [0, 0.86]], [0, surf("tt", "aa - rl") + " - 0.05", 0], "disc", MID, when="rl <= 0.6"),
     # hips, and the ridges that run down beside a gable
     sweep(HIPCAP, [[f"sx * (aa - {t})", surf(t, f"max(0, {t})") + (" + 0.03" if t != "(-0.14)" else " + 0.12"), f"sz * (bb - {t})"] for t in ("(g * 0.98)", "(g * 0.66)", "(g * 0.36)", "(g * 0.12)", "(-0.14)")], "tile", MID, let=CORNERS, count="g > 0.05 ? 4 : 0"),
     sweep(rect(0.24, 0.24), [[f"sx * (aa - {t})", surf(t, f"max(0, {t})") + " + 0.06", f"sz * (bb - {t})"] for t in ("g", "(g * 0.4)", "(-0.1)")], "tile", FAR, let=CORNERS, count="g > 0.05 ? 4 : 0"),
     sweep(HIPCAP, [["sx * (rl - 0.18)", surf(t, "aa - rl + 0.18") + " + 0.03", f"sz * (bb - {t})"] for t in ("(tt - 0.05)", "(g0 + (tt - g0) * 0.66)", "(g0 + (tt - g0) * 0.33)", "(g0 + 0.02)")], "tile", MID, let={**CORNERS, "g0": "g > 0.05 ? g : 0"}, count="form == 1 ? 0 : 4"),
     *[prism(0.07, [[f"{x} * {s}", f"{y} * {s}", *[r * s for r in q]] for x, y, *q in CURL], [f"sx * ({x_})", y_, f"sz * ({z_})"], "disc", NEAR, let={**CORNERS, "g0": "g > 0.05 ? g : 0"}, turn=[0, yaw, 0], count=c) for s, x_, y_, z_, yaw, c in (
         (0.5, "aa - 0.12 - (1 - 0.3) * 0.3", surf("0.3", "0.3") + " + 0.15", "bb - 0.12 - (1 - 0.3) * 0.3", "atan2(-sz, sx)", "figures && g > 0.05 ? 4 : 0"), (0.55, "rl - 0.18", surf("(g0 + 0.25)", "aa - rl + 0.18") + " + 0.15", "bb - g0 - 0.25", "-90 * sz", "figures && form != 1 ? 4 : 0"))],
     # the gable: its wall, the boards along its edge, a carved drop under the peak
     prism(0.1, [["-(bb - gz)", "gy"], ["bb - gz", "gy"]] + [[f"{s}(bb - {t})", surf(t, "aa - gx") + " - dk - 0.02"] for s, t in (("", "gz"), ("", "(gz + (tt - gz) * 0.25)"), ("", "(gz + (tt - gz) * 0.5)"), ("", "(gz + (tt - gz) * 0.75)"), ("", "tt"), ("-", "(gz + (tt - gz) * 0.75)"), ("-", "(gz + (tt - gz) * 0.5)"), ("-", "(gz + (tt - gz) * 0.25)"), ("-", "gz"))], [f"{sg} * gx", 0, 0], "frieze", ALL, turn=[0, 90, 0], count="form == 1 ? 0 : 2"),
     sweep([[-0.03, -0.3], [0.03, -0.3], [0.03, -0.035], [-0.03, -0.035]], [["sx * (rl + 0.0)", surf(t, "aa - rl"), f"sz * (bb - {t})"] for t in ("(g0 + 0.03)", "(g0 + (tt - g0) * 0.33)", "(g0 + (tt - g0) * 0.66)", "tt")], "wood", MID, let={**CORNERS, "g0": "g > 0.05 ? g : 0"}, count="form == 1 ? 0 : 4"),
     prism(0.05, [[f"{x} * min(1.3, rs)", f"{y} * min(1.3, rs)", *q] for x, y, *q in LEAF], [f"{sg} * (rl + 0.05)", surf("tt", "aa - rl") + " - 0.32", 0], "disc", NEAR, turn=[0, 90, 0], count="form == 1 ? 0 : 2"),
     *[sweep(rect(0.16, 0.18), [["-(rl - 0.05)", y, f"{s} * ({z})"], ["rl - 0.05", y, f"{s} * ({z})"]], "wood", MID, when="form != 1") for s, z, y in ((1, "0", surf("tt", "aa") + " - 0.3"), (1, "(tt - g) * 0.45", surf("(tt - (tt - g) * 0.45)", "aa") + " - 0.24"), (-1, "(tt - g) * 0.45", surf("(tt - (tt - g) * 0.45)", "aa") + " - 0.24"))]],
    dict(aa="w / 2 + eave", bb="d / 2 + eave", tt="bb", hol="curve * 0.6", fe="(1 - hol) * eave / tt + hol * pow(eave / tt, 2)", make_="carry", reach="min(eave * 0.62, carry == 2 ? 0.95 : 0.6)", bk="carry == 0 ? 0.06 : carry == 1 ? 0.42 : 0.6", dk="0.13 + curve * 0.6 * h * 0.045 + min(lift, bb * 0.22) * 0.09", rs="clamp(h / 3.2, 0.8, 1.7)", fr="(1 - hol) * (eave - reach) / tt + hol * pow((eave - reach) / tt, 2)", rise="min((h - bk - 0.32 - dk - 0.33 * rs) / (1 - fr), h - 0.42 - 0.33 * rs)", ye="h - 0.17 - 0.33 * rs - rise", by="ye + rise * fr - dk - 0.15 - bk * 0.95", zz="bb * 0.95", up="min(lift, bb * 0.22)", g="form == 0 ? max(eave + 0.25, tt * 0.46) : form == 1 ? tt : 0", rl="form == 1 ? aa - tt : aa - g",
         gx="form == 0 ? rl - 0.42 : w / 2 - 0.06", gz="form == 0 ? g : eave", gy="form == 0 ? ye + rise * ((1 - hol) * g / tt + hol * pow(g / tt, 2)) - 0.12 : 0", pitch="max(0.42, 2 * (aa + bb) / 84)", nx="max(6, round(2 * aa / pitch))", nz="max(6, round(2 * bb / pitch))", nrx="max(5, min(28, round(2 * aa / 0.55)))", nrz="max(5, min(20, round(2 * bb / 0.55)))", bx="max(1, min(6, round(w / 1.7)))", bz="max(1, min(6, round(d / 1.7)))"),
    over=2.1, below=0.08, loose=True, facts=[fact("slope", "Inclinação média", "Mean slope", "rise / tt * 100", "%"), fact("rows", "Fileiras de telhas", "Rows of tiles", "2 * nx + (g > 0.05 ? 2 * nz : 0)")])
asian["params"].insert(-2, stuff("disc", "Discos e enfeites", "End discs and ornaments", "asia_grey", "asia roofing metal"))
held(asian, "d", "min(d, w)")


# ------------------------------------------------------------------ tiers: the same side, told for each tier
def tier(k):
    """The names `surf` looks for, for tier number `k`; `kk` is that number."""
    return dict(kk=k, last="kk > tiers - 1.5 ? 1 : 0", e="ev * (1 - 0.25 * kk / tiers)", hw="w / 2 * (1 - thin * kk / max(tiers - 1, 1))", hd="d / 2 * (1 - thin * kk / max(tiers - 1, 1))", aa="hw + e", bb="hd + e",
                tt="last ? bb : e + thin * w / 2 / max(tiers - 1, 1) + 0.04", hol="style == 0 ? 0.3 : 0.12", sl="last ? sl1 * 1.15 : sl1", rise="sl * tt", ye="y00 + kk * st + 0.2 - rise * ((1 - hol) * e / tt + hol * pow(e / tt, 2))", zz="bb * 0.95", up="lift * (1 - 0.3 * kk / tiers)", g="tt")


T_SIDE = lambda per: {**tier(f"floor(i / (4 * {per}))"), "sd": f"floor(i / {per}) % 4", "P": "sd < 2 ? aa : bb", "Q": "sd < 2 ? bb : aa", "yaw": "sd < 2 ? sd * 180 : sd * 180 - 270"}
T_CORNER = {**tier("floor(i / 4)"), "sx": "i % 2 == 0 ? -1 : 1", "sz": "i % 4 < 2 ? -1 : 1"}


def t_deck(m, drop, lv, cols):
    let = {**T_SIDE(cols), "c": f"i % {cols}", "f1": f"c / {cols} * 2 - 1", "f2": f"(c + 1) / {cols} * 2 - 1"}
    q = lambda f, t: [f"{f} * (P - {t})", surf(t, f"P - abs({f} * (P - {t}))") + f" - {drop}", f"Q - {t}"]
    return sheet(0.02, [q("f2", "0"), q("f1", "0"), q("f1", "tt"), q("f2", "tt")], [0, 0, 0], m, lv, let=let, count=f"tiers * {4 * cols}", turn=[0, "yaw", 0], when="style < 2")


ring_path = lambda a, b: [[f"-({a})", 0, b], [a, 0, b], [a, 0, f"-({b})"], [f"-({a})", 0, f"-({b})"], [f"-({a})", 0, b]]  # anticlockwise from above: an outline's x then points outwards
disc_ = lambda r, h, at, m, lv=NEAR, k=8, **more: prism(h, circle(r, k), [at[0], f"{at[1]} + ({h}) / 2", at[2]], m, lv, turn=[-90, 0, 0], **more)
tiers_ = recipe("roof_tier", "Tiered pagoda roof", M + "3 to 7 tiers in East Asia, each a tenth to a sixth narrower, a mast of nine rings a fifth of the height; 2 to 5 tiers on slanting struts in Nepal; 3 to 11 close tiers of palm fibre in Bali", ["2 * (w / 2 + ev)", "h", "2 * (d / 2 + ev)"],
    [W(3.2, 2, 12, "Largura da torre", "Width of the tower"), D(3.2, 2, 12, "Profundidade da torre", "Depth of the tower"), H(6.4, 5, 32, "Altura total", "Total height"), choice("style", "Tradição", "Tradition", "pagoda", ("pagoda", "Pagode de telhas", "Tiled pagoda"), ("nepal", "Nepalesa, com escoras", "Nepalese, on struts"), ("bali", "Balinesa, de fibra", "Balinese, palm fibre")), count("tiers", "Camadas", "Tiers", 3, 2, 9), EAVE(0.85, 0.4, 2), ratio("thin", "Quanto afina para cima", "How much it narrows", 0.4, 0.1, 0.7), length("lift", "Quanto os cantos sobem", "How far the corners rise", 0.25, 0, 0.8, step=0.05, when="style < 2"),
     only("style < 2", TILES("asia_grey", kinds="asia roofing")), stuff("fibre", "Fibra", "Fibre", "straw_black", "straw", "style == 2"), WOOD("painted_red"), WALL("wall_white", "Paredes entre as camadas", "Walls between the tiers"), METAL("brass", "Mastro e remates", "Mast and finials")],
    [sweep(PAN, [["x", surf(f"tm * {t}", "a"), f"Q - tm * {t}"] for t in (0, 0.45, 1)], "tile", NEAR, let={**T_SIDE("rn"), "px": "2 * P / rn", "x": "-P + px * (i % rn + 0.5)", "a": "P - abs(x)", "tm": "min(tt, a)", "kx": "(x < 0 ? -1 : 1) * 2 * up / zz * max(0, 1 - a / zz)"}, count="style < 2 ? tiers * 4 * rn : 0", turn=[0, "yaw", 0]),
     t_deck("wood", "(last ? 0.13 + hol * rise * 0.27 + up * 0.1 : 0.17)", NEAR, 3), t_deck("tile", -0.02, FROM_MID, 2),
     sweep(rect(0.05, 0.19), [[f"{f} * (P - 0.035)", surf("0.035", f"P - abs({f}) * P") + " - 0.125", "Q - 0.035"] for f in (-1, -0.6, 0, 0.6, 1)], "wood", MID, let=T_SIDE(1), count="style < 2 ? tiers * 4 : 0", turn=[0, "yaw", 0]),
     sweep(rect(0.07, 0.08), [["x", surf(t, "P - abs(x)") + " - (last ? 0.18 + hol * rise * 0.27 + up * 0.1 : 0.225)", f"Q - {t}"] for t in ("0.07", "min(e, P - abs(x) - 0.04)")], "wood", NEAR, let={**T_SIDE("rf"), "x": "-P + 2 * P * (i % rf + 0.5) / rf"}, count="style < 2 && tiers < 5 ? tiers * 4 * rf : 0", when="P - abs(x) > 0.3", turn=[0, "yaw", 0]),
     sweep(HIPCAP, [[f"sx * (aa - {t})", surf(t, f"max(0, {t})") + u, f"sz * (bb - {t})"] for t, u in (("(tt - 0.02)", ""), ("(tt * 0.5)", ""), ("(tt * 0.15)", ""), ("(-0.1)", " + 0.08"))], "tile", MID, let=T_CORNER, count="style < 2 ? tiers * 4 : 0"),
     sweep(rect(0.2, 0.22), [["-(aa - bb)", "ye + rise + 0.08", 0], ["aa - bb", "ye + rise + 0.08", 0]], "tile", ALL, let=tier("tiers - 1"), when="style < 2 && aa - bb > 0.1"),
     # palm fibre: one thick ring a tier, its edge cut square, its foot hanging in threads
     sweep([["-0.3", "-th_ - 0.02"], [0, "-th_"], [0.03, "-th_ * 0.45"], [-0.06, 0.04], ["-tt * 0.5", "rise * 0.46 + 0.04"], ["-tt + 0.01", "rise"], ["-tt + 0.01", "rise - 0.12"]], ring_path("aa", "bb"), "fibre", ALL, [0, "ye", 0], let=tier("i"), count="style == 2 ? tiers : 0"),
     part("card", "fibre", NEAR, [f"lx * cos(yaw) + (Q - 0.01) * sin(yaw)", "ye - th_ * 0.55", f"(Q - 0.01) * cos(yaw) - lx * sin(yaw)"], size=["2 * P / 6 * 1.25", "th_ * 0.75 + 0.05 * rand(i)"], let={**T_SIDE(6), "lx": "-P + 2 * P * (i % 6 + 0.5) / 6"}, count="style == 2 ? tiers * 24 : 0", turn=[-186, "yaw + 180", 0], picture="lawn"),
     box("2 * hw + 0.12", 0.1, "2 * hd + 0.12", [0, "y00 + kk * st - 0.02", 0], "wood", MID, let=tier("i"), count="tiers", round=0.006),
     # the tower between two roofs
     box("2 * hw", "st - 0.02", "2 * hd", [0, "y00 + (kk - 1) * st + 0.02", 0], "body", ALL, let=tier("i + 1"), count="tiers - 1", joined=True, hide="top bottom"),
     box(0.13, "st", 0.13, ["(i % 2 == 0 ? -1 : 1) * hw", "y00 + (kk - 1) * st", "(i % 4 < 2 ? -1 : 1) * hd"], "wood", MID, let=tier("1 + floor(i / 4)"), count="tiers < 7 ? (tiers - 1) * 4 : 0", hide="top bottom", grain="y"),
     lbox("(P - e) * 1.56", "clamp(st - 0.45 - thin * w / 2 / max(tiers - 1, 1) * sl1, 0.12, 1.9)", 0.04, 0, "y00 + kk * st - 0.1 - clamp(st - 0.45 - thin * w / 2 / max(tiers - 1, 1) * sl1, 0.12, 1.9)", "Q - e + 0.015", "yaw", "ebonised", ALL, let=T_SIDE(1), hide="back top bottom left right", count="tiers * 4", when="kk > 0"),
     lbox(0.03, "clamp(st - 0.45 - thin * w / 2 / max(tiers - 1, 1) * sl1, 0.12, 1.9)", 0.05, "(i % 5 - 2) * (P - e) * 0.3", "y00 + kk * st - 0.1 - clamp(st - 0.45 - thin * w / 2 / max(tiers - 1, 1) * sl1, 0.12, 1.9)", "Q - e + 0.03", "yaw", "wood", NEAR, let=T_SIDE(5), count="tiers < 6 ? tiers * 20 : 0", when="kk > 0", hide="top bottom back"),
     box("w", "y00 + 0.1", "d", [0, 0, 0], "body", ALL, joined=True),
     # Nepal: carved struts that lean out from the wall and hold the eaves
     sweep(rect(0.07, 0.12), [["x", "y00 + kk * st - 0.5 * st", "Q - e + 0.02"], ["x", surf("e * 0.35", "P - abs(x)") + " - 0.24", "Q - e * 0.35"]], "wood", MID, let={**T_SIDE(4), "x": "(i % 4 - 1.5) / 1.5 * (P - e - 0.08)"}, count="style == 1 ? min(tiers, 5) * 16 : 0", when="kk > 0", turn=[0, "yaw", 0]),
     # the mast
     cyl("0.03 * sc", "hs", [0, "yt", 0], "metal", ALL, top="0.012 * sc"), disc_("(0.2 - 0.011 * i) * sc", "0.035 * sc", [0, "yt + hs * (0.24 + 0.055 * i)", 0], "metal", NEAR, count="style == 0 ? 9 : 0"), cyl("0.17 * sc", "hs * 0.5", [0, "yt + hs * 0.22", 0], "metal", [1, 1], when="style == 0", top="0.1 * sc"),
     lathe([[0, 0], ["0.2 * sc", 0], ["0.16 * sc", "0.12 * sc"], ["0.15 * sc", "0.24 * sc"], ["0.04 * sc", "0.36 * sc"]], [0, "yt - 0.06", 0], "metal", MID), lathe([[0, 0], ["0.06 * sc", "0.05 * sc"], ["0.05 * sc", "0.13 * sc"], [0, "0.24 * sc"]], [0, "yt + hs - 0.14 * sc", 0], "metal", NEAR, when="style < 2")],
    dict(ev="min(eave, h / tiers * 0.7)", hs="h * (style == 0 ? 0.2 : style == 1 ? 0.12 : 0.1)", sl0="style == 0 ? 0.52 : style == 1 ? 0.7 : 0.75", bl="min(w, d) / 2 * (1 - thin) + ev * 0.75", sl1="min(sl0, 0.6 * (h - hs) / (tiers * (ev + 0.3)))", y00="sl1 * ev * 0.85", st="(h - hs - 0.2 - y00 - sl1 * 1.15 * (min(w, d) / 2 * (1 - thin))) / (tiers - 1)", yt="h - hs", th_="min(0.3, st * 0.35)", sc="clamp(h / 7, 0.8, 2.2)", rn="max(5, min(floor(210 / (4 * tiers)), round((w + 2 * ev) / 0.44)))", rf="max(3, min(8, round((w + 2 * ev) / 0.7)))"),
    over="style == 2 ? max(w, h) : 2.4", loose=True, facts=[fact("tiers_n", "Camadas", "Tiers", "tiers")])
held(tiers_, "d", "min(d, w)")

# ------------------------------------------------------------------ straight slopes laid in courses
def shell(name, line, t):
    """A profile (z, y) from one eaves to the other, and the same one `t` further in, mitred: `let` sums and the closed outline for a prism turned to run along x."""
    let, inner = {}, []
    for k, ((a, b), (c, e)) in enumerate(zip(line, line[1:])):
        let[f"{name}l{k}"] = f"sqrt((({c}) - ({a})) * (({c}) - ({a})) + (({e}) - ({b})) * (({e}) - ({b})))"
        let[f"{name}u{k}"], let[f"{name}v{k}"] = f"(({e}) - ({b})) / {name}l{k}", f"(({a}) - ({c})) / {name}l{k}"  # outwards
    last = len(line) - 2
    for k, (a, b) in enumerate(line):
        p, q = max(k - 1, 0), min(k, last)
        let[f"{name}m{k}"] = f"({t}) / (1 + {name}u{p} * {name}u{q} + {name}v{p} * {name}v{q})"
        inner.append([f"({a}) - ({name}u{p} + {name}u{q}) * {name}m{k}", f"({b}) - ({name}v{p} + {name}v{q}) * {name}m{k}"])
    return let, inner


mirror = lambda half: half + [[f"-({z})", y] for z, y in reversed(half[:-1])]
COURSE = 0.3


def courses(z1, y1, z2, y2, half, m="tile", cond="1", step=COURSE, lv=NEAR, both=2, most=24, x="0", yaw="0"):
    """Courses of tiles or shingles from (z1, y1) at the eaves to (z2, y2), each lying on the one below. `half`: half the width at the share `u` of the way."""
    let = dict(l_=f"sqrt((({z1}) - ({z2})) * (({z1}) - ({z2})) + (({y2}) - ({y1})) * (({y2}) - ({y1})))", c_=f"max(2, min({most}, round(l_ / {step})))", j="i % c_", s=f"i < c_ ? 1 : -1", u="(j + 0.42) / c_", lean=f"atan2(({y2}) - ({y1}), ({z1}) - ({z2}))",
               z_=f"({z1}) + (({z2}) - ({z1})) * u + 0.016 * sin(lean)", y_=f"({y1}) + (({y2}) - ({y1})) * u + 0.016 * cos(lean)")
    return box(f"2 * ({half})", 0.024, "l_ / c_ * 1.12", [f"({x}) * cos({yaw}) + s * z_ * sin({yaw})", "y_ - 0.012", f"s * z_ * cos({yaw}) - ({x}) * sin({yaw})"], m, lv, let=let, count=f"({cond}) ? {both} * max(2, min({most}, round(sqrt((({z1}) - ({z2})) * (({z1}) - ({z2})) + (({y2}) - ({y1})) * (({y2}) - ({y1}))) / {step}))) : 0", turn=["s * (lean - 2.6)", yaw, 0], hide="bottom", grain="x")


def ribs(line, half, m="tile", cond="1", gap=0.45):
    """The standing seams of a metal roof, up one side and down the other."""
    c = f"min(60, max(2, round(2 * ({half}) / {gap})))"
    return sweep(rect(0.022, 0.05, 0, 0.02), [[0, y, z] for z, y in line], m, NEAR, [f"-({half}) + 0.02 + (2 * ({half}) - 0.04) * i / {c}", 0, 0], count=f"({cond}) ? {c} + 1 : 0")


SKIN = lambda d="shingle": choice("cover", "Cobertura", "Covering", d, ("shingle", "Telhas em fiadas", "Tiles in courses"), ("seam", "Metal com emendas", "Standing-seam metal"))
ends = "(i == 0 ? -1 : 1)"


def gable_door(y, wide, tall, x):
    """A pair of leaves in each gable; the wall has a hole there."""
    let = dict(s_="i < 2 ? -1 : 1", q_="i % 2 == 0 ? -1 : 1")
    leaf = lambda w, h, d, dz, dy, m, **k: box(d, h, w, [f"s_ * ({x} + 0.02)", f"{y} + {dy}", f"q_ * ({dz})"], m, MID, let=let, moves="door", **k)
    return [leaf(f"{wide} / 2 - 0.006", f"{tall}", 0.035, f"{wide} / 4", "0", "trim", count=4, grain="y"), *[leaf(f"{wide} / 2 - 0.02", 0.09, 0.055, f"{wide} / 4", dy, "body", count=4) for dy in ("0.05", f"{tall} - 0.14")],
            *[box(0.05, h_, w_, [f"{ends} * ({x} + 0.03)", y_, z_], "trim", MID, count=2) for h_, w_, y_, z_ in ((0.1, f"{wide} + 0.2", f"{y} + {tall}", 0), (0.1, f"{wide} + 0.2", f"{y} - 0.1", 0), (tall, 0.1, y, f"{wide} / 2 + 0.05"), (tall, 0.1, y, f"-({wide} / 2 + 0.05)"))]]


door_moves = lambda x, y, wide, name=("Portas do oitão", "Gable doors"): dict(id="door", name=two(*name), kind="hinge", axis=[0, 1, 0], at=[f"(i < 2 ? -1 : 1) * ({x} + 0.02)", y, f"(i % 2 == 0 ? -1 : 1) * {wide} / 2"], open="(i == 0 || i == 3 ? 1 : -1) * 105", seconds=1.2, each=4)

G_HALF = [["bo", "0.1"], ["z1", "y1"], ["zb", "yb"], ["0", "h - 0.06"]]
g_let, g_in = shell("a", mirror(G_HALF), "0.05")
b_let, b_in = shell("b", mirror(G_HALF), "0.09")
gam_y = lambda z: f"(abs({z}) < zb ? yb + (h - 0.06 - yb) * (1 - abs({z}) / zb) : y1 + (yb - y1) * (z1 - abs({z})) / max(0.05, z1 - zb))"
gambrel = recipe("roof_gambrel", "Gambrel roof", M + "lower slope of 55 to 70 degrees, upper slope of 20 to 35 degrees, the break at 55 to 70% of the height; hay door of 1.20 to 2.40 m (barns, Dutch colonial houses)", ["ww", "h", "2 * bo"],
    [W(6, 3, 40), D(5, 3, 18), H(3.3, 1.8, 11), ratio("brk", "Altura da quebra", "Height of the break", 0.6, 0.4, 0.75), length("eave", "Beiral", "Eaves", 0.35, 0.1, 1, step=0.05), switch("flare", "Beiral arrebitado", "Flared eaves", True), SKIN(), switch("hay", "Portas do feno", "Hay doors", True), TILES("shake_grey"), WALL("painted_red", "Tábuas do oitão", "Gable boards"), WOOD("painted_white", "Arremates", "Trim", "trim"), WOOD("weathered", "Estrutura", "Frame")],
    [prism("ww", [*mirror(G_HALF), *reversed(g_in)], [0, 0, 0], "tile", ALL, turn=[0, 90, 0], grain="z", fit=True), prism("ww - 0.04", [*g_in, *reversed(b_in)], [0, -0.001, 0], "wood", NEAR, turn=[0, 90, 0], grain="z"),
     *[courses(*a, *b, "ww / 2", cond="cover == 0") for a, b in zip(G_HALF, G_HALF[1:])], ribs(mirror(G_HALF), "ww / 2", cond="cover == 1"),
     sweep(rect(0.2, 0.05, 0, 0.03), [["-ww / 2", "h - 0.06", 0], ["ww / 2", "h - 0.06", 0]], "tile", ALL),
     # boards along the edges of the gable, and along the eaves
     sweep(rect(0.032, 0.22, 0, -0.13), [[0, y, z] for z, y in mirror(G_HALF)], "trim", ALL, [f"{sg} * (ww / 2 - 0.018)", 0, 0], count=2), box("ww - 0.08", 0.14, 0.03, [0, -0.02, f"{sg} * (bo - 0.05)"], "trim", ALL, count=2),
     # the gable, its battens and its doors
     prism(0.1, [["-d / 2", 0], ["d / 2", 0], *[[f"{s}{z}", y] for s, z, y in (("", "d / 2", gam_y("(d / 2)") + " - 0.16"), ("", "zb", "yb - 0.13"), ("", "0", "h - 0.17"), ("-", "zb", "yb - 0.13"), ("-", "d / 2", gam_y("(d / 2)") + " - 0.16"))]], [f"{ends} * (w / 2 - 0.05)", 0, 0], "body", ALL, count="hay ? 0 : 2", turn=[0, 90, 0], grain="y", joined=True),
     prism(0.1, [["-d / 2", 0], ["d / 2", 0], *[[f"{s}{z}", y] for s, z, y in (("", "d / 2", gam_y("(d / 2)") + " - 0.16"), ("", "zb", "yb - 0.13"), ("", "0", "h - 0.17"), ("-", "zb", "yb - 0.13"), ("-", "d / 2", gam_y("(d / 2)") + " - 0.16"))]], [f"{ends} * (w / 2 - 0.05)", 0, 0], "body", ALL, count="hay ? 2 : 0", turn=[0, 90, 0], grain="y", joined=True, holes=[[["-dw / 2", "dy"], ["dw / 2", "dy"], ["dw / 2", "dy + dt_"], ["-dw / 2", "dy + dt_"]]]),
     box(0.022, "max(0.05, top_ - lo_)", 0.045, ["(i < nb ? -1 : 1) * (w / 2 + 0.01)", "lo_", "z_"], "body", NEAR, let=dict(z_="-d / 2 + d * (i % nb + 0.5) / nb", top_=gam_y("z_") + " - 0.2", in_="hay && abs(z_) < dw / 2 + 0.12 ? 1 : 0", lo_="in_ ? dy + dt_ + 0.1 : 0.02"), count="nb * 2", hide="top bottom", grain="y"),
     when_("hay", gable_door("dy", "dw", "dt_", "w / 2")),
     # inside: one frame every bay, a tie at the break
     sweep(rect(0.08, 0.16), [[0, 0.06, "d / 2 - 0.16"], *[[0, y, z] for z, y in b_in[1:-1]], [0, 0.06, "-d / 2 + 0.16"]], "wood", MID, ["-w / 2 + 0.2 + (w - 0.4) * i / nf", -0.085, 0], count="nf + 1"), box(0.07, 0.16, "2 * zb - 0.1", ["-w / 2 + 0.2 + (w - 0.4) * i / nf + 0.075", "yb - 0.33", 0], "wood", MID, count="nf + 1", grain="z"), box("w - 0.1", 0.14, 0.12, [0, 0, f"{sg} * (d / 2 - 0.08)"], "wood", MID, count=2, grain="x")],
    {**dict(ww="w + 2 * min(eave, 0.45)", bo="d / 2 + eave", zb="d / 2 * 0.62", yb="h * brk", z1="flare ? d / 2 - 0.12 : (bo + zb) / 2", y1="flare ? 0.1 + (eave + 0.12) * 0.7 : 0.1 + (yb - 0.1) * 0.5", dy="h * 0.14", dt_="min(2.1, h * 0.5)", dw="min(2, d * 0.32)", nb="max(6, min(60, round(d / 0.3)))", nf="max(1, min(20, round((w - 0.4) / 1.5)))"), **g_let, **b_let},
    over=0.5, below=0.2, loose=True, moving=[{**door_moves("w / 2", "dy", "dw"), "when": "hay"}], facts=[fact("upper", "Inclinação de cima", "Upper slope", "atan2(h - 0.06 - yb, zb)", "deg"), fact("lower", "Inclinação de baixo", "Lower slope", "atan2(yb - 0.1, bo - zb)", "deg")])
held(gambrel, "h", "min(h, d * 1.35)")

# ------------------------------------------------------------------ a gable whose peak is cut by a small hip
hh_w = "(yv < yc ? ww / 2 : ww / 2 - (yv - yc) / tp)"
hh = recipe("roof_half_hip", "Half-hipped roof", M + "slopes of 45 to 55 degrees, the hip taking the upper quarter to half of the gable, plain tiles showing 15 cm, eaves of 40 to 80 cm (Germany, France, England)", ["ww", "h", "dd"],
    [W(7, 3, 30), D(5.6, 3, 16), H(3.3, 1.5, 10), ratio("clip", "Quanto o oitão é cortado", "How much of the gable is cut", 0.4, 0.15, 0.8), EAVE(0.5, 0.2, 1.2), choice("face", "Oitão", "Gable", "timber", ("timber", "Enxaimel", "Half-timbered"), ("plain", "Rebocado", "Plain"), ("boards", "Tábuas", "Boarded")), switch("window", "Janela no oitão", "Window in the gable", True), TILES("tile_plain_red"), WALL("wall_white"), WOOD("oak_smoked", "Madeira", "Timber")],
    [*[prism(0.06, [["-ww / 2", 0], ["ww / 2", 0], ["ww / 2", "yc / sp"], ["rx", "hh / sp"], ["-rx", "hh / sp"], ["-ww / 2", "yc / sp"]], [0, "y0 - 0.03 * cp", f"{s} * (dd / 2 - 0.03 * sp)"], m, lv, turn=["pit - 90", 90 - 90 * s, 0], fit=True, hide=None) for s in (1, -1) for m, lv in (("tile", ALL),)],
     *[prism(0.06, [["-zc", 0], ["zc", 0], [0.001, "zc / cp"], [-0.001, "zc / cp"]], [f"{s} * (ww / 2 - 0.03 * sp)", "y0 + yc - 0.03 * cp", 0], "tile", ALL, turn=["pit - 90", 90 * s, 0], fit=True) for s in (1, -1)],
     courses("dd / 2", "y0", "0", "y0 + hh", hh_w.replace("yv", "(hh * (j + 0.9) / c_)") , cond="1"),
     courses("ww / 2", "y0 + yc", "ww / 2 - zc / tp * tp", "y0 + hh", "zc * (1 - (j + 0.88) / c_)", yaw="90"),
     *[sweep([[-0.14, -0.05], [0.14, -0.05], [0.12, 0.03], [0.05, 0.075], [-0.05, 0.075], [-0.12, 0.03]], p, "tile", ALL, **k) for p, k in (([["-rx", "y0 + hh", 0], ["rx", "y0 + hh", 0]], {}), ([["sx * ww / 2", "y0 + yc", "sz * zc"], ["sx * rx", "y0 + hh", 0]], dict(let=CORNERS, count=4)))],
     # boards along the edges, rafters, plates
     sweep(rect(0.03, 0.2, 0, -0.14), [["sx * (ww / 2 - 0.016)", "y0", "sz * dd / 2"], ["sx * (ww / 2 - 0.016)", "y0 + yc", "sz * zc"]], "wood", ALL, let=CORNERS, count=4), sweep(rect(0.03, 0.18, 0, -0.13), [["sx * (ww / 2 - 0.02)", "y0 + yc", "-zc"], ["sx * (ww / 2 - 0.02)", "y0 + yc", "zc"]], "wood", ALL, let=CORNERS, count=2),
     sweep(rect(0.08, 0.13), [["-ww / 2 + 0.12 + (ww - 0.24) * floor(i / 2) / nr", "y0 - 0.135 / cp + 0.07 * sp", "sz * (dd / 2 - 0.07)"], ["-ww / 2 + 0.12 + (ww - 0.24) * floor(i / 2) / nr", "min(y0 + hh, y0 + (ww / 2 - abs(-ww / 2 + 0.12 + (ww - 0.24) * floor(i / 2) / nr)) * tp + yc) - 0.135 / cp", "sz * (dd / 2 - (min(y0 + hh, y0 + (ww / 2 - abs(-ww / 2 + 0.12 + (ww - 0.24) * floor(i / 2) / nr)) * tp + yc) - y0) / tp + 0.02)"]], "wood", MID, let=dict(sz="i % 2 == 0 ? -1 : 1"), count="2 * nr + 2"),
     box("w - 0.32", 0.16, 0.16, [0, 0, f"{sg} * (d / 2 - 0.09)"], "wood", MID, count=2, grain="x"), box("ww - 0.3", 0.16, 0.12, [0, "y0 + yp", f"{sg} * (dd / 2 - yp / tp - 0.26)"], "wood", MID, count=2, grain="x"), box(0.1, 0.15, "2 * (dd / 2 - yp / tp - 0.2)", ["-w / 2 + 0.5 + (w - 1) * i / nt", "y0 + yp - 0.151", 0], "wood", MID, count="nt + 1", grain="z"), box(0.1, "y0 + yp - 0.15", 0.1, ["-w / 2 + 0.5 + (w - 1) * floor(i / 2) / nt", 0, "(i % 2 == 0 ? -1 : 1) * (dd / 2 - yp / tp - 0.3)"], "wood", MID, count="2 * nt + 2", grain="y"),
     box(0.12, 0.16, "d - 0.2", ["-w / 2 + 0.5 + (w - 1) * i / nt", 0, 0], "wood", MID, count="nt + 1", grain="z"),
     # the gable
     *[prism(0.14, [["-d / 2", 0], ["d / 2", 0], ["d / 2", "yw(d / 2)"], ["zc + eave * 0.0", "ytop"], ["-zc", "ytop"], ["-d / 2", "yw(d / 2)"]], [f"{ends} * (w / 2 - 0.08)", 0, 0], "body", ALL, count=f"window == {k} ? 2 : 0", turn=[0, 90, 0], joined=True, **x) for k, x in ((0, {}), (1, dict(holes=[[["-0.5 * gw", "wy"], ["0.5 * gw", "wy"], ["0.5 * gw", "wy + gh_"], ["-0.5 * gw", "wy + gh_"]]])))],
     when_("face == 0", [box(0.05, 0.16, "2 * (dd / 2 - (yy + 0.2 - y0) / tp) - 0.1", [f"{ends} * (w / 2 + 0.006)", "yy", 0], "wood", ALL, let=dict(yy=y), count=2, grain="z", round=0.004) for y in ("0.0", "wy - 0.17", "wy + gh_ + 0.01")]),
     box(0.05, "max(0.05, min(ytop, yw(abs(z_))) - 0.02)", 0.15, ["(i < np ? -1 : 1) * (w / 2 + 0.004)", 0, "z_"], "wood", ALL, let=dict(z_="-(d / 2 - 0.08) + (d - 0.16) * (i % np) / (np - 1)"), count="face == 0 ? np * 2 : 0", hide="top bottom", when="abs(z_) > gw / 2 + 0.05 || window == 0", grain="y", round=0.004),
     *[sweep(rect(0.05, 0.13), [[f"{ends} * (w / 2 + 0.003)", 0.1, f"{s} * (d / 2 - 0.15)"], [f"{ends} * (w / 2 + 0.003)", "wy - 0.1", f"{s} * (d / 2 - 0.15 - (d - 0.16) / (np - 1) * 0.8)"]], "wood", MID, count="face == 0 ? 2 : 0") for s in (1, -1)],
     box(0.03, "max(0.05, hi_ - lo_)", "d / nb * 0.88", ["(i % (2 * nb) < nb ? -1 : 1) * (w / 2 + 0.006)", "lo_", "z_"], "wood", MID, let=dict(z_="-d / 2 + d * (i % nb + 0.5) / nb", in_="window && abs(z_) < gw / 2 + 0.05 ? 1 : 0", up_="i >= 2 * nb ? 1 : 0", lo_="up_ ? wy + gh_ + 0.01 : 0.01", hi_="in_ && !up_ ? wy - 0.01 : min(ytop, yw(abs(z_))) - 0.02"), count="face == 2 ? nb * 4 : 0", when="up_ ? in_ && hi_ > lo_ + 0.05 : 1", grain="y"),
     when_("window", [*[box(0.09, a, b, [f"{ends} * (w / 2 - 0.01)", y, z], "trim", MID, count=2, round=0.004) for a, b, y, z in ((0.07, "gw", "wy", 0), (0.07, "gw", "wy + gh_ - 0.07", 0), ("gh_", 0.07, "wy", "gw / 2 - 0.035"), ("gh_", 0.07, "wy", "0.035 - gw / 2"))],
        *[box(a, b, c, ["(i < 2 ? -1 : 1) * (w / 2 + 0.005)", y, f"(i % 2 == 0 ? -1 : 1) * ({z})"], m, MID, count=4, moves="leaf") for a, b, c, y, z, m in ((0.045, 0.05, "gw / 2 - 0.075", "wy + 0.075", "gw / 4 - 0.018", "trim"), (0.045, 0.05, "gw / 2 - 0.075", "wy + gh_ - 0.125", "gw / 4 - 0.018", "trim"), (0.045, "gh_ - 0.15", 0.045, "wy + 0.075", "0.026", "trim"), (0.045, "gh_ - 0.15", 0.045, "wy + 0.075", "gw / 2 - 0.095", "trim"), (0.03, 0.025, "gw / 2 - 0.1", "wy + gh_ * 0.5", "gw / 4 - 0.018", "trim"), (0.008, "gh_ - 0.16", "gw / 2 - 0.09", "wy + 0.08", "gw / 4 - 0.018", "glass"))]])],
    dict(ww="w + 2 * min(eave, 0.6)", dd="d + 2 * eave", y0="0.16", hh="h - y0 - 0.06", pit="atan2(hh, dd / 2)", sp="sin(pit)", cp="cos(pit)", tp="hh / (dd / 2)", yc="hh * (1 - min(clip, 0.85 * ww / dd))", zc="(hh - yc) / tp", rx="ww / 2 - zc", nr="max(3, min(40, round(ww / 0.75)))", yp="hh * 0.52", nt="max(1, min(14, round((w - 1) / 3)))", ytop="y0 + yc - 0.2",
         gw="min(1.3, d * 0.3)", gh_="clamp((ytop) * 0.52, 0.4, 1.3)", wy="clamp((ytop) * 0.3, 0.2, 1.1)", np="max(4, 2 * round(d / 2.2) + 2)", nb="max(8, min(50, round(d / 0.2)))"),
    over=0.4, below=0.2, moving=[dict(id="leaf", name=two("Janela", "Window"), kind="hinge", axis=[0, 1, 0], at=["(i < 2 ? -1 : 1) * (w / 2 + 0.028)", "wy", "(i % 2 == 0 ? -1 : 1) * (gw / 2 - 0.072)"], open="(i == 0 || i == 3 ? 1 : -1) * 95", seconds=0.9, each=4, when="window")], facts=[fact("slope", "Inclinação", "Slope", "tp * 100", "%"), fact("area", "Área de telha", "Covering area", "ww * dd / cp", "m2")])
hh["params"].append(WOOD("painted_white", "Janela", "Window frames", "trim", "window"))
hh = eval(re.sub(r"yw\(((?:[^()]|\([^()]*\))*)\)", r"(y0 + (dd / 2 - (\1)) * tp - 0.09 / cp)", repr(hh)))
held(hh, "h", "min(h, d * 1.2)")

# ------------------------------------------------------------------ on a polygon
NB = 8
def poly_pt(j):
    """Radius (as a share) and height (as a share) of ring j of the profile: straight, hollow like a bell, or an ogee."""
    u = j / NB
    ogee = [(1, 0), (0.93, 0.09), (0.83, 0.2), (0.7, 0.32), (0.53, 0.44), (0.35, 0.55), (0.19, 0.68), (0.08, 0.84), (0.015, 1)][j]
    return f"(form == 0 ? {max(1 - u, 0.012):.3f} : form == 1 ? {max((1 - u) ** 1.0, 0.012):.3f} : {ogee[0]})", f"(form == 0 ? {u:.3f} : form == 1 ? {0.45 * u + 0.55 * u ** 2.6:.4f} : {ogee[1]})"


pick_ = lambda j, which: " : ".join([f"{j} < {k + 0.5} ? {poly_pt(k)[which]}" for k in range(NB)] + [poly_pt(NB)[which]])
polygon = recipe("roof_polygon", "Polygonal roof", M + "6, 8 or 12 sides, 4 to 14 m across, slope of 25 to 45 degrees, eaves of 40 to 90 cm (pavilions, chapter houses, bandstands)", ["w + 2 * eave", "h + ht", "w + 2 * eave"],
    [length("w", "Largura entre cantos (sem o beiral)", "Width between corners (without eaves)", 4.4, 2, 24, "r"), H(1.9, 0.6, 14), count("faces", "Lados", "Sides", 8, 5, 14), EAVE(0.5, 0.2, 1.5), choice("form", "Perfil", "Profile", "bell", ("straight", "Reto", "Straight"), ("bell", "Sino", "Bell-cast"), ("ogee", "Em S", "Ogee")), choice("cover", "Cobertura", "Covering", "seam", ("shingle", "Telhas em fiadas", "Tiles in courses"), ("seam", "Metal com emendas", "Standing-seam metal")), switch("valance", "Lambrequim", "Scalloped valance", True), choice("top", "No alto", "At the top", "ball", ("ball", "Esfera e ponta", "Ball and spike"), ("lantern", "Lanternim", "Lantern")),
     TILES("copper"), WOOD("painted_white", "Beiral e vigas", "Eaves and beams"), METAL("brass", "Remate", "Finial")],
    [sheet(0.03, [["f2", "ya", "ap * ra"], ["f1", "ya", "ap * ra"], ["f1b", "yb_", "ap * rb"], ["f2b", "yb_", "ap * rb"]], [0, 0, 0], "tile", ALL, let=dict(b=f"i % {NB}", f="floor(i / %d)" % NB, ra=pick_("b", 0), rb=pick_("(b + 1)", 0), ya=f"yo + hr * ({pick_('b', 1)}) + (cover == 0 ? 0.03 : 0)", yb_=f"yo + hr * ({pick_('(b + 1)', 1)})", f1="-hf * ra", f2="hf * ra", f1b="-hf * rb", f2b="hf * rb"), count=f"faces * {NB}", turn=[0, "f * 360 / faces", 0]),
     sweep([[-0.045, -0.03], [0.045, -0.03], [0.03, 0.05], [-0.03, 0.05]], [[f"-re * ({poly_pt(j)[0]})", f"yo + hr * ({poly_pt(j)[1]}) + 0.01", 0] for j in range(NB + 1)], "tile", MID, turn=[0, "90 + (i + 0.5) * 360 / faces", 0], count="faces"),
     *[sweep(rect(0.02, 0.045, 0, 0.02), [[f"min({x} * hf, hf * ({poly_pt(j)[0]}) - 0.02)" if x > 0 else f"max({x} * hf, 0.02 - hf * ({poly_pt(j)[0]}))", f"yo + hr * ({poly_pt(j)[1]})", f"ap * ({poly_pt(j)[0]})"] for j in range(m)], "tile", NEAR, turn=[0, "i * 360 / faces", 0], count="cover == 1 ? faces : 0") for x, m in ((0.0001, NB + 1), (0.5, 5), (-0.5, 5))],
     # below: a board along the eaves, a ceiling of boards, rafters, the ring that lies on the posts or the wall
     lbox("2 * hf - 0.03", 0.15, 0.03, 0, "yo - 0.14", "ap - 0.03", "i * 360 / faces", "wood", ALL, count="faces"), lbox("2 * hw_ + 0.06", "0.24", 0.16, 0, 0, "aw - 0.08", "i * 360 / faces", "wood", ALL, count="faces", round=0.006),
     sheet(0.015, [["hf - 0.02", "yo - 0.05", "ap - 0.05"], ["-hf + 0.02", "yo - 0.05", "ap - 0.05"], ["-hw_ * 0.8", "yo - 0.05 + hc", "aw * 0.8"], ["hw_ * 0.8", "yo - 0.05 + hc", "aw * 0.8"]], [0, 0, 0], "wood", MID, turn=[0, "i * 360 / faces", 0], count="faces"),
     sheet(0.015, [["hw_ * 0.8", "yo - 0.05 + hc", "aw * 0.8"], ["-hw_ * 0.8", "yo - 0.05 + hc", "aw * 0.8"], ["-hw_ * 0.05", "yo + hr * 0.4", "aw * 0.05"], ["hw_ * 0.05", "yo + hr * 0.4", "aw * 0.05"]], [0, 0, 0], "wood", NEAR, turn=[0, "i * 360 / faces", 0], count="faces"),
     sweep(rect(0.07, 0.1), [["-re + 0.08", "yo - 0.12", 0], ["-rw * 0.8", "yo - 0.12 + hc", 0], ["-0.05", "yo + hr * 0.4 - 0.07", 0]], "wood", MID, turn=[0, "90 + (i + 0.5) * 360 / faces", 0], count="faces"),
     prism(0.02, [["x_ - sw_ / 2 + 0.004", "yo - 0.13"], ["x_ - sw_ / 2 + 0.004", "yo - 0.2"], ["x_ - sw_ * 0.3", "yo - 0.24"], ["x_", "yo - 0.3"], ["x_ + sw_ * 0.3", "yo - 0.24"], ["x_ + sw_ / 2 - 0.004", "yo - 0.2"], ["x_ + sw_ / 2 - 0.004", "yo - 0.13"]], ["(ap - 0.03) * sin(yaw)", 0, "(ap - 0.03) * cos(yaw)"], "wood", NEAR, let=dict(yaw="floor(i / ns_) * 360 / faces", sw_="(2 * hf - 0.04) / ns_", x_="-hf + 0.02 + sw_ * (i % ns_ + 0.5)"), count="valance ? faces * ns_ : 0", turn=[0, "yaw", 0]),
     # the top
     lathe([[0, -0.06], ["0.2 * sc", -0.04], ["0.16 * sc", "0.05 * sc"], ["0.06 * sc", "0.12 * sc"], ["0.05 * sc", "0.2 * sc"], ["0.13 * sc", "0.27 * sc"], ["0.15 * sc", "0.36 * sc"], ["0.1 * sc", "0.46 * sc"], ["0.03 * sc", "0.56 * sc"], [0, "0.95 * sc"]], [0, "h - 0.05", 0], "metal", MID, when="top == 0"), cyl("0.12 * sc", "0.5 * sc", [0, "h - 0.05", 0], "metal", FAR, when="top == 0", top="0.02 * sc"),
     when_("top == 1", [disc_("lr * 1.12", "lr * 0.9", [0, "ly - lr * 0.5", 0], "wood", ALL), disc_("lr * 0.86", "lr * 1.7", [0, "ly + 0.08", 0], "glass_smoke", ALL), disc_("lr * 1.15", 0.08, [0, "ly + 0.08 + lr * 1.7", 0], "wood", ALL), box("lr * 0.16", "lr * 1.7", "lr * 0.16", ["lr * 0.9 * cos(i * 45)", "ly + 0.08", "lr * 0.9 * sin(i * 45)"], "wood", MID, count=8, turn=[0, "-i * 45", 0]), cyl("lr * 1.3", "lr * 0.9", [0, "ly + 0.16 + lr * 1.7", 0], "tile", ALL, top="0.03"), lathe([[0, 0], ["0.09 * sc", "0.05 * sc"], ["0.09 * sc", "0.14 * sc"], ["0.02 * sc", "0.24 * sc"], [0, "0.45 * sc"]], [0, "ly + 0.12 + lr * 2.6", 0], "metal", MID)])],
    dict(re="w / 2 + eave", rw="w / 2", ap="re * cos(180 / faces)", hf="re * sin(180 / faces)", aw="rw * cos(180 / faces)", hw_="rw * sin(180 / faces)", yo="0.32", hr="h - yo", sc="clamp(w / 6, 0.7, 2)", hc="hr * (form == 1 ? 0.5 : 0.7) * (1 - 0.8 * rw / re)", ns_="max(3, min(floor(230 / faces), round(2 * hf / 0.22)))", lr="clamp(w * 0.09, 0.25, 1.2)", ly="h - hr * (form == 0 ? lr / re : form == 1 ? 2 * lr / re : 0.3) - 0.1", ht="top == 0 ? 0.9 * sc : max(0, ly + 0.12 + lr * 2.6 + 0.45 * sc - h)"),
    over=0.25, loose=True, facts=[fact("area", "Área coberta", "Covered area", "faces * ap * hf", "m2")])

# ------------------------------------------------------------------ a raised strip of windows along the ridge
def plate(z1, y1, z2, y2, half, m, t=0.05, lv=ALL, x=None, **k):
    """A flat slope from its eaves (z1, y1) up to (z2, y2), on both sides."""
    let = dict(s="i % 2 == 0 ? 1 : -1", l_=f"sqrt((({z1}) - ({z2})) * (({z1}) - ({z2})) + (({y2}) - ({y1})) * (({y2}) - ({y1})))", lean=f"atan2(({y2}) - ({y1}), ({z1}) - ({z2}))")
    return prism(t, [[f"-({half})", 0], [half, 0], [half, "l_"], [f"-({half})", "l_"]], [x or 0, f"({y1}) - ({t}) / 2 * cos(lean)", f"s * (({z1}) - ({t}) / 2 * sin(lean))"], m, lv, let=let, count=2, turn=["lean - 90", "i % 2 == 0 ? 0 : 180", 0], fit=True, **k)


WX_ = dict(ws="i % 2 == 0 ? 1 : -1", wx="-ww / 2 + 0.03 + (ww - 0.06) * (floor(i / 2) + 0.5) / nw")
disc_ends = lambda r_, t, m: prism(t, circle(r_, 10, 0, "oy"), [f"{ends} * (ww / 2 + (ends_ == 0 ? 0.121 : -0.06))", 0, 0], m, MID, count=2, turn=[0, 90, 0])
COPE = [["d / 2 + 0.03", "ys(d / 2) + 0.24"], ["mz + 0.132", "ys(mz) + 0.25"], ["mz + 0.132", "yt + 0.3"], ["0", "h + 0.21"], ["-(mz + 0.132)", "yt + 0.3"], ["-(mz + 0.132)", "ys(mz) + 0.25"], ["-(d / 2 + 0.03)", "ys(d / 2) + 0.24"]]
member = lambda pts, a=0.07, b=0.07, lv=NEAR, m="steel_": sweep(rect(a, b), pts, m, lv, ["-w / 2 + 0.25 + (w - 0.5) * i / nf", 0, 0], count="nf + 1")
both = lambda pts, *a, **k: [member([[0, y, f"{s}({z})"] for z, y in pts], *a, **k) for s in ("", "-")]
MON_WALL = [["-d / 2", 0], ["d / 2", 0], ["d / 2", "ys(d / 2) + up_"], ["mz + up_ * 0.6", "ys(mz) + up_"], ["mz + up_ * 0.6", "yt + 0.06 + up_"], [0, "h - 0.03 + up_"], ["-mz - up_ * 0.6", "yt + 0.06 + up_"], ["-mz - up_ * 0.6", "ys(mz) + up_"], ["-d / 2", "ys(d / 2) + up_"]]
monitor = recipe("roof_monitor", "Monitor roof", M + "monitor a quarter to a third of the span wide, 1 to 2.50 m high, trusses every 3 to 6 m, slope of 10 to 25 degrees (factories, stations, warehouses)", ["ww", "h", "dd"],
    [W(9, 4, 60), D(8, 4, 30), H(3.4, 1.9, 9), ratio("wide", "Largura do lanternim", "Width of the monitor", 0.35, 0.2, 0.6), length("mh", "Altura das janelas", "Height of the windows", 1.0, 0.5, 2.5, step=0.05), choice("side", "Lados do lanternim", "Sides of the monitor", "glass", ("glass", "Vidros que abrem", "Opening lights"), ("louvre", "Venezianas", "Louvres")), choice("ends_", "Pontas", "Ends", "brick", ("brick", "Parede de tijolo", "Brick wall"), ("sheet", "Chapa", "Metal sheet"), ("open", "Abertas", "Open")), EAVE(0.4, 0.1, 1.2), stuff("tile", "Telhas", "Covering", "sheet_grey", "sheet roofing metal"), WALL("brick_red", "Paredes das pontas", "End walls", when="ends_ == 0"), METAL("bridge_green", "Tesouras e caixilhos", "Trusses and glazing bars", "steel_")],
    [plate("bo", "y0", "mz - 0.02", "ys(mz - 0.02)", "ww / 2", "tile"), plate("mz + 0.3", "yt - 0.3 * tp + 0.06", "0", "yt + 0.06 + mz * tp", "ww / 2", "tile"),
     sweep([["-0.22", "-0.22 * tp - 0.015"], ["0", "-0.015"], ["0.22", "-0.22 * tp - 0.015"], ["0.22", "-0.22 * tp + 0.012"], ["0", "0.02"], ["-0.22", "-0.22 * tp + 0.012"]], [["-ww / 2", "yt + 0.07 + mz * tp", 0], ["ww / 2", "yt + 0.07 + mz * tp", 0]], "tile", ALL),
     box("ww", 0.1, 0.09, [0, "ys(mz) - 0.02", f"{sg} * (mz + 0.02)"], "steel_", ALL, count=2), box("ww", 0.09, 0.08, [0, "yt - 0.09", f"{sg} * mz"], "steel_", ALL, count=2), box("ww", 0.1, 0.02, [0, "y0 - 0.1", f"{sg} * (bo - 0.012)"], "steel_", ALL, count=2),
     box("ww", 0.1, 0.02, [0, "yt - 0.3 * tp - 0.04", f"{sg} * (mz + 0.29)"], "steel_", ALL, count=2),
     box(0.05, "gh - 0.02", 0.07, ["-ww / 2 + 0.03 + (ww - 0.06) * floor(i / 2) / nw", "gy", f"(i % 2 == 0 ? 1 : -1) * mz"], "steel_", MID, count="2 * nw + 2", hide="top bottom", grain="y"),
     when_("side == 0", [box("gw", "gh - 0.03", 0.008, ["wx", "gy + 0.01", "ws * (mz + 0.015)"], "glass_smoke", MID, let=WX_, count="2 * nw", moves="vent"), box("ww - 0.06", "gh", 0.03, [0, "gy", f"{sg} * mz"], "glass_smoke", FAR, count=2, hide="top bottom left right"), *[box(a, b, 0.035, [f"wx + {x}", y, "ws * (mz + 0.015)"], "steel_", MID, let=WX_, count="2 * nw", moves="vent") for a, b, x, y in (("gw", 0.035, "0", "gy + 0.005"), ("gw", 0.035, "0", "gy + gh - 0.05"), (0.03, "gh - 0.04", "gw / 2 - 0.015", "gy + 0.005"), (0.03, "gh - 0.04", "0.015 - gw / 2", "gy + 0.005"), (0.02, "gh - 0.04", "0", "gy + 0.005"))]]),
     when_("side == 1", [box("ww - 0.06", 0.016, "gh / nl_ * 1.25", [0, "gy + gh * (floor(i / 2) + 0.5) / nl_", "(i % 2 == 0 ? 1 : -1) * (mz + 0.01)"], "steel_", MID, count="2 * nl_", turn=["(i % 2 == 0 ? 1 : -1) * 38", 0, 0]), box("ww - 0.06", "gh", 0.02, [0, "gy", f"{sg} * (mz - 0.02)"], "shadow_gap", FAR, count=2)]) ,
     # the trusses, and the purlins they carry
     both([["d / 2 - 0.1", "ys(d / 2 - 0.1) - 0.24"], ["mz", "ys(mz) - 0.24"], ["0.02", "ys(0) - 0.24"]], 0.09, 0.11, MID), member([[0, 0.09, "-d / 2 + 0.1"], [0, 0.09, "d / 2 - 0.1"]], 0.09, 0.1, MID), both([["mz", "ys(mz) - 0.2"], ["mz", "yt - 0.05"], ["0.02", "yt + mz * tp - 0.05"]]), member([[0, "ys(mz) - 0.2", "-mz"], [0, "ys(mz) - 0.2", "mz"]]),
     both([["mz", "0.1"], ["mz", "ys(mz) - 0.25"]], 0.05, 0.05), both([["(mz + d / 2) / 2", "ys((mz + d / 2) / 2) - 0.26"], ["mz", "0.12"]], 0.05, 0.05), both([["(mz + d / 2) / 2", "0.1"], ["(mz + d / 2) / 2", "ys((mz + d / 2) / 2) - 0.26"]], 0.05, 0.05), both([["mz", "ys(mz) - 0.26"], ["0.02", "0.12"]], 0.05, 0.05), both([["d / 2 - 0.14", 0], ["d / 2 - 0.14", "0.2"]], 0.2, 0.16),
     box("ww - 0.06", 0.1, 0.05, [0, "ys(z_) - 0.155", "(i % 2 == 0 ? 1 : -1) * z_"], "steel_", NEAR, let=dict(z_="mz + 0.12 + (bo - mz - 0.35) * floor(i / 2) / (np - 1)"), count="2 * np"),
     # the ends
     *[prism(tk, [[a, b.replace("up_", u) if isinstance(b, str) else b] if not isinstance(a, str) else [a.replace("up_", u), b.replace("up_", u) if isinstance(b, str) else b] for a, b in MON_WALL], [f"{ends} * ({x})", 0, 0], m, ALL, count=f"ends_ == {k} ? 2 : 0", turn=[0, 90, 0], joined=True, holes=[circle("or_", 10, 0, "oy")]) for k, u, m, tk, x in ((0, "0.22", "body", 0.24, "ww / 2 + 0.121"), (1, "(-0.06)", "tile", 0.04, "ww / 2 - 0.06"))],
     when_("ends_ < 2", [disc_ends("or_ - 0.01", 0.01, "glass_smoke"), sweep(rect(0.06, "ends_ == 0 ? 0.3 : 0.1"), [[0, f"oy + or_ * {math.sin(math.radians(36 * j)):.4f}", f"or_ * {math.cos(math.radians(36 * j)):.4f}"] for j in range(11)], "steel_", MID, [f"{ends} * (ww / 2 + (ends_ == 0 ? 0.121 : -0.06))", 0, 0], count=2), box(0.03, "2 * or_", 0.03, [f"{ends} * (ww / 2 + (ends_ == 0 ? 0.121 : -0.06))", "oy - or_", 0], "steel_", MID, count=2), box(0.03, 0.03, "2 * or_", [f"{ends} * (ww / 2 + (ends_ == 0 ? 0.121 : -0.06))", "oy - 0.015", 0], "steel_", MID, count=2)]),
     when_("ends_ == 0", [sweep(rect(0.34, 0.07), [[0, y, z] for z, y in COPE], "concrete_fair", MID, [f"{ends} * (ww / 2 + 0.121)", 0, 0], count=2)])],
    dict(ww="w", bo="d / 2 + eave", dd="d + 2 * eave", mz="wide * d / 2", y0="0.42", mw_="max(0.45, min(mh, h - y0 - 0.12 - 0.12 * bo))", tp="(h - 0.1 - y0 - mw_) / bo", yt="ys(mz) + mw_", gy="ys(mz) + 0.08", gh="mw_ - 0.17", nw="max(2, min(22, round(ww / 1.1)))", gw="(ww - 0.06) / nw - 0.055", nf="max(1, min(14, round((w - 0.5) / 4)))", np="max(2, round((bo - mz) / 1.3) + 1)", nl_="max(3, round(gh / 0.13))", or_="clamp(h * 0.09, 0.2, 0.7)", oy="ys(mz) * 0.72 + 0.05"),
    over=1, loose=True, moving=[dict(id="vent", name=two("Janelas do lanternim", "Monitor lights"), kind="hinge", axis=[1, 0, 0], at=[0, "gy + gh - 0.02", "(i % 2 == 0 ? 1 : -1) * (mz + 0.015)"], open="(i % 2 == 0 ? -1 : 1) * 38", seconds=1.6, each="2 * nw", when="side == 0")], facts=[fact("slope", "Inclinação", "Slope", "tp * 100", "%"), fact("trusses", "Tesouras", "Trusses", "nf + 1")])
monitor = eval(re.sub(r"ys\(((?:[^()]|\([^()]*\))*)\)", r"(y0 + (bo - (\1)) * tp)", repr(monitor)))
held(monitor, "h", "max(h, 1.1 + 0.13 * (d / 2 + eave))")

# ------------------------------------------------------------------ ridges that rise into horns
def saddle(k):
    """The names of saddle number `k`: 0 is the whole roof, those above ride on its ridge, each shorter."""
    return dict(kk=k, ln_="ww / 2 * (1 - 0.27 * kk)", vl="form == 0 ? 0.84 : 0.66", zf="bb * (kk == 0 ? 1 : 0.46 - 0.06 * kk)", yk="hb + 0.3 * kk", vm="1 - zf / bb", qm="vm * (0.6 + 0.4 * vm)", rm="(1 - 0.27 * kk) * vl / (vl + (1 - vl) * vm)")


hx = lambda s, v: f"({s}) * ln_ * (vl + (1 - vl) * ({v}))"
hz = lambda s, v: f"zf * (1 - 0.12 * ({s}) * ({s})) * (1 - ({v}))"
rise_ = lambda s: f"lift_ * (1 - 0.12 * kk) * pow(abs({s}), 2.3)"
hy = lambda s, v: f"((kk == 0 ? y0 + 0.16 * lift_ * ({s}) * ({s}) : (y0 + 0.16 * lift_ * pow(rm * ({s}), 2)) * (1 - qm) + (hb + lift_ * pow(rm * abs({s}), 2.3)) * qm + 0.09) * (1 - ({v}) * (0.6 + 0.4 * ({v}))) + (yk + {rise_(s)}) * ({v}) * (0.6 + 0.4 * ({v})))"
bend_ = lambda r: f"(({r}) * (1.3 - 0.3 * abs({r})))"


def skin(cols, rows, k, count_, lv, m="tile", drop="0", thick=0.05):
    let = {**saddle(k), "sd": f"floor(i / {cols * rows}) % 2 == 0 ? 1 : -1", "s1": bend_(f"(i % {cols}) / {cols} * 2 - 1"), "s2": bend_(f"(i % {cols} + 1) / {cols} * 2 - 1"), "v1": f"floor(i / {cols}) % {rows} / {rows}", "v2": f"v1 + 1 / {rows}"}
    q = lambda s, v: [f"sd * {hx(s, v)}", f"{hy(s, v)} - {drop}", f"sd * {hz(s, v)}"]
    return sheet(thick, [q("s2", "v1"), q("s1", "v1"), q("s1", "v2"), q("s2", "v2")], [0, 0, 0], m, lv, let=let, count=count_)


EN = dict(e_="i % 2 == 0 ? -1 : 1")
horn = recipe("roof_horn", "Horned roof", M + "Minangkabau houses of 12 to 30 m with 4 to 6 horns of palm fibre or metal, ends 1.5 to 3 m above the middle of the ridge; Toraja houses with one ridge like a boat, ends 3 to 5 m out", ["ww", "h", "2 * bb"],
    [W(8.4, 5, 32, "Comprimento", "Length"), D(4.6, 3, 12, "Largura", "Width"), H(4.4, 3, 14, "Altura até as pontas", "Height to the tips"), choice("form", "Tradição", "Tradition", "horns", ("horns", "Várias pontas", "Several horns"), ("boat", "Em barco", "Boat-shaped")), count("pairs", "Pares de pontas", "Pairs of horns", 3, 1, 4, "form == 0"), ratio("sweep_", "Quanto as pontas sobem", "How far the tips rise", 0.5, 0.25, 0.65), stuff("tile", "Cobertura", "Covering", "straw_black", "straw sheet roofing"), WOOD("painted_red", "Oitão e testeiras", "Gable and fascia"), stuff("second", "Faixas pintadas", "Painted bands", "sign_gold", "paint wood"), METAL("brass", "Ponteiras", "Tips", when="form == 0")],
    [skin(14, 3, "0", "84", ALL, thick=0.12), skin(8, 2, "1 + floor(i / 32)", "(pairs_ - 1) * 32", ALL, thick=0.1), skin(14, 3, "0", "84", NEAR, "weathered", "0.12", 0.015),
     sweep(circle(0.11, 6), [[hx(bend_(r), 1), hy(bend_(r), 1) + " + 0.03", 0] for r in (-1, -0.8, -0.6, -0.35, 0, 0.35, 0.6, 0.8, 1)], "tile", MID, let=saddle("i"), count="pairs_"),
     # the tips
     *[cyl(a, l, [f"e_ * ({hx('1', '1')} + ({l} / 2 + {c}) * sin(tl))", f"{hy('1', '1')} + ({l} / 2 + {c}) * cos(tl) - {l} / 2", 0], "metal" if k else "tile", MID, top=b, let={**saddle("floor(i / 2)"), **EN, "tl": "form == 0 ? 14 : 38"}, turn=[0, 0, "-e_ * tl"], count="form == 0 ? pairs_ * 2 : 0", when=None) for k, (a, b, l, c) in enumerate(((0.12, 0.05, "tip_ * 0.5", "(-0.12)"), (0.05, 0.012, "tip_ * 0.62", "tip_ * 0.42")))],
     prism(0.12, circle(0.085, 8, 0, 0, 22.5), [f"e_ * ({hx('1', '1')} + tip_ * 0.45 * sin(tl))", f"{hy('1', '1')} + tip_ * 0.45 * cos(tl)", 0], "metal", NEAR, round=0.035, let={**saddle("floor(i / 2)"), **EN, "tl": "form == 0 ? 14 : 38"}, count="form == 0 ? pairs_ * 2 : 0"),
     # the gables, in painted bands that lean out with the roof; the same small ones under each upper horn
     *[sheet(0.05, [[f"e_ * ({hx('0.93', a)} + {o})", f"{hy('0.93', a)} - 0.1", f"e_ * (-({hz('0.93', a)}) + 0.03 * (1 - {a}))"], [f"e_ * ({hx('0.93', a)} + {o})", f"{hy('0.93', a)} - 0.1", f"e_ * ({hz('0.93', a)} - 0.03 * (1 - {a}))"], [f"e_ * ({hx('0.93', b)} + {o})", f"{hy('0.93', b)} - 0.1", f"e_ * ({hz('0.93', b)} + 0.012)"], [f"e_ * ({hx('0.93', b)} + {o})", f"{hy('0.93', b)} - 0.1", f"e_ * (-({hz('0.93', b)}) - 0.012)"]], [0, 0, 0], m, ALL, let={**saddle("floor(i / 2)"), **EN}, count="pairs_ * 2", when=None if j % 2 == 0 else "kk == 0") for j, (a, b, m, o) in enumerate((("(kk > 0.5 ? 0.16 : 0)", 0.5, "wood", "0"), (0.1, 0.16, "second", "0.045"), (0.5, 0.98, "wood", "0"), (0.36, 0.42, "second", "0.045"), (0.5, 0.501, "wood", "0"), (0.62, 0.67, "second", "0.045")))],
     sweep(rect(0.035, 0.2, 0, -0.09), [[f"e_ * {hx('1', v)}", hy("1", v), f"sd * {hz('1', v)}"] for v in ("(kk > 0.5 ? 0.12 : 0)", 0.33, 0.66, 0.99)], "wood", MID, let={**saddle("floor(i / 4)"), **EN, "sd": "i % 4 < 2 ? 1 : -1"}, count="pairs_ * 4"),
     sweep(rect(0.04, 0.22, 0, -0.12), [[hx(bend_(r), 0), hy(bend_(r), 0), f"{hz(bend_(r), 0)} - 0.03"] for r in (-1, -0.55, 0, 0.55, 1)], "wood", ALL, let=saddle("0"), turn=[0, "i * 180", 0], count=2), sweep(rect(0.025, 0.05, 0, -0.12), [[hx(bend_(r), 0), hy(bend_(r), 0), f"{hz(bend_(r), 0)} + 0.004"] for r in (-1, -0.55, 0, 0.55, 1)], "second", ALL, let=saddle("0"), turn=[0, "i * 180", 0], count=2),
     # inside: rafters, ridge beam, plates and ties
     sweep(rect(0.07, 0.09), [[f"sd * {hx('ss', v)}", f"{hy('ss', v)} - 0.17", f"sd * {hz('ss', v)}"] for v in (0.02, 0.35, 0.7, 0.99)], "weathered", NEAR, let={**saddle("0"), "sd": "i < 6 ? 1 : -1", "ss": "(i % 6 - 2.5) / 2.5 * 0.88"}, count=12), sweep(rect(0.12, 0.16), [[hx(bend_(r), 1), hy(bend_(r), 1) + " - 0.27", 0] for r in (-0.9, -0.6, 0, 0.6, 0.9)], "weathered", MID, let=saddle("0")),
     box("w * fl", 0.18, 0.18, [0, 0, f"{sg} * (d / 2 - 0.09)"], "weathered", MID, count=2, grain="x"), box(0.14, 0.18, "d - 0.4", ["w * fl * (i / nt - 0.5) * 0.98", 0.17, 0], "weathered", MID, count="nt + 1", grain="z"), box(0.12, "hb - 0.45", 0.12, ["w * fl * (i / nt - 0.5) * 0.98", 0.3, 0], "weathered", MID, count="nt + 1", grain="y")],
    dict(ww="w", fl="form == 0 ? 0.7 : 0.56", bb="d / 2 + 0.55", y0="0.3", pairs_="form == 0 ? pairs : 1", tip_="form == 0 ? clamp(h * 0.24, 0.6, 2) : 0.01", hs="h - 0.05 - (form == 0 ? tip_ : 0.1)", lift_="(hs - y0) * sweep_", hb="hs - lift_ - 0.0", nt="max(2, round(w / 3))"), over=0.75, loose=True, facts=[fact("horns_n", "Pontas", "Horns", "2 * pairs_")])

# ------------------------------------------------------------------ roofs laid over one another, like the leaves of a fan
def leaf_(kl, j):
    """Layer `kl` (0 the longest and lowest) and slope `j` (0 at the ridge)."""
    return dict(kl=kl, j=j, ln_="ww / 2 - kl * stepx", yp="h - fin - (layers - 1 - kl) * stepy", zi="bo * j / slopes - (j > 0 ? 0.14 : 0)", zo="bo * (j + 1) / slopes", sj="s0 * (1 - 0.2 * j)",
                yi="yp - s0 * bo / slopes * (j * (1.1 - 0.1 * j)) - 0.1 * j + (j > 0 ? 0.14 * sj : 0)", yo="yi - (zo - zi) * sj")


P_L = lambda per: leaf_(f"floor(i / (4 * slopes * {per}))", f"floor(i / (4 * {per})) % slopes")
ENDS4 = dict(e_="i % 2 == 0 ? -1 : 1", sd="i % 4 < 2 ? 1 : -1", lean="atan2(sj, 1)", lg="(zo - zi) / cos(lean)")
flame = [[0, "-0.2 * fl"], ["lg", "-0.2 * fl"]] + [q for t in range(5, -1, -1) for q in ([f"lg * {(t + 0.95) / 6:.4f}", "0.03 * fl"], [f"lg * {(t + 0.62) / 6:.4f}", "0.17 * fl"], [f"lg * {(t + 0.2) / 6:.4f}", "0.03 * fl"])]
thai = recipe("roof_thai", "Overlapping Thai roof", M + "2 to 4 layers stepping down 20 to 50 cm towards the ends, each slope broken 2 or 3 times, 50 to 60 degrees at the ridge and 30 to 40 at the eaves, glazed tiles with a border of another colour (Thailand, Laos)", ["ww", "h", "2 * bo"],
    [W(8, 4, 40, "Comprimento", "Length"), D(5, 3, 18, "Largura (sem o beiral)", "Width (without eaves)"), H(4.8, 3, 16), count("layers", "Camadas", "Layers", 3, 1, 4), count("slopes", "Quebras de cada água", "Breaks in each slope", 3, 2, 3), EAVE(0.8, 0.4, 1.5), switch("flames", "Pontas e chamas", "Finials and flames", True), TILES("scales_orange", kinds="roofing asia"), stuff("border", "Barrado das telhas", "Border tiles", "scales_green", "roofing asia"), stuff("gold", "Douração", "Gilding", "sign_gold", "paint metal wood"), WALL("lacquer_terracotta", "Oitão", "Gable")],
    [box("max(0.05, x2 - x1)", 0.03, "lc * 1.14", ["(x1 + x2) / 2", "yi + (yo - yi) * cu + 0.03 * cos(lean) - 0.015", "sd * (zi + (zo - zi) * cu + 0.03 * sin(lean))"], "tile", NEAR,
         let={"pc": "floor(i / (2 * slopes * rw))", **leaf_("pc == 0 ? layers - 1 : layers - 1 - ceil(pc / 2)", "floor(i / 2) % slopes"), "sd": "i % 2 == 0 ? 1 : -1", "rr": "floor(i / (2 * slopes)) % rw", "lean": "atan2(sj, 1)", "lc": "(zo - zi) / cos(lean) / rw", "cu": "(rr + 0.5) / rw", "e_": "pc % 2 == 1 ? -1 : 1", "xa": "pc == 0 ? 0.32 - ln_ : ww / 2 - (kl + 1) * stepx - 0.05", "xb": "ln_ - 0.32", "x1": "e_ > 0 ? xa : -xb", "x2": "e_ > 0 ? xb : -xa"}, count="(2 * layers - 1) * 2 * slopes * rw", turn=["sd * (lean - atan2(0.02, lc))", 0, 0], hide="bottom", grain="x"),
     box(0.34, 0.034, "lc * 1.14", ["e_ * (ln_ - 0.17)", "yi + (yo - yi) * cu + 0.034 * cos(lean) - 0.015", "sd * (zi + (zo - zi) * cu + 0.034 * sin(lean))"], "border", NEAR, let={**P_L("rw"), **ENDS4, "rr": "floor(i / 4) % rw", "lc": "lg / rw", "cu": "(rr + 0.5) / rw"}, count="layers * slopes * 4 * rw", turn=["sd * (lean - atan2(0.02, lc))", 0, 0], hide="bottom", grain="x"),
     *[box(f"max(0.05, x2 - x1 - {l})", h_, "lg" if k < 3 else 0.03, [f"(x1 + x2) / 2 + e2 * {o2}", "(yi + yo) / 2 - 0.05 + " + o if k < 3 else "yo - 0.1", "sd * (zi + zo) / 2" if k < 3 else "sd * (zo - 0.02)"], m, lv,
          let={"pc": "floor(i / (2 * slopes))", **leaf_("pc == 0 ? layers - 1 : layers - 1 - ceil(pc / 2)", "floor(i / 2) % slopes"), "sd": "i % 2 == 0 ? 1 : -1", "lean": "atan2(sj, 1)", "lg": "(zo - zi) / cos(lean)", "e2": "pc == 0 ? 0 : pc % 2 == 1 ? -1 : 1", "xa": "pc == 0 ? 0.01 - ln_ : ww / 2 - (kl + 1) * stepx - 0.05", "xb": "ln_ - 0.01", "x1": "pc % 2 == 1 ? -xb : xa", "x2": "pc % 2 == 1 ? -xa : xb"}, count="(2 * layers - 1) * slopes * 2", turn=["sd * lean", 0, 0] if k < 3 else None, hide="bottom left right back" if k in (1, 2) else None)
       for k, (l, h_, m, lv, o, o2) in enumerate((("0", 0.04, "gold", NEAR, "0", "0"), ("(pc == 0 ? 0.6 : 0.3)", 0.04, "tile", FROM_MID, "0.03", "(-0.15)"), ("0", 0.04, "border", FROM_MID, "0", "0"), ("0", 0.13, "gold", MID, "0", "0")))],
     sweep([[-0.13, -0.12], [0.13, -0.12], [0.08, 0.06], [0.05, 0.16], [-0.05, 0.16], [-0.08, 0.06]], [["-(ln_ - 0.03)", "yp + 0.04", 0], ["-ln_ * 0.5", "yp - 0.02", 0], ["ln_ * 0.5", "yp - 0.02", 0], ["ln_ - 0.03", "yp + 0.04", 0]], "border", ALL, let=leaf_("i", "0"), count="layers"),
     # the boards of each end, cut in flames, the tall finials and the small ones at each break
     [prism(0.05, [[f"zi + ({a}) * cos(lean) + ({b}) * sin(lean)", f"yi - ({a}) * sin(lean) + ({b}) * cos(lean)"] for a, b in flame], ["e_ * (ln_ + 0.012)", 0, 0], "gold", NEAR, let={**P_L("1"), **ENDS4}, turn=[0, "-90 * sd", 0], count="flames ? layers * slopes * 4 : 0"),
      prism(0.05, [[f"zi + ({a}) * cos(lean) + ({b}) * sin(lean)", f"yi - ({a}) * sin(lean) + ({b}) * cos(lean)"] for a, b in ((0, -0.2), ("lg", -0.2), ("lg", 0.05), (0, 0.05))], ["e_ * (ln_ + 0.012)", 0, 0], "gold", [1, 1], let={**P_L("1"), **ENDS4}, turn=[0, "-90 * sd", 0], count="layers * slopes * 4"),
      prism(0.05, [[f"zi + ({a}) * cos(lean) + ({b}) * sin(lean)", f"yi - ({a}) * sin(lean) + ({b}) * cos(lean)"] for a, b in ((0, -0.2), ("lg", -0.2), ("lg", 0.05), (0, 0.05))], ["e_ * (ln_ + 0.012)", 0, 0], "gold", NEAR, let={**P_L("1"), **ENDS4}, turn=[0, "-90 * sd", 0], count="flames ? 0 : layers * slopes * 4"),
      prism(0.045, [[f"zo + ({a}) * fl", f"yo + ({b}) * fl"] for a, b in ((-0.16, -0.12), (0.02, -0.16), (0.16, -0.06), (0.25, 0.12), (0.24, 0.36), (0.17, 0.2), (0.08, 0.1), (-0.06, 0.06))], ["e_ * (ln_ + 0.03)", 0, 0], "gold", NEAR, let={**P_L("1"), **ENDS4}, turn=[0, "-90 * sd", 0], count="flames ? layers * slopes * 4 : 0"),
      prism(0.06, [[f"({a}) * fs", f"({b}) * fs"] for a, b in ((-0.2, -0.1), (0.05, -0.1), (0.1, 0.1), (0.05, 0.28), (0.13, 0.46), (0.3, 0.52), (0.14, 0.58), (0.1, 0.74), (0.18, 1.12), (0.02, 0.8), (-0.04, 0.55), (-0.08, 0.3), (-0.1, 0.12))], ["e_ * (ln_ - 0.05)", "yp + 0.05", 0], "gold", MID, let={**leaf_("floor(i / 2)", "0"), "e_": "i % 2 == 0 ? -1 : 1"}, turn=[0, "90 - e_ * 90", 0], count="flames ? layers * 2 : 0")],
     # the gable: panels set in a gilded frame
     prism(0.12, [["-d / 2", 0], ["d / 2", 0], *[[f"{s}{z}", y] for s, z, y in (("", "d / 2", "yg(d / 2)"), ("", "bo / slopes", "yg(bo / slopes)"), ("", "0", "h - fin - (layers - 1) * stepy - 0.14"), ("-", "bo / slopes", "yg(bo / slopes)"), ("-", "d / 2", "yg(d / 2)"))]], [f"{ends} * (w / 2 - 0.35)", 0, 0], "body", ALL, count=2, turn=[0, 90, 0], joined=True),
     box(0.06, 0.12, "2 * min(d / 2, zg) - 0.1", [f"(i % 2 == 0 ? -1 : 1) * (w / 2 - 0.27)", "yy", 0], "gold", MID, let=dict(yy="0.02 + floor(i / 2) * (h - fin - (layers - 1) * stepy) * 0.27", zg="floor(i / 2) == 0 ? d / 2 : floor(i / 2) == 1 ? bo * 0.6 : bo * 0.26"), count=6),
     prism(0.05, [[f"xx + {a} * gs", f"yy + {b} * gs"] for a, b in ((0, -0.5), (0.16, -0.16), (0.36, 0), (0.16, 0.16), (0, 0.5), (-0.16, 0.16), (-0.36, 0), (-0.16, -0.16))], ["(i % 2 == 0 ? -1 : 1) * (w / 2 - 0.27)", 0, 0], "gold", NEAR, turn=[0, 90, 0], let=dict(q="floor(i / 2)", hg="h - fin - (layers - 1) * stepy", gs="q < 5 ? hg * 0.2 : hg * 0.18", yy="0.08 + hg * (q < 5 ? 0.135 : 0.41)", xx="q < 5 ? (q - 2) * d * 0.19 : (q - 6) * bo * 0.28"), count=16),
     # timbers seen from inside
     box("w - 0.7", 0.16, 0.16, [0, 0, f"{sg} * (d / 2 - 0.1)"], "wood", MID, count=2, grain="x"), box(0.14, 0.18, "d - 0.1", ["(w - 1.2) * (i / nt - 0.5)", 0.05, 0], "wood", MID, count="nt + 1", grain="z"), box(0.14, "h - fin - (layers - 1) * stepy - 0.4", 0.14, ["(w - 1.2) * (i / nt - 0.5)", 0.2, 0], "wood", MID, count="nt + 1", grain="y"), box("w - 0.8", 0.16, 0.12, [0, "h - fin - (layers - 1) * stepy - 0.32", 0], "wood", MID, grain="x")],
    dict(ww="w + 0.9", bo="d / 2 + eave", fs="clamp(h / 5, 0.8, 1.8)", fl="clamp((d / 2 + eave) / 3.3, 0.6, 1.3)", fin="flames ? 1.18 * fs : 0.25", stepx="w * 0.1", stepy="clamp(h * 0.06, 0.2, 0.6)", hr="h - fin - (layers - 1) * stepy - 0.16", s0="(hr - 0.1 * (slopes - 1)) / (bo / slopes * (slopes * (1.1 - 0.1 * slopes)))", rw="max(1, min(floor((520 - (2 * layers - 1) * slopes * 8 - layers * slopes * 12) / ((2 * layers - 1) * 2 * slopes + 4 * layers * slopes)), round(bo / slopes / 0.32)))", nt="max(1, min(12, round((w - 1.2) / 2.6)))"),
    over=0.7, below=0.15, loose=True, facts=[fact("leaves", "Lâminas de telhado", "Roof leaves", "(2 * layers - 1) * slopes * 2")])
thai["params"].append(WOOD("painted_red", "Vigas", "Beams"))
thai = eval(re.sub(r"yg\(((?:[^()]|\([^()]*\))*)\)", r"(h - fin - (layers - 1) * stepy - s0 * (\1) * (1 - 0.1 * ((\1) * slopes / bo - 1)) - 0.1 * floor((\1) * slopes / bo) - 0.12)", repr(thai)))
ALL_OF = [asian, tiers_, gambrel, hh, polygon, monitor, horn, thai]
if __name__ == "__main__":
    save(*ALL_OF)
