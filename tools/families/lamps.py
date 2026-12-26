"""city.lamps: street and square lamps, floodlights, and the poles and wires that feed them. Usage: python tools/families/lamps.py
The street runs along x in front of a post (+z), so arms reach forward and wires run from left to right."""
from facade import DIGIT
from parts import *

M = "Market sizes: "
H = lambda d, lo, hi, pt="Altura", en="Height": length("h", pt, en, d, lo, hi, "y")
LUMENS = lambda d, lo, hi, pt="Força da luz", en="Brightness", when=None: number("lumens", pt, en, "number", "lm", d, lo, hi, 100, when=when)
KELVIN = lambda d=4000, when=None: number("kelvin", "Temperatura da luz", "Colour temperature", "number", "K", d, 2000, 6500, 100, when=when)
SHELL = lambda d="graphite", pt="Luminária", en="Lamp head", when=None: stuff("shell", pt, en, d, "metal paint", when)
LIT, TONE = ["lamp_sodium", "lamp_strip", "lamp_cool"], "kelvin < 2600 ? 0 : kelvin < 4600 ? 1 : 2"  # what glows takes the colour nearest to the light's own
watts = lambda n="1", when=None: fact("watt", "Consumo com LED (130 lm por watt)", "LED power (130 lm per watt)", f"lumens * ({n}) / 130", "W", **({"when": when} if when else {}))
spacing = lambda y="h", k=3.5: fact("spacing", "Distância sugerida entre postes", "Suggested distance between posts", f"({y}) * {k}", "m")
feed = lambda x=0, z=0: anchor("feed", "power", [x, 0.05, z], 180)


class Aim:
    """n equal things that look somewhere. Thing k has its pivot `at`, turned `yaw` degrees from the front (+z) towards +x and `tilt` upwards;
    its pieces are placed by (side, up, out) from the pivot, each by its own middle. `times`: how many of a piece each thing has (q tells them apart)."""

    def __init__(self, at, yaw="0", tilt="0", n="1", let=None, **more):
        self.at, self.n, self.let, self.more = at, n, dict(let or {}, yw=yaw, tl=tilt, ca="cos(yw)", sa="sin(yw)", ct="cos(tl)", st="sin(tl)"), more

    def spot(self, side=0, up=0, out=0):
        t = lambda *f: "" if any(str(q) in ("0", "0.0") for q in f) else " * ".join(f"({q})" for q in f)
        s = lambda *f: " + ".join(f"({q})" if "?" in str(q) else str(q) for q in f if q not in ("", 0, "0"))
        ahead = s(t(out, "ct"), t(f"-({up})" if str(up) != "0" else 0, "st"))
        return [s(self.at[0], t(ahead, "sa") if ahead else "", t(side, "ca")) or "0", s(self.at[1], t(out, "st"), t(up, "ct")) or "0", s(self.at[2], t(ahead, "ca") if ahead else "", t(f"-({side})" if str(side) != "0" else 0, "sa")) or "0"]

    def put(self, make, args, spot, m, lv, turn, times=1, foot=None, **k):
        at = self.spot(*spot)
        if foot is not None:
            at[1] = f"{at[1]} - ({foot}) / 2"
        many = times != 1 or self.n != "1"
        own = {"k": "i" if times == 1 else f"floor(i / ({times}))", **({"q": f"i % ({times})"} if times != 1 else {})} if many else {}
        when = " && ".join(f"({w})" for w in (self.more.get("when"), k.pop("when", None)) if w) or None
        return part(make, m, lv, at, let={**own, **self.let, **k.pop("let", {})}, count=(f"({self.n}) * ({times})" if times != 1 else self.n) if many else None, turn=[f"{turn} - tl" if turn else "-tl", "yw", 0], when=when, **{**{a: b for a, b in self.more.items() if a != "when"}, **k, **args})

    box = lambda s, w, h, d, side, up, out, m, lv=MID, **k: s.put("box", dict(size=[w, h, d]), (side, up, out), m, lv, 0, foot=h, **k)
    puff = lambda s, w, h, d, side, up, out, m, lv=MID, **k: s.put("puff", dict(size=[w, h, d]), (side, up, out), m, lv, 0, foot=h, **k)
    drum = lambda s, r, long, side, up, out, m, lv=MID, top=None, **k: s.put("cyl", dict(size=[r, long, r if top is None else top]), (side, up, out), m, lv, 90, foot=long, **k)  # a cylinder that points forward
    post = lambda s, r, h, side, up, out, m, lv=MID, top=None, **k: s.put("cyl", dict(size=[r, h, r if top is None else top]), (side, up, out), m, lv, 0, foot=h, **k)
    face = lambda s, deep, points, side, up, out, m, lv=MID, **k: s.put("prism", dict(size=[deep], points=points), (side, up, out), m, lv, 0, **k)  # an outline (side, up) that looks forward
    slab = lambda s, h, points, side, up, out, m, lv=MID, **k: s.put("prism", dict(size=[h], points=points), (side, up, out), m, lv, -90, **k)  # an outline (side, -out) lying flat
    ring = lambda s, points, side, up, out, m, lv=MID, **k: s.put("lathe", dict(points=points), (side, up, out), m, lv, 90, **k)  # turned about the way it looks
    bowl = lambda s, points, side, up, out, m, lv=MID, **k: s.put("lathe", dict(points=points), (side, up, out), m, lv, 0, **k)
    line = lambda s, r, path, side, up, out, m, lv=NEAR, **k: s.put("tube", dict(radius=r, path=[[x, 0, f"-({y})"] for x, y in path], section="flat", thick=0.0016), (side, up, out), m, lv, 90, **k)  # a flat stroke through points (side, up)
    rod = lambda s, r, path, m, lv=MID, at=(0, 0, 0), **k: s.put("tube", dict(radius=r, path=path), at, m, lv, 0, **k)


# ------------------------------------------------------------------ what lamps share
def foot(z="0", s=0.36, r="r0", m="metal", x="0", door=None):
    """The concrete block, the plate with its bolts and gussets, and the inspection door of a steel pole (`door`: when it has one)."""
    c = s / 2 - 0.045
    return [box(s + 0.14, 0.06, s + 0.14, [x, 0, z], "concrete_fair", ALL, round=0.012, hide="bottom"), box(s, 0.018, s, [x, 0.06, z], m, MID, round=0.003), cyl(0.011, 0.05, [v(x, f"{sx} * {c}"), 0.078, v(z, f"{sz} * {c}")], "galvanised", NEAR, count=4), cyl(0.02, 0.016, [v(x, f"{sx} * {c}"), 0.078, v(z, f"{sz} * {c}")], "galvanised", NEAR, count=4),
            prism(0.01, [[0, 0], [s / 2 - 0.02, 0], [f"{r} * 0.9", 0.16], [0, 0.16]], [x, 0.078, z], m, NEAR, count=4, turn=[0, "i * 90", 0]), box(0.085, 0.34, 0.03, [x, 0.52, v(z, r, "-0.012")], m, MID, round=0.004, when=door), box(0.071, 0.326, 0.002, [x, 0.527, v(z, r, "0.0035")], m, NEAR, round=0.001, when=door), cyl(0.009, 0.006, [x, 0.8, v(z, r, "0.004")], "steel", NEAR, turn=[90, 0, 0], when=door)]


def led_head(a, m="shell"):
    """A flat LED head 62 cm long: body with fins and driver, three LED modules underneath, the photocell on top."""
    plan = lambda e: [[-0.15 + e, -0.62 + e, 0.05], [0.15 - e, -0.62 + e, 0.05], [0.15 - e, -0.21, 0.04], [0.055, -0.06, 0.02], [-0.055, -0.06, 0.02], [-0.15 + e, -0.21, 0.04]]
    return [a.drum(0.04, 0.16, 0, 0, 0.02, m), a.slab(0.046, plan(0), 0, 0, 0, m, ALL, round=0.008), a.slab(0.016, plan(0.03), 0, 0.03, 0, m, NEAR, round=0.005), a.box(0.007, 0.022, 0.26, "-0.09 + 0.03 * q", 0.047, 0.42, m, NEAR, times=7, round=0.0015), a.box(0.15, 0.03, 0.13, 0, 0.052, 0.19, m, NEAR, round=0.008),
            a.box(0.235, 0.008, 0.108, 0, -0.026, "0.29 + 0.118 * q", LIT, MID, times=3, pick=TONE, round=0.002), a.box(0.24, 0.006, 0.34, 0, -0.025, 0.41, LIT, FAR, pick=TONE), a.post(0.034, 0.012, 0, 0.07, 0.19, "plastic_black", NEAR), a.post(0.031, 0.04, 0, 0.095, 0.19, "plastic_blue", MID, round=0.008)]


def cobra_head(a, m="shell"):
    """The older head: a rounded shell with a drop-shaped glass bowl."""
    return [a.drum(0.042, 0.2, 0, 0, 0.04, m), a.puff(0.28, 0.15, 0.6, 0, 0.012, 0.37, m, ALL, round=0.066, crown=0.03), a.puff(0.235, 0.13, 0.36, 0, -0.045, 0.44, LIT, ALL, pick=TONE, round=0.062, crown=0.035), a.box(0.262, 0.012, 0.39, 0, -0.03, 0.44, "steel_brushed", NEAR, round=0.005), a.box(0.03, 0.03, 0.014, 0, -0.032, 0.638, "steel_brushed", NEAR, round=0.003), a.post(0.034, 0.012, 0, 0.088, 0.2, "plastic_black", NEAR), a.post(0.031, 0.04, 0, 0.113, 0.2, "plastic_blue", MID, round=0.008)]


HEAD = lambda d="led", when=None: choice("head", "Luminária", "Lamp head", d, ("led", "LED", "LED"), ("bowl", "Sódio, com bojo", "Sodium, with a bowl"), when=when)
heads = lambda a, m="shell": [on("head == 0", led_head(a, m)), on("head == 1", cobra_head(a, m))]

# ------------------------------------------------------------------ street lamps
street = recipe("street_lamp", "Street lamp", M + "tapered steel pole of 6 to 12 m, arm of 1 to 3 m, LED luminaire of 60 to 250 W or sodium of 100 to 400 W, poles spaced 3 to 4 times their height", ["0.5", "h", "deep"],
    [H(9, 6, 12), choice("style", "Braço", "Arm", "curved", ("curved", "Curvo", "Curved"), ("straight", "Reto inclinado", "Straight"), ("top", "Sem braço", "Post top")), length("arm", "Avanço do braço", "Arm reach", 1.8, 0.8, 3.2, "z", when="style < 2"), HEAD(), LUMENS(14000, 3000, 40000), KELVIN(4000), METAL("galvanised", "Poste", "Post"), SHELL()],
    [foot("zp"), cyl("r0", "hp - 0.078", [0, 0.078, "zp"], "metal", ALL, top="r1"), tube(0.03, [[0, "hp - 0.06", 0], [0, "yk", 0], [0, "ye", "reach"]], [0, 0, "zp"], "metal", ALL, bend="style == 0 ? min(reach * 0.85, 1.5) : 0.07", when="style != 1"), lathe([["r1 + 0.004", 0], ["r1 + 0.012", 0.01], [0.034, 0.07], [0.03, 0.07]], [0, "hp - 0.03", "zp"], "metal", MID, when="style != 1"),
     on("style == 1", [tube(0.028, [[0, "yk", "r1 * 0.6"], [0, "ye", "reach"]], [0, 0, "zp"], "metal", ALL), cyl("r1 + 0.012", 0.2, [0, "yk - 0.13", "zp"], "metal", MID, round=0.004), cyl("r1 + 0.008", 0.012, [0, "hp - 0.002", "zp"], "metal", MID, round=0.004), tube(0.009, [[0, "yk - 0.55", "r1"], [0, "yk + reach * 0.5 * tan(tl) - 0.025", "reach * 0.5"]], [0, 0, "zp"], "metal", MID), cyl("r1 + 0.012", 0.06, [0, "yk - 0.58", "zp"], "metal", NEAR, round=0.003)]),
     heads(Aim([0, "ye", "zp + reach"], tilt="tl"))],
    dict(reach="style == 2 ? 0.1 : arm", deep="0.25 + reach + 0.7", zp="0.25 - deep / 2", r0="clamp(h * 0.0098, 0.06, 0.11)", r1="0.042", tl="style == 0 ? 8 : style == 1 ? 12 : 3", ye="h - 0.12 - 0.62 * sin(tl)", yk="ye - reach * tan(tl)", hp="style == 0 ? yk - min(reach * 0.85, 1.5) - 0.12 : style == 1 ? yk + 0.14 : yk - 0.12"),
    fixed="x", loose=True, over=0.05, lights=[dict(at=[0, "ye - 0.2", "zp + reach + 0.4"], lumens="lumens", kelvin="kelvin", cone=140)], anchors=[feed(0, "zp"), anchor("door", "hand", [0, 0.7, "zp + 0.12"], 180)], facts=[spacing(), watts()])

