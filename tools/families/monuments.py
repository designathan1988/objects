"""build.monuments: the ancient monuments. Drawn from the photographs in sheets/work/refs/<id>/. Usage: python3 tools/make.py monuments.py --only id --ways"""
import math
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


def terrace(levels, bend):
    """One terrace: a leaning wall, a band that stands out over it with a fillet, a cornice of upright stones. The panels lie in one plane with the band.
    The texture is measured along the outline: the hidden point `deep_` lies so far inside that the picture's upper edge, where its streaks begin, falls under the cornice."""
    x, z, c = half("x", "i"), half("z", "i"), 1.3
    way = ring(x, z, 0, "cz") if bend else [[f"{a} * {x} - {a * p} * {c}", 0, f"cz + {b} * {z} - {b * q} * {c}"] for a, b, p, q in ((-1, 1, 1, 0), (1, 1, 1, 0), (1, 1, 0, 1), (1, -1, 0, 1), (1, -1, 1, 0), (-1, -1, 1, 0), (-1, -1, 0, 1), (-1, 1, 0, 1), (-1, 1, 1, 0))]  # from farther away the corner is cut once
    go = lambda material, y, pts: part("tube", material, levels, [0, f"(i + {y}) * t1", 0], points=[[a, f"({b} - {y}) * t1"] for a, b in pts], path=way, count="tn", bend=bend or None, fit=True)
    fillet = [["-cb * lean + pout", "cb"], ["-cb * lean + pout + 0.07", "cb"], ["-ca * lean + pout + 0.07", "ca"]] if bend else [["-ca * lean + pout", "ca"]]
    return go("stone", 0.4, [["-deep_", 0], ["0", 0], ["-cl * lean", "cl"], ["-cl * lean + pout", "cl"], *fillet, ["-lean - 0.4", "ca"]]), \
        go("trim", 0.9, [["-ca * lean + pout + 0.15", "ca"], ["-lean + pout + 0.13", 1], ["-lean - 0.6", 1]])


def stairs(k, yaw, n_, cx, e, foot, when, cz_):
    """A flight on one or two faces: dark risers under paler treads that stand out over them, the two side walls. `e`: how far from the middle the top step stands, `foot`: the lowest."""
    f = dict(k="i % ns", s="floor(i / ns)", yaw=yaw, tr_=f"({foot} - 0.4 - ({e})) / ns", zf=f"{foot} - 0.4 - k * tr_", low="0.014 * (rand(k * 7 + s * 5 + 2) - 0.5)", out_="0.03 * (rand(k * 5 + s * 3 + 1) - 0.5)")
    out = [box("ws", "hs - 0.05", "tr_ + 0.05", on_face(cx, "k * hs", "zf - 0.045 - tr_ / 2 + out_", "yaw", cz_), "risers", NEAR, let=f, count=f"ns * ({n_})", turn=[0, "yaw", 0], hide="left right top bottom back", grain="x", when=when),
           box("ws", "0.075", "tr_ + 0.06", on_face(cx, "(k + 1) * hs - 0.075 + low", "zf - tr_ / 2 - 0.03 + out_", "yaw", cz_), "steps", MID, let=f, count=f"ns * ({n_})", turn=[0, "yaw", 0], hide="left right back", grain="x", when=when)]
    wall_ = [[f"{foot}", 0], [f"{foot}", "1.0"], [f"({e}) + 0.15", "hh + 0.62"], [f"({e}) - 0.9", "hh + 0.62"], [f"({e}) - 0.9", 0]]
    out += [prism("bal", wall_, on_face(f"{cx} + (i % 2 == 0 ? -1 : 1) * (ws + bal) / 2", 0, 0, "yaw", cz_), "side", ALL, let=dict(s="floor(i / 2)", yaw=yaw), count=f"2 * ({n_})", turn=[0, "yaw - 90", 0], when=when, grain="x")]
    lie = dict(s="floor(i / 2)", yaw=yaw, xo_=f"{cx} + (i % 2 == 0 ? -1 : 1) * (ws + bal) / 2", rz=f"{foot} - ({e}) - 0.15", ry="hh - 0.38", up_="atan2(ry, rz)", long_="sqrt(rz * rz + ry * ry)")
    cap = lambda h, d, at, turn, hide: box("bal + 0.07", h, d, at, "side", MID, let=lie, count=f"2 * ({n_})", turn=turn, when=when, grain="x", round=0.02, hide=hide)
    out += [cap(0.16, "long_ + 0.05", on_face("xo_", "1.0 + ry / 2 - 0.05", f"{foot} - rz / 2", "yaw", cz_), ["up_", "yaw", 0], "bottom"), cap(1.06, 0.12, on_face("xo_", 0, f"{foot} - 0.05", "yaw", cz_), [0, "yaw", 0], "back bottom"), cap(0.16, 1.05, on_face("xo_", "hh + 0.56", f"({e}) - 0.375", "yaw", cz_), [0, "yaw", 0], "bottom")]
    out += [prism("ws", [[f"{foot} - 0.32", 0], [f"({e}) + 0.08", "hh"], [f"({e}) - 0.9", "hh"], [f"({e}) - 0.9", 0]], on_face(cx, 0, 0, "yaw", cz_), "risers", [1, 1], let=dict(s="i", yaw=yaw), count=n_, turn=[0, "yaw - 90", 0], when=when, grain="z")]
    out += [prism("ws", [[f"{foot} - 0.42", 0], [f"({e}) - 0.05", "hh"], [f"({e}) - 0.9", "hh"], [f"({e}) - 0.9", 0]], on_face(cx, 0, 0, "yaw", cz_), "risers", FAR, let=dict(s="i", yaw=yaw), count=n_, turn=[0, "yaw - 90", 0], when=when, grain="x")]
    return out


def temple(cx, when):
    """The house on top: walls with doors, a moulding of three courses, a plain frieze with sunken fields, a cornice that leans out. One can go in."""
    x, z, y0, wl, dw, side = "tw_ / 2", "td_ / 2", "hh", "wl", "dw_", "side_"
    y1, door = "(hh + 0.56 * th)", "(hh + 0.40 * th)"
    b = lambda w, h, d, at, mat="steps", lv=ALL, **k: box(w, h, d, [f"{cx} + ({at[0]})", at[1], f"cz + ({at[2]})"], mat, lv, joined=True, **k)
    out = [
        moulding([[0.3, 0], [0.16, 0.42], [-1.2, 0.42], [-1.2, 0]], x, z, "trim", ALL, "hh", "cz", cx),
        b("tw_ - 2 * wl + 0.1", 0.36, "td_ - 2 * wl + 0.1", [0, y0, 0], "steps", ALL, hide="bottom"),
        # front wall: two ends, two square columns, three doors
        b(side, f"{y1} - {y0}", wl, [f"(i == 0 ? -1 : 1) * ({x} - {side} / 2)", y0, f"{z} - {wl} / 2"], count=2, round=0.03, hide="bottom top"),
        b(0.62, f"{door} - {y0} - 0.62", 0.62, [f"(i == 0 ? -1 : 1) * ({dw} + 0.62) / 2", f"{y0} + 0.36", f"{z} - {wl} / 2"], count="cols", round=0.03, hide="bottom top"),
        b(0.86, 0.27, 0.80, [f"(i == 0 ? -1 : 1) * ({dw} + 0.62) / 2", f"{door} - 0.26", f"{z} - {wl} / 2"], "trim", MID, count="cols", round=0.02),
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
        moulding([[0, 0], [0.16, 0.0], [0.26, "0.075 * th"], [-0.9, "0.075 * th"], [-0.9, 0]], x, z, "trim", ALL, y1, "cz", cx),
        moulding([[0.13, "0.075 * th"], [0.13, "0.115 * th"], [0.0, "0.115 * th + 0.03"], [0.0, "0.29 * th"], [0.14, "0.29 * th"], [0.14, "0.335 * th"], [-0.9, "0.335 * th"], [-0.9, "0.075 * th"]], x, z, "steps", ALL, y1, "cz", cx),
        moulding([[0.0, 0], [0.18, 0], [0.32, "0.105 * th"], [-1.2, "0.105 * th"], [-1.2, 0]], x, z, "trim", ALL, "hh + th - 0.105 * th", "cz", cx),
        b("tw_ - 1.0", "0.12 * th", "td_ - 1.0", [0, "hh + th - 0.125 * th", 0], "steps", ALL),
        b("tw_ - 2 * wl + 0.1", 0.12, "td_ - 2 * wl + 0.1", [0, f"{y1} - 0.1", 0], "steps", NEAR, hide="left right front back top"),
        # raised fields of the frieze, four faces
        box("(l_ - 0.8) / m_ - 0.45", "0.115 * th", 0.16, on_face("-l_ / 2 + 0.4 + (l_ - 0.8) * (j + 0.5) / m_", f"{y1} + 0.148 * th", "o_ + 0.05", "yaw", "cz", cx), "steps", NEAR, let=dict(yaw="floor(i / 5) * 90", j="i % 5", l_="yaw % 180 == 0 ? tw_ : td_", o_="yaw % 180 == 0 ? td_ / 2 : tw_ / 2", m_="clamp(round(l_ / 2.4), 1, 5)"), count=20, turn=[0, "yaw", 0], round=0.006, when="j < m_", hide="back", grain="x"),
    ]
    return when_(when, out)


