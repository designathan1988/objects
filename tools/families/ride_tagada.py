"""city.rides: the Tagada, a round tub with one bench all the way round, that turns, leans and hops, made from photographs. Usage: python tools/families/ride_tagada.py
Everything is drawn about the middle of the tub, and set in its plot at the end (`placed`). The tub hangs on a chain of motions: it leans about a hinge in front (HZ, HY), is
jolted about the same hinge and a little sideways, and turns on that. Frames: `tub` (y from its floor), `ringed` for places on it (x along the rim, z outwards),
`panel` for one of the five panels of the painted wall (x along it, y up from the deck, z towards the tub)."""
import math

from lib import *
from ride_chair_swing import bulbs as tape
from ride_evolution import flat_, round_
from ride_kamikaze import add, booth, bulbs, co, drum, odd, rod, si, star, times
from ride_top_spin import rail, text_

PAINT = lambda id, pt, en, d: stuff(id, pt, en, d, "paint metal")
HZ, HY = 1.0, 1.1  # the hinge it leans about
LEAN, JOLTS, ROLL = 9.0, (2.2, 1.4), 1.3  # degrees: how far it leans, the two beats of the rams, sideways
placed = lambda *parts: [{**p, **({"material": "silver_lacquer"} if p["material"] == "metal" else {}), "at": [add(p["at"][0], "xs"), p["at"][1], add(p["at"][2], "zs")]} for p in flat_(*parts)]
tub = lambda *parts: [{**p, "at": [p["at"][0], add(p["at"][1], "yf"), p["at"][2]], "moves": "run"} for p in flat_(*parts)]
ringed = lambda angle, r, *parts, many: round_(angle, r, *parts, many=many, y="yf", moves="run")
HALF_ = "(180 - 2 * gap)"  # from door to door, degrees


def hoop(points, m, lv=MID, y=0, **k):
    """A ring of the tub, open at both doors: an outline of points [inwards from the rim's radius, y]."""
    return lathe([[f"{p[0]} + rim", *p[1:]] for p in points], [0, y, 0], m, lv, count=2, sweep=HALF_, turn=[0, "gap + 180 * i", 0], **k)


