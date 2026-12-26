"""city.rides, the giant pendulum: a ring of seats facing outwards on a long arm that swings far past the level between four legs, turning as it goes.
Drawn after photographs of the big "frisbee" rides. Usage: python tools/families/ride_giant_pendulum.py"""
import math

from lib import *
from parts import on
from ride_roller_coaster import M, PAINT, booth, co, lamps_name, lit, pipe, plain_name, polygon, post, r4, rod, si, slim, swept, two_

solid = lambda points, at, m, lv=NEAR, **k: lathe([[a, b] for a, b in points], at, m, lv, **k)
square = lambda x0, x1, y0, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]  # a closed outline for a lathe: a ring of square section
moved = lambda id, *parts: [{**p, "moves": id} for p in flat_list(list(parts))]
star = lambda r, inner, tips, first=90: [[f"{r} * {r4((1 if q % 2 == 0 else inner) * co(first + q * 180 / tips))}", f"{r} * {r4((1 if q % 2 == 0 else inner) * si(first + q * 180 / tips))}"] for q in range(2 * tips)]
circle = lambda r, n, first=0: [[f"{r} * {r4(co(first + q * 360 / n))}", f"{r} * {r4(si(first + q * 360 / n))}"] for q in range(n)]


def around(many, a, r, parts, more=None):
    """Parts drawn once at a place of their own and set `many` times round the upright axis: there x runs along the circle and z outwards. The place is
    k, `a` its angle from the front, `r` its radius; j tells the copies of one part."""
    out = []
    for p in flat_list(parts):
        q, n, own = dict(p), p.get("count", 1), {l["id"]: l["is"] for l in p.get("let", [])}
        x, h, z = p["at"]
        tx, ty, tz = p.get("turn", [0, 0, 0])
        assert tz == 0, "a part that rolls cannot be set round a circle"
        far = f"({r} + {z})" if z else f"({r})"
        q["at"] = [f"{far} * sin(a) + ({x}) * cos(a)" if x else f"{far} * sin(a)", h, f"{far} * cos(a) - ({x}) * sin(a)" if x else f"{far} * cos(a)"]
        q["turn"] = [tx, f"a + ({ty})" if ty else "a", 0]
        q["let"] = lets(**(dict(k="i") if n == 1 else dict(k=f"floor(i / {n})", j=f"i % {n}")), **(more or {}), a=a, **own)
        q["count"] = many if n == 1 else f"{many} * {n}"
        out.append(q)
    return out


# ------------------------------------------------------------------ the four legs
CUT = 0.72  # where the lower colour begins, down the leg
LEG = dict(sx=two_, sz="i % 4 < 2 ? 1 : -1")  # which of the four: left or right, front or back


def down(t, d=0, sx="sx", sz="sz"):
    """A point on a leg's middle line: t of the way down, and d metres further."""
    t = f"({r4(t)} + {d} / ll)" if d and not isinstance(t, str) else t if isinstance(t, str) else r4(t)
    return [f"{sx} * lerp(1.15, xb, {t})", f"lerp(h - 1.3, 0.55, {t})", f"{sz} * lerp(zh, zb, {t})"]


def legs():
    """Each a fat tube in three lengths, flanged and bolted, on a flared foot; two rows of lamps on the side that looks away from the ride."""
    ring_ = lambda r, a, b, m, lv, n: swept(circle(f"({r})", n), [a, b], [0, 0, 0], m, lv, count=4, let=LEG)
    out = []
    for a, b, m in ((0, CUT, "metal"), (CUT, 1, "low")):
        out += [ring_("rl", down(a), down(b), m, NEAR, 22), ring_("rl * 1.04", down(a), down(b), m, [1, 1], 10), ring_("rl * 1.1", down(a), down(b), m, FAR, 5)]
    for t in (0.36, CUT):
        out += [ring_("rl + 0.11", down(t, -0.07), down(t, 0.07), "metal", MID, 22), ring_("rl + 0.13", down(t, -0.012), down(t, 0.012), "graphite", NEAR, 22), rod(0.026, [down(t, -0.13), down(t, 0.13)], ["(rl + 0.07) * cos(b * 30)", 0, "(rl + 0.07) * sin(b * 30)"], "steel", NEAR, count=40, let=dict(b="floor(i / 4) * 1.2", **LEG))]
    out += [ring_("rl + 0.03", down(CUT, 0.07), down(CUT, 0.5), "pb", NEAR, 22), ring_("rl + 0.04", down(1, -0.75), down(1, -0.55), "pb", NEAR, 22)]
    x, z = "sx * xb", "sz * zb"
    out += [solid([("rl + 0.42", 0.5), ("rl + 0.3", 0.56), ("rl + 0.1", 0.95), ("rl + 0.02", 1.3)], [x, 0, z], "low", MID, count=4, let=LEG), prism(0.06, circle("(rl + 0.55)", 16), [x, 0.49, z], "steel", MID, turn=[-90, 0, 0], count=4, let=LEG), box("2 * rl + 1.5", 0.46, "2 * rl + 1.5", [x, 0, z], "concrete_fair", ALL, round=0.03, count=4, let=LEG), prism(0.1, polygon(0.045, 6), [f"{x} + (rl + 0.47) * cos(b * 30 + 15)", 0.57, f"{z} + (rl + 0.47) * sin(b * 30 + 15)"], "graphite", NEAR, turn=[-90, 0, 0], count=32, let=dict(b="floor(i / 4) * 1.5", **LEG))]
    # lamps: two rows, a third of the way round to each side of the face one sees
    face = lambda y: [f"g * ((rl + {r4(y[0])}) * cos(v) - {r4(y[1])} * sin(v))", f"g * ((rl + {r4(y[0])}) * sin(v) + {r4(y[1])} * cos(v))"]
    out.append(swept([face(q) for q in lit([0.03, -0.06], [0.03, 0.06])], [down(0.05), down(0.985)], [0, 0, 0], "bulbs_warm", MID, fit=True, when="lit", count=8, let=dict(**LEG, g="sx * sz", v="i < 4 ? -30 : 30")))
    # a ladder with hoops up the right leg at the back, ending at the platform
    at = lambda t, dx, out_: (lambda p: [f"{p[0]} + ({dx})" if dx else p[0], f"{p[1]} + {r4(out_ * 0.4)}", f"{p[2]} - rl - {r4(out_)}"])(down(t, 0, "1", "-1"))
    return out + [pipe(0.024, [at("0.03", "side * 0.21", 0.2), at("0.93", "side * 0.21", 0.2)], [0, 0, 0], "guard", MID, 6, count=2, let=dict(side=two_)), rod(0.016, [at(f"(t + {q} * e)", x, 0.2) for q in range(4) for x in ((-0.21, 0.21) if q % 2 == 0 else (0.21, -0.21))], [0, 0, 0], "guard", NEAR, count="rungs", let=dict(e="0.88 / (4 * rungs)", t="0.04 + 4 * e * i")),
                  pipe(0.014, [at("t", x, d) for x, d in ((-0.21, 0.2), (-0.36, 0.5), (-0.24, 0.82), (0, 0.92), (0.24, 0.82), (0.36, 0.5), (0.21, 0.2))], [0, 0, 0], "guard", NEAR, 5, count="hoops", let=dict(t="0.09 + 0.72 * i / (hoops - 1)")), *[rod(0.012, [at("0.09", x, d), at("0.81", x, d)], [0, 0, 0], "guard", NEAR) for x, d in ((-0.36, 0.5), (0, 0.92), (0.36, 0.5))], rod(0.02, [at("t", 0, 0.2), at("t", 0, -0.05)], [0, 0, 0], "guard", NEAR, count=6, let=dict(t="0.06 + 0.17 * i"))]


