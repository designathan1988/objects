"""build.windows (casement.json is made by hand). Usage: python tools/families/windows.py"""
from lib import *

M = "Market sizes: "
N = "; a sill below 1.10 m on a high floor needs protection (NBR 14718)"
W = lambda d, lo=0.4, hi=4: length("w", "Largura", "Width", d, lo, hi, "x")
H = lambda d, lo=0.4, hi=2.8: length("h", "Altura", "Height", d, lo, hi, "y")
SILL = lambda d=1.0, hi=2.0: length("sill", "Peitoril (altura do piso)", "Sill height", d, 0, hi, "y", at=[0, 0, 0], moves="place")
BACK = ratio("setback", "Recuo do caixilho", "Frame setback", 0.4)
FR = lambda d=0.045, lo=0.025, hi=0.08: length("frame", "Largura do perfil", "Frame width", d, lo, hi)
METAL = lambda d="graphite", k="metal wood paint": stuff("metal", "Caixilho", "Frame material", d, k)
STONE = lambda d="granite_grey": stuff("stone", "Peitoril e soleira", "Sill", d, "stone wood")
TIMBER = lambda d="painted_sage", when=None, pt="Cor da veneziana", en="Shutter colour": stuff("timber", pt, en, d, "wood paint metal", when)
GLASS = lambda d="glass": stuff("glass", "Vidro", "Glass", d, "glass")
ROWS = lambda d, hi=6, pt="Divisões na altura", en="Panes upwards", id="rows", when=None: count(id, pt, en, d, 1, hi, when)
COLS = lambda d, hi=6, pt="Divisões na largura", en="Panes across", id="cols", when=None: count(id, pt, en, d, 1, hi, when)
CUT = dict(cut=dict(w="w", h="h"))
GEO = dict(y0="0.022", fd="0.07", zf="wall / 2 - fd / 2 - 0.004 - setback * (wall - fd - 0.008)", s="clamp(frame * 0.9, 0.024, 0.06)", iw="w - 2 * frame", yb="y0 + frame", ih="h - frame - yb")
RISE = dict(rise="clamp(arch, 0.05, min(w / 2, h - 0.35))", spring="h - rise", ro="(w * w / 4 + rise * rise) / (2 * rise)", yc="h - ro", half="atan2(w / 2, spring - yc)")
ARCH = lambda d, lo=0.05, hi=1.5: length("arch", "Altura do arco", "Arch height", d, lo, hi, step=0.05)
BOX = lambda out="0", x="0.1", y="0.05": [f"w + {x}", f"h + {y}", f"wall + 0.1 + 2 * ({out})"]
bow = lambda points, m, lv, z="0", **k: lathe(points, [0, "yc", z], m, lv, sweep="2 * half", turn=[90, 0, "90 - half"], **k)
band = lambda r0, r1, z0, z1, m, lv=ALL, z="0", **k: bow([[r0, z0], [r1, z0], [r1, z1], [r0, z1], [r0, z0]], m, lv, z, **k)


def surround(arch=False, sill=True, casing=True):
    """Stone sill with its drip outside and its board inside, and the casing on the room's side."""
    top, out = "spring" if arch else "h", []
    if sill:
        out += [box("w", "y0", "wall", [0, 0, 0], "stone", MID, hide="left right", joined=True), box("w + 0.06", "y0 + 0.008", 0.045, [0, -0.008, "wall / 2 + 0.0225"], "stone", ALL, round=0.005, joined=True), box("w + 0.1", "y0", 0.034, [0, 0, "-wall / 2 - 0.017"], "stone", MID, round=0.004, joined=True)]
    if casing:
        out += [box(0.05, f"{top} - y0" + ("" if arch else " + 0.05"), 0.012, ["(i == 0 ? -1 : 1) * (w / 2 + 0.025)", "y0", "-wall / 2 - 0.006"], "painted_white", MID, count=2, round=0.002, hide="front", grain="y")]
        out += [band("ro", "ro + 0.05", "-0.006", "0.006", "painted_white", MID, z="-wall / 2 - 0.006")] if arch else [box("w", 0.05, 0.012, [0, "h", "-wall / 2 - 0.006"], "painted_white", MID, round=0.002, hide="front")]
    return out


def rim(arch=False, m="metal", bottom=True):
    """The fixed frame round the opening."""
    out = [box("frame", ("spring" if arch else "h") + " - y0", "fd", ["(i == 0 ? -1 : 1) * (w - frame) / 2", "y0", "zf"], m, ALL, count=2, round=0.0022, hide="bottom", grain="y")]
    if bottom:
        out += [box("iw", "frame", "fd", [0, "y0", "zf"], m, ALL, round=0.0022, hide="left right")]
    return out + ([band("ro - frame", "ro", "-fd / 2", "fd / 2", m, MID, z="zf"), bow([["ro", "fd / 2"], ["ro - frame", "fd / 2"], ["ro - frame", "-fd / 2"], ["ro", "-fd / 2"]], m, FAR, "zf")] if arch else [box("iw", "frame", "fd", [0, "h - frame", "zf"], m, ALL, round=0.0022, hide="left right")])


