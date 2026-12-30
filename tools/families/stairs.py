"""build.stairs (stair_straight.json is made by hand). Usage: python tools/families/stairs.py"""
import math, re

from lib import *

N9050 = "ABNT NBR 9050:2020: riser of 16 to 18 cm, tread of 28 to 32 cm, 0.63 <= tread + 2 x riser <= 0.65 m, minimum width of 1.20 m on an accessible route, handrail at 0.92 and 0.70 m"
W = lambda d=1.1, lo=0.7, hi=3, axis=None: length("w", "Largura do lance", "Flight width", d, lo, hi, axis, step=0.05 if not axis else 0.001)
H = lambda d=2.88, lo=1.2, hi=4.5: length("h", "Altura a vencer", "Rise", d, lo, hi, "y")
TREAD = lambda d="oak_natural": stuff("tread", "Degraus", "Treads", d, "wood stone metal tile")
BODY = lambda d="wall_white", pt="Estrutura", en="Structure": stuff("body", pt, en, d, "wall stone metal wood paint")
METAL = lambda d="iron_black", pt="Corrimão e barras", en="Handrail and bars": stuff("metal", pt, en, d, "metal paint wood")
SIDE = choice("side", "Vira para", "Turns", "right", ("right", "A direita", "Right"), ("left", "A esquerda", "Left"))
STEPS = dict(steps="max(4, ceil(h / 0.18 - 0.001))", e="h / steps")
P = lambda room, treads: dict(p=f"clamp(({room}) / max(1, {treads}), clamp(0.63 - 2 * e, 0.28, 0.32), clamp(0.65 - 2 * e, 0.28, 0.32))")
step_facts = [fact("steps", "Degraus", "Steps", "steps"), fact("rise", "Espelho", "Riser", "e", "m"), fact("going", "Piso", "Going", "p", "m")]


class Flight:
    """A straight flight that climbs along u. `at(u, v)` gives (x, z) in the object; `yaw` turns the part's x to u."""

    def __init__(self, x0, z0, way, y0, n):
        self.x0, self.z0, self.way, self.y0, self.n = x0, z0, way, y0, n
        self.yaw = {"-z": "90", "+z": "-90", "side": "sg > 0 ? 0 : 180"}[way]

    def at(self, u, v):
        return {"-z": (f"({self.x0}) + ({v})", f"({self.z0}) - ({u})"), "+z": (f"({self.x0}) + ({v})", f"({self.z0}) + ({u})"), "side": (f"({self.x0}) + sg * ({u})", f"({self.z0}) + ({v})")}[self.way]

    def slab(self, du, h, dv, u, y, v, m, lv=MID, **k):
        x, z = self.at(u, v)
        return box(du, h, dv, [x, y, z], m, lv, turn=[0, self.yaw, 0], **k)

    def side(self, thick, points, v, m, lv=MID, u="0", y="0", **k):
        x, z = self.at(u, v)
        return prism(thick, points, [x, y, z], m, lv, turn=[0, self.yaw, 0], **k)

    def point(self, u, y, v):
        x, z = self.at(u, v)
        return [x, y, z]


