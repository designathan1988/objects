"""Carved and gilt ornament of theatres and halls, as bodies: tapering stalks that roll into volutes, cupped leaves with their rib in front, flowers, a shell, drops of leaves, the great leaf behind a lamp;
and, for the middle distance, the same as flat outlines (RAW, in millimetres). Told on a flat wall at z = 0 that looks to +z, in plain metres. Drawn from Parma and Venice
(sheets/work/refs/theatre_box). Writes no object. Used by public_stage.py."""
from public_kit import *

RAW = {
    "scroll_m": "142,-222 203,-219 170,-158 258,-47 672,-118 779,22 768,120 692,121 754,93 745,-9 669,46 603,18 601,-33 650,-65 620,-106 551,-60 513,50 568,109 556,178 443,92 343,124 270,105 218,43 201,-44 84,-41 156,-132 70,-109 | 442,-18 511,0 490,47 449,47 | 235,32 278,6 423,53 326,105",
    "cart_m": "-96,20 -63,-110 -123,-166 -31,-145 0,-227 31,-145 123,-166 63,-110 146,64 47,195 -47,195 -146,62 | -17,82 -73,-24 9,-108 73,4 38,75",
    "drop_m": "-13,860 -7,751 -78,626 -76,597 -13,636 -6,527 -77,400 -76,372 -13,414 -6,305 -76,148 -13,191 0,44 13,191 76,148 6,305 13,414 76,372 77,400 8,520 6,612 25,643 76,597 78,626 8,745 6,834 20,866 76,822 79,851 9,998 -76,822",
    "bracket_m": "-75,-147 -15,-157 5,-260 15,-157 75,-147 21,-56 126,14 22,55 80,146 16,155 6,252 -16,155 -80,146 -22,55 -124,17 -21,-56",
    "lyre": "-49,45 -36,48 -29,34 -33,29 -26,22 -40,-19 -38,-45 -20,-67 -28,-69 -29,-74 28,-75 29,-70 20,-67 24,-58 36,-49 40,-24 39,-10 26,22 33,29 29,34 36,48 49,45 50,50 35,54 21,34 -21,34 -34,54 -48,51 | -31,-12 -28,-45 -23,-49 15,-50 27,-47 32,-15 19,13 19,26 -19,26 -19,13",
}
read = lambda name: [[[int(a) / 1000, int(b) / 1000] for a, b in re.findall(r"(-?\d+),(-?\d+)", ring)] for ring in RAW[name].split("|")]


def outline(name, mirror=False, grow=1.0, dx=0.0):
    """(outline, holes) of a flat ornament; `mirror` turns it over from left to right, after it was moved by `dx`."""
    rings = [[[R4((-(x + dx) if mirror else x + dx) * grow), R4(y * grow)] for x, y in ring] for ring in read(name)]
    rings = [ring[::-1] if mirror else ring for ring in rings]
    return rings[0], rings[1:]


def flat_relief(name, x, y, z, m="gilt", thick=0.022, mirror=False, lv=(1, 1), grow=1.0, dx=0.0):
    a, h = outline(name, mirror, grow, dx)
    return prism(thick, a, [x, y, z], m, list(lv), **(dict(holes=h) if h else {}))


def volute(cx, cy, r, start, turns, way, end=0.14, fine=60):
    """A scroll that rolls inwards round (cx, cy) from the angle `start`; way 1 turns to the left."""
    return [(cx + r * (1 - (1 - end) * (q / fine) ** 0.85) * co(start + way * 360 * turns * q / fine), cy + r * (1 - (1 - end) * (q / fine) ** 0.85) * si(start + way * 360 * turns * q / fine)) for q in range(fine + 1)]


def thinned(path, off=0.0024, most=0.12):
    """The fewest points of a fine path from which no stretch leaves the curve by more than `off`."""
    keep, at = [path[0]], 0
    while at < len(path) - 1:
        to = at + 1
        for far in range(at + 2, len(path)):
            a, b = path[at], path[far]
            long = math.dist(a, b)
            if long > most or long < 1e-6 or max(abs((b[0] - a[0]) * (q[1] - a[1]) - (b[1] - a[1]) * (q[0] - a[0])) / long for q in path[at + 1:far]) > off:
                break
            to = far
        keep.append(path[to])
        at = to
    return keep


def on_wall(x, z, bent):
    """How far something stands out at x: with `bent`, a wall that curves towards the front with the radius r0 of the recipe."""
    return f"{R4(z)} + {round(x * x, 5)} / (2 * r0)" if bent else R4(z)


