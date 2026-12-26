"""interior.culture, the planetarium: a star projector among its seats, and the dome it throws the sky on. Drawn from the photographs of sheets/work/refs/planetarium: 1, 2 the
machine with two star balls; 3, 4 the modern one with a single ball. A machine is told upright round its own long axis (y), its trunnions along x, in plain metres, and then turned as a whole.
The hall is round about the origin; its door is in front (+z). Usage: python3 tools/make.py public_stars.py"""
from public_kit import *

MIDONLY = [1, 1]
PY = "py_"  # the machine turns about a point a little over the horizon
BIG = 1.25  # the machine with two balls is told 3.5 m long and drawn 4.4
# ------------------------------------------------------------------ what both machines are made of
wheel_ = lambda line, m="body", lv=NEAR, n=16, x=0.0, z=0.0, **k: skin([[x, R4(y), z] for _, y in line], [[R4(r), R4(r)] for r, _ in line], [0, 0, 0], m, lv, around=n, steps=1, **k)  # turned round an upright line: (radius, height) from below upwards
on_ball = lambda th, ph: (si(th) * si(ph), co(th), si(th) * co(ph))  # a direction, th degrees from the top


def on_dir(d, r, parts, spin=0.0):
    """Parts told upright, their foot at the origin, set at `r` from the middle and looking along `d`."""
    m = towards(d, spin)
    l = math.sqrt(sum(q * q for q in d))
    return posed(parts, m, [R4(q / l * r) for q in d])


plate_ = lambda r, y0, y1, m="body", n=12: skin([[0, R4(y0), 0], [0, R4(y1), 0]], [[R4(r), R4(r)], [R4(r), R4(r)]], [0, 0, 0], m, NEAR, around=n, steps=1, hide=["bottom"])  # one step of something turned: its edge stays sharp


def lens(r, high=0.044, m="body", ring_m="star_dark"):
    """The mount of a lens: a flat flange, a collar on it, the glass in the collar."""
    n = 20 if r > 0.06 else 12
    return [plate_(r, -0.025, high * 0.36, m, n), plate_(r * 0.66, high * 0.3, high, ring_m, n), plate_(r * 0.5, high * 0.9, high + 0.003, "lens_dark", n)]


small_lens = lambda r, high=0.03, glass="lens_dark": [plate_(r, -0.012, high, "star_dark", 8), plate_(r * 0.66, high - 0.002, high + 0.004, glass, 8)]
lid = lambda r, high=0.022, m="body": [plate_(r, -0.025, high * 0.7, m, 20), plate_(r * 0.16, high * 0.6, high + 0.012, "steel_brushed", 8)]
tube_up = lambda r, high, m="star_dark", n=10: [wheel_([(r * 0.8, 0), (r, 0.01), (r, high - 0.03), (r * 1.08, high - 0.028), (r * 1.08, high)], m, n=n), wheel_([(r * 0.8, high), (r * 0.5, high + 0.006)], "lens_dark", n=n, hide=["bottom"])]
globe = lambda r, y, m="body", n=12, x=0.0, z=0.0: wheel_([(r * si(a), y - r * co(a)) for a in (12, 40, 65, 90, 115, 140, 168)], m, n=n, x=x, z=z)

# ------------------------------------------------------------------ the machine with two star balls
BALL, BR = 1.24, 0.36  # how far the middle of a star ball is from the pivot; its radius


def star_ball(first):
    out = [wheel_([(BR * si(a), BALL - BR * co(a)) for a in range(4, 180, 21)] + [(BR * si(178), BALL + BR * co(2))], "body", n=24)]
    at_ = lambda th, ph, parts, spin=0: posed(on_dir(on_ball(th, ph), BR, parts, spin), about(1, 0), [0, BALL, 0])
    for q in range(5):
        out.append(at_(40, 72 * q + first, lens(0.088)))
    for q in range(7):
        a = 360 / 7 * q + first + 20
        out.append(at_(80, a, lid(0.105) if q == 2 else lens(0.082)))
        if q % 2 == 0:
            out.append(at_(61, a + 26, small_lens(0.026)))
    for q in range(3):
        out.append(at_(112, 120 * q + first + 40, [box(0.13, 0.016, 0.13, [0, -0.004, 0], "body", NEAR), wheel_([(0.034, 0.01), (0.03, 0.018)], "lens_dark", n=8)], 45))
    return out


def collar(first):
    """The round plate behind a star ball, crowded with small projectors and their boxes."""
    out = [wheel_([(0.455, 0.835), (0.46, 0.84), (0.46, 0.86), (0.455, 0.865)], "star_dark", MID, n=28)]
    for q, (a, kind) in enumerate(((0, "tube"), (32, "box"), (62, "tube"), (95, "long"), (134, "box"), (170, "tube"), (205, "box"), (238, "long"), (275, "tube"), (312, "box"))):
        a += first
        x, z = R4(0.385 * si(a)), R4(0.385 * co(a))
        if kind == "tube":
            out.append(posed(tube_up(0.036, 0.13, "steel_brushed" if q % 2 else "star_dark"), towards((si(a) * 0.5, 0.86, co(a) * 0.5)), [x, 0.86, z]))
        else:
            wide = 0.2 if kind == "long" else 0.12
            out.append(posed([box(wide, 0.1, 0.1, [0, 0, 0], "star_grey" if q % 3 else "star_dark", NEAR, round=0.0), box(wide * 0.5, 0.05, 0.03, [0, 0.03, 0.055], "star_dark", NEAR, hide="back")], about(1, a), [x, 0.86, z]))
    return out


