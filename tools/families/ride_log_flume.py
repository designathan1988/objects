"""city.rides, the log flume: two belt lifts, two chutes and level troughs that lie one round the other over a shallow pool. Trough, water and boats all
follow one closed line, worked out here point by point. Drawn after photographs of transportable flumes. Usage: python tools/families/ride_log_flume.py"""
import math

from lib import *
from ride_giant_pendulum import moved
from ride_roller_coaster import PAINT, S, co, ease, facing, flat, lit, pipe, plain_name, polygon, post, r4, rod, si, slim, swept, two_

UP = dict(turn=[-90, 0, 0])
X0, A, B = 2.0, 3.4, 6.5  # the middle of the lanes, how far the inner and the outer pair lie from it
R = (A + B) / 2  # the bends at the top
RUN, FALL = 0.47, 1.3  # how steep a lift is on the whole, how long a chute is over its height
xs = lambda x: r4(X0 + x)


# ------------------------------------------------------------------ the line
line, legs = [], []  # points: x, y, z as formulas, heading (0 goes to +z, 90 to +x), pitch, how far along; stretches: name, first point, last point


def point(x, y, z, heading, far, pitch=0.0):
    line.append(dict(at=[x, y, z], heading=heading, far=far, pitch=pitch))


def level(name, x, z0, z1, heading, g, many=3):
    first = len(line) - 1
    long = f"abs(({z1}) - ({z0}))"
    for q in range(1, many + 1):
        point(x, "1", f"lerp({z0}, {z1}, {r4(q / many)})" if q < many else z1, heading, f"{g} + {long} * {r4(q / many)}")
    legs.append((name, first, len(line) - 1))


def slope(name, x, z0, way, long, over, y0, rise, a, b, ts, g):
    """Up or down along z. `over`: the height over the length, a number, so that every pitch and every length on it is a number as well."""
    first, heading = len(line) - 1, 0 if way > 0 else 180
    gone, last = 0, (0, 0)
    for t in ts:
        far, steep = ease(t, a, b)
        gone += math.hypot(t - last[0], over * (far - last[1]))
        last = (t, far)
        point(x, f"{y0} + ({rise}) * {r4(far)}", f"{z0} {'+' if way > 0 else '-'} {long} * {r4(t)}", heading, f"{g} + {long} * {r4(gone)}", math.degrees(math.atan(over * steep)))
    legs.append((name, first, len(line) - 1))
    return r4(gone)


def bend(name, cx, cz, r, y, steps, near, g):
    """Half a circle: at the near end from the right to the left, at the far end from the left to the right."""
    first = len(line) - 1
    for q in range(1, steps + 1):
        t = 180 * q / steps
        point(r4(cx + (r if near else -r) * co(t)), y, f"{cz} {'+' if near else '-'} {r4(r * si(t))}", -t if near else 180 - t, f"{g} + {r4(q * 2 * r * si(90 / steps))}")
    legs.append((name, first, len(line) - 1))
    return r4(steps * 2 * r * si(90 / steps))


LIFT, CHUTE = (0.16, 0.16), (0.3, 0.42)
UPS = [LIFT[0] * q / 3 for q in (1, 2, 3)] + [0.33, 0.5, 0.67] + [1 - LIFT[1] * (1 - q / 4) for q in range(5)]
DOWNS = [CHUTE[0] * q / 6 for q in range(1, 7)] + [0.44] + [1 - CHUTE[1] * (1 - q / 6) for q in range(7)]
point(xs(-B), "1", "zf", 180, "0")
level("station", xs(-B), "zf", "z1", 180, "0", 4)
k1 = slope("lift1", xs(-B), "z1", -1, "l1", RUN, "1", "h1 - 1", *LIFT, UPS, "g1")
k2 = bend("top1", X0 - (B - A) / 2, "zl", R, "h1", 12, False, "g2")
k3 = slope("chute1", xs(A), "zl", 1, "c1", -1 / FALL, "h1", "1 - h1", *CHUTE, DOWNS, "g3")
level("run1", xs(A), "zl + c1", "zf", 0, "g4", 5)
k5 = bend("ring1", X0, "zf", A, "1", 10, True, "g5")
level("run2", xs(-A), "zf", "z2", 180, "g6", 3)
k7 = slope("lift2", xs(-A), "z2", -1, "l2", RUN, "1", "hh - 1", *LIFT, UPS, "g7")
k8 = bend("top2", X0 + (B - A) / 2, "zb", R, "hh", 12, False, "g8")
k9 = slope("chute2", xs(B), "zb", 1, "c2", -1 / FALL, "hh", "1 - hh", *CHUTE, DOWNS, "g9")
level("run3", xs(B), "zb + c2", "zf", 0, "g10", 6)
k11 = bend("ring2", X0, "zf", B, "1", 16, True, "g11")
SPAN = {name: (a, b) for name, a, b in legs}
GONE = dict(g1="zf - z1", g2=f"g1 + l1 * {k1}", g3=f"g2 + {k2}", g4=f"g3 + c1 * {k3}", g5="g4 + zf - zl - c1", g6=f"g5 + {k5}", g7="g6 + zf - z2", g8=f"g7 + l2 * {k7}", g9=f"g8 + {k8}", g10=f"g9 + c2 * {k9}", g11="g10 + zf - zb - c2", g12=f"g11 + {k11}")
line[-1]["at"] = line[0]["at"]


RISE = {11: 0.02, 12: 0.1, 13: 0.1, 14: 0.09, 26: 0.02, 27: 0.09, 28: 0.17, 29: 0.24, 30: 0.24, 31: 0.14, 32: 0.07, 33: 0.02, 36: 0.04, 37: 0.06, 38: 0.06, 39: 0.02, 82: 0.03, 83: 0.06, 84: 0.09, 85: 0.08, 86: 0.02}  # by how much the boats' own line lies over the trough's where that bends up or down: a boat is stiff and bridges the bend


