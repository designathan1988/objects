"""Gothic and classical pieces that hang on a facade, stand on a roof or carry one. Each was drawn from photographs (tools/photos.py); the shapes
that repeat (leaves, columns, the draped figure) are those of `columns_world.py`. Usage: python3 tools/make.py gothic_classical.py"""
import math

import columns_world as C
from columns_world import Kit, anchor, bar, box, choice, count, cyl, fact, FAR, flat_list, FROM_MID, length, lathe, MID, NEAR, ALL, on, only, part, poly, prism, profile, recipe, save, sheet, sg, stuff, switch, sx, sz, times, tube, two, upright, torus, order_column, figure

M = "Usual sizes: "
X = lambda d, lo, hi, pt="Largura", en="Width", **k: length("w", pt, en, d, lo, hi, "x", **k)
Y = lambda d, lo, hi, pt="Altura", en="Height", **k: length("h", pt, en, d, lo, hi, "y", **k)
Z = lambda d, lo, hi, pt="Avanço", en="Projection", **k: length("d", pt, en, d, lo, hi, "z", **k)
STONE = lambda d="limestone", pt="Pedra", en="Stone", id="body", when=None: stuff(id, pt, en, d, "stone wall rock wood clay masonry plaster", when)
SECOND = lambda d, pt, en, id="second", when=None: stuff(id, pt, en, d, "stone wall rock metal wood clay masonry plaster paint", when)
A = lambda t: math.cos(math.radians(t))
B = lambda t: math.sin(math.radians(t))
mirror = lambda points: [[C.neg(q[0]), *q[1:]] for q in reversed(points)]


def spiral(r, turns, start=0.0, end=0.12, seg=9, way=1, cx=0.0, cy=0.0):
    """Points of a scroll that winds in from the radius r to r * end."""
    k_ = round(turns * seg)
    return [[cx + r * (1 - (1 - end) * k / k_) * A(start + way * 360 * k / seg), cy + r * (1 - (1 - end) * k / k_) * B(start + way * 360 * k / seg)] for k in range(k_ + 1)]


def ribbon(K, points, wide, deep, m, lv=MID, at=(0, 0, 0), z=0.0, **k):
    """A flat band `wide` in its own plane and `deep` along z, led along points (x, y)."""
    a, b = wide / 2, deep / 2
    return part("tube", m, lv, K.at(at), points=K.rows([[-b, -a], [b, -a], [b, a], [-b, a]]), path=K.rows([[x, y, z] for x, y in points]), **k)


HOOK = [[0, -0.32], [0.45, -0.18], [0.85, 0.1], [1.0, 0.5], [0.82, 0.74], [0.56, 0.62], [0.62, 0.4], [0.4, 0.24], [0, 0.3]]


def crockets(K, s, rows, r0, y0, r1, y1, faces, m, phase=0.0, lv=NEAR):
    """Curled leaves climbing the edges of a spire: `rows` on each of `faces` edges, from (r0, y0) to (r1, y1)."""
    let = dict(e=f"i % {faces}", q=f"(i % {faces}) * {360 / faces} + {phase}", t=f"(floor(i / {faces}) + 0.5) / ({rows})", g=f"1 - 0.45 * (floor(i / {faces}) + 0.5) / ({rows})")
    put = [f"({K.v(r0)} + ({K.v(r1)} - {K.v(r0)}) * t) * sin(q)", f"{K.y} + {K.v(y0)} + ({K.v(y1)} - {K.v(y0)}) * t", f"({K.v(r0)} + ({K.v(r1)} - {K.v(r0)}) * t) * cos(q)"]
    return [prism(f"{K.v(s * 0.55)} * g", [[f"{K.v(s * a)} * g", f"{K.v(s * b)} * g"] for a, b in HOOK], put, m, lv, let=let, count=f"({rows}) * {faces}", turn=[0, "q - 90", 0]),
            prism(f"{K.v(s * 1.0)} * g", [[f"{K.v(s * a)} * g", f"{K.v(s * b)} * g"] for a, b in ([0.52, 0.5], [0.8, 0.22], [1.04, 0.5], [0.84, 0.8])], put, m, lv, let=let, count=f"({rows}) * {faces}", turn=[0, "q - 90", 0])]


def finial(K, m, kind="fleuron", lv=MID):
    """What ends a pinnacle, one unit high: a flower of eight leaves, or a ball."""
    if kind == "ball":
        return [K.lathe([[0.1, 0], [0.12, 0.12], [0.22, 0.18], [0.12, 0.26], [0.1, 0.34], [0.27, 0.46], [0.32, 0.64], [0.24, 0.84], [0.0, 0.95]], m, lv)]
    return [K.lathe([[0.1, 0], [0.09, 0.2], [0.17, 0.25], [0.09, 0.31], [0.08, 0.62], [0.14, 0.76], [0.09, 0.92], [0.0, 1.0]], m, lv), *[K.round(("prism", 0.16, [[s_ * a, s_ * b] for a, b in HOOK]), 4, 0.07, K.high(y), m, lv, phase=ph + 0) if False else
            K.prism(0.17 * s_ / 0.4, [[s_ * a + 0.05, s_ * b] for a, b in HOOK], m, lv, (0, y, 0), count=4, turn=[0, f"i * 90 + {ph}", 0]) for y, s_, ph in ((0.42, 0.38, 0), (0.68, 0.24, 45))]]


