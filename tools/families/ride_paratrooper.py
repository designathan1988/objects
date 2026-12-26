"""city.rides, the Paratrooper: a wheel of lattice arms on the end of one cranked boom. People board while it lies level over the deck; two rams then lift the
boom out of its slot, so that the turning wheel leans; under each length of its rim hangs a bench for two below a round canopy. Made from photographs.
Frames of the drawing: the hub is at x = 0, z = 0 and everything is moved by `zo` at the end; z looks to the front, where the boom has its foot, outside the
ring of gondolas: so the low side of the wheel never comes lower than where people board. A gondola is drawn about its pivot: x the way it goes, y up, z away
from the hub. How it hangs plumb: two hinges, one about the boom's own axis and one about that axis mirrored in the gondola's (see `HANG`).
Usage: python tools/families/ride_paratrooper.py"""
import json
import math

from lib import *
from parts import on
from ride_chair_swing import bulbs, eased, ring, rod, word
from ride_enterprise import R4, acw, bend, circle_, flat_on, octagon, side_view, star, turned
from ride_mexican_hat import at_, co, leaf, si
from ride_round_up import barriers
from ride_round_up import kiosk as KIOSK

PAINT = lambda id, pt, en, d, when=None: stuff(id, pt, en, d, "paint metal", when)
DK, YW, YP = 0.4, 2.55, 0.1  # the deck, the gondolas' pivots while people board, the boom's hinge
ANG, HALF = "k * 360 / n_", "(k + 0.5) * 360 / n_"
hung = lambda parts: ring("n_", ANG, "rr", YW, parts, "hang")  # what swings
rim = lambda parts: ring("n_", ANG, "rr", YW, parts, "spin")  # the rim over each gondola
arm = lambda parts: ring("n_", HALF, "0", 0, parts, "spin")  # an arm between two gondolas: z is the distance from the hub

# ------------------------------------------------------------------ a gondola, drawn below its pivot
COLOURS = ["enamel_blue", "enamel_yellow", "enamel_red", "enamel_green", "enamel_purple", "enamel_orange"]
RC = 0.9  # radius of the canopy
DOME = [(RC, -0.42), (0.7, -0.285), (0.4, -0.2), (0.0, -0.17)]
UNDER = [(0.0, -0.19), (0.52, -0.27), (RC - 0.015, -0.435)]
C_ARM = eased([[0, -0.2, 0], [-0.34, -0.27, 0], [-0.68, -0.58, 0], [-0.76, -1.0, 0], [-0.68, -1.38, 0], [-0.46, -1.66, 0], [0.1, -1.7, 0]], 0.2)
SHELL = acw([(0.36, -1.38), (0.38, -1.46), (0.22, -1.57), (-0.12, -1.63), (-0.36, -1.52), (-0.48, -1.26), (-0.53, -0.98), (-0.59, -0.86), (-0.55, -0.83), (-0.48, -0.94), (-0.43, -1.24), (-0.32, -1.46), (-0.1, -1.55), (0.2, -1.5), (0.32, -1.42)])
CHEEK = acw([(0.37, -1.4), (0.22, -1.57), (-0.12, -1.63), (-0.36, -1.52), (-0.48, -1.26), (-0.53, -0.98), (-0.44, -0.93), (-0.3, -1.0), (-0.05, -1.13), (0.24, -1.2), (0.36, -1.28)])
SEAT_ = acw([(0.33, -1.42), (0.33, -1.48), (0.1, -1.53), (-0.2, -1.52), (-0.36, -1.42), (-0.3, -1.4), (-0.1, -1.44), (0.2, -1.42)])
BACK_ = acw([(-0.31, -1.4), (-0.37, -1.42), (-0.46, -1.22), (-0.5, -0.94), (-0.55, -0.86), (-0.49, -0.88), (-0.41, -1.02), (-0.37, -1.2)])
gore = lambda q: lathe([list(p) for p in DOME], [0, 0, 0], "gore_a" if q % 2 == 0 else "gore_b", MID, sweep=45, turn=[0, q * 45, 0])
frill = part("tube", "lacquer_white", NEAR, (0, 0, 0), points=[[0, -0.055], [0.012, -0.055], [0.012, 0.055], [0, 0.055]], path=[[R4((RC + 0.004) * si(q * 11.25)), R4(-0.435 - 0.045 * abs(math.sin(math.pi * q / 4))), R4((RC + 0.004) * co(q * 11.25))] for q in range(33)])  # the hem, that dips under each gore
gondola_ = [
    # what turns on the rim's bar, and the plates that carry the canopy
    box(0.1, 0.17, 0.1, [0, -0.19, 0], "graphite", NEAR),
    *[prism(0.012, [[-0.28, -0.05], [0.28, -0.05], [0.34, 0], [0.28, 0.05], [-0.28, 0.05], [-0.34, 0]], [0, -0.232 - 0.008 * q, 0], "graphite", NEAR, turn=[-90, 90 * q, 0]) for q in (0, 1)],
    # the canopy: a smooth shell, or gores like a parachute's
    on("canopy == 0", [lathe([list(p) for p in DOME], [0, 0, 0], "shell", NEAR), lathe([list(p) for p in DOME[::2] + DOME[3:]], [0, 0, 0], "shell", [1, 1]), prism(0.12, [[R4(RC * co(q * 45)), R4(RC * si(q * 45))] for q in range(8)], [0, -0.36, 0], "shell", FAR, turn=[-90, 0, 0]), lathe([[0.17, -0.172], [0.17, -0.166], [0, -0.155]], [0, 0, 0], "graphite", NEAR)]),
    on("canopy == 1", [[gore(q) for q in range(8)], frill, prism(0.12, [[R4(RC * co(q * 45)), R4(RC * si(q * 45))] for q in range(8)], [0, -0.36, 0], "gore_a", FAR, turn=[-90, 0, 0])]),
    lathe([list(p) for p in UNDER], [0, 0, 0], "enamel_cream", NEAR), lathe([list(p) for p in UNDER[::2]], [0, 0, 0], "enamel_cream", [1, 1]), lathe([[RC - 0.02, -0.445], [RC + 0.02, -0.43], [RC - 0.012, -0.395]], [0, 0, 0], "lacquer_white", NEAR),
    on("lit && canopy == 0", [part("tube", "bulbs_warm", lv, (0, 0, 0), points=[[0, -0.03], [0.02, -0.03], [0.02, 0.03], [0, 0.03]], path=[[R4((RC + 0.012) * si(q * 360 / n)), -0.425, R4((RC + 0.012) * co(q * 360 / n))] for q in range(n + 1)], fit=True) for n, lv in ((24, NEAR), (12, [1, 1]))]),
    # the arm that goes round behind the backs and carries the bench from below
    rod(0.036, C_ARM, "metal", lv=NEAR, sides=6), rod(0.034, [C_ARM[0], [-0.6, -0.5, 0], [-0.74, -1.0, 0], [-0.46, -1.66, 0], C_ARM[-1]], "metal", lv=[1, 1]), box(0.34, 0.06, 0.2, [-0.06, -1.672, 0], "graphite", NEAR), box(0.2, 0.03, 0.66, [-0.02, -1.64, 0], "graphite", NEAR),
    # the bench: a rolled shell, rounded sides, padding, a rail round it, its number
    prism(0.98, SHELL, [0, 0, 0], "shell", NEAR, round=0.012), *[prism(0.05, CHEEK, [0, 0, g * 0.5], "shell", NEAR, round=0.02) for g in (1, -1)], prism(1.05, CHEEK, [0, 0, 0], "shell", [1, 1]), box(0.8, 0.45, 1.0, [-0.1, -1.6, 0], "shell", FAR),
    prism(0.93, SEAT_, [0, 0, 0], "leather_black", NEAR, round=0.016), prism(0.93, BACK_, [0, 0, 0], "leather_black", NEAR, round=0.016), *[box(0.42, 0.045, 0.012, [-0.06, -1.36, g * 0.527], "lacquer_white", NEAR) for g in (1, -1)],
    *[rod(0.014, [[-0.5, -0.9, g * 0.5], [-0.3, -0.97, g * 0.5], [-0.05, -1.095, g * 0.5], [0.24, -1.17, g * 0.5], [0.37, -1.26, g * 0.5], [0.39, -1.4, g * 0.5]], "chrome", lv=NEAR) for g in (1, -1)], rod(0.016, [[-0.565, -0.82, -0.49], [-0.565, -0.82, 0.49]], "chrome", lv=NEAR),
    *[cyl(0.045, 0.03, [-0.16, -1.135, g * 0.54], "steel", NEAR, turn=[90, 0, 0]) for g in (1, -1)]]
