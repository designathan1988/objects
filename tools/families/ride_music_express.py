"""city.rides: the Music Express, a closed ring of coupled cars that runs over a hilly round track, through two arches of a painted wall, under a lit roof.
Usage: python tools/families/ride_music_express.py"""
import math

from lib import *
from ride_mexican_hat import LETTERS, PAINT, SECTION, SIDE, STRIP, at_, bulb_bar, co, diamond, lamps, pairs, pipe, ring, rides_on, si, soft, star

# ------------------------------------------------------------------ the hills
# The rail is lowest at the front. A beam hinged at the hub's height `yo` holds each car, so everything on the ring lies on straight lines from there.
HILL = lambda a: f"am * (1 - cos(hills * ({a})))"
LOW = 0.62  # the boards at the front
level = lambda a, rho: f"(yo + ({LOW} + {HILL(a)} - yo) * ({rho}) / rt)"  # the boards' height at an angle and a radius
PITCH, ROLL = lambda a: f"atan2(am * hills * sin(hills * ({a})), rt)", lambda a: f"0 - atan2({LOW} + {HILL(a)} - yo, rt)"
STEPS_ROUND = 60


def carried(many, a, rho, y, parts, id=None, roll=True, more=None):
    """Parts drawn once and set round the ring where they climb and lean with the track: x runs along it, z outwards. The place is k, `a` its angle, `y` its height."""
    out = []
    for p in flat_list(parts):
        q, m, own = dict(p), p.get("count", 1), {l["id"]: l["is"] for l in p.get("let", [])}
        assert "turn" not in p, "what is carried has no turn of its own"
        x, h, z = p["at"]
        half = f"({p['size'][1]}) / 2" if p["shape"] in ("box", "cyl") else "0"
        turned = lambda r: f"({x}) * m{r}0 + (({h}) + {half}) * m{r}1 + ({z}) * m{r}2"
        q["let"] = lets(**(dict(k="i") if m == 1 else dict(k=f"floor(i / ({m}))", j=f"i % ({m})")), **(more or {}), a_=a, sa="sin(a_)", ca="cos(a_)", p_=PITCH("a_"), sp="sin(p_)", cp="cos(p_)", f_=ROLL("a_") if roll else "0", sf="sin(f_)", cf="cos(f_)",
                        m00="cp * ca + sp * sf * sa", m10="sp * cf", m20="sp * sf * ca - cp * sa", m01="cp * sf * sa - sp * ca", m11="cp * cf", m21="sp * sa + cp * sf * ca", m02="cf * sa", m12="0 - sf", m22="cf * ca", **own)
        q["at"] = [f"({rho}) * sa + {turned(0)}", f"({y}) + {turned(1)} - {half}", f"({rho}) * ca + {turned(2)}"]
        q["turn"] = ["atan2(m21, m22)", "atan2(0 - m20, sqrt(m00 * m00 + m10 * m10))", "atan2(m10, m00)"]
        q["count"] = many if m == 1 else f"({many}) * ({m})"
        if id:
            q["moves"] = id
        out.append(q)
    return out


round_path = lambda rho, up, n=STEPS_ROUND: [[f"({rho}) * {si(a)}", f"{level(a, rho)} + {up}", f"({rho}) * {co(a)}"] for a in (q * 360 / n % 360 for q in range(n + 1))]
slab = lambda thick, low, high: [[-thick / 2, low], [thick / 2, low], [thick / 2, high], [-thick / 2, high]]


# ------------------------------------------------------------------ notes, stars, letters
def note(s, double=False):
    """A quaver, or two under one beam, as an outline with its head at the origin."""
    head = lambda x, y: [[x + 0.50 * co(a) * co(20) - 0.36 * si(a) * si(20), y + 0.50 * co(a) * si(20) + 0.36 * si(a) * co(20)] for a in (50, 90, 130, 170, 210, 250, 290, 330)]
    one = [[0.50, 0.08], [0.50, 1.10], [0.74, 0.92], [0.92, 0.56], [1.02, 0.88], [0.86, 1.24], [0.56, 1.70], [0.36, 1.72], [0.36, 0.42], *head(0, 0)]
    two_ = [[1.72, 0.28], [1.72, 1.92], [0.36, 1.66], [0.36, 0.42], *head(0, 0), [0.50, 0.08], [0.50, 1.28], [1.58, 1.48], [1.58, 0.62], *head(1.22, 0.2)]
    return [[round(x * s, 4), round(y * s, 4)] for x, y in (two_ if double else one)]


BLOCK = {**LETTERS, "M": (0.80, [[[0, 0], [0, 1]], [[0.02, 1], [0.40, 0.36]], [[0.40, 0.36], [0.78, 1]], [[0.80, 1], [0.80, 0]]]), "U": (0.60, [[[0, 1], [0, 0]], [[0, 0], [0.60, 0]], [[0.60, 0], [0.60, 1]]]), "S": (0.56, [[[0.56, 1], [0, 1]], [[0, 1], [0, 0.5]], [[0, 0.5], [0.56, 0.5]], [[0.56, 0.5], [0.56, 0]], [[0.56, 0], [0, 0]]]), "I": (0.0, [[[0, 0], [0, 1]]]), "C": (0.54, [[[0.54, 1], [0, 1]], [[0, 1], [0, 0]], [[0, 0], [0.54, 0]]]),
         "E": (0.52, [[[0, 0], [0, 1]], [[0, 1], [0.52, 1]], [[0, 0.5], [0.44, 0.5]], [[0, 0], [0.52, 0]]]), "X": (0.62, [[[0, 0], [0.62, 1]], [[0, 1], [0.62, 0]]]), "P": (0.54, [[[0, 0], [0, 1]], [[0, 1], [0.54, 1]], [[0.54, 1], [0.54, 0.46]], [[0.54, 0.46], [0, 0.46]]]), "R": (0.56, [[[0, 0], [0, 1]], [[0, 1], [0.54, 1]], [[0.54, 1], [0.54, 0.46]], [[0.54, 0.46], [0, 0.46]], [[0.14, 0.46], [0.56, 0]]]), " ": (0.75, [])}


JOINED = {"U": [[[0, 1], [0, 0], [0.60, 0], [0.60, 1]]], "S": [[[0.56, 1], [0, 1], [0, 0.5], [0.56, 0.5], [0.56, 0], [0, 0]]], "C": [[[0.54, 1], [0, 1], [0, 0], [0.54, 0]]], "E": [[[0.52, 1], [0, 1], [0, 0], [0.52, 0]], [[0, 0.5], [0.44, 0.5]]], "P": [[[0, 0], [0, 1], [0.54, 1], [0.54, 0.46], [0, 0.46]]], "R": [[[0, 0], [0, 1], [0.54, 1], [0.54, 0.46], [0, 0.46]], [[0.14, 0.46], [0.56, 0]]]}


