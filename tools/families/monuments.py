"""build.monuments: the ancient monuments. Drawn from the photographs in sheets/work/refs/<id>/. Usage: python3 tools/make.py monuments.py --only id --ways"""
from lib import *

M = "Usual sizes: "
STONE = lambda d, pt="Pedra", en="Stone", id="stone", when=None: stuff(id, pt, en, d, "masonry stone rock", when)
when_ = lambda c, parts: [{**p, "when": f"({p['when']}) && ({c})" if "when" in p else c} for p in flat_list(parts)]
W_ = lambda d, lo, hi, pt="Largura", en="Width": length("w", pt, en, d, lo, hi, "x")
D_ = lambda d, lo, hi, pt="Profundidade", en="Depth": length("d", pt, en, d, lo, hi, "z")
H_ = lambda d, lo, hi, pt="Altura", en="Height": length("h", pt, en, d, lo, hi, "y")


def ring(x, z, y=0, cz=0):
    """A path round a rectangle of half sizes x and z, so that an outline's first number points outward and its second up."""
    a, b = f"({cz}) + ({z})", f"({cz}) - ({z})"
    return [[f"-({x})", y, a], [x, y, a], [x, y, b], [f"-({x})", y, b], [f"-({x})", y, a]]


def moulding(points, x, z, material, levels=ALL, y=0, cz=0, cx=0, at=None, **k):
    """An outline (outward, up) that goes round a rectangle and is mitred at its corners."""
    return part("tube", material, levels, at or [cx, 0, 0], points=points, path=ring(x, z, y, cz), **k)


def on_face(u, y, out, yaw, cz=0, cx=0):
    """A place on one of the faces round the middle: u to the right on it, `out` from the middle, yaw where it looks."""
    return [f"({cx}) + ({u}) * cos({yaw}) + ({out}) * sin({yaw})", y, f"({cz}) - ({u}) * sin({yaw}) + ({out}) * cos({yaw})"]


# ------------------------------------------------------------------ pyramid in steps: terraces with leaning faces, stairs between side walls, a temple on top
half = lambda axis, i: f"(b{axis} - ({i}) * s{axis})"


def terrace(levels, bend, inner=True):
    """One terrace: a leaning face, a band that stands out over it, a cornice of darker stone, the walk on top."""
    out, lean = "pout", "lean"
    pts = [[0, 0], [f"-0.46 * {lean}", "0.46 * t1"], [f"-0.46 * {lean} + {out}", "0.46 * t1"], [f"-0.86 * {lean} + {out}", "0.86 * t1"], [f"-0.86 * {lean} + {out} - 0.12", "0.86 * t1 + 0.02"], [f"-{lean} - walk_", "0.86 * t1 + 0.02"], [f"-{lean} - walk_", 0]]
    return part("tube", "stone", levels, [0, "i * t1", 0], points=pts, path=ring(half("x", "i"), half("z", "i"), 0, "cz"), count="terraces", bend=bend), \
        part("tube", "dark", levels, [0, "i * t1 + 0.86 * t1", 0], points=[[f"-0.86 * {lean} + {out} + 0.10", 0], [f"-{lean} + {out} + 0.06", "0.14 * t1"], [f"-{lean} - walk_", "0.14 * t1"], [f"-{lean} - walk_", 0]], path=ring(half("x", "i"), half("z", "i"), 0, "cz"), count="terraces", bend=bend)