def flight(f, w="w", solid="structure == 0", open_="structure > 0", when=None):
    """Steps, their body and their treads. `solid`: a poured slab; `open_`: two strings with boards between."""
    n1, on = f"(({f.n}) - 1)", lambda c: f"({c})" if not when else f"({c}) && ({when})"
    y0 = f.y0
    low = f"max(-({y0}), k * e - wv)"
    return [f.side(f"{w} - 0.02", [[0, low], ["p", f"max(-({y0}), (k + 1) * e - wv)"], ["p", "(k + 1) * e - 0.03"], [0, "(k + 1) * e - 0.03"]], "0", "body", MID, u="k * p", y=y0, let=dict(k="i"), count=n1, when=on(solid), joined=True),
            f.side(f"{w} - 0.02", [["0", f"max(-({y0}), 0 - wv)"], ["0.02", f"max(-({y0}), 0 - wv) - 0.0001"], [f"({n1}) * p", f"({n1}) * e - wv"], [f"({n1}) * p", f"({n1}) * e"], [0, "e * 0.5"]], "0", "body", FAR, y=y0, when=on(solid)),
            f.side(0.035, [["0", f"max(-({y0}), -0.13)"], ["0.12", f"max(-({y0}), -0.13)"], [f"({n1}) * p", f"({n1}) * e - 0.13"], [f"({n1}) * p", f"({n1}) * e + 0.06"], [f"({n1}) * p - 0.1", f"({n1}) * e + 0.06"], ["0", "e + 0.06"]], f"(i == 0 ? -1 : 1) * ({w} / 2 - 0.0175)", "body", ALL, y=y0, count=2, when=on(open_), round=0.002),
            *[f.slab("p + 0.02", "tt", f"structure == 0 ? {w} : {w} - 0.07", "k * p + p / 2 - 0.01", f"{y0} + (k + 1) * e - tt", "0", "tread", lv, let=dict(k="i"), count=n1, grain="z", **more, **({"when": when} if when else {})) for lv, more in ((MID, dict(round=0.004)), (FAR, dict(hide="right bottom")))],
            *[f.slab(0.012, "e - tt", f"{w} - 0.022", "k * p + 0.001", f"{y0} + k * e", "0", "body", lv, let=dict(k="i"), count=f.n, hide=hide, when=on(solid)) for lv, hide in ((MID, "top bottom"), (FAR, "top bottom right front back"))]]


def pales(many, x, y, z, tall, r=0.0065, turn="0", let=None, when=None, afar="skip * (i + 0.5) - 0.5", share="skip"):
    """Upright bars of a guard: round near, square from 12 m on. From 40 m one stands for `share` of them, a flat bar as wide as they are,
    turned by `turn` to look out of the guard; `afar` is which of the near ones it stands for. `skip`: two, or four on a large stair."""
    there = lambda e: re.sub(r"\bi\b", f"({afar})", str(e))
    return [cyl(r, tall, [x, y, z], "metal", NEAR, let=let, count=many, hide="top bottom", when=when), box(1.6 * r, tall, 1.6 * r, [x, y, z], "metal", [1, 1], let=let, count=many, hide="top bottom", turn=[0, turn, 0], when=when),
            box(f"{2.3 * r:.4f} * {share}", there(tall), 2 * r, [there(x), there(y), there(z)], "metal", FAR, let={a: there(b) for a, b in let.items()} if let else None, count=f"floor(({many}) / {share})", hide="left right top bottom", turn=[0, there(turn), 0], when=when)]


def infill(f, v, when=None):
    """Bars that stand on the treads, 11 cm apart at most, up to the handrail."""
    x, z = f.at("(floor(i / 2) + (i % 2 + 0.5) / 2) * p", v)
    return pales(f"((({f.n}) - 1)) * 2", x, f"{f.y0} + (floor(i / 2) + 1) * e", z, "hr + e * (i % 2 + 0.5) / 2 - 0.02", turn=f.yaw, when=when)


def posts(f, v, m="metal", when=None):
    n1 = f"(({f.n}) - 1)"
    x, z = f.at("k * p + p / 2", v)
    return box(0.035, "hr + e / 2 - 0.01", 0.035, [x, f"{f.y0} + (k + 1) * e", z], m, MID, let=dict(np=f"max(2, ceil({n1} / 5))", k=f"round(i * ({n1} - 1) / max(1, np - 1))"), count=f"max(2, ceil({n1} / 5))", grain="y", when=when)


rail = lambda path, when=None, m="metal", lv=ALL, r=0.021, bend=0.05: tube(r, path, [0, 0, 0], m, lv, bend=bend, when=when)
rails = lambda path, when: [rail(path, when, lv=MID), rail(path, when, lv=FAR, bend=None)]
RAILS = choice("rail", "Corrimão", "Handrail", "both", ("none", "Sem", "None"), ("inner", "Lado de dentro", "Inner side"), ("both", "Dos dois lados", "Both sides"))
STRUCT = choice("structure", "Estrutura", "Structure", "solid", ("solid", "Concreto", "Concrete"), ("strings", "Duas vigas laterais", "Two strings"))
COMMON = dict(**STEPS, tt="0.04", hr="0.92", wv="0.14 * sqrt(e * e + p * p) / p")

