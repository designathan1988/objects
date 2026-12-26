"""city.rides, the twister: arms turn round a column, and at the end of each a cross of four cars turns the other way, so that cars dart out and in.
Drawn after photographs of travelling twists. Usage: python tools/families/ride_twister.py"""
import math

from lib import *
from parts import on
from ride_giant_pendulum import around, circle, moved, solid, square, star
from ride_roller_coaster import PAINT, S, co, facing, flank, flat, lit, pipe, plain_name, polygon, r4, rod, si, slim, swept, two_

UP = dict(turn=[-90, 0, 0])
OUT = dict(turn=[0, -90, 0])  # an outline of (outwards, up), as deep along the circle as its size
ARM = "k * tn + tn / 2"  # the angle of an arm
SIDE = "(j * 2 - 1)"
FLASH = [(-0.02, -0.12), (-0.1, -0.5), (0.5, 0.1), (0.02, 0.14), (0.08, 0.5), (-0.5, 0.12)]  # a bolt of lightning, one long and one high

MAST = "2.5 + round((nb - 5) * {} / 5)"  # the fence's posts that carry a mast, counted from the booth


def crossed(per, r, parts, first="0"):
    """Parts set `per` times round each spindle: c tells which one, k which place of all."""
    out = []
    for p in around(f"{per} * na", f"(k % {per}) * {r4(360 / per)} + {first}", r, parts, more=dict(c=f"floor(k / {per})", b="c * tn + tn / 2")):
        x, y, z = p["at"]
        out.append({**p, "at": [f"ra * sin(b) + {x}", y, f"ra * cos(b) + {z}"]})
    return out


def edge(y0, y1, z0, z1, far, m, lv=MID, **k):
    """A row of lamps on both flanks of an arm, from (z0, y0) to (z1, y1)."""
    return swept(flank(far, "0", SIDE), [[0, y0, z0], [0, y1, z1]], [0, 0, 0], m, lv, fit=True, when="lit", count=2, **k)


