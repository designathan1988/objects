"""interior.health, first half: beds, couches and tables that a patient lies on, and what stands round them. health2.py writes the rest with these
helpers. Usage: python tools/families/health.py
Beds are drawn with their head at -z. What lies along x in the list (couch, stretcher, operating table) is drawn the same way and laid `aside`, its head at -x."""
from electronics import D, H, LIT, M, W, rod_x, still, tilt, ui, yaw
from kitchen import rect, slab
from office import letters, neg, riding
from parts import *

BODY = lambda d="lacquer_white", pt="Pintura", en="Paint", id="body", kinds="paint metal", when=None: stuff(id, pt, en, d, kinds, when)
PAD = lambda d="leather_black", pt="Estofado", en="Upholstery", id="cloth", when=None: stuff(id, pt, en, d, "leather fabric", when)
BACK = lambda d=0, hi=70, when=None: angle("back", "Encosto levantado", "Back raised", d, 0, hi, when=when)


# ------------------------------------------------------------------ what the pieces share
def aside(parts):
    """Parts drawn along z, laid along x: what looked at +z looks at +x, what was on the right goes to the back."""
    side, grain, out = dict(front="right", right="back", back="left", left="front", top="top", bottom="bottom"), dict(x="z", z="x", y="y"), []
    for p in flat_list(parts):
        x, y, z = p["at"]
        q, t = {**p, "at": [z, y, neg(x) or 0]}, p.get("turn", [0, 0, 0])
        if "grain" in p:
            q["grain"] = grain[p["grain"]]
        if p["shape"] == "cyl" and all(still(a) or a == 90 for a in t):
            q["turn"] = [90, 0, 0] if t[2] == 90 else [0, 0, 90] if t[0] == 90 else [0, 0, 0]
        elif p["shape"] in ("box", "puff") and all(still(a) for a in t):
            q["size"] = [p["size"][2], p["size"][1], p["size"][0]]
            if "hide" in p:
                q["hide"] = [side[h] for h in p["hide"]]
            if "faces" in p:
                q["faces"] = {side[h]: m for h, m in p["faces"].items()}
        elif p["shape"] != "ball":
            assert still(t[2]), p
            q["turn"] = [t[0], v(t[1], 90), 0]
        out.append(q)
    return out


def aside_things(*things):
    """Moving things and points of use, laid along x with their parts."""
    out = []
    for m in things:
        q = {**m}
        for f in ("axis", "at"):
            if f in m:
                q[f] = [m[f][2], m[f][1], neg(m[f][0]) or 0]
        if "face" in m:
            q["face"] = (m["face"] + 90) % 360
        out.append(q)
    return out


def up_to(y, z, a, parts):
    """What rises towards the head from a hinge at (y, z) by `a` degrees: along it is y, its upper face looks at +z."""
    return tilt(parts, y, z, f"(90 - ({a}))")


def down_to(y, z, a, parts):
    """The same towards the feet: its upper face looks at -z."""
    return tilt(parts, y, z, f"(({a}) - 90)")


def wheels(x, z, r=0.0625, m="plastic_grey", lock="safety_red", n=4):
    """Hospital castors: a big soft wheel in its fork, with the pedal that locks it."""
    kx, kz = f"{sx} * ({x})", f"{sz} * ({z})"
    return [cyl(r, 0.032, [kx, r - 0.016, kz], "rubber", MID, count=n, turn=[0, 0, 90]), cyl(r * 0.5, 0.036, [kx, r - 0.018, kz], m, NEAR, count=n, turn=[0, 0, 90]), box(0.006, r * 1.25, 0.04, [f"{sx.replace('i', 'floor(i / 2)')} * ({x}) + {sx} * 0.0235", r * 0.92, f"(floor(i / 2) < 2 ? -1 : 1) * ({z})"], m, NEAR, count=n * 2), box(0.05, 0.012, 0.05, [kx, r * 2.16, kz], m, NEAR, count=n), box(0.03, 0.008, 0.05, [kx, r * 1.5, f"{sz} * ({z} + {r * 0.75})"], lock, NEAR, count=n),
            box(0.036, r * 2, r * 2, [kx, 0, kz], "rubber", FAR, count=n, hide="top bottom")]


def lying(id="lie", y="0.6", z="0", face=0):
    return anchor(id, "lie", [0, y, z], face)


back_move = lambda y, z, top=65, **k: dict(id="back", name=two("Encosto", "Back"), kind="hinge", axis=[1, 0, 0], at=[0, y, z], open=f"max({top} - back, 0)", seconds=1.6, say=dict(pt=["Levantar", "Baixar"], en=["Raise", "Lower"]), **k)

# ------------------------------------------------------------------ beds: a deck and a mattress in four stretches
mt, li = "0.13", "(l - 0.09)"  # the mattress's thickness; the length between the two boards
lb, ls_, lt, lc = f"({li} * 0.37)", f"({li} * 0.14)", f"({li} * 0.19)", f"({li} * 0.3)"
zb, zt = f"(-{li} / 2 + {li} * 0.37)", f"(-{li} / 2 + {li} * 0.51)"  # where the back and the thighs bend
FLEX = dict(yk=f"yd + {lt} * sin(knee)", zk=f"{zt} + {lt} * cos(knee)", calf=f"atan2({lt} * sin(knee), {lc} * 0.985)")


knee_gap = f"(0.02 + {mt} * tan((knee + calf) / 2))"  # how far the blanket goes on over the bend of the knees


def bedding(w):
    """Deck, mattress, blanket and pillow. The names yd, back, knee, made and FLEX belong to the recipe."""
    miter, kw = f"{mt} * tan(back / 2)", dict(when="made")
    plate = lambda long, way: box(f"{w} - 0.02", f"{long} - 0.012", 0.018, [0, 0.006, f"{way} * -0.0065"], "steel", MID, round=0.002)
    foam = lambda long, way, start="0.002": puff(w, f"{long} - {start} - 0.004", mt, [0, start, f"{way} * (0.004 + {mt} / 2)"], "linen", ALL, round=0.032, crown=0.005)
    under = lambda long: [on("!made", [foam(long, -1)]), box(f"{w} - 0.01", f"{long} - 0.006", mt, [0, 0.002, f"-(0.004 + {mt} / 2)"], "linen", ALL, when="made")]  # nobody sees what the blanket covers
    cover = lambda long, start, more="0": puff(f"{w} + 0.034", f"{long} - ({start}) + {more}", f"{mt} + 0.016", [0, start, f"-({mt} / 2 + 0.013)"], "cloth", ALL, round=0.03, crown=0.006, **kw)
    return [riding("back", up_to("yd", zb, "back", [plate(lb, 1), foam(lb, 1, miter), on("made", [puff(f"min(0.64, {w} - 0.2)", 0.4, 0.11, [0, f"{lb} - 0.43", f"0.004 + {mt} + 0.045"], "linen", ALL, round=0.045, crown=0.03)])])),
            box(f"{w} - 0.02", 0.018, f"{ls_} - 0.012", [0, "yd - 0.0155", f"({zb} + {zt}) / 2"], "steel", MID, round=0.002), puff(w, mt, f"{ls_} - 0.004", [0, "yd + 0.004", f"({zb} + {zt}) / 2"], "linen", ALL, round=0.032, crown=0.005),
            down_to("yd", zt, "knee", [plate(lt, -1), under(lt), cover(lt, 0.09, knee_gap), box(f"{w} + 0.038", 0.15, f"{mt} + 0.02", [0, -0.055, f"-({mt} / 2 + 0.0135)"], "linen", MID, round=0.02, **kw)]), down_to("yk", "zk", "-calf", [plate(lc, -1), under(lc), cover(lc, f"-{knee_gap}")])]


