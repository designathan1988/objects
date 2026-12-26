"""city.rides, the fun house: two open galleries behind a painted front. In through a lion's mouth, through a turning barrel, over a moving floor, up the
stairs to the balcony and down a spiral slide. Drawn after photographs of travelling fun houses. Usage: python tools/families/ride_fun_house.py"""
import math

from lib import *
from ride_giant_pendulum import moved, solid, star
from ride_roller_coaster import PAINT, booth, co, flat, lamps_name, lit, pipe, plain_name, polygon, post, r4, rod, si, slim, swept, two_, wheel

UP = dict(turn=[-90, 0, 0])
DK, UF, TOP = 0.95, 3.3, 5.6  # the lower floor, the upper one, the roof's underside
ZW, ZB, ZC = -2.4, -3.4, -1.24  # the painted wall behind the galleries, the back, the middle of the barrel
RISERS, GOING, BARREL = 12, 0.27, 1.9
RISE = (UF - DK) / RISERS
oval = lambda rx, ry, n, y=0, first=0: [[r4(rx * co(first + q * 360 / n)), r4(y + ry * si(first + q * 360 / n))] for q in range(n)]
star_ = lambda r, tips=5, inner=0.42: [[float(a.split("*")[1]) * r, float(b.split("*")[1]) * r] for a, b in star("1", inner, tips)]