LR = 0.265  # the trellis between a plate and the middle
hoop = lambda y, r, m="star_grey": part("tube", m, NEAR, [0, 0, 0], points=[[0.012, -0.012], [0.012, 0.012], [-0.012, 0.012], [-0.012, -0.012]], path=[[R4(r * si(q * 18)), y, R4(r * co(q * 18))] for q in range(21)])
zigzag = lambda shift: [[R4(LR * si(a)), y, R4(LR * co(a))] for q in range(17) for a, y in ((22.5 * q + shift, (0.385, 0.815)[q % 2]),)]
trellis = [hoop(0.375, LR), hoop(0.53, LR), hoop(0.685, LR), hoop(0.83, LR), rod(0.0095, zigzag(0), "star_grey", lv=NEAR), rod(0.0095, zigzag(22.5), "star_grey", lv=NEAR),
           wheel_([(0.15, 0.3), (0.15, 0.5), (0.2, 0.505), (0.2, 0.56), (0.13, 0.565), (0.13, 0.86)], "star_dark", n=12, hide=["bottom", "top"]), *[posed(small_lens(0.045, 0.05, "lens_glint" if q % 2 else "lens_dark"), towards((si(a), 0, co(a))), [R4(0.18 * si(a)), y, R4(0.18 * co(a))]) for q, (a, y) in enumerate(((20, 0.62), (75, 0.7), (130, 0.6), (190, 0.72), (245, 0.62), (310, 0.7)))],
           *[posed([box(0.1, h, 0.07, [0, y, 0.15], m, NEAR)], about(1, a)) for a, y, h, m in ((48, 0.42, 0.13, "star_grey"), (105, 0.4, 0.1, "steel_brushed"), (165, 0.44, 0.12, "star_grey"), (225, 0.41, 0.09, "star_dark"), (285, 0.42, 0.13, "steel_brushed"), (345, 0.62, 0.1, "star_grey"))],
           wheel_([(0.27, 0.36), (0.27, 0.85)], "star_dark", MIDONLY, n=8)]
flare = wheel_([(0.47, 0.14), (0.485, 0.165), (0.47, 0.19), (0.4, 0.235), (0.335, 0.3), (0.315, 0.36), (0.29, 0.375)], "star_grey", MID, n=28)
drum = [wheel_([(0.53, -0.16), (0.56, -0.145), (0.56, -0.1), (0.545, -0.095), (0.545, 0.095), (0.56, 0.1), (0.56, 0.145), (0.53, 0.16)], "body", MID, n=32),
        *[posed([box(0.006, 0.19, 0.012, [0, -0.095, 0.541], "star_dark", NEAR, hide="back top bottom")], about(1, 45 * q + 10)) for q in range(8)]]


def planets(y, a, flip):
    """Two small balls full of lenses, one on the other, at the edge of the drum: they throw the planets."""
    s = -1 if flip else 1
    out = [wheel_([(0.05, 0), (0.05, 0.08)], "star_dark", n=8)]
    for q, h in enumerate((0.15, 0.31)):
        out += [globe(0.092, h), wheel_([(0.098, h - 0.012), (0.098, h + 0.012)], "star_dark", n=14)]
        for w in range(6):
            out.append(posed(on_dir(on_ball(52 if w % 2 else 112, 60 * w + 30 * q), 0.09, small_lens(0.026, 0.018)), about(1, 0), [0, h, 0]))
    out.append(wheel_([(0.03, 0.395), (0.034, 0.43), (0.02, 0.44)], "star_dark", n=8))
    return posed(out, about(0, 180) if flip else about(0, 0), [R4(0.47 * si(a)), s * y, R4(0.47 * co(a))])


kit_box = lambda a, y, w, h, d, r=0.42, m="star_grey", tip=0: posed([box(w, h, d, [0, R4(y - h / 2), r], m, NEAR), box(R4(w * 0.7), R4(h * 0.5), 0.012, [0, R4(y - h * 0.25), R4(r + d / 2 + 0.006)], "star_dark", NEAR, hide="back")], about(1, a + tip))
upper = [star_ball(0), collar(0), trellis, flare]
pin_ball = posed([wheel_([(0.03, 0), (0.022, 0.08)], "star_dark", n=8), globe(0.088, 0.15), *[posed(on_dir(on_ball(th, ph), 0.084, tube_up(0.017, 0.05, "steel_brushed", 8)[:1] if q % 3 else small_lens(0.028, 0.02)), about(1, 0), [0, 0.15, 0]) for q, (th, ph) in enumerate([(0, 0)] + [(48, 72 * w) for w in range(5)] + [(92, 60 * w + 20) for w in range(6)])]], about(0, 0), [0, BALL + BR - 0.005, 0])
twin = [upper, pin_ball, posed([star_ball(36), collar(18), trellis, flare, posed(lens(0.09), about(0, 0), [0, BALL + BR, 0])], about(0, 180)), drum, planets(0.15, 58, False), planets(0.15, 215, True), planets(0.15, 300, True),
        kit_box(-20, 0.23, 0.2, 0.14, 0.16), kit_box(130, 0.23, 0.26, 0.13, 0.15), kit_box(200, 0.24, 0.15, 0.16, 0.18, m="star_dark"), kit_box(20, -0.24, 0.3, 0.16, 0.16, tip=6), kit_box(110, -0.24, 0.18, 0.2, 0.14, m="star_dark"), kit_box(260, -0.23, 0.22, 0.14, 0.18),
        *[ball(BR, [0, s * BALL, 0], "body", [1, 2]) for s in (1, -1)], wheel_([(0.3, -0.9), (0.3, 0.9)], "star_dark", FAR, n=4), wheel_([(0.55, -0.15), (0.55, 0.15)], "body", FAR, n=8)]