ward_bed = recipe("ward_bed", "Hospital bed", M + "hospital bed of 90 cm to 1.05 m by 2.00 to 2.20 m, mattress of 12 to 14 cm with the top at 55-65 cm above the floor, back from 0 to 70 degrees and knees from 0 to 30 by crank, side rails 30 to 35 cm above the bed base, castors of 125 mm with brake", ["w", f"max(h, yd + {lb} * sin(back) + 0.25 * cos(back))", "l"],
    [W(1.0, 0.85, 1.2), length("l", "Comprimento", "Length", 2.1, 1.9, 2.3, "z"), H(0.75, 0.66, 0.95, "Altura das cabeceiras", "Height of the end boards"), BACK(), angle("knee", "Joelhos levantados", "Knees raised", 0, 0, 28), switch("rails", "Grades", "Side rails", True), switch("made", "Roupa de cama", "Bedding", True), choice("move", "Pés", "Feet", "castors", ("castors", "Rodízios com freio", "Castors with brakes"), ("feet", "Fixos", "Fixed")), only("made", CLOTH("duvet", "Colcha", "Blanket")), stuff("board", "Cabeceiras", "End boards", "beech", "wood plastic paint"), BODY("lacquer_white")],
    plain_today([bedding("(w - 0.1)"),
        # the ends: a bent tube round a board, on legs that go down to the floor
        tube(0.0165, [["-w / 2 + 0.02", "foot_", 0], ["-w / 2 + 0.02", "h - 0.0165", 0], ["w / 2 - 0.02", "h - 0.0165", 0], ["w / 2 - 0.02", "foot_", 0]], [0, 0, f"{sg} * (l / 2 - 0.0175)"], "body", ALL, count=2, bend=0.06), box("w - 0.09", "h - yd - 0.05", 0.018, [0, "yd + 0.0", f"{sg} * (l / 2 - 0.0175)"], "board", ALL, count=2, round=0.004, grain="x"), tube(0.011, [["-w / 2 + 0.03", 0, 0], ["w / 2 - 0.03", 0, 0]], [0, 0.21, f"{sg} * (l / 2 - 0.0175)"], "body", MID, count=2), bar(0.0165, [["-w / 2 + 0.03", 0, 0], ["w / 2 - 0.03", 0, 0]], [0, "yd - 0.044", f"{sg} * (l / 2 - 0.0175)"], "body", MID, count=2),
        on("move == 0", wheels("w / 2 - 0.02", "l / 2 - 0.0175")), cyl(0.024, 0.03, [f"{sx} * (w / 2 - 0.02)", 0, f"{sz} * (l / 2 - 0.0175)"], "rubber", ALL, count="move == 1 ? 4 : 0", round=0.004),
        # the frame under the deck and the two cranks at the foot
        bar(0.018, [[0, 0, "-l / 2 + 0.03"], [0, 0, "l / 2 - 0.03"]], [f"{sg} * (w / 2 - 0.07)", "yd - 0.044", 0], "body", ALL, count=2), bar(0.014, [["-w / 2 + 0.07", 0, 0], ["w / 2 - 0.07", 0, 0]], [0, "yd - 0.048", f"{li} * (i / 3 - 0.5) * 0.9"], "body", NEAR, count=4), tube(0.009, [[0, "yd - 0.08", f"i == 0 ? {zb} : {zt} + 0.1"], [0, "yd - 0.08", "l / 2 + 0.02"]], [f"{sg} * 0.13", 0, 0], "steel", NEAR, count=2), tube(0.007, [[0, 0, 0], [0, 0, 0.022], [0, -0.085, 0.022], [0, -0.085, 0.07]], [f"{sg} * 0.13", "yd - 0.08", "l / 2 + 0.01"], "steel", NEAR, count=2, moves="crank"), cyl(0.0125, 0.055, [f"{sg} * 0.13", "yd - 0.1925", "l / 2 + 0.0825"], "plastic_black", NEAR, count=2, turn=[90, 0, 0], round=0.004, moves="crank"),
        riding("back", up_to("yd", zb, "back", [box(0.016, 0.034, 0.12, [f"{sg} * 0.13", 0.01, -0.07], "steel", NEAR, count=2), bar(0.009, [[0, 0.02, -0.024], [0, f"{lb} - 0.06", -0.024]], [f"{sg} * (w / 2 - 0.16)", 0, 0], "body", NEAR, count=2), bar(0.009, [["-w / 2 + 0.16", 0, 0], ["w / 2 - 0.16", 0, 0]], [0, f"{lb} * 0.55", -0.024], "body", NEAR)])), box("w * 0.42", "0.07", 0.004, [0, "h - 0.14", "l / 2 + 0.0015"], "paper_white", NEAR, round=0.001), box("w * 0.42 - 0.03", 0.006, 0.0008, [0, "h - 0.09 - 0.014 * i", "l / 2 + 0.0038"], "pack_navy", NEAR, count=3, hide="back"),
        on("rails", [tube(0.0105, [[0, 0, "ra0"], [0, 0.29, "ra0 + 0.03"], [0, 0.29, "ra1 - 0.03"], [0, 0, "ra1"]], [f"{sg} * (w / 2 - 0.012)", "yd - 0.02", 0], "body", ALL, count=2, bend=0.06, moves="rail"), tube(0.0075, [[0, 0.02 + 0, "ra0 + 0.004"], [0, 0.0201, "ra1 - 0.004"]], [f"{sg} * (w / 2 - 0.012)", "yd - 0.02", 0], "body", MID, count=2, moves="rail"), tube(0.0065, [[0, 0.02, 0], [0, 0.285, 0]], [f"(i < posts ? -1 : 1) * (w / 2 - 0.012)", "yd - 0.02", "ra0 + (ra1 - ra0) * (i % posts + 1) / (posts + 1)"], "body", MID, count="posts * 2", moves="rail"), box(0.018, 0.05, 0.05, [f"(i < 2 ? -1 : 1) * (w / 2 - 0.03)", "yd - 0.06", "i % 2 == 0 ? ra0 + 0.04 : ra1 - 0.04"], "steel", NEAR, count=4, round=0.003)])],
        box("w - 0.1", 0.03, li, [0, "yd - 0.03", 0], "steel"), box("w - 0.1", mt, li, [0, "yd", 0], "linen", round=0.04), box("w - 0.07", 0.14, f"{li} * 0.56", [0, "yd + 0.004", f"{li} * 0.21"], "cloth", round=0.03), box("min(0.62, w - 0.2)", 0.1, 0.38, [0, "yd + 0.12", f"-{li} / 2 + 0.24"], "linen", round=0.045), box("w", "h - yd + 0.06", 0.035, [0, "yd - 0.06", f"{sg} * (l / 2 - 0.0175)"], "board", count=2, round=0.012), box(0.036, "yd - 0.1", 0.036, [f"{sx} * (w / 2 - 0.02)", 0.09, f"{sz} * (l / 2 - 0.02)"], "body", count=4), ball(0.055, [f"{sx} * (w / 2 - 0.055)", 0.055, f"{sz} * (l / 2 - 0.055)"], "rubber", count=4), box(0.024, 0.024, "ra1 - ra0", [f"{sg} * (w / 2 - 0.012)", "yd + 0.25", "(ra0 + ra1) / 2"], "body", count=2), box(0.018, 0.26, 0.018, [f"{sx} * (w / 2 - 0.012)", "yd - 0.01", "(ra0 + ra1) / 2 + (floor(i / 2) - 1.5) * 0.36"], "body", count=8)),
    dict(foot_="move == 0 ? 0.13 : 0.03", yd="h - 0.3", ra0=f"-{li} / 2 + 0.24", ra1=f"{li} / 2 - 0.52", posts="max(3, round((ra1 - ra0) / 0.22))", **FLEX), over=0.13, clear=dict(front=0.9, left=0.9, right=0.9), today=dict(kind="wardbed", set=dict(w=1.0, l=2.1, h=0.75, back=0, knee=0)),
    moving=[back_move("yd", zb), dict(id="rail", name=two("Grades", "Side rails"), kind="hinge", axis=[0, 0, 1], each=2, at=["(i == 0 ? -1 : 1) * (w / 2 - 0.004)", "yd - 0.022", 0], open="i == 0 ? 172 : -172", seconds=1, when="rails", say=dict(pt=["Baixar", "Levantar"], en=["Lower", "Raise"])), dict(id="crank", name=two("Manivelas", "Cranks"), kind="hinge", axis=[0, 0, 1], each=2, at=[f"{sg} * 0.13", "yd - 0.08", 0], open=360, seconds=1.4)],
    anchors=[lying(y="yd + 0.14", z=0), anchor("visit", "stand", ["w / 2 + 0.45", 0, f"{zb}"], 270)], facts=[fact("deck", "Altura do colchão", "Mattress height", "yd + 0.134", "m")])

# ------------------------------------------------------------------ drips
def drip_bag(x, y, z, **k):
    """A bag of saline hung by its eye at y: film, label, ports and the chamber where it drips."""
    n = lambda **q: {**k, **q}
    return [box(0.108, 0.2, 0.034, [x, v(y, -0.222), z], "film_milky", ALL, round=0.013, **k), box(0.03, 0.022, 0.003, [x, v(y, -0.024), z], "film_milky", NEAR, **k), box(0.078, 0.09, 0.001, [x, v(y, -0.16), v(z, 0.0175)], "paper_white", NEAR, hide="back", **k), box(0.06, 0.012, 0.0008, [x, v(y, -0.09), v(z, 0.0183)], "pack_teal", NEAR, hide="back", **k), box(0.052, 0.004, 0.0008, [x, v(y, -0.145), v(z, 0.0183)], "pack_navy", NEAR, hide="back", **k), box(0.052, 0.004, 0.0008, [x, v(y, -0.125), v(z, 0.0183)], "pack_navy", NEAR, hide="back", **k),
            cyl(0.0045, 0.024, [x, v(y, -0.244), z], "machine_blue", NEAR, **k), cyl(0.0085, 0.055, [x, v(y, -0.297), z], "glass_frosted", NEAR, round=0.002, **k)]


# ------------------------------------------------------------------ the intensive care bed: two columns that lift it, moulded boards, four rails with their keys, a drip pole, a panel at the foot
split = lambda c: f"(i < 2 ? -1 : 1) * ({c})"
rz_, rh_ = f"(i % 2 == 0 ? -{li} / 2 + 0.36 : {li} / 2 - 0.62)", "(i % 2 == 0 ? 0.42 : 0.36)"
pz_ = "-l / 2 + 0.07"
icu_top = [bedding("(w - 0.12)"), box(0.2, "yd - 0.23", 0.16, [0, 0.185, f"{sg} * l * 0.23"], "plastic_grey", ALL, count=2, round=0.004), box("w - 0.16", 0.03, "l - 0.12", [0, "yd - 0.056", 0], "trim", ALL, round=0.006), box(0.09, 0.05, 0.3, ["w * 0.2", "yd - 0.106", "-l * 0.02"], "plastic_grey", NEAR, round=0.006),
    *[[prism(0.04, rect("-w / 2 + 0.01", "yd - 0.05", "w / 2 - 0.01", f"yd + {hb}", 0.07), [0, 0, f"{e} * (l / 2 - 0.021)"], "board", NEAR, round=0.012, holes=[rect("-w * 0.2", f"yd + {hb - 0.085}", "w * 0.2", f"yd + {hb - 0.04}")]), box("w - 0.02", f"{hb + 0.05}", 0.04, [0, "yd - 0.05", f"{e} * (l / 2 - 0.021)"], "board", FROM_MID), box("w * 0.6", f"{hb - 0.16}", 0.044, [0, "yd + 0.03", f"{e} * (l / 2 - 0.021)"], "trim", MID, round=0.003)] for e, hb in ((-1, 0.46), (1, 0.36))],
    tilt([box(0.24, 0.13, 0.02, [0, 0, -0.01], "plastic_grey", MID, round=0.006), box(0.13, 0.085, 0.001, [-0.045, 0.025, 0.0002], "screen_dark", NEAR, hide="back"), ui("0.12", "0.077", "-0.045", 0.0675, 0.0014, "menu"), box(0.016, 0.016, 0.003, ["0.045 + 0.024 * (i % 3)", "0.039 + 0.04 * floor(i / 3)", 0.0015], ["led_green", "plastic_white", "plastic_white", "plastic_white", "plastic_white", "safety_red"], NEAR, count=6, hide="back")], "yd + 0.36", "l / 2 + 0.0", "28"),
    on("rails", [box(0.05, 0.03, 0.16, [split("w / 2 - 0.055"), "yd - 0.05", rz_], "plastic_grey", NEAR, count=4)]),
    on("rails", riding("rail", [prism(0.028, [[-0.27, 0], [0.27, 0], [0.27, rh_, 0.06], [-0.27, rh_, 0.05]], [split("w / 2 - 0.022"), "yd - 0.01", rz_], "board", NEAR, holes=[rect(-0.2, f"{rh_} - 0.1", 0.2, f"{rh_} - 0.045")], count=4, turn=[0, -90, 0], round=0.007), box(0.028, rh_, 0.54, [split("w / 2 - 0.022"), "yd - 0.01", rz_], "board", FROM_MID, count=4), box(0.004, 0.09, 0.2, [split("w / 2 - 0.0065"), "yd + 0.17", rz_], "trim", MID, count=4), box(0.003, 0.014, 0.014, ["(i < 16 ? -1 : 1) * (w / 2 - 0.004)", "yd + 0.19 + 0.032 * (i % 2)", f"(i % 16 < 8 ? -{li} / 2 + 0.36 : {li} / 2 - 0.62) + 0.036 * (floor(i % 8 / 2) - 1.5)"], ["plastic_white", "plastic_white", "led_green", "plastic_white", "plastic_white", "plastic_white", "led_blue", "plastic_white"], NEAR, count=32, hide="top bottom front back")])),
    on("pole", [cyl(0.0125, "1.93 - yd", ["-w / 2 + 0.03", "yd - 0.05", pz_], "steel", ALL), cyl(0.018, 0.09, ["-w / 2 + 0.03", "yd - 0.06", pz_], "plastic_grey", MID), tube(0.004, [[0, 0, 0], [0.085, 0, 0], [0.1, 0.018, 0]], ["-w / 2 + 0.03", 1.87, pz_], "steel", MID, count=2, turn=[0, "180 * i", 0], bend=0.012), drip_bag("-w / 2 + 0.115", 1.868, pz_), tube(0.0022, [["-w / 2 + 0.115", 1.572, pz_], ["-w / 2 + 0.118", 1.3, pz_], ["-w / 2 + 0.075", 1.22, "-l / 2 + 0.085"], ["-w / 2 + 0.043", 1.3, "-l / 2 + 0.082"], ["-w / 2 + 0.043", 1.42, "-l / 2 + 0.078"]], [0, 0, 0], "film_milky", NEAR, bend=0.03), box(0.03, 0.02, 0.03, ["-w / 2 + 0.034", 1.4, pz_], "machine_blue", NEAR, round=0.003)])]
