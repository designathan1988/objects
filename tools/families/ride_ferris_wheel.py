"""city.rides, the fairground wheel ("roda-gigante"): two rims of straight pieces on spokes that are frames, round tubs under canopies at every spoke, box-girder
legs, a star of lamps. Made from photographs of travelling wheels. Usage: python tools/families/ride_ferris_wheel.py
What turns is drawn once along +x from the hub and turned to its spoke; z counts from the plane between the rims."""
import math

from lib import *
from parts import on
from ride_carousel import kiosk
from ride_chair_swing import R4, bulbs, co, rails, rod, si
from ride_letters import plate

PAINT = lambda id, pt, en, d, when=None: stuff(id, pt, en, d, "paint metal", when)
ZR, ZH = 1.25, 0.8  # the planes of the rims, and of the spokes' roots at the hub
ZL = 1.95  # the planes of the legs
ZO = -1.6  # the wheel stands behind the middle of its ground
FLOOR, BOWL, WALL = -2.35, -2.68, -1.48  # floor of a tub, its foot and its edge, under the shaft it hangs on
FRONT = 6.75  # the fence in front, from the wheel's plane
BACK = -3.35


def placed_(*parts):
    """Everything is drawn from the wheel's plane; the ground's middle lies farther forward."""
    return [{**p, "at": [p["at"][0], p["at"][1], f"{p['at'][2]} + {ZO}" if isinstance(p["at"][2], str) else R4(p["at"][2] + ZO)]} for p in flat_list(list(parts))]


def spoked(*parts, half=False):
    """Once for every spoke, about the hub; `half`: between two spokes."""
    return [{**p, "at": ["0", "yh", p["at"][2]], "turn": [0, 0, f"(i + {0.5 if half else 0}) * 360 / ng - 90"], "count": "ng", "moves": "wheel"} for p in flat_list(list(parts))]


hub = lambda *parts: [{**p, "at": [p["at"][0], "yh" if p["at"][1] == 0 else f"yh + {p['at'][1]}", p["at"][2]], "moves": "wheel"} for p in flat_list(list(parts))]
both = lambda make: [q for way in (1, -1) for q in flat_list([make(way)])]
bar4 = lambda r, path, m="metal", lv=MID, **k: rod(r, path, m, lv=lv, **k)
lamps = lambda a, b, z0, z1, m, way=1, off=0.0, lv=MID: bulbs([[a, off, z0], [b, off, z1]][::way], "right", m, rows=2, lv=lv)
z_at = lambda u: R4(ZH + (ZR - ZH) * u)  # a spoke's plane, u from the hub to the rim

OCT = lambda r: [[R4(r * co(22.5 + 45 * q)), R4(r * si(22.5 + 45 * q))] for q in range(8)]

