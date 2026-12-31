"""build.lot_access, what lies on the ground or covers it: stalls, canopies, bumps, docks, drains. Written by lot_access.py."""
from facade import DIGIT, S, outlines, whole_
from lot_access import *

LINE = choice("line", "Cor das faixas", "Line colour", "white", ("white", "Branca", "White"), ("yellow", "Amarela", "Yellow"))
GROUND_ = choice("ground", "Piso", "Surface", "asphalt", ("none", "Sem piso", "None"), ("asphalt", "Asfalto", "Asphalt"), ("concrete", "Concreto", "Concrete"), ("pavers", "Bloco intertravado", "Block pavers"))
SURFACES, PAINT = ["asphalt", "concrete_fair", "paver_grey"], ["road_paint", "safety_yellow"]
GY = "(ground > 0 ? 0.01 : 0)"  # the top of the surface: what is painted stands 1.5 to 3 mm above it


def outline(points):
    """Points of a flat figure, turned so that they run anticlockwise."""
    return points if sum(points[k - 1][0] * points[k][1] - points[k][0] * points[k - 1][1] for k in range(len(points))) > 0 else points[::-1]


def strokes(lines, wide, tall, r, at, m, lv=MID, **k):
    """Lines of a letter or a sign, painted on the ground: (0, 0) to (1, 1) becomes wide x tall, its top away from the reader."""
    return [tube(r, [[round((x - 0.5) * wide, 4), 0, round((0.5 - y) * tall, 4)] for x, y in line], at, m, lv, section="flat", thick=0.0014, **k) for line in lines]


def ground_word(text, wide, tall, r, at, m, lv=MID, turn=0, gap=0.5, **k):
    """A word of paint on the ground, `wide` x `tall` in all, its strokes 2 r broad; it turns about y with its stall."""
    x, out = 0, []
    unit = (wide - 2 * r) / (sum(S[c][0] for c in text) + gap * (len(text) - 1))
    for c in text:
        lines = [[((x + a) * unit - wide / 2 + r, (b - 0.5) * (tall - 2 * r)) for a, b in line] for line in S[c][1]]
        out += [prism(0.0014, [[round(a, 4), round(b, 4)] for a, b in q], at, m, lv, turn=[-90, turn, 0], **k) for q in outlines(lines, r, whole_(c))]
        x += S[c][0] + gap
    return out


def digits(number_, places, cap, draw):
    """A whole number written with strokes. `draw(line, x, when)` draws one stroke; x is where its digit starts, a formula of the number's length."""
    out = []
    for p in range(places):
        for d, lines in DIGIT.items():
            here = f"floor({number_} / {10 ** p}) % 10 == {d}" + (f" && {number_} >= {10 ** p}" if p else "")
            long = " + ".join(f"({number_} >= {10 ** q} ? 1 : 0)" for q in range(1, places)) or "0"
            out += [draw(line, f"({cap}) * 0.86 * (({long}) / 2 - {p})", here) for line in lines]
    return out


CHAIR = ([[(0.4, 0.71), (0.42, 0.42), (0.67, 0.42), (0.77, 0.15), (0.88, 0.19)], [(0.41, 0.57), (0.63, 0.57)]], (0.4, 0.86, 0.075), (0.47, 0.3, 0.235))
BOLT = [(0.56, 1), (0.2, 0.44), (0.46, 0.44), (0.36, 0), (0.82, 0.6), (0.54, 0.6), (0.74, 1)]


def chair(size, x, y, z, when="1", turn_="0", blue="plastic_blue", **k):
    """The figure in a wheelchair on its blue square, made of shapes."""
    lines, (hx_, hy_, hr), (cx, cy, r) = CHAIR
    place = lambda a, b: [f"{x} + {size} * ({a - 0.5:.3f} * cos({turn_}) + {b - 0.5:.3f} * -sin({turn_}))", f"{y} + 0.0022", f"{z} - {size} * ({b - 0.5:.3f} * cos({turn_}) + {a - 0.5:.3f} * sin({turn_}))"]
    return on(when, [box(size * 1.2, 0.0015, size * 1.2, [x, y, z], blue, ALL, hide="bottom", turn=[0, turn_, 0], **k), strokes(lines, size, size, size * 0.042, [x, f"{y} + 0.0022", z], "road_paint", turn=[0, turn_, 0], **k), cyl(size * hr, 0.0014, [place(hx_, hy_)[0], f"{y} + 0.0015", place(hx_, hy_)[2]], "road_paint", MID, hide="bottom", **k),
                      lathe([[size * (r - 0.04), 0], [size * (r + 0.04), 0], [size * (r + 0.04), 0.0014], [size * (r - 0.04), 0.0014], [size * (r - 0.04), 0]], [place(cx, cy)[0], f"{y} + 0.0015", place(cx, cy)[2]], "road_paint", MID, sweep=225, turn=[0, f"{turn_} + 118", 0], **k)])


def stopper(long, x, y, z, turn_="0", count_=1, lv=ALL, r=0.012, **k):
    """A low rubber stop for the wheels, with its yellow ends."""
    return [box(long, 0.1, 0.15, [x, y, z], "rubber", lv, count=count_, round=r, turn=[0, turn_, 0], **k), *[box(0.14, 0.1012, 0.1512, [f"{x} + {s} * ({long}) * 0.3 * cos({turn_})", y, f"{z} - {s} * ({long}) * 0.3 * sin({turn_})"], "safety_yellow", MID, count=count_, round=r, hide="bottom", turn=[0, turn_, 0], **k) for s in (-1, 1)]]


# ------------------------------------------------------------------ one stall: across is u, along the car is y; a slant shifts what lies further back
def slanted(u0, u1, y0, y1, h, y, m, lv=ALL, **k):
    p = lambda u, q: [f"({u}) / co + ({q}) * ta", q]
    return upright([p(u0, y0), p(u1, y0), p(u1, y1), p(u0, y1)], h, [0, y, 0], m, lv, **k)