# ------------------------------------------------------------------ the middle: column, arms, wings of light
def middle():
    """The plinth and its motor stand still; the column's sleeve, the arms, the low beams and the wings turn."""
    still = [prism(0.5, circle("(0.8)", 8, 22.5), [0, "dk + 0.25", 0], "low", ALL, round=0.03, **UP), prism(0.08, circle("(0.86)", 8, 22.5), [0, "dk + 0.04", 0], "graphite", MID, **UP), *around(8, "k * 45", "0.739", [box(0.48, 0.12, 0.03, [0, "dk + 0.3", 0.01], ["bulbs_red", "bulbs_warm"], MID, pick="k", fit=True, when="lit")])]
    ya, yb = "ya", "(ya - 0.66)"  # the arm's upper edge at the column; its lower one
    out = [solid([(0.4, "dk + 0.52"), (0.4, "dk + 0.7"), (0.28, "dk + 0.82"), (0.26, "ya - 0.86"), (0.42, "ya - 0.74"), (0.42, "ya + 0.16"), (0.3, "ya + 0.2")], [0, 0, 0], "metal", NEAR), prism("ya - dk - 0.5", circle("(0.29)", 8), [0, "(ya + dk + 0.5) / 2", 0], "metal", FROM_MID, **UP), prism(0.1, polygon(0.03, 6), ["0.35 * cos(i * 45)", "dk + 0.75", "0.35 * sin(i * 45)"], "graphite", NEAR, count=8, **UP),
           prism(0.5, polygon(0.15, 14), [0, "dk + 1.1", 0.46], "enamel_blue", NEAR, round=0.02, **UP), box(0.4, 0.3, 0.3, [0, "dk + 0.62", 0.46], "graphite", NEAR, round=0.02)]
    wedge = [("0.3", yb), ("ra + 0.3", "ya - 0.3"), ("ra + 0.3", ya), ("0.3", "ya + 0.12")]
    inset = [("0.62", "ya - 0.54"), ("ra + 0.05", "ya - 0.24"), ("ra + 0.05", "ya - 0.06"), ("0.62", "ya + 0.02")]
    side = lambda points, wide, at, m, lv=MID, **k: prism(wide, [[a, b] for a, b in points], at, m, lv, **OUT, **k)
    bolt = lambda z, y, long, high: [[f"{z} + ({long}) * {a}", f"{y} + ({high}) * {b}"] for a, b in FLASH]
    out += around("na", ARM, "0", [side(wedge, 0.34, [0, 0, 0], "metal", ALL), side(inset, 0.37, [0, 0, 0], "pa", ALL), side(bolt("ra * 0.36", "ya - 0.3", "ra * 0.42", "0.62"), 0.4, [0, 0, 0], "pb"), side(bolt("ra * 0.72", "ya - 0.2", "ra * 0.26", "0.34"), 0.4, [0, 0, 0], "pb", NEAR),
                                    edge("ya + 0.03", "ya - 0.07", 0.5, "ra + 0.25", 0.2, "bulbs_warm"), edge("ya - 0.58", "ya - 0.22", 0.5, "ra + 0.25", 0.2, "bulbs_red"), box(0.4, 0.34, 0.06, [0, "ya - 0.32", "ra + 0.3"], "pb", MID), box(0.24, 0.24, 0.03, [0, "ya - 0.27", "ra + 0.34"], "bulbs_white", MID, fit=True, when="lit"),
                                    # what ties an arm to the column, and the drum under its end
                                    box(0.1, 0.46, 0.5, [f"{SIDE} * 0.22", "ya - 0.55", 0.55], "metal", NEAR, count=2), prism(0.5, polygon(0.03, 6), [0, "ya - 0.44 + 0.22 * j", 0.62], "graphite", NEAR, count=2, turn=[0, 90, 0]), pipe(0.05, [[0, "ya - 0.52", 0.98], [0, "ya - 1.3", 0.25]], [0, 0, 0], "metal", MID, 8),
                                    prism(1.0, polygon(0.17, 18), [0, "ya - 0.82", "ra"], ["seat", "seat_b"], MID, pick="k", round=0.02, **UP), prism(0.06, polygon(0.21, 18), [0, "ya - 0.34 - 0.96 * j", "ra"], "metal", NEAR, count=2, **UP), prism(0.24, polygon(0.1, 12), [0, "ya - 1.42", "ra"], "steel", MID, **UP),
                                    # the low beams, on a tyre at their end
                                    bar(0.06, [[f"{SIDE} * 0.38", "dk + 0.62", 0.3], [f"{SIDE} * 0.16", "dk + 0.3", 1.3], [f"{SIDE} * 0.16", "dk + 0.3", "ra - 0.1"]], [0, 0, 0], "metal", MID, count=2), rod(0.03, [[f"{(-1) ** q * 0.16}", "dk + 0.3", f"lerp(1.3, ra - 0.3, {r4(q / 6)})"] for q in range(7)], [0, 0, 0], "metal", NEAR), prism(0.12, polygon(0.24, 16), [0, "dk + 0.3", "ra"], "metal", MID, **UP), prism(0.14, polygon(0.17, 14), [f"{SIDE} * 0.34", "dk + 0.17", "ra - 0.2"], "rubber", NEAR, count=2, turn=[0, 90, 0]), box(0.76, 0.05, 0.08, [0, "dk + 0.2", "ra - 0.2"], "metal", NEAR)])
    # wings of light between the arms: a board that leans out, then stands up; rows of bulbs on both its faces
    path = [[0, "ya + 0.1", 0.34], [0, "ya + 1.55", 1.9], [0, "ya + 3.3", 1.36]]
    lamp = lambda front, m, a, b, wide: swept(lit([wide / 2, front], [-wide / 2, front], 0.03) if front > 0 else lit([-wide / 2, front], [wide / 2, front], 0.03), [a, b], [0, 0, 0], m, MID, fit=True, when="lit", pick="k")
    low, high = ["bulbs_red", "bulbs_pink"], ["bulbs_warm", "bulbs_white"]
    out += around("na", "k * tn", "0", [swept(flat(0.6, 0.07), path, [0, 0, 0], "metal", MID), swept(flat(0.6, 0.09), path, [0, 0, 0], "pb", FAR), *[lamp(f, m, a, b, 0.48) for f in (0.045, -0.045) for m, a, b in ((low, path[0], path[1]), (high, path[1], path[2]))], swept([[-0.33, -0.05], [-0.29, -0.05], [-0.29, 0.05], [-0.33, 0.05]], path, [0, 0, 0], "pb", NEAR), swept([[0.29, -0.05], [0.33, -0.05], [0.33, 0.05], [0.29, 0.05]], path, [0, 0, 0], "pb", NEAR), rod(0.03, [[0, "ya + 1.49", 1.87], [0, "ya + 0.1", 1.0], [0, "ya - 0.2", 0.4]], [0, 0, 0], "metal", MID)])
    # the mast in the middle: a tall narrow pyramid with a bolt on each face, and a ball
    out += [prism(0.1, circle("(0.52)", 4 * 4), [0, "ya + 0.2", 0], "low", MID, **UP), *around(4, "k * 90", "0", [sheet(0.03, [["-0.34", "ya + 0.25", 0.34], ["0.34", "ya + 0.25", 0.34], ["0.09", "ya + 2.5", 0.09], ["-0.09", "ya + 2.5", 0.09]], [0, 0, 0], ["pa", "low"], ALL, pick="k"), prism(0.03, [[a * 0.62, b * 1.3] for a, b in FLASH], [0, "ya + 1.1", 0.24], "pb", MID, turn=[-5, 0, 0])]), solid([(0, -0.26), (0.18, -0.18), (0.26, 0), (0.18, 0.18), (0, 0.26)], [0, "ya + 2.7", 0], "pb", MID)]
    return still + moved("spin", out)


