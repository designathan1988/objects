"""city.rides, the dragon coaster for children: one long dragon runs round a low oval, from a station behind a castle's front.
The line: a straight in front with the station and the lift, a level bend at the top, a straight behind with the drop and two low hills, a level bend home.
All climbs lie on the straights: a train that climbs in a bend would lean over by and by. What is written on it is in English.
Usage: python tools/families/ride_dragon_coaster.py"""
import math

from lib import *
from ride_ghost_train import band, co, ngon, painted, plus, rod, si, spun, strip

PAINT = lambda id, pt, en, d, when=None: stuff(id, pt, en, d, "paint metal", when)
side = "(i == 0 ? -1 : 1)"
deg = math.degrees
across = lambda points, wide, at, m, lv=MID, **k: prism(wide, points, at, m, lv, **k)  # the train heads for +x: an outline (ahead, up), as wide as it says

# ------------------------------------------------------------------ the line
HILLS = [(0, 1), (0.33, 0), (0.52, 0.5), (0.7, 0), (0.85, 0.27), (1, 0)]  # the straight behind: (share of its length, share of the height)
eased = lambda t: (1 - co(180 * t)) / 2
GAUGE = 0.36  # half of it


def hill(u):
    for (a, p), (b, q) in zip(HILLS, HILLS[1:]):
        if u <= b + 1e-9:
            return p + (q - p) * eased((u - a) / (b - a))


hill_at = "".join(f"u < {b} ? {p} + {q - p:.3f} * (1 - cos(180 * (u - {a}) / {b - a:.3f})) / 2 : " for (a, p), (b, q) in zip(HILLS, HILLS[1:])) + "0"  # the same as a sum
hill_way = "".join(f"u < {b} ? {(q - p) * math.pi / 2 / (b - a):.4f} * sin(180 * (u - {a}) / {b - a:.3f}) : " for (a, p), (b, q) in zip(HILLS, HILLS[1:])) + "0"  # and how steep: height to a whole length


def line(aside=0.0, fine=1.0):
    """The points of the track from the left end of the station once round, so far to its left: rails, train and supports share them."""
    n = lambda k: max(2, round(k * fine))
    out = [["xl", "y0", f"zs - {aside}"], ["xr - ramp", "y0", f"zs - {aside}"]]
    out += [[f"xr - ramp * {1 - k / n(10):.4f}", f"y0 + rise * {eased(k / n(10)):.4f}", f"zs - {aside}"] for k in range(1, n(10) + 1)]
    out += [[f"xr + (r - {aside}) * {si(k * 180 / n(12)):.4f}", "y0 + rise", f"zm + (r - {aside}) * {co(k * 180 / n(12)):.4f}"] for k in range(1, n(12) + 1)]
    out += [[f"xr - ls * {k / n(24):.4f}", f"y0 + rise * {hill(k / n(24)):.4f}", f"zs - 2 * r + {aside}"] for k in range(1, n(24) + 1)]
    return out + [[f"xl - (r - {aside}) * {si(k * 180 / n(12)):.4f}", "y0", f"zm - (r - {aside}) * {co(k * 180 / n(12)):.4f}"] for k in range(1, n(12) + 1)]


def track():
    """Two round rails, ties like the rungs of a ladder, raking legs in pairs with webs, a foot under each; the lift's tyres; lamps along the outside."""
    out = []
    for s in (1, -1):
        for lv, fine, m in (([0, 0], 1.0, 6), ([1, 1], 0.7, 4), ([2, 2], 0.45, 3)):
            pts = line(s * GAUGE, fine)
            out.append(part("tube", "metal", lv, [0, 0, 0], points=[[a, b] for a, b in ngon(0.05, m, 45)], path=[*pts[:-1], pts[0]]))
    for lv, fine in (([0, 0], 1.0), ([1, 1], 0.7)):  # a row of lamps along its outside
        pts = line(-0.68, fine)
        out.append(part("tube", "bulbs_warm", lv, [0, 0, 0], points=[[0.03, 0.04], [0.03, 0.1], [-0.03, 0.1], [-0.03, -0.02], [0.03, -0.02]], path=[*pts[:-1], pts[0]], fit=True, when="lit"))
    # what stands on the straights: x and the height come from u, the share of the straight behind, or from v, that of the lift
    rear = lambda many, more="0.5": dict(u=f"(i + {more}) / {many}", x="xr - ls * u", y=f"y0 + rise * ({hill_at})")
    lift = lambda many, more="0.5": dict(v=f"(i + {more}) / {many}", x="xr - ramp * (1 - v)", y="y0 + rise * (1 - cos(180 * v)) / 2")
    for many, let, z, lean in (("ne", rear("ne"), "zs - 2 * r", f"0 - atan2(rise * ({hill_way}), ls)"), ("nl", lift("nl"), "zs", "atan2(rise * 1.5708 * sin(180 * v), ramp)"), ("nf", dict(x="xl + (i + 0.5) * (ls - ramp) / nf", y="y0"), "zs", "0")):
        out.append(box(0.07, 0.05, 2 * GAUGE + 0.34, ["x", "y - 0.045", z + (" - 0.17" if "r" in z else " + 0.17")], "metal", MID, count=many, let=let, turn=[0, 0, lean], hide="front back"))
    out.append(box(0.07, 0.05, 2 * GAUGE + 0.34, ["(i < nb ? xr : xl) + w_ * (r + 0.17) * sin(a_)", "(i < nb ? y0 + rise : y0) - 0.045", "zm + (r + 0.17) * cos(a_)"], "metal", MID, count="2 * nb", let=dict(w_="(i < nb ? 1 : -1)", a_="(i % nb + 0.5) * 180 / nb"), turn=[0, "w_ * a_", 0], hide="front back"))
    # raking legs: a trestle across the track, its feet apart, with a web and a foot plate; two more lean along the track where it is high
    legs = lambda many, let, z: [rod(0.034, [[0, "0.05 - y", 0.756], [0, -0.06, 0.36], [0, -0.06, -0.36], [0, "0.05 - y", -0.756]], ["x", "y", z], "metal", MID, count=many, let=let), rod(0.02, [[0, "0.05 - y + (y - 0.1) * 0.2", 0.666], [0, -0.1, -0.378]], ["x", "y", z], "metal", NEAR, count=many, let=let, when="y > 0.95"), box(0.24, 0.03, 0.24, ["x", 0.04, f"{z} + {side.replace('i', '(i % 2)')} * 0.756"], "metal", NEAR, count=f"2 * ({many})", let={k: v.replace("(i +", "(floor(i / 2) +") for k, v in let.items()}), box(0.42, 0.04, 1.9, ["x", 0, z], "planks", MID, count=many, let=let)]
    out += legs("ns_", rear("ns_"), "zs - 2 * r") + legs("3", lift("3", "0.62"), "zs")
    a = dict(w_="(i < 5 ? 1 : -1)", a_="(i % 5 + 0.5) * 36", y="i < 5 ? y0 + rise : y0", cx="i < 5 ? xr : xl", sn="w_ * sin(a_)", cs="cos(a_)")
    at_ = lambda far, y: [f"cx + (r + {far}) * sn", y, f"zm + (r + {far}) * cs"]
    out += [rod(0.036, [at_(0.76, 0.05), at_(0.36, "y - 0.06"), at_(-0.36, "y - 0.06"), at_(-0.76, 0.05)], [0, 0, 0], "metal", MID, count=10, let=a), rod(0.02, [at_(0.68, "0.05 + y * 0.2"), at_(-0.38, "y - 0.1")], [0, 0, 0], "metal", NEAR, count=10, let=a, when="y > 0.95"), box(1.9, 0.04, 0.42, at_(0, 0), "planks", MID, count=10, let=a, turn=[0, "w_ * a_ - 90", 0])]
    # for afar, one post under each place
    out += [box(0.12, "y", 0.12, ["x", 0, "zs - 2 * r"], "metal", FAR, count="min(ns_, 9)", let=rear("min(ns_, 9)"), hide="top bottom"), box(0.12, "i < 5 ? y0 + rise : y0", 0.12, ["i < 5 ? xr + r * sin((i + 0.5) * 36) : xl - r * sin((i - 4.5) * 36)", 0, "zm + r * cos((i % 5 + 0.5) * 36)"], "metal", FAR, count=10, hide="top bottom")]
    # the lift: two tyres that push the train up, on arms with their motors
    out += [across([[round(0.21 * co(q * 30), 3), round(0.21 * si(q * 30), 3)] for q in range(12)], 0.13, ["xr - ramp * (0.86 - 0.36 * i)", "y0 + rise * (1 - cos(180 * (0.14 + 0.36 * i))) / 2 - 0.05", "zs"], "rubber", MID, count=2), box(0.62, 0.12, 0.2, ["xr - ramp * (0.86 - 0.36 * i) + 0.2", "y0 + rise * (1 - cos(180 * (0.14 + 0.36 * i))) / 2 - 0.27", "zs + 0.17"], "iron", NEAR, count=2, turn=[0, 0, 24]), cyl(0.1, 0.26, ["xr - ramp * (0.86 - 0.36 * i) + 0.42", "y0 + rise * (1 - cos(180 * (0.14 + 0.36 * i))) / 2 - 0.29", "zs + 0.3"], "motor", NEAR, count=2, turn=[90, 0, 0])]
    # tall lamps shaped like flowers that stand inside the oval and bow inwards, clear of the dragon's head
    lamp = dict(lx="(i % 3 - 1) * ls * 0.42", up="(i % 2 == 0 ? 0.35 : 0)")
    return out + [rod(0.032, [["lx", 0, "zs - 2 * r + 1.2"], ["lx", "3.3 + up", "zs - 2 * r + 1.2"], ["lx", "3.9 + up", "zs - 2 * r + 1.4"], ["lx", "4.0 + up", "zs - 2 * r + 1.75"], ["lx", "3.75 + up", "zs - 2 * r + 1.95"]], [0, 0, 0], "stalk", MID, count=3, let=lamp), lathe([[0.3, -0.4], [0.2, -0.3], [0.15, -0.12], [0.07, 0.02], [0, 0.05]], ["lx", "3.72 + up", "zs - 2 * r + 1.95"], ["bell_a", "bell_b", "trim"], MID, count=3, let=lamp, pick="i"), cyl(0.14, 0.05, ["lx", "3.4 + up", "zs - 2 * r + 1.95"], "bulb_warm", NEAR, count=3, let=lamp, when="lit")]


