"""The bedroom: beds with their bedding, bedside table, wardrobe, closet, vanity, mirror, coat rack and chest. Usage: python tools/families/bedroom.py"""
import math
import random

from parts import *
from pillows import pillow, propped

M = "Market sizes: "
W = lambda d, lo, hi, pt="Largura", en="Width": length("w", pt, en, d, lo, hi, "x")
D = lambda d, lo, hi, pt="Profundidade", en="Depth": length("d", pt, en, d, lo, hi, "z")
H = lambda d, lo, hi, pt="Altura", en="Height": length("h", pt, en, d, lo, hi, "y")
FRAME = lambda d="walnut_warm", pt="Estrutura", en="Frame", kinds="wood paint metal": stuff("frame", pt, en, d, kinds)
DUVET = lambda d="cotton_petrol", pt="Edredom", en="Duvet", id="duvet_m": stuff(id, pt, en, d, "fabric")
LINEN = lambda d="cotton_white": stuff("linen_m", "Lençol e fronhas", "Sheets and pillowcases", d, "fabric")
ACCENT = lambda d="cloth_mustard", when=None: stuff("accent", "Manta e almofadas", "Throw and cushions", d, "fabric", when)
CLOTHES = ["cotton_navy", "cotton_white", "cloth_terracotta", "cotton_petrol", "cloth_graphite", "cotton_rose", "cotton_sand", "cloth_olive", "cotton_grey", "cotton_white"]


def across(parts, way=1):
    """The same parts with their depth along x: what looked to +z looks to +x (`way` 1) or -x (-1), and what ran along x runs along z."""
    side = {"front": "right" if way > 0 else "left", "back": "left" if way > 0 else "right", "right": "front", "left": "back"}
    flip = lambda q: q if way > 0 else f"-({q})"
    out = []
    for p in flat_list(parts):
        x, y, z = p["at"]
        q = {**p, "at": [flip(z), y, x]}
        if p["shape"] in ("box", "puff"):
            q["size"] = [p["size"][2], p["size"][1], p["size"][0]]
        if "path" in p:
            q["path"] = [[flip(c), b, a] for a, b, c in p["path"]]
        if "hide" in p:
            q["hide"] = [side.get(s, s) for s in p["hide"]]
        if "grain" in p:
            q["grain"] = {"x": "z", "z": "x"}.get(p["grain"], p["grain"])
        if p["shape"] == "prism" and p.get("turn", [0])[0] == -90:  # an outline seen from above
            q["turn"] = [-90, 90 * way, 0]
        elif p["shape"] == "prism" and isinstance(p.get("turn", [0])[0], str):  # the case of a pillow
            q["turn"] = [p["turn"][0], f"{90 * way} - ({p['turn'][1]})", 0]
        elif p["shape"] == "prism":  # an outline drawn along x stands across it now
            q["turn"] = [0, 0 if way > 0 else 180, 0]
        elif p["shape"] == "cyl" and "turn" in p:  # a rod that lay along x lies along z
            q["turn"] = [90, 0, 0]
        elif "turn" in p:
            q["turn"] = [0, f"-({p['turn'][1]})", f"{'-' if way > 0 else ''}({p['turn'][0]})"]
        out.append(q)
    return out


# ------------------------------------------------------------------ bedding: the head of a bed is at -z
def mattress(w, l, t, y, z):
    """A mattress with the cord of its upper edge; y: its underside, z: its middle."""
    ring = [[f"-({w}) / 2 + 0.012", 0, f"-({l}) / 2 + 0.012"], [f"({w}) / 2 - 0.012", 0, f"-({l}) / 2 + 0.012"], [f"({w}) / 2 - 0.012", 0, f"({l}) / 2 - 0.012"], [f"-({w}) / 2 + 0.012", 0, f"({l}) / 2 - 0.012"]]
    return [box(w, t, l, [0, y, z], "linen_m", ALL, round=0.032), bar(0.0045, ring + ring[:1], [0, v(y, t, -0.011), z], "linen_m", NEAR)]


def hem():
    """A loose duvet seen from above, half its width and half its length being 1: how far each point of its edge stands off that rectangle, in metres. It ripples more the
    farther it hangs from the pillows; its two foot corners are round."""
    chance, out = random.Random(5), []
    swell = lambda k, most: most * (math.sin(k * 1.75) * (0.55 + 0.45 * chance.random()) + 0.25 * chance.random())
    side = [(1 - 2 * k / 25, swell(k, 0.004 + 0.009 * k / 25)) for k in range(24)]
    out += [(-1, u, -off, 0) for u, off in side]
    out += [(-1, -1, 0.065 - 0.065 * math.sin(math.radians(a)), 0.065 - 0.065 * math.cos(math.radians(a))) for a in (90, 67, 45, 22, 0)]
    out += [(2 * k / 18 - 1, -1, 0, -swell(k + 7, 0.012)) for k in range(3, 16)]
    out += [(1, -1, -0.065 + 0.065 * math.sin(math.radians(a)), 0.065 - 0.065 * math.cos(math.radians(a))) for a in (0, 22, 45, 67, 90)]
    return out + [(1, u, off, 0) for u, off in ((1 - 2 * k / 25, swell(k + 3, 0.004 + 0.009 * k / 25)) for k in range(23, -1, -1))]


HEM = hem()
hem_points = lambda ripple: [[f"{x:g} * hw_ + {dx * ripple:.4f}", f"{y:.4f} * hl_ + {dy * ripple:.4f}"] for x, y, dx, dy in HEM]


def duvet(w, top, low, z0, z1, m="duvet_m", ripple=1.0):
    """A duvet from z0 (near the pillows) to z1, loose over the mattress and down its sides, full in its middle; the sheet is turned back over its upper edge. top: the top of the
    mattress, low: the hem; `ripple`: less where a frame holds it in."""
    middle, size = f"(({z0}) + ({z1})) / 2", dict(hw_=f"({w}) / 2", hl_=f"(({z1}) - ({z0})) / 2")
    return [upright(hem_points(ripple), f"({top}) + 0.045 - ({low})", [0, low, middle], m, MID, let=size, round=0.06 if ripple == 1 else 0.035), puff(f"({w}) - 0.2", 0.11, f"({z1}) - ({z0}) - 0.2", [0, v(top, -0.026), middle], m, NEAR, round=0.04, crown=0.048), box(w, f"({top}) + 0.05 - ({low})", f"({z1}) - ({z0})", [0, low, middle], m, FAR),
            puff(v(w, 0.02 if ripple == 1 else 0.012), f"({top}) + 0.072 - ({low})", 0.27, [0, v(low, 0.012), v(z0, 0.085)], "linen_m", ALL, round=0.05, crown=0.014)]


def pillows(w, y, z0, rows=2):
    """Pillows by the width of the bed: two to each sleeper leaning on the headboard, one before the other, or a single one lying flat. y: the top of the mattress, z0: its head end."""
    each = f"(({w}) / np)"
    kw = dict(let=dict(np=f"max(1, round(({w}) / 0.8))"), count=f"max(1, round(({w}) / 0.8))")
    wide, x = f"min(0.68, {each} - 0.03)", f"-({w}) / 2 + {each} * (i + 0.5)"
    if rows == 1:
        return [box(wide, 0.14, 0.38, [x, y, v(z0, 0.25)], "linen_m", FAR, **kw), pillow(wide, 0.46, 0.17, [x, v(y, 0.045), v(z0, 0.275)], "linen_m", "2 + 2 * rand(i + 40)", "4 * rand(i + 41) - 2", **kw)]
    return [box(wide, 0.34, 0.36, [x, y, v(z0, 0.24)], "linen_m", FAR, **kw), propped(wide, 0.46, 0.17, x, y, v(z0, 0.27), "linen_m", "59 + 2 * rand(i + 42)", "3 * rand(i + 43) - 1.5", **kw), propped(wide, 0.46, 0.18, x, y, v(z0, 0.475), "linen_m", "51 + 4 * rand(i + 40)", "7 * rand(i + 41) - 3.5", **kw)]


def dressing(w, top, z0, z1, most=3):
    """What a bed is dressed with: loose cushions before the pillows and a throw over its foot."""
    many, small = f"({w}) > 1.2 ? {most} : 1", "(nc == 3 && i == 1)"  # a long one lies between two square ones
    return [propped(f"{small} ? 0.5 : 0.44", f"{small} ? 0.31 : 0.44", 0.16, "(i - (nc - 1) / 2) * (nc == 2 ? 0.52 : 0.43)", v(top, 0.045), v(z0, f"{small} ? 0.83 : 0.7"), "accent", f"{small} ? 52 : 57", "(i - (nc - 1) / 2) * -5 + 3 * rand(i + 50)", let=dict(nc=many), count=many),
            puff(v(w, 0.042), 0.25, 0.52, [0, v(top, 0.104, -0.25), v(z1, -0.42)], "accent", ALL, turn=[0, 1.2, 0], round=0.055, crown=0.018)]


# ------------------------------------------------------------------ beds on the floor
HEAD = lambda d: choice("head", "Cabeceira", "Headboard", d, ("panel", "Painel", "Panel"), ("slats", "Ripas", "Slats"), ("soft", "Estofada", "Upholstered"), ("none", "Sem", "None"))


def headboard(w, tall, z, foot):
    """The headboards of `head`: z is the wall side, `foot` where the slats and the upholstery begin."""
    n, m_ = f"max(2, round(({w}) / 0.24))", f"max(4, round((({w}) - 0.1) / 0.09))"
    e, hw = f"(({w}) / {n})", f"(({w}) / {n} / 2 - 0.0015)"
    return [on("head == 0", [box(w, tall, 0.032, [0, 0, v(z, 0.016)], "frame", ALL, round=0.004, grain="x"), box(v(w, 0.02), 0.022, 0.06, [0, tall, v(z, 0.03)], "frame", ALL, round=0.005, grain="x"), box(f"({w}) - 0.16", f"({tall}) - ({foot}) - 0.1", 0.012, [0, v(foot, 0.05), v(z, 0.0355)], "frame", MID, round=0.004, grain="x")]),
            on("head == 1", [box(0.05, tall, 0.036, [f"{sg} * (({w}) - 0.05) / 2", 0, v(z, 0.018)], "frame", ALL, count=2, round=0.004, grain="y"), box(f"({w}) - 0.1", 0.06, 0.03, [0, f"i == 0 ? ({tall}) - 0.075 : ({foot})", v(z, 0.018)], "frame", ALL, count=2, round=0.004, hide="left right", grain="x"), box(0.045, f"({tall}) - 0.135 - ({foot})", 0.016, [f"-(({w}) - 0.1) / 2 + (({w}) - 0.1) * (i + 0.5) / {m_}", v(foot, 0.06), v(z, 0.018)], "frame", MID, count=m_, round=0.003, hide="top bottom", grain="y"), box(f"({w}) - 0.1", f"({tall}) - 0.135 - ({foot})", 0.014, [0, v(foot, 0.06), v(z, 0.018)], "frame", FAR)]),
            on("head == 2", [box(f"({w}) - 0.006", v(tall, -0.006), 0.03, [0, 0, v(z, 0.015)], "cloth", ALL, round=0.004), upright([[f"-{hw}", -0.036, 0, 0.028], [hw, -0.036], [hw, 0.0], [f"-{hw}", 0.0]], f"({tall}) - ({foot})", [f"-({w}) / 2 + {e} * (i + 0.5)", foot, v(z, 0.029)], "cloth", MID, count=n, round=0.018), box(w, f"({tall}) - ({foot})", 0.05, [0, foot, v(z, 0.05)], "cloth", FAR)])]


