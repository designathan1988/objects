"""build.facade, carved and folded pieces for any front: running reliefs, medallions, scrolls, water spouts, stepped gables, skins of plates. Usage: python tools/families/kit_facade.py"""
import math

from lib import *
from facade import GLASS, M, METAL, STONE, X, Y, Z, on, sg

num = lambda v: f"{v:.4f}".rstrip("0").rstrip(".") or "0"
CARVED = lambda d="limestone", when=None: stuff("stone", "Pedra", "Stone", d, "stone clay wall wood", when)
LOBES = [(0, .12), (.06, .22), (.12, .40), (.17, .46), (.22, .40), (.27, .30), (.33, .42), (.39, .52), (.45, .48), (.51, .33), (.57, .40), (.63, .44), (.69, .36), (.75, .24), (.81, .26), (.88, .22), (.95, .10), (1, .02)]  # half widths of a leaf with four lobes on each side, along its length


def leaf(at, way, long, wide, m="stone", lv=NEAR, lift=0.16, hook=0.18, few=False, thick=0.13, around=8, **k):
    """A carved leaf that lies on a ground, `way` degrees from the right; its tip rises and hooks aside."""
    rows = LOBES[:1] + LOBES[3::4] + LOBES[5::4] + LOBES[-1:] if few else LOBES
    rows = sorted(set(rows))
    return skin([[f"({long}) * {num(t)}", f"({long}) * {num(hook * t ** 2)}", f"({wide}) * {num(0.10 + lift * math.sin(math.pi * min(1, t * 0.8)))}"] for t, _ in rows],
                [[f"({wide}) * {num(w)}", f"({wide}) * {num(max(0.02, thick * (1 - 0.6 * t)))}", f"({wide}) * {num(0.12)}"] for t, w in rows], at, m, lv, turn=[0, 0, way], steps=1, around=around, **k)


def coil(r, turns, start, way=1, end=0.18, seg=9, cx="0", cy="0", z="0"):
    """Points of a spiral that winds inwards from radius r (a formula) at `start` degrees."""
    n = int(seg * turns)
    out = []
    for j in range(n + 1):
        q = j / n
        f, a = (1 - (1 - end) * q ** 0.85), math.radians(start + way * 360 * turns * q)
        out.append([f"({cx}) + ({r}) * {num(f * math.cos(a))}", f"({cy}) + ({r}) * {num(f * math.sin(a))}", z])
    return out


def stem(points, r0, r1, m="stone", lv=MID, **k):
    n = len(points) - 1
    return skin(points, [[f"({r0}) * {num(1 - j / n)} + ({r1}) * {num(j / n)}"] * 2 for j in range(n + 1)], k.pop("at", [0, 0, 0]), m, lv, steps=1, around=6, **k)


# ------------------------------------------------------------------ a relief that runs along a wall
UN = dict(i_="floor(i / PER)", s_="i_ % 2 == 0 ? 1 : -1", cx="-w / 2 + u * (i_ + 0.5)")
unit = lambda per: {k: v.replace("PER", str(per)) for k, v in UN.items()}
ground = "zg"
wave = [[f"cx + u * {num(q - 0.5)}", f"cy - s_ * hr * {num(0.92 * math.sin(math.pi * q))}", "zg + st * 0.7"] for q in [j / 10 for j in range(11)]]
TURN = 26
def tendril_(j):
    """It leaves the stem where two waves meet and winds in round the flower."""
    q, a = j / TURN, math.radians(180 - 520 * j / TURN)
    r = 1 - 0.68 * q ** 0.85
    wide = f"({num(r)} * rr + {num(max(0, 1 - q * 5) ** 1.5)} * (u * 0.5 - rr))"
    return [f"cx + {wide} * {num(math.cos(a))}", f"cy + s_ * {num(r)} * rr * {num(math.sin(a))}", "zg + st * 0.8"]
tendril = [tendril_(j) for j in range(TURN + 1)]


def along_scroll():
    out = [stem(wave, "st", "st * 0.9", lv=MID, let=unit(1), count="nu", when="motif == 0"), stem(tendril, "st * 0.9", "st * 0.45", lv=MID, let=unit(1), count="nu", when="motif == 0")]
    for a, f, l, w_, turn_ in ((150, 0.98, 0.62, 0.62, 34), (100, 0.93, 0.66, 0.66, 20), (48, 0.88, 0.70, 0.68, 24), (-6, 0.80, 0.60, 0.60, 26), (-60, 0.73, 0.5, 0.5, 26), (-118, 0.64, 0.44, 0.44, 26), (60, 0.80, -0.36, 0.40, 40), (-150, 0.58, 0.34, 0.34, 26)):  # leaves that leave the tendril outwards, laid forward
        x, y = f * math.cos(math.radians(a)), f * math.sin(math.radians(a))
        out.append(leaf([f"cx + rr * {num(x)}", f"cy + s_ * rr * {num(y)}", "zg"], f"s_ * {num(a - 90 + turn_ + (180 if l < 0 else 0))}", f"rr * {abs(l)}", f"rr * {w_}", let=unit(1), count="nu", when="motif == 0"))
    for q, l, turn_ in ((0.10, 0.62, 62), (0.30, 0.46, 40), (0.70, 0.46, -36), (0.90, 0.6, -58)):  # and those that fill the corners under and over the stem
        out.append(leaf([f"cx + u * {num(q - 0.5)}", f"cy - s_ * hr * {num(0.92 * math.sin(math.pi * q))}", "zg"], f"-s_ * ({num(turn_ if q < 0.6 else turn_)})", f"rr * {l}", f"rr * {num(l * 0.95)}", let=unit(1), count="nu", when="motif == 0"))
    return out + [
        skin([[0, "rf * 0.1", 0], [0, "rf * 0.55", "rf * 0.2"], [0, "rf * 0.88", "rf * 0.16"], [0, "rf", "rf * 0.06"]], [["rf * 0.16", "rf * 0.08"], ["rf * 0.42", "rf * 0.08"], ["rf * 0.40", "rf * 0.07"], ["rf * 0.1", "rf * 0.04"]], ["cx", "cy", "zg + 0.03 * rf"], "stone", NEAR, turn=[0, 0, "(i % 6) * 60"], steps=1, around=8, count="nu * 6", let={**unit(6), "rf": "rr * 0.40"}, when="motif == 0"),
        skin([[0, "rf * 0.1", 0], [0, "rf * 0.55", "rf * 0.24"], [0, "rf", "rf * 0.2"]], [["rf * 0.16", "rf * 0.08"], ["rf * 0.42", "rf * 0.08"], ["rf * 0.12", "rf * 0.05"]], ["cx", "cy", "zg + 0.12 * rf"], "stone", NEAR, turn=[0, 0, "(i % 6) * 60 + 30"], steps=1, around=8, count="nu * 6", let={**unit(6), "rf": "rr * 0.24"}, when="motif == 0"),
        ball("rr * 0.085", ["cx", "cy", "zg + rr * 0.08"], "stone", NEAR, count="nu", let=unit(1), when="motif == 0"), cyl("rr * 0.36", "rr * 0.1", ["cx", "cy", "zg"], "stone", [1, 2], turn=[90, 0, 0], count="nu", let=unit(1), when="motif == 0")]


