"""city.telecom: towers and masts with their aerials, earth stations, and the boxes at street level.
Usage: python3 tools/families/telecom.py"""
from power import *

M = "Medidas de mercado: "
W = lambda d, lo, hi, pt="Largura", en="Width", axis="x", **k: length("w", pt, en, d, lo, hi, axis, **k)
D = lambda d, lo, hi, pt="Profundidade", en="Depth", **k: length("d", pt, en, d, lo, hi, "z", **k)
H = lambda d, lo, hi, pt="Altura", en="Height", **k: length("h", pt, en, d, lo, hi, "y", **k)
STEEL = lambda d="galvanised", pt="Aço", en="Steel", id="metal", when=None: stuff(id, pt, en, d, "metal paint", when)
STONE = lambda d="concrete_fair", pt="Concreto", en="Concrete", when=None: stuff("stone", pt, en, d, "stone wall", when)
PANEL = lambda d="plastic_white": stuff("panel", "Antenas", "Aerials", d, "plastic paint")
AIR = switch("paint_on", "Pintura laranja e branca", "Orange and white bands", True)
BANDS = ["metal", "signal_orange", "alu_white"]
go = lambda id, *parts: [{**p, "moves": id} for p in flat_list(list(parts))]
ANGLE = lambda r, a, y, x="0", z="0": round_at(r, a, y, x, z)


# ------------------------------------------------------------------ what hangs on a tower
def sectors(levels, per, y, r, reach="1.0", tall="1.9", m="panel", when=None):
    """Panel aerials in three sectors: `levels` rings, `per` aerials to a sector. y: a ring's middle, in terms of l; r: how far out."""
    own = dict(l=f"floor(i / (3 * ({per})))", s=f"floor(i / ({per})) % 3", q=f"i % ({per})", a="120 * s", u=f"(q - (({per}) - 1) / 2) * min(0.75, 2 * ({reach}) / max(1, ({per})))", rr=r, yy=y)
    put = lambda out, side="0": [f"(rr + {out}) * sin(a) + (u + {side}) * cos(a)", "yy", f"(rr + {out}) * cos(a) - (u + {side}) * sin(a)"]
    n_ = f"3 * ({levels}) * ({per})"
    at = lambda out, low, side="0": [put(out, side)[0], v("yy", low), put(out, side)[2]]
    kw = dict(let=own, count=n_, when=when)
    face = [0, "a", 0]
    return [box(0.3, tall, 0.13, at(0.2, f"-({tall}) / 2"), m, ALL, turn=[2, "a", 0], round=0.02, **kw), cyl(0.032, f"({tall}) + 0.3", at(0, f"-({tall}) / 2 - 0.15"), "galvanised", MID, **kw), box(0.2, 0.05, 0.2, at(0.09, f"({tall}) * 0.36"), "galvanised", NEAR, turn=face, **kw), box(0.2, 0.05, 0.2, at(0.09, f"-({tall}) * 0.4"), "galvanised", NEAR, turn=face, **kw), box(0.26, 0.42, 0.13, at(-0.12, f"-({tall}) * 0.3"), "plastic_grey", NEAR, turn=face, round=0.005, **kw)]


def platform(levels, y, r, inner, m="metal", when=None, floor_=True):
    """A three-sided gallery round a tower: beams, grating, a guard rail outside it. y in terms of l."""
    own = lambda many: dict(l=f"floor(i / {many})", q=f"i % {many}", s="q % 3", a="120 * s", rr=r, yy=y)
    side = "(rr * 2 * 1.732 * 0.72)"
    mid = lambda k: [f"({k}) * sin(a)", "yy", f"({k}) * cos(a)"]
    kw = lambda many: dict(let=own(many), count=f"{many} * ({levels})", when=when)
    out = [box(side, 0.1, 0.1, [mid("rr")[0], v("yy", -0.1), mid("rr")[2]], m, ALL, turn=[0, "a", 0], **kw(3)), box(0.09, 0.09, f"rr - ({inner}) * 0.6", [mid(f"(rr + ({inner}) * 0.6) / 2")[0], v("yy", -0.19), mid(f"(rr + ({inner}) * 0.6) / 2")[2]], m, MID, turn=[0, "a", 0], **kw(3)), box(side, 0.05, 0.05, [mid("rr")[0], v("yy", "q < 3 ? 1.05 : 0.55"), mid("rr")[2]], m, MID, turn=[0, "a", 0], **kw(6)), bar(0.025, [[f"-{side} / 2 + 0.03", 0, 0], [f"-{side} / 2 + 0.03", 1.05, 0]], mid("rr"), m, NEAR, turn=[0, "a", 0], **kw(3)), bar(0.025, [[f"{side} / 2 - 0.03", 0, 0], [f"{side} / 2 - 0.03", 1.05, 0]], mid("rr"), m, NEAR, turn=[0, "a", 0], **kw(3))]
    if floor_:
        tri = [[f"({r}) * {math.sin(math.radians(k)):.4f} * 1.24", f"-({r}) * {math.cos(math.radians(k)):.4f} * 1.24"] for k in (-36, 36, 84, 156, 204, 276)]
        out.append(upright(tri, 0.03, [0, y.replace("l", "i"), 0], "steel_tread", ALL, count=levels, when=when))
    return out