# what does not turn with it: the trunnions, their heads, the legs
trunnion = lambda s: [posed([wheel_([(0.19, 0.5), (0.19, 0.6), (0.15, 0.62), (0.15, 0.92), (0.185, 0.93), (0.185, 1.12), (0.16, 1.135)], "star_grey", MID, n=16), wheel_([(0.08, 1.13), (0.07, 1.17)], "star_dark", n=10)], about(2, -90 * s)),
                      box(0.22, 0.17, 0.26, [s * 1.02, 0.16, -0.05], "star_dark", NEAR), box(0.02, 0.05, 0.08, [s * 1.135, 0.22, -0.05], "steel_brushed", NEAR), posed(tube_up(0.062, 0.24), about(2, -8 * s), [s * 1.1, 0.17, 0.16]), box(0.34, 0.016, 0.3, [s * 1.12, 0.155, 0.05], "steel_brushed", NEAR),
                      posed([wheel_([(0.15, 0), (0.16, 0.012), (0.15, 0.024)], "steel_brushed", n=16)], about(0, 0), [s * 1.16, -0.29, 0.0]), box(0.13, 0.09, 0.12, [s * 1.16, -0.265, 0.0], "star_dark", NEAR)]
FOOT = 0.66  # how far the feet of a trestle stand apart, half
leg_at = lambda s, f, u: [R4(BIG * s * (1.02 + 0.18 * u)), f"({PY} - 0.15) * {R4(1 - u)} + 0.02" if u < 1 else 0.02, R4(BIG * f * (0.07 + (FOOT - 0.07) * u))]  # a point of a leg, u from its head to its foot
trestle = lambda s: [*[rod(0.042, [leg_at(s, f, 0), leg_at(s, f, 1)], "star_grey", lv=MID, sides=8) for f in (1, -1)], *[rod(0.014, [leg_at(s, -1, u), leg_at(s, 1, u)], "star_grey", lv=NEAR) for u in (0.3, 0.62)], *[rod(0.005, [leg_at(s, f, 0.62), leg_at(s, -f, 0.98)], "steel_brushed", lv=NEAR) for f in (1, -1)],
                     *[box(0.24, 0.02, 0.24, [R4(BIG * s * 1.2), 0, R4(BIG * f * FOOT)], "star_dark", NEAR) for f in (1, -1)]]

# ------------------------------------------------------------------ the modern one: a single ball full of unequal lenses, a slit round its waist, and the planets in a row of cases beside it
MR = 0.52
KINDS = (("lens", 0.088), ("small", 0.026), ("blank", 0.062), ("lens", 0.05), ("small", 0.032), ("lens", 0.07), ("blank", 0.04), ("small", 0.024))


def many_lenses(n=96):
    out = []
    for q in range(n):
        y = 1 - 2 * (q + 0.5) / n
        if abs(y) < 0.16:
            continue
        th, ph, (kind, r) = math.degrees(math.acos(y)), (q * 137.508) % 360, KINDS[(q * 3) % 8]
        out.append(on_dir(on_ball(th, ph), MR, lens(r, 0.04, "star_grey") if kind == "lens" else small_lens(r, 0.02) if kind == "small" else [plate_(r, -0.02, 0.01, "star_grey", 20 if r > 0.05 else 14), plate_(r * 0.2, 0.005, 0.018, "star_dark", 6)]))
    return out


single = [ball(MR, [0, 0, 0], "body", [1, 2]), wheel_([(MR * si(a), -MR * co(a)) for a in range(3, 180, 14)] + [(MR * si(178), MR * co(2))], "body", n=30), many_lenses(), wheel_([(MR - 0.01, -0.075), (MR + 0.014, -0.07), (MR + 0.014, -0.016), (MR - 0.02, -0.012)], "star_grey", NEAR, n=32, hide=["bottom", "top"]), wheel_([(MR - 0.02, 0.012), (MR + 0.014, 0.016), (MR + 0.014, 0.07), (MR - 0.01, 0.075)], "star_grey", NEAR, n=32, hide=["bottom", "top"]), wheel_([(MR + 0.002, -0.014), (MR + 0.002, 0.014)], "lens_dark", NEAR, n=32, hide=["bottom", "top"])]
yoke = [*[q for s in (1, -1) for q in (posed([wheel_([(0.12, MR - 0.03), (0.12, MR + 0.07), (0.07, MR + 0.08), (0.07, MR + 0.12)], "star_dark", n=12)], about(2, -90 * s)), box(0.12, 0.3, 0.2, [s * (MR + 0.13), -0.14, 0], "star_grey", MID), box(0.05, 0.05, 0.16, [s * (MR + 0.2), -0.02, 0.05], "steel_brushed", NEAR))]]
struts = [rod(0.021, [[R4(s * (MR + 0.13)), PY + " - 0.12", 0], [R4(s * (MR + 0.02) + x), 1.0, z]], "star_grey", lv=MID, sides=8) for s in (1, -1) for x, z in ((0.1, 0.42), (0.1, -0.42), (-0.16 * s, 0.5), (-0.16 * s, -0.5))]
plinth = [lathe(closed([0, 0], [0.86, 0], [0.86, 0.08], [0.82, 0.09], [0.82, 0.9], [0.87, 0.92], [0.87, 0.99], [0, 1.0])[:-1], [0, 0, 0], "star_dark", MID), *[posed([box(0.4, 0.62, 0.012, [0, 0.18, 0.818], "star_grey", NEAR, hide="back"), box(0.26, 0.03, 0.02, [0, 0.66, 0.828], "steel_brushed", NEAR, hide="back")], about(1, 45 * q)) for q in range(8)]]
case_ = curved([(-0.26, 0), (0.26, 0), (0.26, 0.6, 0.12), (-0.26, 0.6, 0.12)], 4)
CX = lambda w: R4(0.965 + 0.226 * w)
case_side = curved([(-0.24, 0), (0.24, 0), (0.24, 0.66, 0.1), (-0.24, 0.66, 0.1)], 4)


