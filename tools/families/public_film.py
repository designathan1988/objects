"""interior.culture, the projection booth. The projector is drawn from photographs of a 1940s machine on its pedestal and of one with a lens turret: it throws its
picture to the right (+x), the film runs on the side that looks to the front (+z). Usage: python3 tools/make.py public_film.py"""
from public_kit import *

OY = 1.36  # the axis of the light
FZ = 0.035  # the plane the film runs in
P = lambda parts: shifted_("px", 0, "pz", parts)
side = lambda deep, points, z, m, lv=NEAR, **k: prism(deep, points, [0, 0, z], m, lv, **k)  # an outline (x, y) seen from the front
box_x = lambda long, points, x, y, z, m, lv=NEAR, **k: prism(long, points, [x, y, z], m, lv, turn=[0, 90, 0], **k)  # an outline (-z, y) drawn out along x
knob = lambda r, x, y, z, m="plastic_black", long=0.03: turned_z([[0, long], [r * 0.72, long], [r, long * 0.72], [r, long * 0.25], [r * 0.6, 0], [r * 0.3, -0.02]][::-1], x, y, z, m)
screw = lambda x, y, z: along_z(0.006, 0.006, x, y, z, "steel", NEAR)

# ------------------------------------------------------------------ pedestal, table, lamp house
COLUMN = acw_(spline([(-0.25, 0.04), (-0.235, 0.075), (-0.215, 0.14), (-0.21, 0.24)], 4) + [(-0.21, 0.93), (0.2, 0.93)] + spline([(0.2, 0.3), (0.21, 0.19), (0.245, 0.11), (0.32, 0.07), (0.47, 0.052), (0.47, 0.04)], 5))
stand = [
    prism(0.04, curved([(-0.3, -0.24, 0.03), (0.52, -0.24, 0.03), (0.52, 0.24, 0.03), (-0.3, 0.24, 0.03)]), [0.0, 0.02, 0], "body", MID, turn=[-90, 0, 0], round=0.008), *[cyl(0.014, 0.012, [x, 0.04, z], "steel", NEAR) for x in (-0.26, 0.48) for z in (-0.2, 0.2)],
    side(0.34, COLUMN, 0, "body", MID, round=0.014), box(0.7, 0.9, 0.36, [0.05, 0, 0], "body", FAR),
    box(0.24, 0.3, 0.006, [-0.005, 0.32, 0.171], "body", NEAR, round=0.002), knob(0.013, 0.08, 0.6, 0.174, "steel", 0.014), box(0.44, 0.03, 0.37, [-0.005, 0.915, 0], "body", NEAR, round=0.008),
    # the wheel that tilts the table, the table, its hinge
    cyl(0.018, 0.09, [-0.14, 0.94, 0.06], "steel", NEAR), lathe([[0.062, 0], [0.075, 0.006], [0.078, 0.014], [0.07, 0.022], [0.06, 0.016], [0.062, 0]], [-0.14, 0.965, 0.06], "graphite", NEAR), *[box(0.13, 0.008, 0.014, [-0.14, 0.972, 0.06], "graphite", NEAR, turn=[0, a, 0]) for a in (0, 60, 120)],
    side(0.26, curved([(-0.38, 1.05, 0.012), (-0.38, 1.08, 0.012), (0.34, 1.08, 0.01), (0.34, 0.98, 0.02), (0.22, 0.965, 0.04), (0.1, 1.035, 0.1)]), -0.01, "body", MID, round=0.01), along_z(0.035, 0.3, 0.12, 0.985, 0, "steel"), box(0.12, 0.05, 0.2, [0.12, 0.93, 0], "body", NEAR, round=0.01)]
