"""build.facade, iron and timber hung on a front: fire escape, balconies, galleries, verandahs. Usage: python tools/families/kit_iron.py"""
import math

from lib import *
from facade import M, METAL, STONE, X, Y, Z, on, sg

num = lambda v: f"{v:.4f}".rstrip("0").rstrip(".") or "0"
WOOD = lambda id, pt, en, d, when=None: stuff(id, pt, en, d, "wood paint", when)


def tube(r, path, at, m, lv=MID, **k):
    """Bent bar: of a square one near by only its four faces are drawn."""
    if k.get("section") == "square" and lv[0] == 0 and not isinstance(r, str):
        k.pop("section")
        return part("tube", m, lv, at, points=[[-r, -r], [r, -r], [r, r], [-r, r]], path=path, **k)
    return part("tube", m, lv, at, radius=r, path=path, **k)


rail = lambda r, a, b, m, lv=MID, **k: tube(r, [a, b], [0, 0, 0], m, lv, **k)


def coil(r, turns, start, way, end, seg=12):
    n = int(seg * turns)
    return [((1 - (1 - end) * (j / n) ** 0.9) * r * math.cos(math.radians(start + way * 360 * turns * j / n)), (1 - (1 - end) * (j / n) ** 0.9) * r * math.sin(math.radians(start + way * 360 * turns * j / n))) for j in range(n + 1)]


def scroll_s(size, seg=12):
    """An S of forged iron: two coils and the stroke between them, in shares of its height."""
    top = [(x, 0.75 + y) for x, y in coil(0.25, 1.4, 180, -1, 0.2, seg)]
    return top[::-1] + [(-0.17, 0.60), (0, 0.5), (0.17, 0.40)] + [(-x, 1 - y) for x, y in top]


def smooth(p, k=3):
    """A curve through these points."""
    out = []
    for a in range(len(p) - 1):
        q = [p[max(a - 1, 0)], p[a], p[a + 1], p[min(a + 2, len(p) - 1)]]
        for j in range(k):
            u = j / k
            out.append(tuple(0.5 * (2 * q[1][c] + (q[2][c] - q[0][c]) * u + (2 * q[0][c] - 5 * q[1][c] + 4 * q[2][c] - q[3][c]) * u * u + (3 * q[1][c] - q[0][c] - 3 * q[2][c] + q[3][c]) * u ** 3) for c in (0, 1)))
    return out + [p[-1]]


