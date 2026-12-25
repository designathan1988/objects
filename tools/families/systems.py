"""build.systems, what cools, moves air and carries water, wires and gas. Usage: python tools/families/systems.py
Everything hangs with its back at z = -d / 2 and looks to the front (+z). The small devices are in systems2.py."""
from lamps import Aim
from parts import *
from signals import lettering

M = "Medidas de mercado: "
W = lambda d, lo, hi, pt="Largura", en="Width", axis="x", **k: length("w", pt, en, d, lo, hi, axis, **k)
H = lambda d, lo, hi, pt="Altura", en="Height", **k: length("h", pt, en, d, lo, hi, "y", **k)
D = lambda d, lo, hi, pt="Profundidade", en="Depth", **k: length("d", pt, en, d, lo, hi, "z", **k)
SHELL = lambda d="plastic_white", pt="Corpo", en="Body", id="body", when=None: stuff(id, pt, en, d, "plastic paint metal", when)
STEEL = lambda d="galvanised", pt="Metal", en="Metal", id="metal", when=None: stuff(id, pt, en, d, "metal paint", when)
B, F = "-d / 2", "d / 2"


def disc(r, thick, x, y, z, m, lv=MID, top=None, **k):
    """A drum that looks to the front; `z` is its back."""
    return cyl(r, thick, [x, v(y, f"-({thick}) / 2"), v(z, f"({thick}) / 2")], m, lv, top=top, turn=[90, 0, 0], **k)


def slab(w, h, thick, x, y, z, m, lv=MID, **k):
    """A plate that looks to the front: (x, y) its middle, `z` its back."""
    return box(w, h, thick, [x, v(y, f"-({h}) / 2"), v(z, f"({thick}) / 2")], m, lv, **k)