HOUSE = curved([(-0.225, -0.245, 0.05), (0.225, -0.245, 0.05), (0.225, 0.255, 0.16), (-0.225, 0.255, 0.16)], 9)
inset = lambda g: [[R4(x * (1 - g / 0.225)), R4(0.005 + (y - 0.005) * (1 - g / 0.25))] for x, y in HOUSE]
LX, LL = -0.14, 0.6  # its middle and its length
lamp_house = [
    box_x(LL, HOUSE, LX, OY, 0, "body", ALL, round=0.012), box_x(LL + 0.05, inset(0.014), LX, OY, 0, "body", MID, round=0.012), box_x(LL + 0.09, inset(0.045), LX, OY, 0, "body", NEAR, round=0.016),
    # the door: bright metal, a window of dark glass in a frame, a row of air holes, a rod and two catches over it
    box(LL - 0.05, 0.31, 0.012, [LX - 0.01, OY - 0.2, 0.226], "steel_brushed", ALL, round=0.005), box(LL - 0.03, 0.33, 0.006, [LX - 0.01, OY - 0.21, 0.224], "graphite", NEAR, round=0.003),
    prism(0.026, curved([(-0.09, -0.055, 0.022), (0.09, -0.055, 0.022), (0.09, 0.055, 0.022), (-0.09, 0.055, 0.022)]), [LX - 0.16, OY - 0.01, 0.238], "graphite", MID, round=0.006, holes=[cw_(curved([(-0.062, -0.03, 0.01), (0.062, -0.03, 0.01), (0.062, 0.03, 0.01), (-0.062, 0.03, 0.01)]))]), box(0.13, 0.064, 0.006, [LX - 0.16, OY - 0.042, 0.234], "glass_amber", NEAR), box(0.13, 0.064, 0.003, [LX - 0.16, OY - 0.042, 0.2315], "lamp_warm_", NEAR),
    *[along_z(0.0075, 0.004, LX - 0.24 + 0.05 * q, OY - 0.17, 0.2325, "lacquer_black") for q in range(10)], along_x(0.007, LL - 0.02, LX - 0.01, OY + 0.125, 0.233, "chrome"), *[along_x(0.013, 0.03, LX - 0.01 + s * 0.27, OY + 0.125, 0.233, "graphite") for s in (1, -1)], along_x(0.004, 0.2, LX + 0.13, OY + 0.02, 0.238, "chrome"), *[knob(0.017, LX + s * 0.23, OY + 0.125, 0.245, "ivory_", 0.03) for s in (1,)],
    # the shoulders: raised ribs, a gauge, a carrying handle; vents behind
    *[rod(0.007, [[LX - 0.17 + 0.03 * q, OY + 0.17 + 0.032 * q, R4(0.219 - 0.013 * q - 0.008 * q * q)], [LX + 0.12, OY + 0.17 + 0.032 * q, R4(0.219 - 0.013 * q - 0.008 * q * q)]], "steel_brushed", lv=NEAR, sides=6) for q in range(3)],
    turned_z([[0.0, 0.012], [0.034, 0.012], [0.042, 0.008], [0.044, 0.0]][::-1], LX + 0.23, OY + 0.055, 0.226, "steel_brushed"), along_z(0.034, 0.002, LX + 0.23, OY + 0.055, 0.2385, "paper_white"), box(0.004, 0.026, 0.002, [LX + 0.232, OY + 0.055, 0.24], "sign_red", NEAR, turn=[0, 0, -35]),
    *[box(0.2, 0.012, 0.012, [LX, OY - 0.1 + 0.03 * q, -0.227], "lacquer_black", NEAR) for q in range(7)], rod(0.008, [[LX - 0.12, OY + 0.25, 0.05], [LX - 0.12, OY + 0.3, 0.05], [LX + 0.12, OY + 0.3, 0.05], [LX + 0.12, OY + 0.25, 0.05]], "steel", lv=NEAR, sides=8),
    # the flue: collar, pipe with its bands up to the ceiling
    lathe([[0.1, 0], [0.105, 0.03], [0.09, 0.05], [0.088, 0.1], [0.094, 0.11], [0.094, 0.13], [0.082, 0.13]], [LX, OY + 0.245, -0.06], "galvanised", NEAR), cyl(0.08, f"hc - {R4(OY + 0.35)}", [LX, OY + 0.35, -0.06], "galvanised", ALL), lathe([[0.081, 0], [0.087, 0.006], [0.087, 0.02], [0.081, 0.026]], [LX, f"{R4(OY + 0.35)} + (hc - {R4(OY + 0.35)}) * (i + 1) / 4", -0.06], "galvanised", NEAR, count=3), lathe([[0.15, -0.02], [0.13, -0.012], [0.082, -0.01]][::-1], [LX, "hc", -0.06], "galvanised", NEAR),
    # behind: the drum of the mirror, its wheels
    turned_x([[0, -0.1], [0.12, -0.1], [0.145, -0.085], [0.155, -0.06], [0.155, -0.03], [0.17, -0.02], [0.17, 0.0]], LX - LL / 2 - 0.03, OY, 0, "body", MID), *[q for y, z, m in ((0.09, 0.05, "ivory_"), (0.0, 0.09, "ivory_"), (-0.09, 0.05, "ivory_"), (0.0, -0.05, "plastic_black")) for q in (along_x(0.006, 0.07, LX - LL / 2 - 0.155, OY + y, z, "chrome"), turned_x([[0, -0.03], [0.018, -0.028], [0.023, -0.016], [0.018, -0.002], [0, 0]], LX - LL / 2 - 0.18, OY + y, z, m))],
    # the tube of light between it and the head
    turned_x([[0.1, 0.0], [0.1, 0.02], [0.075, 0.035], [0.055, 0.1], [0.055, 0.13]], LX + LL / 2 + 0.03, OY, 0, "graphite", NEAR)]