def planet_case(w):
    """One of the cases of photograph 4: tall, thin, round-shouldered, on two feet; a lens looks out of a slot at its top, a small head with a mirror rides on it."""
    x = CX(w)
    return [prism(0.212, case_side, [x, 1.1, 0], "body", MID, turn=[0, 90, 0], round=0.012), *[box(0.07, 0.08, 0.1, [x, 1.02, z], "star_dark", NEAR, hide="top bottom") for z in (0.14, -0.14)], box(0.11, 0.38, 0.016, [x, 1.16, 0.243], "body", NEAR, hide="back"), box(0.1, 0.09, 0.02, [x, 1.575, 0.236], "lens_dark", NEAR, hide="back"),
            box(0.13, 0.02, 0.03, [x, 1.555, 0.246], "star_dark", NEAR, hide="back"), *posed([box(0.08, 0.075, 0.13, [0, 0, 0], "star_dark", NEAR), box(0.064, 0.058, 0.01, [0, 0.008, 0.067], "lens_dark", NEAR, hide="back")], after_(about(1, 18 - 12 * w), about(0, -24)), [x, 1.76, 0.03])]


cases = [box(1.04, 0.99, 0.62, [1.31, 0, 0], "star_dark", MID), box(1.08, 0.04, 0.66, [1.31, 0.985, 0], "star_grey", NEAR), *[planet_case(w) for w in range(4)]]

def cable(path, r=0.013, times_=3, **k):
    """A black cable that hangs softly along its points."""
    return skin([[q if isinstance(q, str) else R4(q) for q in w] for w in path], [[r, r]] * len(path), [0, 0, 0], "cable_black", NEAR, around=8, steps=times_, hide=["bottom", "top"], **k)


# from the trunnions down the legs, thick and tied to them; loops at the drum, that let the machine turn
down_leg = lambda s, f, off: cable([[R4(BIG * s * (0.8 + 0.06 * off)), f"{PY} - {R4(0.16 + 0.05 * off)}", R4(BIG * f * 0.05)], [R4(BIG * s * (0.94 + 0.04 * off)), f"{PY} - {R4(0.42 + 0.12 * off)}", R4(BIG * f * (0.03 + 0.04 * off))], *[[R4(leg_at(s, f, u)[0] - s * 0.05), leg_at(s, f, u)[1], R4(leg_at(s, f, u)[2] - f * 0.03 * (1 + off))] for u in (0.4, 0.7, 0.93)], [R4(BIG * s * 1.3), 0.018, R4(BIG * f * 0.86)], [R4(BIG * s * (1.38 - 0.1 * off)), 0.018, R4(BIG * f * 1.0)]], 0.02 - 0.006 * off, 1)
ties = lambda s, f: [rod(0.05, [[R4(leg_at(s, f, u)[0] - s * 0.025), leg_at(s, f, u)[1], leg_at(s, f, u)[2]], [R4(leg_at(s, f, u + 0.015)[0] - s * 0.025), leg_at(s, f, u + 0.015)[1], leg_at(s, f, u + 0.015)[2]]], "cable_black", lv=NEAR, sides=6) for u in (0.42, 0.7)]
loops = [cable([[R4(r0_ * si(a)), y0, R4(r0_ * co(a))], [R4(0.62 * si(a + 12)), R4(y0 * 0.75), R4(0.62 * co(a + 12))], [R4(0.63 * si(a + 28)), R4(y0 * 0.2), R4(0.63 * co(a + 28))], [R4(0.6 * si(a + 42)), R4(-y0 * 0.4), R4(0.6 * co(a + 42))], [R4(0.5 * si(a + 50)), R4(-y0 * 0.95), R4(0.5 * co(a + 50))]], 0.011, 2) for a, y0, r0_ in ((-52, 0.22, 0.46), (-47, 0.24, 0.42), (150, 0.23, 0.45), (232, -0.23, 0.45))]
YAW, TILT = -50, 36
STAND, LEAN = about(1, YAW), after_(about(1, YAW), about(0, TILT))
SPIN = dict(moves="spin")
machine = [on("form == 0", [posed(scaled([twin, loops], BIG), LEAN, (0, PY, 0), **SPIN), posed(scaled([trunnion(1), trunnion(-1)], BIG), STAND, (0, PY, 0)), [{**p, "turn": [0, YAW, 0]} if p["shape"] != "box" else posed([p], STAND)[0] for p in flat_list([trestle(1), trestle(-1), *[[down_leg(s, 1, 0), down_leg(s, 1, 1), ties(s, 1)] for s in (1, -1)]])]]),
           on("form == 1", [posed(single, after_(about(1, -38), about(0, 40)), (0, PY, 0), **SPIN), posed(yoke, about(1, -38), (0, PY, 0)), [{**p, "turn": [0, -38, 0]} for p in struts], plinth, posed(cases, about(1, -24))])]

# ------------------------------------------------------------------ the desk round the machine, the seats
DESK, ROW1 = 2.02, 2.98
desk = [lathe(closed([DESK - 0.12, 0], [DESK, 0], [DESK, 0.5], [DESK - 0.12, 0.5]), [0, 0, 0], "star_dark", MID), lathe(closed([DESK - 0.16, 0.5], [DESK + 0.03, 0.5], [DESK + 0.04, 0.52], [DESK + 0.03, 0.54], [DESK - 0.16, 0.54]), [0, 0, 0], "walnut_warm", MID), lathe([[DESK + 0.002, 0.04], [DESK + 0.012, 0.05], [DESK + 0.012, 0.075], [DESK + 0.002, 0.085]], [0, 0, 0], "glow_blue", NEAR)]
lean_ = lambda t: (R4(0.44 + 0.62 * t), R4(-0.19 - 0.5 * t))  # up the back of a reclined seat
seat = [skin([[0, 0.43, 0.31], [0, 0.455, 0.25], [0, 0.45, 0.08], [0, 0.43, -0.12], *[[0, *lean_(q)] for q in (0.16, 0.44, 0.74, 0.83, 1.02)]], [[0.22, 0.02, 0.02], [0.245, 0.055, 0.055], [0.25, 0.065, 0.06], [0.245, 0.055, 0.06], [0.24, 0.055, 0.055], [0.245, 0.06, 0.05], [0.225, 0.042, 0.045], [0.195, 0.065, 0.045], [0.16, 0.03, 0.03]], [0, 0, 0], "seat_", NEAR, square=0.55, around=8, steps=1),
        {**box(0.3, 0.36, 0.2, [0, 0, -0.06], "star_dark", NEAR, hide="top bottom"), "when": "nr_ < 4"}, prism(0.48, [[-0.26, 0.34], [0.3, 0.38], [0.3, 0.5], [-0.12, 0.47], [-0.62, 1.12], [-0.74, 1.05]], [0, 0, 0], "seat_", MIDONLY, turn=[0, -90, 0], when="nr_ < 4")]