def stalk(path, r0, r1, m="gilt", z=0.008, at=(0, 0, 0), flip=False, off=0.0024, dx=0.0, bent=False, **k):
    """A round stem along a flat path, half sunk in its wall, that thins from r0 to r1."""
    line = thinned([tuple(q[:2]) for q in path], off)
    run = [0.0]
    for a, b in zip(line, line[1:]):
        run.append(run[-1] + math.dist(a, b))
    size = [r0 + (r1 - r0) * (q / run[-1]) ** 0.8 for q in run]
    return skin([[R4((-(x + dx) if flip else x + dx)), R4(y), on_wall(x + dx, z, bent)] for x, y in line], [[R4(r), R4(r), R4(r * 0.7)] for r in size], list(at), m, NEAR, around=8, steps=1, hide=["bottom"], **k)


def leaf(x, y, way, long, wide, curl=40, m="gilt", z=0.006, out=0.03, flip=False, dx=0.0, at=(0, 0, 0), rows=4, lift=0.0, cup=-0.35, lobes=0, bent=False, **k):
    """A carved leaf from (x, y) in the direction `way`: narrow at its foot, widest at a third, cupped so that its rib stands in front, its tip curling away from the wall by `lift` more. `lobes`: how many times its edge runs in and out again, as an acanthus."""
    rows = max(rows, 2 * lobes + 2)
    path, a, px, py = [], way, x, y
    for q in range(rows):
        path.append((px, py))
        a += curl / rows * (0.5 + q / rows)
        px, py = px + long / (rows - 1) * co(a), py + long / (rows - 1) * si(a)
    share = [q / (rows - 1) for q in range(rows)]
    half = [wide / 2 * max(0.07, (0.42 + 2.6 * s) if s < 0.22 else (1 - ((s - 0.36) / 0.66) ** 2 if s > 0.36 else 1)) for s in share]
    half = [h * (0.62 if lobes and q % 2 == 0 and 0 < q < rows - 1 else 1) for q, h in enumerate(half)]
    return skin([[R4((-(q[0] + dx) if flip else q[0] + dx)), R4(q[1]), on_wall(q[0] + dx, z + out * math.sin(math.pi * min(1, s * 0.9)) + lift * s * s, bent)] for q, s in zip(path, share)], [[R4(h), R4(0.005 + 0.012 * (1 - s)), 0.004] for h, s in zip(half, share)], list(at), m, NEAR, around=8, steps=1, cup=cup, hide=["bottom"], **k)


def flower(x, y, r, m="gilt", z=0.012, petals=4, flip=False, dx=0.0, at=(0, 0, 0), bent=False):
    """An open flower on the wall, with its button."""
    x = -(x + dx) if flip else x + dx
    return [skin([[R4(x), R4(y), on_wall(x, z, bent)], [R4(x), R4(y), on_wall(x, z + r * 0.5, bent)]], [[R4(r), R4(r), R4(r), 0.5], [R4(r * 0.5), R4(r * 0.5), R4(r * 0.5), 0.45]], list(at), m, NEAR, around=4 * petals, folds=petals, steps=1, hide=["bottom"])]


def scallop(x, y, wide, high, m="gilt", z=0.01, ribs=5, at=(0, 0, 0)):
    """A scallop shell that opens upwards: one surface with rounded ribs that spread from its foot, each ending in its own arc."""
    net, many = [], 4 * ribs + 1
    for s, out in ((0.06, 0.004), (0.5, 0.02), (0.86, 0.026), (1.0, 0.008)):
        for c in range(many):
            a, swell = (c / (many - 1) - 0.5) * 132, abs(math.sin(math.pi * ribs * c / (many - 1)))
            long = high * s * (1 - 0.1 * abs(a) / 66) * (1 - (0.09 * (1 - swell) if s > 0.8 else 0))
            net.append([R4(x + si(a) * long * wide / high * 0.56), R4(y + co(a) * long), R4(z + out * (0.45 + 0.55 * swell) + (0.014 * swell * s if s < 1 else 0))])
    return shell(many, net, 0.006, list(at), m, NEAR, steps=1, hide=["back"])


def spread(x, y, wide, fall, m="gilt", z=0.004, at=(0, 0, 0), body=0.2):
    """Two leaves that spread to the sides from one knot and droop, in one body: `wide` from tip to tip, the tips `fall` lower, each leaf `body` of that wide to each side of its rib."""
    w = wide / 2
    line = ((-1, -1.0, 0.005), (-0.62, -0.42, 0.016), (0, -0.06, 0.012), (0.62, -0.42, 0.016), (1, -1.0, 0.005))
    return skin([[R4(x + w * a), R4(y + fall * b), R4(z + c)] for a, b, c in line], [[R4(wide * h), R4(f), 0.004] for h, f in ((0.012, 0.003), (body, 0.012), (body * 0.6, 0.012), (body, 0.012), (0.012, 0.003))], list(at), m, NEAR, around=8, steps=1, hide=["bottom", "top"])


