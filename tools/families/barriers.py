"""city.barriers: what keeps vehicles and crowds in their lanes. They follow a path. Usage: python tools/families/barriers.py"""
from runs import *

NBR_V = "ABNT NBR 15486 (road restraint devices); "
COLOUR = lambda id, pt, en, d, when=None: stuff(id, pt, en, d, "plastic paint", when)
PLASTIC = lambda id, pt, en, d, when=None: stuff(id, pt, en, d, "plastic polymer", when)
sx = "(i % 2 == 0 ? -1 : 1)"
MIDS = "-len / 2 + span * (i + 0.5)"
yaw = lambda t: (t or [0, 0, 0])[1]
flip = lambda points: [[f"-({q[0]})", *q[1:]] for q in points][::-1]  # the same outline for the other side of the barrier
bolt = lambda r, t, x, y, z, m="steel", lv=NEAR, **k: cyl(r, t, [x, f"({y}) - ({t}) / 2", z], m, lv, turn=[90, 0, 0], **k)


def stand(points, h, x, y, m, lv=ALL, a=0, z=0, **k):
    """An outline seen from above (x, -z), raised by h and turned about y by a."""
    return prism(h, points, [x, f"({y}) + ({h}) / 2", z], m, lv, turn=[-90, a, 0], grain="z", **k)


def bent_rail(points, z, y, m, c, lv=ALL, **k):
    """A rail that stands z in front of the path, carried round a corner: from c before it to c after it, along its own parallel."""
    a = "clamp(turn, -105, 105)"
    return part("tube", m, lv, [0, y, 0], points=points, path=[[f"-({c})", 0, z], [f"({z}) * tan({a} / 2)", 0, z], [f"({c}) * cos(turn) + ({z}) * sin(turn)", 0, f"({z}) * cos(turn) - ({c}) * sin(turn)"]], bend=0.3, **k)


def chevrons(w, h, x, y, m="rubber", bands=4, lv=MID, **k):
    """Bands that rise to the middle, on a plate that faces out of the run (+x). y: the foot of the plate, w and h its size."""
    t = f"(({h}) - ({w}) / 2) / {2 * bands - 1}"
    return prism(0.003, [[f"-({w}) / 2", 0], [0, f"({w}) / 2"], [f"({w}) / 2", 0], [f"({w}) / 2", t], [0, f"({w}) / 2 + {t}"], [f"-({w}) / 2", t]], [x, f"({y}) + 2 * i * {t}", 0], m, lv, count=bands, turn=[0, 90, 0], **k)


# ------------------------------------------------------------------ the steel guardrail
def wave(ridges, lift=0.0, ease=0.014):
    """The rolled beam, about its middle: ridges 83 mm deep every 174 mm, the sheet drawn 6 mm thick."""
    face = []
    for k in range(ridges):
        y = (k - (ridges - 1) / 2) * 0.174
        face += [(-0.0415, y - 0.069), (0.0415, y - 0.028), (0.0415, y + 0.028), (-0.0415, y + 0.069)]
    line = lambda dz, pts: [[round(z + dz, 4), round(y, 4), 0 if n in (0, len(pts) - 1) else ease] for n, (z, y) in enumerate(pts)]
    return line(lift, face) + line(lift - 0.006, face[::-1])


def led(n, lift, f):
    """The end of a single beam, f(outline, when): it is drawn turned round at the start of a run, and there the outline is led the other way."""
    return [f(wave(n, lift), "turn < 90"), f(flip(wave(n, lift)), "turn >= 90")]


RIDGES = ((0, 2), (1, 3))  # the choice of beam and how many ridges it has


def each_beam(f):
    """The three places a beam may stand, for both beams: f(outline, z, side, ridges) -> parts."""
    return [when_(f"beam == {b} && sides == {s}", f(wave(n) if way > 0 else flip(wave(n)), z, way, n)) for b, n in RIDGES for s, z, way in ((0, "0", 1), (1, "0.2725", 1), (1, "-0.2725", -1))]