def afloat(k):
    """The line the boats are led along."""
    x, y, z = line[k]["at"]
    return [x, f"{y} + {r4(RISE[k])}" if RISE.get(k) else y, z]


def aside(k, side=0.0, up=0.0):
    """A point beside the line: `side` to the right of who goes along it, straight up by `up`."""
    p, a = line[k], line[k]["heading"]
    x, y, z = p["at"]
    dx, dz = -side * co(a), side * si(a)
    more = lambda t, d: t if abs(d) < 1e-4 else (r4(float(t) + d) if t.replace(".", "").replace("-", "").isdigit() else f"{t} {'+' if d > 0 else '-'} {r4(abs(d))}")
    return [more(x, dx), more(y, up), more(z, dz)]


ways = lambda *names: [k for n, name in enumerate(names) for k in range(SPAN[name][0] + (n > 0), SPAN[name][1] + 1)]


def along(ks, outline, m, lv, straight=(), **k):
    """An outline (right, up) led along the line; points that lie on a straight are left out."""
    keep = [q for q in ks if q in (ks[0], ks[-1]) or line[q]["heading"] != line[q - 1]["heading"] or line[q + 1]["heading"] != line[q]["heading"] or abs(line[q]["pitch"] - line[q - 1]["pitch"]) > 0.01 or abs(line[q + 1]["pitch"] - line[q]["pitch"]) > 0.01]
    return swept(outline, [line[q]["at"] for q in keep], [0, 0, 0], m, lv, **k)


def tray(low, high, tall, t=0.05, lip=0.12):
    """A channel: half its floor, half its opening, its height; anticlockwise."""
    return [[r4(a), r4(b)] for a, b in [(-high, tall), (-high - lip, tall), (-high - lip, tall - 0.1), (-high - t, tall - 0.1), (-low - t, -t), (low + t, -t), (high + t, tall - 0.1), (high + lip, tall - 0.1), (high + lip, tall), (high, tall), (low, 0), (-low, 0)]]


plain_tray = lambda low, high, tall: [[-high, tall], [-low - 0.05, -0.05], [low + 0.05, -0.05], [high, tall], [r4(low), 0], [r4(-low), 0]]
solid_tray = lambda low, high, tall: [[-high, tall], [-low, -0.05], [low, -0.05], [high, tall]]


# ------------------------------------------------------------------ troughs and water
DEEP, SHALLOW, HIGH = (0.8, 1.02, 1.05), (0.76, 0.84, 0.62), (0.8, 0.92, 0.8)
LEVELS = [ways("run3", "ring2") + ways("station")[1:], ways("run1", "ring1", "run2")]
LANES = [(-B, "z1", "zf"), (A, "(zl + c1)", "zf"), (-A, "z2", "zf"), (B, "(zb + c2)", "zf")]  # the level straights: x, and z from the tower to the near end


