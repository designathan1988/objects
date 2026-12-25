"""What the shop and the restaurant share: goods on a shelf, price rails, digits, bent glass, fruit, food in trays. In the formulas of a helper `c` is the cell and `k` the thing in it."""
import json
import re

from facade import DIGIT
from parts import *

M = "Medidas de mercado: "
W = lambda d, lo, hi, pt="Largura", en="Width", **k: length("w", pt, en, d, lo, hi, "x", **k)
D = lambda d, lo, hi, pt="Profundidade", en="Depth", **k: length("d", pt, en, d, lo, hi, "z", **k)
H = lambda d, lo, hi, pt="Altura", en="Height", **k: length("h", pt, en, d, lo, hi, "y", **k)
BODY = lambda d="lacquer_white", pt="Corpo", en="Body", id="body": stuff(id, pt, en, d, "wood paint metal")
ACCENT = lambda d="lacquer_blue", pt="Destaque", en="Accent", id="accent", when=None: stuff(id, pt, en, d, "paint wood metal", when)
INOX = lambda d="steel_brushed", pt="Inox", en="Stainless steel", id="metal", when=None: stuff(id, pt, en, d, "metal", when)
PACKS = ["pack_coral", "pack_teal", "pack_mustard", "pack_cream", "pack_navy", "pack_leaf", "pack_rose", "pack_sky"]
FLASKS = ["glass_green", "pack_sky", "glass_amber", "pack_cream", "pack_leaf", "pack_mustard"]
FLAT = "left right back top bottom"
rides = lambda id, parts: [{**p, "moves": id} for p in flat_list(parts)]  # parts that go with a moving thing


def keep(*recipes):
    """Saves them, each part with only the sums it uses: a set of sums is shared by many parts, and the spare ones would slow the dragging."""
    speaks = lambda thing: set(re.findall(r"[A-Za-z_]\w*", json.dumps(thing)))
    for p in (p for r in recipes for p in r["parts"] if "let" in p):
        used, kept = speaks({k: x for k, x in p.items() if k != "let"}), []
        for sum_ in reversed(p["let"]):  # a sum may only use those before it
            if sum_["id"] in used:
                kept.insert(0, sum_)
                used |= speaks(sum_["is"])
        p["let"] = kept
        if not kept:
            del p["let"]
    save(*recipes)


