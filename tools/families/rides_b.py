"""city.rides, what turns: the core that the fairground's rides share (seats, decks, fences, booth, signs), then the rides on a round deck.
rides_c.py uses the same core. Usage: python tools/families/rides_b.py"""
import math

from lib import *
from facade import S, wide_of
from parts import on

M = "Medidas de mercado: "
PAINT = lambda id, pt, en, d, when=None: stuff(id, pt, en, d, "paint metal", when)
STEEL = lambda d="lacquer_white": PAINT("metal", "Estrutura", "Structure", d)
SEATS = lambda d="enamel_red", pt="Assentos", en="Seats": stuff("seat", pt, en, d, "paint plastic")
FIRST = lambda d="enamel_red": PAINT("pa", "Painéis", "Panels", d)
SECOND = lambda d="enamel_yellow": PAINT("pb", "Painéis, segunda cor", "Panels, second colour", d)
LIT = switch("lit", "Luzes", "Lights", True)
FENCE = switch("fence", "Grade em volta", "Fence round it", True)
ACROSS = lambda d, lo, hi, pt="Diâmetro com a grade", en="Diameter with its fence": length("w", pt, en, d, lo, hi, "r")
HIGH = lambda d, lo, hi, **k: length("h", "Altura", "Height", d, lo, hi, "y", **k)
BULBS = ["bulb_warm", "neon_pink", "bulb_gold", "neon_blue"]
LOUD = ["enamel_red", "enamel_yellow", "enamel_blue", "enamel_green", "enamel_orange", "enamel_pink"]
sd = "(j == 0 ? -1 : 1)"
sg_ = "(i == 0 ? -1 : 1)"
co, si = (lambda a: round(math.cos(math.radians(a)), 4)), (lambda a: round(math.sin(math.radians(a)), 4))

# ------------------------------------------------------------------ letters the shops did not need
S.update({
    "H": (0.68, [[[0, 0], [0, 1]], [[0.68, 0], [0.68, 1]], [[0, 0.52], [0.68, 0.52]]]), "K": (0.64, [[[0, 0], [0, 1]], [[0.62, 1], [0, 0.42]], [[0.2, 0.6], [0.64, 0]]]), "X": (0.66, [[[0, 0], [0.66, 1]], [[0, 1], [0.66, 0]]]), "Z": (0.62, [[[0, 1], [0.62, 1], [0, 0], [0.62, 0]]]),
    "W": (0.96, [[[0, 1], [0.24, 0], [0.48, 0.7], [0.72, 0], [0.96, 1]]]), "Ç": (0.68, S["C"][1] + [[[0.36, -0.04], [0.42, -0.16], [0.28, -0.24]]]), "Í": (0.0, S["I"][1] + [[[-0.06, 1.14], [0.14, 1.3]]]), "Õ": (0.74, S["O"][1] + [[[0.14, 1.14], [0.3, 1.24], [0.46, 1.15], [0.62, 1.25]]]), "Ã": (0.72, S["A"][1] + [[[0.12, 1.14], [0.28, 1.24], [0.44, 1.15], [0.6, 1.25]]]),
})


def rod(r, path, at, m, lv=MID, sides_=4, **k):
    """A thin bar with sharp edges: a rail, a chain, a cable. It costs half of a square tube near, and with three sides less still."""
    flat_ = [[f"0 - ({r})", f"0 - ({r})"], [r, f"0 - ({r})"], [r, r], [f"0 - ({r})", r]] if sides_ == 4 else [[f"0 - ({r})", f"0 - ({r}) * 0.6"], [r, f"0 - ({r}) * 0.6"], [0, f"({r}) * 1.1"]]
    return part("tube", m, lv, at, points=flat_, path=path, **k)


def word(text, cap, at, m, r=0.07, lv=MID, **k):
    """A word in raised letters of one height, its middle at `at`, its foot at the same height."""
    out, x = [], -wide_of(text) / 2
    for c in text:
        out += [rod(f"({cap}) * {r}", [[f"({cap}) * {x + a:.4f}", f"({cap}) * {b}", 0] for a, b in line], at, m, lv, **k) for line in S[c][1]]
        x += S[c][0] + 0.3
    return out