ARM = dict(down="i == 1 && low", ak="arm * (down ? 0.62 : 1)", yk="down ? h * 0.6 : ya")  # the rear arm may be lower and shorter
double = recipe("street_lamp_double", "Double street lamp", M + "median pole of 8 to 14 m with two arms of 1 to 3 m; on the pavement side, the second luminaire sits at about 60% of the height", ["0.5", "h", "2 * (arm + 0.7)"],
    [H(10, 7, 14), choice("style", "Braços", "Arms", "vee", ("vee", "Em V", "V-shaped"), ("curved", "Curvos", "Curved"), ("cross", "Travessa com tirantes", "Crossbar with ties")), length("arm", "Avanço dos braços", "Arm reach", 1.7, 0.8, 3.2, "z"), switch("low", "Luminária de trás mais baixa", "Rear lamp lower down", False), HEAD(), LUMENS(16000, 3000, 40000, "Força de cada luz", "Brightness of each lamp"), KELVIN(4000), METAL("graphite", "Poste", "Post"), SHELL()],
    [foot(), cyl("r0", "hp - 0.078", [0, 0.078, 0], "metal", ALL, top="r1"),
     # each arm leaves its own collar; `s` is the way it goes
     tube(0.031, [[0, "yk - (style == 0 ? 0.05 : min(ak * 0.8, 1.2) + 0.12)", "s * rk"], [0, "yk", "s * rk"], [0, "yk + ak * tan(tl)", "s * ak"]], [0, 0, 0], "metal", ALL, let=dict(ARM, s="i == 0 ? 1 : -1", rk="style == 1 ? r1 + 0.033 : 0.012"), count="style < 2 ? 2 : 0", bend="style == 1 ? min(ak * 0.8, 1.2) : 0.04"),
     tube(0.031, [[0, "yk", 0], [0, "yk + ak * tan(tl)", "(i == 0 ? 1 : -1) * ak"]], [0, 0, 0], "metal", ALL, let=ARM, count="style == 2 ? 2 : 0"),
     cyl("rc", 0.2, [0, "(i == 1 ? h * 0.6 : ya) - 0.13", 0], "metal", MID, let=dict(rc="style == 1 ? r1 + 0.012 : r1 + 0.014 + (i == 1 ? (r0 - r1) * 0.4 : 0)"), count="low ? 2 : 1", when="style != 1", round=0.004),
     box(0.05, 0.05, "2 * (r1 + 0.055)", [0, "yb - min(ab * 0.8, 1.2) - (i % 2 == 0 ? 0.05 : -0.2)", 0], "metal", MID, let=dict(yb="i < 2 ? ya : h * 0.6", ab="i < 2 ? arm : arm * 0.62"), count="style == 1 ? 2 + 2 * low : 0", round=0.005),
     tube(0.008, [[0, "hp - 0.05", "s * 0.02"], [0, "ya + ak * 0.72 * tan(tl) + 0.03", "s * ak * 0.72"]], [0, 0, 0], "metal", MID, let=dict(s="i == 0 ? 1 : -1", ak="arm"), count="style == 2 ? (low ? 1 : 2) : 0"), lathe([["r1 + 0.006", 0], ["r1 + 0.006", 0.014], [0.012, 0.035], [0.02, 0.06, 0.008], [0, 0.085]], [0, "hp - 0.004", 0], "metal", MID),
     heads(Aim([0, "yk + ak * tan(tl)", "(k == 0 ? 1 : -1) * ak"], yaw="k * 180", tilt="tl", n="2", let={a: b.replace("i ==", "k ==") for a, b in ARM.items()}))],
    dict(r0="clamp(h * 0.0105, 0.075, 0.13)", r1="0.05", tl="style == 0 ? 14 : style == 1 ? 7 : 2", ya="style == 2 ? h - 0.75 : h - 0.16 - (arm + 0.62) * tan(tl)", hp="style == 2 ? h - 0.081 : ya + 0.12"),
    fixed="x", loose=True, over=0.05, lights=[dict(at=[0, "(i == 1 && low ? h * 0.6 : ya) - 0.05", "(i == 0 ? 1 : -1) * (arm * (i == 1 && low ? 0.62 : 1) + 0.4)"], lumens="lumens", kelvin="kelvin", cone=140, count=2)], anchors=[feed(), anchor("door", "hand", [0, 0.7, 0.12], 180)], facts=[spacing(), watts(2)])

# ------------------------------------------------------------------ squares and paths
AROUND = dict(k="i", an="k * 360 / max(lamps, 1)")  # heads in a ring of radius ra
HX, HZ = "ra * cos(an)", "-ra * sin(an)"
plaza = recipe("plaza_lamp", "Square lamp", M + "decorative pole of 3 to 5 m, globe of 30 to 50 cm or disc of 50 to 90 cm, light of 2,700 to 4,000 K", ["wide", "h", "wide"],
    [H(3.8, 2.5, 5.5), choice("form", "Luminária", "Lamp head", "globe", ("globe", "Globo", "Globe"), ("drum", "Cilindro", "Cylinder"), ("disc", "Disco", "Disc")), count("lamps", "Quantidade de luminárias", "Number of heads", 3, 1, 4), length("size", "Diâmetro da luminária", "Head diameter", 0.4, 0.25, 0.9), length("w", "Abertura dos braços", "Spread of the arms", 1.3, 0.7, 2.6, "r", when="lamps > 1"), LUMENS(4000, 800, 12000, "Força de cada luz", "Brightness of each lamp"), KELVIN(3000), METAL("graphite", "Poste e braços", "Post and arms")],
    [box(0.44, 0.06, 0.44, [0, 0, 0], "concrete_fair", ALL, round=0.012, hide="bottom"), cyl("r0 + 0.02", 0.6, [0, 0.06, 0], "metal", ALL, round=0.006), lathe([[0.15, 0], [0.15, 0.014, 0.004], [0.09, 0.03, 0.02], ["r0 + 0.018", 0.09]], [0, 0.06, 0], "metal", MID), cyl(0.012, 0.022, [f"{sx} * 0.09", 0.075, f"{sz} * 0.09"], "galvanised", NEAR, count=4), box(0.06, 0.24, 0.02, [0, 0.28, "r0 + 0.012"], "metal", NEAR, round=0.003), cyl("r0", "top - 0.62", [0, 0.62, 0], "metal", ALL, top="r0 * 0.72"),
     on("lamps > 1", [tube(0.019, [["r0 * 0.5", 0, 0], ["ra", 0, 0], ["ra", 0.13, 0]], [0, "stand - 0.13", 0], "metal", ALL, bend=0.1, turn=[0, "i * 360 / lamps", 0], count="lamps"), lathe([["r0 * 0.72", 0], ["r0 * 0.72 + 0.014", 0.01, 0.004], ["r0 * 0.72 + 0.014", 0.09, 0.004], ["r0 * 0.72 - 0.004", 0.1], [0.012, 0.13], [0.026, 0.155, 0, 0.012], [0, 0.19]], [0, "stand - 0.175", 0], "metal", MID)]),
     lathe([[0.02, 0], ["cup", 0.04, 0.012], ["cup", 0.062, 0.005], ["cup - 0.014", 0.066]], [HX, "stand - 0.006", HZ], "metal", MID, let=AROUND, count="lamps", when="form < 2"),
     ball("size / 2", [HX, "stand + 0.045 + size / 2", HZ], "globe_opal", ALL, let=AROUND, count="form == 0 ? lamps : 0"),
     on("form == 1", [cyl("size * 0.43", "hh - 0.08", [HX, "stand + 0.05", HZ], "globe_opal", ALL, let=AROUND, count="lamps"), cyl("size / 2", 0.036, [HX, "h - 0.036", HZ], "metal", ALL, let=AROUND, count="lamps", round=0.008), cyl("size / 2", 0.022, [HX, "stand + 0.034", HZ], "metal", MID, let=AROUND, count="lamps", round=0.005), bar(0.005, [[0, 0, 0], [0, "hh - 0.085", 0]], [f"{HX} + size * 0.466 * cos(q * 60)", "stand + 0.052", f"{HZ} + size * 0.466 * sin(q * 60)"], "metal", NEAR, let=dict(k="floor(i / 6)", q="i % 6", an="k * 360 / lamps"), count="lamps * 6")]),
     on("form == 2", [lathe([["size / 2 - 0.012", 0.03], ["size / 2", 0.034, 0.003], ["size / 2", 0.052, 0.006], ["size * 0.2", 0.125, 0, 0.012], [0, 0.145], [0, 0.12], ["size / 2 - 0.03", 0.04], ["size / 2 - 0.012", 0.03]], [HX, "h - 0.145", HZ], "metal", ALL, let=AROUND, count="lamps"), lathe([["size / 2 - 0.02", 0.022], ["size / 2 - 0.02", 0.034], ["size * 0.13", 0.034], ["size * 0.13", 0.022], ["size / 2 - 0.02", 0.022]], [HX, "h - 0.145", HZ], LIT, ALL, let=AROUND, count="lamps", pick=TONE), cyl(0.024, "hh - 0.04", [HX, "stand - 0.01", HZ], "metal", ALL, let=AROUND, count="lamps")])],
    dict(r0="clamp(h * 0.014, 0.038, 0.062)", hh="form == 0 ? size + 0.045 : form == 1 ? size * 1.15 + 0.08 : 0.32", stand="h - hh", ra="lamps == 1 ? 0 : max((w - size) / 2, size * 0.56 / sin(180 / max(lamps, 2)))", wide="lamps == 1 ? max(size, 0.44) : 2 * ra + size", top="lamps == 1 ? stand : stand - 0.09", cup="size * 0.2"),
    loose=True, lights=[dict(at=["ra * cos(i * 360 / lamps)", "form == 2 ? h - 0.2 : stand - 0.12", "-ra * sin(i * 360 / lamps)"], lumens="lumens", kelvin="kelvin", count="lamps")], anchors=[feed()], facts=[spacing(k=4), watts("lamps")])

