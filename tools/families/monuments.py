"""build.monuments: the ancient monuments. Drawn from the photographs in sheets/work/refs/<id>/. Usage: python3 tools/make.py monuments.py --only id --ways"""
from monument_kit import *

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
        box("0.8 * sw", "hs_", 0.3, on_face("(i % 2 == 0 ? -1 : 1) * (bb / 2 + 0.4 * sw)", "pl", "w / 2 - 0.155", "floor(i / 2) * 90"), "brick", MID, count="nb > 1 ? 8 : 0", turn=[0, "floor(i / 2) * 90", 0], joined=True, grain="x", hide="bottom top back"),
        # the arches that close the bays under the white work
        arch_piece("bb + 0.02", "0.42 * bb", "0.62 * bb", 0.28, on_face("(i % nb - (nb - 1) / 2) * (bb + 0.8 * sw)", "ys - 0.62 * bb", "w / 2 - 0.15", "floor(i / nb) * 90"), "brick", NEAR, count="4 * nb", turn=[0, "floor(i / nb) * 90", 0], joined=True, grain="x"),
        moulding([[0.13, 0], [0.13, 0.08], [0.03, 0.16], [-0.05, 0.16], [-0.05, 0]], "w / 2", "w / 2", "trim", MID, "pl - 0.16"),
        # the door: a leaf of boards with its straps
        arch_ring("dr", "dh", 0.2, 0.34, [0, "pl", "wo / 2 + 0.05"], "trim", MID, foot=False, n=10),
        prism(0.07, arch_line("0", "0.02", "dr - 0.012", "dh - 0.02", 10), [0, "pl", "wo / 2 - 0.25"], "wood", MID, moves="door", grain="y"),
        box("1.5 * dr", 0.07, 0.012, ["-0.2 * dr", "pl + (i == 0 ? 0.28 : 0.86) * dh", "wo / 2 - 0.209"], "iron_black", NEAR, count=2, moves="door", round=0.003),
        cyl(0.045, 0.03, ["0.62 * dr", "pl + 1.0", "wo / 2 - 0.2"], "iron_black", NEAR, moves="door", turn=[90, 0, 0]),
        box(0.009, "dh + 0.86 * sqrt(max(0.01, dr * dr - pow(abs(i - 2) * 0.33 * dr, 2))) - 0.04", 0.004, ["(i - 2) * 0.33 * dr", "pl + 0.03", "wo / 2 - 0.2135"], "ebonised", NEAR, count=5, moves="door", hide="back top bottom"),
        # from far away: plain blocks
        box("w", "hs_ + pl", "w", [0, 0, 0], "brick", FAR, joined=True, grain="x", hide="bottom top"), box("w + 0.24", "pl", "w + 0.24", [0, 0, 0], "white", FAR, hide="bottom"),
        box("2.7 * wr", "3.8 * wr", 0.05, win("-0.4 * wr", "0.22"), "white", FAR, hide="back top bottom left right", **k), box("1.7 * wr", "2.6 * wr", 0.05, win("0.1 * wr", "0.26"), "ebonised", FAR, hide="back top bottom left right", **k),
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
            box(0.04, 0.05, "sqrt(run * run + pow((nf - 1) * rise, 2)) + 0.04", on_face(0, "pl + (q * (nf + 1) + 1 + (nf - 1) / 2) * rise + 0.95", "ln / 2 - fw + 0.05", "(q + 1) * 90"), "iron_black", NEAR, let=dict(q="i"), count="nq", turn=["-atan2((nf - 1) * rise, run)", "(q + 1) * 90 + 90", 0]),
            box(0.04, 0.95, 0.04, on_face("run / 2 - 0.02", "pl + (q * (nf + 1) + nf) * rise", "ln / 2 - fw + 0.05", "(q + 1) * 90"), "iron_black", NEAR, let=dict(q="i"), count="nq", turn=[0, "(q + 1) * 90", 0], hide="top bottom")]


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
        box("w + 0.02", "0.2 * v", "w + 0.02", [0, "ys", 0], "white", MID, joined=True, grain="x", hide="bottom top"),
        moulding([[0.0, 0], [0.09, "0.004 * v"], [0.12, "0.018 * v"], [0.09, "0.032 * v"], [0.03, "0.038 * v"], [0.0, "0.046 * v"], [-0.2, "0.046 * v"], [-0.2, 0]], "w / 2", "w / 2", "trim", MID, "ys"),
        moulding([[0.0, 0], [0.05, "0.006 * v"], [0.07, "0.02 * v"], [0.07, "0.034 * v"], [-0.2, "0.034 * v"], [-0.2, 0]], "w / 2", "w / 2", "trim", MID, "ys + 0.166 * v"),
        arch_piece("w / 6", "min(w / 17, 0.095 * v)", "0.115 * v", 0.12, on_face("(i % 6 - 2.5) * w / 6", "ys + 0.056 * v", "w / 2 + 0.05", "floor(i / 6) * 90"), "trim", NEAR, count="style == 1 ? 24 : 0", turn=[0, "floor(i / 6) * 90", 0]),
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
tall = lambda k: f"({LEVELS[k + 1] - LEVELS[k]:.3f} * h)"
octagon = lambda r: [[f"({r}) * {math.cos(math.radians(22.5 + 45 * k)) / math.cos(math.radians(22.5)):.4f}", f"({r}) * {math.sin(math.radians(22.5 + 45 * k)) / math.cos(math.radians(22.5)):.4f}"] for k in range(8)]
WALL_FROM_MID = dict(joined=True, grain="x", hide="top bottom left right")
OUTER = lambda y: ["(i % 2 == 0 ? -1 : 1) * (w / 2 - bu)", y, "(i % 4 < 2 ? 1 : -1) * (w / 2 - bu)"]