def bed_base(w, l, under, z):
    """What holds the mattress, by `base`: 0 a frame on legs, 1 an upholstered box, 2 a closed frame. under: the underside of the mattress; z: the middle of the base."""
    k = dict(lg="base == 2 ? 0.05 : 0.13")
    return [box(0.026, f"({under}) + 0.045 - lg", l, [f"{sg} * (({w}) - 0.026) / 2", "lg", z], "frame", ALL, let=k, count="base == 0 ? 2 : 0", round=0.004, grain="z"), box(f"({w}) - 0.052", f"({under}) + 0.045 - lg", 0.026, [0, "lg", v(z, f"({l}) / 2 - 0.013")], "frame", ALL, let=k, when="base != 1", round=0.004, grain="x", hide="left right"),
            on("base == 0", [box(f"({w}) - 0.053", 0.02, 0.07, [0, v(under, -0.021), v(z, f"-({l}) / 2 + 0.06 + (({l}) - 0.12) * i / (nl - 1)")], "pine", NEAR, let=dict(nl=f"max(4, round(({l}) / 0.16))"), count=f"max(4, round(({l}) / 0.16))", hide="left right"), cyl(0.017, 0.13, [f"{sx} * (({w}) / 2 - 0.05)", 0, v(z, f"{sz} * (({l}) / 2 - 0.09)")], "frame", ALL, count=4, top=0.025, grain="y"), cyl(0.02, 0.13, [0, 0, v(z, f"{sg} * ({l}) / 6")], "frame", NEAR, count=f"({w}) > 1.2 ? 2 : 0"), box(0.05, 0.06, f"({l}) - 0.06", [0, 0.13, z], "frame", MID, when=f"({w}) > 1.2", hide="front back")]),
            on("base == 1", [box(f"({w}) - 0.03", f"({under}) - 0.06", l, [0, 0.06, z], "cloth", ALL, round=0.016), cyl(0.022, 0.061, [f"{sx} * (({w}) / 2 - 0.09)", 0, v(z, f"{sz} * (({l}) / 2 - 0.09)")], "frame", MID, count=4, top=0.028)]),
            on("base == 2", [box(f"({w}) - 0.08", 0.05, f"({l}) - 0.08", [0, 0, v(z, -0.02)], "shadow_gap", MID, hide="top bottom"), box(w, 0.045, f"({l}) - 0.027", [0, under, v(z, -0.0135)], "frame", ALL, round=0.003, grain="z"), box(f"({w}) - 0.045", 0.018, f"({l}) - 0.03", [0, 0.0505, v(z, -0.013)], "frame", MID)])]


def side_drawers():
    """Big drawers that slide out from under a wide bed, on both sides."""
    side, lz, zz = "(k % 2 == 0 ? -1 : 1)", "((zf - z0 - 0.03) / nz)", "z0 + (zf - z0 - 0.03) / nz * (floor(k / 2) + 0.5)"
    k = dict(k="i", nz="max(1, round((zf - z0) / 1.0))", bx="min(0.56, w / 2 - 0.06)", bh="under - 0.055")
    n, kw = "base == 2 ? max(1, round((zf - z0) / 1.0)) * 2 : 0", dict(moves="drawer")
    return [box(0.018, "bh - 0.006", f"{lz} - 0.006", [f"{side} * (w / 2 - 0.009)", 0.055, zz], "frame", ALL, let=k, count=n, round=0.002, grain="z", **kw), box(0.0012, 0.022, 0.2, [f"{side} * (w / 2 + 0.0002)", "under - 0.045", zz], "shadow_gap", NEAR, let=k, count=n, **kw),
            box("bx", "bh * 0.7", 0.012, [f"{side} * (w / 2 - 0.018 - bx / 2)", 0.075, f"{zz} + {sx} * ({lz} / 2 - 0.025)"], "pine", NEAR, let={**k, "k": "floor(i / 2)"}, count=f"({n}) * 2", hide="bottom", grain="x", **kw), box("bx - 0.002", 0.01, f"{lz} - 0.05", [f"{side} * (w / 2 - 0.018 - bx / 2)", 0.075, zz], "pine", NEAR, let=k, count=n, **kw), box(0.012, "bh * 0.7", f"{lz} - 0.062", [f"{side} * (w / 2 - 0.018 - bx + 0.006)", 0.075, zz], "pine", NEAR, let=k, count=n, hide="bottom", **kw)], \
        dict(id="drawer", name=two("Gavetas", "Drawers"), kind="slide", axis=["i % 2 == 0 ? -1 : 1", 0, 0], each="max(1, round((zf - z0) / 1.0)) * 2", open=0.45, seconds=0.8, when="base == 2")


def trundle():
    """A second bed on wheels under a narrow one."""
    kw = dict(when="base == 2", moves="lower")
    zm, long = "(z0 + zf - 0.03) / 2", "zf - z0 - 0.036"
    return [box(0.018, "under - 0.05", long, ["-w / 2 + 0.009", 0.05, zm], "frame", ALL, round=0.002, grain="z", when="base == 2"), box(0.018, "under - 0.062", long, ["w / 2 - 0.009", 0.055, zm], "frame", ALL, round=0.002, grain="z", **kw), box(0.0012, 0.022, 0.3, ["w / 2 + 0.0002", "under - 0.045", zm], "shadow_gap", NEAR, **kw), box("w - 0.06", 0.02, f"{long} - 0.04", [-0.004, 0.056, zm], "pine", MID, **kw), puff("w - 0.09", 0.12, f"{long} - 0.06", [-0.004, 0.077, zm], "linen_m", MID, round=0.03, crown=0.006, seam=0.004, **kw),
            cyl(0.02, 0.024, [f"{sx} * (w / 2 - 0.1)", 0.008, f"{zm} + {sz} * (zf - z0 - 0.3) / 2"], "plastic_black", NEAR, count=4, turn=[0, 0, 90], **kw)], dict(id="lower", name=two("Cama de baixo", "Lower bed"), kind="slide", axis=[1, 0, 0], each=1, open="w - 0.05", seconds=1, when="base == 2")


def bed_like(id, en, source, w, h, wide, third, slide, today, duvet_c, accent_c, head):
    """A bed on the floor, for one or for two. `third`: what else its base may be; `slide`: (parts, moving) of what comes out from under it."""
    double = wide[1] > 1.3
    return recipe(id, en, source, ["w", "max(h + 0.46, head == 3 ? 0 : tall + 0.02)", "l"], [W(w, *wide), length("l", "Comprimento", "Length", 2.0, 1.7, 2.3, "z"), H(h, 0.42, 0.75, "Altura do colchão", "Mattress height"), length("tall", "Altura da cabeceira", "Headboard height", 1.1, 0.9, 1.6, step=0.01, when="head < 3"), HEAD(head), choice("base", "Base", "Base", "legs", ("legs", "Pés", "Legs"), ("box", "Box estofado", "Upholstered box"), third), switch("dressed", "Almofadas e manta", "Cushions and throw", True), FRAME(), CLOTH("cloth_sand", "Estofado", "Upholstery", when="head == 2 || base == 1"), DUVET(duvet_c), LINEN(), ACCENT(accent_c, "dressed")],
        plain_today([headboard("w", "tall", "-l / 2", "under"), bed_base("w", "zf - z0", "under", "(z0 + zf) / 2"), slide[0], mattress("mw", "zf - z0 - 0.032", "h - under", "under", "(z0 + zf) / 2 - 0.0145"), duvet("w + 0.03", "h", "under - 0.02", "z0 + 0.5", "zf + 0.012"), pillows("mw", "h", "z0"), on("dressed", dressing("w + 0.03", "h", "z0", "zf"))],
                    puff("mw / np - 0.05", 0.17, 0.44, ["-mw / 2 + mw / np * (i + 0.5)", "h", "z0 + 0.25"], "linen_m", count="np"), puff(0.42, 0.36, 0.12, ["(i - (np - 1) / 2) * 0.5", "h + 0.05", "z0 + 0.53"], "accent", count="np"), puff("w + 0.05", 0.23, 0.5, [0, "h - 0.157", "zf - 0.4"], "accent", round=0.045)),
        dict(hz="head == 3 ? 0.005 : head == 2 ? 0.095 : head == 0 ? 0.043 : 0.037", z0="-l / 2 + hz", zf="l / 2 - 0.012", under="h - clamp(h * 0.42, 0.18, 0.26)", mw="w - 0.062", np="max(1, round(mw / 0.8))"), over=0.06, clear=dict(left=0.6, right=0.6) if double else dict(right=0.6), today=dict(kind=today, set=dict(w=w, l=2.0, h=h, head="panel")), moving=[slide[1]],
        anchors=[anchor("sleep", "lie", ["(i - 0.5) * mw / 2" if double else 0, "h + 0.03", "z0 + 1"], 0, count=2 if double else 1), anchor("side", "sit", [f"{sg} * (w / 2 - 0.2)", "h + 0.05", "z0 + 1.1"], "i == 0 ? -90 : 90", count=2)], facts=[fact("places", "Lugares", "Sleeps", "2" if double else "1 + (base == 2)")])


bed = bed_like("bed", "Double bed", M + "double mattress 1.38 x 1.88 m, queen 1.58 x 1.98 m, king 1.93 x 2.03 m, 45 to 60 cm from floor to top; headboard of 1.00 to 1.40 m; pillow of 50 x 70 cm", 1.6, 0.55, (1.38, 2.2), ("drawers", "Com gavetas", "With drawers"), side_drawers(), "bed", "cotton_petrol", "cloth_mustard", "soft")
single = bed_like("single_bed", "Single bed", M + "single mattress 0.88 x 1.88 m, large single 1.08 x 2.03 m, 45 to 55 cm from floor to top; trundle bed with a mattress of 12 cm", 0.9, 0.5, (0.8, 1.28), ("trundle", "Cama auxiliar", "Trundle bed"), trundle(), "singlebed", "cotton_rose", "cloth_terracotta", "slats")

# ------------------------------------------------------------------ canopy bed
FOLDS = 3  # a gathered curtain seen from above: its front in waves, its back in the same waves
wave = lambda y, way: [[f"u * {way * (a / (FOLDS * 2) - 0.5):.4f}", y, 0, 0.012 if a % 2 == 0 else -0.012] for a in range(FOLDS * 2)]
folds = wave(-0.008, 1) + [["u / 2", -0.008]] + wave(0, -1) + [["-u / 2", 0]]


def curtain(u, h, at, count):
    """A gathered curtain u wide and h high; at: the middle of its hem."""
    k = dict(let=dict(u=u), count=count)
    return [upright(folds, h, at, "drape", NEAR, **k), box(u, h, 0.02, at, "drape", FROM_MID, hide="top bottom", **k)]


canopy = recipe("canopy_bed", "Canopy bed", M + "queen mattress 1.58 x 1.98 m, posts of 5 to 7 cm and 2.00 to 2.30 m high, curtain with twice the width in pleats", ["w", "h", "l"], [W(1.72, 1.45, 2.3), length("l", "Comprimento", "Length", 2.12, 1.95, 2.4, "z"), H(2.1, 1.85, 2.5), length("sleep_h", "Altura do colchão", "Mattress height", 0.58, 0.45, 0.75, step=0.01), choice("sides", "Cortinas", "Curtains", "corners", ("corners", "Nos quatro cantos", "At the four corners"), ("head", "Só na cabeceira", "At the head only"), ("none", "Sem", "None")), switch("roof", "Tecido por cima", "Cloth overhead", True), switch("dressed", "Almofadas e manta", "Cushions and throw", True), FRAME("walnut_warm"), stuff("drape", "Tecido das cortinas", "Curtain cloth", "linen", "fabric", "sides < 2 || roof"), DUVET("cotton_sand"), LINEN(), ACCENT("cloth_wine", "dressed")],
    [box("ps", "h", "ps", [f"{sx} * (w - ps) / 2", 0, f"{sz} * (l - ps) / 2"], "frame", ALL, count=4, round=0.006, grain="y"), box("w - 2 * ps", 0.05, 0.036, [0, "h - 0.06", f"{sg} * (l - ps) / 2"], "frame", ALL, count=2, round=0.004, hide="left right", grain="x"), box(0.036, 0.05, "l - 2 * ps", [f"{sg} * (w - ps) / 2", "h - 0.06", 0], "frame", ALL, count=2, round=0.004, hide="front back", grain="z"),
     box("w - 2 * ps", 0.2, 0.03, [0, "under - 0.15", "l / 2 - ps / 2"], "frame", ALL, round=0.004, hide="left right", grain="x"), box(0.03, 0.2, "l - 2 * ps", [f"{sg} * (w - ps) / 2", "under - 0.15", 0], "frame", ALL, count=2, round=0.004, hide="front back", grain="z"),
     box("w - 2 * ps", "min(1.25, h - 0.5) - under + 0.15", 0.024, [0, "under - 0.15", "-l / 2 + ps / 2"], "frame", ALL, round=0.003, hide="left right", grain="x"), box("w - 2 * ps", 0.05, 0.045, [0, "min(1.25, h - 0.5)", "-l / 2 + ps / 2"], "frame", MID, round=0.005, hide="left right", grain="x"),
     mattress("mw", "l - 2 * ps - 0.03", "sleep_h - under", "under", 0), duvet("mw + 0.02", "sleep_h", "under + 0.055", "z0 + 0.5", "l / 2 - ps + 0.006", ripple=0.4), pillows("mw", "sleep_h", "z0"), on("dressed", dressing("mw + 0.022", "sleep_h", "z0", "l / 2 - ps", 1)),
     curtain(0.36, "h - 0.075", [f"{sx} * (w / 2 - ps - 0.19)", 0.015, "i < 2 ? -l / 2 + ps / 2 + 0.045 : l / 2 - 0.004"], "sides == 0 ? 4 : sides == 1 ? 2 : 0"),
     sheet(0.004, [["-(w - ps) / 2 + 0.02", 0, "z1"], ["(w - ps) / 2 - 0.02", 0, "z1"], ["(w - ps) / 2 - 0.02", 0, "z2"], ["-(w - ps) / 2 + 0.02", 0, "z2"]], [0, "h - 0.004", 0], "drape", ALL, sag=0.09, let=dict(z1="-(l - ps) / 2 + (l - ps) * i / 2", z2="-(l - ps) / 2 + (l - ps) * (i + 1) / 2"), count="roof ? 2 : 0")],
    dict(ps="0.06", under="sleep_h - 0.22", z0="-l / 2 + ps * 0.7", mw="w - 2 * ps - 0.012"), clear=dict(left=0.6, right=0.6), over=0.04, anchors=[anchor("sleep", "lie", ["(i - 0.5) * mw / 2", "sleep_h + 0.03", "z0 + 1"], 0, count=2), anchor("side", "sit", [f"{sg} * (mw / 2 - 0.2)", "sleep_h + 0.05", "z0 + 1.1"], "i == 0 ? -90 : 90", count=2)], facts=[fact("places", "Lugares", "Sleeps", "2")])


