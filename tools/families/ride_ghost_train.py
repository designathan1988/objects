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
MOST = 14  # cars at most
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
        q, f = dict(p), lambda v: round(v * size, 4) if isinstance(v, (int, float)) else v
        px, py, pz = p["at"]
        half = p["size"][1] / 2 if p["shape"] in ("box", "cyl", "puff") else 0
        ax, ay = px * co(roll) - (py + half) * si(roll), px * si(roll) + (py + half) * co(roll)
        q["at"] = [plus(x, f(ax)), plus(y, f(ay - half)), plus(z, f(pz))]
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


def arch(x, foot, r, tall, m="glow", lv=NEAR, z=0.2):
    """Stones round an opening: jambs up to where the half circle begins, then a ring of wedges."""
    ring = f"(180 * (j + 0.5) / {STONES})"
    out = [prism(0.34, [[-0.17, round(-math.pi * (r + 0.02) / STONES / 2 + 0.012, 4)], [0.2, round(-math.pi * (r + 0.36) / STONES / 2 + 0.014, 4)], [0.2, round(math.pi * (r + 0.36) / STONES / 2 - 0.014, 4)], [-0.17, round(math.pi * (r + 0.02) / STONES / 2 - 0.012, 4)]], [f"{x} + {r + 0.17} * cos{ring}", f"{foot} + {tall} + {r + 0.17} * sin{ring}", z], m, lv, count=STONES, let=dict(j="i"), turn=[0, 0, ring], round=0.02)]
    many = max(2, round(tall / 0.42))
    out.append(box("0.34 + 0.05 * (floor(i / 2) % 2)", round(tall / many - 0.02, 4), 0.32, [f"{x} + (i % 2 == 0 ? -1 : 1) * {r + 0.17}", f"{foot} + {tall / many:.4f} * floor(i / 2) + 0.01", z], m, lv, count=2 * many, round=0.02))
    out.append(prism(0.3, [[r + 0.34, 0], [r + 0.34, tall], *[[round((r + 0.34) * co(a), 4), round(tall + (r + 0.34) * si(a), 4)] for a in range(20, 180, 20)], [-r - 0.34, tall], [-r - 0.34, 0], [-r, 0], [-r, tall], *[[round(r * co(a), 4), round(tall + r * si(a), 4)] for a in range(160, 0, -20)], [r, tall], [r, 0]], [x, foot, z], m, FROM_MID))
    return out


def hole(x, foot, r, tall):
    """The outline of an arched opening, anticlockwise."""
    return [[plus(x, a), plus(foot, b)] for a, b in ((-r, 0), (r, 0), (r, tall), *[(round(r * co(a), 4), round(tall + r * si(a), 4)) for a in range(20, 180, 20)], (-r, tall))]


DOOR, DTALL = 1.02, 1.55  # half the doorway, and where its arch begins
ARCH, ATALL = 1.25, 0.95  # the same for the openings on the balcony


