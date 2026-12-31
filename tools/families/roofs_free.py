"""build.roofs, of our time and of temples: geodesic dome, film domes, folded plates, stadium canopy, sails; temple tower, dome on pendentives, muqarnas. Usage: python3 tools/families/roofs_free.py"""
import math

import json
import re
from lib import *
from carving import num, plaque, raised, ring, running
from parts import sg
from period import A_, B_, D, H, M, W, on
from walls_fine import STONE
from walls_new import METAL

def spun(profile, at, m, lv=MID, n=12, **k):
    """A turned body of few sides, for what stands there many times or is always seen from afar: (radius, height) from its foot up."""
    r = lambda v: max(0.002, v) if not isinstance(v, str) else v
    return skin([[0, h, 0] for _, h in profile], [[r(a), r(a)] for a, _ in profile], at, m, lv, steps=1, around=n, **k)


GLASS = lambda d="glass", when=None: stuff("glass", "Vidro ou película", "Glass or film", d, "glass film", when)
PHI = (1 + math.sqrt(5)) / 2
knot = lambda r, at, m, lv=MID, n=8, **k: skin([[0, f"-({r})", 0], [0, f"-({r}) * 0.6", 0], [0, f"({r}) * 0.6", 0], [0, r, 0]], [[f"({r}) * 0.35"] * 2, [f"({r}) * 0.9"] * 2, [f"({r}) * 0.9"] * 2, [f"({r}) * 0.35"] * 2], at, m, lv, steps=1, around=n, **k)  # a ball of few faces: hundreds of them stand in one dome


# ------------------------------------------------------------------ the ball of triangles, a fifth of it at a time
def sphere(freq):
    """The points, edges and faces of an icosahedron parted `freq` times and blown up to a ball of radius 1, one of its points on top."""
    top, low = math.atan(0.5), -math.atan(0.5)
    v = [(0, 1, 0)] + [(math.cos(top) * math.sin(math.radians(72 * k)), math.sin(top), math.cos(top) * math.cos(math.radians(72 * k))) for k in range(5)] + [(math.cos(low) * math.sin(math.radians(72 * k + 36)), math.sin(low), math.cos(low) * math.cos(math.radians(72 * k + 36))) for k in range(5)] + [(0, -1, 0)]
    f = [(0, 1 + k, 1 + (k + 1) % 5) for k in range(5)] + [(1 + k, 6 + k, 1 + (k + 1) % 5) for k in range(5)] + [(6 + k, 6 + (k + 1) % 5, 1 + (k + 1) % 5) for k in range(5)] + [(11, 6 + (k + 1) % 5, 6 + k) for k in range(5)]
    pts, seen, edges, faces = [], {}, set(), []

    def at(p):
        l = math.sqrt(sum(c * c for c in p)); p = tuple(c / l for c in p); key = tuple(round(c, 5) + 0.0 for c in p)
        if key not in seen:
            seen[key] = len(pts); pts.append(p)
        return seen[key]
    for a, b, c in f:
        g = [[at([(v[a][i] * (freq - r - s) + v[b][i] * r + v[c][i] * s) / freq for i in range(3)]) for s in range(freq + 1 - r)] for r in range(freq + 1)]
        for r in range(freq):
            for s in range(freq - r):
                faces.append((g[r][s], g[r + 1][s], g[r][s + 1]))
                if s < freq - r - 1:
                    faces.append((g[r + 1][s], g[r + 1][s + 1], g[r][s + 1]))
    for a, b, c in faces:
        edges |= {tuple(sorted(q)) for q in ((a, b), (b, c), (c, a))}
    return pts, sorted(edges), faces


def fifth(points):
    """Whether a thing with these corners is the one of its five turned copies that is written down."""
    x, z = sum(p[0] for p in points) / len(points), sum(p[2] for p in points) / len(points)
    if math.hypot(x, z) < 1e-6:
        return None
    a = math.degrees(math.atan2(x, z)) % 360
    return -1e-4 <= a < 72 - 1e-4 or a > 360 - 1e-4


P_ = lambda p, k=1.0, r="r_": [f"{r} * {num(k * p[0])}", f"{r} * {num(k * p[1])}", f"{r} * {num(k * p[2])}"]