CEE = [[-0.03, -0.075], [0.03, -0.075], [0.03, -0.069], [-0.024, -0.069], [-0.024, 0.069], [0.03, 0.069], [0.03, 0.075], [-0.03, 0.075]]
SET = "0.4"  # how far from a corner or an end the beams of a double rail stop: the corner and the end carry them on
long_ = lambda z: "len" if z == "0" else f"max(0.05, len - 2 * {SET})"
guard = recipe("guardrail", "Steel guardrail", NBR_V + "market sizes: two-wave beam 31 cm high, 8 cm deep and 3 mm thick, top at 75 cm above the ground, C post of 15 x 6 cm every 2 or 4 m, spacer of 15 cm, splice with 8 bolts", ["len", "h", "sides == 0 ? 0.7 : 0.64"],
    [H(0.75, 0.65, 1.15), length("bay", "Distância entre postes", "Post spacing", 2, 1, 4, step=0.5), choice("sides", "Lâminas", "Beams", "single", ("single", "De um lado", "One side"), ("double", "Dos dois lados", "Both sides")), choice("beam", "Perfil da lâmina", "Beam section", "w", ("w", "Duas ondas", "Two ridges"), ("thrie", "Três ondas", "Three ridges")), choice("tail", "Pontas", "Ends", "buried", ("buried", "Descem até o chão", "Turned down to the ground"), ("nose", "Arredondadas", "Rounded"), ("cut", "Retas", "Plain")), length("tl", "Comprimento da ponta", "End length", 2.6, 1.5, 6, step=0.1, when="tail == 0"), switch("eyes", "Refletivos", "Reflectors", True), METAL("galvanised", "Lâmina", "Beam"), METAL("galvanised", "Postes", "Posts", "post_m")],
    [each_beam(lambda pts, z, way, n: [profile(pts, long_(z), [0, "yb", z], "metal", MID), profile(wave(n, 0.003, 0) if way > 0 else flip(wave(n, 0.003, 0)), 0.34, [MIDS, "yb", z], "metal", NEAR, count="spans"), box(long_(z), n * 0.174 - 0.036, 0.07, [0, f"yb - {n * 0.087 - 0.018:.3f}", z], "metal", FAR, hide="left right"),
                                       bolt(0.012, 0.008, f"{MIDS.replace('i +', 'floor(i / %d) +' % (4 * n))} + (floor(i / {n}) % 4 - 1.5) * 0.075", f"yb + (i % {n} - {(n - 1) / 2}) * 0.174", f"{z} + {way * 0.0475}", count=f"spans * {4 * n}"),
                                       box(0.1, 0.034, 0.014, [f"{MIDS} + 0.24", f"yb - 0.017 + {0 if n == 2 else 0.087}", f"{z} - {way * 0.0345}"], "safety_yellow", MID, count="eyes ? spans : 0", round=0.003), stand(CEE, f"{n * 0.174 - 0.13:.3f}", MIDS, f"yb - {n * 0.087 - 0.065:.3f}", "post_m", MID, z=f"{z} - {way * 0.1225}", count="spans")]),
     stand(CEE, "h - 0.03", MIDS, 0, "post_m", ALL, z="sides == 0 ? -0.2725 : 0", count="spans")],
    dict(**SPANS, nr="beam == 0 ? 2 : 3", hb="nr * 0.087 - 0.018", yb="h - hb"),
    corner=[each_beam(lambda pts, z, way, n: [bent_rail(pts, z, "yb", "metal", SET)] if z != "0" else [part("tube", "metal", ALL, [0, "yb", 0], points=wave(n, 0.004), path=[[-0.12, 0, 0], [0, 0, 0], ["0.12 * cos(turn)", 0, "-0.12 * sin(turn)"]])])],
    end=[each_beam(lambda pts, z, way, n: [part("tube", "metal", ALL, [0, "yb", z], points=pts, path=[[f"-{SET}", 0, 0], [0.05, 0, 0], ["tl", "-yb - 0.07", 0]], bend=1.2, when="tail == 0"), profile(pts, SET, [f"-{SET} / 2", "yb", z], "metal", ALL, when="tail > 0")] if z != "0" else
                   [led(n, 0, lambda o, way_: part("tube", "metal", ALL, [0, "yb", 0], points=o, path=[[0, 0, 0], [0.05, 0, 0], ["tl", "-yb - 0.07", 0]], bend=1.2, when=f"tail == 0 && {way_}")), led(n, 0.004, lambda o, way_: profile(o, 0.16, [-0.04, "yb", 0], "metal", ALL, when=f"tail < 2 && {way_}"))])]
    + [box(0.6, 0.12, "sides == 0 ? 0.5 : 0.9", ["tl - 0.05", 0, 0], "concrete_fair", ALL, when="tail == 0", round=0.015),
       when_("tail == 1 && sides == 0", [prism(0.006, [[0, "-hb"], [0.2, "-hb - 0.045"], [0.36, "-hb - 0.02", 0.12], [0.36, "hb + 0.02", 0.12], [0.2, "hb + 0.045"], [0, "hb"]], [0, "yb", 0], "metal", ALL), cyl(0.04, 0.24, [0.119, "yb - 0.12 + (i - (nr - 1) / 2) * 0.174", 0], "metal", MID, count="nr", top=0.002, turn=[0, 0, -90]), bolt(0.012, 0.02, "0.05 + 0.1 * floor(i / 2)", f"yb + {sx} * (hb - 0.03)", 0, count=4)]),
       *[part("tube", "metal", ALL, [0, "yb", 0], points=wave(n), path=[[0, 0, 0.2725], [0.31, 0, 0.2725], [0.31, 0, -0.2725], [0, 0, -0.2725]], bend=0.26, when=f"tail == 1 && sides == 1 && beam == {b}") for b, n in RIDGES]], over=0.02, loose=True, facts=[fact("posts", "Postes no trecho", "Posts in the run", "spans"), fact("spacing", "Distância real entre postes", "Actual spacing", "span", "m")])
# ------------------------------------------------------------------ concrete
NJ = [["-zb", "ys"], ["zb", "ys"], ["zb", 0.075, 0.01], ["zu", "yu", 0.04], ["tp", "h", 0.02], ["-tp", "h", 0.02], ["-zu", "yu", 0.04], ["-zb", 0.075, 0.01]]
MX = "-len / 2 + mod * ({} + 0.5)"
jersey = recipe("jersey_barrier", "Concrete barrier", NBR_V + "market sizes: New Jersey profile 81 cm high, 60 cm at the base and 15 cm at the top, straight foot of 7.5 cm and break at 33 cm; precast module of 3 to 4 m with a joint of 1 to 2 cm and a water passage at the base", ["len", "h", "2 * zb"],
    [H(0.81, 0.7, 1.4), length("module", "Comprimento do módulo", "Module length", 3, 1.5, 6, step=0.25), choice("form", "Perfil", "Profile", "jersey", ("jersey", "New Jersey", "New Jersey"), ("f", "Perfil F", "F shape"), ("slope", "Face única", "Single slope")), switch("drains", "Passagens de água", "Drainage slots", True), switch("hooks", "Alças de içamento", "Lifting loops", True), switch("eyes", "Refletivos", "Reflectors", True), switch("marker", "Marcador nas pontas", "End markers", True), STONE("concrete_fair", "Concreto", "Concrete")],
    [profile(NJ, "mod - 0.014", [MX.format("i"), 0, 0], "stone", ALL, count="nm", round=0.008, joined=True), box("(q == 1 ? mod / 2 : mod / 4) - 0.42 + (q == 1 ? 0 : 0.203)", "ys", "2 * zb", [MX.format("floor(i / 3)") + " + (q - 1) * (mod * 3 / 8 + 0.0995)", 0, 0], "stone", MID, let=dict(q="i % 3"), count="drains ? nm * 3 : 0", hide="top bottom", joined=True),
     tube(0.007, [[-0.06, -0.01, 0], [-0.06, 0.055, 0], [0.06, 0.055, 0], [0.06, -0.01, 0]], [MX.format("floor(i / 2)") + f" + {sx} * mod * 0.28", "h", 0], "steel", NEAR, count="hooks ? nm * 2 : 0", bend=0.045), box(0.09, 0.012, 0.1, [MX.format("i"), "h - 0.001", 0], "rubber", NEAR, count="eyes ? nm : 0", round=0.003), box(0.022, 0.075, 0.09, [MX.format("i"), "h + 0.01", 0], "plastic_white", MID, count="eyes ? nm : 0", round=0.004), box(0.026, 0.05, 0.07, [MX.format("i"), "h + 0.022", 0], "safety_yellow", NEAR, count="eyes ? nm : 0", round=0.002)],
    dict(nm="max(1, round(len / module))", mod="len / nm", ys="drains ? 0.06 : 0", tp="form == 0 ? 0.075 : 0.1", yu="form == 0 ? 0.33 : form == 1 ? 0.255 : 0.4", zb="form == 2 ? tp + (h - 0.075) * 0.19 : tp + (h - yu) * 0.105 + (form == 0 ? 0.175 : 0.126)", zu="form == 2 ? tp + (h - yu) * 0.19 : tp + (h - yu) * 0.105"),
    corner=[lathe([[0, 0], ["zb + 0.002", 0], ["zb + 0.002", 0.075], ["zu + 0.002", "yu"], ["tp + 0.002", "h + 0.002"], [0, "h + 0.002"]], [0, 0, 0], "stone", ALL, when="abs(turn) > 0.5")], end=when_("marker", [box(0.05, 0.95, 0.05, [0.075, 0.05, 0], "galvanised", ALL, round=0.004), box(0.13, 0.05, 0.03, [0.03, "0.3 + 0.35 * i", 0], "galvanised", MID, count=2), box(0.006, 0.62, 0.32, [0.104, 0.36, 0], "safety_yellow", ALL, round=0.002), chevrons("0.3", "0.6", 0.1075, 0.37)]), over=0.1, loose=True, facts=[fact("modules", "Módulos no trecho", "Modules in the run", "nm"), fact("base", "Largura da base", "Width at the foot", "2 * zb", "m")])