def letters(text, cap, y, z, wide, deep, m, lv, gap=0.40, bulbs=False, x0=0.0):
    """Block letters of bars; with bulbs a bar is as long as a whole number of them. No two faces of them meet."""
    out, x, q = [], x0 - cap * (sum(BLOCK[c][0] for c in text) + gap * (len(text) - 1)) / 2, 0
    for c in text:
        for line in [] if bulbs else JOINED.get(c, []):
            ends = [*line]
            for e, n in ((0, 1), (-1, -2)):  # half its width further at both ends
                far = math.dist(line[e], line[n])
                ends[e] = [a + (a - b) / far * wide / 2 / cap for a, b in zip(line[e], line[n])]
            out.append(part("tube", m, lv, [0, y, f"{z} + {0.0008 * (q % 4):.4f}"], points=slab(wide, -deep / 2, deep / 2) if line[0][0] == line[1][0] else slab(deep, -wide / 2, wide / 2), path=[[round(x + cap * a, 4), round(cap * b, 4), 0] for a, b in ends]))
            q += 1
        for (ax, ay), (bx, by) in [] if c in JOINED and not bulbs else BLOCK[c][1]:
            long, slope = cap * math.dist((ax, ay), (bx, by)) + wide, math.degrees(math.atan2(by - ay, bx - ax))
            long = 0.12 * (2 * math.floor((long / 0.12 - 0.95) / 2) + 1) if bulbs else long
            out.append(box(round(long, 4), wide, deep, [round(x + cap * (ax + bx) / 2, 4), f"{y} + {cap * (ay + by) / 2 - wide / 2:.4f}", f"{z} + {0.0008 * (q % 4):.4f}"], m, lv, turn=[0, 0, round(slope, 2)]))
            q += 1
        x += cap * (BLOCK[c][0] + gap)
    return out


disc_lamps = lambda r, at, m="bulbs_warm", lv=MID, **k: lathe([[r, -0.03], [r, 0], [f"({r}) - 0.12", 0]], at, m, lv, turn=[90, 0, 0], **k)  # a ring of bulbs that looks to +z
round_ = lambda r, n: star(r, r, n)  # a disc with 2 n sides

# ------------------------------------------------------------------ the car, for two or three; x forward, y from the boards
PLATES = ["pa", "pc", "pe"]
FLANK = [[-0.86, 0.20, 0.06], [0.88, 0.20, 0.06], [0.93, 0.52, 0.12], [0.76, 0.74, 0.12], [0.38, 0.76, 0.08], [0.24, 0.42, 0.10], [0.06, 0.42, 0.10], [-0.10, 0.98, 0.22], [-0.52, 1.28, 0.26], [-0.90, 1.12, 0.22], [-0.93, 0.62, 0.2]]
PLATE = [[-0.82, 0.46, 0.06], [-0.05, 0.46, 0.06], [-0.18, 0.92, 0.16], [-0.53, 1.17, 0.18], [-0.82, 1.05, 0.14]]
SEAT = [[-0.60, 0.42], [-0.02, 0.46, 0.05], [0.00, 0.60, 0.06], [-0.40, 0.56, 0.06], [-0.56, 1.17, 0.05], [-0.68, 1.18, 0.04]]
rough = lambda points: [q[:2] for q in points]
both = lambda deep, points: [prism(deep, soft(points), [0, 0, 0], "pd", NEAR), prism(deep, rough(points), [0, 0, 0], "pd", [1, 1])]  # eased near, plain further off
car = [
    prism(0.05, soft(FLANK), [0, 0, f"{SIDE} * 0.72"], "pd", NEAR, count=2), prism(0.05, [[-0.90, 0.20], [0.90, 0.20], [0.90, 0.60], [0.40, 0.76], [0.15, 0.42], [-0.22, 1.16], [-0.90, 1.18]], [0, 0, f"{SIDE} * 0.72"], "pd", [1, 1], count=2),
    both(1.40, [[0.42, 0.22], [0.88, 0.22], [0.92, 0.56, 0.10], [0.76, 0.74, 0.10], [0.42, 0.74]]),  # the nose
    both(1.40, [[-0.88, 0.22], [-0.60, 0.22], [-0.68, 1.16], [-0.80, 1.14, 0.08], [-0.90, 0.70, 0.10]]),  # the back
    box(1.02, 0.03, 1.40, [-0.09, 0.22, 0], "tread_bright", NEAR, hide="left right"), box(0.30, 0.012, 1.36, [0.57, 0.738, 0], "tread_bright", NEAR, hide="bottom"),
    prism(0.68, soft(SEAT), [0, 0, f"{SIDE} * 0.345"], "seat", NEAR, count=2), prism(1.38, rough(SEAT), [0, 0, 0], "seat", [1, 1]),
    prism(0.02, soft(PLATE), [0, 0, 0.752], PLATES, NEAR, pick="k"), prism(0.02, rough(PLATE), [0, 0, 0.752], PLATES, [1, 1], pick="k"), box(0.36, 0.36, 0.02, [-0.46, 0.57, 0.764], "bulbs_warm", NEAR, fit=True, hide="back"), prism(0.02, soft([[0.40, 0.44, 0.04], [0.84, 0.44, 0.04], [0.84, 0.54, 0.08], [0.72, 0.68, 0.06], [0.42, 0.68, 0.05]]), [0, 0, 0.752], PLATES, NEAR, pick="k"), box(0.24, 0.12, 0.02, [0.60, 0.49, 0.764], "bulbs_red", NEAR, fit=True, hide="back"),
    box(1.80, 0.09, 0.03, [0.0, 0.26, 0.745], PLATES, MID, pick="k"), box(1.80, 0.13, 0.06, [0.0, 0.10, 0.73], "steel_brushed", MID),
    pipe(0.017, [[-0.70, 1.12, 0.60], [-0.66, 1.34, 0.52], [-0.66, 1.34, -0.52], [-0.70, 1.12, -0.60]], [0, 0, 0], "chrome", d=0.07),
    prism(0.03, [[-0.01, -0.03], [0.05, -0.03], [0.05, 0.03], [-0.01, 0.03]], [0.905, 0.56, f"{SIDE} * 0.48"], "opal_lit", NEAR, count=2), prism(1.16, SECTION(0.12, 8), [f"{SIDE} * 0.62", 0.12, 0], "rubber", NEAR, count=2),
    box(0.12, 0.30, 0.90, [0.955, 0.30, 0], "rubber", MID),  # the coupling to the next one, and its bellows
]
AXLE = (0.24, 0.40)
lap = [prism(0.03, [[-0.02, -0.03], [0.03, -0.04], [0.03, 0.0], [-0.14, 0.40], [-0.20, 0.40]], [AXLE[0], AXLE[1], f"{SIDE} * 0.62"], "graphite", NEAR, count=2), prism(1.24, SECTION(0.06, 8), [AXLE[0] - 0.17, AXLE[1] + 0.40, 0], "pb", NEAR), prism(1.24, SECTION(0.02, 4), [AXLE[0] - 0.05, AXLE[1] + 0.14, 0], "graphite", NEAR)]
# the beam that holds it from the hub, with its bulbs, and the cloth on both sides of it
INNER, OUTER = "(0.80 - rt)", "(0 - 0.80)"
beam = [
    sheet(0.012, [[f"{OUTER} * 0 - (rt - 0.80) * tan(180 / nc) - 0.004", 0.30, OUTER], ["(rt - 0.80) * tan(180 / nc) + 0.004", 0.30, OUTER], ["0.80 * tan(180 / nc)", 0.30, INNER], ["0 - 0.80 * tan(180 / nc)", 0.30, INNER]], [0, 0, 0], ["pe", "pc"], ALL, pick="k"),
    box(0.10, 0.12, "rt - 1.5", [0, 0.17, "0 - rt / 2 + 0.05"], "metal", NEAR, hide="top front back"),
]
beam_lamps = lamps([box(0.12, 0.05, "rt - 1.7", [0, 0.31, "0 - rt / 2 + 0.05"], ["bulbs_red", "bulbs_warm", "bulbs_blue", "bulbs_green"], MID, pick="k", hide="bottom front back")])
CAR = "(k + 0.37) * 360 / nc"
far_car = [prism(1.44, [[-0.88, 0.12], [0.90, 0.12], [0.90, 0.62], [0.40, 0.72], [0.02, 0.44], [-0.24, 1.14], [-0.84, 1.16]], [0, 0, 0], ["pd", "pa", "pc"], FAR, pick="k")]
train = carried("nc", CAR, "rt", f"{LOW} + {HILL('a_')} + 0.03", [car, beam, beam_lamps, far_car], "ride") + carried("nc", CAR, "rt", f"{LOW} + {HILL('a_')} + 0.03", lap, "bar")

