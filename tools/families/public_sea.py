"""interior.culture: the great tank of an oceanarium, as a wall of water or with a tunnel through it. Usage: python3 tools/make.py public_sea.py --ways"""
import random
from public_kit import *

MIDONLY, AFAR = [1, 1], [1, 2]


def grown(parts, k):
    """Bodies told in plain numbers about one point, every measure times the formula `k`."""
    by = lambda q: 0 if q == 0 else f"{R4(q)} * {k}"
    out = []
    for p in flat_list(parts):
        q = {**p, "path": [[by(c) for c in w] for w in p["path"]]}
        if "points" in p:
            q["points"] = [[*[by(c) for c in w[:3]], *w[3:]] for w in p["points"]]
        if "radius" in p:
            q["radius"] = by(p["radius"])
        out.append(q)
    return out


body = lambda rows, m, lv=MID, n=12, steps_=2, **k: skin([[R4(x), R4(y), R4(z)] for x, y, z, *_ in rows], [[R4(c) for c in r[3:]] for r in rows], [0, 0, 0], m, lv, around=n, steps=steps_, **k)  # rows: the middle (x, y, z), then half width, up, down
fin = lambda rows, m, lv=NEAR, n=8, steps_=2, **k: body(rows, m, lv, n, steps_, hide=["bottom"], **k)  # rows from the root to the tip: the middle, half its thickness, how far it reaches to the front and behind
set_ = lambda parts, at, turn, **k: [{**p, "at": list(at), "turn": list(turn), **k} for p in flat_list(parts)]

# ------------------------------------------------------------------ a whale shark, one metre from the nose (+z) to the tips of its tail: the broad flat head, the great side fins, the ridge that ends in the tail
SPINE = [(0.504, 0.0, 0.002, 0.03, 0.004, 0.004), (0.502, 0.0, 0.003, 0.068, 0.014, 0.012), (0.494, 0.0, 0.003, 0.095, 0.029, 0.025), (0.47, 0.0, 0.003, 0.11, 0.041, 0.035), (0.43, 0.0, 0.003, 0.117, 0.05, 0.043), (0.36, 0.0, 0.002, 0.116, 0.058, 0.05), (0.24, 0.002, 0.0, 0.108, 0.074, 0.06), (0.1, 0.005, 0.0, 0.093, 0.082, 0.06),
         (-0.05, 0.006, 0.0, 0.074, 0.072, 0.05), (-0.18, 0.002, 0.004, 0.05, 0.052, 0.036), (-0.29, -0.008, 0.01, 0.028, 0.031, 0.022), (-0.37, -0.02, 0.016, 0.014, 0.019, 0.015)]


def ridge(s, a):
    """One of the ridges that run along its flanks, at `a` degrees over the side, half sunk in the body."""
    rows = [(x + s * w * co(a) * 0.985, y + up * si(a) * 0.985, z) for z, x, y, w, up, _ in SPINE[5:12]]
    return body([(*q, 0.0045 * k, 0.0045 * k, 0.0045 * k) for q, k in zip(rows, (0.3, 1, 1.1, 1.1, 1, 0.8, 0.3))], "shark_skin", NEAR, 6, 2, hide=["bottom", "top"])


shark = [body([(x, y, z, a, b, c) for z, x, y, a, b, c in SPINE], "shark_skin", ALL, 18, 3), body([(x, y - 0.003, z, a * 0.955, b * 0.3, c * 1.07) for z, x, y, a, b, c in SPINE[3:11]], "shark_belly", MID, 14, 2),
         *[fin([(s * 0.045, -0.018, 0.245, 0.014, 0.05, 0.06), (s * 0.095, -0.03, 0.232, 0.013, 0.054, 0.063), (s * 0.14, -0.042, 0.205, 0.011, 0.05, 0.055), (s * 0.2, -0.062, 0.15, 0.007, 0.038, 0.036), (s * 0.245, -0.082, 0.088, 0.003, 0.014, 0.012)], "shark_skin", ALL) for s in (1, -1)],
         fin([(0.006, 0.052, -0.06, 0.011, 0.058, 0.062), (0.006, 0.1, -0.088, 0.007, 0.038, 0.036), (0.006, 0.143, -0.12, 0.003, 0.013, 0.012)], "shark_skin", ALL), fin([(0.0, 0.04, -0.205, 0.006, 0.026, 0.028), (0.0, 0.07, -0.228, 0.002, 0.008, 0.01)], "shark_skin"),
         fin([(-0.02, 0.018, -0.36, 0.009, 0.026, 0.026), (-0.03, 0.075, -0.4, 0.007, 0.028, 0.027), (-0.042, 0.135, -0.446, 0.004, 0.02, 0.018), (-0.054, 0.19, -0.49, 0.002, 0.006, 0.006)], "shark_skin", ALL),
         fin([(-0.02, 0.014, -0.362, 0.008, 0.024, 0.024), (-0.028, -0.034, -0.392, 0.005, 0.021, 0.02), (-0.036, -0.08, -0.425, 0.002, 0.006, 0.006)], "shark_skin", ALL),
         *[fin([(s * 0.03, -0.028, -0.135, 0.005, 0.02, 0.022), (s * 0.052, -0.052, -0.158, 0.002, 0.006, 0.008)], "shark_skin") for s in (1, -1)],
         *[rod(0.0011, [[R4(s * a), 0.045, z], [R4(s * (a + 0.013)), 0.022, z + 0.004], [R4(s * (a + 0.004)), -0.014, z + 0.002]], "shark_gill", lv=NEAR, sides=3) for s in (1, -1) for a, z in ((0.099, 0.302), (0.097, 0.286), (0.0945, 0.27), (0.092, 0.254), (0.089, 0.24))],
         rod(0.0017, [[-0.1125, -0.001, 0.462], [-0.098, -0.004, 0.4915], [-0.07, -0.005, 0.5012], [-0.028, -0.004, 0.5045], [0.028, -0.004, 0.5045], [0.07, -0.005, 0.5012], [0.098, -0.004, 0.4915], [0.1125, -0.001, 0.462]], "shark_dark", lv=NEAR, sides=4), *[body([(s * 0.1095, 0.016, 0.4395, 0.0052, 0.0052, 0.0052), (s * 0.1095, 0.016, 0.446, 0.0052, 0.0052, 0.0052)], "shark_dark", NEAR, 12, 1) for s in (1, -1)],
         *[ridge(s, a) for s in (1, -1) for a in (28, 52)]]