# ------------------------------------------------------------------ the tub
BAND = ["enamel_blue", "enamel_cream", "enamel_yellow", "enamel_red"]
BACK_ = [[-0.72, 0.4, 0.02], [-0.7, 0.36], [-0.3, 0.36], [-0.14, 0.92], [-0.2, 0.96], [-0.36, 0.52], [-0.42, 0.48], [-0.68, 0.48, 0.02]]  # a panel of the bench: seat and back in one
PAD = f"90 + gap + {HALF_} * (k % (seats / 2) + 0.5) / (seats / 2) + 180 * floor(k / (seats / 2))"
POST = f"90 + gap + 1 + ({HALF_} - 2) * (k % (posts / 2)) / (posts / 2 - 1) + 180 * floor(k / (posts / 2))"
TAPE = f"gap + 1 + ({HALF_} - 2) * (k % 14) / 14 + 180 * floor(k / 14)"
RAILS = ((0.04, 1.34), (0.08, 1.66))
hexa = lambda r: [[round(r * co(60 * q), 4), round(r * si(60 * q), 4)] for q in range(7)]
bowl = [
    tub(hoop([[-0.74, -0.42], [-0.62, -0.42], [-0.44, -0.12], [-0.34, 0.06], [-0.3, 0.06]], "enamel_blue"), hoop([[-0.64, -0.42], [-0.6, -0.46], [-0.54, -0.46], [-0.54, -0.38], [-0.6, -0.36]], "pb"), hoop([[-0.3, 0.05], [-0.24, 0.05], [-0.14, 0.4], [-0.2, 0.4]], "enamel_cream"), hoop([[-0.2, 0.38], [-0.13, 0.38], [-0.06, 0.58], [0.0, 0.84], [-0.05, 0.86]], "pa"), hoop([[-0.7, -0.42], [-0.14, 0.4], [0.0, 0.84], [-0.16, 0.84], [-0.3, 0.36]], "pa", FAR),
        hoop([[-0.17, 0.84], [-0.13, 0.8], [0.02, 0.8], [0.06, 0.86], [0.03, 0.94], [-0.06, 0.98], [-0.15, 0.94]], "pad", ALL), hoop([[-0.08, 0.9], [-0.27, 0.35], [-0.66, 0.35], [-0.64, 0]], "seat", NEAR),
        # two rows of bulbs round the shell
        hoop([[-0.14, 0.36], [-0.119, 0.416], [-0.077, 0.528]], "bulbs_warm", ALL, fit=True, when="lit"), hoop([[-0.326, 0.02], [-0.306, 0.077], [-0.266, 0.19]], "bulbs_red", MID, fit=True, when="lit"),
        # floor: plates, coloured fields, rings of lamps under foot
        cyl("rim - 0.6", 0.1, [0, -0.1, 0], "graphite", MID), [lathe([[a, 0.012], [b, 0]], [0, 0.0, 0], [m, n], lv, count=8, sweep=45, turn=[0, "22.5 + 45 * i", 0], pick="i") for a, b, m, n, lv in (("rim * 0.52", "rim * 0.3", "pb", "enamel_turquoise", NEAR), ("rim - 0.68", "rim * 0.55", "enamel_blue", "pb", NEAR))], lathe([["rim - 0.68", 0.01], [0.4, 0.0]], [0, 0, 0], "enamel_blue", [1, 2]),
        [lathe([[f"{r} + 0.12", -0.04], [f"{r} + 0.12", 0.02], [r, 0.02]], [0, 0, 0], m, MID, fit=True, when="lit") for r, m in (("rim * 0.52", "bulbs_warm"), ("rim * 0.27", "bulbs_red"), ("(rim - 0.84)", "bulbs_green"))], cyl("rim * 0.26", 0.016, [0, 0, 0], "pa", MID), upright(star(0.85, 0.5, 8), 0.006, [0, 0.016, 0], "pb", NEAR), upright(star(0.45, 0.5, 8), 0.006, [0, 0.022, 0], "bulbs_white", NEAR, fit=True, when="lit"),
        # ribs and a hoop under it
        prism(0.05, [[0.5, -0.34], ["rim - 0.7", -0.2], ["rim - 0.6", -0.1], [0.5, -0.1]], [0, 0, 0], "pa", MID, count=12, turn=[0, "i * 30", 0]), lathe([["rim * 0.55 - 0.04", -0.3], ["rim * 0.55 + 0.04", -0.3], ["rim * 0.55 + 0.04", -0.1], ["rim * 0.55 - 0.04", -0.1]], [0, 0, 0], "pa", NEAR)),
    # the bench, panel by panel right round, with its seams; lamps on the shell
    ringed(PAD, "rim", prism("2 * rim * sin(90 * (1 - gap / 90) / (seats / 2)) - 0.1", BACK_, [0, 0, 0], "seat", NEAR, turn=[0, -90, 0], round=0.008), many="seats"), tub(hoop([p[:2] for p in BACK_], "seat", [1, 1]), hoop([[-0.16, 0.92], [-0.36, 0.46], [-0.72, 0.42], [-0.72, 0]], "seat", FAR)),
    ringed(PAD, "rim", cyl(0.085, 0.03, [0, 0.245, -0.2], ["lens_red", "lens_amber", "lens_green", "bulb_sky"], NEAR, turn=[73, 0, 0], pick="k"), prism(0.02, [[round(0.12 * co(45 * q + 22.5), 4), round(0.12 * si(45 * q + 22.5), 4)] for q in range(8)], [0, 0.262, -0.2], "chrome", NEAR, turn=[-17, 0, 0]), many="seats"),
    # posts bent outwards, two rails wrapped in foam
    ringed(POST, "rim", rod(0.017, [[0, 0.7, 0.0], [0, 0.84, 0.1], [0, 1.34, 0.11], [0, 1.66, 0.09]], [0, 0, 0], "chrome", MID), many="posts"),
    [[tub(hoop([[r - 0.02, y - 0.02], [r + 0.02, y - 0.02], [r + 0.02, y + 0.02], [r - 0.02, y + 0.02], [r - 0.02, y - 0.02]], "chrome", NEAR)), tub(lathe([[f"rim + {r} + {a}", y + b] for a, b in hexa(0.052)], [0, 0, 0], BAND, MID, count=28, let=dict(k="i"), sweep=f"({HALF_} - 2) / 14 - 0.35", turn=[0, TAPE, 0], pick=f"k + {q}")), tub(hoop([[r - 0.05, y], [r + 0.05, y - 0.05], [r, y + 0.05]], "enamel_blue" if q else "enamel_yellow", FAR))] for q, (r, y) in enumerate(RAILS)]]
# at each door: a sill, padded jambs, and a leaf with bars that opens inwards
DOOR = 0.98
doors_ = ringed("90 + 180 * k", "rim",
    box(DOOR + 0.1, 0.1, 0.76, [0, -0.1, -0.36], "steel_tread", ALL), box(DOOR + 0.1, 0.03, 0.03, [0, -0.026, 0.02], "safety_yellow", NEAR), box(DOOR + 0.1, 0.38, 0.04, [0, -0.46, -0.2], "enamel_blue", MID),
    box(0.11, 1.5, 0.5, [f"(j == 0 ? -1 : 1) * {DOOR / 2 + 0.05}", 0, -0.28], "pad", ALL, count=2, round=0.03), rod(0.02, [[0, 0.9, 0.0], [0, 1.72, 0.0], [0, 1.72, -0.5], [0, 0.9, -0.5]], [f"(j == 0 ? -1 : 1) * {DOOR / 2 + 0.05}", 0, 0], "chrome", NEAR, count=2), many="2")
leaf = [{**p, "moves": "door"} for p in ringed("90 + 180 * k", "rim", [rod(0.02, [[-0.44, 0.1, -0.12], [0.44, 0.1, -0.12], [0.44, top, -0.12], [-0.44, top, -0.12], [-0.44, 0.1, -0.12]], [0, 0, 0], "bars", MID) for top in (1.6,)], box(0.84, 0.62, 0.07, [0, 0.16, -0.12], "pad", ALL, round=0.025), [rod(0.02, [[-0.42, y, -0.12], [0.42, y, -0.12]], [0, 0, 0], "bars", MID) for y in (0.98, 1.29)], prism(0.012, star(0.2, 0.5, 8), [0, 0.47, -0.079], "pb", NEAR), many="2")]