# ------------------------------------------------------------------ places round a circle
def ring(many, a, r, y, parts, id=None, more=None, mid=("0", "0")):
    """Parts drawn once, about a point of their own, and set at `many` places of a circle: there x runs along the circle, the way it turns, and z
    outwards. The place is k, `a` its angle from the front (+z) towards +x, `r` its radius, both in k; j tells the copies of one part."""
    out = []
    for p in flat_list(parts):
        q, m, own = dict(p), p.get("count", 1), {l["id"]: l["is"] for l in p.get("let", [])}
        x, h, z = p["at"]
        tx, ty, tz = p.get("turn", [0, 0, 0])
        assert tz in (0, "0"), "a part that rolls about z cannot be set round a circle"
        far = f"({r}) + ({z})" if z not in (0, "0") else f"{r}"
        q["at"] = [f"({mid[0]}) + ({far}) * sa" + (f" + ({x}) * ca" if x not in (0, "0") else ""), f"({y}) + ({h})", f"({mid[1]}) + ({far}) * ca" + (f" - ({x}) * sa" if x not in (0, "0") else "")]
        if p["shape"] not in ("cyl", "ball") or tx not in (0, "0"):
            q["turn"] = [tx, f"a_ + ({ty})" if ty not in (0, "0") else "a_", 0]
        q["let"] = lets(**(dict(k="i") if m == 1 else dict(k=f"floor(i / ({m}))", j=f"i % ({m})")), **(more or {}), a_=a, sa="sin(a_)", ca="cos(a_)", **own)
        q["count"] = many if m == 1 else f"({many}) * ({m})"
        if id:
            q["moves"] = id
        out.append({key: q[key] for key in ("shape", "let", "size", "points", "path", *[c for c in q if c not in ("shape", "let", "size", "points", "path")]) if key in q})
    return out


rides_on = lambda id, *parts: [{**p, "moves": id} for p in flat_list(list(parts))]
at_ = lambda x, y, z, parts, yaw="0": ring(1, yaw, "0", y, parts, mid=(x, z))  # one group of parts set down at a place and turned
star = lambda r, inner=0.42, tips=5, **k: [[f"({r}) * {round((1 if q % 2 == 0 else inner) * math.cos(math.radians(90 + q * 180 / tips)), 4)}", f"({r}) * {round((1 if q % 2 == 0 else inner) * math.sin(math.radians(90 + q * 180 / tips)), 4)}"] for q in range(2 * tips)]
polygon = lambda r, sides_, first=0: [[f"({r}) * {co(first + q * 360 / sides_)}", f"({r}) * {si(first + q * 360 / sides_)}"] for q in range(sides_)]


def bulb(at, size=0.06, lv=NEAR, m="bulb_warm", **k):
    """A lamp in its holder; it looks to +z."""
    return box(size, size, size * 0.8, [at[0], f"({at[1]}) - {size / 2}", at[2]], m, lv, hide="back", when="lit", **k)


# ------------------------------------------------------------------ what every ride stands in
def fence(rf, way_out="-58", bays=18):
    """A fence on a circle of radius rf: painted panels between posts under a rail, a way in at the front and a way out at `way_out` degrees,
    with gates that open outwards. The gap at the front is 2.5 m wide, the way out 1.3 m. Needs the sums of FENCED."""
    out = []
    for first, span, many in (("gin", f"(360 + ({way_out}) - gout - gin)", bays), (f"(({way_out}) + gout)", f"(0 - gin - ({way_out}) - gout)", 3)):
        node = lambda q: f"{first} + {span} * ({q}) / {many}"
        out += [rod(0.024, [[f"({rf}) * sin({node(q)})", 1.06, f"({rf}) * cos({node(q)})"] for q in range(many + 1)], [0, 0, 0], "metal"),
                ring(many + 1, node("k"), rf, 0, [box(0.06, 1.05, 0.06, [0, 0, 0], "metal", NEAR, hide="top bottom")]),
                ring(many, node("(k + 0.5)"), f"({rf}) * cos({span} / {2 * many})", 0, [box(f"2 * ({rf}) * sin({span} / {2 * many}) - 0.12", 0.74, 0.02, [0, 0.16, 0], ["pa", "pb"], MID, pick="k", hide="left right bottom")])]
    out.append(lathe([[f"({rf}) + 0.03", 0.16], [f"({rf}) + 0.03", 1.08], [f"({rf}) - 0.03", 1.08]], [0, 0, 0], "pa", FAR, sweep=f"360 + ({way_out}) - gout - gin", turn=[0, "gin - 90", 0]))
    leaf = [box(1.14, 0.62, 0.02, [0.62, 0.24, 0], "pb", MID, hide="left right"), rod(0.018, [[0.04, 0.12, 0], [1.2, 0.12, 0], [1.2, 1.0, 0], [0.04, 1.0, 0], [0.04, 0.12, 0]], [0, 0, 0], "metal")]
    for k_, (x, z, yaw) in enumerate((("0 - 1.25", f"({rf}) * cos(gin)", "0"), ("1.25", f"({rf}) * cos(gin)", "180"), (f"({rf}) * sin(({way_out}) - gout)", f"({rf}) * cos(({way_out}) - gout)", way_out))):
        out += rides_on(f"gate{k_}", at_(x, 0, z, leaf, yaw))
    return on("fence", out)