BAR_AT = (-0.16, -1.19)
gondola = [box(0.26, 0.05, 0.13, [0, -0.115, 0], "graphite", NEAR), *[box(0.03, 0.17, 0.13, [x, -0.09, 0], "graphite", NEAR) for x in (-0.115, 0.115)], *[{**p, "at": [p["at"][0], f"{p['at'][1]} - 0.07" if isinstance(p["at"][1], str) else R4(p["at"][1] - 0.07), p["at"][2]]} for p in flat_list(gondola_)]]
lap_bar = [rod(0.017, eased([[-0.16, -1.19, -0.575], [0.13, -1.2, -0.575], [0.17, -1.2, -0.5], [0.17, -1.2, 0.5], [0.13, -1.2, 0.575], [-0.16, -1.19, 0.575]], 0.06), "chrome", lv=NEAR), rod(0.02, [[-0.16, -1.19, -0.575], [0.17, -1.2, -0.52], [0.17, -1.2, 0.52], [-0.16, -1.19, 0.575]], "chrome", lv=[1, 1], sides=3), rod(0.036, [[0.17, -1.2, -0.42], [0.17, -1.2, 0.42]], "rubber", lv=NEAR, sides=8)]


def painted(parts):
    """Canopies and benches: each gondola its own colour, or all one; the gores of a parachute take turns with white."""
    out = []
    for p in flat_list(parts):
        both = lambda c: f"({p['when']}) && ({c})" if "when" in p else c
        if p["material"] == "gore_b":
            out.append({**p, "material": "lacquer_white"})
        elif p["material"] in ("shell", "gore_a"):
            out += [{**p, "material": COLOURS, "pick": "k", "when": both("paint == 0")}, {**p, "material": "one_", "when": both("paint == 1")}]
        else:
            out.append(p)
    return out


gondolas = [hung(painted(gondola)), ring("n_", ANG, "rr", YW, lap_bar, "bars")]

# ------------------------------------------------------------------ the rim: over each gondola a bar with its ends bent down to the tips of two arms
TX, TZ, TY = "rr * sin(180 / n_)", "(rr * cos(180 / n_) - rr)", -0.52  # the tip of an arm, seen from the gondola's pivot
hoop = [
    *[rod(0.05, [[0, 0, 0], [f"{s} * (bh - 0.05)", 0, 0], [f"{s} * (bh + 0.03)", -0.05, f"0.08 * {TZ}"], [f"{s} * {TX}", TY, TZ]], "metal", lv=lv, sides=n) for n, lv in ((6, NEAR), (3, [1, 1])) for s in (1, -1)],
    *[rod(0.026, [[f"{s} * bh", -0.02, 0], [f"{s} * 0.8 * {TX}", R4(TY + 0.12), "0.8 * rr * cos(180 / n_) - rr"]], "metal", lv=NEAR) for s in (1, -1)],
    *[rod(0.062, [[s * 0.135, 0, 0], [s * 0.2, 0, 0]], "graphite", lv=NEAR, sides=8) for s in (1, -1)], *[box(0.07, 0.12, 0.12, [f"{s} * bh", -0.06, 0], "graphite", NEAR) for s in (1, -1)]]