def stock(cells, per, x, y, z, cw, ch, deep, face="1", full="1", seed="0", mid="4", far="1"):
    """Goods in shelf cells: boxes high and low, tins and bottles near (one kind to a cell, sold side by side); `mid` blocks to a cell at medium distance and `far` from afar, each as
    high, as deep and of the colour of the goods it stands for.
    x: the middle of cell c; y: the top of its shelf; z: the line the goods stand on, their backs `deep` behind it; face: 1 to the front, -1 to the back."""
    lay = f"({per}) < 7 ? (c % 3 == 1 ? 3 : 0) : (c + floor(rand({seed} + 1) * 5)) % 5"  # few to a cell: boxes alone, so that the shelf is still full
    own = dict(c=f"floor(i / ({per}))", k=f"i % ({per})", kd=lay, pw=f"({cw}) / ({per})", tn=f"c * 7 + floor(k / 2) * 3 + {seed}", px=v(x, f"-({cw}) / 2 + pw * (k + 0.5)"))
    there = f"k + 0.5 < ({per}) * ({full})"
    pick = "floor(rand(tn + 20) * 7.99)"
    dp = f"({deep}) * (0.62 + 0.3 * rand(tn + 40))"
    ph = f"({ch}) * (kd == 3 ? 0.62 : 0.6 + 0.36 * rand(tn + 60))"
    n = f"({cells}) * ({per})"
    pz = lambda half: v(z, f"-({face}) * ({half})")
    r = f"min(pw * 0.44, 0.04)"
    of_block = lambda m: {**own, "c": f"floor(i / ({m}))", "k": f"floor((i % ({m}) + 0.5) * ({per}) / ({m}))", "px": v(x, f"({cw}) * ((i % ({m}) + 0.5) / ({m}) - 0.5)")}  # the thing in the middle of one of a cell's m blocks
    seen = lambda m: f"(i % ({m}) + 0.5) / ({m}) < ({full})"

    def blocks(m, lv):
        own, wide = of_block(m), f"({cw}) / ({m})"
        kw = dict(count=f"({cells}) * ({m})", let=own)
        out = [box(f"{wide} * 0.93", ph, dp, ["px", y, pz(f"({dp}) / 2 + 0.003")], PACKS, lv, when=f"(kd == 0 || kd == 2 || kd == 3) && {seen(m)}", pick=pick, turn=[0, f"({face}) > 0 ? 0 : 180", 0], hide="bottom", label=dict(material=["label_cream", "label_cream", "label_gold", "paper_white"], pick="floor(rand(tn + 30) * 3.99)", at=[0.12, 0.4, 0.88, 0.72]), **kw),
               box(f"{wide} - pw + {r} * 1.9", f"min(({ch}) * 0.72, 0.17)", f"{r} * 1.8", ["px", y, pz(f"{r} + 0.004")], PACKS, lv, when=f"kd == 1 && {seen(m)}", pick=pick, hide="bottom", **kw)]
        return out + [box(f"{wide} - pw + {r} * 1.7", f"({ch}) * 0.68", f"{r} * 1.7", ["px", y, pz(f"{r} + 0.004")], FLASKS, lv, when=f"kd == 4 && {seen(m)}", pick="floor(rand(tn + 20) * 5.99)", hide="bottom", **kw)] * (lv == FAR)

    return [box("pw * (0.86 + 0.08 * rand(tn + 80))", ph, dp, ["px", y, pz(f"({dp}) / 2 + 0.006 * rand(i + 90)")], PACKS, NEAR, let=own, count=n, when=f"(kd == 0 || kd == 2 || kd == 3) && {there}", pick=pick, turn=[0, f"({face}) > 0 ? 0 : 180", 0], round=0.003, hide="bottom back", label=dict(material=["label_cream", "label_cream", "label_gold", "paper_white"], pick="floor(rand(tn + 30) * 3.99)", at=[0.14, "0.34 + 0.14 * rand(tn + 31)", 0.86, "0.66 + 0.16 * rand(tn + 32)"])),
            cyl(r, f"min(({ch}) * 0.72, 0.17)", ["px", y, pz(f"{r} + 0.004")], PACKS, NEAR, let=own, count=n, when=f"kd == 1 && {there}", pick=pick),
            lathe([[r, 0], [r, f"({ch}) * 0.56"], [f"{r} * 0.4", f"({ch}) * 0.76"], [f"{r} * 0.4", f"({ch}) * 0.86"]], ["px", y, pz(f"{r} + 0.004")], FLASKS, NEAR, let=own, count=n, when=f"kd == 4 && {there}", pick="floor(rand(tn + 20) * 5.99)"),
            box(f"{r} * 0.9", f"({ch}) * 0.08", f"{r} * 0.9", ["px", v(y, f"({ch}) * 0.84"), pz(f"{r} + 0.004")], ["pack_navy", "pack_coral", "paper_white"], NEAR, let=own, count=n, when=f"kd == 4 && {there}", pick="floor(rand(tn + 21) * 2.99)", hide="bottom"),
            [blocks(m, lv) for m, lv in ((mid, [1, 1]), (far, FAR))],
            # two bottles in one outline
            prism(f"{r} * 1.7", [["-e - q", 0], ["e + q", 0], ["e + q", f"({ch}) * 0.56"], ["e + q * 0.4", f"({ch}) * 0.82"], ["e - q * 0.4", f"({ch}) * 0.82"], ["e - q", f"({ch}) * 0.56"], ["q - e", f"({ch}) * 0.56"], ["q * 0.4 - e", f"({ch}) * 0.82"], ["-e - q * 0.4", f"({ch}) * 0.82"], ["-e - q", f"({ch}) * 0.56"]], ["px", y, pz(f"{r} + 0.004")], FLASKS, [1, 1], count=f"({cells}) * ({mid})", let=dict(**of_block(mid), e=f"({cw}) / ({mid}) / 4", q=f"min({r} * ({per}) / ({mid}) / 2, e * 0.95)"), when=f"kd == 4 && {seen(mid)}", pick="floor(rand(tn + 20) * 5.99)")]


def price_rail(cells, x, y, z, cw, face="1", m="accent", tags="2"):
    """The strip on a shelf's front edge, with `tags` paper tags to a cell (2 or 0). z: the shelf's edge."""
    f = f"({face})"
    return [box(cw, 0.034, 0.004, [x, y, v(z, f"{f} * 0.0025")], m, MID, let=dict(c="i"), count=cells, hide="left right"),
            box(0.055, 0.026, 0.001, [v(x, f"({cw}) * (i % 2 == 0 ? -0.24 : 0.22)"), v(y, 0.004), v(z, f"{f} * 0.0055")], ["paper_white", "paper_white", "label_gold"], NEAR, let=dict(c="floor(i / 2)"), count=f"({cells}) * ({tags})", pick="floor(rand(i + 11) * 2.99)", turn=[0, f"{f} > 0 ? 0 : 180", 0], hide=FLAT)]


def digit(which, cap, at, m, count=None, let=None, turn=None, lv=NEAR, when="1", r=0.07):
    """One figure, 0 to 9, written with strokes; `which` is a formula, `at` the middle of its foot, `cap` its height."""
    return [tube(f"({cap}) * {r}", [[f"({cap}) * {x - 0.28:.3f}", f"({cap}) * {y}", 0] for x, y in line], at, m, lv, let=let, count=count, when=f"({which}) == {n} && ({when})", turn=turn) for n, lines in DIGIT.items() for line in lines]


def bent_glass(z0, y0, y1, z1, r, long, x, m="glass", t=0.008, lv=ALL, **k):
    """A sheet of glass that goes up at z0 from y0, bends by the radius r and lies flat at y1 back to z1 (z1 < z0)."""
    return profile([[z0, y0], [z0, y1, r], [z1, y1], [z1, f"({y1}) - {t}"], [f"({z0}) - {t}", f"({y1}) - {t}", f"({r}) - {t}"], [f"({z0}) - {t}", y0]], long, [x, 0, 0], m, lv, **k)