# ------------------------------------------------------------------ a manta ray, one metre from wing to wing: wings that sweep back and curl up, two horns, a whip of a tail
manta = [body([(0, 0, 0.215, 0.07, 0.01, 0.01), (0, 0, 0.19, 0.098, 0.026, 0.024), (0, 0.002, 0.1, 0.112, 0.042, 0.032), (0, 0.002, -0.02, 0.095, 0.042, 0.026), (0, 0, -0.14, 0.05, 0.024, 0.014), (0, 0, -0.215, 0.016, 0.011, 0.007)], "ray_back", ALL, 14, 2),
         body([(0, -0.006, 0.2, 0.08, 0.01, 0.017), (0, -0.005, 0.1, 0.104, 0.01, 0.031), (0, -0.004, -0.02, 0.088, 0.01, 0.025), (0, -0.003, -0.14, 0.044, 0.006, 0.014)], "ray_belly", NEAR, 12, 2),
         *[fin([(s * 0.06, 0.0, 0.03, 0.024, 0.15, 0.17), (s * 0.17, 0.004, 0.03, 0.018, 0.115, 0.125), (s * 0.3, 0.02, 0.0, 0.011, 0.075, 0.07), (s * 0.42, 0.055, -0.055, 0.005, 0.036, 0.028), (s * 0.5, 0.1, -0.115, 0.002, 0.008, 0.006)], "ray_back", ALL, 10) for s in (1, -1)],
         *[fin([(s * 0.06, -0.006, 0.03, 0.022, 0.135, 0.15), (s * 0.17, -0.003, 0.03, 0.016, 0.1, 0.108), (s * 0.3, 0.012, 0.0, 0.009, 0.062, 0.056), (s * 0.4, 0.043, -0.045, 0.004, 0.03, 0.022)], "ray_belly", NEAR, 10) for s in (1, -1)],
         *[fin([(s * 0.07, 0.0, 0.195, 0.02, 0.014, 0.012), (s * 0.077, -0.006, 0.245, 0.017, 0.007, 0.007), (s * 0.066, -0.018, 0.29, 0.007, 0.004, 0.004)], "ray_back", NEAR, 8, 1) for s in (1, -1)], rod(0.0035, [[0, 0.0, -0.2], [0.01, -0.004, -0.38], [0.035, 0.0, -0.58]], "ray_back", lv=MID, sides=3)]

# ------------------------------------------------------------------ fish that go round together: a full body, and its fins and tail as one thin sheet
SWIM = [f"sea_fish_{c}" for c in ("silver", "gold", "blue", "jack", "slate", "pale")]
FULL = [(0, 0.004, 0.5, 0.012, 0.014, 0.014), (0, 0.002, 0.41, 0.045, 0.066, 0.06), (0, 0, 0.24, 0.074, 0.13, 0.12), (0, 0, 0.02, 0.074, 0.155, 0.15), (0, 0.002, -0.2, 0.045, 0.09, 0.085), (0, 0.004, -0.37, 0.014, 0.034, 0.03)]
FINS = [(0.25, 0.1), (0.03, 0.225), (-0.21, 0.12), (-0.37, 0.022), (-0.54, 0.19), (-0.46, 0.0), (-0.54, -0.19), (-0.37, -0.02), (-0.21, -0.1), (-0.07, -0.215), (0.05, -0.14), (0.1, 0.0)]
SMALL = [(0.5, 0.0), (0.04, 0.17), (-0.34, 0.03), (-0.52, 0.17), (-0.52, -0.17), (-0.34, -0.03), (0.04, -0.17)]
LITTLE = [(0, 0, 0.5, 0.016, 0.02, 0.02), (0, 0, 0.2, 0.052, 0.115, 0.105), (0, 0, -0.14, 0.04, 0.085, 0.08), (0, 0, -0.36, 0.01, 0.024, 0.024), (0, 0, -0.52, 0.003, 0.15, 0.15)]  # one body with its tail, for a shoal
times_s = lambda pts: [[f"s_ * {a}", f"s_ * {b}"] for a, b in pts]