# ------------------------------------------------------------------ the lion
def lion():
    """The wing on the left: a night-blue board with a wavy edge of bulbs, and on it a laughing lion whose open mouth is the door."""
    door = [["0.86", 0], ["0.86", 2.75], ["0.74", 3.0], ["0.45", 3.17], ["0", 3.23], ["-0.45", 3.17], ["-0.74", 3.0], ["-0.86", 2.75], ["-0.86", 0]]
    edge = [[1.93, 5.75], [1.72, 6.2], [1.3, 6.42], [0.85, 6.4], [0.5, 6.62], [0.05, 6.95], [-0.5, 7.02], [-1.0, 6.82], [-1.28, 6.45], [-1.62, 6.3], [-1.9, 5.95], [-1.95, 5.5], [-1.8, 5.05], [-1.92, 4.6], [-1.95, 4.0], [-1.95, 0.35]]
    out = [prism(0.12, [[1.93, 0.02], *edge, [-1.95, 0.02], *door[::-1]], ["xm", 0, -0.06], "pb", ALL)]
    # its edge: lamps in three colours, and a rim behind them
    turns = [[1.93, 5.75], *edge[1:]]
    for q, m in enumerate(("bulbs_red", "bulbs_pink", "bulbs_green")):
        part_ = turns[q * 5:q * 5 + 6]
        out.append(swept(flat_row(part_), [[r4(a * 0.965), r4(b - 0.07), 0] for a, b in part_], ["xm", 0, 0], m, MID, fit=True, when="lit"))
    # mane: two rings of flames; ears; face with the mouth cut out of it; muzzle, nose, eyes, brows
    for ring, (n, r0, r1, first, m, z) in enumerate(((18, 1.45, 1.93, 0, "enamel_orange", 0.03), (18, 1.4, 1.74, 10, "enamel_red", 0.075))):
        for q in range(n):
            a = first + q * 360 / n
            if 235 < a % 360 < 305:
                continue
            tip, wide = (lambda r, b: [r4(r * co(b)), r4(3.3 + 1.27 * r * si(b))]), 13
            out.append(prism(0.05, [tip(r0, a - wide), tip(r1, a - 1), tip(r1, a + 1), tip(r0, a + wide)], ["xm", 0, z], m, MID))
    face = oval(1.52, 1.98, 32, 3.3, 5.625)
    right, left = [p for p in face if float(p[0]) > 0.88 and float(p[1]) < 3.3], [p for p in face if float(p[0]) < -0.88 and float(p[1]) < 3.3]
    high = [p for p in face if float(p[1]) >= 3.3]
    out.append(prism(0.1, [["0.88", 1.35], *sorted(right, key=lambda p: float(p[1])), *high, *sorted(left, key=lambda p: -float(p[1])), ["-0.88", 1.35], *[p for p in door[::-1][1:-1]]], ["xm", 0, 0.1], "enamel_yellow", ALL, round=0.02))
    out += [prism(0.08, oval(0.42, 0.42, 14), [f"xm + {two_} * 1.12", 5.1, 0.03], "enamel_orange", MID, count=2), prism(0.06, oval(0.25, 0.25, 12), [f"xm + {two_} * 1.12", 5.1, 0.08], "enamel_pink", NEAR, count=2)]
    lip = [[round(float(a) * 1.07, 3), max(DK, round(1 + (b - 1) * 1.07, 3))] for a, b in door]
    out += [swept(flat(0.17, 0.16), [[a, b, 0] for a, b in lip], ["xm", 0, 0.17], "enamel_red", ALL), prism(0.14, oval(0.52, 0.34, 18), [f"xm + {two_} * 0.46", 3.62, 0.2], "enamel_cream", MID, count=2, round=0.05), prism(0.16, [[-0.34, 0.16], [-0.28, 0.0], [-0.06, -0.2], [0.06, -0.2], [0.28, 0.0], [0.34, 0.16], [0.2, 0.24], [-0.2, 0.24]], ["xm", 4.0, 0.26], "enamel_night", MID, round=0.04),
            prism(0.02, polygon(0.035, 8), ["xm + (i < 3 ? -1 : 1) * (0.36 + 0.14 * (i % 3))", "3.56 + 0.1 * (i % 3 == 1 ? 1 : 0)", 0.275], "enamel_night", NEAR, count=6)]
    out += [prism(0.08, oval(0.34, 0.42, 20), [f"xm + {two_} * 0.56", 4.55, 0.17], "enamel_cream", MID, count=2, round=0.02), prism(0.05, oval(0.19, 0.24, 16), [f"xm + {two_} * 0.5", 4.5, 0.22], "enamel_green", MID, count=2), prism(0.04, oval(0.1, 0.13, 12), [f"xm + {two_} * 0.48", 4.48, 0.26], "enamel_night", NEAR, count=2), prism(0.02, oval(0.045, 0.045, 8), [f"xm + {two_} * 0.48 + 0.06", 4.57, 0.285], "enamel_cream", NEAR, count=2),
            prism(0.08, [[-0.36, 0.0], [0.3, 0.12], [0.34, 0.24], [0.02, 0.26], [-0.34, 0.14]], ["xm - 0.6", 4.98, 0.18], "enamel_orange", MID), prism(0.08, [[-0.3, 0.12], [0.36, 0.0], [0.34, 0.14], [-0.02, 0.26], [-0.34, 0.24]], ["xm + 0.6", 4.98, 0.18], "enamel_orange", MID)]
    # teeth under the upper lip, two of them long; they end 2.2 m over the floor
    for x, y, wide, long in ((-0.55, 3.08, 0.2, 0.2), (0.55, 3.08, 0.2, 0.2), (-0.32, 3.2, 0.22, 0.17), (0.32, 3.2, 0.22, 0.17), (-0.1, 3.25, 0.2, 0.15), (0.1, 3.25, 0.2, 0.15)):
        out.append(prism(0.08, [[-wide / 2, 0.06], [-wide / 2, -long * 0.5], [0, -long], [wide / 2, -long * 0.5], [wide / 2, 0.06]], [f"xm + {x}", y, 0.12], "enamel_cream", MID, round=0.015))
    # stars on the board
    for x, y, r, m in ((-1.55, 5.85, 0.2, "pa"), (-0.75, 6.42, 0.26, "enamel_yellow"), (0.0, 6.35, 0.17, "pa"), (0.85, 5.95, 0.2, "enamel_yellow"), (1.55, 5.8, 0.16, "enamel_cream"), (-1.65, 0.75, 0.2, "enamel_yellow"), (1.6, 0.7, 0.2, "pa"), (-1.6, 1.4, 0.14, "enamel_cream"), (1.65, 1.35, 0.15, "enamel_cream")):
        out.append(prism(0.03, star_(r), [f"xm + {x}", y, 0.015], m, NEAR))
    # the throat: red walls and a ceiling, as deep as the gallery
    out += [box(0.05, 2.2, 1.0, [f"xm + {two_} * 0.92", DK, -0.62], "enamel_red", MID, count=2), box(1.9, 0.05, 1.0, ["xm", 3.22, -0.62], "enamel_red", MID)]
    return out


def flat_row(path):
    """Which side of a strip of lamps looks to the front hangs on the way its line sets out."""
    (a0, b0), (a1, b1) = path[0], path[1]
    if abs(b1 - b0) > 0.95 * math.hypot(a1 - a0, b1 - b0):
        return lit([0.06, 0.03], [-0.06, 0.03])
    way = 1 if a1 > a0 else -1
    return lit([way * 0.03, -0.06 * way], [way * 0.03, 0.06 * way])