LANTERN = dict(mid="k >= ring_", an="k * 360 / max(ring_, 1)", lx="mid ? 0 : ra * cos(an)", lz="mid ? 0 : -ra * sin(an)", ly="mid ? h - lh : h - lh - drop")
EACH = lambda q=1: dict(let=dict(k="i" if q == 1 else f"floor(i / {q})", **LANTERN), count="lamps" if q == 1 else f"lamps * {q}")
AT = lambda y, x="0", z="0": [v("lx", x), v("ly", f"size * {y}"), v("lz", z)]
sized = lambda points, by="size": [[f"{by} * {p[0]}", f"{by} * {p[1]}", *([f"{by} * {q}" if q else 0 for q in p[2:]])] for p in points]
SCROLL = [[0.05, -0.59], [0.34, -0.53], [0.6, -0.35], [0.7, -0.15], [0.6, -0.01], [0.44, 0], [0.35, -0.1], [0.4, -0.21], [0.5, -0.2]]
eased = lambda pts, cut=2: pts if cut == 0 else eased([pts[0], *[[a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t] for a, b in zip(pts, pts[1:]) for t in (0.25, 0.75)], pts[-1]], cut - 1)  # corners cut twice: a curve
historic = recipe("historic_lamp", "Historic lamp", M + "cast iron pole of 3 to 5 m, ornate base, one to five lanterns of 30 to 40 cm, light of 2,200 to 3,000 K", ["wide", "h", "ring_ == 4 ? wide : max(size * 1.12, 2 * rb + 0.14)"],
    [H(4.2, 2.8, 6.5), count("lamps", "Quantidade de lanternas", "Number of lanterns", 3, 1, 5), choice("form", "Lanterna", "Lantern", "square", ("square", "Quatro faces", "Four-sided"), ("globe", "Globo", "Globe"), ("acorn", "Bolota", "Acorn")), length("size", "Tamanho da lanterna", "Lantern size", 0.34, 0.25, 0.5), length("w", "Abertura dos braços", "Spread of the arms", 1.4, 0.9, 2.4, "r", when="lamps > 1"), LUMENS(3000, 500, 8000, "Força de cada luz", "Brightness of each lamp"), KELVIN(2700), METAL("iron_black", "Ferro fundido", "Cast iron"), stuff("stone", "Pedestal", "Pedestal", "granite_grey", "stone")],
    [box("2 * rb + 0.14", 0.1, "2 * rb + 0.14", [0, 0, 0], "stone", ALL, round=0.015, hide="bottom"),
     lathe([["rb", 0], ["rb", 0.05, 0.008], ["rb * 0.9", 0.07, 0.006], ["rb * 0.9", "bh * 0.16", 0.006], ["rb * 0.98", "bh * 0.18", 0, 0.008], ["rb * 0.98", "bh * 0.24"], ["rb * 0.62", "bh * 0.34", 0, "-rb * 0.06"], ["rb * 0.7", "bh * 0.62", 0, "rb * 0.05"], ["rb * 0.46", "bh * 0.8", 0, "-rb * 0.03"], ["rb * 0.62", "bh * 0.84", 0, 0.006], ["rb * 0.62", "bh * 0.89"], ["rc + 0.006", "bh * 0.97"], ["rc - 0.004", "bh"]], [0, 0.1, 0], "metal", ALL),
     cyl("rc", "top - bh - 0.08", [0, "bh + 0.08", 0], "metal", ALL, top="rc * 0.72"), bar(0.0055, [["rc", "bh + 0.12", 0], ["rc * 0.88", "bh + 0.12 + (top - bh) * 0.44", 0]], [0, 0, 0], "metal", NEAR, count=8, turn=[0, "i * 45", 0]),
     lathe([["rr - 0.004", 0], ["rr + 0.012", 0.012, 0, 0.005], ["rr + 0.012", 0.03], ["rr + 0.022", 0.036, 0, 0.007], ["rr + 0.022", 0.056], ["rr + 0.01", 0.064], ["rr - 0.004", 0.085]], [0, "bh + 0.1 + (top - bh) * (i == 0 ? 0.46 : 0.98) - (i == 0 ? 0 : 0.2)", 0], "metal", MID, let=dict(rr="rc * (i == 0 ? 0.87 : 0.74)"), count=2),
     on("ring_ > 0", [tube(0.017, [["rc * 0.4", "arm_", 0], ["ra", "arm_", 0], ["ra", "h - lh - drop + 0.01", 0]], [0, 0, 0], "metal", ALL, bend=0.07, count="ring_", turn=[0, "i * 360 / ring_", 0]), [tube(0.0095, [[f"ra * {p[0]}", f"arm_ - 0.026 + ra * {p[1]:.3f}", 0] for p in points], [0, 0, 0], "metal", lv, count="ring_", turn=[0, "i * 360 / ring_", 0]) for lv, points in ((NEAR, eased(SCROLL)), ([1, 1], SCROLL))]]),
     lathe([["rc * 0.72 - 0.004", 0], ["rc * 0.72 + 0.012", 0.012, 0.004], ["rc * 0.72 + 0.012", 0.03, 0.004], [0.016, 0.05], [0.03, 0.085, 0, 0.012], [0.008, 0.13], [0, 0.17]], [0, "top - 0.01", 0], "metal", MID, when="lamps % 2 == 0"),
     lathe(sized([[0.09, 0], [0.12, 0.02], [0.08, 0.06], [0.27, 0.13], [0.3, 0.15], [0.3, 0.17], [0.0, 0.17]]), AT(0), "metal", MID, **EACH()),
     on("form == 0", [box("size * 0.64", "size * 0.05", "size * 0.64", AT(0.13), "metal", MID, round="size * 0.012", **EACH()), box("size * 0.92", "size", "size * 0.92", AT(0.17), "globe_opal", ALL, taper=0.62, hide="top bottom", **EACH()), bar("size * 0.022", [["size * 0.29 * sx_", 0, "size * 0.29 * sz_"], ["size * 0.465 * sx_", "size", "size * 0.465 * sz_"]], AT(0.17), "metal", MID, **{**EACH(4), "let": {**EACH(4)["let"], "sx_": sx, "sz_": "i % 4 < 2 ? -1 : 1"}}), box("size * 1.12", "size * 0.05", "size * 1.12", AT(1.17), "metal", ALL, round="size * 0.012", **EACH()), box("size * 1.02", "size * 0.36", "size * 1.02", AT(1.22), "metal", ALL, taper=0.3, turn=[180, 0, 0], **EACH()), box("size * 0.36", "size * 0.05", "size * 0.36", AT(1.58), "metal", MID, round="size * 0.012", **EACH())]),
     ball("size * 0.5", AT(0.65), "globe_opal", ALL, when="form == 1", **EACH()), lathe(sized([[0.22, 0], [0.25, 0.02], [0.2, 0.06], [0, 0.08]]), AT(1.07), "metal", MID, when="form == 1", **EACH()),
     lathe(sized([[0.28, 0.17], [0.5, 0.52, 0, 0.05], [0.47, 0.78, 0, 0.02]]), AT(0), "globe_opal", ALL, when="form == 2", **EACH()), lathe(sized([[0.45, 0.76], [0.52, 0.77], [0.52, 0.83], [0.49, 0.85], [0.3, 1.14, 0, 0.05], [0, 1.26, 0, 0.03]]), AT(0), "metal", ALL, when="form == 2", **EACH()),
     lathe(sized([[0.08, 0], [0.04, 0.05], [0.09, 0.13, 0, 0.03], [0.03, 0.2], [0, 0.3]]), AT("(form == 0 ? 1.61 : form == 1 ? 1.12 : 1.24)"), "metal", MID, **EACH())],
    dict(ring_="lamps - lamps % 2", lh="size * (form == 0 ? 1.91 : form == 1 ? 1.42 : 1.54)", drop="lamps % 2 && ring_ > 0 ? lh * 0.55 : 0", ra="max((w - size * 1.12) / 2, size * 1.16)", rb="clamp(h * 0.042, 0.12, 0.2)", wide="lamps == 1 ? max(size * 1.12, 2 * rb + 0.14) : 2 * ra + size * 1.12", bh="clamp(h * 0.21, 0.6, 1.1)", rc="clamp(h * 0.0125, 0.045, 0.07)", arm_="h - lh - drop - 0.11", top="lamps % 2 ? h - lh + 0.01 : arm_ + 0.05"),
    loose=True, over=0.03, lights=[dict(at=["i >= ring_ ? 0 : ra * cos(i * 360 / max(ring_, 1))", "h - lh * 1.02 - (i >= ring_ ? 0 : drop)", "i >= ring_ ? 0 : -ra * sin(i * 360 / max(ring_, 1))"], lumens="lumens", kelvin="kelvin", count="min(lamps, 4)")], anchors=[feed()], facts=[watts("lamps")])

# a bicycle, for the plate: wheels of radius 0.21 at x = -0.27 and 0.27, one unit wide
BIKE = [[[-0.27, 0.0], [-0.12, 0.27], [0.17, 0.27], [0.02, 0.0], [-0.27, 0.0]], [[-0.15, 0.34], [0.02, 0.0]], [[0.27, 0.0], [0.15, 0.4], [0.24, 0.42]], [[-0.22, 0.35], [-0.08, 0.35]]]


def bicycle(a, s, up, out, m, lv=NEAR):
    """A white bicycle on a plate, s wide; `up` is the height of its hubs."""
    return [a.ring([[f"{s} * 0.18", 0], [f"{s} * 0.215", 0], [f"{s} * 0.215", 0.0015], [f"{s} * 0.18", 0.0015], [f"{s} * 0.18", 0]], f"{s} * (q == 0 ? -0.27 : 0.27)", up, out, m, lv, times=2), *[a.line(f"{s} * 0.018", [[f"{s} * {x}", f"{s} * {y}"] for x, y in path], 0, up, v(out, 0.0008), m, lv) for path in BIKE]]


PLATE = Aim(["0.034 * (k == 0 ? 1 : -1)", "min(2.3, h - 0.75)", "zp"], yaw="k == 0 ? 90 : -90", n="2", when="plate")
bike = recipe("bike_lamp", "Bike path lamp", M + "low pole of 3.50 to 5 m, cool glare-free light of 2,000 to 6,000 lm, reflective band near the ground, 20 to 25 m between poles", [0.36, "h", "deep"],
    [H(4.2, 3, 6), choice("sides", "Braço", "Arm", "one", ("one", "Um lado", "One side"), ("two", "Dois lados", "Both sides")), length("arm", "Avanço do braço", "Arm reach", 0.9, 0.5, 1.6, "z"), switch("plate", "Placa de bicicleta", "Bicycle plate", True), switch("band", "Faixas refletivas", "Reflective bands", True), LUMENS(4000, 1000, 10000), KELVIN(4000), METAL("graphite", "Poste", "Post")],
    [box(0.36, 0.05, 0.36, [0, 0, "zp"], "concrete_fair", ALL, round=0.012, hide="bottom"), box(0.24, 0.014, 0.24, [0, 0.05, "zp"], "metal", MID, round=0.003), cyl(0.012, 0.022, [f"{sx} * 0.092", 0.064, f"zp + {sz} * 0.092"], "galvanised", NEAR, count=4), box(0.05, 0.22, 0.006, [0, 0.36, "zp + 0.036"], "metal", NEAR, round=0.002),
     bar(0.034, [[0, 0.06, 0], [0, "h - 0.034", 0], [0, "h - 0.034", "arm - 0.02"]], [0, 0, "zp"], "metal", ALL, bend=0.12), bar(0.034, [[0, "h - 0.034", 0], [0, "h - 0.034", "-arm + 0.02"]], [0, 0, "zp"], "metal", ALL, when="sides == 1"),
     box(0.15, 0.03, "arm * 0.62", [0, "h - 0.083", "zp + (i == 0 ? 1 : -1) * arm * 0.68"], "metal", ALL, count="sides + 1", round=0.008), box(0.12, 0.006, "arm * 0.56", [0, "h - 0.087", "zp + (i == 0 ? 1 : -1) * arm * 0.68"], LIT, ALL, count="sides + 1", pick=TONE),
     box(0.0705, 0.1, 0.0705, [0, "0.75 + 0.2 * i", "zp"], ["sign_white", "sign_blue"], MID, count="band ? 3 : 0", pick="i % 2"),
     PLATE.box(0.3, 0.3, 0.003, 0, 0, 0.012, "sign_blue", ALL, round=0.001), PLATE.box(0.27, 0.27, 0.001, 0, 0, 0.0145, "sign_white", MID), PLATE.box(0.256, 0.256, 0.001, 0, 0, 0.0158, "sign_blue", MID), bicycle(PLATE, "0.24", "-0.03", "0.0165", "sign_white", MID), box(0.092, 0.03, 0.05, [0, "min(2.3, h - 0.75) + (i == 0 ? 0.08 : -0.11)", "zp"], "galvanised", NEAR, count="plate ? 2 : 0", round=0.002)],
    dict(deep="sides == 1 ? 2 * arm : arm + 0.18", zp="sides == 1 ? 0 : 0.18 - deep / 2"),
    fixed="x", loose=True, lights=[dict(at=[0, "h - 0.16", "zp + (i == 0 ? 1 : -1) * arm * 0.68"], lumens="lumens", kelvin="kelvin", cone=120, count="sides + 1")], anchors=[feed(0, "zp")], facts=[spacing(k=5), watts("sides + 1")])