icu_bed = recipe("icu_bed", "Intensive care bed", M + "electric ICU bed of 95 cm to 1.06 m by 2.10 to 2.25 m, height of the bed base from 42 to 80 cm, back up to 70 degrees, four split side rails with controls, castors of 150 mm with a central pedal, drip stand at 1.90 m", ["w", f"max(max(yd + 0.47, yd + {lb} * sin(back) + 0.25 * cos(back)), pole ? 1.89 : 0)", "l"],
    [W(1.02, 0.94, 1.15), length("l", "Comprimento", "Length", 2.18, 2.05, 2.35, "z"), length("yd", "Altura do estrado", "Deck height", 0.52, 0.42, 0.72, "y"), BACK(30), angle("knee", "Joelhos levantados", "Knees raised", 12, 0, 28), switch("rails", "Grades", "Side rails", True), switch("pole", "Suporte de soro", "Drip pole", True), switch("made", "Roupa de cama", "Bedding", True), LIT("Painel aceso", "Panel lit"), only("made", CLOTH("cloth_petrol", "Colcha", "Blanket")), stuff("board", "Plásticos", "Plastic parts", "plastic_white", "plastic paint"), stuff("trim", "Detalhes", "Accents", "machine_blue", "plastic paint metal")],
    [[p if "moves" in p else {**p, "moves": "lift"} for p in flat_list(icu_top)], wheels("w / 2 - 0.1", "l / 2 - 0.2", 0.075, lock="safety_green"), box("w - 0.3", 0.09, "l - 0.5", [0, 0.1, 0], "board", ALL, round=0.01), box("w - 0.16", 0.05, 0.1, [0, 0.128, f"{sg} * (l / 2 - 0.2)"], "board", ALL, count=2, round=0.006), tube(0.009, [["-w / 2 + 0.06", 0.12, 0], ["w / 2 - 0.06", 0.12, 0]], [0, 0, "l / 2 - 0.105"], "trim", MID), box(0.24, "(yd - 0.2) * 0.55", 0.2, [0, 0.185, f"{sg} * l * 0.23"], "board", ALL, count=2, round=0.005)],
    dict(FLEX), over=0.09, clear=dict(front=0.9, left=0.9, right=0.9),
    moving=[dict(id="lift", name=two("Altura do leito", "Bed height"), kind="slide", axis=[0, 1, 0], open="(yd - 0.2) * 0.45", seconds=2, say=dict(pt=["Subir", "Descer"], en=["Up", "Down"])), back_move("yd", zb, on="lift"), dict(id="rail", name=two("Grades", "Side rails"), kind="slide", axis=[0, -1, 0], each=4, open="min(0.38, yd - 0.06)", seconds=0.9, when="rails", on="lift", say=dict(pt=["Baixar", "Levantar"], en=["Lower", "Raise"]))],
    anchors=[lying(y="yd + 0.14", z=0), anchor("visit", "stand", ["w / 2 + 0.45", 0, zb], 270), anchor("plug", "power", [0, 0.2, "-l / 2"], 0)], facts=[fact("deck", "Altura do colchão", "Mattress height", "yd + 0.134", "m")])

# ------------------------------------------------------------------ couch, stretcher, operating table: drawn along z (w long, d wide) and laid aside
split_at = "(-w / 2 + w * 0.42)"  # where the back lifts
couch_top = [riding("back", up_to("yd", split_at, "back", [box("d", "w * 0.42 - 0.004", 0.022, [0, 0.002, -0.008], "body", ALL, round=0.004), puff("d - 0.03", "w * 0.42 - 0.03", 0.075, [0, 0.004, 0.0415], "cloth", ALL, round=0.024, crown=0.004, seam=0.003), puff("d * 0.62", 0.17, 0.05, [0, "w * 0.42 - 0.24", 0.1], "cloth", MID, round=0.02, crown=0.008, when="pillow"), box("d * 0.76", "w * 0.42 - 0.05", 0.001, [0, 0.012, 0.0815], "paper_white", ALL, when="paper"),
        on("paper", [tube(0.006, [["-d / 2 + 0.03", "w * 0.42 - 0.01", -0.01], ["-d / 2 + 0.03", "w * 0.42 + 0.07", 0.01], ["d / 2 - 0.03", "w * 0.42 + 0.07", 0.01], ["d / 2 - 0.03", "w * 0.42 - 0.01", -0.01]], [0, 0, 0], "metal", MID, bend=0.02), rod_x(0.05, "d * 0.76", 0, "w * 0.42 + 0.062", 0.012, "paper_white", ALL)])])),
    box("d", 0.022, "w * 0.58 - 0.004", [0, "yd - 0.019", "w * 0.21"], "body", ALL, round=0.004), puff("d - 0.03", 0.075, "w * 0.58 - 0.02", [0, "yd + 0.004", "w * 0.21"], "cloth", ALL, round=0.024, crown=0.004, seam=0.003), box("d * 0.76", 0.001, "w * 0.58 - 0.02", [0, "yd + 0.0822", "w * 0.21"], "paper_white", ALL, when="paper"),
    # the toothed plates that hold the back, each with its knob
    rod_x(0.046, 0.006, f"{sg} * (d / 2 - 0.0465)", "yd - 0.036", split_at, "metal", MID, count=2), rod_x(0.013, 0.03, f"{sg} * (d / 2 - 0.036)", "yd - 0.036", split_at, "plastic_black", NEAR, count=2, round=0.003),
    on("base == 0", [bar(0.0165, [["-d / 2 + 0.03", 0.02, 0], ["-d / 2 + 0.03", "yd - 0.036", 0], ["d / 2 - 0.03", "yd - 0.036", 0], ["d / 2 - 0.03", 0.02, 0]], [0, 0, f"{sg} * (w / 2 - 0.14)"], "body", ALL, count=2), box(0.039, 0.028, 0.039, [f"{sx} * (d / 2 - 0.03)", 0, f"{sz} * (w / 2 - 0.14)"], "rubber", ALL, count=4, round=0.003), bar(0.0125, [[0, 0, "-w / 2 + 0.155"], [0, 0, "w / 2 - 0.155"]], [f"{sg} * (d / 2 - 0.03)", "yd - 0.036", 0], "body", ALL, count=2), box("d - 0.07", 0.016, "w - 0.31", [0, 0.17, 0], "body", ALL, round=0.003), box("d - 0.08", 0.05, 0.004, [0, 0.186, f"{sg} * (w / 2 - 0.16)"], "body", NEAR, count=2),
        on("kit", [puff("d * 0.55", 0.09, 0.36, [0, 0.187, "-w * 0.2"], "linen", MID, round=0.03, crown=0.01), box("d * 0.5", 0.14, 0.24, [0, 0.187, "w * 0.02"], "plastic_white", MID, round=0.012), box("d * 0.5 + 0.012", 0.02, 0.252, [0, 0.327, "w * 0.02"], "machine_blue", MID, round=0.006), cyl(0.055, 0.12, [f"{sg} * d * 0.17", 0.187, "w * 0.2"], ["steel_brushed", "plastic_white"], MID, count=2, round=0.006)])])]
fronts, couch_move = drawers("cols", "1", 0, "0.09 + door_h", "d / 2 - 0.058", "w - 0.24", 0.15, "d - 0.12", inner="body", pull="1", metal="metal", t="0.018")
leaves_, couch_doors = doors("cols", 0, 0.09, "d / 2 - 0.058", "w - 0.24", "door_h", metal="metal", pull="1", id="door", name=("Portas", "Doors"))
exam_couch = recipe("exam_couch", "Examination couch", M + "examination couch of 1.80 to 1.90 m by 55 to 70 cm and 65 to 80 cm high, padding of 6 to 8 cm, back adjustable in 6 positions up to 60 degrees, paper sheet on a roll of 50 cm; with drawers, for the consulting room", ["w + (paper ? 0.11 : 0)", "max(h, yd + (w * 0.42 + (paper ? 0.11 : 0)) * sin(back) + 0.13 * cos(back) * (back > 0 ? 1 : 0))", "d"],
    [W(1.9, 1.7, 2.1, "Comprimento", "Length"), D(0.65, 0.55, 0.8, "Largura", "Width"), H(0.65, 0.55, 0.85), BACK(), choice("base", "Base", "Base", "legs", ("legs", "Pés e prateleira", "Legs and shelf"), ("drawers", "Gavetas e portas", "Drawers and doors")), switch("paper", "Lençol de papel", "Paper sheet", True), switch("pillow", "Travesseiro", "Pillow", True), only("base == 0", switch("kit", "Coisas na prateleira", "Things on the shelf", True)), PAD("vinyl_blue"), BODY("lacquer_white"), only("base == 1", FRONT("machine_blue")), METAL("steel_brushed")],
    plain_today([[{**p, "at": [v(p["at"][0], "off"), *p["at"][1:]]} for p in aside(couch_top)],
        [{**p, "at": [v(p["at"][0], "off"), *p["at"][1:]]} for p in flat_list(on("base == 1", [carcass("w - 0.236", "yd - 0.089", "d - 0.098", (0, "0.069", -0.009), columns="cols", shelves="0", plinth="0"), box("w - 0.3", 0.07, "d - 0.16", [0, 0, -0.01], "plastic_black", ALL, hide="top bottom"), fronts, leaves_]))]],
        box("w", 0.022, "d", [0, "yd - 0.019", 0], "body"), box("w - 0.02", 0.075, "d - 0.03", [0, "yd + 0.004", 0], "cloth", round=0.02), box("w * 0.96", 0.004, "d * 0.76", [0, "yd + 0.0775", 0], "paper_white"), box(0.17, 0.014, "d * 0.62", ["-w / 2 + 0.17", "yd + 0.078", 0], "cloth", round=0.006), box(0.033, "yd - 0.02", 0.033, [f"{sx} * (w / 2 - 0.14)", 0, f"{sz} * (d / 2 - 0.03)"], "body", count=4), box("w - 0.31", 0.016, "d - 0.07", [0, 0.17, 0], "body")),
    dict(yd="h - 0.082", off="paper ? 0.055 : 0", cols="max(2, round((w - 0.24) / 0.55))", door_h="h - 0.082 - 0.024 - 0.09 - 0.152"), over=0.045, clear=dict(front=0.8), today=dict(kind="exam_couch", set=dict(w=1.9, d=0.65, h=0.65, paper=False)),
    moving=[*aside_things(back_move("yd", split_at, 55)), {**couch_move, "when": "base == 1"}, {**couch_doors, "at": [v(couch_doors["at"][0], "off"), *couch_doors["at"][1:]], "when": "base == 1"}],
    anchors=[lying(y="yd + 0.08", z=0, face=90), anchor("sit", "sit", ["w * 0.15", "yd + 0.08", "d * 0.25"], 0), anchor("doctor", "stand", [0, 0, "d / 2 + 0.4"], 180)])