# ------------------------------------------------------------------ the head: housings, drum, drive, platform, sunburst
HOUSE = [*[(1.2 * co(a), 1.2 * si(a)) for a in range(-10, 191, 15)], (-1.95, -1.35), (-1.3, -2.05), (-0.75, -1.35), (0.75, -1.35), (1.3, -2.05), (1.95, -1.35)]


def housings():
    """At each end of the axle a housing sits on its two legs, with a bolted cover, a ring that the drum turns against, and coloured cheeks."""
    s = "(i % 2 == 0 ? -1 : 1)"
    return [prism(0.9, [[r4(a), r4(b)] for a, b in HOUSE], [0, "h", f"{s} * zh"], "metal", ALL, round=0.03, count=2), solid(square(0.9, 1.32, -0.09, 0.09), [0, "h", f"{s} * (zh - 0.42)"], "metal", MID, turn=[90, 0, 0], count=2), prism(0.2, polygon(1.0, 30), [0, "h", f"{s} * (zh + 0.5)"], "steel", MID, round=0.03, count=2), prism(0.26, polygon(0.5, 20), [0, "h", f"{s} * (zh + 0.6)"], "metal", NEAR, round=0.02, count=2),
            prism(0.06, [[1.7, -1.45], [0.95, -0.4], [0.72, -1.45], [1.15, -2.0]], [0, "h", f"{s} * (zh + 0.475)"], "pb", NEAR, count=2), prism(0.06, [[-1.7, -1.45], [-1.15, -2.0], [-0.72, -1.45], [-0.95, -0.4]], [0, "h", f"{s} * (zh + 0.475)"], "pb", NEAR, count=2), prism(0.12, polygon(0.045, 6), ["0.8 * cos(floor(i / 2) * 30)", "h + 0.8 * sin(floor(i / 2) * 30)", f"{s} * (zh + 0.62)"], "graphite", NEAR, count=24)]


def drive():
    """What turns with the axle: the drum the arm hangs on, a toothed wheel behind; and what turns it: four gear motors on the housing."""
    back = "0 - zh - 0.92"
    teeth = [[1.62 * co(q * 2.5) if q % 4 in (1, 2) else 1.48 * co(q * 2.5), 1.62 * si(q * 2.5) if q % 4 in (1, 2) else 1.48 * si(q * 2.5)] for q in range(144)]
    windows = [[[0.95 * co(q * 60 + 30) + 0.24 * co(a), 0.95 * si(q * 60 + 30) + 0.24 * si(a)] for a in range(0, 360, 30)] for q in range(6)]
    drum = [("rd - 0.12", "0.42 - zh"), ("rd", "0.42 - zh"), ("rd", "0.54 - zh"), ("rd - 0.1", "0.56 - zh"), ("rd - 0.1", "zh - 0.56"), ("rd", "zh - 0.54"), ("rd", "zh - 0.42"), ("rd - 0.12", "zh - 0.42")]
    out = moved("swing", solid(drum, [0, "h", 0], "arm", ALL, turn=[90, 0, 0]), prism(0.05, polygon(0.04, 6), ["(rd - 0.05) * cos(i * 18)", "h + (rd - 0.05) * sin(i * 18)", "zh - 0.58"], "graphite", NEAR, count=20), solid(square("rd - 0.09", "rd - 0.03", -0.08, 0.08), [0, "h", "(i == 0 ? -0.72 : 0.72) * (zh - 0.6)"], "pb", NEAR, count=2, turn=[90, 0, 0]),
                prism(0.2, teeth, [0, "h", back], "graphite", NEAR, holes=windows), prism(0.2, polygon(1.55, 16), [0, "h", back], "graphite", FROM_MID), prism(0.5, polygon(0.5, 20), [0, "h", back], "steel", MID), prism(0.55, polygon(0.045, 6), ["0.36 * cos(i * 45)", "h + 0.36 * sin(i * 45)", back], "graphite", NEAR, count=8))
    four = dict(a="i % 4 == 0 ? 38 : i % 4 == 1 ? 142 : i % 4 == 2 ? -14 : 194", x="1.95 * cos(a)", y="h + 1.95 * sin(a)")
    unit = lambda deep, r, n, off, m, lv, **k: prism(deep, polygon(r, n), ["x", "y", f"{back} - {off}"], m, lv, count=4, let=four, **k)
    out += [solid(square(1.76, 2.36, -0.05, 0.05), [0, "h", f"{back} - 0.22"], "metal", MID, turn=[90, 0, 0]), bar(0.09, [["1.05 * cos(a)", "h + 1.05 * sin(a)", "0 - zh - 0.3"], ["1.92 * cos(a)", "h + 1.92 * sin(a)", "0 - zh - 0.52"], ["1.92 * cos(a)", "h + 1.92 * sin(a)", f"{back} - 0.2"]], [0, 0, 0], "metal", MID, count=3, let=dict(a="65 + 25 * i")), box(0.24, 0.6, 0.2, [f"{two_} * 1.45", "h - 1.9", f"{back} - 0.22"], "metal", MID, count=2)]
    return out + [unit(0.24, 0.36, 16, 0, "steel", MID), unit(0.5, 0.34, 14, 0.42, "low", MID, round=0.03), unit(0.85, 0.27, 18, 1.1, "low", MID, round=0.03), unit(0.16, 0.29, 18, 1.58, "graphite", NEAR, round=0.03), box(0.05, 0.05, 0.75, ["x + 0.28 * cos(f * 45 + 20)", "y + 0.28 * sin(f * 45 + 20) - 0.025", f"{back} - 1.1"], "low", NEAR, count=32, let=dict(**four, f="floor(i / 4)")), box(0.24, 0.2, 0.3, ["x", "y + 0.24", f"{back} - 1.05"], "graphite", NEAR, round=0.02, count=4, let=four)]