def house():
    """Front wall with its two doorways, upper wall with two arched openings and a stepped top edged with bulbs, body behind, roof."""
    half = "(w / 2 - 2.5)"
    out = [prism(0.24, [[f"0 - {half}", 0], [half, 0], [half, "yb - dk"], [f"0 - {half}", "yb - dk"]], [0, "dk", -0.12], "wall", ALL, holes=[hole("xd", 0.01, DOOR, DTALL), hole("0 - xd", 0.01, DOOR, DTALL)])]
    # the upper wall: battlements that climb to a gable in the middle
    top = [(1.0, 2.75), (1.0, 3.2), (0.86, 3.2), (0.86, 2.75), (0.7, 2.75), (0.7, 3.2), (0.56, 3.2), (0.56, 2.9), (0.42, 3.0), (0.42, 3.45), (0.3, 3.45), (0.3, 3.15), (0.2, 3.5), (0.0, 4.35)]
    edge = [[f"{half} * {a}", f"{b} * up"] for a, b in top] + [[f"0 - {half} * {a}", f"{b} * up"] for a, b in top[-2::-1]]
    out.append(prism(0.24, [[f"0 - {half}", 0], [half, 0], *edge], [0, "yb", -0.12], "wall", ALL, holes=[hole("xa", 0.32, ARCH, ATALL), hole("0 - xa", 0.32, ARCH, ATALL)]))
    for s in (1, -1):  # bulbs along it, one straight at a time, level or upright
        for (a0, b0), (a1, b1) in zip(top, top[1:]):
            if abs(b0 - b1) < 0.01:
                out.append(strip(f"max(0.12, floor({half} * {a0 - a1:.3f} / 0.12) * 0.12)", 0.12, [f"{s} * {half} * {(a0 + a1) / 2:.3f}", f"yb + {b0} * up - 0.12", 0.02], "bulbs_red", MID))
    slope = "atan2(0.85 * up, 0.2 * (w / 2 - 2.5))"
    out.append(prism(0.05, [["0 - gl / 2", -0.07], ["gl / 2", -0.07], ["gl / 2", 0.07], ["0 - gl / 2", 0.07]], [f"{side} * 0.1 * {half}", "yb + 3.925 * up", 0.02], "glow", MID, count=2, turn=[0, 0, f"0 - {side} * {slope}"], let=dict(gl=f"sqrt(0.7225 * up * up + 0.04 * {half} * {half})")))
    # body: side walls, back, roof, all of board; dark passages behind the doorways, and dark rooms behind the openings above
    body = "(depth - 0.2)"
    out += [box(0.12, "yr - 0.1", body, [f"{side} * (w / 2 - 0.5)", 0.1, f"0 - {body} / 2 - 0.2"], "side", ALL, count=2, fit=True), box("w - 1.12", "yr - 0.1", 0.12, [0, 0.1, "0 - depth"], "side", ALL, fit=True), prism("w - 0.7", [[0, 0], ["depth + 0.1", 0.3], ["depth + 0.1", 0.38], [0, 0.1]], [0, "yr - 0.2", "0 - depth - 0.12"], "side", ALL, turn=[0, -90, 0]), box("w - 1.2", "dk - 0.06", "depth - 0.1", [0, 0.05, "0 - depth / 2"], "dark", MID),
            box("w - 1.2", 0.06, "depth - 0.2", [0, "dk - 0.06", "0 - depth / 2 - 0.05"], "planks", MID), box(0.06, 2.75, 1.9, [f"(i % 2 == 0 ? -1 : 1) * xd + (i < 2 ? -1 : 1) * {DOOR + 0.1}", "dk", -1.25], "dark", MID, count=4), box(2.3, 0.05, 1.9, [f"{side} * xd", "dk + 2.75", -1.25], "dark", MID, count=2), box("w - 5", "yr - yb - 0.4", 0.06, [0, "yb + 0.05", -1.3], "dark", MID), box("w - 5", 0.08, 1.2, [0, "yb - 0.04", -0.7], "planks", MID)]
    # what one sees through the openings: a cold glow, and eyes in the dark
    out += lit([ball(0.05, ["(i < 6 ? -1 : 1) * xd + 0.35 * (floor(i / 2) % 3 - 1) + (i % 2 == 0 ? -0.075 : 0.075)", "dk + 1.5 + 0.4 * rand(floor(i / 2))", -2.1], "bulb_lime", NEAR, count=12)])
    return out + arch("xd", "dk", DOOR, DTALL) + arch("0 - xd", "dk", DOOR, DTALL) + arch("xa", "yb + 0.32", ARCH, ATALL) + arch("0 - xa", "yb + 0.32", ARCH, ATALL)


