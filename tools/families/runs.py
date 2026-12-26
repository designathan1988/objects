"""build.guards and build.fences (fence_picket.json is made by hand). Usage: python tools/families/runs.py"""
import math

from lib import *

M = "Market sizes: "
NBR = "ABNT NBR 14718: height of 1.10 m, gap of up to 11 cm between bars, no pattern that can serve as a ladder; NBR 9050: handrail of 3 to 4.5 cm in diameter"
H = lambda d, lo, hi: length("h", "Altura", "Height", d, lo, hi, "y")
BAY = lambda d=1.2, lo=0.6, hi=3: length("bay", "Distância entre montantes", "Post spacing", d, lo, hi, step=0.05)
METAL = lambda d="iron_black", pt="Metal", en="Metal", id="metal", k="metal paint": stuff(id, pt, en, d, k)
WOOD = lambda d="teak", pt="Madeira", en="Wood", when=None: stuff("wood", pt, en, d, "wood paint", when)
STONE = lambda d="concrete_fair", pt="Capeamento", en="Coping", when=None, id="stone": stuff(id, pt, en, d, "stone wood clay", when)
FACE = lambda id, pt, en, d, when=None: stuff(id, pt, en, d, "wall masonry stone tile", when)
SPANS = dict(spans="max(1, round(len / bay))", span="len / spans")
X = "-len / 2 + span * (i + 1)"
gap_fact = lambda e: fact("gap", "Vão real entre barras", "Actual gap", e, "m")
posts_fact = fact("posts", "Montantes no trecho", "Posts in the run", "spans + 1")


def posted(*pieces, back="post / 2"):
    """Posts between two bays, at a corner and at an end. A piece: f(x, count, turn) -> a part."""
    straight = [f(X, "spans - 1", None) for f in pieces]
    corners = [f("0", None, [0, "abs(turn) % 90 < 1 ? 0 : turn / 2", 0]) for f in pieces]  # square to both straights when they are
    ends = [f(f"-({back})", None, None) for f in pieces]
    return straight, corners, ends


def when_(cond, parts):
    return [{**p, "when": f"({p['when']}) && ({cond})" if "when" in p else cond} for p in flat_list(parts)]


def elbow(f, y, h, m, levels=ALL, lift=0.001, inner=None, **k):
    """The slab at a corner of something wide that lies on the ground: it closes the outside and covers where the two straights cross."""
    a = "min(abs(turn), 150)"
    out = lambda s: [[0, 0], [0, f"-{s} * ({f})"], [f"({f}) * tan({a} / 2)", f"-{s} * ({f})"], [f"({f}) * sin({a})", f"-{s} * ({f}) * cos({a})"]][::1 if s == "1" else -1]
    e = inner or f
    inn = lambda s: [[0, 0], [f"-({e}) * sin({a})", f"{s} * ({e}) * cos({a})"], [f"-({e}) * tan({a} / 2)", f"{s} * ({e})"], [0, f"{s} * ({e})"]][::-1 if s == "1" else 1]
    return [upright(g(s), f"({h}) + {lift}", [0, y, 0], m, levels, when=f"turn {'>' if s == '1' else '<'} {'0.5' if s == '1' else '-0.5'}", joined=True, **k) for s in ("1", "-1") for g in (out, inn)]


def cope(e, y, t, m, levels=ALL, when=None, ease=0.006):
    st = profile([[f"-({e})", 0], [e, 0], [e, t, ease], [f"-({e})", t, ease]], "len", [0, y, 0], m, levels, joined=True)
    c = corner(e, e, y, t, m, levels=levels)
    return ([st], c) if not when else (when_(when, [st]), when_(when, c))


def body(t, y, h, front, back=None, levels=ALL, top=0.0):
    a, b = f"({t}) / 2", f"-({t}) / 2"
    if not back or back == front:
        return [box("len", h, t, [0, y, 0], front, levels, hide="left right", joined=True)], corner(a, a, y, h, front)
    return [box("len", h, a, [0, y, f"({t}) / 4"], front, levels, hide="left right back", joined=True), box("len", h, a, [0, y, f"-({t}) / 4"], back, levels, hide="left right front", joined=True)], corner(a, a, y, h, front, back)