def platform():
    """The service platform behind, on brackets, with its rails, its cabinet and two floodlights."""
    y, z0, z1 = "h - 1.95", "0 - zh - 0.4", "0 - zh - 3.1"
    return [box(5.4, 0.07, 2.7, [0, y, "0 - zh - 1.75"], "steel_tread", ALL), box(5.5, 0.18, 0.1, [0, f"{y} - 0.12", z1], "metal", MID), box(0.1, 0.18, 2.7, [f"{two_} * 2.7", f"{y} - 0.12", "0 - zh - 1.75"], "metal", MID, count=2), bar(0.09, [["sx * 2.2", f"{y} - 0.05", "0 - zh - 2.9"], down("(2.6 / ll)", 0, "sx", "-1")], [0, 0, 0], "metal", MID, count=2, let=dict(sx=two_)),
            pipe(0.028, [[-2.66, y, z0], [-2.66, y, z1], [2.66, y, z1], [2.66, y, z0]], [0, "0.6 + 0.52 * i", 0], "guard", MID, 7, count=2), box(0.05, 1.1, 0.05, ["(i - 3) * 0.887", y, z1], "guard", NEAR, count=7), box(0.05, 1.1, 0.05, [f"{two_} * 2.66", y, f"{z0} - 1.3 * floor(i / 2)"], "guard", NEAR, count=4), box(5.36, 0.14, 0.02, [0, f"{y} + 0.07", f"{z1} + 0.03"], "guard", NEAR), box(0.7, 1.3, 0.4, [-2.1, f"{y} + 0.07", f"{z1} + 0.35"], "machine_grey", NEAR, round=0.02),
            box(0.36, 0.26, 0.2, [f"{two_} * 2.4", f"{y} + 1.2", f"{z1} - 0.05"], "graphite", NEAR, count=2, turn=[-35, 0, 0]), box(0.3, 0.2, 0.02, [f"{two_} * 2.4", f"{y} + 1.17", f"{z1} - 0.15"], "lamp_cool", NEAR, count=2, turn=[-35, 0, 0], when="lit")]


def sunburst():
    """The disc at the front end of the axle: rays, a rim and an inner ring of lamps, a star. It turns with the arm."""
    z = "zh + 0.98"
    ray = lambda wide, r0, r1: [[f"rs * {r4(r0 * co(-wide))}", f"rs * {r4(r0 * si(-wide))}"], [f"rs * {r4(r1 * co(-wide))}", f"rs * {r4(r1 * si(-wide))}"], [f"rs * {r4(r1 * 1.006)}", 0], [f"rs * {r4(r1 * co(wide))}", f"rs * {r4(r1 * si(wide))}"], [f"rs * {r4(r0 * co(wide))}", f"rs * {r4(r0 * si(wide))}"]]
    rim = lambda r, m, front, lv: swept(lit([0.06, front], [-0.06, front]), [[a, b, 0] for a, b in circle(f"rs * {r}", 48)] + [[f"rs * {r}", 0, 0]], [0, "h", z], m, lv, fit=True, when="lit")
    return moved("swing", prism(0.5, polygon(0.8, 20), [0, "h", "zh + 0.72"], "arm", MID), prism(0.14, circle("rs", 40), [0, "h", z], "pb", ALL, round=0.02), prism(0.05, ray(9, 0.38, 0.86), [0, "h", f"{z} + 0.075"], ["pa", "enamel_cream"], MID, count=20, pick="i", turn=[0, 0, "i * 18"]), prism(0.05, ray(2.2, 0.45, 0.8), [0, "h", f"{z} + 0.09"], ["enamel_cream", "pa"], NEAR, count=20, pick="i", turn=[0, 0, "i * 18"]),
                 prism(0.08, circle("rs * 0.41", 30), [0, "h", f"{z} + 0.09"], "metal", MID), prism(0.05, star("rs * 0.36", 0.45, 5), [0, "h", f"{z} + 0.135"], "bulbs_warm", MID, fit=True), rim(0.93, "bulbs_red", 0.11, MID), rim(0.41, "bulbs_white", 0.15, NEAR))


