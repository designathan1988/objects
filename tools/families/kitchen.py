"""interior.kitchen, first half: what the pieces of a kitchen share (fronts that open, bowls, hobs, ovens, racks, food) and the appliances.
kitchen2.py writes the cabinets with these same helpers. Usage: python tools/families/kitchen.py"""
import math
from parts import *

M = "Market sizes: "
W = lambda d, lo, hi, pt="Largura", en="Width", **k: length("w", pt, en, d, lo, hi, "x", **k)
D = lambda d, lo, hi, pt="Profundidade", en="Depth", **k: length("d", pt, en, d, lo, hi, "z", **k)
H = lambda d, lo, hi, pt="Altura", en="Height", **k: length("h", pt, en, d, lo, hi, "y", **k)
BODY = lambda d="steel_brushed", pt="Acabamento", en="Finish": stuff("front", pt, en, d, "metal paint")
FULL = lambda d=0.7, pt="Mantimentos", en="Food inside", when=None: ratio("full", pt, en, d, when=when)
rect = lambda x0, y0, x1, y1, r=0: [[x0, y0, r], [x1, y0, r], [x1, y1, r], [x0, y1, r]]
PACKS = ["pack_coral", "pack_teal", "pack_mustard", "pack_cream", "pack_navy", "pack_leaf", "pack_sky"]
unbaked = lambda parts: [{**p, "today": "skip"} for p in flat_list(parts)]  # what a closed piece hides from the table of today
both = lambda *t: " && ".join(f"({q})" for q in t if q) or None


def slab(w, d, t, at, m, lv=ALL, holes=(), r=0, **k):
    """A level plate w by d with corners eased by `r` and real holes: (x, z, w, d, r) from its middle. at[1] is its underside."""
    spot = lambda x, z, a, b, q: rect(f"{x} - ({a}) / 2", f"-({z}) - ({b}) / 2", f"{x} + ({a}) / 2", f"-({z}) + ({b}) / 2", q)
    return upright(spot("0", 0, w, d, r), t, at, m, lv, holes=[spot(*q) for q in holes] or None, grain="x", **k)


def frame(w, h, t, deep, at, m, lv=MID, r=0, inner=0, **k):
    """An upright frame seen from the front, w by h outside, its border `t` wide. at: the middle of its foot, halfway through its depth."""
    return prism(deep, rect(f"-({w}) / 2", 0, f"({w}) / 2", h, r), at, m, lv, holes=[rect(f"-({w}) / 2 + {t}", t, f"({w}) / 2 - {t}", f"({h}) - {t}", inner)], **k)


def grip(long, at, upright_=False, out="0.045", r=0.008, **k):
    """The bar handle of an appliance on its two posts."""
    a, b = f"-({long}) / 2", f"({long}) / 2"
    path = [[0, a, 0], [0, a, out], [0, b, out], [0, b, 0]] if upright_ else [[a, 0, 0], [a, 0, out], [b, 0, out], [b, 0, 0]]
    return tube(r, path, at, "metal", MID, bend=0.014, **k)


def knobs(n, x, y, z, r=0.019):
    """Knobs on an upright panel, each with its mark. x may use i."""
    deep = 0.024
    return [cyl(r, deep, [x, v(y, -deep / 2), v(z, deep / 2)], "metal", MID, top=r * 0.86, count=n, turn=[90, 0, 0], round=0.002), box(0.003, r * 0.9, 0.0012, [x, y, v(z, deep, -0.0002)], "shadow_gap", NEAR, count=n)]


# ------------------------------------------------------------------ cabinets
def leaves(n, x, y, z, lw, lh, moves, let, when, style, pane=None):
    """Fronts 18 mm thick, one to each copy: flat, framed round a sunk panel, or (with `pane`, a third style) framed round a glass. z: their back."""
    l = {**let, "bd": f"min(0.058, ({lh}) * 0.27)"}
    kw = dict(let=l, count=n, moves=moves)
    a, b = f"({lw}) - 0.003", f"({lh}) - 0.003"
    at = [x, v(y, 0.0015), v(z, 0.009)]
    out = [box(a, b, 0.018, at, "front", ALL, when=both(when, f"{style} == 0"), round=0.0015, grain="y", **kw), frame(a, b, "bd", 0.018, at, "front", ALL, when=both(when, f"{style} >= 1"), round=0.0015, grain="y", **kw),
           box(f"{a} - 2 * bd + 0.002", f"{b} - 2 * bd + 0.002", 0.007, [x, v(y, "bd", 0.0005), v(z, 0.007)], "front", ALL, when=both(when, f"{style} == 1"), hide="left right top bottom", grain="y", **kw)]
    if pane:
        out.append(box(f"{a} - 2 * bd + 0.002", f"{b} - 2 * bd + 0.002", 0.005, [x, v(y, "bd", 0.0005), v(z, 0.007)], pane, ALL, when=both(when, f"{style} == 2"), hide="left right top bottom", **kw))
    return out


def drawer_box(x, y, z, w, h, long, moves, m="lacquer_white", **k):
    """The box behind a drawer's front: two sides, a floor and a back. z: its front end; `long`: how deep it goes. For many: `count` drawers, and `let(k)`, the names the formulas use, k being the drawer's number."""
    each, let = k.pop("count", "1"), k.pop("let", lambda k: {})
    kw = dict(moves=moves, **k)
    return [box(0.012, h, f"({long}) - 0.013", [v(x, f"{sx} * (({w}) / 2 - 0.006)"), y, v(z, f"-({long}) / 2 + 0.0065")], m, NEAR, let=let("floor(i / 2)"), count=f"({each}) * 2", hide="bottom", grain="z", **kw), box(f"({w}) - 0.0245", 0.008, f"({long}) - 0.013", [x, y, v(z, f"-({long}) / 2 + 0.0065")], m, NEAR, let=let("i"), count=each, hide="left right", **kw),
            box(w, h, 0.012, [x, y, v(z, f"-({long}) + 0.006")], m, NEAR, let=let("i"), count=each, hide="bottom", grain="x", **kw)]


def units(n, x0, ew, y0, y1, z, deep, q, style="style", low=False, pane=None, door="door", drawer="drawer", when=None, reach=None):
    """The fronts of n modules `ew` wide from x0, between y0 and y1. q(u): what module u has: 0 doors, 1 a drawer over doors, 2 three drawers, else nothing.
    `pair`, a name of the recipe, says whether a module has two doors, and where not, two single doors side by side open from the middle, as those of a wardrobe; z: the back of the fronts; `low`: the handles at the foot of the doors (wall cabinets); `reach`: at that height (tall ones). Gives (parts, moving)."""
    dh = "0.165"
    lw = f"(({ew}) / (pair ? 2 : 1))"
    rest = f"(({y1}) - ({y0}) - {dh})"
    let = dict(u="floor(i / 2)", s_="i % 2", q_=q("floor(i / 2)"), top_=f"q_ == 1 ? ({y1}) - {dh} : ({y1})")
    has = both(when, "q_ == 0 || q_ == 1", f"pair || s_ == 0")
    x = v(x0, f"({ew}) * u", f"{lw} * (s_ + 0.5)")
    parts = leaves(f"({n}) * 2", x, y0, z, lw, f"top_ - ({y0})", door, let, has, style, pane)
    parts += on(has, handles(f"({n}) * 2", v(x, f"((pair ? s_ : ({n}) == 2 && u == 1 ? 1 : 0) == 0 ? 1 : -1) * ({lw} / 2 - 0.032)"), reach or (v(y0, 0.13) if low else "top_ - 0.13"), v(z, 0.018), door, True, more=let))
    at = lambda i_: v(x0, f"({ew}) * floor(i / 2)", f"(pair ? {lw} * (i % 2) * 2 : (({n}) == 2 && i == 2 ? ({ew}) : 0))" if i_ else 0)
    moving = [dict(id=door, name=two("Portas", "Doors"), kind="hinge", axis=[0, 1, 0], each=f"({n}) * 2", when=both(when, f"{q('floor(i / 2)')} == 0 || {q('floor(i / 2)')} == 1", f"pair || i % 2 == 0"), at=[at(True), 0, v(z, 0.018)], open=f"(pair && ({n}) > 1 ? 84 : 100) * ((pair ? i % 2 == 0 : !(({n}) == 2 && i == 2)) ? -1 : 1)", seconds=0.7)]  # two doors that swing from one upright must not meet
    if drawer:
        own = lambda per: dict(u=f"floor(i / {per * 3})", r_=f"floor(i / {per}) % 3", q_=q(f"floor(i / {per * 3})"), hh=f"r_ == 2 ? {dh} : {rest} / 2", yy=f"({y0}) + r_ * {rest} / 2")
        is_ = both(when, "q_ == 2 || (q_ == 1 && r_ == 2)")
        cx = v(x0, f"({ew}) * (u + 0.5)")
        parts += leaves(f"({n}) * 3", cx, "yy", z, ew, "hh", drawer, own(1), is_, style)
        parts += on(is_, handles(f"({n}) * 3", cx, "yy + hh * 0.62", v(z, 0.018), drawer, False, long=f"min(0.18, ({ew}) * 0.4)", more=own(1)))
        kw = dict(moves=drawer, when=is_)
        parts += drawer_box(cx, "yy + hh * 0.14", v(z, -0.001), f"({ew}) - 0.05", "hh * 0.6", f"({deep}) - 0.02", drawer, count=f"({n}) * 3", let=lambda k: {a: q.replace("i /", f"{k} /") for a, q in own(1).items()}, when=is_)
        moving.append(dict(id=drawer, name=two("Gavetas", "Drawers"), kind="slide", axis=[0, 0, 1], each=f"({n}) * 3", when=both(when, f"{q('floor(i / 3)')} == 2 || ({q('floor(i / 3)')} == 1 && i % 3 == 2)"), open=f"({deep}) * 0.8", seconds=0.6))
    return parts, moving


def boards(n, w, y0, y1, z, deep, q, top=False):
    """What stands behind the fronts of `units`: ends, uprights at the modules' lines, bottom, back, rails or a top, shelves behind doors (q(u) < 2), plinth."""
    ew, t, inner = f"(({w}) / ({n}))", "0.018", "lacquer_white"
    return [box(t, f"({y1}) - ({y0})", deep, [f"{sg} * (({w}) - {t}) / 2", y0, z], "front", MID, count=2, round=0.001, grain="y"), box(t, f"({y1}) - ({y0}) - 0.036", f"({deep}) - 0.014", [f"-({w}) / 2 + {ew} * (i + 1)", v(y0, t), v(z, 0.0025)], inner, MID, count=f"({n}) - 1", hide="top bottom", grain="y"),
            box(f"({w}) - 0.036", t, f"({deep}) - 0.002", [0, y0, z], inner, MID, hide="left right", grain="x"), box(f"({w}) - 0.036", t, f"({deep}) - 0.002" if top else "0.09", [0, f"({y1}) - 0.018", z if top else v(z, f"{sg} * (({deep}) / 2 - 0.046)")], "front" if top else inner, MID, count=1 if top else 2, hide="left right", grain="x"),
            box(f"{ew} - 0.0365", 0.016, f"({deep}) - 0.04", [f"-({w}) / 2 + {ew} * (u + 0.5)", f"({y0}) + (({y1}) - ({y0})) * 0.5", v(z, -0.008)], inner, NEAR, let=dict(u="i", q_=q("i")), count=n, when="q_ < 2", hide="left right", grain="x"),
            box(w, f"({y1}) - ({y0}) - 0.001", deep, [0, y0, z], "front", FAR, hide="top bottom"),
            box(f"({w}) - 0.036", f"({y1}) - ({y0}) - 0.036", 0.006, [0, v(y0, t), v(z, f"-({deep}) / 2 + 0.005")], inner, MID, hide="left right top bottom"), box(f"({w}) - 0.01", y0, 0.016, [0, 0, v(z, f"({deep}) / 2 - 0.045")], "lacquer_graphite", ALL, hide="bottom", grain="x"),
            box(0.016, y0, f"({deep}) - 0.0745", [f"{sg} * (({w}) / 2 - 0.013)", 0, v(z, -0.01575)], "lacquer_graphite", MID, count=2, hide="top bottom")]


# ------------------------------------------------------------------ water, fire
def bowl(x, y, z, w, d, deep, when):
    """A steel bowl with rounded corners hung under a worktop, its drain and the trap below. y: its rim."""
    kw = dict(when=when)
    spot = f"-({d}) * 0.1"
    return [slab(f"({w}) + 0.014", f"({d}) + 0.014", deep, [x, f"({y}) - ({deep})", z], "steel_brushed", MID, holes=[("0", 0, w, d, 0.035)], r=0.04, **kw), slab(f"({w}) + 0.013", f"({d}) + 0.013", 0.003, [x, f"({y}) - ({deep}) - 0.003", z], "steel_brushed", MID, r=0.04, **kw),
            cyl(0.044, 0.0025, [x, f"({y}) - ({deep})", v(z, spot)], "steel", NEAR, round=0.001, **kw), cyl(0.03, 0.003, [x, f"({y}) - ({deep})", v(z, spot)], "shadow_gap", NEAR, hide="bottom", **kw),
            tube(0.02, [[0, 0, 0], [0, -0.13, 0], [0, -0.13, -0.1], [0, -0.05, -0.1], [0, -0.05, -0.17]], [x, f"({y}) - ({deep}) - 0.003", v(z, spot)], "plastic_white", NEAR, **kw)]


def faucet(at, count=None, when=None):
    """A swan-necked mixer with its lever; the water falls at +z."""
    reach, tall = 0.19, 0.36
    kw = dict(count=count, when=when)
    x, y, z = at
    return [cyl(0.026, 0.012, at, "metal", NEAR, round=0.003, **kw), cyl(0.019, 0.08, [x, v(y, 0.01), z], "metal", NEAR, round=0.002, **kw), tube(0.0115, [[0, 0.01, 0], [0, tall, 0], [0, tall, reach], [0, tall - 0.13, reach]], at, "metal", MID, bend=reach / 2 - 0.001, **kw), cyl(0.014, 0.035, [x, v(y, tall - 0.16), v(z, reach)], "metal", NEAR, round=0.002, **kw), tube(0.006, [[0.015, 0.062, 0], [0.04, 0.066, 0], [0.095, 0.092, 0.01]], at, "metal", NEAR, bend=0.02, **kw)]