# ------------------------------------------------------------------ what carries it: cradle, slewing ring, motor, two rams on the trailer's frame
RX, RZ = 1.25, -1.0
cradle = [{**p, "moves": "roll"} for p in flat_(
    [box(0.24, 0.26, 3.1, [g * 0.85, 1.12, -0.42], "frame", MID, round=0.01) for g in (-1, 1)], box(3.1, 0.24, 0.26, [0, 1.22, RZ], "frame", MID, round=0.01), box(1.9, 0.22, 0.24, [0, 1.16, 0.4], "frame", MID, round=0.01), cyl(0.82, 0.08, [0, 1.38, 0], "steel_brushed", MID), cyl(0.9, 0.06, [0, "yf - 0.36", 0], "graphite", NEAR), cyl(0.7, "yf - 1.81", [0, 1.45, 0], "steel", MID), box(0.05, 0.04, 0.05, ["0.76 * cos(i * 30)", 1.46, "0.76 * sin(i * 30)"], "steel", NEAR, count=12),
    cyl(0.17, 0.5, [0.3, 0.9, 0.75], "pa", NEAR, round=0.02), cyl(0.12, 0.08, [0.3, 1.4, 0.75], "steel", NEAR), [drum(0.11, 0.3, g * 0.85, HY, HZ, "steel", NEAR) for g in (-1, 1)], [cyl(0.07, 1.1, [g * RX, 0.17, RZ], "chrome", MID) for g in (-1, 1)])]
frame_ = [[box(0.2, 0.24, "rim + 3.6", [g * 1.25, 0.03, "1.0 - rim / 2"], "frame", MID, round=0.01) for g in (-1, 1)], [box(2.7, 0.2, 0.2, [0, 0.05, z], "frame", MID) for z in (2.7, HZ, RZ, "0 - rim - 0.5")], [cyl(0.3, 1.05, [g * RX, 0.03, RZ], "frame", MID, round=0.02) for g in (-1, 1)], [cyl(0.31, 0.04, [g * RX, y, RZ], "graphite", NEAR) for g in (-1, 1) for y in (0.1, 0.98)],
          [prism(0.05, [[-0.16, 0], [0.16, 0], [0.09, 0.94, 0.06], [-0.09, 0.94, 0.06]], [g * 0.85 + s * 0.17, 0.24, HZ], "frame", NEAR, turn=[0, 90, 0]) for g in (-1, 1) for s in (-1, 1)], tube(0.025, [[-RX, 0.3, RZ + 0.3], [-RX, 0.34, RZ + 0.7], [0, 0.34, RZ + 0.7], [RX, 0.34, RZ + 0.7], [RX, 0.3, RZ + 0.3]], [0, 0, 0], "rubber", NEAR, bend=0.15), [cyl(0.18, 1.1, [g * 1.25, -0.1, 1.1], "machine_grey", NEAR, turn=[90, 0, 0], round=0.05) for g in (-1, 1)]]

