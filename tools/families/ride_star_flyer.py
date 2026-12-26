"""city.rides, the star flyer: a lattice tower, a painted star that climbs it while it turns, and double chairs on ropes that fly out all round.
Drawn after photographs of swing towers. Usage: python tools/families/ride_star_flyer.py"""
import math

from lib import *
from parts import on
from ride_giant_pendulum import around, circle, moved, solid, square, star
from ride_roller_coaster import PAINT, S, booth, co, facing, lit, pipe, plain_name, polygon, r4, rod, si, slim, swept, two_

GLYPHS = {**S, "K": (0.64, [[[0, 0], [0, 1]], [[0.62, 1], [0, 0.42]], [[0.2, 0.6], [0.64, 0]]]), "Y": (0.7, [[[0, 1], [0.35, 0.48], [0.7, 1]], [[0.35, 0.48], [0.35, 0]]])}
disc = lambda r, n, thick, y, m, lv=MID, **k: prism(thick, circle(r, n) if isinstance(r, str) else polygon(r, n), [0, f"{y} + {thick / 2}", 0], m, lv, turn=[-90, 0, 0], **k)
UP = dict(turn=[-90, 0, 0])
SQUARE = ((-1, -1), (1, -1), (1, 1), (-1, 1))


# ------------------------------------------------------------------ the tower
def tower():
    """Four tubes, braces that zigzag between them with plates at their knots, a counterweight on its rails, a ladder; lamps up every tube and brace."""
    corner = dict(sx=two_, sz="(i % 4 < 2 ? 1 : -1)")
    out = [prism("ht - yl", polygon(0.13, 12), ["sx * tw", "(ht + yl) / 2", "sz * tw"], "metal", NEAR, count=4, let=corner, **UP), box(0.24, "ht - yl", 0.24, ["sx * tw", "yl", "sz * tw"], "metal", FROM_MID, count=4, let=corner, hide="top bottom")]
    # one storey's braces are one bar: up a face from side to side, along the corner to the next face, down that one, and so on round
    corners = ((-1, 1), (1, 1), (1, -1), (-1, -1), (-1, 1))

    def lap(half):
        path = []
        for f in range(4):
            (x0, z0), (x1, z1) = corners[f], corners[f + 1]
            ups = (0, 0.5, 1) if f % 2 == 0 else (1, 0.5, 0)
            for (x, z), up in zip(((x0, z0), (x1, z1), (x0, z0)), ups):
                path.append([f"{x} * {half}", f"bay * {r4(up)}" if up else 0, f"{z} * {half}"])
        return path + [[f"-1 * {half}", 0, half]]

    storey = lambda make, r, half, m, lv, **k: make(r, lap(half), [0, "yl + bay * i", 0], m, lv, count="storeys", **k)
    out += [storey(bar, 0.05, "tw", "brace", MID), storey(rod, 0.018, "(tw + 0.062)", "lamp_strip", NEAR, when="lit"), box("2 * tw", 0.14, "2 * tw", [0, "yl + (ht - yl) * i / 9 - 0.07", 0], "brace", FAR, count=10, hide="top bottom")]
    knot = dict(a="(i % 2 * 2 + floor(i / 2) % 2) * 90", y="yl + bay * floor(i / 2)")
    out.append(prism(0.03, [[-0.02, -0.3], [0.3, 0], [-0.02, 0.3]], ["(0.06 - tw) * cos(a) + (tw + 0.03) * sin(a)", "y", "(tw + 0.03) * cos(a) - (0.06 - tw) * sin(a)"], "brace", NEAR, turn=[0, "a", 0], count="2 * storeys + 2", let=knot))
    # lamps in lengths of changing colour, on both outer sides of each tube
    lamps = dict(q="floor(i / 8)", a="i % 4 * 90", e="(i % 8 < 4 ? -1 : 1)", y="yl + 0.3 + (ht - yl - 0.6) / 6 * q")
    x, z = "e * tw * cos(a) + (tw + 0.14) * sin(a)", "(tw + 0.14) * cos(a) - e * tw * sin(a)"
    out += [box(0.12, "(ht - yl - 0.6) / 6 - 0.1", 0.03, [x, "y", z], ["bulbs_warm", "bulbs_white", "bulbs_pink", "bulbs_warm", "bulbs_white", "bulbs_pink"], MID, count=48, pick="q", let=lamps, turn=[0, "a", 0], fit=True, when="lit", hide="back"), box(0.25, 0.12, 0.25, ["sx * tw", "yl + (ht - yl) / 6 * floor(i / 4) - 0.06", "sz * tw"], "metal", NEAR, count=28, let=corner)]
    # inside: the counterweight's rails, its ropes, the counterweight, a ladder
    out += [box(0.09, "ht - dk - 0.2", 0.09, [f"{two_} * 0.34", "dk + 0.2", "i < 2 ? -0.18 : 0.18"], "graphite", MID, count=4, hide="top bottom"), rod(0.018, [["(i - 1.5) * 0.09", "dk + 2", 0], ["(i - 1.5) * 0.09", "ht", 0]], [0, 0, 0], "steel", NEAR, count=4), box(0.24, "ht - dk - 1", 0.02, [0, "dk + 1", "0 - tw + 0.35"], "steel_tread", NEAR), rod(0.02, [[f"{two_} * 0.2", "yl", "0.3 - tw"], [f"{two_} * 0.2", "ht", "0.3 - tw"]], [0, 0, 0], "guard", NEAR, count=2),
            rod(0.013, [[-0.2 if q % 4 in (0, 3) else 0.2, f"yl + (ht - yl) * (i + {r4((q // 2 + 0.5) / 14)}) / ladder", "0.3 - tw"] for q in range(28)], [0, 0, 0], "guard", NEAR, count="ladder")]
    out += moved("weight", box(0.52, "1.6 + 0.012 * h", 0.62, [0, "ht - 4.4 - 0.012 * h", 0], "low", MID, round=0.03), box(0.54, 0.1, 0.64, [0, "ht - 4.2 + 0.4 * i", 0], "pb", NEAR, count=3))
    return out


