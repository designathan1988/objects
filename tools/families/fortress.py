"""build.fortress: castles and forts, put together from castle_kit.py. Drawn from the photographs in sheets/work/refs/<id>/. Usage: python3 tools/make.py fortress.py --only id --ways
What stands side by side fits: the same merlons (two thirds of the spacing is stone), the same parapet (45 cm thick, 1 m high under merlons of 90 cm), the same stones."""
from castle_kit import *

SPACING = lambda d=2.4, when=None: length("mp", "Distância entre ameias", "Spacing of the merlons", d, 1.6, 3.2, step=0.05, when=when)
THICK = lambda d=1.4, lo=0.8, hi=3: length("t", "Espessura da parede", "Thickness of the wall", d, lo, hi, step=0.05)
WOOD = lambda d="planks_brown", pt="Madeira", en="Timber", when=None: stuff("wood", pt, en, d, "wood", when)
RO, SQ = "form == 0", "form == 1"
Ry = lambda y: f"(rb - 0.012 * ({y}))"  # a round tower thins a little upwards
storeys_of = lambda n: STOREY
at_night = lambda at, count=1, lumens=260, **k: [dict(at=at, lumens=lumens, kelvin=2400, count=count, **k)]


# ------------------------------------------------------------------ tower, round or square
def round_tower():
    door = dict(k="0")
    return [
        stone_(lambda m, lv, **q: sector([["rb + 0.2", 0], ["rb + 0.17", 0.8], [f"{Ry(1.0)} + 0.004", 0.97], ["rb - 0.4", 0.97], ["rb - 0.4", 0], ["rb + 0.2", 0]], "180", "360 - 2 * da", m, lv, grain="x", **q), s=S("_dark")),
        bent_wall(Ry("0"), Ry("fs"), "t_", 180, "180 - da", "0", "fs", 20, let=door, hide="top bottom"), bent_wall(Ry("yd"), Ry("fs"), "t_", 0, "da", "yd", "fs", 3, let=door, hide="top left right"),
        round_storeys(Ry, "t_", "slits"), gate_arch("dr", "dh", "rb + 0.05", 0.66, "2 * dr + 0.6", "yd - fl", y0="fl"), stone_(lambda m, lv, **q: cyl("rb + 0.2", 0.9, [0, 0, 0], m, lv, top="rb + 0.1", grain="x", hide="top bottom", **q), s=S("_dark"), levels=FAR),
        far_door("dr", "dh", "rb + 0.22", "fl")]


def far_door(hw, hs, z, y0, yaw="0"):
    rows = [(0, 1), (hs, 1), (f"{hs} + 0.75 * {hw}", 0.66), (f"{hs} + {hw}", 0.02)]
    return shell(2, [[f"{c * w:.3f} * {hw}", f"{y0} + {y}", z] for y, w in rows for c in (-1, 1)], 0.01, [0, 0, 0], "wood", FAR, flat=True, steps=1, hide="back left right top bottom", turn=[0, yaw, 0])


def round_top():
    return [when_("!corbels", string_round("rt", "yw")), when_("corbels", machicoles_round("rt", "rp - rt", "yw - 1.15", "1.0", "nc")), battlements_round("rp", "yw", "nm")]


def square_tower():
    odd = "0.002 * (q % 2)"
    e, W = "(dr + 0.3)", "(rb + 0.2)"
    foot = [[0, 0], ["-0.03", 0.8], ["-0.196", 0.97], ["-0.75", 0.97], ["-0.75", 0]]
    return [
        stone_(lambda m, lv, **q: part("tube", m, lv, [0, 0, 0], points=foot, path=[[e, 0, W], [W, 0, W], [W, 0, f"-{W}"], [f"-{W}", 0, f"-{W}"], [f"-{W}", 0, W], [f"-{e}", 0, W]], **q), s=S("_dark")),
        flat_wall(f"-rb + {odd}", f"rb - {odd}", "0", "fs", "rb", "t_", "q * 90", let=dict(q="i + 1", k="0"), count=3, off="q * 7.3", hide="top bottom"),
        flat_wall("i == 0 ? -rb : dr + 0.3", "i == 0 ? -dr - 0.3 : rb", "0", "fs", "rb", "t_", let=dict(k="0"), count=2, hide="top bottom"), flat_wall("-dr - 0.3", "dr + 0.3", "yd", "fs", "rb", "t_", let=dict(k="0"), hide="top left right"),
        flat_wall("-rb", "rb", "0", "fs", "rb", "t_", "q * 90", levels=FAR, let=dict(q="i", k="0"), count=4, off="q * 7.3", hide="top bottom left right back"),
        flat_storeys(f"rb - {odd}", "rb", "t_", "q * 90", "ks", faces="4"), gate_arch("dr", "dh", "rb + 0.02", 0.66, "2 * dr + 0.6", "yd - fl", y0="fl"), quoins("rb", "rb", "1.0", "yw - 0.3"), far_door("dr", "dh", "rb + 0.22", "fl"),
        stone_(lambda m, lv, **q: box("2 * rb + 0.4", 0.85, "2 * rb + 0.4", [0, 0, 0], m, lv, hide="bottom", **q), s=S("_dark"), levels=FAR)]


def square_top():
    odd = "0.002 * (q % 2)"
    return [when_("!corbels", string_flat("rt", "rt", "yw")), when_("corbels", machicoles_flat("rp - 0.1", "rt", "rp - rt", "yw - 1.15", "1.0", "nd", "q * 90", "4")), battlements_flat("rp", f"rp - {odd}", "yw", "nk + 1", "q * 90", "4", inner=f"rp - {PT}")]


def insides():
    """Floors of boards on beams, the stair in its corner, the wall walk, the door."""
    hole = [arc("xs", "-zs", "rs + 0.05", 0, 337.5, 15)]
    plans = ((arc("0", "0", "ri + 0.06", 0, 345, 23), RO), ([[f"{a} * (ri + 0.06)", f"{b} * (ri + 0.06)"] for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], SQ))
    out = []
    for pts, w in plans:
        out += [prism(0.09, pts, [0, "(i + 1) * fs - 0.045", 0], "wood", NEAR, count="nfl - (top == 1 ? 0 : 1)", turn=[-90, 0, 0], holes=hole, when=w), prism(0.3, pts, [0, "yw - 0.15", 0], S("_dark")["material"], MID, pick="stone", turn=[-90, 0, 0], holes=hole, when=f"({w}) && top != 1"), upright(pts, "fl", [0, 0, 0], Q()["material"], MID, pick="stone", when=w)]
    return out + [
        box(0.2, 0.26, "2 * sqrt(max(0.05, pow(ri + 0.1, 2) - (form == 0 ? pow(x, 2) : 0)))", ["x", "(floor(i / 4) + 1) * fs - 0.35", 0], "wood", NEAR, let=dict(x="ri * (-0.72 + 0.36 * (i % 4))"), count="4 * (nfl - (top == 1 ? 0 : 1))", hide="front back", when="abs(x - xs) > rs + 0.12"),
        spiral("xs", "zs", "nfl * fs + (top == 1 ? 1 : 0.9)", "nfl"),
        prism(0.08, arch_line("0", "0.0", "dr - 0.012", "dh", 12), [0, "fl", "rb - 0.46"], "wood", MID, moves="door", grain="y"),
        box(0.01, "dh + 0.86 * sqrt(max(0.01, dr * dr - pow(abs(i - 2) * 0.33 * dr, 2))) - 0.04", 0.004, ["(i - 2) * 0.33 * dr", "fl + 0.02", "rb - 0.4185"], "ebonised", NEAR, count=5, moves="door", hide="back top bottom"),
        box("1.55 * dr", 0.075, 0.014, ["-0.2 * dr", "fl + (i == 0 ? 0.25 : 0.9) * dh", "rb - 0.412"], "iron_wrought", NEAR, count=2, moves="door", round=0.003), cyl(0.05, 0.03, ["0.66 * dr", "fl + 1.0", "rb - 0.405"], "iron_wrought", NEAR, moves="door", turn=[90, 0, 0]),
        box("2 * dr + 0.9", "fl * 0.55", 0.45, [0, 0, "rb + 0.4"], Q()["material"], MID, pick="stone", round=0.02, hide="bottom")]



def spiral(cx, cz, top, turns):
    """A stair about its newel, `spt` steps to a storey, with a rail at its outer edge."""
    a = "360 / spt"
    wedge = [["0.03", "-0.09"], [f"rs * cos(0.56 * {a})", f"-rs * sin(0.56 * {a})"], ["rs", "0"], [f"rs * cos(0.56 * {a})", f"rs * sin(0.56 * {a})"], ["0.03", "0.09"]]
    ang, ang2 = f"(i + 0.5) * {a} + sa", f"(3 * i + 0.5) * {a} + sa"
    return [prism(0.17, wedge, [cx, "fl + (i + 1) * rise - 0.085", cz], Q()["material"], NEAR, pick="stone", count=f"spt * ({turns})", turn=[-90, ang, 0]), cyl(0.12, f"{top} - fl", [cx, "fl", cz], Q()["material"], NEAR, pick="stone"),
            box(0.03, 0.92, 0.03, [f"({cx}) + (rs - 0.04) * cos({ang2})", "fl + (3 * i + 1) * rise", f"({cz}) - (rs - 0.04) * sin({ang2})"], "iron_wrought", NEAR, count=f"floor(spt * ({turns}) / 3)", hide="top bottom"),
            tube(0.02, [[f"(rs - 0.04) * cos({ang2} + {n} * {a})", f"{n} * rise", f"-(rs - 0.04) * sin({ang2} + {n} * {a})"] for n in (0, 1, 2, 3)], [cx, "fl + (3 * i + 1) * rise + 0.92", cz], "iron_wrought", NEAR, count=f"floor((spt * ({turns}) - 1) / 3)", section="square")]



def turret():
    """The head of the stair: a small round house on the wall walk, open towards the middle, with a stone cap."""
    r, at = "(rs + 0.30)", dict(cx="xs", cz="zs")
    return [sector(ring_wall(r, r, "rs + 0.04", 0, 2.0), "ta", "280", S("_dark")["material"], MID, pick="stone", y="yw", grain="x", **at), lathe(ring_wall(r, r, "rs + 0.04", 2.0, 2.98), ["xs", "yw", "zs"], S("_dark")["material"], MID, pick="stone", grain="x"),
            lathe([[f"{r} - 0.02", 2.88], [f"{r} + 0.07", 2.96], [f"{r} + 0.07", 3.02], [f"{r} - 0.02", 3.07], [0.10, 3.46], [0, 3.5]], ["xs", "yw", "zs"], Q("_dark")["material"], MID, pick="stone"),
            lathe([[0.42, 0], [0.42, 0.5], [0.36, 0.56], [0.36, 2.55], [0.44, 2.62], [0.44, 2.76], [0.36, 2.82], [0.36, 3.12], [0.42, 3.16], [0.42, 3.26], [0.22, 3.26], [0.22, 2.5], [0, 2.5]], polar("rp - 0.95", "ta - 70", "yw"), Q("_dark")["material"], MID, pick="stone"), cyl(0.38, 3.26, polar("rp - 0.95", "ta - 70", "yw"), Q("_dark")["material"], FAR, pick="stone"),
            cyl(r, 2.98, ["xs", "yw", "zs"], S("_dark")["material"], FAR, pick="stone"), cyl(f"{r} + 0.05", 0.5, ["xs", "yw + 2.95", "zs"], Q("_dark")["material"], FAR, pick="stone", top=0.1)]



def cone(y, re, square):
    """A steep roof of plain tiles in courses, each a little over the one below, with a kick at the eaves; a lead cap and a spike."""
    r = lambda s: f"(({re}) * (1 - ({s})) + 0.035 * hr * (pow(1 - ({s}), 7) - (1 - ({s}))) + 0.05)"
    n = "max(6, round(hr / 0.62))"
    f = dict(nr=n, s0="i / nr * 0.97", s1="(i + 1) / nr * 0.97", r0=r("s0") + " + 0.025", r1=r("s1"))
    at, k = [0, f"{y} + s0 * hr", 0], dict(let=f, count=n, grain="x")
    if square:
        body = [box("2 * r0", "(s1 - s0) * hr + 0.02", "2 * r0", at, "tiles", MID, taper="r1 / r0", turn=[180, 0, 0], **k), box(f"2 * ({re})", "hr", f"2 * ({re})", [0, y, 0], "tiles", FAR, taper=0.04, turn=[180, 0, 0], grain="x")]
    else:
        body = [cyl("r0", "(s1 - s0) * hr + 0.02", at, "tiles", MID, top="r1", **k), cyl(re, "hr", [0, y, 0], "tiles", FAR, top=0.1, grain="x")]
    return body + [lathe([[0.30, 0], [0.24, 0.14], [0.10, 0.42], [0.05, 0.5]], [0, f"{y} + 0.945 * hr", 0], "lead_sheets", MID), cyl(0.022, 0.85, [0, f"{y} + hr", 0], "iron_wrought", ALL, top=0.012), ball(0.07, [0, f"{y} + hr + 0.3", 0], "iron_wrought", NEAR)]



tower_round = recipe("tower_round", "Castle tower", M + "towers of 6 to 14 m across and 12 to 35 m high, walls of 1.20 to 3 m, storeys of 3.50 to 5 m, merlons of 1 to 2 m with gaps of 60 to 90 cm, slits of 5 to 15 cm outside", ["w", "h", "w"],
    [length("w", "Largura", "Width", 9.4, 4.6, 14, "r"), H_(19.5, 9, 34), choice("form", "Planta", "Plan", "round", ("round", "Redonda", "Round"), ("square", "Quadrada", "Square")),
     choice("top", "Topo", "Top", "battlements", ("battlements", "Ameias", "Battlements"), ("roof", "Telhado cônico", "Pointed roof"), ("both", "Ameias e telhado", "Battlements and roof")),
     choice("opening", "Aberturas", "Openings", "lancet", ("lancet", "Janelas estreitas", "Narrow windows"), ("cross", "Seteiras em cruz", "Slits with a cross")), count("slits", "Aberturas por andar", "Openings on each storey", 5, 3, 6, RO),
     THICK(), SPACING(2.4, "top != 1"), switch("corbels", "Parapeito sobre mísulas", "Parapet on corbels", False, "top != 1"), switch("turret", "Torrinha da escada e chaminé", "Stair turret and chimney", True, "top == 0"),
     WALL(), stuff("tiles", "Telhas", "Tiles", "tile_flat_old", "roofing clay", "top > 0"), WOOD(pt="Porta e pisos", en="Door and floors")],
    [when_(RO, round_tower()), when_(RO + " && top != 1", round_top()), when_(SQ, square_tower()), when_(SQ + " && top != 1", square_top()), insides(), lantern(polar("ri - 0.02", "la", "i * fs + 2.15"), count="nfl", face="la + 180"), when_("top == 0 && turret", turret()),
     when_("top == 1 && form == 0", [lathe([["rt - 0.05", "yw - 0.42"], ["rt + 0.02", "yw - 0.42"], ["rt + 0.12", "yw - 0.26"], ["rt + 0.24", "yw - 0.16"], ["rt + 0.24", "yw"], ["rt - 0.3", "yw"]], [0, 0, 0], Q("_dark")["material"], MID, pick="stone"), cone("yw", "rt + 0.42", False)]),
     when_("top == 1 && form == 1", [cornice("yw - 0.42", 0.42, 0.24, "rt", "rt", Q("_dark")["material"], pick="stone"), cone("yw", "rt + 0.42", True)]),
     when_("top == 2 && form == 0", [lathe(ring_wall("rd", "rd", "rd - 0.4", "yw", "yw + 1.75"), [0, 0, 0], S("_dark")["material"], ALL, pick="stone", grain="x"), cone("yw + 1.7", "rd + 0.32", False)]),
     when_("top == 2 && form == 1", [box("2 * rd", 1.75, "2 * rd", [0, "yw", 0], S("_dark")["material"], ALL, pick="stone", joined=True, grain="x", hide="bottom top"), cone("yw + 1.7", "rd + 0.32", True)])],
    dict(mar="corbels && top != 1 ? 0.5 : 0.2", rb="w / 2 - mar", fl="0.2", hr="top == 0 ? 1 : min(0.70 * w, 0.40 * h, h - 6.95)", above=f"top == 0 ? (turret ? 3.5 : {PH + MH * 1.03 + 0.24}) : top == 1 ? hr + 0.85 : hr + 2.55", yw="h - above",
         rt="form == 0 ? rb - 0.012 * yw : rb", rp="rt + (corbels ? 0.42 : 0.15)", t_="min(t, 0.36 * rb)", ri="rt - t_", ns="max(1, round(yw / 4.1))", fs="yw / ns", nfl="top == 1 ? ns - 1 : ns", dr="clamp(0.075 * w, 0.5, 0.75)", dh="1.55", yd="fl + dh + dr + 0.42", da="atan2(dr + 0.3, rb)",
         ow="0.60", oh="clamp(0.42 * fs, 1.4, 1.95)", sill="0.36 * fs", uk="6.2832 * rb / 360", ha_="atan2(ow / 2, rb)", ks="1", nq="clamp(round((yw - 1.6) / 0.36), 2, 52)", nk="max(1, round(2 * rp / mp - 0.68))", nm="max(5, round(6.2832 * rp / mp))", mw="form == 0 ? 6.2832 * rp / nm * 0.68 : 2 * rp / (nk + 0.68) * 0.68", nc="max(12, round(6.2832 * rt / (w > 11 ? 0.9 : 0.72)))", nd="ceil(nc / 4)",
         rs="clamp(0.36 * ri, 0.62, 1.05)", spt="max(12, round(fs / 0.2))", rise="(fs * nfl - fl) / max(1, spt * nfl)", ta="form == 1 ? 135 : 360 / slits * (floor(130 * slits / 360) + 0.5)", la="ta + 150", ds="form == 1 ? 1.4142 * (ri - rs - 0.03) : ri - rs - 0.03", xs="ds * sin(ta)", zs="ds * cos(ta)", sa="270 - ta", rd=f"max(ri + 0.05, rp - {PT} - 0.95)"),
    lights=at_night(["(ri - 0.3) * sin(la)", "i * fs + 2.2", "(ri - 0.3) * cos(la)"], "nfl"),
    moving=[dict(id="door", name=two("Porta", "Door"), kind="hinge", axis=[0, 1, 0], at=["-dr", 0, "rb - 0.46"], open=95, seconds=1.6)],
    anchors=[anchor("door", "stand", [0, 0, "w / 2 + 0.6"], 180), anchor("walk", "stand", [0, "yw", "rt - 0.9"], 0, when="top != 1")],
    facts=[fact("floors", "Andares", "Storeys", "ns"), fact("walk", "Altura do caminho de ronda", "Height of the wall walk", "yw", "m", when="top != 1"), fact("merlons", "Ameias", "Merlons", "form == 0 ? nm : 4 * nk", when="top != 1")],
    over=1.1, loose=True)  # the foot of the square one is a swept outline, which the checker counts on every side of its path; its stone stays in the box