# ------------------------------------------------------------------ a fire escape
F = "floor(i / {})"
half = "(w / 2 - 0.03)"
steps_ = "round(fh / 0.215)"
STAIR = dict(k="floor(i / nt)", t="(i % nt + 1) / (nt + 1)", s_="k % 2 == 0 ? 1 : -1", x="s_ * (-run / 2 + run * t)", y="k * fh + fh * t")
escape = recipe("fire_escape", "Fire escape", M + "platforms 0.75 to 1.10 m deep at every floor on brackets let into the wall, floors of flat bars with 2 to 3 cm between them, railings 0.90 to 1.10 m high, steps of 45 to 60 degrees and 50 to 60 cm wide, a ladder that slides down to the pavement", ["w", "h", "d"],
    [X(4.2, 3.2, 7), count("floors", "Andares", "Floors", 3, 1, 8), length("fh", "Altura do andar", "Floor height", 3.1, 2.5, 4, step=0.05), Z(1.0, 0.8, 1.6), length("rail_h", "Altura do guarda-corpo", "Height of the railing", 1.0, 0.85, 1.3, step=0.05), METAL("iron_black"), stuff("rust", "Ferrugem nas juntas", "Rust at the joints", "rust_dark", "metal paint")],
    [# floors: bars on two bearers, with a hatch where the steps arrive
     box("w - 0.04", 0.035, 0.008, [0, f"yk + fh * {F.format('nb')} - 0.035", "-d / 2 + 0.03 + (d - 0.06) * (i % nb) / (nb - 1)"], "metal", MID, count="nb * floors"), box("w", 0.02, "d", [0, "yk + fh * i - 0.03", 0], "metal", FAR, count="floors"),
     box(0.05, 0.05, "d", ["-w / 2 + 0.025 + (w - 0.05) * (i % 4) / 3", f"yk + fh * {F.format(4)} - 0.085", 0], "metal", MID, count="4 * floors", round=0.004), box("w", 0.07, 0.012, [0, "yk + fh * i - 0.07", "d / 2 - 0.006"], "metal", MID, count="floors"),
     tube(0.018, [[f"-w / 2 + 0.05 + (w - 0.1) * (i % 3) / 2", f"yk + fh * {F.format(3)} - 0.09", "d / 2 - 0.05"], [f"-w / 2 + 0.05 + (w - 0.1) * (i % 3) / 2", f"yk + fh * {F.format(3)} - 0.09 - d * 0.72", "-d / 2 + 0.02"]], [0, 0, 0], "metal", MID, count="3 * floors", section="square"), box(0.14, 0.2, 0.012, [f"-w / 2 + 0.05 + (w - 0.1) * (i % 3) / 2", f"yk + fh * {F.format(3)} - 0.19 - d * 0.72", "-d / 2 + 0.006"], "metal", NEAR, count="3 * floors"), cyl(0.013, 0.02, [f"-w / 2 + 0.05 + (w - 0.1) * (floor(i / 2) % 3) / 2 + (i % 2 == 0 ? -0.045 : 0.045)", f"yk + fh * {F.format(6)} - 0.1 - d * 0.72", "-d / 2 + 0.018"], "rust", NEAR, count="6 * floors", turn=[90, 0, 0]),
     # railings: two rails, uprights, posts
     *[tube(0.019 if y == "rail_h" else 0.012, [["-w / 2 + 0.02", f"yk + fh * i + {y}", "-d / 2 + 0.01"], ["-w / 2 + 0.02", f"yk + fh * i + {y}", "d / 2 - 0.02"], ["w / 2 - 0.02", f"yk + fh * i + {y}", "d / 2 - 0.02"], ["w / 2 - 0.02", f"yk + fh * i + {y}", "-d / 2 + 0.01"]], [0, 0, 0], "metal", ALL, count="floors", section="square") for y in ("rail_h", "0.09")],
     box(0.012, "rail_h - 0.09", 0.012, ["-w / 2 + 0.02 + (w - 0.04) * (i % (nu + 1)) / nu", f"yk + fh * floor(i / (nu + 1)) + 0.09", "d / 2 - 0.02"], "metal", MID, count="(nu + 1) * floors", hide="top bottom"), box(0.012, "rail_h - 0.09", 0.012, ["(floor(i / ns) % 2 == 0 ? -1 : 1) * (w / 2 - 0.02)", "yk + fh * floor(i / (2 * ns)) + 0.09", "-d / 2 + 0.05 + (d - 0.09) * (i % ns + 0.5) / ns"], "metal", MID, count="2 * ns * floors", hide="top bottom"),
     box(0.035, "rail_h + 0.02", 0.035, ["(i % 2 == 0 ? -1 : 1) * (w / 2 - 0.02)", f"yk + fh * {F.format(2)}", "d / 2 - 0.02"], "metal", MID, count="2 * floors", round=0.004),
     # steps from floor to floor, turn about
     *[tube(0.028, [["s_ * -run / 2", "yk + fh * i", f"zs + {z}"], ["s_ * run / 2", "yk + fh * (i + 1)", f"zs + {z}"]], [0, 0, 0], "metal", ALL, count="floors - 1", let=dict(s_="i % 2 == 0 ? 1 : -1"), section="flat", thick=0.012) for z in ("-sw / 2", "sw / 2")], box(0.2, 0.022, "sw", ["x", "yk + y - 0.011", "zs"], "metal", MID, count="(floors - 1) * nt", let=STAIR, round=0.003),
     *[tube(0.014, [["s_ * -run / 2", "yk + fh * i + 0.82", f"zs + {z}"], ["s_ * run / 2", "yk + fh * (i + 1) + 0.82", f"zs + {z}"]], [0, 0, 0], "metal", MID, count="floors - 1", let=dict(s_="i % 2 == 0 ? 1 : -1")) for z in ("-sw / 2", "sw / 2")], cyl(0.01, 0.82, ["x", "yk + y", "zs + (i % 2 == 0 ? -1 : 1) * sw / 2"], "metal", NEAR, count="(floors - 1) * nt", let=STAIR),
     # the ladder below, in its guides
     *[box(0.05, "lad", 0.02, [f"xl + {x}", "yl", "d / 2 + 0.03"], "metal", ALL, moves="ladder", round=0.004) for x in (-0.2, 0.2)], cyl(0.012, 0.4, ["xl", "yl + 0.15 + 0.3 * i - 0.2", "d / 2 + 0.03"], "metal", MID, turn=[0, 0, 90], count="floor((lad - 0.2) / 0.3) + 1", moves="ladder"), box(0.07, 0.05, 0.06, ["xl + (i % 2 == 0 ? -0.2 : 0.2)", "i < 2 ? yk - 0.04 : yk + rail_h - 0.05", "d / 2 + 0.02"], "rust", NEAR, count=4)],
    dict(yk="0.22 + 0.72 * d", lad="min(fh * 0.95, 2.6)", h="max(yk + fh * (floors - 1) + rail_h + 0.02, yk - 0.05 + lad)", nb="clamp(round((d - 0.06) / 0.05) + 1, 8, 30)", nu="round((w - 0.04) / 0.125)", ns="max(3, round(d / 0.14))", nt="round(fh / 0.215) - 1", sw="min(0.56, d * 0.55)", zs="-d / 2 + sw / 2 + 0.09", run="min(w - 0.9, fh * 0.86)", xl="-w / 2 + 0.45", yl="yk - 0.05"),
    fixed="y", mount=2.6, over=0.12, moving=[dict(id="ladder", name=two("Escada do pé", "Foot ladder"), kind="slide", axis=[0, 1, 0], open="-0.78 * lad", seconds=1.6)], anchors=[anchor("exit", "stand", [0, "yk + fh * i", "-d / 2"], 0, count="floors")], facts=[fact("storeys", "Andares servidos", "Floors served", "floors"), fact("steps", "Degraus", "Steps", "(floors - 1) * nt")])
escape["parts"] = [{k: v for k, v in p.items() if not (k == "when" and v is None)} for p in escape["parts"]]

# ------------------------------------------------------------------ a balcony of wrought iron
S_ = scroll_s(1)
BELLY = lambda y: f"belly * {num(math.sin(math.pi * min(1, (1 - y) * 1.0)) ** 1.3 if y < 1 else 0)}"
yb = lambda y: f"y0 + 0.05 + (rh - 0.07) * {num(y)}"
SIDES = dict(sd="i < na ? 0 : i < na + 2 * nd ? 1 : 2")
place = dict(front="i < nf", ps="(i - nf) < ne ? -1 : 1", pj="(i - nf) % ne")
at_x = "(i < nf ? -w / 2 + pi_ * (i + (figure == 2 ? 0.5 : 1)) : ps * (w / 2 - 0.012))"
at_z = "(i < nf ? d / 2 - belly - 0.02 : -d / 2 + pe_ * (pj + (figure == 2 ? 0.5 : 0.05)))"
LETP = {"ps": "i - nf < ne ? -1 : 1", "pj": "i - nf < 0 ? 0 : (i - nf) % ne", "fr": "i < nf ? 1 : 0", "bx": at_x.replace("i < nf ?", "fr ?", 1), "bz": at_z.replace("i < nf ?", "fr ?", 1), "yaw": "fr ? 0 : ps * 90"}
panel_let = {"ps": "i - mf < me ? -1 : 1", "pj": "i - mf < 0 ? 0 : (i - mf) % me", "fr": "i < mf ? 1 : 0", "px": "fr ? -w / 2 + qf * (i + 0.5) : ps * (w / 2 - 0.012)", "pz": "fr ? d / 2 - belly - 0.02 : -d / 2 + qe * (pj + 0.5)", "pw": "fr ? qf : qe", "yaw": "fr ? 0 : ps * 90"}