# ------------------------------------------------------------------ beds up high: they lie along x, the wall behind, the ladder in front
def berth(y, guard=None, m="duvet_m"):
    """One bed between the posts of a tall one, its head at -x. y: the underside of its mattress; `guard`: how many boards stop a fall."""
    inner = "w - 2 * ps"
    bed_ = [box(inner, 0.13, 0.026, [0, v(y, -0.09), "i == 0 ? zm + db / 2 - ps / 2 : zm - db / 2 + ps / 2"], "frame", ALL, count=2, round=0.003, hide="left right", grain="x"), box(0.026, 0.13, "db - 2 * ps", [f"{sg} * (w - ps) / 2", v(y, -0.09), "zm"], "frame", ALL, count=2, round=0.003, hide="front back", grain="z"), box(inner, 0.018, "db - ps - 0.026", [0, v(y, -0.019), "zm"], "pine", ALL, hide="left right", grain="x")]
    soft = across(mattress("md", f"{inner} - 0.02", 0.14, y, 0) + duvet("md + 0.012", v(y, 0.14), v(y, 0.045), "-w / 2 + ps + 0.48", "w / 2 - ps + 0.005", m, 0.4) + pillows("md", v(y, 0.14), "-w / 2 + ps - 0.02", 1))
    for p in soft:
        p["at"] = [p["at"][0], p["at"][1], v(p["at"][2], "zm")]
    boards = []
    if guard:
        high, step, far = (0.07, 0.12, 0.21) if guard == 3 else (0.08, 0.13, 0.11)
        row = lambda q: v(y, f"{step} * floor(i / {q}) + 0.09")  # the foot of each board
        boards = [box(inner, 0.19, 0.02, [0, v(y, far), f"zm + {sg} * (db - ps) / 2"], "frame", FAR, count=2), box(0.02, 0.19, "db - 2 * ps", [f"{sg} * (w - ps) / 2", v(y, far), "zm"], "frame", FAR, count=2),
                  box(inner, high, 0.02, [0, row(1), "zm - db / 2 + ps / 2"], "frame", MID, count=guard, round=0.003, hide="left right", grain="x"), box(0.02, high, "db - 2 * ps", [f"{sx} * (w - ps) / 2", row(2), "zm"], "frame", MID, count=f"({guard}) * 2", round=0.003, hide="front back", grain="z"),
                  box(f"{inner} - gate - 0.004", high, 0.02, ["-side_ * gate / 2", row(1), "zm + db / 2 - ps / 2"], "frame", MID, count=guard, round=0.003, grain="x"), box(0.04, f"{step * guard + 0.04 - (step - high):.3g}", 0.03, ["side_ * (w / 2 - ps - gate - 0.02)", v(y, 0.04), "zm + db / 2 - ps / 2 + 0.002"], "frame", MID, round=0.003, grain="y")]
    return bed_ + soft + boards


def ladder(top):
    """A ladder in front of the frame, by the gate of the guard: a step every 25 cm."""
    x = "side_ * (w / 2 - ps - gate / 2)"
    return [box(0.034, f"({top})", 0.045, [f"{x} + {sg} * (gate / 2 - 0.017)", 0, "d / 2 - 0.0225"], "frame", ALL, count=2, round=0.004, grain="y"), box("gate - 0.068", 0.026, 0.05, [x, "0.25 * (i + 1)", "d / 2 - 0.0255"], "frame", MID, count=f"floor((({top}) - 0.12) / 0.25)", round=0.004, hide="left right", grain="x")]


POSTS = box("ps", "h", "ps", [f"{sx} * (w - ps) / 2", 0, f"zm + {sz} * (db - ps) / 2"], "frame", ALL, count=4, round=0.006, grain="y")
HIGH = dict(ps="0.06", db="d - 0.047", zm="-0.0235", md="db - 0.12", gate="0.42", side_="side == 0 ? -1 : 1")
SIDE = choice("side", "Escada", "Ladder", "right", ("left", "À esquerda", "On the left"), ("right", "À direita", "On the right"))
LONG = length("w", "Comprimento", "Length", 2.04, 1.85, 2.3, "x")

drawer_x, front_z = "-side_ * gate / 2 + dw * (i - 0.5)", "zm + db / 2 - ps / 2 + 0.004"  # the drawers keep clear of the ladder
bunk = recipe("bunk_bed", "Bunk bed", M + "single mattress 0.88 x 1.88 m up to 14 cm high, 85 to 95 cm between the beds, rail 16 cm or more above the mattress, gaps of up to 7.5 cm, a step every 25 cm", ["w", "h", "d"], [LONG, D(1.0, 0.85, 1.5), H(1.86, 1.65, 2.1), SIDE, switch("lower", "Gavetões embaixo", "Drawers below", False), FRAME("oak_natural"), DUVET("cotton_petrol", "Edredom de cima", "Upper duvet"), DUVET("cotton_mustard", "Edredom de baixo", "Lower duvet", "second"), LINEN()],
    [POSTS, berth("up", guard=2), berth("low_", m="second"), ladder("up + 0.32"),
     on("lower", [box("gate - 0.006", 0.28, 0.018, ["side_ * (w / 2 - ps - gate / 2)", 0.03, front_z], "frame", ALL, round=0.002, grain="x"), box("dw - 0.006", 0.28, 0.018, [drawer_x, 0.03, front_z], "frame", ALL, count=2, round=0.002, grain="x", moves="drawer"), box("dw - 0.085", 0.01, "db - 0.174", [drawer_x, 0.038, "zm + 0.005"], "pine", NEAR, count=2, moves="drawer"),
        box(0.012, 0.2, "db - 0.16", [f"-side_ * gate / 2 + dw * (floor(i / 2) - 0.5) + {sx} * (dw / 2 - 0.036)", 0.036, "zm"], "pine", NEAR, count=4, moves="drawer", grain="z"), box("dw - 0.0845", 0.2, 0.012, [drawer_x, 0.036, "zm - (db - 0.16) / 2 + 0.007"], "pine", NEAR, count=2, moves="drawer"), box(0.16, 0.018, 0.001, [drawer_x, 0.26, "zm + db / 2 - ps / 2 + 0.0134"], "shadow_gap", NEAR, count=2, moves="drawer")])],
    dict({**HIGH, "ps": "0.08"}, up="h - 0.35", low_="0.42", dw="(w - 2 * ps - gate) / 2"), over=0.02, clear=dict(front=0.7), moving=[dict(id="drawer", name=two("Gavetões", "Drawers"), kind="slide", axis=[0, 0, 1], each=2, open="db - 0.3", seconds=0.8, when="lower")],
    anchors=[anchor("sleep", "lie", [0, "(i == 0 ? low_ : up) + 0.17", "zm"], 90, count=2), anchor("climb", "stand", ["side_ * (w / 2 - ps - gate / 2)", 0, "d / 2 + 0.3"], 180)], facts=[fact("places", "Lugares", "Sleeps", "2"), fact("between", "Altura livre embaixo", "Headroom below", "up - 0.09 - low_ - 0.14", "m")])

book_n = "max(4, round((w - 0.7) / 0.05))"
loft = recipe("loft_bed", "Loft bed", M + "single mattress 0.88 x 1.88 m at 1.60 m above the floor, clearance of 1.45 to 1.70 m underneath, desk at 74 cm and 50 to 55 cm deep, a step every 25 cm", ["w", "h", "d"], [LONG, D(1.05, 0.9, 1.5), H(2.02, 1.8, 2.4), SIDE, choice("under_", "Embaixo", "Below", "desk", ("desk", "Escrivaninha", "Desk"), ("shelves", "Estante", "Shelves"), ("free", "Livre", "Open")), FRAME("painted_white"), stuff("top", "Tampo e prateleiras", "Top and shelves", "oak_natural", "wood stone", "under_ < 2"), DUVET("cotton_navy"), LINEN()],
    [POSTS, berth("up", guard=3), ladder("up + 0.4"), box("w - 2 * ps", 0.07, 0.026, [0, 0.12, "zm - db / 2 + ps / 2"], "frame", ALL, round=0.003, hide="left right", grain="x"),
     on("under_ == 0", [box("w - 2 * ps", 0.026, "dd", [0, 0.714, "zm - db / 2 + 0.02 + dd / 2"], "top", ALL, round=0.003, grain="x"), box("w - 2 * ps", 0.07, 0.02, [0, 0.644, "zm - db / 2 + dd - 0.05"], "frame", MID, grain="x"), box("w - 2 * ps", 0.022, 0.2, [0, "up - 0.42", "zm - db / 2 + 0.118"], "top", ALL, round=0.002, grain="x"), box("w - 2 * ps", 0.16, 0.016, [0, "up - 0.398", "zm - db / 2 + 0.022"], "frame", ALL, round=0.002, hide="left right", grain="x"), box(0.022, 0.7135, "dd - 0.1", ["side_ * (w / 2 - ps - 0.012)", 0, "zm - db / 2 + dd / 2 - 0.02"], "frame", ALL, round=0.002, grain="y"), box(0.3, 0.7135, "dd - 0.06", ["-side_ * (w / 2 - ps - 0.16)", 0, "zm - db / 2 + dd / 2 - 0.02"], "frame", ALL, round=0.002), box(0.29, 0.216, 0.018, ["-side_ * (w / 2 - ps - 0.16)", "0.05 + 0.22 * i", "zm - db / 2 + dd - 0.041"], "top", MID, count=3, round=0.002, moves="drawer", grain="x"), box(0.1, 0.012, 0.014, ["-side_ * (w / 2 - ps - 0.16)", "0.22 + 0.22 * i", "zm - db / 2 + dd - 0.025"], "steel_brushed", NEAR, count=3, moves="drawer"), box(0.24, 0.12, "dd - 0.12", ["-side_ * (w / 2 - ps - 0.16)", "0.065 + 0.22 * i", "zm - db / 2 + dd / 2 - 0.02"], "pine", NEAR, count=3, moves="drawer"),
        box("0.024 + 0.022 * rand(i)", "0.2 + 0.07 * rand(i + 30)", 0.15, [f"-(w - 0.5) / 2 + (w - 0.5) * (i + 0.5) / {book_n}", "up - 0.3975", "zm - db / 2 + 0.115"], ["book_teal", "book_navy", "book_rust", "book_bone", "book_ochre", "book_wine"], NEAR, count=book_n, pick="floor(rand(i + 90) * 5.99)", when="rand(i + 12) > 0.22", bow=0.004),
        cyl(0.036, 0.1, ["side_ * 0.35", 0.7405, "zm - db / 2 + 0.14"], "ceramic_white", NEAR, top=0.04), cyl(0.004, 0.16, ["side_ * 0.35 + 0.014 * cos(i * 90)", 0.76, "zm - db / 2 + 0.14 + 0.014 * sin(i * 90)"], ["plastic_red", "plastic_blue", "plastic_yellow"], NEAR, count=3, turn=["8 * sin(i * 90)", 0, "-8 * cos(i * 90)"])]),
     on("under_ == 1", [box("w - 2 * ps", 0.02, 0.32, [0, "0.122 + (up - 0.24) * i / ns", "zm - db / 2 + 0.19"], "top", ALL, count="ns + 1", round=0.002, grain="x"), box("w - 2 * ps", "up - 0.24", 0.006, [0, 0.13, "zm - db / 2 + 0.034"], "frame", ALL, hide="left right", grain="x"), box(0.02, "up - 0.24", 0.3, ["-(w - 2 * ps) / 2 + 0.0105 + (w - 2 * ps - 0.021) * i / 3", 0.125, "zm - db / 2 + 0.188"], "top", MID, count=4, grain="y"),
        box("0.024 + 0.022 * rand(i)", "(0.62 + 0.25 * rand(i + 30)) * min(0.3, pitch)", 0.2, ["-(w - 2 * ps) / 2 + 0.035 + (w - 2 * ps) / 3 * (i % 36 >= 24 ? 2 : i % 36 >= 12 ? 1 : 0) + (i % 12) * 0.046", "0.1425 + pitch * floor(i / 36)", "zm - db / 2 + 0.16"], ["book_teal", "book_navy", "book_rust", "book_bone", "book_ochre", "book_wine"], NEAR, let=dict(pitch="(up - 0.24) / ns"), count="ns * 36", pick="floor(rand(i + 90) * 5.99)", when="i % 12 < 4 + 7 * rand(floor(i / 12) + 200)")])],
    dict(HIGH, up="h - 0.42", dd="min(0.55, db - 0.35)", ns="max(3, round((up - 0.24) / 0.34))"), over=0.02, clear=dict(front=0.7), moving=[dict(id="drawer", name=two("Gavetas", "Drawers"), kind="slide", axis=[0, 0, 1], each=3, open=0.3, seconds=0.6, when="under_ == 0")],
    anchors=[anchor("sleep", "lie", [0, "up + 0.17", "zm"], 90), anchor("climb", "stand", ["side_ * (w / 2 - ps - gate / 2)", 0, "d / 2 + 0.3"], 180), anchor("desk", "sit_at", [0, 0, "zm - db / 2 + dd + 0.2"], 180, when="under_ == 0"), anchor("top", "surface", [0, 0.74, "zm - db / 2 + dd / 2"], when="under_ == 0")], facts=[fact("places", "Lugares", "Sleeps", "1"), fact("below", "Altura livre embaixo", "Headroom below", "up - 0.09", "m")])

