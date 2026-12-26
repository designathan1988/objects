"""city.rides, the ghost train: a haunted house with two towers, a porch behind arches where little cars for two come out at one door and go in at the
other, and figures that move. The cars run on one closed line, most of it inside; it is told below as stretches, straight or bent, each from the last.
What is written on it is in English. Usage: python tools/families/ride_ghost_train.py"""
import math

from facade import S
from lib import *

PAINT = lambda id, pt, en, d, when=None: stuff(id, pt, en, d, "paint metal", when)
rad, deg = math.radians, math.degrees
co, si = (lambda a: math.cos(rad(a))), (lambda a: math.sin(rad(a)))
num = lambda v: f"{v:.4f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)
zero = lambda v: num(v) in ("0", "-0", "")
plus = lambda *t: " + ".join(f"({num(q)})" for q in t if not zero(q)) or "0"
FIELDS = ("shape", "let", "size", "points", "path")
order = lambda q: {key: q[key] for key in (*FIELDS, *[c for c in q if c not in FIELDS]) if key in q}

# ------------------------------------------------------------------ the line the cars follow
R, U = 1.5, 0.85  # radius of the quarter turns, and of the turns inside
MOST = 12  # cars at most
# (length of a straight, or degrees of a turn and its radius). It begins in the way out, heading for the front (+z); degrees run from +z towards +x
LINE = [("zr",), (90, R), ("2 * (xd - 1.5)",), (90, R), ("zr",), ("deep - 1.5",), (90, R), ("back",), (180, U), ("fold",), (-180, U), ("ahead",), (90, R), ("deep - 4 * 0.85 - 1.5",)]
SPEED = 1.1


def stretches():
    """The sums that say where each stretch begins (s, x, z), and what is known of it beforehand: its heading at the start, its turn."""
    sums, told, s, x, z, h = {}, [], "0", "0 - xd", "0", 0
    for q, t in enumerate(LINE):
        sums |= {f"s{q}": s, f"x{q}": x, f"z{q}": z}
        if len(t) == 1:
            told.append((h, 0, 0, t[0]))
            s, x, z = f"s{q} + {t[0]}", plus(f"x{q}", f"({t[0]}) * {si(h):.0f}"), plus(f"z{q}", f"({t[0]}) * {co(h):.0f}")
        else:
            turn_, r = t
            way = 1 if turn_ > 0 else -1
            told.append((h, turn_, r, None))
            s, x, z = f"s{q} + {abs(rad(turn_)) * r:.5f}", f"x{q} + {r * way * (co(h) - co(h + turn_)):.4f}", f"z{q} + {r * way * (si(h + turn_) - si(h)):.4f}"
            h = (h + turn_) % 360
    return {**sums, "whole": s}, told


STARTS, TOLD = stretches()


def along(first, last, aside=0.0, fine=15):
    """The points of the line from stretch `first` to `last`, so far to its left."""
    out = []
    for q in range(first, last + 1):
        h, turn_, r, long = TOLD[q]
        spot = lambda a, dx, dz: [plus(f"x{q}", dx, round(aside * co(a), 4)), plus(f"z{q}", dz, round(-aside * si(a), 4))]
        if long:
            out += ([] if out else [spot(h, 0, 0)]) + [spot(h, f"({long}) * {si(h):.0f}", f"({long}) * {co(h):.0f}")]
        else:
            way, many = (1 if turn_ > 0 else -1), round(abs(turn_) / fine)
            for k in range(0 if not out else 1, many + 1):
                a = h + turn_ * k / many
                out.append(spot(a, round(r * way * (co(h) - co(a)), 4), round(r * way * (si(a) - si(h)), 4)))
    return out


def stands():
    """Where every car waits: half a gap past the way out, then one gap after the other. (x, z, heading) for each."""
    out = {}
    for c in range(MOST):
        s, x, z, h = f"({c + 0.5} * gap)", "0", "0", "0"
        for q in reversed(range(len(LINE))):
            a, turn_, r, _ = TOLD[q]
            far = f"({s} - s{q})"
            if r:
                way = 1 if turn_ > 0 else -1
                now = f"{a} + {far} * {57.29578 / r * way:.5f}"
                here = (f"x{q} + {r * way} * ({co(a):.0f} - cos({now}))", f"z{q} + {r * way} * (sin({now}) - {si(a):.0f})", now)
            else:
                here = (plus(f"x{q}", f"{far} * {si(a):.0f}" if abs(si(a)) > 0.5 else "0"), plus(f"z{q}", f"{far} * {co(a):.0f}" if abs(co(a)) > 0.5 else "0"), str(a))
            x, z, h = [new if q == len(LINE) - 1 else f"{s} < s{q + 1} ? {new} : {old}" for new, old in zip(here, (x, z, h))]
        out |= {f"cx{c}": x, f"cz{c}": z, f"ch{c}": h}
    return out


pick_ = lambda name: "".join(f"k < {c + 1} ? {name}{c} : " for c in range(MOST - 1)) + f"{name}{MOST - 1}"


def cars(parts):
    """Parts of one car (x to its right, z ahead), drawn where each car waits."""
    out = []
    for p in flat_list([parts]):
        q, m, own = dict(p), p.get("count", 1), {l["id"]: l["is"] for l in p.get("let", [])}
        (x, y, z), (tx, ty, tz) = p["at"], p.get("turn", [0, 0, 0])
        assert zero(tz)
        q["let"] = lets(**(dict(k="i") if m == 1 else dict(k=f"floor(i / {m})", j=f"i % {m}")), px=pick_("cx"), pz=pick_("cz"), a_=pick_("ch"), **({} if zero(x) and zero(z) else dict(sa="sin(a_)", ca="cos(a_)")), **own)
        q["at"] = [plus("px", 0 if zero(x) else f"({num(x)}) * ca", 0 if zero(z) else f"({num(z)}) * sa"), y, plus("pz", 0 if zero(x) else f"0 - ({num(x)}) * sa", 0 if zero(z) else f"({num(z)}) * ca")]
        q["turn"], q["count"], q["moves"] = [tx, plus("a_", ty), 0], "nc" if m == 1 else f"nc * {m}", "car"
        out.append(order(q))
    return out


# ------------------------------------------------------------------ small things
def rod(r, path, at, m, lv=NEAR, sides_=4, **k):
    return part("tube", m, lv, at, points=[[-r, -r], [r, -r], [r, r], [-r, r]] if sides_ == 4 else [[-r, round(-r * 0.6, 4)], [r, round(-r * 0.6, 4)], [0, round(r * 1.1, 4)]], path=path, **k)


side = "(i == 0 ? -1 : 1)"
sd = "(j == 0 ? -1 : 1)"
lit = lambda parts: [{**p, "when": "lit"} for p in flat_list([parts])]
ngon = lambda r, many, first=0: [[round(r * co(first + q * 360 / many), 4), round(r * si(first + q * 360 / many), 4)] for q in range(many)]
across = lambda points, wide, at, m, lv=MID, **k: prism(wide, points, at, m, lv, turn=[0, -90, 0], **k)  # an outline (ahead, up) drawn from side to side
disc = lambda points, at, m, lv=MID, **k: lathe(points, at, m, lv, turn=[90, 0, 0], **k)


def strip(w, h, at, m, lv=MID, **k):
    """Rows of bulbs that look to +z, w and h in steps of 12 cm, `at` the middle of their foot: a bulb stands at every 12 cm of the outline's own measures."""
    x = round(at[0] + 0.06 - w / 2, 4) if isinstance(w, (int, float)) and isinstance(at[0], (int, float)) else f"{at[0]} + 0.06 - ({w}) / 2"
    e, f = (round(v - 0.06, 4) if isinstance(v, (int, float)) else f"{v} - 0.06" for v in (w, h))
    return prism(0.03, [[-0.06, -0.06], [e, -0.06], [e, f], [-0.06, f]], [x, plus(at[1], 0.06), at[2]], m, lv, fit=True, when="lit", **k)


def band(line, at, half, m, lv=MID, bulbs=False, **k):
    """A band that follows a line (x, y; numbers) and looks to +z: strokes, edges. With bulbs its outline begins in the middle of the face and is 36 cm round."""
    dx, dy = line[1][0] - line[0][0], line[1][1] - line[0][1]
    deep = 0.06
    pts = ([(0, 0)] if bulbs else []) + [(half, 0), (half, -deep), (-half, -deep), (-half, 0)]  # (across, out)
    if abs(dy) / math.hypot(dx, dy) > 0.95:
        pts = [(a * (1 if dy > 0 else -1), b) for a, b in pts]
    else:
        pts = [(b * (1 if dx > 0 else -1), a) for a, b in pts]
    if sum(pts[q - 1][0] * pts[q][1] - pts[q][0] * pts[q - 1][1] for q in range(len(pts))) < 0:
        pts = [pts[0], *pts[1:][::-1]]
    return part("tube", m, lv, at, points=[[round(a, 4), round(b, 4)] for a, b in pts], path=[[round(a, 4), round(b, 4), 0] for a, b in line], **({"fit": True, "when": "lit"} if bulbs else {}), **k)


def spun(parts, x, y, z, roll=0, size=1.0, **more):
    """Parts drawn about their own middle, facing +z, set down at a place, larger or smaller, rolled about z."""
    out = []
    for p in flat_list([parts]):
        q, f = dict(p), lambda v: round(v * size, 4) if isinstance(v, (int, float)) else f"({v}) * {size}"
        px, py, pz = p["at"]
        half = p["size"][1] / 2 if p["shape"] in ("box", "cyl", "puff") else 0
        ax, ay = (px * co(roll) - (py + half) * si(roll), px * si(roll) + (py + half) * co(roll) - half) if roll else (px, py)
        q["at"] = [plus(x, f(ax)), plus(y, f(ay)), plus(z, f(pz))]
        for key in ("size", "points", "path"):
            if key in q:
                q[key] = [f(v) for v in q[key]] if key == "size" else [[f(v) for v in pt] for pt in q[key]]
        for key in ("radius", "round", "bend"):
            if key in q:
                q[key] = f(q[key])
        if roll:
            tx, ty, tz = p.get("turn", [0, 0, 0])
            assert (tx, ty) == (0, 0) or p["shape"] in ("lathe", "ball")
            q["turn"] = [tx, ty, tz + roll]
        out.append({**q, **more})
    return out