# ------------------------------------------------------------------ the arm
def arm():
    """A box girder in two bolted lengths, half as wide at its foot, with corner plates, rows of lamps down its edges and stars down its face."""
    ends = ((0, "yh", 0.42, 0.4), (1, "ym", "wm", "wn"), (2, "h - rd * 0.6", 0.78, "wt"))  # height, half its width across and along the axle
    out = []
    for (_, y0, x0, z0), (_, y1, x1, z1), m in ((ends[1], ends[2], "arm"), (ends[0], ends[1], "arm_low")):
        out += [box(f"2 * {x1}", f"{y1} - {y0}", f"2 * {z1}", [0, y0, 0], m, FAR, taper=f"{x0} / {x1}", hide="top bottom"), sheet(0.04, [[f"{two_} * ({x0} - 0.03)", y0, f"0 - {z0}"], [f"{two_} * ({x0} - 0.03)", y0, z0], [f"{two_} * ({x1} - 0.03)", y1, z1], [f"{two_} * ({x1} - 0.03)", y1, f"0 - {z1}"]], [0, 0, 0], m, MID, count=2),
                sheet(0.04, [[f"0 - {x0}", y0, f"{two_} * ({z0} - 0.05)"], [x0, y0, f"{two_} * ({z0} - 0.05)"], [x1, y1, f"{two_} * ({z1} - 0.05)"], [f"0 - {x1}", y1, f"{two_} * ({z1} - 0.05)"]], [0, 0, 0], m, MID, count=2), bar(0.05, [[f"sx * {x0}", y0, f"sz * {z0}"], [f"sx * {x1}", y1, f"sz * {z1}"]], [0, 0, 0], m, NEAR, count=4, let=LEG)]
    out += [box("2 * wm + 0.3", 0.12, "2 * wn + 0.3", [0, "ym - 0.06", 0], "arm_low", MID, round=0.015), prism(0.24, polygon(0.035, 6), ["(i % 5 - 2) / 2 * (wm + 0.07)", "ym", "(i < 5 ? -1 : 1) * (wn + 0.09)"], "graphite", NEAR, count=10, turn=[90, 0, 0]), prism(0.24, polygon(0.035, 6), ["(i < 4 ? -1 : 1) * (wm + 0.09)", "ym", "(i % 4 - 1.5) / 1.5 * wn"], "graphite", NEAR, count=8, turn=[90, 0, 0]),
            prism("2 * wt", [[f"(rd + 0.1) * {r4(co(q))}", f"(rd + 0.1) * {r4(si(q))}"] for q in range(200, 341, 14)], [0, "h", 0], "arm", MID)]  # its head grips the drum
    # lamps: down both edges of the front and of the back, the colour changing by lengths
    edge = dict(sx=two_, sz="i % 4 < 2 ? 1 : -1", q="floor(i / 4)", u="q / 6", w="(q + 1) / 6")
    spot = lambda t: [f"sx * (lerp(0.78, 0.42, {t}) - 0.13)", f"lerp(h - rd - 0.2, yh + 0.2, {t})", f"sz * (lerp(wt, 0.4, {t}) + 0.01)"]
    out.append(swept([[f"sz * {a}", f"sz * {b}"] for a, b in lit([0.06, 0.02], [-0.06, 0.02])], [spot("u"), spot("w")], [0, 0, 0], ["bulbs_red", "bulbs_warm", "bulbs_white", "bulbs_blue", "bulbs_green", "bulbs_warm"], MID, count=24, let=edge, pick="q", fit=True, when="lit"))
    out.append(prism(0.05, star("min(0.3, lerp(0.42, 0.24, u))", 0.45, 5), [0, "lerp(h - rd - 0.6, yh + 0.7, u)", f"{two_} * (lerp(wt, 0.4, u) - 0.01)"], "enamel_cream", MID, count=14, let=dict(u="floor(i / 2) / 6")))
    return moved("swing", out)


# ------------------------------------------------------------------ the gondola
SHELL = [(-0.2, 0.0), (0.4, 0.0), (0.5, 0.08), (0.48, 0.16), (0.1, 0.11), (-0.02, 0.2), (-0.09, 0.72), (-0.07, 0.98), (-0.1, 1.1), (-0.18, 1.14), (-0.25, 1.06), (-0.28, 0.6), (-0.26, 0.14)]
WING = [(-0.2, 0.06), (0.36, 0.06), (0.42, 0.2), (0.16, 0.26), (0.08, 0.4), (0.04, 0.74), (0.02, 0.9), (-0.16, 0.92), (-0.24, 0.6)]
CUSHION = [(0.02, 0.12), (0.4, 0.15), (0.45, 0.19), (0.38, 0.22), (0.1, 0.19), (0.03, 0.26), (-0.03, 0.7), (-0.07, 0.72)]
BARS = [(-0.13, 0.9), (-0.05, 1.05), (0.12, 1.06), (0.27, 0.92), (0.34, 0.68), (0.33, 0.42)]
PLACE, HUES, WHICH = "(k + 0.5) * 360 / ns", ["seat", "seat_b"], "floor((k + 0.01) * ng / ns)"


def seats():
    """One seat, drawn once, all round: a shell with its wings, cushions and head pads."""
    side = lambda points, wide, at, m, lv=NEAR, **k: prism(wide, [[a, b] for a, b in points], at, m, lv, turn=[0, -90, 0], **k)
    return around("ns", PLACE, "rb", [side(SHELL, 0.54, [0, "ys + 0.3", 0], HUES, MID, pick=WHICH, round=0.03), side(WING, 0.05, ["(j * 2 - 1) * 0.265", "ys + 0.3", 0], HUES, pick=WHICH, count=2), side(CUSHION, 0.4, [0, "ys + 0.3", 0], "leather_black"), prism(0.08, [[-0.2, 0], [0.2, 0], [0.22, 0.2], [0.18, 0.28], [0.08, 0.26], [0.06, 0.1], [-0.06, 0.1], [-0.08, 0.26], [-0.18, 0.28], [-0.22, 0.2]], [0, "ys + 1.13", -0.03], "leather_black", NEAR)])


def bars():
    """The restraint: a fat padded bar over each shoulder, joined over the belly by a pad with its buckle and strap."""
    side = lambda points, wide, at, m, lv=NEAR, **k: prism(wide, [[a, b] for a, b in points], at, m, lv, turn=[0, -90, 0], **k)
    path = [[-0.15, b, a] for a, b in BARS] + [[-0.09, 0.33, 0.33], [0.09, 0.33, 0.33]] + [[0.15, b, a] for a, b in BARS[::-1]]
    return moved("bars", around("ns", PLACE, "rb", [swept(polygon(0.058, 7), path, [0, "ys + 0.3", 0], "guard"), side([(0.2, 0.3), (0.34, 0.28), (0.4, 0.36), (0.4, 0.62), (0.34, 0.68), (0.27, 0.6), (0.24, 0.42)], 0.2, [0, "ys + 0.3", 0], "guard", round=0.02), side([(0.24, 0.35), (0.38, 0.35), (0.36, 0.9), (0.1, 1.12), (0.0, 1.08), (0.2, 0.85)], 0.36, [0, "ys + 0.3", 0], "guard", [1, 1])]))


