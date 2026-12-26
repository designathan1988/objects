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

# ------------------------------------------------------------------ a whale shark, one metre from the nose (+z) to the tips of its tail: the broad flat head, a mouth straight across it, the body in a slow S
BEND = spline([(0.52, 0.016), (0.4, 0.006), (0.25, -0.006), (0.1, -0.014), (-0.05, -0.008), (-0.18, 0.016), (-0.29, 0.046), (-0.37, 0.078), (-0.5, 0.125)], 6)  # (z, how far to its left)
SPINE = [(0.5045, 0.012, 0.0015, 0.0015, 0.003), (0.504, 0.055, 0.005, 0.004, 0.003), (0.502, 0.09, 0.014, 0.012, 0.003), (0.492, 0.113, 0.026, 0.022, 0.003), (0.466, 0.125, 0.036, 0.031, 0.003), (0.42, 0.129, 0.043, 0.039, 0.003), (0.35, 0.124, 0.052, 0.047, 0.002), (0.24, 0.112, 0.07, 0.058, 0.0), (0.1, 0.096, 0.08, 0.06, 0.0),
         (-0.05, 0.078, 0.073, 0.052, 0.0), (-0.18, 0.054, 0.054, 0.038, 0.004), (-0.29, 0.031, 0.033, 0.023, 0.01), (-0.37, 0.015, 0.02, 0.016, 0.016)]  # z, half width, up, down, middle


def between(line, z, k):
    """What a line of rows, told from the nose back, holds in column k at z."""
    for a, b in zip(line, line[1:]):
        if b[0] <= z <= a[0]:
            return a[k] + (b[k] - a[k]) * (z - a[0]) / (b[0] - a[0])
    return line[0][k] if z > line[0][0] else line[-1][k]


sx = lambda z: between(BEND, min(z, 0.44), 1)  # (its head is straight: a body whose first steps go sideways would roll about itself)
shark_ = lambda rows, m, lv=NEAR, n=8: fin([(x + sx(z), y, z, a, b, c) for x, y, z, a, b, c in rows], m, lv, n)


# its skin is one picture (shark_whole_*, tools/make_sea_textures.py) laid once along it and once round it: grey that fades into the white belly, spots, soft ridges, gills, eyes
shark = [body([(sx(z), y, z, a, b, c) for z, a, b, c, y in SPINE], "shark_whole", ALL, 20, 3, square=0.12, fit=True),
         *[shark_([(s * 0.045, -0.018, 0.215, 0.014, 0.05, 0.06), (s * 0.098, -0.03, 0.2, 0.013, 0.054, 0.063), (s * 0.155, -0.044, 0.17, 0.01, 0.048, 0.052), (s * 0.215, -0.066, 0.112, 0.006, 0.034, 0.032), (s * 0.255, -0.086, 0.052, 0.003, 0.013, 0.011)], "shark_skin", ALL) for s in (1, -1)],
         shark_([(0, 0.044, -0.145, 0.011, 0.056, 0.06), (0, 0.09, -0.172, 0.007, 0.037, 0.035), (0, 0.132, -0.205, 0.003, 0.013, 0.012)], "shark_skin", ALL), shark_([(0, 0.028, -0.272, 0.006, 0.024, 0.026), (0, 0.056, -0.296, 0.002, 0.008, 0.01)], "shark_skin"),
         shark_([(0, 0.018, -0.362, 0.009, 0.026, 0.026), (0, 0.075, -0.402, 0.007, 0.028, 0.027), (0, 0.135, -0.448, 0.004, 0.02, 0.018), (0, 0.19, -0.492, 0.002, 0.006, 0.006)], "shark_skin", ALL), shark_([(0, 0.014, -0.364, 0.008, 0.024, 0.024), (0, -0.034, -0.394, 0.005, 0.021, 0.02), (0, -0.08, -0.428, 0.002, 0.006, 0.006)], "shark_skin", ALL),
         *[shark_([(s * 0.03, -0.028, -0.155, 0.005, 0.02, 0.022), (s * 0.052, -0.052, -0.178, 0.002, 0.006, 0.008)], "shark_skin") for s in (1, -1)],
         rod(0.0016, [[R4(sx(z) + x), -0.003, z] for x, z in ((-0.123, 0.462), (-0.109, 0.494), (-0.083, 0.5035), (-0.04, 0.5055), (0.04, 0.5055), (0.083, 0.5035), (0.109, 0.494), (0.123, 0.462))], "shark_dark", lv=NEAR, sides=4)]
SIZES = (1.9, 3.0, 4.2, 5.6, 8.0)  # its picture fits one length, so it comes in five; the largest that has room is there
sharks = lambda at, turn: [on(" && ".join(([f"room_ >= {SIZES[k]}"] if k else []) + ([f"room_ < {SIZES[k + 1]}"] if k < 4 else [])), set_(moves_("cruise", [{**q, "material": f"shark_{k + 1}"} if q["material"] == "shark_whole" else q for q in scaled(shark, SIZES[k])]), at, turn)) for k in range(5)]


# ------------------------------------------------------------------ a manta ray, one metre from wing to wing: wings that sweep back and curl up, two horns, a whip of a tail
def manta_(back, belly):
    return [body([(0, 0, 0.215, 0.07, 0.01, 0.01), (0, 0, 0.19, 0.098, 0.026, 0.024), (0, 0.002, 0.1, 0.112, 0.042, 0.032), (0, 0.002, -0.02, 0.095, 0.042, 0.026), (0, 0, -0.14, 0.05, 0.024, 0.014), (0, 0, -0.215, 0.016, 0.011, 0.007)], back, ALL, 14, 2),
            body([(0, -0.006, 0.2, 0.08, 0.01, 0.017), (0, -0.005, 0.1, 0.104, 0.01, 0.031), (0, -0.004, -0.02, 0.088, 0.01, 0.025), (0, -0.003, -0.14, 0.044, 0.006, 0.014)], belly, NEAR, 12, 2),
            *[fin([(s * 0.06, 0.0, 0.03, 0.024, 0.15, 0.17), (s * 0.17, 0.004, 0.03, 0.018, 0.115, 0.125), (s * 0.3, 0.02, 0.0, 0.011, 0.075, 0.07), (s * 0.42, 0.055, -0.055, 0.005, 0.036, 0.028), (s * 0.5, 0.1, -0.115, 0.002, 0.008, 0.006)], back, ALL, 10) for s in (1, -1)],
            *[fin([(s * 0.06, -0.006, 0.03, 0.022, 0.135, 0.15), (s * 0.17, -0.003, 0.03, 0.016, 0.1, 0.108), (s * 0.3, 0.012, 0.0, 0.009, 0.062, 0.056), (s * 0.4, 0.043, -0.045, 0.004, 0.03, 0.022)], belly, NEAR, 10) for s in (1, -1)],
            *[fin([(s * 0.07, 0.0, 0.195, 0.02, 0.014, 0.012), (s * 0.077, -0.006, 0.245, 0.017, 0.007, 0.007), (s * 0.066, -0.018, 0.29, 0.007, 0.004, 0.004)], back, NEAR, 8, 1) for s in (1, -1)], rod(0.0035, [[0, 0.0, -0.2], [0.01, -0.004, -0.38], [0.035, 0.0, -0.58]], back, lv=MID, sides=3)]