# ------------------------------------------------------------------ floodlights
def flood(a, fw, base, m="shell", moves=None, up=-1):
    """A floodlight fw wide hung by its two sides in a bracket: the body leans with `a`, the bracket stays with `base` (the same place, not tilted) and
    goes down to its beam (`up` -1) or up to it (1)."""
    fh = f"({fw}) * 0.74"
    mv = dict(moves=moves)
    return [a.box(fw, fh, 0.05, 0, 0, 0.01, m, ALL, round=0.008, **mv), a.box(f"({fw}) * 0.5", f"({fw}) * 0.34", 0.045, 0, 0, -0.035, m, MID, round=0.008, **mv), a.box(0.006, f"({fw}) * 0.66", 0.03, f"({fw}) * (0.32 + 0.11 * floor(q / 2)) * (q % 2 == 0 ? -1 : 1)", 0, -0.028, m, NEAR, times=4, **mv), a.box(f"({fw}) - 0.03", f"{fh} - 0.03", 0.004, 0, 0, 0.0362, LIT, ALL, pick=TONE, hide="back", **mv),
            a.box(0.006, f"{fh} - 0.03", 0.006, f"({fw}) * (q - 0.5) * 0.32", 0, 0.039, m, NEAR, times=2, hide="back", **mv), a.drum(0.016, 0.02, f"(q == 0 ? -1 : 1) * (({fw}) / 2 + 0.012)", 0, 0, "steel", NEAR, times=2, **mv),
            base.box(0.006, f"{fh} / 2 + 0.075", 0.04, f"(q == 0 ? -1 : 1) * (({fw}) / 2 + 0.006)", f"{-up} * 0.01 + {up} * ({fh} / 2 + 0.065) / 2", 0, "galvanised", MID, times=2, round=0.001), base.box(f"({fw}) + 0.018", 0.006, 0.04, 0, f"{up} * ({fh} / 2 + 0.063)", 0, "galvanised", MID, round=0.001)]


FL = ["-wide / 2 + wide * (k % per + 0.5) / per", "yb - floor(k / per) * drop", "z0"]
floodlight = recipe("floodlight", "Floodlight", M + "LED floodlight of 100 to 500 W measuring 25 to 60 cm, sports court pole of 6 to 10 m, work site tripod of 1 to 5 m, tilt of 20 to 60 degrees below the horizon", ["max(max(wide, 0.5), mount * 1.8 * spread)", "h", "max(max(0.5, 2 * z0 + 0.4), mount * 2 * spread)"],
    [H(6, 1, 10), length("w", "Largura da travessa", "Crossbar width", 1.5, 0.3, 4, "x"), count("lamps", "Refletores", "Floodlights", 3, 1, 8), choice("mount", "Apoio", "Support", "pole", ("pole", "Poste", "Pole"), ("tripod", "Tripé", "Tripod")), angle("tilt", "Inclinação para baixo", "Downward tilt", 35, 0, 80), LUMENS(20000, 2000, 60000, "Força de cada luz", "Brightness of each lamp"), KELVIN(5000), METAL("galvanised", "Apoio", "Support"), SHELL("graphite", "Refletores", "Floodlights")],
    [on("mount == 0", [foot(s=0.32, door="h > 2"), cyl("r0", "h - fh_ - 0.12 - 0.078", [0, 0.078, 0], "metal", ALL, top="r1")]),
     on("mount == 1", [cyl("r0 * 0.62", "mid_ - 0.12", [0, 0.12, 0], "metal", ALL), cyl("r0 * 0.45", "h - fh_ - 0.12 - mid_", [0, "mid_", 0], "metal", ALL), cyl("r0 * 0.62 + 0.008", 0.07, [0, "mid_ - 0.06", 0], "plastic_black", MID, round=0.004), cyl("r0 * 0.62 + 0.008", 0.07, [0, "leg_", 0], "plastic_black", MID, round=0.004), tube(0.014, [["r0 * 0.6", "leg_ + 0.03", 0], ["spread", 0.018, 0]], [0, 0, 0], "metal", ALL, count=3, turn=[0, "i * 120 + 90", 0]), bar(0.008, [["r0 * 0.6", 0.16, 0], ["spread * 0.55", "leg_ * 0.45 + 0.022", 0]], [0, 0, 0], "metal", MID, count=3, turn=[0, "i * 120 + 90", 0]), box(0.05, 0.02, 0.05, ["spread * cos(i * 120 + 90)", 0, "-spread * sin(i * 120 + 90)"], "rubber", MID, count=3, round=0.006), cyl(0.022, 0.03, ["r0 * 0.62 + 0.02", "mid_ - 0.04", 0], "plastic_black", NEAR, turn=[0, 0, 90])]),
     box("max(wide, 0.12)", 0.06, 0.06, [0, "yb - i * drop - fw * 0.37 - 0.126", "z0"], "metal", ALL, count="rows", round=0.004), box("2 * r1 + 0.05", 0.09, "z0 + 0.09", [0, "yb - i * drop - fw * 0.37 - 0.141", "z0 / 2"], "metal", MID, count="rows", round=0.005),
     flood(Aim(FL, tilt="-tilt", n="lamps"), "fw", Aim(FL, n="lamps"), moves="aim"), tube(0.006, [[0, "-fw * 0.2", -0.06], [0, "-fw * 0.42", -0.1], [0, "-fw * 0.37 - 0.1", -0.032]], FL, "rubber", NEAR, bend=0.04, let=dict(k="i"), count="lamps")],
    dict(rows="lamps > 4 && h > 2.4 ? 2 : 1", per="ceil(lamps / rows)", wide="max(w, per * 0.27)", fw="clamp(min(wide / per - 0.05, h * 0.3), 0.2, 0.55)", drop="fw * 0.74 + 0.28", fh_="fw * 0.74 + 0.01", r0="clamp(h * 0.0125, 0.045, 0.1)", r1="mount == 0 ? 0.045 : r0 * 0.45", yb="h - fw * 0.42", z0="rows > 1 ? r0 + fw * 0.4 + 0.03 : 0", leg_="clamp(h * 0.24, 0.35, 2.4)", spread="clamp(h * 0.22, 0.38, 2)", mid_="max(leg_ + 0.14, (h - fh_) * 0.55)"),
    fixed="z", loose=True, over=0.12, moving=[dict(id="aim", name=two("Inclinar", "Tilt"), kind="hinge", axis=[1, 0, 0], at=[c.replace("k", "i") for c in FL], open="min(30, 90 - tilt)", seconds=1.5, each="lamps")], lights=[dict(moves="aim", at=["-wide / 2 + wide * (i % per + 0.5) / per", "yb - floor(i / per) * drop - 0.05", "z0 + 0.3"], lumens="lumens", kelvin="kelvin", cone=100, turn=["90 - tilt", 0, 0], count="min(lamps, 4)")], anchors=[feed()], facts=[watts("lamps"), fact("total", "Luz total", "Total light", "lamps * lumens", "lm")])

CROWN = dict(moves="crown")
beam = Aim(["(ring - 0.025) * sin(yw)", "yr - fw * 0.37 - 0.066", "(ring - 0.025) * cos(yw)"], yaw="k * 360 / lamps + 180 / lamps", tilt="-tilt", n="lamps")
hang = Aim(["(ring - 0.025) * sin(yw)", "yr - fw * 0.37 - 0.066", "(ring - 0.025) * cos(yw)"], yaw="k * 360 / lamps + 180 / lamps", n="lamps")
mast = recipe("high_mast", "High mast", M + "pole of 20 to 40 m in slip-fitted sections, lowering ring with a winch at the base, 6 to 16 floodlights of 400 to 1,000 W, red obstruction light at the top", ["w", "h", "w"],
    [H(25, 15, 40), length("w", "Diâmetro da coroa", "Crown diameter", 3, 2, 5, "r"), count("lamps", "Refletores", "Floodlights", 8, 4, 16), angle("tilt", "Inclinação para baixo", "Downward tilt", 50, 20, 85), switch("beacon", "Luz de obstáculo", "Obstruction light", True), LUMENS(50000, 10000, 120000, "Força de cada luz", "Brightness of each lamp"), KELVIN(4000), METAL("galvanised", "Poste e coroa", "Mast and crown"), SHELL("graphite", "Refletores", "Floodlights")],
    [cyl("r0 + 0.36", 0.12, [0, 0, 0], "concrete_fair", ALL, round=0.015), cyl("r0 + 0.2", 0.035, [0, 0.12, 0], "metal", ALL, round=0.004), cyl(0.022, 0.09, ["(r0 + 0.14) * cos(i * 30)", 0.155, "(r0 + 0.14) * sin(i * 30)"], "galvanised", NEAR, count=12), prism(0.014, [["r0 - 0.01", 0], ["r0 + 0.17", 0], ["r0 - 0.002", 0.3]], [0, 0.155, 0], "metal", NEAR, count=12, turn=[0, "i * 30 + 15", 0]),
     cyl("lerp(r0, r1, i / 3) + 0.004 * (3 - i)", "(h - 0.9) / 3 + 0.02", [0, "0.155 + (h - 0.9) / 3 * i", 0], "metal", ALL, count=3, top="lerp(r0, r1, (i + 1) / 3) + 0.004 * (3 - i)"), box(0.24, 0.72, 0.1, [0, 0.62, "r0 * 0.985 - 0.035"], "metal", MID, round=0.008), box(0.2, 0.68, 0.004, [0, 0.64, "r0 * 0.985 + 0.0162"], "metal", NEAR, round=0.0015), cyl(0.014, 0.012, [0.07, 0.99, "r0 * 0.985 + 0.02"], "steel", NEAR, turn=[90, 0, 0]),
     # the head with its pulleys, and the crown that comes down for service
     cyl("r1 + 0.05", 0.05, [0, "h - 0.78", 0], "metal", MID, round=0.005), cyl("r1 + 0.16", 0.2, [0, "h - 0.73", 0], "metal", ALL, top="r1 + 0.1", round=0.02), cyl(0.05, 0.03, ["(r1 + 0.13) * cos(i * 120)", "h - 0.79", "(r1 + 0.13) * sin(i * 120)"], "steel", NEAR, count=3, turn=[90, 0, 0]), cyl(0.008, 0.5, [0.05, "h - 0.53", 0], "galvanised", MID, top=0.004), cyl(0.045, 0.1, [-0.04, "h - 0.53", 0], "plastic_black", MID, when="beacon", round=0.006), cyl(0.05, 0.12, [-0.04, "h - 0.43", 0], "led_red", ALL, when="beacon", round=0.02),
     lathe([["ring - 0.05", 0], ["ring", 0], ["ring", 0.08], ["ring - 0.05", 0.08], ["ring - 0.05", 0]], [0, "yr", 0], "metal", ALL, **CROWN), lathe([["r1 + 0.05", 0], ["r1 + 0.12", 0], ["r1 + 0.12", 0.14], ["r1 + 0.05", 0.14], ["r1 + 0.05", 0]], [0, "yr - 0.03", 0], "metal", ALL, **CROWN), box("ring - r1 - 0.13", 0.06, 0.05, ["(ring + r1 + 0.07) / 2 * cos(i * 60)", "yr + 0.01", "-(ring + r1 + 0.07) / 2 * sin(i * 60)"], "metal", ALL, count=6, turn=[0, "i * 60", 0], hide="left right", **CROWN),
     bar(0.004, [["ring * 0.55 * cos(i * 120)", "yr + 0.07", "ring * 0.55 * sin(i * 120)"], ["(r1 + 0.13) * cos(i * 120)", "h - 0.76", "(r1 + 0.13) * sin(i * 120)"]], [0, 0, 0], "steel", NEAR, count=3, **CROWN), [{**q, "moves": "crown"} for q in flood(beam, "fw", hang, up=1)]],
    dict(r0="clamp(h * 0.0105, 0.18, 0.42)", r1="r0 * 0.45", ring="w / 2 - 0.12", yr="h - 1.25", fw="clamp(2 * 3.1416 * ring / lamps - 0.08, 0.24, 0.5)"),
    loose=True, over=0.16, moving=[dict(id="crown", name=two("Coroa", "Crown"), kind="slide", axis=[0, 1, 0], each=1, open="-(h - 3.2)", seconds=12, say=dict(pt=["Descer", "Subir"], en=["Lower", "Raise"]))], lights=[dict(moves="crown", at=["(ring + 0.3) * sin(i * 90 + 45)", "yr - 0.5", "(ring + 0.3) * cos(i * 90 + 45)"], lumens="lumens * lamps / 4", kelvin="kelvin", cone=120, count=4)], anchors=[feed(), anchor("winch", "hand", [0, 1.0, "r0 + 0.1"], 180)], facts=[watts("lamps"), fact("lit", "Raio iluminado", "Lit radius", "h * 1.5", "m")])