# ------------------------------------------------------------------ the crash cushion
CC = "0.45"
RIB = wave(3, 0, 0.012)
frame_, hole_ = [["-w / 2 + 0.05", 0], ["w / 2 - 0.05", 0], ["w / 2 - 0.05", "h - 0.1"], ["-w / 2 + 0.05", "h - 0.1"]], lambda a, b: [["-w / 2 + 0.11", a], ["w / 2 - 0.11", a], ["w / 2 - 0.11", b], ["-w / 2 + 0.11", b]]
sp, cp, ep = posted(lambda x, c, t: prism(0.05, frame_, [x, 0.07, 0], "metal", ALL, holes=[hole_(0.07, "h * 0.5 - 0.08"), hole_("h * 0.5 - 0.02", "h - 0.16")], count=c, turn=[0, f"90 + ({yaw(t)})", 0], round=0.003),
                    lambda x, c, t: box(0.16, 0.012, "w - 0.02", [x, 0.06, 0], "metal", MID, count=c, turn=t, round=0.002), back="0.03")
cushion = recipe("crash_cushion", "Crash cushion", NBR_V + "market sizes: crash cushion of 2.5 to 9 m by 60 cm to 1.10 m wide and 80 cm high, steel frames every 90 cm on an anchored rail, cartridges that crush between them, side panels that slide over one another", ["len", "h", "w + 0.12"],
    [H(0.84, 0.75, 1.1), length("w", "Largura", "Width", 0.66, 0.55, 1.2, "z", at=["0", "h * 0.6", "w / 2"]), length("bay", "Distância entre quadros", "Frame spacing", 0.9, 0.6, 1.2, step=0.05), switch("panels", "Painéis laterais", "Side panels", True), METAL("galvanised", "Quadros e painéis", "Frames and panels"), PLASTIC("cell", "Cartuchos", "Cartridges", "plastic_white"), COLOUR("nose", "Ponta", "Nose", "safety_yellow")],
    [sp, box("len", 0.02, "w * 0.6", [0, 0, 0], "metal", MID, hide="left right bottom", grain="x"), box("len", 0.04, 0.05, [0, 0.02, f"{sx} * w * 0.16"], "metal", MID, count=2, hide="left right bottom", grain="x"), cyl(0.014, 0.014, ["-len / 2 + span * (floor(i / 4) + (i % 4 < 2 ? 0.25 : 0.75))", 0.02, f"{sx} * w * 0.25"], "steel", NEAR, count="spans * 4"),
     box("span - 0.09", "h - 0.36", "w - 0.26", [MIDS, 0.16, 0], "cell", ALL, count="spans", round=0.018), box("span * 0.5", 0.006, "w * 0.3", [MIDS, "h - 0.203", 0], "safety_yellow", NEAR, count="spans", round=0.002), box("(span - 0.09) + 0.006", 0.016, "w - 0.254", [MIDS, "0.16 + (h - 0.36) * 0.86", 0], "plastic_grey", NEAR, count="spans"),
     when_("panels", [prism("pl + 0.1", pts, [f"-len / 2 + {CC} + pl * (i + 0.5)", "h - 0.32", f"{s} * (w / 2 + 0.008)"], "metal", MID, count="spans", turn=[0, f"-90 + {s} * 0.9", 0]) for s, pts in ((1, RIB), (-1, flip(RIB)))]), when_("panels", [box("len - 0.02", 0.48, 0.05, [0, "h - 0.56", f"{sx} * (w / 2 + 0.008)"], "metal", FAR, count=2, hide="left right"), bolt(0.018, 0.02, f"-len / 2 + {CC} + pl * (floor(i / 4) + 0.06)", "h - 0.32 + (i % 4 < 2 ? 0.087 : -0.087)", f"{sx} * (w / 2 - 0.015)", count="spans * 4")])],
    dict(**SPANS, pl=f"max(0.02, len - 2 * {CC}) / spans"),
    corner=[cp, cyl("w * 0.3", 0.021, [0, 0, 0], "metal", MID, when="abs(turn) > 0.5", hide="bottom"), when_("panels", [bent_rail(pts, f"{s} * (w / 2 + 0.012)", "h - 0.32", "metal", CC) for s, pts in ((1, RIB), (-1, flip(RIB)))])],
    end=[ep, when_("panels", [profile(pts, f"{CC} + 0.02", [f"-{CC} / 2", "h - 0.32", f"{s} * (w / 2 + 0.012)"], "metal", ALL) for s, pts in ((1, RIB), (-1, flip(RIB)))]), when_("turn >= 90", [upright([[0, "-w / 2 - 0.02"], [0.42, "-w / 2 - 0.02", 0.17], [0.42, "w / 2 + 0.02", 0.17], [0, "w / 2 + 0.02"]], "h - 0.1", [0, 0.08, 0], "nose", ALL, round=0.012), upright([[0.01, "-w / 2 + 0.03"], [0.36, "-w / 2 + 0.03", 0.15], [0.36, "w / 2 - 0.03", 0.15], [0.01, "w / 2 - 0.03"]], 0.08, [0, 0, 0], "rubber", MID), chevrons("w - 0.32", "h - 0.18", 0.4205, 0.12)]),
         # the other end does not give way: a concrete block at the head of the wall or pier it stands before, bolted to the last frame
         when_("turn < 90", [upright([[0.03, "-w / 2 + 0.05"], [0.5, "-w / 2 + 0.05"], [0.5, "w / 2 - 0.05"], [0.03, "w / 2 - 0.05"]], "h - 0.04", [0, 0, 0], "concrete_fair", ALL, round=0.02), box(0.012, "h - 0.3", "w - 0.24", [0.026, 0.14, 0], "metal", MID), cyl(0.016, 0.02, [0.036, f"0.24 + (h - 0.5) * floor(i / 2)", f"{sx} * (w / 2 - 0.16)"], "steel", NEAR, count=4, turn=[0, 0, -90])])],
    over=0.03, loose=True, facts=[fact("cells", "Cartuchos", "Cartridges", "spans"), fact("frames", "Quadros", "Frames", "spans + 1")])