def troughs():
    out = []
    for ks in LEVELS:
        out += [along(ks, tray(*DEEP), "flume", NEAR), along(ks, plain_tray(*DEEP), "flume", [1, 1]), along(ks, solid_tray(*DEEP), "flume", FAR), along(ks, [[-0.9, 0.47], [0.9, 0.47], [0.9, 0.5], [-0.9, 0.5]], "water", MID)]
        out += [along(ks, [[a - 0.03, 0.5], [a + 0.03, 0.5], [a + 0.03, 0.51], [a - 0.03, 0.51]], "water_foam", NEAR) for a in (-0.87, 0.87)]
    for lift, top, chute in (("lift1", "top1", "chute1"), ("lift2", "top2", "chute2")):
        up, bow, down = ways(lift), ways(top), ways(chute)
        out += [along(up, tray(0.7, 0.76, 0.5), "flume", NEAR), along(up, plain_tray(0.7, 0.76, 0.5), "flume", [1, 1]), along(up, solid_tray(0.7, 0.76, 0.5), "flume", FAR), along(up, [[-0.42, 0.01], [0.42, 0.01], [0.42, 0.04], [-0.42, 0.04]], "rubber", MID)]
        out += [along(bow, tray(*HIGH), "flume", NEAR), along(bow, plain_tray(*HIGH), "flume", [1, 1]), along(bow, solid_tray(*HIGH), "flume", FAR), along(bow, [[-0.86, 0.42], [0.86, 0.42], [0.86, 0.45], [-0.86, 0.45]], "water", MID)]
        out += [along(down, tray(*SHALLOW), "flume", NEAR), along(down, plain_tray(*SHALLOW), "flume", [1, 1]), along(down, solid_tray(*SHALLOW), "flume", FAR), along(down, [[-0.75, 0.03], [0.75, 0.03], [0.75, 0.07], [-0.75, 0.07]], "water_fall", MID), along(down, [[-0.7, 0.08], [0.7, 0.08], [0.7, 0.1], [-0.7, 0.1]], "water_white", FAR)]
        # girders under lift and chute, bulbs on the chute's rims
        for ks in (up, down):
            out.append(along(ks, [["i * 1.2 - 0.66", -0.42], ["i * 1.2 - 0.54", -0.42], ["i * 1.2 - 0.54", -0.05], ["i * 1.2 - 0.66", -0.05]], "metal", MID, count=2))
        out += [along(down, [[q[0] if s > 0 else r4(-q[0]), q[1]] for q in lit([0.99, 0.5], [0.99, 0.62])][:: s], "bulbs_warm", MID if s > 0 else NEAR, fit=True, when="lit") for s in (1, -1)]
    # cleats on the belts, white steps on the chutes: on the even part of each slope
    for x, z0, long, rise, y0 in ((-B, "z1", "l1", "(h1 - 1)", "1"), (-A, "z2", "l2", "(hh - 1)", "1")):
        a, b = LIFT
        top = 1 / (1 - (a + b) / 2)
        out.append(box(0.8, 0.07, 0.05, [xs(x), f"{y0} + {rise} * {r4(top)} * (t - {r4(a / 2)}) + 0.035", f"{z0} - {long} * t"], "graphite", NEAR, count=f"floor({long} * 1.5)", let=dict(t=f"{a} + {r4(1 - a - b)} * (i + 0.5) / n"), turn=[r4(math.degrees(math.atan(RUN * top))), 0, 0]))
    for x, z0, long, rise, y0 in ((A, "zl", "c1", "(h1 - 1)", "h1"), (B, "zb", "c2", "(hh - 1)", "hh")):
        a, b = CHUTE
        top = 1 / (1 - (a + b) / 2)
        out.append(box(1.44, "0.06 + 0.05 * rand(i)", "0.2 + 0.12 * rand(i + 60)", [xs(x), f"{y0} - {rise} * (t < {r4(1 - b)} ? {r4(top)} * (t - {r4(a / 2)}) : 1 - {r4(top / 2 / b)} * (1 - t) * (1 - t)) + 0.06", f"{z0} + {long} * t"], "water_white", MID, count=f"floor({long} * 1.9)", let=dict(t=f"{a} + {r4(0.95 - a)} * (i + 0.5) / n"), turn=[f"atan2({r4(top / FALL)} * min(1, (1 - t) / {b}), 1)", 0, 0], hide="bottom"))
    # ribs outside the level troughs, frames that carry them
    rib = lambda x, z, dx, dz, s: [[f"{x} + {s} * 0.85 * {dx}", 0.96, f"{z} + {s} * 0.85 * {dz}"], [f"{x} + {s} * 1.09 * {dx}", 1.98, f"{z} + {s} * 1.09 * {dz}"]]
    for x, z0, z1 in LANES:
        out.append(rod(0.045, rib(xs(x), "z", 1, 0, "s"), [0, 0, 0], "flume", NEAR, count=f"2 * floor(({z1} - {z0}) / 1.4)", let=dict(s=two_, z=f"{z0} + ({z1} - {z0}) * (floor(i / 2) + 0.5) / (n / 2)")))
        out.append(rod(0.06, [[r4(X0 + x - 1.0), 0.02, "z"], [r4(X0 + x - 0.74), 0.9, "z"], [r4(X0 + x + 0.74), 0.9, "z"], [r4(X0 + x + 1.0), 0.02, "z"]], [0, 0, 0], "metal", MID, count=f"max(1, floor(({z1} - {z0}) / 3))", let=dict(z=f"{z0} + ({z1} - {z0}) * (i + 0.5) / n")))
    for r, ribs, frames in ((A, 10, 4), (B, 18, 8)):
        out.append(rod(0.045, rib(f"{X0} + {r} * cos(t)", f"zf + {r} * sin(t)", "cos(t)", "sin(t)", "s"), [0, 0, 0], "flume", NEAR, count=2 * ribs, let=dict(s=two_, t=f"180 * (floor(i / 2) + 0.5) / {ribs}")))
        near = lambda q: [f"{X0} + ({r} + {q}) * cos(t)", f"zf + ({r} + {q}) * sin(t)"]
        out.append(rod(0.06, [[near(q)[0], y, near(q)[1]] for q, y in ((-1.0, 0.02), (-0.74, 0.9), (0.74, 0.9), (1.0, 0.02))], [0, 0, 0], "metal", MID, count=frames, let=dict(t=f"180 * (i + 0.5) / {frames}")))
    return out


# ------------------------------------------------------------------ towers, walkways, the name
def trestle(k, bays, wide=1.45, lv=MID):
    """Two legs that spread, tied at the top, laced crosswise in `bays` bays."""
    at = lambda s, t: [f"lerp({a}, {b}, {r4(t)})" if a != b else a for a, b in zip(aside(k, s * 0.62, -0.4), [*aside(k, s * wide)[:1], "0.05", *aside(k, s * wide)[2:]])]
    lace = [at(1 if q % 2 == 0 else -1, q / bays) for q in range(bays + 1)]
    ties = [at(s if q % 2 == 0 else -s, q / bays) for q in range(1, bays) for s in (1, -1)]
    return [rod(0.09, [at(-1, 1), at(-1, 0), at(1, 0), at(1, 1)], [0, 0, 0], "metal", lv), rod(0.045, lace, [0, 0, 0], "metal", MID)] + ([rod(0.045, ties, [0, 0, 0], "metal", NEAR)] if bays > 1 else [])