# ------------------------------------------------------------------ L and U
f1 = Flight("-sg * (tw - w) / 2", "td / 2", "-z", "0", "n_a")
f2 = Flight("-sg * (tw / 2 - w)", "-td / 2 + w / 2", "side", "n_a * e", "n_b")
yl = "n_a * e"
stair_l = recipe("stair_l", "L-shaped stair", N9050 + "; square landing as wide as the flight", ["tw", "h + (rail > 0 ? 0.94 : 0)", "td"],
    [W(1.2), H(), length("lx", "Comprimento para o lado", "Length sideways", 2.6, 1.6, 8, "x", still="left"), length("lz", "Comprimento para a frente", "Length forwards", 3.0, 1.6, 8, "z", still="left"), SIDE, STRUCT, RAILS, TREAD(), BODY(), only("rail != 0", METAL())],
    [flight(f1), flight(f2), box("w", "structure == 0 ? 0.16 : 0.05", "w", ["-sg * (tw - w) / 2", f"{yl} - (structure == 0 ? 0.16 : 0.05)", "-(td - w) / 2"], "body", ALL, round=0.003), box("w", "tt", "w", ["-sg * (tw - w) / 2", f"{yl} - tt + 0.001", "-(td - w) / 2"], "tread", ALL, round=0.004, grain="x"), box("structure == 0 ? 0.18 : 0.08", f"{yl} - 0.1", "structure == 0 ? 0.18 : 0.08", ["-sg * (tw / 2 - (i % 2 == 0 ? 0.1 : w - 0.1))", 0, "-td / 2 + (i < 2 ? 0.1 : w - 0.1)"], "body", ALL, count=4, when="i == 0 || structure == 1", round=0.004),
     # the inner rail goes round the corner of the landing, the outer one round its back
     rails([f1.point("0", "e + hr", "sg * vi"), f1.point("(n_a - 1) * p", f"{yl} + hr", "sg * vi"), f2.point("0", f"{yl} + hr + e", "vi"), f2.point("(n_b - 1) * p", "h + hr", "vi")], when="rail > 0"), rails([f1.point("0", "e + hr", "-sg * vi"), f1.point("(n_a - 1) * p", f"{yl} + hr", "-sg * vi"), ["-sg * (tw / 2 - 0.04)", f"{yl} + hr", "-td / 2 + 0.04"], ["-sg * (tw / 2 - w)", f"{yl} + hr", "-td / 2 + 0.04"], f2.point("0.02", f"{yl} + hr + e", "-vi"), f2.point("(n_b - 1) * p", "h + hr", "-vi")], when="rail == 2"),
     infill(f1, "sg * vi", when="rail > 0"), infill(f2, "vi", when="rail > 0"), infill(f1, "-sg * vi", when="rail == 2"), infill(f2, "-vi", when="rail == 2"), posts(f1, "sg * vi", when="rail > 0"), posts(f2, "vi", when="rail > 0"), posts(f1, "-sg * vi", when="rail == 2"), posts(f2, "-vi", when="rail == 2"),
     pales("rail == 2 ? nl * 2 : 0", "-sg * (tw / 2 - (q < nl ? 0.04 : 0.04 + (w - 0.04) * (q - nl + 0.5) / nl))", yl, "-td / 2 + (q < nl ? 0.04 + (w - 0.04) * (q + 0.5) / nl : 0.04)", "hr", turn="q < nl ? 90 : 0", let=dict(q="i"))],
    dict(sg="side == 0 ? 1 : -1", **COMMON, **P("lx + lz - 2 * w", "(steps - 2)"), t_a="clamp(round((lz - w) / p), max(1, steps - 20), min(steps - 3, 18))", n_a="t_a + 1", n_b="steps - n_a", tw="w + (n_b - 1) * p", td="w + (n_a - 1) * p", vi="w / 2 - 0.04", nl="ceil(w / 0.12)", skip="steps * w > 40 ? 4 : 2"), loose=True, over=0.05, clear=dict(front=1.2),
    anchors=[anchor("bottom", "walk", ["-sg * (tw - w) / 2", 0, "td / 2 + 0.6"], 180), anchor("top", "walk", ["sg * (tw / 2 + 0.4)", "h", "-(td - w) / 2"], "sg * 90")], facts=step_facts)