def lattice(freq, low, cond, double=True):
    """The bars, knots and panes of a dome of triangles down to the height `low` of its radius 1."""
    pts, edges, faces = sphere(freq)
    ok = lambda ids: min(pts[k][1] for k in ids) > low - 1e-6
    out, five = [], dict(count=5, turn=[0, "i * 72", 0], when=cond)
    for e in edges:
        if ok(e) and fifth([pts[k] for k in e]):
            out += [tube("rb_", [P_(pts[k]) for k in e], [0, "y0_", 0], "metal", MID, around=6, **five), tube("rb_ * 1.2", [P_(pts[k]) for k in e], [0, "y0_", 0], "metal", FAR, around=3, **dict(five, when=f"({cond}) && (cover == 0 || {1 if fifth([pts[k] for k in e]) and e[0] % 2 == 0 else 0})"))]
            if double:
                out.append(tube("rb_ * 0.7", [P_(pts[k], 0.93) for k in e], [0, "y0_", 0], "metal", MID, around=6, count=5, turn=[0, "i * 72", 0], when=f"({cond}) && double_"))
    used = sorted({k for e in edges if ok(e) for k in e})
    for k in used:
        f = fifth([pts[k]])
        if f is None and pts[k][1] > 0:
            out.append(knot("rb_ * 1.9", ["0", f"y0_ + r_ * {num(pts[k][1])}", "0"], "metal", MID, when=cond))
        elif f:
            a, h = math.degrees(math.atan2(pts[k][0], pts[k][2])), math.hypot(pts[k][0], pts[k][2])
            out.append(knot("rb_ * 1.9", [f"r_ * {num(h)} * sin({num(a)} + i * 72)", f"y0_ + r_ * {num(pts[k][1])}", f"r_ * {num(h)} * cos({num(a)} + i * 72)"], "metal", MID, count=5, when=cond))
            if double:
                out.append(tube("rb_ * 0.6", [P_(pts[k]), P_(pts[k], 0.93)], [0, "y0_", 0], "metal", NEAR, around=5, count=5, turn=[0, "i * 72", 0], when=f"({cond}) && double_"))
    for f in faces:
        if ok(f) and fifth([pts[k] for k in f]):
            a, b, c = (pts[k] for k in f)
            n = [(b[1] - a[1]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[1] - a[1]), (b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2]), (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])]
            if sum(p * q for p, q in zip(n, a)) < 0:
                b, c = c, b
            out.append(sheet(0.012, [P_(a), P_(b), P_(tuple(0.998 * q + 0.002 * p for p, q in zip(b, c))), P_(c)], [0, "y0_", 0], ["glass", "cloth_"], ALL, pick="cover == 1 ? 0 : 1", count=5, turn=[0, "i * 72", 0], when=f"({cond}) && cover > 0"))
    return out


geo = recipe("dome_geodesic", "Geodesic dome", M + "domes of 5 to 30 m parted 2 to 4 times, bars of 25 to 90 mm across and 1 to 3 m long with a ball or a flat hub at every knot; the largest, of two layers, 76 m", ["w", "y0_ + r_ + rb_ * 2", "w"],
    [W(12, 4, 60, "Diâmetro", "Diameter"), choice("parts", "Divisão dos triângulos", "Subdivision", "three", ("two", "2 (barras longas)", "2 (long bars)"), ("three", "3", "3"), ("four", "4 (barras curtas)", "4 (short bars)")), choice("share", "Quanto da esfera", "Share of the sphere", "half", ("half", "Metade", "Half"), ("most", "Três quartos", "Three quarters")), choice("cover", "Fechamento", "Covering", "glass", ("bare", "Só as barras", "Bars alone"), ("glass", "Vidro", "Glass"), ("cloth", "Tecido ou painel", "Cloth or panels")), switch("double_", "Duas camadas", "Two layers", False), length("base", "Altura da mureta", "Height of the low wall", 0.5, 0.05, 3, step=0.05), switch("door", "Entrada", "Entrance", True), METAL("painted_white", "Barras", "Bars"), GLASS("glass", "cover == 1"), stuff("cloth_", "Tecido ou painel", "Cloth or panel", "ptfe_sand", "fabric metal paint wood", "cover == 2"), stuff("wall_", "Mureta", "Low wall", "concrete_fair", "wall stone masonry wood metal")],
    [*lattice(2, 0.0, "parts == 0 && share == 0"), *[p for p in lattice(2, -0.53, "parts == 0 && share == 1")], *lattice(3, -0.20, "parts == 1 && share == 0"), *lattice(3, -0.62, "parts == 1 && share == 1"), *lattice(4, 0.0, "parts == 2 && share == 0", False), *lattice(4, -0.53, "parts == 2 && share == 1", False),
     # a low wall under it, a ring on the wall
     lathe([["rf_ + 0.14", 0], ["rf_ + 0.14", "base"], ["rf_ - 0.14", "base"], ["rf_ - 0.14", 0], ["rf_ + 0.14", 0]], [0, 0, 0], "wall_", ALL), lathe([["rf_ + 0.18", 0], ["rf_ + 0.18", 0.06], ["rf_ - 0.18", 0.06], ["rf_ - 0.18", 0], ["rf_ + 0.18", 0]], [0, "base", 0], "metal", ALL),
     # the entrance: a frame that goes through the skin, two glass leaves
     on("door && w > 5", [box(0.12, 2.5, "dl_", [f"{sg} * 0.96", 0, "rf_ + 0.30 - dl_ / 2 + 0.25"], "metal", ALL, count=2, round=0.01), box(2.04, 0.12, "dl_", [0, 2.45, "rf_ + 0.30 - dl_ / 2 + 0.25"], "metal", ALL, round=0.01), box(0.02, 2.40, "dl_ - 0.1", [f"{sg} * 0.90", 0.02, "rf_ + 0.30 - dl_ / 2 + 0.25"], ["glass"], MID, count=2, pick="0"), *[f_ for s, mv in ((-1, "left"), (1, "right")) for f_ in [box(0.86, 2.36, 0.012, [f"({s}) * 0.44", 0.04, "rf_ + 0.50"], "glass", ALL, moves=mv, hide="left right top bottom"), *[box(0.06, 2.36, 0.045, [f"({s}) * {x}", 0.04, "rf_ + 0.50"], "metal", MID, round=0.004, moves=mv) for x in (0.035, 0.855)], *[box(0.86, 0.06, 0.045, [f"({s}) * 0.445", y, "rf_ + 0.50"], "metal", MID, round=0.004, moves=mv) for y in (0.04, 2.34)], tube(0.012, [[f"({s}) * 0.09", 0.9, 0.03], [f"({s}) * 0.09", 0.9, 0.07], [f"({s}) * 0.09", 1.4, 0.07], [f"({s}) * 0.09", 1.4, 0.03]], [0, 0, "rf_ + 0.50"], "metal", NEAR, bend=0.03, moves=mv)]]])],
    dict(rb_="clamp(w * 0.0030, 0.018, 0.10)", r_="w / 2 - rb_ * 2", lo_="share == 0 ? (parts == 1 ? 0.188 : 0) : (parts == 1 ? 0.605 : parts == 0 ? 0.526 : 0.526)", y0_="base + 0.05 + r_ * lo_", rf_="r_ * sqrt(1 - lo_ * lo_)", dl_="min(3, 1.1 + w * 0.05)"), mount=0, fixed="yz", over=0.9, loose=True, clear=dict(front=1.2),
    moving=[dict(id=k, name=two(a, b), kind="hinge", axis=[0, 1, 0], each=1, at=[f"({s}) * 0.88", 0, "rf_ + 0.50"], open=o, seconds=1.2, when="door && w > 5") for k, a, b, s, o in (("left", "Porta esquerda", "Left door", -1, -95), ("right", "Porta direita", "Right door", 1, 95))], anchors=[anchor("enter", "walk", [0, 0, "rf_ + 1.4"], 180)], facts=[fact("floor", "Área coberta", "Covered floor", "pi * rf_ * rf_", "m2")])