tips = [box(0.34, 0.16, 0.16, [0, YW + TY - 0.08, "rr"], "metal", MID, round=0.012), box(0.2, 0.05, 0.22, [0, YW + TY - 0.12, "rr"], "graphite", NEAR),
        rod(0.014, [["0 - rho * sin(gap_)", YW + 0.05, "rho * cos(gap_)"], ["rho * sin(gap_)", YW + 0.05, "rho * cos(gap_)"]], "pa", lv=MID)]

# ------------------------------------------------------------------ the arms: lattice, with two waves of lamps; the ring and the painted sheets that tie them
Y0, Y1, YT = YW - 0.76, YW - 0.2, YW + TY  # where the chords leave the hub, below and above, and where they meet
chord = lambda u, low: [0, R4((Y0 + (YT - 0.045 - Y0) * u) if low else (Y1 + (YT + 0.045 - Y1) * u)), f"0.6 + (rr - 0.66) * {u}"]
ZIG = [chord(R4(0.03 + 0.85 * q / 10), q % 2 == 0) for q in range(11)]
WAVE = [[0, R4(chord(u, False)[1] + 0.05 + 0.3 * abs(math.sin(2 * math.pi * u)) ** 0.8), chord(u, False)[2]] for u in [q / 12 for q in range(12)] + [0.985]]
arms = [
    rod(0.045, [chord(0, False), chord(1, False)], "metal", lv=ALL, sides=6), rod(0.045, [chord(0, True), chord(1, True)], "metal", lv=MID, sides=6), rod(0.02, ZIG, "metal", lv=NEAR),
    part("tube", "metal", NEAR, (0, 0, 0), points=[[-0.065, -0.02], [0.065, -0.02], [0.065, 0], [-0.065, 0]], path=WAVE), part("tube", ["bulbs_warm", "bulbs_red", "bulbs_white", "bulbs_blue"], MID, (0, 0, 0), points=[[0.06, 0], [0.06, 0.05], [-0.06, 0.05], [-0.06, 0]], path=WAVE, fit=True, pick="k", when="lit"),
    *[box(0.03, R4(WAVE[q][1] - chord(u, False)[1] - 0.02), 0.03, [0, chord(u, False)[1], WAVE[q][2]], "metal", NEAR) for q, u in ((3, 3 / 12), (9, 9 / 12))]]
U_ = "((rd - 0.6) / (rr - 0.66))"
YR = 1.5  # the foot of the ring that the tyres drive
drive = [lathe([["rd - 0.05", YR], ["rd + 0.05", YR], ["rd + 0.05", YR + 0.13], ["rd - 0.05", YR + 0.13], ["rd - 0.05", YR]], [0, 0, 0], "boom", MID)]
drive_ties = [box(0.09, 0.14, 0.09, [0, YR + 0.12, "rd"], "boom", NEAR)]
crosses = [rod(0.012, [[f"{s} * 0.8 * {TX}", YT + 0.02, "0.8 * rr * cos(180 / n_)"], [f"0 - {s} * rd * sin(180 / n_)", YR + 0.1, "rd * cos(180 / n_)"]], "steel", lv=NEAR, sides=3) for s in (1, -1)]
sector = lambda a, b, y, m, lv=MID, **k: flat_on(0.02, [[f"{a} * tn_ - 0.085", f"0 - {a}"], [f"0.085 - {a} * tn_", f"0 - {a}"], [f"0.085 - {b} * tn_", f"0 - {b}"], [f"{b} * tn_ - 0.085", f"0 - {b}"]], y, m, lv, **k)
sheets = [sector("0.95", "0.3 * rr", YW - 0.24, "pb"), sector("(0.3 * rr + 0.03)", "0.47 * rr", YW - 0.24, "pa"), rod(0.018, [["0.085 - 0.47 * rr * tn_", YW - 0.24, "0.47 * rr"], ["0.47 * rr * tn_ - 0.085", YW - 0.24, "0.47 * rr"]], "metal", lv=NEAR), flat_on(0.012, star(0.16, 0.07, 5), YW - 0.219, "lacquer_white", NEAR, z="0.385 * rr")]
hub = [
    lathe([[0.36, YW - 0.9], [0.64, YW - 0.88], [0.66, YW - 0.7], [0.5, YW - 0.62], [0.46, YW - 0.36], [0.62, YW - 0.3], [0.66, YW - 0.12], [0.6, YW - 0.08], [0, YW - 0.07]], [0, 0, 0], "metal", ALL),
    lathe([[0.2, YW - 0.08], [0.26, YW - 0.02], [0.5, YW + 0.66], [0.54, YW + 0.72], [0.48, YW + 0.76], [0, YW + 0.78]], [0, 0, 0], "pa", ALL), *[circle_(R4(0.27 + 0.24 * t), R4(YW + 0.04 + 0.64 * t), "right", m, n=20) for t, m in ((0.1, "bulbs_warm"), (0.38, "bulbs_red"), (0.66, "bulbs_white"), (0.96, "bulbs_warm"))],
    flat_on(0.012, star(0.42, 0.45, 8), YW + 0.785, "bulbs_warm", MID, fit=True, when="lit"), cyl(0.06, 0.1, [0, YW + 0.78, 0], "chrome", NEAR, top=0.02)]
wheel = [turned("spin", hub, drive), rim(hoop), arm(tips), arm(arms), arm(drive_ties), ring("n_", ANG, "0", 0, crosses, "spin"), on("fan", ring("n_", ANG, "0", 0, sheets, "spin"))]