END = lambda t, y, h, m: box(0.004, h, t, [-0.002, y, 0], m, ALL, joined=True)
bars = lambda y, h, m, per="nb", z="0", r="0.0065", lv=MID, n="spans * nb", **k: cyl(r, h, [f"-len / 2 + span * floor(i / {per}) + span * (i % {per} + 0.5) / {per}", y, z], m, lv, count=n, hide="top bottom", **k)

# ------------------------------------------------------------------ guards
sp, cp, ep = posted(lambda x, c, t: box("post", "h - 0.02", "post", [x, 0, 0], "metal", ALL, count=c, turn=t, round=0.002, grain="y"), lambda x, c, t: box("post + 0.06", 0.008, "post + 0.06", [x, 0, 0], "metal", MID, count=c, turn=t, round=0.002), lambda x, c, t: cyl(0.006, 0.006, [x, 0.008, "post / 2 + 0.018"], "steel", NEAR, count=c))
NB = dict(nb="max(1, min(floor(480 / spans), ceil(span / (0.11 + 0.013))))")
bars_g = recipe("railing_bars", "Bar railing", NBR, ["len", "h", "post + 0.06"], [H(1.1, 0.9, 1.4), BAY(), length("post", "Montante", "Post size", 0.04, 0.03, 0.08), choice("style", "Fechamento", "Infill", "round", ("round", "Barra redonda", "Round bars"), ("flat", "Barra chata", "Flat bars"), ("rings", "Com argolas", "With rings")), choice("cap", "Corrimão", "Handrail", "round", ("round", "Tubo redondo", "Round tube"), ("flat", "Chato", "Flat"), ("wood", "Madeira", "Timber")), METAL(), WOOD(pt="Corrimão de madeira", en="Timber handrail", when="cap == 2")],
    [sp, tube(0.021, [["-len / 2", 0, 0], ["len / 2", 0, 0]], [0, "h - 0.021", 0], "metal", ALL, when="cap == 0"), box("len", 0.012, 0.06, [0, "h - 0.012", 0], "metal", ALL, when="cap == 1", round=0.003, hide="left right"), box("len", 0.035, 0.065, [0, "h - 0.035", 0], "wood", ALL, when="cap == 2", round=0.01, hide="left right"), box("len", 0.022, 0.03, [0, "i == 0 ? 0.09 : h - (style == 2 ? 0.17 : 0.09)", 0], "metal", ALL, count=2, hide="left right"), box("len", 0.018, 0.026, [0, "h - 0.065", 0], "metal", MID, when="style == 2", hide="left right"),
     bars(0.112, "h - (style == 2 ? 0.282 : 0.202)", "metal", when="style != 1"), box(0.008, "h - 0.202", 0.03, ["-len / 2 + span * floor(i / nb) + span * (i % nb + 0.5) / nb", 0.112, 0], "metal", MID, count="style == 1 ? spans * nb : 0", hide="top bottom", grain="y"), tube(0.004, [[f"0.038 * {math.cos(math.radians(k * 45)):.4f}", f"0.038 * {math.sin(math.radians(k * 45)):.4f}", 0] for k in range(9)], ["-len / 2 + span * floor(i / nb) + span * (i % nb + 0.5) / nb", "h - 0.107", 0], "metal", NEAR, count="style == 2 ? min(64, spans * nb) : 0")],
    dict(**SPANS, **NB), corner=[cp, ball(0.021, [0, "h - 0.021", 0], "metal", MID, when="cap == 0"), cyl("cap == 1 ? 0.03 : 0.0325", "cap == 1 ? 0.012 : 0.035", [0, "h - (cap == 1 ? 0.012 : 0.035)", 0], "metal", MID, when="cap == 1"), cyl(0.0325, 0.035, [0, "h - 0.035", 0], "wood", MID, when="cap == 2", round=0.008)], end=[ep, tube(0.021, [["-post", 0, 0], [0.005, 0, 0]], [0, "h - 0.021", 0], "metal", MID, when="cap == 0"), box("post + 0.02", 0.012, 0.06, ["-post / 2 + 0.01", "h - 0.012", 0], "metal", MID, when="cap == 1", round=0.003), box("post + 0.03", 0.035, 0.065, ["-post / 2 + 0.015", "h - 0.035", 0], "wood", MID, when="cap == 2", round=0.01)], over=0.04, loose=True, facts=[posts_fact, fact("bars", "Barras", "Bars", "spans * nb"), gap_fact("span / nb - 0.013")])