def school(id, many, cx, y, cz, r, size, seconds, name, when, seed=0):
    """Fish on a round path, each a little to one side of it: (parts, moving)."""
    kw = dict(let=lets(q_=f"360 * (i + 0.7 * rand(i * 3 + {seed})) / max(1, {many})", s_=f"({size}) * (0.7 + 0.7 * rand(i * 5 + {seed + 1}))", rr_=f"({r}) * (0.72 + 0.28 * rand(i * 3 + {seed + 2}))"), count=many, moves=id, when=when, pick=f"floor(rand(i * 7 + {seed + 3}) * 5.99)")
    at = [f"{cx} + rr_ * cos(q_)", f"{y} + (rand(i * 11 + {seed + 5}) - 0.5) * h * 0.3", f"{cz} + rr_ * sin(q_)"]
    parts = [{**grown([body(FULL, SWIM, NEAR, 8, 1)], "s_")[0], "at": at, "turn": [0, "0 - q_", 0], **kw}, prism("s_ * 0.014", times_s(FINS), at, SWIM, NEAR, turn=[0, "0 - q_ - 90", 0], **kw), prism("s_ * 0.1", times_s(SMALL), at, SWIM, MIDONLY, turn=[0, "0 - q_ - 90", 0], **kw)]
    return parts, dict(id=id, name=two(*name), kind="hinge", axis=[0, 1, 0], each=1, at=[cx, 0, cz], open=-360, seconds=seconds, loop=True, when=when)


def ball_of_fish(at, r, when):
    """A shoal drawn together into a ball that turns about itself: every fish near, a picture of it from further off."""
    x, y, z = at
    let = lets(q_="360 * rand(i * 3 + 41)", v_="2 * rand(i * 5 + 42) - 1", rr_=f"({r}) * sqrt(1 - v_ * v_) * (0.35 + 0.65 * sqrt(rand(i * 7 + 43)))", s_=f"({r}) * (0.19 + 0.06 * rand(i * 11 + 44))")
    return [{**grown([body(LITTLE, ["shoal_", "shoal_pale"], NEAR, 6, 1, hide=["bottom", "top"])], "s_")[0], "at": [f"{x} + rr_ * cos(q_)", f"{y} + ({r}) * 0.9 * v_", f"{z} + rr_ * sin(q_)"], "let": let, "count": 140, "moves": "shoal", "pick": "i % 2", "turn": ["14 * (rand(i * 13) - 0.5)", "0 - q_ + 24 * (rand(i) - 0.5)", 0], **({"when": when} if when else {})},
            part("card", "shoal_card", AFAR, [x, f"{y} - ({r}) * 1.08", z], size=[f"({r}) * 2.2", f"({r}) * 2.2"], picture="shoal", count=2, turn=[0, "i * 90", 0], when=when)]


# ------------------------------------------------------------------ the reef: rock as one torn surface, corals as bodies
def mound(wide, deep, high, seed, m="rock", lv=MID, rows=(1.12, 0.88, 0.62, 0.36), around=11):
    """A heap of rock: rings that shrink towards its top, each point pushed in or out by its own chance."""
    c = random.Random(seed)
    net, lift = [], (-0.34, 0.4, 0.78, 0.97)
    for k, (s, y) in enumerate(zip(rows, lift)):
        ring = [(s * c.uniform(0.8, 1.14), y + c.uniform(-0.09, 0.09) * (k > 0)) for _ in range(around)]
        ring.append(ring[0])
        net += [[R4(-wide / 2 * a * si(360 * q / around)), R4(high * b), R4(deep / 2 * a * -co(360 * q / around))] for q, (a, b) in enumerate(ring)]
    net += [[0, high, 0]] * (around + 1)
    return shell(around + 1, net, 0.03, [0, 0, 0], m, lv, steps=2, hide=["back", "bottom"])


def twig(foot, way, long, r, bend, m, n=8, lv=NEAR, sway=0.0, rows=((0, 1.2), (0.36, 1.0), (0.7, 0.92), (0.93, 0.78), (0.985, 0.46), (1.0, 0.04))):
    """One arm of a coral, told from its round tip back to its `foot`, because its picture begins with the pale tip: it bends upwards by `bend` and to one side by `sway`."""
    d = [w / math.hypot(*way) for w in way]
    at = arm_at(foot, d, long, bend, sway)
    return body([(*at(t), r * k, r * k, r * k) for t, k in rows[::-1]], m, lv, n, 1, hide=["top"], fit=True)


arm_at = lambda foot, d, long, bend, sway: lambda t: [foot[k] + d[k] * long * t + (d[2], 0, -d[0])[k] * sway * long * math.sin(2.6 * t) + (bend * long * t * t if k == 1 else 0) for k in range(3)]
KNOB = ((0, 1.1), (0.72, 0.9), (0.95, 0.5), (1.0, 0.05))