# ------------------------------------------------------------------ the wheel
bow = lambda r, z, n=3: [[f"{r} * cos({k} * 360 / ng / {n})", f"{r} * sin({k} * 360 / ng / {n})", z] for k in range(n + 1)]  # a stretch of rim from one spoke to the next
WEB = [f"(1.4 + (rg - 4.35) * {R4(q / 7)})" for q in range(8)]  # how far out the ties of a spoke are; the last one leaves room for a tub that hangs inwards
wheel = [
    # spokes: a chord before, a chord behind, ties from one to the other as far as the tubs leave room
    spoked(both(lambda w: bar4(0.055, [["0.5", 0, w * ZH], ["rg", 0, w * ZR]], lv=NEAR)), rod(0.05, [["0.5", 0, ZH], ["rg", 0, ZR]], "metal", lv=FROM_MID, sides=3), rod(0.028, [[r, 0, f"{1 if k % 2 == 0 else -1} * ({ZH} + {R4(ZR - ZH)} * {r} / rg)"] for k, r in enumerate(WEB)], "metal", lv=NEAR, sides=3)),
    # rims: an outer and an inner tube with a lattice between, straight from spoke to spoke, a plate on each joint
    spoked(both(lambda w: [bar4(0.075, bow("rg", w * ZR), lv=NEAR), bar4(0.045, bow("(rg - 0.46)", w * ZR), lv=NEAR), prism(0.13, [["rg - 0.6", -0.09], ["rg - 0.1", -0.2], ["rg + 0.09", -0.12], ["rg + 0.09", 0.12], ["rg - 0.1", 0.2], ["rg - 0.6", 0.09]], [0, 0, w * ZR], "metal", NEAR)]), rod(0.1, [["rg", 0, 0], ["rg * cst", "rg * sst", 0]], "metal", lv=FAR, sides=3), rod(0.09, bow("rg", ZR, 2), "metal", lv=[1, 1], sides=3)),
    spoked(both(lambda w: rod(0.022, [[f"rg * cos({u} * 360 / ng) - {0.46 if k % 2 == 0 else 0}", f"(rg - {0.46 if k % 2 == 0 else 0}) * sin({u} * 360 / ng)", w * ZR] for k, u in enumerate((0.0, 0.17, 0.33, 0.5, 0.67, 0.83, 1.0))], "metal", lv=NEAR, sides=3))),
    # ties half way out, and the crossed cables from there to the rim
    spoked(both(lambda w: [bar4(0.032, [["rg * 0.54", 0, w * z_at(0.54)], ["rg * 0.54 * cst", "rg * 0.54 * sst", w * z_at(0.54)]], lv=MID if w > 0 else NEAR), rod(0.011, [["rg * 0.54", 0, w * z_at(0.54)], ["(rg - 0.46) * cst", "(rg - 0.46) * sst", w * ZR]], "steel", lv=NEAR, sides=3), rod(0.011, [["rg * 0.54 * cst", "rg * 0.54 * sst", w * (z_at(0.54) - 0.03)], ["rg - 0.46", 0, w * (ZR - 0.03)]], "steel", lv=NEAR, sides=3)]))]

ROOT = "1.5"
lights_ = [
    # red two thirds of the way, white beyond, on both faces of the wheel
    *[spoked(both(lambda w: lamps(a, b, f"{w} * ({z0} + 0.06)", f"{w} * ({z1} + 0.06)", m, w, lv=MID if w > 0 else NEAR))) for a, b, z0, z1, m in ((ROOT, "rl", 0.88, "zl_", "bulbs_red"), ("rl", "rg - 0.06", "zl_", ZR, "bulbs_white"))],
    spoked(both(lambda w: [bulbs(bow("(rg + 0.01)", w * (ZR + 0.08))[::w], "right", "bulbs_white", lv=MID if w > 0 else NEAR), bulbs(bow("(rg - 0.46)", w * (ZR + 0.05))[::w], "right", "bulbs_white", lv=NEAR)]))]


spiky = lambda many, r, inner: [[R4((r if q % 2 == 0 else inner) * co(90 + 180 * q / many)), R4((r if q % 2 == 0 else inner) * si(90 + 180 * q / many))] for q in range(2 * many)]


def disc(z, way):
    """The round face of the hub: a ring of blue lamps round stars filled with lamps, one on the other."""
    ring_ = bulbs([[R4(way * 0.92 * co(-q * 12)), R4(0.92 * si(-q * 12)), way * 0.12] for q in range(30)] + [[way * 0.92, 0, way * 0.12]], "left", "bulbs_blue")
    faces = [prism(0.02, spiky(12, 0.85, 0.6), [0, 0, way * 0.09], "paint_ivory", MID), prism(0.02, spiky(10, 0.76, 0.46), [0, 0, way * 0.105], "bulbs_red", ALL, fit=True, when="lit"), prism(0.02, spiky(5, 0.56, 0.28), [0, 0, way * 0.12], "bulbs_warm", MID, fit=True, when="lit"), prism(0.02, OCT(0.2), [0, 0, way * 0.135], "bulbs_white", NEAR, fit=True, when="lit"), prism(0.02, spiky(10, 0.76, 0.46), [0, 0, way * 0.104], "enamel_red", MID, when="!lit")]
    return [{**cyl(1.0, 0.16, [0, "0 - 0.08", z], "pb", ALL, round=0.02), "turn": [90, 0, 0]}, *[{**q, "at": [0, 0, R4(z + q["at"][2])]} for q in [ring_, *faces]]]


