"""city.street, first part: what the street lends to whoever walks by. Usage: python tools/families/street.py"""
from facade import DIGIT, S, blunt, wide_of, word
from parts import *

M = "Market sizes: "
NBR = "Street furniture; "
W = lambda d, lo, hi, pt="Largura", en="Width", **k: length("w", pt, en, d, lo, hi, "x", **k)
D = lambda d, lo, hi, pt="Profundidade", en="Depth", **k: length("d", pt, en, d, lo, hi, "z", **k)
H = lambda d, lo, hi, pt="Altura", en="Height", **k: length("h", pt, en, d, lo, hi, "y", **k)
METAL = lambda d="iron_black", pt="Metal", en="Metal", when=None, id="metal": stuff(id, pt, en, d, "metal paint", when)
STONE = lambda d="concrete_fair", pt="Concreto ou pedra", en="Concrete or stone", when=None, id="stone": stuff(id, pt, en, d, "stone masonry", when)
WOOD = lambda d="teak", pt="Madeira", en="Timber", when=None, id="wood": stuff(id, pt, en, d, "wood paint", when)
PAINT = lambda d, pt="Cor", en="Colour", when=None, id="body": stuff(id, pt, en, d, "paint metal plastic", when)
LEAF = lambda d="leaf_hedge", when=None: stuff("leaf", "Folhas", "Leaves", d, "leaf", when)
FLOWER = lambda d="flower_pink", when=None: stuff("flower", "Flores", "Flowers", d, "flower", when)

# the letters that facade.py has no use for
S.update({" ": (0.2, []), "Q": (0.74, [*S["O"][1], [[0.46, 0.26], [0.76, -0.06]]]), "Z": (0.62, [[[0, 1], [0.62, 1], [0, 0], [0.62, 0]]])})


# ------------------------------------------------------------------ helpers
def foot(x, z, side, m="metal", y="0", many=None, let=None, bolts=True, when=None):
    """A square plate under a post, held by four bolts. x and z may use k, which post it is."""
    n = many or "1"
    out = [box(side, 0.012, side, [x, y, z], m, MID, let=dict(k="i", **(let or {})), count=n, round=0.002, when=when)]
    if bolts:
        out.append(cyl(0.009, 0.012, [v(x, f"{sx} * (({side}) / 2 - 0.022)"), v(y, 0.0115), v(z, f"(i % 4 < 2 ? -1 : 1) * (({side}) / 2 - 0.022)")], "galvanised", NEAR, let=dict(k="floor(i / 4)", **(let or {})), count=f"({n}) * 4", hide="bottom", when=when))
    return out


def round_ring(r, axis="x", n=16):
    """The points of a circle whose plane stands across `axis`."""
    c = [(a, b) for a, b in cuts(n)]
    spot = {"x": lambda a, b: [0, f"({r}) * {a:.4f}", f"({r}) * {b:.4f}"], "y": lambda a, b: [f"({r}) * {a:.4f}", 0, f"({r}) * {b:.4f}"], "z": lambda a, b: [f"({r}) * {a:.4f}", f"({r}) * {b:.4f}", 0]}[axis]
    return [spot(a, b) for a, b in c + c[:1]]


def shrub(many, cards, at, rx, ry, rz, size, m="leaf", own=None, seed=0, when=None):
    """Rounded shrubs: a dark leafy heart, `cards` clumps lying on each, looking out and up, and sprigs that break the outline. `at`: the foot; formulas may use b, which shrub."""
    x, y, z = at
    own = own or {}
    r = lambda q: f"rand(i * 7 + {seed + q})"
    let = lambda each: dict(b=f"floor(i / max(1, {each}))", **own, up=f"-0.5 + 1.47 * {r(1)}", el="atan2(up, sqrt(1 - up * up))", az=f"360 * {r(2)}", cs=f"({size}) * (0.75 + 0.5 * {r(3)})")
    few = f"ceil(({cards}) * 0.4)"
    return [puff(f"({rx}) * 1.55", f"({ry}) * 1.6", f"({rz}) * 1.55", [x, y, z], m, MID, let=dict(b="i", **own), count=many, when=when, round=f"min(({rx}), ({ry})) * 0.7", crown=f"({ry}) * 0.1"),
            part("card", m, MID, [f"{x} + (({rx}) * 0.94 * cos(el) + 0.5 * cs * sin(el)) * sin(az)", f"{y} + ({ry}) * (1 + sin(el)) - cs / 2 * cos(el)", f"{z} + (({rz}) * 0.94 * cos(el) + 0.5 * cs * sin(el)) * cos(az)"], size=["cs", "cs"], let=let(cards), count=f"({many}) * ({cards})", when=when, turn=[f"-el * 0.8 - 30 * {r(5)}", f"az + 70 * ({r(4)} - 0.5)", 0], picture="clump"),
            part("card", m, NEAR, [f"{x} + ({rx}) * 0.8 * cos(el) * sin(az)", f"{y} + ({ry}) * (1 + 0.75 * sin(el)) - 0.01", f"{z} + ({rz}) * 0.8 * cos(el) * cos(az)"], size=["cs * 0.62", "cs * 0.8"], let=let(few), count=f"({many}) * {few}", when=when, turn=["max(12, el * 0.6 + 35) - 90", f"az + 180 + 50 * ({r(4)} - 0.5)", 0], picture="crown_bough"),
            box(f"({rx}) * 1.85", f"({ry}) * 1.85", f"({rz}) * 1.85", [x, y, z], m, FAR, let=dict(b="i", **own), count=many, when=when, taper=0.8)]


STAR = [[f"fs * {r * math.cos(math.radians(36 * k + 18)):.3f}", f"fs * {r * math.sin(math.radians(36 * k + 18)):.3f}"] for k, r in enumerate([1, 0.52] * 5)]


def blossoms(many, let, at, turn, m="flower", when=None):
    """Flowers of five petals with a yellow heart; `let` gives fs, half the flower's width."""
    x, y, z = at
    return [prism(0.004, STAR, at, m, NEAR, count=many, let=let, when=when, turn=turn), box("fs * 0.5", "fs * 0.5", 0.012, [x, f"{y} - fs * 0.25", z], "label_gold", NEAR, count=many, let=let, when=when, turn=turn, hide="back"), box("fs * 1.5", "fs * 1.5", 0.01, [x, f"{y} - fs * 0.75", z], m, [1, 1], count=many, let=let, when=when, turn=turn, hide="left right top bottom back")]


def facing(x, y, z, yaw="0"):
    """A flat face standing at (x, y, z) and looking `yaw` degrees to the left of +z: gives where (across, up, out) falls."""
    if str(yaw) == "0":
        return lambda u, r=0, lift=0: [v(x, u), v(y, r), v(z, lift)]
    return lambda u, r=0, lift=0: [v(x, f"({u}) * cos({yaw})", f"({lift}) * sin({yaw})"), v(y, r), v(z, f"-({u}) * sin({yaw})", f"({lift}) * cos({yaw})")]


def round_word(text, cap, r, y, m, at=(0, 0, 0), middle="0", thick="0.055", lv=NEAR, **k):
    """A word of strokes laid round a column of radius r, its middle looking `middle` degrees to the left of +z."""
    out, x = [], -wide_of(text) / 2
    for c in text:
        for line in S[c][1]:
            a = lambda p: f"(({middle}) + ({cap}) * {x + p[0]:.4f} / ({r}) * 57.296)"
            for some, levels in ((blunt(line), NEAR), (line, [1, 1])) if lv == MID and blunt(line) != line else ((blunt(line), lv),):
                out.append(tube(f"({cap}) * {thick}", [[f"({r}) * sin{a(p)}", f"({y}) + ({cap}) * {p[1]:.4g}", f"({r}) * cos{a(p)}"] for p in some], list(at), m, levels, section="square", **k))
        x += S[c][0] + 0.3
    return out


# ------------------------------------------------------------------ bench
FRAME_X = "-run_ / 2 + run_ * {} / (nf - 1)"
fx = FRAME_X.format("i")
zb = lambda y: f"zr - 0.02 - ({y}) * tan(lean)"  # the middle of the back's iron at a height above the seat
dip = lambda u: f"0.018 * sin(180 * ({u}))"
under = lambda u, t="0.036": [0, f"h - {t} - {dip(u)}", f"zf - sd * ({u})"]  # the line of the bearer under the slats
strap = lambda path, m="metal", wide=0.02, thick=0.012, levels=MID, bend=0.05, at=(fx, 0, 0), **k: tube(wide, path, at, m, levels, bend=bend, section="flat", thick=thick, **k)
rod = lambda path, r=0.015, levels=MID, bend=0.1, at=(fx, 0, 0), **k: tube(r, path, at, "metal", levels, bend=bend, **k)
piece = dict(j="floor(i / rows)", x0="j == 0 ? -w / 2 : -run_ / 2 + run_ * j / nj", x1="j == nj - 1 ? w / 2 : -run_ / 2 + run_ * (j + 1) / nj")
slat = lambda n, extra: dict(rows=n, **piece, u=f"(i % ({n}) + 0.5) / ({n})", **extra)