def palmettes():
    """Palmettes and lotus buds in turn on a line of small scrolls."""
    out = []
    for k, a in enumerate((-78, -54, -28, 0, 28, 54, 78)):
        l = (0.52, 0.72, 0.86, 0.96, 0.86, 0.72, 0.52)[k]
        out.append(skin([[0, "hr * 0.1", 0], [0, f"hr * {num(l * 0.9)}", "hr * 0.07"], [f"hr * {num(0.10 * (1 if a > 0 else -1 if a < 0 else 0))}", f"hr * {num(l * 1.45)}", "hr * 0.10"], [f"hr * {num(0.24 * (1 if a > 0 else -1 if a < 0 else 0))}", f"hr * {num(l * 1.62)}", "hr * 0.05"]],
                        [["hr * 0.035", "hr * 0.06"], ["hr * 0.075", "hr * 0.07"], ["hr * 0.11", "hr * 0.07"], ["hr * 0.03", "hr * 0.04"]], ["cx", "cy - hr * 0.72", "zg"], "stone", MID if k % 2 else NEAR, turn=[0, 0, num(-a)], steps=2, around=8, count="nu", let=unit(1), when="motif == 1 && i % 2 == 0"))
    for a, l, w_ in ((-24, 1.35, 0.17), (24, 1.35, 0.17), (0, 1.55, 0.13)):
        out.append(skin([[0, 0, 0], [0, f"hr * {num(l * 0.45)}", "hr * 0.08"], [0, f"hr * {num(l * 0.8)}", "hr * 0.10"], [0, f"hr * {num(l)}", "hr * 0.04"]], [["hr * 0.05", "hr * 0.06"], [f"hr * {w_}", "hr * 0.08"], [f"hr * {num(w_ * 0.8)}", "hr * 0.07"], ["hr * 0.01", "hr * 0.03"]], ["cx", "cy - hr * 0.72", "zg"], "stone", MID, turn=[0, 0, a], steps=2, around=8, count="nu", let=unit(1), when="motif == 1 && i % 2 == 1"))
    for way in (1, -1):
        out.append(stem([[f"cx + {way} * u * ({num(0.5 - 0.02)} - 0.0) - {way} * rs + rs * {num(f * math.cos(b)) } * {way}", f"cy - hr * 0.72 + rs * {num(f * math.sin(b))}", "zg + st * 0.4"] for f, b in [((1 - 0.7 * j / 12), math.radians(-90 + 480 * j / 12)) for j in range(13)]], "st * 0.55", "st * 0.35", lv=NEAR, let={**unit(1), "rs": "hr * 0.2"}, count="nu", when="motif == 1"))
    return out + [box("w - 0.004", "hr * 0.07", "st * 0.9", [0, "cy - hr * 0.95", "zg + st * 0.2"], "stone", MID, when="motif == 1", round=0.003)]


def garlands():
    """Swags of fruit and leaves that hang from ribbons."""
    let_ = {**unit(30), "q": "(i % 30 + 0.5) / 30", "fat": "hr * (0.10 + 0.13 * sin(180 * q))"}
    return [puff("fat * (1.1 + 0.6 * rand(i + 11))", "fat * (1.1 + 0.6 * rand(i + 12))", "fat * 1.7", ["cx + u * 0.44 * (2 * q - 1) + fat * 1.3 * (rand(i) - 0.5)", "cy + hr * 0.62 - hr * 1.15 * (1 - (2 * q - 1) * (2 * q - 1)) - fat * 0.7 + fat * 1.5 * (rand(i + 3) - 0.5)", "zg + fat * 0.35"], "stone", MID, count="nu * 30", let=let_, when="motif == 2"),
            leaf(["cx + u * 0.44 * (2 * q - 1)", "cy + hr * 0.62 - hr * 1.15 * (1 - (2 * q - 1) * (2 * q - 1))", "zg + fat * 0.6"], "(i % 2 == 0 ? 60 : -110) + 60 * (rand(i + 7) - 0.5) + 30 * (2 * q - 1)", "fat * 1.9", "fat * 1.4", let={**unit(24), "q": "(i % 24 + 0.5) / 24", "fat": "hr * (0.10 + 0.13 * sin(180 * q))"}, count="nu * 24", when="motif == 2", few=True, around=6),
            *[skin([[f"-w / 2 + u * i", "cy + hr * 0.7", "zg + hr * 0.05"], [f"-w / 2 + u * i + {s} * hr * 0.16", "cy + hr * 0.25", "zg + hr * 0.07"], [f"-w / 2 + u * i + {s} * hr * 0.05", "cy - hr * 0.2", "zg + hr * 0.05"], [f"-w / 2 + u * i + {s} * hr * 0.2", "cy - hr * 0.62", "zg + hr * 0.04"]], [["hr * 0.03", "hr * 0.03"], ["hr * 0.085", "hr * 0.022"], ["hr * 0.07", "hr * 0.022"], ["hr * 0.1", "hr * 0.015"]], [f"i == 0 ? hr * 0.2 : i == nu ? -hr * 0.2 : 0", 0, 0], "stone", MID, steps=3, around=8, count="nu + 1", when="motif == 2") for s in (-1, 1)],
            lathe([[0, 0], ["hr * 0.15", 0], ["hr * 0.15", "hr * 0.05"], ["hr * 0.09", "hr * 0.09"], ["hr * 0.06", "hr * 0.15"], [0, "hr * 0.17"]], ["-w / 2 + u * i + (i == 0 ? hr * 0.2 : i == nu ? -hr * 0.2 : 0)", "cy + hr * 0.72", "zg"], "stone", MID, turn=[90, 0, 0], count="nu + 1", when="motif == 2")]