def foot():
    """Four stout legs lean against the tower's foot, held at a collar; braces and plates between them, the motor house in their midst."""
    corner = dict(sx=two_, sz="(i % 4 < 2 ? 1 : -1)")
    lean = lambda t: f"lerp(tw + 0.12, tw + spread, {t})"
    low = lambda t: f"lerp(yl, 0.42, {t})"
    out = [part("tube", "low", MID, [0, 0, 0], points=[[-0.2, -0.2], [0.2, -0.2], [0.2, 0.2], [-0.2, 0.2]], path=[[f"sx * ({lean(0)})", "yl + 0.35", f"sz * ({lean(0)})"], [f"sx * ({lean(1)})", 0.42, f"sz * ({lean(1)})"]], count=4, let=corner), box(0.4, "yl", 0.4, ["sx * (tw + spread * 0.5)", 0.3, "sz * (tw + spread * 0.5)"], "low", FAR, count=4, let=corner, hide="top bottom"),
           prism(0.26, [[f"{a} * (tw + 0.31)", f"{b} * (tw + 0.31)"] for a, b in SQUARE], [0, "yl + 0.31", 0], "low", MID, holes=[[[f"{a} * (tw - 0.3)", f"{b} * (tw - 0.3)"] for a, b in SQUARE]], **UP), box(0.5, 0.34, 0.5, ["sx * tw", "yl + 0.42", "sz * tw"], "graphite", NEAR, count=4, let=corner, round=0.02), prism(0.12, polygon(0.045, 6), ["(e - 1.5) / 1.5 * tw * 0.8 * (f % 2 == 0 ? 1 : 0) + (f % 2 == 0 ? 0 : (f == 1 ? 1 : -1) * (tw + 0.33))", "yl + 0.31", "(e - 1.5) / 1.5 * tw * 0.8 * (f % 2 == 1 ? 1 : 0) + (f % 2 == 1 ? 0 : (f == 0 ? 1 : -1) * (tw + 0.33))"], "steel", NEAR, count=16, let=dict(e="i % 4", f="floor(i / 4)"), turn=[0, "f * 90", 0]),
           box(1.1, 0.42, 1.1, [f"sx * ({lean(1)})", 0, f"sz * ({lean(1)})"], "concrete_fair", MID, count=4, let=corner, round=0.02), box(0.72, 0.06, 0.72, [f"sx * ({lean(1)})", 0.42, f"sz * ({lean(1)})"], "steel", NEAR, count=4, let=corner)]
    side = dict(f="floor(i / 3)", q="i % 3", a="f * 90", t="0.2 + 0.27 * q", u="0.2 + 0.27 * (q + 1)", w="lerp(tw + 0.12, tw + spread, t)", v="lerp(tw + 0.12, tw + spread, min(u, 0.93))")
    at = lambda x, y, far: [f"({x}) * cos(a) + ({far}) * sin(a)", y, f"({far}) * cos(a) - ({x}) * sin(a)"]
    out += [pipe(0.065, [at("0 - w", low("t"), "w"), at("w", low("t"), "w")], [0, 0, 0], "brace", MID, 8, count=12, let=side), pipe(0.055, [at("(q % 2 == 0 ? -1 : 1) * w", low("t"), "w"), at("(q % 2 == 0 ? 1 : -1) * v", low("min(u, 0.93)"), "v")], [0, 0, 0], "brace", MID, 8, count=12, let=side),
            prism(0.04, [[-0.02, -0.28], [0.3, -0.1], [0.3, 0.1], [-0.02, 0.28]], [at("0.16 - w", 0, "w + 0.02")[0], low("t"), at("0.16 - w", 0, "w + 0.02")[2]], "brace", NEAR, turn=[0, "a", 0], count=12, let=side), prism(0.04, [[0.02, -0.28], [0.02, 0.28], [-0.3, 0.1], [-0.3, -0.1]], [at("w - 0.16", 0, "w + 0.02")[0], low("t"), at("w - 0.16", 0, "w + 0.02")[2]], "brace", NEAR, turn=[0, "a", 0], count=12, let=side)]
    # the motor house: eight panels under a flat roof, louvres, a door, stars
    out += [disc("(rm / cos(22.5))", 8, 0.12, "dk", "graphite", MID), prism(1.9, circle("rm / cos(22.5)", 8, 22.5), [0, "dk + 1.05", 0], "pb", ALL, **UP), prism(0.1, circle("(rm + 0.16) / cos(22.5)", 8, 22.5), [0, "dk + 2.05", 0], "pa", ALL, **UP), prism(0.08, circle("(rm + 0.05) / cos(22.5)", 8, 22.5), [0, "dk + 0.2", 0], "pa", MID, **UP)]
    wide = "2 * rm * tan(22.5)"
    out += around(8, "k * 45", "rm", [box(f"{wide} - 0.16", 1.4, 0.03, [0, "dk + 0.38", 0.005], ["pb", "enamel_cream"], MID, pick="k", hide="back"), prism(0.03, star("rm * 0.26", 0.45, 5), [0, "dk + 1.15", 0.03], ["enamel_cream", "pa"], MID, pick="k"), box(f"{wide} * 0.5", 0.03, 0.03, [0, "dk + 0.48", 0.03], "graphite", NEAR, turn=[30, 0, 0]), box(f"{wide} - 0.05", 0.12, 0.03, [0, "dk + 1.84", 0.025], "bulbs_warm", MID, fit=True, when="lit")])
    return out