def sash(n, x0, y1, sw, sh, z="zf", moves=None, cols=None, rows=None, m="metal", glass="glass", s="s", bt="0.02", deep="0.044", on=None, gasket=True, when=None, more=None, low=None, panes=ALL, far=2):
    """A leaf of glass in its own frame, in `n` copies; k is which. `cols`, `rows`: how many panes. `on`: (x, z, turn) of the face it lies in.
    `far`: what is left of it from afar, its front and back alone: 0 the glass, 1 its frame too, 2 its bars too."""
    out, more = [], more or {}
    fits = lambda u, y: [u, y, z] if not on else [f"{on[0]} + ({u}) * cos({on[2]})", y, f"{on[1]} - ({u}) * sin({on[2]})"]
    turn = dict(turn=[0, on[2], 0]) if on else {}
    kw = dict(moves=moves, when=when, **turn)
    b = lambda per: dict(k=f"floor(i / ({per}))", q=f"i % ({per})", **more, x0=x0, y1=y1, sw=sw, sh=sh)
    lo = low or s
    gw, gh = f"(sw - 2 * {s})", f"(sh - {s} - {lo})"
    out.append(box(s, "sh", deep, fits(f"x0 + (q == 0 ? {s} / 2 : sw - {s} / 2)", "y1"), m, MID, let=b(2), count=f"({n}) * 2", round=0.0018, grain="y", **kw))
    out.append(box(gw, f"q == 0 ? {lo} : {s}", deep, fits("x0 + sw / 2", f"y1 + q * (sh - {s})"), m, MID, let=b(2), count=f"({n}) * 2", round=0.0018, hide="left right", **kw))
    out.append(box(f"{gw} + 0.004", f"{gh} + 0.004", 0.006, fits("x0 + sw / 2", f"y1 + {lo} - 0.002"), glass, panes, let=b(1), count=n, hide="left right top bottom", **kw))
    if gasket and not on:
        out.append(box(f"q < 2 ? 0.005 : {gw}", f"q < 2 ? {gh} : 0.005", 0.012, [f"x0 + sw / 2 + (q < 2 ? (q == 0 ? -1 : 1) * ({gw} / 2 - 0.0025) : 0)", f"y1 + {lo} + (q == 3 ? {gh} - 0.005 : 0)", f"({z}) + 0.0085"], "gasket", NEAR, let=b(4), count=f"({n}) * 4", hide="back", **kw))
    if rows:
        out.append(box(gw, bt, 0.03, fits("x0 + sw / 2", f"y1 + {lo} + {gh} * (q + 1) / ({rows}) - {bt} / 2"), m, MID, let=b(f"max(1, {rows} - 1)"), count=f"{rows} > 1 ? ({n}) * ({rows} - 1) : 0", round=0.0018, hide="left right", **kw))
    if cols:
        out.append(box(bt, gh, 0.028, fits(f"x0 + {s} + {gw} * (q + 1) / ({cols})", f"y1 + {lo}"), m, MID, let=b(f"max(1, {cols} - 1)"), count=f"{cols} > 1 ? ({n}) * ({cols} - 1) : 0", round=0.0018, hide="top bottom", grain="y", **kw))
    flat_ = lambda w, h, d, u, y, per, count: out.append(box(w, h, d, fits(u, y), m, FAR, let=b(per), count=count, hide="left right top bottom", **kw))
    if far:
        flat_(f"q < 2 ? {s} : {gw}", f"q < 2 ? sh : q == 2 ? {lo} : {s}", deep, f"x0 + (q == 0 ? {s} / 2 : q == 1 ? sw - {s} / 2 : sw / 2)", f"y1 + (q == 3 ? sh - {s} : 0)", 4, f"({n}) * 4")
    if rows and far > 1:
        flat_(gw, bt, 0.03, "x0 + sw / 2", f"y1 + {lo} + {gh} * (q + 1) / ({rows}) - {bt} / 2", f"max(1, {rows} - 1)", f"{rows} > 1 ? ({n}) * ({rows} - 1) : 0")
    if cols and far > 1:
        flat_(bt, gh, 0.028, f"x0 + {s} + {gw} * (q + 1) / ({cols})", f"y1 + {lo}", f"max(1, {cols} - 1)", f"{cols} > 1 ? ({n}) * ({cols} - 1) : 0")
    return out