# ------------------------------------------------------------------ the house
STONES = 11


def by(k, r, more=0.0):
    """k times a radius, a number or a sum's name, plus something."""
    return round(k * r + more, 4) if isinstance(r, (int, float)) else f"{k:.4f} * {r} + {more:.4f}"


def arch(x, foot, r, tall, m="glow", lv=NEAR, z=0.2):
    """Stones round an opening: jambs up to where the half circle begins, then a ring of wedges."""
    ring, w_ = f"(180 * (j + 0.5) / {STONES})", math.pi / STONES / 2
    out = [prism(0.34, [[-0.17, by(-w_, r, 0.009)], [0.2, by(-w_, r, 0.014 - 0.36 * w_)], [0.2, by(w_, r, 0.36 * w_ - 0.014)], [-0.17, by(w_, r, -0.009)]], [f"{x} + ({r} + 0.17) * cos{ring}", f"{foot} + {tall} + ({r} + 0.17) * sin{ring}", z], m, lv, count=STONES, let=dict(j="i"), turn=[0, 0, ring], round=0.006)]
    many = max(2, round(tall / 0.42))
    out.append(box("0.34 + 0.05 * (floor(i / 2) % 2)", round(tall / many - 0.02, 4), 0.32, [f"{x} + (i % 2 == 0 ? -1 : 1) * ({r} + 0.17)", f"{foot} + {tall / many:.4f} * floor(i / 2) + 0.01", z], m, lv, count=2 * many, round=0.006))
    curve = lambda more, turns: [[by(co(a), r, more * co(a)), by(si(a), r, tall + more * si(a))] for a in turns]
    out.append(prism(0.3, [[by(1, r, 0.34), 0], *curve(0.34, range(0, 200, 20)), [by(-1, r, -0.34), 0], [by(-1, r), 0], *curve(0.0, range(180, -20, -20)), [by(1, r), 0]], [x, foot, z], m, FROM_MID))
    return out


def hole(x, foot, r, tall):
    """The outline of an arched opening, anticlockwise."""
    return [[plus(x, a), plus(foot, b)] for a, b in ((by(-1, r), 0), (by(1, r), 0), *((by(co(a), r), by(si(a), r, tall)) for a in range(0, 200, 20)))]


DOOR, DTALL = 1.12, 1.4  # half the doorway, and where its arch begins
ARCH, ATALL = "ar", 0.85  # the same for the openings on the balcony


def house():
    """Front wall with its two doorways, upper wall with two arched openings and a stepped top edged with bulbs, body behind, roof."""
    half = "hw"
    out = [prism(0.24, [[f"0 - {half}", 0], [half, 0], [half, "yb - dk"], [f"0 - {half}", "yb - dk"]], [0, "dk", -0.12], "wall", ALL, holes=[hole("xd", 0.01, DOOR, DTALL), hole("0 - xd", 0.01, DOOR, DTALL)])]
    # the upper wall: battlements that climb to a gable in the middle
    top = [(1.0, 2.75), (1.0, 3.2), (0.86, 3.2), (0.86, 2.75), (0.7, 2.75), (0.7, 3.2), (0.56, 3.2), (0.56, 2.9), (0.42, 3.0), (0.42, 3.45), (0.3, 3.45), (0.3, 3.1), (0.0, 4.35)]
    edge = [[f"{half} * {a}", f"{b} * up"] for a, b in top] + [[f"0 - {half} * {a}", f"{b} * up"] for a, b in top[-2::-1]]
    out.append(prism(0.24, [[f"0 - {half}", 0], [half, 0], *edge], [0, "yb", -0.12], "wall", ALL, holes=[hole("xa", 0.32, ARCH, ATALL), hole("0 - xa", 0.32, ARCH, ATALL)]))
    for s in (1, -1):  # bulbs along it, one straight at a time, level or upright
        for (a0, b0), (a1, b1) in zip(top, top[1:]):
            if abs(b0 - b1) < 0.01:
                out.append(strip(f"max(0.12, floor({half} * {a0 - a1:.3f} / 0.12) * 0.12)", 0.12, [f"{s} * {half} * {(a0 + a1) / 2:.3f}", f"yb + {b0} * up - 0.12", 0.02], "bulbs_red", MID))
    slope = "atan2(1.25 * up, 0.3 * hw)"
    out.append(prism(0.05, [["0 - gl / 2", -0.07], ["gl / 2", -0.07], ["gl / 2", 0.07], ["0 - gl / 2", 0.07]], [f"{side} * 0.15 * {half}", "yb + 3.725 * up", 0.02], "glow", MID, count=2, turn=[0, 0, f"0 - {side} * {slope}"], let=dict(gl=f"sqrt(1.5625 * up * up + 0.09 * {half} * {half}) + 0.1")))
    # body: side walls, back, roof, all of board; dark passages behind the doorways, and dark rooms behind the openings above
    body = "(depth - 0.2)"
    out += [box(0.12, "yr - 0.1", body, [f"{side} * (w / 2 - 0.5)", 0.1, f"0 - {body} / 2 - 0.2"], "side", ALL, count=2, fit=True), box("w - 1.12", "yr - 0.1", 0.12, [0, 0.1, "0 - depth"], "side", ALL, fit=True), prism("w - 0.7", [[0, 0], ["depth + 0.1", 0.3], ["depth + 0.1", 0.38], [0, 0.1]], [0, "yr - 0.2", "0 - depth - 0.12"], "side", ALL, turn=[0, -90, 0]), box("w - 1.2", "dk - 0.06", "depth - 0.1", [0, 0.05, "0 - depth / 2"], "dark", MID),
            box("w - 1.2", 0.06, "depth - 0.2", [0, "dk - 0.06", "0 - depth / 2 - 0.05"], "planks", MID), box(0.06, 2.75, "i == 2 ? 1.2 : 1.9", [f"(i % 2 == 0 ? -1 : 1) * xd + (i < 2 ? -1 : 1) * {DOOR + 0.36}", "dk", "i == 2 ? -0.9 : -1.25"], "dark", MID, count=4), box("w - 1.3", "yr - 0.8", 0.04, [0, "dk", "0.1 - depth"], "dark", MID), box(2.8, 0.05, 1.9, [f"{side} * xd", "dk + 2.75", -1.25], "dark", MID, count=2), box("2 * hw", "yr - yb - 0.4", 0.06, [0, "yb + 0.05", -1.3], "dark", MID), box("2 * hw", 0.08, 1.2, [0, "yb - 0.04", -0.7], "planks", MID)]
    # what one sees through the openings: a cold glow, and eyes in the dark
    out += lit([prism(0.02, ngon(0.05, 7), ["(i < 6 ? -1 : 1) * xd + 0.35 * (floor(i / 2) % 3 - 1) + (i % 2 == 0 ? -0.075 : 0.075)", "dk + 1.8 + 0.4 * rand(floor(i / 2))", -2.2], "bulb_lime", NEAR, count=12)])
    return out + arch("xd", "dk", DOOR, DTALL) + arch("0 - xd", "dk", DOOR, DTALL) + arch("xa", "yb + 0.32", ARCH, ATALL) + arch("0 - xa", "yb + 0.32", ARCH, ATALL)