bench = recipe("street_bench", "Street bench", NBR + "market sizes: seat 45 cm above the floor and 45 cm deep, 60 cm per person, back tilted 12 degrees up to 87 cm, slats of 6 to 9 cm by 3 cm, supports every 1.50 m; NBR 9050: clear space beside it for a wheelchair (80 x 120 cm)", ["w", "back ? h + 0.42 : h", "d"],
    [W(1.8, 0.7, 8, "Comprimento", "Length"), D(0.62, 0.42, 0.85), H(0.45, 0.4, 0.5, "Altura do assento", "Seat height"), length("board", "Largura da ripa", "Slat width", 0.065, 0.04, 0.16), choice("frame", "Apoio", "Support", "cast", ("cast", "Ferro fundido", "Cast iron"), ("steel", "Barra de aço dobrada", "Bent steel bar"), ("block", "Blocos de concreto", "Concrete blocks")),
     switch("back", "Encosto", "Back", True), choice("arms", "Braços", "Armrests", "all", ("none", "Sem", "None"), ("ends", "Nas pontas", "At the ends"), ("all", "Em todos os apoios", "On every support"), when="back"), WOOD("teak", "Ripas", "Slats"), METAL("iron_black", "Ferro", "Iron"), STONE("concrete_fair", "Blocos", "Blocks", "frame == 2")],
    [box("x1 - x0 - 0.004", 0.03, "sd / ns - 0.012", ["(x0 + x1) / 2", f"h - 0.03 - {dip('u')}", "zf - sd * u"], "wood", ALL, let=slat("ns", {}), count="ns * nj", turn=["-atan2(0.0565 * cos(180 * u), sd)", 0, 0], round=0.005, grain="x"),
     box("x1 - x0 - 0.004", "0.31 / nb - 0.012", 0.028, ["(x0 + x1) / 2", "h + yy - 0.155 / nb + 0.006", f"{zb('yy')} + 0.0215"], "wood", ALL, let=slat("nb", dict(yy="0.105 + 0.31 * u")), count="back ? nb * nj : 0", turn=["-lean", 0, 0], round=0.005, grain="x"),
     cyl(0.0075, 0.003, [FRAME_X.format("k"), f"h - {dip('u')} - 0.0005", "zf - sd * u"], "galvanised", NEAR, let=dict(k="floor(i / ns)", u="(i % ns + 0.5) / ns"), count="ns * nf", hide="bottom"),
     cyl(0.0075, 0.003, [FRAME_X.format("k"), "h + yy - 0.0015", f"{zb('yy')} + 0.037"], "galvanised", NEAR, let=dict(k="floor(i / nb)", yy="0.105 + 0.31 * (i % nb + 0.5) / nb"), count="back ? nb * nf : 0", turn=["90 - lean", 0, 0], hide="bottom"),
     strap([under("0.03"), under("0.25"), under("0.5"), under("0.75"), under("0.97")], count="nf", bend=0.3),
     # cast iron: curved legs, a ring and a tie between them; the back leg rises to carry the back
     on("frame == 0", [rod([[0, 0.01, "zf - 0.015"], [0, "h * 0.3", "zf - 0.07"], [0, "h * 0.68", "zf - 0.03"], [0, "h - 0.05", "zf - 0.05"]], count="nf", r=0.017, levels=ALL), rod([[0, 0.01, "-d / 2 + 0.02"], [0, "h * 0.32", "zr + 0.075"], [0, "h * 0.72", "zr + 0.01"], [0, "h - 0.05", "zr + 0.03"]], count="nf", r=0.017, levels=ALL), rod(round_ring("0.066"), 0.009, NEAR, 0, (fx, "h - 0.147", "(zf + zr) / 2 + 0.005"), count="nf"), rod([[0, "h - 0.228", "zf - 0.05"], [0, "h - 0.228", "zr + 0.045"]], 0.01, count="nf"), box(0.055, 0.014, 0.075, [FRAME_X.format("floor(i / 2)"), 0, "i % 2 == 0 ? zf - 0.02 : -d / 2 + 0.036"], "metal", MID, count="nf * 2", round=0.004)]),
     # bent bar: one closed trapezium stands under each bearer
     on("frame == 1", [strap([[0, "h - 0.049", "zf - 0.05"], [0, 0.007, "zf - 0.012"], [0, 0.007, "zr + 0.0"], [0, "h - 0.049", "zr + 0.06"]], wide=0.028, count="nf", bend=0.03, levels=ALL)]),
     on("frame == 2", [prism(0.13, [["-zf + 0.05", 0], ["-zr - 0.01", 0], ["-zr - 0.03", "h - 0.05"], ["-zf + 0.02", "h - 0.05"]], [fx, 0, 0], "stone", ALL, count="nf", turn=[0, 90, 0], round=0.012)]),
     strap([[0, "h - 0.05", "zr + 0.02"], [0, "h - 0.02", zb("-0.02")], [0, "h + 0.415", zb("0.415")]], count="back ? nf : 0", bend=0.06, levels=ALL),
     strap([[0, "h + 0.215", zb("0.215")], [0, "h + 0.235", "zr + 0.1"], [0, "h + 0.225", "zf - 0.05"], [0, "h + 0.19", "zf - 0.012"], [0, "h + 0.09", "zf - 0.05"], [0, "h - 0.04", "zf - 0.03"]], count="back && arms > 0 ? nf : 0", when="arms == 2 || i == 0 || i == nf - 1", wide=0.024, bend=0.07, levels=ALL)],
    dict(lean="12", zf="d / 2 - 0.015", zr="back ? -d / 2 + 0.13 : -d / 2 + 0.015", sd="zf - zr", ns="max(2, round(sd / (board + 0.012)))", nb="max(1, round(0.31 / (board + 0.012)))", run_="w - 0.14", nj="ceil(w / 3)", nf="nj * max(1, ceil(run_ / nj / 1.5)) + 1", places="max(1, round(w / 0.6))"),
    clear=dict(front=0.6), over=0.03, anchors=[anchor("seat", "sit", ["-w / 2 + w * (i + 0.5) / places", "h", "(zf + zr) / 2 - 0.03"], 0, count="places")], facts=[fact("seats", "Lugares", "Seats", "places"), fact("supports", "Apoios", "Supports", "nf")])

# ------------------------------------------------------------------ the "papeleira": a moulded plastic bin, narrower at its foot, under a hood with a wide mouth
def moulded_bin(x, y, z, wide, deep, tall, m="body", moves="bin", many=None, let=None, dark="bag_black"):
    """Body, collar, and the hood that opens backwards. x, y, z: the middle of its foot; tall: up to the collar; the hood adds 17 cm."""
    kw = dict(let=let or dict(k="i"), count=many)
    a, b, up = f"({wide}) / 2 + 0.006", f"({wide}) / 2 - 0.036", v(y, tall, 0.012)
    hood = [[f"-({a})", 0], [a, 0], [b, 0.158, 0.055], [f"-({b})", 0.158, 0.055]]
    into = lambda t, foot="0", top="0.158": [[f"-({a}) + {t}", foot, 0.02], [f"({a}) - {t}", foot, 0.02], [f"({b}) - {t}", f"{top} - {t}", 0.04], [f"-({b}) + {t}", f"{top} - {t}", 0.04]]
    zf_ = v(z, f"({deep}) / 2")
    return [box(wide, tall, deep, [x, y, z], m, ALL, taper=0.8, round=0.046, **kw), box(f"({wide}) + 0.024", 0.04, f"({deep}) + 0.024", [x, v(y, tall, -0.028), z], m, MID, round=0.018, **kw), box(f"({wide}) - 0.05", 0.004, f"({deep}) - 0.05", [x, v(y, tall, 0.011), z], dark, MID, hide="bottom", **kw),
            prism(f"({deep}) - 0.03", hood, [x, up, v(z, -0.012)], m, MID, holes=[into("0.007", "0.004")], moves=moves, **kw), prism(0.012, hood, [x, up, v(z, f"-({deep}) / 2 + 0.004")], m, MID, round=0.004, moves=moves, **kw),
            prism(0.03, [[p[0], p[1], *p[2:]] for p in hood], [x, up, v(zf_, -0.012)], m, MID, holes=[into("0.034", "0.028", "0.148")], round=0.008, moves=moves, **kw), prism(0.002, into("0.02", "0.02"), [x, up, v(zf_, -0.075)], "shadow_gap", MID, moves=moves, **kw), box(f"({wide}) - 0.03", 0.158, deep, [x, up, z], m, FAR, hide="bottom", **kw), box(f"({wide}) - 0.12", 0.09, 0.004, [x, v(up, 0.03), v(zf_, 0.002)], "shadow_gap", FAR, hide="top bottom left right back", **kw)]