def dish(r, y, a, off, count="1", m="panel", when=None, let=None):
    """A microwave dish: its drum, its cloth front, the bracket. a: where it looks; off: how far its back stands from the axis."""
    own = let or {}
    p = lambda k: [f"({off} + {k}) * sin({a})", f"({y})", f"({off} + {k}) * cos({a})"]
    t = [90, a, 0]
    c = lambda rad, long, k, mm, lv, **q: cyl(rad, long, [p(k)[0], v(y, f"-({long}) / 2"), p(k)[2]], mm, lv, turn=t, let=own, count=count, when=when, **q)
    return [c(r, f"({r}) * 0.55", f"({r}) * 0.5 + 0.12", m, ALL, round=0.01), c(f"({r}) * 0.96", 0.03, f"({r}) * 0.775 + 0.13", "plastic_grey", MID), c(f"({r}) * 0.3", f"({r}) * 0.3 + 0.1", f"({r}) * 0.15 + 0.06", "galvanised", MID)]


def cabinet_at(x, z, w=0.8, d=0.7, h=1.7, yaw=0, when=None):
    """A radio cabinet on its plinth: door with its vents and handle, a fan on the side."""
    q = [box(w + 0.16, 0.14, d + 0.16, [x, 0, z], "stone", MID, round=0.015), box(w, h, d, [x, 0.14, z], "panel", ALL, round=0.02), box(w + 0.05, 0.05, d + 0.05, [x, h + 0.14, z], "panel", MID, round=0.015), box(w - 0.08, h - 0.14, 0.02, [x, 0.21, v(z, d / 2 + 0.008)], "panel", NEAR, round=0.005), box(w * 0.6, 0.014, 0.012, [x, f"{0.36} + 0.04 * i", v(z, d / 2 + 0.02)], "graphite", NEAR, count=6), box(0.03, 0.2, 0.03, [v(x, w / 2 - 0.12), 1.0, v(z, d / 2 + 0.03)], "steel", NEAR, round=0.005)]
    return on(when, q) if when else q


def cable_run(y0, y1, x, z, m="rubber", rungs="metal"):
    """The feeders: five black cables side by side on a ladder rack."""
    return [box(0.03, f"({y1}) - ({y0})", 0.03, [f"{v(x)} + (i - 2) * 0.055", y0, z], m, MID, count=5, hide="top bottom"), box(0.34, 0.03, 0.03, [x, f"({y0}) + 0.6 + (({y1}) - ({y0}) - 0.8) * i / max(1, round((({y1}) - ({y0})) / 3))", v(z, -0.03)], rungs, NEAR, count=f"max(1, round((({y1}) - ({y0})) / 3)) + 1")]


PLATS = lambda d=2, hi=3: count("plats", "Plataformas", "Platforms", d, 1, hi)
PER = lambda d=3: count("per", "Antenas em cada setor", "Aerials to a sector", d, 1, 4)
DISHES = lambda d=2, when=None: count("dishes", "Parabólicas de micro-ondas", "Microwave dishes", d, 0, 4, when=when)