manta, manta_far = manta_("ray_back", "ray_belly"), manta_("ray_far", "ray_belly_far")

# ------------------------------------------------------------------ three kinds of fish, one metre long, nose at +z: a deep-bodied jack, a long tuna, a small oval fish of the reef. The body carries its own
# skin (tools/make_sea_textures.py: once along it and once round it, so a kind has one size); its fins are one thin sheet along its middle and one across
KINDS = {
    "jack": (0.42, [(0.5, 0.008, 0.012, 0.012), (0.465, 0.03, 0.05, 0.045), (0.38, 0.055, 0.1, 0.09), (0.24, 0.072, 0.15, 0.14), (0.06, 0.07, 0.165, 0.155), (-0.12, 0.052, 0.125, 0.12), (-0.26, 0.03, 0.065, 0.06), (-0.37, 0.013, 0.024, 0.022)],
             [(0.12, 0.13), (0.035, 0.25), (-0.04, 0.17), (-0.3, 0.075), (-0.36, 0.02), (-0.46, 0.11), (-0.57, 0.24), (-0.505, 0.06), (-0.482, 0.0), (-0.505, -0.06), (-0.57, -0.24), (-0.46, -0.11), (-0.36, -0.02), (-0.3, -0.07), (-0.08, -0.16), (-0.02, -0.235), (0.03, -0.12), (0.1, 0.0)]),
    "tuna": (0.85, [(0.5, 0.008, 0.01, 0.01), (0.45, 0.038, 0.046, 0.045), (0.31, 0.071, 0.088, 0.086), (0.1, 0.082, 0.11, 0.105), (-0.1, 0.07, 0.095, 0.09), (-0.26, 0.042, 0.055, 0.05), (-0.39, 0.013, 0.017, 0.016)],
             [(0.14, 0.09), (0.05, 0.19), (0.03, 0.1), (-0.06, 0.09), (-0.14, 0.2), (-0.13, 0.08), (-0.3, 0.045), (-0.39, 0.012), (-0.47, 0.12), (-0.545, 0.26), (-0.5, 0.08), (-0.475, 0.0), (-0.5, -0.08), (-0.545, -0.26), (-0.47, -0.12), (-0.39, -0.012), (-0.3, -0.04), (-0.15, -0.075), (-0.16, -0.19), (-0.07, -0.085), (0.1, 0.0)]),
    "reef": (0.2, [(0.5, 0.008, 0.014, 0.014), (0.44, 0.03, 0.055, 0.05), (0.31, 0.055, 0.15, 0.14), (0.08, 0.06, 0.22, 0.2), (-0.14, 0.048, 0.19, 0.18), (-0.3, 0.025, 0.09, 0.085), (-0.38, 0.014, 0.045, 0.042)],
             [(0.3, 0.12), (0.12, 0.29), (-0.12, 0.31), (-0.29, 0.17), (-0.35, 0.04), (-0.5, 0.13), (-0.465, 0.0), (-0.5, -0.13), (-0.35, -0.04), (-0.29, -0.16), (-0.12, -0.29), (0.08, -0.27), (0.2, 0.0)])}
SIDEFINS = [(0.21, 0.05), (0.1, 0.12), (0.02, 0.21), (0.06, 0.05), (0.06, -0.05), (0.02, -0.21), (0.1, -0.12), (0.21, -0.05)]
LITTLE = [(0, 0, 0.5, 0.016, 0.02, 0.02), (0, 0, 0.2, 0.052, 0.115, 0.105), (0, 0, -0.14, 0.04, 0.085, 0.08), (0, 0, -0.36, 0.01, 0.024, 0.024), (0, 0, -0.52, 0.003, 0.15, 0.15)]  # one body with its tail, for a shoal
times_s = lambda pts: [[f"s_ * {a}", f"s_ * {b}"] for a, b in pts]


CARD_FISH = (-0.6, 0.54, -0.36, 0.36)  # what the picture of a fish covers (tail, nose, below, above), in lengths of it; drawn by tools/make_reef_cards.py


def school(id, kind, many, cx, y, cz, r, rise, seconds, name, when, seed=0, far=""):
    """Fish of one kind that go round together, each a little to one side of the path: (parts, moving). `far`: in the colours of deep water."""
    size, rings, sheet_ = KINDS[kind]
    kw = dict(let=lets(q_=f"360 * (i + 0.8 * rand(i * 3 + {seed})) / max(1, {many})", s_=f"{size} * (0.96 + 0.08 * rand(i * 5 + {seed + 1}))", rr_=f"({r}) * (0.62 + 0.38 * rand(i * 3 + {seed + 2}))"), count=many, moves=id, when=when)
    at = [f"{cx} + rr_ * cos(q_)", f"{y} + (rand(i * 11 + {seed + 5}) - 0.5) * ({rise})", f"{cz} + rr_ * sin(q_)"]
    whole = grown([body([(0, 0, *q) for q in rings], f"fish_{kind}{far}", NEAR, 8, 1, fit=True)], "s_")[0]
    parts = [{**whole, "at": at, "turn": [0, "0 - q_", 0], **kw}, prism("s_ * 0.012", times_s(sheet_), at, f"fin_{kind}{far}", NEAR, turn=[0, "0 - q_ - 90", 0], **kw), *([] if kind == "reef" else [prism("s_ * 0.01", times_s(SIDEFINS), [at[0], f"{at[1]} - 0.035 * s_", at[2]], f"fin_{kind}{far}", NEAR, turn=[-90, "0 - q_ - 90", 0], **kw)]),
             part("card", f"fish_card{far}", MIDONLY, [f"{at[0]} - 0.03 * s_ * sin(0 - q_)", f"{at[1]} - 0.36 * s_", f"{at[2]} - 0.03 * s_ * cos(0 - q_)"], size=[R4(size * (CARD_FISH[1] - CARD_FISH[0])), R4(size * (CARD_FISH[3] - CARD_FISH[2]))], picture=f"fish_{kind}", turn=[0, "0 - q_ - 90", 0], **kw)]
    return parts, dict(id=id, name=two(*name), kind="hinge", axis=[0, 1, 0], each=1, at=[cx, 0, cz], open=-360, seconds=seconds, loop=True, when=when)


def ball_of_fish(at, r, when):
    """A shoal drawn together into a closed ball that turns about itself: bodies on its outside, a picture of many more on three planes within."""
    x, y, z = at
    let = lets(q_="360 * rand(i * 3 + 41)", v_="2 * rand(i * 5 + 42) - 1", rr_=f"({r}) * sqrt(1 - v_ * v_) * (0.8 + 0.2 * rand(i * 7 + 43))", s_=f"({r}) * (0.105 + 0.03 * rand(i * 11 + 44))")
    more = {"when": when} if when else {}
    return [{**grown([body(LITTLE, ["shoal_", "shoal_pale"], NEAR, 4, 1, hide=["bottom", "top"])], "s_")[0], "at": [f"{x} + rr_ * cos(q_)", f"{y} + ({r}) * 0.95 * v_", f"{z} + rr_ * sin(q_)"], "let": let, "count": 124, "moves": "shoal", "pick": "i % 2", "turn": ["12 * (rand(i * 13) - 0.5)", "0 - q_ + 20 * (rand(i) - 0.5)", 0], **more},
            part("card", "shoal_card", ALL, [x, f"{y} - ({r}) * 1.02", z], size=[f"({r}) * 2.08", f"({r}) * 2.08"], picture="shoal", count=3, moves="shoal", turn=[0, "i * 60", 0], **more)]