def towers():
    """Two brick towers with stone corners, tall lit windows with things that look out, a cornice, a steep slate roof with an iron crest and a dormer."""
    x, W, D = f"{side} * tc", "tw", 2.3
    kx = "(k == 0 ? -1 : 1) * tc"
    out = [box(W, "yt", D, [x, 0, -0.35], "brick", ALL, count=2, hide="bottom", fit=True), box("tw + 0.3", 0.9, D + 0.3, [x, 0, -0.35], "wall", MID, count=2, hide="bottom", fit=True), box("tw + 0.4", 0.12, D + 0.4, [x, 0.9, -0.35], "stone_", NEAR, count=2, round=0.02), box("tw + 0.3", 0.16, D + 0.3, [x, "yb - 0.1", -0.35], "stone_", MID, count=2, round=0.02), box("tw + 0.5", 0.22, D + 0.5, [x, "yt - 0.12", -0.35], "stone_", MID, count=2, round=0.03), box("tw + 0.84", 0.14, D + 0.84, [x, "yt + 0.1", -0.35], "stone_", MID, count=2, round=0.03), box("tw + 0.5", 0.36, D + 0.5, [x, "yt - 0.12", -0.35], "stone_", FAR, count=2), box(1.0, 1.4, 0.05, ["(i % 2 == 0 ? -1 : 1) * tc", "i < 2 ? yb + 1.0 * up : 1.5", 0.84], "lamp_", FAR, count=4, hide="back"),
           box("0.3 + 0.12 * (floor(i / 4) % 2)", 0.3, "0.42 - 0.12 * (floor(i / 4) % 2)", [f"(floor(i / 2) % 2 == 0 ? -1 : 1) * tc + (i % 2 == 0 ? -1 : 1) * (tw / 2 - 0.1)", "1.1 + 0.42 * floor(i / 4) + (1.1 + 0.42 * floor(i / 4) > yb - 0.45 ? 0.55 : 0)", 0.68], "stone_", NEAR, count="4 * nq", round=0.006),
           box(0.13, 0.26, 0.2, [f"{kx} + (tw / 2 + 0.05) * (j - 4) / 4.4", "yt - 0.38", 0.9], "stone_", NEAR, count=18, let=dict(k="floor(i / 9)", j="i % 9")),
           # roof: a steep lower part that stops at a crest
           box("tw + 0.5", "h - yt - 0.75", D + 0.5, [x, "yt + 0.24", -0.35], "roof", ALL, count=2, taper=0.32, hide="top", turn=[180, 0, 0]), box("0.32 * tw + 0.24", 0.1, 1.26, [x, "h - 0.53", -0.35], "stone_", MID, count=2, round=0.02), box(0.035, 0.3, 0.035, [f"{kx} + (j < 7 ? j - 3 : j - 10) * 0.053 * tw", "h - 0.43", "j < 7 ? 0.2 : -0.9"], "iron", NEAR, count=28, let=dict(k="floor(i / 14)", j="i % 14")), rod(0.02, [["-0.165 * tw", 0, 0.55], ["0.165 * tw", 0, 0.55], ["0.165 * tw", 0, -0.55], ["-0.165 * tw", 0, -0.55], ["-0.165 * tw", 0, 0.55]], [x, "h - 0.28", -0.35], "iron", MID, count=2)]
    # windows: pointed, a cross of iron, warm light, a shape behind; one below, one above on each tower, and one round in the dormer
    point = [[-0.5, 0], [0.5, 0], [0.5, 1.0], [0.44, 1.24], [0.28, 1.46], [0.0, 1.66], [-0.28, 1.46], [-0.44, 1.24], [-0.5, 1.0]]
    big = [[round(a * 1.32, 3), round((b - 0.6) * 1.18 + 0.6, 3)] for a, b in point]
    at = lambda z, up=0: ["(i % 2 == 0 ? -1 : 1) * tc", plus("i < 2 ? yb + 1.0 * up : 1.5", up), z]
    out += [prism(0.12, big, at(0.82), "stone_", MID, count=4, round=0.02), prism(0.06, point, at(0.87), "glass_dark", MID, count=4), prism(0.02, point, at(0.905), "lamp_", MID, count=4, when="lit"), box(0.05, 1.6, 0.04, at(0.925), "iron", NEAR, count=4), box(1.0, 0.05, 0.04, ["(i % 2 == 0 ? -1 : 1) * tc", "(i % 4 < 2 ? yb + 1.0 * up : 1.5) + (i < 4 ? 0.5 : 1.0)", 0.925], "iron", NEAR, count=8), box(1.4, 0.12, 0.26, at(0.9, -0.12), "stone_", NEAR, count=4, round=0.02),
            prism(0.012, [[-0.34, 0.02], [0.34, 0.02], [0.3, 0.42], [0.14, 0.56], [0.17, 0.74], [0.08, 0.88], [0.16, 1.06], [0.0, 0.94], [-0.16, 1.06], [-0.08, 0.88], [-0.17, 0.74], [-0.14, 0.56], [-0.3, 0.42]], ["(i == 0 ? -1 : 1) * tc", "yb + 1.0 * up", 0.921], "iron", NEAR, count=2),
            prism(0.9, [[-0.55, 0], [0.55, 0], [0.55, 0.62], [0, 1.12], [-0.55, 0.62]], [x, "yt + 0.32", 0.42], "stone_", MID, count=2), prism(1.0, [[-0.7, 0.5], [0, 1.14], [0.7, 0.5], [0.7, 0.6], [0, 1.25], [-0.7, 0.6]], [x, "yt + 0.32", 0.42], "roof", MID, count=2), prism(0.03, ngon(0.3, 14), [x, "yt + 0.8", 0.88], "lamp_", MID, count=2, when="lit"), prism(0.02, ngon(0.3, 14), [x, "yt + 0.8", 0.874], "glass_dark", MID, count=2, when="!lit"), box(0.04, 0.6, 0.03, [x, "yt + 0.5", 0.9], "iron", NEAR, count=2), box(0.6, 0.04, 0.03, [x, "yt + 0.78", 0.9], "iron", NEAR, count=2), cyl(0.03, 0.5, [x, "h - 0.5", -0.35], "iron", MID, count=2, top=0.008)]
    return out


# ------------------------------------------------------------------ the porch
def web(wide, tall):
    """The threads of a spider's web in a bay: one line that runs out to the frame, along it and back to a low middle, and two rounds."""
    hub, rim = (0.5, 0.3), [(0, 0.04), (0, 0.5), (0.02, 1), (0.25, 1), (0.5, 1), (0.75, 1), (0.98, 1), (1, 0.5), (1, 0.04)]
    at = lambda a, b: [f"{wide} * {a - 0.5:.4f}", round(tall * b, 4), 0]
    spokes = [at(*hub)]
    for a, b in zip(rim[::2], rim[1::2]):
        spokes += [at(*a), at(*b), at(*hub)]
    return [[*spokes, at(*rim[-1])], *[[at(hub[0] + (a - hub[0]) * t, hub[1] + (b - hub[1]) * t) for a, b in rim] for t in (0.36, 0.68)]]


def railing(many, half, y, z, tall, x="0", yaw=0, m="iron"):
    """Bays of web between posts, under a rail. `yaw` 90 leads it along z."""
    long = f"(2 * {half} / ({many}))"
    spot = (lambda far: [x, y, plus(z, far)]) if yaw else (lambda far: [plus(x, far), y, z])
    kw = dict(turn=[0, 90, 0]) if yaw else {}
    return [rod(0.028, [[f"0 - {half}", tall, 0], [half, tall, 0]], spot("0"), m, ALL, **kw), rod(0.02, [[f"0 - {half}", 0.08, 0], [half, 0.08, 0]], spot("0"), m, MID, **kw), box(0.07, tall, 0.07, spot(f"(i - ({many}) / 2) * {long}"), m, MID, count=f"{many} + 1"),
            *[rod(0.009, line, spot(f"(i + 0.5 - ({many}) / 2) * {long}"), m, NEAR, sides_=3, count=many, **kw) for line in web(f"({long} - 0.08)", tall - 0.02)]]


def porch():
    """Deck on a painted skirt, rail and running boards, arcade of stone piers under the balcony, bulbs in rows beneath it, web railings, steps, fence."""
    half = "hp"
    out = [box("w - 0.2", 0.07, "zd + 0.05", [0, "dk - 0.07", "zd / 2"], "planks", ALL), box("w - 0.2", "dk - 0.07", 0.06, [0, 0, "zd - 0.04"], "skirt", ALL, hide="top bottom"), box(0.06, "dk - 0.07", "zd - 0.1", [f"{side} * (w / 2 - 0.15)", 0, "zd / 2"], "skirt", MID, count=2), box("w - 0.18", 0.09, 0.05, [0, "dk - 0.09", "zd + 0.03"], "glow", MID)]
    # gravestones and grass on the skirt, cut out of board
    grave = [[-0.2, 0], [0.2, 0], [0.2, 0.24], [0.14, 0.36], [0, 0.42], [-0.14, 0.36], [-0.2, 0.24]]
    blades = [[-0.5, 0], [0.5, 0], [0.42, 0.12], [0.34, 0.03], [0.22, 0.17], [0.12, 0.03], [0.0, 0.14], [-0.1, 0.03], [-0.24, 0.18], [-0.32, 0.03], [-0.44, 0.13]]
    out += [prism(0.03, grave, ["(i + 0.5 - ng / 2) * (w - 0.8) / ng", 0.02, "zd + 0.005"], ["stone_", "wall"], NEAR, count="ng", turn=[0, 0, "(rand(i) - 0.5) * 16"], pick="i"), prism(0.02, blades, ["(i + 1 - ng / 2) * (w - 0.8) / ng", 0.01, "zd + 0.025"], "slime", NEAR, count="ng - 1")]
    # the rail: a guide in the middle, a board under each wheel; it goes in at both doorways
    ends = lambda aside: [[plus("0 - xd", round(aside, 3)), 0, -2.2], *[[a, 0, b] for a, b in along(0, 4, aside)], [plus("xd", round(-aside, 3)), 0, -2.2]]
    out += [part("tube", "steel_", MID, [0, "dk", 0], points=[[-0.035, 0.0], [0.035, 0.0], [0.035, 0.05], [-0.035, 0.05]], path=ends(0.0)), *[part("tube", "rubber", MID, [0, "dk", 0], points=[[-0.09, 0.0], [0.09, 0.0], [0.09, 0.012], [-0.09, 0.012]], path=ends(a)) for a in (0.42, -0.42)]]
    # balcony: slab with a fascia of stone, bulbs on its edge, rows of bulbs beneath
    out += [box(f"2 * {half}", 0.16, "zp + 0.1", [0, "yb - 0.16", "zp / 2 + 0.05"], "planks", ALL), box(f"2 * {half}", 0.34, 0.1, [0, "yb - 0.24", "zp + 0.14"], "glow", ALL, round=0.02), strip(f"floor(2 * {half} / 0.12 - 0.5) * 0.12", 0.12, [0, "yb - 0.13", "zp + 0.205"], "bulbs_warm", MID),
            prism(0.03, [[-0.06, -0.06], ["zp - 0.6", -0.06], ["zp - 0.6", 0.06], [-0.06, 0.06]], [f"(i + 0.5 - nb / 2) * 2 * {half} / nb", "yb - 0.175", "zp - 0.45"], ["bulbs_warm", "bulbs_red", "bulbs_green"], MID, count="nb", pick="i", fit=True, when="lit", turn=[90, 90, 0])]
    # piers and flat arches between them, a skull on every pier
    px, bay, span = f"(i - np / 2) * 2 * {half} / np", f"(k + 0.5 - np / 2) * 2 * {half} / np", f"2 * {half} / np - 0.5"
    out += [box(0.5, "yb - dk - 0.24", 0.42, [px, "dk", "zp - 0.06"], "wall", ALL, count="np + 1", fit=True, hide="top bottom"), box(0.62, 0.3, 0.54, [px, "dk", "zp - 0.06"], "stone_", MID, count="np + 1", round=0.02), box(0.6, 0.12, 0.52, [px, "yb - 0.98", "zp - 0.06"], "stone_", MID, count="np + 1", round=0.02)]
    haunch = [["0 - wide / 2", 0], *[[f"0 - wide / 2 * {co(a):.4f}", round(0.52 * si(a), 4)] for a in range(15, 180, 15)], ["wide / 2", 0], ["wide / 2", 0.62], ["0 - wide / 2", 0.62]]
    out += [prism(0.3, haunch, [bay, "yb - 0.86", "zp - 0.06"], "wall", MID, count="np", let=dict(k="i", wide=span)), prism(0.36, [["0", "0.012 - wd"], [0.18, "0 - wd * 1.06"], [0.18, "wd * 1.06"], ["0", "wd - 0.012"]], [f"{bay} + wide / 2 * cos(a_)", "yb - 0.88 + 0.52 * sin(a_)", "zp - 0.06"], "glow", NEAR, count="np * 11", let=dict(k="floor(i / 11)", a_="(i % 11 + 0.5) * 180 / 11", wide=span, wd="sqrt(pow(wide / 2 * sin(a_), 2) + pow(0.52 * abs(cos(a_)), 2)) * 0.1428"), turn=[0, 0, "atan2(wide / 2 * sin(a_), 0.52 * cos(a_))"], round=0.012)]
    out += spun(flat_skull(), "px_", "yb - 0.55", "zp + 0.17", size=0.42, count="np + 1", let=lets(px_=px))
    return out + railing("nw", half, "yb", "zp + 0.02", 0.95)