# ------------------------------------------------------------------ the dragon: head car first (it is number 0), then the cars, the last with the tail
RIDE = 0.2  # how high the cars stand over the middle of the rails: enough for their overhang where the track turns up
PITCH, LEAD = 1.13, 0.98  # from car to car, and from the head car to the first
SPINE = [(0.34, 0.45, 0.36), (0.56, 0.58, 0.38), (0.68, 0.7, 0.375), (0.71, 0.81, 0.35), (0.6, 0.99, 0.305), (0.47, 1.16, 0.265), (0.4, 1.32, 0.235), (0.41, 1.48, 0.215), (0.48, 1.62, 0.2)]  # chest and neck: ahead, up, radius
stand = lambda x, y: (round(0.56 + (x - 0.34) * 0.92, 3), round(0.1 + (y - 0.1) * 0.8, 3))  # before the tub, and no taller than the photographs show beside a child
SPINE = [(*stand(x, y), round(r * 0.93, 3)) for x, y, r in SPINE]
LOOK = [-40, -28, -8, 18, 30, 22, 2, -22, -40]  # which way their front looks


def frustum(a, b, m, lv):
    """One length of a neck between two of its places."""
    (x0, y0, r0), (x1, y1, r1) = a, b
    long = math.hypot(x1 - x0, y1 - y0) + 0.01
    return cyl(round(r0, 4), round(long, 4), [round((x0 + x1) / 2, 4), round((y0 + y1 - long) / 2, 4), 0], m, lv, top=round(r1, 4), turn=[0, 0, round(-deg(math.atan2(x1 - x0, y1 - y0)), 2)])


def tub(front_high=0.62):
    """A car's body: sides cut away where one steps in, a round back, a bench for two, a bar to hold, a yellow belly with red ribs, black rims, wheels."""
    rim = [(-0.5, 0.86), (-0.38, 0.8), (-0.26, 0.6), (-0.1, 0.52), (0.2, 0.52), (0.34, 0.58), (0.44, front_high), (0.52, front_high - 0.02)]
    flank = [[-0.52, 0.24], [0.52, 0.24], *[[a, b] for a, b in rim[::-1]], [-0.53, 0.8]]
    low = [[-0.5, 0.06], [0.5, 0.06], [0.53, 0.12], [0.53, 0.25], [-0.53, 0.25], [-0.53, 0.12]]
    return [across(flank, 0.07, [0, 0, f"{side} * 0.43"], "scales", MID, count=2, round=0.02), across(low, 0.94, [0, 0, 0], "belly", MID, round=0.03), *[box(0.035, 0.2, 0.965, [x, 0.05, 0], "rib", NEAR, round=0.006) for x in (-0.36, -0.18, 0.0, 0.18, 0.36)], across([[0.4, 0.24], [0.53, 0.24], [0.54, front_high - 0.04], [0.48, front_high], [0.4, front_high - 0.05]], 0.84, [0, 0, 0], "scales", MID, round=0.02),
            across([[-0.54, 0.24], [-0.44, 0.24], [-0.4, 0.6], [-0.44, 0.84], [-0.5, 0.88], [-0.55, 0.82]], 0.84, [0, 0, 0], "cowl", MID, round=0.03), across([[-0.44, 0.24], [0.06, 0.24], [0.08, 0.38], [-0.24, 0.4], [-0.32, 0.72], [-0.4, 0.74]], 0.78, [0, 0, 0], "pad", MID, round=0.03),
            *[rod(0.018, [[a, b + 0.01, 0] for a, b in rim], [0, 0, s * 0.43], "iron", NEAR, sides_=3) for s in (1, -1)], rod(0.018, [[0.42, front_high - 0.05, -0.28], [0.3, front_high + 0.13, -0.26], [0.3, front_high + 0.13, 0.26], [0.42, front_high - 0.05, 0.28]], [0, 0, 0], "iron", NEAR), box(1.0, 1.0, 0.9, [0, 0.05, 0], "scales", FAR, hide="bottom", taper=0.86),
            box(0.9, 0.06, 0.5, [0, 0.0, 0], "iron", MID), across(ngon(0.07, 8), 0.07, ["(i % 2 == 0 ? -1 : 1) * 0.32", 0.12 - RIDE, "(i < 2 ? -1 : 1) * 0.36"], "iron", NEAR, count=4), box(0.1, 0.21, 0.03, ["(i % 2 == 0 ? -1 : 1) * 0.32", 0.05 - RIDE, "(i < 2 ? -1 : 1) * 0.44"], "iron", NEAR, count=4)]