def hob(x, y, z, w, d, nb, kind="0", when=None):
    """Burners on a flat top: `kind` 0 gas, with cast grates 42 mm high, 1 induction rings. nb: 4, 5 (a large one in the middle) or 6. Each column of burners has its own grate."""
    cols = f"(({nb}) == 4 ? 2 : 3)"
    cw = f"(({w}) / {cols})"
    place = lambda b: dict(b=b, mid=f"({nb}) == 5 && b == 4 ? 1 : 0", co=f"mid ? 1 : ({nb}) == 5 ? (b % 2) * 2 : b % {cols}", bx=f"{x} + (co - ({cols} - 1) / 2) * {cw}", bz=f"mid ? {z} : {z} + (floor(b / (({nb}) == 5 ? 2 : {cols})) - 0.5) * ({d}) / 2", rb="mid ? 0.058 : 0.034 + 0.009 * ((b * 2 + floor(b / 2)) % 3) / 2")
    gas, cold = both(when, f"({kind}) == 0"), both(when, f"({kind}) == 1")
    lone = f"(({nb}) == 5 && i == 1)"
    column = f"{x} + (i - ({cols} - 1) / 2) * {cw}"
    corner_ = dict(g="floor(i / 4)", q="i % 4")
    fin = f"(q < 2 ? {cw} / 2 : mid ? ({d}) / 2 : ({d}) / 4) - 0.026"
    out = [lathe([[0, 0], ["rb", 0], ["rb", 0.006], ["rb * 0.8", 0.014], ["0", 0.014]], ["bx", y, "bz"], "steel_brushed", NEAR, let=place("i"), count=nb, when=gas), cyl("rb * 0.74", 0.007, ["bx", v(y, 0.0145), "bz"], "iron_black", MID, let=place("i"), count=nb, when=gas, round=0.002),
           bar(0.0055, [[f"-{cw} / 2 + 0.012", 0, f"-({d}) / 2 + 0.012"], [f"{cw} / 2 - 0.012", 0, f"-({d}) / 2 + 0.012"], [f"{cw} / 2 - 0.012", 0, f"({d}) / 2 - 0.012"], [f"-{cw} / 2 + 0.012", 0, f"({d}) / 2 - 0.012"], [f"-{cw} / 2 + 0.012", 0, f"-({d}) / 2 + 0.012"]], [column, v(y, 0.036), z], "iron_black", MID, count=cols, when=gas),
           box(f"{cw} - 0.026", 0.011, 0.009, [column, v(y, 0.0305), z], "iron_black", MID, count=cols, when=both(gas, f"!{lone}")),
           box(f"q < 2 ? {fin} : 0.008", 0.011, f"q < 2 ? 0.008 : {fin}", [f"bx + (q == 0 ? -1 : q == 1 ? 1 : 0) * (({fin}) / 2 + 0.014)", v(y, 0.0308), f"bz + (q == 2 ? -1 : q == 3 ? 1 : 0) * (({fin}) / 2 + 0.014)"], "iron_black", MID, let={"q": "i % 4", **place("floor(i / 4)")}, count=f"({nb}) * 4", when=gas),
           box(0.012, 0.034, 0.012, [f"{x} + (g - ({cols} - 1) / 2) * {cw} + (q % 2 == 0 ? -1 : 1) * ({cw} / 2 - 0.0125)", y, f"{z} + (q < 2 ? -1 : 1) * (({d}) / 2 - 0.0125)"], "iron_black", NEAR, let=corner_, count=f"{cols} * 4", when=gas, hide="top bottom")]
    ring = lambda r: lathe([[r, 0], [r, 0.0012], [f"{r} - 0.003", 0.0012]], ["bx", y, "bz"], "screen_white", MID, let=place("i"), count=nb, when=cold)
    return out + [ring("rb * 1.75"), ring("rb * 0.5")]


def hob_top(x, y, z, w, d, nb, kind, when=None, plate="oven_black"):
    """The plate with its burners and, in front, its knobs or its touch marks. y: what it lies on."""
    row, front = f"{x} + (i - (({nb}) - 1) / 2) *", v(z, f"({d}) / 2")
    gas, cold = both(when, f"({kind}) == 0"), both(when, f"({kind}) == 1")
    return [slab(w, d, 0.0085, [x, y, z], plate, ALL, r=0.014, round=0.0015, when=when), box(f"({w}) - 0.03", 0.0012, 0.004, [x, v(y, 0.0084), v(front, -0.012)], "metal", NEAR, hide="bottom", when=when), hob(x, v(y, 0.0085), v(z, -0.035), f"({w}) - 0.03", f"({d}) - 0.1", nb, kind, when),
            cyl(0.018, 0.022, [f"{row} 0.062", v(y, 0.0085), v(front, -0.043)], "metal", MID, top=0.0155, count=nb, when=gas, round=0.002), box(0.003, 0.0008, 0.015, [f"{row} 0.062", v(y, 0.0303), v(front, -0.048)], "shadow_gap", NEAR, count=nb, when=gas, hide="bottom"),
            cyl(0.006, 0.0008, [f"{row} 0.055", v(y, 0.0084), v(front, -0.045)], "screen_white", NEAR, count=nb, hide="bottom", when=cold), box(0.007, 0.0008, 0.013, [f"{row} 0.055", v(y, 0.0084), v(front, -0.066)], "led_red", NEAR, count=nb, hide="bottom", when=cold)]


# ------------------------------------------------------------------ ovens
def oven_unit(x, y, z, w, h, d, panel="0.1", m="front", skin="0.004", dials=True):
    """A built-in oven: casing with its cavity, racks, lamp, a panel above and a door that drops. `glassy` and `metal` are names of the recipe. y: its foot; z: the middle of its depth. Gives (parts, moving, light)."""
    zf, cw, ch, hd = v(z, f"({d}) / 2 - 0.032"), f"(({w}) - 0.11)", f"(({h}) - {panel} - 0.095)", f"({h}) - {panel} - 0.004"
    rows, wires = 2, 11
    parts = [prism(f"({d}) - 0.034", rect(f"-({w}) / 2 + {skin}", 0.003, f"({w}) / 2 - {skin}", f"({h}) - 0.003"), [x, y, v(z, -0.017)], "lacquer_graphite", MID, holes=[rect(f"-{cw} / 2", 0.05, f"{cw} / 2", f"0.05 + {ch}", 0.012)]), box(f"{cw} + 0.002", f"{ch} + 0.002", 0.006, [x, v(y, 0.049), v(z, f"-({d}) / 2 + 0.05")], "inox_dark", MID, hide="left right top bottom"),
             cyl(0.075, 0.008, [x, v(y, 0.05, f"{ch} / 2", -0.004), v(z, f"-({d}) / 2 + 0.057")], "inox_dark", NEAR, turn=[90, 0, 0], round=0.002), cyl(0.018, 0.006, [f"{x} + {cw} / 2 - 0.06", v(y, 0.05, ch, -0.05), v(z, f"-({d}) / 2 + 0.056")], "lamp_strip", NEAR, turn=[90, 0, 0]),
             bar(0.003, [[f"-{cw} / 2 + 0.006", 0, f"-({d}) / 2 + 0.07"], [f"{cw} / 2 - 0.006", 0, f"-({d}) / 2 + 0.07"], [f"{cw} / 2 - 0.006", 0, f"({d}) / 2 - 0.06"], [f"-{cw} / 2 + 0.006", 0, f"({d}) / 2 - 0.06"], [f"-{cw} / 2 + 0.006", 0, f"-({d}) / 2 + 0.07"]], [x, v(y, 0.05, f"{ch} * (i + 1) / {rows + 1}"), z], "steel", NEAR, count=rows),
             box(0.003, 0.003, f"({d}) - 0.136", [f"{x} + (i % {wires} - {(wires - 1) / 2}) * ({cw} - 0.03) / {wires - 1}", v(y, 0.05, f"{ch} * (floor(i / {wires}) + 1) / {rows + 1}", -0.0014), v(z, 0.005)], "steel", NEAR, count=rows * wires, hide="front back"),
             # the panel, and the door in front
             box(f"({w}) - 0.002", f"{panel} - 0.003", 0.03, [x, v(y, f"({h}) - {panel} + 0.0015"), v(zf, 0.015)], m, ALL, round=0.002),
             frame(f"({w}) - 0.002", hd, "0.062", 0.03, [x, v(y, 0.001), v(zf, 0.0165)], "glassy", MID, round=0.002, moves="oven"), box(f"({w}) - 0.124", f"{hd} - 0.122", 0.006, [x, v(y, 0.062), v(zf, 0.024)], "glass_smoke", MID, hide="left right top bottom", moves="oven"), box(f"({w}) - 0.002", hd, 0.03, [x, v(y, 0.001), v(zf, 0.0165)], "glassy", FAR, hide="back"),
             grip(f"({w}) * 0.78", [x, v(y, hd, -0.032), v(zf, 0.031)], moves="oven")]
    if dials:
        parts += knobs(2, f"{x} + (i == 0 ? -1 : 1) * ({w}) * 0.36", v(y, f"({h}) - {panel} / 2"), v(zf, 0.03)) + display(x, v(y, f"({h}) - {panel} / 2"), v(zf, 0.03), f"min(0.16, ({w}) * 0.3)", f"{panel} * 0.42")
    move = dict(id="oven", name=two("Forno", "Oven"), kind="hinge", axis=[1, 0, 0], at=[0, v(y, 0.001), v(zf, 0.0315)], open=88, seconds=0.8)
    light = dict(at=[x, v(y, 0.05, ch, -0.05), z], lumens=250, kelvin=2700)
    return parts, move, light


def display(x, y, z, w, h, moves=None):
    """A small dark display with four figures. y: its middle; z: the panel's face."""
    return [box(w, h, 0.002, [x, v(y, f"-({h}) / 2"), v(z, 0.0008)], "oven_black", MID, hide="back", moves=moves), box(0.0045, f"({h}) * 0.46", 0.0006, [f"{x} + (i - 1.5) * 0.016 + (i < 2 ? -0.004 : 0.004)", v(y, f"-({h}) * 0.23"), v(z, 0.0026)], "led_blue", NEAR, count=4, hide="back left right top bottom", moves=moves)]


def micro_unit(x, y, z, w, h, d, side, id="micro", keys="1", when=None):
    """Body, white cavity, turning plate, a door hinged on the left and the panel (`side` wide) on the right. y: its foot; z: the middle of its depth. Gives (parts, moving, light)."""
    zf, mid = v(z, f"({d}) / 2"), f"{x} - ({side}) / 2"
    panel, dw = f"{x} + ({w}) / 2 - ({side}) / 2 - 0.001", f"(({w}) - ({side}) - 0.002)"
    kw, tray = dict(moves=id), f"min(0.165, ({w} - ({side})) / 2 - 0.045, ({d}) / 2 - 0.045)"
    parts = [frame(f"({w}) - 0.002", h, 0.008, f"({d}) - 0.036", [x, y, v(z, -0.016)], "front", MID, r=0.006, round=0.0015), box(f"({w}) - 0.003", h, f"({d}) - 0.035", [x, y, v(z, -0.018)], "front", FAR), prism(f"({d}) - 0.04", rect(f"-({w}) / 2 + 0.0095", 0.0085, f"({w}) / 2 - 0.0095", f"({h}) - 0.0085"), [x, y, v(z, -0.0155)], "plastic_white", MID, holes=[rect(f"-({w}) / 2 + 0.03", 0.028, f"({w}) / 2 - ({side}) - 0.03", f"({h}) - 0.018", 0.01)]), box(f"{dw} - 0.056", f"({h}) - 0.044", 0.006, [mid, v(y, 0.027), v(z, f"-({d}) / 2 + 0.03")], "plastic_white", MID, hide="left right top bottom"), box(f"({w}) - 0.004", f"({h}) - 0.004", 0.002, [x, v(y, 0.002), v(z, f"-({d}) / 2 + 0.001")], "front", MID),
             lathe([[0, 0], [f"{tray} - 0.02", 0], [tray, 0.01], [f"{tray} - 0.004", 0.011], [f"{tray} - 0.022", 0.004], [0, 0.004]], [mid, v(y, 0.033), v(z, -0.005)], "glass_frosted", NEAR, moves=f"{id}_plate"),
             frame(dw, f"({h}) - 0.002", 0.034, 0.03, [f"{mid} - 0.0005", v(y, 0.001), v(zf, -0.0155)], "glassy", MID, round=0.002, r=0.004, **kw), box(f"{dw} - 0.066", f"({h}) - 0.068", 0.004, [f"{mid} - 0.0005", v(y, 0.034), v(zf, -0.008)], "screen_mesh", MID, hide="left right top bottom", **kw), box(dw, f"({h}) - 0.002", 0.03, [mid, v(y, 0.001), v(zf, -0.0155)], "glassy", FAR, hide="back"),
             grip(f"({h}) * 0.72", [f"{x} + ({w}) / 2 - ({side}) - 0.018", v(y, f"({h}) / 2"), v(zf, -0.001)], upright_=True, out="0.034", r=0.006, **kw), box(f"({side}) - 0.003", f"({h}) - 0.002", 0.03, [panel, v(y, 0.001), v(zf, -0.0155)], "front", ALL, round=0.002), display(f"({panel})", v(y, f"({h}) - 0.038"), v(zf, -0.0005), f"({side}) - 0.03", 0.032),
             box(f"(({side}) - 0.036) / 3 - 0.004", 0.017, 0.0016, [f"{panel} + (i % 3 - 1) * (({side}) - 0.036) / 3", v(y, 0.073, "0.0235 * floor(i / 3)"), v(zf, -0.0002)], ["plastic_grey", "plastic_white"], NEAR, count=f"3 * max(3, floor((({h}) - 0.158) / 0.0235))", pick="i < 3 ? 0 : 1", when=keys, hide="back"), box(f"(({side}) - 0.042) / 2", 0.02, 0.0018, [f"{panel} + {sg} * (({side}) - 0.036) / 4", v(y, 0.033), v(zf, -0.0002)], ["pack_coral", "pack_leaf"], NEAR, count=2, when=keys, hide="back"),
             knobs(f"({keys}) ? 0 : 2", panel, v(y, 0.048, "0.075 * i"), v(zf, -0.001), r=0.022)]
    moving = [dict(id=id, name=two("Porta do micro-ondas", "Microwave door"), kind="hinge", axis=[0, 1, 0], at=[f"{x} - ({w}) / 2 + 0.002", 0, zf], open=-100, seconds=0.6), dict(id=f"{id}_plate", name=two("Prato giratório", "Turntable"), kind="hinge", axis=[0, 1, 0], at=[mid, 0, v(z, -0.005)], open=360, seconds=10, loop=True)]
    light = dict(at=[mid, v(y, f"({h}) - 0.04"), z], lumens=150, kelvin=3000)
    if when:
        parts, moving, light = on(when, parts), [{**q, "when": when} for q in moving], {**light, "when": when}
    return parts, moving, light