def gondola():
    """The hub under the arm, and what turns on it: a star of six box spokes, the ring beam, the skirt with its lamps, the seats."""
    still = [solid([(0.6, "yh - 0.36"), (0.98, "yh - 0.36"), (0.98, "yh - 0.25"), (0.7, "yh + 0.12"), (0.3, "yh + 0.12")], [0, 0, 0], "arm_low", MID), box(0.42, 0.75, 0.5, [f"{two_} * 0.74", "yh + 0.05", 0], "star", MID, round=0.03, count=2), prism(0.5, polygon(0.17, 16), [f"{two_} * 0.74", "yh + 1.05", 0], "low", MID, turn=[-90, 0, 0], round=0.02, count=2), prism(0.1, polygon(0.1, 10), [f"{two_} * 0.74", "yh + 1.35", 0], "graphite", NEAR, turn=[-90, 0, 0], count=2)]
    out = [solid([(0, "ys - 0.08"), (0.8, "ys - 0.08"), (0.92, "ys + 0.02"), (0.92, "yh - 0.54"), (1.08, "yh - 0.52"), (1.08, "yh - 0.37"), (0.7, "yh - 0.37")], [0, 0, 0], "star", ALL), prism(0.05, polygon(0.035, 6), ["1.03 * cos(i * 18)", "yh - 0.345", "1.03 * sin(i * 18)"], "graphite", NEAR, turn=[-90, 0, 0], count=20),
           prism(0.04, polygon(0.72, 28), [0, "ys - 0.1", 0], "graphite", MID, turn=[-90, 0, 0]), prism(0.03, star("0.62", 0.45, 6), [0, "ys - 0.13", 0], "bulbs_warm", MID, turn=[90, 0, 0], fit=True)]
    # spokes: broad and deep at the hub, slim at the ring; one colour above and below, the other at the sides, lamps along the top
    z0, z1, y0, y1, y2, y3 = 0.8, "rn + 0.05", "yh - 0.5", "ys + 0.05", "ys + 0.44", "ys + 0.1"  # hub top, hub foot, ring top, ring foot
    s = "(j * 2 - 1)"
    out += around(6, "k * 60 + 30", "0", [sheet(0.035, [[-0.46, y0, z0], [0.46, y0, z0], [0.17, y2, z1], [-0.17, y2, z1]], [0, 0, 0], "star", ALL), sheet(0.035, [[-0.46, y1, z0], [-0.17, y3, z1], [0.17, y3, z1], [0.46, y1, z0]], [0, 0, 0], "star", MID), sheet(0.03, [[f"{s} * 0.4", y1, z0], [f"{s} * 0.4", y0, z0], [f"{s} * 0.13", y2, z1], [f"{s} * 0.13", y3, z1]], [0, 0, 0], "arm", ALL, count=2),
                                          swept(lit([0.06, 0.03], [-0.06, 0.03]), [[f"{s} * 0.33", f"{y0} + 0.01", 1.15], [f"{s} * 0.1", f"{y2} + 0.02", "rn - 0.05"]], [0, 0, 0], "bulbs_warm", MID, fit=True, when="lit", count=2)])
    # the ring: a channel beam with ribs and a flat rim; the skirt in coloured lengths; lamps inside and out
    out += [solid(square("rn - 0.02", "rn + 0.28", "ys + 0.02", "ys + 0.42"), [0, 0, 0], "star", ALL), solid(square("rn - 0.07", "rb - 0.05", "ys + 0.42", "ys + 0.47"), [0, 0, 0], "star"), solid(square("rn - 0.07", "rn + 0.32", "ys - 0.03", "ys + 0.03"), [0, 0, 0], "star"), *around("4 * ng", "k * 90 / ng", "rn", [box(0.03, 0.38, 0.1, [0, "ys + 0.03", -0.06], "star", NEAR)]), solid([("rb - 0.02", "ys - 0.16"), ("rb - 0.02", "ys + 0.3")][::-1], [0, 0, 0], "star", MID)]
    skirt = [("rb - 0.02", "ys - 0.16"), ("rb + 0.24", "ys - 0.12"), ("rb + 0.42", "ys + 0.06"), ("rb + 0.46", "ys + 0.24"), ("rb + 0.4", "ys + 0.27"), ("rb + 0.1", "ys + 0.28")]
    out += [solid(line_, [0, 0, 0], ["pa", "pb"], lv, count="ng", pick="i", sweep="360 / ng", turn=[0, "i * 360 / ng - 90", 0]) for line_, lv in ((skirt, NEAR), ([skirt[0], skirt[2], skirt[4]], FROM_MID))]
    out += [solid([("rb + 0.415", "ys + 0.1"), ("rb + 0.475", "ys + 0.1"), ("rb + 0.475", "ys + 0.22")], [0, 0, 0], "bulbs_white", MID, fit=True, when="lit"), solid([("rb - 0.28", "ys + 0.4"), ("rb - 0.3", "ys + 1.35"), ("rb - 0.1", "ys + 1.35"), ("rb + 0.45", "ys + 0.45")][::-1], [0, 0, 0], "seat", FAR), solid([("rb + 0.1", "ys + 1.3"), ("rb + 0.35", "ys + 0.7"), ("rb + 0.3", "ys + 0.6")][::-1], [0, 0, 0], "guard", FAR)]
    return moved("swing", still) + moved("spin", out, seats()) + bars()