# ------------------------------------------------------------------ tunnel, sun, garden
tun = Aim(["-l / 2 + step_ * (k + 0.5)", "yl", "zl"], tilt="where == 0 ? -40 : -90", n="nl")
tunnel = recipe("tunnel_light", "Tunnel light", M + "sealed luminaire of 60 cm to 1.20 m in a continuous row or every 3 to 6 m, cable tray of 15 to 20 cm, mounted between 4 and 6 m above the floor", ["l", 0.42, 0.42],
    [length("l", "Comprimento da fila", "Row length", 9, 1.5, 40, "x"), choice("where", "Fixação", "Fixing", "wall", ("wall", "Na parede", "On the wall"), ("ceiling", "No teto", "On the ceiling")), length("gap", "Distância entre luminárias", "Lamp spacing", 1.5, 1, 6, step=0.1), length("size", "Comprimento da luminária", "Lamp length", 0.9, 0.4, 1.5), LUMENS(8000, 1000, 30000, "Força de cada luz", "Brightness of each lamp"), KELVIN(5000), METAL("galvanised", "Eletrocalha", "Cable tray"), SHELL("alu_white")],
    [box("l", 0.004, 0.16, [0, "yt", "zt"], "metal", ALL, round=0.001), box("l", 0.06, 0.004, [0, "yt", f"zt + {sg} * 0.08"], "metal", ALL, count=2, round=0.001), tube(0.009, [["-l / 2", 0, 0], ["l / 2", 0, 0]], [0, "yt + 0.0135", "zt - 0.05 + 0.025 * i"], ["rubber", "plastic_black", "plastic_blue", "rubber"], MID, count=4),
     on("where == 0", [box(0.04, 0.05, 0.2, ["-l / 2 + 0.2 + (l - 0.4) * i / (ns - 1)", "yt - 0.051", -0.11], "metal", MID, count="ns", round=0.003), box(0.05, 0.16, 0.008, ["-l / 2 + 0.2 + (l - 0.4) * i / (ns - 1)", "yt - 0.11", -0.206], "metal", MID, count="ns", round=0.002)]),
     on("where == 1", [cyl(0.006, 0.2, ["-l / 2 + 0.2 + (l - 0.4) * floor(i / 2) / (ns - 1)", 0.21, f"zt + {sx} * 0.1"], "metal", MID, count="ns * 2"), box(0.04, 0.012, 0.26, ["-l / 2 + 0.2 + (l - 0.4) * i / (ns - 1)", "yt - 0.0125", "zt"], "metal", MID, count="ns", round=0.002), box(0.06, 0.01, 0.06, ["-l / 2 + 0.2 + (l - 0.4) * floor(i / 2) / (ns - 1)", 0.41, f"zt + {sx} * 0.1"], "metal", MID, count="ns * 2", round=0.002)]),
     tun.box("ls", 0.17, 0.075, 0, 0, 0, "shell", ALL, round=0.01), tun.box("ls - 0.03", 0.14, 0.005, 0, 0, 0.0385, LIT, ALL, pick=TONE, round=0.002, hide="back"), tun.box(0.012, 0.172, 0.02, "(q == 0 ? -1 : 1) * ls * 0.3", 0, 0.034, "steel_brushed", NEAR, times=2, round=0.003), tun.box("ls * 0.94", 0.012, 0.012, 0, "0.03 * (q - 1)", -0.042, "shell", NEAR, times=3),
     box(0.03, "where == 0 ? 0.03 : 0.045", "where == 0 ? 0.11 : 0.05", [f"-l / 2 + step_ * (floor(i / 2) + 0.5) + {sx} * ls * 0.3", "where == 0 ? yl - 0.03 : yt - 0.055", "where == 0 ? -0.16 : zt"], "metal", MID, count="nl * 2", round=0.002), tube(0.007, [[0, "yl + 0.04", "zl - 0.02"], [0, "yt - 0.02", "zl + 0.04"], [0, "yt + 0.05", "zt + 0.075"]], ["-l / 2 + step_ * (i + 0.5) + ls * 0.4", 0, 0], "rubber", NEAR, bend=0.03, count="where == 0 ? nl : 0")],
    dict(ls="min(size, l - 0.1)", nl="max(1, round(l / max(gap, ls + 0.06)))", step_="l / nl", nq="min(4, nl)", ns="max(2, ceil(l / 2) + 1)", yt="where == 0 ? 0.33 : 0.2", zt="where == 0 ? -0.1 : 0", yl="where == 0 ? 0.13 : 0.1", zl="where == 0 ? -0.05 : 0"),
    fixed="yz", against="outside", mount=4.5, loose=True, over=0.03, lights=[dict(at=["-l / 2 + l * (i + 0.5) / nq", 0.02, "zl + 0.12"], lumens="lumens * nl / nq", kelvin="kelvin", cone=120, count="nq")], anchors=[anchor("feed", "power", ["-l / 2", "yt", "zt"], 180)], facts=[fact("lamps", "Luminárias", "Lamps", "nl"), watts("nl")])

sun = Aim([0, "yp", "zp"], yaw="facing", tilt="90 - slope")
solar = recipe("solar_lamp", "Solar lamp", M + "pole of 4 to 8 m, panel of 60 to 200 W at 20 to 25 degrees facing north, lithium battery for two or three nights, LED luminaire of 20 to 60 W", ["bx", "h", "bz"],
    [H(5.5, 3.5, 9), length("w", "Largura do painel", "Panel width", 1.1, 0.6, 1.8, "x"), angle("slope", "Inclinação do painel", "Panel slope", 22, 5, 45), angle("facing", "Direção do painel", "Panel direction", 0, -180, 180, step=5), length("arm", "Avanço do braço", "Arm reach", 0.9, 0.3, 2, "z"), choice("pack", "Bateria", "Battery", "box", ("box", "Caixa no poste", "Box on the pole"), ("under", "Sob o painel", "Under the panel")), LUMENS(5000, 1000, 15000), KELVIN(4000), METAL("alu_white", "Poste", "Post"), SHELL(), stuff("cells", "Painel", "Panel", "solar_blue", "solar")],
    [foot("zp", s=0.32), cyl("r0", "yp - 0.1 - 0.078", [0, 0.078, "zp"], "metal", ALL, top="r1"), cyl("r1 + 0.012", 0.12, [0, "yp - 0.17", "zp"], "metal", MID, round=0.004), cyl(0.03, 0.14, [0, "yp - 0.12", "zp"], "metal", MID),
     sun.box("w", "pd", 0.035, 0, 0, 0.04, "alu_natural", ALL, round=0.003), sun.box("w - 0.04", "pd - 0.04", 0.002, 0, 0, 0.0582, "cells", ALL, hide="back"), sun.box("w - 0.04", 0.002, 0.0008, 0, "-pd / 2 + 0.02 + (pd - 0.04) * (q + 1) / 6", 0.0595, "steel", NEAR, times=5, hide="back"), sun.box(0.002, "pd - 0.04", 0.0008, "-w / 2 + 0.02 + (w - 0.04) * (q + 1) / 10", 0, 0.0595, "steel", NEAR, times=9, hide="back"), sun.box(0.04, "pd * 0.9", 0.03, "(q == 0 ? -1 : 1) * w * 0.27", 0, 0.0075, "metal", MID, times=2, round=0.003), sun.box("w * 0.62", 0.05, 0.03, 0, 0, -0.022, "metal", MID, round=0.003),
     sun.box("min(0.5, w * 0.42)", "pd * 0.5", 0.07, 0, 0, -0.06, "shell", MID, when="pack == 1", round=0.01),
     on("pack == 0", [box(0.3, 0.42, 0.2, [0, "yc - 0.21", "zp - rx - 0.115"], "shell", ALL, round=0.012), box(0.262, 0.382, 0.004, [0, "yc - 0.191", "zp - rx - 0.2162"], "shell", NEAR, round=0.0015), cyl(0.012, 0.01, [0.1, "yc - 0.005", "zp - rx - 0.222"], "steel", NEAR, turn=[90, 0, 0]), box(0.12, 0.04, "rx + 0.05", [0, "yc + (i == 0 ? -0.15 : 0.1)", "zp - rx / 2"], "galvanised", MID, count=2, round=0.003), cyl("rx + 0.006", 0.04, [0, "yc + (i == 0 ? -0.15 : 0.1)", "zp"], "galvanised", MID, count=2), tube(0.009, [[0.06, "yc + 0.2", "zp - rx - 0.1"], [0.06, "yc + 0.32", "zp - rx - 0.1"], [0.02, "yc + 0.4", "zp - rx * 0.8"], [0.012, "yp - 0.03", "zp - r1"]], [0, 0, 0], "rubber", NEAR, bend=0.05)]),
     tube(0.024, [[0, "yh - arm * 0.14", 0], [0, "yh", "arm"]], [0, 0, "zp"], "metal", ALL), cyl("ra_ + 0.012", 0.14, [0, "yh - arm * 0.14 - 0.07", "zp"], "metal", MID, round=0.004), led_head(Aim([0, "yh", "zp + arm"], tilt=8))],
    dict(pd="w * 0.66", ex="w * abs(cos(facing)) + pd * abs(sin(facing))", ez="w * abs(sin(facing)) + pd * abs(cos(facing))", bx="max(ex, 0.46)", back_="max(max(ez / 2, 0.32), 0.24)", bz="back_ + max(arm + 0.66, ez / 2)", zp="back_ - bz / 2", yp="h - 0.06 - pd / 2 * sin(slope)", r0="clamp(h * 0.0125, 0.052, 0.09)", r1="0.04", yh="yp - 0.75 - pd * 0.2", ra_="lerp(r0, r1, yh / h)", yc="min(yh - 0.75, 3.4)", rx="lerp(r0, r1, yc / h)"),
    loose=True, over=0.06, lights=[dict(at=[0, "yh - 0.2", "zp + arm + 0.4"], lumens="lumens", kelvin="kelvin", cone=140)], anchors=[anchor("door", "hand", [0, 0.7, "zp + 0.1"], 180)], facts=[fact("panel", "Potência do painel (200 W por m²)", "Panel power (200 W per m²)", "w * pd * 200", "W"), fact("nights", "Noites de reserva", "Nights in reserve", "w * pd * 200 * 4.5 / (lumens / 130 * 11)", "count"), spacing(k=4), watts()])