# ------------------------------------------------------------------ noise
EYE = [[-0.08, -0.08], [0.08, -0.08], [0.08, -0.066], [0.006, -0.066], [0.006, 0.066], [0.08, 0.066], [0.08, 0.08], [-0.08, 0.08], [-0.08, 0.066], [-0.006, 0.066], [-0.006, -0.066], [-0.08, -0.066]]
sp, cp, ep = posted(lambda x, c, t: stand(EYE, "h", x, 0, "metal", ALL, yaw(t), count=c), lambda x, c, t: box(0.3, 0.02, 0.3, [x, 0, 0], "metal", MID, count=c, turn=t, round=0.003), lambda x, c, t: cyl(0.014, 0.022, [f"{x} + 0.115", 0.02, 0.115], "steel", NEAR, count=c), back="0.08")
RIBS = [q for k in range(4) for q in ([0.036, f"rh * {0.04 + 0.24 * k:.2f}"], [0.052, f"rh * {0.07 + 0.24 * k:.2f}"], [0.052, f"rh * {0.21 + 0.24 * k:.2f}"], [0.036, f"rh * {0.24 + 0.24 * k:.2f}"])]
noise = recipe("noise_barrier", "Noise barrier", M + "noise barrier 2 to 6 m high, H profiles of 16 cm every 3 to 5 m, panels slotted between the flanges: perforated metal cassette of 50 cm, concrete panel of 1 m, timber or acrylic; concrete base of 30 cm to 1 m", ["len", "h", "0.3"],
    [H(3.4, 2, 6), length("bay", "Distância entre postes", "Post spacing", 3, 2, 5, step=0.25), choice("kind", "Painel", "Panel", "metal", ("metal", "Metal perfurado", "Perforated metal"), ("concrete", "Concreto", "Concrete"), ("timber", "Madeira", "Timber"), ("clear", "Transparente", "Clear")), ratio("share", "Parte transparente em cima", "Clear part at the top", 0.35, 0, 0.8, when="kind < 3"), length("base", "Altura da base", "Plinth height", 0.4, 0.2, 1.2, step=0.05), stuff("front", "Painel de metal", "Metal panel", "lacquer_sage", "paint metal", "kind == 0"), stuff("wood", "Painel de madeira", "Timber panel", "teak", "wood", "kind == 2"), STONE("concrete_fair", "Concreto", "Concrete"), stuff("glass", "Parte transparente", "Clear part", "glass_blue", "glass", "kind == 3 || share > 0"), METAL("galvanised", "Postes", "Posts")],
    [sp, box("span - 0.012", "base", 0.13, [MIDS, 0, 0], "stone", ALL, count="spans", hide="left right", joined=True),
     when_("kind == 0", [profile([[-0.05, 0.002], [0.036, 0.002], *RIBS, [0.036, "rh - 0.002"], [-0.05, "rh - 0.002"]], "span - 0.014", ["-len / 2 + span * (floor(i / nr) + 0.5)", "base + rh * (i % nr)", 0], "front", MID, count="solid > 0.1 ? spans * nr : 0"), box("span - 0.014", "solid", 0.09, [MIDS, "base", 0], "front", FAR, count="solid > 0.1 ? spans : 0", hide="left right")]),
     when_("kind == 1 && solid > 0.1", [box("span - 0.014", "solid / nc - 0.008", 0.09, ["-len / 2 + span * (floor(i / nc) + 0.5)", "base + 0.004 + solid / nc * (i % nc)", -0.01], "stone", ALL, count="spans * nc", round=0.004, hide="left right", joined=True), box(0.1, "solid / nc - 0.05", 0.024, ["-len / 2 + span * floor(q / nv) + 0.14 + (span - 0.28) * (q % nv + 0.5) / nv", "base + 0.025 + solid / nc * (i % nc)", 0.045], "stone", MID, let=dict(q="floor(i / nc)"), count="spans * nv * nc", hide="back", round=0.008, joined=True)]),
     when_("kind == 2 && solid > 0.1", [box("(span - 0.17) / nb - 0.006", "solid - 0.01", 0.024, ["-len / 2 + span * floor(i / nb) + 0.085 + (span - 0.17) * (i % nb + 0.5) / nb", "base + 0.005", 0.034], "wood", MID, count="spans * nb", round=0.003, grain="y"), box("span - 0.014", "solid - 0.01", 0.05, [MIDS, "base + 0.005", -0.004], "wood", ALL, count="spans", hide="left right", grain="x"), box("span - 0.17", 0.09, 0.02, ["-len / 2 + span * (floor(i / nt) + 0.5)", "base + 0.12 + (solid - 0.33) * (i % nt) / (nt - 1)", 0.056], "wood", MID, count="solid > 0.5 ? spans * nt : 0", round=0.003, grain="x")]),
     when_("up > 0.2", [box("span - 0.014", "up - 0.02", 0.02, [MIDS, "base + solid + 0.01", 0], "glass", ALL, count="spans", hide="left right"), box("span - 0.014", 0.05, 0.05, ["-len / 2 + span * (floor(i / 2) + 0.5)", "i % 2 == 0 ? base + solid : h - 0.08", 0], "metal", ALL, count="spans * 2", hide="left right", round=0.003), box(0.03, "up - 0.13", 0.05, ["-len / 2 + span * (floor(i / (nm - 1)) + (i % (nm - 1) + 1) / nm)", "base + solid + 0.05", 0], "metal", MID, count="spans * (nm - 1)", hide="top bottom", round=0.003)]),
     box("span - 0.014", 0.03, 0.12, [MIDS, "h - 0.03", 0], "metal", ALL, count="spans", hide="left right", round=0.004)],
    dict(**SPANS, body="h - base - 0.03", solid="kind == 3 ? 0 : body * (1 - share)", up="body - solid", nr="max(1, round(solid / 0.5))", rh="solid / nr", nc="max(1, round(solid / 1))", nv="max(3, round((span - 0.28) / 0.24))", nb="max(4, round((span - 0.17) / 0.14))", nt="max(2, round(solid / 1.2) + 1)", nm="max(2, round(span / 1.5))"),
    corner=[cp, box(0.166, "h + 0.002", 0.166, [0, 0, 0], "metal", ALL, when="abs(turn) > 0.5", round=0.006)], end=ep, over=0.02, loose=True, facts=[posts_fact, fact("area", "Área do trecho", "Area of the run", "len * h", "m2")])

