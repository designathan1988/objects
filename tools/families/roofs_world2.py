"""build.roofs of other lands: straw, stone, cloth, snow, turf; and what stands on a roof. Usage: python3 tools/make.py roofs_world2.py"""
from roofs_world import *

STONE = lambda d, pt="Pedra", en="Stone", id="stone", when=None, kinds="rock stone masonry": stuff(id, pt, en, d, kinds, when)
R_ = lambda d, lo, hi, pt="Diâmetro", en="Diameter": length("w", pt, en, d, lo, hi, "r")

# ------------------------------------------------------------------ straw: one thick coat, drawn as one surface through rings of points, on any plan
FORMS = ("cottage", "Quatro águas de cantos moles", "Soft-cornered hip"), ("gable", "Duas águas", "Gabled"), ("round_", "Redonda", "Round"), ("oca", "Oca, até o chão", "Oca, down to the ground"), ("gassho", "Gassho, bem íngreme", "Gassho, very steep")
GABLED = "(form == 1 || form == 4)"
S_, C_ = lambda a: round(math.sin(math.radians(a)), 4), lambda a: round(math.cos(math.radians(a)), 4)
SLOPE_Y = lambda u: f"(ye + (hs - ye) * (({u}) - 0.05 * sin(180 * ({u}))))"  # a slope a little hollow, as straw settles


def ring(j, u, lift="0", dome=False):
    """What ring `j` of a coat needs to know, at the share `u` of the way from the eaves to the ridge and `lift` above the straw: half sizes A and B, corner radius R, height Y."""
    k = {f"u{j}": u, f"l{j}": lift}
    if dome:
        return k | {f"t{j}": f"88 * u{j}", f"m{j}": f"1 / sqrt(pow(cos(t{j}) / tb, 2) + pow(sin(t{j}) / hs, 2))", f"o{j}": f"l{j} * m{j} * cos(t{j}) / tb - tb * (1 - cos(t{j}))", f"A{j}": f"aa + o{j}", f"B{j}": f"bb + o{j}", f"R{j}": f"B{j}", f"Y{j}": f"hs * sin(t{j}) + l{j} * m{j} * sin(t{j}) / hs"}
    return k | {f"o{j}": f"l{j} * sin(sl)", f"A{j}": f"aa - (aa - rl) * u{j} + o{j}", f"B{j}": f"bb * (1 - u{j}) + o{j}", f"R{j}": f"form == 2 ? B{j} : min(B{j}, ro * (1 - 0.72 * u{j}) + o{j})", f"Y{j}": SLOPE_Y(f"u{j}") + f" + l{j} * cos(sl)", f"W{j}": f"amp * pow(max(0, 1 - u{j} / ur_), 1.7)"}


# plans: each point says where it lies between the straight part and the corner's arc: (x of A - R, x of R, z of B - R, z of R)
_right = lambda a: (1, S_(a), 1, C_(a))  # round the corner in front on the right, and the one behind it
_behind = lambda a: (1, C_(a), -1, -S_(a))
# all but the front, in pieces: the straw lies straight down each piece, so round a corner it fans out in three steps. (points, how many times: the second is turned round)
HALVES = [([f(a) for a in arc], 2) for f in (_right, _behind) for arc in ((0, 22.5, 45), (45, 67.5, 90))] + [([(1, 1, s, 0) for s in (1, 0, -1)], 2), ([(-s, 0, -1, -1) for s in (-1, -0.5, 0, 0.5, 1)], 1)]
ALL_REST = [(1, 0, 1, 1), _right(45), (1, 1, 1, 0), (1, 1, -1, 0), _behind(45), (1, 0, -1, -1), (-1, 0, -1, -1), (-1, -S_(45), -1, -C_(45)), (-1, -1, -1, 0), (-1, -1, 1, 0), (-1, -C_(45), 1, S_(45)), (-1, 0, 1, 1)]


def rest(rows, m, thick, lv, count_="1", **k):
    """What `bays` leaves of a hipped roof."""
    return [coat(points, rows, m, thick, lv, closed=False, turn=[0, f"floor(i / ({count_})) * 180" if count_ == "1" else "i < 6 ? 0 : 180", 0] if n_ > 1 else None, count=f"form == 0 ? {n_} * ({count_}) : 0", **k) for points, n_ in HALVES]


CIRCLE = [(0, S_(15 * j), 0, C_(15 * j)) for j in range(24)]


def spot(p, j):
    """Where point `p` of a plan lies on ring `j`."""
    cx, px, cz, pz = p
    put = lambda c, q, half: " + ".join([f"({c:.4f}) * ({half}{j} - R{j})"] * (c != 0) + [f"({q}) * R{j}"] * (q != 0)) or "0"  # noqa: E731
    return [put(cx, px, "A"), f"Y{j}", put(cz, pz, "B")]


def coat(plan, rows, m, thick, lv, more=None, closed=True, **k):
    """A coat through `rows`, each (share of the way up, how far above the straw), on a plan that closes on itself or on a part of one."""
    let = dict(more or {})
    for j, (u, lift) in enumerate(rows):
        let |= ring(j, u, lift)
    points = plan + plan[:1] if closed else plan
    return shell(len(points), [spot(p, j) for j in range(len(rows)) for p in points], thick, [0, 0, 0], m, lv, let=let, **k)


# a wave over a window: how far from its middle, in shares of its half width, and how high there: a broad round brow, level over the window
BROW = [(-1, 0), (-0.87, 0.13), (-0.72, 0.42), (-0.56, 0.72), (-0.38, 0.91), (-0.19, 0.98), (0, 1), (0.19, 0.98), (0.38, 0.91), (0.56, 0.72), (0.72, 0.42), (0.87, 0.13), (1, 0)]
BAY = {"mid": "(2 * (i % nb) + 1) / nb - 1", "half": "1 / nb"}  # one bay of the front to a window, told in shares of half its straight part


BROW_MID = BROW[1:-1]  # from farther off the wave ends where the next bay begins: one column there, not two
BROW_FAR = [(-0.84, 0.16), (-0.58, 0.7), (-0.25, 1), (0.25, 1), (0.58, 0.7), (0.84, 0.16)]


def bays(rows, m, thick, lv, more=None, over="1", brow=BROW, **k):
    """The front of a hipped roof, one surface to a bay, each with its wave. `over`: how many times (courses of palm)."""
    let = {**BAY, **(more or {})}
    for c, (x, _) in enumerate(brow):
        let[f"s{c}"] = f"mid + {x} * wave_ / ff"
    for j, (u, lift) in enumerate(rows):
        let |= ring(j, u, lift)
    ends = [("mid - half", 0)] + [(f"s{c}", h) for c, (_, h) in enumerate(brow)] + [("mid + half", 0)]
    path = [[f"({x}) * (A{j} - R{j})", f"Y{j}" + (f" + W{j} * {h}" if h else ""), f"B{j}"] for j in range(len(rows)) for x, h in ends]
    return shell(len(ends), path, thick, [0, 0, 0], m, lv, let=let, count=f"form == 0 ? nb * ({over}) : 0", **k)


# a gabled coat: from the eaves in front over a round ridge to the eaves behind, one surface to a bay; and a strip at each end that rolls down over the verge
SIDES_ = lambda shares: [(1, j) for j in range(len(shares))] + [(0, 0)] + [(-1, j) for j in reversed(range(len(shares)))]
VERGE = [("A0 - 0.45", 0), ("A0 - 0.14", 0.25), ("A0", 1)]


def slopes(shares):
    let = {"A0": "aa"}
    for j, u in enumerate(shares):
        let |= {f"u{j}": u, f"Z{j}": f"bb * (1 - u{j})", f"Y{j}": SLOPE_Y(f"u{j}"), f"W{j}": f"amp * pow(max(0, 1 - u{j} / ur_), 1.7)"}
    return let


def saddle(shares, m, thick, lv, brow=BROW, **k):
    let = {**BAY, **slopes(shares)}
    for c, (x, _) in enumerate(brow):
        let[f"x{c}"] = f"mid * ff + {x} * wave_"
    across = [("(mid - half) * ff", 0)] + [(f"x{c}", h) for c, (_, h) in enumerate(brow)] + [("(mid + half) * ff", 0)]
    path = [[x, "hs - 0.09" if side == 0 else f"Y{j}" + (f" + W{j} * {h}" if side == 1 and h else ""), f"{side} * Z{j}" if side else 0] for side, j in SIDES_(shares) for x, h in across]
    return shell(len(across), path, thick, [0, 0, 0], m, lv, let=let, count=f"{GABLED} ? nb : 0", **k)


def verges(shares, m, thick, lv, **k):
    path = [[x, ("hs - 0.09" if side == 0 else f"Y{j}") + (f" - {roll} * roll_" if roll else ""), f"{side} * Z{j}" if side else 0] for side, j in SIDES_(shares) for x, roll in VERGE]
    return shell(3, path, thick, [0, 0, 0], m, lv, let=slopes(shares), turn=[0, "i * 180", 0], count=f"{GABLED} ? 2 : 0", **k)


# the cut face at the eaves, from its rounded lower corner to its upper edge: (share up the slope, height in thicknesses, how far it stands out)
FACE = [("0.045", -1, 0), ("0", -0.86, 0.004), ("0", -0.45, 0.02), ("0", 0, 0.003)]
FACE_ROWS = [("0.045", "-th"), ("-0.002", "-th * 0.86"), ("-0.007", "-th * 0.45"), ("-0.001", "0.002")]


def gable_eaves(points, let, count_, lv=MID, **k):
    """The same face at the eaves of a gabled roof; `points`: across, (x, how much of the wave, how far rolled down)."""
    face_ = lambda u, h, o: [[x, f"{SLOPE_Y(u)} + {h} * th * cos(sl)" + (f" + amp * front * {w}" if w else "") + (f" - {r} * roll_" if r else ""), f"bb * (1 - {u}) + {h} * th * sin(sl) + {o}"] for x, w, r in points]  # noqa: E731
    return shell(len(points), [p for row in FACE for p in face_(*row)], 0.012, [0, 0, 0], "straw_ends", lv, let=let, count=count_, **k)


STEPS_UP = [0.0, 0.14, 0.34, 0.56, 0.78, 0.93]
BARE = dict(steps=2, hide=["back", "left", "right", "top", "bottom"])


def verge(side):
    """The cut end of the coat on a gable, `side` 1 or -1: a face from its lower to its upper edge, over the ridge from one eaves to the other."""
    order = [(1, u) for u in STEPS_UP] + [(0, 1)] + [(-1, u) for u in reversed(STEPS_UP)]
    order = order if side > 0 else order[::-1]
    x = f"{side} * (aa + 0.004)"
    out = lambda q, u: [x, SLOPE_Y(f"{u}") + " - roll_" if q else "hs - 0.09 - roll_", f"{q} * bb * {1 - u:.4f}" if q else 0]  # noqa: E731
    low = lambda q, u: [x, f"min(hs - 0.09 - th / cos(sl), {SLOPE_Y(f'{u}')} - th * cos(sl)) - roll_ * 0.4", f"{q} * max(0, bb * {1 - u:.4f} - th * sin(sl))" if q else 0]  # noqa: E731
    return shell(len(order), [low(*p) for p in order] + [out(*p) for p in order], 0.012, [0, 0, 0], "straw_ends", MID, when=GABLED, **BARE)


# the ridge: a second coat, in lobes. One surface to a lobe, over the top from its edge in front to its edge behind; at a hipped end a fan of lobes that rises to a small peak
LOBE = [(t / 4, round(math.sqrt(max(0, 1 - (t / 4) ** 2)), 3)) for t in range(-4, 5)]
RIDGE_ROWS = (("ue_", "rt_"), ("ue_ + 0.5 * (ut_ - ue_)", "rt_ * 1.04"), ("ut_", "rt_ * 0.96"))  # its edge, half way, where the round back begins
PEAK = lambda s: f"pk_ * pow(abs({s}), 3)"
BACK = (0.7, 0.4, 0.15)  # the round back: how far from the middle, in shares of its half width; the slope runs on into it and lies level on top
back_y = lambda r, peak: f"Y2 + (B2 * tan(sl) / 2 + {peak}) * {1 - r * r:.4f}"
LIES = "(form == 0 ? A{j} - R{j} : aa + (form == 4 ? 0.12 : 0.02))"


def lobes(m, lv, points=LOBE, one=False, js=(0, 1, 2), back=BACK, **k):
    let = {**({"nl": "1"} if one else {}), "mid": "(2 * i + 1) / nl - 1"}
    for j, (u, lift) in enumerate(RIDGE_ROWS):
        let |= ring(j, u, lift)
        let[f"L{j}"] = LIES.format(j=j)
    let["L3"] = "form == 0 ? rl : aa + (form == 4 ? 0.12 : 0.02)"
    down = lambda j, hang: f"lobe_ * {hang}" if j == 0 and hang else "0"  # noqa: E731
    rows = [(1, j, None) for j in js] + [(1, None, r) for r in back] + [(0, None, 0)] + [(-1, None, r) for r in reversed(back)] + [(-1, j, None) for j in reversed(js)]
    path = []
    for side, j, r in rows:
        for t, hang in points:
            s_ = f"(mid + {t} / nl)"
            if j is None:
                path.append([f"{s_} * (L2 + (L3 - L2) * {1 - r:.4f})", back_y(r, PEAK(s_)), f"{side * r} * B2" if side else 0])
            else:
                path.append([f"{s_} * L{j}", f"Y{j} - {down(j, hang)} * sin(sl)", f"{side} * (B{j} + {down(j, hang)} * cos(sl))"])
    return shell(len(points), path, "rt_ + 0.02", [0, 0, 0], m, lv, let=let, **k)


def fan(m, lv, turns, js=(0, 1, 2), back=BACK, **k):
    """The hipped end: `turns` pairs of an angle from the front round to the back and how far the edge hangs there."""
    let = {}
    for j, (u, lift) in enumerate(RIDGE_ROWS):
        let |= ring(j, u, lift)
    path = []
    for j in js:
        for a, hang in turns:
            down = f"lobe_ * {hang} * cos(sl)" if j == 0 and hang else "0"
            path.append([f"A{j} - R{j} + {S_(a)} * (R{j} + {down})", f"Y{j} - {down} * tan(sl)", f"{C_(a)} * (B{j} + {down})"])
    for r in (*back, 0):
        path += [[f"A2 - R2 + (rl - A2 + R2) * {1 - r:.4f}" + (f" + {S_(a) * r:.4f} * R2" if r else ""), back_y(r, "pk_"), f"{C_(a) * r:.4f} * B2" if r else 0] for a, _ in turns]
    return shell(len(turns), path, "rt_ + 0.02", [0, 0, 0], m, lv, let=let, turn=[0, "i * 180", 0], count="form == 0 ? 2 : 0", hide=["back", "left", "right", "top"], **k)