# ------------------------------------------------------------------ the deck with its round pit, broad steps, boards round the pit, masts
DX = "(rim + 2.4)"  # half the deck
PIT = [[f"(rim + 0.29) * {co(a * 9)}", f"(rim + 0.37) * {si(a * 9)} - 0.05"] for a in range(40)]
PIT_FAR = [PIT[a] for a in range(0, 40, 3)]
DECK = [[f"0 - {DX}", "0 - zf"], [DX, "0 - zf"], [DX, "zk"], [f"0 - {DX}", "zk"]]
RISERS, GOING = 5, 0.36
tread = lambda q: f"zf + {round((RISERS - 1 - q) * GOING, 3)}"
NB = "round(2 * rim / 1.75)"
FACE = f"(i + 0.5 - {NB} / 2) * 2 * rim / {NB}"  # the middle of a board before the pit
wave = lambda s: [[-0.7, -0.04], [-0.42, -0.04], [-0.32, 0.2 * s], [-0.18, -0.22 * s], [-0.04, 0.26 * s], [0.1, -0.2 * s], [0.24, 0.14 * s], [0.34, -0.04], [0.7, -0.04], [0.7, 0.03], [0.38, 0.03], [0.24, 0.26 * s], [0.1, -0.08 * s], [-0.04, 0.38 * s], [-0.18, -0.1 * s], [-0.32, 0.32 * s], [-0.46, 0.03], [-0.7, 0.03]]
deck = [
    upright(DECK, 0.06, [0, "dk - 0.06", 0], "tread_bright", MID, holes=[PIT]), upright(DECK, 0.06, [0, "dk - 0.06", 0], "tread_bright", FAR, holes=[PIT_FAR]), tube(0.03, [[p[0], "dk + 0.01", f"0 - ({p[1]})"] for p in [*PIT[::2], PIT[0]]], [0, 0, 0], "safety_yellow", NEAR), box("2 * rim + 1.6", 0.02, "2 * rim + 1.4", [0, 0, 0], "graphite", ALL),
    [box(0.04, "dk - 0.1", "zf + zk", [f"{g} * ({DX} - 0.02)", 0.04, "(zf - zk) / 2"], "pb", ALL) for g in (1, -1)], [prism(0.012, [[-0.42, 0], [0, -0.26], [0.42, 0], [0, 0.26]], [f"{g} * ({DX} + 0.005)", "dk / 2", "(i + 0.5) / n * (zf + zk) - zk"], "pa", MID, count="round((zf + zk) / 1.3)", turn=[0, 90 * g, 0]) for g in (1, -1)], box(f"2 * {DX} - 0.1", "dk - 0.1", 0.04, [0, 0.04, "0 - zk + 0.02"], "graphite", MID),
    # five risers over the whole width, their edges painted and lit
    [[box(f"2 * {DX}", 0.05, GOING + 0.03, [0, f"dk * {q + 1} / {RISERS} - 0.05", f"{tread(q)} - {GOING / 2}"], "tread_bright", MID), box(f"2 * {DX}", f"dk / {RISERS} - 0.05", 0.03, [0, f"dk * {q} / {RISERS}", f"{tread(q)} - 0.03"], "pb", MID), box(f"2 * {DX}", 0.024, 0.02, [0, f"dk * {q + 1} / {RISERS} - 0.026", f"{tread(q)} + 0.02"], "pa", NEAR), box(odd(f"2 * {DX} - 0.05"), 0.12, 0.012, [0, f"dk * {q} / {RISERS} + 0.006", f"{tread(q)} - 0.009"], "bulbs_warm" if q % 2 == 0 else "bulbs_red", MID, hide="back left right top bottom", fit=True, grain="x", when="lit")] for q in range(RISERS)],
    [prism(0.05, [[0, 0], [RISERS * GOING - GOING + 0.02, 0], *[pt for q in range(RISERS - 1) for pt in ([round((RISERS - 1 - q) * GOING + 0.02, 3), f"dk * {q + 1} / {RISERS} + 0.02"], [round((RISERS - 2 - q) * GOING + 0.02, 3), f"dk * {q + 1} / {RISERS} + 0.02"])], [0, "dk"]], [f"{g} * ({DX} + 0.02)", 0, "zf"], "pa", ALL, turn=[0, -90, 0]) for g in (1, -1)], sheet(0.04, [[f"0 - {DX}", 0.1, tread(0)], [DX, 0.1, tread(0)], [DX, "dk - 0.03", "zf"], [f"0 - {DX}", "dk - 0.03", "zf"]], [0, 0, 0], "pb", FAR), [tube(0.022, [[x, "dk", "zf - 0.3"], [x, "dk + 1.0", "zf - 0.3"], [x, "dk + 1.0", "zf"], [x, 1.02, f"{tread(0)} - 0.1"], [x, 0.18, f"{tread(0)} - 0.1"]], [0, 0, 0], "chrome", MID, bend=0.08) for x in (f"{DX} - 0.1", f"0.1 - {DX}")],
    # painted boards before the pit, under a rail
    [{**p, "when": f"fence && ({p.get('when', 1)})"} for p in (box(f"2 * rim / {NB} - 0.04", 0.56, 0.04, [FACE, "dk + 0.06", "zn"], ["pa", "enamel_blue"], MID, count=NB, pick="i"), prism(0.012, wave(0.86), [FACE, "dk + 0.32", "zn + 0.026"], ["pb", "enamel_cream"], MID, count=NB, pick="i"), box(f"2 * rim", 0.6, 0.03, [0, "dk + 0.06", "zn"], "pa", FAR), box(0.06, 1.12, 0.06, [f"(i / {NB} - 0.5) * 2 * rim", "dk", "zn"], "chrome", MID, count=f"{NB} + 1"), rod(0.022, [["0 - rim", "dk + 1.08", 0], ["rim", "dk + 1.08", 0]], [0, 0, "zn"], "chrome", MID), box(odd("2 * rim - 0.1"), 0.12, 0.012, [0, "dk + 0.64", "zn + 0.03"], "bulbs_warm", ALL, hide="back left right top bottom", fit=True, grain="x", when="lit"), box("2 * rim", 0.14, 0.05, [0, "dk + 0.63", "zn"], "chrome", MID))],
    # rails at the sides of the pit but for the doors, and round the deck
    [[rail((f"{g} * (rim + 0.42)", "1.0"), (f"{g} * (rim + 0.42)", "zn"), "max(1, round((zn - 1) / 1.6))"), rail((f"{g} * (rim + 0.42)", "0 - rim * 0.42"), (f"{g} * (rim + 0.42)", "-1.0"), "1")] for g in (1, -1)], rail((f"{DX} - 0.05", "0 - rim * 0.42"), (f"{DX} - 0.05", "zf - 0.05"), "3"), rail((f"0.05 - {DX}", "0 - rim * 0.42"), (f"0.05 - {DX}", "zn - 1.1"), "2"),
    # two steps up to each door
    [[box(0.3, h_, 1.1, [f"{g} * (rim + {x})", "dk", 0], "tread_bright", MID, round=0.008), box(0.03, 0.03, 1.1, [f"{g} * (rim + {x + 0.14})", f"dk + {h_ - 0.027}", 0], "safety_yellow", NEAR)] for g in (1, -1) for x, h_ in ((0.47, 0.52), (0.77, 0.26))]]