def lancet(w, foot, spring, top):
    """A pointed opening, anticlockwise: half-width w, from `foot` to its springing and its point."""
    return [[-w, foot], [w, foot], [w, spring, 0, 0.16 * w * 2], [0, top, 0, 0.16 * w * 2], [-w, spring]]


# ------------------------------------------------------------------ pinnacle: a small tower to weigh a buttress down, and to end it in leaves
def pinnacle_(K, m, tall, rows, eight=False, gab=True, tip="fleuron", light=False):
    """Its unit is the width of its shaft, its foot at K.y; `tall` (a formula) its height."""
    top_y = f"({tall}) - {K.v(3.0 if gab else 2.75)}"  # height of the shaft
    T = Kit(K.u, f"{K.y} + {top_y}")
    sides_ = 8 if eight else 4
    a = 0.5
    out = [K.box(1.3, 0.16, 1.3, m, ALL, round=0.01), K.box(1.16, 0.14, 1.16, m, MID, (0, 0.15, 0), round=0.01)]
    if eight:
        out += [K.plan(C.octa(0.48), f"{top_y} - {K.v(0.26)}", m, ALL, (0, 0.27, 0))]
    else:
        out += [K.box(0.94, f"{top_y} - {K.v(0.26)}", 0.94, m, ALL, (0, 0.27, 0))]
    # blind lights cut in every face: the two mouldings that frame them
    r_, wide = (0.48, 0.385) if eight else (0.47, 0.9)
    frame = [[f"{K.v(-wide / 2)}", 0], [K.v(wide / 2), 0], [K.v(wide / 2), "sf"], [K.v(-wide / 2), "sf"]]
    hole = lambda c, q: [[K.v(c - q), K.v(0.1)], [K.v(c + q), K.v(0.1)], [K.v(c + q), f"sf - {K.v(0.12 + q * 1.5)}", 0, K.v(q * 0.3)], [K.v(c), f"sf - {K.v(0.1)}", 0, K.v(q * 0.3)], [K.v(c - q), f"sf - {K.v(0.12 + q * 1.5)}"]]
    out.append(prism(K.v(0.1), frame, [f"{K.v(r_ + 0.02)} * sin(i * 360 / n)", K.high(0.3), f"{K.v(r_ + 0.02)} * cos(i * 360 / n)"], m, MID, let=dict(sf=f"{top_y} - {K.v(0.32)}"), holes=[hole(0, 0.11)] if eight else [hole(-0.2, 0.14), hole(0.2, 0.14)], count=sides_, turn=[0, "i * 360 / n", 0]))
    corn = [[0, 0], [0.06, 0.02], [0.14, 0.09], [0.14, 0.14], [0, 0.18]]
    out.append(T.ring(corn, C.octa(0.48) if eight else C.square(0.48), m, MID, (0, -0.12, 0)))
    sp = 0.0
    if gab:
        g = [[-0.5, 0], [0.5, 0], [0.5, 0.06], [0.0, 0.86], [-0.5, 0.06]] if not eight else [[-0.24, 0], [0.24, 0], [0.24, 0.05], [0.0, 0.6], [-0.24, 0.05]]
        tre = [[A(90 + 120 * j - 60) * 0.075, 0.27 + B(90 + 120 * j - 60) * 0.075, 0, 0.055] for j in range(3)] if not eight else None
        out += [T.round(("prism", 0.16, g), sides_, 0.45, T.high(0.04), m, ALL, **({"holes": [T.rows(tre)]} if tre else {})),
                *[T.tube(0.035, [[s_ * g[1][0], 0.08, 0], [0, g[3][1] + 0.02, 0]], m, NEAR, [f"{T.v(0.53)} * sin(i * 360 / n)", 0.04, f"{T.v(0.53)} * cos(i * 360 / n)"], count=sides_, turn=[0, "i * 360 / n", 0], section="square") for s_ in (-1, 1)]]
        if not eight:
            out += [T.round(("prism", 0.13, [[0, 0], [0.07, 0.05], [0.05, 0.1], [0.14, 0.2], [0.05, 0.22], [0, 0.32], [-0.05, 0.22], [-0.14, 0.2], [-0.05, 0.1], [-0.07, 0.05]]), 4, 0.49, T.high(0.86), m, NEAR)]
        sp = 0.15
    high = 2.25
    if eight:
        out += [T.box(0.78, high, 0.78, m, ALL, (0, sp, 0), turn=[180, 0, 0], taper=0.12), T.box(0.78, high, 0.78, m, ALL, (0, sp, 0), turn=[180, 45, 0], taper=0.12)]
    else:
        out += [T.box(0.84, high, 0.84, m, ALL, (0, sp, 0), turn=[180, 0, 0], taper=0.11)]
    e0, e1 = (0.5, 0.09) if eight else (0.56, 0.09)
    out += [crockets(T, 0.17, rows, e0, sp + 0.12, e1 + 0.02, sp + high - 0.1, 4, m, phase=45), *([crockets(T, 0.15, rows, e0, sp + 0.12, e1 + 0.02, sp + high - 0.1, 4, m, phase=0)] if eight else [])]
    out.append(finial(T.up(sp + high - 0.06).__class__(f"{K.u} * 0.64", T.high(sp + high - 0.06)), m, tip))
    return out