# ------------------------------------------------------------------ litter bin
bx = "-w / 2 + w / n0 * (i + 0.5)"
drum_x = "-w / 2 + w / nb * ({} + 0.5)"
shell = lambda r, t, a, b: [[f"{r} - {t}", a], [r, a], [r, b], [f"{r} - {t}", b], [f"{r} - {t}", a]]
bin_ = recipe("street_bin", "Litter bin", NBR + "measured on the 50-litre plastic bins of Brazilian city halls: 43 cm wide, 35 cm deep, 75 cm high with its hood, hung on a steel post with its mouth at 1 to 1.10 m; cylindrical basket of 45 cm; NBR 9050: opening within reach of a wheelchair user, here between 40 cm and 1.20 m above the floor", ["w", "h", "d"],
    [W(0.48, 0.4, 4), D(0.42, 0.34, 0.6), H(1.22, 0.95, 1.4), choice("kind", "Modelo", "Model", "post", ("post", "Papeleira no poste", "Plastic, on a post"), ("drum", "Cilíndrica", "Drum"), ("slats", "Quadrada com ripas", "Square with slats")), switch("sign", "Letreiro", "Sign", True, "kind < 2"), PAINT("plastic_green", "Cor", "Colour", "kind < 2"), METAL("graphite", "Estrutura", "Frame"), WOOD("oak_natural", "Ripas", "Slats", "kind == 2")],
    [# the plastic bin, hung before its post by two brackets
     on("kind == 0", [moulded_bin(bx, "yb", "zb", "bw", "bd", "tb", many="n0"), box(0.06, "h - 0.16", 0.06, [bx, 0.006, "-d / 2 + 0.032"], "metal", ALL, count="n0", round=0.004, grain="y"), box(0.066, 0.01, 0.066, [bx, "h - 0.156", "-d / 2 + 0.032"], "plastic_black", NEAR, count="n0", round=0.003), foot("-w / 2 + w / n0 * (k + 0.5)", "-d / 2 + 0.09", 0.18, many="n0"), box("i % 2 == 0 ? 0.11 : 0.09", 0.05, "zb - bd * (i % 2 == 0 ? 0.485 : 0.43) + d / 2 - 0.03", ["-w / 2 + w / n0 * (floor(i / 2) + 0.5)", "i % 2 == 0 ? yb + tb - 0.12 : yb + tb * 0.3", "(zb - bd * (i % 2 == 0 ? 0.485 : 0.43) - d / 2 + 0.05) / 2"], "metal", MID, count="n0 * 2", round=0.003),
      word("TRASH", "bw * 0.13", r="0.095", at=[bx, "yb + tb * 0.56", "zb + bd * 0.4565 - 0.001"], m="signal_white", when="sign", lv=NEAR, count="n0", turn=["atan2(bd * 0.1, tb)", 0, 0]), box("bw * 0.5", "bw * 0.012", 0.003, ["-w / 2 + w / n0 * (floor(i / 2) + 0.5)", "yb + tb * 0.56 + bw * (i % 2 == 0 ? -0.05 : 0.17)", "zb + bd * (i % 2 == 0 ? 0.451 : 0.4665)"], "signal_white", NEAR, count="sign ? 2 * n0 : 0", turn=["atan2(bd * 0.1, tb)", 0, 0])]),
     # drum: a fixed shell, a curved door, a pail inside and a domed lid on three stays
     on("kind == 1", [lathe(shell("dr", "0.004", 0.07, "h - 0.27"), [drum_x.format("i"), 0, 0], "body", ALL, count="nb", sweep=230, turn=[0, -25, 0]), lathe(shell("dr", "0.004", 0.075, "h - 0.275"), [drum_x.format("i"), 0, 0], "body", ALL, count="nb", sweep=128, turn=[0, 206, 0], moves="bin"), lathe([[0, 0], ["dr - 0.03", 0], ["dr - 0.03", 0.05], ["dr - 0.012", 0.05], ["dr - 0.012", 0.07], [0, 0.07]], [drum_x.format("i"), 0, 0], "metal", MID, count="nb"), lathe([[0, 0.08], ["dr - 0.045", 0.08], ["dr - 0.03", "h - 0.3"], ["dr - 0.034", "h - 0.3"], ["dr - 0.05", 0.084], [0, 0.084]], [drum_x.format("i"), 0, 0], "galvanised", MID, count="nb"),
      tube(0.008, round_ring("dr + 0.002", "y", 20), [drum_x.format("floor(i / 2)"), "i % 2 == 0 ? 0.078 : h - 0.268", 0], "metal", MID, count="nb * 2"), lathe([["dr + 0.006", 0], ["dr + 0.012", 0.005], ["dr + 0.008", 0.014], ["dr * 0.8", 0.06], ["dr * 0.45", 0.088], [0, 0.098], [0, 0.092], ["dr * 0.45", 0.082], ["dr * 0.8", 0.052], ["dr + 0.004", 0.003]], [drum_x.format("i"), "h - 0.098", 0], "body", ALL, count="nb"),
      bar(0.006, [[0, "h - 0.3", 0], [0, "h - 0.085", 0]], [f"{drum_x.format('floor(i / 3)')} + (dr - 0.014) * sin(120 * i + 60)", 0, "(dr - 0.014) * cos(120 * i + 60)"], "metal", MID, count="nb * 3"), box(0.012, 0.09, 0.012, [f"{drum_x.format('i')} + dr * 0.74", "h * 0.42", "dr * 0.68"], "metal", NEAR, count="nb", round=0.003, moves="bin"), lathe([["dr + 0.0005", 0], ["dr + 0.0025", 0.002], ["dr + 0.0025", 0.118], ["dr + 0.0005", 0.12], ["dr + 0.0005", 0]], [drum_x.format("i"), "h * 0.5", 0], "signal_white", MID, count="sign ? nb : 0", sweep=54, turn=[0, 243, 0], moves="bin"), round_word("TRASH", "dr * 0.17", "dr + 0.003", "h * 0.5 + 0.06 - dr * 0.085", "lacquer_graphite", (drum_x.format("i"), 0, 0), count="sign ? nb : 0", moves="bin")]),
     # square: corner posts, slats on four sides, the front ones on a door
     on("kind == 2", [box(0.035, "h - 0.16", 0.035, [f"{drum_x.format('floor(i / 4)')} + {sx} * (sb / 2 - 0.0175)", 0, "(i % 4 < 2 ? -1 : 1) * (d / 2 - 0.0175)"], "metal", ALL, count="nb * 4", round=0.002, grain="y"), box(0.012, "h - 0.27", "(d - 0.07) / nz - 0.01", [f"{drum_x.format('floor(i / (2 * nz))')} + {sx} * (sb / 2 - 0.012)", 0.06, "-d / 2 + 0.035 + (d - 0.07) * (floor(i / 2) % nz + 0.5) / nz"], "wood", ALL, count="nb * 2 * nz", round=0.002, grain="y"), box("(sb - 0.074) / nq - 0.01", "h - 0.27", 0.012, [f"{drum_x.format('floor(i / nq)')} - sb / 2 + 0.037 + (sb - 0.074) * (i % nq + 0.5) / nq", 0.06, "d / 2 - 0.012"], "wood", ALL, count="nb * nq", round=0.002, grain="y", moves="bin"), box("(sb - 0.074) / nq - 0.01", "h - 0.27", 0.012, [f"{drum_x.format('floor(i / nq)')} - sb / 2 + 0.037 + (sb - 0.074) * (i % nq + 0.5) / nq", 0.06, "-d / 2 + 0.012"], "wood", MID, count="nb * nq", round=0.002, grain="y"),
      box("sb - 0.08", 0.03, 0.006, [drum_x.format("floor(i / 2)"), "i % 2 == 0 ? 0.1 : h - 0.28", "d / 2 - 0.022"], "metal", NEAR, count="nb * 2", moves="bin"), box("sb - 0.1", "h - 0.29", "d - 0.1", [drum_x.format("i"), 0.05, 0], "galvanised", MID, count="nb", round=0.01), box("sb - 0.12", 0.002, "d - 0.12", [drum_x.format("i"), "h - 0.2402", 0], "shadow_gap", MID, count="nb", hide="bottom left right front back"), box("sb - 0.036", 0.02, "d - 0.036", [drum_x.format("i"), 0.045, 0], "metal", MID, count="nb"), box("sb - 0.036", 0.025, 0.02, [drum_x.format("floor(i / 2)"), "h - 0.186", f"{sx} * (d / 2 - 0.012)"], "metal", MID, count="nb * 2", hide="left right"),
      box("sb", 0.03, "d", [drum_x.format("i"), "h - 0.03", 0], "metal", ALL, count="nb", round=0.006), box("sb - 0.06", 0.012, "d - 0.06", [drum_x.format("i"), "h - 0.042", 0], "metal", NEAR, count="nb"), box(0.02, 0.135, 0.02, [f"{drum_x.format('floor(i / 4)')} + {sx} * (sb / 2 - 0.0175)", "h - 0.165", "(i % 4 < 2 ? -1 : 1) * (d / 2 - 0.0175)"], "metal", MID, count="nb * 4", hide="top bottom"), box(0.012, 0.1, 0.01, [f"{drum_x.format('i')} + sb / 2 - 0.06", "h * 0.5", "d / 2 - 0.0"], "metal", NEAR, count="nb", round=0.003, moves="bin")])],
    dict(n0="max(1, round(w / 0.6))", bw="min(0.46, w / n0 - 0.05)", bd="d - 0.085", zb="d / 2 - bd / 2 - 0.012", nb="max(1, round(w / 0.55))", tb="0.56", yb="h - tb - 0.17", dr="min(w / nb, d) / 2 - 0.012", sb="w / nb - (nb > 1 ? 0.08 : 0)", nz="max(2, round((d - 0.07) / 0.06))", nq="max(3, round((sb - 0.074) / 0.06))"),
    clear=dict(front=0.5), loose=True, over=0.05, moving=[dict(id="bin", name=two("Cesto", "Bin"), kind="hinge", axis=["kind == 0 ? 1 : 0", "kind == 0 ? 0 : 1", 0], each="kind == 0 ? n0 : nb", at=["kind == 0 ? 0 : -w / 2 + w / nb * (i + 0.5) - (kind == 1 ? dr * 0.88 : sb / 2 - 0.02)", "kind == 0 ? yb + tb + 0.012 : 0", "kind == 0 ? zb - bd / 2 : kind == 1 ? dr * 0.45 : d / 2 - 0.006"], open="kind == 0 ? -75 : -100", seconds=0.8)],
    anchors=[anchor("throw", "hand", ["-w / 2 + w / (kind == 0 ? n0 : nb) * 0.5", "h - 0.12", "d / 2"], 180)], facts=[fact("litres", "Capacidade", "Capacity", "round(kind == 0 ? n0 * bw * bd * tb * 720 : kind == 1 ? nb * 3.14 * dr * dr * (h - 0.35) * 900 : nb * sb * d * (h - 0.3) * 800)", "L")])


def bucket(x, y, z, wide, deep, tall, low_w="0.09", low_d="0.09", m="body", **k):
    """An open bin with sloping walls: wide and deep at its rim, narrower at its foot by low_w and low_d."""
    a = lambda p, q: [f"{p} * (({wide}) - ({low_w})) / 2", 0, f"{q} * (({deep}) - ({low_d})) / 2"]
    b = lambda p, q: [f"{p} * (({wide}) / 2 - 0.003)", tall, f"{q} * (({deep}) / 2 - 0.003)"]
    side = lambda p, q: sheet(0.006, [a(*p), a(*q), b(*q), b(*p)], [x, y, z], m, ALL, **k)
    return [side((-1, 1), (1, 1)), side((1, -1), (-1, -1)), side((1, 1), (1, -1)), side((-1, -1), (-1, 1)), box(f"({wide}) - ({low_w})", 0.008, f"({deep}) - ({low_d})", [x, y, z], m, MID, **k)]


# ------------------------------------------------------------------ recycling
SORTS = [("PAPER", "plastic_blue"), ("PLASTIC", "plastic_red"), ("GLASS", "plastic_green"), ("METAL", "plastic_yellow"), ("ORGANIC", "sign_brown"), ("WASTE", "plastic_grey")]
HUES = [m for _, m in SORTS]
each_bin = "-w / 2 + u * (i + 0.5)"
post_x = "clamp(-w / 2 + u * round(nb * {} / np), 0.004 - w / 2, w / 2 - 0.004)"  # between two bins, so that the open lids pass
ARROW = [[f"u * {0.27 * a:.4f}", f"u * {0.27 * b:.4f}"] for a, b in ((-0.36, -0.36), (0.1, -0.36), (0.1, -0.5), (0.42, -0.27), (0.1, -0.04), (0.1, -0.18), (-0.257, -0.18))]


def three_arrows(y, z, lean="0", **k):
    """The three arrows that chase each other, on a front that leans back by `lean`."""
    return prism(0.0015, ARROW, ["-w / 2 + u * (floor(i / 3) + 0.5)", y, z], "signal_white", MID, count="nb * 3", let=dict(tl=lean), turn=["tl * cos(120 * i)", "-tl * sin(120 * i)", "120 * i"], **k)


recycling = recipe("recycling_bins", "Recycling bins", "CONAMA Resolution 275/2001: blue paper, red plastic, green glass, yellow metal, brown organic, grey general; " + M + "basket of 50 to 80 litres 40 to 50 cm wide; NBR 9050: opening within reach of a wheelchair user, here between 40 cm and 1.20 m above the floor", ["w", "h", "d"],
    [W(2.0, 0.9, 3.4), D(0.46, 0.38, 0.65), H(1.4, 1.2, 1.8), choice("kind", "Modelo", "Model", "rack", ("rack", "Cestos com tampa na estrutura", "Lidded bins on a frame"), ("cabinet", "Armário com portas", "Cabinet with doors")), METAL("graphite", "Estrutura", "Frame")],
    [# the frame: posts at the back, their feet, the rails that carry the bins
     on("kind == 0", [box(0.05, "h", 0.05, [post_x.format("i"), 0, "-d / 2 + 0.03"], "metal", ALL, count="np + 1", round=0.003, grain="y"), box(0.07, 0.012, "d - 0.02", [post_x.format("i"), 0, 0], "metal", MID, count="np + 1", round=0.002), cyl(0.008, 0.01, [post_x.format("floor(i / 2)"), 0.0115, f"{sx} * (d / 2 - 0.05) + 0.03"], "galvanised", NEAR, count="(np + 1) * 2", hide="bottom"),
      box("w + 0.02", 0.04, 0.03, [0, "i == 0 ? yb - 0.0405 : yb + tb - 0.09", "-d / 2 + 0.0705"], "metal", MID, count=2, round=0.003), box("w + 0.022", 0.03, 0.03, [0, "yb - 0.0305", "d / 2 - 0.14"], "metal", MID, round=0.003), box(0.03, 0.03, "d - 0.241", [post_x.format("i"), "yb - 0.0305", -0.0345], "metal", MID, count="np + 1", hide="front back"),
      moulded_bin(each_bin, "yb", "0.05", "bw", "dd", "tb", HUES, "lid", "nb"),
      three_arrows("yb + tb * 0.5", "0.05 + dd * 0.45 + 0.0012", "atan2(dd * 0.1, tb)")]),
     # the cabinet: boards all round, a wall between two bins, a pail behind each door
     on("kind == 1", [box("w", 0.025, "d", [0, "i == 0 ? 0.08 : hs - 0.025", 0], "metal", ALL, count=2, round=0.004), box("w - 0.06", 0.08, "d - 0.08", [0, 0, 0], "metal", ALL, hide="top bottom"), box("w - 0.004", "hs - 0.13", 0.006, [0, 0.105, "-d / 2 + 0.005"], "metal", ALL, hide="top bottom"), box(0.02, "hs - 0.13", "d - 0.03", ["-w / 2 + 0.012 + (w - 0.024) * i / nb", 0.105, -0.004], "metal", ALL, count="nb + 1", hide="top bottom", round=0.001),
      box("u - 0.03", 0.26, 0.012, [each_bin, "hs - 0.287", "d / 2 - 0.008"], HUES, ALL, count="nb", round=0.003), box("u - 0.03", "hs - 0.4", 0.016, [each_bin, 0.108, "d / 2 - 0.01"], HUES, ALL, count="nb", round=0.003, moves="lid"), box(0.012, 0.1, 0.014, [f"{each_bin} + u / 2 - 0.05", "hs * 0.45", "d / 2 + 0.0035"], "metal", NEAR, count="nb", round=0.003, moves="lid"), bucket(each_bin, 0.108, -0.01, "u - 0.08", "d - 0.09", "hs - 0.48", "0.05", "0.05", "galvanised", count="nb"),
      # a mouth for each kind: a slit for paper, a round one for bottles and cans, a square one for the rest
      box("i == 0 ? u * 0.6 : 0.17", "i == 0 ? 0.045 : 0.11", 0.004, [each_bin, "hs - 0.157 - (i == 0 ? 0.0225 : 0.055)", "d / 2 - 0.0005"], "shadow_gap", MID, count="nb", when="i == 0 || i > 3"), box("(i % nb == 0 ? u * 0.6 : 0.17) + 0.024", 0.012, 0.012, ["-w / 2 + u * (i % nb + 0.5)", "hs - 0.163 + (i < nb ? 1 : -1) * (i % nb == 0 ? 0.0285 : 0.061)", "d / 2 + 0.002"], "metal", MID, count="nb * 2", when="i % nb == 0 || i % nb > 3", round=0.003),
      cyl(0.07, 0.004, [each_bin, "hs - 0.159", "d / 2 - 0.0005"], "shadow_gap", MID, count="nb", when="i > 0 && i < 4", turn=[90, 0, 0]), tube(0.007, round_ring("0.072", "z", 20), [each_bin, "hs - 0.157", "d / 2 + 0.001"], "metal", MID, count="nb", when="i > 0 && i < 4", bend=0),
      box(0.03, "h - hs - 0.03", 0.03, [f"-w / 2 + u * (floor(i / 2) + 0.5) + {sx} * u * 0.3", "hs", "-d / 2 + 0.04"], "metal", MID, count="nb * 2", hide="top bottom"), three_arrows("hs * 0.4", "d / 2 - 0.0012", moves="lid")]),
     # a sign over each bin
     box("u - 0.03", 0.2, 0.012, [each_bin, "h - 0.2", "-d / 2 + 0.0615"], HUES, ALL, count="nb", round=0.004), [word(name, "cap", [f"-w / 2 + u * {k + 0.5}", "h - 0.1 - cap / 2", "-d / 2 + 0.0685"], "signal_white", when=f"nb > {k}", lv=NEAR, r="0.075") for k, (name, _) in enumerate(SORTS)], box("u * 0.6", 0.04, 0.002, [each_bin, "h - 0.12", "-d / 2 + 0.0685"], "signal_white", [1, 1], count="nb", hide="back left right top bottom")],
    dict(nb="clamp(round(w / 0.5), 2, 6)", u="w / nb", np="max(1, ceil(w / 1.8))", bw="u - 0.075", dd="d - 0.12", hs="min(h - 0.28, 1.12)", yb="0.24", tb="hs - 0.17 - yb", cap="min(0.075, (u - 0.09) / 6.3)", sl="sqrt(0.0182 + (dd - 0.12) * (dd - 0.12))", fall="atan2(0.135, dd - 0.12)"),
    clear=dict(front=0.7), over=0.045, moving=[dict(id="lid", name=two("Tampas e portas", "Lids and doors"), kind="hinge", axis=["kind == 0 ? 1 : 0", "kind == 0 ? 0 : 1", 0], each="nb", at=["-w / 2 + u * (i + 0.5) - (kind == 0 ? 0 : u / 2 - 0.017)", "kind == 0 ? yb + tb + 0.012 : 0", "kind == 0 ? -d / 2 + 0.0935 : d / 2 - 0.002"], open="kind == 0 ? -50 : -100", seconds=0.7)], anchors=[anchor("throw", "hand", [each_bin, "hs - 0.08", "d / 2"], 180, count="nb")], facts=[fact("bins", "Cestos", "Bins", "nb"), fact("litres", "Capacidade", "Capacity", "round(nb * bw * dd * tb * 850)", "L")])