def rod_line(u, wide, lv):
    """The rods of the ridge as they look from farther off: one line all round it, on a hipped roof; along both sides, on a gabled one."""
    let = {**ring(0, u, "rt_ + 0.02"), **ring(1, f"{u} + {wide} / long_", "rt_ + 0.02")}
    loop = lambda j: [[f"{sx} * (A{j} - R{j}) + {S_(a)} * R{j}", f"Y{j}", f"{C_(a)} * B{j}"] for sx, turn in ((1, range(0, 181, 45)), (-1, range(180, 361, 45))) for a in turn]  # noqa: E731
    more = dict(steps=1, hide=["back", "left", "right", "top", "bottom"])
    return [shell(11, [*loop(0), loop(0)[0], *loop(1), loop(1)[0]], 0.01, [0, 0, 0], "hazel", lv, let=let, when="form == 0", **more),
            shell(2, [[f"{x} * aa", f"Y{j}", f"B{j}"] for j in (0, 1) for x in (-1, 1)], 0.01, [0, 0, 0], "hazel", lv, let=let, turn=[0, "i * 180", 0], count="form == 1 ? 2 : 0", **more)]


FAN = [(60 * q + 30 * (t + 1), h) for q in range(3) for t, h in LOBE[0 if q == 0 else 1:]]
# split hazel, a little crooked, close on the straw; every crossing pinned
hazel = lambda points, **k: tube(None, points, [0, 0, 0], "hazel", NEAR, points=circle("0.0095 * gs", 5), **k)  # noqa: E731
U_A, U_M, U_B = "(ue_ + 0.17 * (ut_ - ue_))", "(ue_ + 0.4 * (ut_ - ue_))", "(ue_ + 0.9 * (ut_ - ue_))"
U_C = "(ue_ + 0.65 * (ut_ - ue_))"
STICK = {"mid": "(2 * (i % nl) + 1) / nl - 1", "sd": "i < nl ? 1 : -1", "ra": "rand(i * 5 + 1) - 0.5", "rb": "rand(i * 5 + 2) - 0.5", "rc": "rand(i * 5 + 3) - 0.5"}


def on_ridge(s, u, lift="rt_ + 0.012"):
    """A point on the ridge coat of the side `sd`, at the share `s` of its length and `u` up the slope."""
    half = f"(form == 0 ? aa - (aa - rl) * ({u}) + ({lift}) * sin(sl) - min(bb * (1 - ({u})) + ({lift}) * sin(sl), ro * (1 - 0.72 * ({u})) + ({lift}) * sin(sl)) : aa)"
    return [f"clamp({s}, -1, 1) * {half}", f"{SLOPE_Y(u)} + ({lift}) * cos(sl)", f"sd * (bb * (1 - ({u})) + ({lift}) * sin(sl))"]


def sticks():
    many = "form < 2 ? 2 * nl : 0"
    out = [hazel([on_ridge("mid - 1 / nl", u), on_ridge(f"mid + 0.3 * {r} / nl", f"{u} + 0.006 * {r}", "rt_ + 0.013"), on_ridge("mid + 1 / nl", u)], let=STICK, count=many) for u, r in ((U_A, "ra"), (U_M, "rb"), (U_B, "rc"))]
    out += [hazel([on_ridge(f"mid - {q} / nl", U_M, "rt_ + 0.022"), on_ridge("mid + 0.05 * ra / nl", f"{U_C} + 0.006 * rb", "rt_ + 0.02"), on_ridge(f"mid + {q} / nl", U_B, "rt_ + 0.022")], let=STICK, count=many) for q in (1, -1)]
    pin = lambda s, u: tube(None, [on_ridge(s, u, "rt_ - 0.02"), on_ridge(s, u, "rt_ + 0.036 * gs")], [0, 0, 0], "hazel", NEAR, points=circle("0.012 * gs", 5), let=STICK, count=many)  # noqa: E731
    return out + [pin("mid", U_C), pin("mid + 1 / nl", U_M), pin("mid + 1 / nl", U_B)]