FENCED = lambda rf: dict(gin=f"atan2(1.25, sqrt(({rf}) * ({rf}) - 1.5625))", gout=f"2 * atan2(0.325, ({rf}))")


def gates(rf, way_out="-58"):
    place = ((f"0 - 1.25", f"({rf}) * cos(gin)", -92), ("1.25", f"({rf}) * cos(gin)", 92), (f"({rf}) * sin(({way_out}) - gout)", f"({rf}) * cos(({way_out}) - gout)", -92))
    return [dict(id=f"gate{k}", name=two(*(("Entrada, folha esquerda", "Way in, left leaf"), ("Entrada, folha direita", "Way in, right leaf"), ("Saída", "Way out"))[k]), kind="hinge", axis=[0, 1, 0], at=[x, 0, z], open=turn_, seconds=1.2, when="fence") for k, (x, z, turn_) in enumerate(place)]


def booth(x, z, yaw, roof="pa", wall="pb"):
    """The operator's booth, its window towards `yaw`: a painted body, glass on three sides, a desk with buttons, a lever and a stool, a door behind."""
    return at_(x, 0, z, [
        box(1.62, 0.1, 1.42, [0, 0, 0], "concrete_fair", MID, hide="bottom", round=0.01), box(1.5, 0.92, 0.05, [0, 0.1, 0.625], wall, MID, round=0.006), box(0.05, 0.92, 1.2, ["(j == 0 ? -1 : 1) * 0.725", 0.1, 0], wall, MID, count=2, hide="front back"), box(0.07, 1.24, 0.07, ["(j % 2 == 0 ? -1 : 1) * 0.715", 1.02, "(j < 2 ? 1 : -1) * 0.615"], "metal", MID, count=4, hide="top bottom"),
        box(1.36, 0.96, 0.012, [0, 1.06, 0.62], "glass", MID, hide="left right top bottom"), box(0.012, 0.96, 1.16, ["(j == 0 ? -1 : 1) * 0.72", 1.06, 0], "glass", MID, count=2, hide="front back top bottom"), box(1.38, 0.24, 0.05, [0, 2.02, 0.625], wall, MID), box(0.05, 0.24, 1.18, ["(j == 0 ? -1 : 1) * 0.725", 2.02, 0], wall, NEAR, count=2),
        box(0.36, 2.16, 0.05, ["(j == 0 ? -1 : 1) * 0.555", 0.1, -0.62], wall, MID, count=2), box(0.74, 2.1, 0.04, [0, 0.12, -0.625], "metal", MID, round=0.004), box(0.03, 0.14, 0.04, [-0.28, 1.08, -0.66], "steel_brushed", NEAR), box(0.42, 0.5, 0.012, [0, 1.35, -0.648], "glass_smoke", NEAR),
        prism(1.76, [[-0.92, 0], [0.92, 0], [0.92, 0.1], [0, 0.34], [-0.92, 0.1]], [0, 2.26, 0], roof, MID), box(1.3, 0.05, 0.46, [0, 0.92, 0.36], "painted_white", NEAR, round=0.004), box(0.9, 0.09, 0.3, [0, 0.97, 0.36], "graphite", NEAR, taper=0.8), cyl(0.028, 0.03, ["-0.28 + 0.14 * j", 1.055, 0.4], ["signal_green", "signal_amber", "signal_red", "neon_blue"], NEAR, count=4, pick="j"), box(0.03, 0.2, 0.03, [0.3, 1.05, 0.36], "enamel_red", NEAR, turn=[-14, 0, 0]),
        cyl(0.17, 0.06, [0, 0.62, -0.12], "plastic_black", NEAR, round=0.01), cyl(0.03, 0.52, [0, 0.1, -0.12], "steel", NEAR), box(1.5, 2.2, 1.3, [0, 0, 0], wall, FAR, hide="bottom top"), box(1.8, 0.24, 1.7, [0, 2.2, 0], roof, FAR, hide="bottom"), *[bulb([f"{-0.75 + 0.375 * q}", 2.31, 0.89]) for q in range(5)]], yaw)