# ------------------------------------------------------------------ things to eat, and what they are eaten from
def foods(cells, per, x, y, z, w, room, deep, seed=0, when=None):
    """What stands on shelves: `per` places on each of `cells`, filled by the share `full` of the recipe, with packets, jars, tins and bottles. x (the middle), y (the shelf's face), z (where the things' backs may
    reach), w and `room` (the clear height) may use `c`, the shelf; `deep` is how far forward the row may come."""
    r = lambda q: f"rand(i * 9 + {seed + q})"
    let = dict(c=f"floor(i / ({per}))", e=f"i % ({per})", pw=f"({w}) / ({per})", t=f"floor({r(1)} * 9.9)", rr="min(0.043, pw * 0.44)", hh=f"min(({room}) - 0.025, 0.1 + 0.17 * {r(2)})", dd=f"min(({deep}) * 0.8, 0.07 + 0.08 * {r(3)})", px=f"({x}) - ({w}) / 2 + pw * (e + 0.5)", pz=f"({z}) + dd / 2 + (({deep}) - dd) * (0.35 + 0.5 * {r(4)})", col=f"floor({r(5)} * 7)")
    kw = dict(let=let, count=f"({cells}) * ({per})")
    here = lambda test: both(when, f"{r(6)} < full", test)
    low = "min(hh, 0.13)"
    return [box("pw * 0.8", "hh", "dd", ["px", y, "pz"], PACKS, NEAR, pick="col", when=here("t < 4"), round=0.002, hide="bottom", label=dict(material=["label_cream", "paper_white", "label_gold"], pick="col", at=[0.14, 0.45, 0.86, 0.8]), **kw),
            cyl("rr", low, ["px", y, "pz"], ["food_orange", "food_choco", "pack_cream", "food_red", "food_yellow", "food_green", "food_bean"], NEAR, pick="col", when=here("t >= 4 && t < 7"), hide="bottom", **kw), cyl("rr * 0.94", 0.016, ["px", f"{y} + {low}", "pz"], ["steel", "plastic_white", "pack_coral"], NEAR, pick="col", when=here("t >= 4 && t < 7"), hide="bottom", **kw),
            cyl("rr * 0.9", low, ["px", y, "pz"], "steel", NEAR, when=here("t >= 7 && t < 9"), hide="bottom", **kw), cyl("rr * 0.9 + 0.0008", f"{low} * 0.72", ["px", f"{y} + {low} * 0.14", "pz"], PACKS, NEAR, pick="col", when=here("t >= 7 && t < 9"), hide="bottom top", **kw),
            lathe([[0, 0], ["rr * 0.86", 0], ["rr * 0.86", f"min(({room}) - 0.02, 0.28) * 0.6"], ["rr * 0.34", f"min(({room}) - 0.02, 0.28) * 0.78"], ["rr * 0.34", f"min(({room}) - 0.02, 0.28)"], [0, f"min(({room}) - 0.02, 0.28)"]], ["px", y, "pz"], ["glass_green", "glass_amber", "plastic_white"], NEAR, pick="col", when=here("t >= 9"), **kw)]


def plates(n, x, y, z, m, r, high=4, let=None, when=None):
    """n piles of plates: `high` rims one over the other, drawn as one."""
    rims = [q for k in range(high) for q in ([r, 0.016 + k * 0.012], [r - 0.012, 0.0185 + k * 0.012])]
    return lathe([[0, 0], [r * 0.6, 0]] + rims + [[r * 0.6, high * 0.012 - 0.008], [0, high * 0.012 - 0.008]], [x, y, z], m, NEAR, let=let, count=n, when=when)


def cups(n, x, y, z, m, let=None, when=None, pick=None, lv=NEAR):
    """n mugs, hollow, each with its ear on the +x side."""
    kw = dict(let=let, count=n, when=when, pick=pick)
    return [lathe([[0, 0], [0.033, 0], [0.04, 0.012], [0.04, 0.085], [0.036, 0.085], [0.034, 0.012], [0, 0.01]], [x, y, z], m, lv, **kw), tube(0.004, [[0.038, 0.066, 0], [0.064, 0.063, 0], [0.064, 0.027, 0], [0.038, 0.02, 0]], [x, y, z], m, lv, bend=0.014, **kw)]


def pot(x, y, z, count, let=None, when=None):
    """A copper saucepan with its lid, a knob on it and two ears."""
    r, h = 0.11, 0.12
    kw = dict(count=count, let=let, when=when)
    return [lathe([[0, 0], [r, 0], [r, h], [0.014, h + 0.02], [0.02, h + 0.04], [0, h + 0.046]], [x, y, z], "copper", NEAR, **kw), box(2 * r + 0.07, 0.012, 0.05, [x, v(y, h * 0.72), z], "iron_black", NEAR, round=0.004, **kw)]


# ------------------------------------------------------------------ the dishwasher, on its own and in a run
def washer_unit(x, y, z, w, h, d, full="full", when=None, leaf=0.032, inset=0.003):
    """Tub, door that drops and two racks that slide, with plates below and cups above. `leaf`: how thick the door is; `inset`: how far the tub stands inside the door's outline.
    y: its foot; z: the middle of its depth. Gives (parts, moving)."""
    zf, tw, th = v(z, f"({d}) / 2 - 0.035"), f"(({w}) - 0.05)", f"(({h}) - 0.05)"
    tray, slots = f"(({d}) - 0.13)", f"max(4, floor(({w}) / 0.036) - 4)"
    parts = [prism(f"({d}) - 0.036", rect(f"-({w}) / 2 + {inset}", inset, f"({w}) / 2 - {inset}", f"({h}) - {inset}"), [x, y, v(z, -0.018)], "inox", MID, holes=[rect(f"-{tw} / 2", 0.025, f"{tw} / 2", f"0.025 + {th}", 0.02)]), box(f"{tw} + 0.002", f"{th} + 0.002", 0.006, [x, v(y, 0.024), v(z, f"-({d}) / 2 + 0.03")], "inox", MID, hide="left right top bottom"),
             cyl(0.05, 0.012, [x, v(y, 0.026), z], "inox_dark", NEAR, round=0.002), box(f"{tw} * 0.7", 0.012, 0.035, [x, v(y, 0.04), z], "steel", NEAR, round=0.003),
             box(f"({w}) - 0.004", f"({h}) - 0.115", leaf, [x, y, v(zf, 0.0345 - leaf / 2)], "front", ALL, round=0.003, grain="y", moves="washer"), box(f"({w}) - 0.004", 0.111, leaf, [x, v(y, f"({h}) - 0.112"), v(zf, 0.0345 - leaf / 2)], "oven_black", ALL, round=0.003, moves="washer"), box(f"{tw} - 0.02", f"{th} - 0.03", 0.044 - leaf, [x, v(y, 0.045), v(zf, (0.024 - leaf) / 2)], "inox", NEAR, round=0.003, moves="washer"), box(0.13, 0.09, 0.006, [f"{x} - {tw} * 0.18", v(y, th, -0.22), v(zf, -0.013)], "plastic_grey", NEAR, round=0.002, moves="washer"),
             grip(f"({w}) * 0.8", [x, v(y, f"({h}) - 0.15"), v(zf, 0.034)], moves="washer"), display(f"({x} + ({w}) * 0.28)", v(y, f"({h}) - 0.056"), v(zf, 0.0345), 0.09, 0.03, moves="washer"), box(0.007, 0.007, 0.0008, [f"{x} - ({w}) * 0.4 + 0.028 * i", v(y, f"({h}) - 0.06"), v(zf, 0.0348)], ["led_green", "screen_white", "screen_white", "screen_white"], NEAR, count=4, hide="back left right top bottom", moves="washer")]
    moving = [dict(id="washer", name=two("Porta da lava-louças", "Dishwasher door"), kind="hinge", axis=[1, 0, 0], at=[0, y, v(zf, 0.0345)], open=88, seconds=1.8)]
    for rack, pt, en, ry, far in (("rack_low", "Cesto de baixo", "Lower rack", 0.1, 0.8), ("rack_high", "Cesto de cima", "Upper rack", f"{th} * 0.58", 0.4)):  # a wire rim and foot, on wires
        kw = dict(moves=rack)
        parts += [bar(0.003, [[f"-{tw} / 2 + 0.018", 0, f"-{tray} / 2"], [f"{tw} / 2 - 0.018", 0, f"-{tray} / 2"], [f"{tw} / 2 - 0.018", 0, f"{tray} / 2"], [f"-{tw} / 2 + 0.018", 0, f"{tray} / 2"], [f"-{tw} / 2 + 0.018", 0, f"-{tray} / 2"]], [x, v(y, ry, "i * 0.09"), v(z, -0.01)], "steel", NEAR, count=2, **kw), box(f"{tw} - 0.04", 0.003, 0.003, [x, v(y, ry, -0.0015), v(z, -0.01, f"(i - 4) * {tray} / 8.4")], "steel", NEAR, count=9, hide="left right", **kw),
                  box(0.003, 0.088, 0.003, [f"{x} + {sx} * ({tw} / 2 - 0.018)", v(y, ry), v(z, -0.01, f"(floor(i / 2) - 2) * {tray} / 4.4")], "steel", NEAR, count=10, hide="top bottom", **kw)]
        moving.append(after(rack, (pt, en), [0, 0, f"{tray} * {far}"], "washer", 0.72))
    dish = f"{x} - ({slots} - 1) * 0.017 + 0.034 * i"
    parts += [cyl(r, 0.007, [dish, v(y, 0.1, r), v(z, back)], m_, NEAR, count=slots, when=f"rand(i + {seed}) < ({full})", turn=[0, 0, 82], moves="rack_low") for r, back, m_, seed in ((0.115, -0.11, "ceramic_white", 11), (0.085, 0.11, ["ceramic_blue", "ceramic_white"], 41))]
    parts.append(lathe([[0.036, 0], [0.036, 0.006], [0.026, 0.084], [0.024, 0.09], [0, 0.09]], [f"{x} + ({tw} - 0.15) * (i % 5 - 2) / 4", v(y, f"{th} * 0.58", 0.002), v(z, -0.01, f"(floor(i / 5) - 0.5) * {tray} * 0.5")], ["ceramic_white", "glass_smoke", "ceramic_sand"], NEAR, count=10, when=f"rand(i + 71) < ({full})", pick="floor(i / 5) + i % 2", moves="rack_high"))
    if when:
        parts, moving = on(when, parts), [{**q, "when": when} for q in moving]
    return parts, moving


# ------------------------------------------------------------------ stove
oven_parts, oven_door, oven_light = oven_unit("0", "foot + 0.15", 0, "w", "yt - 0.022 - foot - 0.15", "d - 0.03", panel="0.115", skin="0.014", dials=False)
stove_parts = [
    [box(0.013, "yt - foot - 0.02", "d - 0.065", [f"{sg} * (w / 2 - 0.0066)", "foot", -0.0165], "front", MID, count=2, round=0.001), box("w - 0.028", "yt - foot - 0.024", 0.004, [0, "foot + 0.002", "-d / 2 + 0.018"], "galvanised", MID, hide="left right"), box("w - 0.004", "yt - foot - 0.022", "d - 0.07", [0, "foot", -0.018], "front", FAR, hide="top bottom"), 
     box(0.09, "foot", 0.075, [f"{sx} * (w / 2 - 0.0475)", 0, f"i < 2 ? -d / 2 + 0.06 : d / 2 - 0.058"], "plastic_black", ALL, count=4, taper=0.8, round=0.006, hide="top")],
    # the drawer below, for trays
    [box("w - 0.004", 0.144, 0.03, [0, "foot + 0.002", "d / 2 - 0.0305"], "front", ALL, round=0.003, moves="tray"), drawer_box(0, "foot + 0.02", "d / 2 - 0.0465", "w - 0.05", 0.1, "d - 0.12", "tray", "galvanised"), box("w * 0.4", 0.012, 0.0014, [0, "foot + 0.118", "d / 2 - 0.0156"], "shadow_gap", NEAR, moves="tray")],
    oven_parts, knobs("nb + 1", "(i - nb / 2) * min(0.095, (w - 0.1) / nb)", "yt - 0.08", "d / 2 - 0.017", r=0.018),
    # the steel top with its raised rim, burners and lid
    slab("w", "d", 0.012, [0, "yt - 0.022", 0], "tray", ALL, r=0.012), slab("w", "d", 0.012, [0, "yt - 0.01", 0], "tray", MID, holes=[("0", 0.012, "w - 0.036", "d - 0.06", 0.02)], r=0.012, round=0.002),
    hob("0", "yt - 0.01", 0.012, "w - 0.05", "d - 0.075", "nb"),
    [slab("w - 0.012", "d - 0.04", 0.006, [0, "h - 0.006", 0.012], "glass_smoke", MID, r=0.03, moves="lid", when="lid"), box("w - 0.14", 0.012, 0.02, [0, "h - 0.0185", "-d / 2 + 0.022"], "metal", MID, moves="lid", when="lid", round=0.002), box(0.06, 0.0125, 0.03, [f"{sg} * w * 0.3", "h - 0.0192", "-d / 2 + 0.035"], "metal", NEAR, count=2, moves="lid", when="lid", round=0.002), box(0.026, "h - yt - 0.004", 0.02, [f"{sg} * (w / 2 - 0.05)", "yt + 0.001", "-d / 2 + 0.012"], "metal", MID, count=2, when="lid", round=0.002)]]