def fruit(r, at, m, count, let, when=None, squash="1", **k):
    """The part of a round fruit that shows above the heap: a dome. `at` is the fruit's middle."""
    return lathe([[f"({r}) * 0.966", f"({r}) * {squash} * 0.26"], [f"({r}) * 0.61", f"({r}) * {squash} * 0.79"], [0, f"({r}) * {squash}"]], at, m, NEAR, count=count, let=let, when=when, **k)


def led(w, at, m="lamp_strip", lv=MID, **k):
    """A strip of light under a shelf: lit when the object is on."""
    return box(w, 0.008, 0.02, at, m, lv, hide="left right top", **k)


# ------------------------------------------------------------------ a showcase with a glass front, straight or bent
def showcase(low, bend, front="body", top="metal", slab="0.34 * d"):
    """The case of a butcher, a baker or an ice cream shop: a closed base up to `low`, glass in front, over it and at both ends, sliding panes behind.
    It speaks of w, d, h; `bend` is the radius of the glass between front and top, `slab` how deep the solid top behind the glass is. Returns (parts, moving)."""
    zf, zb, long = "d / 2 - 0.02", "-d / 2 + 0.02", f"(h - ({low}))"
    parts = [box("w - 0.08", 0.1, "d - 0.14", [0, 0, 0], "plastic_black", ALL, hide="top bottom"), box("w", f"({low}) - 0.1", "d", [0, 0.1, 0], front, ALL, round=0.006), box("w - 0.002", 0.026, 0.012, [0, f"({low}) - 0.05", "d / 2 + 0.002"], "metal", MID, round=0.003), box(0.003, f"({low}) - 0.17", 0.001, ["-w / 2 + w / max(1, round(w)) * (i + 1)", 0.11, "d / 2 + 0.0002"], "shadow_gap", NEAR, count="max(1, round(w)) - 1", hide="left right back top bottom"),
             bent_glass(zf, low, "h - 0.004", f"{zb} + {slab} - 0.01", bend, "w / mg - 0.004", "-w / 2 + w / mg * (i + 0.5)", count="mg"), profile([[zb, low], [f"{zf} - 0.009", low], [f"{zf} - 0.009", "h - 0.013", f"max(0.001, ({bend}) - 0.01)"], [zb, "h - 0.013"]], 0.008, [f"{sg} * (w / 2 - 0.012)", 0, 0], "glass", ALL, count=2),
             box("w", 0.018, slab, [0, "h - 0.018", f"-d / 2 + ({slab}) / 2"], top, ALL, round=0.003), box(0.024, f"{long} - 0.018", 0.024, [f"{sg} * (w / 2 - 0.012)", low, "-d / 2 + 0.012"], "metal", ALL, count=2, round=0.002, hide="top bottom"), box("w", 0.014, 0.022, [0, low, f"{sg} * (d / 2 - 0.016)"], "metal", MID, count=2, round=0.002),
             box("w / (2 * mg) + 0.012", f"{long} - 0.04", 0.005, ["-w / 2 + w / (2 * mg) * (i + 0.5)", f"({low}) + 0.018", "-d / 2 + 0.008 + (i % 2) * 0.008"], "glass", MID, count="2 * mg", hide="top bottom", moves="back"), box(0.014, 0.1, 0.006, ["-w / 2 + w / (2 * mg) * (i + (i % 2 == 0 ? 0.12 : 0.88))", f"({low}) + {long} * 0.45", "-d / 2 + 0.003 + (i % 2) * 0.008"], "metal", NEAR, count="2 * mg", moves="back"),
             led("w - 0.08", [0, "h - 0.0265", f"-d / 2 + ({slab}) - 0.03"])]
    return parts, dict(id="back", name=two("Portas de trás", "Rear doors"), kind="slide", axis=[1, 0, 0], each="2 * mg", open="(i % 2 == 0 ? 1 : -1) * (w / (2 * mg) - 0.03)", seconds=0.6)


CASE_LIGHT = dict(at=["-w / 2 + w / mg * (i + 0.5)", "h - 0.05", 0], lumens=700, kelvin=4000, cone=150, count="mg")


def tilted(t, y0="0", z0="0"):
    """Places on a plane that leans forward by t degrees through (y0, z0): f(q, p, high) gives (y, z) for q metres down the slope and p above it; `high` is the height of a box, whose place is its foot."""
    return lambda q, p, high=0: (v(y0, f"-({q}) * sin({t})", f"({p}) * cos({t})", f"-({high}) / 2" if high else 0), v(z0, f"({q}) * cos({t})", f"({p}) * sin({t})"))


def tag(x, y, z, count, let=None, when=None, lean=-14):
    """A price ticket on a small stand."""
    return box(0.075, 0.05, 0.003, [x, y, z], "paper_white", NEAR, turn=[lean, 0, 0], count=count, let=let, when=when, hide="bottom", label=dict(material=["pack_coral", "pack_navy", "pack_leaf"], pick="i", at=[0.08, 0.55, 0.92, 0.9]))