def lever(n, x, y, z="zf", moves="leaf", m="steel_brushed", more=None):
    l = dict(k="i", **(more or {}), hx=x, hy=y)
    return [box(0.024, 0.07, 0.008, ["hx", "hy - 0.035", f"{z} - 0.026"], m, NEAR, let=l, count=n, round=0.002, moves=moves), tube(0.0065, [[0, 0, 0], [0, 0, -0.03], [0, -0.105, -0.03]], ["hx", "hy", f"{z} - 0.028"], m, NEAR, let=l, count=n, bend=0.01, moves=moves)]


hinged = lambda n, at, open_, axis=(0, 1, 0), id="leaf", pt="Folhas", en="Leaves", s=0.8: dict(id=id, name=two(pt, en), kind="hinge", axis=list(axis), each=n, at=at, open=open_, seconds=s)
slides = lambda n, axis, open_, id="leaf", pt="Folhas", en="Leaves", s=0.9: dict(id=id, name=two(pt, en), kind="slide", axis=axis, each=n, open=open_, seconds=s)
grab = lambda x, y, n="1": anchor("handle", "hand", [x, y, "-wall / 2 - 0.05"], 0, count=n)
area = lambda e: fact("glass_m2", "Área de vidro", "Glass area", e, "m2")
panes = lambda e, pt="Folhas", en="Leaves": fact("leaves", pt, en, e)

# ------------------------------------------------------------------ the everyday ones
window = recipe("window", "Window", M + "frame of 1.20 to 2.00 m by 1.00 to 1.20 m, top light of 30 to 45 cm, sill of 90 cm to 1.10 m" + N, BOX(), [W(1.8), H(1.2, 0.5), SILL(), wall(), BACK, length("leaf", "Largura de cada folha", "Leaf width", 0.6, 0.35, 1.2, step=0.05), length("flag", "Altura da bandeira (0 = sem)", "Top light height (0 = none)", 0.3, 0, 0.8, step=0.05), COLS(1, 4), ROWS(1, 5), FR(), METAL("alu_white"), GLASS(), STONE()],
    [surround(), rim(), box("0.04", "ih", "fd", ["-iw / 2 + (lw + 0.04) * (i + 1) - 0.02", "yb", "zf"], "metal", ALL, count="nl - 1", round=0.002, hide="top bottom", grain="y"), box("iw", "0.04", "fd * 0.98", [0, "yb + lh", "zf"], "metal", ALL, when="fl > 0", round=0.002, hide="left right"),
     sash("nl", "-iw / 2 + (lw + 0.04) * k + g", "yb + g", "lw - 2 * g", "lh - 2 * g", moves="leaf", cols="cols", rows="rows"), sash("fl > 0 ? nl : 0", "-iw / 2 + (lw + 0.04) * k + g", "yb + lh + 0.04 + g", "lw - 2 * g", "fl - 2 * g", moves="flag", cols="cols", gasket=False), lever("nl", "-iw / 2 + (lw + 0.04) * k + (k % 2 == 0 ? lw - g - s / 2 : g + s / 2)", "yb + lh * 0.5")],
    dict(**GEO, g="0.0025", nl="clamp(round((iw + 0.04) / (leaf + 0.04)), 1, 8)", lw="(iw - (nl - 1) * 0.04) / nl", fl="flag > 0.1 && h > flag + 0.55 ? max(0.16, flag - frame - 0.04) : 0", lh="ih - (fl > 0 ? fl + 0.04 : 0)"), **CUT, clear=dict(back="lw"),
    moving=[hinged("nl", ["-iw / 2 + (lw + 0.04) * i + (i % 2 == 0 ? 0 : lw)", 0, "zf - 0.024"], "i % 2 == 0 ? 88 : -88"), hinged("fl > 0 ? nl : 0", [0, "yb + lh + 0.04", "zf - 0.024"], "-28", (1, 0, 0), "flag", "Bandeira", "Top lights")], anchors=[grab("-iw / 2 + (lw + 0.04) * i + (i % 2 == 0 ? lw - s / 2 : s / 2)", "yb + lh * 0.5", "nl")], facts=[panes("nl"), area("iw * ih")])