def forged(points, r, count="mf + 2 * me", lv=NEAR, flip=False, when=None, let=None):
    """A figure of bent bar in one panel; (x, y) in shares of the panel, turned to the side it stands on."""
    f = -1 if flip else 1
    path = [[f"pw * {num(f * x)}", yb(y), BELLY(y)] for x, y in points]
    return tube(r, path, ["px", 0, "pz"], "metal", lv, count=count, turn=[0, "yaw", 0], let=let or panel_let, section="square", **(dict(when=when) if when else {}))


half_s = [(0.245 + x * 0.88, 0.03 + 0.84 * y) for x, y in S_]
lyre = smooth([(0.02, 0.04), (0.12, 0.10), (0.30, 0.22), (0.40, 0.40), (0.36, 0.58), (0.22, 0.72), (0.12, 0.84), (0.16, 0.95), (0.27, 0.95), (0.31, 0.86), (0.24, 0.80), (0.20, 0.85)])
heart = smooth([(0.02, 0.20), (0.14, 0.34), (0.20, 0.50), (0.14, 0.60), (0.07, 0.55), (0.09, 0.48)])
balcony = recipe("balcony_iron", "Wrought-iron balcony", M + "slabs 0.45 to 1.20 m deep and 10 to 18 cm thick on consoles or brackets, railings 0.95 to 1.10 m high of bars 12 to 20 mm thick, bellied fronts that swell 10 to 20 cm", ["w + 2 * belly", "h", "d"],
    [X(2.6, 0.9, 12), Z(0.85, 0.4, 1.6), length("rh", "Altura do guarda-corpo", "Height of the railing", 1.0, 0.8, 1.2, step=0.05), length("belly", "Barriga", "Belly", 0.12, 0, 0.22, step=0.01), choice("figure", "Desenho", "Pattern", "scrolls", ("scrolls", "Volutas em S", "S scrolls"), ("lyres", "Liras", "Lyres"), ("plain", "Barras e argolas", "Bars and rings")), choice("under", "Apoio", "Support", "consoles", ("consoles", "Mísulas de pedra", "Stone consoles"), ("brackets", "Mãos-francesas de ferro", "Iron brackets")), METAL("iron_black"), STONE("limestone_grey", "Laje e mísulas", "Slab and consoles")],
    [profile([["-d / 2", "y0 - sl"], ["d / 2 - 0.06", "y0 - sl"], ["d / 2 - 0.045", "y0 - sl * 0.62"], ["d / 2 - 0.012", "y0 - sl * 0.45"], ["d / 2", "y0 - sl * 0.4"], ["d / 2", "y0"], ["-d / 2", "y0"]], "w + 0.06", [0, 0, 0], "stone", ALL, round=0.008),
     on("under == 0", [profile([["-d / 2", "0.0"], ["-d / 2 + dc * 0.10", "0.01"], ["-d / 2 + dc * 0.24", "hc * 0.10"], ["-d / 2 + dc * 0.30", "hc * 0.26"], ["-d / 2 + dc * 0.27", "hc * 0.42"], ["-d / 2 + dc * 0.40", "hc * 0.60"], ["-d / 2 + dc * 0.72", "hc * 0.70"], ["-d / 2 + dc * 0.96", "hc * 0.80"], ["-d / 2 + dc", "hc * 0.92"], ["-d / 2 + dc * 0.96", "hc"], ["-d / 2", "hc"]], 0.17, ["cx_", 0, 0], "stone", ALL, count="nc", let=dict(cx_="-w / 2 + 0.16 + (w - 0.32) * i / (nc - 1)"), round=0.012),
        *[skin([[0, f"hc * {num(cy)} + dc * {num(y * r)}", f"-d / 2 + dc * {num(cz)} + dc * {num(x * r)}"] for x, y in coil(1, 1.4, 90 if cy < 0.5 else -90, 1 if cy < 0.5 else 1, 0.25, 12)], [["0.014", "0.014"]] * 17, ["cx_ + (i % 2 == 0 ? -0.088 : 0.088)", 0, 0], "stone", NEAR, steps=1, around=6, count="2 * nc", let=dict(cx_="-w / 2 + 0.16 + (w - 0.32) * floor(i / 2) / (nc - 1)")) for cy, cz, r in ((0.27, 0.15, 0.115), (0.84, 0.80, 0.13))]]),
     on("under == 1", [tube(0.013, [["cx_", "y0 - sl - 0.01", "d / 2 - 0.1"], ["cx_", "y0 - sl - 0.04", "d * 0.1"], ["cx_", "hc * 0.5", "-d * 0.28"], ["cx_", "0.02", "-d / 2 + 0.02"]], [0, 0, 0], "metal", ALL, bend=0.2, count="nc", let=dict(cx_="-w / 2 + 0.12 + (w - 0.24) * i / (nc - 1)"), section="square"), box(0.03, "hc", 0.014, ["-w / 2 + 0.12 + (w - 0.24) * i / (nc - 1)", 0, "-d / 2 + 0.007"], "metal", MID, count="nc"),
        tube(0.007, [[0, f"hc * 0.68 + dc * {num(0.17 * y)}", f"-d / 2 + dc * 0.24 + dc * {num(0.17 * x)}"] for x, y in coil(1, 1.6, 180, -1, 0.2, 12)], ["-w / 2 + 0.12 + (w - 0.24) * i / (nc - 1)", 0, 0], "metal", NEAR, count="nc", section="square")]),
     # rails and posts
     *[tube(r, [["-w / 2 + 0.012", y, "-d / 2 + 0.01"], ["-w / 2 + 0.012", y, "d / 2 - belly - 0.02"], ["w / 2 - 0.012", y, "d / 2 - belly - 0.02"], ["w / 2 - 0.012", y, "-d / 2 + 0.01"]], [0, 0, 0], "metal", lv, section=s) for r, y, lv, s in ((0.02, "y0 + rh - 0.02", ALL, "square"), (0.011, "y0 + 0.05", MID, "square"), (0.009, "y0 + rh - 0.13", MID, "square"))],
     box(0.028, "rh", 0.028, ["(i % 2 == 0 ? -1 : 1) * (w / 2 - 0.012)", "y0", "d / 2 - belly - 0.02"], "metal", ALL, count=2, round=0.003), ball(0.032, ["(i % 2 == 0 ? -1 : 1) * (w / 2 - 0.012)", "y0 + rh + 0.022", "d / 2 - belly - 0.02"], "metal", MID, count=2),
     # upright bars that follow the belly
     tube(0.0075, [[0, yb(y), BELLY(y)] for y in (0, 0.12, 0.26, 0.4, 0.54, 0.68, 0.82, 1)], ["bx", 0, "bz"], "metal", NEAR, count="nf + 2 * ne", let=LETP, turn=[0, "yaw", 0], section="square"), tube(0.009, [[0, yb(y), BELLY(y)] for y in (0, 0.3, 0.6, 1)], ["bx", 0, "bz"], "metal", [1, 1], count="nf + 2 * ne", let=LETP, turn=[0, "yaw", 0], section="square"), box(0.02, "rh - 0.07", 0.02, ["bx", "y0 + 0.05", "bz + (fr ? belly * 0.5 : 0)"], "metal", FAR, count="nf + 2 * ne", let=LETP),
     forged(half_s, 0.0075, when="figure == 0"), forged(half_s, 0.0075, flip=True, when="figure == 0"), forged(lyre, 0.0075, when="figure == 1"), forged(lyre, 0.0075, flip=True, when="figure == 1"), forged(heart, 0.006, when="figure == 1"), forged(heart, 0.006, flip=True, when="figure == 1"),
     *[tube(0.0065, [[f"rr * {num(math.cos(math.radians(24 * j)))}", f"y0 + rh - 0.075 + rr * {num(math.sin(math.radians(24 * j)))}", 0] for j in range(16)], ["bx", 0, "bz"], "metal", NEAR, count="nf + 2 * ne", let={**LETP, "rr": "0.034"}, turn=[0, "yaw", 0], section="square")],
     lathe([[0.0, 0], [0.012, 0.0], [0.020, 0.012], [0.012, 0.024], [0, 0.024]], ["bx", yb(0.5) + " - 0.012", f"bz + (fr ? {BELLY(0.5)} : 0)"], "metal", NEAR, count="nf + 2 * ne", let=LETP, around=8, when="figure == 2")],
    dict(sl="clamp(d * 0.17, 0.1, 0.18)", hc="clamp(d * 0.62, 0.26, 0.8)", y0="hc + sl", h="y0 + rh + 0.055", dc="d * 0.88", nc="max(2, round(w / 1.15) + 1)", mf="max(1, round(w / 0.42))", qf="w / mf", me="max(1, round((d - belly) / 0.42))", qe="(d - belly - 0.02) / me", nf="figure == 2 ? round(w / 0.115) : mf - 1", pi_="figure == 2 ? w / nf : qf", ne="figure == 2 ? max(1, round((d - belly) / 0.115)) : me", pe_="(d - belly - 0.02) / ne"),
    fixed="y", mount=2.9, over=0.09, anchors=[anchor("stand", "stand", [0, "y0", 0], 0)], facts=[fact("area", "Área", "Area", "w * d", "m2")])