pyramid_stepped = recipe("pyramid_stepped", "Stepped pyramid", M + "bases of 15 to 60 m, 8 to 45 m high, terraces of 2 to 3.5 m, steps 24 to 28 cm high; El Castillo: 55 m a side without its stairs, nine terraces to 24 m, a temple of 6 m, four flights of 91 steps",
    ["w", "h", "d"],
    [W_(62, 22, 70), H_(30, 9, 36), D_(62, 22, 70), count("terraces", "Terraços", "Terraces", 9, 3, 13),
     choice("stairs", "Escadarias", "Stairs", "four", ("four", "Nos quatro lados", "On all four sides"), ("front", "Só na frente", "At the front only"), ("twin", "Duas na frente", "Two at the front"), ("none", "Nenhuma", "None")),
     length("sw", "Largura da escadaria", "Width of the stairs", 9, 2.5, 14, step=0.1, when="stairs < 3"), switch("temple", "Templo no topo", "Temple on top", True), length("tw", "Largura do templo", "Width of the temple", 15.5, 6, 22, step=0.1, when="temple"),
     switch("panels", "Painéis nos terraços", "Panels on the terraces", True), STONE("blocks_maya"), STONE("cornice_maya", "Pedra das cornijas", "Stone of the cornices", "trim"), STONE("long_pale", "Pedra lisa: pisos dos degraus e templo", "Smooth stone: treads and temple", "steps"), STONE("long_brown", "Espelhos dos degraus", "Risers of the steps", "risers", "stairs < 3"), STONE("ashlar_lime", "Muros das escadas", "Side walls of the stairs", "side", "stairs < 3")],
    [*terrace(NEAR, 2.2), *terrace([1, 1], 0),
     box(f"2 * ({half('x', 'i')} - lean - 0.45)", 0.3, f"2 * ({half('z', 'i')} - lean - 0.45)", [0, "(i + 1) * t1 - 0.306", "cz"], "stone", MID, count="tn", hide="left right front back bottom", joined=True),
     # far away: one block a terrace
     box(f"2 * {half('x', 'i')}", "t1", f"2 * {half('z', 'i')}", [0, "i * t1", "cz"], "stone", FAR, count="tn", taper=f"({half('x', 'i')} - lean + pout + 0.1) / {half('x', 'i')}", turn=[180, 0, 0], hide="top", joined=True),
     box(f"2 * ({half('x', 'i')} - ca * lean + pout + 0.13)", "(1 - ca) * t1 - 0.01", f"2 * ({half('z', 'i')} - ca * lean + pout + 0.13)", [0, "(i + ca) * t1", "cz"], "trim", FAR, count="tn", hide="top bottom", grain="x"),
     box("2 * (tx - 0.3)", 0.3, "2 * (tz - 0.3)", [0, "hh - 0.292", "cz"], "steps", ALL, hide="bottom left right front back", joined=True),
     # two rows of raised panels that answer each other: the upper hang from the band, the lower stand on the foot in the gaps between, and between both the wall lies deeper. Their texture goes on from the band.
     *[prism(0.5, [["pu - pw_ / 2", f"4 - (cb - {lo}) * tl"], ["pu + pw_ / 2", f"4 - (cb - {lo}) * tl"], ["pu + pw_ / 2", f"4 - (cb - {hi}) * tl"], ["pu - pw_ / 2", f"4 - (cb - {hi}) * tl"]],
              on_face("uc - pu", f"(tt + {lo}) * t1 - (4 - (cb - {lo}) * tl) * cos(tip)", f"o_ - {lo} * lean + pout - 0.25 * cos(tip) + (4 - (cb - {lo}) * tl) * sin(tip)", "yaw", "cz"), "stone", NEAR if lo == "0.045" else MID,
              let=dict(f="i % 8", yaw="floor(f / 2) * 90", sd="f % 2 == 0 ? -1 : 1", j="floor(i / 8) % 4", tt="floor(i / 32)", ax="yaw % 180", hx_=half("x", "tt"), hz_=half("z", "tt"), l_="ax == 0 ? hx_ : hz_", o_="ax == 0 ? hz_ : hx_", open_="stairs == 0 || (stairs == 1 && yaw == 0)", u0="stairs == 2 && yaw == 0 ? xo + ws / 2 + bal : open_ ? ws / 2 + bal : 0",
                       room="l_ - u0 - 2.0", m_="clamp(round(room / 5.4), 1, tn > 10 ? 2 : 4)", pw_=wide, uc=f"sd * (l_ - 1.9 - 0.27 * room / m_ - room * (j + {shift}) / m_)",
                       q_="yaw / 90", pu="(q_ + 1) * 3.4531 + (q_ > 2 ? 4 * (hx_ - 2.2) + 2 * (hz_ - 2.2) : q_ > 1 ? 2 * (hx_ - 2.2) + 2 * (hz_ - 2.2) : q_ > 0 ? 2 * (hx_ - 2.2) : 0) + l_ - 2.2 + uc"),
              count="panels ? 32 * tn : 0", when="j < m_ && room > 1.6", turn=["-tip", "yaw", 0], fit=True, grain="x") for lo, hi, wide, shift in (("0.33", "(cl + 0.01)", "0.53 * room / m_", "0"), ("0.045", "0.27", "0.53 * room / m_", "0.5"))],
     stairs(0, "s * 180", "stairs == 0 ? 2 : 1", "0", "tz + 0.38", "zf_", "stairs < 2", "cz"),
     stairs(1, "90 + s * 180", "2", "0", "tx + 0.38", "w / 2", "stairs == 0", "cz"),
     stairs(2, "0", "1", "-xo", "tz + 0.38", "zf_", "stairs == 2", "cz"), stairs(3, "0", "1", "xo", "tz + 0.38", "zf_", "stairs == 2", "cz"),
     temple("0", "temple && stairs != 2"), temple("-xo", "temple && stairs == 2"), temple("xo", "temple && stairs == 2")],
    dict(th="temple ? clamp(h * 0.235, 3.8, 7.4) : 0", hh="h - th", tn="clamp(terraces, 2, max(2, floor(hh / 1.5)))", t1="hh / tn", nz="stairs == 0 ? 2 : stairs == 3 ? 0 : 1", nx="stairs == 0 ? 2 : 0", twin="stairs == 2",
         tt_="min(tw, 0.4 * w, 0.4 * d)", tmin="temple ? (twin ? min(tw, sw * 1.3) + 0.8 : tt_ / 2 + 1.5) : max(3, 0.11 * w)", tminz="temple ? tt_ * 0.42 + 1.5 : max(3, 0.11 * d)",
         # how far the stairs stand out before the foot: so much that no terrace comes through the steps
         px="nx > 0 ? max(min(4.4, 0.17 * min(hh, w / 2)), (1.0 * (tn - 1) + w / 2 - max(min(tmin, w / 2 - 0.3 * hh - 3), w / 2 - 1.05 * hh, 2.6)) / tn) : 0",
         dz_="nz == 1 ? d / 2 + 2 : d / 2", pz="nz > 0 ? max(min(4.4, 0.17 * min(hh, d / 2)), (1.0 * (tn - 1) + dz_ - max(min(tminz, dz_ - 0.3 * hh - 3), dz_ - 1.05 * hh, 2.6)) / tn) : 0",
         bx="(w - nx * px) / 2", bz="(d - nz * pz) / 2", cz="nz == 1 ? -pz / 2 : 0", zf_="bz + pz",
         tx="clamp(max(tmin, bx + px - 1.05 * hh), 2.6, max(bx - 0.3 * hh, 2.6))", tz="clamp(max(tminz, zf_ - 1.05 * hh), 2.6, max(bz - 0.3 * hh, 2.6))",
         lean="min(0.27 * t1, 0.62 * min(bx - tx, bz - tz) / tn)", pout="panels ? 0.18 : 0.02", ca="1 - min(0.18, 0.5 / t1)", cb="ca - min(0.05, 0.16 / t1)", cl="panels ? cb - min(0.10, 0.4 / t1) : cb - 0.02", tip="atan2(lean, t1)", tl="t1 / cos(tip)", deep_="4 * ceil((cb * tl + pout + 0.4) / 4) - cb * tl - pout", sx="(bx - tx - lean) / (tn - 1)", sz="(bz - tz - lean) / (tn - 1)",
         bal="clamp(sw * 0.14, 0.45, 1.3)", ws="min(sw, (twin ? tx - 0.5 : 2 * min(tx, nx > 0 ? tz : tx) - 0.4) - 2 * bal)", ns="clamp(round(hh / 0.262), 6, 118)", hs="hh / ns",
         tw_="min(tt_, twin ? min(tx - 0.6, ws + 2 * bal - 0.5) : 2 * (tx - 0.7))", td_="min(tt_ * 0.84, 2 * (tz - 0.7))", xo="ws / 2 + bal + 0.01", wl="min(0.85, 0.13 * min(tw_, td_))", cols="tw_ > 6.2 ? 2 : 0", dw_="clamp(tw_ * 0.12, 0.8, 1.6)", side_="cols > 0 ? tw_ / 2 - 1.5 * dw_ - 1.24 : (tw_ - dw_) / 2"),
    anchors=[anchor("top", "stand", [0, "hh", "cz + tz - 0.6"], 0), anchor("foot", "stand", [0, 0, "d / 2 - 0.2"], 180, when="stairs < 2")],
    facts=[fact("steps", "Degraus em cada escadaria", "Steps in each flight", "stairs < 3 ? ns : 0"), fact("top", "Altura da plataforma", "Height of the platform", "hh", "m")],
    over="max(deep_, 0.6 * t1) + 0.3", loose=True)  # the checker counts a swept outline on every side of its path; the stone itself stays in the box


# ------------------------------------------------------------------ pieces of buildings that several monuments share
def cornice(y, high, out, x, z, material, levels=MID, cx=0, cz=0, at=None, **k):
    """A classical cornice round a rectangle: bed, ovolo, corona with its drip, cyma. `high` and `out` are its size."""
    o, u = (lambda a: f"{a} * ({out})"), (lambda a: f"{a} * ({high})")
    pts = [[0, 0], [o(0.10), 0], [o(0.12), u(0.13)], [o(0.20), u(0.16)], [o(0.34), u(0.30)], [o(0.36), u(0.38)], [o(0.74), u(0.40)], [o(0.76), u(0.66)], [o(0.82), u(0.70)], [o(0.88), u(0.86)], [o(1), u(0.92)], [o(1), high], ["-0.12", high], ["-0.12", 0]]
    return part("tube", material, levels, at or [cx, 0, 0], points=pts, path=ring(x, z, y, cz), **k)


