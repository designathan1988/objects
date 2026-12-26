"""interior.culture, the orchestra pit: a floor let down before the stage, desks in arcs round the conductor, basses, cellos, harp and kettledrums. Drawn from the photographs of
sheets/work/refs/orchestra_pit: 1 basses that lie and lean among chairs and stands; 2 the arcs of lit stands; 3 how close and how many. The house is in front (+z), the stage behind;
the conductor stands by the wall of the house and looks to the stage. Instruments are told upright, their front to +z, in plain metres. Usage: python3 tools/make.py public_pit.py"""
from public_kit import *

MIDONLY = [1, 1]
AFAR = [1, 2]
turned_ = lambda line, m, lv=NEAR, n=12, x=0.0, z=0.0, **k: skin([[x, R4(y), z] for _, y in line], [[R4(r), R4(r)] for r, _ in line], [0, 0, 0], m, lv, around=n, steps=1, **k)  # turned round an upright line: (radius, height)
along_ = lambda path, rings, m, lv=NEAR, n=8, steps_=1, **k: skin([[R4(c) for c in q] for q in path], [[R4(c) for c in q] for q in rings], [0, 0, 0], m, lv, around=n, steps=steps_, **k)

# ------------------------------------------------------------------ the family of the violins: ribs, two arched plates, neck, scroll
def round_ribs(curves, L, deep, fine, m):
    """The ribs as one band round the outline; the two corners of the waist stay sharp, because the band begins anew there."""
    line = []
    for c in curves:
        line += [(x * L * 0.985, L * (0.004 + 0.992 * y)) for x, y in spline(c, fine)]
    loop = line + [(-x, y) for x, y in line[::-1]]
    loop += [loop[0]]
    return shell(len(loop), [[R4(x), R4(y), R4(s * deep / 2)] for s in (-1, 1) for x, y in loop], 0.004, [0, 0, 0], m, NEAR, steps=1, hide=["back", "top", "bottom"])