# ------------------------------------------------------------------ the star
def carriage():
    """The ring with its rollers round the tower, and the star of closed, painted spikes that turns on it, one for each pair of chairs."""
    ring_ = lambda *q, **k: solid(square(*q), [0, "yr", 0], k.pop("m", "graphite"), k.pop("lv", MID), **k)
    held = [ring_("rh - 0.16", "rh + 0.12", -0.62, -0.4), ring_("rh - 0.1", "rh + 0.02", -0.42, 1.45, m="steel", lv=NEAR)]
    held += around(4, "k * 90 + 45", "1.415 * tw", [box(0.3, 0.5, 0.22, [0, "yr - 0.55 + 1.6 * j", 0.36], "graphite", NEAR, count=2), prism(0.12, polygon(0.08, 12), [0, "yr - 0.3 + 1.6 * j", 0.3], "rubber", NEAR, count=2, turn=[0, 90, 0])])
    turning = [ring_("rh + 0.02", "rh + 0.3", -0.4, -0.2, m="metal"), solid([("rh + 0.32 - 0.06", -0.36), ("rh + 0.32", -0.36), ("rh + 0.32", -0.24)], [0, "yr", 0], "bulbs_white", MID, fit=True, when="lit"), ring_("rh + 0.02", "rh + 0.12", -0.2, 1.5, m="pa"), ring_("rh - 0.02", "rh + 0.2", 1.48, 1.6, m="metal")]
    # one spike: its root is a kite on the ring, its point lies far out and higher; four faces that end in a blunt tip
    w, top, keel, mid = "wr", "yr + ka", "yr - kb", "yr + km"
    root = "rh + 0.1"
    side = "(j * 2 - 1)"
    turning += around("n_", "k * tn", "0", [sheet(0.03, [[0, keel, root], [0, "yr + rise - 0.05", "rt"], [f"{side} * 0.05", "yr + rise", "rt"], [f"{side} * {w}", mid, f"{root} * cos(tn / 2)"]], [0, 0, 0], ["pa", "pb"], ALL, count=2, pick="j"), sheet(0.03, [[0, top, root], [f"{side} * {w}", mid, f"{root} * cos(tn / 2)"], [f"{side} * 0.05", "yr + rise", "rt"], [0, "yr + rise + 0.05", "rt"]], [0, 0, 0], ["pb", "pa"], MID, count=2, pick="j")])
    # stars on the four faces: a short sweep of the star's outline, square to the face
    here = lambda a, b: f"lerp({a}, {b}, u)"
    for name, many, foot_, across, (nx, ny, nz), k in (("low", 3, "0 - kb", "km + kb", ("lx", "0 - ly", "lz"), 0.5), ("high", 1, "ka", "km - ka", ("hx", "hy", "0 - hz"), 0.42)):
        own = dict(k=f"floor(i / {2 * many})", s=two_, a="k * tn", u=f"0.12 + 0.2 * floor(i % {2 * many} / 2)" if many > 1 else "0.22", x=f"s * wr * {k} * (1 - u)", y=f"yr + lerp({foot_}, rise, u) + {k} * (1 - u) * ({across})", z="lerp(rh + 0.1, rt, u)")
        spot = lambda far: [f"(x + s * {nx} * {far}) * cos(a) + (z + ({nz}) * {far}) * sin(a)", f"y + ({ny}) * {far}", f"(z + ({nz}) * {far}) * cos(a) - (x + s * {nx} * {far}) * sin(a)"]
        turning.append(swept(star(f"(1 - u) * {0.36 if many > 1 else 0.3}", 0.42, 5), [spot("0.0"), spot("0.075")], [0, 0, 0], "star", NEAR, count=f"{2 * many} * n_", let=own))
    # lamps along the keel and along both edges; a crossbar with its eyes at the point
    lamp = lambda a, b, m, lv, **k: swept(lit([0.06, 0.02], [-0.06, 0.02]), [a, b], [0, 0, 0], m, lv, fit=True, when="lit", **k)
    turning += around("n_", "k * tn", "0", [lamp([0, "yr - kb - 0.05", root], [0, "yr + rise - 0.06", "rt - 0.05"], "bulbs_warm", MID), lamp([0, "yr + ka + 0.04", root], [0, "yr + rise + 0.05", "rt - 0.05"], "bulbs_warm", NEAR), lamp([f"{side} * {w} * 0.98", f"{mid}", f"{root} * cos(tn / 2) + 0.03"], [f"{side} * 0.04", "yr + rise", "rt - 0.05"], ["bulbs_pink", "bulbs_blue"], NEAR, count=2, pick="k"),
                                            pipe(0.035, [[-0.4, "yr + rise", "rt"], [0.4, "yr + rise", "rt"]], [0, 0, 0], "steel", MID, 8), box(0.16, 0.2, 0.2, [0, "yr + rise - 0.1", "rt - 0.02"], "graphite", NEAR)])
    return moved("rise", held) + moved("spin", turning)