# ------------------------------------------------------------------ clothes
def clothes(count, x, y, z, width, long, let=None, when=None, seed="0", lv=NEAR, few=None):
    """Shirts and coats on wooden hangers, one behind another along a rod, each turned a little its own way: x: the left end, y: the rod, width: how much of it they fill, long:
    the longest one. The shoulders slope, the near sleeve falls in front of the side. `few`: where that holds the
    hangers and the sleeves are left out."""
    k = dict(**(let or {}), g=f"i + {seed}", ln=f"({long}) * (0.66 + 0.34 * rand(g * 3 + 1))", hw="0.185 + 0.035 * rand(g * 3 + 2)", sl="min(0.6, ln - 0.09)", yaw="-90 + 16 * rand(g * 3 + 4) - 8")
    own, hung = dict(let=k, count=count, when=when, turn=[0, "yaw", 0]), f"({when or 1}) && !({few})" if few else when
    at, thick, hue = [f"{x} + ({width}) * (i + 0.5) / ({count})", y, z], f"min(0.052, ({width}) / ({count}) * 0.72)", dict(pick=f"floor(rand(g * 3 + 3) * {len(CLOTHES) - 0.01})")
    return [prism(thick, [["-hw - 0.012", "-ln + 0.012"], ["-hw * 0.3", "-ln"], ["hw * 0.45", "-ln + 0.01"], ["hw + 0.012", "-ln"], ["hw - 0.012", "-ln * 0.55"], [0.205, -0.15], [0.17, -0.105], [0.05, -0.062], [-0.05, -0.062], [-0.17, -0.105], [-0.205, -0.15]], at, CLOTHES, lv, round=0.016, **hue, **own),
            prism(f"({thick}) * 1.12", [[0.128, "-0.06 - sl"], [0.196, "-0.066 - sl"], [0.236, "-0.05 - sl * 0.5"], [0.214, -0.15], [0.172, -0.1], [0.14, -0.17]], at, CLOTHES, NEAR, round=0.02, **hue, **{**own, "when": hung}),
            prism(0.014, [[-0.15, -0.1], [0.15, -0.1], [0.04, -0.044], [-0.04, -0.044]], at, "oak_natural", NEAR, **{**own, "when": hung}), box(0.003, 0.055, 0.003, [at[0], f"{y} - 0.05", z], "steel", NEAR, let=k, count=count, when=hung, hide="top bottom")]


def folded(count, x, y, z, let, when, seed="0", lv=NEAR):
    """Piles of folded clothes: `count` piles of two to four pieces; x, y and `let` speak of k, the number of the pile."""
    return box("0.27 - 0.03 * rand(i + 5)", 0.034, "0.33 - 0.04 * rand(i + 9)", [x, f"{y} + 0.0355 * (i % 4)", z], CLOTHES, lv, let=dict(k="floor(i / 4)", **let), count=f"({count}) * 4", when=f"({when}) && i % 4 < 2 + rand(k * 7 + {seed}) * 3", pick=f"floor(rand(i * 5 + {seed}) * {len(CLOTHES) - 0.01})", round=0.006, turn=[0, "7 * rand(i * 3 + 2) - 3.5", 0])


LEATHER = ["leather_black", "leather_brown", "leather_white", "leather_tan", "leather_red"]


def shoes(pairs, x, y, z, let, when, seed, lv=NEAR, few="0", soled=True):
    """Pairs of shoes, their toes out: x, y and `let` speak of k, the number of the pair. `few`: where that holds they are
    drawn in one piece. `soled`: False on racks full of them, where the sole is not seen."""
    own = dict(let={"k": "floor(i / 2)", **let}, count=f"({pairs}) * 2", when=when)
    sole, *upper = [q for q in shoe([f"{x} + {sx} * 0.05", y, z], LEATHER, "graphite", f"floor(rand(k * 3 + {seed}) * 4.99)", None, lv, plain=True, **own) if q]
    last, *mouth = upper
    return [last, *({**q, "when": f"({when}) && !({few})"} for q in [*([sole] if soled else []), *mouth])]


# ------------------------------------------------------------------ bedside table
fronts, move = drawers("1", "rows", 0, "foot + 0.018 + low", "d / 2 - 0.02", "w - 0.006", "h - foot - 0.042 - low", "d - 0.07", name=("Gavetas", "Drawers"))
night_books = [box("0.2 - 0.02 * i", "0.022 + 0.008 * i", "0.14 - 0.01 * i", ["-w / 2 + 0.14", "ty + (i == 0 ? 0 : 0.0222)", 0.02], ["book_navy", "book_rust"], NEAR, count=2, turn=[0, "8 + i * 9", 0], faces=dict(left="book_page", back="book_page", front="book_page"), round=0.001)]
bedside = recipe("bedside_table", "Bedside table", M + "bedside table of 40 to 60 cm by 35 to 45 cm, with the top at the height of the mattress (45 to 65 cm), drawer of 14 to 20 cm", ["w", "h", "d"], [W(0.45, 0.32, 0.8), D(0.4, 0.3, 0.55), H(0.55, 0.38, 0.75), choice("form", "Frente", "Front", "drawers", ("drawers", "Só gavetas", "Drawers only"), ("niche", "Gaveta e nicho", "Drawer and niche"), ("open", "Nicho aberto", "Open niche")), choice("feet", "Pés", "Feet", "legs", ("legs", "Palito", "Tapered legs"), ("plinth", "Rodapé", "Plinth"), ("hung", "Suspensa", "Wall-hung")), {**PULL, "when": "form < 2"}, switch("things", "Objetos em cima", "Things on top", True), CABINET("walnut_warm"), FRONT("walnut_warm", when="form < 2"), METAL("brass", "Puxadores", "Handles", when="form < 2 && pull < 2")],
    plain_today([carcass("w", "h - foot - 0.02", "d - 0.022", (0, "foot", -0.011), shelves="0", open_front=True), worktop("w", "d", "h - 0.02", "body", "0.02"), on("form < 2", fronts), box("w - 0.037", 0.016, "d - 0.05", [0, "foot + 0.002 + low", -0.012], "body", MID, when="form == 1", hide="left right", grain="x"),
                 on("feet == 0", [cyl(0.0105, "foot", [f"{sx} * (w / 2 - 0.05)", 0, f"{sz} * (d / 2 - 0.05)"], "body", ALL, count=4, top=0.0175, grain="y")]), box("w - 0.04", "foot", "d - 0.06", [0, 0, -0.012], "body", ALL, when="feet == 1", hide="top bottom", grain="x"),
                 on("form > 0", [box("0.19 - 0.01 * i", 0.024, "0.24 - 0.02 * i", [0.01, "foot + 0.0185 + 0.0245 * i", 0], ["book_teal", "book_bone", "book_ochre"], NEAR, count=3, faces=dict(left="book_page", right="book_page", back="book_page"))]),
                 on("things", [night_books, lathe([[0, 0], [0.028, 0], [0.033, 0.1], [0.031, 0.1], [0.0265, 0.006], [0, 0.006]], ["w / 2 - 0.08", "h", 0.05], "glass_blue", NEAR), cyl(0.028, 0.055, ["w / 2 - 0.08", "h + 0.0065", 0.05], "water", NEAR, top=0.0295)])]),
    dict(foot="feet == 0 ? 0.14 : feet == 1 ? 0.05 : max(0.12, h - 0.34)", low="form == 1 ? (h - foot - 0.042) * 0.5 : 0", rows="form == 1 ? 1 : max(1, round((h - foot - 0.042) / 0.18))", ty="h"), over="things ? 0.11 : 0.035", loose=True, moving=[{**move, "when": "form < 2"}], today=dict(kind="bedside_table", set=dict(w=0.45, d=0.4, h=0.55)), anchors=[anchor("top", "surface", [0, "h", 0]), anchor("open", "hand", [0, "h - 0.12", "d / 2"], 180)], facts=[fact("drawers", "Gavetas", "Drawers", "form == 2 ? 0 : rows")])