# ------------------------------------------------------------------ the floor
def deck():
    """The deck on its striped skirt, and in it the round floor that goes down before the swing, on six rams."""
    outline = [["0 - px", "0 - pz"], ["px", "0 - pz"], ["px", "pz"], ["0 - px", "pz"]]
    # each ram slides down into a sleeve sunk in the ground: a hole in the slab, a collar round it
    hole = lambda k, r: [[f"rf * {r4(0.7 * co(k * 60 + 30))} + {r4(r * co(q * 30))}", f"rf * {r4(0.7 * si(k * 60 + 30))} + {r4(r * si(q * 30))}"] for q in range(12)]
    ram = lambda r, y, long, m, **k: prism(long, polygon(r, 12), ["rf * 0.7 * cos(i * 60 + 30)", f"{y} + ({long}) / 2", "rf * 0.7 * sin(i * 60 + 30)"], m, NEAR, turn=[-90, 0, 0], count=6, **k)
    out = [prism(0.07, outline, [0, "dk - 0.035", 0], "steel_tread", ALL, holes=[circle("(rf + 0.03)", 48)], turn=[-90, 0, 0]), prism(0.03, outline, [0, 0.015, 0], "asphalt", NEAR, holes=[hole(k, 0.085) for k in range(6)], turn=[-90, 0, 0]), box("2 * px", 0.03, "2 * pz", [0, 0, 0], "asphalt", FROM_MID, hide="bottom"), solid(square("rf + 0.03", "rf + 0.12", "dk", "dk + 0.012"), [0, 0, 0], "safety_yellow", MID), solid([("rf + 0.11", 0.03), ("rf + 0.11", "dk - 0.07")][::-1], [0, 0, 0], "graphite", MID), ram(0.14, 0.03, "0.14", "enamel_blue", holes=[polygon(0.085, 12)])]
    out += [prism(0.008, [[-0.75, 0], [0.75, 0], [0.75, "pz - rf - 1.5"], [1.3, "pz - rf - 1.5"], [0, "pz - rf - 0.45"], [-1.3, "pz - rf - 1.5"], [-0.75, "pz - rf - 1.5"]], ["i == 0 ? xi - 0.9 : xo + 2.2", "dk + 0.004", "pz - 0.5"], ["enamel_green", "enamel_red"], MID, turn=[-90, "i == 0 ? 22 : -26", 0], count=2, pick="i")]
    out += moved("floor", prism(0.07, circle("rf", 48), [0, "dk - 0.035", 0], "steel_tread", ALL, turn=[-90, 0, 0]), solid(square("rf - 0.12", "rf - 0.005", "dk + 0.001", "dk + 0.007"), [0, 0, 0], "safety_yellow", MID), solid([("rf - 0.04", "dk - 0.2"), ("rf - 0.04", "dk - 0.07")], [0, 0, 0], "safety_yellow", MID), solid(square("ro + 0.05", "ro + 0.13", "dk + 0.001", "dk + 0.006"), [0, 0, 0], "enamel_cream"),
                 prism(0.008, star("(rn - 0.3)", 0.5, 6), [0, "dk + 0.003", 0], "pa", MID, turn=[-90, 0, 0]), prism(0.008, star("rn * 0.55", 0.5, 6, 60), [0, "dk + 0.008", 0], "pb", MID, turn=[-90, 0, 0]), box(0.16, 0.1, "1.6 * rf", [f"{two_} * rf * 0.45", "dk - 0.17", 0], "graphite", NEAR, count=2), ram(0.055, 0.1, "dk - 0.17", "steel_brushed"))
    # the skirt in striped panels, a row of lamps under the edge, feet
    hues, up_ = ["metal", "enamel_cream", "pb"], "0.05 + (dk - 0.1) / 3 * floor(i / 2)"
    out += [box("2 * px", "(dk - 0.1) / 3", 0.05, [0, up_, f"{two_} * (pz - 0.03)"], hues, MID, count=6, pick="floor(i / 2)"), box(0.05, "(dk - 0.1) / 3", "2 * pz - 0.12", [f"{two_} * (px - 0.03)", up_, 0], hues, MID, count=6, pick="floor(i / 2)"), box(0.12, "dk - 0.16", 0.02, ["floor(i / 2) / nx * 2 * px - px", 0.03, f"{two_} * (pz + 0.005)"], "graphite", NEAR, count="2 * nx + 2"),
            box("2 * px", 0.12, 0.03, [0, "dk - 0.14", f"{two_} * (pz + 0.01)"], "bulbs_warm", MID, fit=True, when="lit", count=2), box(0.03, 0.12, "2 * pz", [f"{two_} * (px + 0.01)", "dk - 0.14", 0], "bulbs_warm", MID, fit=True, when="lit", count=2), box(0.34, 0.05, 0.34, ["floor(i / 2) / nx * 2 * px - px", 0, f"{two_} * (pz - 0.12)"], "graphite", NEAR, count="2 * nx + 2")]
    return out + [box("2 * px - 0.1", "dk - 0.07", "2 * pz - 0.1", [0, 0, 0], "metal", FAR, hide="top bottom")]


def rails(axis, a, b, other, bays):
    """A railing on the deck's edge: posts, a rounded rail, pickets between two bars."""
    long, spot = f"({b} - ({a}))", (lambda t, y: [t, y, other]) if axis == "x" else (lambda t, y: [other, y, t])
    size = lambda l, t, h: (l, h, t) if axis == "x" else (t, h, l)
    mid = f"({a} + {b}) / 2"
    return [box(0.07, 1.16, 0.07, spot(f"{a} + {long} * i / ({bays})", "dk"), "enamel_cream", MID, count=f"{bays} + 1"), box(*size(long, 0.08, 0.06), spot(mid, "dk + 1.1"), "pb", MID, round=0.012), box(*size(long, 0.035, 0.035), spot(mid, "i == 0 ? dk + 0.12 : dk + 0.96"), "enamel_cream", MID, count=2),
            swept(polygon(0.016, 3), [(lambda p: p if axis == "x" else p[::-1])([f"{long} / ({bays}) * {r4((q + 0.5) / 11)}", y, 0]) for q in range(11) for y in ((0.13, 0.97) if q % 2 == 0 else (0.97, 0.13))], spot(f"{a} + {long} * i / ({bays})", "dk"), "enamel_cream", NEAR, count=bays)]