# ------------------------------------------------------------------ the lattice tower
PY = "(h - 1.9 - 4.4 * l)"
HALF = lambda y: f"lerp(hb, ht, clamp((({y}) - 0.4) / (h - 1.4), 0, 1))"
cell = recipe("cell_tower", "Lattice cell tower", M + "torre autoportante treliçada de 30 a 80 m, base de 3,50 a 9,00 m e topo de 1,00 a 1,40 m, três setores com 2 a 4 antenas de painel de 1,40 a 2,60 m, parabólicas de 60 cm a 1,20 m; NR 35: escada com gaiola; pintura laranja e branca e luz de obstáculo de sinalização aérea", ["max(w + 0.9, 5.4)", "h + 2.1", "max(w + 0.9, 5.4)"],
    [H(36, 20, 80), W(5, 3, 10, "Abertura da base", "Base width", "r"), PLATS(), PER(), DISHES(), switch("site", "Gabinetes ao pé", "Cabinets at the foot", True), AIR, BEACON, STEEL(), PANEL(), STONE()],
    [box(0.9, 0.45, 0.9, [f"{sx} * hb", 0, f"{sz} * hb"], "stone", ALL, count=4, round=0.03), box(0.42, 0.03, 0.42, [f"{sx} * hb", 0.45, f"{sz} * hb"], "galvanised", NEAR, count=4), lattice("np", 0.45, "h - 1.0", "hb", "ht", 0.075, 0.13, m=BANDS, pick="paint_on ? 1 + k % 2 : 0"), box("2 * ht + 0.2", 0.06, "2 * ht + 0.2", [0, "h - 1.03", 0], "metal", ALL),
     platform("plats", PY + " - 0.95", "rp", "ht"), sectors("plats", "per", PY + " + 0.2", "rp", "rp * 1.1"), dish("0.45 + 0.12 * (i % 2)", "h * 0.6 - 2.6 * i", "90 * i + 30", HALF("h * 0.6 - 2.6 * i") + " + 0.1", "dishes"),
     *[bar(0.022, [[s * 0.2, "0.45", HALF("0.45") + " + 0.16"], [s * 0.2, "h - 1.0", "ht + 0.16"]], [0, 0, 0], "metal", MID) for s in (-1, 1)], box(0.4, 0.024, 0.024, [0, "yr_", HALF("yr_") + " + 0.16"], "metal", NEAR, let=dict(yr_="0.8 + (h - 2) * i / nr"), count="nr", hide="left right"), *[tube(0.02, [[a, 0, b] for a, b in HALF_CAGE], [0, "yr_", HALF("yr_") + " + 0.16"], "metal", NEAR, let=dict(yr_="2.6 + (h - 3.8) * i / nc"), count="nc + 1", section="square")], *[bar(0.012, [[a, 2.5, HALF("2.5") + f" + {b + 0.16}"], [a, "h - 1.2", f"ht + {b + 0.16}"]], [0, 0, 0], "metal", NEAR) for a, b in HALF_CAGE[1:5]],
     *[bar(0.014, [[f"-0.32 + {0.05 * k}", 0.7, "-" + HALF("0.7")], [f"-0.32 + {0.05 * k}", "h - 1.6", "-ht"]], [0, 0, "-0.06"], "rubber", MID if k in (0, 4) else NEAR) for k in range(5)], tube(0.02, [[0, "h - 1.0", 0], [0, "h + 1.75", 0]], ["ht * 0.6", 0, "ht * 0.6"], "galvanised", MID), tube(0.03, [[0, "h - 1.0", 0], [0, "h + 0.6", 0]], ["-ht * 0.6", 0, "-ht * 0.6"], "panel", MID), lamp_red([0, "h - 0.97", 0]),
     on("site", [cabinet_at("-0.55", "0.0"), cabinet_at("0.5", "0.0"), box(2.4, 0.06, 0.3, [0, 2.15, "-hb / 2 - 0.1"], "galvanised", MID), bar(0.03, [["(i - 0.5) * 2.2", 0, 0], ["(i - 0.5) * 2.2", 2.16, 0]], [0, 0, "-hb / 2 - 0.1"], "galvanised", MID, count=2)])],
    dict(hb="w / 2", ht="0.55", np="clamp(round(h / 3.6), 5, 13)", rp="1.55", nr="min(90, floor((h - 2) / 0.36))", nc="min(40, max(2, round((h - 3.8) / 1.5)))"), lights=[red_light([0, "h - 0.7", 0])], over=0.35, loose=True, clear=dict(front=1), facts=[fact("sections", "Seções da treliça", "Lattice sections", "np"), fact("aerials", "Antenas de painel", "Panel aerials", "3 * plats * per")])

# ------------------------------------------------------------------ the monopole
RAD = lambda y: f"lerp(w / 2, 0.24, (({y}) - 0.6) / (h - 0.6))"
mono = recipe("monopole", "Monopole", M + "poste metálico cônico de 15 a 50 m em seções de 6 a 12 m flangeadas, 70 cm a 1,60 m de diâmetro na base e 45 a 50 cm no topo, chumbadores M36 a M64, degraus removíveis a cada 40 cm, plataforma triangular ou antenas encostadas", ["max(ps_ ? 4.7 : 2.2, w + 1.3)", "h + 2.0", "max(ps_ ? 4.7 : 2.2, w + 1.3)"],
    [H(28, 14, 50), W(1.1, 0.7, 1.8, "Diâmetro na base", "Base diameter", "r"), choice("head", "Topo", "Head", "plat", ("plat", "Plataformas", "Platforms"), ("slim", "Antenas encostadas", "Slim ring"), ("cover", "Cilindro que esconde", "Hidden in a drum")), PLATS(1), PER(3), DISHES(1, "head != 2"), BEACON, STEEL(), PANEL(), STONE()],
    [box("w + 1.3", 0.45, "w + 1.3", [0, 0, 0], "stone", ALL, round=0.03), cyl("w / 2 + 0.2", 0.06, [0, 0.45, 0], "metal", ALL), bolts("w / 2 + 0.11", 12, [0, 0.56, 0], "y", 0.12, size=0.055), box(0.03, 0.28, 0.14, ANGLE("w / 2 + 0.05", "i * 45", 0.5), "metal", NEAR, count=8, turn=[0, "i * 45", 0]),
     cyl(RAD("0.6 + (h - 0.6) / ns * i"), "(h - 0.6) / ns", [0, "0.51 + (h - 0.51) / ns * i", 0], "metal", ALL, count="ns", top=RAD("0.6 + (h - 0.6) / ns * (i + 1)")), disc(RAD("0.6 + (h - 0.6) / ns * (i + 1)") + " + 0.09", 0.09, [0, "0.51 + (h - 0.51) / ns * (i + 1)", 0], "y", "metal", MID, count="ns - 1"),
     box(0.05, "1.0", 0.36, [0, 0.95, "w / 2 - 0.13"], "metal", MID, round=0.01), box(0.17, 0.018, 0.018, ["(i % 2 == 0 ? -1 : 1) * (rs_ + 0.06)", "yr_", "0"], "steel", NEAR, let=dict(yr_="3 + 0.4 * i", rs_=RAD("3 + 0.4 * i")), count="min(90, floor((h - 4) / 0.4))"),
     on("head == 0", [platform("plats", PY + " - 0.95", "1.45", "0.5"), sectors("plats", "per", PY + " + 0.2", "1.45", "1.5")]), on("head == 1", [sectors("plats", "min(per, 2)", PY + " + 0.4", "0.5", "0.42"), hoop("0.42", 0.03, [0, "h - 1.9 - 4.4 * floor(i / 2) + (i % 2 == 0 ? -0.3 : 1.0)", 0], "galvanised", MID, count="2 * plats", up=0.05)]),
     on("head == 2", [cyl(0.62, "min(2.6 * plats + 0.4, h - 6)", [0, "h - min(2.6 * plats + 0.4, h - 6)", 0], "panel", ALL, round=0.05), cyl(0.635, 0.04, [0, "h - 2.6 * i - 0.06", 0], "plastic_grey", NEAR, count="plats + 1"), cyl(0.3, 0.3, [0, "h - min(2.6 * plats + 0.4, h - 6) - 0.28", 0], "metal", MID, top=0.6)]),
     dish("0.45 + 0.1 * (i % 2)", "h - 4.6 - 4.4 * (plats - 1) - 1.6 * i", "140 * i + 40", "0.3", "head == 2 ? 0 : dishes"), tube(0.018, [[0, "h - 0.05", 0], [0, "h + 1.9", 0]], [0.12, 0, 0], "galvanised", MID), lamp_red([-0.06, "h", 0])],
    dict(ns="clamp(round(h / 8), 2, 6)", ps_="head == 0"), lights=[red_light([0, "h + 0.3", 0])], over=0.4, loose=True, facts=[fact("sections", "Seções", "Sections", "ns"), fact("aerials", "Antenas de painel", "Panel aerials", "head == 1 ? 3 * plats * min(per, 2) : 3 * plats * per")])