def arch(lines, z, cap=0.36, wide=3.6, low=2.45, tall=1.35, board="pa", edge="pb", ink="enamel_cream", crown=(), bow=0.32, gap=1.32):
    """The sign over the way in: two posts on plates, a board with a bowed head, its name in raised letters, lamps all round it."""
    half, rows, out = wide / 2, len(lines), []
    out += [box(0.14, low + tall * 0.6, 0.14, [f"{sg_} * {gap + 0.13}", 0.02, z], "metal", ALL, count=2, hide="top bottom"), box(0.44, 0.02, 0.44, [f"{sg_} * {gap + 0.13}", 0, z], "steel", NEAR, count=2, hide="bottom"), box(0.08, 0.9, 0.08, [f"{sg_} * {gap + 0.13}", 0.0, f"({z}) - 0.32"], "metal", NEAR, count=2, turn=[24, 0, 0]),
            prism(0.12, [[-half, 0, 0.1], [half, 0, 0.1], [half, tall - bow, 0, bow * 0.94], [-half, tall - bow]], [0, low, f"({z}) + 0.13"], edge, ALL), prism(0.03, [[0.1 - half, 0.1, 0.06], [half - 0.1, 0.1, 0.06], [half - 0.1, tall - bow - 0.04, 0, bow * 0.9], [0.1 - half, tall - bow - 0.04]], [0, low, f"({z}) + 0.2"], board, MID)]
    step_ = cap * 1.55
    foot = low + (tall - 0.5 * bow) / 2 - (step_ * (rows - 1) + cap) / 2 + 0.03
    for q, text in enumerate(lines):
        out += word(text, f"{min(cap, (wide - 0.5) / (wide_of(text) + 0.1)):.4f}", [0, round(foot + step_ * (rows - 1 - q), 3), f"({z}) + 0.235"], ink)
    many = round((wide - 0.1) / 0.24)
    out += [bulb([f"{0.05 - half} + {wide - 0.1} * i / {many}", low + 0.05, f"({z}) + 0.212"], 0.075, NEAR, BULBS, count=many + 1, pick="i"), bulb([f"{0.1 - half} + {wide - 0.2} * i / {many - 1}", f"{low + tall - bow - 0.03} + {bow} * (1 - pow(abs(2 * i / {many - 1} - 1), 2))", f"({z}) + 0.212"], 0.075, NEAR, BULBS, count=many, pick="i + 1"), box(wide - 0.1, 0.05, 0.03, [0, low + 0.02, f"({z}) + 0.2"], "bulb_amber", FROM_MID, when="lit", hide="back left right bottom top")]
    return out + list(crown)


def deck(rd, dk, rim="pa", floor_="galvanised", ramp_way="-58"):
    """A round loading deck of radius rd and height dk: plates on a painted rim, a step before the front of it and a ramp towards the way out."""
    return [lathe([[f"({rd}) + 0.03", 0], [f"({rd}) + 0.03", dk], [f"({rd}) - 0.12", dk]], [0, 0, 0], rim, NEAR), cyl(rd, f"({dk}) - 0.004", [0, 0, 0], floor_, ALL, hide="bottom"),
            box(2.3, f"({dk}) / 2", 0.36, [0, 0, f"({rd}) + 0.13"], floor_, MID, round=0.006, hide="bottom"), box(2.3, 0.03, 0.04, [0, f"({dk}) / 2 - 0.014", f"({rd}) + 0.3"], "safety_yellow", NEAR),
            ring(1, ramp_way, rd, 0, [prism(1.3, [[0, 0], [f"({dk}) * 9", 0], [f"({dk}) * 9", 0.008], [0, f"({dk}) - 0.004"]], [0, 0, -0.02], floor_, MID, turn=[0, -90, 0]), box(0.05, 0.03, f"({dk}) * 9", ["(j == 0 ? -1 : 1) * 0.65", f"({dk}) / 2", f"({dk}) * 4.5"], "safety_yellow", NEAR, count=2, turn=["atan2(1, 9)", 0, 0])])]