save(tower_round)


# ------------------------------------------------------------------ gatehouse: two towers, the block between and behind them, a vaulted passage with its doors
def tower_pair(f):
    """The same tower twice: at the left, and at the right."""
    return [f("-bx", 75, 184), f("bx", 176, 285)]


def passage():
    """The way through: walls, a vault with its joints, the paving, grooves for the portcullis."""
    z0, z1 = "-d / 2 + 0.05", "zf - 0.05"
    n = 8
    row = lambda z: [[f"{-math.cos(math.pi * j / n):.4f} * pw", f"gs + {math.sin(math.pi * j / n):.4f} * pw", z] for j in range(n + 1)]
    uv = lambda z: [[f"{j * math.pi / n:.4f} * pw", z] for j in range(n + 1)]
    wall_ = lambda x, yaw: flat_wall(f"-({z1})" if yaw == 90 else z0, f"-({z0})" if yaw == 90 else z1, "0", "gs", x, 0.3, yaw, let=dict(k="0"), hide="top bottom back")
    return [wall_("-pw", 90), wall_("-pw", 270), stone_(lambda m, lv, **q: shell(n + 1, row(z0) + row(z1), 0.3, [0, 0, 0], m, lv, points=uv(z0) + uv(z1), steps=1, hide="back left right top bottom", **q), s=S()),
            box("2 * pw + 0.1", 0.1, "d - (d / 2 - zf)", [0, -0.05, "(zf - d / 2) / 2"], "cobble", ALL, grain="x", joined=True), box(0.05, "gs + 0.3", 0.22, ["(i == 0 ? -1 : 1) * (pw - 0.015)", 0.05, "zf - 1.3"], "ebonised", NEAR, count=2), box("2 * pw - 0.2", 0.02, 0.22, [0, "gs + pw - 0.16", "zf - 1.3"], "ebonised", NEAR)]


def gatehouse_parts():
    R = lambda y: f"(rb - 0.010 * ({y}))"
    W, H, half_side, mid = "2 * pw + 0.7", "gs + pw + 0.35", "(d / 2 + zc) / 2", "(zc - d / 2) / 2"
    B = lambda *a, **k: flat_wall(*a, s=storeys_of("nb"), hide=k.pop("hide", "top bottom"), **k)
    fronts = [("0", "bx", "zf", "0", "0"), ("180", "bx + wing", "d / 2", "0", "0")]
    out = []
    for yaw, half, z, cx, cz in fronts:  # the storey of the gate, front and back, then the storeys above it
        q = dict(let=dict(k="0"))
        out += [B(f"i == 0 ? -({half}) : ({W}) / 2", f"i == 0 ? -({W}) / 2 : ({half})", "0", "fs", z, 0.9, yaw, let=dict(k="0"), count=2), B(f"-({W}) / 2", f"({W}) / 2", H, "fs", z, 0.9, yaw, hide="top left right", **q),
                gate_arch("pw", "gs", z, 0.85, W, H, yaw, stones=13), flat_storeys(half, z, "0.9", yaw, "2" if yaw == "180" else "1", last="nb"), B(f"-({half})", half, "0", "fs", z, 0.9, yaw, levels=FAR, hide="top bottom left right back", **q)]
    out += [flat_storeys(half_side, "bx + wing - 0.003", "0.9", "90 + q * 180", "2", first=0, faces="2", cz=mid, last="nb")]
    out += [far_door("pw", "gs", "zf + 0.02", "0"), far_door("pw", "gs", "d / 2 + 0.02", "0", yaw="180")]
    for x, a, b in (("-bx", 75, 184), ("bx", 176, 285)):
        out += [round_storeys(R, "0.9", "sl", cx=x, cz="zc", clear=(a, b)), stone_(lambda m, lv, **q: lathe([["rb + 0.35", 0], ["rb + 0.2", 0.9], [f"{R('1.3')} + 0.004", 1.3], ["rb - 0.4", 1.3], ["rb - 0.4", 0], ["rb + 0.35", 0]], [x, 0, "zc"], m, lv, grain="x", **q), s=S("_dark"), levels=MID),
                bent_wall(R("0"), R("fs"), 0.9, 0, 180, "0", "fs", 24, cx=x, cz="zc", let=dict(k="0"), hide="top bottom back")]
        for y in ("fs", "2 * fs"):
            out.append(when_(f"{y} < yw - 1", string_round(R(y), y, x, "zc")))
        out += [when_("!corbels", string_round(R("yw"), "yw", x, "zc")), when_("corbels", machicoles_round(R("yw"), "rp - rb + 0.010 * yw", "yw - 1.15", "1.0", "nc", x, "zc")), battlements_round("rp", "yw", "nm", x, "zc"),
                stone_(lambda m, lv, **q: cyl("rp - 0.2", 0.25, [x, "yw - 0.2", "zc"], m, lv, hide="bottom", **q), s=S("_dark"), levels=ALL)]
    y = "nb * fs"
    out += [stone_(lambda m, lv, **q: box("2 * (bx + wing) - 0.2", 0.3, "zf + d / 2 - 0.2", [0, f"{y} - 0.28", "(zf - d / 2) / 2"], m, lv, grain="x", joined=True, hide="bottom left right front back", **q), s=S("_dark"), levels=ALL),
            machicoles_flat("bx - rb + 0.15", "zf", "0.55", f"{y} - 1.15", "1.0", "max(2, round((2 * bx - 2 * rb) / 0.75))"), battlements_flat("bx - rb + 0.25", "zf + 0.6", y, "max(2, round((2 * bx - 2 * rb) / 1.7))", ends=False),
            battlements_flat("bx + wing", "d / 2 - 0.002", y, "max(3, round(2 * (bx + wing) / mp + 0.32))", yaw="180"), battlements_flat(f"{half_side} - 0.004", "bx + wing - 0.004", y, "max(2, round((d / 2 + zc) / mp + 0.32))", yaw="90 + q * 180", faces="2", cz=mid), quoins("bx + wing", "d / 2", "0.1", f"{y} - 0.2", corners4=2, back=True)]
    leaf = lambda side, id_: leaf_of_planks("pw - 0.015", "0.04", "0", "zf - 2.1", 6, moves=id_, x0=f"{'-' if side == 1 else ''}(pw - 0.005)", side=side, arch=("(pw - 0.015)", "gs"), straps=4)
    return out + [passage(), leaf(1, "door_a"), leaf(-1, "door_b"), lantern(["(i == 0 ? -1 : 1) * (pw + 0.75)", "gs + 0.5", "zf"], count=2)]


gatehouse = recipe("gatehouse", "Gatehouse", M + "two towers of 5 to 12 m across and 12 to 25 m high beside a passage 2.60 to 3.60 m wide and 3 to 4.50 m high, walls of 1.50 to 3.50 m, doors of oak planks, one or more portcullises in stone grooves", ["w", "h", "d"],
    [length("w", "Largura", "Width", 19, 13, 30, "x"), H_(18.5, 12, 30), length("d", "Profundidade", "Depth", 13, 9, 22, "z"), length("pass_", "Largura da passagem", "Width of the passage", 3, 2.4, 4, step=0.05), count("sl", "Aberturas por andar das torres", "Openings on each storey of the towers", 6, 4, 8),
     choice("opening", "Aberturas", "Openings", "lancet", ("lancet", "Janelas estreitas", "Narrow windows"), ("cross", "Seteiras em cruz", "Slits with a cross")), switch("corbels", "Mata-cães nas torres", "Machicolation on the towers", True), SPACING(2.2), WALL("rubble"), WOOD(pt="Portas", en="Doors")],
    gatehouse_parts(),
    dict(pw="pass_ / 2", rb="clamp(0.19 * w, 2.4, 0.5 * w - pw - 1.5) - (corbels ? 0.25 : 0)", rp="rb + (corbels ? 0.45 : 0.15)", bx="w / 2 - rp - 0.12", wing="0.35 * rb", zc="d / 2 - rp - 0.12", zf="zc + 0.12 * rb", yw=f"h - {PH + MH * 1.03 + 0.24}", ns="max(3, round(yw / 4.7))", fs="yw / ns", nb="ns - 1", gs="min(2.35, fs - pw - 0.55)",
         ow="0.60", oh="clamp(0.42 * fs, 1.4, 1.95)", sill="0.34 * fs", uk="6.2832 * rb / 360", ha_="atan2(ow / 2, rb)", nm="max(6, round(6.2832 * rp / mp))", nc="max(12, round(6.2832 * rb / 0.8))"),
    lights=at_night(["(i == 0 ? -1 : 1) * (pw + 0.75)", "gs + 0.45", "zf + 0.4"], 2, 500),
    moving=[dict(id="door_a", name=two("Portas", "Doors"), kind="hinge", axis=[0, 1, 0], at=["-(pw - 0.005)", 0, "zf - 2.1"], open=88, seconds=2.6), {"id": "door_b", "with": "door_a", "name": two("Portas", "Doors"), "kind": "hinge", "axis": [0, 1, 0], "at": ["pw - 0.005", 0, "zf - 2.1"], "open": -88, "seconds": 2.6}],
    anchors=[anchor("gate", "stand", [0, 0, "d / 2 + 0.6"], 180), anchor("inside", "stand", [0, 0, "-d / 2 - 0.6"], 0)],
    facts=[fact("passage", "Altura da passagem", "Height of the passage", "gs + pw", "m"), fact("walk", "Altura do caminho de ronda", "Height of the wall walk", "yw", "m")], over=0.6, loose=True)

save(gatehouse)


# ------------------------------------------------------------------ machicolation: a length of it, to hang on the head of a wall
def trefoil(r):
    """The underside of a small arch in three lobes, from right to left."""
    return [[f"{r} * {x:.3f}", f"{r} * {y:.3f}"] for x, y in [(1, 0), (0.97, 0.30), (0.80, 0.50), (0.55, 0.52), (0.50, 0.60), (0.42, 0.86), (0.18, 1.04), (0, 1.08), (-0.18, 1.04), (-0.42, 0.86), (-0.50, 0.60), (-0.55, 0.52), (-0.80, 0.50), (-0.97, 0.30), (-1, 0)]]


def covered_walk():
    """The walk of Langeais: a wall with small square windows on the corbels, under a steep lean-to of slates."""
    z, y1 = "d / 2 - 0.05", "(yc + 2.15)"
    seg = dict(L="w / (nw + 0.0)", e="i", x0="e == 0 ? -w / 2 : -w / 2 + (e - 0.5) * L + 0.24", x1="e == nw ? w / 2 : -w / 2 + (e + 0.5) * L - 0.24")
    hole = dict(L="w / nw", x="-w / 2 + (i + 0.5) * L")
    B = lambda x0, x1, a, b, count, let: stone_(lambda m, lv, **q: box(f"{x1} - ({x0})", f"{b} - ({a})", 0.4, [f"({x0} + {x1}) / 2", a, f"{z} - 0.2"], m, lv, joined=True, grain="x", let=let, count=count, **q), s=S("_dark"), levels=MID)
    return [B("x0", "x1", "yc - 0.1", y1, "nw + 1", seg), B("(x - 0.24)", "(x + 0.24)", "yc - 0.1", "yc + 1.0", "nw", hole), B("(x - 0.24)", "(x + 0.24)", "yc + 1.62", y1, "nw", hole),
            stone_(lambda m, lv, **q: box("w", f"{y1} - yc + 0.1", 0.4, [0, "yc - 0.1", f"{z} - 0.2"], m, lv, joined=True, grain="x", **q), s=S("_dark"), levels=FAR), box(0.44, 0.58, 0.02, ["x", "yc + 1.02", f"{z} + 0.005"], "ebonised", FAR, let=hole, count="nw", hide="back left right top bottom"),
            stone_(lambda m, lv, **q: box("i % 2 == 0 ? 0.62 : 0.6", "i % 2 == 0 ? 0.14 : 0.12", 0.46, ["-w / 2 + (floor(i / 2) + 0.5) * w / nw", "i % 2 == 0 ? yc + 1.62 : yc + 0.89", f"{z} - 0.2"], m, lv, round=0.012, **q), s=Q("_dark"), levels=NEAR, count="2 * nw"),
            stone_(lambda m, lv, **q: prism("w", [["-d / 2 + 0.06", 0], ["d / 2 + 0.02", 0], ["d / 2 + 0.10", 0.08], ["d / 2 + 0.10", 0.16], ["-d / 2 + 0.06", 0.16]], [0, y1, 0], m, lv, turn=[0, -90, 0], **q), s=Q("_dark"), levels=ALL),
            sheet(0.07, [["-w / 2", f"{y1} + 0.12", "d / 2 + 0.16"], ["w / 2", f"{y1} + 0.12", "d / 2 + 0.16"], ["w / 2", "h - 0.06", "-d / 2 + 0.04"], ["-w / 2", "h - 0.06", "-d / 2 + 0.04"]], [0, 0, 0], "slates", ALL), stone_(lambda m, lv, **q: prism(0.3, [["-d / 2 + 0.05", 0], ["d / 2 - 0.05", 0], ["-d / 2 + 0.05", f"h - {y1} - 0.2"]], ["(i == 0 ? -1 : 1) * (w / 2 - 0.16)", f"{y1} + 0.1", 0], m, lv, turn=[0, -90, 0], count=2, **q), s=S("_dark"), levels=MID)]


def machicolation_parts():
    s, out, wall_z = "(w / nc)", "(d - 0.10)", "-d / 2"
    r = f"min({s} / 2 - 0.15, (yc - ya - 0.08) / 1.1)"
    U, V_ = f"-w / 2 + i * {s}", f"-w / 2 + (i + 0.5) * {s}"
    under = lambda line, style: stone_(lambda m, lv, **q: prism(0.24, [[f"-{s} / 2 - 0.005", 0], *line[::-1], [f"{s} / 2 + 0.005", 0], [f"{s} / 2 + 0.005", f"yc - ya"], [f"-{s} / 2 - 0.005", f"yc - ya"]], [V_, "ya", "d / 2 - 0.17"], m, lv, **q), s=Q("_dark"), count="nc", when=f"arches == {style}")
    # half a corbel at each end, so that lengths join
    corbel = stone_(lambda m, lv, **q: prism("i == 0 || i == nc ? 0.15 : 0.3", [["0", 0], *STEPS(out, "ch")[1:-1], ["0", STEPS(out, "ch")[-1][1]]], [f"{U} + (i == 0 ? 0.075 : i == nc ? -0.075 : 0)", 0, wall_z], m, lv, turn=[0, -90, 0], **q), s=Q("_dark"), count="nc + 1", levels=MID)
    far = stone_(lambda m, lv, **q: prism(0.3, [["-0.05", 0], [f"0.3 * {out}", 0], [out, "0.8 * ch"], [out, "yc"], ["-0.05", "yc"]], [U, 0, wall_z], m, lv, turn=[0, -90, 0], **q), s=Q("_dark"), count="nc + 1", levels=FAR)
    # the floor of the walk: slabs on the corbels, open between them
    floor_ = [stone_(lambda m, lv, **q: box("w", 0.16, "0.30", [0, "yc - 0.16", "-d / 2 + 0.15"], m, lv, joined=True, grain="x", **q), s=Q("_dark"), levels=MID), stone_(lambda m, lv, **q: box(0.44, 0.16, f"{out} - 0.25", [U, "yc - 0.162", "0.05"], m, lv, **q), s=Q("_dark"), levels=MID, count="nc + 1", when="i > 0 && i < nc")]
    return [corbel, far, under(trefoil(r), 0), under(arc("0", "0", r, 0, 180, 8), 1), floor_, stone_(lambda m, lv, **q: moulding_run("w", [["0", "0"], ["0.06", "0.03"], ["0.06", "0.10"], ["0", "0.15"]], [0, "yc - 0.04", "d / 2 - 0.05"], m, lv, **q), s=Q("_dark")),
            when_("top == 0", battlements_flat("w / 2", "d / 2 - 0.05", "yc + 0.1", "max(2, round(w / mp + 0.32))")), when_("top == 1", covered_walk())]


def moulding_run(long, pts, at, m, levels=MID, **k):
    """A string course along x: its outline is (outward, up) from the wall's face."""
    return prism(long, [["-0.05", pts[0][1]], *pts, ["-0.05", pts[-1][1]]], at, m, levels, turn=[0, -90, 0], **k)