# ------------------------------------------------------------------ wardrobe
leaves, swing = doors("nd", 0, "y0 + 0.002", "d / 2 - 0.02", "w - 0.004", "h - y0 - 0.02", id="door", pull="pull", only="slide_ == 0", open_="(nd > 2 ? 84 : 95)")
at_hand = lambda parts, y: [{**p, "at": [p["at"][0], p["at"][1].replace(TOP_HAND, y), p["at"][2]]} if p["material"] == "metal" and isinstance(p["at"][1], str) else p for p in flat_list(parts)]
TOP_HAND = v("y0 + 0.002", "(h - y0 - 0.02) - 0.14")  # where `doors` puts a handle: right for a wall cabinet, out of reach on a door of two metres
leaves = at_hand(leaves, "1.06")
boxes_, pull_out = drawers("nc", "1", 0, "0.072", "d / 2 - 0.02", "w - 0.004", "y0 - 0.074", "bd - 0.05", id="drawer", only="low")
wardrobe = recipe("wardrobe", "Wardrobe", M + "wardrobe 55 to 65 cm deep and 2.00 to 2.70 m high, hinged door of 35 to 50 cm, sliding door of 80 cm to 1.20 m, hanging rail at 1.60-1.75 m with 10 cm clear behind the hanger", ["w", "h", "d"], [W(1.6, 0.7, 4), D(0.6, 0.5, 0.7), H(2.0, 1.8, 2.8), choice("slide_", "Portas", "Doors", "hinged", ("hinged", "De abrir", "Hinged"), ("sliding", "De correr", "Sliding")), switch("low", "Gavetões embaixo", "Drawers below", True), switch("glassy", "Espelho", "Mirror", True), {**PULL, "when": "slide_ == 0 || low"}, CABINET("walnut_warm"), FRONT("walnut_warm"), METAL("brass", "Metais", "Metalwork")],
    plain_today([carcass("w", "h", "bd", (0, 0, "(bd - d) / 2"), shelves="0", columns="nc", plinth="0.07", open_front=True, lv=ALL), box("w", 0.018, "bd - 0.02", [0, "y0 - 0.018", "(bd - d) / 2"], "body", NEAR, when="low", hide="left right"), leaves, boxes_,
                 box("(w - 0.004) / nd - 0.13", "h - y0 - 0.16", 0.003, ["-(w - 0.004) / 2 + (w - 0.004) / nd * (i + 0.5)", "y0 + 0.07", "d / 2 - 0.0005"], "mirror_clean", ALL, count="nd", when="glassy && slide_ == 0 && (i == nd / 2 - 1 || i == nd / 2)", moves="door"),
                 on("slide_ == 1", [box("w - 0.002", 0.05, "d - bd", [0, "i == 0 ? y0 - 0.032 : h - 0.05", "d / 2 - (d - bd) / 2"], "body", ALL, count=2, round=0.002, grain="x"), box(0.018, "h - y0 - 0.07", "d - bd", [f"{sg} * (w - 0.018) / 2", "y0 + 0.018", "d / 2 - (d - bd) / 2"], "body", ALL, count=2, round=0.001, grain="y"),
                     box("lw", "h - y0 - 0.074", 0.022, ["px", "y0 + 0.02", "pz"], "front", ALL, let=dict(lw="(w - 0.036) / ns + 0.02", px="-w / 2 + 0.018 + (w - 0.036) / ns * (i + 0.5) + (i == 0 ? 0.01 : i == ns - 1 ? -0.01 : 0)", pz="i % 2 == 0 ? d / 2 - 0.046 : d / 2 - 0.018"), count="ns", round=0.002, moves="glide", grain="y"),
                     box("(w - 0.036) / ns - 0.06", "h - y0 - 0.154", 0.003, ["-w / 2 + 0.018 + (w - 0.036) / ns * (i + 0.5) + (i == 0 ? 0.01 : i == ns - 1 ? -0.01 : 0)", "y0 + 0.06", "d / 2 - 0.0055"], "mirror_clean", ALL, count="ns", when="glassy && i % 2 == 1", moves="glide"),
                     box(0.014, "h - y0 - 0.074", 0.006, ["-w / 2 + 0.018 + (w - 0.036) / ns * (floor(i / 2) + 0.5) + (i < 2 ? 0.01 : i >= 2 * ns - 2 ? -0.01 : 0) + (i % 2 == 0 ? -1 : 1) * ((w - 0.036) / ns / 2 + 0.001)", "y0 + 0.02", "floor(i / 2) % 2 == 0 ? d / 2 - 0.0322 : d / 2 - 0.0042"], "metal", MID, count="ns * 2", moves="glide")]),
                 cyl(0.0125, "cw - 0.018", ["cx", "ry - (cw - 0.018) / 2", "(bd - d) / 2"], "steel", NEAR, let=dict(cx="-w / 2 + 0.018 + cw * (i + 0.5)"), count="nc", when="i % 2 == 0", turn=[0, 0, 90]),
                 clothes("nc * ng", "-w / 2 + 0.038 + 0.05 * c_", "ry", "(bd - d) / 2", "(cw - 0.05) * nc", "ry - y0 - 0.1", let=dict(c_="floor(i / ng)"), when="c_ % 2 == 0"),
                 box("cw - 0.02", 0.016, "bd - 0.04", ["-w / 2 + 0.018 + cw * (floor(i / nh) + 0.5) - 0.001", "y0 + (h - y0) * (i % nh + 1) / (nh + 1)", "(bd - d) / 2 - 0.005"], "body", NEAR, count="nc * nh", when="floor(i / nh) % 2 == 1", hide="left right", grain="x"), box("cw - 0.02", 0.016, "bd - 0.04", ["-w / 2 + 0.018 + cw * (i + 0.5) - 0.001", "ry + 0.07", "(bd - d) / 2 - 0.005"], "body", NEAR, count="nc", when="i % 2 == 0", hide="left right", grain="x"),
                 folded("nc * nh * 2", "-w / 2 + 0.018 + cw * (floor(k / (nh * 2)) + 0.5) + (k % 2 == 0 ? -1 : 1) * min(0.17, cw / 4)", "y0 + 0.0005 + (sh_ == 0 ? 0 : (h - y0) * sh_ / (nh + 1) + 0.016)", "(bd - d) / 2 + 0.03", dict(sh_="floor(k / 2) % nh"), when="floor(k / (nh * 2)) % 2 == 1 && cw > 0.6")]),
    dict(nc="max(1, round(w / 0.85))", cw="(w - 0.036) / nc", nd="nc * 2", ns="max(2, round(w / 0.95))", bd="slide_ == 0 ? d - 0.021 : d - 0.075", y0="low ? 0.36 : 0.072", nh="max(3, round((h - y0) / 0.38))", ng="max(5, round(cw / 0.095))", ry="min(h - 0.13, y0 + 1.62)"),
    over=0.035, clear=dict(front=0.75), today=dict(kind="wardrobe", set=dict(w=1.6, d=0.6, h=2.0)), moving=[{**swing, "when": "slide_ == 0"}, dict(id="glide", name=two("Portas de correr", "Sliding doors"), kind="slide", axis=[1, 0, 0], each="ns", open="(i % 2 == 0 && i < ns - 1 ? 1 : -1) * ((w - 0.036) / ns - 0.02)", seconds=1, when="slide_ == 1"), {**pull_out, "when": "low"}], anchors=[anchor("open", "stand", [0, 0, "d / 2 + 0.5"], 180)], facts=[fact("doors", "Portas", "Doors", "slide_ == 0 ? nd : ns"), fact("rail", "Cabideiro", "Hanging rail", "ceil(nc / 2) * cw", "m")])

# ------------------------------------------------------------------ walk-in closet
def bays(long, x, z, first, count, drawer):
    """Open modules side by side, their fronts to +z: a long rail, drawers under shelves, two short rails, shoe shelves, and again. x, z: the middle; first: which comes first."""
    e = f"(({long}) - 0.018) / ({count})"
    at = lambda k: f"{v(x)} - ({long}) / 2 + 0.009 + mw * ({k} + 0.5)"
    kind = lambda k: f"({k} + {first}) % 4"
    k = dict(mw=e)
    rail = lambda y, t: cyl(0.0125, "mw - 0.018", [at("i"), f"{y} - (mw - 0.018) / 2", z], "metal", NEAR, let=k, count=count, when=f"{kind('i')} == {t}", turn=[0, 0, 90])
    board = lambda y, t, per, dz=0, dy=0: box("mw - 0.0185", 0.018, f"d - 0.03", [at("floor(i / per)"), y, v(z, -0.012)], "body", ALL, let=dict(per=per, **k), count=f"({count}) * ({per})", when=f"{kind('floor(i / per)')} == {t}", hide="left right", grain="x")
    hang = lambda y, t, long_, sd: [clothes(f"({count}) * ng", f"{at('floor(i / ng)')} - (mw - 0.06) / 2 - (mw - 0.06) * floor(i / ng)", y, z, f"(mw - 0.06) * ({count})", long_, let=k, when=f"{kind('floor(i / ng)')} == {t} && rand(i + {sd}) < full + 0.02", seed=sd, lv=MID, few="piles == 1"),
        # from afar three garments stand for all those of a rail
        box("mw * 0.17", "ln - 0.09", 0.41, [f"{at('floor(i / 3)')} + (i % 3 - 1) * (mw - 0.06) / 3", f"{y} - ln", z], CLOTHES, FAR, let=dict(g=f"floor((i + 0.5) * ng / 3) + {sd}", ln=f"({long_}) * (0.62 + 0.38 * rand(g * 3 + 1))", **k), count=f"({count}) * 3", when=f"{kind('floor(i / 3)')} == {t} && full > 0.1", pick=f"floor(rand(g * 3 + 3) * {len(CLOTHES) - 0.01})", hide="bottom back")]
    kd = dict(k="floor(i / 3)", **k)
    df = dict(count=f"({count}) * 3", when=f"{kind('k')} == 1", moves=drawer)
    shod = f"floor((({count}) + {first}) / 4)"  # how many modules have shoe shelves: one in four; `pair`: which pair of the whole row is the q-th of theirs
    pair = lambda q: f"(floor({q} / (ns2 * 3)) * 4 + {3 - first}) * ns2 * 3 + {q} % (ns2 * 3)"
    return [box(0.018, "h", "d", [f"{v(x)} - ({long}) / 2 + 0.009 + mw * i", 0, z], "body", ALL, let=k, count=f"({count}) + 1", round=0.0015, grain="y"), box(f"({long}) - 0.037", "h - 0.07", 0.008, [x, 0.06, v(z, f"-d / 2 + 0.005")], "back_m", ALL, hide="left right top bottom", grain="y"),
            box("mw - 0.0185", 0.018, f"d - 0.004", [at("floor(i / 2)"), "i % 2 == 0 ? 0.06 : h - 0.018", z], "body", ALL, let=k, count=f"({count}) * 2", hide="left right", grain="x"), box("mw - 0.019", 0.06, 0.016, [at("i"), 0, v(z, f"d / 2 - 0.05")], "body", MID, let=k, count=count, hide="left right top bottom"),
            board("h - 0.38", 0, "1"), rail("h - 0.44", 0), hang("h - 0.44", 0, "h - 0.95", "300"), board("0.3", 0, "1"),
            board("0.078 + dh + 0.0005 + (h - 0.1 - dh) * (i % per) / per", 1, "ns1"), rail("h - 0.16", 2), hang("h - 0.16", 2, "(h - 0.3) / 2 - 0.1", "400"), board("h / 2 - 0.035", 2, "1"), rail("h / 2 - 0.1", 2), hang("h / 2 - 0.1", 2, "(h - 0.3) / 2 - 0.1", "500"), board("0.078 + (h - 0.1) * (i % per + 1) / (per + 1)", 3, "ns2"),
            box("mw - 0.024", "dh / 3 - 0.004", 0.018, [at("k"), "0.079 + dh / 3 * (i % 3)", v(z, f"d / 2 - 0.012")], "front", ALL, let=kd, round=0.002, grain="x", **df), box("mw * 0.4", 0.012, 0.014, [at("k"), "0.079 + dh / 3 * (i % 3 + 0.78)", v(z, f"d / 2 + 0.004")], "metal", NEAR, let=kd, **df), box("mw - 0.05", "dh / 3 - 0.07", 0.012, [at("k"), "0.095 + dh / 3 * (i % 3)", v(z, f"-d / 2 + 0.04")], "pine", NEAR, let=kd, **df), box("mw - 0.053", 0.01, f"d - 0.06", [at("k"), "0.09 + dh / 3 * (i % 3)", v(z, 0.008)], "pine", NEAR, let=kd, **df),
            box(0.012, "dh / 3 - 0.07", "d - 0.0605", [f"{at('k')} + {sx} * (mw / 2 - 0.0315)", "0.0895 + dh / 3 * (floor(i / 2) % 3)", v(z, 0.0082)], "pine", NEAR, let=dict(k="floor(i / 6)", **k), grain="z", **{**df, "count": f"({count}) * 6"}),
            folded(f"({count}) * (ns1 - 1) * 2", f"{at('floor(k / (ns1 * 2 - 2))')} + (k % 2 == 0 ? -1 : 1) * min(0.18, mw / 4)", "0.0965 + dh + (h - 0.1 - dh) * (floor(k / 2) % (ns1 - 1)) / ns1", v(z, 0.03), k, when=f"{kind('floor(k / (ns1 * 2 - 2))')} == 1 && rand(k + 77) < full + 0.02", seed="600", lv=MID),
            shoes(f"({count}) * 3", f"{at('floor(k / 3)')} + (k % 3 - 1) * mw * 0.29", 0.0785, v(z, 0.03), k, when=f"{kind('floor(k / 3)')} == 0 && rand(k + 31) < full + 0.02", seed="700", lv=MID, few="piles == 1"), shoes(f"{shod} * ns2 * 3", *(row := (f"{at('floor(k / (ns2 * 3))')} + (k % 3 - 1) * mw * 0.29", "0.0965 + (h - 0.1) * (floor(k / 3) % ns2 + 1) / (ns2 + 1)", v(z, 0.03))), dict(k=pair("floor(i / 2)"), **k), when="rand(k + 131) < full + 0.02", seed="800", few="piles == 1", soled=False), box("piles == 1 ? 0.165 + mw * 0.58 : 0.165", 0.075, 0.27, list(row), LEATHER, FROM_MID, let=dict(k=pair("(piles == 1 ? 3 * i + 1 : i)"), **k), count=f"{shod} * ns2 * (piles == 1 ? 1 : 3)", when="rand(k + 131) < full + 0.02", pick="floor(rand(k * 3 + 800) * 4.99)", hide="bottom back left right"),
            # from afar one block for each pile of clothes, or one for each shelf in a closet of many modules (the shoes above too)
            box("piles == 1 ? 0.26 + 2 * min(0.18, mw / 4) : 0.26", 0.105, 0.31, [f"{at('floor(i / ((ns1 - 1) * piles))')} + (piles == 1 ? 0 : i % 2 == 0 ? -1 : 1) * min(0.18, mw / 4)", "0.0965 + dh + (h - 0.1 - dh) * (floor(k / 2) % (ns1 - 1)) / ns1", v(z, 0.03)], CLOTHES, FAR, let=dict(k="i * 2 / piles", **k), count=f"({count}) * (ns1 - 1) * piles", when=f"{kind('floor(i / ((ns1 - 1) * piles))')} == 1 && rand(k + 77) < full + 0.02", pick=f"floor(rand(k * 20 + 605) * {len(CLOTHES) - 0.01})", hide="bottom back left right"),
            box("0.3 + 0.06 * rand(i + 5)", 0.17, 0.3, [f"{at('floor(i / 2)')} + {sx} * min(0.2, mw / 4)", "h - 0.3615", v(z, 0.02)], ["cloth_sand", "cloth_cream", "wicker_honey"], ALL, let=k, count=f"({count}) * 2", when=f"{kind('floor(i / 2)')} == 0 && rand(i + 11) < full + 0.02", pick="floor(rand(i + 9) * 2.99)", round=0.006, label=dict(at=[0.38, 0.4, 0.62, 0.62], material="label_cream"))]


