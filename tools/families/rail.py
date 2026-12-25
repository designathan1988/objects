"""city.rail: tracks and what stands beside them. A track follows its path along x; +z is where a signal is read from. Usage: python tools/families/rail.py
Rails, ballast and beams stop `cc` short of a corner or an end: the corner bends them, the end carries them on. Heights are told to the top of the rail."""
from parts import *
from transit import text

M = "Medidas de mercado: "
GAUGES = "bitola métrica de 1,00 m, padrão de 1,435 m e larga de 1,60 m (as três são usadas no Brasil), medida entre as faces internas dos boletos; "
W = lambda d, lo, hi, pt="Comprimento", en="Length", **k: length("w", pt, en, d, lo, hi, "x", **k)
H = lambda d, lo, hi, pt="Altura até o topo do trilho", en="Height to the top of the rail", **k: length("h", pt, en, d, lo, hi, "y", **k)
D = lambda d, lo, hi, pt="Comprimento", en="Length", **k: length("d", pt, en, d, lo, hi, "z", **k)
GAUGE = lambda d="metric": choice("gauge", "Bitola", "Gauge", d, ("metric", "Métrica, 1,00 m", "Metre, 1.00 m"), ("standard", "Padrão, 1,435 m", "Standard, 1.435 m"), ("broad", "Larga, 1,60 m", "Broad, 1.60 m"))
KIND = lambda d="wood": choice("kind", "Dormente", "Sleeper", d, ("wood", "Madeira", "Timber"), ("concrete", "Concreto", "Concrete"), ("steel", "Aço", "Steel"))
HEAD = choice("rail", "Trilho", "Rail", "tr57", ("tr45", "TR-45", "TR-45 (45 kg/m)"), ("tr57", "TR-57", "TR-57 (57 kg/m)"), ("uic60", "UIC 60", "UIC 60 (60 kg/m)"))
PITCH = lambda d=0.6: length("pitch", "Distância entre dormentes", "Sleeper spacing", d, 0.5, 0.8, step=0.01)
WOOD = lambda when="kind == 0", d="oak_smoked", pt="Madeira", en="Timber": stuff("wood", pt, en, d, "wood", when)
STONE = lambda d="concrete_fair", pt="Concreto", en="Concrete", when=None: stuff("stone", pt, en, d, "stone", when)
METAL = lambda d="galvanised", pt="Metal", en="Metal", when=None: stuff("metal", pt, en, d, "metal paint", when)
GAUGE_LET = dict(g="gauge == 0 ? 1 : gauge == 1 ? 1.435 : 1.6", rz="g / 2 + 0.035", sl="gauge == 0 ? 2 : g + 1.15")
RAIL_LET = dict(**GAUGE_LET, rh="rail == 0 ? 0.143 : rail == 1 ? 0.168 : 0.172", ys="h - rh - 0.02", yb="ys - 0.03", bt="sl / 2 + 0.28", bf="bt + yb * 1.3")
turned_z = lambda r, long, x, y, z, m, lv=NEAR, **k: cyl(r, long, [x, f"({y}) - ({long}) / 2", z], m, lv, turn=[90, 0, 0], **k)
turned_x = lambda r, long, x, y, z, m, lv=NEAR, **k: cyl(r, long, [x, f"({y}) - ({long}) / 2", z], m, lv, turn=[0, 0, 90], **k)

# ------------------------------------------------------------------ what bends at a corner
LS = "max(0.05, len - 2 * cc)"
BENT = "clamp(turn, -110, 110)"
RR = "cc / max(0.0001, tan(abs(turn) / 2))"  # the radius of the middle line


def path_at(z):
    """The middle line of the corner, z beside it. It enters both straights by a centimetre, so that its ends are square to them."""
    return dict(path=[["-cc - 0.01", 0, z], [f"max(-cc + 0.01, ({z}) * tan({BENT} / 2))", 0, z], [f"(cc + 0.01) * cos(turn) + ({z}) * sin(turn)", 0, f"({z}) * cos(turn) - (cc + 0.01) * sin(turn)"]], bend=f"max(0.001, {RR} + (turn > 0 ? 1 : -1) * ({z}))")


def swept(points, y, m, lv=ALL, z="0", **k):
    """One outline carried along the run: (straight, corner, end). The outline is told about its own middle, and is the same from both sides."""
    return [profile(points, LS, [0, y, z], m, lv, joined=True, **k)], [part("tube", m, lv, [0, y, 0], points=points, **path_at(z), joined=True, **k)], [profile(points, "cc", ["-cc / 2", y, z], m, lv, joined=True, **k)]


def together(*sets):
    return tuple([p for s in sets for p in flat_list(s[n])] for n in range(3))


def spread(f, pitch="pitch", per="2"):
    """What repeats along the run: f(count, let, x, z, yaw) in a straight, round a corner (`per` of them) and before an end."""
    arc = dict(tt="(k + 0.5) / max(1, kn) * turn", rr=RR)
    return (f(f"max(1, round({LS} / ({pitch})))", {}, f"-{LS} / 2 + {LS} * (k + 0.5) / max(1, round({LS} / ({pitch})))", "0", "0"),
            f(f"(abs(turn) > 60 ? 1 : {per})", dict(kn=f"(abs(turn) > 60 ? 1 : {per})", **arc), "(abs(turn) < 0.5 ? -cc + 2 * cc * (k + 0.5) / kn : -cc + rr * sin(abs(tt)))", "(abs(turn) < 0.5 ? 0 : (turn > 0 ? -1 : 1) * rr * (1 - cos(tt)))", "tt"),
            f(f"max(1, floor({per} / 2))", {}, f"-cc + cc * (k + 0.5) / max(1, floor({per} / 2))", "0", "0"))


# ------------------------------------------------------------------ the track
def rail_line(h="rh"):
    half = [[0.068, 0], [0.068, 0.011], [0.012, 0.028], [0.008, f"{h} - 0.05"], [0.033, f"{h} - 0.038"], [0.035, f"{h} - 0.01"], [0.026, h]]
    return half[0:1][::-1] + half[1:] + [[-a, b] for a, b in half[::-1]]


