"""city.rides, the tea cups ("xícara maluca"): a turning floor round a giant pot, three turntables let into it, cups that turn on them. Made from photographs.
A cup is drawn about the middle of its saucer: its doorway looks to +z, away from the middle of its turntable. Usage: python tools/families/ride_tea_cups.py"""
import math

from lib import *
from parts import on
from ride_chair_swing import bulbs, eased, oval, ring, rod
from ride_enterprise import cabin
from ride_letters import plate
from ride_octopus import acw, flat_on, star, turned

PAINT = lambda id, pt, en, d, when=None: stuff(id, pt, en, d, "paint metal", when)
R4 = lambda x: round(x, 4)
rad = math.radians
co, si = (lambda a: R4(math.cos(rad(a)))), (lambda a: R4(math.sin(rad(a))))
A = lambda i: f"({i}) * 120"
MIDDLE = lambda k: (f"rt * sin({A(f'floor({k} / nd)')})", f"rt * cos({A(f'floor({k} / nd)')})")  # where the turntable of cup k has its middle
YAW = lambda k: f"({A(f'floor({k} / nd)')} + ({k} % nd) * 360 / nd)"  # which way the doorway of cup k looks


def along(profile, y):
    """The radius of a turned body at a height, from its outline (radius, y) told from the foot up."""
    for (r0, y0), (r1, y1) in zip(profile, profile[1:]):
        if y0 <= y <= y1 and y1 > y0:
            return r0 + (r1 - r0) * (y - y0) / (y1 - y0)
    return profile[-1][0]


def wave(profile, y, high, many, steps, first=0.0, span=360.0, out=0.0, sx=None, sy=None, y0=None):
    """A line that runs in waves round a turned body: `many` crests, `steps` points to a crest. sx, sy, y0: formulas that size it."""
    total = round(many * steps)
    pts = []
    for q in range(total + 1):
        a, h = first + span * q / total, y + high * math.cos(2 * math.pi * q / steps)
        r = along(profile, h) + out
        x, z = R4(r * math.sin(rad(a))), R4(r * math.cos(rad(a)))
        pts.append([x, R4(h), z] if sx is None else [f"{x} * {sx}", f"{y0} + {R4(h)} * {sy}", f"{z} * {sx}"])
    if span == 360.0:
        pts[-1] = list(pts[0])
    else:  # it ends level: a short piece at the height of the crest
        for end, a in ((0, first), (-1, first + span)):
            h, b = y + high, a + (4 if end == 0 else -4)
            r = along(profile, h) + out
            pts.insert(len(pts) - 1 if end else 1, [R4(r * math.sin(rad(b))), R4(h), R4(r * math.cos(rad(b)))])
    return pts


def glaze(tall, slope, thick=0.014):
    """The section of a band of glaze whose edge follows a wave: it hangs `tall` below the line, or stands on it where `tall` is below nought."""
    s = slope * tall
    q = [[R4(thick - s), R4(-tall)], [thick, 0], [R4(-0.04 - s / 2), R4(-tall / 2)]]
    return q if tall > 0 else q[::-1]


def smooth(pts, n):
    """More points on the same line: a curve through them all."""
    out = []
    for k in range(len(pts) - 1):
        a, b, c, d = pts[max(k - 1, 0)], pts[k], pts[k + 1], pts[min(k + 2, len(pts) - 1)]
        for q in range(n):
            u = q / n
            out.append(tuple(R4(0.5 * (2 * b[x] + (c[x] - a[x]) * u + (2 * a[x] - 5 * b[x] + 4 * c[x] - d[x]) * u * u + (3 * b[x] - a[x] - 3 * c[x] + d[x]) * u ** 3)) for x in range(len(b))))
    return out + [tuple(pts[-1])]