def led(long, x, z):
    """A line of light under the top shelf, along the front."""
    return box(f"({long}) - 0.08", 0.008, 0.014, [x, "h - 0.027", v(z, f"d / 2 - 0.02")], "lamp_strip", MID, when="led_")


closet = recipe("walk_in_closet", "Walk-in closet", M + "modules of 60 cm to 1.00 m by 50 to 65 cm deep, long hanging rail at 1.75 m or more, two short ones with 1.00 m each, a shelf every 30 to 40 cm, a shoe shelf every 18 to 25 cm", ["w", "h", "leg == 0 ? d : side"], [W(2.7, 1.2, 6), D(0.56, 0.48, 0.65), H(2.3, 2.0, 3.0), choice("leg", "Formato", "Shape", "straight", ("straight", "Reto", "Straight"), ("left", "Em L à esquerda", "L to the left"), ("right", "Em L à direita", "L to the right")), length("side", "Comprimento da perna do L", "Length of the L", 2.1, 1.5, 5, "z", at=["leg == 1 ? -w / 2 + d / 2 : w / 2 - d / 2", 0.4, "side / 2"], when="leg > 0"), length("bay", "Largura de cada módulo", "Module width", 0.9, 0.6, 1.1), ratio("full", "Roupas", "Clothes", 0.85), switch("led_", "Luz embutida", "Built-in light", True), CABINET("oak_natural"), stuff("back_m", "Fundo", "Back", "lacquer_graphite", WOODS), FRONT("lacquer_graphite", "Frente das gavetas", "Drawer fronts"), METAL("iron_black", "Metais", "Metalwork")],
    [bays("w", 0, "zb", 0, "nm", "drawer"), led("w", 0, "zb"), on("leg == 1", across(bays("side - d - 0.002", "d / 2 + 0.001", "-w / 2 + d / 2", 1, "nw", "drawer_side") + [led("side - d - 0.002", "d / 2 + 0.001", "-w / 2 + d / 2")])), on("leg == 2", across(bays("side - d - 0.002", "d / 2 + 0.001", "-w / 2 + d / 2", 1, "nw", "drawer_side") + [led("side - d - 0.002", "d / 2 + 0.001", "-w / 2 + d / 2")], -1))],
    dict(zb="leg == 0 ? 0 : -side / 2 + d / 2", each="max(bay, (w + (leg > 0 ? side - d : 0)) / 10)", nm="max(1, round(w / each))", nw="leg > 0 ? max(1, round((side - d) / each)) : 1", dh="0.6", ns1="max(3, round((h - 0.7) / 0.36))", piles="(leg > 0 ? nm + nw : nm) > 8 ? 1 : 2", ng="max(5, round(bay / (piles == 1 ? 0.2 : 0.1)))", ns2="max(5, round((h - 0.1) / (piles == 1 ? 0.29 : 0.24))) - 1"), over=0.03, clear=dict(front=0.8), moving=[dict(id="drawer", name=two("Gavetas", "Drawers"), kind="slide", axis=[0, 0, 1], each="nm * 3", open="d * 0.7", seconds=0.6, when="floor(i / 3) % 4 == 1"), dict(id="drawer_side", name=two("Gavetas da perna do L", "Drawers of the L"), kind="slide", axis=["leg == 2 ? -1 : 1", 0, 0], each="nw * 3", open="d * 0.7", seconds=0.6, when="leg > 0 && (floor(i / 3) + 1) % 4 == 1")],
    lights=[dict(at=["(i - 1) * w / 3", "h - 0.06", "zb + d / 2"], lumens="w * 250", kelvin=3500, count="led_ ? 3 : 0"), dict(at=["(leg == 2 ? 1 : -1) * (w / 2 - d)", "h - 0.06", "d / 2"], lumens="side * 600", kelvin=3500, when="led_ && leg > 0")], anchors=[anchor("open", "stand", ["leg == 0 ? 0 : leg == 1 ? d / 2 : -d / 2", 0, "zb + d / 2 + 0.6"], 180)], facts=[fact("bays", "Módulos", "Modules", "nm + (leg > 0 ? nw : 0)"), fact("long", "Frente de armários", "Storage front", "w + (leg > 0 ? side - d : 0)", "m")])

# ------------------------------------------------------------------ vanity
fronts, move = drawers("nd", "1", 0, "h - 0.15", "zt + d / 2 - 0.02", "w - 0.05", "0.126", "d - 0.07", t="0.018")
vanity = recipe("vanity", "Vanity", M + "top at 75 cm by 80 cm to 1.40 m and 40 to 50 cm deep, mirror with its centre at 1.15-1.20 m, stool at 45 cm, light on both sides of the face at 3,000 to 4,000 K", ["w", "top_y", "deep"], [W(1.1, 0.7, 1.8), D(0.45, 0.38, 0.6), H(0.76, 0.7, 0.82, "Altura do tampo", "Table height"), length("tall", "Altura do espelho", "Mirror height", 0.7, 0.45, 1.0, step=0.01), choice("glassy", "Espelho", "Mirror", "bulbs", ("bulbs", "Com lâmpadas em volta", "With bulbs around"), ("round", "Redondo com luz", "Round, lit"), ("triple", "Três folhas", "Three leaves")), switch("stool", "Banqueta", "Stool", True), switch("things", "Objetos em cima", "Things on top", True), CABINET("lacquer_white"), METAL("brass", "Metais e pés", "Metalwork and legs"), CLOTH("cloth_blush", "Assento da banqueta", "Stool seat", when="stool")],
    [box("w", 0.022, "d", [0, "h - 0.022", "zt"], "body", ALL, round=0.004, grain="x"), box("w - 0.03", 0.018, "d - 0.03", [0, "h - 0.168", "zt - 0.005"], "body", ALL, round=0.002), box(0.018, 0.128, "d - 0.03", [f"{sg} * (w / 2 - 0.024)", "h - 0.15", "zt - 0.005"], "body", ALL, count=2, round=0.001), box("w - 0.066", 0.128, 0.012, [0, "h - 0.15", "zt - d / 2 + 0.016"], "body", ALL, hide="left right top bottom"), [{**p, "material": "body" if p["material"] == "front" else p["material"]} for p in fronts],
     tube(0.011, [[f"{sg} * (w / 2 - 0.05)", 0.004, "zt - d / 2 + 0.05"], [f"{sg} * (w / 2 - 0.075)", "h - 0.168", "zt - d / 2 + 0.07"]], [0, 0, 0], "metal", ALL, count=2), tube(0.011, [[f"{sg} * (w / 2 - 0.05)", 0.004, "zt + d / 2 - 0.05"], [f"{sg} * (w / 2 - 0.075)", "h - 0.168", "zt + d / 2 - 0.07"]], [0, 0, 0], "metal", ALL, count=2), cyl(0.014, 0.006, [f"{sx} * (w / 2 - 0.05)", 0, f"zt + {sz} * (d / 2 - 0.05)"], "rubber", NEAR, count=4),
     on("glassy == 0", [box("gw", "tall", 0.028, [0, "h + 0.004", "zm"], "body", ALL, round=0.006), box("gw - 0.15", "tall - 0.15", 0.002, [0, "h + 0.079", "zm + 0.015"], "mirror_clean", ALL, hide="back"), cyl(0.016, 0.012, ["bx", "by", "zm + 0.014"], "metal", NEAR, let=dict(bx="i < 2 * nv ? (i < nv ? -1 : 1) * (gw / 2 - 0.0375) : -gw / 2 + 0.0375 + (gw - 0.075) * (i - 2 * nv + 1) / (nt + 1)", by="i < 2 * nv ? h + 0.0355 + (tall - 0.075) * (i % nv) / (nv - 1) : h + tall - 0.0435"), count="2 * nv + nt", turn=[90, 0, 0]),
        ball(0.021, ["i < 2 * nv ? (i < nv ? -1 : 1) * (gw / 2 - 0.0375) : -gw / 2 + 0.0375 + (gw - 0.075) * (i - 2 * nv + 1) / (nt + 1)", "i < 2 * nv ? h + 0.0415 + (tall - 0.075) * (i % nv) / (nv - 1) : h + tall - 0.0375", "zm + 0.038"], "bulb_warm", MID, count="2 * nv + nt")]),
     on("glassy == 1", [cyl("mt / 2", 0.018, [0, "h + 0.03 + mt / 2 - 0.009", "zm"], "metal", ALL, turn=[90, 0, 0], round=0.003), cyl("mt / 2 - 0.006", 0.002, [0, "h + 0.03 + mt / 2 - 0.001", "zm + 0.0101"], "lamp_strip", ALL, turn=[90, 0, 0]), cyl("mt / 2 - 0.034", 0.0022, [0, "h + 0.03 + mt / 2 - 0.0011", "zm + 0.0123"], "mirror_clean", ALL, turn=[90, 0, 0]), box(0.16, 0.012, 0.09, [0, "h", "zm + 0.012"], "metal", MID, round=0.004), box(0.03, 0.05, 0.012, [0, "h + 0.01", "zm - 0.012"], "metal", MID)]),
     on("glassy == 2", [box("i == 1 ? gw * 0.5 : gw * 0.25 - 0.003", "tall", 0.022, ["(i - 1) * gw * 0.3755", "h + 0.02", "zm"], "body", ALL, count=3, round=0.004, grain="y", moves="leaf"), box("(i == 1 ? gw * 0.5 : gw * 0.25 - 0.003) - 0.05", "tall - 0.05", 0.002, ["(i - 1) * gw * 0.3755", "h + 0.045", "zm + 0.012"], "mirror_clean", ALL, count=3, hide="back", moves="leaf"), box("gw * 0.5", 0.02, 0.08, [0, "h", "zm + 0.015"], "body", MID, round=0.003), cyl(0.005, 0.05, ["(i < 2 ? -1 : 1) * (gw * 0.25 + 0.001)", "h + 0.02 + tall * (i % 2 == 0 ? 0.15 : 0.8)", "zm + 0.011"], "metal", NEAR, count=4)]),
     on("things", [bottles(3, "-w / 2 + 0.2", "h + 0.0005", "zt + 0.02", 0.16, ("glass_amber", "glass_ruby", "glass_smoke"), "0.095", "0.021"), cyl(0.034, 0.09, ["w / 2 - 0.16", "h", "zt - 0.02"], "ceramic_white", NEAR, top=0.036, round=0.002), cyl(0.0035, 0.12, ["w / 2 - 0.16 + 0.016 * cos(i * 72)", "h + 0.03", "zt - 0.02 + 0.016 * sin(i * 72)"], ["walnut_warm", "brass", "leather_black"], NEAR, count=5, top=0.007, turn=["9 * sin(i * 72)", 0, "-9 * cos(i * 72)"]), cyl(0.026, 0.022, ["w / 2 - 0.27", "h", "zt + 0.06"], "cloth_blush", NEAR, round=0.004), lathe([[0, 0], [0.012, 0], [0.012, 0.05], [0.007, 0.056], [0.007, 0.075], [0, 0.079]], ["-w / 2 + 0.34", "h", "zt + 0.07"], "brass", NEAR), box(0.18, 0.012, 0.11, ["-w / 2 + 0.2", "h - 0.0105", "zt + 0.02"], "metal", NEAR, round=0.003)]),
     on("stool", [lathe([[0, 0], [0.155, 0], [0.17, 0.012, 0.01], [0.176, 0.045, 0.02], [0.155, 0.078, 0.03], [0, 0.09]], [0, 0.375, "zs"], "cloth", ALL), cyl(0.15, 0.02, [0, 0.356, "zs"], "metal", MID), tube(0.009, [["0.175 * cos(i * 90 + 45)", 0.003, "0.175 * sin(i * 90 + 45)"], ["0.12 * cos(i * 90 + 45)", 0.357, "0.12 * sin(i * 90 + 45)"]], [0, 0, "zs"], "metal", ALL, count=4)])],
    dict(deep="d + (stool ? 0.16 : 0)", zt="(d - deep) / 2", nd="max(1, round((w - 0.05) / 0.5))", gw="glassy == 0 ? min(w - 0.1, max(0.5, tall * 1.05)) : min(w - 0.04, 1.2)", zm="zt - d / 2 + 0.03", zs="deep / 2 - 0.185", mt="glassy == 1 ? min(tall, w) : tall", nv="max(3, round(tall / 0.17))", nt="max(2, round(gw / 0.17) - 1)", top_y="h + mt + (glassy == 0 ? 0.004 : glassy == 1 ? 0.03 : 0.02)", pull="0"), over=0.035, clear=dict(front=0.6), moving=[move, dict(id="leaf", name=two("Folhas do espelho", "Mirror leaves"), kind="hinge", axis=[0, 1, 0], each=3, at=["(i - 1) * gw * 0.2505", 0, "zm + 0.011"], open="(i - 1) * -48", seconds=0.8, when="glassy == 2 && i != 1")],
    lights=[dict(at=["(i - 0.5) * gw * 0.9", "h + tall * 0.6", "zm + 0.08"], lumens=350, kelvin=3000, count="glassy == 0 ? 2 : 0"), dict(at=[0, "h + 0.03 + mt / 2", "zm + 0.1"], lumens=600, kelvin=3500, when="glassy == 1")], anchors=[anchor("seat", "sit", [0, 0.46, "zs"], 180, when="stool"), anchor("place", "sit_at", [0, 0, "zt + d / 2 + 0.1"], 180), anchor("top", "surface", [0, "h", "zt"]), anchor("plug", "power", ["w / 2 - 0.1", "h - 0.2", "zt - d / 2"], 180, when="glassy < 2")], facts=[fact("drawers", "Gavetas", "Drawers", "nd")])