FILLET = lambda y0, way: profile([["-d / 2", f"{y0}"], ["d / 2", f"{y0}"], ["d / 2", f"({y0}) + {way} * mo * 0.35"], ["d / 2 - mo * 0.25", f"({y0}) + {way} * mo * 0.42"], ["zg + mo * 0.18", f"({y0}) + {way} * mo * 0.72"], ["zg + mo * 0.16", f"({y0}) + {way} * mo"], ["-d / 2", f"({y0}) + {way} * mo"]][::way], "w", [0, 0, 0], "stone", ALL, round=0.002)
frieze = recipe("frieze", "Carved frieze", M + "bands of 0.30 to 1.20 m high in relief of 2 to 8 cm between mouldings; one scroll, palmette or swag to each 1 to 1.4 heights", ["w", "h", "d"],
    [X(3, 0.5, 12), Y(0.6, 0.2, 2), Z(0.12, 0.05, 0.4), choice("motif", "Motivo", "Motif", "scroll", ("scroll", "Ramos em volutas", "Leafy scrolls"), ("palmette", "Palmetas e lótus", "Palmettes and lotus"), ("swag", "Guirlandas de frutas", "Swags of fruit")), length("each", "Largura de cada motivo", "Width of each motif", 0.62, 0.2, 3, step=0.01), ratio("rim", "Altura das molduras", "Height of the mouldings", 0.12, 0, 0.25), CARVED(), stuff("back", "Fundo", "Ground", "limestone", "stone clay wall wood paint")],
    [box("w", "h - 2 * mo * 0.9", "zg + d / 2", [0, "mo * 0.9", "(zg - d / 2) / 2"], "back", ALL, hide="top bottom"), FILLET("0", 1), FILLET("h", -1), along_scroll(), palmettes(), garlands()],
    dict(mo="max(0.004, rim * h)", hh="h - 2 * mo", hr="hh / 2", cy="h / 2", zg="d / 2 - min(d * 0.62, hh * 0.13)", nu="clamp(round(w / each), 1, motif == 2 ? 11 : 16)", u="(w - 0.02 - 0.42 * min(w / nu, hr) * (motif < 2 ? 1 : 0)) / nu", rr="min(u * 0.5, hr * 0.94)", st="hr * 0.075"), mount=2.6, over="0.02 + 0.2 * min(w, h)", facts=[fact("motifs", "Motivos", "Motifs", "nu")])

# ------------------------------------------------------------------ a round relief
star = lambda r, f, n, a0=90: [[f"({r}) * {num((1 if j % 2 == 0 else f) * math.cos(math.radians(a0 + j * 180 / n)))}", f"({r}) * {num((1 if j % 2 == 0 else f) * math.sin(math.radians(a0 + j * 180 / n)))}"] for j in range(2 * n)]
OV = dict(a_="i * 360 / nl", ex="ax * rw * sin(a_)", ey="ay * rw * cos(a_)")
oval_ = lambda f: f"h / 2 * {f}"
medallion = recipe("medallion", "Medallion", M + "fields of 40 cm to 2 m across, glazed in blue and white or plain, in a wreath of leaves and fruit 12 to 25 cm wide between mouldings", ["ow + 0.05 * min(ow, h)", "h + 0.05 * min(ow, h)", "dp"],
    [X(1.2, 0.3, 3), Y(1.2, 0.3, 3), Z(0.16, 0.08, 0.4), choice("device", "Figura no campo", "Figure in the field", "star", ("star", "Estrela", "Star"), ("lily", "Lírio", "Lily"), ("sun", "Sol", "Sun"), ("none", "Campo liso", "Plain field")), switch("wreath", "Coroa de folhas e frutas", "Wreath of leaves and fruit", True), CARVED("limestone"), stuff("leaves", "Folhas", "Leaves", "glaze_leaf", "stone clay ceramic paint tile", "wreath"), stuff("fruit", "Frutas", "Fruit", "glaze_lemon_deep", "stone clay ceramic paint tile", "wreath"), stuff("field", "Campo", "Field", "glaze_night", "stone clay ceramic paint tile wall")],
    [prism("dp * 0.3", [[f"ow / 2 * {num(math.cos(math.radians(5 * j)))}", f"h / 2 * {num(math.sin(math.radians(5 * j)))}"] for j in range(72)], [0, "h / 2", "-dp * 0.35"], "stone", MID, round=0.004), prism("dp * 0.3", [[f"ow / 2 * {num(math.cos(math.radians(20 * j)))}", f"h / 2 * {num(math.sin(math.radians(20 * j)))}"] for j in range(18)], [0, "h / 2", "-dp * 0.35"], "stone", FAR),
     *[part("tube", "stone", lv, [0, "h / 2", f"-dp * {z}"], points=[["m_ * -1", "0"], ["m_", "0"], ["m_ * 0.86", "dp * 0.42"], ["0", "dp * 0.68"], ["m_ * -0.86", "dp * 0.42"]], path=[[f"(ow / 2 - ({off})) * {num(math.cos(math.radians(360 / n * j)))}", f"(h / 2 - ({off})) * {num(math.sin(math.radians(360 / n * j)))}", 0] for j in range(n + 1)], let=dict(m_=f"{mm} * min(ow, h)"), when=cond) for off, z, mm, cond in (("0.028 * min(ow, h)", 0.2, 0.026, "wreath"), ("0.15 * min(ow, h)", 0.2, 0.022, "wreath"), ("0.045 * min(ow, h)", 0.2, 0.045, "!wreath")) for n, lv in ((60, NEAR), (24, [1, 1]))],
     prism("0.02", [[f"(ow / 2 - rin) * {num(math.cos(math.radians(6 * j)))}", f"(h / 2 - rin) * {num(math.sin(math.radians(6 * j)))}"] for j in range(60)], [0, "h / 2", "-dp * 0.2 + 0.012"], "field", MID), prism("0.02", [[f"(ow / 2 - rin) * {num(math.cos(math.radians(20 * j)))}", f"(h / 2 - rin) * {num(math.sin(math.radians(20 * j)))}"] for j in range(18)], [0, "h / 2", "-dp * 0.2 + 0.012"], "field", FAR),
     leaf(["(ow / 2 - rw) * cos(a_)", "h / 2 + (h / 2 - rw) * sin(a_)", "-dp * 0.2 + (0.05 + 0.16 * rand(i)) * bz_"], "a_ + (i % 3 == 0 ? 34 : i % 3 == 1 ? 90 : 146) + 20 * (rand(i + 9) - 0.5)", "bw_ * (0.95 + 0.25 * rand(i + 2))", "bw_ * 0.66", "leaves", let=dict(a_="i * 360 / nl", bw_="0.1 * min(ow, h)", bz_="min(bw_, 0.8 * dp)"), count="wreath ? nl : 0", lift=0.3, few=True, around=6),
     ball("min(bw_ * (0.27 + 0.1 * rand(i)), 0.26 * dp)", ["(ow / 2 - rw + bw_ * 0.5 * (rand(i + 4) - 0.5)) * cos(a_)", "h / 2 + (h / 2 - rw + bw_ * 0.5 * (rand(i + 4) - 0.5)) * sin(a_)", "-dp * 0.2 + min((0.26 + 0.1 * rand(i + 6)) * bw_, 0.4 * dp)"], "fruit", NEAR, let=dict(a_="floor(i / 3) * 45 + (i % 3) * 7 + 4", bw_="0.1 * min(ow, h)"), count="wreath ? 24 : 0"),
     prism("0.7 * dp", star("f_", 0.42, 5), [0, "h / 2", "dp * 0.13"], "stone", MID, when="device == 0", let=dict(f_="0.52 * (min(ow, h) / 2 - rin)"), round=0.006), prism("0.4 * dp", star("f_", 0.62, 12, 90), [0, "h / 2", "-dp * 0.02"], "stone", MID, when="device == 2", let=dict(f_="0.7 * (min(ow, h) / 2 - rin)"), round=0.004), lathe([["f_", 0], ["f_", "0.03 * dp"], ["f_ * 0.7", "0.22 * dp"], [0, "0.3 * dp"]], [0, "h / 2", "dp * 0.18"], "stone", MID, turn=[90, 0, 0], when="device == 2", let=dict(f_="0.38 * (min(ow, h) / 2 - rin)")),
     *[skin([[0, "f_ * -0.55", 0], [f"f_ * {num(a * 0.1)}", "f_ * -0.1", "f_ * 0.05"], [f"f_ * {num(a * 0.42)}", "f_ * 0.42", "f_ * 0.09"], [f"f_ * {num(a * 0.78)}", "f_ * 0.44", "f_ * 0.06"], [f"f_ * {num(a * 0.84)}", "f_ * 0.2", "f_ * 0.02"]] if a else [[0, "f_ * -0.72", 0], [0, "f_ * -0.2", "f_ * 0.06"], [0, "f_ * 0.4", "f_ * 0.10"], [0, "f_ * 0.98", "f_ * 0.03"]], [["f_ * 0.05", "f_ * 0.07"], ["f_ * 0.07", "f_ * 0.08"], ["f_ * 0.13", "f_ * 0.09"], ["f_ * 0.10", "f_ * 0.08"], ["f_ * 0.02", "f_ * 0.04"]] if a else [["f_ * 0.05", "f_ * 0.06"], ["f_ * 0.09", "f_ * 0.09"], ["f_ * 0.2", "f_ * 0.11"], ["f_ * 0.01", "f_ * 0.03"]], [0, "h / 2", "-dp * 0.16"], "stone", MID, steps=3, around=10, when="device == 1", let=dict(f_="0.72 * (min(ow, h) / 2 - rin)")) for a in (-1, 0, 1)],
     box("f_ * 0.62", "f_ * 0.13", "f_ * 0.24", [0, "h / 2 - f_ * 0.24", "-dp * 0.12"], "stone", MID, when="device == 1", let=dict(f_="0.72 * (min(ow, h) / 2 - rin)"), round=0.006)],
    dict(ow="clamp(w, 0.5 * h, 2 * h)", dp="min(d, 0.5 * min(ow, h))", rin="(wreath ? 0.165 : 0.085) * min(ow, h)", rw="0.09 * min(ow, h)", nl="wreath ? clamp(round((ow + h) / min(ow, h) * 42), 60, 150) : 0"), mount=2.8, over="0.02 + 0.1 * min(w, h) + 0.7 * dp", facts=[fact("field", "Campo", "Field", "min(ow, h) - 2 * rin", "m")])