sp, cp, ep = posted(lambda x, c, t: box(0.012, "h - 0.05", 0.05, [x, 0, 0], "metal", ALL, count=c, turn=t, when="fix == 2", round=0.002, grain="y"))
glass_g = recipe("railing_glass", "Glass railing", "ABNT NBR 7199 and NBR 14718: laminated glass (tempered or not) of 8+8 to 10+10 mm, height of 1.10 m; base profile of 10 to 12 cm or clamps every 30-60 cm", ["len", "h", "0.09"], [H(1.1, 0.9, 1.5), BAY(1.2, 0.6, 2), choice("fix", "Fixação", "Fixing", "channel", ("channel", "Perfil no piso", "Floor channel"), ("spigot", "Pinças", "Spigots"), ("posts", "Montantes", "Posts")), switch("rail", "Corrimão em cima", "Top rail", True), stuff("glass", "Vidro", "Glass", "glass", "glass"), METAL("steel_brushed")],
    [sp, box("len", "0.11", 0.07, [0, 0, 0], "metal", ALL, when="fix == 0", round=0.003, hide="left right bottom"), box("span - 0.012", "h - yg - (rail ? 0.02 : 0)", 0.018, ["-len / 2 + span * (i + 0.5)", "yg", 0], "glass", ALL, count="spans", hide="bottom", round=0.002), box(0.05, 0.16, 0.055, ["-len / 2 + span * (floor(i / 2) + (i % 2 == 0 ? 0.2 : 0.8))", 0, 0], "metal", ALL, count="fix == 1 ? spans * 2 : 0", round=0.006), cyl(0.045, 0.008, ["-len / 2 + span * (floor(i / 2) + (i % 2 == 0 ? 0.2 : 0.8))", 0, 0], "metal", NEAR, count="fix == 1 ? spans * 2 : 0"),
     box(0.05, 0.045, 0.035, ["-len / 2 + span * floor(i / 4) + (i % 2 == 0 ? 0.02 : span - 0.02)", "i % 4 < 2 ? 0.2 : h - 0.28", 0], "metal", NEAR, count="fix == 2 ? spans * 4 : 0", round=0.004), tube(0.021, [["-len / 2", 0, 0], ["len / 2", 0, 0]], [0, "h - 0.021", 0], "metal", ALL, when="rail")], dict(**SPANS, yg="fix == 0 ? 0.03 : 0.06"),
    corner=[cp, ball(0.021, [0, "h - 0.021", 0], "metal", MID, when="rail"), when_("fix == 0", corner(0.035, 0.035, 0, 0.11, "metal"))], end=[[{**p, "at": ["-0.008", *p["at"][1:]]} for p in ep], ball(0.021, [0, "h - 0.021", 0], "metal", MID, when="rail"), box(0.004, 0.11, 0.07, [-0.002, 0, 0], "metal", MID, when="fix == 0")], loose=True, over=0.03, facts=[fact("panes", "Vidros", "Panes", "spans")])