def towers():
    """Two brick towers with stone corners, tall lit windows with things that look out, a cornice, a steep slate roof with an iron crest and a dormer."""
    x, W, D = f"{side} * (w / 2 - 1.45)", 2.7, 2.3
    kx = "(k == 0 ? -1 : 1) * (w / 2 - 1.45)"
    out = [box(W, "yt", D, [x, 0, -0.35], "brick", ALL, count=2, hide="bottom", fit=True), box(W + 0.3, 0.9, D + 0.3, [x, 0, -0.35], "wall", MID, count=2, hide="bottom", fit=True), box(W + 0.4, 0.12, D + 0.4, [x, 0.9, -0.35], "stone_", NEAR, count=2, round=0.02), box(W + 0.3, 0.16, D + 0.3, [x, "yb - 0.1", -0.35], "stone_", MID, count=2, round=0.02), box(W + 0.36, 0.22, D + 0.36, [x, "yt - 0.12", -0.35], "stone_", MID, count=2, round=0.03), box(W + 0.62, 0.14, D + 0.62, [x, "yt + 0.1", -0.35], "stone_", MID, count=2, round=0.03),
           box("0.3 + 0.12 * (floor(i / 4) % 2)", 0.3, "0.42 - 0.12 * (floor(i / 4) % 2)", [f"(floor(i / 2) % 2 == 0 ? -1 : 1) * (w / 2 - 1.45) + (i % 2 == 0 ? -1 : 1) * {W / 2 - 0.1}", "1.1 + 0.42 * floor(i / 4) + (1.1 + 0.42 * floor(i / 4) > yb - 0.45 ? 0.55 : 0)", 0.68], "stone_", NEAR, count="4 * nq", round=0.015),
           box(0.13, 0.26, 0.2, [f"{kx} + {W / 2 + 0.05} * (j - 4) / 4.4", "yt - 0.38", 0.9], "stone_", NEAR, count=18, let=dict(k="floor(i / 9)", j="i % 9")),
           # roof: a steep lower part that stops at a crest
           box(W + 0.3, "h - yt - 0.75", D + 0.3, [x, "yt + 0.24", -0.35], "roof", ALL, count=2, taper=0.42, hide="bottom"), box(1.42, 0.1, 1.26, [x, "h - 0.53", -0.35], "stone_", MID, count=2, round=0.02), box(0.035, 0.3, 0.035, [f"{kx} + (j < 7 ? (j - 3) * 0.2 : (j - 10) * 0.2)", "h - 0.43", "j < 7 ? 0.2 : -0.9"], "iron", NEAR, count=28, let=dict(k="floor(i / 14)", j="i % 14")), rod(0.02, [[-0.64, 0, 0.55], [0.64, 0, 0.55], [0.64, 0, -0.55], [-0.64, 0, -0.55], [-0.64, 0, 0.55]], [x, "h - 0.28", -0.35], "iron", MID, count=2)]
    # windows: pointed, a cross of iron, warm light, a shape behind; one below, one above on each tower, and one round in the dormer
    point = [[-0.5, 0], [0.5, 0], [0.5, 1.0], [0.44, 1.24], [0.28, 1.46], [0.0, 1.66], [-0.28, 1.46], [-0.44, 1.24], [-0.5, 1.0]]
    big = [[round(a * 1.32, 3), round((b - 0.6) * 1.18 + 0.6, 3)] for a, b in point]
    at = lambda z, up=0: ["(i % 2 == 0 ? -1 : 1) * (w / 2 - 1.45)", plus("i < 2 ? yb + 1.0 * up : 1.5", up), z]
    cut_ = 'when="i == 0 || i == 2 || i == 1 || i == 3"'
    out += [prism(0.12, big, at(0.82), "stone_", MID, count=4, round=0.02), prism(0.06, point, at(0.87), "glass_dark", MID, count=4), prism(0.02, point, at(0.905), "bulb_gold", MID, count=4, when="lit"), box(0.05, 1.6, 0.04, at(0.925), "iron", NEAR, count=4), box(1.0, 0.05, 0.04, ["(i % 2 == 0 ? -1 : 1) * (w / 2 - 1.45)", "(i % 4 < 2 ? yb + 1.0 * up : 1.5) + (i < 4 ? 0.5 : 1.0)", 0.925], "iron", NEAR, count=8), box(1.4, 0.12, 0.26, at(0.9, -0.12), "stone_", NEAR, count=4, round=0.02),
            prism(0.012, [[-0.34, 0.02], [0.34, 0.02], [0.3, 0.42], [0.14, 0.56], [0.17, 0.74], [0.08, 0.88], [0.16, 1.06], [0.0, 0.94], [-0.16, 1.06], [-0.08, 0.88], [-0.17, 0.74], [-0.14, 0.56], [-0.3, 0.42]], ["(i == 0 ? -1 : 1) * (w / 2 - 1.45)", "yb + 1.0 * up", 0.921], "iron", NEAR, count=2),
            prism(0.9, [[-0.55, 0], [0.55, 0], [0.55, 0.62], [0, 1.12], [-0.55, 0.62]], [x, "yt + 0.32", 0.42], "stone_", MID, count=2), prism(1.0, [[-0.7, 0.5], [0, 1.14], [0.7, 0.5], [0.7, 0.6], [0, 1.25], [-0.7, 0.6]], [x, "yt + 0.32", 0.42], "roof", MID, count=2), prism(0.03, ngon(0.3, 14), [x, "yt + 0.8", 0.88], "bulb_gold", MID, count=2, when="lit"), prism(0.02, ngon(0.3, 14), [x, "yt + 0.8", 0.874], "glass_dark", MID, count=2, when="!lit"), box(0.04, 0.6, 0.03, [x, "yt + 0.5", 0.9], "iron", NEAR, count=2), box(0.6, 0.04, 0.03, [x, "yt + 0.78", 0.9], "iron", NEAR, count=2), cyl(0.03, 0.5, [x, "h - 0.5", -0.35], "iron", MID, count=2, top=0.008)]
    return out