machicolation = recipe("machicolation", "Machicolation", M + "corbels every 60 cm to 1.10 m that stand out 50 cm to 1 m, gaps of 30 to 50 cm in the floor of the walk, parapet of 90 cm to 1.10 m with merlons of 80 cm to 1 m, covered walks 2 to 2.40 m high", ["w", "h", "d"],
    [length("w", "Comprimento", "Length", 7, 2, 16, "x"), length("h", "Altura", "Height", 4.7, 3.4, 7, "y"), length("d", "Avanço", "Projection", 0.95, 0.65, 1.4, "z"), choice("top", "Em cima", "On top", "walk", ("battlements", "Ameias", "Battlements"), ("walk", "Caminho coberto", "Covered walk")), count("nc", "Vãos entre mísulas", "Gaps between the corbels", 8, 2, 20),
     choice("arches", "Arquinhos", "Small arches", "trefoil", ("trefoil", "Trilobados", "In three lobes"), ("round", "Redondos", "Round")), SPACING(2.0, "top == 0"), WALL("pale"), stuff("slates", "Telhado", "Roof", "slate_old", "roofing slate", "top == 1")],
    machicolation_parts(), dict(yc=f"top == 1 ? clamp(h - 3.3, 0.95, 1.5) : h - {PH + MH * 1.03 + 0.34}", ch="yc - 0.18", ya="yc - 0.18 - min(0.62 * w / nc, 0.5)", nw="max(1, round(w / 2.2))"), against="outside", mount=6, over=0.2, loose=True,
    facts=[fact("gaps", "Vãos", "Gaps", "nc")])

save(machicolation)


# ------------------------------------------------------------------ portcullis: the grid in its grooves, in an opening with a stone arch
GRID = "h * raise_"


def portcullis_parts():
    z, iron, oak = "0", "style == 0", "style == 1"
    cw, dy = "(w - 0.02) / nx", "(gh - 0.42) / ny"
    X, Y = f"-w / 2 + 0.01 + (i + 0.5) * {cw}", f"0.36 + i * {dy}"
    m = dict(moves="grid")
    shoe = [[-0.045, 0.02], ["0", -0.16], [0.045, 0.02]]
    cross_ = dict(cx=f"-w / 2 + 0.01 + (i % nx + 0.5) * {cw}", cy=f"0.36 + floor(i / nx) * {dy}")
    out = [when_(iron, [box(0.062, "gh - 0.02", 0.014, [X, 0, "-0.012"], "iron", ALL, count="nx", hide="top bottom", **m), box("w - 0.02", 0.062, 0.014, [0, f"{Y} - 0.031", "0.003"], "iron", ALL, count="ny + 1", hide="left right", **m),
                         prism(0.02, [[-0.031, 0.05], [-0.045, 0.0], ["0", -0.17], [0.045, 0.0], [0.031, 0.05]], [X, 0.17, "-0.012"], "iron", MID, count="nx", **m), cyl(0.022, 0.016, ["cx", "cy", "0.008"], "iron", NEAR, let=cross_, count="nx * (ny + 1)", top=0.012, turn=[90, 0, 0], **m)]),
           when_(oak, [box(0.15, "gh - 0.02", 0.075, [X, 0.16, "-0.036"], "wood", ALL, count="nx", grain="y", round=0.008, hide="top", **m), box("w - 0.02", 0.15, 0.075, [0, f"{Y} - 0.075", "0.038"], "wood", ALL, count="ny + 1", grain="x", round=0.008, hide="left right", **m),
                        skin([[0, -0.20, 0], [0, 0.02, 0], [0, 0.12, 0]], [[0.004, 0.004], [0.088, 0.05], [0.082, 0.045]], [X, 0.17, "-0.036"], "iron", MID, square=1, around=8, steps=1, count="nx", **m), box(0.034, 0.034, 0.02, ["cx + (e - 0.5) * 0.07", "cy + (0.5 - e) * 0.07 - 0.017", "0.084"], "iron", NEAR, let={**{k: v.replace("i ", "floor(i / 2) ") for k, v in cross_.items()}, "e": "i % 2"}, count="2 * nx * (ny + 1)", taper=0.5, hide="back", **m)])]
    # the stone round it: jambs with the groove, an arch or a flat head in front of the wall, before and behind
    side = "(i == 0 ? -1 : 1)"
    for yaw, zf in ((0, "wall / 2"), (180, "wall / 2")):
        dp = "max(0.1, wall / 2 - 0.10)"
        out += [when_("head == 0", [gate_arch("w / 2 - 0.12", "h - w / 2", zf, dp, "w - 0.02", "h", yaw, stones=11, ring_=0.44)[1:], stone_(lambda m_, lv, **q: arch_ring("(w / 2 - 0.12)", "h - w / 2", 0.13, dp, on_face("0", 0, f"{zf} - {dp} / 2 - 0.02", yaw), m_, lv, foot=False, n=12, turn=[0, yaw, 0], **q), s=S(), levels=ALL)]),
                when_("head == 1", [stone_(lambda m_, lv, **q: box("0.12", "h", "max(0.1, wall / 2 - 0.10)", on_face(f"{side} * (w / 2 - 0.06)", 0, f"{zf} - max(0.1, wall / 2 - 0.10) / 2 - 0.02", yaw), m_, lv, turn=[0, yaw, 0], count=2, **q), s=Q()), stone_(lambda m_, lv, **q: box("w - 0.2", 0.12, "max(0.1, wall / 2 - 0.10)", on_face("0", "h - 0.12", f"{zf} - max(0.1, wall / 2 - 0.10) / 2 - 0.02", yaw), m_, lv, turn=[0, yaw, 0], **q), s=Q()),
                                    stone_(lambda m_, lv, **q: box("lg", "h / 6 - 0.012", 0.2, on_face("sd * (w / 2 - 0.12 + lg / 2)", "floor(i / 2) * h / 6", f"{zf} - 0.06", yaw), m_, lv, turn=[0, yaw, 0], let=dict(sd="i % 2 == 0 ? -1 : 1", lg="(floor(i / 2) % 2 == 0 ? 0.62 : 0.38) + 0.06 * rand(i)"), count=12, **q), s=Q(), levels=MID),
                                    stone_(lambda m_, lv, **q: prism(0.2, [["-lw / 2 + (e == 0 ? 0 : 0.05)", 0], ["lw / 2 - (e == 4 ? 0 : 0.05)", 0], ["lw / 2 + (e == 4 ? 0 : 0.05)", 0.44], ["-lw / 2 - (e == 0 ? 0 : 0.05)", 0.44]], on_face("(e - 2) * (lw + 0.008)", "h - 0.12", f"{zf} - 0.06", yaw), m_, lv, turn=[0, yaw, 0], let=dict(e="i", lw="(w + 0.9) / 5"), count=5, **q), s=Q(), levels=MID)])]
    return out + [box(0.13, "h - 0.02", 0.19, [f"{side} * (w / 2 - 0.062)", 0, 0.012], "ebonised", NEAR, count=2, hide="top bottom left right"), stone_(lambda m_, lv, **q: box("w - 0.02", 0.03, "wall - 0.04", [0, -0.004, 0], m_, lv, **q), s=Q("_dark"))]


portcullis = recipe("portcullis", "Portcullis", M + "openings of 1.80 to 4 m by 2.50 to 5 m, iron bars of 5 to 8 cm by 1 to 2 cm or oak beams of 12 to 18 cm, squares of 20 to 45 cm, pointed shoes of 15 to 30 cm, grooves of 15 to 25 cm in the jambs", ["w + 0.9", "h + 0.36", "wall + 0.1"],
    [length("w", "Largura do vão", "Opening width", 2.8, 1.4, 4.6, "x"), length("h", "Altura do vão", "Opening height", 3.7, 2.2, 6, "y"), {**length("wall", "Espessura da parede", "Wall thickness", 0.9, 0.35, 3, step=0.05), "from": "host"}, choice("style", "Grade", "Grid", "iron", ("iron", "Barras de ferro", "Iron bars"), ("oak", "Vigas de carvalho", "Oak beams")),
     choice("head", "Verga", "Head", "arch", ("arch", "Em arco", "Arch"), ("flat", "Reta", "Flat")), length("gap", "Vão entre barras", "Gap between the bars", 0.32, 0.24, 0.55, step=0.01), WALL("gold"), stuff("iron", "Ferro", "Iron", "iron_wrought", "metal rust"), WOOD(when="style == 1")],
    portcullis_parts(), dict(gh="h + 0.12", nx="max(3, round(w / (gap + (style == 0 ? 0.06 : 0.15))))", ny="max(3, round((gh - 0.42) / (gap + (style == 0 ? 0.06 : 0.15))))"), cut=dict(w="w", h="h", rise="head == 0 ? w / 2 : 0"), clear=dict(front=0.4), over=0.5, loose=True,
    moving=[dict(id="grid", name=two("Grade", "Portcullis"), kind="slide", axis=[0, 1, 0], at=[0, 0, 0], open="h - 0.25", seconds=6, say=dict(pt=["Subir", "Descer"], en=["Raise", "Lower"]))],
    anchors=[anchor("gate", "stand", [0, 0, "wall / 2 + 0.6"], 180)], facts=[fact("bars", "Barras", "Bars", "nx + ny + 1")])

save(portcullis)


# ------------------------------------------------------------------ drawbridge: a deck that turns at its foot, two beams above it, chains between them, the pit
def drawbridge_parts():
    m, b = dict(moves="deck"), dict(moves="beams")
    sd, zg = "(i == 0 ? -1 : 1)", "-d / 2 + gt"  # zg: the face of the gate wall
    n = "max(4, round(long_ / 0.24))"
    out = [box("w - 0.04", 0.07, f"long_ / {n} - 0.008", [0, -0.07, f"zh + (i + 0.5) * long_ / {n}"], "wood", MID, count=n, grain="x", **m), box("w - 0.04", 0.07, "long_", [0, -0.07, "zh + long_ / 2"], "wood", FAR, grain="x", **m), box(0.17, 0.2, "long_ - 0.05", ["(i / 4 - 0.5) * (w - 0.3)", -0.27, "zh + long_ / 2"], "wood", MID, count=5, grain="z", **m),
           box("w", 0.16, 0.12, [0, -0.23, "zh + long_ - 0.06"], "wood", ALL, grain="x", **m), box(0.09, 0.012, "long_ - 0.2", [f"{sd} * (w / 2 - 0.12)", 0.0, "zh + long_ / 2"], "iron_wrought", MID, count=2, **m), tube(0.02, [[0, -0.02, 0], [0, 0.09, 0], [0, 0.09, 0.12], [0, -0.02, 0.12]], [f"{sd} * (w / 2 - 0.12)", 0, "zh + long_ - 0.2"], "iron_wrought", NEAR, bend=0.03, count=2, **m),
           cyl(0.06, "w + 0.1", [0, "-0.12 - (w + 0.1) / 2", "zh"], "iron_wrought", MID, turn=[0, 0, -90]),
           # the beams, thicker towards the wall, with their irons
           prism(0.24, [["-tail", -0.15], ["long_ + 0.12", -0.10], ["long_ + 0.12", 0.10], ["-tail", 0.15]], [f"{sd} * (w / 2 - 0.12)", "yb", "zh"], "wood", ALL, count=2, turn=[0, -90, 0], grain="x", round=0.012, **b),
           box(0.255, 0.235, 0.06, [f"(i % 2 == 0 ? -1 : 1) * (w / 2 - 0.12)", "yb - 0.1175", "zh + 0.5 + floor(i / 2) * (long_ - 0.55) / 2"], "iron_wrought", NEAR, count=6, **b),
           chain(f"{sd} * (w / 2 - 0.12)", 0.06, "yb - 0.11", "zh + long_ - 0.14", 2, moves="chains")]
    out[9] = [{**p, "at": [p["at"][0].replace("(i == 0", "(i % 2 == 0") if p["levels"] == NEAR else p["at"][0], *p["at"][1:]]} for p in flat_list(out[9])]
    # the wall of the gate, with the two tall slots that take the beams when they stand upright
    G = "(w / 2 - 0.42)"
    slot = dict(lo="yb - 0.24", hi="min(yb + long_ + 0.35, h - 0.6)")
    Wq = dict(k="1")
    Fw = lambda x0, x1, y0, y1, **k: flat_wall(x0, x1, y0, y1, zg, "gt", hide=k.pop("hide", None), let={"k": k.pop("row", "1")}, **k)
    x0, x1 = "(w / 2 - 0.27)", "(w / 2 + 0.03)"
    lh = f"({G} * 2 + 0.7)"
    side_l, side_r = f"-(w / 2 + mg)", "(w / 2 + mg)"
    wall_ = [Fw(f"i == 0 ? {side_l} : {lh} / 2", f"i == 0 ? -{lh} / 2 : {side_r}", "0", "gh_", count=2, row="0"), Fw(side_l, side_r, "gh_", "yb - 0.24"), Fw(f"i == 0 ? {side_l} : i == 1 ? -{x0} : {x1}", f"i == 0 ? -{x1} : i == 1 ? {x0} : {side_r}", "yb - 0.24", "sh_", count=3), Fw(side_l, side_r, "sh_", "yw"),
             gate_arch(G, "gs", zg, "gt - 0.1", lh, "gh_", stones=11), gate_arch(G, "gs", "d / 2 - 0.0", 0.2, lh, "gh_", yaw="180", stones=11), battlements_flat("w / 2 + mg", zg + " + 0.02", "yw", "max(3, round((w + 2 * mg) / 1.9 + 0.32))"), stone_(lambda m_, lv, **q: moulding_run("w + 2 * mg", [["0", "0"], ["0.10", "0.10"], ["0.13", "0.14"], ["0.13", "0.2"], ["0", "0.28"]], [0, "yw - 0.24", zg], m_, lv, **q), s=Q("_dark")),
             stone_(lambda m_, lv, **q: box("lg", 0.36, 0.22, [f"(i % 4 < 2 ? -1 : 1) * (w / 2 - 0.12 + (i % 2 == 0 ? -1 : 1) * (0.14 + lg / 2))", "yb - 0.24 + floor(i / 4) * 0.375", f"{zg} - 0.075"], m_, lv, let=dict(lg="0.14 + 0.16 * rand(i)"), count="4 * floor((sh_ - yb + 0.24) / 0.375)", **q), s=Q(), levels=NEAR), quoin_ends("w / 2 + mg", zg, "yw")]
    frame = [box(0.32, "yb + 0.55", 0.32, [f"{sd} * (w / 2 + 0.24)", 0, "zh - 0.12"], "wood", ALL, count=2, grain="y", round=0.015), box("w + 1.3", 0.32, 0.34, [0, "yb + 0.5", "zh - 0.12"], "wood", ALL, grain="x", round=0.015), prism(0.16, [[0.12, 0], [0.75, 0.62], [0.55, 0.62], [0.12, 0.2]], [f"{sd} * (w / 2 + 0.24)", "yb - 0.12", "zh - 0.12"], "wood", MID, turn=[0, "i == 0 ? 0 : 180", 0], count=2, grain="x"),
             tube(0.09, [[0, 0.05, -1.7], [0, "0.62 * yb", -0.1]], [f"{sd} * (w / 2 + 0.24)", 0, "zh - 0.12"], "wood", ALL, section="square", count=2), box("2 * (w / 2 + 0.4)", 0.5, 0.45, [0, "yb - 0.32", "zh - tail + 0.1"], "wood", ALL, grain="x", round=0.02, **b)]
    # the pit: a stone lip on this side and on the far one, walls down into the dark, water or grass at its foot
    pit = [stone_(lambda m_, lv, **q: box("w + 1.6", "deep + 0.02", 0.5, ["0", "-deep", "i == 0 ? zh - 0.30 : zh + long_ + 0.22"], m_, lv, count=2, joined=True, grain="x", **q), s=S("_foot"), levels=ALL), stone_(lambda m_, lv, **q: box("(w + 1.6) / 5 - 0.012", 0.18, 0.56, ["(i % 5 - 2) * (w + 1.6) / 5", -0.17, "i < 5 ? zh - 0.33 : zh + long_ + 0.25"], m_, lv, count=10, round=0.02, **q), s=Q("_dark"), levels=MID),
           stone_(lambda m_, lv, **q: box(0.4, "deep", "long_ - 0.03", [f"{sd} * (w / 2 + 0.6)", "-deep", "zh + long_ / 2 - 0.04"], m_, lv, count=2, joined=True, grain="z", **q), s=S("_foot"), levels=ALL), box("w + 0.85", 0.05, "long_ + 0.1", [0, "-deep + 0.02", "zh + long_ / 2"], "soil", ALL), box("w + 0.82", 0.02, "long_ - 0.02", [0, "-0.62 * deep", "zh + long_ / 2"], "water_brown", ALL)]
    return out + [when_("form == 0", wall_), when_("form == 1", frame), pit]


def quoin_ends(half, z, y1):
    """Corner stones at both ends of a straight wall, on its face."""
    return stone_(lambda m, lv, **q: box("a", "ch - 0.014", 0.3, [f"(i % 2 == 0 ? -1 : 1) * ({half} + 0.02 - a / 2)", "floor(i / 2) * ch", f"{z} - 0.13"], m, lv, let=dict(nq=f"max(3, round(({y1}) / 0.42))", ch=f"({y1}) / nq", a="(floor(i / 2) + i % 2) % 2 == 0 ? 0.66 : 0.4"), count=f"2 * max(3, round(({y1}) / 0.42))", hide="bottom", **q), s=Q(), levels=NEAR)