def fiddle(L, deep, neck, curves, arch, kind, fine=2, rows=1):
    """A bass or a cello: body L long and `deep` thick at its ribs, a neck of `neck` from the body to the nut. `kind`: whose varnish; `fine`: points on each stretch of its outline."""
    wood, back, face = "varnish_", f"{kind}_back", f"{kind}_belly"
    ys = sorted({round(y, 4) for c in curves for _, y in spline(c, rows)})
    ys[0], ys[-1] = 0.0015, 0.9985
    us = (-1, -0.86, -0.45, 0, 0.45, 0.86, 1)
    swell = lambda y, u: arch * max(0, math.sin(math.pi * min(1, max(0, y)))) ** 0.45 * (1 - abs(u) ** 2.4)
    plate = lambda s: [[R4(s * u * half_width(curves, y) * L), R4(L * y), R4(s * (deep / 2 + 0.004 + swell(y, u)))] for y in ys for u in us]
    N, zt, k = L + neck, deep / 2 + arch, L / 0.755  # the nut; the top of the arch; how much larger than a cello
    bridge_y = 0.425 * L
    out = [round_ribs(curves, L, deep, fine, wood), *[shell(7, plate(s), 0.006, [0, 0, 0], m, NEAR, steps=1, grain="z", fit=True, hide=["back"]) for s, m in ((1, face), (-1, back))],
           along_([(0, L - 0.05 * k, deep * 0.1), (0, L + 0.012 * k, deep * 0.28), (0, L + 0.06 * k, deep / 2 - 0.005 * k), (0, N, deep / 2 + 0.004 * k)], [[0.03 * k, 0.03 * k, 0.045 * k], [0.025 * k, 0.03 * k, 0.04 * k], [0.017 * k, 0.012 * k, 0.018 * k], [0.0155 * k, 0.011 * k, 0.014 * k]], wood),
           along_([(0, 0.6 * L, zt + 0.074 * k), (0, N, deep / 2 + 0.02 * k)], [[0.031 * k, 0.009 * k], [0.017 * k, 0.008 * k]], "ebony_", square=0.6),
           along_([(0, 0.05 * L, zt - arch * 0.5 + 0.012 * k), (0, 0.13 * L, zt + 0.02 * k), (0, 0.33 * L, zt + 0.05 * k)], [[0.014 * k, 0.006 * k], [0.022 * k, 0.009 * k], [0.032 * k, 0.01 * k]], "ebony_"),
           prism(R4(0.011 * k), acw_([(-0.045 * k, 0), (-0.03 * k, 0), (-0.018 * k, 0.03 * k), (0.018 * k, 0.03 * k), (0.03 * k, 0), (0.045 * k, 0), (0.036 * k, 0.05 * k), (0.032 * k, 0.09 * k), (0, 0.102 * k), (-0.032 * k, 0.09 * k), (-0.036 * k, 0.05 * k)]), [0, R4(bridge_y), R4(zt)], "maple", NEAR, turn=[90, 0, 0])]
    foot, top_, nut = (0.325 * L, zt + 0.06 * k), (bridge_y, zt + 0.104 * k), (N, deep / 2 + 0.031 * k)
    wires = []
    for q in range(4):
        x = (q - 1.5) * 0.0155 * k
        up = [(x * 0.8, *foot), (x, *top_), (x * 0.55, *nut)]
        wires += up if q % 2 == 0 else up[::-1]
    out.append(rod(R4(0.0016 * k ** 0.5), [[R4(c) for c in q] for q in wires], "steel_brushed", lv=NEAR, sides=3))
    for s in (1, -1):  # the f-holes, dark, on the slope of the plate
        f = [[R4(s * a * L), R4(b * L), R4(deep / 2 + 0.005 + swell(b, a / half_width(curves, b)))] for a, b in ((0.082, 0.515), (0.066, 0.53), (0.066, 0.495), (0.092, 0.43), (0.118, 0.365), (0.118, 0.332), (0.1, 0.348))]
        out.append(rod(R4(0.0062 * k), f, "shadow_gap", lv=NEAR))
    # pegbox and scroll: a band that rolls up, seen from the side; four pegs across it
    cy, cz = N + 0.175 * k, deep / 2 - 0.004 * k
    roll = [(N, deep / 2 + 0.004 * k), (N + 0.05 * k, deep / 2 - 0.006 * k), (N + 0.1 * k, deep / 2 - 0.022 * k), (N + 0.15 * k, deep / 2 - 0.034 * k)] + [(cy + (0.036 - 0.026 * q / 11) * k * si(-60 + 45 * q), cz - (0.036 - 0.026 * q / 11) * k * co(-60 + 45 * q)) for q in range(1, 12)]
    out.append(part("tube", wood, NEAR, [0, 0, 0], points=[[R4(-0.017 * k), R4(-0.0085 * k)], [R4(0.017 * k), R4(-0.0085 * k)], [R4(0.017 * k), R4(0.0085 * k)], [R4(-0.017 * k), R4(0.0085 * k)]], path=[[0, R4(y), R4(z)] for y, z in roll]))
    for q in range(4):
        s, y, z = 1 if q % 2 else -1, N + (0.035 + 0.026 * q) * k, deep / 2 - (0.002 + 0.006 * q) * k
        out.append(along_([(s * 0.01 * k, y, z), (s * 0.05 * k, y, z), (s * 0.075 * k, y, z)], [[0.005 * k, 0.005 * k], [0.006 * k, 0.006 * k], [0.013 * k, 0.005 * k]], "ebony_"))
    out.append(rod(R4(0.006 * k ** 0.5), [[0, R4(-0.11 * k ** 0.5), 0], [0, 0.01, 0]], "steel_brushed", lv=NEAR))
    half = [(half_width(curves, y), y) for y in (0.012, 0.075, 0.19, 0.345, 0.5, 0.62, 0.76, 0.9)] + [(0.04, 1.0)]
    seen = acw_([(R4(s * x * L), R4(y * L)) for s, side in ((1, half), (-1, half[::-1])) for x, y in side])
    out += [prism(R4(deep + 0.02), seen, [0, 0, 0], "varnish_back", MIDONLY), prism(0.012, seen, [0, 0, R4(deep / 2 + 0.012)], "varnish_top", MIDONLY)]
    out.append(rod(R4(0.02 * k), [[0, R4(L * 0.98), 0], [0, R4(N + 0.18 * k), R4(deep / 2)]], "ebony_", lv=MIDONLY))
    return out


BASS_L, BASS_D, CELLO_L, CELLO_D = 1.12, 0.2, 0.755, 0.118
bass_ = fiddle(BASS_L, BASS_D, 0.44, BASS_LINE, 0.03, "bass", 3, 2)
cello_ = fiddle(CELLO_L, CELLO_D, 0.28, CELLO_LINE, 0.024, "cello")


def resting(m, L, deep, curves, pin=0.0):
    """How high the foot of an instrument stands when it is turned by `m` and its body, or its pin, touches the floor."""
    low = min(moved_by(m, [s * x * L, y * L, z * (deep / 2 + 0.02)])[1] for c in curves for x, y in spline(c, 6) for s in (1, -1) for z in (1, -1))
    return R4(max(-low + 0.004, -moved_by(m, [0, -pin, 0])[1] if pin else -9))


upright = lambda yaw, back, side=0: after_(about(1, yaw), after_(about(2, side), about(0, -back)))  # leaning `back`, and to a side
lying = lambda yaw, tip, roll=0: after_(about(1, yaw), after_(about(2, tip), about(1, roll)))  # on its ribs, the neck to one side
FAR_BASS = acw_([(s * x * BASS_L, y * BASS_L) for s, side in ((1, 1), (-1, -1)) for x, y in ((0.2, 0.01), (0.3, 0.18), (0.18, 0.47), (0.24, 0.63), (0.035, 0.97), (0.025, 1.5))[::side]])  # all one sees of it from afar
bass_at = lambda x, z, m, pin=0.13, seen="varnish_back": posed([*bass_, prism(BASS_D, FAR_BASS, [0, 0, 0], seen, FAR)], m, (x, f"yf + {resting(m, BASS_L, BASS_D, BASS_LINE, pin)}", z))
cello_at = lambda x, z, m, pin=0.0: posed(cello_, m, (x, f"yf + {resting(m, CELLO_L, CELLO_D, CELLO_LINE, pin)}", z))