def stairs(k, yaw, n_, cx, e, foot, when, cz_):
    """A flight on one or two faces: steps, the two side walls, the mass that carries them. `e`: how far from the middle the top step stands, `foot`: the lowest."""
    f = dict(k="i % ns", s="floor(i / ns)", yaw=yaw, tr_=f"({foot} - 0.4 - ({e})) / ns", zf=f"{foot} - 0.4 - k * tr_")
    out = [box("ws", "hs", "tr_ + 0.06", on_face(f"{cx} + 0.02 * (rand(k * 3 + s) - 0.5)", "k * hs + 0.012 * (rand(k * 7 + s * 5 + 2) - 0.5)", f"zf - tr_ / 2 - 0.03 + 0.03 * (rand(k * 5 + s * 3 + 1) - 0.5)", "yaw", cz_), "steps", MID, let=f, count=f"ns * ({n_})", turn=[0, "yaw", 0], hide="left right bottom back", grain="x", when=when)]
    wall_ = [[f"{foot}", 0], [f"{foot}", "1.0"], [f"({e}) + 0.15", "hh + 0.62"], [f"({e}) - 0.9", "hh + 0.62"], [f"({e}) - 0.9", 0]]
    out += [prism("bal", wall_, on_face(f"{cx} + (i % 2 == 0 ? -1 : 1) * (ws + bal) / 2", 0, 0, "yaw", cz_), "stone", ALL, let=dict(s="floor(i / 2)", yaw=yaw), count=f"2 * ({n_})", turn=[0, "yaw - 90", 0], when=when, grain="x")]
    out += [prism("ws", [[f"{foot} - 0.42", 0], [f"({e}) - 0.05", "hh"], [f"({e}) - 0.9", "hh"], [f"({e}) - 0.9", 0]], on_face(cx, 0, 0, "yaw", cz_), "steps", FAR, let=dict(s="i", yaw=yaw), count=n_, turn=[0, "yaw - 90", 0], when=when, grain="z")]
    return out


def temple(cx, when):
    """The house on top: walls with doors, a moulding of three courses, a plain frieze with sunken fields, a cornice that leans out. One can go in."""
    x, z, y0, wl, dw, side = "tw_ / 2", "td_ / 2", "hh", "wl", "dw_", "side_"
    y1, door = "hh + 0.56 * th", "hh + 0.40 * th"
    b = lambda w, h, d, at, mat="stone", lv=ALL, **k: box(w, h, d, [f"{cx} + ({at[0]})", at[1], f"cz + ({at[2]})"], mat, lv, joined=True, **k)
    out = [
        moulding([[0.3, 0], [0.16, 0.42], [-1.2, 0.42], [-1.2, 0]], x, z, "dark", ALL, "hh", "cz", cx),
        b("tw_ - 2 * wl + 0.1", 0.36, "td_ - 2 * wl + 0.1", [0, y0, 0], "steps", ALL, hide="bottom"),
        # front wall: two ends, two square columns, three doors
        b(side, f"{y1} - {y0}", wl, [f"(i == 0 ? -1 : 1) * ({x} - {side} / 2)", y0, f"{z} - {wl} / 2"], count=2, round=0.03, hide="bottom top"),
        b(0.62, f"{door} - {y0} - 0.62", 0.62, [f"(i == 0 ? -1 : 1) * ({dw} + 0.62) / 2", f"{y0} + 0.36", f"{z} - {wl} / 2"], count="cols", round=0.03, hide="bottom top"),
        b(0.86, 0.27, 0.80, [f"(i == 0 ? -1 : 1) * ({dw} + 0.62) / 2", f"{door} - 0.26", f"{z} - {wl} / 2"], "dark", MID, count="cols", round=0.02),
        b(f"{x} * 2 - 2 * {side} + 0.02", f"{y1} - {door}", wl + " - 0.04", [0, door, f"{z} - {wl} / 2"], round=0.02, hide="top"),
        # the other three: one door each
        b(f"{x} - {dw} / 2", f"{y1} - {y0}", wl, [f"(i == 0 ? -1 : 1) * ({x} + {dw} / 2) / 2", y0, f"-({z}) + {wl} / 2"], count=2, round=0.03, hide="bottom top"),
        b(f"{dw} + 0.02", f"{y1} - {door}", wl + " - 0.04", [0, door, f"-({z}) + {wl} / 2"], hide="top left right"),
        b(wl, f"{y1} - {y0}", f"{z} - {dw} / 2 - {wl} + 0.01", [f"(i % 2 == 0 ? -1 : 1) * ({x} - {wl} / 2)", y0, f"(i < 2 ? -1 : 1) * ({z} - {wl} + {dw} / 2) / 2"], count=4, hide="bottom top", round=0.0),
        b(wl + " - 0.04", f"{y1} - {door}", f"{dw} + 0.02", [f"(i % 2 == 0 ? -1 : 1) * ({x} - {wl} / 2)", door, 0], count=2, hide="top front back"),
        # inside: a wall across with its own door
        b(f"{x} - {wl} - {dw} / 2 + 0.02", f"{y1} - {y0} - 0.3", 0.6, [f"(i == 0 ? -1 : 1) * ({x} - {wl} + {dw} / 2) / 2", f"{y0} + 0.3", "0.08 * td_"], lv=NEAR, count=2, hide="bottom top"),
        b(f"{dw} + 0.02", f"{y1} - {door}", 0.56, [0, door, "0.08 * td_"], lv=NEAR, hide="top left right"),
        # frieze, mouldings, roof
        moulding([[0, 0], [0.16, 0.0], [0.26, "0.07 * th"], [0.13, "0.07 * th + 0.03"], [0.13, "0.115 * th"], [0.0, "0.115 * th + 0.03"], [0.0, "0.29 * th"], [0.14, "0.29 * th"], [0.14, "0.335 * th"], [-0.9, "0.335 * th"], [-0.9, 0]], x, z, "stone", ALL, y1, "cz", cx),
        moulding([[0.0, 0], [0.17, 0], [0.42, "0.105 * th"], [-1.2, "0.105 * th"], [-1.2, 0]], x, z, "dark", ALL, "hh + th - 0.105 * th", "cz", cx),
        b("tw_ - 1.0", "0.12 * th", "td_ - 1.0", [0, "hh + th - 0.125 * th", 0], "stone", ALL),
        b("tw_ - 2 * wl + 0.1", 0.12, "td_ - 2 * wl + 0.1", [0, f"{y1} - 0.1", 0], "stone", NEAR, hide="left right front back top"),
        # raised fields of the frieze, four faces
        box("(l_ - 0.8) / m_ - 0.45", "0.115 * th", 0.10, on_face("-l_ / 2 + 0.4 + (l_ - 0.8) * (j + 0.5) / m_", f"{y1} + 0.148 * th", "o_ + 0.02", "yaw", "cz", cx), "stone", NEAR, let=dict(yaw="floor(i / 5) * 90", j="i % 5", l_="yaw % 180 == 0 ? tw_ : td_", o_="yaw % 180 == 0 ? td_ / 2 : tw_ / 2", m_="clamp(round(l_ / 2.4), 1, 5)"), count=20, turn=[0, "yaw", 0], round=0.006, when="j < m_", hide="back"),
    ]
    return when_(when, out)