def arc(cx, cy, r, a, b, n):
    """Points on an arc from a to b degrees, both ends with it: where many arches are drawn, their corners are counted here and not by the mesher."""
    return [[f"{cx} + ({r}) * {math.cos(math.radians(a + (b - a) * k / n)):.4f}", f"{cy} + ({r}) * {math.sin(math.radians(a + (b - a) * k / n)):.4f}"] for k in range(n + 1)]


arch_line = lambda cx, y0, hw, hs, n=8: [[f"{cx} - ({hw})", y0], [f"{cx} + ({hw})", y0], *arc(cx, f"{y0} + ({hs})", hw, 0, 180, n)]  # an opening with a round head, anticlockwise


def arch_piece(w, r, high, deep, at, material, levels=ALL, n=8, **k):
    """The piece of wall over an arch: as wide as the bay, from the springing up."""
    return prism(deep, [[f"-({w}) / 2", 0], *arc("0", "0", r, 180, 0, n), [f"({w}) / 2", 0], [f"({w}) / 2", high], [f"-({w}) / 2", high]], at, material, levels, **k)


def arch_band(r, wide, deep, at, material, levels=MID, n=8, **k):
    """An archivolt: the half ring over an arch."""
    return prism(deep, [*arc("0", "0", f"{r} + {wide}", 0, 180, n), *arc("0", "0", r, 180, 0, n)], at, material, levels, **k)


def arch_ring(hw, hs, wide, deep, at, material, levels=MID, foot=True, n=8, **k):
    """A frame round an opening with a round head, with a sill or down to the ground."""
    o = f"({hw} + {wide})"
    if foot:
        return prism(deep, [[f"-{o}", f"-({wide})"], [o, f"-({wide})"], *arc("0", hs, o, 0, 180, n)], at, material, levels, holes=[arch_line("0", "0", hw, hs, n)], **k)
    return prism(deep, [[f"-{o}", 0], [f"-({hw})", 0], *arc("0", hs, hw, 180, 0, n), [hw, 0], [o, 0], *arc("0", hs, o, 0, 180, n)], at, material, levels, **k)


def turned_post(r, h, at, material, levels=MID, around=8, **k):
    """A baluster, an urn, a small column: a body turned on the lathe, light enough to be set in rows."""
    rings = [(0, 0.75), (0.34, 1.0), (0.80, 0.42), (1, 0.8)]
    return skin([[0, f"{a} * ({h})", 0] for a, _ in rings], [[f"{b} * ({r})"] * 2 for _, b in rings], at, material, levels, around=around, steps=1, **k)


def urn(r, h, at, material, levels=MID, **k):
    """An urn with a knob, for the corners of a balustrade."""
    rings = [(0, 0.62), (0.08, 0.55), (0.14, 0.26), (0.34, 0.86), (0.48, 1.0), (0.62, 0.78), (0.74, 0.28), (0.87, 0.42), (1, 0.03)]
    return skin([[0, f"{a} * ({h})", 0] for a, _ in rings], [[f"{b} * ({r})"] * 2 for _, b in rings], at, material, levels, around=14, steps=2, **k)


# ------------------------------------------------------------------ bell tower: the Venetian kind with a cone or a pyramid, and the Florentine one in marble
IT = "style < 2"


def shaft():
    """Four walls storey by storey with their small windows, strips that stand out, the door."""
    face = dict(yaw="(i % 4) * 90", s="floor(i / 4)", ww="i % 2 == 0 ? wo : wo - 2 * t")
    lit = dict(yaw="(i % 2) * 180", s="floor(i / 2)", ww="wo")
    mid = on_face(0, "pl + s * st", "wo / 2 - t / 2", "yaw")
    plain = [["-ww / 2", 0], ["ww / 2", 0], ["ww / 2", "st"], ["-ww / 2", "st"]]
    wx = "(0.5 * bb + sw - wo / 2)"  # the window stands in the bay at the left
    win = lambda y, out: on_face(wx, f"pl + s * st + 0.42 * st + {y}", f"wo / 2 + {out}", "yaw")
    k = dict(let=lit, count="2 * nst", when="s > 0", turn=[0, "yaw", 0])  # windows to the front and the back, as in the photograph
    return [
        prism("t", plain, mid, "brick", NEAR, joined=True, grain="x", holes=[arch_line(wx, "0.42 * st", "wr", "wr * 2.1")], **k),
        box("ww", "st", "t", mid, "brick", [1, 1], joined=True, grain="x", hide="top bottom", **k),
        box("t", "hs_", "wo - 2 * t", ["(i == 0 ? -1 : 1) * (wo / 2 - t / 2)", "pl", 0], "brick", MID, count=2, joined=True, hide="top bottom front back"),
        prism("t", plain, mid, "brick", MID, let=face, count=4, when="i == 2", turn=[0, "yaw", 0], joined=True, grain="x"),
        prism("t", [["-wo / 2", 0], ["-dr", 0], *arc("0", "dh", "dr", 180, 0, 10), ["dr", 0], ["wo / 2", 0], ["wo / 2", "st"], ["-wo / 2", "st"]], [0, "pl", "wo / 2 - t / 2"], "brick", MID, joined=True, grain="x"),
        arch_ring("wr", "wr * 2.1", "0.45 * wr", 0.14, win("0", "0.01"), "trim", NEAR, **k),
        box("2.9 * wr", "4 * wr", 0.05, win("-0.45 * wr", "0.02"), "white", [1, 1], hide="back left right", **k), box("2 * wr", "2.9 * wr", 0.03, win("0", "0.05"), "ebonised", [1, 1], hide="back", **k),
        box("3.3 * wr", 0.09, 0.24, win("-0.45 * wr - 0.07", "0.05"), "white", NEAR, **k),
        box(0.025, "wr * 3.05", 0.025, on_face(f"{wx} + (floor(i / (2 * nst)) - 0.5) * 0.7 * wr", "pl + s * st + 0.42 * st", "wo / 2 - 0.16", "yaw"), "iron_black", NEAR, let=dict(yaw="(i % 2) * 180", s="floor(i / 2) % nst"), count="4 * nst", when="s > 0", turn=[0, "yaw", 0], hide="top bottom"),
        # strips that stand out, the corners first
        box("sw", "hs_", "sw", ["(i % 2 == 0 ? -1 : 1) * (w / 2 - sw / 2)", "pl", "(i < 2 ? 1 : -1) * (w / 2 - sw / 2)"], "brick", MID, count=4, joined=True, grain="x", hide="bottom top", round=0.02),
        box("0.8 * sw", "hs_", 0.2, on_face("(i % 2 == 0 ? -1 : 1) * (bb / 2 + 0.4 * sw)", "pl", "w / 2 - 0.105", "floor(i / 2) * 90"), "brick", MID, count="nb > 1 ? 8 : 0", turn=[0, "floor(i / 2) * 90", 0], joined=True, grain="x", hide="bottom top back"),
        # the arches that close the bays under the white work
        arch_piece("bb + 0.02", "0.42 * bb", "0.62 * bb", 0.14, on_face("(i % nb - (nb - 1) / 2) * (bb + 0.8 * sw)", "ys - 0.62 * bb", "wo / 2 + 0.005", "floor(i / nb) * 90"), "brick", NEAR, count="4 * nb", turn=[0, "floor(i / nb) * 90", 0], joined=True, grain="x"),
        moulding([[0.13, 0], [0.13, 0.08], [0.03, 0.16], [-0.05, 0.16], [-0.05, 0]], "w / 2", "w / 2", "trim", MID, "pl - 0.16"),
        # the door: a leaf of boards with its straps
        arch_ring("dr", "dh", 0.2, 0.34, [0, "pl", "wo / 2 + 0.05"], "trim", MID, foot=False, n=10),
        prism(0.07, arch_line("0", "0.02", "dr - 0.012", "dh - 0.02", 10), [0, "pl", "wo / 2 - 0.25"], "wood", MID, moves="door", grain="y"),
        box("1.5 * dr", 0.07, 0.012, ["-0.2 * dr", "pl + (i == 0 ? 0.28 : 0.86) * dh", "wo / 2 - 0.209"], "iron_black", NEAR, count=2, moves="door", round=0.003),
        cyl(0.045, 0.03, ["0.62 * dr", "pl + 1.0", "wo / 2 - 0.2"], "iron_black", NEAR, moves="door", turn=[90, 0, 0]),
        box(0.009, "dh + 0.86 * sqrt(max(0.01, dr * dr - pow(abs(i - 2) * 0.33 * dr, 2))) - 0.04", 0.004, ["(i - 2) * 0.33 * dr", "pl + 0.03", "wo / 2 - 0.2135"], "ebonised", NEAR, count=5, moves="door", hide="back top bottom"),
        # from far away: plain blocks
        box("w", "hs_ + pl", "w", [0, 0, 0], "brick", FAR, joined=True, grain="x", hide="bottom top"), box("w + 0.24", "pl", "w + 0.24", [0, 0, 0], "white", FAR, hide="bottom"),
        box("2.7 * wr", "3.8 * wr", 0.05, win("-0.4 * wr", "0.12"), "white", FAR, hide="back top bottom left right", **k), box("1.7 * wr", "2.6 * wr", 0.05, win("0.1 * wr", "0.16"), "ebonised", FAR, hide="back top bottom left right", **k),
        box("w + 0.1", "0.2 * v", "w + 0.1", [0, "ys", 0], "white", FAR), box("1.15 * w", "0.12 * v", "1.15 * w", [0, "ys + 0.2 * v", 0], "white", FAR), box("0.9 * w", "0.87 * v", "0.9 * w", [0, "yb - 0.07 * v", 0], "white", FAR), box("1.04 * w", "0.14 * v", "1.04 * w", [0, "yb + 0.8 * v", 0], "white", FAR),
        box("0.9 * ab", "0.55 * v", 0.05, on_face("(i % arches - (arches - 1) / 2) * ab", "yb + 0.1 * v", "0.45 * w", "floor(i / arches) * 90"), "ebonised", FAR, count="4 * arches", turn=[0, "floor(i / arches) * 90", 0], hide="back top bottom left right")]