# ------------------------------------------------------------------ the head: gate, sprockets, shutter, turret with two lenses, sound head, motor
HX = 0.34  # where it begins
CAST = curved([(HX, 1.135, 0.012), (HX + 0.25, 1.135, 0.012), (HX + 0.25, 1.22, 0.0), (HX + 0.235, 1.25, 0.02), (HX + 0.235, 1.55, 0.05), (HX + 0.19, 1.645, 0.04), (HX + 0.05, 1.645, 0.03), (HX, 1.6, 0.03)])
sprocket = lambda x, y, r=0.022: [turned_z([[0, 0.052], [r * 0.5, 0.052], [r * 0.5, 0.047], [r + 0.006, 0.047], [r + 0.006, 0.042], [r, 0.04], [r, 0.012], [r + 0.006, 0.01], [r + 0.006, 0.005], [r * 0.6, 0.005], [r * 0.6, -0.02]][::-1], x, y, 0.008, "chrome")]
pad = lambda x, y, r=0.013: [turned_z([[0, 0.05], [0.006, 0.05], [0.006, 0.045], [r, 0.045], [r, 0.008], [0.005, 0.006], [0.005, -0.02]][::-1], x, y, 0.008, "steel_brushed")]
LENS = [[0.052, -0.1], [0.058, -0.095], [0.058, -0.02], [0.066, -0.018], [0.066, 0.012], [0.056, 0.016], [0.056, 0.05], [0.05, 0.056], [0.05, 0.075], [0.044, 0.078], [0.036, 0.055], [0.034, 0.052]]
lens_ = lambda z, k=1.0: [turned_x([[R4(a * k), R4(b * k)] for a, b in LENS], HX + 0.275, OY, z, "gold", MID, moves="turret"), turned_x([[0.036 * k, 0.05 * k], [0.02 * k, 0.057 * k], [0, 0.06 * k]], HX + 0.275, OY, z, "glass_lens", NEAR, moves="turret"), turned_x([[R4(0.059 * k), R4(-0.012 * k)], [R4(0.067 * k), R4(-0.01 * k)], [R4(0.067 * k), R4(0.004 * k)], [R4(0.059 * k), R4(0.006 * k)]], HX + 0.275, OY, z, "steel_brushed", NEAR, moves="turret")]
TZ = 0.085  # the middle of the turret: its lenses lie as far on either side of it
WINDOW = cw_(curved([(HX + 0.03, 1.17, 0.012), (HX + 0.215, 1.17, 0.012), (HX + 0.215, 1.6, 0.03), (HX + 0.03, 1.6, 0.02)]))
head = [
    side(0.12, CAST, -0.09, "body", MID, round=0.01), side(0.012, CAST, -0.026, "steel_brushed", NEAR, holes=[]), side(0.05, CAST, -0.012, "body", NEAR, holes=[WINDOW], round=0.004),
    # shutter drum behind the gate, with its axle
    turned_x([[0, -0.018], [0.14, -0.018], [0.15, -0.01], [0.15, 0.012], [0.14, 0.02], [0, 0.02]], HX - 0.03, OY + 0.05, -0.075, "body", NEAR), turned_x([[0, 0.0], [0.03, 0.0], [0.026, 0.02], [0, 0.022]], HX - 0.01, OY + 0.05, -0.075, "steel", NEAR),
    # the gate: two bright runners, the lit aperture, its lever
    box(0.03, 0.2, 0.05, [HX + 0.095, OY - 0.1, 0.008], "steel_brushed", NEAR, round=0.004), box(0.02, 0.17, 0.055, [HX + 0.127, OY - 0.085, 0.008], "chrome", NEAR, round=0.003), box(0.05, 0.09, 0.04, [HX + 0.06, OY - 0.045, 0.004], "graphite", NEAR, round=0.004), box(0.012, 0.026, 0.004, [HX + 0.113, OY - 0.013, 0.034], "lamp_warm_", NEAR), rod(0.005, [[HX + 0.135, OY + 0.06, 0.03], [HX + 0.165, OY + 0.075, 0.07], [HX + 0.165, OY + 0.075, 0.1]], "chrome", lv=NEAR, sides=6), knob(0.013, HX + 0.165, OY + 0.075, 0.1),
    sprocket(HX + 0.07, 1.565), pad(HX + 0.035, 1.585), pad(HX + 0.1, 1.545), sprocket(HX + 0.13, OY - 0.135, 0.018), pad(HX + 0.165, OY - 0.13), sprocket(HX + 0.075, 1.19), pad(HX + 0.045, 1.215),
    # knobs of the operator
    *[q for x, y, r in ((HX + 0.19, 1.59, 0.024), (HX + 0.19, OY - 0.15, 0.03)) for q in (along_z(0.008, 0.07, x, y, 0.03, "chrome"), knob(r, x, y, 0.065))],
    # the turret: a cast ring, a disc that turns in it, two gilt lenses with their rings and coated glass
    turned_x([[0.0, -0.03], [0.17, -0.03], [0.178, -0.024], [0.178, 0.004], [0.17, 0.01], [0.163, 0.01], [0.163, 0.004]], HX + 0.265, OY, TZ, "body", MID), turned_x([[0, 0.0], [0.16, 0.0], [0.16, 0.014], [0.155, 0.018], [0, 0.018]], HX + 0.263, OY, TZ, "graphite", MID, moves="turret"), box(0.05, 0.1, 0.12, [HX + 0.225, OY + 0.13, 0.0], "body", NEAR, round=0.01),
    lens_(0.0), lens_(2 * TZ, 0.86), *[{**along_x(0.012, 0.012, HX + 0.285, OY + s * 0.115, TZ, "steel"), "moves": "turret"} for s in (1, -1)], {**along_x(0.02, 0.02, HX + 0.287, OY, TZ, "steel"), "moves": "turret"}, box(0.04, 0.05, 0.03, [HX + 0.27, OY + 0.16, TZ + 0.06], "body", NEAR, round=0.006), rod(0.006, [[HX + 0.29, OY + 0.185, TZ + 0.06], [HX + 0.33, OY + 0.2, TZ + 0.06]], "chrome", lv=NEAR, sides=6),
    # the sound head: box, bright drum, lamp cover, plate
    side(0.15, curved([(HX - 0.05, 0.965, 0.02), (HX + 0.27, 0.965, 0.02), (HX + 0.27, 1.135, 0.02), (HX - 0.05, 1.135, 0.02)]), -0.085, "body", MID, round=0.012), along_z(0.036, 0.04, HX + 0.06, 1.075, 0.03, "chrome"), along_z(0.044, 0.008, HX + 0.06, 1.075, 0.008, "steel_brushed"), along_z(0.012, 0.02, HX + 0.06, 1.075, 0.055, "steel"), turned_z([[0.03, -0.012], [0.03, 0.03], [0.024, 0.036], [0, 0.037]], HX - 0.012, 1.075, 0.005, "graphite"), pad(HX + 0.12, 1.035, 0.016), sprocket(HX + 0.17, 1.065), pad(HX + 0.215, 1.03, 0.016), prism(0.004, ring_(0.022, 24, HX + 0.225, 1.105), [0, 0, -0.006], "brass", NEAR),
    # the motor under the lens: ribs along it, a grille at its end, its lead
    turned_x([[0, 0.0], [0.05, 0.0], [0.07, 0.015], [0.078, 0.03], [0.078, 0.19], [0.07, 0.21], [0.05, 0.225], [0.05, 0.215], [0, 0.215]], HX + 0.27, 1.02, -0.1, "body", MID), *[box(0.15, 0.006, 0.012, [HX + 0.38, R4(1.017 + 0.083 * si(a)), R4(-0.1 + 0.083 * co(a))], "body", NEAR, turn=[-a, 0, 0]) for a in range(0, 360, 20)], *[box(0.004, 0.09 - 0.02 * abs(q), 0.005, [HX + 0.488, R4(1.02 - 0.045 + 0.01 * abs(q)), R4(-0.1 + 0.016 * q)], "graphite", NEAR) for q in (-2, -1, 0, 1, 2)], box(0.07, 0.05, 0.05, [HX + 0.36, 1.095, -0.1], "graphite", NEAR, round=0.006), tube(0.007, [[HX + 0.36, 1.13, -0.1], [HX + 0.36, 1.18, -0.12], [HX + 0.26, 1.2, -0.14]], [0, 0, 0], "steel", NEAR, bend=0.03), rod(0.009, [[HX + 0.49, 1.02, -0.1], [HX + 0.53, 1.02, -0.1]], "chrome", lv=NEAR, sides=8), turned_x([[0, 0.0], [0.03, 0.0], [0.034, 0.01], [0.03, 0.022], [0, 0.024]], HX + 0.53, 1.02, -0.1, "plastic_black")]