# ------------------------------------------------------------------ the pavilion on the hub, which goes round with the cars
hub = rides_on("hub", [
    lathe([[0.95, 0.24], [1.0, 0.44], [0.86, 0.50], [0.62, 0.56]], [0, "yo", 0], "metal", MID), prism(0.62, round_(0.62, 4), [0, "yo + 0.86", 0], "pe", ALL, turn=[-90, 0, 0]), lathe([[1.06, 1.12], [1.06, 1.20], [0.62, 1.52], [0.34, 1.60]], [0, "yo", 0], "pa", MID), lathe([[1.06, 1.12], [0.60, 1.14]], [0, "yo", 0], "pb", NEAR),
    lathe([[0.36, 1.56], [0.33, 1.72], [0.22, 1.86], [0, 1.92]], [0, "yo", 0], "mirror_clean", MID), ring(8, "k * 45 + 22.5", 0.575, "yo + 0.56", [prism(0.02, [[-0.19, 0.06], [0.19, 0.06], [0.19, 0.54], [-0.19, 0.54]], [0, 0, 0.005], ["pc", "pb"], NEAR, pick="k"), prism(0.02, note(0.16), [-0.07, 0.17, 0.02], "pd", NEAR)]),
]) + rides_on("hub", lamps(ring(8, "k * 45", 0, "yo", [box(0.12, 0.60, 0.03, [0, 0.54, 0.62], "bulbs_warm", MID, hide="back top bottom"), box(0.12, 0.03, 0.56, [0, 1.36, 0.86], "bulbs_warm", MID, turn=[36, 0, 0], hide="bottom")])) + lamps([lathe([[1.0, 1.10], [1.07, 1.10], [1.07, 1.22]], [0, "yo", 0], "bulbs_red", MID)]))

# ------------------------------------------------------------------ the boards, the rails, the skirt, the fence: all follow the hills
quad = lambda r0, r1, n: [[f"({r0}) * sin(aa)", f"{level('aa', r0)}", f"({r0}) * cos(aa)"], [f"({r1}) * sin(aa)", f"{level('aa', r1)}", f"({r1}) * cos(aa)"], [f"({r1}) * sin(ab)", f"{level('ab', r1)}", f"({r1}) * cos(ab)"], [f"({r0}) * sin(ab)", f"{level('ab', r0)}", f"({r0}) * cos(ab)"]]
turns = lambda n: dict(aa=f"i * {360 / n}", ab=f"(i + 1) * {360 / n}")
boards = [
    sheet(0.05, quad("rt - 1.0", "rp", 60), [0, -0.025, 0], ["pa", "pb"], ALL, count=60, pick="i", let=turns(60)),
    *[part("tube", "steel_brushed", lv, [0, 0, 0], points=slab(0.05, -0.01, 0.03), path=round_path(f"rt + {x}", 0)) for x, lv in ((-0.52, NEAR), (0.52, NEAR))],
    sheet(0.03, [["rp * sin(aa)", 0.02, "rp * cos(aa)"], ["rp * sin(ab)", 0.02, "rp * cos(ab)"], ["rp * sin(ab)", f"{level('ab', 'rp')} - 0.03", "rp * cos(ab)"], ["rp * sin(aa)", f"{level('aa', 'rp')} - 0.03", "rp * cos(aa)"]], [0, 0, 0], ["pe", "enamel_night"], ALL, count=40, pick="i", let=turns(40)),
    # three bands of colour run along the skirt, bulbs along its top
    *[part("tube", m, lv, [0, 0, 0], points=slab(0.03, -0.045, 0.045), path=round_path("rp + 0.025", up, 40)) for m, up, lv in (("pc", -0.23, MID), ("pb", -0.33, MID), ("pa", -0.43, NEAR))],
    *lamps([part("tube", "bulbs_warm", MID, [0, 0, 0], points=[[0, -0.06], [0.03, -0.06], [0.03, 0.06], [-0.03, 0.06], [-0.03, -0.06]], path=round_path("rp + 0.03", -0.09, 40))]),
]
BAYS = "nf"
fence_at = "(ag2 + (360 - 2 * ag2) * (k + 0.5) / nf)"
gaps = lambda n: [[[f"0 - fw + 0.012 + (2 * fw - 0.012) * {q} / {n}", 0.16], [f"0 - fw + (2 * fw - 0.012) * {q + 1} / {n}", 0.16], [f"0 - fw + (2 * fw - 0.012) * {q + 1} / {n}", 0.96], [f"0 - fw + 0.012 + (2 * fw - 0.012) * {q} / {n}", 0.96]] for q in range(n)]
bay = [prism(0.014, [["0 - fw", 0.12], ["fw", 0.12], ["fw", 0.98], ["0 - fw", 0.98]], [0, 0, 0], "bars", NEAR, holes=gaps(8))]
open_path = lambda up, n: [[f"rf * sin({a})", f"{level(a, 'rf')} + {up}", f"rf * cos({a})"] for a in (f"(ag2 + (360 - 2 * ag2) * {round(q / n, 5)})" for q in range(n + 1))]
fence = [part("tube", "bars", ALL, [0, 0, 0], points=slab(0.05, -0.025, 0.025), path=open_path(1.0, 36)), part("tube", "cage_mesh", FROM_MID, [0, 0, 0], points=slab(0.01, -0.42, 0.42), path=open_path(0.55, 24)), carried(BAYS, fence_at, "rf * cos(fa)", level("a_", "rf"), bay, roll=False), carried("nf + 1", "(ag2 + (360 - 2 * ag2) * k / nf)", "rf", level("a_", "rf"), [box(0.05, 1.04, 0.05, [0, 0, 0], "bars", MID)], roll=False)]
# between the two gates: one bay of the same, level enough to be straight
XG = 1.70  # the middle of a gate
fence.append(at_("0", "yg", "rf * cos(asin_)", [box(1.72, 0.05, 0.05, [0, 0.98, 0], "bars", ALL), prism(0.014, [[-0.86, 0.12], [0.86, 0.12], [0.86, 0.98], [-0.86, 0.98]], [0, 0, 0], "bars", NEAR, holes=[[[round(-0.848 + 0.1712 * q, 4), 0.16], [round(-0.688 + 0.1712 * q, 4), 0.16], [round(-0.688 + 0.1712 * q, 4), 0.96], [round(-0.848 + 0.1712 * q, 4), 0.96]] for q in range(10)]), prism(0.04, round_(0.36, 10), [0, 0.56, 0], "pc", MID), prism(0.05, star(0.30, 0.13, 5), [0, 0.56, 0], "pb", MID), box(0.05, 1.04, 0.05, [f"{SIDE} * 0.87", 0, 0], "bars", MID, count=2)]))
LEAF = [[0.04, 0.10], [1.56, 0.10], [1.56, 0.96], [0.04, 0.96]]
leaf = lambda text: [prism(0.03, [[0.04, 0.40], [1.56, 0.40], [1.56, 0.84], [0.04, 0.84]], [0, 0, 0], "pa", MID), *[bar(0.02, [[0.04, y, 0], [1.56, y, 0]], [0, 0, 0], "bars", MID) for y in (0.12, 0.96)], *[bar(0.02, [[x, 0.1, 0], [x, 0.98, 0]], [0, 0, 0], "bars", NEAR) for x in (0.04, 0.80, 1.56)],
                     [part("tube", "pd", NEAR, [round(0.80 + mx, 4), round(0.50 + my, 4), 0.022 + 0.0008 * (q % 4)], points=SECTION(0.024, 4), path=[[round(-long / 2 * co(a), 4), round(-long / 2 * si(a), 4), 0], [round(long / 2 * co(a), 4), round(long / 2 * si(a), 4), 0]]) for q, (mx, my, long, a) in enumerate(strokes_of(text, 0.24))]]