def ogive(cx, y0, hw, hs, n=4, sharp=2.0):
    """An opening with a pointed head, anticlockwise; `sharp`: the radius of its two arcs in half widths."""
    end = math.degrees(math.acos((sharp - 1) / sharp))
    side = [(1 - sharp + sharp * math.cos(math.radians(end * k / n)), sharp * math.sin(math.radians(end * k / n))) for k in range(n + 1)]
    at = lambda x, y: [f"{cx} + {x:.4f} * ({hw})", f"{y0} + ({hs}) + {y:.4f} * ({hw})"]
    return [[f"{cx} - ({hw})", y0], [f"{cx} + ({hw})", y0], *[at(x, y) for x, y in side], *[at(-x, y) for x, y in side[-2::-1]]]


def foil(cx, cy, r, n=4, each=4):
    """A hole with `n` round lobes."""
    pts = []
    for k in range(n):
        a = 2 * math.pi * k / n + math.pi / 2
        for j in range(each):
            b = a + math.radians(88) * (j / (each - 1) - 0.5) * 2
            pts.append((0.55 * math.cos(a) + 0.5 * math.cos(b), 0.55 * math.sin(a) + 0.5 * math.sin(b)))
    return [[f"{cx} + {x:.4f} * ({r})", f"{cy} + {y:.4f} * ({r})"] for x, y in pts]


def eye(cx, cy, r, n=8):
    """A plain round hole."""
    return [[f"{cx} + {math.cos(math.radians(360 * (k + 0.5) / n)):.4f} * ({r})", f"{cy} + {math.sin(math.radians(360 * (k + 0.5) / n)):.4f} * ({r})"] for k in range(n)]


def picture(name, w, h, at, count, let, turn="yaw", levels=ALL, colours="gr", **k):
    """Inlaid marble as large as its panel: one picture for each colour, on nothing; the green and the rose take the colour of their own marble, and between them the wall is seen."""
    stone = dict(g="green", r="rose", d="recess_shade")
    return [part("card", stone[c], levels if levels != ALL or high_enough(name) or name in ("inlay_sides", "inlay_pair") and c == "r" else MID, at, size=[w, h], picture=f"{name}_{c}", count=count, let=let, turn=turn if isinstance(turn, list) else [0, turn, 0], **k) for c in colours]


high_enough = lambda name: name[:11] in ("inlay_gable", "inlay_niche", "inlay_lozen", "inlay_six")  # from far away the finer green lines are not seen


def band(name, y, door=False):
    """A strip of inlay between two green lines on the four faces."""
    wide = "(2 * wm + 0.8 * bu)"
    out = [picture(name, f"{wide} / nbd", "bh", on_face(f"(j - (nbd - 1) / 2) * {wide} / nbd", y, "wo / 2 + 0.02", "yaw"), "4 * nbd", dict(yaw="floor(i / nbd) * 90", j="i % nbd"), when="yaw > 0" if door else None)]
    if door:  # on the front it stops before the door
        out.append(picture(name + "_short", f"{wide} / 2 - 1.4 * dr", "bh", [f"(i == 0 ? -1 : 1) * ({wide} / 4 + 0.7 * dr)", y, "wo / 2 + 0.02"], 2, None, turn="0"))
    return out


def stripe(material, high, y):
    """A plain course of coloured marble right round the tower, but not across the door."""
    return [box("2 * wm + 0.8 * bu", high, 0.03, on_face(0, y, "wo / 2 + 0.003", "(i + 1) * 90"), material, ALL, count=3, turn=[0, "(i + 1) * 90", 0], hide="left right top bottom back"),
            box("wm + 0.4 * bu - 1.35 * dr", high, 0.03, ["(i == 0 ? -1 : 1) * (wm + 0.4 * bu + 1.35 * dr) / 2", y, "wo / 2 + 0.003"], material, ALL, count=2, hide="left right top bottom back"),
            upright(octagon("bu + 0.012"), high, OUTER(y), material, MID, count=4)]


