"""interior.culture, the observatory: a great refractor on its iron pier, and the dome over it. Drawn from the photographs of sheets/work/refs/telescope: 1 the whole,
from below; 2 the eye end; 3 the mount; 4 the dome from outside. The front (+z) is the side of the pier's doors; the tube hangs behind its head.
Everything of the instrument is told in lengths of the tube, from the crossing of its two axes. Usage: python3 tools/make.py public_sky.py"""
from public_kit import *

dot_ = lambda a, b: sum(p * q for p, q in zip(a, b))
cross_ = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
unit_ = lambda a: tuple(q / math.sqrt(dot_(a, a)) for q in a)
LAT, YAW = 50, 22  # how steep the polar axis is; how far it is turned to the right
rad_ = math.radians
AX = (math.sin(rad_(YAW)) * math.cos(rad_(LAT)), math.sin(rad_(LAT)), -math.cos(rad_(YAW)) * math.cos(rad_(LAT)))  # the polar axis: up and away
XQ, ZQ = (math.cos(rad_(YAW)), 0.0, math.sin(rad_(YAW))), (-math.sin(rad_(YAW)), 0.0, math.cos(rad_(YAW)))  # across the mount, and along its foot
DD_ = unit_(cross_(AX, unit_((-0.48, 0.87, 0.0))))  # the declination axis: square to the polar one and to where the tube points; the weights go up, to the right and forward
TT = unit_((-0.48, 0.87, 0.0))  # the tube: up and to the left
MIDONLY = [1, 1]
OFF_ = 0.1  # from the crossing of the axes to the tube


def frame_of(d):
    """Two directions square to d."""
    a = unit_(cross_(d, (0, 0, 1) if abs(d[2]) < 0.9 else (1, 0, 0)))
    return a, unit_(cross_(d, a))


L_ = lambda q: times("long", R4(q))
add_ = lambda *vs: tuple(sum(c) for c in zip(*vs))
by_ = lambda v_, k: tuple(q * k for q in v_)
TUBE0 = by_(DD_, -OFF_)
at__ = lambda p: [L_(p[0]), f"hh + {L_(p[1])}", L_(p[2])]
way = lambda d: [R4(math.degrees(math.acos(d[1]))), R4(math.degrees(math.atan2(d[0], d[2]))), 0]
ax = lambda pts, d, m, lv=NEAR, base=(0, 0, 0), **k: lathe([[L_(a), L_(b)] for a, b in pts], at__(base), m, lv, turn=way(d), **k)  # turned about the direction d; the outline is (radius, how far along)
round_pt = lambda base, d, s, r, a: add_(base, by_(d, s), by_(frame_of(d)[0], r * math.cos(math.radians(a))), by_(frame_of(d)[1], r * math.sin(math.radians(a))))
bar_ = lambda r, pts, m, lv=NEAR, sides=6, **k: part("tube", m, lv, [0, "hh", 0], points=[[L_(r * math.cos(2 * math.pi * q / sides)), L_(r * math.sin(2 * math.pi * q / sides))] for q in range(sides)], path=[[L_(c) for c in p] for p in pts], **k)
sq_ = lambda a, b, pts, m, lv=NEAR, **k: part("tube", m, lv, [0, "hh", 0], points=[[L_(-a), L_(-b)], [L_(a), L_(-b)], [L_(a), L_(b)], [L_(-a), L_(b)]], path=[[L_(c) for c in p] for p in pts], **k)


def spoked(base, d, s, r, m, spokes=8, wide=0.006, rim="lacquer_white", ticks=0, lv=MID):
    """A wheel on an axis: hub, spokes that thin outwards, a rim with its edge turned, the divisions of its circle."""
    out = [ax([[r - 0.0035, s - wide], [r, s - wide], [r, s + wide], [r - 0.0035, s + wide]], d, rim, lv, base), ax([[r - 0.0036, s - wide * 0.5], [r - 0.008, s - wide * 0.4], [r - 0.008, s + wide * 0.4], [r - 0.0036, s + wide * 0.5]][::-1], d, m, lv, base) if ticks else [], ax([[0.0, s - 0.008], [0.012, s - 0.007], [0.012, s + 0.007], [0, s + 0.008]], d, m, NEAR, base)]
    for q in range(spokes):
        a = 360 * q / spokes + 11
        out.append(sq_(0.0024, 0.0032, [round_pt(base, d, s, 0.011, a), round_pt(base, d, s, r - 0.006, a)], m, lv))
    out = flat_list(out)
    if ticks:
        for q in range(ticks):
            a = 360 * q / ticks
            out.append(sq_(0.0004, 0.0004, [round_pt(base, d, s + (wide * 0.2 if q % 5 else -wide * 0.2), r + 0.0002, a), round_pt(base, d, s + wide * 0.9, r + 0.0002, a)], "lacquer_black", NEAR))
    return out


# ------------------------------------------------------------------ the tube: thin at both ends, bands with their rivets, its cells
RAD = lambda s: 0.0305 - 0.0075 * max(0.0, (abs(s) - 0.02) / 0.48) ** 1.25 + (0.0015 if s > 0 else 0)
BANDS = [-0.22, -0.11, 0.11, 0.22, 0.34]
tube_line = [[RAD(s), s] for s in (-0.44, -0.33, -0.2, -0.05, 0.05, 0.2, 0.33, 0.465)]
up_wards = lambda pts: pts[::-1] if sum((a[0] + b[0]) * (b[1] - a[1]) for a, b in zip(pts, pts[1:])) < 0 else pts  # an outline is told from below upwards, or one would look through it
T = lambda pts, m, lv=NEAR, **k: ax(up_wards(pts), TT, m, lv, TUBE0, moves="dec", **k)
on_tube = lambda s, r, a: round_pt(TUBE0, TT, s, r, a)
B0 = math.degrees(math.atan2(dot_(frame_of(TT)[1], DD_), dot_(frame_of(TT)[0], DD_)))  # the angle at which the mount holds it


CLAMPS = (-0.415, -0.345)  # where two bands round the great tube hold the small ones
T_at = lambda s, r, a, pts, m: {**ax(pts, TT, m, NEAR, on_tube(s, r, a)), "moves": "dec"}  # a small wheel or knob whose axle runs along the tube


def finder(s0, s1, r, a, out):
    """A small telescope beside the great one: tube, brass eyepiece with its rings, dew cap, two brackets."""
    d0 = on_tube(0, out, a)
    A_ = lambda pts, m, lv=NEAR: ax(up_wards(pts), TT, m, lv, d0, moves="dec")
    return [A_([[0, s0 - 0.016], [0.0028, s0 - 0.016], [0.0042, s0 - 0.009], [r * 0.62, s0], [r * 0.7, s0 + 0.0145]], "brass"), A_([[r * 0.7, s0 + 0.012], [r, s0 + 0.018], [r, s1 - 0.025], [r * 1.22, s1 - 0.023], [r * 1.22, s1], [0, s1 - 0.003]], "tube_", MID),
            *[q for s in CLAMPS for q in (A_([[r - 0.0002, s - 0.0045], [r + 0.0026, s - 0.0035], [r + 0.0026, s + 0.0035], [r - 0.0002, s + 0.0045]], "pier"), sq_(0.0035, 0.003, [on_tube(s, RAD(s) - 0.001, a), on_tube(s, out - r, a)], "pier", moves="dec"))]]