# ------------------------------------------------------------------ what holds the film: open reels, or closed magazines, or the tower with its platters
RU, RD, RR = (HX + 0.17, 1.99), (HX + 0.33, 0.6), 0.275
SLOTS = [cw_(curved([(R4(0.085 * co(a - 24)), R4(0.085 * si(a - 24)), 0.012), (R4(0.085 * co(a + 24)), R4(0.085 * si(a + 24)), 0.012), *[(R4(0.222 * co(a + b)), R4(0.222 * si(a + b)), 0.02 if abs(b) == 27 else 0) for b in (27, 13, 0, -13, -27)]], 4)) for a in range(18, 378, 72)]


def reel(c, full, id):
    """An open reel: two pierced flanges, a hub, the film wound between them (`full`: how far out)."""
    x, y = c
    return moves_(id, [*[prism(0.0025, ring_(RR, 48), [x, y, R4(FZ + s * 0.0215)], "alu_natural", MID if s > 0 else NEAR, holes=SLOTS) for s in (1, -1)], turned_z([[RR - 0.004, 0.0], [RR + 0.002, 0.002], [RR + 0.002, 0.004], [RR - 0.004, 0.006]], x, y, FZ + 0.0185, "alu_natural"), along_z(full, 0.034, x, y, FZ, "film_", MID), *[turned_z([[full * f, 0.0172], [full * f - 0.004, 0.0172]], x, y, FZ, "graphite") for f in (0.62, 0.8, 0.93)], along_z(0.045, 0.05, x, y, FZ, "steel_brushed"), along_z(0.012, 0.09, x, y, FZ + 0.015, "chrome"), box(0.05, 0.012, 0.01, [x, y - 0.006, FZ + 0.058], "steel", NEAR)])


arms = [side(0.035, curved([(HX + 0.07, 1.6, 0.0), (HX + 0.19, 1.6, 0.0), (HX + 0.2, 1.97, 0.04), (RU[0] + 0.035, RU[1] + 0.035, 0.03), (RU[0] - 0.035, RU[1] + 0.035, 0.03), (HX + 0.115, 1.9, 0.1)]), -0.06, "body", MID, round=0.008), along_z(0.03, 0.05, *RU, -0.025, "body"),
        side(0.035, curved([(HX + 0.14, 1.0, 0.0), (HX + 0.25, 1.0, 0.0), (RD[0] + 0.035, RD[1] + 0.02, 0.03), (RD[0] + 0.02, RD[1] - 0.035, 0.03), (RD[0] - 0.035, RD[1] - 0.02, 0.03)]), -0.06, "body", MID, round=0.008), along_z(0.03, 0.05, *RD, -0.025, "body")]
turn_ = lambda cx, cy, r, a, b, n=8: [(cx + r * co(a + (b - a) * q / n), cy + r * si(a + (b - a) * q / n)) for q in range(n + 1)]
THREAD = [(HX + 0.029, 1.71), *turn_(HX + 0.07, 1.565, 0.0232, 200, 330), *spline([(HX + 0.097, 1.565), (HX + 0.118, 1.572), (HX + 0.127, 1.54), (HX + 0.1175, OY + 0.115)], 5)[1:], (HX + 0.1175, OY - 0.1), *turn_(HX + 0.13, OY - 0.135, 0.0192, 175, 200, 2), *spline([(HX + 0.12, OY - 0.156), (HX + 0.15, 1.185), (HX + 0.12, 1.155), (HX + 0.085, 1.165)], 6), *turn_(HX + 0.075, 1.19, 0.0232, 280, 160, 5), *spline([(HX + 0.045, 1.185), (HX + 0.02, 1.15), (HX + 0.021, 1.1)], 4)[1:], *turn_(HX + 0.06, 1.075, 0.0372, 165, 300, 8), (HX + 0.105, 1.049), *turn_(HX + 0.12, 1.035, 0.0172, 130, 60, 4), *turn_(HX + 0.17, 1.065, 0.0232, 250, 330, 5), *turn_(HX + 0.215, 1.03, 0.0172, 120, 20, 5)]
film = lambda first, last: [side(0.0345, ribbon([*first, *THREAD, *last], 0.0014), FZ, "film_", MID)]
reels = [arms, reel(RU, 0.215, "reel_a"), reel(RD, 0.13, "reel_b"), film([(RU[0] - 0.2145, RU[1] - 0.02), (RU[0] - 0.2, 1.88)], [(HX + 0.235, 0.9), (RD[0] - 0.115, RD[1] + 0.065)])]