# ------------------------------------------------------------------ the great scroll that leads from a high nave to its low aisles
def way_in(e, z, turns=1.5, n=30):
    """The line of a moulding that comes down the back, `e` inside the edge, and winds in on the drum."""
    out = [[f"side * (-w / 2 + (xc + w / 2) * {num(k / 8)} + ({e}) * {num(0.9 * (1 - k / 8) ** 0.7)})", f"2 * rd + (h - 2 * rd) * {num((1 - k / 8) ** 2.3)} - ({e})", z] for k in range(8)]
    for k in range(n + 1):
        a, q = math.radians(90 - 360 * turns * k / n), k / n
        out.append([f"side * (xc + ({num(1 - 0.66 * q)} * (rd - ({e}))) * {num(math.cos(a))})", f"rd + ({num(1 - 0.66 * q)} * (rd - ({e}))) * {num(math.sin(a))}", z])
    return out


back_of = lambda n: [[f"side * (-w / 2 + (xc + w / 2) * {num(k / n)})", f"2 * rd + (h - 2 * rd) * {num((1 - k / n) ** 2.3)}"] for k in range(n)][::-1]
drum_of = lambda step: [[f"side * (xc + rd * {num(math.cos(math.radians(a)))})", f"rd + rd * {num(math.sin(math.radians(a)))}"] for a in range(-90, 91, step)]
outline_ = lambda step, n: [["side * -w / 2", "0"]] + drum_of(step) + back_of(n)
volute = recipe("volute_scroll", "Church scroll", M + "scrolls of 1.5 to 6 m high that lead from a high nave to low aisles, drums of about half their height across, 0.3 to 1.2 m thick, two or three mouldings that wind in to an eye", ["w", "h", "d"],
    [X(2.4, 0.8, 8), Y(2.5, 0.8, 8), Z(0.55, 0.15, 1.6, "Espessura", "Thickness"), ratio("drum", "Tamanho do tambor", "Size of the drum", 0.5, 0.3, 0.7), count("bands", "Molduras em espiral", "Mouldings of the spiral", 2, 1, 3), switch("beads", "Fiada de contas", "Row of beads", True), switch("eye", "Flor no centro", "Flower in the middle", True), choice("wall_side", "Lado da parede", "Side of the wall", "left", ("left", "Esquerda", "Left"), ("right", "Direita", "Right")), CARVED("limestone")],
    [*[prism("d - 2 * m_", outline_(st_, n_), [0, 0, 0], "stone", lv, round=0.01, when=f"side == {sd}") if sd == 1 else prism("d - 2 * m_", outline_(st_, n_)[::-1], [0, 0, 0], "stone", lv, round=0.01, when="side == -1") for st_, n_, lv in ((10, 14, NEAR), (30, 6, FROM_MID)) for sd in (1, -1)],
     *[skin(way_in(f"m_ * 1.02 + {b} * sp", "(i == 0 ? 1 : -1) * (d / 2 - m_ * 0.95)"), [[f"m_ * {num(1 - 0.5 * max(0, k - 8) / 30)}"] * 2 for k in range(39)], [0, 0, 0], "stone", NEAR if b else MID, steps=1, around=8, count=2, when=f"bands > {b}") for b in range(3)],
     ball("m_ * 0.42", ["side * (xc + rb * cos(b_))", "rd + rb * sin(b_)", "(floor(i / nb) == 0 ? 1 : -1) * (d / 2 - m_ * 0.9)"], "stone", NEAR, count="beads && bands > 1 ? 2 * nb : 0", let=dict(q="(i % nb + 0.5) / nb", b_="90 - 350 * q", rb="(rd - m_ - sp * 0.5) * (1 - 0.66 * q * 350 / 540)")),
     lathe([[0, 0], ["re", 0], ["re", "m_ * 0.5"], ["re * 0.9", "m_ * 0.9"], ["re * 0.74", "m_ * 0.55"], [0, "m_ * 0.5"]], ["side * xc", "rd", "(i == 0 ? 1 : -1) * (d / 2 - m_ * 1.05)"], "stone", MID, turn=["i == 0 ? 90 : -90", 0, 0], count=2),
     skin([[0, "re * 0.08", 0], [0, "re * 0.4", "m_ * 0.5"], [0, "re * 0.72", "m_ * 0.3"]], [["re * 0.10", "m_ * 0.2"], ["re * 0.25", "m_ * 0.25"], ["re * 0.05", "m_ * 0.12"]], ["side * xc", "rd", "(i < 8 ? 1 : -1) * (d / 2 - m_ * 0.55)"], "stone", NEAR, turn=[0, "i < 8 ? 0 : 180", "i * 45"], steps=2, around=8, count="eye ? 16 : 0"), ball("re * 0.17", ["side * xc", "rd", "(i == 0 ? 1 : -1) * (d / 2 - m_ * 0.45)"], "stone", NEAR, count=2),
     prism("d", [["side * -w / 2", "0"], ["side * (w / 2 - 0.4 * rd)", "0"], ["side * (w / 2 - 0.4 * rd)", "base"], ["side * -w / 2", "base"]], [0, 0, 0], "stone", MID, when="side == 1", round=0.006), prism("d", [["side * (w / 2 - 0.4 * rd)", "0"], ["side * -w / 2", "0"], ["side * -w / 2", "base"], ["side * (w / 2 - 0.4 * rd)", "base"]], [0, 0, 0], "stone", MID, when="side == -1", round=0.006)],
    dict(side="wall_side == 0 ? 1 : -1", rd="min(drum * h / 2, 0.42 * w)", xc="w / 2 - rd", m_="min(0.075 * rd, 0.2 * d)", sp="m_ * 2.9", re="rd * 0.26", base="0.09 * h", nb="clamp(round(rd * 4.6 / (m_ * 1.15)), 12, 40)"), mount=6, over=0.08, facts=[fact("drum", "Diâmetro do tambor", "Diameter of the drum", "2 * rd", "m")])