# ------------------------------------------------------------------ a cup on its saucer
FOOT = [(0.42, 0.03), (0.38, 0.13)]
BOWL = [(0.37, 0.13), (0.55, 0.215), (0.69, 0.41), (0.8, 0.72), (0.845, 0.95), (0.88, 1.14)]
SILL, HALF, TOP = 0.41, 19.0, 1.14  # how high the doorway begins, half its angle, the rim
RS = 1.2  # the saucer's radius: the handle ends inside it, so that two cups never meet
cut = lambda y0, y1: [(along(BOWL, y0), y0), *[p for p in BOWL if y0 < p[1] < y1], (along(BOWL, y1), y1)]
round_ = lambda pts, m, lv, pick="k % 6", half=HALF: lathe([[R4(r), R4(y)] for r, y in pts], [0, 0, 0], m, lv, sweep=360 - 2 * half, turn=[0, 270 + half, 0], **({"pick": pick} if isinstance(m, list) else {}))
door_at = lambda y, side, d=0.0: [R4((along(BOWL, y) + d) * math.sin(rad(side * HALF))), R4(y), R4((along(BOWL, y) + d) * math.cos(rad(HALF)))]
TREAD = ["tread_red", "deck_teal", "tread_yellow", "tread_purple", "tread_green", "tread_orange"]
MAIN = ["enamel_red", "enamel_turquoise", "enamel_yellow", "enamel_purple", "enamel_green", "enamel_orange"]
EDGE = ["enamel_pink", "enamel_yellow", "enamel_orange", "enamel_pink", "enamel_yellow", "enamel_red"]
LINING = ["glaze_rose", "glaze_sky", "glaze_lemon", "glaze_lilac", "glaze_mint", "glaze_peach"]
HANDLE = smooth([(-0.875, 0.98, 0), (-0.98, 1.05, 0), (-1.12, 0.94, 0), (-1.11, 0.72, 0), (-0.94, 0.55, 0), (-0.72, 0.47, 0)], 2)
SPLIT, WY, WH = 0.585, 0.675, 0.085  # where the two colours part under the glaze, the middle of the wavy line, how high its waves are
cup = [
    # saucer: dished, its rim in the edge colour, a thin tread plate that lies on the rim and on the foot of the cup, under the doorway
    lathe([[0.6, 0.005], [RS, 0.145], [1.02, 0.1]], [0, 0, 0], EDGE, NEAR, pick="k % 6"), lathe([[1.02, 0.1], [0.66, 0.045], [0.4, 0.045]], [0, 0, 0], "glaze", NEAR), lathe([[RS, 0.13], [0.5, 0.045]], [0, 0, 0], EDGE, FROM_MID, pick="k % 6"),
    prism(0.52, acw([(0.42, 0.165), (1.12, 0.135), (1.17, 0.135), (1.17, 0.157), (1.12, 0.165), (0.42, 0.195)]), [0, 0, 0], TREAD, NEAR, turn=[0, -90, 0], pick="k % 6"),
    # the body: foot, bowl in two colours, rolled rim, lining
    lathe([[r, y] for r, y in FOOT], [0, 0, 0], EDGE, NEAR, pick="k % 6"), lathe([[R4(r), R4(y)] for r, y in cut(0.13, SILL)], [0, 0, 0], MAIN, NEAR, pick="k % 6"), round_(cut(SILL, SPLIT), MAIN, NEAR), round_(cut(SPLIT, TOP), "glaze", NEAR),
    round_([(0.865, 1.085), (0.912, 1.14), (0.88, 1.18), (0.832, 1.14)], EDGE, NEAR), round_([(0.835, 1.14), (0.77, 0.75), (0.52, 0.22)], LINING, NEAR),
    # the wavy line between the colours, lamps under the rim
    part("tube", MAIN, NEAR, (0, 0, 0), points=glaze(0.2, 0.34, 0.022), path=wave(BOWL, WY, WH, 6, 7, HALF, 360 - 2 * HALF), pick="k % 6"), rod(0.018, wave(BOWL, WY, WH, 6, 7, HALF, 360 - 2 * HALF, 0.02), EDGE, lv=NEAR, sides=3, pick="k % 6"),
    part("tube", "bulbs_warm", NEAR, (0, 0, 0), points=[[-0.012, -0.06], [0.022, -0.055], [0.034, 0.06], [0.002, 0.06]], path=[[R4(along(BOWL, 0.985) * math.sin(rad(a))), 0.985, R4(along(BOWL, 0.985) * math.cos(rad(a)))] for a in [HALF + (360 - 2 * HALF) * q / 18 for q in range(19)]], fit=True, when="lit"),
    # the doorway: its frame, the floor inside, the bench all round, the wheel on its post
    rod(0.026, [door_at(TOP + 0.02, -1, -0.02), door_at(0.76, -1, -0.02), door_at(SILL, -1, -0.02), [0, SILL, R4(along(BOWL, SILL) - 0.02)], door_at(SILL, 1, -0.02), door_at(0.76, 1, -0.02), door_at(TOP + 0.02, 1, -0.02)], EDGE, lv=NEAR, pick="k % 6"), flat_on(0.03, [[0.5 * x, 0.5 * y] for x, y in oval(16)], 0.23, "rubber", NEAR),
    lathe([[0.44, 0.26], [0.43, 0.57], [0.73, 0.6]], [0, 0, 0], "leather_black", NEAR, sweep=292, turn=[0, 304, 0]), prism(0.52, [[0.055 * x, 0.055 * y] for x, y in oval(6)], [0, 0.5, 0], "chrome", NEAR, turn=[-90, 0, 0]), flat_on(0.045, [[0.28 * x, 0.28 * y] for x, y in oval(16)], 0.76, "glaze", NEAR), flat_on(0.03, [[0.31 * x, 0.31 * y] for x, y in oval(16)], 0.75, EDGE, NEAR, pick="k % 6"), flat_on(0.012, star(0.19, 0.45, 5), 0.802, MAIN, NEAR, pick="k % 6"),
    # the handle
    rod(0.055, HANDLE, EDGE, lv=NEAR, sides=8, pick="k % 6"), rod(0.05, [[-0.76, 0.86, 0], [-1.1, 0.9, 0], [-1.1, 0.62, 0], [-0.7, 0.42, 0]], EDGE, lv=[1, 1], pick="k % 6"),
    # farther off
    round_([(0.4, 0.05), (0.75, 0.56)], MAIN, [1, 1]), round_([(0.75, 0.56), (0.8, 0.72), (0.88, 1.16)], "glaze", [1, 1]), round_([(0.86, 1.16), (0.6, 0.3)], LINING, [1, 1]), part("tube", MAIN, [1, 1], (0, 0, 0), points=glaze(0.2, 0.34, 0.03), path=wave(BOWL, WY, WH, 6, 3, HALF, 360 - 2 * HALF), pick="k % 6"), lathe([[0.42, 0.24], [0.42, 0.58], [0.74, 0.58]], [0, 0, 0], "leather_black", [1, 1], sweep=292, turn=[0, 304, 0]), flat_on(0.05, [[0.28 * x, 0.28 * y] for x, y in oval(8)], 0.76, "glaze", [1, 1]),
    lathe([[0.45, 0.05], [0.77, 0.63]], [0, 0, 0], MAIN, FAR, pick="k % 6"), lathe([[0.77, 0.63], [0.88, 1.16]], [0, 0, 0], "glaze", FAR), lathe([[0.88, 1.16], [0.5, 0.6]], [0, 0, 0], LINING, FAR, pick="k % 6")]