stove = recipe("stove", "Stove", M + "4 burners at 50 to 55 cm wide, 5 burners at 70 to 76 cm, 6 burners at 76 to 90 cm, by 58 to 65 cm deep and 85 to 95 cm high; oven of 50 to 100 litres; gap of 5 mm at the sides", ["w", "h", "d"], [W(0.7, 0.5, 1), D(0.6, 0.55, 0.7), H(0.9, 0.82, 0.96, "Altura com a tampa", "Height with the lid"),
    count("burners", "Bocas", "Burners", 5, 4, 6, when="w >= 0.6"), switch("lid", "Tampa de vidro", "Glass lid", True), BODY("lacquer_white"), stuff("tray", "Mesa", "Top", "steel_brushed", "metal paint"), stuff("glassy", "Porta do forno", "Oven door", "oven_black", "oven_glass paint metal"), METAL("steel_brushed", "Puxador e botões", "Handle and knobs")],
    plain_today(stove_parts, box("w - 0.03", "yt - foot - 0.02", "d - 0.08", [0, "foot", -0.02], "front"), box("w - 0.004", "yt - 0.30 - foot", 0.03, [0, "foot + 0.15", "d / 2 - 0.0305"], "glassy", round=0.002), box("w * 0.78", 0.018, 0.018, [0, "yt - 0.17", "d / 2 + 0.02"], "metal"), box("w", 0.022, "d", [0, "yt - 0.022", 0], "tray"), box(0.034, 0.034, 0.024, ["(i - nb / 2) * min(0.095, (w - 0.1) / nb)", "yt - 0.097", "d / 2 - 0.004"], "metal", count="nb + 1"),
                box("w - 0.012", 0.006, "d - 0.04", [0, "h - 0.006", 0.012], "glass_smoke")),
    dict(foot="0.1", yt="h - 0.05", nb="w < 0.6 ? 4 : burners"), over=0.04, clear=dict(front=0.9), today=dict(kind="stove", set=dict(w=0.7, d=0.6, h=0.9)),
    moving=[oven_door, dict(id="tray", name=two("Gaveta", "Drawer"), kind="slide", axis=[0, 0, 1], open="d * 0.6", seconds=0.6), dict(id="lid", name=two("Tampa", "Lid"), kind="hinge", axis=[1, 0, 0], at=[0, "h - 0.003", "-d / 2 + 0.018"], open=-91, seconds=0.7, when="lid")], lights=[oven_light],
    anchors=[anchor("cook", "stand", [0, 0, "d / 2 + 0.35"], 180), anchor("hob", "hand", [0, "h", 0.05], 180), anchor("plug", "power", [0, 0.3, "-d / 2"], 0)], facts=[fact("burners", "Bocas", "Burners", "nb"), fact("litres", "Forno (litros)", "Oven (litres)", "round((w - 0.11) * (yt - foot - 0.382) * (d - 0.14) * 1000)")])

# ------------------------------------------------------------------ cooktop
cooktop = recipe("cooktop", "Cooktop", M + "4 burners at 56 to 60 cm by 50 cm, 5 burners at 70 to 76 cm, 6 burners at 86 to 90 cm; glass top of 8 mm; 6 to 7 cm with the pan supports; on a counter at 90 cm", ["w", "fire == 0 ? 0.07 : 0.03", "d"], [W(0.6, 0.45, 0.95), D(0.5, 0.42, 0.56),
    choice("fire", "Tipo", "Type", "gas", ("gas", "Gás, com trempes", "Gas, with grates"), ("induction", "Indução", "Induction")), count("burners", "Bocas", "Burners", 4, 4, 6, when="w >= 0.56"), stuff("plate", "Mesa", "Plate", "oven_black", "oven_glass metal"), METAL("steel_brushed", "Botões e aro", "Knobs and rim")],
    [slab("w - 0.05", "d - 0.05", 0.0195, [0, 0, 0], "lacquer_graphite", MID, r=0.01), hob_top("0", 0.0195, 0, "w", "d", "nb", "fire", plate="plate")],
    dict(nb="w < 0.56 ? 4 : burners"), fixed="y", mount=0.9, clear=dict(front=0.9), anchors=[anchor("cook", "hand", [0, 0.07, "d / 2 - 0.05"], 180), anchor("gas", "power", [0, 0, "-d / 2"], 0)], facts=[fact("burners", "Bocas", "Burners", "nb")])

# ------------------------------------------------------------------ oven
oven_parts, oven_door, oven_light = oven_unit("0", "lift", "cab ? -0.012 : 0", "ow", "h", "cab ? d - 0.024 : d", skin="0.004")
oven = recipe("oven", "Oven", M + "built-in oven of 60 cm (59.5 x 59.5 x 55) or compact one 45 cm high, 60 to 80 litres, niche of 56 x 58 cm with a gap of 5 mm; unit under the counter 90 cm high", ["w", "cab ? lift + h + 0.036 : h", "d"], [W(0.6, 0.55, 0.92), D(0.58, 0.52, 0.65), H(0.595, 0.45, 0.72, "Altura do forno", "Oven height", at=[0, "lift", 0]),
    switch("cab", "Móvel com gaveta e tampo", "Cabinet with a drawer and a top", True), BODY("steel_brushed", "Painel do forno", "Oven panel"), stuff("glassy", "Porta", "Door", "oven_black", "oven_glass paint metal"), METAL("steel_brushed", "Puxadores", "Handles"), stuff("body", "Móvel", "Cabinet", "oak_natural", WOODS, "cab"), TOP("granite_grey", when="cab")],
    [oven_parts, on("cab", [box(0.018, "lift + h + 0.006", "d - 0.03", [f"{sg} * (w / 2 - 0.009)", 0, -0.015], "body", ALL, count=2, round=0.001, grain="y"), box("w - 0.037", 0.018, "d - 0.058", [0, "lift - 0.022", -0.016], "body", MID, hide="left right", grain="x"), box("w - 0.037", "0.09", 0.016, [0, 0, "d / 2 - 0.075"], "lacquer_graphite", MID, hide="left right top bottom"), box("w - 0.037", "lift + h - 0.1", 0.006, [0, 0.095, "-d / 2 + 0.006"], "body", MID, hide="left right"),
                                     worktop("w", "d", "lift + h + 0.006")])] + on("cab", [box("w - 0.039", "lift - 0.118", 0.018, [0, 0.0935, "d / 2 - 0.036"], "body", ALL, round=0.0015, grain="x", moves="drawer"), drawer_box(0, 0.11, "d / 2 - 0.0455", "w - 0.07", "(lift - 0.115) * 0.6", "d - 0.11", "drawer"), grip("w * 0.36", [0, "lift - 0.065", "d / 2 - 0.0275"], out="0.03", r=0.0055, moves="drawer")]),
    dict(ow="cab ? w - 0.042 : w", lift="cab ? max(0.24, 0.864 - h) : 0"), over="cab ? 0.05 : 0.06", clear=dict(front=0.9), moving=[oven_door, dict(id="drawer", name=two("Gaveta", "Drawer"), kind="slide", axis=[0, 0, 1], open="d * 0.7", seconds=0.6, when="cab")], lights=[oven_light],
    anchors=[anchor("cook", "stand", [0, 0, "d / 2 + 0.4"], 180), anchor("top", "surface", [0, "lift + h + 0.036", 0], 0, when="cab"), anchor("plug", "power", [0, "lift + 0.1", "-d / 2"], 0)], facts=[fact("litres", "Litros", "Litres", "round((ow - 0.11) * (h - 0.195) * (d - 0.14) * 1000)")])

# ------------------------------------------------------------------ microwave
micro_parts, micro_move, micro_light = micro_unit("0", 0.012, 0, "w", "h - 0.012", "d", "side", id="door", keys="panel_ == 0")
microwave = recipe("microwave", "Microwave", M + "20 to 32 litres: 45 to 54 cm wide, 26 to 32 cm high and 33 to 42 cm deep, turntable of 25 to 32 cm; on the counter (90 cm) or in a niche", ["w", "h", "d"], [W(0.5, 0.44, 0.62), D(0.38, 0.32, 0.48), H(0.29, 0.25, 0.38),
    choice("panel_", "Comando", "Controls", "keys", ("keys", "Teclas", "Keypad"), ("dials", "Botões", "Dials")), switch("dish", "Prato com comida", "Dish inside", True), BODY(), stuff("glassy", "Porta", "Door", "oven_black", "oven_glass paint metal"), METAL("steel_brushed", "Puxador", "Handle")],
    [micro_parts, cyl(0.012, 0.0125, [f"{sx} * (w / 2 - 0.05)", 0, f"{sz} * (d / 2 - 0.06)"], "rubber", MID, count=4),
     on("dish", [lathe([[0, 0], [0.045, 0], [0.085, 0.045], [0.081, 0.045], [0.045, 0.006], [0, 0.006]], ["-side / 2", 0.0495, -0.005], "ceramic_sand", NEAR, moves="door_plate"), lathe([[0, 0.03], [0.069, 0.03], [0.05, 0.042], [0, 0.048]], ["-side / 2", 0.0495, -0.005], "food_orange", NEAR, moves="door_plate")])],
    dict(side="clamp(w * 0.2, 0.09, 0.12)"), over=0.04, mount=0.9, clear=dict(front=0.5), lights=[micro_light], moving=micro_move,
    anchors=[anchor("open", "hand", ["w / 2 - side", "h / 2", "d / 2 + 0.05"], 180), anchor("plug", "power", [0, 0.1, "-d / 2"], 0)], facts=[fact("litres", "Litros", "Litres", "round((w - side - 0.06) * (h - 0.07) * (d - 0.07) * 1000)")])

# ------------------------------------------------------------------ hood
rim = "(form == 2 ? 0.06 : form == 1 ? 0.07 : 0.05)"
lamps = "(i - (spots - 1) / 2) * (w - 0.16) / max(1, spots - 1)"
hood = recipe("hood", "Range hood", M + "width equal to or greater than that of the cooker (60, 75, 90 or 120 cm), 65 to 75 cm above the burners, duct of 15 to 25 cm up to the ceiling; island one, 5 to 10 cm larger; slim one 6 to 8 cm high", ["w", "form == 2 ? 0.12 : h", "d"], [W(0.9, 0.6, 1.8), D(0.5, 0.4, 0.9), H(0.95, 0.5, 1.6, "Altura até o forro", "Height to the ceiling", when="form != 2"),
    choice("form", "Modelo", "Model", "pyramid", ("pyramid", "Chaminé inclinada", "Sloped chimney"), ("tee", "Chaminé reta", "Straight chimney"), ("slim", "Slim, sob o armário", "Slim, under a cabinet")), switch("island", "De ilha", "Island", False, "form != 2"), switch("lit", "Luz", "Lights", True), BODY("steel_satin"), stuff("duct", "Duto", "Duct", "steel_satin", "metal paint", "form != 2")],
    [box("w", rim, 0.012, [0, 0, f"{sg} * (d / 2 - 0.006)"], "front", ALL, count=2, round=0.0015), box(0.012, rim, "d - 0.024", [f"{sg} * (w / 2 - 0.006)", 0, 0], "front", ALL, count=2, round=0.0015, hide="front back"),
     # filters in their frame, a hand above the rim's foot, and the lamps before them
     box("w - 0.024", 0.006, "d - 0.024", [0, 0.022, 0], "steel_brushed", ALL, hide="left right front back"), box("(w - 0.09) / cells - 0.012", 0.006, "d - 0.19", ["(i - (cells - 1) / 2) * (w - 0.09) / cells", 0.0165, -0.045], "inox_dark", MID, count="cells"), box("(w - 0.09) / cells - 0.03", 0.004, 0.008, ["(i % cells - (cells - 1) / 2) * (w - 0.09) / cells", 0.0135, "-d / 2 + 0.07 + (d - 0.24) * floor(i / cells) / 9"], "steel_brushed", NEAR, count="cells * 10", hide="left right"),
     cyl(0.032, 0.006, [lamps, 0.0165, "d / 2 - 0.07"], "steel_brushed", NEAR, count="spots", when="lit", round=0.001), cyl(0.024, 0.0015, [lamps, 0.0155, "d / 2 - 0.07"], "lamp_strip", NEAR, count="spots", when="lit"),
     cyl(0.0075, 0.004, ["(i - 2) * 0.03", f"{rim} / 2 - 0.002", "d / 2 + 0.0015"], ["steel", "steel", "steel", "steel", "led_blue"], NEAR, count=5, turn=[90, 0, 0]),
     # the sloped faces, folded sheet 2 mm thick
     on("form == 0", [sheet(0.002, [["-w / 2 + 0.002", 0.05, "d / 2 - 0.002"], ["w / 2 - 0.002", 0.05, "d / 2 - 0.002"], ["dw_ / 2", "sl", "zd + dd_ / 2"], ["-dw_ / 2", "sl", "zd + dd_ / 2"]], [0, 0, 0], "front", ALL), sheet(0.002, [["w / 2 - 0.002", 0.05, "-d / 2 + 0.002"], ["-w / 2 + 0.002", 0.05, "-d / 2 + 0.002"], ["-dw_ / 2", "sl", "zd - dd_ / 2"], ["dw_ / 2", "sl", "zd - dd_ / 2"]], [0, 0, 0], "front", ALL),
                      sheet(0.002, [["w / 2 - 0.002", 0.05, "d / 2 - 0.002"], ["w / 2 - 0.002", 0.05, "-d / 2 + 0.002"], ["dw_ / 2", "sl", "zd - dd_ / 2"], ["dw_ / 2", "sl", "zd + dd_ / 2"]], [0, 0, 0], "front", ALL), sheet(0.002, [["-w / 2 + 0.002", 0.05, "-d / 2 + 0.002"], ["-w / 2 + 0.002", 0.05, "d / 2 - 0.002"], ["-dw_ / 2", "sl", "zd + dd_ / 2"], ["-dw_ / 2", "sl", "zd - dd_ / 2"]], [0, 0, 0], "front", ALL)]),
     box("w - 0.001", 0.003, "d - 0.001", [0, rim, 0], "front", ALL, when="form > 0", round=0.001), box("dw_", "h - sl - sleeve", "dd_", [0, "sl", "zd"], "duct", ALL, when="form != 2", round=0.002), box("dw_ + 0.012", "sleeve", "dd_ + 0.006", [0, "h - sleeve", "zd + (island ? 0 : 0.003)"], "duct", MID, when="form != 2", round=0.002),
     box("w * 0.6", 0.057, "d * 0.6", [0, 0.063, "-d * 0.12"], "front", ALL, when="form == 2", round=0.003), box("w - 0.02", 0.03, 0.014, [0, 0.012, "d / 2 + 0.008"], "front", MID, when="form == 2", round=0.003)],
    dict(sl="form == 0 ? min(0.32, h * 0.45) : 0.073", sleeve="min(0.4, (h - sl) * 0.5)", dw_="clamp(w * 0.28, 0.22, 0.34)", dd_="min(0.28, d * 0.6)", zd="island ? 0 : -d / 2 + dd_ / 2 + 0.002", cells="max(1, round((w - 0.09) / 0.3))", spots="max(2, round(w / 0.45))"), mount=1.6, against="inside", over=0.025,
    lights=[dict(at=[lamps, 0.012, "d / 2 - 0.07"], count="spots", lumens=260, kelvin=3000, cone=80, when="lit")], anchors=[anchor("switch", "hand", [0, 0.03, "d / 2 + 0.05"], 180), anchor("plug", "power", [0, "form == 2 ? 0.1 : h - 0.1", "-d / 2"], 0)], facts=[fact("filters", "Filtros", "Filters", "cells"), fact("lamps", "Lâmpadas", "Lamps", "spots", when="lit")])