def towers():
    out = []
    n = lambda name, q: SPAN[name][0] + q
    for name, spots in (("lift1", ((4, 1), (5, 2), (6, 3), (8, 3))), ("lift2", ((4, 1), (5, 3), (6, 4))), ("chute1", ((4, 3), (7, 2), (9, 1))), ("chute2", ((2, 5), (5, 4), (7, 3), (9, 2)))):
        for q, bays in spots:
            out += trestle(n(name, q), bays, lv=ALL if q in (5, 7) else MID)
    for name, spots, bays in (("top1", (1, 3, 6, 9, 11), 3), ("top2", (2, 4, 6, 8, 10), 5)):
        for q in spots:
            out += trestle(n(name, q), bays, lv=ALL if q in (1, 2, 6, 10, 11) else MID)
        # braces from tower to tower, up and down along the outer legs
        foot = lambda q, t: [f"lerp({a}, {b}, {t})" if a != b else a for a, b in zip(aside(n(name, q), -0.62, -0.4), [*aside(n(name, q), -1.45)[:1], "0.05", *aside(n(name, q), -1.45)[2:]])]
        out += [rod(0.05, [foot(q, 0.95 if (e + s) % 2 else 0.4) for e, q in enumerate(spots)], [0, 0, 0], "metal", MID) for s in (0, 1)] + [rod(0.05, [foot(q, 0.4) for q in spots], [0, 0, 0], "metal", MID)]
    # a walkway with its handrail on the left of each lift and round the outside of each bend
    for names in (("lift1", "top1"), ("lift2", "top2")):
        ks = ways(*names)
        out += [swept(flat(wide, thick), [aside(k, side, y) for k in ks], [0, 0, 0], m, MID) for side, y, wide, thick, m in ((-1.3, 0.02, 0.6, 0.05, "steel_tread"), (-1.595, 0.55, 0.05, 0.05, "rail"), (-1.595, 1.05, 0.05, 0.05, "rail"))]
        stops = [k for k in ks if k - SPAN[names[0]][0] not in (1, 2, 8, 9, 10)]
        out.append(rod(0.025, [aside(k, -1.595, y) for q, k in enumerate(stops) for y in ((0.02, 1.05) if q % 2 == 0 else (1.05, 0.02))], [0, 0, 0], "rail", NEAR))
    return out


def name_board():
    """The name in lit letters on a light frame over the higher bend, facing the near end."""
    text, cap, x0, y0, z = "SPLASH CREEK", 0.9, X0 + (B - A) / 2, "hh + 2.35", "zb - 3.6"
    gap = 0.3
    widths = [0.42 if c == " " else S[c][0] for c in text]
    whole = (sum(widths) + gap * (len(text) - 1)) * cap
    out, at = [], x0 - whole / 2
    for c, w in zip(text, widths):
        if c != " ":
            for t, stroke in enumerate(S[c][1]):
                path = [[r4(cap * a), r4(cap * b), 0] for a, b in stroke]
                for grow, thick, front, m in ((0.24, 0.1, 0.0, "pb"), (0.12, 0.06, 0.03, "bulbs_warm")):
                    out.append(swept(facing(stroke, grow, thick, front + 0.005 * t, lamps=front > 0), path, [r4(at), y0, z], m, MID, **(dict(fit=True) if front else {})))
        at += (w + gap) * cap
    lo, hi = r4(x0 - whole / 2 - 0.3), r4(x0 + whole / 2 + 0.3)
    out += [bar(0.03, [[lo, f"{y0} + {r4(q)}", 0], [hi, f"{y0} + {r4(q)}", 0]], [0, 0, f"{z} - 0.1"], "metal", MID) for q in (-0.12, 0.42, cap + 0.12)]
    out += [bar(0.05, [[r4(x0 + s * 4), "hh - 0.1", 0], [r4(x0 + s * 3.75), f"{y0} + {cap + 0.12}", 0]], [0, 0, f"{z} - 0.1"], "metal", ALL) for s in (-1.24, 1.24)]
    out += [rod(0.025, [[r4(x0 + whole * (q / 8 - 0.5)), f"{y0} + {-0.12 if q % 2 == 0 else cap + 0.12}", 0] for q in range(9)], [0, 0, f"{z} - 0.1"], "metal", NEAR), rod(0.04, [[r4(x0 + 4.96), f"{y0} + 0.9", 0], [r4(x0 + 4.96), "hh + 0.1", -1.9]], [0, 0, f"{z} - 0.1"], "metal", NEAR), rod(0.04, [[r4(x0 - 4.96), f"{y0} + 0.9", 0], [r4(x0 - 4.96), "hh + 0.1", -1.9]], [0, 0, f"{z} - 0.1"], "metal", NEAR), box(r4(whole), cap, 0.1, [r4(x0), y0, z], "pb", FAR)]
    return [{**p, "when": f"({p['when']}) && sign" if "when" in p else "sign"} for p in out]


# ------------------------------------------------------------------ the boats
SPOTS = [("station", 2), ("lift1", 7), ("chute1", 1), ("ring1", 5), ("lift2", 3), ("lift2", 9), ("chute2", 5), ("ring2", 5)]  # where each boat stands while the ride rests; about as many seconds from one to the next
N = len(SPOTS)


def aboard(many, outline, path, m, lv=NEAR, **k):
    """A piece of a boat: an outline (across, up) led along points (x, y, z) of the boat's own, z forwards; `many` copies to a boat, j the copy."""
    pts = [{**line[SPAN[name][0] + q], "at": afloat(SPAN[name][0] + q)} for name, q in SPOTS]

    def of(values):
        out = values[-1]
        for q in range(N - 2, -1, -1):
            out = f"k == {q} ? {values[q]} : {out}" if q == N - 2 else f"k == {q} ? {values[q]} : ({out})"
        return out

    own = dict(k=f"floor(i / {many})", j=f"i % {many}", bx=of([p["at"][0] for p in pts]), by=of([p["at"][1] for p in pts]), bz=of([p["at"][2] for p in pts]), ba=of([r4(p["heading"]) for p in pts]), bp=of([r4(p["pitch"]) for p in pts]), sa="sin(ba)", ca="cos(ba)", sp="sin(bp)", cp="cos(bp)")
    led = []
    for x, y, z in path:
        ahead = f"(({z}) * cp - ({y}) * sp)"
        led.append([f"({x}) * ca + {ahead} * sa", f"({y}) * cp + ({z}) * sp", f"{ahead} * ca - ({x}) * sa"])
    return swept(outline, led, ["bx", "by", "bz"], m, lv, count=N * many, let=own, **k)