# ------------------------------------------------------------------ a timber balcony of the Alps
HEART = [(0, -0.42), (0.22, -0.18), (0.40, 0.06), (0.42, 0.26), (0.30, 0.42), (0.14, 0.42), (0, 0.26), (-0.14, 0.42), (-0.30, 0.42), (-0.42, 0.26), (-0.40, 0.06), (-0.22, -0.18)]
DIAMOND = [(0, -0.5), (0.26, 0), (0, 0.5), (-0.26, 0)]
CLOVER = [(0.40 * abs(math.cos(math.radians(2 * a))) ** 0.6 * math.cos(math.radians(a)) + 0.10 * math.cos(math.radians(a)), 0.40 * abs(math.cos(math.radians(2 * a))) ** 0.6 * math.sin(math.radians(a)) + 0.10 * math.sin(math.radians(a))) for a in range(0, 360, 18)]
cut = lambda shape: [[f"bb * {num(x)}", f"rb_ * 0.56 + bb * {num(y)}"] for x, y in shape]
EDGE = [(1, 0), (1, 0.05), (0.78, 0.13), (0.70, 0.20), (0.78, 0.27), (1, 0.35), (1, 0.76), (0.80, 0.84), (0.72, 0.90), (0.80, 0.96), (1, 1.0)]
board = [[f"bb * {num(0.46 * x)}", f"rb_ * {num(y)}"] for x, y in EDGE] + [[f"bb * {num(-0.46 * x)}", f"rb_ * {num(y)}"] for x, y in EDGE[::-1]]
BP = dict(ps="i - nf < ns ? -1 : 1", pj="i - nf < 0 ? 0 : (i - nf) % ns", fr="i < nf ? 1 : 0", bx="fr ? -w / 2 + bb * (i + 0.5) : ps * (w / 2 - 0.03)", bz="fr ? d / 2 - 0.03 : -d / 2 + 0.02 + (d - 0.1) * (pj + 0.5) / ns", yaw="fr ? 0 : ps * 90")
timber = recipe("balcony_wood", "Timber balcony", M + "balconies 0.9 to 1.5 m deep on beams that come through the wall every 1 to 1.5 m, boards of 12 to 18 cm with cut-outs, railing 0.95 to 1.10 m high, posts of 12 to 16 cm with brackets up to the eave", ["w", "h", "d"],
    [X(5, 1.5, 14), Z(1.2, 0.7, 2.2), length("rh", "Altura do guarda-corpo", "Height of the railing", 1.0, 0.85, 1.2, step=0.05), length("ph", "Altura até o beiral", "Height up to the eave", 2.4, 2.0, 3.5, step=0.05, when="posts"), choice("cutout", "Recorte das tábuas", "Cut-out", "heart", ("heart", "Coração", "Heart"), ("diamond", "Losango", "Diamond"), ("clover", "Trevo", "Clover"), ("none", "Sem recorte", "None")), switch("posts", "Pilares até o beiral", "Posts up to the eave", True), ratio("bloom", "Gerânios", "Geraniums", 0.8), WOOD("wood", "Madeira", "Timber", "walnut_warm"), WOOD("board", "Tábuas", "Boards", "walnut_warm"), stuff("flower", "Flores", "Flowers", "flower_red", "flower", "bloom > 0")],
    [profile([["-d / 2", "0.03"], ["d / 2 - 0.22", "0.03"], ["d / 2 - 0.16", "0.0"], ["d / 2 - 0.08", "0.02"], ["d / 2 - 0.05", "0.08"], ["d / 2 + 0.02", "0.10"], ["d / 2 + 0.04", "bh"], ["-d / 2", "bh"]], 0.15, ["-w / 2 + 0.12 + (w - 0.24) * i / (nj - 1)", 0, 0], "wood", ALL, count="nj", round=0.008, grain="z"), box("w", 0.05, 0.12, [0, "bh", "d / 2 - 0.06"], "wood", MID, round=0.006), box("w - 0.01", 0.03, "(d - 0.12) / nd - 0.006", [0, "bh", "-d / 2 + (d - 0.12) * (i + 0.5) / nd"], "board", MID, count="nd", round=0.003, grain="x"), box("w - 0.01", 0.03, "d - 0.1", [0, "bh", "-0.05"], "board", FAR),
     *[prism(0.024, board, ["bx", "yr", "bz"], "board", NEAR, count="nf + 2 * ns", let=BP, turn=[0, "yaw", 0], when=f"cutout == {k}", grain="y", round=0.003, **(dict(holes=[cut(shape)]) if shape else {})) for k, shape in enumerate((HEART, DIAMOND, CLOVER, None))], prism(0.024, board, ["bx", "yr", "bz"], "board", [1, 1], count="nf + 2 * ns", let=BP, turn=[0, "yaw", 0], grain="y"), *[box("w", "rb_", 0.024, [0, "yr", "d / 2 - 0.03"], "board", FAR)], box(0.024, "rb_", "d - 0.05", ["(i == 0 ? -1 : 1) * (w / 2 - 0.03)", "yr", 0], "board", FAR, count=2),
     *[box("w - 0.02", tall, 0.05, [0, y, "d / 2 - 0.075"], "wood", MID, round=0.005, grain="x") for tall, y in ((0.07, "yr + 0.08"), (0.07, "yr + rb_ - 0.16"))], *[box(0.05, tall, "d - 0.1", ["(i == 0 ? -1 : 1) * (w / 2 - 0.075)", y, 0], "wood", MID, count=2, round=0.005, grain="z") for tall, y in ((0.07, "yr + 0.08"), (0.07, "yr + rb_ - 0.16"))],
     box("w + 0.04", 0.045, 0.13, [0, "yr + rb_", "d / 2 - 0.045"], "wood", ALL, round=0.012, grain="x"), box(0.13, 0.045, "d - 0.02", ["(i == 0 ? -1 : 1) * (w / 2 - 0.045)", "yr + rb_", "-0.01"], "wood", ALL, count=2, round=0.012, grain="z"),
     on("posts", [box(0.13, "ph", 0.13, ["-w / 2 + 0.075 + (w - 0.15) * i / (np - 1)", "bh + 0.05", "d / 2 - 0.12"], "wood", ALL, count="np", round=0.018, grain="y"), box("w + 0.1", 0.16, 0.15, [0, "bh + 0.05 + ph", "d / 2 - 0.12"], "wood", ALL, round=0.012, grain="x"), box(0.13, 0.15, "d", ["-w / 2 + 0.075 + (w - 0.15) * i / (np - 1)", "bh + 0.05 + ph", -0.02], "wood", MID, count="np", round=0.012, grain="z"),
        *[prism(0.075, [["0", "0"], ["0.05", "0"], ["bk * 0.30", "bk * 0.22"], ["bk * 0.42", "bk * 0.40"], ["bk * 0.50", "bk * 0.40"], ["bk * 0.62", "bk * 0.62"], ["bk * 0.92", "bk * 0.84"], ["bk", "bk"], ["0", "bk"]] if sd > 0 else [["0", "0"], ["0", "bk"], ["-bk", "bk"], ["-bk * 0.92", "bk * 0.84"], ["-bk * 0.62", "bk * 0.62"], ["-bk * 0.50", "bk * 0.40"], ["-bk * 0.42", "bk * 0.40"], ["-bk * 0.30", "bk * 0.22"], ["-0.05", "0"]], [f"-w / 2 + 0.075 + (w - 0.15) * i / (np - 1) + {sd} * 0.065", "bh + 0.05 + ph - bk", "d / 2 - 0.12"], "wood", MID, count="np", when="i > 0" if sd < 0 else "i < np - 1", round=0.006, grain="y") for sd in (-1, 1)]]),
     on("bloom > 0", [box("bw", 0.17, 0.18, ["-w / 2 + (w / nx) * (i + 0.5)", "yr + rb_ - 0.1", "d / 2 + 0.07"], "wood", MID, count="nx", round=0.006, grain="x"), puff("bw - 0.02", 0.12, 0.2, ["-w / 2 + (w / nx) * (i + 0.5)", "yr + rb_ + 0.03", "d / 2 + 0.07"], "leaf_deep", ALL, count="nx"),
        card_("clump", ["leaf_hedge", "leaf_deep", "leaf_lime"], "cz", "cz", "min(260, round(w * 46))", dict(a="-14 + 160 * rand(i * 7 + 1)", cz="0.10 + 0.08 * rand(i * 7 + 2)", ry="0.2 * (0.75 + 0.35 * rand(i * 7 + 3))", u="(i + rand(i * 7 + 4)) / min(260, round(w * 46))"), ["-w / 2 + 0.05 + (w - 0.1) * u", "yr + rb_ + 0.03 + ry * max(sin(a), -0.05) - cz * 0.5 * abs(cos(a))", "d / 2 + 0.07 + 0.14 * cos(a) + cz * 0.5 * sin(a)"], ["-a", "(rand(i * 7 + 5) - 0.5) * 60", "(rand(i * 7 + 6) - 0.5) * 100 * cos(a)"], MID, pick="sin(a) + 0.5 * rand(i * 7 + 7) < 0.5 ? 1 : rand(i + 71) < 0.25 ? 2 : 0"),
        card_("clump", ["leaf_hedge", "leaf_deep"], "cs", "cs", "min(70, round(w * 13))", dict(cs="0.14 + 0.1 * rand(i * 7 + 21)", u="(i + rand(i * 7 + 22)) / min(70, round(w * 13))"), ["-w / 2 + 0.05 + (w - 0.1) * u", "yr + rb_ + 0.02 - cs", "d / 2 + 0.175"], ["8 * rand(i)", "40 * (rand(i * 7 + 24) - 0.5)", "30 * (rand(i * 7 + 25) - 0.5)"], MID, pick="floor(rand(i + 9) * 1.99)"),
        card_("posy", "flower", "cz", "cz", "round(bloom * min(150, w * 26))", dict(a="4 + 120 * rand(i * 5 + 1)", cz="0.075 + 0.045 * rand(i * 5 + 2)", ry="0.22 * (0.85 + 0.3 * rand(i * 5 + 3))", u="(i + rand(i * 5 + 4)) / round(bloom * min(150, w * 26))"), ["-w / 2 + 0.05 + (w - 0.1) * u", "yr + rb_ + 0.04 + ry * sin(a) - (rand(i + 5) < 0.3 ? 0.14 : 0) - cz * 0.5 * abs(cos(a))", "d / 2 + 0.07 + 0.175 * cos(a) + cz * 0.5 * sin(a)"], ["-a", "(rand(i * 5 + 5) - 0.5) * 50", 0], ALL)])],
    dict(bh="0.2", yr="bh + 0.06", rb_="rh - 0.06", h="posts ? bh + 0.05 + ph + 0.16 : yr + rb_ + 0.045 + (bloom > 0 ? 0.16 : 0)", nj="max(2, round((w - 0.24) / 1.2) + 1)", nd="max(3, round((d - 0.12) / 0.16))", nf="max(4, round(w / 0.155))", bb="w / nf", ns="max(2, round((d - 0.1) / bb))", np="max(2, round(w / 2.6) + 1)", bk="0.42", nx="max(1, round(w / 1.1))", bw="w / nx - 0.12"),
    fixed="y", mount=2.6, over=0.3, anchors=[anchor("stand", "stand", [0, "bh + 0.03", 0], 0)], facts=[fact("area", "Área", "Area", "w * d", "m2")])