at_stall = lambda back: [f"uc / co + ({back}) * ta", f"-({back})"]
sx0, sz0 = at_stall("1.35 - dz / 2")
stall = recipe("stall", "Parking stall", "ABNT NBR 9050: accessible space with an additional 1.20 m strip and the international symbol of access; market sizes: 2.30 to 2.50 x 4.80 to 5.00 m, line of 10 cm, wheel stop 60 cm from the back", ["(w + hz) / co + dz * abs(ta)", 0.12, "dz"],
    [W(2.5, 2.2, 3.6), D(5, 4.2, 6.5, "Comprimento", "Length"), angle("slant", "Inclinação da vaga", "Slant", 0, -45, 45, step=5), choice("kind", "Vaga", "Stall", "common", ("common", "Comum", "Common"), ("access", "Acessível", "Accessible"), ("electric", "Elétrica", "Electric"), ("elder", "Pessoa idosa", "Elderly")), SIDE("Faixa zebrada", "Hatched aisle", "right", when="kind == 1"), count("number", "Número pintado (0 = sem)", "Painted number (0 = none)", 12, 0, 999, "kind == 0"), switch("stop", "Batente de roda", "Wheel stop", True), GROUND_, LINE],
    [slanted("-(w + hz) / 2", "(w + hz) / 2", "-dz / 2", "dz / 2", 0.01, 0, SURFACES, count="ground > 0 ? 1 : 0", pick="ground - 1", joined=True),
     slanted("-(w + hz) / 2 + (w + hz - 0.1) * i", "-(w + hz) / 2 + (w + hz - 0.1) * i + 0.1", "-dz / 2", "dz / 2", 0.002, "gy", PAINT, count=2, pick="line"), slanted("uc + sd * w / 2 - 0.05", "uc + sd * w / 2 + 0.05", "-dz / 2", "dz / 2", 0.002, "gy", PAINT, when="kind == 1", pick="line"), slanted("-(w + hz) / 2 + 0.1", "(w + hz) / 2 - 0.1", "dz / 2 - 0.1", "dz / 2", 0.002, "gy", PAINT, pick="line"),
     slanted("uc - w / 2 + 0.16", "uc + w / 2 - 0.16", "-dz / 2 + 0.06", "dz / 2 - 0.16", 0.0012, "gy", "safety_green", when="kind == 2"),
     upright([["(ua - 0.56) / co + yy * ta", "yy"], ["(ua + 0.56) / co + (yy + 0.8) * ta", "yy + 0.8"], ["(ua + 0.56) / co + (yy + 0.95) * ta", "yy + 0.95"], ["(ua - 0.56) / co + (yy + 0.15) * ta", "yy + 0.15"]], 0.002, [0, "gy", 0], PAINT, ALL, let=dict(yy="-dz / 2 + 0.05 + (dz - 1.15) * i / (nh - 1)"), count="kind == 1 ? nh : 0", pick="line"),
     chair(1.3, sx0, "gy", sz0, "kind == 1", "-slant"), on("kind == 2", [prism(0.0014, outline([((a - 0.5) * 1.1, (b - 0.5) * 1.5) for a, b in BOLT]), [sx0, "gy + 0.0022", sz0], "road_paint", MID, turn=[-90, "-slant", 0]), lathe([[0.86, 0], [0.94, 0], [0.94, 0.0014], [0.86, 0.0014], [0.86, 0]], [sx0, "gy + 0.0015", sz0], "road_paint", MID)]),
     ground_word("SENIOR", 1.75, 1.0, 0.038, [sx0, "gy + 0.0022", sz0], "road_paint", when="kind == 3", turn="-slant"),
     digits("number", 3, 0.5, lambda line, x, when: tube(0.032, [[f"{x} + {(a - 0.28) * 0.5:.3f}", 0, round((0.5 - b) * 0.8, 3)] for a, b in line], [at_stall("0.85 - dz / 2")[0], "gy + 0.001", at_stall("0.85 - dz / 2")[1]], "road_paint", MID, section="flat", thick=0.0014, turn=[0, "-slant", 0], when=f"kind == 0 && number > 0 && {when}")),
     on("stop", stopper(1.7, at_stall("dz / 2 - 0.62 * co - 0.95 * abs(sin(slant))")[0], "gy", at_stall("dz / 2 - 0.62 * co - 0.95 * abs(sin(slant))")[1], "-slant"))],
    dict(co="cos(slant)", ta="tan(slant)", dz="d * co", hz="kind == 1 ? 1.2 : 0", sd="side == 0 ? -1 : 1", uc="-sd * hz / 2", ua="sd * w / 2", gy=GY, nh="max(4, round((dz - 1.1) / 0.5) + 1)"), fixed="y", over=0.07, loose=True, clear=dict(front=2), anchors=[anchor("park", "stand", ["uc / co", 0, 0], "-slant"), anchor("charge", "power", [at_stall("dz / 2 - 0.2")[0], 0, at_stall("dz / 2 - 0.2")[1]], when="kind == 2")], facts=[fact("wide", "Largura no corredor", "Width along the aisle", "(w + hz) / co", "m")])