sash_w = recipe("sash", "Sash window", M + "sash window of 70 cm to 1.20 m by 1.20 to 1.80 m, equal sashes that slide up and down, glazing bar of 18 to 25 mm" + N, BOX("0.0"), [W(0.95, 0.5, 1.6), H(1.5, 0.8, 2.6), SILL(0.8), wall(0.2), BACK, COLS(3, 5), ROWS(2, 4, "Fileiras em cada folha", "Rows in each sash"), FR(0.05), switch("hood", "Verga de pedra por fora", "Stone lintel outside", True), METAL("painted_white"), GLASS(), STONE("concrete_fair")],
    [surround(), rim(), sash("2", "-iw / 2 + 0.004", "k == 0 ? yb + 0.002 : yb + mid - s / 2", "iw - 0.008", "k == 0 ? mid + s / 2 : ih - mid + s / 2 - 0.002", z="zf + (k == 0 ? -0.018 : 0.018)", deep="0.034", moves="sash", cols="cols", rows="rows", gasket=False, bt="0.018"), box(0.05, 0.02, 0.03, ["(i == 0 ? -1 : 1) * iw * 0.28", "yb + 0.02", "zf - 0.046"], "brass", NEAR, count=4, when="i < 2", round=0.004, moves="sash"), box(0.05, 0.018, 0.02, [0, "yb + mid + s / 2 - 0.002", "zf - 0.022"], "brass", NEAR, round=0.003, count=2, when="i == 0", moves="sash"),
     prism(0.04, [["-w / 2 - 0.1", 0], ["w / 2 + 0.1", 0], ["w / 2 + 0.15", 0.2], ["-w / 2 - 0.15", 0.2]], [0, "h", "wall / 2 + 0.02"], "stone", ALL, when="hood", round=0.004)], dict(**GEO, mid="ih / 2"), over=0.24, **CUT,
    moving=[slides("2", [0, "i == 0 ? 1 : -1", 0], "i == 0 ? ih - mid - s - 0.01 : 0", "sash", "Folha de baixo", "Lower sash")], anchors=[grab("0", "yb + 0.04")], facts=[area("iw * ih")])
sash_w["moving"][0]["each"] = 2

french = recipe("french", "French window", M + "French window of 1.20 to 2.00 m by 2.10 to 2.40 m, panel of 30 to 45 cm at the bottom; guard rail of 1.10 m outside on a high floor (NBR 14718)", BOX("rail ? 0.03 : 0", "0.16"), [W(1.4, 0.7, 3.2), H(2.3, 2.0, 3.2), SILL(0.02, 0.6), wall(0.2), BACK, COLS(2, 3), ROWS(4, 7), length("low", "Altura da almofada", "Bottom panel height", 0.4, 0.1, 1.0, step=0.05), switch("rail", "Guarda-corpo por fora", "Railing outside", True), METAL("painted_white"), stuff("iron", "Guarda-corpo", "Railing", "iron_black", "metal paint", "rail"), STONE()],
    [surround(), rim(),
     sash("nl", "-iw / 2 + lw * k + g", "yb + g", "lw - 2 * g", "lh - 2 * g", moves="leaf", cols="cols", rows="rows", s="st", low="low"), box("lw - 2 * st - 0.09", "low - 0.12", 0.058, ["-iw / 2 + lw * (i + 0.5)", "yb + 0.07", "zf"], "metal", NEAR, count="low > 0.2 ? nl : 0", round=0.006, moves="leaf"), lever("nl", "-iw / 2 + lw * k + (k % 2 == 0 ? lw - st / 2 : st / 2)", "1.05"),
     tube(0.016, [["-w / 2 - 0.06", 0, 0], ["w / 2 + 0.06", 0, 0]], [0, "i == 0 ? 1.1 - 0.016 : 0.12", "wall / 2 + 0.05"], "iron", ALL, count="rail ? 2 : 0", section="square"), cyl(0.007, "0.95", ["-w / 2 + w * (i + 0.5) / nbar", 0.13, "wall / 2 + 0.05"], "iron", MID, count="rail ? nbar : 0"), box(0.014, "0.95", 0.014, ["-w / 2 + w * (i + 0.5) / nbar", 0.13, "wall / 2 + 0.05"], "iron", FAR, count="rail ? nbar : 0", hide="left right top bottom"), box(0.03, 0.03, 0.06, ["(i < 2 ? -1 : 1) * (w / 2 + 0.045)", "i % 2 == 0 ? 0.105 : 1.069", "wall / 2 + 0.03"], "iron", NEAR, count="rail ? 4 : 0")],
    dict(frame="0.045", **{**GEO, "s": "0.05"}, st="0.085", g="0.003", nl="iw < 0.9 ? 1 : 2 * max(1, round(iw / 1.5))", lw="iw / nl", lh="ih", nbar="ceil(w / 0.115)"), over=0.06, **CUT, clear=dict(back="lw"),
    moving=[hinged("nl", ["-iw / 2 + lw * (i % 2 == 0 ? i : i + 1)", 0, "zf - 0.024"], "i % 2 == 0 ? 92 : -92")], anchors=[grab("-iw / 2 + lw * i + (i % 2 == 0 ? lw - st / 2 : st / 2)", "1.0", "nl")], facts=[panes("nl"), area("nl * (lw - 2 * st) * (lh - low - st)")])