def flying_chair(up, shell="seat"):
    """A chair on four chains that hang from `up` above its seat; the rider looks the way it turns (+x). Its lap bar and the safety chain under it are apart."""
    pair = lambda x, top, lv: rod(0.008, [[top, up, -0.25], [x, 0.02, -0.25], [x, 0.02, 0.25], [top, up, 0.25]], [0, 0, 0], "steel", lv, sides_=3)
    return [pair(0.21, 0.1, MID), pair(-0.21, -0.1, NEAR), prism(0.46, [[-0.25, -0.03], [-0.2, -0.05], [0.2, -0.03], [0.24, -0.08], [0.27, -0.06], [0.22, 0.01], [-0.17, -0.01], [-0.27, 0.5], [-0.32, 0.49]], [0, 0, 0], shell, NEAR), prism(0.46, [[-0.25, -0.05], [0.25, -0.05], [-0.17, 0.02], [-0.3, 0.5]], [0, 0, 0], shell, [1, 1]), box(0.42, 0.5, 0.46, [-0.04, -0.05, 0], shell, FAR, hide="top bottom left"),
            box(0.03, 0.03, 0.54, [0.19, 0.27, 0], "safety_yellow", NEAR, hide="front back"), rod(0.007, [[0.2, 0.25, 0], [0.24, 0.02, 0]], [0, 0, 0], "steel", NEAR, sides_=3)]


