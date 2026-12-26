"""city.rides: the Evolution, a boom that goes over between two leaning A-frames with a wheel of gondolas at its end, made from photographs.
Usage: python tools/families/ride_evolution.py
The wheel hangs just over a round boarding platform with a railing. When the ride starts it goes down and the gondolas are tilted on their pins until the riders face the sky; then the boom
swings. Everything stays in a ball about the axle (its radius is `reach`), a metre or more over all that lies beneath it.
The drawing has its own frames: `boom` for what goes over (y from the axle, for both faces), `round_` for places on the wheel (x along the rim, y up, z outwards),
`leg` along the four legs (x across, y up the leg from the head, z out of the frame), `trestle` in the plane of the two frames (y up from the head)."""
import math

from lib import *
from ride_kamikaze import PLATE, add, booth, bulbs, co, drum, odd, pole, rod, si, star, times

M = "Market sizes: "
PAINT = lambda id, pt, en, d: stuff(id, pt, en, d, "paint metal")
on_fence = lambda p: {**p, "when": "fence"}
flat_ = lambda *p: flat_list(list(p))
own_ = lambda p: {l["id"]: l["is"] for l in p.get("let", [])}
lift = lambda p: times(0.5, p["size"][1]) if p["shape"] in ("box", "cyl", "puff") else 0  # these stand on their foot and turn about their middle
FIELDS = ("shape", "let", "size", "points", "path")
order = lambda q: {key: q[key] for key in (*FIELDS, *[c for c in q if c not in FIELDS]) if key in q}


# ------------------------------------------------------------------ the frames
def boom(*parts, both=True):
    """What goes over with the boom; `both`: the same on its rear face, where J is -1. k counts the copies of one face."""
    out = []
    for p in flat_(*parts):
        q, per = dict(p), p.get("count", 1)
        x, y, z = p["at"]
        a, b, c = p.get("turn", [0, 0, 0])
        q["at"] = [times("J", x), add("yc", y), times("J", z)] if both else [x, add("yc", y), z]
        if both:
            q["turn"] = [a, add(b, "90 - 90 * J"), times("J", c)]
            q["let"] = lets(**{"J": "i < n / 2 ? 1 : -1", **({} if per == 1 else {"k": "i % (n / 2)"}), **own_(p)})
            q["count"] = 2 if per == 1 else f"2 * ({per})"
        elif per != 1:
            q["let"] = lets(k="i", **own_(p))
        out.append(order({**q, "moves": "ease"}))
    return out


def round_(angle, r, *parts, many="ng", y="yw", moves="wheel"):
    """Places on the wheel, told once: `angle` and `r` in k, the number of the place; j counts the copies of a part within it."""
    out = []
    for p in flat_(*parts):
        q, per = dict(p), p.get("count", 1)
        x, v, z = p["at"]
        a, b, c = p.get("turn", [0, 0, 0])
        assert c == 0, "a part that rolls cannot be set round a circle"
        far = add(r, z)
        q["at"] = [add(times("sa", far), times("ca", x)), add(y, v), add(times("ca", far), times(-1, times("sa", x)) if not isinstance(x, str) else f"0 - ({x}) * sa")]
        q["turn"] = [a, add("a_", b), 0]
        q["let"] = lets(**({"k": "i"} if per == 1 else {"k": f"floor(i / ({per}))", "j": f"i % ({per})"}), a_=angle, sa="sin(a_)", ca="cos(a_)", **own_(p))
        q["count"] = many if per == 1 else f"({many}) * ({per})"
        out.append(order({**q, **({"moves": moves} if moves else {})}))
    return out


def leg(*parts, rear=None):
    """Along the legs: four of them, or the two in front (`rear` False) or behind (True). x across, y up from the head (so mostly below nought), z out."""
    out = []
    for p in flat_(*parts):
        q, per = dict(p), p.get("count", 1)
        o, e, w = p["at"]
        a, b, c = p.get("turn", [0, 0, 0])
        assert (a, b, c) == (0, 0, 0), "nothing turns within a leg"
        e = add(e, lift(p))
        many = 4 if rear is None else 2
        far = {None: "i < n / 2 ? 1 : -1", False: "1", True: "-1"}[rear]
        q["let"] = lets(**{"J": far, "S": f"floor(i * {many} / n) % 2 == 0 ? 1 : -1", **({} if per == 1 else {"k": f"i % (n / {many})"}), **own_(p), "o_": add(o), "e_": add(e), "w_": add(w)})
        q["at"] = ["S * (xh + o_ * cs - e_ * sn)", add("yh + o_ * cf * sn + e_ * cf * cs + w_ * sf", times(-1, lift(p)) if not isinstance(lift(p), str) else f"0 - ({lift(p)})"), "J * (zh - o_ * sf * sn - e_ * sf * cs + w_ * cf)"]
        q["turn"] = ["lx", "S * J * ly + 90 - 90 * J", "S * lz"]
        q["count"] = many if per == 1 else f"{many} * ({per})"
        out.append(order(q))
    return out


def trestle(*parts, rear=None):
    """In the plane of a leaning frame: x across, y up from the head, z out of it. Both frames, or one."""
    out = []
    for p in flat_(*parts):
        q, per = dict(p), p.get("count", 1)
        x, y, z = p["at"]
        a, b, c = p.get("turn", [0, 0, 0])
        assert b == 0 and c == 0, "nothing rolls within a frame"
        many, J = (2, "J") if rear is None else (1, "-1" if rear else "1")
        y = add(y, lift(p))
        if rear is None or per != 1:
            q["let"] = lets(**({"J": "i < n / 2 ? 1 : -1"} if rear is None else {}), **({} if per == 1 else {"k": f"i % (n / {many})"}), **own_(p))
        half_ = lift(p)
        q["at"] = [f"{J} * ({x})" if x else 0, add("yh", f"({y}) * cf", f"({z}) * sf", times(-1, half_) if not isinstance(half_, str) else f"0 - ({half_})"), f"{J} * (zh - ({y}) * sf + ({z}) * cf)"]
        q["turn"] = [add(a, "0 - phi"), f"90 - 90 * {J}", 0]
        q["count"] = many if per == 1 else f"{many} * ({per})"
        out.append(order(q))
    return out


side = "(i == 0 ? -1 : 1)"
board = lambda deep, points, x, y, z, m, lv=ALL, **k: prism(deep, points, [x, y, z], m, lv, **k)