sp, cp, ep = posted(lambda x, c, t: box("post", "h - 0.03", "post", [x, 0, 0], "metal", ALL, count=c, turn=t, round=0.002, grain="y"), lambda x, c, t: box("post + 0.06", 0.008, "post + 0.06", [x, 0, 0], "metal", MID, count=c, turn=t, round=0.002))
cable = recipe("railing_cable", "Cable railing", NBR + ". Horizontal cables serve as a ladder: in a building, only with a screen; in a house, cable of 4 to 5 mm every 8 to 10 cm", ["len", "h", "post + 0.06"], [H(1.1, 0.9, 1.4), BAY(1.4, 0.8, 2), length("gap", "Distância entre cabos", "Cable spacing", 0.09, 0.06, 0.11), length("post", "Montante", "Post size", 0.045, 0.03, 0.08), METAL("graphite"), stuff("cable", "Cabos", "Cables", "steel_brushed", "metal"), WOOD(pt="Corrimão", en="Handrail")],
    [sp, box("len", 0.035, 0.07, [0, "h - 0.035", 0], "wood", ALL, round=0.01, hide="left right"), box("len", 0.008, "post", [0, "h - 0.043", 0], "metal", MID, hide="left right"), tube(0.0024, [["-len / 2", 0, 0], ["len / 2", 0, 0]], [0, "0.09 + cs_ * i", 0], "cable", MID, count="nc"), cyl(0.0055, "post + 0.024", ["-len / 2 + span * (floor(i / nc) + 1)", "0.09 + cs_ * (i % nc) - post / 2 - 0.012", 0], "cable", NEAR, count="(spans - 1) * nc", turn=[0, 0, 90])],
    dict(**SPANS, nc="max(2, ceil((h - 0.2) / gap))", cs_="(h - 0.16) / nc"), corner=[cp, cyl(0.035, 0.035, [0, "h - 0.035", 0], "wood", MID, round=0.008)], end=[ep, box("post + 0.03", 0.035, 0.07, ["-post / 2 + 0.015", "h - 0.035", 0], "wood", MID, round=0.01), cyl(0.0055, 0.03, [0.012, "0.09 + cs_ * i - 0.015", 0], "cable", NEAR, count="nc", turn=[0, 0, 90])], over=0.05, facts=[posts_fact, fact("cables", "Cabos", "Cables", "nc")])