tube_ = [
    T(tube_line, "tube_", ALL), *[T([[RAD(s) - 0.0002, s - 0.0045], [RAD(s) + 0.0016, s], [RAD(s) - 0.0002, s + 0.0045]], "tube_") for s in BANDS],
    # the far end: the cell of the lens in its square collar with the shutter's frame
    T([[RAD(0.465), 0.462], [0.0265, 0.463], [0.0275, 0.467], [0.0275, 0.492], [0.0262, 0.496], [0.0225, 0.496], [0.022, 0.489]], "tube_", MID), T([[0.022, 0.4885], [0.012, 0.4905], [0, 0.4912]], "glass_blue"), *[q for w in (45, 135, 225, 315) for q in (sq_(0.0035, 0.0035, [on_tube(0.482, 0.0395, w), on_tube(0.482, 0.0395, w + 90)], "pier", MID, moves="dec"), sq_(0.0022, 0.0022, [on_tube(0.482, 0.027, w), on_tube(0.482, 0.039, w)], "pier", moves="dec"))], *[sq_(0.0022, 0.0022, [on_tube(0.473, 0.0272, w), on_tube(0.473, 0.0375, w)], "pier", moves="dec") for w in (0, 90, 180, 270)],
    # the eye end: a turned flange with openings in its face, a stepped brass focuser with its milled wheels, the eyepiece, the great ring for the hands
    T([[RAD(-0.44), -0.435], [0.034, -0.437], [0.034, -0.446], [0.0295, -0.45], [0.0295, -0.461], [0.0365, -0.4635], [0.0365, -0.4715], [0.019, -0.472]], "tube_", MID), *[{**ax([[0.0045, -0.4714], [0, -0.4726]][::-1], TT, "graphite", NEAR, tuple(a - b for a, b in zip(on_tube(0, 0.028, w), (0, 0, 0)))), "moves": "dec"} for w in range(0, 360, 60)], T([[0.0294, -0.4585], [0.0312, -0.4555], [0.0294, -0.4525]], "brass"),
    T([[0.0205, -0.471], [0.0205, -0.482], [0.0165, -0.4835], [0.0178, -0.4915], [0.0116, -0.505], [0.0116, -0.519], [0.0129, -0.5215], [0.0068, -0.5395]], "brass", NEAR), T([[0.0205, -0.471], [0.0172, -0.49], [0.0116, -0.505], [0.0125, -0.522], [0.0068, -0.5475]], "brass", MIDONLY), T([[0.006, -0.539], [0.0082, -0.5425], [0.0082, -0.5475], [0, -0.548]], "lacquer_black"), T([[0.0115, -0.5165], [0.0127, -0.5125], [0.0115, -0.5085]], "steel"),
    T([[0.0545, -0.4925], [0.0562, -0.4905], [0.0545, -0.4885], [0.0528, -0.4905], [0.0545, -0.4925]], "lacquer_white", NEAR), *[bar_(0.0012, [on_tube(-0.4905, 0.053, w), on_tube(-0.468, 0.0365, w)], "lacquer_white", sides=6, moves="dec") for w in range(20, 380, 60)],
    *[q for w in (100, 280) for q in (bar_(0.0013, [on_tube(-0.4965, 0.012, w), on_tube(-0.4965, 0.031, w)], "steel", sides=6, moves="dec"), {**ax([[0.0, -0.0018], [0.0076, -0.0012], [0.0076, 0.0012], [0, 0.0018]], unit_(tuple(u - z for u, z in zip(on_tube(0, 1, w), on_tube(0, 0, w)))), "brass", NEAR, on_tube(-0.4965, 0.031, w)), "moves": "dec"})],
    *[T([[RAD(s) - 0.0003, s - 0.005], [RAD(s) + 0.0022, s - 0.0035], [RAD(s) + 0.0022, s + 0.0035], [RAD(s) - 0.0003, s + 0.005]], "pier") for s in CLAMPS], *[T([[RAD(s) + 0.0022, s - 0.0045], [RAD(s) + 0.0022, s + 0.0045]], "pier", MIDONLY) for s in CLAMPS], finder(-0.51, -0.24, 0.0095, B0 + 118, 0.0525), finder(-0.495, -0.31, 0.0064, B0 + 180, 0.047), finder(-0.485, -0.35, 0.0052, B0 + 236, 0.045),
    # rods that work the clamps from the eye end, along the tube to the mount, with a wheel at the end of each; two boxes of instruments and their leads
    *[bar_(0.0011, [on_tube(-0.478, RAD(-0.45) + 0.0135, B0 + w), on_tube(-0.2, RAD(-0.2) + 0.006, B0 + w), on_tube(-0.03, RAD(0) + 0.0045, B0 + w)], "steel", sides=5, moves="dec") for w in (-24, 24)], *[sq_(0.0013, 0.0013, [on_tube(s, RAD(s) - 0.001, B0 + w), on_tube(s, RAD(s) + 0.0095 * abs(s) / 0.38 + 0.003, B0 + w)], "brass", moves="dec") for s in (-0.38, -0.2) for w in (-24, 24)], *[T_at(-0.481, RAD(-0.45) + 0.0135, B0 + w, [[0, -0.0012], [0.0095, -0.0006], [0.0095, 0.0006], [0, 0.0012]], "lacquer_black") for w in (-24, 24)],
    sq_(0.0095, 0.012, [on_tube(-0.43, RAD(-0.42) + 0.0115, B0 - 74), on_tube(-0.375, RAD(-0.4) + 0.0115, B0 - 74)], "pier", MID, moves="dec"), sq_(0.007, 0.007, [on_tube(-0.425, RAD(-0.42) + 0.0065, B0 + 62), on_tube(-0.395, RAD(-0.4) + 0.0065, B0 + 62)], "weight_", MID, moves="dec"), bar_(0.0014, [on_tube(-0.43, RAD(-0.42) + 0.012, B0 - 74), on_tube(-0.455, 0.037, B0 - 66), on_tube(-0.47, 0.036, B0 - 50)], "lacquer_black", sides=5, moves="dec")]