arm = [prism(0.055, curved([(-0.2, 0.0), (0.08, 0.0), (0.06, 0.42), (0.24, 0.58, 0.05), (0.22, 0.65, 0.03), (-0.34, 0.66), (-0.34, 0.6), (-0.14, 0.56)], 2), [0, 0, 0], "star_grey", NEAR, turn=[0, -90, 0])]
rows_ = [on(f"nr_ > {q}", [
    fan(f"ns{q}", R4(ROW1 + 1.08 * q), f"gap_ / 2 + 180 + (k + 0.5) * (360 - gap_) / ns{q}", seat, zc="0", y=f"{R4(0.12 * q)}"), fan(f"ns{q} + 1", R4(ROW1 + 1.08 * q), f"gap_ / 2 + 180 + k * (360 - gap_) / ns{q}", arm, zc="0", y=f"{R4(0.12 * q)}"),
    *[lathe(closed([R4(ROW1 + 1.08 * q - 0.26), 0.4], [R4(ROW1 + 1.08 * q + 0.7), 1.1], [R4(ROW1 + 1.08 * q + 0.76), 1.02], [R4(ROW1 + 1.08 * q + 0.1), 0.3]), [0, R4(0.12 * q), 0], "seat_", l_, sweep="360 - gap_", turn=[0, "gap_ / 2 - 90", 0], **w_) for l_, w_ in ((FAR, {}), (MIDONLY, dict(when="nr_ >= 4")))]]) for q in range(5)]
steps_ = [on(f"nr_ > {q}", [lathe(closed([R4(ROW1 + 1.08 * q - 0.42), 0], ["dome < 2 ? w / 2 - 0.02 : flr_ - 0.02", 0], ["dome < 2 ? w / 2 - 0.02 : flr_ - 0.02", R4(0.12 * q)], [R4(ROW1 + 1.08 * q - 0.42), R4(0.12 * q)]), [0, 0.001, 0], "carpet_", MID), lathe([[R4(ROW1 + 1.08 * q - 0.424), R4(0.12 * q - 0.03)], [R4(ROW1 + 1.08 * q - 0.432), R4(0.12 * q - 0.02)], [R4(ROW1 + 1.08 * q - 0.424), R4(0.12 * q - 0.01)]][::-1], [0, 0, 0], "glow_blue", NEAR)]) for q in range(1, 5)]

# ------------------------------------------------------------------ the dome
CUT = 16  # the plane that cuts the dome open stands this many degrees past its middle
THICK = 0.14
arc_at = lambda r, a: [f"({r}) * {co(a)}", f"({r}) * {si(a)}"]
def face_(rad, m, lv, up, round_, inside=False):
    """One face of the open dome, a net from its rim to its back: `up` rows, `round_` pieces from one side over the top to the other."""
    way = range(round_ + 1) if not inside else range(round_, -1, -1)  # a surface shows the side from which its rows run from left to right
    return shell(round_ + 1, [[f"({rad}) * {R4(-co(180 * c / round_) * co(CUT - (90 + CUT) * q / up))}", f"hs + ({rad}) * {R4(si(180 * c / round_) * co(CUT - (90 + CUT) * q / up))}", f"({rad}) * {si(CUT - (90 + CUT) * q / up)}"] for q in range(up + 1) for c in way], 0.004, [0, 0, 0], m, lv, steps=1, hide=["back", "left", "right", "top", "bottom"])
whole_ = lambda r0, r1, m, lv, n: lathe(closed(*[arc_at(r1, 90 * q / n) for q in range(n + 1)], *[arc_at(r0, 90 * q / n) for q in range(n, -1, -1)]), [0, "hs", 0], m, lv)
R_ = "w / 2"
EDGE = [[f"({R_} * {co(CUT)} + 0.06) * {co(a)}", f"({R_} * {co(CUT)} + 0.06) * {si(a)}", 0] for a in range(0, 181, 6)]
WALL_SWEEP = 180 + 2 * CUT
ring_wall = lambda pts, m, lv, y="0": [on("dome == 0", [lathe(pts, [0, y, 0], m, lv, sweep=WALL_SWEEP, turn=[0, -CUT, 0])]), on("dome == 1", [lathe(pts, [0, y, 0], m, lv, sweep="360 - 2 * da_", turn=[0, "da_ - 90", 0])])]
near_cut = f"(dome == 0 ? {si(CUT)} : 2)"
BRIGHT = "nr_ > 4 ? 36 : 52"
stars = [prism(0.004, [[f"sr_ * {co(45 * q)}", f"sr_ * {si(45 * q)}"] for q in range(8)], [f"({R_} * 0.996 - 0.012) * sin(ph_) * cos(el_)", f"hs + ({R_} * 0.996 - 0.012) * sin(el_)", f"({R_} * 0.996 - 0.012) * cos(ph_) * cos(el_)"], "star_lit", NEAR, count=BRIGHT, turn=["el_", "ph_ + 180", 0],
               let=dict(el_="5 + 83 * (1 - pow(1 - rand(i), 0.62))", ph_="360 * rand(i + 500)", sr_=f"{R_} * (0.0016 + 0.0007 * floor(4 * pow(rand(i + 1000), 2)))"), when=f"cos(ph_) * cos(el_) < {near_cut} - 0.03")]