# ------------------------------------------------------------------ galleries of cast iron
lace_arch = smooth([(0.0, 0.0), (0.03, 0.34), (0.12, 0.62), (0.28, 0.84), (0.5, 0.93)], 3)
wavy = lambda a: [[f"rp * {num(x)}", f"rs * {num(y)}", 0] for x, y in a]
RP = dict(k="floor(i / nr)", px="-w / 2 + rp * (i % nr + 0.5)", py="fl + sh * k + 0.12")
CIRC = [(0.43 * math.cos(math.radians(30 * j)), 0.5 + 0.40 * math.sin(math.radians(30 * j))) for j in range(13)]
QUAT = [((0.17 + 0.10 * abs(math.cos(math.radians(2 * a)))) * math.cos(math.radians(a)) * 1.2, 0.5 + (0.17 + 0.10 * abs(math.cos(math.radians(2 * a)))) * math.sin(math.radians(a)) * 1.2) for a in range(0, 361, 24)]


def wire(r, path, at, lv=NEAR, **k):
    """A cast bar no thicker than a finger, drawn with three sides: from arm's length its section is not seen."""
    return part("tube", "metal", lv, at, points=[[round(-r * 0.9, 5), round(-r * 0.8, 5)], [round(r * 0.9, 5), round(-r * 0.8, 5)], [0, round(r * 1.05, 5)]], path=path, **k)