sp, cp, ep = posted(lambda x, c, t: box("post", "h - 0.05", "post", [x, 0, 0], "wood", ALL, count=c, turn=t, round=0.005, grain="y"), lambda x, c, t: box("post + 0.03", 0.018, "post + 0.03", [x, "h - 0.05", 0], "wood", ALL, count=c, turn=t, round=0.004), lambda x, c, t: box("post + 0.01", 0.032, "post + 0.01", [x, "h - 0.032", 0], "wood", ALL, count=c, turn=[180, *(t or [0, 0, 0])[1:]], taper=0.1, hide="top"))
wood_g = recipe("railing_wood", "Timber railing", NBR, ["len", "h", "post + 0.03"], [H(1.1, 0.9, 1.4), BAY(1.5, 0.8, 2.2), length("post", "Montante", "Post size", 0.09, 0.07, 0.14), choice("style", "Fechamento", "Infill", "square", ("square", "Balaústre reto", "Square balusters"), ("turned", "Balaústre torneado", "Turned balusters"), ("cross", "Em X", "Crossed"), ("boards", "Tábuas recortadas", "Shaped boards")), WOOD("painted_white")],
    [sp, box("span - post", 0.045, 0.085, ["-len / 2 + span * (i + 0.5)", "h - 0.105", 0], "wood", ALL, count="spans", round=0.012, hide="left right"), box("span - post", 0.06, 0.045, ["-len / 2 + span * (i + 0.5)", 0.08, 0], "wood", ALL, count="spans", round=0.004, hide="left right"), box("span - post", 0.05, 0.035, ["-len / 2 + span * (i + 0.5)", "h - 0.155", 0], "wood", ALL, count="spans", round=0.003, hide="left right"),
     box(0.035, "bh", 0.035, ["bx", 0.14, 0], "wood", MID, let=dict(bx="-len / 2 + span * floor(i / nb) + post / 2 + (span - post) * (i % nb + 0.5) / nb"), count="style == 0 ? spans * nb : 0", round=0.002, hide="top bottom", grain="y"),
     lathe([[0.019, 0], [0.019, "bh * 0.1"], [0.012, "bh * 0.13"], [0.024, "bh * 0.3"], [0.013, "bh * 0.55"], [0.011, "bh * 0.8"], [0.019, "bh * 0.88"], [0.019, "bh"]], ["bx", 0.14, 0], "wood", NEAR, let=dict(bx="-len / 2 + span * floor(i / nb) + post / 2 + (span - post) * (i % nb + 0.5) / nb"), count="style == 1 ? spans * nb : 0"), box(0.032, "bh", 0.032, ["-len / 2 + span * floor(i / nb) + post / 2 + (span - post) * (i % nb + 0.5) / nb", 0.14, 0], "wood", [1, 1], count="style == 1 ? spans * nb : 0", hide="top bottom", grain="y"),
     box("sqrt(cw * cw + bh * bh) - 0.03", 0.05, 0.03, ["-len / 2 + span * floor(i / 2 / nx) + post / 2 + cw * (floor(i / 2) % nx + 0.5)", "0.14 + bh / 2 - 0.025", "(i % 2 == 0 ? 1 : -1) * 0.004"], "wood", ALL, count="style == 2 ? spans * nx * 2 : 0", turn=[0, 0, "(i % 2 == 0 ? 1 : -1) * atan2(bh, cw)"], round=0.003), box(0.04, "bh", 0.036, ["-len / 2 + span * floor(i / max(1, nx - 1)) + post / 2 + cw * (i % max(1, nx - 1) + 1)", 0.14, 0], "wood", MID, count="style == 2 ? spans * (nx - 1) : 0", hide="top bottom", grain="y"),
     prism(0.018, [["-sb / 2", 0], ["sb / 2", 0], ["sb / 2", "bh * 0.3", 0, "-sb * 0.12"], ["sb / 2", "bh * 0.72", 0, "sb * 0.02"], ["sb / 2", "bh"], ["-sb / 2", "bh"], ["-sb / 2", "bh * 0.72", 0, "sb * 0.02"], ["-sb / 2", "bh * 0.3", 0, "-sb * 0.12"]], ["-len / 2 + span * floor(i / ns) + post / 2 + (span - post) * (i % ns + 0.5) / ns", 0.14, 0], "wood", MID, count="style == 3 ? spans * ns : 0", grain="y"),
     box("(style == 3 ? sb * ns : 0.035 * nb) / na", "bh", 0.034, ["-len / 2 + span * floor(i / na) + post / 2 + (span - post) * (i % na + 0.5) / na", 0.14, 0], "wood", FAR, count="style == 2 ? 0 : spans * na", hide="top bottom", grain="y")],
    dict(**SPANS, bh="h - 0.295", nb="max(1, min(floor(400 / spans), ceil((span - post) / 0.14)))", nx="max(1, round((span - post) / max(0.5, bh)))", cw="(span - post) / nx", ns="max(2, round((span - post) / 0.15))", sb="(span - post) / ns - 0.012", na="min(style == 3 ? ns : nb, floor(150 / spans))"), corner=cp, end=ep, loose=True, facts=[posts_fact, gap_fact("style == 0 ? (span - post) / nb - 0.035 : 0.1")])

