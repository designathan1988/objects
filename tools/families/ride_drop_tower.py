"""city.rides, the drop tower: a lit lattice tower, a ring of seats that look outwards, drawn up and let fall.
Almost everything stands on circles about the tower: `ringed` sets parts down at an angle and a distance, x along the circle, z outwards.
What is written on it is in English. Usage: python tools/families/ride_drop_tower.py"""
import math

from facade import S, wide_of
from lib import *

PAINT = lambda id, pt, en, d, when=None: stuff(id, pt, en, d, "paint metal", when)
rad, deg = math.radians, math.degrees
co, si = (lambda a: math.cos(rad(a))), (lambda a: math.sin(rad(a)))
zero = lambda v: str(v) in ("0", "0.0")
FIELDS = ("shape", "let", "size", "points", "path")
order = lambda q: {key: q[key] for key in (*FIELDS, *[c for c in q if c not in FIELDS]) if key in q}


def ringed(many, a, r, parts, y="0", more=None, id=None):
    """Parts drawn once about a point of their own and set down at `many` places of a circle: k is the place, `a` its angle from the front (+z) towards
    +x, `r` its distance, both in k; j is the copy of a part within its place. A part may lean (about x) and face aside (about y), never roll."""
    out = []
    for p in flat_list([parts]):
        q, m, own = dict(p), p.get("count", 1), {l["id"]: l["is"] for l in p.get("let", [])}
        (x, h, z), (tx, ty, tz) = p["at"], p.get("turn", [0, 0, 0])
        assert zero(tz), "a part that rolls about z cannot be set round a circle"
        far = r if zero(z) else f"{r} + {z}"
        q["let"] = lets(**(dict(k="i") if m == 1 else dict(k=f"floor(i / ({m}))", j=f"i % ({m})")), **(more or {}), a_=a, sa="sin(a_)", ca="cos(a_)", **own)
        q["at"] = [f"({far}) * sa" + ("" if zero(x) else f" + ({x}) * ca"), h if zero(y) else f"{y} + ({h})", f"({far}) * ca" + ("" if zero(x) else f" - ({x}) * sa")]
        q["turn"] = [tx, "a_" if zero(ty) else f"a_ + ({ty})", 0]
        q["count"] = many if m == 1 else f"({many}) * ({m})"
        if id:
            q["moves"] = id
        out.append(order(q))
    return out


# ------------------------------------------------------------------ small things
def rod(r, path, at, m, lv=NEAR, sides_=4, **k):
    """A thin bar with sharp edges, of four sides or three."""
    return part("tube", m, lv, at, points=[[-r, -r], [r, -r], [r, r], [-r, r]] if sides_ == 4 else [[-r, round(-r * 0.6, 4)], [r, round(-r * 0.6, 4)], [0, round(r * 1.1, 4)]], path=path, **k)


side = "(j == 0 ? -1 : 1)"
across = lambda points, wide, at, m, lv=MID, **k: prism(wide, points, at, m, lv, turn=[0, -90, 0], **k)  # an outline (outwards, up) drawn along the circle
ngon = lambda r, many, first=0: [[round(r * co(first + q * 360 / many), 4), round(r * si(first + q * 360 / many), 4)] for q in range(many)]


def strip(w, h, at, m, lv=MID, **k):
    """Rows of bulbs that look to +z, w and h in steps of 12 cm, `at` the middle of their foot. A bulb stands at every 12 cm of the outline's own measures, so the outline begins 6 cm before the first."""
    x = round(at[0] + 0.06 - w / 2, 4) if isinstance(w, (int, float)) and isinstance(at[0], (int, float)) else f"{at[0]} + 0.06 - ({w}) / 2"
    e, f = (round(v - 0.06, 4) if isinstance(v, (int, float)) else f"{v} - 0.06" for v in (w, h))
    return prism(0.03, [[-0.06, -0.06], [e, -0.06], [e, f], [-0.06, f]], [x, round(at[1] + 0.06, 4) if isinstance(at[1], (int, float)) else f"{at[1]} + 0.06", at[2]], m, lv, fit=True, when="lit", **k)


DOTS = {"F": (4, [(0, 0, 0, 6), (1, 6, 3, 6), (1, 3, 2, 3)]), "R": (4, [(0, 0, 0, 6), (1, 6, 2, 6), (3, 4, 3, 5), (1, 3, 2, 3), (2, 2, 2, 2), (3, 0, 3, 1)]), "E": (4, [(0, 0, 0, 6), (1, 6, 3, 6), (1, 3, 2, 3), (1, 0, 3, 0)]), "A": (4, [(0, 0, 0, 5), (1, 6, 2, 6), (3, 0, 3, 5), (1, 3, 2, 3)]), "L": (4, [(0, 0, 0, 6), (1, 0, 3, 0)])}


