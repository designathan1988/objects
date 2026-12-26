"""What the public places share: things set round the middle of a hall (`fan`), outlines carried round it (`sweep`), true curves, words in relief.
It writes no object. Used by public_*.py."""
from parts import *
from facade import S as LETTERS, wide_of

M = "Usual sizes: "
R4 = lambda x: round(x, 4)
co, si = (lambda a: R4(math.cos(math.radians(a)))), (lambda a: R4(math.sin(math.radians(a))))
times = lambda r, c: R4(r * c) if not isinstance(r, str) else f"({r}) * {c}"
FACE = "back left right top bottom"
W = lambda d, lo, hi, pt="Largura", en="Width", **k: length("w", pt, en, d, lo, hi, "x", **k)
H = lambda d, lo, hi, pt="Altura", en="Height", **k: length("h", pt, en, d, lo, hi, "y", **k)
D = lambda d, lo, hi, pt="Profundidade", en="Depth", **k: length("d", pt, en, d, lo, hi, "z", **k)
WOOD = lambda d, pt="Madeira", en="Wood", id="wood", when=None: stuff(id, pt, en, d, "wood paint", when)
def rod(r, path, m, at=(0, 0, 0), lv=MID, sides=4, **k):
    """A bar along a path, with few sides."""
    big, first = (1.414, 45) if sides == 4 else (1, 0)
    return part("tube", m, lv, at, points=[[times(r, R4(big * co(first + q * 360 / sides))), times(r, R4(big * si(first + q * 360 / sides)))] for q in range(sides)], path=path, **k)


moves_ = lambda id, parts: [{**p, "moves": id} for p in flat_list(parts)]
shifted_ = lambda dx, dy, dz, parts: [{**p, "at": [v(p["at"][0], dx), v(p["at"][1], dy), v(p["at"][2], dz)]} for p in flat_list(parts)]
round_ = lambda n, r: [[times(r, co(q * 360 / n)), times(r, si(q * 360 / n))] for q in range(n)]


def fan(many, r, phi, parts, y="0", zc="zc", inward=True, **own):
    """Parts drawn about a point of their own (x to the right, z to the middle of the round) and set at `many` places k round (0, zc): `phi`, the angle from the
    back (-z) towards +x, and `r` may use k and what `own` adds; j tells the copies of one part."""
    out = []
    for p in flat_list(parts):
        q, m = dict(p), p.get("count", 1)
        x, h, z = p["at"]
        tx, ty, tz = p.get("turn", [0, 0, 0])
        assert tz in (0, "0"), "a part that rolls about z cannot be set round a circle"
        s = "" if inward else "-"
        far = v(f"{r}", f"-1 * ({z})" if inward else z) if z not in (0, "0") else f"({r})"
        side = f"({x})" if inward else f"(-1 * ({x}))"
        q["at"] = [f"({far}) * sf" + (f" + {side} * cf" if x not in (0, "0") else ""), v(y, h), f"{zc} - ({far}) * cf" + (f" + {side} * sf" if x not in (0, "0") else "")]
        yaw = "0 - f_" if inward else "180 - f_"
        q["turn"] = [tx, v(yaw, ty) if ty not in (0, "0") else yaw, 0]
        q["let"] = lets(**(dict(k="i") if m == 1 else dict(k=f"floor(i / max(1, {m}))", j=f"i % max(1, {m})")), **own, f_=phi, sf="sin(f_)", cf="cos(f_)") + p.get("let", [])
        q["count"] = many if m == 1 else f"({many}) * ({m})"
        out.append(q)
    return out