SL = dict(nl="2 * max(1, round(iw / (2 * leaf)))", lw="iw / nl + s / 2", step_l="iw / nl")
SLX = "-iw / 2 + step_l * k - (k % 2 == 0 ? 0 : s / 2)"
def louvred(n, x0, wide, z, moves=None):
    """Leaves of fixed slats in an aluminium frame that run on the window's own tracks: the Brazilian `veneziana`."""
    b = lambda per: dict(k=f"floor(i / ({per}))", q=f"i % ({per})", x0=x0)
    pitch, m, tall, y = "((wh - 0.098) / ns)", "metal", "(wh - 0.008)", "yb + 0.004"
    return [box(0.038, tall, 0.024, [f"x0 + (q == 0 ? 0.019 : {wide} - 0.019)", y, z], m, MID, let=b(2), count=f"({n}) * 2", round=0.0018, grain="y", moves=moves), box(f"{wide} - 0.076", 0.045, 0.024, [f"x0 + {wide} / 2", f"{y} + q * ({tall} - 0.045)", z], m, MID, let=b(2), count=f"({n}) * 2", round=0.0018, hide="left right", moves=moves),
            box(f"{wide} - 0.074", 0.003, f"sqrt({pitch} * {pitch} + 0.0004)", [f"x0 + {wide} / 2", f"{y} + 0.0435 + {pitch} * (q + 0.5)", z], m, NEAR, let=b("ns"), count=f"({n}) * ns", turn=[f"atan2({pitch}, 0.02)", 0, 0], hide="left right", moves=moves), box(f"{wide} - 0.076", f"{tall} - 0.09", 0.012, [f"x0 + {wide} / 2", f"{y} + 0.045", z], m, [1, 1], let=b(1), count=n, hide="left right top bottom", moves=moves), box(wide, tall, 0.022, [f"x0 + {wide} / 2", y, z], m, FAR, let=b(1), count=n, moves=moves),
            box(0.016, 0.13, 0.005, [f"x0 + ((k == 0) == (m2 == 2) ? {wide} - 0.019 : 0.019)", "yb + wh * 0.42", f"{z} - 0.0125"], "gasket", NEAR, let=b(1), count=n if moves else 0, round=0.002, moves=moves)]


PARK, SHUT = "(k == 0 ? -iw / 2 : iw / 2 - qs)", "(m2 == 1 ? iw / 2 - qs : k == 0 ? -qs : 0)"
sliding = recipe("sliding_window", "Sliding window", M + "leaf of 50 cm to 1.00 m on two tracks, window of 1.20 to 2.00 m by 1.00 to 1.20 m; louvred type of three leaves (one fixed louvre, one sliding louvre, one of glass) up to 1.20 m and of six leaves above that, on three tracks; built-in roller shutter with a box of 15 to 20 cm" + N, BOX(), [W(1.6, 0.8, 5), H(1.2, 0.5, 2.6), SILL(), wall(), BACK, choice("dark", "Escurecimento", "Darkening", "louvre", ("none", "Nenhum, só vidro", "None, glass only"), ("roller", "Persiana de enrolar", "Roller shutter"), ("louvre", "Folhas de veneziana", "Louvred leaves")), only("dark != 2", length("leaf", "Largura de cada folha", "Leaf width", 0.75, 0.4, 1.2, step=0.05)), only("dark == 1", ratio("blind", "Persiana baixada", "Roller shutter lowered", 0.4, 0, 1)), ROWS(1, 4), FR(), METAL("alu_white"), GLASS(), STONE()],
    [surround(), rim(), box("iw", 0.006, 0.006, [0, "yb", "zf + (dark == 2 ? (i - 1) * 0.026 : i == 0 ? -0.018 : 0.018)"], "alu_natural", NEAR, count="dark == 2 ? 3 : 2", hide="left right"), sash("nl", SLX, "yb + 0.004", "lw", "wh - 0.008", z="zf + (k % 2 == 0 ? 0.018 : -0.018)", deep="0.03", moves="leaf", rows="rows"),
     box(0.02, 0.16, 0.006, ["-iw / 2 + step_l * i + (i % 2 == 0 ? 0.02 : step_l - 0.02)", "yb + wh * 0.42", "zf + (i % 2 == 0 ? 0.018 : -0.018) - 0.018"], "gasket", NEAR, count="nl", round=0.002, moves="leaf"),
     # the louvred type: fixed louvres outside, louvres that slide on the middle track, glass on the inner one
     louvred("nv", PARK, "qs", "zf + 0.026"), louvred("nv", PARK, "qs", "zf", "louvre"), sash("nv", SHUT, "yb + 0.004", "qs", "wh - 0.008", z="zf - 0.026", deep="0.022", moves="pane", rows="rows", gasket=False), box(0.016, 0.13, 0.005, ["-qs * (m2 == 2) + (m2 == 1 ? iw / 2 - qs + 0.02 : i == 0 ? qs - 0.02 : qs + 0.02)", "yb + wh * 0.42", "zf - 0.0395"], "gasket", NEAR, count="nv", round=0.002, moves="pane"),
     box("iw", 0.15, "fd + 0.02", [0, "h - frame - 0.15", "zf"], "metal", ALL, when="dark == 1", round=0.004, hide="left right"), box("iw - 0.01", 0.036, 0.01, [0, "h - frame - 0.15 - 0.04 * (i + 1)", "zf + 0.04"], "metal", MID, count="dark == 1 && blind > 0 ? max(1, round((ih - 0.15) * blind / 0.04)) : 0", bow=0.004, hide="left right", moves=None)],
    dict(**{**GEO, "fd": "dark == 2 ? 0.082 : 0.07"}, nk="2 * max(1, round(iw / (2 * leaf)))", nl="dark == 2 ? 0 : nk", lw="iw / nk + s / 2", step_l="iw / nk", wh="ih - (dark == 1 ? 0.15 : 0)", m2="iw > 1.15 ? 2 : 1", nv="dark == 2 ? m2 : 0", qs="iw / (2 * m2) + 0.019", shift="iw / m2 - qs", ns="clamp(round((wh - 0.098) / 0.042), 5, 48)"), **CUT,
    moving=[slides("nl", ["i % 2 == 0 ? 1 : -1", 0, 0], "floor(i / 2) * 2 == i ? step_l - s : 0"), {**slides("nv", ["i == 0 ? 1 : -1", 0, 0], "shift", "louvre", "Venezianas", "Louvres"), "say": dict(pt=["Fechar", "Abrir"], en=["Close", "Open"])}, slides("nv", ["m2 == 2 && i == 1 ? 1 : -1", 0, 0], "shift", "pane", "Vidros", "Glass leaves")],
    anchors=[grab("-iw / 2 + step_l * i + (i % 2 == 0 ? 0.02 : step_l - 0.02)", "yb + ih * 0.45", "nl"), grab("m2 == 1 ? iw / 2 - qs + 0.02 : i == 0 ? -0.02 : 0.02", "yb + ih * 0.45", "nv")], facts=[panes("dark == 2 ? 3 * m2 : nl"), area("dark == 2 ? iw * wh / 2 : iw * wh")])

