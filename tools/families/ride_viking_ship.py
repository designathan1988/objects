"""city.rides, the Viking ship: a longship that swings under one axle between two A-frames, loaded from a deck on either side.
Three frames of reference carry the whole ride, each with a function that sets parts down in it:
  swung  what hangs from the axle: an angle from the plumb line and a distance from the axle; x runs along the keel away from the middle, y towards the axle
  framed the plane of an A-frame, which leans: x across it, y up along it from the head, z out of it
  sided  the deck, the same on both sides of the ship: z outwards
What is written on it is in English. Usage: python tools/families/ride_viking_ship.py"""
import math

from lib import *
from parts import on

M = "Medidas de mercado: "
PAINT = lambda id, pt, en, d, when=None: stuff(id, pt, en, d, "paint metal", when)
END = 0.4  # from the last bench to where the ends of the ship begin
PITCH, GAP = 1.05, 0.5  # from bench to bench, and from the middle to the first
FLOOR = 0.5  # the floor above the keel
rad, deg = math.radians, math.degrees
co, si = (lambda a: math.cos(rad(a))), (lambda a: math.sin(rad(a)))
num = lambda v: f"{v:.4f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)
plus = lambda *t: " + ".join(f"({num(q)})" for q in t if num(q) not in ("0", "-0")) or "0"
times = lambda a, b: "0" if num(a) in ("0", "-0") or num(b) in ("0", "-0") else f"({num(a)}) * ({num(b)})"
FIELDS = ("shape", "let", "size", "points", "path")
order = lambda q: {key: q[key] for key in (*FIELDS, *[c for c in q if c not in FIELDS]) if key in q}


# ------------------------------------------------------------------ the three frames
def copies(p, many, more):
    """The part's own number of copies and its sums, `many` times over: k is the place, j the copy within it."""
    q, own, m = dict(p), {l["id"]: l["is"] for l in p.get("let", [])}, p.get("count", 1)
    q["let"] = lets(**(dict(k="i") if m == 1 else dict(k=f"floor(i / ({m}))", j=f"i % ({m})")), **more, **own)
    q["count"] = many if m == 1 else f"({many}) * ({m})"
    return q


halfway = lambda p: times(0.5, p["size"][1]) if p["shape"] in ("box", "cyl", "puff") else "0"


def swung(many, a, r, parts, side="(k % 2 == 0 ? 1 : -1)", id="swing"):
    """Parts set down at the angle `a` and the distance `r` from the axle, by turns towards +x and towards -x (turned half round, so one outline serves both)."""
    out = []
    for p in flat_list([parts]):
        q = copies(p, many, {"sd": side, "a_": a, "sa": "sin(a_)", "ca": "cos(a_)"})
        x, y, z = p["at"]
        tx, ty, tz = p.get("turn", [0, 0, 0])
        h = halfway(p)
        far = plus(r, times(-1, plus(y, h)))
        q["at"] = [f"sd * ({plus(times(far, 'sa'), times(x, 'ca'))})", plus("ya", times(-1, times(far, "ca")), times(x, "sa"), times(-1, h)), times("sd", z)]
        q["turn"] = [tx, plus(ty, "sd > 0 ? 0 : 180"), times("sd", plus(tz, "a_"))]
        q["moves"] = id
        out.append(order(q))
    return out


def framed(parts, many=2, base=("0", "0"), lean="0"):
    """Parts in the plane of the A-frames: about the point `base` (across, up from the head) and turned there by `lean`. k is even in front and odd behind.
    A part turned about x is round: its lean does not matter."""
    out = []
    for p in flat_list([parts]):
        x, y, z = p["at"]
        tx, _, tz = p.get("turn", [0, 0, 0])
        h = halfway(p)
        up = plus(y, h)
        q = copies(p, many, {"sd": "(k % 2 == 0 ? 1 : -1)", **({} if lean == "0" else dict(l_=lean, sl="sin(l_)", cl="cos(l_)"))})
        u = plus(base[0], x) if lean == "0" else plus(base[0], times(x, "cl"), times(-1, times(up, "sl")))
        w = plus(base[1], up) if lean == "0" else plus(base[1], times(x, "sl"), times(up, "cl"))
        q["at"] = [times("sd", u), plus("ya", times(w, "cb"), times(z, "sb"), times(-1, h)), f"sd * ({plus('zt', times(-1, times(w, 'sb')), times(z, 'cb'))})"]
        if num(tx) != "0" or (num(tz) == "0" and lean == "0"):
            q["turn"] = [plus(tx, "0 - be"), "sd > 0 ? 0 : 180", 0]
        else:
            q["let"] += lets(t_=plus(tz, "0" if lean == "0" else "l_"), m_="0 - sd * sb * sin(t_)")
            q["turn"] = ["atan2(0 - sd * sb * cos(t_), sd * cb)", "atan2(0 - m_, sqrt(1 - m_ * m_))", "atan2(cb * sin(t_), sd * cos(t_))"]
        out.append(order(q))
    return out


def sided(parts, many=2):
    """Parts of the front deck, and the same behind, turned half round. With `many` at 4, ex is the end: +1 or -1."""
    out = []
    for p in flat_list([parts]):
        q = copies(p, many, {"sd": "(k % 2 == 0 ? 1 : -1)", **({"ex": "(k < 2 ? 1 : -1)"} if many == 4 else {})})
        x, y, z = p["at"]
        tx, ty, tz = p.get("turn", [0, 0, 0])
        q["at"], q["turn"] = [times("sd", x), y, times("sd", z)], [tx, plus(ty, "sd > 0 ? 0 : 180"), times("sd", tz) if num(tz) != "0" else 0]
        out.append(order(q))
    return out


# ------------------------------------------------------------------ small things
def rod(r, path, at, m, lv=NEAR, sides_=4, **k):
    """A thin bar with sharp edges: rails, rungs, webs. Four sides, or three."""
    return part("tube", m, lv, at, points=[[-r, -r], [r, -r], [r, r], [-r, r]] if sides_ == 4 else [[-r, round(-r * 0.6, 4)], [r, round(-r * 0.6, 4)], [0, round(r * 1.1, 4)]], path=path, **k)


lit = lambda parts: [{**p, "when": "lit"} for p in flat_list([parts])]
strip = lambda w, h, at, m, lv=MID, d=0.03, **k: box(w, h, d, at, m, lv, fit=True, hide="back", when="lit", **k)  # a row of bulbs that looks to +z
disc = lambda points, at, m, lv=MID, **k: lathe(points, at, m, lv, turn=[90, 0, 0], **k)  # turned about z, its face to +z
smooth = lambda t: (lambda c: c * c * (3 - 2 * c))(max(0, min(t, 1)))


def beside(l, q, off):
    """The point beside the line's point q, `off` to its left."""
    a, b = l[max(q - 1, 0)], l[min(q + 1, len(l) - 1)]
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = math.hypot(dx, dy)
    return l[q][0] - dy / d * off, l[q][1] + dx / d * off


def outline(line, wide):
    """A strip of changing width along a line of points, as one outline that runs anticlockwise."""
    side = lambda s: [beside(line, q, s * wide[q] / 2) for q in range(len(line))]
    return [[round(x, 4), round(y, 4)] for x, y in side(-1) + side(1)[::-1]]


def walk(bend, long, step):
    """The points of a line whose direction, in degrees, is `bend(length)`."""
    x = y = 0.0
    out, many = [(x, y)], round(long / step)
    for q in range(many):
        a = bend((q + 0.5) * long / many)
        x, y = x + co(a) * long / many, y + si(a) * long / many
        out.append((x, y))
    return out


