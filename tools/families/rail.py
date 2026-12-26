"""city.rail: tracks and what stands beside them. A track follows its path along x; +z is where a signal is read from. Usage: python tools/families/rail.py
Rails, ballast and beams stop `cc` short of a corner or an end: the corner bends them, the end carries them on. Heights are told to the top of the rail."""
from parts import *
from transit import text

M = "Market sizes: "
GAUGES = "metre gauge of 1.00 m, standard of 1.435 m and broad of 1.60 m (all three are used in Brazil), measured between the inner faces of the rail heads; "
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


PLAIN = [[-0.05, 0], [0.05, 0], [0.035, "rh"], [-0.035, "rh"]]  # a rail from far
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
    return together(swept(rail_line(), y, "rail_rust", MID, z, count=2), swept(PLAIN, y, "rail_rust", FAR, z, count=2), swept([[-0.025, 0], [0.025, 0], [0.025, 0.0012], [-0.025, 0.0012]], v(y, "rh"), "rail_head", ALL, z, count=2))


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
track = recipe("track", "Track", M + GAUGES + "sleeper of 2.00 to 2.80 m by 24 x 17 cm every 54 to 60 cm, rail 14 to 17 cm high, ballast of 25 to 30 cm under the sleeper with a shoulder of 28 cm, fishplates of 60 cm with four bolts at every 12 m rail length", ["len", "h", "2 * bf"],
    [H(0.55, 0.45, 1), GAUGE(), HEAD, KIND(), PITCH(), switch("joint", "Emendas com talas", "Bolted joints", True), only("kind == 1", STONE("concrete_fair", "Concreto", "Concrete")), WOOD()],
    [st, fishplates(f"{LS} * ((k + 0.5) / max(1, round(len / 12)) - 0.5)", n="max(1, round(len / 12))", when="joint"), stones("2 * bt", "yb")],
    dict(**RAIL_LET, cc="pitch"), corner=co, end=en, loose=True, over=0.05, facts=[fact("sleepers", "Dormentes no trecho", "Sleepers in the run", "round(len / pitch)"), fact("gauge_m", "Bitola", "Gauge", "g", "m")])

# ------------------------------------------------------------------ two tracks and the drain between them
two_beds = swept([["-bw", 0], ["bw", 0], ["bw - yb * 1.3", "yb", 0.06], [0.32, "yb", 0.03], [0.28, "yb - 0.05"], [-0.28, "yb - 0.05"], [-0.32, "yb", 0.03], ["-bw + yb * 1.3", "yb", 0.06]], 0, "ballast")
drain = together(*[swept([[-0.05, 0], [0.05, 0], [0.05, 0.14, 0.008], [-0.05, 0.14, 0.008]], "yb - 0.06", "stone", ALL, z) for z in ("-0.21", "0.21")], swept([[-0.16, 0], [0.16, 0], [0.16, 0.05], [-0.16, 0.05]], "yb + 0.02", "stone", [1, 2]), ([], swept([[-0.16, 0], [0.16, 0], [0.16, 0.05], [-0.16, 0.05]], "yb + 0.02", "stone", NEAR)[1] + [box(0.012, 0.0015, 0.32, ["-cc", "yb + 0.07", 0], "shadow_gap", NEAR, hide="bottom")], []),
                 spread(lambda c, l, x, z, a: [box("pl - 0.012" if x.startswith("-max") else 0.588, 0.05, 0.32, [x, "yb + 0.02", z], "stone", NEAR, let=dict(k="i", **l), count=c, round=0.005, joined=True) if a == "0" else box(0.012, 0.0015, 0.32, [x.replace("(k + 0.5)", "(k + 1)"), "yb + 0.07", z], "shadow_gap", NEAR, let={**dict(k="i", **l), "tt": "(k + 1) / max(1, kn) * turn"}, count=c, turn=[0, a, 0], hide="bottom"), box(0.11, 0.002, 0.03, [x, "yb + 0.07", z], "shadow_gap", NEAR, let=dict(k="i", **l), count=c, turn=[0, a, 0], hide="bottom")], "0.6", "4"))