# ------------------------------------------------------------------ gables that end a steep roof
HS = "hs * floor(i / 2)"
half_w = lambda k: f"(w / 2 - (w / 2 - tw / 2) * ({k}) / ns)"
NECK = [(1.0, 0.0), (1.0, 0.05), (0.90, 0.07), (0.80, 0.13), (0.745, 0.22), (0.72, 0.32)]
bell = lambda n: [[f"w / 2 * {num(x)}", f"hb * {num(y)}"] for x, y in ([(1, 0), (1, 0.06)] + [(0.40 + 0.58 * (0.5 + 0.5 * math.cos(math.pi * k / n)) ** 1.25 - 0.02 * math.sin(math.pi * k / n), 0.08 + 0.74 * k / n) for k in range(n + 1)] + [(0.46, 0.84), (0.46, 0.88)] + [(0.42 * math.cos(math.radians(a)), 0.88 + 0.12 * math.sin(math.radians(a))) for a in range(20, 91, 14)])]
mirror = lambda q: q + [[f"-({x})" if x != "0" else x, y] for x, y in q[::-1] if not x.endswith("* 0")]
def band(n, sd):
    """The capstones along one side of the bell: its line, and the same moved outwards by their thickness."""
    q = [(float(x.split("* ")[1]), float(y.split("* ")[1])) for x, y in bell(n)[2:]]
    out = []
    for k, (x, y) in enumerate(q):
        a, b = q[max(0, k - 1)], q[min(len(q) - 1, k + 1)]
        dx, dy = (b[0] - a[0]) * 3, (b[1] - a[1]) * 6  # as it stands at 6 metres
        l = math.hypot(dx, dy) or 1
        out.append((x, y, dy / l if k < len(q) - 1 else 0, -dx / l if k < len(q) - 1 else 1))
    side_ = lambda f: [[f"{sd} * (w / 2 * {num(x)} + ({f}) * {num(nx)})" if x or nx else 0, f"hb * {num(y)} + ({f}) * {num(ny)}"] for x, y, nx, ny in out]
    ring_ = side_("cap * 0.9") + side_("-0.03")[::-1]
    return ring_[::sd]