bollard = recipe("light_bollard", "Light bollard", M + "bollard light of 40 cm to 1.10 m by 8 to 22 cm in diameter, warm light of 200 to 1,500 lm, one every 3 to 5 m of path", ["w + 0.05", "h", "w + 0.05"],
    [H(0.9, 0.35, 1.3), length("w", "Diâmetro", "Diameter", 0.14, 0.08, 0.28, "r"), choice("form", "Formato", "Form", "louvre", ("louvre", "Aletas", "Louvres"), ("hat", "Chapéu", "Mushroom cap"), ("slot", "Quadrado com fenda", "Square with a slot")), LUMENS(500, 100, 2500), KELVIN(3000), METAL("graphite", "Corpo", "Body")],
    [cyl("w / 2 + 0.025", 0.012, [0, 0, 0], "metal", ALL, when="form < 2", round=0.003), box("w + 0.05", 0.012, "w + 0.05", [0, 0, 0], "metal", ALL, when="form == 2", round=0.003), cyl(0.006, 0.006, ["(w / 2 + 0.013) * cos(i * 90 + 45)", 0.012, "(w / 2 + 0.013) * sin(i * 90 + 45)"], "steel", NEAR, count="form < 2 ? 4 : 0"),
     on("form == 0", [cyl("w / 2", "h - 0.05 - lz", [0, 0.012, 0], "metal", ALL, round=0.003), cyl("w * 0.36", "lz + 0.02", [0, "h - 0.05 - lz", 0], LIT, ALL, pick=TONE), lathe([["w * 0.34", 0.008], ["w / 2", 0], ["w / 2", 0.004], ["w * 0.34", 0.016]], [0, "h - 0.045 - lz + lz * (i + 0.6) / nv", 0], "metal", MID, count="nv"), cyl("w / 2", 0.036, [0, "h - 0.036", 0], "metal", ALL, round=0.008), bar(0.004, [[0, 0, 0], [0, "lz + 0.02", 0]], ["w * 0.44 * cos(i * 120 + 30)", "h - 0.055 - lz", "w * 0.44 * sin(i * 120 + 30)"], "metal", MID, count=3)]),
     on("form == 1", [cyl("w * 0.3", "h - 0.13", [0, 0.012, 0], "metal", ALL, round=0.003), cyl("w * 0.34", 0.05, [0, "h - 0.118", 0], LIT, ALL, pick=TONE, round=0.004), lathe([["w / 2 + 0.018", 0], ["w / 2 + 0.024", 0.004, 0.002], ["w / 2 + 0.018", 0.014, 0, 0.01], ["w * 0.2", 0.062, 0, 0.004], [0, 0.068], [0, 0.03], ["w / 2 + 0.01", 0.004], ["w / 2 + 0.018", 0]], [0, "h - 0.068", 0], "metal", ALL)]),
     on("form == 2", [box("w", "h - 0.012 - lz - 0.05", "w", [0, 0.012, 0], "metal", ALL, round=0.004), box("w", 0.05, "w", [0, "h - 0.05", 0], "metal", ALL, round=0.004), box("w", "lz + 0.004", "w * 0.42", [0, "h - 0.052 - lz", "-w * 0.29"], "metal", ALL), box("w * 0.9", "lz + 0.002", 0.006, [0, "h - 0.051 - lz", "-w * 0.08 + 0.0045"], LIT, ALL, pick=TONE, hide="top bottom back"), box(0.006, "lz + 0.004", "w * 0.5", [f"{sg} * (w / 2 - 0.0035)", "h - 0.052 - lz", "w * 0.17"], "metal", MID, count=2)])],
    dict(lz="clamp(h * 0.24, 0.1, 0.26)", nv="max(3, round(lz / 0.034))"),
    loose=True, lights=[dict(at=[0, "h - 0.05 - lz / 2", "form == 0 ? w * 0.6 : form == 1 ? w * 0.6 : w * 0.3"], lumens="lumens", kelvin="kelvin")], anchors=[anchor("feed", "power", [0, 0.02, 0], 180)], facts=[watts()])

# ------------------------------------------------------------------ the electric grid
# The poles stand in a line along x: cross-arms go front to back and the wires pass from left to right. `y` is a height on a pole h tall;
# hx, hz: half of the pole there. A second pole (n = 2) stands at the other end of a span.
GRID = dict(b0="clamp(h * 0.036, 0.26, 0.42)", b1="0.15", a0="form == 1 ? b0 * 0.92 : clamp(h * 0.026, 0.2, 0.3)", a1="form == 1 ? 0.15 : 0.12")
hx = lambda y: f"((b0 + (b1 - b0) * ({y}) / h) / 2)"
hz = lambda y: f"((a0 + (a1 - a0) * ({y}) / h) / 2)"
FORM = choice("form", "Poste", "Pole", "dt", ("dt", "Duplo T", "Double T"), ("round", "Circular", "Round"))
SHEDS = [[0.02, 0.03], [0.07, 0.044], [0.066, 0.062], [0.036, 0.08], [0.055, 0.1], [0.02, 0.155]]


def concrete_pole(n="1", x="0"):
    """The Brazilian concrete pole: two flanges, a web with its recesses and the holes for bolts, or a plain round one. `x` may use k, the number of the pole."""
    one = lambda q=1: dict(let=dict(k="i" if q == 1 else f"floor(i / {q})", q="0" if q == 1 else f"i % {q}", sd="q * 2 - 1"), count=f"({n}) * {q}")
    ribs = "(floor(h / 0.95) - 1)"
    return [on("form == 0", [sheet(0.05, [["sd * (b0 / 2 - 0.025)", 0, "-a0 / 2"], ["sd * (b0 / 2 - 0.025)", 0, "a0 / 2"], ["sd * (b1 / 2 - 0.025)", "h", "a1 / 2"], ["sd * (b1 / 2 - 0.025)", "h", "-a1 / 2"]], [x, 0, 0], "concrete_fair", MID, **one(2)), sheet(0.05, [["-b0 / 2 + 0.04", 0, 0], ["b0 / 2 - 0.04", 0, 0], ["b1 / 2 - 0.04", "h - 0.002", 0], ["-b1 / 2 + 0.04", "h - 0.002", 0]], [x, 0, 0], "concrete_fair", MID, **one()),
                             # from afar the same three plates as boxes, for a sheet has only one face there: they stand on their heads, since a box is narrower at its foot
                             box("q == 2 ? b0 - 0.09 : 0.05", "h - 0.002", "q == 2 ? 0.05 : a0", [f"{x} + (q == 2 ? 0 : sd * ((b0 + b1) / 4 - 0.025))", 0, 0], "concrete_fair", FAR, taper="a1 / a0", turn=[180, 0, "q == 2 ? 0 : sd * atan2((b0 - b1) / 2, h)"], hide="bottom", **one(3)),
                             box("(b0 + (b1 - b0) * yb / h) - 0.09", 0.09, "(a0 + (a1 - a0) * yb / h) - 0.03", [x, "yb", 0], "concrete_fair", MID, let=dict(k=f"floor(i / {ribs})", yb=f"0.95 * (i % {ribs} + 1)"), count=f"({n}) * {ribs}", hide="left right"), box("b1 - 0.06", 0.12, "a1 - 0.004", [x, "h - 0.121", 0], "concrete_fair", MID, hide="left right", **one()),
                             box(0.006, 0.026, 0.026, [f"{x} + {hx('yb')} - 0.0008", "yb", 0], "shadow_gap", NEAR, let=dict(k="floor(i / 14)", yb="h - 0.5 - 0.2 * (i % 14) - (i % 14 > 6 ? 1.6 : 0)"), count=f"({n}) * 14", hide="left front back top bottom")]),
            cyl("b0 / 2", "h", [x, 0, 0], "concrete_fair", ALL, top="b1 / 2", when="form == 1", **one()), box(0.002, 0.07, 0.1, [f"{x} + {hx('2.6')} + 0.002", 2.6, 0], "alu_natural", NEAR, round=0.0005, **one())]


def cross_arm(y, n="1", rows="1", x="0", m="timber", pins=True, middle="w * 0.16 + 0.1", wide="w"):
    """Cross-arms w long on the pole's side, with their two braces and the pin insulators. `y`: their foot, may use a (which arm of the pole)."""
    one = lambda q=1: dict(let=dict(p=f"floor(i / {q})", a=f"p % ({rows})", k=f"floor(p / max({rows}, 1))", q=f"i % {q}", sd="q * 2 - 1", ya=y, xa=f"{x} + {hx('ya')}"), count=f"({n}) * ({rows}) * {q}")
    out = [box(0.09, 0.115, wide, ["xa + 0.045", "ya", 0], m, ALL, round=0.006, grain="z", **one()), sheet(0.006, [["xa + 0.094", "ya + 0.045", f"sd * {wide} * 0.3"], ["xa + 0.094", "ya + 0.005", f"sd * {wide} * 0.3"], ["xa + 0.026", "ya - 0.46", "sd * 0.012"], ["xa + 0.026", "ya - 0.42", "sd * 0.012"]], [0, 0, 0], "galvanised", MID, **one(2)), tube(0.015, [["xa + 0.094", "ya + 0.025", f"sd * {wide} * 0.3"], ["xa + 0.026", "ya - 0.44", "sd * 0.012"]], [0, 0, 0], "galvanised", FAR, **one(2)),
           cyl(0.016, 0.012, ["xa + 0.094", "ya + 0.055", 0], "galvanised", NEAR, turn=[0, 0, 90], **one()), box(0.06, 0.05, "2 * " + hz("ya - 0.44") + " + 0.02", ["xa - 0.012", "ya - 0.465", 0], "galvanised", MID, round=0.003, **one())]
    if pins:
        z = f"(q == 0 ? 0.1 - {wide} / 2 : q == 1 ? {middle} : {wide} / 2 - 0.1)"
        out += [cyl(0.011, 0.06, ["xa + 0.045", "ya + 0.112", z], "galvanised", MID, **one(3)), lathe(SHEDS, ["xa + 0.045", "ya + 0.122", z], "ceramic_terracotta", NEAR, **one(3)), cyl(0.05, 0.12, ["xa + 0.045", "ya + 0.15", z], "ceramic_terracotta", FROM_MID, **one(3))]
    return out


def low_rack(y, spools=5, n="1", x="0", m="ceramic_terracotta"):
    """The rack of the low voltage: a bar on the pole's street side with spools one over the other, 20 cm apart. `y`: the top one."""
    one = lambda q=1: dict(let=dict(k="i" if q == 1 else f"floor(i / {q})", q=f"i % {q}"), count=f"({n}) * {q}")
    z = hz(f"{y} - 0.8")
    return [box(0.05, 0.2 * spools, 0.008, [x, f"{y} - {0.2 * spools - 0.1}", f"{z} + 0.012"], "galvanised", MID, round=0.002, **one()), box(0.045, 0.005, 0.1, [x, f"{y} - 0.2 * floor(q / 2) + (q % 2 == 0 ? -0.045 : 0.04)", f"{z} + 0.064"], "galvanised", NEAR, **one(2 * spools)), cyl(0.036, 0.034, [x, f"{y} - 0.2 * floor(q / 2) + (q % 2 == 0 ? -0.038 : 0.004)", f"{z} + 0.075"], m, NEAR, **one(2 * spools)), cyl(0.02, 0.01, [x, f"{y} - 0.2 * q - 0.005", f"{z} + 0.075"], m, NEAR, **one(spools)), box(0.06, 0.08, 0.07, [x, f"{y} - 0.2 * q - 0.04", f"{z} + 0.075"], m, FROM_MID, **one(spools))]


