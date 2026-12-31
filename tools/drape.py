"""Cloth that hangs as cloth does: old clothes are cut from their pattern, sewn, laid over a cross of poles and straw, and left to fall until they rest. What comes out is a body like a scan (sheets/work/sculpt/<name>/model.glb, which git does not keep), and tools/sculpt.py measures it like one.
Usage: python3 tools/drape.py [steps | washing | wardrobe]        needs numpy, scipy and trimesh, only to measure"""
import json, math, os, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FINE = 0.0125  # from thread to thread of the net, in metres


def garment(inside, left_open, box, puffed):
    """Two sheets of one pattern, `inside`(u, v), sewn along its edge but where `left_open`(u, v) says. Returns corners, triangles and the pattern's own places."""
    (u0, u1), (v0, v1) = box
    us, vs = np.arange(u0, u1 + FINE / 2, FINE), np.arange(v0, v1 + FINE / 2, FINE)
    U, V = np.meshgrid(us, vs)
    in_ = inside(U, V)
    edge = in_ & ~(np.roll(in_, 1, 0) & np.roll(in_, -1, 0) & np.roll(in_, 1, 1) & np.roll(in_, -1, 1))
    sewn = edge & ~left_open(U, V)
    n = in_.sum()
    front = np.full(in_.shape, -1); front[in_] = np.arange(n)
    back = front.copy(); own = in_ & ~sewn; back[own] = n + np.arange(own.sum())
    p = np.concatenate([np.stack([U[in_], V[in_], np.where(sewn[in_], 0, puffed)], -1), np.stack([U[own], V[own], np.full(own.sum(), -puffed)], -1)])
    f = []
    for g, turn in ((front, 1), (back, -1)):
        a, b, c, d = g[:-1, :-1], g[:-1, 1:], g[1:, 1:], g[1:, :-1]
        ok = (a >= 0) & (b >= 0) & (c >= 0) & (d >= 0)
        for t in ((a, b, c), (a, c, d)):
            f.append(np.stack([q[ok] for q in t], -1)[:, ::turn])
    pairs = []
    for g in (front, back):
        for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1), (0, 2), (2, 0)):
            a = g[:g.shape[0] - dy, max(0, -dx):g.shape[1] - max(0, dx)]; b = g[dy:, max(0, dx):g.shape[1] + min(0, dx)]
            ok = (a >= 0) & (b >= 0)
            pairs.append(np.c_[a[ok], b[ok], np.full(ok.sum(), math.hypot(dx, dy) * FINE), np.full(ok.sum(), 0.12 if max(abs(dx), dy) == 2 else 1.0)])
    e = np.concatenate(pairs); k = np.sort(e[:, :2].astype(int), 1); _, one = np.unique(k, axis=0, return_index=True)
    return p, np.concatenate(f), e[one]