gates_ = [[cyl(0.03, 1.5, [f"{g} * (rim + 0.42)", "dk", "zn + 0.02"], "chrome", MID), prism(0.05, [[-0.56, 0], [0.56, 0], [0.56, 0.4, 0.06], [-0.56, 0.4, 0.06]], [f"{g} * (rim + 1.0)", "dk + 1.08", "zn + 0.03"], "pa", ALL, round=0.006), text_(text, 0.2, [f"{g} * (rim + 1.0)", "dk + 1.18", "zn + 0.066"], "enamel_cream", 0.016)] for g, text in ((1, "ENTER"), (-1, "EXIT"))]
MZ = "(zf - 0.45)"


def mast(g):
    """A lattice mast at the corner of the deck, a round lit board on top of it, floodlights."""
    x, a, tall = f"{g} * ({DX} - 0.9)", 0.14, 3.7
    zig = [[a if q % 2 else -a, round(0.1 + (tall - 0.2) * q / 11, 3), a] for q in range(12)]
    return [[rod(0.02, [[u, 0, v], [u, tall, v]], [x, "dk", MZ], "silver_lacquer", MID) for u in (-a, a) for v in (-a, a)], [rod(0.01, [[u * co(t) + v * si(t), y, v * co(t) - u * si(t)] for u, y, v in zig], [x, "dk", MZ], "silver_lacquer", NEAR) for t in (0, 90, 180, 270)], box(0.6, 0.03, 0.6, [x, "dk", MZ], "graphite", MID), bulbs(3.0, [x, "dk + 0.25", f"{MZ} + {a + 0.03}"], "bulbs_red", ALL), box(0.14, 3.1, 0.02, [x, "dk + 0.2", f"{MZ} + {a + 0.012}"], "silver_lacquer", MID),
            drum(0.78, 0.12, x, f"dk + {tall + 0.6}", MZ, "pa", MID, round=0.02), box(1.3, 1.3, 0.06, [x, f"dk + {tall + 0.6} - 0.65", MZ], "pa", FAR, turn=[0, 0, 45]), drum(0.64, 0.02, x, f"dk + {tall + 0.6}", f"{MZ} + 0.066", "enamel_cream", MID), bulbs(0.36, [f"{x} + 0.7 * cos(i * 30)", f"dk + {tall + 0.6} + 0.7 * sin(i * 30) - 0.18", f"{MZ} + 0.072"], "bulbs_warm", MID, count=12, turn=[0, 0, "i * 30"]), prism(0.012, star(0.56, 0.5, 8), [x, f"dk + {tall + 0.6}", f"{MZ} + 0.082"], "bulbs_blue", MID, fit=True, when="lit"), prism(0.012, star(0.3, 0.5, 8), [x, f"dk + {tall + 0.6}", f"{MZ} + 0.09"], "bulbs_white", NEAR, fit=True, when="lit"),
            box(0.7, 0.05, 0.05, [x, f"dk + {tall + 1.42}", MZ], "silver_lacquer", NEAR), [[box(0.3, 0.22, 0.14, [f"{x} + {u}", f"dk + {tall + 1.46}", MZ], "graphite", MID, turn=[-32, 0, 0], round=0.012), box(0.26, 0.18, 0.012, [f"{x} + {u}", f"dk + {tall + 1.44}", f"{MZ} - 0.062"], "lamp_cool", NEAR, turn=[-32, 0, 0])] for u in (-0.22, 0.22)]]


# ------------------------------------------------------------------ the painted wall: five panels round the back, an outline like a crown
PLAN = {0: (0, 0, -1, 0.461), 1: (18, 0.71, -0.923, 0.262), 2: (32, 1.16, -0.708, 0.246)}  # each panel's turn, its middle (x, z) and half its width, in shares of rb


def panel(k, *parts):
    a, mx, mz, _ = PLAN[abs(k)]
    a, mx = (a, mx) if k >= 0 else (-a, -mx)
    s, c = si(a), co(a)
    out = []
    for p in flat_(*parts):
        x, y, z = p["at"]
        out.append({**p, "at": [add(f"rb * {mx}", times(-s, z), times(c, x)), add("dk", y), add(f"rb * {mz}", times(c, z), times(s, x))], "turn": [p.get("turn", [0, 0, 0])[0], -a, p.get("turn", [0, 0, 0])[2]]})
    return out


TOPS = {0: [(-1, 1.0), (-0.55, 1.0), (0, 1.06), (0.55, 1.0), (1, 1.0)], 1: [(-1, 1.0), (-0.1, 0.93), (1, 1.04)], 2: [(-1, 1.04), (-0.2, 0.95), (1, 1.15)]}  # how high, in shares of the wall, from the inner end to the outer
cone = lambda r, x, y, z=0.3: [cyl(r, 0.05, [x, f"({y}) - 0.025", z], "steel_brushed", MID, turn=[90, 0, 0]), lathe([[r * 0.92, 0.03], [r * 0.8, 0.055], [r * 0.7, 0.05], [r * 0.34, 0.0], [r * 0.3, 0.03], [0, 0.06]], [x, y, z], "plastic_black", NEAR, turn=[90, 0, 0]), cyl(r * 0.85, 0.056, [x, f"({y}) - 0.028", z], "plastic_black", [1, 1], turn=[90, 0, 0])]
bolt = [[-0.12, -0.85], [0.26, 0.1], [0.06, 0.06], [0.3, 0.85], [-0.02, 0.85], [-0.28, -0.12], [-0.06, -0.08]]