axle = [
    hub({**cyl(0.3, 2 * ZL + 0.9, [0, f"0 - {ZL + 0.45}", 0], "steel_brushed", MID), "turn": [90, 0, 0]}, *[{**cyl(0.95, 0.07, [0, "0 - 0.035", w * ZH], "metal", MID), "turn": [90, 0, 0]} for w in (1, -1)], *[{**cyl(0.55, 0.07, [0, "0 - 0.035", w * (ZH - 0.3)], "metal", NEAR), "turn": [90, 0, 0]} for w in (1, -1)]),
    hub(disc(ZL + 0.52, 1), disc(-ZL - 0.52, -1)), spoked(prism(0.05, [[0.45, -0.1], [1.05, -0.055], [1.05, 0.055], [0.45, 0.1]], [0, 0, ZH + 0.06], "metal", NEAR))]

# ------------------------------------------------------------------ the tubs
KA = "(kc * 360 / ng - 90)"
SKINS = ["enamel_red", "enamel_yellow", "enamel_blue", "enamel_green", "enamel_orange"]
SECOND = ["enamel_yellow", "enamel_red", "enamel_yellow", "enamel_orange", "enamel_blue"]


def tub(*parts):
    """A piece of every tub, drawn from the shaft it hangs on; it stays upright."""
    out = []
    for p in flat_list(list(parts)):
        x, y, z = p["at"]
        out.append({**p, "let": lets(kc="i", px=f"rg * cos({KA})", py=f"yh + rg * sin({KA})"), "at": [f"px + {x}" if x != 0 else "px", f"py + {y}" if y != 0 else "py", z], "count": "ng", "moves": "tubs"})
    return out


lying = lambda r, y, tall, m, lv=MID, hole=None, **k: prism(tall, OCT(r), [0, R4(y + tall / 2), 0], m, lv, turn=[-90, 0, 0], holes=[OCT(hole)] if hole else None, **k)
E8 = [[R4(0.93 * co(22.5 + 45 * q)), 0, R4(0.93 * si(22.5 + 45 * q))] for q in range(8)]
rim16 = lambda r: [[R4(r * co(22.5 * q)), R4(r * si(22.5 * q))] for q in range(16)]
valance = lambda m, pick=None: prism(0.06, rim16(1.0), [0, -0.51, 0], m, NEAR, turn=[-90, 0, 0], holes=[rim16(0.945)], pick=pick)
skin = lambda m, pick: [
    lying(0.93, BOWL, 0.55, m, MID, round=0.24, pick=pick), lying(0.93, BOWL, 1.2, m, FAR, pick=pick), lying(0.95, -2.43, 0.95, m, MID, 0.905, pick=pick)]
tubs = [
    on("paint == 0", tub(skin(SKINS, "kc"), *[lying(0.962, y, 0.09, SECOND, NEAR, 0.94, pick="kc") for y in (-1.74, -1.94)], cyl(0.96, 0.26, [0, -0.52, 0], "paint_ivory", MID, top=0.12), valance(SKINS, "kc"))),
    on("paint == 1", tub(skin("one_", None), *[lying(0.962, y, 0.09, "enamel_yellow", NEAR, 0.94) for y in (-1.74, -1.94)], cyl(0.96, 0.26, [0, -0.52, 0], "paint_ivory", MID, top=0.12), valance("one_"))),
    tub(box(1.8, 0.14, 1.8, [0, -0.5, 0], "paint_ivory", FAR)), spoked(rod(0.11, [[1.2, 0, ZH], ["rl", 0, "zl_"]], "enamel_red", lv=FAR, sides=3)),
    tub(lying(0.9, -1.93, 0.07, "graphite", NEAR, 0.5), rod(0.022, [[E8[0][0], -1.5, E8[0][2]], *[[x, -1.3, z] for x, _, z in E8], [E8[0][0], -1.31, E8[0][2]]], "steel", lv=NEAR, sides=4),
        # door, table wheel on its post, shaft with two bearings
        prism(0.05, [[-0.3, -2.42], [0.3, -2.42], [0.3, -1.44], [0.22, -1.38], [-0.22, -1.38], [-0.3, -1.44]], [0, 0, 0.885], "paint_ivory", MID), rod(0.045, [[0, FLOOR, 0], [0, -0.02, 0]], "steel_brushed", sides=4), lying(0.29, -1.68, 0.045, "enamel_yellow", NEAR),
        rod(0.04, [[0, 0, -ZR - 0.12], [0, 0, ZR + 0.12]], "steel_brushed", lv=NEAR, sides=4))]