def front_edge():
    """Two flights of steps, the fence with its webs, posts with pumpkins on them, round signs with a skull in a ring of bulbs, ENTER and EXIT."""
    X, T, inner, outer = "(i < ns ? 1 : -1) * xs", 0.3, "(xs - 0.85)", "((w / 2 - 0.2 - xs - 0.85) / 2)"
    out = [box(1.5, 0.05, T + 0.02, [X, "dk * (1 - (i % ns + 1) / (ns + 1)) - 0.05", f"zd + 0.06 + {T} * (i % ns + 0.5)"], "planks", MID, count="2 * ns", faces=dict(front="glow")), across([[0, -0.32], [f"{T} * ns - 0.1", "0 - dk"], [f"{T} * ns + 0.08", "0 - dk"], [f"{T} * ns + 0.08", "0.02 - dk + dk / (ns + 1)"], [0, 0.0]], 0.06, ["(i % 2 == 0 ? -1 : 1) * xs + (i < 2 ? -1 : 1) * 0.77", "dk", "zd + 0.05"], "iron", MID, count=4),
           rod(0.024, [[0, 0.95, 0], [0, "0.95 - dk + dk / (ns + 1)", f"{T} * ns"], [0, "0.02 - dk", f"{T} * ns + 0.05"]], ["(i % 2 == 0 ? -1 : 1) * xs + (i < 2 ? -1 : 1) * 0.77", "dk", "zd - 0.02"], "iron", MID, count=4)]
    out += railing("nf", inner, "dk", "zd - 0.1", 0.95)
    for s in (1, -1):
        out += railing("ne", outer, "dk", "zd - 0.1", 0.95, x=f"{s} * (xs + 0.85 + {outer})")
        out += railing("2", "((zd - 1.0) / 2)", "dk", "zd / 2 + 0.4", 0.95, x=f"{s} * (w / 2 - 0.2)", yaw=90)
    # posts at the steps and corners, each with a pumpkin that glows
    post = "(j < 4 ? (j % 2 == 0 ? -1 : 1) * xs + (j < 2 ? -1 : 1) * 0.92 : (j == 4 ? -1 : 1) * (w / 2 - 0.22))"
    out += [box(0.24, 1.12, 0.24, [post, "dk", "zd - 0.12"], "wall", ALL, count=6, let=dict(j="i"), fit=True), box(0.34, 0.08, 0.34, [post, "dk + 1.12", "zd - 0.12"], "stone_", MID, count=6, let=dict(j="i"), round=0.015)]
    out += spun(pumpkin(), "gx", "dk + 1.34", "zd - 0.12", size=0.3, count=4, let=lets(gx="(i % 2 == 0 ? -1 : 1) * xs + (i < 2 ? -1 : 1) * 0.92"))
    # round signs over the fence
    out += [cyl(0.03, 1.2, ["(i - 0.5) * xs", "dk + 0.5", "zd - 0.14"], "iron", MID, count=2), prism(0.06, ngon(0.42, 18), ["(i - 0.5) * xs", "dk + 1.95", "zd - 0.14"], ["wall_night", "skirt"], MID, count=2, pick="i"), prism(0.03, ngon(0.36, 16), ["(i - 0.5) * xs", "dk + 1.95", "zd - 0.1"], "slime", NEAR, count=2), prism(0.03, ngon(0.29, 16), ["(i - 0.5) * xs", "dk + 1.95", "zd - 0.085"], "wall_night", NEAR, count=2),
            strip(0.12, 0.12, ["(floor(i / 8) - 0.5) * xs + 0.36 * cos(i * 45 + 22.5)", "dk + 1.89 + 0.36 * sin(i * 45 + 22.5)", "zd - 0.075"], ["bulbs_warm", "bulbs_red"], NEAR, count=16, pick="i")]
    out += spun(flat_skull(), "(i - 0.5) * xs", "dk + 1.98", "zd - 0.06", size=0.42, count=2)
    for text, s in (("ENTER", 1), ("EXIT", -1)):  # crooked boards on two posts over the steps
        out += [box(0.09, 2.35, 0.09, [f"{s} * xs + {side} * 0.7", 0, f"zd + {T} * ns + 0.1"], "iron", MID, count=2), prism(0.06, [[-0.86, 0.02], [-0.1, -0.03], [0.84, 0.0], [0.9, 0.2], [0.82, 0.46], [0.1, 0.52], [-0.84, 0.46], [-0.78, 0.24]], [f"{s} * xs", 2.25, f"zd + {T} * ns + 0.17"], "planks", ALL, turn=[0, 0, 2 * s])]
        out += [{**p, "turn": [0, 0, 2 * s]} for p in painted(text, 0.25, f"{s} * xs", 2.37, f"zd + {T} * ns + 0.21", "neon_green")]
    return out


def painted(text, cap, x, y, z, m, lv=NEAR):
    glyph, out, at = {**S, "N": (0.68, [[[0, 0], [0, 1]], [[0, 1], [0.68, 0]], [[0.68, 0], [0.68, 1]]])}, [], -(sum(S[c][0] for c in text) + 0.3 * (len(text) - 1)) / 2
    for c in text:
        out += [rod(round(cap * 0.09, 4), [[round((at + a) * cap, 4), round(b * cap, 4), 0] for a, b in stroke], [x, y, z], m, lv) for stroke in glyph[c][1]]
        at += glyph[c][0] + 0.3
    return out


# ------------------------------------------------------------------ bones, sheets and wings; each is drawn about its own middle, one unit large
def flat_skull():
    """A skull cut out of board, for piers and signs."""
    head = [[-0.16, -0.5], [0.16, -0.5], [0.22, -0.28], [0.36, -0.16], [0.42, 0.1], [0.32, 0.36], [0.12, 0.48], [-0.12, 0.48], [-0.32, 0.36], [-0.42, 0.1], [-0.36, -0.16], [-0.22, -0.28]]
    eye = lambda s: [[round(s * 0.17 + 0.1 * co(q * 60), 3), round(0.02 + 0.115 * si(q * 60), 3)] for q in range(6)]
    return [prism(0.14, head, [0, 0, 0], "bone", MID, round=0.04), *[prism(0.02, eye(s), [0, 0, 0.075], "black_", NEAR) for s in (1, -1)], prism(0.02, [[-0.06, -0.2], [0.06, -0.2], [0, -0.06]], [0, 0, 0.075], "black_", NEAR), *[box(0.022, 0.13, 0.02, [x, -0.46, 0.07], "black_", NEAR) for x in (-0.05, 0.05)]]


def skull(eyes="black_"):
    """A skull in the round, without its jaw."""
    out = [lathe([[0.0, -0.16], [0.27, -0.14], [0.4, 0.02], [0.45, 0.16], [0.45, 0.3], [0.4, 0.45], [0.3, 0.57], [0.16, 0.64], [0, 0.66]], [0, 0, 0], "bone", MID), prism(0.34, [[-0.2, -0.44], [0.2, -0.44], [0.27, -0.24], [0.38, -0.1], [0.37, 0.06], [0.3, 0.2], [-0.3, 0.2], [-0.37, 0.06], [-0.38, -0.1], [-0.27, -0.24]], [0, 0, 0.22], "bone", MID, round=0.06),
           prism(0.1, [[-0.36, 0.17], [-0.05, 0.13], [0, 0.17], [0.05, 0.13], [0.36, 0.17], [0.3, 0.27], [0, 0.26], [-0.3, 0.27]], [0, 0, 0.38], "bone", NEAR, round=0.04), prism(0.03, [[-0.07, -0.2], [0, -0.17], [0.07, -0.2], [0.03, -0.02], [-0.03, -0.02]], [0, 0, 0.385], "black_", NEAR)]
    for s in (1, -1):
        out += [prism(0.03, [[round(s * 0.18 + 0.12 * co(q * 45), 3), round(0.03 + 0.115 * si(q * 45), 3)] for q in range(8)], [0, 0, 0.385], "black_", MID), ball(0.05, [s * 0.18, 0.03, 0.395], eyes, NEAR)]
    return out + [box(0.058, 0.12, 0.07, ["(i - 2.5) * 0.064", -0.53, 0.33], "bone", NEAR, count=6, round=0.005)]