pin_params = lambda: count("rows", "Crochetes em cada aresta", "Crockets on each edge", 5, 0, 12)
pinnacle = recipe("pinnacle", "Pinnacle", M + "shafts of 0.30 to 1.20 m wide, 5 to 9 widths high with the spire, crockets every 25 to 40 cm up the edges, a flower or a ball on top", ["pw * 1.3", "h", "pw * 1.3"],
    [length("w", "Largura", "Width", 0.62, 0.25, 1.8, "r"), Y(3.6, 1.4, 12), choice("form", "Planta", "Plan", "square", ("square", "Quadrada", "Square"), ("eight", "Oitavada", "Octagonal")), pin_params(), switch("gables", "Empenas pequenas", "Small gables", True), choice("tip", "Remate", "Top", "fleuron", ("fleuron", "Florão", "Flower"), ("ball", "Bola", "Ball")), STONE("limestone_grey")],
    [[on(f"form == {a} && gables == {b} && tip == {c}", pinnacle_(Kit("pw", "0"), "body", "h", "rows", eight=bool(a), gab=bool(b), tip=("fleuron", "ball")[c])) for a in (0, 1) for b in (0, 1) for c in (0, 1)]],
    dict(pw="clamp(w, h / 11, h / 4.2)"), loose=True, over="pw * 0.12", facts=[fact("ratio", "Altura em larguras", "Height in widths", "h / pw")])

# ------------------------------------------------------------------ flying buttress: from a pier outside, half an arch leans on the wall
fw, zi, zo = "-d / 2", "(d / 2 - pd)", "(d / 2)"  # the wall, the inner face of the pier, its outer face
web = lambda drop, th: [[zi + " + 0.05", f"ys - {drop}", 0, "-0.207 * lc"], [fw, f"yw - {drop} - th"], [fw, f"yw - {drop}"], [zi + " + 0.05", f"yp - {drop}"]]
rib = lambda drop: [[zi + " + 0.05", f"ys - {drop}", 0, "-0.207 * lc"], [fw, f"yw - {drop} - th"], [fw, f"yw - {drop} - th * 0.55", 0, "0.2 * lc"], [zi + " + 0.05", f"ys - {drop} + th * 1.1"]]
flyer = lambda drop, c: on(c, [profile(web(drop, 0), "wt * 0.62", [0, 0, 0], "body", ALL, grain="x"), profile(rib(drop), "wt", [0, 0, 0], "body", MID, grain="x"),
    part("tube", "body", ALL, [0, 0, 0], points=[["-wt * 0.56", -0.05], ["wt * 0.56", -0.05], ["wt * 0.56", 0.05], [0, "wt * 0.34"], ["-wt * 0.56", 0.05]], path=[[0, f"yp - {drop}", zi + " + 0.1"], [0, f"yw - {drop}", fw]]),
    # quatrefoils pierced in the web, near the pier where it is deepest
    ])