# ------------------------------------------------------------------ the crosses and their cars
FLANK = [[-0.778, 0.02, 0.08], [-0.324, -0.13, 0.12], [0.324, -0.13, 0.1], [0.67, -0.1, 0.06], [0.907, -0.06, 0.06], [0.929, 0.1, 0.06], [0.713, 0.2, 0.08], [0.367, 0.221, 0.1], [0.151, 0.357, 0.14], [0.065, 0.629, 0.16], [-0.216, 0.782, 0.12], [-0.497, 0.833, 0.1], [-0.778, 1.02, 0.05], [-0.864, 0.986, 0.05], [-0.864, 0.425, 0.12]]
BENCH = [[-0.54, 0.18], [0.13, 0.2], [0.216, 0.221], [0.13, 0.272], [-0.324, 0.255], [-0.432, 0.323], [-0.605, 0.765], [-0.67, 0.782], [-0.756, 0.731], [-0.713, 0.425]]
TUB = [[-0.756, 0.0], [-0.324, -0.1], [0.324, -0.1], [0.842, -0.06], [0.886, 0.08], [0.648, 0.2], [0.518, 0.18], [0.54, -0.02], [0.108, -0.03], [0.022, 0.16], [-0.562, 0.16], [-0.778, 0.765], [-0.864, 0.748], [-0.842, 0.255]]
YC = "dk + 0.62"  # the car's own nought: 13 cm under it begins the shell