lancet = lambda r, spring, n=5: [[f"{r}", "0"], [f"{r}", spring]] + [[f"{r} * {num(2 * math.cos(math.radians(60 * k / n)) - 1)}", f"{spring} + {r} * {num(2 * math.sin(math.radians(60 * k / n)))}"] for k in range(1, n + 1)]
lights = lambda grow, deep, z, m, lv, **k: prism(deep, mirror(lancet(f"(lw / 2 + {grow})", "lh")), ["(i - (nl - 1) / 2) * lp", "ly", z], m, lv, count="nl", **k)
gable = recipe("gable_stepped", "Stepped gable", M + "gables of 4 to 10 m across and as high, steps of 30 to 80 cm each with a capstone, necks and bells with scrolls at the shoulders, walls 30 to 60 cm thick", ["w + 0.12", "h", "d + 0.12"],
    [X(6, 2, 14), Y(6, 1.5, 14), Z(0.4, 0.2, 0.9, "Espessura", "Thickness"), choice("form", "Forma", "Form", "steps", ("steps", "Degraus", "Steps"), ("bell", "Sino", "Bell")), count("ns", "Degraus de cada lado", "Steps on each side", 8, 3, 16, when="form == 0"), count("nl", "Janelas em arco", "Pointed windows", 3, 0, 5), switch("round_light", "Olho redondo no alto", "Round light at the top", True), STONE("brick_red", "Alvenaria", "Masonry", "body"), STONE("sandstone_light", "Capas e molduras", "Caps and frames", "trim"), GLASS("glass_smoke")],
    [on("form == 0", [box(f"2 * {half_w('i')}", "hs + 0.001", "d", [0, "hs * i", 0], "body", ALL, count="ns + 1", hide="bottom top", grain="x"),
        box(f"i == 2 * ns ? tw + 0.1 : {half_w('floor(i / 2)')} - {half_w('floor(i / 2) + 1')} + 0.06", "cap", "d + 0.12", [f"i == 2 * ns ? 0 : (i % 2 == 0 ? -1 : 1) * ({half_w('floor(i / 2)')} + {half_w('floor(i / 2) + 1')}) / 2 + (i % 2 == 0 ? -0.03 : 0.03)", "hs * (floor(i / 2) + 1) - (i == 2 * ns ? cap - 0.001 : 0)", 0], "trim", ALL, count="2 * ns + 1", round=0.012)]),
     on("form == 1", [prism("d", mirror(bell(12)), [0, 0, 0], "body", NEAR), prism("d", mirror(bell(4)), [0, 0, 0], "body", FROM_MID),
        *[prism("d + 0.12", band(n, sd), [0, 0, 0], "trim", lv, round=0.012) for sd in (1, -1) for n, lv in ((12, NEAR), (4, [1, 1]))],
        *[skin([[f"{sd} * (w / 2 * 0.93 - rs + rs * {num((1 - 0.68 * k / 20) * math.cos(math.radians(50 - 440 * k / 20)))})", f"hb * 0.06 + rs * 1.02 + rs * {num((1 - 0.68 * k / 20) * math.sin(math.radians(50 - 440 * k / 20)))}", 0] for k in range(21)], [[f"cap * {num(1.0 - 0.45 * k / 20)}", f"d * 0.5 + 0.08"] for k in range(21)], [0, 0, 0], "trim", MID, steps=1, around=8, square=0.7) for sd in (1, -1)],
        box("w * 0.46 * 1.04", "cap * 1.3", "d + 0.14", [0, "hb * 0.835", 0], "trim", ALL, round=0.012), lathe([[0, 0], ["0.07 * k_", 0], ["0.05 * k_", "0.06 * k_"], ["0.12 * k_", "0.18 * k_"], ["0.05 * k_", "0.30 * k_"], [0, "0.38 * k_"]], [0, "h - 0.38 * k_", 0], "trim", MID, let=dict(k_="clamp(h / 6, 0.4, 1.4)"))]),
     lights(0.09, 0.09, "zf + 0.02", "trim", MID, round=0.01, holes=[mirror(lancet("(lw / 2)", "lh"))]), lights(0.02, 0.03, "zf + 0.015", "glass", ALL), prism(0.05, mirror(lancet("(lw / 2)", "lh")), ["(i - (nl - 1) / 2) * lp", "ly", "-zf - 0.01"], "glass", MID, count="nl"),
     box(0.035, "lh + lw * 0.6", 0.03, ["(i - (nl - 1) / 2) * lp", "ly", "zf + 0.062"], "trim", NEAR, count="nl"), box("lw", 0.03, 0.03, ["(floor(i / 2) - (nl - 1) / 2) * lp", "ly + lh * (i % 2 == 0 ? 0.36 : 0.72)", "zf + 0.062"], "trim", NEAR, count="2 * nl"), box("lw + 0.3", 0.07, 0.16, ["(i - (nl - 1) / 2) * lp", "ly - 0.08", "zf + 0.05"], "trim", MID, count="nl", round=0.01),
     *[lathe([["ro", -0.03], ["ro * 1.38", -0.03], ["ro * 1.34", 0.05], ["ro * 1.14", 0.075], ["ro", 0.03], ["ro", -0.03]], [0, "yo", "zf"], "trim", MID, turn=[90, 0, 0], when="round_light"), cyl("ro", 0.02, [0, "yo", "zf"], "glass", ALL, turn=[90, 0, 0], when="round_light"), box("2 * ro", 0.03, 0.03, [0, "yo - 0.015", "zf + 0.03"], "trim", NEAR, count=2, turn=[0, 0, "i * 90"], when="round_light")]],
    dict(tw="max(0.35, w * 0.12)", hs="(form == 0 ? h : 1) / (ns + 1)", cap="clamp(h * 0.018, 0.05, 0.14)", hb="h - 0.30 * clamp(h / 6, 0.4, 1.4)", rs="hb * 0.095", zf="d / 2", lw="clamp(w * 0.085, 0.3, 0.9)", lp="lw * 1.75", lh="h * 0.2", ly="h * 0.12", ro="clamp(w * 0.055, 0.14, 0.5)", yo="h * (form == 0 ? 0.62 : 0.60)"), mount=6, over=0.3, facts=[fact("area", "Área de parede", "Wall area", "w * h * (form == 0 ? 0.56 : 0.66)", "m2")])