CONCRETE = [["-sl / 2", 0], ["sl / 2", 0], ["sl / 2", 0.17, 0.012], ["rz + 0.2", 0.2], ["rz - 0.2", 0.2], ["rz - 0.32", 0.168], ["-rz + 0.32", 0.168], ["-rz + 0.2", 0.2], ["-rz - 0.2", 0.2], ["-sl / 2", 0.17, 0.012]]
CLIP = [[-0.05, 0.02, 0.112], [0.03, 0.02, 0.112], [0.055, 0.045, 0.09], [0.03, 0.05, 0.05], [-0.02, 0.042, 0.046]]


def ties(count, let, x, z, yaw, zc="0", y="ys", clips=True, most=480):
    """Sleepers with their plates and fastenings. x, z, yaw: the middle line at copy k; zc: how far the track lies from it."""
    X, Z = (lambda q: f"{x} + ({q}) * sin({yaw})" if yaw != "0" else x), (lambda q: f"{z} + ({q}) * cos({yaw})" if yaw != "0" else v(z, q))
    lt = lambda per: dict(k=f"floor(i / {per})" if per > 1 else "i", **let)
    out = [box(0.24, 0.17, "sl", [X(zc), v(y, -0.17), Z(zc)], "wood", ALL, let=lt(1), count=count, when="kind == 0", turn=[0, f"{yaw} + 1.6 * (rand(k * 3 + 1) - 0.5)", 0], round=0.01, hide="bottom", grain="z"),
           prism(0.26, CONCRETE, [X(zc), v(y, -0.2), Z(zc)], "stone", MID, let=lt(1), count=count, when="kind == 1", turn=[0, f"-90 + {yaw}", 0], round=0.006), box(0.26, 0.19, "sl", [X(zc), v(y, -0.2), Z(zc)], "stone", FAR, let=lt(1), count=count, when="kind == 1", turn=[0, yaw, 0], hide="bottom"),
           prism("sl", [[-0.13, 0], [0.13, 0], [0.095, 0.1], [-0.095, 0.1]], [X(zc), v(y, -0.1), Z(zc)], "rail_rust", ALL, let=lt(1), count=count, when="kind == 2", turn=[0, yaw, 0], round=0.004),
           box(0.17, 0.02, 0.36, [X(f"{v(zc)} + {sx} * rz"), y, Z(f"{v(zc)} + {sx} * rz")], "rail_rust", MID, let=lt(2), count=f"min({most}, 2 * {count})", turn=[0, yaw, 0], hide="bottom")]
    if clips:
        lz = f"{v(zc)} + {sx} * rz"
        out += [cyl(0.016, 0.03, [f"{X(f'{lz} + {sz4} * 0.105')} + {sz4} * 0.045", v(y, 0.02), Z(f"{lz} + {sz4} * 0.105")], "rail_rust", NEAR, let=lt(4), count=f"min({most}, 4 * {count})", when="kind != 1", hide="bottom") for sz4 in ("(i % 4 < 2 ? -1 : 1)",)]
        out.append(tube(0.008, [[a, b, f"(i % 4 < 2 ? -1 : 1) * {c}"] for a, b, c in CLIP], [X(lz), y, Z(lz)], "rail_rust", NEAR, let=lt(4), count=f"min({most}, 4 * {count})", when="kind == 1", turn=[0, yaw, 0]))
    return out


def rails(zc="0", y="h - rh"):
    z = f"{v(zc)} + {sg} * rz"
    return together(swept(rail_line(), y, "rail_rust", ALL, z, count=2), swept([[-0.025, 0], [0.025, 0], [0.025, 0.0012], [-0.025, 0.0012]], v(y, "rh"), "rail_head", ALL, z, count=2))


def fishplates(x, zc="0", y="h - rh", n="1", when=None):
    """Two plates and four bolts to each joint, and the gap between the bars. x may use k."""
    kw = lambda per: dict(let=dict(k=f"floor(i / {per})"), when=when)
    z = lambda per: f"{v(zc)} + (floor(i / {per}) % 2 == 0 ? -1 : 1) * rz"
    return [box(0.6, "rh - 0.075", 0.022, [x, v(y, 0.022), f"{z(2)} + {sx} * 0.022"], "rail_rust", MID, count=f"{n} * 4", round=0.003, **kw(4)), turned_z(0.014, 0.1, f"{x} + ((i % 4) - 1.5) * 0.14", v(y, "rh * 0.46"), z(4), "bar_steel", NEAR, count=f"{n} * 8", **kw(8)),
            box(0.008, 0.002, 0.066, [x, v(y, "rh"), z(1)], "rubber", NEAR, count=f"{n} * 2", hide="bottom", **kw(2))]


def stones(wide, y, long=LS, x="0", density=16, most=260):
    """Loose stones that break the smooth face of the ballast."""
    return box("s", "s * 0.7", "s * 0.8", [f"{v(x)} + ({long}) * (rand(i * 5 + 1) - 0.5)", v(y, -0.012), f"({wide}) * (rand(i * 5 + 2) - 0.5)"], ["ballast", "rock", "gravel"], NEAR, let=dict(s="0.05 + 0.04 * rand(i * 5 + 3)"), count=f"min({most}, round(({long}) * {density}))", pick="floor(rand(i * 5) * 3)", turn=["40 * rand(i)", "360 * rand(i * 3)", "40 * rand(i * 7)"])