# ------------------------------------------------------------------ the two axes: saddle, declination shaft with its circle and weights; polar shaft with its wheels
H = lambda pts, d, m, lv=NEAR, base=(0, 0, 0): ax(up_wards(pts), d, m, lv, base, moves="hour")
hour_ = lambda parts: [{**p, "moves": "hour"} for p in flat_list(parts)]
axes_ = [
    {**ax([[0.0, -OFF_ + 0.022], [0.03, -OFF_ + 0.024], [0.03, -OFF_ + 0.03], [0.021, -OFF_ + 0.036], [0.019, -OFF_ + 0.044], [0.024, -OFF_ + 0.046], [0.024, -OFF_ + 0.052], [0, -OFF_ + 0.052]], DD_, "pier", NEAR), "moves": "dec"}, {**ax([[0.0, -OFF_ + 0.022], [0.03, -OFF_ + 0.026], [0.021, -OFF_ + 0.052], [0, -OFF_ + 0.052]], DD_, "pier", MIDONLY), "moves": "dec"}, *[T([[RAD(s) + 0.0001, s - 0.005], [RAD(s) + 0.0028, s - 0.0045], [RAD(s) + 0.0028, s + 0.0045], [RAD(s) + 0.0001, s + 0.005]], "pier", MID) for s in (-0.027, 0.027)], *[sq_(0.006, 0.004, [on_tube(s, RAD(0) + 0.001, B0), on_tube(s * 0.5, OFF_ - 0.062, B0)], "pier", moves="dec") for s in (-0.027, 0.027)],
    H([[0.0165, -0.052], [0.0165, 0.045], [0.0135, 0.05], [0.0135, 0.108], [0.0095, 0.111], [0.0095, 0.19], [0.0055, 0.192], [0.0035, 0.216], [0, 0.216]], DD_, "shaft_", NEAR), H([[0.0165, -0.052], [0.0165, 0.045], [0.0135, 0.108], [0.0045, 0.216], [0, 0.216]], DD_, "shaft_", MIDONLY), H([[0.0168, 0.016], [0.0225, 0.018], [0.0225, 0.03], [0.0168, 0.032]], DD_, "pier"),
    hour_(spoked((0, 0, 0), DD_, 0.088, 0.082, "wheel_red", 8, 0.0065, "lacquer_white", 36)), hour_(spoked((0, 0, 0), DD_, 0.055, 0.046, "wheel_red", 8, 0.005, "wheel_red")),
    *[H([[0.0095, a], [0.0252, a + 0.001], [0.0255, a + 0.0085], [0.0236, a + 0.0098], [0.0255, a + 0.0111], [0.0255, a + 0.017], [0.0095, a + 0.0195]], DD_, "weight_", NEAR) for a in (0.114, 0.139)], H([[0.0095, 0.165], [0.0215, 0.167], [0.0215, 0.182], [0.0095, 0.184]], DD_, "weight_"), H([[0.0095, 0.115], [0.025, 0.115], [0.025, 0.16], [0.021, 0.16], [0.021, 0.184], [0, 0.184]], DD_, "weight_", MIDONLY), bar_(0.0014, [by_(DD_, 0.215), by_(DD_, 0.226)], "steel", moves="hour"),
    H([[0, 0.084], [0.05, 0.084], [0.05, 0.092], [0, 0.092]], DD_, "wheel_red", FAR), H([[0, 0.112], [0.024, 0.112], [0.024, 0.184], [0, 0.184]], DD_, "weight_", FAR), H([[0, -0.166], [0.048, -0.166], [0.048, -0.146], [0, -0.146]], AX, "lacquer_white", FAR),
    # polar shaft
    H([[0.0, 0.034], [0.018, 0.034], [0.02, 0.0]][::-1], AX, "pier", MID), H([[0.0125, -0.175], [0.0125, -0.02], [0.019, -0.016], [0.02, 0.0]], AX, "shaft_", NEAR), H([[0, -0.178], [0.009, -0.178], [0.0125, -0.175]], AX, "shaft_"),
    hour_(spoked((0, 0, 0), AX, -0.156, 0.05, "wheel_red", 8, 0.0095, "lacquer_white", 24)), hour_(spoked((0, 0, 0), AX, -0.137, 0.04, "graphite", 6, 0.004, "graphite"))]
# the casting that carries the polar shaft: two cheeks with an opening, bearings with their caps, the clockwork between them
PT = lambda s, up=0.0: (R4(-math.cos(rad_(LAT)) * s + math.sin(rad_(LAT)) * up), R4(math.sin(rad_(LAT)) * s + math.cos(rad_(LAT)) * up))  # (along its foot, up) of a point along the polar axis, `up` square to it
BASE_ = -0.155  # the platform, below the crossing of the axes
cheek_ = curved([(-0.012, BASE_), (0.115, BASE_), (0.115, BASE_ + 0.012, 0.004), (PT(-0.125, -0.022)[0], PT(-0.125, -0.022)[1], 0.012), (PT(-0.125, 0.018)[0], PT(-0.125, 0.018)[1], 0.012), (PT(-0.1, 0.018)[0], PT(-0.1, 0.018)[1], 0.006), (PT(-0.085, -0.004)[0], PT(-0.085, -0.004)[1], 0.01), (PT(-0.04, -0.004)[0], PT(-0.04, -0.004)[1], 0.012), (PT(-0.028, 0.022)[0], PT(-0.028, 0.022)[1], 0.01), (PT(-0.004, 0.022)[0], PT(-0.004, 0.022)[1], 0.014), (PT(-0.004, -0.028)[0], PT(-0.004, -0.028)[1], 0.01), (-0.02, -0.075, 0.03)], 4)
cheek_plain = acw_([(-0.012, BASE_), (0.115, BASE_), PT(-0.125, -0.022), PT(-0.125, 0.018), PT(-0.1, 0.018), PT(-0.085, -0.004), PT(-0.04, -0.004), PT(-0.028, 0.022), PT(-0.004, 0.022), PT(-0.004, -0.028), (-0.02, -0.075)])
eye_ = acw_(curved([(0.012, BASE_ + 0.02, 0.008), (0.06, BASE_ + 0.02, 0.008), (0.05, BASE_ + 0.05, 0.008), (0.012, BASE_ + 0.075, 0.012)], 5))
scaled_ = lambda pts: [[L_(a), L_(b)] for a, b in pts]
Q_ = lambda x, y, z: (x * XQ[0] + z * ZQ[0], y, x * XQ[2] + z * ZQ[2])  # a point of the mount, whose foot is turned
head_ = [box(L_(0.06), L_(0.15), L_(0.05), at__(Q_(0, -0.155, 0.02)), "pier", FAR), *[prism(L_(0.016), scaled_(line), at__(Q_(x, 0, 0)), "pier", lv, turn=[0, -90 - YAW, 0], **holes) for x in (-0.024, 0.024) for lv, line, holes in ((NEAR, cheek_, dict(holes=[scaled_(eye_)])), (MIDONLY, cheek_plain, {}))], box(L_(0.034), L_(0.02), L_(0.12), at__(Q_(0, -0.155, 0.05)), "pier", MID, turn=[0, -YAW, 0]), *[ax([[0.0128, s - 0.012], [0.024, s - 0.0095], [0.024, s + 0.0095], [0.0128, s + 0.012]], AX, "pier", MID) for s in (-0.016, -0.112)],
         # clockwork: a frame with two trains of wheels and the governor
         *[prism(L_(0.003), [[L_(a * r), L_(b * r)] for a, b in scallop_(1.0, 0.05, 14, 2)], at__(Q_(x, y, z)), "brass", NEAR, turn=[0, 90 - YAW, 0]) for x, y, z, r in ((0.006, -0.112, 0.036, 0.016), (-0.006, -0.12, 0.056, 0.011), (0.004, -0.098, 0.02, 0.009))], box(L_(0.03), L_(0.03), L_(0.022), at__(Q_(0, -0.135, 0.028)), "graphite", NEAR, turn=[0, -YAW, 0]), bar_(0.002, [Q_(-0.02, -0.112, 0.036), Q_(0.02, -0.112, 0.036)], "steel"), bar_(0.002, [Q_(-0.02, -0.12, 0.056), Q_(0.02, -0.12, 0.056)], "steel"),
         # hand wheels on the right cheek
         *[q for y, z, r in ((-0.1, 0.045, 0.013), (-0.128, 0.09, 0.009)) for q in (ax([[r - 0.0012, -0.001], [r + 0.0012, -0.001], [r + 0.0004, 0.0014], [r - 0.0012, -0.001]], XQ, "graphite", NEAR, Q_(0.041, y, z)), bar_(0.0012, [Q_(0.03, y, z), Q_(0.043, y, z)], "steel"), *[bar_(0.0007, [Q_(0.041, y - r * co(a), z - r * si(a)), Q_(0.041, y + r * co(a), z + r * si(a))], "graphite", sides=4) for a in (0, 60, 120)])]]