# ------------------------------------------------------------------ legs
KNEE = 3.2  # where a leg stands on its base tower


def leg(s, w):
    """One box girder in the plane z = w ZL, from its base tower at x = s fx to the axle: a web set back between two flanges, lamps down its face."""
    top, foot = 0.29, 0.39
    pts = lambda a, b, c, d: [[f"{s} * (fx - {foot} * {a})", KNEE], [f"{s} * (fx - {foot} * {b})", KNEE], [f"{s} * (0.55 - {top} * {d})", "yh"], [f"{s} * (0.55 - {top} * {c})", "yh"]]
    quad_ = lambda *q: pts(*q) if s < 0 else [pts(*q)[k] for k in (1, 0, 3, 2)]
    z = w * ZL
    return [prism(0.34, quad_(-0.95, 0.95, -0.95, 0.95), [0, 0, z], "legs", MID), prism(0.5, quad_(-1, -0.74, -1, -0.74), [0, 0, z], "legs", NEAR), prism(0.5, quad_(0.74, 1, 0.74, 1), [0, 0, z], "legs", NEAR), prism(0.4, quad_(-0.95, 0.95, -0.95, 0.95), [0, 0, z], "legs", FAR),
            bulbs([[f"{s} * (fx - 0.12)", KNEE + 0.25, z + w * 0.19], [f"{s} * 0.72", "yh - 1.2", z + w * 0.19]][:: 1 if s * w < 0 else -1], "right", "bulbs_warm", lv=MID if w > 0 else NEAR),
            # base tower with the knuckle, slanting outrigger with its pad
            box(1.0, KNEE - 0.5, 0.7, [f"{s} * (fx + 0.12)", 0.2, z], "legs", ALL, round=0.02), prism(0.62, [[-0.4, -0.3], [0.4, -0.3], [0.32, 0.18], [0.0, 0.34], [-0.32, 0.18]], [f"{s} * (fx + 0.12)", KNEE - 0.02, z], "legs", NEAR), {**cyl(0.12, 0.8, [f"{s} * (fx + 0.12)", KNEE - 0.42, z], "steel_brushed", NEAR), "turn": [90, 0, 0]},
            box(1.5, 0.14, 1.1, [f"{s} * (fx + 0.12)", 0.06, z], "graphite", MID), rod(0.1, [[f"{s} * (fx + 0.6)", KNEE - 0.7, z], [f"{s} * (fx + 1.75)", 0.2, z]], "pb", lv=MID), {**cyl(0.3, 0.1, [f"{s} * (fx + 1.75)", 0.06, z], "graphite", NEAR)}, box(1.1, 0.06, 0.6, [f"{s} * (fx + 1.6)", 0, z], "oak_natural", NEAR)]


mid_x = lambda u: f"(0.55 + (fx - 0.55) * {u})"  # how far out a leg's middle is, u of the way down
down = lambda u: f"(yh - (yh - {KNEE}) * {u})"
stand = [leg(s, w) for s in (1, -1) for w in (1, -1)] + [
    [bar4(0.09, [[f"0 - {mid_x(0.5)}", down(0.5), w * ZL], [mid_x(0.5), down(0.5), w * ZL]], "legs", ALL) for w in (1, -1)], [bar4(0.05, [[f"0 - {mid_x(0.72)}", down(0.72), w * ZL], [mid_x(0.72), down(0.72), w * ZL]], "legs", MID) for w in (1, -1)],
    [{**cyl(0.44, 0.5, [0, "yh - 0.25", w * ZL], "legs", MID, round=0.03), "turn": [90, 0, 0]} for w in (1, -1)], [prism(0.5, [[-0.95, -0.7], [0.95, -0.7], [0.5, 0.42], [-0.5, 0.42]], [0, "yh", w * ZL], "legs", MID) for w in (1, -1)],
    # the frame on the ground that ties the four feet, a ladder up one leg
    [box("2 * fx + 0.6", 0.28, 0.24, [0, 0.12, w * ZL], "graphite", MID, round=0.01) for w in (1, -1)], [box(0.24, 0.24, 2 * ZL, [x, 0.12, 0], "graphite", MID) for x in ("0 - fx", "0 - fx / 2", 0, "fx / 2", "fx")],
    [rod(0.02, [["fx + 0.05", KNEE + 0.4, z], ["1.35", "yh - 0.5", z]], "metal", lv=NEAR, sides=3) for z in (-ZL - 0.42, -ZL - 0.78)], [{**rod(0.014, [["fx + 0.05 + (1.3 - fx) * lu", f"{KNEE + 0.4} + (yh - {KNEE + 0.9}) * lu", -ZL - 0.42], ["fx + 0.05 + (1.3 - fx) * lu", f"{KNEE + 0.4} + (yh - {KNEE + 0.9}) * lu", -ZL - 0.78]], "metal", lv=NEAR, sides=3), "count": "min(30, round(yh / 0.45))", "let": lets(lu="(i + 0.5) / n")}]]