def yard():
    """The railing round the deck with its way in and its way out, both with gates and stairs, the booth, the lamps on their masts."""
    z, left, right = "pz - 0.08", "0.08 - px", "px - 0.08"
    out = [rails("x", left, "xo - 0.95", z, "max(1, round((px + xo) / 2.5))"), rails("x", "xo + 0.95", "xi - 0.95", z, "max(1, round((xi - xo) / 2.5))"), rails("x", "xi + 0.95", right, z, "max(1, round((px - xi) / 2.5))"), rails("x", left, right, "0.08 - pz", "nx"), rails("z", "0.08 - pz", "pz - 0.08", f"{left}", "nz"), rails("z", "0.08 - pz", "pz - 0.08", f"{right}", "nz")]
    gate = dict(x="(i % 2 == 0 ? xi : xo)")  # the way in and the way out are one gate drawn twice
    both, four = dict(count=2, let=gate), dict(count=4, let=dict(**gate, s="(i < 2 ? -1 : 1)"))
    tread = dict(**gate, e="floor(i / 2)")
    out += [box(0.12, 2.75, 0.12, ["x + s * 0.95", "dk", z], "pb", MID, round=0.01, **four), box(2.1, 0.5, 0.1, ["x", "dk + 2.3", z], ["enamel_green", "enamel_red"], MID, round=0.03, **both), box(2.0, 0.12, 0.05, ["x", "dk + 2.82", z], "bulbs_warm", MID, fit=True, when="lit", **both), plain_name("ENTER", 0.28, "xi", "dk + 2.42", f"{z} + 0.06", "enamel_cream"), plain_name("EXIT", 0.28, "xo", "dk + 2.42", f"{z} + 0.06", "enamel_cream"),
            box(1.72, 0.045, 0.32, ["x", "dk * (1 - (e + 1) / 7) - 0.045", "pz + 0.3 * (e + 0.5)"], "steel_tread", MID, count=12, let=tread), box(1.72, 0.047, 0.03, ["x", "dk * (1 - (e + 1) / 7) - 0.045", "pz + 0.3 * (e + 1) + 0.002"], "safety_yellow", NEAR, count=12, let=tread), sheet(0.05, [[0, "dk - 0.02", 0], [0, "dk - 0.34", 0], [0, 0.0, 1.62], [0, "dk / 7 + 0.04", 1.95]], ["x + s * 0.89", 0, "pz"], "pa", MID, **four),
            pipe(0.026, [[0, "dk", 0.02], [0, "dk + 1.0", 0.02], [0, 1.1, 1.85], [0, 0.03, 1.85]], ["x + s * 0.89", 0, "pz"], "enamel_cream", MID, 8, **four), pipe(0.018, [[0, "dk + 0.5", 0.02], [0, 0.6, 1.85]], ["x + s * 0.89", 0, "pz"], "enamel_cream", NEAR, 6, **four)]
    leaf = dict(x="(i % 4 < 2 ? xi : xo)", s=two_)
    out += moved("gates", box(0.84, 0.05, 0.04, ["x + s * 0.44", "i < 4 ? dk + 0.12 : dk + 1.05", z], "enamel_cream", MID, count=4, let=dict(x="(i < 2 ? xi : xo)", s=two_, g="0")), box(0.84, 0.05, 0.04, ["x + s * 0.44", "dk + 1.05", z], "enamel_cream", MID, count=4, let=leaf), box(0.84, 0.5, 0.04, ["x + s * 0.44", "dk + 0.36", z], ["enamel_green", "enamel_green", "enamel_red", "enamel_red"], MID, count=4, let=leaf, pick="i"), box(0.04, 0.95, 0.04, ["x + s * (i % 2 == 0 ? 0.04 : 0.84)", "dk + 0.13", z], "enamel_cream", NEAR, count=8, let=dict(x="(i < 4 ? xi : xo)", s="(floor(i / 2) % 2 == 0 ? -1 : 1)")))
    # the booth looks at the ride: the one the coaster has, turned about
    turned_ = lambda p: {**p, "turn": [p.get("turn", [0, 0, 0])[0], f"180 + ({p.get('turn', [0, 0, 0])[1]})", 0], "at": [f"2 * xk - ({p['at'][0]})", p["at"][1], f"2 * (pz - 1.25) - ({p['at'][2]})"]}
    out += [turned_(p) for p in booth("xk", "dk", "pz - 1.25")]
    mast, lamp = dict(x=f"{two_} * (px - 0.3)", z="(i % 4 < 2 ? 1 : -1) * (pz - 0.3)"), dict(x=f"{two_} * (px - 0.3) + (i < 4 ? -0.26 : 0.26)", s="(i % 4 < 2 ? 1 : -1)")
    return out + [prism(4.6, polygon(0.06, 10), ["x", "dk + 2.3", "z"], "enamel_cream", MID, turn=[-90, 0, 0], count=4, let=mast), box(0.34, 0.04, 0.34, ["x", "dk", "z"], "graphite", NEAR, count=4, let=mast), box(0.9, 0.05, 0.05, ["x", "dk + 4.5", "z"], "enamel_cream", NEAR, count=4, let=mast), box(0.34, 0.26, 0.16, ["x", "dk + 4.56", "s * (pz - 0.3)"], "graphite", MID, count=8, let=lamp, turn=["s * 25", 0, 0]), box(0.28, 0.2, 0.02, ["x", "dk + 4.55", "s * (pz - 0.39)"], "lamp_cool", NEAR, count=8, let=lamp, turn=["s * 25", 0, 0], when="lit")]


def sign():
    """The name in lamps on a board with a burst of rays behind it, on two masts between the stairs."""
    y, z, tall, x = "(dk + 4.9)", "pz - 0.25", "(cap + 0.62)", f"xs + {two_} * sw * 0.36"
    burst = lambda grow: [[f"sw * {r4(grow * co(a) * (0.56 if q % 2 else 0.47))}", f"sw * {r4(grow * si(a) * (0.27 if q % 2 else 0.19))}"] for q, a in enumerate(range(0, 360, 10))]
    return on("sign", [prism(0.08, burst(1), ["xs", f"{y} + {tall} / 2", f"{z} - 0.1"], "pb", ALL), prism(0.05, burst(0.87), ["xs", f"{y} + {tall} / 2", f"{z} - 0.045"], "pa", MID), box("sw * 0.88", tall, 0.1, ["xs", y, f"{z} + 0.02"], "enamel_night", ALL, round=0.03), box("sw * 0.88 - 0.1", 0.12, 0.03, ["xs", f"{y} + (i == 0 ? 0.05 : {tall} - 0.17)", f"{z} + 0.08"], "bulbs_red", MID, count=2, fit=True, when="lit"), lamps_name("SUPERNOVA", "cap", "xs", f"{y} + 0.31", z, None, "bulbs_warm", wide=0.12),
                       box(0.22, 5.3, 0.22, [x, "dk", f"{z} - 0.22"], "metal", ALL, count=2, round=0.012), box(0.46, 0.04, 0.46, [x, "dk", f"{z} - 0.22"], "graphite", NEAR, count=2), box(0.12, 4.7, 0.03, [x, "dk + 0.1", f"{z} - 0.105"], "bulbs_warm", MID, count=2, fit=True, when="lit"), bar(0.05, [[0, "dk + 0.1", -1.1], [0, f"{y} + 0.3", 0]], [x, 0, f"{z} - 0.3"], "metal", MID, count=2)])


BACK = "zs"  # the stairs stand in front of the deck, so the ride stands behind the middle of its plot
back = lambda parts: [{**p, "at": [p["at"][0], p["at"][1], f"{BACK} + ({p['at'][2]})" if p["at"][2] else BACK]} for p in flat_list(parts)]