def gable(half, high, thick, at, material, crockets=4, **k):
    """A steep gable of one moulding, with buds of leaves climbing its two slopes and one on its tip."""
    out = []
    for j in range(crockets):  # up the right hand slope
        s0, s1 = (j + 0.45) / (crockets + 0.4), (j + 0.95) / (crockets + 0.4)
        p = lambda s, o: [f"{1 - s:.4f} * ({half}) + {o * 0.93:.3f} * {thick}", f"{s:.4f} * ({high}) + {o * 0.36:.3f} * {thick}"]
        out += [p(s0, 0.0), p(s0 + 0.035, 0.95), p(s1 - 0.045, 0.95), p(s1, 0.0)]
    tip = [[f"0.45 * {thick}", f"{high}"], [f"0.8 * {thick}", f"{high} + 0.9 * {thick}"], ["0", f"{high} + 2.1 * {thick}"]]
    right = [[half, 0], *out, *tip]
    mirror = [[f"-({x})" if x != "0" else "0", y] for x, y in right[:-1]][::-1]
    inner = [[f"-({half}) + 1.25 * {thick}", 0], ["0", f"{high} - 2.4 * {thick}"], [f"({half}) - 1.25 * {thick}", 0]]
    return prism(0.14, [*right, *mirror, *inner], at, material, NEAR, **k)


def carved_arch(r0, r1, hs, deep, at, material, teeth=13, **k):
    """An archivolt of small teeth that goes down on both sides as a plain strip."""
    outer = []
    for j in range(2 * teeth + 1):
        a, r = 180 * j / (2 * teeth), r1 if j % 2 else f"(0.35 * ({r0}) + 0.65 * ({r1}))"
        outer.append([f"({r}) * {math.cos(math.radians(a)):.4f}", f"{hs} + ({r}) * {math.sin(math.radians(a)):.4f}"])
    return prism(deep, [[f"-({r0})", 0], *arc("0", hs, r0, 180, 0, 8), [r0, 0], [f"(0.35 * ({r0}) + 0.65 * ({r1}))", 0], *outer, [f"-(0.35 * ({r0}) + 0.65 * ({r1}))", 0]], at, material, NEAR, **k)


def marble_windows(k, hw, n):
    """The windows of a storey, `n` on a face: a round arch with a carved band, in it pointed lights under pierced circles, twisted columns, a pierced breast; over it a gable with buds."""
    S, zone = tall(k), "(1.88 * wm)" if n == 1 else "(wm - 0.062 * w)"
    u = "0" if n == 1 else f"s * {zone} / 2"
    g = dict(yaw=f"floor(i / {n}) * 90", s="0" if n == 1 else "i % 2 == 0 ? -1 : 1")
    at = lambda y, out: on_face(u, f"{lev(k)} + {y}", f"wo / 2 + {out}", "yaw")
    many = dict(let=g, count=4 * n, turn=[0, "yaw", 0])
    foot, up = (f"(0.135 * {S})", f"(0.575 * {S})") if n == 2 else (f"(0.10 * {S})", f"(0.545 * {S})")  # where the opening begins and where its arch springs
    hs, head, rail = f"({up} - {foot})", f"({S} - bh - 0.62 * si - {up})" if n == 2 else f"({S} - 0.02 * h - {up})", f"(0.10 * {S})"
    xs, each = ((-0.5, 0.5), 0.40) if n == 2 else ((-0.66, 0, 0.66), 0.27)
    eyes = ((0, 0.50, 0.33),) if n == 2 else ((-0.34, 0.36, 0.21), (0.34, 0.36, 0.21), (0, 0.69, 0.22))
    lift = 0.55 if n == 2 else 0.30  # the lights end so far under the springing, in half widths
    light = lambda x: ogive(f"{x} * {hw}", rail, f"{each} * {hw}", f"{hs} - {rail} - {lift} * {hw}", 3)
    round_ = lambda cx, y0, r: arch_line(cx, y0, r, hs, 8)
    plain = [["-wo / 2", 0], ["wo / 2", 0], ["wo / 2", S], ["-wo / 2", S]]
    slope = (0.485, 0.80, 3) if n == 2 else (0.485, 0.66, 5)
    out = [prism("t", plain, on_face(0, lev(k), "wo / 2 - t / 2", "i * 90"), "slab", NEAR, count=4, turn=[0, "i * 90", 0], joined=True, grain="x", holes=[round_(f"{x} * {zone} / 2" if n == 2 else "0", foot, hw) for x in ((-1, 1) if n == 2 else (0,))]),
           box("wo", S, "t", on_face(0, lev(k), "wo / 2 - t / 2", "i * 90"), "slab", [1, 1], count=4, turn=[0, "i * 90", 0], **WALL_FROM_MID),
           picture("inlay_gable" if n == 2 else "inlay_gable_top", zone, head, at(up, 0.02), 4 * n, g),
           picture("window_twin" if n == 2 else "window_triple", f"2 * {hw}", f"{hs} + {hw}", at(foot, 0.03), 4 * n, g, levels=FROM_MID, colours="d"),
           prism(0.18, round_("0", "0", f"{hw} + 0.01"), at(foot, -0.24), "trim", NEAR, holes=[light(x) for x in xs] + [foil(f"{x} * {hw}", f"{hs} + {y} * {hw}", f"{q} * {hw}") for x, y, q in eyes], **many),
           carved_arch(hw, f"1.17 * {hw} + 0.03", hs, 0.14, at(foot, 0.03), "trim", 9 if n == 2 else 13, **many),
           arch_ring(f"1.16 * {hw} + 0.03", hs, f"0.055 * {hw} + 0.01", 0.05, at(foot, 0.015), "green", NEAR, foot=False, n=6, **many),
           # the breast of pierced stone at the foot
           prism(0.12, [[f"-1.02 * {hw}", 0], [f"1.02 * {hw}", 0], [f"1.02 * {hw}", rail], [f"-1.02 * {hw}", rail]], at(foot, 0.10), "trim", NEAR, holes=[eye(f"{q} * {hw}", f"0.5 * {rail}", f"min(0.38 * {rail}, 0.27 * {hw})") for q in (-0.66, 0, 0.66)], **many),
           box(f"2.3 * {hw} + 0.1", 0.07, 0.30, at(f"{foot} + {rail}", 0.08), "trim", MID, **many), box(f"2.4 * {hw} + 0.1", 0.09, 0.26, at(f"{foot} - 0.09", 0.08), "trim", MID, **many),
           gable(f"{slope[0]} * {zone}", f"{slope[1]} * {head}", f"(0.022 * {zone} + 0.025)", at(up, 0.09), "trim", slope[2], **many)]
    c = len(xs) - 1
    ring_, high = [f"0.085 * {hw}"] * 2 if n == 2 else [f"0.05 * {hw}"] * 2, f"({hs} - {rail} - {lift} * {hw})"
    out += [skin([[0, f"{q} * {high}", 0] for q in (0, 0.5, 1)], [[*ring_, 0, 0.55]] * 3, on_face(f"{u} + (q - {(c - 1) / 2}) * 0.66 * {hw}" if n == 1 else u, f"{lev(k)} + {foot} + {rail}", "wo / 2 - 0.13", "yaw"), "trim", NEAR, folds=2, twist=720, steps=3, around=8, hide="top bottom",
                 let=dict(e=f"floor(i / {c})", q=f"i % {c}", yaw=f"floor(e / {n}) * 90", s="0" if n == 1 else "e % 2 == 0 ? -1 : 1"), count=4 * n * c)]
    if n == 2:  # behind the lights of the stair it is dark
        out.append(box("2 * wm", f"0.8 * {S}", 0.02, on_face(0, lev(k), "wo / 2 - t - 0.05", "i * 90"), "ebonised", NEAR, count=4, turn=[0, "i * 90", 0], hide="back left right top bottom"))
    return out