# ------------------------------------------------------------------ domes of film cushions, and the inflated hall
def cells(freq, low, cond):
    """Hexagons and pentagons about the knots of the ball of triangles: tubes along their edges, a swollen pillow in each."""
    pts, edges, faces = sphere(freq)
    mid = []
    for f in faces:
        c = [sum(pts[k][i] for k in f) / 3 for i in range(3)]; l = math.sqrt(sum(q * q for q in c)); mid.append(tuple(q / l for q in c))
    near = {k: [n for n, f in enumerate(faces) if k in f] for k in range(len(pts))}
    five = dict(count=5, turn=[0, "i * 72", 0], when=cond)
    out, bars = [], set()
    for k, ring_ in near.items():
        if min(mid[n][1] for n in ring_) < low:
            continue
        p = pts[k]
        up = (0, 1, 0) if abs(p[1]) < 0.99 else (0, 0, 1)
        u = [up[1] * p[2] - up[2] * p[1], up[2] * p[0] - up[0] * p[2], up[0] * p[1] - up[1] * p[0]]; l = math.sqrt(sum(q * q for q in u)); u = [q / l for q in u]
        v = [p[1] * u[2] - p[2] * u[1], p[2] * u[0] - p[0] * u[2], p[0] * u[1] - p[1] * u[0]]
        ring_ = sorted(ring_, key=lambda n: -math.atan2(sum(a * b for a, b in zip(mid[n], v)), sum(a * b for a, b in zip(mid[n], u))))
        for a, b in zip(ring_, ring_[1:] + ring_[:1]):
            bars.add(tuple(sorted((a, b))))
        f = fifth([p])
        lone = f is None and p[1] > 0
        if not (f or lone):
            continue
        size = math.dist(p, mid[ring_[0]])
        net = []
        for t, puff_ in ((0.0, 0.30), (0.40, 0.25), (0.75, 0.13), (0.97, 0.0)):
            for n in ring_ + ring_[:1]:
                q = [p[i] + (mid[n][i] - p[i]) * t for i in range(3)]; l = math.sqrt(sum(c * c for c in q)); net.append(P_([c / l for c in q], 1 + puff_ * size))
        m = len(ring_) + 1
        flip = [net[r * m + m - 1 - c] for r in range(4) for c in range(m)]
        out.append(shell(m, flip, 0.004, [0, "y0_", 0], "glass", ALL, steps=1, hide="back left right top bottom", **(five if f else dict(when=cond))))
    for a, b in sorted(bars):
        if fifth([mid[a], mid[b]]):
            out.append(tube("rb_", [P_(mid[a]), P_(mid[b])], [0, "y0_", 0], "metal", ALL, around=5, **five))
    for n in sorted({n for e in bars for n in e}):
        if fifth([mid[n]]):
            a, h = math.degrees(math.atan2(mid[n][0], mid[n][2])), math.hypot(mid[n][0], mid[n][2])
            out.append(knot("rb_ * 1.7", [f"r_ * {num(h)} * sin({num(a)} + i * 72)", f"y0_ + r_ * {num(mid[n][1])}", f"r_ * {num(h)} * cos({num(a)} + i * 72)"], "metal", MID, 6, count=5, when=cond))
    return out