# ------------------------------------------------------------------ the drive: pairs of tyres under the rim behind
TYRE, TA = 0.3, 14
drive = []
for s in (1, -1):
    tx, ty = f"{s} * (rg + {TYRE + 0.1}) * {si(TA)}", f"yh - (rg + {TYRE + 0.1}) * {co(TA)}"
    drive += [box(0.5, 0.12, 0.9, [tx, 0.06, -ZR - 0.1], "graphite", MID), box(0.22, f"{ty} - 0.62", 0.22, [tx, 0.16, -ZR - 0.38], "legs", MID), box(0.7, 0.2, 0.3, [tx, f"{ty} - 0.55", -ZR - 0.36], "legs", NEAR, round=0.01), box(0.42, 0.34, 0.5, [tx, f"{ty} - 0.17", -ZR - 0.62], "enamel_blue", MID, round=0.02), {**cyl(0.09, 0.4, [tx, f"{ty} - 0.2", -ZR - 0.3], "steel_brushed", NEAR), "turn": [90, 0, 0]},
              *[{**q, "moves": f"tyre{0 if s > 0 else 1}"} for q in ({**cyl(TYRE, 0.2, [tx, f"{ty} - 0.1", -ZR], "rubber", MID, round=0.05), "turn": [90, 0, 0]}, {**cyl(0.17, 0.215, [tx, f"{ty} - 0.1075", -ZR], "enamel_yellow", NEAR), "turn": [90, 0, 0]}, prism(0.225, spiky(5, 0.13, 0.055), [tx, ty, -ZR], "graphite", NEAR))]]

# ------------------------------------------------------------------ deck under the lowest tub, terraces under the next ones, stairs, rails
DZ0, DZ1 = 1.06, 3.7  # the deck, from the tubs' edge to the head of the stairs
RISE = "rr_"  # how much higher the next tub's floor is


def flight(x, wide, y0, y1, many, along, z0, run, lv=MID):
    """Steps with open risers between two stringers, down towards +z (`along` = z) or towards the middle (`along` = +1 or -1 in x)."""
    if along == "z":
        return [box(wide, 0.045, 0.3, [x, f"{y1} - ({y1} - {y0}) * (i + 1) / {many} - 0.045", f"{z0} + {run} * (i + 0.5)"], "tread_bright", lv, count=f"{many} - 1")]
    return [box(0.3, 0.045, wide, [f"{x} - {along} * {run} * (i + 0.5)", f"{y1} - ({y1} - {y0}) * (i + 1) / {many} - 0.045", z0], "tread_bright", lv, count=f"{many} - 1")]


def panel(long, tall=1.0, m="metal", lv=MID):
    """A rail along x, its foot at y = 0: a frame of tube with two bars across."""
    return [rod(0.024, [[f"0 - {long} / 2", 0, 0], [f"0 - {long} / 2", tall, 0], [f"{long} / 2", tall, 0], [f"{long} / 2", 0, 0]], m, lv=lv), rod(0.016, [[f"0 - {long} / 2", 0.12, 0], [f"{long} / 2", 0.12, 0]], m, lv=NEAR), rod(0.016, [[f"0 - {long} / 2", 0.55, 0], [f"{long} / 2", 0.55, 0]], m, lv=lv)]