sp, cp, ep = posted(lambda x, c, t: box("pier", "h - 0.08", "pier", [x, 0, 0], "stone", ALL, count=c, turn=t, round=0.008, joined=True), lambda x, c, t: box("pier + 0.07", 0.08, "pier + 0.07", [x, "h - 0.08", 0], "stone", ALL, count=c, turn=t, round=0.014), lambda x, c, t: box("pier + 0.04", 0.1, "pier + 0.04", [x, 0, 0], "stone", MID, count=c, turn=t, round=0.01), back="pier / 2")
BAL = [[0.5, 0.0], [0.5, 0.05], [0.32, 0.1], [0.62, 0.22], [0.70, 0.32], [0.52, 0.48], [0.3, 0.68], [0.24, 0.84], [0.46, 0.9], [0.46, 1.0]]
balust = recipe("balustrade", "Balustrade", "Classical reference: baluster 45 to 70 cm high and 10 to 14 cm in diameter, clear gap of up to 11 cm (NBR 14718), pillar every 1.5 to 2.5 m", ["len", "h", "max(pier + 0.07, fat + 0.12)"], [H(1.1, 0.7, 1.5), BAY(1.9, 1.2, 3), length("fat", "Diâmetro do balaústre", "Baluster diameter", 0.12, 0.08, 0.2), length("pier", "Largura do pilar", "Pier width", 0.24, 0.16, 0.45), choice("figure", "Balaústre", "Baluster", "belly", ("belly", "Bojudo", "Bellied"), ("double", "Duplo", "Double"), ("square", "Quadrado", "Square")), STONE("concrete_fair", "Material", "Material")],
    [sp, box("span - pier", 0.1, "fat + 0.08", ["-len / 2 + span * (i + 0.5)", 0, 0], "stone", ALL, count="spans", round=0.01, hide="left right"), box("span - pier", 0.045, "fat + 0.04", ["-len / 2 + span * (i + 0.5)", "h - 0.125", 0], "stone", MID, count="spans", round=0.008, hide="left right"), box("span - pier", 0.08, "fat + 0.12", ["-len / 2 + span * (i + 0.5)", "h - 0.08", 0], "stone", ALL, count="spans", round=0.018, hide="left right"),
     lathe([[f"fat * {a * 0.714:.3f}", f"0.03 + (bh - 0.06) * {b}"] for a, b in BAL], ["bx", 0.1, 0], "stone", NEAR, let=dict(bx="-len / 2 + span * floor(i / nb) + pier / 2 + (span - pier) * (i % nb + 0.5) / nb"), count="figure == 0 ? spans * nb : 0"),
     lathe([[f"fat * {a * 0.714:.3f}", f"0.03 + (bh - 0.06) * {b}"] for a, b in ((0.5, 0), (0.5, 0.05), (0.26, 0.1), (0.66, 0.27), (0.3, 0.45), (0.46, 0.5), (0.3, 0.55), (0.66, 0.73), (0.26, 0.9), (0.5, 0.95), (0.5, 1))], ["bx", 0.1, 0], "stone", NEAR, let=dict(bx="-len / 2 + span * floor(i / nb) + pier / 2 + (span - pier) * (i % nb + 0.5) / nb"), count="figure == 1 ? spans * nb : 0"),
     box("fat * 0.7", "bh / 2 - 0.02", "fat * 0.7", ["-len / 2 + span * floor(i / 2 / nb) + pier / 2 + (span - pier) * (floor(i / 2) % nb + 0.5) / nb", "0.1 + (i % 2 == 0 ? 0.02 : bh / 2)", 0], "stone", NEAR, count="figure == 2 ? spans * nb * 2 : 0", turn=["i % 2 == 0 ? 0 : 180", 0, 0], taper=0.45, round=0.004), box("fat * 0.72", 0.03, "fat * 0.72", ["-len / 2 + span * floor(i / 2 / nb) + pier / 2 + (span - pier) * (floor(i / 2) % nb + 0.5) / nb", "0.1 + (i % 2 == 0 ? 0 : bh - 0.03)", 0], "stone", NEAR, count="spans * nb * 2", hide="top bottom"),
     cyl("fat * 0.42", "bh", ["-len / 2 + span * floor(i / nb) + pier / 2 + (span - pier) * (i % nb + 0.5) / nb", 0.1, 0], "stone", [1, 1], count="spans * nb", top="fat * 0.2", hide="top bottom"), box("(span - pier) * 0.98", "bh", "fat * 0.35", ["-len / 2 + span * (i + 0.5)", 0.1, 0], "stone", FAR, count="spans", hide="left right top bottom")],
    dict(**SPANS, bh="h - 0.225", nb="max(1, min(floor(150 / spans), round((span - pier) / (fat + 0.085))))"), corner=cp, end=ep, loose=True, facts=[fact("balusters", "Balaústres", "Balusters", "spans * nb"), gap_fact("(span - pier) / nb - fat")])