def foot_of_wall():
    """The stone foot, open where the door is."""
    side = "(w / 2 + 0.12 - dr)"
    return [box(f"{side}", "pl - 0.1", "t + 0.2", [f"(i == 0 ? -1 : 1) * (dr + {side} / 2)", 0, "w / 2 + 0.12 - (t + 0.2) / 2"], "white", ALL, count=2, joined=True, round=0.03, hide="bottom"),
            box("w + 0.24", "pl - 0.1", "t + 0.2", [0, 0, "-(w / 2 + 0.12 - (t + 0.2) / 2)"], "white", ALL, joined=True, round=0.03, hide="bottom"),
            box("t + 0.2", "pl - 0.1", "w - 2 * t - 0.14", ["(i == 0 ? -1 : 1) * (w / 2 + 0.12 - (t + 0.2) / 2)", 0, 0], "white", ALL, count=2, joined=True, hide="bottom front back"),
            box("w - 2 * t + 0.1", 0.12, "w - 2 * t + 0.1", [0, "pl - 0.12", 0], "steps", ALL, joined=True, hide="bottom left right front back"),
            box("2 * dr + 0.02", "pl", "t + 0.24", [0, 0, "w / 2 + 0.12 - (t + 0.2) / 2"], "white", ALL, hide="bottom"),
            box("2 * dr + 0.7 + 0.3 * (nstep - 1 - i) * 2", "(i + 1) * pl / (nstep + 1)", "0.3", [0, 0, "w / 2 + 0.12 + 0.3 * (nstep - i) - 0.15"], "white", ALL, count="nstep", round=0.02, hide="bottom back")]


def inner_stair():
    """Flights along the four walls, a landing in each corner, up to the bells."""
    f = dict(q="floor(i / nf)", yaw="(q + 1) * 90", j="i % nf")
    out_ = "ln / 2 - fw / 2"
    return [box("run / nf + 0.03", "rise", "fw", on_face("-run / 2 + run * (j + 0.5) / nf", "pl + (q * (nf + 1) + j) * rise", out_, "yaw"), "steps", NEAR, let=f, count="nf * nq", turn=[0, "yaw", 0], hide="front"),
            # the floor of the bells, open over the last flight, with a rail round the opening
            box("ln + 0.1", 0.24, "ln - fw + 0.05", on_face(0, "yb - 0.24", "-fw / 2 - 0.02", "nq * 90"), "steps", MID, turn=[0, "nq * 90", 0]), box("fw + 0.05", 0.24, "fw + 0.05", on_face("ln / 2 - fw / 2", "yb - 0.24", out_, "nq * 90"), "steps", NEAR, turn=[0, "nq * 90", 0]),
            box("ln - fw", 0.05, 0.05, on_face("-fw / 2", "yb + (i == 0 ? 0.55 : 1.02)", "ln / 2 - fw - 0.04", "nq * 90"), "iron_black", NEAR, count=2, turn=[0, "nq * 90", 0]), box(0.04, 1.03, 0.04, on_face("-ln / 2 + 0.1 + (ln - fw - 0.12) * i / 4", "yb", "ln / 2 - fw - 0.04", "nq * 90"), "iron_black", NEAR, count=5, turn=[0, "nq * 90", 0], hide="bottom"),
            box("fw + 0.02", 0.18, "fw + 0.02", on_face("ln / 2 - fw / 2", "pl + (q + 1) * (nf + 1) * rise - 0.18", out_, "(q + 1) * 90"), "steps", NEAR, let=dict(q="i"), count="nq - 1", turn=[0, "(q + 1) * 90", 0]),
            tube(0.022, [["-run / 2 + 0.02", "rise", 0], ["-run / 2 + 0.02", "rise + 0.95", 0], ["run / 2", "nf * rise + 0.95", 0], ["run / 2", "nf * rise", 0]], on_face(0, "pl + q * (nf + 1) * rise", "ln / 2 - fw + 0.05", "(q + 1) * 90"), "iron_black", NEAR, let=dict(q="i"), count="nq", turn=[0, "(q + 1) * 90", 0], section="square")]


bell_line = [(1.0, 0), (0.985, 0.07), (0.82, 0.30), (0.70, 0.62), (0.63, 1.02), (0.57, 1.24), (0.40, 1.41), (0, 1.47)]
bell_inside = [(0, 1.25), (0.56, 1.1), (1.0, 0)]


def bells(ya, floor_):
    """Bells of bronze under oak headstocks, each with its clapper; they swing out towards the openings, in a timber frame that stands on the floor."""
    x, bm, bh = "(i - (bells - 1) / 2) * bsp", "clamp(0.22 * br, 0.1, 0.2)", "clamp(0.28 * br, 0.14, 0.26)"
    top = f"{ya} - 0.055 * br"
    fz = "(lb / 2 - 0.25)"
    return [lathe([[f"{a} * br", f"{b} * br"] for a, b in bell_line + bell_inside], [x, f"{ya} - 1.62 * br", 0], "bronze_old", NEAR, count="bells", moves="bell"),
            cyl("0.93 * br", "1.4 * br", [x, f"{ya} - 1.6 * br", 0], "bronze_old", [1, 1], top="0.55 * br", count="bells", moves="bell"),
            box("1.5 * br", "0.34 * br", "0.3 * br", [x, f"{ya} - 0.17 * br", 0], "wood", MID, count="bells", moves="bell", round=0.006),
            box("0.12 * br", "0.24 * br", "0.42 * br", ["(floor(i / 2) - (bells - 1) / 2) * bsp + (i % 2 == 0 ? -1 : 1) * 0.3 * br", f"{ya} - 0.3 * br", 0], "iron_black", NEAR, count="2 * bells", moves="bell"),
            skin([[0, 0, 0], [0, "0.1 * br", 0], [0, "0.28 * br", 0], [0, "1.3 * br", 0]], [["0.05 * br"] * 2, ["0.11 * br"] * 2, ["0.03 * br"] * 2, ["0.03 * br"] * 2], [x, f"{ya} - 1.70 * br", 0], "iron_black", NEAR, count="bells", moves="bell", around=10, steps=2),
            cyl("0.05 * br", "1.72 * br", [x, f"{ya} - 0.86 * br", 0], "iron_black", MID, count="bells", moves="bell", turn=[0, 0, 90]),
            box(bm, bh, "lb - 0.2", ["(i - bells / 2) * bsp", f"{top} - {bh}", 0], "wood", MID, count="bells + 1", round=0.006),
            box(bm, f"{top} - {bh} - {floor_}", bm, ["(floor(i / 2) - bells / 2) * bsp", floor_, f"(i % 2 == 0 ? -1 : 1) * {fz}"], "wood", MID, count="2 * (bells + 1)", hide="bottom top"),
            tube("0.055 + 0.02 * br", [["0", "0.06", f"(i % 2 == 0 ? -1 : 1) * 0.1 * {fz}"], ["0", f"{top} - {bh} - {floor_} - 0.05", f"(i % 2 == 0 ? -1 : 1) * 0.94 * {fz}"]], ["(floor(i / 2) - bells / 2) * bsp", floor_, 0], "wood", MID, count="2 * (bells + 1)", section="square"),
            box(f"bells * bsp + {bm} + 0.1", bh, bm, [0, f"{top} - 2 * {bh} + 0.02", f"(i == 0 ? -1 : 1) * {fz}"], "wood", MID, count=2, round=0.006)]