# ------------------------------------------------------------------ the chairs
BUCKET = [[-0.3, 0.02], [-0.18, -0.06], [0.24, -0.02], [0.34, 0.04], [0.33, 0.1], [0.22, 0.06], [-0.1, 0.05], [-0.18, 0.14], [-0.29, 0.62], [-0.27, 0.74], [-0.32, 0.8], [-0.38, 0.74], [-0.4, 0.6], [-0.36, 0.2]]
PAD = [[-0.15, 0.06], [0.2, 0.07], [0.29, 0.1], [0.2, 0.12], [-0.08, 0.11], [-0.14, 0.18], [-0.24, 0.6], [-0.27, 0.6], [-0.17, 0.12]]
CHEEK = [[-0.32, -0.04], [0.28, -0.04], [0.36, 0.06], [0.3, 0.2], [0.1, 0.22], [0.02, 0.34], [-0.12, 0.36], [-0.24, 0.6], [-0.36, 0.62], [-0.42, 0.5]]


def chairs():
    """A double chair, drawn once at the front and set all round: it looks along +x, the way it flies; the ropes meet at the point of its spike."""
    s, seat, hues = "(j * 2 - 1)", "ys", ["seat", "seat_b"]
    up = lambda y: f"ys + {r4(y)}"
    body = [prism(0.5, BUCKET, [0, seat, f"{s} * 0.28"], hues, MID, count=2, pick="k", round=0.02), box(0.5, 0.7, 1.2, [-0.05, up(-0.1), 0], hues, FAR, pick="k"), prism(0.42, PAD, [0, seat, f"{s} * 0.28"], "leather_black", NEAR, count=2), prism(0.05, CHEEK, [0, seat, f"{s} * 0.57"], hues, NEAR, count=2, pick="k", round=0.015), prism(0.05, CHEEK[:6] + CHEEK[7:], [0, seat, 0], hues, NEAR, pick="k"),
            box(0.02, 0.36, 0.36, [-0.405, up(0.2), f"{s} * 0.28"], "bulbs_white", MID, count=2, fit=True, when="lit", turn=[0, 0, 0]), prism(1.14, [[-0.2, -0.24], [0.16, -0.24], [0.3, -0.1], [0.3, -0.05], [-0.36, -0.05], [-0.36, -0.1]], [0, seat, 0], "graphite", MID),
            pipe(0.02, [[-0.36, 0.62, 0], [-0.1, 0.5, 0], [0.26, 0.42, 0], [0.32, 0.1, 0]], [0, seat, f"{s} * 0.6"], "steel", NEAR, 6, count=2)]
    # the ropes: from the crossbar to the spreader, from the spreader to the corners of the chair
    knot, sp = "ys + lc * 0.48", 0.6
    body += [rod(0.011, [[-0.38, "yt", 0], [0, knot, sp], [0.38, "yt", 0], [0, knot, -sp], [-0.37, "yt", 0]], [0, 0, 0], "steel", MID), rod(0.011, [[0.26, up(0.42), f"{s} * 0.6"], [0, knot, f"{s} * {sp}"], [-0.36, up(0.62), f"{s} * 0.6"]], [0, 0, 0], "steel", MID, count=2), pipe(0.024, [[0, knot, -sp - 0.04], [0, knot, sp + 0.04]], [0, 0, 0], "steel", NEAR, 8), rod(0.03, [[0, "yt", 0], [0, up(0.4), 0]], [0, 0, 0], "steel", FAR)]
    lap = [pipe(0.026, [[-0.2, up(0.34), -0.56], [0.12, up(0.36), -0.54], [0.2, up(0.3), -0.5], [0.2, up(0.3), 0.5], [0.12, up(0.36), 0.54], [-0.2, up(0.34), 0.56]], [0, 0, 0], "guard", NEAR, 7), prism(0.4, [[-0.07, -0.02], [0.05, -0.05], [0.07, 0.05], [-0.05, 0.07]], [0.17, up(0.29), f"{s} * 0.28"], "graphite", NEAR, count=2, round=0.015)]
    return moved("fly", around("n_", "k * tn", "rt", body)) + moved("bars", around("n_", "k * tn", "rt", lap))