def rect(w, h, r=0, x="0", y="0"):
    return [[f"{x} + {a} * ({w}) / 2", f"{y} + {b} * ({h}) / 2", *([r] if r else [])] for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def circle(r, many=20, x="0", y="0"):
    return [[f"{x} + ({r}) * {a:.4f}", f"{y} + ({r}) * {b:.4f}"] for a, b in cuts(many)]


def rim(w, h, wide, thick, x, y, z, m, lv=MID, r=0.006, **k):
    """A flat frame that looks to the front: `wide` its border."""
    return prism(thick, rect(w, h, r), [x, y, v(z, f"({thick}) / 2")], m, lv, holes=[rect(f"({w}) - 2 * ({wide})", f"({h}) - 2 * ({wide})")], **k)


def hoop(r0, r1, thick, x, y, z, m, lv=MID, **k):
    """A flat ring that looks to the front."""
    return lathe([[r0, 0], [r1, 0], [r1, thick], [r0, thick], [r0, 0]], [x, y, z], m, lv, turn=[90, 0, 0], **k)


def wire(r, x, y, z, m, lv=NEAR, t=0.0022, up=False, **k):
    """One ring of a wire guard, seen from its front (or from above)."""
    return lathe([[f"({r}) + {t}", 0], [r, t], [f"({r}) - {t}", 0]], [x, y, z], m, lv, turn=None if up else [90, 0, 0], **k)


def lying(r, long, x, y, z, m, lv=MID, **k):
    """A round bar along x: (x, y, z) its middle."""
    return cyl(r, long, [x, v(y, f"-({long}) / 2"), z], m, lv, turn=[0, 0, 90], **k)


def fan(n, cx, cy, z, r, moves, guard="plastic_black", blades="graphite", nb=5, rings=5, deep=0.05, let=None, up=False):
    """n axial fans behind their wire guards. cx, cy: the middle of the k-th, on the plane it looks through; z: that plane."""
    own = lambda q=1: dict(k=f"floor(i / {q})", **(let or {}), r_=r)
    where = (lambda a, b, out: [v(cx, a), v(z, out), v(cy, b)]) if up else (lambda a, b, out: [v(cx, a), v(cy, b), v(z, out)])
    drum = (lambda rr, t, out, m, lv, **k: cyl(rr, t, where(0, 0, out), m, lv, **k)) if up else (lambda rr, t, out, m, lv, **k: disc(rr, t, *where(0, 0, out), m, lv, **k))
    spoke = (lambda a, b: [f"{a} * cos(a)", 0, f"{b} * sin(a)"]) if up else (lambda a, b: [f"{a} * cos(a)", f"{b} * sin(a)", 0])
    lean = [f"-90 + 24", f"i % {nb} * {360 / nb:.6g}", 0] if up else [24, 0, f"i % {nb} * {360 / nb:.6g}"]
    return [drum("r_ + 0.004", 0.002, f"-{deep}", "shadow_gap", MID, let=own(), count=n),
            prism(0.004, [["r_ * 0.18", "-r_ * 0.1"], ["r_ * 0.72", "-r_ * 0.28"], ["r_ * 0.93", "-r_ * 0.08"], ["r_ * 0.9", "r_ * 0.27"], ["r_ * 0.18", "r_ * 0.13"]], where(0, 0, -deep * 0.5), blades, MID, let=own(nb), count=f"({n}) * {nb}", turn=lean, moves=moves),
            drum("r_ * 0.24", deep * 0.5, -deep * 0.7, blades, MID, let=own(), count=n, round=0.004, moves=moves),
            drum("r_", 0.002, -0.0005, "shadow_gap", FAR, let=own(), count=n), drum("r_ * 0.25", 0.004, 0, guard, FAR, let=own(), count=n),
            [wire(f"r_ * (0.3 + 0.7 * (i % {rings} + 1) / {rings})", *where(0, 0, 0.001), guard, let=own(rings), count=f"({n}) * {rings}", up=up),
             bar(0.0024, [spoke("r_ * 0.22", "r_ * 0.22"), spoke("(r_ + 0.006)", "(r_ + 0.006)")], where(0, 0, 0.0015), guard, MID, let={**own(10), "a": "i % 10 * 36"}, count=f"({n}) * 10"), drum("r_ * 0.24", 0.004, 0.002, guard, MID, let=own(), count=n, round=0.0015)]]


SPIN = lambda each, at, axis=(0, 0, 1), seconds=0.8, id="fan": dict(id=id, name=two("Ventilador", "Fan"), kind="hinge", axis=list(axis), each=each, at=at, open=360, seconds=seconds, loop=True)
bolts = lambda n, x, y, z, r=0.006, m="steel_brushed", t=0.004, **k: disc(r, t, x, y, z, m, NEAR, count=n, **k)


def figure(value_, cap, x, y, z, m, places=2, lv=NEAR):
    """A number of `places` digits on a display."""
    from facade import DIGIT
    return [tube(f"{cap} * 0.055", [[f"{cap} * {(places / 2 - p - 1) * 0.86 + a * 0.8 + 0.1:.3f}", f"{cap} * ({b} - 0.5)", 0] for a, b in line], [x, y, z], m, lv, section="square", when=f"floor(({value_}) / {10 ** p}) % 10 == {d}") for p in range(places) for d, lines in DIGIT.items() for line in lines]


# ------------------------------------------------------------------ cooling
slant = lambda t, out: [f"zs * {t} + {out} * sin(an)", f"ys * {t} - {out} * cos(an)"]  # a point on the slanted outlet, `out` off it


def on_slant(t0, t1, out, thick, long, x, m, lv, **k):
    (z0, y0), (z1, y1) = slant(t0, out), slant(t1, out)
    return sheet(thick, [[f"-({long}) / 2", y0, z0], [f"({long}) / 2", y0, z0], [f"({long}) / 2", y1, z1], [f"-({long}) / 2", y1, z1]], [x, 0, 0], m, lv, **k)


split = recipe("ac_split", "Split air conditioner", M + "evaporadora de 9.000 a 30.000 BTU/h: 70 cm a 1,25 m por 27 a 36 cm e 19 a 26 cm de fundo, a 2,10 m ou mais do piso e 5 cm ou mais abaixo do teto; canaleta de 7 a 8 cm", ["w", "h", "d"],
    [W(0.85, 0.68, 1.3), H(0.29, 0.25, 0.38), D(0.21, 0.17, 0.28), choice("trunk", "Tubulação", "Pipes", "hidden", ("hidden", "Dentro da parede", "Inside the wall"), ("right", "Canaleta à direita", "Cover on the right"), ("left", "Canaleta à esquerda", "Cover on the left")), length("drop", "Descida da canaleta", "Drop of the cover", 1.0, 0.2, 1.9, when="trunk > 0"), count("degrees", "Temperatura no visor", "Temperature shown", 22, 16, 30), SHELL("plastic_white"), stuff("trim", "Friso", "Trim", "alu_natural", "metal plastic paint")],
    [profile([[B, 0], [0, 0], [F + " - 0.03", "h * 0.26", 0.008], [F + " - 0.03", "h - 0.006"], [B, "h - 0.006"]], "w - 0.024", [0, 0, 0], "body", ALL), profile([[B, 0], [0.004, 0, 0.004], [F + " - 0.02", "h * 0.265", 0.01], [F + " - 0.004", "h * 0.42"], [F + " - 0.004", "h * 0.76", 0.02], [F + " - 0.02", "h", 0.012], [B, "h"]], 0.012, [f"{sg} * (w / 2 - 0.006)", 0, 0], "body", ALL, count=2, round=0.003),
     profile([[F + " - 0.0295", "h * 0.275"], [F + " - 0.006", "h * 0.29", 0.01], [F, "h * 0.42"], [F, "h * 0.76", 0.02], [F + " - 0.014", "h - 0.008", 0.012], [F + " - 0.0295", "h - 0.007"]], "w - 0.027", [0, 0, 0], "body", ALL, moves="panel"), box("w - 0.06", 0.004, 0.0015, [0, "h * 0.44", F], "trim", MID, moves="panel"),
     slab("w * 0.44", "h * 0.6", 0.004, f"{sg} * w * 0.228", "h * 0.62", F + " - 0.0296", "plastic_blue", NEAR, count=2), slab("w * 0.44 - 0.02", "h * 0.6 - 0.02", 0.002, f"{sg} * w * 0.228", "h * 0.62", F + " - 0.026", "screen_mesh", NEAR, count=2),
     on_slant(0.1, 0.94, 0.0014, 0.002, "w - 0.06", 0, "shadow_gap", ALL), on_slant(0.3, 0.8, 0.005, 0.005, "0.0025", "-w / 2 + 0.06 + (w - 0.12) * i / (nv - 1)", "plastic_grey", NEAR, count="nv"), on_slant(0.14, 0.9, 0.011, 0.004, "w - 0.07", 0, "body", MID, moves="flap"),
     figure("degrees", 0.022, "w * 0.36", "h * 0.62", F + " + 0.0002", "screen_blue"), disc(0.002, 0.001, "w * 0.36 + 0.03", "h * 0.62 + 0.007", F, "led_green", NEAR, moves="panel"),
     box("w * 0.9", 0.002, 0.007, [0, "h - 0.0065", B + " + 0.03 + i * 0.016"], "shadow_gap", NEAR, count="floor((d - 0.08) / 0.016)"), box("w * 0.9", 0.002, "d - 0.09", [0, "h - 0.0065", -0.015], "graphite", FROM_MID, hide="bottom"),
     on("trunk > 0", [box(0.075, "drop - 0.012", 0.055, ["tx", "-drop + 0.012", B + " + 0.0275"], "body", ALL, round=0.004, hide="back"), box(0.077, 0.0015, 0.0565, ["tx", "-drop * (i + 1) / (nj + 1)", B + " + 0.0283"], "shadow_gap", NEAR, count="nj", hide="back"), box(0.1, 0.014, 0.07, ["tx", "-drop", B + " + 0.035"], "body", MID, round=0.004, hide="back"), box(0.085, 0.05, 0.062, ["tx", -0.035, B + " + 0.031"], "body", MID, round=0.004, hide="back")])],
    dict(zs="d / 2 - 0.03", ys="h * 0.26", an="atan2(ys, zs)", nv="max(4, round((w - 0.12) / 0.06))", tx="(trunk == 1 ? 1 : -1) * (w / 2 - 0.1)", nj="floor(drop / 0.8)"),
    mount=2.15, below="trunk > 0 ? drop : 0", moving=[dict(id="flap", name=two("Aleta", "Flap"), kind="hinge", axis=[1, 0, 0], at=[0, slant(0.14, 0.011)[1], slant(0.14, 0.011)[0]], open="an - 4", seconds=1.6), dict(id="panel", name=two("Painel dos filtros", "Filter panel"), kind="hinge", axis=[1, 0, 0], at=[0, "h - 0.008", F + " - 0.029"], open=-58, seconds=0.9)],
    anchors=[anchor("power", "power", ["-w / 2 + 0.1", "h / 2", B])], facts=[fact("btu", "Capacidade aproximada (BTU/h)", "Rough capacity (BTU/h)", "round((w - 0.5) * 33) * 1000")])

STAND = choice("stand", "Apoio", "Support", "feet", ("feet", "Pés de borracha", "Rubber feet"), ("pads", "Base de concreto", "Concrete base"), ("frame", "Suporte de aço", "Steel stand"))
UNDER = dict(hb="stand == 0 ? 0.05 : stand == 1 ? 0.12 : 0.32", uh="h - hb")


def standing(xs="0", wide="w", n="1", z="zu", deep="ud"):
    """What an outdoor unit stands on. xs, wide: the k-th unit."""
    k = dict(k="floor(i / 2)")
    q = dict(k="floor(i / 4)", a="i % 2 == 0 ? -1 : 1", b="i % 4 < 2 ? -1 : 1")
    fx, fz = v(xs, f"a * ({wide}) * 0.34"), v(z, f"b * ({deep}) * 0.4")
    return [box(0.05, 0.022, f"{deep} * 0.98", [v(xs, f"{sx} * ({wide}) * 0.34"), "hb - 0.022", z], "graphite", ALL, let=k, count=f"({n}) * 2", round=0.002), on("stand == 0", [cyl(0.026, 0.028, [fx, 0, fz], "rubber", MID, let=q, count=f"({n}) * 4", top=0.02)]),
            on("stand == 1", [box(f"({wide}) * 0.2", 0.09, f"{deep} * 1.04", [v(xs, f"{sx} * ({wide}) * 0.34"), 0, z], "concrete_fair", ALL, let=k, count=f"({n}) * 2", round=0.008), box(0.06, 0.008, f"{deep} * 0.9", [v(xs, f"{sx} * ({wide}) * 0.34"), 0.09, z], "rubber", NEAR, let=k, count=f"({n}) * 2")]),
            on("stand == 2", [box(0.04, 0.29, 0.04, [fx, 0.006, fz], "metal", ALL, let=q, count=f"({n}) * 4", round=0.002, grain="y"), box(0.1, 0.006, 0.1, [fx, 0, fz], "metal", MID, let=q, count=f"({n}) * 4", round=0.001), box(f"({wide}) * 0.68", 0.03, 0.03, [xs, 0.13, v(z, f"{sx} * ({deep}) * 0.4")], "metal", MID, let=k, count=f"({n}) * 2", hide="left right")])]


def lines_to_wall(x, y, n="1", let=None):
    """The two valves on a unit's side, their insulated pipes and the wire, all into the wall. x, y: the k-th unit's side and foot."""
    k = dict(k="i", **(let or {}))
    zb = v("zu", "-ud * 0.2")
    back = "-d / 2 - zu + ud * 0.2 + 0.002"
    pipe = lambda r, up, high, dz, m, lv: tube(r, [[0, 0, 0], [0.026, 0, 0], [0.026, f"uh * {high}", 0], [0.026, f"uh * {high}", f"{back} - {dz}"]], [v(x, 0.014), v(y, f"uh * {up}"), v(zb, dz)], m, lv, let=k, count=n, bend=0.035)
    return [box(0.012, "uh * 0.34", "ud * 0.36", [v(x, 0.005), v(y, "uh * 0.06"), zb], "body", MID, let=k, count=n, round=0.004), cyl(0.013, 0.03, [v(x, 0.026), v(y, f"uh * (i % 2 == 0 ? 0.13 : 0.24) - 0.015"), v(zb, "i % 2 == 0 ? 0.03 : -0.02")], "brass", NEAR, let={**k, "k": "floor(i / 2)"}, count=f"({n}) * 2", turn=[0, 0, 90]),
            pipe(0.013, 0.24, 0.44, -0.02, "rubber", MID), pipe(0.008, 0.13, 0.36, 0.03, "rubber", MID), disc(0.05, 0.005, v(x, 0.04), v(y, "uh * 0.4"), v(B, 0.0005), "body", NEAR, let=k, count=n, round=0.0015)]


condenser = recipe("ac_condenser", "Condensing unit", M + "condensadora de 9.000 a 36.000 BTU/h: 70 a 95 cm por 50 a 85 cm e 25 a 38 cm; de descarga vertical, 50 a 75 cm de lado; 8 cm ou mais livres atrás e 60 cm na frente", ["w", "h", "d"],
    [W(0.8, 0.55, 1.1), H(0.6, 0.5, 1.2), D(0.35, 0.3, 0.75), choice("form", "Descarga do ar", "Air discharge", "front", ("front", "Pela frente", "To the front"), ("top", "Por cima", "Upwards")), STAND, switch("pipes", "Tubulação à vista", "Visible pipes", True), SHELL("alu_white"), stuff("guard", "Grade", "Guard", "plastic_black", "plastic metal paint"), STEEL("galvanised", "Suporte", "Stand", when="stand == 2")],
    [standing(), on("form == 0", [box("uw", "uh", "ud - 0.05", ["ux", "hb", "zu - 0.025"], "body", ALL, round=0.006), prism(0.05, rect("uw", "uh", 0.014), ["ux", "hb + uh / 2", "zu + ud / 2 - 0.025"], "body", ALL, holes=[circle("fr", 22, "fx")], round=0.004), fan("1", "ux + fx", "hb + uh / 2", "zu + ud / 2", "fr", "fan", guard="guard"),
        box("uw * 0.17", 0.004, 0.0022, ["ux + uw * 0.385", "hb + uh * (0.14 + 0.05 * i)", "zu + ud / 2 + 0.0008"], "shadow_gap", NEAR, count=7, hide="back"), slab("uw * 0.15", 0.05, 0.0015, "ux + uw * 0.385", "hb + uh * 0.86", "zu + ud / 2", "plastic_grey", NEAR), box(0.002, "uh - 0.02", 0.0015, ["ux + uw * 0.285", "hb + 0.01", "zu + ud / 2"], "shadow_gap", NEAR),
        box(0.003, "uh * 0.84", "ud * 0.56", ["ux - uw / 2 - 0.0005", "hb + uh * 0.08", "zu - ud * 0.12"], "shadow_gap", ALL, hide="right"), box(0.004, 0.003, "ud * 0.56", ["ux - uw / 2 - 0.002", "hb + uh * 0.08 + uh * 0.84 * (i + 0.5) / 18", "zu - ud * 0.12"], "alu_natural", NEAR, count=18, hide="right")]),
     on("form == 1", [box("uw - 0.05", "uh - 0.04", "ud - 0.05", ["ux", "hb + 0.02", "zu"], "shadow_gap", ALL, hide="top bottom"), box("uw", 0.05, "ud", ["ux", "hb", "zu"], "body", ALL, round=0.005), box(0.05, "uh - 0.05", 0.05, [f"ux + {sx} * (uw / 2 - 0.025)", "hb + 0.05", f"zu + {sz} * (ud / 2 - 0.025)"], "body", ALL, count=4, round=0.006, hide="top bottom", grain="y"),
        box("uw - 0.09", 0.006, 0.006, ["ux", "hb + 0.05 + (uh - 0.12) * (floor(i / 2) + 0.5) / ng", f"zu + {sx} * (ud / 2 - 0.012)"], "body", MID, count="ng * 2", hide="left right"), box(0.006, 0.006, "ud - 0.09", [f"ux + {sx} * (uw / 2 - 0.012)", "hb + 0.05 + (uh - 0.12) * (floor(i / 2) + 0.5) / ng", "zu"], "body", MID, count="ng * 2", hide="front back"),
        upright(rect("uw", "ud", 0.03), 0.07, ["ux", "h - 0.07", "zu"], "body", ALL, holes=[circle("ft", 22)], round=0.006), fan("1", "ux", "zu", "h - 0.002", "ft", "fan", guard="guard", up=True, deep=0.06), box("uw * 0.34", "uh * 0.3", 0.012, ["ux + uw * 0.28", "hb + 0.06", "zu + ud / 2 - 0.012"], "body", MID, round=0.003)]),
     on("pipes", lines_to_wall("ux + uw / 2", "hb"))],
    dict(**UNDER, uw="pipes ? w - 0.06 : w", ux="pipes ? -0.03 : 0", ud="d - 0.09", zu="0.045", fr="min(uw * 0.31, uh * 0.44)", fx="-uw * 0.16", ft="min(uw, ud) * 0.42", ng="max(4, round((uh - 0.12) / 0.055))"),
    mount=0, against="outside", over=0.035, loose=True, clear=dict(front=0.6), moving=[SPIN("1", ["form == 0 ? ux + fx : ux", "form == 0 ? hb + uh / 2 : 0", "zu"], ["0", "form", "1 - form"])], anchors=[anchor("power", "power", ["ux + uw / 2", "hb + uh / 2", B])],
    facts=[fact("btu", "Capacidade aproximada (BTU/h)", "Rough capacity (BTU/h)", "round(uw * uh * 40) * 1000")])

window_ac = recipe("ac_window", "Window air conditioner", M + "aparelho de janela de 7.500 a 21.000 BTU/h: 47 a 66 cm por 34 a 45 cm e 50 a 75 cm de fundo, com 5 a 8 cm para dentro do cômodo e 20 cm ou mais para fora", ["w", "h", "d"],
    [W(0.66, 0.46, 0.8), H(0.45, 0.36, 0.55), D(0.62, 0.45, 0.85, "Fundo atrás da parede", "Depth behind the face of the wall"), choice("side", "Comandos", "Controls", "right", ("left", "À esquerda", "On the left"), ("right", "À direita", "On the right")), stuff("face", "Frente", "Front", "plastic_white", "plastic paint wood"), stuff("body", "Gabinete", "Case", "galvanised", "metal paint"), stuff("trim", "Moldura", "Frame", "painted_white", "wood paint metal")],
    [rim("w", "h", 0.045, 0.018, 0, "h / 2", F, "trim", ALL, r=0.004, round=0.003), box("cw", "ch", "d - 0.03", [0, "h / 2 - ch / 2", 0.015], "body", ALL, round=0.003), box("cw - 0.05", "ch - 0.05", 0.012, [0, "h / 2 - ch / 2 + 0.025", B + " + 0.024"], "shadow_gap", ALL), rim("cw", "ch", 0.03, 0.03, 0, "h / 2", B, "body", ALL, r=0.004), box("cw - 0.056", 0.003, 0.012, [0, "h / 2 - ch / 2 + 0.03 + (ch - 0.06) * (i + 0.5) / nr", B + " + 0.01"], "alu_natural", MID, count="nr"),
     box(0.004, 0.006, "d * 0.34", [f"{sx} * (cw / 2 + 0.0005)", "h / 2 - ch / 2 + 0.05 + (ch - 0.1) * (floor(i / 2) + 0.5) / 7", "-d * 0.26"], "shadow_gap", NEAR, count=14),
     # the front: a deep bezel, the grille that swings down, the outlet above it, the knobs beside
     prism(0.06, rect("cw - 0.004", "ch - 0.004", 0.02), [0, "h / 2", F + " + 0.03"], "face", ALL, holes=[rect("gw", "gh", 0, "gx", "gy"), rect("gw", "ch * 0.2", 0, "gx", "oy")], round=0.006), slab("cw - 0.06", "ch - 0.06", 0.012, 0, "h / 2", F, "shadow_gap", ALL),
     slab("gw - 0.02", "gh - 0.02", 0.006, "gx", "h / 2 + gy", F + " + 0.014", "screen_mesh", NEAR), box("gw - 0.004", "sh_ * 0.62", 0.012, ["gx", "h / 2 + gy - gh / 2 + 0.004 + sh_ * i", F + " + 0.044"], "face", MID, count="ns", round="ns > 24 ? 0 : 0.0015", turn=[-18, 0, 0], moves="grille"), box(0.012, "gh - 0.006", 0.01, ["gx + (i - 1) * gw * 0.48", "h / 2 + gy - gh / 2 + 0.003", F + " + 0.034"], "face", MID, count=3, moves="grille"), box("gw", "gh", 0.012, ["gx", "h / 2 + gy - gh / 2", F + " + 0.036"], "plastic_grey", FAR),
     box(0.004, "ch * 0.2 - 0.006", 0.04, ["gx - gw / 2 + gw * (i + 0.5) / nf", "h / 2 + oy - ch * 0.1 + 0.003", F + " + 0.034"], "plastic_grey", MID, count="nf", turn=[0, 0, 0], moves="vanes"), box("gw - 0.01", 0.005, 0.03, ["gx", "h / 2 + oy - ch * 0.1 + ch * 0.2 * (i + 1) / 4", F + " + 0.02"], "plastic_grey", NEAR, count=3),
     slab("cw * 0.17", "ch * 0.66", 0.003, "sd * cw * 0.37", "h / 2 - ch * 0.1", F + " + 0.06", "alu_natural", MID, round=0.001), disc(0.024, 0.004, "sd * cw * 0.37", "h / 2 - ch * (0.24 - 0.24 * i)", F + " + 0.063", "plastic_black", MID, count=2), disc(0.018, 0.018, "sd * cw * 0.37", "h / 2 - ch * (0.24 - 0.24 * i)", F + " + 0.067", "face", MID, count=2, top=0.015, round=0.002, moves="knob"), box(0.003, 0.014, 0.003, ["sd * cw * 0.37", "h / 2 - ch * (0.24 - 0.24 * i) + 0.001", F + " + 0.086"], "plastic_black", NEAR, count=2, moves="knob"),
     bar(0.0015, [["0.028 * cos(a)", "0.028 * sin(a)", 0], ["0.033 * cos(a)", "0.033 * sin(a)", 0]], ["sd * cw * 0.37", "h / 2 - ch * (0.24 - 0.24 * floor(i / 7))", F + " + 0.0635"], "plastic_black", NEAR, let=dict(a="-30 + 40 * (i % 7)"), count=14)],
    dict(cw="w - 0.07", ch="h - 0.07", sd="side == 0 ? -1 : 1", gw="cw * 0.7", gx="-sd * cw * 0.1", gh="ch * 0.56", gy="-ch * 0.17", oy="ch * 0.32", ns="round(gh / 0.018)", sh_="(gh - 0.006) / ns", nf="round(gw / 0.035)", nr="round(ch / 0.028)"),
    recess=True, cut=dict(w="w - 0.06", h="h - 0.06", y=0.03), mount=1.25, over=0.1, loose=True,
    moving=[dict(id="grille", name=two("Grade do filtro", "Filter grille"), kind="hinge", axis=[1, 0, 0], at=[0, "h / 2 + gy - gh / 2", F + " + 0.05"], open=72, seconds=0.8), dict(id="vanes", name=two("Direção do ar", "Air direction"), kind="hinge", axis=[0, 1, 0], each="nf", at=["gx - gw / 2 + gw * (i + 0.5) / nf", 0, F + " + 0.034"], open=32, seconds=0.8, say=dict(pt=["Virar", "Endireitar"], en=["Turn", "Straighten"])), dict(id="knob", name=two("Botões", "Knobs"), kind="hinge", axis=[0, 0, 1], each=2, at=["sd * cw * 0.37", "h / 2 - ch * (0.24 - 0.24 * i)", 0], open=-120, seconds=0.5, say=dict(pt=["Ligar", "Desligar"], en=["On", "Off"]))],
    anchors=[anchor("controls", "hand", ["sd * cw * 0.37", "h / 2", F + " + 0.09"], 180), anchor("power", "power", ["sd * cw / 2", 0.05, F])])

SIDE_ = dict(a="90 * i * (form + 1)")
cassette = recipe("ac_cassette", "Cassette air conditioner", M + "cassete de quatro vias: painel de 62 a 95 cm e corpo de 25 a 32 cm dentro do forro; de duas vias, 1,10 m por 60 cm; painel 3 a 5 cm abaixo do forro", ["w", 0.045, "form == 0 ? w : dz"],
    [W(0.84, 0.6, 1.25, "Largura do painel", "Panel width"), choice("form", "Saídas de ar", "Air outlets", "four", ("four", "Quatro vias", "Four-way"), ("two", "Duas vias", "Two-way")), length("dz", "Profundidade do painel", "Panel depth", 0.62, 0.5, 0.9, when="form == 1"), length("deep", "Corpo dentro do forro", "Body inside the ceiling", 0.26, 0.2, 0.35), stuff("body", "Painel", "Panel", "plastic_white", "plastic paint metal"), stuff("inner", "Grade e aletas", "Grille and flaps", "plastic_white", "plastic paint metal")],
    [upright(rect("w", "pd", 0.03), 0.022, [0, 0.012, 0], "body", ALL, holes=[rect("gw", "gd")], round=0.004), box("w - 0.02", 0.012, "pd - 0.02", [0, 0.0335, 0], "gasket", ALL),
     box("sl", 0.002, 0.062, ["sin(a) * po", 0.0112, "cos(a) * po"], "shadow_gap", ALL, let=SIDE_, count="4 / (form + 1)", turn=[0, "a", 0]), box("sl - 0.006", 0.006, 0.052, ["sin(a) * po", 0.004, "cos(a) * po"], "inner", MID, let=SIDE_, count="4 / (form + 1)", turn=[0, "a", 0], round=0.002, moves="flaps"),
     # the grille in the middle, with its filter behind it
     upright(rect("gw - 0.006", "gd - 0.006", 0.012), 0.012, [0, 0.014, 0], "inner", MID, holes=[rect("gw - 0.05", "gd - 0.05")], round=0.002, moves="grille"), box("gw - 0.048", 0.008, 0.006, [0, 0.016, "-gd / 2 + 0.025 + (gd - 0.05) * (i + 0.5) / ng"], "inner", MID, count="ng", hide="left right", moves="grille"), box(0.008, 0.007, "gd - 0.05", ["(i - 1) * gw * 0.24", 0.0175, 0], "inner", NEAR, count=3, moves="grille"), box("gw - 0.01", 0.002, "gd - 0.01", [0, 0.029, 0], "shadow_gap", ALL), box("gw - 0.05", 0.002, "gd - 0.05", [0, 0.0265, 0], "screen_mesh", NEAR, moves="grille"),
     box("gw", 0.012, "gd", [0, 0.013, 0], "plastic_grey", FAR), box(0.018, 0.003, 0.008, [f"{sg} * gw * 0.3", 0.0125, "gd / 2 - 0.016"], "plastic_grey", NEAR, count=2, moves="grille"), box(0.06, 0.003, 0.018, ["w / 2 - 0.06", 0.0095, "pd / 2 - 0.035"], "screen_dark", NEAR), cyl(0.0025, 0.002, ["w / 2 - 0.076 + 0.014 * i", 0.008, "pd / 2 - 0.035"], ["led_green", "screen_orange", "plastic_grey"], NEAR, count=3),
     # the body above, seen where the ceiling is open
     box("w - 0.13", "deep", "pd - 0.13", [0, 0.045, 0], "galvanised", ALL, round=0.004), cyl(0.005, "0.16", [f"{sx} * (w / 2 - 0.045)", "0.045 + deep * 0.55", f"{sz} * (pd / 2 - 0.12)"], "steel", NEAR, count=4), box(0.05, 0.004, 0.05, [f"{sx} * (w / 2 - 0.05)", "0.045 + deep * 0.62", f"{sz} * (pd / 2 - 0.12)"], "galvanised", MID, count=4), box(0.03, "deep * 0.5", "pd * 0.3", ["w / 2 - 0.051", "0.045 + deep * 0.2", "-pd * 0.1"], "plastic_grey", MID, round=0.003), lying(0.012, 0.06, "w / 2 - 0.02", "0.045 + deep * (0.3 + 0.18 * i)", "-pd * 0.1", "copper", NEAR, count=2)],
    dict(pd="form == 0 ? w : dz", po="pd / 2 - 0.062", sl="w * 0.62", gw="form == 0 ? w - 0.25 : w - 0.16", gd="pd - 0.25", ng="max(6, round((gd - 0.05) / 0.03))"),
    place="ceiling", rest="ceiling", fixed="yz", over="deep + 0.12", loose=True, moving=[dict(id="flaps", name=two("Aletas", "Flaps"), kind="hinge", axis=["cos(90 * i * (form + 1))", 0, "-sin(90 * i * (form + 1))"], each="4 / (form + 1)", at=["sin(90 * i * (form + 1)) * (po - 0.026)", 0.007, "cos(90 * i * (form + 1)) * (po - 0.026)"], open=35, seconds=1.2), dict(id="grille", name=two("Grade do filtro", "Filter grille"), kind="hinge", axis=[1, 0, 0], at=[0, 0.02, "-gd / 2 + 0.004"], open=80, seconds=1)],
    anchors=[anchor("power", "power", ["w / 2 - 0.05", "0.045 + deep / 2", 0])], facts=[fact("btu", "Capacidade aproximada (BTU/h)", "Rough capacity (BTU/h)", "round(w * pd * 51) * 1000")])

UX = "(-w / 2 + uw / 2 + (uw + 0.1) * k)"
double = recipe("ac_double", "Commercial condensing unit", M + "condensadora de dois ventiladores de 36.000 a 60.000 BTU/h: 90 cm a 1,10 m por 1,20 a 1,60 m e 32 a 42 cm; 10 cm entre unidades, 15 cm atrás e 1,00 m na frente; calços antivibração", ["w", "h", "d"],
    [W(0.95, 0.85, 6), H(1.4, 1.2, 1.9), D(0.5, 0.42, 0.7), length("each_w", "Largura de cada unidade", "Width of each unit", 0.95, 0.85, 1.2, step=0.05, when="w > 1.7"), STAND, switch("pipes", "Tubulação à vista", "Visible pipes", True), SHELL("alu_white"), stuff("guard", "Grades", "Guards", "graphite", "plastic metal paint"), STEEL("galvanised", "Suporte", "Stand", when="stand == 2")],
    [standing("k * (uw + 0.1) - w / 2 + ub / 2", "ub", "nu"), box("ub", "uh", "ud - 0.05", ["-w / 2 + ub / 2 + (uw + 0.1) * i", "hb", "zu - 0.025"], "body", ALL, count="nu", round=0.006), prism(0.05, rect("ub", "uh", 0.014), ["-w / 2 + ub / 2 + (uw + 0.1) * i", "hb + uh / 2", "zu + ud / 2 - 0.025"], "body", holes=[circle("fr", 20, "-ub * 0.13", f"{s} * uh * 0.245") for s in (-1, 1)], count="nu", round=0.004, levels=MID), slab("ub", "uh", 0.05, "-w / 2 + ub / 2 + (uw + 0.1) * i", "hb + uh / 2", "zu + ud / 2 - 0.0525", "body", FAR, count="nu", hide="back"),
     fan("nu * 2", "ux + ub * 0.37", "hb + uh * (k % 2 == 0 ? 0.255 : 0.745)", "zu + ud / 2", "fr", "fan", guard="guard", rings=4, let=dict(ux="-w / 2 + (uw + 0.1) * floor(k / 2)"), nb=4),
     box(0.002, "uh - 0.02", 0.0015, ["-w / 2 + ub * 0.74 + (uw + 0.1) * i", "hb + 0.01", "zu + ud / 2"], "shadow_gap", NEAR, count="nu"), box("ub * 0.2", "uh * 0.3", 0.004, ["-w / 2 + ub * 0.87 + (uw + 0.1) * i", "hb + uh * 0.06", "zu + ud / 2 - 0.001"], "body", MID, count="nu", round=0.001), box(0.07, 0.014, 0.012, ["-w / 2 + ub * 0.87 + (uw + 0.1) * i", "hb + uh * 0.3", "zu + ud / 2 + 0.003"], "plastic_black", NEAR, count="nu", round=0.002), slab("ub * 0.13", 0.05, 0.0015, "-w / 2 + ub * 0.87 + (uw + 0.1) * i", "hb + uh * 0.9", "zu + ud / 2", "plastic_grey", NEAR, count="nu"),
     prism(0.0015, [["-0.028", "-0.024"], ["0.028", "-0.024"], [0, "0.026"]], ["-w / 2 + ub * 0.87 + (uw + 0.1) * i", "hb + uh * 0.78", "zu + ud / 2 + 0.001"], "safety_yellow", NEAR, count="nu"), box(0.0035, 0.024, 0.001, ["-w / 2 + ub * 0.87 + (uw + 0.1) * i", "hb + uh * 0.78 - 0.015", "zu + ud / 2 + 0.002"], "sign_black", NEAR, count="nu"),
     box(0.003, "uh * 0.88", "ud * 0.56", ["-w / 2 - 0.0005 + (uw + 0.1) * i", "hb + uh * 0.06", "zu - ud * 0.12"], "shadow_gap", ALL, count="nu", hide="right"), box(0.004, 0.003, "ud * 0.56", ["-w / 2 - 0.002 + (uw + 0.1) * floor(i / 24)", "hb + uh * 0.06 + uh * 0.88 * (i % 24 + 0.5) / 24", "zu - ud * 0.12"], "alu_natural", NEAR, count="nu * 24", hide="right"), box("ub * 0.94", 0.012, 0.03, ["-w / 2 + ub / 2 + (uw + 0.1) * i", "h - 0.001", "zu"], "body", NEAR, count="nu", hide="bottom"),
     on("pipes", lines_to_wall("-w / 2 + ub + (uw + 0.1) * k", "hb", "nu"))],
    dict(**UNDER, nu="w > 1.7 ? clamp(round((w + 0.1) / (each_w + 0.1)), 1, 5) : 1", uw="(w - 0.1 * (nu - 1)) / nu", ub="pipes ? uw - 0.06 : uw", ud="d - 0.12", zu="0.06", fr="min(ub * 0.33, uh * 0.225)"),
    mount=0, against="outside", over=0.035, loose=True, clear=dict(front=1), moving=[SPIN("nu * 2", ["-w / 2 + (uw + 0.1) * floor(i / 2) + ub * 0.37", "hb + uh * (i % 2 == 0 ? 0.255 : 0.745)", "zu"])], anchors=[anchor("power", "power", ["-w / 2 + ub + (uw + 0.1) * i", "hb + uh / 2", B], count="nu")], facts=[fact("units", "Unidades", "Units", "nu"), fact("btu", "Capacidade aproximada (BTU/h)", "Rough capacity (BTU/h)", "nu * round(ub * uh * 45) * 1000")])

# ------------------------------------------------------------------ air
ceiling_fan = recipe("ceiling_fan", "Ceiling fan", M + "90 cm a 1,60 m de diâmetro para cômodo e até 2,40 m para galpão, 3 a 6 pás de 11 a 15 cm com 12 graus de inclinação; pás a 2,30 m ou mais do piso, 20 cm ou mais abaixo do teto e 50 cm ou mais das paredes", ["w", "h", "w"],
    [W(1.2, 0.8, 2.4, "Diâmetro", "Diameter", "r"), H(0.42, 0.3, 1.2, "Altura total", "Total height"), count("blades", "Pás", "Blades", 4, 3, 6), choice("form", "Pá", "Blade", "round", ("round", "Ponta redonda", "Round tip"), ("straight", "Reta", "Straight"), ("wing", "Asa", "Wing")), choice("lamp", "Luminária", "Light", "bowl", ("none", "Sem", "None"), ("bowl", "Uma cúpula", "One bowl"), ("three", "Três tulipas", "Three shades")), stuff("wood", "Pás", "Blades", "walnut_warm", "wood paint plastic metal"), STEEL("brass", "Motor e haste", "Motor and rod")],
    [lathe([[0.03, "h - 0.075"], [0.045, "h - 0.07", 0.01], [0.068, "h - 0.02", 0.02], [0.068, "h - 0.0005"], [0, "h - 0.0005"]], [0, 0, 0], "metal", ALL), cyl(0.011, "h - yb - 0.1", [0, "yb + 0.05", 0], "metal", ALL), cyl(0.02, 0.03, [0, "yb + 0.055", 0], "metal", NEAR, round=0.003), lathe([[0, "-0.062"], [0.05, "-0.062"], [0.1, "-0.045", 0.01], [0.115, "-0.02", 0.01], [0.115, "0.018", 0.01], [0.085, "0.045", 0.02], [0.03, "0.058"], [0, "0.058"]], [0, "yb", 0], "metal", ALL), lathe([[0.1155, -0.006], [0.119, -0.002], [0.119, 0.002], [0.1155, 0.006]], [0, "yb", 0], "metal", NEAR),
     *[prism(0.008, points, [0, "yb - 0.004", 0], "wood", MID, count="blades", turn=[-78, "a0 + 360 * i / blades", 0], grain="x", round=0.002, moves="fan", when=f"form == {n}") for n, points in enumerate(([[0.2, "-bw * 0.4", 0.02], ["w / 2 - bw * 0.42", "-bw / 2", 0], ["w / 2 - bw * 0.12", "-bw * 0.34"], ["w / 2", 0], ["w / 2 - bw * 0.12", "bw * 0.34"], ["w / 2 - bw * 0.42", "bw / 2", 0], [0.2, "bw * 0.4", 0.02]], [[0.2, "-bw / 2", 0.01], ["w / 2", "-bw / 2", 0.01], ["w / 2", "bw / 2", 0.01], [0.2, "bw / 2", 0.01]], [[0.17, "-bw * 0.28", 0.01], ["w * 0.26", "-bw * 0.62", 0.12], ["w / 2 - 0.01", "-bw * 0.3", 0.03], ["w / 2", "bw * 0.05", 0.03], ["w * 0.28", "bw * 0.34", 0.12], [0.17, "bw * 0.3", 0.01]]))],
     box("w / 2 - 0.1", 0.01, "bw * 0.92", ["cos(a) * (w / 4 + 0.05)", "yb - 0.005", "-sin(a) * (w / 4 + 0.05)"], "wood", FAR, let=dict(a="a0 + 360 * i / blades"), count="blades", turn=[12, "a", 0], hide="left right", moves="fan"),
     prism(0.005, [[0.09, -0.018], [0.16, -0.013, 0.02], [0.2, -0.032, 0.01], [0.265, -0.032, 0.012], [0.265, 0.032, 0.012], [0.2, 0.032, 0.01], [0.16, 0.013, 0.02], [0.09, 0.018]], [0, "yb - 0.0108", 0], "metal", MID, count="blades", turn=[-78, "a0 + 360 * i / blades", 0], moves="fan"), cyl(0.006, 0.004, ["cos(a) * 0.235 - sin(a) * s * 0.018", "yb - 0.0165 + s * 0.0038", "-sin(a) * 0.235 - cos(a) * s * 0.018"], "metal", NEAR, let=dict(a="a0 + 360 * floor(i / 2) / blades", s="i % 2 == 0 ? -1 : 1"), count="blades * 2", moves="fan"),
     on("lamp == 1", [cyl(0.075, 0.02, [0, "yb - 0.082", 0], "metal", ALL, round=0.003), lathe([[0, "-lh"], ["lr * 0.5", "-lh * 0.9", 0.03], ["lr * 0.93", "-lh * 0.45", 0.03], ["lr", -0.004], ["lr * 0.96", 0], [0, 0]], [0, "yb - 0.083", 0], "globe_opal", ALL), lathe([["lr - 0.004", -0.01], ["lr + 0.004", -0.01], ["lr + 0.004", 0.003], ["lr - 0.004", 0.003], ["lr - 0.004", -0.01]], [0, "yb - 0.083", 0], "metal", MID)]),
     on("lamp == 2", [cyl(0.05, 0.03, [0, "yb - 0.092", 0], "metal", ALL, round=0.004), tube(0.007, [[0, 0, 0], ["0.075 * cos(a)", -0.004, "0.075 * sin(a)"], ["0.1 * cos(a)", -0.03, "0.1 * sin(a)"]], [0, "yb - 0.08", 0], "metal", MID, let=dict(a="120 * i + 30"), count=3, bend=0.02), lathe([[0.02, 0], [0.034, "-lh * 0.3", 0.01], [0.046, "-lh * 0.62"], [0.042, "-lh * 0.62"], [0.016, -0.004]], ["0.1 * cos(120 * i + 30)", "yb - 0.106", "0.1 * sin(120 * i + 30)"], "globe_opal", ALL, count=3), ball(0.02, ["0.1 * cos(120 * i + 30)", "yb - 0.106 - lh * 0.36", "0.1 * sin(120 * i + 30)"], "bulb_warm", NEAR, count=3)]),
     bar(0.0012, [[0.03, 0, 0], [0.03, "-ln", 0]], [0, "yb - 0.06", 0.045], "metal", NEAR, when="lamp != 1"), ball(0.006, [0.03, "yb - 0.06 - ln", 0.045], "wood", NEAR, when="lamp != 1")],
    dict(lh="lamp == 0 ? 0.02 : 0.09 + 0.01 * (w > 1.4)", lr="0.12 + 0.02 * (w > 1.4)", ln="lamp == 2 ? 0.1 : 0.06", yb="lamp == 0 ? 0.13 : lamp == 1 ? lh + 0.083 : lh * 0.62 + 0.106", bw="0.11 + 0.02 * w", a0="20"),
    place="ceiling", rest="ceiling", over=0.005, loose=True, moving=[dict(id="fan", name=two("Pás", "Blades"), kind="hinge", axis=[0, 1, 0], at=[0, "yb", 0], open=360, seconds=1.1, loop=True)], lights=[dict(at=[0, "yb - 0.16", 0], lumens=1100, kelvin=3000, when="lamp > 0")], facts=[fact("air", "Área que atende", "Area it serves", "w * w * 9", "m2")])

CX = "(px * (k - (nf - 1) / 2))"
extractor = recipe("extractor_fan", "Extractor fan", M + "exaustor axial de 20 a 100 cm, moldura 6 a 10 cm maior que a hélice, motor de 1.100 a 1.750 rpm; doméstico, veneziana de 15 a 30 cm que fecha sozinha; a 30 cm ou menos do teto", ["w", "h", "d"],
    [W(0.5, 0.2, 4), H(0.5, 0.2, 1.4), D(0.16, 0.1, 0.45), choice("form", "Tipo", "Type", "axial", ("axial", "Axial com grade", "Axial with a guard"), ("louvre", "Com venezianas", "With shutters")), count("blades", "Pás", "Blades", 6, 4, 8), STEEL("lacquer_graphite", "Moldura", "Frame"), stuff("wing", "Pás", "Blades", "alu_natural", "metal plastic paint"), stuff("guard", "Grade ou venezianas", "Guard or shutters", "galvanised", "metal plastic paint")],
    [prism(0.02, rect("sz_", "h", 0.012), [CX, "h / 2", B + " + 0.01"], "metal", MID, holes=[circle("fr", 24)], let=dict(k="i"), count="nf", round=0.003), slab("sz_", "h", 0.02, CX, "h / 2", B, "metal", FAR, let=dict(k="i"), count="nf", hide="back"), disc("fr + 0.01", 0.001, CX, "h / 2", B + " + 0.0005", "shadow_gap", MID, let=dict(k="i"), count="nf"),
     hoop("fr", "fr + 0.012", "d - 0.03", CX, "h / 2", B + " + 0.02", "metal", MID, let=dict(k="i"), count="form == 0 ? nf : 0"), disc("fr + 0.012", "d - 0.031", CX, "h / 2", B + " + 0.02", "metal", FAR, let=dict(k="i"), count="form == 0 ? nf : 0"), disc("fr * 0.99", 0.002, CX, "h / 2", F + " - 0.011", "graphite", FAR, let=dict(k="i"), count="form == 0 ? nf : 0"), hoop("fr", "fr + 0.024", 0.008, CX, "h / 2", F + " - 0.0108", "metal", MID, let=dict(k="i"), count="form == 0 ? nf : 0"),
     on("form == 0", [prism(0.003, [["fr * 0.15", "-fr * 0.08"], ["fr * 0.7", "-fr * 0.26"], ["fr * 0.94", "-fr * 0.1"], ["fr * 0.92", "fr * 0.24"], ["fr * 0.15", "fr * 0.11"]], [CX, "h / 2", "zm"], "wing", MID, let=dict(k="floor(i / blades)"), count="nf * blades", turn=["min(28, atan2(d * 0.26, fr * 0.36))", 0, "i % blades * 360 / blades"], moves="fan"), disc("fr * 0.2", 0.03, CX, "h / 2", "zm - 0.015", "wing", MID, let=dict(k="i"), count="nf", round=0.004, moves="fan"), disc("fr * 0.26", "max(0.03, zm - 0.02 + d / 2)", CX, "h / 2", B + " + 0.002", "metal", NEAR, let=dict(k="i"), count="nf"),
        wire("fr * (0.25 + 0.75 * (i % 5 + 1) / 5)", CX, "h / 2", F + " - 0.004", "guard", NEAR, let=dict(k="floor(i / 5)"), count="nf * 5", t=0.0025), bar(0.003, [["fr * 0.2 * cos(a)", "fr * 0.2 * sin(a)", 0], ["(fr + 0.014) * cos(a)", "(fr + 0.014) * sin(a)", 0]], [CX, "h / 2", F + " - 0.003"], "guard", MID, let=dict(k="floor(i / 8)", a="i % 8 * 45 + 22"), count="nf * 8"), disc("fr * 0.22", 0.005, CX, "h / 2", F + " - 0.005", "guard", MID, let=dict(k="i"), count="nf", round=0.001)]),
     on("form == 1", [rim("sz_ - 0.02", "h - 0.02", 0.03, "d - 0.03", CX, "h / 2", B + " + 0.02", "guard", ALL, let=dict(k="i"), count="nf", round=0.004), box("sz_ - 0.082", "lp * 1.06", 0.003, [CX, "0.041 + lp * (i % nl)", F + " - 0.022"], "guard", ALL, let=dict(k="floor(i / nl)"), count="nf * nl", turn=[-7, 0, 0], moves="shut"), cyl("fr * 0.9", 0.002, [CX, "h / 2 - 0.001", "0"], "shadow_gap", NEAR, let=dict(k="i"), count="nf", turn=[90, 0, 0]),
        lying(0.003, "sz_ - 0.08", CX, "0.04 + lp * (i % nl + 1)", F + " - 0.024", "guard", NEAR, let=dict(k="floor(i / nl)"), count="nf * nl"), prism(0.003, [["fr * 0.1", "-fr * 0.08"], ["fr * 0.8", "-fr * 0.26"], ["fr * 0.8", "fr * 0.24"], ["fr * 0.1", "fr * 0.11"]], [CX, "h / 2", 0.004], "wing", NEAR, let=dict(k="floor(i / blades)"), count="nf * blades", turn=[14, 0, "i % blades * 360 / blades"], moves="fan")]),
     bolts("nf * 4", "px * (floor(i / 4) - (nf - 1) / 2) + " + sx + " * (sz_ / 2 - 0.016)", "h / 2 + (i % 4 < 2 ? -1 : 1) * (h / 2 - 0.016)", B + " + 0.0195", when="form == 0"), box(0.05, 0.035, 0.03, ["px * (i - (nf - 1) / 2) + sz_ / 2 - 0.05", "0.03", B + " + 0.034"], "plastic_black", NEAR, count="form == 0 && h > 0.3 ? nf : 0", round=0.003)],
    dict(nf="clamp(floor((w + 0.02) / h), 1, 12)", sz_="nf > 1 ? h : w", px="(w - sz_) / max(1, nf - 1)", fr="min(sz_, h) / 2 - 0.035", zm="0", nl="max(3, round((h - 0.08) / 0.07))", lp="(h - 0.08) / nl"),
    mount=2.0, over=0.03, moving=[SPIN("nf", ["px * (i - (nf - 1) / 2)", "h / 2", 0], seconds=0.5), dict(id="shut", name=two("Venezianas", "Shutters"), kind="hinge", axis=[1, 0, 0], each="form == 1 ? nf * nl : 0", at=[0, "0.04 + lp * (i % nl + 1)", F + " - 0.022"], open=-62, seconds=0.8)],
    anchors=[anchor("power", "power", ["w / 2 - 0.05", 0.05, B])], facts=[fact("fans", "Ventiladores", "Fans", "nf"), fact("air", "Vazão aproximada (m3/h)", "Rough air flow (m3/h)", "nf * round(pi * fr * fr * 180) * 100")])


def elbow(points, way, x, y, z, m, lv=ALL, **k):
    """A quarter of a bend from its outline (distance from the bend's middle, across). `way`: where a run along x goes at its left or right end."""
    return lathe(points, [x, y, z], m, lv, sweep=90, turn={"down_r": [90, 0, 0], "down_l": [90, 0, 90], "wall_r": [0, -90, 0], "wall_l": [0, 180, 0]}[way], **k)


END = lambda id, pt, en, d: choice(id, pt, en, d, ("open", "Aberta, com flange", "Open, with a flange"), ("cap", "Tampada", "Capped"), ("wall", "Entra na parede", "Into the wall"), ("down", "Curva para baixo", "Turns down"))
ENDS = lambda left, right: [END("left_", "Ponta esquerda", "Left end", left), END("right_", "Ponta direita", "Right end", right)]
GOES = "left_ == 3 || right_ == 3"
SIDES = (("l", "left_", "-", "xl"), ("r", "right_", "", "xr"))


def duct_ends(shape, collar):
    """Both ends of a duct. shape(way): the outline of its bend; collar(x, y, way, more, thick, m, lv): a thin slice of it, across x or across y, `more` larger than the duct."""
    out = []
    for s, end, sign, x in SIDES:
        far = f"{sign}(w / 2 - ra)" if sign else "w / 2 - ra"
        out += [on(f"{end} == 0", [collar(f"{sign}(w / 2 - 0.011)", "ya", 0, 0.022, 0.02, "metal", MID), collar(f"{sign}(w / 2 + 0.0002)", "ya", 0, -0.004, 0.001, "shadow_gap", ALL)]), on(f"{end} == 1", [collar(f"{sign}(w / 2 - 0.006)", "ya", 0, 0.004, 0.012, "metal", MID)]),
                on(f"{end} == 2", [elbow(shape("wall"), f"wall_{s}", x, "ya", "zc - rbw", "skin"), collar(x, "ya", 0, 0.01, 0.02, "metal", MID)]), on(f"{end} == 3", [elbow(shape("down"), f"down_{s}", x, "ya - rb", "zc", "skin"), collar(x, "ya", 0, 0.01, 0.02, "metal", MID), collar(far, "ya - rb", 1, 0.01, 0.02, "metal", MID), collar(far, 0.01, 1, 0.022, 0.02, "metal", MID), collar(far, 0.0001, 1, -0.004, 0.001, "shadow_gap", MID)])]
    return out


SPAN = dict(xl="left_ < 2 ? -w / 2 : -w / 2 + (left_ == 2 ? rbw + raw : rb + ra)", xr="right_ < 2 ? w / 2 : w / 2 - (right_ == 2 ? rbw + raw : rb + ra)", long="xr - xl", xm="(xl + xr) / 2", nj="max(1, ceil(long / 1.2))", nk="max(2, ceil(long / 1.8) + 1)", xk0="xl + min(0.2, long * 0.12)", kp="(long - 2 * min(0.2, long * 0.12)) / (nk - 1)")
collar_round = lambda x, y, across, more, thick, m, lv: lying(f"rr + {more}", thick, x, y, "zc", m, lv) if not across else cyl(f"rr + {more}", thick, [x, v(y, -thick / 2), "zc"], m, lv)
round_duct = recipe("duct_round", "Round duct", M + "duto espiralado de 10 a 63 cm de chapa galvanizada de 0,5 a 0,8 mm, emendas a cada 1,20 a 3,00 m, apoio a cada 1,80 m ou menos, curva com raio de uma vez o diâmetro, difusor de jato a cada 1,00 a 2,00 m", ["w", "hh", "d"],
    [W(3, 1.4, 12, "Comprimento", "Length"), length("dia", "Diâmetro", "Diameter", 0.3, 0.1, 0.6, "z", "wall"), *ENDS("wall", "down"), length("drop", "Descida da ponta", "Drop of the end", 0.7, 0.3, 2.6, "y", when=GOES), count("jets", "Difusores", "Jet diffusers", 2, 0, 10), stuff("skin", "Duto", "Duct", "galvanised", "metal paint"), STEEL("galvanised", "Emendas e suportes", "Joints and brackets")],
    [lying("rr", "long", "xm", "ya", "zc", "skin", ALL), lying("rr + 0.0035", 0.007, "xl + long * (i + 0.5) / nh", "ya", "zc", "skin", NEAR, count="nh"), duct_ends(lambda way: [[f"rb + rr * {a:.4f}", f"rr * {b:.4f}"] for a, b in [(-x, -y) for x, y in cuts(18)] + [(-1, 0)]], collar_round),
     *[cyl("rr", "ya - rb", [f"{sign}(w / 2 - rr)" if sign else "w / 2 - rr", 0, "zc"], "skin", ALL, when=f"{end} == 3") for s, end, sign, x in SIDES], *[disc("rr + 0.03", 0.006, f"{sign}(w / 2 - rr)" if sign else "w / 2 - rr", "ya", B, "metal", MID, when=f"{end} == 2") for s, end, sign, x in SIDES],
     lying("rr + 0.006", 0.05, "xl + long * (i + 1) / nj", "ya", "zc", "metal", MID, count="nj - 1", round=0.002), lying("rr + 0.008", 0.03, "xk0 + kp * i", "ya", "zc", "metal", MID, count="nk"), box(0.03, 0.03, "0.055 + rr * 0.1", ["xk0 + kp * i", "ya - 0.015", "-d / 2 + 0.0275 + rr * 0.05"], "metal", MID, count="nk"), slab(0.05, "min(0.2, rr * 1.4)", 0.006, "xk0 + kp * i", "ya", B, "metal", MID, count="nk", round=0.001), bolts("nk * 2", "xk0 + kp * floor(i / 2)", f"ya + {sx} * min(0.075, rr * 0.5)", B + " + 0.0055", 0.008),
     lathe([["rj * 0.72", "rr * 0.93"], ["rj * 0.72", "rr + 0.045"], ["rj", "rr + 0.075"], ["rj", "rr + 0.1", 0.004], ["rj * 0.9", "rr + 0.1", 0.004], ["rj * 0.5", "rr + 0.06"], [0, "rr + 0.06"]], ["xl + long * (i + 0.5) / nd", "ya", "zc"], "metal", MID, count="nd", turn=[128, 0, 0]), lathe([["rj * 0.44", "rr + 0.0615"], [0, "rr + 0.0615"]], ["xl + long * (i + 0.5) / nd", "ya", "zc"], "shadow_gap", MID, count="nd", turn=[128, 0, 0]), lathe([["rj * 0.26", "rr + 0.062"], ["rj * 0.26", "rr + 0.085", 0.004], [0, "rr + 0.092"]], ["xl + long * (i + 0.5) / nd", "ya", "zc"], "metal", NEAR, count="nd", turn=[128, 0, 0])],
    dict(rr="dia / 2", d="dia + 0.06", ra="rr", raw="rr", rb="rr + 0.055", rbw="rb", zc="d / 2 - rr", hh="dia + (left_ == 3 || right_ == 3 ? max(drop, dia + 0.12) : 0)", ya="hh - rr", **SPAN, nh="max(3, min(16, round(long / 0.28)))", rj="min(0.11, rr * 0.62)", nd="min(jets, max(1, floor(long / 0.45)))"),
    mount="max(0.1, 2.65 - hh)", over=0.12, loose=True, anchors=[anchor("jet", "hand", ["xl + long * (i + 0.5) / nd", "ya - rr", F], count="nd")], facts=[fact("section", "Seção", "Section", "pi * rr * rr", "m2"), fact("air", "Vazão a 5 m/s (m3/h)", "Air at 5 m/s (m3/h)", "round(pi * rr * rr * 1800) * 10")])

collar_box = lambda x, y, across, more, thick, m, lv: box(thick, f"h + 2 * {more}", f"dd + 2 * {more}", [x, v(y, "-h / 2", -more), "zc"], m, lv) if not across else box(f"h + 2 * {more}", thick, f"dd + 2 * {more}", [x, v(y, -thick / 2), "zc"], m, lv)
bend_box = lambda way: (lambda mid, a, b: [[f"{mid} - {a}", f"-{b}"], [f"{mid} + {a}", f"-{b}"], [f"{mid} + {a}", b], [f"{mid} - {a}", b], [f"{mid} - {a}", f"-{b}"]])(*(("rb", "h / 2", "dd / 2") if way == "down" else ("rbw", "dd / 2", "h / 2")))
square_duct = recipe("duct_square", "Rectangular duct", M + "duto de chapa galvanizada de 20 x 15 a 1,00 x 0,60 m, chapa de 0,5 a 0,95 mm com vinco em X, flange de 25 a 35 mm a cada 1,20 m, apoio a cada 1,80 m ou menos, grelha a cada 1,50 a 2,50 m", ["w", "h + dn", "d"],
    [W(3, 1.8, 12, "Comprimento", "Length"), H(0.3, 0.15, 0.6, "Altura do duto", "Duct height"), D(0.41, 0.21, 0.7, "Distância da parede à frente", "Wall to front"), *ENDS("open", "down"), length("drop", "Descida da ponta", "Drop of the end", 0.7, 0.3, 2.4, when=GOES), count("outs", "Grelhas", "Grilles", 1, 0, 6), switch("door", "Porta de inspeção", "Inspection door", True), stuff("skin", "Duto", "Duct", "galvanised", "metal paint"), STEEL("galvanised", "Flanges e suportes", "Flanges and brackets"), stuff("grille", "Grelhas", "Grilles", "alu_white", "metal paint", when="outs > 0")],
    [box("long", "h", "dd", ["xm", "ya - h / 2", "zc"], "skin", ALL), duct_ends(bend_box, collar_box), *[box("h", "ya - rb", "dd", [f"{sign}(w / 2 - h / 2)" if sign else "w / 2 - h / 2", 0, "zc"], "skin", ALL, when=f"{end} == 3") for s, end, sign, x in SIDES], *[slab("dd + 0.05", "h + 0.05", 0.006, f"{sign}(w / 2 - dd / 2)" if sign else "w / 2 - dd / 2", "ya", B, "metal", MID, when=f"{end} == 2") for s, end, sign, x in SIDES],
     box("i % 2 == 0 ? 0.004 : 0.03", "h + (i % 2 == 0 ? 0.056 : 0.02)", "dd + (i % 2 == 0 ? 0.056 : 0.02)", ["xl + long * (floor(i / 2) + 1) / nj", "ya - h / 2 - (i % 2 == 0 ? 0.028 : 0.01)", "zc"], "metal", MID, count="(nj - 1) * 2"), bolts("(nj - 1) * 2", "xl + long * (floor(i / 2) + 1) / nj + 0.002", f"ya + {sx} * (h / 2 + 0.019)", F + " + 0.017", 0.005, t=0.02),
     bar(0.0014, [["-pw / 2 + 0.05", "-h / 2 + 0.02", 0], ["pw / 2 - 0.05", "h / 2 - 0.02", 0]], ["xl + pw * (i + 0.5)", "ya", F], "skin", NEAR, count="nj"), bar(0.0014, [["-pw / 2 + 0.05", "h / 2 - 0.02", 0], ["pw / 2 - 0.05", "-h / 2 + 0.02", 0]], ["xl + pw * (i + 0.5)", "ya", F], "skin", NEAR, count="nj"),
     box(0.03, 0.03, "d", ["xk0 + kp * i", "ya - h / 2 - 0.03", 0], "metal", MID, count="nk"), slab(0.06, 0.16, 0.006, "xk0 + kp * i", "ya - h / 2 - 0.06", B, "metal", MID, count="nk", round=0.001), bar(0.012, [[0, "-0.13", "-d / 2 + 0.008"], [0, "-0.03", "-d / 2 + min(0.3, dd * 0.7)"]], ["xk0 + kp * i", "ya - h / 2", 0], "metal", MID, count="nk"), cyl(0.004, "h + 0.05", ["xk0 + kp * i", "ya - h / 2 - 0.03", "d / 2 + 0.008"], "steel", NEAR, count="nk"), box(0.03, 0.02, 0.05, ["xk0 + kp * i", "ya + h / 2", "d / 2 - 0.01"], "metal", NEAR, count="nk"),
     rim("gl", "gh", 0.022, 0.012, "gx + gs * i", "ya", F, "grille", MID, count="ng", r=0.002, round=0.002), slab("gl - 0.03", "gh - 0.03", 0.001, "gx + gs * i", "ya", F, "shadow_gap", ALL, count="ng"), box("gl - 0.044", 0.009, 0.0025, ["gx + gs * floor(i / nf)", "ya - gh / 2 + 0.022 + (gh - 0.044) * (i % nf + 0.5) / nf - 0.0045", "d / 2 + 0.006"], "grille", MID, count="ng * nf", turn=[-42, 0, 0], hide="left right"),
     on("door", [slab("min(0.26, pw * 0.4)", "h * 0.62", 0.008, "xl + pw * 0.5", "ya", F, "metal", MID, round=0.002, moves="door"), slab(0.03, 0.018, 0.012, f"xl + pw * 0.5 + min(0.13, pw * 0.2) - 0.02", f"ya + {sg} * h * 0.18", F + " + 0.008", "steel", NEAR, count=2, round=0.003, moves="door"), slab("min(0.26, pw * 0.4) - 0.03", "h * 0.62 - 0.03", 0.001, "xl + pw * 0.5", "ya", F, "shadow_gap", NEAR)])],
    dict(dd="d - 0.06", zc="0.03", ra="h / 2", raw="dd / 2", rb="0.055 + h / 2", rbw="0.055 + dd / 2", dn="left_ == 3 || right_ == 3 ? max(drop, h / 2 + rb + 0.06) : 0.18", ya="dn + h / 2", **SPAN, pw="long / nj", gh="clamp(h - 0.08, 0.08, 0.22)", nf="round((gh - 0.044) / 0.016)", ng="min(outs, floor((long - (door ? pw : 0)) / 0.5))", gl="0.4", gs="(long - (door ? pw : 0)) / max(ng, 1)", gx="xr - gs * (ng - 0.5)"),
    mount="max(0.1, 2.6 - h - dn)", over=0.1, loose=True, moving=[dict(id="door", name=two("Porta de inspeção", "Inspection door"), kind="hinge", axis=[0, 1, 0], at=["xl + pw * 0.5 - min(0.13, pw * 0.2)", 0, F], open=-100, seconds=0.8)], facts=[fact("section", "Seção", "Section", "h * dd", "m2"), fact("air", "Vazão a 5 m/s (m3/h)", "Air at 5 m/s (m3/h)", "round(h * dd * 1800) * 10")])

VALVE = ("(w - 2 * rv) * (vx > 1 ? i % vx / max(vx - 1, 1) - 0.5 : 0)", "h / 2 + (h - 2 * rv) * (vy > 1 ? floor(i / vx) / max(vy - 1, 1) - 0.5 : 0)")
grille = recipe("air_grille", "Air grille", M + "grelha de alumínio de 20 x 10 a 1,20 x 0,60 m, moldura de 25 a 32 mm, aletas a cada 15 a 20 mm que giram; difusor linear de 1 a 4 frestas de 19 mm; válvula redonda de 10 a 20 cm", ["w", "h", 0.03],
    [W(0.5, 0.15, 2.4), H(0.3, 0.1, 1.2), choice("form", "Tipo", "Type", "supply", ("supply", "Insuflamento, aletas móveis", "Supply, adjustable blades"), ("egg", "Retorno, colmeia", "Return, egg crate"), ("slot", "Linear, de frestas", "Linear slots"), ("valve", "Válvula redonda", "Round valve")), angle("tilt", "Inclinação das aletas", "Blade angle", 30, 0, 45, step=5, when="form == 0"), stuff("metal", "Metal", "Metal", "alu_white", "metal paint plastic")],
    [on("form < 3", [prism(0.012, rect("w", "h", 0.004), [0, "h / 2", -0.009], "metal", ALL, holes=[rect("w - 0.056", "h - 0.056")], round=0.003), slab("w - 0.05", "h - 0.05", 0.001, 0, "h / 2", -0.015, "shadow_gap", ALL), bolts("2", f"{sg} * (w / 2 - 0.014)", "h / 2", -0.0032, 0.004, t=0.0015)]),
     box("w - 0.057", "0.016", 0.002, [0, "0.028 + (h - 0.056) * (i + 0.5) / nv - 0.008", -0.0035], "metal", MID, count="form == 0 ? nv : 0", turn=["-tilt", 0, 0], hide="left right", moves="blades"), box(0.002, "h - 0.057", 0.004, ["-w / 2 + 0.028 + (w - 0.056) * (i + 1) / (nu + 1)", 0.0285, -0.0115], "metal", NEAR, count="form == 0 ? nu : 0", hide="top bottom"), box("w - 0.057", "h - 0.057", 0.004, [0, 0.0285, -0.011], "plastic_grey", FAR, when="form < 2"),
     box("w - 0.057", 0.0018, 0.012, [0, "0.028 + (h - 0.056) * (i + 1) / (ey + 1)", -0.0075], "metal", MID, count="form == 1 ? ey : 0", hide="left right"), box(0.0018, "h - 0.057", 0.0115, ["-w / 2 + 0.028 + (w - 0.056) * (i + 1) / (ex + 1)", 0.0285, -0.0075], "metal", MID, count="form == 1 ? ex : 0", hide="top bottom"),
     box("w - 0.057", 0.014, 0.014, [0, "0.028 + (h - 0.056) * (i + 1) / (ns + 1) - 0.007", -0.0075], "metal", ALL, count="form == 2 ? ns : 0", hide="left right", round=0.002), box("w - 0.06", 0.004, 0.009, [0, "0.028 + (h - 0.056) * (i + 0.5) / (ns + 1) - 0.002", -0.01], "metal", NEAR, count="form == 2 ? ns + 1 : 0", turn=[-35, 0, 0], hide="left right"),
     on("form == 3", [lathe([["rv", 0], ["rv", 0.004, 0.002], ["rv * 0.86", 0.014, 0.004], ["rv * 0.72", 0.014, 0.004], ["rv * 0.66", 0.002]], [*VALVE, -0.015], "metal", MID, count="vx * vy", turn=[90, 0, 0]), disc("rv * 0.7", 0.001, *VALVE, -0.015, "shadow_gap", MID, count="vx * vy"), lathe([[0.006, 0.0], [0.006, 0.012], ["rv * 0.6", 0.016, 0.003], ["rv * 0.5", 0.024, 0.004], [0, 0.028]], [*VALVE, -0.0145], "metal", MID, count="vx * vy", turn=[90, 0, 0]), disc("rv", 0.012, *VALVE, -0.015, "metal", FAR, count="vx * vy"), disc("rv * 0.72", 0.001, *VALVE, -0.003, "shadow_gap", FAR, count="vx * vy")])],
    dict(nv="max(2, min(60, round((h - 0.056) / 0.018)))", nu="round((w - 0.056) / 0.03)", ey="round((h - 0.056) / 0.0165)", ex="min(140, round((w - 0.056) / 0.0165))", ns="max(1, round((h - 0.056) / 0.034) - 1)", rv="min(w, h) / 2", vx="max(1, floor(w / h + 0.01))", vy="max(1, floor(h / w + 0.01))"),
    mount=2.2, fixed="z", loose=True, moving=[dict(id="blades", name=two("Aletas", "Blades"), kind="hinge", axis=[1, 0, 0], each="form == 0 ? nv : 0", at=[0, "0.028 + (h - 0.056) * (i + 0.5) / nv", -0.0035], open="tilt - 78", seconds=1, say=dict(pt=["Fechar", "Abrir"], en=["Close", "Open"]))], facts=[fact("free", "Área livre", "Free area", "(form == 3 ? vx * vy * pi * rv * rv * 0.3 : (w - 0.056) * (h - 0.056) * (form == 2 ? 0.5 : 0.75))", "m2")])

if __name__ == "__main__":
    save(split, condenser, window_ac, cassette, double, ceiling_fan, extractor, round_duct, square_duct, grille)