exam_couch["moving"][0]["at"][0] = v(split_at, "off")

rail_line = [[0, 0, "-w / 2 + 0.42"], [0, "h - yd - 0.012", "-w / 2 + 0.46"], [0, "h - yd - 0.012", "w / 2 - 0.36"], [0, 0, "w / 2 - 0.32"]]
rail_x = f"{sg} * (d / 2 - 0.0125)"
stretcher_ = [riding("back", up_to("yd", split_at, "back", [box("d - 0.1", "w * 0.42 - 0.05", 0.012, [0, 0.004, -0.004], "steel", MID), puff("d - 0.07", "w * 0.42 - 0.04", 0.085, [0, "0.004 + 0.085 * tan(back / 2)", 0.0455], "cloth", ALL, round=0.026, crown=0.006), puff("d * 0.68", 0.3, 0.075, [0, "w * 0.42 - 0.35", 0.12], "linen", MID, round=0.034, crown=0.018, when="pillow"), box("d - 0.064", 0.05, 0.09, [0, "w * 0.17", 0.046], "strap_orange", MID, when="belts", round=0.003), box(0.05, 0.04, 0.012, [0.04, "w * 0.17 + 0.005", 0.093], "chrome", NEAR, when="belts", round=0.003)])),
    box("d - 0.1", 0.012, "w * 0.58 - 0.05", [0, "yd - 0.01", "w * 0.21 - 0.02"], "steel", MID), puff("d - 0.07", 0.085, "w * 0.58 - 0.05", [0, "yd + 0.003", "w * 0.21 - 0.02"], "cloth", ALL, round=0.026, crown=0.006), box("d - 0.064", 0.09, 0.05, [0, "yd + 0.001", "i == 0 ? w * 0.08 : w * 0.34"], "strap_orange", MID, count=2, when="belts", round=0.003), box(0.04, 0.012, 0.05, [0.04, "yd + 0.0875", "i == 0 ? w * 0.08 : w * 0.34"], "chrome", NEAR, count=2, when="belts", round=0.003),
    # the tubular frame, its grips at both ends, the rails
    tube(0.0165, [["-d / 2 + 0.05", 0, "-w / 2 + 0.03"], ["d / 2 - 0.05", 0, "-w / 2 + 0.03"], ["d / 2 - 0.05", 0, "w / 2 - 0.03"], ["-d / 2 + 0.05", 0, "w / 2 - 0.03"], ["-d / 2 + 0.05", 0, "-w / 2 + 0.03"]], [0, "yd - 0.034", 0], "body", ALL, bend=0.035), tube(0.013, [["-d * 0.3", 0, 0], ["-d * 0.3", 0.14, 0], ["d * 0.3", 0.14, 0], ["d * 0.3", 0, 0]], [0, "yd - 0.024", f"{sg} * (w / 2 - 0.016)"], "body", ALL, count=2, bend=0.03), rod_x(0.0175, "d * 0.34", 0, "yd + 0.116", f"{sg} * (w / 2 - 0.016)", "rubber", MID, count=2),
    on("rails", riding("rail", [tube(0.0105, rail_line, [rail_x, "yd", 0], "body", ALL, count=2, bend=0.05), tube(0.0065, [[0, 0.0, 0], [0, "h - yd - 0.014", 0]], ["(i < 4 ? -1 : 1) * (d / 2 - 0.0125)", "yd", "-w / 2 + 0.42 + (w - 0.74) * (i % 4 + 1) / 5"], "body", MID, count=8), bar(0.007, [[0, 0, "-w / 2 + 0.41"], [0, 0, "w / 2 - 0.31"]], [rail_x, "yd - 0.004", 0], "body", MID, count=2)])),
    box("d - 0.11", 0.034, 0.07, [0, "yd - 0.052", f"{sg} * w * 0.24"], "body", MID, count=2, round=0.004), box(0.05, 0.02, "w * 0.48", [0, "yd - 0.044", 0], "body", NEAR),
    # two columns and a moulded base with a tray for the oxygen
    cyl(0.055, "yd - 0.3", [0, 0.24, f"{sg} * w * 0.24"], "plastic_grey", ALL, count=2), cyl(0.07, 0.03, [0, "yd - 0.065", f"{sg} * w * 0.24"], "steel", MID, count=2), box("d - 0.12", 0.09, "w - 0.46", [0, 0.16, 0], "trim", ALL, round=0.025), box("d - 0.2", 0.014, "w - 0.6", [0, 0.2445, 0], "shadow_gap", NEAR, round=0.004), box("d - 0.16", 0.035, "w - 0.4", [0, 0.128, 0], "body", ALL, round=0.006),
    on("oxygen", [part("cyl", "bottle_steel_green", ALL, [0, "0.302 - w * 0.11", "-w * 0.02"], size=[0.052, "w * 0.22", 0.052], turn=[90, 0, 0], round=0.014), cyl(0.014, 0.05, [0, 0.302 - 0.025, "w * 0.09 + 0.022"], "brass", NEAR, turn=[90, 0, 0]), cyl(0.022, 0.012, [0, 0.302 - 0.006, "w * 0.09 + 0.05"], "plastic_black", NEAR, turn=[90, 0, 0]), box("0.07", 0.03, 0.03, [0, 0.24, "-w * 0.02 + (i - 0.5) * w * 0.12"], "plastic_grey", NEAR, count=2)]),
    wheels("d / 2 - 0.05", "w / 2 - 0.23", 0.09, lock="safety_red"), box(0.03, 0.05, 0.05, [f"{sx} * (d / 2 - 0.05)", 0.13, f"{sz} * (w / 2 - 0.23)"], "body", MID, count=4, round=0.004),
    on("pole", [cyl(0.009, "1.75 - yd", ["-d / 2 + 0.05", "yd - 0.04", "-w / 2 + 0.1"], "steel", ALL), tube(0.0035, [[0, 0, 0], [0.075, 0, 0], [0.088, 0.018, 0]], ["-d / 2 + 0.05", 1.69, "-w / 2 + 0.1"], "steel", NEAR, count=2, turn=[0, "180 * i", 0], bend=0.01), cyl(0.0145, 0.07, ["-d / 2 + 0.05", "yd - 0.05", "-w / 2 + 0.1"], "plastic_grey", NEAR)])]
stretcher = recipe("stretcher", "Hospital stretcher", M + "transport stretcher of 1.90 to 2.10 m by 60 to 75 cm, bed at 60-90 cm above the floor, mattress of 8 cm, folding side rails of 30 cm, castors of 150 to 200 mm with brake, oxygen cylinder of 3 to 7 L on the base", ["w", f"max(max(h, yd + w * 0.42 * sin(back) + 0.2 * cos(back) * (back > 0 ? 1 : 0)), pole ? 1.71 : 0)", "d"],
    [W(1.9, 1.75, 2.15, "Comprimento", "Length"), D(0.65, 0.58, 0.8, "Largura", "Width"), H(0.8, 0.72, 1.0), BACK(), switch("rails", "Grades", "Side rails", True), switch("belts", "Cintos", "Straps", True), switch("pillow", "Travesseiro", "Pillow", True), switch("oxygen", "Cilindro de oxigênio", "Oxygen cylinder", True), switch("pole", "Suporte de soro", "Drip pole", False), PAD("vinyl_blue", "Colchonete", "Pad"), BODY("lacquer_white"), stuff("trim", "Base", "Base cover", "machine_blue", "plastic paint")],
    plain_today(aside(stretcher_), box("w", 0.03, "d - 0.05", [0, "yd - 0.05", 0], "body"), box("w - 0.09", 0.085, "d - 0.07", [0, "yd + 0.003", 0], "cloth", round=0.025), box(0.3, 0.07, "d * 0.68", ["-w / 2 + 0.22", "yd + 0.089", 0], "linen", round=0.03), box("w - 0.8", 0.022, 0.022, [0, "h - 0.024", f"{sg} * (d / 2 - 0.0125)"], "steel", count=2), box(0.018, "h - yd", 0.018, ["(i % 4 - 1.5) * (w - 0.8) / 3", "yd - 0.02", f"(i < 4 ? -1 : 1) * (d / 2 - 0.0125)"], "steel", count=8), box(0.036, 0.18, 0.036, [f"{sx} * (w / 2 - 0.23)", 0, f"{sz} * (d / 2 - 0.05)"], "rubber", count=4)),
    dict(yd="h - 0.2"), over=0.05, clear=dict(front=0.7), today=dict(kind="stretcher", set=dict(w=1.9, d=0.65, h=0.8)),
    moving=aside_things(back_move("yd", split_at, 65), dict(id="rail", name=two("Grades", "Side rails"), kind="hinge", axis=[0, 0, 1], each=2, at=["(i == 0 ? -1 : 1) * (d / 2 - 0.002)", "yd - 0.004", 0], open="i == 0 ? 170 : -170", seconds=0.9, when="rails", say=dict(pt=["Baixar", "Levantar"], en=["Lower", "Raise"]))), anchors=[lying(y="yd + 0.09", z=0, face=90)])