# ------------------------------------------------------------------ floors, walls, roof, poles, rails
def house():
    out = []
    # the lower floor leaves a pit for the barrel; the skirt with its stars and lamps
    long = "(xe - x0)"
    slab = lambda a, b, y, z0, z1, m, lv=ALL, t=0.08: box(f"{b} - ({a})", t, r4(z1 - z0), [f"({a} + {b}) / 2", r4(y - t), r4((z0 + z1) / 2)], m, lv)
    out += [slab("x0", "b0", DK, ZB, -0.12, "steel_tread"), slab("b1", "xe", DK, ZB, 0, "steel_tread"), slab("b0", "b1", 0.2, ZW, -0.1, "graphite", MID), slab("(xm - 0.85)", "(xm + 0.85)", DK, -0.13, 0.02, "steel_tread", MID)]
    out += [box(f"xe - xl", DK - 0.1, 0.05, ["(xe + xl) / 2", 0.02, -0.025], "pa", ALL), box(0.05, DK - 0.1, r4(-ZB), ["i == 0 ? x0 + 0.03 : xe - 0.03", 0.02, r4(ZB / 2)], "pa", ALL, count=2), box("xe - xl", 0.12, 0.03, ["(xe + xl) / 2", DK - 0.13, 0.015], "bulbs_warm", MID, fit=True, when="lit"), prism(0.02, star_(0.24), ["xl + (xe - xl) * (i + 0.5) / n", 0.4, 0.01], ["enamel_yellow", "enamel_turquoise", "enamel_cream"], MID, count="round((xe - xl) / 0.62)", pick="i")]
    # the upper floor, open over the stairs
    out += [slab("xl", "xe", UF, -1.26, 0, "steel_tread"), slab("x0", "xs0", UF, ZW, -1.26, "steel_tread", MID), slab("xs1", "xe", UF, ZW, -1.26, "steel_tread", MID), box("xe - xl", 0.18, 0.05, ["(xe + xl) / 2", UF - 0.18, 0.02], "pb", ALL), box("xe - xl", 0.12, 0.03, ["(xe + xl) / 2", UF - 0.15, 0.055], "bulbs_green", MID, fit=True, when="lit")]
    # the painted wall behind: rays of two colours below, stripes above; the sides, the back, the roof
    out += [box(long, r4(TOP - DK), 0.06, ["(x0 + xe) / 2", DK, ZW], "pb", ALL), box(long, r4(TOP - 0.1), 0.06, ["(x0 + xe) / 2", 0.1, r4(ZB + 0.03)], "pb", ALL), box(0.06, r4(TOP - DK), r4(ZW - ZB), ["i == 0 ? x0 + 0.03 : xe - 0.03", DK, r4((ZW + ZB) / 2)], "pb", ALL, count=2), box(0.06, r4(TOP - DK), r4(-0.12 - ZW), ["x0 + 0.03", DK, r4((ZW - 0.12) / 2)], "pb", ALL)]
    out += [box(f"{long} + 0.1", 0.08, r4(-ZB + 0.1), ["(x0 + xe) / 2", TOP, r4(ZB / 2)], "pa", ALL), prism(0.02, [[-0.1, 0], [0.1, 0], [0.42, 2.1], [-0.42, 2.1]], ["xl + (xe - xl) * (i + 0.5) / n", r4(UF + 0.05), r4(ZW + 0.04)], ["pa", "enamel_turquoise"], MID, count="round((xe - xl) / 0.9)", pick="i"), box("(xe - xl) / n * 0.5", 2.1, 0.02, ["xl + (xe - xl) * (i + 0.5) / n", r4(DK + 0.04), r4(ZW + 0.04)], ["pa", "enamel_orange"], MID, count="round((xe - xl) / 0.8)", pick="i")]
    # crooked windows on the balcony, each leaning its own way
    for q, (x, lean, wide) in enumerate((("xl + (xe - xl) * 0.12", 11, 0.86), ("xl + (xe - xl) * 0.38", -9, 0.95), ("xl + (xe - xl) * 0.64", 13, 0.84), ("xl + (xe - xl) * 0.88", -12, 0.8))):
        tilt = dict(turn=[0, 0, lean])
        y = r4(UF + 1.32 + 0.09 * (q % 2))
        ring = [[-wide / 2, -0.6], [wide / 2 + 0.08, -0.55], [wide / 2 - 0.03, 0.62], [-wide / 2 - 0.1, 0.52]]
        out += [prism(0.09, [[r4(a * 1.16), r4(b * 1.13)] for a, b in ring], [x, y, r4(ZW + 0.08)], ("enamel_cream", "enamel_yellow")[q % 2], MID, **tilt), prism(0.03, ring, [x, y, r4(ZW + 0.13)], "enamel_night", MID, when="!lit", **tilt), prism(0.03, ring, [x, y, r4(ZW + 0.13)], "bulb_warm", MID, when="lit", **tilt), prism(0.03, [[-0.03, -0.58], [0.03, -0.58], [0.03, 0.57], [-0.03, 0.57]], [x, y, r4(ZW + 0.16)], "enamel_cream", NEAR, **tilt), prism(0.03, [[-wide / 2, -0.03], [wide / 2, -0.03], [wide / 2, 0.03], [-wide / 2, 0.03]], [x, y, r4(ZW + 0.16)], "enamel_cream", NEAR, **tilt)]
    # chromed poles from floor to roof, and the rails with crossing bars; the lower one leaves no gap but the mouth
    out += [post(0.045, r4(TOP - DK), ["xl + 0.05 + (xe - xl - 0.1) * i / (n - 1)", DK, -0.09], "chrome", MID, 10, count="round((xe - xl) / 2.6) + 1"), box(0.09, r4(TOP), 0.09, ["i == 0 ? xl + 0.05 : xe - 0.05", 0, -0.09], "chrome", FAR, count=2)]
    for a, y, gap in (("xl", DK, 0), ("xl", UF, 0)):
        wide = f"((xe - {a} - 0.1) / nr)"
        place = lambda: [f"{a} + 0.05 + {wide} * (i + 0.5)", y, -0.055]
        out += [swept(flat(0.045, 0.045), [["0.03 - wr / 2", 0.1, 0], ["0.03 - wr / 2", 1.08, 0], ["wr / 2 - 0.03", 1.08, 0], ["wr / 2 - 0.03", 0.1, 0], ["0.03 - wr / 2", 0.1, 0]], place(), "chrome", MID, count="nr"), rod(0.014, [[f"(wr - 0.08) * {r4(q / 5 - 0.5)}", 0.14 if q % 2 == 0 else 1.03, 0] for q in range(6)], place(), "chrome", NEAR, count="nr"), rod(0.014, [[f"(wr - 0.08) * {r4(q / 5 - 0.5)}", 1.03 if q % 2 == 0 else 0.14, 0] for q in range(6)], place(), "chrome", NEAR, count="nr"), box("xe - xl", 0.05, 0.04, ["(xe + xl) / 2", r4(y + 1.05), -0.055], "chrome", FAR)]
    # the rail round the stairs' opening above, and at the balcony's right end behind the slide's way in
    out += [rod(0.022, [["xs1 + 0.04", UF, -2.32], ["xs1 + 0.04", UF + 1.08, -2.32], ["xs1 + 0.04", UF + 1.08, -1.24], ["xs0 + 0.05", UF + 1.08, -1.24], ["xs0 + 0.05", UF, -1.24]], [0, 0, 0], "chrome", MID), rod(0.014, [["xs1 + 0.04", UF + 0.55, -2.32], ["xs1 + 0.04", UF + 0.55, -1.24], ["xs0 + 0.05", UF + 0.55, -1.24]], [0, 0, 0], "chrome", NEAR), rod(0.011, [[f"xs0 + (xs1 - xs0) * {r4(q / 24)}", UF + (0.02 if q % 2 == 0 else 1.06), -1.24] for q in range(1, 24)], [0, 0, 0], "chrome", NEAR)]
    out += [box(0.05, 1.08, r4(-1.2 - ZW), ["xe - 0.04", UF, r4((ZW - 1.2) / 2)], "pa", MID), box(0.05, 1.08, r4(-ZW - 0.1), ["xe - 0.04", DK, r4(ZW / 2)], "pa", MID)]
    return out