def strokes_of(text, cap, gap=0.40):
    out, x = [], -cap * (sum(LETTERS[c][0] for c in text) + gap * (len(text) - 1)) / 2
    for c in text:
        for line in LETTERS[c][1]:
            for (ax, ay), (bx, by) in zip(line, line[1:]):
                out.append((x + cap * (ax + bx) / 2, cap * (ay + by) / 2, cap * math.dist((ax, ay), (bx, by)), math.degrees(math.atan2(by - ay, bx - ax))))
        x += cap * (LETTERS[c][0] + gap)
    return out


GATES = [("0 - 2.50", "EXIT", 92, ("Saída", "Way out")), ("0.90", "ENTER", 92, ("Entrada", "Way in"))]
gates = [rides_on(f"gate{q}", at_(x, "yg", "rf * cos(asin_)", leaf(text))) for q, (x, text, _, _) in enumerate(GATES)]
stairs = pairs([p for x in (-XG, XG) for p in (
    *[box(1.7, 0.04, 0.34, [x, f"yg * {q} / 3 - 0.04", f"zg + 0.17 + 0.30 * {2 - q}"], "tread_bright", MID) for q in (1, 2)], *[box(1.7, 0.012, 0.04, [x, f"yg * {q} / 3 - 0.006", f"zg + 0.32 + 0.30 * {2 - q}"], "safety_yellow", NEAR) for q in (1, 2)], *[box(1.7, "yg / 3 - 0.04", 0.02, [x, f"yg * {q} / 3", f"zg + 0.30 * {2 - q}"], "pe", MID) for q in (0, 1, 2)],
    sheet(0.05, [[x - 0.86, 0, 0.12], [x + 0.86, 0, 0.12], [x + 0.86, 0, -0.75], [x - 0.86, 0, -0.75]], [0, "yg - 0.022", "zg"], "tread_bright", MID), *[pipe(0.022, [[x + s * 0.86, 0, 0.62], [x + s * 0.86, 0.95, 0.62], [x + s * 0.86, "yg + 0.98", -0.05], [x + s * 0.86, "yg", -0.05]], [0, 0, "zg"], "bars", NEAR, d=0) for s in (-1, 1)],
    prism(1.7, [[-0.4, 0], [0.62, 0], [0, 0.55], [-0.4, 0.55]], [x, 0, "zg"], "pe", FAR, turn=[0, -90, 0]))])

# ------------------------------------------------------------------ columns, trusses, roof
roof_y = lambda z: f"(yb - ({ZF} - ({z})) * 0.035)"  # its underside: it falls to the back
ZF, ZB = "(rp - 0.7)", "(zw - 0.95)"  # its front and its back
cx, cz = "(rp - 0.28) * sin(ca_)", "(rp - 0.28) * cos(ca_)"
col = dict(ca_="i == 0 ? 70 : i == 1 ? 0 - 70 : i == 2 ? 117 : 0 - 117")
columns = [
    box(0.22, f"{roof_y(cz)} - 0.02", 0.22, [cx, 0.02, cz], "metal", ALL, count=4, let=col, hide="top bottom"), box(0.5, 0.03, 0.5, [cx, 0, cz], "steel", NEAR, count=4, let=col), box(0.32, 0.5, 0.32, [cx, f"{level('ca_', 'rp')} - 0.02", cz], "pb", MID, count=4, let=col),
    *lamps([box(0.03, f"{roof_y(cz)} - {level('ca_', 'rp')} - 1.2", 0.12, [f"{cx} + (i % 2 == 0 ? -0.125 : 0.125)", f"{level('ca_', 'rp')} + 0.6", cz], "bulbs_warm", MID, count=4, let=col, hide="top bottom"), box(0.12, f"{roof_y(cz)} - {level('ca_', 'rp')} - 1.2", 0.03, [cx, f"{level('ca_', 'rp')} + 0.6", f"{cz} + 0.125"], "bulbs_red", MID, count=2, let=col, hide="top bottom")]),
]
XC = "(rp - 0.28) * sin(70)"


def truss(a, b, deep, n, m="metal"):
    """Two chords and one lattice from a to b (points of formulas), `deep` high."""
    at = lambda t, y: [f"({a[k]}) + (({b[k]}) - ({a[k]})) * {t}" + (f" + {y}" if k == 1 else "") for k in range(3)]
    return [bar(0.035, [at(0, 0), at(1, 0)], [0, 0, 0], m, MID), bar(0.035, [at(0, -deep), at(1, -deep)], [0, 0, 0], m, MID), part("tube", m, NEAR, [0, 0, 0], points=SECTION(0.022, 4), path=[at(round(q / n, 4), -0.02 if q % 2 == 0 else 0.02 - deep) for q in range(n + 1)])]