def ngon(n, r, start=0.0):
    return [[f"({r}) * {math.cos(math.radians(start + a * 360 / n)):.5f}", f"({r}) * {math.sin(math.radians(start + a * 360 / n)):.5f}"] for a in range(n)]


# ------------------------------------------------------------------ the guyed mast of a radio station
GUY = dict(k="floor(i / 4)", a="90 * (i % 4) + 45", yg="1.2 + (h - 3) * (k + 1) / ng", ra="span * (k < ng / 2 ? 0.62 : 1)")
radio = recipe("radio_mast", "Guyed radio mast", M + "torre estaiada de 30 a 120 m em seções de 6 m com 35 a 90 cm de lado, apoiada em uma rótula e um isolador de porcelana, estais de aço a cada 10 a 20 m presos em blocos a 35 a 80% da altura; casa de sintonia ao lado", ["2 * span * 0.7071 + 1.4", "h + 0.5", "2 * span * 0.7071 + 1.4"],
    [H(48, 24, 120), length("reach", "Distância das âncoras", "Anchor distance", 20, 10, 70, "r", at=["reach * 0.7071", "0.5", "0"]), length("side", "Lado da treliça", "Lattice side", 0.6, 0.35, 0.95), count("levels", "Níveis de estais", "Guy levels", 3, 2, 6), switch("hut", "Casa de sintonia e cerca", "Tuning hut and fence", True), AIR, BEACON, STEEL(), STONE()],
    [box(1.5, 0.5, 1.5, [0, 0, 0], "stone", ALL, round=0.03), cyl(0.2, 0.05, [0, 0.5, 0], "galvanised", MID), lathe([[0.15, 0], [0.11, 0.06], [0.16, 0.12], [0.11, 0.18], [0.16, 0.24], [0.11, 0.3], [0.15, 0.36], [0, 0.36]], [0, 0.55, 0], "ceramic_brown", MID), cyl(0.09, 0.06, [0, 0.91, 0], "galvanised", MID),
     # the lattice: a foot that opens, then bays all alike
     strut(dict(x1="0", y1="0.96", z1="0", x2=f"{sx} * side / 2", y2="1.7", z2=f"{sz} * side / 2"), 4, 0.05, "metal", ALL, thick=0.05, **POST), box("bt_", "(h - 1.7) / nb", "bt_", [f"(i % 2 == 0 ? -1 : 1) * side / 2", "1.7 + (h - 1.7) / nb * floor(i / 4)", "(i % 4 < 2 ? -1 : 1) * side / 2"], BANDS, ALL, count="4 * nb", pick="paint_on ? 1 + floor(i / 4) % 2 : 0", hide="top bottom"),
     strut(dict(x1="s_ * u * c + v_ * e", y1="1.7 + pb * k", z1="v_ * c - s_ * u * e", x2="-s_ * u * c + v_ * e", y2="1.7 + pb * (k + 1)", z2="v_ * c + s_ * u * e"), "4 * np", 0.03, BANDS, MID, thick=0.03, let=dict(k="floor(i / 4)", f="i % 4", s_="k % 2 == 0 ? 1 : -1", c="cos(f * 90)", e="sin(f * 90)", u="side / 2", v_="side / 2"), pick="paint_on ? 1 + floor(k * nb / np) % 2 : 0", hide="top bottom"),
     box("side", 0.04, "side", [0, "1.7 + (h - 1.7) / nb * i - 0.02", 0], "metal", NEAR, count="nb + 1"), bar(0.02, [[0, 1.6, 0], [0, "h - 0.1", 0]], ["side / 2 - 0.06", 0, 0], "rubber", MID),
     # guys with their insulators, anchors with turnbuckles
     bar(0.014, [["side / 2 * 1.414 * sin(a)", "yg", "side / 2 * 1.414 * cos(a)"], ["ra * sin(a)", "0.75", "ra * cos(a)"]], [0, 0, 0], "steel", ALL, let=GUY, count="4 * ng"), box(0.09, 0.26, 0.09, ["lerp(side / 2 * 1.414, ra, t_) * sin(a)", "lerp(yg, 0.75, t_) - 0.13", "lerp(side / 2 * 1.414, ra, t_) * cos(a)"], "ceramic_brown", NEAR, let=dict({**GUY, "k": "floor(i / 4) % ng"}, t_="0.12 + 0.3 * floor(i / 4 / ng)"), count="8 * ng", turn=["atan2(ra, yg)", "a", 0]), box(0.5, 0.06, 0.06, ["side / 2 * 1.25 * sin(a)", "yg - 0.03", "side / 2 * 1.25 * cos(a)"], "galvanised", NEAR, let=GUY, count="4 * ng", turn=[0, "a + 90", 0]),
     box(0.9, 0.5, 0.9, ["ra * sin(a)", 0, "ra * cos(a)"], "stone", ALL, let=dict(a="90 * (i % 4) + 45", ra="span * (i < 4 ? 1 : 0.62)"), count=8, turn=[0, "90 * (i % 4) + 45", 0], round=0.03), box(0.05, 0.32, 0.26, ["ra * sin(a)", 0.49, "ra * cos(a)"], "galvanised", MID, let=dict(a="90 * (i % 4) + 45", ra="span * (i < 4 ? 1 : 0.62)"), count=8, turn=[0, "90 * (i % 4) + 45", 0], round=0.005),
     lamp_red([0, "h", 0]), cyl(0.06, 0.18, [f"{sg} * side / 2", "1.7 + (h - 1.7) * 0.5", f"{sg} * side / 2"], "led_red", MID, count=2, when="lit", round=0.02),
     on("hut", [box(2.6, 0.12, 2.2, [3.6, 0, 0], "stone", ALL, round=0.02), box(2.2, 2.3, 1.8, [3.6, 0.12, 0], "wall_white", ALL), box(2.6, 0.12, 2.2, [3.6, 2.42, 0], "stone", ALL, round=0.02), box(0.8, 2.0, 0.05, [3.3, 0.14, 0.915], "lacquer_graphite", MID, round=0.006), box(0.5, 0.35, 0.05, [4.2, 1.7, 0.91], "graphite", MID), box(0.44, 0.02, 0.06, [4.2, "1.74 + 0.07 * i", 0.915], "alu_white", NEAR, count=4), box(0.03, 0.16, 0.05, [3.6, 1.1, 0.95], "steel", NEAR), warning([3.3, 1.55, 0.945], 0.28), tube(0.03, [[2.5, 1.9, 0], [1.2, 1.7, 0], ["side / 2", 1.8, 0]], [0, 0, 0], "copper", MID), rod(0.09, 0.3, [2.42, 1.9, 0], "x", "ceramic_brown", MID, top=0.05),
                box(0.07, 1.8, 0.07, ["-1.9 + 3.8 * (i % 3) / 2", 0, "(i < 3 ? -1 : 1) * 1.7"], "galvanised", MID, count=6), *[box(3.8, 1.5, 0.012, [0, 0.2, z], "screen_mesh", ALL) for z in (-1.7, 1.7)], *[box(0.012, 1.5, 3.4, [-1.9, 0.2, 0], "screen_mesh", ALL)], box(3.8, 0.04, 0.04, [0, 1.72, f"{sg} * 1.7"], "galvanised", MID, count=2)])],
    dict(span="reach", ng="levels", nb="max(5, 2 * round((h - 1.7) / 13) + 1)", np="clamp(round((h - 1.7) / (side * 1.5)), 12, 70)", pb="(h - 1.7) / np", bt_="0.055"), lights=[red_light([0, "h + 0.3", 0])], over=0.1, loose=True, facts=[fact("guys", "Estais", "Guy ropes", "4 * ng")])