# ------------------------------------------------------------------ the boom: two cranked beams side by side, the seat of the wheel, the tyres that drive it
TOP, LOW = YW - 1.18, YW - 1.56
beam = [["zh + 0.24", -0.16], ["zh + 0.34", -0.04], ["zh + 0.34", 0.2], ["zh + 0.2", 0.33], ["rr - 1.3", 0.33], [0.5, TOP], [-0.5, TOP], [-0.5, LOW], [0.4, LOW], ["rr - 1.6", -0.04]]
low_at = lambda z: f"({LOW} - ({LOW} + 0.04) * (({z}) - 0.4) / (rr - 2.0))"
girder = [
    *[side_view(0.17, beam, x, "boom", ALL, round=0.012) for x in (-0.32, 0.32)],
    box(0.48, 0.2, 0.07, [0, f"{low_at('zr_')} + 0.1", "zr_"], "boom", NEAR, count="ru_", let=dict(zr_="0.75 + i * (rr - 2.6) / max(1, ru_ - 1)")), box(0.48, 0.28, 0.9, [0, LOW + 0.05, 0], "boom", MID),
    # rungs and a cable to climb and feed it, a plate of colour on each flank
    rod(0.018, [[0.22, 0.2, "rr - 1.4"], [0.22, LOW + 0.2, 0.5]], "rubber", lv=NEAR),
    lathe([[0.6, TOP - 0.02], [0.6, TOP + 0.06], [0.42, TOP + 0.1], [0.42, YW - 0.98], [0.56, YW - 0.96], [0.56, YW - 0.9], [0.3, YW - 0.89]], [0, 0, 0], "boom", ALL), ring(12, "k * 30", 0.51, TOP + 0.05, [cyl(0.02, 0.05, [0, 0, 0], "steel", NEAR)]),
    # the hinge's own tube and the lugs that the rams push
    cyl(0.17, 0.82, [0, YP - 0.41, "zh"], "boom", MID, turn=[0, 0, 90]), cyl(0.085, 1.24, [0, YP - 0.62, "zh"], "steel_brushed", MID, turn=[0, 0, 90])]
RAM, UP = 1.7, 3.0  # from the hinge to either end of a ram, and how high above level its upper end lies: the ram turns by half of what the boom turns
SPREAD = 56.0  # between the two ends, seen from the hinge, while the boom is down
PZ, PY, AZ, AY = R4(RAM * co(UP)), R4(RAM * si(UP)), R4(RAM * co(UP - SPREAD)), R4(RAM * si(UP - SPREAD))
LONG = 2 * RAM * math.sin(math.radians(SPREAD / 2))
along = lambda x, s: [x, R4(YP + AY + (PY - AY) * s / LONG), f"zh - {R4(AZ + (PZ - AZ) * s / LONG)}"]
girder += [rod(0.05, [[-0.7, YP + PY, f"zh - {PZ}"], [0.7, YP + PY, f"zh - {PZ}"]], "steel", lv=NEAR, sides=8), *[box(0.06, 0.2, 0.24, [x, YP + PY - 0.1, f"zh - {PZ}"], "boom", NEAR) for x in (-0.45, 0.45)]]
barrel = [q for x in (-0.6, 0.6) for q in (tube(0.095, [along(x, 0.04), along(x, 1.36)], [0, 0, 0], "graphite", MID), tube(0.11, [along(x, 1.26), along(x, 1.37)], [0, 0, 0], "steel", NEAR))]
plunger = [tube(0.055, [along(x, 0.08), along(x, R4(LONG))], [0, 0, 0], "chrome", MID) for x in (-0.6, 0.6)]
board = [  # lies flush with the deck while people board, over the beams and the rams
    flat_on(0.045, [[-0.83, "0 - zh - 0.34"], [0.83, "0 - zh - 0.34"], [0.83, "1.36 - rr"], [-0.83, "1.36 - rr"]], DK - 0.047, "tread_bright", ALL), *[bulbs([[x, DK - 0.05, "rr - 1.3"], [x, DK - 0.05, "zh + 0.3"]], "up", rows=0.9) for x in (-0.76, 0.76)],
    *[flat_on(0.006, [[x - 0.04, "0 - zh - 0.3"], [x + 0.04, "0 - zh - 0.3"], [x + 0.04, "1.42 - rr"], [x - 0.04, "1.42 - rr"]], DK - 0.002, "enamel_yellow", NEAR) for x in (-0.6, 0.6)], *[box(0.06, 0.05, "zh - rr + 1.5", [x, 0.31, "(zh + rr - 1.1) / 2"], "boom", NEAR) for x in (-0.7, 0.7)], box(1.56, 0.05, 0.08, [0, 0.31, "zh - 0.5 - 0.9 * i"], "boom", NEAR, count=3)]
ZD = "sqrt(rd * rd - 0.81)"
tyres = [ring(2, "(k == 0 ? 1 : -1) * atan2(0.9, zd)", "rd", YR - 0.27, [cyl(0.27, 0.17, [0, -0.085, 0], "rubber", MID, turn=[90, 0, 0], round=0.03), cyl(0.15, 0.19, [0, -0.095, 0], "lacquer_white", NEAR, turn=[90, 0, 0])], "tyre")]
drives = [box(2.02, 0.12, 0.2, [0, 0.8, "zd - 0.42"], "boom", MID, round=0.01), ring(2, "(k == 0 ? 1 : -1) * atan2(0.9, zd)", "rd", YR - 0.27, [cyl(0.05, 0.4, [0, -0.2, -0.2], "steel", NEAR, turn=[90, 0, 0]), box(0.2, 0.42, 0.16, [0, -0.34, -0.34], "boom", MID, round=0.01), cyl(0.13, 0.42, [0, -0.21, -0.63], "graphite", MID, turn=[90, 0, 0], round=0.02)])]
drives += [box(0.94, "0.8 - yd_", 0.16, [0, "yd_", "zd - 0.42"], "boom", NEAR)]