# ------------------------------------------------------------------ rows of stalls: row 0 stands at the back, then aisle, row, row, aisle...
row_z = "(-d / 2 + ins + r * sl + floor((r + 1) / 2) * ai)"
stall_x = "(-xw / 2 + (r == 0 ? s * sw0 + 1.2 * min(nhz, floor((s + 1) / 2)) : s * sw))"
in_rows = dict(j="i < ns0 ? i : i - ns0", r="i < ns0 ? 0 : 1 + floor(j / ns)", s="i < ns0 ? i : j % ns", wide="r == 0 ? sw0 : sw", xs=stall_x + " + wide / 2", zs=row_z + " + sl / 2", face="r % 2 == 0 ? 1 : -1", isle="trees && w >= 12 && s % 6 == 5 && (r > 0 || s >= acc) ? 1 : 0")
ALL_STALLS = "ns0 + (nr - 1) * ns"
parking = recipe("parking_area", "Car park", "ABNT NBR 9050: accessible space with an additional 1.20 m strip, 2% of the spaces for people with disabilities (Law 13.146/2015); market sizes: space of 2.30 to 2.50 x 5.00 m, aisle of 5.00 to 6.00 m for two-way traffic", ["w", 0.12, "d"],
    [W(6, 2.6, 40), D(5, 4.6, 36), length("pitch", "Largura da vaga", "Stall width", 2.3, 2.2, 3, step=0.05), length("aisle", "Largura do corredor", "Aisle width", 5.5, 3.5, 7, step=0.1, when="d > 8"), count("access", "Vagas acessíveis", "Accessible stalls", 1, 0, 6), switch("stops", "Batentes de roda", "Wheel stops", True), switch("kerb", "Meio-fio", "Kerb", True), switch("trees", "Canteiros com árvores", "Tree islands", True, when="w >= 12"), GROUND_, LINE],
    lean([box("w - 2 * ins", 0.01, "d - ins * (nr % 2 == 0 ? 2 : 1)", [0, 0, "nr % 2 == 0 ? 0 : ins / 2"], SURFACES, ALL, count="ground > 0 ? 1 : 0", pick="ground - 1", joined=True),
     on("kerb", [box("w - 0.24", 0.12, 0.12, [0, 0, "(i == 0 ? -1 : 1) * (d / 2 - 0.06)"], "kerb", ALL, count="nr % 2 == 0 ? 2 : 1", round=0.015, joined=True), box(0.12, 0.12, "sl + 0.12", [f"{sx} * (w / 2 - 0.06)", 0, row_z + " + sl / 2 + (r % 2 == 0 ? -0.06 : 0.06)"], "kerb", ALL, let=dict(r="floor(i / 2)"), count="nr * 2", when="r == 0 || r == nr - 1", round=0.015, joined=True)]),
     box(0.1, 0.002, "sl", ["xs - wide / 2 + (s == 0 ? 0.05 : 0)", "gy", "zs"], PAINT, ALL, let=in_rows, count=ALL_STALLS, pick="line", hide="bottom"), box(0.1, 0.002, "sl", ["xs + wide / 2 - (s == (r == 0 ? ns0 : ns) - 1 && !(r == 0 && s % 2 == 0 && s < 2 * nhz) ? 0.05 : 0)", "gy", "zs"], PAINT, ALL, let=in_rows, count=ALL_STALLS, when="s == (r == 0 ? ns0 : ns) - 1 || r == 0 && s % 2 == 0 && s < 2 * nhz", pick="line", hide="bottom"),
     upright([["xk", "yk"], ["xk + 1.1", "yk + 0.8"], ["xk + 1.1", "yk + 0.95"], ["xk", "yk + 0.15"]], 0.002, [0, "gy", 0], PAINT, ALL, let=dict(k="floor(i / 9)", xk="-xw / 2 + (2 * k + 1) * sw0 + 1.2 * k + 0.05", yk="d / 2 - ins - sl + 0.05 + (sl - 1.1) * (i % 9) / 8"), count="nhz * 9", pick="line"),
     [{**p, "count": "acc", "let": [dict(id="xs", **{"is": "-xw / 2 + (i + 0.5) * sw0 + 1.2 * min(nhz, floor((i + 1) / 2))"})]} for p in chair(1.2, "xs", "gy", "(-d / 2 + ins + sl - 1.2)")],
     [{**p, "let": lets(**in_rows)} for p in on("stops && !isle", stopper(1.6, "xs", "gy", "(zs - face * (sl / 2 - 0.62))", count_=ALL_STALLS, lv=MID, r=f"{ALL_STALLS} > 40 ? 0.006 : 0.012"))],
     upright([["dx * -0.9", -0.07], ["dx * 0.3", -0.07], ["dx * 0.3", -0.24], ["dx * 0.95", 0], ["dx * 0.3", 0.24], ["dx * 0.3", 0.07], ["dx * -0.9", 0.07]], 0.002, ["-w / 2 + w * (floor(i / 2) % nar + 0.5) / nar", "gy", "-d / 2 + ins + sl + ai / 2 + floor(i / (2 * nar)) * (2 * sl + ai) + ai / 4"], PAINT, MID, let=dict(dx="1"), count="na * nar * 2", when="i % 2 == 0", pick="line"),
     upright([["0.9", 0.07], ["-0.3", 0.07], ["-0.3", 0.24], ["-0.95", 0], ["-0.3", -0.24], ["-0.3", -0.07], ["0.9", -0.07]], 0.002, ["-w / 2 + w * (i % nar + 0.5) / nar", "gy", "-d / 2 + ins + sl + ai / 2 + floor(i / nar) * (2 * sl + ai) - ai / 4"], PAINT, MID, count="na * nar", pick="line"),
      # far away an arrow is a shaft and a head without thickness
      *[sheet(0.002, [[f"way * {x}", 0, f"way * {z}"] for x, z in ((x0, z0), (x1, z1), (x1, -z1), (x0, -z0))], ["-w / 2 + w * (floor(i / 2) % nar + 0.5) / nar", "gy + 0.002", "-d / 2 + ins + sl + ai / 2 + floor(i / (2 * nar)) * (2 * sl + ai) + way * ai / 4"], PAINT, FAR, let=dict(way="i % 2 == 0 ? 1 : -1"), count="na * nar * 2", pick="line") for x0, z0, x1, z1 in ((-0.9, -0.07, 0.3, -0.07), (0.3, -0.24, 0.95, -0.004))],
     [{**p, "let": lets(**in_rows), "count": ALL_STALLS, "when": "isle"} for p in [box("wide - 0.24", 0.12, "sl - 0.3", ["xs", "gy", "zs - face * 0.1"], "kerb", MID, round=0.015, joined=True), box("wide - 0.5", 0.02, "sl - 0.56", ["xs", "gy + 0.115", "zs - face * 0.1"], "grass", MID, joined=True, hide="bottom"), cyl(0.09, 2.1, ["xs", "gy + 0.12", "zs"], "bark", NEAR, top=0.06),
          box("wide - 0.3", 0.13, "sl - 0.36", ["xs", "gy", "zs - face * 0.1"], "kerb", FAR, faces=dict(top="grass"), hide="bottom"), box(0.14, 2.1, 0.14, ["xs", "gy + 0.12", "zs"], "bark", FROM_MID, hide="top bottom"), box(2.1, 2, 2, ["xs", 1.85, "zs"], "leaf_hedge", FAR, taper=0.62, turn=[180, "360 * rand(i)", 0]),
         puff(1.9, 1.5, 1.8, ["xs", 1.9, "zs"], "leaf_hedge", MID, round=0.7, crown=0.1, turn=[0, "360 * rand(i)", 0]), puff(1.4, 1.1, 1.4, ["xs + 0.4 * sin(360 * rand(i + 40))", 2.75, "zs + 0.4 * cos(360 * rand(i + 40))"], "leaf_hedge", MID, round=0.5, crown=0.1), puff(1.2, 0.9, 1.2, ["xs - 0.5 * sin(360 * rand(i + 40))", 1.75, "zs - 0.5 * cos(360 * rand(i + 40))"], "leaf_hedge", NEAR, round=0.42, crown=0.1)]]]),
    dict(ins="kerb ? 0.12 : 0", xw="w - 2 * ins", module="10 + aisle", nm="floor((d + 0.01) / module)", single="d - nm * module >= 5 + 0.75 * aisle ? 1 : 0", nr="max(1, 2 * nm + single)", na="nm + single", ends="ins * (nr % 2 == 0 ? 2 : 1)", sl="na > 0 ? 5 : min(d - ends, 5.2)", ai="na > 0 ? (d - ends - nr * sl) / max(na, 1) : 0", acc="max(0, min(access, floor((xw - 1.2 * ceil(access / 2) + 0.05) / pitch)))", nhz="ceil(acc / 2)", ns0="max(1, floor((xw - 1.2 * nhz + 0.05) / pitch))", sw0="(xw - 1.2 * nhz) / ns0", ns="max(1, floor((xw + 0.05) / pitch))", sw="xw / ns", gy=GY, nar="max(1, floor(w / 9))"),
    fixed="y", over="trees && w >= 12 ? 4 : 0.07", loose=True, clear=dict(front=2), facts=[fact("stalls", "Vagas", "Stalls", "ns0 + (nr - 1) * ns - (trees && w >= 12 ? (nr - 1) * floor(ns / 6) + max(0, floor(ns0 / 6) - (acc > 5 ? 1 : 0)) : 0)"), fact("rows", "Fileiras", "Rows", "nr")])