# ------------------------------------------------------------------ letter box
unit = "-w / 2 + u * ({} + 0.5)"
ux = unit.format("i")
ARCH = lambda t, y0: [[f"-u / 2 + 0.01 + {t}", y0, 0.012], [f"u / 2 - 0.01 - {t}", y0, 0.012], [f"u / 2 - 0.01 - {t}", f"h - {t}", f"u * 0.42 - {t}"], [f"-u / 2 + 0.01 + {t}", f"h - {t}", f"u * 0.42 - {t}"]]
FR = lambda up, lift=0: [ux, v("fy", f"({up}) * cos(fa)", f"({lift}) * sin(fa)"), v("fd / 2 + 0.0008", f"-({up}) * sin(fa)", f"({lift}) * cos(fa)")]  # on the sloping front, `up` it from the foot
NOTICE = lambda a, b: [[f"-fw * {0.5 * (1 - 0.38 * a) * 0.66:.4f}", f"fs_ * {a}", 0.014], [f"fw * {0.5 * (1 - 0.38 * a) * 0.66:.4f}", f"fs_ * {a}", 0.014], [f"fw * {0.5 * (1 - 0.38 * b) * 0.66:.4f}", f"fs_ * {b}", 0.014], [f"-fw * {0.5 * (1 - 0.38 * b) * 0.66:.4f}", f"fs_ * {b}", 0.014]]
post = recipe("postbox", "Letter box", M + "measured on photographs of the collection boxes of the Brazilian mail: yellow fibreglass, 46 x 40 cm at its foot, narrower at its rounded top, on a blue tube, slot under a lip, blue notice in front; column 40 to 50 cm in diameter and 1.30 to 1.50 m high, slot of 25 x 3 cm; NBR 9050: slot between 80 cm and 1.20 m above the floor", ["w", "h", "kind == 0 ? u : d"],
    [W(0.48, 0.38, 1.5), D(0.42, 0.3, 0.6, when="kind != 0"), H(1.4, 1.2, 1.6), choice("kind", "Modelo", "Model", "fibre", ("pillar", "Coluna redonda", "Round pillar"), ("box", "Caixa com pé", "Box on a post"), ("fibre", "Caixa de fibra no poste", "Fibreglass box on a post")), switch("word", "Letreiro", "Lettering", True), PAINT("safety_yellow", "Corpo", "Body"), PAINT("lacquer_blue", "Base e letras", "Base and letters", id="trim"), METAL("steel_brushed", "Fenda e fechadura", "Slot and lock")],
    [on("kind == 0", [lathe([[0, 0], ["r + 0.012", 0], ["r + 0.012", 0.09, 0.006], ["r", 0.115, 0.01], ["r", 0.13], [0, 0.13]], [ux, 0, 0], "trim", ALL, count="nu"), lathe([["r - 0.012", 0.13], ["r - 0.006", 0.13], ["r - 0.006", "yd"], ["r - 0.012", "yd"], ["r - 0.012", 0.13]], [ux, 0, 0], "body", ALL, count="nu", sweep=280, turn=[0, -50, 0]), lathe([["r - 0.003", 0.133], ["r + 0.002", 0.133], ["r + 0.002", "yd - 0.003"], ["r - 0.003", "yd - 0.003"], ["r - 0.003", 0.133]], [ux, 0, 0], "body", ALL, count="nu", sweep=84, turn=[0, 228, 0], moves="door"),
      lathe([[0, "yd"], ["r - 0.006", "yd"], ["r - 0.006", "h - 0.17"], ["r + 0.012", "h - 0.16", 0.008], ["r + 0.012", "h - 0.13", 0.008], *[[f"(r - 0.004) * {math.cos(math.radians(a)):.4f}", f"h - 0.12 + 0.12 * {math.sin(math.radians(a)):.4f}"] for a in range(0, 90, 15)], [0, "h"]], [ux, 0, 0], "body", ALL, count="nu"), tube(0.006, round_ring("r - 0.004", "y", 24), [ux, "yd - 0.0005", 0], "trim", MID, count="nu", bend=0)]),
     on("word && kind == 0", round_word("MAIL", "r * 0.24", "r - 0.004", "h - 0.44", "trim", (ux, 0, 0), count="nu")),
     # a box with a round top: a sleeve, its back, the fixed front over the door
     on("kind == 1", [prism("d - 0.03", ARCH("0", "yb"), [ux, 0, 0], "body", ALL, count="nu", holes=[ARCH("0.008", "yb + 0.008")], round=0.002), prism(0.006, ARCH("0.009", "yb + 0.009"), [ux, 0, "-d / 2 + 0.025"], "body", ALL, count="nu"), prism(0.01, [["-u / 2 + 0.019", "yd"], ["u / 2 - 0.019", "yd"], ["u / 2 - 0.019", "h - 0.009", "u * 0.42 - 0.009"], ["-u / 2 + 0.019", "h - 0.009", "u * 0.42 - 0.009"]], [ux, 0, "d / 2 - 0.022"], "body", ALL, count="nu"), box("u - 0.042", "yd - yb - 0.014", 0.012, [ux, "yb + 0.0105", "d / 2 - 0.02"], "body", ALL, count="nu", round=0.003, moves="door"),
      box(0.1, "yb", 0.1, [ux, 0, 0], "trim", ALL, count="nu", round=0.004), foot(unit.format("k"), 0, "0.24", "trim", many="nu"), box("u - 0.12", 0.02, "d - 0.1", [ux, "yb - 0.0195", 0], "trim", MID, count="nu", round=0.004)]),
     on("word && kind == 1", word("MAIL", "u * 0.12", [ux, "h - 0.425", "d / 2 - 0.0155"], "trim", lv=NEAR, count="nu", r="0.075")),
     # the mouth: a cast hood over a flap, the plate with the hours, the lock; letters wait behind the door
     on("kind < 2", [box("min(0.3, u * 0.66)", 0.09, "md", [ux, "ys", "zf + 0.015 - md / 2"], "body", MID, count="nu", round=0.008), box("min(0.3, u * 0.66) - 0.03", 0.05, 0.004, [ux, "ys + 0.016", "zf + 0.0155"], "metal", MID, count="nu", round=0.001), box("min(0.3, u * 0.66) - 0.05", 0.022, 0.0015, [ux, "ys + 0.02", "zf + 0.018"], "shadow_gap", NEAR, count="nu", hide="back"), profile([[0, 0], [0.05, -0.02], [0.054, -0.016], [0.004, 0.012], [0, 0.012]], "min(0.3, u * 0.66) + 0.01", [ux, "ys + 0.088", "zf + 0.01"], "body", MID, count="nu"),
     box("u * 0.36", 0.13, 0.003, [ux, "yd - 0.24", "zf + 0.002"], "signal_white", MID, count="kind == 1 ? nu : 0", round=0.001, moves="door"), lathe([["r + 0.001", "yd - 0.24"], ["r + 0.004", "yd - 0.24"], ["r + 0.004", "yd - 0.11"], ["r + 0.001", "yd - 0.11"], ["r + 0.001", "yd - 0.24"]], [ux, 0, 0], "signal_white", MID, count="kind == 0 ? nu : 0", sweep=44, turn=[0, 248, 0], moves="door"),
     box("i % 5 == 0 ? 0.1 : 0.07", 0.007, 0.002, [unit.format("floor(i / 5)"), "yd - 0.14 - 0.02 * (i % 5)", "zf + 0.0035"], ["trim", "lacquer_graphite"], NEAR, count="kind == 1 ? nu * 5 : 0", pick="min(i % 5, 1)", hide="back left right top bottom", moves="door"), lathe([["r + 0.0035", 0], ["r + 0.0048", 0], ["r + 0.0048", 0.007], ["r + 0.0035", 0.007], ["r + 0.0035", 0]], [unit.format("floor(i / 5)"), "yd - 0.14 - 0.02 * (i % 5)", 0], ["trim", "lacquer_graphite"], NEAR, count="kind == 0 ? nu * 5 : 0", pick="min(i % 5, 1)", sweep="i % 5 == 0 ? 30 : 22", turn=[0, "i % 5 == 0 ? 255 : 259", 0], moves="door"),
     cyl(0.013, 0.01, [f"{ux} + u * (kind == 0 ? 0.2 : 0.34)", "kind == 0 ? yd - 0.33 : yd - 0.05", "kind == 0 ? sqrt(r * r - u * u * 0.04) + 0.002 : zf + 0.001"], "metal", NEAR, count="nu", turn=[90, "kind == 0 ? 27 : 0", 0], round=0.002, moves="door"),
     bucket(ux, "yl", 0, "kind == 0 ? u * 0.6 : u - 0.12", "pd", "0.2", "0.03", "0.03", "galvanised", count="nu"), box("0.11 + 0.06 * rand(i * 5)", "0.075 + 0.03 * rand(i * 5 + 1)", 0.004, [f"{unit.format('floor(i / 7)')} + (rand(i * 5 + 2) - 0.5) * u * 0.1", "yl + 0.13 + 0.03 * rand(i * 5 + 3)", "pd * (0.32 - 0.1 * (i % 7))"], ["paper_white", "label_cream", "cardboard"], NEAR, count="nu * 7", pick="floor(rand(i * 5 + 4) * 2.99)", turn=["10 - 20 * rand(i + 60)", 0, "(rand(i + 80) - 0.5) * 24"])]),
     # the fibreglass box: a hollow trunk of a pyramid with every edge rounded, its lip below, the blue notice with the slot, the lock
     on("kind == 2", [box("fw", "fh", "fd", [ux, "fy", 0], "body", ALL, count="nu", taper=0.62, turn=[180, 0, 0], round=0.05), box("fw + 0.022", 0.022, "fd + 0.022", [ux, "fy - 0.008", 0], "body", ALL, count="nu", round=0.008), box("fw - 0.02", 0.02, "fd - 0.02", [ux, "fy - 0.026", 0], "body", MID, count="nu"),
      cyl(0.034, "fy - 0.02", [ux, 0, 0], "trim", ALL, count="nu"), foot(unit.format("k"), 0, "0.2", "trim", many="nu"), cyl(0.075, 0.014, [ux, "fy - 0.039", 0], "trim", MID, count="nu"),
      prism(0.003, NOTICE(0.07, 0.6), FR(0), "trim", ALL, count="nu", turn=["-fa", 0, 0]), prism(0.003, NOTICE(0.65, 0.86), FR(0), "trim", MID, count="nu", turn=["-fa", 0, 0]),
      # a lip over the slot, the word, the lines of the notice
      box("fw * 0.44", 0.034, 0.03, FR("fs_ * 0.52", 0.008), "body", MID, count="nu", turn=["-fa", 0, 0], round=0.008), box("fw * 0.4", 0.013, 0.004, FR("fs_ * 0.52 - 0.0135", 0.004), "shadow_gap", MID, count="nu", turn=["-fa", 0, 0]), on("word", word("MAIL", "fw * 0.13", FR("fs_ * 0.33", 0.002), "signal_white", lv=NEAR, count="nu", r="0.09", turn=["-fa", 0, 0])), box("fw * (i % 5 == 0 ? 0.24 : 0.4 + 0.1 * rand(i % 5 + 3))", 0.006, 0.004, [unit.format("floor(i / 5)"), "fy + (fs_ * 0.28 - 0.017 * (i % 5)) * cos(fa)", "fd / 2 + 0.001 - (fs_ * 0.28 - 0.017 * (i % 5)) * sin(fa)"], "signal_white", NEAR, count="nu * 5", turn=["-fa", 0, 0]), box("fw * (i % 3 == 0 ? 0.26 : 0.36)", 0.007, 0.004, [unit.format("floor(i / 3)"), "fy + (fs_ * 0.79 - 0.018 * (i % 3)) * cos(fa)", "fd / 2 + 0.001 - (fs_ * 0.79 - 0.018 * (i % 3)) * sin(fa)"], "signal_white", NEAR, count="nu * 3", turn=["-fa", 0, 0]),
      cyl(0.014, 0.02, [ux, "fy + 0.004", "fd / 2 + 0.012"], "metal", NEAR, count="nu", turn=[90, 0, 0], round=0.002),
      # behind: the door by which the letters are taken out
      box("fw * 0.62", "fh * 0.6", 0.008, [ux, "fy + fh * 0.4 - fh * 0.3", "-fd / 2 + fh * 0.4 * tan(fa) - 0.002"], "body", MID, count="nu", turn=["fa", 0, 0], round=0.003, moves="door"), box("fw * 0.56", "fh * 0.55", 0.004, [ux, "fy + fh * 0.4 - fh * 0.275", "-fd / 2 + fh * 0.4 * tan(fa) + 0.0005"], "shadow_gap", NEAR, count="nu", turn=["fa", 0, 0]), cyl(0.011, 0.012, [f"{ux} + fw * 0.24", "fy + fh * 0.4", "-fd / 2 + fh * 0.4 * tan(fa) - 0.007"], "metal", NEAR, count="nu", turn=[90, 0, 0], moves="door")])],
    dict(nu="max(1, round(w / 0.5))", u="w / nu", r="u / 2 - 0.016", yd="h - 0.52", ys="h - 0.34", yb="h - 0.8", yl="kind == 0 ? 0.131 : yb + 0.02", md="kind == 0 ? 0.12 : 0.05", pd="kind == 0 ? u * 0.6 : d - 0.1", zf="kind == 0 ? r - 0.004 : d / 2 - 0.014", fw="u - 0.034", fd="d - 0.034", fh="0.5", fy="h - fh", fa="atan2(fd * 0.19, fh)", fs_="fh / cos(fa)"),
    clear=dict(front=0.7), over=0.055, moving=[dict(id="door", name=two("Porta de coleta", "Collection door"), kind="hinge", axis=["kind == 2 ? 1 : 0", "kind == 2 ? 0 : 1", 0], each="nu", at=["kind == 0 ? -w / 2 + u * (i + 0.5) - r * 0.7 : kind == 2 ? 0 : -w / 2 + u * i + 0.021", "kind == 2 ? fy + fh * 0.7 : 0", "kind == 0 ? r * 0.7 : kind == 2 ? -fd / 2 + fh * 0.7 * tan(fa) : d / 2 - 0.014"], open="kind == 2 ? 80 : -110", seconds=0.9)], anchors=[anchor("slot", "hand", [ux, "kind == 2 ? fy + fs_ * 0.52 : ys + 0.04", "zf + 0.03"], 180, count="nu")], facts=[fact("slots", "Fendas", "Slots", "nu")])