# ------------------------------------------------------------------ the pit of the hinge, the deck with its slot, the steps
PIT = -1.5
Z0, Z1 = f"(zh - {R4(PZ + 0.32)})", "(zh + 0.62)"
hole_ = lambda x, z0, z1: [[f"0 - {x}", f"0 - ({z1})"], [x, f"0 - ({z1})"], [x, f"0 - ({z0})"], [f"0 - {x}", f"0 - ({z0})"]]
cheek = [["zh - 0.42", PIT], ["zh + 0.42", PIT], ["zh + 0.42", PIT + 0.15], ["zh + 0.24", YP - 0.05], ["zh + 0.15", YP + 0.16], ["zh - 0.15", YP + 0.16], ["zh - 0.24", YP - 0.05], ["zh - 0.42", PIT + 0.15]]
pit = [
    prism(0.14, hole_("w / 2", "0 - zb - 0.25", "zf + 0.25"), [0, -0.085, 0], "asphalt", ALL, turn=[-90, 0, 0], holes=[hole_(0.88, Z0, Z1)]),
    *[box(0.12, 1.45, f"{Z1} - {Z0} + 0.24", [x, PIT, f"({Z0} + {Z1}) / 2"], "concrete_dark", MID, joined=True) for x in (-0.95, 0.95)], *[box(1.78, 1.45, 0.12, [0, PIT, z], "concrete_dark", MID, joined=True) for z in (f"{Z1} + 0.06", f"{Z0} - 0.06")], box(2.02, 0.1, f"{Z1} - {Z0} + 0.24", [0, PIT - 0.1, f"({Z0} + {Z1}) / 2"], "concrete_dark", MID),
    *[side_view(0.07, cheek, x, "boom", MID, round=0.008) for x in (-0.47, 0.47)], *[cyl(0.14, 0.06, [x, YP - 0.03, "zh"], "steel_brushed", NEAR, turn=[0, 0, 90], round=0.01) for x in (-0.54, 0.54)], *[box(0.26, R4(YP + AY - PIT + 0.04), 0.26, [x, PIT, f"zh - {AZ}"], "boom", NEAR) for x in (-0.6, 0.6)], box(1.7, 0.07, 0.9, [0, PIT, "zh"], "graphite", NEAR)]
NOSE = "(zh + 1.05)"  # the deck goes on to the front, round the hinge
TURN = "atan2(1.3, sqrt(rk * rk - 1.69))"  # half the angle that this tongue takes out of the round edge
OUT = [["1.3", f"0 - {NOSE}"], ["1.3", "0 - rk * cos(tk)"], *[[f"rk * sin(tk + (360 - 2 * tk) * {R4(q / 40)})", f"0 - rk * cos(tk + (360 - 2 * tk) * {R4(q / 40)})"] for q in range(1, 40)], ["-1.3", "0 - rk * cos(tk)"], ["-1.3", f"0 - {NOSE}"]]
inner = "(rr - 1.3)"
SLOT = [["-0.88", f"0 - {Z1}"], ["0.88", f"0 - {Z1}"], ["0.88", f"0 - {inner}"], ["0.45", f"0 - {inner}"], ["0.45", "3.3 - rr"], ["-0.45", "3.3 - rr"], ["-0.45", f"0 - {inner}"], ["-0.88", f"0 - {inner}"]]
skirt = lambda r, y: [[f"{r} * sin(tk + (360 - 2 * tk) * {R4(q / 40)})", y, f"{r} * cos(tk + (360 - 2 * tk) * {R4(q / 40)})"] for q in range(41)]
STEP_AT = (44, -44)
deck = [
    prism(DK, OUT, [0, DK / 2, 0], "tread_bright", ALL, turn=[-90, 0, 0], holes=[SLOT]), flat_on(0.02, hole_(0.87, "zh + 0.5", "zh + 0.66"), DK - 0.021, "tread_bright", MID),
    part("tube", "pa", MID, (0, 0, 0), points=[[0, 0], [0.025, 0], [0.025, 0.13], [0, 0.13]], path=skirt("(rk + 0.001)", 0.01)), bulbs(skirt("rk", DK - 0.1), "right"), part("tube", "lacquer_white", NEAR, (0, 0, 0), points=[[0, 0], [0.03, 0], [0.03, 0.12], [0, 0.12]], path=skirt("(rk + 0.001)", 0.15)),
    # where to wait and where to step up to a gondola
    lathe([["rr + 0.86", DK + 0.004], ["rr + 0.78", DK + 0.004]], [0, 0, 0], "enamel_yellow", MID, sweep="360 - 2 * sl_", turn=[0, "sl_ - 90", 0]), lathe([["rr - 0.8", DK + 0.004], ["rr - 0.88", DK + 0.004]], [0, 0, 0], "enamel_yellow", MID, sweep="360 - 2 * sl_", turn=[0, "sl_ - 90", 0]),
    ring("n_", HALF, "rr", DK, [flat_on(0.004, star(0.2, 0.09, 5), 0.0, ["enamel_yellow", "enamel_cream"], NEAR, pick="k")]),
    *[at_(f"rk * {si(a)}", 0, f"rk * {co(a)}", [box(2.2, R4(DK - 0.02 - 0.133 * (q + 1)), 0.3, [0, 0, 0.12 + 0.3 * q], "tread_bright", MID, hide="bottom") for q in range(2)] + [box(2.2, 0.012, 0.04, [0, R4(DK - 0.024 - 0.133 * (q + 1)), 0.25 + 0.3 * q], "enamel_yellow", NEAR) for q in range(2)]
          + [rod(0.021, eased([[x, 0.02, 0.62], [x, 0.98, 0.62], [x, 1.28, 0.06], [x, DK, 0.06]], 0.1), "chrome", lv=MID, sides=6) for x in (-1.13, 1.13)], str(a)) for a in STEP_AT]]
deck = [{**p, "when": "lit"} if str(p["material"]).startswith("bulbs") else p for p in flat_list(deck)]