# ------------------------------------------------------------------ cold
HANDLE = choice("pull", "Puxador", "Handle", "bar", ("bar", "Barra", "Bar"), ("cut", "Cava", "Finger pull"))
back_ = "(-d / 2 + 0.034)"  # the inner face of a fridge's back
front_ = "(d / 2 - 0.068)"  # the front of its body, where the doors begin
room_ = "(d - 0.102)"


def cold_box(w, foot, h, holes, when):
    """The body of a fridge: a painted skin, a white liner with its rooms (x0, y0, x1, y1), a back, a grille at the foot."""
    return on(when, [prism("d - 0.068", rect(f"-({w}) / 2", foot, f"({w}) / 2", h, 0.004), [0, 0, -0.034], "front", MID, holes=[rect(f"-({w}) / 2 + 0.005", f"{foot} + 0.005", f"({w}) / 2 - 0.005", f"({h}) - 0.005")]), prism("d - 0.07", rect(f"-({w}) / 2 + 0.005", f"{foot} + 0.005", f"({w}) / 2 - 0.005", f"({h}) - 0.005"), [0, 0, -0.034], "plastic_white", MID, holes=[rect(*q, 0.012) for q in holes]),
                            box(f"({w}) - 0.012", f"({h}) - {foot} - 0.012", 0.02, [0, f"{foot} + 0.006", "-d / 2 + 0.024"], "plastic_white", MID, hide="left right top bottom"), box(f"({w}) - 0.002", f"({h}) - {foot}", "d - 0.068", [0, foot, -0.034], "front", FAR, hide="bottom"), box(f"({w}) - 0.03", foot, 0.02, [0, 0, "d / 2 - 0.09"], "plastic_black", ALL, hide="top bottom"), cyl(0.02, foot, [f"{sx} * (({w}) / 2 - 0.05)", 0, f"i < 2 ? -d / 2 + 0.07 : d / 2 - 0.13"], "plastic_black", NEAR, count=4)])


def cold_room(x, y, w, h, rows, seed, crisp=True, when=None, per=None):
    """What a room holds: glass shelves with their food and, at its foot, two clear drawers of vegetables. y: its floor."""
    low = 0.19 if crisp else 0.0
    pitch, sd = f"((({h}) - {low}) / ({rows}))", f"({room_} - 0.115)"
    first = 0 if crisp else 1
    out = [box(f"({w}) - 0.004", 0.006, sd, [x, v(y, low, f"{pitch} * (i + {first})"), f"{back_} + {sd} / 2"], "glass_frosted", MID, count=f"({rows}) - {first}", hide="left right back"), box(f"({w}) - 0.004", 0.016, 0.008, [x, v(y, low, f"{pitch} * (i + {first})", -0.005), f"{back_} + {sd} + 0.004"], "steel", MID, count=f"({rows}) - {first}", hide="left right"),
           foods(rows, per or f"max(2, floor(({w}) / 0.095))", x, f"({y}) + {low + 0.0062} + {pitch} * c", f"({back_} + 0.03)", f"({w}) - 0.04", f"{pitch} - 0.01", f"({sd} - 0.05)", seed=seed)]
    if crisp:
        out += [box(f"({w}) / 2 - 0.012", 0.165, 0.006, [f"{x} + {sg} * ({w}) / 4", v(y, 0.012), f"{back_} + {sd} - 0.004"], "glass_frosted", MID, count=2, round=0.002), box(f"({w}) / 2 - 0.04", 0.012, 0.012, [f"{x} + {sg} * ({w}) / 4", v(y, 0.15), f"{back_} + {sd} + 0.004"], "plastic_white", NEAR, count=2, round=0.002),
                ball("0.03 + 0.012 * rand(i + 5)", [f"{x} + (i % 6 - 2.5) * ({w} - 0.08) / 6", v(y, 0.05, "0.05 * floor(i / 6)"), f"{back_} + {sd} - 0.06 - 0.05 * rand(i + 9)"], ["food_red", "food_green", "food_orange", "food_lettuce", "food_yellow", "food_aubergine"], NEAR, count=12, pick=f"floor(rand(floor(i / 2) + {seed}) * 6)", when="rand(i + 3) < full + 0.1"), box(f"({w}) - 0.01", 0.004, sd, [x, v(y, 0.001), f"{back_} + {sd} / 2"], "plastic_white", NEAR, hide="left right back bottom")]
    return on(when, out) if when else flat_list(out)


def cold_door(id, name, x, y, w, h, left, bins, hy, long, seed, when=None):
    """A thick door with its seal, its racks of bottles and its handle. left: the hinge is on the left; hy: the handle's middle. Gives (parts, moving)."""
    z, away = v(front_, 0.006), f"(({left}) ? 1 : -1)"
    inner, per, lift = f"(({w}) - 0.14)", f"max(2, floor((({w}) - 0.16) / 0.088))", f"((({h}) - 0.14) / ({bins}))"
    hx = f"{x} + {away} * (({w}) / 2 - 0.045)"
    let = dict(b=f"floor(i / ({per}))", e=f"i % ({per})", tt=f"rand(i * 5 + {seed})", hh=f"min({lift} - 0.03, 0.16 + 0.13 * rand(i * 5 + {seed + 1}))")
    spot = [f"{x} + (e - ({per} - 1) / 2) * {inner} / ({per})", f"({y}) + 0.0772 + {lift} * b", v(z, -0.062)]
    kw = dict(let=let, count=f"({bins}) * ({per})", moves=id)
    parts = [box(f"({w}) - 0.004", f"({h}) - 0.004", 0.058, [x, v(y, 0.002), v(z, 0.029)], "front", ALL, round=0.009, grain="y", moves=id), box(f"({w}) - 0.056", f"({h}) - 0.056", 0.0065, [x, v(y, 0.028), v(z, -0.0028)], "plastic_grey", NEAR, hide="front", moves=id), box(f"({w}) - 0.1", f"({h}) - 0.1", 0.014, [x, v(y, 0.05), v(z, -0.012)], "plastic_white", MID, round=0.004, moves=id),
             box(f"{inner} - 0.0055", 0.006, 0.081, [x, f"({y}) + 0.071 + {lift} * i", v(z, -0.0585)], "plastic_white", NEAR, count=bins, moves=id), box(f"{inner} + 0.005", 0.07, 0.005, [x, f"({y}) + 0.07 + {lift} * i", v(z, -0.1025)], "glass_frosted", NEAR, count=bins, moves=id, round=0.001), box(0.005, 0.07, 0.081, [f"{x} + {sx} * {inner} / 2", f"({y}) + 0.07 + {lift} * floor(i / 2)", v(z, -0.0585)], "plastic_white", NEAR, count=f"({bins}) * 2", moves=id),
             lathe([[0, 0], [0.032, 0], [0.032, "hh * 0.62"], [0.013, "hh * 0.82"], [0.013, "hh"], [0, "hh"]], spot, ["glass_green", "pack_cream", "food_red", "glass_amber", "food_orange", "pack_teal"], NEAR, pick=f"floor(rand(i * 5 + {seed + 2}) * 6)", when="tt < full * 0.62", **kw), box(0.062, "min(hh, 0.2)", 0.062, spot, ["pack_sky", "pack_cream", "pack_leaf"], NEAR, pick="i", when="tt >= full * 0.62 && tt < full", hide="bottom", label=dict(material="paper_white", at=[0.12, 0.5, 0.88, 0.86]), **kw),
             grip(long, [hx, hy, v(z, 0.0575)], upright_=True, r=0.0085, moves=id, when="pull == 0"), box(0.02, long, 0.0012, [f"{x} + {away} * (({w}) / 2 - 0.022)", f"({hy}) - ({long}) / 2", v(z, 0.0584)], "shadow_gap", MID, moves=id, when="pull == 1", hide="back")]
    move = dict(id=id, name=two(*name), kind="hinge", axis=[0, 1, 0], at=[f"{x} - {away} * (({w}) / 2 - 0.003)", 0, v(z, 0.056)], open=f"-105 * {away}", seconds=0.8)
    return (on(when, parts), {**move, "when": when}) if when else (flat_list(parts), move)


cool = lambda x, y, when=None: dict(at=[x, y, 0.02], lumens=220, kelvin=6000, **({"when": when} if when else {}))
glow = lambda x, y, when=None: box(0.12, 0.012, 0.04, [x, y, f"{back_} + 0.12"], "lamp_strip", NEAR, round=0.002, when=when)

yl, hl, yu, hu = "0.06", "(cut_ - 0.065)", "(cut_ + 0.005)", "(h - cut_ - 0.006)"  # the lower and the upper door
low_cold = "(frz == 0 || frz == 2)"
lower, lower_move = cold_door("door_low", ("Porta de baixo", "Lower door"), "0", yl, "w", hl, "side", "max(1, round(cut_ / 0.36))", "frz == 1 ? cut_ - 0.09 - grab / 2 : cut_ > 1.3 ? 1.05 : cut_ - 0.1 - grab / 2", "grab", 100)
upper, upper_move = cold_door("door_high", ("Porta de cima", "Upper door"), "0", yu, "w", hu, "side", "max(1, round((h - cut_) / 0.36))", "cut_ + 0.09 + short / 2", "short", 200, "frz < 2")
fridge = recipe("fridge", "Fridge", M + "refrigerator 55 to 75 cm wide, 60 to 75 cm deep and 1.45 to 1.95 m high, 240 to 460 litres; freezer on top of 40 to 50 cm; gap of 5 cm at the sides and 10 cm above", ["w", "h", "d"], [W(0.7, 0.5, 0.85), D(0.7, 0.55, 0.8), H(1.8, 1.2, 2.05),
    choice("frz", "Freezer", "Freezer", "above", ("above", "Em cima", "Above"), ("below", "Embaixo", "Below"), ("none", "Sem freezer", "None")), choice("hinge", "Dobradiça", "Hinge", "right", ("right", "À direita", "Right"), ("left", "À esquerda", "Left")), HANDLE, switch("panel_", "Visor na porta", "Display on the door", True), FULL(), BODY("lacquer_white"), METAL("steel_brushed", "Puxadores", "Handles", when="pull == 0")],
    plain_today([unbaked([cold_box("w", "0.05", "h", [("-w / 2 + 0.045", "0.085", "w / 2 - 0.045", "cut_ - 0.03"), ("-w / 2 + 0.045", "cut_ + 0.035", "w / 2 - 0.045", "h - 0.045")], "frz < 2"), cold_box("w", "0.05", "h", [("-w / 2 + 0.045", "0.085", "w / 2 - 0.045", "h - 0.045")], "frz == 2"),
                 cold_room("0", "0.085", "iw", "frz == 2 ? h - 0.13 : cut_ - 0.115", "max(2, round((cut_ - 0.3) / 0.27))", 10, when=low_cold), cold_room("0", "cut_ + 0.035", "iw", "h - cut_ - 0.08", "max(2, round((h - cut_ - 0.2) / 0.27))", 20, when="frz == 1"), cold_room("0", "frz == 0 ? cut_ + 0.035 : 0.085", "iw", "frz == 0 ? h - cut_ - 0.08 : cut_ - 0.115", "2", 30, crisp=False, when="frz < 2")]),
                 lower, upper, glow("0", "frz == 0 ? cut_ - 0.043 : h - 0.058"), *[on(f"panel_ && {test}", [box(0.09, 0.15, 0.002, ["(side ? 1 : -1) * w * 0.18", "yd", "d / 2 - 0.0035"], "oven_black", MID, hide="back", moves=which), box(0.0045, 0.014, 0.0006, ["(side ? 1 : -1) * w * 0.18 + (i - 1.5) * 0.013", "yd + 0.1", "d / 2 - 0.0013"], "led_blue", NEAR, count=4, hide="back left right top bottom", moves=which)]) for which, test in (("door_high", "frz < 2"), ("door_low", "frz == 2"))]],
                box("w", "h - 0.05", "d - 0.07", [0, 0.05, -0.035], "front"), box("w - 0.03", 0.05, "d - 0.12", [0, 0, -0.03], "plastic_black"), box(0.017, "i == 0 ? grab : short", 0.02, ["(side ? 1 : -1) * (w / 2 - 0.045)", "i == 0 ? cut_ - 0.1 - grab : cut_ + 0.09", "d / 2 + 0.032"], "metal", count=2)),
    dict(side="hinge", iw="w - 0.09", cut_="frz == 0 ? h - clamp(h * 0.29, 0.4, 0.55) : frz == 1 ? clamp(h * 0.36, 0.5, 0.7) : h + 0.004", grab="0.42", short="min(grab, (h - cut_) * 0.55)", yd="frz == 0 ? cut_ + 0.12 : min(h - 0.4, 1.35)"), over=0.05, clear=dict(front=0.8), today=dict(kind="fridge", set=dict(w=0.7, d=0.7, h=1.8)), moving=[lower_move, upper_move],
    lights=[cool("0", "frz == 0 ? cut_ - 0.1 : h - 0.12")], anchors=[anchor("open", "stand", [0, 0, "d / 2 + 0.55"], 180), anchor("plug", "power", [0, 0.3, "-d / 2"], 0)], facts=[fact("litres", "Litros", "Litres", "round((w - 0.09) * (h - 0.16) * (d - 0.14) * 1000)")])