moved = lambda parts, x, y, z, yaw=0: [{**p, "at": [x, y, z], **({"turn": [0, yaw, 0]} if yaw else {})} for p in flat_list(parts)]
CW = 1.75  # half the width of the deck in the middle
TW = 2.7  # width of a terrace
TX = f"({CW} + 0.6 + {TW} / 2)"
skirt = lambda x0, x1, y1, z, m="panel_scroll_red": prism(0.04, [[0, 0.05], [f"{x1} - ({x0})", 0.05], [f"{x1} - ({x0})", y1], [0, y1]], [x0, 0, z], m, ALL, fit=True)
deck = [
    box(2 * CW, 0.09, DZ1 - DZ0, [0, "low - 0.09", (DZ0 + DZ1) / 2], "tread_bright", ALL), box(2 * CW, 0.06, 0.05, [0, "low - 0.055", DZ0 + 0.03], "safety_yellow", NEAR),
    *[box(0.1, "low - 0.09", 0.1, [x, 0, z], "graphite", NEAR) for x in (-CW + 0.1, CW - 0.1) for z in (DZ0 + 0.1, DZ1 - 0.1)], flight(0, 2.6, 0, "low", "st_", "z", DZ1, 0.28),
    *[prism(0.05, [[0, "low - 0.2"], [0, "low"], ["0.28 * (st_ - 1) + 0.3", 0.16], ["0.28 * (st_ - 1) + 0.3", 0], ["0.28 * (st_ - 1)", 0]][::-1], [x, 0, DZ1], "enamel_red", MID, turn=[0, -90, 0]) for x in (-1.34, 1.34)],
    *[rod(0.024, [[x, "low", DZ1 - 0.02], [x, "low + 0.95", DZ1 - 0.02], [x, 0.98, f"{DZ1} + 0.28 * st_"], [x, 0, f"{DZ1} + 0.28 * st_"]], "metal", lv=MID) for x in (-1.38, 0, 1.38)], *[rod(0.018, [[x, "low + 0.5", DZ1 - 0.02], [x, 0.52, f"{DZ1} + 0.28 * st_"]], "metal", lv=NEAR) for x in (-1.38, 0, 1.38)]]
for s in (1, -1):
    x0 = f"{s} * {TX}"
    deck += [box(TW, 0.09, DZ1 - DZ0, [x0, f"low + {RISE} - 0.09", (DZ0 + DZ1) / 2], "tread_bright", ALL), box(TW, 0.06, 0.05, [x0, f"low + {RISE} - 0.055", DZ0 + 0.03], "safety_yellow", NEAR), flight(f"{s} * {CW + 0.6}", DZ1 - DZ0 - 0.1, "low", f"low + {RISE}", 3, s, (DZ0 + DZ1) / 2, 0.3, NEAR),
             skirt(f"{x0} - {TW / 2}", f"{x0} + {TW / 2}", f"low + {RISE} - 0.09", DZ1 - 0.03), skirt(*((CW - 0.4, CW + 0.6) if s > 0 else (-CW - 0.6, -CW + 0.4)), "low - 0.09", DZ1 - 0.035),
             prism(DZ1 - DZ0 - 0.06, [[-0.02, 0.05], [0.02, 0.05], [0.02, f"low + {RISE} - 0.09"], [-0.02, f"low + {RISE} - 0.09"]], [f"{s} * ({CW + 0.6 + TW - 0.03})", 0, (DZ0 + DZ1) / 2], "enamel_red", MID),
             moved(panel(TW), x0, f"low + {RISE}", DZ1 - 0.06), moved(panel(DZ1 - DZ0 - 0.1), f"{s} * {CW + 0.6 + TW - 0.05}", f"low + {RISE}", (DZ0 + DZ1) / 2, 90),
             bulbs([[f"{x0} - {TW / 2}", f"low + {RISE} - 0.02", DZ1 - 0.02], [f"{x0} + {TW / 2}", f"low + {RISE} - 0.02", DZ1 - 0.02]], "right", "bulbs_party")]