def crest():
    """The wavy board along the top, edged in bulbs, with the name before it."""
    at = lambda t, y: [f"xl + (xe - xl) * {t}", y]
    top = [(0.0, 6.0), (0.06, 6.35), (0.14, 6.45), (0.22, 6.3), (0.3, 6.5), (0.42, 6.82), (0.55, 6.9), (0.68, 6.8), (0.78, 6.5), (0.86, 6.35), (0.93, 6.5), (1.0, 6.2)]
    out = [prism(0.08, [at(0, TOP), at(1, TOP), *[at(t, y) for t, y in top[::-1]]], [0, 0, -0.12], "pb", ALL)]
    line = [[*at(t, r4(y - 0.07)), 0] for t, y in top]
    out += [swept(lit([0.05, -0.06], [0.05, 0.06]), line[a:b], [0, 0, -0.1], m, MID, fit=True, when="lit") for a, b, m in ((0, 5, "bulbs_red"), (4, 9, "bulbs_pink"), (8, 12, "bulbs_red"))] + [box("xe - xl", 0.12, 0.03, ["(xe + xl) / 2", r4(TOP - 0.02), 0.0], "bulbs_warm", MID, fit=True, when="lit"), box("xe - xl", 0.2, 0.06, ["(xe + xl) / 2", r4(TOP - 0.1), -0.03], "pa", MID)]
    cap = 0.78
    mid = "(xl + (xe - xl) * 0.5"
    out += lamps_name("FUN", cap, f"{mid} - 1.92)", 5.8, 0.0, "enamel_yellow", "bulbs_warm", wide=0.12) + lamps_name("HOUSE", cap, f"{mid} + 1.18)", 5.8, 0.0, "enamel_yellow", "bulbs_warm", wide=0.12)
    out += [prism(0.03, star_(0.2), at(t, y) + [-0.06], m, NEAR) for t, y, m in ((0.05, 6.0, "enamel_yellow"), (0.13, 6.12, "pa"), (0.9, 6.05, "pa"), (0.97, 5.95, "enamel_yellow"))]
    return out