def staghorn(r, seed, m, many=7, up=1.0, bend=0.35, thick=0.04):
    """A bush of arms, forked, with short twigs all along them."""
    c, out = random.Random(seed), []
    for q in range(many):
        a = 360 * q / many + c.uniform(-20, 20)
        lean = c.uniform(0.5, 1.35) if q else 0.12
        way, long, sway = (lean * si(a), up, lean * co(a)), r * c.uniform(0.8, 1.15), c.uniform(-0.2, 0.2)
        foot = (0.12 * r * si(a), -0.04, 0.12 * r * co(a))
        out.append(twig(foot, way, long, thick, bend, m, sway=sway))
        at = arm_at(foot, [w / math.hypot(*way) for w in way], long, bend, sway)
        b = a + c.uniform(50, 130) * c.choice((1, -1))
        out.append(twig(at(0.45), (0.75 * si(b), up * 0.75, 0.75 * co(b)), long * c.uniform(0.36, 0.52), thick * 0.85, bend * 1.5, m, 7, sway=c.uniform(-0.25, 0.25)))
        for t in (c.uniform(0.28, 0.4), c.uniform(0.58, 0.68), c.uniform(0.74, 0.84)):
            b += c.uniform(90, 170)
            out.append(twig(at(t), (si(b), 0.55, co(b)), thick * c.uniform(1.9, 3.4), thick * 0.62, 0.3, m, 6, rows=KNOB))
    return out


brain = lambda r, m: body([(0, -0.62 * r, 0, r * 0.62, r * 0.6, r * 0.6, 0.06), (0, -0.2 * r, 0, r * 0.9, r * 0.86, r * 0.86, 0.12), (0, 0.16 * r, 0, r, r * 0.94, r * 0.94, 0.13), (0.02 * r, 0.5 * r, 0, r * 0.88, r * 0.84, r * 0.82, 0.12), (0.02 * r, 0.74 * r, 0, r * 0.56, r * 0.54, r * 0.52, 0.08), (0.01 * r, 0.84 * r, 0, r * 0.18, r * 0.18, r * 0.18, 0), (0.01 * r, 0.85 * r, 0, r * 0.02, r * 0.02, r * 0.02, 0)], m, NEAR, 24, 1, folds=6, twist=14, hide=["bottom"])  # a dome in six soft lobes


def plates(r, seed, m):
    """Flat waving plates one over another on a short stem."""
    c, out, around = random.Random(seed), [body([(0, -0.05, 0, 0.09 * r, 0.09 * r, 0.09 * r), (0, 0.5 * r, 0, 0.06 * r, 0.06 * r, 0.06 * r)], m, NEAR, 8, 1)], 12
    for k, (s, y) in enumerate(((1.0, 0.2), (0.78, 0.42), (0.52, 0.6))):
        dx, dz, rim = c.uniform(-0.14, 0.14) * r, c.uniform(-0.14, 0.14) * r, [(c.uniform(0.82, 1.12), c.uniform(-0.05, 0.07)) for _ in range(around)]
        net = []
        for share, lift in ((1.0, 0.1), (0.6, 0.03)):
            row = [[R4(dx + r * s * share * a * si(360 * q / around)), R4(r * (y + lift + b * share)), R4(dz + r * s * share * a * -co(360 * q / around))] for q, (a, b) in enumerate(rim)]
            net += (row + row[:1])[::-1]
        net += [[R4(dx), R4(r * y), R4(dz)]] * (around + 1)
        out.append(shell(around + 1, net, 0.022, [0, 0, 0], m, NEAR, steps=2))
    return out


def fingers(r, seed, m, many=9):
    """Short fat lumpy fingers with round ends, grown together at the foot; told from the tip, as the arms are."""
    c, out = random.Random(seed), []
    for q in range(many):
        a, d = 137.5 * q, r * 0.26 * math.sqrt(q)
        x, z, t, high = d * si(a), d * co(a), r * c.uniform(0.2, 0.28), r * c.uniform(0.42, 0.86) * (1.1 - 0.35 * d / r)
        lean, b = c.uniform(0.04, 0.12) * r, a + c.uniform(-40, 40)
        rows = [(-0.25, 0.8, 0), (high * 0.35, 1.0, 0.3), (high * 0.62, 0.84, 0.6), (high * 0.86, 1.02, 0.9), (high * 0.99, 0.74, 1.0), (high * 1.045, 0.36, 1.0), (high * 1.055, 0.03, 1.0)]
        out.append(body([(x + lean * k * si(b), y, z + lean * k * co(b), t * w, t * w * c.uniform(0.9, 1.1), t * w) for y, w, k in rows[::-1]], m, NEAR, 8, 1, hide=["top"], fit=True))
    return out