def on_sky(a, e, roll, wide, high, picture, m, far=0.953, reach=0.27, lv=MID):
    """A picture on the sky, `wide` and `high` in radii of the dome: its middle at the azimuth `a` (from the back towards the left) and the height `e`, turned by `roll`."""
    d = (-si(a) * co(e), si(e), -co(a) * co(e))
    turn = after_(about(1, a), after_(about(0, e), about(2, roll)))
    x, y, z = [far * c - high / 2 * u for c, u in zip(d, moved_by(turn, [0, 1, 0]))]
    p = posed([part("card", m, lv, [0, 0, 0], size=[f"{R_} * {R4(wide)}", f"{R_} * {R4(high)}"], picture=picture)], turn)[0]
    return {**p, "at": [f"{R_} * {round(x, 4)}", f"hs + {R_} * {round(y, 4)}", f"{R_} * {round(z, 4)}"], "when": f"{R4(d[2] + reach)} < {near_cut}"}


field = [on_sky(360 / n * q + 7 * e, e, 90 * (q % 4), 0.42, 0.42, f"stars_{1 + (q + int(e)) % 2}", "star_lit") for e, n in ((13, 15), (36, 13), (59, 9), (80, 4)) for q in range(n)]  # the faint ones, two and a half thousand
# the Milky Way: pieces of one band along a great circle, from the horizon at the left up over the back to the right
sky_dir = lambda a, e: (-si(a) * co(e), si(e), -co(a) * co(e))
RISE, HIGH = sky_dir(52, 13.5), sky_dir(-34, 58)
AXIS = [RISE[1] * HIGH[2] - RISE[2] * HIGH[1], RISE[2] * HIGH[0] - RISE[0] * HIGH[2], RISE[0] * HIGH[1] - RISE[1] * HIGH[0]]
AXIS = [q / math.sqrt(sum(w * w for w in AXIS)) for q in AXIS]
milky = []
for q in range(7):
    b = 22.5 * q
    side = [AXIS[1] * RISE[2] - AXIS[2] * RISE[1], AXIS[2] * RISE[0] - AXIS[0] * RISE[2], AXIS[0] * RISE[1] - AXIS[1] * RISE[0]]
    d, ahead = [x * co(b) + y * si(b) for x, y in zip(RISE, side)], [y * co(b) - x * si(b) for x, y in zip(RISE, side)]
    e, a = math.degrees(math.asin(d[1])), math.degrees(math.atan2(-d[0], -d[2]))
    if e < 12:
        continue
    flat_ = after_(about(1, a), about(0, e))
    right, up = moved_by(flat_, [1, 0, 0]), moved_by(flat_, [0, 1, 0])
    milky.append(on_sky(a, e, math.degrees(math.atan2(sum(x * y for x, y in zip(ahead, up)), sum(x * y for x, y in zip(ahead, right)))), 0.386, 0.46, "milky_first" if q == 0 else "milky_last" if q == 6 else f"milky_{1 + q % 3}", "milky_", far=0.955, reach=0.28, lv=MID))