# ------------------------------------------------------------------ chapéu mexicano
hoop8 = lambda r, tall, y, m="sign_gold": prism(tall, polygon(r, 8, 22.5), [0, f"{y} + {tall / 2}", 0], m, MID, turn=[-90, 0, 0])
MA, MR = (lambda k: f"({k} < no ? {k} * 360 / no : ({k} - no + 0.5) * 360 / ni)"), (lambda k: f"({k} < no ? rp : rp - 1.2)")
hat = recipe("chair_swing", "Flying chairs", M + "chapéu mexicano de 12 a 24 m com a grade, 6 a 10 m de altura, 24 a 44 cadeiras em duas fileiras, cada uma em quatro correntes com barra e corrente de segurança, uma volta em 5 a 7 s, cadeiras a 55 cm do piso", ["w", "h", "w"],
    [ACROSS(17, 12, 24), HIGH(7.6, 6, 10), count("seats", "Cadeiras na fileira de fora (0 = automático)", "Chairs in the outer ring (0 = automatic)", 0, 0, 20), SEATS("enamel_blue"), FIRST(), SECOND(), PAINT("pc", "Faixa do chapéu", "Hat band", "enamel_turquoise"), STEEL("enamel_cream"), LIT, FENCE],
    [deck("rd", "dk"), fence("rf"), booth("0 - rf * 0.76", "rf * 0.76", "135"), arch(["CHAPÉU", "MEXICANO"], "rf * cos(gin)", board="enamel_blue"),
     # the mast on its cross of beams, clad below with painted panels and mirrors
     cyl(0.32, "yc - dk", [0, "dk", 0], "metal", ALL, top=0.26), cyl(0.62, 0.12, [0, "dk", 0], "metal", NEAR, round=0.01), box("2 * rd + 0.5", 0.16, 0.26, [0, 0, 0], "graphite", NEAR, count=2, turn=[0, "45 + 90 * i", 0]),
     ring(8, "k * 45", "0.98", "dk", [box(0.8, 2.3, 0.05, [0, 0.05, 0], ["pa", "pb"], MID, pick="k", hide="top bottom"), box(0.5, 1.1, 0.02, [0, 0.95, 0.03], "mirror_clean", NEAR, hide="back left right top bottom"), prism(0.02, [[0, -0.24], [0.2, 0], [0, 0.24], [-0.2, 0]], [0, 0.55, 0.036], ["pb", "pa"], NEAR, pick="k")]), hoop8(1.08, 0.16, "dk"), hoop8(1.1, 0.2, "dk + 2.3"), lathe([[1.02, "dk + 2.48"], [0.7, "dk + 2.6"], [0.3, "dk + 2.95"]], [0, 0, 0], "pa", NEAR), cyl(1.0, 2.4, [0, "dk", 0], "pa", FAR),
     lathe([[0.32, "yc - 0.75"], [0.5, "yc - 0.65"], [0.5, "yc - 0.4"], [0.32, "yc - 0.3"]], [0, 0, 0], "steel", NEAR),
     # the hat that turns: arms under it, a brim painted in rays, the crown with its band
     rides_on("spin", ring("nb", "k * 360 / nb", 0, "yc", [rod(0.05, [[0, -0.09, 0.35], [0, -0.09, "rp + 0.1"]], [0, 0, 0], "metal", NEAR), rod(0.028, [[0, "0 - min(1.1, yc * 0.18)", 0.4], [0, -0.12, "rp * 0.62"]], [0, 0, 0], "metal", NEAR)]), lathe([[0.55, "yc - 1.2"], [0.55, "yc + 0.1"], [0.34, "yc + 0.1"], [0.34, "yc - 1.2"], [0.55, "yc - 1.2"]], [0, 0, 0], "metal", NEAR),
              *[lathe([["rp - 1.2 - 0.05", -0.05], ["rp - 1.2 + 0.05", -0.05], ["rp - 1.2 + 0.05", 0.05], ["rp - 1.2 - 0.05", 0.05]], [0, "yc", 0], "metal", NEAR), lathe([["rp - 0.05", -0.05], ["rp + 0.05", -0.05], ["rp + 0.05", 0.05], ["rp - 0.05", 0.05]], [0, "yc", 0], "metal", NEAR)],
              *[lathe([["rb * 0.86", 0.05], ["rb * 0.42", 0]], [0, "yc + 0.13", 0], ["pa", "pb"], lv, count=f"nb / {q}", pick="i", sweep=f"360 * {q} / nb", turn=[0, f"i * 360 * {q} / nb", 0]) for lv, q in ((MID, 1), (FAR, 2))],
              lathe([["rb * 0.3", -0.03], ["rb * 0.86", -0.02], ["rb", 0.3]], [0, "yc + 0.13", 0], "enamel_cream", MID), lathe([["rb + 0.03", 0.28], ["rb + 0.03", 0.34], ["rb", 0.34], ["rb * 0.93", 0.12], ["rb * 0.86", 0.05]], [0, "yc + 0.13", 0], "sign_gold", NEAR), lathe([["rb + 0.03", 0.34], ["rb * 0.86", 0.05]], [0, "yc + 0.13", 0], "sign_gold", FROM_MID),
              lathe([["rb * 0.45", 0.05], ["rb * 0.42", "hh * 0.12"], ["rb * 0.37", "hh * 0.38"]], [0, "yc + 0.13", 0], "pc", ALL), lathe([["rb * 0.37", "hh * 0.38"], ["rb * 0.3", "hh * 0.7"], ["rb * 0.21", "hh * 0.85"], ["rb * 0.1", "hh * 0.9"], [0, "hh * 0.9"]], [0, "yc + 0.13", 0], "pa", ALL),
              lathe([["rb * 0.45 + 0.05", 0.02], ["rb * 0.45 + 0.05", 0.12], ["rb * 0.45 - 0.03", 0.14]], [0, "yc + 0.13", 0], "sign_gold", NEAR), lathe([["rb * 0.385", "hh * 0.34"], ["rb * 0.392", "hh * 0.38"], ["rb * 0.36", "hh * 0.42"]], [0, "yc + 0.13", 0], "sign_gold", NEAR), lathe([["rb * 0.392 + 0.002", "hh * 0.38 - 0.03"], ["rb * 0.392 + 0.05", "hh * 0.38"], ["rb * 0.392", "hh * 0.38 + 0.03"]], [0, "yc + 0.13", 0], "neon_pink", NEAR, when="lit"), lathe([[0.1, "hh * 0.89"], [0.05, "hh * 0.93"], [0.13, "hh * 0.97"], [0, "hh * 1.02"]], [0, "yc + 0.13", 0], "sign_gold", NEAR),
              # diamonds round the band, and the board under the brim with its suns
              ring("nb", "(k + 0.5) * 360 / nb", "rb * 0.405", "yc + 0.13", [prism(0.03, [[0, "hh * -0.1"], ["rb * 0.055", 0], [0, "hh * 0.1"], ["rb * -0.055", 0]], [0, "hh * 0.23", 0.035], ["pb", "enamel_cream"], MID, turn=["0 - atan2(rb * 0.05, hh * 0.26)", 0, 0], pick="k")]),
              ring("nb", "(k + 0.5) * 360 / nb", "rb * cos(180 / nb)", "yc", [prism(0.05, [["-bw / 2", -0.2], [0, -0.36], ["bw / 2", -0.2], ["bw / 2", 0.36], ["-bw / 2", 0.36]], [0, 0, 0], ["pb", "pa"], MID, pick="k"), prism(0.02, star(0.22, 0.45, 5), [0, 0.07, 0.036], ["pa", "pb"], NEAR, pick="k"), bulb([0, -0.24, 0.04], 0.09, NEAR, BULBS, pick="k"), bulb(["bw / 2", 0.24, 0.05], 0.09, NEAR), bulb(["bw / 2", -0.1, 0.05], 0.09, NEAR, BULBS, pick="k + 2")]), lathe([["rb + 0.005", 0.4], ["rb + 0.06", 0.44], ["rb + 0.005", 0.48]], [0, "yc", 0], "bulb_amber", MID, when="lit"),
              lathe([["rb + 0.05", -0.05], ["rb + 0.05", 0.4], ["rb", 0.4], ["rb", -0.05]], [0, "yc", 0], "pb", FAR)),
     ring("no + ni", MA("k"), MR("k"), "seat_y", flying_chair("yc - seat_y"), "fly")],
    dict(rf="w / 2 - 0.4", dk="0.22", rp="(rf - 0.9) * 0.56", rd="rp + 0.85", hh="clamp(rp * 0.62, 1.5, 3.2)", yc="h - hh * 1.02 - 0.13", seat_y="dk + 0.56", rb="rp + 0.42", nb="2 * clamp(round(rb * 1.5), 5, 7)", bw="2 * rb * tan(180 / nb)", no="seats > 5 ? min(seats, floor(2 * pi * rp / 0.95)) : clamp(floor(2 * pi * rp / 1.5), 10, 18)", ni="max(5, floor((seats > 5 ? no : no * 0.98) * (rp - 1.2) / rp))", up="yc - seat_y", away="min((rf - 0.9) * 0.44 - 0.35, up * 0.62)", **FENCED("rf")),
    over=0.12, loose=True, clear=dict(front=2), moving=[dict(id="spin", name=two("Girar", "Turn"), kind="hinge", axis=[0, 1, 0], at=[0, 0, 0], open=360, seconds=6, loop=True), dict(id="fly", **{"with": "spin"}, name=two("Cadeiras voando", "Chairs flying out"), kind="hinge", each="no + ni", axis=[f"cos({MA('i')})", 0, f"0 - sin({MA('i')})"], at=[f"{MR('i')} * sin({MA('i')})", "yc", f"{MR('i')} * cos({MA('i')})"], open="0 - atan2(away, sqrt(up * up - away * away))", seconds=5, on="spin"), *gates("rf")],
    lights=[dict(moves="spin", at=["rp * 0.6 * sin(i * 120)", "yc - 0.5", "rp * 0.6 * cos(i * 120)"], count=3, lumens=3500, kelvin=2900, when="lit"), dict(moves="spin", at=["rb * 0.8 * sin(i * 180 + 40)", "yc + hh * 0.7 + 0.5", "rb * 0.8 * cos(i * 180 + 40)"], count=2, lumens=1500, kelvin=3000, when="lit"), dict(at=[0, 3.6, "rf + 2.2"], lumens=2600, kelvin=3000, when="lit")],
    anchors=[anchor("ride", "sit", [f"{MR('i')} * sin({MA('i')})", "seat_y", f"{MR('i')} * cos({MA('i')})"], f"{MA('i')} + 90", count="no + ni"), anchor("way_in", "stand", [0, "dk", "rd - 0.3"], 180), anchor("operator", "hand", ["0 - rf * 0.76", 1.1, "rf * 0.76"], 135)],
    facts=[fact("seats", "Lugares", "Seats", "no + ni"), fact("flown", "Diâmetro com as cadeiras no ar", "Diameter with the chairs in the air", "2 * (rp + away + 0.3)", "m"), fact("height", "Altura", "Height", "h", "m")])

if __name__ == "__main__":
    save(hat)