at_ = lambda x, y, z, parts: shifted_num(x, y, z, parts)
REEFS = [  # three heaps with what grows on them, in plain metres
    [mound(2.5, 1.7, 0.95, 5), at_(-0.5, 0.86, 0.12, [brain(0.36, "coral_orange")]), at_(0.22, 0.9, 0.0, staghorn(0.74, 3, "coral_violet", 8)), at_(0.8, 0.56, 0.34, fingers(0.4, 4, "coral_green", 10)), at_(-0.95, 0.34, 0.5, plates(0.42, 6, "coral_sand")), at_(0.12, 0.66, 0.62, fingers(0.26, 31, "coral_rose", 7)),
     at_(-1.0, 0.5, -0.12, staghorn(0.46, 33, "coral_cream", 7, 0.8, -0.2)), at_(-0.28, 0.42, 0.74, [brain(0.17, "coral_moss")])],
    [mound(2.2, 1.6, 0.8, 12), at_(0.32, 0.74, 0.1, plates(0.6, 8, "coral_sand")), at_(-0.42, 0.72, 0.1, staghorn(0.62, 9, "coral_cream", 9, 0.8, -0.22, 0.045)), at_(0.0, 0.42, 0.62, [brain(0.26, "coral_orange")]), at_(0.84, 0.3, 0.4, fingers(0.32, 14, "coral_rose", 8)), at_(-0.86, 0.36, 0.42, fingers(0.3, 41, "coral_green", 8)),
     at_(0.86, 0.5, -0.2, staghorn(0.5, 43, "coral_violet", 6))],
    [mound(1.9, 1.5, 0.7, 21), at_(-0.2, 0.62, 0.05, staghorn(0.6, 23, "coral_rose", 7)), at_(0.5, 0.5, 0.2, [brain(0.3, "coral_orange")]), at_(-0.66, 0.3, 0.36, fingers(0.32, 25, "coral_green", 8))]]
CARD_REEF = (-1.6, 1.6, -0.1, 2.1)  # what the picture of a reef covers from in front (left, right, foot, head); drawn from these bodies by tools/make_reef_cards.py
reef = lambda k, x, z, yaw=0, when=None, round_=False: [{**p, **({"when": when} if when else {})} for p in posed(REEFS[k], about(1, yaw), (x, 0.26, z))] + [
    part("card", "reef_card", AFAR, [x, 0.26 + CARD_REEF[2], z if round_ else f"{z} + 0.7"], size=[CARD_REEF[1] - CARD_REEF[0], CARD_REEF[3] - CARD_REEF[2]], picture=f"reef_{k + 1}", turn=[0, yaw + a, 0], **({"when": when} if when else {})) for a in ((0, 90) if round_ else (0,))]


def cliff(seed=2, across=17, rows=7):
    """The rock along the far wall: heaps to the left and to the right that step back in ledges, low in the middle and against the side walls, so that the blue stands open. Points from the sand up and back."""
    c, net = random.Random(seed), []
    heap = lambda u, at, wide: math.exp(-((u - at) / wide) ** 2)
    tops = [0.07 + 0.3 * heap(u, -0.74, 0.24) + 0.21 * heap(u, 0.8, 0.22) + 0.06 * heap(u, 0.25, 0.2) + c.uniform(-0.03, 0.04) for u in [2 * q / (across - 1) - 1 for q in range(across)]]
    for r in range(rows):
        t = r / (rows - 1)
        for q in range(across):
            u, ledge = 2 * q / (across - 1) - 1, 0.06 * math.sin(9.4 * t + 2.1 * q) * (1 - t) * (r > 0)
            out = (1 - t) ** 1.1 * (0.1 + 0.62 * tops[q]) + ledge + c.uniform(-0.035, 0.035) * (1 - t) * (r > 0)
            net.append([f"w * {R4(u * 0.498 + c.uniform(-0.012, 0.012) * (0 < q < across - 1))}", f"0.2 + h * {R4(tops[q] * t ** 0.75 if r else -0.02)}", f"0 - d / 2 + 0.05 + d * {R4(max(0, out))}"])
    return shell(across, net, 0.03, [0, 0, 0], "rock", ALL, steps=2, grain="z", hide=["back", "bottom", "left", "right"])


def sand():
    c = random.Random(9)
    return shell(7, [[f"w * {R4(q / 6 - 0.5)}", R4(0.27 + c.uniform(-0.05, 0.06)), f"d * {R4(0.5 - r / 4)}"] for r in range(5) for q in range(7)], 0.03, [0, 0, 0], "sea_floor_", ALL, steps=2, hide=["back", "left", "right", "top", "bottom"])


card = lambda name, wide, high, at, lv=ALL, m="sea_lit", **k: part("card", m, lv, at, size=[wide, high], picture=name, **k)

