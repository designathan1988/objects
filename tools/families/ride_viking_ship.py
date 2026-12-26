"""city.rides, the Viking ship: a longship that swings under one axle between two A-frames, loaded from a deck on either side.
Three frames of reference carry the whole ride, each with a function that sets parts down in it:
  swung  what hangs from the axle: an angle from the plumb line and a distance from the axle; x runs along the keel away from the middle, y towards the axle
  framed the plane of an A-frame, which leans: x across it, y up along it from the head, z out of it
  sided  the deck, the same on both sides of the ship: z outwards
What is written on it is in English. Usage: python tools/families/ride_viking_ship.py"""
import math

from lib import *
from facade import S, wide_of

M = "Market sizes: "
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


ngon = lambda r, many, first=0: [[round(r * co(first + q * 360 / many), 4), round(r * si(first + q * 360 / many), 4)] for q in range(many)]


def round_shield(x, y, z, s, r=0.41, pick="k"):
    """A round shield that looks to +z (s 1) or -z (s -1): a cream face with a whirl of four fields on it, a rim, a boss. `z` is its back."""
    whirl = [[round(e * co(q * 90 + b), 4), round(e * si(q * 90 + b), 4)] for q in range(4) for e, b in ((r * 0.22, 0), (r * 0.6, 8), (r * 0.89, 24), (r * 0.9, 47), (r * 0.89, 69), (r * 0.6, 53))]
    face = lambda pts, m, lv, **k: lathe(pts, [x, y, z], m, lv, turn=[90 * s, 0, 0], **k)
    return [prism(0.03, ngon(r * 0.93, 14), [x, y, plus(z, s * 0.025)], "enamel_cream", NEAR), prism(0.012, whirl, [x, y, plus(z, s * 0.046)], ["shield_a", "shield_b"], NEAR, pick=pick), face([[r + 0.02, 0.012], [r - 0.05, 0.066]], "gild", NEAR), face([[r * 0.28, 0.05], [0, 0.135]], "gild", NEAR), face([[r + 0.02, 0], [0, 0.07]], ["shield_a", "shield_b"], [1, 1], pick=pick)]


# ------------------------------------------------------------------ the hull
STEM = 3.5  # how long the stem is up to where the head or the tail begins
LIFT = 0.11  # the stem stands so much inside the keel's outer face, to clear the tyres
bend = lambda e: 74 * (0.7 * smooth(e / STEM) + 0.3 * min(e / STEM, 1))
stem = walk(bend, STEM, 0.05)
RUNS = 8  # strakes on each side
HALF, KEEL, SHEER = 1.29, 0.09, 0.84  # half the beam the section is drawn for, half the keel's width, and how high the hull stands above the keel between the benches
ENDS = [(ex, ez) for ex in (1, -1) for ez in (1, -1)]
beam_at = lambda f: plus(KEEL, times(round(f, 4), f"(hb - {KEEL})"))
section = lambda q: (si(90 * q) ** 0.82, SHEER * (1 - co(90 * q)) ** 1.15)  # the hull's section in the middle: (share of the half beam beyond the keel, height), q from the keel (0) to the sheer (1)


def strake(q, stations):
    """The middle line of one strake beyond the seats, from the anchor to the stem: (along, up, share of the half beam)."""
    f, up = section(q)
    e = 0.75 + 2.7 * q ** 0.9
    (x1, y1), a = stem[min(round(e / 0.05), len(stem) - 1)], bend(e)
    x1, y1, a1 = x1 - 0.03 * si(a), y1 + LIFT + 0.01 * co(a), a - 46 + 30 * (1 - q)
    far, out = math.hypot(x1, y1 - up), []
    for w in range(1, stations + 1):
        t = w / stations
        h00, h10, h01, h11 = 2 * t ** 3 - 3 * t * t + 1, t ** 3 - 2 * t * t + t, 3 * t * t - 2 * t ** 3, t ** 3 - t * t
        out.append((h10 * far + h01 * x1 + h11 * far * co(a1), h00 * up + h01 * y1 + h11 * far * si(a1), h00 * f - (h11 * 0.9 * f if t < 1 else 0) - 0.035 * h01))
    return out


def along(line, up, share, ex, ez, mids=6):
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
        pts = [pts[1], pts[0], *pts[2:][::-1]] if len(pts) < 5 else [pts[0], *pts[1:][::-1]]
    return part("tube", m, lv, [0, "ya", 0], points=pts, path=path, moves="swing", **k)


LAMPS = lambda out: [[out, 0], [out, 0.06], [out - 0.06, 0.06], [out - 0.06, -0.06], [out, -0.06]]  # a row of bulbs along a path: a bulb stands where its picture begins, so the outline begins in the middle of the face, and is 36 cm round


def hull():
    """Overlapping strakes on both sides, the rail over them, the keel and a row of bulbs under the rail; for afar, three broad ones."""
    out = []
    for lv, runs, steps, mids, wide in ((NEAR, RUNS, 11, 8, 0.23), ([1, 1], 3, 5, 3, 0.66), (FAR, 2, 3, 2, 0.95)):
        for w in range(runs):
            q = (w + 0.55) / runs
            a, b = section(max(q - 0.05, 0)), section(min(q + 0.05, 1))
            tilt = deg(math.atan2(b[1] - a[1], (b[0] - a[0]) * (HALF - KEEL))) + ((12 if w < 5 else 16) if runs == RUNS else 0)
            across = [(co(tilt) * x + si(tilt) * y, si(tilt) * x - co(tilt) * y) for x, y in ((-wide / 2, 0.018), (wide / 2, 0.018), (wide / 2, -0.018), (-wide / 2, -0.018))]
            f, up = section(q)
            for ex, ez in ENDS:
                path = along(strake(q, steps), up, f, ex, ez, mids)
                out.append(drawn(across, path, ex, ez, "trim" if w == RUNS - 1 else "hull", lv))
                if runs == RUNS and w > 3:  # the dark line under the lap
                    (x0, y0), (x1, y1) = across[0], across[3]
                    out.append(drawn([(x1 - 0.004, y1 - 0.016), (x0 + 0.012, y0 - 0.004), (x0 - 0.02, y0)], path[:-1], ex, ez, "seam", NEAR))
    top = strake(1.0, 11)
    for ex, ez in ENDS:
        out.append(drawn([[0.05, -0.03], [0.05, 0.035], [-0.05, 0.035], [-0.05, -0.03]], along([(a, b + 0.09, f) for a, b, f in top], SHEER + 0.09, 1.0, ex, ez), ex, ez, "gild", NEAR))
        out += lit(drawn(LAMPS(0.052), along(top[:-1], SHEER, 1.0, ex, ez), ex, ez, "bulbs_warm", MID, fit=True))
    out += [drawn([[0.11, -0.05], [0.11, 0.06], [-0.11, 0.06], [-0.11, -0.05]], along([(x, y + 0.05, None) for x, y in stem[4:20:4]], 0.05, None, ex, 1), ex, 1, "gild", ALL) for ex in (1, -1)]
    return out


# ------------------------------------------------------------------ the ends: a carved stem that carries the dragon's head, and one that curls into its tail
NECK, CURL = STEM + 1.25, STEM + 1.95
neck_wide = lambda e: 0.2 + 0.1 * smooth(e / STEM) + 0.16 * smooth((e - STEM) / 1.25)