depth = [truss((x, f"{roof_y(ZF)} - 0.06", ZF), (x, f"{roof_y(ZB)} - 0.06", ZB), 0.42, 22) for x in (f"0 - {XC}", f"0 - {XC} / 3", f"{XC} / 3", XC)]
across = [truss((f"0 - hw", f"{roof_y(z)} - 0.10", z), ("hw", f"{roof_y(z)} - 0.10", z), 0.36, 26) for z in ("(rp - 0.28) * cos(70)", "0.4", ZB)]
roof = [
    sheet(0.03, [["0 - hw + 2 * hw * i / 16", roof_y(ZF), ZF], ["0 - hw + 2 * hw * (i + 1) / 16", roof_y(ZF), ZF], ["0 - hw + 2 * hw * (i + 1) / 16", roof_y(ZB), ZB], ["0 - hw + 2 * hw * i / 16", roof_y(ZB), ZB]][::-1], [0, 0.015, 0], ["pe", "pd"], ALL, count=16, pick="i"),
    # boards along its two sides and its back
    sheet(0.05, [[f"{SIDE} * hw", f"{roof_y(ZF)} - 0.42", ZF], [f"{SIDE} * hw", f"{roof_y(ZB)} - 0.42", ZB], [f"{SIDE} * hw", f"{roof_y(ZB)} + 0.12", ZB], [f"{SIDE} * hw", f"{roof_y(ZF)} + 0.12", ZF]], [0, 0, 0], "pa", ALL, count=2, let=dict(j="i")), box("2 * hw", 0.54, 0.05, [0, f"{roof_y(ZB)} - 0.42", ZB], "pa", ALL),
    *lamps([part("tube", "bulbs_warm", MID, [0, 0, 0], points=STRIP, path=[[f"{SIDE} * hw", f"{roof_y(ZF)} - 0.40", ZF], [f"{SIDE} * hw", f"{roof_y(ZB)} - 0.40", ZB]], count=2, let=dict(j="i"))]),
    # rows of bulbs over the whole soffit, towards the front
    *lamps([part("tube", ["bulbs_warm", "bulbs_red"], MID, [0, 0, 0], points=STRIP, path=[["(i - 5.5) * hw / 6.6", f"{roof_y(ZF)} - 0.55", f"{ZF} - 0.7"], ["(i - 5.5) * hw / 6.6", f"{roof_y('zw + 0.4')} - 0.55", "zw + 0.4"]], count=12, pick="i")]),
    # struts from the front columns to the roof's front edge
    bar(0.05, [[f"{SIDE} * {XC}", 2.9, "(rp - 0.28) * cos(70) + 0.1"], [f"{SIDE} * {XC}", f"{roof_y(ZF)} - 0.45", f"{ZF} - 0.5"]], [0, 0, 0], "metal", MID, count=2, let=dict(j="i")),
]
# the fountain: rows of bulbs that rise from a ring over the hub and open out under the roof
TOP = f"({roof_y('0')} - 0.60)"
FALL = "(yo + 2.10)"
rib = [[0, FALL, 0.34], [0, f"{FALL} + ({TOP} - {FALL}) * 0.36", 0.42], [0, f"{FALL} + ({TOP} - {FALL}) * 0.68", 0.66], [0, f"{FALL} + ({TOP} - {FALL}) * 0.90", 1.10], [0, TOP, 1.75], [0, TOP, 2.75]]
fountain = [*lamps(ring(12, "k * 30 + 15", 0, 0, [part("tube", ["bulbs_warm", "bulbs_red"], MID, [0, 0, 0], points=STRIP, path=rib, pick="k")])), lathe([[0.28, -0.14], [0.46, -0.12], [0.46, 0.04], [0.28, 0.06]], [0, FALL, 0], "pa", MID), *lamps([lathe([[0.40, -0.11], [0.47, -0.11], [0.47, 0.01]], [0, FALL, 0], "bulbs_warm", MID)]), cyl(0.05, f"{TOP} - {FALL} + 0.5", [0, f"{FALL} - 0.05", 0], "metal", NEAR, hide="top bottom")]

# ------------------------------------------------------------------ the painted wall: it hangs over the cloth, and has two arches for the cars
ARCH = [(0, 0), (0.0, 0.62), (0.06, 0.80), (0.20, 0.93), (0.38, 1.0), (0.62, 1.0), (0.80, 0.93), (0.94, 0.80), (1.0, 0.62), (1.0, 0)]
arch_y = lambda f, foot: f"({foot}) + (yt - ({foot})) * {f}"
right = [[f"x1 + (x2 - x1) * {t}", f"yk + (yt - yk) * {f}" if 0 < f else ("yl" if t == 0 else "yk2")] for t, f in ARCH]  # from the middle outwards
left = [[f"0 - ({x})", y] for x, y in right[::-1]]
yw_top = f"{roof_y('zw')} - 0.04"
outline = [*[q for q in right[::-1]][:0], ["xo", "yk2"], ["xo", yw_top], ["0 - xo", yw_top], ["0 - xo", "yk2"], *left, *right]
wall_ = prism(0.10, outline, [0, 0, "zw"], "enamel_blue", ALL)
edge = lambda s: [[f"{s} * (x1 + (x2 - x1) * {t})", f"yk + (yt - yk) * {f}" if 0 < f else ("yl" if t == 0 else "yk2"), 0] for t, f in ARCH]
wz = lambda d: f"zw + {d}"
mid_y = f"((yl + {yw_top}) / 2)"
rays = [prism(0.02, [[f"0.55 * {co(a - 4)}", f"0.55 * {si(a - 4)}"], [f"2.9 * {co(a - 5.5)}", f"min(2.9 * {si(a - 5.5)}, {yw_top} - yl - 0.1)"], [f"2.9 * {co(a + 5.5)}", f"min(2.9 * {si(a + 5.5)}, {yw_top} - yl - 0.1)"], [f"0.55 * {co(a + 4)}", f"0.55 * {si(a + 4)}"]], [0, "yl + 0.12", wz(0.06)], m, MID) for a, m in zip((12, 34, 56, 124, 146, 168), ("pe", "pa", "pb", "pb", "pa", "pe"))]
EQ = (0.36, 0.72, 1.08, 1.44, 1.80, 1.44, 1.08, 0.72, 0.36)
painted = [
    wall_, rays,
    *lamps([box(0.24, round(high, 2), 0.03, [round((q - 4) * 0.34, 3), "yl + 0.22", wz(0.085)], ["bulbs_green", "bulbs_warm", "bulbs_red", "bulbs_pink", "bulbs_blue", "bulbs_pink", "bulbs_red", "bulbs_warm", "bulbs_green"][q], MID, hide="back left right top bottom") for q, high in enumerate(EQ)], "pc"),
    # keys of a piano along its foot
    box("2 * x1 - 0.2", 0.16, 0.03, [0, "yl + 0.02", wz(0.075)], "pd", MID), prism(0.03, [["0 - x1 + 0.1", 0.10], *[[f"(2 * x1 - 0.2) * {round((k + e) / 28 - 0.5, 4)}", y] for k in range(1, 28) if k % 7 not in (0, 3) for e, y in ((-0.28, 0.09), (-0.28, 0), (0.28, 0), (0.28, 0.09))], ["x1 - 0.1", 0.10]], [0, "yl + 0.09", wz(0.09)], "enamel_night", NEAR),
    # records with bulbs round them, notes and stars over the arches
    *[p for s in (-1, 1) for p in (prism(0.05, round_(0.62, 14), [f"{s} * (x1 - 0.95)", "yl + 1.25", wz(0.07)], "pc", MID), prism(0.03, round_(0.47, 14), [f"{s} * (x1 - 0.95)", "yl + 1.25", wz(0.10)], "enamel_night", MID), prism(0.03, round_(0.19, 9), [f"{s} * (x1 - 0.95)", "yl + 1.25", wz(0.115)], "pa", NEAR), prism(0.03, round_(0.05, 5), [f"{s} * (x1 - 0.95)", "yl + 1.25", wz(0.125)], "pd", NEAR), *lamps([disc_lamps(0.62, [f"{s} * (x1 - 0.95)", "yl + 1.25", wz(0.105)])], "pb"),
                                   *lamps([part("tube", "bulbs_red", MID, [0, 0, wz(0.05)], points=STRIP, path=edge(s))], "pa"), prism(0.03, note(0.26, s > 0), [f"{s} * (x1 + x2) / 2 - 0.2", f"yt + 0.14", wz(0.06)], "pb", MID), prism(0.03, star(0.20, 0.085, 5), [f"{s} * x2 - {s} * 0.1", f"{yw_top} - 0.32", wz(0.06)], "pa", NEAR), prism(0.03, star(0.15, 0.065, 5), [f"{s} * (x1 + 0.1)", f"{yw_top} - 0.25", wz(0.06)], "pc", NEAR), prism(0.03, note(0.17), [f"{s} * (x2 + xo) / 2 - 0.05", "yk2 + 2.0", wz(0.06)], "pc", NEAR), prism(0.03, star(0.17, 0.07, 5), [f"{s} * (x2 + xo) / 2", "yk2 + 1.35", wz(0.06)], "pb", NEAR))],
    # its frame behind, from the rear columns to the roof
    box("2 * xo", 0.12, 0.08, [0, "i == 0 ? yt + 0.1 : yl + 0.05", wz(-0.095)], "metal", NEAR, count=2, when="i == 0"), box("2 * x1", 0.12, 0.08, [0, "yl + 0.05", wz(-0.095)], "metal", NEAR), *[bar(0.03, [[f"{x} * x1", "yl + 0.1", wz(-0.10)], [f"{x} * x1", f"{yw_top} - 0.4", "zw - 0.86"]], [0, 0, 0], "metal", NEAR) for x in (-0.8, 0, 0.8)],
]