# ------------------------------------------------------------------ harp and kettledrums
harp_ = [turned_([(0.085, 0.0), (0.085, 0.05), (0.06, 0.07), (0.075, 0.14), (0.05, 0.2), (0.036, 0.26), (0.032, 1.42), (0.045, 1.46), (0.04, 1.5), (0.07, 1.58), (0.095, 1.68), (0.08, 1.7), (0.05, 1.71)], "harp_gold", n=10, z=0.42),
         along_([(0, 0.06, 0.42), (0, 0.05, 0.1), (0, 0.05, -0.2), (0, 0.08, -0.34)], [[0.1, 0.05], [0.15, 0.05], [0.19, 0.055], [0.17, 0.04]], "varnish_", n=10, square=0.4), *[box(0.06, 0.05, 0.1, [s * 0.12, 0, z], "harp_gold", NEAR) for s in (1, -1) for z in (0.3, -0.26)],
         along_([(0, 0.08, -0.26), (0, 0.45, -0.36), (0, 0.9, -0.47), (0, 1.3, -0.55), (0, 1.44, -0.575)], [[0.185, 0.02, 0.12], [0.155, 0.018, 0.11], [0.115, 0.016, 0.09], [0.075, 0.014, 0.065], [0.055, 0.012, 0.04]], "varnish_top", n=12),
         along_([(0, 1.42, -0.56), (0, 1.52, -0.5), (0, 1.5, -0.36), (0, 1.38, -0.2), (0, 1.3, -0.02), (0, 1.34, 0.16), (0, 1.5, 0.3), (0, 1.62, 0.42)], [[0.03, 0.05], [0.03, 0.055], [0.026, 0.05], [0.024, 0.046], [0.024, 0.044], [0.024, 0.046], [0.028, 0.05], [0.035, 0.05]], "varnish_", n=8, steps_=3)]
NECK = [(-0.6, 1.5), (-0.36, 1.46), (-0.2, 1.34), (-0.02, 1.26), (0.16, 1.3), (0.3, 1.46), (0.5, 1.6)]
neck_at = lambda z: next(a[1] + (b[1] - a[1]) * (z - a[0]) / (b[0] - a[0]) for a, b in zip(NECK, NECK[1:]) if a[0] <= z <= b[0])
wires_ = []
for q in range(26):  # one thread that runs up and down: the strings, each from the belly to the neck
    t = q / 25
    z = -0.44 + 0.76 * t
    wires_ += [(0, 0.12 + 1.2 * (1 - t), -0.262 - 0.29 * (1 - t)), (0, neck_at(z), z)][::1 if q % 2 == 0 else -1]
harp_ += [rod(0.0018, [[R4(c) for c in w] for w in wires_], "string_", lv=NEAR, sides=3), turned_([(0.06, 0), (0.05, 1.7)], "harp_gold", AFAR, 6, z=0.42),
          prism(0.06, acw_([(-0.36, 0.05), (-0.2, 0.05), (-0.5, 1.38), (-0.02, 1.25), (0.42, 1.55), (0.42, 1.65), (-0.02, 1.34), (-0.6, 1.5)]), [0, 0, 0], "varnish_", AFAR, turn=[0, -90, 0]), box(0.3, 0.1, 0.8, [0, 0, 0.04], "varnish_", AFAR, hide="bottom")]


def kettle(r):
    """A kettledrum on its pedal stand."""
    h = 0.82
    out = [turned_([(r * 0.1, h - r * 1.12), (r * 0.5, h - r * 1.05), (r * 0.82, h - r * 0.72), (r * 0.97, h - r * 0.32), (r, h - 0.03)], "copper", MID, 18), turned_([(r + 0.012, h - 0.04), (r + 0.03, h - 0.034), (r + 0.03, h - 0.008), (r + 0.012, h)], "steel_brushed", NEAR, 20), turned_([(r + 0.012, h - 0.004), (r + 0.004, h + 0.006)], "drum_skin", MID, 20, hide=["bottom"]),
           turned_([(0.06, 0.05), (0.05, 0.09), (0.045, h - r * 1.05)], "star_dark", NEAR, 8), box(0.13, 0.05, 0.34, [0, 0.02, R4(r * 0.55)], "star_dark", NEAR), box(0.1, 0.02, 0.24, [0, 0.07, R4(r * 0.75)], "steel_brushed", NEAR, turn=[12, 0, 0])]
    for q in range(4):
        a = 45 + 90 * q
        out.append(rod(0.013, [[R4(0.05 * si(a)), 0.1, R4(0.05 * co(a))], [R4(r * 0.8 * si(a)), 0.03, R4(r * 0.8 * co(a))], [R4(r * 0.86 * si(a)), R4(h - r * 0.5), R4(r * 0.86 * co(a))]], "star_dark", lv=NEAR))
    for q in range(6):
        a = 60 * q + 12
        out.append(rod(0.006, [[R4((r + 0.036) * si(a)), R4(h - 0.14), R4((r + 0.036) * co(a))], [R4((r + 0.036) * si(a)), R4(h + 0.03), R4((r + 0.036) * co(a))]], "steel_brushed", lv=NEAR))
    return out