def fall(p, e, stuffing, held=None, steps=420, rounds=26, slip=0.30, weight=3.2):
    """The cloth falls: every thread keeps its length, nothing enters the `stuffing` [(a, b, ra, rb, flat)], rods from a to b as thick as ra and rb, flattened from front to back. `held`: corners that a cord holds, pulled together round its line."""
    x, old, h = p.copy(), p.copy(), 1 / 90
    i, j, rest, stiff = e[:, 0].astype(int), e[:, 1].astype(int), e[:, 2], e[:, 3]
    many = np.bincount(np.r_[i, j], minlength=len(p)).astype(float)
    rng = np.random.default_rng(4)
    for s in range(steps):
        v = (x - old) * 0.97; old = x.copy()
        x = x + v; x[:, 1] -= weight * h * h
        if s < 60:
            x += rng.normal(size=x.shape) * 0.0006  # so that it does not fall into flat halves
        for r in range(rounds):
            d = x[j] - x[i]; l = np.linalg.norm(d, axis=1) + 1e-9
            c = (0.5 * stiff * (l - rest) / l)[:, None] * d
            g = np.zeros_like(x)
            for k in range(3):
                g[:, k] = np.bincount(i, c[:, k], len(x)) - np.bincount(j, c[:, k], len(x))
            x += g / many[:, None] * 3.2
            for a, b, ra, rb, flat in stuffing:
                a, b = np.array(a, float), np.array(b, float); ab = b - a
                t = np.clip(((x - a) @ ab) / max(ab @ ab, 1e-9), 0, 1); o = x - (a + t[:, None] * ab); o[:, 2] /= flat
                l = np.linalg.norm(o, axis=1) + 1e-9; w = ra + (rb - ra) * t; hit = l < w
                if hit.any():
                    y = (a + t[:, None] * ab)[hit] + (o[hit] * (w[hit] / l[hit])[:, None]) * [1, 1, flat]
                    x[hit] = y
                    old[hit] += (x[hit] - old[hit]) * slip  # it clings to the straw
            for who, middle, along, wide, push in held or ():  # a cord round the line `along`: the cloth is drawn to it, and pushed so far along it that it bunches
                o = x[who] - middle; o -= np.outer(o @ along, along); l = np.linalg.norm(o, axis=1) + 1e-9
                x[who] -= o / l[:, None] * np.maximum(l - wide, 0)[:, None] * 0.6
                if push is not None:
                    goal = p[who] @ along + push * min(1, s / 120)
                    x[who] += np.outer(goal - x[who] @ along, along)
    return x


def scarecrow(steps):
    """A shirt on a cross pole and a stuffed body, tied at the waist; trousers on two stuffed legs; a sack tied over a ball of straw. One unit is one metre; the pole goes along x at y = 0."""
    up, out = np.array([0, 1.0, 0]), np.array([1.0, 0, 0])
    slope = lambda u: -0.10 * np.clip((np.abs(u) - 0.09) / 0.62, 0, 1)
    shirt = lambda u, v: ((np.abs(u) <= 0.33 + 0.10 * np.clip(-v - 0.35, 0, 1)) & (v <= slope(u) + 1e-6) & (v >= -0.88 - 0.03 * np.cos(u * 11)) | (np.abs(u) <= 0.76) & (v <= slope(u) + 1e-6) & (v >= slope(u) - 0.30 + 0.12 * np.abs(u))) & ~((np.abs(u) < 0.085) & (v > -0.055 + 0.055 * (np.abs(u) / 0.085) ** 2 * 0.9))
    s_open = lambda u, v: (np.abs(u) > 0.745) | (v < -0.835) & (np.abs(u) < 0.40) | (np.abs(u) < 0.095) & (v > -0.075)
    p, f, e = garment(shirt, s_open, ((-0.78, 0.78), (-0.94, 0.0)), 0.13)
    body = [((0, -0.065, 0), (-0.80, -0.185, 0), 0.058, 0.036, 1.0), ((0, -0.065, 0), (0.80, -0.185, 0), 0.058, 0.036, 1.0), ((0, -0.13, 0), (0, -0.46, 0), 0.150, 0.155, 0.72), ((-0.12, -0.10, 0), (0.12, -0.10, 0), 0.085, 0.085, 0.95), ((0, -0.46, 0), (0, -0.80, 0), 0.155, 0.130, 0.74)]
    waist = np.nonzero((np.abs(p[:, 1] + 0.68) < 0.016) & (np.abs(p[:, 0]) < 0.45))[0]
    cuffs = [np.nonzero(np.abs(k * p[:, 0] - 0.69) < 0.012)[0] for k in (1, -1)]
    line = lambda k: np.array([k * 0.80, -0.12, 0]) / math.hypot(0.80, 0.12)
    x = fall(p, e, body, [(waist, np.zeros(3), up, 0.122, 0.07), *[(c, np.array([0, -0.065, 0]), line(k), 0.044, -0.09) for c, k in zip(cuffs, (1, -1))]], steps)
    leg = lambda u, v: (np.abs(u) <= 0.27) & (v <= 0) & (v >= -0.27) | (np.abs(np.abs(u) - 0.150) <= 0.142) & (v < -0.2) & (v >= -0.96)
    l_open = lambda u, v: (v < -0.945) | (v > -0.012)
    q, g, h = garment(leg, l_open, ((-0.32, 0.32), (-0.98, 0.0)), 0.10)
    straw = [((0, 0.05, 0), (0, -0.16, 0), 0.120, 0.128, 0.74), ((-0.085, -0.16, 0), (-0.155, -0.86, 0.02), 0.080, 0.046, 1.0), ((0.085, -0.16, 0), (0.150, -0.86, -0.02), 0.080, 0.046, 1.0)]
    belt = np.nonzero(q[:, 1] > -0.03)[0]
    ankles = [np.nonzero((np.abs(q[:, 1] + 0.89) < 0.012) & (k * q[:, 0] > 0))[0] for k in (1, -1)]
    y = fall(q, h, straw, [(belt, np.zeros(3), up, 0.122, 0.0), *[(c, np.array([k * 0.153, 0, 0.0]), up, 0.052, 0.12) for c, k in zip(ankles, (1, -1))]], steps)
    y[:, 1] -= 0.62
    sack = lambda u, v: (np.abs(u) <= 0.215) & (v <= 0) & (v >= -0.50) & (np.abs(u) + 0.6 * np.maximum(v + 0.10, 0) <= 0.215)
    k, m, n = garment(sack, lambda u, v: v < -0.485, ((-0.24, 0.24), (-0.52, 0.0)), 0.09)
    tie = np.nonzero(np.abs(k[:, 1] + 0.375) < 0.012)[0]
    z = fall(k, n, [((0, -0.125, 0), (0, -0.205, 0.004), 0.118, 0.124, 0.98), ((0, -0.2, 0), (0, -0.6, 0), 0.040, 0.040, 1.0)], [(tie, np.zeros(3), up, 0.047, 0.05)], steps)
    z[:, 1] += 0.33
    return [(x, f), (y, g), (z, m)]