def round_shield(x, y, z, s, r=0.41, pick="k"):
    """A round shield that looks to +z (s 1) or -z (s -1): a dished face with four curved fields, a rim, a boss. `z` is its back."""
    t = [90 * s, 0, 0]
    wedge = lambda q: [[round(e * co(q + b), 4), round(e * si(q + b), 4)] for e, b in ((r * 0.24, 0), (r * 0.6, 8), (r * 0.94, 24), (r * 0.94, 39), (r * 0.94, 54), (r * 0.94, 69), (r * 0.6, 53), (r * 0.24, 45))]
    face = lambda pts, m, lv, **k: lathe(pts, [x, y, z], m, lv, turn=t, **k)
    return [face([[r * 0.97, 0.004], [r * 0.6, 0.036], [0, 0.044]], "enamel_cream", NEAR), *[prism(0.012, wedge(q * 90), [x, y, plus(z, s * 0.043)], ["shield_a", "shield_b"], NEAR, pick=pick) for q in range(4)],
            face([[r, -0.01], [r + 0.025, 0.02], [r, 0.055], [r - 0.045, 0.058], [r - 0.05, 0.02]], "gild", NEAR), face([[r * 0.3, 0.045], [r * 0.29, 0.085], [r * 0.2, 0.125], [r * 0.08, 0.15], [0, 0.153]], "gild", NEAR), face([[r + 0.02, 0], [r, 0.05], [0, 0.07]], ["shield_a", "shield_b"], [1, 1], pick=pick)]


# ------------------------------------------------------------------ the hull
STEM = 3.5  # how long the stem is up to where the head or the tail begins
bend = lambda e: 74 * smooth(e / STEM)
stem = walk(bend, STEM, 0.05)
RUNS = 8  # strakes on each side
HALF, KEEL, SHEER = 1.29, 0.09, 0.84  # half the beam the section is drawn for, half the keel's width, and how high the hull stands above the keel between the benches
ENDS = [(ex, ez) for ex in (1, -1) for ez in (1, -1)]
beam_at = lambda f: plus(KEEL, times(round(f, 4), f"(hb - {KEEL})"))
section = lambda q: (si(90 * q) ** 0.82, SHEER * (1 - co(90 * q)) ** 1.15)  # the hull's section in the middle: (share of the half beam beyond the keel, height), q from the keel (0) to the sheer (1)


def strake(q, stations):
    """The middle line of one strake beyond the seats, from the anchor to the stem: (along, up, share of the half beam)."""
    f, up = section(q)
    e = 0.75 + 2.85 * q ** 0.9
    (x1, y1), a = stem[min(round(e / 0.05), len(stem) - 1)], bend(e)
    x1, y1, a1 = x1 - 0.1 * si(a), y1 + 0.1 * co(a), a - 46 + 30 * (1 - q)
    far, out = math.hypot(x1, y1 - up), []
    for w in range(1, stations + 1):
        t = w / stations
        h00, h10, h01, h11 = 2 * t ** 3 - 3 * t * t + 1, t ** 3 - 2 * t * t + t, 3 * t * t - 2 * t ** 3, t ** 3 - t * t
        out.append((h10 * far + h01 * x1 + h11 * far * co(a1), h00 * up + h01 * y1 + h11 * far * si(a1), (h00 - h11 * 0.9) * f))
    return out


def along(line, up, share, ex, ez, mids=10):
    """A path over the ship from its middle to one end: `mids` steps on the arc between the benches, then the points (along, up, share of the beam) of `line`.
    A share of None stays on the middle plane."""
    z = lambda f: "0" if f is None else times(ez, beam_at(f))
    path = [[f"{ex} * (rk - {num(up)}) * sin(te * {q} / {mids})" if q else "0", f"0 - (rk - {num(up)}) * cos(te * {q} / {mids})", z(share)] for q in range(mids + 1)]
    return path + [[f"{ex} * ((rk - {b:.4f}) * se + {a:.4f} * ce)", f"{a:.4f} * se - (rk - {b:.4f}) * ce", z(f)] for a, b, f in line]


def drawn(section_, path, ex, ez, m, lv, **k):
    """An outline (outwards from the middle plane, towards the axle; its first edge the outer face) drawn along a path of the ship that starts in its
    middle. Which way is out on the path's own axes depends on the end and the side."""
    pts = [[round(p * ex * ez, 4), round(q, 4)] for p, q in section_]
    if ex * ez < 0:
        pts = [pts[1], pts[0], *pts[2:][::-1]]
    return part("tube", m, lv, [0, "ya", 0], points=pts, path=path, moves="swing", **k)


def hull():
    """Overlapping strakes on both sides, the rail over them, the keel and a row of bulbs under the rail; for afar, three broad ones."""
    out = []
    for lv, runs, steps, mids, wide in ((NEAR, RUNS, 14, 10, 0.29), (FROM_MID, 3, 5, 3, 0.66)):
        for w in range(runs):
            q = (w + 0.55) / runs
            a, b = section(max(q - 0.05, 0)), section(min(q + 0.05, 1))
            tilt = deg(math.atan2(b[1] - a[1], (b[0] - a[0]) * (HALF - KEEL))) + (5 if runs == RUNS else 0)
            across = [(co(tilt) * x + si(tilt) * y, si(tilt) * x - co(tilt) * y) for x, y in ((-wide / 2, 0.018), (wide / 2, 0.018), (wide / 2, -0.018), (-wide / 2, -0.018))]
            f, up = section(q)
            out += [drawn(across, along(strake(q, steps), up, f, ex, ez, mids), ex, ez, "trim" if w == RUNS - 1 else "hull", lv) for ex, ez in ENDS]
    top = strake(1.0, 14)
    for ex, ez in ENDS:
        out.append(drawn([[0.05, -0.03], [0.05, 0.035], [-0.05, 0.035], [-0.05, -0.03]], along([(a, b + 0.09, f) for a, b, f in top], SHEER + 0.09, 1.0, ex, ez), ex, ez, "gild", NEAR))
        out += lit(drawn([[0.052, -0.06], [0.052, 0.06], [0.03, 0.06], [0.03, -0.06]], along(top[:-1], SHEER, 1.0, ex, ez), ex, ez, "bulbs_warm", MID, fit=True))
    out += [drawn([[0.11, -0.05], [0.11, 0.06], [-0.11, 0.06], [-0.11, -0.05]], along([(x, y + 0.05, None) for x, y in stem[4:20:4]], 0.05, None, ex, 1), ex, 1, "gild", ALL) for ex in (1, -1)]
    return out


# ------------------------------------------------------------------ the ends: a carved stem that carries the dragon's head, and one that curls into its tail
NECK, CURL = STEM + 1.25, STEM + 1.95
neck_wide = lambda e: 0.2 + 0.1 * smooth(e / STEM) + 0.16 * smooth((e - STEM) / 1.25)


def ends():
    neck = lambda e: bend(e) if e < STEM else 74 - 62 * smooth((e - STEM) / 1.5)  # it leans back, then thrusts the head forward
    curl = lambda e: bend(e) if e < STEM - 0.4 else bend(STEM - 0.4) + 78 * (e - STEM + 0.4) + 46 * (e - STEM + 0.4) ** 2
    front, back = walk(neck, NECK, 0.12), walk(curl, CURL, 0.09)
    wide = [neck_wide(q * NECK / (len(front) - 1)) for q in range(len(front))]
    slim = [0.2 + 0.1 * smooth(q * CURL / (len(back) - 1) / 2.4) - 0.21 * smooth((q * CURL / (len(back) - 1) - 2.6) / 2.85) for q in range(len(back))]
    here, out = (lambda parts, s: swung(1, "te", "rk", parts, side=str(s))), []
    for s, l, w, last in ((1, front, wide, len(front) - 3), (-1, back, slim, len(back) - 9)):
        out += here(prism(0.17, outline(l, w), [0, 0.02, 0], "beast", ALL, round=0.03), s)
        for z in (1, -1):  # carving: a wave between two edges on both cheeks of the stem
            line = lambda off, step, first: [[*(round(v, 4) for v in beside(l, q, off(q) * w[q])), 0] for q in range(first, last, step)]
            out += here([rod(0.016, line(lambda q: 0.24 * math.sin(q * 1.15), 1, 6), [0, 0.02, z * 0.088], "gild", sides_=3), *[rod(0.012, line(lambda q: e, 2, 4), [0, 0.02, z * 0.087], "gild", sides_=3) for e in (0.4, -0.4)]], s)
    out += here(ball(0.1, [round(back[-1][0], 4), round(back[-1][1] + 0.02, 4), 0], "gild", MID), -1)
    return out + here(dragon(front, neck(NECK) - 14), 1)