def head():
    """The head car: the same tub, a chest and neck of lengths that follow a curve, yellow plates down the front, and the head."""
    out = tub(0.6)
    fore = lambda q: (round(SPINE[q][0] + 0.27 * SPINE[q][2] * co(LOOK[q]), 4), round(SPINE[q][1] + 0.27 * SPINE[q][2] * si(LOOK[q]), 4))  # where its yellow plate has its middle
    out += [frustum(a, b, "scales", MID) for a, b in zip(SPINE, SPINE[1:])] + [ball(r, [x, y, 0], "scales", NEAR) for x, y, r in SPINE]
    out += [ball(round(r * 0.83, 4), [*fore(q), 0], "belly", MID if q % 3 == 1 else NEAR) for q, (_, _, r) in enumerate(SPINE)]
    out += [frustum((*fore(q), a[2] * 0.82), (*fore(q + 1), b[2] * 0.82), "belly", NEAR) for q, (a, b) in enumerate(zip(SPINE, SPINE[1:]))]
    for q in range(len(SPINE) - 1):  # a red groove between two plates
        (x0, y0), (x1, y1), r = fore(q), fore(q + 1), (SPINE[q][2] + SPINE[q + 1][2]) / 2 * 0.835
        lean = deg(math.atan2(x1 - x0, y1 - y0))
        out.append(cyl(round(r, 4), 0.022, [round((x0 + x1) / 2, 4), round((y0 + y1) / 2 - 0.011, 4), 0], "rib", NEAR, turn=[0, 0, round(-lean, 2)]))
    out += [across([[*stand(x, y)] for x, y in ([-0.2, 0.62], [0.1, 0.5], [0.44, 0.62], [0.4, 0.98], [0.2, 1.3], [0.3, 1.7], [0.95, 1.7], [0.95, 1.45], [0.6, 1.4], [0.9, 0.9], [1.12, 0.5], [1.0, 0.1], [0.3, 0.05])][::-1], 0.6, [0, 0, 0], "scales", FAR)]
    # spines down the nape
    nape = [(0.41, 0.95), (0.26, 1.1), (0.17, 1.27), (0.15, 1.46), (0.2, 1.64), (0.29, 1.8), (0.42, 1.92)]
    for (x, y), lean in zip([stand(x, y) for x, y in nape], (48, 38, 18, -4, -20, -34, -50)):
        out.append(across([[round(a * co(lean) - b * si(lean), 3), round(a * si(lean) + b * co(lean), 3)] for a, b in ((0.0, -0.09), (0.0, 0.09), (-0.17, 0.1))], 0.05, [x, y, 0], "spine", MID, round=0.012))
    hx, hy = stand(0.5, 1.71)
    H = lambda pts, wide, m, lv=NEAR, z=0, **k: across(pts, wide, [hx, hy, z], m, lv, **k)
    first = len(out)
    lay = lambda x, y, lean, pts, m, lv=MID: lathe([[r, u] for u, r in pts], [round(hx + x, 3), round(hy + y, 3), 0], m, lv, turn=[0, 0, lean - 90])
    out += [lay(-0.2, 0.0, 6, [(0, 0), (0.05, 0.13), (0.16, 0.215), (0.3, 0.225), (0.42, 0.18), (0.52, 0.15), (0.68, 0.155), (0.8, 0.15), (0.87, 0.1), (0.9, 0)], "face"), lay(-0.06, -0.13, -8, [(0, 0), (0.05, 0.12), (0.2, 0.15), (0.45, 0.125), (0.62, 0.12), (0.7, 0.07), (0.72, 0)], "face", NEAR), H([[0.1, -0.13], [0.5, -0.155], [0.62, -0.1], [0.5, -0.07], [0.1, -0.03]], 0.24, "rib")]
    for s in (1, -1):
        out += [ball(0.075, [hx + 0.16, hy + 0.16, s * 0.135], "white_", MID), ball(0.036, [hx + 0.215, hy + 0.165, s * 0.165], "eye", NEAR), H([[0.0, 0.2], [0.1, 0.27], [0.24, 0.23], [0.3, 0.17], [0.2, 0.2], [0.08, 0.2]][::-1], 0.1, "stalk", z=s * 0.13, round=0.02), ball(0.055, [hx + 0.62, hy + 0.16, s * 0.075], "face"), ball(0.02, [hx + 0.67, hy + 0.175, s * 0.09], "eye"),
                H([[-0.02, 0.2], [0.07, 0.22], [-0.02, 0.32], [-0.17, 0.42], [-0.1, 0.3]], 0.05, "spine", MID, z=s * 0.12, round=0.015), *[H([[x - 0.03, -0.06], [x, -0.17], [x + 0.03, -0.06]], 0.03, "white_", z=s * 0.135) for x in (0.32, 0.42, 0.56)],
                # mane: long locks that sweep back from the cheeks, and a beard
                *[H([[0.06, b], [-0.1, b + 0.06], [-0.28, b + 0.05 - 0.1 * q], [-0.42, b - 0.06 - 0.16 * q], [-0.26, b - 0.07 - 0.08 * q], [-0.08, b - 0.08]], 0.05, "mane", MID if q in (0, 2) else NEAR, z=s * (0.21 - 0.012 * q), round=0.015) for q, b in enumerate((0.16, 0.07, -0.03, -0.12))]]
    out += [H([[-0.02, 0.18], [0.02, 0.26], [-0.1, 0.32], [-0.3, 0.26], [-0.44, 0.08], [-0.3, 0.1], [-0.2, 0.12]], 0.3, "mane", MID, round=0.03), H([[0.06, -0.2], [0.34, -0.23], [0.42, -0.2], [0.36, -0.33], [0.4, -0.43], [0.28, -0.36], [0.24, -0.45], [0.16, -0.35], [0.1, -0.38]][::-1], 0.12, "mane", MID, round=0.02)]
    nod, neck = -13, out[:first]
    for p in out[first:]:  # the whole head bows a little, so that it looks ahead when the train climbs
        dx, dy = p["at"][0] - hx, p["at"][1] - hy
        p["at"] = [dx * co(nod) - dy * si(nod), dx * si(nod) + dy * co(nod), p["at"][2]]
        if p["shape"] != "ball":
            p["turn"] = [0, 0, p.get("turn", [0, 0, 0])[2] + nod]
    return neck + spun(out[first:], hx, hy, 0, size=0.86)