st, co, en = together(two_beds, drain, *[together(rails(z), spread(lambda c, l, x, z0, a, z=z: ties(c, l, x, z0, a, zc=z, most=240), per="4")) for z in ("-dist / 2", "dist / 2")])
double = recipe("track_double", "Double track", M + GAUGES + "track centres of 3.60 to 4.50 m, concrete channel of 50 cm with covers of 60 cm between the tracks, sleeper every 60 cm, single ballast bed with a 1:1.3 slope", ["len", "h", "2 * bw"],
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
paved = recipe("track_paved", "Street track", M + GAUGES + "grooved rail of 18 cm with a 36 mm groove, embedded in a concrete slab, strip of 2.60 to 3.40 m with a kerb of 15 cm, top at street level or up to 20 cm above, rubber joints on both sides of the rail", ["len", "h", "wd"],
    [H(0.12, 0.02, 0.2, "Altura acima da rua", "Height above the street"), GAUGE("standard"), length("wide", "Largura da faixa", "Lane width", 3, 2.6, 3.6, step=0.05), choice("paving", "Piso entre os trilhos", "Surface between the rails", "sett", ("asphalt", "Asfalto", "Asphalt"), ("sett", "Bloquete ou paralelepípedo", "Setts"), ("grass", "Grama", "Grass"), ("plain", "Concreto liso", "Plain concrete")), stuff("block", "Bloquete", "Setts", "cobble", "paving stone", "paving == 1"), STONE(), stuff("kerb_m", "Meio-fio", "Kerb", "granite_grey", "stone")],
    [st, box(0.02, 0.0022, "2 * ri - 0.03", ["-len / 2 + len * (i + 0.5) / max(1, round(len / 4))", "h - 0.005", 0], "shadow_gap", NEAR, count="paving == 3 ? min(200, max(1, round(len / 4))) : 0", hide="bottom"), box(0.4, 0.004, 0.12, [f"{LS} * ((floor(i / 2) + 0.5) / max(1, round(len / 15)) - 0.5)", "h - 0.007", f"{sx} * (ri - 0.09)"], "iron_black", MID, count="min(100, 2 * max(1, round(len / 15)))", hide="bottom"), box(0.014, 0.0012, 0.09, [f"{LS} * ((floor(i / 20) + 0.5) / max(1, round(len / 15)) - 0.5) - 0.17 + 0.0378 * (floor(i / 2) % 10)", "h - 0.003", f"{sx} * (ri - 0.09)"], "shadow_gap", NEAR, count="min(400, 20 * max(1, round(len / 15)))", hide="bottom")],
    dict(**GAUGE_LET, wd="max(wide, g + 1.3)", kb="0.15", ri="rz - 0.062 - 0.018", ro="rz + 0.062 + 0.018", cc="0.6"), corner=co, end=en, below=0.2, loose=True, over=0.06, facts=[fact("gauge_m", "Bitola", "Gauge", "g", "m")])

# ------------------------------------------------------------------ sleepers alone
def laid(count, let, x, z, yaw):
    made = ties(count, let, x, z, yaw, y="th")
    return on("lay == 1", made[:4] + on("plates", made[4:]))


st, co, en = spread(laid)
heap = ties("lay * nx", dict(q="floor(k / nx)"), "-ll / 2 + ll / nx * (k % nx + 0.5)", "0", "0", y="th")[:4]
sleeper = recipe("sleeper", "Sleepers", M + GAUGES + "wooden sleeper of 24 x 17 cm, concrete monobloc of 26 x 20 cm and steel trough of 26 cm, 2.00 m long on metre gauge and 2.60 to 2.75 m on the others, every 54 to 60 cm; when stacked, layers every 30 cm with battens of 5 cm between them", ["len", "h", "sl"],
    [length("h", "Altura (acima de 40 cm, em pilha)", "Height (above 40 cm, stacked)", 0.2, 0.2, 1.8, "y"), GAUGE(), KIND(), only("h < 0.4", PITCH()), switch("plates", "Placas de apoio", "Base plates", True, when="h < 0.4"), only("kind == 1", STONE()), WOOD()],
    [st, on("lay > 1", [{**p, "at": [p["at"][0], f"{p['at'][1]} + (th + 0.05) * q", p["at"][2]]} for p in heap]), box("ll - 0.06", 0.05, 0.07, [0, "0.0002 + (th + 0.05) * (floor(i / 2) + 1) - 0.05", f"{sx} * sl * 0.3"], "pine", ALL, count="2 * (lay - 1)", round=0.003, grain="x")],
    dict(**GAUGE_LET, th="kind == 0 ? 0.17 : kind == 1 ? 0.2 : 0.1", lay="h < 0.4 ? 1 : max(2, floor((h + 0.05) / (th + 0.05)))", ll="max(0.4, len - 1)", nx="max(1, round(ll / 0.3))", cc="pitch"), corner=co, end=en, loose=True, over=0.06,
    facts=[fact("pieces", "Dormentes no trecho", "Sleepers in the run", "lay > 1 ? lay * nx : round(len / pitch)")])


# ------------------------------------------------------------------ third rail and monorail
NB = "max(1, round(len / bay))"
at_bay = "-len / 2 + len / nb * ({} + 0.5)"
HOOD = [[-0.1, 0], [-0.088, 0], [-0.088, 0.05], [0.088, 0.05], [0.088, 0], [0.1, 0], [0.1, 0.062, 0.01], [-0.1, 0.062, 0.01]]
third_line = [[-0.05, 0], [0.05, 0], [0.05, 0.012], [0.012, 0.022], [0.012, 0.058], [0.04, 0.07], [0.04, 0.1, 0.004], [-0.04, 0.1, 0.004], [-0.04, 0.07], [-0.012, 0.058], [-0.012, 0.022], [-0.05, 0.012]]
st, co, _ = together(swept(third_line, "yr", "conductor"), tuple(on("cover", q) for q in swept(HOOD, "yr + 0.115", "hood")))
third = recipe("third_rail", "Third rail", M + "contact rail of steel or of aluminium with a steel cap, 10 cm high, 750 V direct current, top 15 to 20 cm above the running rail, insulators every 1.50 to 3.00 m, protective cover of 20 cm and ramp at the ends for the train's shoe", ["len", "h", "0.3"],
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
    return [box(2, 0.3, 2, [x, 0, 0], "stone", ALL, turn=[0, yaw, 0], round=0.02, **kw()), box("cs", "hc", "cs + 0.1", [x, 0.3, 0], "stone", ALL, turn=[0, yaw, 0], when="shaft == 0", round=0.02, hide="top bottom", **kw()), cyl("cs * 0.56", "hc", [x, 0.3, 0], "stone", ALL, when="shaft == 1", hide="top bottom", **kw()),
            prism(1.12, [[-0.56, 0], [0.56, 0], ["zh", 0.7], ["zh", 1.05, 0.02], ["-zh", 1.05, 0.02], ["-zh", 0.7]], [x, "0.3 + hc", 0], "stone", ALL, turn=[0, f"-90 + {yaw}", 0], **kw()), box(0.5, 0.06, 0.5, [X, "h - bd - 0.06", Z], "bar_steel", MID, let=dict(k="floor(i / ways)"), count=f"({count}) * ways", turn=[0, yaw, 0])]


HALF_BEAM = [[0.3, 0], ["bw / 2", 0.12], ["bw / 2", 0.4], ["bw / 2 - 0.09", 0.52], ["bw / 2 - 0.09", "bd - 0.5"], ["bw / 2", "bd - 0.38"], ["bw / 2", "bd", 0.02]]
BEAM = HALF_BEAM + [[f"-({q[0]})", *q[1:]] for q in HALF_BEAM[::-1]]
beams = together(swept(BEAM, "h - bd", "stone", ALL, "(ways == 1 ? 0 : (i * 2 - 1) * dist / 2)", count="ways"), *[swept([[-0.03, 0], [0.03, 0], [0.03, t], [-0.03, t]], f"h - bd * {r}", m, MID, f"(ways == 1 ? 0 : (floor(i / 2) * 2 - 1) * dist / 2) + {sx} * (bw / 2 - 0.05)", count="ways * 2") for r, m, t in ((0.52, "bar_steel", 0.12), (0.62, "safety_red", 0.07))])
joint_at = lambda x, n: box(0.12, 0.012, "bw - 0.06", [x, "h - 0.004", "(ways == 1 ? 0 : (i % ways * 2 - 1) * dist / 2)"], "galvanised", MID, let=dict(k="floor(i / ways)"), count=f"({n}) * ways", round=0.002, hide="bottom")
st, co, en = beams
mono = recipe("monorail_beam", "Monorail beam", M + "prestressed concrete beam 69 to 85 cm wide by 1.50 to 2.20 m high, spans of 20 to 30 m on the line (here up to 10 m, where the route is divided), centre lines of the two tracks every 3.70 to 4.60 m, power rails on the sides of the beam, track 5 to 15 m above the ground", ["len", "h", "max(2 * zh, 2)"],
    [H(6.5, 4.5, 15, "Altura da pista", "Height of the running surface"), length("bay", "Vão entre pilares", "Span between columns", 10, 4, 10, step=0.5), count("ways", "Vigas", "Beams", 2, 1, 2), length("dist", "Distância entre as vigas", "Beam centres", 3.7, 3.2, 5, step=0.05, when="ways == 2"), length("bw", "Largura da viga", "Beam width", 0.8, 0.69, 0.9), length("bd", "Altura da viga", "Beam depth", 1.7, 1.4, 2.2), choice("shaft", "Pilar", "Column", "square", ("square", "Quadrado", "Square"), ("round", "Redondo", "Round")), STONE()],
    [st, column("-len / 2 + len / nb * (k + 1)", "nb - 1"), joint_at("(k % 2 == 0 ? -1 : 1) * (len / 2 - cc)", "2"), joint_at("-len / 2 + len / nb * (k + 1)", "nb - 1")],
    dict(cc="1.2", nb=NB, cs="0.7 + 0.03 * bay", hc="h - bd - 0.06 - 1.05 - 0.3", zh="ways == 2 ? dist / 2 + 0.5 : 0.75"), corner=[co, column("0", yaw="turn / 2")], end=[en, column("-1.02"), joint_at("-1.02", "1")], loose=True, over=0.02, facts=[fact("columns", "Pilares no meio", "Columns between", "nb - 1"), fact("span_m", "Vão real", "Actual span", "len / nb", "m")])

# ------------------------------------------------------------------ the wires over the track
RIBS = [[0, 0], [0.02, 0], [0.02, 0.03], *[q for k in range(6) for q in ([0.022, 0.04 + 0.05 * k], [0.058, 0.055 + 0.05 * k], [0.022, 0.075 + 0.05 * k])], [0.02, 0.36], [0, 0.36]]
CLAY = "ceramic_terracotta"


def spans(x, count="1", yaw="0"):
    """A pair of poles, what goes from one to the other and what holds the two wires in the middle. x may use k."""
    at = lambda z, y: (lambda q: [q[0], y, q[1]])(about(x, z, yaw))
    t, one, two_ = [0, yaw, 0], dict(let=dict(k="i"), count=count), dict(let=dict(k="floor(i / 2)"), count=f"({count}) * 2")
    side = f"{sx} * pz"
    return [cyl("0.09 + 0.002 * bay", "tall", at(side, 0), "metal", ALL, top=0.07, hide="bottom", **two_), box(0.5, 0.12, 0.5, at(side, 0), "stone", ALL, turn=t, round=0.012, **two_), cyl(0.17, 0.02, at(side, 0.12), "metal", MID, **two_), cyl(0.085, 0.05, at(side, "tall"), "metal", NEAR, round=0.015, **two_), box(0.12, 0.4, 0.05, at(f"{sx} * (pz - 0.12)", 0.8), "metal", NEAR, turn=t, round=0.004, **two_),
            on("cross == 0", [tube(0.008, [[0, 0, "-pz"], [0, 0, "pz"]], [x, "h + 0.12", 0], "bar_steel", ALL, turn=t, **one), tube(0.008, [[0, 0.5, "-pz"], [0, 0, 0], [0, 0.5, "pz"]], [x, "hm + 0.02", 0], "bar_steel", ALL, turn=t, when="droppers", **one), lathe(RIBS, at(f"{sx} * (pz - 0.4)", "h + 0.12"), CLAY, MID, turn=[f"{sx} * -90", yaw, 0], **two_), box(0.024, 0.13, 0.03, [x, "h + 0.005", 0], "bar_steel", MID, turn=t, **one)]),
            on("cross == 1", [box(0.14, 0.14, "2 * pz", [x, "hm + 0.42", 0], "metal", ALL, turn=t, round=0.004, **one), bar(0.03, [[0, -0.6, f"{sx} * (pz - 0.05)"], [0, 0.42, f"{sx} * (pz - 1.05)"]], [x, "hm", 0], "metal", ALL, turn=t, **two_), lathe(RIBS, [x, "hm + 0.06", 0], CLAY, MID, **one), cyl(0.05, 0.36, [x, "hm + 0.06", 0], CLAY, FAR, hide="top bottom", **one), box(0.03, 0.08, 0.03, [x, "hm - 0.01", 0], "bar_steel", MID, turn=t, **one), tube(0.015, [[0, "hm + 0.42 - h", 0.7], [0, 0.3, 0.7], [0, 0.015, 0]], [x, "h", 0], "metal", MID, turn=t, bend=0.1, **one)])]


SAG = lambda t: f"0.3 * {4 * t * (1 - t):.4f} * min(1, span / 20)"
wire = recipe("catenary_wire", "Overhead line", M + "contact wire 5.00 to 6.00 m above the rail, messenger wire 1.00 to 1.40 m above it, droppers every 4 to 6 m, spans of 20 to 40 m on the line and of up to 10 m here, where the route is divided; tram and urban train with poles on both sides and a cross-span wire or beam, insulators of 36 cm", ["len", "tall", "2 * pz + 0.5"],
    [H(5.5, 4.6, 6.5, "Altura do fio de contato", "Height of the contact wire"), length("bay", "Vão entre postes", "Pole spacing", 10, 4, 10, step=0.5), length("wide", "Distância entre os postes de um par", "Between the poles of a pair", 6.4, 4.5, 14, step=0.1), choice("cross", "Apoio dos fios", "Support", "wire", ("wire", "Cabo transversal", "Span wire"), ("beam", "Viga", "Beam")), switch("droppers", "Cabo mensageiro e pendurais", "Messenger wire and droppers", True), METAL("graphite", "Postes", "Poles"), STONE(pt="Bases", en="Footings")],
    [tube(0.012, [["-len / 2", 0, 0], ["len / 2", 0, 0]], [0, "h", 0], "copper", ALL), spans("-len / 2 + span * (k + 1)", "nb - 1"),
     on("droppers", [tube(0.011, [[f"span * {t / 8 - 0.5}", f"-({SAG(t / 8)})", 0] for t in range(9)], ["-len / 2 + span * (i + 0.5)", "hm", 0], "bar_steel", ALL, count="nb"), bar(0.004, [[0, 0, 0], [0, "hm - h - 0.3 * 4 * t * (1 - t) * min(1, span / 20)", 0]], ["-len / 2 + span * (floor(i / nd) + t)", "h", 0], "bar_steel", MID, let=dict(t="(i % nd + 0.5) / nd"), count="min(300, nb * nd)"), box(0.02, 0.03, 0.026, ["-len / 2 + span * (floor(i / nd) + (i % nd + 0.5) / nd)", "h - 0.004", 0], "bar_steel", NEAR, count="min(300, nb * nd)")])],
    dict(nb=NB, span="len / nb", nd="max(2, round(span / 4))", hm="h + 1.15", pz="wide / 2", tall="cross == 0 ? hm + 0.75 : hm + 0.7"), corner=spans("0", yaw="turn / 2"), end=spans("-0.3"), loose=True, over=0.06, facts=[fact("pairs", "Pares de postes no meio", "Pole pairs between", "nb - 1"), fact("span_m", "Vão real", "Actual span", "span", "m")])

# ------------------------------------------------------------------ the pole beside a railway
XA = "(form == 0 ? w / 2 - 1.3 : (i * 2 - 1) * (form == 1 ? reach : 2))"  # the middle of each track
XP = lambda k="i": f"(form == 0 ? pw0 : form == 1 ? 0 : ({k} * 2 - 1) * (2 + reach))"  # pole k
NA, NP = "(form == 0 ? 1 : 2)", "(form == 2 ? 2 : 1)"
HOLD = dict(k="i % (form == 0 ? 1 : 2)", px="form == 0 ? pw0 : form == 1 ? 0 : (k * 2 - 1) * 2.9", dx="form == 0 ? 1 : form == 1 ? k * 2 - 1 : 1 - k * 2")  # where a bracket starts and to which side it goes
arm = lambda r, a, b, m="metal", lv=ALL: tube(r, [[f"px + dx * ({a[0]})", a[1], 0], [f"px + dx * ({b[0]})", b[1], 0]], [0, 0, 0], m, lv, let=HOLD, count=NA)
COL = dict(px=XP())
pole = recipe("catenary_pole", "Catenary pole", M + "pole of 7.50 to 9.50 m at 2.50-3.20 m from the track centre line, H-section of 25 cm, lattice or tubular, contact wire at 5.00-6.20 m, messenger wire 1.20 m above, cantilever with tie rod and insulators, counterweights of 8 to 12 discs that keep the wire taut, concrete base of 90 cm", ["w", "h", "1.4"],
    [length("reach", "Distância do poste ao eixo da via", "Pole to the middle of the track", 2.9, 2.3, 4.5, "x"), H(8.4, 7.4, 11, "Altura do poste", "Pole height"), length("hw", "Altura do fio de contato", "Height of the contact wire", 5.5, 4.8, 6, step=0.05), choice("form", "Tipo", "Kind", "single", ("single", "Para uma via", "One track"), ("centre", "Entre duas vias", "Between two tracks"), ("portal", "Pórtico de duas vias", "Portal over two tracks")), choice("mast", "Poste", "Mast", "h", ("h", "Perfil H", "H section"), ("lattice", "Treliçado", "Lattice"), ("round", "Tubular", "Tubular")), switch("weights", "Contrapesos", "Tension weights", True), METAL("galvanised", "Aço", "Steel"), stuff("clay", "Isoladores", "Insulators", CLAY, "ceramic glass"), STONE(pt="Base", en="Footing")],
    [box(0.9, 0.35, 0.9, ["px", 0, 0], "stone", ALL, let=COL, count=NP, round=0.02), box(0.42, 0.024, 0.42, ["px", 0.35, 0], "metal", MID, let=COL, count=NP), cyl(0.014, 0.07, ["px + (q % 2 * 2 - 1) * 0.17", 0.374, "(floor(q / 2) * 2 - 1) * 0.17"], "bar_steel", NEAR, let=dict(q="i % 4", px=XP("floor(i / 4)")), count=f"4 * {NP}"),
     on("mast == 0", [box(0.018, "h - 0.374", 0.25, ["px + (i % 2 * 2 - 1) * 0.116", 0.374, 0], "metal", ALL, let=dict(px=XP("floor(i / 2)")), count=f"2 * {NP}", hide="bottom", grain="y"), box(0.215, "h - 0.374", 0.014, ["px", 0.374, 0], "metal", ALL, let=COL, count=NP, hide="bottom left right", grain="y")]),
     on("mast == 1", [box(0.05, "h - 0.374", 0.05, ["px + (q % 2 * 2 - 1) * 0.125", 0.374, "(floor(q / 2) * 2 - 1) * 0.125"], "metal", ALL, let=dict(q="i % 4", px=XP("floor(i / 4)")), count=f"4 * {NP}", hide="bottom", grain="y"), bar(0.012, [["zig * 0.11", 0, 0], ["-zig * 0.11", "sh", 0]], ["px", "0.42 + sh * r", "(q % 2 * 2 - 1) * 0.135"], "metal", MID, let=dict(q="i % 2", r="floor(i / 2) % nl", px=XP("floor(i / 2 / nl)"), zig="r % 2 * 2 - 1"), count=f"2 * nl * {NP}"), bar(0.012, [[0, 0, "zig * 0.11"], [0, "sh", "-zig * 0.11"]], ["px + (q % 2 * 2 - 1) * 0.135", "0.42 + sh * r", 0], "metal", MID, let=dict(q="i % 2", r="floor(i / 2) % nl", px=XP("floor(i / 2 / nl)"), zig="r % 2 * 2 - 1"), count=f"2 * nl * {NP}"), box(0.24, "h - 0.42", 0.006, ["px", 0.4, 0], "screen_mesh", FAR, let=COL, count=NP, hide="top bottom left right")]),
     on("mast == 2", [cyl(0.15, "h - 0.374", ["px", 0.374, 0], "metal", ALL, top=0.095, let=COL, count=NP, hide="bottom")]), box(0.34, 0.03, 0.34, ["px", "h", 0], "metal", MID, let=COL, count=NP, round=0.004),
     on("form == 2", [bar(0.045, [["-2 - reach", 0, 0], ["2 + reach", 0, 0]], [0, "h - 0.12 - 0.6 * i", 0], "metal", ALL, count=2), bar(0.02, [["-pw / 2 * zg", 0, 0], ["pw / 2 * zg", 0.6, 0]], ["(i + 0.5 - np / 2) * pw", "h - 0.72", 0], "metal", ALL, let=dict(zg="i % 2 * 2 - 1"), count="np"), tube(0.035, [["(i * 2 - 1) * 2 + (i * 2 - 1) * 0.9", "hw + 0.25", 0], ["(i * 2 - 1) * 2 + (i * 2 - 1) * 0.9", "h - 0.7", 0]], [0, 0, 0], "metal", ALL, count=2)]),
     # the bracket: a tie above, a strut below, the registration arm that keeps the wire in its place
     arm(0.022, ("ax", "hm + 0.12"), ("al_ + 0.12", "hm + 0.12")), arm(0.03, ("ax", "hw + 0.35"), ("al_ - 0.05", "hm + 0.1")), arm(0.02, ("ax + (al_ - 0.05 - ax) * 0.25", "hw + 0.35 + (hm - hw - 0.25) * 0.25"), ("al_ + 0.45", "hw + 0.4"), lv=MID), arm(0.012, ("al_ + 0.42", "hw + 0.38"), ("al_", "hw + 0.014"), lv=MID),
     lathe(RIBS, ["px + dx * (form == 2 ? 0.03 : 0.13)", "i < " + NA + " ? hm + 0.12 : hw + 0.35", 0], "clay", MID, let=HOLD, count=f"2 * {NA}", turn=[0, 0, "-90 * dx"]),
     tube(0.009, [[0, 0, -0.68], [0, 0, 0.68]], [XA, "hm", 0], "bar_steel", ALL, count=NA), tube(0.009, [[0, 0, -0.68], [0, 0, 0.68]], [XA, "hw", 0], "copper", ALL, count=NA), box(0.03, 0.14, 0.05, [XA, "hm - 0.012", 0], "bar_steel", NEAR, count=NA),
     on("weights", [cyl(0.15, 0.07, ["pw0", "1.1 + 0.078 * i", 0.34], "stone", MID, count=10, round=0.008), cyl(0.15, 0.78, ["pw0", 1.1, 0.34], "stone", FAR), tube(0.012, [["pw0", 1.02, 0.34], ["pw0", "hm - 0.5", 0.34]], [0, 0, 0], "bar_steel", MID), cyl(0.18, 0.05, ["pw0", "hm - 0.525", 0.34], "metal", MID, turn=[0, 0, 90], round=0.006), box(0.06, 0.08, 0.2, ["pw0 + 0.06", "hm - 0.54", 0.23], "metal", MID), bar(0.012, [["pw0 + 0.2 * (i * 2 - 1)", 0.9, 0.34], ["pw0 + 0.2 * (i * 2 - 1)", 2.6, 0.34]], [0, 0, 0], "metal", NEAR, count=2), box(0.44, 0.03, 0.22, ["pw0", "i == 0 ? 0.88 : 2.6", 0.24], "metal", NEAR, count=2)]),
     box(0.22, 0.16, 0.004, ["pw0", 2.75, 0.142], "sign_white", MID, round=0.001), text("12", 0.08, ["pw0", 2.79, 0.145], "sign_black"), box(0.2, 0.2, 0.004, ["pw0", 2.05, "weights ? -0.142 : 0.142"], "sign_yellow", MID, round=0.001), prism(0.003, [[-0.01, -0.07], [0.012, 0.005], [-0.004, 0.0], [0.014, 0.07], [-0.022, -0.01], [-0.004, -0.008]], ["pw0", 2.15, "weights ? -0.1445 : 0.1445"], "sign_black", NEAR)],
    dict(w="form == 0 ? reach + 1.75 : form == 1 ? 2 * reach + 1.4 : 2 * reach + 4.9", hm="min(h - 0.35, hw + 1.25)", al_="form == 2 ? 0.9 : reach", ax="form == 2 ? 0.38 : 0.48", nl="max(6, round((h - 0.5) / 0.45))", sh="(h - 0.5) / nl", np="2 * ceil((2 + reach) / 0.8)", pw="(4 + 2 * reach) / np", pw0="form == 0 ? -w / 2 + 0.45 : form == 1 ? 0 : -2 - reach"), place="ground", fixed="z", loose=True, over=0.04, facts=[fact("tracks", "Vias atendidas", "Tracks served", NA)])

# ------------------------------------------------------------------ points: the toe is x = 0, the track leaves to the side `s`
off = lambda x: f"(({x}) < 0 ? 0 : ({x}) < xf ? ({x}) * ({x}) / (2 * rr) : g + (({x}) - xf) / nf)"
Zs = lambda z: f"zs + s * ({z})"


def line_on(path, outline=None, **k):
    """A rail along points (x from the toe, z), with its bright running face."""
    way = [[f"xt + {x}", 0, Zs(z)] for x, z in path]
    thin = way[:-1:4] + way[-1:]
    return [part("tube", "rail_rust", MID, [0, "h - rh", 0], points=rail_line(), path=way, joined=True, **k), part("tube", "rail_rust", FAR, [0, "h - rh", 0], points=PLAIN, path=thin, **k), *[part("tube", "rail_head", lv, [0, "h", 0], points=[[-0.025, 0], [0.025, 0], [0.025, 0.0012], [-0.025, 0.0012]], path=q, **k) for q, lv in ((way, MID), (thin, FAR))]]


def plan(points, tall, at, m, lv=ALL, **k):
    """A shape seen from above, (x, z) with z growing to the side of the leaving track, for either hand."""
    both = [[[x, f"-s * ({z})"] for x, z in q] for q in (points[::-1], points)]
    turn = k.pop("yaw", "0")
    return [part("prism", m, lv, [at[0], f"{at[1]} + ({tall}) / 2", at[2]], size=[tall], points=q, turn=[-90, turn, 0], when=f"hand == {n}", **k) for n, q in enumerate(both)]


curve = lambda a, b, z, n=8: [(f"{v(a)} + ({v(b)} - ({v(a)})) * {k / n:.4f}", f"{z} + {off(f'{v(a)} + ({v(b)} - ({v(a)})) * {k / n:.4f}')}") for k in range(n + 1)]
BLADE = lambda z: [("-lb", f"{z} + 0.004"), ("-lb / 2", f"{z} + 0.018"), (0, f"{z} + 0.069"), (0, f"{z} + 0.001"), ("-lb", f"{z} + 0.001")]
END_X = "(xf + 3.2)"
switch_ = recipe("switch_track", "Turnout", M + GAUGES + "crossing angle of 1:6 to 1:14 (the length grows with it), switch blades of 4 to 8 m that move 11 cm at the tip, frog with flangeways of 45 mm, check rails of 3.20 m, sleepers of 2.00 to 4.50 m", ["w", "ys + 1.6", "deep"],
    [W(22, 17, 38), H(0.55, 0.45, 1), GAUGE(), HEAD, choice("hand", "Sai para", "Leaves to the", "right", ("left", "A esquerda", "Left"), ("right", "A direita", "Right")), choice("kind", "Dormente", "Sleeper", "wood", ("wood", "Madeira", "Timber"), ("concrete", "Concreto", "Concrete")), PITCH(), WOOD(), only("kind == 1", STONE()), METAL("graphite", "Máquina de chave", "Switch stand")],
    [profile(BED(), "w", [0, 0, "zs"], "ballast", ALL, joined=True),{**profile([[a, f"{b} - 0.004 - 0.001 * i" if b == "yb" else b, *c] for a, b, *c in BED()], "(xb - xa) / cos(sl_) + 0.12", ["xt + (xa + xb) / 2", 0, Zs("(oa + ob) / 2")], "ballast", ALL, let=dict(xa="1 + (xf + 2.14) * i / 4", xb="1 + (xf + 2.14) * (i + 1) / 4", oa=off("xa"), ob=off("xb"), sl_="atan2(ob - oa, xb - xa)"), count=4, joined=True), "turn": [0, "-90 - s * sl_", 0]},
     *[box(0.24, 0.18, "sl + o", ["xt + x_", "ys - 0.18", Zs("o / 2")], ["wood", "stone"], lv, let=dict(x_="-1.2 + w / ns * (i + 0.5)", o=off("x_")), count="ns", pick="kind", round=0.01, hide=hide, grain="z") for lv, hide in ((MID, "bottom"), (FAR, "bottom left right"))],
     box(0.17, 0.02, 0.32, ["xt + x_", "ys", Zs("j == 0 ? -rz : j == 1 ? rz + o : j == 2 ? rz : o - rz")], "rail_rust", MID, let=dict(j="i % 4", x_="-1.2 + w / ns * (floor(i / 4) + 0.5)", o=off("x_")), count="ns * 4", when="j < 2 || x_ > 0 && o > 0.2", hide="bottom"),
     cyl(0.016, 0.03, ["xt + x_ + 0.045", "ys + 0.02", Zs("j == 0 ? -rz - 0.11 : rz + o + 0.11")], "rail_rust", NEAR, let=dict(j="i % 2", x_="-1.2 + w / ns * (floor(i / 2) + 0.5)", o=off("x_")), count="ns * 2", hide="bottom"),
     line_on([("-1.2", "-rz"), (END_X, "-rz")]), line_on([("-1.2", "rz"), *curve("0", END_X, "rz", 9)]), line_on([("lb + 0.01", "rz"), ("xf - 0.3", "rz"), ("xf + 0.9", "g / 2 + 0.08 + 0.9 / nf"), ("xf + 1.2", "g / 2 + 0.12 + 1.2 / nf")]), line_on([*curve("lb + 0.01", "xf - 0.3", "-rz", 6), ("xf + 0.9", "g / 2 - 0.08"), ("xf + 1.2", "g / 2 - 0.12")]),
     line_on([("xf + lw", "rz"), (END_X, "rz")]), line_on([("xf + lw", f"-rz + {off('xf + lw')}"), (END_X, f"-rz + {off(END_X)}")]), line_on([("xf - 1.6", "-g / 2 + 0.13"), ("xf - 1.25", "-g / 2 + 0.08"), ("xf + 1.25", "-g / 2 + 0.08"), ("xf + 1.6", "-g / 2 + 0.13")]), line_on([(f"xf + {a}", f"g / 2 - {b} + {off(f'xf + {a}')}") for a, b in ((-1.6, 0.13), (-1.25, 0.08), (0, 0.08), (1.25, 0.08), (1.6, 0.13))]),
     plan([(0, "g / 2"), ("lw", "g / 2"), ("lw", "g / 2 + 0.145"), (0, "g / 2 + 0.006")][::-1], "rh", ["xt + xf", "h - rh", "zs"], "bar_steel"), plan([("-0.7", "g / 2 - 0.2"), ("1.3", "g / 2 - 0.2"), ("1.3", "g / 2 + 0.36"), ("-0.7", "g / 2 + 0.12")][::-1], "0.03", ["xt + xf", "h - rh - 0.018", "zs"], "bar_steel", MID),
     [plan(q, tall, ["xt + lb", y, "zs"], m, yaw=yaw, moves="points") for q, yaw in ((BLADE("g / 2"), "0"), (BLADE("-g / 2"), "s * throw")) for tall, y, m in (("rh - 0.034", "h - rh + 0.03", "rail_rust"), (0.0012, "h - 0.004", "rail_head"))],
     box(0.06, 0.025, "g - 0.03", ["xt + (i == 0 ? 0.3 : lb * 0.45)", "h - rh + 0.028", Zs("0.05")], "bar_steel", MID, count=2, round=0.003, moves="points"),
     box(0.24, 0.17, 1.6, ["xt + 0.3 + 0.44 * (i * 2 - 1) * 0.5", "ys - 0.172", Zs("-rz - 1.45")], ["wood", "stone"], ALL, count=2, pick="kind", round=0.01, grain="z"), box(0.05, 0.03, 1.1, ["xt + 0.3", "ys + 0.006", Zs("-rz - 0.62")], "bar_steel", MID, round=0.003), box(0.7, 0.16, 0.42, ["xt + 0.3", "ys", Zs("-rz - 1.4")], "metal", ALL, round=0.011), box(0.5, 0.03, 0.3, ["xt + 0.3", "ys + 0.16", Zs("-rz - 1.4")], "metal", MID, round=0.006), cyl(0.026, 1.25, ["xt + 0.52", "ys + 0.16", Zs("-rz - 1.4")], "metal", ALL),
     box(0.02, 0.24, 0.24, ["xt + 0.52", "ys + 1.18", Zs("-rz - 1.4")], "sign_white", ALL, turn=[45, 0, 0], round=0.004), box(0.024, 0.1, 0.1, ["xt + 0.52", "ys + 1.25", Zs("-rz - 1.4")], "sign_black", MID, turn=[45, 0, 0]), box(0.13, 0.17, 0.13, ["xt + 0.52", "ys + 1.41", Zs("-rz - 1.4")], "sign_black", MID, round=0.008), *[turned_x(0.042, 0.14, "xt + 0.52", "ys + 1.495", Zs("-rz - 1.4"), "signal_green", MID)],
     tube(0.018, [["xt + 0.14", "ys + 0.2", Zs("-rz - 1.4")], ["xt - 0.42", "ys + 0.3", Zs("-rz - 1.4")]], [0, 0, 0], "metal", MID, moves="lever"), turned_z(0.11, 0.07, "xt - 0.47", "ys + 0.31", Zs("-rz - 1.4"), "sign_red", MID, moves="lever", round=0.01), turned_z(0.032, 0.1, "xt + 0.14", "ys + 0.2", Zs("-rz - 1.4"), "bar_steel", NEAR)],
    dict(**RAIL_LET, s="hand * 2 - 1", nf="(w - 4.4) / (2 * g)", xf="2 * g * nf", rr="xf * nf", lb="nf * sqrt(0.3 * g)", lw="0.145 * nf", xt="-w / 2 + 1.2", ns="min(60, round(w / pitch))", oe="g + 3.2 / nf", mz="max(bf, rz + 2.3)", deep="mz + oe + bf", zs="s * (mz - oe - bf) / 2", throw="atan2(0.11, lb)"),
    place="ground", fixed="z", moving=[dict(id="points", name=two("Agulhas", "Points"), kind="hinge", axis=[0, 1, 0], at=["xt + lb", 0, "zs"], open="-s * throw", seconds=1.6, say=dict(pt=["Desviar", "Voltar à reta"], en=["To the branch", "Straight on"])), dict(id="lever", name=two("Alavanca", "Lever"), kind="hinge", axis=[0, 0, 1], at=["xt + 0.14", "ys + 0.2", 0], open=-150, seconds=1.2, say=dict(pt=["Virar", "Voltar"], en=["Throw", "Back"]))],
    over=0.7, loose=True, anchors=[anchor("stand", "stand", ["xt + 0.1", 0, Zs("-rz - 2.1")], "hand == 0 ? 180 : 0")], facts=[fact("ratio_", "Abertura (1 para ...)", "Frog number (1 in ...)", "round(nf * 10) / 10"), fact("radius_m", "Raio da curva", "Radius of the curve", "round(rr)", "m")])

# ------------------------------------------------------------------ two tracks across each other: u along each track, `yaw` its direction
ROUND_ = lambda u, z, a: [f"({u}) * cos({a}) + ({z}) * sin({a})", f"({z}) * cos({a}) - ({u}) * sin({a})"]
SEG = dict(yaw="floor(i / 6) * ang", a="(floor(i / 3) % 2 * 2 - 1) * rz", c="i % 3", xs="(i < 6 ? -1 : 1) * a * cos(ang) / sin(ang)", ua="c == 0 ? -w / 2 : xs + (c == 1 ? -1 : 1) * rz / sin(ang) + mg", ub="c == 2 ? w / 2 : xs + (c == 0 ? -1 : 1) * rz / sin(ang) - mg")
seg = lambda points, y, m, lv, let, z, **k: profile(points, "max(0.05, ue - us)", [ROUND_("(us + ue) / 2", z, "yaw")[0], y, ROUND_("(us + ue) / 2", z, "yaw")[1]], m, lv, let={**SEG, **let}, count=12, joined=True, **k)
yawed = lambda p, a: {**p, "turn": [0, f"-90 + {a}", 0]}
QUAD = dict(sa="floor(i / 8) * 2 - 1", sb="floor(i / 4) % 2 * 2 - 1", p0="sa * (i % 2 == 0 ? 0.09 : -0.135) - 0.09", q0="sb * (floor(i / 2) % 2 == 0 ? 0.09 : -0.135) - 0.09")
quad = lambda p0, p1, q0, q1: [[f"(({q}) - ({p}) * cos(ang)) / sin(ang)", f"-({p})"] for q, p in ((q0, p1), (q1, p1), (q1, p0), (q0, p0))]
node = [f"(sb - sa * cos(ang)) * g / 2 / sin(ang)", "sa * g / 2"]
diamond = recipe("crossing_diamond", "Diamond crossing", M + GAUGES + "angle of 40 to 90 degrees, cast frogs with flangeways of 45 mm, check rails of 90 cm, long sleepers in the middle, in the direction of the bisector", ["max(w, w * cos(ang) + 2 * bf * sin(ang))", "h", "w * sin(ang) + 2 * bf * cos(ang)"],
    [W(10, 9, 24, "Comprimento de cada via", "Length of each track", at=["w / 2", "h", 0]), H(0.55, 0.45, 1), angle("ang", "Ângulo entre as vias", "Angle between the tracks", 60, 40, 90), GAUGE(), HEAD, PITCH(), WOOD("1", pt="Dormentes", en="Sleepers"), switch("checks", "Contratrilhos", "Check rails", True)],
    [yawed(profile([[a, f"{b} - 0.004 * i" if b == "yb" else b, *c] for a, b, *c in BED()], "w", [0, 0, 0], "ballast", ALL, count=2, joined=True), "i * ang"),
     box(0.24, 0.17, "sl", [ROUND_("u", 0, "yaw")[0], "ys - 0.17", ROUND_("u", 0, "yaw")[1]], "wood", ALL, let=dict(yaw="floor(i / (2 * na)) * ang", q="i % (2 * na)", u="(q % 2 * 2 - 1) * (uc + (w / 2 - uc) * (floor(q / 2) + 0.5) / na)"), count="4 * na", turn=[0, "yaw + 1.5 * (rand(i) - 0.5)", 0], round=0.01, hide="bottom", grain="z"),
     box(0.24, 0.17, "2 * abs(u) * tan(ang / 2) + (sl + 0.2) / cos(ang / 2)", [ROUND_("u", 0, "ang / 2")[0], "ys - 0.17", ROUND_("u", 0, "ang / 2")[1]], "wood", ALL, let=dict(u="uz * ((i + 0.5) / nm * 2 - 1)"), count="nm", turn=[0, "ang / 2", 0], round=0.01, hide="bottom", grain="z"),
     box(0.17, 0.02, 0.36, [ROUND_("u", "sd * rz", "yaw")[0], "ys", ROUND_("u", "sd * rz", "yaw")[1]], "rail_rust", MID, let=dict(yaw="floor(i / (4 * na)) * ang", sd="i % 2 * 2 - 1", q="floor(i / 2) % (2 * na)", u="(q % 2 * 2 - 1) * (uc + (w / 2 - uc) * (floor(q / 2) + 0.5) / na)"), count="8 * na", turn=[0, "yaw", 0], hide="bottom"),
     *[yawed(seg(line, "h - rh", "rail_rust", lv, dict(us="ua", ue="ub"), "a"), "yaw") for line, lv in ((rail_line(), MID), (PLAIN, FAR))], yawed(seg([[-0.025, 0], [0.025, 0], [0.025, 0.0012], [-0.025, 0.0012]], "h", "rail_head", ALL, dict(us="ua", ue="ub"), "a"), "yaw"), on("checks", [yawed(seg(rail_line(), "h - rh", "rail_rust", MID, dict(us="c == 0 ? ub - 0.9 : ua", ue="c == 2 ? ua + 0.9 : ub"), "a - (a > 0 ? 1 : -1) * 0.115"), "yaw")]),
     upright(quad("-0.225", "0.225", "-0.225", "0.225"), "rh - 0.045", [f"(({'floor(i / 2) * 2 - 1'}) * -cos(ang) + (i % 2 * 2 - 1)) * g / 2 / sin(ang)", "h - rh - 0.002", "(floor(i / 2) * 2 - 1) * g / 2"], "rail_rust", ALL, count=4), upright(quad("p0", "p0 + 0.18", "q0", "q0 + 0.18"), 0.05, [node[0], "h - 0.0495", node[1]], "galvanised", MID, let=QUAD, count=16, round=0.003)],
    dict(**RAIL_LET, mg="0.23 / sin(ang)", uc="sl / 2 / tan(ang / 2) + 0.15", uz="uc * cos(ang / 2)", na="max(1, round((w / 2 - uc) / pitch))", nm="max(3, round(2 * uz / pitch))"), place="ground", fixed="z", over=0.05, loose=True, facts=[fact("sleepers", "Dormentes", "Sleepers", "4 * na + nm")])

# ------------------------------------------------------------------ the end of the line: the track comes from +z
THROUGH = lambda long, z, y="h_ - rh": [prism(long, rail_line(), [f"{sg} * rz", y, z], "rail_rust", ALL, count=2, joined=True), box(0.05, 0.0012, long, [f"{sg} * rz", v(y, "rh"), z], "rail_head", ALL, count=2)]
buffer_ = lambda y, z: [cyl(0.09, 0.3, [f"{sg} * bx", v(y, -0.15), v(z, 0.15)], "bar_steel", ALL, count=2, turn=[90, 0, 0]), cyl(0.13, 0.03, [f"{sg} * bx", v(y, -0.015), v(z, 0.02)], "metal", MID, count=2, turn=[90, 0, 0]), cyl(0.2, 0.035, [f"{sg} * bx", v(y, -0.0175), v(z, 0.31)], "bar_steel", ALL, count=2, turn=[90, 0, 0], round=0.008)]
striped = lambda y, z, tall, deep: [box("bw / 8", tall, deep, ["-bw / 2 + bw / 8 * (i + 0.5)", y, z], ["paint_a", "sign_white"], ALL, count=8, pick="i % 2", hide="left right", joined=True), box(0.012, v(tall, 0.008), v(deep, 0.008), [f"{sg} * (bw / 2 + 0.006)", v(y, -0.004), z], "bar_steel", MID, count=2)]
stopper = recipe("buffer_stop", "Buffer stop", M + GAUGES + "centre line of the buffers 1.05 m above the top of the rail and 1.75 m between them, crossbeam of 2.60 m, frame made of rails, concrete block of 1.20 m or bank of sleepers and earth, red lantern", ["max(sl + 0.6, 2.8)", "h + 0.45", "d"],
    [H(1.6, 1.4, 1.9, "Altura da travessa", "Height of the beam"), D(5.2, 4.4, 14, "Comprimento da via até o fim", "Length of track up to the end"), choice("form", "Tipo", "Kind", "frame", ("frame", "Cavalete de trilhos", "Frame of rails"), ("block", "Bloco de concreto", "Concrete block"), ("bank", "Cais de dormentes e terra", "Sleepers and earth")), GAUGE(), KIND(), switch("lit", "Lanterna acesa", "Lamp lit", True), WOOD("kind == 0 || form > 0"), only("kind == 1 || form == 1", STONE()), METAL("graphite", "Cavalete", "Frame", "form != 1"), stuff("paint_a", "Faixas", "Stripes", "sign_red", "paint sign")],
    [prism("d", [["-sl / 2 - 0.3", 0], ["sl / 2 + 0.3", 0], ["sl / 2 + 0.15", "yb", 0.03], ["-sl / 2 - 0.15", "yb", 0.03]], [0, 0, 0], "ballast", ALL, joined=True), THROUGH("d - (form == 2 ? 1.5 : 0.1)", "(form == 2 ? 0.7 : 0)"),
     [{**p, "at": [p["at"][2], p["at"][1], f"-({p['at'][0]})"], "turn": [0, f"{p.get('turn', [0, 0, 0])[1]} + 90", 0]} for p in ties("ns", {}, "-d / 2 + d / ns * (k + 0.5)", "0", "0", y="h_ - rh - 0.02")],
     on("form == 0", [bar(0.045, [[f"{sx} * rz", "h_", "zb - 0.09"], [f"{sx} * rz", "h + 0.02", "zb - 0.09"]], [0, 0, 0], "metal", ALL, count=2), bar(0.045, [[0, "h_ + 0.02", "zb - 1.35"], [0, "h - 0.12", "zb - 0.12"]], [f"{sg} * rz", 0, 0], "metal", ALL, count=2), bar(0.04, [[0, "h_ + 0.02", "zb + 0.85"], [0, "h - 0.34", "zb - 0.02"]], [f"{sg} * rz", 0, 0], "metal", ALL, count=2), box(0.12, 0.1, 0.22, [f"{sx} * rz", "h_ + 0.002", "zb + (i < 2 ? -1.35 : 0.85)"], "metal", MID, count=4, round=0.004), box("2 * rz", 0.09, 0.06, [0, "h_ + 0.3", "zb - 0.09"], "metal", ALL), turned_x(0.016, 0.16, f"{sx} * rz", "(i < 2 ? h_ + 0.06 : h - 0.06)", "(i < 2 ? zb - 1.3 : zb - 0.09)", "bar_steel", NEAR, count=4)]),
     on("form == 1", [box("sl + 0.3", "h + 0.1", 1.2, [0, 0, "zb - 0.72"], "stone", ALL, round=0.025), box("sl", 0.17, 0.12, [0, "h_ + 0.03 + 0.185 * i", "zb - 0.08"], "wood", MID, count="max(1, floor((h - 0.36 - h_) / 0.185))", round=0.01, grain="x"), box("sl", "h - 0.36 - h_", 0.12, [0, "h_ + 0.03", "zb - 0.08"], "wood", FAR)]),
     on("form == 2", [prism("sl + 0.5", [["-d / 2 + 0.02", 0], ["zb - 0.24", 0], ["zb - 0.24", "h + 0.05"], ["zb - 0.7", "h + 0.05"], ["-d / 2 + 0.02", "h * 0.45"]], [0, 0, 0], "soil", ALL, turn=[0, -90, 0], joined=True), box("sl + 0.6", 0.2, 0.17, [0, "0.205 * i", "zb - 0.15"], "wood", ALL, count="max(1, ceil(h / 0.205))", round=0.01, grain="x"), box(0.14, "h + 0.3", 0.14, [f"{sg} * (sl / 2 - 0.1)", 0, "zb + 0.012"], "metal", ALL, count=2, round=0.006)]),
     striped("h - 0.32", "zb + (form == 2 ? 0.14 : 0.02)", 0.32, 0.12), buffer_("h - 0.16", "zb + (form == 2 ? 0.2 : 0.08)"), cyl(0.03, 0.12, [0, "h - 0.002", "zb"], "metal", MID), box(0.2, 0.26, 0.16, [0, "h + 0.11", "zb"], "sign_black", ALL, round=0.011), prism(0.2, [[-0.12, 0], [0.12, 0], [0, 0.07]], [0, "h + 0.37", "zb"], "sign_black", MID), turned_z(0.065, 0.012, "0", "h + 0.24", "zb + 0.085", ["lens_red", "signal_red"], MID, pick="lit"), lathe([[0.07, 0], [0.076, 0], [0.076, 0.06], [0.07, 0.06], [0.07, 0]], [0, "h + 0.24", "zb + 0.078"], "sign_black", NEAR, sweep=200, turn=[90, 0, -10])],
    dict(**GAUGE_LET, rh="0.168", h_="0.52", yb="h_ - rh - 0.05", zb="-d / 2 + (form == 0 ? 1.7 : form == 1 ? 1.5 : 1.7)", bw="max(2.3, sl)", bx="0.875", ns="round(d / 0.6)"), place="ground", fixed="x", loose=True, over=0.06, lights=[dict(at=[0, "h + 0.24", "zb + 0.14"], lumens=60, kelvin=1800, cone=140, when="lit")], facts=[fact("to_beam", "Travessa acima do trilho", "Beam above the rail", "h - h_", "m")])

# ------------------------------------------------------------------ signals
def lamp_hole(y, k, x="0", z="0.13", r=0.1):
    """A lens in its ring under a hood; it glows when the aspect is k."""
    return [turned_z(r + 0.018, 0.02, x, y, z, "sign_black", MID), turned_z(r, 0.024, x, y, f"{z} + 0.002", [["lens_green", "signal_green"], ["lens_amber", "signal_amber"], ["lens_red", "signal_red"]][k], ALL, pick=f"aspect == {k} ? 1 : 0"), lathe([[r + 0.008, 0], [r + 0.016, 0], [r + 0.016, 0.2], [r + 0.008, 0.2], [r + 0.008, 0]], [x, y, z], "sign_black", MID, sweep=190, turn=[90, 0, -5])]


SPECTACLE = ((-0.27, -0.21), (-0.339, 0.042))  # where its two glasses are, from the pivot of the arm
signal = recipe("rail_signal", "Railway signal", M + "mast of 4 to 6.50 m, lenses of 20 cm with a hood, black target board with a white border of 70 cm, lowest lens about 3.50 m above the rail for the driver's eye; semaphore arm of 1.20 to 1.50 m that rises 45 degrees, ladder of 35 cm with hoops, plate with the number", ["form == 0 ? 1.0 : 2.6", "h", "1.3"],
    [H(5.4, 4, 8, "Altura", "Height"), choice("form", "Tipo", "Kind", "lights", ("lights", "Luminoso", "Colour lights"), ("arm", "De braço (semáforo)", "Semaphore arm")), choice("aspect", "Indicação", "Aspect", "red", ("green", "Verde: siga", "Green: clear"), ("amber", "Amarelo: atenção", "Amber: caution"), ("red", "Vermelho: pare", "Red: stop"), when="form == 0"), switch("low", "Sinal de manobra embaixo", "Shunting signal below", True), switch("ladder", "Escada", "Ladder", True), METAL("galvanised", "Mastro", "Mast"), STONE(pt="Base", en="Footing")],
    [box(0.8, 0.4, 0.8, [0, 0, 0], "stone", ALL, round=0.02), box(0.36, 0.024, 0.36, [0, 0.4, 0], "metal", MID), cyl(0.014, 0.07, [f"{sx} * 0.14", 0.424, f"{sz} * 0.14"], "bar_steel", NEAR, count=4),
     on("form == 0", [cyl(0.085, "h - 0.6", [0, 0.424, 0], "metal", ALL, hide="bottom"), cyl(0.1, 0.05, [0, "h - 0.18", 0], "metal", NEAR, round=0.02), prism(0.03, [[-0.35, 0, 0.3], [0.35, 0, 0.3], [0.35, 1.3, 0.3], [-0.35, 1.3, 0.3]], [0, "h - 1.32", 0.1], "sign_white", ALL), prism(0.03, [[-0.32, 0.03, 0.28], [0.32, 0.03, 0.28], [0.32, 1.27, 0.28], [-0.32, 1.27, 0.28]], [0, "h - 1.32", 0.104], "sign_black", ALL), box(0.3, 1.0, 0.17, [0, "h - 1.17", 0.0], "sign_black", MID, round=0.011), *[lamp_hole(f"h - {0.33 + 0.34 * k:.2f}", k) for k in range(3)]]),
     on("form == 1", [bar(0.028, [[f"{sx} * 0.17", 0.424, f"{sz} * 0.17"], [f"{sx} * 0.075", "h - 0.12", f"{sz} * 0.075"]], [0, 0, 0], "metal", ALL, count=4), bar(0.012, [["zg * (0.17 - 0.095 * r / nl)", 0, "sd * (0.17 - 0.095 * r / nl)"], ["-zg * (0.17 - 0.095 * (r + 1) / nl)", "sh", "sd * (0.17 - 0.095 * (r + 1) / nl)"]], [0, "0.44 + sh * r", 0], "metal", MID, let=dict(sd="i % 2 * 2 - 1", r="floor(i / 2)", zg="r % 2 * 2 - 1"), count="2 * nl"), bar(0.012, [["sd * (0.17 - 0.095 * r / nl)", 0, "zg * (0.17 - 0.095 * r / nl)"], ["sd * (0.17 - 0.095 * (r + 1) / nl)", "sh", "-zg * (0.17 - 0.095 * (r + 1) / nl)"]], [0, "0.44 + sh * r", 0], "metal", MID, let=dict(sd="i % 2 * 2 - 1", r="floor(i / 2)", zg="r % 2 * 2 - 1"), count="2 * nl"),
          box(0.2, "h - 0.5", 0.006, [0, 0.424, 0], "screen_mesh", FAR, hide="top bottom left right"), box(0.24, 0.03, 0.24, [0, "h - 0.12", 0], "metal", ALL, round=0.004), lathe([[0, 0], [0.05, 0], [0.03, 0.02], [0.045, 0.05], [0.02, 0.08], [0, 0.09]], [0, "h - 0.09", 0], "sign_red", MID), box(0.26, 0.5, 0.05, [0, "h - 0.75", 0.105], "metal", ALL, round=0.004),
          turned_z(0.05, 0.14, "0", "ya", 0.19, "bar_steel", MID), box(1.12, 0.26, 0.02, [0.72, "ya - 0.13", 0.225], "sign_red", ALL, round=0.004, moves="arm"), box(0.12, 0.264, 0.023, [1.0, "ya - 0.132", 0.225], "sign_white", ALL, moves="arm"), box(1.12, 0.26, 0.004, [0.72, "ya - 0.13", 0.212], "sign_white", MID, moves="arm"), box(0.3, 0.1, 0.022, [0.05, "ya - 0.05", 0.225], "bar_steel", MID, round=0.004, moves="arm"),
          # the spectacle: red before the lamp while the arm lies, green when it has risen by 45 degrees
          prism(0.02, [[-0.4, -0.33, 0.05], [-0.14, -0.33, 0.05], [-0.04, -0.06], [-0.04, 0.06], [-0.2, 0.16, 0.05], [-0.45, 0.16, 0.05], [-0.47, -0.1, 0.05]], [0, "ya", 0.225], "bar_steel", MID, holes=[[[x + 0.085 * math.cos(math.radians(a)), y + 0.085 * math.sin(math.radians(a))] for a in range(0, 360, 36)] for x, y in SPECTACLE], moves="arm"), *[turned_z(0.084, 0.008, x, f"ya + {y}", 0.225, m, MID, moves="arm") for (x, y), m in zip(SPECTACLE, ("signal_red", "signal_green"))],
          box(0.17, 0.26, 0.16, [-0.27, "ya - 0.36", 0.075], "sign_black", ALL, round=0.011), turned_z(0.06, 0.012, "-0.27", "ya - 0.21", 0.158, "bulb_warm", MID), box(0.08, 0.05, 0.08, [-0.27, "ya - 0.1", 0.075], "sign_black", NEAR), box(0.2, 0.04, 0.05, [-0.16, "ya - 0.4", 0.06], "metal", MID), tube(0.008, [[0.21, "0.7", 0.2], [0.21, "ya - 0.04", 0.21]], [0, 0, 0], "bar_steel", NEAR), box(0.4, 0.05, 0.05, [0.1, 0.66, 0.19], "bar_steel", NEAR, round=0.004)]),
     on("low", [box(0.32, 0.4, 0.14, [0, 2.0, 0.17], "sign_black", ALL, round=0.03), *[turned_z(0.045, 0.012, x, y, 0.246, "lamp_cool", MID) for x, y in ((-0.08, 2.1), (0.08, 2.1), (-0.08, 2.29))], *[lathe([[0.05, 0], [0.056, 0], [0.056, 0.08], [0.05, 0.08], [0.05, 0]], [x, y, 0.24], "sign_black", NEAR, sweep=190, turn=[90, 0, -5]) for x, y in ((-0.08, 2.1), (0.08, 2.1), (-0.08, 2.29))], box(0.12, 0.06, 0.1, [0, 2.15, 0.1], "metal", MID)]),
     box(0.34, 0.2, 0.006, [0, 1.62, "zn"], "sign_white", MID, round=0.001), text("S 24", 0.1, [0, 1.67, "zn + 0.0035"], "sign_black"), box(0.3, 0.42, 0.2, [0, 0.9, -0.18], "metal", ALL, round=0.011), box(0.03, 0.05, 0.012, [0.09, 1.08, -0.285], "bar_steel", NEAR),
     on("ladder", [bar(0.02, [[f"{sg} * 0.18", 0, -0.58], [f"{sg} * 0.18", "tl + 0.95", -0.58]], [0, 0, 0], "metal", ALL, count=2), tube(0.011, [[-0.18, 0, 0], [0.18, 0, 0]], [0, "0.3 * (i + 1)", -0.58], "metal", MID, count="floor(tl / 0.3)"), bar(0.016, [[f"{sx} * 0.17", 0, -0.58], [f"{sx} * 0.05", 0, -0.06]], [0, "0.75 + (tl - 0.9) * floor(i / 2) / 2", 0], "metal", MID, count=6), box(0.7, 0.035, 0.49, [0, "tl - 0.02", -0.295], "metal", ALL), tube(0.012, [[-0.34, 0, -0.12], [-0.34, 0, -0.53], [-0.19, 0, -0.53]], [0, "tl + (i + 1) * 0.5", 0], "metal", MID, count=2), tube(0.012, [[0.34, 0, -0.12], [0.34, 0, -0.53], [0.19, 0, -0.53]], [0, "tl + (i + 1) * 0.5", 0], "metal", MID, count=2), bar(0.013, [[0, 0, 0], [0, 1.0, 0]], [f"{sx} * 0.34", "tl", "(i < 2 ? -0.12 : -0.53)"], "metal", MID, count=4)])],
    dict(ya="h - 0.42", nl="max(5, round((h - 0.7) / 0.5))", sh="(h - 0.7) / nl", tl="h - 1.75", zn="form == 0 ? 0.095 : 0.18"), place="ground", fixed="xz", loose=True, over=0.06,
    moving=[dict(id="arm", name=two("Braço", "Arm"), kind="hinge", axis=[0, 0, 1], at=[0, "ya", 0], open=45, seconds=1.6, each="form == 1 ? 1 : 0", say=dict(pt=["Dar passagem", "Fechar"], en=["Clear", "Stop"]))],
    lights=[dict(at=[0, "h - 0.33 - 0.34 * aspect", 0.3], lumens=120, kelvin=3000, cone=60, when="form == 0"), dict(at=[-0.27, "ya - 0.21", 0.25], lumens=60, kelvin=2700, cone=70, when="form == 1")], anchors=[anchor("climb", "stand", [0, 0, -0.95], 0, when="ladder")])

# ------------------------------------------------------------------ level crossing: the road runs along z, the track along x
PAIR = dict(let=dict(sd="i * 2 - 1"), count=2)
ARMS = dict(let=dict(sd="i % 2 * 2 - 1", ss="i < 2 ? sd : -sd"), count="nb")
AZ = "sd * (zs + 1.75)"  # where the arms close, before the stop line
sloped = lambda b, way="1": {**b, "turn": [f"(i * 2 - 1) * {way} * sr", 0, 0]}
panels = lambda n, m, drop="0": [box("rw_ / np - 0.008", f"rh - 0.036 - {drop}", wide, ["-rw_ / 2 + rw_ / np * (i + 0.5)", "h - rh + 0.032", z], m, MID, count="np", when=f"panel == {n}", round=0.004) for wide, z in (("g - 0.13", 0), ("zs - rz - 0.06", "(zs + rz + 0.05) / 2"), ("zs - rz - 0.06", "-(zs + rz + 0.05) / 2"))]
crossing = recipe("level_crossing", "Level crossing", M + GAUGES + "St Andrew's cross with arms of 1.30 m, pair of red lights of 20 cm, barrier 1.00 m above the ground with stripes of 40 cm, rubber or concrete surface between the rails with a flangeway of 6 cm, stop line of 40 cm, ramp from the asphalt up to rail level", ["w", "tall", "d"],
    [W(11, 8, 20, "Comprimento do trecho de via", "Length of track"), D(13, 11, 24, "Comprimento da rua", "Length of road"), H(0.5, 0.45, 0.9), length("rw", "Largura da rua", "Road width", 7, 3.5, 14, step=0.1), GAUGE(), KIND(), choice("panel", "Piso entre os trilhos", "Surface between the rails", "rubber", ("rubber", "Placas de borracha", "Rubber panels"), ("concrete", "Placas de concreto", "Concrete panels"), ("timber", "Pranchas de madeira", "Timber planks")), choice("arms", "Cancela", "Barrier", "half", ("none", "Sem cancela", "None"), ("half", "Meia pista", "Half"), ("full", "Pista inteira", "Full")), switch("flash", "Focos vermelhos acesos", "Red lamps lit", True), WOOD("kind == 0 || panel == 2"), only("kind == 1", STONE()), METAL("graphite", "Postes e gabinetes", "Posts and cabinets")],
    [profile(BED(), "w", [0, 0, 0], "ballast", ALL, joined=True), *[profile(q, "w", [0, "h - rh", f"{sg} * rz"], "rail_rust", lv, count=2, joined=True) for q, lv in ((rail_line(), MID), (PLAIN, FAR))], box("w", 0.0012, 0.05, [0, "h", f"{sg} * rz"], "rail_head", ALL, count=2), [ties("nt", {}, f"{side} * (rw_ / 2 + (w - rw_) / 2 * (k + 0.5) / nt)", "0", "0") for side in (-1, 1)],
     profile([["zs", 0], ["d / 2", 0], ["d / 2", 0.02], ["ze", "h - 0.012"], ["zs", "h - 0.004"]], "rw_", [0, 0, 0], "asphalt", ALL, joined=True), profile([["-d / 2", 0], ["-zs", 0], ["-zs", "h - 0.004"], ["-ze", "h - 0.012"], ["-d / 2", 0.02]], "rw_", [0, 0, 0], "asphalt", ALL, joined=True), panels(0, "rubber"), panels(1, "concrete_dark"), panels(2, "wood"), box("rw_", "rh - 0.036", "g - 0.13", [0, "h - rh + 0.032", 0], ["rubber", "concrete_dark", "wood"], FAR, pick="panel", hide="left right bottom"), box("rw_", "rh - 0.036", "zs - rz - 0.06", [0, "h - rh + 0.032", f"{sg} * (zs + rz + 0.05) / 2"], ["rubber", "concrete_dark", "wood"], FAR, count=2, pick="panel", hide="left right bottom"),
     box(0.03, 0.002, "g - 0.4", ["-rw_ / 2 + rw_ / np * (floor(i / 3) + (i % 3 + 0.5) / 3)", "h - 0.0045", 0], "shadow_gap", NEAR, count="np * 3", hide="bottom"),
     sloped(box("rw_ / 2 - 0.3", 0.006, 0.4, ["(i * 2 - 1) * rw_ / 4", "h - 0.012 - (zl - ze) * tan(sr) - 0.002", "(i * 2 - 1) * zl"], "road_paint", ALL, count=2, hide="bottom left right")), sloped(box(0.12, 0.006, "(d / 2 - zl) / cos(sr) - 0.3", [0, "h - 0.012 - ((d / 2 + zl) / 2 - ze) * tan(sr) - 0.002", "(i * 2 - 1) * (d / 2 + zl) / 2"], "sign_yellow", ALL, count=2, hide="bottom left right")),
     # the masts: cross, plate, lamps, bell; each looks at who comes
     cyl(0.055, "tall - 0.1", ["sd * xm", 0, "sd * zm"], "metal", ALL, **PAIR), box(0.5, 0.2, 0.5, ["sd * xm", 0, "sd * zm"], "concrete_fair", ALL, round=0.015, hide="bottom", **PAIR), lathe([[0, 0], [0.09, 0], [0.12, 0.02], [0.1, 0.09], [0.03, 0.13], [0, 0.13]], ["sd * xm", "tall - 0.13", "sd * zm"], "bar_steel", MID, **PAIR),
     box(1.3, 0.2, 0.012, ["sd * xm", "tall - 0.72", "sd * (zm + 0.062 + 0.013 * (i % 2))"], "sign_white", ALL, let=dict(sd="floor(i / 2) * 2 - 1"), count=4, turn=[0, 0, "(i % 2 * 2 - 1) * 45"], round=0.002), box(1.24, 0.13, 0.0135, ["sd * xm", "tall - 0.685", "sd * (zm + 0.062 + 0.013 * (i % 2))"], "sign_red", MID, let=dict(sd="floor(i / 2) * 2 - 1"), count=4, turn=[0, 0, "(i % 2 * 2 - 1) * 45"]), box(1.16, 0.09, 0.015, ["sd * xm", "tall - 0.665", "sd * (zm + 0.062 + 0.013 * (i % 2))"], "sign_white", MID, let=dict(sd="floor(i / 2) * 2 - 1"), count=4, turn=[0, 0, "(i % 2 * 2 - 1) * 45"]),
     box(0.86, 0.36, 0.012, ["sd * xm", "tall - 1.62", "sd * (zm + 0.062)"], "sign_white", MID, round=0.002, **PAIR), [text(t, 0.085, [f"{q} * xm", y, f"{q} * (zm + 0.0695)"], "sign_black", way) for q, way in ((1, "f"), (-1, "b")) for t, y in (("STOP LOOK", "tall - 1.41"), ("LISTEN", "tall - 1.57"))],
     box(0.8, 0.09, 0.07, ["sd * xm", "tall - 1.95", "sd * zm"], "metal", MID, round=0.006, **PAIR), [turned_z(r, t, "sd * xm + (i % 2 * 2 - 1) * 0.31", "tall - 1.905", f"sd * (zm + {o})", m, lv, let=dict(sd="floor(i / 2) * 2 - 1"), count=4, pick="flash" if isinstance(m, list) else None) for r, t, o, m, lv in ((0.2, 0.02, 0.05, "sign_black", ALL), (0.12, 0.08, 0.09, "sign_black", MID), (0.1, 0.012, 0.13, ["lens_red", "signal_red"], MID))], box(0.2, 0.2, 0.012, ["sd * xm + (i % 2 * 2 - 1) * 0.31", "tall - 2.005", "sd * (zm + 0.13)"], ["lens_red", "signal_red"], FAR, let=dict(sd="floor(i / 2) * 2 - 1"), count=4, pick="flash", hide="left right top bottom"),
     on("arms > 0", [box(0.34, 1.05, 0.34, ["ss * xm", 0, "sd * (zm + 0.62)"], "metal", ALL, round=0.012, hide="bottom", **ARMS), box(0.38, 0.04, 0.38, ["ss * xm", 1.05, "sd * (zm + 0.62)"], "metal", MID, round=0.01, **ARMS), box("al / na", 0.11, 0.04, ["ss * (xm - 0.2 - al / na * (i % na + 0.5))", 0.93, AZ], ["sign_red", "sign_white"], ALL, let=dict(b="floor(i / na)", sd="b % 2 * 2 - 1", ss="b < 2 ? sd : -sd"), count="na * nb", pick="i % na % 2", hide="left right", moves="arm"),
          box(0.62, 0.16, 0.05, ["ss * (xm + 0.08)", 0.905, AZ], "metal", MID, round=0.004, moves="arm", **ARMS), box(0.26, 0.3, 0.09, ["ss * (xm + 0.44)", 0.835, AZ], "bar_steel", MID, round=0.008, moves="arm", **ARMS), turned_z(0.045, 0.06, "ss * (xm - al * 0.92)", 1.07, AZ, ["lens_red", "signal_red"], MID, pick="flash", moves="arm", **ARMS)])],
    dict(**GAUGE_LET, rh="0.168", ys="h - rh - 0.02", yb="ys - 0.03", bt="sl / 2 + 0.28", bf="bt + yb * 1.3", rw_="min(rw, w - 2)", zs="rz + 0.62", ze="zs + 0.5", zm="max(bf, zs) + 0.6", zl="zm + 1.5", xm="rw_ / 2 + 0.75", nt="max(1, round((w - rw_) / 1.2))", np="max(3, round(rw_ / 1.2))", tall="h + 3.2", al="arms == 2 ? rw_ / 2 + 0.5 : rw_ / 2 + 0.4", na="max(4, 2 * round(al / 0.8))", nb="arms == 0 ? 0 : arms * 2", sr="atan2(h - 0.032, d / 2 - ze)"),
    place="ground", loose=True, over=0.35, moving=[dict(id="arm", name=two("Cancelas", "Barriers"), kind="hinge", axis=[0, 0, 1], at=["(i == 0 || i == 3 ? -1 : 1) * xm", 0.985, 0], open="(i == 0 || i == 3 ? 1 : -1) * 82", seconds=5, each="nb", say=dict(pt=["Levantar", "Baixar"], en=["Raise", "Lower"]))],
    lights=[dict(at=["(floor(i / 2) * 2 - 1) * xm + (i % 2 * 2 - 1) * 0.31", "tall - 1.905", "(floor(i / 2) * 2 - 1) * (zm + 0.2)"], lumens=150, kelvin=1800, cone=90, count="flash ? 4 : 0", turn=[0, "i < 2 ? 180 : 0", 0])], anchors=[anchor("cross", "walk", [0, "h", "(i == 0 ? 1 : -1) * 1.2"], "i == 0 ? 180 : 0", count=2)])

# ------------------------------------------------------------------ cable car and cabinet
LEG = dict(f="i % 4", r="floor(i / 4)", sd="f % 2 * 2 - 1", zg="r % 2 * 2 - 1", q0="lerp(r0 * 1.5, r1 * 1.1, r / nl)", q1="lerp(r0 * 1.5, r1 * 1.1, (r + 1) / nl)")
on_face = lambda u, q: [f"f < 2 ? {u} * {q} : sd * {q}", f"f < 2 ? sd * {q} : {u} * {q}"]  # a point of one of the four faces of the lattice
strut = lambda r, a, b, ya, yb_, lv: bar(r, [[on_face(a, "q0" if ya == "r" else "q1")[0], f"0.82 + sh * ({ya})", on_face(a, "q0" if ya == "r" else "q1")[1]], [on_face(b, "q1")[0], f"0.82 + sh * ({yb_})", on_face(b, "q1")[1]]], [0, 0, 0], "metal", lv, let=LEG, count="4 * nl")
A2 = "(floor(i / 2) * 2 - 1)"  # the side of the tower, for what comes twice on each
B2 = "(i % 2 * 2 - 1)"
car = recipe("cable_car_tower", "Cable car tower", M + "tower of 8 to 40 m, cable gauge of 4.50 to 6.50 m, cable of 40 to 54 mm, sheave assemblies of 4 to 16 sheaves of 42 cm with rubber rims, maintenance walkway on each side, ladder with hoops, steel tube in flanged rings or four-legged lattice", ["w + 1.9", "h", "deep"],
    [W(5.2, 4.4, 7, "Distância entre os cabos", "Between the cables", at=["w / 2 + 0.95", "h - 1", 0]), H(14, 8, 36), choice("form", "Torre", "Tower", "tube", ("tube", "Tubular", "Tubular"), ("lattice", "Treliçada", "Lattice")), count("sheaves", "Polias de cada lado", "Sheaves on each side", 8, 4, 14), switch("walk", "Passarelas", "Catwalks", True), METAL("alu_white", "Torre", "Tower"), stuff("head", "Cabeça", "Head", "lacquer_blue", "metal paint"), STONE(pt="Base", en="Footing")],
    [box("fb", 0.7, "fb", [0, 0, 0], "stone", ALL, round=0.025), box("fb - 0.5", 0.12, "fb - 0.5", [0, 0.7, 0], "stone", MID, round=0.02),
     on("form == 0", [cyl("lerp(r0, r1, i / ng)", "(hh - 0.82) / ng", [0, "0.82 + (hh - 0.82) / ng * i", 0], "metal", ALL, top="lerp(r0, r1, (i + 1) / ng)", count="ng", hide="top bottom"), cyl("lerp(r0, r1, i / ng) + 0.09", 0.09, [0, "0.82 + (hh - 0.82) / ng * i - (i == 0 ? 0 : 0.045)", 0], "metal", MID, count="ng"), box(0.04, 0.15, 0.04, ["rb * cos(i * 22.5)", "0.82 + (hh - 0.82) / ng * e - (e == 0 ? 0 : 0.075)", "rb * sin(i * 22.5)"], "bar_steel", NEAR, let=dict(e="floor(i / 16)", rb="lerp(r0, r1, e / ng) + 0.05"), count="min(80, 16 * ng)")]),
     on("form == 1", [bar(0.07, [[f"{sx} * r0 * 1.5", 0.82, f"{sz} * r0 * 1.5"], [f"{sx} * r1 * 1.1", "hh", f"{sz} * r1 * 1.1"]], [0, 0, 0], "metal", ALL, count=4), strut(0.035, "zg", "-zg", "r", "r + 1", ALL), strut(0.03, "-1", "1", "r + 1", "r + 1", MID), box(0.5, 0.14, 0.5, [f"{sx} * r0 * 1.5", 0.8, f"{sz} * r0 * 1.5"], "metal", MID, count=4, round=0.01)]),
     # the head: a beam across, the sheave trains with the cable over them, and a lifting frame above each side
     box("w + 1.7", 0.45, 0.42, [0, "hh", 0], "head", ALL, round=0.02), box("2 * r1 + 0.5", 0.1, "2 * r1 + 0.5", [0, "hh - 0.05", 0], "head", MID, round=0.006), box(0.14, 0.2, 0.3, [f"{sg} * (w / 2 - 0.16)", "hh + 0.44", 0], "head", MID, count=2), box(0.09, 0.2, "0.46 * sheaves", [f"{sg} * (w / 2 - 0.13)", "yc - 0.33", 0], "head", ALL, count=2, round=0.006),
     turned_x(0.21, 0.05, "(floor(i / sheaves) * 2 - 1) * w / 2", "yc - 0.233", "0.46 * (i % sheaves - (sheaves - 1) / 2)", "rubber", MID, count="2 * sheaves", moves="sheaves_"), box(0.05, 0.4, "0.46 * sheaves - 0.04", [f"{sg} * w / 2", "yc - 0.433", 0], "rubber", FAR, count=2), turned_x(0.09, 0.062, "(floor(i / sheaves) * 2 - 1) * w / 2", "yc - 0.233", "0.46 * (i % sheaves - (sheaves - 1) / 2)", "galvanised", NEAR, count="2 * sheaves", moves="sheaves_"),
     box(0.066, 0.045, 0.045, ["(floor(i / 3 / sheaves) * 2 - 1) * w / 2", "yc - 0.2555 + 0.15 * cos(i * 120)", "0.46 * (floor(i / 3) % sheaves - (sheaves - 1) / 2) + 0.15 * sin(i * 120)"], "galvanised", NEAR, count="6 * sheaves", moves="sheaves_"), turned_x(0.03, 0.2, "(floor(i / sheaves) * 2 - 1) * (w / 2 - 0.07)", "yc - 0.233", "0.46 * (i % sheaves - (sheaves - 1) / 2)", "bar_steel", NEAR, count="2 * sheaves", hide="top bottom"),
     tube(0.023, [[0, 0, "-deep / 2"], [0, 0, "deep / 2"]], [f"{sg} * w / 2", "yc", 0], "bar_steel", ALL, count=2),
     bar(0.05, [[f"{A2} * (w / 2 - 0.42)", "hh + 0.44", f"{B2} * 0.16"], [f"{A2} * (w / 2 - 0.42)", "h - 0.06", f"{B2} * 0.16"]], [0, 0, 0], "head", ALL, count=4), box(0.95, 0.1, 0.14, [f"{A2} * (w / 2 - 0.06)", "h - 0.12", f"{B2} * 0.16"], "head", ALL, count=4, round=0.005), box(0.1, 0.1, 0.46, [f"{sg} * (w / 2 + 0.3)", "h - 0.11", 0], "head", MID, count=2), cyl(0.05, 0.12, [f"{sg} * (w / 2 - 0.42)", "h - 0.02", 0], "led_red", MID, count=2),
     on("walk", [box(0.62, 0.04, "lw", [f"{sg} * (w / 2 + 0.62)", "hh + 0.44", 0], "galvanised", ALL, count=2), box(0.64, 0.002, 0.03, [f"(floor(i / nr) * 2 - 1) * (w / 2 + 0.62)", "hh + 0.4795", "-lw / 2 + lw * (i % nr + 0.5) / nr"], "shadow_gap", NEAR, count="2 * nr", hide="bottom") , bar(0.02, [[0, 0, 0], [0, 1.05, 0]], [f"(floor(i / np) * 2 - 1) * (w / 2 + 0.92)", "hh + 0.46", "(i % np / (np - 1) - 0.5) * (lw - 0.06)"], "head", MID, count="2 * np"), bar(0.02, [[0, 0, "-lw / 2 + 0.01"], [0, 0, "lw / 2 - 0.01"]], [f"{A2} * (w / 2 + 0.92)", f"hh + 0.46 + (i % 2 == 0 ? 1.05 : 0.55)", 0], "head", ALL, count=4)]),
     bar(0.024, [[f"{sg} * 0.2", 0.7, "-lz0"], [f"{sg} * 0.2", "hh + 1.2", "-lz1"]], [0, 0, 0], "galvanised", ALL, count=2), box(0.4, 0.024, 0.024, [0, "yy - 0.012", "-lerp(lz0, lz1, (yy - 0.7) / (hh + 0.5))"], "galvanised", MID, let=dict(yy="1 + 0.3 * i"), count="floor((hh - 0.4) / 0.3)", hide="left right"),
     tube(0.012, [[-0.2, 0, 0], [-0.36, 0, -0.3], [-0.2, 0, -0.68], [0.2, 0, -0.68], [0.36, 0, -0.3], [0.2, 0, 0]], [0, "yy", "-lerp(lz0, lz1, (yy - 0.7) / (hh + 0.5))"], "galvanised", MID, let=dict(yy="2.7 + 0.9 * i"), count="floor((hh - 2.6) / 0.9)"), bar(0.012, [["-0.2 + 0.4 * i", 2.7, "-0.68 - lerp(lz0, lz1, 2 / (hh + 0.5))"], ["-0.2 + 0.4 * i", "hh + 0.2", "-0.68 - lerp(lz0, lz1, (hh - 0.5) / (hh + 0.5))"]], [0, 0, 0], "galvanised", MID, count=2),
     bar(0.018, [[0, "yy", "-lerp(lz0, lz1, (yy - 0.7) / (hh + 0.5))"], [0, "yy", 0]], [f"{sx} * 0.2", 0, 0], "galvanised", NEAR, let=dict(yy="1.6 + (hh - 2.2) * floor(i / 2) / 4"), count="form == 0 ? 10 : 0"),
     box(0.6, 0.5, 0.012, [0, 2.7, "zn"], "sign_white", MID, round=0.002), text("7", 0.3, [0, 2.8, "zn + 0.0065"], "sign_black")],
    dict(hh="h - 2", yc="hh + 0.98", r0="0.36 + 0.013 * h", r1="0.3 + 0.004 * h", ng="max(2, round(hh / 5))", nl="max(3, round(hh / 2.2))", sh="(hh - 0.82) / nl", fb="r0 * (form == 0 ? 2 : 3) + 1.3", lw="0.46 * sheaves + 0.5", deep="max(fb + 0.5, lw + 0.4)", nr="max(4, round(lw / 0.5))", np="max(2, ceil(lw / 1.3) + 1)", lz0="(form == 0 ? r0 : r0 * 1.5) + 0.22", lz1="r1 + 0.32", zn="(form == 0 ? lerp(r0, r1, 0.2) : lerp(r0 * 1.5, r1 * 1.1, 0.1)) + 0.04"),
    place="ground", fixed="z", loose=True, over=0.35, moving=[dict(id="sheaves_", name=two("Polias", "Sheaves"), kind="hinge", axis=[1, 0, 0], at=[0, "yc - 0.233", "0.46 * (i % sheaves - (sheaves - 1) / 2)"], open="i < sheaves ? 360 : -360", seconds=0.5, loop=True, each="2 * sheaves")],
    lights=[dict(at=[f"{sg} * (w / 2 - 0.42)", "h + 0.1", 0], lumens=30, kelvin=1800, count=2)], anchors=[anchor("climb", "stand", [0, 0, "-fb / 2 - 0.4"], 0)], facts=[fact("sheaves_all", "Polias", "Sheaves", "2 * sheaves")])

leaves, swing = doors("nm", 0, 0.27, "d / 2 - 0.041", "w - 0.06", "h - 0.385", "body", metal="bar_steel", id="door", t="0.022", pull="pull", high=True)
cabinet = recipe("signal_cabinet", "Signalling cabinet", M + "sheet metal cabinet 1.20 to 2.00 m high by 50 to 60 cm deep, modules of 60 to 90 cm, concrete base of 20 cm, roof with eaves, ventilation louvres, relay shelves with lights, terminals and cable ducts inside", ["w", "h", "d"],
    [W(1.6, 0.8, 4, "Largura", "Width"), H(1.7, 1.3, 2.2, "Altura", "Height"), length("d", "Profundidade", "Depth", 0.55, 0.45, 0.8, "z"), PULL, switch("fan", "Ventiladores no teto", "Roof fans", True), switch("lit", "Luzes dos relés", "Relay lights", True), stuff("body", "Gabinete", "Cabinet", "alu_natural", "metal paint"), STONE(pt="Base", en="Plinth")],
    [box("w", 0.2, "d", [0, 0, 0], "stone", ALL, round=0.012), box("w - 0.06", 0.06, "d - 0.08", [0, 0.2, 0], "graphite", MID, hide="top bottom"), carcass("w - 0.06", "h - 0.36", "d - 0.082", [0, 0.25, 0], m="body", t="0.02", shelves="0", columns="nm", lv=NEAR), prism("w + 0.02", [["-d / 2 - 0.01", 0], ["d / 2 + 0.01", 0], ["d / 2 + 0.01", 0.02], ["-d / 2 - 0.01", 0.08]], [0, "h - 0.11", 0], "body", ALL, turn=[0, -90, 0], round=0.004) , leaves,
     box("mw - 0.24", 0.012, 0.012, ["mx", "0.42 + 0.022 * (i % 7)", "d / 2 - 0.017"], "shadow_gap", NEAR, let=dict(mx="-w / 2 + 0.03 + mw * (floor(i / 7) + 0.5)"), count="7 * nm", moves="door", turn=[-28, 0, 0]), prism(0.0025, [[-0.07, 0], [0.07, 0], [0, 0.12]], ["-w / 2 + 0.03 + mw * (i + 0.5)", "h - 0.5", "d / 2 - 0.0175"], "sign_yellow", MID, count="nm", moves="door"), prism(0.003, [[-0.008, 0.02], [0.006, 0.05], [-0.004, 0.048], [0.008, 0.085], [-0.014, 0.044], [-0.002, 0.046]], ["-w / 2 + 0.03 + mw * (i + 0.5)", "h - 0.5", "d / 2 - 0.0165"], "sign_black", NEAR, count="nm", moves="door"),
     # inside: shelves of plug-in relays, a row of terminals and the ducts for the cables
     box("mw - 0.03", 0.02, "d * 0.55", ["-w / 2 + 0.03 + mw * (floor(i / ns) + 0.5)", "ys0 + sh * (i % ns)", "-d * 0.12"], "galvanised", NEAR, count="nm * ns"), box("rw * 0.86", "sh * 0.62", "d * 0.36", ["-w / 2 + 0.03 + mw * floor(i / (ns * nr)) + 0.02 + rw * (i % nr + 0.5)", "ys0 + 0.02 + sh * (floor(i / nr) % ns)", "-d * 0.1"], ["plastic_grey", "plastic_white", "glass_smoke", "plastic_grey"], NEAR, count="nm * ns * nr", pick="floor(rand(i) * 4)", round=0.004),
     box(0.012, 0.012, 0.004, ["-w / 2 + 0.03 + mw * floor(i / (ns * nr)) + 0.02 + rw * (i % nr + 0.35)", "ys0 + 0.02 + sh * (floor(i / nr) % ns) + sh * 0.5", "d * 0.08 + 0.001"], ["lens_green", "led_green", "led_red", "led_green"], NEAR, count="nm * ns * nr", pick="lit ? 1 + floor(rand(i * 3) * 3) : 0"), box("mw - 0.06", 0.05, 0.05, ["-w / 2 + 0.03 + mw * (i + 0.5)", 0.32, "-d * 0.05"], "plastic_green", NEAR, count="nm"), box(0.05, "h - 0.56", 0.05, ["-w / 2 + 0.03 + mw * i + 0.045", 0.36, "-d / 2 + 0.09"], "plastic_grey", NEAR, count="nm"),
     on("fan", [cyl(0.13, 0.05, ["-w / 2 + 0.03 + mw * (i + 0.5)", "h - 0.07", 0], "body", ALL, count="nm", round=0.006), cyl(0.15, 0.014, ["-w / 2 + 0.03 + mw * (i + 0.5)", "h - 0.02", 0], "body", ALL, count="nm", round=0.004)]), tube(0.03, [["w / 2 - 0.14 - 0.09 * i", 0, "-d / 2 - 0.05"], ["w / 2 - 0.14 - 0.09 * i", 0.42, "-d / 2 - 0.05"], ["w / 2 - 0.14 - 0.09 * i", 0.42, "-d / 2 + 0.05"]], [0, 0, 0], "plastic_grey", MID, count=2, bend=0.05), text("CS 03", 0.06, ["-w / 2 + 0.03 + mw / 2", "h - 0.62", "d / 2 - 0.0165"], "sign_black", moves="door")],
    dict(nm="max(1, round((w - 0.06) / 0.8))", mw="(w - 0.06) / nm", ns="max(2, floor((h - 0.75) / 0.24))", sh="(h - 0.62) / ns", ys0="0.4", nr="max(4, floor((mw - 0.04) / 0.11))", rw="(mw - 0.04) / nr"), place="ground", over=0.1, moving=[swing], clear=dict(front=0.9),
    lights=[dict(at=[0, "h - 0.25", 0.05], lumens=150, kelvin=4500, when="lit")], anchors=[anchor("work", "stand", [0, 0, "d / 2 + 0.6"], 180), anchor("power", "power", ["w / 2 - 0.14", 0.1, "-d / 2"])], facts=[fact("modules", "Módulos", "Modules", "nm"), fact("relays", "Relés", "Relays", "nm * ns * nr")])

if __name__ == "__main__":
    save(track, double, paved, sleeper, third, mono, wire, pole, switch_, diamond, stopper, signal, crossing, car, cabinet)