def boats():
    """A hollow log: bark, a pale cut face at the bow, black padding round the opening, two benches with backs, hand rails."""
    y0 = 0.7
    arc = lambda r, a, b, n: [[r4(r * co(a + (b - a) * q / n)), r4(r * si(a + (b - a) * q / n))] for q in range(n + 1)]
    shell = lambda r, t, n: arc(r, 152, 388, n) + arc(r - t, 388, 152, n)
    run = lambda *zs, y=y0, x=0: [[x, y if isinstance(z, str) else r4(y + (0.12 * max(0, abs(z) - 0.8) / 0.7 if y == y0 else 0)), z] for z in zs]
    out = [aboard(1, shell(0.58, 0.09, 9), run(-1.5, -0.8, 0.75), "log", NEAR), aboard(1, polygon(0.58, 12, 15), run(0.72, 1.42), "log", NEAR), aboard(1, polygon(0.5, 12, 15), run(1.42, 1.47), "wood_ring", MID), aboard(1, [[-0.5, 0], [-0.62, -0.16], [-0.44, -0.44], [0, -0.6], [0.44, -0.44], [0.62, -0.16], [0.5, 0], [0.36, -0.34], [0, -0.48], [-0.36, -0.34]], run(1.3, 1.54), "rubber", NEAR),
           aboard(1, [[r4(a), r4(b + 0.05)] for a, b in (map(float, q) for q in polygon(0.6, 12, 15))], run(-1.62, -1.44), "log", NEAR), aboard(1, [[r4(a), r4(b + 0.05)] for a, b in (map(float, q) for q in polygon(0.52, 12, 15))], run(-1.66, -1.62), "wood_ring", NEAR),
           aboard(1, [[-0.62, 0.2], [0.62, 0.2], [0.55, 0.42], [0.3, 0.66], [-0.3, 0.66], [-0.55, 0.42]], run(0.62, 0.78), "leather_black", MID), aboard(1, [[-0.44, -0.34], [0.44, -0.34], [0.46, -0.28], [-0.46, -0.28]], run(-1.44, 0.72), "oak_pale", NEAR),
           aboard(2, [["(j * 2 - 1) * 0.5 - 0.06", 0.24], ["(j * 2 - 1) * 0.5 + 0.06", 0.24], ["(j * 2 - 1) * 0.5 + 0.06", 0.31], ["(j * 2 - 1) * 0.5 - 0.06", 0.31]], run(-1.5, 0.7), "oak_pale", MID), aboard(2, shell(0.6, 0.02, 7), run("j * 1.5 - 1.02", "j * 1.5 - 0.94"), "graphite", NEAR),
           aboard(2, [[-0.42, -0.1], [0.42, -0.1], [0.42, 0.02], [-0.42, 0.02]], run("j * 1.0 - 1.36", "j * 1.0 - 0.9"), "leather_black", NEAR), aboard(2, [[-0.4, 0.0], [0.4, 0.0], [0.34, 0.56], [-0.34, 0.56]], run("j * 1.0 - 1.44", "j * 1.0 - 1.36"), "leather_black", MID),
           aboard(4, polygon(0.018, 5), [["(j % 2 * 2 - 1) * 0.5", 0.99, "floor(j / 2) * 1.0 - 0.95"], ["(j % 2 * 2 - 1) * 0.5", 1.14, "floor(j / 2) * 1.0 - 0.88"], ["(j % 2 * 2 - 1) * 0.5", 1.14, "floor(j / 2) * 1.0 - 0.52"], ["(j % 2 * 2 - 1) * 0.5", 0.99, "floor(j / 2) * 1.0 - 0.45"]], "steel", NEAR),
           aboard(1, [[-0.56, -0.2], [-0.4, -0.45], [0.4, -0.45], [0.56, -0.2], [0.5, 0.3], [-0.5, 0.3]], run(-1.6, 1.45), "log", FROM_MID)]
    return moved("boat", out)


# ------------------------------------------------------------------ splashes
def spray():
    """Where a chute runs out: broken water that lies in the trough. A swell of low round domes that run into one another, close and
    white at the chute's foot, lower, thinner and further apart downstream."""
    dome = [["r_", -0.02], ["0.93 * r_", "0.3 * hy"], ["0.74 * r_", "0.66 * hy"], ["0.42 * r_", "0.92 * hy"], [0, "hy"]]
    out = []
    for x, z in ((A, "(zl + c1)"), (B, "(zb + c2)")):
        for far, power, wide, high, many, m, lv, seed in ((3.0, 1.5, 0.2, 0.13, 46, "water_white", NEAR, 0), (4.4, 1.0, 0.24, 0.06, 26, "water_foam", NEAR, 300), (6.0, 0.8, 0.36, 0.018, 20, "film_milky", MID, 600), (2.6, 1.3, 0.42, 0.12, 12, "water_white", [1, 1], 0)):
            # t: how far downstream, 0 to 1; a dome is lower and smaller the further it has drifted
            own = dict(t=f"pow((i + rand(i + {seed})) / n, {power})", r_=f"{wide} * (0.55 + 0.7 * rand(i + {seed + 60})) * (1.1 - 0.45 * t)", hy=f"{high} * (0.45 + 0.7 * rand(i + {seed + 120})) * (1.08 - 0.75 * t)")
            out.append(lathe(dome, [f"{r4(X0 + x)} + (0.9 - r_) * (2 * rand(i + {seed + 180}) - 1)", 1.5, f"{z} - 0.6 + {far} * t"], m, lv, count=many, let=own))
    return out