def fan_sticks():
    let = {}
    for j, u in enumerate((U_A, U_M, U_B, U_C)):
        let |= ring(j, u, "rt_ + 0.013")
    at = lambda a, j: [f"A{j} - R{j} + {S_(a)} * R{j}", f"Y{j}", f"{C_(a)} * B{j}"]  # noqa: E731
    more = dict(let=let, turn=[0, "i * 180", 0], count="form == 0 ? 2 : 0")
    level_ = [hazel([at(a, j) for a in range(0, 181, 15)], **more) for j in (0, 1, 2)]
    return level_ + [hazel([at(22.5 * q, 3 if q % 2 else 1 + (q // 2 + first) % 2) for q in range(9)], **more) for first in (0, 1)]


# an oca: open in front of its door below, closed above it
HALF_ = [("x", 0), ("x", 0.5), ("x", 1)] + [("e", S_(a), C_(a)) for a in (22.5, 45, 67.5, 90, 112.5, 135, 157.5)] + [("b", 1), ("b", 0.45)]


def oca_coat(rows, m, thick, lv, open_, more=None, **k):
    let = dict(more or {})
    for j, (u, lift) in enumerate(rows):
        let |= ring(j, u, lift, True)

    def at(p, j, side):
        z = f"B{j}" if p[0] == "x" else f"-B{j}" if p[0] == "b" else f"({p[2]}) * R{j}"
        x = f"dw / 2 + (A{j} - R{j} - dw / 2) * {p[1]}" if p[0] == "x" else f"(A{j} - R{j}) * {p[1]}" if p[0] == "b" else f"A{j} - R{j} + ({p[1]}) * R{j}"
        return [f"{side} * ({x})", f"Y{j}", z]
    points = [(p, 1) for p in HALF_] + [(p, -1) for p in HALF_[::-1]]
    points = points if open_ else points + points[:1]
    return shell(len(points), [at(p, j, s) for j in range(len(rows)) for p, s in points], thick, [0, 0, 0], m, lv, let=let, **k)


CLIMB = ("0", "0.14", "0.4", "0.7", "0.955")
TOP = ("1", "0")
CLIMB_ROWS = [(u, "0") for u in CLIMB]
COARSE_UP, FEW_UP = ("0", "0.3", "0.62", "0.955"), ("0", "0.45", "0.955")  # rows for the medium and the far level
FAR_ = dict(steps=1, hide=["back"])
WHERE = dict(xv="((2 * i + 1) / nb - 1) * ff")
IN_BROW = {"mid": "(2 * (i % nb) + 1) / nb - 1", "front": "i < nb ? 1 : 0"}
ACROSS_ = [("(mid - 1 / nb) * ff", 0, 0)] + [(f"mid * ff + {x} * wave_", h, 0) for x, h in BROW] + [("(mid + 1 / nb) * ff", 0, 0)]
LOBES64 = [(0, S_(360 / 64 * q), 0, C_(360 / 64 * q)) for q in range(64)]
thatch = recipe("roof_thatch", "Thick thatched roof", M + "water reed or straw 25 to 45 cm thick, slope of 45 to 60 degrees, a second coat 8 to 15 cm thick over the ridge, held by hazel rods and renewed every 10 to 15 years; Japanese gassho roofs of 60 degrees; ocas of 6 to 30 m, 5 to 10 m high", ["2 * aa", "h", "2 * bb"],
    [W(7.6, 3, 30), only("form != 2", D(4.6, 3, 16)), H(3.8, 2, 13, "Altura", "Height"), choice("form", "Forma", "Form", "cottage", *FORMS), length("eave", "Beiral", "Eaves", 0.5, 0.2, 1.4, step=0.05, when="form != 3"), length("thick", "Espessura da palha", "Thickness of the straw", 0.35, 0.25, 0.6), switch("waves", "Janelas sob ondas da palha", "Windows under waves of the straw", True, when="form < 2"),
     choice("coat", "Palha", "Thatch", "combed", ("combed", "Junco ou palha, penteada e aparada", "Reed or straw, combed and trimmed"), ("palm", "Palmeira, em fiadas", "Palm, in courses")), stuff("straw", "Cor da palha", "Colour of the straw", "straw_brown", "straw"), stuff("ridge", "Palha da cumeeira", "Ridge straw", "straw_brown", "straw"), WALL("wall_white", when="form == 1 || (form == 0 && waves)"), only("form == 4", WOOD("beam_old", "Tábuas do oitão", "Boards of the gable", "planks")), WOOD("weathered")],
    [# the coat, on its four plans
     *[bays(rows_, "straw", "th", lv_, steps=st, brow=brow_, hide=["left", "right", "top", "bottom"]) for rows_, lv_, st, brow_ in ((CLIMB_ROWS, NEAR, 2, BROW), ([(u, "0") for u in COARSE_UP], [1, 1], 1, BROW_MID))], bays([(u, "0") for u in FEW_UP], "straw", "th", FAR, steps=1, brow=BROW_FAR, hide=["left", "right", "top"]), rest([(u, "0") for u in FEW_UP], "straw", "th", FAR, steps=1, hide=["back", "left", "right", "top"]), *[rest(rows_, "straw", "th", lv_, steps=st, hide=["left", "right", "top", "bottom"]) for rows_, lv_, st in ((CLIMB_ROWS, NEAR, 2), ([(u, "0") for u in COARSE_UP], [1, 1], 1))],
     coat(CIRCLE, CLIMB_ROWS, "straw", "th", MID, when="form == 2", steps=2, hide=["top", "bottom"]),
     *[saddle(shares, "straw", "th", lv_, brow=brow_, steps=st, hide=["left", "right"] + ([] if lv_ == FAR else ["top", "bottom"])) for shares, lv_, st, brow_ in ((CLIMB, NEAR, 2, BROW), (COARSE_UP, [1, 1], 1, BROW_MID), (FEW_UP, FAR, 1, BROW_FAR))], *[verges(shares, "straw", "th", lv_, steps=st, hide=[] if lv_ == FAR else ["top", "bottom"]) for shares, lv_, st in ((CLIMB, NEAR, 2), (COARSE_UP, [1, 1], 1), (FEW_UP, FAR, 1))],
     oca_coat([("0", "0"), ("ud * 0.5", "0"), ("ud", "0")], "straw", "th", MID, True, when="form == 3", steps=3), oca_coat([("ud", "0"), ("ud + (1 - ud) * 0.3", "0"), ("ud + (1 - ud) * 0.6", "0"), ("ud + (1 - ud) * 0.85", "0"), ("ud + (1 - ud) * 0.97", "0")], "straw", "th", MID, False, when="form == 3", steps=3, hide=["top"]),
     # what is left of it from afar
     coat(CIRCLE[::2], [("0", "-th"), ("0", "0"), ("0.5", "0"), TOP], "straw", 0.02, FAR, when="form == 2", **FAR_),
     oca_coat([("0", "0"), ("0.3", "0"), ("0.65", "0"), TOP], "straw", 0.02, FAR, False, when="form == 3", **FAR_),
     # its cut edges: the ends of the straws, all of one length
     *[bays(FACE_ROWS, "straw_ends", 0.012, lv_, brow=brow_, **{**BARE, "steps": st}) for lv_, st, brow_ in ((NEAR, 2, BROW), ([1, 1], 1, BROW_MID))], *[rest(FACE_ROWS, "straw_ends", 0.012, lv_, **{**BARE, "steps": st}) for lv_, st in ((NEAR, 2), ([1, 1], 1))], coat(CIRCLE, FACE_ROWS, "straw_ends", 0.012, MID, when="form == 2", **BARE),
     *[gable_eaves(points, IN_BROW, f"{GABLED} ? 2 * nb : 0", lv_, turn=[0, "i < nb ? 0 : 180", 0], **{**BARE, "steps": st}) for points, lv_, st in ((ACROSS_, NEAR, 2), ([ACROSS_[0]] + ACROSS_[2:-2] + [ACROSS_[-1]], [1, 1], 1))], *[gable_eaves(points, {"A0": "aa", "front": "0"}, f"{GABLED} ? 2 : 0", turn=[0, "i * 180", 0], **BARE) for points in ([(x, 0, r) for x, r in VERGE], [(f"-({x})", 0, r) for x, r in reversed(VERGE)])], verge(1), verge(-1),
     # palm: courses hung one over the other, their lower edges ragged
     bays([("c / 7 - (c > 0 ? 0.015 : 0)", "0.11"), ("(c + 1) / 7 + 0.02", "0.02")], "straw", 0.05, MID, {"c": "floor(i / nb)"}, "coat == 1 ? 6 : 0", steps=2, hide=["left", "right"]), coat(CIRCLE, [("c / 7 - (c > 0 ? 0.015 : 0)", "0.11"), ("(c + 1) / 7 + 0.02", "0.02")], "straw", 0.05, MID, dict(c="i"), when="form == 2", count="coat == 1 ? 6 : 0", steps=2), rest([("c / 7 - (c > 0 ? 0.015 : 0)", "0.11"), ("(c + 1) / 7 + 0.02", "0.02")], "straw", 0.05, MID, "coat == 1 ? 6 : 0", more=dict(c="i % 6"), steps=2, hide=["left", "right"]),
     shell(len(ACROSS_) + 2, [[x, f"{SLOPE_Y(u)} + {l} * cos(sl)" + (f" + amp * front * pow(max(0, 1 - ({u}) / ur_), 1.7) * {h}" if h else ""), f"bb * (1 - ({u})) + {l} * sin(sl)"] for u, l in (("(c / 7 - (c > 0 ? 0.015 : 0))", 0.11), ("((c + 1) / 7 + 0.02)", 0.02)) for x, h, _ in [("mid * ff - ff / nb - (k_ == 0 ? 0.43 : 0)", 0, 0)] + ACROSS_ + [("mid * ff + ff / nb + (k_ == nb - 1 ? 0.43 : 0)", 0, 0)]], 0.05, [0, 0, 0], "straw", MID, let={"k_": "i % nb", "mid": "(2 * k_ + 1) / nb - 1", "front": "i % (2 * nb) < nb ? 1 : 0", "c": "floor(i / (2 * nb))"}, turn=[0, "front ? 0 : 180", 0], count=f"coat == 1 && {GABLED} ? 12 * nb : 0", steps=1, hide=["left", "right"]),
     oca_coat([("c * ud / 2", "0.11"), ("(c + 1) * ud / 2 + 0.02", "0.02")], "straw", 0.05, MID, True, dict(c="i"), when="form == 3", count="coat == 1 ? 2 : 0", steps=2), oca_coat([("ud + (1 - ud) * c / 5 - 0.012", "0.11"), ("ud + (1 - ud) * (c + 1) / 5 + 0.02", "0.02")], "straw", 0.05, MID, False, dict(c="i"), when="form == 3", count="coat == 1 ? 4 : 0", steps=2),
     # the ridge: a second coat with a scalloped edge, held by rods in a pattern
     lobes("ridge", NEAR, count="form == 0 || form == 1 || form == 4 ? nl : 0", steps=1), fan("ridge", NEAR, FAN, steps=1), lobes("ridge", [1, 1], [(t / 4, 0.7) for t in range(-4, 5)], True, count="form == 0 || form == 1 || form == 4 ? 1 : 0", steps=1), fan("ridge", [1, 1], [(a, 0.7) for a in range(0, 181, 30)], steps=1), lobes("ridge", FAR, [(t / 2, 0.7) for t in range(-2, 3)], True, (0, 2), (), count="form == 0 || form == 1 || form == 4 ? 1 : 0", steps=1), fan("ridge", FAR, [(a, 0.7) for a in range(0, 181, 45)], (0, 2), (), steps=1), rod_line(U_M, "0.035", [1, 1]), rod_line(U_B, "0.035", FROM_MID),
     coat(CIRCLE[::2], [("0.8", "0.1"), ("0.97", "0.12"), TOP], "ridge", 0.1, FAR, when="form == 2", steps=1, flat=True), *sticks(), *fan_sticks(),
     shell(65, [[f"{S_(360 / 64 * q)} * R{j}" + (f" + {S_(360 / 64 * q) * hang:.4f} * 0.09 * cos(sl)" if hang else ""), f"Y{j}" + (f" - {hang:.4f} * 0.09 * sin(sl)" if hang else "") + (" + 0.14" if j == 3 else ""), f"{C_(360 / 64 * q)} * R{j}" + (f" + {C_(360 / 64 * q) * hang:.4f} * 0.09 * cos(sl)" if hang else "")] for j in range(4) for q in range(65) for hang in [LOBE[q % 8][1] if j == 0 else 0]], 0.1, [0, 0, 0], "ridge", MID, let={**ring(0, "0.8", "0.1"), **ring(1, "0.9", "0.1"), **ring(2, "0.97", "0.12"), **ring(3, "1", "0")}, when="form == 2", steps=1, hide=["back", "top"]), lathe([[0.3, -0.1], [0.2, 0.05], [0.13, 0.2], [0.19, 0.3], [0.17, 0.42], [0.05, 0.5], [0, 0.5]], [0, "hs - 0.02", 0], "ridge", ALL, when="form == 2"), lathe([[0.15, 0], [0.165, 0.02], [0.165, 0.05], [0.15, 0.07]], [0, "hs + 0.16", 0], "wood", NEAR, when="form == 2"),
     # Japan: poles along the ridge, bamboo bent over it; the oca's ridge under crossed poles
     *[tube(0.05, [["-aa - 0.2", y, z], ["aa + 0.2", y, z]], [0, 0, 0], "wood", ALL, when="form == 4") for y, z in (("hs + 0.17", 0), ("hs + (rt_ + 0.02) / cos(sl) - 0.3 * tan(sl)", 0.3), ("hs + (rt_ + 0.02) / cos(sl) - 0.3 * tan(sl)", -0.3))],
     *[tube(0.028, [["x", "hs + 0.27", 0.02 * v], ["x", "hs + (rt_ + 0.05) / cos(sl) - 0.62 * tan(sl)", 0.62 * v]], [0, 0, 0], "wood", MID, let=dict(x="-aa + 0.25 + (2 * aa - 0.5) * i / (ng2 - 1)"), count="form == 4 ? ng2 : 0") for v in (1, -1)],
     tube(0.24, [["-rl - 0.25", "hs + 0.02", 0], ["-rl * 0.5", "hs + 0.04", 0], ["rl * 0.5", "hs + 0.04", 0], ["rl + 0.25", "hs + 0.02", 0]], [0, 0, 0], "ridge", ALL, when="form == 3 && rl > 0.1", bend=0.5), tube(0.035, [["x", "hs - 0.75", "-0.5 * v"], ["x", "hs + 0.42", "0.24 * v"]], [0, 0, 0], "wood", MID, let=dict(v="i % 2 == 0 ? 1 : -1", x="(-rl + 0.3) + (2 * rl - 0.6) * floor(i / 2) / (ng2 - 1) + v * 0.045"), count="form == 3 && rl > 0.5 ? 2 * ng2 : 0"),
     # the frame, seen from inside
     tube(0.045, [["x0", "ue(0.03)", "z0"], ["x0 + (x1 - x0) * ie(0.35)", "ue(0.35)", "z0 + (z1 - z0) * ie(0.35)"], ["x0 + (x1 - x0) * ie(0.7)", "ue(0.7)", "z0 + (z1 - z0) * ie(0.7)"], ["x1", "ue(0.97)", "z1"]], [0, 0, 0], "wood", NEAR, let=dict(sd="floor(i / nr) % 2", ph="(i % nr + 0.5) / nr", an="i * 360 / (2 * nr) + 360 / (4 * nr)", off="th * 0.95",
          x0="form == 2 || form == 3 ? cos(an) * (bb - off) + (cos(an) < 0 ? -1 : 1) * (aa - bb) : (2 * ph - 1) * (w / 2 - 0.25)", z0="form == 2 || form == 3 ? sin(an) * (bb - off) : (sd ? -1 : 1) * (bb - off)", x1="form == 2 || form == 3 ? (cos(an) < 0 ? -1 : 1) * (aa - bb) + cos(an) * 0.05 : clamp(x0, -rl, rl)", z1="form == 2 || form == 3 ? sin(an) * 0.05 : (sd ? -1 : 1) * 0.05"), count="2 * nr", when="form == 3 ? abs(x0) > dw / 2 + 0.1 || z0 < 0 : form > 1 || sd || nw_ < 1 || abs((x0 / ff + 1) * nb / 2 % 1 - 0.5) * 2 * ff / nb > wave_"),
     box("2 * aa - 0.3", 0.07, 0.07, [0, "ue(u_) - 0.02", "(i % 2 == 0 ? 1 : -1) * (bb - th * 1.12 - bb * u_)"], "wood", NEAR, let=dict(u_="(floor(i / 2) + 1) / 4.6"), count=f"{GABLED} ? 6 : 0", grain="x"), box("2 * rl", 0.16, 0.08, [0, "hs - th / cos(sl) - 0.2", 0], "wood", NEAR, when="form != 2 && form != 3 && rl > 0.3", grain="x"),
     # what stands under it: plates; the gable wall with its small windows; the doorway of an oca
     box("w - (form == 0 ? 0.5 : 0)", 0.14, 0.14, [0, 0, f"{sg} * (d / 2 - 0.07)"], "wood", MID, count="form == 3 || form == 2 ? 0 : 2", grain="x"), box(0.14, 0.14, "d - (form == 0 ? 0.7 : 0.28)", [f"{sg} * (w / 2 - 0.07)", 0, 0], "wood", MID, count="form == 3 || form == 2 ? 0 : 2", grain="z"), lathe([["w / 2 - 0.16", 0], ["w / 2", 0], ["w / 2", 0.14], ["w / 2 - 0.16", 0.14], ["w / 2 - 0.16", 0]], [0, 0, 0], "wood", MID, when="form == 2"),
     *[prism(0.1, [["-d / 2", 0], ["d / 2", 0], ["d / 2", "yb"], [0, "hs - th / cos(sl) - 0.02"], ["-d / 2", "yb"]], [f"{ends} * (w / 2 - 0.05)", 0, 0], "body", ALL, turn=[0, 90, 0], joined=True, count="form == 1 && gh > 0.3 ? 2 : 0", let=dict(yb="max(0.01, hs - (d / 2) * tan(sl) - th / cos(sl) - 0.02)"), holes=[[["-gw / 2", "gy"], ["gw / 2", "gy"], ["gw / 2", "gy + gh"], ["-gw / 2", "gy + gh"]]])],
     *[prism(0.1, [["-d / 2", 0], ["d / 2", 0], ["d / 2", "yb"], [0, "hs - th / cos(sl) - 0.02"], ["-d / 2", "yb"]], [f"{ends} * (w / 2 - 0.05)", 0, 0], "planks", ALL, turn=[0, 90, 0], joined=True, grain="y", count="form == 4 && gh > 0.3 ? 2 : 0", let=dict(yb="max(0.01, hs - (d / 2) * tan(sl) - th / cos(sl) - 0.02)"), holes=[[["-gw / 2", "gy"], ["gw / 2", "gy"], ["gw / 2", "gy + gh"], ["-gw / 2", "gy + gh"]]])],
     *[box(a, b, c, [f"{ends} * (w / 2 - {o})", y, z], m, ALL if m == "paper_shoji" else MID, count=f"{GABLED} && gh > 0.3 ? 2 : 0") for a, b, c, y, z, m, o in ((0.02, "gh", "gw", "gy", 0, "paper_shoji", "0.06"), (0.14, 0.06, "gw + 0.12", "gy - 0.06", 0, "wood", "0.04"), (0.14, 0.06, "gw + 0.12", "gy + gh", 0, "wood", "0.04"), (0.12, "gh", 0.05, "gy", "gw / 2 + 0.025", "wood", "0.04"), (0.12, "gh", 0.05, "gy", "-gw / 2 - 0.025", "wood", "0.04"), (0.06, 0.025, "gw", "gy + gh * 0.5", 0, "wood", "0.045"))],
     box(0.06, "gh", 0.025, ["(i < 5 ? -1 : 1) * (w / 2 - 0.045)", "gy", "gw * ((i % 5 + 1) / 6 - 0.5)"], "wood", NEAR, count=f"{GABLED} && gh > 0.3 ? 10 : 0"),
     box(0.05, 0.12, "max(0.2, 2 * (hs - th / cos(sl) - yy - 0.12 - 0.05 * (hs - ye)) / tan(sl) - 0.12)", ["(i % 2 == 0 ? -1 : 1) * (w / 2 + 0.02)", "yy", 0], "wood", MID, let=dict(yy="i < 2 ? 0 : i < 4 ? gy - 0.18 : gy + gh + 0.06"), count="form == 4 && gh > 0.3 ? 6 : 0", grain="z"),
     # under each wave a piece of wall with its casement
     when_("form < 2 && nw_ > 0", [prism(0.12, [["-wave_", 0], ["wave_", 0]] + [[f"{x} * wave_", f"vb + {h} * vh"] for x, h in reversed(BROW)], ["xv", 0, "d / 2 - 0.06"], "body", MID, let=WHERE, count="nw_"),
         prism(0.12, [["-wave_", 0], ["wave_", 0]] + [[f"{x} * wave_", f"vb + {h} * vh"] for x, h in reversed(BROW_FAR)], ["xv", 0, "d / 2 - 0.06"], "body", FAR, let=WHERE, count="nw_"),
         box("ww + 0.14", "wh + 0.14", 0.05, ["xv", 0.1, "d / 2 + 0.02"], "lacquer_white", FAR, let=WHERE, count="nw_", hide="top bottom left right back"), *[box("ww * 0.43", "wh * 0.92", 0.02, [f"xv + {k} * ww * 0.25", "0.17 + wh * 0.04", "d / 2 + 0.045"], "glass_smoke", FAR, let=WHERE, count="nw_", hide="top bottom left right back") for k in (-1, 1)],
         box("ww", "wh", 0.012, ["xv", "0.17", "d / 2 + 0.002"], "glass_smoke", MID, let=WHERE, count="nw_", hide="top bottom left right back"),
         prism(0.07, [["-ww / 2 - 0.07", "0.1"], ["ww / 2 + 0.07", "0.1"], ["ww / 2 + 0.07", "0.24 + wh"], ["-ww / 2 - 0.07", "0.24 + wh"]], ["xv", 0, "d / 2 + 0.025"], "lacquer_white", MID, let=WHERE, count="nw_", holes=[[[f"ww * {a} + {l}", f"0.17 + wh * {c} + {b}"], [f"ww * {a_} - {r}", f"0.17 + wh * {c} + {b}"], [f"ww * {a_} - {r}", f"0.17 + wh * {c_} - {t}"], [f"ww * {a} + {l}", f"0.17 + wh * {c_} - {t}"]] for a, a_, l, r in ((-0.5, 0, 0.0, 0.028), (0, 0.5, 0.028, 0.0)) for c, c_, b, t in ((0, 0.34, 0, 0.01), (0.34, 0.67, 0.01, 0.01), (0.67, 1, 0.01, 0))]),
         box("ww + 0.26", 0.05, 0.17, ["xv", 0.06, "d / 2 + 0.06"], "lacquer_white", MID, let=WHERE, count="nw_", hide="back")]),
     *[tube(0.06, [[f"{s} * (dw / 2 - 0.02)", 0, "bb + 0.02"], [f"{s} * (dw / 2 - 0.02)", "hs * sin(44 * ud)", "bb - tb * (1 - cos(44 * ud)) + 0.03"], [f"{s} * (dw / 2 - 0.02)", "yd + 0.1", "bb - tb * (1 - cos(88 * ud)) + 0.03"]], [0, 0, 0], "wood", ALL, when="form == 3") for s in (1, -1)],
     tube(0.07, [["-dw / 2 - 0.2", "yd - 0.03", "bb - tb * (1 - cos(88 * ud)) + 0.05"], ["dw / 2 + 0.2", "yd - 0.03", "bb - tb * (1 - cos(88 * ud)) + 0.05"]], [0, 0, 0], "wood", ALL, when="form == 3"),
     shell(2, [[f"{x} * dw / 2", f"hs * sin(88 * ud * {v})", f"bb - tb * (1 - cos(88 * ud * {v})) + 0.05"] for v in (0, 0.5, 1) for x in (-1, 1)], 0.02, [0, 0, 0], "fibre_dark", FAR, when="form == 3", steps=1, flat=True, hide=["back", "left", "right", "top", "bottom"])],
    dict(e_="form == 3 ? 0 : eave", hd="form == 2 ? w / 2 : d / 2", bb="hd + e_", aa="form == 2 ? bb : w / 2 + e_", th="min(thick, hd * 0.2)", tb="bb - 0.03", hs="h - (form == 2 ? 0.48 : form == 4 ? 0.36 : form == 3 ? 0.44 : 0.12)", sl0="atan2(hs - 0.35, bb)", ye="form == 3 ? 0 : max(th * cos(sl0) + 0.03, th / cos(sl0) + 0.16 - e_ * tan(sl0))", sl="form == 3 ? 20 : atan2(hs - ye, bb)", rl="form == 1 || form == 4 ? aa : form == 2 ? 0 : form == 3 ? aa - bb : max(0.05, aa - bb * 0.8)",
         ro="min(bb * 0.45, clamp((1.414 * e_ - 0.8 * th - 0.04) / 0.414, 0.4, 1.6))", roll_="form == 4 ? 0.03 : 0.09", gs="clamp(h / 4.5, 0.8, 1.8)", rt_="form == 4 ? 0.2 : 0.11 * min(gs, 1.5)", long_="sqrt(bb * bb + (hs - ye) * (hs - ye))", ue_="1 - min(0.42, (form == 4 ? 0.85 : 0.72) * gs / long_)", ut_="1 - min(0.12, 0.24 * gs / long_)", round_="0.24 * gs * (1 - cos(sl)) / max(0.3, sin(sl)) * 0.62", lobe_="form == 4 ? 0.03 : 0.1 * gs", pk_="form == 0 ? 0.13 * gs : 0.06 * gs", nl="clamp(round(2 * (form == 0 ? rl : aa) / (0.68 * gs)), 1, 40)",
         ff="form == 0 ? aa - min(bb, ro) : aa - 0.45", nw_="form < 2 && waves ? clamp(floor(2 * ff / (w > 14 ? 4.3 : 2.9)), 1, 7) : 0", nb="max(1, nw_)", ur_="min(1, 4.2 / long_)", ww="min(1.15, 2 * ff / nb * 0.4)", wave_="min(ff / nb * 0.98, ww / 2 + 1.25)", amp="nw_ > 0 ? min(1.15, (hs - ye) * 0.36) : 0", wh="clamp(ye - th * cos(sl) + amp - 0.42, 0.15, 0.8)", vb="max(0.05, ye + (hs - ye) * (e_ / bb - 0.05 * sin(180 * e_ / bb)) - th / cos(sl) + 0.2)", vh="amp * pow(max(0, 1 - e_ / bb / ur_), 1.7)",
         ud="atan2(min(0.95, 1.9 / hs), sqrt(1 - pow(min(0.95, 1.9 / hs), 2))) / 88", yd="hs * sin(88 * ud)", dw="1.1", ng2="max(2, min(12, round(2 * rl / 1.1)))", nr="max(5, min(16, round((aa + bb) / 0.75)))", gw="form == 4 ? min(2, d * 0.3) : min(1, d * 0.2)", gh="clamp((hs - th / cos(sl)) * 0.3, 0, 1.2)", gy="(hs - th / cos(sl)) * 0.24"),
    over=1.2, below=0.05, loose=True, facts=[fact("slope", "Inclinação", "Slope", "sl", "deg"), fact("straw_t", "Espessura da palha", "Thickness of the straw", "th", "m")])
IN = lambda u: f"(form == 3 ? 1 - cos(88 * ({u})) : ({u}))"  # noqa: E731
UNDER = lambda u: f"(form == 3 ? hs * sin(88 * ({u})) - th * 1.05 * sin(88 * ({u})) : ye + (hs - ye) * (({u}) - 0.05 * sin(180 * ({u}))) - th * 1.05 * cos(sl) - 0.08)"  # noqa: E731
thatch = eval(re.sub(r"\bue\(((?:[^()]|\([^()]*\))*)\)", lambda m: UNDER(m[1]), re.sub(r"\bie\(((?:[^()]|\([^()]*\))*)\)", lambda m: IN(m[1]), repr(thatch))))
held(thatch, "h", "min(h, (form == 2 ? w : d) * 1.25 + 1.2)")
held(thatch, "d", "form == 3 ? min(d, w - 1.6) : d")


# ------------------------------------------------------------------ tents of stone and of boards
TB = 7
at8 = lambda k: f"({k}) * 45"
tr_ = lambda j: f"(rt * {1 - j / TB:.4f} + 0.16 * sc)"
ty_ = lambda j: f"(yt + (hc - yt) * {j / TB:.4f})"
KEEL = [[-0.5, 0], [0.5, 0], [0.5, 0.42], [0.4, 0.62], [0.22, 0.78], [0.07, 0.9], [0, 1.06], [-0.07, 0.9], [-0.22, 0.78], [-0.4, 0.62], [-0.5, 0.42]]
tented = recipe("roof_tented", "Tented roof", M + "an eight-sided pyramid twice to three times as high as it is wide, 65 to 75 degrees steep; of boards or wood scales in the north, of brick and stone in the 16th and 17th centuries (Russia)", ["2 * rk", "h", "2 * rk"],
    [R_(4.6, 2.5, 16, "Largura do octógono", "Width of the octagon"), H(10, 5, 45, "Altura total", "Total height"), choice("form", "Construção", "Making", "wood", ("wood", "Madeira", "Wood"), ("stone", "Pedra com nervuras", "Ribbed stone")), length("drum", "Altura do corpo de baixo", "Height of the body below", 1.6, 0.4, 6, step=0.05), switch("arches", "Fileiras de arcos em quilha", "Rows of keel arches", True), choice("top", "Remate", "Top", "cross", ("cross", "Cúpula e cruz", "Dome and cross"), ("spike", "Cúpula e ponta", "Dome and spike")), stuff("tile", "Cobertura da tenda", "Covering of the tent", "lemekh_silver", "roofing stone wall wood"), stuff("body", "Corpo", "Body", "weathered", "wood wall stone masonry"), stuff("skin", "Cúpula", "Dome", "lemekh_silver", "roofing metal paint"), METAL("brass", "Cruz ou ponta", "Cross or spike")],
    [# the body: eight walls, logs or a plinth and a cornice, a window in every second one
     *[box("2 * rw * sin(22.5)", "drum_", 0.18, ["(rw * cos(22.5) - 0.09) * sin(i * 45)", 0, "(rw * cos(22.5) - 0.09) * cos(i * 45)"], "body", ALL, count=8, turn=[0, "i * 45", 0], hide="top bottom", joined=True)],
     cyl("0.5 * drum_ / nl * 1.04", "2 * rw * sin(22.5) + 0.3", ["(rw * cos(22.5) - 0.02) * sin(q * 45)", "drum_ * (floor(i / 8) + 0.5) / nl - rw * sin(22.5) - 0.15", "(rw * cos(22.5) - 0.02) * cos(q * 45)"], "body", NEAR, let=dict(q="i % 8"), turn=[0, "q * 45 + 90", 90] and [0, 0, 90], count="0"),
     sweep(circle("0.5 * drum_ / nl * 1.03", 6, 0, 0, 30), [["-rw * sin(22.5) - 0.18", 0, 0], ["rw * sin(22.5) + 0.18", 0, 0]], "body", NEAR, ["(rw * cos(22.5) - 0.03) * sin(q * 45)", "drum_ * (floor(i / 8) + 0.5) / nl", "(rw * cos(22.5) - 0.03) * cos(q * 45)"], let=dict(q="i % 8"), turn=[0, "q * 45", 0], count="form == 0 ? 8 * nl : 0"),
     box("2 * (rw + 0.1) * sin(22.5)", 0.16, 0.34, ["((rw + 0.1) * cos(22.5) - 0.17) * sin(i * 45)", "i < 8 ? 0 : drum_ - 0.16", "((rw + 0.1) * cos(22.5) - 0.17) * cos(i * 45)"], "body", ALL, count="form == 1 ? 16 : 0", turn=[0, "i * 45", 0]),
     *[box(a, b, c, [f"(rw * cos(22.5) + {o}) * sin(i * 90)", y, f"(rw * cos(22.5) + {o}) * cos(i * 90)"], m, MID, count="drum_ > 0.9 ? 4 : 0", turn=[0, "i * 90", 0]) for a, b, c, o, y, m in (("0.32 * sc", "drum_ * 0.4", 0.03, "0.14", "drum_ * 0.3", "ebonised"), ("0.46 * sc", 0.08, 0.1, "0.14", "drum_ * 0.7", "body"), ("0.46 * sc", 0.08, 0.1, "0.14", "drum_ * 0.3 - 0.08", "body"))], *[box("0.07 * sc", "drum_ * 0.4", 0.1, [f"(rw * cos(22.5) + 0.14) * sin(q * 90) + {s} * 0.2 * sc * cos(q * 90)", "drum_ * 0.3", f"(rw * cos(22.5) + 0.14) * cos(q * 90) - {s} * 0.2 * sc * sin(q * 90)"], "body", MID, let=dict(q="i"), count="drum_ > 0.9 ? 4 : 0", turn=[0, "i * 90", 0]) for s in (1, -1)],
     # the skirt that throws the water off, its boards cut to points
     sheet(0.05, [["rk * sin(22.5)", "drum_ - 0.1", "rk * cos(22.5)"], ["-rk * sin(22.5)", "drum_ - 0.1", "rk * cos(22.5)"], ["-(rt + 0.16 * sc) * sin(22.5)", "yt + 0.02", "(rt + 0.16 * sc) * cos(22.5)"], ["(rt + 0.16 * sc) * sin(22.5)", "yt + 0.02", "(rt + 0.16 * sc) * cos(22.5)"]], [0, 0, 0], "tile", ALL, turn=[0, "i * 45", 0], count=8),
     prism(0.03, [["x_ - s_ / 2 + 0.004", 0.12], ["x_ - s_ / 2 + 0.004", 0], ["x_", "-0.1"], ["x_ + s_ / 2 - 0.004", 0], ["x_ + s_ / 2 - 0.004", 0.12]], ["(rk * cos(22.5) + 0.01) * sin(q * 45)", "drum_ - 0.1", "(rk * cos(22.5) + 0.01) * cos(q * 45)"], "tile", NEAR, let=dict(q="floor(i / np_)", s_="(2 * rk * sin(22.5)) / np_", x_="(i % np_ - (np_ - 1) / 2) * s_"), turn=[0, "q * 45", 0], count="form == 0 ? 8 * np_ : 0"),
     # the tent: band over band, each lapping the one below, a board or a stone rib on every edge
     sheet(0.04, [[f"({tr_(0)} * (1 - v) + {tr_(TB)} * v + lap) * sin(22.5)", "yt + (hc - yt) * v", f"({tr_(0)} * (1 - v) + {tr_(TB)} * v + lap) * cos(22.5)"], [f"-({tr_(0)} * (1 - v) + {tr_(TB)} * v + lap) * sin(22.5)", "yt + (hc - yt) * v", f"({tr_(0)} * (1 - v) + {tr_(TB)} * v + lap) * cos(22.5)"], [f"-({tr_(0)} * (1 - w_) + {tr_(TB)} * w_) * sin(22.5)", "yt + (hc - yt) * w_", f"({tr_(0)} * (1 - w_) + {tr_(TB)} * w_) * cos(22.5)"], [f"({tr_(0)} * (1 - w_) + {tr_(TB)} * w_) * sin(22.5)", "yt + (hc - yt) * w_", f"({tr_(0)} * (1 - w_) + {tr_(TB)} * w_) * cos(22.5)"]], [0, 0, 0], "tile", MID, let=dict(v="floor(i / 8) / nb", w_="v + 1.06 / nb > 1 ? 1 : v + 1.06 / nb", lap="form == 0 ? 0.045 : 0.004"), turn=[0, "i % 8 * 45", 0], count="8 * nb"),
     lathe([["rt + 0.16 * sc", 0], ["0.16 * sc", "hc - yt"]], [0, "yt", 0], "tile", FAR),
     sweep(rect("form == 0 ? 0.12 : 0.2 * sc", "form == 0 ? 0.05 : 0.16 * sc", 0, "form == 0 ? 0.05 : 0.02"), [["-rk + 0.02", "drum_ - 0.08", 0], ["-(rt + 0.16 * sc)", "yt + 0.02", 0], ["-0.16 * sc", "hc", 0]], "rib", MID, turn=[0, "(i + 0.5) * 45", 0], count=8),
     # keel arches in rows round its foot
     prism("0.16 * sc", [[f"{x} * aw_", f"{y} * aw_"] for x, y in KEEL], ["(ar_ * cos(22.5) + 0.02) * sin(ph)", "ay_", "(ar_ * cos(22.5) + 0.02) * cos(ph)"], "body", ALL, let=dict(aw0="2 * (rt + 0.1 * sc) * sin(22.5) * 0.94", k="i < 8 ? 0 : 1", ph="i * 45 + 22.5 * k", ay_="yt + k * 0.62 * aw0 + 0.02", ar_="(rt + 0.16 * sc) * (1 - (ay_ - yt) / (hc - yt)) + 0.1 * sc", aw_="aw0 * (1 - 0.16 * k)"), turn=[0, "ph", 0], count="arches ? 16 : 0"),
     prism("0.05 * sc", [[f"{x} * aw_ * 0.72", f"{y} * aw_ * 0.72 + 0.04 * aw_"] for x, y in KEEL], ["(ar_ * cos(22.5) + 0.02 + 0.09 * sc) * sin(ph)", "ay_", "(ar_ * cos(22.5) + 0.02 + 0.09 * sc) * cos(ph)"], "tile", NEAR, let=dict(aw0="2 * (rt + 0.1 * sc) * sin(22.5) * 0.94", k="i < 8 ? 0 : 1", ph="i * 45 + 22.5 * k", ay_="yt + k * 0.62 * aw0 + 0.02", ar_="(rt + 0.16 * sc) * (1 - (ay_ - yt) / (hc - yt)) + 0.1 * sc", aw_="aw0 * (1 - 0.16 * k)"), turn=[0, "ph", 0], count="arches ? 16 : 0"),
     # little gabled windows half way up a stone tent
     *[prism("0.3 * sc", [[f"{x} * 0.52 * sc", f"{y} * 0.62 * sc"] for x, y in KEEL], ["dr_ * sin(i * 90)", "yt + (hc - yt) * 0.42", "dr_ * cos(i * 90)"], "body", MID, let=dict(dr_="((rt * 0.56 + 0.16 * sc) * cos(22.5)) + 0.0"), turn=[0, "i * 90", 0], count="form == 1 ? 4 : 0")], *[prism("0.04", [[f"{x} * 0.3 * sc", f"{y} * 0.42 * sc + 0.05 * sc"] for x, y in KEEL], ["dr_ * sin(i * 90)", "yt + (hc - yt) * 0.42", "dr_ * cos(i * 90)"], "ebonised", MID, let=dict(dr_="((rt * 0.56 + 0.16 * sc) * cos(22.5)) + 0.155 * sc"), turn=[0, "i * 90", 0], count="form == 1 ? 4 : 0")],
     # the neck, the dome, what stands on it
     disc_("0.3 * sc", "0.1 * sc", [0, "hc - 0.06 * sc", 0], "body", MID), cyl("0.17 * sc", "0.62 * sc", [0, "hc", 0], "skin", ALL), disc_("0.25 * sc", "0.07 * sc", [0, "hc + 0.55 * sc", 0], "body", MID),
     lathe([[f"{a} * sc", f"{b} * sc"] for a, b in ((0.18, 0), (0.33, 0.12), (0.42, 0.3), (0.42, 0.46), (0.33, 0.64), (0.2, 0.82), (0.1, 0.98), (0.045, 1.14), (0, 1.3))], [0, "hc + 0.6 * sc", 0], "skin", MID, grain="y"), lathe([[f"{a} * sc", f"{b} * sc"] for a, b in ((0.18, 0), (0.42, 0.35), (0.33, 0.64), (0, 1.3))], [0, "hc + 0.6 * sc", 0], "skin", FAR),
     cyl("0.03 * sc", "1.2 * sc", [0, "hc + 1.8 * sc", 0], "metal", ALL, top="0.018 * sc"), prism("0.12 * sc", circle("0.085 * sc", 8), [0, "hc + 1.94 * sc", 0], "metal", NEAR, round=0.02),
     when_("top == 0", [box("0.56 * sc", "0.045 * sc", "0.035 * sc", [0, "hc + 2.6 * sc", 0], "metal", ALL), box("0.26 * sc", "0.04 * sc", "0.035 * sc", [0, "hc + 2.78 * sc", 0], "metal", MID), box("0.32 * sc", "0.04 * sc", "0.035 * sc", [0, "hc + 2.28 * sc", 0], "metal", MID, turn=[0, 0, -24])])],
    dict(rk="w / 2 + 0.3", rw="w / 2 - 0.12", drum_="min(drum, h * 0.3)", sc="clamp(w * 0.2, 0.6, 2.4)", rt="w / 2 - 0.3 - 0.16 * sc + 0.0", yt="drum_ + 0.24 + w * 0.04", hc="h - 3 * sc", nb="form == 0 ? clamp(round((hc - yt) / 0.62), 5, 14) : 4", nl="max(2, round(drum_ / 0.26))", np_="max(4, min(12, round(2 * rk * sin(22.5) / 0.2)))"),
    over=0.4, below=0.05, loose=True, facts=[fact("slope", "Inclinação", "Slope", "atan2(hc - yt, rt)", "deg")])
tented["params"].insert(-2, stuff("rib", "Arestas", "Edges", "weathered", "wood stone wall paint masonry"))
tented["parts"] = [p for p in tented["parts"] if p.get("count") != "0"]
held(tented, "h", "max(h, w * 1.25 + 2.2)")

# ------------------------------------------------------------------ dry stone: one course of slabs on the other, winding up to the top
spiral = dict(q_="(i + 0.5) / ns", u_="1 - sqrt(1 - q_)", an="360 * turns * u_")
trullo = recipe("roof_trullo", "Trullo cone", M + "limestone slabs 3 to 7 cm thick in 20 to 40 rings, each a little further in, 3 to 6 m across, slope of 40 to 55 degrees, a white pinnacle on top (Puglia); mud domes of 3 to 5 m (Syria, Harran)", ["2 * ro", "h", "2 * ro"],
    [R_(3.6, 2, 9, "Diâmetro (sobre o muro)", "Diameter (over the wall)"), H(3.2, 1.8, 9), choice("form", "Tradição", "Tradition", "trullo", ("trullo", "Trullo, de lascas", "Trullo, of slabs"), ("hive", "Colmeia, de barro", "Beehive, of mud")), length("eave", "Beiral", "Eaves", 0.2, 0.05, 0.6, step=0.05, when="form == 0"), choice("top", "Pináculo", "Pinnacle", "ball", ("ball", "Bola", "Ball"), ("disc", "Disco", "Disc"), ("star", "Estrela", "Star"), when="form == 0"), only("form == 0", STONE("trullo_grey", "Lascas", "Slabs")), only("form == 0", STONE("trullo_pale", "Outras lascas", "Other slabs", "second")), stuff("white", "Caiação", "Whitewash", "wall_white", "wall"), only("form == 1", stuff("mud", "Barro", "Mud", "mud_plaster", "wall earth plaster"))],
    [box("sw * (0.92 + 0.3 * rand(i * 5 + 1))", "0.62 * rise_ * (0.75 + 0.5 * rand(i * 5 + 2))", "0.32", ["(rr + 0.05 * rand(i * 5 + 3) - 0.13) * sin(an)", "0.1 + (hc - 0.1) * u_ - 0.02", "(rr + 0.05 * rand(i * 5 + 3) - 0.13) * cos(an)"], ["stone", "stone", "second", "stone", "second"], NEAR, let={**spiral, "rr": "ro * (1 - u_) + 0.1"}, pick="floor(rand(i * 5 + 4) * 5)", turn=["7 + 5 * (rand(i * 5) - 0.5)", "an + 5 * (rand(i * 5 + 4) - 0.5)", 0], count="form == 0 ? ns : 0", hide="back"),
     lathe([["ro - 0.02", 0.03], [0.1, "hc"]], [0, 0, 0], "stone", NEAR, when="form == 0"), *[lathe([q for j in range(k) for q in ([f"ro * {1 - j / k:.4f} + 0.05", f"0.05 + (hc - 0.05) * {j / k:.4f}"], [f"ro * {1 - j / k:.4f} + 0.03", f"0.05 + (hc - 0.05) * {(j + 0.96) / k:.4f}"])], [0, 0, 0], "stone", lv, when="form == 0") for k, lv in ((13, [1, 1]), (6, FAR))],
     box("sw * 1.05", "0.05 + 0.02 * rand(i + 60)", 0.42, ["(ro - 0.17 + 0.03 * rand(i + 90)) * sin(i * 360 / nb)", "0.03", "(ro - 0.17 + 0.03 * rand(i + 90)) * cos(i * 360 / nb)"], ["second", "stone"], MID, pick="floor(rand(i + 30) * 2)", turn=[4, "i * 360 / nb", 0], count="form == 0 ? nb : 0"),
     lathe([["w / 2 - 0.34", 0], ["w / 2", 0], ["w / 2", 0.05], ["w / 2 - 0.34", 0.05], ["w / 2 - 0.34", 0]], [0, 0, 0], "white", ALL),
     # inside: the rings that come closer and closer, whitewashed, and the flat stone that shuts them
     lathe([[f"(w / 2 - 0.3) * {max(1 - j / 5, 0.09):.3f} + {0.0 if k else 0.035}", f"0.04 + (hc - 0.5) * {(j + k) / 5:.4f}"] for j in range(5) for k in (0, 1)][::-1], [0, 0, 0], "white", MID, when="form == 0"), disc_("w * 0.09 + 0.05", 0.05, [0, "hc - 0.5", 0], "stone", NEAR, when="form == 0"),
     # a mud dome: swollen like a hive, with the stones one climbs on
     lathe([[f"(w / 2 + 0.02) * {math.cos(math.radians(a)) ** 0.82:.4f}", f"hv * {math.sin(math.radians(a)) ** 1.12:.4f}"] for a in (0.01, 10, 20, 30, 40, 50, 60, 70, 79, 86)] + [[0, "hv"]], [0, 0.02, 0], "mud", ALL, when="form == 1"), lathe([[f"(w / 2 - 0.33) * {math.cos(math.radians(a)) ** 0.82:.4f}", f"(hv - 0.33) * {math.sin(math.radians(a)) ** 1.12:.4f}"] for a in (0.01, 15, 30, 45, 60, 75, 86)][::-1], [0, 0.01, 0], "white", MID, when="form == 1"),
     box(0.13, 0.05, 0.34, ["(rs_ - 0.06) * sin(an)", "0.02 + hv * pow(sin(el), 1.12) - 0.02", "(rs_ - 0.06) * cos(an)"], "white", NEAR, let=dict(rg="floor(i / 6)", el="24 + rg * 15", an="i * 60 + rg * 30", rs_="(w / 2 + 0.02) * pow(cos(el), 0.82)"), turn=[-6, "an", 0], count="form == 1 ? 24 : 0"), lathe([[0.14, 0], [0.16, 0.12], [0.1, 0.24], [0, 0.3]], [0, "hv - 0.02", 0], "mud", MID, when="form == 1"),
     # the top, whitewashed
     when_("form == 0", [lathe([["(hc - hc * 0.84) / hc * ro + 0.14", "hc * 0.84"], ["0.5 * ((hc - hc * 0.84) / hc * ro) + 0.13", "hc * 0.93"], [0.13, "hc + 0.02"], [0.1, "hc + 0.14"], [0.19, "hc + 0.17"], [0.19, "hc + 0.22"], [0.05, "hc + 0.27"], [0, "hc + 0.27"]], [0, 0, 0], "white", ALL)]),
     ball(0.15, [0, "hc + 0.39", 0], "white", MID, when="form == 0 && top == 0"), prism(0.09, circle(0.19, 16), [0, "hc + 0.42", 0], "white", ALL, when="form == 0 && top == 1", round=0.015), prism(0.09, [[f"{(0.21 if j % 2 == 0 else 0.1) * math.sin(math.radians(36 * -j)):.4f}", f"{(0.21 if j % 2 == 0 else 0.1) * math.cos(math.radians(36 * -j)):.4f}"] for j in range(10)], [0, "hc + 0.45", 0], "white", ALL, when="form == 0 && top == 2", round=0.01)],
    dict(ro="form == 0 ? w / 2 + eave : w / 2 + 0.02", hc="h - 0.6", hv="h - 0.28", slant="sqrt(ro * ro + hc * hc)", ns0="pi * ro * slant / (0.36 * 0.115)", ns="round(min(430, ns0))", big="sqrt(max(1, ns0 / 430))", sw="0.36 * big", turns="2 * ns * sw / (2 * pi * ro)", rise_="hc / turns", nb="max(12, min(60, round(2 * pi * ro / 0.38)))"), over=0.2, below=0.05, loose=True, facts=[fact("rings", "Fiadas", "Rings", "form == 0 ? round(turns) : 0", when="form == 0")])

# ------------------------------------------------------------------ snow: blocks cut from the drift, laid in one winding row
ig = dict(q0="i / ns", q1="(i + 1) / ns", el="atan2(q0 + 0.5 / ns, sqrt(max(0, 1 - pow(q0 + 0.5 / ns, 2))))", an="cw * ns * atan2(q0 + 0.5 / ns, sqrt(max(0.000001, 1 - pow(q0 + 0.5 / ns, 2)))) * pi / 180 / rs * 180 / pi - 60")
igloo = recipe("roof_ice", "Igloo", M + "3 to 5 m across, blocks of 60 to 90 cm by 40 to 50 cm and 15 to 25 cm thick, laid in a spiral that leans inwards, sleeping bench 40 to 60 cm above the entrance, tunnel 1.50 to 3 m long (Arctic)", ["2 * rs", "rs * sq + 0.1", "2 * rs + tun"],
    [length("w", "Diâmetro", "Diameter", 3.4, 2.4, 7, "r"), only("1", H(2.0, 1.4, 4, "Altura", "Height")), length("tunnel", "Comprimento do túnel", "Length of the tunnel", 1.5, 0.6, 3, "z", step=0.05), length("block", "Largura dos blocos", "Width of the blocks", 0.72, 0.5, 1.1, step=0.01), switch("pane", "Janela de gelo", "Ice window", True), switch("bench", "Banco de dormir e lamparina", "Sleeping bench and lamp", True), switch("drift", "Neve acumulada em volta", "Snow banked up around", True)],
    [prism("tb", [[f"-0.5 * wl", "lo"], ["0.5 * wl", "lo"], ["0.5 * wh_", "hi"], ["-0.5 * wh_", "hi"]], ["(rs - tb / 2) * cos(el) * sin(an)", "(rs - tb / 2) * sin(el) * sq", "zc + (rs - tb / 2) * cos(el) * cos(an)"], ["snow_block", "snow_block", "snow_packed"], MID, pick="floor(rand(i * 3 + 1) * 2.4)",
           let={**ig, "first": "an + 60 < 360 ? 1 : 0", "bh": "ch * 0.985", "lo": "first ? max(-bh / 2, -(rs - tb / 2) * sin(el)) : -bh / 2", "hi": "bh / 2", "wl": "(cw - 0.012) * (first ? 1 : 1)", "wh_": "(cw - 0.012) * max(0.3, cos(min(89, el + ch * 28.6 / rs)) / max(0.05, cos(max(0, el - ch * 28.6 / rs))))", "away": "abs((an % 360) - 180)"}, turn=["-el", "an", 0], count="ns", round=0.035,
           when="q0 + 0.5 / ns < 0.955 && !(away > 180 - atan2(0.62, rs) - 7 && rs * sin(el) * sq < 0.85) && !(pane && abs(an % 360 - 60) < 200 * cw / rs / 7 && el > 34 && el < 34 + 57.3 * ch / rs)"),
     lathe([[f"(rs - 0.05) * {math.cos(math.radians(a)):.4f}", f"(rs - 0.05) * {math.sin(math.radians(a)):.4f} * sq"] for a in (18, 32, 46, 60, 74, 90)], [0, 0, "zc"], "snow_packed", MID), lathe([[f"(rs - 0.05) * {math.cos(math.radians(a)):.4f}", f"(rs - 0.05) * {math.sin(math.radians(a)):.4f} * sq"] for a in (0, 9, 18)], [0, 0, "zc"], "snow_packed", MID, sweep="360 - 2 * dg", turn=[0, "-90 + dg + 0", 0]),
     lathe([[f"(rs - tb - 0.01) * {math.cos(math.radians(a)):.4f}", f"(rs - tb - 0.01) * {math.sin(math.radians(a)):.4f} * sq"] for a in (90, 74, 60, 46, 32, 18)], [0, 0, "zc"], "snow_block", MID), lathe([[f"(rs - tb - 0.01) * {math.cos(math.radians(a)):.4f}", f"(rs - tb - 0.01) * {math.sin(math.radians(a)):.4f} * sq"] for a in (18, 9, 0)], [0, 0, "zc"], "snow_block", MID, sweep="360 - 2 * dg", turn=[0, "-90 + dg", 0]),
     lathe([["rs * 1.0", 0], [f"rs * {math.cos(math.radians(25)):.3f}", f"rs * {math.sin(math.radians(25)):.3f} * sq"], [f"rs * {math.cos(math.radians(50)):.3f}", f"rs * {math.sin(math.radians(50)):.3f} * sq"], [f"rs * {math.cos(math.radians(72)):.3f}", f"rs * {math.sin(math.radians(72)):.3f} * sq"], [0, "rs * sq"]], [0, 0, "zc"], "snow_block", FAR),
     disc_("rs * 0.3 + 0.03", 0.2, [0, "rs * sq - 0.12", "zc"], "snow_block", MID, k=7, round=0.05),
     # the way in: arches of blocks, the first ones higher
     prism("tl / na - 0.012", [[f"{r} * {math.cos(math.radians(a)):.4f}", f"{r} * {math.sin(math.radians(a)):.4f} * 1.12"] for r, seq in (("(re + 0.2)", (1, 12, 24, 35)), ("re", (35, 24, 12, 1))) for a in seq], [0, 0, "zt + tl * (floor(i / 5) + 0.5) / na"], ["snow_block", "snow_packed", "snow_block"], MID, let=dict(re="0.52 + 0.03 * (floor(i / 5) % 2)"), pick="floor(rand(i * 3 + 2) * 3)", turn=[0, 0, "i % 5 * 36"], count="5 * na", round=0.03),
     lathe([["0.53", 0], ["0.7", 0], ["0.7", "tl - 0.02"], ["0.53", "tl - 0.02"], ["0.53", 0]], [0, 0, "zt + tl - 0.01"], "snow_packed", MID, sweep=180, turn=[-90, 0, 0] and [90, 0, 180] and [-90, 0, 0]), box(1.05, 0.02, "tl + 0.4", [0, 0.002, "zt + tl / 2 - 0.2"], "snow_packed", ALL),
     # snow thrown up against the foot
     lathe([["rs - 0.12", 0], ["rs + 0.24", 0.012], ["rs + 0.14", 0.11], ["rs + 0.02", 0.24], ["rs - 0.08", 0.3]], [0, 0, "zc"], "snow_packed", MID, sweep="360 - 2 * dg - 6", turn=[0, "-90 + dg + 3", 0], when="drift"),
     *[prism("tl", [[f"{s} * 0.66", 0.005], [f"{s} * 0.98", 0.005], [f"{s} * 0.84", 0.1], [f"{s} * 0.7", 0.24]][::s], [0, 0, "zt + tl / 2"], "snow_packed", MID, when="drift") for s in (1, -1)],
     # the clear pane, freshwater ice, over the door
     prism(0.07, [["-pw_ / 2", "-ch * 0.42"], ["pw_ / 2", "-ch * 0.42"], ["pw_ * 0.44", "ch * 0.42"], ["-pw_ * 0.44", "ch * 0.42"]], ["0", "(rs + 0.0) * sin(pe) * sq", "zc + (rs - 0.0) * cos(pe)"], "ice_clear", MID, turn=["-pe", 0, 0], when="pane", round=0.015), prism(0.1, [["-pw_ / 2 - 0.08", "-ch * 0.5"], ["pw_ / 2 + 0.08", "-ch * 0.5"], ["pw_ * 0.44 + 0.08", "ch * 0.5"], ["-pw_ * 0.44 - 0.08", "ch * 0.5"]], ["0", "(rs - 0.0) * sin(pe) * sq", "zc + (rs - 0.0) * cos(pe)"], "snow_block", MID, turn=["-pe", 0, 0], when="pane", holes=[[["-pw_ / 2", "-ch * 0.42"], ["pw_ / 2", "-ch * 0.42"], ["pw_ * 0.44", "ch * 0.42"], ["-pw_ * 0.44", "ch * 0.42"]]]),
     # inside
     disc_("rs - tb", 0.02, [0, 0.002, "zc"], "snow_packed", ALL, k=20),
     prism("0.45", [["-(rs - tb) * 0.98", 0.02], ["(rs - tb) * 0.98", 0.02], *[[f"(rs - tb - 0.02) * {math.cos(math.radians(a)):.4f}", f"(rs - tb - 0.02) * {math.sin(math.radians(a)):.4f}"] for a in (18, 36, 54, 72, 90, 108, 126, 144, 162)]], [0, 0.235, "zc - 0.1"], "snow_block", MID, turn=[-90, 0, 0], when="bench", round=0.03), prism("0.06", [["-(rs - tb) * 0.8", 0.1], ["(rs - tb) * 0.8", 0.1], *[[f"(rs - tb - 0.2) * {math.cos(math.radians(a)):.4f}", f"(rs - tb - 0.2) * {math.sin(math.radians(a)):.4f}"] for a in (20, 45, 70, 90, 110, 135, 160)]], [0, 0.49, "zc - 0.1"], "hair_cream", MID, turn=[-90, 0, 0], when="bench", round=0.02),
     when_("bench", [prism(0.05, [["-0.2", 0], [0.2, 0], [0.16, 0.12], [0, 0.16], [-0.16, 0.12]], ["-(rs - tb) * 0.55", 0.52, "zc + 0.18"], "cut_andesite", NEAR, turn=[-90, 0, 0], round=0.01), box(0.36, 0.5, 0.3, ["-(rs - tb) * 0.55", 0, "zc + 0.1"], "snow_block", NEAR, round=0.03), box(0.28, 0.035, 0.012, ["-(rs - tb) * 0.55", 0.545, "zc + 0.17"], "bulb_amber", NEAR)])],
    dict(rs="w / 2", sq="clamp((h - 0.1) / (w / 2), 0.7, 1.12)", tl="tunnel", tun="tl - 0.15", zc="-tun / 2", zt="zc + rs * 0.94", tb="0.2", cw="block", ch="block * 0.62", ns="max(20, round(2 * pi * rs * rs / (cw * ch)))", dg="atan2(0.66, rs)", na="max(1, round(tl / 0.45))", pe="46", pw_="min(0.6, rs * 0.4)"),
    over=0.42, loose=True, lights=[dict(at=["-(rs - tb) * 0.55", 0.62, "zc + 0.2"], lumens=240, kelvin=2000, when="bench")], anchors=[anchor("bed", "lie", ["(rs - tb) * 0.2", 0.55, "zc - rs * 0.35"], 90, when="bench"), anchor("seat", "sit", [0, 0.55, "zc - 0.2"], 0, when="bench"), anchor("door", "walk", [0, 0.02, "zt + tl * 0.5"], 180)], facts=[fact("blocks", "Blocos", "Blocks", "ns")])

# ------------------------------------------------------------------ tents: three houses that travel
TI, YU, BE = "form == 0", "form == 1", "form == 2"
gore = dict(a1="(i - 0.5) * 360 / np", a2="(i + 0.5) * 360 / np")
tp = lambda a, r, y: [f"({r}) * sin({a})", y, f"zc * ({y}) / hx + ({r}) * cos({a})"]  # on a tipi's cone, which leans back a little
kh = "(rb - (rb - rt_) * ({v}))"
tent = recipe("roof_tent", "Nomad's tent", M + "tipi of 13 to 18 poles, 4 to 7 m across, cover held by wooden pins and two smoke flaps; yurt with walls of 1.50 m of crossed laths, 5 to 8 m across, 60 to 90 roof poles in a wooden crown; Bedouin tent of goat hair, 3 to 4 m deep, a row of poles every 3 m", ["wt", "ht", "dt"],
    [length("w", "Largura", "Width", 5, 3, 16, "x"), only(BE, length("d", "Profundidade", "Depth", 4, 3, 8, "z")), H(5.6, 2.2, 9, "Altura", "Height"), choice("form", "Tenda", "Tent", "tipi", ("tipi", "Tipi, de varas em cone", "Tipi, cone of poles"), ("yurt", "Iurta, de treliça e feltro", "Yurt, laths and felt"), ("bedouin", "Beduína, de pelo de cabra", "Bedouin, goat hair")), count("poles", "Varas", "Poles", 15, 11, 19, TI), switch("ropes", "Cordas e estacas", "Ropes and pegs", True), stuff("cover", "Pano", "Cloth", "hide_canvas", "tent tarp fabric"), stuff("band", "Faixas", "Bands", "goat_brown", "tent fabric tarp"), WOOD("pine", "Varas e madeira", "Poles and wood"), stuff("door", "Porta da iurta", "Yurt door", "painted_red", "wood paint", YU)],
    [# tipi: the poles cross high up; the cover is flat from pole to pole
     when_(TI, [tube(0.036, [tp("i * 360 / np", "rb - 0.05", 0), tp("i * 360 / np", "(rb - 0.05) * 0.5", "hx * 0.5"), [f"-0.13 * sin(i * 360 / np + 24)", "hx * 1.02", "zc - 0.13 * cos(i * 360 / np + 24)"], [f"-(rb * 0.17 + 0.1 * rand(i)) * sin(i * 360 / np + 10)", "h - 0.25 * rand(i + 40)", "zc - (rb * 0.17 + 0.1 * rand(i)) * cos(i * 360 / np + 10)"]], [0, 0, 0], "wood", ALL, count="np", let=dict(q="0")),
         sheet(0.012, [tp("a2", "rb", 0.03), tp("a1", "rb", 0.03), tp("a1", "rb * 0.62", "hx * 0.38"), tp("a2", "rb * 0.62", "hx * 0.38")], [0, 0, 0], "cover", ALL, let=gore, count="np", when="i > 0"),
         sheet(0.012, [tp("a2", "rb * 0.62", "hx * 0.38"), tp("a1", "rb * 0.62", "hx * 0.38"), tp("a1", "rb * 0.24", "hx * 0.76"), tp("a2", "rb * 0.24", "hx * 0.76")], [0, 0, 0], "cover", ALL, let=gore, count="np"),
         sheet(0.012, [tp("a2", "rb * 0.24", "hx * 0.76"), tp("a1", "rb * 0.24", "hx * 0.76"), tp("a1", "rb * 0.075", "hx * 0.93"), tp("a2", "rb * 0.075", "hx * 0.93")], [0, 0, 0], "cover", ALL, let=gore, count="np", when="i > 1.5 && i < np - 1.5"),
         # a painted band round the foot, a finger over the cover
         sheet(0.004, [tp("a2", "rb * 0.93 + 0.012", "hx * 0.07"), tp("a1", "rb * 0.93 + 0.012", "hx * 0.07"), tp("a1", "rb * 0.86 + 0.012", "hx * 0.14"), tp("a2", "rb * 0.86 + 0.012", "hx * 0.14")], [0, 0, 0], "band", ALL, let=gore, count="np", when="i > 0"),
         prism(0.004, [["-0.16", 0], ["0.16", 0], [0, 0.34]], tp("i * 360 / np", "rb * 0.852 * cos(180 / np) + 0.02", "hx * 0.146"), "band", NEAR, turn=["-atan2(rb, hx)", "i * 360 / np", 0], count="np", when="i > 0"),
         # the doorway, its flap, the pins that lace the front, the flaps of the smoke hole on their own two poles
         sheet(0.012, [tp("180 / np", "rb", 0.03), tp("180 / np * 0.62", "rb", 0.03), tp("180 / np * 0.5", "rb * 0.62", "hx * 0.38"), tp("180 / np", "rb * 0.62", "hx * 0.38")], [0, 0, 0], "cover", ALL), sheet(0.012, [tp("-180 / np * 0.62", "rb", 0.03), tp("-180 / np", "rb", 0.03), tp("-180 / np", "rb * 0.62", "hx * 0.38"), tp("-180 / np * 0.5", "rb * 0.62", "hx * 0.38")], [0, 0, 0], "cover", ALL),
         sheet(0.02, [tp("180 / np * 0.8", "rb + 0.03", 0.1), tp("-180 / np * 0.8", "rb + 0.03", 0.1), tp("-180 / np * 0.62", "rb * 0.62 + 0.035", "hx * 0.38"), tp("180 / np * 0.62", "rb * 0.62 + 0.035", "hx * 0.38")], [0, 0, 0], "band", ALL, moves="flap"),
         cyl(0.009, 0.24, tp("0", "rb * (1 - yy / hx) + 0.03", "yy - 0.12"), "wood", NEAR, let=dict(yy="hx * (0.41 + 0.045 * i)"), turn=[0, 0, 90], count=8),
         *[sheet(0.012, [tp("0", "rb * 0.24 + 0.02", "hx * 0.76"), tp(f"{s} * 540 / np * 0.62", "rb * 0.24 + 0.02", "hx * 0.76"), [f"{s} * rb * 0.24", "hx * 1.04", "zc + rb * 0.13"], [f"{s} * rb * 0.09", "hx * 0.99", "zc + rb * 0.24"]][::s], [0, 0, 0], "cover", ALL) for s in (1, -1)],
         tube(0.024, [["s * rb * 0.62", 0, "zc - rb * 0.98"], ["s * rb * 0.245", "hx * 1.05", "zc + rb * 0.11"]], [0, 0, 0], "wood", MID, let=dict(s="i == 0 ? 1 : -1"), count=2)]),
     when_(f"{TI} && ropes", [cyl(0.014, 0.3, tp("(i + 0.5) * 360 / np", "rb + 0.05", "-0.02"), "wood", NEAR, turn=["-24", "(i + 0.5) * 360 / np", 0], count="np")]),
     when_(TI, [prism(0.16, [[-0.13, 0], [0.11, 0], [0.14, 0.08], [0.05, 0.15], [-0.09, 0.13]], ["0.42 * sin(i * 40)", 0, "0.42 * cos(i * 40)"], "cut_andesite", NEAR, turn=[0, "i * 40", 0], count=9, round=0.03), disc_("0.3", 0.03, [0, 0.0, 0], "charcoal", NEAR)]),
     # yurt: crossed laths, felt round them, belts, a crown of wood with spokes, a door that opens
     when_(YU, [lathe([["rb - 0.05", 0.02], ["rb + 0.01", 0.02], ["rb + 0.03", "hw * 0.5"], ["rb + 0.01", "hw + 0.02"], ["rb - 0.05", "hw + 0.02"], ["rb - 0.05", 0.02]], [0, 0, 0], "cover", ALL, sweep="360 - 2 * dg", turn=[0, "-90 + dg", 0]),
         lathe([["rb + 0.07", "hw - 0.08"], ["rb * 0.72", "hw + (hy - hw) * 0.36"], ["rt_ + 0.02", "hy"], ["rt_ - 0.02", "hy - 0.05"], ["rb * 0.72", "hw + (hy - hw) * 0.36 - 0.05"], ["rb + 0.02", "hw - 0.1"], ["rb + 0.07", "hw - 0.08"]], [0, 0, 0], "cover", ALL),
         lathe([["rb + 0.022", "yy"], ["rb + 0.036", "yy + 0.01"], ["rb + 0.036", "yy + 0.05"], ["rb + 0.022", "yy + 0.06"]], [0, 0, 0], "band", MID, let=dict(yy="hw * (0.24 + 0.32 * i)"), sweep="360 - 2 * dg", turn=[0, "-90 + dg", 0], count=3), lathe([["rb + 0.075", "hw - 0.1"], ["rb + 0.085", "hw - 0.09"], ["rb * 0.985 + 0.06", "hw + 0.02"], ["rb * 0.985 + 0.05", "hw + 0.015"]], [0, 0, 0], "band", MID),
         tube(0.012, [["(rt_ + 0.02) * sin(an + 30 * v)", "hy + 0.012", "(rt_ + 0.02) * cos(an + 30 * v)"], ["rb * 0.722 * sin(an + 12 * v)", "hw + (hy - hw) * 0.36 + 0.016", "rb * 0.722 * cos(an + 12 * v)"], ["(rb + 0.085) * sin(an)", "hw - 0.07", "(rb + 0.085) * cos(an)"]], [0, 0, 0], "band", MID, let=dict(an="floor(i / 2) * 45 + 22.5", v="i % 2 == 0 ? 1 : -1"), count=16),
         sweep(rect(0.03, 0.012), [["(rb - 0.075 - 0.014 * lay) * sin(a0)", 0.03, "(rb - 0.075 - 0.014 * lay) * cos(a0)"], ["(rb - 0.075 - 0.014 * lay) * sin(a0 + v * 12)", "hw * 0.5", "(rb - 0.075 - 0.014 * lay) * cos(a0 + v * 12)"], ["(rb - 0.075 - 0.014 * lay) * sin(a0 + v * 24)", "hw", "(rb - 0.075 - 0.014 * lay) * cos(a0 + v * 24)"]], "wood", NEAR, let=dict(lay="i % 2", v="lay ? 1 : -1", a0="dg + (360 - 2 * dg) * (floor(i / 2) + 0.5) / nk"), count="2 * nk", when="(a0 + v * 24) > dg && (a0 + v * 24) < 360 - dg"),
         tube(0.018, [["(rb - 0.09) * sin(a0)", "hw - 0.05", "(rb - 0.09) * cos(a0)"], ["rb * 0.7 * sin(a0)", "hw + (hy - hw) * 0.36 - 0.075", "rb * 0.7 * cos(a0)"], ["(rt_ - 0.03) * sin(a0)", "hy - 0.075", "(rt_ - 0.03) * cos(a0)"]], [0, 0, 0], "door", NEAR, let=dict(a0="i * 360 / nu"), count="nu"),
         tube(0.045, [[f"(rt_ - 0.02) * {math.sin(math.radians(22.5 * j)):.4f}", "hy - 0.01", f"(rt_ - 0.02) * {math.cos(math.radians(22.5 * j)):.4f}"] for j in range(17)], [0, 0, 0], "door", ALL), tube(0.02, [["(rt_ - 0.03) * sin(i * 45)", "hy + 0.02", "(rt_ - 0.03) * cos(i * 45)"], ["rt_ * 0.5 * sin(i * 45)", "hy + 0.13", "rt_ * 0.5 * cos(i * 45)"], [0, "hy + 0.17", 0]], [0, 0, 0], "door", MID, count=8), disc_("0.09", 0.05, [0, "hy + 0.145", 0], "door", MID),
         sheet(0.02, [["rt_ * 0.95", "hy + 0.1", "-rt_ * 1.1"], ["-rt_ * 0.95", "hy + 0.1", "-rt_ * 1.1"], ["-rt_ * 0.95", "hy + 0.2", "-0.02"], ["rt_ * 0.95", "hy + 0.2", "-0.02"]], [0, 0, 0], "cover", ALL),
         tube(0.045, [["s * 0.5 * rt_", 0.0, 0], ["s * 0.5 * rt_", "hy - 0.02", 0]], [0, 0, 0], "door", MID, let=dict(s="i == 0 ? 1 : -1"), count=2),
         *[box(a, b, 0.14, [x, y, "zd"], "door", ALL, round=0.006) for a, b, x, y in ((0.09, "hd_ + 0.09", "0.445", 0), (0.09, "hd_ + 0.09", "-0.445", 0), (0.98, 0.09, 0, "hd_ + 0.02"), (0.98, 0.07, 0, 0))],
         box(0.785, "hd_ - 0.07", 0.04, [0, 0.075, "zd + 0.02"], "door", ALL, moves="leaf", round=0.004), *[prism(0.012, [[f"{x} * 0.3", f"0.075 + (hd_ - 0.07) * {yc} + {y} * 0.26"] for x, y in ((0, -1), (0.42, -0.42), (1, 0), (0.42, 0.42), (0, 1), (-0.42, 0.42), (-1, 0), (-0.42, -0.42))], [0, 0, "zd + 0.046"], "sign_gold", MID, moves="leaf") for yc in (0.27, 0.73)], ball(0.022, [0.32, "hd_ * 0.5", "zd + 0.06"], "brass", moves="leaf"),
         prism("rb - 0.28", [[-0.9, 0], [0.9, 0], [0.9, 0.02], [-0.9, 0.02]], [0, 0, "-0.02"], "band", NEAR), cyl(0.17, 0.5, [0, 0.02, 0], "iron_black", MID, round=0.01), cyl(0.05, "hy + 0.55", [0, 0.5, "-0.02"], "iron_black", MID)]),
     # Bedouin: one long roof hung over rows of poles, its ropes pulling it out; cloth walls at the back and the sides
     when_(BE, [sheet(0.014, [["x2", "z0 == 1 ? yf(x2) : z0 == 0 ? yc(x2) : yb", "zs1"], ["x1", "z0 == 1 ? yf(x1) : z0 == 0 ? yc(x1) : yb", "zs1"], ["x1", "z0 == 1 ? yc(x1) : z0 == 0 ? yk(x1) : yb", "zs2"], ["x2", "z0 == 1 ? yc(x2) : z0 == 0 ? yk(x2) : yb", "zs2"]], [0, 0, 0], ["cover", "cover", "band", "cover"], ALL, pick="0", let=dict(z0="i % 2 == 0 ? 1 : 0", c="floor(i / 2)", x1="-w / 2 + w * c / nx", x2="-w / 2 + w * (c + 1) / nx", zs1="z0 == 1 ? d / 2 - 0.1 : 0", zs2="z0 == 1 ? 0 : -d / 2 + 0.1"), sag="0.03 * w / nx + 0.03", count="2 * nx"),
         *[sheet(0.004, [["x2", f"{a} + 0.012 - 0.0", z], ["x1", f"{b} + 0.012 - 0.0", z], ["x1", f"{b} + 0.012 - 0.0", f"{z} - 0.0"], ["x2", f"{a} + 0.012 - 0.0", f"{z} - 0.0"]], [0, 0, 0], "band", NEAR, count="0") for a, b, z in (("yc(x2)", "yc(x1)", "0"),)],
         tube(0.045, [["x", 0, "zz_"], ["x", "z0 == 0 ? yc(x) - 0.02 : z0 == 1 ? yf(x) - 0.02 : yk(x) - 0.02", "zz_"]], [0, 0, 0], "wood", ALL, let=dict(z0="i % 3", x="-w / 2 + w * floor(i / 3) / nx + (i < 3 ? 0.04 : i >= 3 * nx ? -0.04 : 0)", zz_="z0 == 0 ? 0 : z0 == 1 ? d / 2 - 0.14 : -d / 2 + 0.14"), count="3 * (nx + 1)"),
         box(0.42, 0.045, 0.09, ["-w / 2 + w * (i + 1) / nx", "yc(-w / 2 + w * (i + 1) / nx) - 0.05", 0], "wood", NEAR, count="nx - 1", round=0.01, grain="x"),
         sheet(0.016, [["x2", "yk(x2) - 0.01", "-d / 2 + 0.1"], ["x1", "yk(x1) - 0.01", "-d / 2 + 0.1"], ["x1", 0.02, "-d / 2 - 0.12"], ["x2", 0.02, "-d / 2 - 0.12"]][::-1], [0, 0, 0], "cover", ALL, let=dict(x1="-w / 2 + w * i / nx", x2="-w / 2 + w * (i + 1) / nx"), count="nx"),
         *[sheet(0.016, [["s * (w / 2 + 0.005)", y1, z1], ["s * (w / 2 + 0.005)", y2, z2], ["s * (w / 2 + 0.14)", 0.02, z2], ["s * (w / 2 + 0.14)", 0.02, z1]], [0, 0, 0], "cover", ALL, let=dict(s="i == 0 ? 1 : -1"), count=2) for y1, z1, y2, z2 in (("yf(w / 2) - 0.01", "d / 2 - 0.1", "yc(w / 2) - 0.01", "0"), ("yc(w / 2) - 0.01", "0", "yk(w / 2) - 0.01", "-d / 2 + 0.1"))],
         # the cloth that parts the men's side from the women's, in woven bands; the front curtain, which slides
         *[sheet(0.02, [["xv", f"0.03 + (yf(xv) - 0.12) * {b}", "d / 2 - 0.35"], ["xv", f"0.03 + (yk(xv) - 0.1) * {b}", "-d / 2 + 0.2"], ["xv", f"0.03 + (yk(xv) - 0.1) * {a}", "-d / 2 + 0.2"], ["xv", f"0.03 + (yf(xv) - 0.12) * {a}", "d / 2 - 0.35"]], [0, 0, 0], m, MID, let=dict(xv="-w / 2 + w * ceil(nx / 2) / nx - 0.07")) for a, b, m in ((0, 0.28, "band"), (0.28, 0.4, "cloth_cream"), (0.4, 0.62, "red"), (0.62, 0.74, "cloth_cream"), (0.74, 0.98, "band"))],
         sheet(0.016, [["w / 2 - 0.05 - (w / nx - 0.1) * i / 6", "(yf(w / 2)) - 0.05", "d / 2 - 0.05 + (i % 2) * 0.05"], ["w / 2 - 0.05 - (w / nx - 0.1) * (i + 1) / 6", "(yf(w / 2)) - 0.05", "d / 2 - 0.05 + ((i + 1) % 2) * 0.05"], ["w / 2 - 0.05 - (w / nx - 0.1) * (i + 1) / 6", 0.03, "d / 2 - 0.05 + ((i + 1) % 2) * 0.05"], ["w / 2 - 0.05 - (w / nx - 0.1) * i / 6", 0.03, "d / 2 - 0.05 + (i % 2) * 0.05"]], [0, 0, 0], "band", ALL, count=6, moves="curtain"),
         box("w - 0.4", 0.012, "d - 0.7", [0, 0.004, 0], "red", MID), box("w / nx * 0.9", 0.16, 0.6, ["-w / 2 + w * (i + 0.5) / nx", 0.016, "-d / 2 + 0.65"], "band", MID, count="nx", round=0.05)]),
     when_(f"{BE} && ropes", [tube(0.011, [["x", "sz > 0 ? yf(x) : yk(x)", "sz * (d / 2 - 0.1)"], ["x", 0.02, "sz * (d / 2 + 1.35)"]], [0, 0, 0], "rope_sisal", MID, let=dict(sz="i % 2 == 0 ? 1 : -1", x="-w / 2 + w * floor(i / 2) / nx"), count="2 * (nx + 1)"), tube(0.011, [["sx * w / 2", "zz_ == 0 ? yc(w / 2) : zz_ == 1 ? yf(w / 2) : yk(w / 2)", "zz_ == 0 ? 0 : zz_ == 1 ? d / 2 - 0.1 : -d / 2 + 0.1"], ["sx * (w / 2 + 1.35)", 0.02, "(zz_ == 0 ? 0 : zz_ == 1 ? 1 : -1) * (d / 2 + 0.1)"]], [0, 0, 0], "rope_sisal", MID, let=dict(sx="i < 3 ? 1 : -1", zz_="i % 3"), count=6),
         cyl(0.018, 0.34, ["-w / 2 + w * floor(i / 2) / nx", -0.06, "(i % 2 == 0 ? 1 : -1) * (d / 2 + 1.38)"], "wood", NEAR, turn=["(i % 2 == 0 ? 1 : -1) * 20", 0, 0], count="2 * (nx + 1)"), cyl(0.018, 0.34, ["(i < 3 ? 1 : -1) * (w / 2 + 1.38)", -0.06, "(i % 3 == 0 ? 0 : i % 3 == 1 ? 1 : -1) * (d / 2 + 0.1)"], "wood", NEAR, turn=[0, 0, "(i < 3 ? -1 : 1) * 20"], count=6)])],
    dict(np="poles", rb="form == 0 ? w / 2 : w / 2 - 0.1", hx="h * 0.8", zc="-rb * 0.12", rt_="clamp(w * 0.115, 0.4, 1)", hw="min(1.6, h * 0.62)", hy="max(hw + 0.25, h - 0.22)", dg="atan2(0.5, rb)", zd="rb * cos(dg) + 0.02", hd_="hw - 0.12", nk="round(rb * 9)", nu="min(80, round(rb * 14))", nx="max(2, round(w / 3))", hb_="clamp(h, 2.2, 3.4)", ye_="hb_ * 0.72", yb="hb_ * 0.56",
         wt="form == 2 ? w + (ropes ? 2.8 : 0.3) : w", dt="form == 2 ? d + (ropes ? 2.8 : 0.3) : w", ht="form == 2 ? hb_ : form == 1 ? hy + 0.6 : h"),
    over=0.75, below=0.1, loose=True, moving=[dict(id="flap", name=two("Pano da entrada", "Door flap"), kind="hinge", axis=["0", "hx", "-rb * 0.88"], at=tp("-180 / np * 0.7", "rb * 0.8", "hx * 0.2"), open=-125, seconds=1.4, when=TI), dict(id="leaf", name=two("Porta", "Door"), kind="hinge", axis=[0, 1, 0], at=[-0.395, 0, "zd + 0.04"], open=-105, seconds=1.1, when=YU), dict(id="curtain", name=two("Cortina da frente", "Front curtain"), kind="slide", axis=[-1, 0, 0], at=[0, 0, 0], open="w / nx", seconds=1.6, when=BE)],
    anchors=[anchor("way_in", "walk", [0, 0, "form == 2 ? d / 2 : rb"], 180), anchor("sleep", "lie", ["-w * 0.25", 0.03, "form == 2 ? -d / 2 + 0.7 : -w * 0.12"], 90), anchor("seat", "sit", ["w * 0.2", 0.03, 0], -90)], facts=[fact("poles_n", "Varas", "Poles", "form == 0 ? np : form == 1 ? nu : 3 * (nx + 1)")])
YAT = lambda edge: r"(" + edge + r" - 0.1 * abs(\1) / (w / 2) - (abs(\1) > w / 2 - 0.05 ? 0.12 : 0))"
_t = repr(tent).replace("'0'), ('levels'", "'0'), ('levels'")
for f_, e_ in (("yf", "ye_"), ("yc", "hb_"), ("yk", "yb")):
    _t = re.sub(rf"\b{f_}\(((?:[^()]|\([^()]*\))*)\)", YAT(e_), _t)
tent = eval(_t)
tent["parts"] = [p for p in tent["parts"] if p.get("count") != "0"]

# ------------------------------------------------------------------ turf: birch bark under it, a log to hold it, grass that grows on
HALF_T = [["bo", "0.0 + y0"], ["bo * 0.5", "y0 + (hr - y0) * 0.5"], ["0", "hr"]]
tf = lambda z: f"(y0 + (hr - y0) * (1 - abs({z}) / bo))"
turf = recipe("roof_turf", "Turf roof", M + "two layers of turf, 15 to 25 cm, on birch bark, held at the eaves by a log on hooks, slope of 22 to 35 degrees (Norway); turf down to the ground over thick walls of turf and stone, painted wooden gable, 40 to 50 degrees (Iceland)", ["w + 2 * ev", "h + 0.45", "2 * bw"],
    [W(6, 3, 24), D(4.6, 3, 12), H(2.6, 1.2, 8), choice("form", "Tradição", "Tradition", "norway", ("norway", "Norueguesa, sobre a casa", "Norwegian, over the house"), ("iceland", "Islandesa, até o chão", "Icelandic, down to the ground")), length("sod_t", "Espessura da turfa", "Thickness of the turf", 0.2, 0.12, 0.4), EAVE(0.4, 0.15, 1), ratio("grass", "Altura do capim", "Height of the grass", 0.5), stuff("sod", "Turfa", "Turf", "sod", "sod leaf"), stuff("dry", "Capim", "Grass", "sod_dry", "sod leaf straw"), WALL("painted_white", "Tábuas do oitão", "Gable boards"), WOOD("weathered", "Madeira", "Timber"), STONE("rock_grey", when="form == 1", kinds="rock stone")],
    [# the turf: one thick coat, soft at every edge
     prism("w + 2 * ev", [["-bo", "y0"], ["-bo + 0.02", "y0 - 0.06"], [0, "hr - sod_t / cos(sl) + 0.0"], ["bo - 0.02", "y0 - 0.06"], ["bo", "y0"], ["bo - 0.02", "y0 + sod_t * 0.75", 0.08], ["bo * 0.55", "yt(bo * 0.55) + 0.05 + sod_t"], [0, "hr + sod_t * 0.8", 0.5], ["-bo * 0.55", "yt(bo * 0.55) + 0.04 + sod_t"], ["-bo + 0.02", "y0 + sod_t * 0.75", 0.08]], [0, 0, 0], "sod", ALL, turn=[0, 90, 0], grain="x", round=0.05, when="form == 0"),
     prism("w + 2 * ev", [["-bo", "y0"], [0, "hr - sod_t / cos(sl) + 0.0"], ["bo", "y0"], ["bw + 0.02", "y0 - 0.02", 0.06], ["bw", "y0 + 0.24", 0.12], ["bo * 0.55", "yt(bo * 0.55) + 0.05 + sod_t", 0.3], [0, "hr + sod_t * 0.8", 0.4], ["-bo * 0.55", "yt(bo * 0.55) + 0.05 + sod_t", 0.3], ["-bw", "y0 + 0.24", 0.12], ["-bw - 0.02", "y0 - 0.02", 0.06]], [0, 0, 0], "sod", ALL, turn=[0, 90, 0], grain="x", round=0.05, when="form == 1"),
     part("card", "sod", MID, ["(rand(i * 9 + 1) - 0.5) * (w + 2 * ev - 0.3)", "yt(z_) + sod_t * 0.82 + 0.02", "z_"], size=["0.55 + 0.35 * rand(i * 9 + 3)", "(0.1 + 0.42 * grass) * (0.7 + 0.6 * rand(i * 9 + 4))"], let=dict(z_="(i % 2 == 0 ? 1 : -1) * (0.05 + (bo - 0.12) * rand(i * 9 + 2))"), turn=["(z_ > 0 ? 1 : -1) * (12 + 26 * rand(i * 9 + 5))", "(rand(i * 9 + 6) - 0.5) * 110", 0], count="round(ng * 0.55)", picture="lawn"),
     part("card", "dry", NEAR, ["(rand(i * 9 + 501) - 0.5) * (w + 2 * ev - 0.3)", "yt(z_) + sod_t * 0.82 + 0.02", "z_"], size=["0.5 + 0.3 * rand(i * 9 + 503)", "(0.12 + 0.55 * grass) * (0.7 + 0.6 * rand(i * 9 + 504))"], let=dict(z_="(i % 2 == 0 ? 1 : -1) * (0.02 + (bo - 0.12) * rand(i * 9 + 502))"), turn=["(z_ > 0 ? 1 : -1) * (8 + 30 * rand(i * 9 + 505))", "(rand(i * 9 + 506) - 0.5) * 120", 0], count="round(ng * 0.45)", picture="turf"),
     # what hangs over the edges: grass along the eaves and the gables
     part("card", "sod", NEAR, ["-(w / 2 + ev - 0.2) + (w + 2 * ev - 0.4) * floor(i / 2) / (ne - 1)", "form == 0 ? y0 + sod_t * 0.72 : y0 + 0.3", "s * (form == 0 ? bo - 0.01 : bw - 0.01)"], size=["(w + 2 * ev) / ne * 1.7", "0.16 + 0.16 * grass + 0.1 * rand(i)"], let=dict(s="i % 2 == 0 ? 1 : -1"), turn=["-150 - 14 * rand(i + 5)", "s > 0 ? 180 : 0", 0], count="2 * ne", picture="lawn"),
     # bark, boards and the log that holds it all
     when_("form == 0", [prism("w + 2 * ev + 0.03", [["-bo - 0.05", "y0 - 0.075"], [0, "hr - sod_t / cos(sl) - 0.015"], ["bo + 0.05", "y0 - 0.075"], ["bo + 0.05", "y0 - 0.06"], [0, "hr - sod_t / cos(sl) + 0.0"], ["-bo - 0.05", "y0 - 0.06"]], [0, 0, 0], "bark_pale", ALL, turn=[0, 90, 0], grain="x"),
         tube(0.075, [["-w / 2 - ev - 0.12", "y0 + 0.02", "s * (bo + 0.045)"], ["w / 2 + ev + 0.12", "y0 + 0.02", "s * (bo + 0.045)"]], [0, 0, 0], "wood", ALL, let=dict(s="i == 0 ? 1 : -1"), count=2), tube(0.022, [["x", "y0 - 0.13", "s * (bo - 0.5)"], ["x", "y0 - 0.12", "s * (bo + 0.14)"], ["x", "y0 + 0.1", "s * (bo + 0.15)"]], [0, 0, 0], "wood", NEAR, let=dict(s="i % 2 == 0 ? 1 : -1", x="-(w / 2 + ev - 0.4) + (w + 2 * ev - 0.8) * floor(i / 2) / (nh - 1)"), count="2 * nh", bend=0.05)]),
     prism("w - 0.1", [["-bi", "yi_ - 0.03"], [0, "hr - sod_t / cos(sl) - 0.05"], ["bi", "yi_ - 0.03"], ["bi", "yi_"], [0, "hr - sod_t / cos(sl) - 0.02"], ["-bi", "yi_"]], [0, 0, 0], "wood", MID, let=dict(bi="form == 0 ? bo - 0.02 : d / 2", yi_="yt(bi) - sod_t / cos(sl) - 0.02"), turn=[0, 90, 0], grain="x"),
     sweep(rect(0.1, 0.14), [["-w / 2 + 0.2 + (w - 0.4) * i / nr", "yt(zr) - sod_t / cos(sl) - 0.12", "zr"], ["-w / 2 + 0.2 + (w - 0.4) * i / nr", "hr - sod_t / cos(sl) - 0.13", 0], ["-w / 2 + 0.2 + (w - 0.4) * i / nr", "yt(zr) - sod_t / cos(sl) - 0.12", "-zr"]], "wood", MID, let=dict(zr="form == 0 ? bo - 0.15 : d / 2 - 0.1"), count="nr + 1"), box(0.1, 0.16, "d - 0.1", ["-w / 2 + 0.32 + (w - 0.64) * i / nt", "yp", 0], "wood", MID, let=dict(q="0"), count="nt + 1", grain="z"), box("w - 0.2", 0.16, 0.16, [0, "form == 0 ? 0 : max(0, yt(d / 2) - sod_t / cos(sl) - 0.36)", f"{sg} * (d / 2 - 0.12)"], "wood", MID, count=2, grain="x"),
     # Iceland: walls of stone and turf bricks laid aslant; the wooden front between them
     when_("form == 1", [box("w + 2 * ev - 0.12", "y0 - 0.02", "bw - d / 2 - 0.04", [0, 0, f"{sg} * (bw + d / 2) / 2"], "sod_side", ALL, count=2, joined=True), prism("0.12", [["-0.5 * sw_", 0.01], ["0.5 * sw_ - 0.02", 0.01], ["0.5 * sw_ - 0.02 + lean_", "sh_ - 0.015"], ["-0.5 * sw_ + lean_", "sh_ - 0.015"]], ["-w / 2 - ev + 0.16 + (w + 2 * ev - 0.32) * (c + 0.5) / nq", "0.42 + sh_ * rw", "s * (bw - 0.02)"], ["sod_side", "sod", "sod_side", "sod_side"], MID, pick="floor(rand(i) * 4)", let=dict(s="i % 2 == 0 ? 1 : -1", c="floor(i / 2) % nq", rw="floor(i / (2 * nq))", sw_="(w + 2 * ev - 0.32) / nq", sh_="(y0 - 0.44) / nv", lean_="(rw % 2 == 0 ? 1 : -1) * 0.09"), count="y0 > 0.7 ? 2 * nq * nv : 0", round=0.02),
         prism(0.3, [["-0.5 * sz_", 0], ["0.5 * sz_", 0], ["0.46 * sz_", "0.42 * (0.8 + 0.25 * rand(i + 3))", 0.06], ["-0.42 * sz_", "0.42 * (0.8 + 0.25 * rand(i + 5))", 0.06]], ["-w / 2 - ev + 0.1 + (w + 2 * ev - 0.2) * (floor(i / 2) + 0.5) / nz_", 0, "(i % 2 == 0 ? 1 : -1) * (bw - 0.1)"], "stone", MID, let=dict(sz_="(w + 2 * ev - 0.2) / nz_ * 0.98"), count="2 * nz_", round=0.03),
         box(0.34, "max(0.1, min(y0, yt(bw * 0.9)))", "bw - d / 2 + 0.05", ["(i % 2 == 0 ? 1 : -1) * (w / 2 + ev - 0.2)", 0, "(i < 2 ? 1 : -1) * (bw + d / 2 - 0.06) / 2"], "stone", ALL, count=4, round=0.05, joined=True)]),
     *[prism(0.12, [["-d / 2", 0], ["d / 2", 0], ["d / 2", "max(0.02, yt(d / 2) - sod_t / cos(sl) - 0.06)"], [0, "hr - sod_t / cos(sl) - 0.06"], ["-d / 2", "max(0.02, yt(d / 2) - sod_t / cos(sl) - 0.06)"]], [f"{ends} * (w / 2 - 0.06)", 0, 0], "body", ALL, count=2, turn=[0, 90, 0], joined=True, holes=[[["-gw / 2", "gy"], ["gw / 2", "gy"], ["gw / 2", "gy + gh"], ["-gw / 2", "gy + gh"]]])],
     box(0.025, "max(0.05, hi_ - lo_)", 0.05, ["(i < nb ? -1 : 1) * (w / 2 + 0.012)", "lo_", "z_"], "body", NEAR, let=dict(z_="-d / 2 + d * (i % nb + 0.5) / nb", lo_="abs(z_) < gw / 2 + 0.1 ? gy + gh + 0.08 : 0.01", hi_="yt(z_) - sod_t / cos(sl) - 0.08"), count="nb * 2", hide="top bottom", grain="y", when="hi_ > lo_ + 0.05"),
     *[box(a, b, c, [f"{ends} * (w / 2 + {o})", y, z], m, MID, count=2) for a, b, c, o, y, z, m in ((0.02, "gh", "gw", "(-0.05)", "gy", 0, "glass_smoke"), (0.1, 0.07, "gw + 0.16", "0.0", "gy - 0.07", 0, "trim"), (0.1, 0.07, "gw + 0.16", "0.0", "gy + gh", 0, "trim"), (0.1, "gh", 0.07, "0.0", "gy", "gw / 2 + 0.035", "trim"), (0.1, "gh", 0.07, "0.0", "gy", "-gw / 2 - 0.035", "trim"), (0.05, "gh", 0.03, "(-0.03)", "gy", 0, "trim"), (0.05, 0.03, "gw", "(-0.03)", "gy + gh * 0.5", 0, "trim"))],
     sweep(rect(0.035, 0.26, 0, -0.02), [[0, "y_e", "ze"], [0, "hr - sod_t / cos(sl) + 0.1", 0], [0, "y_e", "-ze"]], "trim", ALL, [f"{ends} * (w / 2 + ev + 0.022)", 0, 0], let=dict(ze="form == 0 ? bo + 0.03 : d / 2 + 0.05", y_e="yt(ze) - sod_t / cos(sl) + 0.1"), count=2)],
    dict(ev="form == 0 ? eave : 0.08", bo="form == 0 ? d / 2 + eave : d / 2 + 0.75", bw="form == 0 ? bo + 0.15 : d / 2 + 1.0", hr="h - sod_t * 0.8", y0="form == 0 ? 0.14 : clamp(h * 0.34, 0.4, 1.7)", sl="atan2(hr - y0, bo)", ng="min(270, max(60, (w + 2 * ev) * bo * 11))", ne="max(4, min(26, round((w + 2 * ev) / 0.45)))", nh="max(2, min(14, round(w / 1.2)))", nr="max(2, min(20, round(w / 0.9)))", nt="max(1, min(8, round(w / 2.5)))", yp="form == 0 ? 0 : max(0.05, yt(d / 2) - sod_t / cos(sl) - 0.32)", nq="max(4, min(24, round((w + 2 * ev) / 0.42)))", nv="max(2, min(4, round((y0 - 0.44) / 0.2)))", nz_="max(4, min(26, round((w + 2 * ev) / 0.5)))", nb="max(6, min(40, round(d / 0.22)))", gw="min(0.8, d * 0.17)", gh="clamp((hr - sod_t / cos(sl)) * 0.32, 0.15, 1)", gy="(hr - sod_t / cos(sl)) * 0.32"),
    over=0.5, below=0.12, loose=True, facts=[fact("slope", "Inclinação", "Slope", "sl", "deg"), fact("load", "Peso da turfa molhada", "Weight of the wet turf", "sod_t * 1500", "kg/m2")])
turf["params"].append(WOOD("painted_white", "Tábuas da beirada", "Edge boards", "trim"))
turf = eval(re.sub(r"\byt\(((?:[^()]|\([^()]*\))*)\)", r"(y0 + (hr - y0) * (1 - abs(\1) / bo))", repr(turf)))
held(turf, "h", "min(h, d * 0.75 + 1.4)")

ALL_OF = [thatch, tented, trullo, igloo, tent, turf]
if __name__ == "__main__":
    save(*ALL_OF)