gallery = recipe("gallery_iron", "Cast-iron gallery", M + "galleries 1.5 to 3 m deep over the pavement, storeys of 3 to 4 m, posts every 2 to 3 m, railings 0.9 to 1.1 m high of repeated panels, brackets and a fringe of lace 40 to 80 cm deep under each floor", ["w", "h", "d"],
    [X(7.5, 2.5, 12), Z(1.9, 1.2, 3.5), count("storeys", "Pisos de galeria", "Gallery floors", 2, 1, 3), length("sh", "Altura de cada andar", "Storey height", 3.3, 2.8, 4.2, step=0.05), length("bay", "Vão entre colunas", "Distance between posts", 2.5, 1.6, 3.5, step=0.05), switch("ferns", "Samambaias suspensas", "Hanging ferns", True), METAL("iron_black", "Ferro fundido", "Cast iron"), WOOD("deck", "Assoalho", "Floor boards", "weathered"), stuff("roof", "Cobertura", "Roof", "roof_leads", "metal roofing")],
    [box("w", 0.16, "d - 0.02", [0, "fl + sh * i - 0.16", 0], "deck", FAR, count="storeys"), box("w - 0.04", 0.035, "d - 0.06", [0, "fl + sh * i - 0.035", 0], "deck", MID, count="storeys", grain="z"), box(0.06, 0.13, "d - 0.05", ["-w / 2 + 0.05 + (w - 0.1) * (i % nj) / (nj - 1)", "fl + sh * floor(i / nj) - 0.165", 0], "deck", MID, count="storeys * nj", grain="z"), profile([["d / 2 - 0.05", 0], ["d / 2 - 0.01", 0], ["d / 2 - 0.01", "0.03"], ["d / 2", "0.05"], ["d / 2", "0.17"], ["d / 2 - 0.05", "0.17"]], "w", [0, "fl + sh * i - 0.17", 0], "metal", ALL, count="storeys"),
     # posts: slim shafts with a base, a collar and a capital
     cyl(0.036, "i < nb + 1 ? fl - 0.17 : sh - 0.17", ["-w / 2 + 0.05 + (w - 0.1) * (i % (nb + 1)) / nb", "i < nb + 1 ? 0 : fl + sh * (floor(i / (nb + 1)) - 1)", "d / 2 - 0.06"], "metal", ALL, count="(nb + 1) * (storeys + (top_ ? 1 : 0))"),
     lathe([[0.09, 0], [0.09, 0.05], [0.064, 0.075], [0.058, 0.23], [0.072, 0.25], [0.036, 0.31]], ["-w / 2 + 0.05 + (w - 0.1) * i / nb", 0, "d / 2 - 0.06"], "metal", MID, count="nb + 1"), lathe([[0.036, 0], [0.058, 0.025], [0.04, 0.055], [0.05, 0.14], [0.085, 0.205], [0.085, 0.225]], ["-w / 2 + 0.05 + (w - 0.1) * (i % (nb + 1)) / nb", "py_ - lh_ - 0.02", "d / 2 - 0.06"], "metal", MID, count="(nb + 1) * (storeys + (top_ ? 1 : 0))", let=dict(py_="fl + sh * floor(i / (nb + 1)) - 0.17")),
     # lace: arches of leaf and coil between the posts, hung from each floor
     *[wire(0.0085, [[f"{sd} * bw_ * {num(x)}" + (" + bw_" if sd < 0 else ""), f"lh_ * {num(y)}", 0] for x, y in fig], ["-w / 2 + 0.05 + bw_ * (i % nb)", "py_ - lh_", "d / 2 - 0.06"], lv, count="nb * (storeys + (top_ ? 1 : 0))", let=dict(py_="fl + sh * floor(i / nb) - 0.17")) for sd in (1, -1) for fig, lv in ((lace_arch, MID), (smooth([(0.0, 0.42), (0.06, 0.60), (0.16, 0.80), (0.30, 0.95)], 3), NEAR))],
     *[wire(0.006, [[f"{sd} * lh_ * {num(x)}", f"lh_ * {num(y)}", 0] for x, y in fig], [f"-w / 2 + 0.05 + bw_ * (i % (nb + 1)) + {sd} * 0.03", "py_ - lh_", "d / 2 - 0.06"], NEAR, count="(nb + 1) * (storeys + (top_ ? 1 : 0))", let=dict(py_="fl + sh * floor(i / (nb + 1)) - 0.17"), when="i % (nb + 1) < nb" if sd > 0 else "i % (nb + 1) > 0") for sd in (1, -1) for fig in ([(0.18 + 0.15 * x, 0.55 + 0.15 * y) for x, y in coil(1, 1.4, 180, -1, 0.25, 9)], [(0.40 + 0.12 * x, 0.76 + 0.12 * y) for x, y in coil(1, 1.4, 200, 1, 0.25, 9)], [(0.10 + 0.08 * x, 0.83 + 0.08 * y) for x, y in coil(1, 1.3, 90, -1, 0.25, 9)], [(0.64 + 0.085 * x, 0.87 + 0.085 * y) for x, y in coil(1, 1.3, 200, -1, 0.25, 9)])],
     wire(0.006, [[f"0.06 * {num(math.cos(math.radians(45 * j)))}", f"-0.07 + 0.06 * {num(math.sin(math.radians(45 * j)))}", 0] for j in range(9)], ["-w / 2 + 0.05 + 0.17 * (i % ng + 0.5)", "fl + sh * floor(i / ng) - 0.17", "d / 2 - 0.06"], NEAR, count="min(220, ng * (storeys + (top_ ? 1 : 0)))"), box("w - 0.1", 0.012, 0.014, [0, "fl + sh * i - 0.312", "d / 2 - 0.06"], "metal", MID, count="storeys + (top_ ? 1 : 0)"),
     # railing: panels with a ring and a flower in it
     *[box("w - 0.08", tall, thick, [0, f"fl + sh * i + {y}", "d / 2 - 0.06"], "metal", ALL if tall > 0.03 else MID, count="storeys", round=0.004) for tall, thick, y in ((0.045, 0.055, "rh - 0.045"), (0.02, 0.03, "0.1"), (0.02, 0.03, "rh - 0.17"))], *[box(thick_, tall, "d - 0.08", ["(i % 2 == 0 ? -1 : 1) * (w / 2 - 0.05)", f"fl + sh * floor(i / 2) + {y}", 0], "metal", MID, count="2 * storeys", round=0.004) for thick_, tall, y in ((0.055, 0.045, "rh - 0.045"), (0.03, 0.02, "0.1"))],
     box(0.014, "rs", 0.014, ["-w / 2 + 0.05 + rp * (i % (nr + 1))", "fl + sh * floor(i / (nr + 1)) + 0.11", "d / 2 - 0.06"], "metal", MID, count="storeys * (nr + 1)", hide="top bottom"), box(0.012, "rh - 0.15", 0.012, ["(floor(i / ne) % 2 == 0 ? -1 : 1) * (w / 2 - 0.05)", "fl + sh * floor(i / (2 * ne)) + 0.11", "-d / 2 + 0.06 + (d - 0.14) * (i % ne + 0.5) / ne"], "metal", MID, count="storeys * 2 * ne", hide="top bottom"),
     *[wire(0.0065, wavy(fig), ["px", "py", "d / 2 - 0.06"], NEAR, count="storeys * nr", let=RP) for fig in (CIRC, QUAT)], *[wire(0.006, [[f"{sd} * rp * {num(0.36 + 0.13 * x)}", f"rs * {num(yy + 0.12 * y)}", 0] for x, y in coil(1, 1.2, 180 if sd > 0 else 180, 1 if yy > 0.5 else -1, 0.3, 8)], ["px", "py", "d / 2 - 0.06"], NEAR, count="storeys * nr", let=RP) for sd in (1, -1) for yy in (0.13, 0.87)],
     # roof over the uppermost floor
     on("top_", [sheet(0.02, [["-w / 2 - 0.1", "h - rr", "d / 2 + 0.14"], ["w / 2 + 0.1", "h - rr", "d / 2 + 0.14"], ["w / 2 + 0.1", "h - 0.02", "-d / 2"], ["-w / 2 - 0.1", "h - 0.02", "-d / 2"]], [0, 0, 0], "roof", ALL), tube(0.012, [["-w / 2 - 0.09 + (w + 0.18) * i / nq", "h - rr + 0.02", "d / 2 + 0.13"], ["-w / 2 - 0.09 + (w + 0.18) * i / nq", "h", "-d / 2 + 0.01"]], [0, 0, 0], "roof", NEAR, count="nq + 1"), box("w", 0.1, 0.09, [0, "h - rr - 0.1", "d / 2 - 0.06"], "metal", MID)]),
     on("ferns", [lathe([[0.02, 0], [0.10, 0.02], [0.14, 0.08], [0.15, 0.13], [0.05, 0.12]], ["fx", "fy", "d / 2 - 0.42"], "terracotta", MID, count="nb * storeys", let=dict(fx="-w / 2 + 0.05 + bw_ * (i % nb + 0.5)", fy="fl + sh * floor(i / nb) - 0.17 - 0.78")), tube(0.003, [[0, 0.12, 0], [0, 0.78, 0]], ["-w / 2 + 0.05 + bw_ * (i % nb + 0.5)", "fl + sh * floor(i / nb) - 0.95", "d / 2 - 0.42"], "metal", NEAR, count="nb * storeys"),
        card_("wild_fern", "growth", 0.72, 0.5, "nb * storeys * 6", dict(q="i % 6", j="floor(i / 6)"), ["-w / 2 + 0.05 + bw_ * (j % nb + 0.5)", "fl + sh * floor(j / nb) - 0.17 - 0.70", "d / 2 - 0.42"], ["28", "60 * q + 20 * rand(i)", 0], MID), card_("wild_fern", "growth", 0.62, 0.42, "nb * storeys * 3", dict(q="i % 3", j="floor(i / 3)"), ["-w / 2 + 0.05 + bw_ * (j % nb + 0.5)", "fl + sh * floor(j / nb) - 0.17 - 0.69", "d / 2 - 0.42"], ["0", "60 * q + 30 * rand(i)", 0], ALL)])],
    dict(fl="sh", rh="0.98", top_="1", rr="0.45", h="fl + sh * storeys + rr - 0.05", lh_="clamp(sh * 0.2, 0.5, 0.8)", nb="max(1, round((w - 0.1) / bay))", bw_="(w - 0.1) / nb", nj="max(2, round(w / 0.6) + 1)", rs="rh - 0.27", nr="nb * max(1, round(bw_ / 0.8))", rp="(w - 0.1) / nr", ne="max(3, round((d - 0.14) / 0.12))", ng="floor((w - 0.1) / 0.17)", nq="round((w + 0.2) / 0.45)"),
    fixed="y", mount=0, over=0.35, anchors=[anchor("stand", "stand", [0, "fl + sh * i", 0], 0, count="storeys")], facts=[fact("area", "Área de piso", "Floor area", "w * d * storeys", "m2")])

if __name__ == "__main__":
    save(escape, balcony, timber, gallery)