ARC = [f"{math.sin(math.radians(a)):.4f}" for a in range(0, 81, 8)], [f"{math.cos(math.radians(a)):.4f}" for a in range(0, 81, 8)]
drawbridge = recipe("drawbridge", "Drawbridge", M + "deck of 2.40 to 4 m by 3 to 6 m of oak planks 6 to 8 cm thick, beams of 25 to 30 cm as long as the deck, slots of 30 cm in the wall above the gate, pit 2 to 4 m deep", ["w + (form == 0 ? 2 * mg + 0.2 : 1.7)", "form == 0 ? h : yb + 0.82", "d"],
    [length("w", "Largura do tabuleiro", "Width of the deck", 3, 2.2, 4.4, "x"), length("h", "Altura do muro", "Height of the wall", 11.4, 10, 15, "y"), length("long_", "Comprimento do tabuleiro", "Length of the deck", 4.2, 3, 5.4, step=0.05), length("deep", "Profundidade do fosso", "Depth of the pit", 2, 1, 4, step=0.1),
     choice("form", "Suporte", "Support", "wall", ("wall", "Muro com rasgos", "Wall with slots"), ("frame", "Pórtico de madeira", "Timber frame")), length("mg", "Muro de cada lado", "Wall at each side", 1.6, 0.8, 4, step=0.1, when="form == 0"), WALL("pale"), WOOD("planks_brown")],
    drawbridge_parts(), dict(gt="1.2", tail="form == 0 ? 0.5 : min(2.4, 0.5 * long_)", d="long_ + (form == 0 ? gt + 1.1 : tail + 1.05)", zh="-d / 2 + (form == 0 ? gt + 0.42 : tail + 0.4)", gs="1.95", gh_="gs + w / 2 - 0.42 + 0.42", yb="max(gh_ + 0.75, 3.9)", yw=f"h - {PH + MH * 1.03 + 0.24}", sh_="min(yb + long_ + 0.35, yw - 0.3)", fs="gh_", ns="2"), cut=dict(w="w + 0.8", d="long_ + 0.2"), below="deep", over=0.5, loose=True, fixed="z",
    moving=[dict(id="deck", name=two("Ponte", "Bridge"), kind="hinge", axis=[-1, 0, 0], at=[0, -0.1, "zh"], open=80, seconds=8, say=dict(pt=["Levantar", "Baixar"], en=["Raise", "Lower"])), {"id": "beams", "with": "deck", "name": two("Vigas", "Beams"), "kind": "hinge", "axis": [-1, 0, 0], "at": [0, "yb", "zh"], "open": 80, "seconds": 8},
            {"id": "chains", "with": "deck", "name": two("Correntes", "Chains"), "kind": "track", "level": True, "axis": [-1, 0, 0], "at": [0, 0, 0], "path": [[0, f"(long_ - 0.14) * {a}", f"zh + (long_ - 0.14) * {b}"] for a, b in zip(*ARC)], "start": 0, "span": 0, "open": f"(long_ - 0.14) * {math.radians(80):.4f}", "seconds": 8}],
    anchors=[anchor("bridge", "stand", [0, 0, "zh + long_ / 2"], 180), anchor("gate", "stand", [0, 0, "d / 2 + 0.5"], 180)], facts=[fact("deck", "Tabuleiro", "Deck", "w * long_", "m2")])

save(drawbridge)


# ------------------------------------------------------------------ bastion: an arrow head of masonry and earth at a corner of the rampart
FACE = lambda tail="": dict(material=["fort_render" + ("_dark" if tail == "_dark" else ""), "brick_fort", "castle_squared" + ("_dark" if tail == "_dark" else "")], pick="face")


def bastion_parts():
    """Its four walls are one part: e = 0, 1 the faces that meet at the tip, 2, 3 the flanks. Each stands in a frame of its own, x to the right on it, z outward, its middle at (ex, ez)."""
    L = dict(rt="i % 2 == 0", sg="rt ? 1 : -1", fl="i > 1", eh="fl ? lk / 2 : lf / 2", ey="sg * (fl ? 90 + be : 90 - al)", ex="sg * (fl ? (w / 2 + g) / 2 : w / 4)", ez="fl ? (zs + zb) / 2 : (zs + d / 2 - tb) / 2", near_="fl ? bt * tan((al + be) / 2) : bt / tan(al)", away="fl ? 0 - bt * tan(be) : bt * tan((al + be) / 2)", xl="rt ? near_ : away", xr="rt ? away : near_")
    P = [["-eh - xl", 0, "bt"], ["eh + xr", 0, "bt"], ["-eh", "hr", 0], ["eh", "hr", 0]]
    uv = [["-eh - xl + i * 3.1", 0], ["eh + xr + i * 3.1", 0], ["-eh + i * 3.1", "vn"], ["eh + i * 3.1", "vn"]]
    foot = [[P[0][0], 0, "bt + 0.01"], [P[1][0], 0, "bt + 0.01"]]
    at = lambda u, y, o: on_face(u, y, o, "ey", "ez", "ex")
    e4 = dict(let=L, count=4)
    many = lambda n: {**{k: re.sub(r"\bi\b", "i_", v) if isinstance(v, str) else v for k, v in L.items()}}
    ne = "(fl ? nk_ : nf)"
    N = {"i_": "i % 4", **many(0), "j": "floor(i / 4)", "me": ne, "gw": "0.85", "bl": "(2 * eh - (me) * gw) / (me + 1)", "u": "-eh + bl / 2 + j * (bl + gw)"}
    H = {**N, "u": "-eh + bl + gw / 2 + j * (bl + gw)"}
    sect = [["-0.02", 0], ["0.0", 1.02], ["0", 1.10], ["-2.1", 1.46], ["-2.1", 0]]
    turf = [["-g", "0 - zb"], ["-w / 2 + 0.03", "0 - zs"], [0, "0 - d / 2 + tb"], ["w / 2 - 0.03", "0 - zs"], ["g", "0 - zb"]]
    roll = arc("0.02", "0", "0.17", -90, 90, 5) + [["-0.1", "0.17"], ["-0.1", "-0.17"]]
    tip = lambda z: [["w / 2", "hr", "zs"], [0, "hr", z], ["-w / 2", "hr", "zs"]]
    steps, sh = "clamp(round(hr / 0.19), 10, 60)", "hr / clamp(round(hr / 0.19), 10, 60)"
    out = [stone_(lambda m, lv, **q: shell(2, P, 1.2, ["ex", 0, "ez"], m, lv, **q), s=FACE(), levels=ALL, points=uv, steps=1, flat=True, turn=[0, "ey", 0], hide="top bottom back", **e4),
           stone_(lambda m, lv, **q: part("tube", m, lv, [0, 0, 0], points=roll, path=[["g", "hr", "zb"], ["w / 2", "hr", "zs"], [0, "hr", "d / 2 - tb"], ["-w / 2", "hr", "zs"], ["-g", "hr", "zb"]], **q), s=FACE("_dark"), levels=MID),
           # the parapet: thick blocks whose tops fall outward, gun openings between them
           stone_(lambda m, lv, **q: prism("bl", sect, at("u", "hr", "0"), m, lv, turn=[0, "ey - 90", 0], **q), s=FACE("_dark"), let=N, count="4 * (max(nf, nk_) + 1)", when="j <= me", levels=ALL), stone_(lambda m, lv, **q: box("gw + 0.04", 0.42, 2.06, at("u", "hr", "-1.05"), m, lv, turn=[0, "ey", 0], **q), s=FACE("_dark"), let=H, count="4 * max(nf, nk_)", when="j < me", levels=ALL),
           stone_(lambda m, lv, **q: box("gw + 2.2", 0.16, 3.6, at("u", "hr - 0.06", "-4.1"), m, lv, turn=[0, "ey", 0], **q), s=dict(material=["castle_trim_dark"], pick="0"), let=H, count="4 * max(nf, nk_)", when="j < me", levels=MID),
           stone_(lambda m, lv, **q: prism("sy - 0.02", [[0, "-0.05"], ["la * sin(ha)", "la * cos(ha) - 0.05"], [0, "0.5"], ["0 - lb_ * sin(ha)", "lb_ * cos(ha) - 0.05"]], ["cx + (1 - v) * ox", "(j + 0.5) * sy", "cz + (1 - v) * oz"], m, lv, turn=[-90, "yw_", 0], **q), s=dict(material=["castle_trim_gold", "castle_trim_gold", "castle_trim"], pick="face"), levels=NEAR,
                  let={"c": "i % 3", "j": "floor(i / 3)", "nq": "round(hr / 0.46)", "sy": "(hr - 0.2) / nq", "v": "(j + 0.5) * sy / hr", "la": "(j + c) % 2 == 0 ? 0.95 + 0.2 * rand(i) : 0.5 + 0.1 * rand(i)", "lb_": "(j + c) % 2 == 0 ? 0.5 + 0.1 * rand(i + 5) : 0.95 + 0.2 * rand(i + 5)", "ha": "c == 0 ? al : 90 - (al + be) / 2", "yw_": "c == 0 ? 0 : (c == 1 ? 1 : -1) * (90 + (be - al) / 2)", "cx": "c == 0 ? 0 : (c == 1 ? 1 : -1) * w / 2", "cz": "c == 0 ? d / 2 - tb : zs",
                       "ox": "c == 0 ? 0 : (c == 1 ? 1 : -1) * bt * (cos(al) + cos(be)) / (1 + cos(al + be))", "oz": "c == 0 ? bt / sin(al) : bt * (sin(al) - sin(be)) / (1 + cos(al + be))"}, count="3 * round(hr / 0.46)"),
           upright(turf, 0.3, [0, "hr - 0.28", 0], "turf_old", ALL), stone_(lambda m, lv, **q: box("2 * g", "hr", 0.8, [0, 0, "zb + 0.4"], m, lv, joined=True, grain="x", hide="bottom", **q), s=FACE(), levels=ALL), stone_(lambda m, lv, **q: box("2 * g + 0.1", 0.14, 0.62, [0, "hr", "zb + 0.26"], m, lv, round=0.02, **q), s=FACE("_dark"), levels=MID),
           # the stair at the back, up along the wall
           stone_(lambda m, lv, **q: box("0.31", f"(i + 1) * {sh}", 1.5, [f"-g + 1.2 + i * 0.30", 0, "zb - 0.74"], m, lv, **q), s=FACE(), count=steps, when="g * 2 > 3 + 0.3 * n", levels=MID), stone_(lambda m, lv, **q: prism(1.5, [["-g + 1.05", 0], [f"-g + 1.05 + 0.30 * {steps}", 0], [f"-g + 1.05 + 0.30 * {steps}", "hr"]], [0, 0, "zb - 0.74"], m, lv, **q), s=FACE(), when=f"g * 2 > 3 + 0.3 * {steps}", levels=FAR),
           stone_(lambda m, lv, **q: box("2.0", "hr", 1.5, [f"-g + 1.05 + 0.30 * {steps} + 1.0", 0, "zb - 0.74"], m, lv, joined=True, grain="x", hide="bottom", **q), s=FACE(), when=f"g * 2 > 3 + 0.3 * {steps}", levels=ALL),
           # tufts along the walls' heads and feet
           card_("tuft", ["leaf_hedge", "leaf_straw"], "0.7 + 0.5 * rand(i + 4)", "0.25 + 0.3 * rand(i + 5)", "round(150 * weeds)", dict(a="rand(i * 3 + 1)", s_="rand(i * 3 + 2) < 0.5 ? -1 : 1"), ["s_ * a * w / 2 * 0.86", "hr + 0.01", "(d / 2 - tb) - a * 0.86 * (d / 2 - tb - zs) - 3 - 2 * rand(i * 3)"], [0, "360 * rand(i * 7)", 0], levels=MID, pick="floor(2 * rand(i + 6))"), card_("tuft", ["leaf_hedge", "leaf_deep", "leaf_straw"], "0.9 + 0.6 * rand(i + 4)", "0.35 + 0.5 * rand(i + 5)", "round(220 * weeds)", dict(a="rand(i * 3 + 1)", s_="rand(i * 3 + 2) < 0.5 ? -1 : 1"), ["s_ * a * (w / 2 + bt)", 0, "(d / 2 - tb + bt / sin(al)) - a * (d / 2 - tb - zs + bt * 0.6) + 0.12"], [0, "360 * rand(i * 7)", 0], levels=MID, pick="floor(3 * rand(i + 6))")]
    return out


bastion = recipe("bastion", "Bastion", M + "faces of 20 to 60 m, flanks of 8 to 20 m, walls of 5 to 12 m that lean back 1 in 6, parapet 2 to 6 m thick and 1.20 to 1.50 m high with gun openings of 60 cm to 1 m, a round moulding at its foot", ["w + 2 * bt * (cos(al) + cos(be)) / (1 + cos(al + be))", "h", "d"],
    [length("w", "Largura", "Width", 30, 18, 60, "x"), H_(7.6, 4.5, 13), length("d", "Profundidade", "Depth", 27, 18, 50, "z"), count("nf", "Canhoneiras em cada face", "Gun openings on each face", 3, 0, 8), count("nk_", "Canhoneiras em cada flanco", "Gun openings on each flank", 1, 0, 3),
     choice("face", "Paramento", "Facing", "render", ("render", "Alvenaria com limo", "Mossy masonry"), ("brick", "Tijolo", "Brick"), ("stone", "Pedra esquadrejada", "Squared stone")), ratio("weeds", "Mato nas bordas", "Weeds at the edges", 0.6)],
    bastion_parts(), dict(hr="h - 1.46", bt="hr / 6.5", g="0.30 * w", zb="-d / 2 + 1.55", zs="zb + 0.30 * (d - 1.55)", al0="atan2(w / 2, d / 2 - zs)", tb="bt / sin(al0)", al="atan2(w / 2, d / 2 - tb - zs)", be="atan2(w / 2 - g, zs - zb)", lf="sqrt(pow(w / 2, 2) + pow(d / 2 - tb - zs, 2))", lk="sqrt(pow(w / 2 - g, 2) + pow(zs - zb, 2))", vn="max(1, round(hr / 4.8)) * 4.8"),
    anchors=[anchor("tip", "stand", [0, "hr", "d / 2 - tb - 4.5"], 0), anchor("yard", "stand", [0, 0, "-d / 2 - 0.8"], 0)], facts=[fact("guns", "Canhoneiras", "Gun openings", "2 * (nf + nk_)"), fact("top", "Altura do terrapleno", "Height of the platform", "hr", "m")], over=0.75, loose=True)

save(bastion)


# ------------------------------------------------------------------ sentry box: a stone turret on the tip of a bastion, or one of boards on the ground
def stone_sentry():
    """Every height and width as the photograph gives them, in shares of the body's radius (reference/sheets/sentry_box.json)."""
    F_ = FACE("_dark")
    step = "(360 - 2 * hd) / (ns_ + 1)"
    R = lambda *pairs, base="0": [[f"{a} * r" if a else 0, f"{base} + ({b} * r)"] for a, b in pairs]
    # the roll at its foot and the corbel in rings below it
    low = R((0, -2.62), (0.10, -2.50), (0.16, -2.22), (0.24, -2.08), (0.42, -1.98), (0.62, -1.62), (0.66, -1.50), (0.80, -1.46), (0.84, -1.36), (0.98, -1.30), (1.14, -1.04), (1.22, -0.98), (1.22, -0.84), (1.28, -0.70), (1.42, -0.56), (1.47, -0.38), (1.44, -0.20), (1.30, -0.05), (1.12, 0.0), (1.12, 0.06), (0.9, 0.06))
    # cornice, dome, finial
    head = [["r - 0.05", "hb - 0.62 * r"], *R((1.0, -0.62), (1.05, -0.58), (1.05, -0.50), (1.12, -0.46), (1.12, -0.40), (1.20, -0.35), (1.26, -0.24), (1.27, -0.12), (1.20, -0.04), (1.08, 0.0), (1.03, 0.03), (1.03, 0.10), (1.02, 0.26), (0.94, 0.50), (0.80, 0.70), (0.60, 0.86), (0.38, 0.95), (0.30, 0.97), (0.30, 1.05), (0.22, 1.09), (0.20, 1.20), (0.13, 1.25), (0.11, 1.37), (0.0, 1.38), base="hb")]
    seg, hole = dict(k="0", a=f"180 + hd + (i + 0.5) * {step}"), dict(k="0", a=f"180 + hd + (i + 1) * {step}")
    W = lambda a, hw, y0, y1, segs, **k: bent_wall("r", "r", "0.24 * r", a, hw, y0, y1, segs, s=F_, hide=k.pop("hide", "top bottom left right"), **k)
    top = "(hb - 0.55 * r)"
    far_low, far_head = R((0, -2.62), (0.62, -1.62), (1.22, -0.92), (1.45, -0.35), (1.12, 0.0)), [["r - 0.05", "hb - 0.62 * r"], *R((1.05, -0.55), (1.27, -0.18), (1.03, 0.05), (0.94, 0.50), (0.60, 0.86), (0.28, 1.0), (0.12, 1.3), (0.14, 1.5), (0.0, 1.62), base="hb")]
    return [*[stone_(lambda m, lv, **q: lathe(line, [0, 0, 0], m, lv, **q), s=F_, levels=lv_) for line, lv_ in ((low, MID), (head, MID), (far_low, FAR), (far_head, FAR))], stone_(lambda m, lv, **q: ball("0.125 * r", [0, "hb + 1.50 * r", 0], m, lv, **q), s=F_, levels=MID),
            W("a", f"{step} / 2 - ha_", "0", top, 6, let=seg, count="ns_ + 1"), W("a", "ha_", "0", "wy", 1, let=hole, count="ns_", hide="bottom left right"), W("a", "ha_", "wy + sl", top, 1, let=hole, count="ns_", hide="top left right"), W("180", "hd", "dr_", top, 3, let=dict(k="0"), hide="top left right"), bent_wall("r", "r", "0.24 * r", 0, 180, "0", "hb", 14, s=F_, levels=FAR, let=dict(k="0"), hide="top bottom back"),
            # a stone frame, a finger proud, round each opening and the door; two weathered courses at its foot
            *[stone_(lambda m, lv, **q: box("2 * r * sin(ha_) + 0.16", 0.07, "0.10", polar("r - 0.02", "a", y), m, lv, turn=[0, "a", 0], **q), s=F_, levels=NEAR, let=hole, count="ns_") for y in ("wy - 0.07", "wy + sl")],
            stone_(lambda m, lv, **q: lathe([["r - 0.05", 0.0], ["1.09 * r", 0.0], ["1.085 * r", "0.40 * r"], ["1.04 * r", "0.44 * r"], ["1.035 * r", "1.42 * r"], ["r - 0.004", "1.50 * r"], ["r - 0.05", "1.50 * r"]], [0, 0, 0], m, lv, sweep="360 - 2 * hd", turn=[0, "90 + hd", 0], **q), s=F_),
            box("0.24 * r", "sl", 0.02, polar("r + 0.006", "a", "wy"), "ebonised", FAR, let=hole, count="ns_", turn=[0, "a", 0], hide="back left right top bottom"), box("2 * r * sin(hd)", "dr_", 0.02, [0, 0, "-r * cos(hd) - 0.13"], "ebonised", FAR, turn=[0, 180, 0], hide="back left right top bottom"),
            stone_(lambda m, lv, **q: cyl("r - 0.05", 0.12, [0, "-0.12", 0], m, lv, **q), s=F_)]