def jaw():
    return [prism(0.3, [[-0.15, -0.8], [0.15, -0.8], [0.23, -0.66], [0.29, -0.36], [0.22, -0.36], [0.18, -0.6], [-0.18, -0.6], [-0.22, -0.36], [-0.29, -0.36], [-0.23, -0.66]], [0, 0, 0.2], "bone", MID, round=0.04), box(0.055, 0.1, 0.06, ["(i - 2) * 0.064", -0.63, 0.31], "bone", NEAR, count=5, round=0.005)]


def pumpkin():
    """A pumpkin with a face cut in it: ribs, a stalk, light within."""
    rib = [[0, -0.42], [0.34, -0.38], [0.5, -0.14], [0.5, 0.12], [0.34, 0.34], [0, 0.36]]
    return [lathe(rib, [0, 0, 0], "glow", MID), *[rod(0.05, [[round(r * co(a), 3), y, round(r * si(a), 3)] for r, y in rib[1:-1]], [0, 0, 0], "glow", NEAR) for a in range(0, 360, 60)], tube(0.07, [[0, 0.3, 0], [0.03, 0.46, 0], [0.12, 0.56, 0]], [0, 0, 0], "slime", NEAR),
            *[prism(0.12, [[s * 0.18 - 0.09, 0.02], [s * 0.18 + 0.09, 0.02], [s * 0.18, 0.18]], [0, 0, 0.44], "lamp_", NEAR) for s in (1, -1)], prism(0.12, [[-0.28, -0.06], [-0.2, -0.2], [-0.08, -0.26], [0.08, -0.26], [0.2, -0.2], [0.28, -0.06], [0.14, -0.13], [0.08, -0.08], [0.02, -0.15], [-0.08, -0.15], [-0.12, -0.08]], [0, 0, 0.44], "lamp_", NEAR)]


def figures():
    """What moves: the jaw of the great skull, a skeleton that waves from the balcony, a ghost that glides out and back, a bat about a tower, a spider on its thread."""
    out, moving = [], []
    turns = lambda id, pt, en, **k: moving.append(dict(id=id, **{"with": "cars"}, name=two(pt, en), kind=k.pop("kind", "hinge"), loop=True, **k))
    # the great skull on the gable
    sy, big = "(yb + 1.78 + (up - 0.8) * 1.2)", 2.05
    out += spun(skull("bulb_red_"), 0, sy, 0.18, size=big) + spun(jaw(), 0, sy, 0.18, size=big, moves="jaw") + [prism(0.1, ngon(1.32, 22), [0, f"{sy} + 0.12", 0.04], "wall_night", MID), prism(0.3, [[-0.34, -1.3], [0.34, -1.3], [0.36, -0.75], [-0.36, -0.75]], [0, sy, 0.3], "black_", MID)]
    out += [prism(0.06, [[1.32, -0.12], [1.75, 0.0], [1.32, 0.12]], [0, f"{sy} + 0.12", 0.04], ["glow", "slime"], NEAR, count=14, pick="i", turn=[0, 0, "i * 360 / 14"])]
    out += [prism(0.5, [[-0.55, -1.7], [0.55, -1.7], [0.8, 0.1], [0.92, 0.6], [0.5, 1.3], [-0.5, 1.3], [-0.92, 0.6], [-0.8, 0.1]], [0, sy, 0.3], "bone", FAR), prism(0.5, [[-0.55, 0], [0.55, 0], [0.7, 1.2], [0.25, 2.15], [-0.25, 2.15], [-0.7, 1.2]], ["0 - xa", "yb + 0.3", 0.9], "sheet_", FAR)]
    turns("jaw", "Queixo da caveira", "Skull's jaw", axis=[1, 0, 0], at=[0, f"{sy} - 0.62", 0.35], open=7, seconds=1.6, sway=True)
    # a skeleton behind the railing on the right: spine, ribs, shoulders, one hand on the rail, one arm that waves
    bone = lambda r, *pts, m="bone", lv=NEAR, **k: tube(r, [list(q) for q in pts], [0, 0, 0], m, lv, **k)
    ribs = [tube(0.026, [[round(a * co(q * 36), 3), round(y - 0.05 * si(q * 36), 3), round(b * si(q * 36), 3)] for q in range(10)] + [[round(a, 3), round(y, 3), 0]], [0, 0, 0], "bone", NEAR) for y, a, b in ((0.95, 0.24, 0.15), (1.06, 0.27, 0.17), (1.17, 0.29, 0.18), (1.28, 0.28, 0.17), (1.38, 0.23, 0.14))]
    hand = lambda x, y, z, dx, dy: [bone(0.018, (x, y, z), (x + dx * (1 + 0.1 * q) + (q - 1.5) * 0.05 * abs(dy) * 9, y + dy * (1 + 0.1 * (q % 2)) + (q - 1.5) * 0.05 * abs(dx) * 9, z + 0.02)) for q in range(4)]
    body = [bone(0.045, (0, 0.3, -0.08), (0, 0.95, -0.1), (0, 1.55, -0.05)), *ribs, prism(0.16, [[-0.2, 0.42], [0, 0.34], [0.2, 0.42], [0.26, 0.6], [0.1, 0.54], [-0.1, 0.54], [-0.26, 0.6]], [0, 0, -0.05], "bone", NEAR, round=0.03), bone(0.035, (-0.38, 1.42, -0.02), (0, 1.46, 0.08), (0.38, 1.42, -0.02)), bone(0.035, (0.38, 1.42, -0.02), (0.55, 1.05, 0.1)), bone(0.03, (0.55, 1.05, 0.1), (0.42, 0.98, 0.5)), *hand(0.42, 0.98, 0.5, -0.04, -0.03), box(0.05, 1.7, 0.05, [0, -0.02, -0.16], "iron", NEAR)]
    kx, ky, kz = "xa", "yb", "zp - 0.72"
    arm = [bone(0.035, (-0.38, 1.42, -0.02), (-0.78, 1.5, 0.08)), bone(0.03, (-0.78, 1.5, 0.08), (-0.92, 1.98, 0.14)), *hand(-0.92, 1.98, 0.14, -0.03, 0.18)]
    out += spun(body, kx, ky, kz, size=1.12) + spun(arm, kx, ky, kz, size=1.12, moves="wave") + spun(skull(), f"{kx}", f"{ky} + 2.02", f"{kz} + 0.02", size=0.5, moves="nod") + spun(jaw(), f"{kx}", f"{ky} + 2.0", f"{kz} + 0.02", size=0.5, moves="nod")
    turns("wave", "Esqueleto acenando", "Skeleton waving", axis=[0, 0, 1], at=[f"{kx} - 0.43", f"{ky} + 1.6", kz], open=17, seconds=1.8, sway=True)
    turns("nod", "Cabeça do esqueleto", "Skeleton's head", axis=[0, 1, 0], at=[kx, 0, kz], open=32, seconds=4.2, sway=True)
    # a ghost in the opening on the left: a sheet with a scalloped hem, arms held out, hollow eyes
    sheet_ = [lathe([[0.5, 0.0], [0.44, 0.3], [0.33, 0.8], [0.3, 1.15], [0.35, 1.3], [0.27, 1.5], [0.27, 1.72], [0.17, 1.9], [0, 1.96]], [0, 0, 0], "sheet_", MID), prism(0.1, [[-0.17, 0.12], [-0.1, -0.08], [0, -0.2], [0.1, -0.08], [0.17, 0.12]], ["0.45 * cos(i * 40)", 0, "0.45 * sin(i * 40)"], "sheet_", NEAR, count=9, turn=[0, "90 - i * 40", 0]), *[prism(0.07, [[-0.05, 0.62], [0.08, 0.5], [0.16, 0.72], [0.28, 0.6], [0.4, 0.86], [0.52, 0.8], [0.6, 1.02], [0.62, 1.16], [0.4, 1.2], [-0.05, 1.36]] if s > 0 else [[0.05, 1.36], [-0.4, 1.2], [-0.62, 1.16], [-0.6, 1.02], [-0.52, 0.8], [-0.4, 0.86], [-0.28, 0.6], [-0.16, 0.72], [-0.08, 0.5], [0.05, 0.62]], [s * 0.2, 0, 0.16], "sheet_", MID, round=0.025) for s in (1, -1)],
              *[prism(0.04, [[round(s * 0.1 + 0.055 * co(q * 60), 3), round(1.68 + 0.085 * si(q * 60), 3)] for q in range(6)], [0, 0, 0.255], "black_", NEAR) for s in (1, -1)], prism(0.04, [[round(0.07 * co(q * 60), 3), round(1.46 + 0.11 * si(q * 60), 3)] for q in range(6)], [0, 0, 0.265], "black_", NEAR)]
    out += spun(sheet_, "0 - xa", "yb + 0.42", 1.25, size=1.1, moves="ghost")
    turns("ghost", "Fantasma", "Ghost", kind="slide", axis=[0, 0.12, 1], open=0.62, seconds=6.5, sway=True)
    # a bat that flies round the left tower's roof, its wings beating
    wing = [[0, -0.05], [0.12, -0.16], [0.24, -0.06], [0.38, -0.22], [0.52, -0.08], [0.68, -0.2], [0.8, 0.02], [0.72, 0.2], [0.5, 0.26], [0.34, 0.16], [0.14, 0.14], [0, 0.08]]
    bx, by, bz, far = "0 - tc", "h - 1.35", "-0.35", "(0.75 + 0.38 * tw)"
    lay = lambda pts, s: [[a * s, b] for a, b in (pts if s > 0 else pts[::-1])]
    out += spun([lathe([[0, -0.26], [0.09, -0.18], [0.13, 0.0], [0.1, 0.14], [0.12, 0.24], [0.07, 0.34], [0, 0.36]], [0, 0, 0], "bat_", MID), *[prism(0.03, [[s * 0.07 - 0.03, 0.32], [s * 0.07 + 0.03, 0.32], [s * 0.1, 0.46]], [0, 0, 0], "bat_", NEAR) for s in (1, -1)], ball(0.022, ["(i == 0 ? -1 : 1) * 0.05", 0.26, 0.1], "bulb_red_", NEAR, count=2)], bx, by, f"{bz} + {far}", size=1.25, moves="bat")
    for s in (1, -1):
        out += [{**p, "moves": "beat_l" if s < 0 else "beat_r"} for p in spun([prism(0.025, lay(wing, s), [s * 0.08, 0.05, 0], "bat_", ALL), prism(0.035, lay([[0, 0.02], [0.34, 0.13], [0.74, 0.02], [0.35, 0.16], [0, 0.06]], s), [s * 0.08, 0.05, 0], "blood", NEAR)], bx, by, f"{bz} + {far}", size=1.25)]
        moving.append(dict(id="beat_l" if s < 0 else "beat_r", **{"with": "cars"}, on="bat", name=two("Asas", "Wings"), kind="hinge", axis=[0, 1, 0], at=[f"{bx} + {s * 0.1}", 0, f"{bz} + {far}"], open=38 * s, seconds=0.7, loop=True, sway=True))
    out += [{**p, "moves": "bat"} for p in [rod(0.018, [[0, 1.3, 0], [0, 1.3, f"{far} - 0.2"], [0, 1.15, far], [0, 0.4, far]], [bx, by, bz], "iron", NEAR)]]
    turns("bat", "Morcego", "Bat", axis=[0, 1, 0], at=[bx, 0, bz], open=360, seconds=9)
    # a spider that lets itself down from the balcony between the doors
    legs = [tube(0.014, [[0.06 * s, 0.02, 0.05 * q], [0.24 * s, 0.17, 0.1 * q], [0.34 * s, -0.14, 0.14 * q]], [0, 0, 0], "black_", NEAR) for s in (1, -1) for q in (-1.5, -0.5, 0.5, 1.5)]
    out += spun([ball(0.15, [0, 0.03, -0.12], "black_", MID), ball(0.09, [0, 0, 0.1], "black_", MID), *legs, ball(0.022, ["(i - 1.5) * 0.032", 0.03, 0.18], "bulb_red_", NEAR, count=4)], "sx", "yb - 1.02", "zp - 0.9", size=1.3, moves="spider") + [{**rod(0.006, [[0, 0, 0], [0, 0.62, 0]], ["sx", "yb - 1.0", "zp - 0.9"], "bone", sides_=3), "moves": "spider"}]
    turns("spider", "Aranha", "Spider", kind="slide", axis=[0, 1, 0], open=0.22, seconds=5, sway=True)
    return out, moving