# ------------------------------------------------------------------ the top
def crown():
    """A round drum with a rim of lamps and letters standing round it, front and back; above it a mast with a star of light."""
    out = [solid([(0.3, -0.1), (1.547, -0.1), (2.002, 0.12), (2.321, 0.5), (2.384, 0.58), (2.384, 0.72), (2.202, 0.8), (2.093, 1.9), (2.22, 2.0), (2.22, 2.14), (2.002, 2.2), (0.5, 2.384), (0.2, 3.0), (0, 3.0)], [0, "ht", 0], "pb", NEAR), solid([(0.3, -0.1), (2.321, 0.5), (2.139, 1.95), (0, 2.8)], [0, "ht", 0], "pb", FROM_MID), solid([(2.343, 0.59), (2.398, 0.59), (2.398, 0.71)], [0, "ht", 0], "bulbs_warm", MID, fit=True, when="lit"), solid([(2.179, 2.01), (2.234, 2.01), (2.234, 2.13)], [0, "ht", 0], "bulbs_pink", MID, fit=True, when="lit"),
           solid([(2.193, 0.86), (2.093, 1.86)], [0, "ht", 0], "enamel_night", MID)]
    out += around(16, "k * 22.5", "0", [prism(0.05, [[0.0, -0.06], [1.47, -0.06], [2.28, 0.46], [2.18, 0.5], [1.45, 0.06]], [0, "ht", 0], "metal", NEAR, turn=[0, -90, 0])])
    text, cap = "SKYLARK", 0.84
    at, whole = 0, sum(GLYPHS[c][0] for c in text) + 0.36 * (len(text) - 1) - 0.24
    for c in text:
        wide, strokes = GLYPHS[c]
        aim = r4(math.degrees((at + wide / 2 - whole / 2) * cap / 2.384))
        at += wide + (0.12 if c == "L" else 0.36)  # A leans into the open side of L
        for t, stroke in enumerate(strokes):
            path = [[r4(cap * (a - wide / 2)), r4(cap * b), 0] for a, b in stroke]
            for grow, thick, front, m, lv in ((0.26, 0.1, 0.0, "enamel_cream", ALL if t == 0 else MID), (0.12, 0.03, 0.035, "bulbs_warm", MID)):
                out += around(2, f"k * 180 + {aim}", "2.384", [swept(facing(stroke, grow, thick, front + 0.006 * t, lamps=m == "bulbs_warm"), path, [0, "ht + 0.9", 0], m, lv, **(dict(fit=True) if m == "bulbs_warm" else {}))])
    out += around(14, f"(floor(k / 7) * 180) + (k % 7 - 3) * 19", "2.2", [bar(0.03, [[0, "ht + 1.35", 0], [0, "ht + 1.35", 0.16]], [0, 0, 0], "metal", NEAR)])
    mast = "ht + 2.9"
    out += [prism("h - ht - 4.3", polygon(0.09, 10), [0, "(h - 1.4 + ht + 2.9) / 2", 0], "metal", MID, **UP), rod(0.03, [["1.1 * cos(i * 120)", "ht + 2.4", "1.1 * sin(i * 120)"], [0, "ht + 3.9", 0]], [0, 0, 0], "metal", NEAR, count=3), solid([(0, -0.24), (0.17, -0.17), (0.24, 0), (0.17, 0.17), (0, 0.24)], [0, "h - 2.95", 0], "star", MID)]
    out += [prism(0.24, star("1.35", 0.42, 5), [0, "h - 1.4", 0], "star", ALL, round=0.03), prism(0.03, star("1.12", 0.42, 5), [0, "h - 1.4", "i == 0 ? 0.13 : -0.13"], "bulbs_warm", MID, count=2, fit=True), box(0.16, 0.16, 0.16, [f"{two_} * 2.09", "ht + 0.0", 0], "graphite", NEAR, count=2), box(0.12, 0.1, 0.12, [f"{two_} * 2.38", "ht + 0.24", 0], "signal_red", NEAR, count=2)]
    return out