P = Kit("wt", "ya")
buttress = recipe("flying_buttress", "Flying buttress", M + "clear spans of 3 to 12 m, half-arches 0.40 to 1.00 m thick rising at 35 to 50 degrees, one or two of them one above the other, piers 1.0 to 3.5 m deep set back at each stage, with a pinnacle for weight", ["wt * 1.36", "h", "d"],
    [length("w", "Espessura", "Thickness", 0.75, 0.4, 1.6, "x"), Z(6, 2.8, 16, "Da parede à face de fora", "From the wall to the outer face"), Y(10.5, 5, 26), count("tiers", "Arcos, um sobre o outro", "Arches, one above the other", 1, 1, 2), switch("top_on", "Pináculo", "Pinnacle", True), switch("spout", "Gárgula na ponta", "Water spout", True), STONE("limestone_grey")],
    [box("wt * 1.3", "0.5", "pd + 0.24", [0, 0, f"{zo} - pd / 2 - 0.12"], "body", ALL, round=0.015), box("wt * 1.2", "ya * 0.45", "pd", [0, 0.49, f"{zo} - pd / 2"], "body", ALL, joined=True), box("wt * 1.06", "ya - 0.49 - ya * 0.45", "pd * 0.86", [0, "0.49 + ya * 0.45", f"{zi} + pd * 0.43"], "body", ALL, joined=True),
     # the weathered set-off between the stages, and the gabled head of the pier
     profile([["pd * 0.36", 0], ["pd * 0.5 + 0.05", 0], ["pd * 0.5 + 0.05", 0.05], ["pd * 0.36", "pd * 0.2"]], "wt * 1.24", [0, "0.49 + ya * 0.45", f"{zo} - pd / 2"], "body", MID),
     box("wt * 1.24", 0.14, "pd * 0.86 + 0.16", [0, "ya - 0.14", f"{zi} + pd * 0.43"], "body", MID, round=0.012), prism("pd * 0.86 + 0.1", [["-wt * 0.62", 0], ["wt * 0.62", 0], [0, "wt * 0.75"]], [0, "ya", f"{zi} + pd * 0.43"], "body", ALL, when="!top_on"),
     # blind panels on the flanks of the pier
     *[prism(0.09, [["-pd * 0.3", 0], ["pd * 0.3", 0], ["pd * 0.3", "ph"], ["-pd * 0.3", "ph"]], [f"{sg} * wt * 0.545", "ya - ph - 0.4", f"{zi} + pd * 0.43"], "body", MID, let=dict(ph="clamp(ya * 0.3, 1, 3.4)"), count=2, turn=[0, 90, 0], holes=[[[f"pd * {c - 0.1}", "0.12"], [f"pd * {c + 0.1}", "0.12"], [f"pd * {c + 0.1}", "ph - pd * 0.28", 0, "pd * 0.035"], [f"pd * {c}", "ph - 0.1", 0, "pd * 0.035"], [f"pd * {c - 0.1}", "ph - pd * 0.28"]] for c in (-0.135, 0.135)])],
     flyer("0", "1"), flyer("gapy", "tiers == 2"),
     # where the thrust comes in: a shaft against the wall, on a corbel
     box("wt * 1.12", "yw + 0.35 - yc", 0.22, [0, "yc", f"{fw} + 0.11"], "body", ALL, joined=True), box("wt * 1.12", 0.4, 0.22, [0, "yc - 0.39", f"{fw} + 0.11"], "body", MID, taper=0.35), box("wt * 1.24", 0.12, 0.3, [0, "yw + 0.34", f"{fw} + 0.15"], "body", MID, round=0.01), profile([["0", 0], [0.22, 0], [0, 0.22]], "wt * 1.12", [0, "yw + 0.455", fw], "body", MID),
     on("top_on", [{**p, "at": [p["at"][0], p["at"][1], f"{p['at'][2]} + {zi} + pd * 0.43"]} for p in flat_list(pinnacle_(P, "body", "pn", "4", tip="fleuron"))]),
     on("spout", [profile([[0, 0], ["wt * 1.0", "wt * 0.12"], ["wt * 1.3", "wt * 0.02"], ["wt * 1.34", "wt * 0.16"], ["wt * 1.12", "wt * 0.36"], ["wt * 0.7", "wt * 0.4"], [0, "wt * 0.42"]], "wt * 0.34", [0, "ya - 0.62", f"{zi} + pd * 0.84"], "body", MID, round=0.03)])],
    dict(wt="min(w, h / 9)", pd="clamp(d * 0.26, wt * 1.35, 3.6)", pn="wt * 5.4", ya="top_on ? h - pn : h - wt * 0.75", run="d - pd", th="clamp(run * 0.1, 0.3, 0.9)", yp="ya - 0.5", yw="min(yp + run * 0.62, h - 0.7)", ys="max(yw - th - run * 1.0, ya * 0.3)", lc="sqrt(run * run + (yw - th - ys) * (yw - th - ys))", gapy="min((yw - yp) + th * 1.6, ya * 0.32)", yc="max(ys - (tiers == 2 ? gapy : 0) + (yw - ys) * 0.35, 0.8)"),
    against="outside", loose=True, over="wt * 1.4", facts=[fact("span", "Vão livre", "Clear span", "run", "m")], anchors=[anchor("pass", "walk", [0, 0, "(zi_) / 2 - d / 4"], 0)] if False else [])

# ------------------------------------------------------------------ gargoyle: an invented creature that carries the rain away from the wall
gk = Kit("w", "yb")
zz = lambda a: f"-d / 2 + w * {a}"  # from the wall
zh = lambda a: f"d / 2 - w * {a}"  # from the tip of the snout


def limb(path, r, lv=MID, **k):
    """The same limb on both sides. `path`: (x, y, z) with x outwards, in widths; z a formula."""
    return [tube(f"w * {r}", [[f"{q}w * {x}" if q else f"w * {x}", f"yb + w * {y}", z] for x, y, z in path], [0, 0, 0], "body", lv, **k) for q in ("-", "")]


def pair(shape, x, y, z, turn=(0, 0, 0), lv=MID, **k):
    return getattr(gk, shape[0])(*shape[1:], "body", lv, [f"{sg} * w * {x}", f"yb + w * {y}", z], count=2, turn=[turn[0], f"{sg} * {turn[1]}", f"{sg} * {turn[2]}"], **k)