# ------------------------------------------------------------------ the tank
WALL_, TUNNEL_ = "form == 0", "form == 1"
SIDE_X = "(tw + (w / 2 - tw) * 0.5)"  # the middle of the water beside a tunnel
s1, m1 = school("fish_a", "na", "0 - w * 0.24", "h * 0.5", "0 - d * 0.02", "min(d * 0.36, w * 0.22)", "min(0.42, h * 0.08)", 38, ("Peixes à esquerda", "Fish on the left"), "form == 0 && many > 0")
s2, m2 = school("fish_b", "nb_", "w * 0.26", "h * 0.48", "0 - d * 0.04", "min(d * 0.36, w * 0.22)", "min(0.36, h * 0.07)", 30, ("Peixes à direita", "Fish on the right"), "form == 0 && many > 1", 20)
s3, m3 = school("fish_c", "many", "0", "(ht + h) / 2 + 0.05", "0", "min(w, d) * 0.42", "min(0.34, h * 0.06)", 38, ("Peixes", "Fish"), "form == 1 && many > 0", 40)
s3 = [{**p, "at": [p["at"][0], "(ht + h) / 2 + 0.05 + (rand(i * 11 + 45) - 0.5) * (h - ht) * 0.5", p["at"][2]]} for p in s3]
ARCH = [[f"0 - tw * {co(180 * q / 12)}", f"th + tw * {si(180 * q / 12)}"] for q in range(13)]  # the tunnel's outline, from its left foot over to the right
PANES = [[[f"{x0}", 0.75], [x1, 0.75], [x1, "h - 0.45"], [f"{x0}", "h - 0.45"]] for x0, x1 in (("tw + 0.45", "max(tw + 0.5, w / 2 - 0.25)"), ("0 - max(tw + 0.5, w / 2 - 0.25)", "0 - tw - 0.45"))]
gate = lambda deep, z, m, lv, x="w / 2 + 0.2", top="h + 0.2", **k: prism(deep, [[f"0 - ({x})", 0], ["0 - tw", 0], *ARCH, ["tw", 0], [x, 0], [x, top], [f"0 - ({x})", top]], [0, 0, z], m, lv, **k)
tank = recipe("aquarium_tank", "Aquarium wall and tunnel", M + "acrylic windows 3 to 8 m high and up to 35 m long, 20 to 60 cm thick, tunnels 2 to 3 m wide with an arch 2.20 to 2.60 m high of acrylic 7 to 12 cm thick, tanks 4 to 10 m deep", ["w + 0.4", "h + 0.3", "d + 0.35"],
    [W(12, 4, 22), H(5.6, 3.4, 9), D(6, 3.4, 14), choice("form", "Montagem", "Layout", "wall", ("wall", "Parede de água", "Wall of water"), ("tunnel", "Túnel", "Tunnel")), length("sill", "Altura da mureta", "Height of the sill", 0.5, 0.1, 1.2, step=0.05, when=WALL_), length("tw", "Meia largura do túnel", "Half the tunnel's width", 1.25, 0.9, 1.6, step=0.05, when=TUNNEL_),
     count("many", "Peixes", "Fish", 36, 0, 70), switch("big", "Tubarão-baleia e raias", "Whale shark and rays", True), switch("shoal", "Cardume em bola", "Shoal in a ball", True), choice("front", "Diante do vidro", "Before the glass", "rail", ("rail", "Guarda-corpo baixo", "Low rail"), ("step", "Degrau para sentar", "Step to sit on"), ("none", "Nada", "Nothing"), when=WALL_),
     stuff("frame", "Moldura e paredes", "Surround and walls", "lacquer_graphite", "paint wall concrete stone metal"), stuff("rock", "Rochas", "Rocks", "reef_rock", "rock stone")],
    [  # the water: one picture on each wall, lit; the sand; the surface with its lamps over it
     card("sea_side", "d", "h - 0.12", ["0 - w / 2 + 0.02", 0, 0], turn=[0, 90, 0]), box(0.15, "h + 0.1", "d + 0.12", ["0 - w / 2 - 0.075", 0, 0], "frame", ALL), sand(), box("w", 0.05, "d", [0, 0, 0], "frame", MID, when="form == 0"),
     card("sea_top", "w", "d", [0, "h - 0.14", "0 - d / 2"], turn=[90, 0, 0]), box("w + 0.2", 0.12, 0.16, [0, "h + 0.24", "d * 0.12"], "steel_brushed", MID), box("w + 0.2", 0.04, 0.5, [0, "h + 0.2", "0 - d * 0.2"], "galvanised", MID), box(0.6, 0.06, 0.3, ["0 - w / 2 + (i + 0.5) * w / nl", "h + 0.18", "d * 0.12"], "lamp_cool", NEAR, count="nl"),
     # the wall of water
     on(WALL_, [card("sea", "w", "h - 0.12", [0, 0, "0 - d / 2 + 0.02"]), card("sea_side", "d", "h - 0.12", ["w / 2 - 0.02", 0, 0], turn=[0, 90, 0]), box("w + 0.3", "h + 0.1", 0.12, [0, 0, "0 - d / 2 - 0.06"], "frame", ALL), box(0.15, "h + 0.1", "d + 0.12", ["w / 2 + 0.075", 0, 0], "frame", ALL), cliff(),
                prism(0.3, [["0 - w / 2 - 0.2", 0], ["w / 2 + 0.2", 0], ["w / 2 + 0.2", "h + 0.3"], ["0 - w / 2 - 0.2", "h + 0.3"]], [0, 0, "d / 2 - 0.1"], "frame", ALL, holes=[[["0 - w / 2 + 0.25", "sill"], ["w / 2 - 0.25", "sill"], ["w / 2 - 0.25", "h - 0.3"], ["0 - w / 2 + 0.25", "h - 0.3"]]]),
                box("w - 0.48", "h - sill - 0.28", 0.16, [0, "sill - 0.01", "d / 2 - 0.13"], "acrylic_sea", ALL), box(0.025, "h - sill - 0.3", 0.17, ["0 - w / 2 + (i + 1) * w / (np + 1)", "sill", "d / 2 - 0.13"], "acrylic_sea", NEAR, count="np"),
                on("front == 0", [rod(0.024, [["0 - w / 2 + 0.1", 0.52, "d / 2 + 0.75"], ["w / 2 - 0.1", 0.52, "d / 2 + 0.75"]], "steel_brushed", lv=MID, sides=8), pole(0.022, 0.5, ["0 - w / 2 + 0.1 + (w - 0.2) * i / nr", 0, "d / 2 + 0.75"], "steel_brushed", MID, 8, count="nr + 1"), pole(0.06, 0.012, ["0 - w / 2 + 0.1 + (w - 0.2) * i / nr", 0, "d / 2 + 0.75"], "steel_brushed", NEAR, 12, count="nr + 1")]),
                on("front == 1", [box("w", 0.4, 0.5, [0, 0, "d / 2 + 0.3"], "frame", ALL, round=0.012), box("w - 0.02", 0.03, 0.46, [0, 0.4, "d / 2 + 0.31"], "carpet_graphite", MID, round=0.008)]),
                s1, s2, reef(0, "0 - w / 2 + 1.45", "0 - d / 2 + max(1.1, d * 0.34)", when="w > 6"), reef(2, "0 - w / 2 + 1.15", "0 - d / 2 + 1.0", when="w <= 6"), reef(1, "w / 2 - 1.35", "0 - d / 2 + max(1.05, d * 0.3)", -20, "w > 6"), reef(2, "0 - w / 2 + 4.4", "0 - d / 2 + d * 0.36", 25, "w > 13"), reef(2, "w / 2 - 4.6", "0 - d / 2 + d * 0.5", 160, "w > 16"),
                *[card("bubbles", 0.6, "h - 0.5", [f"0 - w * {x}", 0.34, f"0 - d * {z}"], MID, "bubble_", count=2, turn=[0, "i * 90 + 20", 0]) for x, z in ((0.33, 0.3), (0.4, 0.22))],
                on("big", [set_(moves_("cruise", grown(shark, "sk")), ["w * 0.02", "h * 0.63", "0 - d * 0.06"], [4, 78, 5]), set_(moves_("rays", grown(manta, "mk")), ["w * 0.23", "h * 0.76", "0 - d * 0.2"], [-26, 118, 0]), set_(moves_("rays", grown(manta, "mk * 0.8")), ["w * 0.3", "h * 0.42", "d * 0.06"], [-40, 156, 14])]), on("shoal", ball_of_fish(["0 - w * 0.22", "h * 0.38", "0 - d * 0.04"], "rb", None))]),
     # the tunnel: an arch of acrylic through the tank, ribs, a path with a moving belt, two gates, a window on the right
     on(TUNNEL_, [gate(0.2, "d / 2", "frame", ALL, holes=PANES), gate(0.2, "0 - d / 2", "frame", ALL), gate(0.01, "d / 2 - 0.106", "sea_plain", ALL, "w / 2", "h - 0.12", holes=PANES), *[card("sea", "w / 2 - tw", "h - 0.12", [f"{s} * (w / 2 + tw) / 2", 0, "0 - d / 2 + 0.106"]) for s in (1, -1)], card("sea_upper", "2 * tw", "h - 0.12 - th - tw", [0, "th + tw", "0 - d / 2 + 0.106"]), gate(0.004, "0 - d / 2 + 0.104", "sea_plain", ALL, "tw + 0.01", "th + tw + 0.01"), box("max(0.05, w / 2 - tw - 0.7) + 0.08", "h - 1.12", 0.1, [f"{sg} * (tw + 0.45 + max(0.05, w / 2 - tw - 0.7) / 2)", 0.71, "d / 2 - 0.03"], "acrylic_sea", ALL, count=2), *[part("tube", "steel_brushed", MID, [0, 0, f"{s} * (d / 2 + 0.11)"], points=[[0, -0.02], [0.1, -0.02], [0.1, 0.02], [0, 0.02]][::s], path=[["0 - tw", 0, 0]] + [[a, b, 0] for a, b in ARCH] + [["tw", 0.0, 0]]) for s in (1, -1)],
         lathe(closed(["tw + 0.08", "0 - d / 2 + 0.1"], ["tw + 0.08", "d / 2 - 0.1"], ["tw", "d / 2 - 0.1"], ["tw", "0 - d / 2 + 0.1"]), [0, "th", 0], "acrylic_sea", ALL, sweep=180, turn=[90, 0, 0]), *[box(0.08, "th - 0.6", "d - 0.2", [f"{s} * (tw + 0.04)", 0.6, 0], "acrylic_sea", ALL) for s in (1, -1)], *[box(0.2, 0.6, "d - 0.2", [f"{s} * (tw + 0.02)", 0, 0], "frame", ALL, round=0.01) for s in (1, -1)],
         lathe([["tw + 0.0", -0.035], ["tw - 0.045", -0.035], ["tw - 0.045", 0.035], ["tw", 0.035]][::-1], [0, "th", "0 - d / 2 + d * (i + 1) / (nb + 1)"], "graphite", MID, sweep=180, turn=[90, 0, 0], count="nb"), box(0.045, "th - 0.6", 0.07, ["(i % 2 == 0 ? -1 : 1) * (tw - 0.0225)", 0.6, "0 - d / 2 + d * (floor(i / 2) + 1) / (nb + 1)"], "graphite", MID, count="nb * 2"),
         box("tw * 2", 0.36, "d", [0, 0, 0], "carpet_graphite", ALL), box("tw * 0.8", 0.03, "d", ["tw * 0.4", 0.36, 0], "rubber", MID), box(0.05, 0.04, "d", [f"tw * 0.4 + {sg} * tw * 0.42", 0.36, 0], "steel_brushed", NEAR, count=2),
         box(0.1, "h - 0.75", "d - 0.8", ["w / 2 + 0.05", 0.45, 0], "acrylic_sea", ALL), prism(0.2, [["0 - d / 2 - 0.1", 0], ["d / 2 + 0.1", 0], ["d / 2 + 0.1", "h + 0.2"], ["0 - d / 2 - 0.1", "h + 0.2"]], ["w / 2 + 0.1", 0, 0], "frame", ALL, turn=[0, 90, 0], holes=[[["0 - d / 2 + 0.4", 0.45], ["d / 2 - 0.4", 0.45], ["d / 2 - 0.4", "h - 0.3"], ["0 - d / 2 + 0.4", "h - 0.3"]]]),
         s3, reef(0, f"0 - {SIDE_X}", "0 - d * 0.16", 90, "w > 2 * tw + 3.8", True), reef(1, SIDE_X, "d * 0.12", -90, "w > 2 * tw + 3.8", True), on("big", [set_(moves_("cruise", grown(shark, "sk")), ["0 - tw * 0.3", "(ht + h) / 2 + 0.1", 0], [0, 16, 0]), set_(moves_("rays", grown(manta, "mk * 0.8")), [SIDE_X, "h * 0.62", "0 - d * 0.1"], [-20, 190, 0], when="w > 7")]), on("shoal", ball_of_fish([f"0 - {SIDE_X}", "h * 0.5", "d * 0.12"], "min(rb, (w / 2 - tw) * 0.36)", None))])],
    dict(th="1.35", ht="th + tw + 0.08", na="ceil(many * 0.5)", nb_="many - na", nb="max(1, round(d / 1.5) - 1)", nr="max(2, round(w / 2))", np="max(1, round(w / 3.6) - 1)", nl="max(2, round(w / 1.8))",
         sk="(form == 0 ? min(5.8, w * 0.5, h * 1.15, d * 1.2) : min(5.2, (h - ht) * 2.6, d * 0.8))", mk="min(2.4, w * 0.22, h * 0.45, d * 0.42)", rb="min(0.95, h * 0.17, d * 0.19, w * 0.13)"),
    over=0.75, loose=True, clear=dict(front=2),
    moving=[m1, m2, m3, dict(id="shoal", name=two("Cardume", "Shoal"), kind="hinge", axis=[0, 1, 0], each=1, at=[f"form == 0 ? 0 - w * 0.22 : 0 - {SIDE_X}", 0, "form == 0 ? 0 - d * 0.04 : d * 0.12"], open=-360, seconds=24, loop=True, when="shoal"),
            dict(id="cruise", name=two("Tubarão-baleia", "Whale shark"), kind="slide", axis=["form == 0 ? 1 : 0.2", 0, "form == 0 ? 0.1 : 1"], open="form == 0 ? w * 0.14 : d * 0.08", seconds=26, loop=True, sway=True, when="big"), dict(id="rays", name=two("Raias", "Rays"), kind="slide", axis=["form == 0 ? -1 : 0", 0, "form == 0 ? 0.2 : -1"], open="form == 0 ? w * 0.08 : d * 0.1", seconds=20, loop=True, sway=True, when="big && (form == 0 || w > 7)")],
    lights=[dict(at=["0 - w / 2 + (i + 0.5) * w / 3", "h - 0.5", "d * 0.14"], count=3, lumens=2600, kelvin=8500)],
    anchors=[anchor("look", "stand", ["form == 0 ? (i - 1) * w / 4 : 0 - tw * 0.4", "form == 0 ? 0 : 0.36", "form == 0 ? d / 2 + 1.6 : (i - 1) * d / 4"], "form == 0 ? 180 : 90", count=3)], facts=[fact("water", "Água", "Water", "w * d * (h - 0.4) * (form == 0 ? 1 : 0.7)", "m3")])

if __name__ == "__main__":
    save(tank)
