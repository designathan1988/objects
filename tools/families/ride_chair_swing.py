"""city.rides, the chair swing ("balança que gira"): a canopy with painted boards that turns on a painted column, and chairs on chains that fly out.
Made from photographs of fairground swings. Usage: python tools/families/ride_chair_swing.py"""
import math

from facade import S, wide_of
from lib import *
from parts import on

PAINT = lambda id, pt, en, d, when=None: stuff(id, pt, en, d, "paint metal", when)
R4 = lambda x: round(x, 4)
co, si = (lambda a: R4(math.cos(math.radians(a)))), (lambda a: R4(math.sin(math.radians(a))))
S.setdefault("Ç", (0.68, S["C"][1] + [[[0.36, -0.04], [0.42, -0.16], [0.28, -0.24]]]))


# ------------------------------------------------------------------ rods, rows of bulbs, letters
def rod(r, path, m, at=(0, 0, 0), lv=MID, sides=4, **k):
    """A bar drawn along a path with few sides: a chain, a rail, a scroll in relief."""
    ring_ = [[co(45 + q * 360 / sides) if sides == 4 else co(q * 360 / sides), si(45 + q * 360 / sides) if sides == 4 else si(q * 360 / sides)] for q in range(sides)]
    big = 1.414 if sides == 4 else 1
    return part("tube", m, lv, at, points=[[R4(r * big * x), R4(r * big * y)] for x, y in ring_], path=path, **k)


FACE = {"up": [[0.06, 0], [0.06, 0.06], [-0.06, 0.06], [-0.06, 0]], "down": [[-0.06, 0], [-0.06, -0.06], [0.06, -0.06], [0.06, 0]], "right": [[0, -0.06], [0.06, -0.06], [0.06, 0.06], [0, 0.06]], "left": [[0, 0.06], [-0.06, 0.06], [-0.06, -0.06], [0, -0.06]]}


def bulbs(path, face, m="bulbs_warm", rows=1, lv=MID, **k):
    """A row of round lamps in their sockets, one every 12 cm, along a path. `face`: the side they look to: up, down, right or left of a path that runs level."""
    grown = [[x if abs(x) < 0.05 or face in ("right", "left") else R4(x * rows), y if abs(y) < 0.05 or face in ("up", "down") else R4(y * rows)] for x, y in FACE[face]]
    return part("tube", m, lv, (0, 0, 0), points=grown, path=path, fit=True, when="lit", **k)


def word(text, cap, at, m, r=0.075, lv=MID, **k):
    """A word in raised letters, its middle at `at`."""
    out, x = [], -wide_of(text) / 2
    for c in text:
        out += [rod(cap * r, [[R4(cap * (x + a)), R4(cap * b), 0] for a, b in line], m, at, lv, **k) for line in S[c][1]]
        x += S[c][0] + 0.3
    return out


# ------------------------------------------------------------------ a plane that leans, and what is painted on it
def leaning(t, parts):
    """Parts drawn on an upright plane (x across, y up, z towards who looks), turned back or forward about its foot by the sum `t`; s`t` and c`t` hold its sine and cosine."""
    out = []
    for p in flat_list(parts):
        q, (x, y, z) = dict(p), p["at"]
        if p["shape"] in ("box", "cyl"):
            y = f"{y} + ({p['size'][1]}) / 2"
        up = " + ".join([f"({y}) * c{t}"] * (y != 0) + [f"({z}) * (0 - s{t})"] * (z != 0)) or 0
        fore = " + ".join([f"({y}) * s{t}"] * (y != 0) + [f"({z}) * c{t}"] * (z != 0)) or 0
        q["at"] = [x, f"{up} - ({p['size'][1]}) / 2" if p["shape"] in ("box", "cyl") else up, fore]
        q["turn"] = [t if p.get("turn", [0])[0] == 0 else f"{t} + {p['turn'][0]}", 0, 0]
        out.append(q)
    return out


def ring(many, a, r, y, parts, id=None, mid=None, **more):
    """Parts drawn once about a point of their own and set at `many` places of a circle: x runs along it, the way it turns, z outwards. k is the place, a
    its angle from the front (+z) towards +x, r its radius."""
    out = []
    for p in flat_list(parts):
        q, (x, h, z), (tx, ty, tz) = dict(p), p["at"], p.get("turn", [0, 0, 0])
        assert tz == 0, "a part that rolls about z cannot be set round a circle"
        far = f"({r} + {z})" if z != 0 else f"({r})"
        q["at"] = [f"{far} * sa" + (f" + ({x}) * ca" if x != 0 else ""), f"{y} + {h}" if h != 0 else y, f"{far} * ca" + (f" - ({x}) * sa" if x != 0 else "")]
        if mid:
            q["at"] = [f"({mid[0]}) + {q['at'][0]}", q["at"][1], f"({mid[1]}) + {q['at'][2]}"]
        q["turn"] = [tx, f"a_ + {ty}" if ty != 0 else "a_", 0]
        q["let"] = lets(k="i", **more, a_=a, sa="sin(a_)", ca="cos(a_)") + p.get("let", [])
        q["count"] = many
        if id:
            q["moves"] = id
        out.append(q)
    return out