# ------------------------------------------------------------------ where people sit, and the stand with its lamp. In front (+z) is the conductor
page_ = lambda wide, high, at, lit=True, **k: part("card", "page_lit" if lit else "page_", ALL, at, size=[wide, high], picture="score_lit" if lit else "score", **k)  # an open score, under its lamp or without


def chair_(h=0.45):
    """Round-backed chair of photograph 1: two pads, a column, four feet that rise to it."""
    pad = lambda path, wide, thick, **k: along_(path, [[wide * w, thick * d] for w, d in ((0.42, 0.45), (0.78, 0.8), (0.97, 1), (1, 1), (0.95, 1), (0.74, 0.8), (0.4, 0.45))], "seat_", NEAR, n=10, **k)
    return [pad([(0, h + y, z) for y, z in ((0.004, 0.238), (0.014, 0.205), (0.02, 0.13), (0.016, 0.0), (0.016, -0.12), (0.02, -0.185), (0.022, -0.212))], 0.225, 0.034), pad([(0, h + y, z) for y, z in ((0.165, -0.225), (0.185, -0.228), (0.235, -0.236), (0.32, -0.246), (0.4, -0.254), (0.45, -0.258), (0.472, -0.26))], 0.208, 0.026, cup=0.3),
            rod(0.014, [[0, 0.13, 0], [0, h - 0.02, 0], [0, h - 0.025, -0.26], [0, h + 0.26, -0.268]], "chrome", lv=NEAR, sides=5),
            *[rod(0.011, [[R4(0.27 * si(a)), 0.012, R4(0.27 * co(a))], [R4(0.2 * si(a)), 0.1, R4(0.2 * co(a))], [0, 0.17, 0], [R4(-0.2 * si(a)), 0.1, R4(-0.2 * co(a))], [R4(-0.27 * si(a)), 0.012, R4(-0.27 * co(a))]], "chrome", lv=NEAR, sides=3) for a in (45, -45)],
            prism(0.4, [[-0.27, h + 0.46], [-0.22, h], [0.2, h - 0.02], [0.2, h + 0.04], [-0.17, h + 0.05], [-0.23, h + 0.47]], [0, 0, 0], "seat_", MIDONLY, turn=[0, -90, 0])]


TIP = 24


LIT = "k % 3 == 1"  # one lamp in three is on


def stand_(z, wide=0.5, high=0.34):
    """A music stand that faces the player behind it (-z): its desk with a thin red edge leans away, the pages lie on it, under a small lamp on a bent neck."""
    m, edge = "lacquer_black", dict(top="stand_red", left="stand_red", right="stand_red")
    foot = lambda a: [R4(0.28 * si(a)), 0.008, R4(0.03 + 0.28 * co(a))]
    out = [*tipped([box(wide, high, 0.007, [0, 0.98, 0], m, MID, faces=edge), box(wide, 0.018, 0.055, [0, 0.975, -0.026], m, NEAR), *[page_(R4(wide * 0.92), R4(high * 0.9), [0, 0.99, -0.0075], lit, turn=[-2 * TIP, 180, 0], when=c) for lit, c in ((True, LIT), (False, "k % 3 != 1"))], box(wide, high, 0.002, [0, 0.98, -0.004], m, FAR, hide="back left right top bottom")], TIP, 0.98, 0),
           rod(0.011, [[0, 0.09, 0.03], [0, 1.045, 0.045]], m, lv=MID, sides=5), rod(0.009, [foot(30), [0, 0.24, 0.03], foot(150)], m, lv=NEAR, sides=3), rod(0.009, [foot(270), [0, 0.24, 0.03]], m, lv=NEAR, sides=3),
           rod(0.0055, [[0.02, 1.26, 0.13], [0.02, 1.38, 0.17], [0.02, 1.45, 0.15], [0.02, 1.475, 0.09], [0.02, 1.47, 0.02]], "chrome", lv=NEAR, sides=3), along_([(0.02, 1.476, 0.03), (0.02, 1.46, -0.01), (0.02, 1.43, -0.05)], [[0.02, 0.016], [0.045, 0.026], [0.06, 0.034]], m, hide=["top"]), box(0.08, 0.012, 0.03, [0.02, 1.432, -0.035], "bulb_flame", NEAR, when=LIT)]
    return shifted_num(0, 0, z, out)