# ------------------------------------------------------------------ the front: a long board with a sunburst, discs and staves; a valance under it; the name on it
FZ = f"({ZF} + 0.06)"
wing = [("hw", 2.86), ("hw - 0.6", 2.94), ("hw - 1.5", 2.88), ("hw - 2.2", 2.60), ("hw - 2.9", 2.08), ("hw - 3.7", 1.62), ("hw - 4.6", 1.30), ("hw - 5.4", 1.14)]
dome = [(1.62 * co(a), 0.10 + 1.62 * si(a)) for a in (48, 62, 76, 90, 104, 118, 132)]
top_line = [[x, y] for x, y in wing] + [[round(x, 4), round(y, 4)] for x, y in dome] + [[f"0 - ({x})", y] for x, y in wing[::-1]]
front = [
    prism(0.12, [["0 - hw", 0], ["hw", 0], *top_line], [0, "yb", FZ], "pc", ALL), *lamps([part("tube", "bulbs_red", MID, [0, "yb", FZ], points=STRIP, path=[[x, f"{y} + 0.0", 0] for x, y in top_line])], "pa"),
    box("2 * hw + 0.1", 0.30, 0.10, [0, "yb - 0.02", f"{FZ} + 0.05"], "pa", ALL), *lamps([box("2 * hw", 0.12, 0.03, [0, f"yb + {y}", f"{FZ} + 0.115"], m, MID, hide="back left right top bottom") for y, m in ((0.0, "bulbs_warm"), (0.14, "bulbs_party"))]),
    # the sunburst
    *[prism(0.05, [[round(x * co(a - 90) - y * si(a - 90), 4), round(x * si(a - 90) + y * co(a - 90), 4)] for x, y in ((-0.07, 0.42), (0.07, 0.42), (0.17, 1.12), (0.15, 1.30), (0.08, 1.41), (0, 1.44), (-0.08, 1.41), (-0.15, 1.30), (-0.17, 1.12))], [0, "yb + 0.16", f"{FZ} + 0.08"], m, MID) for a, m in zip((14, 33, 52, 71, 90, 109, 128, 147, 166), ("pb", "enamel_orange", "pa", "enamel_red", "pe", "enamel_red", "pa", "enamel_orange", "pb"))],
    *lamps([box(0.12, 0.84, 0.02, [round(0.88 * co(a), 4), f"yb + 0.16 + {0.88 * si(a) - 0.42:.4f}", f"{FZ} + 0.115"], "bulbs_warm", MID, turn=[0, 0, a - 90], hide="back") for a in (14, 33, 52, 71, 90, 109, 128, 147, 166)], "pd"),
    prism(0.12, round_(0.40, 10), [0, "yb + 0.34", f"{FZ} + 0.10"], "pd", MID), prism(0.04, note(0.20, True), [-0.17, "yb + 0.20", f"{FZ} + 0.17"], "enamel_night", MID), *lamps([disc_lamps(0.40, [0, "yb + 0.34", f"{FZ} + 0.165"], "bulbs_red")], "pa"),
]
for s in (-1, 1):
    for x, y, r_, m, inner in ((1.16, 1.60, 1.04, "pe", "pa"), (3.00, 1.06, 0.68, "enamel_orange", "pb"), (4.24, 0.76, 0.42, "pb", "pd")):
        front += [prism(0.05, round_(r_, 14), [f"{s} * (hw - {x})", f"yb + {y}", f"{FZ} + 0.08"], m, MID), prism(0.05, star(r_ * 0.62, r_ * 0.27, 5), [f"{s} * (hw - {x})", f"yb + {y}", f"{FZ} + 0.10"], inner, MID), *lamps([disc_lamps(r_, [f"{s} * (hw - {x})", f"yb + {y}", f"{FZ} + 0.115"])], "pd")]
    front += [box("max(hw - 6.80, 0.1)", 0.025, 0.02, [f"{s} * (1.75 + max(hw - 6.80, 0.1) / 2)", "yb + 0.40 + 0.12 * i", f"{FZ} + 0.065"], "pd", NEAR, count=5), prism(0.03, note(0.17, True), [f"{s} * (1.75 + max(hw - 6.80, 0.1) * 0.36) - 0.12", "yb + 0.45", f"{FZ} + 0.08"], "enamel_night", MID, when="hw > 7.2"), prism(0.03, note(0.17), [f"{s} * (1.75 + max(hw - 6.80, 0.1) * 0.82) - 0.05", "yb + 0.58", f"{FZ} + 0.08"], "enamel_night", NEAR)]