HINGE = door_at(0.76, -1, -0.03)
DW = -2 * HINGE[0] - 0.05
door = [rod(0.016, eased([[0.02, 0.46, 0], [DW, 0.46, 0], [DW, 1.0, 0], [0.02, 1.0, 0], [0.02, 0.46, 0]], 0.07, 1), "chrome", lv=NEAR), rod(0.01, [[R4(DW * 0.35), 0.46, 0], [R4(DW * 0.35), 1.0, 0]], "chrome", lv=NEAR, sides=3), rod(0.01, [[R4(DW * 0.68), 0.46, 0], [R4(DW * 0.68), 1.0, 0]], "chrome", lv=NEAR, sides=3), box(R4(DW - 0.08), 0.1, 0.02, [R4(DW / 2), 0.68, 0], "glaze", NEAR)]


def in_colours(parts):
    """Every cup in a colour of its own, or all in the colours chosen."""
    out, chosen = [], {id(MAIN): "one_", id(TREAD): "one_", id(EDGE): "edge_", id(LINING): "glaze_rose"}
    for p in flat_list(parts):
        if isinstance(p["material"], list) and id(p["material"]) in chosen:
            out += [{**p, "when": "paint == 0"}, {**{a: b for a, b in p.items() if a != "pick"}, "material": chosen[id(p["material"])], "when": "paint == 1"}]
        else:
            out.append(p)
    return out


cups = ring("3 * nd", YAW("k"), "rc", "yt + 0.03", in_colours(cup), "cup", mid=MIDDLE("k"))
doors_ = ring("3 * nd", YAW("k"), "rc", "yt + 0.03", [{**p, "at": [R4(p["at"][0] + HINGE[0]), p["at"][1], R4(p["at"][2] + HINGE[2])]} for p in door], "door", mid=MIDDLE("k"))

# ------------------------------------------------------------------ the pot; it stands on the turning floor and turns with it
POT, LIFT = 5.28, 0.36  # as drawn, all but the drum stands so much higher
BODY = [(0.6, 0.95), (0.86, 1.02), (1.03, 1.2), (1.14, 1.5), (1.18, 1.82), (1.14, 2.14), (1.02, 2.46), (0.85, 2.77), (0.68, 3.06), (0.56, 3.34), (0.49, 3.62), (0.48, 3.86), (0.53, 4.08)]
PX, PY = (lambda v: f"{R4(v)} * px"), (lambda v: f"yf + {R4(v + (LIFT if v > 0.7 else 0))} * pz")
turned_ = lambda pts, m, lv=NEAR: lathe([[PX(r), PY(y)] for r, y in pts], [0, 0, 0], m, lv)
zone = lambda y0, y1: [(along(BODY, y0), y0), *[p for p in BODY if y0 < p[1] < y1], (along(BODY, y1), y1)]


def pot_wave(y, high, tall, slope, m, many=6):
    """The edge of a field of glaze on the pot, with its gilt line."""
    line = lambda out: wave(BODY, y, high, many, 10, 0.0, 360.0, out, "px", "pz", f"(yf + {LIFT} * pz)")
    s = slope * tall
    q = [[f"{R4(0.045 - s)} * px", f"{R4(-tall)} * pz"], ["0.035 * px", 0], [-0.03, 0], [f"{R4(-0.03 - s)} * px", f"{R4(-tall)} * pz"]]
    return [part("tube", m, NEAR, (0, 0, 0), points=q if tall > 0 else q[::-1], path=line(0.0)), rod(0.034, line(0.035), "enamel_yellow", lv=NEAR)]


ringed = lambda y, r, m, n=24: bulbs([[PX(R4(r * si(q * 360 / n))), PY(y), PX(R4(r * co(q * 360 / n)))] for q in range(n + 1)], "right", m, lv=MID)
SPOUT = smooth([(0.62, 1.5, 0.36), (1.14, 1.72, 0.32), (1.47, 2.3, 0.235), (1.62, 2.95, 0.175), (1.84, 3.45, 0.14), (2.14, 3.72, 0.12)], 3)  # across, up, how thick
EAR = smooth([(-0.86, 3.72), (-0.82, 3.5), (-0.64, 3.43), (-0.53, 3.62), (-0.58, 3.92), (-0.84, 4.16), (-1.24, 4.1), (-1.5, 3.64), (-1.5, 3.0), (-1.32, 2.46), (-1.06, 2.1)], 3)  # a scroll that lies against the neck, then up, over and down into the belly