# ------------------------------------------------------------------ what one goes through
def ways():
    """The tongue on the steps; the barrel between two boards with round holes; the shaking floor; the stairs."""
    n = 5
    out = [box(1.66, r4(DK * (n - q) / n), 0.3, ["xm", 0, r4(0.17 + 0.3 * q)], "steel_tread", MID, hide="bottom back") for q in range(1, n)]
    out += [box(1.0, 0.012, 0.31, ["xm", r4(DK * (n - q) / n), r4(0.17 + 0.3 * q)], "enamel_pink", MID) for q in range(1, n)] + [box(1.0, r4(DK / n), 0.012, ["xm", r4(DK * (n - q) / n - DK / n), r4(0.326 + 0.3 * q)], "enamel_pink", MID) for q in range(1, n)] + [prism(0.012, [[-0.5, 0], [-0.5, -0.12], [-0.3, -0.36], [0, -0.44], [0.3, -0.36], [0.5, -0.12], [0.5, 0]], ["xm", 0.008, 1.53], "enamel_pink", MID, **UP), box(1.0, 0.012, 1.3, ["xm", DK, -0.48], "enamel_pink", NEAR), box(0.03, 0.014, 0.28, ["xm", f"{r4(DK)} * (4 - i) / 5 + 0.002", "0.47 + 0.3 * i"], "enamel_red", NEAR, count=4)]
    out += [pipe(0.024, [[0, DK, 0.34], [0, DK + 0.95, 0.34], [0, 1.1, 1.5], [0, 0, 1.5]], [f"xm + {two_} * 0.9", 0, 0], "chrome", MID, 8, count=2)]
    # the barrel
    hole = polygon(1.0, 28)
    yc = DK + 1.02
    board = [[-1.13, r4(DK - yc)], [1.16, r4(DK - yc)], [1.16, r4(UF - 0.09 - yc)], [-1.13, r4(UF - 0.09 - yc)]]
    out += [prism(0.05, board, ["i == 0 ? b0 - 0.03 : b1 + 0.03", r4(yc), ZC], ["pa", "enamel_turquoise"], ALL, turn=[0, -90, 0], holes=[hole], count=2, pick="i"), wheel(0.09, 0.1, [f"i < 2 ? b0 + 0.4 : b1 - 0.4", r4(yc - 1.155 * co(35)), f"{ZC} + {two_} * {r4(1.155 * si(35))}"], "rubber", NEAR, count=4, turn=[0, 90, 0]), box(0.3, r4(yc - 1.155 * co(35) - 0.2), 0.12, [f"i < 2 ? b0 + 0.4 : b1 - 0.4", 0.2, f"{ZC} + {two_} * {r4(1.155 * si(35))}"], "graphite", NEAR, count=4)]
    out += [swept(lit([0.0, 0.05], [0.0, 0.17]), [[0, r4(1.0 * co(q * 15)), r4(1.0 * si(q * 15))] for q in range(25)], ["b0 - 0.09", r4(yc), ZC], "bulbs_warm", NEAR, fit=True, when="lit")]
    staves = 20
    out += moved("spin", box(BARREL - 0.12, 0.035, r4(2 * 1.04 * math.tan(math.pi / staves)), [f"(b0 + b1) / 2", f"{r4(yc)} + 1.0375 * cos(i * {360 / staves}) - 0.0175", f"{ZC} + 1.0375 * sin(i * {360 / staves})"], ["enamel_red", "enamel_cream", "enamel_red", "enamel_yellow"], ALL, count=staves, pick="i", turn=[f"i * {360 / staves}", 0, 0]), solid([(1.02, -0.05), (1.085, -0.05), (1.085, 0.05), (1.02, 0.05), (1.02, -0.05)], ["b0 + 0.4 + (b1 - b0 - 0.8) * i", r4(yc), ZC], "steel", NEAR, count=2, turn=[0, 0, 90]))
    # the shaking floor: two ribbed plates that slide against each other
    out += moved("boards", box(1.6, 0.035, 0.5, ["(m0 + m1) / 2", r4(DK + 0.012), "-0.43 - 0.54 * i"], ["enamel_yellow", "enamel_turquoise"], MID, count=2, pick="i"), box(0.04, 0.015, 0.46, ["(m0 + m1) / 2 - 0.7 + 0.2 * (i % 8)", r4(DK + 0.046), "-0.43 - 0.54 * floor(i / 8)"], "graphite", NEAR, count=16)) + [prism(1.08, [[-0.12, 0], [0.12, 0], [0.12, 0.04]], ["m0 - 0.19", DK, -0.7], "safety_yellow", NEAR), prism(1.08, [[-0.12, 0], [0.12, 0], [-0.12, 0.04]], ["m1 + 0.19", DK, -0.7], "safety_yellow", NEAR)]
    # the stairs, up to the left behind the lower gallery
    zs = (-2.3 - 1.36) / 2
    out += [box(GOING + 0.02, 0.04, 0.9, [f"xs1 - {GOING} * (i + 0.5)", f"{DK} + {r4(RISE)} * (i + 1) - 0.04", r4(zs)], "steel_tread", MID, count=RISERS - 1), box(0.03, 0.042, 0.9, [f"xs1 - {GOING} * i - 0.005", f"{DK} + {r4(RISE)} * (i + 1) - 0.041", r4(zs)], "safety_yellow", NEAR, count=RISERS - 1)]
    out += [sheet(0.05, [["xs1 + 0.05", DK, 0], ["xs1 - 0.25", DK, 0], ["xs0 - 0.02", UF - 0.3, 0], ["xs0 - 0.02", UF - 0.02, 0]], [0, 0, f"i == 0 ? {r4(zs - 0.47)} : {r4(zs + 0.47)}"], "pa", MID, count=2), pipe(0.022, [["xs1", DK, 0], ["xs1", DK + 0.95, 0], ["xs0 + 0.12", UF + 0.75, 0]], [0, 0, r4(zs + 0.47)], "chrome", MID, 8), rod(0.011, [[f"xs1 - {GOING} * {q}", r4(DK + RISE * q + (0.1 if (q % 2) == 0 else 0.95)), 0] for q in range(1, RISERS - 1)], [0, 0, r4(zs + 0.47)], "chrome", NEAR)]
    return out