BED = lambda t="bt", f="bf", y="yb": [[f"-({f})", 0], [f, 0], [t, y, 0.06], [f"-({t})", y, 0.06]]
bed = swept(BED(), 0, "ballast")
st, co, en = together(bed, rails(), spread(lambda c, l, x, z, a: ties(c, l, x, z, a)))
track = recipe("track", "Track", M + GAUGES + "dormente de 2,00 a 2,80 m por 24 x 17 cm a cada 54 a 60 cm, trilho de 14 a 17 cm de altura, lastro de 25 a 30 cm sob o dormente com ombro de 28 cm, talas de 60 cm com quatro parafusos a cada barra de 12 m", ["len", "h", "2 * bf"],
    [H(0.55, 0.45, 1), GAUGE(), HEAD, KIND(), PITCH(), switch("joint", "Emendas com talas", "Bolted joints", True), only("kind == 1", STONE("concrete_fair", "Concreto", "Concrete")), WOOD()],
    [st, fishplates(f"{LS} * ((k + 0.5) / max(1, round(len / 12)) - 0.5)", n="max(1, round(len / 12))", when="joint"), stones("2 * bt", "yb")],
    dict(**RAIL_LET, cc="pitch"), corner=co, end=en, loose=True, over=0.05, facts=[fact("sleepers", "Dormentes no trecho", "Sleepers in the run", "round(len / pitch)"), fact("gauge_m", "Bitola", "Gauge", "g", "m")])

# ------------------------------------------------------------------ two tracks and the drain between them
two_beds = swept([["-bw", 0], ["bw", 0], ["bw - yb * 1.3", "yb", 0.06], [0.32, "yb", 0.03], [0.28, "yb - 0.05"], [-0.28, "yb - 0.05"], [-0.32, "yb", 0.03], ["-bw + yb * 1.3", "yb", 0.06]], 0, "ballast")
drain = together(*[swept([[-0.05, 0], [0.05, 0], [0.05, 0.14, 0.008], [-0.05, 0.14, 0.008]], "yb - 0.06", "stone", ALL, z) for z in ("-0.21", "0.21")], swept([[-0.16, 0], [0.16, 0], [0.16, 0.05], [-0.16, 0.05]], "yb + 0.02", "stone", [1, 2]),
                 spread(lambda c, l, x, z, a: [box("pl - 0.012" if a == "0" else 0.48, 0.05, 0.32, [x, "yb + 0.02", z], "stone", NEAR, let=dict(k="i", **l), count=c, turn=[0, a, 0], round=0.005, joined=True), box(0.11, 0.002, 0.03, [x, "yb + 0.07", z], "shadow_gap", NEAR, let=dict(k="i", **l), count=c, turn=[0, a, 0], hide="bottom")], "0.6", "4"))
st, co, en = together(two_beds, drain, *[together(rails(z), spread(lambda c, l, x, z0, a, z=z: ties(c, l, x, z0, a, zc=z, most=240), per="4")) for z in ("-dist / 2", "dist / 2")])
double = recipe("track_double", "Double track", M + GAUGES + "entrevia de 3,60 a 4,50 m, canaleta de concreto de 50 cm com tampas de 60 cm entre as vias, dormente a cada 60 cm, lastro único com caimento 1:1,3", ["len", "h", "2 * bw"],
    [H(0.6, 0.45, 1), length("dist", "Entrevia", "Track centres", 4, 3.4, 6, step=0.05), GAUGE("broad"), HEAD, KIND("concrete"), PITCH(), switch("joint", "Emendas com talas", "Bolted joints", False), STONE(), WOOD()],
    [st, *[fishplates(f"{LS} * ((k + 0.5) / max(1, round(len / 12)) - 0.5)", z, n="max(1, round(len / 12))", when="joint") for z in ("-dist / 2", "dist / 2")], stones("2 * bw - 2.6 * yb", "yb", density=22)],
    dict(**RAIL_LET, bw="dist / 2 + bf", cc="2 * pitch", pl=f"{LS} / max(1, round({LS} / 0.6))"), corner=co, end=en, loose=True, over=0.06, facts=[fact("sleepers", "Dormentes no trecho", "Sleepers in the run", "2 * round(len / pitch)")])

# ------------------------------------------------------------------ in the street
GROOVE = [[-0.09, 0], [0.09, 0], [0.09, 0.016], [0.012, 0.03], [0.012, 0.125], [0.06, 0.142], [0.06, 0.172], [0.044, 0.172], [0.044, 0.15], [0.008, 0.15], [0.004, 0.178], [-0.052, 0.178], [-0.056, 0.135], [-0.012, 0.125], [-0.012, 0.03], [-0.09, 0.016]]
flip = lambda pts: [[-a, b, *c] for a, b, *c in pts[::-1]]
plate = lambda a, b, y, t, m, lv=ALL, **k: swept([[a, 0], [b, 0], [b, t], [a, t]], y, m, lv, **k)
inside, outside = (["-ri", "ri"],), (["ro", "wd / 2 - kb"], ["-wd / 2 + kb", "-ro"])
FILL = [("paving == 0", "asphalt"), ("paving == 1", "block"), ("paving == 2", "grass"), ("paving == 3", "stone")]
fills = together(*[on_set for c, m in FILL for on_set in [tuple(on(c, s) for s in plate(a, b, "h - 0.1", "0.1 - (paving == 2 ? 0.02 : 0.004)", m)) for a, b in inside[:1] + outside]])
st, co, en = together(plate("-wd / 2 + kb", "wd / 2 - kb", "-0.2", "h + 0.1", "stone"), fills, *[swept([[-0.075, 0], [0.075, 0], [0.075, "h + 0.2", 0.012], [-0.075, "h + 0.2", 0.012]], -0.2, "kerb_m", ALL, z) for z in ("-wd / 2 + 0.075", "wd / 2 - 0.075")],
    swept([[a, f"h - 0.178 + {b}"] for a, b in GROOVE], 0, "rail_rust", ALL, "rz"), swept([[a, f"h - 0.178 + {b}"] for a, b in flip(GROOVE)], 0, "rail_rust", ALL, "-rz"), swept([[-0.024, 0], [0.024, 0], [0.024, 0.0012], [-0.024, 0.0012]], "h", "rail_head", ALL, "rz + 0.024"), swept([[-0.024, 0], [0.024, 0], [0.024, 0.0012], [-0.024, 0.0012]], "h", "rail_head", ALL, "-rz - 0.024"),
    *[plate(f"{s} * ro - 0.018", f"{s} * ro + 0.012", "h - 0.06", 0.058, "rubber", MID) for s in (1, -1)])