# ------------------------------------------------------------------ the pier: four riveted faces that lean in, bands, framed panels; the platform with its railing; the spiral stair
WT, WB, DT, DB = "(0.064 * long + 0.14)", "(0.08 * long + 0.18)", "(0.05 * long + 0.1)", "(0.062 * long + 0.14)"  # half widths and half depths, at the head and at the foot
ZP = "(0.035 * long + 0.08)"  # the pier stands forward of the crossing, so that the tube clears it
half_w, half_d = (lambda u: f"lerp({WB}, {WT}, {u})"), (lambda u: f"lerp({DB}, {DT}, {u})")
quad = lambda pts, m, lv=MID, thick=0.03: sheet(thick, pts, [0, 0, ZP], m, lv)
y_ = lambda u: f"hq * {u}"
corner_ = lambda u, sx_, sz_, more=0.0: [f"{sx_} * ({half_w(u)} + {more})", y_(u), f"{sz_} * ({half_d(u)} + {more})"]
angle_bar = lambda sx_, sz_: part("tube", "pier", MID, [0, 0, ZP], points=[[-0.045, -0.045], [0.045, -0.045], [0.045, 0.045], [-0.045, 0.045]], path=[corner_(0, sx_, sz_, 0.0), corner_(1, sx_, sz_, 0.0)])
belt_ = lambda u, h, more, lv=MID: prism(h, [[f"0 - ({half_w(u)} + {more})", f"0 - ({half_d(u)} + {more})"], [f"{half_w(u)} + {more}", f"0 - ({half_d(u)} + {more})"], [f"{half_w(u)} + {more}", f"{half_d(u)} + {more}"], [f"0 - ({half_w(u)} + {more})", f"{half_d(u)} + {more}"]], [0, y_(u), ZP], "pier", lv, turn=[-90, 0, 0])
SLOPE = f"atan2({DB} - {DT}, hq)"
on_face = lambda u0, u1, share, more, deep, m, lv=NEAR, holes=None, r=0.07: prism(deep, [[f"{c} * ({half_w(R4((u0 + u1) / 2))} * {share}) + {R4(dx)}", f"{s} * (hq * {R4((u1 - u0) / 2)}) + {R4(dy)}"] for c, s, dx, dy in ROUNDED(r)], [0, y_(R4((u0 + u1) / 2)), f"{ZP} + {half_d(R4((u0 + u1) / 2))} + {more}"], m, lv, turn=[f"0 - {SLOPE}", 0, 0], **({"holes": [[[f"{c} * ({half_w(R4((u0 + u1) / 2))} * {share} - {holes}) + {R4(dx)}", f"{s} * (hq * {R4((u1 - u0) / 2)} - {holes}) + {R4(dy)}"] for c, s, dx, dy in ROUNDED(r * 0.7)]]} if holes else {}))
ROUNDED = lambda r: [(c, s, r * (co(a) - 1 if c > 0 else co(a) + 1), r * (si(a) - 1 if s > 0 else si(a) + 1)) for c, s, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in (a0, a0 + 30, a0 + 60, a0 + 90)]
pier_ = [
    *[quad([corner_(0, -1, s), corner_(0, 1, s), corner_(1, 1, s), corner_(1, -1, s)][::s], "pier") for s in (1, -1)], *[quad([corner_(0, s, 1), corner_(0, s, -1), corner_(1, s, -1), corner_(1, s, 1)][::s], "pier") for s in (1, -1)],
    prism(f"2 * {half_d(0.5)}", [[f"0 - {WB}", 0], [WB, 0], [WT, "hq"], [f"0 - {WT}", "hq"]], [0, 0, ZP], "pier", FAR),
    *[angle_bar(a, b) for a in (1, -1) for b in (1, -1)], belt_(0.0, 0.3, 0.09, ALL), belt_(0.02, 0.28, 0.05), *[belt_(u, 0.1, 0.06) for u in (0.36, 0.66)],
    # three framed panels on the front: a door below, a plate, a screen of fine wire above; the maker's plate and a gauge
    *[q for u0, u1, sh in ((0.07, 0.32, 0.6), (0.4, 0.62, 0.64)) for q in (on_face(u0, u1, sh, 0.022, 0.03, "pier", MID), on_face(u0 + 0.012, u1 - 0.012, sh - 0.07, 0.04, 0.012, "pier", NEAR, r=0.05))], on_face(0.74, 0.93, 0.64, 0.03, 0.04, "pier", MID, 0.05), on_face(0.755, 0.915, 0.58, 0.022, 0.008, "graphite", MID), *[box(f"{half_w(0.84)} * 1.12", 0.035, 0.012, [0, y_(R4(0.775 + 0.033 * q)), f"{ZP} + {half_d(R4(0.775 + 0.033 * q))} + 0.03"], "steel", NEAR, hide="left right back") for q in range(4)], on_face(0.69, 0.715, 0.24, 0.024, 0.02, "brass", NEAR, r=0.01), box(0.03, 0.1, 0.03, [f"{half_w(0.2)} * 0.45", y_(0.2), f"{ZP} + {half_d(0.2)} + 0.06"], "brass", NEAR),
    *[box(0.024, 0.024, 0.012, [f"{half_w(u)} * {R4(-0.86 + 1.72 * q / 7)}", y_(u) + " - 0.012", f"{ZP} + {half_d(u)} + 0.02"], "pier", NEAR, hide="back") for u in (0.342, 0.4, 0.642, 0.7) for q in range(8)], *[box(0.02, 0.02, 0.012, [f"{half_w(R4(0.05 + 0.92 * q / 15))} * {s} - {s} * 0.085", y_(R4(0.05 + 0.92 * q / 15)), f"{ZP} + {half_d(R4(0.05 + 0.92 * q / 15))} + 0.022"], "pier", NEAR, hide="back") for s in (1, -1) for q in range(1, 16, 2)]]
PX_, PF, PB = f"({WT} + 0.62)", f"({ZP} + {DT} + 0.6)", f"({ZP} - {DT})"  # the platform: how far to the sides, to the front, to the back
plan_ = lambda g=0.0: [[f"0 - {PX_} - {g}", f"0 - {PB}"], [f"0 - {PX_} - {g}", f"0.32 - {PF} - {g} + 0.0"], [f"0.094 - {PX_} - {g}", f"0.094 - {PF} - {g}"], [f"0.32 - {PX_} - {g}", f"0 - {PF} - {g}"], [f"{PX_} - 0.32 + {g}", f"0 - {PF} - {g}"], [f"{PX_} - 0.094 + {g}", f"0.094 - {PF} - {g}"], [f"{PX_} + {g}", f"0.32 - {PF} - {g}"], [f"{PX_} + {g}", f"0 - {PB}"]]
GAP_ = "(0.045 * long + 0.14)"  # on either side of the mount, which closes the middle of the back
SR, SXC, SZC = 0.68, f"(0 - {PX_} - 0.66)", f"({PB} + 0.4)"  # the stair: its radius, where its post stands
RAIL = [[f"0 - {PX_} + 0.05", f"{PB} + 0.8"], [f"0 - {PX_} + 0.05", f"{PF} - 0.32"], [f"0.14 - {PX_}", f"{PF} - 0.14"], [f"0.32 - {PX_}", f"{PF} - 0.05"], [f"{PX_} - 0.32", f"{PF} - 0.05"], [f"{PX_} - 0.14", f"{PF} - 0.14"], [f"{PX_} - 0.05", f"{PF} - 0.32"], [f"{PX_} - 0.05", f"{PB} + 0.05"], [GAP_, f"{PB} + 0.05"]]
RAIL_A = [[f"0 - {GAP_}", f"{PB} + 0.05"], *[[a, b] for a, b in ([f"0 - {PX_} + 0.05", f"{PB} + 0.05"], [f"0 - {PX_} + 0.05", f"{PB} + 0.8"])]]
RAIL_B = [[f"0 - {GAP_}", f"{PB} + 0.05"], [f"0 - {PX_} + 0.05", f"{PB} + 0.05"], [SXC, f"{PB} + 0.05"]]
platform_ = [
    prism(0.05, plan_(), [0, "hq - 0.025", 0], "tread_dark_", MID, turn=[-90, 0, 0]), prism(0.012, plan_(-0.02), [0, "hq + 0.004", 0], "tread_bright", ALL, turn=[-90, 0, 0]), part("tube", "pier", ALL, [0, "hq", 0], points=[[0, -0.2], [0.02, -0.2], [0.02, 0.02], [0, 0.02]], path=[[a, 0, f"0 - ({b})"] for a, b in plan_(0.012)]), part("tube", "pier", NEAR, [0, "hq", 0], points=[[0.02, -0.03], [0.05, -0.02], [0.05, 0.01], [0.02, 0.02]], path=[[a, 0, f"0 - ({b})"] for a, b in plan_(0.012)]),
    # brackets under it
    *[prism(0.03, [[0.0, -0.55], [0.03, -0.55], [0.56, -0.12], [0.56, -0.05], [0.0, -0.05]], [f"{WT} * {R4(x)}", "hq", f"{ZP} + {half_d(0.97)}"], "pier", MID, turn=[0, -90, 0]) for x in (-0.9, -0.3, 0.3, 0.9)], *[prism(0.03, [[0.0, -0.55], [0.03, -0.55], [0.58, -0.12], [0.58, -0.05], [0.0, -0.05]] if s > 0 else [[-0.03, -0.55], [0.0, -0.55], [0.0, -0.05], [-0.58, -0.05], [-0.58, -0.12]], [f"{s} * {half_w(0.97)}", "hq", f"{ZP} + {z} * {DT}"], "pier", MID) for s in (1, -1) for z in (-0.6, 0.6)],
    # railing: two rails, slim posts with their feet
    *[{**q, **({"when": c} if c else {})} for line, c in ((RAIL, None), (RAIL_B, "stair"), (RAIL_A, "!stair")) for q in (rod(0.019, [[a, 1.0, b] for a, b in line], "lacquer_white", at=(0, "hq", 0), lv=MID, sides=5), rod(0.012, [[a, 0.52, b] for a, b in line], "lacquer_white", at=(0, "hq", 0), lv=MID, sides=4))],
    *[q for a, b in (RAIL[0], RAIL[1], RAIL[3], [f"0 - {PX_} * 0.4", f"{PF} - 0.05"], [0, f"{PF} - 0.05"], [f"{PX_} * 0.4", f"{PF} - 0.05"], RAIL[4], RAIL[6], RAIL[7], RAIL[8], RAIL_B[0], RAIL_B[1]) for q in (rod(0.013, [[a, 0, b], [a, 1.0, b]], "lacquer_white", at=(0, "hq", 0), lv=MID, sides=4), box(0.05, 0.015, 0.05, [a, "hq + 0.008", b], "lacquer_white", NEAR, hide="bottom"))]]