# ------------------------------------------------------------------ under the wheel, behind the boom's end: a painted board and the power pack
def chute(x, y, r, a, b, lv=NEAR):
    """A parachute in flat pieces: five gores with their hem, the lines, a parcel."""
    top = lambda t: [x + r * co(180 - 180 * t), y + 0.86 * r * si(180 - 180 * t)]
    out = []
    for q in range(5):
        arc, mid_ = [top(q / 5 + s / 15) for s in range(4)], x - r + r * 2 * (q + 0.5) / 5
        out.append(prism(0.016, acw([(R4(c), R4(d)) for c, d in [*arc, (x - r + r * 2 * (q + 1) / 5, y - 0.02), (mid_, y + 0.07 * r), (x - r + r * 2 * q / 5, y - 0.02)]]), [0, 0, 0], a if q % 2 == 0 else b, lv))
    out += [rod(0.006, [[R4(x - r + r * 2 * q / 5), R4(y - 0.02), 0], [R4(x), R4(y - 1.15 * r), 0]], "enamel_night", lv=lv, sides=3) for q in range(6)]
    return out + [box(R4(0.34 * r), R4(0.34 * r), 0.03, [R4(x), R4(y - 1.4 * r), 0], a, lv, round=0.004)]


DOTS = lambda spots, z: [prism(0.012, [[R4(x + r * co(q * 22.5)), R4(y + r * si(q * 22.5))] for q in range(16)], [0, 0, z], m, NEAR) for x, y, r, m in spots]
moved = lambda x, y, z, parts: [{**p, "at": [f"{x} + {p['at'][0]}", f"{y} + {p['at'][1]}", f"{z} + {p['at'][2]}"]} for p in flat_list(parts)]
BZ = -1.75
back_board = [box(3.0, 0.95, 0.5, [0, DK, BZ - 0.3], "boom", ALL, round=0.02), box(2.86, 0.8, 0.02, [0, DK + 0.075, BZ - 0.05], "lacquer_white", MID),
              moved(0, DK + 0.075, BZ - 0.04, DOTS([(-0.62, 0.62, 0.1, "enamel_yellow"), (-0.4, 0.22, 0.13, "enamel_blue"), (0.42, 0.6, 0.12, "enamel_red"), (0.62, 0.2, 0.09, "enamel_green"), (0.05, 0.2, 0.09, "enamel_orange"), (-1.3, 0.12, 0.07, "enamel_green"), (1.3, 0.12, 0.07, "enamel_blue"), (0.0, 0.62, 0.07, "enamel_purple")], 0) + [{**p, "at": [p["at"][0], p["at"][1], p["at"][2] + 0.004]} for p in chute(-0.98, 0.4, 0.26, "enamel_red", "enamel_yellow") + chute(0.98, 0.4, 0.26, "enamel_blue", "enamel_yellow")]),
              box(0.5, 0.5, 0.02, [-0.7, DK + 0.2, BZ - 0.56], "graphite", NEAR), *[box(0.62, 0.028, 0.03, [0.7, f"{DK + 0.2} + 0.07 * i", BZ - 0.56], "graphite", NEAR, count=8)],
              *[bulbs([[-1.44, y, BZ - 0.05], [1.44, y, BZ - 0.05]], "right") for y in (DK + 0.075, DK + 0.875)]]

# ------------------------------------------------------------------ the sign over the way in, the fence, the operator, the pennants
SX, SW = "(2.55 - w / 2)", 4.3
arch = [
    *[rod(0.06, [[f"{SX} + {x}", 0, "zf"], [f"{SX} + {x}", "h - 0.5", "zf"]], "metal", sides=8) for x in (-1.75, 1.75)], *[box(0.36, 0.03, 0.36, [f"{SX} + {x}", 0, "zf"], "graphite", NEAR) for x in (-1.75, 1.75)], *[rod(0.03, [[f"{SX} + {x}", 0.03, "zf - 0.75"], [f"{SX} + {x}", 2.1, "zf - 0.04"]], "metal", lv=NEAR) for x in (-1.75, 1.75)],
    *moved(SX, "(h - 1.36)", "zf + 0.1", [
        prism(0.16, [[-SW / 2, 0], [SW / 2, 0], [SW / 2, 1.0], [SW / 2 - 0.9, 1.12], [0, 1.36], [0.9 - SW / 2, 1.12], [-SW / 2, 1.0]], [0, 0, 0], "pa", ALL, round=0.016), prism(0.016, [[-SW / 2 + 0.15, 0.15], [SW / 2 - 0.15, 0.15], [SW / 2 - 0.15, 0.87], [SW / 2 - 0.94, 0.98], [0, 1.2], [0.94 - SW / 2, 0.98], [0.15 - SW / 2, 0.87]], [0, 0, 0.084], "lacquer_white", ALL),
        DOTS([(-1.72, 0.7, 0.1, "enamel_yellow"), (-1.42, 0.86, 0.06, "enamel_green"), (1.72, 0.7, 0.1, "enamel_blue"), (1.4, 0.87, 0.06, "enamel_orange"), (-0.95, 0.88, 0.07, "enamel_blue"), (0.95, 0.88, 0.07, "enamel_yellow"), (0.62, 0.97, 0.05, "enamel_red"), (-0.62, 0.97, 0.05, "enamel_purple")], 0.096),
        [{**p, "at": [p["at"][0], p["at"][1], 0.102]} for p in chute(0, 0.96, 0.18, "enamel_red", "enamel_yellow")], word("PARATROOPER", 0.38, [0.02, 0.2, 0.1], "enamel_night", r=0.085, lv=NEAR, sides=4), word("PARATROOPER", 0.38, [0, 0.22, 0.118], "enamel_red", r=0.1, lv=MID, sides=4),
        *[bulbs(q, "right") for q in ([[-SW / 2 + 0.06, 0.07, 0.08], [SW / 2 - 0.06, 0.07, 0.08]], [[-SW / 2 + 0.1, 0.94, 0.08], [0.92 - SW / 2, 1.05, 0.08], [0, 1.285, 0.08], [SW / 2 - 0.92, 1.05, 0.08], [SW / 2 - 0.1, 0.94, 0.08]])]])]