# ------------------------------------------------------------------ the reef. A heap of rock knows its own surface, so that whatever grows can be planted on it, close together
def heap(wide, deep, high, seed, around=13):
    """(the rock, its surface): surface(phi, t) gives a point and which way it looks; phi in degrees from the front towards the right, t from its foot (0) to its top (4)."""
    c, rings = random.Random(seed), []
    for k, (s, y) in enumerate(((1.12, -0.24), (0.92, 0.34), (0.68, 0.74), (0.38, 0.97))):
        ring = [(s * c.uniform(0.82, 1.14), y + c.uniform(-0.09, 0.09) * (k > 0)) for _ in range(around)]
        rings.append([(-wide / 2 * a * si(360 * q / around), high * b, deep / 2 * a * -co(360 * q / around)) for q, (a, b) in enumerate(ring)])
    rings.append([(0.0, high, 0.0)] * around)
    net = [[R4(v_) for v_ in q] for ring in rings for q in [*ring, ring[0]]]

    def spot(phi, t):
        f, t = ((phi + 180) % 360) / 360 * around, max(0.0, min(3.999, t))
        q, k = int(f) % around, int(t)
        on_ring = lambda ring: [a + (b - a) * (f - int(f)) for a, b in zip(ring[q], ring[(q + 1) % around])]
        return [a + (b - a) * (t - k) for a, b in zip(on_ring(rings[k]), on_ring(rings[k + 1]))]

    def surface(phi, t):
        a, b = [u - w for u, w in zip(spot(phi + 9, t), spot(phi - 9, t))], [u - w for u, w in zip(spot(phi, t + 0.3), spot(phi, t - 0.3))]
        n = [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
        long = math.hypot(*n) or 1
        return spot(phi, t), [q / long for q in n]
    afar = skin([[0, R4(high * y), 0] for y in (-0.2, 0.5, 0.96)], [[R4(wide / 2 * k), R4(deep / 2 * k)] for k in (1.0, 0.8, 0.36)], [0, 0, 0], "rock", FAR, around=32, steps=1, hide=["bottom", "top"])
    return [shell(around + 1, net, 0.03, [0, 0, 0], "rock", MID, steps=2, hide=["back", "bottom"]), afar], surface


arm_at = lambda foot, d, long, bend, sway: lambda t: [foot[k] + d[k] * long * t + (d[2], 0, -d[0])[k] * sway * long * math.sin(2.6 * t) + (bend * long * t * t if k == 1 else 0) for k in range(3)]
KNOB = ((0, 1.1), (0.72, 0.9), (0.95, 0.5), (1.0, 0.05))


def twig(foot, way, long, r, bend, m, n=8, sway=0.0, rows=((0, 1.2), (0.36, 1.0), (0.7, 0.92), (0.93, 0.78), (0.985, 0.46), (1.0, 0.04))):
    """One arm of a coral, told from its round tip back to its `foot`, because its picture begins with the pale tip: it bends upwards by `bend` and to one side by `sway`."""
    d = [w / math.hypot(*way) for w in way]
    at = arm_at(foot, d, long, bend, sway)
    return body([(*at(t), r * k, r * k, r * k) for t, k in rows[::-1]], m, NEAR, n, 1, hide=["top"], fit=True)


def staghorn(r, seed, m, many=6, up=1.0, bend=0.35, thick=0.034):
    """A bush of arms, forked, with short twigs all along them."""
    c, out = random.Random(seed), []
    for q in range(many):
        a = 360 * q / many + c.uniform(-20, 20)
        lean = c.uniform(0.5, 1.35) if q else 0.12
        way, long, sway = (lean * si(a), up, lean * co(a)), r * c.uniform(0.8, 1.15), c.uniform(-0.2, 0.2)
        foot = (0.12 * r * si(a), -0.05, 0.12 * r * co(a))
        out.append(twig(foot, way, long, thick, bend, m, 7, sway=sway))
        at = arm_at(foot, [w / math.hypot(*way) for w in way], long, bend, sway)
        b = a + c.uniform(50, 130) * c.choice((1, -1))
        out.append(twig(at(0.45), (0.75 * si(b), up * 0.75, 0.75 * co(b)), long * c.uniform(0.36, 0.52), thick * 0.85, bend * 1.5, m, 6, sway=c.uniform(-0.25, 0.25)))
        for t in (c.uniform(0.28, 0.4), c.uniform(0.56, 0.66), c.uniform(0.74, 0.86)):
            b += c.uniform(90, 170)
            out.append(twig(at(t), (si(b), 0.55, co(b)), thick * c.uniform(1.9, 3.4), thick * 0.62, 0.3, m, 5, rows=KNOB))
    return out


def fingers(r, seed, m, many=15, n=6):
    """A clump of fingers grown together at the foot: thick and thin, tall and short, each swelling towards its round head, all leaning apart. Told from the tip, as the arms are."""
    c = random.Random(seed)
    out = [body([(0, -0.1 * r, 0, 0.62 * r, 0.6 * r, 0.6 * r), (0, 0.1 * r, 0, 0.66 * r, 0.62 * r, 0.62 * r), (0, 0.24 * r, 0, 0.42 * r, 0.4 * r, 0.4 * r), (0, 0.28 * r, 0, 0.05 * r, 0.05 * r, 0.05 * r)], m, NEAR, 10, 1, hide=["bottom"])]
    for q in range(many):
        a, d = 137.5 * q + c.uniform(-25, 25), 0.6 * r * math.sqrt((q + 0.3) / many)
        thick, high, lean, b = r * c.uniform(0.075, 0.17), r * c.uniform(0.45, 1.2) * (1.15 - 0.5 * d / r), 0.55 * d + r * c.uniform(-0.04, 0.12), c.uniform(0, 360)
        rows = [(0.0, 0.95), (0.45, c.uniform(0.66, 1.0)), (0.84, c.uniform(1.12, 1.4)), (0.96, 0.92), (1.0, 0.06)]
        out.append(body([(d * si(a) + lean * k ** 1.4 * si(a) + 0.05 * r * math.sin(5 * k) * si(b), high * k, d * co(a) + lean * k ** 1.4 * co(a) + 0.05 * r * math.sin(5 * k) * co(b), thick * w, thick * w, thick * w) for k, w in rows[::-1]], m, NEAR, n, 1, hide=["top"], fit=True))
    return out


def disc_net(many, make):
    """A net of many x many points over a disc, seen from above: make(x, z) gives each point, x and z from -1 to 1."""
    net = []
    for r in range(many):
        for q in range(many):
            a, b = 2 * q / (many - 1) - 1, 2 * r / (many - 1) - 1
            if a == b == 0:
                rr, ph = 0.0, 0.0
            elif abs(a) >= abs(b):
                rr, ph = a, math.pi / 4 * b / a
            else:
                rr, ph = b, math.pi / 2 - math.pi / 4 * a / b
            net.append([R4(v_) for v_ in make(rr * math.cos(ph), -rr * math.sin(ph))])
    return net


def lobes(r, seed, m, deep_, folds=9):
    """A brain coral: folds as thick as a wrist that wind side by side over a dome, each a rope with a round back that runs in from the edge, turns and runs out again; dark narrow valleys between them."""
    c = random.Random(seed)
    thick = 0.125 * r
    dome = lambda rho, a: (r * rho * si(a), r * (0.66 * math.sqrt(max(0.0, 1 - rho * rho)) - 0.08), r * rho * co(a))
    out = [body([(0, -0.3 * r, 0, 0.9 * r, 0.9 * r, 0.9 * r), (0, 0.05 * r, 0, 0.86 * r, 0.86 * r, 0.86 * r), (0, 0.3 * r, 0, 0.66 * r, 0.66 * r, 0.66 * r), (0, 0.46 * r, 0, 0.36 * r, 0.36 * r, 0.36 * r), (0, 0.52 * r, 0, 0.03 * r, 0.03 * r, 0.03 * r)], deep_, NEAR, 12, 1, hide=["bottom"])]
    step = 360 / folds
    for q in range(folds):
        a, far = step * q + c.uniform(-4, 4), (0.34 if q % 2 else 0.6) + c.uniform(-0.05, 0.05)
        half, f, wide = step * 0.25, c.uniform(0, 360), c.uniform(0.9, 1.1)
        line = [(1.0, -1.0), (0.9, -1.1), ((1 + far) / 2, -1.0), (far + 0.1, -0.85), (far, 0.0), (far + 0.1, 0.85), ((1 + far) / 2, 1.0), (0.9, 1.1), (1.0, 1.0)]
        ring = []
        for k, (rho, s) in enumerate(line):
            wind = 11 * si(520 * rho + f)
            x, y, z = dome(rho, a + s * half * (1.0 if rho > 0.6 else 1.4) + wind)
            ring.append((x, y - (0.3 * r if k in (0, 8) else 0), z, *[thick * wide * c.uniform(0.9, 1.14)] * 3))
        out.append(body(ring, m, NEAR, 7, 1, hide=["bottom", "top"]))
    out.append(body([(*dome(rho, a), *[thick * w] * 3) for rho, a, w in ((0.34, 215, 0.6), (0.27, 175, 1.1), (0.12, 120, 1.2), (0.1, 330, 1.2), (0.26, 5, 1.1), (0.34, 40, 0.6))], m, NEAR, 7, 1))
    return out


def drooping(r, seed, m, many=30):
    """A soft coral: a short pale trunk that forks and forks again into many thin arms that hang; furred twigs in a picture on planes all round it."""
    c, out = random.Random(seed), [body([(0, -0.12 * r, 0, 0.13 * r, 0.13 * r, 0.13 * r), (0, 0.2 * r, 0, 0.095 * r, 0.095 * r, 0.095 * r), (0, 0.38 * r, 0, 0.1 * r, 0.1 * r, 0.1 * r), (0, 0.46 * r, 0, 0.03 * r, 0.03 * r, 0.03 * r)], m, NEAR, 7, 1, hide=["bottom"])]
    tips = []
    for q in range(3):
        a, high, far = 120 * q + c.uniform(-25, 25), r * c.uniform(0.6, 0.78), r * c.uniform(0.16, 0.26)
        fork = (far * si(a), high, far * co(a))
        out.append(body([(fork[0] * k, 0.3 * r + (high - 0.3 * r) * k, fork[2] * k, 0.055 * r * w, 0.055 * r * w, 0.055 * r * w) for k, w in ((0, 1.2), (0.5, 0.95), (1.02, 0.8))][::-1], m, NEAR, 6, 1, hide=["top"], fit=True))
        for s in (-1, 1):
            b, up, out_ = a + s * c.uniform(25, 55), high + r * c.uniform(0.08, 0.3), far + r * c.uniform(0.14, 0.26)
            tip = (out_ * si(b), up, out_ * co(b))
            out.append(body([(*[u + (v_ - u) * k for u, v_ in zip(fork, tip)], 0.036 * r * w, 0.036 * r * w, 0.036 * r * w) for k, w in ((-0.05, 1.2), (0.6, 0.9), (1.02, 0.5))][::-1], m, NEAR, 5, 1, hide=["top"], fit=True))
            tips.append((*tip, b))
    for q in range(many):
        x, y, z, turn = tips[q % 6]
        a, long, thick, b = turn + c.uniform(-100, 100), r * c.uniform(0.35, 0.75), r * c.uniform(0.014, 0.022), c.uniform(-50, 50)
        rise, fall = c.uniform(0.15, 0.7), c.uniform(1.0, 1.7)
        pts = [(0.8 * long * k, long * (rise * k - fall * k * k)) for k in (0.0, 0.35, 0.7, 1.0)]
        out.append(body([(x + d * si(a + b * d / long), y + h_, z + d * co(a + b * d / long), thick * w, thick * w, thick * w) for (d, h_), w in zip(pts, (1.4, 1.0, 0.9, 0.2))][::-1], m, NEAR, 4, 1, hide=["top"], fit=True))
    return out + [part("card", "twigs_cream", NEAR, [0, R4(-0.1 * r), 0], size=[R4(2.1 * r), R4(1.5 * r)], picture=f"twigs_{1 + q % 2}", turn=[0, 36 * q + c.uniform(-8, 8), 0]) for q in range(5)]


def crust(surface, phi, t, r, seed, m, many=7):
    """A low knobbly crust with a ragged edge that follows the rock it grows on, whatever its slope."""
    c = random.Random(seed)
    p, q_ = c.uniform(0, 6.3), c.uniform(0, 6.3)
    here = surface(phi, t)[0]
    wide, up = math.dist(surface(phi + 4, t)[0], surface(phi - 4, t)[0]) / 8, math.dist(surface(phi, t + 0.15)[0], surface(phi, t - 0.15)[0]) / 0.3  # metres to a degree, metres to a step of t

    def point(x, z):
        edge = 1 + 0.15 * math.sin(2 * math.atan2(x, z) + p) + 0.09 * math.sin(5 * math.atan2(x, z) + q_)
        at, n = surface(phi + r * x * edge / max(wide, 1e-3), t - r * z * edge / max(up, 1e-3))
        lift = 0.05 * math.sqrt(max(0.0, 1 - x * x - z * z)) + 0.024 * math.sin(7.5 * x + p) * math.sin(7.5 * z + q_) * (1 - x * x - z * z) - 0.014
        return [a + b * lift for a, b in zip(at, n)]
    return [shell(many, disc_net(many, point), 0.02, [0, 0, 0], m, NEAR, steps=1, hide=["back"])]


def sponge(r, seed, m):
    """A few open tubes that stand together."""
    c, out = random.Random(seed), []
    for q in range(3):
        a, d, t, high, lean = 137.5 * q, 0.42 * r * math.sqrt(q), r * c.uniform(0.2, 0.3), r * c.uniform(0.7, 1.3), c.uniform(0.05, 0.25) * r
        x, z = d * si(a), d * co(a)
        rows = [(x + lean * k * si(a), high * k, z + lean * k * co(a), t * w, t * w, t * w) for k, w in ((-0.1, 0.6), (0.3, 0.86), (0.7, 1.0), (0.95, 0.98), (1.0, 0.86))]
        out += [body(rows, m, NEAR, 8, 1, hide=["bottom"]), prism(0.004, round_(8, R4(t * 0.64)), [R4(x + lean * si(a)), R4(high + 0.002), R4(z + lean * co(a))], "sponge_dark", NEAR, turn=[-90, 0, 0])]
    return out


tuft = lambda r, m: [part("card", m, NEAR, [0, -0.02, 0], size=[R4(1.5 * r), R4(1.5 * r)], picture="tuft", turn=[0, a, 0]) for a in (10, 70, 130)]


def planted(rock, seed, plan, fill, greens):
    """A heap with what grows on it. `plan`: (what, radius, phi, t, how far it leans with the slope); then `fill` small things wherever there is still bare rock."""
    stone, surface = rock
    c, out, taken = random.Random(seed), list(stone), []

    def put(parts, r, phi, t, lean):
        at, n = surface(phi, t)
        d = [lean * n[0], lean * n[1] + 1 - lean, lean * n[2]]
        taken.append((at, r))
        out.extend(posed(parts, towards(d, c.uniform(0, 360)), [R4(a - 0.03 * b) for a, b in zip(at, n)]))
    for parts, r, phi, t, lean in plan:
        put(parts, r, phi, t, lean)
    for k in range(600):  # the bare rock between them: crusts first, that lie close and may touch one another
        if fill[0] <= 0:
            break
        phi, t, r = c.uniform(-100, 100), c.uniform(0.75, 3.3), c.uniform(0.17, 0.32)
        at = surface(phi, t)[0]
        if all(math.dist(at, q) > 0.6 * r + 0.55 * s for q, s in taken):
            fill = (fill[0] - 1, fill[1])
            taken.append((at, 0.5 * r))
            out += crust(surface, phi, t, r, k, c.choice(("crust_mauve", "crust_lichen", "crust_mauve", "crust_lichen", "crust_slate")), 7 if r > 0.27 else 6)
    for k in range(900):
        if fill[1] <= 0:
            break
        phi, t, r = c.uniform(-105, 105), c.uniform(0.6, 3.6), c.uniform(0.09, 0.2)
        at = surface(phi, t)[0]
        if all(math.dist(at, q) > 0.5 * (r + s) for q, s in taken):
            fill = (0, fill[1] - 1)
            pick = c.random()
            put(*((tuft(r * 1.2, c.choice(("tuft_green", "tuft_olive"))), r, phi, t, 0.6) if pick < 0.91 else (fingers(r, k, c.choice(greens), 5), r, phi, t, 0.6) if pick < 0.95 else (sponge(r, k, c.choice(("coral_sponge", "coral_mauve"))), r, phi, t, 0.5)))
    return out


REEFS = [  # three heaps, in plain metres; the first two are drawn for the corners of the tank
    planted(heap(2.7, 1.8, 0.95, 5), 61, [(staghorn(0.62, 3, "coral_violet", 7), 0.4, -12, 3.6, 0.2), (lobes(0.36, 7, "coral_rust", "coral_rust_deep"), 0.4, -62, 2.3, 0.6), (fingers(0.36, 4, "coral_green", 15, 10), 0.34, 48, 1.9, 0.5), (fingers(0.27, 31, "coral_teal", 12, 10), 0.26, 16, 1.55, 0.6), (drooping(0.5, 33, "coral_cream"), 0.42, 68, 3.0, 0.25),
             (lobes(0.17, 9, "coral_rust", "coral_rust_deep", 6), 0.19, 2, 0.95, 0.7), (fingers(0.24, 41, "coral_rose", 12), 0.23, -86, 1.4, 0.5)], (15, 32), ("coral_mauve", "coral_teal", "coral_rose")),
    planted(heap(2.4, 1.7, 0.82, 12), 62, [(drooping(0.58, 9, "coral_cream"), 0.46, -38, 3.3, 0.2), (staghorn(0.46, 43, "coral_violet", 6), 0.32, 52, 3.1, 0.25), (lobes(0.33, 17, "coral_rust", "coral_rust_deep"), 0.36, 18, 1.8, 0.6), (fingers(0.32, 14, "coral_rose", 14, 10), 0.3, -22, 1.6, 0.5), (fingers(0.3, 44, "coral_green", 15), 0.29, -64, 1.5, 0.5),
             (fingers(0.2, 45, "coral_green", 10), 0.19, -48, 1.0, 0.6), (lobes(0.16, 19, "coral_rust", "coral_rust_deep", 6), 0.18, 46, 1.0, 0.7)], (15, 32), ("coral_mauve", "coral_teal", "coral_rose")),
    planted(heap(1.8, 1.4, 0.6, 21), 63, [(fingers(0.3, 25, "coral_green", 13, 10), 0.29, -40, 2.2, 0.4), (staghorn(0.42, 23, "coral_rose", 6), 0.3, 24, 3.4, 0.2), (lobes(0.24, 27, "coral_rust", "coral_rust_deep", 7), 0.27, 30, 1.5, 0.6)], (12, 26), ("coral_mauve", "coral_teal", "coral_rose"))]
CARD_REEF = (-1.7, 1.7, -0.1, 2.0)  # what the picture of a reef covers from in front (left, right, foot, head); drawn from these bodies by tools/make_reef_cards.py


def reef(k, x, z, yaw=0, when=None, round_=False):
    """A heap in its place; from further off its corals are a picture before it, and beside it too where one walks round it (`round_`)."""
    more = {"when": when} if when else {}
    side = 90 if yaw > 0 else -90
    places = [([f"{x} + {R4(0.75 * si(side))}", 0.26 + CARD_REEF[2], z], side), ([x, 0.26 + CARD_REEF[2], f"{z} + 0.95"], 0)] if round_ else [([x, 0.26 + CARD_REEF[2], f"{z} + 0.75"], yaw)]
    return [{**p, **more} for p in posed(REEFS[k], about(1, yaw), (x, 0.26, z))] + [part("card", "reef_card", AFAR, at, size=[CARD_REEF[1] - CARD_REEF[0], CARD_REEF[3] - CARD_REEF[2]], picture=f"reef_{k + 1}", turn=[0, a, 0], **more) for at, a in places]

# the rock along the far wall: heaps to the left and to the right that step back in ledges, low in the middle and against the side walls, so that the blue stands open
ACROSS, UP_ = 17, 7
chance_ = random.Random(2)
bump = lambda u, at, wide: math.exp(-((u - at) / wide) ** 2)
TOPS = [0.07 + 0.3 * bump(u, -0.74, 0.24) + 0.21 * bump(u, 0.8, 0.22) + 0.06 * bump(u, 0.25, 0.2) + chance_.uniform(-0.03, 0.04) for u in [2 * q / (ACROSS - 1) - 1 for q in range(ACROSS)]]
lying = lambda top, t: ((1 - t) ** 1.1 * (0.1 + 0.62 * top), top * t ** 0.75)  # how far out, how high, t from the sand up


def cliff():
    net = []
    for r in range(UP_):
        t = r / (UP_ - 1)
        for q in range(ACROSS):
            u, (out, high) = 2 * q / (ACROSS - 1) - 1, lying(TOPS[q], t)
            out += (0.06 * math.sin(9.4 * t + 2.1 * q) + chance_.uniform(-0.035, 0.035)) * (1 - t) * (r > 0)
            net.append([f"w * {R4(u * 0.498 + chance_.uniform(-0.012, 0.012) * (0 < q < ACROSS - 1))}", f"0.2 + h * {R4(high if r else -0.02)}", f"0 - d / 2 + 0.05 + d * {R4(max(0, out))}"])
    return shell(ACROSS, net, 0.03, [0, 0, 0], "rock_deep", ALL, steps=2, grain="z", hide=["back", "bottom", "left", "right"])


def far_reefs():
    """More reef behind and above, in the blue: pictures of the heaps, in the colours of deep water, that stand on the ledges of the far rock."""
    out = []
    c = random.Random(17)
    places = [(-0.84 + 0.112 * k + c.uniform(-0.03, 0.03), c.uniform(0.28, 0.42), c.uniform(1.1, 1.6)) for k in range(16)] + [(u, c.uniform(0.66, 0.84), c.uniform(1.1, 1.6)) for u in (-0.84, -0.74, -0.63, -0.52, -0.42, 0.22, 0.6, 0.72, 0.84)]
    for n, (u, t, wide) in enumerate(places):
        f = (u + 1) / 2 * (ACROSS - 1)
        a, b = TOPS[int(f)], TOPS[min(ACROSS - 1, int(f) + 1)]
        away, high = lying(a + (b - a) * (f - int(f)), t)
        out.append(part("card", "reef_far", ALL, [f"w * {R4(u * 0.49)}", f"0.12 + h * {R4(high)} - {R4(0.12 * wide)}", f"0 - d / 2 + 0.2 + d * {R4(away)}"], size=[wide, R4(wide * (CARD_REEF[3] - CARD_REEF[2]) / (CARD_REEF[1] - CARD_REEF[0]))], picture=f"reef_{1 + n % 3}", turn=[0, 180 * (n % 2), 0]))
    return out


def sand():
    """The ground in three bands, bluer the farther back; one alone from afar."""
    c, out = random.Random(9), []
    edge = [[c.uniform(-0.035, 0.035) for _ in range(9)] for _ in range(2)]
    height = {}
    y_at = lambda q, z: height.setdefault((q, round(z, 3)), R4(0.27 + c.uniform(-0.04, 0.05)))
    line = lambda k, q: (0.5, 0.17 + edge[0][q], -0.15 + edge[1][q], -0.5)[k]
    for k, m in enumerate(("sea_sand_1", "sea_sand_2", "sea_sand_3")):
        rows = [[(q, line(k, q) + (line(k + 1, q) - line(k, q)) * s) for q in range(9)] for s in (0, 0.5, 1)]
        out.append(shell(9, [[f"w * {R4(q / 8 - 0.5)}", y_at(q, z), f"d * {R4(z)}"] for row in rows for q, z in row], 0.03, [0, 0, 0], m, MID, steps=2, hide=["back", "left", "right", "top", "bottom"]))
    return [*out, shell(5, [[f"w * {q / 4 - 0.5}", 0.27, f"d * {0.5 - r / 2}"] for r in range(3) for q in range(5)], 0.03, [0, 0, 0], "sea_sand_2", FAR, steps=1, hide=["back", "left", "right", "top", "bottom"])]


card = lambda name, wide, high, at, lv=ALL, m="sea_lit", **k: part("card", m, lv, at, size=[wide, high], picture=name, **k)

# ------------------------------------------------------------------ the tank
WALL_, TUNNEL_ = "form == 0", "form == 1"
SIDE_X = "(tw + (w / 2 - tw) * 0.5)"  # the middle of the water beside a tunnel
s1, m1 = school("fish_a", "jack", "na", "0 - w * 0.17", "h * 0.47", "d * 0.04", "min(d * 0.36, w * 0.24)", "h * 0.26", 40, ("Xaréus", "Jacks"), "form == 0 && many > 0")
s2, m2 = school("fish_b", "tuna", "nt", "w * 0.13", "h * 0.45", "0 - d * 0.22", "min(d * 0.24, w * 0.24)", "h * 0.16", 24, ("Atuns", "Tunas"), "form == 0 && nt > 0", 20, "_far")
s3, m3 = school("fish_c", "reef", "ny", "w > 6 ? w / 2 - 1.9 : 0.3", "1.5", "0 - d * 0.1", "0.95", "0.8", 34, ("Peixes do recife", "Reef fish"), "form == 0 && ny > 0", 30)
s4, m4 = school("fish_d", "jack", "na + nt", "0", "(ht + h) / 2 + 0.05", "0", "min(w, d) * 0.42", "(h - ht) * 0.5", 38, ("Xaréus", "Jacks"), "form == 1 && many > 0", 40)
s5, m5 = school("fish_e", "reef", "ny", SIDE_X, "1.6", "d * 0.12", "min(1, (w / 2 - tw) * 0.34)", "0.8", 34, ("Peixes do recife", "Reef fish"), "form == 1 && ny > 0 && w > 2 * tw + 3.8", 50)
ARCH = [[f"0 - tw * {co(180 * q / 12)}", f"th + tw * {si(180 * q / 12)}"] for q in range(13)]  # the tunnel's outline, from its left foot over to the right
PANES = [[[f"{x0}", 0.75], [x1, 0.75], [x1, "h - 0.45"], [f"{x0}", "h - 0.45"]] for x0, x1 in (("tw + 0.45", "max(tw + 0.5, w / 2 - 0.25)"), ("0 - max(tw + 0.5, w / 2 - 0.25)", "0 - tw - 0.45"))]
acw_f = lambda pts, s: pts if s > 0 else pts[::-1]  # an outline told for the right leaf, turned over for the left one
gate = lambda deep, z, m, lv, x="w / 2 + 0.2", top="h + 0.2", **k: prism(deep, [[f"0 - ({x})", 0], ["0 - tw", 0], *ARCH, ["tw", 0], [x, 0], [x, top], [f"0 - ({x})", top]], [0, 0, z], m, lv, **k)
tank = recipe("aquarium_tank", "Aquarium wall and tunnel", M + "acrylic windows 3 to 8 m high and up to 35 m long, 20 to 60 cm thick, tunnels 2 to 3 m wide with an arch 2.20 to 2.60 m high of acrylic 7 to 12 cm thick, tanks 4 to 10 m deep", ["w + 0.4", "h + 0.3", "d + 0.35"],
    [W(12, 4, 22), H(5.6, 3.4, 9), D(6, 3.4, 14), choice("form", "Montagem", "Layout", "wall", ("wall", "Parede de água", "Wall of water"), ("tunnel", "Túnel", "Tunnel")), length("sill", "Altura da mureta", "Height of the sill", 0.5, 0.1, 1.2, step=0.05, when=WALL_), length("tw", "Meia largura do túnel", "Half the tunnel's width", 1.25, 0.9, 1.6, step=0.05, when=TUNNEL_),
     count("many", "Peixes", "Fish", 36, 0, 70), switch("big", "Tubarão-baleia e raias", "Whale shark and rays", True), switch("shoal", "Cardume em bola", "Shoal in a ball", True), choice("front", "Diante do vidro", "Before the glass", "rail", ("rail", "Guarda-corpo baixo", "Low rail"), ("step", "Degrau para sentar", "Step to sit on"), ("none", "Nada", "Nothing"), when=WALL_),
     stuff("frame", "Moldura e paredes", "Surround and walls", "lacquer_graphite", "paint wall concrete stone metal"), stuff("rock", "Rochas", "Rocks", "reef_rock", "rock stone")],
    [  # the water: one picture on each wall, lit; the sand; the surface with its lamps over it
     card("sea_side", "d", "h - 0.12", ["0 - w / 2 + 0.02", 0, 0], turn=[0, 90, 0]), box(0.15, "h + 0.1", "d + 0.12", ["0 - w / 2 - 0.075", 0, 0], "frame", ALL), sand(), box("w", 0.05, "d", [0, 0, 0], "frame", MID, when="form == 0"),
     card("sea_top", "w", "d", [0, "h - 0.14", "0 - d / 2"], turn=[90, 0, 0]), box("w + 0.2", 0.12, 0.16, [0, "h + 0.24", "d * 0.12"], "steel_brushed", MID), box("w + 0.2", 0.04, 0.5, [0, "h + 0.2", "0 - d * 0.2"], "galvanised", MID), box(0.6, 0.06, 0.3, ["0 - w / 2 + (i + 0.5) * w / nl", "h + 0.18", "d * 0.12"], "lamp_cool", NEAR, count="nl"),
     # the wall of water
     on(WALL_, [card("sea", "w", "h - 0.12", [0, 0, "0 - d / 2 + 0.02"]), card("sea_side", "d", "h - 0.12", ["w / 2 - 0.02", 0, 0], turn=[0, 90, 0]), box("w + 0.3", "h + 0.1", 0.12, [0, 0, "0 - d / 2 - 0.06"], "frame", ALL), box(0.15, "h + 0.1", "d + 0.12", ["w / 2 + 0.075", 0, 0], "frame", ALL), cliff(), far_reefs(),
                prism(0.3, [["0 - w / 2 - 0.2", 0], ["w / 2 + 0.2", 0], ["w / 2 + 0.2", "h + 0.3"], ["0 - w / 2 - 0.2", "h + 0.3"]], [0, 0, "d / 2 - 0.1"], "frame", ALL, holes=[[["0 - w / 2 + 0.25", "sill"], ["w / 2 - 0.25", "sill"], ["w / 2 - 0.25", "h - 0.3"], ["0 - w / 2 + 0.25", "h - 0.3"]]]),
                box("w - 0.48", "h - sill - 0.28", 0.16, [0, "sill - 0.01", "d / 2 - 0.13"], "acrylic_sea", ALL), box(0.025, "h - sill - 0.3", 0.17, ["0 - w / 2 + (i + 1) * w / (np + 1)", "sill", "d / 2 - 0.13"], "acrylic_sea", NEAR, count="np"),
                on("front == 0", [rod(0.024, [["0 - w / 2 + 0.1", 0.52, "d / 2 + 0.75"], ["w / 2 - 0.1", 0.52, "d / 2 + 0.75"]], "steel_brushed", lv=MID, sides=8), pole(0.022, 0.5, ["0 - w / 2 + 0.1 + (w - 0.2) * i / nr", 0, "d / 2 + 0.75"], "steel_brushed", MID, 8, count="nr + 1"), pole(0.06, 0.012, ["0 - w / 2 + 0.1 + (w - 0.2) * i / nr", 0, "d / 2 + 0.75"], "steel_brushed", NEAR, 12, count="nr + 1")]),
                on("front == 1", [box("w", 0.4, 0.5, [0, 0, "d / 2 + 0.3"], "frame", ALL, round=0.012), box("w - 0.02", 0.03, 0.46, [0, 0.4, "d / 2 + 0.31"], "carpet_graphite", MID, round=0.008)]),
                s1, s2, s3, reef(0, "0 - w / 2 + 1.45", "0 - d / 2 + max(1.1, d * 0.34)", when="w > 6"), reef(2, "0 - w / 2 + 1.15", "0 - d / 2 + 1.0", when="w <= 6"), reef(1, "w / 2 - 1.35", "0 - d / 2 + max(1.05, d * 0.3)", -20, "w > 6"), reef(2, "w * 0.05", "0 - d / 2 + d * 0.42", 12, "w > 10"), reef(2, "w / 2 - 4.6", "0 - d / 2 + d * 0.5", 160, "w > 16"),
                *[card("bubbles", 0.6, "h - 0.5", [f"0 - w * {x}", 0.34, f"0 - d * {z}"], MID, "bubble_", count=2, turn=[0, "i * 90 + 20", 0]) for x, z in ((0.33, 0.3), (0.4, 0.22))],
                on("big", [sharks(["w * 0.02", "h * 0.63", "0 - d * 0.06"], [4, 78, 5]), set_(moves_("rays", grown(manta_far, "mk")), ["w * 0.23", "h * 0.76", "0 - d * 0.24"], [-26, 118, 0]), set_(moves_("rays", grown(manta, "mk * 0.8")), ["w * 0.3", "h * 0.42", "d * 0.06"], [-40, 156, 14])]), on("shoal", ball_of_fish(["0 - w * 0.22", "h * 0.38", "0 - d * 0.04"], "rb", None))]),
     # the tunnel: an arch of acrylic through the tank, ribs, a path with a moving belt, two gates, a window on the right
     on(TUNNEL_, [gate(0.2, "d / 2", "frame", ALL, holes=PANES), gate(0.2, "0 - d / 2", "frame", ALL), gate(0.01, "d / 2 - 0.106", "sea_plain", ALL, "w / 2", "h - 0.12", holes=PANES), *[card("sea", "w / 2 - tw", "h - 0.12", [f"{s} * (w / 2 + tw) / 2", 0, "0 - d / 2 + 0.106"]) for s in (1, -1)], card("sea_upper", "2 * tw", "h - 0.12 - th - tw", [0, "th + tw", "0 - d / 2 + 0.106"]), gate(0.004, "0 - d / 2 + 0.104", "sea_plain", ALL, "tw + 0.01", "th + tw + 0.01"), box("max(0.05, w / 2 - tw - 0.7) + 0.08", "h - 1.12", 0.1, [f"{sg} * (tw + 0.45 + max(0.05, w / 2 - tw - 0.7) / 2)", 0.71, "d / 2 - 0.03"], "acrylic_sea", ALL, count=2), *[part("tube", "steel_brushed", MID, [0, 0, f"{s} * (d / 2 + 0.11)"], points=[[0, -0.02], [0.1, -0.02], [0.1, 0.02], [0, 0.02]][::s], path=[["0 - tw", 0, 0]] + [[a, b, 0] for a, b in ARCH] + [["tw", 0.0, 0]]) for s in (1, -1)],
         lathe(closed(["tw + 0.08", "0 - d / 2 + 0.1"], ["tw + 0.08", "d / 2 - 0.1"], ["tw", "d / 2 - 0.1"], ["tw", "0 - d / 2 + 0.1"]), [0, "th", 0], "acrylic_sea", ALL, sweep=180, turn=[90, 0, 0]), *[box(0.08, "th - 0.6", "d - 0.2", [f"{s} * (tw + 0.04)", 0.6, 0], "acrylic_sea", ALL) for s in (1, -1)], *[box(0.2, 0.6, "d - 0.2", [f"{s} * (tw + 0.02)", 0, 0], "frame", ALL, round=0.01) for s in (1, -1)],
         lathe([["tw + 0.0", -0.035], ["tw - 0.045", -0.035], ["tw - 0.045", 0.035], ["tw", 0.035]][::-1], [0, "th", "0 - d / 2 + d * (i + 1) / (nb + 1)"], "graphite", MID, sweep=180, turn=[90, 0, 0], count="nb"), box(0.045, "th - 0.6", 0.07, ["(i % 2 == 0 ? -1 : 1) * (tw - 0.0225)", 0.6, "0 - d / 2 + d * (floor(i / 2) + 1) / (nb + 1)"], "graphite", MID, count="nb * 2"),
         box("tw * 2", 0.36, "d", [0, 0, 0], "carpet_graphite", ALL), box("tw * 0.8", 0.03, "d", ["tw * 0.4", 0.36, 0], "rubber", MID), box(0.05, 0.04, "d", [f"tw * 0.4 + {sg} * tw * 0.42", 0.36, 0], "steel_brushed", NEAR, count=2),
         box(0.1, "h - 0.75", "d - 0.8", ["w / 2 + 0.05", 0.45, 0], "acrylic_sea", ALL), prism(0.2, [["0 - d / 2 - 0.1", 0], ["d / 2 + 0.1", 0], ["d / 2 + 0.1", "h + 0.2"], ["0 - d / 2 - 0.1", "h + 0.2"]], ["w / 2 + 0.1", 0, 0], "frame", ALL, turn=[0, 90, 0], holes=[[["0 - d / 2 + 0.4", 0.45], ["d / 2 - 0.4", 0.45], ["d / 2 - 0.4", "h - 0.3"], ["0 - d / 2 + 0.4", "h - 0.3"]]]),
         *[moves_(f"door_{n}", [prism(0.05, acw_f([[0, 0.36], [f"{s} * (tw - 0.01)", 0.36], *[[f"{s} * (tw - 0.01) * {co(a)}", f"th + (tw - 0.01) * {si(a)}"] for a in turns]], s), [0, 0, "0 - d / 2"], "frame", lv, **({"holes": [[[f"{s} * tw / 2 + {R4(0.17 * co(a))}", R4(1.55 + 0.17 * si(a))] for a in range(0, 360, 30)]]} if lv == MID else {})) for lv, turns in ((MID, (0, 15, 30, 45, 60, 75, 90)), (FAR, (0, 45, 90)))]
                                 + [rod(0.014, [[f"{s} * 0.06", 1.1, "0 - d / 2 + 0.025"], [f"{s} * 0.06", 1.1, "0 - d / 2 + 0.08"], [f"{s} * 0.06", 1.7, "0 - d / 2 + 0.08"], [f"{s} * 0.06", 1.7, "0 - d / 2 + 0.025"]], "steel_brushed", lv=NEAR), disc_z(0.18, 0.012, [f"{s} * tw / 2", 1.55, "0 - d / 2"], "glass_smoke_", MID, 12)]) for n, s in ((1, -1), (2, 1))],
         s4, s5, reef(0, f"0 - {SIDE_X}", "0 - d * 0.16", 48, "w > 2 * tw + 3.8", True), reef(1, SIDE_X, "d * 0.12", -48, "w > 2 * tw + 3.8", True), on("big", [sharks(["0 - tw * 0.3", "(ht + h) / 2 + 0.1", 0], [0, 16, 0]), set_(moves_("rays", grown(manta, "mk * 0.8")), [SIDE_X, "h * 0.62", "0 - d * 0.1"], [-20, 190, 0], when="w > 7")]), on("shoal", ball_of_fish([f"0 - {SIDE_X}", "h * 0.5", "d * 0.12"], "min(rb, (w / 2 - tw) * 0.36)", None))])],
    dict(th="1.35", ht="th + tw + 0.08", na="ceil(many * 0.4)", nt="floor(many * 0.2)", ny="many - na - nt", nb="max(1, round(d / 1.5) - 1)", nr="max(2, round(w / 2))", np="max(1, round(w / 3.6) - 1)", nl="max(2, round(w / 1.8))",
         room_="(form == 0 ? min(9, w * 0.48, h * 1.05, d * 1.15) : min(5.2, (h - ht) * 2.6, d * 0.8))", mk="min(3.2, w * 0.21, h * 0.45, d * 0.42)", rb="min(0.95, h * 0.17, d * 0.19, w * 0.13)"),
    over=0.75, loose=True, clear=dict(front=2),
    moving=[m1, m2, m3, m4, m5, dict(id="door_1", name=two("Porta do túnel, esquerda", "Tunnel door, left"), kind="hinge", axis=[0, 1, 0], each=1, at=["0 - tw", 0, "0 - d / 2"], open=95, seconds=1.4, when=TUNNEL_), dict(id="door_2", name=two("Porta do túnel, direita", "Tunnel door, right"), kind="hinge", axis=[0, 1, 0], each=1, at=["tw", 0, "0 - d / 2"], open=-95, seconds=1.4, when=TUNNEL_), dict(id="shoal", name=two("Cardume", "Shoal"), kind="hinge", axis=[0, 1, 0], each=1, at=[f"form == 0 ? 0 - w * 0.22 : 0 - {SIDE_X}", 0, "form == 0 ? 0 - d * 0.04 : d * 0.12"], open=-360, seconds=24, loop=True, when="shoal"),
            dict(id="cruise", name=two("Tubarão-baleia", "Whale shark"), kind="slide", axis=["form == 0 ? 1 : 0.2", 0, "form == 0 ? 0.1 : 1"], open="form == 0 ? w * 0.14 : d * 0.08", seconds=26, loop=True, sway=True, when="big"), dict(id="rays", name=two("Raias", "Rays"), kind="slide", axis=["form == 0 ? -1 : 0", 0, "form == 0 ? 0.2 : -1"], open="form == 0 ? w * 0.08 : d * 0.1", seconds=20, loop=True, sway=True, when="big && (form == 0 || w > 7)")],
    lights=[dict(at=["0 - w / 2 + (i + 0.5) * w / 3", "h - 0.5", "d * 0.14"], count=3, lumens=2600, kelvin=8500)],
    anchors=[anchor("look", "stand", ["form == 0 ? (i - 1) * w / 4 : 0 - tw * 0.4", "form == 0 ? 0 : 0.36", "form == 0 ? d / 2 + 1.6 : (i - 1) * d / 4"], "form == 0 ? 180 : 90", count=3)], facts=[fact("water", "Água", "Water", "w * d * (h - 0.4) * (form == 0 ? 1 : 0.7)", "m3")])

if __name__ == "__main__":
    save(tank)