# ------------------------------------------------------------------ cars and doors
def car():
    """A little car for two: a tub with a monster's face on its nose, a padded bench, a lap bar, bumpers all round, wheels."""
    coat = ["enamel_purple", "slime", "blood"]
    out = [box(1.0, 0.95, 1.4, [0, "dk + 0.15", 0], coat, FAR, pick="k", hide="bottom"), box(0.94, 0.1, 1.36, [0, 0.12, 0], "iron", MID), across([[-0.72, 0.16], [0.6, 0.16], [0.7, 0.34], [0.7, 0.68], [0.54, 0.84], [0.3, 0.74], [0.12, 0.54], [-0.12, 0.5], [-0.3, 0.64], [-0.5, 1.14], [-0.62, 1.22], [-0.74, 1.16]], 0.07, [f"{sd} * 0.5", "dk", 0], coat, MID, count=2, pick="k", round=0.02), across([[0.2, 0.16], [0.6, 0.16], [0.72, 0.36], [0.73, 0.76], [0.67, 1.02], [0.52, 1.13], [0.38, 1.09], [0.26, 0.86], [0.2, 0.5]], 0.98, [0, "dk", 0], coat, MID, pick="k", round=0.05), across([[-0.74, 0.2], [-0.62, 0.2], [-0.52, 0.56], [-0.5, 1.06], [-0.6, 1.26], [-0.72, 1.24]], 0.98, [0, "dk", 0], coat, MID, pick="k", round=0.03),
           across([[-0.56, 0.24], [0.02, 0.24], [0.05, 0.44], [-0.02, 0.5], [-0.4, 0.46], [-0.46, 0.6], [-0.5, 1.02], [-0.58, 1.06], [-0.6, 0.6]], 0.44, [f"{sd} * 0.225", "dk", 0], "pad", NEAR, count=2, round=0.03), rod(0.02, [["-0.44", 0.72, 0.3], ["-0.44", 0.84, 0.06], ["0.44", 0.84, 0.06], ["0.44", 0.72, 0.3]], [0, "dk", 0], "steel_", MID),
           rod(0.045, [[-0.4, 0, 0.8], [0.4, 0, 0.8], [0.56, 0, 0.64], [0.56, 0, -0.68], [0.4, 0, -0.82], [-0.4, 0, -0.82], [-0.56, 0, -0.68], [-0.56, 0, 0.64], [-0.4, 0, 0.8]], [0, "dk + 0.2", 0], "rubber", MID), across(ngon(0.1, 10), 0.9, [0, "dk + 0.112", f"{sd} * 0.42"], "rubber", NEAR, count=2)]
    # the face: lamps for eyes under heavy brows, horns, a mouth full of teeth
    out += [prism(0.12, ngon(0.1, 10), [f"{sd} * 0.2", "dk + 0.85", 0.68], "lamp_", MID, count=2, round=0.02), prism(0.03, ngon(0.04, 6), [f"{sd} * 0.19", "dk + 0.85", 0.75], "black_", NEAR, count=2), prism(0.1, [[-0.4, 0.1], [-0.04, -0.04], [0.04, -0.04], [0.4, 0.1], [0.34, 0.17], [0, 0.06], [-0.34, 0.17]], [0, "dk + 0.93", 0.68], "bone", NEAR, round=0.03), prism(0.03, [[-0.38, 0.1], [-0.3, -0.12], [-0.12, -0.2], [0.12, -0.2], [0.3, -0.12], [0.38, 0.1], [0.2, 0.03], [-0.2, 0.03]], [0, "dk + 0.46", 0.735], "black_", MID), prism(0.03, [[-0.06, 0], [0.06, 0], [0.03, 0.09], [-0.03, 0.09]], [0, "dk + 0.63", 0.745], "black_", NEAR),
            prism(0.035, [*[[round(0.06 * q - 0.24, 2), -0.09 if q % 2 else 0.02] for q in range(9)], [0.24, 0.05], [-0.24, 0.05]], [0, "dk + 0.47", 0.755], "bone", NEAR), prism(0.035, [[-0.18, -0.03], [0.18, -0.03], *[[round(0.18 - 0.06 * q, 2), 0.08 if q % 2 else 0] for q in range(7)]], [0, "dk + 0.29", 0.755], "bone", NEAR),
            across([[-0.05, 0], [0.06, 0], [0.02, 0.14], [-0.12, 0.24], [-0.06, 0.12]], 0.07, [f"{sd} * 0.36", "dk + 1.1", 0.5], "bone", NEAR, count=2, round=0.015)]
    out[1]["at"][1] = "dk + 0.12"
    return cars(out)


def doors():
    """Two black doors in each doorway: they open inwards when the cars set off, flutter in their draught as long as they run, and close after the last."""
    leaf = lambda s: [[0.02, 0], [DOOR - 0.02, 0], [DOOR - 0.02, 2.5], [0.72, 2.44], [0.42, 2.28], [0.18, 2.02], [0.02, 1.45]] if s > 0 else [[-0.02, 0], [-0.02, 1.45], [-0.18, 2.02], [-0.42, 2.28], [-0.72, 2.44], [0.02 - DOOR, 2.5], [0.02 - DOOR, 0]]
    out = []
    for q, (door, s) in enumerate(((d, s) for d in ("0 - xd", "xd") for s in (1, -1))):  # s: hinged on its left (1) or right
        x = plus(door, -s * DOOR)
        wing = [prism(0.05, leaf(s), [x, "dk + 0.03", -0.12], "door_", ALL), *[prism(0.03, [[round(s * 0.55 + 0.17 * co(a), 3), round(1.45 + 0.17 * si(a), 3)] for a in range(0, 360, 45)], [x, "dk + 0.03", z], "slime", NEAR) for z in (-0.085, -0.155)], *[box(0.8, 0.26, 0.02, [plus(x, s * 0.52), "dk + 0.1", z], "rubber", NEAR) for z in (-0.088, -0.152)]]
        out += [{**p, "moves": f"flap{q}"} for p in wing]
    each = [(q, plus(door, -s * DOOR), s) for q, (door, s) in enumerate(((d, s) for d in ("0 - xd", "xd") for s in (1, -1)))]
    hung = lambda x: dict(kind="hinge", axis=[0, 1, 0], at=[x, 0, -0.12], **{"with": "cars"})
    return out, [dict(id=f"door{q}", name=two("Portas", "Doors"), **hung(x), open=88 * s, seconds=1.5) for q, x, s in each] + [dict(id=f"flap{q}", name=two("Portas batendo", "Doors fluttering"), on=f"door{q}", **hung(x), open=9 * s, seconds=round(1.7 + 0.23 * q, 2), loop=True, sway=True) for q, x, s in each]