# ------------------------------------------------------------------ the great television tower: a concrete needle, its pod, its mast
PODY = "(h * 0.6)"
tv = recipe("tv_tower", "Television tower", M + "torre de concreto de 80 a 260 m, fuste de 8 a 16 m na base afinando para 5 a 8 m, cápsula com mirante e restaurante giratório a 55 a 65% da altura, mastro metálico de antenas em faixas laranja e branca no terço de cima", ["w * 2.1", "h", "w * 2.1"],
    [H(130, 70, 260), W(11, 7, 18, "Diâmetro do fuste na base", "Shaft diameter at the foot", "r"), length("pod", "Diâmetro da cápsula", "Pod diameter", 21, 14, 36, step=0.5), count("floors", "Andares da cápsula", "Pod floors", 3, 2, 5), BEACON, STONE("concrete_fair", "Concreto", "Concrete"), stuff("trim", "Cápsula", "Pod", "alu_white", "metal paint"), stuff("glass", "Vidros", "Glazing", "glass_blue", "glass")],
    [# the foot: a ring building and four buttresses
     cyl("w * 1.05", 0.5, [0, 0, 0], "stone", ALL, round=0.05), cyl("w * 0.92", 3.4, [0, 0.5, 0], "machine_glass", ALL), cyl("w", 0.6, [0, 3.9, 0], "trim", ALL, round=0.05), box(0.16, 3.4, 0.3, ANGLE("w * 0.92", "i * 15", 0.5), "trim", MID, count=24, turn=[0, "i * 15", 0], hide="top bottom"), *[prism("w * 0.09", [["w * 0.3", 0], ["w * 0.98", 0], ["w * 0.62", "h * 0.09"], ["w * 0.3", "h * 0.2"]], [0, 4.4, 0], "stone", ALL, turn=[0, q, 0]) for q in (45, 135, 225, 315)], box(3, 2.6, 0.5, [0, 0.5, "w * 0.92"], "graphite", MID), box(3.6, 0.25, 2, [0, 3.15, "w * 0.92 + 0.7"], "trim", MID, round=0.02),
     lathe([["w / 2", 0], ["w * 0.4", "h * 0.12"], ["w * 0.33", "h * 0.3"], ["w * 0.29", PODY], ["w * 0.29", f"{PODY} + hp + 2"], [0, f"{PODY} + hp + 2"]], [0, 0.4, 0], "stone", ALL), box(0.9, 1.5, 0.5, ANGLE("lerp(w * 0.4, w * 0.3, i / nw) - 0.1", 0, "h * 0.12 + (h * 0.46) * i / nw"), "machine_glass", MID, count="nw + 1"), hoop("lerp(w * 0.4, w * 0.33, i / 3) + 0.02", 0.03, [0, "h * (0.12 + 0.18 * i / 3) + 0.4", 0], "concrete_dark", NEAR, count=4, up=0.08),
     # the pod: a bowl, floors of glass between white bands, a terrace with its guard, a drum of link dishes
     lathe([["w * 0.28", "-pod * 0.2"], ["w * 0.36", "-pod * 0.18"], ["pod * 0.46", "-0.8"], ["pod / 2", 0], ["pod / 2", 0.5], ["w * 0.2", 0.5]], [0, PODY, 0], "trim", ALL),
     go("spin", cyl("pod / 2 - 0.5 - 0.35 * i", "fh - 0.7", [0, f"{PODY} + 0.5 + fh * i", 0], "machine_glass", ALL, count="floors", top="pod / 2 - 0.3 - 0.35 * i"), box(0.12, "fh - 0.7", 0.14, ANGLE("pod / 2 - 0.38 - 0.35 * floor(i / nm_)", "(i % nm_) * 360 / nm_", f"{PODY} + 0.5 + fh * floor(i / nm_)"), "trim", MID, count="floors * nm_", turn=[0, "(i % nm_) * 360 / nm_", 0], hide="top bottom")),
     cyl("pod / 2 - 0.05 - 0.35 * i", 0.7, [0, f"{PODY} + 0.5 + fh * (i + 1) - 0.7", 0], "trim", ALL, count="floors", round=0.06), rail_ring("pod / 2 - 0.35 * floors - 0.1", f"{PODY} + hp", 28, m="trim", toe=False), cyl("w * 0.36", 3.2, [0, f"{PODY} + hp", 0], "stone", ALL), cyl("w * 0.42", 0.4, [0, f"{PODY} + hp + 3.2", 0], "trim", ALL, round=0.05), dish("0.9", f"{PODY} + hp + 1.7", "45 * i + 22", "w * 0.36", "8", m="alu_white"),
     # the mast: a cone of concrete, then steel in bands that shrink, slotted panels on its faces
     cyl("w * 0.2", "ym - (h * 0.6 + hp + 3.6)", [0, f"{PODY} + hp + 3.6", 0], "stone", ALL, top="w * 0.11"), cyl("mr * (1 - 0.7 * i / nk)", "(h - ym) / nk", [0, "ym + (h - ym) / nk * i", 0], ["signal_orange", "signal_white"], ALL, count="nk", top="mr * (1 - 0.7 * i / nk)", pick="i % 2"), disc("mr * (1 - 0.7 * i / nk) + 0.18", 0.14, [0, "ym + (h - ym) / nk * i", 0], "y", "galvanised", MID, count="nk"),
     box("mr * 0.9", "(h - ym) / nk * 0.34", 0.35, ANGLE("mr * (1 - 0.7 * k / nk) + 0.12", "q * 90", "ym + (h - ym) / nk * (k + 0.12 + 0.42 * floor(q / 4))"), "plastic_white", MID, let=dict(k="floor(i / 8)", q="i % 8"), count="8 * (nk - 2)", turn=[0, "q * 90", 0]), cyl(0.2, 0.5, [0, "h - 0.5", 0], "led_red", ALL, when="lit", round=0.05), cyl(0.12, 0.34, ANGLE("pod / 2 - 0.35 * floors - 0.3", "i * 90 + 45", f"{PODY} + hp + 1.08"), "led_red", MID, count=4, when="lit", round=0.03)],
    dict(fh="3.6", hp="0.5 + floors * fh", ym="max(h * 0.7, h * 0.6 + hp + 6)", nk="7", mr="w * 0.085", nw="min(12, max(4, round(h / 14)))", nm_="min(24, max(14, round(pod)))"),
    moving=[turning("spin", "Restaurante giratório", "Revolving restaurant", [0, 0, 0], open_=360, seconds=60, loop=True)], lights=[red_light([0, "h + 0.3", 0]), dict(at=[f"pod * 0.3 * sin(i * 90)", f"{PODY} + 2.5", f"pod * 0.3 * cos(i * 90)"], lumens=6000, kelvin=3500, count=4, when="lit")], over=1.2, loose=True, facts=[fact("deck", "Altura do mirante", "Observation deck height", f"{PODY} + hp", "m")])