# ------------------------------------------------------------------ two doors
# french: two doors over one or two freezer drawers; side: a tall freezer on the left, a tall fridge on the right
fr, si = "form == 0", "form == 1"
half = "(w / 2)"
french_l, french_l_move = cold_door("door_left", ("Porta esquerda", "Left door"), "-w / 4", "low + 0.005", half, "h - low - 0.006", "1", "3", "low + 0.1 + long_ / 2", "long_", 100, fr)
french_r, french_r_move = cold_door("door_right", ("Porta direita", "Right door"), "w / 4", "low + 0.005", half, "h - low - 0.006", "0", "3", "low + 0.1 + long_ / 2", "long_", 200, fr)
side_l, side_l_move = cold_door("door_freezer", ("Porta do freezer", "Freezer door"), "-w / 2 + lw_ / 2", "0.06", "lw_", "h - 0.066", "1", "4", "1.05", "0.7", 300, si)
side_r, side_r_move = cold_door("door_fridge", ("Porta da geladeira", "Fridge door"), "lw_ / 2", "0.06", "w - lw_", "h - 0.066", "0", "4", "1.05", "0.7", 400, si)
dx = "(form == 0 ? -w / 4 : -w / 2 + lw_ / 2)"  # the dispenser, on the left door


def dispenser(which):
    """Water and ice in the left door: a dark bay with its lip, two spouts and a display."""
    kw = dict(moves=which)
    f = "d / 2 - 0.0032"  # the door's face
    return [frame("dl", 0.36, "0.012", 0.008, [dx, "dy", v(f, 0.0035)], "metal", MID, round=0.0015, r=0.006, **kw), box("dl - 0.023", 0.337, 0.0015, [dx, "dy + 0.0115", v(f, 0.0006)], "oven_black", MID, hide="back", **kw), box("dl - 0.05", 0.012, 0.03, [dx, "dy + 0.012", v(f, 0.016)], "plastic_grey", NEAR, round=0.003, **kw), box(0.03, 0.03, 0.022, [f"{dx} + {sg} * dl * 0.2", "dy + 0.2", v(f, 0.012)], "plastic_grey", NEAR, count=2, round=0.004, **kw),
            box(0.006, 0.02, 0.0008, [f"{dx} + (i - 1.5) * 0.016", "dy + 0.29", v(f, 0.0017)], "led_blue", NEAR, count=4, hide="back left right top bottom", **kw), cyl(0.006, 0.001, [f"{dx} + (i - 1) * 0.036", "dy + 0.2555", v(f, 0.0018)], "screen_white", NEAR, count=3, turn=[90, 0, 0], **kw)]


rowh = "(low - 0.064) / drs"
freezer_drawer = [box("w - 0.004", f"{rowh} - 0.005", 0.058, [0, f"0.062 + {rowh} * i", v(front_, 0.035)], "front", ALL, count="drs", round=0.009, moves="ice"), box("w - 0.05", f"{rowh} - 0.05", 0.0065, [0, f"0.085 + {rowh} * i", v(front_, 0.0032)], "gasket", NEAR, count="drs", hide="front", moves="ice"), grip("w * 0.7", [0, f"0.062 + {rowh} * (i + 1) - 0.075", v(front_, 0.0635)], moves="ice", count="drs", r=0.0085, when="pull == 0"), box("w * 0.7", 0.018, 0.0012, [0, f"0.062 + {rowh} * (i + 1) - 0.035", v(front_, 0.0644)], "shadow_gap", MID, count="drs", moves="ice", when="pull == 1", hide="back"),
                  drawer_box(0, f"0.1 + {rowh} * u", front_, "w - 0.13", f"{rowh} - 0.13", f"{room_} - 0.03", "ice", "plastic_white", count="drs", let=lambda k: dict(u=k)),
                  box(f"(w - 0.16) / 6 - 0.012", f"min({rowh} - 0.16, 0.09 + 0.07 * rand(i + 3))", 0.17, ["-w / 2 + 0.08 + (w - 0.16) * (i % 6 + 0.5) / 6", f"0.1085 + {rowh} * floor(i / 12)", f"{front_} - 0.13 - 0.2 * (floor(i / 6) % 2)"], PACKS, NEAR, count="drs * 12", pick="floor(rand(i + 8) * 7)", when="rand(i + 60) < full", round=0.004, moves="ice", label=dict(material="paper_white", at=[0.12, 0.3, 0.88, 0.75]))]
fridge_double = recipe("fridge_double", "Double-door fridge", M + "83 to 92 cm wide, 70 to 78 cm deep and 1.75 to 1.90 m high, 500 to 640 litres; freezer drawer of 60 to 70 cm; water and ice outlet at 1.00 to 1.30 m above the floor; gap of 5 cm at the sides", ["w", "h", "d"], [W(0.91, 0.78, 1.25), D(0.75, 0.66, 0.85), H(1.82, 1.6, 2.1),
    choice("form", "Portas", "Doors", "french", ("french", "Duas em cima, gaveta embaixo", "Two above a drawer"), ("side", "Lado a lado", "Side by side")), count("rows_", "Gavetas do freezer", "Freezer drawers", 1, 1, 2, when="form == 0"), switch("water", "Água e gelo na porta", "Water and ice", True), HANDLE, FULL(), BODY(), only("pull == 0 || water", METAL("steel_brushed", "Puxadores", "Handles"))],
    [cold_box("w", "0.05", "h", [("-w / 2 + 0.045", "0.085", "w / 2 - 0.045", "low - 0.03"), ("-w / 2 + 0.045", "low + 0.035", "w / 2 - 0.045", "h - 0.045")], fr), cold_box("w", "0.05", "h", [("-w / 2 + 0.045", "0.085", "-w / 2 + lw_ - 0.025", "h - 0.045"), ("-w / 2 + lw_ + 0.025", "0.085", "w / 2 - 0.045", "h - 0.045")], si),
     cold_room("0", "low + 0.035", "w - 0.09", "h - low - 0.08", "max(2, round((h - low - 0.27) / 0.28))", 10, when=fr, per="max(4, floor(w / 0.15))"), cold_room("-w / 2 + lw_ / 2 + 0.01", "0.085", "lw_ - 0.07", "h - 0.13", "max(4, round((h - 0.13) / 0.29))", 20, crisp=False, when=si), cold_room("lw_ / 2 - 0.01", "0.085", "w - lw_ - 0.07", "h - 0.13", "max(4, round((h - 0.32) / 0.29))", 30, when=si),
     glow("form == 0 ? 0 : lw_ / 2", "h - 0.058"), on(fr, freezer_drawer), french_l, french_r, side_l, side_r, on("water && form == 0", dispenser("door_left")), on("water && form == 1", dispenser("door_freezer"))],
    dict(drs="rows_", low="drs == 2 ? 0.8 : 0.66", lw_="w * 0.43", long_="min(0.62, (h - low) * 0.6)", dl="0.2", dy="form == 0 ? max(low + 0.3, 1.02) : 0.98"), over=0.05, clear=dict(front=0.9),
    moving=[french_l_move, french_r_move, side_l_move, side_r_move, dict(id="ice", name=two("Gaveta do freezer", "Freezer drawer"), kind="slide", axis=[0, 0, 1], each="drs", open=f"{room_} * 0.75", seconds=0.8, when=fr)], lights=[cool("form == 0 ? 0 : lw_ / 2", "h - 0.12")],
    anchors=[anchor("open", "stand", [0, 0, "d / 2 + 0.6"], 180), anchor("glass", "hand", [dx, "dy + 0.1", "d / 2 + 0.05"], 180, when="water"), anchor("plug", "power", [0, 0.3, "-d / 2"], 0), anchor("pipe", "water", [0.1, 0.4, "-d / 2"], 0, when="water")], facts=[fact("litres", "Litros", "Litres", "round((w - 0.11) * (h - 0.16) * (d - 0.14) * 1000)")])

# ------------------------------------------------------------------ freezer
chest, tall_ = "kind == 0", "kind == 1"
up_door, up_move = cold_door("door", ("Porta", "Door"), "0", "0.06", "w", "tall - 0.066", "0", "1", "tall * 0.62", "0.42", 100, tall_)
up_door = [p for p in up_door if p["shape"] not in ("lathe",) and p["material"] not in ("glass_frosted", ["pack_sky", "pack_cream", "pack_leaf"]) and not (p["material"] == "plastic_white" and p["levels"] == NEAR)]  # its shelves are inside, none on the door
lx = "(-w / 2 + lidw * (i + 0.5))"
freezer = recipe("freezer", "Freezer", M + "chest type of 60 cm to 1.70 m by 60 to 75 cm and 85 to 97 cm high, one lid up to 1.20 m and two above that; upright of 55 to 70 cm by 1.40 to 1.85 m; insulated wall of 5 to 7 cm", ["w", "kind == 0 ? h : tall", "d"], [W(1.05, 0.55, 2.2), D(0.68, 0.55, 0.85), H(0.9, 0.82, 1.0, when=chest), length("tall", "Altura", "Height", 1.7, 1.3, 2.0, "y", when=tall_),
    choice("kind", "Tipo", "Type", "chest", ("chest", "Horizontal, com tampa", "Chest"), ("tall", "Vertical, com porta", "Upright")), switch("clear_", "Tampa de vidro", "Glass lid", False, chest), FULL(pt="Congelados", en="Frozen food"), {**HANDLE, "when": tall_}, BODY("lacquer_white"), only("kind == 0 || pull == 0", METAL("steel_brushed", "Puxador", "Handle"))],
    [on(chest, [slab("w", "d - 0.03", "h - 0.13", [0, 0.06, -0.015], "front", MID, holes=[("0", 0, "w - 0.012", "d - 0.042", 0.02)], r=0.025), slab("w - 0.012", "d - 0.042", "h - 0.131", [0, 0.0605, -0.015], "plastic_white", MID, holes=[("0", 0, "iw", "id_", 0.04)], r=0.02), box("iw + 0.01", 0.02, "id_ + 0.01", [0, 0.1, -0.015], "plastic_white", MID, hide="bottom left right front back"), box("w", "h - 0.13", "d - 0.03", [0, 0.06, -0.015], "front", FAR, hide="bottom"),
                box("w - 0.06", 0.06, "d - 0.1", [0, 0.002, -0.015], "plastic_black", ALL, hide="top"), box("min(0.3, w * 0.35)", 0.005, 0.003, ["w / 2 - 0.05 - min(0.3, w * 0.35) / 2", "0.11 + 0.014 * i", "d / 2 - 0.029"], "gasket", NEAR, count=8, hide="back"), cyl(0.018, 0.014, ["w / 2 - 0.07", 0.25, "d / 2 - 0.0235"], "plastic_grey", NEAR, turn=[90, 0, 0], top=0.015, round=0.002), box(0.008, 0.008, 0.002, ["w / 2 - 0.12 - 0.022 * i", 0.255, "d / 2 - 0.0295"], ["led_green", "led_red"], NEAR, count=2, hide="back"),
                slab("lidw - 0.006", "d - 0.012", 0.05, [lx, "h - 0.056", -0.006], "front", ALL, count="clear_ ? 0 : lids", r=0.03, round=0.008, moves="lid"), slab("lidw - 0.006", "d - 0.012", 0.05, [lx, "h - 0.056", -0.006], "front", ALL, count="clear_ ? lids : 0", holes=[("0", 0, "lidw - 0.12", "d - 0.13", 0.02)], r=0.03, round=0.006, moves="lid"), box("lidw - 0.118", 0.008, "d - 0.128", [lx, "h - 0.034", -0.006], "glass", MID, count="clear_ ? lids : 0", hide="left right front back", moves="lid"),
                slab("lidw - 0.08", "d - 0.11", 0.012, [lx, "h - 0.068", -0.012], "gasket", NEAR, holes=[("0", 0, "lidw - 0.12", "d - 0.15", 0.02)], count="lids", r=0.02, moves="lid"), box("lidw - 0.1", 0.01, "d - 0.13", [lx, "h - 0.066", -0.012], "plastic_white", NEAR, count="clear_ ? 0 : lids", hide="top", moves="lid"),
                tube(0.008, [[-0.09, 0, 0], [-0.09, 0, 0.03], [0.09, 0, 0.03], [0.09, 0, 0]], [lx, "h - 0.031", "d / 2 - 0.001"], "metal", MID, count="lids", bend=0.012, moves="lid"), cyl(0.011, 0.07, ["-w / 2 + lidw * (floor(i / 2) + 0.5) + " + f"{sx} * lidw * 0.3", "h - 0.096", "-d / 2 + 0.013"], "metal", NEAR, count="lids * 2", turn=[0, 0, 90]),
                # a wire basket on the rim to each lid, and frozen packs below in two layers
                bar(0.0032, [["-bw / 2", 0, "-id_ / 2 + 0.012"], ["bw / 2", 0, "-id_ / 2 + 0.012"], ["bw / 2", 0, "id_ / 2 - 0.012"], ["-bw / 2", 0, "id_ / 2 - 0.012"], ["-bw / 2", 0, "-id_ / 2 + 0.012"]], ["-iw / 2 + bw / 2 + 0.006 + (iw - 0.012) * floor(i / 2) / lids", "h - 0.09 - 0.18 * (i % 2)", -0.015], "steel", NEAR, count="lids * 2"),
                box("i % 26 < 14 ? 0.0032 : bw - 0.006", "i % 26 < 14 ? 0.18 : 0.0032", 0.0032, ["-iw / 2 + bw / 2 + 0.006 + (iw - 0.012) * floor(i / 26) / lids + (j_ < 14 ? (j_ % 2 == 0 ? -1 : 1) * bw / 2 : 0)", "h - 0.27 - (j_ < 14 ? 0 : 0.0016)", "-0.015 + (j_ < 14 ? (floor(j_ / 2) - 3) * (id_ - 0.03) / 6.4 : (j_ - 19.5) * (id_ - 0.03) / 12.5)"], "steel", NEAR, let=dict(j_="i % 26"), count="lids * 26"),
                box("bw / 3 - 0.02", "0.06 + 0.08 * rand(i + 5)", "id_ / 3 - 0.03", ["-iw / 2 + bw / 2 + 0.006 + (iw - 0.012) * floor(i / 9) / lids + (i % 3 - 1) * bw / 3.05", "h - 0.268", "-0.015 + (floor(i / 3) % 3 - 1) * id_ / 3.1"], PACKS, NEAR, count="lids * 9", when="rand(i + 80) < full", pick="floor(rand(i + 30) * 7)", round=0.004, hide="bottom"),
                box("iw / nx - 0.014", "0.11 + 0.05 * rand(i + 2)", "id_ / 3 - 0.02", ["(i % nx - (nx - 1) / 2) * iw / nx", "0.12 + 0.165 * floor(i / nx / 3)", "-0.015 + (floor(i / nx) % 3 - 1) * id_ / 3"], ["pack_sky", "pack_cream", "frost", "pack_teal", "pack_coral", "pack_leaf"], NEAR, count="nx * 6", when="floor(i / nx / 3) == 0 ? rand(i + 50) < full + 0.25 : full > 0.45 && rand(i - 3 * nx + 50) < full + 0.25 && rand(i + 50) < full", pick="floor(rand(i + 31) * 6)", round=0.005, hide="bottom")]),
     on(tall_, [cold_box("w", "0.05", "tall", [("-w / 2 + 0.05", "0.085", "w / 2 - 0.05", "tall - 0.05")], "1"), up_door, box("w - 0.108", "bh - 0.03", 0.008, [0, "0.1 + bh * ((i + out_) % bays)", f"{front_} - 0.075"], "glass_frosted", MID, count="bays", round=0.002, moves="box"), box("(w - 0.108) * 0.5", 0.014, 0.014, [0, "0.1 + bh * ((i + out_) % bays + 1) - 0.062", f"{front_} - 0.065"], "plastic_grey", NEAR, count="bays", round=0.003, moves="box"),
                drawer_box(0, "0.1 + bh * u", f"{front_} - 0.0795", "w - 0.11", "bh - 0.06", f"{room_} - 0.09", "box", "plastic_white", count="bays", let=lambda k: dict(u=f"({k} + out_) % bays")), box("w - 0.101", 0.006, f"{room_} - 0.04", [0, "0.092 + bh * (i + 1)", f"{back_} + ({room_} - 0.04) / 2"], "steel", NEAR, count="bays - 1", hide="left right"),
                box("(w - 0.15) / per_ - 0.01", "(bh - 0.07) * (0.55 + 0.4 * rand(i + 4))", 0.16, ["(i % per_ - (per_ - 1) / 2) * (w - 0.15) / per_", "0.1085 + bh * ((floor(i / per_) + out_) % bays)", f"{front_} - 0.18"], PACKS, NEAR, count="bays * per_", when="rand(i + 70) < full", pick="floor(rand(i + 90) * 7)", round=0.004, hide="bottom", moves="box", label=dict(material="paper_white", at=[0.12, 0.3, 0.88, 0.7])), glow("0", "tall - 0.063")])],
    dict(iw="w - 0.12", id_="d - 0.15", lids="w > 1.25 ? 2 : 1", lidw="w / lids", bw="min(0.3, iw / lids - 0.02)", nx="max(2, round(iw / 0.2))", bays="max(4, floor((tall - 0.17) / 0.25))", bh="(tall - 0.15) / bays", out_="clamp(floor(0.85 / bh), 0, bays - 1)", per_="max(2, round((w - 0.15) / 0.15))"), over=0.05, clear=dict(front=0.8),
    moving=[dict(id="lid", name=two("Tampa", "Lid"), kind="hinge", axis=[1, 0, 0], each="lids", at=[0, "h - 0.05", "-d / 2 + 0.012"], open=-72, seconds=0.9, when=chest), {**up_move, "seconds": 2.4, "open": up_move["open"].replace("105", "116")}, after("box", ("Gaveta", "Drawer"), [0, 0, f"i == 0 ? {room_} * 0.7 : 0.0005"], "door", 0.93, each="bays", when=tall_)], lights=[dict(at=[0, "kind == 0 ? h - 0.12 : tall - 0.12", 0], lumens=180, kelvin=6000)],
    anchors=[anchor("open", "stand", [0, 0, "d / 2 + 0.45"], 180), anchor("top", "surface", [0, "h", 0], 0, when=chest), anchor("plug", "power", [0, 0.3, "-d / 2"], 0)], facts=[fact("litres", "Litros", "Litres", "round(kind == 0 ? iw * id_ * (h - 0.2) * 1000 : (w - 0.1) * (tall - 0.15) * (d - 0.14) * 1000)")])