# ------------------------------------------------------------------ canopies: over cars or over bicycles, on the same frame
FORM = lambda d: choice("form", "Cobertura", "Roof", d, ("flat", "Plana", "Flat"), ("slope", "Uma água", "Single pitch"), ("curve", "Curva", "Curved"))
roof_y = "(yb + sl * ({z} + d / 2) + (bo > 0 ? sqrt(max(0, ra * ra - ({z}) * ({z}))) - ra + bo : 0))"  # the underside of the sheet at z
CANOPY = dict(bo="form == 2 ? clamp(d * 0.05, 0.1, 0.4) : 0", ra="(d * d / 4 + bo * bo) / (2 * max(bo, 0.01))", sl="form == 1 ? 0.07 : 0", yb="h - 0.04 - bo - sl * d", nb="max(1, round((w - 0.3) / bay))", fx="(w - 0.3) / nb", np="max(3, round(d / 0.95) + 1)", zl="-d / 2 + 0.12 + (d - 0.24) * ceil(np / 2) / (np - 1)")


def strip(z0, z1, low, thick, long, x, m, lv=ALL, **kw):
    """A band that follows the roof from z0 to z1, `low` under the sheet, drawn along x."""
    y = lambda z, more: f"{roof_y.format(z=z)} + ({more})"
    n = 3 if lv[1] < 2 or lv == ALL else 1  # a long arc in three, so that its edge is round
    at = [f"({z0}) + (({z1}) - ({z0})) * {q / n:.4f}" for q in range(n + 1)]
    chord = f"(({z1}) - ({z0})) / {n}"
    b = f"(bo > 0 ? {chord} * {chord} / (8 * ra) : 0)"
    under = [[f"{z}", y(f"({z})", f"-({low})"), 0, f"-{b}" if k < n else 0] for k, z in enumerate(at)]
    over = [[f"{z}", y(f"({z})", f"{thick} - ({low})"), 0, b if k else 0] for k, z in reversed(list(enumerate(at)))]
    return profile(under + over, long, [x, 0, 0], m, lv, **kw)


def canopy(front_post):
    """Frames every bay, purlins and a sheet. The posts stand at the back; `front_post` says when there are front ones too."""
    x, pz = "-w / 2 + 0.15 + fx * i", "(-d / 2 + 0.25)"
    return [strip("-d / 2 + 0.03", "d / 2 - 0.03", "0.05 + bh", "bh", 0.08, x, "metal", count="nb + 1"), box(0.1, f"{roof_y.format(z=pz)} - 0.06", "pt", [x, 0, pz], "metal", ALL, count="nb + 1", round=0.003, grain="y"), box(0.1, f"{roof_y.format(z='(d / 2 - 0.45)')} - 0.06", 0.1, [x, 0, "d / 2 - 0.45"], "metal", ALL, count=f"{front_post} ? nb + 1 : 0", round=0.003, grain="y"),
            box(0.22, 0.014, "pt + 0.12", [x, 0, pz], "metal", MID, count="nb + 1", round=0.002), box(0.22, 0.014, 0.22, [x, 0, "d / 2 - 0.45"], "metal", MID, count=f"{front_post} ? nb + 1 : 0", round=0.002), cyl(0.011, 0.016, [f"-w / 2 + 0.15 + fx * floor(i / 4) + {sx} * 0.08", 0.014, f"{pz} + (i % 4 < 2 ? -1 : 1) * (pt / 2 + 0.035)"], "steel", NEAR, count="(nb + 1) * 4"),
            bar(0.03, [[0, f"{roof_y.format(z=pz)} - bh - 0.75", f"{pz} + pt / 2 - 0.02"], [0, f"{roof_y.format(z='(-d / 2 + 0.25 + min(1.1, d * 0.4))')} - bh - 0.02", "-d / 2 + 0.25 + min(1.1, d * 0.4)"]], [x, 0, 0], "metal", MID, count=f"{front_post} ? 0 : nb + 1"),
            box("w - 0.1", 0.049, 0.06, [0, f"{roof_y.format(z='zz')} - 0.0495", "zz"], "metal", MID, let=dict(zz="-d / 2 + 0.12 + (d - 0.24) * i / (np - 1)"), count="np", turn=["bo > 0 ? atan2(zz, sqrt(max(0.01, ra * ra - zz * zz))) : -atan2(sl, 1)", 0, 0], hide="left right", grain="x"),
            strip("-d / 2", "d / 2", "0", 0.035, "w", 0, "roof", grain="z"), strip("-d / 2 - 0.006", "d / 2 + 0.006", "0.03", 0.075, 0.03, f"{sg} * (w / 2 + 0.014)", "metal", count=2), box("w + 0.058", 0.075, 0.025, [0, f"{roof_y.format(z='(d / 2)')} - 0.03", "d / 2 + 0.014"], "metal", ALL, hide="left right", grain="x"),
            tube(0.055, [["-w / 2 - 0.02", 0, 0], ["w / 2 + 0.02", 0, 0]], [0, "yb - 0.01", "-d / 2 - 0.05"], "metal", ALL), tube(0.03, [[0, "yb - 0.05", "-d / 2 - 0.05"], [0, "yb - 0.24", "-d / 2 - 0.05"], [0, "yb - 0.36", "-d / 2 + 0.25 - pt / 2 - 0.035"], [0, 0.12, "-d / 2 + 0.25 - pt / 2 - 0.035"]], ["w / 2 - 0.15", 0, 0], "metal", MID, bend=0.06),
            box("fx - 0.6", 0.018, 0.05, ["-w / 2 + 0.15 + fx * (i + 0.5)", f"{roof_y.format(z='zl')} - 0.067", "zl"], "lamp_strip", MID, count="lit ? nb : 0")]


ROOF = lambda d: stuff("roof", "Telhado", "Roof sheet", d, "sheet glass metal wood")
canopy_lights = [dict(at=["-w / 2 + 0.15 + fx * (i + 0.5)", "yb - 0.12", "zl"], lumens=900, kelvin=4000, count="lit ? min(nb, 4) : 0")]
carport = recipe("carport", "Carport", M + "carport of 2.50 to 3.00 m per car, 5.00 m long, 2.20 to 2.60 m of clear height, post of 10 cm, roofing sheet with a 5 to 12% fall or polycarbonate, gutter at the back", ["w", "h", "d"],
    [W(3, 2.5, 18), H(2.6, 2.45, 4), D(5.2, 4.2, 7), length("bay", "Distância entre pórticos", "Frame spacing", 2.7, 2.4, 5.6, step=0.1), FORM("curve"), choice("legs", "Pilares", "Posts", "back", ("back", "Só atrás", "Back only"), ("both", "Atrás e na frente", "Back and front")), switch("lit", "Luzes", "Lights", True), ROOF("glass_smoke"), METAL("graphite", "Estrutura", "Frame")],
    [canopy("legs == 1")], dict(**CANOPY, bh="legs == 1 ? 0.12 : 0.16", pt="legs == 1 ? 0.1 : 0.18"), over=0.12, clear=dict(front=2), lights=canopy_lights, anchors=[anchor("park", "stand", [0, 0, 0.2], 0)], facts=[fact("cars", "Carros", "Cars", "floor((w + 0.1) / 2.5)"), fact("clear", "Altura livre", "Headroom", "yb - 0.05 - bh", "m")])