# ------------------------------------------------------------------ the sign over the way in, the fence, the pay box
SX, SY, SZ = 2.35, 2.35, FRONT - 0.05
BROW = [(-2.75, 0.0), (2.75, 0.0), (2.75, 0.5), (2.2, 0.62), (1.5, 0.8), (0.75, 0.93), (0, 0.98), (-0.75, 0.93), (-1.5, 0.8), (-2.2, 0.62), (-2.75, 0.5)]
sign = [
    *[q for x in (-SX, SX) for q in (box(0.4, 0.12, 0.4, [x, 0, SZ], "graphite", MID), cyl(0.09, SY - 0.08, [x, 0.12, SZ], "metal", MID), bulbs([[x, 0.4, SZ + 0.1], [x, SY - 0.08, SZ + 0.1]], "up", "bulbs_party", lv=NEAR))],
    prism(0.12, [[R4(x * 1.02), R4(y * 1.05 - 0.04)] for x, y in BROW], [0, SY, SZ], "fair_gold", MID), prism(0.15, [list(q) for q in BROW], [0, SY, SZ], "pb", ALL), bulbs([[R4(x * 0.965), R4(SY + (y - 0.45) * 0.84 + 0.445), SZ + 0.09] for x, y in BROW[1:] + BROW[:1]][::-1], "right", "bulbs_warm"), bulbs([[-2.64, SY + 0.07, SZ + 0.09], [2.64, SY + 0.07, SZ + 0.09]], "right", "bulbs_warm"), plate("GIANT WHEEL", 0.46, [0, SY + 0.2, SZ + 0.09], "opal_lit", MID)]
HX = "(fx + 2.15)"  # half the width of the fenced ground
grid = lambda long, m="metal": [rails(long, 9, NEAR, m), rails(long, 3, [1, 1], m)]
run = lambda many, x, z, long, yaw=0: [{**p, "at": [x, 0.03, z], "count": many, **({"turn": [0, yaw, 0]} if yaw else {})} for p in grid(f"({long} - 0.09)") + [rod(0.032, [[f"0 - {long} / 2", -0.03, 0], [f"0 - {long} / 2", 1.05, 0]], "metal", lv=NEAR)]]
fence = [
    *[run("nf", f"{s} * (2.45 + (i + 0.5) * lf)", FRONT - 0.05, "lf") for s in (1, -1)], *[run("ns_", f"{s} * {HX}", f"{BACK} + (i + 0.5) * ls", "ls", 90) for s in (1, -1)], run("nb", f"0 - {HX} + (i + 0.5) * 2 * {HX} / nb", BACK, f"(2 * {HX} / nb)"),
    *[{**p, "moves": f"gate{0 if s < 0 else 1}"} for s in (-1, 1) for p in moved(grid(2.16, "enamel_yellow"), s * 1.12, 0.05, FRONT - 0.05)]]
booth = kiosk(f"{HX} - 1.35", R4(FRONT - 1.4 + ZO), "0", "TICKETS", "scroll_ivory", "pb", ("tarp_white", "tarp_red"))