# ------------------------------------------------------------------ dishwasher
wash_parts, wash_move = washer_unit("0", 0.05, "top_ ? -0.012 : 0", "w - (top_ ? 0.026 : 0.002)", "h - (top_ ? 0.082 : 0.055)", "top_ ? d - 0.024 : d")
dishwasher = recipe("dishwasher", "Dishwasher", M + "60 x 60 x 82 to 87 cm for 14 place settings, 45 cm wide for 9 to 10; niche with a gap of 5 mm; feet of 5 cm; door that drops to horizontal", ["w", "h", "d"], [W(0.6, 0.44, 0.92), D(0.6, 0.55, 0.65), H(0.85, 0.81, 0.92),
    switch("top_", "Tampo próprio", "Its own top", True), FULL(0.9, "Louça dentro", "Dishes inside"), BODY(), METAL("steel_brushed", "Puxador", "Handle"), TOP("steel_brushed", when="top_")],
    [wash_parts, on("top_", [box(0.01, "h - 0.08", "d - 0.065", [f"{sg} * (w / 2 - 0.0055)", 0.05, -0.024], "front", ALL, count=2, round=0.001), slab("w", "d", 0.028, [0, "h - 0.028", 0], "top", ALL, r=0.008, round=0.002)]), box("w - 0.04", 0.05, 0.02, [0, 0, "d / 2 - 0.08"], "plastic_black", ALL, hide="top bottom"), cyl(0.02, 0.05, [f"{sx} * (w / 2 - 0.05)", 0, "i < 2 ? -d / 2 + 0.07 : d / 2 - 0.12"], "plastic_black", NEAR, count=4)],
    over="top_ ? 0.05 : 0.065", clear=dict(front=0.8), moving=wash_move, anchors=[anchor("load", "stand", [0, 0, "d / 2 + 0.7"], 180), anchor("plug", "power", [0.1, 0.3, "-d / 2"], 0), anchor("pipe", "water", [-0.1, 0.3, "-d / 2"], 0)], facts=[fact("sets", "Serviços", "Place settings", "round((w - 0.05) * 25)")])

# ------------------------------------------------------------------ water filter
clay, pure = "kind == 0", "kind > 0"
r_ = lambda k: f"rad * {k}"
yb = lambda k: f"stand_ + (h - stand_) * {k}"  # along the clay body, from its foot to the knob
water_filter = recipe("water_filter", "Water filter", M + "clay water filter 23 to 30 cm in diameter and 45 to 60 cm high, 6 to 12 litres in two parts, two jars one on the other with red lines at the joints, flared foot, tap of 12 to 15 cm above the base; purifier of 25 to 30 cm by 30 to 45 cm; on a counter at 90 cm", ["w", "h", "kind == 0 ? w : d"], [W(0.25, 0.2, 0.36, "Largura ou diâmetro", "Width or diameter"), D(0.32, 0.12, 0.42, when=pure), H(0.56, 0.36, 0.72),
    choice("kind", "Tipo", "Type", "clay", ("clay", "De barro", "Clay"), ("counter", "Purificador de bancada", "Counter purifier"), ("wall", "Purificador de parede", "Wall purifier")), switch("stool", "Suporte de madeira", "Wooden stand", False, clay), switch("glass_", "Copo", "Glass", True, "kind < 2"), stuff("clay_", "Barro", "Clay", "clay_smooth", "clay ceramic", clay), only("kind != 0", BODY("lacquer_white", "Gabinete", "Housing")), only("kind != 0", METAL("steel_brushed", "Torneira", "Tap"))],
    [on(clay, [# the lower jar with its flared foot, the upper jar, the lid; red lines at the joints and the maker's badge
               lathe([[0, yb(0)], [r_(0.8), yb(0)], [r_(0.8), yb(0.022), 0.004], [r_(0.72), yb(0.045), 0.03], [r_(0.6), yb(0.085), 0.03], [r_(0.84), yb(0.135), 0.09], [r_(0.985), yb(0.225), 0.09], [r_(0.99), yb(0.49)], [r_(0.965), yb(0.496)], [r_(0.965), yb(0.502)], [0, yb(0.502)]], [0, 0, 0], "clay_", MID),
               lathe([[0, yb(0.503)], [r_(0.965), yb(0.503)], [r_(0.99), yb(0.51)], [r_(1), yb(0.82)], [r_(0.97), yb(0.826)], [0, yb(0.826)]], [0, 0, 0], "clay_", MID),
               lathe([[0, yb(0.827)], [r_(0.97), yb(0.827)], [r_(1), yb(0.834)], [r_(1), yb(0.888), 0.03], [r_(0.86), yb(0.93), 0.05], [r_(0.2), yb(0.944), 0.008], [r_(0.14), yb(0.958), 0.006], [r_(0.19), yb(0.982), 0.006], [r_(0.15), yb(1), 0.006], [0, yb(1)]], [0, 0, 0], "clay_", MID), cyl(r_(0.97), "(h - stand_) * 0.75", [0, yb(0.15), 0], "clay_", FAR), cyl(r_(0.78), "(h - stand_) * 0.15", [0, "stand_", 0], "clay_", FAR), cyl(r_(0.95), "(h - stand_) * 0.06", [0, yb(0.9), 0], "clay_", FAR, top=r_(0.3)),
               lathe([["rad * 0.98", 0], ["rad + 0.0012", 0], ["rad + 0.0012", 0.0045], ["rad * 0.98", 0.0045]], [0, "stand_ + (h - stand_) * (i == 0 ? 0.225 : i == 1 ? 0.478 : i == 2 ? 0.513 : 0.806)", 0], "safety_red", MID, count=4),
               cyl("rad * 0.24", 0.008, [0, yb(0.66), "rad - 0.0035"], "safety_red", NEAR, turn=[90, 0, 0], round=0.0015), cyl("rad * 0.19", 0.0084, [0, yb(0.66), "rad - 0.0033"], "food_yellow", NEAR, turn=[90, 0, 0]), prism(0.0012, [[f"rad * {0.13 * math.sin(math.radians(a)) * (1 if q % 2 == 0 else 0.45):.4f}", f"rad * {0.13 * math.cos(math.radians(a)) * (1 if q % 2 == 0 else 0.45):.4f}"] for q, a in enumerate(range(0, -360, -36))], [0, yb(0.66), "rad + 0.0014"], "safety_red", NEAR),
               # the tap, of the same colour as the jar: a nut, a barrel, its spout and the wing it is turned by
               cyl(0.017, 0.014, [0, "ty - 0.007", "rad * 0.985 + 0.004"], "clay_", NEAR, turn=[90, 0, 0], round=0.002), tube(0.0095, [[0, 0, -0.01], [0, 0, 0.044], [0, -0.032, 0.05]], [0, "ty", "rad * 0.985"], "clay_", MID, bend=0.014), cyl(0.0125, 0.026, [0, "ty - 0.006", "rad * 0.985 + 0.03"], "clay_", NEAR, round=0.003), prism(0.006, [[-0.007, 0], [0.007, 0], [0.017, 0.022, 0.006], [0.012, 0.032, 0.006], [-0.012, 0.032, 0.006], [-0.017, 0.022, 0.006]], [0, "ty + 0.017", "rad * 0.985 + 0.03"], "clay_", NEAR, round=0.0015),
               on("stool", [cyl("rad * 0.92", 0.02, [0, "stand_ - 0.0205", 0], "oak_natural", ALL, round=0.003, grain="x"), box(0.026, "stand_ - 0.0205", 0.026, [f"{sx} * rad * 0.51", 0, f"{sz} * rad * 0.51"], "oak_natural", ALL, count=4, round=0.002, grain="y"), box("rad * 1.02 - 0.026", 0.018, 0.016, [0, "stand_ - 0.06", "-rad * 0.51"], "oak_natural", NEAR, round=0.002)])]),
     on(pure, [box("w", "h - hb - 0.012", "d - 0.0085", [0, "hb + 0.012", 0.00125], "front", ALL, round=0.012), box("w - 0.03", "min(0.09, h * 0.2)", 0.002, [0, "h - 0.03 - min(0.09, h * 0.2)", "d / 2 - 0.0018"], "oven_black", MID, hide="back"), box("w - 0.004", 0.012, "d - 0.012", [0, "hb", -0.004], "plastic_grey", MID, hide="top"),
               cyl(0.011, 0.003, ["(i - 1) * w * 0.24", "h - 0.0315 - min(0.09, h * 0.2) / 2", "d / 2 + 0.0002"], ["led_blue", "screen_white", "led_red"], NEAR, count=3, turn=[90, 0, 0]), box(0.02, 0.0012, 0.0014, ["(i - 1) * w * 0.24", "h - 0.055 - min(0.09, h * 0.2) / 2 + 0.006", "d / 2 - 0.0011"], "screen_white", NEAR, count=3, hide="back"),
               cyl(0.013, 0.04, [0, "hb - 0.0275", "d / 2 - 0.05"], "metal", MID, round=0.002, top=0.016)]),
     on("kind == 1", [box("w - 0.002", "hb - 0.0175", "d * 0.42", [0, 0.0175, "-d * 0.288"], "front", ALL, round=0.006), slab("w", "d", 0.018, [0, 0, 0], "front", ALL, r=0.02, round=0.003), box("w - 0.06", 0.004, "d * 0.42", [0, 0.018, "d * 0.22"], "plastic_grey", MID, round=0.001), box("w - 0.08", 0.0012, 0.004, [0, 0.0219, "d * 0.22 + (i - 4) * d * 0.045"], "shadow_gap", NEAR, count=9, hide="bottom")]),
     on("kind == 2", [box("w * 0.5", "h - 0.14", 0.004, [0, 0.09, "-d / 2 + 0.0025"], "steel", NEAR), box("w - 0.01", 0.0545, "d * 0.4", [0, "hb - 0.055", "-d * 0.28"], "front", MID, round=0.006), tube(0.004, [[0, 0, 0], [0, "-hb + 0.075", 0]], ["w * 0.3", "hb - 0.05", "-d / 2 + 0.02"], "plastic_white", NEAR)]),
     lathe([[0, 0], [0.026, 0], [0.033, "gh"], [0.031, "gh"], [0.0245, 0.006], [0, 0.006]], [0, "kind == 1 ? 0.0222 : 0", "kind == 0 ? rad * 0.95 + 0.05 : d / 2 - 0.05"], "glass", NEAR, when="cup"), cyl(0.0258, "gh * 0.55", [0, "kind == 1 ? 0.029 : 0.0065", "kind == 0 ? rad * 0.95 + 0.05 : d / 2 - 0.05"], "water", NEAR, top=0.029, when="cup")],
    dict(rad="w / 2", stand_="stool ? 0.12 : 0", ty="stand_ + (h - stand_) * 0.275", hb="kind == 1 ? h * 0.48 : kind == 2 ? 0.075 : 0", gh="kind == 0 ? min(0.105, ty - 0.045) : 0.1", cup="glass_ && kind < 2"), over="kind == 0 ? 0.085 : 0.02", mount=0.9,
    anchors=[anchor("glass", "hand", [0, "kind == 0 ? ty - 0.05 : hb", "(kind == 0 ? rad : d / 2) + 0.03"], 180), anchor("pipe", "water", [0, 0.05, "kind == 0 ? -rad : -d / 2"], 0, when=pure), anchor("plug", "power", [0.05, 0.1, "-d / 2"], 0, when=pure)], facts=[fact("litres", "Litros", "Litres", "round(3.14 * (rad * 0.88) * (rad * 0.88) * (h - stand_) * 0.72 * 1000)", when=clay)])