# ------------------------------------------------------------------ telephone hood
# Measured on photographs of the Brazilian "orelhao" from the side: the shell is an egg cut aslant (some 50 degrees), 1.12 m along the cut and 0.69 m deep,
# a quarter narrower across than along; its peak stands over the caller, its tip hangs low before the post, and the telephone is INSIDE, on its back wall.
CUT, LONG, DEEP, OVAL = 52, 0.56, 0.69, 0.75
EGG = [(1.000, 0.000), (0.998, 0.099), (0.987, 0.218), (0.957, 0.360), (0.905, 0.503), (0.822, 0.643), (0.705, 0.772), (0.547, 0.882), (0.360, 0.957), (0.180, 0.992), (0, 1)]
HOOD_IN = 0.014
_seen = lambda r, y: (y * math.cos(math.radians(CUT)) + r * math.sin(math.radians(CUT)), r * math.cos(math.radians(CUT)) - y * math.sin(math.radians(CUT)))  # height and reach of a point of the outline
_side = [_seen(w * r * LONG, y * DEEP) for r, y in EGG for w in (1, -1)]
TOP_, TIP_, FRONT_, BACK_ = max(q[0] for q in _side) + 0.004, min(q[0] for q in _side), max(q[1] for q in _side), min(q[1] for q in _side)


def _wall(y, x=0):
    """How far back the inside of the shell is at this height over the middle of its mouth, x to the side of it."""
    ring = [(math.sqrt((r * LONG - HOOD_IN) ** 2 - (x / OVAL) ** 2), k * DEEP) for r, k in EGG if r * LONG - HOOD_IN >= x / OVAL]
    line = [_seen(-r, k) for r, k in ring] + [_seen(r, k) for r, k in ring[::-1]]
    return min(a[1] + (b[1] - a[1]) * (y - a[0]) / (b[0] - a[0]) for a, b in zip(line, line[1:]) if min(a[0], b[0]) <= y <= max(a[0], b[0]) and a[0] != b[0]) + HOOD_IN