def belfry():
    """The white storey for the bells: a frieze, a cornice, a leaning foot, piers and arches on small columns, an entablature, a balustrade."""
    f = dict(yaw="floor(i / arches) * 90", j="i % arches", u="(j - (arches - 1) / 2) * ab")
    g = dict(yaw="floor(i / (arches + 1)) * 90", j="i % (arches + 1)", u="(j - arches / 2) * ab")
    H = "(0.45 * w)"
    return [
        moulding([[0.03, 0], [0.03, "0.03 * v"], [0.0, "0.035 * v"], [0.0, "0.2 * v"], [-0.5, "0.2 * v"], [-0.5, 0]], "w / 2", "w / 2", "trim", MID, "ys"),
        cornice("ys + 0.2 * v", "0.12 * v", "0.085 * w", "w / 2", "w / 2", "trim"),
        moulding([["0.058 * w", 0], ["0.052 * w", "0.018 * v"], ["0.024 * w", "0.03 * v"], ["0.004 * w", "0.062 * v"], ["0.004 * w", "0.075 * v"], [-0.3, "0.075 * v"], [-0.3, 0]], H, H, "trim", MID, "ys + 0.32 * v"),
        # piers at the corners, with a flat strip on each face
        box("cp", "0.8 * v", "cp", [f"(i % 2 == 0 ? -1 : 1) * ({H} - cp / 2)", "yb", f"(i < 2 ? 1 : -1) * ({H} - cp / 2)"], "white", MID, count=4, joined=True, grain="x", round=0.02, hide="top bottom"),
        box("0.52 * cp", "0.8 * v - 0.06", 0.12, on_face("(i % 2 == 0 ? -1 : 1) * (0.45 * w - 0.5 * cp)", "yb + 0.02", f"{H} + 0.02", "yaw"), "white", MID, let=dict(yaw="floor(i / 2) * 90"), count=8, turn=[0, "yaw", 0], joined=True, grain="x", hide="back top bottom"),
        box("0.52 * cp + 0.08", "0.05 * v", 0.16, on_face("(i % 2 == 0 ? -1 : 1) * (0.45 * w - 0.5 * cp)", "(i % 4 < 2 ? yb + 0.02 : yb + 0.74 * v)", f"{H} + 0.03", "yaw"), "white", MID, let=dict(yaw="floor(i / 4) * 90"), count=16, turn=[0, "yaw", 0], hide="back"),
        # breast wall, arches, wall over them
        box("0.9 * w - 2 * cp + 0.02", "0.1 * v", "tb", on_face(0, "yb", f"{H} - tb / 2 - 0.02", "i * 90"), "white", MID, count=4, turn=[0, "i * 90", 0], joined=True, grain="x", hide="bottom left right"),
        box("0.9 * w - 2 * cp + 0.02", 0.07, "tb + 0.12", on_face(0, "yb + 0.1 * v - 0.01", f"{H} - tb / 2 - 0.02", "i * 90"), "white", MID, count=4, turn=[0, "i * 90", 0], round=0.006),
        arch_piece("ab + 0.004", "ar", "0.7 * v - osp", "tb", on_face("u", "yb + 0.1 * v + osp", f"{H} - tb / 2 - 0.02", "yaw"), "white", NEAR, let=f, count="4 * arches", turn=[0, "yaw", 0], joined=True, grain="x", n=12),
        arch_piece("ab + 0.004", "ar", "0.7 * v - osp", "tb", on_face("u", "yb + 0.1 * v + osp", f"{H} - tb / 2 - 0.02", "yaw"), "white", [1, 1], let=f, count="4 * arches", turn=[0, "yaw", 0], joined=True, grain="x", n=6),
        arch_band("ar", "0.15 * ab", "tb + 0.10", on_face("u", "yb + 0.1 * v + osp", f"{H} - tb / 2 - 0.02", "yaw"), "trim", NEAR, n=12, let=f, count="4 * arches", turn=[0, "yaw", 0]),
        skin([[0, 0, 0], [0, "0.35 * (osp - 0.22 * ab)", 0], [0, "osp - 0.22 * ab", 0]], [["rc"] * 2, ["1.03 * rc"] * 2, ["0.84 * rc"] * 2], on_face("u", "yb + 0.1 * v + 0.06 + 0.08 * ab", f"{H} - tb / 2 - 0.02", "yaw"), "trim", MID, let=g, count="4 * (arches + 1)", around=12, steps=1, hide="top bottom"),
        box("2.7 * rc", "0.1 * ab", "max(2.7 * rc, tb * 0.8)", on_face("u", "yb + 0.1 * v + 0.05", f"{H} - tb / 2 - 0.02", "yaw"), "trim", MID, let=g, count="4 * (arches + 1)", turn=[0, "yaw", 0], hide="bottom"),
        skin([[0, 0, 0], [0, "0.03 * ab", 0], [0, "0.09 * ab", 0], [0, "0.13 * ab", 0]], [["1.1 * rc"] * 2, ["1.1 * rc"] * 2, ["1.35 * rc"] * 2, ["1.55 * rc"] * 2], on_face("u", "yb + 0.1 * v + osp - 0.17 * ab", f"{H} - tb / 2 - 0.02", "yaw"), "trim", NEAR, let=g, count="4 * (arches + 1)", around=10, steps=1, square=0.3, turn=[0, "yaw", 0], hide="top"),
        box("3.1 * rc", "0.05 * ab", "tb + 0.06", on_face("u", "yb + 0.1 * v + osp - 0.05 * ab", f"{H} - tb / 2 - 0.02", "yaw"), "trim", MID, let=g, count="4 * (arches + 1)", turn=[0, "yaw", 0]),
        cornice("yb + 0.8 * v", "0.14 * v", "0.075 * w", H, H, "trim"),
        box("0.9 * w - 0.1", "0.13 * v", "0.9 * w - 0.1", [0, "yb + 0.805 * v", 0], "white", ALL, joined=True, hide="left right front back"),
        # balustrade
        box("0.085 * w", "0.17 * v", "0.085 * w", ["(i % 2 == 0 ? -1 : 1) * 0.43 * w", "ye", "(i < 2 ? 1 : -1) * 0.43 * w"], "white", ALL, count=4, round=0.006, hide="bottom"),
        box("0.05 * w", "0.17 * v", "0.06 * w", on_face("(i % 2 == 0 ? -1 : 1) * 0.13 * w", "ye", "0.43 * w", "floor(i / 2) * 90"), "white", MID, count=8, turn=[0, "floor(i / 2) * 90", 0], hide="bottom"),
        box("0.78 * w", "0.032 * v", "0.062 * w", on_face(0, "i < 4 ? ye : ye + 0.138 * v", "0.43 * w", "i * 90"), "white", ALL, count=8, turn=[0, "i * 90", 0], round=0.006, hide="bottom left right"),
        turned_post("0.014 * w", "0.108 * v", on_face("(j - 1) * 0.262 * w + (k - 1.5) * 0.052 * w", "ye + 0.03 * v", "0.43 * w", "yaw"), "trim", NEAR, let=dict(yaw="floor(i / 12) * 90", j="floor(i / 4) % 3", k="i % 4"), count=48, around=6),
        box("0.022 * w", "0.112 * v", "0.022 * w", on_face("(j - 1) * 0.262 * w + (k - 1.5) * 0.052 * w", "ye + 0.028 * v", "0.43 * w", "yaw"), "white", [1, 1], let=dict(yaw="floor(i / 12) * 90", j="floor(i / 4) % 3", k="i % 4"), count=48, hide="top bottom"),
    ]


def finial(y0, high, r):
    """What closes the top: a neck of copper, a gilt ball, a plain cross."""
    return [lathe([[f"{r}", 0], [f"{r} * 1.15", f"0.05 * {high}"], [f"{r} * 0.55", f"0.13 * {high}"], [f"{r} * 0.4", f"0.3 * {high}"], [f"{r} * 0.62", f"0.33 * {high}"], [0, f"0.37 * {high}"]], [0, y0, 0], "roof", MID),
            skin([[0, f"{0.105 * math.sin(math.radians(a)):.4f} * {high}", 0] for a in (-88, -45, 0, 45, 88)], [[f"{0.105 * math.cos(math.radians(a)):.4f} * {high}"] * 2 for a in (-88, -45, 0, 45, 88)], [0, f"{y0} + 0.44 * {high}", 0], "gilt_leaf", ALL, around=16, steps=2),
            box(f"0.045 * {high}", f"0.48 * {high}", f"0.045 * {high}", [0, f"{y0} + 0.52 * {high}", 0], "iron_black", ALL, round=0.004), box(f"0.27 * {high}", f"0.045 * {high}", f"0.045 * {high}", [0, f"{y0} + 0.82 * {high}", 0], "iron_black", ALL, round=0.004)]


def cone_crown():
    """A round drum of brick with white strips and swags, and a cone of copper sheets."""
    R = "(0.335 * w)"
    on = lambda u, out, y, k=12: [f"({R} + {out}) * sin((i + {u}) * {360 / k})", y, f"({R} + {out}) * cos((i + {u}) * {360 / k})"]
    yaw = lambda u, k=12: [0, f"(i + {u}) * {360 / k}", 0]
    return [cyl(R, "0.5 * v", [0, "ye", 0], "brick", ALL), lathe([[f"{R} + 0.05", 0], [f"{R} + 0.05", "0.05 * v"], [f"{R}", "0.06 * v"]], [0, "ye", 0], "white", MID),
            box("0.045 * w", "0.44 * v", 0.12, on(0, 0.0, "ye"), "white", MID, count=12, turn=yaw(0), round=0.006, hide="back bottom top"),
            box("0.09 * w", "0.16 * v", 0.10, on(0.5, -0.01, "ye + 0.185 * v", 12), "white", MID, count=12, when="i % 3 == 1", turn=yaw(0.5), hide="back"),
            box("0.062 * w", "0.13 * v", 0.10, on(0.5, 0.005, "ye + 0.2 * v", 12), "ebonised", MID, count=12, when="i % 3 == 1", turn=yaw(0.5), hide="back"),
            box("0.085 * w", "0.016 * v", 0.14, on(0.5, 0.01, "ye + 0.2 * v - 0.016 * v", 12), "white", MID, count=12, when="i % 3 == 1", turn=yaw(0.5), round=0.005),
            skin([["-0.066 * w", "0.055 * v", 0], ["-0.035 * w", "0.012 * v", 0.02], [0, 0, 0.03], ["0.035 * w", "0.012 * v", 0.02], ["0.066 * w", "0.055 * v", 0]], [["0.008 * v"] * 2, ["0.014 * v"] * 2, ["0.02 * v"] * 2, ["0.014 * v"] * 2, ["0.008 * v"] * 2], on(0.5, 0.01, "ye + 0.335 * v"), "trim", NEAR, count=12, when="i % 3 != 1", turn=yaw(0.5), around=7, steps=2),
            lathe([[f"{R}", 0], [f"{R} + 0.03 * w", "0.012 * v"], [f"{R} + 0.035 * w", "0.04 * v"], [f"{R} + 0.055 * w", "0.05 * v"], [f"{R} + 0.06 * w", "0.075 * v"], [f"{R} - 0.1", "0.075 * v"]], [0, "yd - 0.075 * v", 0], "trim", MID),
            lathe([["0.405 * w", 0], ["0.402 * w", "0.016 * v"], ["0.355 * w", "0.12 * v"], ["0.075 * w", "1.24 * v"], ["0.095 * w", "1.25 * v"], ["0.095 * w", "1.28 * v"], ["0.06 * w", "1.3 * v"]], [0, "yd", 0], "roof", MID, grain="x"),
            lathe([["0.405 * w", 0], ["0.36 * w", "0.1 * v"], ["0.07 * w", "1.28 * v"], ["0.012 * w", "1.43 * v"]], [0, "yd", 0], "roof", FAR, grain="x"),
            urn("0.042 * w", "0.19 * v", ["(i % 2 == 0 ? -1 : 1) * 0.43 * w", "ye + 0.17 * v", "(i < 2 ? 1 : -1) * 0.43 * w"], "trim", MID, count=4)]