# the wave under the steps needs the going
order_ = lambda r: r["let"].sort(key=lambda l: {"wv": 1}.get(l["id"], 0)) or r
order_(stair_l)

f1 = Flight("-sg * (tw - w) / 2", "zs", "-z", "0", "n_a")
f2 = Flight("sg * (tw - w) / 2", "-td / 2 + w", "+z", "n_a * e", "n_b")
stair_u = recipe("stair_u", "U-shaped stair", N9050 + "; landing as deep as the flight is wide, central well of 5 to 20 cm", ["tw", "h + (rail > 0 ? 0.94 : 0)", "td"],
    [length("w", "Largura do lance", "Flight width", 1.2, 0.7, 2.5, "x"), H(), length("l", "Comprimento", "Length", 3.4, 2.2, 7, "z", still="left"), length("gap", "Vão entre os lances", "Gap between flights", 0.12, 0.02, 1.2), SIDE, STRUCT, RAILS, TREAD(), BODY(), only("rail != 0", METAL())],
    [flight(f1), flight(f2), box("tw", "structure == 0 ? 0.16 : 0.05", "w", [0, f"{yl} - (structure == 0 ? 0.16 : 0.05)", "-(td - w) / 2"], "body", ALL, round=0.003), box("tw", "tt", "w", [0, f"{yl} - tt + 0.001", "-(td - w) / 2"], "tread", ALL, round=0.004, grain="x"), box("structure == 0 ? 0.18 : 0.08", f"{yl} - 0.1", "structure == 0 ? 0.18 : 0.08", ["(i % 2 == 0 ? -1 : 1) * (tw / 2 - 0.1)", 0, "-td / 2 + (i < 2 ? 0.1 : w - 0.1)"], "body", ALL, count=4, when="i < 2 || structure == 1", round=0.004),
     rails([f1.point("0", "e + hr", "sg * vi"), f1.point("(n_a - 1) * p", f"{yl} + hr", "sg * vi"), ["-sg * (gap / 2 + 0.04)", f"{yl} + hr", "-td / 2 + w - 0.05"], ["sg * (gap / 2 + 0.04)", f"{yl} + hr + 0.05", "-td / 2 + w - 0.05"], f2.point("0.02", f"{yl} + hr + e", "-sg * vi"), f2.point("(n_b - 1) * p", "h + hr", "-sg * vi")], when="rail > 0"),
     rails([f1.point("0", "e + hr", "-sg * vi"), f1.point("(n_a - 1) * p", f"{yl} + hr", "-sg * vi"), ["-sg * (tw / 2 - 0.04)", f"{yl} + hr", "-td / 2 + 0.04"], ["sg * (tw / 2 - 0.04)", f"{yl} + hr", "-td / 2 + 0.04"], ["sg * (tw / 2 - 0.04)", f"{yl} + hr", "-td / 2 + w - 0.05"], f2.point("0.02", f"{yl} + hr + e", "sg * vi"), f2.point("(n_b - 1) * p", "h + hr", "sg * vi")], when="rail == 2"),
     infill(f1, "sg * vi", when="rail > 0"), infill(f2, "-sg * vi", when="rail > 0"), infill(f1, "-sg * vi", when="rail == 2"), infill(f2, "sg * vi", when="rail == 2"), posts(f1, "sg * vi", when="rail > 0"), posts(f2, "-sg * vi", when="rail > 0"), posts(f1, "-sg * vi", when="rail == 2"), posts(f2, "sg * vi", when="rail == 2"),
     pales("rail == 2 ? nl : 0", "-tw / 2 + 0.04 + (tw - 0.08) * i / (nl - 1)", yl, "-td / 2 + 0.04", "hr"), pales("rail == 2 ? ns * 2 : 0", "(i % 2 == 0 ? -1 : 1) * (tw / 2 - 0.04)", yl, "-td / 2 + 0.04 + (w - 0.08) * (floor(i / 2) + 0.7) / ns", "hr", turn="90", afar="2 * skip * floor(i / 2) + i % 2 + skip - 2"), pales("rail > 0 ? floor(gap / 0.11) : 0", "-gap / 2 + gap * (i + 0.5) / max(1, floor(gap / 0.11))", yl, "-td / 2 + w - 0.05", "hr")],
    dict(sg="side == 0 ? 1 : -1", **COMMON, n_a="ceil(steps / 2)", n_b="steps - n_a", **P("l - w", "(n_a - 1)"), tw="2 * w + gap", td="w + (n_a - 1) * p", zs="td / 2", vi="w / 2 - 0.04", nl="ceil(tw / 0.12)", ns="ceil(w / 0.12)", skip="steps * w > 40 ? 4 : 2"), loose=True, over=0.05, clear=dict(front=1.2),
    anchors=[anchor("bottom", "walk", ["-sg * (tw - w) / 2", 0, "td / 2 + 0.6"], 180), anchor("top", "walk", ["sg * (tw - w) / 2", "h", "-td / 2 + w + (n_b - 1) * p + 0.4"], 0)], facts=step_facts)