# ------------------------------------------------------------------ the name, the booth, the yard
def sign():
    """GHOST TRAIN on a trestle over the front, in strokes like melting paint with a row of bulbs along each; the gable stands in the gap between the words."""
    glyph, cap, gap = {**S, "N": (0.68, [[[0, 0], [0, 1]], [[0, 1], [0.68, 0]], [[0.68, 0], [0.68, 1]]]), "A": (0.72, [[[0, 0], [0.36, 1]], [[0.36, 1], [0.72, 0]], [[0.16, 0.34], [0.56, 0.34]]])}, 1.18, 1.1
    words = ("GHOST", "TRAIN")
    wide = lambda t: (sum(glyph[c][0] for c in t) + 0.3 * (len(t) - 1)) * cap
    total, out = sum(map(wide, words)) + gap, []
    x, places = -total / 2, []
    for t in words:
        for c in t:
            places.append((c, x + glyph[c][0] * cap / 2))
            x += (glyph[c][0] + 0.3) * cap
        x += gap - 0.3 * cap
    base = lambda x: 0.62 * co(x / total * 170)
    for q, (c, x) in enumerate(places):
        roll, y = -x * 1.6 + (3, -4, 2, -3, 4, -3, 3, -2, 4, -3)[q], base(x)
        for stroke in glyph[c][1]:
            line = [((a - glyph[c][0] / 2) * cap, b * cap) for a, b in stroke]
            line = [(a * co(roll) - b * si(roll), a * si(roll) + b * co(roll)) for a, b in line]
            far = band([line[0], *line[1:-1:2], line[-1]] if len(line) > 4 else line, [0, 0, 0], 0.17, "neon_green", FAR)
            far["path"] = [[f"{a} * ls", f"{b} * ls", 0] for a, b, _ in far["path"]]
            out.append({**far, "at": [f"{x:.3f} * ls", f"yn + {y:.3f} * ls", 0.3]})
            for half, z, m, bulbs in ((0.15, 0, "bone", False), (0.06, 0.02, "bulbs_green", True)):
                p = band(line, [0, 0, 0], half, m, MID, bulbs)
                p["path"] = [[f"{a} * ls", f"{b} * ls", 0] for a, b, _ in p["path"]]
                out.append({**p, "at": [f"{x:.3f} * ls", f"yn + {y:.3f} * ls", plus("0.3", z)]})
        feet = sorted({(round(a, 2), b) for stroke in glyph[c][1] for a, b in stroke if b < 0.05})[:: 1 if c in "HARN" else 2]
        for k, (a, b) in enumerate(feet):  # drips hang from the feet of the strokes
            a, b, long = (a - glyph[c][0] / 2) * cap, b * cap, 0.24 + 0.1 * ((q * 3 + k * 2) % 3)
            a, b = a * co(roll) - b * si(roll), a * si(roll) + b * co(roll)
            out.append(prism(0.05, [[-0.12, 0.05], [-0.06, -0.12], [-0.035, -long], [0, -long - 0.05], [0.035, -long], [0.06, -0.12], [0.12, 0.05]], [f"{x + a:.3f} * ls", f"yn + {y + b:.3f} * ls", 0.27], "bone", NEAR))
    # the trestle: two rails that follow the letters, legs down to the wall, stays behind
    for up_ in (0.1, 0.8):
        out.append(bar(0.035, [[f"{t * total / 2:.3f} * ls", f"yn + {base(t * total / 2) + up_ * cap:.3f} * ls", 0.18] for t in (-1, -0.6, -0.2, 0.2, 0.6, 1)], [0, 0, 0], "iron", MID))
    for t in (-0.9, -0.5, -0.12, 0.12, 0.5, 0.9):
        x, y = t * total / 2, base(t * total / 2)
        out += [bar(0.03, [[f"{x:.3f} * ls", "yb + 2.4 * up", 0.12], [f"{x:.3f} * ls", f"yn + {y + 0.85 * cap:.3f} * ls", 0.14]], [0, 0, 0], "iron", MID), rod(0.022, [[f"{x:.3f} * ls", f"yn + {y + 0.6 * cap:.3f} * ls", 0.12], [f"{x:.3f} * ls", "yr + 0.05", -1.6]], [0, 0, 0], "iron", NEAR)]
    return out


def booth():
    """The ticket booth before the right tower: a crypt with a pointed window, a counter, its name, a slab roof with a pumpkin."""
    x, z = "tc", 1.75
    B = lambda w, h, d, dx, dy, dz, m, lv=MID, **k: box(w, h, d, [plus(x, dx), plus("dk", dy), z + dz], m, lv, **k)
    frame_ = [[-0.62, 0], [0.62, 0], [0.62, 0.62], [0.5, 0.9], [0.24, 1.14], [0, 1.24], [-0.24, 1.14], [-0.5, 0.9], [-0.62, 0.62]]
    inner = [[round(a * 0.84, 3), round(0.08 + b * 0.86, 3)] for a, b in frame_]
    out = [B(2.0, 2.45, 1.5, 0, 0, 0, "brick", ALL, fit=True, hide="bottom"), B(2.16, 0.24, 1.66, 0, 0, 0, "wall", MID, fit=True), B(0.3, 2.45, 0.3, f"{side} * 0.92", 0, 0.68, "stone_", MID, count=2, round=0.02), B(2.5, 0.14, 2.0, 0, 2.42, 0.05, "stone_", ALL, round=0.03), B(2.2, 0.16, 1.7, 0, 2.56, 0.03, "wall", MID, round=0.03), prism(0.14, frame_, [x, "dk + 0.95", z + 0.76], "stone_", MID, round=0.02), prism(0.05, inner, [x, "dk + 0.95", z + 0.82], "glass_dark", MID), prism(0.02, inner, [x, "dk + 0.95", z + 0.85], "lamp_", MID, when="lit"), B(0.04, 1.1, 0.03, 0, 1.0, 0.87, "iron", NEAR), B(1.04, 0.04, 0.03, 0, 1.5, 0.87, "iron", NEAR), B(1.5, 0.07, 0.42, 0, 0.9, 0.95, "planks", MID, round=0.015),
           prism(0.06, [[-0.86, 0.0], [0.88, 0.03], [0.83, 0.4], [-0.9, 0.37]], [x, "dk + 2.6", z + 0.98], "planks", MID), strip(1.8, 0.12, [x, "dk + 2.435", z + 1.07], "bulbs_red", MID)]
    return out + painted("TICKETS", 0.2, x, "dk + 2.69", z + 1.025, "neon_green") + spun(pumpkin(), x, "dk + 3.02", z - 0.05, size=0.72)