# ------------------------------------------------------------------ the four legs and what joins them
LW, LD = 0.52, 0.42  # a leg across its frame and through it
teeth = lambda grow: [[-LW / 2 - grow, 0.3], [-LW / 2 - grow, 0], [-LW / 4, -0.75], [0, -0.08], [LW / 4, -1.05], [LW / 2 + grow, 0], [LW / 2 + grow, 0.3]]
PART1, PART2 = "(long * 0.34)", "(long * 0.7)"  # where red gives way to yellow, and yellow to white
beam_x = lambda s: f"(xh + (xf - xh) * {s})"  # half the way between the legs at a share of the way down
lamp_pair = lambda x, y: [board(0.05, [[-0.03, 0], [0.03, 0], [0.03, 0.3], [0.35, 0.3], [0.35, 0.35], [-0.35, 0.35], [-0.35, 0.3], [-0.03, 0.3]], x, y, 0, "graphite", NEAR), [[box(0.32, 0.24, 0.12, [f"{x} + {g * 0.2}", f"{y} + 0.33", 0.05], "graphite", MID, turn=[50, 0, 0], round=0.012), box(0.28, 0.2, 0.012, [f"{x} + {g * 0.2}", f"{y} + 0.31", 0.1], "lamp_cool", NEAR, turn=[50, 0, 0])] for g in (-1, 1)]]
V_ = lambda g: [[g * 0.95, "0 - span * 0.26", 0], [g * 0.12, "0 - span * 0.645", 0]]
LOW = lambda g, s: [f"{g} * lerp(0.12, {beam_x(0.95)} - 0.2, {s})", f"0 - span * lerp(0.66, 0.95, {s})", 0]
legs = [
    leg(box(LW, f"{PART1} + 0.1", LD, [0, f"0 - {PART1}", 0], "pa", ALL, round=0.012), box(LW - 0.004, f"{PART2} - {PART1}", LD - 0.004, [0, f"0 - {PART2}", 0], "pb", ALL, round=0.012), box(LW - 0.008, f"long - {PART2} - 0.12", LD - 0.008, [0, "0.12 - long", 0], "metal", ALL, round=0.012),
        prism(LD + 0.012, teeth(0.004), [0, f"0 - {PART1}", 0], "pa", MID), prism(LD + 0.008, teeth(0.002), [0, f"0 - {PART2}", 0], "pb", MID),
        # three rows of bulbs down the outer face, in the colour of the paint
        *[box(0.36, odd(f"{b} - {a} - 0.5"), 0.02, [0, f"0 - ({a} + {b}) / 2 - {odd(f'{b} - {a} - 0.5')} / 2 - 0.1", LD / 2 + 0.016], m, ALL, hide="back left right top bottom", fit=True, grain="y", when="lit") for a, b, m in (("0.7", PART1, "bulbs_red"), (PART1, PART2, "bulbs_warm"), (PART2, "long", "bulbs_white"))],
        # joint plates with bolts
        box(LW + 0.16, 0.05, LD + 0.16, [0, "(k == 0 ? 0 - long * 0.52 : 0.052 - long * 0.52)", 0], "pb", NEAR, count=2, round=0.004), box(0.05, 0.17, 0.05, ["(k == 0 ? -1 : 1) * 0.3", "0 - long * 0.52 - 0.034", 0.15], "steel", NEAR, count=2)),
    # feet: a shoe on a plate, on a block
    box(1.5, 0.16, 1.5, ["(i % 2 == 0 ? -1 : 1) * xf", 0, "(i < 2 ? 1 : -1) * (zf + 0.02)"], "concrete_fair", MID, count=4, round=0.02, hide="bottom"), box(1.0, 0.04, 1.0, ["(i % 2 == 0 ? -1 : 1) * xf", 0.16, "(i < 2 ? 1 : -1) * zf"], "graphite", MID, count=4), box(0.72, 0.34, 0.7, ["(i % 2 == 0 ? -1 : 1) * xf", 0.2, "(i < 2 ? 1 : -1) * zf"], "metal", ALL, count=4, taper=0.86, round=0.01),
    [box(0.07, 0.05, 0.07, [f"(i % 2 == 0 ? -1 : 1) * xf + {x}", 0.2, f"(i < 2 ? 1 : -1) * zf + {z}"], "steel", NEAR, count=4) for x, z in ((-0.42, 0.42), (0.42, 0.42))],
    trestle(box(f"2 * {beam_x(0.26)}", 0.26, 0.24, [0, "0 - span * 0.26 - 0.13", 0], "pb", ALL, round=0.01), box(f"2 * {beam_x(0.66)}", 0.24, 0.22, [0, "0 - span * 0.66 - 0.12", 0], "pb", ALL, round=0.01), [lamp_pair(f"{g} * {beam_x(0.66)} * {s}", "0 - span * 0.66 + 0.12") for g in (-1, 1) for s in (0.33, 0.72)],
            box(0.34, 0.4, 0.3, [f"{side.replace('i', 'k')} * {beam_x(0.66)}", "0 - span * 0.66 - 0.2", 0], "graphite", NEAR, count=2, round=0.01), box(0.3, 0.4, 0.3, [f"{side.replace('i', 'k')} * {beam_x(0.26)}", "0 - span * 0.26 - 0.2", 0], "graphite", NEAR, count=2, round=0.01)),
    # the rear frame alone has struts: nobody walks under it. Their stripes warn
    trestle([tube(0.055, V_(g), [0, 0, 0], "pb", ALL) for g in (-1, 1)], [tube(0.06, [LOW(g, 0), LOW(g, 1)], [0, 0, 0], "pb", ALL) for g in (-1, 1)], [tube(0.064, [LOW(g, 0.12 + 0.2 * q), LOW(g, 0.21 + 0.2 * q)], [0, 0, 0], "enamel_blue", MID) for g in (-1, 1) for q in range(4)], cyl(0.2, 0.26, [0, "0 - span * 0.66 - 0.13", 0], "graphite", NEAR, turn=[90, 0, 0]), rear=True)]

# the ladder stands on the back leg to the left of who looks at the rear: drawn in the leg's own frame, one leg alone
UP = lambda o, e, w: ["(xh + ({0}) * cs - ({1}) * sn)".format(o, e), "yh + ({0}) * cf * sn + ({1}) * cf * cs + ({2}) * sf".format(o, e, w), "0 - (zh - ({0}) * sf * sn - ({1}) * sf * cs + ({2}) * cf)".format(o, e, w)]
STEP = "(0 - 1.3 - 0.36 * i)"
ladder = [[rod(0.02, [UP(o, "1.9 - long", 0.36), UP(o, -0.9, 0.36)], [0, 0, 0], "steel_brushed", MID) for o in (-0.21, 0.21)], [rod(0.016, [UP(o, "1.9 - long", 0.95), UP(o, -0.9, 0.95)], [0, 0, 0], "steel_brushed", MID) for o in (-0.24, 0.24)],
          rod(0.012, [UP(-0.21, STEP, 0.36), UP(0.21, STEP, 0.36)], [0, 0, 0], "steel_brushed", NEAR, count="floor((long - 3.3) / 0.36)"), [rod(0.012, [UP(o, "0 - 1.3 - (long - 3.4) * i / 5", 0.2), UP(o, "0 - 1.3 - (long - 3.4) * i / 5", 0.95)], [0, 0, 0], "steel_brushed", NEAR, count=6) for o in (-0.225, 0.225)]]