far_ = [  # from afar: the railing in one line with five posts, the flare of the brackets, the collar of the lens, the brass of the eye end, the shaft that carries the weights, the rim of the great wheel
    rod(0.022, [[a, 1.0, b] for a, b in RAIL], "lacquer_white", at=(0, "hq", 0), lv=FAR, sides=3), *[rod(0.018, [[a, 0, b], [a, 1.0, b]], "lacquer_white", at=(0, "hq", 0), lv=FAR, sides=3) for a, b in (RAIL[0], RAIL[2], [0, f"{PF} - 0.05"], RAIL[5], RAIL[7])],
    prism(0.3, [[f"0 - {WT}", -0.55], [WT, -0.55], [f"{PX_} - 0.1", -0.05], [f"0.1 - {PX_}", -0.05]], [0, "hq", ZP], "pier", FAR), sq_(0.03, 0.03, [on_tube(0.468, 0, 0), on_tube(0.496, 0, 0)], "pier", FAR, moves="dec"), sq_(0.012, 0.012, [on_tube(-0.438, 0, 0), on_tube(-0.54, 0, 0)], "brass", FAR, moves="dec"),
    sq_(0.012, 0.012, [by_(DD_, -0.05), by_(DD_, 0.115)], "shaft_", FAR, moves="hour"), bar_(0.005, [round_pt((0, 0, 0), DD_, 0.088, 0.085, 45 * q) for q in range(9)], "lacquer_white", FAR, sides=3, moves="hour")]
A_OF = lambda i: f"(34 - 24 * (ns_ - 2 - {i}))"  # degrees from the front towards the right, so that the last tread comes to the edge of the landing
stair_ = on("stair", [
    # the landing: from the post to the edge of the platform, level with its floor
    prism(0.05, [[-0.12, -0.36], [0.68, -0.36], [0.68, 0.36], [-0.12, 0.36]], [SXC, "hq - 0.025", SZC], "stair_", MID, turn=[-90, 0, 0]), prism(0.05, [[0, -0.42], [0.04, -0.42], [0.6, -0.08], [0.6, 0], [0, 0]], [SXC, "hq - 0.05", SZC], "stair_", NEAR), box(0.03, 0.1, 0.72, [f"{SXC} - 0.12", "hq - 0.05", SZC], "stair_", NEAR),
    cyl(0.055, "hq + 1.02", [SXC, 0, SZC], "stair_", ALL), box(0.62, 0.05, 0.24, [f"{SXC} + 0.37 * sin(a_)", "hq * ((ns_ - 2) * i / 8 + 1) / ns_ - 0.05", f"{SZC} + 0.37 * cos(a_)"], "stair_", FAR, count=9, let=dict(a_=A_OF("(ns_ - 2) * i / 8")), turn=[0, "a_ - 90", 0], hide="left"), lathe([[0.055, 0], [0.075, 0.03], [0, 0.09]], [SXC, "hq + 1.02", SZC], "stair_", NEAR), cyl(0.2, 0.03, [SXC, 0, SZC], "stair_", NEAR),
    # treads: pierced wedges with a turned-up nose, each on its collar; a baluster to each
    *[prism(0.03, [[0.05, -0.05], [SR, -0.165], [R4(SR + 0.012), -0.08], [R4(SR + 0.016), 0.0], [R4(SR + 0.012), 0.08], [SR, 0.165], [0.05, 0.05]], [SXC, "hq * (i + 1) / ns_ - 0.03", SZC], "stair_", lv, count="ns_ - 1", let=dict(a_=A_OF("i")), turn=[-90, "a_ - 90", 0], holes=[[[R4(r0), R4(-0.03 - 0.12 * r0)], [R4(r0 + 0.09), R4(-0.03 - 0.12 * (r0 + 0.09))], [R4(r0 + 0.09), R4(0.03 + 0.12 * (r0 + 0.09))], [R4(r0), R4(0.03 + 0.12 * r0)]] for r0 in hs_]) for lv, hs_ in ((NEAR, (0.3,)),)], prism(0.03, [[0.05, -0.05], [SR, -0.16], [SR, 0.16], [0.05, 0.05]], [SXC, "hq * (i + 1) / ns_ - 0.03", SZC], "stair_", MIDONLY, count="ns_ - 1", let=dict(a_=A_OF("i")), turn=[-90, "a_ - 90", 0]),
    pole(0.075, 0.09, [SXC, "hq * (i + 1) / ns_ - 0.09", SZC], "stair_", NEAR, 8, count="ns_ - 1"), prism(0.02, [[0.05, -0.09], [0.6, -0.03], [0.6, 0.0], [0.05, 0.0]], [SXC, "hq * (i + 1) / ns_ - 0.045", SZC], "stair_", NEAR, count="ns_ - 1", let=dict(a_=A_OF("i")), turn=[0, "a_ - 90", 0]),
    rod(0.01, [[f"{SR - 0.03} * sin(a_)", 0, f"{SR - 0.03} * cos(a_)"], [f"{SR - 0.03} * sin(a_)", 0.95, f"{SR - 0.03} * cos(a_)"]], "stair_", at=(SXC, "hq * (i + 1) / ns_", SZC), lv=MID, sides=4, count="ns_ - 1", let=dict(a_=A_OF("i"))),
    *[part("tube", "lacquer_white", lv, [SXC, 0, SZC], points=[[R4(0.019 * co(q * 60)), R4(0.019 * si(q * 60))] for q in range(0, 6, 2 if lv == FAR else 1)], path=[[f"{SR - 0.03} * sin({A_OF(f'(ns_ - 2) * {R4(q / pn_)}')})", f"hq * ((ns_ - 2) * {R4(q / pn_)} + 1) / ns_ + 0.95", f"{SR - 0.03} * cos({A_OF(f'(ns_ - 2) * {R4(q / pn_)}')})"] for q in range(pn_ + 1)]) for pn_, lv in ((36, NEAR), (14, MIDONLY), (9, FAR))],
    rod(0.019, [[f"{SXC} + {SR - 0.03} * sin(34)", "0.95 - hq / ns_", f"{SZC} + {SR - 0.03} * cos(34)"], [f"{SXC} + {SR - 0.03} * sin(52)", 0.985, f"{SZC} + {SR - 0.03} * cos(52)"], [RAIL[0][0], 1.0, RAIL[0][1]]], "lacquer_white", at=(0, "hq", 0), lv=MID, sides=6)])