hall = lambda u, v: [f"w / 2 * {num(math.copysign(abs(math.cos(u)) ** 0.62, math.cos(u)) * math.cos(v) ** 0.62)}", f"hl_ * {num(math.sin(v) ** 0.8 if v > 0 else 0)}", f"d_ / 2 * {num(math.copysign(abs(math.sin(u)) ** 0.62, math.sin(u)) * math.cos(v) ** 0.62)}"]
RING = [math.radians(a) for a in range(0, 361, 15)]
air = recipe("air_dome", "Film dome or air hall", M + "domes of hexagons 5 to 11 m across in tubes of 19 to 50 cm, 25 to 125 m wide; air halls of 20 to 45 m by 35 to 70 m and 8 to 14 m high held by a net of cables, with a lock of two doors", ["w", "form == 0 ? y0_ + r_ * 1.03 : hl_ + 0.05", "form == 0 ? w : d_"],
    [W(24, 8, 70), length("d", "Comprimento", "Length", 34, 10, 90, "z", when="form == 1"), choice("form", "Tipo", "Kind", "cells", ("cells", "Hexágonos com almofadas", "Hexagons with pillows"), ("hall", "Salão inflado com cabos", "Inflated hall with cables")), choice("parts", "Tamanho dos hexágonos", "Size of the hexagons", "small", ("large", "Grandes", "Large"), ("small", "Pequenos", "Small"), when="form == 0"), length("h", "Altura", "Height", 9, 4, 18, "y", when="form == 1"), choice("bands", "Janelas claras no tecido", "Clear bands in the cloth", "some", ("none", "Sem", "None"), ("some", "Com", "Some"), when="form == 1"), METAL("painted_white", "Tubos e cabos", "Tubes and cables"), {**GLASS("etfe_clear", "form == 0")}, stuff("cloth_", "Tecido", "Cloth", "etfe_white", "fabric film", "form == 1"), stuff("wall_", "Base", "Base", "concrete_fair", "wall stone masonry")],
    [*cells(3, -0.05, "form == 0 && parts == 0"), *cells(4, -0.02, "form == 0 && parts == 1"), lathe([["r_ * 1.02", 0], ["r_ * 1.02", "0.5 + r_ * 0.04"], ["r_ * 0.985", "0.5 + r_ * 0.04"], ["r_ * 0.985", 0], ["r_ * 1.02", 0]], [0, 0, 0], "wall_", ALL, when="form == 0"),
     # the inflated hall: a rounded body, cables that cross and draw it in, a kerb, the lock
     on("form == 1", [shell(25, [hall(-u, math.radians(v)) for v in (0, 12, 26, 42, 60, 78, 90) for u in RING], 0.01, [0, 0.05, 0], "cloth_", ALL, steps=3, hide="back"), *[tube("0.022", [[f"({a}) * 1.006", f"({b}) * 1.010 + 0.05", f"({c}) * 1.006"] for a, b, c in [hall(math.radians(o + s * 75 * t), math.radians(90 * t)) for t in (0, 0.07, 0.14, 0.22, 0.30, 0.40, 0.50, 0.62, 0.74, 0.88)]], [0, 0, 0], "metal", MID, around=4) for o in range(0, 360, 15) for s in (1, -1)],
        *[shell(5, [[f"({a}) * 1.0015", f"({b}) * 1.002 + 0.05", f"({c}) * 1.0015"] for v in (14, 24, 34) for a, b, c in [hall(math.radians(o - 5 * n), math.radians(v)) for n in (-2, -1, 0, 1, 2)]], 0.004, [0, 0, 0], "etfe_clear", MID, steps=2, hide="back left right top bottom", when="bands == 1") for o in (0, 30, 150, 180, 210, 330)],
        shell(25, [[f"({hall(-u, 0)[0]}) * {k}", y, f"({hall(-u, 0)[2]}) * {k}"] for k, y in ((1.02, 0), (1.02, 0.35), (0.985, 0.35)) for u in RING], 0.05, [0, 0, 0], "wall_", ALL, steps=2), box(2.6, 2.7, 3.4, [0, 0, "d_ / 2 + 0.9"], "metal", ALL, round=0.03), *[box(1.0, 2.15, 0.05, [f"{x} * 0.52", 0.06, "d_ / 2 + 2.62"], "window_dark", ALL, round=0.006, moves=mv) for x, mv in ((-1, "left"), (1, "right"))], box(2.3, 0.10, 0.06, [0, 2.24, "d_ / 2 + 2.61"], "wall_", MID), *[box(0.03, 0.5, 0.05, [f"{x} * 0.10", 0.85, "d_ / 2 + 2.67"], "steel_satin", NEAR, moves=mv, round=0.01) for x, mv in ((-1, "left"), (1, "right"))], tube(0.35, [["w / 2 - 0.4", 0.6, 0], ["w / 2 + 1.0", 0.6, 0]], [0, 0, "-d_ * 0.2"], "wall_", MID, around=12), box(1.6, 1.5, 1.4, ["w / 2 + 1.4", 0, "-d_ * 0.2"], "metal", ALL, round=0.03), cyl(0.45, 0.06, ["w / 2 + 1.4", 1.48, "-d_ * 0.2"], "steel_gap", MID)])],
    dict(rb_="clamp(w * 0.0045, 0.03, 0.22)", r_="w / 2 / 1.03", y0_="0.5", hl_="min(h, w * 0.6)", d_="max(d, w)"), mount=0, fixed="", over=2.8, loose=True, clear=dict(front=2),
    moving=[dict(id=k, name=two(a, b), kind="hinge", axis=[0, 1, 0], each=1, at=[f"({s}) * 1.02", 0, "d_ / 2 + 2.62"], open=o, seconds=1.2, when="form == 1") for k, a, b, s, o in (("left", "Porta esquerda", "Left door", -1, -95), ("right", "Porta direita", "Right door", 1, 95))], facts=[fact("floor", "Área coberta", "Covered floor", "form == 0 ? pi * w * w / 4 : w * d_ * 0.93", "m2")])