def hang(inside, box, sewn, pegs, wide=1.0, rods=(), steps=300, rounds=30, wind=0.0, seed=2):
    """A garment on a line: the two sheets of `inside`, sewn where `sewn`(u, v) says, held at the `pegs` [(u, v)] and drawn together from their own distance to `wide`; it falls into its own folds.
    `rods` [(a, b, radius)]: a hanger inside it, on which it rests."""
    p, f, e = garment(inside, lambda u, v: ~sewn(u, v), box, 0.012)
    rng = np.random.default_rng(seed); n = len(p)
    front = p[:, 2] >= 0; key = np.round(p[:, :2] / FINE).astype(int)
    where = {tuple(k): i for i, k in enumerate(key) if front[i]}
    round_ = [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]
    rim = {k: [q for a, b in round_ if (q := (k[0] + a, k[1] + b)) in where] for k in where}  # the edge came out in steps, as the net runs: it is cut along a smooth line
    rim = {k: q for k, q in rim.items() if len(q) < 8}
    place = {k: np.array(k, float) * FINE for k in where}
    for _ in range(6):
        place.update({k: 0.4 * place[k] + 0.6 * np.mean([place[q] for q in around if q in rim] or [place[k]], 0) for k, around in rim.items()})
    for _ in range(3):
        place.update({k: 0.5 * place[k] + 0.5 * np.mean([place[q] for q in ((k[0] + a, k[1] + b) for a, b in round_) if q in place], 0) for k in where if k not in rim and any((k[0] + a, k[1] + b) in rim for a, b in round_)})
    p[:, :2] = [place[tuple(k)] for k in key]
    e[:, 2] = np.linalg.norm(p[e[:, 0].astype(int), :2] - p[e[:, 1].astype(int), :2], axis=1).clip(FINE * 0.4)
    back = np.nonzero(~front)[0]; mate = np.array([where[tuple(key[i])] for i in back])
    held, goal = [], []
    for u, v in pegs:
        near = np.nonzero((np.abs(p[:, 0] - u) < 0.011) & (np.abs(p[:, 1] - v) < 0.03))[0]
        held.append(near); goal.append(p[near] * [0, 1, 0.3] + [u * wide / max(1e-9, max(q[0] for q in pegs) - min(q[0] for q in pegs)), 0, 0] + (p[near] - [u, 0, 0]) * [1, 0, 0])
    x = p.copy(); x[:, 2] += 0.006 * np.sin(p[:, 0] * 31 + seed) * (0.4 + np.abs(p[:, 1])) + 0.004 * np.sin(p[:, 0] * 13 + p[:, 1] * 5)
    old, h = x.copy(), 1 / 90
    i, j, rest, stiff = e[:, 0].astype(int), e[:, 1].astype(int), e[:, 2], e[:, 3]
    many = np.bincount(np.r_[i, j], minlength=n).astype(float)
    for s in range(steps):
        v = (x - old) * 0.97; old = x.copy(); x = x + v; x[:, 1] -= 1.1 * h * h
        x[:, 2] += wind * h * h * (0.6 + 0.4 * np.sin(p[:, 0] * 9 + s / 40))
        if s < 40:
            x += rng.normal(size=x.shape) * 0.0004
        pull = min(1, s / 90)
        for r in range(rounds):
            d = x[j] - x[i]; l = np.linalg.norm(d, axis=1) + 1e-9
            c = (0.5 * stiff * (l - rest) / l)[:, None] * d; g = np.zeros_like(x)
            for k in range(3):
                g[:, k] = np.bincount(i, c[:, k], n) - np.bincount(j, c[:, k], n)
            x += g / many[:, None] * 3.2
            gap = x[mate, 2] - x[back, 2] - 0.009; m = gap < 0  # one sheet never goes through the other
            x[mate[m], 2] -= gap[m] / 2; x[back[m], 2] += gap[m] / 2
            for a, b, wide_ in rods:
                a, b = np.array(a, float), np.array(b, float); ab = b - a; t = np.clip(((x - a) @ ab) / (ab @ ab), 0, 1); o = x - (a + t[:, None] * ab); l = np.linalg.norm(o, axis=1) + 1e-9; hit = l < wide_
                if hit.any():
                    x[hit] += o[hit] * ((wide_ - l[hit]) / l[hit])[:, None]; old[hit] += (x[hit] - old[hit]) * 0.3
            for who, to in zip(held, goal):
                x[who] = p[who] + (to - p[who]) * pull
    return x, f, p, front, back