paved = recipe("track_paved", "Street track", M + GAUGES + "trilho de fenda de 18 cm com gola de 36 mm, embutido em laje de concreto, faixa de 2,60 a 3,40 m com meio-fio de 15 cm, topo no nível da rua ou até 20 cm acima, juntas de borracha dos dois lados do trilho", ["len", "h", "wd"],
    [H(0.12, 0.02, 0.2, "Altura acima da rua", "Height above the street"), GAUGE("standard"), length("wide", "Largura da faixa", "Lane width", 3, 2.6, 3.6, step=0.05), choice("paving", "Piso entre os trilhos", "Surface between the rails", "sett", ("asphalt", "Asfalto", "Asphalt"), ("sett", "Bloquete ou paralelepípedo", "Setts"), ("grass", "Grama", "Grass"), ("plain", "Concreto liso", "Plain concrete")), stuff("block", "Bloquete", "Setts", "cobble", "paving stone", "paving == 1"), STONE(), stuff("kerb_m", "Meio-fio", "Kerb", "granite_grey", "stone")],
    [st, box(0.02, 0.0022, "2 * ri - 0.03", ["-len / 2 + len * (i + 0.5) / max(1, round(len / 4))", "h - 0.005", 0], "shadow_gap", NEAR, count="paving == 3 ? min(200, max(1, round(len / 4))) : 0", hide="bottom"), box(0.4, 0.004, 0.12, [f"{LS} * ((floor(i / 2) + 0.5) / max(1, round(len / 15)) - 0.5)", "h - 0.007", f"{sx} * (ri - 0.09)"], "iron_black", MID, count="min(100, 2 * max(1, round(len / 15)))", hide="bottom"), box(0.014, 0.0012, 0.09, [f"{LS} * ((floor(i / 20) + 0.5) / max(1, round(len / 15)) - 0.5) - 0.17 + 0.0378 * (floor(i / 2) % 10)", "h - 0.003", f"{sx} * (ri - 0.09)"], "shadow_gap", NEAR, count="min(400, 20 * max(1, round(len / 15)))", hide="bottom")],
    dict(**GAUGE_LET, wd="max(wide, g + 1.3)", kb="0.15", ri="rz - 0.062 - 0.018", ro="rz + 0.062 + 0.018", cc="0.6"), corner=co, end=en, below=0.2, loose=True, over=0.06, facts=[fact("gauge_m", "Bitola", "Gauge", "g", "m")])

# ------------------------------------------------------------------ sleepers alone
def laid(count, let, x, z, yaw):
    made = ties(count, let, x, z, yaw, y="th")
    return made[:4] + on("plates", made[4:])


NX = "max(1, round(len / (lay > 1 ? 0.3 : pitch)))"
row = laid("lay * nx", dict(q="floor(k / nx)"), "-len / 2 + len / nx * (k % nx + 0.5)", "0", "0")
sleeper = recipe("sleeper", "Sleepers", M + GAUGES + "dormente de madeira de 24 x 17 cm, de concreto monobloco de 26 x 20 cm e de aço em calha de 26 cm, com 2,00 m na bitola métrica e 2,60 a 2,75 m nas outras, a cada 54 a 60 cm; em pilha, camadas a cada 30 cm com sarrafos de 5 cm entre elas", ["len", "h", "sl"],
    [length("h", "Altura (acima de 40 cm, em pilha)", "Height (above 40 cm, stacked)", 0.2, 0.2, 1.8, "y"), GAUGE(), KIND(), only("h < 0.4", PITCH()), switch("plates", "Placas de apoio", "Base plates", True, when="h < 0.4"), only("kind == 1", STONE()), WOOD()],
    [[{**p, "at": [p["at"][0], f"{p['at'][1]} + (th + 0.05) * q", p["at"][2]]} for p in row[:4]], on("lay == 1", row[4:]), box("len - 0.06", 0.05, 0.07, [0, "0.0002 + (th + 0.05) * (floor(i / 2) + 1) - 0.05", f"{sx} * sl * 0.3"], "pine", ALL, count="2 * (lay - 1)", round=0.003, grain="x")],
    dict(**GAUGE_LET, th="kind == 0 ? 0.17 : kind == 1 ? 0.2 : 0.1", lay="h < 0.4 ? 1 : max(2, floor((h + 0.05) / (th + 0.05)))", nx=NX), loose=True, over=0.06,
    facts=[fact("pieces", "Dormentes no trecho", "Sleepers in the run", "lay * nx")])