def wall_corner():
    """The corner of a rampart that carries the turret: two leaning faces, the roll at their head, the parapet that runs up to it on both sides."""
    c, L = "0.7071", "wl_"
    F_, out = FACE(), []
    for sg, yaw in ((1, 45), (-1, -45)):
        far_t, far_b, tip_t, tip_b = [f"{sg} * {c} * {L}", "up", f"0 - {c} * {L}"], [f"{sg} * {c} * ({L} + bt_)", 0, f"{c} * (bt_ - {L})"], [0, "up", 0], [0, 0, "1.4142 * bt_"]
        path = [tip_b, far_b, tip_t, far_t] if sg == 1 else [far_b, tip_b, far_t, tip_t]
        u = ["0 - bt_", L, "0", L] if sg == 1 else [f"3 - {L}", "3 + bt_", f"3 - {L}", "3"]
        out += [stone_(lambda m, lv, **q: shell(2, path, 0.9, [0, 0, 0], m, lv, **q), s=F_, levels=ALL, points=[[u[0], 0], [u[1], 0], [u[2], "up"], [u[3], "up"]], steps=1, flat=True, hide="top bottom left right back"),
                stone_(lambda m, lv, **q: prism(f"{L} - 0.8 * r", [["-0.55", "-0.1"], ["0", "-0.1"], ["0", "1.21 * r"], ["-0.55", "1.32 * r"]], [f"{sg} * {c} * ({L} + 0.8 * r) / 2 - {sg} * 0.03", "up", f"0 - {c} * ({L} + 0.8 * r) / 2 - 0.03"], m, lv, turn=[0, f"{yaw} - 90", 0], grain="x", **q), s=FACE("_dark"), levels=ALL)]
    out.append(stone_(lambda m, lv, **q: part("tube", m, lv, [0, "up - 0.36 * r", 0], points=arc("0.02", "0", "0.27 * r", -90, 90, 8) + [["-0.1", "0.27 * r"], ["-0.1", "-0.27 * r"]], path=[[f"{c} * {L}", 0, f"0 - {c} * {L}"], [0, 0, 0], [f"0 - {c} * {L}", 0, f"0 - {c} * {L}"]], **q), s=FACE("_dark"), levels=MID))
    out += [stone_(lambda m, lv, **q: upright([[0, 0], [f"{c} * {L}", f"{c} * {L}"], [f"0 - {c} * {L}", f"{c} * {L}"]], 0.12, [0, "up - 0.12", 0], m, lv, **q), s=FACE("_dark"), levels=ALL), flat_wall(f"0.1 - {c} * {L}", f"{c} * {L} - 0.1", 0, "up - 0.06", f"{c} * {L} - 0.10", 0.3, "180", s=dict(material=["castle_rubble"], pick="0"), levels=ALL, let=dict(k="0"), hide="back top bottom")]
    return [when_("up > 0.3", out)]


def lifted_by(parts, dy):
    return [{**p, "at": [p["at"][0], f"({p['at'][1]}) + {dy}", p["at"][2]]} for p in flat_list(parts)]


def board_sentry():
    t, a = 0.035, "(0.5 * bw)"
    posts = box(0.09, "bh", 0.09, [f"(i % 2 == 0 ? -1 : 1) * ({a} - 0.045)", 0.12, f"(i < 2 ? 1 : -1) * ({a} - 0.045)"], "wood", ALL, count=4, grain="y", round=0.006)
    planks = [box(t, "bh - 0.1", "bw - 0.10", [f"(i == 0 ? -1 : 1) * ({a} - 0.02)", 0.16, 0], "wood", ALL, count=2, grain="y"), box("bw - 0.10", "bh - 0.1", t, [0, 0.16, f"-({a} - 0.02)"], "wood", ALL, grain="y"), box("0.17", "bh - 0.1", t, [f"(i == 0 ? -1 : 1) * ({a} - 0.13)", 0.16, f"{a} - 0.02"], "wood", ALL, count=2, grain="y"), box("bw - 0.1", 0.3, t, [0, "bh - 0.18", f"{a} - 0.02"], "wood", ALL, grain="x"),
              box(0.008, "bh - 0.12", 0.004, [f"(i % 2 == 0 ? -1 : 1) * ({a} + 0.0005)", 0.16, f"(floor(i / 2) - 3) * bw / 7.4"], "ebonised", NEAR, count=14, turn=[0, "i % 2 == 0 ? -90 : 90", 0], hide="back top bottom")]
    R, yr = "(0.5 * bw + 0.17)", "0.12 + bh"
    roof = [sheet(0.05, [[f"-{R}", yr, R], [R, yr, R], [0.03, "h - 0.22", 0.03], [-0.03, "h - 0.22", 0.03]], [0, 0, 0], "shingles", ALL, count=4, turn=[0, "i * 90", 0]), box(f"2 * {R} - 0.04", 0.05, f"2 * {R} - 0.04", [0, f"{yr} - 0.03", 0], "wood", ALL), cyl(0.05, 0.16, [0, "h - 0.27", 0], "wood", MID, top=0.03), ball(0.055, [0, "h - 0.075", 0], "wood", MID)]
    return [box("bw + 0.06", 0.12, "bw + 0.06", [0, 0, 0], "wood", ALL, grain="x", round=0.01), posts, planks, roof, box(0.16, 0.16, 0.02, [f"(i == 0 ? -1 : 1) * ({a} + 0.006)", 1.6, 0], "ebonised", MID, count=2, turn=[0, "i == 0 ? -90 : 90", 0], hide="back left right top bottom"), box("bw - 0.12", 0.04, 0.3, [0, 0.55, f"-({a} - 0.19)"], "wood", NEAR, grain="x")]


sentry_box = recipe("sentry_box", "Sentry box", M + "stone turrets 1.60 to 2.20 m across and 3 to 4 m high on a corbel of 1.50 m, walls of 20 to 30 cm, slits of 10 to 20 cm; boxes of boards of 90 cm to 1.20 m square and 2.40 to 3 m high", ["form == 0 && up > 0.3 ? max(w, 1.42 * (wl_ + bt_)) : w", "h + (form == 0 ? up : 0)", "form == 0 && up > 0.3 ? max(w, 1.42 * (wl_ + bt_)) : w"],
    [length("w", "Largura", "Width", 2.9, 1.3, 4, "r"), length("h", "Altura da guarita", "Height of the box", 5.1, 2.9, 6.5, "y"), length("up", "Canto do muro embaixo dela", "Corner of the wall under it", 6, 0, 10, step=0.1, when="form == 0"), choice("form", "Tipo", "Kind", "stone", ("stone", "Guarita de pedra", "Stone turret"), ("boards", "De tábuas", "Of boards")), count("ns_", "Seteiras", "Slits", 5, 3, 7, "form == 0"), choice("face", "Pedra", "Stone", "render", ("render", "Alvenaria com limo", "Mossy masonry"), ("brick", "Tijolo", "Brick"), ("stone", "Pedra esquadrejada", "Squared stone"), when="form == 0"), WOOD(when="form == 1"), stuff("shingles", "Telhado", "Roof", "shingles_old", "roofing slate", "form == 1")],
    [when_("form == 0", [lifted_by(stone_sentry(), "up"), wall_corner()]), when_("form == 1", board_sentry())], dict(r="w / 2.94", hb="h - 1.63 * r", wy="max(1.1, 1.7 * r)", bt_="up / 6.5", wl_="1.5 * r + 3.4", hd="atan2(0.36, r)", dr_="min(1.95, hb - 0.75 * r)", sl="clamp(0.70 * r, 0.25, hb - 0.6 * r - wy - 0.1)", ha_="atan2(0.12 * r, r)", uk="6.2832 * r / 360", fs="4.8", ns="1", bw="min(w - 0.36, 1.25)", bh="h - 0.12 - 0.55 * bw - 0.22"), below="form == 0 && up < 2.64 * r ? 2.64 * r - up : 0", over=0.9, loose=True,
    anchors=[anchor("guard", "stand", [0, "form == 0 ? up : 0.12", 0], 0)], facts=[fact("slits", "Seteiras", "Slits", "ns_", when="form == 0")])

save(sentry_box)


# ------------------------------------------------------------------ watchtower: the Roman one of plaster and timber, and the stone one
def plastered(tail=""):
    return dict(material=["whitewash_blocks"], pick="0")


def straight_tower(rb, wall_, last, doors_=True):
    """Four plain storeys of wall with small slits; the door on the front face."""
    odd = "0.002 * (q % 2)"
    out = [flat_wall(f"-{rb} + {odd}", f"{rb} - {odd}", "0", "fs", rb, "t_", "q * 90", s=wall_, let=dict(q="i + 1", k="0"), count=3, off="q * 7.3", hide="top bottom"), flat_wall(f"i == 0 ? -{rb} : 0.62", f"i == 0 ? -0.62 : {rb}", "0", "fs", rb, "t_", s=wall_, let=dict(k="0"), count=2, hide="top bottom"), flat_wall("-0.62", "0.62", "2.15", "fs", rb, "t_", s=wall_, let=dict(k="0"), hide="top left right"),
           flat_wall(f"-{rb}", rb, "0", "fs", rb, "t_", "q * 90", s=wall_, levels=FAR, let=dict(q="i", k="0"), count=4, off="q * 7.3", hide="top bottom left right back")]
    return out


def ladders(rb, last, w_="0.42"):
    """Floors of boards with a hatch, a ladder from each to the next."""
    q = f"({rb} - t_ + 0.04)"
    hatch = [["-0.35", "-0.35"], ["0.35", "-0.35"], ["0.35", "0.35"], ["-0.35", "0.35"]]
    return [prism(0.08, [[f"-{q}", f"-{q}"], [q, f"-{q}"], [q, q], [f"-{q}", q]], [0, "(i + 1) * fs - 0.04", 0], "wood", NEAR, count=last, turn=[-90, 0, 0], holes=[[[f"{a} + 0.45 * {q}", f"{b} + 0.45 * {q}"] for a, b in hatch]]), box(0.14, 0.2, f"2 * {q}", [f"(i % 3 - 1) * 0.62 * {q}", "(floor(i / 3) + 1) * fs - 0.28", 0], "wood", NEAR, count=f"3 * {last}", hide="front back"),
            bar(0.028, [[f"0.45 * {q} + (i % 2 - 0.5) * 0.44", 0, f"-0.45 * {q} + 0.9"], [f"0.45 * {q} + (i % 2 - 0.5) * 0.44", "fs + 0.8", f"-0.45 * {q} - 0.08"]], [0, "floor(i / 2) * fs", 0], "wood", NEAR, count=f"2 * {last}"), box(0.42, 0.045, 0.03, [f"0.45 * {q}", "floor(i / nr_) * fs + (i % nr_ + 1) * (fs + 0.4) / (nr_ + 1)", f"-0.45 * {q} + 0.9 - 0.98 * (i % nr_ + 1) * (fs + 0.4) / (nr_ + 1) / (fs + 0.8)"], "wood", NEAR, let=dict(nr_="round(fs / 0.3)"), count=f"round(fs / 0.3) * {last}")]


def roman_tower():
    W, brick = plastered(), "terracotta"
    rb = "rb"
    q4 = dict(q="i % 4")
    # each slit: a hole 17 cm wide in the plaster, tiles above and below, a T of brick
    hole = dict(q="i % 4", k="1 + floor(i / 4)", y="k * fs + 0.24 * fs")
    plain = "!(q == 0 && k == 1)"
    n4 = "4 * (nt - 1)"
    odd = "0.002 * (q % 2)"
    walls_ = [flat_wall(f"(i % 8 < 4) ? -rb + {odd} : 0.09", f"(i % 8 < 4) ? -0.09 : rb - {odd}", "k * fs", "(k + 1) * fs", "rb", "t_", "q * 90", s=W, let=dict(q="i % 4", k="1 + floor(i / 8)"), count="8 * (nt - 1)", off="q * 7.3", hide="top bottom", when=plain), flat_wall("-0.09", "0.09", "k * fs", "y", "rb", "t_", "q * 90", s=W, let=hole, count=n4, off="q * 7.3", hide="left right bottom", when=plain), flat_wall("-0.09", "0.09", "y + 0.52", "(k + 1) * fs", "rb", "t_", "q * 90", s=W, let=hole, count=n4, off="q * 7.3", hide="left right top", when=plain),
              flat_wall("i == 0 ? -rb : 0.55", "i == 0 ? -0.55 : rb", "fs", "2 * fs", "rb", "t_", s=W, let=dict(k="1"), count=2, hide="top bottom"), flat_wall("-0.55", "0.55", "fs", "1.22 * fs", "rb", "t_", s=W, let=dict(k="1"), hide="left right bottom"), flat_wall("-0.55", "0.55", "1.22 * fs + 1.62", "2 * fs", "rb", "t_", s=W, let=dict(k="1"), hide="left right top"),
              flat_wall("-rb", "rb", "k * fs", "(k + 1) * fs", "rb", "t_", "q * 90", s=W, levels=FAR, let=dict(q="i % 4", k="1 + floor(i / 4)"), count=n4, off="q * 7.3", hide="top bottom left right back"),
              box(0.17, 0.5, 0.02, on_face("0", "y", "rb + 0.012", "q * 90"), "ebonised", FAR, let=hole, count=n4, turn=[0, "q * 90", 0], hide="back left right top bottom", when=plain), box(0.3, "0.56", 0.02, on_face("0", "y - 0.02", "rb - 0.5", "q * 90"), "ebonised", MID, let=hole, count=n4, turn=[0, "q * 90", 0], hide="back left right top bottom", when=plain),
              box("e == 0 ? 0.52 : 0.28", 0.075, 0.05, on_face("0", "e == 0 ? y + 0.52 : y - 0.08", "rb - 0.012", "q * 90"), brick, MID, let={**{a: b.replace("i ", "floor(i / 2) ") for a, b in hole.items()}, "e": "i % 2"}, count=f"2 * {n4}", turn=[0, "q * 90", 0], hide="back", when=plain)]
    yw_, za = "(1.22 * fs)", "(1.22 * fs + 1.2)"
    window = [prism(0.05, [*arc("0", "0", 0.62, 0, 180, 10), *arc("0", "0", 0.54, 180, 0, 10)], [0, f"{yw_} + 1.55", "rb + 0.006"], "terracotta", MID), box(1.24, 0.08, 0.12, [0, f"{yw_} - 0.08", "rb + 0.02"], brick, MID, hide="back"), box("1.12", 1.62, 0.02, [0, yw_, "rb - 0.45"], "ebonised", MID, hide="back left right top bottom"), box(1.1, 1.62, 0.02, [0, yw_, "rb + 0.012"], "ebonised", FAR, hide="back left right top bottom"),
              box(0.09, 1.62, 0.12, ["(i == 0 ? -1 : 1) * 0.505", yw_, "rb - 0.06"], "wood", MID, count=2), box(0.92, 0.09, 0.12, [0, f"{yw_} + (i == 0 ? 0 : 1.53)", "rb - 0.06"], "wood", MID, count=2), box(0.05, 1.44, "0.44", ["(i == 0 ? -1 : 1) * 0.48", f"{yw_} + 0.09", "rb + 0.14"], "wood", MID, count=2, grain="y"), tube(0.02, [["-0.46", 0.75, "-0.05"], ["0.46", 0.75, "-0.05"]], [0, yw_, "rb"], "iron_wrought", NEAR)]
    door = [box("0.13", 2.02, 0.2, ["(i == 0 ? -1 : 1) * 0.555", 0.1, "rb - 0.09"], "wood", MID, count=2, grain="y"), box(1.24, 0.14, 0.2, [0, 2.02, "rb - 0.09"], "wood", MID, grain="x"), leaf_of_planks("0.97", "0.10", "2.01", "rb - 0.13", 5, moves="door", x0="-0.485", straps=2), stone_(lambda m, lv, **q: box("1.7", 0.1, 0.7, [0, 0, "rb + 0.28"], m, lv, round=0.02, **q), s=dict(material=["castle_trim"], pick="0")), box(1.0, 1.95, 0.02, [0, 0.1, "rb + 0.012"], "wood", FAR, hide="back left right top bottom")]
    # the top storey: set back a hand, doors onto the gallery
    up = "(nt * fs)"
    top = [box("(ru - 0.45)", "hu", "t2", on_face("(i % 2 == 0 ? -1 : 1) * (ru + 0.45) / 2", up, "ru - t2 / 2", "floor(i / 2) * 90"), "whitewash_blocks", MID, count=8, turn=[0, "floor(i / 2) * 90", 0], joined=True, grain="x"), box(0.9, "hu - 1.95", "t2", on_face("0", f"{up} + 1.95", "ru - t2 / 2", "i * 90"), "whitewash_blocks", MID, count=4, turn=[0, "i * 90", 0], joined=True, grain="x"), box("2 * ru", "hu", "2 * ru", [0, up, 0], "whitewash_blocks", FAR, joined=True, grain="x"),
           box(0.88, 1.9, 0.02, on_face("0", up, "ru + 0.012", "i * 90"), "ebonised", FAR, count=4, turn=[0, "i * 90", 0], hide="back left right top bottom"), prism(0.05, [[-0.52, 0], [-0.46, 0], *arc("0", "1.5", 0.46, 180, 0, 8), [0.46, 0], [0.52, 0], *arc("0", "1.5", 0.52, 0, 180, 8)], on_face("0", up, "ru + 0.012", "i * 90"), "terracotta", MID, count=4, turn=[0, "i * 90", 0]), box(0.84, 1.88, 0.05, on_face("0.05", up, "ru - 0.16", "i * 90"), "wood", MID, count=4, turn=[0, "i * 90", 0], grain="y")]
    # the gallery on its struts
    go, yd_, np_ = "(ru + 1.12)", f"({up})", "5"
    per = {"q": "floor(i / 5) % 4", "u": f"((i % 5) / 4 - 0.5) * (2 * rb - 0.24)"}
    X = {"q": "floor(i / 5) % 4", "u": f"((i % 5) + 0.5 - 2.5) * 2 * {go} / 5", "bw_": f"2 * {go} / 5"}
    gallery = [box(0.13, 0.17, "go_ - rb + 0.5", on_face("u", f"{yd_} - 0.25", "(go_ + rb - 0.5) / 2", "q * 90"), "wood", MID, let={**per, "go_": go}, count=20, turn=[0, "q * 90", 0], grain="z"), prism(0.11, [["rb - 0.03", -1.22], [f"{go} - 0.10", -0.25], [f"{go} - 0.32", -0.25], ["rb - 0.03", -1.02]], on_face("u", yd_, "0", "q * 90"), "wood", MID, let=per, count=20, turn=[0, "q * 90 - 90", 0], grain="x"),
               *[prism(0.05, [[f"-{go}", f"-{go}"], [go, f"-{go}"], [go, go], [f"-{go}", go]], [0, f"{yd_} - 0.055", 0], "wood", ALL, turn=[-90, 0, 0])], box(f"2 * {go} + 0.02", 0.16, 0.05, on_face("0", f"{yd_} - 0.19", f"{go} - 0.02", "i * 90"), "wood", ALL, count=4, turn=[0, "i * 90", 0], grain="x"),
               box(0.10, 1.12, 0.10, on_face(f"((i % 5) - 2.5) * 2 * {go} / 5", f"{yd_} - 0.03", f"{go} - 0.06", "floor(i / 5) * 90"), "wood", MID, count=20, turn=[0, "floor(i / 5) * 90", 0], grain="y"), box(f"2 * {go}", 0.09, 0.11, on_face("0", f"{yd_} + (i < 4 ? 1.03 : 0.10)", f"{go} - 0.06", "i * 90"), "wood", ALL, count=8, turn=[0, "i * 90", 0], grain="x"),
               prism(0.05, [["-bw_ / 2 + 0.04", 0.16], ["-bw_ / 2 + 0.12", 0.16], ["bw_ / 2 - 0.04", 1.04], ["bw_ / 2 - 0.12", 1.04]], on_face("u", yd_, f"{go} - 0.05", "q * 90"), "wood", MID, let=X, count=20, turn=[0, "q * 90", 0], grain="x"), prism(0.05, [["bw_ / 2 - 0.12", 0.16], ["bw_ / 2 - 0.04", 0.16], ["-bw_ / 2 + 0.12", 1.04], ["-bw_ / 2 + 0.04", 1.04]], on_face("u", yd_, f"{go} - 0.09", "q * 90"), "wood", MID, let=X, count=20, turn=[0, "q * 90", 0], grain="x"),
               box(f"2 * {go}", 0.9, 0.03, on_face("0", f"{yd_} + 0.12", f"{go} - 0.06", "i * 90"), "wood", FAR, count=4, turn=[0, "i * 90", 0], when="i > 9")]
    R, y0 = f"({go} + 0.32)", f"({up} + hu - 0.30)"
    roof = [sheet(0.12, [[f"-{R}", y0, R], [R, y0, R], [0.05, "h - 0.62", 0.05], [-0.05, "h - 0.62", 0.05]], [0, 0, 0], "shingles", ALL, count=4, turn=[0, "i * 90", 0]), tube(0.075, [[f"{R} + 0.03", f"{y0} + 0.05", f"{R} + 0.03"], [0.03, "h - 0.56", 0.03]], [0, 0, 0], "shingles", MID, count=4, turn=[0, "i * 90", 0]), cyl(0.3, 0.16, [0, "h - 0.66", 0], "shingles", ALL, top=0.12), cyl(0.025, 0.55, [0, "h - 0.55", 0], "iron_wrought", ALL),
            box(0.09, 0.11, f"{R} * 1.0 - 0.1", [f"((i % 6) - 2.5) * 2 * {R} / 6.4", f"{y0} - 0.06", 0], "wood", NEAR, count=6, when="i > 9"), box(f"2 * {R} - 0.1", 0.12, 0.06, on_face("0", f"{y0} - 0.12", f"{R} - 0.06", "i * 90"), "wood", MID, count=4, turn=[0, "i * 90", 0], grain="x"), prism(0.012, [[0, 0], [0.42, 0.05], [0.42, 0.20], [0.12, 0.16], [0, 0.22]], [0, "h - 0.24", 0], "iron_wrought", MID)]
    soffit = upright([[f"-{R} + 0.1", f"-{R} + 0.1"], [f"{R} - 0.1", f"-{R} + 0.1"], [f"{R} - 0.1", f"{R} - 0.1"], [f"-{R} + 0.1", f"{R} - 0.1"]], 0.03, [0, f"{y0} - 0.02", 0], "wood", ALL)
    return [straight_tower("rb", W, "nt"), walls_, window, door, top, gallery, roof, soffit, ladders("rb", "nt")]