def leaf_knot(x, y, z, pitch, wide, m="gilt", at=(0, 0, 0)):
    """One knot of what hangs down the face of a post: two leaves to the sides and a long one over them that reaches the next knot."""
    return [spread(x, y, wide, pitch * 0.62, m, z, at), leaf(x, R4(y + pitch * 0.05), -90, R4(pitch * 1.08), R4(wide * 0.475), 0, m, z=z + 0.01, out=0.02, rows=4, at=at)]


def great_leaf(x, y, z, high, m="gilt", at=(0, 0, 0)):
    """The acanthus behind a lamp: a tall lobed leaf over two pairs that curl out to the sides, their tips bending forward."""
    side = lambda s, a, long, wide, curl, lobes, q: leaf(R4(x + s * 0.012), y, 90 - s * a, R4(high * long), R4(high * wide), -s * curl, m, z=R4(z + 0.003 * q), out=0.03, lift=0.03, at=at, rows=4, lobes=lobes)
    return [side(1, 72, 0.5, 0.34, 75, 1, 0), side(-1, 72, 0.5, 0.34, 75, 1, 0), side(1, 20, 0.74, 0.34, 62, 2, 2), side(-1, 20, 0.74, 0.34, 62, 2, 2), leaf(x, y, 90, high, R4(high * 0.42), 0, m, z=R4(z + 0.014), out=0.035, lift=0.045, at=at, lobes=3)]


# the running scroll of a parapet, its right half: it grows out of the foot of the medallion at x = 0
_a = [tuple(q) for q in spline([(0.0, -0.168), (0.06, -0.182), (0.135, -0.166), (0.198, -0.115), (0.2186, -0.0436)], 8)[:-1]] + volute(0.352, 0.005, 0.142, 200, 1.45, -1)
_s = _a[next(q for q in range(33, len(_a)) if _a[q][0] > 0.385)]
_b = [_s] + [tuple(q) for q in spline([_s, (_s[0] + 0.055, _s[1] - 0.022), (0.505, 0.045), (0.533, -0.035), (0.538, -0.059)], 8)[1:-1]] + volute(0.645, -0.02, 0.114, 200, 1.4, 1)
SCROLL = (_a, _b)
on_path = lambda path, share: (path[int(share * (len(path) - 2))], math.degrees(math.atan2(path[int(share * (len(path) - 2)) + 1][1] - path[int(share * (len(path) - 2))][1], path[int(share * (len(path) - 2)) + 1][0] - path[int(share * (len(path) - 2))][0])))


def scroll(y, flip=False, dx=0.0, m="gilt", bent=False):
    at, k = (0, y, 0), dict(flip=flip, dx=dx, m=m, bent=bent)
    out = [stalk(_a, 0.0175, 0.0085, at=at, **k), stalk(_b, 0.0145, 0.0075, at=at, **k), flower(*_a[-1], 0.042, at=at, **k), flower(*_b[-1], 0.034, at=at, **k)]
    for path, share, side, long, wide, curl in ((_a, 0.2, 50, 0.13, 0.075, 60), (_a, 0.33, -46, 0.12, 0.066, -75), (_b, 0.02, 34, 0.15, 0.08, 62), (_b, 0.2, -44, 0.135, 0.07, -62), (_b, 0.62, -30, 0.135, 0.062, 70)):
        (x, h), way = on_path(path, share)
        out.append(leaf(x, h, way + side, long, wide, curl, at=at, **k))
    return out


def cartouche(y, m="gilt", field="medal"):
    """A framed medallion with a lyre, a shell over it, and the leaves at its foot from which the scroll grows."""
    ring_path = [[R4(0.094 * si(q * 22.5)), R4(y - 0.012 + 0.118 * co(q * 22.5)), 0.012] for q in range(17)]
    return [part("tube", m, NEAR, [0, 0, 0], points=[[0.014, -0.007], [0.014, 0.007], [-0.012, 0.018], [-0.012, -0.018]], path=ring_path),
            skin([[0, R4(y - 0.012), 0.002], [0, R4(y - 0.012), 0.02]], [[0.088, 0.112], [0.066, 0.086]], [0, 0, 0], field, NEAR, around=16, steps=1, hide=["bottom"]), flat_relief("lyre", 0, R4(y - 0.012), 0.026, m, 0.016, lv=NEAR),
            scallop(0, R4(y + 0.094), 0.2, 0.13, m), leaf(0, R4(y - 0.13), -90, 0.1, 0.075, 0, m, z=0.012, rows=3), leaf(0, R4(y - 0.13), -38, 0.115, 0.06, 42, m, rows=3), leaf(0, R4(y - 0.13), -142, 0.115, 0.06, -42, m, rows=3)]