# ------------------------------------------------------------------ the dome (photograph 4): sheets with their seams on two caps, the slit between curved rails, a gallery, a brick drum with an arcade
DY = "hh - 0.04 * long"  # its middle, on the axis of the tube's swing
belt = lambda r, half, sweep_, start, m, lv=MID, thick=0.05, x="0", **k: lathe(closed([r, f"0 - ({half})"], [r, half], [f"{r} - {thick}", half], [f"{r} - {thick}", f"0 - ({half})"]), [x, "dy_", 0], m, lv, sweep=sweep_, turn=[0, start, -90], **k)
CAPT = [q / 10 for q in range(11)]
arc_pt = lambda r, q, s: [f"{r} * cos(a0 + (90 - a0) * {R4(q)})", f"{s} * {r} * sin(a0 + (90 - a0) * {R4(q)})"]
def cap_(s, r, thick, m, q_=1):
    """One half of the sphere's shell, `thick` metres of it, turned out of its outline about the axis that lies across the slit. It is closed all round: an open one would be given a flat lid at the horizon."""
    out, back = [arc_pt(r, q, s) for q in CAPT], [arc_pt(f"({r} - {thick})", q, s) for q in CAPT[::-1]]
    ring_ = out + back
    return lathe((ring_ if s > 0 else ring_[::-1]) + [(ring_ if s > 0 else ring_[::-1])[0]], [0, "dy_", 0], m, ALL, sweep=180, turn=[0, 90, -90], moves="dome")
HALF_S = "(sw / 2 - 0.02)"  # the arches of the slit stand here


def meridians(r_, wide, deep, m, many, lv):
    """`many` ribs on each half, each in an upright plane through the middle, told from the slit down to the ring: told from the ring its first stretch would stand upright and the section would not
    look away from the middle. `deep`: how far it stands out of the sheet (or into the room)."""
    a = f"(180 * (i % {many} + 0.5) / {many})"
    let = dict(ma_=a, ms_="sin(ma_)", mc_="cos(ma_)", mk_=f"min(0.9999, {HALF_S} / ({r_} * ms_))", me_="atan2(sqrt(1 - mk_ * mk_), mk_)", sd_=f"i < {many} ? 1 : -1")
    lo, hi = (0, deep) if deep > 0 else (deep, 0)
    at = lambda q: f"(me_ * {R4(1 - q / 10)})"
    return part("tube", m, lv, [0, "dy_", 0], points=[[-wide, lo], [wide, lo], [wide, hi], [-wide, hi]], path=[[f"sd_ * {r_} * cos({at(q)}) * ms_", f"{r_} * sin({at(q)})", f"{r_} * cos({at(q)}) * mc_"] for q in range(11)], let=let, count=2 * many, when="me_ > 20", moves="dome")


def ring_at(s, e, r_, wide, deep, m, lv):
    """A level ring on one half, at `e` degrees above the horizon, from one end of the slit round to the other."""
    lo, hi = (0, deep) if deep > 0 else (deep, 0)
    a = lambda q: f"(ra_ + (180 - 2 * ra_) * {R4(q / 18)})"
    pts = [[lo, -wide], [hi, -wide], [hi, wide], [lo, wide]]
    return part("tube", m, lv, [0, f"dy_ + {r_} * {si(e)}", 0], points=pts if s > 0 else [[-x, y] for x, y in pts][::-1], path=[[f"{s} * {r_} * {co(e)} * sin({a(q)})", 0, f"{r_} * {co(e)} * cos({a(q)})"] for q in range(19)], let=dict(rk_=f"min(0.9999, {HALF_S} / ({r_} * {co(e)}))", ra_="atan2(rk_, sqrt(1 - rk_ * rk_))"), moves="dome")


WALL_T = 0.45
AROUND = 96
round_the = lambda outline, y, m, lv=MID, r="ro": part("tube", m, lv, [0, y, 0], points=outline, path=[[f"{r} * {si(360 * q / AROUND)}", 0, f"{r} * {co(360 * q / AROUND)}"] for q in range(AROUND)] + [["0", 0, r]])  # an outline (outwards, up) carried round the whole drum
bays_ = lambda parts, r, y="0": fan("nb_", r, "90 + (k + 1) * 360 / (nb_ + 1)", parts, y=y, zc="0", inward=False)
PANE = lambda g: [[f"{g} - bw_ / 2", R4(g - 0.12)], [f"bw_ / 2 - {g}", R4(g - 0.12)], *[[f"(bw_ / 2 - {g}) * {co(180 * q / 16)}", f"ah + (bw_ / 2 - {g}) * {si(180 * q / 16)}"] for q in range(17)]]
SLIT = -100.5  # where the slit looks as it comes, from the front towards the right: there the line of sight of the tube leaves the dome, at every size within 6 cm