# a few figures everybody knows: (azimuth from the back, height) of their stars, and how bright
FIGURES = {"plough": ((-62, 48, 3), (-55, 50, 3), (-49, 47, 2.6), (-43, 44, 2.4), (-42, 37, 2.8), (-33, 36, 2.8), (-31, 44, 3)), "hunter": ((22, 42, 3.6), (31, 41, 3), (24, 34, 2.8), (26.5, 33, 2.8), (29, 32, 2.8), (22, 24, 2.8), (32, 23, 3.8)), "chair": ((-8, 62, 2.8), (0, 65, 3), (8, 61, 3), (17, 64, 2.6), (24, 59, 2.4)), "cross": ((58, 30, 3.2), (58, 20, 3.4), (54, 26, 3), (63, 25, 2.6))}
figures = [prism(0.004, [[f"{R_} * {R4(0.0013 * b * co(45 * q))}", f"{R_} * {R4(0.0013 * b * si(45 * q))}"] for q in range(8)], [f"({R_} * 0.996 - 0.014) * {R4(-si(a) * co(e))}", f"hs + ({R_} * 0.996 - 0.014) * {si(e)}", f"({R_} * 0.996 - 0.014) * {R4(-co(a) * co(e))}"], "star_lit", NEAR, turn=[e, a, 0]) for f in FIGURES.values() for a, e, b in f]
AT_PANEL = f"dome == 0 ? (k + 0.5 - npl_ / 2) * {WALL_SWEEP} / npl_ : da_ + 180 + (k + 0.5) * (360 - 2 * da_) / npl_"  # the middle of a panel of the wall
DOOR_H = "min(2.1, hs - 0.12)"
hall = on("dome < 2", [
    on("dome == 0", [face_(f"{R_} + {THICK}", "skin", NEAR, 11, 24), face_(R_, "sky_", NEAR, 11, 24, True), face_(f"{R_} + {THICK}", "skin", MIDONLY, 7, 14), face_(R_, "sky_", MIDONLY, 7, 14, True), face_(f"{R_} + {THICK}", "skin", FAR, 4, 8), face_(R_, "sky_", FAR, 4, 8, True),
                     part("tube", "lacquer_white", MID, [0, "hs", f"{R_} * {si(CUT)}"], points=[[-0.09, -0.1], [0.1, -0.1], [0.12, -0.06], [0.12, 0.0], [0.09, 0.03], [0.09, 0.07], [-0.09, 0.09]], path=EDGE), *[box(0.24, "hs + 0.02", 0.2, [f"{s} * ({R_} * {co(CUT)} + 0.06)", 0, f"{R_} * {si(CUT)}"], "lacquer_white", ALL) for s in (1, -1)]]),
    on("dome == 1", [whole_(R_, f"{R_} + {THICK}", "skin", MID, 9), whole_(f"{R_} - 0.012", f"{R_} - 0.002", "sky_", NEAR, 9), whole_(f"{R_} - 0.01", f"{R_} + {THICK}", "skin", FAR, 4), lathe([[0.16, 0], [0.16, 0.06], [0.06, 0.1], [0.05, 0.26], [0, 0.28]], [0, f"hs + {R_} + {THICK - 0.01}", 0], "lacquer_white", NEAR)]),
    on("dome == 1", [part("tube", "skin", NEAR, [0, "hs", 0], points=[[-0.03, -0.01], [0.03, -0.01], [0.02, 0.022], [-0.02, 0.022]], path=[[f"({R_} + {THICK}) * {co(86 - 8.4 * q)} * sin(360 * (i + 0.5) / 16)", f"({R_} + {THICK}) * {si(86 - 8.4 * q)}", f"({R_} + {THICK}) * {co(86 - 8.4 * q)} * cos(360 * (i + 0.5) / 16)"] for q in range(11)], count=16)]),
    ring_wall(closed([R_, 0], [f"{R_} + {THICK}", 0], [f"{R_} + {THICK}", "hs"], [R_, "hs"]), "skin", ALL), ring_wall(closed([f"{R_} - 0.03", 0], [f"{R_} + 0.01", 0], [f"{R_} + 0.01", "hs - 0.02"], [f"{R_} - 0.03", "hs - 0.02"]), "wall_", ALL),
    # the horizon: a ledge, and the light that rises from behind it
    lathe(closed([f"{R_} - 0.2", "hs - 0.05"], [f"{R_} + 0.02", "hs - 0.05"], [f"{R_} + 0.02", "hs + 0.0"], [f"{R_} - 0.18", "hs + 0.0"], [f"{R_} - 0.2", "hs - 0.015"]), [0, 0, 0], "lacquer_white", MID, sweep=f"dome == 0 ? {WALL_SWEEP} : 360", turn=[0, f"dome == 0 ? {-CUT} : 0", 0]),
    lathe([[f"{R_} - 0.02", "hs + 0.055"], [f"{R_} - 0.05", "hs + 0.002"]], [0, 0, 0], "glow_blue", MID, sweep=f"dome == 0 ? {WALL_SWEEP} : 360", turn=[0, f"dome == 0 ? {-CUT} : 0", 0]),
    fan("npl_", f"{R_} - 0.03", f"dome == 0 ? (k + 1 - npl_ / 2) * {WALL_SWEEP} / npl_ : da_ + 180 + (k + 1) * (360 - 2 * da_) / npl_", [box(0.05, "hs - 0.25", 0.03, [0, 0.12, 0.012], "walnut_warm", NEAR, hide="back top bottom")], y="0", zc="0"),
    ring_wall([[f"{R_} - 0.034", 0.1], [f"{R_} - 0.05", 0.1], [f"{R_} - 0.05", 0]][::1], "walnut_warm", NEAR), field, milky, stars, figures,
    fan("npl_", f"{R_} - 0.03", AT_PANEL, [box(0.3, 0.17, 0.1, [0, "hs - 0.36", 0.07], "star_dark", NEAR, hide="back", when="k % 2 == 0"), prism(0.012, ring_(0.062, 10), [-0.07, "hs - 0.275", 0.124], "star_grey", NEAR, when="k % 2 == 0"), prism(0.012, ring_(0.035, 8), [0.075, "hs - 0.275", 0.124], "star_grey", NEAR, when="k % 2 == 0"),
                                           prism(0.12, ring_(0.045, 10), [0, "hs - 0.2", 0.11], "star_dark", NEAR, when="k % 2 == 1"), prism(0.006, ring_(0.036, 8), [0, "hs - 0.2", 0.174], "lamp_warm_", NEAR, when="k % 2 == 1"), box(0.03, 0.03, 0.06, [0, "hs - 0.17", 0.03], "star_dark", NEAR, when="k % 2 == 1")], y="0", zc="0"),
    # outside: plinth and the moulding on which the dome rests
    ring_wall([[f"{R_} + {THICK}", 0], [f"{R_} + {THICK + 0.06}", 0], [f"{R_} + {THICK + 0.06}", 0.3], [f"{R_} + {THICK}", 0.34]][1:], "lacquer_white", NEAR), ring_wall(closed([f"{R_} + {THICK - 0.02}", "hs - 0.1"], [f"{R_} + {THICK + 0.05}", "hs - 0.08"], [f"{R_} + {THICK + 0.09}", "hs - 0.02"], [f"{R_} + {THICK + 0.09}", "hs + 0.03"], [f"{R_} + {THICK - 0.03}", "hs + 0.08"]), "lacquer_white", MID),
    # the way in, in front, when the dome is whole
    on("dome == 1", [*[box(0.26, "hs + 0.1", 0.7, [f"{s} * 0.96", 0, f"{R_} + 0.1"], "lacquer_white", ALL, hide="bottom") for s in (1, -1)], box(2.3, 0.28, 0.8, [0, f"{DOOR_H} + 0.02", f"{R_} + 0.12"], "lacquer_white", ALL), box(2.46, 0.07, 0.94, [0, f"{DOOR_H} + 0.3", f"{R_} + 0.12"], "skin", MID), box(1.72, 0.2, 0.03, [0, f"{DOOR_H} + 0.06", f"{R_} + 0.53"], "star_dark", MID, hide="back"), *strokes("PLANETARIUM", 0.12, [0, f"{DOOR_H} + 0.1", f"{R_} + 0.55"], "star_lit", r=0.09),
                     *[q for g, s in enumerate((1, -1)) for q in moves_(f"leaf{g}", [box(0.82, f"{DOOR_H} - 0.01", 0.05, [f"{s} * 0.415", 0.01, f"{R_} + 0.1"], "walnut_warm", ALL), box(0.3, "0.9", 0.012, [f"{s} * 0.415", 1.0, f"{R_} + 0.131"], "lens_dark", NEAR, hide="back"), rod(0.013, [[0, 0, 0], [0, 0, 0.06], [0, 0.5, 0.06], [0, 0.5, 0]], "steel_brushed", at=(f"{s} * 0.08", 0.85, f"{R_} + 0.12"), lv=NEAR, sides=6)])],
                     box(2.4, 0.06, 0.62, [0, 0, f"{R_} + 0.4"], "lacquer_white", MID)])])