# ------------------------------------------------------------------ the earth station
BOWL = [(0.05, 0.0), (0.3, 0.028), (0.55, 0.095), (0.8, 0.2), (1.0, 0.31)]  # a parabola, in radii
NOD = ["ti", 0, 0]


def N_(x, along, side="0", tall=None, middle=False):
    """A place on the dish's own axis, `along` from the elevation shaft, leaning with the tilt. `tall`: for shapes that turn about their middle, whose foot is there."""
    k = f"({along})" + (f" + ({tall}) / 2" if tall and not middle else "")
    return [x, f"yc + ({k}) * cos(ti)" + (f" - ({tall}) / 2" if tall else ""), f"({k}) * sin(ti)"]


def cabinet_low(x, z):
    """The controller of the drives, on a post beside the pedestal."""
    return [box(0.12, 1.0, 0.08, [x, 0.3, z], "metal", MID), box(0.55, 0.7, 0.26, [x, 0.9, v(z, 0.12)], "alu_white", ALL, round=0.015), box(0.49, 0.64, 0.012, [x, 0.93, v(z, 0.254)], "alu_white", NEAR, round=0.004), box(0.025, 0.1, 0.025, [v(x, 0.19), 1.2, v(z, 0.27)], "steel", NEAR), box(0.2, 0.12, 0.004, [v(x, -0.06), 1.38, v(z, 0.262)], "screen_dark", NEAR)]