RIM_ = [(-1, 0.2), (-1, 0.5), (-1, 0.78), (-1, 0.93), (-0.6, 0.93), (-0.3, 0.95), (0, 0.985), (0.3, 0.95), (0.6, 0.93), (1, 0.93), (1, 0.78), (1, 0.5), (1, 0.2), (0.5, 0.2), (0, 0.2), (-0.5, 0.2), (-1, 0.2)]  # round the middle panel, for the ends of its rays


def wall():
    out = []
    for k in range(-2, 3):
        half, s = PLAN[abs(k)][3], 1 if k >= 0 else -1
        W_ = lambda u: f"rb * {round(half * u, 4)}"
        top = TOPS[abs(k)] if k >= 0 else [(-u, h) for u, h in reversed(TOPS[abs(k)])]
        out += panel(k, prism(0.07, [[W_(-0.99), 0.02], [W_(0.99), 0.02], *[[W_(0.99 * u), f"ph * {h}"] for u, h in reversed(top)]], [0, 0, 0], {0: "enamel_orange", 1: "enamel_purple", 2: "enamel_blue"}[abs(k)], ALL),
                     tape([[W_(0.985 * u), f"ph * {h} - 0.16", 0] for u, h in top], "right", {0: "bulbs_warm", 1: "bulbs_pink", 2: "bulbs_blue"}[abs(k)], 2, ALL),
                     [rod(0.04, [[0, "0 - dk + 0.04", 0], [0, "ph * 0.9", 0]], [W_(u), 0, -0.08], "graphite", MID) for u in (-0.7, 0.7)], [rod(0.035, [[0, "ph * 0.7", -0.09], [0, 0.1 - 1.05, -0.8]], [0, 0, 0], "graphite", NEAR)])
        if k == 0:  # a sunburst with a record on it, loudspeakers on both sides
            out += panel(0, [prism(0.012, [[0, "ph * 0.6"], *[[W_(0.96 * u), f"ph * {v} - {0.06 if v > 0.9 else 0}"] for u, v in pair_]][::-1], [0, 0, 0.042], ["enamel_red", "enamel_yellow"][q % 2], ALL) for q, pair_ in enumerate(zip(RIM_, RIM_[1:]))],
                         [cyl(r, 0.03, [0, "ph * 0.63 - 0.015", z], m, lv, turn=[90, 0, 0]) for r, z, m, lv in ((1.02, 0.06, "plastic_black", ALL), (0.86, 0.066, "graphite", NEAR), (0.78, 0.07, "plastic_black", NEAR), (0.62, 0.074, "graphite", NEAR), (0.54, 0.078, "plastic_black", NEAR), (0.38, 0.082, "enamel_turquoise", MID), (0.05, 0.09, "graphite", NEAR))], prism(0.012, star(0.32, 0.5, 5), [0, "ph * 0.63", 0.102], "pb", NEAR), box(0.05, 1.0, 0.03, [0.86, "ph * 0.63 + 0.05", 0.12], "chrome", NEAR, turn=[0, 0, 28]),
                         [[box(0.9, "ph * 0.66", 0.2, [f"{g} * {W_(0.7)}", 0.04, 0.13], "lacquer_black", ALL, round=0.02), box(0.82, "ph * 0.66 - 0.08", 0.02, [f"{g} * {W_(0.7)}", 0.08, 0.235], "graphite", NEAR), cone(0.36, f"{g} * {W_(0.7)}", "ph * 0.66 - 1.3", 0.24), cone(0.36, f"{g} * {W_(0.7)}", "ph * 0.66 - 0.48", 0.24)] for g in (1, -1)])
        if abs(k) == 1:  # lightning and stars
            out += panel(k, [prism(0.02, [[s * x * 1.5, y * 1.5] for x, y in (bolt if s > 0 else bolt[::-1])], [f"{s} * {W_(u)}", f"ph * {v}", 0.05], m, ALL) for u, v, m in ((-0.35, 0.56, "enamel_turquoise"), (0.42, 0.6, "pb"))], prism(0.012, star(0.19, 0.42, 5), [f"{s} * {W_(1)} * (i % 2 == 0 ? 0.05 : -0.62 + 0.22 * i)", "ph * (0.8 - 0.13 * i)", 0.045], "enamel_cream", MID, count=4))
        if abs(k) == 2:  # an equaliser that dances
            out += panel(k, box(0.17, 0.11, 0.02, ["(i % 7 - 3) * 0.23", "ph * 0.3 + 0.145 * floor(i / 7)", 0.047], ["enamel_green", "enamel_green", "enamel_green", "enamel_yellow", "enamel_yellow", "enamel_orange", "enamel_orange", "enamel_red"], MID, count=63, when="floor(i / 7) < 2.6 + 6 * rand(i % 7 + 3)", pick="floor(i / 7)"), box(1.5, 0.8, 0.02, [0, "ph * 0.3", 0.046], "enamel_green", FAR), prism(0.012, star(0.2, 0.42, 5), ["(i - 1) * 0.52", "ph * 0.76 + (i == 1 ? 0 - 0.14 : 0.06)", 0.045], "pb", MID, count=3))
    return out