floor = [lathe([[f"dome < 2 ? {R_} + 0.02 : flr_", 0], [f"dome < 2 ? {R_} + 0.02 : flr_", 0.03], [0, 0.031]], [0, -0.03, 0], "carpet_", ALL)]

planet = recipe("planetarium", "Planetarium projector and dome", M + "domes of 8 to 25 m with the horizon 1.80 to 2.50 m above the floor, two-ball machines 3 to 5 m long, single star balls of 0.70 to 1.10 m, reclined seats 60 to 75 cm wide in rings a metre apart", ["dome < 2 ? w + 0.46 : 2 * flr_", "dome < 2 ? hs + w / 2 + 0.45 : py_ + 2.0", "dome < 2 ? w + 0.46 : 2 * flr_"],
    [length("w", "Diâmetro da cúpula", "Diameter of the dome", 10, 8, 25, "x"), length("hs", "Altura do horizonte", "Height of the horizon", 2.1, 1.8, 2.8, "y", at=["0", "hs", "0"]), choice("form", "Projetor", "Projector", "twin", ("twin", "Duas esferas", "Two star balls"), ("single", "Esfera única, moderno", "Single ball, modern")),
     choice("dome", "Cúpula", "Dome", "cut", ("cut", "Em corte", "Cut open"), ("whole", "Inteira, com porta", "Whole, with its door"), ("none", "Sem cúpula", "None")), count("rings", "Fileiras de poltronas", "Rows of seats", 2, 0, 5),
     stuff("body", "Projetor", "Projector", "star_blue", "metal paint"), stuff("seat_", "Poltronas", "Seats", "cloth_navy", "fabric leather"), stuff("skin", "Casca da cúpula", "Shell of the dome", "lacquer_white", "paint metal roofing sheet", "dome < 2"), stuff("wall_", "Forro da parede", "Lining of the wall", "cloth_graphite", "fabric wall paint wood", "dome < 2"), stuff("carpet_", "Piso", "Floor", "carpet_navy", "fabric fibre wood tile stone")],
    [machine, desk, rows_, steps_, floor, hall],
    dict(py_="max(hs + 0.25, 2.3)", gap_="dome == 0 ? 96 : 34", da_=f"atan2(0.86, {R_})", npl_=f"round(pi * w * (dome == 0 ? {R4(WALL_SWEEP / 360)} : 1) / 1.1)", nr_=f"min(rings, max(0, floor((w / 2 - {R4(ROW1 + 0.85)}) / 1.08) + 1))", flr_=f"nr_ > 0 ? {ROW1} + 1.08 * (nr_ - 1) + 1.0 : 2.3", **{f"ns{q}": f"floor({R4(2 * math.pi * (ROW1 + 1.08 * q) / 360)} * (360 - gap_) / 0.66)" for q in range(5)}),
    fixed="z", over=0.5, loose=True,
    moving=[dict(id="tilt", name=two("Latitude", "Latitude"), kind="hinge", axis=[R4(q) for q in moved_by(STAND, [1, 0, 0])], at=[0, PY, 0], open=-34, seconds=14, when="form == 0", say=dict(pt=["Ir para o polo", "Voltar"], en=["Go to the pole", "Back"])),
            dict(id="spin", name=two("Girar o céu", "Turn the sky"), kind="hinge", axis=[R4(q) for q in moved_by(LEAN, [0, 1, 0])], at=[0, PY, 0], open=360, seconds=60, loop=True, on="tilt"),
            *[dict(id=f"leaf{g}", name=two("Porta", "Door"), kind="hinge", axis=[0, 1, 0], at=[f"{s} * 0.83", 0, f"{R_} + 0.1"], open=86 * s, seconds=1.4, when="dome == 1") for g, s in enumerate((1, -1))]],
    lights=[dict(at=[f"(i - 1.5) * {R_} * 0.5", "hs - 0.35", f"0 - {R_} * (i == 0 || i == 3 ? 0.35 : 0.7)"], count=4, lumens=260, kelvin=9000, when="dome < 2"), dict(at=["0", "hs + 1.6", "i == 0 ? 2.4 : -2.4"], count=2, lumens="i == 0 ? 1700 : 1000", kelvin=5600)],
    anchors=[anchor("seat", "sit", [f"{ROW1} * sin(a_)".replace("a_", "gap_ / 2 + 180 + (i + 0.5) * (360 - gap_) / ns0"), 0.47, f"0 - {ROW1} * cos(a_)".replace("a_", "gap_ / 2 + 180 + (i + 0.5) * (360 - gap_) / ns0")], "0 - (a_)".replace("a_", "gap_ / 2 + 180 + (i + 0.5) * (360 - gap_) / ns0"), count="nr_ > 0 ? ns0 : 0")],
    facts=[fact("seats", "Lugares", "Seats", " + ".join(f"(nr_ > {q} ? ns{q} : 0)" for q in range(5)))])

if __name__ == "__main__":
    save(planet)