order_(stair_u)

# ------------------------------------------------------------------ round
A = "dirn * (k * da + a0)"
pt = lambda r, a, y: [f"({r}) * cos({a})", y, f"-({r}) * sin({a})"]
HAND = choice("side", "Sobe para", "Climbs", "left", ("left", "A esquerda", "Anticlockwise"), ("right", "A direita", "Clockwise"))
wedge = lambda r0, r1: [[f"({r0}) * cos({A})", f"({r0}) * sin({A})"], [f"({r1}) * cos({A})", f"({r1}) * sin({A})"], [f"({r1}) * cos({A} + dirn * dw)", f"({r1}) * sin({A} + dirn * dw)"], [f"({r0}) * cos({A} + dirn * dw)", f"({r0}) * sin({A} + dirn * dw)"]]


def wedges(r0, r1, h, y, m, lv, count, bowed=True, **k):
    """A step seen from above; the outline is written the other way round when it climbs to the right."""
    out = []
    for w, flip in (("dirn > 0", 1), ("dirn < 0", -1)):
        pts = wedge(r0, r1)
        b = f"({r1}) * (1 - cos(dw / 2))" if bowed else 0
        pts = [pts[0], [*pts[1], 0, b], pts[2], pts[3]] if flip > 0 else [pts[1], pts[0], pts[3], [*pts[2], 0, b]]
        out.append(upright(pts, h, [0, y, 0], m, lv, let=dict(k="i"), count=count, when=w, **k))
    return out