rides_on = lambda id, *parts: [{**p, "moves": id} for p in flat_list(list(parts))]


def scaled(points, sx, sy, ox=0.0, oy=0.0):
    """Plain points as formulas: x times sx, y times sy, about (ox, oy)."""
    num = lambda c, s, o: f"{R4(c)} * {s} + {o}" if isinstance(s, str) or isinstance(o, str) else R4(c * s + o)
    return [[num(q[0], sx, ox), num(q[1], sy, oy), *q[2:]] for q in points]


def held(points, sides=28):
    """What of an outline lies in the unit circle: a painted thing does not run over the frame of its picture."""
    rim = [(math.cos(2 * math.pi * q / sides), math.sin(2 * math.pi * q / sides)) for q in range(sides)]
    for (ax, ay), (bx, by) in zip(rim, rim[1:] + rim[:1]):
        inside, out = (lambda q: (bx - ax) * (q[1] - ay) - (by - ay) * (q[0] - ax)), []
        for p, q in zip(points, points[1:] + points[:1]):
            u, w = inside(p), inside(q)
            if u >= 0:
                out.append(p)
            if u * w < 0:
                out.append((p[0] + (q[0] - p[0]) * u / (u - w), p[1] + (q[1] - p[1]) * u / (u - w)))
        points = out
    return [q for k, q in enumerate(points) if math.dist(q, points[k - 1]) > 0.012]


oval = lambda n=28, r=1.0: [(r * math.cos(2 * math.pi * q / n), r * math.sin(2 * math.pi * q / n)) for q in range(n)]
blob = lambda x, y, r, n=9, seed=0, flat_=1.0: [(x + r * (1 + 0.16 * math.sin(q * 2.4 + seed)) * math.cos(2 * math.pi * q / n), y + flat_ * r * (1 + 0.16 * math.sin(q * 2.4 + seed)) * math.sin(2 * math.pi * q / n)) for q in range(n)]
wave = lambda y, high, bumps, seed, low=-1.2: [(-1.1, low), (1.1, low)] + [(1.1 - 2.2 * q / 12, y + high * math.sin(bumps * (1 - q / 6) + seed)) for q in range(13)]
SCENES = [  # painted from the back to the front: (colour, outline); each fills the oval -1..1
    [("paint_sky", oval()), ("paint_snow", [(-0.62, 0.38), (-0.3, 0.05), (-0.9, 0.05)]), ("paint_peak", [(-1.1, -0.1), (1.1, -0.1), (1.1, 0.2), (0.72, 0.42), (0.4, 0.12), (0.12, 0.62), (-0.2, 0.2), (-0.62, 0.5), (-1.1, 0.0)]), ("paint_snow", [(0.12, 0.62), (-0.02, 0.43), (0.08, 0.46), (0.14, 0.38), (0.25, 0.44)]), ("paint_snow", [(-0.62, 0.5), (-0.77, 0.32), (-0.63, 0.36), (-0.5, 0.4)]),
     ("paint_lake", wave(-0.14, 0.0, 0, 0)), ("paint_meadow", wave(-0.48, 0.12, 2.2, 1.0)), ("paint_bark", [(0.5, -0.6), (0.58, -0.6), (0.56, 0.1), (0.52, 0.1)]), ("paint_wood", blob(0.54, 0.26, 0.27, 11)), ("paint_wood", blob(-0.62, -0.2, 0.17, 9, 2))],
    [("paint_dusk", oval()), ("paint_snow", oval(12, 0.17)), ("paint_lake", wave(-0.06, 0.0, 0, 0)), ("paint_snow", [(-0.12, -0.2), (0.14, -0.2), (0.1, -0.26), (-0.08, -0.26)]), ("paint_snow", [(0.0, -0.17), (0.14, -0.14), (0.0, 0.2)]), ("paint_sand", wave(-0.52, 0.09, 2.5, 0.3)),
     ("paint_bark", [(-0.62, -0.6), (-0.54, -0.6), (-0.42, -0.1), (-0.34, 0.3), (-0.39, 0.31), (-0.48, -0.08)]), ("paint_wood", [(-0.36, 0.28), (-0.12, 0.12), (-0.02, 0.24), (-0.16, 0.34), (0.02, 0.44), (-0.14, 0.54), (-0.3, 0.42), (-0.36, 0.66), (-0.52, 0.58), (-0.46, 0.42), (-0.68, 0.46), (-0.74, 0.3), (-0.56, 0.32), (-0.64, 0.12), (-0.5, 0.14)]), ("paint_wood", blob(0.72, -0.34, 0.2, 9, 1, 0.7))],
    [("paint_sky", oval()), ("paint_snow", blob(-0.35, 0.5, 0.17, 10, 1, 0.5)), ("paint_snow", blob(0.42, 0.62, 0.13, 10, 3, 0.5)), ("paint_peak", wave(0.12, 0.12, 2.6, 0.4)), ("paint_wood", wave(-0.02, 0.08, 4.4, 2)), ("paint_meadow", wave(-0.22, 0.1, 2.0, 2.4)), ("paint_ivory", [(-0.5, -0.3), (-0.18, -0.3), (-0.18, -0.02), (-0.5, -0.02)]), ("enamel_red", [(-0.56, -0.02), (-0.12, -0.02), (-0.34, 0.2)]), ("paint_bark", [(-0.38, -0.3), (-0.3, -0.3), (-0.3, -0.14), (-0.38, -0.14)]),
     ("paint_sand", [(-0.4, -0.3), (-0.28, -0.3), (0.1, -0.75), (-0.3, -1.0), (-0.62, -0.8)]), ("paint_bark", [(0.42, -0.5), (0.5, -0.5), (0.49, 0.0), (0.44, 0.0)]), ("paint_wood", blob(0.46, 0.16, 0.24, 11, 4)), ("paint_wood", blob(0.78, -0.12, 0.16, 9, 1))],
]