def stone_tower():
    odd = "0.002 * (q % 2)"
    yb_, ru2 = "(nt * fs)", "(rb - 0.75)"
    return [straight_tower("rb", None, "nt"), flat_storeys(f"rb - {odd}", "rb", "t_", "q * 90", "1", faces="4", last="nt"), gate_arch("0.5", "1.45", "rb + 0.02", 0.6, "1.24", "2.05", y0="0.1", stones=9, ring_=0.3), far_door("0.5", "1.45", "rb + 0.46", "0.1"), leaf_of_planks("0.99", "0.10", "2.05", "rb - 0.66", 5, moves="door", x0="-0.495", straps=2),
            *[stone_(lambda m, lv, **q: shell(2, [[a, 0, "rb + 0.42"], [b, 0, "rb + 0.42"], [c, "1.05 * fs", "rb"], [e_, "1.05 * fs", "rb"]], 0.3, [0, 0, 0], m, lv, **q), s=S("_foot"), levels=ALL, flat=True, steps=1, points=[[a, 0], [b, 0], [c, 4.8], [e_, 4.8]], turn=[0, yaw, 0], hide="back bottom")
              for yaw, a, b, c, e_ in ((90, "-rb - 0.42", "rb + 0.42", "-rb", "rb"), (180, "-rb - 0.42", "rb + 0.42", "-rb", "rb"), (270, "-rb - 0.42", "rb + 0.42", "-rb", "rb"), (0, "-rb - 0.42", "-0.62", "-rb", "-0.62"), (0, "0.62", "rb + 0.42", "0.62", "rb"))],
            quoins("rb", "rb", "1.05 * fs", f"{yb_} - 1.2"),
            machicoles_flat("rb + 0.38", "rb", "0.5", f"{yb_} - 1.15", "1.0", "max(4, round(2 * rb / 0.72))", "q * 90", "4"), battlements_flat("rb + 0.55", f"rb + 0.55 - {odd}", yb_, "max(3, round((2 * rb + 1.1) / 1.45 + 0.32))", "q * 90", "4", inner=f"rb + 0.55 - {PT}"), stone_(lambda m, lv, **q: box("2 * rb + 0.7", 0.24, "2 * rb + 0.7", [0, f"{yb_} - 0.2", 0], m, lv, joined=True, grain="x", **q), s=S("_dark"), levels=ALL),
            stone_(lambda m, lv, **q: box(f"2 * {ru2}", "hu", f"2 * {ru2}", [0, yb_, 0], m, lv, joined=True, grain="x", hide="bottom", **q), s=S(), levels=ALL), quoins(ru2, ru2, yb_, f"{yb_} + hu"), box(0.42, 0.62, 0.02, on_face("(i % 2 - 0.5) * 1.5", f"{yb_} + 0.52 * hu", f"{ru2} + 0.012", "floor(i / 2) * 90"), "ebonised", ALL, count=8, turn=[0, "floor(i / 2) * 90", 0], hide="back left right top bottom"), stone_(lambda m, lv, **q: box("i % 2 == 0 ? 0.74 : 0.62", 0.14, 0.12, on_face("(floor(i / 2) % 2 - 0.5) * 1.5", f"{yb_} + 0.52 * hu + (i % 2 == 0 ? 0.62 : -0.14)", f"{ru2} - 0.01", "floor(i / 4) * 90"), m, lv, turn=[0, "floor(i / 4) * 90", 0], count=16, hide="back", **q), s=Q(), levels=MID), box(0.9, 1.9, 0.05, [0, yb_, f"-{ru2} - 0.01"], "wood", ALL, grain="y"),
            [sheet(0.12, [[f"-{ru2} - 0.45", f"{yb_} + hu + 0.10", f"{ru2} + 0.45"], [f"{ru2} + 0.45", f"{yb_} + hu + 0.10", f"{ru2} + 0.45"], [0.05, "h - 0.75", 0.05], [-0.05, "h - 0.75", 0.05]], [0, 0, 0], "tiles", ALL, count=4, turn=[0, "i * 90", 0]), tube(0.09, [[f"{ru2} + 0.46", f"{yb_} + hu + 0.16", f"{ru2} + 0.46"], [0.03, "h - 0.68", 0.03]], [0, 0, 0], "tiles", MID, count=4, turn=[0, "i * 90", 0]), box(0.09, 0.12, 0.62, on_face(f"((i % 7) - 3) * {ru2} / 3.1", f"{yb_} + hu - 0.01", f"{ru2} + 0.12", "floor(i / 7) * 90"), "wood", NEAR, count=28, turn=[0, "floor(i / 7) * 90", 0], grain="z"), box(f"2 * {ru2} + 0.86", 0.05, f"2 * {ru2} + 0.86", [0, f"{yb_} + hu + 0.06", 0], "wood", ALL), box(0.4, 0.62, 0.4, [0, "h - 0.95", 0], "castle_rubble", ALL), cyl(0.02, 0.36, [0, "h - 0.36", 0], "iron_wrought", ALL)], ladders("rb", "nt")]


watchtower = recipe("watchtower", "Watchtower", M + "Roman frontier towers 4 to 7 m square and 9 to 12 m high with a gallery of about 1 m; stone towers 5 to 9 m square and 12 to 25 m high, walls of 60 cm to 1.50 m", ["form == 0 ? 2 * go_ + 0.68 : 2 * rb + 1.14", "h", "form == 0 ? 2 * go_ + 0.68 : 2 * rb + 1.14"],
    [length("w", "Largura do corpo", "Width of the body", 5, 4, 8, "r"), H_(12.4, 9.5, 24), choice("form", "Tipo", "Kind", "roman", ("roman", "Romana, rebocada", "Roman, plastered"), ("stone", "De pedra, com mata-cães", "Stone, machicolated")), {**WALL("rubble"), "when": "form == 1"}, choice("opening", "Seteiras", "Slits", "lancet", ("lancet", "Estreitas", "Narrow"), ("cross", "Em cruz", "With a cross"), when="form == 1"), WOOD("planks_tarred"), stuff("shingles", "Telhado de madeira", "Shingle roof", "shingles_old", "roofing slate", "form == 0"), stuff("tiles", "Telhas", "Tiles", "tile_flat_old", "roofing clay", "form == 1")],
    [when_("form == 0", roman_tower()), when_("form == 1", stone_tower())], dict(rb="w / 2", t_="form == 0 ? 0.55 : 0.9", hu="form == 0 ? 2.3 : clamp(0.24 * h, 2.8, 5)", ru="rb - 0.10", t2="0.35", go_="ru + 1.12", rf="form == 0 ? 0.66 * (go_ + 0.32) + 0.62 - 0.30 : 0.5 * rb + 0.85", nt="max(2, round((h - hu - rf) / (form == 0 ? 2.75 : 4)))", fs="(h - hu - rf) / nt", ns="nt", ow="0.60", oh="clamp(0.42 * fs, 1.3, 1.95)", sill="0.34 * fs"), over=0.36, loose=True,
    moving=[dict(id="door", name=two("Porta", "Door"), kind="hinge", axis=[0, 1, 0], at=["form == 0 ? -0.485 : -0.495", 0, "form == 0 ? rb - 0.13 : rb - 0.66"], open=-92, seconds=1.6)], anchors=[anchor("door", "stand", [0, 0, "rb + 1.4"], 180), anchor("lookout", "stand", ["form == 0 ? 0 : 1.2", "nt * fs", "form == 0 ? ru + 0.6 : rb - 0.35"], 0)], facts=[fact("lookout", "Altura da vigia", "Height of the lookout", "nt * fs", "m")])

save(watchtower)


# ------------------------------------------------------------------ palisade: a run of split trunks, a walk behind them, a gate
STAKES = ["trunk_grey", "planks_grey", "trunk_grey", "planks_grey"]


def stakes(count, x, let=None, when=None, z="0.0"):
    """Trunks split in two, sharpened with the axe: none stands quite upright, none is as high as its neighbour. Their rings: foot, middle, shoulder, one cut, the point."""
    L = dict(let or {}, r_="i * 7.3 + 1", wd="sw * (0.94 + 0.16 * rand(r_))", hh="h - 0.42 * rand(r_ + 1)", cut_="0.34 + 0.2 * rand(r_ + 2)", lx="0.13 * (rand(r_ + 3) - 0.5)", lz="0.05 * (rand(r_ + 4) - 0.5)", tx="0.3 * wd * (rand(r_ + 5) - 0.5)", th="0.74 + 0.2 * rand(r_ + 6)")
    pick = "rand(r_ + 7) < 0.62 ? 0 : 1"
    k = dict(let=L, count=count, turn=[0, "(rand(r_ + 8) < 0.5 ? 0 : 180) + 16 * (rand(r_ + 9) - 0.5)", 0], pick=pick, **(dict(when=when) if when else {}))
    path = [[0, 0, 0], ["0.4 * lx + 0.012 * (rand(r_ + 10) - 0.5)", "0.45 * hh", "0.4 * lz"], ["lx", "hh - cut_", "lz"], ["lx + 0.45 * tx", "hh - 0.42 * cut_", "lz"], ["lx + tx", "hh", "lz - 0.02"]]
    ring = [["wd / 2 * 1.04", "wd / 2 * th * 1.03"], ["wd / 2 * (0.95 + 0.07 * rand(r_ + 11))", "wd / 2 * th"], ["wd / 2", "wd / 2 * th * 0.97"], ["wd * 0.27", "wd * 0.24 * th"], ["0.012", "0.010"]]
    return [skin(path, ring, [x, 0, z], STAKES[:2], NEAR, around=9, steps=1, grain="y", **k), skin([path[0], path[2], path[4]], [ring[0], ring[2], ring[4]], [x, 0, z], STAKES[:2], [1, 1], around=6, steps=1, grain="y", **k), skin([path[0], path[2], path[4]], [ring[0], ring[2], ring[4]], [x, 0, z], STAKES[:2], FAR, around=4, steps=1, square=0.2, grain="y", **k)]