b, bc = body("t", 0, "low", "front", "back", top=0.004)
c, cc = cope("t / 2 + 0.03", "low", 0.05, "stone")
par = recipe("parapet_guard", "Parapet with rail", NBR + "; parapet of 60 to 90 cm with a bar up to 1.10 m", ["len", "h", "t + 0.06"], [H(1.1, 0.9, 1.6), length("wall_h", "Altura da mureta", "Wall height", 0.8, 0.3, 1.5, step=0.05), length("t", "Espessura", "Thickness", 0.15, 0.1, 0.3), BAY(1.2, 0.6, 2), count("rails", "Barras", "Rails", 1, 1, 3), FACE("front", "Lado de fora", "Outside", "wall_render"), FACE("back", "Lado de dentro", "Inside", "wall_render"), STONE("granite_grey"), METAL("steel_brushed", "Barra", "Rail")],
    [b, c, tube(0.021, [["-len / 2", 0, 0], ["len / 2", 0, 0]], [0, "h - 0.021 - (h - low - 0.071) * i / rails", 0], "metal", ALL, count="rails"), cyl(0.012, "h - low - 0.071", ["-len / 2 + span * (i + 0.5)", "low + 0.05", 0], "metal", MID, count="spans"), cyl(0.035, 0.008, ["-len / 2 + span * (i + 0.5)", "low + 0.05", 0], "metal", NEAR, count="spans")], dict(**SPANS, low="min(wall_h, h - 0.12)"),
    corner=[bc, cc, ball(0.021, [0, "h - 0.021 - (h - low - 0.071) * i / rails", 0], "metal", MID, count="rails")], end=[box(0.004, "low", "t", [-0.002, 0, 0], "front", ALL, joined=True), ball(0.021, [0, "h - 0.021 - (h - low - 0.071) * i / rails", 0], "metal", MID, count="rails")], over=0.03, facts=[posts_fact])

sp, cp, ep = posted(lambda x, c, t: box("pier", "h - 0.06", "pier", [x, 0, 0], "front", ALL, count=c, turn=t, joined=True), lambda x, c, t: box("pier + 0.05", 0.06, "pier + 0.05", [x, "h - 0.06", 0], "stone", ALL, count=c, turn=t, round=0.008), back="pier / 2")
mas = recipe("masonry_guard", "Masonry guard", NBR + "; stub pillar every 2 m at most, half-brick wall (12 to 15 cm)", ["len", "h", "max(pier, t) + 0.06"], [H(1.1, 0.8, 1.6), BAY(1.8, 1, 2.6), length("t", "Espessura da parede", "Wall thickness", 0.14, 0.09, 0.25), length("pier", "Largura do pilarete", "Pier width", 0.24, 0.15, 0.45), choice("style", "Fechamento", "Infill", "slots", ("solid", "Fechado", "Solid"), ("slots", "Frestas em pé", "Upright slots"), ("holes", "Tijolo vazado", "Open brickwork")), FACE("front", "Material", "Material", "brick_red"), STONE()],
    [sp, box("span - pier", "style == 0 ? h - 0.05 : 0.28", "t", ["-len / 2 + span * (i + 0.5)", 0, 0], "front", ALL, count="spans", hide="left right", joined=True), box("span - pier", 0.12, "t", ["-len / 2 + span * (i + 0.5)", "h - 0.17", 0], "front", ALL, count="style > 0 ? spans : 0", hide="left right", joined=True), box("span - pier", 0.05, "t + 0.06", ["-len / 2 + span * (i + 0.5)", "h - 0.05", 0], "stone", ALL, count="spans", round=0.008, hide="left right"),
     box("(span - pier) / nb - 0.08", "h - 0.45", "t - 0.02", ["-len / 2 + span * floor(i / nb) + pier / 2 + (span - pier) * (i % nb + 0.5) / nb", 0.28, 0], "front", ALL, count="style == 1 ? spans * nb : 0", hide="top bottom", joined=True),
     box(0.14, "(h - 0.45) / nr", "t - 0.01", ["-len / 2 + span * bay_i + pier / 2 + (span - pier) * (c + (r % 2) * 0.5 + 0.25) / nh", "0.28 + (h - 0.45) / nr * r", 0], "front", MID, let=dict(bay_i="floor(i / (nh * nr))", q="i % (nh * nr)", c="q % nh", r="floor(q / nh)"), count="style == 2 ? min(480, spans * nh * nr) : 0", joined=True),
     # from far the open brickwork is upright strips, as solid as the bricks are
     box("0.14 * nh / nu", "h - 0.45", "t - 0.02", ["-len / 2 + span * floor(i / nu) + pier / 2 + (span - pier) * (i % nu + 0.5) / nu", 0.28, 0], "front", FAR, count="style == 2 ? spans * nu : 0", hide="top bottom", joined=True)],
    dict(**SPANS, nb="max(1, round((span - pier) / 0.26))", nr="max(2, round((h - 0.45) / 0.075))", nh="max(2, min(floor(480 / spans / nr), round((span - pier) / 0.22)))", nu="min(nh, floor(40 / spans))"), corner=cp, end=ep, loose=True, facts=[fact("piers", "Pilaretes", "Piers", "spans + 1")])