# ------------------------------------------------------------------ railings of the pavement
sp, cp, ep = posted(lambda x, c, t: cyl(0.038, "h - 0.035", [x, 0, 0], "metal", ALL, count=c), lambda x, c, t: lathe([[0, -0.012], [0.047, -0.012], [0.047, 0.004], [0.034, 0.012], [0.042, 0.03], [0.026, 0.055], [0, 0.062]], [x, "h - 0.035", 0], "metal", ALL, count=c), lambda x, c, t: lathe([[0.038, 0], [0.07, 0], [0.07, 0.03], [0.045, 0.05], [0.045, 0.11], [0.038, 0.115]], [x, 0, 0], "metal", ALL, count=c), back="0.038")
FX = "-len / 2 + span * ({} + 0.5)"
ped = recipe("pedestrian_railing", "Pedestrian railing", M + "pavement railing of 90 cm to 1.20 m, panels of 1.50 to 2.00 m in 1 1/2 in tube with curved corners, bars of 16 mm with gaps of up to 11 cm, anchored post of 3 in", ["len", "h + 0.03", "0.16"],
    [H(1.05, 0.8, 1.4), BAY(1.75, 1, 2.5), choice("style", "Desenho", "Pattern", "bars", ("bars", "Barras em pé", "Upright bars"), ("cross", "Em X", "Crossed"), ("rails", "Tubos deitados", "Level tubes"), ("sheet", "Chapa perfurada", "Perforated sheet")), length("gap", "Vão entre barras", "Gap between bars", 0.11, 0.07, 0.15, when="style == 0"), switch("eyes", "Refletivos nos montantes", "Reflectors on the posts", True), METAL("painted_navy", "Metal", "Metal", k="metal paint"), stuff("mark", "Refletivos", "Reflectors", "signal_white", "paint", "eyes")],
    [sp, tube(0.021, [["-fw / 2", "fy", 0], ["fw / 2", "fy", 0], ["fw / 2", "fh", 0], ["-fw / 2", "fh", 0], ["-fw / 2", "fy", 0]], [FX.format("i"), 0, 0], "metal", ALL, count="spans", bend=0.09), box(0.055, 0.035, 0.012, ["-len / 2 + span * floor(i / 4) + (i % 4 < 2 ? 0.055 : span - 0.055)", "i % 2 == 0 ? fy + 0.12 : fh - 0.16", 0], "metal", MID, count="spans * 4", hide="left right"),
     cyl(0.008, "fh - fy", ["-len / 2 + span * (floor(i / nb) + 0.5) + fw * ((i % nb + 1) / (nb + 1) - 0.5)", "fy", 0], "metal", MID, count="style == 0 ? spans * nb : 0", hide="top bottom"), box(0.03, "fh - fy", 0.014, ["-len / 2 + span * (floor(i / few) + 0.5) + fw * ((i % few + 0.5) / few - 0.5)", "fy", 0], "metal", FAR, count="style == 0 ? spans * few : 0", hide="left right top bottom"),
     when_("style == 1", [bar(0.011, [["-cw / 2", "fy", 0], ["cw / 2", "fh", 0]], ["-len / 2 + span * (floor(i / (2 * nx)) + 0.5) + cw * (floor(i / 2) % nx - (nx - 1) / 2)", 0, "i % 2 == 0 ? 0.0112 : -0.0112"], "metal", ALL, count="spans * nx * 2", turn=[0, "i % 2 == 0 ? 0 : 180", 0]), box(0.022, "fh - fy", 0.022, ["-len / 2 + span * (floor(i / max(1, nx - 1)) + 0.5) + cw * (i % max(1, nx - 1) - (nx - 2) / 2)", "fy", 0], "metal", ALL, count="spans * (nx - 1)", hide="top bottom", grain="y"), cyl(0.03, 0.05, ["-len / 2 + span * (floor(i / nx) + 0.5) + cw * (i % nx - (nx - 1) / 2)", "(fy + fh) / 2 - 0.025", 0], "metal", MID, count="spans * nx", turn=[90, 0, 0], round=0.004)]),
     tube(0.014, [["-fw / 2", 0, 0], ["fw / 2", 0, 0]], [FX.format("floor(i / nr)"), "fy + (fh - fy) * (i % nr + 1) / (nr + 1)", 0], "metal", ALL, count="style == 2 ? spans * nr : 0"), when_("style == 3", [prism(0.003, [["-fw / 2", "fy", 0.08], ["fw / 2", "fy", 0.08], ["fw / 2", "fh", 0.08], ["-fw / 2", "fh", 0.08]], [FX.format("i"), 0, 0], "metal", ALL, count="spans"), box(0.05, 0.05, "0.0044", [FX.format("floor(i / (nh * nv))") + " + (i % nh - (nh - 1) / 2) * fw / (nh + 0.6)", "fy + (fh - fy) * (floor(i % (nh * nv) / nh) + 0.8) / (nv + 0.6) - 0.025", 0], "shadow_gap", NEAR, count="spans * nh * nv", hide="left right top bottom")]),
     lathe([[0.0385, 0], [0.0395, 0], [0.0395, 0.07], [0.0385, 0.07]], [X, "h - 0.2", 0], "mark", ALL, count="eyes ? spans - 1 : 0")],
    dict(**SPANS, fw="span - 0.17", fy="0.16", fh="h - 0.07", nb="max(2, min(floor(400 / spans), ceil(fw / (gap + 0.016)) - 1))", few="ceil(nb / 2)", nx="max(1, round(fw / 0.9))", cw="fw / nx", nr="max(2, round((fh - fy) / 0.2) - 1)", nh="max(3, round(fw / 0.13))", nv="max(3, round((fh - fy) / 0.13))"),
    corner=[cp, lathe([[0.0385, 0], [0.0395, 0], [0.0395, 0.07], [0.0385, 0.07]], [0, "h - 0.2", 0], "mark", ALL, when="eyes")], end=[ep, lathe([[0.0385, 0], [0.0395, 0], [0.0395, 0.07], [0.0385, 0.07]], [-0.038, "h - 0.2", 0], "mark", ALL, when="eyes")], over=0.02, loose=True, facts=[posts_fact, fact("gap_real", "Vão real entre barras", "Actual gap", "fw / (nb + 1) - 0.016", "m", when="style == 0")])