vb = "hw / nv"  # half a bay of the valance
VAL = "(yb - 0.03)"
valance = [
    prism(0.03, [["0 - vb", -0.84], ["0 - vb * 0.72", -0.66], ["0 - vb * 0.36", -0.57], [0, -0.54], ["vb * 0.36", -0.57], ["vb * 0.72", -0.66], ["vb", -0.84], ["vb", 0], ["0 - vb", 0]], ["(i + 0.5 - nv / 2) * 2 * vb", VAL, f"{FZ} - 0.02"], ["pe", "pa"], ALL, count="nv", pick="i"),
    prism(0.05, note(0.19, True), ["(i + 0.5 - nv / 2) * 2 * vb - 0.17", f"{VAL} - 0.42", f"{FZ} - 0.02"], ["pb", "pc"], NEAR, count="nv", pick="i"),
    prism(0.05, round_(0.44, 12), ["(i - nv / 2) * 2 * vb", f"{VAL} - 0.52", f"{FZ} + 0.01"], ["pc", "pb"], MID, count="nv + 1", pick="i"), prism(0.07, star(0.28, 0.12, 5), ["(i - nv / 2) * 2 * vb", f"{VAL} - 0.52", f"{FZ} + 0.01"], ["pa", "pe"], NEAR, count="nv + 1", pick="i"), *lamps([disc_lamps(0.44, ["(i - nv / 2) * 2 * vb", f"{VAL} - 0.52", f"{FZ} + 0.045"], count="nv + 1")], "pd"),
]
valance = [{**p, "when": "i > 0 && i < nv"} if p.get("count") == "nv + 1" and "when" not in p else {**p, "when": f"({p['when']}) && i > 0 && i < nv"} if p.get("count") == "nv + 1" else p for p in flat_list(valance)]
SY, CAP = "(yb + 2.06)", 0.94
sign = [letters("MUSIC EXPRESS", CAP, SY, f"{FZ} + 0.02", 0.19, 0.16, "pa", MID), *lamps(letters("MUSIC EXPRESS", CAP, SY, f"{FZ} + 0.09", 0.12, 0.05, "bulbs_warm", MID, bulbs=True), "pd"), box(11.2, 0.86, 0.05, [0, f"{SY} + 0.04", f"{FZ} - 0.02"], "pa", FAR),
        *[box(12.2, 0.05, 0.05, [0, f"{SY} + {y}", f"{FZ} - 0.10"], "metal", MID) for y in (0.18, 0.74)], box(0.05, 2.0, 0.05, ["(i - 2.5) * 2.3", "yb + 1.0", f"{FZ} - 0.15"], "metal", MID, count=6), bar(0.022, [["(i - 1.5) * 3.2", f"{SY} + 0.6", f"{FZ} - 0.15"], ["(i - 1.5) * 3.2", "yb + 0.02", f"{FZ} - 1.3"]], [0, 0, 0], "metal", NEAR, count=4)]

# ------------------------------------------------------------------ loudspeakers beside the front columns, and the ticket booth where the operator sits
speakers = [p for s in (-1, 1) for p in at_(f"{s} * (rp - 0.05) * sin(50)", 0, "(rp - 0.05) * cos(50) + 1.0", [box(0.9, 0.2, 0.7, [0, 0, 0], "graphite", MID), *[p for q in range(3) for p in (box(0.76, 0.68, 0.56, [0, 0.2 + 0.70 * q, 0], "enamel_night", MID, round=0.02), cyl(0.27, 0.03, [0, 0.525 + 0.70 * q, 0.285], "steel_brushed", NEAR, turn=[90, 0, 0]), lathe([[0.24, 0.0], [0.10, -0.06], [0, -0.02]], [0, 0.54 + 0.70 * q, 0.305], "graphite", NEAR, turn=[90, 0, 0]))]], str(s * 30))]
KW, KH = 1.9, 2.35
half_ = KW / 2
booth = at_("kx", 0, "kx", [
    box(KW + 0.3, 0.14, KW + 0.3, [0, 0, 0], "concrete_fair", MID, hide="bottom", round=0.01), box(KW, 0.92, 0.06, [0, 0.14, f"{SIDE} * {half_ - 0.03}"], "pa", MID, count=2), box(0.06, 0.92, KW - 0.12, [f"{SIDE} * {half_ - 0.03}", 0.14, 0], ["pe", "pc"], MID, count=2, pick="j"), box(0.10, KH, 0.10, [f"(j % 2 == 0 ? -1 : 1) * {half_ - 0.05}", 0.14, f"(j < 2 ? -1 : 1) * {half_ - 0.05}"], "pb", MID, count=4),
    box(KW - 0.2, 1.05, 0.012, [0, 1.10, half_ - 0.04], "glass", MID), box(0.012, 1.05, KW - 0.2, [f"{SIDE} * {half_ - 0.04}", 1.10, 0], "glass", MID, count=2), box(KW - 0.2, 0.05, 0.40, [0, 1.06, half_ - 0.14], "oak_smoked", MID, round=0.006), box(0.80, 1.95, 0.04, [0, 0.16, -half_ + 0.005], "pc", MID, round=0.006), box(0.40, 0.55, 0.05, [0, 1.40, -half_ + 0.005], "glass_smoke", NEAR),
    prism(0.5, [[0, 0], [0.34, 0], [0.34, 0.05], [0, 0.16]], [0, 1.11, 0.42], "graphite", NEAR, turn=[0, 90, 0]), cyl(0.17, 0.05, [0, 0.74, 0.05], "plastic_black", NEAR), cyl(0.03, 0.6, [0, 0.14, 0.05], "steel", NEAR, hide="top bottom"),
    box(KW + 0.06, 0.26, KW + 0.06, [0, 2.23, 0], "pe", MID), prism(KW + 0.34, [[-half_ - 0.17, 0], [half_ + 0.17, 0], [half_ + 0.17, 0.10], [0.62, 0.34], [0.25, 0.44], [-0.25, 0.44], [-0.62, 0.34], [-half_ - 0.17, 0.10]], [0, 2.49, 0], "pb", ALL),
    prism(0.10, [[-0.86, 0], [0.86, 0], [0.92, 0.22], [0.86, 0.44], [-0.86, 0.44], [-0.92, 0.22]], [0, 2.70, half_ + 0.20], "pa", MID), box(KW, KH, KW, [0, 0.1, 0], "pa", FAR, hide="top bottom"), prism(0.05, note(0.30, True), [-0.28, 0.32, half_ + 0.012], "pb", NEAR), prism(0.05, star(0.16, 0.07, 5), [f"{SIDE} * 0.66", 0.62, half_ + 0.012], "pd", NEAR, count=2),
    [part("tube", "pd", NEAR, [round(mx, 4), round(2.80 + my, 4), half_ + 0.258 + 0.0008 * (q % 4)], points=SECTION(0.026, 4), path=[[round(-long / 2 * co(a), 4), round(-long / 2 * si(a), 4), 0], [round(long / 2 * co(a), 4), round(long / 2 * si(a), 4), 0]]) for q, (mx, my, long, a) in enumerate(strokes_of("TICKETS", 0.23, 0.36))],
], "0") + lamps(at_("kx", 0, "kx", [box(KW - 0.1, 0.12, 0.03, [0, 2.30, half_ + 0.04], "bulbs_warm", MID, hide="back")], "0"), "pb")