def tail():
    """What the last car carries: a tail that narrows, rises and curls, with a blade at its tip."""
    line_ = [(-0.45, 0.34, 0.36), (-0.75, 0.38, 0.29), (-1.0, 0.48, 0.22), (-1.18, 0.66, 0.165), (-1.26, 0.88, 0.125), (-1.22, 1.08, 0.095), (-1.1, 1.22, 0.07), (-0.95, 1.26, 0.045)]
    blade = [[-0.98, 1.24], [-0.82, 1.12], [-0.62, 1.26], [-0.8, 1.42], [-0.94, 1.32]]
    return [*[frustum(a, b, "scales", ALL if q % 2 == 0 else MID) for q, (a, b) in enumerate(zip(line_, line_[1:]))], across(blade, 0.05, [0, 0, 0], "mane", MID, round=0.015), *[across([[x + 0.07, y - 0.02], [x - 0.02, y + 0.12], [x - 0.09, y - 0.01]], 0.04, [0, 0, 0], "spine", NEAR) for x, y in ((-0.68, 0.68), (-0.88, 0.66))]]


def train():
    """All of it at rest in the station. Number 0 of what moves is the head car."""
    out = []
    for parts, one in ((head(), "0"), (tub(), "c"), (tail(), "t")):
        for p in parts:
            q, m, own = dict(p), p.get("count", 1), {l["id"]: l["is"] for l in p.get("let", [])}
            q["moves"] = "train"
            back = "x0" if one == "0" else f"x0 - {LEAD - PITCH:.2f} - {PITCH} * floor(k_)"
            q["at"] = [plus(back, str(p["at"][0]).replace("i ", "j_ ")), plus(f"y0 + {RIDE}", p["at"][1]), plus("zs", str(p["at"][2]).replace("i ", "j_ "))]
            if (one, m) != ("0", 1):  # the parts belong to the cars by turns: a part of number k is a share of all of them
                q["let"] = lets(k_=f"i / {m}" if m != 1 else "i", j_=f"i % {m}", **own)
                q["count"], q["when"] = f"nt * {m}", {"0": "k_ < 1", "c": "k_ >= 1", "t": "i == nt - 1"}[one]
            out.append(q)
    return out