hoop_x = "(-(nh - 1) * hs / 2 + hs * i)"
bike_shelter = recipe("bike_shelter", "Bicycle shelter", M + "covered bicycle parking 2.00 to 2.20 m deep and 2.20 to 2.50 m high, U-shaped rack of 75 x 75 cm every 80 cm to 1.00 m, two bicycles per rack", ["w", "h", "d"],
    [W(4.2, 2, 16), H(2.4, 2.2, 3.2), D(2.2, 1.9, 3), FORM("curve"), length("hoop", "Distância entre paraciclos", "Hoop spacing", 0.9, 0.7, 1.2, step=0.05), switch("glazed", "Fechamento de vidro", "Glazed sides", True), switch("lit", "Luzes", "Lights", True), ROOF("sheet_white"), METAL("graphite", "Estrutura", "Frame"), METAL("inox", "Paraciclos", "Hoops", "hoops")],
    [canopy("0"), box("fx - 0.14", "gh", 0.01, ["-w / 2 + 0.15 + fx * (i + 0.5)", 0.2, "-d / 2 + 0.25"], "glass", ALL, count="glazed ? nb : 0", round=0.001), box("fx - 0.14", 0.05, 0.002, ["-w / 2 + 0.15 + fx * (i % nb + 0.5)", "i < nb ? 0.9 : 1.5", "-d / 2 + 0.2562"], "glass_frosted", MID, count="glazed ? nb * 2 : 0"), box("fx - 0.1", 0.03, 0.03, ["-w / 2 + 0.15 + fx * (i % nb + 0.5)", "i < nb ? 0.17 : 0.2 + gh", "-d / 2 + 0.25"], "metal", MID, count="glazed ? nb * 2 : 0", round=0.002, hide="left right"),
     on("glazed", [box(0.01, "gh", "d - 0.85", [f"{sg} * (w / 2 - 0.15)", 0.2, 0.0], "glass", ALL, count=2, round=0.001), box(0.03, 0.03, "d - 0.6", [f"{sx} * (w / 2 - 0.15)", "i < 2 ? 0.17 : 0.2 + gh", 0.03], "metal", MID, count=4, round=0.002), box(0.04, "gh + 0.23", 0.04, [f"{sg} * (w / 2 - 0.15)", 0, "d / 2 - 0.33"], "metal", MID, count=2, round=0.002, grain="y"), box(0.1, 0.01, 0.1, [f"{sg} * (w / 2 - 0.15)", 0, "d / 2 - 0.33"], "metal", NEAR, count=2, round=0.002), box(0.002, 0.05, "d - 0.85", [f"{sx} * (w / 2 - 0.1438)", "i < 2 ? 0.9 : 1.5", 0], "glass_frosted", MID, count=4)]),
     tube(0.024, [[0, 0, -0.375], [0, 0.78, -0.375], [0, 0.78, 0.375], [0, 0, 0.375]], [hoop_x, 0, 0.2], "hoops", ALL, count="nh", bend=0.18), cyl(0.05, 0.008, [hoop_x.replace("hs * i", "hs * floor(i / 2)"), 0, f"0.2 + {sx} * 0.375"], "hoops", NEAR, count="nh * 2", round=0.002)],
    dict(bay="2", **CANOPY, bh="0.1", pt="0.12", gh="1.55", nh="max(1, floor((w - 1.2) / hoop) + 1)", hs="nh > 1 ? (w - 1.2) / max(nh - 1, 1) : 0"), over=0.12, clear=dict(front=1.8), lights=canopy_lights, anchors=[anchor("bike", "stand", ["-(nh - 1) * hs / 2 + hs * floor(i / 2) + (i % 2 == 0 ? -0.2 : 0.2)", 0, 0.7], 180, count="nh * 2")], facts=[fact("bikes", "Bicicletas", "Bicycles", "nh * 2")])

# ------------------------------------------------------------------ stops and bumps
wheel_stop = recipe("wheel_stop", "Wheel stop", M + "rubber or concrete wheel stop of 55 cm to 1.80 m by 15 cm wide and 9 to 12 cm high, yellow reflective stripes, fixed by bolts every 50 to 80 cm", ["w", "h", "d"],
    [W(1.65, 0.5, 2.4, "Comprimento", "Length"), H(0.1, 0.08, 0.15), D(0.15, 0.12, 0.22), choice("kind", "Modelo", "Model", "rubber", ("rubber", "Borracha", "Rubber"), ("concrete", "Concreto", "Concrete"), ("steel", "Tubo de aço", "Steel tube")), switch("marks", "Faixas", "Stripes", True), stuff("mark", "Cor das faixas", "Stripe colour", "safety_yellow", "paint", "marks")],
    [profile([["-d / 2", 0], ["d / 2", 0], ["d / 2", "h * 0.3", 0.006], ["d * 0.24", "h", 0.012], ["-d * 0.24", "h", 0.012], ["-d / 2", "h * 0.3", 0.006]], "w", [0, 0, 0], ["rubber", "concrete_fair"], ALL, count="kind < 2 ? 1 : 0", pick="kind", round=0.008),
     on("marks && kind < 2", [prism(0.0012, [["-sw * 0.5", "-fl / 2 + 0.006"], ["sw * 0.1", "-fl / 2 + 0.006"], ["sw * 0.5", "fl / 2 - 0.012"], ["-sw * 0.1", "fl / 2 - 0.012"]], ["(k % 2 == 0 ? 1 : -1) * (-w / 2 + w * (k2 + 0.5) / ns)", "h * 0.65 + 0.0006", "(k % 2 == 0 ? 1 : -1) * (d * 0.37 + 0.0004)"], "mark", ALL, let=dict(k="i % 2", k2="floor(i / 2)"), count="ns * 2", turn=["-atan2(d * 0.26, h * 0.7)", "k == 0 ? 0 : 180", 0])]),
     cyl(0.014, 0.002, ["-w / 2 + 0.12 + (w - 0.24) * i / (nk - 1)", "h - 0.0005", 0], "steel", NEAR, count="kind < 2 ? nk : 0"),
     on("kind == 2", [tube("rt", [["-w / 2 + rt", 0, 0], ["-w / 2 + rt", "h - rt", 0], ["w / 2 - rt", "h - rt", 0], ["w / 2 - rt", 0, 0]], [0, 0, 0], "galvanised", ALL, bend=0.05), box("d - 0.01", 0.006, "d", [f"{sg} * (w / 2 - d / 2)", 0, 0], "galvanised", MID, count=2, round=0.001), bolts("d / 2 - 0.022", 0.006, x="-w / 2 + d / 2", r=0.006, h=0.008), bolts("d / 2 - 0.022", 0.006, x="w / 2 - d / 2", r=0.006, h=0.008),
                      box(0.05, "h - 2 * rt + 0.008", 0.05, ["-w / 2 + d / 2 + (w - d) * (i + 1) / nk", 0, 0], "galvanised", MID, count="nk - 1", hide="top bottom"), turned_x("rt + 0.0012", 0.1, "-w / 2 + 0.16 + (w - 0.32) * i / (nk * 2 - 1)", "h - rt", "0", "mark", ALL, count="marks ? nk * 2 : 0", hide="top bottom")])],
    dict(rt="0.028", ns="max(2, round(w / 0.27))", sw="0.11", fl="sqrt(d * d * 0.0676 + h * h * 0.49)", nk="max(2, round(w / 0.7) + 1)"), over=0.03)