def spout():
    """The swan neck: short cones laid end to end, red, white and red again, with a gilt lip."""
    out = []
    for k, ((x0, y0, r0), (x1, y1, r1)) in enumerate(zip(SPOUT, SPOUT[1:])):
        dx, dy = f"{R4(x1 - x0)} * px", f"{R4(y1 - y0)} * pz"
        long = f"(sqrt({dx} * {dx} + {dy} * {dy}) + {R4(0.3 * r0)} * px)"  # they overlap, so that no bend opens
        out.append(part("cyl", "pa" if k < 6 or k > 12 else "glaze", NEAR, (PX((x0 + x1) / 2), f"{PY((y0 + y1) / 2)} - {long} / 2", 0), size=[PX(r0), long, PX(r1)], turn=[0, 0, f"0 - atan2({dx}, {dy})"]))
    return out + [rod(0.2, [[PX(x), PY(y), 0] for x, y, _ in SPOUT[::3]], "pa", lv=FROM_MID), rod(0.045, [[PX(x + 0.13 * math.cos(rad(a)) * 0.8), PY(y - 0.13 * math.cos(rad(a)) * 0.6), PX(0.13 * math.sin(rad(a)))] for x, y in [(2.14, 3.735)] for a in range(0, 361, 30)], "enamel_yellow", lv=NEAR)]


pot = [
    turned_([(0.84, 0.0), (0.84, 0.08), (0.76, 0.13), (0.74, 0.76), (0.82, 0.82), (0.84, 0.95), (0.6, 0.97)], "pb"), turned_([(0.78, 0.0), (0.78, 0.95)], "pb", FROM_MID), ringed(0.33, 0.72, "bulbs_white"), ringed(0.68, 0.72, "bulbs_white"),
    turned_(zone(0.95, 1.68), "glaze"), turned_(zone(1.68, 2.78), "pa"), turned_(zone(2.78, 3.06), "glaze"), turned_(zone(3.06, 4.08), "pa"), pot_wave(1.5, 0.15, -0.33, 0.05, "pa"), pot_wave(2.62, 0.13, -0.32, -0.58, "glaze"), pot_wave(3.2, 0.11, 0.28, -0.52, "glaze"),
    turned_([(0.5, 4.02), (0.63, 4.08), (0.65, 4.17), (0.58, 4.21)], "enamel_yellow"), turned_([(0.6, 4.2), (0.55, 4.33), (0.4, 4.48), (0.2, 4.57), (0.07, 4.6)], "pa"), turned_([(0.06, 4.58), (0.15, 4.66), (0.18, 4.76), (0.14, 4.86), (0.0, 4.92)], "enamel_yellow"),
    turned_([(0.7, 0.95), (1.12, 1.3), (1.17, 1.7)], "glaze", FROM_MID), turned_([(1.17, 1.7), (1.0, 2.5)], "pa", FROM_MID), turned_([(1.0, 2.5), (0.57, 3.3)], "glaze", FROM_MID), turned_([(0.57, 3.3), (0.5, 3.9), (0.62, 4.15), (0.3, 4.55), (0.0, 4.9)], "pa", FROM_MID),
    ringed(4.12, 0.6, "bulbs_warm"), ringed(1.02, 0.79, "bulbs_warm"), ringed(1.98, 1.17, "bulbs_warm", 36), ringed(3.66, 0.45, "bulbs_warm", 20), spout(),
    tube(PX(0.115), [[PX(x), PY(y), 0] for x, y in EAR], [0, 0, 0], "pa", NEAR), ball(PX(0.15), [PX(EAR[0][0]), PY(EAR[0][1]), 0], "enamel_yellow", NEAR), rod(0.1, [[PX(x), PY(y), 0] for x, y in EAR[9::4] + EAR[-1:]], "pa", lv=FROM_MID),
    *[prism(0.06, [[R4(0.12 * x), R4(0.12 * y)] for x, y in star(1, 0.45, 5)], [PX(R4((along(BODY, 2.86) + 0.105) * si(a))), PY(2.86), PX(R4((along(BODY, 2.86) + 0.105) * co(a)))], "enamel_yellow", NEAR, turn=[-28, a, 0]) for a in range(30, 360, 60)]]

# ------------------------------------------------------------------ the floors
ray = lambda r0, r1, half, m, y, lv=MID, many=12, first=0, **k: ring(many, f"k * {360 / many} + {first}", 0, y, [prism(0.004, [[f"0 - {r0} * {R4(math.tan(rad(half)))}", f"0 - {r0}"], [f"0 - {r1} * {R4(math.tan(rad(half)))}", f"0 - {r1}"], [f"{r1} * {R4(math.tan(rad(half)))}", f"0 - {r1}"], [f"{r0} * {R4(math.tan(rad(half)))}", f"0 - {r0}"]], [0, 0.002, 0], m, lv, turn=[-90, 0, 0])], "spin", **k)
FLOWER = [[R4(q_ * co(a)), R4(q_ * si(a))] for n_ in range(6) for a, q_ in ((60 * n_, 0.2), (60 * n_ + 14, 0.47), (60 * n_ + 30, 0.54), (60 * n_ + 46, 0.47))]
floor_ = [
    cyl("rg", 0.15, [0, "yf - 0.152", 0], "deck_plum", ALL), lathe([["rg + 0.02", "yf - 0.16"], ["rg + 0.03", "yf - 0.02"], ["rg", "yf + 0.004"], ["rg - 0.1", "yf + 0.004"]], [0, 0, 0], "pb", MID), bulbs([[f"(rg + 0.02) * {si(q * 7.5)}", "yf - 0.085", f"(rg + 0.02) * {co(q * 7.5)}"] for q in range(49)], "right", "bulbs_party")]