mix = lambda a, b, t: a + (b - a) * t


def washing():
    """What hangs on a clothes line: a towel over the line, a T-shirt by its shoulders, trousers by their waist. With each, its pieces: f(s, t) -> the place on the pattern, and how many points across and down for near, medium and far."""
    towel = lambda u, v: (np.abs(u) <= 0.331) & (v <= 0) & (v >= -0.98)
    yield "washed_towel", hang(towel, ((-0.34, 0.34), (-1.0, 0.0)), lambda u, v: v > -0.012, [(-0.29, 0), (0.29, 0)], 0.535), [(lambda s, t: (mix(-0.326, 0.326, s), mix(-0.002, -0.972, t ** 1.35)), ((13, 11), (7, 6), (3, 3)))]
    slope = lambda u: -0.055 * np.clip((np.abs(u) - 0.085) / 0.17, 0, 1) - 0.42 * np.clip(np.abs(u) - 0.255, 0, 1)
    neck = lambda u: np.where(np.abs(u) < 0.085, -0.075 + 0.075 * (np.abs(u) / 0.085) ** 2 * 0.95, 0)
    shirt = lambda u, v: ((np.abs(u) <= 0.255) & (v <= slope(u) + 1e-6) & (v >= -0.70) | (np.abs(u) > 0.24) & (np.abs(u) + 0.36 * v <= 0.41) & (v <= slope(u) + 1e-6) & (v >= slope(u) - 0.24 + 0.4 * (np.abs(u) - 0.25))) & ~((np.abs(u) < 0.085) & (v > neck(u)))
    open_ = lambda u, v: (v < -0.688) & (np.abs(u) < 0.25) | (np.abs(u) + 0.36 * v > 0.391) & (np.abs(u) > 0.30) | (np.abs(u) < 0.092) & (v > -0.09)
    across = lambda s: np.interp(s, [0, 0.2, 0.33, 0.42, 0.5, 0.58, 0.67, 0.8, 1], [-0.25, -0.15, -0.084, -0.045, 0, 0.045, 0.084, 0.15, 0.25])
    trunk = lambda s, t: (across(s), mix(np.minimum(slope(across(s)), neck(across(s))) - 0.004, -0.694, t ** 1.2))
    sleeve = lambda k: lambda s, t: (k * mix(mix(0.246, 0.438, s), mix(0.246, 0.494, s), t), mix(mix(-0.058, -0.134, s), mix(-0.285, -0.290, s), t))
    yield "washed_shirt", hang(shirt, ((-0.50, 0.50), (-0.72, 0.0)), lambda u, v: ~open_(u, v), [(-0.18, -0.03), (0.18, -0.03)], 0.315), [(trunk, ((13, 9), (7, 5), (3, 2))), *[(sleeve(k), ((5, 5), (3, 3), (2, 2))) for k in (1, -1)]]
    wide, inner = lambda v: 0.215 + 0.06 * np.clip(-v / 0.25, 0, 1), lambda v: (0.150 + 0.02 * np.clip(-v - 0.25, 0, 1), 0.130 - 0.028 * np.clip((-v - 0.27) / 0.7, 0, 1))
    legs = lambda u, v: (np.abs(u) <= wide(v)) & (v <= 0) & (v >= -0.27) | (np.abs(np.abs(u) - inner(v)[0]) <= inner(v)[1]) & (v < -0.2) & (v >= -1.0)
    hips = lambda s, t: (mix(-1, 1, s) * (wide(mix(0, -0.265, t)) - 0.004), mix(-0.003, -0.265, t))
    leg = lambda k: lambda s, t: (k * (inner(mix(-0.262, -0.992, t))[0] + mix(-1, 1, s) * (inner(mix(-0.262, -0.992, t))[1] - 0.004)), mix(-0.262, -0.992, t))
    yield "washed_trousers", hang(legs, ((-0.33, 0.33), (-1.02, 0.0)), lambda u, v: (v > -0.985) & (v < -0.014), [(-0.185, 0), (0.185, 0)], 0.325), [(hips, ((11, 6), (5, 3), (3, 2))), *[(leg(k), ((7, 9), (4, 4), (2, 2))) for k in (1, -1)]]