# ------------------------------------------------------------------ floor mirror
RIM = lambda e: [[f"-gw / 2 + {e}", f"{e}", f"max(0.004, rb - {e})"], [f"gw / 2 - {e}", f"{e}", f"max(0.004, rb - {e})"], [f"gw / 2 - {e}", f"gh - {e}", f"max(0.004, rt - {e})"], [f"-gw / 2 + {e}", f"gh - {e}", f"max(0.004, rt - {e})"]]
tilted = dict(turn=["stand == 0 ? -lean : 0", 0, 0], moves="tilt")
foot_at = [0, "stand == 0 ? 0.002 : 0.09", "stand == 0 ? dz / 2 - 0.02 : 0"]
floor_mirror = recipe("floor_mirror", "Floor mirror", M + "full-length mirror of 50 to 90 cm by 1.60 to 2.00 m, leaning against the wall at 5 to 8 degrees, glass of 4 mm, frame of 2 to 8 cm", ["w", "h", "dz"], [W(0.72, 0.4, 1.4), H(1.8, 1.3, 2.3), choice("form", "Formato", "Shape", "arch", ("arch", "Arco", "Arch"), ("rect", "Retangular", "Rectangular"), ("pill", "Oval", "Pill")), choice("stand", "Apoio", "Support", "lean", ("lean", "Encostado na parede", "Leaning on the wall"), ("frame", "Cavalete que inclina", "Tilting stand")), length("rim", "Largura da moldura", "Frame width", 0.03, 0.012, 0.12), FRAME("oak_natural", "Moldura", "Frame")],
    [prism(0.032, RIM(0), foot_at, "frame", ALL, holes=[RIM("rim")], round=0.004, **tilted), prism(0.004, RIM("rim - 0.003"), foot_at, "mirror_clean", ALL, **tilted), prism(0.003, RIM("rim - 0.003"), [0, foot_at[1], f"{foot_at[2]} - 0.008"], "laminate", NEAR, **tilted), box(0.09, 0.012, 0.034, [f"{sg} * gw * 0.32", 0, "dz / 2 - 0.021"], "rubber", NEAR, count="stand == 0 && form != 2 ? 2 : 0"),
     on("stand == 1", [box(0.032, "h * 0.62", 0.032, [f"{sg} * (w / 2 - 0.0175)", 0.03, 0], "frame", ALL, count=2, round=0.004, grain="y"), box(0.034, 0.034, "dz", [f"{sg} * (w / 2 - 0.017)", 0.004, 0], "frame", ALL, count=2, round=0.006, grain="z"), box("w - 0.064", 0.03, 0.022, [0, 0.03, 0], "frame", MID, round=0.003, hide="left right", grain="x"), cyl(0.017, 0.02, [f"{sg} * (w / 2 + 0.008)", "h * 0.55 - 0.01", 0], "brass", NEAR, count=2, turn=[0, 0, 90], round=0.003), cyl(0.006, 0.05, [f"{sg} * (w / 2 - 0.035)", "h * 0.55 - 0.025", 0], "brass", NEAR, count=2, turn=[0, 0, 90]), cyl(0.01, 0.005, [f"{sx} * (w / 2 - 0.017)", 0, f"{sz} * (dz / 2 - 0.03)"], "rubber", NEAR, count=4)])],
    dict(lean="5.5", gw="stand == 0 ? w : w - 0.1", gh="stand == 0 ? (h - 0.006) / cos(lean) : h - 0.09", dz="stand == 0 ? h * sin(lean) + 0.045 : 0.48", rt="form == 1 ? 0.006 : gw / 2 - 0.001", rb="form == 2 ? gw / 2 - 0.001 : 0.006"), fixed="z", over=0.02, against="inside", clear=dict(front=0.8), moving=[dict(id="tilt", name=two("Inclinação", "Tilt"), kind="hinge", axis=[1, 0, 0], at=[0, "h * 0.55", 0], open=-14, seconds=1, when="stand == 1")], anchors=[anchor("look", "stand", [0, 0, "dz / 2 + 0.7"], 180)], facts=[fact("glass", "Área do espelho", "Mirror area", "gw * gh", "m2")])


# ------------------------------------------------------------------ coat rack
def coat(x, y, z, when):
    """A coat hung by the loop of its collar, its front to +z: x, y, z: the hook. Without a hanger its shoulders drop and its skirt falls in folds."""
    at = lambda a, b, c: [v(x, a), v(y, b), v(z, c)]
    o = at(0, 0, 0.055)
    return on(when, [skin([[0, q, 0] for q in (-1.02, -1.0, -0.8, -0.6, -0.42, -0.29, -0.2, -0.135, -0.09, -0.06)], [[0.212, 0.058, 0.05, 0.11], [0.217, 0.062, 0.053, 0.11], [0.204, 0.061, 0.052, 0.085], [0.188, 0.059, 0.05, 0.05], [0.176, 0.058, 0.05, 0.02], [0.168, 0.058, 0.05, 0], [0.15, 0.056, 0.048, 0], [0.118, 0.05, 0.044, 0], [0.082, 0.042, 0.038, 0], [0.06, 0.034, 0.032, 0]], o, "cloth", ALL, folds=9, steps=1, around=28, square=0.25),
        skin([[f"{sg} * {a}", b, c] for a, b, c in ((0.07, -0.105, 0), (0.118, -0.15, 0), (0.158, -0.225, 0), (0.188, -0.36, 0.004), (0.205, -0.52, 0.014), (0.218, -0.68, 0.032), (0.224, -0.752, 0.042))], [[0.04, 0.03], [0.054, 0.042], [0.058, 0.047], [0.054, 0.046], [0.05, 0.044], [0.046, 0.041], [0.043, 0.039]], o, "cloth", MID, count=2, steps=1, around=10),
        # the collar turned down round the neck, its lapels, how it closes, buttons and the flaps of its pockets
        lathe([[0.031, -0.004], [0.036, 0.006], [0.053, -0.037], [0.040, -0.012]], at(0, -0.055, 0.056), "cloth", MID, oval=1.75, around=18), tube(0.002, [[-0.022, -0.052, -0.03], [0, 0.006, -0.05], [0.022, -0.052, -0.03]], o, "cloth", NEAR, bend=0.014),
        skin([["(i == 0 ? 1 : -1) * 0.006", -0.4, 0.0585], [f"{sg} * 0.03", -0.3, 0.06], [f"{sg} * 0.052", -0.21, 0.058], [f"{sg} * 0.06", -0.15, 0.052], [f"{sg} * 0.05", -0.1, 0.044]], [[0.003, 0.003], [0.026, 0.0045], [0.043, 0.006], [0.036, 0.007], [0.016, 0.005]], o, "cloth", NEAR, count=2, steps=1, around=8), tube(0.0022, [[0.012, -0.4, 0.0595], [0.013, -0.75, 0.062], [0.014, -1.0, 0.0625]], o, "cloth", NEAR, bend=0.1),
        cyl(0.0105, 0.005, at(-0.008, "-0.45 - 0.12 * i", "0.1155 + 0.0012 * i"), "leather_brown", NEAR, count=4, turn=[90, 0, 0], hide="bottom"), box(0.1, 0.036, 0.007, at(f"{sg} * 0.108", -0.66, 0.1105), "cloth", NEAR, count=2, round=0.002, turn=[0, f"{sg} * 11", 0])])


def bag(x, y, z, yaw, when):
    """A shoulder bag on its strap: x, y, z: the hook."""
    t = [0, yaw, 0]
    c, s_ = f"cos({yaw})", f"sin({yaw})"
    at = lambda b, out: [v(x, f"{s_} * {out}"), v(y, b), v(z, f"{c} * {out}")]  # `out`: before the bag's own face
    return on(when, [tube(0.007, [[-0.13, -0.42, 0], [-0.02, 0.012, 0], [0.02, 0.012, 0], [0.13, -0.42, 0]], [x, y, z], "bag_m", MID, turn=t, bend=0.02, section="flat", thick=0.004), puff(0.32, 0.24, 0.1, at(-0.62, 0), "bag_m", ALL, turn=t, round=0.035, crown=0.012), box(0.29, 0.13, 0.008, at(-0.52, 0.05), "bag_m", NEAR, turn=t, round=0.003), box(0.035, 0.025, 0.006, at(-0.53, 0.057), "brass", NEAR, turn=t, round=0.0015)])


def hat(x, y, z, when):
    return [lathe([[0, 0], [0.157, 0.006], [0.09, 0.008], [0.08, 0.092], [0, 0.088]], [x, y, z], "cloth_sand", MID, when=when), lathe([[0.0885, 0.0085], [0.0935, 0.0085], [0.0905, 0.034], [0.083, 0.034]], [x, y, z], "cloth_graphite", NEAR, when=when)]