def marble_tower():
    """The Florentine kind: five storeys of white, green and rose marble between eight-sided buttresses, twin windows, a triple one for the bells, a cornice on corbels."""
    plain = lambda k, **q: box("i % 2 == 0 ? wo : wo - 2 * t", tall(k), "t", on_face(0, lev(k), "wo / 2 - t / 2", "i * 90"), "slab", MID, count=4, turn=[0, "i * 90", 0], **WALL_FROM_MID, **q)
    out = [plain(0, when="i > 0"), plain(1), prism("t", [["-wo / 2", 0], ["-dr", 0], *arc("0", "dh", "dr", 180, 0, 10), ["dr", 0], ["wo / 2", 0], ["wo / 2", tall(0)], ["-wo / 2", tall(0)]], [0, lev(0), "wo / 2 - t / 2"], "slab", MID, joined=True, grain="x"),
           marble_windows(2, "tw", 2), marble_windows(3, "tw", 2), marble_windows(4, "tt", 1),
           upright(octagon("bu"), f"{lev(5)} - {lev(0)}", OUTER(lev(0)), "slab", MID, count=4, grain="x"), box("1.9 * bu", "0.925 * h", "1.9 * bu", OUTER(0), "slab", FAR, count=4, hide="bottom top", joined=True)]
    row = lambda name, n, high, y, wide, **k: picture(name, wide, high, on_face(f"(j - ({n} - 1) / 2) * 2 * wm / {n}", y, "wo / 2 + 0.02", "yaw"), f"4 * {n}", dict(yaw=f"floor(i / {n}) * 90", j=f"i % {n}"), **k)
    # the lowest storey: stripes right round, a row of six-sided fields, a band of stars, a row of lozenges, a band of small lozenges
    half_ = "((wm - 1.45 * dr) / ns0)"  # on the front the fields stand to both sides of the door
    beside = lambda name, y: picture(name, f"0.94 * {half_}", "r0", [f"(i % 2 == 0 ? -1 : 1) * (1.45 * dr + (floor(i / 2) + 0.5) * {half_})", y, "wo / 2 + 0.02"], "2 * ns0", None, turn="0")
    y0 = f"({lev(0)} + 0.3 * si)"
    out += [stripe(m, f"{b - a:.2f} * sh", f"{y0} + {a} * sh") for a, b, m in ((0, 0.16, "green"), (0.30, 0.42, "rose"), (0.46, 0.51, "green"), (0.64, 0.80, "green"), (0.90, 0.95, "rose"))]
    out += [row("inlay_six", "n0", "r0", f"{y0} + sh + 0.12", "0.94 * 2 * wm / n0", when="yaw > 0"), beside("inlay_six", f"{y0} + sh + 0.12"), band("band_stars", f"{y0} + sh + r0 + 0.24", door=True),
            row("inlay_lozenge", "n0", "r0", f"{y0} + sh + r0 + bh + 0.36", "0.94 * 2 * wm / n0", when="yaw > 0"), beside("inlay_lozenge", f"{y0} + sh + r0 + bh + 0.36"), band("band_lozenge", f"{lev(1)} - 0.55 * si - bh")]
    # the second: small arches, niches, stars, niches
    y1 = f"({lev(1)} + 0.65 * si)"
    out += [band("band_arcade", y1), row("inlay_niche", "n1", "r1", f"{y1} + bh + 0.12", "0.94 * 2 * wm / n1"), band("band_stars", f"{y1} + bh + r1 + 0.24"), row("inlay_niche_green", "n1", "r1", f"{y1} + 2 * bh + r1 + 0.36", "0.94 * 2 * wm / n1"), band("band_lozenge", f"{lev(2)} - 0.55 * si - bh")]
    # the storeys of the windows: a band at the foot and one under the next string
    out += [band("band_stars" if k == 3 else "band_lozenge" if k == 4 else "band_arcade", f"{lev(k)} - 0.55 * si - bh") for k in (3, 4)] + [band("band_lozenge", f"{lev(k)} + 0.65 * si") for k in (2, 3)]
    # narrow fields beside the windows (one picture for both sides of a face), and on the three outer sides of each buttress (one for two of them)
    for k in (2, 3, 4):
        S = f"({tall(k)} - 1.4 * si - {2 if k < 4 else 0} * bh)"
        out.append(picture("inlay_sides", "2 * wm", S if k < 4 else f"0.52 * {S}", on_face(0, f"{lev(k)} + 0.75 * si{' + bh' if k < 4 else ''}", "wo / 2 + 0.016", "yaw"), 4, dict(yaw="i * 90")))
    for k in range(5):
        low = f"({lev(0)} + 0.3 * si + sh)" if k == 0 else f"({lev(k)} + 0.65 * si)"
        S = f"({tall(0)} - sh - si)" if k == 0 else f"({tall(k)} - 1.2 * si - {0 if k < 4 else 0.012} * h)"
        g = dict(c="floor(i / 3)", yaw="(c == 0 ? -90 : c == 1 ? 0 : c == 2 ? 180 : 90) + 45 * (i % 3)", px="(c % 2 == 0 ? -1 : 1) * (w / 2 - bu)", pz="(c < 2 ? 1 : -1) * (w / 2 - bu)")
        out.append(picture("inlay_pair", "0.72 * bu", f"0.96 * {S}", ["px + (bu + 0.02) * sin(yaw)", f"{low} + 0.02 * {S}", "pz + (bu + 0.02) * cos(yaw)"], 12, g))
    # strings between the storeys, white and green, round the buttresses too
    for k in range(6):
        y = lev(k)
        line = [[f"{a} * bu", f"{b} * si"] for a, b in ((0, -0.5), (0.10, -0.5), (0.19, 0.0), (0.19, 0.25), (0.12, 0.6), (0, 0.6))]
        out += [upright(octagon("1.13 * bu"), "1.1 * si", OUTER(f"{y} - 0.5 * si"), "trim", NEAR, count=4) if k == 5 else part("tube", "trim", NEAR, OUTER(y), points=line, path=[[a, 0, f"-({b})"] for a, b in [*octagon("bu"), octagon("bu")[0]]], count=4),
                prism("w - 2.6 * bu", [[f"{c} - 0.1" if q in (0, 5) else c, e] for q, (c, e) in enumerate(line)], on_face(0, y, "wo / 2", "i * 90"), "trim", NEAR, count=4, turn=[0, "i * 90 - 90", 0]),
                upright(octagon("1.21 * bu"), "0.22 * si", OUTER(y), "green", MID if k < 5 else NEAR, count=4), box("w - 2.6 * bu", "0.22 * si", "0.21 * bu", on_face(0, y, "wo / 2 + 0.105 * bu", "i * 90"), "green", MID if k < 5 else NEAR, count=4, turn=[0, "i * 90", 0], hide="back"),
                upright(octagon("1.13 * bu"), "1.1 * si", OUTER(f"{y} - 0.5 * si"), "trim", [1, 1], count=4 if k < 5 else 0), box("w - 2.6 * bu", "1.1 * si", "0.14 * bu", on_face(0, f"{y} - 0.5 * si", "wo / 2 + 0.07 * bu", "i * 90"), "trim", [1, 1], count=4 if k < 5 else 0, turn=[0, "i * 90", 0], hide="back")]
    out.append(box("w + 0.2 * bu", "si", "w + 0.2 * bu", [0, f"(i == 0 ? {LEVELS[1]} : i == 1 ? {LEVELS[2]} : i == 2 ? {LEVELS[3]} : {LEVELS[4]}) * h - 0.5 * si", 0], "trim", FAR, count=4))
    # cornice: corbels, pointed arches with three lobes from one to the next, a line of green, an openwork parapet
    n, y, C, ov = 10, lev(5), "(0.045 * h)", "cv"
    cw = f"((w + 2 * {ov}) / {n})"
    three = [(-0.40, 0.0), (-0.43, 0.18), (-0.36, 0.32), (-0.23, 0.33), (-0.17, 0.52), (0.0, 0.68)]
    outline = lambda inner, foot, k, end: [[inner, f"-0.40 * {C}"], [foot, f"-0.40 * {C}"], [f"{0.28 * k:.3f} * {ov}", f"-0.26 * {C}"], [f"{0.55 * k:.3f} * {ov}", f"-0.12 * {C}"], [f"{0.64 * k:.3f} * {ov}", f"0.08 * {C}"], [end, f"0.30 * {C}"], [end, f"0.42 * {C}"], [inner, f"0.42 * {C}"]]
    lean = f"atan2({ov}, 1.36 * {C})"
    row_ = [[f"({j - (n - 1) / 2} + {x}) * {cw}", f"{z} * {cw}"] for j in range(n) for x, z in three + [(-c, d) for c, d in three[-2::-1]]]
    out += [prism(0.34, [[f"-{n / 2} * {cw}", 0], *row_, [f"{n / 2} * {cw}", 0], [f"{n / 2} * {cw}", f"0.62 * {C}"], [f"-{n / 2} * {cw}", f"0.62 * {C}"]], on_face(0, f"{y} + 0.40 * {C}", f"w / 2 + {ov} - 0.17", "i * 90"), "trim", NEAR, count=4, turn=[0, "i * 90", 0]),
            prism(f"0.24 * {cw}", outline("-0.06 * w - 0.1", "0.02", 1, f"{ov} - 0.02"), on_face(f"(j - {n / 2}) * {cw}", y, "w / 2", "yaw"), "trim", NEAR, let=dict(yaw=f"floor(i / {n - 1}) * 90", j=f"i % {n - 1} + 1"), count=4 * (n - 1), turn=[0, "yaw - 90", 0]),
            prism(f"0.24 * {cw}", outline("-0.5 * bu", "0.25 * bu", 1.38, f"1.38 * {ov}"), ["(i % 2 == 0 ? -1 : 1) * (w / 2 - 0.12 * bu)", y, "(i % 4 < 2 ? 1 : -1) * (w / 2 - 0.12 * bu)"], "trim", NEAR, count=4, turn=[0, "(i == 0 ? -45 : i == 1 ? 45 : i == 2 ? 225 : 135) - 90", 0]),
            box(f"w + 2 * {ov} - 0.6", f"0.60 * {C}", f"w + 2 * {ov} - 0.6", [0, f"{y} + 0.42 * {C}", 0], "slab", NEAR, hide="top"), box("wo", f"1.0 * {C}", "wo", [0, y, 0], "slab", NEAR, joined=True, grain="x", hide="top"), upright(octagon("bu"), f"0.5 * {C}", OUTER(y), "slab", NEAR, count=4),
            # from farther away one body that slopes from the wall to the parapet, and the dark between its corbels as a picture on it
            box(f"w + 2 * {ov}", f"1.36 * {C}", f"w + 2 * {ov}", [0, f"{y} - 0.36 * {C}", 0], "trim", FROM_MID, taper=f"w / (w + 2 * {ov})", hide="top"),
            picture("cornice", f"w + 0.9 * {ov}", f"1.20 * sqrt(1.36 * 1.36 * {C} * {C} + {ov} * {ov}) / 1.36", on_face(0, f"{y} - 0.33 * {C}", f"w / 2 + 0.03 * {ov} / 1.36 + 0.03", "yaw"), 4, dict(yaw="i * 90"), turn=[lean, "yaw", 0], levels=FROM_MID, colours="d"),
            picture("parapet", f"w + 2 * {ov}", "op", on_face(0, f"{y} + 1.18 * {C}", f"w / 2 + {ov} + 0.02", "yaw"), 4, dict(yaw="i * 90"), levels=FROM_MID, colours="d"),
            box(f"w + 2 * {ov} + 0.06", f"0.10 * {C}", f"w + 2 * {ov} + 0.06", [0, f"{y} + 1.0 * {C}", 0], "green", ALL), box(f"w + 2 * {ov} + 0.2", f"0.08 * {C}", f"w + 2 * {ov} + 0.2", [0, f"{y} + 1.1 * {C}", 0], "trim", ALL),
            prism(0.24, [[f"-{n / 2} * {cw}", 0], [f"{n / 2} * {cw}", 0], [f"{n / 2} * {cw}", "op"], [f"-{n / 2} * {cw}", "op"]], on_face(0, f"{y} + 1.18 * {C}", f"w / 2 + {ov} - 0.12", "i * 90"), "trim", NEAR, count=4, turn=[0, "i * 90", 0], holes=[foil(f"{j - (n - 1) / 2} * {cw}", "0.5 * op", f"min(0.44 * op, 0.44 * {cw})") for j in range(n)]),
            box(f"w + 2 * {ov} + 0.12", 0.14, 0.40, on_face(0, "h - 0.14", f"w / 2 + {ov} - 0.14", "i * 90"), "trim", ALL, count=4, turn=[0, "i * 90", 0], hide="left right"),
            box(f"w + 2 * {ov}", "op", 0.24, on_face(0, f"{y} + 1.18 * {C}", f"w / 2 + {ov} - 0.12", "i * 90"), "trim", FROM_MID, count=4, turn=[0, "i * 90", 0], hide="bottom")]
    # the door with its gable, the foot, and the plain body of the far view
    top = f"{lev(0)} + dh + 1.12 * dr"
    out += [arch_ring("dr", "dh", "0.3 * dr", 0.4, [0, lev(0), "wo / 2 + 0.12"], "trim", MID, foot=False, n=10), prism(0.36, [["-1.6 * dr", 0], ["1.6 * dr", 0], ["0", "2.6 * dr"]], [0, top, "wo / 2 + 0.12"], "trim", MID),
            gable("1.75 * dr", "2.75 * dr", "(0.16 * dr)", [0, top, "wo / 2 + 0.26"], "trim", 3), prism(0.05, [["-1.05 * dr", 0], ["1.05 * dr", 0], ["0", "1.75 * dr"]], [0, f"{top} + 0.2 * dr", "wo / 2 + 0.29"], "rose", MID),
            prism(0.07, arch_line("0", "0.02", "dr - 0.012", "dh - 0.02", 10), [0, lev(0), "wo / 2 - 0.25"], "wood", MID, moves="door", grain="y"),
            box(0.01, "dh + 0.86 * sqrt(max(0.01, dr * dr - pow(abs(i - 2) * 0.33 * dr, 2))) - 0.04", 0.004, ["(i - 2) * 0.33 * dr", "pl + 0.03", "wo / 2 - 0.2135"], "ebonised", NEAR, count=5, moves="door", hide="back top bottom"), box("1.5 * dr", 0.07, 0.012, ["-0.2 * dr", "pl + (i == 0 ? 0.28 : 0.86) * dh", "wo / 2 - 0.208"], "iron_black", NEAR, count=2, moves="door"),
            upright(octagon("1.14 * bu"), lev(0), OUTER(0), "trim", MID, count=4), box("w - 2 * bu", lev(0), "t + 0.3", on_face(0, 0, "wo / 2 - t / 2 + 0.05", "i * 90"), "trim", MID, count=4, turn=[0, "i * 90", 0], hide="bottom left right"),
            box("wo - 2 * t + 0.1", 0.12, "wo - 2 * t + 0.1", [0, "pl - 0.12", 0], "steps", MID, hide="bottom left right front back"),
            box("2 * dr + 1.6 - 0.5 * i", f"(i + 1) * {lev(0)} / (nstep + 1)", 0.3, [0, 0, "wo / 2 + 0.2 + 0.3 * (nstep - i) - 0.15"], "trim", MID, count="nstep", hide="bottom back"),
            box("wo", "0.925 * h", "wo", [0, 0, 0], "slab", FAR, hide="bottom top", joined=True), box("2 * dr", "dh + 0.7 * dr", 0.05, [0, "pl", "wo / 2 + 0.05"], "wood", FAR, hide="back top bottom left right")]
    return out