def crosses():
    """Under each arm's end a spindle with its spider: beams to four cars, slanting struts to their two ends. The riders look along the circle."""
    hub = crossed(1, "0", [box(0.4, "ya - dk - 0.8", 0.4, [0, "dk + 0.45", 0], "metal", FAR, hide="top bottom"), box("2 * rc", 0.14, 0.14, [0, "dk + 0.45", 0], "metal", FAR), box(0.14, 0.14, "2 * rc", [0, "dk + 0.45", 0], "metal", FAR), prism(0.3, polygon(0.2, 14), [0, "dk + 0.55", 0], "metal", MID, **UP), prism("ya - dk - 2.2", polygon(0.13, 12), [0, "(ya + dk - 0.8) / 2", 0], "metal", MID, **UP), solid([(0.3, "ya - 1.72"), (0.34, "ya - 1.66"), (0.34, "ya - 1.56"), (0.2, "ya - 1.5")], [0, 0, 0], "metal", MID)])
    beams = crossed(4, "0", [bar(0.055, [[f"{SIDE} * 0.1", "dk + 0.52", 0.15], [f"{SIDE} * 0.36", "dk + 0.44", "rc - 0.6"], [f"{SIDE} * 0.36", "dk + 0.44", "rc + 0.5"]], [0, 0, 0], "metal", MID, count=2), pipe(0.045, [[f"{SIDE} * 0.1", "ya - 1.66", 0.24], [f"{SIDE} * 0.5", "dk + 0.76", "rc - 0.86"]], [0, 0, 0], "metal", MID, 8, count=2), box(1.2, 0.1, 0.1, [0, "dk + 0.7", "rc - 0.86"], "metal", MID), box(0.86, 0.06, 0.08, [0, "dk + 0.41", "rc + 0.42"], "metal", NEAR),
                             swept(lit([0.06, 0.03], [-0.06, 0.03]), [[0, "ya - 1.62", 0.3], [0, "dk + 0.86", "rc - 0.84"]], [0, 0, 0], ["bulbs_red", "bulbs_warm"], MID, fit=True, when="lit", pick="k")])
    hues, by = ["seat", "seat_b"], "c + k"
    body = [prism(0.13, FLANK, [0, YC, f"{SIDE} * 0.7"], hues, NEAR, count=2, pick=by, round=0.045), prism(1.28, TUB, [0, YC, 0], hues, NEAR, pick=by), prism(1.53, [[-0.8, -0.05], [0.9, -0.06], [0.9, 0.12], [0.32, 0.23], [0.1, 0.32], [-0.32, 0.36], [-0.6, 0.86], [-0.86, 0.94]], [0, YC, 0], hues, FROM_MID, pick=by),
            prism(0.42, BENCH, [0, YC, "(j - 1) * 0.43"], "gold_", NEAR, count=3, round=0.03), prism(1.2, [[-0.32, 0.36], [0.1, 0.32], [0.16, 0.38], [-0.26, 0.44], [-0.54, 0.88], [-0.6, 0.86]], [0, YC, 0], "gold_", [1, 1]),
            prism(0.02, [[-0.68, 0.32], [-0.42, 0.18], [-0.02, 0.18], [0.02, 0.38], [-0.16, 0.56], [-0.48, 0.64], [-0.7, 0.76]], [0, YC, f"{SIDE} * 0.768"], "bulbs_red", MID, count=2, fit=True, when="lit"), pipe(0.02, [[-0.74, 0.27, 0], [-0.44, 0.09, 0], [0.08, 0.1, 0], [0.12, 0.4, 0], [-0.12, 0.65, 0], [-0.48, 0.73, 0], [-0.76, 0.87, 0], [-0.74, 0.28, 0]], [0, YC, f"{SIDE} * 0.77"], "enamel_cream", NEAR, 5, count=2),
            box(0.03, 0.13, 0.4, [-0.858, f"{YC} + 0.3", f"{SIDE} * 0.4"], "signal_red", NEAR, count=2), box(0.02, 0.12, 1.2, [-0.858, f"{YC} + 0.52", 0], "bulbs_warm", MID, fit=True, when="lit"), pipe(0.02, [[-0.8, 0.73, -0.56], [-0.84, 0.92, -0.52], [-0.84, 0.92, 0.52], [-0.8, 0.73, 0.56]], [0, YC, 0], "steel", NEAR, 7)]
    lap = [pipe(0.026, [[0.16, 0.3, -0.62], [0.36, 0.52, -0.6], [0.36, 0.52, 0.6], [0.16, 0.3, 0.62]], [0, YC, 0], "guard", MID, 6), prism(1.02, polygon(0.052, 8), [0.36, f"{YC} + 0.52", 0], "leather_black", NEAR)]
    return moved("cross", hub, beams, crossed(4, "rc", body)) + moved("bars", crossed(4, "rc", lap))