def dragon(line, a):
    """The head: x to the snout, y up. Every part is set down about the end of the neck and turned with it."""
    ox, oy = round(line[-1][0], 4), round(line[-1][1] + 0.02, 4)
    spin = lambda x, y, b=a: (round(x * co(b) - y * si(b), 4), round(x * si(b) + y * co(b), 4))
    spot = lambda x, y, z: [round(ox + spin(x, y)[0], 4), round(oy + spin(x, y)[1], 4), z]
    P = lambda deep, pts, z, m, lv=MID, r=0.03: prism(deep, [list(spin(x, y)) for x, y in pts], [ox, oy, z], m, lv, round=r)
    upper = [(-0.38, -0.1), (-0.12, -0.16), (0.12, -0.06), (0.3, 0.0), (0.55, 0.02), (0.8, 0.0), (0.98, 0.03), (1.04, 0.1), (1.03, 0.2), (0.96, 0.29), (0.87, 0.31), (0.78, 0.27), (0.6, 0.27), (0.42, 0.33), (0.28, 0.44), (0.14, 0.5), (-0.04, 0.5), (-0.24, 0.43), (-0.38, 0.28)]
    lower = [(-0.3, -0.1), (-0.24, -0.26), (-0.04, -0.37), (0.24, -0.42), (0.52, -0.46), (0.74, -0.45), (0.85, -0.38), (0.84, -0.3), (0.72, -0.31), (0.48, -0.31), (0.24, -0.25), (0.1, -0.12), (-0.06, -0.02)]
    cheek = [(-0.32, -0.12), (-0.1, -0.24), (0.14, -0.14), (0.3, 0.06), (0.26, 0.26), (0.1, 0.38), (-0.12, 0.38), (-0.3, 0.22)]
    snout = [(0.3, 0.04), (0.8, 0.04), (0.97, 0.07), (0.99, 0.18), (0.9, 0.25), (0.6, 0.21), (0.36, 0.26)]
    tongue = [(0.02, -0.16), (0.3, -0.24), (0.62, -0.24), (0.98, -0.14), (0.96, -0.1), (0.62, -0.17), (0.3, -0.15), (0.1, -0.06)]
    brow, lip = [(0.02, 0.3), (0.16, 0.34), (0.34, 0.27), (0.4, 0.3), (0.3, 0.42), (0.12, 0.49), (-0.02, 0.42)], [(-0.02, -0.06), (0.14, -0.2), (0.22, -0.16), (0.42, 0.0), (0.7, 0.02), (0.96, 0.05), (0.96, 0.085), (0.68, 0.06), (0.4, 0.05), (0.2, -0.06)]
    ear, horn = [(-0.16, 0.2), (-0.1, 0.3), (-0.3, 0.42), (-0.52, 0.4), (-0.36, 0.28)], [(-0.12, 0.42, 0.13), (-0.32, 0.62, 0.24), (-0.58, 0.74, 0.31), (-0.86, 0.76, 0.33), (-1.1, 0.88, 0.3)]
    out = [P(0.26, upper, 0, "beast", ALL), P(0.22, lower, 0, "beast", ALL), P(0.4, cheek, 0, "beast", MID, 0.06), P(0.34, snout, 0, "beast", NEAR, 0.05), P(0.12, tongue, 0, "enamel_red", MID, 0.02)]
    for s in (1, -1):
        out += [P(0.06, brow, s * 0.19, "gild", MID, 0.02), ball(0.07, spot(0.17, 0.27, s * 0.19), "bulb_gold"), ball(0.03, spot(0.215, 0.27, s * 0.235), "lacquer_black"), ball(0.045, spot(0.9, 0.25, s * 0.13), "gild"), P(0.035, lip, s * 0.16, "gild", NEAR, 0.012), P(0.03, ear, s * 0.215, "gild", NEAR, 0.01)]
        for r, (x0, y0, z0), (x1, y1, z1) in zip((0.075, 0.062, 0.047, 0.03), horn, horn[1:]):  # it sweeps back and up, thinner towards its tip
            out += [tube(r, [spot(x0, y0, s * z0), spot(x1, y1, s * z1)], [0, 0, 0], "horn", MID), ball(r, spot(x1, y1, s * z1), "horn")]
        for x, y, h in ((0.36, 0.02, -0.07), (0.48, 0.025, -0.07), (0.6, 0.025, -0.07), (0.72, 0.02, -0.09), (0.88, 0.02, -0.15), (0.4, -0.29, 0.07), (0.54, -0.3, 0.07), (0.67, -0.3, 0.07), (0.79, -0.3, 0.15)):
            tooth = [(x - 0.03, y), (x + 0.03, y), (x, y + h)]
            out.append(P(0.035, tooth if h > 0 else tooth[::-1], s * 0.09, "ivory", NEAR, 0))
    fin = lambda b, x, y, pts, r: prism(0.05, [list(spin(u, w, b)) for u, w in pts], [round(x, 4), round(y + 0.02, 4), 0], "gild", MID, round=r)
    for q in range(len(line) - 2, len(line) - 20, -2):  # a crest down the back of the neck
        tall = 0.26 - 0.006 * (len(line) - q)
        out.append(fin(deg(math.atan2(line[q][1] - line[q - 1][1], line[q][0] - line[q - 1][0])), *beside(line, q, neck_wide(q * NECK / (len(line) - 1)) / 2 - 0.03), [(-0.13, 0), (0.13, 0), (0.0, tall * 0.6), (-0.14, tall)], 0.012))
    return out + [P(0.05, [(-0.34 + d, 0.42), (-0.18 + d, 0.46), (-0.3 + d, 0.62), (-0.44 + d, 0.66)], 0, "gild", MID, 0.012) for d in (0, 0.17, 0.34)]


# ------------------------------------------------------------------ benches, and the shields at their ends
ROW = lambda q: f"(({GAP} + ({q} + 0.5) * {PITCH}) / rf * 57.29578)"  # the angle of the row q


def benches():
    """One bench across the ship, its rider looking to -x, then set down once for every row of both halves."""
    wide = "(2 * hb - 0.16)"
    shell = [[-0.25, 0], [0.24, 0], [0.3, 0.45], [0.42, 1.12], [0.4, 1.19, 0.03], [0.33, 1.2, 0.03], [0.18, 0.5], [0.1, 0.4], [-0.3, 0.42], [-0.33, 0.36, 0.03]]
    pad = [[-0.345, 0.39, 0.03], [-0.28, 0.36], [0.06, 0.37], [0.13, 0.4], [0.2, 0.5], [0.355, 1.17], [0.33, 1.235, 0.04], [0.25, 1.22, 0.04], [0.21, 1.0], [0.16, 0.9], [0.13, 0.66], [0.07, 0.52], [0.0, 0.475], [-0.26, 0.5], [-0.345, 0.47, 0.03]]
    out = [prism(wide, shell, [0, 0, 0], "seat", MID, round=0.012), prism(f"{wide} / ab - 0.03", pad, [0, 0, f"(j - (ab - 1) / 2) * {wide} / ab"], "pad", MID, count="ab", round=0.02), box(0.5, 1.1, wide, [0.06, 0.04, 0], "seat", FAR, hide="bottom left"),
           rod(0.02, [[0.38, 1.1, f"0.06 - {wide} / 2"], [0.42, 1.36, f"0.1 - {wide} / 2"], [0.42, 1.36, f"{wide} / 2 - 0.1"], [0.38, 1.1, f"{wide} / 2 - 0.06"]], [0, 0, 0], "arms", MID),  # the rail over the back
           lathe([[0.17, 0], [0.16, 0.014], [0.12, 0.014], [0.11, 0.004], [0.05, 0.004], [0.04, 0.02], [0, 0.024]], [0.365, 0.82, "(j - 1) * hb * 0.56"], "gild", NEAR, count=3, turn=[0, 0, -98.5])]  # medallions behind it
    for s in (1, -1):  # a cheek with a rounded top at each end, and its shield
        out += [prism(0.05, [[-0.38, -0.02], [0.44, -0.02], [0.44, 0.78, 0, 0.17], [-0.38, 0.78]], [0, 0, f"{s} * (hb - 0.035)"], "hull", MID, round=0.012), *round_shield(0.03, 0.6, f"{s} * (hb + 0.075)", s, pick="floor(k / 2) + k")]
    return swung("2 * nr", ROW("floor(k / 2)"), "rf", out)