splash = [ray("0.95", "(rg - 0.14)", 6, "deck_rose", "yf"),
          ring(3, "k * 120 + 60", "rg * 0.72", "yf + 0.005", [prism(0.004, [[R4(1.5 * x), R4(1.5 * y)] for x, y in FLOWER], [0, 0.002, 0], "deck_white", NEAR, turn=[-90, 0, 0]), prism(0.004, [[R4(0.24 * x), R4(0.24 * y)] for x, y in oval(12)], [0, 0.007, 0], "enamel_yellow", NEAR, turn=[-90, 0, 0])], "spin")]
on_disc = lambda parts: ring(3, A("k"), "rt", "yt", parts, "disc")
discs = on_disc([
    cyl("rd", 0.034, [0, -0.036, 0], ["deck_blue", "deck_teal", "deck_night"], ALL, pick="k"), lathe([["rd + 0.05", -0.036], ["rd + 0.05", -0.004], ["rd + 0.02", 0.006], ["rd - 0.06", 0.004]], [0, 0, 0], "fair_gold", NEAR),
    prism(0.004, [[f"rd * {R4(0.93 * (1 if q % 2 == 0 else 0.62) * co(q * 11.25))}", f"rd * {R4(0.93 * (1 if q % 2 == 0 else 0.62) * si(q * 11.25))}"] for q in range(32)], [0, 0.002, 0], "deck_white", MID, turn=[-90, 0, 0]), prism(0.004, [[f"rd * {R4(0.5 * x)}", f"rd * {R4(0.5 * y)}"] for x, y in oval(24)], [0, 0.007, 0], ["deck_teal", "deck_rose", "deck_blue"], MID, turn=[-90, 0, 0], pick="k"),
    prism(0.03, [[R4(0.36 * x), R4(0.36 * y)] for x, y in oval(16)], [0, 0.022, 0], "chrome", NEAR, turn=[-90, 0, 0]), prism(0.012, star(0.28, 0.45, 6), [0, 0.042, 0], "enamel_yellow", NEAR, turn=[-90, 0, 0])])
deck = [
    lathe([["rf + 0.15", 0], ["rf + 0.15", "dk - 0.02"], ["rf + 0.1", "dk"], ["rf", "dk"]], [0, 0, 0], "pa", MID), lathe([["rf + 0.14", "dk"], ["rg - 0.2", "dk"]], [0, 0, 0], "tread_bright", ALL), cyl("rf + 0.1", "dk - 0.02", [0, 0, 0], "graphite", MID), bulbs([[f"(rf + 0.13) * {si(q * 9)}", "dk - 0.12", f"(rf + 0.13) * {co(q * 9)}"] for q in range(41)], "right", lv=MID),
    lathe([["rg + 0.42", "dk + 0.003"], ["rg + 0.3", "dk + 0.003"]], [0, 0, 0], "enamel_yellow", MID), ring(12, "k * 30 + 15", 0, "dk", [box(0.02, 0.004, "rf - rg - 0.1", [0, 0, "(rf + rg + 0.1) / 2"], "graphite", NEAR, hide="bottom")])]

# ------------------------------------------------------------------ the fence, its bars spread like a fan; gates, the arch with the name
OUT_AT = -54
ARCS = [("gin", f"(360 + ({OUT_AT}) - gout - gin)", 18), (f"({OUT_AT} + gout)", f"(0 - gin - ({OUT_AT}) - gout)", 2)]
flip = "(k % 2 == 0 ? 1 : -1)"
corner_ = lambda u: f"{flip} * sl * {R4(u)}"
fan = [
    rod(0.022, [["-0.5 * sl", 0.98, 0], ["0.5 * sl", 0.98, 0]], "metal"), rod(0.018, [["-0.5 * sl", 0.12, 0], ["0.5 * sl", 0.12, 0]], "metal"), *[rod(0.012, [[corner_(-0.47), 0.15, 0], [corner_(x), y, 0]], "metal", lv=NEAR, sides=3) for x, y in ((0.46, 0.5), (0.4, 0.95), (-0.1, 0.95))],
    rod(0.014, [[corner_(0.4 * co(a) - 0.47), R4(0.13 + 0.48 * si(a)), 0] for a in range(0, 91, 18)], "pa", lv=NEAR, sides=4), box("sl", 0.5, 0.02, [0, 0.3, 0], "metal", FAR, hide="top bottom left right")]
post = [rod(0.036, [[0, 0, 0], [0, 1.04, 0]], "metal", lv=MID), prism(0.1, [[R4(0.075 * x), R4(0.075 * y)] for x, y in oval(8)], [0, 1.09, 0], "pa", NEAR, turn=[-90, 0, 0])]
fences = []
for first, span, many in ARCS:
    node = lambda q: f"{first} + {span} * ({q}) / {many}"
    fences += [ring(many, node("(k + 0.5)"), f"rf * cos({span} / {2 * many})", "dk", fan, sl=f"2 * rf * sin({span} / {2 * many}) - 0.08"), ring(many + 1, node("k"), "rf", "dk", post)]