# ------------------------------------------------------------------ shelf
ys = "(drop + 0.028 + rise_ * c_)"  # the upper face of board c_
hung = "(i - (hooks_ - 1) / 2) * (wb - 0.14) / max(1, hooks_ - 1)"
arm = dict(c_="floor(i / arms)", bx_="-w / 2 + inset + (w - 2 * inset) * (i % arms) / (arms - 1)")
stay = ["bx_", f"{ys} - 0.0285", "-d / 2 + 0.0065"]
own = dict(c_="floor(i / slots)", sx_="-wb / 2 + 0.02 + (wb - 0.04) * (i % slots + 0.5) / slots", t_="floor(rand(i * 3 + 7) * 5)", has="rand(i * 3 + 8) < full", jh="0.1 + 0.05 * rand(i + 60)")
stands = lambda test: dict(let=own, count="boards_ * slots", when=f"has && {test}")
JAR, FOOD, BOWLS, MUGS = "(t_ == 2 || t_ == 3)", ["heap_rice", "heap_beans", "heap_corn", "heap_pasta", "food_choco"], ["ceramic_blue", "dish", "ceramic_sand"], ["dish", "ceramic_green", "ceramic_terracotta"]
mug, china = "hooks == 1 ? hooks_ : 0", ["dish", "ceramic_blue", "dish", "ceramic_green"]
ladle = "hooks == 2 ? hooks_ : 0"
PANS, pan = ["iron_black", "copper", "steel_brushed"], dict(let=dict(pr="0.062 + 0.02 * rand(i + 4)"), count=ladle, pick="i / 2", turn=[90, 0, 0])
kitchen_shelf = recipe("kitchen_shelf", "Kitchen shelf", M + "board of 25 to 30 mm, 20 to 30 cm deep, 30 to 38 cm between boards, a bracket every 60 to 80 cm; first board 50 cm above the counter; hooks every 12 to 14 cm", ["w", "drop + h", "d"], [W(1.1, 0.4, 3), D(0.25, 0.16, 0.35), H(0.68, 0.26, 1.6, "Altura das prateleiras", "Height of the shelves", at=[0, "drop", 0]), only("h >= 0.51", length("gap", "Altura entre tábuas", "Shelf spacing", 0.34, 0.26, 0.5)),
    choice("hold", "Apoio", "Support", "iron", ("iron", "Mão-francesa de ferro", "Iron brackets"), ("frame", "Quadro de metal", "Metal frame"), ("hidden", "Embutido", "Hidden")), choice("hooks", "Ganchos", "Hooks", "mugs", ("none", "Sem ganchos", "None"), ("mugs", "Canecas", "Mugs"), ("pans", "Panelas e utensílios", "Pans and tools")), FULL(0.8, "Louça e potes", "Dishes and jars"), stuff("wood", "Tábuas", "Boards", "oak_natural", WOODS + " stone"), METAL("iron_black", "Ferragem", "Metalwork", when="hold < 2 || hooks > 0"), stuff("dish", "Louça", "Dishes", "ceramic_white", "ceramic")],
    [box("wb", 0.028, "d - 0.004", [0, "drop + rise_ * i", 0.002], "wood", ALL, count="boards_", round=0.003, grain="x"),
     # iron brackets: an upright on the wall, an arm under the board and a curved stay
     on("hold == 0", [bar(0.006, [[0, -0.17, 0], [0, -0.006, 0], [0, -0.006, "d - 0.03"]], stay, "metal", ALL, let=arm, count="boards_ * arms"), tube(0.0045, [[0, -0.155, 0.004], [0, -0.11, "d * 0.22"], [0, -0.012, "d * 0.7"]], stay, "metal", NEAR, let=arm, count="boards_ * arms", bend=0.12)]),
     on("hold == 1", [bar(0.0065, [[0, "drop + 0.0065", "d / 2 - 0.0065"], [0, "drop + h - 0.0065", "d / 2 - 0.0065"], [0, "drop + h - 0.0065", "-d / 2 + 0.0065"], [0, "drop + 0.0065", "-d / 2 + 0.0065"], [0, "drop + 0.0065", "d / 2 - 0.0065"]], [f"{sg} * (w / 2 - 0.0065)", 0, 0], "metal", ALL, count=2), box(0.012, 0.02, "d - 0.026", [f"{sx} * (w / 2 - 0.0065)", "drop + 0.004 + rise_ * (floor(i / 2) + 1)", 0], "metal", MID, count="(boards_ - 1) * 2", hide="front back"), bar(0.005, [["-w / 2 + 0.013", 0, 0], ["w / 2 - 0.013", 0, 0]], [0, "drop + h - 0.0065", "-d / 2 + 0.0065"], "metal", ALL)]),
     # a rail under the lowest board, its hooks and what hangs on them
     on("hooks > 0", [cyl(0.006, "wb - 0.05", [0, "rail - (wb - 0.05) / 2", "zr"], "metal", ALL, turn=[0, 0, 90]), box(0.006, "drop - rail + 0.0035", 0.02, [f"{sg} * (wb / 2 - 0.045)", "rail - 0.004", "zr"], "metal", MID, count=2), tube(0.0022, [[0, 0.004, 0.0085], [0, 0.0095, 0], [0, 0.004, -0.0085], [0, -0.03, -0.004], [0, -0.04, 0.006], [0, -0.03, 0.014]], [hung, "rail", "zr"], "metal", NEAR, count="hooks_")]),
     lathe([[0, -0.04], [0.031, -0.04], [0.038, -0.03], [0.038, 0.04], [0.035, 0.04], [0.033, -0.026], [0, -0.028]], [hung, "rail - 0.092", "zr + 0.005"], china, MID, turn=[0, 0, "84 + 10 * rand(i)"], count=mug), cyl(0.034, 0.08, [hung, "rail - 0.132", "zr + 0.005"], china, FAR, top=0.038, turn=[0, 0, "84 + 10 * rand(i)"], count=mug), tube(0.0042, [[0.036, 0.018, 0], [0.058, 0.014, 0], [0.058, -0.02, 0], [0.036, -0.024, 0]], [hung, "rail - 0.092", "zr + 0.005"], china, MID, turn=[0, 0, "84 + 10 * rand(i)"], count=mug, bend=0.012),
     [lathe([[0, 0], ["pr", 0], ["pr + 0.006", 0.036], ["pr + 0.003", 0.036], ["pr - 0.003", 0.003], [0, 0.003]], [hung, "rail - 0.172 - pr", "zr - 0.012"], PANS, lv, when=f"i % 2 == 0 && {test}", **pan) for lv, test in ((ALL, "hooks_ < 15"), (MID, "hooks_ > 14"))], cyl("pr", 0.036, [hung, "rail - 0.19 - pr", "zr + 0.006"], PANS, FAR, top="pr + 0.006", when="i % 2 == 0 && hooks_ > 14", **pan), box(0.016, 0.142, 0.005, [hung, "rail - 0.172", "zr + 0.0075"], "iron_black", ALL, count=ladle, when="i % 2 == 0", round=0.002),
     box(0.007, 0.2, 0.004, [hung, "rail - 0.232", "zr + 0.006"], "steel_brushed", ALL, count=ladle, when="i % 2 == 1", round=0.001), box(0.055, 0.075, 0.003, [hung, "rail - 0.305", "zr + 0.006"], ["steel_brushed", "beech"], ALL, count=ladle, when="i % 2 == 1", pick="floor(i / 2)", round=0.0012),
     # what stands on the boards: piles of plates, bowls, jars with wooden lids, mugs
     plates("boards_ * slots", "sx_", ys, 0.01, "dish", r=0.085, let=own, when=(flat := "has && t_ == 0 && d > 0.19")), lathe([[0.051, 0], [0.085, 0.016], [0.085, 0.053], [0.051, 0.04], [0, 0.04]], ["sx_", ys, 0.01], "dish", [1, 1], let=own, count="boards_ * slots", when=flat),
     lathe([[0, 0], [0.035, 0], [0.07, 0.04], [0.074, 0.055], [0.07, 0.058], [0.074, 0.07], [0.07, 0.073], [0.074, 0.085], [0.069, 0.085], [0.034, 0.045], [0, 0.043]], ["sx_", ys, 0.0], BOWLS, NEAR, pick="i", **stands("t_ == 1 && !crowd")), [lathe([[0.035, 0], [0.074, 0.055], [0.074, 0.085], [0.069, 0.085], [0.034, 0.045], [0, 0.043]], ["sx_", ys, 0.0], BOWLS, lv, pick="i", **stands(f"t_ == 1{test}")) for lv, test in (([1, 1], ""), (NEAR, " && crowd"))],
     [cyl(0.0485, "jh", ["sx_", f"{ys} + 0.003", 0.0], FOOD, lv, pick="floor(rand(i + 33) * 5)", hide="bottom", **stands(f"{JAR} && {test}")) for lv, test in ((ALL, "!crowd"), (MID, "crowd"))], [cyl(0.05, "jh + 0.022", ["sx_", ys, 0.0], "glass", lv, hide="bottom top", **stands(f"{JAR} && {test}")) for lv, test in ((MID, "!crowd"), (NEAR, "crowd"))], [cyl(0.0505, 0.02, ["sx_", f"{ys} + jh + 0.0225", 0.0], ["beech", "steel_brushed"], lv, pick="floor(i / 3)", round=soft, **stands(f"{JAR} && {test}")) for lv, soft, test in ((ALL, 0.003, "!crowd"), (MID, None, "crowd"))],
     cups("boards_ * slots", "sx_ - 0.012", ys, 0.0, MUGS, let=own, when="has && t_ == 4 && !crowd", pick="i", lv=MID), [{**p, "levels": NEAR if p["shape"] == "tube" else MID} for p in cups("boards_ * slots", "sx_ - 0.012", ys, 0.0, MUGS, let=own, when="has && t_ == 4 && crowd", pick="i")],
     # from afar: a block for each thing; in a crowd of over fifty, plain boxes
     cyl(0.06, 0.05, ["sx_", ys, 0.01], "dish", FAR, top=0.085, let=own, count="boards_ * slots", when=f"{flat} && !crowd"), cyl(0.042, 0.085, ["sx_", ys, 0.0], BOWLS, FAR, top=0.074, pick="i", **stands("t_ == 1 && !crowd")), cyl(0.036, 0.085, ["sx_ - 0.012", ys, 0.0], MUGS, FAR, top=0.041, pick="i", **stands("t_ == 4 && !crowd")),
     box("t_ < 1 ? 0.15 : t_ < 2 ? 0.12 : 0.085", "t_ < 1 ? 0.05 : t_ < 2 || t_ > 3 ? 0.085 : jh + 0.03", "t_ < 1 ? 0.15 : t_ < 2 ? 0.12 : 0.085", ["sx_", ys, 0.0], ["dish", *BOWLS, *FOOD, *MUGS], FAR, pick="t_ < 1 ? 0 : t_ < 2 ? 1 + i % 3 : t_ < 4 ? 4 + floor(rand(i + 33) * 5) : 9 + i % 3", hide="bottom back", **stands("(t_ > 0 || d > 0.19) && crowd"))],
    dict(drop="hooks == 0 ? (hold == 0 ? 0.18 : 0) : hooks == 1 ? 0.19 : 0.4", boards_="max(1, floor(h / gap + 0.02))", rise_="h / boards_", wb="hold == 1 ? w - 0.026 : w", rail="drop - 0.035", zr="d / 2 - 0.045", hooks_="max(2, round((wb - 0.14) / 0.13) + 1)", inset="min(0.15, w * 0.15)", arms="max(2, ceil((w - 2 * inset) / 0.8) + 1)", slots="max(2, min(floor((wb - 0.04) / 0.165), floor(72 / boards_)))", crowd="boards_ * slots > 50"),
    mount=1.4, against="inside", loose=True, anchors=[anchor("reach", "hand", [0, "drop + 0.13", "d / 2 + 0.05"], 180), anchor("board", "surface", [0, "drop + 0.028 + rise_ * i", 0], 0, count="boards_")], facts=[fact("boards", "Tábuas", "Boards", "boards_"), fact("hooks", "Ganchos", "Hooks", "hooks_", when="hooks > 0")])

if __name__ == "__main__":
    save(stove, cooktop, oven, microwave, hood, fridge, fridge_double, freezer, dishwasher, water_filter, kitchen_shelf)