pendulum = recipe("giant_pendulum", "Giant pendulum", M + "giant pendulum: axle 14 to 28 m above the ground, 24 to 48 seats that face outwards, gondola 7 to 11 m across, swings up to 120 degrees to each side, 6 to 10 turns a minute, a floor that goes down before the swing, shoulder bars; lengths fitted to two photographs of one ride of this kind", ["2 * px + 0.3", "h + max(rs, 2.4) + 0.05", "2 * pz + 2.4"],
    [length("h", "Altura do eixo", "Height of the axle", 23, 15, 28, "y"), count("seats", "Lugares", "Seats", 40, 24, 48), PAINT("metal", "Torre", "Tower", "enamel_blue"), PAINT("low", "Pés da torre e motores", "Feet and motors", "enamel_orange"), PAINT("arm", "Braço", "Arm", "enamel_orange"), PAINT("arm_low", "Braço, parte de baixo", "Arm, lower part", "enamel_yellow"), PAINT("star", "Estrela e anel", "Star and ring", "enamel_yellow"), stuff("seat", "Assentos", "Seat shells", "enamel_blue", "paint plastic"), stuff("seat_b", "Assentos, segunda cor", "Seat shells, second colour", "enamel_turquoise", "paint plastic"), PAINT("guard", "Travas e escada", "Restraints and ladder", "enamel_red"), PAINT("pa", "Painéis", "Panels", "enamel_red"), PAINT("pb", "Painéis, segunda cor", "Panels, second colour", "enamel_yellow"), switch("sign", "Letreiro", "Sign", True), switch("lit", "Lâmpadas", "Bulbs", True)],
    back([legs(), housings(), drive(), platform(), sunburst(), arm(), gondola(), deck(), yard(), sign()]),
    dict(dk="1.2", zs="0 - 1", ns="min(seats, floor(2 * pi * (sqrt(1.4 * (h - dk)) - 0.75) / 0.62))", ng="2 * round(ns / 8)", rb="ns * 0.62 / (2 * pi)", rn="rb - 0.62", ro="rb + 0.75", zh="0.06 * h + 0.75", rd="0.03 * h + 0.35", rl="0.023 * h + 0.05", xb="0.47 * h", zb="zh + (ro + 0.9 + rl - zh) * sqrt(h * h + xb * xb) / (h - dk - 1.9)", ll="sqrt(pow(xb - 1.15, 2) + pow(h - 1.85, 2) + pow(zb - zh, 2))", ys="dk + 0.3", yh="ys + 1.9", ym="lerp(yh, h, 0.42)", wt="min(1.15, zh - 0.75)", wm="lerp(0.42, 0.78, (ym - yh) / (h - rd * 0.6 - yh))", wn="lerp(0.4, wt, (ym - yh) / (h - rd * 0.6 - yh))", rs="0.085 * h + 0.2", rf="ro + 0.9",
         px="max(xb + rl + 0.95, sqrt(ro * ro + pow(h - dk, 2) - pow(h - dk - 1.75, 2)) + 0.15)", pz="zb + rl + 1", nx="round(px / 1.25)", nz="round(pz / 1.25)", xi="px * 0.5", xo="0 - px * 0.72", xk="px - 2.1 - rl", sw="min(8.4, px * 0.88)", cap="sw * 0.085", xs="0 - px + sw * 0.5 + 0.1", rungs="round((h - 1.5) / 1.3)", hoops="round((h - 3) / 1.3)"),
    fixed="xz", over=0.3, loose=True, clear=dict(front=1.5, left="max(0, h + 3 - px)", right="max(0, h + 3 - px)"),
    moving=[dict(id="swing", name=two("Balançar", "Swing"), kind="hinge", axis=[0, 0, 1], at=[0, "h", BACK], open=120, seconds="2.4 * sqrt(h)", loop=True, sway=True), dict(id="spin", **{"with": "swing"}, name=two("Girar a gôndola", "Turn the gondola"), kind="hinge", axis=[0, 1, 0], at=[0, 0, BACK], open=360, seconds=8, loop=True, on="swing"), dict(id="floor", **{"with": "swing"}, name=two("Piso que desce", "Floor going down"), kind="slide", axis=[0, 1, 0], open="0.32 - dk", seconds=0.8),
            dict(id="bars", name=two("Travas", "Shoulder bars"), kind="hinge", each="ns", axis=["0 - cos((i + 0.5) * 360 / ns)", 0, "sin((i + 0.5) * 360 / ns)"], at=["(rb - 0.13) * sin((i + 0.5) * 360 / ns)", "ys + 1.2", f"{BACK} + (rb - 0.13) * cos((i + 0.5) * 360 / ns)"], open=80, seconds=1.4, on="spin", say=dict(pt=["Abrir travas", "Fechar travas"], en=["Open the bars", "Close the bars"])),
            dict(id="gates", name=two("Portões", "Gates"), kind="hinge", axis=[0, 1, 0], each=4, at=["(i < 2 ? xi : xo) + (i % 2 == 0 ? -0.89 : 0.89)", 0, f"{BACK} + pz - 0.08"], open="i % 2 == 0 ? 92 : -92", seconds=1.2)],
    lights=[dict(moves="swing", at=[0, "yh + 1.2", f"{BACK} + (i == 0 ? 3 : -3)"], count=2, lumens=1800, kelvin=3000, when="lit"), dict(at=["(i == 0 ? -1 : 1) * (px - 0.3)", "dk + 4.4", f"{BACK} + pz - 0.6"], count=2, lumens=2200, kelvin=4000, when="lit"), dict(at=["xs", "dk + 5", f"{BACK} + pz + 7"], lumens=1500, kelvin=3000, when="lit && sign")],
    anchors=[anchor("seat", "sit", ["(rb + 0.15) * sin((i + 0.5) * 360 / ns)", "ys + 0.45", f"{BACK} + (rb + 0.15) * cos((i + 0.5) * 360 / ns)"], "(i + 0.5) * 360 / ns", count="ns"), anchor("way_in", "stand", ["xi", "dk", f"{BACK} + pz - 1"], 180), anchor("operator", "hand", ["xk", "dk + 1", f"{BACK} + pz - 1.6"], 180)],
    facts=[fact("seats", "Lugares", "Seats", "ns"), fact("height", "Altura do eixo", "Height of the axle", "h", "m"), fact("reach", "Ponto mais alto da gôndola", "Highest point of the gondola", "h + 0.5 * (h - ys) + 0.87 * ro", "m")])

if __name__ == "__main__":
    save(slim(pendulum))