# the name in letters of bulbs, in a lit frame over the wall
big = lambda *pts: [[round((x - 3.5) * 0.12, 3), round((y - 5.5) * 0.12, 3)] for x, y in pts]  # twelve bulbs high, three to a stroke; its edges run between the bulbs
SIGNS = {"T": (big((3, 0), (6, 0), (6, 9), (9, 9), (9, 12), (0, 12), (0, 9), (3, 9)), None), "A": (big((0, 0), (3, 0), (3, 4), (5, 4), (5, 0), (8, 0), (8, 10), (6, 12), (2, 12), (0, 10)), big((3, 7), (5, 7), (5, 9), (3, 9))),
         "G": (big((0, 0), (8, 0), (8, 6), (5, 6), (5, 3), (3, 3), (3, 9), (8, 9), (8, 12), (0, 12)), None), "D": (big((0, 0), (6, 0), (8, 2), (8, 10), (6, 12), (0, 12)), big((3, 3), (5, 3), (5, 9), (3, 9)))}
SW, SH = 8.0, 2.1  # how wide and high the frame is


def sign():
    y, z = "ph * 1.06 + 1.45", 0.12
    out = []
    for q, c in enumerate("TAGADA"):
        line, hole = SIGNS[c]
        out += [prism(0.05, line, [round((q - 2.5) * 1.24, 3), y, z], ["bulbs_red", "bulbs_warm"][q % 2], ALL, fit=True, when="lit", **({"holes": [hole]} if hole else {}))]
    edge = [box(SW, 0.2, 0.08, [0, f"{y} {s} {SH / 2 - 0.1} - 0.1", 0.08], "enamel_night", ALL) for s in "+-"] + [box(0.2, SH, 0.08, [f"(i == 0 ? -1 : 1) * {SW / 2 - 0.1}", f"{y} - {SH / 2}", 0.08], "enamel_night", ALL, count=2)]
    lit = [box(odd(str(SW - 0.05)), 0.12, 0.012, [0, f"{y} {s} {SH / 2 - 0.1} - 0.06", 0.127], "bulbs_blue", ALL, hide="back left right top bottom", fit=True, grain="x", when="lit") for s in "+-"] + [box(0.12, 1.8, 0.012, [f"(i == 0 ? -1 : 1) * {SW / 2 - 0.1}", f"{y} - 0.9", 0.127], "bulbs_blue", MID, count=2, hide="back left right top bottom", fit=True, grain="y", when="lit")]
    return panel(0, out, edge, lit, [rod(0.02, [[-SW / 2 + 0.1, 0, 0], [SW / 2 - 0.1, 0, 0]], [0, f"{y} {v}", 0.04], "silver_lacquer", MID) for v in ("+ 0.48", "- 0.48")], [rod(0.045, [[0, 0.3, 0], [0, f"{y} + 0.5", 0]], [u, 0, -0.1], "graphite", MID) for u in (-1.15, 1.15)], [rod(0.03, [[u, f"{y} - 0.8", -0.02], [u * 0.55, "ph * 0.7", -0.1]], [0, 0, 0], "graphite", MID) for u in (-3.4, 3.4)])


# ------------------------------------------------------------------ the booth beside the deck
CX, CZ = f"(0 - {DX} - 0.97)", "(zn - 0.25)"
SWAP = {"arm": "enamel_blue", "pb": "pb", "pa": "pa"}
cabin = [[{**p, "at": [p["at"][0], add(p["at"][1], "dk"), p["at"][2]], "material": SWAP.get(p["material"], p["material"]) if isinstance(p["material"], str) else p["material"]} for p in flat_(booth(CX, CZ))], box(1.62, "dk - 0.04", 1.62, [CX, 0.02, CZ], "pa", ALL, hide="top bottom"), prism(0.014, [[-0.7, 0], [0, -0.32], [0.7, 0], [0, 0.32]], [CX, "dk / 2", f"{CZ} + 0.817"], "pb", MID),
         prism(0.12, [[-0.78, 0], [0.78, 0], [0.86, 0.6, 0.08], [0.45, 0.86, 0, 0.05], [-0.45, 0.86], [-0.86, 0.6, 0.08]], [CX, "dk + 2.52", f"{CZ} + 0.72"], "pb", ALL, round=0.01), text_("TICKETS", 0.27, [CX, "dk + 2.86", f"{CZ} + 0.795"], "pa", 0.03), box(1.32, 0.12, 0.012, [CX, "dk + 2.66", f"{CZ} + 0.787"], "bulbs_red", MID, hide="back left right top bottom", fit=True, grain="x", when="lit")]