FACETS = 6  # how many flat pieces the back of a bump is drawn with
hump = lambda z: f"(h - lowest) * (1 - pow(abs({z}) / (dd / 2), 2)) + lowest"
arch_line = [[f"dd / 2 * {1 - 2 * j / FACETS:.4f}", hump(f"dd / 2 * {1 - 2 * j / FACETS:.4f}")] for j in range(FACETS + 1)]
speed_bump = recipe("speed_bump", "Speed bump", "Brazilian Traffic Signing Manual (CONTRAN), Volume VI: type B speed hump of 1.50 m by 6 to 8 cm and type A of 3.70 m by 8 to 10 cm; market sizes: rubber module of 50 x 35 cm by 5 to 6 cm, rounded end pieces, three bolts per module", ["w", "h", "dd"],
    [W(3, 1, 9, "Comprimento", "Length"), H(0.06, 0.03, 0.1), D(0.35, 0.3, 0.6, "Largura", "Width", when="kind == 0"), length("long", "Largura", "Width", 1.5, 1.2, 3.7, "z", when="kind == 1"), choice("kind", "Modelo", "Model", "rubber", ("rubber", "Módulos de borracha", "Rubber modules"), ("asphalt", "Asfalto pintado", "Painted asphalt")), switch("eyes", "Refletivos", "Reflectors", True, when="kind == 0"), stuff("mark", "Cor das faixas", "Stripe colour", "safety_yellow", "paint")],
    [on("kind == 0", [profile([["-dd / 2", 0], ["dd / 2", 0], *arch_line], "ml - 0.004", ["-(w - dd) / 2 + ml * (i + 0.5)", 0, 0], ["mark", "rubber"], ALL, count="nm", pick="i"), lathe([["dd / 2", 0], *arch_line[:FACETS // 2 + 1]], [f"{sg} * (w - dd) / 2", 0, 0], "rubber", ALL, count=2, sweep=180, turn=[0, "i == 0 ? 90 : -90", 0]),
                      cyl(0.017, 0.004, ["-(w - dd) / 2 + ml * (floor(i / 3) + 0.5)", hump("zz") + " - 0.0022", "zz"], "steel", NEAR, let=dict(zz="(i % 3 - 1) * dd * 0.3"), count="nm * 3", turn=["atan2((h - lowest) * 8 * zz, dd * dd)", 0, 0]), box(0.075, 0.012, 0.045, ["-(w - dd) / 2 + ml * (floor(i / 4) + (i % 2 == 0 ? 0.24 : 0.76))", hump("zz") + " - 0.005", "zz"], ["rubber", "road_paint"], NEAR, let=dict(zz="(i % 4 < 2 ? -1 : 1) * dd * 0.32"), count="eyes ? nm * 4 : 0", pick="floor(i / 4)", round=0.003, turn=["atan2((h - lowest) * 8 * zz, dd * dd)", 0, 0])]),
     on("kind == 1", [profile([["-dd / 2", 0], ["dd / 2", 0], *arch_line], "w", [0, 0, 0], "asphalt", ALL, joined=True),
                      sheet(0.002, [["xs + slant * abs(z0)", "y0", "z0"], ["xs + slant * abs(z1)", "y1", "z1"], ["xs + slant * abs(z1) + 0.32", "y1", "z1"], ["xs + slant * abs(z0) + 0.32", "y0", "z0"]], [0, 0.0012, 0], "mark", ALL, let=dict(q=f"i % {FACETS}", xs=f"-w / 2 + 0.08 + pc * floor(i / {FACETS})", z0=f"dd / 2 * (1 - 2 * q / {FACETS})", z1=f"dd / 2 * (1 - 2 * (q + 1) / {FACETS})", y0=hump("z0"), y1=hump("z1")), count=f"nc * {FACETS}")])],
    dict(dd="kind == 0 ? d : long", lowest="0.008", nm="max(1, round((w - dd) / 0.5))", ml="(w - dd) / nm", slant="min(min(0.9, 0.9 / dd + 0.1), (w - 0.48) * 2 / dd)", row="w - 0.48 - slant * dd / 2", nc="max(1, floor(row / 0.72) + 1)", pc="nc > 1 ? row / max(nc - 1, 1) : 0"), facts=[fact("modules", "Módulos", "Modules", "nm", when="kind == 0")])

# ------------------------------------------------------------------ the dock: a block with its front at zf, one leveller to each bay
bay_x = "(w / 2 - (w - nt) + (w - nt) / nb * ({} + 0.5))"
dock = recipe("dock", "Loading dock", M + "platform of 1.20 to 1.30 m for articulated trucks and of 20 to 50 cm for vans, dock leveller of 1.80 x 2.00 m, rubber bumpers of 25 x 45 x 10 cm, one bay every 3.30 to 4.00 m, step of up to 18 cm (NBR 9050), bollards of 1.00 m", ["w", "h", "d"],
    [W(3.6, 3.4, 20), H(0.32, 0.2, 1.4), D(9, 4, 14), switch("leveller", "Niveladora", "Dock leveller", True), switch("steps", "Escada", "Steps", True), switch("posts", "Balizadores", "Protective posts", True), switch("marks", "Pintura de segurança", "Safety paint", True), STONE("concrete_fair", "Plataforma", "Platform"), only("leveller", METAL("steel_tread", "Chapa da niveladora", "Leveller plate", "plate"))],
    [box("w", "h", "d - run - 0.1", [0, 0, "-d / 2 + (d - run - 0.1) / 2"], "stone", ALL, joined=True, hide="bottom front"), box("w - nt", "h", "run", ["nt / 2", 0, "zf - run / 2"], "stone", ALL, joined=True, hide="bottom back", when="run > 0"), box("w", "h - 0.002", 0.004, [0, 0, "zf - run - 0.0022"], "stone", ALL, joined=True, hide="bottom back"), box("w - 0.02", 0.0015, 0.008, [0, "h", "-d / 2 + (d - run - 0.1) * (i + 1) / nj"], "shadow_gap", NEAR, count="nj - 1", hide="bottom"),
     box("w - nt - 0.004", 0.1, 0.012, ["nt / 2", "h - 0.099", "zf - 0.004"], "galvanised", ALL, round=0.002), box("w - nt - 0.004", 0.012, 0.1, ["nt / 2", "h - 0.01", "zf - 0.05"], "galvanised", ALL, hide="front"),
     on("steps", [box("nt - 0.01", "h * (ns - i - 1) / ns", 0.3, ["-w / 2 + nt / 2 - 0.005", 0, "zf - run + 0.3 * (i + 0.5)"], "stone", ALL, count="ns - 1", joined=True, hide="bottom back"), box("nt - 0.02", 0.002, 0.04, ["-w / 2 + nt / 2 - 0.005", "h * (ns - i - 1) / ns", "zf - run + 0.3 * (i + 1) - 0.025"], "safety_yellow", MID, count="marks ? ns - 1 : 0", hide="bottom"),
                  tube(0.019, [[0, 0, "0.1"], [0, 0.92, "0.1"], [0, "h + 0.92", "-run - 0.05"], [0, "h + 0.92", "-run - 0.4"], [0, "h", "-run - 0.4"]], ["-w / 2 + 0.05", 0, "zf - 0.2"], "galvanised", ALL, bend=0.08, when="h > 0.45"), cyl(0.045, 0.008, ["-w / 2 + 0.05", "i == 0 ? 0 : h", "i == 0 ? zf - 0.1 : zf - 0.6 - run"], "galvanised", NEAR, count="h > 0.45 ? 2 : 0", round=0.002)]),
     on("leveller", [box("lw", 0.012, "lp", [bay_x.format("i"), "h + 0.003", "zf - lp / 2"], "plate", ALL, count="nb", round=0.002, moves="plate"), box(0.012, "sk", "lp - 0.02", [bay_x.format("floor(i / 2)") + f" + {sx} * (lw / 2 - 0.02)", "h + 0.002 - sk", "zf - lp / 2 - 0.012"], "galvanised", MID, count="nb * 2", moves="plate"), box("lw - 0.05", "sk", 0.012, [bay_x.format("i"), "h + 0.002 - sk", "zf - 0.02"], "galvanised", MID, count="nb", moves="plate"),
                     box(0.05, 0.0015, "lp - 0.04", [bay_x.format("floor(i / 2)") + f" + {sx} * (lw / 2 - 0.035)", "h + 0.0152", "zf - lp / 2"], "safety_yellow", MID, count="marks ? nb * 2 : 0", hide="bottom", moves="plate"), turned_x(0.014, 0.12, bay_x.format("floor(i / 5)") + " - lw / 2 + 0.2 + (lw - 0.4) * (i % 5) / 4", "h + 0.004", "zf - lp - 0.012", "galvanised", NEAR, count="nb * 5"), box("lw - 0.1", "lip", 0.018, [bay_x.format("i"), "h - 0.012 - lip", "zf + 0.022"], "plate", ALL, count="nb", round=0.003, moves="lip"), turned_x(0.013, "lw - 0.1", bay_x.format("i"), "h - 0.002", "zf + 0.016", "galvanised", MID, count="nb", moves="lip")]),
     box(0.24, "bh", 0.092, [bay_x.format("floor(i / 2)") + f" + {sx} * (lw / 2 + 0.16)", "h - bh - 0.03", "zf + 0.05"], "rubber", ALL, count="nb * 2", round=0.012), cyl(0.013, 0.006, [bay_x.format("floor(i / 4)") + f" + {sx} * (lw / 2 + 0.16)", "h - 0.03 - bh * (i % 4 < 2 ? 0.25 : 0.75) - 0.003", "zf + 0.097"], "steel", NEAR, count="nb * 4", turn=[90, 0, 0]),
     on("marks", [box("w - nt - 0.12 - (leveller ? nb * lw : 0)", 0.002, 0.1, ["nt / 2", "h", "zf - 0.16"], "safety_yellow", ALL, hide="bottom", when="!leveller"), box("((w - nt) / nb - lw) / 2 - 0.03", 0.002, 0.1, [bay_x.format("floor(i / 2)") + f" + {sx} * ((w - nt) / nb + lw) / 4", "h", "zf - 0.16"], "safety_yellow", ALL, count="leveller ? nb * 2 : 0", hide="bottom"), box(0.1, 0.002, "d - 0.5 - (i == 0 ? run : 0)", [f"{sg} * (w / 2 - 0.1)", "h", "-0.16 - (i == 0 ? run / 2 : 0)"], "safety_yellow", ALL, count=2, hide="bottom")]),
     on("posts", [cyl(0.07, 0.92, [bay_x.format("floor(i / 2)") + f" + {sx} * min(lw / 2 + 0.22, (w - nt) / nb / 2 - 0.12)", "h", "zf - lp - 0.35"], "safety_yellow", ALL, count="nb * 2"), lathe([[0.07, 0], [0.06, 0.03], [0.035, 0.05], [0, 0.058]], [bay_x.format("floor(i / 2)") + f" + {sx} * min(lw / 2 + 0.22, (w - nt) / nb / 2 - 0.12)", "h + 0.92", "zf - lp - 0.35"], "safety_yellow", MID, count="nb * 2"), cyl(0.0712, 0.1, [bay_x.format("floor(i / 4)") + f" + {sx} * min(lw / 2 + 0.22, (w - nt) / nb / 2 - 0.12)", "h + (i % 4 < 2 ? 0.45 : 0.7)", "zf - lp - 0.35"], "rubber", ALL, count="nb * 4", hide="top bottom"), cyl(0.11, 0.012, [bay_x.format("floor(i / 2)") + f" + {sx} * min(lw / 2 + 0.22, (w - nt) / nb / 2 - 0.12)", "h", "zf - lp - 0.35"], "safety_yellow", NEAR, count="nb * 2", round=0.003)])],
    dict(ns="ceil(h / 0.18)", run="steps ? (ns - 1) * 0.3 : 0", nt="steps ? 0.95 : 0", zf="d / 2 - 0.1", nb="max(1, floor((w - nt) / 3.2))", lw="min(1.8, (w - nt) / nb - 0.7)", lp="min(2, d * 0.4)", sk="min(h - 0.015, 0.3)", lip="min(h - 0.05, 0.4)", bh="min(h - 0.06, 0.45)", nj="max(2, round(d / 3))"),
    over="posts || steps && h > 0.45 ? 1 : 0.03", clear=dict(front=3, back=1), moving=[dict(id="plate", name=two("Niveladora", "Leveller"), kind="hinge", axis=[1, 0, 0], each="leveller ? nb : 0", at=[bay_x.format("i"), "h + 0.004", "zf - lp"], open="-atan2(sk - 0.02, lp)", seconds=3, say=dict(pt=["Levantar", "Baixar"], en=["Raise", "Lower"])), dict(id="lip", name=two("Aba", "Lip"), kind="hinge", axis=[1, 0, 0], each="leveller ? nb : 0", at=[bay_x.format("i"), "h - 0.002", "zf + 0.016"], open=-90, seconds=1.5, on="plate")],
    anchors=[anchor("load", "stand", [bay_x.format("i"), "h", "zf - 1"], 0, count="nb"), anchor("steps", "walk", ["-w / 2 + nt / 2", 0, "d / 2 + 0.4"], 180, when="steps")], facts=[fact("bays", "Vãos de carga", "Loading bays", "nb"), fact("area", "Área", "Area", "w * d", "m2")])

grate_x = "(-w / 2 + ed + mw * ({} + 0.5))"
drain = recipe("drain", "Drain grate", M + "drain of 15 x 15 to 40 x 40 cm and channel 13 to 30 cm wide in modules of 50 cm, gap of up to 1.5 cm between bars (NBR 9050), grate of 1 to 2 cm in iron or stainless steel; the box sits below the floor", ["w", "h", "d"],
    [W(0.32, 0.15, 8), D(0.32, 0.12, 0.6, "Profundidade", "Depth"), H(0.08, 0.05, 0.4, "Altura da caixa", "Channel depth"), choice("style", "Grelha", "Grate", "bars", ("bars", "Barras", "Bars"), ("grid", "Quadriculada", "Grid"), ("slots", "Chapa com rasgos", "Slotted plate")), switch("rim", "Moldura de concreto", "Concrete surround", True), METAL("galvanised", "Grelha", "Grate"), STONE("concrete_fair", "Moldura", "Surround", when="rim")],
    [box("w - 0.02", "h - lift - 0.002", "d - 0.02", [0, "-(h - lift)", 0], "concrete_dark", MID, joined=True, hide="top"), box("w - 2 * ed", 0.0015, "d - 2 * ed", [0, 0, 0], "well", ALL, hide="bottom"),
     on("rim", [box("w", "lift - 0.002", "rw", [0, 0, f"{sg} * (d / 2 - rw / 2)"], "stone", ALL, count=2, round=0.004, joined=True, hide="bottom"), box("rw", "lift - 0.002", "d - 2 * rw", [f"{sg} * (w / 2 - rw / 2)", 0, 0], "stone", ALL, count=2, round=0.004, joined=True, hide="bottom")]),
     box("w - 2 * rw", "lift", "ed - rw", [0, 0, f"{sg} * (d / 2 - (ed + rw) / 2)"], "metal", ALL, count=2, round=0.001, hide="bottom", grain="x"), box("ed - rw", "lift", "d - 2 * ed", [f"{sg} * (w / 2 - (ed + rw) / 2)", 0, 0], "metal", ALL, count=2, round=0.001, hide="bottom", grain="z"),
     box("mw - 0.004", 0.0125, 0.01, [grate_x.format("floor(i / 2)"), 0.003, f"{sx} * (gd / 2 - 0.007)"], "metal", ALL, count="nm * 2", moves="grate", grain="x"), box(0.01, 0.0125, "gd - 0.024", [grate_x.format("floor(i / 2)") + f" + {sx} * (mw / 2 - 0.007)", 0.003, 0], "metal", ALL, count="nm * 2", moves="grate", grain="z"),
     box(0.006, 0.012, "gd - 0.024", [grate_x.format("floor(i / nr)") + " + (mw - 0.024) * ((i % nr + 1) / (nr + 1) - 0.5)", 0.003, 0], "metal", MID, count="style < 2 ? nm * nr : 0", moves="grate", hide="front back", grain="z"), box("mw - 0.024", "style == 0 ? 0.006 : 0.0112", 0.006, [grate_x.format("floor(i / nq)"), "0.0032", "(gd - 0.024) * ((i % nq + 1) / (nq + 1) - 0.5)"], "metal", NEAR, count="style < 2 ? nm * nq : 0", moves="grate", hide="left right", grain="x"),
     on("style == 2", [box("(mw - 0.024) / nr - 0.012", 0.009, "gd - 0.024", [grate_x.format("floor(i / nr)") + " + (mw - 0.024) * ((i % nr + 0.5) / nr - 0.5)", 0.006, 0], "metal", MID, count="nm * nr", moves="grate", grain="z"), box("mw - 0.024", 0.0086, "gd * 0.12", [grate_x.format("floor(i / 3)"), 0.006, "(i % 3 - 1) * (gd - 0.024) * 0.44"], "metal", MID, count="nm * 3", moves="grate", grain="z")]),
     box("mw - 0.004", 0.011, "gd - 0.004", [grate_x.format("i"), 0.003, 0], "metal", FAR, count="style == 2 ? nm : 0", moves="grate", hide="bottom left right"), box("0.006 * nr / nl", 0.012, "gd - 0.024", [grate_x.format("floor(i / nl)") + " + (mw - 0.024) * ((i % nl + 1) / (nl + 1) - 0.5)", 0.003, 0], "metal", FAR, count="style < 2 ? nm * nl : 0", moves="grate", hide="front back bottom", grain="z")],
    dict(lift="0.0175", rw="rim ? clamp(min(w, d) * 0.12, 0.02, 0.05) : 0", ed="rw + 0.012", gd="d - 2 * ed", nm="max(1, round((w - 2 * ed) / (w > 4 ? 1 : 0.5)))", mw="(w - 2 * ed) / nm", nr="max(2, min(floor((style == 1 ? 310 : 500) / nm), round((mw - 0.024) / (style == 2 ? 0.032 : 0.02)) - 1))", nq="style == 0 ? 2 : max(2, round((gd - 0.024) / 0.022) - 1)", nl="min(nr, floor(60 / nm))"),
    below="h", loose=True, moving=[dict(id="grate", name=two("Grelha", "Grate"), kind="hinge", axis=[1, 0, 0], each="nm", at=[grate_x.format("i"), 0.009, "-gd / 2"], open=-95, seconds=0.8)], anchors=[anchor("water", "water", [0, 0, 0])], facts=[fact("modules", "Módulos", "Modules", "nm")])
GROUND = [stall, parking, carport, bike_shelter, wheel_stop, speed_bump, dock, drain]