hand = recipe("wall_handrail", "Wall handrail", "ABNT NBR 9050: handrail of 3 to 4.5 cm in diameter, at 92 and 70 cm above the floor, 4 cm away from the wall, extended by 30 cm and with its end turned to the wall", ["len", "h", "0.085"], [H(0.92, 0.6, 1.1), count("rails", "Barras", "Rails", 1, 1, 2), length("thick", "Diâmetro", "Diameter", 0.04, 0.03, 0.05, step=0.001), BAY(0.9, 0.5, 1.4), choice("form", "Seção", "Section", "round", ("round", "Redonda", "Round"), ("square", "Quadrada", "Square"), ("moulded", "Boleada", "Rounded flat")), stuff("wood", "Corrimão", "Handrail", "oak_natural", "wood metal paint"), METAL("steel_brushed", "Suportes", "Brackets")],
    [tube("thick / 2", [["-len / 2", 0, 0], ["len / 2", 0, 0]], [0, "yr", "zc"], "wood", ALL, count="rails", when="form == 0", let=dict(yr="h - thick / 2 - 0.22 * i")), box("len", "thick", "form == 1 ? thick : thick * 1.05", [0, "h - thick - 0.22 * i", "zc"], "wood", ALL, count="rails", when="form > 0", round="form == 1 ? 0.003 : 0.014", hide="left right"),
     tube(0.007, [[0, 0, -0.04], [0, 0, "zc"], [0, 0.03, "zc"]], ["-len / 2 + span * (floor(i / rails) + 0.5)", "h - thick - 0.03 - 0.22 * (i % rails)", 0], "metal", MID, count="spans * rails", bend=0.02), cyl(0.03, 0.006, ["-len / 2 + span * (floor(i / rails) + 0.5)", "h - thick - 0.033 - 0.22 * (i % rails)", -0.0395], "metal", NEAR, count="spans * rails", turn=[90, 0, 0])],
    dict(**SPANS, zc="0.0425 - thick / 2 - 0.001"), corner=[part("tube", "wood", ALL, [0, "h - thick / 2 - 0.22 * i", 0], path=[[-0.001, 0, "zc"], ["zc * tan(turn / 2)", 0, "zc"], ["zc * sin(turn) + 0.001 * cos(turn)", 0, "zc * cos(turn) - 0.001 * sin(turn)"]], radius="thick / 2", count="rails", when="abs(turn) > 0.5")], end=[tube("thick / 2", [[0, 0, "zc"], [0.05, 0, "zc"], [0.05, 0, -0.042]], [0, "h - thick / 2 - 0.22 * i", 0], "wood", MID, count="rails", bend=0.03)], against="wall", loose=True, over=0.03, facts=[fact("brackets", "Suportes", "Brackets", "spans * rails")])


if __name__ == "__main__":
    sys.modules["runs"] = sys.modules["__main__"]
    import runs2

    save(bars_g, glass_g, cable, wood_g, balust, par, mas, hand, *runs2.FENCES)