def pyramid_crown():
    """A square storey of brick in a white frame, and a pyramid of copper between white hips."""
    H, a = "(0.385 * w)", "0.44 * v"
    return [box(f"2 * {H}", "0.5 * v", f"2 * {H}", [0, "ye", 0], "brick", ALL, joined=True, grain="x", hide="bottom top"),
            moulding([[0.03, 0], [0.03, "0.05 * v"], [0.0, "0.06 * v"], [-0.2, "0.06 * v"], [-0.2, 0]], H, H, "trim", MID, "ye"),
            box("0.08 * w", "0.5 * v", "0.08 * w", ["(i % 2 == 0 ? -1 : 1) * (0.385 * w - 0.036 * w)", "ye", "(i < 2 ? 1 : -1) * (0.385 * w - 0.036 * w)"], "white", ALL, count=4, joined=True, round=0.006, hide="top bottom"),
            prism(0.14, [["-0.29 * w", 0], ["0.29 * w", 0], ["0.29 * w", "0.33 * v"], ["-0.29 * w", "0.33 * v"]], on_face(0, "ye + 0.09 * v", f"{H} + 0.02", "i * 90"), "white", MID, count=4, turn=[0, "i * 90", 0], round=0.02, holes=[[["-0.262 * w", "0.028 * w"], ["0.262 * w", "0.028 * w"], ["0.262 * w", "0.33 * v - 0.028 * w"], ["-0.262 * w", "0.33 * v - 0.028 * w"]]]),
            cornice("yd - 0.09 * v", "0.09 * v", "0.055 * w", H, H, "trim"), box("0.74 * w", "0.06 * v", "0.74 * w", [0, "yd - 0.062 * v", 0], "trim", ALL, hide="left right front back bottom", joined=True),
            box("0.77 * w", "1.28 * v", "0.77 * w", [0, "yd", 0], "roof", ALL, taper=0.1, turn=[180, 0, 0], hide="top", grain="x"),
            tube("0.026 * w", [["(i % 2 == 0 ? -1 : 1) * 0.372 * w", "0", "(i < 2 ? 1 : -1) * 0.372 * w"], ["(i % 2 == 0 ? -1 : 1) * 0.034 * w", "1.29 * v", "(i < 2 ? 1 : -1) * 0.034 * w"]], [0, "yd", 0], "trim", ALL, count=4, section="square"),
            box("0.1 * w", "0.05 * v", "0.1 * w", [0, "yd + 1.27 * v", 0], "white", ALL, round=0.02)]


MB = "style == 2"
LEVELS = (0.02, 0.165, 0.375, 0.535, 0.695, 0.925)  # where the five storeys of the marble tower begin, as shares of its height
lev = lambda k: f"({LEVELS[k]} * h)"
octagon = lambda r: [[f"({r}) * {math.cos(math.radians(22.5 + 45 * k)) / math.cos(math.radians(22.5)):.4f}", f"({r}) * {math.sin(math.radians(22.5 + 45 * k)) / math.cos(math.radians(22.5)):.4f}"] for k in range(8)]


def inlay(w, h, at, material, count, let, levels=MID, line=None, **k):
    """A plate of coloured marble let into the wall: only its face is seen. `line`: a frame so wide instead, with the wall's own stone in the middle of it."""
    if line:
        x, y = f"0.5 * ({w})", f"({h})"
        return prism(0.05, [[f"-({x})", 0], [x, 0], [x, y], [f"-({x})", y]], at, material, levels, count=count, let=let, turn=[0, "yaw", 0], holes=[[[f"-({x}) + {line}", line], [f"{x} - {line}", line], [f"{x} - {line}", f"{y} - {line}"], [f"-({x}) + {line}", f"{y} - {line}"]]], **k)
    return box(w, h, 0.03, at, material, levels, count=count, let=let, turn=[0, "yaw", 0], hide="left right top bottom back", **k)


def lifted(at, dy):
    """The same place, higher up."""
    return [at[0], f"{at[1]} + {dy}", at[2]]


def marble_windows(k, wide, u, n, gable):
    """The windows of a storey: `n` on a face, each `wide` to either side, with tracery, a frame, a breast of stone and a gable in green lines."""
    S, lights = f"({LEVELS[k + 1] - LEVELS[k]:.3f} * h)", 2 if n == 2 else 3
    g = dict(yaw=f"floor(i / {n}) * 90", s=f"{n} == 1 ? 0 : i % 2 == 0 ? -1 : 1")
    at = lambda dy, dout: on_face(u, f"{lev(k)} + {dy}", f"wo / 2 + {dout}", "yaw")
    many = dict(let=g, count=4 * n, turn=[0, "yaw", 0])
    up, foot = (0.40, 0.17) if n == 2 else (0.34, 0.13)
    each, xs = (0.40, (-0.5, 0.5)) if n == 2 else (0.27, (-0.64, 0, 0.64))
    eyes = ((0, 0.50, 0.24),) if n == 2 else ((-0.33, 0.30, 0.16), (0.33, 0.30, 0.16), (0, 0.68, 0.18))
    ring_ = lambda x, y, r: [[f"({x} + {r * math.cos(math.radians(45 * q + 22.5)):.4f}) * {wide}", f"{up} * {S} + ({y} + {r * math.sin(math.radians(45 * q + 22.5)):.4f}) * {wide}"] for q in range(8)]
    light = lambda x: arch_line(f"{x} * {wide}", f"0.012 * {S}", f"{each} * {wide}", f"{up - 0.06} * {S}", 6)
    out = [prism("t", [["-wo / 2", 0], ["wo / 2", 0], ["wo / 2", S], ["-wo / 2", S]], on_face(0, lev(k), "wo / 2 - t / 2", "i * 90"), "white", NEAR, count=4, turn=[0, "i * 90", 0], joined=True, grain="x", holes=[arch_line(x, f"{foot} * {S}", wide, f"{up} * {S}", 8) for x in (("-tx", "tx") if n == 2 else ("0",))]),
           box("wo", S, "t", on_face(0, lev(k), "wo / 2 - t / 2", "i * 90"), "white", [1, 1], count=4, turn=[0, "i * 90", 0], joined=True, grain="x", hide="top bottom left right"),
           prism(0.17, arch_line("0", "0", f"{wide} + 0.01", f"{up} * {S}", 8), at(f"{foot} * {S}", -0.26), "trim", NEAR, holes=[light(x) for x in xs] + [ring_(*e) for e in eyes], **many),
           arch_ring(wide, f"{up} * {S}", "0.16 * tw", 0.16, at(f"{foot} * {S}", 0.03), "trim", NEAR, **many),
           box(f"1.96 * {wide}", f"{up} * {S} + 0.6 * {wide}", 0.02, at(f"{foot} * {S}", 0.01), "ebonised", [1, 1], hide="back left right top bottom", **many),
           *[box(f"0.1 * {wide}", f"{up} * {S} + 0.5 * {wide}", 0.03, on_face(f"{u} + {x} * {wide}", f"{lev(k)} + {foot} * {S}", "wo / 2 + 0.02", "yaw"), "white", [1, 1], hide="back left right top bottom", **many) for x in ((0,) if n == 2 else (-0.33, 0.33))],
           prism(0.12, [[f"-1.34 * {wide}", 0], [f"-1.18 * {wide}", 0], ["0", f"{gable} * {S}"], [f"1.18 * {wide}", 0], [f"1.34 * {wide}", 0], ["0", f"{gable + 0.05} * {S}"]], at(f"{foot + up} * {S}", 0.05), "green", MID, **many),
           box(f"2.7 * {wide}", f"0.02 * {S}", 0.18, at(f"{foot - 0.045} * {S}", 0.06), "trim", MID, **many)]
    for a in (1, -1):  # rose fields between the gable and the string over it
        tri = [[f"{a * 0.16} * {wide}", f"{gable + 0.055} * {S}"], [f"{a * 1.32} * {wide}", f"0.08 * {S}"], [f"{a * 1.32} * {wide}", f"{gable + 0.055} * {S}"]]
        out.append(prism(0.05, tri if a > 0 else tri[::-1], at(f"{foot + up} * {S}", 0.0), "rose", MID, **many))
    # the slim columns between the lights and at the jambs
    c = len(xs) - 1
    out.append(skin([[0, 0, 0], [0, f"{up - 0.07} * {S}", 0], [0, f"{up - 0.045} * {S}", 0]], [[f"{0.10 if n == 2 else 0.05} * {wide}"] * 2, [f"{0.09 if n == 2 else 0.045} * {wide}"] * 2, [f"{0.15 if n == 2 else 0.085} * {wide}"] * 2],
                    on_face(f"{u} + (q - {(c - 1) / 2}) * {0.98 if n == 2 else 0.64} * {wide}", f"{lev(k)} + {foot + 0.01} * {S}", "wo / 2 - 0.13", "yaw"), "white", NEAR, let=dict(e=f"floor(i / {c})", q=f"i % {c}", yaw=f"floor(e / {n}) * 90", s=f"{n} == 1 ? 0 : e % 2 == 0 ? -1 : 1"), count=4 * n * c, around=8, steps=1))
    return out