# ------------------------------------------------------------------ how it goes: it turns, leans towards the public, and the rams jolt it, two beats against each other so that no two hops are alike
hinge = dict(kind="hinge", axis=[1, 0, 0], at=["xs", HY, f"zs + {HZ}"])
swing = lambda id, pt, en, wide, seconds, on_, axis=(1, 0, 0): dict(id=id, name=two(pt, en), kind="hinge", axis=list(axis), at=["xs", HY, f"zs + {HZ}"], open=wide, seconds=seconds, loop=True, sway=True, on=on_, **{"with": "run"})
moving = [dict(id="run", name=two("Girar", "Ride"), kind="hinge", axis=[0, 1, 0], at=["xs", 0, "zs"], open=360, seconds=5.5, loop=True, on="roll"), dict(id="lean", **{"with": "run"}, name=two("Inclinação", "Lean"), **hinge, open=LEAN, seconds=3.5),
          swing("jolt1", "Salto 1", "Jolt 1", JOLTS[0], 1.3, "lean"), swing("jolt2", "Salto 2", "Jolt 2", JOLTS[1], 0.9, "jolt1"), swing("roll", "Balanço", "Roll", ROLL, 2.3, "jolt2", (0, 0, 1)),
          dict(id="door", name=two("Portas do disco", "Doors of the tub"), kind="hinge", axis=[0, 1, 0], each=2, at=["xs + (i == 0 ? 1 : -1) * (rim - 0.12)", 0, "zs + (i == 0 ? 1 : -1) * 0.46"], open=100, seconds=1.4, on="run")]

tagada = recipe("tagada", "Tagada", "Market sizes: tagada with about 40 places on one bench right round (32 to 54 here), no belts, a rail behind to hold on to, two pneumatic rams that lean and jolt it; the web gives no measures, so the tub of 7.8 m and all other sizes are taken from photographs, with people for scale",
    ["w", "h", "deep"],
    [length("w", "Largura", "Width", 14.8, 13.3, 16.6, "x"), length("d", "Profundidade", "Depth", 14.4, 12.2, 18, "z"), length("h", "Altura do letreiro", "Height of the sign", 9, 8, 10, "y"),
     PAINT("pa", "Pintura, primeira cor", "Paint, first colour", "enamel_red"), PAINT("pb", "Pintura, segunda cor", "Paint, second colour", "enamel_yellow"), stuff("seat", "Banco", "Bench", "enamel_orange", "paint plastic fabric leather"), stuff("pad", "Acolchoados", "Padding", "enamel_blue", "paint plastic fabric leather"), stuff("bars", "Portas", "Doors", "safety_yellow", "paint plastic metal"), PAINT("frame", "Chassi", "Frame", "enamel_turquoise"), switch("lit", "Lâmpadas", "Bulbs", True), switch("fence", "Grade", "Fence", True)],
    [placed(bowl, doors_, leaf, cradle, frame_, deck, gates_, mast(1), mast(-1), wall(), sign(), cabin)],
    dict(dk="1.05", yf="1.85", rim="w / 2 - 3.55", gap="atan2(0.61, rim)", seats="2 * round(pi * (rim - 0.3) * (1 - gap / 90) / 0.5)", posts="2 * round(seats / 5) + 2", rb="rim + 0.8", zk="rb + 0.15", zn="rim + 0.85", deep="max(d, zk + zn + 4.0)", zf="deep - zk - 2.36", ph="(h - dk - 2.52) / 1.06", xs="min(0.9, w / 2 - rb * 1.375)", zs="(zk + 0.9 - zf - 1.46) / 2"),
    over=0.12, loose=True, clear=dict(front=2), moving=moving,
    lights=[dict(at=[f"xs + (i == 0 ? -1 : 1) * (rim - 0.3)", "dk + 4.6", f"zs + {MZ} - 0.4"], count=2, lumens=5200, kelvin=4000, when="lit"), dict(at=["xs + (i - 1) * 2.6", "dk + ph * 0.55", "zs - rb * 0.72 + abs(i - 1) * 0.5"], count=3, lumens=1100, kelvin=3000, when="lit"), dict(moves="run", at=["xs", "yf + 0.5", "zs"], lumens=700, kelvin=2800, when="lit"), dict(at=["xs", 1.4, "zs + zf + 2.2"], lumens=700, kelvin=2700, when="lit")],
    anchors=[anchor("ride", "sit", [f"xs + (rim - 0.5) * sin({PAD.replace('(k %', '(i %').replace('floor(k', 'floor(i')})", "yf + 0.48", f"zs + (rim - 0.5) * cos({PAD.replace('(k %', '(i %').replace('floor(k', 'floor(i')})"], f"{PAD.replace('(k %', '(i %').replace('floor(k', 'floor(i')} + 180", count="seats"), anchor("way_in", "stand", ["xs + rim + 1.3", "dk", "zs + zf - 0.4"], 180), anchor("operator", "hand", [f"xs + {CX}", "dk + 1.0", f"zs + {CZ}"], 0)],
    facts=[fact("seats", "Lugares", "Seats", "seats"), fact("across", "Diâmetro do disco", "Diameter of the tub", "2 * rim", "m")])

if __name__ == "__main__":
    save(tagada)