def ends():
    neck = lambda e: bend(e) if e < STEM else 74 - 62 * smooth((e - STEM) / 1.5)  # it leans back, then thrusts the head forward
    curl = lambda e: bend(e) if e < STEM - 0.4 else bend(STEM - 0.4) + 78 * (e - STEM + 0.4) + 46 * (e - STEM + 0.4) ** 2
    front, back = walk(neck, NECK, 0.12), walk(curl, CURL, 0.105)
    wide = [neck_wide(q * NECK / (len(front) - 1)) for q in range(len(front))]
    slim = [0.2 + 0.1 * smooth(q * CURL / (len(back) - 1) / 2.4) - 0.21 * smooth((q * CURL / (len(back) - 1) - 2.6) / 2.85) for q in range(len(back))]
    here, out = (lambda parts, s: swung(1, "te", "rk", parts, side=str(s))), []
    for s, l, w, last in ((1, front, wide, len(front) - 3), (-1, back, slim, len(back) - 9)):
        out += here([prism(0.17, outline(l, w), [0, LIFT, 0], "beast", NEAR, round=0.03), *[prism(0.17, outline([*l[:-1:q], l[-1]], [*w[:-1:q], w[-1]]), [0, LIFT, 0], "beast", lv) for q, lv in ((3, [1, 1]), (6, FAR))]], s)
        for z in (1, -1):  # carving: two strands that cross and cross again, between two edges, on both cheeks of the stem
            line = lambda off, first, step: [[*(round(v, 4) for v in beside(l, q, off(q) * w[q])), 0] for q in range(first, last, step)]
            out += here([*[rod(0.017, line(lambda q: e * math.sin(q * 0.9), 5, 1)[:20 if s > 0 else last], [0, LIFT, z * (0.087 + 0.004 * e)], "gild", sides_=3) for e in (0.25, -0.25)], *[rod(0.014, [*line(lambda q: e, 4, 2), *([[round(v, 4) for v in beside(l, len(l) - 2, e * w[-2])] + [0]] if s > 0 else [])], [0, LIFT, z * 0.087], "gild", sides_=3) for e in (0.42, -0.42)]], s)
    out += here(prism(0.24, outline(front[-13:], [0.62 * w for w in wide[-13:]]), [0, LIFT, 0], "beast", NEAR, round=0.06), 1)
    out += here(prism(0.2, [[round(back[-1][0] + x, 4), round(back[-1][1] + y, 4)] for x, y in ngon(0.1, 12)], [0, LIFT, 0], "gild", MID, round=0.04), -1)
    return out + here(dragon(front, neck(NECK) - 14), 1)