recoloured = lambda parts: json.loads(json.dumps(parts).replace("0 - kx", "kz").replace('"pc"', '"boom"').replace('"pd"', '"enamel_yellow"'))
GX = "(w / 2 - 2.55)"
GATES = [(f"{SX} - 0.62", "ENTER", ("Entrada", "Way in")), (f"{GX} - 0.62", "EXIT", ("Saída", "Way out"))]
HW, DB, DF = "(w / 2 - 0.16)", "zb", "zf"
fence = recoloured([barriers(f"0 - {HW}", DF, 0, f"({SX} - 0.66 + {HW})", 1), barriers(f"{SX} + 0.66", DF, 0, f"({GX} - {SX} - 1.32)", "round((w - 6.4) / 2.3)"), barriers(f"{GX} + 0.66", DF, 0, f"({HW} - {GX} - 0.66)", 1),
                    barriers(HW, DF, 90, f"({DF} + {DB})", "nd"), barriers(f"0 - {HW}", f"0 - {DB}", -90, f"({DF} + {DB})", "nd"), barriers(HW, f"0 - {DB}", 180, f"2 * {HW}", "round(w / 2.4)")])
fence = [{**p, "levels": NEAR} if p["shape"] == "prism" and p["material"] == "pb" else p for p in flat_list(fence)]  # from afar the star is enough
gates = recoloured([turned(f"gate{q}", at_(x, 0.04, DF, leaf(text), "0")) for q, (x, text, _) in enumerate(GATES)])
pennant = lambda x, s: [rod(0.022, [[x, 0, "zf - 0.35"], [f"{x} + {s * 0.12}", 3.4, "zf - 0.35"]], "metal", sides=6), box(0.2, 0.03, 0.2, [x, 0, "zf - 0.35"], "graphite", NEAR), prism(0.008, acw([(0, 0), (0, 0.6), (s * 0.85, 0.24)]), [f"{x} + {s * 0.115}", 2.76, "zf - 0.35"], "enamel_yellow", ALL)]
bin_ = [box(0.9, 1.1, 0.7, ["1.2 - w / 2", 0.06, "1.1 - zb"], "machine_grey", ALL, round=0.02), box(0.96, 0.06, 0.76, ["1.2 - w / 2", 0, "1.1 - zb"], "graphite", MID), box(0.36, 0.5, 0.02, ["1.05 - w / 2", 0.45, "1.45 - zb"], "graphite", NEAR), box(0.14, 0.14, 0.03, ["1.5 - w / 2", 0.8, "1.45 - zb"], "signal_amber", NEAR), rod(0.03, [["1.7 - w / 2", 0.3, "1.1 - zb"], ["1.95 - w / 2", 0.03, "1.1 - zb"], ["0 - rk * 0.68", 0.03, "0 - rk * 0.66"]], "rubber", lv=NEAR)]

# ------------------------------------------------------------------ how it moves
T = 7.5
GA = "i * 360 / n_"
PIVOT = [f"rr * sin({GA})", YW, f"rr * cos({GA})"]
LED = {"with": "spin"}
turning = lambda id, way, under: dict(id=id, **LED, name=two("Prumo das gôndolas", "Gondolas kept plumb"), kind="hinge", each="n_", axis=[0, 1, 0], at=PIVOT, open=way * 360, seconds=T, loop=True, on=under)
leaning = lambda id, axis, open_, under, **k: dict(id=id, **LED, name=two("Gôndolas penduradas", "Gondolas hanging"), kind="hinge", each="n_", axis=axis, at=PIVOT, open=open_, seconds=14, on=under)
HANG = [  # outwards by the turning; then the wheel's lean taken back, part of it about the boom's axis and part about its mirror in the gondola: together nearly all of it about the bar, a third across it, as far as the canopy has room
    leaning("fly", [f"cos({GA})", 0, f"0 - sin({GA})"], -15, "spin"), turning("undo", -1, "fly"), leaning("level", [1, 0, 0], "0 - 0.64 * lean", "undo"), turning("redo", 1, "level"), turning("more", 1, "redo"), leaning("mirror", [f"cos(2 * {GA})", 0, f"0 - sin(2 * {GA})"], "0 - 0.3 * lean", "more"), turning("hang", -1, "mirror")]
moving = [
    dict(id="spin", name=two("Girar", "Ride"), kind="hinge", axis=[0, 1, 0], at=[0, 0, 0], open=360, seconds=T, loop=True, on="boom"), dict(id="boom", **LED, name=two("Lança", "Boom"), kind="hinge", axis=[1, 0, 0], at=[0, YP, "zh"], open="lean", seconds=14),
    dict(id="ram", **LED, name=two("Cilindros", "Rams"), kind="hinge", axis=[1, 0, 0], at=[0, R4(YP + AY), f"zh - {AZ}"], open="lean / 2", seconds=14), dict(id="rod_", **LED, name=two("Hastes", "Ram rods"), kind="hinge", axis=[1, 0, 0], at=[0, R4(YP + PY), f"zh - {PZ}"], open="0 - lean / 2", seconds=14, on="boom"), *HANG,
    dict(id="tyre", **LED, name=two("Pneus do acionamento", "Driving tyres"), kind="hinge", each=2, axis=["(i == 0 ? 0.9 : -0.9) / rd", 0, "zd / rd"], at=["i == 0 ? 0.9 : -0.9", YR - 0.27, "zd"], open=-360, seconds=f"{T} * 0.27 / rd", loop=True, on="boom"),
    dict(id="bars", name=two("Barras de colo", "Lap bars"), kind="hinge", each="n_", axis=[f"sin({GA})", 0, f"cos({GA})"], at=[f"rr * sin({GA}) - {-BAR_AT[0]} * cos({GA})", YW + BAR_AT[1], f"rr * cos({GA}) + {-BAR_AT[0]} * sin({GA})"], open=78, seconds=1.4, on="hang", say=dict(pt=["Abrir as barras", "Fechar as barras"], en=["Open the bars", "Close the bars"])),
    *[dict(id=f"gate{q}", name=two(*what), kind="hinge", axis=[0, 1, 0], at=[x, 0, DF], open=-92, seconds=1.2, when="fence") for q, (x, _, what) in enumerate(GATES)]]