# the operating table: five black pads on a column that rises, side rails, arm boards that swing out, a corded control
hb_, bk_ = "(w * 0.15)", "(w * 0.3)"  # head, back
z_b, z_s = "(-w / 2 + w * 0.45)", "(-w / 2 + w * 0.61)"  # where the head, the back and the legs bend
pad_ = lambda wd, long, start=0.004: [puff(wd, f"{long} - 0.008", 0.066, [0, start, 0.037], "cloth", ALL, round=0.016, crown=0.0025), box(f"{wd} - 0.02", f"{long} - 0.02", 0.012, [0, v(start, 0.006), -0.0035], "steel_brushed", MID)]
side_rail = lambda y0, long, **k: [box(0.01, long, 0.026, [f"{sg} * (d / 2 - 0.006)", y0, -0.016], "chrome", MID, count=2, round=0.002, **k), box(0.022, 0.03, 0.016, [f"{sx} * (d / 2 - 0.021)", f"({y0}) + ({long}) * (i < 2 ? 0.12 : 0.88) - 0.015", -0.016], "steel_brushed", NEAR, count=4, **k)]
legs_ = [puff("d / 2 - 0.02", "w * 0.39 - 0.02", 0.066, [f"{sg} * (d / 4 + 0.001)", 0.004, -0.037], "cloth", ALL, count=2, round=0.016, crown=0.0025), box("d / 2 - 0.045", "w * 0.39 - 0.04", 0.012, [f"{sg} * (d / 4 + 0.001)", 0.01, 0.0035], "steel_brushed", MID, count=2)]
table_top = [riding("back", up_to("yd", z_b, "back", [pad_("d - 0.03", bk_), side_rail(0.02, f"{bk_} - 0.04")])), riding("head", up_to("yd", z_b, "back", pad_("d * 0.62", hb_, f"{bk_} + 0.004"))), box("d - 0.05", 0.012, "w * 0.16 - 0.012", [0, "yd - 0.0095", f"({z_b} + {z_s}) / 2"], "steel_brushed", MID), puff("d - 0.03", 0.066, "w * 0.16 - 0.006", [0, "yd + 0.004", f"({z_b} + {z_s}) / 2"], "cloth", ALL, round=0.016, crown=0.0025),
    box(0.01, 0.026, "w * 0.16 - 0.02", [f"{sg} * (d / 2 - 0.006)", "yd - 0.029", f"({z_b} + {z_s}) / 2"], "chrome", MID, count=2, round=0.002), box(0.022, 0.016, 0.03, [f"{sg} * (d / 2 - 0.021)", "yd - 0.024", f"({z_b} + {z_s}) / 2"], "steel_brushed", NEAR, count=2), riding("legs", down_to("yd", z_s, "0", legs_)), rod_x(0.016, "d - 0.07", 0, "yd - 0.022", z_s, "chrome", MID), rod_x(0.016, "d - 0.07", 0, "yd - 0.022", z_b, "chrome", MID),
    # the saddle on the column
    box("d * 0.62", 0.07, "w * 0.2", [0, "yd - 0.105", "colz"], "steel_brushed", ALL, round=0.01), box("d * 0.4", 0.03, "w * 0.36", [0, "yd - 0.046", "colz + 0.03"], "steel_brushed", ALL, round=0.004),
    box(0.19, "yd - 0.46", 0.15, [0, 0.355, "colz"], "chrome", ALL, round=0.006), box(0.215, "yd - 0.55", 0.175, [0, 0.25, "colz"], "steel_brushed", ALL, round=0.006),
    # the control on its hook, with its coiled lead
    box(0.05, 0.13, 0.022, ["d / 2 + 0.012", "yd - 0.11", "colz + 0.18"], "plastic_grey", NEAR, turn=[0, 90, 0], round=0.006), box(0.004, 0.012, 0.012, ["d / 2 + 0.0225", "yd - 0.085 - 0.021 * floor(i / 2)", "colz + 0.18 + 0.018 * (i % 2 - 0.5)"], ["led_green", "safety_red", "plastic_white", "plastic_white", "plastic_white", "plastic_white", "machine_blue", "machine_blue"], NEAR, count=8, hide="left"), tube(0.004, [["d / 2 + 0.012", "yd - 0.11", "colz + 0.18"], ["d / 2 + 0.012", "yd - 0.32", "colz + 0.17"], ["d / 2 - 0.08", "yd - 0.3", "colz + 0.08"], [0.09, "yd - 0.14", "colz + 0.05"]], [0, 0, 0], "plastic_black", NEAR, bend=0.05)]
along_ = f"({bk_} - 0.17)"  # where on the back the arm boards are clamped
boards_ = on("arms", riding("arm", up_to("yd", z_b, "back", [puff(0.5, 0.16, 0.05, [f"{sg} * (d / 2 + 0.275)", v(along_, -0.08), 0.03], "cloth", ALL, count=2, round=0.016, crown=0.0025), box(0.48, 0.14, 0.012, [f"{sg} * (d / 2 + 0.275)", v(along_, -0.07), -0.003], "steel_brushed", MID, count=2), box(0.07, 0.05, 0.03, [f"{sg} * (d / 2 + 0.024)", v(along_, -0.025), -0.024], "chrome", MID, count=2, round=0.004), box(0.17, 0.046, 0.003, [f"{sg} * (d / 2 + 0.3)", v(along_, -0.023), 0.0565], "machine_blue", NEAR, count=2)])))
operating_table = recipe("operating_table", "Operating table", M + "operating table of 1.95 to 2.10 m by 50 to 60 cm, height of 65 cm to 1.05 m, five sections, side rails of 25 x 10 mm, black pads of 6 to 8 cm, stainless steel T base with 4 castors, load of 200 to 450 kg", ["w", "max(h, yd + w * 0.45 * sin(back) + 0.05 * cos(back))", "arms ? d + 1.05 : d"],
    [W(2.0, 1.85, 2.15, "Comprimento", "Length"), D(0.55, 0.48, 0.62, "Largura", "Width"), H(0.9, 0.78, 1.05), BACK(hi=60), switch("arms", "Apoios de braço", "Arm boards", False), PAD("leather_black", "Almofadas", "Pads"), stuff("cover", "Base", "Base", "steel_brushed", "metal paint")],
    plain_today(aside([[{**p, "moves": "lift"} if "moves" not in p else p for p in flat_list([table_top, boards_])], box("d * 0.86", 0.115, "w * 0.32", [0, 0.045, "colz"], "cover", ALL, round=0.012), box("d * 0.5", 0.085, "w * 0.3", [0, 0.045, "colz + w * 0.2"], "cover", ALL, round=0.012), box(0.24, "yd - 0.6", 0.2, [0, 0.16, "colz"], "steel_brushed", ALL, round=0.006), box("d * 0.86 - 0.04", 0.02, "w * 0.32 - 0.04", [0, 0.026, "colz"], "plastic_black", MID), cyl(0.03, 0.024, [f"{sx} * d * 0.34", 0.018, "i < 2 ? colz - w * 0.13 : colz + w * 0.13"], "rubber", MID, count=4, turn=[0, 0, 90]), box(0.07, 0.014, 0.05, [f"{sg} * d * 0.12", 0.07, "colz + w * 0.365"], ["safety_green", "safety_red"], NEAR, count=2, round=0.004)]),
        box("w * 0.32 - 0.04", 0.046, "d * 0.86 - 0.04", ["colz", 0, 0], "plastic_black"), box("w", 0.04, "d - 0.03", [0, "yd - 0.04", 0], "steel_brushed"), box("w - 0.01", 0.066, "d - 0.03", [0, "yd + 0.004", 0], "cloth", round=0.016), box("w - 0.1", 0.026, 0.01, [0, "yd - 0.029", f"{sg} * (d / 2 - 0.006)"], "chrome", count=2)),
    dict(yd="h - 0.07", colz="w * -0.03"), over=0.05, loose=True, clear=dict(front=0.9, back=0.9), today=dict(kind="operating_table", set=dict(w=2.0, d=0.55, h=0.9)),
    moving=aside_things(dict(id="lift", name=two("Altura da mesa", "Table height"), kind="slide", axis=[0, 1, 0], open="(h - 0.7) * 0.42", seconds=1.8, say=dict(pt=["Subir", "Descer"], en=["Up", "Down"])), back_move("yd", z_b, 60, on="lift"), dict(id="head", name=two("Apoio da cabeça", "Head section"), kind="hinge", axis=[1, 0, 0], at=[0, f"yd + {bk_} * sin(back)", f"{z_b} - {bk_} * cos(back)"], open=-35, seconds=1, on="back", say=dict(pt=["Baixar", "Levantar"], en=["Lower", "Raise"])), dict(id="legs", name=two("Apoios das pernas", "Leg sections"), kind="hinge", axis=[1, 0, 0], each=2, at=[0, "yd", z_s], open="yd > 0.8 ? 60 : 45", seconds=1.4, on="lift", say=dict(pt=["Baixar", "Levantar"], en=["Lower", "Raise"])), dict(id="arm", name=two("Apoios de braço", "Arm boards"), kind="hinge", axis=[0, "cos(back)", "sin(back)"], each=2, at=[f"{sg} * (d / 2 + 0.02)", f"yd + {along_} * sin(back)", f"{z_b} - {along_} * cos(back)"], open="i == 0 ? 70 : -70", seconds=1, on="back", when="arms", say=dict(pt=["Fechar", "Abrir"], en=["Fold in", "Swing out"]))),
    anchors=[lying(y="yd + 0.07", z=0, face=90), anchor("surgeon", "stand", [0, 0, "d / 2 + 0.35"], 180), anchor("power", "power", ["-w * 0.18", 0.08, "-d * 0.3"], 0)])

# ------------------------------------------------------------------ the lamp over the table: arms that fold from the ceiling, round heads full of lenses
lens = [(0, 0)] + [(0.36, a) for a in range(0, 360, 60)] + [(0.72, a) for a in range(15, 375, 30)]


def lamp_head(q):
    """One head hung at the end of its arm, seen from the side: a shallow dish with its ring of light and its handle."""
    x, r = f"px + {'' if q == 0 else '-'}reach", "dia / 2" if q == 0 else "dia * 0.4"
    on_head = [lathe([["0", 0.0], [f"{r} * 0.94", 0.0], [r, 0.012, 0.01], [f"{r} * 0.98", 0.05, 0.02], [f"{r} * 0.5", 0.085, 0.03], [0, 0.092]], [x, "yh", 0], "body", MID), lathe([[0, 0], [r, 0.01], [f"{r} * 0.55", 0.085], [0, 0.092]], [x, "yh", 0], "body", FAR), cyl(f"{r} * 0.92", 0.002, [x, "yh - 0.0012", 0], "glass_frosted", ALL), *[cyl(f"{r} * 0.11", 0.0014, [v(x, f"({r}) * {round(c * math.cos(math.radians(a)), 4)}"), "yh - 0.0024", f"({r}) * {round(c * math.sin(math.radians(a)), 4)}"], ["lamp_cool", "glass_smoke"], NEAR, pick="lit ? 0 : 1") for c, a in lens[1:]], cyl(f"{r} * 0.86", 0.0012, [x, "yh - 0.0022", 0], ["lamp_cool", "glass_smoke"], FROM_MID, pick="lit ? 0 : 1"),
        lathe([[0, -0.1], [0.012, -0.098, 0.004], [0.017, -0.03], [0.026, 0.0], [0, 0.0]], [x, "yh - 0.001", 0], "plastic_white", MID), cyl(0.017, 0.03, [f"{x} + (i == 0 ? -1 : 1) * ({r} + 0.008)", "yh + 0.018", 0], "graphite", NEAR, count=2, turn=[0, 0, 90])]
    tilt_id, arm_id = f"tilt{q}", f"arm{q}"
    way = "" if q == 0 else "-"
    ya = "ys" if q == 0 else "(ys + 0.09)"
    x_mid, x_end = f"px + {way}reach * 0.46", x
    arm = [cyl(0.045, 0.075, ["px", v(ya, -0.0375), 0], "body", MID, round=0.006), tube(0.03, [["px", ya, 0], [x_mid, ya, 0]], [0, 0, 0], "body", ALL, section="flat", thick=0.055), cyl(0.038, 0.13, [x_mid, v(ya, -0.095), 0], "body", MID, round=0.006), tube(0.024, [[x_mid, v(ya, -0.07), 0], [x_end, "yh + 0.27", 0]], [0, 0, 0], "body", ALL, section="flat", thick=0.05), cyl(0.028, 0.08, [x_end, "yh + 0.225", 0], "body", MID, round=0.005), cyl(0.015, 0.05, [x_end, "yh + 0.185", 0], "chrome", MID),
        # the fork that holds the head at both ends of its axis
        tube(0.013, [[f"0 - ({r}) - 0.026", "0.03", 0], [f"0 - ({r}) - 0.026", "0.11", 0], [f"({r}) * -0.55", 0.185, 0], [f"({r}) * 0.55", 0.185, 0], [f"({r}) + 0.026", "0.11", 0], [f"({r}) + 0.026", "0.03", 0]], [x, "yh", 0], "body", ALL, bend=0.07), box(0.0008, 0.012, 0.05, ["px + 0.0455", v(ya, -0.006), 0], "machine_blue", NEAR)]
    return on(f"heads > {q}", [riding(arm_id, arm), riding(tilt_id, on_head)]), [dict(id=arm_id, name=two(f"Braço {q + 1}", f"Arm {q + 1}"), kind="hinge", axis=[0, 1, 0], at=["px", 0, 0], open=70, seconds=1.6, when=f"heads > {q}", say=dict(pt=["Girar", "Voltar"], en=["Swing", "Swing back"])), dict(id=tilt_id, name=two(f"Foco {q + 1}", f"Head {q + 1}"), kind="hinge", axis=[1, 0, 0], at=[x, "yh + 0.033", 0], open=32, seconds=0.9, on=arm_id, when=f"heads > {q}", say=dict(pt=["Inclinar", "Endireitar"], en=["Tilt", "Level"]))]