def slide():
    """A spiral slide round a striped column: from the balcony's right end one turn and three quarters down, and out to the front."""
    steps, turn, y0, y1, r0, r1 = 21, 30, UF - 0.02, 0.42, 0.36, 1.12
    zc = r4(-0.68 - 0.74)
    drop = (y0 - y1) / steps
    # corner k of the chute: angle from the front towards the right, height
    spot = lambda k, r, up: [f"xc + {r} * sin({turn} * ({k}))", f"{r4(y0)} - {r4(drop)} * ({k}) + {up}", f"{zc} + {r} * cos({turn} * ({k}))"]
    hues = ["enamel_red", "enamel_cream"]
    out = [sheet(0.03, [spot("i", r0, 0.02), spot("i", r1, 0), spot("i + 1", r1, 0), spot("i + 1", r0, 0.02)], [0, 0, 0], hues, ALL, count=steps, pick="i"), sheet(0.03, [spot("i", r1, 0), spot("i", r1 + 0.05, 0.34), spot("i + 1", r1 + 0.05, 0.34), spot("i + 1", r1, 0)], [0, 0, 0], hues, MID, count=steps, pick="i"), sheet(0.03, [spot("i", r0, 0.02), spot("i + 1", r0, 0.02), spot("i + 1", r0 - 0.03, 0.26), spot("i", r0 - 0.03, 0.26)], [0, 0, 0], hues, NEAR, count=steps, pick="i"),
           swept(polygon(0.03, 6), [[f"xc + {r1 + 0.05} * {r4(si(turn * k))}", r4(y0 - drop * k + 0.34), f"{zc} + {r4((r1 + 0.05) * co(turn * k))}"] for k in range(steps + 1)], [0, 0, 0], "enamel_yellow", MID)]
    # the column in rings of two colours, arms that carry the chute, a hat with a star
    high = UF + 1.5
    out += [prism(r4(high / 12), polygon(0.17, 14), ["xc", f"{r4(high / 12)} * (i + 0.5)", zc], hues, MID, count=12, pick="i", **UP), box(0.3, high, 0.3, ["xc", 0, zc], "enamel_red", FAR), prism(0.06, polygon(0.5, 16), ["xc", 0.03, zc], "graphite", MID, **UP), rod(0.03, [["xc", f"{r4(y0 - 0.1)} - {r4(drop)} * (i * 3 + 1.5)", zc], [f"xc + 1.05 * sin({turn} * (i * 3 + 1.5))", f"{r4(y0 - 0.07)} - {r4(drop)} * (i * 3 + 1.5)", f"{zc} + 1.05 * cos({turn} * (i * 3 + 1.5))"]], [0, 0, 0], "graphite", NEAR, count=7), solid([(0, high - 0.02), (0.75, high - 0.02), (0.78, high + 0.05), (0.3, high + 0.4), (0.05, high + 0.75), (0, high + 0.75)], ["xc", 0, zc], "pa", MID), prism(0.06, star_(0.26), ["xc", high + 0.95, zc], "enamel_yellow", MID)]
    # the way onto it: a landing with rails; the run-out to the front, a mat
    out += [box("xc - xe", 0.05, 0.8, ["(xc + xe) / 2", UF - 0.07, -0.68], "steel_tread", MID), rod(0.022, [["xe - 0.04", UF, 0], ["xe - 0.04", UF + 1.0, 0], ["xc + 0.1", UF + 1.0, 0], ["xc + 0.1", UF, 0]], [0, 0, -0.26], "chrome", MID), rod(0.011, [[f"lerp(xe, xc + 0.05, {r4(q / 8)})", UF + (0.03 if q % 2 == 0 else 0.98), 0] for q in range(9)], [0, 0, -0.26], "chrome", NEAR)]
    xo, z1 = f"(xc - {(r0 + r1) / 2})", 1.0
    zc_ = float(zc)
    out += [box(r4(r1 - r0), 0.03, r4(z1 - zc_), [xo, y1 - 0.02, r4((z1 + zc_) / 2)], "enamel_red", MID), sheet(0.03, [[f"{two_} * {r4((r1 - r0) / 2)}", y1, zc_], [f"{two_} * {r4((r1 - r0) / 2)}", y1, z1], [f"{two_} * {r4((r1 - r0) / 2 + 0.02)}", y1 + 0.18, z1 - 0.1], [f"{two_} * {r4((r1 - r0) / 2 + 0.04)}", y1 + 0.32, zc_]], [xo, 0, 0], "enamel_yellow", MID, count=2), box(0.06, y1 - 0.02, 0.06, [f"{xo} + {two_} * 0.3", 0, "i < 2 ? 0.8 : -0.5"], "graphite", MID, count=4), box(1.0, 0.06, 1.1, [xo, 0, z1 + 0.6], "enamel_blue", MID, round=0.02)]
    return out