# ------------------------------------------------------------------ what moves
whole = " + ".join(f"sqrt(ch * ch + pow(am * abs(cos(hills * {a}) - cos(hills * {a + 6})), 2))" for a in range(0, 360, 6))
at_car = "((i + 0.37) * 360 / nc)"
PI_, FI_ = f"({PITCH(at_car)})", f"({ROLL(at_car)})"
x_, y_ = AXLE
hinge = [f"rt * sin({at_car}) + {x_} * (cos({PI_}) * cos({at_car}) + sin({PI_}) * sin({FI_}) * sin({at_car})) + {y_} * (cos({PI_}) * sin({FI_}) * sin({at_car}) - sin({PI_}) * cos({at_car}))",
         f"{LOW} + {HILL(at_car)} + 0.03 + {x_} * sin({PI_}) * cos({FI_}) + {y_} * cos({PI_}) * cos({FI_})",
         f"rt * cos({at_car}) + {x_} * (sin({PI_}) * sin({FI_}) * cos({at_car}) - cos({PI_}) * sin({at_car})) + {y_} * (sin({PI_}) * sin({at_car}) + cos({PI_}) * sin({FI_}) * cos({at_car}))"]
rail = [[f"rt * {si(a % 360)}", f"{LOW} + am * (1 - cos(hills * {a % 360}))", f"rt * {co(a % 360)}"] for a in range(0, 361, 6)]
RUN = 6
ride = recipe("music_express", "Music express", "Market sizes: Musik Express, Himalaya or Matterhorn type ride with 14 to 22 coupled cars for two or three, 40 to 60 people; one with 20 cars stands on 18 x 17 m; 12 to 13.5 turns per minute. From photographs: front 4.5 to 7.5 m high, hills of about 1 m",
    ["w", "h", "w"],
    [length("w", "Largura", "Width", 18, 16, 19, "r"), length("h", "Altura do letreiro", "Height of the sign", 8.5, 8.2, 9.2, "y"), count("hills", "Morros da pista", "Hills of the track", 3, 2, 4), length("rise", "Altura dos morros", "Height of the hills", 1.0, 0.5, 1.15, step=0.05),
     PAINT("pa", "Primeira cor", "First colour", "enamel_pink"), PAINT("pb", "Segunda cor", "Second colour", "enamel_yellow"), PAINT("pc", "Terceira cor", "Third colour", "enamel_turquoise"), PAINT("pe", "Quarta cor", "Fourth colour", "enamel_purple"), PAINT("pd", "Cor clara", "Light colour", "enamel_cream"),
     stuff("seat", "Assentos", "Seats", "leather_black", "leather plastic fabric"), PAINT("metal", "Estrutura", "Structure", "enamel_blue"), PAINT("bars", "Grade", "Fence", "galvanised"), switch("lit", "Luzes", "Lights", True)],
    [boards, train, hub, fence, gates, stairs, columns, depth, across, roof, fountain, painted, front, valance, sign, speakers, booth],
    dict(rp="w / 2 - 0.95", rt="rp - 1.98", rf="rp - 0.10", am="min(rise / 2, 0.245 * pow(rt / hills, 2))", yo=f"{LOW} + am", nc="round(2 * pi * rt / 1.93)", ag2="atan2(2.56, sqrt(rf * rf - 6.55))", asin_="atan2(1.7, sqrt(rf * rf - 2.89))", nf="round(2 * pi * rf / 1.55)", fa="(180 - ag2) / nf", fw="rf * sin(fa) - 0.03", yg=level("asin_", "rp"), zg="rp * cos(asin_) + 0.02",
         hw="w / 2 - 0.12", yb="h - 3.15", zw="0 - rt * 0.45", x1="sqrt((rt - 0.98) * (rt - 0.98) - zw * zw) - 0.22", x2="sqrt((rt + 0.95) * (rt + 0.95) - (zw - 0.05) * (zw - 0.05)) + 0.20", xo="sqrt((rp - 0.06) * (rp - 0.06) - zw * zw)", yl="yo + am + 0.55", yk="yl", yk2=f"{level('atan2(xo, zw)', 'rp')} - 0.03", yt=f"{LOW} + rise + 2.05", nv="2 * round(hw / 2.1)", vb="hw / nv", kx="w / 2 - 1.12", ch="2 * rt * sin(3)", whole=whole),
    over=0.16, loose=True, clear=dict(front=2),
    moving=[dict(id="ride", name=two("Girar", "Run"), kind="track", axis=[0, 1, 0], each="nc", at=[0, 0, 0], path=rail, start="whole * (i + 0.37) / nc", span=1.0, open="whole", seconds=RUN, loop=True), dict(id="hub", **{"with": "ride"}, name=two("Centro", "Hub"), kind="hinge", axis=[0, 1, 0], at=[0, 0, 0], open=360, seconds=RUN, loop=True),
            dict(id="bar", name=two("Travas", "Lap bars"), say=dict(pt=["Levantar", "Baixar"], en=["Raise", "Lower"]), kind="hinge", each="nc", axis=[f"cos({FI_}) * sin({at_car})", f"0 - sin({FI_})", f"cos({FI_}) * cos({at_car})"], at=hinge, open=-58, seconds=1.5, on="ride"),
            *[dict(id=f"gate{q}", name=two(*name), kind="hinge", axis=[0, 1, 0], at=[f"{x} + 0.04", 0, "rf * cos(asin_)"], open=o, seconds=1.2) for q, (x, _, o, name) in enumerate(GATES)]],
    lights=[dict(at=["(i - 1) * rt * 0.62", f"{roof_y('0')} - 1.0", "rt * 0.45"], count=3, lumens=4800, kelvin=3000, when="lit"), dict(at=[0, "yo + 2.0", "zw + 1.4"], lumens=3000, kelvin=2900, when="lit"), dict(at=["(i == 0 ? -1 : 1) * rt * 0.6", f"{roof_y('0')} - 1.0", "0 - rt * 0.9"], count=2, lumens=900, kelvin=2900, when="lit"), dict(at=[0, "yb + 0.6", "rp + 1.0"], lumens=1500, kelvin=2900, when="lit"), dict(at=["kx", 2.0, "kx"], lumens=600, kelvin=3000, when="lit")],
    anchors=[anchor("seat", "sit", [f"(rt + (i % 2 == 0 ? -0.34 : 0.34)) * sin((floor(i / 2) + 0.37) * 360 / nc)", f"{LOW} + {HILL('(floor(i / 2) + 0.37) * 360 / nc')} + 0.60", f"(rt + (i % 2 == 0 ? -0.34 : 0.34)) * cos((floor(i / 2) + 0.37) * 360 / nc)"], "(floor(i / 2) + 0.37) * 360 / nc + 90", count="2 * nc"), anchor("way_in", "stand", [XG, "yg", "rp - 0.7"], 180), anchor("way_out", "stand", [-XG, "yg", "rp - 0.7"], 0), anchor("operator", "hand", ["kx", 1.15, "kx + 0.4"], 0)],
    facts=[fact("seats", "Lugares", "Seats", "2 * nc"), fact("cars", "Carros", "Cars", "nc"), fact("track", "Volta da pista", "Length of the round", "whole", "m")])

if __name__ == "__main__":
    save(ride)