# ------------------------------------------------------------------ folded plates
FX = "-w / 2 + fw_ * (i + 0.5)"
plate = lambda s, lv=ALL, m="shell_": sheet("t_", [[f"({s}) * fw_ / 2", "yv_", "d / 2 - cut_"], [0, "yv_ + ri_", "d / 2"], [0, "yv_ + ri_", "-d / 2"], [f"({s}) * fw_ / 2", "yv_", "-d / 2 + cut_"]][::1 if s > 0 else -1], [FX, 0, 0], m, lv, count="folds")
fold = recipe("folded_plate", "Folded plate roof", M + "plates of 8 to 15 cm, folds 3 to 8 m wide and 1 to 2.50 m deep, spans of 10 to 40 m; a chapel of 17 spires of tetrahedra clad in aluminium, 23 to 45 m high", ["w", "h", "d"],
    [W(18, 4, 60), D(12, 4, 40), H(5.6, 2.6, 24), choice("form", "Tipo", "Kind", "roof", ("roof", "Cobertura com vidro", "Roof with glass under the folds"), ("canopy", "Marquise em vigas", "Canopy on beams"), ("spires", "Pregas que sobem do chão", "Folds that ri_ from the ground")), count("folds", "Dobras", "Folds", 5, 1, 16), length("rise", "Altura da dobra", "Depth of a fold", 1.5, 0.5, 5, step=0.05, when="form < 2"), length("cut", "Corte inclinado das pontas", "Slant of the ends", 0.8, 0, 3, step=0.05, when="form < 2"), stuff("shell_", "Placas", "Plates", "concrete_white_smooth", "wall concrete metal wood paint"), GLASS("glass_tint", "form != 1"), METAL("alu_bronze", "Caixilhos", "Window frames", "frame")],
    [on("form < 2", [plate(1), plate(-1), *[box("0.10", "0.12", "d - 2 * cut_ - 0.1", ["-w / 2 + clamp(fw_ * i, 0.05, w - 0.05)", "yv_ - 0.10", 0], "shell_", ALL, count="folds + 1")]]),
     # a roof on walls of glass: columns under the valleys, glass that fills the folds
     on("form == 0", [box("cw_", "yv_ - 0.06", "cw_ * 1.6", ["-w / 2 + clamp(fw_ * (i % (folds + 1)), cw_ / 2, w - cw_ / 2)", 0, "(i <= folds ? 1 : -1) * (d / 2 - cut_ - cw_)"], "shell_", ALL, count="2 * (folds + 1)", round=0.02), *[prism(0.012, [["-fw_ / 2 + 0.03", 0], ["fw_ / 2 - 0.03", 0], [0, "ri_ - t_"]], [FX, "yv_ - 0.03", f"({s}) * (d / 2 - cut_ - cw_)"], "glass", ALL, count="folds") for s in (1, -1)], *[box("w - 0.1", "yv_ - 0.12", 0.012, [0, 0.03, f"({s}) * (d / 2 - cut_ - cw_)"], "glass", ALL, hide="left right top bottom") for s in (1, -1)], *[box("w - 0.05", 0.09, 0.07, [0, y, f"({s}) * (d / 2 - cut_ - cw_)"], "frame", ALL, round=0.005) for s in (1, -1) for y in ("0", "yv_ - 0.12")], *[box(0.05, "yv_ - 0.06", 0.08, ["-w / 2 + w * (i + 0.5) / nm_", 0, f"({s}) * (d / 2 - cut_ - cw_)"], "frame", MID, count="nm_", round=0.004) for s in (1, -1)], *[bar(0.022, [[0, 0, 0], [0, "ri_ - t_ - 0.05", 0]], [FX, "yv_ - 0.03", f"({s}) * (d / 2 - cut_ - cw_)"], "frame", MID, count="folds") for s in (1, -1)]]),
     on("form == 1", [box("cw_ * 1.2", "yv_ - 0.08", "cw_ * 1.2", ["(i % nc_ - (nc_ - 1) / 2) * w * 0.8 / max(1, nc_ - 1)", 0, "(i < nc_ ? 1 : -1) * d * 0.26"], "shell_", ALL, count="2 * nc_", round=0.03), *[box("w * 0.94", 0.34, "cw_ * 1.1", [0, "yv_ - 0.42", f"({s}) * d * 0.26"], "shell_", ALL, round=0.02) for s in (1, -1)]]),
     # spires: pairs of tall folds that lean together at the top, glass between one pair and the next
     on("form == 2", [*[sheet(0.10, pts[::1 if s > 0 else -1], ["-w / 2 + fw_ * (i + 0.5)", 0, 0], "shell_", ALL, count="folds") for s in (1, -1) for pts in ([[f"({s}) * fw_ * 0.5", 0, "d / 2"], [f"({s}) * fw_ * 0.5", "h * 0.40", "d * 0.26"], [0, "h", 0], [0, "h * 0.02", "d / 2 - fw_ * 0.5"]], [[f"({s}) * fw_ * 0.5", "h * 0.40", "-d * 0.26"], [f"({s}) * fw_ * 0.5", 0, "-d / 2"], [0, "h * 0.02", "-d / 2 + fw_ * 0.5"], [0, "h", 0]])], *[sheet(0.10, [[f"({s}) * fw_ * 0.5", "h * 0.40", "d * 0.26"], [f"({s}) * fw_ * 0.5", "h * 0.40", "-d * 0.26"], [0, "h", -0.01], [0, "h", 0.01]][::1 if s > 0 else -1], ["-w / 2 + fw_ * (i + 0.5)", 0, 0], "shell_", ALL, count="folds") for s in (1, -1)], *[bar(0.05, [[0, 0, f"({s}) * d / 2"], [0, "h * 0.40", f"({s}) * d * 0.26"]], ["-w / 2 + fw_ * i", 0, 0], "frame", ALL, count="folds + 1") for s in (1, -1)], bar(0.05, [[0, "h * 0.40", "d * 0.26"], [0, "h * 0.40", "-d * 0.26"]], ["-w / 2 + fw_ * i", 0, 0], "frame", ALL, count="folds + 1"), *[sheet(0.012, [["0", 0, "-d / 2"], ["0", 0, "d / 2"], ["0", "h * 0.40", "d * 0.26"], ["0", "h * 0.40", "-d * 0.26"]][::s], [f"({s}) * (w / 2 - 0.02)", 0, 0], "glass", ALL) for s in (1, -1)]])],
    dict(fw_="w / folds", t_="0.12", ri_="min(rise, h * 0.42)", yv_="h - min(rise, h * 0.42) - 0.08", cut_="min(cut, d * 0.25)", cw_="clamp(w / folds * 0.09, 0.16, 0.5)", nm_="max(2, round(w / 1.5))", nc_="max(2, round(w / 7))"), mount=0, over=0.15, loose=True, facts=[fact("floor", "Área coberta", "Covered floor", "w * d", "m2")])