def wardrobe():
    """Clothes on a hanger, a T-shirt, a dress and a coat; and a coat hung on a hook by its loop."""
    slope = lambda u: -0.055 * np.clip((np.abs(u) - 0.085) / 0.17, 0, 1) - 0.42 * np.clip(np.abs(u) - 0.255, 0, 1)
    neck = lambda u, deep=0.075: np.where(np.abs(u) < 0.085, -deep + deep * (np.abs(u) / 0.085) ** 2 * 0.95, 0)
    hanger = [((0, -0.012, 0), (k * 0.205, -0.078, 0), 0.013) for k in (1, -1)]
    side = lambda s: np.interp(s, [0, 0.16, 0.33, 0.5, 0.67, 0.84, 1], [-1, -0.62, -0.336, 0, 0.336, 0.62, 1])
    tube_ = lambda half, foot, deep=0.075: lambda s, t: (mix(side(s) * 0.25, side(s) * (half(foot) - 0.005), t ** 0.8), mix(np.minimum(slope(side(s) * 0.25), neck(side(s) * 0.25, deep)) - 0.004, foot + 0.006, t ** 1.1))
    # a summer dress
    half = lambda v: np.interp(-v, [0, 0.2, 0.36, 0.95], [0.20, 0.225, 0.185, 0.335])
    dress = lambda u, v: (np.abs(u) <= half(v)) & (v <= slope(u) + 1e-6) & (v >= -0.95) & ~((np.abs(u) < 0.085) & (v > neck(u, 0.12))) & ~((np.abs(u) > 0.165) & (v > -0.20))
    cut = lambda s, t: (np.interp(-mix(np.minimum(slope(side(s) * 0.16), neck(side(s) * 0.16, 0.12)), -0.94, t), [0, 0.18, 0.205, 0.36, 0.95], [0.16, 0.16, 0.218, 0.181, 0.329]) * side(s), mix(np.minimum(slope(side(s) * 0.16), neck(side(s) * 0.16, 0.12)) - 0.004, -0.944, t))
    yield "rack_dress", hang(dress, ((-0.36, 0.36), (-0.97, 0.0)), lambda u, v: (v > -0.935) & ~((np.abs(u) < 0.095) & (v > -0.135)) & ~((np.abs(u) > 0.155) & (v > -0.205)), [], rods=[(a, (b[0] * 0.78, -0.060, 0), q) for a, b, q in hanger]), [(cut, ((7, 8), (5, 4), (3, 3)), True)]
    # a T-shirt, and a coat, buttoned: the same cut, short or long; there is a little air in their sleeves
    stuffed = lambda a, b, wide: [((k * a[0], a[1], 0), (k * b[0], b[1], 0), wide) for k in (1, -1)]
    way = np.array([0.62, -0.785]); arm = lambda u, v: ((np.abs(u) - 0.245) * way[0] + (v + 0.055) * way[1], (np.abs(u) - 0.245) * -way[1] + (v + 0.055) * way[0])  # along the sleeve, and across it from its upper edge
    place = lambda along, over: (0.245 + along * way[0] + over * -way[1], -0.055 + along * way[1] + over * way[0])
    for name, foot, wider, long, thick, thin, deep, rods, body, limbs in (
            ("rack_shirt", -0.67, 0.0, 0.20, 0.19, 0.0, 0.085, hanger + stuffed((0.225, -0.095), (0.315, -0.215), 0.026), ((7, 6), (5, 3), (3, 2)), ((4, 3), (3, 2), (2, 2))),
            ("rack_coat", -1.05, 0.075, 0.62, 0.175, 0.05, 0.055, hanger + stuffed((0.23, -0.11), (0.385, -0.40), 0.036), ((9, 10), (5, 5), (3, 3)), ((4, 7), (3, 4), (2, 2))),
            ("hook_coat", -1.05, 0.075, 0.62, 0.175, 0.05, 0.055, [((0, -0.012, 0), (k * 0.10, -0.062, 0), 0.022) for k in (1, -1)] + stuffed((0.15, -0.11), (0.275, -0.43), 0.036), ((9, 10), (5, 5), (3, 3)), ((4, 7), (3, 4), (2, 2)))):
        half = lambda v: 0.262 + wider * np.clip((-v - 0.25) / 0.8, 0, 1)
        inside = lambda u, v: ((np.abs(u) <= half(v)) & (v <= slope(u) + 1e-6) & (v >= foot) | (np.abs(u) > 0.24) & (arm(u, v)[0] >= -0.03) & (arm(u, v)[0] <= long) & (arm(u, v)[1] <= 0.012) & (arm(u, v)[1] >= -thick + thin * np.clip(arm(u, v)[0] / long, 0, 1))) & ~((np.abs(u) < 0.085) & (v > neck(u, deep)))
        loose = lambda u, v: (v < foot + 0.015) | (np.abs(u) > 0.3) & (arm(u, v)[0] > long - 0.02) | (np.abs(u) < 0.092) & (v > -deep - 0.015)
        limb = lambda k: lambda s, t: (k * place(mix(0.0, long - 0.008, t), mix(0.006, -thick + 0.005 + thin * t, s))[0], place(mix(0.0, long - 0.008, t), mix(0.006, -thick + 0.005 + thin * t, s))[1])
        yield name, hang(inside, ((-0.80, 0.80), (-1.08, 0.0)), lambda u, v: ~loose(u, v), [], rods=rods, seed=len(name) + int(100 * rods[0][2])), [(tube_(half, foot, deep), body, True), *[(limb(k), limbs, True) for k in (1, -1)]]