pyramid_stepped = recipe("pyramid_stepped", "Stepped pyramid", M + "bases of 15 to 60 m, 8 to 45 m high, terraces of 2 to 3.5 m, steps 24 to 28 cm high; El Castillo: 55 m a side without its stairs, nine terraces to 24 m, a temple of 6 m, four flights of 91 steps",
    ["w", "h", "d"],
    [W_(62, 22, 70), H_(30, 9, 36), D_(62, 22, 70), count("terraces", "Terraços", "Terraces", 9, 3, 13),
     choice("stairs", "Escadarias", "Stairs", "four", ("four", "Nos quatro lados", "On all four sides"), ("front", "Só na frente", "At the front only"), ("twin", "Duas na frente", "Two at the front"), ("none", "Nenhuma", "None")),
     length("sw", "Largura da escadaria", "Width of the stairs", 9, 2.5, 14, step=0.1, when="stairs < 3"), switch("temple", "Templo no topo", "Temple on top", True), length("tw", "Largura do templo", "Width of the temple", 13.5, 6, 22, step=0.1, when="temple"),
     switch("panels", "Painéis nos terraços", "Panels on the terraces", True), STONE("blocks_maya"), STONE("blocks_maya_dark", "Pedra das cornijas", "Stone of the cornices", "dark"), STONE("steps_maya", "Pedra dos degraus", "Stone of the steps", "steps", "stairs < 3 || temple")],
    [*terrace(NEAR, 0.9), *terrace([1, 1], 0),
     # far away: one block a terrace
     box(f"2 * {half('x', 'i')}", "t1", f"2 * {half('z', 'i')}", [0, "i * t1", "cz"], "stone", FAR, count="terraces", taper=f"({half('x', 'i')} - lean + pout) / {half('x', 'i')}", hide="bottom", joined=True),
     box("2 * (tx - 0.3)", 0.3, "2 * (tz - 0.3)", [0, "hh - 0.292", "cz"], "steps", ALL, hide="bottom left right front back", joined=True),
     # the fields that hang from the band and leave sunken ones between them
     box("pw_", "0.34 * t1", 0.2, on_face("sd * (u0 + (l_ - u0 - 1.1) * (j * 2 + 1.5) / (2 * m_))", "tt * t1 + 0.135 * t1", "o_ - 0.29 * lean + pout - 0.095", "yaw", "cz"), "stone", MID,
         let=dict(f="i % 8", yaw="floor(f / 2) * 90", sd="f % 2 == 0 ? -1 : 1", j="floor(i / 8) % 4", tt="floor(i / 32)", ax="yaw % 180", l_=f"ax == 0 ? {half('x', 'tt')} : {half('z', 'tt')}", o_=f"ax == 0 ? {half('z', 'tt')} : {half('x', 'tt')}", open_="stairs == 0 || (stairs == 1 && yaw == 0)", u0="stairs == 2 && yaw == 0 ? xo + ws / 2 + bal : open_ ? ws / 2 + bal : 0", m_="clamp(round((l_ - u0 - 1.1) / 4.6), 1, 4)", pw_="(l_ - u0 - 1.1) / (2 * m_) * 1.05"),
         count="panels ? 32 * terraces : 0", when="j < m_ && l_ - u0 > 2.6", turn=["-atan2(lean, t1)", "yaw", 0], hide="back bottom top"),
     stairs(0, "s * 180", "stairs == 0 ? 2 : 1", "0", "tz", "zf_", "stairs < 2", "cz"),
     stairs(1, "90 + s * 180", "2", "0", "tx", "w / 2", "stairs == 0", "cz"),
     stairs(2, "0", "1", "-xo", "tz", "zf_", "stairs == 2", "cz"), stairs(3, "0", "1", "xo", "tz", "zf_", "stairs == 2", "cz"),
     temple("0", "temple && stairs != 2"), temple("-xo", "temple && stairs == 2"), temple("xo", "temple && stairs == 2")],
    dict(th="temple ? clamp(h * 0.2, 3.7, 6.4) : 0", hh="h - th", t1="hh / terraces", nz="stairs == 0 ? 2 : stairs == 3 ? 0 : 1", nx="stairs == 0 ? 2 : 0", twin="stairs == 2",
         p0="min(4.4, 0.17 * min(hh, w / 2))", bx="(w - nx * p0) / 2", bz="(d - nz * p0) / 2", cz="nz == 1 ? -p0 / 2 : 0", zf_="bz + (nz > 0 ? p0 : 0)",
         tmin="temple ? (twin ? tw + 0.8 : tw / 2 + 1.5) : 3", tx="clamp(max(tmin, bx + (nx > 0 ? p0 : 0) - 1.05 * hh), 2.6, max(bx - 0.3 * hh, 2.6))", tz="clamp(max(temple ? tw * 0.42 + 1.5 : 3, zf_ - 1.05 * hh), 2.6, max(bz - 0.3 * hh, 2.6))",
         lean="min(0.27 * t1, 0.62 * min(bx - tx, bz - tz) / terraces)", sx="(bx - tx - lean) / (terraces - 1)", sz="(bz - tz - lean) / (terraces - 1)", walk_="max(sx, sz) - lean + 0.5", pout="panels ? 0.16 : 0",
         bal="clamp(sw * 0.14, 0.45, 1.3)", ws="min(sw, (twin ? tx - 0.5 : 2 * min(tx, nx > 0 ? tz : tx) - 0.4) - 2 * bal)", ns="max(6, round(hh / 0.262))", hs="hh / ns",
         tw_="min(tw, twin ? tx - 0.6 : 2 * (tx - 0.7))", td_="min(tw * 0.84, 2 * (tz - 0.7))", xo="max(ws / 2 + bal, tw_ / 2) + 0.25", wl="min(0.85, 0.13 * min(tw_, td_))", cols="tw_ > 6.2 ? 2 : 0", dw_="clamp(tw_ * 0.12, 0.8, 1.6)", side_="cols > 0 ? tw_ / 2 - 1.5 * dw_ - 1.24 : (tw_ - dw_) / 2"),
    anchors=[anchor("top", "stand", [0, "hh", "cz + tz - 0.6"], 0), anchor("foot", "stand", [0, 0, "d / 2 - 0.2"], 180, when="stairs < 2")],
    facts=[fact("steps", "Degraus em cada escadaria", "Steps in each flight", "stairs < 3 ? ns : 0"), fact("top", "Altura da plataforma", "Height of the platform", "hh", "m")],
    over=0.3, loose=True)

save(pyramid_stepped)