CALL = 0.6  # the middle of the telephone hangs so far under the top of the shell
hood_line = [[f"{r * LONG:.4f} * q", f"{y * DEEP:.4f} * q"] for r, y in EGG] + [[f"max(0, {r * LONG:.4f} * q - {HOOD_IN})", f"{y * DEEP:.4f} * q - {HOOD_IN if y > 0.6 else 0.0}"] for r, y in EGG[::-1]] + [[f"{LONG} * q", 0]]
hx = "-w / 2 + pitch * (i + 0.5)"
kx = hx.replace("(i ", "(k ")
phone = recipe("phone", "Telephone hood", "Measured on photographs of the Brazilian telephone hood (Chu Ming Silveira, 1971): fibreglass egg 84 cm wide, 1.12 m along its slanting mouth, top at about 2.10 m, telephone on its back wall, post behind it", ["w", "h", "deep_"],
    [W(0.86, 0.72, 4), H(2.1, 1.75, 2.3), choice("stand", "Poste", "Post", "one", ("one", "Um para cada cúpula", "One for each hood"), ("shared", "Um para cada duas", "One for every two"), when="w >= 1.5 && round(w) % 2 == 0"), PAINT("plastic_orange", "Cúpula", "Hood"), METAL("lacquer_blue", "Poste", "Post"), PAINT("graphite", "Aparelho", "Telephone", id="set")],
    [lathe(hood_line, [hx, "yc", "zc"], "body", ALL, count="nh", turn=[-CUT, 0, 0], oval=OVAL),
     tube(0.013, [[f"{(LONG - 0.007) * OVAL:.4f} * q * {a:.4f}", f"{(LONG - 0.007) * math.sin(math.radians(CUT)):.4f} * q * {b:.4f}", f"{(LONG - 0.007) * math.cos(math.radians(CUT)):.4f} * q * {b:.4f}"] for a, b in (lambda c: c + c[:1])(cuts(28))], [hx, "yc", "zc"], "body", MID, count="nh"),
     # the post behind it, and the steel box that carries the shell
     cyl(0.05, "yp + 0.2", ["share ? (i * 2 + 1) * pitch - w / 2 : " + hx, 0, "zp"], "metal", ALL, count="posts"), cyl(0.053, 0.022, ["share ? (i * 2 + 1) * pitch - w / 2 : " + hx, "yp + 0.2", "zp"], "metal", NEAR, count="posts", round=0.009), foot("share ? (k * 2 + 1) * pitch - w / 2 : " + kx, "zp", 0.24, many="posts"),
     box(0.17, 0.34, "zs - zp + 0.05", [hx, "yp - 0.17", "(zs + 0.05 + zp) / 2"], "metal", MID, count="nh", round=0.006), box("pitch + 0.17", 0.09, 0.07, ["(i * 2 + 1) * pitch - w / 2", "yp - 0.045", "zp"], "metal", ALL, count="share ? posts : 0", round=0.004),
     # the telephone on the back wall: its plate, a case, the screen, twelve keys, a slot for cards, and the receiver on its hook with an armoured cord
     box(0.2, 0.34, "zt - zs - 0.02", [hx, "yp - 0.17", "(zt + zs + 0.02) / 2"], "steel_brushed", MID, count="nh"), box(0.27, 0.4, 0.13, [hx, "yp - 0.2", "zt + 0.065"], "set", ALL, count="nh", round=0.014), box(0.12, 0.05, 0.003, [f"{hx} + 0.045", "yp + 0.115", "zt + 0.1305"], "steel_brushed", MID, count="nh", round=0.001), box(0.085, 0.028, 0.003, [f"{hx} + 0.045", "yp + 0.126", "zt + 0.1325"], "screen_green", MID, count="nh"),
     box(0.12, 0.15, 0.003, [f"{hx} + 0.045", "yp - 0.05", "zt + 0.1298"], "plastic_black", MID, count="nh", round=0.001), box(0.026, 0.022, 0.006, ["-w / 2 + pitch * (floor(i / 12) + 0.5) + 0.045 + (i % 3 - 1) * 0.036", "yp - 0.042 + 0.035 * floor((i % 12) / 3)", "zt + 0.1335"], "steel_brushed", NEAR, count="nh * 12", round=0.0015, hide="back"), box(0.12, 0.085, 0.004, [f"{hx} + 0.045", "yp - 0.155", "zt + 0.1305"], "plastic_black", NEAR, count="nh", round=0.002), box(0.075, 0.003, 0.0014, [f"{hx} + 0.045", "yp - 0.1", "zt + 0.133"], "shadow_gap", NEAR, count="nh", hide="back"),
     tube(0.014, [[0, -0.095, 0], [0, -0.06, 0.018], [0, 0.06, 0.018], [0, 0.095, 0]], [f"{hx} - 0.082", "yp + 0.04", "zt + 0.16"], "enamel_blue", MID, count="nh", bend=0.03, moves="receiver"), cyl(0.027, 0.024, [f"-w / 2 + pitch * (floor(i / 2) + 0.5) - 0.082", f"yp + 0.04 - 0.012 + {sx} * 0.095", "zt + 0.15"], "enamel_blue", MID, count="nh * 2", turn=[90, 0, 0], round=0.005, moves="receiver"), box(0.03, 0.03, 0.022, [f"{hx} - 0.082", "yp + 0.025", "zt + 0.138"], "steel_brushed", NEAR, count="nh", round=0.003),
     tube(0.0055, [[-0.082, -0.075, 0.15], [-0.088, -0.2, 0.16], [-0.1, -0.29, 0.13], [-0.14, -0.27, 0.09], [-0.13, -0.14, 0.06]], [hx, "yp", "zt"], "steel_brushed", NEAR, count="nh", bend=0.06)],
    dict(nh="max(1, round(w / 1))", pitch="w / nh", q="min(1, pitch / 0.86)", share="nh > 1 && stand == 1 && nh % 2 == 0", posts="share ? nh / 2 : nh", yc=f"h - {TOP_:.4f} * q", yp=f"h - {CALL} * q",
         deep_=f"{FRONT_ - BACK_:.4f} * q + 0.24", zc=f"deep_ / 2 - {FRONT_:.4f} * q", zs=f"zc + ({_wall(TOP_ - CALL):.4f}) * q", zt=f"zc + ({max(_wall(TOP_ - CALL + y, x) for y in (-0.2, -0.1, 0, 0.1, 0.2) for x in (0, 0.135)):.4f}) * q + 0.012", zp="0 - deep_ / 2 + 0.12"),
    clear=dict(front=0.8), fixed="z", loose=True, over=0.03, moving=[dict(id="receiver", name=two("Fone", "Receiver"), kind="slide", axis=[-0.2, 0.2, 0.9], each="nh", open=0.24, seconds=0.6, say=dict(pt=["Atender", "Desligar"], en=["Pick up", "Hang up"]))],
    anchors=[anchor("call", "stand", [hx, 0, "zt + 0.55"], 180, count="nh"), anchor("keys", "hand", [hx, "yp", "zt + 0.14"], 180, count="nh")], facts=[fact("phones", "Aparelhos", "Telephones", "nh")])

# ------------------------------------------------------------------ hydrant
barrel = lambda points, at, m, lv=ALL, **k: lathe([[0, points[0][1]], *points, [0, points[-1][1]]], at, m, lv, **k)
hydrant = recipe("hydrant", "Fire hydrant", "ABNT NBR 5667-1 (pillar street hydrants of ductile cast iron, DN 100: two outlets of 60 mm and one of 100 mm); proportions measured on photographs of the hydrants of Brazilian cities: a straight column of 22 cm on a broad foot, a low domed cap that overhangs it, flat round caps; 65 to 90 cm above the floor, with no obstacle within 50 cm", ["pad ? w + 0.44 : w", "h", "pad ? w + 0.44 : d"],
    [length("w", "Largura entre as bocas", "Width across the outlets", 0.42, 0.36, 0.6, "x", at=["w / 2", "yn", 0]), D(0.4, 0.34, 0.5, "Avanço da boca da frente", "Reach of the front outlet", when="!pad && front"), H(0.78, 0.62, 1.1), switch("front", "Boca grande na frente", "Large front outlet", True), switch("chains", "Correntes nas tampas", "Chains on the caps", False), switch("pad", "Base de concreto pintada", "Painted concrete pad", False), PAINT("safety_red", "Corpo", "Body"), PAINT("safety_red", "Tampas", "Caps", id="caps"), STONE("concrete_fair", "Base", "Pad", "pad")],
    [box("w + 0.44", 0.05, "w + 0.44", [0, 0, 0], "stone", ALL, when="pad", round=0.012), box("i < 2 ? w + 0.32 : 0.05", 0.0012, "i < 2 ? 0.05 : w + 0.22", [f"i < 2 ? 0 : {sx} * (w + 0.27) / 2", 0.0502, f"i < 2 ? {sx} * (w + 0.27) / 2 : 0"], "road_paint", MID, count="pad ? 4 : 0", hide="bottom left right front back"),
     # one casting: the broad foot with its rolled edge, the straight column, a bead under the cap
     barrel([[0.166, "yf"], [0.166, "yf + 0.05", 0.012], [0.15, "yf + 0.062", 0.008], [0.146, "yf + 0.088", 0.014], [0.12, "yf + 0.104", 0.01], [0.114, "yf + 0.16"], [0.111, "yt - 0.03"], [0.121, "yt - 0.022", 0.005], [0.121, "yt", 0.004]], [0, 0, "zb_"], "body", MID, grain="y"), cyl(0.113, "yt - yf", [0, "yf", "zb_"], "body", FAR), cyl(0.155, 0.09, [0, "yf", "zb_"], "body", FAR), cyl(0.147, 0.055, [0, "yt", "zb_"], "caps", FAR, top=0.11),
     barrel([[0.132, "yt + 0.001"], [0.147, "yt + 0.01", 0.006], [0.147, "yt + 0.036", 0.009], [0.134, "yt + 0.047", 0.006], [0.105, "yt + 0.064"], [0.062, "yt + 0.079"], [0.03, "yt + 0.084"], [0.03, "yt + 0.092", 0.004]], [0, 0, "zb_"], "caps", MID, grain="y"), cyl(0.008, 0.008, ["0.128 * sin(i * 60 + 30)", "yt + 0.046", "zb_ + 0.128 * cos(i * 60 + 30)"], "caps", NEAR, count=6, hide="bottom", round=0.002),
     # two side outlets: a collar cast on the column, the threaded neck, a flat cap with its lugs and hinge ear
     *[on(c, [barrel([[f"{r} + 0.018", 0.06], [f"{r} + 0.018", f"{l} - 0.066"], [f"{r} + 0.01", f"{l} - 0.056", 0.004], [f"{r} - 0.004", f"{l} - 0.054"], [f"{r} - 0.004", f"{l} - 0.04"]], [0, y_, "zb_"], "body", MID, count=n, turn=t), barrel([[f"{r} + 0.004", 0], [f"{r} + 0.012", 0.005, 0.003], [f"{r} + 0.012", 0.031, 0.004], [f"{r} - 0.002", 0.0365], [f"{r} - 0.006", 0.034], [f"{r} * 0.45", 0.036], [f"{r} * 0.4", 0.041]], at_, "caps", MID, count=n, turn=t)]) for c, r, l, y_, n, t, at_ in (("1", "0.054", "nl", "yn", 2, [0, 0, f"{sg} * -90"], [f"{sg} * (nl - 0.0412)", "yn", "zb_"]), ("front", "0.076", "fl", "yn - 0.055", None, [90, 0, 0], [0, "yn - 0.055", "zb_ + fl - 0.0412"]))],
     box(0.024, 0.016, 0.014, ["(i < 6 ? -1 : 1) * (nl - 0.024)", "yn - 0.008 + 0.068 * sin(i * 60)", "zb_ + 0.068 * cos(i * 60)"], "caps", NEAR, count=12, turn=["90 - i * 60", 0, 0], round=0.003), box(0.018, 0.016, 0.024, ["0.09 * sin(i * 60)", "yn - 0.063 + 0.09 * cos(i * 60)", "zb_ + fl - 0.024"], "caps", NEAR, count="front ? 6 : 0", turn=[0, 0, "-i * 60"], round=0.003), box(0.03, 0.024, 0.024, [f"{sg} * (nl - 0.0605)", "yn + 0.058", "zb_"], "body", NEAR, count=2, round=0.004),
     cyl(0.064, "2 * nl", [0, "yn - nl", "zb_"], "caps", FAR, turn=[0, 0, 90]), cyl(0.086, "fl", [0, "yn - 0.055 - fl / 2", "zb_ + fl / 2"], "caps", FAR, when="front", turn=[90, 0, 0]),
     tube(0.004, [[f"{sg} * (nl - 0.03)", "yn - 0.064", "zb_ + 0.01"], [f"{sg} * (nl - 0.045)", "yn - 0.13", "zb_ + 0.03"], [f"{sg} * (nl * 0.45 + 0.05)", "yn - 0.17", "zb_ + 0.055"], [f"{sg} * 0.085", "yn - 0.12", "zb_ + 0.076"]], [0, 0, 0], "galvanised", NEAR, count="chains ? 2 : 0", bend=0.05)],
    dict(yf="pad ? 0.05 : 0", yt="h - 0.092", yn="yf + (yt - yf) * 0.7", zb_="pad ? 0 : front ? -d / 2 + 0.167 : 0", nl="w / 2", fl="pad ? w / 2 + 0.02 : d - 0.167"),
    clear=dict(front=0.5), loose=True, anchors=[anchor("hose", "water", [0, "yn", "zb_ + fl"], 0), anchor("open", "stand", [0, 0, "zb_ + 0.75"], 180)], facts=[fact("outlets", "Bocas", "Outlets", "front ? 3 : 2")])