(head0, move0), (head1, move1) = lamp_head(0), lamp_head(1)
surgical_light = recipe("surgical_light", "Surgical light", M + "ceiling surgical light 50 to 70 cm in diameter, arm of 1.20 to 1.60 m, lit field at 1.00 m with up to 160,000 lux and 4,300 K; the light is at about 2.00 m above the floor, in a room of 2.70 to 3.00 m", ["heads == 1 ? reach + dia / 2 + 0.06 : 2 * reach + dia", "h", "dia"],
    [length("reach", "Alcance do braço", "Arm reach", 1.0, 0.7, 1.5, "x"), H(0.85, 0.7, 1.4, "Quanto desce do teto", "Drop from the ceiling"), length("dia", "Diâmetro do foco", "Head diameter", 0.62, 0.44, 0.75, "z"), count("heads", "Focos", "Heads", 1, 1, 2), LIT("Aceso", "Lit"), BODY("lacquer_white")],
    [cyl(0.13, 0.05, ["px", "h - 0.05", 0], "body", ALL, round=0.008), cyl(0.036, "h - 0.05 - ys + 0.05", ["px", "ys - 0.05", 0], "body", ALL), head0, head1],
    dict(yh="0.17", ys="max(h - 0.24, 0.42)", px="heads == 1 ? -(reach + dia / 2 + 0.06) / 2 + 0.06 : 0"), rest="ceiling", over=0.08, loose=True, moving=[*move0, *move1], lights=[dict(moves=f"tilt{k}", at=[f"px + {1 - 2 * k} * reach", "yh - 0.03", 0], lumens=2200, kelvin=4300, cone=46, when=f"lit && heads > {k}") for k in (0, 1)], anchors=[anchor("grip", "hand", ["px + reach", 0.0, 0], 0)], facts=[fact("heads_", "Focos", "Heads", "heads")])

# ------------------------------------------------------------------ beside the bed
jug = lambda x, y, z: [lathe([[0, 0], [0.042, 0], [0.05, 0.12], [0.044, 0.17], [0.041, 0.17], [0.046, 0.12], [0.038, 0.004], [0, 0.004]], [x, y, z], "glass", MID), lathe([[0, 0.005], [0.0375, 0.005], [0.0445, 0.1], [0, 0.1]], [x, y, z], "water", NEAR), cyl(0.045, 0.012, [x, v(y, 0.168), z], "machine_blue", MID, round=0.003), tube(0.006, [[0.044, 0.15, 0], [0.078, 0.14, 0], [0.074, 0.05, 0], [0.045, 0.04, 0]], [x, y, z], "machine_blue", NEAR, bend=0.02)]
glass_ = lambda x, y, z: [lathe([[0, 0], [0.027, 0], [0.033, 0.1], [0.031, 0.1], [0.0255, 0.004], [0, 0.004]], [x, y, z], "glass", MID)]
front_, move_ = drawers("1", "1", 0, "h - 0.235", "d / 2 - 0.03", "w - 0.05", 0.186, "d - 0.09", m="front", inner="lacquer_white", pull="2", out_=0.7)
leaf_, swing_ = doors("1", 0, 0.105, "d / 2 - 0.03", "w - 0.05", "h - 0.235 - 0.105 - niche", m="front", pull="2", name=("Porta", "Door"))
bedside_cabinet = recipe("bedside_cabinet", "Hospital bedside cabinet", M + "hospital bedside cabinet of 45 to 55 cm by 42 to 50 cm and 80 to 90 cm high, top with a rim, drawer, niche and door, castors of 50 to 75 mm; side meal table of 35 x 55 cm that swings up to 90 degrees", ["w", "h", "d"],
    [W(0.5, 0.42, 0.65), D(0.5, 0.42, 0.58), H(0.85, 0.74, 1.0), length("niche", "Altura do nicho", "Open shelf height", 0.17, 0, 0.26), switch("tray", "Mesa de refeição", "Meal tray", True), switch("things", "Coisas em cima", "Things on top", True), CABINET("lacquer_white"), FRONT("machine_blue"), TOP("laminate"), METAL("steel_brushed", when="tray")],
    plain_today([[{**p, "at": [p["at"][0], v(p["at"][1], 0.085), p["at"][2]]} for p in flat_list(carcass("w - 0.02", "h - 0.115", "d - 0.03", (0, 0, 0), m="body", shelves="0", t="0.016"))], box("w - 0.05", 0.016, "d - 0.06", [0, "h - 0.251", -0.01], "body", MID, hide="left right"), box("w - 0.05", 0.016, "d - 0.06", [0, "h - 0.235 - niche - 0.016", -0.01], "body", MID, when="niche > 0.03", hide="left right"), front_, leaf_, box("w - 0.06", 0.016, "d - 0.1", [0, "0.1 + (h - 0.34 - niche) * 0.5", -0.02], "body", NEAR, hide="left right"),
        # the top is a tray with a lip on three sides
        slab("w", "d", 0.022, [0, "h - 0.034", 0], "top", ALL, r=0.025, round=0.004), tube(0.006, [["-w / 2 + 0.008", 0, "d / 2 - 0.05"], ["-w / 2 + 0.008", 0, "-d / 2 + 0.008"], ["w / 2 - 0.008", 0, "-d / 2 + 0.008"], ["w / 2 - 0.008", 0, "d / 2 - 0.05"]], [0, "h - 0.0075", 0], "top", MID, bend=0.02), wheels("w / 2 - 0.05", "d / 2 - 0.055", 0.032), box("w - 0.05", 0.02, "d - 0.06", [0, 0.066, 0], "plastic_grey", ALL, round=0.003),
        on("tray", riding("table", [box(0.018, 0.55, "d - 0.09", ["w / 2 + 0.008", "h - 0.6", 0], "top", ALL, round=0.005), box(0.004, 0.46, "d - 0.16", ["w / 2 - 0.0015", "h - 0.555", 0], "metal", NEAR), rod_x(0.008, 0.03, "w / 2 + 0.004", "h - 0.055", "(i - 0.5) * (d - 0.2)", "metal", NEAR, count=2)])),
        on("things", [jug("-w * 0.2", "h - 0.012", "-d * 0.16"), glass_("w * 0.02", "h - 0.012", "-d * 0.2"), box(0.1, 0.004, 0.15, ["w * 0.18", "h - 0.0118", "d * 0.1"], "book_teal", NEAR, turn=[0, 18, 0]), box(0.094, 0.016, 0.144, ["w * 0.18", "h - 0.008", "d * 0.1"], "book_page", NEAR, turn=[0, 18, 0]), box(0.1, 0.003, 0.15, ["w * 0.18", "h + 0.0082", "d * 0.1"], "book_teal", MID, turn=[0, 18, 0]), on("niche > 0.12", [box("w * 0.5", 0.05, "d * 0.5", [0, "h - 0.235 - niche", 0.02], "linen", MID, round=0.018), box("w * 0.48", 0.04, "d * 0.48", [0, "h - 0.186 - niche", 0.02], "duvet", MID, round=0.016)])])],
        *[cyl(0.025, 0.086, [f"{sx} * (w / 2 - 0.05)", 0, f"{sz} * (d / 2 - 0.055)"], "rubber", count=4), box("w - 0.02", "h - 0.12", "d - 0.045", [0, 0.085, -0.008], "body"), box("w", 0.024, "d", [0, "h - 0.036", 0], "top"), box("w - 0.06", 0.14, 0.012, [0, "h - 0.23", "d / 2 - 0.025"], "front"), box("w - 0.06", "h - 0.4", 0.012, [0, 0.12, "d / 2 - 0.025"], "front")]),
    {}, over="things ? 0.18 : 0.03", clear=dict(front=0.6), today=dict(kind="bedside_cabinet", set=dict(w=0.5, d=0.5, h=0.85, things=False, tray=False)),
    moving=[move_, swing_, dict(id="table", name=two("Mesa de refeição", "Meal tray"), kind="hinge", axis=[0, 0, 1], at=["w / 2 + 0.012", "h - 0.05", 0], open=88, seconds=1, when="tray", say=dict(pt=["Levantar", "Baixar"], en=["Raise", "Lower"]))], anchors=[anchor("top", "surface", [0, "h - 0.012", 0]), anchor("open", "stand", [0, 0, "d / 2 + 0.4"], 180)], pt="Mesa de cabeceira hospitalar")