bell_tower = recipe("bell_tower", "Bell tower", M + "shafts of 5 to 15 m a side and 20 to 98 m high, three to five arches a side for the bells, bells of 60 cm to 2 m. Saint Mark's, Venice: about 12 m a side and 98.6 m high; Giotto's tower, Florence: 14.45 m a side and 84.7 m high", ["1.17 * w", "h", "max(1.17 * w, w + 0.24 + 0.6 * nstep)"],
    [length("w", "Lado", "Side", 8, 4, 13, "r"), H_(50, 20, 70),
     choice("style", "Tipo", "Kind", "cone", ("cone", "Veneziano, com cone", "Venetian, with a cone"), ("pyramid", "Veneziano, com pirâmide", "Venetian, with a pyramid"), ("marble", "Florentino, de mármore", "Florentine, in marble")),
     count("arches", "Arcos de cada lado", "Arches on each side", 3, 2, 5, IT), count("bells", "Sinos", "Bells", 2, 1, 4),
     STONE("brick_venice", "Fuste", "Shaft", "brick", IT), STONE("istrian_white", "Pedra branca", "White stone", "white", IT), STONE("marble_slabs", "Mármore branco", "White marble", "slab", MB), STONE("istrian_plain", "Pedra lisa das molduras", "Plain stone of the mouldings", "trim"), STONE("marble_verde", "Mármore verde", "Green marble", "green", MB), STONE("marble_rose", "Mármore rosa", "Rose marble", "rose", MB), stuff("roof", "Cobertura", "Roof", "copper_green", "roofing", IT), STONE("long_grey", "Pisos e escada", "Floors and stair", "steps"), stuff("wood", "Porta e vigas", "Door and beams", "oak_smoked", "wood")],
    [when_(IT, [shaft(), foot_of_wall(), belfry()]), inner_stair(), bells("yh", "yb"), when_("style == 0", cone_crown()), when_("style == 1", pyramid_crown()), when_(IT, finial("yd + 1.3 * v", "0.33 * v", "0.06 * w")), when_(MB, marble_tower())],
    dict(v="min(w, h * 0.165)", pl="style == 2 ? 0.02 * h : clamp(0.12 * w, 0.5, 1.2)", nstep="max(2, round(pl / 0.2) - 1)", t="clamp(0.12 * w, 0.5, 1.2)", bu="0.115 * w", wo="style == 2 ? 0.92 * w : w - 0.34", wm="w / 2 - 2 * bu", tw="min(0.36 * (wm - 0.062 * w), 0.0136 * h)", tt="min(0.16 * w, 0.028 * h)", nbd="clamp(round((2 * wm + 0.8 * bu) / (4 * (h > 34 ? 0.62 : 0.31))), 1, 3)", cv="0.06 * w", si="0.011 * h", bh="h > 34 ? 0.62 : 0.31", sh="h > 34 ? 1.6 : 0.8", r0="(0.145 * h - 0.85 * si - sh - 2 * bh - 0.48) / 2", n0="clamp(round(2 * wm / (0.72 * r0)), 2, 6)", r1="(0.21 * h - 1.2 * si - 3 * bh - 0.48) / 2", n1="clamp(round(2 * wm / (0.5 * r1)), 2, 6)", op="0.075 * h - 1.18 * 0.045 * h - 0.14", ys="h - 3.45 * v", hs_="ys - pl", nst="max(1, round(hs_ / clamp(0.5 * w, 3.4, 5)))", st="hs_ / nst",
         sw="clamp(0.11 * w, 0.5, 1.1)", nb="w < 5 ? 1 : 3", bb="(wo - 2 * sw - (nb - 1) * 0.8 * sw) / nb", wr="clamp(0.045 * w, 0.2, 0.42)", dr="clamp(0.09 * w, 0.5, 0.8)", ns0="clamp(round((wm - 1.45 * dr) / (0.72 * r0)), 1, 4)", dh="min(clamp(0.24 * w, 1.6, 2.4), style == 2 ? 0.1 * h - 2.6 * dr : st - dr - 0.2)",
         yb="style == 2 ? 0.695 * h + 0.02 : ys + 0.395 * v", ye="yb + 0.94 * v", yd="ye + 0.5 * v", cp="0.17 * w", tb="style == 2 ? t : clamp(0.1 * w, 0.35, 1)", ab="(0.9 * w - 2 * cp) / arches", rc="clamp(0.09 * ab, 0.06, 0.24)", ar="min(ab / 2 - 0.9 * rc, 0.34 * v)", osp="0.57 * v - ar",
         lb="0.9 * w - 2 * tb", bsp="(lb - 0.2) / max(bells, 1.6)", br="min(0.41 * bsp, 0.135 * v, 1.1)", yh="style == 2 ? yb + 0.03 * h + 2.6 * br : yb + min(0.62 * v, 0.1 * v + 2.7 * br)",
         ln="wo - 2 * t", fw="clamp(0.24 * ln, 0.65, 1.2)", run="ln - 2 * fw", nq="clamp(round((yb - pl) / ((round(run / 0.27) + 1) * 0.18)), 4, 36)", nf="max(3, round((yb - pl) / nq / 0.185) - 1)", rise="(yb - pl) / (nq * (nf + 1))"),
    moving=[dict(id="bell", name=two("Sinos", "Bells"), say=dict(pt=["Tocar", "Parar"], en=["Ring", "Stop"]), kind="hinge", axis=[1, 0, 0], at=["(i - (bells - 1) / 2) * bsp", "yh", 0], open="38", seconds="2 + 0.35 * i", each="bells", loop=True, sway=True),
        dict(id="door", name=two("Porta", "Door"), kind="hinge", axis=[0, 1, 0], at=["-dr", 0, "wo / 2 - 0.25"], open=100, seconds=1.4)],
    anchors=[anchor("door", "stand", [0, 0, "w / 2 + 0.4"], 180), anchor("bells", "stand", [0, "yb", "lb / 2 - 0.4"], 0)],
    facts=[fact("steps", "Degraus até os sinos", "Steps up to the bells", "nq * (nf + 1)"), fact("bells_at", "Altura dos sinos", "Height of the bells", "yb", "m")],
    over="0.21 * v + 0.35", loose=True)

save(pyramid_stepped, bell_tower)