# ------------------------------------------------------------------ the station
def castle():
    """The front: a wall of pink stones over one wide flat arch, corner towers of blue ones, three cones on either side, a board shaped like a dragon, shields."""
    X = lambda dx: plus("xm", dx)
    half, foot = "(cw / 2)", "dk"
    W = lambda k, more=0.0: f"{k} * {half} + {more}"
    arch = [["0 - ow", 0], ["ow", 0], ["ow", "ah - 0.8"], ["ow - 0.12", "ah - 0.42"], ["ow - 0.4", "ah - 0.14"], ["ow - 0.85", "ah"], ["0.85 - ow", "ah"], ["0.4 - ow", "ah - 0.14"], ["0.12 - ow", "ah - 0.42"], ["0 - ow", "ah - 0.8"]]
    tops = [(1.0, 0), (1.0, 1), (0.93, 1), (0.93, 0), (0.86, 0), (0.86, 1), (0.79, 1), (0.79, 0), (0.72, 0), (0.72, 1), (0.65, 1), (0.65, 0), (0.58, 0), (0.58, 1), (0.52, 1), (0.52, -1)]
    crest = [[W(a), f"wh + {round(0.13 * b + 0.05, 3)}" if b >= 0 else "wh - 0.42"] for a, b in tops]
    wall = [["0 - cw / 2", 0], ["0 - ow", 0], ["0 - ow", "ah - 0.8"], ["0.12 - ow", "ah - 0.42"], ["0.4 - ow", "ah - 0.14"], ["0.85 - ow", "ah"], ["ow - 0.85", "ah"], ["ow - 0.4", "ah - 0.14"], ["ow - 0.12", "ah - 0.42"], ["ow", "ah - 0.8"], ["ow", 0], ["cw / 2", 0]]
    out = [prism(0.26, [*wall, *crest, *[[f"0 - {a}" if not a.startswith("0 -") else a, b] for a, b in crest[::-1]]], [X(0), foot, "zc"], "castle", ALL)]
    # stones round the arch, a cornice of brackets, a string course
    out += [box(0.3, 0.3, 0.06, [X(f"{side.replace('i', '(i % 2)')} * (ow + 0.15)"), "dk + 0.02 + 0.33 * floor(i / 2)", "zc + 0.14"], "castle", NEAR, count="2 * floor((ah - 0.8) / 0.33)", round=0.006),
            box("cw + 0.1", 0.1, 0.4, [X(0), "dk + wh - 0.5", "zc"], "tower", MID, round=0.01), box(0.12, 0.16, 0.16, [X("(i + 0.5 - nk / 2) * cw / nk"), "dk + wh - 0.66", "zc + 0.18"], "stone_", NEAR, count="nk")]
    # round towers of blue stones at the corners and beside the board, each with teeth
    out += [cyl("cw * 0.034", "1.0", [X("(i < 2 ? -1 : 1) * cw * (i % 2 == 0 ? 0.475 : 0.268)"), "dk + wh - 0.38", "zc + 0.02"], "tower", ALL, count=4), cyl("cw * 0.038", 0.12, [X("(i < 2 ? -1 : 1) * cw * (i % 2 == 0 ? 0.475 : 0.268)"), "dk + wh + 0.57", "zc + 0.02"], "tower", MID, count=4), box(0.1, 0.13, 0.1, [X("(k < 2 ? -1 : 1) * cw * (k % 2 == 0 ? 0.475 : 0.268) + cw * 0.031 * sin(i * 60)"), "dk + wh + 0.68", "zc + 0.02 + cw * 0.031 * cos(i * 60)"], "tower", NEAR, count=24, let=dict(k="floor(i / 6)"), turn=[0, "i * 60", 0])]
    out += [box("cw * 0.046", 0.98, 0.3, [X("(floor(i / 3) == 0 ? -1 : 1) * cw * 0.37 + (i % 3 - 1) * cw * 0.055"), "dk + wh - 0.02", "zc"], "castle", FAR, count=6, hide="top bottom"), box("cw * 0.33", 0.6, 0.06, [X(0), "i == 0 ? dk + wh - 0.13 : dk + ah + 0.21", "zc + 0.33"], "cone_a", FAR, count=2, hide="back")]
    # three cones on either side, the middle one taller
    cx, tall = "(k == 0 ? -1 : 1) * cw * 0.37 + (j - 1) * cw * 0.055", "(j == 1 ? 1 : 0)"
    three = dict(count=6, let=dict(k="floor(i / 3)", j="i % 3"))
    out += [cyl("cw * 0.023", "0.62 + 0.36 * t_", [X(cx), "dk + wh - 0.02", "zc + 0.06"], "castle", MID, count=6, let=dict(k="floor(i / 3)", j="i % 3", t_=tall)), cyl("cw * 0.028", "(h - dk - wh - 0.58 - 0.36 * t_) * (0.6 + 0.4 * t_)", [X(cx), "dk + wh + 0.58 + 0.36 * t_", "zc + 0.06"], ["cone_b", "cone_a", "cone_b"], ALL, top=0.012, count=6, let=dict(k="floor(i / 3)", j="i % 3", t_=tall), pick="i % 3")]
    # shields under the cones and along the arch
    shield = [[0, -0.34], [0.2, -0.16], [0.27, 0.08], [0.27, 0.3], [0, 0.24], [-0.27, 0.3], [-0.27, 0.08], [-0.2, -0.16]]
    out += [prism(0.06, [[round(a * k, 3), round(b * k, 3)] for a, b in shield], [X(f"{side} * cw * 0.37"), "dk + wh - 0.08", f"zc + {0.2 + 0.03 * q}"], m, MID if q == 0 else NEAR, count=2) for q, (k, m) in enumerate(((1.35, "gold"), (1.12, "cone_a"), (0.6, "gold")))]
    out += [prism(0.05, [[round(a * k, 3), round(b * k, 3)] for a, b in shield], [X("(i + 0.5 - nh / 2) * 2 * (ow - 1.45) / nh"), "dk + ah + 0.02", f"zc + {0.19 + 0.03 * q}"], m, MID if q == 0 else NEAR, count="nh", pick="i") for q, (k, m) in enumerate(((0.8, ["gold", "stone_"]), (0.58, ["cone_a", "tower", "stalk"])))]
    # lamps: along the string course, up the jambs
    out += [strip("floor(cw / 0.12 - 1) * 0.12", 0.12, [X(0), "dk + wh - 0.51", "zc + 0.21"], "bulbs_warm", MID), strip(0.12, "floor((ah - 0.9) / 0.12) * 0.12", [X(f"{side} * (cw / 2 - 0.12)"), "dk + 0.2", "zc + 0.14"], "bulbs_red", MID, count=2)]
    # knights at the jambs: turned bodies of gilt armour, a helmet with a slit, a shield before them
    knight = [box(0.72, 0.12, 0.6, [0, 0, 0], "stone_", MID), lathe([[0.0, 0.9], [0.27, 0.92], [0.25, 1.04], [0.2, 1.16], [0.28, 1.4], [0.29, 1.62], [0.2, 1.76], [0.12, 1.8], [0.12, 1.84]], [0, 0.12, 0], "gold", MID), lathe([[0.12, 1.82], [0.18, 1.88], [0.19, 2.06], [0.13, 2.22], [0.03, 2.32], [0, 2.32]], [0, 0.12, 0], "gold", NEAR), box(0.24, 0.035, 0.04, [0, 2.12, 0.17], "iron", NEAR), prism(0.05, [[-0.03, -0.1], [0.03, -0.1], [0.03, 0.12], [0, 0.2], [-0.03, 0.12]], [0, 2.02, 0.18], "gold", NEAR)]
    for s in (1, -1):
        knight += [lathe([[0.0, 0.0], [0.12, 0.0], [0.1, 0.1], [0.085, 0.42], [0.11, 0.5], [0.1, 0.56], [0.14, 0.95], [0, 0.97]], [s * 0.14, 0.12, 0], "gold", NEAR), box(0.16, 0.08, 0.3, [s * 0.14, 0.12, 0.08], "gold", NEAR, round=0.02), prism(0.24, ngon(0.13, 10), [s * 0.31, 1.72, 0], "gold", NEAR, round=0.05), cyl(0.075, 0.42, [s * 0.36, 1.28, 0], "gold", NEAR, top=0.09), cyl(0.06, 0.4, [s * 0.3, 0.98, 0.13], "gold", NEAR, turn=[-38, 0, 0], top=0.075), box(0.14, 0.14, 0.15, [s * 0.27, 0.97, 0.27], "gold", NEAR, round=0.03)]
    knight += [prism(0.05, [[round(a * k, 3), round(b * k, 3)] for a, b in shield], [0, 0.76, 0.36 + 0.03 * q], m, MID if q == 0 else NEAR) for q, (k, m) in enumerate(((1.35, "gold"), (1.15, "cone_a"), (0.6, "gold")))]
    out += spun(knight, "kx", "dk", "zc + 0.38", size=0.7, count=2, let=lets(kx=X(f"{side} * (ow + cw / 2) / 2")))
    return out


DOTS = {"D": (3, [(0, 0, 0, 4), (1, 4, 1, 4), (1, 0, 1, 0), (2, 1, 2, 3)]), "R": (3, [(0, 0, 0, 4), (1, 4, 1, 4), (2, 3, 2, 3), (1, 2, 1, 2), (2, 0, 2, 1)]), "A": (3, [(0, 0, 0, 3), (1, 4, 1, 4), (2, 0, 2, 3), (1, 2, 1, 2)]), "G": (3, [(0, 0, 0, 4), (1, 4, 2, 4), (1, 0, 2, 0), (2, 1, 2, 2)]), "O": (3, [(0, 0, 0, 4), (1, 4, 1, 4), (1, 0, 1, 0), (2, 0, 2, 4)]), "N": (5, [(0, 0, 0, 4), (1, 3, 1, 3), (2, 2, 2, 2), (3, 1, 3, 1), (4, 0, 4, 4)]), "C": (3, [(0, 0, 0, 4), (1, 4, 2, 4), (1, 0, 2, 0)]), "S": (3, [(0, 2, 0, 4), (1, 4, 2, 4), (1, 2, 2, 2), (2, 0, 2, 1), (0, 0, 1, 0)]), "T": (3, [(0, 4, 2, 4), (1, 0, 1, 3)]), "E": (3, [(0, 0, 0, 4), (1, 4, 2, 4), (1, 2, 1, 2), (1, 0, 2, 0)])}  # letters of bulbs: columns, and strokes from dot to dot