def bars():
    """The lap bars: one across each bench, on an arm at either end, turning about a pin before the feet."""
    z, a, sd_ = "(hb - 0.13)", ROW("floor(i / 2)"), "(i % 2 == 0 ? 1 : -1)"
    out = [tube(0.021, [[-0.52, 0.06, f"0 - {z}"], [-0.27, 0.68, f"0 - {z}"], [-0.27, 0.68, z], [-0.52, 0.06, z]], [0, 0, 0], "safety_yellow", MID, bend=0.07), cyl(0.038, f"2 * {z} - 0.34", [-0.27, f"0.68 - {z} + 0.17", 0], "rubber", NEAR, turn=[90, 0, 0], round=0.01), cyl(0.04, 0.05, [-0.52, 0.035, f"(j == 0 ? -1 : 1) * {z}"], "steel", NEAR, turn=[90, 0, 0], count=2)]
    return swung("2 * nr", ROW("floor(k / 2)"), "rf", out, id="bar"), dict(id="bar", name=two("Travas", "Lap bars"), kind="hinge", each="2 * nr", axis=[0, 0, 1], on="swing", seconds=1.2, say=dict(pt=["Soltar travas", "Travar"], en=["Release", "Lock"]), at=[f"{sd_} * ((rf - 0.06) * sin{a} - 0.52 * cos{a})", f"ya - (rf - 0.06) * cos{a} - 0.52 * sin{a}", 0], open=f"{sd_} * 20")


def inside():
    """The floor between the benches, the closed decks and bulkheads at the ends, and shields along the high ends."""
    path = [[f"rf * sin(te * {q} / 6)", f"0 - rf * cos(te * {q} / 6)", 0] for q in range(-6, 7)]
    out = [part("tube", "deckwood", MID, [0, "ya", 0], points=[["0.07 - hb", -0.04], ["hb - 0.07", -0.04], ["hb - 0.07", 0], ["0.07 - hb", 0]], path=path, moves="swing")]
    share = [(0.0, 1.0), (0.5, 0.93), (1.0, 0.79), (1.5, 0.58), (1.95, 0.33)]
    out += swung(2, "te", "rk", [prism(0.05, [*[[t, f"{-f} * (hb - 0.12)"] for t, f in share], *[[t, f"{f} * (hb - 0.12)"] for t, f in share[::-1]]], [0.05, 0.78, 0], "deckwood", MID, turn=[-90, 0, 14]), box(0.05, 0.42, "2 * hb - 0.16", [0.03, FLOOR - 0.02, 0], "deckwood", MID, round=0.006)])
    top = strake(0.84, 20)  # the shields at the ends follow the sheer: their places are read off the strakes
    for q, r in ((5, 0.36), (10, 0.3)):
        (x0, y0, f0), (x1, y1, f1), (x, y, f) = top[q - 1], top[q + 1], top[q]
        yaw = deg(math.atan2((f0 - f1) * HALF, math.hypot(x1 - x0, y1 - y0)))
        for s in (1, -1):
            for p in round_shield(0, 0, 0, s, r, pick="1"):
                off = 0.043 if p["shape"] == "prism" else 0
                out += swung(2, "te", "rk", {**p, "at": [round(x + off * si(yaw), 4), round(y, 4), f"{s} * ({beam_at(f)} + {num(0.075 + off * co(yaw))})"], "turn": [p.get("turn", [0])[0], round(s * yaw, 2), 0]})
    return out