body_ = [[0.0, "0"], ["w * 0.36", "0"], ["w * 0.43", "bl * 0.16"], ["w * 0.4", "bl * 0.34"], ["w * 0.31", "bl * 0.52"], ["w * 0.3", "bl * 0.64"], ["w * 0.25", "bl * 0.82"], ["w * 0.22", "bl"], [0.0, "bl + 0.001"]]
gargoyle = recipe("gargoyle", "Gargoyle", M + "0.60 to 2.00 m out from the wall, 25 to 50 cm thick, a channel cut along the back and a mouth or a lead pipe that throws the water clear", ["max(w * 1.3, wings ? w * 2.3 : 0)", "w * 1.75", "d"],
    [length("w", "Grossura do corpo", "Thickness of the body", 0.36, 0.2, 0.7, "x"), Z(1.45, 0.7, 2.8), choice("beast", "Criatura", "Creature", "hound", ("hound", "Cão de orelhas longas", "Long-eared hound"), ("dragon", "Dragão de chifres", "Horned dragon"), ("bird", "Ave de bico", "Beaked bird")), switch("wings", "Asas", "Wings", True), switch("rain", "Jorrando água", "Spouting water", False), STONE("limestone_grey"), stuff("lead", "Bica", "Spout", "graphite", "metal")],
    [# the stone it grows from, moulded below
     box("w * 1.1", "w * 0.34", "w * 1.5", [0, "yb - w * 0.6", f"{zz(0.75)}"], "body", ALL, round=0.014), box("w * 0.96", "w * 0.24", "w * 1.3", [0, "yb - w * 0.83", f"{zz(0.65)}"], "body", MID, taper=0.7), box("w * 1.24", "w * 0.1", "w * 1.6", [0, "yb - w * 0.27", f"{zz(0.8)}"], "body", MID, round=0.01),
     # body and neck, one long shape from the wall to the head
     lathe(body_, [0, "yb + w * 0.05", fw], "body", ALL, turn=[90, 0, 0], oval=0.92, grain="y"), pair(("puff", 0.26, 0.6, 0.72), 0.36, -0.22, zz(0.46), (12, 0, -6), round=0.12),
     limb([(0.42, -0.02, zz(0.75)), (0.5, -0.3, zz(1.0)), (0.48, -0.16, zz(1.28)), (0.48, -0.14, zz(1.5))], 0.075), limb([(0.26, 0.0, f"{fw} + bl * 0.5"), (0.44, -0.12, f"{fw} + bl * 0.42"), (0.4, -0.13, zz(1.62))], 0.07) if False else limb([(0.24, 0.02, f"{fw} + bl * 0.56"), (0.42, -0.06, f"{fw} + bl * 0.5"), (0.3, -0.42, zz(1.45))], 0.07),
     *[gk.box(0.055, 0.07, 0.2, "body", NEAR, [f"{sx} * w * {x} + (floor(i / 2) - 1) * w * 0.075", f"yb + w * {y}", z], count=6, round="0.006") for x, y, z in ((0.48, -0.26, zz(1.58)), (0.3, -0.52, zz(1.5)))],
     # ridge plates along the spine, and ribs: counted from its length
     prism("w * 0.05", [["-w * 0.09", 0], ["w * 0.11", 0], ["-w * 0.12", "w * (0.2 - 0.07 * i / n)"]], [0, "yb + w * 0.05 + w * (0.37 - 0.17 * t)", f"{fw} + bl * (0.1 + 0.84 * t)"], "body", NEAR, let=dict(t="i / n"), count="max(4, round(bl / (w * 0.26)))", turn=[0, -90, 0]),
     tube("w * 0.022", [[f"w * {0.4 * A(a):.3f} * k", f"w * {0.42 * B(a):.3f} * k", 0] for a in (-60, -25, 10, 45)], [0, "yb + w * 0.05", f"{fw} + bl * (0.26 + 0.05 * i)"], "body", NEAR, let=dict(k="0.98 - 0.055 * i"), count=5, section="square"), tube("w * 0.022", [[f"-w * {0.4 * A(a):.3f} * k", f"w * {0.42 * B(a):.3f} * k", 0] for a in (-60, -25, 10, 45)], [0, "yb + w * 0.05", f"{fw} + bl * (0.26 + 0.05 * i)"], "body", NEAR, let=dict(k="0.98 - 0.055 * i"), count=5, section="square"),
     # the head: skull, brow, cheeks, open jaws
     box("w * 0.56", "w * 0.5", "w * 0.62", [0, "yb - w * 0.14", zh(0.98)], "body", ALL, round="w * 0.15"), pair(("box", 0.2, 0.1, 0.3), 0.17, 0.3, zh(0.86), (10, 14, -10), round="w * 0.03"), pair(("box", 0.1, 0.1, 0.08), 0.19, 0.2, zh(0.7), (0, 14, 0), lv=NEAR, round="w * 0.035"), pair(("box", 0.14, 0.3, 0.3), 0.25, -0.14, zh(0.84), (0, 0, 8), round="w * 0.05"),
     on("beast < 2", [box("w * 0.36", "w * 0.2", "w * 0.66", [0, "yb + w * 0.05", zh(0.36)], "body", ALL, round="w * 0.06", turn=[6, 0, 0]), box("w * 0.24", "w * 0.12", "w * 0.12", [0, "yb + w * 0.16", zh(0.09)], "body", MID, round="w * 0.04"), box("w * 0.3", "w * 0.1", "w * 0.6", [0, "yb - w * 0.24", zh(0.44)], "body", ALL, round="w * 0.035", turn=[20, 0, 0]),
         box("w * 0.05", "w * 0.1", "w * 0.05", [f"{sx} * w * 0.13", "yb - w * 0.02", f"{zh(0.12)} - floor(i / 2) * w * 0.13"], "body", NEAR, count=6, taper=0.4), box("w * 0.045", "w * 0.08", "w * 0.045", [f"{sx} * w * 0.11", "yb - w * 0.2 + floor(i / 2) * w * 0.045", f"{zh(0.24)} - floor(i / 2) * w * 0.13"], "body", NEAR, count=4), box("w * 0.13", "w * 0.03", "w * 0.44", [0, "yb - w * 0.13", zh(0.42)], "body", NEAR, turn=[14, 0, 0])]),
     on("beast == 2", [prism("w * 0.22", [[0, "-w * 0.02"], ["w * 0.42", "-w * 0.02"], ["w * 0.6", "-w * 0.17"], ["w * 0.67", "-w * 0.14"], ["w * 0.62", "w * 0.08"], ["w * 0.4", "w * 0.22"], [0, "w * 0.28"]], [0, "yb + w * 0.02", zh(0.7)], "body", ALL, turn=[0, -90, 0], round="w * 0.05"), prism("w * 0.18", [[0, "-w * 0.13"], ["w * 0.4", "-w * 0.13"], ["w * 0.5", "-w * 0.04"], ["w * 0.3", 0], [0, 0]], [0, "yb - w * 0.12", zh(0.72)], "body", ALL, turn=[0, -90, 0], round="w * 0.03"), *[prism("w * 0.05", [[0, 0], ["w * 0.14", 0], ["-w * 0.16", f"w * {q}"]], [f"w * {x}", "yb + w * 0.3", zh(0.92)], "body", MID, turn=[0, -90, 0]) for x, q in ((-0.1, 0.26), (0, 0.36), (0.1, 0.26))]]),
     on("beast == 0", [pair(("box", 0.07, 0.5, 0.24), 0.35, -0.2, zh(1.04), (24, 0, 12), round="w * 0.03")]), on("beast == 1", [limb([(0.17, 0.28, zh(0.95)), (0.26, 0.5, zh(1.1)), (0.24, 0.62, zh(1.38)), (0.18, 0.66, zh(1.5))], 0.045), pair(("box", 0.06, 0.16, 0.2), 0.34, 0.14, zh(1.08), (0, 0, -40), round="w * 0.02")]),
     # wings folded back along the flanks: three fingers and the skin between them
     on("wings", [q for s in (-1, 1) for q in (*[tube(f"w * {0.04 - 0.006 * j}", [[f"w * {s * 0.36}", "yb + w * 0.2", f"{fw} + bl * 0.56"], [f"w * {s * 0.74}", "yb + w * 0.72", f"{fw} + bl * 0.42"], [f"w * {s * x}", f"yb + w * {y}", f"{fw} + w * {z}"]], [0, 0, 0], "body", MID) for j, (x, y, z) in enumerate(((1.08, 0.78, 0.5), (1.02, 0.36, 0.36), (0.8, 0.02, 0.5)))],
         *[sheet("w * 0.03", [[f"w * {s * 0.74}", "yb + w * 0.71", f"{fw} + bl * 0.42"], [f"w * {s * a[0]}", f"yb + w * {a[1]}", f"{fw} + w * {a[2]}"], [f"w * {s * (a[0] + b[0]) / 2 * 0.95}", f"yb + w * {(a[1] + b[1]) / 2:.3f}", f"{fw} + w * {(a[2] + b[2]) / 2 + 0.16:.3f}"], [f"w * {s * b[0]}", f"yb + w * {b[1]}", f"{fw} + w * {b[2]}"]], [0, 0, 0], "body", ALL) for a, b in (((1.08, 0.78, 0.5), (1.02, 0.36, 0.36)), ((1.02, 0.36, 0.36), (0.8, 0.02, 0.5)))],
         sheet("w * 0.03", [[f"w * {s * 0.36}", "yb + w * 0.2", f"{fw} + bl * 0.56"], [f"w * {s * 0.74}", "yb + w * 0.71", f"{fw} + bl * 0.42"], [f"w * {s * 0.8}", "yb + w * 0.02", f"{fw} + w * 0.5"], [f"w * {s * 0.4}", "yb + w * 0.08", f"{fw} + w * 0.5"]], [0, 0, 0], "body", ALL))]),
     cyl("w * 0.075", "w * 0.62", [0, "yb - w * 0.08 - w * 0.31", zh(0.46)], "lead", MID, turn=[90, 0, 0]), cyl("w * 0.058", 0.004, [0, "yb - w * 0.08 - 0.002", f"{zh(0.15)} + 0.0015"], "shadow_gap", NEAR, turn=[90, 0, 0]),
     on("rain", [tube("w * 0.05", [[0, "yb - w * 0.08", zh(0.16)], [0, "yb - w * 0.12", "d / 2 + w * 0.15"], [0, "yb - w * 0.4", "d / 2 + w * 0.6"], [0, "yb - w * 0.95", "d / 2 + w * 1.0"], [0, "yb - w * 1.9", "d / 2 + w * 1.35"], [0, "yb - w * 3.4", "d / 2 + w * 1.6"]], [0, 0, 0], "water_clear", ALL, bend="w * 0.8"), tube("w * 0.028", [[0, "yb - w * 0.05", zh(0.16)], [0, "yb - w * 0.1", "d / 2 + w * 0.2"], [0, "yb - w * 0.5", "d / 2 + w * 0.78"], [0, "yb - w * 1.3", "d / 2 + w * 1.25"], [0, "yb - w * 3.3", "d / 2 + w * 1.75"]], [0, 0, 0], "water_white", NEAR, bend="w * 0.8")])],
    dict(yb="w * 0.85", bl="d - w * 1.05"), against="outside", mount=6, fixed="y", loose=True, below="rain ? w * 2.7 : 0", over="rain ? w * 1.9 : w * 0.12", facts=[fact("throw", "Distância da parede", "How far from the wall", "d", "m")])