# ------------------------------------------------------------------ the ground
def deck():
    """A round floor of planks on a painted skirt, with a compass rose; a fence of pickets, gates and stairs, lamp posts with double globes, the booth."""
    out = [disc("rd", 48, 0.1, "dk - 0.1", "floor_planks", ALL), solid([("rd + 0.02", 0.02), ("rd + 0.02", "dk - 0.17"), ("rd + 0.07", "dk - 0.16"), ("rd + 0.07", "dk + 0.01"), ("rd - 0.1", "dk + 0.012")], [0, 0, 0], "metal", MID), solid([("rd - 0.1", 0), ("rd - 0.1", "dk - 0.1")], [0, 0, 0], "pa", FAR), solid([("rd + 0.025", "dk - 0.135"), ("rd + 0.085", "dk - 0.135"), ("rd + 0.085", "dk - 0.015")], [0, 0, 0], "bulbs_warm", MID, fit=True, when="lit"),
           prism(0.01, star("(rt - 1.1)", 0.45, 8), [0, "dk + 0.004", 0], "pa", ALL, **UP), prism(0.01, star("(rt - 1.1) * 0.8", 0.45, 8, 112.5), [0, "dk + 0.01", 0], "pb", MID, **UP), solid(square("rt + 1.2", "rt + 1.3", "dk + 0.001", "dk + 0.008"), [0, 0, 0], "safety_yellow", MID), solid(square("rt - 1", "rt - 0.94", "dk + 0.001", "dk + 0.008"), [0, 0, 0], "enamel_cream", NEAR)]
    out += around("nb", "k * tb", "rd + 0.03", [box("wb * 0.9", "dk - 0.24", 0.04, [0, 0.03, 0], ["pb", "pa"], MID, pick="k", hide="back"), prism(0.02, [["wb * -0.3", 0], [0, "0.08 - dk * 0.32"], ["wb * 0.3", 0], [0, "dk * 0.32 - 0.08"]], [0, "dk / 2 - 0.09", 0.025], "enamel_cream", NEAR)])
    gone = "k == 0 || k == nx"  # the bays of the way in and of the way out
    many = 12
    picket = [[f"wb * {r4((q + 0.5) / many - 0.5)}", y, 0] for q in range(many) for y in ((0.12, 0.98) if q % 2 == 0 else (0.98, 0.12))]
    bay = [swept(polygon(0.015, 3), picket, [0, "dk", 0], "enamel_cream", NEAR), box("wb", 0.05, 0.07, [0, "dk + 1.06", 0], "pb", MID), box("wb", 0.035, 0.035, [0, "dk + 0.96 - 0.85 * j", 0], "enamel_cream", MID, count=2)]
    out += on(f"!({gone})", around("nb", "k * tb", "(rd - 0.12) * cos(tb / 2)", bay))
    out += around("nb", "(k + 0.5) * tb", "rd - 0.12", [box(0.08, 1.16, 0.08, [0, "dk", 0], "metal", MID)])
    # lamp posts: a slim mast, a yoke, two globes
    out += around("nb / 2", "(2 * k + 1) * tb", "rd - 0.42", [prism(2.4, polygon(0.055, 10), [0, "dk + 1.2", 0], "metal", MID, **UP), prism(0.12, polygon(0.14, 10), [0, "dk + 0.06", 0], "metal", NEAR, round=0.03, **UP), pipe(0.03, [[-0.48, 0, 0], [-0.44, -0.2, 0], [0, -0.3, 0], [0.44, -0.2, 0], [0.48, 0, 0]], [0, "dk + 2.56", 0], "metal", MID, 6), prism(0.36, polygon(0.18, 10), ["(j * 2 - 1) * 0.48", "dk + 2.75", 0], "globe_opal", NEAR, count=2, round=0.1, **UP), box(0.3, 0.34, 0.3, ["(j * 2 - 1) * 0.48", "dk + 2.58", 0], "globe_opal", [1, 1], count=2)])
    # the two ways: posts, a board, gates, stairs
    for text, k, hue in (("ENTER", "0", "enamel_green"), ("EXIT", "nx", "enamel_red")):
        ways = [box(0.12, 2.8, 0.12, ["(j * 2 - 1) * (wb / 2 + 0.02)", "dk", 0], "pb", MID, count=2), box("wb + 0.3", 0.5, 0.1, [0, "dk + 2.35", 0], hue, MID, round=0.03), box("wb + 0.2", 0.12, 0.04, [0, "dk + 2.87", 0.02], "bulbs_warm", MID, fit=True, when="lit"), *plain_name(text, 0.28, 0, "dk + 2.46", 0.06, "enamel_cream"), box("wb * 0.94", 0.04, 0.3, [0, "dk * (1 - (j + 1) / 5) - 0.04", "0.28 + 0.29 * j"], "steel_tread", MID, count=4), box("wb * 0.94", 0.042, 0.03, [0, "dk * (1 - (j + 1) / 5) - 0.04", "0.42 + 0.29 * j"], "safety_yellow", NEAR, count=4),
                sheet(0.05, [[0, "dk - 0.02", 0.14], [0, "dk - 0.3", 0.14], [0, 0, 1.12], [0, "dk / 5 + 0.04", 1.34]], ["(j * 2 - 1) * wb * 0.49", 0, 0], "metal", MID, count=2), pipe(0.026, [[0, "dk", 0.12], [0, "dk + 1.0", 0.12], [0, 1.08, 1.26], [0, 0.03, 1.26]], ["(j * 2 - 1) * wb * 0.49", 0, 0], "enamel_cream", MID, 8, count=2)]
        leaf = [box("wb * 0.46", 0.05, 0.04, ["(j % 2 * 2 - 1) * wb * 0.245", "dk + (j < 2 ? 0.12 : 1.02)", 0], "enamel_cream", MID, count=4), box("wb * 0.46", 0.5, 0.03, ["(j * 2 - 1) * wb * 0.245", "dk + 0.34", 0], hue, MID, count=2), box(0.04, 0.9, 0.04, ["(j < 2 ? -1 : 1) * wb * (j % 2 == 0 ? 0.03 : 0.46)", "dk + 0.13", 0], "enamel_cream", NEAR, count=4)]
        out += around(1, f"{k} * tb", "(rd - 0.12) * cos(tb / 2)", ways)
        out += [{**p, "moves": f"gate_{'in' if k == '0' else 'out'}_{half}", "when": cond} for half, cond in (("left", "s < 0"), ("right", "s > 0")) for p in around(1, f"{k} * tb", "(rd - 0.12) * cos(tb / 2)", [{**q, "let": lets(s="j % 2 * 2 - 1" if q["count"] != 4 or q["size"][1] == 0.05 else "(j < 2 ? -1 : 1)")} for q in leaf])]
    # the booth stands beside the floor on its own box and looks at the tower
    zero = lambda p: {**p, "at": [0 if q == "0" else q for q in p["at"]]}
    out += around(1, "ab + 180", "(0 - rd - 0.92)", [box(2.0, "dk - 0.02", 1.9, [0, 0, 0], "pb", MID), *[zero(p) for p in booth("0", "dk", "0")]])
    return out