# ------------------------------------------------------------------ the ground: deck, fence, steps, masts
def deck():
    """A many-sided deck of chequer plate with a painted ring for each path of the cars, a skirt, a fence of bold slanting beams, bent masts with lamps."""
    nook = "k == 0 || k == 1 || k == nb - 1"  # the booth's bay and the two ways beside it
    out = around("nb", "k * tb", "0", [part("prism", "steel_tread", ALL, [0, "dk - 0.04", 0], size=[0.08], points=[[0, 0], ["wb / 2", "0 - ri"], ["0 - wb / 2", "0 - ri"]][::-1], turn=[-90, 0, 0])])
    out += [solid(square("ra + re + 0.35", "ra + re + 0.45", "dk + 0.001", "dk + 0.008"), [0, 0, 0], "safety_yellow", MID), prism(0.008, star("(ra * 0.9)", 0.5, 8), [0, "dk + 0.005", 0], "pa", MID, **UP), prism(0.008, star("(ra * 0.62)", 0.5, 8, 112.5), [0, "dk + 0.011", 0], "pb", MID, **UP)]
    out += around("nb", "k * tb", "ri", [box("wb - 0.02", "dk - 0.1", 0.04, [0, 0.02, 0], "pa", ALL, hide="back"), box("wb - 0.02", 0.1, 0.02, [0, "dk * 0.32", 0.025], "pb", MID, hide="back"), box("wb - 0.02", 0.12, 0.03, [0, "dk - 0.14", 0.03], "bulbs_warm", MID, fit=True, when="lit")])
    # a bay of the fence: a board with diamonds at its foot, one long blue beam across, a V and an A in two colours, pickets behind
    e, p_ = "(wb / 2 - 0.16)", "(ri - 0.16)"
    beam = lambda a, b, m, z, t=0.075: swept(flat(0.05, 2 * t), [[a[0], f"dk + {a[1]}", 0], [b[0], f"dk + {b[1]}", 0]], [0, 0, z], m, MID)
    many = 12
    bay = [box("wb - 0.3", 0.34, 0.05, [0, "dk + 0.06", 0.02], "low", MID), prism(0.02, [["-0.2", 0], [0, -0.12], ["0.2", 0], [0, 0.12]], ["(j * 2 - 1) * wb * 0.2", "dk + 0.23", 0.05], ["pb", "pa"], MID, count=2, pick="j"),
           beam([f"0 - {e}", 1.02], [e, 0.5], "enamel_blue", 0.035), beam([f"0 - {e}", 0.98], ["0 - wb * 0.2", 0.42], "pa", 0.0), beam(["0 - wb * 0.2", 0.42], ["wb * 0.02", 0.84], "pa", 0.0), beam(["wb * 0.06", 0.42], ["wb * 0.26", 1.02], "pb", 0.0), beam(["wb * 0.26", 1.02], [e, 0.42], "pb", 0.0),
           swept(polygon(0.014, 3), [[f"(wb - 0.3) * {r4((q + 0.5) / many - 0.5)}", y, 0] for q in range(many) for y in ((0.36, 1.06) if q % 2 == 0 else (1.06, 0.36))], [0, "dk", -0.05], "metal", NEAR), box("wb - 0.26", 0.05, 0.08, [0, "dk + 1.05", -0.03], "metal", MID)]
    out += on(f"!({nook})", around("nb", "k * tb", p_, bay))
    out += around("nb", "(k + 0.5) * tb", f"({p_} / cos(tb / 2))", [box(0.26, 1.24, 0.14, [0, "dk", 0], "low", MID), prism(0.02, [[a * 0.2, b * 0.6] for a, b in FLASH], [0, "dk + 0.68", 0.08], "pb", NEAR), box(0.12, 0.24, 0.03, [0, "dk + 0.96", 0.08], "bulbs_red", MID, fit=True, when="lit")])
    # six plumb masts behind the fence's posts, each on its own foot, none beside the ways in and out; two floodlights look in
    out += around(6, f"({MAST.format('k')}) * tb", f"({p_} / cos(tb / 2) - 0.15)", [prism(4.5, polygon(0.05, 10), [0, "dk + 2.25", 0], "graphite", MID, **UP), box(0.18, 0.03, 0.16, [0, "dk", 0], "steel", NEAR), box(0.18, 0.05, 0.14, [0, "dk + 1.0", 0.03], "graphite", NEAR), box(0.7, 0.06, 0.06, [0, "dk + 4.5", 0], "graphite", MID), box(0.28, 0.24, 0.1, [f"{SIDE} * 0.19", "dk + 4.5", -0.06], "graphite", MID, count=2, turn=[28, 0, 0]), box(0.24, 0.2, 0.02, [f"{SIDE} * 0.19", "dk + 4.49", -0.12], "bulbs_white", NEAR, count=2, turn=[28, 0, 0], when="lit")])
    # the two ways: wide steps of plate, a gate of two leaves, a board on two posts
    for text, k, hue in (("ENTER", "1", "enamel_green"), ("EXIT", "(nb - 1)", "enamel_red")):
        ways = [box("wb * 0.86", "dk / 3", 0.34, [0, "dk * (1 - j) / 3", "ri + 0.19 + 0.34 * j"], "steel_tread", MID, count=2, hide="back"), box("wb * 0.86 + 0.01", 0.03, 0.03, [0, "dk * (2 - j) / 3 - 0.028", "ri + 0.352 + 0.34 * j"], "safety_yellow", NEAR, count=2), box(0.04, "dk * 0.62", 0.7, [f"{SIDE} * wb * 0.44", 0, "ri + 0.37"], "graphite", NEAR, count=2),
                box(0.11, 2.7, 0.11, [f"{SIDE} * wb * 0.42", "dk", p_], "pb", MID, count=2, round=0.01), box("wb * 0.84 + 0.25", 0.5, 0.1, [0, "dk + 2.3", p_], hue, MID, round=0.03), box("wb * 0.84 + 0.1", 0.12, 0.05, [0, "dk + 2.83", p_], "bulbs_warm", MID, fit=True, when="lit"), *[{**q, "at": [0, "dk + 2.41", f"{p_} + 0.06"]} for q in plain_name(text, 0.28, 0, 0, 0, "enamel_cream")],
                pipe(0.026, [[0, "dk", "ri + 0.02"], [0, "dk + 0.98", "ri + 0.02"], [0, 1.1, "ri + 0.76"], [0, 0.03, "ri + 0.76"]], [f"{SIDE} * wb * 0.45", 0, 0], "metal", MID, 7, count=2)]
        leaf = [box("wb * 0.4", 0.05, 0.04, ["s * wb * 0.21", "dk + (j < 2 ? 0.14 : 1.0)", p_], "metal", MID, count=4), box("wb * 0.4", 0.46, 0.03, ["s * wb * 0.21", "dk + 0.36", p_], hue, MID, count=2), box(0.04, 0.88, 0.04, ["s * wb * (j % 2 == 0 ? 0.02 : 0.41)", "dk + 0.14", p_], "metal", NEAR, count=4)]
        out += around(1, f"{k} * tb", "0", ways)
        for half, cond in (("left", "s < 0"), ("right", "s > 0")):
            out += [{**p, "moves": f"gate_{'in' if k == '1' else 'out'}_{half}", "when": cond} for p in around(1, f"{k} * tb", "0", [{**q, "let": lets(s="(j < 2 ? -1 : 1)" if q["size"][1] == 0.88 else "(j % 2 * 2 - 1)")} for q in leaf])]
    return out