# ------------------------------------------------------------------ third rail and monorail
NB = "max(1, round(len / bay))"
at_bay = "-len / 2 + len / nb * ({} + 0.5)"
HOOD = [[-0.1, 0], [-0.088, 0], [-0.088, 0.05], [0.088, 0.05], [0.088, 0], [0.1, 0], [0.1, 0.062, 0.01], [-0.1, 0.062, 0.01]]
third_line = [[-0.05, 0], [0.05, 0], [0.05, 0.012], [0.012, 0.022], [0.012, 0.058], [0.04, 0.07], [0.04, 0.1, 0.004], [-0.04, 0.1, 0.004], [-0.04, 0.07], [-0.012, 0.058], [-0.012, 0.022], [-0.05, 0.012]]
st, co, _ = together(swept(third_line, "yr", "conductor"), tuple(on("cover", q) for q in swept(HOOD, "yr + 0.115", "hood")))
third = recipe("third_rail", "Third rail", M + "trilho de contato de aço ou de alumínio com capa de aço, 10 cm de altura, 750 V em corrente contínua, topo de 15 a 20 cm acima do trilho de rolamento, isoladores a cada 1,50 a 3,00 m, cobertura de proteção de 20 cm e rampa nas pontas para a sapata do trem", ["len", "h", "0.3"],
    [H(0.36, 0.28, 0.6, "Altura", "Height"), length("bay", "Distância entre isoladores", "Insulator spacing", 1.5, 0.8, 3, step=0.05), switch("cover", "Cobertura de proteção", "Protective cover", True), switch("marks", "Aviso de tensão", "Voltage marks", True, when="cover"), stuff("conductor", "Trilho de contato", "Conductor rail", "steel_brushed", "metal"), stuff("hood", "Cobertura", "Cover", "plastic_yellow", "plastic paint", "cover"), STONE("concrete_fair", "Base", "Footing")],
    [st, box(0.24, 0.05, 0.28, [at_bay.format("i"), 0, 0], "stone", ALL, count="nb", round=0.008), lathe([[0, 0], [0.055, 0], [0.055, "hi * 0.18"], [0.034, "hi * 0.26"], [0.05, "hi * 0.42"], [0.034, "hi * 0.5"], [0.05, "hi * 0.66"], [0.034, "hi * 0.76"], [0.045, "hi"], [0, "hi"]], [at_bay.format("i"), 0.05, 0], "ceramic_terracotta", MID, count="nb"), cyl(0.045, "hi", [at_bay.format("i"), 0.05, 0], "ceramic_terracotta", FAR, count="nb", hide="top bottom"),
     box(0.05, 0.024, 0.02, [at_bay.format("floor(i / 2)"), "yr + 0.006", f"{sx} * 0.052"], "galvanised", NEAR, count="nb * 2", round=0.003),
     on("cover", [box(0.05, "h - 0.05", 0.006, [at_bay.format("floor(i / 2)"), 0.05, f"{sx} * 0.105"], "galvanised", MID, count="nb * 2", hide="bottom"), box(0.05, 0.006, 0.216, [at_bay.format("i"), "h", 0], "galvanised", MID, count="nb"), box(0.05, 0.03, 0.02, [at_bay.format("floor(i / 2)"), 0.05, f"{sx} * 0.116"], "galvanised", NEAR, count="nb * 2"), cyl(0.007, 0.006, [at_bay.format("floor(i / 2)"), "h + 0.006", f"{sx} * 0.07"], "steel", NEAR, count="nb * 2", hide="bottom")]),
     on("cover && marks", [prism(0.0016, [[-0.024, 0], [0.024, 0], [0, 0.042]], [at_bay.format("floor(i / 2)") + " + len / nb / 2 - 0.1", "h - 0.052", f"{sx} * 0.1008"], "sign_black", NEAR, count="nb * 2"), prism(0.0026, [[-0.006, 0.008], [0.002, 0.016], [-0.002, 0.018], [0.006, 0.032], [-0.004, 0.02], [0.0005, 0.018]], [at_bay.format("floor(i / 2)") + " + len / nb / 2 - 0.1", "h - 0.052", f"{sx} * 0.1008"], "sign_yellow", NEAR, count="nb * 2")])],
    dict(cc="0.35", nb=NB, yr="h - (cover ? 0.177 : 0.1)", hi="yr - 0.05"), corner=co,
    end=[prism(0.08, [["-cc", 0.022], [-0.02, "-0.08"], [-0.02, "-0.045"], ["-cc", 0.1]], [0, "yr", 0], "conductor", ALL), prism(0.1, [["-cc", 0], [-0.02, "-0.092"], [-0.02, "-0.08"], ["-cc", 0.022]], [0, "yr", 0], "conductor", MID), on("cover", [profile(HOOD, "cc - 0.03", ["-(cc + 0.03) / 2", "yr + 0.115", 0], "hood", ALL, joined=True), box(0.004, 0.062, 0.2, [-0.028, "yr + 0.115", 0], "hood", MID)])], loose=True, over=0.02, facts=[fact("insulators", "Isoladores", "Insulators", "nb")])

def about(x, z, yaw):
    """A point z beside the path at x, where the path is turned by yaw."""
    return (x, z) if yaw == "0" else (f"{v(x)} + ({z}) * sin({yaw})", f"({z}) * cos({yaw})")


def column(x, count="1", yaw="0"):
    """A column with its footing, the head that carries one or two beams and the bearing under each. x may use k."""
    kw = lambda **q: dict(let=dict(k="i"), count=count, joined=True, **q)
    X, Z = about(x, "(ways == 1 ? 0 : (i % ways * 2 - 1) * dist / 2)", yaw)
    return [box(2, 0.3, 2, [x, 0, 0], "stone", ALL, turn=[0, yaw, 0], round=0.02, **kw()), box(1, "hc", 1.1, [x, 0.3, 0], "stone", ALL, turn=[0, yaw, 0], when="shaft == 0", round=0.02, hide="top bottom", **kw()), cyl(0.58, "hc", [x, 0.3, 0], "stone", ALL, when="shaft == 1", hide="top bottom", **kw()),
            prism(1.12, [[-0.56, 0], [0.56, 0], ["zh", 0.7], ["zh", 1.05, 0.02], ["-zh", 1.05, 0.02], ["-zh", 0.7]], [x, "0.3 + hc", 0], "stone", ALL, turn=[0, f"-90 + {yaw}", 0], **kw()), box(0.5, 0.06, 0.5, [X, "h - bd - 0.06", Z], "bar_steel", MID, let=dict(k="floor(i / ways)"), count=f"({count}) * ways", turn=[0, yaw, 0])]