def magazine(c, up):
    """A closed drum: a pressed rim, a door with a glazed window and a round plate, hinges and a catch."""
    x, y = c
    w_ = (x + 0.0, y - 0.13 if up else y + 0.13)
    return [turned_z([[0, -0.055], [RR - 0.012, -0.055], [RR, -0.045], [RR, 0.03], [RR + 0.008, 0.034], [RR + 0.008, 0.044], [RR - 0.01, 0.05], [0, 0.05]], x, y, FZ, "body", MID), turned_z([[RR - 0.03, 0.05], [RR - 0.034, 0.054], [RR - 0.045, 0.0505]], x, y, FZ, "body"), prism(0.012, curved([(w_[0] - 0.05, w_[1] - 0.045, 0.01), (w_[0] + 0.05, w_[1] - 0.045, 0.01), (w_[0] + 0.05, w_[1] + 0.045, 0.01), (w_[0] - 0.05, w_[1] + 0.045, 0.01)]), [0, 0, FZ + 0.055], "steel_brushed", NEAR, round=0.004, holes=[cw_([(w_[0] - 0.036, w_[1] - 0.031), (w_[0] + 0.036, w_[1] - 0.031), (w_[0] + 0.036, w_[1] + 0.031), (w_[0] - 0.036, w_[1] + 0.031)])]), box(0.073, 0.063, 0.004, [w_[0], w_[1] - 0.0315, FZ + 0.054], "glass_smoke", NEAR), prism(0.004, ring_(0.036, 32, x, y), [0, 0, FZ + 0.052], "brass", NEAR), prism(0.003, ring_(0.029, 32, x, y), [0, 0, FZ + 0.054], "lacquer_black", NEAR), box(0.04, 0.007, 0.002, [x, y - 0.0035, FZ + 0.056], "brass", NEAR),
            *[box(0.075, 0.02, 0.016, [x + RR - 0.02, y + s * 0.11 - 0.01, FZ + 0.054], "graphite", NEAR, round=0.004) for s in (1, -1)], box(0.016, 0.24, 0.02, [x + RR + 0.012, y - 0.12, FZ + 0.044], "graphite", NEAR, round=0.004), knob(0.013, x - RR + 0.035, y, FZ + 0.05, "chrome", 0.02), side(0.07, curved([(x - 0.045, y - RR - 0.045, 0.004), (x + 0.045, y - RR - 0.045, 0.004), (x + 0.045, y - RR + 0.03), (x - 0.045, y - RR + 0.03)]) if up else curved([(x - 0.045, y + RR - 0.03), (x + 0.045, y + RR - 0.03), (x + 0.045, y + RR + 0.06, 0.004), (x - 0.045, y + RR + 0.06, 0.004)]), FZ - 0.01, "body", NEAR)]


MU, MD = (HX + 0.13, 1.955), (HX + 0.13, 0.635)
magazines = [magazine(MU, True), magazine(MD, False), film([(HX + 0.045, 1.76)], [(HX + 0.23, 0.98), (HX + 0.15, 0.93)])]
TX, TZ_ = "(0 - w / 2 + 0.98)", "(0 - 0.12)"  # the tower of platters stands behind the machine
PLATE = 0.67


def platter(q, y, full):
    """One deck: a disc with a rim, the film wound flat on it, the rollers of its middle, the bearing under it."""
    id = f"deck{q}"
    on_ = lambda pts, m, lv=NEAR: lathe(pts, [TX, y, TZ_], m, lv, moves=id)
    return [on_([[0, -0.02], [PLATE - 0.02, -0.012], [PLATE, -0.004], [PLATE, 0.006], [PLATE - 0.006, 0.01], [PLATE - 0.012, 0.004], [0, 0.004]], "alu_natural", ALL), *([on_([[0.17, 0.004], [full, 0.004], [full, 0.039], [0.17, 0.039]][0:], "film_", MID), *[on_([[full - (full - 0.17) * f, 0.0392], [full - (full - 0.17) * f - 0.004, 0.0392]], "graphite") for f in (0.1, 0.3, 0.45, 0.8)]] if full else []), on_([[0.165, 0.004], [0.165, 0.05], [0.158, 0.055], [0.15, 0.05], [0.15, 0.01]], "steel_brushed"), on_([[0.05, 0.004], [0.05, 0.03], [0, 0.032]], "graphite"),
            *[cyl(0.012, 0.05, [f"{TX} + {R4(0.09 * co(a))}", y + 0.004, f"{TZ_} + {R4(0.09 * si(a))}"], "chrome", NEAR, moves=id) for a in range(0, 360, 60)], cyl(0.07, 0.07, [TX, y - 0.09, TZ_], "graphite", NEAR, top=0.045), side_arm(y)]


side_arm = lambda y: prism(0.05, curved([(-0.74, -0.04, 0.02), (0.04, -0.025, 0.025), (0.04, 0.025, 0.025), (-0.74, 0.04, 0.02)]), [TX, y - 0.115, TZ_], "tower", NEAR, turn=[-90, 0, 0], round=0.008)
tower = [
    box(0.11, 1.86, 0.13, [f"{TX} - 0.78", 0.03, TZ_], "tower", ALL, round=0.012), prism(0.07, curved([(-0.86, -0.07, 0.02), (-0.7, -0.07, 0.04), (0.12, -0.5, 0.05), (0.18, -0.42, 0.04), (-0.62, 0.0, 0.05), (0.18, 0.42, 0.04), (0.12, 0.5, 0.05), (-0.7, 0.07, 0.04), (-0.86, 0.07, 0.02)]), [TX, 0.04, TZ_], "tower", ALL, turn=[-90, 0, 0], round=0.012), *[cyl(0.03, 0.02, [f"{TX} + 0.14", 0, f"{TZ_} + {z}"], "rubber", NEAR) for z in (-0.45, 0.45)],
    platter(0, 0.62, 0.42), platter(1, 1.08, 0.57), platter(2, 1.54, 0), *[box(0.14, 0.1, 0.11, [f"{TX} - 0.78", y - 0.2, f"{TZ_} + 0.1"], "graphite", NEAR, round=0.008) for y in (0.62, 1.08, 1.54)],
    *[q for z in (-0.03, 0.03) for q in (cyl(0.03, 0.04, [f"{TX} - 0.7", 1.79, f"{TZ_} + {z}"], "chrome", NEAR, turn=[90, 0, 0]), cyl(0.036, 0.004, [f"{TX} - 0.7", 1.808, f"{TZ_} + {z} + 0.022"], "steel_brushed", NEAR, turn=[90, 0, 0]))], box(0.06, 0.14, 0.012, [f"{TX} - 0.715", 1.74, f"{TZ_} - 0.058"], "steel_brushed", NEAR, round=0.003)]
to_tower = [film([(HX + 0.04, 1.75), (HX + 0.035, 1.73)], [(HX + 0.235, 1.0), (HX + 0.236, 0.97)])]
led = [*[q for x, y in ((HX + 0.052, 1.765), (HX + 0.22, 0.955)) for q in (pad(x, y, 0.016), side(0.02, curved([(x - 0.02, y - 0.02, 0.01), (x + 0.02, y - 0.02, 0.01), (x + 0.02, y + 0.02, 0.01), (x - 0.02, y + 0.02, 0.01)]), -0.01, "body"))], side(0.03, curved([(HX + 0.03, 1.62), (HX + 0.09, 1.62), (HX + 0.075, 1.79, 0.02), (HX + 0.03, 1.79, 0.02)]), -0.035, "body", NEAR, round=0.005)]