shift = lambda p: {**p, "at": [p["at"][0], p["at"][1], f"{p['at'][2]} + zo" if p["at"][2] != 0 else "zo"]}
SEATS = "(floor(i / 2) * 360 / n_)"
place = lambda out, x=0: [f"(rr + {out}) * sin({SEATS})", 0, f"(rr + {out}) * cos({SEATS})"]
lights = [
    dict(moves="spin", at=["rr * 0.6 * sin(i * 90)", YW + 1.0, "rr * 0.6 * cos(i * 90)"], count=4, lumens=3200, kelvin=3000, when="lit"), dict(at=[0, 1.9, "zh + 2.2"], lumens=1500, kelvin=3000, when="lit"), dict(at=[SX, "h - 0.6", "zf + 1.5"], lumens=1300, kelvin=3000, when="lit"), dict(at=["(i == 0 ? -1 : 1) * rk * 0.8", 2.6, "rk * 0.75"], count=2, lumens=1500, kelvin=3000, when="lit"), dict(at=[0, 1.7, -3.4], lumens=1300, kelvin=3000, when="lit"), dict(at=["kx", 2.2, "kz"], lumens=600, kelvin=3000, when="lit && fence")]

ride = recipe("paratrooper", "Paratrooper", "Usual sizes, from photographs and fair listings: wheel of 10 to 12 m with 8 to 12 two-seat gondolas under canopies of 1.8 m, boarded level and lifted to lean 35 to 55 degrees, about 8 to 10 turns per minute, 10 to 13 m high when lifted", ["w", "h", "dd"],
    [length("w", "Largura com a grade", "Width with its fence", 14.6, 13.4, 18, "r"), length("h", "Altura do letreiro", "Height of the sign", 4.4, 4.3, 5.4, "y"), angle("lean", "Inclinação da roda erguida", "How far the lifted wheel leans", 48, 35, 55),
     choice("canopy", "Coberturas", "Canopies", "shell", ("shell", "Casco liso", "Smooth shell"), ("gores", "Gomos de paraquedas", "Parachute gores")), choice("paint", "Cores das gôndolas", "Gondola colours", "many", ("many", "Várias", "Several"), ("one", "Uma só", "One")), PAINT("one_", "Gôndolas", "Gondolas", "enamel_red", "paint == 1"),
     PAINT("metal", "Roda", "Wheel", "lacquer_white"), PAINT("boom", "Lança e anel", "Boom and ring", "enamel_blue"), PAINT("pa", "Primeira cor (placas)", "First colour (boards)", "enamel_red"), PAINT("pb", "Segunda cor (placas)", "Second colour (boards)", "enamel_yellow", "fan || fence"), PAINT("bars", "Grade", "Fence", "galvanised", "fence"),
     switch("fan", "Painéis pintados na roda", "Painted sheets in the wheel", True), switch("lit", "Lâmpadas", "Bulbs", True), switch("fence", "Grade em volta", "Fence round it", True)],
    [shift(p) for p in flat_list([pit, deck, back_board, turned("boom", girder, board, drives), turned("ram", barrel), turned("rod_", plunger), tyres, wheel, gondolas, on("fence", [fence, gates, arch, recoloured(KIOSK), pennant("0.45 - w / 2", 1), pennant("w / 2 - 0.45", -1), bin_])])],
    dict(rr="w / 2 - 2.3", n_="clamp(floor(180 / atan2(1.52, sqrt(rr * rr - 2.3104))), 8, 12)", bh="rr * sin(180 / n_) - 0.46", tn_="tan(180 / n_)", rho="sqrt(rr * rr + bh * bh)", gap_="180 / n_ - atan2(bh, rr)", rd="0.56 * rr", zd=ZD, zh="rr + 1.5", rk="rr + 1.42", tk=TURN, sl_=f"atan2(0.9, rr - 0.88)", ru_="max(3, round((rr - 2.6) / 0.55) + 1)", yd_=f"{TOP} - {R4(TOP - 0.33)} * (zd - 0.92) / (rr - 1.8) - 0.05",
         zf="zh + 3.3", zb="rr + 2.1", nd="round((zf + zb) / 2.4)", kx="w / 2 - 1.62", kz="1.62 - zb", dd="zf + zb + 0.5", zo="(zb - zf) / 2"),
    cut=dict(w=1.76, d="dd"), clear=dict(front=2), below=1.65, over=0.16, loose=True,
    moving=[{**m, "at": [m["at"][0], m["at"][1], f"{m['at'][2]} + zo" if m["at"][2] != 0 else "zo"]} for m in moving],
    lights=[shift(l) for l in lights],
    anchors=[anchor("ride", "sit", [f"(rr + (i % 2 == 0 ? 0.24 : -0.24)) * sin({SEATS}) - 0.1 * cos({SEATS})", YW - 1.49, f"(rr + (i % 2 == 0 ? 0.24 : -0.24)) * cos({SEATS}) + 0.1 * sin({SEATS}) + zo"], f"{SEATS} + 90", count="2 * n_"), anchor("way_in", "stand", [f"0 - rk * {si(44)} * 0.97", DK, f"rk * {co(44)} * 0.97 + zo"], 136), anchor("operator", "hand", ["kx - 0.45", 1.18, "kz + 0.45 + zo"], 315, when="fence")],
    facts=[fact("gondolas", "Gôndolas", "Gondolas", "n_"), fact("seats", "Lugares", "Seats", "2 * n_"), fact("wheel", "Diâmetro da roda", "Diameter of the wheel", "2 * rr", "m"), fact("top", "Altura com a roda erguida", "Height with the wheel lifted", f"{YP} + (zh + rr) * sin(lean) + {R4(YW - YP)} * cos(lean) + 0.3", "m")])

if __name__ == "__main__":
    save(ride)