HALF_BEAM = [[0.3, 0], ["bw / 2", 0.12], ["bw / 2", 0.4], ["bw / 2 - 0.09", 0.52], ["bw / 2 - 0.09", "bd - 0.5"], ["bw / 2", "bd - 0.38"], ["bw / 2", "bd", 0.02]]
BEAM = HALF_BEAM + [[f"-({q[0]})", *q[1:]] for q in HALF_BEAM[::-1]]
beams = together(swept(BEAM, "h - bd", "stone", ALL, "(ways == 1 ? 0 : (i * 2 - 1) * dist / 2)", count="ways"), *[swept([[-0.03, 0], [0.03, 0], [0.03, t], [-0.03, t]], f"h - bd * {r}", m, MID, f"(ways == 1 ? 0 : (floor(i / 2) * 2 - 1) * dist / 2) + {sx} * (bw / 2 - 0.05)", count="ways * 2") for r, m, t in ((0.52, "bar_steel", 0.12), (0.62, "safety_red", 0.07))])
joint_at = lambda x, n: box(0.12, 0.012, "bw - 0.06", [x, "h - 0.004", "(ways == 1 ? 0 : (i % ways * 2 - 1) * dist / 2)"], "galvanised", MID, let=dict(k="floor(i / ways)"), count=f"({n}) * ways", round=0.002, hide="bottom")
st, co, en = beams
mono = recipe("monorail_beam", "Monorail beam", M + "viga de concreto protendido de 69 a 85 cm de largura por 1,50 a 2,20 m de altura, vãos de 20 a 30 m, eixos das duas vias a cada 3,70 a 4,60 m, trilhos de energia nos lados da viga, pista de 5 a 15 m do chão", ["len", "h", "max(2 * zh, 2)"],
    [H(6.5, 4.5, 15, "Altura da pista", "Height of the running surface"), length("bay", "Vão entre pilares", "Span between columns", 20, 8, 30, step=0.5), count("ways", "Vigas", "Beams", 2, 1, 2), length("dist", "Distância entre as vigas", "Beam centres", 3.7, 3.2, 5, step=0.05, when="ways == 2"), length("bw", "Largura da viga", "Beam width", 0.8, 0.69, 0.9), length("bd", "Altura da viga", "Beam depth", 1.7, 1.4, 2.2), choice("shaft", "Pilar", "Column", "square", ("square", "Quadrado", "Square"), ("round", "Redondo", "Round")), STONE()],
    [st, column("-len / 2 + len / nb * (k + 1)", "nb - 1"), joint_at("(k % 2 == 0 ? -1 : 1) * (len / 2 - cc)", "2"), joint_at("-len / 2 + len / nb * (k + 1)", "nb - 1")],
    dict(cc="1.2", nb=NB, hc="h - bd - 0.06 - 1.05 - 0.3", zh="ways == 2 ? dist / 2 + 0.5 : 0.75"), corner=[co, column("0", yaw="turn / 2")], end=[en, column("-1.02"), joint_at("-1.02", "1")], loose=True, over=0.02, facts=[fact("columns", "Pilares no meio", "Columns between", "nb - 1"), fact("span_m", "Vão real", "Actual span", "len / nb", "m")])

# ------------------------------------------------------------------ the wires over the track
RIBS = [[0, 0], [0.02, 0], [0.02, 0.03], *[q for k in range(6) for q in ([0.022, 0.04 + 0.05 * k], [0.058, 0.055 + 0.05 * k], [0.022, 0.075 + 0.05 * k])], [0.02, 0.36], [0, 0.36]]
CLAY = "ceramic_terracotta"


def spans(x, count="1", yaw="0"):
    """A pair of poles, what goes from one to the other and what holds the two wires in the middle. x may use k."""
    at = lambda z, y: (lambda q: [q[0], y, q[1]])(about(x, z, yaw))
    t, one, two_ = [0, yaw, 0], dict(let=dict(k="i"), count=count), dict(let=dict(k="floor(i / 2)"), count=f"({count}) * 2")
    side = f"{sx} * pz"
    return [cyl(0.11, "tall", at(side, 0), "metal", ALL, top=0.07, hide="bottom", **two_), box(0.5, 0.12, 0.5, at(side, 0), "stone", ALL, turn=t, round=0.012, **two_), cyl(0.17, 0.02, at(side, 0.12), "metal", MID, **two_), cyl(0.085, 0.05, at(side, "tall"), "metal", NEAR, round=0.015, **two_), box(0.12, 0.4, 0.05, at(f"{sx} * (pz - 0.12)", 0.8), "metal", NEAR, turn=t, round=0.004, **two_),
            on("cross == 0", [tube(0.008, [[0, 0, "-pz"], [0, 0, "pz"]], [x, "h + 0.12", 0], "bar_steel", ALL, turn=t, **one), tube(0.008, [[0, 0.5, "-pz"], [0, 0, 0], [0, 0.5, "pz"]], [x, "hm + 0.02", 0], "bar_steel", ALL, turn=t, when="droppers", **one), lathe(RIBS, at(f"{sx} * (pz - 0.4)", "h + 0.12"), CLAY, MID, turn=[f"{sx} * -90", yaw, 0], **two_), box(0.024, 0.13, 0.03, [x, "h + 0.005", 0], "bar_steel", MID, turn=t, **one)]),
            on("cross == 1", [box(0.14, 0.14, "2 * pz", [x, "hm + 0.42", 0], "metal", ALL, turn=t, round=0.004, **one), bar(0.03, [[0, -0.6, f"{sx} * (pz - 0.05)"], [0, 0.42, f"{sx} * (pz - 1.05)"]], [x, "hm", 0], "metal", ALL, turn=t, **two_), lathe(RIBS, [x, "hm + 0.06", 0], CLAY, MID, **one), cyl(0.05, 0.36, [x, "hm + 0.06", 0], CLAY, FAR, hide="top bottom", **one), box(0.03, 0.08, 0.03, [x, "hm - 0.01", 0], "bar_steel", MID, turn=t, **one), tube(0.015, [[0, "hm + 0.42 - h", 0.7], [0, 0.3, 0.7], [0, 0.015, 0]], [x, "h", 0], "metal", MID, turn=t, bend=0.1, **one)])]