def aimed(parts):
    """What turns with the dome, told with the slit to the front, turned so that the slit stands where the tube points."""
    c, s, out = math.cos(rad_(SLIT)), math.sin(rad_(SLIT)), []
    times_ = lambda q, k: R4(q * k) if not isinstance(q, str) else f"({q}) * {R4(k)}"
    spin = lambda axis, a: (lambda k, n: [[k, -n, 0], [n, k, 0], [0, 0, 1]] if axis == 2 else [[k, 0, n], [0, 1, 0], [-n, 0, k]] if axis == 1 else [[1, 0, 0], [0, k, -n], [0, n, k]])(math.cos(rad_(a)), math.sin(rad_(a)))
    by = lambda a, b: [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
    for p in flat_list(parts):
        if p.get("moves") not in ("dome", "shutter"):
            out.append(p)
            continue
        x, y, z = p["at"]
        assert z == 0, "told about the middle"
        a, b, g = p.get("turn", [0, 0, 0])
        m = by(spin(1, SLIT), by(spin(2, g), by(spin(1, b), spin(0, a))))
        assert abs(m[2][0]) < 0.9999
        out.append({**p, "at": [times_(x, c), y, times_(x, -s)] if x != 0 else p["at"], "turn": [R4(math.degrees(math.atan2(m[2][1], m[2][2]))), R4(math.degrees(math.asin(-m[2][0]))), R4(math.degrees(math.atan2(m[1][0], m[0][0])))]})
    return out


observatory = on("dome", aimed([
    cap_(1, "rd", 0.05, "skin"), cap_(-1, "rd", 0.05, "skin"), cap_(1, "(rd - 0.06)", 0.06, "inner_"), cap_(-1, "(rd - 0.06)", 0.06, "inner_"),
    # seams outside and ribs inside: meridians that rise from the ring all round towards the top, rings that lie level; both end under the arches of the slit
    meridians("rd", 0.02, 0.035, "skin", 16, NEAR), meridians("(rd - 0.12)", 0.045, -0.12, "rib_", 12, NEAR), [ring_at(s, e, "rd", 0.018, 0.03, "skin", NEAR) for s in (1, -1) for e in (17, 34, 51, 66)], [ring_at(s, e, "(rd - 0.12)", 0.04, -0.1, "rib_", NEAR) for s in (1, -1) for e in (12, 27, 42, 57, 70)],
    # the beams of the slit, where all of these end; the band over the ring
    *[belt("rc - 0.03", 0.08, 180, 90, "rib_", MID, 0.22, x=f"{s} * (sw / 2 + 0.03)", moves="dome") for s in (1, -1)], moves_("dome", [lathe([["rd - 0.13", "dy_ + 0.05"], ["rd - 0.2", "dy_ + 0.02"], ["rd - 0.2", "dy_ - 0.02"], ["rd - 0.13", "dy_ - 0.05"], ["rd - 0.13", "dy_ - 0.43"]], [0, 0, 0], "rib_", MID)]),
    # beside the slit two curved rails; the closed back of it; the shutter, drawn back over the top
    *[belt("rc + 0.3", 0.07, 190, 85, "skin", MID, 0.42, x=f"{s} * (sw / 2 + 0.05)", moves="dome") for s in (1, -1)], belt("rc + 0.06", "sw / 2 + 0.02", 88, 88, "skin", ALL, 0.1, moves="dome"), belt("rc - 0.045", "sw / 2 + 0.02", 92, 86, "inner_", MID, 0.03, moves="dome"), belt("rc + 0.42", "sw / 2 + 0.16", 104, 82, "skin", MID, 0.05, moves="shutter"), belt("rc + 0.365", "sw / 2 + 0.1", 102, 83, "inner_", MID, 0.02, moves="shutter"), *[belt("rc + 0.44", 0.05, 104, 82, "skin", NEAR, 0.16, x=f"{s} * (sw / 2 + 0.15)", moves="shutter") for s in (1, -1)], *[belt("rc + 0.445", 0.02, 104, 82, "skin", NEAR, 0.03, x=f"{s} * sw / 6", moves="shutter") for s in (1, -1)],
    moves_("dome", [lathe(closed(["rd + 0.06", "dy_ - 0.436"], ["rd + 0.06", "dy_ - 0.06"], ["rd + 0.01", "dy_ + 0.02"], ["rd - 0.12", "dy_ + 0.02"], ["rd - 0.12", "dy_ - 0.436"]), [0, 0, 0], "skin", MID)]),
    # the drum: brick, a plinth, the arcade between two cornices, the gallery with its pierced parapet
    lathe(closed(["ro", 0], ["ro", "wh"], [f"ro - {WALL_T}", "wh"], [f"ro - {WALL_T}", 0]), [0, 0, 0], "wall_", ALL, sweep="360 - 2 * da", turn=[0, "da", 0]), prism(WALL_T, [["-0.85", 2.6], ["0.85", 2.6], ["0.85", "wh"], ["-0.85", "wh"]], [f"ro - {WALL_T / 2}", 0, 0], "wall_", ALL, turn=[0, 90, 0]),
    lathe([["ro + 0.1", 0], ["ro + 0.1", 0.7], ["ro + 0.04", 0.8], ["ro - 0.01", 0.8]], [0, 0, 0], "trim_", MID, sweep="360 - 2 * da", turn=[0, "da", 0]), lathe([["ro - 0.01", "ya - 0.22"], ["ro + 0.08", "ya - 0.2"], ["ro + 0.1", "ya - 0.1"], ["ro + 0.16", "ya - 0.06"], ["ro + 0.16", "ya"], ["ro - 0.01", "ya"]], [0, 0, 0], "trim_", MID, sweep="360 - 2 * da", turn=[0, "da", 0]),
    round_the([[-0.3, -0.36], [0.1, -0.34], [0.12, -0.24], [0.2, -0.21], [0.3, -0.14], [0.34, -0.12], [0.34, 0], [-0.3, 0]], "wh", "trim_", MID), lathe([["ro + 0.3", "wh - 0.2"], ["ro + 0.34", "wh"], ["rd - 0.2", "wh"]], [0, 0, 0], "trim_", ALL),
    bays_([prism(0.12, [["0 - bw_ / 2", 0], ["0 - bw_ / 2 + 0.16", 0], ["0 - bw_ / 2 + 0.16", "ah"], *[[f"(0.16 - bw_ / 2) * {co(180 * q / 24)}", f"ah + (bw_ / 2 - 0.16) * {si(180 * q / 24)}"] for q in range(1, 24)], ["bw_ / 2 - 0.16", "ah"], ["bw_ / 2 - 0.16", 0], ["bw_ / 2", 0], ["bw_ / 2", "wh - 0.36 - ya"], ["0 - bw_ / 2", "wh - 0.36 - ya"]], [0, 0, 0.055], "wall_", NEAR), prism(0.12, [["0 - bw_ / 2", 0], ["0 - bw_ / 2 + 0.16", 0], ["0 - bw_ / 2 + 0.16", "ah"], *[[f"(0.16 - bw_ / 2) * {co(180 * q / 6)}", f"ah + (bw_ / 2 - 0.16) * {si(180 * q / 6)}"] for q in range(1, 6)], ["bw_ / 2 - 0.16", "ah"], ["bw_ / 2 - 0.16", 0], ["bw_ / 2", 0], ["bw_ / 2", "wh - 0.36 - ya"], ["0 - bw_ / 2", "wh - 0.36 - ya"]], [0, 0, 0.055], "wall_", [1, 1]), part("tube", "trim_", NEAR, [0, 0, 0.12], points=[[0, -0.03], [0.09, -0.03], [0.09, 0.03], [0, 0.03]], path=[[f"(0.16 - bw_ / 2) * {co(180 * q / 24)}", f"ah + (bw_ / 2 - 0.16) * {si(180 * q / 24)}", 0] for q in range(25)]), box(0.2, 0.12, 0.2, ["0 - bw_ / 2 + 0.08", "ah - 0.12", 0.08], "trim_", NEAR), cyl(0.07, "ah - 0.3", ["0 - bw_ / 2 + 0.08", 0.18, 0.13], "trim_", NEAR, top=0.06), box(0.2, 0.18, 0.2, ["0 - bw_ / 2 + 0.08", 0, 0.1], "trim_", NEAR),
           prism(0.03, [["0 - bw_ / 2 + 0.36", 0.25], ["bw_ / 2 - 0.36", 0.25], ["bw_ / 2 - 0.36", "ah"], *[[f"(bw_ / 2 - 0.36) * {co(180 * q / 16)}", f"ah + (bw_ / 2 - 0.36) * {si(180 * q / 16)}"] for q in range(1, 16)], ["0 - bw_ / 2 + 0.36", "ah"]], [0, 0, 0.012], "lacquer_graphite", MID, when="k % 3 == 1"), box(0.05, "ah - 0.25 + bw_ / 2 - 0.36", 0.03, [0, 0.25, 0.035], "trim_", NEAR, when="k % 3 == 1"), box("bw_ - 0.72", 0.05, 0.03, [0, "ah - 0.02", 0.035], "trim_", NEAR, when="k % 3 == 1")], "ro", "ya"),
    # the same windows from inside, and the floor
    fan("nb_", f"ro - {WALL_T}", "90 + (k + 1) * 360 / (nb_ + 1)", [prism(0.08, PANE(0.3), [0, 0, 0.0], "trim_", MID, when="k % 3 == 1", holes=[PANE(0.4)]), prism(0.03, PANE(0.38), [0, 0, 0.0], "opal_glass", MID, when="k % 3 == 1"), box(0.05, "ah - 0.28 + bw_ / 2 - 0.4", 0.05, [0, 0.28, 0.01], "trim_", NEAR, when="k % 3 == 1"), box("bw_ - 0.8", 0.05, 0.05, [0, "ah - 0.02", 0.01], "trim_", NEAR, when="k % 3 == 1")], y="ya", zc="0"),
    fan("ng_", "ro + 0.24", "(k + 0.5) * 360 / ng_", [prism(0.03, [["0 - gw_ / 2", 0.02], ["gw_ / 2", 0.02], ["gw_ / 2", 0.88], ["0 - gw_ / 2", 0.88]], [0, 0, 0], "trim_", NEAR, holes=[[[f"gw_ * {R4(c + 0.095 * co(a))}", R4(0.46 + 0.28 * si(a))] for a in range(0, 360, 18)] for c in (-0.375, -0.125, 0.125, 0.375)]), box(0.1, 0.98, 0.12, ["0 - gw_ / 2", 0, 0], "trim_", NEAR), box("gw_", 0.8, 0.03, [0, 0.06, 0], "trim_", [1, 1], hide="left right")], y="wh", zc="0", inward=False), round_the([[0.16, 0.86], [0.33, 0.86], [0.33, 0.91], [0.3, 0.96], [0.19, 0.96], [0.16, 0.91]], "wh", "trim_", MID), round_the([[0.16, -0.01], [0.33, -0.01], [0.33, 0.1], [0.16, 0.1]], "wh", "trim_", NEAR),
    # the door, with its stone surround, on the right
    *[box(0.62, 2.6, 0.24, ["ro - 0.2", 0, f"{s} * 0.78"], "trim_", ALL) for s in (1, -1)], box(0.66, 0.3, 1.9, ["ro - 0.18", 2.45, 0], "trim_", ALL), prism(0.5, [[-1.05, 2.75], [1.05, 2.75], [0, 3.2]], ["ro - 0.12", 0, 0], "trim_", MID, turn=[0, 90, 0]), *[box(0.06, 2.4, 0.65, ["ro - 0.15", 0.03, f"{s} * 0.335"], "walnut_warm", ALL, moves=f"leaf{q}") for q, s in enumerate((1, -1))], *[box(0.02, 0.75, 0.44, ["ro - 0.112", R4(0.25 + 1.0 * j), f"{s} * 0.335"], "walnut", NEAR, moves=f"leaf{q}", round=0.008) for q, s in enumerate((1, -1)) for j in (0, 1)], box(0.9, 0.16, 2.2, ["ro + 0.4", 0, 0], "trim_", MID),
    prism(0.03, [[f"(ro - 0.4) * {co(a)}", f"(ro - 0.4) * {si(a)}"] for a in range(0, 360, 9)], [0, 0.015, 0], "oak_natural", MID, turn=[-90, 0, 0])]))

TOPS = f"hh + {L_(TUBE0[1] + 0.5 * TT[1])}"
scope = recipe("telescope", "Great telescope and its dome", M + "refractors of 6 to 19 m, the tube 15 to 19 times as long as the lens is wide, on iron piers of 3 to 13 m with a platform round the mount; domes of 8 to 27 m with a slit a seventh to a quarter of the diameter", ["dome ? 2 * ro + 1.2 : 0.72 * long", f"dome ? dy_ + rd + 0.44 : {TOPS} + 0.05 * long", "dome ? 2 * ro + 1 : 0.42 * long + 0.6"],
    [length("long", "Comprimento do tubo", "Length of the tube", 8, 5, 19, "x", at=["0 - 0.36 * long", "hh", 0]), length("hp", "Altura da plataforma", "Height of the platform", 4.2, 2.8, 13, "y", at=["0", "hq", "0"]), switch("dome", "Cúpula do observatório", "Observatory dome", False), switch("stair", "Escada caracol", "Spiral stair", True),
     stuff("pier", "Pilar e montagem", "Pier and mount", "pier_blue", "paint metal"), stuff("tube_", "Tubo", "Tube", "tube_white", "paint metal"), stuff("wheel_red", "Rodas", "Wheels", "enamel_orange", "paint metal"), stuff("skin", "Cúpula", "Dome", "silver_lacquer", "paint metal roofing sheet", "dome"), stuff("wall_", "Tambor", "Drum", "sandstone", "masonry wall stone wood", "dome"), stuff("trim_", "Cornijas", "Cornices", "limestone", "stone paint wall", "dome")],
    [tube_, axes_, head_, pier_, platform_, far_, stair_, observatory],
    dict(hq=f"max(hp, 0.345 * long + 1.05, dome ? 4.4 - 0.115 * long : 0)", hh=f"hq + 0.155 * long", ns_="max(8, round(hq / 0.21))", rd="0.58 * long + 1.0", ro="rd + 0.35", sw="0.17 * long + 0.5", a0="atan2(sw / 2, sqrt(rd * rd - sw * sw / 4))", rc="sqrt(rd * rd - sw * sw / 4)", dy_=DY, wh="dy_ - 0.44", da="atan2(0.7, ro - 0.2)", ya="max(1.6, min(wh - 2.1, wh - 0.2 * long - 1.1))", nb_="max(10, round(2 * pi * ro / 1.7) - 1)", bw_="2 * (ro + 0.12) * tan(180 / (nb_ + 1))", ah="max(0.6, wh - 0.36 - ya - bw_ / 2 - 0.12)", ng_="max(16, round(2 * pi * ro / 1.5))", gw_="2 * (ro + 0.24) * tan(180 / ng_)"),
    fixed="z", over=0.9, loose=True, clear=dict(front=0.8),
    moving=[dict(id="hour", name=two("Seguir as estrelas", "Follow the stars"), kind="hinge", axis=[R4(q) for q in AX], at=[0, "hh", 0], open=14, seconds=9), dict(id="dec", name=two("Apontar", "Aim"), kind="hinge", axis=[R4(q) for q in DD_], at=[0, "hh", 0], open=16, seconds=6, on="hour", say=dict(pt=["Subir ao zênite", "Voltar"], en=["Towards the zenith", "Back"])),
            dict(id="dome", name=two("Girar a cúpula", "Turn the dome"), kind="hinge", axis=[0, 1, 0], at=[0, 0, 0], open=360, seconds=60, loop=True, when="dome"), dict(id="shutter", name=two("Fenda", "Slit"), kind="hinge", axis=[R4(math.cos(rad_(SLIT))), 0, R4(-math.sin(rad_(SLIT)))], at=[0, "dy_", 0], open=88, seconds=9, on="dome", when="dome", say=dict(pt=["Fechar a fenda", "Abrir a fenda"], en=["Close the slit", "Open the slit"])), *[dict(id=f"leaf{q}", name=two("Porta", "Door"), kind="hinge", axis=[0, 1, 0], at=["ro - 0.12", 0, f"{s} * 0.66"], open=88 * s, seconds=1.2, when="dome") for q, s in enumerate((1, -1))]],
    lights=[dict(at=["(i == 0 ? -1 : 1) * (ro - 0.9)", 2.6, 0], count=2, lumens=900, kelvin=2700, when="dome")],
    anchors=[anchor("eye", "stand", [L_(TUBE0[0] - 0.5 * TT[0] + 0.03), 0, L_(TUBE0[2] - 0.5 * TT[2])], 270), anchor("platform", "stand", [0, "hq", f"{PF} - 0.35"], 180)], facts=[fact("tube", "Comprimento do tubo", "Length of the tube", "long", "m"), fact("aperture", "Abertura da lente", "Width of the lens", "0.044 * long", "m")])

if __name__ == "__main__":
    save(scope)