# ------------------------------------------------------------------ stadium canopy, in bays that join into a ring
TURN = [0, "(i - (bays - 1) / 2) * curve", 0]
ZC = "-d / 2 - rc_"
sp = lambda x, y, z: [x, y, f"rc_ + {z}"]  # measured from the middle of the ring; z runs from the back of the roof to its free edge... towards the middle
Zb, Zf = "d", "0"
stad = recipe("roof_stadium", "Stadium canopy", M + "canopies that reach 20 to 60 m out in bays of 8 to 16 m, triangular trusses 2 to 5 m deep of tubes of 15 to 60 cm, light cloth or sheet between; acrylic panes of 3 m on nets of cables every 75 cm", ["w_ + 2 * clamp(d * 0.04, 0.4, 1.4) + 0.4", "h", "d + sag_"],
    [count("bays", "Módulos", "Bays", 3, 1, 20), length("bay", "Largura do módulo atrás", "Width of a bay at the back", 9, 5, 18, step=0.5), D(22, 8, 60, "Balanço", "Reach"), H(11, 5, 30), number("curve", "Curva por módulo", "Turn of each bay", "angle", "deg", 6, 1, 30, 0.5), choice("form", "Cobertura", "Covering", "cloth", ("cloth", "Tecido entre treliças", "Cloth between trusses"), ("sheet", "Chapa sobre nervuras", "Sheet on ribs"), ("panes", "Painéis claros em cabos", "Clear panes on cables")), switch("lamps", "Refletores na borda", "Floodlights on the edge", True), METAL("painted_white", "Aço", "Steel"), stuff("cloth_", "Tecido, chapa ou painel", "Cloth, sheet or panes", "etfe_white", "fabric film metal glass paint")],
    [],
    dict(cv_="curve", rc_="bay / 2 / tan(cv_ / 2)", w_="1", wf_="1", sag_="0", yb_="h * 0.62", ty_="h - 0.4"), mount=0, fixed="x", over=2.6, loose=True, facts=[fact("floor", "Área coberta", "Covered area", "bays * (bay + bf_) / 2 * d", "m2")])