# ------------------------------------------------------------------ what it hangs by
def hangers():
    """Two trusses fore and two aft: slender chords from the hub to the ship, zigzag webs, ties across, bulbs along the outer face."""
    foot, ZF, out = ("th", "to"), "(hb - 0.26)", []

    def point(g, q, ex, ez):
        """A point on a chord: g 0 the inner, 1 the outer; q from the hub (0) to the ship (1)."""
        spread = f"({foot[g]} * 0.6 + {g * 62})"
        return [f"{ex} * (0.42 * sin{spread} * {1 - q:.4f} + (rf - 0.02) * sin({foot[g]}) * {q:.4f})", f"0 - 0.42 * cos{spread} * {1 - q:.4f} - (rf - 0.02) * cos({foot[g]}) * {q:.4f}", f"{ez} * ({0.62 * (1 - q):.4f} + {ZF} * {q:.4f})"]

    webs, at0 = 9, [0, "ya", 0]
    level = lambda q: 0.12 + 0.82 * q / webs
    for ex, ez in ENDS:
        for g in (0, 1):
            out.append(bar(0.06, [point(g, 0, ex, ez), point(g, 1, ex, ez)], at0, "arms", ALL, moves="swing"))
            out += lit(drawn([[0.078, -0.06], [0.078, 0.06], [0.06, 0.06], [0.06, -0.06]], [point(g, 0.06, ex, ez), point(g, 0.95, ex, ez)], ex, ez, "bulbs_warm" if g == 0 else "bulbs_red", MID, fit=True))
            y = 0.34 * g
            out += swung(1, foot[g], "rf", [box(0.34, 0.03, 0.3, [0, y, f"{ez} * {ZF}"], "steel", NEAR), box(0.16, 0.3, 0.16, [0, y + 0.02, f"{ez} * {ZF}"], "arms", NEAR, taper=0.75), cyl(0.02, 0.05, ["(j % 2 == 0 ? -1 : 1) * 0.13", y + 0.02, f"{ez} * {ZF} + (j < 2 ? -1 : 1) * 0.11"], "steel_brushed", NEAR, count=4)], side=str(ex))
        out.append(rod(0.03, [point(q % 2, level(q), ex, ez) for q in range(webs + 1)], at0, "arms", MID, moves="swing"))
        out.append(rod(0.022, [point(1 if q % 4 in (1, 2) else 0, level(1.5 + q // 2), ex, ez) for q in range(2 * webs - 2)], at0, "arms", NEAR, moves="swing"))
    for ex in (1, -1):  # across the ship, from the front truss to the back one
        for g in (0, 1):
            out += [rod(0.028, [point(g, 0.16 + 0.22 * (q // 2), ex, 1 if q % 4 in (1, 2) else -1) for q in range(8)], at0, "arms", MID, moves="swing"), rod(0.022, [point(g, 0.16 + 0.22 * q, ex, 1 if q % 2 else -1) for q in range(4)], at0, "arms", NEAR, moves="swing")]
    turned_ = dict(turn=[90, 0, 0], moves="swing")  # the hub: a sleeve on the axle with flanged discs that hold the chords
    return out + [cyl(0.3, 1.5, [0, "ya - 0.75", 0], "arms", MID, **turned_), *[lathe([[0.3, -0.025], [0.62, -0.025], [0.62, 0.025], [0.3, 0.025]], [0, "ya", z], "arms", MID, **turned_) for z in (0.5, 0.74, -0.5, -0.74)], cyl(0.024, 0.32, ["0.53 * cos(i * 30 + 15)", "ya + 0.53 * sin(i * 30 + 15) - 0.16", "i < 12 ? 0.62 : -0.62"], "steel_brushed", NEAR, count=24, **turned_)]


# ------------------------------------------------------------------ the A-frames
def frames():
    """Two leaning A-frames: box legs in three lengths with bolted flanges, a head with the bearing, the lit board on every leg, a ladder on one."""
    out = [cyl(0.17, "2 * zt + 0.5", [0, "ya - zt - 0.25", 0], "steel_brushed", MID, turn=[90, 0, 0]), box(0.3, 0.3, "2 * zt - 0.2", [0, "ya + 0.5", 0], "metal", ALL, round=0.01)]
    top = "0 - 0.75"  # where the board begins, below the head
    out += framed([box(0.36, "leg_l", 0.3, [0, "0 - leg_l", 0], "metal", ALL, hide="top bottom", round=0.02), box(0.5, 0.05, 0.42, [0, "0 - leg_l * 0.34 * (j + 1)", 0], "metal", NEAR, round=0.006, count=2),
                   # the board: cream, a row of bulbs down either edge, a wave between them
                   box(0.62, "board_l", 0.05, [0, f"{top} - board_l", 0.18], "board", ALL, round=0.01), strip(0.12, "floor(board_l / 0.12 - 1) * 0.12", ["(j == 0 ? -1 : 1) * 0.235", f"{top} - board_l + 0.08", 0.22], "bulbs_warm", MID, count=2),
                   strip(0.12, 0.48, [0, f"{top} - 0.36 * (j + 0.72) - 0.24", 0.22], ["bulbs_red", "bulbs_blue"], NEAR, count="floor((board_l - 0.2) / 0.36)", pick="floor(j / 2)", turn=[0, 0, "j % 2 == 0 ? 34 : -34"])], 4, base=("(k < 2 ? 1 : -1) * 0.34", "-0.3"), lean="(k < 2 ? 1 : -1) * leg_a")
    rungs = [["-0.2" if q % 4 in (1, 2) else "0.2", f"0 - {q // 2 / 29:.4f} * ladder_l", 0] for q in range(58)]
    out += framed([rod(0.013, rungs, [0, -1.6, -0.36], "steel", sides_=3), *[bar(0.02, [[x, 0.3, 0], [x, "0 - ladder_l - 0.2", 0]], [0, -1.6, -0.36], "metal", MID) for x in (-0.22, 0.22)], box(0.04, 0.04, 0.24, ["(j % 2 == 0 ? -1 : 1) * 0.2", "0 - 1.9 - floor(j / 2) * ladder_l / 4.2", -0.24], "metal", NEAR, count=10)], 2, base=("0 - 0.34", "-0.3"), lean="0 - leg_a")
    return out + framed([prism(0.36, [[-0.62, -0.95, 0.05], [0.62, -0.95, 0.05], [0.72, -0.7, 0.05], [0.4, 0.5, 0.08], [-0.4, 0.5, 0.08], [-0.72, -0.7, 0.05]], [0, 0, 0], "metal", ALL, round=0.02), disc([[0.17, -0.34], [0.3, -0.34], [0.36, -0.3], [0.36, -0.1]], [0, 0, 0], "steel", NEAR), cyl(0.026, 0.04, ["0.27 * cos(j * 60)", "0.27 * sin(j * 60) - 0.02", -0.35], "steel_brushed", NEAR, turn=[90, 0, 0], count=6)]) + feet()


def feet():
    """What carries the legs: plates on timber, jacks, grey lattice to the deck, long struts half way up."""
    out = sided([box(0.9, 0.05, 0.9, ["ex * lx", 0.12, "zf"], "steel", MID, round=0.006), box(1.15, 0.12, 0.28, ["ex * lx", 0, "zf - 0.36 + 0.36 * j"], "pine", MID, count=3, round=0.008), prism(0.06, [[-0.3, 0], [0.3, 0], [0.14, 0.42, 0.06], [-0.14, 0.42, 0.06]], ["ex * lx", 0.17, "zf + (j == 0 ? -1 : 1) * 0.2"], "metal", MID, count=2, round=0.006), cyl(0.045, 0.52, ["ex * lx", 0.2, "zf"], "steel_brushed", NEAR, turn=[90, 0, 0]),
                 cyl(0.03, 0.05, ["ex * lx + (j % 2 == 0 ? -1 : 1) * 0.36", 0.17, "zf + (j < 2 ? -1 : 1) * 0.36"], "steel_brushed", NEAR, count=4)], 4)
    ax, az, bx_, bz = "ex * lx", "(zf - 0.35)", "ex * (ld - 0.1)", "(zi + 0.25)"
    between = lambda t: (f"{ax} * {1 - t:.4f} + {bx_} * {t:.4f}", f"{az} * {1 - t:.4f} + {bz} * {t:.4f}")
    web = [[between(q / 6)[0], 0.26 if q % 2 == 0 else round(0.5 + 0.06 * q, 3), between(q / 6)[1]] for q in range(1, 7)]
    out += sided([bar(0.045, [[ax, 0.26, az], [bx_, 0.26, bz]], [0, 0, 0], "galvanised", ALL), bar(0.045, [[ax, 0.5, az], [bx_, 0.86, bz]], [0, 0, 0], "galvanised", MID), rod(0.026, web, [0, 0, 0], "galvanised", NEAR), bar(0.05, [["ex * (lx - (lx - 0.34) * 0.27)", "ya * 0.27 + 0.1", "zf - (zf - zt) * 0.27 - 0.1"], ["ex * (ld + 0.1)", 0.3, "zi + 0.7"]], [0, 0, 0], "galvanised", MID)], 4)
    return out + [bar(0.06, [["ex * lx", 0.24, "0.5 - zf"], ["ex * lx", 0.24, "zf - 0.5"]], [0, 0, 0], "galvanised", ALL, count=2, let=dict(ex="i == 0 ? -1 : 1"))]


# ------------------------------------------------------------------ the signs
WORD = {"V": (0.66, [((0, 1), (0.33, 0)), ((0.33, 0), (0.66, 1))]), "I": (0.0, [((0, 0), (0, 1))]), "K": (0.56, [((0, 0), (0, 1)), ((0.02, 0.42), (0.54, 1)), ((0.2, 0.58), (0.56, 0))]), "N": (0.6, [((0, 0), (0, 1)), ((0, 1), (0.6, 0)), ((0.6, 0), (0.6, 1))]),
        "G": (0.62, [((0.6, 0.86), (0.4, 1)), ((0.4, 1), (0.16, 1)), ((0.16, 1), (0, 0.8)), ((0, 0.8), (0, 0.2)), ((0, 0.2), (0.16, 0)), ((0.16, 0), (0.46, 0)), ((0.46, 0), (0.62, 0.16)), ((0.62, 0.16), (0.62, 0.46)), ((0.62, 0.46), (0.36, 0.46))])}


def sail():
    """A striped sail on a yard across the A-frame, VIKING in letters filled with bulbs."""
    W, H, cap, many = 5.9, 2.0, 1.12, 11
    low = lambda x: round(-0.26 * (1 - (2 * x / W) ** 2), 4)
    edge = lambda q: round(W * (q / many - 0.5), 4)
    out = [prism(0.05, [[edge(q), low(edge(q))], [edge(q + 0.5), low(edge(q + 0.5)) - 0.05], [edge(q + 1), low(edge(q + 1))], [edge(q + 1), H], [edge(q), H]], [0, 0, 0.36], "shield_a" if q % 2 == 0 else "enamel_cream", ALL) for q in range(many)]
    out += [cyl(0.075, W + 0.5, [0, H + 0.04 - (W + 0.5) / 2, 0.36], "hull", MID, turn=[0, 0, 90]), *[ball(0.12, [s * (W / 2 + 0.27), H + 0.04, 0.36], "gild") for s in (1, -1)], tube(0.03, [[edge(q * many / 8), low(edge(q * many / 8)) - 0.04, 0] for q in range(9)], [0, 0, 0.36], "gild", NEAR),
            cyl(0.11, 0.09, ["-2.7 + 0.54 * j", H - 0.005, 0.36], "rope_sisal", NEAR, count=11, turn=[0, 0, 90], round=0.02), box(0.16, 0.16, 0.5, ["(j == 0 ? -1 : 1) * ya * 0.465 * tan(leg_a)", 0.7, 0.05], "metal", NEAR, count=2), strip(W - 0.02, 0.12, [0, H - 0.2, 0.4], "bulbs_warm", MID)]
    x = -(sum(WORD[c][0] for c in "VIKING") * cap + 5 * 0.42) / 2
    for c in "VIKING":
        for (ax, ay), (bx, by) in WORD[c][1]:
            l, a = math.hypot(bx - ax, by - ay) * cap, round(deg(math.atan2(by - ay, bx - ax)) - 90, 3)
            mx, my, row = round(x + (ax + bx) / 2 * cap, 4), 0.3 + (ay + by) / 2 * cap, round(max(1, round(l / 0.12)) * 0.12, 4)
            out += [box(0.25, round(l + 0.2, 4), 0.09, [mx, round(my - l / 2 - 0.1, 4), 0.44], "letters", MID, turn=[0, 0, a], round=0.01), strip(0.12, row, [mx, round(my - row / 2, 4), 0.5], "bulbs_white", MID, turn=[0, 0, a])]
        x += WORD[c][0] * cap + 0.42
    return framed(out, base=("0", "0 - ya * 0.5"))


def emblem():
    """A great shield at the head of each frame, a sun on it, between two horns."""
    r, y, z = 1.12, 0.15, 0.34
    ray = lambda q: [[round(e * co(q + b), 4), round(e * si(q + b), 4)] for e, b in ((0.42, -11), (0.94, 0), (0.42, 11))]
    out = [disc([[r, -0.06], [r, 0.05], [r - 0.1, 0.07], [0, 0.075]], [0, y, z], "shield_b", ALL), disc([[r + 0.05, -0.02], [r + 0.05, 0.08], [r - 0.02, 0.1], [r - 0.02, -0.02]], [0, y, z], "gild", NEAR), *[prism(0.03, ray(q * 30), [0, y, z + 0.09], "gild" if q % 2 == 0 else "shield_a", MID if q % 2 == 0 else NEAR) for q in range(12)],
           disc([[0.44, 0.07], [0.44, 0.12], [0.3, 0.2], [0, 0.26]], [0, y, z], "shield_a", MID), disc([[0.18, 0.2], [0.17, 0.27], [0, 0.31]], [0, y, z], "gild", NEAR),
           *lit([ball(0.048, [f"{r - 0.09} * cos(j * 11.25)", f"{y} + {r - 0.09} * sin(j * 11.25)", z + 0.1], ["bulb_warm", "neon_pink"], NEAR, count=32, pick="j"), ball(0.04, ["0.5 * cos(j * 22.5)", f"{y} + 0.5 * sin(j * 22.5)", z + 0.09], "bulb_warm", NEAR, count=16), disc([[r - 0.03, 0.09], [r - 0.15, 0.09]], [0, y, z], "bulb_warm", FROM_MID)])]
    horn = [(0.72, 0.86, 0.17), (1.12, 1.0, 0.15), (1.44, 1.24, 0.12), (1.62, 1.56, 0.085), (1.64, 1.9, 0.045)]
    for s in (1, -1):
        for (xa, ya_, ra), (xb, yb, rb) in zip(horn, horn[1:]):
            l = math.hypot(xb - xa, yb - ya_)
            out += [cyl(ra, round(l + 0.03, 4), [round(s * (xa + xb) / 2, 4), round((ya_ + yb) / 2 - l / 2, 4), 0.24], "horn", ALL, top=rb, turn=[0, 0, round(deg(math.atan2(yb - ya_, s * (xb - xa))) - 90, 2)]), ball(rb, [round(s * xb, 4), yb, 0.24], "horn")]
        out.append(cyl(0.19, 0.12, [s * 0.76, 0.81, 0.24], "gild", NEAR, turn=[0, 0, round(deg(math.atan2(0.14, s * 0.4)) - 90, 2)]))
    return framed(out)


# ------------------------------------------------------------------ the decks
def decks():
    """A deck on either side: chequer plate on a painted base with waves, step boxes for the outer rows, lit posts and rails, two flights of stairs, floodlights."""
    mid, end_ = "((zo + zi) / 2)", "(j == 0 ? -1 : 1)"
    out = [box("2 * ld", 0.08, "zo - zi", [0, "dk - 0.08", mid], "steel_tread", ALL), box("2 * ld", 0.1, 0.05, [0, "dk - 0.1", "zo + 0.026"], "gild", MID), box("2 * ld - 0.1", "dk - 0.1", 0.04, [0, 0, "zo - 0.03"], "panel", ALL, hide="top bottom"), box("2 * ld - 0.1", "dk - 0.1", 0.04, [0, 0, "zi + 0.04"], "graphite", MID, hide="top bottom"), box(0.04, "dk - 0.1", "zo - zi - 0.1", [f"{end_} * (ld - 0.03)", 0, mid], "panel", MID, count=2),
           box("2 * ld", 0.03, 0.09, [0, "dk", "zi + 0.045"], "safety_yellow", MID)]
    # the sea along its foot: two rows of waves
    wave = lambda h: [[-0.36, 0], [0.36, 0], [0.36, h * 0.3], [0.2, h * 0.36], [0.06, h * 0.55], [0.0, h * 0.8], [0.06, h * 0.97], [0.16, h], [0.24, h * 0.9], [0.1, h * 1.1], [-0.08, h * 1.04], [-0.22, h * 0.72], [-0.36, h * 0.3]]
    long = "(2 * ld - 0.2)"
    out += [prism(0.03, wave(0.62), [f"{long} * ((j + 0.5) / nw - 0.5)", 0.01, "zo + 0.01"], "sea_light", MID, count="nw"), prism(0.03, wave(0.4), [f"{long} * ((j + 1) / nw - 0.5)", 0.01, "zo + 0.04"], "enamel_cream", NEAR, count="nw - 1")]
    # step boxes: the ship's floor climbs towards its ends
    q_, s_ = ROW("(floor(j / 2) + 1)"), "(j % 2 == 0 ? 1 : -1)"
    box_ = dict(count="2 * nr - 2", let=dict(up=f"max(rf * (1 - cos{q_}) + fl - dk - 0.1, 0.05)", bx_=f"{s_} * rf * sin{q_}"))
    out += [box(PITCH - 0.02, "up", 0.62, ["bx_", "dk", "zi + 0.42"], "steel_tread", MID, round=0.006, **box_), box(PITCH - 0.02, 0.03, 0.03, ["bx_", "dk + up", "zi + 0.71"], "safety_yellow", NEAR, **box_), box(PITCH - 0.02, "up / 2", 0.32, ["bx_", "dk", "zi + 0.89"], "steel_tread", MID, round=0.006, when="up > 0.24", **box_)]
    # posts and rails along the outer edge, between the stairs, and across the ends
    for x, many in (("(2 * j / nb - 1) * lb", "nb + 1"), (f"{end_} * (ld - 0.1)", 2)):
        out += [box(0.17, 1.2, 0.17, [x, "dk", "zo - 0.1"], "panel", MID, count=many, round=0.01), strip(0.12, 0.96, [x, "dk + 0.13", "zo - 0.003"], "bulbs_warm", MID, count=many), cyl(0.14, 0.13, [x, "dk + 1.2", "zo - 0.1"], "gild", NEAR, top=0.02, count=many)]
    out.append(box(0.09, 1.15, 0.09, ["(j % 2 == 0 ? -1 : 1) * (ld - 0.06)", "dk", f"j < 2 ? zi + 0.06 : {mid}"], "panel", MID, count=4))
    for y, lv in ((0.12, MID), (0.56, NEAR), (1.02, MID)):
        out += [rod(0.024, [["0 - lb", f"dk + {y}", "zo - 0.1"], ["lb", f"dk + {y}", "zo - 0.1"]], [0, 0, 0], "arms", lv), rod(0.024, [["ex * (ld - 0.06)", f"dk + {y}", "zi + 0.06"], ["ex * (ld - 0.06)", f"dk + {y}", "zo - 0.1"]], [0, 0, 0], "arms", lv, count=2, let=dict(ex=end_))]
    out += [{**p, "count": "nb"} for p in round_shield("(2 * (j + 0.5) / nb - 1) * lb", "dk + 0.57", "zo - 0.09", 1, 0.33, pick="j")]
    # stairs: treads between two strings, rails on both sides, a gate at the top
    T = 0.27
    step_, ex = ["(floor(j / ns) == 0 ? -1 : 1) * (ld - 0.8)", "dk * (1 - (j % ns + 1) / (ns + 1)) - 0.035"], dict(ex="(j % 2 == 0 ? -1 : 1) * (ld - 0.8) + (j < 2 ? -1 : 1) * 0.56")
    end, half = f"(zo + 0.03 + {T} * ns)", f"zo + 0.03 + {T / 2} * ns"
    out += [box(1.06, 0.035, T + 0.02, [*step_, f"zo + 0.03 + {T} * (j % ns + 0.5)"], "steel_tread", MID, count="2 * ns"), box(1.06, 0.03, 0.02, [step_[0], f"{step_[1]} + 0.004", f"zo + 0.05 + {T} * (j % ns + 1)"], "safety_yellow", NEAR, count="2 * ns"),
            prism(0.045, [[-0.02, -0.3], [f"{T} * ns - 0.14", "0.004 - dk"], [f"{T} * ns + 0.06", "0.004 - dk"], [f"{T} * ns + 0.06", "0.02 - dk + dk / (ns + 1)"], [-0.02, -0.02]], ["ex", "dk", "zo + 0.03"], "panel", MID, count=4, let=ex, turn=[0, -90, 0]), rod(0.02, [["ex", "dk * 0.5 + 0.05", half], ["ex", "dk * 0.5 + dk / (ns + 1) * 0.5 + 0.98", half]], [0, 0, 0], "arms", NEAR, count=4, let=ex)]
    out += [rod(0.022, [["ex", f"dk + {y}", "zo - 0.02"], ["ex", f"dk / (ns + 1) + {y}", end], ["ex", low, f"{end} + 0.05"]], [0, 0, 0], "arms", MID, count=4, let=ex) for y, low in ((0.52, "dk / (ns + 1) + 0.22"), (0.98, 0.03))]
    # floodlights on the posts, each within a ring of bulbs
    mast = dict(count=3, let=dict(mx="(j - 1) * lb * 0.66"))
    out += [cyl(0.04, 2.1, ["mx", "dk + 0.2", "zo - 0.24"], "arms", MID, **mast), box(0.34, 0.26, 0.16, ["mx", "dk + 2.3", "zo - 0.3"], "graphite", MID, turn=[24, 180, 0], round=0.02, **mast), box(0.28, 0.2, 0.012, ["mx", "dk + 2.29", "zo - 0.388"], "bulb_warm", NEAR, turn=[24, 180, 0], when="lit", **mast),
            disc([[0.19, 0], [0.3, -0.02], [0.33, 0.02], [0.3, 0.05], [0.2, 0.05], [0.19, 0]], ["mx", "dk + 1.86", "zo - 0.2"], "shield_a", NEAR, **mast), ball(0.035, ["(floor(j / 10) - 1) * lb * 0.66 + 0.26 * cos(j * 36)", "dk + 1.86 + 0.26 * sin(j * 36)", "zo - 0.14"], "bulb_warm", NEAR, count=30, when="lit")]
    out = sided(out)
    leaf = dict(count=2, let=dict(eg="(j == 0 ? 1 : -1)", ex="0 - eg * (ld - 0.29)"))  # hung on the side of the deck's end
    out += [{**p, "moves": "gate"} for p in sided([box(0.86, 0.62, 0.025, ["ex + eg * 0.51", "dk + 0.24", "zo - 0.1"], "panel", MID, **leaf), rod(0.02, [["ex + eg * 0.05", 0.12, 0], ["ex + eg * 0.98", 0.12, 0], ["ex + eg * 0.98", 1.0, 0], ["ex + eg * 0.05", 1.0, 0], ["ex + eg * 0.05", 0.12, 0]], [0, "dk", "zo - 0.1"], "arms", MID, **leaf)])]
    side = "(i < 2 ? 1 : -1)"
    return out, dict(id="gate", name=two("Portões", "Gates"), kind="hinge", each=4, axis=[0, 1, 0], at=[f"{side} * (i % 2 == 0 ? -1 : 1) * (ld - 0.29)", 0, f"{side} * (zo - 0.1)"], open="(i % 2 == 0 ? 1 : -1) * 88", seconds=1.4)


def drive():
    """Under the ship, between the decks: three tyres on their shafts that rub on the keel, motors, and the frame they stand on."""
    place = lambda c: (f"(rk + 0.36) * sin(({c} - 1) / rk * 57.29578)", f"(ya - (rk + 0.36) * cos(({c} - 1) / rk * 57.29578))")
    cx, cy = place("k")
    one, round_, frame_ = dict(count=3, let=dict(k="i")), dict(turn=[90, 0, 0]), dict(count=6, let=dict(k="i % 3"))
    out = [lathe([[0.16, -0.12], [0.3, -0.13], [0.345, -0.1], [0.36, -0.04], [0.36, 0.04], [0.345, 0.1], [0.3, 0.13], [0.16, 0.12]], [cx, cy, 0], "rubber", MID, moves="tyre", **one, **round_), lathe([[0.05, -0.1], [0.17, -0.09], [0.17, 0.09], [0.05, 0.1]], [cx, cy, 0], "gild", NEAR, moves="tyre", **one, **round_), cyl(0.035, "2 * zi - 0.3", [cx, f"{cy} - zi + 0.15", 0], "steel_brushed", NEAR, **one, **round_),
           bar(0.06, [["0.2 - ld", 0.12, "(i == 0 ? -1 : 1) * 0.6"], ["ld - 0.2", 0.12, "(i == 0 ? -1 : 1) * 0.6"]], [0, 0, 0], "metal", MID, count=2), box(0.16, f"max({cy} - 0.18, 0.02)", 0.12, [cx, 0.18, "(i < 3 ? -1 : 1) * 0.6"], "metal", NEAR, **frame_), box(0.12, 0.06, "2 * zi", ["(i / 4 - 0.5) * 2 * (ld - 0.4)", 0, 0], "galvanised", NEAR, count=5),
           cyl(0.15, 0.4, [cx, f"{cy} - 0.2", -0.98], "machine_green", NEAR, round=0.02, **one, **round_), box(0.2, 0.24, 0.12, [cx, f"{cy} - 0.12", -0.73], "machine_green", NEAR, round=0.02, **one)]
    return out, dict(id="tyre", **{"with": "swing"}, name=two("Pneus de tração", "Drive tyres"), kind="hinge", loop=True, sway=True, each=3, axis=[0, 0, 1], at=[*place("i"), 0], open="0 - ang * rk / 0.36", seconds="beat")


# ------------------------------------------------------------------ booth and fence
def booth():
    """The operator's booth on the front deck's edge, a small longhouse: planked walls, glass all round, a steep roof with crossed boards at its gables."""
    x, z = "bx", "(zo + 0.7)"
    B = lambda w, h, d, dx, dy, dz, m, lv=MID, **k: box(w, h, d, [plus(x, dx), plus("dk", dy), plus(z, dz)], m, lv, **k)
    either = "(i == 0 ? -1 : 1)"
    out = [box(1.8, "dk - 0.02", 1.5, [x, 0, z], "panel", ALL, hide="bottom", round=0.01), B(1.84, 0.06, 1.54, 0, -0.03, 0, "gild", NEAR), B(1.7, 0.9, 0.06, 0, 0.03, 0.68, "hull", MID, round=0.006, grain="x"), B(0.06, 0.9, 1.3, f"{either} * 0.82", 0.03, 0, "hull", MID, count=2, hide="front back", grain="z"), B(1.6, 0.012, 0.07, 0, "0.21 + 0.18 * i", 0.68, "shadow_gap", NEAR, count=4),
           B(0.1, 2.05, 0.1, "(i % 2 == 0 ? -1 : 1) * 0.8", 0.03, "(i < 2 ? 1 : -1) * 0.66", "gild", MID, count=4, hide="top bottom"), B(1.52, 1.1, 0.012, 0, 0.95, 0.68, "glass", MID), B(0.012, 1.1, 1.22, f"{either} * 0.82", 0.95, 0, "glass", MID, count=2), B(1.6, 0.06, 0.4, 0, 0.88, 0.42, "painted_white", NEAR, round=0.004), B(1.9, 0.1, 1.6, 0, 2.05, 0, "gild", MID, round=0.01), B(0.8, 0.1, 0.3, 0, 0.94, 0.4, "graphite", NEAR, taper=0.8),
           cyl(0.028, 0.03, [plus(x, "0.18 * i - 0.27"), plus("dk", 1.04), plus(z, 0.4)], ["signal_green", "signal_amber", "signal_red", "neon_blue"], NEAR, count=4, pick="i"), B(0.34, 0.05, 0.34, 0, 0.62, -0.1, "plastic_black", NEAR, round=0.01), cyl(0.03, 0.59, [x, plus("dk", 0.03), plus(z, -0.1)], "steel", NEAR),
           prism(1.7, [[-0.98, -0.06], [0, 0.94], [0.98, -0.06], [1.05, 0], [0, 1.1], [-1.05, 0]], [x, "dk + 2.17", z], "roof", MID), prism(1.44, [[-0.9, 0], [0.9, 0], [0, 0.9]], [x, "dk + 2.14", z], "hull", MID), prism(1.8, [[-1.0, 0], [1.0, 0], [0, 1.05]], [x, "dk + 2.14", z], "roof", FAR), B(1.74, 1.95, 1.36, 0, 0.03, 0, "hull", FAR, hide="bottom top")]
    board = [[-1.12, -0.1], [-1.02, -0.16], [0.1, 1.02], [0.24, 1.22], [0.26, 1.4], [0.14, 1.5], [0.02, 1.42], [0.06, 1.33], [0.14, 1.38], [0.15, 1.3], [0.02, 1.1]]
    for s, pts in ((1, board), (-1, [[-a, b] for a, b in board[::-1]])):  # boards that cross over the ridge, each ending in a curl
        out += [prism(0.04, pts, [x, "dk + 2.17", plus(z, front * (0.875 + 0.022 * s))], "gild", MID, round=0.006) for front in (1, -1)]
    return out + [strip(1.68, 0.12, [x, "dk + 2.04", plus(z, 0.81)], "bulbs_warm", MID), *round_shield(x, "dk + 2.47", plus(z, 0.735), 1, 0.27, pick="0")]


def fence():
    """Crowd barriers round everything the ship passes over: a tube frame with its bars in one bent rod, feet, and painted boards; openings at every stair."""
    out, many_ = [], 13
    for many, wide, x, z, yaw in (("2 * nz", "(fd * 2 / nz - 0.06)", "(floor(i / nz) == 0 ? -1 : 1) * fw", "(i % nz + 0.5) * 2 * fd / nz - fd", 90), ("4 * nx", "((fw - gx) / nx - 0.06)", "(i % 2 == 0 ? -1 : 1) * (gx + (floor(i / 4) + 0.5) * (fw - gx) / nx)", "(i % 4 < 2 ? 1 : -1) * fd", 0), ("2 * nm", "(2 * gi / nm - 0.06)", "(floor(i / 2) + 0.5) * 2 * gi / nm - gi", "(i % 2 == 0 ? 1 : -1) * fd", 0)):
        k = dict(count=many, turn=[0, yaw, 0], let=dict(px=x, pz=z))
        frame_ = [[f"{wide} * {s}", y, 0] for s, y in ((-0.5, 0.02), (-0.5, 1.1), (0.5, 1.1), (0.5, 0.02))]
        bars_ = [[f"({wide} - 0.14) * {(q // 2) / (many_ - 1) - 0.5:.4f}", 0.2 if q % 4 in (0, 3) else 1.0, 0] for q in range(2 * many_)]
        out += [tube(0.02, frame_, ["px", 0, "pz"], "galvanised", MID, bend=0.12, **k), rod(0.009, bars_, ["px", 0, "pz"], "galvanised", NEAR, sides_=3, **k), box(0.05, 0.02, 0.5, [f"px + {-0.4 if yaw == 0 else 0}", 0, f"pz + {-0.4 if yaw else 0}"], "galvanised", NEAR, **k), box(wide, 0.03, 0.03, ["px", 1.08, "pz"], "galvanised", FAR, **k), box(f"min(1.1, {wide} * 0.6)", 0.36, 0.02, ["px", 0.46, "pz"], ["panel", "shield_a"], MID, pick="i", **k)]
    return on("fence", out)


# ------------------------------------------------------------------ the whole
FIXED = dict(gild="sign_gold", horn="ivory", shield_b="enamel_night", trim="enamel_red", deckwood="oak", pad="leather_black", board="enamel_cream", letters="enamel_night", sea_light="enamel_turquoise", roof="roof_shingle")  # the colours that are no parameter, under their working names
SUMS = dict(ya="h - 2.02", rk="ya - 0.86", rf=f"rk - {FLOOR}", nr=f"min(rows, floor((0.52 * rf - {GAP}) / {PITCH}))", hb="ab * 0.23 + 0.14", te=f"({GAP} + nr * {PITCH} + {END}) / rf * 57.29578", se="sin(te)", ce="cos(te)", th="te - 0.16 / rf * 57.29578", to="te + 0.95 / rf * 57.29578",
            fl="ya - rf", dk="fl - 0.14", fw="max(w / 2 - 0.1, rk + 0.55)", fd="d / 2 - 0.05", zi="hb + 0.34", zo="d / 2 - 2.5", ld=f"rf * sin(({GAP} + nr * {PITCH}) / rf * 57.29578) + 0.7", zt="1.3", zf="d / 2 - 1.05", lx="max(0.54 * ya, (ld + 0.5) * ya / (ya - 2.5))", be="atan2(zf - zt, ya - 0.45)", sb="sin(be)", cb="cos(be)", leg_v="(ya - 0.45) / cb - 0.3", leg_a="atan2(lx - 0.34, leg_v)", leg_l="leg_v / cos(leg_a)", board_l="leg_l - 2.6", ladder_l="leg_l - 4.2",
            ns="round(dk / 0.17) - 1", lb="ld - 1.45", nb="2 * round(lb / 1.7)", bx="0 - lb * 0.42", nw="round(ld / 0.42)", gx="ld - 0.05", gi="ld - 1.55", nz="round(d / 2.3)", nx="max(1, round((fw - gx) / 2.4))", nm="round(gi / 1.15)", beat="2 * pi * sqrt(rk / 9.81) * 1.12")


def ship():
    (laps, locking), (deck_, opening), (tyres, turning) = bars(), decks(), drive()
    row, side = ROW("floor(i / (2 * ab))"), "(floor(i / ab) % 2 == 0 ? 1 : -1)"
    parts = flat_list([hull(), ends(), benches(), laps, inside(), hangers(), frames(), sail(), emblem(), deck_, tyres, booth(), fence()])
    swap = lambda m: [swap(q) for q in m] if isinstance(m, list) else FIXED.get(m, m)
    return recipe("viking_ship", "Viking ship", M + "barcos de 40 lugares ocupam 24,5 x 11 m e têm 13,5 m de altura parados (8 fileiras de 5, até 70 graus); os de 72 lugares, 29,5 x 12 m; os maiores têm cerca de 20 m de altura; balançam 65 a 75 graus para cada lado", ["fw * 2 + 0.2", "h", "d"],
        [length("w", "Comprimento da área cercada", "Length of the fenced ground", 24.6, 19, 34, "x"), length("h", "Altura", "Height", 13.5, 11, 18, "y"), length("d", "Largura da área cercada", "Width of the fenced ground", 13, 12.4, 17, "z"), count("rows", "Fileiras em cada metade", "Rows in each half", 4, 3, 6), count("ab", "Lugares por fileira", "Seats in a row", 5, 4, 6), angle("ang", "Balanço para cada lado", "Swing to each side", 70, 55, 75), switch("lit", "Luzes", "Lights", True), switch("fence", "Grade em volta", "Fence round it", True),
         stuff("hull", "Casco", "Hull", "teak", "wood paint"), PAINT("metal", "Estrutura", "Frames", "enamel_blue"), PAINT("arms", "Braços e corrimãos", "Hangers and rails", "enamel_yellow"), PAINT("seat", "Bancos", "Benches", "enamel_red"), PAINT("beast", "Dragão", "Dragon", "enamel_green"), PAINT("panel", "Painéis", "Panels", "lacquer_blue"), PAINT("shield_a", "Escudos e vela", "Shields and sail", "enamel_red")],
        [{**p, "material": swap(p["material"])} for p in parts], SUMS, over=0.12, clear=dict(front=2),
        moving=[dict(id="swing", name=two("Balançar", "Swing"), kind="hinge", axis=[0, 0, 1], at=[0, "ya", 0], open="ang", seconds="beat", loop=True, sway=True), locking, turning, opening],
        lights=[dict(at=["(i % 2 == 0 ? -1 : 1) * 3.2", "dk + 2.2", "(i < 2 ? 1 : -1) * (zo - 0.6)"], count=4, lumens=3200, kelvin=3000, when="lit"), dict(at=[0, "ya * 0.52", "(i == 0 ? 1 : -1) * (zt + ya * 0.17 + 1.5)"], count=2, lumens=3500, kelvin=3000, when="lit"), dict(at=[0, "ya - 3.4", 0], moves="swing", lumens=4200, kelvin=2900, when="lit")],
        anchors=[anchor("ride", "sit", [f"{side} * ((rf - 0.48) * sin{row} - 0.1 * cos{row})", f"ya - (rf - 0.48) * cos{row} - 0.1 * sin{row}", "(i % ab - (ab - 1) / 2) * (2 * hb - 0.16) / ab"], f"{side} > 0 ? 270 : 90", count="2 * nr * ab"), anchor("way_in", "stand", ["ld - 0.8", "dk", "zo - 0.5"], 180), anchor("operator", "hand", ["bx", "dk + 1.0", "zo + 0.7"], 180)],
        facts=[fact("seats", "Lugares", "Seats", "2 * nr * ab"), fact("swing", "Balanço para cada lado", "Swing to each side", "ang", "deg"), fact("height", "Altura parado", "Height at rest", "h", "m")])


if __name__ == "__main__":
    save(ship())