POLY = 60
LAP = R4(2 * POLY * math.sin(math.pi / POLY))
wheel_ = recipe("ferris_wheel", "Ferris wheel", "Market sizes: travelling wheel of 18 to 34 m in diameter with 12 to 24 open tubs for 4 people each, hung every 3.5 to 4 m of its rim, boarding at 1 to 1.6 m above the ground, one turn in 30 to 60 s", ["w", "yh + rg + 0.2", "dd"],
    [length("w", "Diâmetro com as cabines", "Diameter with its tubs", 26, 17, 36, "x"), length("low", "Altura do embarque", "Boarding height", 1.3, 1.0, 1.7, "y", at=["0", "low", "0"]), count("cars", "Cabines (0 = automático)", "Tubs (0 = automatic)", 0, 0, 24), choice("paint", "Cores das cabines", "Tub colours", "many", ("many", "Várias", "Several"), ("one", "Uma só", "One")), PAINT("one_", "Cabines", "Tubs", "enamel_red", "paint == 1"), PAINT("metal", "Roda e grades", "Wheel and rails", "lacquer_white"), PAINT("legs", "Pernas", "Legs", "enamel_yellow"), PAINT("pb", "Disco, letreiro e bilheteria", "Disc, sign and pay box", "enamel_blue"), switch("lit", "Lâmpadas", "Bulbs", True), switch("fence", "Grade em volta", "Fence round it", True)],
    [placed_(wheel, lights_, axle, tubs, stand, drive, deck, sign), on("fence", placed_(fence)), booth],
    dict(rg="(w - 2) / 2", dd=R4(2 * (FRONT + ZO) + 0.1), yh=f"low - ({FLOOR}) + rg", ng="cars > 5 ? clamp(cars, 12, floor(2 * 3.1416 * rg / 3.3)) : clamp(round(2 * 3.1416 * rg / 3.77), 12, 24)", cst="cos(360 / ng)", sst="sin(360 / ng)", fx="max(0.56 * rg, 5.95)", rl="1.5 + 0.12 * floor((rg * 0.66 - 1.5) / 0.12)", zl_=f"{ZH} + {R4(ZR - ZH)} * rl / rg", rr_="rg * (1 - cst)", st_="max(5, round(low / 0.19))", nf=f"max(1, round(({HX} - 2.45) / 2))", lf=f"({HX} - 2.45) / nf", ns_=5, ls=R4((FRONT - 0.05 - BACK) / 5), nb=f"round(2 * {HX} / 2.1)"),
    fixed="z", over=0.12, loose=True, clear=dict(front=2),
    moving=[dict(id="wheel", name=two("Roda", "Wheel"), kind="hinge", axis=[0, 0, 1], at=[0, "yh", 0], open=360, seconds=40, loop=True),
            dict(id="tubs", **{"with": "wheel"}, name=two("Cabines", "Tubs"), kind="track", axis=[0, 0, 1], each="ng", at=[0, 0, 0], path=[[f"rg * {co(q * 360 / POLY - 90)}", f"yh + rg * {si(q * 360 / POLY - 90)}", 0] for q in range(POLY + 1)], start=f"i * {LAP} * rg / ng", span=0.02, open=f"{LAP} * rg", level=True, seconds=40, loop=True),
            *[dict(id=f"tyre{k}", **{"with": "wheel"}, name=two("Pneu do acionamento", "Driving tyre"), kind="hinge", axis=[0, 0, 1], at=[f"{s} * (rg + {TYRE + 0.1}) * {si(TA)}", f"yh - (rg + {TYRE + 0.1}) * {co(TA)}", 0], open=f"0 - 360 * rg / {TYRE}", seconds=40, loop=True) for k, s in enumerate((1, -1))],
            *[dict(id=f"gate{k}", name=two(*(("Entrada", "Way in"), ("Saída", "Way out"))[k]), kind="hinge", axis=[0, 1, 0], at=[s * 2.24, 0, R4(FRONT - 0.05 + ZO)], open=s * 85, seconds=1.2, when="fence") for k, s in enumerate((-1, 1))]],
    lights=[dict(moves="wheel", at=["rg * 0.62 * cos(i * 90 + 45)", "yh + rg * 0.62 * sin(i * 90 + 45)", ZL + 1.2 + ZO], count=4, lumens=3200, kelvin=3000, when="lit"), dict(at=[0, "yh", ZL + 2 + ZO], lumens=1500, kelvin=4000, when="lit"), dict(at=[0, "low + 2.3", 2.6 + ZO], lumens=1500, kelvin=3300, when="lit"), dict(at=["i == 0 ? 0 - fx + 1 : fx - 1", 3.2, 3.6 + ZO], count=2, lumens=1500, kelvin=3000, when="lit")],
    anchors=[anchor("board", "stand", [0, "low", R4(2.4 + ZO)], 180), anchor("ride", "sit", [f"rg * cos(i * 360 / ng - 90)", f"yh + rg * sin(i * 360 / ng - 90) - 1.86", R4(-0.68 + ZO)], 0, count="ng"), anchor("operator", "stand", [f"{HX} - 1.35", 0.12, R4(FRONT - 1.4 + ZO)], 0)],
    facts=[fact("cabins", "Cabines", "Tubs", "ng"), fact("seats", "Lugares", "Seats", "4 * ng"), fact("height", "Altura", "Height", "yh + rg + 0.2", "m"), fact("boarding", "Altura do embarque", "Boarding height", "low", "m")])

if __name__ == "__main__":
    save(wheel_)