BAG = dict(ba="(hooks == 4 && i == 1 ? 180 : hooks == 4 && i == 2 ? 90 : i * 360 / hooks) + 25")  # two bags hang one across from the other
iv_stand = recipe("iv_stand", "Drip stand", M + "drip stand of 1.40 to 2.20 m, adjustable, five-foot base of 50 to 60 cm with castors of 50 mm, pole of 19 to 25 mm, 2 to 4 hooks, bag of 250 to 1,000 mL, infusion pump of 12 x 20 cm", ["base", "h", "base"],
    [H(1.95, 1.5, 2.25), length("base", "Tamanho da base", "Base size", 0.56, 0.46, 0.68, "r"), count("hooks", "Ganchos", "Hooks", 4, 2, 4), count("bags", "Bolsas", "Bags", 2, 0, 4), switch("pump", "Bomba de infusão", "Infusion pump", True), LIT("Bomba ligada", "Pump running", when="pump"), METAL("chrome", "Haste", "Pole"), stuff("foot", "Base", "Base", "plastic_grey", "plastic paint metal")],
    [tube(0.014, [[0.02, 0.115, 0], ["br * 0.5", 0.098, 0], ["br", 0.072, 0]], [0, 0, 0], "foot", ALL, count=5, turn=[0, "i * 72 + 18", 0], section="flat", thick=0.022), cyl(0.036, 0.06, [0, 0.088, 0], "foot", ALL, round=0.006), cyl(0.025, 0.014, [f"br * cos(floor(i / 2) * 72 + 18) + {sx} * 0.013 * cos(floor(i / 2) * 72 + 78)", 0.018, f"-br * sin(floor(i / 2) * 72 + 18) - {sx} * 0.013 * sin(floor(i / 2) * 72 + 78)"], "rubber", NEAR, count=10, turn=[0, "floor(i / 2) * 72 + 78", 90]), box(0.036, 0.022, 0.03, ["br * cos(i * 72 + 18)", 0.044, "-br * sin(i * 72 + 18)"], "foot", NEAR, count=5, turn=[0, "i * 72 + 78", 0]), box(0.034, 0.05, 0.05, ["br * cos(i * 72 + 18)", 0, "-br * sin(i * 72 + 18)"], "rubber", FROM_MID, count=5),
     cyl(0.0125, "h * 0.56", [0, 0.14, 0], "metal", ALL), cyl(0.019, 0.05, [0, "0.14 + h * 0.56 - 0.03", 0], "foot", MID, round=0.004), rod_x(0.01, 0.03, 0.03, "0.14 + h * 0.56 - 0.006", 0, "plastic_black", NEAR, round=0.003),
     riding("lift", [cyl(0.0088, "h * 0.44 - 0.155", [0, "h * 0.56 + 0.1", 0], "metal", ALL), cyl(0.016, 0.03, [0, "h - 0.075", 0], "foot", MID, round=0.003), tube(0.004, [[0.012, 0, 0], [0.1, 0.012, 0], [0.128, -0.006, 0], [0.142, 0.022, 0]], [0, "h - 0.056", 0], "metal", MID, count="hooks", turn=[0, "i * 360 / hooks + 25", 0], bend=0.014), on("bags > 0", drip_bag("0.127 * cos(ba)", "h - 0.06", "-0.127 * sin(ba)", let=BAG, count="min(bags, hooks)"))]),
     tube(0.002, [["0.127 * cos(ba)", "h - 0.357", "-0.127 * sin(ba)"], ["0.11 * cos(ba)", "py + 0.36", "-0.11 * sin(ba)"], [0.03, "py + 0.24", 0.075], [0.03, "py + 0.17", 0.075]], [0, 0, 0], "film_milky", NEAR, let=BAG, count="pump ? min(bags, hooks) : 0", bend=0.1, moves="lift"),
     on("pump", [box(0.13, 0.2, 0.09, [0, "py", 0.075], "plastic_white", ALL, round=0.01), box(0.05, 0.05, 0.05, [0, "py + 0.08", 0.012], "plastic_black", NEAR, round=0.004), box(0.1, 0.06, 0.001, [0, "py + 0.115", 0.1202], "screen_dark", MID, hide="back"), letters("125", 0, "py + 0.137", 0.1216, 0.022, "led_green", 0.0014, centre=True, when="lit"), box(0.05, 0.004, 0.0008, [0, "py + 0.124", 0.1213], "screen_white", NEAR, when="lit", hide="back"), box(0.015, 0.012, 0.004, ["(i % 4 - 1.5) * 0.024", "py + 0.082 - 0.02 * floor(i / 4)", 0.1185], ["plastic_grey", "plastic_grey", "plastic_grey", "led_green", "plastic_grey", "plastic_grey", "plastic_grey", "safety_red"], NEAR, count=8, round=0.0015), box(0.11, 0.03, 0.004, [0, "py + 0.015", 0.1185], "machine_blue", MID, round=0.0015)]),
     tube(0.002, [[0.03, "pump ? py + 0.02 : h - 0.357", "pump ? 0.09 : 0"], [0.09, "h * 0.34", 0.12], [0.13, "h * 0.3", 0.03], [0.1, "h * 0.46", 0.02], [0.008, "h * 0.5", 0.0]], [0, 0, 0], "film_milky", NEAR, bend=0.05, when="pump || bags > 0")],
    dict(br="base / 2 - 0.025", py="h * 0.52"), over=0.03, loose=True, moving=[dict(id="lift", name=two("Altura", "Height"), kind="slide", axis=[0, -1, 0], open=0.14, seconds=0.8, say=dict(pt=["Baixar", "Subir"], en=["Lower", "Raise"]))], anchors=[anchor("grip", "hand", [0, 1.05, 0.03], 180)], facts=[fact("bags_", "Bolsas", "Bags", "min(bags, hooks)")])


# ------------------------------------------------------------------ the monitor on its trolley
def trace(shape, times, x, y, z, wide, high, m, **k):
    """A curve that repeats: `shape` is one beat, (share of it, height)."""
    path = [[f"({wide}) * {round((n + a) / times, 4)}", f"({high}) * {b}", 0] for n in range(times) for a, b in shape]
    return tube(0.0011, path, [x, y, z], m, MID, section="square", **k)


BEAT = [(0, 0), (0.2, 0), (0.27, 0.16), (0.34, 0), (0.42, -0.12), (0.47, 1), (0.52, -0.25), (0.57, 0), (0.7, 0.24), (0.8, 0)]
PULSE = [(0, 0), (0.16, 0.9), (0.28, 0.72), (0.42, 0.45), (0.5, 0.55), (0.75, 0.1)]
BREATH = [(0, 0), (0.15, 0.5), (0.3, 0.75), (0.5, 0.75), (0.7, 0.35), (0.85, 0.08)]
row_ = lambda q: f"(0.76 - {0.225 * q})"  # the foot of a trace, a share of the screen's height
vital = lambda q, m, text, size=0.13: letters(text, "-sw / 2 + sw * 0.74", f"sh * ({row_(q)} - 0.02)", 0.0012, 0.034, m, 0.0022, when="lit")
patient_monitor = recipe("patient_monitor", "Patient monitor", M + "multiparameter monitor of 10 to 17 inches at 1.20-1.40 m above the floor, trolley with a base of 50 to 60 cm, five castors of 75 mm and a basket of 30 x 20 cm; electrocardiogram, oximetry and respiration curves", ["max(sw, base)", "h", "base"],
    [length("sw", "Largura do monitor", "Monitor width", 0.36, 0.28, 0.46, "x"), H(1.4, 1.2, 1.6), length("base", "Tamanho da base", "Base size", 0.54, 0.46, 0.64, "z"), switch("basket", "Cesto e manguito", "Basket and cuff", True), LIT(), stuff("shell", "Corpo", "Body", "plastic_white", "plastic paint"), stuff("trim", "Detalhes", "Accents", "machine_blue", "plastic paint metal"), METAL("steel_brushed", "Coluna", "Pole")],
    [tube(0.017, [[0.02, 0.13, 0], ["base / 2 - 0.045", 0.095, 0]], [0, 0, 0], "shell", ALL, count=5, turn=[0, "i * 72 + 18", 0], section="flat", thick=0.026), cyl(0.045, 0.05, [0, 0.11, 0], "shell", ALL), cyl(0.0375, 0.026, ["(base / 2 - 0.045) * cos(i * 72 + 18)", 0.0245, "-(base / 2 - 0.045) * sin(i * 72 + 18)"], "rubber", MID, count=5, turn=[0, "i * 72 + 70", 90]), box(0.04, 0.03, 0.034, ["(base / 2 - 0.045) * cos(i * 72 + 18)", 0.066, "-(base / 2 - 0.045) * sin(i * 72 + 18)"], "plastic_grey", NEAR, count=5, turn=[0, "i * 72 + 70", 0]), box(0.03, 0.07, 0.07, ["(base / 2 - 0.045) * cos(i * 72 + 18)", 0, "-(base / 2 - 0.045) * sin(i * 72 + 18)"], "rubber", FAR, count=5),
     cyl(0.019, "h - mh - 0.18", [0, 0.15, 0], "metal", ALL), box(0.11, 0.018, 0.1, [0, "h - mh - 0.036", 0], "trim", MID, round=0.004), cyl(0.028, 0.035, [0, "h - mh - 0.07", 0], "plastic_grey", MID), tube(0.009, [["-0.11", 0, 0.02], ["-0.11", 0, 0.1], ["0.11", 0, 0.1], ["0.11", 0, 0.02], ["-0.11", 0, 0.02]], [0, "h - mh - 0.16", 0], "metal", NEAR, bend=0.012), box(0.06, 0.03, 0.05, [0, "h - mh - 0.175", 0.01], "plastic_grey", NEAR, round=0.004),
     riding("tilt", [tilt([box("sw", "sh + 0.06", 0.1, [0, 0, -0.052], "shell", ALL, round=0.014), box("sw - 0.02", "sh + 0.04", 0.006, [0, 0.01, -0.002], "trim", ALL, round=0.002), box("sw - 0.04", "sh", 0.001, [0, 0.036, 0.0008], "screen_dark", ALL, hide="back"),
        *[{**p, "at": [p["at"][0], v(p["at"][1], 0.036), v(p["at"][2], 0.0006)]} for p in flat_list([on("lit", [trace(BEAT, 4, "-sw / 2 + 0.03", f"sh * {row_(0)}", 0.0012, "sw * 0.62", "sh * 0.13", "led_green"), trace(PULSE, 4, "-sw / 2 + 0.03", f"sh * {row_(1)}", 0.0012, "sw * 0.62", "sh * 0.12", "screen_sky"), trace(BREATH, 2, "-sw / 2 + 0.03", f"sh * {row_(2)}", 0.0012, "sw * 0.62", "sh * 0.12", "screen_sun")]), vital(0, "led_green", "72"), vital(1, "screen_sky", "98"), vital(2, "screen_sun", "16"),
            box("sw * 0.52", "sh * 0.12", 0.0008, ["-sw * 0.17", "sh * 0.05", 0.0004], "screen_deep", MID, when="lit", hide="back"), box("sw * 0.06", "sh * 0.05", 0.0006, ["-sw * 0.38 + sw * 0.085 * i", "sh * 0.085", 0.0012], ["screen_white", "screen_white", "screen_blue", "screen_white", "screen_white", "screen_orange"], NEAR, count=6, when="lit", hide="back"), box("sw * 0.6", "sh * 0.05", 0.0006, ["-sw * 0.13", f"sh * ({row_(1)} + 0.0)", 0.0008], "screen_blue", FAR, when="lit", hide="back"), box("sw * 0.6", "sh * 0.05", 0.0006, ["-sw * 0.13", f"sh * ({row_(0)} + 0.0)", 0.0008], "led_green", FAR, when="lit", hide="back")])],
        cyl(0.012, 0.007, ["sw / 2 - 0.035", 0.0115, 0.0045], "plastic_grey", NEAR, turn=[90, 0, 0]), box(0.012, 0.008, 0.002, ["-sw / 2 + 0.05 + 0.022 * i", 0.018, 0.001], ["led_green", "plastic_grey", "plastic_grey", "plastic_grey", "plastic_grey"], NEAR, count=5, round=0.0008), box("sw * 0.3", 0.012, 0.03, [0, "sh + 0.0595", -0.04], ["signal_amber", "plastic_grey"], MID, pick="lit ? 0 : 1", round=0.003),
        tube(0.009, [["-sw * 0.3", "sh + 0.055", -0.075], ["-sw * 0.3", "sh + 0.098", -0.075], ["sw * 0.3", "sh + 0.098", -0.075], ["sw * 0.3", "sh + 0.055", -0.075]], [0, 0, 0], "plastic_grey", ALL, bend=0.025, section="flat", thick=0.016), cyl(0.0085, 0.012, ["-sw / 2 - 0.001", "0.05 + 0.032 * i", -0.05], ["safety_green", "machine_blue", "safety_red", "plastic_white"], NEAR, count=4, turn=[0, 0, 90])], "h - mh - 0.02", 0.045, "6"), tilt([box("sw * 0.5", 0.005, 0.001, [0, "sh * 0.6 + 0.014 * i", -0.1024], "shadow_gap", NEAR, count=8, hide="front"), box(0.09, 0.05, 0.001, ["-sw * 0.2", 0.05, -0.1024], "paper_white", NEAR, hide="front"), box(0.028, 0.022, 0.001, ["sw * 0.25", 0.05, -0.1024], "shadow_gap", NEAR, hide="front"), box(0.06, 0.09, 0.012, [0, 0.06, -0.108], "plastic_grey", NEAR)], "h - mh - 0.02", 0.045, "6")]),
     # the leads leave the side and hang over the basket
     tube(0.0025, [["-sw / 2 - 0.006", "h - mh + 0.03 + 0.032 * i", "-0.01"], ["-sw / 2 - 0.045 - 0.01 * i", "h - mh + 0.02 + 0.03 * i", "0.0"], ["-sw / 2 - 0.03 + 0.012 * i", "h * 0.5 + 0.03 * i", 0.03], ["-0.09 + 0.03 * i", "by + 0.1", 0.12]], [0, 0, 0], ["plastic_grey", "machine_blue", "safety_red"], NEAR, count="basket ? 3 : 0", bend=0.05, moves="tilt"),
     on("basket", [tube(0.004, [["-0.16", 0, 0.03], ["-0.16", 0, 0.23], [0.16, 0, 0.23], [0.16, 0, 0.03], ["-0.16", 0, 0.03]], [0, "by + 0.12 * i", 0], "metal", MID, count=2, bend=0.006), bar(0.0018, [[0, 0, 0], [0, 0.12, 0]], ["i < 14 ? -0.15 + 0.3 * (i % 14) / 13 : (i % 2 == 0 ? -0.16 : 0.16)", "by", "i < 14 ? 0.23 : 0.05 + 0.025 * floor((i - 14) / 2)"], "metal", NEAR, count=28), box(0.32, 0.004, 0.2, [0, "by - 0.002", 0.13], "metal", MID), box(0.05, 0.03, 0.05, [0, "by + 0.1", 0.015], "plastic_grey", MID, round=0.004), box(0.32, 0.12, 0.2, [0, "by", 0.13], "screen_mesh", FROM_MID),
        lathe([[0.03, 0], [0.036, 0], [0.036, 0.13], [0.03, 0.13], [0.03, 0]], [0.06, "by + 0.04", 0.075], "vinyl_blue", MID, turn=[90, 0, 0]), box(0.09, 0.03, 0.06, ["-0.08", "by + 0.003", 0.13], "paper_white", NEAR, round=0.003), cyl(0.024, 0.02, [-0.05, "by + 0.034", 0.13], "machine_blue", NEAR)])],
    dict(sh="sw * 0.68", mh="sh + 0.11", by="h * 0.42"), over=0.08, loose=True, moving=[dict(id="tilt", name=two("Monitor", "Monitor"), kind="hinge", axis=[0, 1, 0], at=[0, 0, 0], open=40, seconds=0.8, say=dict(pt=["Virar", "Voltar"], en=["Turn", "Turn back"]))], anchors=[anchor("use", "stand", [0, 0, "base / 2 + 0.4"], 180), anchor("plug", "power", [0, 0.3, "-base / 2"], 0)], facts=[fact("diagonal", "Diagonal da tela", "Screen diagonal", "sqrt((sw - 0.04) * (sw - 0.04) + sh * sh) / 0.0254", "pol")])