def lamps(text, y, z, body):
    """A word of bulbs, one to a dot, each stroke on a tray of its own colour; its foot at y."""
    out, x = [], -(sum(DOTS[c][0] for c in text) + 0.9 * (len(text) - 1)) * 0.06 + 0.06
    for c in text:
        for x0, y0, x1, y1 in DOTS[c][1]:
            w, h, at = (x1 - x0 + 1) * 0.12, (y1 - y0 + 1) * 0.12, (round(x + (x0 + x1) * 0.06, 4), round(y + y0 * 0.12, 4))
            out += [box(round(w + 0.08, 3), round(h + 0.08, 3), 0.05, [at[0], round(at[1] - 0.04, 4), z], body, MID, hide="back"), strip(round(w, 3), round(h, 3), [*at, round(z + 0.03, 4)], "bulbs_white", MID)]
        x += (DOTS[c][0] + 0.9) * 0.12
    return out


def painted(text, cap, y, z, m, lv=NEAR):
    """A word in thin raised strokes about the middle."""
    glyph, out, x = {**S, "N": (0.68, [[[0, 0], [0, 1]], [[0, 1], [0.68, 0]], [[0.68, 0], [0.68, 1]]])}, [], -wide_of(text) / 2
    for c in text:
        out += [rod(round(cap * 0.085, 4), [[round((x + a) * cap, 4), round(b * cap, 4), 0] for a, b in stroke], [0, y, z], m, lv) for stroke in glyph[c][1]]
        x += glyph[c][0] + 0.3
    return out