def board():
    """The name: DRAGON on a long dragon with its head up and its tail curled, COASTER on the stones below it, both in bulbs."""
    body = [[-1.62, 0.12], [-1.2, -0.16], [-0.5, -0.27], [0.4, -0.27], [1.1, -0.18], [1.52, 0.06], [1.64, 0.42], [1.58, 0.78], [1.52, 1.02], [1.66, 1.08], [1.98, 1.1], [2.04, 1.2], [1.96, 1.32], [1.74, 1.38], [1.58, 1.5], [1.4, 1.46], [1.26, 1.24], [1.24, 0.9], [1.2, 0.68], [1.0, 0.56], [-1.2, 0.56], [-1.42, 0.66], [-1.42, 0.92], [-1.62, 1.08], [-1.86, 1.04], [-1.94, 0.86], [-1.78, 0.9], [-1.64, 0.86], [-1.72, 0.6]]
    y, z = "dk + wh - 0.1", "zc + 0.24"
    size = "cw / 8.2"
    lift = lambda a, b: round(b + 0.38 * max(b - 0.6, 0), 3) if a > 0.9 else b  # the neck of the painted one is long
    grown = lambda pts: [[f"{a} * {size}", f"{lift(a, b)} * {size}"] for a, b in pts]
    fin = lambda x, y_, r: [[round(x - 0.11, 3), y_], [round(x + 0.11, 3), y_], [round(x - r, 3), round(y_ + 0.2, 3)]]
    out = [prism(0.12, grown(body), ["xm", y, z], "scales", ALL), prism(0.05, grown([[-1.55, 0.08], [-1.2, -0.15], [-0.5, -0.255], [0.4, -0.255], [1.1, -0.165], [1.5, 0.07], [1.6, 0.42], [1.55, 0.76], [1.4, 0.44], [1.28, 0.16], [0.95, 0.0], [0.3, -0.08], [-0.5, -0.08], [-1.15, 0.02]]), ["xm", y, f"{z} + 0.075"], "belly", MID), prism(0.05, grown([[1.44, 1.42], [1.24, 1.42], [1.02, 1.24], [1.06, 1.12], [0.98, 0.98], [1.12, 0.9], [1.08, 0.74], [1.3, 0.9], [1.4, 1.16]]), ["xm", y, f"{z} + 0.075"], "mane", MID), *[prism(0.05, grown(fin(x, 0.55, 0.05)), ["xm", y, z], "spine", NEAR) for x in (-1.0, -0.6, -0.2, 0.2, 0.6, 1.0)], prism(0.04, ngon(0.07, 8), [f"xm + 1.62 * {size}", f"{y} + 1.54 * {size}", f"{z} + 0.075"], "white_", NEAR), prism(0.05, ngon(0.035, 6), [f"xm + 1.64 * {size}", f"{y} + 1.54 * {size}", f"{z} + 0.08"], "eye", NEAR)]
    for text, up in (("DRAGON", f"{y} - 0.13"), ("COASTER", "dk + ah + 0.21")):
        x = -(sum(DOTS[c][0] for c in text) + 0.55 * (len(text) - 1)) * 0.06 + 0.06
        for c in text:
            for x0, y0, x1, y1 in DOTS[c][1]:
                w, hi, mid = (x1 - x0 + 1) * 0.12, (y1 - y0 + 1) * 0.12, round(x + (x0 + x1) * 0.06, 4)
                out += [box(round(w + 0.07, 3), round(hi + 0.07, 3), 0.05, [f"xm + {mid}", f"{up} + {round(y0 * 0.12 - 0.035, 4)}", f"{z} + 0.13"], "cone_a", MID, hide="back"), strip(round(w, 3), round(hi, 3), [f"xm + {mid}", f"{up} + {round(y0 * 0.12, 4)}", f"{z} + 0.16"], "bulbs_white", MID)]
            x += (DOTS[c][0] + 0.55) * 0.12
    return out