ribbon = recipe("ribbon", "Ribbon window", M + "continuous strip of 3 to 12 m by 60 cm to 1.20 m, leaves of 1.00 to 1.25 m, mullion of 50 mm" + N, BOX(), [W(4.2, 2, 12), H(1.1, 0.4, 2), SILL(), wall(0.2), BACK, length("leaf", "Largura do módulo", "Module width", 1.05, 0.6, 1.6, step=0.05), choice("open_every", "Folhas que abrem", "Opening leaves", "alternate", ("none", "Nenhuma", "None"), ("alternate", "Uma sim, uma não", "Every other"), ("all", "Todas", "All")), switch("eyebrow", "Pala de concreto em cima", "Concrete eyebrow above", True), FR(0.04), METAL("graphite"), GLASS("glass"), STONE("concrete_fair")],
    [surround(casing=False), rim(), box("0.05", "ih", "fd", ["-iw / 2 + md * (i + 1)", "yb", "zf"], "metal", ALL, count="nl - 1", round=0.002, hide="top bottom", grain="y"), box("md - 0.05", "ih", 0.008, ["-iw / 2 + md * (i + 0.5)", "yb", "zf"], "glass", ALL, count="nl", when="open_every == 0 || open_every == 1 && i % 2 == 0", hide="left right top bottom"),
     sash("nl", "-iw / 2 + md * k + 0.027", "yb + 0.002", "md - 0.054", "ih - 0.004", moves="leaf", when="open_every == 2 || open_every == 1 && k % 2 == 1"), box("w + 0.3", 0.08, 0.35, [0, "h", "wall / 2 + 0.175"], "stone", ALL, when="eyebrow", round=0.008, joined=True)],
    dict(**GEO, nl="max(2, round(iw / leaf))", md="iw / nl"), over=0.4, **CUT, moving=[hinged("nl", [0, "h - frame", "zf + 0.022"], "-30", (1, 0, 0))], facts=[panes("nl", "Módulos", "Modules"), area("iw * ih")])