def nets_of(cloth, pieces):
    """The garment as nets that run with its pattern, front and back: for each of three levels a list of (points across, the points themselves, one high, feet at nought)."""
    from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
    x, f, p, front, back = cloth
    low, tall = x[:, 1].min(), np.ptp(x[:, 1]); seam = np.setdiff1d(np.nonzero(front)[0], [])
    felt = {side: (LinearNDInterpolator(p[who, :2], x[who]), NearestNDInterpolator(p[who, :2], x[who])) for side, who in ((1, seam), (-1, np.r_[back, np.nonzero(np.abs(p[:, 2]) < 1e-9)[0]]))}

    def feel(side, f_, n, m):
        s, t = np.meshgrid(np.linspace(0, 1, n), np.linspace(1, 0, m)); u, v = f_(s, t)
        g = felt[side][0](u, v); lost = np.isnan(g[..., 0]); g[lost] = felt[side][1](u, v)[lost]
        return g, u[0, -1] > u[0, 0]
    levels = []
    for lv in range(3):
        out = []
        for f_, sizes, *whole in pieces:
            n, m = sizes[lv]
            (a, right), (b, _) = feel(1, f_, n, m), feel(-1, f_, n, m)
            if whole:  # front and back in one net, round the body
                mid = (a[:, [0, -1]] + b[:, [0, -1]]) / 2; a[:, [0, -1]] = b[:, [0, -1]] = mid
                g = np.concatenate([a, b[:, -2::-1]], 1); nets = [g if right else g[:, ::-1]]
            else:
                nets = [a if right else a[:, ::-1], b[:, ::-1] if right else b]
            out += [(g.shape[1], (g - [0, low, 0]) / tall) for g in nets]
        levels.append(out)
    return levels, tall