PITCH, R0, STEP, RINGS = 1.5, 1.95, 1.22, 6  # a desk for two takes 1.5 m of its arc; the first arc; from arc to arc; how many there may be
HALL_X, BACK = "(w / 2 - 0.6)", "(0 - d / 2 + (lip ? 0.75 : 0.55))"
# corners kept free: basses at the back on the right, harp and kettledrums at the back on the left
BASS_X, BASS_Z = "(bass ? w / 2 - (w > 7.5 ? 3.9 : 1.4) : w)", "(w > 7.5 ? 1.95 : 1.35)"
DRUM_X, DRUM_Z = "(drums ? 0 - w / 2 + (w > 7.5 ? 4.4 : 1.5) : 0 - w)", "(w > 7.5 ? 1.75 : 1.4)"
free_ = lambda px, pz: f"abs({px}) < {HALL_X} && {pz} < d / 2 - bulge * 4 * ({px}) * ({px}) / (w * w) - 0.62 && {pz} > {BACK} && !({px} > {BASS_X} && {pz} < 0 - d / 2 + {BASS_Z}) && !({px} < {DRUM_X} && {pz} < 0 - d / 2 + {DRUM_Z})"


def arc_of_desks(q):
    """One arc of desks for two; a desk that would stand outside, or where the large instruments are, is left out."""
    r = R4(R0 + STEP * q)
    a = PITCH / r * 180 / math.pi
    many = 2 * int(82 / a) + 1 + q % 2
    at = lambda off: dict(ph_=f"(k - {(many - 1) / 2}) * {R4(a)} + {R4(off)}", px_=f"{r} * sin(ph_)", pz_=f"zd - {r} * cos(ph_)")
    half = 0.37 / r * 180 / math.pi
    return [on(free_("px_", "pz_"), fan(str(many), r, "ph_", what, y="yf", zc="zd", **at(off))) for what, off in ((chair_(), half), (chair_(), -half), (stand_(0.66), 0), ([prism(1.16, [[-0.26, 0.92], [-0.24, 0.4], [0.2, 0.44], [-0.17, 0.5]], [0, 0, 0], "seat_", FAR, turn=[0, -90, 0])], 0))]


# cellos that wait beside their chairs, in the arcs on the right: (which arc, how far round, how it lies)
CELLOS = ((0, 58, upright(128, 16, 6), 0.1), (1, 47, upright(140, 18, -5), 0.1), (1, 71, upright(112, 15, 8), 0.1), (2, 40, lying(35, 78, 12), 0.0))
cellos = []
for q, a, m, pin in CELLOS:
    r = R0 + STEP * q - 0.12
    x, z = R4(r * si(a)), f"zd - {R4(r * co(a))}"
    cellos.append(on(free_(str(x), z), cello_at(x, z, m, pin)))
basses = on("bass", [bass_at("w / 2 - 0.72", "0 - d / 2 + 0.42", upright(-14, 9), seen="varnish_top"),
                     on("w > 7.5", [bass_at("w / 2 - 1.85", "0 - d / 2 + 0.44", upright(172, -9)), bass_at("w / 2 - 3.05", "0 - d / 2 + 0.7", lying(200, 52, 10), 0.0), shifted_("w / 2 - 0.62", "yf", "0 - d / 2 + 1.32", chair_(0.62)), shifted_("w / 2 - 1.72", "yf", "0 - d / 2 + 1.4", chair_(0.62))])])
kettles = lambda x, z, r, yaw: posed(kettle(r), about(1, yaw), (f"0 - w / 2 + {x}", "yf", f"0 - d / 2 + {z}"))
drums = on("drums", [on("w > 7.5", [posed(harp_, about(1, 128), ("0 - w / 2 + 0.85", "yf", "0 - d / 2 + 0.85")), kettles(2.0, 0.62, 0.38, 10), kettles(2.85, 0.6, 0.35, 0), kettles(3.68, 0.66, 0.31, -10), {**skin([[0, 0.36, 0], [0, 0.8, 0]], [[0.2, 0.2], [0.37, 0.37]], ["0 - w / 2 + 2.0 + 0.84 * i", "yf", "0 - d / 2 + 0.62"], "copper", FAR, around=32, steps=1, hide=["bottom", "top"]), "count": 3}, {**skin([[0, 0.79, 0], [0, 0.82, 0]], [[0.37, 0.37], [0.36, 0.36]], ["0 - w / 2 + 2.0 + 0.84 * i", "yf", "0 - d / 2 + 0.62"], "drum_skin", FAR, around=32, steps=1, hide=["bottom"]), "count": 3}]), on("w <= 7.5", kettles(0.7, 0.62, 0.36, 20))])