spiral = recipe("stair_spiral", "Spiral stair", "Market sizes: diameter of 1.20 to 2.40 m, column of 10 to 17 cm, 12 to 16 steps per turn, clear headroom of 2.00 m, tread of 25 cm or more on the walking line; not meant as an emergency exit", ["w", "h + 0.95", "w"],
    [length("w", "Diâmetro", "Diameter", 1.6, 1.2, 3, "r"), H(2.88, 2, 5), count("per", "Degraus por volta", "Steps per turn", 13, 12, 18), HAND, choice("face", "Degrau", "Tread", "wood", ("wood", "Placa grossa", "Thick board"), ("plate", "Chapa dobrada", "Folded plate")), TREAD(), METAL("graphite", "Coluna e guarda-corpo", "Pole and railing")],
    [cyl(0.055, "h + 0.9", [0, 0, 0], "metal", ALL, round=0.006), cyl(0.16, 0.012, [0, 0, 0], "metal", MID, round=0.003), wedges("0.05", "r - 0.03", "tt", "(k + 1) * e - tt", "tread", MID, "steps - 1", round=0.003), wedges("0.05", "r - 0.03", "tt", "(k + 1) * e - tt", "tread", FAR, "steps - 1", bowed=False), cyl(0.068, "e * 0.8", [0, "(i + 1) * e - e * 0.8", 0], "metal", MID, count="steps - 1"), box("r - 0.1", 0.045, 0.03, ["(r / 2) * cos(aa)", "(i + 1) * e - tt - 0.045", "-(r / 2) * sin(aa)"], "metal", MID, let=dict(k="i", aa="dirn * (k * da + a0 + dw / 2)"), count="steps - 1", when="face == 0", turn=[0, "aa", 0]),
     upright([["0.03 * cos(as_)", "0.03 * sin(as_)"], ["(r - 0.01) * cos(as_)", "(r - 0.01) * sin(as_)"], ["(r - 0.01) * cos(as_ + 60)", "(r - 0.01) * sin(as_ + 60)"], ["0.03 * cos(as_ + 60)", "0.03 * sin(as_ + 60)"]], 0.05, [0, "h - 0.05", 0], "tread", ALL, round=0.004, let=dict(as_="dirn > 0 ? at_ : -at_ - 60")),
     tube(0.017, [pt("r - 0.045", "a", "y0_"), pt("r - 0.045", "a + dirn * da / 2", "y0_ + e / 2"), pt("r - 0.045", "a + dirn * da", "y0_ + e")], [0, 0, 0], "metal", MID, let=dict(k="i", a="dirn * (k * da + a0 + dw / 2)", y0_="(k + 1) * e + 0.92"), count="steps - 2"), tube(0.017, [pt("r - 0.045", "a", "y0_"), pt("r - 0.045", "a + s_ * dirn * (da / 3 + 1.5)", "y0_ + s_ * e / 3")], [0, 0, 0], "metal", MID, let=dict(k="i == 0 ? 0 : steps - 2", s_="i == 0 ? -1 : 1", a="dirn * (k * da + a0 + dw / 2)", y0_="(k + 1) * e + 0.92"), count=2), tube(0.017, [pt("r - 0.045", "a", "y0_"), pt("r - 0.045", "a + dirn * da", "y0_ + e")], [0, 0, 0], "metal", FAR, let=dict(k="i", a="dirn * (k * da + a0 + dw / 2)", y0_="(k + 1) * e + 0.92"), count="steps - 2"),
     pales("(steps - 1) * 3", "(r - 0.045) * cos(a)", "(floor(i / 3) + 1) * e", "-(r - 0.045) * sin(a)", "0.92 + e * (i % 3 - 1) / 3", r=0.0075, turn="90 + a", let=dict(a="dirn * (floor(i / 3) * da + a0 + dw / 2 + (i % 3 - 1) * da / 3)"), afar="3 * i + 1", share=3),
     tube(0.017, [[0, "h + 0.88", 0], pt("r - 0.045", "dirn * (at_ + 58)", "h + 0.88")], [0, 0, 0], "metal", ALL), pales("nr", "(r - 0.045) * (i + 1) / nr * cos(dirn * (at_ + 58))", "h", "-(r - 0.045) * (i + 1) / nr * sin(dirn * (at_ + 58))", 0.88, r=0.0075, turn="dirn * (at_ + 58)", afar="i", share=1)],
    dict(steps="max(6, round(h / 0.19))", e="h / steps", dirn="side == 0 ? 1 : -1", r="w / 2", da="360 / per", dw="da + 4", tt="face == 0 ? 0.04 : 0.012", a0="-90 - da / 2", at_="(steps - 1) * da + a0", nr="max(3, ceil((r - 0.05) / 0.11))"), loose=True, over=0.03, clear=dict(front=1),
    anchors=[anchor("bottom", "walk", [0, 0, "r + 0.4"], 180), anchor("top", "walk", ["(r + 0.4) * cos(dirn * (at_ + 30))", "h", "-(r + 0.4) * sin(dirn * (at_ + 30))"], "dirn * (at_ + 30) + 90")], facts=[fact("steps", "Degraus", "Steps", "steps"), fact("rise", "Espelho", "Riser", "e", "m"), fact("turns", "Voltas", "Turns", "steps * da / 360"), fact("going", "Piso na linha de subida", "Going on the walking line", "(r * 0.66) * da * 0.01745", "m")])


def wall_strip(r, y_low, y_high, m, lv=ALL, thick=0.03):
    """A strip that climbs round the middle, one piece from foot to head: `y_low` and `y_high` from the line of the treads."""
    n = 24
    at = lambda q, y: [f"({r}) * cos(dirn * ((steps - 1) * da * {q:.4f} + a0))", f"max(0, (steps - 1) * e * {q:.4f} + ({y}))", f"-({r}) * sin(dirn * ((steps - 1) * da * {q:.4f} + a0))"]
    return shell(n + 1, [at(k / n, y) for y in (y_low, y_high) for k in range(n + 1)], thick, [0, 0, 0], m, lv, steps=2, grain="x")