bw = lambda z: f"(bay * (rc_ - ({z})) / rc_)"  # the width of a bay `z` metres in from its back
pt = lambda x, y, z: [x, y, f"-(rc_ - ({z}))"]
half_ = "bay / 2"
up_ = lambda z: f"(yt_ + ({z}) / d * lift_)"
n_ = 7
truss = []
for k in range(n_):
    z0, z1, zm = f"d * {num(k / n_)}", f"d * {num((k + 1) / n_)}", f"d * {num((k + 0.5) / n_)}"
    dp0, dp1 = f"dt_ * {num(1 - 0.72 * k / n_)}", f"dt_ * {num(1 - 0.72 * (k + 1) / n_)}"
    for s in (1, -1):
        truss += [tube("rt_ * 0.45", [pt(f"({s}) * wt_", up_(z0), z0), pt("0", f"{up_(zm)} - dt_ * {num(1 - 0.72 * (k + 0.5) / n_)}", zm), pt(f"({s}) * wt_", up_(z1), z1)], [0, 0, "zc_"], "metal", MID, around=4)]
    truss += [tube("rt_ * 0.35", [pt("-wt_", up_(z0), z0), pt("wt_", up_(z0), z0)], [0, 0, "zc_"], "metal", NEAR, around=5)]
chord = [tube("rt_", [pt(f"({s}) * wt_", up_("0"), "0"), pt(f"({s}) * wt_", up_("d"), "d")], [0, 0, "zc_"], "metal", ALL, around=6) for s in (1, -1)] + [tube("rt_ * 1.1", [pt("0", f"{up_('0')} - dt_", "0"), pt("0", f"{up_('d')} - dt_ * 0.28", "d")], [0, 0, "zc_"], "metal", ALL, around=8)]
legs = [tube("rt_ * 1.3", [pt("0", "0", "0.6"), pt("0", f"{up_('0')} - dt_", "0.05")], [0, 0, "zc_"], "metal", ALL, around=8), tube("rt_ * 0.9", [pt("0", "0", "0.6"), pt("0", f"{up_('d * 0.30')} - dt_ * 0.8", "d * 0.30")], [0, 0, "zc_"], "metal", ALL, around=8), *[tube("rt_ * 0.7", [pt("0", "h * 0.30", "0.45"), pt(f"({s}) * wt_", up_("0"), "0")], [0, 0, "zc_"], "metal", NEAR, around=8) for s in (1, -1)], cyl("rt_ * 3", 0.10, ["(rc_ - 0.6) * sin((i - bays / 2) * cv_)", 0, "zc_ - (rc_ - 0.6) * cos((i - bays / 2) * cv_)"], "metal", NEAR)]
for p in truss + chord + legs[:-1]:
    p.update(count="bays + 1", turn=[0, "-(i - bays / 2) * curve", 0])
legs[-1].update(count="bays + 1", levels=NEAR)
cover = []
for lv, cs, zs in ((NEAR, 4, 5), (FROM_MID, 2, 2)):
    net = [pt(f"({num(2 * c / cs - 1)}) * ({bw(f'd * {num(r / zs)}')} / 2 - wt_ * 0.6)", f"{up_(f'd * {num(r / zs)}')} + (form == 0 ? -0.9 : 0.06) * {num(1 - (2 * c / cs - 1) ** 2)} + 0.05", f"d * {num(r / zs)}") for r in range(zs + 1) for c in range(cs + 1)]
    cover += [shell(cs + 1, net, 0.012, [0, 0, "zc_"], "cloth_", lv, count="bays", turn=[0, "-(i - (bays - 1) / 2) * curve", 0], steps=2 if lv == NEAR else 1, when="form == 0"), shell(cs + 1, [[a, f"{b} + (form == 2 ? -0.25 : 0)", c] for a, b, c in net], 0.02, [0, 0, "zc_"], "cloth_", lv, count="bays", turn=[0, "-(i - (bays - 1) / 2) * curve", 0], steps=1, when="form > 0")]