# ------------------------------------------------------------------ the head: bearings, balcony, motors, the star before it
BY, BX, BZ = "(yc - 0.95)", 1.75, 3.05  # the balcony: its floor, half its width, how far it goes back
RAIL = [[-BX, -1.45], [-BX, -BZ], [BX, -BZ], [BX, -1.45]]
RIM_Z = 2.62
head = [
    [board(0.5, [[-1.0, -1.0, 0.05], [1.0, -1.0, 0.05], [0.72, 0.3, 0.2], [0.4, 0.72, 0.2], [-0.4, 0.72, 0.2], [-0.72, 0.3, 0.2]], 0, "yc", f"{g} * zh", "pa", ALL, round=0.014) for g in (1, -1)], [drum(0.6, 0.12, 0, "yc", f"{g} * (zh + 0.3)", "metal", MID, round=0.012) for g in (1, -1)], [drum(0.46, 0.62, 0, "yc", f"{g} * (zh - 0.45)", "steel_brushed", MID) for g in (1, -1)],
    [box(0.06, 0.06, 0.04, ["0.5 * cos(i * 36)", "yc + 0.5 * sin(i * 36) - 0.03", f"{g} * (zh + 0.375)"], "steel", NEAR, count=10, turn=[0, 0, "i * 36"]) for g in (1, -1)],
    # balcony on brackets, its railing with bars
    box(2 * BX, 0.06, BZ - 1.2, [0, BY, -(BZ + 1.2) / 2], "steel_tread", ALL, round=0.004), box(0.1, 0.16, BZ - 1.2, [f"(i - 1) * {BX - 0.1}", f"{BY} - 0.16", -(BZ + 1.2) / 2], "metal", MID, count=3), [prism(0.06, [[0, 0], [0, -0.9], [1.0, 0]], [g * 0.7, f"{BY} - 0.16", -1.65], "metal", NEAR, turn=[0, 90, 0]) for g in (-1, 1)],
    [rod(r, [[x, 0, z] for x, z in RAIL], [0, f"{BY} + {y}", 0], "metal", MID) for y, r in ((0.12, 0.014), (0.55, 0.014), (1.08, 0.022))],
    rod(0.02, [[0, 0, 0], [0, 1.08, 0]], [f"i < 6 ? {-BX} + {2 * BX / 5} * i : (i % 2 == 0 ? -1 : 1) * {BX}", f"{BY} + 0.04", f"i < 6 ? {-BZ} : (i < 8 ? -2.25 : -1.45)"], "metal", MID, count=10),
    rod(0.009, [[0.117 * (q // 2) - 0.007, 1.06 if (q // 2 + q) % 2 else 0.14, 0] for q in range(2, 58)], [-BX, BY, -BZ], "metal", NEAR), [rod(0.009, [[0, 1.06 if (q // 2 + q) % 2 else 0.14, 0.117 * (q // 2) - 0.007] for q in range(2, 28)], [g * BX, BY, -BZ], "metal", NEAR) for g in (-1, 1)],
    # three motors over the drum, their gearboxes, pipes
    drum(0.7, 0.5, 0, "yc", -2.05, "pa", MID, round=0.02), drum(0.76, 0.08, 0, "yc", -1.78, "steel", NEAR), drum(0.5, 0.04, 0, "yc", -2.32, "metal", NEAR), box(0.06, 0.06, 0.04, ["0.6 * cos(i * 45)", "yc + 0.6 * sin(i * 45) - 0.03", -2.31], "steel", NEAR, count=8, turn=[0, 0, "i * 45"]), [[box(0.62, 0.9, 0.66, [x, "yc + 0.72", -2.1], m, ALL, round=0.03), box(0.4, 0.3, 0.42, [x, "yc + 0.44", -2.1], "graphite", NEAR), box(0.63, 0.05, 0.5, [x, "yc + 1.4", -2.1], "graphite", NEAR)] for x, m in ((-0.82, "pa"), (0.0, "machine_grey"), (0.82, "pa"))],
    board(0.6, [[-0.5, 0], [0.5, 0], [1.18, 0.34], [1.18, 0.46], [-1.18, 0.46], [-1.18, 0.34]], 0, "yc", -2.1, "pa", MID), drum(0.15, 0.5, -0.82, "yc - 0.1", -2.35, "machine_grey", NEAR, round=0.02), drum(0.15, 0.5, 0.82, "yc - 0.1", -2.35, "machine_grey", NEAR, round=0.02), box(0.5, 0.8, 0.3, [1.3, f"{BY} + 0.06", -2.75], "machine_grey", NEAR, round=0.01), tube(0.03, [[0.82, "yc - 0.1", -2.5], [1.3, "yc - 0.1", -2.7], [1.3, f"{BY} + 0.8", -2.75]], [0, 0, 0], "rubber", NEAR, bend=0.1),
    # the wheel of bulbs before the head: a rim, a star that is open between its points, struts to the bearing
    lathe([[1.12, -0.07], [1.36, -0.07], [1.38, 0], [1.36, 0.07], [1.12, 0.07], [1.1, 0], [1.12, -0.07]], [0, "yc", RIM_Z], "pa", MID, turn=[90, 0, 0]), lathe([[1.1, 0.07], [1.38, 0.069]], [0, "yc", RIM_Z], "pa", FAR, turn=[-90, 0, 0]), prism(0.08, star(1.14, 0.52, 10), [0, "yc", RIM_Z], "pa", MID), prism(0.012, star(1.02, 0.52, 10), [0, "yc", RIM_Z + 0.047], "bulbs_red", ALL, fit=True, when="lit"), prism(0.012, star(0.78, 0.5, 10), [0, "yc", RIM_Z + 0.054], "bulbs_warm", MID, fit=True, when="lit"), prism(0.012, star(0.42, 0.5, 10), [0, "yc", RIM_Z + 0.061], "bulbs_white", NEAR, fit=True, when="lit"),
    bulbs(0.36, ["1.24 * cos(i * 360 / 21)", "yc + 1.24 * sin(i * 360 / 21) - 0.18", RIM_Z + 0.082], "bulbs_warm", MID, count=21, turn=[0, 0, "i * 360 / 21"]), [rod(0.03, [[0.42 * co(a), f"yc + {round(0.42 * si(a), 3)}", "zh + 0.3"], [0.72 * co(a), f"yc + {round(0.72 * si(a), 3)}", RIM_Z - 0.03]], [0, 0, 0], "metal", MID) for a in (45, 135, 225, 315)]]

# ------------------------------------------------------------------ the boom
FACE = 0.42  # half its depth
upper, lower = "(0.74 - 0.34 * ({0}) / (up - 1))", "(0.76 - 0.14 * ({0}) / (dw - 0.75))"  # half its width so far above and below the axle
zigzag = lambda w, y0, y1, teeth_=3: [[f"0 - {w(y0)}", f"0 - ({y0})"], *[[f"{w(y0)} * {round(-1 + 2 * (q + 1) / (2 * teeth_), 4)}", f"0 - ({y0}) - {0.45 if q % 2 == 0 else 0}"] for q in range(2 * teeth_ - 1)], [w(y0), f"0 - ({y0})"], [w(y1), f"0 - ({y1})"], [f"0 - {w(y1)}", f"0 - ({y1})"]][::-1]
low = lambda y: lower.format(y)
slant = lambda w, tall: [[f"0 - {w}", f"0.06 - {w}"], [w, f"{w} + 0.06"], [w, f"{w} + {tall + 0.06}"], [f"0 - {w}", f"{tall + 0.06} - {w}"]]
between = lambda y: f"(floor(({y}) / 0.12) * 0.12 + 0.06)"  # the next line between two rows of bulbs
B = FACE + 0.05
arm_ = [
    boom(board(2 * FACE, [[-0.76, 0], [0.76, 0], [0.4, "up - 1"], [-0.4, "up - 1"]], 0, 0, 0, "pa", ALL, round=0.014), board(2 * FACE, [[f"0 - {low('dw - 0.75')}", "0.75 - dw"], [low("dw - 0.75"), "0.75 - dw"], [0.76, 0.02], [-0.76, 0.02]], 0, 0, 0, "pb", ALL, round=0.014), drum(0.95, 1.3, 0, 0, 0, "pa", ALL, round=0.03), drum(0.72, 0.16, 0, 0, 0.74, "metal", MID), drum(0.72, 0.16, 0, 0, -0.74, "metal", MID),
         # joints, gussets, lifting eyes, the pipe down its side
         [box(f"2 * {w} + 0.18", 0.12, 2 * FACE + 0.18, [0, f"{y} - 0.06", 0], m, NEAR, round=0.006) for w, y, m in ((upper.format("up * 0.45"), "up * 0.45", "pa"), (low("dw * 0.5"), "0 - dw * 0.5", "pb"))], box(0.05, 0.19, 0.05, [f"(k % 2 == 0 ? -1 : 1) * ({upper.format('up * 0.45')} + 0.05)", "up * 0.45 - 0.095", "(floor(k / 2) - 1) * 0.36"], "steel", NEAR, count=6),
         [prism(0.03, [[0, 0], [0.2, 0], [0, 0.45]], [f"{g} * {upper.format('up * 0.45')}", "up * 0.45 + 0.06", z], "pa", NEAR, turn=[0, 0 if g > 0 else 180, 0]) for g in (1, -1) for z in (-0.2, 0.2)], tube(0.03, [["0.8", -0.8, 0.1], [f"{low('dw - 1.2')} + 0.05", "1.2 - dw", 0.1]], [0, 0, 0], "rubber", NEAR),
         # two pairs of lamps that look along it at the wheel
         [[rod(0.02, [[g * 0.5, "0 - dw * 0.62", 0], [g * 0.85, "0.1 - dw * 0.62", 0]], [0, 0, 0], "graphite", NEAR), box(0.2, 0.22, 0.32, [g * 0.92, "0.02 - dw * 0.62", 0], "graphite", NEAR, round=0.012), box(0.16, 0.012, 0.28, [g * 0.92, "0.012 - dw * 0.62", 0], "lamp_cool", NEAR)] for g in (1, -1)], both=False),
    boom(prism(0.03, zigzag(low, "(dw * 0.66)", "dw - 0.76"), [0, 0, FACE + 0.006], "metal", MID),
         # boards of bulbs on both faces: red with slanting bands above, yellow below, white at the end
         board(0.04, [[-0.64, 1.0], [0.64, 1.0], [0.4, "up - 1.7"], [-0.4, "up - 1.7"]], 0, 0, FACE + 0.02, "pa", ALL), prism(0.014, [[-0.54, 1.02], [0.54, 1.02], [0.54, between("up * 0.42")], [-0.54, between("up * 0.42")]], [0, 0, B], "bulbs_red", ALL, fit=True, when="lit"), prism(0.014, [[-0.42, between("up * 0.42 + 0.24")], [0.42, between("up * 0.42 + 0.24")], [0.42, between("up - 2.2")], [-0.42, between("up - 2.2")]], [0, 0, B], "bulbs_red", ALL, fit=True, when="lit"),
         prism(0.012, slant("w_", 0.36), [0, "1.68 + 0.96 * k", B + 0.008], "bulbs_warm", MID, let=dict(y_="1.68 + 0.96 * k", w_="y_ < up * 0.42 ? 0.54 : 0.42"), count="floor((up - 4.8) / 0.96) + 1", fit=True, when="y_ > up * 0.42 + 0.7 || y_ < up * 0.42 - 0.9 ? lit : 0"),
         board(0.04, [[f"0.04 - {low('dw - 1.1')}", "1.1 - dw"], [f"{low('dw - 1.1')} - 0.04", "1.1 - dw"], [0.7, -1.0], [-0.7, -1.0]], 0, 0, FACE + 0.02, "pb", ALL), prism(0.014, [[-0.54, between("0 - dw * 0.62")], [0.54, between("0 - dw * 0.62")], [0.54, -1.02], [-0.54, -1.02]], [0, 0, B], "bulbs_warm", ALL, fit=True, when="lit"), prism(0.014, [[-0.54, between("1.3 - dw")], [0.54, between("1.3 - dw")], [0.54, between("0 - dw * 0.62")], [-0.54, between("0 - dw * 0.62")]], [0, 0, B], "bulbs_white", ALL, fit=True, when="lit"))]

# ------------------------------------------------------------------ the sign: two boards of three straights with struts between them
TILT, MID_, END_, TALL = 9.0, 1.05, 2.1, 1.62  # an end piece leans by so much; half the middle piece, an end piece, how high they are
SZ = 0.66
ct, st = co(TILT), si(TILT)
sag = lambda u, v: (round(MID_ + u * ct + v * st, 4), round(v * ct - u * st, 4))  # a point of the right end piece: u outwards, v up from its top edge


def bent(grow):
    half_ = [(MID_ + grow * 0.08, grow), sag(END_ - 0.32, grow), sag(END_ + grow, -0.32), sag(END_ + grow, 0.32 - TALL), sag(END_ - 0.32, -TALL - grow), (round(sag(0, -TALL - grow)[0], 4), round(sag(0, -TALL - grow)[1], 4))]
    return [[-x, y] for x, y in half_] + [[x, y] for x, y in half_[::-1]]


u_ = 0.12  # a bulb: the letters stand on its grid, eight high
g8 = lambda *pts: [[round((x + 0.5) * u_, 3), round((y - 3.5) * u_, 3)] for x, y in pts]  # its edges run between the bulbs, which stand at whole multiples of 12 cm
GLYPH = {  # outline and holes, in bulbs from the left foot; how wide
    "E": (4, g8((0, 0), (4, 0), (4, 2), (2, 2), (2, 3), (3, 3), (3, 5), (2, 5), (2, 6), (4, 6), (4, 8), (0, 8)), None), "V": (5, g8((1.6, 0), (3.4, 0), (5, 8), (3.2, 8), (2.5, 3.6), (1.8, 8), (0, 8)), None), "O": (5, g8((0, 0), (5, 0), (5, 8), (0, 8)), g8((2, 2), (3, 2), (3, 6), (2, 6))), "L": (4, g8((0, 0), (4, 0), (4, 2), (2, 2), (2, 8), (0, 8)), None),
    "U": (5, g8((0, 0), (5, 0), (5, 8), (3, 8), (3, 2), (2, 2), (2, 8), (0, 8)), None), "T": (6, g8((2, 0), (4, 0), (4, 6), (6, 6), (6, 8), (0, 8), (0, 6), (2, 6)), None), "I": (2, g8((0, 0), (2, 0), (2, 8), (0, 8)), None), "N": (6, g8((0, 0), (2, 0), (2, 4), (4, 0), (6, 0), (6, 8), (4, 8), (4, 4), (2, 8), (0, 8)), None)}


BARS = {  # the same letters in plain bars for the far view: middle, width, height, lean
    "E": [(1, 4, 2, 8, 0), (3, 7, 2, 2, 0), (2.8, 4, 1.6, 2, 0), (3, 1, 2, 2, 0)], "V": [(1.3, 4, 1.7, 8, 12), (3.7, 4, 1.7, 8, -12)], "O": [(1, 4, 2, 8, 0), (4, 4, 2, 8, 0), (2.5, 7, 1.2, 2, 0), (2.5, 1, 1.2, 2, 0)], "L": [(1, 4, 2, 8, 0), (3, 1, 2, 2, 0)],
    "U": [(1, 4, 2, 8, 0), (4, 4, 2, 8, 0), (2.5, 1, 1.2, 2, 0)], "T": [(3, 3, 2, 6, 0), (3, 7, 6, 2, 0)], "I": [(1, 4, 2, 8, 0)], "N": [(0.9, 4, 1.8, 8, 0), (5.1, 4, 1.8, 8, 0), (3, 4, 1.8, 7, 27)]}


def word(text, s):
    """Three letters in the middle of one piece: s says which, -1, 0, 1."""
    out, gap = [], 0.09
    x = (0 if s == 0 else -0.05 * s) - (sum(GLYPH[c][0] for c in text) * u_ + gap * (len(text) - 1)) / 2
    for c in text:
        wide, line, hole = GLYPH[c]
        u, v = x - 0.06, -TALL / 2 - 0.06
        px, py = (u, v) if s == 0 else (round(s * (MID_ + (s * u + END_ / 2) * ct + v * st), 4), round(v * ct - (s * u + END_ / 2) * st, 4))
        for a, b, long, tall, lean in BARS[c]:
            du, dv, turn = a * u_, (b - 4) * u_, -s * TILT
            out.append(box(long * u_, tall * u_, 0.02, [round(px + du * co(turn) - dv * si(turn), 4), f"up + {round(py + du * si(turn) + dv * co(turn) - tall * u_ / 2, 4)}", SZ + 0.05], "bulbs_red", FAR, turn=[0, 0, turn + lean], hide="back left right top bottom", when="lit"))
        out.append(prism(0.03, line, [px, f"up + {round(py, 4)}", SZ + 0.05], "bulbs_red", MID, turn=[0, 0, -s * TILT], fit=True, when="lit", **({"holes": [hole]} if hole else {})))
        x += wide * u_ + gap
    return out


edge_ = lambda x, y, many, wide, turn: box(wide, many * u_, 0.02, [x, f"up + {round(y - many * u_ / 2, 4)}", SZ + 0.043], "bulbs_warm", MID, turn=[0, 0, turn], hide="back left right top bottom", fit=True, grain="y", when="lit")
ends = lambda u, v, many, turn: [edge_(g * sag(u, v)[0], sag(u, v)[1], many, u_, g * (turn - TILT)) for g in (1, -1)]
sign = [
    boom(board(0.05, bent(0), 0, "up", SZ, "enamel_cream", ALL), board(0.09, bent(0.025), 0, "up", SZ - 0.03, "metal", NEAR), word("EVO", -1), word("LUT", 0), word("ION", 1),
         # two rows of bulbs all round it
         [edge_(0, y, 17, u_, 90) for y in (-0.09, -0.21, 0.09 - TALL, 0.21 - TALL)], [ends(END_ / 2 - 0.1, v, 15, 90) for v in (-0.09, -0.21, 0.09 - TALL, 0.21 - TALL)], ends(END_ - 0.09, -TALL / 2, 9, 0),
         # frame on the back of each board, struts across to the other
         [rod(0.03, [[-MID_ - 1.9, y - 0.3, 0], [-MID_, y, 0], [MID_, y, 0], [MID_ + 1.9, y - 0.3, 0]], [0, "up", SZ - 0.1], "metal", NEAR) for y in (-0.35, -1.25)]),
    boom(box(2.3, 0.72, 0.96, [0, "up - 1.5", 0], "pa", ALL, round=0.02), box(1.0, 0.5, 0.9, [0, "up - 0.8", 0], "pa", MID, round=0.02), [rod(0.026, [[g * x, f"up - {y}", -SZ + 0.08], [g * x, f"up - {y}", SZ - 0.08]], [0, 0, 0], "graphite", MID) for g in (1, -1) for x, y in ((1.9, 0.5), (1.9, 1.4), (3.0, 0.7), (3.0, 1.55))], [rod(0.026, [[g * 1.0, "up - 1.4", 0], [g * 3.0, "up - 1.5", s * (SZ - 0.1)]], [0, 0, 0], "graphite", MID) for g in (1, -1) for s in (1, -1)], [tube(0.02, [[g * 0.3, "up - 1.9", 0.3], [g * 0.8, "up - 2.1", 0.45], [g * 1.2, "up - 1.75", 0.5], [g * 1.5, "up - 1.4", SZ - 0.1]], [0, 0, 0], "rubber", NEAR, bend=0.2) for g in (1, -1)], both=False)]

# ------------------------------------------------------------------ the wheel
STEP_ = "360 / ng"
SPOKE = f"(k + 0.5) * {STEP_}"
LEAN = lambda y0: f"atan2({y0}, tip - 0.6)"
wheel = [
    # slewing ring and gear at the boom's end, the motor beside it, the hub
    boom(cyl(0.74, 0.12, [0, "0.7 - dw", 0], "pb", MID, round=0.012), cyl(0.68, 0.12, [0, "0.58 - dw", 0], "graphite", MID), box(0.06, 0.05, 0.06, ["0.66 * cos(k * 30)", "0.82 - dw", "0.66 * sin(k * 30)"], "steel", NEAR, count=12, turn=[0, "0 - k * 30", 0]), box(0.5, 0.75, 0.5, [0.72, "0.84 - dw", 0], "pb", MID, round=0.03), cyl(0.17, 0.4, [0.72, "1.58 - dw", 0], "graphite", NEAR, round=0.02), prism(0.04, [[0, 0], [0.3, 0], [0, 0.5]], ["(k % 2 == 0 ? -1 : 1) * 0.44", "0.82 - dw", "(k < 2 ? -1 : 1) * 0.3"], "pb", NEAR, count=4, turn=[0, "k % 2 == 0 ? 180 : 0", 0]), both=False),
    [{**p, "moves": "wheel"} for p in (cyl(0.56, 1.1, [0, "yw - 0.52", 0], "metal", ALL, round=0.02), cyl(0.7, 0.05, [0, "yw + 0.32", 0], "metal", MID), cyl(0.7, 0.05, [0, "yw - 0.42", 0], "metal", MID), cyl(0.62, 0.05, [0, "yw - 0.57", 0], "pa", MID), prism(0.02, star(0.55, 0.5, 10), [0, "yw - 0.578", 0], "bulbs_warm", MID, turn=[90, 0, 0], fit=True, when="lit"))],
    round_(SPOKE, 0, rod(0.042, [[0, 0.34, 0.5], [0, 0.05, "tip"]], [0, 0, 0], "metal", ALL), rod(0.042, [[0, -0.4, 0.5], [0, -0.05, "tip"]], [0, 0, 0], "metal", MID), rod(0.02, [[0, f"{0.34 if q % 2 == 0 else -0.4} * {round(1 - q / 7, 3)}", f"lerp(0.62, tip, {round(q / 7, 3)})"] for q in range(7)], [0, 0, 0], "metal", MID),
           box(0.12, 0.014, odd("tip - 1.0"), [0, "0.243 - 0.007", "(tip + 0.6) / 2"], "bulbs_warm", ALL, turn=[LEAN(0.29), 0, 0], hide="bottom left right front back", fit=True, grain="z", when="lit"), box(0.12, 0.014, odd("tip - 1.0"), [0, "0 - 0.272 - 0.007", "(tip + 0.6) / 2"], "bulbs_warm", ALL, turn=[f"0 - {LEAN(0.35)}", 0, 0], hide="top left right front back", fit=True, grain="z", when="lit"),
           ),
    # the ring of lattice beams between the spokes, and the cable outside it
    round_(f"k * {STEP_}", "rq * cw", [rod(0.03, [["0 - rq * sw", y, 0], ["rq * sw", y, 0]], [0, 0, 0], "metal", MID) for y in (0.1, -0.12)], rod(0.014, [[f"rq * sw * {round(-0.96 + 0.24 * q, 3)}", 0.1 if q % 2 == 0 else -0.12, 0] for q in range(9)], [0, 0, 0], "metal", NEAR), rod(0.01, [["0 - (tip - 0.25) * sw", 0, "(tip - 0.25 - rq) * cw"], ["(tip - 0.25) * sw", 0, "(tip - 0.25 - rq) * cw"]], [0, 0, 0], "graphite", NEAR))]

# ------------------------------------------------------------------ the gondolas: x along the row, y up from the foot tray, z outwards
HALF = 1.13
PIN = (0.07, 1.3)  # where a gondola turns on its pins (z, y): high, so that it lies above the spokes when it is tilted
WALL = [[-0.1, 0.28, 0.04], [0.14, 0], [0.92, 0], [1.1, 0.3], [1.1, 0.4], [0.4, 1.24, 0.08], [0.14, 1.42, 0.06], [-0.2, 1.42, 0.05]]
SEAT = [[-0.02, 0.36], [0.42, 0.38], [0.52, 0.44], [0.5, 0.53], [0.16, 0.51], [0.02, 0.92], [-0.04, 1.3], [-0.02, 1.56], [-0.08, 1.64], [-0.2, 1.62], [-0.25, 1.5], [-0.22, 1.0], [-0.14, 0.5]]
WING = [[0.0, 0.38], [0.5, 0.41], [0.58, 0.5], [0.5, 0.6], [0.24, 0.63], [0.12, 0.9], [0.09, 1.2], [-0.02, 1.27], [-0.18, 1.26], [-0.16, 0.6]]
TRAY = [[-0.08, 0.3], [0.14, 0], [0.92, 0], [1.08, 0.28], [1.05, 0.3], [0.9, 0.04], [0.16, 0.04], [-0.05, 0.32]]
BACK = [[-0.1, 0.3], [-0.05, 0.3], [-0.14, 1.26], [-0.19, 1.26]]
profile_ = lambda deep, points, x, m, lv=NEAR, **k: prism(deep, points, [x, 0, 0], m, lv, turn=[0, -90, 0], **k)
seat_x, g2 = "(j - 1.5) * 0.53", "(j == 0 ? -1 : 1)"
OVER = [[-0.13, -0.16, 1.44], [-0.14, 0.0, 1.55], [-0.15, 0.13, 1.47], [-0.16, 0.22, 1.3], [-0.15, 0.27, 0.94], [-0.08, 0.29, 0.88]]  # one side of a shoulder bar: x, z, y
gondola = round_(f"k * {STEP_}", "rs",
    profile_(0.05, WALL, f"{g2} * {HALF}", "car", MID, count=2, round=0.006), profile_(0.02, [[-0.02, 0.36], [0.16, 0.08], [0.88, 0.08], [1.02, 0.34], [0.36, 1.14], [-0.1, 1.3]], f"{g2} * {HALF + 0.03}", "pb", MID, count=2, holes=[[[0.06, 0.42], [0.2, 0.16], [0.82, 0.16], [0.92, 0.35], [0.34, 1.0], [0.02, 1.1]]]),
    profile_(2 * HALF, [[-0.1, 0.35], [0.14, 0], [0.92, 0], [1.1, 0.3], [1.1, 0.42]], 0, "car", FAR), box(0.06, 0.9, 0.5, [f"{g2} * {HALF}", 0.42, 0.1], "car", FAR, count=2, hide="top bottom"),
    rod(0.022, [[0, 1.45, -0.2], [0, 1.45, 0.16], [0, 1.26, 0.42], [0, 0.4, 1.12], [0, 0.28, 1.12], [0, -0.01, 0.93], [0, -0.01, 0.14]], [f"{g2} * {HALF}", 0, 0], "metal", NEAR, count=2),
    profile_(2 * HALF - 0.04, TRAY, 0, "car", MID), box(1.8, 0.02, 0.12, [0, -0.014, "0.36 + 0.34 * j"], "bulbs_warm", MID, count=2, hide="top left right front back", fit=True, grain="x", when="lit"), profile_(2 * HALF - 0.04, BACK, 0, "car", NEAR), box(1.3, 0.3, 0.02, [0, 0.03, 1.03], "galvanised", MID, turn=[31, 0, 0]),
    # painted corners in front with their lamps, a rail to hold, dividers over the feet
    prism(0.03, [[-HALF, 0.0], [-0.4, 0.0], [-0.74, 0.34], [-HALF, 0.34]], [0, 0.03, 0.965], "car", MID, turn=[31, 0, 0]), prism(0.03, [[0.4, 0.0], [HALF, 0.0], [HALF, 0.34], [0.74, 0.34]], [0, 0.03, 0.965], "car", MID, turn=[31, 0, 0]), box(0.16, 0.12, 0.04, [f"{g2} * 0.92", 0.12, 1.075], "lamp_cool", NEAR, count=2, turn=[31, 0, 0]),
    rod(0.02, [[-HALF, 0.42, 1.09], [HALF, 0.42, 1.09]], [0, 0, 0], "metal", MID), rod(0.016, [[0, 0.62, 0.52], [0, 0.44, 1.08], [0, 0.1, 0.95]], ["(j - 1) * 0.53", 0, 0], "metal", NEAR, count=3),
    # seats
    profile_(0.46, SEAT, seat_x, "seat", NEAR, count=4, round=0.008), profile_(0.07, WING, "(j - 2) * 0.53", "seat", NEAR, count=5),
    profile_(2.1, [[-0.1, 0.36], [0.52, 0.4], [0.5, 0.56], [0.14, 0.54], [-0.04, 1.56], [-0.22, 1.56]], 0, "seat", [1, 1]), box(2.1, 1.1, 0.2, [0, 0.46, -0.08], "seat", FAR, hide="bottom"), y="yg", moves="tilt")
# a bracket on each spoke's tip holds the pins of its two neighbours
pins = [round_(f"k * {STEP_}", "rs", rod(0.045, [[f"{g} * {HALF - 0.03}", PIN[1], PIN[0]], [f"{g} * (tip * sw - 0.02)", PIN[1], f"tip * cw - rs + {PIN[0] - 0.12}"]], [0, 0, 0], "graphite", MID), y="yg") for g in (1, -1)] + round_(SPOKE, "tip", prism(0.14, [[-0.16, -0.1], [0.16, -0.1], [0.1, PIN[1] - 0.66], [-0.1, PIN[1] - 0.66]], [0, 0, 0], "metal", MID, turn=[0, 90, 0]))
harness = round_(f"k * {STEP_}", "rs", part("tube", "bars", NEAR, [seat_x, 0, 0], points=[[round(0.036 * co(60 * q), 4), round(0.036 * si(60 * q), 4)] for q in range(6)], path=[*[[x, y, z] for x, z, y in OVER], *[[-x, y, z] for x, z, y in OVER[::-1]]], count=4), box(2.1, 0.05, 0.05, [0, 1.42, -0.2], "steel_brushed", NEAR), y="yg", moves="harness")

# ------------------------------------------------------------------ the base: the platform that goes down, fence, steps
STAIR = 1.55  # half the width of the steps
SIDES_ = ("front", "back", "left", "right", "top", "bottom")
ring_ = lambda r, many=40: [[f"({r}) * {co(q * 360 / many)}", f"({r}) * {si(q * 360 / many)}"] for q in range(many)]
PATTERN = [[-0.5, 0], [0, -0.42], [0.5, 0], [0, 0.42]]


def straight(face, x0, z0, x1, z1, bays, boxes=True):
    """One straight of the fence on the ground, its outside at `face`: posts with lit boxes, bars, painted boards with a diamond and a star under a row of bulbs."""
    level = face in ("front", "back")
    L = dict(b0=x0 if level else z0, b1=x1 if level else z1, bay=f"(b1 - b0) / ({bays})")
    fixed, way = z0 if level else x0, 1 if face in ("front", "right") else -1
    at = lambda p, y, off: [p, y, f"{fixed} + {round(way * off, 4)}"] if level else [f"{fixed} + {round(way * off, 4)}", y, p]
    size = lambda long, tall, thick: (long, tall, thick) if level else (thick, tall, long)
    point = lambda p, y: [p, y, 0] if level else [0, y, p]
    yaw = [0, {"front": 0, "back": 180, "left": -90, "right": 90}[face], 0]
    post, mid_, posts, shown = "b0 + bay * i", "b0 + bay * (i + 0.5)", f"({bays}) + 1", [s for s in SIDES_ if s != face]
    comb = [point(f"bay * {round((q // 2 + 1) / 13, 4)}", 1.02 if (q // 2 + q) % 2 else 0.12) for q in range(24)]
    rails = [rod(0.009, comb, at(post, 0, -0.06), "metal", NEAR, let=L, count=bays), *[rod(0.02, [point("b0", y), point("b1", y)], at(0, 0, -0.06), "metal", MID, let=L) for y in (0.12, 1.02)], rod(0.03, [point("b0", 0.57), point("b1", 0.57)], at(0, 0, -0.06), "metal", [1, 1], let=L), rod(0.02, [point("b0", 1.12), point("b1", 1.12)], at(0, 0, -0.06), "pa", ALL, let=L), box(0.06, 1.14, 0.06, at(post, 0, -0.06), "metal", MID, let=L, count=posts, hide="bottom")]
    lit_ = [on_fence(box(*size(0.2, 0.66, 0.13), at(post, 0.36, 0.03), "pb", MID, let=L, count=posts, round=0.012)), {**box(*size(0.12, 0.6, 0.012), at(post, 0.38, 0.101), "bulbs_red", MID, let=L, count=posts, fit=True, grain="y", hide=shown), "when": "fence && lit"}] if boxes else []
    return [[on_fence(p) for p in [*rails, box(*size("bay - 0.26", 0.5, 0.03), at(mid_, 0.12, 0), "pa", MID, let=L, count=bays), prism(0.012, [[f"(bay - 0.3) * {x}", 0.5 * y] for x, y in PATTERN], at(mid_, 0.37, 0.022), "pb", MID, let=L, count=bays, turn=yaw), prism(0.012, star(0.16, 0.45, 5), at(mid_, 0.36, 0.034), "enamel_cream", NEAR, let=L, count=bays if boxes else 0, turn=yaw),
            box(*size("b1 - b0", 0.5, 0.03), at("(b0 + b1) / 2", 0.12, 0), "pa", FAR, let=L), box(*size("bay - 0.26", 0.14, 0.05), at(mid_, 0.63, 0), "metal", MID, let=L, count=bays), box(*size(0.26, 0.03, 0.26), at(post, 0, -0.06), "graphite", NEAR, let=L, count=posts)]], lit_,
            {**box(*size("bay - 0.27", 0.12, 0.012), at(mid_, 0.64, 0.032), "bulbs_warm", ALL, let=L, count=bays, fit=True, grain="x" if level else "z", hide=shown), "when": "fence && lit"}]


GO = "hz + going * (risers - 1)"  # where the steps begin on the ground
RAMP = [[0, "dk + 1.0", -0.05], [0, "dk + 1.0", 0.1], [0, "1.0 + dk / risers", "going * (risers - 1) - 0.05"], [0, 0.02, "going * (risers - 1) - 0.03"]]
stair = [
    box(2 * STAIR - 0.06, 0.04, "going + 0.02", [0, "dk * (i + 1) / risers - 0.04", f"{GO} - going * (i + 0.5)"], "steel_tread", MID, count="risers - 1"), box(2 * STAIR - 0.06, 0.03, 0.03, [0, "dk * (i + 1) / risers - 0.034", f"{GO} - going * i + 0.012"], "safety_yellow", NEAR, count="risers - 1"), sheet(0.02, [[0.05 - STAIR, 0, "going * (risers - 1) - 0.06"], [STAIR - 0.05, 0, "going * (risers - 1) - 0.06"], [STAIR - 0.05, "dk - 0.12", 0.03], [0.05 - STAIR, "dk - 0.12", 0.03]], [0, 0.03, "hz"], "graphite", MID),
    [prism(0.05, [[0, 0], ["going * (risers - 1) + 0.04", 0], ["going * (risers - 1) + 0.04", "dk / risers"], [0.1, "dk"], [0, "dk"]], [g * STAIR, 0, "hz"], "pa", ALL, turn=[0, -90, 0]) for g in (-1, 1)], [tube(0.022, RAMP, [g * STAIR, 0, "hz"], "metal", MID, bend=0.08) for g in (-1, 0, 1)], [rod(0.014, [[0, "dk + 0.5", 0], [0, "0.5 + dk / risers", "going * (risers - 1) - 0.05"]], [g * STAIR, 0, "hz"], "metal", NEAR) for g in (-1, 0, 1)],
    box(2 * STAIR, "dk - 0.1", 0.04, [0, 0.05, "hz - 0.06"], "graphite", ALL)]
HUNG, WAY = f"(floor(i / 2) == 0 ? {-STAIR / 2} : {STAIR / 2}) + (i % 2 == 0 ? {0.04 - STAIR / 2} : {STAIR / 2 - 0.04})", "(i % 2 == 0 ? 1 : -1)"
LEAF = STAIR / 2 - 0.06


def gates():
    """Two leaves at the head of each half of the steps; they open towards the deck. A plate on each pair says which way."""
    ring4 = [[0.03, 0.14], [LEAF, 0.14], [LEAF, 1.0], [0.03, 1.0], [0.03, 0.14]]
    comb = [[0.03 + 0.105 * (q // 2 + 1), 1.0 if (q // 2 + q) % 2 else 0.14] for q in range(12)]
    out = [rod(r, [[f"{WAY} * {round(x, 3)}", y, 0] for x, y in line], [HUNG, "dk", "hz - 0.07"], m, lv) for r, line, m, lv in ((0.018, ring4, "pb", MID), (0.008, comb, "metal", NEAR))] + [box(0.58, 0.26, 0.02, [f"{HUNG} + {WAY} * {LEAF / 2}", "dk + 0.46", "hz - 0.045"], "pa", MID, round=0.004)]
    for text, leaf_ in (("ENTER", 1), ("EXIT", 3)):
        x, cap = -(sum(PLATE[c][0] for c in text) + 0.3 * (len(text) - 1)) / 2, 0.12
        for c in text:
            out += [{**rod(0.0075, [[round((x + a) * cap, 4), round(b * cap, 4), 0] for a, b in line], [f"{HUNG} + {WAY} * {LEAF / 2}", "dk + 0.53", "hz - 0.032"], "enamel_cream", NEAR), "when": f"fence && i == {leaf_}"} for line in PLATE[c][1]]
            x += PLATE[c][0] + 0.3
    return [{"when": "fence", **q, "count": 4, "moves": "gate"} for q in out]


# two pillars of bulbs at the foot of the steps, a round board with a star on each
PX, PZ = STAIR + 0.5, f"{GO} + 0.1"
pillars = [[box(0.7, 0.08, 0.5, [g * PX, 0, PZ], "graphite", MID, round=0.01), box(0.46, 3.2, 0.22, [g * PX, 0.08, PZ], "pa", ALL, round=0.012), box(0.36, 3.12, 0.012, [g * PX, 0.12, f"{PZ} + 0.118"], "bulbs_red", MID, hide="back left right top bottom", fit=True, grain="y", when="lit"), bulbs(3.0, [g * PX, 0.18, f"{PZ} + 0.127"], "bulbs_warm", ALL),
            drum(0.62, 0.14, g * PX, 3.75, PZ, "pb", MID, round=0.02), prism(0.012, star(0.56, 0.5, 8), [g * PX, 3.75, f"{PZ} + 0.078"], "bulbs_red", MID, fit=True, when="lit"), prism(0.012, star(0.3, 0.5, 8), [g * PX, 3.75, f"{PZ} + 0.085"], "bulbs_white", NEAR, fit=True, when="lit")] for g in (-1, 1)]
OPEN = "atan2(1.62, sqrt(rd * rd - 2.62))"  # half the gap in the platform's railing, before the steps
EDGE = f"270 + {OPEN} + (360 - 2 * {OPEN}) * i / 15"
round_rail = lambda y, m, lv=MID, h=0.045: lathe([["rd - 0.1", f"dk + {y}"], ["rd - 0.05", f"dk + {y}"], ["rd - 0.05", f"dk + {y + h}"], ["rd - 0.1", f"dk + {y + h}"], ["rd - 0.1", f"dk + {y}"]], [0, 0, 0], m, lv, sweep=f"360 - 2 * {OPEN}", turn=[0, f"270 + {OPEN}", 0])
# the platform stands on four pairs of scissors: each arm turns about its foot and lies down flat as the platform sinks
LEG, FALL = 1.7, "(dk - 0.3)"
TRACK = "(floor(i / 2) % 2 == 0 ? -1 : 1) * 0.45 + (i < 4 ? -2.4 : 2.4)"
STEEP = f"atan2({FALL}, sqrt({round(LEG * LEG, 3)} - {FALL} * {FALL}))"
OUT = "(i % 2 == 0 ? 1 : -1)"  # which way an arm rises
KNEE = f"(floor(i / 4) % 2 == 0 ? -2.4 : 2.4) - {OUT} * {LEG / 2} * cos({STEEP})"  # the foot of an arm
scissors = [rod(0.034, [[0, 0, 0], [f"{OUT} * {LEG} * cos({STEEP})", FALL, 0]], [KNEE, 0.12, f"(i < 8 ? -2.4 : 2.4) + (floor(i / 2) % 2 == 0 ? -1 : 1) * 0.45 + {OUT} * 0.045"], "chrome", MID, count=16, moves="lift"),
            box(0.09, 0.09, 1.1, [f"(floor(i / 2) % 2 == 0 ? -2.4 : 2.4) + {OUT} * {LEG / 2} * cos({STEEP})", 0.03, "i < 4 ? -2.4 : 2.4"], "machine_grey", NEAR, count=8)]
platform = [{**p, "moves": "floor"} for p in flat_(  # where people board, with its railing: all of it goes down before the boom swings
    upright(ring_("rd"), 0.07, [0, "dk - 0.07", 0], "steel_tread", MID), upright(ring_("rd", 12), 0.07, [0, "dk - 0.07", 0], "steel_tread", FAR), lathe([["rd - 0.02", "dk - 0.2"], ["rd + 0.01", "dk - 0.2"], ["rd + 0.01", "dk + 0.004"], ["rd - 0.14", "dk + 0.005"]], [0, 0, 0], "pa", MID), lathe([["rd + 0.01", "dk - 0.2"], ["rd + 0.01", "dk"]], [0, 0, 0], "pa", FAR), lathe([["rd - 0.038", "dk - 0.17"], ["rd + 0.022", "dk - 0.17"], ["rd + 0.022", "dk - 0.05"]], [0, 0, 0], "bulbs_warm", MID, fit=True, when="lit"), lathe([["rp - 0.02", "dk + 0.004"], ["rp - 0.12", "dk + 0.005"]], [0, 0, 0], "safety_yellow", MID),
    upright(star(3.2, 0.5, 10), 0.006, [0, "dk", 0], "pa", MID), upright(star(3.2, 0.5, 4), 0.006, [0, "dk", 0], "pa", FAR), upright(star(1.8, 0.5, 10), 0.006, [0, "dk + 0.006", 0], "pb", MID), box("1.7 * rd", 0.13, 0.14, [0, "dk - 0.2", "(i - 1) * rd * 0.56"], "graphite", NEAR, count=3), box(2.3, 0.07, 0.16, ["(i % 2 == 0 ? -1 : 1) * 2.4", "dk - 0.14", TRACK], "graphite", NEAR, count=8),
    [on_fence(p) for p in (box(0.045, 1.05, 0.045, [f"(rd - 0.075) * cos({EDGE})", "dk", f"0 - (rd - 0.075) * sin({EDGE})"], "metal", MID, count=16, turn=[0, EDGE, 0], hide="bottom"), round_rail(0.12, "metal", NEAR, 0.03), round_rail(0.42, "metal", NEAR, 0.03), round_rail(0.72, "metal", MID, 0.03), round_rail(1.02, "pb", MID), lathe([["rd - 0.05", "dk + 1.0"], ["rd - 0.05", "dk + 1.08"]], [0, 0, 0], "pb", FAR, sweep=f"360 - 2 * {OPEN}", turn=[0, f"270 + {OPEN}", 0]))])]
ARC = "sqrt(pow(rd + 0.03, 2) - {0})"
base = [
    platform, scissors, upright(ring_("rd + 0.12"), 0.03, [0, 0, 0], "graphite", MID),
    # the landing between the steps and the platform
    upright([[-STAIR, "0 - hz"], [STAIR, "0 - hz"], [STAIR, "0 - " + ARC.format(round(STAIR ** 2, 3))], [STAIR / 2, "0 - " + ARC.format(round(STAIR ** 2 / 4, 3))], [0, "0 - rd - 0.03"], [-STAIR / 2, "0 - " + ARC.format(round(STAIR ** 2 / 4, 3))], [-STAIR, "0 - " + ARC.format(round(STAIR ** 2, 3))]], 0.06, [0, "dk - 0.06", 0], "steel_tread", MID),
    straight("front", "0 - w / 2", "hz", str(-STAIR - 0.02), "hz", "nf"), straight("front", str(STAIR + 0.02), "hz", "w / 2", "hz", "nf"), straight("back", "0 - w / 2", "0 - hz", "w / 2", "0 - hz", "nx", False), straight("left", "0 - w / 2", "0 - hz", "0 - w / 2", "hz", "nz"), straight("right", "w / 2", "0 - hz", "w / 2", "hz", "nz"),
    [{**p, "at": [p["at"][0], str(p["at"][1]).replace("dk", "0"), p["at"][2]]} for p in flat_(*[pole(*q) for q in (("0 - w / 2 + 0.24", "hz - 0.3", 135), ("w / 2 - 0.24", "hz - 0.3", 225), ("0 - w / 2 + 0.24", "0.3 - hz", 45), ("w / 2 - 0.24", "0.3 - hz", -45))])]]
SWAP = {"arm": "pb", "pb": "pa"}  # the cabin takes the colours of this ride
CX, CZ = "(w / 2 - 1.3)", "(hz + 0.97)"  # it stands before the deck, at its height: nearer in, the wheel would reach it
cabin = [[{**p, "at": [p["at"][0], add(p["at"][1], "dk"), p["at"][2]], "material": SWAP.get(p["material"], p["material"]) if isinstance(p["material"], str) else p["material"]} for p in flat_(booth(CX, CZ))],
         box(1.6, "dk - 0.06", 1.6, [CX, 0.05, CZ], "pa", ALL, hide="top bottom"), box(1.7, 0.08, 1.7, [CX, 0, CZ], "graphite", NEAR), prism(0.014, [[f"0.62 * {x * 2}", f"(dk - 0.4) * {y}"] for x, y in PATTERN], [CX, "dk / 2", f"{CZ} + 0.81"], "pb", MID),
         [rod(0.02, [[0, 0.02, 0], [0, "dk + 0.9", 0]], [f"{CX} + 0.98", 0, f"{CZ} + {z}"], "metal", MID) for z in (-0.02, 0.42)], box(0.03, 0.03, 0.44, [f"{CX} + 0.98", "dk * (i + 0.6) / 6", f"{CZ} + 0.2"], "metal", NEAR, count=6, hide="front back")]

# ------------------------------------------------------------------ how it goes: over twice, slowly at first and at last, the wheel ten times round meanwhile
ROUND = 60
moving = [dict(id="boom", name=two("Girar", "Ride"), kind="hinge", axis=[0, 0, 1], at=[0, "yc", 0], open=720, seconds=ROUND, loop=True), dict(id="ease", **{"with": "boom"}, name=two("Embalo do braço", "The boom's pace"), kind="hinge", axis=[0, 0, 1], at=[0, "yc", 0], open=-100, seconds=ROUND, loop=True, sway=True, on="boom"),
          dict(id="wheel", **{"with": "boom"}, name=two("Roda", "Wheel"), kind="hinge", axis=[0, 1, 0], at=[0, 0, 0], open=-360, seconds=ROUND / 10, loop=True, on="ease"),
          dict(id="tilt", **{"with": "boom"}, name=two("Inclinação das gôndolas", "Gondolas tilted back"), kind="hinge", each="ng", axis=[f"cos(i * {STEP_})", 0, f"0 - sin(i * {STEP_})"], at=[f"(rs + {PIN[0]}) * sin(i * {STEP_})", f"yg + {PIN[1]}", f"(rs + {PIN[0]}) * cos(i * {STEP_})"], open=-90, seconds=3, on="wheel"),
          dict(id="lift", **{"with": "boom"}, name=two("Tesouras da plataforma", "Scissors of the platform"), kind="hinge", axis=[0, 0, 1], each=16, at=[KNEE, 0.12, 0], open=f"0 - {OUT} * {STEEP}", seconds=2.5),
          dict(id="floor", **{"with": "boom"}, name=two("Plataforma que desce", "Platform going down"), kind="slide", axis=[0, 1, 0], open="0.3 - dk", seconds=2.5),
          dict(id="harness", name=two("Travas de ombro", "Shoulder bars"), kind="hinge", each="ng", axis=[f"cos(i * {STEP_})", 0, f"0 - sin(i * {STEP_})"], at=[f"(rs - 0.2) * sin(i * {STEP_})", "yg + 1.44", f"(rs - 0.2) * cos(i * {STEP_})"], open=-50, seconds=1.6, on="tilt"),
          dict(id="gate", name=two("Portões", "Gates"), kind="hinge", axis=[0, 1, 0], each=4, at=[HUNG, 0, "hz - 0.07"], open="(i % 2 == 0 ? 1 : -1) * 92", seconds=1.2, when="fence")]

evolution = recipe("evolution", "Evolution", M + "evolution with 40 seats in 10 gondolas (32 to 40 here), 20 to 21 m at its highest point, boom at about 3 turns a minute and wheel at 10, set up on 20 x 24 m; sizes of the members taken from photographs, with people and fences for scale",
    ["w", "h", "deep"],
    [length("w", "Comprimento do estrado", "Length of the deck", 17, 15.4, 21, "x"), length("d", "Profundidade entre as sapatas", "Depth between the feet", 20, 19, 25, "z"), length("h", "Altura parado", "Height at rest", 21.4, 19.5, 23, "y"), count("ng", "Gôndolas", "Gondolas", 10, 8, 10),
     PAINT("pa", "Pintura, primeira cor", "Paint, first colour", "enamel_red"), PAINT("pb", "Pintura, segunda cor", "Paint, second colour", "enamel_yellow"), PAINT("metal", "Aço claro, roda e grades", "Light steel, wheel and rails", "lacquer_white"), PAINT("car", "Gôndolas", "Gondolas", "enamel_red"), stuff("seat", "Assentos", "Seats", "enamel_yellow", "paint plastic"), stuff("bars", "Travas de ombro", "Shoulder bars", "plastic_black", "paint plastic metal"), switch("lit", "Lâmpadas", "Bulbs", True), switch("fence", "Grade em volta", "Fence round it", True)],
    [base, stair, gates(), pillars, cabin, legs, ladder, head, arm_, sign, wheel, gondola, harness],
    dict(sw="sin(180 / ng)", cw="cos(180 / ng)", rs="1.22 / (sw / cw)", tip="(rs + 0.12) / cw", rq="tip * 0.74", ro="sqrt(pow(rs + 1.12, 2) + 1.4)", rp="ro + 0.25",
         dk="1.6", dw="(h - dk - 0.8) / 2.09", up="1.09 * dw", yc="dk + dw + 0.8", yw="yc - dw", yg="yw - 0.75",
         reach="0.05 + max(max(sqrt(pow(dw - 0.6, 2) + pow(rs + 1.37, 2) + 1.4), sqrt(dw * dw + tip * tip)), sqrt(pow(up - 0.28, 2) + 8.4))",
         xh="0.5", zh="1.45", yh="yc - 0.2", xf="yh * 0.45", s1="(dw - 1.35) / sqrt(xf * xf + yh * yh)", s2="(yh - dk - 1.3) / yh", deep="max(d, 1.7 + 2 * max(zh + (ro + 0.95 - zh) / s1, zh + (rp + 1.62 - zh) / s2))", zf="deep / 2 - 0.85", hz="zh + (zf - zh) * s2 - 0.45", rd="min(hz - 0.14, rp + 1.1)", risers="max(7, round(dk / 0.175))", going="0.27",
         span="sqrt(yh * yh + pow(zf - zh, 2))", long="sqrt(span * span + pow(xf - xh, 2))", sf="(zf - zh) / span", cf="yh / span", sn="(xf - xh) / long", cs="span / long", phi="atan2(sf, cf)", lx="atan2(0 - sf * cs, cf)", ly="atan2(sf * sn, sqrt(cs * cs + cf * cf * sn * sn))", lz="atan2(cf * sn, cs)",
         nf="max(2, round((w / 2 - 1.6) / 3.6))", nx="round(w / 3.3)", nz="round(2 * hz / 3.4)"),
    over=0.16, loose=True, clear=dict(left="max(0, reach - w / 2)", right="max(0, reach - w / 2)", front=2), moving=moving,
    lights=[dict(moves="ease", at=[0, "yc + up * 0.55", "(i == 0 ? 1 : -1) * 2.2"], count=2, lumens=900, kelvin=2700, when="lit"), dict(moves="ease", at=[0, "yw + 1.8", 0], lumens=1600, kelvin=2800, when="lit"), dict(at=["(i % 2 == 0 ? -1 : 1) * (w / 2 - 0.5)", 4.4, "(i < 2 ? -1 : 1) * (hz - 0.6)"], count=4, lumens=5200, kelvin=4300, when="lit"), dict(at=[0, "yh * 0.4 + 0.5", "(i == 0 ? 1 : -1) * (zh + (zf - zh) * 0.6)"], count=2, lumens=3500, kelvin=4300, when="lit"), dict(at=[0, "dk + 2.4", "hz + 1.4"], lumens=900, kelvin=2700, when="lit")],
    anchors=[anchor("ride", "sit", [f"(rs + 0.25) * sin(floor(i / 4) * {STEP_}) + (i % 4 - 1.5) * 0.53 * cos(floor(i / 4) * {STEP_})", "yg + 0.53", f"(rs + 0.25) * cos(floor(i / 4) * {STEP_}) - (i % 4 - 1.5) * 0.53 * sin(floor(i / 4) * {STEP_})"], f"floor(i / 4) * {STEP_}", count="4 * ng"), anchor("way_in", "stand", [-0.8, "dk", "hz - 0.5"], 180), anchor("operator", "hand", ["w / 2 - 1.4", "dk + 1.0", "hz + 0.97"], 270)],
    facts=[fact("seats", "Lugares", "Seats", "4 * ng"), fact("top", "Altura no ponto mais alto", "Height at its highest", "yc + reach", "m"), fact("across", "Largura do giro", "Width of the swing", "2 * reach", "m")])

if __name__ == "__main__":
    save(evolution)