wide = recipe("wide", "Picture window", M + "fixed glass of up to 3.00 x 2.40 m, laminated, of 8 to 10 mm (NBR 7199), opening side leaves of 40 to 70 cm" + N, BOX(), [W(3.2, 1.6, 6), H(1.9, 1.0, 3), SILL(0.5), wall(0.2), BACK, length("wing", "Largura das laterais (0 = sem)", "Side leaves (0 = none)", 0.6, 0, 0.9, step=0.05), length("seat", "Banco por dentro (0 = sem)", "Window seat inside (0 = none)", 0.45, 0, 0.7, step=0.05), FR(0.05), METAL("oak_natural"), GLASS(), STONE("oak_natural")],
    [surround(), rim(), box("0.045", "ih", "fd", ["(i == 0 ? -1 : 1) * (iw / 2 - wg - 0.0225)", "yb", "zf"], "metal", ALL, count="wg > 0 ? 2 : 0", round=0.002, hide="top bottom", grain="y"), box("iw - (wg > 0 ? 2 * wg + 0.09 : 0)", "ih", 0.01, [0, "yb", "zf"], "glass", ALL, hide="left right top bottom"),
     sash("wg > 0 ? 2 : 0", "k == 0 ? -iw / 2 + 0.003 : iw / 2 - wg + 0.003", "yb + 0.003", "wg - 0.006", "ih - 0.006", moves="leaf"), lever("wg > 0 ? 2 : 0", "(k == 0 ? -1 : 1) * (iw / 2 - wg + 0.003 + s / 2)", "yb + ih * 0.42"), box("w + 0.1", 0.05, "seat", [0, -0.07, "-wall / 2 - seat / 2 - 0.03"], "stone", ALL, when="seat > 0.1", round=0.005), box("w + 0.04", "stand", "seat - 0.04", [0, "-0.069 - stand", "-wall / 2 - seat / 2 - 0.02"], "painted_white", MID, when="seat > 0.1 && sill > 0.4", round=0.002, hide="front bottom"), puff("w / 3 - 0.02", 0.06, "seat - 0.06", ["(i - 1) * w / 3", -0.02, "-wall / 2 - seat / 2 - 0.03"], "cloth_sand", MID, count="seat > 0.1 ? 3 : 0", round=0.025, crown=0.012, seam=0.003)],
    dict(**GEO, wg="wing >= 0.3 && iw > 2.2 * wing + 0.5 ? wing : 0", stand="sill > 0.75 ? 0.3 : max(0.05, sill - 0.069)"), over="0.05 + seat", below="max(0.08, stand + 0.07)", loose=True, **CUT, clear=dict(back=0.6), moving=[hinged("wg > 0 ? 2 : 0", ["(i == 0 ? -1 : 1) * iw / 2", 0, "zf - 0.024"], "i == 0 ? 88 : -88")], anchors=[grab("(i == 0 ? -1 : 1) * (iw / 2 - wg)", "yb + ih * 0.4", "wg > 0 ? 2 : 0"), anchor("seat", "sit", ["(i - 1) * w / 3", 0.04, "-wall / 2 - seat / 2"], 180, count="seat > 0.35 ? 3 : 0")], facts=[area("iw * ih")])

# ------------------------------------------------------------------ those that tilt
TILT = lambda n, y, z, open_: hinged(n, [0, y, z], open_, (1, 0, 0))
hopper = recipe("hopper", "Louvred sash window", M + "louvred sash window of 40 cm to 1.20 m by 40 cm to 1.00 m, flap of 15 to 25 cm that turns on its middle, lever at the side" + N, BOX(), [W(0.8, 0.4, 2.4), H(0.6, 0.3, 2), SILL(1.5, 2.2), wall(), BACK, length("flap", "Altura da báscula", "Flap height", 0.2, 0.12, 0.4), length("span", "Largura da báscula", "Flap width", 0.8, 0.3, 1.2, step=0.05), FR(0.035, 0.02), METAL("alu_white"), GLASS("glass_frosted"), STONE()],
    [surround(), rim(), box("0.03", "ih", "fd", ["-iw / 2 + cw * (i + 1)", "yb", "zf"], "metal", ALL, count="nc - 1", round=0.0015, hide="top bottom", grain="y"), sash("nc * nr", "-iw / 2 + cw * (k % nc) + (k % nc > 0 ? 0.015 : 0) + 0.002", "yb + fh * floor(k / nc) + 0.0015", "cw - (nc > 1 ? (k % nc == 0 || k % nc == nc - 1 ? 0.015 : 0.03) : 0) - 0.004", "fh - 0.003", s="0.018", deep="0.024", moves="leaf", gasket=False, far=0), bar(0.004, [[0, "fh * 0.5", 0], [0, "ih - fh * 0.5", 0]], ["iw / 2 - 0.02", "yb", "zf - 0.03"], "steel", NEAR), tube(0.006, [[0, 0, 0], [0, -0.06, -0.02], [0, -0.14, -0.02]], ["iw / 2 - 0.02", "yb + ih * 0.45", "zf - 0.03"], "steel", NEAR, bend=0.01),
     box("iw", 0.038, 0.024, [0, "clamp(yb + fh * i - 0.019, yb, yb + ih - 0.038)", "zf"], "metal", FAR, count="nr + 1", hide="left right top bottom"), box("0.066", "ih", 0.022, ["clamp(-iw / 2 + cw * i, 0.033 - iw / 2, iw / 2 - 0.033)", "yb", "zf"], "metal", FAR, count="nc + 1", hide="left right top bottom")],
    dict(**GEO, nr="clamp(round(ih / flap), 1, 10)", fh="ih / nr", nc="clamp(ceil(iw / (span + 0.03)), 1, 6)", cw="iw / nc"), **CUT, moving=[TILT("nc * nr", "yb + fh * (floor(i / nc) + 0.5)", "zf", "-50")], anchors=[grab("iw / 2 - 0.02", "yb + ih * 0.35")], facts=[panes("nc * nr", "Básculas", "Flaps"), area("iw * ih")])