sweep = lambda points, m, lv=MID, y="0", T="arc", zc="zc", mid=90, **k: lathe(points, [0, y, zc], m, lv, sweep=T, turn=[0, f"{mid} - ({T}) / 2", 0], **k)  # an outline (distance from the middle, height) carried round the back
closed = lambda *pts: [list(q) for q in pts] + [list(pts[0])]
band_ = lambda a, b, y0, y1: closed([b, y0], [b, y1], [a, y1], [a, y0])  # from a to b away from the middle, y0 to y1 high
pole = lambda r, h, at, m, lv=NEAR, n=8, **k: prism(h, round_(n, r), [at[0], v(at[1], f"({h}) / 2"), at[2]], m, lv, turn=[-90, 0, 0], **k)
disc_z = lambda r, h, at, m, lv=NEAR, n=16, **k: prism(h, round_(n, r), at, m, lv, **k)  # one that stands and looks to the front
disc = lambda r, h, at, m, lv=NEAR, n=16, **k: pole(r, h, at, m, lv, n, **k)
arch_ = lambda half, foot, rise, n=8: [[f"({half}) * {co(180 * q / n)}", f"({foot}) + ({rise}) * {si(180 * q / n)}"] for q in range(n + 1)]  # from +half over to -half


def strokes(text, cap, at, m, r=0.08, lv=NEAR, gap=0.3, sides=3, **k):
    """A word in raised strokes on a face that looks to +z, its middle at `at`."""
    out, x = [], -(wide_of(text.replace(" ", "")) + 0.5 * text.count(" ")) / 2
    for c in text:
        if c == " ":
            x += 0.5
            continue
        out += [rod(cap * r, [[R4(cap * (x + a)), R4(cap * b), 0] for a, b in line], m, at, lv, sides, **k) for line in LETTERS[c][1]]
        x += LETTERS[c][0] + gap
    return out


# ------------------------------------------------------------------ true curves
def curved(points, fine=7):
    """An outline of plain points (x, y) or (x, y, radius): each corner with a radius becomes an arc of `fine` steps. Comes back anticlockwise."""
    out, n = [], len(points)
    for q, p in enumerate(points):
        x, y, *rad = p
        if not rad or not rad[0]:
            out.append((x, y))
            continue
        a, b = points[q - 1], points[(q + 1) % n]
        da, db = math.dist(a[:2], (x, y)), math.dist(b[:2], (x, y))
        ua, ub = ((a[0] - x) / da, (a[1] - y) / da), ((b[0] - x) / db, (b[1] - y) / db)
        half = math.acos(max(-1, min(1, ua[0] * ub[0] + ua[1] * ub[1]))) / 2
        r = min(rad[0], math.tan(half) * min(da, db) * 0.499)
        reach, mid = r / math.tan(half), r / math.sin(half)
        ux, uy = ua[0] + ub[0], ua[1] + ub[1]
        k = mid / math.hypot(ux, uy)
        cx, cy = x + ux * k, y + uy * k
        a0, a1 = math.atan2(y + ua[1] * reach - cy, x + ua[0] * reach - cx), math.atan2(y + ub[1] * reach - cy, x + ub[0] * reach - cx)
        turn = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        out += [(cx + r * math.cos(a0 + turn * s / fine), cy + r * math.sin(a0 + turn * s / fine)) for s in range(fine + 1)]
    return acw_(out)


acw_ = lambda pts: [[R4(q[0]), R4(q[1])] for q in (pts if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, list(pts[1:]) + [pts[0]])) > 0 else list(pts)[::-1])]
ring_ = lambda r, n=40, cx=0.0, cy=0.0: [[R4(cx + r * math.cos(2 * math.pi * q / n)), R4(cy + r * math.sin(2 * math.pi * q / n))] for q in range(n)]


def spline(points, steps=6, loop=False):
    """A soft line through its points (Catmull-Rom), in as many dimensions as they have."""
    n, out = len(points), []
    at = lambda q: points[q % n] if loop else points[max(0, min(n - 1, q))]
    for q in range(n if loop else n - 1):
        a, b, c, d = at(q - 1), at(q), at(q + 1), at(q + 2)
        for s in range(steps):
            t = s / steps
            out.append([R4(0.5 * (2 * w1 + (w2 - w0) * t + (2 * w0 - 5 * w1 + 4 * w2 - w3) * t * t + (3 * w1 - w0 - 3 * w2 + w3) * t ** 3)) for w0, w1, w2, w3 in zip(a, b, c, d)])
    return out if loop else out + [[R4(w) for w in points[-1]]]