# ------------------------------------------------------------------ the ground
def ground():
    """The shallow pool with its kerb and rocks, a fence of timber, the paved corner with the ways in and out."""
    xa, xb, za, zb_ = X0 - B - 1.55, X0 + B + 1.6, "(0 - d / 2 + 0.75)", "(d / 2 - 0.85)"
    long, mid = f"({zb_} - {za})", f"(({za} + {zb_}) / 2)"
    wide, cx = r4(xb - xa), r4((xa + xb) / 2)
    out = [box(wide, 0.06, long, [cx, 0.01, mid], "sea_blue", MID), box(wide, 0.02, long, [cx, 0.29, mid], "water", MID), box(wide, 0.3, long, [cx, 0, mid], "sea_sky", FAR)]
    out += [box(0.3, 0.46, f"{long} + 0.6", [f"i == 0 ? {r4(xa - 0.15)} : {r4(xb + 0.15)}", 0, mid], "concrete_fair", ALL, count=2, round=0.02), box(wide, 0.46, 0.3, [cx, 0, f"i == 0 ? {za} - 0.15 : {zb_} + 0.15"], "concrete_fair", ALL, count=2, round=0.02)]
    out += [box(r4(10.45 + xa - 0.3), 0.05, "d", [r4((xa - 0.3 - 10.45) / 2), 0, 0], "paving", ALL)]
    # rocks: in the pool's corners and at the foot of the towers
    rock = [[-0.95, -0.5], [-0.3, -0.8], [0.6, -0.72], [1.0, -0.1], [0.72, 0.62], [-0.05, 0.85], [-0.8, 0.45]]
    spots = [(9.0, "d / 2 - 2.0", 1.0), (7.7, "d / 2 - 1.6", 0.66), (9.4, "d / 2 - 3.6", 0.62), (-4.9, "d / 2 - 1.9", 0.95), (-3.7, "d / 2 - 1.5", 0.6), (-5.3, "d / 2 - 3.4", 0.55), (1.8, "zf - 1.2", 1.05), (2.7, "zf - 0.3", 0.62), (2.0, "zf + 1.0", 0.8), (1.0, "zf - 0.2", 0.6), (1.9, "zl + 1", 0.95), (2.8, "zl + 2.4", 0.6), (9.3, "0 - d / 2 + 2", 0.9), (-4.9, "0 - d / 2 + 2.4", 0.8)]
    for q, (x, z, k) in enumerate(spots):
        turn = [-90 + (q * 7 % 16 - 8), q * 77 % 360, 0]
        out += [prism(r4(1.25 * k), [[r4(a * k), r4(b * k), r4(0.12 * k)] for a, b in rock], [x, r4(0.5 * k), z], ("rock_grey", "rock_brown", "rock_pale")[q % 3], MID, turn=turn, round=r4(0.22 * k)), prism(r4(0.7 * k), [[r4(a * k * 0.62), r4(b * k * 0.7)] for a, b in rock], [r4(x + 0.12 * k), r4(1.2 * k), z], ("rock_grey", "rock_brown", "rock_pale")[q % 3], NEAR, turn=[turn[0] + 14, turn[1] + 60, 0], round=r4(0.2 * k))]
    # the fence: posts and three boards; it leaves the front left corner to the gates
    ends = [[-5.95, 0, "d / 2 - 0.12"], [10.33, 0, "d / 2 - 0.12"], [10.33, 0, "0.12 - d / 2"], [-10.33, 0, "0.12 - d / 2"], [-10.33, 0, "d / 2 - 0.12"]]
    out += [swept(flat(0.05, 0.14), ends, [0, y, 0], "timber", MID) for y in (0.35, 0.68, 1.02)]
    out += [box(0.12, 1.2, 0.12, ["i < np ? (i % 2 * 2 - 1) * 10.33 : -10.33 + 20.66 * (i - np) / 8", 0, "i < np ? 0.12 - d / 2 + (d - 0.24) * floor(i / 2) / (np / 2 - 1) : 0.12 - d / 2"], "timber", MID, count="np + 9"), box(0.12, 1.2, 0.12, ["-5.95 + 16.28 * i / 6", 0, "d / 2 - 0.12"], "timber", MID, count=7)]
    # the two ways: a frame of logs, a board, a gate
    for q, (text, x, hue, way) in enumerate((("ENTER", -9.3, "enamel_green", "in"), ("EXIT", -7.05, "enamel_red", "out"))):
        out += [post(0.1, 2.7, [f"{x} + {two_} * 1.0", 0, "d / 2 - 0.12"], "timber", MID, 8, count=2), box(2.2, 0.42, 0.09, [x, 2.32, "d / 2 - 0.12"], hue, MID, round=0.02), box(2.04, 0.12, 0.05, [x, 2.76, "d / 2 - 0.12"], "bulbs_warm", MID, fit=True, when="lit"), *plain_name(text, 0.24, x, 2.41, "d / 2 - 0.075", "enamel_cream")]
        out += moved(f"gate_{way}", box(1.78, 0.12, 0.04, [x, "0.25 + 0.34 * i", "d / 2 - 0.12"], "timber", MID, count=3), box(0.08, 0.95, 0.05, [f"{x} + {two_} * 0.85", 0.15, "d / 2 - 0.12"], "timber", MID, count=2))
    return out