awning = recipe("awning_window", "Awning window", M + "awning window of 60 cm to 1.00 m by 40 to 80 cm, hinge at the top, opens outwards up to 60 to 90 degrees" + N, BOX(), [W(1.2, 0.4, 4), H(0.8, 0.35, 2.4), SILL(1.2, 2.2), wall(), BACK, length("leaf", "Largura de cada folha", "Leaf width", 0.6, 0.35, 1.2, step=0.05), only("h > 0.7", ROWS(1, 3, "Fileiras", "Rows")), switch("fixed_low", "Fileira de baixo fixa", "Fixed bottom row", False, "rows > 1"), FR(0.04), METAL("graphite"), GLASS(), STONE()],
    [surround(), rim(), box("0.045", "ih", "fd", ["-iw / 2 + (lw + 0.045) * (i + 1) - 0.0225", "yb", "zf"], "metal", ALL, count="nl - 1", round=0.002, hide="top bottom", grain="y"), box("iw", 0.045, "fd * 0.98", [0, "yb + (lh + 0.045) * (i + 1) - 0.045", "zf"], "metal", ALL, count="nr - 1", round=0.002, hide="left right"),
     sash("nl * nr", "-iw / 2 + (lw + 0.045) * (k % nl) + 0.0025", "yb + (lh + 0.045) * floor(k / nl) + 0.0025", "lw - 0.005", "lh - 0.005", moves="leaf"), box(0.1, 0.02, 0.012, ["-iw / 2 + (lw + 0.045) * (i % nl) + lw / 2", "yb + (lh + 0.045) * floor(i / nl) + s * 0.3", "zf - 0.032"], "steel_brushed", NEAR, count="nl * nr", when="!(fixed_low && nr > 1 && i < nl)", round=0.003, moves="leaf")],
    dict(**GEO, nl="clamp(round((iw + 0.045) / (leaf + 0.045)), 1, 8)", lw="(iw - (nl - 1) * 0.045) / nl", nr="min(max(rows, ceil(ih / 1.25 - 0.01)), max(1, floor(ih / 0.3)))", lh="(ih - (nr - 1) * 0.045) / nr"), **CUT, moving=[TILT("nl * nr", "yb + (lh + 0.045) * floor(i / nl) + lh", "zf + 0.022", "fixed_low && nr > 1 && i < nl ? 0 : -45")], anchors=[grab("-iw / 2 + (lw + 0.045) * i + lw / 2", "yb + 0.05", "nl")], facts=[panes("nl * nr"), area("iw * ih")])

clere = recipe("clerestory", "Clerestory window", M + "high strip of 30 to 80 cm from 2.00 m above the floor up, leaves that tilt inwards with a chain arm", BOX(), [W(3.0, 0.8, 10), H(0.5, 0.25, 1.2), SILL(2.1, 6), wall(0.2), BACK, length("leaf", "Largura do módulo", "Module width", 0.75, 0.4, 1.6, step=0.05), switch("opens", "Folhas alternadas abrem", "Every other leaf opens", True), FR(0.035), METAL("graphite"), GLASS(), STONE("concrete_fair")],
    [surround(casing=False), rim(), box("0.035", "ih", "fd", ["-iw / 2 + md * (i + 1)", "yb", "zf"], "metal", ALL, count="nl - 1", round=0.002, hide="top bottom", grain="y"), box("md - 0.035", "ih", 0.008, ["-iw / 2 + md * (i + 0.5)", "yb", "zf"], "glass", ALL, count="nl", when="!opens || i % 2 == 0", hide="left right top bottom"), sash("nl", "-iw / 2 + md * k + 0.02", "yb + 0.002", "md - 0.04", "ih - 0.004", moves="leaf", when="opens && k % 2 == 1", gasket=False), box(0.12, 0.03, 0.04, ["-iw / 2 + md * (i + 0.5)", "h - 0.031", "zf - fd / 2 - 0.019"], "metal", NEAR, count="nl", when="opens && i % 2 == 1", round=0.004)],
    dict(**{**GEO, "s": "min(" + GEO["s"] + ", (h - 2 * frame - y0) * 0.2)"}, nl="clamp(round(iw / leaf), 1, 16)", md="iw / nl"), **CUT, moving=[TILT("nl", "yb", "zf - 0.022", "opens && i % 2 == 1 ? -25 : 0")], facts=[panes("nl", "Módulos", "Modules"), area("iw * ih")])


if __name__ == "__main__":
    sys.modules["windows"] = sys.modules["__main__"]
    import windows2 as two_

    save(window, sash_w, french, sliding, ribbon, wide, hopper, awning, clere, *two_.ALL_WINDOWS)