# ------------------------------------------------------------------ parapet of tracery
hz = "(yt - yo)"  # the height of the pierced field
lobe = lambda k, r, c, cx="0", cy="0", ph=45: [[f"{cx} + ({r}) * {c * A(ph + 360 / k * j):.4f}", f"{cy} + ({r}) * {c * B(ph + 360 / k * j):.4f}", 0, f"({r}) * {{b}}"] for j in range(k)]
foil = lambda k, r, c, b, cx="0", cy="0", ph=45: [[q if not isinstance(q, str) else q.replace("{b}", f"{b}") for q in p] for p in lobe(k, r, c, cx, cy, ph)]
field = lambda hs, c, lv=MID: prism("dp * 0.5", [["-bw / 2", "yo"], ["bw / 2", "yo"], ["bw / 2", "yt"], ["-bw / 2", "yt"]], ["-w / 2 + po + bw * (i % per + 0.5) + (bw * per + po) * floor(i / per)", 0, 0], "body", lv, count="bays * per", when=c, holes=hs, joined=True)
cor = lambda a, b: [[f"{a} * (bw / 2 - 0.035)", f"ym + {b} * ({hz} / 2 - 0.035)"], [f"{a} * (bw / 2 - 0.035)", f"ym + {b} * ({hz} / 2 - rr * 0.62)"], [f"{a} * (bw / 2 - rr * 0.62)", f"ym + {b} * ({hz} / 2 - 0.035)"]]
corner_ = lambda a, b: cor(a, b) if a * b < 0 else list(reversed(cor(a, b)))
dagger = lambda t: [[f"rr * {x * A(t) - y * B(t):.4f}", f"ym + rr * {x * B(t) + y * A(t):.4f}", 0, f"rr * {b}"] for x, y, b in ((0.08, -0.12, 0.13), (0.72, 0.1, 0.12), (0.52, 0.56, 0.05), (0.06, 0.1, -0.02))]
xb = "-w / 2 + po + bw * (i % per + 0.5) + (bw * per + po) * floor(i / per)"
tracery = recipe("parapet_tracery", "Tracery parapet", M + "0.90 to 1.50 m high and 15 to 30 cm thick, bays of 0.60 to 1.10 m between posts of 25 to 40 cm set every 2 to 4 m, pierced with foils, lancets or flowing daggers", ["w", "h", "dp * 1.3"],
    [X(4.4, 1.2, 18), Y(1.3, 0.8, 2.4), length("d", "Espessura", "Thickness", 0.24, 0.14, 0.5, "z"), choice("form", "Rendilhado", "Tracery", "foil", ("foil", "Quadrifólios", "Quatrefoils"), ("lancet_", "Lancetas", "Lancets"), ("flow", "Flamejante", "Flowing")), choice("crest", "Crista", "Crest", "none", ("none", "Lisa", "Plain"), ("fleur", "Flores de pedra", "Stone flowers"), ("cren", "Ameias", "Battlements")), length("post", "Entre pilares", "Between posts", 2.0, 0.9, 5, step=0.05), switch("spires", "Pináculos nos pilares", "Pinnacles on the posts", True), STONE("limestone")],
    [box("w", "yo * 0.55", "dp * 1.15", [0, 0, 0], "body", ALL, joined=True), profile([["-dp * 0.5", 0], ["dp * 0.5", 0], ["dp * 0.42", "yo * 0.3"], ["dp * 0.3", "yo * 0.46"], ["-dp * 0.3", "yo * 0.46"], ["-dp * 0.42", "yo * 0.3"]], "w - 0.01", [0, "yo * 0.545", 0], "body", MID),
     profile([["-dp * 0.3", 0], ["dp * 0.3", 0], ["dp * 0.58", "yr * 0.4"], ["dp * 0.58", "yr * 0.6"], ["dp * 0.2", "yr"], ["-dp * 0.2", "yr"], ["-dp * 0.58", "yr * 0.6"], ["-dp * 0.58", "yr * 0.4"]], "w - 0.01", [0, "yt", 0], "body", ALL),
     field([foil(4, "rr", 0.52, 0.42, "0", "ym"), *[corner_(a, b) for a in (-1, 1) for b in (-1, 1)]], "form == 0"),
     field([[[f"bw * {c - 0.2}", "yo + 0.05"], [f"bw * {c + 0.2}", "yo + 0.05"], [f"bw * {c + 0.2}", "yt - bw * 0.36", 0, "bw * 0.03"], [f"bw * {c + 0.1}", "yt - bw * 0.27", 0, "bw * 0.05"], [f"bw * {c}", "yt - 0.05", 0, "bw * 0.05"], [f"bw * {c - 0.1}", "yt - bw * 0.27", 0, "bw * 0.03"], [f"bw * {c - 0.2}", "yt - bw * 0.36"]] for c in (-0.25, 0.25)], "form == 1"),
     field([*[dagger(t) for t in (10, 100, 190, 280)], *[corner_(a, b) for a in (-1, 1) for b in (-1, 1)]], "form == 2"),
     # the mouldings that stand out of the field, on both faces
     *[part("tube", "body", NEAR, [xb, "ym", f"{q} * dp * 0.25"], points=[["-0.02", "-dp * 0.09"], ["0.02", "-dp * 0.09"], ["0.02", "dp * 0.09"], ["-0.02", "dp * 0.09"]], path=[[f"(rr + 0.012) * {A(a):.4f}", f"(rr + 0.012) * {B(a):.4f}", 0] for a in [*range(0, 360, 24), 0]], count="bays * per", when="form != 1") for q in (-1, 1)],
     *[box("0.03", f"{hz}", "dp * 0.76", [xb + f" + bw * {c}", "yo", 0], "body", NEAR, count="bays * per", when=w_) for c, w_ in ((0.0, "form == 1"), (-0.5, "1"))],
     # posts
     box("po", "h", "dp * 1.24", ["-w / 2 + po / 2 + (bw * per + po) * i", 0, 0], "body", ALL, count="bays + 1", round=0.008), box("po + 0.07", 0.09, "dp * 1.24 + 0.07", ["-w / 2 + po / 2 + (bw * per + po) * i", "h - 0.09", 0], "body", MID, count="bays + 1", round=0.008, when="i > 0 && i < bays") if False else box("po * 0.6", f"{hz} - 0.12", "dp * 1.24 + 0.04", ["-w / 2 + po / 2 + (bw * per + po) * i", "yo + 0.06", 0], "body", MID, count="bays + 1", round=0.006),
     on("spires", [box("po * 0.82", "po * 0.26", "po * 0.82", ["-w / 2 + po / 2 + (bw * per + po) * i", "h", 0], "body", MID, count="bays + 1", round=0.006), box("po * 0.66", "po * 2.2", "po * 0.66", ["-w / 2 + po / 2 + (bw * per + po) * i", "h + po * 0.25", 0], "body", ALL, count="bays + 1", turn=[180, 0, 0], taper=0.12), lathe([["po * 0.06", 0], ["po * 0.17", "po * 0.14"], ["po * 0.08", "po * 0.3"], ["po * 0.14", "po * 0.42"], [0, "po * 0.62"]], ["-w / 2 + po / 2 + (bw * per + po) * i", "h + po * 2.38", 0], "body", MID, count="bays + 1"),
         prism("po * 0.14", [[f"po * 0.17 * {a}", f"po * 0.17 * {b}"] for a, b in HOOK], ["-w / 2 + po / 2 + (bw * per + po) * floor(i / 12) + po * rad * sin((i % 4) * 90 + 45)", "h + po * (0.5 + 0.62 * floor(i / 4 % 3))", "po * rad * cos((i % 4) * 90 + 45)"], "body", NEAR, let=dict(rad="0.42 - 0.115 * floor(i / 4 % 3)"), count="min((bays + 1) * 12, 240)", turn=[0, "(i % 4) * 90 - 45", 0])]),
     # what stands on the rail
     on("crest == 1", [prism("dp * 0.4", [["-bw * 0.07", 0], ["bw * 0.07", 0], ["bw * 0.05", "bw * 0.1"], ["bw * 0.2", "bw * 0.13", 0, "bw * 0.03"], ["bw * 0.22", "bw * 0.27"], ["bw * 0.09", "bw * 0.24"], ["bw * 0.13", "bw * 0.4", 0, "bw * 0.03"], [0, "bw * 0.56", 0, "bw * 0.03"], ["-bw * 0.13", "bw * 0.4"], ["-bw * 0.09", "bw * 0.24"], ["-bw * 0.22", "bw * 0.27", 0, "bw * 0.03"], ["-bw * 0.2", "bw * 0.13"], ["-bw * 0.05", "bw * 0.1"]], [f"{xb} + (i < bays * per ? 0 : 0)", "yt + yr - 0.01", 0], "body", ALL, count="bays * per", round="dp * 0.08")]),
     on("crest == 2", [box("bw * 0.56", "bw * 0.42", "dp * 0.7", [xb, "yt + yr - 0.01", 0], "body", ALL, count="bays * per"), profile([["-dp * 0.46", 0], ["dp * 0.46", 0], ["dp * 0.46", "bw * 0.05"], [0, "bw * 0.14"], ["-dp * 0.46", "bw * 0.05"]], "bw * 0.64", [xb, "yt + yr - 0.01 + bw * 0.42", 0], "body", MID, count="bays * per")])],
    dict(dp="min(d, h * 0.3)", po="clamp(dp * 1.25, 0.2, 0.42)", bays="max(1, round((w - po) / (post + po)))", per="max(1, round((w - po) / bays / (h * 0.62)))", bw="((w - po) / bays - po) / per", yo="clamp(h * 0.15, 0.12, 0.26)", yr="clamp(h * 0.12, 0.1, 0.2)", yt="h - yr", ym="(yo + yt) / 2", rr="min(bw / 2, (yt - yo) / 2) - 0.045"), mount=6, loose=True, over="max(crest > 0 ? bw * 0.62 : 0, spires ? po * 3.1 : 0) + 0.03", facts=[fact("posts", "Pilares", "Posts", "bays + 1")])


if __name__ == "__main__":
    save(pinnacle, buttress, gargoyle, tracery)