leaf = lambda way, long, text: [rod(0.022, [[way * 0.03, 0.1, 0], [way * long, 0.1, 0], [way * long, 1.0, 0], [way * 0.03, 1.0, 0], [way * 0.03, 0.1, 0]], "metal"), prism(0.03, acw([(way * 0.1, 0.42), (way * (long - 0.07), 0.42), (way * (long - 0.07), 0.93), (way * 0.1, 0.93)]), [0, 0, 0], "pa", MID), *[rod(0.011, [[way * long * u, 0.1, 0], [way * long * u, 0.42, 0]], "metal", lv=NEAR, sides=3) for u in (0.2, 0.4, 0.6, 0.8)], plate(text, 0.2, [way * long / 2, 0.58, 0.022], "glaze_white", deep=0.014)]
GATES = [("0 - 1.3", "rf * cos(gin)", "0", 1, 1.27, "ENTER", "Entrada, folha esquerda", "Way in, left leaf"), ("1.3", "rf * cos(gin)", "0", -1, 1.27, "ENTER", "Entrada, folha direita", "Way in, right leaf"), (f"rf * sin({OUT_AT} - gout)", f"rf * cos({OUT_AT} - gout)", str(OUT_AT), 1, 1.36, "EXIT", "Saída", "Way out")]
gates = [turned(f"gate{q}", ring(1, yaw, 0, "dk", leaf(way, long, text), mid=(x, z))) for q, (x, z, yaw, way, long, text, _, _) in enumerate(GATES)]
ways_in = [
    box(2.9, "dk / 2", 0.42, [0, 0, "rf + 0.3"], "tread_bright", MID, hide="bottom"), box(2.9, 0.012, 0.05, [0, "dk / 2 - 0.004", "rf + 0.48"], "enamel_yellow", NEAR), ring(1, OUT_AT, "rf + 0.1", 0, [prism(1.42, [[0, 0], ["dk * 7", 0], ["dk * 7", 0.01], [0, "dk - 0.004"]], [0, 0, 0], "tread_bright", MID, turn=[0, -90, 0]), *[rod(0.024, [[x, "dk", 0.05], [x, "dk + 0.95", 0.05], [x, 0.96, "dk * 7 - 0.05"], [x, 0.02, "dk * 7 - 0.05"]], "metal") for x in (-0.72, 0.72)]])]
SIGN = 2.3  # the foot of the board, above the deck
board = lambda g: acw([(-1.95 - g, -g), (1.95 + g, -g), (2.02 + g, 0.36), (1.95 + g, 0.86 + g * 0.6), *[(R4((1.8 + g) * co(a)), R4(0.86 + (0.32 + g) * si(a))) for a in range(20, 161, 20)], (-1.95 - g, 0.86 + g * 0.6), (-2.02 - g, 0.36)])
SIDE = [(-0.46, 0.0), (0.46, 0.0), (0.7, 0.36), (0.84, 0.84), (0.9, 1.2), (-0.9, 1.2), (-0.84, 0.84), (-0.7, 0.36)]  # a cup seen from the side, on top of the board
FACE = "rf * cos(gin)"
on_board = lambda pts, y, z, deep, m, lv=NEAR, s=1.0, **k: prism(deep, acw([(R4(s * a), R4(s * b)) for a, b in pts]), [0, f"dk + {R4(SIGN + y)}", f"{FACE} + {z}"], m, lv, **k)
name = [
    *[q for x in (-1.5, 1.5) for q in (cyl(0.09, SIGN + 0.1, [x, "dk", FACE], "glaze", MID), lathe([[0.19, 0], [0.19, 0.16], [0.13, 0.22], [0.09, 0.3]], [x, "dk", FACE], "pa", MID), *[cyl(0.096, 0.17, [x, f"dk + {R4(0.45 + 0.34 * q_)}", FACE], "pa", MID, hide="bottom") for q_ in range(6)])],
    on_board(board(0.09), 0, 0, 0.14, "pa", ALL, round=0.02), on_board(board(0.0), 0, 0.075, 0.03, "glaze", MID), on_board(board(0.0), 0, -0.075, 0.03, "glaze", MID), plate("TEA CUPS", 0.56, [0, f"dk + {SIGN + 0.23}", f"{FACE} + 0.105"], "pb", MID, deep=0.05), *[on_board([(x + a, b + 0.46) for a, b in star(0.26, 0.45, 5)], 0, -0.1, 0.03, "pb", NEAR) for x in (-1.1, 0, 1.1)],
    bulbs([[R4(x), f"dk + {R4(SIGN + y)}", f"{FACE} + 0.05"] for x, y in [(-1.9, 0.08), (1.9, 0.08)]], "right"), bulbs([[R4(x), f"dk + {R4(SIGN + y)}", f"{FACE} + 0.05"] for x, y in [(-1.86, 0.86), *[(1.72 * co(a), 0.86 + 0.25 * si(a)) for a in range(160, 19, -20)], (1.86, 0.86)]], "right"),
]
on_top = [  # a cup of steel and glaze on top of the board; under a canopy there is no room for it
    on_board(SIDE, 1.24, 0, 0.18, "glaze", ALL, 0.62, round=0.03), on_board([(-0.46, 0.0), (0.46, 0.0), (0.7, 0.36), (0.79, 0.66), *[(R4(0.79 - 1.58 * q / 12), R4(0.66 + (0.12 if q % 4 in (1, 2, 3) and q % 4 != 2 else 0.17 if q % 4 == 2 else 0))) for q in range(1, 12)], (-0.79, 0.66), (-0.7, 0.36)], 1.24, 0, 0.21, "pa", MID, 0.62), on_board([(-0.94, 1.16), (0.94, 1.16), (0.94, 1.26), (-0.94, 1.26)], 1.24, 0, 0.23, "enamel_pink", NEAR, 0.62, round=0.02),
    on_board([(-1.3, 0.04), (-0.5, -0.07), (0.5, -0.07), (1.3, 0.04), (1.3, 0.1), (0.5, 0.0), (-0.5, 0.0), (-1.3, 0.1)], 1.24, 0, 0.26, "enamel_pink", NEAR, 0.62), rod(0.05, [[0.5, f"dk + {R4(SIGN + 1.86)}", FACE], [0.7, f"dk + {R4(SIGN + 1.86)}", FACE], [0.76, f"dk + {R4(SIGN + 1.76)}", FACE], [0.72, f"dk + {R4(SIGN + 1.58)}", FACE], [0.44, f"dk + {R4(SIGN + 1.46)}", FACE]], "enamel_pink", lv=NEAR, sides=6)]