def station():
    """The deck beside the outer trough, stairs up from the gates, the striped awning, the operator's desk; the pump house and its pipe."""
    out = [box(4.6, 0.1, "zs - ze", [-8.1, "dk - 0.1", "(zs + ze) / 2"], "floor_planks", ALL), box(4.6, 0.3, 0.06, [-8.1, "dk - 0.4", "i == 0 ? zs - 0.03 : ze + 0.03"], "timber", MID, count=2), box(0.06, 0.3, "zs - ze", [f"i == 0 ? -10.37 : -5.83", "dk - 0.4", "(zs + ze) / 2"], "timber", MID, count=2), box(0.16, "dk - 0.1", 0.16, [f"{two_} * 2.18 - 8.1", 0, "ze + 0.15 + (zs - ze - 0.3) * floor(i / 2) / (n / 2 - 1)"], "timber", MID, count="2 * (round((zs - ze) / 3) + 1)")]
    # stairs: two flights of ten steps with the middle rail between them
    out += [box(2.16, 0.045, 0.31, [-8.1 - 1.11, "dk * (i + 1) / 10 - 0.045", "zs + 0.28 * (9 - i) - 0.14"], "floor_planks", MID, count=9), box(2.16, 0.045, 0.31, [-8.1 + 1.11, "dk * (i + 1) / 10 - 0.045", "zs + 0.28 * (9 - i) - 0.14"], "floor_planks", MID, count=9), sheet(0.06, [[0, "dk - 0.02", 0], [0, "dk - 0.36", 0], [0, 0.0, 2.3], [0, 0.17, 2.66]], ["-10.36 + 2.26 * i", 0, "zs"], "timber", MID, count=3), swept(flat(0.07, 0.07), [[0, "dk", 0.0], [0, "dk + 0.95", 0], [0, 1.0, 2.6], [0, 0, 2.6]], ["-10.36 + 2.26 * i", 0, "zs"], "timber", MID, count=3)]
    # rails: behind, at the far end, and beside the trough but where one gets in
    out += [swept(flat(0.05, 0.12), [[-10.33, "dk", "zs - 0.05"], [-10.33, "dk", "ze + 0.06"], [-5.86, "dk", "ze + 0.06"], [-5.86, "dk", "ze + 0.9"]], [0, y, 0], "timber", MID) for y in (0.4, 0.72, 1.02)]
    # the awning: stripes over an arch, a scalloped edge, posts
    arch = [(-2.6, 0.0), (-1.8, 0.48), (-0.87, 0.75), (0, 0.84), (0.87, 0.75), (1.8, 0.48), (2.6, 0.0)]
    vault = [[r4(a), r4(b)] for a, b in arch[::-1]][::1] + [[r4(a * 0.985), r4(b - 0.035)] for a, b in arch]
    out += [prism("(aw - ae) / ns", vault, [-8.0, "dk + 2.65", "ae + (aw - ae) * (i + 0.5) / ns"], ["stripe", "enamel_cream"], MID, count="ns", pick="i"), prism("aw - ae", [[r4(a), r4(b)] for a, b in arch[::-1]], [-8.0, "dk + 2.65", "(aw + ae) / 2"], "stripe", FAR)]
    out += [prism(0.025, [["(aw - ae) / ns / -2", 0], ["(aw - ae) / ns / -2", -0.18], ["(aw - ae) / ns * -0.3", -0.29], ["(aw - ae) / ns * 0.3", -0.29], ["(aw - ae) / ns / 2", -0.18], ["(aw - ae) / ns / 2", 0]], [f"i < ns ? -10.6 : -5.4", "dk + 2.66", "ae + (aw - ae) * (i % ns + 0.5) / ns"], ["stripe", "enamel_cream"], NEAR, count="2 * ns", pick="i % ns", turn=[0, 90, 0])]
    out += [box(0.1, 2.66, 0.1, [f"i % 2 == 0 ? -10.3 : -5.95", "dk", "ae + 0.4 + (aw - ae - 0.8) * floor(i / 2) / 3"], "stripe", ALL, count=8), swept(flat(0.06, 0.06), [[-2.5, 0, 0], [2.5, 0, 0]], [-8.0, "dk + 2.62", "ae + 0.4 + (aw - ae - 0.8) * i / 3"], "stripe", NEAR, count=4), box(0.05, 0.12, "aw - ae - 0.2", [-5.36, "dk + 2.68", "(aw + ae) / 2"], "bulbs_warm", NEAR, fit=True, when="lit")]
    # the operator's desk, waiting lines, a clock-face of the tide
    out += [box(0.9, 0.95, 0.5, [-9.7, "dk", "ze + 0.8"], "timber", MID), prism(0.9, [[-0.3, 0], [0.3, 0], [0.3, 0.06], [-0.3, 0.26]], [-9.7, "dk + 0.95", "ze + 0.8"], "graphite", NEAR, turn=[0, 180, 0]), prism(0.03, polygon(0.035, 8), ["-10.0 + 0.15 * i", "dk + 1.18", "ze + 0.8"], ["signal_green", "signal_amber", "signal_red"], NEAR, count=5, pick="i", turn=[-70, 180, 0]), swept(flat(0.05, 0.05), [[0, "dk", 0], [0, "dk + 1.0", 0], [0, "dk + 1.0", "aw - ae - 3.4"], [0, "dk", "aw - ae - 3.4"]], [-8.0, 0, "ae + 2.6"], "timber", MID)]
    # the pump house
    hx, hz = -8.75, "(3.1 - d / 2)"
    out += [box(2.9, 2.3, 3.4, [hx, 0, hz], "timber", ALL), prism(3.42, [[-1.45, 0], [1.45, 0], [0, 1.15]], [hx, 2.3, hz], "timber", ALL), *[prism(3.9, [[0, 1.22], [s * 1.75, -0.18], [s * 1.75, -0.09], [0, 1.32]][::s], [hx, 2.3, hz], "roof_shingle", ALL) for s in (-1, 1)], box(0.95, 1.95, 0.06, [hx, 0.05, f"{hz} + 1.72"], "enamel_red", MID), box(0.7, 0.55, 0.05, [r4(hx + 1.46), 1.2, hz], "graphite", MID, turn=[0, 90, 0]), box(0.05, 0.05, 0.72, [r4(hx + 1.49), "1.28 + 0.1 * i", hz], "steel", NEAR, count=4), box(3.0, 0.12, 0.12, [hx, 2.24, f"{hz} + 1.72"], "enamel_cream", NEAR)]
    zp = "(1.15 - d / 2)"
    top = X0 + (B - A) / 2
    out += [pipe(0.16, [[-7.3, 0.75, hz], [-6.7, 0.75, hz], [-6.7, 0.75, zp], [r4(top), 0.75, zp], [r4(top), "hh + 1.2", zp], [r4(top), "hh + 1.2", f"{zp} + 0.3"], [r4(top), "hh + 0.9", f"{zp} + 0.45"]], [0, 0, 0], "enamel_green", MID, 8), prism(0.08, polygon(0.23, 10), [r4(top), "1.5 + (hh - 2.5) * i / 4", zp], "enamel_green", NEAR, count=5, **UP), prism(0.1, polygon(0.26, 10), ["-5.5 + 2.6 * i", 0.75, zp], "enamel_green", NEAR, count=4, turn=[0, 90, 0])]
    return out