wall_hook = "(-w / 2 + w / nh * (i + 0.5))"
coat_rack = recipe("coat_rack", "Coat rack", M + "coat stand of 1.65 to 1.80 m with a base of 40 to 60 cm, wall rail with hooks every 12 to 20 cm at 1.60-1.70 m above the floor, coat of 1.00 m, bag with a strap of 40 to 50 cm", ["form == 0 ? base : w", "h", "form == 0 ? base : 0.32"], [W(0.5, 0.4, 2.4), H(1.76, 1.6, 2.0), choice("form", "Tipo", "Type", "stand", ("stand", "De pé", "Standing"), ("wall", "De parede com prateleira", "Wall rail with shelf")), switch("things", "Casaco, bolsa e chapéu", "Coat, bag and hat", True), stuff("frame", "Estrutura", "Frame", "walnut_warm", "wood paint metal"), METAL("brass", "Ganchos", "Hooks"), CLOTH("cloth_terracotta", "Casaco", "Coat", when="things"), stuff("bag_m", "Bolsa", "Bag", "leather_tan", "leather fabric", "things")],
    [on("form == 0", [cyl(0.0165, "h - 0.31", [0, 0.27, 0], "frame", ALL, grain="y"), lathe([[0.018, 0], [0.024, 0.012], [0.012, 0.03], [0.0215, 0.05, 0.012], [0, 0.07]], [0, "h - 0.07", 0], "metal", MID), tube(0.0125, [[0.012, 0.36, 0], [0.045, 0.27, 0], ["base / 2 - 0.05", 0.085, 0], ["base / 2 - 0.013", 0.0135, 0]], [0, 0, 0], "frame", ALL, count=4, turn=[0, "i * 90 + 45", 0], bend=0.08), box(0.028, 0.018, 0.026, ["(base / 2 - 0.014) * cos(i * 90 + 45)", 0, "(base / 2 - 0.014) * sin(i * 90 + 45)"], "rubber", NEAR, count=4, turn=[0, "-(i * 90 + 45)", 0]), cyl(0.027, 0.03, [0, 0.262, 0], "metal", NEAR, round=0.003), cyl(0.024, 0.02, [0, "i == 0 ? h - 0.16 : h - 0.42", 0], "metal", NEAR, count=2, round=0.003),
        tube(0.0062, [[0.014, 0, 0], [0.075, -0.018, 0], [0.125, 0.012, 0], [0.14, 0.065, 0]], [0, "i < 4 ? h - 0.15 : h - 0.41", 0], "metal", MID, count=8, turn=[0, "i * 90 + (i < 4 ? 0 : 45)", 0], bend=0.03), cyl(0.0085, 0.02, ["0.14 * cos(ya)", "i < 4 ? h - 0.087 : h - 0.347", "-0.14 * sin(ya)"], "metal", NEAR, count=8, top=0.012, let=dict(ya="i * 90 + (i < 4 ? 0 : 45)"))]),
     coat("0", "h - 0.13", "0.125", "form == 0 && things"), bag("0.128", "h - 0.142", "0", "90", "form == 0 && things"), hat("-0.13", "h - 0.079", "0", "form == 0 && things"),
     on("form == 1", [box("w", 0.13, 0.02, [0, "h - 0.25", -0.15], "frame", ALL, round=0.004, grain="x"), box("w", 0.02, 0.24, [0, "h - 0.115", -0.04], "frame", ALL, round=0.003, grain="x"), prism(0.02, [[0, 0], [0.012, -0.0], [0.2, 0.128, 0.02], [0.2, 0.135], [0, 0.135]], [f"{sg} * (w / 2 - 0.06)", "h - 0.25", -0.14], "frame", MID, count=2, turn=[0, -90, 0], round=0.002),
        tube(0.0062, [[0, 0, 0], [0, -0.03, 0.035], [0, -0.022, 0.07], [0, 0.02, 0.082]], [wall_hook, "h - 0.185", -0.14], "metal", MID, count="nh", bend=0.025), ball(0.011, [wall_hook, "h - 0.16", -0.058], "metal", NEAR, count="nh"), box(0.022, 0.05, 0.004, [wall_hook, "h - 0.21", -0.138], "metal", NEAR, count="nh", round=0.001)]),
     coat("w / nh * 0.5 - w / 2 + 0.08", "h - 0.205", "-0.105", "form == 1 && things"), bag("w / 2 - w / nh * 0.5", "h - 0.205", "-0.075", "0", "form == 1 && things && w > 0.75"), hat("w * 0.18", "h - 0.0945", "-0.03", "form == 1 && things && w > 0.6")],
    dict(base="min(w, 0.62)", nh="max(2, round(w / 0.15))"), fixed="z", loose=True, over=0.14, against="inside", anchors=[anchor("hang", "hand", [0, "h - 0.15", 0.2], 180), anchor("stand", "stand", [0, 0, 0.6], 180)], facts=[fact("hooks", "Ganchos", "Hooks", "form == 0 ? 8 : nh")])

# ------------------------------------------------------------------ chest
D_ = "(d / 2 - 0.006)"
chest = recipe("chest", "Chest", M + "chest of 80 cm to 1.20 m by 40 to 50 cm and 45 to 55 cm high, boards of 18 mm, lid that opens 80 degrees with a hinge at the back", ["w", "h", "d"], [W(1.0, 0.5, 1.6), D(0.48, 0.34, 0.65), H(0.5, 0.36, 0.75), choice("lid", "Tampa", "Lid", "dome", ("flat", "Reta", "Flat"), ("dome", "Curva", "Domed"), ("bench", "Estofada, para sentar", "Padded seat")), switch("straps", "Cintas de metal", "Metal straps", True), FRAME("oak_smoked", "Madeira", "Wood", "wood paint"), METAL("brass", "Ferragens", "Fittings"), CLOTH("cloth_petrol", "Estofado", "Upholstery", when="lid == 2")],
    [box("w - 0.012", "hb / np - 0.0015", 0.018, [0, "0.03 + hb / np * (i % np)", "(i < np ? 1 : -1) * (d / 2 - 0.015)"], "frame", ALL, count="np * 2", round=0.003, grain="x"), box(0.018, "hb / np - 0.0015", "d - 0.049", [f"{sx} * (w / 2 - 0.015)", "0.03 + hb / np * floor(i / 2)", 0], "frame", ALL, count="np * 2", round=0.003, hide="front back", grain="z"), box("w - 0.05", 0.012, "d - 0.05", [0, 0.034, 0], "pine", NEAR, hide="left right front back"), box(0.07, 0.03, 0.07, [f"{sx} * (w / 2 - 0.05)", 0, f"{sz} * (d / 2 - 0.05)"], "frame", MID, count=4, round=0.004),
     on("lid != 1", [box("w", 0.022, "d", [0, "ht + lh - 0.022", 0], "frame", ALL, round=0.005, grain="x", moves="lid"), box("w - 0.012", "lh - 0.023", 0.018, [0, "ht + 0.002", f"{sg} * (d / 2 - 0.015)"], "frame", ALL, count=2, round=0.003, grain="x", moves="lid"), box(0.018, "lh - 0.023", "d - 0.049", [f"{sg} * (w / 2 - 0.015)", "ht + 0.002", 0], "frame", ALL, count=2, round=0.003, hide="front back", grain="z", moves="lid")]),
     cushion("w - 0.01", 0.07, "d - 0.01", [0, "ht + lh - 0.001", 0], when="lid == 2", moves="lid"),
     on("lid == 1", [profile([[D_, 0], [D_, 0.035, 0, "lh - 0.037"], [f"-{D_}", 0.035], [f"-{D_}", 0], [f"-{D_} + 0.018", 0], [f"-{D_} + 0.018", 0.035, 0, "-(lh - 0.057)"], [f"{D_} - 0.018", 0.035], [f"{D_} - 0.018", 0]], "w - 0.014", [0, "ht + 0.002", 0], "frame", ALL, round=0.002, moves="lid", grain="z"), profile([[f"-{D_} + 0.0185", 0], [f"{D_} - 0.0185", 0], [f"{D_} - 0.0185", 0.035, 0, "lh - 0.0575"], [f"-{D_} + 0.0185", 0.035]], 0.016, [f"{sg} * (w / 2 - 0.018)", "ht + 0.002", 0], "frame", ALL, count=2, moves="lid"),
        *[profile([[f"{D_} + 0.0025", 0], [f"{D_} + 0.0025", 0.035, 0, "lh - 0.0355"], [f"-{D_} - 0.0025", 0.035], [f"-{D_} - 0.0025", 0], [f"-{D_} + 0.001", 0], [f"-{D_} + 0.001", 0.035, 0, "-(lh - 0.0385)"], [f"{D_} - 0.001", 0.035], [f"{D_} - 0.001", 0]], 0.034, ["-(w - 0.16) / 2 + (w - 0.16) * i / (ns - 1)", "ht + 0.002", 0], "metal", MID, count="straps ? ns : 0", moves="lid")]]),
     on("straps", [box(0.034, "hb - 0.002", 0.0025, ["-(w - 0.16) / 2 + (w - 0.16) * i / (ns - 1)", 0.03, "d / 2 - 0.0048"], "metal", MID, count="ns"), box(0.034, "lh - 0.026", 0.0025, ["-(w - 0.16) / 2 + (w - 0.16) * i / (ns - 1)", "ht + 0.002", "d / 2 - 0.0048"], "metal", MID, count="lid == 1 ? 0 : ns", moves="lid"), box(0.05, 0.05, 0.05, [f"{sx} * (w / 2 - 0.0295)", 0.0285, f"{sz} * (d / 2 - 0.0295)"], "metal", MID, count=4, round=0.003), cyl(0.0045, 0.003, ["-(w - 0.16) / 2 + (w - 0.16) * floor(i / 3) / (ns - 1)", "0.07 + (hb - 0.08) * (i % 3) / 2", "d / 2 - 0.0035"], "metal", NEAR, count="ns * 3", turn=[90, 0, 0], top=0.0025)]),
     cyl(0.0055, "w - 0.06", [0, "ht + 0.001 - (w - 0.06) / 2", "-d / 2 + 0.0015"], "metal", NEAR, turn=[0, 0, 90]), box(0.07, 0.075, 0.003, [0, "ht - 0.08", "d / 2 - 0.0045"], "metal", MID, round=0.001), box(0.03, 0.075, 0.006, [0, "ht - 0.045", "d / 2 + 0.0005"], "metal", MID, round=0.0015, moves="lid"), cyl(0.0055, 0.002, [0, "ht - 0.066", "d / 2 - 0.0025"], "shadow_gap", NEAR, turn=[90, 0, 0]),
     tube(0.007, [[0, 0, -0.06], [0.03, -0.035, -0.05], [0.03, -0.035, 0.05], [0, 0, 0.06]], [f"{sg} * (w / 2 - 0.006)", "0.03 + hb * 0.7", 0], "metal", MID, count=2, turn=[0, "i == 0 ? 180 : 0", 0], bend=0.015), box(0.004, 0.03, 0.03, [f"{sx} * (w / 2 - 0.0045)", "0.015 + hb * 0.7", f"{sz} * 0.06"], "metal", NEAR, count=4, round=0.001),
     box("(w - 0.12) / nf - 0.03", 0.055, "d - 0.12", ["-(w - 0.12) / 2 + (w - 0.12) / nf * (i % nf + 0.5)", "0.047 + 0.056 * floor(i / nf)", 0], CLOTHES, NEAR, count="nf * max(1, floor((hb - 0.09) / 0.056))", pick="floor(rand(i + 8) * 7.99)", round=0.012)],
    dict(lh="lid == 1 ? 0.06 + d * 0.26 : 0.075", hb="h - 0.03 - lh - (lid == 2 ? 0.07 : 0)", ht="0.03 + hb", np="max(2, round(hb / 0.1))", ns="max(2, round(w / 0.42))", nf="max(1, round(w / 0.45))", ns_="max(1, floor(w / 0.55))"), over=0.035, clear=dict(front=0.6), moving=[dict(id="lid", name=two("Tampa", "Lid"), kind="hinge", axis=[1, 0, 0], at=[0, "ht", "-d / 2 + 0.006"], open=-82, seconds=1.2)], anchors=[anchor("open", "hand", [0, "ht", "d / 2"], 180), anchor("seat", "sit", ["(i - (ns_ - 1) / 2) * 0.55", "h", 0.02], 0, count="ns_", when="lid == 2")], facts=[fact("litres", "Volume interno", "Inside", "(w - 0.05) * (d - 0.05) * hb * 1000", "L")])

if __name__ == "__main__":
    save(bed, single, canopy, bunk, loft, bedside, wardrobe, closet, vanity, floor_mirror, coat_rack, chest)