# ------------------------------------------------------------------ the ground
def yard():
    """A low fence along the front with the ways in and out, and the booth."""
    zf, out = 3.35, []
    bay = [rod(0.022, [["0.03 - wf / 2", 0.12, 0], ["0.03 - wf / 2", 1.05, 0], ["wf / 2 - 0.03", 1.05, 0], ["wf / 2 - 0.03", 0.12, 0], ["0.03 - wf / 2", 0.12, 0]], [0, 0, 0], "chrome", MID), rod(0.01, [[f"(wf - 0.1) * {r4(q / 14 - 0.5)}", 0.14 if q % 2 == 0 else 1.03, 0] for q in range(15)], [0, 0, 0], "chrome", NEAR), box("wf - 0.1", 0.3, 0.02, [0, 0.4, 0.015], "pa", MID)]
    front = lambda p: {**p, "at": [f"fx0 + wf * (i + 0.5)", p["at"][1], r4(zf + (p["at"][2] or 0))], "count": "nf"}
    out += [front(p) for p in bay] + [box(0.07, 1.15, 0.07, ["fx0 + wf * i", 0, zf], "pb", MID, count="nf + 1"), box("fx1 - fx0", 0.05, 0.04, ["(fx0 + fx1) / 2", 1.03, zf], "chrome", FAR)]
    side = [swept(flat(0.045, 0.045), [[0, 0.12, 0.05], [0, 1.05, 0.05], [0, 1.05, 3.3], [0, 0.12, 3.3], [0, 0.12, 0.05]], [f"{two_} * (w / 2 - 0.05)", 0, 0], "chrome", MID, count=2), rod(0.01, [[0, 0.14 if q % 2 == 0 else 1.03, r4(0.1 + 3.15 * q / 30)] for q in range(31)], [f"{two_} * (w / 2 - 0.05)", 0, 0], "chrome", NEAR, count=2)]
    out += side
    for a, b in (("x0 + 0.05", "xm - 0.8"), ("xc + 0.06", "w / 2 - 0.05")):  # the short lengths outside the ways
        out += [box(f"{b} - ({a})", 0.045, 0.045, [f"({a} + {b}) / 2", f"i == 0 ? 0.1 : 1.03", zf], "chrome", MID, count=2), rod(0.01, [[f"lerp({a}, {b}, {r4(q / 10)})", 0.14 if q % 2 == 0 else 1.03, zf] for q in range(11)], [0, 0, 0], "chrome", NEAR), box(0.07, 1.15, 0.07, [b if "xm" in b else a, 0, zf], "pb", MID)]
    for text, x, hue in (("ENTER", "fx0 + wf / 2", "enamel_green"), ("EXIT", "fx1 - wf / 2", "enamel_red")):
        out += [box("min(1.3, wf - 0.1)", 0.44, 0.06, [x, 0.82, zf + 0.03], hue, MID, round=0.02), box("min(1.3, wf - 0.1)", 0.12, 0.04, [x, 1.27, zf + 0.03], "bulbs_warm", MID, fit=True, when="lit"), *plain_name(text, 0.24, x, 0.92, zf + 0.065, "enamel_cream")]
    out += booth("(xe - 1.3)", 0, 1.75)
    return out