if __name__ == "__main__":
    if sys.argv[1:2] in (["washing"], ["wardrobe"]):
        for name, cloth, pieces in dict(washing=washing, wardrobe=wardrobe)[sys.argv[1]]():
            levels, tall = nets_of(cloth, pieces)
            json.dump(dict(source="cloth cut from its pattern, sewn, hung up and left to fall by tools/drape.py: this project's own, CC0", unit=10000, painted=False, patches=[[dict(across=n, points=np.round(g * 10000).astype(int).reshape(-1, 3).tolist()) for n, g in l] for l in levels]), open(os.path.join(ROOT, "tools", "families", "measures", name + ".json"), "w"), separators=(",", ":"))
            print(f"{name}: {tall:.3f} m high, triangles {[sum(2 * (n - 1) * (len(g) - 1) for n, g in l) for l in levels]}")
        sys.exit()
    import trimesh
    steps = int(sys.argv[1]) if len(sys.argv) > 1 else 420
    folder = os.path.join(ROOT, "sheets", "work", "sculpt", "scarecrow_clothes"); os.makedirs(folder, exist_ok=True)
    parts = scarecrow(steps)
    v = np.concatenate([p for p, _ in parts]); n = 0; f = []
    for p, t in parts:
        f.append(t + n); n += len(p)
    f = np.concatenate(f)
    trimesh.Trimesh(v, f, process=False).export(os.path.join(folder, "model.glb"))
    json.dump(dict(source="clothes cut from their pattern, sewn and dropped over a cross of poles and straw by tools/drape.py: this project's own, CC0", license="cc0"), open(os.path.join(folder, "source.json"), "w"))
    print(f"scarecrow_clothes: {len(v)} corners, {len(f)} triangles, {v.min(0).round(3)} to {v.max(0).round(3)}")