# ------------------------------------------------------------------ the porch
def porch():
    """Deck on a painted skirt, rail and running boards, arcade of stone piers under the balcony, bulbs in rows beneath it, web railings, steps, fence."""
    half = "(w / 2 - 2.85)"
    out = [box("w - 0.2", 0.07, "zd + 0.05", [0, "dk - 0.07", "zd / 2"], "planks", ALL), box("w - 0.2", "dk - 0.07", 0.06, [0, 0, "zd - 0.04"], "skirt", ALL, hide="top bottom"), box(0.06, "dk - 0.07", "zd - 0.1", [f"{side} * (w / 2 - 0.15)", 0, "zd / 2"], "skirt", MID, count=2), box("w - 0.18", 0.09, 0.05, [0, "dk - 0.09", "zd + 0.03"], "glow", MID)]
    # gravestones and grass painted on the skirt, cut out of board
    grave = [[-0.2, 0], [0.2, 0], [0.2, 0.24], [0.14, 0.36], [0, 0.42], [-0.14, 0.36], [-0.2, 0.24]]
    out += [prism(0.03, grave, ["(i + 0.5 - ng / 2) * (w - 0.8) / ng", 0.02, "zd + 0.005"], ["stone_", "wall"], NEAR, count="ng", turn=[0, 0, "(rand(i) - 0.5) * 16"], pick="i"), prism(0.02, [[-0.5, 0], [0.5, 0], [0.42, 0.12], [0.34, 0.03], [0.22, 0.17], [0.12, 0.03], [0.0, 0.14], [-0.1, 0.03], [-0.24, 0.18], [-0.32, 0.03], [-0.44, 0.13]], ["(i + 1 - ng / 2) * (w - 0.8) / ng", 0.02, "zd + 0.025"], "slime", NEAR, count="ng - 1")]
    # the rail: a guide in the middle, a board under each wheel; it goes in at both doorways
    front = [[0, 0]]
    line = lambda aside: [[a, 0, b] for a, b in along(0, 4, aside)]
    ends = lambda aside: [[plus("0 - xd", round(aside, 3)), 0, -2.2], *line(aside), [plus("xd", round(-aside, 3)), 0, -2.2]]
    out += [part("tube", "steel_", MID, [0, "dk", 0], points=[[-0.035, 0.0], [0.035, 0.0], [0.035, 0.05], [-0.035, 0.05]], path=ends(0.0)), *[part("tube", "rubber", MID, [0, "dk", 0], points=[[-0.09, 0.0], [0.09, 0.0], [0.09, 0.012], [-0.09, 0.012]], path=ends(a)) for a in (0.42, -0.42)]]
    # balcony: slab with a wavy fascia, bulbs on its edge, rows of bulbs beneath
    out += [box(f"2 * {half}", 0.16, "zp + 0.1", [0, "yb - 0.16", "zp / 2 + 0.05"], "planks", ALL), box(f"2 * {half} + 0.1", 0.34, 0.1, [0, "yb - 0.24", "zp + 0.14"], "glow", ALL, round=0.02), strip(f"floor(2 * {half} / 0.12) * 0.12", 0.12, [0, "yb - 0.13", "zp + 0.205"], "bulbs_warm", MID),
            prism(0.03, [[-0.06, -0.06], ["zp - 0.55", -0.06], ["zp - 0.55", 0.06], [-0.06, 0.06]], [f"(i + 0.5 - nr_ / 2) * 2 * {half} / nr_", "yb - 0.175", 0.35], ["bulbs_warm", "bulbs_red", "bulbs_green"], MID, count="nr_", pick="i", fit=True, when="lit", turn=[0, -90, -90])]
    # piers and flat arches between them, with a skull on every pier
    px = f"(i - np / 2) * 2 * {half} / np"
    span = f"(2 * {half} / np - 0.5)"
    out += [box(0.5, "yb - dk - 0.24", 0.42, [px, "dk", "zp - 0.06"], "wall", ALL, count="np + 1", fit=True, hide="top bottom"), box(0.62, 0.3, 0.54, [px, "dk", "zp - 0.06"], "stone_", MID, count="np + 1", round=0.02), box(0.6, 0.12, 0.52, [px, "yb - 0.98", "zp - 0.06"], "stone_", MID, count="np + 1", round=0.02)]
    haunch = [["0 - span / 2", 0], *[[f"0 - span / 2 * {co(a):.4f}", f"0.52 * {si(a):.4f}"] for a in range(15, 180, 15)], ["span / 2", 0], ["span / 2", 0.62], ["0 - span / 2", 0.62]][::-1]
    out += [prism(0.3, haunch, [f"(i + 0.5 - np / 2) * 2 * {half} / np", "yb - 0.86", "zp - 0.06"], "wall", MID, count="np", let=dict(span=span))]
    out += [prism(0.36, [[0.0, -0.13], [0.16, -0.15], [0.16, 0.15], [0.0, 0.13]], [f"(k + 0.5 - np / 2) * 2 * {half} / np + (span / 2 - 0.02) * cos(a_)", "yb - 0.86 + 0.5 * sin(a_)", "zp - 0.06"], "glow", NEAR, count="np * 9", let=dict(k="floor(i / 9)", a_="(i % 9 + 0.5) * 20", span=span), turn=[0, 0, "a_"], round=0.012)]
    out += spun(skull(False), "sx", "yb - 0.62", "zp + 0.19", size=0.36, count="np + 1", let=lets(sx=px))
    # webs in the railing of the balcony
    out += railing("nw", half, "yb", "zp + 0.02", 0.95)
    return out