wood = lambda id, pt, en, d: stuff(id, pt, en, d, "wood paint")
SPEED = 2.3
flume = recipe("log_flume", "Log flume", "Market sizes: transportable flume of 47.5 x 18.6 m with 187 m of channel and 8 boats for 4 people; two belt lifts, two chutes of about 45 degrees; troughs, towers, boats and station taken from photographs, with people as the scale", [21.3, "hh + 3.55", "d"],
    [length("d", "Comprimento", "Length", 47, 45, 56, "z"), length("h", "Altura da queda grande", "Height of the great chute", 12, 10.5, 14, "y"), PAINT("flume", "Calha", "Trough", "enamel_turquoise"), PAINT("metal", "Torres", "Towers", "enamel_cream"), PAINT("rail", "Guarda-corpos", "Handrails", "enamel_yellow"), PAINT("pb", "Cor do letreiro", "Letters", "enamel_red", "sign"), PAINT("stripe", "Toldo", "Awning", "enamel_blue"), stuff("log", "Barcos", "Boats", "bark_red", "bark wood paint"), wood("timber", "Madeira", "Timber", "weathered"), switch("sign", "Letreiro", "Sign", True), switch("lit", "Lâmpadas", "Bulbs", True)],
    [ground(), troughs(), towers(), name_board(), spray(), station(), boats()],
    {**dict(hh="min(h, 1 + (d - 30) / 1.426)", h1="1 + 0.6 * (hh - 1)", zf="d / 2 - 9.5", zb="7.7 - d / 2", zl="zb + 5.2", l1=f"(h1 - 1) / {RUN}", l2=f"(hh - 1) / {RUN}", z1="zl + l1", z2="zb + l2", c1=f"{FALL} * (h1 - 1)", c2=f"{FALL} * (hh - 1)", dk="1.75", zs="zf + 2.2", ze="z1 + 0.6", aw="zs - 0.1", ae="ze - 0.1", np="2 * (round(d / 2.6) + 1)", ns="2 * round((aw - ae) / 1.1) + 1"), **GONE},
    fixed="x", over=0.6, loose=True, clear=dict(front=2),
    moving=[dict(id="boat", name=two("Barcos", "Boats"), kind="track", axis=[0, 0, 1], each=N, at=[0, 0, 0], path=[afloat(k) for k in range(len(line))], start="0", span=2.0, open="g12", seconds="g12 / 2.7", loop=True, fall=True, apart=True, slow=SPEED, drag=0.012, wet=0.16, pool=1.25),
            *[dict(id=f"gate_{way}", name=two(pt, en), kind="hinge", axis=[0, 1, 0], at=[f"{x} - 0.9", 0, "d / 2 - 0.12"], open=88, seconds=1.2) for way, pt, en, x in (("in", "Entrada", "Entrance", -9.3), ("out", "Saída", "Exit", -7.05))]],
    lights=[dict(at=[-8.0, "dk + 2.5", "ae + (aw - ae) * (i + 0.5) / 2"], count=2, lumens=900, kelvin=2900, when="lit"), dict(at=[r4(X0 + B - 1.2), 3.4, "zb + c2 + 3"], lumens=1600, kelvin=4000, when="lit"), dict(at=[r4(X0 + (A + B) / 2), "hh * (i == 0 ? 0.95 : 0.6)", "zb + c2 * (i == 0 ? 0.4 : 0.95)"], count=2, lumens=2400, kelvin=4000, when="lit"), dict(at=[r4(X0 + 2.0), "hh + 2.6", "zb - 1.5"], lumens=1200, kelvin=3000, when="lit && sign")],
    anchors=[anchor("way_in", "stand", [-9.4, "dk", "zs - 1"], 180), anchor("operator", "stand", [-9.7, "dk", "ze + 1.5"], 180), anchor("boarding", "stand", [-6.4, "dk", "(zs + ze) / 2"], 90)],
    facts=[fact("boats", "Barcos", "Boats", str(N)), fact("seats", "Lugares", "Seats", str(4 * N)), fact("channel", "Comprimento da calha", "Length of the channel", "g12", "m"), fact("drop", "Queda grande", "Great drop", "hh - 1", "m")])
flume["moving"][0]["start"] = None

if __name__ == "__main__":
    pts = [line[SPAN[name][0] + q]["far"] for name, q in SPOTS]
    text = pts[-1]
    for q in range(N - 2, -1, -1):
        text = f"i == {q} ? {pts[q]} : ({text})"
    flume["moving"][0]["start"] = text
    save(slim(flume))