# ------------------------------------------------------------------ the flexible posts
def markers(x, c, t):
    """One delineator, wherever the run asks for it: its base, its post and its bands."""
    a, k = yaw(t), dict(count=c)
    of = lambda cond: f"({c}) * ({cond})" if c else cond  # how many of them, when the form is this one
    band = lambda f, per: f(f"floor(i / {per})")
    many = lambda per, cond: f"({c or 1}) * ({per}) * ({cond})"
    xx = lambda i: x.replace("(i + 1)", f"({i} + 1)")
    by = f"y0 + hb - 0.11 - 0.13 * (i % nbd)"
    return [lathe([[0, 0], [0.1, 0], [0.1, 0.012], [0.062, 0.03], [0.045, 0.05], [0, 0.05]], [x, "y0", 0], "rubber", ALL, **k), cyl(0.009, 0.006, [f"{xx('floor(i / 2)')} + {sx} * 0.078", "y0 + 0.014", 0], "steel", NEAR, count=many(2, "1")),
            cyl(0.04, "hb - 0.045", [x, "y0 + 0.045", 0], "post", ALL, count=of("form == 0"), top=0.036, round=0.012), lathe([[0.03, 0], [0.0402, 0], [0.0402, 0.075], [0.03, 0.075]], [xx("floor(i / nbd)"), by, 0], "band", ALL, count=many("nbd", "form == 0")),
            prism("hb - 0.045", [[-0.055, -0.02, 0.012], [0.055, -0.02, 0.012], [0.055, 0.02, 0.012], [-0.055, 0.02, 0.012]], [x, "y0 + 0.045 + (hb - 0.045) / 2", 0], "post", ALL, count=of("form == 1"), turn=[-90, f"90 + ({a})", 0], round=0.008), box(0.044, 0.075, 0.086, [xx("floor(i / nbd)"), by, 0], "band", ALL, count=many("nbd", "form == 1"), turn=[0, a, 0], round=0.002),
            cyl(0.032, "hb - 0.13", [x, "y0 + 0.045", 0], "post", ALL, count=of("form == 2"), top=0.028), lathe([[0.02, 0], [0.0325, 0], [0.0325, 0.075], [0.02, 0.075]], [xx("floor(i / nbd)"), f"{by} - 0.08", 0], "band", ALL, count=many("nbd", "form == 2")), tube(0.0125, [[0, 0, 0], [0, 0.03, -0.045], [0, 0.09, -0.045], [0, 0.09, 0.045], [0, 0.03, 0.045], [0, 0, 0]], [x, "y0 + hb - 0.1", 0], "post", ALL, count=of("form == 2"), bend=0.03, turn=[0, a, 0])]