def marble_tower():
    """The Florentine kind: five storeys of white, green and rose marble between eight-sided buttresses, twin windows, a triple one for the bells, a cornice on corbels."""
    f4 = lambda n: dict(yaw=f"floor(i / {n}) * 90", j=f"i % {n}")
    corner_ = lambda y: ["(i % 2 == 0 ? -1 : 1) * (w / 2 - bu)", y, "(i % 4 < 2 ? 1 : -1) * (w / 2 - bu)"]
    ww, one = "(2 * wm)", dict(yaw="i * 90")  # the wall that is seen between two buttresses
    st_ = [f"({LEVELS[k + 1] - LEVELS[k]:.3f} * h)" for k in range(5)]
    plain = lambda k, **q: box("i % 2 == 0 ? wo : wo - 2 * t", st_[k], "t", on_face(0, lev(k), "wo / 2 - t / 2", "i * 90"), "white", MID, count=4, turn=[0, "i * 90", 0], joined=True, grain="x", hide="top bottom left right", **q)
    out = [plain(0, when="i > 0"), plain(1), prism("t", [["-wo / 2", 0], ["-dr", 0], *arc("0", "dh", "dr", 180, 0, 8), ["dr", 0], ["wo / 2", 0], ["wo / 2", st_[0]], ["-wo / 2", st_[0]]], [0, lev(0), "wo / 2 - t / 2"], "white", MID, joined=True, grain="x"),
           marble_windows(2, "tw", "s * tx", 2, 0.195), marble_windows(3, "tw", "s * tx", 2, 0.195), marble_windows(4, "(1.65 * tw)", "0", 1, 0.32)]
    # panels: rows of rose fields in green lines, two rows to a storey below
    for k, y0, y1, n, pointed in ((0, 0.09, 0.40, 5, False), (0, 0.47, 0.78, 5, False), (1, 0.06, 0.42, 4, True), (1, 0.48, 0.84, 4, True)):
        S, g, pw = st_[k], f4(n), f"({ww} / {n})"
        at = lambda dy, dout: on_face(f"(j - {(n - 1) / 2}) * {pw}", f"{lev(k)} + {dy}", f"wo / 2 + {dout}", "yaw")
        door = {"when": f"yaw != 0 || abs(j - {(n - 1) / 2}) * {pw} > 1.4 * dr + 0.5 * {pw}"} if k == 0 else {}
        out.append(inlay(f"0.90 * {pw}", f"{y1 - y0:.3f} * {S}", at(f"{y0} * {S}", -0.009), "green", 4 * n, g, line="0.010 * e_", **door))
        if pointed:
            m = "rose" if y0 < 0.3 else "green"
            out += [prism(0.10, arch_line("0", "0", f"0.24 * {pw}", f"{(y1 - y0) * 0.58:.3f} * {S}", 6), at(f"{y0 + 0.05} * {S}", -0.02), m, MID, let=g, count=4 * n, turn=[0, "yaw", 0]),
                    prism(0.08, arch_line("0", "0", f"0.15 * {pw}", f"{(y1 - y0) * 0.50:.3f} * {S}", 6), at(f"{y0 + 0.075} * {S}", 0.0), "white", MID, let=g, count=4 * n, turn=[0, "yaw", 0])]
        else:
            hx, hy = f"0.27 * {pw}", f"{(y1 - y0) * 0.36:.3f} * {S}"
            shape = [["0", f"-({hy})"], [hx, f"-0.5 * ({hy})"], [hx, f"0.5 * ({hy})"], ["0", hy], [f"-({hx})", f"0.5 * ({hy})"], [f"-({hx})", f"-0.5 * ({hy})"]] if y0 < 0.3 else [["0", f"-({hy})"], [hx, "0"], ["0", hy], [f"-({hx})", "0"]]
            out.append(prism(0.05, shape, at(f"{(y0 + y1) / 2:.3f} * {S}", 0.0), "rose", MID, let=g, count=4 * n, turn=[0, "yaw", 0], **door))
    # narrow fields beside the windows
    for k in (2, 3, 4):
        S, g = st_[k], dict(yaw="floor(i / 6) * 90", s="i % 2 == 0 ? -1 : 1", j="floor(i / 2) % 3")
        at = lambda dout: on_face("s * (wm - 0.026 * w)", f"{lev(k)} + (j == 0 ? 0.05 : j == 1 ? 0.21 : {0.68 if k < 4 else 0.80}) * {S}", f"wo / 2 + {dout}", "yaw")
        tall = f"(j == 1 ? {0.43 if k < 4 else 0.55} : 0.13) * {S}"
        for wide, less, dout, m in ((0.054, 0, -0.009, "green"), (0.022, 0.032, 0.004, "rose")):
            out.append(inlay(f"{wide} * w", f"{tall} - {less} * e_", lifted(at(dout), f"{less / 2} * e_"), m, 24, g, line=None if less else "0.006 * e_"))
    # buttresses of eight sides, storey after storey, with their own fields
    out.append(upright(octagon("bu"), f"{lev(5)} - {lev(0)}", corner_(lev(0)), "white", MID, count=4, grain="x"))
    for k in range(5):
        S = st_[k]
        g = dict(c="floor(i / 6)", j="floor(i / 3) % 2", q="i % 3", yaw="(c == 0 ? -90 : c == 1 ? 0 : c == 2 ? 180 : 90) + 45 * q", px="(c % 2 == 0 ? -1 : 1) * (w / 2 - bu)", pz="(c < 2 ? 1 : -1) * (w / 2 - bu)")
        for dw, high, o, m in ((0.62, 0.40, 0.006, "green"), (0.30, 0.33, 0.018, "rose")):
            out.append(inlay(f"{dw} * bu", f"{high} * {S}", [f"px + (bu + {o} - 0.015) * sin(yaw)", f"{lev(k)} + (0.27 + 0.47 * j - {high / 2:.4f}) * {S}", f"pz + (bu + {o} - 0.015) * cos(yaw)"], m, 24, g, line="0.06 * bu" if m == "green" else None))
    # strings between the storeys, white and green, round the buttresses too; a band of lozenges under each
    for k in range(6):
        y, hi = lev(k), "(0.011 * h)"
        line = [[f"{a} * bu", f"{b} * {hi}"] for a, b in ((0, -0.5), (0.10, -0.5), (0.10, -0.1), (0.17, 0.0), (0.17, 0.25), (0.12, 0.35), (0.12, 0.6), (0, 0.6))]
        out += [part("tube", "trim", MID, corner_(y), points=line, path=[[a, 0, f"-({b})"] for a, b in [*octagon("bu"), octagon("bu")[0]]], count=4), upright(octagon("1.19 * bu"), f"0.22 * {hi}", corner_(f"{y} - 0.0 * {hi}"), "green", MID, count=4),
                profile([[f"{c} - 0.1" if q in (0, 7) else c, e] for q, (c, e) in enumerate(line)], "w - 2.6 * bu", on_face(0, y, "wo / 2", "i * 90"), "trim", MID, count=4), box("w - 2.6 * bu", f"0.22 * {hi}", "0.19 * bu", on_face(0, y, "wo / 2 + 0.095 * bu", "i * 90"), "green", MID, count=4, turn=[0, "i * 90", 0], hide="back")]
        out[-2]["turn"] = [0, "i * 90 - 90", 0]
        if 0 < k < 5:
            out.append(inlay("w - 3.2 * bu", f"1.3 * {hi}", on_face(0, f"{y} - 1.95 * {hi}", "wo / 2 + 0.002", "yaw"), "marble_inlay", 4, one, fit=True))
    # cornice: small pointed arches on corbels, a parapet over them
    n, y, C, ov = 10, lev(5), "(0.045 * h)", "cv"
    cw, g = f"((w + 2 * {ov}) / {n})", f4(n)
    at = lambda dy, dout: on_face(f"(j - {(n - 1) / 2}) * {cw}", f"{y} + {dy}", dout, "yaw")
    low = [[f"{a} * {cw}", f"{b} * {C}"] for a, b in ((-0.5, 0), (-0.36, 0), (-0.31, 0.22), (0, 0.44), (0.31, 0.22), (0.36, 0), (0.5, 0), (0.5, 0.62), (-0.5, 0.62))]
    out += [prism(f"{ov} + 0.25", low, at(f"0.38 * {C}", f"w / 2 + {ov} / 2 - 0.125"), "trim", MID, let=g, count=4 * n, turn=[0, "yaw", 0]),
            prism(f"0.26 * {cw}", [["-0.3", f"-0.35 * {C}"], ["0.02", f"-0.35 * {C}"], [f"0.35 * {ov}", f"-0.05 * {C}"], [f"0.42 * {ov}", f"0.12 * {C}"], [f"{ov} - 0.02", f"0.30 * {C}"], [f"{ov} - 0.02", f"0.40 * {C}"], ["-0.3", f"0.40 * {C}"]], on_face(f"(j - {n / 2}) * {cw}", y, "w / 2", "yaw"), "trim", MID, let=f4(n + 1), count=4 * (n + 1), turn=[0, "yaw - 90", 0], when="j > 0"),
            box(f"w + 2 * {ov} + 0.02", f"0.10 * {C}", f"w + 2 * {ov} + 0.02", [0, f"{y} + {C}", 0], "green", ALL), box(f"w + 2 * {ov} + 0.16", f"0.10 * {C}", f"w + 2 * {ov} + 0.16", [0, f"{y} + 1.1 * {C}", 0], "white", ALL),
            box(f"w + 2 * {ov}", f"0.42 * {C}", 0.3, on_face(0, f"{y} + 1.2 * {C}", f"w / 2 + {ov} - 0.15", "i * 90"), "white", MID, count=4, turn=[0, "i * 90", 0], joined=True, grain="x", hide="bottom"),
            inlay(f"w + 2 * {ov} - 0.3", f"0.32 * {C}", on_face(0, f"{y} + 1.25 * {C}", f"w / 2 + {ov} - 0.008", "yaw"), "marble_inlay", 4, one, fit=True),
            box(f"w + 2 * {ov} + 0.12", f"h - {y} - 1.62 * {C}", 0.42, on_face(0, f"{y} + 1.62 * {C}", f"w / 2 + {ov} - 0.15", "i * 90"), "white", MID, count=4, turn=[0, "i * 90", 0], round=0.006),
            box(f"{ov} + 0.3", f"0.62 * {C}", f"{ov} + 0.3", [f"(i % 2 == 0 ? -1 : 1) * (w / 2 + {ov} / 2 - 0.16)", f"{y} + 0.38 * {C}", f"(i < 2 ? 1 : -1) * (w / 2 + {ov} / 2 - 0.16)"], "white", MID, count=4),
            box("wo", f"1.0 * {C}", "wo", [0, y, 0], "white", MID, joined=True, grain="x", hide="top")]
    # the door with its gable, the foot, and what is seen from far away
    flat_ = "back bottom top left right"
    dark = lambda u, n, w_, k, up_: box(w_, f"{up_} * {st_[k]}", 0.05, on_face(u, f"{lev(k)} + 0.15 * {st_[k]}", "wo / 2 + 0.05", f"floor(i / {n}) * 90"), "ebonised", FAR, count=4 * n, turn=[0, f"floor(i / {n}) * 90", 0], hide=flat_)
    out += [arch_ring("dr", "dh", "0.3 * dr", 0.4, [0, lev(0), "wo / 2 + 0.1"], "white", MID, foot=False), prism(0.36, [["-1.75 * dr", 0], ["1.75 * dr", 0], ["0", "2.3 * dr"]], [0, f"{lev(0)} + dh + 1.12 * dr", "wo / 2 + 0.1"], "white", MID), prism(0.05, [["-1.1 * dr", 0], ["1.1 * dr", 0], ["0", "1.45 * dr"]], [0, f"{lev(0)} + dh + 1.4 * dr", "wo / 2 + 0.27"], "rose", MID),
            prism(0.07, arch_line("0", "0.02", "dr - 0.012", "dh - 0.02"), [0, lev(0), "wo / 2 - 0.25"], "wood", MID, moves="door", grain="y"),
            upright(octagon("1.14 * bu"), lev(0), corner_(0), "white", MID, count=4), box("w - 2 * bu", lev(0), "t + 0.3", on_face(0, 0, "wo / 2 - t / 2 + 0.05", "i * 90"), "white", MID, count=4, turn=[0, "i * 90", 0], hide="bottom left right"),
            box("wo - 2 * t + 0.1", 0.12, "wo - 2 * t + 0.1", [0, "pl - 0.12", 0], "steps", MID, hide="bottom left right front back"),
            box("2 * dr + 1.6 - 0.5 * i", f"(i + 1) * {lev(0)} / (nstep + 1)", 0.3, [0, 0, "wo / 2 + 0.2 + 0.3 * (nstep - i) - 0.15"], "white", MID, count="nstep", hide="bottom back"),
            box("wo", "0.925 * h", "wo", [0, 0, 0], "white", FAR, hide="bottom top", joined=True), box("2 * bu", "0.925 * h", "2 * bu", corner_(0), "white", FAR, count=4, hide="bottom top"),
            box(f"w + 2 * {ov}", "0.06 * h", f"w + 2 * {ov}", [0, "0.94 * h", 0], "white", FAR), box("w + 0.4", "0.02 * h", "w + 0.4", [0, "0.922 * h", 0], "white", FAR),
            box("0.8 * w", "0.012 * h", 0.05, on_face(0, "(floor(i / 4) == 0 ? 0.16 : floor(i / 4) == 1 ? 0.37 : floor(i / 4) == 2 ? 0.53 : 0.69) * h", "wo / 2 + 0.05", "i * 90"), "green", FAR, count=16, turn=[0, "i * 90", 0], hide=flat_),
            dark("(i % 2 == 0 ? -1 : 1) * tx", 2, "1.9 * tw", 2, 0.6), dark("(i % 2 == 0 ? -1 : 1) * tx", 2, "1.9 * tw", 3, 0.6), dark("0", 1, "2.8 * tw", 4, 0.5),
            box("0.5 * w", "0.038 * h", 0.05, on_face(0, "(i < 4 ? 0.07 : 0.24) * h", "wo / 2 + 0.03", "i * 90"), "rose", FAR, count=8, turn=[0, "i * 90", 0], hide=flat_)]
    return out