ribs = [tube("rt_ * 0.8", [pt(f"-({bw(z)}) / 2 + wt_", f"{up_(z)} - 0.14", z), pt(f"({bw(z)}) / 2 - wt_", f"{up_(z)} - 0.14", z)], [0, 0, "zc_"], "metal", MID, around=5, count="bays", turn=[0, "-(i - (bays - 1) / 2) * curve", 0], when="form == 1") for z in [f"d * {num(k / 8)}" for k in range(9)]]
nets = [tube(0.018, [pt(f"-({bw(z)}) / 2", f"{up_(z)} - 0.10", z), pt(f"({bw(z)}) / 2", f"{up_(z)} - 0.10", z)], [0, 0, "zc_"], "metal", NEAR, around=5, count="bays", turn=[0, "-(i - (bays - 1) / 2) * curve", 0], when="form == 2") for z in [f"d * {num(k / 14)}" for k in range(15)]] + [tube(0.018, [pt(f"({num(q)}) * bay", up_("0") + " - 0.12", "0"), pt(f"({num(q)}) * {bw('d')}", up_("d") + " - 0.12", "d")], [0, 0, "zc_"], "metal", NEAR, around=5, count="bays", turn=[0, "-(i - (bays - 1) / 2) * curve", 0], when="form == 2") for q in (-0.4, -0.3, -0.2, -0.1, 0, 0.1, 0.2, 0.3, 0.4)]
edge_ = [tube("rt_ * 1.2", [pt(f"-({bw('d')}) / 2", up_("d"), "d"), pt(f"({bw('d')}) / 2", up_("d"), "d")], [0, 0, "zc_"], "metal", ALL, around=8, count="bays", turn=[0, "-(i - (bays - 1) / 2) * curve", 0]), tube("rt_ * 1.2", [pt("-bay / 2", up_("0"), "0"), pt("bay / 2", up_("0"), "0")], [0, 0, "zc_"], "metal", ALL, around=8, count="bays", turn=[0, "-(i - (bays - 1) / 2) * curve", 0])]
flood = on("lamps", [part("box", l_, lv, [f"(rc_ - d + 0.2) * sin(a_) + {x} * cos(a_)", f"{up_('d')} - 0.75", f"zc_ - (rc_ - d + 0.2) * cos(a_) + {x} * sin(a_)"], size=[0.5, 0.42, dp], count="bays", let=dict(a_="(i - (bays - 1) / 2) * cv_"), turn=[-20 if l_ != "metal" else -20, "-a_", 0], round=0.02) for x in (-0.65, 0.0, 0.65) for l_, lv, dp in (("metal", MID, 0.22),)]) + on("lamps", [part("box", "lamp_strip", MID, [f"(rc_ - d + 0.2 - 0.115) * sin(a_) + {x} * cos(a_)", f"{up_('d')} - 0.75", f"zc_ - (rc_ - d + 0.2 - 0.115) * cos(a_) + {x} * sin(a_)"], size=[0.42, 0.34, 0.02], count="bays", let=dict(a_="(i - (bays - 1) / 2) * cv_"), turn=[-20, "-a_", 0]) for x in (-0.65, 0.0, 0.65)])
stad["parts"] = flat_list([truss, chord, legs, cover, ribs, nets, edge_, flood])
stad["let"] = lets(cv_="min(curve, 360 / bays)", rc_="bay / 2 / tan(cv_ / 2)", ha_="min(180, bays * cv_ / 2)", w_="ha_ > 90 ? 2 * rc_ : 2 * rc_ * sin(ha_)", bf_="bay * (rc_ - min(d, rc_ * 0.9)) / rc_", wf_="0", sag_="ha_ > 90 ? rc_ * (1 - cos(ha_)) - d : (1 - cos(ha_)) * max(0, rc_ - d)", yt_="h - 0.6 - lift_", lift_="h * 0.12", dt_="clamp(d * 0.13, 1.0, 4)", wt_="clamp(d * 0.04, 0.4, 1.4)", rt_="clamp(d * 0.006, 0.07, 0.3)", zc_="rc_ - (d + sag_) / 2 + 0.0")
stad["let"] = [l for l in stad["let"] if l["id"] != "yt_"][:]
k_ = next(n for n, l in enumerate(stad["let"]) if l["id"] == "lift_"); stad["let"].insert(k_ + 1, dict(id="yt_") | {"is": "h - 0.6 - lift_"})

# a canopy never reaches past the middle of its own bend: what is drawn is the depth asked for, or nine tenths of that radius
short = lambda v: re.sub(r"(?<![A-Za-z0-9_.])d(?![A-Za-z0-9_(])", "dq_", v)
def said(v, key=None):
    """`short` for sums alone: ids, names and words stay as they are."""
    if isinstance(v, dict):
        return {k: q if k in ("id", "name", "material", "picture", "shape", "kind", "pt", "en", "unit", "axis") else said(q, k) for k, q in v.items()}
    return [said(q) for q in v] if isinstance(v, list) else short(v) if isinstance(v, str) else v
for key in ("box", "parts", "let", "lights", "anchors", "facts", "over"):
    if key in stad:
        stad[key] = said(stad[key])
at_ = next(n for n, l in enumerate(stad["let"]) if l["id"] == "rc_")
stad["let"].insert(at_ + 1, {"id": "dq_", "is": "min(d, rc_ * 0.9)"})

if __name__ == "__main__":
    save(geo, air, fold, stad)