# ------------------------------------------------------------------ the curtain round a bed: a rail hung from the ceiling, a net above, a pleated cloth
WAVE = [-0.5, -0.36, -0.14, 0.14, 0.36, 0.5]
wavy = [[f"sw_ * {a}", round((0.017 if k in (1, 2) else -0.017 if k in (3, 4) else 0) - 0.0012, 4)] for k, a in enumerate(WAVE)] + [[f"sw_ * {a}", round((0.017 if k in (1, 2) else -0.017 if k in (3, 4) else 0) + 0.0012, 4)] for k, a in reversed(list(enumerate(WAVE)))]
SIDES_ = "top bottom left right"


def strips(count, sw, x, id=None):
    """Pleats of a hospital curtain along x at z = 0: cloth, the net that lets the ceiling's sprinkler through, a hem, a hook to each."""
    k = dict(let=dict(sw_=sw), count=count, **({"moves": id} if id else {}))
    out = [upright(wavy, "ch - 0.5", [x, "low", 0], "cloth", MID, **k), upright(wavy, 0.05, [x, "low + ch - 0.06", 0], "cloth", NEAR, **k), box(sw, 0.05, 0.01, [x, "low + ch - 0.06", 0], "cloth", [1, 1], hide=SIDES_, **k), box(sw, 0.44, 0.002, [x, "low + ch - 0.5", 0], "screen_mesh", MID, hide=SIDES_, **k), cyl(0.004, 0.03, [x, "low + ch - 0.012", 0], "plastic_white", NEAR, **k)]
    if id:
        return out + [box(sw, "ch - 0.5", 0.01, [x, "low", 0], "cloth", FAR, hide=SIDES_, **k), box(sw, 0.44, 0.004, [x, "low + ch - 0.5", 0], "screen_mesh", FAR, hide=SIDES_, **k)]
    return out + [box("d - 0.11", "ch - 0.5", 0.01, [0, "low", 0], "cloth", FAR), box("d - 0.11", 0.44, 0.004, [0, "low + ch - 0.5", 0], "screen_mesh", FAR), box("d - 0.11", 0.05, 0.01, [0, "low + ch - 0.06", 0], "cloth", FAR)]


def leaf_moves(side, id):
    return dict(id=id, name=two(*{-1: ("Cortina esquerda", "Left curtain"), 1: ("Cortina direita", "Right curtain")}[side]), kind="fold", axis=[0, 1, 0], each="nf", at=[f"{side} * (w / 2 - 0.02 - sf * i)", 0, "zf"], width=f"{-side} * sf", open=-80 * side, seconds=1.8)


zf_ = lambda parts: [{**p, "at": [p["at"][0], p["at"][1], "zf"]} for p in flat_list(parts)]
privacy_curtain = recipe("privacy_curtain", "Cubicle curtain", M + "bed curtain on a ceiling track: 2.10 to 2.60 m at the front by 2.00 to 2.40 m at the side, hem at 30-40 cm above the floor, 45 to 50 cm of mesh at the top for the sprinkler, track of 28 mm hung at 2.20-2.40 m", ["w", "h", "form == 0 ? 0.12 : d"],
    [W(2.4, 1.2, 4), length("d", "Lateral", "Side", 2.2, 0.8, 3.2, "z", when="form > 0"), H(2.3, 2.0, 2.9, "Altura da cortina com o trilho", "Height with the rail"), length("low", "Vão embaixo", "Gap below", 0.3, 0.05, 0.6), choice("form", "Trilho", "Rail", "bay", ("line", "Reto", "Straight"), ("ell", "Em L", "L-shaped"), ("bay", "Em U", "U-shaped")), CLOTH("cloth_sage_light", "Tecido", "Cloth"), METAL("alu_white", "Trilho", "Rail")],
    [zf_(strips("nf", "sf", "-w / 2 + 0.02 + sf * (i + 0.5)", "left")), zf_(strips("nf", "sf", "w / 2 - 0.02 - sf * (i + 0.5)", "right")), [on("form > 0", yaw(strips("ns", "ss", "(i - (ns - 1) / 2) * ss"), "-w / 2 + 0.02", "0.0", "90")), on("form == 2", yaw(strips("ns", "ss", "(i - (ns - 1) / 2) * ss"), "w / 2 - 0.02", "0.0", "90"))],
     # rail and its stays up to the ceiling
     box("w - 0.04", 0.028, 0.02, [0, "h - 0.058", "zf"], "metal", ALL, round=0.003), box("w - 0.05", 0.004, 0.006, [0, "h - 0.0612", "zf"], "shadow_gap", NEAR), on("form > 0", [box(0.02, 0.028, "d - 0.05", [f"{sg} * (w / 2 - 0.02)", "h - 0.058", 0], "metal", ALL, count="form", round=0.003), cyl(0.014, 0.03, [f"{sg} * (w / 2 - 0.02)", "h - 0.059", "zf"], "metal", NEAR, count="form")]),
     cyl(0.006, 0.026, ["-w / 2 + 0.12 + (w - 0.24) * i / (nh - 1)", "h - 0.0305", "zf"], "metal", NEAR, count="nh"), box(0.05, 0.006, 0.05, ["-w / 2 + 0.12 + (w - 0.24) * i / (nh - 1)", "h - 0.006", "zf"], "metal", NEAR, count="nh"), on("form > 0", [cyl(0.006, 0.026, ["(i < 3 ? -1 : 1) * (w / 2 - 0.02)", "h - 0.0305", "(i % 3 - 1) * (d / 2 - 0.15)"], "metal", NEAR, count="form * 3"), box(0.05, 0.006, 0.05, ["(i < 3 ? -1 : 1) * (w / 2 - 0.02)", "h - 0.006", "(i % 3 - 1) * (d / 2 - 0.15)"], "metal", MID, count="form * 3")])],
    dict(ch="h - low - 0.075", zf="form == 0 ? 0 : d / 2 - 0.05", nf="2 * max(1, round((w / 2 - 0.02) / 0.4))", sf="(w / 2 - 0.02) / nf", ns="max(3, round((d - 0.11) / 0.21))", ss="(d - 0.11) / ns", nh="max(2, ceil((w - 0.2) / 1.2) + 1)"), rest="ceiling", over=0.03, loose=True,
    moving=[leaf_moves(-1, "left"), leaf_moves(1, "right")], anchors=[anchor("pull", "hand", [0, 1.1, "zf + 0.05"], 180)], facts=[fact("cloth", "Tecido", "Cloth", "round(2 * (w + (form == 0 ? 0 : form * d)) * ch)", "m²")])

if __name__ == "__main__":
    save(ward_bed, icu_bed, exam_couch, stretcher, operating_table, surgical_light, bedside_cabinet, iv_stand, patient_monitor, privacy_curtain)