# ------------------------------------------------------------------ kerb inlet
mx = "-w / 2 + m_ * (i + 0.5)"
grate = lambda k: dict(k=k, xl="-w / 2 + (k == 0 ? 0.09 : m_ * k + 0.08)", xr="k == nm - 1 ? w / 2 - 0.09 : -w / 2 + m_ * (k + 1) - 0.08", gx="(xl + xr) / 2", gl="xr - xl - 0.004")
drain = recipe("storm_drain", "Kerb inlet", "ABNT NBR 10160 (covers and gratings of ductile cast iron, class C250 in the gutter); NBR 9050: gaps of the grating of up to 15 mm on the pedestrian route; " + M + "kerb of 15 cm, opening of 80 cm by 10 cm, chamber 60 cm to 1.20 m deep", ["w", "h", "d"],
    [W(1.2, 0.8, 5, "Comprimento", "Length"), D(1.15, 0.95, 1.6), H(0.15, 0.12, 0.25, "Altura da guia", "Kerb height"), length("deep", "Fundo da caixa", "Depth of the pit", 0.8, 0.4, 1.5, step=0.05), choice("kind", "Entrada da água", "Inlet", "both", ("both", "Guia e grelha", "Kerb and grate"), ("kerb", "Só pela guia", "Kerb only"), ("grate", "Só pela grelha", "Grate only")), STONE("concrete_fair", "Concreto", "Concrete"), METAL("iron_black", "Grelha", "Grate", "kind != 1")],
    [# gutter: a slab with a hole for each grate
     box("w", 0.105, "i == 0 ? 0.08 : 0.05", [0, -0.1, "i == 0 ? d / 2 - 0.04 : zk + 0.025"], "stone", ALL, count="kind == 1 ? 0 : 2", joined=True, round=0.004), box("i == 0 || i == nm ? 0.09 : 0.16", 0.105, "gd - 0.13", ["-w / 2 + (i == 0 ? 0.045 : i == nm ? w - 0.045 : m_ * i)", -0.1, "zk + 0.05 + (gd - 0.13) / 2"], "stone", ALL, count="kind == 1 ? 0 : nm + 1", joined=True), box("w", 0.105, "gd", [0, -0.1, "zk + gd / 2"], "stone", ALL, when="kind == 1", joined=True, round=0.004),
     # the grate: a frame, bars across the way of the wheels, two ties below
     on("kind != 1", [box("gl - 0.02", 0.01, "gw_ - 0.02", ["gx", -0.012, "zg"], "metal", FAR, let=grate("i"), count="nm", hide="bottom left right front back"), box("i % 4 < 2 ? gl : 0.022", 0.04, "i % 4 < 2 ? 0.022 : gw_ - 0.044", ["gx + (i % 4 < 2 ? 0 : (i % 4 == 2 ? -1 : 1) * (gl / 2 - 0.011))", -0.036, "zg + (i % 4 < 2 ? (i % 4 == 0 ? -1 : 1) * (gw_ / 2 - 0.011) : 0)"], "metal", ALL, let=grate("floor(i / 4)"), count="nm * 4", round=0.003), box("0.55 * (gl - 0.044) / nq", 0.034, "gw_ - 0.044", ["gx - gl / 2 + 0.022 + (gl - 0.044) * (i % nq + 0.5) / nq", -0.031, "zg"], "metal", MID, let=grate("floor(i / nq)"), count="nm * nq", hide="front back bottom", round="nm * nq > 60 ? 0 : 0.003"), box("gl - 0.044", 0.02, 0.022, ["gx", -0.0345, f"zg + {sx} * gw_ * 0.17"], "metal", NEAR, let=grate("floor(i / 2)"), count="nm * 2", hide="left right")]),
     # the kerb: a lintel over each mouth, on piers; a plain kerb when the water only falls through the grate
     box("m_ - 0.006", "kind == 2 ? h + 0.1 : 0.075", 0.16, [mx, "kind == 2 ? -0.1 : h - 0.075", "zk - 0.08"], "stone", ALL, count="nm", round=0.014, joined=True), box("i == 0 || i == nm ? 0.13 : 0.22", "h + 0.024", 0.15, ["-w / 2 + (i == 0 ? 0.065 : i == nm ? w - 0.065 : m_ * i)", -0.1, "zk - 0.085"], "stone", ALL, count="kind == 2 ? 0 : nm + 1", joined=True), box("w", 0.05, 0.15, [0, -0.1, "zk - 0.085"], "stone", MID, when="kind != 2", joined=True), box("m_ - 0.2", 0.012, 0.012, [mx, 0.03, "zk - 0.03"], "metal", MID, count="kind == 0 ? nm : 0"),
     # the pavement behind: a frame, and a slab over the pit for each mouth, lifted by two irons
     box("i < 2 ? w : 0.07", "h + 0.1", "i < 2 ? 0.07 : lz", ["i < 2 ? 0 : (i == 2 ? -1 : 1) * (w / 2 - 0.035)", -0.1, "i == 0 ? -d / 2 + 0.035 : i == 1 ? zk - 0.197 : zl"], "stone", ALL, count=4, when="i != 1 || kind == 2", joined=True), box("(w - 0.15) / nm - 0.008", 0.075, "lz - 0.01", ["lx", "h - 0.077", "zl"], "stone", ALL, let=dict(lx="-w / 2 + 0.075 + (w - 0.15) / nm * (i + 0.5)"), count="nm", round=0.006, moves="lid"), box("w - 0.14", 0.03, 0.03, [0, "h - 0.11", f"zl + {sg} * (lz / 2 - 0.016)"], "stone", NEAR, count=2, hide="left right"),
     cyl(0.022, 0.003, [f"-w / 2 + 0.075 + (w - 0.15) / nm * (floor(i / 2) + 0.5) + {sx} * (w - 0.15) / nm * 0.3", "h - 0.0045", "zl"], "shadow_gap", MID, count="nm * 2", hide="bottom", moves="lid"), tube(0.006, [[-0.016, 0, 0], [-0.016, 0.004, 0], [0.016, 0.004, 0], [0.016, 0, 0]], [f"-w / 2 + 0.075 + (w - 0.15) / nm * (floor(i / 2) + 0.5) + {sx} * (w - 0.15) / nm * 0.3", "h - 0.003", "zl"], "galvanised", NEAR, count="nm * 2", moves="lid"),
     # the pit
     box("i < 2 ? w - 0.02 : 0.1", "deep - 0.1", "i < 2 ? 0.1 : d - 0.22", ["i < 2 ? 0 : (i == 2 ? -1 : 1) * (w / 2 - 0.06)", "-deep", "i < 2 ? (i == 0 ? -1 : 1) * (d / 2 - 0.06) : 0"], "concrete_dark", ALL, count=4, joined=True), box("w - 0.02", 0.08, "d - 0.02", [0, "-deep - 0.08", 0], "concrete_dark", MID, joined=True), box("w - 0.22", 0.004, "d - 0.22", [0, "-deep + 0.03", 0], "water", MID, hide="bottom left right front back"), lathe([[0.15, 0], [0.18, 0], [0.18, 0.03], [0.15, 0.03], [0.15, 0]], [0, "-deep + 0.2", "-d / 2 + 0.1105"], "stone", MID, turn=[90, 0, 0]), cyl(0.15, 0.004, [0, "-deep + 0.198", "-d / 2 + 0.114"], "shadow_gap", MID, turn=[90, 0, 0], hide="bottom")],
    dict(nm="max(1, round(w / 1.1))", m_="w / nm", gd="0.52", zk="d / 2 - gd", gw_="gd - 0.13", zg="zk + 0.05 + gw_ / 2", nq="max(6, round((m_ - 0.21) / 0.034))", lz="d - gd - 0.162 - 0.07 - (kind == 2 ? 0.07 : 0)", zl="-d / 2 + 0.07 + lz / 2"),
    cut=dict(w="w - 0.02", d="d - 0.02"), below="deep + 0.09", moving=[dict(id="lid", name=two("Laje", "Slab"), kind="hinge", axis=[1, 0, 0], each="nm", at=[0, "h", "-d / 2 + 0.073"], open=-78, seconds=1.2)], anchors=[anchor("inlet", "water", [mx, 0.02, "zk + 0.1"], 0, count="nm")], facts=[fact("inlets", "Entradas", "Inlets", "nm"), fact("litres", "Volume da caixa", "Volume of the pit", "round((w - 0.22) * (d - 0.22) * deep * 1000)", "L")])