MAST = [rod(0.05, [[0, 0, 0], [0, 5.3, 0]], "metal"), box(1.1, 0.26, 0.18, [0, 5.22, 0], "graphite", MID, turn=[-24, 0, 0]), box(1.0, 0.2, 0.012, [0, 5.22, -0.095], "lamp_cool", NEAR, turn=[-24, 0, 0])]
MAST_AT = (62, -90, 126, -140)
masts = [ring(1, a, "rf - 0.2", "dk", MAST) for a in MAST_AT]
cabin_ = [prism("dk - 0.004", [[R4(1.24 * x), R4(1.24 * y)] for x, y in oval(16)], ["rf - 1.45", "(dk - 0.004) / 2", "bl - 0.9"], "tread_bright", MID, turn=[-90, 0, 0]), box(0.9, "dk / 2", 0.34, ["rf - 1.45 + 0.95", 0, "bl - 0.9 + 0.95"], "tread_bright", MID, turn=[0, 45, 0]), cabin]

# ------------------------------------------------------------------ the canopy: columns, painted arches, a tent that rises to a point
EAVE = 3.95
SPAN = f"(2 * rf * {si(15)})"
vault = [["0.5 * vw", 0.0], ["0.5 * vw", 1.05], ["-0.5 * vw", 1.05], ["-0.5 * vw", 0.0], ["0.16 - 0.5 * vw", 0.0], *[[f"(0.5 * vw - 0.16) * {R4(-math.cos(rad(a)))}", R4(0.78 * math.sin(rad(a)))] for a in range(15, 166, 15)], ["0.5 * vw - 0.16", 0.0]]
HEM = [(0.4, 0.0), (-0.24, 0.62), (-0.48, 1.35), (-0.69, 2.3), (-0.84, 3.3)]
tent = [["rf + 0.4", f"dk + {EAVE}"], *[[f"rf * {R4(1 + a)}", f"dk + {R4(EAVE + b)}"] for a, b in HEM[1:]], [0.12, f"dk + {EAVE + 4.9}"]]
skin = lambda line: line + [[r, f"{y} - 0.05"] for r, y in line[::-1]]  # a gore with two sides: its cut ends are slivers, not fins
canopy = [
    ring(12, "(k + 0.5) * 30", "rf", 0, [cyl(0.085, f"dk + {EAVE}", [0, 0, 0], "metal", ALL), lathe([[0.2, "dk"], [0.2, "dk + 0.3"], [0.12, "dk + 0.42"], [0.085, "dk + 0.5"]], [0, 0, 0], "pa", NEAR), lathe([[0.085, f"dk + {EAVE - 1.3}"], [0.16, f"dk + {EAVE - 1.16}"], [0.16, f"dk + {EAVE - 1.05}"]], [0, 0, 0], "fair_gold", NEAR)]),
    ring(12, "k * 30", f"rf * {co(15)}", f"dk + {EAVE - 1.05}", [prism(0.07, vault, [0, 0, 0], "panel_scroll_blue", MID, fit=True), bulbs([["-0.5 * vw", 0.97, 0], ["0.5 * vw", 0.97, 0]], "right", lv=MID), rod(0.03, [[f"(0.5 * vw - 0.16) * {R4(-math.cos(rad(a)))}", R4(0.78 * math.sin(rad(a))), 0.04] for a in range(0, 181, 15)], "fair_gold", lv=NEAR), box("vw", 0.5, 0.07, [0, 0.55, 0], "panel_scroll_blue", FAR, hide="left right top")], vw=SPAN),
    lathe(skin(tent), [0, 0, 0], ["pa", "glaze"], MID, count=24, pick="i", sweep=15, turn=[0, "i * 15", 0]), lathe(skin([tent[0], tent[2], tent[4], tent[5]]), [0, 0, 0], ["pa", "glaze"], FAR, count=8, pick="i", sweep=45, turn=[0, "i * 45", 0]),
    lathe([[0.2, f"dk + {EAVE + 4.8}"], [0.2, f"dk + {EAVE + 4.95}"], [0.09, f"dk + {EAVE + 5.02}"], [0.17, f"dk + {EAVE + 5.18}"], [0.0, f"dk + {EAVE + 5.36}"]], [0, 0, 0], "fair_gold", NEAR)]