bell_tower = recipe("bell_tower", "Bell tower", M + "shafts of 5 to 12 m a side and 20 to 70 m high; the bell chamber with three to five arches a side, bells of 60 cm to 2 m; Venetian towers of brick with a white belfry and a copper spire, the Florentine one of 15 m by 85 m in marble panels", ["1.17 * w", "h", "max(1.17 * w, w + 0.24 + 0.6 * nstep)"],
    [length("w", "Lado", "Side", 7, 4, 13, "r"), H_(50, 20, 70),
     choice("style", "Tipo", "Kind", "cone", ("cone", "Veneziano, com cone", "Venetian, with a cone"), ("pyramid", "Veneziano, com pirâmide", "Venetian, with a pyramid"), ("marble", "Florentino, de mármore", "Florentine, in marble")),
     count("arches", "Arcos de cada lado", "Arches on each side", 3, 2, 5, IT), count("bells", "Sinos", "Bells", 2, 1, 4),
     STONE("brick_venice", "Fuste", "Shaft", "brick", IT), STONE("istrian_white", "Pedra branca", "White stone", "white"), STONE("istrian_plain", "Pedra lisa das molduras", "Plain stone of the mouldings", "trim"), STONE("marble_verde", "Mármore verde", "Green marble", "green", MB), STONE("marble_rose", "Mármore rosa", "Rose marble", "rose", MB), stuff("roof", "Cobertura", "Roof", "copper_green", "roofing", IT), STONE("long_grey", "Pisos e escada", "Floors and stair", "steps"), stuff("wood", "Porta e vigas", "Door and beams", "oak_smoked", "wood")],
    [when_(IT, [shaft(), foot_of_wall(), belfry()]), inner_stair(), bells("yh", "yb"), when_("style == 0", cone_crown()), when_("style == 1", pyramid_crown()), when_(IT, finial("yd + 1.3 * v", "0.33 * v", "0.06 * w")), when_(MB, marble_tower())],
    dict(v="min(w, h * 0.165)", pl="style == 2 ? 0.02 * h : clamp(0.12 * w, 0.5, 1.2)", nstep="max(2, round(pl / 0.2) - 1)", t="clamp(0.12 * w, 0.5, 1.2)", bu="0.115 * w", wo="style == 2 ? 0.92 * w : w - 0.18", wm="w / 2 - 2 * bu", tx="0.42 * wm", tw="0.275 * wm", cv="0.06 * w", e_="min(w, 0.2 * h)", ys="h - 3.45 * v", hs_="ys - pl", nst="max(1, round(hs_ / clamp(0.5 * w, 3.4, 5)))", st="hs_ / nst",
         sw="0.13 * w", nb="w < 5 ? 1 : 3", bb="(wo - 2 * sw - (nb - 1) * 0.8 * sw) / nb", wr="clamp(0.045 * w, 0.2, 0.42)", dr="clamp(0.09 * w, 0.5, 0.8)", dh="min(clamp(0.24 * w, 1.6, 2.4), style == 2 ? 0.1 * h - 2.6 * dr : st - dr - 0.2)",
         yb="style == 2 ? 0.695 * h + 0.02 : ys + 0.395 * v", ye="yb + 0.94 * v", yd="ye + 0.5 * v", cp="0.17 * w", tb="style == 2 ? t : clamp(0.1 * w, 0.35, 1)", ab="(0.9 * w - 2 * cp) / arches", rc="clamp(0.09 * ab, 0.06, 0.24)", ar="min(ab / 2 - 0.9 * rc, 0.34 * v)", osp="0.57 * v - ar",
         lb="0.9 * w - 2 * tb", bsp="(lb - 0.2) / max(bells, 1.6)", br="min(0.41 * bsp, 0.135 * v, 1.1)", yh="style == 2 ? yb + 0.03 * h + 2.6 * br : yb + min(0.62 * v, 0.1 * v + 2.7 * br)",
         ln="wo - 2 * t", fw="clamp(0.24 * ln, 0.65, 1.2)", run="ln - 2 * fw", nq="clamp(round((yb - pl) / ((round(run / 0.27) + 1) * 0.18)), 4, 36)", nf="max(3, round((yb - pl) / nq / 0.185) - 1)", rise="(yb - pl) / (nq * (nf + 1))"),
    moving=[dict(id="bell", name=two("Sinos", "Bells"), say=dict(pt=["Tocar", "Parar"], en=["Ring", "Stop"]), kind="hinge", axis=[1, 0, 0], at=["(i - (bells - 1) / 2) * bsp", "yh", 0], open="38", seconds="2 + 0.35 * i", each="bells", loop=True, sway=True),
        dict(id="door", name=two("Porta", "Door"), kind="hinge", axis=[0, 1, 0], at=["-dr", 0, "wo / 2 - 0.25"], open=100, seconds=1.4)],
    anchors=[anchor("door", "stand", [0, 0, "w / 2 + 0.4"], 180), anchor("bells", "stand", [0, "yb", "lb / 2 - 0.4"], 0)],
    facts=[fact("steps", "Degraus até os sinos", "Steps up to the bells", "nq * (nf + 1)"), fact("bells_at", "Altura dos sinos", "Height of the bells", "yb", "m")],
    over="0.21 * v + 0.35", loose=True)

save(pyramid_stepped, bell_tower)