def web(wide, tall):
    """A spider's web in a frame: spokes from a low middle, and three rounds of threads that sag. Numbers are shares of the bay."""
    hub, out = (0.5, 0.3), []
    rim = [(0, 0), (0, 0.5), (0, 1), (0.25, 1), (0.5, 1), (0.75, 1), (1, 1), (1, 0.5), (1, 0)]
    at = lambda a, b: [f"({wide}) * {a - 0.5:.4f}", round(tall * b, 4), 0]
    spokes = []
    for q, (a, b) in enumerate(rim):
        spokes += [at(*hub), at(a, b)] if q % 2 == 0 else [at(a, b), at(*hub)]
    clean = [p for q, p in enumerate(spokes) if q == 0 or p != spokes[q - 1]]
    rounds = [[at(hub[0] + (a - hub[0]) * t, hub[1] + (b - hub[1]) * t) for a, b in rim] for t in (0.36, 0.68)]
    return clean, rounds


def railing(many, half, y, z, tall, m="iron", when=None):
    """Bays of web between posts under a rail."""
    clean, rounds = web(f"2 * {half} / ({many}) - 0.08", tall - 0.12)
    x = f"(i + 0.5 - ({many}) / 2) * 2 * {half} / ({many})"
    out = [rod(0.028, [[f"0 - {half}", tall, 0], [half, tall, 0]], [0, y, z], m, MID), rod(0.02, [[f"0 - {half}", 0.08, 0], [half, 0.08, 0]], [0, y, z], m, NEAR), box(0.07, tall, 0.07, [f"(i - ({many}) / 2) * 2 * {half} / ({many})", y, z], m, MID, count=f"{many} + 1"), box(f"2 * {half}", 0.5, 0.01, [0, f"{y} + 0.25", z], m, [2, 2], count=0)]
    # one line that draws all the spokes: out and back
    path = []
    for q in range(0, len(clean)):
        path.append(clean[q])
    out += [rod(0.009, [a, b], [x, plus(y, 0.08), z], m, NEAR, sides_=3, count=many) for a, b in zip(clean, clean[1:]) if a != b][::1]
    return out + [rod(0.008, r, [x, plus(y, 0.08), z], m, NEAR, sides_=3, count=many) for r in rounds]