# ------------------------------------------------------------------ a beast that spits the rain far from the wall
body_ = lambda pts: ([[p[0], p[1], p[2]] for p in pts], [list(p[3:]) for p in pts])
g = lambda v: f"s * {num(v)}"
spout_path, spout_rings = body_([(0, g(0.00), g(-0.10), g(0.30), g(0.30), g(0.26)), (0, g(0.02), g(0.30), g(0.29), g(0.31), g(0.27)), (0, g(0.05), "lg * 0.30", g(0.235), g(0.25), g(0.25)), (0, g(0.10), "lg * 0.48", g(0.185), g(0.19), g(0.21)), (0, g(0.14), "lg * 0.62", g(0.17), g(0.18), g(0.19)), (0, g(0.17), "lg * 0.74", g(0.20), g(0.20), g(0.19))])
HEAD = [(0, 0.20, -0.42, 0.20, 0.20, 0.17), (0, 0.25, -0.18, 0.265, 0.27, 0.17), (0, 0.27, 0.02, 0.275, 0.25, 0.14), (0, 0.25, 0.20, 0.215, 0.16, 0.12), (0, 0.215, 0.38, 0.165, 0.105, 0.10), (0, 0.20, 0.55, 0.16, 0.10, 0.09), (0, 0.205, 0.67, 0.15, 0.125, 0.085), (0, 0.19, 0.75, 0.075, 0.06, 0.05)]
JAW = [(0, 0.08, -0.12, 0.17, 0.10, 0.13), (0, 0.02, 0.08, 0.17, 0.05, 0.11), (0, -0.045, 0.28, 0.135, 0.035, 0.085), (0, -0.09, 0.46, 0.115, 0.03, 0.07), (0, -0.115, 0.60, 0.085, 0.03, 0.06), (0, -0.115, 0.66, 0.03, 0.02, 0.03)]
snout = lambda z: f"s * {num(z)}" if z <= 0.1 else f"s * (0.1 + {num(z - 0.1)} * sn)"  # a lion's is short, a dragon's long
at_head = lambda rows, sd=0: body_([(g(x), g(y), f"hz + {snout(z)}", *[g(v) for v in r]) for x, y, z, *r in rows])
limb = lambda rows, m="stone", lv=MID, **k: skin(*at_head(rows), [0, "h / 2 - 0.1 * s", "-d / 2"], m, lv, steps=k.pop("steps", 3), around=k.pop("around", 12), **k)
near = lambda rows, m="stone", lv=MID, **k: skin([[g(x), g(y), z if isinstance(z, str) else g(z)] for x, y, z, *r in rows], [[g(v) for v in r] for x, y, z, *r in rows], [0, "h / 2 - 0.1 * s", "-d / 2"], m, lv, steps=k.pop("steps", 3), around=k.pop("around", 12), **k)
gargoyle = recipe("gargoyle", "Gargoyle", M + "0.60 to 2.00 m out from the wall, 25 to 60 cm thick, a channel along the back that ends in the open mouth, a corbel underneath", ["0.98 * s", "h", "d"],
    [length("d", "Avanço", "Projection", 1.5, 1.0, 2.6, "z"), length("h", "Altura", "Height", 0.65, 0.4, 1.0, "y"), choice("beast", "Animal", "Beast", "dragon", ("dragon", "Dragão", "Dragon"), ("lion", "Leão", "Lion"), ("dog", "Cão", "Hound")), switch("wings", "Asas", "Wings", True), switch("pipe", "Bica de chumbo", "Lead spout", True), CARVED("limestone_grey")],
    [skin(spout_path, spout_rings, [0, "h / 2 - 0.1 * s", "-d / 2"], "stone", ALL, steps=3, around=16), box("0.34 * s", "0.03 * s", "lg * 0.62", [0, "h / 2 + 0.185 * s", "-d / 2 + lg * 0.3"], "recess_shade", NEAR, turn=[-4, 0, 0], hide="bottom"), *[skin([[f"{sd} * 0.19 * s", g(0.29), g(0.05)], [f"{sd} * 0.175 * s", g(0.29), "lg * 0.34"], [f"{sd} * 0.14 * s", g(0.30), "lg * 0.62"]], [[g(0.05), g(0.05)], [g(0.045), g(0.045)], [g(0.035), g(0.035)]], [0, "h / 2 - 0.1 * s", "-d / 2"], "stone", MID, steps=2, around=8) for sd in (-1, 1)],
     limb(HEAD, lv=ALL, steps=4, around=16), limb(JAW, lv=MID, steps=3, around=12), limb([(0, 0.095, -0.05, 0.12, 0.05, 0.05), (0, 0.045, 0.2, 0.11, 0.05, 0.05), (0, -0.01, 0.5, 0.10, 0.05, 0.05)], "recess_shade", NEAR, steps=1, around=10), limb([(0, 0.04, 0.02, 0.09, 0.025, 0.03), (0, -0.015, 0.28, 0.085, 0.022, 0.03), (0, -0.05, 0.5, 0.075, 0.02, 0.025), (0, -0.02, 0.66, 0.045, 0.015, 0.02), (0, 0.0, 0.70, 0.01, 0.008, 0.01)], "stone", NEAR, steps=3, around=10, when="!pipe"),
     cyl("0.06 * s", "(0.1 + 0.5 * sn) * s", [0, "h / 2 - 0.02 * s - (0.1 + 0.5 * sn) * s / 2", "-d / 2 + hz + 0.12 * s + (0.1 + 0.5 * sn) * s / 2"], "lead_sheets", MID, turn=[88, 0, 0], when="pipe"), cyl("0.05 * s", "(0.11 + 0.5 * sn) * s", [0, "h / 2 - 0.02 * s - (0.11 + 0.5 * sn) * s / 2", "-d / 2 + hz + 0.12 * s + (0.11 + 0.5 * sn) * s / 2"], "ebonised", NEAR, turn=[88, 0, 0], when="pipe", hide="bottom"),
     # brows, eyes, nostrils, teeth
     *[[limb([(sd * 0.05, 0.50, 0.20, 0.03, 0.03), (sd * 0.13, 0.52, 0.12, 0.055, 0.05), (sd * 0.22, 0.47, 0.02, 0.05, 0.05), (sd * 0.27, 0.36, -0.06, 0.02, 0.03)], lv=MID, steps=3, around=8), ball("0.046 * s", [g(sd * 0.155), "h / 2 - 0.1 * s + 0.395 * s", "-d / 2 + hz + 0.12 * s"], "stone", MID), ball("0.017 * s", [g(sd * 0.178), "h / 2 - 0.1 * s + 0.402 * s", "-d / 2 + hz + 0.152 * s"], "recess_shade", NEAR), limb([(sd * 0.04, 0.29, 0.62, 0.025, 0.03), (sd * 0.075, 0.30, 0.655, 0.032, 0.028), (sd * 0.085, 0.265, 0.70, 0.016, 0.02)], lv=NEAR, steps=2, around=8),
        limb([(sd * 0.20, 0.30, -0.10, 0.04, 0.05), (sd * 0.25, 0.22, 0.06, 0.045, 0.04), (sd * 0.19, 0.17, 0.20, 0.02, 0.03)], lv=NEAR, steps=3, around=8)] for sd in (-1, 1)],
     *[cyl("0.021 * s", "0.075 * s", [f"{sd} * s * {num(x)}", f"h / 2 - 0.1 * s + s * {num(y)}", f"-d / 2 + hz + {snout(z)}"], "stone", NEAR, top=0.002, turn=[180 if up else 0, 0, 0]) for sd in (-1, 1) for x, y, z, up in ((0.125, 0.165, 0.60, True), (0.13, 0.155, 0.46, True), (0.135, 0.145, 0.32, True), (0.085, -0.10, 0.53, False), (0.10, -0.07, 0.40, False))],
     # ears, mane, horns, crest
     *[on("beast == 0", [limb([(sd * 0.16, 0.42, -0.14, 0.06, 0.05), (sd * 0.24, 0.56, -0.28, 0.05, 0.05), (sd * 0.27, 0.64, -0.48, 0.035, 0.035), (sd * 0.24, 0.66, -0.66, 0.008, 0.01)], steps=4, around=8)]) for sd in (-1, 1)], *[on("beast == 0", [limb([(sd * 0.24, 0.32, -0.16, 0.05, 0.09), (sd * 0.36, 0.33, -0.30, 0.02, 0.11), (sd * 0.44, 0.31, -0.46, 0.01, 0.02)], steps=3, around=8)]) for sd in (-1, 1)],
     *[on("beast == 1", [limb([(sd * 0.20, 0.45, -0.10, 0.05, 0.04), (sd * 0.27, 0.56, -0.13, 0.085, 0.03), (sd * 0.29, 0.62, -0.15, 0.03, 0.02)], steps=3, around=10)]) for sd in (-1, 1)], *[on("beast == 2", [limb([(sd * 0.20, 0.45, -0.10, 0.07, 0.04), (sd * 0.30, 0.42, -0.20, 0.085, 0.03), (sd * 0.35, 0.26, -0.22, 0.075, 0.03), (sd * 0.35, 0.12, -0.20, 0.02, 0.02)], steps=3, around=10)]) for sd in (-1, 1)],
     skin([[0, "s * 0.24", 0], [0, "s * 0.40", "s * -0.04"], [0, "s * 0.50", "s * -0.16"], [0, "s * 0.50", "s * -0.30"]], [["s * 0.085", "s * 0.05"], ["s * 0.10", "s * 0.055"], ["s * 0.075", "s * 0.045"], ["s * 0.008", "s * 0.01"]], [0, "h / 2 - 0.1 * s + 0.2 * s", "-d / 2 + hz - 0.2 * s - (i >= 13 ? 0.2 * s : 0)"], "stone", MID, steps=3, around=8, turn=[0, 0, "-126 + 21 * (i % 13) + (i >= 13 ? 10 : 0)"], count="beast == 1 ? 26 : 0"),
     skin([[0, 0, 0], [0, "0.07 * s", "-0.03 * s"], [0, "0.13 * s", "-0.09 * s"]], [["0.022 * s", "0.06 * s"], ["0.018 * s", "0.045 * s"], ["0.004 * s", "0.006 * s"]], [0, "h / 2 - 0.1 * s + s * (0.30 + 0.04 * i / 5)", "-d / 2 + lg * (0.44 + 0.3 * i / 5) - 0.05 * s"], "stone", NEAR, steps=2, around=8, count="beast == 0 ? 6 : 0"),
     # wings laid back, their ribs and the skin between
     *[on("wings", [near([(sd * 0.20, 0.20, "lg * 0.44", 0.05, 0.05), (sd * 0.36, 0.46, "lg * 0.36", 0.045, 0.045), (sd * 0.42, 0.56, "lg * 0.24", 0.04, 0.04), (sd * 0.46, 0.50, 0.12, 0.03, 0.03), (sd * 0.48, 0.40, 0.0, 0.01, 0.01)], steps=4, around=8), near([(sd * 0.42, 0.55, "lg * 0.24", 0.03, 0.03), (sd * 0.44, 0.34, "lg * 0.16", 0.022, 0.022), (sd * 0.42, 0.14, "lg * 0.08", 0.008, 0.008)], lv=NEAR, steps=3, around=6), near([(sd * 0.42, 0.55, "lg * 0.25", 0.03, 0.03), (sd * 0.42, 0.30, "lg * 0.27", 0.022, 0.022), (sd * 0.36, 0.06, "lg * 0.22", 0.008, 0.008)], lv=NEAR, steps=3, around=6),
        shell(3, [[f"{sd} * s * {num(x)}", f"s * {num(y)}", z] for row in (((0.22, 0.20, "lg * 0.42"), (0.38, 0.44, "lg * 0.34"), (0.42, 0.54, "lg * 0.24")), ((0.26, 0.08, "lg * 0.36"), (0.38, 0.26, "lg * 0.28"), (0.45, 0.42, "lg * 0.14")), ((0.26, 0.02, "lg * 0.26"), (0.40, 0.10, "lg * 0.17"), (0.47, 0.38, "s * 0.02"))) for x, y, z in (row if sd > 0 else row[::-1])], "0.022 * s", [0, "h / 2 - 0.1 * s", "-d / 2"], "stone", MID, steps=3)]) for sd in (-1, 1)],
     # paws on the ledge
     *[near([(sd * 0.22, 0.12, "lg * 0.36", 0.09, 0.12), (sd * 0.30, -0.02, "lg * 0.40", 0.075, 0.09), (sd * 0.29, -0.17, "lg * 0.36", 0.06, 0.07), (sd * 0.29, -0.235, "lg * 0.40", 0.075, 0.05), (sd * 0.29, -0.245, "lg * 0.46", 0.07, 0.04), (sd * 0.29, -0.255, "lg * 0.49", 0.03, 0.02)], steps=3, around=10) for sd in (-1, 1)],
     profile([["-d / 2", "h / 2 - 0.38 * s"], ["-d / 2 + lg * 0.50", "h / 2 - 0.38 * s"], ["-d / 2 + lg * 0.50", "h / 2 - 0.45 * s"], ["-d / 2 + lg * 0.42", "h / 2 - 0.50 * s"], ["-d / 2 + lg * 0.22", "h / 2 - 0.56 * s"], ["-d / 2 + lg * 0.10", "0.02 * s"], ["-d / 2 + lg * 0.06", "0"], ["-d / 2", "0"]][::-1], "0.86 * s", [0, 0, 0], "stone", ALL, round=0.012)],
    dict(s="h / 1.19", lg="d", sn="beast == 0 ? 1 : beast == 1 ? 0.55 : 0.85", hz="lg - (0.1 + 0.68 * sn) * s"), fixed="x", mount=6, over="0.2 * s", facts=[fact("reach", "Alcance da água", "How far it throws", "d + 0.6", "m")])

if __name__ == "__main__":
    save(frieze, medallion, volute, gable, gargoyle)