def station():
    """The deck behind the front, a canopy over it and the train, a picket rail in the arch with a way in and a way out, steps, the operator's desk."""
    X = lambda dx: plus("xm", dx)
    deep, mid = "(zc - zs - 0.7)", "((zc + zs + 0.7) / 2)"
    out = [box("cw", 0.08, deep, [X(0), "dk - 0.08", mid], "plate", ALL), box("cw", "dk - 0.08", 0.05, [X(0), 0, "zc + 0.1"], "skirt", ALL, hide="top bottom"), box(0.05, "dk - 0.08", deep, [X(f"{side} * (cw / 2 - 0.03)"), 0, mid], "skirt", MID, count=2), box("cw", 0.03, 0.08, [X(0), "dk", "zs + 0.74"], "yellow", MID),
           # a frill along the top of the skirt, and painted diamonds
           prism(0.03, [["0 - fr / 2", 0], [0, -0.16], ["fr / 2", 0], ["fr / 2", 0.09], ["0 - fr / 2", 0.09]], [X("(i + 0.5 - nr) * fr"), "dk - 0.1", "zc + 0.14"], "yellow", MID, count="2 * nr"), prism(0.02, [[0, -0.2], [0.17, 0], [0, 0.2], [-0.17, 0]], [X("(i + 1 - nr) * fr"), "dk * 0.38", "zc + 0.135"], ["bell_a", "yellow", "cone_a"], NEAR, count="2 * nr - 1", pick="i")]
    # the trailer the station stands on: beam, wheels, jacks
    out += [box("cw - 0.4", 0.24, 0.9, [X(0), "y0 - 0.36", "zs"], "bell_a", MID), across(ngon(0.27, 14), 0.16, [X("cw * 0.3 + (i % 2) * 0.62"), 0.27, "zs + (i < 2 ? -1 : 1) * 0.36"], "rubber", NEAR, count=4), box(0.1, "y0 - 0.36", 0.1, [X("(i % 2 == 0 ? -1 : 1) * cw * 0.45"), 0.02, "zs + (i < 2 ? -1 : 1) * 0.36"], "metal", NEAR, count=4), box(0.3, 0.03, 0.3, [X("(i % 2 == 0 ? -1 : 1) * cw * 0.45"), 0, "zs + (i < 2 ? -1 : 1) * 0.36"], "metal", NEAR, count=4)]
    # canopy: a roof of sheet on a white frame, a scalloped edge behind, posts behind the train
    roof, back = "dk + ah + 0.5", "(zs - 1.15)"
    out += [box("cw - 0.1", 0.07, "zc - zs + 1.4", [X(0), roof, "(zc + zs - 1.4) / 2"], "stone_", ALL, turn=[2.5, 0, 0]), box("cw - 0.1", 0.12, 0.08, [X(0), f"{roof} - 0.16", back], "frame", MID), box(0.1, f"{roof} - 0.1", 0.1, [X("(i / 3 - 0.5) * (cw - 0.4)"), 0, back], "frame", MID, count=4), prism(0.03, [["0 - fr / 2", 0], [0, -0.2], ["fr / 2", 0], ["fr / 2", 0.1], ["0 - fr / 2", 0.1]], [X("(i + 0.5 - nr) * fr"), f"{roof} - 0.12", "zs - 1.36"], ["bell_a", "yellow"], MID, count="2 * nr", pick="i"), box(0.07, 0.07, "zc - zs + 1.1", [X("(i / 3 - 0.5) * (cw - 0.4)"), f"{roof} - 0.1", "(zc + zs - 1.2) / 2"], "frame", NEAR, count=4),
            strip("floor((cw - 0.6) / 0.12) * 0.12", 0.12, [X(0), f"{roof} - 0.2", "zc - 0.2"], "bulbs_warm", NEAR)]
    # picket rail between the openings
    for a, b in (("1.35 - ow", "ow - 1.35"),):
        out += [rod(0.026, [[a, 1.12, 0], [b, 1.12, 0]], [X(0), "dk", "zc"], "frame", MID), rod(0.022, [[a, 0.14, 0], [b, 0.14, 0]], [X(0), "dk", "zc"], "frame", NEAR), box(0.03, 1.2, 0.03, [X("(i + 0.5 - np / 2) * 2 * (ow - 1.35) / np"), "dk + 0.08", "zc"], "frame", NEAR, count="np", hide="bottom"), box(0.06, 0.1, 0.06, [X("(i + 0.5 - np / 2) * 2 * (ow - 1.35) / np"), "dk + 1.27", "zc"], "gold", NEAR, count="np", taper=0.1, turn=[180, 0, 0]), box("2 * (ow - 1.35)", 0.5, 0.02, [X(0), "dk + 0.35", "zc"], "frame", FAR)]
    out += [box(0.08, 1.3, 0.08, [X("(i % 2 == 0 ? -1 : 1) * (ow - (i < 2 ? 0.06 : 1.33))"), "dk", "zc"], "frame", MID, count=4)]
    # steps with their rails, a board over each
    T, sx_ = 0.28, X(f"{side} * (ow - 0.7)")
    out += [box(1.16, 0.05, T + 0.02, [X("(i < 4 ? -1 : 1) * (ow - 0.7)"), "dk * (1 - (i % 4 + 1) / 5) - 0.05", f"zc + 0.15 + {T} * (i % 4 + 0.5)"], "plate", MID, count=8, faces=dict(front="yellow")), across([[0, -0.3], [T * 4 - 0.1, "0 - dk"], [T * 4 + 0.08, "0 - dk"], [T * 4 + 0.08, "0.02 - dk * 0.8"], [0, 0.0]], 0.05, [X("(i < 2 ? -1 : 1) * (ow - 0.7) + (i % 2 == 0 ? -0.6 : 0.6)"), "dk", "zc + 0.14"], "frame", MID, count=4, turn=[0, -90, 0]),
            rod(0.022, [[0, 0.95, 0], [0, "0.95 - dk * 0.8", T * 4], [0, "0.02 - dk", T * 4 + 0.05]], [X("(i < 2 ? -1 : 1) * (ow - 0.7) + (i % 2 == 0 ? -0.6 : 0.6)"), "dk", "zc + 0.1"], "frame", MID, count=4)]
    for text, s, m in (("ENTER", 1, "stalk"), ("EXIT", -1, "cone_a")):
        out += [box(1.24, 0.36, 0.06, [X(f"{s} * (ow - 0.7)"), "dk + ah - 0.4", "zc + 0.2"], m, MID, round=0.01), *painted(text, 0.2, X(f"{s} * (ow - 0.7)"), "dk + ah - 0.32", "zc + 0.235", "white_")]
    out += [{**p, "moves": "gate"} for p in (box(1.1, 0.62, 0.025, [sx_, "dk + 0.22", "zc"], "skirt", MID, count=2), rod(0.02, [[-0.55, 0.1, 0], [0.55, 0.1, 0], [0.55, 0.95, 0], [-0.55, 0.95, 0], [-0.55, 0.1, 0]], [sx_, "dk", "zc"], "frame", MID, count=2))]
    # the operator's desk at the right end of the deck, under a small roof of its own
    ox, oz = X("cw / 2 - 0.5"), f"{mid} - 0.1"
    out += [box(0.8, 0.95, 0.5, [ox, "dk", oz], "castle", MID, round=0.02), box(0.86, 0.05, 0.56, [ox, "dk + 0.95", oz], "gold", NEAR, round=0.01), box(0.6, 0.08, 0.34, [ox, "dk + 1.0", oz], "iron", NEAR, taper=0.85), box(0.05, 0.03, 0.05, [plus(ox, "0.14 * i - 0.21"), "dk + 1.075", oz], ["signal_green", "signal_amber", "signal_red", "neon_blue"], NEAR, count=4, pick="i")]
    return out, dict(id="gate", name=two("Portões", "Gates"), kind="hinge", each=2, axis=[0, 1, 0], at=[X(f"{side} * (ow - 0.14)"), 0, "zc"], open=f"{side} * 85", seconds=1.3)


def yard():
    """The ticket booth, a small round tower with a cone; crowd barriers round everything the train passes."""
    x, z = "xm - cw / 2 - 1.5", "zc - 0.3"
    at_ = lambda dx, dy, dz: [plus(x, dx), dy, plus(z, dz)]
    out = [cyl(0.95, 1.05, at_(0, 0, 0), "tower", ALL), cyl(1.02, 0.09, at_(0, 1.05, 0), "stone_", MID, round=0.01), cyl(0.95, 0.34, at_(0, 2.15, 0), "castle", ALL), cyl(0.88, 1.02, at_(0, 1.14, 0), "glass_smoke", FAR), cyl(1.16, "h * 0.3", at_(0, 2.47, 0), "cone_a", ALL, top=0.02), lathe([[1.16, 0], [1.2, 0.06], [1.12, 0.1]], at_(0, 2.44, 0), "gold", NEAR), ball(0.09, at_(0, "2.5 + h * 0.3", 0), "gold", NEAR), *[box(0.1, 1.02, 0.1, at_(round(0.88 * si(a), 3), 1.14, round(0.88 * co(a), 3)), "stone_", MID, turn=[0, a, 0]) for a in range(30, 390, 60)],
           *[box(0.86, 1.0, 0.012, at_(round(0.79 * si(a), 3), 1.15, round(0.79 * co(a), 3)), "glass", MID, turn=[0, a, 0]) for a in (0, 60, 300)], box(0.9, 0.05, 0.3, at_(0, 1.1, 0.95), "stone_", NEAR, round=0.01), box(1.3, 0.34, 0.06, at_(0, 2.05, 0.99), "skirt", MID, round=0.01), *painted("TICKETS", 0.18, plus(x, 0), 2.13, plus(z, 1.025), "white_"), strip(1.2, 0.12, at_(0, 2.52, 1.13), "bulbs_warm", NEAR)]
    bars = 9
    for name, many, wide, px, pz, yaw in (("ends", "2 * nz", "(d - 0.2) / nz - 0.06", f"(i < nz ? -1 : 1) * (w / 2 - 0.1)", "(i % nz + 0.5) * (d - 0.2) / nz - d / 2 + 0.1", "i < nz ? 90 : -90"), ("back", "nx", "(w - 0.2) / nx - 0.06", "(i + 0.5) * (w - 0.2) / nx - w / 2 + 0.1", "0.1 - d / 2", 0), ("right", "2", "(w / 2 - 0.1 - xm - cw / 2) / 2 - 0.06", "xm + cw / 2 + (i + 0.5) * (w / 2 - 0.1 - xm - cw / 2) / 2", "zc", 0)):
        k = dict(count=many, turn=[0, yaw, 0], let=dict(wd=wide, px=px, pz=pz))
        out += [rod(0.021, [["0 - wd / 2", 0.02, 0.28], ["0 - wd / 2", 0.02, 0], ["0 - wd / 2", 1.0, 0], ["0.1 - wd / 2", 1.1, 0], ["wd / 2 - 0.1", 1.1, 0], ["wd / 2", 1.0, 0], ["wd / 2", 0.16, 0], ["0 - wd / 2", 0.16, 0]], ["px", 0, "pz"], "galvanised", MID, sides_=3, **k), rod(0.009, [[f"wd * {((q // 2) + 1) / (bars + 1) - 0.5:.4f}", 0.16 if q % 4 in (0, 3) else 1.09, 0] for q in range(2 * bars)], ["px", 0, "pz"], "galvanised", NEAR, sides_=3, **k), box("wd", 0.04, 0.03, ["px", 1.07, "pz"], "galvanised", FAR, **k)]
    return out