def ribbon(path, thick):
    """The outline of a thin strip that follows a flat path: a film, a belt."""
    left, right = [], []
    for q, p in enumerate(path):
        a, b = path[max(q - 1, 0)], path[min(q + 1, len(path) - 1)]
        l = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        nx, ny = -(b[1] - a[1]) / l * thick / 2, (b[0] - a[0]) / l * thick / 2
        left.append((p[0] + nx, p[1] + ny))
        right.append((p[0] - nx, p[1] - ny))
    r5 = lambda pts: [[round(x, 5), round(y, 5)] for x, y in pts]
    out = left + right[::-1]
    return r5(out if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(out, out[1:] + out[:1])) > 0 else out[::-1])


less_ = lambda y, by: R4(y - by) if not isinstance(y, str) else f"{y} - {R4(by)}"
along_z = lambda r, long, x, y, z, m, lv=NEAR, top=None, **k: cyl(r, long, [x, less_(y, long / 2), z], m, lv, top=top, turn=[90, 0, 0], **k)  # a round bar whose middle is (x, y, z); its foot looks back
along_x = lambda r, long, x, y, z, m, lv=NEAR, top=None, **k: cyl(r, long, [x, less_(y, long / 2), z], m, lv, top=top, turn=[0, 0, -90], **k)  # its foot looks to the left
turned_x = lambda points, x, y, z, m, lv=NEAR, **k: lathe(points, [x, y, z], m, lv, turn=[0, 0, -90], **k)  # an outline (radius, how far to the right) turned about a line that runs to the right
turned_z = lambda points, x, y, z, m, lv=NEAR, **k: lathe(points, [x, y, z], m, lv, turn=[90, 0, 0], **k)  # the same towards the front


def tipped(parts, deg, y0=0.0, z0=0.0):
    """Parts told in plain numbers, tipped about a line that runs along x through (y0, z0): a positive `deg` brings their top forward."""
    c, s, out = math.cos(math.radians(deg)), math.sin(math.radians(deg)), []
    for p in flat_list(parts):
        x, y, z = p["at"]
        half = p["size"][1] / 2 if p["shape"] in ("box", "cyl", "puff") else 0
        a, b = y + half - y0, z - z0
        t = p.get("turn", [0, 0, 0])
        out.append({**p, "at": [x, R4(y0 + a * c - b * s - half), R4(z0 + a * s + b * c)], "turn": [t[0] + deg, *t[1:]]})
    return out


scallop_ = lambda r, deep, lobes, n=6: [[R4((r + deep * math.cos(2 * math.pi * q / n)) * math.cos(2 * math.pi * q / (n * lobes))), R4((r + deep * math.cos(2 * math.pi * q / n)) * math.sin(2 * math.pi * q / (n * lobes)))] for q in range(n * lobes)]
round_box = lambda x0, x1, y0, y1, r=0.012, fine=4: curved([(x0, y0, r), (x1, y0, r), (x1, y1, r), (x0, y1, r)], fine)
turn_ = lambda cx, cy, r, a, b, n=8: [(cx + r * co(a + (b - a) * q / n), cy + r * si(a + (b - a) * q / n)) for q in range(n + 1)]  # points of an arc


def shifted_num(dx, dy, dz, parts):
    """Parts told in plain numbers, moved."""
    return [{**p, "at": [R4(p["at"][0] + dx), R4(p["at"][1] + dy), R4(p["at"][2] + dz)]} for p in flat_list(parts)]