CUP_AT = lambda k: (f"{MIDDLE(k)[0]} + rc * sin({YAW(k)})", f"{MIDDLE(k)[1]} + rc * cos({YAW(k)})")
HX, HZ = HINGE[0], HINGE[2]
ride = recipe("tea_cups", "Tea cups", "Market sizes: turning floor of 10 to 14.5 m with 12 cups for 4 to 5 people, plot of 14.5 to 16 m, up to 5.6 m high, floor at up to 6.5 turns and cups at up to 16 turns per minute; shapes taken from photographs", ["w", "tall_", "w"],
    [length("w", "Largura", "Width", 18.8, 17.2, 22, "r"), length("h", "Altura do bule", "Height of the pot", 4.3, 3.9, 5.2, "y", at=["0", "h", "0"]), choice("paint", "Cores das xícaras", "Cup colours", "many", ("many", "Várias", "Several"), ("one", "Iguais", "All alike")), PAINT("one_", "Xícaras", "Cups", "enamel_red", "paint == 1"), PAINT("edge_", "Bordas das xícaras", "Rims of the cups", "enamel_pink", "paint == 1"), PAINT("glaze", "Louça", "Glaze", "glaze_white"), PAINT("pa", "Bule e placas", "Pot and signs", "enamel_red"), PAINT("pb", "Base e letras", "Base and letters", "enamel_blue"), PAINT("metal", "Grade", "Rails", "lacquer_white"), switch("roof", "Cobertura", "Canopy", False), switch("lit", "Lâmpadas", "Bulbs", True), switch("fence", "Grade em volta", "Fence round it", True)],
    [deck, turned("spin", floor_, pot), splash, discs, cups, doors_, on("fence", [fences, gates]), ways_in, name, on("!roof", [on_top, masts]), on("roof", canopy), cabin_],
    dict(rf="w / 2 - 0.95", dk="0.3", yf="dk + 0.17", yt="yf + 0.04", nd="w >= 21.5 ? 6 : w >= 20 ? 5 : w >= 18.4 ? 4 : 3", rc=f"{RS + 0.08} / sin(180 / nd)", rd=f"rc + {RS} + 0.06", rt="max(rd + 1.0, (2 * rd + 0.14) / 1.7320508)", rg="rt + rd + 0.14", pz=f"(h - yf) / {POT}", px="0.88 * clamp(pz, 0.7, 0.82)", tall_=f"roof ? dk + {EAVE + 5.4} : max(h, 5.98)", gin="atan2(1.3, sqrt(rf * rf - 1.69))", gout="2 * atan2(0.35, rf)", bl="sqrt((rf + 1.3) * (rf + 1.3) - (rf - 1.45) * (rf - 1.45)) + 0.9"),
    over=0.2, loose=True, clear=dict(front=2),
    moving=[dict(id="spin", name=two("Girar", "Turn"), kind="hinge", axis=[0, 1, 0], at=[0, 0, 0], open=360, seconds=10, loop=True), dict(id="disc", **{"with": "spin"}, name=two("Pratos girando", "Turntables turning"), kind="hinge", each=3, axis=[0, 1, 0], at=[f"rt * sin({A('i')})", 0, f"rt * cos({A('i')})"], open=-360, seconds=7, loop=True, on="spin"),
            dict(id="cup", **{"with": "spin"}, name=two("Xícaras girando", "Cups turning"), kind="hinge", each="3 * nd", axis=[0, 1, 0], at=[CUP_AT("i")[0], 0, CUP_AT("i")[1]], open="i % 2 == 0 ? 360 : -360", seconds=4.2, loop=True, on="disc"),
            dict(id="door", name=two("Portinha", "Little door"), kind="hinge", each="3 * nd", axis=[0, 1, 0], at=[f"{MIDDLE('i')[0]} + (rc + {R4(HZ)}) * sin({YAW('i')}) + {R4(HX)} * cos({YAW('i')})", 0, f"{MIDDLE('i')[1]} + (rc + {R4(HZ)}) * cos({YAW('i')}) - {R4(HX)} * sin({YAW('i')})"], open=84, seconds=0.8, on="cup"),
            *[dict(id=f"gate{q}", name=two(pt, en), kind="hinge", axis=[0, 1, 0], at=[x, 0, z], open=-88 * way, seconds=1.2, when="fence") for q, (x, z, _, way, _, _, pt, en) in enumerate(GATES)]],
    lights=[dict(at=[f"(rf - 0.9) * sin({a})", 5.2, f"(rf - 0.9) * cos({a})"], lumens=4200, kelvin=4000, when="lit && !roof") for a in MAST_AT] + [dict(moves="spin", at=["1.9 * sin(i * 120)", "yf + 2.7", "1.9 * cos(i * 120)"], count=3, lumens=1800, kelvin=3200, when="lit"), dict(at=["rf * 0.55 * sin(i * 90 + 45)", f"dk + {EAVE + 0.2}", "rf * 0.55 * cos(i * 90 + 45)"], count=4, lumens=3600, kelvin=3300, when="lit && roof"), dict(at=[0, f"dk + {SIGN + 0.4}", "rf + 1.7"], lumens=1200, kelvin=3300, when="lit")],
    anchors=[anchor("ride", "sit", [f"{CUP_AT('floor(i / 4)')[0]} + 0.58 * sin({YAW('floor(i / 4)')} + 60 + 80 * (i % 4))", "yt + 0.62", f"{CUP_AT('floor(i / 4)')[1]} + 0.58 * cos({YAW('floor(i / 4)')} + 60 + 80 * (i % 4))"], f"{YAW('floor(i / 4)')} + 240 + 80 * (i % 4)", count="12 * nd"), anchor("way_in", "stand", [0, "dk", "rf - 0.7"], 180), anchor("operator", "hand", ["rf - 1.75", "dk + 1.05", "bl - 1.35"], 220)],
    facts=[fact("cups", "Xícaras", "Cups", "3 * nd"), fact("seats", "Lugares", "Seats", "12 * nd"), fact("floor", "Diâmetro do piso que gira", "Diameter of the turning floor", "2 * rg", "m")])

if __name__ == "__main__":
    save(ride)