def dragon(line, a):
    """The head: x to the snout, y up. Every part is set down about the end of the neck and turned with it. Turned bodies give it its roundness, outlines its edges."""
    ox, oy = round(line[-1][0], 4), round(line[-1][1] + LIFT, 4)
    spin = lambda x, y, b=a: (round(x * co(b) - y * si(b), 4), round(x * si(b) + y * co(b), 4))
    spot = lambda x, y, z: [round(ox + spin(x, y)[0], 4), round(oy + spin(x, y)[1], 4), z]
    P = lambda deep, pts, z, m, lv=MID, r=0.03: prism(deep, [list(spin(x, y)) for x, y in pts], [ox, oy, z], m, lv, round=r)
    soft = lambda pts: [((1 - k) * x0 + k * x1, (1 - k) * y0 + k * y1) for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]) for k in (0.25, 0.75)]  # its corners cut once
    body = lambda x, y, lean, pts, lv=NEAR: lathe([[r, u] for u, r in pts], spot(x, y, 0), "beast", lv, turn=[0, 0, round(a + lean - 90, 3)])
    upper = [(-0.4, -0.12), (-0.12, -0.18), (0.12, -0.06), (0.3, 0.01), (0.55, 0.03), (0.8, 0.02), (1.0, 0.03), (1.06, 0.12), (1.04, 0.24), (0.96, 0.34), (0.86, 0.35), (0.74, 0.28), (0.55, 0.29), (0.4, 0.36), (0.26, 0.48), (0.1, 0.53), (-0.1, 0.52), (-0.3, 0.42), (-0.42, 0.24)]
    lower, far_jaw = [(-0.32, -0.08), (-0.26, -0.28), (-0.06, -0.38), (0.16, -0.39), (0.4, -0.4), (0.4, -0.31), (0.24, -0.26), (0.1, -0.12), (-0.06, -0.02)], [(-0.32, -0.08), (-0.04, -0.4), (0.52, -0.48), (0.86, -0.45), (0.86, -0.3), (0.24, -0.26), (-0.06, -0.02)]
    throat = [(-0.1, -0.1), (0.06, -0.3), (0.5, -0.36), (0.36, -0.22), (0.3, -0.12), (0.34, -0.03), (0.52, 0.08), (0.1, 0.1)]
    tongue = [(0.02, -0.18), (0.3, -0.26), (0.56, -0.26), (0.8, -0.2), (1.02, -0.06), (1.0, -0.02), (0.78, -0.12), (0.56, -0.18), (0.3, -0.17), (0.1, -0.08)]
    brow, lip = [(0.0, 0.33), (0.14, 0.38), (0.32, 0.31), (0.44, 0.33), (0.32, 0.46), (0.12, 0.56), (-0.14, 0.58), (-0.06, 0.46)], [(-0.04, -0.06), (0.12, -0.22), (0.22, -0.18), (0.42, 0.0), (0.7, 0.02), (1.0, 0.05), (1.0, 0.09), (0.68, 0.07), (0.4, 0.06), (0.2, -0.06), (0.08, 0.0)]
    ear = [(-0.12, 0.14), (-0.06, 0.28), (-0.26, 0.42), (-0.6, 0.46), (-0.4, 0.3)]
    horn = lambda t: tuple(sum(c * b for c, b in zip(p, ((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3))) for p in ((-0.08, -0.36, -0.8, -1.16), (0.36, 0.84, 0.66, 0.98), (0.1, 0.3, 0.36, 0.3)))
    out = [P(0.24, soft(upper), 0, "beast", NEAR, 0.05), P(0.24, upper[::2], 0, "beast", FROM_MID, 0), P(0.19, soft(lower), 0, "beast", NEAR, 0.05), P(0.19, far_jaw, 0, "beast", FROM_MID, 0), P(0.19, throat, 0, "cloth_wine", NEAR, 0), P(0.12, soft(tongue), 0, "enamel_red", NEAR, 0.02),
           body(-0.36, 0.15, 6, [(0, 0), (0.06, 0.15), (0.2, 0.245), (0.4, 0.265), (0.58, 0.225), (0.76, 0.16), (0.98, 0.145), (1.2, 0.16), (1.34, 0.11), (1.38, 0)]), body(-0.16, -0.24, -10, [(0, 0), (0.05, 0.13), (0.24, 0.16), (0.5, 0.115), (0.8, 0.1), (0.92, 0.095), (1.0, 0.07), (1.03, 0.035), (1.04, 0)])]
    for s in (1, -1):
        out += [P(0.1, soft(brow), s * 0.18, "gild", NEAR, 0.03), ball(0.085, spot(0.2, 0.3, s * 0.165), "bulb_gold"), ball(0.04, spot(0.24, 0.295, s * 0.217), "lacquer_black"), P(0.04, soft(lip), s * 0.15, "gild", NEAR, 0.012), P(0.04, soft(ear), s * 0.24, "gild", NEAR, 0.012)]
        for q in range(5):  # the horn sweeps back and up in one taper
            (x0, y0, z0), (x1, y1, z1), r0, r1 = horn(q / 5), horn((q + 1) / 5), 0.068 * (1 - q / 5) ** 0.7 + 0.004, 0.068 * (1 - (q + 1) / 5) ** 0.7 + 0.004
            (ax, ay, _), (bx, by, _) = spot(x0, y0, 0), spot(x1, y1, 0)
            long = math.dist((ax, ay, z0), (bx, by, z1))
            out.append(cyl(round(r0, 4), round(long + 0.012, 4), [round((ax + bx) / 2, 4), round((ay + by) / 2 - long / 2 - 0.006, 4), round(s * (z0 + z1) / 2, 4)], "horn", MID, top=round(r1, 4), turn=[round(deg(math.asin(s * (z1 - z0) / long)), 3), 0, round(deg(math.atan2(ax - bx, by - ay)), 3)]))
        for row, h in (((0.34, 0.03), (0.44, 0.035), (0.54, 0.04), (0.64, 0.04), (0.74, 0.03)), -0.08), (((0.86, 0.06), (0.95, 0.06)), -0.17), (((0.4, -0.31), (0.5, -0.32), (0.6, -0.325), (0.7, -0.325)), 0.09), (((0.76, -0.33), (0.85, -0.33)), 0.16):  # a comb of teeth: straight at the gum, points between
            gum, points = [row[-1], row[0]] if h < 0 else [row[0], row[-1]], [q for (x0, y0), (x1, y1) in zip(row, row[1:]) for q in ((x0, y0), ((x0 + x1) / 2, (y0 + y1) / 2 + h))][1:]
            out.append(P(0.035, [*gum, *(points if h < 0 else points[::-1])], s * 0.095, "ivory", NEAR, 0))
    fin = lambda b, x, y, pts, r: prism(0.05, [list(spin(u, w, b)) for u, w in pts], [round(x, 4), round(y + LIFT, 4), 0], "gild", MID, round=r)
    for q in range(len(line) - 2, len(line) - 12, -2):  # a crest down the back of the neck
        tall = 0.26 - 0.006 * (len(line) - q)
        out.append(fin(deg(math.atan2(line[q][1] - line[q - 1][1], line[q][0] - line[q - 1][0])), *beside(line, q, neck_wide(q * NECK / (len(line) - 1)) / 2 - 0.03), [(-0.13, 0), (0.13, 0), (0.0, tall * 0.6), (-0.14, tall)], 0.012))
    return out + [P(0.05, [(-0.34 + d, 0.42), (-0.18 + d, 0.46), (-0.3 + d, 0.62), (-0.44 + d, 0.66)], 0, "gild", MID, 0.012) for d in (0, 0.17, 0.34)]


# ------------------------------------------------------------------ benches, and the shields at their ends
ROW = lambda q: f"(({GAP} + ({q} + 0.5) * {PITCH}) / rf * 57.29578)"  # the angle of the row q


def benches():
    """One bench across the ship, its rider looking to -x, then set down once for every row of both halves."""
    wide = "(2 * hb - 0.16)"
    shell = [[-0.25, 0], [0.24, 0], [0.3, 0.45], [0.42, 1.12], [0.4, 1.19], [0.33, 1.2], [0.18, 0.5], [0.1, 0.4], [-0.3, 0.42], [-0.33, 0.36]]
    pad = [[-0.335, 0.38], [0.1, 0.38], [0.2, 0.5], [0.355, 1.17], [0.33, 1.23], [0.26, 1.23], [0.17, 0.92], [0.12, 0.6], [0.03, 0.48], [-0.27, 0.5], [-0.36, 0.45]]
    out = [prism(wide, shell, [0, 0, 0], "seat", MID, round=0.012), prism(f"{wide} / ab - 0.03", pad, [0, 0, f"(j - (ab - 1) / 2) * {wide} / ab"], "pad", NEAR, count="ab", round=0.025), prism(f"{wide} - 0.06", [pad[q] for q in (0, 2, 3, 5, 7, 8, 10)], [0, 0, 0], "pad", [1, 1]), box(0.5, 1.1, wide, [0.06, 0.04, 0], "seat", FAR, hide="bottom left"),
           rod(0.02, [[0.38, 1.1, f"0.06 - {wide} / 2"], [0.42, 1.36, f"0.1 - {wide} / 2"], [0.42, 1.36, f"{wide} / 2 - 0.1"], [0.38, 1.1, f"{wide} / 2 - 0.06"]], [0, 0, 0], "arms", MID),  # the rail over the back
           prism(0.03, ngon(0.17, 10), [0.366, 0.82, "(j - (mn - 1) / 2) * hb * 1.12 / (mn - 1)"], "gild", NEAR, count="mn", turn=[0, 90, -10])]  # medallions behind it
    for s in (1, -1):  # a cheek with a rounded top at each end, and its shield
        out += [prism(0.05, [[-0.38, -0.02], [0.44, -0.02], [0.44, 0.7], [0.3, 0.89], [0.12, 0.96], [-0.06, 0.96], [-0.24, 0.89], [-0.38, 0.7]], [0, 0, f"{s} * (hb - 0.035)"], "hull", MID), *round_shield(0.03, 0.6, f"{s} * (hb + 0.075)", s, pick="floor(k / 2) + k")]
    return swung("2 * nr", ROW("floor(k / 2)"), "rf", out)


def bars():
    """The lap bars: one across each bench, on an arm at either end, turning about a pin before the feet."""
    z, a, sd_ = "(hb - 0.13)", ROW("floor(i / 2)"), "(i % 2 == 0 ? 1 : -1)"
    out = [rod(0.02, [[-0.52, 0.06, f"0 - {z}"], [-0.295, 0.62, f"0 - {z}"], [-0.27, 0.68, f"0.07 - {z}"], [-0.27, 0.68, f"{z} - 0.07"], [-0.295, 0.62, z], [-0.52, 0.06, z]], [0, 0, 0], "safety_yellow", MID), prism(f"2 * {z} - 0.34", ngon(0.038, 8), [-0.27, 0.68, 0], "rubber", NEAR)]
    return swung("2 * nr", ROW("floor(k / 2)"), "rf", out, id="bar"), dict(id="bar", name=two("Travas", "Lap bars"), kind="hinge", each="2 * nr", axis=[0, 0, 1], on="swing", seconds=1.2, say=dict(pt=["Soltar travas", "Travar"], en=["Release", "Lock"]), at=[f"{sd_} * ((rf - 0.06) * sin{a} - 0.52 * cos{a})", f"ya - (rf - 0.06) * cos{a} - 0.52 * sin{a}", 0], open=f"{sd_} * 20")


def inside():
    """The floor between the benches, the closed decks and bulkheads at the ends, and shields along the high ends."""
    path = [[f"rf * sin(te * {q} / 6)", f"0 - rf * cos(te * {q} / 6)", 0] for q in range(-6, 7)]
    out = [part("tube", "deckwood", MID, [0, "ya", 0], points=[["0.07 - hb", -0.04], ["hb - 0.07", -0.04], ["hb - 0.07", 0], ["0.07 - hb", 0]], path=path, moves="swing")]
    share = [(0.0, 0.97), (0.5, 0.9), (1.0, 0.7), (1.4, 0.44), (1.75, 0.2)]
    out += swung(2, "te", "rk", [prism(0.05, [*[[t, f"{-f} * (hb - 0.12)"] for t, f in share], *[[t, f"{f} * (hb - 0.12)"] for t, f in share[::-1]]], [0.05, 0.78, 0], "deckwood", MID, turn=[-90, 0, 14]), box(0.05, 0.42, "2 * hb - 0.16", [0.03, FLOOR - 0.02, 0], "deckwood", MID, round=0.006)])
    top = strake(0.84, 20)  # the shields at the ends follow the sheer: their places are read off the strakes
    for q, r in ((5, 0.36), (10, 0.3)):
        (x0, y0, f0), (x1, y1, f1), (x, y, f) = top[q - 1], top[q + 1], top[q]
        yaw = deg(math.atan2((f0 - f1) * HALF, math.hypot(x1 - x0, y1 - y0)))
        for s in (1, -1):
            for p in round_shield(0, 0, 0, s, r, pick="1"):
                off = abs(float(str(p["at"][2]).strip("()")))
                out += swung(2, "te", "rk", {**p, "at": [round(x + off * si(yaw), 4), round(y, 4), f"{s} * ({beam_at(f)} + {num(0.075 + off * co(yaw))})"], "turn": [p.get("turn", [0])[0], round(s * yaw, 2), 0]})
    return out


# ------------------------------------------------------------------ what it hangs by
def hangers():
    """Two trusses fore and two aft: slender chords from the hub to the ship, zigzag webs, ties across, bulbs along the outer face."""
    foot, ZF, out = ("th", "to"), ("(hb - 0.26)", "(hb - 0.52)"), []

    def point(g, q, ex, ez):
        """A point on a chord: g 0 the inner, 1 the outer; q from the hub (0) to the ship (1)."""
        spread = f"({foot[g]} * 0.6 + {g * 62})"
        return [f"{ex} * (0.38 * sin{spread} * {1 - q:.4f} + (rf - 0.02) * sin({foot[g]}) * {q:.4f})", f"0 - 0.38 * cos{spread} * {1 - q:.4f} - (rf - 0.02) * cos({foot[g]}) * {q:.4f}", f"{ez} * ({0.53 * (1 - q):.4f} + {ZF[g]} * {q:.4f})"]

    webs, at0 = 9, [0, "ya", 0]
    level = lambda q: 0.12 + 0.82 * q / webs
    for ex, ez in ENDS:
        for g in (0, 1):
            out.append(bar(0.06, [point(g, 0, ex, ez), point(g, 1, ex, ez)], at0, "arms", ALL, moves="swing"))
            out += lit(drawn(LAMPS(0.078), [point(g, 0.06, ex, ez), point(g, 0.95, ex, ez)], ex, ez, "bulbs_warm" if g == 0 else "bulbs_red", MID, fit=True))
            y = 0.34 * g
            out += swung(1, foot[g], "rf", box(0.3, 0.3, 0.3, [0, y, f"{ez} * {ZF[g]}"], "arms", NEAR, taper=0.45), side=str(ex))
        out.append(rod(0.03, [point(q % 2, level(q), ex, ez) for q in range(webs + 1)], at0, "arms", MID, moves="swing"))
        out.append(rod(0.022, [point(1 if q % 4 in (1, 2) else 0, level(1.5 + q // 2), ex, ez) for q in range(2 * webs - 2)], at0, "arms", NEAR, moves="swing"))
    for ex in (1, -1):  # across the ship, from the front truss to the back one
        for g in (0, 1):
            out += [rod(0.028, [point(g, 0.16 + 0.22 * (q // 2), ex, 1 if q % 4 in (1, 2) else -1) for q in range(8)], at0, "arms", MID, moves="swing"), rod(0.022, [point(g, 0.16 + 0.22 * q, ex, 1 if q % 2 else -1) for q in range(4)], at0, "arms", NEAR, moves="swing")]
    turned_ = dict(turn=[90, 0, 0], moves="swing")  # the hub: a sleeve on the axle with flanged discs that hold the chords
    return out + [cyl(0.3, 1.32, [0, "ya - 0.66", 0], "arms", MID, **turned_), *[prism(0.05, ngon(0.48, 24), [0, "ya", z], "arms", MID, moves="swing") for z in (0.42, 0.64, -0.42, -0.64)], box(0.045, 0.045, 0.3, ["0.4 * cos(i * 90 + 45)", "ya + 0.4 * sin(i * 90 + 45) - 0.022", "i < 4 ? 0.53 : -0.53"], "steel_brushed", NEAR, count=8, moves="swing")]


# ------------------------------------------------------------------ the A-frames
def frames():
    """Two leaning A-frames: box legs in three lengths with bolted flanges, a head with the bearing, the lit board on every leg, a ladder on one."""
    out = [cyl(0.17, "2 * zt + 0.5", [0, "ya - zt - 0.25", 0], "steel_brushed", MID, turn=[90, 0, 0]), box(0.3, 0.26, "2 * zt - 0.2", [0, "ya + 0.56", 0], "metal", ALL, round=0.01)]
    top = "0 - 0.75"  # where the board begins, below the head
    out += framed([box(0.36, "leg_l", 0.3, [0, "0 - leg_l", 0], "metal", ALL, hide="top bottom", round=0.02), box(0.5, 0.05, 0.36, [0, "0 - leg_l * 0.34 * (j + 1)", 0], "metal", NEAR, count=2),
                   # the board: cream, a row of bulbs down either edge, a wave between them
                   box(0.62, "board_l", 0.05, [0, f"{top} - board_l", 0.18], "board", ALL), strip(0.12, "floor(board_l / 0.12 - 1) * 0.12", ["(j == 0 ? -1 : 1) * 0.235", f"{top} - board_l + 0.08", 0.22], "bulbs_warm", MID, count=2),
                   strip(0.3, "board_l - 0.2", [0, f"{top} - board_l + 0.1", 0.22], "bulb_warm", FAR), strip(0.12, "zz * 1.08", [0, f"{top} - zz * (j + 0.6) - zz * 0.54", "0.21 + 0.004 * (j % 2)"], ["bulbs_red", "bulbs_blue"], NEAR, count="zn", pick="floor(j / 2)", turn=[0, 0, "j % 2 == 0 ? 21 : -21"])], 4, base=("(k < 2 ? 1 : -1) * 0.34", "-0.3"), lean="(k < 2 ? 1 : -1) * leg_a")
    rungs = [["-0.2" if q % 4 in (1, 2) else "0.2", f"0 - {q // 2 / 24:.4f} * ladder_l", 0] for q in range(48)]
    out += framed([rod(0.013, rungs, [0, -1.6, -0.36], "steel", sides_=3), *[bar(0.02, [[x, 0.3, 0], [x, "0 - ladder_l - 0.2", 0]], [0, -1.6, -0.36], "metal", MID) for x in (-0.22, 0.22)], box(0.04, 0.04, 0.24, ["(j % 2 == 0 ? -1 : 1) * 0.2", "0 - 1.9 - floor(j / 2) * ladder_l / 2.1", -0.24], "metal", NEAR, count=6)], 2, base=("0 - 0.34", "-0.3"), lean="0 - leg_a")
    return out + framed([prism(0.36, [[-0.62, -0.95, 0.05], [0.62, -0.95, 0.05], [0.72, -0.7, 0.05], [0.4, 0.76, 0.08], [-0.4, 0.76, 0.08], [-0.72, -0.7, 0.05]], [0, 0, 0], "metal", ALL, round=0.02), disc([[0.17, -0.34], [0.34, -0.34], [0.36, -0.1]], [0, 0, 0], "steel", NEAR), box(0.05, 0.05, 0.05, ["0.27 * cos(j * 72)", "0.27 * sin(j * 72) - 0.025", -0.35], "steel_brushed", NEAR, count=5)]) + feet()


def feet():
    """What carries the legs: plates on timber, jacks, grey lattice to the deck, long struts half way up."""
    out = sided([box(0.9, 0.05, 0.9, ["ex * lx", 0.12, "zf"], "steel", MID, round=0.006), box(1.15, 0.12, 0.28, ["ex * lx", 0, "zf - 0.32 + 0.64 * j"], "pine", MID, count=2), prism(0.06, [[-0.3, 0], [0.3, 0], [0.2, 0.36], [0.1, 0.44], [-0.1, 0.44], [-0.2, 0.36]], ["ex * lx", 0.17, "zf + (j == 0 ? -1 : 1) * 0.2"], "metal", MID, count=2), cyl(0.045, 0.52, ["ex * lx", 0.2, "zf"], "steel_brushed", NEAR, turn=[90, 0, 0])], 4)
    ax, az, bx_, bz = "ex * lx", "(zf - 0.35)", "ex * (ld - 0.1)", "(zi + 0.25)"
    between = lambda t: (f"{ax} * {1 - t:.4f} + {bx_} * {t:.4f}", f"{az} * {1 - t:.4f} + {bz} * {t:.4f}")
    web = [[between(q / 6)[0], 0.26 if q % 2 == 0 else round(0.5 + 0.06 * q, 3), between(q / 6)[1]] for q in range(1, 7)]
    out += sided([bar(0.045, [[ax, 0.26, az], [bx_, 0.26, bz]], [0, 0, 0], "galvanised", ALL), bar(0.045, [[ax, 0.5, az], [bx_, 0.86, bz]], [0, 0, 0], "galvanised", MID), rod(0.026, web, [0, 0, 0], "galvanised", NEAR), bar(0.05, [["ex * (lx - (lx - 0.34) * 0.2)", "ya * 0.2 + 0.1", "zf - (zf - zt) * 0.2 - 0.1"], ["ex * lx", 0.3, "zi + 0.3"]], [0, 0, 0], "galvanised", MID)], 4)
    return out + [bar(0.06, [["ex * lx", 0.24, "0.5 - zf"], ["ex * lx", 0.24, "zf - 0.5"]], [0, 0, 0], "galvanised", ALL, count=2, let=dict(ex="i == 0 ? -1 : 1"))]


# ------------------------------------------------------------------ the signs
WORD = {"V": (0.66, [((0, 1), (0.33, 0)), ((0.33, 0), (0.66, 1))]), "I": (0.0, [((0, 0), (0, 1))]), "K": (0.56, [((0, 0), (0, 1)), ((0.02, 0.42), (0.54, 1)), ((0.2, 0.58), (0.56, 0))]), "N": (0.6, [((0, 0), (0, 1)), ((0, 1), (0.6, 0)), ((0.6, 0), (0.6, 1))]),
        "G": (0.62, [((0.6, 0.86), (0.42, 1)), ((0.42, 1), (0, 0.72)), ((0, 0.72), (0, 0.2)), ((0, 0.2), (0.2, 0)), ((0.2, 0), (0.62, 0.0)), ((0.62, 0.0), (0.62, 0.46)), ((0.62, 0.46), (0.36, 0.46))])}


def sail():
    """A striped sail on a yard across the A-frame, VIKING in letters filled with bulbs."""
    W, H, cap, many = 5.9, 2.0, 1.12, 11
    low = lambda x: round(-0.26 * (1 - (2 * x / W) ** 2), 4)
    edge = lambda q: round(W * (q / many - 0.5), 4)
    out = [prism(0.05, [[edge(q), low(edge(q))], [edge(q + 0.5), low(edge(q + 0.5)) - 0.05], [edge(q + 1), low(edge(q + 1))], [edge(q + 1), H], [edge(q), H]], [0, 0, 0.36], "shield_a" if q % 2 == 0 else "enamel_cream", MID) for q in range(many)]
    out += [box(W, H + 0.18, 0.04, [0, -0.18, 0.36], "enamel_cream", FAR, hide="top bottom left right"), box(W / many, H + 0.18, 0.05, [f"{W / many:.4f} * (2 * j - 5)", -0.18, 0.36], "shield_a", FAR, count=6, hide="top bottom left right")]
    far = []
    out += [cyl(0.075, W + 0.5, [0, H + 0.04 - (W + 0.5) / 2, 0.36], "hull", MID, turn=[0, 0, 90]), *[cyl(0.13, 0.1, [s * (W / 2 + 0.27), H - 0.01, 0.36], "gild", NEAR, top=0.05, turn=[0, 0, -90 * s]) for s in (1, -1)], rod(0.026, [[edge(q * many / 8), low(edge(q * many / 8)) - 0.04, 0] for q in range(9)], [0, 0, 0.36], "gild"), box(0.16, 0.16, 0.5, ["(j == 0 ? -1 : 1) * ya * 0.465 * tan(leg_a)", 0.7, 0.05], "metal", NEAR, count=2), strip(W - 0.02, 0.12, [0, H - 0.2, 0.4], "bulbs_warm", MID)]
    glyphs = {c: S[c][1] for c in "VIKNG"}  # for afar, each a bent bar or two
    x = -(sum(WORD[c][0] for c in "VIKING") * cap + 5 * 0.42) / 2
    for c in "VIKING":
        for (ax, ay), (bx, by) in WORD[c][1]:
            l, a = math.hypot(bx - ax, by - ay) * cap, round(deg(math.atan2(by - ay, bx - ax)) - 90, 3)
            mx, my, row = round(x + (ax + bx) / 2 * cap, 4), 0.3 + (ay + by) / 2 * cap, round(max(1, round(l / 0.12)) * 0.12, 4)
            out += [box(0.25, round(l + 0.2, 4), 0.09, [mx, round(my - l / 2 - 0.1, 4), 0.44], "letters", MID, turn=[0, 0, a]), strip(0.12, row, [mx, round(my - row / 2, 4), 0.5], "bulbs_white", MID, turn=[0, 0, a])]
        far += [part("tube", "letters", FAR, [round(x, 4), 0.3, 0.42], points=[[-0.1, -0.02], [0.1, -0.02], [0.1, 0.02], [-0.1, 0.02]], path=[[round(a * cap, 4), round(b * cap, 4), 0] for a, b in line]) for line in glyphs[c]]
        x += WORD[c][0] * cap + 0.42
    return framed(out, base=("0", "0 - ya * 0.5")) + framed(far, 1, base=("0", "0 - ya * 0.5"))


def emblem():
    """A great shield at the head of each frame, a sun on it, between two horns."""
    r, y, z = 1.04, 0.15, 0.34
    sun = lambda first: [[round(e * co(first + q * 60 + b), 4), round(e * si(first + q * 60 + b), 4)] for q in range(6) for e, b in ((0.4, -12), (0.8, 0), (0.4, 12))]
    out = [prism(0.13, ngon(r, 48), [0, y, z], "shield_b", NEAR), prism(0.12, ngon(r, 14), [0, y, z], "shield_b", FROM_MID), disc([[r + 0.05, -0.02], [r + 0.05, 0.08], [r - 0.02, 0.09]], [0, y, z], "gild", NEAR), prism(0.05, sun(0), [0, y, z + 0.09], "gild", MID), prism(0.04, sun(30), [0, y, z + 0.085], "shield_a", NEAR),
           disc([[0.44, 0.07], [0, 0.27]], [0, y, z], "shield_a", NEAR), prism(0.2, ngon(0.42, 10), [0, y, z + 0.1], "shield_a", FROM_MID), disc([[0.18, 0.2], [0, 0.3]], [0, y, z], "gild", NEAR),
           strip(0.12, 0.6, [f"{r - 0.12} * cos(j * 36 + 18)", f"{y - 0.3} + {r - 0.12} * sin(j * 36 + 18)", z + 0.09], ["bulbs_warm", "bulbs_red"], NEAR, count=10, pick="j", turn=[0, 0, "j * 36 + 18"]), prism(0.02, ngon(r - 0.03, 24), [0, y, z + 0.07], "bulb_warm", [1, 1], when="lit", holes=[ngon(r - 0.15, 24)])]
    horn = [(0.7, 0.84, 0.165), (1.12, 0.97, 0.15), (1.44, 1.23, 0.115), (1.61, 1.57, 0.07), (1.62, 1.9, 0.012)]
    for s in (1, -1):
        for (xa, ya_, ra), (xb, yb, rb) in zip(horn, horn[1:]):
            l = math.hypot(xb - xa, yb - ya_) + 0.05
            out.append(cyl(ra, round(l, 4), [round(s * (xa + xb) / 2, 4), round((ya_ + yb) / 2 - l / 2, 4), 0.24], "horn", MID, top=rb, turn=[0, 0, round(deg(math.atan2(yb - ya_, s * (xb - xa))) - 90, 2)]))
        out += [prism(0.38, outline([(s * 0.7, 0.84), (s * 0.84, 0.884)], (0.38, 0.38)), [0, 0, 0.24], "gild", NEAR, round=0.08), prism(0.2, outline([(s * a, b) for a, b, _ in horn], [2 * r for *_, r in horn]), [0, 0, 0.24], "horn", FAR)]
    return framed(out)


# ------------------------------------------------------------------ the decks
def decks():
    """A deck on either side: chequer plate on a painted base with waves, step boxes for the outer rows, lit posts and rails, two flights of stairs, floodlights."""
    mid, end_ = "((zo + zi) / 2)", "(j == 0 ? -1 : 1)"
    out = [box("2 * ld", 0.08, "zo - zi", [0, "dk - 0.08", mid], "plate", ALL), box("2 * ld", 0.1, 0.05, [0, "dk - 0.1", "zo + 0.026"], "gild", MID), box("2 * ld - 0.1", "dk - 0.1", 0.04, [0, 0, "zo - 0.03"], "panel", ALL, hide="top bottom"), box("2 * ld - 0.1", "dk - 0.1", 0.04, [0, 0, "zi + 0.04"], "graphite", MID, hide="top bottom"), box(0.04, "dk - 0.1", "zo - zi - 0.1", [f"{end_} * (ld - 0.03)", 0, mid], "panel", MID, count=2),
           box("2 * ld", 0.03, 0.09, [0, "dk", "zi + 0.045"], "safety_yellow", MID)]
    # the sea along its foot: two rows of waves
    wave = lambda h, k=1.7: [[round(a * k, 3), round(b * h, 3)] for a, b in ((-0.36, 0), (0.36, 0), (0.36, 0.3), (0.2, 0.36), (0.06, 0.55), (0.0, 0.8), (0.06, 0.97), (0.16, 1), (0.24, 0.9), (0.1, 1.1), (-0.08, 1.04), (-0.22, 0.72), (-0.36, 0.3))]
    long = "(2 * ld - 0.2)"
    out += [prism(0.03, wave(0.92), [f"{long} * ((j + 0.5) / nw - 0.5)", 0.01, "zo + 0.01"], "sea_light", NEAR, count="nw"), box(long, 0.45, 0.03, [0, 0.01, "zo + 0.01"], "sea_light", FROM_MID, hide="back bottom")]
    surf = sided(prism(0.03, wave(0.52), [f"{long} * ((j + 1) / nw - 0.5)", 0.01, "zo + 0.04"], "enamel_cream", NEAR, count="nw - 1"), 1)
    # step boxes: the ship's floor climbs towards its ends
    q_, s_ = ROW("(floor(j / 2) + 1)"), "(j % 2 == 0 ? 1 : -1)"
    box_ = dict(count="2 * nr - 2", let=dict(up=f"max(rf * (1 - cos{q_}) + fl - dk - 0.1, 0.05)", bx_=f"{s_} * rf * sin{q_}"))
    out += [box(PITCH - 0.02, "up", 0.62, ["bx_", "dk", "zi + 0.42"], "plate", MID, **box_), box(PITCH - 0.02, "up / 2", 0.32, ["bx_", "dk", "zi + 0.89"], "plate", MID, when="up > 0.24", **box_)]
    # posts and rails along the outer edge, between the stairs, and across the ends
    for x, many in (("(2 * j / nb - 1) * lb", "nb + 1"), (f"{end_} * (ld - 0.1)", 2), (f"{end_} * (ld - 0.67)", 2)):
        out += [box(0.17, 1.2, 0.17, [x, "dk", "zo - 0.1"], "panel", MID, count=many), strip(0.12, 0.96, [x, "dk + 0.13", "zo - 0.003"], "bulbs_warm", MID, count=many), box(0.24, 0.13, 0.24, [x, "dk + 1.2", "zo - 0.1"], "gild", NEAR, taper=0.1, turn=[180, 0, 0], count=many)]
    out.append(box(0.09, 1.15, 0.09, ["(j % 2 == 0 ? -1 : 1) * (ld - 0.06)", "dk", f"j < 2 ? zi + 0.06 : {mid}"], "panel", MID, count=4))
    for y, lv in ((0.12, MID), (0.56, NEAR), (1.02, MID)):
        out += [rod(0.024, [["0 - lb", f"dk + {y}", "zo - 0.1"], ["lb", f"dk + {y}", "zo - 0.1"]], [0, 0, 0], "arms", lv), rod(0.024, [["ex * (ld - 0.06)", f"dk + {y}", "zi + 0.06"], ["ex * (ld - 0.06)", f"dk + {y}", "zo - 0.1"], ["ex * (ld - 0.67)", f"dk + {y}", "zo - 0.1"]], [0, 0, 0], "arms", lv, count=2, let=dict(ex=end_))]
    out += [{**p, "count": "nb"} for p in round_shield("(2 * (j + 0.5) / nb - 1) * lb", "dk + 0.57", "zo - 0.09", 1, 0.33, pick="j")]
    # stairs: treads between two strings, rails on both sides, a gate at the top
    T = 0.27
    step_, ex = ["(floor(j / ns) == 0 ? -1 : 1) * (ld - 1.3)", "dk * (1 - (j % ns + 1) / (ns + 1)) - 0.035"], dict(ex="(j % 2 == 0 ? -1 : 1) * (ld - 1.3) + (j < 2 ? -1 : 1) * 0.56")
    end, half = f"(zo + 0.03 + {T} * ns)", f"zo + 0.03 + {T / 2} * ns"
    out += [box(1.06, 0.035, T + 0.02, [*step_, f"zo + 0.03 + {T} * (j % ns + 0.5)"], "plate", MID, count="2 * ns", faces=dict(front="safety_yellow")),
            prism(0.045, [[-0.02, -0.3], [f"{T} * ns - 0.14", "0.004 - dk"], [f"{T} * ns + 0.06", "0.004 - dk"], [f"{T} * ns + 0.06", "0.02 - dk + dk / (ns + 1)"], [-0.02, -0.02]], ["ex", "dk", "zo + 0.03"], "panel", MID, count=4, let=ex, turn=[0, -90, 0]), rod(0.02, [["ex", "dk * 0.5 + 0.05", half], ["ex", "dk * 0.5 + dk / (ns + 1) * 0.5 + 0.98", half]], [0, 0, 0], "arms", NEAR, count=4, let=ex)]
    out += [rod(0.022, [["ex", f"dk + {y}", "zo - 0.02"], ["ex", f"dk / (ns + 1) + {y}", end], ["ex", low, f"{end} + 0.05"]], [0, 0, 0], "arms", MID, count=4, let=ex) for y, low in ((0.52, "dk / (ns + 1) + 0.22"), (0.98, 0.03))]
    # floodlights on the posts, each within a ring of bulbs
    mast = dict(count=2, let=dict(mx="(j - 0.5) * lb * 1.5"))
    out += [box(0.07, 2.1, 0.07, ["mx", "dk + 0.2", "zo - 0.24"], "arms", MID, hide="top bottom", **mast), box(0.34, 0.26, 0.16, ["mx", "dk + 2.3", "zo - 0.3"], "graphite", MID, turn=[24, 180, 0], **mast), box(0.28, 0.2, 0.012, ["mx", "dk + 2.29", "zo - 0.388"], "bulb_warm", NEAR, turn=[24, 180, 0], when="lit", **mast),
            prism(0.05, ngon(0.34, 12), ["mx", "dk + 1.86", "zo - 0.18"], "shield_a", NEAR, holes=[ngon(0.18, 12)], **mast), strip(0.12, 0.12, ["(floor(j / 6) - 0.5) * lb * 1.5 + 0.26 * cos(j * 60)", "dk + 1.8 + 0.26 * sin(j * 60)", "zo - 0.135"], "bulbs_warm", NEAR, count=12, turn=[0, 0, "j * 60"])]
    # over the foot of the front stairs, which is the way in and which the way out
    front = [box(0.07, 2.42, 0.07, ["(j % 2 == 0 ? -1 : 1) * (ld - 1.3) + (j < 2 ? -1 : 1) * 0.6", 0, f"{end} + 0.05"], "arms", MID, count=4), box(1.34, 0.4, 0.06, [f"{end_} * (ld - 1.3)", 2.4, f"{end} + 0.05"], "letters", MID, count=2), strip(1.32, 0.12, [f"{end_} * (ld - 1.3)", 2.8, f"{end} + 0.066"], "bulbs_warm", MID, count=2)]
    glyph = {**S, "N": (0.68, [[[0, 0], [0, 1]], [[0, 1], [0.68, 0]], [[0.68, 0], [0.68, 1]]])}
    for text, s in (("ENTER", 1), ("EXIT", -1)):
        cap, x = 0.22, -wide_of(text) / 2
        for c in text:
            front += [rod(0.018, [[round((x + a) * cap, 4), round(b * cap, 4), 0] for a, b in stroke], [f"{s} * (ld - 1.3)", 2.49, f"{end} + 0.085"], "enamel_cream") for stroke in glyph[c][1]]
            x += S[c][0] + 0.3
    out = sided(out) + surf + sided(front, 1)
    leaf = dict(count=2, let=dict(eg="(j == 0 ? 1 : -1)", ex="0 - eg * (ld - 0.79)"))  # hung on the side of the deck's end
    out += [{**p, "moves": "gate"} for p in sided([box(0.86, 0.62, 0.025, ["ex + eg * 0.51", "dk + 0.24", "zo - 0.1"], "panel", MID, **leaf), rod(0.02, [["ex + eg * 0.05", 0.12, 0], ["ex + eg * 0.98", 0.12, 0], ["ex + eg * 0.98", 1.0, 0], ["ex + eg * 0.05", 1.0, 0], ["ex + eg * 0.05", 0.12, 0]], [0, "dk", "zo - 0.1"], "arms", MID, **leaf)])]
    side = "(i < 2 ? 1 : -1)"
    return out, dict(id="gate", name=two("Portões", "Gates"), kind="hinge", each=4, axis=[0, 1, 0], at=[f"{side} * (i % 2 == 0 ? -1 : 1) * (ld - 0.79)", 0, f"{side} * (zo - 0.1)"], open="(i % 2 == 0 ? 1 : -1) * 88", seconds=1.4)


def drive():
    """Under the ship, between the decks: three tyres on their shafts that rub on the keel, motors, and the frame they stand on."""
    place = lambda c: (f"(rk + 0.36) * sin(({c} - 1) / rk * 57.29578)", f"(ya - (rk + 0.36) * cos(({c} - 1) / rk * 57.29578))")
    cx, cy = place("k")
    one, round_, frame_ = dict(count=3, let=dict(k="i")), dict(turn=[90, 0, 0]), dict(count=6, let=dict(k="i % 3"))
    out = [lathe([[0.16, -0.12], [0.355, -0.12], [0.355, 0.12], [0.16, 0.12]], [cx, cy, 0], "rubber", NEAR, moves="tyre", **one, **round_), prism(0.22, ngon(0.18, 10), [cx, cy, 0], "gild", NEAR, moves="tyre", **one), cyl(0.035, "2 * zi - 0.3", [cx, f"{cy} - zi + 0.15", 0], "steel_brushed", NEAR, **one, **round_),
           bar(0.06, [["0.2 - ld", 0.12, "(i == 0 ? -1 : 1) * 0.6"], ["ld - 0.2", 0.12, "(i == 0 ? -1 : 1) * 0.6"]], [0, 0, 0], "metal", MID, count=2), box(0.16, f"max({cy} - 0.18, 0.02)", 0.12, [cx, 0.18, "(i < 3 ? -1 : 1) * 0.6"], "metal", NEAR, **frame_), box(0.12, 0.06, "2 * zi", ["(i / 4 - 0.5) * 2 * (ld - 0.4)", 0, 0], "galvanised", NEAR, count=5),
           prism(0.4, ngon(0.15, 12), [cx, cy, -0.98], "machine_green", NEAR, **one), box(0.2, 0.24, 0.12, [cx, f"{cy} - 0.12", -0.73], "machine_green", NEAR, round=0.02, **one)]
    return out, dict(id="tyre", **{"with": "swing"}, name=two("Pneus de tração", "Drive tyres"), kind="hinge", loop=True, sway=True, each=3, axis=[0, 0, 1], at=[*place("i"), 0], open="0 - ang * rk / 0.36", seconds="beat")


# ------------------------------------------------------------------ booth and fence
def booth():
    """The operator's booth on the front deck's edge, a small longhouse: planked walls, glass all round, a steep roof with crossed boards at its gables."""
    x, z = "bx", "(zo + 0.7)"
    B = lambda w, h, d, dx, dy, dz, m, lv=MID, **k: box(w, h, d, [plus(x, dx), plus("dk", dy), plus(z, dz)], m, lv, **k)
    either = "(i == 0 ? -1 : 1)"
    out = [box(1.8, "dk - 0.02", 1.5, [x, 0, z], "panel", ALL, hide="bottom", round=0.01), B(1.84, 0.06, 1.54, 0, -0.03, 0, "gild", NEAR), B(1.7, 0.9, 0.06, 0, 0.03, 0.68, "hull", MID, round=0.006, grain="x"), B(0.06, 0.9, 1.3, f"{either} * 0.82", 0.03, 0, "hull", MID, count=2, hide="front back", grain="z"), B(1.6, 0.012, 0.07, 0, "0.21 + 0.18 * i", 0.68, "shadow_gap", NEAR, count=4),
           B(0.1, 2.05, 0.1, "(i % 2 == 0 ? -1 : 1) * 0.8", 0.03, "(i < 2 ? 1 : -1) * 0.66", "gild", MID, count=4, hide="top bottom"), B(1.52, 1.1, 0.012, 0, 0.95, 0.68, "glass", MID), B(0.012, 1.1, 1.22, f"{either} * 0.82", 0.95, 0, "glass", MID, count=2), B(1.6, 0.06, 0.4, 0, 0.88, 0.42, "painted_white", NEAR, round=0.004), B(1.9, 0.1, 1.6, 0, 2.05, 0, "gild", MID, round=0.01), B(0.8, 0.1, 0.3, 0, 0.94, 0.4, "graphite", NEAR, taper=0.8),
           box(0.05, 0.03, 0.05, [plus(x, "0.18 * i - 0.27"), plus("dk", 1.04), plus(z, 0.4)], ["signal_green", "signal_amber", "signal_red", "neon_blue"], NEAR, count=4, pick="i"), B(0.34, 0.05, 0.34, 0, 0.62, -0.1, "plastic_black", NEAR, round=0.01), cyl(0.03, 0.59, [x, plus("dk", 0.03), plus(z, -0.1)], "steel", NEAR),
           prism(1.7, [[-0.98, -0.06], [0, 0.94], [0.98, -0.06], [1.05, 0], [0, 1.1], [-1.05, 0]], [x, "dk + 2.17", z], "roof", MID), prism(1.44, [[-0.9, 0], [0.9, 0], [0, 0.9]], [x, "dk + 2.14", z], "hull", MID), prism(1.8, [[-1.0, 0], [1.0, 0], [0, 1.05]], [x, "dk + 2.14", z], "roof", FAR), B(1.74, 1.95, 1.36, 0, 0.03, 0, "hull", FAR, hide="bottom top")]
    board = [[-1.12, -0.1], [-1.02, -0.16], [0.1, 1.02], [0.24, 1.22], [0.26, 1.4], [0.14, 1.5], [0.02, 1.42], [0.06, 1.33], [0.14, 1.38], [0.15, 1.3], [0.02, 1.1]]
    for s, pts in ((1, board), (-1, [[-a, b] for a, b in board[::-1]])):  # boards that cross over the ridge, each ending in a curl
        out += [prism(0.04, pts, [x, "dk + 2.17", plus(z, front * (0.875 + 0.022 * s))], "gild", MID, round=0.006) for front in (1, -1)]
    return out + [strip(1.68, 0.12, [x, "dk + 2.04", plus(z, 0.81)], "bulbs_warm", MID), *round_shield(x, "dk + 2.47", plus(z, 0.735), 1, 0.27, pick="0")]


def fence():
    """Crowd barriers round everything the ship passes over: a tube frame with its bars in one bent rod; openings at every stair."""
    out, many_ = [], 10
    for many, wide, x, z, yaw in (("2 * nz", "(fd * 2 / nz - 0.06)", "(floor(i / nz) == 0 ? -1 : 1) * fw", "(i % nz + 0.5) * 2 * fd / nz - fd", "floor(i / nz) == 0 ? 90 : -90"), ("4 * nx", "((fw - gx) / nx - 0.06)", "(i % 2 == 0 ? -1 : 1) * (gx + (floor(i / 4) + 0.5) * (fw - gx) / nx)", "(i % 4 < 2 ? 1 : -1) * fd", "i % 4 < 2 ? 180 : 0"), ("2 * nm", "(2 * gi / nm - 0.06)", "(floor(i / 2) + 0.5) * 2 * gi / nm - gi", "(i % 2 == 0 ? 1 : -1) * fd", "i % 2 == 0 ? 180 : 0")):
        k = dict(count=many, turn=[0, yaw, 0], let=dict(px=x, pz=z))
        frame_ = [[f"{wide} * {s}", y, z] for s, y, z in ((-0.5, 0.02, 0.3), (-0.5, 0.02, 0), (-0.5, 1.02, 0), (-0.46, 1.1, 0), (0.46, 1.1, 0), (0.5, 1.02, 0), (0.5, 0.2, 0), (-0.5, 0.2, 0))]
        bars_ = [[f"{wide} * {(q // 2) * 0.99 / many_ - 0.5 + 0.99 / many_:.4f}", 0.02 if q == 2 * many_ - 1 else 0.2 if q % 4 in (0, 3) else 1.09, 0] for q in range(2 * many_)]
        out += [rod(0.022, frame_, ["px", 0, "pz"], "galvanised", MID, sides_=3, **k), rod(0.009, bars_, ["px", 0, "pz"], "galvanised", NEAR, sides_=3, **k)]
    out += [box(0.03, 0.05, "2 * fd", ["(i == 0 ? -1 : 1) * fw", 1.06, 0], "galvanised", FAR, count=2), box("fw - gx", 0.05, 0.03, ["(i % 2 == 0 ? -1 : 1) * (fw + gx) / 2", 1.06, "(i < 2 ? -1 : 1) * fd"], "galvanised", FAR, count=4)]
    return out


# ------------------------------------------------------------------ the whole
FIXED = dict(gild="sign_gold", horn="ivory", shield_b="enamel_night", trim="enamel_red", deckwood="oak", pad="leather_white", board="enamel_cream", letters="enamel_night", sea_light="enamel_turquoise", roof="roof_shingle", plate="galvanised", seam="walnut_warm")  # the colours that are no parameter, under their working names
SUMS = dict(mn="rows > 4 ? 2 : 3", ya="h - 2.02", rk="ya - 0.86", rf=f"rk - {FLOOR}", nr=f"min(rows, floor((0.52 * rf - {GAP}) / {PITCH}))", hb="ab * 0.23 + 0.14", te=f"({GAP} + nr * {PITCH} + {END}) / rf * 57.29578", se="sin(te)", ce="cos(te)", th="te - 0.16 / rf * 57.29578", to="te + 0.85 / rf * 57.29578",
            fl="ya - rf", dk="fl - 0.14", fw="max(w / 2 - 0.1, rk + 0.55)", fd="d / 2 - 0.05", zi="hb + 0.38", zo="d / 2 - 2.5", ld=f"rf * sin(({GAP} + nr * {PITCH}) / rf * 57.29578) + 0.7", zt="1.05", zf="max(0.279 * ya, zt + (hb - 0.3) / 0.62)", lx="max(0.57 * ya, (ld + 0.4) * ya / (ya - 2.5))", be="atan2(zf - zt, ya - 0.45)", sb="sin(be)", cb="cos(be)", leg_v="(ya - 0.45) / cb - 0.3", leg_a="atan2(lx - 0.34, leg_v)", leg_l="leg_v / cos(leg_a)", board_l="leg_l - 2.6", ladder_l="leg_l - 4.2", zn="min(12, floor((board_l - 0.2) / 0.54))", zz="(board_l - 0.2) / zn",
            ns="round(dk / 0.17) - 1", lb="ld - 1.95", nb="2 * round(lb / 1.7)", bx="0 - lb * 0.42", nw="min(7, round(ld / 0.62))", gx="ld - 0.55", gi="ld - 2.05", nz="round(d / 2.6)", nx="max(1, round((fw - gx) / 2.6))", nm="round(gi / 1.4)", beat="2 * pi * sqrt(rk / 9.81) * 1.12")


def ship():
    (laps, locking), (deck_, opening), (tyres, turning) = bars(), decks(), drive()
    row, side = ROW("floor(i / (2 * ab))"), "(floor(i / ab) % 2 == 0 ? 1 : -1)"
    parts = flat_list([hull(), ends(), benches(), laps, inside(), hangers(), frames(), sail(), emblem(), deck_, tyres, booth(), fence()])
    swap = lambda m: [swap(q) for q in m] if isinstance(m, list) else FIXED.get(m, m)
    return recipe("viking_ship", "Viking ship", M + "ships of 40 seats take up 24.5 x 11 m and are 13.5 m high at rest (8 rows of 5, up to 70 degrees); those of 72 seats, 29.5 x 12 m; the largest are about 20 m high; they swing 65 to 75 degrees to each side", ["fw * 2 + 0.2", "h", "d"],
        [length("w", "Comprimento da área cercada", "Length of the fenced ground", 24.6, 19, 34, "x"), length("h", "Altura", "Height", 13.5, 11, 18, "y"), length("d", "Largura da área cercada", "Width of the fenced ground", 13, 12.4, 17, "z"), count("rows", "Fileiras em cada metade", "Rows in each half", 4, 3, 6), count("ab", "Lugares por fileira", "Seats in a row", 5, 4, 6), angle("ang", "Balanço para cada lado", "Swing to each side", 70, 55, 75), switch("lit", "Luzes", "Lights", True),
         stuff("hull", "Casco", "Hull", "teak", "wood paint"), PAINT("metal", "Estrutura", "Frames", "enamel_blue"), PAINT("arms", "Braços e corrimãos", "Hangers and rails", "enamel_yellow"), PAINT("seat", "Bancos", "Benches", "enamel_red"), PAINT("beast", "Dragão", "Dragon", "enamel_green"), PAINT("panel", "Painéis", "Panels", "lacquer_blue"), PAINT("shield_a", "Escudos e vela", "Shields and sail", "enamel_red")],
        [{**p, "material": swap(p["material"])} for p in parts], SUMS, over=0.12, clear=dict(front=2),
        moving=[dict(id="swing", name=two("Balançar", "Swing"), kind="hinge", axis=[0, 0, 1], at=[0, "ya", 0], open="ang", seconds="beat", loop=True, sway=True), locking, turning, opening],
        lights=[dict(at=["(i % 2 == 0 ? -1 : 1) * 3.2", "dk + 2.2", "(i < 2 ? 1 : -1) * (zo - 0.6)"], count=4, lumens=3200, kelvin=3000, when="lit"), dict(at=[0, "ya * 0.52", "(i == 0 ? 1 : -1) * (zt + ya * 0.17 + 1.5)"], count=2, lumens=3500, kelvin=3000, when="lit"), dict(at=[0, "ya - 3.4", 0], moves="swing", lumens=4200, kelvin=2900, when="lit")],
        anchors=[anchor("ride", "sit", [f"{side} * ((rf - 0.48) * sin{row} - 0.1 * cos{row})", f"ya - (rf - 0.48) * cos{row} - 0.1 * sin{row}", "(i % ab - (ab - 1) / 2) * (2 * hb - 0.16) / ab"], f"{side} > 0 ? 270 : 90", count="2 * nr * ab"), anchor("way_in", "stand", ["ld - 1.3", "dk", "zo - 0.5"], 180), anchor("operator", "hand", ["bx", "dk + 1.0", "zo + 0.7"], 180)],
        facts=[fact("seats", "Lugares", "Seats", "2 * nr * ab"), fact("swing", "Balanço para cada lado", "Swing to each side", "ang", "deg"), fact("height", "Altura parado", "Height at rest", "h", "m")])


if __name__ == "__main__":
    save(ship())