def booth():
    """The booth in the middle of the front: windows towards the ride, a cornice deep in bulbs, floodlights, and the name in an arch of lit letters."""
    z = lambda far: f"ri + {far}" if far >= 0 else f"ri - {-far}"
    wide, deep, y = 2.7, 1.5, "dk"
    mid = 0.62
    out = [box(wide + 0.1, "dk", deep + 0.1, [0, 0, z(mid)], "low", ALL, hide="bottom"), box(wide, 0.95, deep, [0, y, z(mid)], "pa", ALL, hide="bottom top"), prism(0.02, [[a * 1.5, b * 1.1] for a, b in FLASH], [0, f"{y} + 0.48", z(mid + deep / 2 + 0.012)], "pb", MID), box(wide + 0.06, 0.05, deep + 0.06, [0, f"{y} + 0.95", z(mid)], "metal", MID),
           box(0.09, 1.25, 0.09, [f"{two_} * {wide / 2 - 0.05}", f"{y} + 1.0", f"i < 2 ? {z(mid - deep / 2 + 0.05)} : {z(mid + deep / 2 - 0.05)}"], "metal", MID, count=4), box(wide - 0.18, 1.25, 0.012, [0, f"{y} + 1.0", f"i == 0 ? {z(mid - deep / 2 + 0.03)} : {z(mid + deep / 2 - 0.03)}"], "glass", MID, count=2, hide="left right top bottom"), box(0.012, 1.25, deep - 0.18, [f"{two_} * {wide / 2 - 0.03}", f"{y} + 1.0", z(mid)], "glass", MID, count=2, hide="front back top bottom"),
           prism(1.9, [[-0.24, 0], [0.24, 0], [0.24, 0.05], [-0.24, 0.16]], [0, f"{y} + 1.0", z(mid - 0.42)], "graphite", NEAR, turn=[0, 90, 0]), prism(0.03, polygon(0.035, 8), ["(i - 3) * 0.22", f"{y} + 1.13", z(mid - 0.42)], ["signal_green", "signal_amber", "signal_red"], NEAR, count=7, pick="i", turn=[-77, 0, 0]),
           # the cornice: three rows of bulbs, red, amber, red, all round
           box(wide + 0.7, 0.42, deep + 0.6, [0, f"{y} + 2.25", z(mid)], "low", ALL, round=0.01), box(wide + 0.6, 0.06, deep + 0.5, [0, f"{y} + 2.66", z(mid)], "graphite", MID)]
    for q, m in enumerate(("bulbs_red", "bulbs_warm", "bulbs_red")):
        out += [box(wide + 0.66, 0.12, 0.03, [0, f"{y} + {2.27 + 0.13 * q}", f"i == 0 ? {z(mid - deep / 2 - 0.305)} : {z(mid + deep / 2 + 0.305)}"], m, MID, count=2, fit=True, when="lit"), box(0.03, 0.12, deep + 0.56, [f"{two_} * {wide / 2 + 0.355}", f"{y} + {2.27 + 0.13 * q}", z(mid)], m, MID, count=2, fit=True, when="lit")]
    out += [box(0.42, 0.26, 0.14, [f"(i - 1.5) * 0.8", f"{y} + 2.8", z(mid + deep / 2 + 0.12)], "graphite", NEAR, count=4, turn=[-25, 0, 0]), box(0.36, 0.2, 0.02, [f"(i - 1.5) * 0.8", f"{y} + 2.83", z(mid + deep / 2 + 0.2)], "bulbs_white", NEAR, count=4, turn=[-25, 0, 0], when="lit")]
    # the letters stand on an arched frame
    text, cap, arc = "TWISTER", 0.86, 7.0
    at, whole = 0, sum(S[c][0] for c in text) + 0.4 * (len(text) - 1)
    foot = f"{y} + 3.7"
    zf = z(mid - 0.05)
    spot = lambda aim, far=0: [r4((arc + far) * si(aim)), f"{foot} + {r4((arc + far) * co(aim) - arc)}", zf]
    ends = [math.degrees((t - 0.5) * whole * cap * 1.04 / arc) for t in (0, 0.2, 0.4, 0.6, 0.8, 1)]
    for c in text:
        w, strokes = S[c]
        aim = math.degrees((at + w / 2 - whole / 2) * cap / arc)
        at += w + 0.4
        for t, stroke in enumerate(strokes):
            path = [[r4(cap * (a - w / 2)), r4(cap * b), 0] for a, b in stroke]
            for grow, thick, front, m, lv in ((0.34, 0.12, 0.06, "pb", MID), (0.24, 0.12, 0.07, "pa", MID), (0.12, 0.03, 0.09, "bulbs_warm", MID)):
                out.append(swept(facing(stroke, grow, thick, front + 0.006 * t, lamps=m == "bulbs_warm"), path, spot(aim), m, lv, turn=[0, 0, r4(-aim)], **(dict(fit=True) if m == "bulbs_warm" else {})))
    out += [box(5.2, 0.8, 0.12, [0, f"{foot} - 0.1", zf], "pb", FAR), box(wide - 0.3, 1.4, deep - 0.3, [0, f"{y} + 0.9", z(mid)], "glass_smoke", FAR, hide="top bottom")]
    frame = lambda far: [spot(a, far) for a in ends]
    out += [bar(0.035, [[p[0], p[1], 0] for p in frame(far)], [0, 0, z(mid - 0.12)], "metal", MID) for far in (0.12, 0.8)] + [rod(0.03, [[p[0], p[1], 0] for q in range(6) for p in (spot(ends[q], 0.12 if q % 2 == 0 else 0.8), spot(ends[q], 0.8 if q % 2 == 0 else 0.12))], [0, 0, z(mid - 0.12)], "metal", NEAR)]
    out += [bar(0.04, [[f"sx * {a}", f"{y} + 2.7", 0], [f"sx * {b}", f"{foot} + {h}", 0]], [0, 0, z(mid - 0.12)], "metal", MID, count=2, let=dict(sx=two_)) for a, b, h in ((0.6, 0.6, 0.1), (1.5, 2.0, -0.2))] + [bar(0.03, [["sx * 0.6", f"{y} + 2.7", 0.4 - 1.0], ["sx * 0.6", f"{foot} + 0.75", 0]], [0, 0, z(mid - 0.12)], "metal", NEAR, count=2, let=dict(sx=two_))]
    return out