SAG = lambda t: f"0.3 * {4 * t * (1 - t):.4f} * min(1, span / 20)"
wire = recipe("catenary_wire", "Overhead line", M + "fio de contato de 5,00 a 6,00 m acima do trilho, cabo mensageiro 1,00 a 1,40 m acima dele, pendurais a cada 4 a 6 m, vãos de até 40 m; bonde e trem urbano com postes dos dois lados e fio transversal ou viga, isoladores de 36 cm", ["len", "tall", "2 * pz + 0.5"],
    [H(5.5, 4.6, 6.5, "Altura do fio de contato", "Height of the contact wire"), length("bay", "Vão entre postes", "Pole spacing", 20, 8, 40, step=0.5), length("wide", "Distância entre os postes de um par", "Between the poles of a pair", 6.4, 4.5, 14, step=0.1), choice("cross", "Apoio dos fios", "Support", "wire", ("wire", "Cabo transversal", "Span wire"), ("beam", "Viga", "Beam")), switch("droppers", "Cabo mensageiro e pendurais", "Messenger wire and droppers", True), METAL("graphite", "Postes", "Poles"), STONE(pt="Bases", en="Footings")],
    [tube(0.009, [["-len / 2", 0, 0], ["len / 2", 0, 0]], [0, "h", 0], "copper", ALL), spans("-len / 2 + span * (k + 1)", "nb - 1"),
     on("droppers", [tube(0.008, [[f"span * {t / 8 - 0.5}", f"-({SAG(t / 8)})", 0] for t in range(9)], ["-len / 2 + span * (i + 0.5)", "hm", 0], "bar_steel", ALL, count="nb"), bar(0.004, [[0, 0, 0], [0, "hm - h - 0.3 * 4 * t * (1 - t) * min(1, span / 20)", 0]], ["-len / 2 + span * (floor(i / nd) + t)", "h", 0], "bar_steel", MID, let=dict(t="(i % nd + 0.5) / nd"), count="min(300, nb * nd)"), box(0.02, 0.03, 0.026, ["-len / 2 + span * (floor(i / nd) + (i % nd + 0.5) / nd)", "h - 0.004", 0], "bar_steel", NEAR, count="min(300, nb * nd)")])],
    dict(nb=NB, span="len / nb", nd="max(2, round(span / 4))", hm="h + 1.15", pz="wide / 2", tall="cross == 0 ? hm + 0.75 : hm + 0.7"), corner=spans("0", yaw="turn / 2"), end=spans("-0.3"), loose=True, over=0.06, facts=[fact("pairs", "Pares de postes no meio", "Pole pairs between", "nb - 1"), fact("span_m", "Vão real", "Actual span", "span", "m")])