def palisade_parts():
    out = [stakes("ns_", "x_", let=dict(x_="-len / 2 + (i + 0.5) * len / ns_"), when="!gated || abs(x_) > gw / 2 + 0.17")]
    side = dict(sd="i % 2 == 0 ? -1 : 1", ln="gated ? len / 2 - gw / 2 : len / 2")
    rails = lambda y, lv: box("ln", 0.17, 0.075, ["sd * (len / 2 - ln / 2)", y, "-sw * 0.5 - 0.02"], "planks", lv, let=side, count=2, grain="x", round=0.008)
    out += [rails("0.30 * h", MID), rails("0.72 * h", MID), cyl(0.014, 0.05, ["-len / 2 + (floor(i / 2) + 0.5) * len / ns_", "(i % 2 == 0 ? 0.30 : 0.72) * h + 0.085", "-sw * 0.5 - 0.09"], "iron_wrought", NEAR, count="2 * ns_", turn=[90, 0, 0], when="!gated || abs(-len / 2 + (floor(i / 2) + 0.5) * len / ns_) > gw / 2 + 0.17")]
    # the walk: posts, beams, a deck of split boards; whoever stands on it sees over the points
    np_, zb = "max(2, round(len / 2.2))", "(-sw * 0.5 - 0.08)"
    px = f"-len / 2 + (i + 0.5) * len / {np_}"
    out += when_("walk", [cyl(0.10, "wy - 0.2", [px, 0, f"{zb} - ww + 0.12"], "trunk_grey", ALL, count=np_, top=0.09, grain="y"), box(0.13, 0.16, "ww + 0.05", [px, "wy - 0.22", f"{zb} - ww / 2"], "planks", MID, count=np_, grain="z", round=0.01), bar(0.045, [[0, "wy - 0.95", 0], [0, "wy - 0.20", 0.62]], [px, 0, f"{zb} - ww + 0.14"], "planks", MID, count=np_),
                          box("len / nb - 0.012", 0.05, "ww + 0.08 * (rand(i) - 0.5)", ["-len / 2 + (i + 0.5) * len / nb", "wy - 0.06 + 0.006 * rand(i + 3)", f"{zb} - ww / 2"], "planks", NEAR, count="nb", grain="z"), box("len", 0.05, "ww", [0, "wy - 0.06", f"{zb} - ww / 2"], "planks", [1, 2], grain="z")])
    # the gate between two heavy posts under a beam
    ps, gh = "(i == 0 ? -1 : 1)", "(h - 0.12)"
    out += when_("gated", [skin([[0, 0, 0], [0, "0.5 * h", 0], [0, "h + 0.42", 0], [0, "h + 0.60", 0]], [[0.17, 0.17], [0.16, 0.165], [0.155, 0.155], [0.02, 0.02]], [f"{ps} * (gw / 2 + 0.02)", 0, 0], "trunk_grey", ALL, around=10, steps=1, count=2, grain="y"),
                           box("gw + 0.9", 0.2, 0.2, [0, "h + 0.10", -0.2], "planks", ALL, grain="x", round=0.02)])
    for sgn, mv in ((-1, "leaf_a"), (1, "leaf_b")):
        X = lambda f, s=sgn: f"{s} * (gw / 2 - 0.17) + {-s} * ({f})"
        lw = "(gw / 2 - 0.19)"
        m = dict(moves=mv, when="gated")
        out += [box(f"{lw} / 5 - 0.008", f"{gh} - 0.05 - 0.10 * rand(i + {3 + sgn})", "0.055", [X(f"(i + 0.5) * {lw} / 5"), 0.07, 0], "planks", MID, count=5, grain="y", round=0.006, **m), box(lw, f"{gh} - 0.12", 0.05, [X(f"{lw} / 2"), 0.07, 0], "planks", FAR, grain="y", **m),
                box(f"{lw} - 0.03", 0.15, 0.06, [X(f"{lw} / 2"), f"(i == 0 ? 0.16 : 0.74) * {gh}", -0.055], "planks", MID, count=2, grain="x", **m), prism(0.05, [[X("0.05"), f"0.16 * {gh} + 0.15"], [X("0.22"), f"0.16 * {gh} + 0.15"], [X(f"{lw} - 0.05"), f"0.74 * {gh}"], [X(f"{lw} - 0.22"), f"0.74 * {gh}"]][::-sgn], [0, 0, -0.055], "planks", MID, grain="x", **m),
                box(f"0.8 * {lw}", 0.05, 0.012, [X(f"0.4 * {lw} - 0.03"), f"(i == 0 ? 0.16 : 0.74) * {gh} + 0.05", 0.033], "iron_wrought", MID, count=2, **m), cyl(0.025, 0.14, [X("-0.03"), f"(i == 0 ? 0.16 : 0.74) * {gh} + 0.005", 0.02], "iron_wrought", NEAR, count=2, **m)]
    out.append(box("gw - 0.5", 0.12, 0.1, [0, "0.45 * h", -0.14], "planks", MID, grain="x", round=0.01, when="gated", moves="bolt"))
    out.append(part("tube", "iron_wrought", NEAR, [f"{ps} * 0.3 * gw", "0.45 * h", -0.03], radius=0.012, path=[[0, 0.16, 0.0], [0, 0.16, -0.06], [0, -0.02, -0.06], [0, -0.02, -0.19], [0, 0.1, -0.19]], count=2, when="gated", let=dict(i_="i"), moves="bolt"))
    out.append(card_("tuft", ["leaf_hedge", "leaf_straw"], "0.4 + 0.3 * rand(i + 5)", "0.16 + 0.22 * rand(i + 9)", "round(len * 14 * weeds)", dict(x="(rand(i * 3 + 1) - 0.5) * len"), ["x", 0, "(i % 3 == 0 ? -1 : 1) * (sw * 0.5 + 0.06 + 0.1 * rand(i * 5))"], [0, "360 * rand(i * 7)", 0], levels=MID, pick="rand(i + 12) < 0.25 ? 1 : 0", when="!gated || abs(x) > gw / 2 + 0.2"))
    return out


palisade = recipe("palisade", "Palisade", M + "trunks of 18 to 35 cm split in two and sharpened, 2.50 to 4 m high above the ground, set close together; walk of 80 cm to 1.20 m about 1.30 m below the points; gate of 2.40 to 3.50 m", ["len", "h", "walk ? 2 * (ww + sw * 0.5 + 0.16) : sw + 0.34"],
    [H_(3, 1.6, 4.5), length("sw", "Largura dos troncos", "Width of the trunks", 0.27, 0.16, 0.4, step=0.01), switch("walk", "Passadiço atrás", "Walk behind", False), length("ww", "Largura do passadiço", "Width of the walk", 1, 0.7, 1.6, step=0.05, when="walk"), switch("gate", "Portão", "Gate", False), length("gw_", "Largura do portão", "Width of the gate", 2.8, 2, 3.6, step=0.1, when="gate"),
     ratio("weeds", "Mato no pé", "Weeds at the foot", 0.5), stuff("planks", "Tábuas", "Boards", "planks_grey", "wood")],
    palisade_parts(), dict(ns_="max(1, round(len / (sw * 0.97)))", nb="max(2, round(len / 0.24))", wy="max(0.5, h - 1.3)", gw="min(gw_, len - 0.9)", gated="gate && len > 2.9"), over=0.62, loose=True,
    corner=[skin([[0, 0, 0], [0, "0.5 * h", 0], [0, "h - 0.52", 0], [0.02, "h - 0.12", 0]], [["sw * 0.53", "sw * 0.53"], ["sw * 0.52", "sw * 0.52"], ["sw * 0.5", "sw * 0.5"], [0.015, 0.015]], [0, 0, 0], "trunk_grey", ALL, around=9, steps=1, grain="y")],
    end=[skin([[0, 0, 0], [0, "0.5 * h", 0], [0, "h - 0.52", 0], [0.02, "h - 0.12", 0]], [["sw * 0.53", "sw * 0.53"], ["sw * 0.52", "sw * 0.52"], ["sw * 0.5", "sw * 0.5"], [0.015, 0.015]], ["-sw * 0.3", 0, 0], "trunk_grey", ALL, around=9, steps=1, grain="y")],
    moving=[dict(id="bolt", name=two("Tranca", "Bar"), kind="slide", axis=[0, 1, 0], at=[0, 0, 0], open=0.16, seconds=0.8, when="gated"), dict(id="leaf_a", name=two("Portão", "Gate"), kind="hinge", axis=[0, 1, 0], at=["-gw / 2 + 0.14", 0, 0], open=95, seconds=2.4, when="gated"), {"id": "leaf_b", "with": "leaf_a", "name": two("Portão", "Gate"), "kind": "hinge", "axis": [0, 1, 0], "at": ["gw / 2 - 0.14", 0, 0], "open": -95, "seconds": 2.4, "when": "gated"}],
    facts=[fact("trunks", "Troncos no trecho", "Trunks in the run", "ns_")])

save(palisade)


# ------------------------------------------------------------------ moat: still green water between the foot of a wall and a grass bank, straight or round a corner
def moat_parts():
    st, co = "form == 0", "form == 1"
    X0, X1, Z0, Z1 = "-w / 2", "w / 2", "-dz / 2", "dz / 2"
    xi, zi = "(w / 2 - dd)", "(dz / 2 - dd)"  # corner: the castle stands in the back left corner, its walls at x = xi and z = zi
    F = lambda x0, x1, y0, y1, z, yaw="0", when=None, s=None, **k: flat_wall(x0, x1, y0, y1, z, "0.6", yaw, s=s or S("_foot"), levels=ALL, let=dict(k="0"), hide="bottom", **(dict(when=when) if when else {}), **k)
    wall_ = [when_(st, [F(X0, X1, "wl", "rise", Z0), F(X0, X1, "-deep", "wl", Z0, s=S("_dark"), off="1.3")]), when_(co, [F(X0, xi, "-deep", "rise", zi), F(f"-({zi})", f"-({Z0})", "-deep", "rise", xi, "90")])]
    cap = lambda L_, at, yaw, when: [stone_(lambda m, lv, **q: box(f"({L_}) / max(2, round(({L_}) / 0.9)) - 0.012", 0.16, 0.66, [f"({at[0]}) + (i + 0.5 - max(2, round(({L_}) / 0.9)) / 2) * ({L_}) / max(2, round(({L_}) / 0.9)) * cos({yaw})", "rise - 0.01", f"({at[1]}) - (i + 0.5 - max(2, round(({L_}) / 0.9)) / 2) * ({L_}) / max(2, round(({L_}) / 0.9)) * sin({yaw})"], m, lv, count=f"max(2, round(({L_}) / 0.9))", turn=[0, yaw, 0], round=0.02, **q), s=Q("_dark"), levels=NEAR, when=when), stone_(lambda m, lv, **q: box(L_, 0.16, 0.66, [at[0], "rise - 0.01", at[1]], m, lv, turn=[0, yaw, 0], **q), s=Q("_dark"), levels=[1, 2], when=when)]
    # the plinth the water washes, black and green
    plinth = lambda L_, at, yaw, when: stone_(lambda m, lv, **q: prism(L_, [["-0.1", "-deep"], ["0.24", "-deep"], ["0.16", "wl + 0.16"], ["0.04", "wl + 0.34"], ["-0.1", "wl + 0.34"]], [at[0], 0, at[1]], m, lv, turn=[0, f"{yaw} - 90", 0], grain="x", **q), s=S("_dark"), levels=ALL, when=when)
    out = [wall_, cap("w", ["0", f"{Z0} - 0.27"], "0", st), cap(f"w - dd + 0.05", [f"({X0} + {xi}) / 2 + 0.025", f"{zi} - 0.27"], "0", co), cap("dz - dd - 0.6", [f"{xi} - 0.27", f"({Z0} + {zi} - 0.6) / 2"], "90", co), plinth("w", ["0", Z0], "0", st), plinth("w - dd + 0.2", [f"({X0} + {xi}) / 2 + 0.1", zi], "0", co), plinth("dz - dd + 0.2", [xi, f"({Z0} + {zi}) / 2 + 0.1"], "90", co)]
    # behind the wall, at a corner, the ground of the castle
    out += [upright([[X0, f"-({zi} - 0.55)"], [f"{xi} - 0.55", f"-({zi} - 0.55)"], [f"{xi} - 0.55", f"-({Z0})"], [X0, f"-({Z0})"]], 0.3, [0, "rise - 0.3", 0], "grass", ALL, when=co)]
    # the bank: turf down to the water, mud under it; its edge wanders
    n = 13
    us = [j / (n - 1) for j in range(n)]
    wob = lambda j, a: f"0.32 * (rand({j * 3 + a} + round(w * 3)) - 0.5)" if 0 < j < n - 1 else "0"
    def bank(L0, L1, cut0, cut1, yaw, z, when):
        """From L0 to L1 along x, `cut` what its foot falls short at each end (at a corner)."""
        rows = [(0, "0.0", "0"), (0.30, "0.24 * wl", "1"), (0.62, "0.72 * wl", "1"), (1.0, "1.45 * wl", "1"), (1.6, "-deep", "0")]
        path, uv = [], []
        for r_, (f, y, wv) in enumerate(rows):
            for j, u in enumerate(us):
                x = f"({L0}) + {f} * bk * ({cut0}) + {u:.4f} * (({L1}) - ({L0}) - {f} * bk * (({cut0}) + ({cut1})))"
                o = f"- {f} * bk" + (f" + {wob(j, r_ * 17)}" if wv == "1" else "")
                path.append([x, y, f"({z}) {o}"]); uv.append([x, f"{f} * bk"])
        return shell(n, path, 0.05, [0, 0, 0], "grass", ALL, steps=1, points=uv, turn=[0, yaw, 0], hide="back left right top bottom", when=when)
    out += [bank(X0, X1, "0", "0", 0, Z1, st), bank(X0, X1, "0", "1", 0, Z1, co), bank(f"-({Z1})", f"-({Z0})", "1", "0", 90, X1, co)]
    water = lambda pts, when: upright(pts, 0.04, [0, "wl - 0.04", 0], "water", ALL, when=when)
    out += [water([[X0, f"-({Z1} - 0.4)"], [X1, f"-({Z1} - 0.4)"], [X1, f"-({Z0})"], [X0, f"-({Z0})"]], st), water([[X0, f"-({Z1} - 0.4)"], [f"{X1} - 0.4", f"-({Z1} - 0.4)"], [f"{X1} - 0.4", f"-({Z0})"], [xi, f"-({Z0})"], [xi, f"-({zi})"], [X0, f"-({zi})"]], co),
            box("w - 0.02", 0.05, "dz - 0.02", [0, "-deep", 0], "soil", ALL)]
    # its two ends, where no other length follows
    ends = lambda n_, x, z, yaw, L_, when: stone_(lambda m, lv, **q: box(L_, "deep + 0.02", 0.4, [x, "-deep", z], m, lv, turn=[0, yaw, 0], joined=True, grain="x", **q), s=S("_foot"), levels=ALL, when=when)
    out += [ends(0, f"{X0} + 0.18", "0", "90", "dd", f"end_a && {st}"), ends(1, f"{X1} - 0.18", "0", "90", "dd", f"end_b && {st}"), ends(0, f"{X0} + 0.18", f"({zi} + {Z1}) / 2", "90", "dd", f"end_a && {co}"), ends(1, f"({xi} + {X1}) / 2", f"{Z0} + 0.18", "0", "dd", f"end_b && {co}")]
    # what grows: a point along the bank, s_ from its start; at a corner it turns with it
    P = dict(s_="rand(i * 3 + 1)", arm="form == 1 && i % 2 == 1", along="arm ? Z0_ + (dz - 1.2 * bk) * s_ : X0_ + (w - (form == 1 ? 1.2 * bk : 0)) * s_")
    P = {k: v.replace("Z0_", f"({Z0})").replace("X0_", f"({X0})") for k, v in P.items()}
    pos = lambda o: [f"arm ? {X1} - ({o}) : along", f"arm ? along : {Z1} - ({o})"]
    a_, b_ = pos("off")
    clear_ = "form == 1 || !bridge || abs(along) > 1.7"
    grow = lambda pic, m, w_, h_, n_, off, y, lv, pick, lean="0": card_(pic, m, w_, h_, n_, dict(off=off), [a_, y, b_], [lean, "360 * rand(i * 7 + 2)", 0], levels=lv, more=P, pick=pick, when=clear_)
    clump = dict(g_="floor(i / 6)")
    out += [grow("tuft", ["leaf_hedge", "leaf_fresh"], "0.7 + 0.4 * rand(i + 5)", "0.30 + 0.25 * rand(i + 9)", "round((form == 1 ? 2 : 1) * w * 4 * plants)", "0.75 * bk * rand(i * 3 + 2)", "0.72 * wl * off / (0.62 * bk) - 0.04", MID, "i % 2"),
            card_("reed", ["leaf_hedge", "leaf_straw"], "0.6 + 0.3 * rand(i)", "1.0 + 0.7 * rand(i + 4)", "round((form == 1 ? 2 : 1) * w * 5 * plants)", dict(off="(0.80 + 0.28 * rand(i * 5 + 3)) * bk"), [a_, "wl - 0.25", b_], ["8 * (rand(i + 8) - 0.5)", "360 * rand(i * 7 + 2)", 0], levels=MID, more={"g_": "floor(i / 14)", **P, "s_": "clamp(rand(g_ * 3 + 1) + 0.12 * (rand(i * 3 + 1) - 0.5), 0.01, 0.99)", "arm": "form == 1 && g_ % 2 == 1"}, pick="rand(i + 6) < 0.25 ? 1 : 0", when=clear_),
            card_("lily_pad", ["leaf_fresh", "leaf_hedge"], "pr * 2", "pr * 2", "round((form == 1 ? 2 : 1) * w * 2.6 * lilies)", dict(pr="0.10 + 0.13 * rand(i + 82)", ya="360 * rand(i + 83)", off="bk + 0.5 + (0.52 * dd - bk) * rand(g_ + 31) + 1.0 * (rand(i * 5 + 3) - 0.3)"), [f"({a_}) + pr * sin(ya)", "wl + 0.002 + 0.0007 * (i % 5)", f"({b_}) + pr * cos(ya)"], [-90, "ya", 0], levels=ALL, more={"g_": "floor(i / 9)", **P, "s_": "clamp(rand(g_ * 3 + 1) + (rand(i * 3 + 1) - 0.5) * 2.4 / w, 0.02, 0.98)", "arm": "form == 1 && g_ % 2 == 1"}, pick="i % 3 == 0 ? 1 : 0", when=clear_)]
    # the timber bridge: piles, beams, planks across, posts with a rail and a lower one
    L_, zc = "(dd + 0.9)", "0.1"
    nd, np_ = f"round({L_} / 0.2)", "max(3, round(dd / 1.7))"
    pz = f"{zc} + (floor(i / 2) / {np_} - 0.5) * ({L_} - 0.5)"
    sd = "(i % 2 == 0 ? -1 : 1)"
    out += when_("form == 0 && bridge", [box("2.6", 0.055, f"{L_} / {nd} - 0.012", ["0.03 * (rand(i) - 0.5)", "by - 0.055 + 0.008 * rand(i + 2)", f"{zc} + (i + 0.5 - {nd} / 2) * {L_} / {nd}"], "wood", NEAR, count=nd, grain="x"), box("2.6", 0.055, L_, [0, "by - 0.055", zc], "wood", [1, 2], grain="x"), box(0.2, 0.26, L_, ["(i - 1) * 1.0", "by - 0.32", zc], "wood", MID, count=3, grain="z"),
                                         box(0.12, 1.42, 0.10, [f"{sd} * 1.29", "by - 0.36", pz], "wood", ALL, count=f"2 * ({np_} + 1)", grain="y", round=0.01), box(0.15, 0.10, f"{L_}", ["(i == 0 ? -1 : 1) * 1.29", "by + 1.04", zc], "wood", ALL, count=2, grain="z", round=0.02), box(0.06, 0.10, f"{L_} - 0.3", ["(i == 0 ? -1 : 1) * 1.24", "by + 0.46", zc], "wood", MID, count=2, grain="z"),
                                         cyl(0.13, "deep + by - 0.3", [f"{sd} * 1.0", "-deep", f"{zc} + ((floor(i / 2) + 1) / (max(2, round(dd / 3))) - 0.5) * {L_}"], "wood", MID, count="2 * (max(2, round(dd / 3)) - 1)", grain="y"), box(2.5, 0.2, 0.22, [0, "by - 0.5", f"{zc} + ((i + 1) / (max(2, round(dd / 3))) - 0.5) * {L_}"], "wood", MID, count="max(2, round(dd / 3)) - 1", grain="x")])
    return out