def picture(scene, sx, sy, oy, lift, when, lv=NEAR):
    """A scene in relief: each colour a thin plate over the one behind."""
    return [prism(0.008, scaled(held(list(line)), sx, sy, 0, oy), [0, 0, R4(lift + 0.004 * q)], m, MID if q in (0, len(scene) // 2) else lv, when=when) for q, (m, line) in enumerate(scene)]


def scroll(ax, ay, bx, by, curl_a, curl_b, bend_, turns=1.15, big=0.13, steps=9):
    """An S or a C in relief from a to b, both ends rolled up: points (x, y). `curl`: which way an end rolls (1, -1); `bend_`: how far its middle swells aside."""
    def roll(x, y, way, heading, size):
        out = []
        for q in range(steps + 1):
            t = q / steps
            r, a = size * (1 - 0.8 * t), heading + way * 360 * turns * t
            out.append((r, a))
        cx, cy = x + size * math.cos(math.radians(heading + 180)), y + size * math.sin(math.radians(heading + 180))
        return [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for r, a in out]
    dx, dy = bx - ax, by - ay
    l = math.hypot(dx, dy)
    nx, ny, head = -dy / l, dx / l, math.degrees(math.atan2(dy, dx))
    middle = [(ax + dx * t + nx * bend_ * math.sin(math.pi * t), ay + dy * t + ny * bend_ * math.sin(math.pi * t)) for t in (0.2, 0.4, 0.6, 0.8)]
    return roll(ax, ay, curl_a, head - 90 * curl_a, big)[::-1] + middle + roll(bx, by, curl_b, head + 180 - 90 * curl_b, big)


def relief(points, sx, sy, oy, lift, m="fair_gold", r=0.02, lv=NEAR, both=True, sides=4):
    """A scroll and, with `both`, its fellow on the other side."""
    return [rod(r, [[*q, 0] for q in scaled([(way * x, y) for x, y in points], sx, sy, 0, oy)], m, [0, 0, lift], lv, sides) for way in ((1, -1) if both else (1,))]


def flowers(x, y, size, sx, sy, oy, lift, when=None, lv=NEAR):
    """A bunch: leaves behind, five blooms and their hearts."""
    out = [prism(0.008, scaled([(x + size * r * co(a), y + size * r * si(a)) for a, r in ((90 * q / 4 + 20 * (q % 2), 1.15 if q % 2 == 0 else 0.62) for q in range(16))], sx, sy, 0, oy), [0, 0, lift], "paint_wood", lv, when=when)]
    for q, (a, r, big, m) in enumerate(((0, 0, 0.4, "paint_petal"), (35, 0.58, 0.3, "enamel_yellow"), (150, 0.6, 0.32, "paint_ivory"), (260, 0.6, 0.3, "paint_petal"))):
        cx, cy = x + size * r * co(a), y + size * r * si(a)
        out.append(prism(0.008, scaled([(cx + size * big * (1 if s_ % 2 == 0 else 0.72) * co(36 * s_), cy + size * big * (1 if s_ % 2 == 0 else 0.72) * si(36 * s_)) for s_ in range(10)], sx, sy, 0, oy), [0, 0, R4(lift + 0.006 + 0.001 * q)], m, lv, when=when))
    return out


def framed(sx, sy, oy, lift, m="fair_gold", lv=MID, r=0.03, n=28):
    """The oval gold frame of a picture."""
    pts = scaled(oval(n), sx, sy, 0, oy)
    return rod(r, [[*q, 0] for q in pts + pts[:1]], m, [0, 0, lift], lv)