# ------------------------------------------------------------------ a thing told upright in plain numbers, then turned as a whole
def about(axis, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return [[1, 0, 0], [0, c, -s], [0, s, c]] if axis == 0 else [[c, 0, s], [0, 1, 0], [-s, 0, c]] if axis == 1 else [[c, -s, 0], [s, c, 0], [0, 0, 1]]


after_ = lambda a, b: [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]  # first b, then a
moved_by = lambda m, q: [sum(m[i][k] * q[k] for k in range(3)) for i in range(3)]


def towards(d, spin=0.0):
    """The turn that brings the y axis to the direction `d`, after `spin` degrees about itself."""
    x, y, z = (q / math.sqrt(sum(w * w for w in d)) for q in d)
    return after_(about(1, math.degrees(math.atan2(x, z))), after_(about(0, math.degrees(math.acos(max(-1, min(1, y))))), about(1, spin)))


def posed(parts, m, at=(0, 0, 0), **own):
    """Parts told in plain numbers, turned by `m` about the origin and set down at `at`, whose three may be formulas."""
    out = []
    for p in flat_list(parts):
        a, b, g = p.get("turn", [0, 0, 0])
        t = after_(m, after_(about(2, g), after_(about(1, b), about(0, a))))
        half = p["size"][1] / 2 if p["shape"] in ("box", "cyl", "puff") else 0
        x, y, z = moved_by(m, [p["at"][0], p["at"][1] + half, p["at"][2]])
        put = lambda base, q: R4(base + q) if not isinstance(base, str) else base if abs(q) < 1e-9 else f"{base} + {R4(q)}"
        y_ = math.asin(max(-1, min(1, -t[2][0])))
        turn = [math.degrees(math.atan2(t[2][1], t[2][2])), math.degrees(y_), math.degrees(math.atan2(t[1][0], t[0][0]))] if abs(t[2][0]) < 0.99999 else [math.degrees(math.atan2(-t[1][2], t[1][1])), math.degrees(y_), 0]
        out.append({**p, "at": [put(at[0], x), put(at[1], y - half), put(at[2], z)], "turn": [R4(q) for q in turn], **own})
    return out


def scaled(parts, k):
    """Parts told in plain numbers, all their measures times `k`."""
    times_ = lambda q: R4(q * k) if not isinstance(q, (list, tuple)) else [times_(w) for w in q]
    out = []
    for p in flat_list(parts):
        q = {**p, **{a: times_(p[a]) for a in ("at", "size", "path", "radius", "thick", "holes", "round") if a in p}}
        if "points" in p:
            q["points"] = [[*times_(w[:3]), *w[3:]] for w in p["points"]] if p["shape"] == "skin" else times_(p["points"])
        out.append(q)
    return out


# ------------------------------------------------------------------ outlines of the violin family (public_pit.py, make_pit_textures.py)
# half an outline in lengths of the body, from the foot to the neck: lower bout, waist, upper bout; where two of them meet is a sharp corner
CELLO_LINE = [[(0, 0), (0.11, 0.003), (0.2, 0.032), (0.262, 0.095), (0.29, 0.185), (0.285, 0.262), (0.27, 0.315), (0.276, 0.345)], [(0.276, 0.345), (0.222, 0.364), (0.18, 0.41), (0.163, 0.465), (0.165, 0.522), (0.187, 0.57), (0.23, 0.602)], [(0.23, 0.602), (0.222, 0.624), (0.229, 0.68), (0.23, 0.76), (0.216, 0.845), (0.18, 0.915), (0.125, 0.962), (0.065, 0.985), (0.03, 1.0)]]
BASS_LINE = [[(0, 0), (0.12, 0.003), (0.215, 0.03), (0.278, 0.09), (0.304, 0.175), (0.298, 0.25), (0.281, 0.308), (0.288, 0.343)], [(0.288, 0.343), (0.236, 0.361), (0.197, 0.404), (0.18, 0.46), (0.183, 0.515), (0.205, 0.561), (0.246, 0.592)], [(0.246, 0.592), (0.236, 0.614), (0.238, 0.66), (0.236, 0.71), (0.221, 0.765), (0.19, 0.82), (0.146, 0.875), (0.098, 0.92), (0.06, 0.96), (0.038, 1.0)]]


def half_width(curves, y):
    pts = [q for c in curves for q in spline(c, 6)]
    for a, b in zip(pts, pts[1:]):
        if a[1] <= y <= b[1] and b[1] > a[1]:
            return a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1])
    return pts[-1][0] if y > 0.5 else 0.05