ARMS = "h - 0.24 - 0.95 * a"
RACK = "(h - 1.25 - 0.95 * max(arms, 1))"
TIMBER = stuff("timber", "Cruzeta", "Cross-arm", "weathered", "wood stone")
utility = recipe("utility_pole", "Utility pole", "ABNT NBR 8451-1 (concrete poles): pole of 10 to 13 m, buried by 10% of its length plus 60 cm; market sizes: crossarm of 2.00 to 2.40 m by 9 by 11.5 cm, pin insulators, low-voltage line with five spool insulators every 20 cm", [0.7, "h + 0.1", "2 * max(w / 2 + 0.05, lamp ? reach + 0.85 : 0.3)"],
    [H(9.5, 8.5, 13, "Altura fora do chão", "Height above ground"), FORM, count("arms", "Cruzetas", "Cross-arms", 1, 0, 2), length("w", "Comprimento da cruzeta", "Cross-arm length", 2, 1.4, 2.8, "z", when="arms > 0"), switch("rack", "Rede de baixa tensão", "Low-voltage rack", True), switch("lamp", "Luminária", "Street lamp", True), length("reach", "Avanço da luminária", "Lamp reach", 1.6, 0.8, 3, when="lamp"), HEAD("bowl", when="lamp"), LUMENS(12000, 3000, 30000, when="lamp"), KELVIN(2200, when="lamp"), TIMBER],
    [concrete_pole(), cross_arm(ARMS, rows="arms"), on("rack", low_rack(RACK)),
     on("lamp", [tube(0.024, [[0, "yl - 0.35 - reach * 0.18", f"{hz('yl - 0.6')} + 0.03"], [0, "yl - reach * 0.18", f"{hz('yl - 0.6')} + 0.03"], [0, "yl", "reach"]], [0, 0, 0], "galvanised", ALL, bend=0.2), box(f"2 * {hx('yl - 0.6')} + 0.02", 0.04, f"{hz('yl - 0.6')} + 0.05", [0, "yl - reach * 0.18 - (i == 0 ? 0.33 : 0.13)", f"{hz('yl - 0.6')} / 2 + 0.03"], "galvanised", MID, count=2, round=0.003), tube(0.006, [[0.045, 0, 0.12], [0.07, 0.22, 0.15], [0.02, 0.5, 0.06]], [0, RACK, hz(RACK)], "rubber", NEAR, bend=0.1), heads(Aim([0, "yl", "reach"], tilt="8", when="lamp"), "alu_natural")])],
    dict(**GRID, yl=f"{RACK} + 0.5 + reach * 0.18"),
    fixed="x", loose=True, over=0.12, lights=[dict(at=[0, "yl - 0.25", "reach + 0.45"], lumens="lumens", kelvin="kelvin", cone=140, when="lamp")], anchors=[feed(), anchor("wires", "power", [0, RACK, f"{hz(RACK)} + 0.11"], 0)], facts=[fact("whole", "Comprimento do poste", "Whole length of the pole", "(h + 0.6) / 0.9", "m"), fact("buried", "Parte enterrada", "Buried part", "(h + 0.6) / 0.9 - h", "m"), watts(when="lamp")])

# ---- a span of wires between two poles
SPAN = [k / 16 for k in range(17)]


def wire(r, y, z, n, m, more, sag="drop", x="0"):
    """n wires along x that hang in a curve; `y`, `z` and the sag may use i. The far view keeps five points of the curve."""
    line = lambda ts: [[f"l * {t - 0.5:.4g}", f"yw - sw * {4 * t * (1 - t):.4g}" if 0 < t < 1 else "yw", 0] for t in ts]
    return [tube(r, line(ts), [x, 0, z], m, lv, let=dict(**more, yw=y, sw=sag), count=n) for ts, lv in ((SPAN, MID), (SPAN[::4], FAR))]


wires = recipe("wire_run", "Overhead wires", M + "span of 25 to 40 m between poles, sag of 1 to 3% of the span, three high wires on the crossarm, five low ones on the spool insulators and telephone cables 5 m or more above the ground", ["l + (poles ? 0.5 : 0)", "h + 0.1", "max(w, 0.6) + 0.1"],
    [length("l", "Vão entre postes", "Span", 24, 6, 45, "x"), H(9.5, 8.5, 13, "Altura dos postes", "Pole height"), length("w", "Comprimento da cruzeta", "Cross-arm length", 2, 1.4, 2.8, "z"), number("sag", "Barriga dos fios", "Sag of the wires", "ratio", "ratio", 0.02, 0.005, 0.05, 0.005), count("high", "Fios de alta", "High-voltage wires", 3, 0, 3), count("low", "Fios de baixa", "Low-voltage wires", 5, 0, 5), count("phone", "Cabos de telefonia", "Telephone cables", 4, 0, 8), count("birds", "Passarinhos", "Birds", 5, 0, 12), switch("poles", "Com os postes", "With the poles", True), {**FORM, "when": "poles"}, {**TIMBER, "when": "poles"}],
    [on("poles", [concrete_pole("2", "(k - 0.5) * l"), cross_arm("h - 0.24", n="2", x="(k - 0.5) * l"), low_rack("(h - 2.2)", n="2", x="(k - 0.5) * l")]),
     wire(0.007, "h - 0.24 + 0.28", "(i == 0 ? 0.1 - w / 2 : i == 1 ? w * 0.16 + 0.1 : w / 2 - 0.1)", "high", "alu_natural", {}, x=f"poles ? {hx('h - 0.24')} + 0.045 : 0"), wire(0.008, "h - 2.2 - 0.2 * i", "zr + 0.119", "strung", "rubber", {}, "drop * (1.05 + 0.1 * rand(i))"), wire("0.008 + 0.009 * rand(i + 20)", "h - 3.95 - 0.13 * floor(i / 2)", "zr + 0.03 + 0.09 * (i % 2)", "phone", "rubber", {}, "drop * (1.3 + 0.5 * rand(i + 9))"),
     box(0.14, 0.03, "zr + 0.16", ["(floor(i / 4) - 0.5) * l", "h - 3.965 - 0.13 * (i % 4)", "(zr + 0.16) / 2"], "galvanised", MID, count="poles ? 8 : 0", when="i % 4 < ceil(phone / 2)", round=0.003), cyl(0.07, 0.5, ["l * 0.5 - 1.3", "h - 4.07 - 0.25 - drop * 1.5 * 4 * (1.3 / l) * (1 - 1.3 / l)", "zr + 0.03"], "plastic_black", MID, when="phone > 0", turn=[0, 0, 90], round=0.02),
     # birds on the upper low wire
     on("strung > 0", [ball(0.036, ["bx", "by + 0.045", "zr + 0.119"], "leather_brown", NEAR, let=(BIRD := dict(k="i", bx="0.34 * k + 0.24 * rand(k + 40) - l * 0.3", by="h - 2.2 - drop * (1.05 + 0.1 * rand(0)) * 4 * (bx / l + 0.5) * (0.5 - bx / l) + 0.004")), count="birds"), ball(0.024, ["bx", "by + 0.09", "zr + 0.13"], "leather_brown", NEAR, let=BIRD, count="birds"), box(0.022, 0.075, 0.008, ["bx", "by - 0.03", "zr + 0.075"], "leather_brown", NEAR, let=BIRD, count="birds", turn=[28, 0, 0])])],
    dict(**GRID, strung="high + low + phone + poles > 0 ? low : 1", drop="sag * l", zr=hz("h - 3.0")),
    loose=True, over=0.1, anchors=[anchor("ends", "power", ["(i - 0.5) * l", "h - 2.2", "zr + 0.119"], "i == 0 ? -90 : 90", count=2)], facts=[fact("clear", "Altura livre no meio do vão", "Clear height at mid-span", "phone > 0 ? h - 3.95 - 0.13 * (ceil(phone / 2) - 1) - drop * 1.8 : strung > 0 ? h - 2.2 - 0.2 * (strung - 1) - drop * 1.15 : h - drop", "m"), fact("wire", "Fio no total", "Wire in all", "(high + strung + phone) * l * (1 + 8 / 3 * sag * sag)", "m")])

# ---- timber pole of a country road
rural = recipe("rural_pole", "Rural pole", M + "treated eucalyptus pole of 8 to 11 m, 18 to 26 cm at the foot, line of one wire with neutral or of three wires on a crossarm, steel guy wire with a yellow 2 m sleeve", ["guy ? out_ + 0.6 : 0.7", "h + 0.2", "phases == 1 ? w + 0.1 : lamp ? 1.8 : 0.6"],
    [H(8.5, 6, 11, "Altura fora do chão", "Height above ground"), choice("phases", "Rede", "Line", "one", ("one", "Um fio e neutro", "One wire and neutral"), ("three", "Três fios", "Three wires")), length("w", "Comprimento da cruzeta", "Cross-arm length", 2, 1.4, 2.6, "z", when="phases == 1"), switch("guy", "Estai", "Guy wire", True), length("out_", "Avanço do estai", "Guy reach", 3, 1.5, 5, "x", when="guy"), switch("lamp", "Luminária de prato", "Dish lamp", True), LUMENS(3000, 500, 8000, when="lamp"), KELVIN(2700, when="lamp"), stuff("wood", "Poste", "Pole", "weathered", "wood"), stuff("timber", "Cruzeta", "Cross-arm", "weathered", "wood", "phases == 1")],
    [cyl("b0 / 2", "h", ["xp", 0, 0], "wood", ALL, top="b1 / 2", grain="y"), cyl("b1 / 2 + 0.006", 0.05, ["xp", "h - 0.03", 0], "galvanised", MID, round=0.006), lathe([["b0 / 2 + 0.3", 0], ["b0 / 2 + 0.16", 0.05, 0, 0.02], ["b0 / 2 - 0.01", 0.09]], ["xp", 0, 0], "soil", ALL), box(0.002, 0.09, 0.12, [f"xp + {hx('2.2')} + 0.002", 2.2, 0], "alu_natural", NEAR, round=0.0005), box(0.0015, 0.05, 0.012, [f"xp + {hx('2.2')} + 0.0036", 2.22, "0.03 - 0.03 * i"], "sign_black", NEAR, count=3),
     *cross_arm("h - 0.35", rows="phases", x="xp"),
     on("phases == 0", [box(0.05, 0.34, 0.012, ["xp", "h - 0.24", "b1 / 2 + 0.008"], "galvanised", MID, round=0.002), cyl(0.013, 0.12, ["xp", "h + 0.02", "b1 / 2 + 0.03"], "galvanised", MID), box(0.04, 0.012, 0.05, ["xp", "h + 0.02", "b1 / 2 + 0.02"], "galvanised", MID), lathe(SHEDS, ["xp", "h + 0.08", "b1 / 2 + 0.03"], "ceramic_white", MID)]),
     box(0.05, 0.12, 0.008, ["xp", "h - 1.36", f"{hz('h - 1.3')} + 0.006"], "galvanised", MID, round=0.002), box(0.045, 0.005, 0.1, ["xp", "h - 1.345 + 0.085 * i", f"{hz('h - 1.3')} + 0.055"], "galvanised", NEAR, count=2), cyl(0.036, 0.034, ["xp", "h - 1.338 + 0.042 * i", f"{hz('h - 1.3')} + 0.066"], "ceramic_white", MID, count=2), cyl(0.02, 0.01, ["xp", "h - 1.305", f"{hz('h - 1.3')} + 0.066"], "ceramic_white", NEAR), tube(0.004, [[0, "h - 1.4", 0], [0, 0.05, "(b0 - b1) / 2 * (h - 1.45) / h"]], ["xp - 0.03", 0, f"{hz('h - 1.4')} + 0.001"], "copper", NEAR),
     on("guy", [tube(0.006, [["xp + b1 / 2", "yg", 0], ["xp + out_", 0.32, 0]], [0, 0, 0], "galvanised", ALL), tube(0.024, [["lerp(xp + out_, xp + b1 / 2, 0.02)", "lerp(0.32, yg, 0.02)", 0], ["lerp(xp + out_, xp + b1 / 2, ge)", "lerp(0.32, yg, ge)", 0]], [0, 0, 0], "safety_yellow", ALL), tube(0.011, [["xp + out_ + 0.1", 0.0, 0], ["xp + out_", 0.32, 0]], [0, 0, 0], "galvanised", MID), tube(0.007, [[0.03, 0, 0], [0, 0.03, 0], [-0.03, 0, 0], [0, -0.03, 0], [0.03, 0, 0]], ["xp + out_", 0.32, 0], "galvanised", NEAR), cyl("b1 / 2 + 0.018", 0.05, ["xp", "yg - 0.02", 0], "galvanised", MID), cyl(0.04, 0.11, ["lerp(xp + out_, xp + b1 / 2, 0.8)", "lerp(0.32, yg, 0.8) - 0.055", 0], "ceramic_white", MID, turn=[0, 0, "atan2(out_ - b1 / 2, yg - 0.32)"], round=0.012)]),
     on("lamp", [tube(0.014, [["xp", "yl - 0.1", f"{hz('yl')} * 0.8"], ["xp", "yl + 0.12", 0.3], ["xp", "yl + 0.12", 0.62], ["xp", "yl + 0.04", 0.7]], [0, 0, 0], "galvanised", ALL, bend=0.12), lathe([[0.2, 0], [0.204, 0.004], [0.07, 0.07, 0, -0.012], [0.045, 0.13], [0.018, 0.14], [0.018, 0.12], [0.03, 0.06], [0.2, 0]], ["xp", "yl - 0.09", 0.7], "lacquer_graphite", ALL), ball(0.045, ["xp", "yl - 0.065", 0.7], LIT, ALL, pick=TONE)])],
    dict(b0="clamp(h * 0.027, 0.17, 0.28)", b1="0.15", a0="b0", a1="b1", xp="guy ? 0 - out_ / 2 : 0", yg="h - 1.0", ge="min(0.45, 2.1 / sqrt(out_ * out_ + yg * yg))", yl="min(h - 2.2, 5.5)"),
    loose=True, over=0.25, lights=[dict(at=["xp", "yl - 0.15", 0.7], lumens="lumens", kelvin="kelvin", cone=160, when="lamp")], anchors=[anchor("feed", "power", ["xp", 0.05, 0], 180), anchor("wires", "power", ["xp", "h - 1.3", 0.15], 0)], facts=[fact("whole", "Comprimento do poste", "Whole length of the pole", "(h + 0.6) / 0.9", "m"), fact("buried", "Parte enterrada", "Buried part", "(h + 0.6) / 0.9 - h", "m")])