def violin():
    """A violin as one sees it lying on a chair: ribs, belly, neck with its fingerboard, scroll."""
    L, deep = 0.356, 0.032
    swell = lambda y, u: 0.012 * max(0, math.sin(math.pi * y)) ** 0.45 * (1 - abs(u) ** 2.4)
    ys, us = (0.004, 0.05, 0.15, 0.24, 0.349, 0.46, 0.597, 0.7, 0.82, 0.93, 0.995), (-1, -0.6, 0, 0.6, 1)
    return [round_ribs([[(x * 0.96, y) for x, y in c] for c in CELLO_LINE], L, deep, 1, "varnish_"), shell(5, [[R4(u * half_width(CELLO_LINE, y) * L), R4(L * y), R4(deep / 2 + 0.002 + swell(y, u))] for y in ys for u in us], 0.003, [0, 0, 0], "varnish_top", NEAR, steps=1, hide=["back"]),
            along_([(0, L * 0.6, 0.034), (0, L + 0.13, 0.018)], [[0.02, 0.005, 0.005], [0.012, 0.004, 0.01]], "ebony_"), along_([(0, L + 0.12, 0.012), (0, L + 0.17, 0.006), (0, L + 0.205, 0.004), (0, L + 0.215, -0.008)], [[0.012, 0.009], [0.012, 0.009], [0.013, 0.012], [0.01, 0.006]], "varnish_"),
            along_([(0, 0.02, 0.026), (0, 0.11, 0.036)], [[0.012, 0.004], [0.02, 0.004]], "ebony_"), box(0.042, 0.004, 0.028, [0, R4(L * 0.43), 0.036], "maple", NEAR)]


violins = []
for q, a, yaw in ((0, -33.2, 60), (1, -47.4, 20), (2, -34.4, 75)):
    r = R0 + STEP * q
    m = after_(about(1, yaw), about(0, -88))
    dx, _, dz = moved_by(m, [0, 0.19, 0])
    x, z = R4(r * si(a) - dx), f"zd - {R4(r * co(a) + dz)}"
    violins.append(on(free_(R4(r * si(a)), f"zd - {R4(r * co(a))}"), posed(violin(), m, (x, "yf + 0.518", z))))

# ------------------------------------------------------------------ the conductor: rostrum with its rail, desk with the score
rostrum = [box(1.15, 0.2, 1.1, [0, 0, 0], "wood", ALL, round=0.006, hide="bottom"), box(1.05, 0.012, 1.0, [0, 0.2, 0], "carpet_wine", ALL, hide="bottom"), box(1.15, 0.035, 1.1, [0, 0.0, 0], "ebony_", NEAR), rod(0.018, [[-0.5, 0.2, 0.0], [-0.5, 1.08, 0.12], [-0.42, 1.1, 0.46], [0, 1.1, 0.5], [0.42, 1.1, 0.46], [0.5, 1.08, 0.12], [0.5, 0.2, 0.0]], "brass", lv=MID, sides=6), *[rod(0.014, [[s * 0.36, 0.2, 0.47], [s * 0.36, 1.1, 0.475]], "brass", lv=NEAR) for s in (1, -1)],
           *tipped([box(0.78, 0.5, 0.014, [0, 1.12, -0.7], "lacquer_black", MID), box(0.78, 0.02, 0.06, [0, 1.11, -0.667], "lacquer_black", NEAR), page_(0.7, 0.46, [0, 1.13, -0.692])], -38, 1.12, -0.7),
           rod(0.016, [[0, 0.03, -0.72], [0, 1.15, -0.745]], "lacquer_black", lv=MID, sides=6), turned_([(0.2, 0.0), (0.2, 0.016), (0.04, 0.03)], "lacquer_black", n=14, z=-0.72, hide=["bottom"]), rod(0.004, [[0.2, 1.4, -0.72], [0.34, 1.31, -0.6]], "ivory_", lv=NEAR, sides=3)]