# ------------------------------------------------------------------ the pole beside a railway
XA = "(form == 0 ? w / 2 - 1.3 : (i * 2 - 1) * (form == 1 ? reach : 2))"  # the middle of each track
XP = lambda k="i": f"(form == 0 ? pw0 : form == 1 ? 0 : ({k} * 2 - 1) * (2 + reach))"  # pole k
NA, NP = "(form == 0 ? 1 : 2)", "(form == 2 ? 2 : 1)"
HOLD = dict(k="i % (form == 0 ? 1 : 2)", px="form == 0 ? pw0 : form == 1 ? 0 : (k * 2 - 1) * 2.9", dx="form == 0 ? 1 : form == 1 ? k * 2 - 1 : 1 - k * 2")  # where a bracket starts and to which side it goes
arm = lambda r, a, b, m="metal", lv=ALL: tube(r, [[f"px + dx * ({a[0]})", a[1], 0], [f"px + dx * ({b[0]})", b[1], 0]], [0, 0, 0], m, lv, let=HOLD, count=NA)
COL = dict(px=XP())
pole = recipe("catenary_pole", "Catenary pole", M + "poste de 7,50 a 9,50 m a 2,50-3,20 m do eixo da via, perfil H de 25 cm, treliçado ou tubular, fio de contato a 5,00-6,20 m, mensageiro 1,20 m acima, console com tirante e isoladores, contrapesos de 8 a 12 discos que mantêm o fio esticado, base de concreto de 90 cm", ["w", "h", "1.4"],
    [length("reach", "Distância do poste ao eixo da via", "Pole to the middle of the track", 2.9, 2.3, 4.5, "x"), H(8.4, 7.4, 11, "Altura do poste", "Pole height"), length("hw", "Altura do fio de contato", "Height of the contact wire", 5.5, 4.8, 6, step=0.05), choice("form", "Tipo", "Kind", "single", ("single", "Para uma via", "One track"), ("centre", "Entre duas vias", "Between two tracks"), ("portal", "Pórtico de duas vias", "Portal over two tracks")), choice("mast", "Poste", "Mast", "h", ("h", "Perfil H", "H section"), ("lattice", "Treliçado", "Lattice"), ("round", "Tubular", "Tubular")), switch("weights", "Contrapesos", "Tension weights", True), METAL("galvanised", "Aço", "Steel"), stuff("clay", "Isoladores", "Insulators", CLAY, "ceramic glass"), STONE(pt="Base", en="Footing")],
    [box(0.9, 0.35, 0.9, ["px", 0, 0], "stone", ALL, let=COL, count=NP, round=0.02), box(0.42, 0.024, 0.42, ["px", 0.35, 0], "metal", MID, let=COL, count=NP), cyl(0.014, 0.07, ["px + (q % 2 * 2 - 1) * 0.17", 0.374, "(floor(q / 2) * 2 - 1) * 0.17"], "bar_steel", NEAR, let=dict(q="i % 4", px=XP("floor(i / 4)")), count=f"4 * {NP}"),
     on("mast == 0", [box(0.018, "h - 0.374", 0.25, ["px + (i % 2 * 2 - 1) * 0.116", 0.374, 0], "metal", ALL, let=dict(px=XP("floor(i / 2)")), count=f"2 * {NP}", hide="bottom", grain="y"), box(0.215, "h - 0.374", 0.014, ["px", 0.374, 0], "metal", ALL, let=COL, count=NP, hide="bottom left right", grain="y")]),
     on("mast == 1", [box(0.05, "h - 0.374", 0.05, ["px + (q % 2 * 2 - 1) * 0.125", 0.374, "(floor(q / 2) * 2 - 1) * 0.125"], "metal", ALL, let=dict(q="i % 4", px=XP("floor(i / 4)")), count=f"4 * {NP}", hide="bottom", grain="y"), bar(0.012, [["zig * 0.11", 0, 0], ["-zig * 0.11", "sh", 0]], ["px", "0.42 + sh * r", "(q % 2 * 2 - 1) * 0.135"], "metal", MID, let=dict(q="i % 2", r="floor(i / 2) % nl", px=XP("floor(i / 2 / nl)"), zig="r % 2 * 2 - 1"), count=f"2 * nl * {NP}"), bar(0.012, [[0, 0, "zig * 0.11"], [0, "sh", "-zig * 0.11"]], ["px + (q % 2 * 2 - 1) * 0.135", "0.42 + sh * r", 0], "metal", MID, let=dict(q="i % 2", r="floor(i / 2) % nl", px=XP("floor(i / 2 / nl)"), zig="r % 2 * 2 - 1"), count=f"2 * nl * {NP}"), box(0.24, "h - 0.42", 0.006, ["px", 0.4, 0], "screen_mesh", FAR, let=COL, count=NP, hide="top bottom left right")]),
     on("mast == 2", [cyl(0.15, "h - 0.374", ["px", 0.374, 0], "metal", ALL, top=0.095, let=COL, count=NP, hide="bottom")]), box(0.34, 0.03, 0.34, ["px", "h", 0], "metal", MID, let=COL, count=NP, round=0.004),
     on("form == 2", [bar(0.045, [["-2 - reach", 0, 0], ["2 + reach", 0, 0]], [0, "h - 0.12 - 0.6 * i", 0], "metal", ALL, count=2), bar(0.02, [["-pw / 2 * zg", 0, 0], ["pw / 2 * zg", 0.6, 0]], ["(i + 0.5 - np / 2) * pw", "h - 0.72", 0], "metal", ALL, let=dict(zg="i % 2 * 2 - 1"), count="np"), tube(0.035, [["(i * 2 - 1) * 2 + (i * 2 - 1) * 0.9", "hw + 0.25", 0], ["(i * 2 - 1) * 2 + (i * 2 - 1) * 0.9", "h - 0.7", 0]], [0, 0, 0], "metal", ALL, count=2)]),
     # the bracket: a tie above, a strut below, the registration arm that keeps the wire in its place
     arm(0.022, ("ax", "hm + 0.12"), ("al_ + 0.12", "hm + 0.12")), arm(0.03, ("ax", "hw + 0.35"), ("al_ - 0.05", "hm + 0.1")), arm(0.02, ("ax + al_ * 0.2", "hw + 0.35 + (hm - hw - 0.25) * 0.2 / 0.93"), ("al_ + 0.45", "hw + 0.4"), lv=MID), arm(0.012, ("al_ + 0.42", "hw + 0.38"), ("al_", "hw + 0.014"), lv=MID),
     lathe(RIBS, ["px + dx * (form == 2 ? 0.03 : 0.13)", "i < " + NA + " ? hm + 0.12 : hw + 0.35", 0], "clay", MID, let=HOLD, count=f"2 * {NA}", turn=[0, 0, "-90 * dx"]),
     tube(0.009, [[0, 0, -0.68], [0, 0, 0.68]], [XA, "hm", 0], "bar_steel", ALL, count=NA), tube(0.009, [[0, 0, -0.68], [0, 0, 0.68]], [XA, "hw", 0], "copper", ALL, count=NA), box(0.03, 0.14, 0.05, [XA, "hm - 0.012", 0], "bar_steel", NEAR, count=NA),
     on("weights", [cyl(0.15, 0.07, ["pw0", "1.1 + 0.078 * i", 0.34], "stone", MID, count=10, round=0.008), cyl(0.15, 0.78, ["pw0", 1.1, 0.34], "stone", FAR), tube(0.012, [["pw0", 1.02, 0.34], ["pw0", "hm - 0.5", 0.34]], [0, 0, 0], "bar_steel", MID), cyl(0.18, 0.05, ["pw0", "hm - 0.525", 0.34], "metal", MID, turn=[0, 0, 90], round=0.006), box(0.06, 0.08, 0.2, ["pw0 + 0.06", "hm - 0.54", 0.23], "metal", MID), bar(0.012, [["pw0 + 0.2 * (i * 2 - 1)", 0.9, 0.34], ["pw0 + 0.2 * (i * 2 - 1)", 2.6, 0.34]], [0, 0, 0], "metal", NEAR, count=2), box(0.44, 0.03, 0.22, ["pw0", "i == 0 ? 0.88 : 2.6", 0.24], "metal", NEAR, count=2)]),
     box(0.22, 0.16, 0.004, ["pw0", 2.75, 0.142], "sign_white", MID, round=0.001), text("12", 0.08, ["pw0", 2.79, 0.145], "sign_black"), box(0.2, 0.2, 0.004, ["pw0", 2.05, "weights ? -0.142 : 0.142"], "sign_yellow", MID, round=0.001), prism(0.003, [[-0.01, -0.07], [0.012, 0.005], [-0.004, 0.0], [0.014, 0.07], [-0.022, -0.01], [-0.004, -0.008]], ["pw0", 2.15, "weights ? -0.1445 : 0.1445"], "sign_black", NEAR)],
    dict(w="form == 0 ? reach + 1.75 : form == 1 ? 2 * reach + 1.4 : 2 * reach + 4.9", hm="min(h - 0.35, hw + 1.25)", al_="form == 2 ? 0.9 : reach", ax="form == 2 ? 0.38 : 0.48", nl="max(6, round((h - 0.5) / 0.45))", sh="(h - 0.5) / nl", np="2 * ceil((2 + reach) / 0.8)", pw="(4 + 2 * reach) / np", pw0="form == 0 ? -w / 2 + 0.45 : form == 1 ? 0 : -2 - reach"), place="ground", fixed="z", loose=True, over=0.04, facts=[fact("tracks", "Vias atendidas", "Tracks served", NA)])

if __name__ == "__main__":
    save(track, double, paved, sleeper, third, mono, wire, pole)