straight, corner_, ends_ = markers(X, "(spans - 1)", None), markers("0", None, [0, "turn / 2", 0]), markers("-0.1", None, None)
KERB = [[-0.09, 0], [0.09, 0], [0.06, 0.055, 0.015], [-0.06, 0.055, 0.015]]
delin = recipe("delineator", "Flexible delineator", M + "flexible bollard of 45 cm to 1.00 m with a bolted base of 20 cm, 2 to 3 reflective bands of 7.5 cm, one every 1 to 5 m; rubber lane separator of 18 x 6 cm in pieces of 50 cm to 1 m; road studs of 10 x 10 x 2 cm", ["len", "h", "0.2"],
    [H(0.78, 0.4, 1.2), length("bay", "Distância entre balizadores", "Spacing", 1.5, 0.5, 5, step=0.25), choice("form", "Modelo", "Model", "tube", ("tube", "Cilíndrico", "Round"), ("blade", "Lâmina", "Blade"), ("loop", "Com alça", "With a loop")), count("bands", "Faixas refletivas", "Reflective bands", 2, 1, 4), choice("low", "No chão, entre eles", "On the ground between them", "studs", ("studs", "Tachas refletivas", "Reflective studs"), ("kerb", "Segregador de borracha", "Rubber kerb"), ("line", "Faixa pintada", "Painted line")), PLASTIC("post", "Balizador", "Post", "plastic_orange"), stuff("band", "Faixas", "Bands", "signal_white", "paint")],
    [straight, when_("low == 1", [profile(KERB, "kl - 0.012", ["-len / 2 + 0.1 + kl * (i + 0.5)", 0, 0], ["rubber", "safety_yellow"], ALL, count="nk", pick="i % 2", round=0.006)]), box("len", 0.003, 0.1, [0, 0, 0], "road_paint", ALL, when="low == 2", hide="left right bottom"),
     when_("low == 0", [box(0.1, 0.022, 0.1, [MIDS, 0, 0], "plastic_white", ALL, count="spans", round=0.008, hide="bottom"), box(0.012, 0.012, 0.08, [f"{MIDS.replace('i +', 'floor(i / 2) +')} + {sx} * 0.0475", 0.005, 0], "safety_yellow", NEAR, count="spans * 2", round=0.002)])],
    dict(**SPANS, y0="low == 1 ? 0.055 : 0", hb="h - y0", nbd="max(1, min(bands, floor((hb - 0.12) / 0.13)))", nk="max(1, 2 * round((len - 0.2) / 1.0) - 1)", kl="max(0.05, len - 0.2) / nk"), corner=[corner_, cyl(0.1, 0.0555, [0, 0, 0], "rubber", ALL, when="low == 1", top=0.075)], end=[ends_, cyl(0.1, 0.0555, [-0.1, 0, 0], "rubber", ALL, when="low == 1", top=0.075)], over=0.02, loose=True, facts=[fact("posts", "Balizadores no trecho", "Posts in the run", "spans + 1"), fact("spacing", "Distância real", "Actual spacing", "span", "m")])

# ------------------------------------------------------------------ plastic barriers filled with water
LOW = [["-d / 2", 0.09], ["d / 2", 0.09], ["d / 2", 0.2, 0.03], ["d * 0.27", 0.44, 0.06], ["d * 0.24", 0.47], ["-d * 0.24", 0.47], ["-d * 0.27", 0.44, 0.06], ["-d / 2", 0.2, 0.03]]
WALL = [["-mb / 2", 0.45], ["mb / 2", 0.45], ["mb / 2", "h - 0.02", 0.05], ["mb / 2 - 0.12", "h - 0.02", 0.02], ["mb / 2 - 0.16", "h", 0.02], ["-mb / 2 + 0.16", "h", 0.02], ["-mb / 2 + 0.12", "h - 0.02", 0.02], ["-mb / 2", "h - 0.02", 0.05]]
slot = lambda s: [[f"{s} * mb * 0.24 - mb * 0.13", 0.56, 0.05], [f"{s} * mb * 0.24 + mb * 0.13", 0.56, 0.05], [f"{s} * mb * 0.24 + mb * 0.13", "h - 0.14", 0.05], [f"{s} * mb * 0.24 - mb * 0.13", "h - 0.14", 0.05]]
WB = "-len / 2 + mod * ({} + 0.5)"
water = recipe("water_barrier", "Water-filled barrier", M + "polyethylene barrier of 1.00 to 2.00 m by 80 cm to 1.10 m high and 40 to 60 cm at the base, male and female joint with a pin, filling mouth of 10 cm at the top, drain at the base, 10 to 20 kg empty and 200 to 600 kg full", ["len", "h", "d"],
    [H(0.95, 0.8, 1.2), length("d", "Largura da base", "Base width", 0.48, 0.36, 0.7, "z", at=["0", "0.2", "d / 2"]), length("module", "Comprimento do módulo", "Module length", 1.25, 0.9, 2.2, step=0.05), switch("bandsw", "Faixa refletiva", "Reflective strip", True), PLASTIC("one", "Cor de um módulo", "One colour", "plastic_orange"), PLASTIC("two", "Cor do outro", "The other colour", "plastic_white")],
    [profile(LOW, "mb", [WB.format("i"), 0, 0], ["one", "two"], ALL, count="nm", pick="i % 2", round=0.02), prism("d * 0.44", WALL, [WB.format("i"), 0, 0], ["one", "two"], ALL, count="nm", pick="i % 2", holes=[slot(-1), slot(1)], round=0.018),
     box("q == 1 ? mb * 0.26 : mb * 0.17", 0.1, "d - 0.004", [WB.format("floor(i / 3)") + " + (q - 1) * mb * 0.415", 0, 0], ["one", "two"], MID, let=dict(q="i % 3"), count="nm * 3", pick="floor(i / 3) % 2", round=0.01, hide="top"),
     cyl(0.075, "h - 0.12", ["-len / 2 + mod * (i + 1)", 0.06, 0], "one", MID, count="nm - 1", round=0.012), cyl(0.018, 0.05, ["-len / 2 + mod * (i + 1)", "h - 0.062", 0], "steel", NEAR, count="nm - 1", round=0.004),
     cyl(0.055, 0.022, [WB.format("i"), "h - 0.002", 0], "plastic_black", MID, count="nm", round=0.005), box(0.07, 0.014, 0.016, [WB.format("i"), "h + 0.019", 0], "plastic_black", NEAR, count="nm", round=0.003), cyl(0.026, 0.02, [WB.format("i"), 0.135, "d / 2 - 0.004"], "plastic_black", NEAR, count="nm", turn=[90, 0, 0], round=0.004),
     box("mb * 0.6", 0.05, 0.002, [WB.format("floor(i / 2)"), "h - 0.105", f"{sx} * (d * 0.22 + 0.0012)"], ["two", "one"], MID, count="bandsw ? nm * 2 : 0", pick="floor(i / 2) % 2", round=0.0008)],
    dict(nm="max(1, round(len / module))", mod="len / nm", mb="mod - 0.05"), corner=[cyl(0.075, "h - 0.12", [0, 0.06, 0], "one", ALL, round=0.012), cyl(0.018, 0.05, [0, "h - 0.062", 0], "steel", NEAR, round=0.004)], over=0.035, loose=True, facts=[fact("modules", "Módulos no trecho", "Modules in the run", "nm"), fact("water", "Água para encher", "Water to fill", "len * (d * 0.32 + (h - 0.45) * d * 0.3) * 1000", "l")])