# ------------------------------------------------------------------ the whole
FIXED = dict(iron="iron_black", motor="machine_green", planks="pine", stalk="enamel_green", pad="leather_black", belly="enamel_yellow", rib="enamel_red", mane="enamel_orange", spine="enamel_cream", white_="ivory", eye="lacquer_black", face="flank_", gold="sign_gold", stone_="enamel_cream", plate="galvanised", frame="painted_white", bell_a="enamel_pink", bell_b="enamel_turquoise", trim="enamel_yellow", cone_b="enamel_yellow", yellow="enamel_yellow")
SUMS = dict(dk="1.0", y0="0.8", rise="top_ - y0", zc="d / 2 - 1.45", zs="zc - 2.4", r="min((zs + d / 2 - 1.35) / 2, (w - 16.2) / 2)", zm="zs - r", ls="w - 2 * r - 2.5", xl="0 - ls / 2", xr="ls / 2", ramp="clamp(rise * 3, 4, 6.4)", nt=f"min(cars + 1, floor((ls - ramp - 1.5) / {PITCH}))", xm="(xl + xr - ramp) / 2", whole="2 * ls + 6.2832 * r + 0.6 * rise * rise * (1 / ramp + 6.7 / ls)", x0=f"xm + ({LEAD} + {PITCH} * (nt - 2)) / 2 - 0.1",
            cw="clamp(ls - ramp - 1.8, 7.4, 8.8)", ow="cw * 0.42", wh="(h - dk) * 0.645", ah="min(wh - 1.32, 3.5)", nk="round(cw / 0.32)", nh="round(cw / 1.7)", nr="round(cw / 1.1)", fr="cw / (2 * nr)", np="round((ow - 1.35) / 0.075)",
            ne="round(ls / 0.95)", nl="round(ramp / 0.8)", nf="round((ls - ramp) / 1.1)", nb="round(3.1416 * r / 0.95)", ns_="round(ls / 2.1)", nz="round(d / 2.4)", nx="round(w / 2.4)", slow_="1.7", trip="(xr - xm + 3.1416 * r) / slow_ + (whole - (xr - xm) - 3.1416 * r) / 4")


def ride():
    building, opening = station()
    parts = flat_list([track(), train(), castle(), board(), building, yard()])
    swap = lambda m: [swap(q) for q in m] if isinstance(m, list) else swap(FIXED[m]) if m in FIXED else m
    for p in parts:
        p["material"] = swap(p["material"])
        if "faces" in p:
            p["faces"] = {k: swap(m) for k, m in p["faces"].items()}
    way = line()
    start = f"(x0 - (i == 0 ? 0 : {LEAD - PITCH:.2f} + {PITCH} * i) - xm)"  # behind the middle it is below nought: the ring goes round
    path = [["xm", "y0", "zs"], *way[1:], ["xm", "y0", "zs"]]  # it begins in the middle of the train, which so is what climbs and falls
    return recipe("dragon_coaster", "Dragon coaster", "Market sizes: travelling dragon coasters for children stand on 18 x 7 m to about 24 x 12 m, with 2.4 to 4 m of height, one train of 14 to 18 seats in pairs, an oval with a lift by tyres and low hills", ["w", "h", "d"],
        [length("w", "Comprimento", "Length", 24, 22, 32, "x"), length("h", "Altura do castelo", "Height of the castle", 7.4, 7, 8.6, "y"), length("d", "Largura", "Width", 12, 11, 15, "z"), length("top_", "Altura dos trilhos", "Height of the track", 2.4, 2.2, 3), count("cars", "Vagões", "Cars", 6, 4, 10), switch("lit", "Luzes", "Lights", True), stuff("scales", "Escamas", "Scales", "dragon_scales", "paint"), PAINT("flank_", "Cara do dragão", "Dragon's face", "dragon_lime"), PAINT("cowl", "Encosto dos vagões", "Backs of the cars", "enamel_purple"), PAINT("metal", "Trilhos", "Track", "enamel_purple"), stuff("castle", "Pedra do castelo", "Stone of the castle", "castle_pink", "paint masonry"), stuff("tower", "Torres", "Towers", "castle_blue", "paint masonry"), PAINT("cone_a", "Cones e letras", "Cones and letters", "enamel_red"), PAINT("skirt", "Saia da plataforma", "Skirt of the deck", "enamel_turquoise")],
        parts, SUMS, over=0.15, clear=dict(front=2), moving=[dict(id="train", name=two("Dar partida", "Start the train"), kind="track", axis=[0, 0, 1], at=[0, 0, 0], each="nt", start=start, span=0.64, path=path, open="whole", seconds="trip", loop=True, fall=True, slow="slow_", brake="3.5"), opening],
        lights=[dict(at=["xm + (i - 0.5) * cw * 0.5", "dk + ah + 0.1", "(zc + zs) / 2"], count=2, lumens=2600, kelvin=3000, when="lit"), dict(at=["xm + (i - 0.5) * cw * 0.6", "dk + wh * 0.8", "zc + 3.4"], count=2, lumens=3600, kelvin=3200, when="lit"), dict(at=["(i - 1) * ls * 0.42", 3.3, "zs - 2 * r + 1.9"], count=3, lumens=1800, kelvin=3000, when="lit")],
        anchors=[anchor("ride", "sit", [f"x0 - (i < 2 ? 0 : {LEAD - PITCH:.2f} + {PITCH} * floor(i / 2)) - 0.12", "y0 + 0.52", "zs + (i % 2 == 0 ? -1 : 1) * 0.19"], 90, count="2 * nt"), anchor("way_in", "stand", ["xm + ow - 0.7", "dk", "zc - 0.6"], 180), anchor("operator", "hand", ["xm + cw / 2 - 0.5", "dk + 1", "(zc + zs) / 2 + 0.2"], 180)],
        facts=[fact("seats", "Lugares", "Seats", "2 * nt"), fact("line", "Comprimento do percurso", "Length of the ride", "whole", "m"), fact("top", "Altura dos trilhos", "Height of the track", "top_", "m")])


if __name__ == "__main__":
    save(ride())