def along(line, outer, half, m, lv=MID, bulbs=False, **k):
    """A band that follows `line`, its face turned to where `outer` points at the outset. With bulbs, its outline begins in the middle of the face and is 36 cm round."""
    d = [b - a for a, b in zip(line[0], line[1])]
    l = math.hypot(*d)
    d = [v / l for v in d]
    cross = lambda a, b: [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
    s = cross(d, [0, 0, 1] if abs(d[1]) > 0.95 else [0, 1, 0])
    s = [v / math.hypot(*s) for v in s]
    up, dot = cross(s, d), lambda a, b: sum(x * y for x, y in zip(a, b))
    out_ = [v - dot(outer, d) * w for v, w in zip(outer, d)]
    out_ = [v / math.hypot(*out_) for v in out_]
    wide = cross(d, out_)
    deep = 0.06 if bulbs else 0.05
    pts = [[round(dot([a * w + b * n for a, b in zip(wide, out_)], v), 4) for v in (s, up)] for w, n in ([(0, 0)] if bulbs else []) + [(half, 0), (half, -deep), (-half, -deep), (-half, 0)]]
    if sum(pts[q - 1][0] * pts[q][1] - pts[q][0] * pts[q - 1][1] for q in range(len(pts))) < 0:
        pts = [pts[0], *pts[1:][::-1]]
    return part("tube", m, lv, [0, 0, 0], points=pts, path=line, **({"fit": True, "when": "lit"} if bulbs else {}), **k)


# ------------------------------------------------------------------ the tower
def tower():
    """Four box columns, an N-truss in every bay of every face, flanges, and on each face a rail, two boards of bulbs and brake fins at the foot."""
    half = "(tw / 2)"
    out = [box(0.2, "ht - 0.3", 0.2, [f"(i % 2 == 0 ? -1 : 1) * {half}", 0.3, f"(i < 2 ? -1 : 1) * {half}"], "metal", ALL, count=4, hide="top bottom"), box(0.28, 0.06, 0.28, [f"(i % 2 == 0 ? -1 : 1) * {half}", "y0 + sh * (floor(i / 4) + 1) - 0.03", f"(floor(i / 2) % 2 == 0 ? -1 : 1) * {half}"], "metal", NEAR, count="4 * ns")]
    truss = [["0.02 - tw / 2" if s < 0 else "tw / 2 - 0.02", f"sh * {h}", 0] for s, h in ((-1, 0), (1, 0), (-1, 0.25), (1, 0.25), (-1, 0.5), (1, 0.5), (-1, 0.75), (1, 0.75), (-1, 0.998))]
    out += ringed("4 * ns", "(k % 4) * 90", half, rod(0.045, truss, [0, "y0 + sh * floor(k / 4)", 0], "metal", MID))
    web = [[f"{s} * (tw / 2 - 0.04)", f"(ht - y0) * {q / 10}", 0] for q, s in enumerate([-1, 1] * 5 + [-1])]
    out += ringed(4, "k * 90", half, [rod(0.06, web, [0, "y0", 0], "metal", FAR),
        box(0.16, "ht - y0", 0.05, [0, "y0", 0.11], "rail", MID, hide="top bottom"), box(0.06, "ht - y0", 0.1, [0, "y0", 0.04], "metal", NEAR, hide="top bottom"),
        box(0.27, "ht - y0 - 0.3", 0.04, [f"{side} * (tw / 2 - 0.13)", "y0 + 0.15", 0.125], "board", MID, count=2)])
    # bulbs in lengths of one section: red, amber, green, and again
    out += ringed("8 * ns", "(k % 4) * 90", half, strip(0.24, "floor((sh - 0.12) / 0.12) * 0.12", ["(floor(k / 4) % 2 == 0 ? -1 : 1) * (tw / 2 - 0.13)", "y0 + 0.06 + sh * floor(k / 8)", 0.16], ["bulbs_red", "bulbs_warm", "bulbs_green"], ALL, pick="floor(k / 8)"))
    out += ringed("4 * nf", "(k % 4) * 90", half, [box(0.018, "fh - 0.1", 0.17, [f"{side} * 0.13", "y0 + 0.5 + fh * floor(k / 4)", 0.17], "copper", MID, count=2), box(0.34, 0.05, 0.05, [0, "y0 + 0.7 + fh * floor(k / 4)", 0.07], "steel", NEAR)])
    # inside: a ladder and the ropes of the hoist
    rungs = [["-0.18" if q % 4 in (1, 2) else "0.18", f"sh * {q // 2 / 16}", 0] for q in range(33)]
    out += [rod(0.012, rungs, ["-0.2", "y0 + sh * i", "0.12 - tw / 2"], "steel", sides_=3, count="ns"), bar(0.02, [[0, 0, 0], [0, "ht - y0", 0]], ["(i == 0 ? -0.4 : 0)", "y0", "0.12 - tw / 2"], "galvanised", NEAR, count=2), rod(0.012, [[0, 0, 0], [0, "ht - y0 + 0.4", 0]], ["0.12 * (i - 1.5)", "y0", 0.05], "graphite", sides_=3, count=4)]
    # the socket it stands in, the winch, and what spreads its weight
    out += [box("tw + 0.62", 0.08, "tw + 0.62", [0, "dk", 0], "trim", MID), box("tw + 0.22", 0.12, "tw + 0.22", [0, "y0 - 0.12", 0], "trim", MID)]
    out += ringed(4, "k * 90", "tw / 2", [bar(0.05, [[f"{s} * tw / 2", 0, 0], [0, "y0 - dk - 0.2", 0]], [0, "dk + 0.1", 0], "trim", MID) for s in (-1, 1)])
    out += ringed(4, "k * 90 + 22.5", "0", [box(0.2, 0.24, "rd + 0.75", [0, 0.14, "(rd + 0.75) / 2"], "metal", MID, hide="back"), box(0.6, 0.05, 0.6, [0, 0.1, "rd + 0.6"], "steel", MID), box(0.8, 0.1, 0.26, [0, 0, f"rd + 0.6 + {side} * 0.17"], "pine", MID, count=2), box(0.12, 0.42, 0.12, [0, 0.15, "rd + 0.62"], "trim", NEAR), box(0.24, 0.04, 0.24, [0, 0.57, "rd + 0.62"], "steel", NEAR)])
    return out


# ------------------------------------------------------------------ the gondola
def seat():
    """One seat of the ring: y from the cushion, z from the back plate. Bracket, moulded seat and back, belt; the harness is apart."""
    bracket = [[0, -0.42], [0.1, -0.42], [0.34, -0.3], [0.6, -0.1], [0.6, -0.03], [0, -0.03]]
    shoulders = [[-0.13, 0], [0.13, 0], [0.2, 0.16], [0.17, 0.32], [0.235, 0.52], [0.2, 0.62], [0.13, 0.66], [0.125, 0.86], [0.07, 0.93], [-0.07, 0.93], [-0.125, 0.86], [-0.13, 0.66], [-0.2, 0.62], [-0.235, 0.52], [-0.17, 0.32], [-0.2, 0.16]]
    lap = [[0.03, -0.03], [0.5, -0.03], [0.57, -0.07], [0.6, -0.02], [0.56, 0.055], [0.44, 0.07], [0.2, 0.03], [0.08, 0.05]]
    bolster = [[0.04, -0.02], [0.55, -0.02], [0.58, 0.05], [0.5, 0.12], [0.3, 0.12], [0.06, 0.2]]
    return [box(0.56, 1.74, 0.05, [0, -0.5, 0], "seat", MID, round=0.012), box(0.5, 0.05, 0.07, [0, 1.24, 0.005], "trim", NEAR, when="n_ < 17"), across(bracket, 0.05, [f"{side} * 0.2", 0, 0.02], "seat", NEAR, count=2, round=0.01), across([[0.05, -0.36], [0.33, -0.24], [0.58, -0.06], [0.05, -0.05]], 0.35, [0, 0, 0.02], "seat", MID),
            across(lap, 0.38, [0, 0, 0.02], "pad", MID, round=0.02), across(bolster, 0.07, [f"{side} * 0.2", 0, 0.02], "pad", NEAR, count=2, round=0.02), box(0.09, 0.11, 0.07, [0, 0.03, 0.55], "pad", NEAR, round=0.02), prism(0.1, shoulders, [0, 0.1, 0.09], "pad", MID, round=0.03), prism(0.04, [[-0.08, 0.18], [0.08, 0.18], [0.11, 0.5], [-0.11, 0.5]], [0, 0.1, 0.15], "graphite", NEAR, round=0.015),
            rod(0.012, [[0, 0.1, 0.52], [0, 0.26, 0.42]], [0, 0, 0], "trim"), strip(0.12, 0.84, ["0 - rg * tan(tn / 2)", 0.02, "0 - 0.02"], "bulbs_white", MID)]


def harness():
    """A padded U that comes down over the shoulders, hinged behind them, with handles."""
    path = [[-0.15, 0.93, 0.04], [-0.155, 1.0, 0.16], [-0.15, 0.86, 0.32], [-0.14, 0.42, 0.36], [-0.09, 0.26, 0.37], [0.09, 0.26, 0.37], [0.14, 0.42, 0.36], [0.15, 0.86, 0.32], [0.155, 1.0, 0.16], [0.15, 0.93, 0.04]]
    return [tube(0.045, path, [0, 0, 0], "guard", MID, bend=0.06), rod(0.013, [["-0.15", 0.74, 0.35], ["-0.13", 0.72, 0.44], ["-0.13", 0.58, 0.45], ["-0.145", 0.55, 0.36]], [0, 0, 0], "steel", sides_=3), rod(0.013, [["0.15", 0.74, 0.35], ["0.13", 0.72, 0.44], ["0.13", 0.58, 0.45], ["0.145", 0.55, 0.36]], [0, 0, 0], "steel", sides_=3), box(0.36, 0.09, 0.09, [0, 0.88, 0.04], "steel", NEAR, round=0.01)]


def gondola():
    """The ring: a pan below, a polished band behind the seats, the seats, and a crown of flaring panels, one to a seat, with bulbs along its rim."""
    place = dict(y="ys", id="drop")
    turned_ = lambda pts, m, lv=MID: {**lathe(pts, [0, "ys", 0], m, lv), "moves": "drop"}
    out = [turned_([["ri", -0.88], ["ri + 0.2", -0.9], ["rg - 0.02", -0.7], ["rg + 0.04", -0.66], ["rg + 0.04", -0.54], ["rg - 0.1", -0.52]], "trim"), turned_([["rg - 0.09", -0.54], ["rg - 0.09", 1.36]], "mirror_clean"), turned_([["rg - 0.09", 1.28], ["rg + 0.05", 1.28], ["rg + 0.05", 1.38], ["ri", 1.38]], "trim"), turned_([["ri", 1.38], ["ri", -0.88]], "graphite", MID),
           turned_([["ri", -0.88], ["rg", -0.62], ["rg + 0.5", -0.1], ["rg + 0.2", 0.1], ["rg", 1.38], ["rg + 0.72", 2.08], ["ri", 1.38]], "seat", FAR)]
    out += ringed("n_", "k * tn", "rg", seat(), **place)
    # crown panels: a trapezium that leans out, a frame of ribs, arrows that point down
    A, high = 45, 0.95  # how far the panels lean out, and how long they are
    over_, top = high * si(A), 1.36 + high * co(A)
    wide = lambda up: f"(rg + 0.05 + {round(up * si(A), 4)}) * tan(tn / 2)"  # half the width of a panel so far up its slope
    flare = dict(turn=[A, 0, 0])
    pan = [[f"0 - {wide(0)}", 0], [wide(0), 0], [wide(high), high], [f"0 - {wide(high)}", high]]
    lean = lambda up, off: [0, round(1.36 + up * co(A) - off * si(A), 4), round(0.05 + up * si(A) + off * co(A), 4)]  # a point of the panel: so far up, so far out of it
    arrow = lambda a, b, t: [[0, -t], [a, b - t], [a, b], [0, 0], [-a, b], [-a, b - t]]
    out += ringed("n_", "k * tn", "0 + rg", [prism(0.03, pan, lean(0, 0), ["seat", "trim"], MID, pick="k", **flare), *[prism(0.02, arrow(0.21 - 0.03 * q, 0.2 - 0.03 * q, 0.1), lean(0.27 + 0.21 * q, 0.026), ["board", "metal"], NEAR if q else MID, pick="k", **flare, **({"when": "n_ < 17"} if q == 2 else {})) for q in range(3)], strip("rim", 0.12, [0, round(top - 0.05, 3), round(over_ + 0.08, 3)], ["bulbs_warm", "bulbs_red"], MID, pick="k"), box("rim + 0.06", 0.17, 0.03, [0, round(top - 0.075, 3), round(over_ + 0.05, 3)], "board", NEAR)], **place)
    out += ringed("n_", "(k + 0.5) * tn", "rg / cos(tn / 2)", [bar(0.02, [[0, 1.37, 0.05], [0, round(top, 3), f"{over_ + 0.03:.3f} / cos(tn / 2)"]], [0, 0, 0], "metal", NEAR), bar(0.018, [[0, 1.4, "0.1 - rg + ri"], [0, round(top - 0.1, 3), f"{over_ - 0.05:.3f} / cos(tn / 2)"]], [0, 0, 0], "steel", NEAR, when="n_ < 17")], **place)
    # what runs on the rails, and the eye the catch car takes hold of
    out += ringed(4, "k * 90", "tw / 2", [box(0.42, 0.34, 0.1, [0, "j == 0 ? -0.82 : 1.0", 0.34], "steel", NEAR, count=2), box(0.03, 0.2, 0.14, ["(j % 2 == 0 ? -1 : 1) * 0.075", "j < 2 ? -0.75 : 1.07", 0.26], "steel", NEAR, count=4), across(ngon(0.09, 10), 0.1, [0, "j == 0 ? -0.65 : 1.17", 0.235], "rubber", NEAR, count=2), across([[-0.14, 0], [0.14, 0], [0.1, 0.34], [0, 0.42], [-0.1, 0.34]], 0.06, [0, 1.4, 0.4], "guard", MID)], **place)
    return out


def catch_car():
    """The hoist's carriage, waiting under the crown: a frame round the tower and four hooks."""
    y = "ht - 0.75"
    return [ringed(4, "k * 90", "tw / 2 + 0.36", [box("tw + 0.86", 0.2, 0.14, [0, 0, 0], "trim", MID), box("tw + 0.86", 0.08, 0.1, [0, 0.42, 0], "trim", NEAR), box(0.1, 0.34, 0.08, ["(j == 0 ? -1 : 1) * tw * 0.42", 0.14, 0], "trim", NEAR, count=2), across([[0.05, 0.1], [0.05, -0.14], [0.0, -0.22], [-0.09, -0.24], [-0.14, -0.16], [-0.1, -0.13], [-0.05, -0.17], [-0.02, -0.12], [-0.05, 0.1]][::-1], 0.08, [0, 0, 0.04], "guard", NEAR), box(0.3, 0.24, 0.22, [0, 0.1, 0], "steel", NEAR)], y=y)]


# ------------------------------------------------------------------ the crown
def crown():
    """At the top: a gallery with its rail, FREE FALL on two sides and a star on the others, ribs of bulbs that close in a ball under a flag, floodlights."""
    out = [lathe([[0.4, -0.14], [1.66, -0.1], [1.7, 0.0], [1.7, 0.06], [0.3, 0.06]], [0, "ht", 0], "trim", MID), box("tw + 0.1", 0.9, "tw + 0.1", [0, "ht + 0.06", 0], "metal", FAR)]
    out += ringed(10, "k * 36", "1.62", [bar(0.02, [[0, 0.05, 0], [0, 0.32, 0]], [0, 0, 0], "metal", NEAR), strip(0.6, 0.12, [0, -0.08, 0.085], ["bulbs_warm", "bulbs_red"], MID, pick="k")], y="ht")
    out += [lathe([[1.6, 0.3], [1.64, 0.3], [1.64, 0.34], [1.6, 0.34]], [0, "ht", 0], "metal", MID), prism(0.16, ngon(1.7, 8, 22.5), [0, "ht", 0], "trim", FAR, turn=[90, 0, 0])]
    # the name, on boards that lean out a little
    lines = ringed(2, "k * 180", "1.24", [prism(0.08, [[-1.32, 0], [1.32, 0], [1.32, 2.12, 0, 0.16], [-1.32, 2.12]], [0, 0.35, 0], "letters", ALL), prism(0.05, [[-1.4, -0.08], [1.4, -0.08], [1.4, 2.18, 0, 0.16], [-1.4, 2.18]], [0, 0.35, -0.05], "trim", MID), strip(2.52, 0.12, [0, 0.38, 0.055], "bulbs_red", MID), box(0.44, 0.76, 0.03, ["(j % 4 - 1.5) * 0.59", "j < 4 ? 1.58 : 0.6", 0.06], "enamel_cream", FAR, count=8, hide="back top bottom"), *lamps("FREE", 1.56, 0.065, "seat"), *lamps("FALL", 0.58, 0.065, "seat")], y="ht")
    star = [[round((0.62 if q % 2 == 0 else 0.26) * co(90 + q * 36), 4), round((0.62 if q % 2 == 0 else 0.26) * si(90 + q * 36), 4)] for q in range(10)]
    out += lines + ringed(2, "k * 180 + 90", "1.24", [prism(0.08, [[-1.2, 0], [1.2, 0], [1.2, 2.12], [-1.2, 2.12]], [0, 0.35, 0], "letters", ALL), prism(0.05, star, [0, 1.4, 0.06], "trim", MID), prism(0.03, [[round(a * 0.6, 4), round(b * 0.6, 4)] for a, b in star], [0, 1.4, 0.095], "seat", NEAR), strip(2.28, 0.12, [0, 0.39, 0.055], "bulbs_red", MID), strip(2.28, 0.12, [0, 2.31, 0.055], "bulbs_red", MID)], y="ht")
    out.append(box(2.4, 0.06, 2.4, [0, "ht + 2.48", 0], "metal", MID))
    # ribs: from the boards out, up and in again
    rib = [(0.55 + 0.95 * si(12 + q * 18) ** 0.9 - 0.42 * (q / 9) ** 3, 2.54 + 2.0 * (1 - co(q * 20)) / 2) for q in range(10)]
    line = [[0, round(b, 4), round(a, 4)] for a, b in rib]
    out += ringed(8, "k * 45 + 22.5", "0", [along(line, [0, -0.3, 1], 0.09, "metal", MID), along(line[::3], [0, -0.3, 1], 0.09, "bulb_rose", FAR), along([[x, round(b_ + 0.012 * si(q * 20 - 90), 4), round(z + 0.012, 4)] for q, (x, b_, z) in enumerate(line)], [0, -0.3, 1], 0.06, ["bulbs_red", "bulbs_warm"], MID, True, pick="k")], y="ht")
    out += [lathe([[0, 0], [0.62, 0.02], [0.62, 0.1], [0.3, 0.2], [0.1, 0.36], [0, 0.38]], [0, "ht + 4.5", 0], "trim", NEAR), cyl(0.03, "h - ht - 4.5", [0, "ht + 4.5", 0], "galvanised", ALL), ball(0.09, [0, "h - 0.09", 0], "neon_pink", NEAR, when="lit"), ball(0.09, [0, "h - 0.09", 0], "trim", NEAR, when="!lit"), prism(0.012, [[0.03, 0], [0.5, 0.05], [1.0, 0.02], [1.0, 0.42], [0.5, 0.45], [0.03, 0.4]], [0, "h - 0.62", 0], "seat", ALL)]
    out += ringed(4, "k * 90 + 45", "1.42", [box(0.34, 0.26, 0.16, [0, 0.62, 0.08], "graphite", NEAR, turn=[28, 0, 0]), box(0.28, 0.2, 0.012, [0, 0.62, 0.17], "bulb_warm", NEAR, turn=[28, 0, 0], when="lit"), box(0.06, 0.5, 0.06, [0, 0.1, 0], "metal", NEAR)], y="ht")
    return out


# ------------------------------------------------------------------ deck, fence, stairs, booth
IN, OUT, CAB = "0", "2", "(nb - 2)"  # the bays of the fence: way in, way out, booth
T = 0.27
opened = f"(k == {IN} || k == {OUT} || k == {CAB})"


def deck():
    """A round deck of plate on a skirt in two colours, a fence with wavy bars, posts with bulbs on three faces and a floodlight, two flights of stairs."""
    out = [cyl("rd", 0.08, [0, "dk - 0.08", 0], "plate", ALL), lathe([["rd - 0.02", -0.11], ["rd + 0.05", -0.11], ["rd + 0.05", 0.01], ["rd - 0.06", 0.012]], [0, "dk", 0], "trim", MID), cyl("rd - 0.05", "dk - 0.1", [0, 0, 0], "panel", FROM_MID, hide=None)]
    long = "(2 * rd * sin(tb / 2))"
    out += ringed("nb", "k * tb", "rd * cos(tb / 2) - 0.03", [box(f"{long} - 0.01", "dk - 0.1", 0.03, [0, 0, 0], ["panel", "seat"], NEAR, pick="k", hide="back top bottom"), prism(0.02, [[0, -0.34], [0.3, 0], [0, 0.34], [-0.3, 0]], [0, "dk / 2 - 0.05", 0.02], ["trim", "board"], NEAR, pick="k"), prism(0.02, [[0, -0.18], [0.16, 0], [0, 0.18], [-0.16, 0]], [0, "dk / 2 - 0.05", 0.034], ["seat", "panel"], NEAR, pick="k")])
    # fence: a tube frame with eased corners, bars that swing outwards half way up
    w = f"({long} * 0.985 - 0.2)"
    frame = [[f"{w} * {s} {'+' if s * e < 0 else '-'} {abs(e)}", y, 0] for s, e, y in ((-0.5, 0, 0.12), (-0.5, 0, 1.0), (-0.5, 0.1, 1.12), (0.5, 0.1, 1.12), (0.5, 0, 1.0), (0.5, 0, 0.12))]
    many, bars = 10, []
    for q in range(many):
        x = f"{w} * {(q + 1) / (many + 1) - 0.5:.4f}"
        bars += [[x, y, z] for y, z in ((0.16, 0), (0.42, 0.0), (0.66, 0.09), (1.11, 0))][:: 1 if q % 2 == 0 else -1]
    fence = [rod(0.021, [*frame, frame[0]][:7], [0, 0, 0], "tubes", MID), rod(0.011, bars, [0, 0, 0], "tubes", NEAR, sides_=3), box(f"{w}", 0.04, 0.03, [0, 1.09, 0], "tubes", FAR)]
    out += [{**p, "when": f"!{opened}"} for p in ringed("nb", "k * tb", "(rd - 0.1) * cos(tb / 2)", fence, y="dk")]
    # posts
    post = [box(0.07, 1.16, 0.07, [0, 0, 0], "metal", MID)]
    out += ringed("nb", "(k + 0.5) * tb", "rd - 0.1", post, y="dk")
    mast = [box(0.14, 2.9, 0.14, [0, 0, 0], "board", ALL, hide="bottom"), strip(0.12, 1.44, [0, 1.38, 0.085], ["bulbs_red", "bulbs_warm", "bulbs_green", "bulbs_blue"], MID, pick="k"), *[{**strip(0.12, 1.44, [f"{s} * 0.085", 1.38, 0], ["bulbs_red", "bulbs_warm", "bulbs_green", "bulbs_blue"], NEAR, pick="k"), "turn": [0, s * 90, 0]} for s in (1, -1)], box(0.36, 0.26, 0.18, [0, 2.94, -0.02], "graphite", MID, turn=[22, 180, 0]), box(0.3, 0.2, 0.012, [0, 2.93, -0.115], "bulb_warm", NEAR, turn=[22, 180, 0], when="lit")]
    out += ringed("nb / 2", "(2 * k + 0.5) * tb", "rd - 0.24", mast, y="dk")
    # stairs, their rails, and the boards over them
    step_ = f"dk * (1 - (j + 1) / (nt + 1)) - 0.035"
    end = f"{T} * nt"
    flight = [box(1.1, 0.035, T + 0.02, [0, step_, f"0.06 + {T} * (j + 0.5)"], "plate", MID, count="nt", faces=dict(front="safety_yellow")),
              across([[-0.02, -0.3], [f"{end} - 0.14", "0.004 - dk"], [f"{end} + 0.06", "0.004 - dk"], [f"{end} + 0.06", "0.02 - dk + dk / (nt + 1)"], [-0.02, -0.02]], 0.045, [f"{side} * 0.58", "dk", 0.06], "metal", MID, count=2)]
    flight += [rod(0.022, [[0, f"dk + {y}", -0.04], [0, f"dk / (nt + 1) + {y}", f"{end} + 0.06"], [0, low, f"{end} + 0.11"]], [f"{side} * 0.58", 0, 0], "tubes", MID, count=2) for y, low in ((0.52, "dk / (nt + 1) + 0.22"), (0.98, 0.03))]
    flight += [box(0.12, 2.75, 0.12, [f"{side} * 0.66", 0, f"{end} + 0.12"], "board", MID, count=2), strip(0.12, 1.44, [f"{side} * 0.66", 0.84, f"{end} + 0.19"], "bulbs_red", MID, count=2)]
    out += ringed(2, f"(k == 0 ? {IN} : {OUT}) * tb", "rd", flight)
    for q, (text, bay) in enumerate((("ENTER", IN), ("EXIT", OUT))):
        out += ringed(1, f"{bay} * tb", f"rd + {end} + 0.12", [box(1.62, 0.64, 0.08, [0, 2.36, 0.1], "letters", ALL, round=0.01), strip(1.56, 0.12, [0, 2.85, 0.15], "bulbs_warm", MID), strip(1.56, 0.12, [0, 2.39, 0.15], "bulbs_warm", MID), *painted(text, 0.23, 2.565, 0.145, "enamel_cream")])
    leaf = f"({long} - 0.32)"
    gate = [rod(0.02, [[f"0 - {leaf} / 2", 0.12, 0], [f"{leaf} / 2", 0.12, 0], [f"{leaf} / 2", 1.06, 0], [f"0 - {leaf} / 2", 1.06, 0], [f"0 - {leaf} / 2", 0.12, 0]], [0, 0, 0], "trim", MID), box(f"{leaf} - 0.1", 0.6, 0.02, [0, 0.3, 0], "panel", MID)]
    out += ringed(2, f"(k == 0 ? {IN} : {OUT}) * tb", "(rd - 0.1) * cos(tb / 2)", gate, y="dk", id="gate")
    a, r = f"((i == 0 ? {IN} : {OUT}) * tb)", "((rd - 0.1) * cos(tb / 2))"
    return out, dict(id="gate", name=two("Portões", "Gates"), kind="hinge", each=2, axis=[0, 1, 0], at=[f"{r} * sin{a} - {leaf} / 2 * cos{a}", 0, f"{r} * cos{a} + {leaf} / 2 * sin{a}"], open=86, seconds=1.4)


def booth():
    """The operator's cab at the edge of the deck: a rounded body, slanting glass on three sides, a desk, a roof that stands out with bulbs along it."""
    sect = [[-0.72, 0], [0.72, 0], [0.78, 0.1], [0.78, 0.86], [-0.72, 0.86]]
    glass = "glass_tint"
    parts = [box(1.7, "dk", 1.6, [0, "0 - dk", 0], "panel", ALL, hide="bottom top"), box(1.76, 0.06, 1.66, [0, -0.05, 0], "trim", NEAR), across(sect, 1.6, [0, 0.01, 0], "seat", ALL, round=0.03), box(1.64, 0.1, 0.03, [0, 0.62, 0.785], "trim", NEAR), box(1.64, 0.05, 1.54, [0, 0.87, 0.02], "board", MID),
             {**box(1.5, 1.24, 0.012, [0, 0.88, 0.86], glass, MID), "turn": [8, 0, 0]}, box(0.012, 1.2, 1.3, [f"{side} * 0.76", 0.92, 0.02], glass, MID, count=2), bar(0.035, [[0, 0.9, 0.76], [0, 2.14, 0.94]], [f"{side} * 0.76", 0, 0], "metal", MID, count=2), bar(0.035, [[0, 0.9, -0.68], [0, 2.14, -0.68]], [f"{side} * 0.76", 0, 0], "metal", MID, count=2),
             across([[-0.86, 0], [1.16, 0], [1.2, 0.08], [1.14, 0.2], [-0.8, 0.26], [-0.86, 0.2]], 1.96, [0, 2.12, 0], "trim", ALL, round=0.03), strip(1.92, 0.12, [0, 2.14, 1.19], "bulbs_warm", MID), box(1.3, 0.12, 0.36, [0, 0.92, 0.48], "graphite", NEAR, taper=0.9), box(0.06, 0.04, 0.06, ["(j - 1.5) * 0.2", 1.03, 0.5], ["signal_green", "signal_amber", "signal_red", "neon_blue"], NEAR, count=4, pick="j"), box(0.42, 0.6, 0.1, [0, 0.9, -0.3], "pad", NEAR, round=0.03), prism(0.02, [[0, -0.22], [0.2, 0.06], [0.08, 0.06], [0.08, 0.26], [-0.08, 0.26], [-0.08, 0.06], [-0.2, 0.06]], [0, 0.32, 0.79], "board", NEAR), box(1.5, 1.2, 1.3, [0, 0.9, 0], "glass_smoke", FAR)]
    return ringed(1, f"{CAB} * tb", "rd + 0.72", parts, y="dk")


# ------------------------------------------------------------------ the whole
FIXED = dict(rail="steel_brushed", board="enamel_cream", letters="enamel_night", pad="plastic_black", plate="galvanised", tubes="galvanised")  # the colours that are no parameter, under their working names
SUMS = dict(tw="clamp(h * 0.036, 1.4, 2)", ri="tw * 0.7071 + 0.28", n_="n_seats", tn="360 / n_", rg="max(ri + 0.22, n_ * 0.72 / 6.2832)", rd="max(w / 2 - 2.05, rg + 2)", dk="1.05", y0="dk + 0.75", ys="dk + 1.03", ht="h - 6.05", ns="round((ht - y0) / 6.2)", sh="(ht - y0) / ns", travel="ht - 0.75 - 0.3 - (ys + 1.82)", nf="max(2, round(travel * 0.38 / 2.6))", fh="travel * 0.38 / nf",
            nb="2 * round(3.1416 * rd / 2)", tb="360 / nb", nt="round(dk / 0.17) - 1", rim="floor(2 * (rg + 0.75) * tan(tn / 2) / 0.12 - 0.3) * 0.12", rise="3", rest_="2.5", vmax="sqrt(rise * rise + 19.6 * travel * 0.6)", stop_="(vmax * vmax - rise * rise) / (2 * travel * 0.4)", beat="travel / rise + rest_ + (vmax - rise) * (1 / 9.8 + 1 / stop_)")


def ride():
    deck_, opening = deck()
    a = "(i * tn)"
    parts = flat_list([tower(), gondola(), ringed("n_", "k * tn", "rg", harness(), y="ys", id="hold"), catch_car(), crown(), deck_, booth()])
    swap = lambda m: [swap(q) for q in m] if isinstance(m, list) else FIXED.get(m, m)
    return recipe("drop_tower", "Drop tower", "Market sizes: travelling towers are about 40 m high with 12 seats; fixed ones run from 25 to over 100 m with 12 to 40 seats; they rise by cable at 2 to 4 m/s, rest, fall free over some 60 % of the way and are braked by magnets", ["2 * rd + 4.1", "h", "2 * rd + 4.1"],
        [length("w", "Diâmetro da área", "Diameter of the ground", 13.6, 12.5, 19, "r"), length("h", "Altura", "Height", 40, 25, 60, "y"), count("n_seats", "Lugares na gôndola", "Seats in the ring", 12, 12, 24), switch("lit", "Luzes", "Lights", True),
         PAINT("metal", "Torre", "Tower", "enamel_purple"), PAINT("seat", "Gôndola", "Gondola", "enamel_orange"), PAINT("trim", "Segunda cor", "Second colour", "enamel_yellow"), PAINT("guard", "Travas de ombro", "Shoulder harness", "enamel_red"), PAINT("panel", "Saia do tablado", "Deck skirt", "enamel_purple")],
        [{**p, "material": swap(p["material"])} for p in parts], SUMS, over=0.12, loose=True, clear=dict(front=2),
        moving=[dict(id="drop", name=two("Subir e cair", "Rise and drop"), kind="track", axis=[1, 0, 0], at=[0, 0, 0], start=0, span=0.02, path=[[0, 0, 0], [0, "travel", 0], [0, 0, 0]], open="2 * travel", seconds="beat", loop=True, fall=True, level=True, slow="rise", hold="rest_", brake="stop_"),
                dict(id="hold", name=two("Travas", "Harnesses"), kind="hinge", each="n_", axis=[f"cos{a}", 0, f"0 - sin{a}"], on="drop", at=[f"(rg + 0.04) * sin{a}", "ys + 0.92", f"(rg + 0.04) * cos{a}"], open=-78, seconds=1.4, say=dict(pt=["Abrir travas", "Travar"], en=["Release", "Lock"])), opening],
        lights=[dict(at=["(rd - 0.5) * sin(i * 90 + 11)", "dk + 2.8", "(rd - 0.5) * cos(i * 90 + 11)"], count=4, lumens=3600, kelvin=3000, when="lit"), dict(at=[0, "ht + 0.4", "4.2 * cos(i * 180)"], count=2, lumens=3500, kelvin=3000, when="lit"), dict(at=["(rg + 1.6) * sin(i * 180 + 30)", "ys + 0.6", "(rg + 1.6) * cos(i * 180 + 30)"], moves="drop", count=2, lumens=1800, kelvin=4200, when="lit")],
        anchors=[anchor("ride", "sit", [f"(rg + 0.26) * sin{a}", "ys", f"(rg + 0.26) * cos{a}"], a, count="n_"), anchor("way_in", "stand", [0, "dk", "rd - 0.7"], 180), anchor("operator", "hand", [f"(rd + 0.5) * sin({CAB} * tb)", "dk + 1", f"(rd + 0.5) * cos({CAB} * tb)"], f"{CAB} * tb + 180")],
        facts=[fact("seats", "Lugares", "Seats", "n_"), fact("fall", "Altura da queda", "Drop", "travel", "m"), fact("speed", "Velocidade máxima", "Top speed", "vmax * 3.6", "km/h"), fact("height", "Altura", "Height", "h", "m")])


if __name__ == "__main__":
    save(ride())
