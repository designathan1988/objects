"""What the first fairground rides shared: places round a circle, letters, deck, fence, booth and the sign over the way in. It writes no recipe:
the rides have files of their own (ride_*.py), which copy from here what they can use."""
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