house_ = recipe("fun_house", "Fun house", "Market sizes: travelling fun house on a trailer 10 to 14 m long and 3.5 m deep with two galleries, floor about 1 m up, storeys of 2.3 m, barrel of 2 m that turns 6 to 10 times a minute, stairs of 27 by 20 cm, spiral slide of 1.5 m; galleries, crest, barrel and slide taken from photographs, the lion is our own", ["w", 7.1, 6.8],
    [length("w", "Comprimento", "Length", 13.5, 12.6, 17, "x"), PAINT("pa", "Frente", "Front", "enamel_pink"), PAINT("pb", "Frente, segunda cor", "Front, second colour", "enamel_purple"), switch("lit", "Lâmpadas", "Bulbs", True)],
    [lion(), house(), crest(), ways(), slide(), yard()],
    dict(x0="0 - w / 2", xe="w / 2 - 2.5", xm="x0 + 1.95", xl="x0 + 3.9", b0="xl + 0.35", b1=f"b0 + {BARREL}", xs1="xe - 0.85", xs0=f"xs1 - {r4(GOING * (RISERS - 1))}", m0="(b1 + xe) / 2 - 1.3", m1="m0 + 1.9", xc="xe + 1.27", nr="round((xe - xl) / 1.25)", wr="(xe - xl - 0.1) / nr", fx0="xm + 0.8", fx1="xc - 1.54", nf="round((fx1 - fx0) / 1.5)", wf="(fx1 - fx0) / nf"),
    fixed="yz", over=0.3, loose=True, clear=dict(front=1.5),
    moving=[dict(id="spin", name=two("Girar o barril", "Barrel turning"), kind="hinge", axis=[1, 0, 0], at=[0, r4(DK + 1.02), ZC], open=360, seconds=8, loop=True), dict(id="boards", **{"with": "spin"}, name=two("Piso que treme", "Shaking floor"), kind="slide", each=2, axis=[1, 0, 0], open="i == 0 ? 0.12 : -0.12", seconds=1.6, loop=True, sway=True)],
    lights=[dict(at=["xl + (xe - xl) * (i % 2 + 0.5) / 2", "i < 2 ? 2.9 : 5.3", -0.9], count=4, lumens=700, kelvin=3000, when="lit"), dict(at=["xm", 3.6, 2.4], lumens=900, kelvin=3000, when="lit")],
    anchors=[anchor("way_in", "stand", ["xm", DK, -1.2], 180), anchor("balcony", "stand", ["(xl + xe) / 2", UF, -0.6], 0), anchor("way_out", "stand", ["xc - 0.74", 0, 2.3], 0)],
    facts=[fact("steps", "Degraus", "Steps", str(5 + RISERS)), fact("balcony", "Altura da varanda", "Height of the balcony", str(UF), "m")])

if __name__ == "__main__":
    save(slim(house_))