# ------------------------------------------------------------------ the digital machine
CASE = curved([(-0.36, -0.25, 0.05), (0.36, -0.25, 0.05), (0.36, 0.27, 0.09), (-0.36, 0.27, 0.09)], 8)
digital = [
    box(1.05, 0.06, 0.66, [-0.05, 0.05, 0], "graphite", NEAR, round=0.01), box(0.98, 0.7, 0.62, [-0.05, 0.11, 0], "graphite", ALL, round=0.012), *[cyl(0.03, 0.05, [x, 0, z], "rubber", NEAR) for x in (-0.48, 0.38) for z in (-0.25, 0.25)], *[box(0.42, 0.6, 0.008, [x, 0.16, 0.31], "lacquer_graphite", NEAR, round=0.003) for x in (-0.28, 0.18)], *[box(0.3, 0.007, 0.006, [-0.28, 0.24 + 0.026 * q, 0.314], "lacquer_black", NEAR) for q in range(16)], box(0.012, 0.12, 0.02, [-0.04, 0.42, 0.318], "steel_brushed", NEAR, round=0.004), box(1.02, 0.03, 0.66, [-0.05, 0.81, 0], "steel_brushed", MID, round=0.006), *[cyl(0.035, 0.08, [x, 0.84, z], "steel", NEAR, top=0.022) for x in (-0.42, 0.32) for z in (-0.24, 0.24)],
    box_x(1.16, CASE, -0.06, 1.18, 0, "body", ALL, round=0.014), box_x(1.2, [[R4(a * 0.965), R4(b * 0.955)] for a, b in CASE], -0.06, 1.18, 0, "graphite", MID, round=0.012), box(1.0, 0.012, 0.01, [-0.06, 1.27, 0.359], "steel_brushed", NEAR),
    *[box(0.26, 0.008, 0.006, [-0.42, 1.0 + 0.026 * q, 0.361], "lacquer_black", NEAR) for q in range(9)], box(0.34, 0.24, 0.02, [0.12, 1.0, 0.358], "lacquer_black", NEAR, round=0.006), box(0.3, 0.2, 0.004, [0.12, 1.02, 0.369], "screen_deep", NEAR), *[box(0.08, 0.05, 0.002, [0.03 + 0.09 * (q % 3), 1.05 + 0.08 * (q // 3), 0.3715], m, NEAR) for q, m in enumerate(("screen_green", "screen_blue", "screen_blue", "screen_white", "screen_orange", "screen_blue"))], *[along_z(0.009, 0.008, 0.36 + 0.03 * q, 1.17, 0.362, m) for q, m in enumerate(("led_green", "signal_amber"))], cyl(0.02, 0.05, [-0.5, 1.45, 0.0], "steel", NEAR), cyl(0.022, 0.06, [-0.5, 1.5, 0], "led_green", NEAR),
    # the lens, long and black with gilt letters' ring, in its square mount
    box(0.05, 0.3, 0.32, [0.55, OY - 0.33, 0], "graphite", MID, round=0.03), turned_x([[0.1, 0.0], [0.115, 0.01], [0.115, 0.08], [0.105, 0.085], [0.105, 0.17], [0.112, 0.175], [0.112, 0.21], [0.1, 0.215], [0.1, 0.26], [0.088, 0.262], [0.075, 0.23]], 0.57, OY - 0.17, 0, "lacquer_black", MID), turned_x([[0.075, 0.23], [0.04, 0.243], [0, 0.248]], 0.57, OY - 0.17, 0, "glass_lens", NEAR), turned_x([[0.1055, 0.15], [0.1065, 0.155], [0.1055, 0.16]], 0.57, OY - 0.17, 0, "gold", NEAR), *[turned_x([[0.1155, 0.02 + 0.016 * q], [0.119, 0.026 + 0.016 * q], [0.1155, 0.032 + 0.016 * q]], 0.57, OY - 0.17, 0, "graphite", NEAR) for q in range(3)],
    cyl(0.14, "hc - 1.46", [-0.35, 1.46, 0], "galvanised", ALL), lathe([[0.17, 0], [0.17, 0.02], [0.145, 0.05]], [-0.35, 1.44, 0], "steel", NEAR), lathe([[0.141, 0], [0.147, 0.006], [0.147, 0.02], [0.141, 0.026]], [-0.35, "1.46 + (hc - 1.46) * (i + 1) / 4", 0], "galvanised", NEAR, count=3)]

# ------------------------------------------------------------------ the room: the wall with its ports, the sound rack, the bench where film is wound and mended
YL = "(form == 3 ? 1.19 : 1.36)"
WX = "(w / 2 - 0.07)"
port_frame = lambda half, high: dict(points=curved([(-half - 0.05, -high - 0.05, 0.012), (half + 0.05, -high - 0.05, 0.012), (half + 0.05, high + 0.05, 0.012), (-half - 0.05, high + 0.05, 0.012)]), holes=[cw_(curved([(-half, -high, 0.006), (half, -high, 0.006), (half, high, 0.006), (-half, high, 0.006)]))])
port = lambda z, half, high, y=YL: [part("prism", "graphite", MID, [f"{WX} - 0.075", y, z], size=[0.03], turn=[0, 90, 0], round=0.004, **port_frame(half, high)), box(0.012, 2 * high, 2 * half, [WX, f"{y} - {high}", z], "glass", NEAR), *[box(0.014, 0.42, 0.02, [f"{WX} - 0.098", f"{y} - {high} - 0.02", f"{z} + {s} * {half + 0.035}"], "steel_brushed", NEAR) for s in (1, -1)], box(0.006, 2 * high + 0.04, 2 * half + 0.05, [f"{WX} - 0.097", f"{y} + {high} + 0.03", z], "steel_brushed", NEAR), box(0.02, 0.012, 0.08, [f"{WX} - 0.108", f"{y} + {high} + 0.05", z], "graphite", NEAR)]
wall_ = [prism(0.14, [["0 - d / 2", 0], ["d / 2", 0], ["d / 2", "hc"], ["0 - d / 2", "hc"]], [WX, 0, 0], "wall_", ALL, turn=[0, -90, 0], holes=[[[f"pz + {a}", f"{YL} + {b}"] for a, b in ((-0.16, -0.13), (-0.16, 0.13), (0.16, 0.13), (0.16, -0.13))][::-1], [[f"pz + {a}", f"1.5 + {b}"] for a, b in ((0.5, -0.12), (0.5, 0.12), (0.8, 0.12), (0.8, -0.12))][::-1]]),
         port("pz", 0.16, 0.13), port("pz + 0.65", 0.15, 0.12, "1.5"), box(0.012, 0.1, "d", [f"{WX} - 0.076", 0, 0], "graphite", MID),
         tube(0.013, [["w / 2 - 0.16", "hc - 0.12", "0 - d / 2 + 0.1"], ["w / 2 - 0.16", "hc - 0.12", "d / 2 - 0.3"], ["w / 2 - 0.16", 1.3, "d / 2 - 0.3"]], [0, 0, 0], "galvanised", NEAR, bend=0.08), box(0.05, 0.16, 0.1, ["w / 2 - 0.165", 1.15, "d / 2 - 0.3"], "lacquer_white", NEAR, round=0.005), box(0.012, 0.05, 0.02, ["w / 2 - 0.194", 1.2, "d / 2 - 0.3"], "sign_red", NEAR, round=0.003)]
RK = ("(w / 2 - 0.5)", "(0 - d / 2 + 0.34)")
UNITS_ = [(0.14, 0.17, "graphite"), (0.33, 0.17, "graphite"), (0.52, 0.17, "steel_brushed"), (0.71, 0.085, "lacquer_black"), (0.81, 0.13, "steel_brushed"), (0.96, 0.13, "lacquer_black"), (1.11, 0.085, "graphite"), (1.21, 0.22, "steel_brushed"), (1.45, 0.085, "lacquer_black"), (1.55, 0.13, "graphite")]
rack = shifted_(RK[0], 0, RK[1], [box(0.6, 1.78, 0.6, [0, 0.06, 0], "graphite", ALL, round=0.008), box(0.62, 0.06, 0.6, [0, 0, 0], "lacquer_black", NEAR, round=0.005), box(0.5, 1.64, 0.01, [0, 0.12, 0.3], "lacquer_black", NEAR), *[box(0.482, h, 0.022, [0, y, 0.311], m, NEAR, round=0.003) for y, h, m in UNITS_], *[box(0.012, h * 0.7, 0.02, [s * 0.215, R4(y + h * 0.15), 0.335], "steel", NEAR, round=0.003) for y, h, _ in UNITS_[:3] for s in (1, -1)],
    *[q for k_, y in enumerate((0.225, 0.415, 0.605)) for q in (box(0.24, 0.006, 0.004, [0, y + 0.02 * a, 0.3225], "lacquer_black", NEAR) for a in range(4))], *[turned_z([[0.016, 0], [0.016, 0.014], [0.012, 0.018], [0, 0.018]], -0.18 + 0.06 * q, 0.875, 0.322, "lacquer_black") for q in range(7)], *[box(0.004, 0.09, 0.003, [-0.2 + 0.04 * q, 1.0, 0.3225], "steel", NEAR) for q in range(10)], *[box(0.02, 0.012, 0.01, [-0.2 + 0.04 * q, R4(1.02 + 0.05 * abs(si(q * 50))), 0.327], "lacquer_white", NEAR) for q in range(10)],
    *[q for x in (-0.11, 0.11) for q in (box(0.17, 0.12, 0.006, [x, 1.26, 0.323], "paper_white", NEAR, round=0.002), box(0.003, 0.08, 0.002, [x + 0.012, 1.275, 0.3275], "sign_red", NEAR, turn=[0, 0, -20]), box(0.1, 0.003, 0.002, [x, 1.345, 0.3275], "lacquer_black", NEAR))], *[along_z(0.005, 0.006, -0.19 + 0.028 * q, 1.49, 0.323, ("led_green", "led_green", "signal_amber")[q % 3]) for q in range(9)], *[along_z(0.005, 0.006, -0.19 + 0.05 * q, 1.61, 0.323, "led_red" if q == 5 else "led_green") for q in range(6)]])
BX, BZ_ = "(0 - w / 2 + 0.78)", "(0 - d / 2 + 0.36)"


def wound(x, full, id):
    return [box(0.07, 0.05, 0.12, [x, 0.9, -0.03], "graphite", NEAR, round=0.008), side_post(x), moves_(id, [*[prism(0.0025, ring_(0.19, 40), [x, 1.17, R4(0.03 + s * 0.02)], "alu_natural", MID if s > 0 else NEAR, holes=[[[R4(a * 0.69), R4(b * 0.69)] for a, b in sl] for sl in SLOTS]) for s in (1, -1)], along_z(full, 0.034, x, 1.17, 0.03, "film_", MID), along_z(0.035, 0.05, x, 1.17, 0.03, "steel_brushed")])]


side_post = lambda x: prism(0.03, curved([(x - 0.03, 0.94), (x + 0.03, 0.94), (x + 0.02, 1.2, 0.02), (x - 0.02, 1.2, 0.02)]), [0, 0, -0.03], "graphite", NEAR, round=0.004)
bench_ = shifted_(BX, 0, BZ_, [box(1.4, 0.04, 0.62, [0, 0.86, 0], "oak_pale", ALL, round=0.008), *[box(0.045, 0.86, 0.045, [x, 0, z], "graphite", ALL, round=0.004) for x in (-0.65, 0.65) for z in (-0.26, 0.26)], box(1.3, 0.025, 0.55, [0, 0.2, 0], "oak_pale", MID, round=0.004), box(1.28, 0.05, 0.02, [0, 0.8, 0.26], "graphite", NEAR), wound(-0.42, 0.075, "wind_a"), wound(0.42, 0.15, "wind_b"),
    # the crank, the light table with its splicer between them, the film that crosses
    rod(0.007, [[0.42, 1.17, 0.055], [0.42, 1.17, 0.09], [0.47, 1.11, 0.09], [0.47, 1.11, 0.14]], "chrome", lv=NEAR, sides=6), along_z(0.014, 0.06, 0.47, 1.11, 0.15, "plastic_black"), box(0.34, 0.03, 0.2, [0, 0.9, 0.04], "graphite", NEAR, round=0.006), box(0.2, 0.004, 0.12, [-0.04, 0.93, 0.04], "opal_lit", NEAR), box(0.09, 0.035, 0.09, [0.1, 0.93, 0.04], "steel_brushed", NEAR, round=0.005), box(0.09, 0.012, 0.03, [0.1, 0.965, 0.05], "enamel_red", NEAR, round=0.004), side(0.0345, ribbon([(-0.36, 1.13), (-0.15, 0.945), (0.14, 0.968), (0.3, 1.08)], 0.0014), 0.03, "film_", NEAR),
    # cans under it
    *[q for x, n_ in ((-0.42, 5), (0.02, 3), (0.44, 4)) for k_ in range(n_) for q in (cyl(0.195, 0.036, [x, R4(0.225 + 0.04 * k_), 0.0], "steel_brushed" if (k_ + n_) % 3 else "alu_natural", NEAR, round=0.004), cyl(0.199, 0.014, [x, R4(0.2475 + 0.04 * k_), 0.0], "steel", NEAR))], *[box(1.2, 0.17, 0.4, [0, 0.225, 0], "steel_brushed", [1, 1])]])

machine = P([stand, lamp_house, head])
dark = lambda parts: [q for p in flat_list(parts) for q in (([{**p, "material": "body", "when": both_(p, "form != 1")}, {**p, "material": "lacquer_black", "when": both_(p, "form == 1")}]) if p["material"] == "body" else [p])]
both_ = lambda p, c: f"({p['when']}) && ({c})" if "when" in p else c
SPIN = lambda id, c, seconds, lead=None, when="form == 0", way=-1: dict(id=id, **({"with": lead} if lead else {}), name=two("Rodar o filme", "Run the film") if not lead else two("Bobina", "Reel"), kind="hinge", axis=[0, 0, 1], at=[f"px + {R4(c[0])}", R4(c[1]), 0], open=way * 360, seconds=seconds, loop=True, when=when)
booth = recipe("cinema_projector", "Projection booth", M + "film projector on its pedestal 1.70 to 2.30 m high with the reels, light 1.25 to 1.40 m from the floor, reels of 38 to 60 cm, platters of 1.20 to 1.40 m on three decks; digital projector of 70 x 115 x 50 cm on a pedestal of 85 cm; ports of 30 x 25 cm; booth 2.60 m high or more", ["w", "hc + 0.01", "d"],
    [W(3.4, 2.9, 8), D(2.4, 2.1, 6), length("hc", "Altura da cabine", "Height of the booth", 2.7, 2.45, 3.6, "y"), choice("form", "Projetor", "Projector", "reels", ("reels", "Bobinas abertas e torre de lentes", "Open reels, lens turret"), ("closed", "Antigo, bobinas fechadas", "Vintage, closed magazines"), ("platter", "Com pratos", "With platters"), ("digital", "Digital", "Digital")), switch("wall", "Parede com as janelas de projeção", "Wall with the ports", True), switch("rack", "Estante de som", "Sound rack", True), switch("bench", "Bancada de enrolar e emendar", "Rewind bench", True, when="form != 2"),
     stuff("body", "Projetor", "Projector", "hammertone", "paint metal", "form != 1"), stuff("wall_", "Parede", "Wall", "wall_grey", "wall paint panel", "wall")],
    [on("wall", wall_), on("form < 3", dark(machine)), on("form == 0", P(reels)), on("form == 1", dark(P(magazines))), on("form == 2", [P([to_tower, led]), tower]), on("form == 3", P(digital)), on("rack", rack), on("bench && form != 2", bench_)],
    dict(px="w / 2 - 1.42", pz="0.42"),
    over=0.12, loose=True, clear=dict(front=0.8),
    moving=[SPIN("reel_a", RU, 4.2), SPIN("reel_b", RD, 3, "reel_a"), dict(id="turret", name=two("Trocar a lente", "Change the lens"), kind="hinge", axis=[1, 0, 0], at=[0, OY, f"pz + {TZ}"], open=180, seconds=1.6, when="form < 3"),
            *[dict(id=f"deck{q}", **({"with": "deck0"} if q else {}), name=two("Pratos", "Platters"), kind="hinge", axis=[0, 1, 0], at=[TX, 0, TZ_], open=360, seconds=s, loop=True, when="form == 2") for q, s in enumerate((9, 14, 9))],
            dict(id="wind_a", name=two("Enroladeira", "Rewinder"), kind="hinge", axis=[0, 0, 1], at=[f"{BX} - 0.42", 1.17, 0], open=-360, seconds=1.3, loop=True, when="bench && form != 2"), dict(id="wind_b", **{"with": "wind_a"}, name=two("Enroladeira", "Rewinder"), kind="hinge", axis=[0, 0, 1], at=[f"{BX} + 0.42", 1.17, 0], open=-360, seconds=2.1, loop=True, when="bench && form != 2")],
    lights=[dict(at=[f"px + {HX + 0.42}", YL, "pz"], lumens=500, kelvin=5600), dict(at=["0 - w * 0.2", "hc - 0.3", "d * 0.3"], lumens=500, kelvin=3200)],
    anchors=[anchor("operator", "stand", ["px + 0.35", 0, "pz + 0.75"], 180), anchor("thread", "hand", ["px + 0.45", 1.4, "pz + 0.2"], 180)])

if __name__ == "__main__":
    save(booth)