RL = lambda r, m="metal": tube(0.021, [pt(r, "dirn * (i * da + a0)", "(i + 1) * e + hr"), pt(r, "dirn * (i * da + a0 + da / 2)", "(i + 1.5) * e + hr"), pt(r, "dirn * (i * da + a0 + da)", "(i + 2) * e + hr")], [0, 0, 0], m, MID, count="steps - 1")
helical = recipe("stair_helical", "Helical stair", N9050 + "; curved stair: tread of 28 cm measured 55 cm from the inner edge", ["2 * ro", "h + 0.96", "2 * ro"],
    [W(1.1, 0.8, 2), H(2.88, 1.2, 3.7), length("ri", "Raio do vão central", "Inner radius", 0.8, 0.3, 3, "r"), angle("sweep_a", "Quanto gira", "Turn", 200, 90, 360, step=5), HAND, choice("fill", "Guarda-corpo", "Railing", "bars", ("bars", "Barras", "Bars"), ("glass", "Vidro curvo", "Curved glass")), TREAD(), BODY(), METAL("brass")],
    [wedges("ri + 0.02", "ro - 0.02", "0.05", "(k + 1) * e - 0.05", "tread", ALL, "steps - 1", round=0.004), wedges("ri + 0.03", "ro - 0.03", "e - 0.05", "k * e", "body", MID, "steps - 1"), wall_strip("ri + 0.015", "-e - 0.02", "e + 0.05", "body"), wall_strip("ro - 0.015", "-e - 0.02", "e + 0.05", "body"), RL("ri + 0.04"), RL("ro - 0.04"),
     cyl(0.0065, "hr + e * 0.5 - 0.02 + e * (i % 3 - 1) / 3", ["(ro - 0.04) * cos(a)", "(floor(i / 3) + 1) * e", "-(ro - 0.04) * sin(a)"], "metal", NEAR, let=dict(a="dirn * ((floor(i / 3) + (i % 3 + 0.5) / 3) * da + a0)"), count="fill == 0 ? (steps - 1) * 3 : 0", hide="top bottom"), cyl(0.0065, "hr + e * 0.5 - 0.02", ["(ri + 0.04) * cos(a)", "(i + 1) * e", "-(ri + 0.04) * sin(a)"], "metal", NEAR, let=dict(a="dirn * ((i + 0.5) * da + a0)"), count="fill == 0 ? steps - 1 : 0", hide="top bottom"),
     {**wall_strip("ro - 0.04", "e + 0.1", "e + hr - 0.02", "glass", thick=0.012), "when": "fill == 1"}, {**wall_strip("ri + 0.04", "e + 0.1", "e + hr - 0.02", "glass", thick=0.012), "when": "fill == 1"}],
    dict(steps="max(5, ceil(h / 0.18 - 0.001))", e="h / steps", dirn="side == 0 ? 1 : -1", ro="ri + w", da="max(sweep_a / (steps - 1), 0.24 / (ri + min(0.55, w / 2)) * 57.3)", dw="da + 1.2", a0="-90 - da / 2", hr="0.92", ae="dirn * ((steps - 1) * da + a0)", fe="dirn > 0 ? ae + 180 : ae"), loose=True, over=0.05, clear=dict(front=1.2),
    anchors=[anchor("bottom", "walk", [0, 0, "ri + w / 2"], "dirn * 90"), anchor("top", "walk", ["(ri + w / 2) * cos(ae) + 0.4 * sin(fe)", "h", "-(ri + w / 2) * sin(ae) + 0.4 * cos(fe)"], "fe")], facts=[fact("steps", "Degraus", "Steps", "steps"), fact("rise", "Espelho", "Riser", "e", "m"), fact("going", "Piso a 55 cm da borda interna", "Going 55 cm from the inside", "(ri + min(0.55, w / 2)) * da * 0.01745", "m")])

if __name__ == "__main__":
    sys.modules["stairs"] = sys.modules["__main__"]
    import stairs2

    save(stair_l, stair_u, spiral, helical, *stairs2.MORE)