# ------------------------------------------------------------------ the pit itself: plan, walls, the wall towards the house, the edge of the stage
pitplan = lambda g=0.0, arc=(-22.5, -18, -13.5, -9, -4.5, 0, 4.5, 9, 13.5, 18, 22.5): [[f"0 - w / 2 - {g}", f"d / 2 + {g}"], [f"0 - w / 2 - {g}", f"0 - (d / 2 - bulge)"], *[[f"(rr + {g}) * {si(a)}", f"0 - (d / 2 - rr + (rr + {g}) * {co(a)})"] for a in arc], [f"w / 2 + {g}", f"0 - (d / 2 - bulge)"], [f"w / 2 + {g}", f"d / 2 + {g}"]]
FEW = (-22.5, -11.25, 0, 11.25, 22.5)
pit_arc = lambda points, m, lv=MID, y="0", **k: [sweep(points, m, lv, y, T="18", zc="d / 2 - rr", mid=270 + a, **k) for a in (-18, 0, 18)]  # in three pieces: so the curve holds from afar too
SIDE, SIDE_Z = "d - bulge - (lip ? lap - 0.1 : 0)", "0 - bulge / 2 + (lip ? lap / 2 - 0.05 : 0)"
pit = recipe("orchestra_pit", "Orchestra pit", M + "1.10 to 1.50 m2 for each player, floor 1.80 to 2.50 m below the stage, pit 4 to 7 m deep and as wide as the proscenium, wall of 80 to 95 cm towards the house, lifts that bring the floor up to the house or to the stage", ["w + 0.24", "tall_", "d + 0.24"],
    [W(11, 5, 16), D(6.6, 3.8, 8.5), length("deep", "Profundidade abaixo da plateia", "Depth below the house floor", 1.3, 0.4, 2.8, step=0.05), length("stage", "Altura do palco sobre a plateia", "Height of the stage over the house", 1.0, 0.5, 1.4, "y"), choice("rail", "Guarda para a plateia", "Rail towards the house", "wood", ("wood", "Madeira almofadada", "Panelled wood"), ("curtain", "Metal e cortina", "Metal and curtain"), ("glass", "Vidro", "Glass")),
     switch("lip", "Palco avança sobre o fosso", "Stage reaches over the pit", False), switch("bass", "Contrabaixos", "Double basses", True), switch("drums", "Harpa e tímpanos", "Harp and kettledrums", True), stuff("wood", "Guarda e pódio", "Rail and rostrum", "walnut_warm", "wood paint"), stuff("floor_", "Piso", "Floor", "pit_floor", "wood parquet carpet vinyl"), stuff("wall_", "Paredes", "Walls", "lacquer_black", "paint wall wood"), stuff("seat_", "Cadeiras", "Chairs", "cloth_pit", "leather fabric")],
    [*[prism(0.1, pitplan(0.2, *a), [0, -0.051, 0], "concrete_dark", lv, turn=[-90, 0, 0], holes=[pitplan(0.06, *a)]) for lv, a in ((MID, ()), (FAR, (FEW,)))],
     moves_("floor", [*[prism(0.16, pitplan(-0.03, *a), [0, "yf - 0.08", 0], "floor_", lv, turn=[-90, 0, 0]) for lv, a in ((MID, ()), (FAR, (FEW,)))], box("w - 1", 0.3, "max(0.5, d - bulge - 1)", [0, "yf - 0.46", "0 - bulge / 2"], "steel", MID)]),
     pit_arc([["rr + 0.1", "0 - deep - 0.16"], ["rr", "0 - deep - 0.16"], ["rr", 0], ["rr + 0.1", 0]][::-1], "wall_", MID), pit_arc([["rr", 0], ["rr", "0 - deep - 0.16"]], "wall_", FAR), box("w + 0.2", "deep + stage + 0.12", 0.1, [0, "0 - deep - 0.16", "0 - d / 2 - 0.05"], "wall_", ALL, when="!lip", hide="bottom"), box("w + 0.2", "deep + 0.16", 0.1, [0, "0 - deep - 0.16", "0 - d / 2 - 0.05"], "wall_", ALL, when="lip"), box(0.1, "deep + 0.16", "d - bulge", [f"{sg} * (w / 2 + 0.05)", "0 - deep - 0.16", "0 - bulge / 2"], "wall_", ALL, count=2, hide="bottom top front back"),
     # the wall towards the house
     on("rail == 0", [pit_arc(band_("rr + 0.02", "rr + 0.1", "0", "0.84"), "wood", ALL), pit_arc(closed(["rr + 0.15", 0.84], ["rr + 0.15", 0.9], ["rr - 0.03", 0.9], ["rr - 0.03", 0.84]), "wood", MID), pit_arc([["rr + 0.12", 0], ["rr + 0.12", 0.12], ["rr + 0.1", 0.14]], "wood", NEAR), fan("np", "rr + 0.1", "180 + (k - (np - 1) / 2) * 54 / np", [box("pw_ - 0.2", 0.5, 0.02, [0, 0.24, 0.005], "wood", NEAR, hide="back"), box("pw_ - 0.32", 0.38, 0.012, [0, 0.3, 0.018], "wood", NEAR, hide="back")], zc="d / 2 - rr", inward=False)]),
     on("rail == 1", [pit_arc([["rr + 0.09", 0.86], ["rr + 0.09", 0.9], ["rr + 0.05", 0.9], ["rr + 0.05", 0.86], ["rr + 0.09", 0.86]], "brass", ALL), pit_arc([["rr + 0.065", 0.04], ["rr + 0.065", 0.84], ["rr + 0.05", 0.84], ["rr + 0.05", 0.04], ["rr + 0.065", 0.04]], "cloth_wine", ALL), fan("np + 1", "rr + 0.07", "180 + (k - np / 2) * 54 / np", [pole(0.022, 0.88, [0, 0, 0.0], "brass", MID, 6), box(0.1, 0.012, 0.1, [0, 0, 0], "brass", NEAR)], zc="d / 2 - rr", inward=False), fan("3 * np", "rr + 0.068", "180 + (k - (3 * np - 1) / 2) * 18 / np", [prism(0.012, [["0 - pw_ / 6", 0.05], ["0 - pw_ / 12", 0.05], ["0 - pw_ / 9", 0.83], ["0 - pw_ / 7", 0.83]], [0, 0, 0], "cloth_wine", NEAR)], zc="d / 2 - rr", inward=False)]),
     on("rail == 2", [pit_arc(band_("rr + 0.055", "rr + 0.069", "0.05", "0.9"), "glass_tint", ALL), pit_arc(closed(["rr + 0.09", 0.9], ["rr + 0.09", 0.93], ["rr + 0.035", 0.93], ["rr + 0.035", 0.9]), "steel_brushed", ALL), pit_arc(closed(["rr + 0.1", 0], ["rr + 0.1", 0.09], ["rr + 0.03", 0.09], ["rr + 0.03", 0]), "steel_brushed", MID)]),
     box(0.08, 0.84, SIDE, [f"{sg} * (w / 2 + 0.06)", 0, SIDE_Z], "wood", ALL, count=2, when="rail == 0"), box(0.18, 0.06, SIDE, [f"{sg} * (w / 2 + 0.06)", 0.84, SIDE_Z], "wood", MID, count=2, when="rail == 0"),
     box(0.05, 0.84, SIDE, [f"{sg} * (w / 2 + 0.06)", 0.05, SIDE_Z], "cloth_wine", ALL, count=2, when="rail == 1"), box(0.015, 0.86, SIDE, [f"{sg} * (w / 2 + 0.06)", 0.05, SIDE_Z], "glass_tint", ALL, count=2, when="rail == 2"), box(0.055, 0.04, SIDE, [f"{sg} * (w / 2 + 0.06)", 0.89, SIDE_Z], ["brass", "brass", "steel_brushed"], MID, count=2, pick="rail", when="rail > 0"),
     box(0.22, 0.94, 0.22, [f"{sg} * (w / 2 + 0.05)", 0, "d / 2 - bulge + 0.02"], ["wood", "lacquer_black", "steel_brushed"], ALL, count=2, pick="rail", round=0.006),
     # the edge of the stage, over the back of the pit
     on("lip", [box("w + 0.2", 0.1, "lap", [0, "stage - 0.1", "0 - d / 2 + lap / 2 - 0.1"], "oak_smoked", ALL, round=0.008), box("w + 0.2", 0.24, 0.05, [0, "stage - 0.34", "0 - d / 2 + lap - 0.15"], "wood", MID), box("w + 0.2", "stage - 0.1", 0.08, [0, 0, "0 - d / 2 - 0.06"], "wall_", ALL), box(0.1, "stage - 0.1", "lap - 0.1", [f"{sg} * (w / 2 + 0.05)", 0, "0 - d / 2 + lap / 2 - 0.1"], "wood", ALL, count=2), pole(0.05, "stage + deep - 0.1", ["0 - w / 2 + w * (i + 1) / (nc + 1)", "0 - deep", "0 - d / 2 + lap - 0.35"], "steel", NEAR, 6, count="nc")]),
     box("w + 0.2", 0.06, 0.24, [0, "stage - 0.06", "0 - d / 2 - 0.08"], "oak_smoked", ALL, when="!lip"),
     # who plays: they ride with the floor
     moves_("floor", [arc_of_desks(q) for q in range(RINGS)]), moves_("floor", cellos), moves_("floor", violins), moves_("floor", basses), moves_("floor", drums), moves_("floor", shifted_(0, "yf", "zd", rostrum))],
    dict(rr="1.10134 * w", bulge="0.12004 * w", yf="0 - deep", zd="d / 2 - 0.95", lap="min(1.3, d * 0.28)", np="max(3, round(w / 1.5))", pw_="rr * 54 * pi / 180 / np", nc="max(1, round(w / 3) - 1)", tall_="max(stage, 0.96, 1.9 - deep)"),
    cut=dict(w="w", d="d"), below=3.4, over=0.3, loose=True, clear=dict(front=1.2),
    moving=[dict(id="floor", name=two("Elevador do fosso", "Pit lift"), kind="slide", axis=[0, 1, 0], open="deep - 0.002", seconds=9, say=dict(pt=["Subir ao nível da plateia", "Descer"], en=["Raise to the house", "Lower"]), when="!lip")],
    lights=[dict(at=["(i - 2) * w / 5.5", "yf + 1.55", "zd - min(2.9, d * 0.45)"], count=5, lumens=420, kelvin=3000, moves="floor")],
    anchors=[anchor("conductor", "stand", [0, "yf + 0.21", "zd"], 180), anchor("player", "sit", ["1.95 * sin((i - 2) * 33 + 11)", "yf + 0.47", "zd - 1.95 * cos((i - 2) * 33 + 11)"], "0 - (i - 2) * 33 - 11", count=5)],
    facts=[fact("area", "Área do fosso", "Area of the pit", "w * d * 0.93", "m2")])

if __name__ == "__main__":
    save(pit)