def yard():
    """What stands about: a dead tree with eyes in it before the left tower, graves, hooded figures beside the doors, a moon with bats painted between them."""
    x = "(0 - tc)"
    limb = lambda r, *pts: tube(r, [list(p) for p in pts], [x, "dk", 1.7], "bark", MID, bend=0.12)
    out = [cyl(0.24, 1.0, [x, "dk", 1.7], "bark", MID, top=0.16), limb(0.15, (0, 0.95, 0), (0.05, 1.5, 0.03), (-0.12, 2.1, 0.05), (0.02, 2.7, 0)), limb(0.08, (0, 1.4, 0), (0.42, 1.8, 0.12), (0.55, 2.3, 0.2), (0.86, 2.5, 0.16)), limb(0.07, (-0.08, 1.8, 0), (-0.5, 2.1, 0.2), (-0.58, 2.6, 0.2), (-0.86, 2.76, 0.3)), limb(0.045, (0.52, 2.2, 0.18), (0.4, 2.6, 0.3), (0.5, 2.85, 0.3)), limb(0.045, (-0.02, 2.5, 0), (0.2, 2.9, 0.1), (0.16, 3.2, 0.1)), limb(0.05, (0.0, 2.6, 0), (-0.2, 3.0, -0.05), (-0.3, 3.3, 0)), *[limb(0.07, (0.12 * co(a), 0.2, 0.12 * si(a)), (0.34 * co(a), 0.06, 0.34 * si(a)), (0.55 * co(a), 0.0, 0.55 * si(a))) for a in (20, 100, 170, 250, 320)],
           *[prism(0.05, [[s * 0.1 - 0.06, 1.16], [s * 0.1 + 0.05, 1.12], [s * 0.1 + 0.06, 1.24], [s * 0.1 - 0.05, 1.27]], [x, "dk", 1.87], "lamp_", NEAR) for s in (1, -1)], prism(0.05, [[-0.13, 0.86], [-0.05, 0.78], [0.05, 0.8], [0.13, 0.9], [0.05, 0.88], [0, 0.95], [-0.05, 0.88]], [x, "dk", 1.9], "lamp_", NEAR)]
    stone = [[-0.32, 0], [0.32, 0], [0.32, 0.55], [0.24, 0.76], [0.1, 0.86], [-0.1, 0.86], [-0.24, 0.76], [-0.32, 0.55]]
    for dx, dz, size, lean in ((-0.85, 2.55, 1.0, -6), (0.72, 2.7, 0.8, 7), (0.05, 3.2, 0.72, -3)):
        out += spun([prism(0.16, stone, [0, 0, 0], "stone_", MID, round=0.03), box(0.06, 0.4, 0.03, [0, 0.3, 0.085], "iron", NEAR), box(0.24, 0.06, 0.03, [0, 0.53, 0.085], "iron", NEAR), box(0.86, 0.1, 0.34, [0, 0, 0.02], "wall", NEAR, round=0.02)], plus(x, dx), "dk", dz, roll=lean, size=size)
    # hooded figures cut out of board, one beside each doorway
    robe = [[-0.42, 0], [0.42, 0], [0.36, 0.5], [0.3, 1.0], [0.4, 1.3], [0.32, 1.62], [0.2, 1.9], [0.0, 2.08], [-0.2, 1.9], [-0.32, 1.62], [-0.4, 1.3], [-0.3, 1.0], [-0.36, 0.5]]
    fold = lambda a, b: [[a, 0.08], [a + 0.05, 0.08], [b + 0.02, 1.2], [b - 0.02, 1.2]]
    for s in (1, -1):
        fx = f"{s} * (xd - 1.96)"
        out += [prism(0.06, robe, [fx, "dk + 0.06", 0.05], "sheet_", MID, round=0.015), prism(0.03, [[-0.19, 1.42], [0.19, 1.42], [0.2, 1.66], [0.1, 1.86], [0, 1.92], [-0.1, 1.86], [-0.2, 1.66]], [fx, "dk + 0.06", 0.09], "black_", MID), *[prism(0.02, fold(a, b), [fx, "dk + 0.06", 0.085], "stone_", NEAR) for a, b in ((-0.3, -0.14), (-0.1, -0.05), (0.1, 0.06), (0.26, 0.16))], rod(0.025, [[0.46 * s, 0.0, 0], [0.5 * s, 2.2, 0]], [fx, "dk + 0.06", 0.09], "planks", NEAR), prism(0.03, [[0, 0], [0.24, 0.1], [0.52, 0.08], [0.78, -0.12], [0.5, 0.18], [0.22, 0.22], [0, 0.12]] if s < 0 else [[0, 0.12], [-0.22, 0.22], [-0.5, 0.18], [-0.78, -0.12], [-0.52, 0.08], [-0.24, 0.1], [0, 0]], [f"{fx} + {0.5 * s}", "dk + 2.2", 0.1], "steel_", NEAR)]
        out += spun(flat_skull(), fx, "dk + 1.72", 0.12, size=0.36)
    # the painted moon, hills, a crooked tree and bats
    bat = [[-0.5, 0.06], [-0.3, -0.06], [-0.18, 0.02], [-0.06, -0.1], [0.06, -0.1], [0.18, 0.02], [0.3, -0.06], [0.5, 0.06], [0.24, 0.16], [0.08, 0.06], [0.05, 0.14], [-0.05, 0.14], [-0.08, 0.06], [-0.24, 0.16]]
    out += [prism(0.03, ngon(0.78, 24), [0, "dk + 1.6", 0.03], "lamp_", MID), prism(0.04, [[-1.35, 0], [1.35, 0], [1.35, 0.3], [0.9, 0.52], [0.4, 0.36], [-0.1, 0.6], [-0.7, 0.42], [-1.35, 0.5]], [0, "dk + 0.05", 0.05], "wall_night", NEAR), prism(0.03, bat, [0.2, "dk + 1.86", 0.06], "black_", NEAR), prism(0.03, [[round(a * 0.6, 3), round(b * 0.6, 3)] for a, b in bat], [-0.42, "dk + 1.42", 0.06], "black_", NEAR, turn=[0, 0, 12])]
    return out


# ------------------------------------------------------------------ the whole
FIXED = dict(stone_="stone", iron="iron_black", dark="shadow_gap", planks="weathered", steel_="steel_brushed", bone="ivory", black_="lacquer_black", sheet_="chalk", bat_="graphite", bulb_red_="signal_red", lamp_="signal_amber", door_="lacquer_black", glass_dark="oven_black", wall_night="enamel_night", pad="leather_tan", bark="bark_dark", blood="enamel_red", side="skirt")  # the colours that are no parameter, under their working names
half_ = "hw"
SUMS = dict(dk="0.6", zd="4.4", zp="3.25", depth="d - zd - 1.05", deep="depth - 1.2", zr="0.45", tw="clamp(w * 0.135, 2.5, 3.8)", tc="w / 2 - tw / 2 - 0.15", hw="w / 2 - tw + 0.2", hp="w / 2 - tw - 0.15", ar="clamp(hw * 0.19, 1.2, 1.6)", yb="dk + 3.05", up="clamp((h - 5.9) / 4.1, 0.8, 1.25)", yt="yb + 3.32 * up", yr="yb + 2.7 * up", yn="yb + 3.62 * up", xd="hp - 1.6", xa="hw * 0.6", xs="max(2.2, xd - 1.7)", ls="min(1.3, (hw - 1.2) / 5.6)",
            most="xd - 2.2 + w / 2 - 2.4", base_=f"0.9 + {math.pi * R * 2:.5f} + 2 * (xd - 1.5) + deep - 1.5 + {2 * math.pi * U:.5f} + deep - 4 * 0.85 - 1.5 + 2 * xd - 3", shown=f"max(2, floor((5.61 + 2 * (xd - 1.5)) / max(3.95, (base_ + 0.4) / {MOST})))", gap=f"(0.9 + {math.pi * R:.5f} + 2 * (xd - 1.5)) / shown", nc=f"min({MOST}, floor((base_ + 2 * most) / gap))", fold="(nc * gap - base_) / 2", back="min(xd + w / 2 - 3.9, 2 * xd - 3.3 + fold)", ahead="2 * xd - 3 - back + fold", speed=str(SPEED),
            sx="(nb % 2 == 0 ? 1 : 1.5) * 2 * hp / nb", ng="round(w / 1.7)", nb="round(2 * hp / 0.8)", np="max(3, round(2 * hp / 2.9))", nw="round(2 * hp / 1.5)", nf="round((xs - 0.85) * 2 / 1.25)", ne="max(1, round((w / 2 - 1.05 - xs) / 1.3))", ns="3", nq="floor((yt - 1.5) / 0.42) - 1")
SEQUENCE = ("dk", "zd", "zp", "depth", "deep", "zr", "tw", "tc", "hw", "hp", "ar", "yb", "up", "yt", "yr", "yn", "xd", "xa", "xs", "ls", "most", "base_", "shown", "gap", "nc", "fold", "back", "ahead", "speed", "ng", "nb", "sx", "np", "nw", "nf", "ne", "ns", "nq")


def ride():
    acting, moving = figures()
    flaps, swinging = doors()
    parts = flat_list([house(), towers(), porch(), front_edge(), acting, car(), flaps, sign(), booth(), yard()])
    swap = lambda m: [swap(q) for q in m] if isinstance(m, list) else FIXED.get(m, m)
    ahead = lambda at: [at[0], at[1], plus(at[2], "zs")]  # all is reckoned from the front wall; the whole stands about the middle of its ground
    for p in parts:
        p["material"], p["at"] = swap(p["material"]), ahead(p["at"])
        if "faces" in p:
            p["faces"] = {k: swap(m) for k, m in p["faces"].items()}
    for m in [*moving, *swinging]:
        if "at" in m:
            m["at"] = ahead(m["at"])
    way = [[x, 0, plus(z, "zs")] for x, z in along(0, len(LINE) - 1)]
    sums = {**{k: SUMS[k] for k in SEQUENCE}, **STARTS, **stands(), "zs": "d / 2 - zd - 1.05"}
    run = dict(id="cars", name=two("Dar partida", "Start the cars"), kind="track", axis=[0, 1, 0], at=[0, 0, 0], each="nc", start="(i + 0.5) * gap", span=0.8, path=[*way[:-1], way[0]], open="whole", seconds="whole / speed", loop=True)
    for p in parts:
        if p.get("moves") == "car":
            p["moves"] = "cars"
    return recipe("ghost_train", "Ghost train", "Market sizes: travelling fronts are 15 to 30 m long, 9 to 14 m deep with the porch and 8 to 12 m high; cars for two about 1.15 m wide and 1.5 m long, at walking pace; doorways about 2 m wide. Measured from photographs: no maker's sheet was found", ["w", "h", "d"],
        [length("w", "Comprimento", "Length", 24, 16, 28, "x"), length("h", "Altura", "Height", 10, 9.2, 12.5, "y"), length("d", "Profundidade", "Depth", 13, 12.6, 16, "z"), switch("lit", "Luzes", "Lights", True), stuff("wall", "Pedra da fachada", "Stone of the front", "stone_rubble", "masonry paint"), stuff("brick", "Tijolo das torres", "Brick of the towers", "brick_dark", "masonry paint"), stuff("roof", "Telhado das torres", "Roof of the towers", "roof_slate", "roofing paint metal"), PAINT("glow", "Arcos e abóboras", "Arches and pumpkins", "enamel_orange"), PAINT("slime", "Verde dos fantasmas", "Ghostly green", "enamel_green"), PAINT("skirt", "Painéis e laterais", "Panels and sides", "enamel_purple")],
        parts, sums, over=0.3, clear=dict(front=2), moving=[run, *swinging, *moving],
        lights=[dict(at=["(i - 1.5) * hp / 2", "yb - 0.5", "zs + 1.6"], count=4, lumens=2200, kelvin=2700, when="lit"), dict(at=["(i == 0 ? -1 : 1) * xa", "yb + 1.9", "zs + 1.2"], count=2, lumens=2200, kelvin=4500, when="lit"), dict(at=["(i - 1) * (w / 2 - 1.5)", "yb + 0.6", "zs + 5.2"], count=3, lumens=4200, kelvin=3000, when="lit")],
        anchors=[anchor("way_in", "stand", ["xs", "dk", "zs + zd - 0.6"], 180), anchor("operator", "hand", ["w / 2 - 1.5", "dk + 1", "zs + 2.7"], 180)],
        facts=[fact("cars", "Carrinhos", "Cars", "nc"), fact("seats", "Lugares", "Seats", "2 * nc"), fact("line", "Comprimento do percurso", "Length of the ride", "whole", "m")])


if __name__ == "__main__":
    save(ride())