twister = recipe("twister_ride", "Twister", "Market sizes: twist and scrambler rides with 3 to 6 arms, four cars to each, 2 adults or 3 children to a car, footprint 15 to 21 m for 3 and 4 arms, the middle turning 7 to 12 times a minute and the crosses the other way; arms, cars and deck taken from photographs, with people as the scale", ["w", "ya + 3.35", "w"],
    [length("w", "Diâmetro", "Diameter", 21, 18.5, 26, "r"), count("arms", "Braços (se couberem)", "Arms (if they fit)", 3, 3, 6), length("h", "Altura das luzes", "Height of the lights", 7.05, 6.75, 7.55, "y"), PAINT("metal", "Estrutura", "Structure", "enamel_cream"), PAINT("low", "Base e cabine", "Base and booth", "enamel_purple"), PAINT("pa", "Painéis", "Panels", "enamel_pink"), PAINT("pb", "Painéis, segunda cor", "Panels, second colour", "enamel_yellow"), stuff("seat", "Carros", "Cars", "enamel_orange", "paint plastic"), stuff("seat_b", "Carros, segunda cor", "Cars, second colour", "enamel_green", "paint plastic"), stuff("gold_", "Bancos", "Benches", "leather_tan", "leather fabric plastic"), PAINT("guard", "Barras", "Lap bars", "lacquer_black"), switch("lit", "Lâmpadas", "Bulbs", True)],
    [middle(), crosses(), deck(), booth()],
    dict(dk="0.6", na="min(arms, w < 21 ? 4 : w < 22.6 ? 5 : 6)", tn="360 / na", sn="sin(tn / 2)", re="min((w / 2 - 2.2 - 0.18 / sn) / (1 + 1 / sn), (w / 2 - 2.2 - 1) / 2)", ra="max((re + 0.18) / sn, re + 1)", rc="sqrt(re * re - 0.87) - 0.8", ya="h - 3.35", rd="w / 2 - 1.36", nb="2 * round(rd * 0.86)", tb="360 / nb", ri="rd * cos(tb / 2)", wb="2 * rd * sin(tb / 2)"),
    over=0.3, clear=dict(front=2), loose=True,
    moving=[dict(id="spin", name=two("Girar", "Turn"), kind="hinge", axis=[0, 1, 0], at=[0, 0, 0], open=-360, seconds=7, loop=True), dict(id="cross", **{"with": "spin"}, name=two("Cruzes de carros", "Crosses of cars"), kind="hinge", each="na", axis=[0, 1, 0], at=[f"ra * sin(i * tn + tn / 2)", 0, "ra * cos(i * tn + tn / 2)"], open=360, seconds=2.8, loop=True, on="spin"),
            dict(id="bars", name=two("Barras", "Lap bars"), kind="hinge", each="4 * na", axis=["sin(i % 4 * 90)", 0, "cos(i % 4 * 90)"], at=["ra * sin(floor(i / 4) * tn + tn / 2) + rc * sin(i % 4 * 90) + 0.16 * cos(i % 4 * 90)", "dk + 0.92", "ra * cos(floor(i / 4) * tn + tn / 2) + rc * cos(i % 4 * 90) - 0.16 * sin(i % 4 * 90)"], open=-75, seconds=1.2, on="cross", say=dict(pt=["Abrir as barras", "Fechar as barras"], en=["Open the bars", "Close the bars"])),
            *[dict(id=f"gate_{way}_{half}", name=two(f"{pt}, folha {lado}", f"{en}, {half} leaf"), kind="hinge", axis=[0, 1, 0], at=[f"(ri - 0.16) * sin({k} * tb) + {s * 0.41} * wb * cos({k} * tb)", 0, f"(ri - 0.16) * cos({k} * tb) - {s * 0.41} * wb * sin({k} * tb)"], open=88 * s, seconds=1.2) for way, pt, en, k in (("in", "Entrada", "Entrance", "1"), ("out", "Saída", "Exit", "(nb - 1)")) for half, lado, s in (("left", "esquerda", -1), ("right", "direita", 1))]],
    lights=[dict(moves="spin", at=["ra * 0.6 * sin(i * tn + tn / 2)", "ya - 1.2", "ra * 0.6 * cos(i * tn + tn / 2)"], count="na", lumens=700, kelvin=3000, when="lit"), dict(at=[f"(rd - 0.6) * sin(({MAST.format('floor(i * 2.5)')}) * tb)", "dk + 4.3", f"(rd - 0.6) * cos(({MAST.format('floor(i * 2.5)')}) * tb)"], count=3, lumens=1300, kelvin=4000, when="lit")],
    anchors=[anchor("seat", "sit", ["ra * sin(floor(i / 8) * tn + tn / 2) + (rc + (i % 2 == 0 ? -0.3 : 0.3)) * sin(floor(i / 2) % 4 * 90)", "dk + 0.94", "ra * cos(floor(i / 8) * tn + tn / 2) + (rc + (i % 2 == 0 ? -0.3 : 0.3)) * cos(floor(i / 2) % 4 * 90)"], "floor(i / 2) % 4 * 90 + 90", count="8 * na"), anchor("way_in", "stand", ["(ri - 1) * sin(tb)", "dk", "(ri - 1) * cos(tb)"], 180), anchor("operator", "hand", [0, "dk + 1.1", "ri + 0.5"], 180)],
    facts=[fact("arms", "Braços", "Arms", "na"), fact("cars", "Carros", "Cars", "4 * na"), fact("seats", "Lugares", "Seats", "8 * na"), fact("sweep", "Diâmetro da roda dos carros", "Diameter the cars sweep", "2 * (ra + re)", "m")])

if __name__ == "__main__":
    save(slim(twister))