flyer = recipe("star_flyer", "Star flyer", "Market sizes: swing towers of 40 to 80 m (the tallest over 130 m), tower about 2.7 m square for 69 m, 12 to 16 double chairs evenly round a star, 24 to 32 riders, up to 70 km/h, climbing at about 3 m/s; ropes, star and base taken from photographs, with people as the scale", ["2 * (rd + 2.2)", "h", "2 * (rd + 2.2)"],
    [length("h", "Altura", "Height", 50, 40, 70, "y"), count("pairs", "Pares de cadeiras", "Pairs of chairs", 16, 12, 16), PAINT("metal", "Torre", "Tower", "enamel_cream"), PAINT("brace", "Travessas da torre", "Tower braces", "enamel_turquoise"), PAINT("low", "Pés da torre", "Tower legs", "enamel_blue"), PAINT("pa", "Pontas da estrela", "Star's points", "enamel_pink"), PAINT("pb", "Pontas da estrela, segunda cor", "Star's points, second colour", "enamel_blue"), PAINT("star", "Estrelas", "Stars", "enamel_yellow"), stuff("seat", "Cadeiras", "Chairs", "enamel_pink", "paint plastic"), stuff("seat_b", "Cadeiras, segunda cor", "Chairs, second colour", "enamel_turquoise", "paint plastic"), PAINT("guard", "Barras e escada", "Lap bars and ladder", "enamel_yellow"), switch("lit", "Lâmpadas", "Bulbs", True)],
    [tower(), foot(), carriage(), chairs(), crown(), deck()],
    dict(dk="0.7", n_="2 * round(pairs / 2)", tn="360 / n_", tw="0.8 + 0.007 * h", spread="1.6", rh="1.415 * tw + 0.46", rt="max(n_ * 2.55 / (2 * pi), 1.415 * (tw + spread) + 1.6)", rise="1.8", wr="(rh + 0.1) * sin(tn / 2)", ka="1.5", kb="0.2", km="0.72", dz="rt - rh - 0.1", ll="sqrt(pow(dz * (km + kb), 2) + pow(dz * wr, 2) + pow((rise + kb) * wr, 2))", lx="dz * (km + kb) / ll", ly="dz * wr / ll", lz="(rise + kb) * wr / ll", hh="sqrt(pow(dz * (ka - km), 2) + pow(dz * wr, 2) + pow((rise - ka) * wr, 2))", hx="dz * (ka - km) / hh", hy="dz * wr / hh", hz="(rise - ka) * wr / hh", lc="1.26 * rt", ys="dk + 0.62", yt="ys + lc", yr="yt - rise", yl="yr - 1.6", ht="h - 6.6", storeys="round((ht - yl) / 2.3)", bay="(ht - yl) / storeys", rm="tw + 0.42", ladder="round((ht - yl) / 4.5)", travel="ht - 3.0 - yr", rd="rt + 2.5", nb="2 * round(rd * 1.1)", tb="360 / nb", wb="2 * (rd - 0.12) * sin(tb / 2)", nx="2 * round(nb * 0.1)", ab="0 - tb * round(nb * 0.14)", tilt="57"),
    fixed="xz", over=0.5, loose=True, clear=dict(front=2, left="max(0, lc * 0.81 - 3)", right="max(0, lc * 0.81 - 3)", back="max(0, lc * 0.81 - 3)"),
    moving=[dict(id="spin", name=two("Voar", "Fly"), kind="hinge", axis=[0, 1, 0], at=[0, 0, 0], open=360, seconds=5.5, loop=True, on="rise"), dict(id="rise", **{"with": "spin"}, name=two("Subir a estrela", "Star climbing"), kind="slide", axis=[0, 1, 0], open="travel", seconds="travel / 3"), dict(id="weight", **{"with": "spin"}, name=two("Contrapeso", "Counterweight"), kind="slide", axis=[0, 1, 0], open="0 - travel * 0.98", seconds="travel / 3"),
            dict(id="fly", **{"with": "spin"}, name=two("Cadeiras abrindo", "Chairs flying out"), kind="hinge", each="n_", axis=["cos(i * tn)", 0, "0 - sin(i * tn)"], at=["rt * sin(i * tn)", "yt", "rt * cos(i * tn)"], open="0 - tilt", seconds="travel / 3", on="spin"),
            dict(id="bars", name=two("Barras de colo", "Lap bars"), kind="hinge", each="n_", axis=["0 - sin(i * tn)", 0, "0 - cos(i * tn)"], at=["rt * sin(i * tn) - 0.2 * cos(i * tn)", "ys + 0.34", "rt * cos(i * tn) + 0.2 * sin(i * tn)"], open=-100, seconds=1.2, on="fly", say=dict(pt=["Abrir as barras", "Fechar as barras"], en=["Open the bars", "Close the bars"])),
            *[dict(id=f"gate_{way}_{half}", name=two(f"{pt}, folha {lado}", f"{en}, {half} leaf"), kind="hinge", axis=[0, 1, 0], at=[f"(rd - 0.12) * cos(tb / 2) * sin({k} * tb) + {s} * wb * 0.48 * cos({k} * tb)", 0, f"(rd - 0.12) * cos(tb / 2) * cos({k} * tb) - {s} * wb * 0.48 * sin({k} * tb)"], open=88 * -s, seconds=1.2) for way, pt, en, k in (("in", "Entrada", "Entrance", "0"), ("out", "Saída", "Exit", "nx")) for half, lado, s in (("left", "esquerda", -1), ("right", "direita", 1))]],
    lights=[dict(moves="spin", at=["(rt - 1) * sin(i * 120)", "yr - 0.6", "(rt - 1) * cos(i * 120)"], count=3, lumens=900, kelvin=3000, when="lit"), dict(at=["(rd - 0.4) * sin((i * 4 + 1) * tb)", "dk + 2.75", "(rd - 0.4) * cos((i * 4 + 1) * tb)"], count=3, lumens=700, kelvin=3000, when="lit")],
    anchors=[anchor("chair", "sit", ["rt * sin(floor(i / 2) * tn)", "ys + 0.1", "rt * cos(floor(i / 2) * tn)"], "floor(i / 2) * tn + 90", count="2 * n_"), anchor("way_in", "stand", [0, "dk", "rd - 1.2"], 180), anchor("operator", "hand", ["(rd + 0.7) * sin(ab)", "dk + 1", "(rd + 0.7) * cos(ab)"], "ab + 180")],
    facts=[fact("seats", "Lugares", "Seats", "2 * n_"), fact("height", "Altura", "Height", "h", "m"), fact("flight", "Altura das cadeiras no alto", "Height of the chairs at the top", "yt + travel - lc * cos(tilt)", "m"), fact("flown", "Diâmetro com as cadeiras no ar", "Diameter with the chairs in the air", "2 * (rt + lc * sin(tilt) + 0.6)", "m")])

if __name__ == "__main__":
    save(slim(flyer))