moat = recipe("moat", "Moat", M + "moats of 5 to 25 m wide and 2 to 5 m deep, water 40 to 90 cm below the ground, walls that stand straight in the water with a sloping plinth, grass banks at about 45 degrees, footbridges of 1.50 to 3 m", ["w", "bridge && form == 0 ? by + 1.14 : max(rise + 0.15, 0.6)", "dz"],
    [length("w", "Comprimento", "Length", 14, 7, 30, "x"), length("d", "Largura do fosso", "Width of the moat", 8, 5, 16, "z", step=0.1), choice("form", "Trecho", "Stretch", "straight", ("straight", "Reto", "Straight"), ("corner", "Canto", "Corner")), length("deep", "Profundidade", "Depth", 2.6, 1.6, 5, step=0.1), length("rise", "Muro acima do chão", "Wall above the ground", 0.4, 0.05, 1.5, step=0.05),
     switch("bridge", "Ponte de madeira", "Timber bridge", True, when="form == 0"), switch("end_a", "Fechar a ponta esquerda", "Close the left end", True), switch("end_b", "Fechar a ponta direita", "Close the right end", True), ratio("plants", "Capim e juncos", "Grass and reeds", 0.6), ratio("lilies", "Nenúfares", "Water lilies", 0.4), WALL("gold"), stuff("wood", "Ponte", "Bridge", "planks_grey", "wood", "form == 0 && bridge"), stuff("grass", "Margem", "Bank", "turf_old", "ground"), stuff("water", "Água", "Water", "water_green", "water")],
    moat_parts(), place="ground", let=dict(dd="form == 1 ? min(d, w - 1.6) : d", dz="form == 1 ? max(w, dd + 2) : d", wl="-0.55", bk="min(2.2, 0.4 * d)", by="0.32", fs="4.8", ns="1"), cut=dict(w="w - 0.02", d="dz - 0.02"), below="deep + 0.05", over=0.75, loose=True, fixed="y", facts=[fact("water", "Água", "Water", "form == 1 ? w * dz - (w - d) * (dz - d) : w * d", "m2")])

save(moat)


# ------------------------------------------------------------------ bunker: measured from the photograph (reference/sheets/bunker.json): cut corners, a roof cut back all round, a broken eave
def bunker_parts():
    con, bri = "form == 0", "form == 1"
    W = dict(material=["concrete_limed", "brick_fort"], pick="form")
    C = dict(material=["concrete_old"], pick="0")
    X, Z = "(w / 2 - lip)", "(d / 2 - lip)"
    fh, sh = f"({X} - c)", f"({Z} - c)"  # half the long and half the short faces, between the cut corners
    da, db = "(xd - dw / 2)", "(xd + dw / 2)"
    slot = lambda x: (f"{x} - 0.085", f"{x} + 0.085", "0.7", "dh + 0.55")
    s1, s2 = f"({da} - 0.55)", f"(({da} - 0.55) - 0.28 * w)"
    front = [slot(s2), slot(s1), (da, db, "0", "dh")]
    out = [when_(con, pierced(f"-{fh}", fh, "0", "hw", Z, "tw", "0", front, W)), when_(bri, pierced(f"-{fh}", fh, "0", "hw", Z, "tw", "0", [(da, db, "0", "dh")], W)),
           pierced(f"-{fh}", fh, "0", "hw", Z, "tw", "180", [], W), pierced(f"-{sh}", sh, "0", "hw", X, "tw", "270", [], W), pierced(f"-{sh}", sh, "0", "hw", X, "tw", "90", [("0 - gun / 2", "gun / 2", "gy", "gy + gh_")], W)]
    half = "(0.70711 * c)"
    for sx, sz, yaw in ((1, 1, 45), (-1, 1, 315), (-1, -1, 225), (1, -1, 135)):
        out.append(flat_wall(f"-{half}", half, "0", "hw", "0", "tw * 0.6", str(yaw), levels=ALL, s=W, hide="top bottom left right", let=dict(k="0"), cx=f"{sx} * ({X} - c / 2)", cz=f"{sz} * ({Z} - c / 2)"))
    # behind the slots: their bottom
    out.append(box(0.2, "dh", 0.05, [f"i == 0 ? {s1} : {s2}", 0.6, f"{Z} - 0.17"], C["material"][0], NEAR, count=2, when=con, hide="back"))
    # the gun opening: a wide recess, then steps that narrow inwards, so that no shot is led in
    N = 4
    for j in range(N):
        b = (j + 1) / N
        hx, y0, y1 = f"({1 - 0.74 * b:.3f} * gun / 2)", f"({0.52 * b:.3f} * gh_ * 0.62)", f"(gh_ - {0.52 * b:.3f} * gh_ * 0.38)"
        a0, b0 = f"(gun / 2 + 0.02)", "(gh_ + 0.02)"
        out.append(prism(f"(tw - 0.34) / {N} + 0.004", [[f"-{a0}", -0.02], [a0, -0.02], [a0, b0], [f"-{a0}", b0]], on_face("0", "gy", f"{X} - 0.34 - {(j + 0.5) / N:.3f} * (tw - 0.34)", "90"), "concrete_old", ALL if j < 2 else MID, holes=[[[f"-{hx}", y0], [hx, y0], [hx, y1], [f"-{hx}", y1]]], turn=[0, 90, 0]))
    out += [box("0.5 * gun", "0.5 * gh_", 0.03, on_face("0", "gy + 0.25 * gh_", f"{X} - tw", "90"), "ebonised", MID, turn=[0, 90, 0], hide="back left right top bottom")]
    # the roof of the concrete one: cut back on all sides and over the cut corners, one body with the walls
    top = lambda x, z: [x, "h", z]
    k = "bev"
    for yaw, H, D in ((0, "w", "d"), (90, "d", "w"), (180, "w", "d"), (270, "d", "w")):
        cols = [f"-({H} / 2 - lip - c)", f"({H} / 2 - lip - c)"]
        rows = [[x, "hw", f"({D} / 2 - lip)"] for x in cols] + [[f"-({H} / 2 - lip - c - {k})", "h", f"({D} / 2 - lip - {k})"], [f"({H} / 2 - lip - c - {k})", "h", f"({D} / 2 - lip - {k})"]]
        out.append(shell(2, rows, 0.3, [0, 0, 0], "concrete_roof_old", ALL, steps=1, flat=True, points=[[p[0], "hw + 0.0" if q < 2 else f"hw + 1.35 * {k}"] for q, p in enumerate(rows)], turn=[0, yaw, 0], hide="back left right top bottom", when=con))
    for sx, sz in ((1, 1), (-1, 1), (-1, -1), (1, -1)):  # over the cut corners
        a, b = [f"{sx} * ({X} - c)", "hw", f"{sz} * {Z}"], [f"{sx} * {X}", "hw", f"{sz} * ({Z} - c)"]
        e, f = [f"{sx} * ({X} - c - {k})", "h", f"{sz} * ({Z} - {k})"], [f"{sx} * ({X} - {k})", "h", f"{sz} * ({Z} - c - {k})"]
        rows = [a, b, e, f] if sx * sz > 0 else [b, a, f, e]
        out.append(shell(2, rows, 0.3, [0, 0, 0], "concrete_roof_old", ALL, steps=1, flat=True, points=[[0, "hw"], ["1.414 * c", "hw"], [0, f"hw + 1.35 * {k}"], ["1.414 * c", f"hw + 1.35 * {k}"]], hide="back left right top bottom", when=con))
    a, b, e = f"({X} - {k})", f"({Z} - {k})", "c"
    ring = [[f"-({a} - {e})", f"-{b}"], [f"{a} - {e}", f"-{b}"], [a, f"-({b} - {e})"], [a, f"{b} - {e}"], [f"{a} - {e}", b], [f"-({a} - {e})", b], [f"-{a}", f"{b} - {e}"], [f"-{a}", f"-({b} - {e})"]]
    # its flat top, in two strips and two wedges that share their corners with the slopes
    T_ = lambda q: shell(2, [[x, "h", z] for x, z in q], 0.3, [0, 0, 0], "concrete_roof_old", ALL, steps=1, flat=True, points=[[x, z] for x, z in q], hide="back left right top bottom", when=con)
    out += [T_([[f"-({a} - {e})", b], [f"{a} - {e}", b], [f"-{a}", f"{b} - {e}"], [a, f"{b} - {e}"]]), T_([[f"-{a}", f"{b} - {e}"], [a, f"{b} - {e}"], [f"-{a}", f"-({b} - {e})"], [a, f"-({b} - {e})"]]), T_([[f"-{a}", f"-({b} - {e})"], [a, f"-({b} - {e})"], [f"-({a} - {e})", f"-{b}"], [f"{a} - {e}", f"-{b}"]])]
    # the slab of the other kind
    P = lambda o: [[f"-(w / 2 - c)", f"-(d / 2)"], [f"w / 2 - c", f"-(d / 2)"], ["w / 2", "-(d / 2 - c)"], ["w / 2", "d / 2 - c"], ["w / 2 - c", "d / 2"], ["-(w / 2 - c)", "d / 2"], ["-w / 2", "d / 2 - c"], ["-w / 2", "-(d / 2 - c)"]]
    out += [upright(P(0), "h - hw", [0, "hw", 0], "concrete_old", ALL, when=bri), box(0.075, 0.24, 0.26, on_face("(i - 0.5 * (nv - 1)) * (gun + 0.6) / nv", "gy + gh_ - 0.003", f"{X} - 0.10", "90"), "brick_fort", NEAR, let=dict(nv="round((gun + 0.6) / 0.084)"), count="round((gun + 0.6) / 0.084)", when=bri, turn=[0, 90, 0]),
            box("w - 2 * lip - 0.6", 0.25, "d - 2 * lip - 0.6", [0, "hw - 0.3", 0], "concrete_old", NEAR), box("w - 2 * tw", 0.05, "d - 2 * tw", [0, -0.02, 0], "concrete_old", ALL)]
    # steel beams bared over the door, a leaf of plate deep in the reveal
    out += [box("dw + 0.7", 0.10, 0.02, [f"xd + 0.05", "dh + 0.02 + i * 0.19", f"{Z} + 0.004"], "iron_wrought", MID, count=2, when=con), box("dw + 0.66", 0.17, 0.03, ["xd + 0.05", "dh + 0.10", f"{Z} - 0.012"], "iron_wrought", MID, when=con), box("dw + 0.5", 0.24, 0.2, ["xd", "dh - 0.004", f"{Z} - 0.07"], "concrete_old", MID, when=bri)]
    zd = f"{Z} - 0.62 * tw"
    for m, sg in (("leaf_a", -1), ("leaf_b", 1)):
        x = f"xd + {sg} * dw / 4"
        out += [box("dw / 2 - 0.015", "dh - 0.04", 0.03, [x, 0.02, zd], "steel", ALL, moves=m), box("dw / 2 - 0.05", 0.08, 0.035, [x, "0.22 + i * (dh - 0.5) / 2", f"{zd} + 0.025"], "steel", MID, count=3, moves=m), box(0.07, "dh - 0.08", 0.03, [f"xd + {sg} * (i == 0 ? 0.045 : dw / 2 - 0.05)", 0.04, f"{zd} + 0.022"], "steel", MID, count=2, moves=m), cyl(0.035, 0.16, [f"xd + {sg} * (dw / 2 - 0.02)", "0.3 + i * (dh - 0.75)", f"{zd} + 0.03"], "steel", NEAR, count=2)]
    out.append(tube(0.016, [[0, 0, 0], [0, 0, 0.09], [0, 0.22, 0.09], [0, 0.22, 0]], ["xd + 0.12", "0.45 * dh", f"{zd} + 0.03"], "steel", NEAR, moves="leaf_b"))
    # before the door a wall that stops blast
    out += [box("dw + 1.6", "min(dh + 0.25, hw - 0.3)", 0.6, ["xd", 0, f"{Z} + 2.1"], "concrete_old", ALL, when="blast && form == 0"), box("dw + 1.6", "min(dh + 0.25, hw - 0.3)", 0.45, ["xd", 0, f"{Z} + 2.1"], "brick_fort", ALL, when="blast && form == 1", joined=True, grain="x")]
    # earth heaped against its back and its far side
    def slope(half_, z_, yaw):
        us = [x / 6 - 1 for x in range(13)]
        path, uv = [], []
        for q, (k_, y) in enumerate(((0, "0.66 * hw"), (0.35, "0.52 * hw"), (0.7, "0.27 * hw"), (1, "0.06 * hw"), (1.12, "-0.05"))):
            for j, u in enumerate(us):
                x = f"{u:.4f} * ({half_} + {k_ if abs(u) == 1 else k_ * abs(u):.3f} * bm)"
                path.append([x, f"{y} * (1 + 0.10 * (rand({j * 5 + q + yaw}) - 0.5))", f"({z_}) + {k_} * bm" + ("" if q == 0 else f" + 0.25 * (rand({j * 7 + q * 3 + yaw}) - 0.5)")])
                uv.append([x, f"{k_ * 1.3:.3f} * bm"])
        return shell(13, path, 0.05, [0, 0, 0], "turf_old", ALL, steps=1, turn=[0, yaw, 0], points=uv, hide="back left right top bottom", when="berm")
    out += [slope(f"{X}", f"{Z} - 0.05", 180), slope(f"{Z}", f"{X} - 0.05", 270)]
    # what grows: thick at the foot of the walls, thinner outwards, never in the way to the door
    foot = dict(sd="floor(4 * rand(i * 11 + 6))", u="2 * rand(i * 3 + 1) - 1", o="0.10 + 2.3 * pow(rand(i * 3 + 2), 1.5)", bk="berm && (sd == 1 || sd == 2)", oo="bk ? o + bm : o", px=f"sd == 0 || sd == 1 ? u * {X} : (sd == 2 ? -1 : 1) * ({X} + oo - (abs(u) > 0.9 ? c * 0.7 : 0))", pz=f"sd == 0 ? {Z} + oo - (abs(u) > 0.94 ? c * 0.7 : 0) : sd == 1 ? 0 - ({Z} + oo) : u * {Z}")
    out += rank("weeds * 20 * (w + d)", foot, ["px", -0.04, "pz"], high=0.8, dry=0.35, thorns=0.42, when="!(sd == 0 && abs(px - xd) < dw / 2 + 0.25)", wide=0.95)
    up = dict(sd="floor(4 * rand(i * 11 + 6))", u="2 * rand(i * 3 + 1) - 1", px=f"sd < 2 ? u * ({X} - bev) : (sd == 2 ? -1 : 1) * ({X} - bev - 0.15)", pz=f"sd < 2 ? (sd == 0 ? 1 : -1) * ({Z} - bev - 0.15) : u * ({Z} - bev)")
    out.append(card_("wild_grass_dry", "growth", "0.35 + 0.2 * rand(i)", "0.16 + 0.16 * rand(i + 3)", "round(weeds * (w + d) * 0.9)", up, ["px", "h - 0.02", "pz"], [0, "360 * rand(i * 7)", 0], levels=NEAR, when="form == 0"))
    return out


bunker = recipe("bunker", "Bunker", M + "casemates of 12 to 20 m by 8 to 12 m and 4 to 5.50 m high (the default is measured from the photograph), pillboxes from 4 m across; walls and roofs of 60 cm to 2 m, gun openings that narrow inwards in steps, doors of 0.90 to 2.50 m", ["w", "h", "d"],
    [length("w", "Largura", "Width", 16.4, 6, 24, "x"), H_(4.8, 2.7, 6.5), length("d", "Profundidade", "Depth", 10.6, 5, 16, "z"), choice("form", "Tipo", "Kind", "concrete", ("concrete", "De concreto, teto chanfrado", "Concrete, sloping roof edges"), ("slab", "Laje grossa sobre tijolo", "Thick slab on brick")), length("dw", "Largura da porta", "Width of the door", 2.25, 0.9, 2.8, step=0.05), length("gun", "Largura da canhoneira", "Width of the gun opening", 4.6, 1, 6, step=0.1),
     switch("blast", "Muro diante da porta", "Wall before the door", False), switch("berm", "Terra encostada", "Earth heaped against it", False), ratio("weeds", "Mato em volta", "Weeds round it", 0.7), stuff("steel", "Aço", "Steel", "iron_wrought", "metal rust")],
    bunker_parts(), dict(lip="form == 0 ? 0 : 0.16", c="clamp(0.036 * w, 0.25, 0.8)", tw="form == 0 ? clamp(0.09 * w, 0.8, 1.6) : 0.7", hw="form == 0 ? 0.803 * h : h - clamp(0.2 * h, 0.55, 1.1)", bev="clamp(0.1 * d, 0.4, 1.3)", dh="min(2.19, hw - 0.7)", xd="w / 2 - 1.75 - dw / 2 - (w < 9 ? 0 - 0.6 : 0)", gh_="form == 0 ? clamp(0.30 * hw, 0.7, 1.3) : 0.5", gy="form == 0 ? 0.40 * hw : hw - 0.3 - gh_", bm="0.75 * hw", fs="4.8", ns="1"), over=4.6, loose=True,
    moving=[dict(id="leaf_a", name=two("Porta", "Door"), kind="hinge", axis=[0, 1, 0], at=["xd - dw / 2 + 0.02", 0, "d / 2 - lip - 0.62 * tw + 0.03"], open=-100, seconds=2.6), {"id": "leaf_b", "with": "leaf_a", "name": two("Porta", "Door"), "kind": "hinge", "axis": [0, 1, 0], "at": ["xd + dw / 2 - 0.02", 0, "d / 2 - lip - 0.62 * tw + 0.03"], "open": 100, "seconds": 2.6}],
    anchors=[anchor("gun", "stand", ["w / 2 - lip - tw - 0.6", 0, 0], 90), anchor("door", "stand", ["xd", 0, "d / 2 + 1"], 180)], facts=[fact("wall", "Espessura das paredes", "Thickness of the walls", "tw", "m")])

save(bunker)