# ------------------------------------------------------------------ manhole
circle = lambda r, n=32: [[f"({r}) * {a:.4f}", f"({r}) * {b:.4f}"] for a, b in cuts(n)]
SERVICE = [("none", None), ("water", "WATER"), ("sewer", "SEWER"), ("storm", "STORM"), ("power", "POWER")]
manhole = recipe("manhole", "Manhole cover", "ABNT NBR 10160 (covers and gratings of ductile cast iron: class B125 on the pavement, D400 on the road); usual opening of 60 cm for one person; " + M + "cover of 60 cm, 4 cm thick, hinged to a slotted frame, short raised bars set crosswise, steps every 30 cm", ["w + 0.36", 0.0155, "w + 0.36"],
    [length("w", "Diâmetro da tampa", "Lid diameter", 0.6, 0.4, 0.9, "r", at=["w / 2", 0.012, 0]), choice("pattern", "Desenho", "Pattern", "bars", ("squares", "Quadrados", "Squares"), ("rings", "Anéis e raios", "Rings and rays"), ("diamonds", "Losangos", "Diamonds"), ("bars", "Barrinhas cruzadas", "Crossed bars")), choice("text", "Palavra", "Word", "sewer", *[(a, b.capitalize() if b else "Sem", b.capitalize() if b else "None") for a, b in SERVICE]), switch("collar", "Colarinho de concreto", "Concrete collar", True), length("deep", "Fundo do poço", "Depth of the shaft", 1.2, 0.5, 2.4, step=0.05), METAL("iron_black", "Tampa e aro", "Lid and frame"), STONE("concrete_fair", "Colarinho", "Collar", "collar")],
    # what fills the square cut in the ground: a concrete collar, or asphalt laid up to the iron
    [*[upright([[f"{x} * (w / 2 + 0.18)", f"{y} * (w / 2 + 0.18)", 0.02] for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 0.126, [0, -0.12, 0], m, ALL, when=on_, holes=[circle("w / 2 + 0.074")], round=0.003) for m, on_ in (("stone", "collar"), ("asphalt", "!collar"))],
     lathe([["w / 2 - 0.02", -0.11], ["w / 2 + 0.02", -0.11], ["w / 2 + 0.02", 0.008, 0.003], ["w / 2 + 0.003", 0.008, 0.002], ["w / 2 + 0.003", -0.04], ["w / 2 - 0.02", -0.04], ["w / 2 - 0.02", -0.11]], [0, 0, 0], "metal", ALL),
     # the slotted flange: an outer ring, ribs to the inner one, mortar in the slots
     lathe([["w / 2 + 0.058", -0.06], ["w / 2 + 0.078", -0.06], ["w / 2 + 0.078", 0.008, 0.003], ["w / 2 + 0.058", 0.008, 0.003], ["w / 2 + 0.058", -0.06]], [0, 0, 0], "metal", MID), lathe([["w / 2 + 0.078", 0.006], ["w / 2 + 0.018", 0.006]], [0, 0, 0], "metal", FAR), lathe([["w / 2 + 0.018", -0.05], ["w / 2 + 0.06", -0.05], ["w / 2 + 0.06", -0.006], ["w / 2 + 0.018", -0.006], ["w / 2 + 0.018", -0.05]], [0, 0, 0], "concrete_dark", MID), box(0.026, 0.05, 0.044, ["(w / 2 + 0.039) * sin(i * 30 + 15)", -0.0425, "(w / 2 + 0.039) * cos(i * 30 + 15)"], "metal", MID, count=12, turn=[0, "i * 30 + 15", 0], hide="bottom front back"),
     # the hinge: two ears on the frame, the tongue of the lid between them, one pin
     box(0.13, 0.05, 0.05, [0, -0.0445, "-w / 2 - 0.041"], "metal", MID), box(0.022, 0.03, 0.05, [f"{sg} * 0.05", -0.0145, "-w / 2 - 0.045"], "metal", MID, count=2, round=0.005), bar(0.0055, [[-0.063, 0, 0], [0.063, 0, 0]], [0, 0.0095, "-w / 2 - 0.045"], "steel_brushed", NEAR), box(0.07, 0.012, 0.075, [0, 0.0035, "-w / 2 - 0.0175"], "metal", MID, round=0.004, moves="lid"),
     # the lid: a plate with a rim, ribs below, and a raised pattern that keeps clear of the word
     lathe([[0, -0.036], ["w / 2 - 0.002", -0.036], ["w / 2 - 0.002", 0.0075, 0.002], ["w / 2 - 0.022", 0.0075], ["w / 2 - 0.024", 0.004], [0, 0.004]], [0, 0, 0], "metal", ALL, moves="lid"), box("w * 0.8", 0.03, 0.014, [0, -0.0655, 0], "metal", NEAR, count=3, turn=[0, "60 * i", 0], hide="top", moves="lid"),
     box("pattern == 3 ? 0.036 : pattern == 2 ? 0.026 : 0.03", 0.005, "pattern == 3 ? 0.01 : pattern == 2 ? 0.026 : 0.03", ["px", 0.0035, "pz"], "metal", MID, let=dict(px="(i % side_ - (side_ - 1) / 2) * step_ + (pattern == 2 && floor(i / side_) % 2 == 1 ? step_ / 2 : 0)", pz="(floor(i / side_) - (side_ - 1) / 2) * step_"), count="pattern == 1 ? 0 : side_ * side_", when="px * px + pz * pz < pow(w / 2 - 0.046, 2) && (text == 0 || abs(pz) > band || abs(px) > w * 0.42)", turn=[0, "pattern == 3 ? 90 * ((i % side_ + floor(i / side_)) % 2) : pattern == 2 ? 45 : 0", 0], hide="bottom", moves="lid"),
     lathe([["rr - 0.006", 0], ["rr + 0.006", 0], ["rr + 0.005", 0.005], ["rr - 0.005", 0.005], ["rr - 0.006", 0]], [0, 0.0035, 0], "metal", MID, let=dict(rr="w / 2 - 0.05 - (w / 2 - 0.07 - max(band, 0.04) * 1.25) * i / max(1, rings - 1)"), count="pattern == 1 ? rings : 0", moves="lid"), box(0.012, 0.005, "w / 2 - 0.066 - max(band, 0.04) * 1.25", ["sin(i * 360 / rays) * mid_", 0.0035, "cos(i * 360 / rays) * mid_"], "metal", MID, let=dict(mid_="(w / 2 - 0.05 + 0.02 + max(band, 0.04) * 1.25) / 2"), count="pattern == 1 ? rays : 0", turn=[0, "i * 360 / rays", 0], hide="bottom", moves="lid"),
     cyl(0.017, 0.003, [f"{sg} * (w / 2 - 0.045)", 0.0045, 0], "shadow_gap", MID, count=2, hide="bottom", moves="lid"), [word(b, f"min(0.075, w * 0.74 / {wide_of(b):.3f})", [0, 0.006, f"min(0.075, w * 0.74 / {wide_of(b):.3f}) / 2"], "metal", when=f"text == {k}", lv=NEAR, turn=[-90, 0, 0], r="0.075", moves="lid") for k, (a, b) in enumerate(SERVICE) if b],
     # the shaft: rings of concrete, iron steps, water at the bottom
     lathe([["w / 2 + 0.005", "-deep"], ["w / 2 + 0.12", "-deep"], ["w / 2 + 0.12", -0.115], ["w / 2 + 0.005", -0.115], ["w / 2 + 0.005", "-deep"]], [0, 0, 0], "concrete_dark", ALL, grain="y"), cyl("w / 2 + 0.1", 0.05, [0, "-deep - 0.05", 0], "concrete_dark", ALL), cyl("w / 2 - 0.002", 0.004, [0, "-deep + 0.04", 0], "water", MID, hide="bottom"), tube(0.009, [[-0.14, 0, -0.03], [-0.14, 0, 0.09], [0.14, 0, 0.09], [0.14, 0, -0.03]], [0, "-0.28 - 0.3 * i", "-w / 2 + 0.012"], "galvanised", MID, count="floor((deep - 0.25) / 0.3)", bend=0.03)],
    dict(step_="0.045", side_="floor((w - 0.06) / step_) + 1 - (floor((w - 0.06) / step_) % 2)", band="text == 0 ? 0 : 0.062", rings="max(2, round(w / 0.13))", rays="max(8, round(w * 30))"),
    cut=dict(w="w + 0.32", d="w + 0.32"), below="deep + 0.06", fixed="y", over=0.004, moving=[dict(id="lid", name=two("Tampa", "Lid"), kind="hinge", axis=[1, 0, 0], each=1, at=[0, 0.0095, "-w / 2 - 0.045"], open=-105, seconds=1.2)], anchors=[anchor("way", "walk", [0, 0.01, "w / 2 + 0.3"], 180)], facts=[fact("steps", "Degraus", "Steps", "floor((deep - 0.25) / 0.3)")])

# ------------------------------------------------------------------ tree pit
half = "(i % 2 == 0 ? -1 : 1)"
half_bar = dict(row="floor(i / 2)", zr_="-id / 2 + id * (row + 0.5) / nb", from_="abs(zr_) < hole ? sqrt(max(0, hole * hole - zr_ * zr_)) : 0.004", long="iw / 2 - from_")
low_bed = dict(gx_="b % nx", gz_="floor(b / nx)", px="-iw / 2 + iw * (gx_ + 0.5) / nx", pz="-id / 2 + id * (gz_ + 0.5) / nz", bw="iw / nx", bd="id / nz")
tree_pit = recipe("tree_pit", "Tree pit", "NBR 9050: gaps of the grating of up to 15 mm, clear strip of 1.20 m beside it; " + M + "planting bed of 1.20 x 1.20 m or more, opening of 35 to 60 cm for the trunk, edge of up to 15 cm", ["w", "hb", "d"],
    [W(1.3, 0.7, 3.6), D(1.3, 0.7, 3.6, "Comprimento", "Length"), choice("kind", "Cobertura", "Cover", "grate", ("grate", "Grelha de ferro", "Iron grate"), ("plants", "Forração e flores", "Ground cover and flowers"), ("mulch", "Casca de árvore", "Bark chips")), H(0.14, 0.05, 0.45, "Altura da borda", "Edging height", when="kind > 0"), length("trunk", "Vão do tronco", "Opening for the trunk", 0.45, 0.25, 1, step=0.05, when="kind < 2"), ratio("bloom", "Flores", "Flowers", 0.6, when="kind == 1"), METAL("iron_black", "Grelha", "Grate", "kind == 0"), STONE("granite_grey", "Borda", "Edging"), LEAF("leaf_deep", "kind == 1"), FLOWER("flower_yellow", "kind == 1")],
    [box("i < 2 * js ? w / js - 0.003 : bt", "hb + 0.12", "i < 2 * js ? bt : (d - 2 * bt) / js - 0.003", ["i < 2 * js ? -w / 2 + w / js * (i % js + 0.5) : (i < 3 * js ? -1 : 1) * (w - bt) / 2", -0.12, "i < 2 * js ? (i < js ? -1 : 1) * (d - bt) / 2 : -d / 2 + bt + (d - 2 * bt) / js * (i % js + 0.5)"], "stone", ALL, count="4 * js", round=0.008),
     box("iw + 0.02", 0.03, "id + 0.02", [0, "ys - 0.03", 0], "soil", ALL, hide="bottom left right front back"),
     # the grate: two halves of flat bars that stop at a ring round the trunk
     on("kind == 0", [box("long", 0.022, "0.6 * id / nb", [f"{half} * (from_ + long / 2)", "hb - 0.026", "zr_"], "metal", MID, let=half_bar, count="nb * 2", hide="bottom", round="nb > 34 ? 0 : 0.002"), box(0.018, 0.0235, "id", [f"{half} * (iw / 2 - 0.009)", "hb - 0.0275", 0], "metal", MID, count=2), box(0.03, 0.019, "id / 2 - hole", [0, "hb - 0.0275", f"{half} * (id / 4 + hole / 2)"], "metal", MID, count=2), box(0.024, 0.019, "id", [f"{half} * iw * 0.27", "hb - 0.0275", 0], "metal", MID, count="iw * 0.27 > hole + 0.03 ? 2 : 0"), lathe([["hole - 0.004", 0], ["hole + 0.02", 0], ["hole + 0.02", 0.03, 0.003], ["hole - 0.004", 0.03, 0.003], ["hole - 0.004", 0]], [0, "hb - 0.031", 0], "metal", ALL), box("iw", 0.01, "id", [0, "hb - 0.0275", 0], "metal", FAR, hide="bottom left right front back")]),
     # ground cover: low tufts that leave the trunk's place free
     on("kind == 1", [shrub("nx * nz", 9, ["px", "ys - 0.02", "pz"], "bw * 0.56", "0.11 + 0.03 * rand(b)", "bd * 0.56", "min(0.28, cell * 0.66)", own=low_bed, when="px * px + pz * pz > pow(trunk / 2 + bw * 0.3, 2)"), blossoms("round(bloom * min(40, iw * id * 40))", dict(fs="0.024 + 0.012 * rand(i + 300)", fx_="-iw / 2 + 0.05 + (iw - 0.1) * rand(i * 5 + 1)", fz_="-id / 2 + 0.05 + (id - 0.1) * rand(i * 5 + 2)"), ["fx_", "ys + 0.2 + 0.05 * rand(i * 5 + 3)", "fz_"], ["-60 + 30 * rand(i * 5 + 4)", "360 * rand(i * 5)", 0], when="fx_ * fx_ + fz_ * fz_ > pow(trunk / 2 + 0.05, 2)")]),
     on("kind == 2", [box("iw + 0.02", 0.02, "id + 0.02", [0, "ys - 0.012", 0], "mulch", ALL, hide="bottom left right front back"), box("0.05 + 0.05 * rand(i * 6)", "0.012", "0.025 + 0.025 * rand(i * 6 + 1)", ["(rand(i * 6 + 2) - 0.5) * (iw - 0.1)", "ys + 0.006 + 0.012 * rand(i * 6 + 3)", "(rand(i * 6 + 4) - 0.5) * (id - 0.1)"], "mulch", NEAR, count="min(400, round(iw * id * 220))", turn=["(rand(i + 9) - 0.5) * 34", "360 * rand(i * 6 + 5)", "(rand(i + 19) - 0.5) * 24"])])],
    dict(hb="kind == 0 ? 0.012 : h", bt="kind == 0 ? 0.06 : 0.1", iw="w - 2 * bt", id="d - 2 * bt", js="max(1, ceil(max(w, d) / 1.5))", ys="kind == 0 ? -0.07 : hb - 0.05", hole="min(trunk, min(iw, id) - 0.2) / 2", nb="max(8, round(id / 0.036))", cell="0.3 * max(1, sqrt(iw * id / 2))", nx="max(2, round(iw / cell))", nz="max(2, round(id / cell))"),
    cut=dict(w="w - 0.03", d="d - 0.03"), below=0.12, over="kind == 1 ? 0.4 : 0.02", loose=True, facts=[fact("area", "Área de terra", "Soil area", "iw * id", "m2")])

if __name__ == "__main__":
    save(bench, bin_, recycling, post, phone, hydrant, drain, manhole, tree_pit)