# ---- the transformer on its pole
KVA = (15, 45, 75, 112, 150)


def bushing(r, tall, sheds):
    """The profile of a porcelain insulator with its skirts."""
    return [[f"{r * 0.6:.4g}", 0], *[[f"{r * a:.4g}", f"{tall * (k + b) / (sheds + 0.6):.4g}"] for k in range(sheds) for a, b in ((0.62, 0.15), (1, 0.4), (0.62, 0.7))], [f"{r * 0.45:.4g}", f"{tall * 0.97:.4g}"], [0, tall]]


def painted(text, cap, at):
    """The power painted on the front (+x) of the tank, in flat strokes."""
    start = -(0.78 * len(text) - 0.22) / 2
    return [tube(f"({cap}) * 0.075", [[f"({cap}) * {start + 0.78 * k + p[0]:.3f}", 0, f"-({cap}) * {p[1]}"] for p in stroke], at, "sign_black", MID, section="flat", thick=0.002, turn=[90, 90, 0]) for k, c in enumerate(text) for stroke in DIGIT[int(c)]]


low = Aim(["xt + dt / 2", "yt + ht * 0.8", "wt * (k - 1.5) * 0.18"], yaw="90", tilt="30", n="4")
z_pin, z_fuse, z_bush = "(i == 0 ? 0.1 - w / 2 : i == 1 ? 0.3 : w / 2 - 0.1)", "((i % 3 - 1) * w * 0.36 + 0.12)", "wt * (i - 1) * 0.31"
gap_ = "(xp + " + hx("yt") + ")"  # the face of the pole at the tank
transformer = recipe("pole_transformer", "Pole-mounted transformer", "ABNT NBR 8451-1 (concrete poles); market sizes: distribution transformer of 15 to 150 kVA measuring 60 cm to 1.10 m, three high-voltage bushings and four low-voltage ones, fuse cutouts and surge arresters on a 2.00 m crossarm", ["wide", "h + 0.1", "w + 0.1"],
    [H(9.5, 8.5, 12.5, "Altura fora do chão", "Height above ground"), choice("kva", "Potência", "Power", "kva45", *[(f"kva{a}", f"{a} kVA", f"{a} kVA") for a in KVA]), FORM, length("w", "Comprimento da cruzeta", "Cross-arm length", 2, 1.6, 2.6, "z"), switch("fuses", "Chaves fusíveis e para-raios", "Fuse switches and arresters", True), switch("rack", "Rede de baixa tensão", "Low-voltage rack", True), stuff("body", "Tanque", "Tank", "alu_white", "metal paint"), TIMBER],
    [concrete_pole(x="xp"), on("rack", low_rack("(yt - 0.35)", x="xp")), cross_arm("h - 0.24 - 1.05 * a", rows="(1 + fuses)", x="xp", pins=False),
     cyl(0.011, 0.06, ["xa", "h - 0.128", z_pin], "galvanised", MID, count=3), lathe(SHEDS, ["xa", "h - 0.118", z_pin], "ceramic_terracotta", NEAR, count=3), cyl(0.05, 0.12, ["xa", "h - 0.09", z_pin], "ceramic_terracotta", FROM_MID, count=3),
     # tank, lid with its bolts, cooling fins, brackets and through bolts
     box("dt", "ht", "wt", ["xt", "yt", 0], "body", ALL, round=0.02), box("dt + 0.05", 0.03, "wt + 0.05", ["xt", "yt + ht - 0.005", 0], "body", ALL, round=0.005), cyl(0.011, 0.045, [f"xt + {sx} * (dt / 2 + 0.012)", "yt + ht - 0.012", "(wt - 0.06) * (floor(i / 2) / 3 - 0.5)"], "steel", NEAR, count=8),
     box("dt * 0.2 / nf", "ht * 0.66", 0.09, ["xt - dt * 0.4 + dt * 0.8 * (floor(i / 2) + 0.5) / nf", "yt + ht * 0.13", f"{sx} * (wt / 2 + 0.043)"], "body", MID, count="nf * 2"), box("dt * 0.86", 0.03, 0.05, ["xt", "yt + ht * (i < 2 ? 0.1 : 0.78)", f"{sx} * (wt / 2 + 0.02)"], "body", MID, count=4, round=0.004), box("dt * 0.8", "ht * 0.66", 0.09, ["xt", "yt + ht * 0.13", f"{sx} * (wt / 2 + 0.043)"], "body", FAR, count=2),
     box(f"xt - dt / 2 - {gap_} + 0.02", 0.08, 0.05, [f"(xt - dt / 2 + {gap_}) / 2", "yt + ht * (i < 2 ? 0.14 : 0.74)", f"{sx} * 0.08"], "galvanised", MID, count=4, round=0.003), box(0.05, 0.08, 0.36, [f"i < 2 ? {gap_} + 0.027 : 2 * xp - {gap_} - 0.027", "yt + ht * (i % 2 == 0 ? 0.14 : 0.74)", 0], "galvanised", MID, count=4, round=0.003), cyl(0.009, f"2 * ({gap_} - xp) + 0.16", ["xp", f"yt + ht * (i < 2 ? 0.14 : 0.74) + 0.04 - ({gap_} - xp) - 0.08", f"{sx} * 0.155"], "galvanised", MID, count=4, turn=[0, 0, 90]),
     # bushings, the plate and the power painted on
     lathe(bushing(0.05, 0.32, 3), ["xt", "yt + ht + 0.022", z_bush], "ceramic_terracotta", NEAR, count=3), cyl(0.012, 0.05, ["xt", "yt + ht + 0.335", z_bush], "copper", MID, count=3), cyl(0.044, 0.3, ["xt", "yt + ht + 0.022", z_bush], "ceramic_terracotta", FROM_MID, count=3), low.ring([[0.034, -0.02], [0.034, 0.012], [0.02, 0.026], [0.028, 0.05], [0.012, 0.08], [0.012, 0.12], [0, 0.12]], 0, 0, 0, "ceramic_terracotta", MID),
     box(0.003, 0.08, 0.12, ["xt + dt / 2 + 0.0005", "yt + ht * 0.2", "-wt * 0.3"], "alu_natural", NEAR, round=0.001), cyl(0.018, 0.05, ["xt + dt / 2 + 0.02", "yt + 0.05", "wt * 0.36"], "steel", NEAR, turn=[0, 0, 90]), [on(f"kva == {k}", painted(str(a), "ht * 0.24", ["xt + dt / 2 + 0.0015", "yt + ht * 0.26", 0])) for k, a in enumerate(KVA)],
     # fuse switches and arresters on the lower cross-arm, and the leads
     on("fuses", [box(0.1, 0.05, 0.05, ["xa + 0.085", "yf + 0.03", z_fuse], "galvanised", MID, count=3, round=0.003), cyl(0.034, 0.3, ["xa + 0.15", "yf - 0.09", z_fuse], "ceramic_white", ALL, count=3, turn=[0, 0, 18], round=0.006), cyl(0.013, 0.32, ["xa + 0.225", "yf - 0.12", z_fuse], "lacquer_terracotta", ALL, count=3, turn=[0, 0, 18]), box(0.1, 0.02, 0.03, ["xa + (i < 3 ? 0.14 : 0.235)", "yf + (i < 3 ? 0.19 : -0.1)", z_fuse], "steel", MID, count=6, turn=[0, 0, 18], round=0.002),
                  lathe(bushing(0.045, 0.24, 3), ["xa", "yf + 0.115", "(i - 1) * w * 0.36 - 0.12"], "poly_grey", NEAR, count=3), cyl(0.036, 0.23, ["xa", "yf + 0.115", "(i - 1) * w * 0.36 - 0.12"], "poly_grey", FROM_MID, count=3), tube(0.006, [["xa", "h + 0.03", z_pin], ["xa + 0.24", "h - 0.35", f"({z_pin} + {z_fuse}) / 2"], ["xa + 0.12", "yf + 0.2", z_fuse]], [0, 0, 0], "rubber", ALL, count=3, bend=2), tube(0.006, [["xa + 0.28", "yf - 0.1", z_fuse], ["xa + 0.34", "yf - 0.5", f"{z_fuse} * 0.75"], ["xt", "yt + ht + 0.38", z_bush]], [0, 0, 0], "rubber", ALL, count=3, bend=1.2)]),
     tube(0.006, [["xa", "h + 0.03", z_pin], ["xa + 0.24", "h - 0.6", f"{z_pin} * 0.7"], ["xt", "yt + ht + 0.38", z_bush]], [0, 0, 0], "rubber", ALL, count="fuses ? 0 : 3", bend=2),
     tube(0.01, [["xt + dt / 2 + 0.1", "yt + ht * 0.8 + 0.055", "wt * (i - 1.5) * 0.18"], ["xt + dt / 2 + 0.16", "yt + ht * 0.78", "wt / 2 + 0.16 + 0.03 * i"], ["xt", "yt - 0.1", "wt / 2 + 0.16 + 0.03 * i"], ["xp + 0.02", "yt - 0.35 - 0.2 * i", f"{hz('yt - 1.15')} + 0.115"]], [0, 0, 0], "rubber", MID, count="rack ? 4 : 0", bend=0.4)],
    dict(**GRID, wt="0.62 + 0.12 * kva", dt="0.36 + 0.05 * kva", ht="0.64 + 0.08 * kva", wide="0.9 + dt", xp="0.25 - wide / 2", yt="h - 1.75 - fuses * 0.75 - ht", xt=f"{gap_} + 0.09 + dt / 2", xa="xp + b1 / 2 + 0.05", yf="h - 1.29", nf="max(4, round(dt / 0.07))"),
    fixed="x", loose=True, over=0.2, anchors=[feed("xp"), anchor("wires", "power", ["xp", "yt - 0.35", 0.3], 0)], facts=[fact("homes", "Casas atendidas (1,5 kVA por casa)", "Homes served (1.5 kVA each)", "(kva == 0 ? 15 : kva == 1 ? 45 : kva == 2 ? 75 : kva == 3 ? 112.5 : 150) / 1.5"), fact("buried", "Parte enterrada", "Buried part", "(h + 0.6) / 0.9 - h", "m")])

if __name__ == "__main__":
    save(street, double, plaza, historic, bike, floodlight, mast, tunnel, solar, bollard, utility, rural, wires, transformer)