earth = recipe("satellite_dish", "Earth station dish", M + "antena parabólica de 2,40 a 13 m, foco a 0,32 a 0,42 do diâmetro, refletor em gomos de alumínio com nervuras atrás, montagem de azimute e elevação com fuso, corneta sobre quatro braços, cubo de equipamentos atrás, base de concreto", ["w + 0.2", "yc + w * 0.52", "w * 1.02"],
    [length("w", "Diâmetro do refletor", "Reflector diameter", 4.6, 2.4, 13, "r", at=["w / 2", "yc", "0"]), angle("tilt", "Elevação", "Elevation", 48, 15, 80), switch("fence", "Grade de proteção", "Guard fence", True), BEACON, stuff("skin_", "Refletor", "Reflector", "alu_white", "paint metal"), STEEL("galvanised", "Montagem", "Mount"), STONE()],
    [upright(ngon(8, "w * 0.3 + 0.3", 22.5), 0.3, [0, 0, 0], "stone", ALL, round=0.02), cyl("pr * 1.35", 0.06, [0, 0.3, 0], "metal", MID), bolts("pr * 1.18", 12, [0, 0.38, 0], "y", 0.07, size=0.05), cyl("pr", "yc - w * 0.11 - 0.55", [0, 0.36, 0], "metal", ALL, top="pr * 0.8"), box(0.7, 1.5, 0.04, [0, 0.62, "pr * 0.9 + 0.02"], "lacquer_graphite", NEAR, round=0.01, when="pr > 0.42"),
     go("turn_", cyl("pr * 1.05", 0.18, [0, "yc - w * 0.11 - 0.19", 0], "metal", ALL), box("w * 0.03 + 0.03", "w * 0.12 + 0.2", "w * 0.13", [f"{sg} * (pr * 0.8 + w * 0.012)", "yc - w * 0.1", 0], "metal", ALL, count=2, round=0.006), rod("w * 0.02 + 0.02", "pr * 2.1 + w * 0.06", [0, "yc", 0], "x", "steel", MID)),
     # all that nods: hub, ribs, gores, feed; drawn looking up, turned with the shaft at y = yc
     go("nod", lathe([[f"w / 2 * {a}", f"w / 2 * {b}"] for a, b in BOWL] + [[f"w / 2 * {a}", f"w / 2 * {b} - 0.03 - w * 0.004"] for a, b in BOWL[::-1]] + [[f"w / 2 * {BOWL[0][0]}", 0]], N_(0, "off", 0), "skin_", ALL, turn=NOD), lathe([["w / 2 + 0.015", -0.03], ["w / 2 + 0.015", 0.03], ["w / 2 - 0.03", 0.03]], N_(0, "off + w * 0.155", 0), "skin_", MID, turn=NOD), cyl("w * 0.09", "w * 0.1", N_(0, "off - w * 0.05", 0, "w * 0.1"), "metal", ALL, turn=NOD), cyl("w * 0.12", "w * 0.06", N_(0, "off - w * 0.09", 0, "w * 0.06"), "metal", MID, turn=NOD),
        [bar("w * 0.004 + 0.008", [[f"w * 0.1 * {c:.4f}", "-w * 0.09", f"w * 0.1 * {s:.4f}"], [f"w * 0.3 * {c:.4f}", "w * 0.002", f"w * 0.3 * {s:.4f}"], [f"w * 0.47 * {c:.4f}", "w * 0.128", f"w * 0.47 * {s:.4f}"]], N_(0, "off", 0), "metal", MID, turn=NOD) for c, s in cuts(12)], lathe([["w * 0.3 - 0.02", 0], ["w * 0.3 + 0.02", 0], ["w * 0.3 + 0.02", 0.04], ["w * 0.3 - 0.02", 0.04], ["w * 0.3 - 0.02", 0]], N_(0, "off + w * 0.01", 0), "metal", NEAR, turn=NOD),
        [tube("w * 0.003 + 0.008", [[f"w * 0.4 * {c:.4f}", "w * 0.115", f"w * 0.4 * {s:.4f}"], [f"0.09 * {c:.4f}", "w * 0.36", f"0.09 * {s:.4f}"]], N_(0, "off", 0), "skin_", MID, turn=NOD) for c, s in ((0.7071, 0.7071), (-0.7071, 0.7071), (-0.7071, -0.7071), (0.7071, -0.7071))], cyl("w * 0.035 + 0.03", "w * 0.03", N_(0, "off + w * 0.35", 0, "w * 0.03"), "skin_", ALL, turn=NOD), lathe([["w * 0.032", 0], ["w * 0.045", "w * 0.13"], ["w * 0.035", "w * 0.13"], ["w * 0.02", 0.01]], N_(0, "off + 0.01", 0), "skin_", MID, turn=NOD), box("w * 0.15", "w * 0.09", "w * 0.15", N_(0, "off - w * 0.155", 0, "w * 0.09"), "skin_", ALL, turn=NOD, round=0.01), rod("w * 0.018 + 0.015", "pr * 1.6", N_(0, 0, 0), "x", "metal", MID), box("pr * 1.2", "off - w * 0.12", "w * 0.09", N_(0, "(off - w * 0.12) / 2 ", 0, "off - w * 0.12", True), "metal", ALL, turn=NOD)),
     *[tube(0.022, [[f"{0.35 * s} * pr", 0.5, "-pr * 0.9"], [f"{0.35 * s} * pr", "yc - w * 0.2 - 0.3", "-pr * 0.86"], [f"{0.35 * s} * pr", "yc - w * 0.12", "-pr * 0.4"]], [0, 0, 0], "rubber", NEAR, bend=0.08) for s in (-1, 1)], cabinet_low("w * 0.3 - 0.1", "-w * 0.16"),
     on("fence", [rail_ring("w * 0.44 + 0.1", "0.0", 16, m="metal", toe=False, gap=("0", "26"))]), go("nod", cyl(0.05, 0.12, N_(0, "off + w * 0.38", 0, "0.12"), "led_red", MID, when="lit", turn=NOD, round=0.02))],
    dict(pr="w * 0.055 + 0.12", yc="w * 0.42 + 1.0", off="w * 0.2", ti="90 - tilt"),
    moving=[dict(id="turn_", name=two("Azimute", "Azimuth"), kind="hinge", axis=[0, 1, 0], at=[0, 0, 0], open=110, seconds=8, say=dict(pt=["Girar", "Voltar"], en=["Turn", "Return"])), dict(id="nod", name=two("Elevação", "Elevation"), kind="hinge", axis=[1, 0, 0], at=[0, "yc", 0], open="tilt > 45 ? 25 : -25", seconds=5, on="turn_", say=dict(pt=["Inclinar", "Voltar"], en=["Nod", "Return"]))], lights=[red_light(["0", "yc + w * 0.4", "0"])], over=0.6, loose=True, facts=[fact("area", "Área do refletor", "Reflector area", "pi * w * w / 4", "m2")])

if __name__ == "__main__":
    save(cell, mono, radio, tv, earth)