# ------------------------------------------------------------------ crowds
GX = "-len / 2 + mod * ({} + 0.5)"
crowd = recipe("crowd_barrier", "Crowd barrier", M + "barricade of 2.00 to 2.50 m by 1.10 m, 1 1/2 in tube with curved corners, bars of 14 mm every 10 to 12 cm, feet of 60 cm, coupling hooks, 15 to 20 kg", ["len", "h", "0.62"],
    [H(1.1, 0.9, 1.4), length("module", "Comprimento da peça", "Section length", 2.2, 1.5, 3, step=0.05), length("gap", "Vão entre barras", "Gap between bars", 0.105, 0.07, 0.15), choice("feet", "Pés", "Feet", "arch", ("arch", "Tubo em arco", "Arched tube"), ("flat", "Barra chata", "Flat bar"), ("plate", "Chapa no chão", "Ground plate")), switch("cover", "Lona na frente", "Banner", False), METAL("galvanised", "Metal", "Metal"), stuff("banner", "Lona", "Banner", "cloth_navy", "fabric paint plastic", "cover")],
    [tube(0.019, [["-gw / 2", "y0", 0], ["gw / 2", "y0", 0], ["gw / 2", "h - 0.019", 0], ["-gw / 2", "h - 0.019", 0], ["-gw / 2", "y0", 0]], [GX.format("i"), 0, 0], "metal", ALL, count="nm", bend=0.12), cyl(0.007, "h - 0.019 - y0", [GX.format("floor(i / nb)") + " + gw * ((i % nb + 1) / (nb + 1) - 0.5)", "y0", 0], "metal", MID, count="nm * nb", hide="top bottom"), box(0.026, "h - 0.019 - y0", 0.012, [GX.format("floor(i / few)") + " + gw * ((i % few + 0.5) / few - 0.5)", "y0", 0], "metal", FAR, count="nm * few", hide="left right top bottom"),
     tube(0.017, [[0, 0.017, -0.29], [0, "y0 - 0.02", -0.1], [0, "y0 - 0.02", 0.1], [0, 0.017, 0.29]], [GX.format("floor(i / 2)") + f" + {sx} * (gw / 2 - 0.26)", 0, 0], "metal", ALL, count="feet == 0 ? nm * 2 : 0", bend=0.08), ball(0.022, [GX.format("floor(i / 4)") + f" + {sx} * (gw / 2 - 0.26)", 0.02, "(i % 4 < 2 ? -1 : 1) * 0.29"], "rubber", NEAR, count="feet == 0 ? nm * 4 : 0"),
     prism(0.05, [[-0.3, 0], [-0.24, 0], [-0.1, "y0 - 0.032"], [0.1, "y0 - 0.032"], [0.24, 0], [0.3, 0], [0.3, 0.008], [0.245, 0.008], [0.105, "y0 - 0.0235"], [-0.105, "y0 - 0.0235"], [-0.245, 0.008], [-0.3, 0.008]], [GX.format("floor(i / 2)") + f" + {sx} * (gw / 2 - 0.26)", 0, 0], "metal", ALL, count="feet == 1 ? nm * 2 : 0", turn=[0, 90, 0]), box(0.1, 0.01, 0.6, [GX.format("floor(i / 2)") + f" + {sx} * (gw / 2 - 0.26)", 0, 0], "metal", ALL, count="feet == 2 ? nm * 2 : 0", round=0.002), cyl(0.017, "y0 - 0.01", [GX.format("floor(i / 2)") + f" + {sx} * (gw / 2 - 0.26)", 0.01, 0], "metal", ALL, count="feet == 2 ? nm * 2 : 0", hide="top bottom"),
     tube(0.006, [[-0.021, 0, 0], [0.034, 0, 0], [0.034, -0.05, 0]], [GX.format("floor(i / 2)") + " + gw / 2 + 0.02", "i % 2 == 0 ? y0 + 0.24 : h - 0.24", 0], "metal", MID, count="nm * 2", bend=0.012), lathe([[0.01, 0], [0.018, 0], [0.018, 0.02], [0.01, 0.02], [0.01, 0]], [GX.format("floor(i / 2)") + " - gw / 2 - 0.036", "i % 2 == 0 ? y0 + 0.2 : h - 0.28", 0], "metal", NEAR, count="nm * 2"),
     when_("cover", [sheet(0.003, [["-gw / 2 + 0.07", "y0 + 0.09", 0], ["gw / 2 - 0.07", "y0 + 0.09", 0], ["gw / 2 - 0.07", "h - 0.09", 0], ["-gw / 2 + 0.07", "h - 0.09", 0]], [GX.format("i"), 0, 0.012], "banner", MID, count="nm"), box("gw - 0.14", "h - y0 - 0.18", 0.004, [GX.format("i"), "y0 + 0.09", 0.011], "banner", FAR, count="nm"), box("gw * 0.62", 0.08, 0.002, [GX.format("i"), "h * 0.62", 0.0148], "signal_white", ALL, count="nm", hide="back"), box("gw * 0.38", 0.035, 0.002, [GX.format("i"), "h * 0.62 - 0.075", 0.0148], "signal_white", NEAR, count="nm", hide="back"), cyl(0.012, 0.004, [GX.format("floor(i / 4)") + f" + {sx} * (gw / 2 - 0.1)", "i % 4 < 2 ? y0 + 0.118 : h - 0.122", 0.0145], "brass", NEAR, count="nm * 4", turn=[90, 0, 0])])],
    dict(nm="max(1, round(len / module))", mod="len / nm", gw="mod - 0.11", y0="0.2", nb="max(4, min(floor(480 / nm), ceil((gw - 0.02) / (gap + 0.014)) - 1))", few="ceil(nb / 2)"), corner=[tube(0.006, [[-0.035, 0, 0], [0, 0, 0], ["0.035 * cos(turn)", 0, "-0.035 * sin(turn)"]], [0, "i == 0 ? 0.418 : h - 0.262", 0], "metal", NEAR, count=2)], over=0.02, loose=True, facts=[fact("sections", "Peças no trecho", "Sections in the run", "nm"), fact("gap_real", "Vão real entre barras", "Actual gap", "gw / (nb + 1) - 0.014", "m")])

if __name__ == "__main__":
    save(guard, jersey, cushion, noise, ped, delin, water, crowd)
