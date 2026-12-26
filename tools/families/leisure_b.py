"""build.lot_leisure, second half: garden furniture, sheds, swings, water and beds. Usage: python tools/families/leisure_b.py"""
import math

from lib import *
from limits import held

M = "Market sizes: "
W = lambda d, lo, hi, pt="Largura", en="Width", **k: length("w", pt, en, d, lo, hi, "x", **k)
D = lambda d, lo, hi, pt="Profundidade", en="Depth", **k: length("d", pt, en, d, lo, hi, "z", **k)
H = lambda d, lo, hi, pt="Altura", en="Height", **k: length("h", pt, en, d, lo, hi, "y", **k)
WOOD = lambda d="teak", pt="Madeira", en="Timber", when=None, k="wood paint": stuff("wood", pt, en, d, k, when)
METAL = lambda d="iron_black", pt="Metal", en="Metal", when=None, k="metal paint": stuff("metal", pt, en, d, k, when)
STONE = lambda d="concrete_fair", pt="Pedra", en="Stone", when=None, k="stone masonry": stuff("stone", pt, en, d, k, when)
side = "(i % 2 == 0 ? -1 : 1)"  # the left copy, then the right one
fore = "(i < 2 ? 1 : -1)"  # the two front copies, then the two at the back


def bush(bushes, cards, at, rx, ry, rz, size, own, seed=0):
    """A rounded shrub: a leafy body, `cards` clumps lying on it, each one looking out and up, and half as many sprigs that break its outline.
    `at` is its foot, `rx`, `ry` and `rz` half its size; formulas may use `b`, which bush it is, and the names of `own`."""
    x, y, z = at
    r = lambda q: f"rand(i * 7 + {seed + q})"
    let = lambda each: dict(b=f"floor(i / max(1, {each}))", **own, rise_=f"-0.2 + 1.18 * {r(1)}", el="atan2(rise_, sqrt(1 - rise_ * rise_))", az=f"360 * {r(2)}", s_=f"({size}) * (0.75 + 0.5 * {r(3)})")
    way = f"(({{}}) * cos(el) * {{}} + s_ * {{}})"
    heart = puff(f"({rx}) * 1.6", f"({ry}) * 1.7", f"({rz}) * 1.6", [x, f"{y} + ({ry}) * 0.06", z], "leaf", MID, let=dict(b="i", **own), count=bushes, round=f"min(({rx}), ({ry})) * 0.8", crown=f"({ry}) * 0.12")
    clumps = part("card", "leaf", MID, [f"{x} + {way.format(rx, 0.98, '0.5 * sin(el)')} * sin(az)", f"{y} + ({ry}) * (1 + sin(el)) - s_ / 2 * cos(el)", f"{z} + {way.format(rz, 0.98, '0.5 * sin(el)')} * cos(az)"],
                  size=["s_", "s_"], let=let(cards), count=f"({bushes}) * ({cards})", turn=[f"-el * 0.8 - 34 * {r(5)}", f"az + 80 * ({r(4)} - 0.5)", 0], picture="clump")
    few, up = f"ceil(({cards}) / 2)", "max(12, el * 0.6 + 35)"
    sprigs = part("card", "leaf", NEAR, [f"{x} + {way.format(rx, 0.86, 0)} * sin(az)", f"{y} + ({ry}) * (1 + 0.8 * sin(el)) - 0.01", f"{z} + {way.format(rz, 0.86, 0)} * cos(az)"],
                  size=["s_ * 0.56", "s_ * 0.7"], let=let(few), count=f"({bushes}) * {few}", turn=[f"{up} - 90", f"az + 180 + 50 * ({r(4)} - 0.5)", 0], picture="spray")
    far = box(f"({rx}) * 1.9", f"({ry}) * 1.9", f"({rz}) * 1.9", [x, y, z], "leaf", FAR, let=dict(b="i", **own), count=bushes, turn=[180, 0, 0], taper=0.6)
    return [heart, clumps, sprigs, far]


def strap(path, at, wide=0.022, thick=0.01, levels=MID, bend=0.04, **k):
    """A flat iron bar bent on edge: `wide` is half its width."""
    return tube(wide, path, at, "metal", levels, bend=bend, section="flat", thick=thick, **k)


def chevron(half, slope_, tall, thick, at, material, levels=MID, **k):
    """An upside-down V that lies along both slopes of a roof: a ridge cap, a bargeboard. `at` is its peak."""
    low, x = f"-({half}) * tan({slope_})", f"({half})"
    return prism(thick, [[f"-{x}", f"{low} - {tall}"], [0, f"-({tall})"], [x, f"{low} - {tall}"], [x, low], [0, 0], [f"-{x}", low]], at, material, levels, **k)


def gable_roof(half, ridge, slope_, long, z, material, thick="0.03", **k):
    """Two slopes that meet over z: `half` from the ridge to the eaves, `ridge` the height of their upper face there."""
    s = "(i == 0 ? -1 : 1)"
    up = f"({half}) / cos({slope_})"
    return prism(thick, [[f"-({long}) / 2", 0], [f"({long}) / 2", 0], [f"({long}) / 2", up], [f"-({long}) / 2", up]], [f"{s} * (({half}) - ({thick}) / 2 * sin({slope_}))", f"({ridge}) - ({half}) * tan({slope_}) - ({thick}) / 2 * cos({slope_})", z],
                 material, ALL, count=2, turn=[f"({slope_}) - 90", f"{s} * 90", 0], fit=True, grain="x", **k)


def chains(each_, x, top, bottom, material, moves, links, when=None):
    """Chains that hang in the plane of y and z, from `top` to `bottom` (y, z): thin links, each one turned across the last. `k` is the chain, `x` where it hangs.
    Far away a chain is one thin bar."""
    (yt, zt), (yb, zb) = top, bottom
    let = dict(k=f"floor(i / ({links}))", q=f"i % ({links})", f=f"(q + 0.5) / ({links})", long_=f"sqrt((({yt}) - ({yb})) * (({yt}) - ({yb})) + (({zt}) - ({zb})) * (({zt}) - ({zb}))) / ({links}) * 1.22")
    return [box("q % 2 == 0 ? 0.021 : 0.006", "long_", "q % 2 == 0 ? 0.006 : 0.021", [x, f"lerp({yb}, {yt}, f) - long_ / 2", f"lerp({zb}, {zt}, f)"], material, NEAR, let=let, count=f"({each_}) * ({links})", turn=[f"atan2(({zt}) - ({zb}), ({yt}) - ({yb}))", 0, 0], hide="top bottom", moves=moves, when=when),
            bar(0.006, [[x, yb, zb], [x, yt, zt]], [0, 0, 0], material, FROM_MID, let=dict(k="i"), count=each_, moves=moves, when=when)]


def cushion_row(pads, x, wide):
    """The seat and back cushions of a swing bench, one pair to each place."""
    return [puff(wide, 0.075, 0.47, [x, 0.442, -0.005], "cloth", MID, count=pads, round=0.03, crown=0.012, seam=0.004, moves="seat"), puff(wide, 0.36, 0.11, [x, 0.505, -0.235], "cloth", MID, count=pads, round=0.035, crown=0.02, seam=0.004, turn=[-14, 0, 0], moves="seat")]


on = lambda cond, parts: [{**q, "when": f"({q['when']}) && ({cond})" if "when" in q else cond} for q in flat_list(parts)]
on_form = lambda k, *parts, by="form": on(f"{by} == {k}", list(parts))
sway = lambda id, pt, en, each_, at, open_, seconds=1.1: dict(id=id, name=two(pt, en), say=dict(pt=["Balançar", "Parar"], en=["Swing", "Rest"]), kind="hinge", axis=[1, 0, 0], each=each_, at=at, open=open_, seconds=seconds)

# ------------------------------------------------------------------ bench
place_x = "-w / 2 + inset + (w - 2 * inset) * i / (legs - 1)"
bench = recipe("bench", "Bench", M + "seat 45 cm above the floor, 45 to 55 cm per person, slats of 6 to 8 cm by 3 cm, backrest of 40 cm tilted 10 degrees, supports every 1.20 m", ["w", "back_ ? h + 0.44 : h", "d"],
    [W(1.6, 0.6, 6), D(0.5, 0.36, 0.75), H(0.45, 0.38, 0.52, "Altura do assento", "Seat height"),
     choice("frame", "Apoio", "Support", "iron", ("iron", "Ferro dobrado", "Bent iron"), ("blocks", "Blocos e ripas", "Blocks and slats"), ("solid", "Maciço, de uma peça", "Solid slab")),
     switch("back", "Encosto", "Back", False, "frame < 2"), switch("arms", "Braços", "Arms", True, "back && frame < 2"),
     WOOD("teak", "Ripas", "Slats", "frame < 2"), only("frame != 2", METAL("iron_black", "Ferro", "Iron", "frame == 0 || back")), STONE("concrete_fair", "Blocos", "Blocks", "frame > 0")],
    [box("w", 0.032, "pitch - gap", [0, "h - 0.032", "zs - sd / 2 + pitch * (i + 0.5)"], "wood", MID, count="frame < 2 ? slats : 0", round=0.005, grain="x"),
     box("w", 0.032, "sd", [0, "h - 0.032", "zs"], "wood", FAR, when="frame < 2", grain="x"),
     # bent iron: one bar makes the feet, the legs and the bearer; a curved tie stiffens them
     strap([[0, 0.005, "sd / 2 - 0.01"], [0, 0.005, "sd / 2 - 0.09"], [0, "h - 0.037", "sd / 2 - 0.035"], [0, "h - 0.037", "0.035 - sd / 2"], [0, 0.005, "0.09 - sd / 2"], [0, 0.005, "0.01 - sd / 2"]], [place_x, 0, "zs"], count="frame == 0 ? legs : 0"),
     strap([[0, 0.0, "sd / 2 - 0.084"], [0, "h * 0.42", 0.05], [0, "h * 0.42", -0.05], [0, 0.0, "0.084 - sd / 2"]], [place_x, "h * 0.2", "zs"], wide=0.014, thick=0.008, bend=0.1, levels=NEAR, count="frame == 0 ? legs : 0"),
     cyl(0.0065, 0.004, [place_x.replace("* i /", "* (i % legs) /"), "h - 0.001", "zs - sd / 2 + pitch * (floor(i / legs) + 0.5)"], "metal", NEAR, count="frame == 0 ? legs * slats : 0"),
     box(0.045, "h - 0.032", 0.012, [place_x.replace("* i /", "* (i % legs) /"), 0, "zs + (i < legs ? 1 : -1) * (sd / 2 - 0.06)"], "metal", FAR, count="frame == 0 ? legs * 2 : 0", hide="top bottom"),
     box(0.13, "h - 0.032", "sd - 0.05", [place_x, 0, "zs"], "stone", ALL, count="frame == 1 ? legs : 0", round=0.012),
     # a solid seat on two or more blocks, with a shadow line between them
     box("w", 0.1, "sd", [0, "h - 0.1", "zs"], "stone", ALL, when="frame == 2", round=0.014), box(0.16, "h - 0.118", "sd - 0.12", [place_x, 0, "zs"], "stone", ALL, count="frame == 2 ? legs : 0", round=0.012), box(0.12, 0.022, "sd - 0.16", [place_x, "h - 0.12", "zs"], "iron_black", MID, count="frame == 2 ? legs : 0", hide="top bottom"),
     # the back: irons that rise behind the seat, and four boards
     strap([[0, "h - 0.12", 0], [0, "h - 0.005", 0], [0, "h + 0.385", "-0.395 * tan(lean)"]], [place_x, 0, "zb"], bend=0.12, count="back_ ? legs : 0"),
     box("w", 0.075, 0.026, [0, "h + 0.075 + 0.0975 * i - 0.004", "zb + 0.019 - (0.112 + 0.0975 * i) * tan(lean)"], "wood", MID, count="back_ ? 4 : 0", turn=["-lean", 0, 0], round=0.005, grain="x"),
     box("w", 0.33, 0.026, [0, "h + 0.08", "zb + 0.019 - 0.245 * tan(lean)"], "wood", FAR, when="back_", turn=["-lean", 0, 0], grain="x"),
     strap([[0, "h - 0.02", "zs + sd / 2 - 0.07 - zb"], [0, "h + 0.21", "zs + sd / 2 - 0.045 - zb"], [0, "h + 0.225", 0], [0, "h + 0.225", "-0.225 * tan(lean)"]], [f"{side} * (w / 2 - inset)", 0, "zb"], wide=0.019, thick=0.009, bend=0.07, count="back_ && arms ? 2 : 0")],
    dict(back_="frame < 2 && back", sd="back_ ? d - 0.1 : d", zs="back_ ? 0.05 : 0", zb="zs - sd / 2 - 0.012", lean="11", inset="min(0.24, w * 0.16)", legs="max(2, 1 + ceil((w - 2 * inset) / 1.25))", gap="0.012", slats="max(3, round(sd / 0.082))", pitch="(sd + gap) / slats", places="max(1, floor(w / 0.55))"),
    clear=dict(front=0.6), loose=True, anchors=[anchor("seat", "sit", ["(i - (places - 1) / 2) * min(0.62, w / places)", "h", "zs + 0.02"], 0, count="places")], facts=[fact("seats", "Lugares", "Seats", "places"), fact("legs", "Apoios", "Supports", "legs")])

# ------------------------------------------------------------------ planter
bed = lambda k: dict(gx=f"({k}) % nx", gz=f"floor(({k}) / nx)", ro=f"form == 1 && bushes > 1 ? (w / 2 - tk) * 0.62 * sqrt(({k}) / bushes) * 1.05 : 0", px=f"form == 1 ? ro * sin(({k}) * 137.5) : -iw / 2 + iw * (gx + 0.5) / nx", pz=f"form == 1 ? ro * cos(({k}) * 137.5) : -il / 2 + il * (gz + 0.5) / nz")
blossom = dict(b="i % bushes", **bed("b"), el="20 + 70 * rand(i * 5 + 3)", az="360 * rand(i * 5 + 4)", fs="0.026 + 0.012 * rand(i * 5 + 5)")
bloom_at = ["px + bw * 0.52 * cos(el) * sin(az)", "h - 0.05 + tall * 0.42 * (1 + sin(el))", "pz + bl * 0.52 * cos(el) * cos(az)"]
planter = recipe("planter", "Planter", M + "from 40 cm to 2 m by 40 to 60 cm high, wall of 4 to 6 cm in concrete or 2.5 cm in wood, soil 4 cm below the rim", ["w", "h + tall", "form == 1 ? w : d"],
    [W(1, 0.3, 4, "Largura ou diâmetro", "Width or diameter"), D(1, 0.3, 3, when="form != 1"), H(0.5, 0.25, 1, "Altura do vaso", "Planter height"),
     choice("form", "Forma", "Shape", "square", ("square", "Reta, com friso", "Straight, with a band"), ("round", "Redonda", "Round"), ("boards", "De tábuas", "Boarded")),
     choice("plant", "Plantas", "Plants", "shrub", ("shrub", "Arbusto", "Shrub"), ("flowers", "Flores", "Flowers"), ("grass", "Capim", "Grasses")), length("tall", "Altura das plantas", "Plant height", 0.55, 0.15, 1.2, "y", still="floor", at=[0, "h", 0]),
     stuff("pot", "Vaso", "Planter", "concrete_fair", "stone ceramic wood metal paint clay"), stuff("leaf", "Folhas", "Leaves", "leaf_hedge", "leaf"), stuff("flower", "Flores", "Flowers", "flower_pink", "flower", "plant == 1")],
    [box("w - 0.07", 0.03, "d - 0.07", [0, 0, 0], "iron_black", MID, when="form != 1", hide="top bottom"),
     box("w", "h - 0.03", "tk", [0, 0.03, "(i == 0 ? 1 : -1) * (d - tk) / 2"], "pot", ALL, count="form == 0 ? 2 : 0", round=0.008, joined=True), box("tk", "h - 0.031", "d - 2 * tk + 0.03", [f"{side} * ((w - tk) / 2 - 0.0008)", 0.03, 0], "pot", ALL, count="form == 0 ? 2 : 0", hide="front back", joined=True),
     box("w + 0.016", 0.022, 0.016, [0, "h - 0.115", "(i == 0 ? 1 : -1) * (d / 2 + 0.0)"], "pot", NEAR, count="form == 0 ? 2 : 0", round=0.003), box(0.016, 0.022, "d - 0.016", [f"{side} * (w / 2 + 0.0)", "h - 0.115", 0], "pot", NEAR, count="form == 0 ? 2 : 0", round=0.003, hide="front back"),
     lathe([[0, 0], ["w * 0.36", 0], ["w * 0.36", 0.03], ["w * 0.38", 0.03, 0.01], ["w / 2 - 0.02", "h - 0.09"], ["w / 2 - 0.02", "h - 0.085"], ["w / 2", "h - 0.075", 0.006], ["w / 2", "h", 0.008], ["w / 2 - tk", "h", 0.008], ["w / 2 - tk - 0.01", "h - 0.12"]], [0, 0, 0], "pot", ALL, when="form == 1"),
     # boards between corner posts, under a flat rail
     box("w - 0.1", "bh - 0.006", 0.024, [0, "0.04 + bh * (i % rows)", "(i < rows ? 1 : -1) * (d / 2 - 0.036)"], "pot", MID, count="form == 2 ? rows * 2 : 0", round=0.003, grain="x"), box(0.024, "bh - 0.006", "d - 0.1", ["(i < rows ? 1 : -1) * (w / 2 - 0.036)", "0.04 + bh * (i % rows)", 0], "pot", MID, count="form == 2 ? rows * 2 : 0", round=0.003, grain="z"),
     box("w - 0.05", "h - 0.07", "d - 0.05", [0, 0.04, 0], "pot", FAR, when="form == 2", hide="bottom"), box(0.07, "h - 0.028", 0.07, [f"{side} * (w / 2 - 0.05)", 0, f"{fore} * (d / 2 - 0.05)"], "pot", MID, count="form == 2 ? 4 : 0", round=0.004, grain="y"),
     box("w", 0.028, 0.095, [0, "h - 0.028", "(i == 0 ? 1 : -1) * (d / 2 - 0.0475)"], "pot", ALL, count="form == 2 ? 2 : 0", round=0.004, grain="x"), box(0.095, 0.0275, "d - 0.19", [f"{side} * (w / 2 - 0.0475)", "h - 0.028", 0], "pot", ALL, count="form == 2 ? 2 : 0", round=0.004, hide="front back", grain="z"),
     box("w - 2 * tk + 0.004", 0.03, "d - 2 * tk + 0.004", [0, "h - 0.07", 0], "soil", ALL, when="form != 1", hide="bottom left right front back"), cyl("w / 2 - tk - 0.004", 0.03, [0, "h - 0.07", 0], "soil", ALL, when="form == 1"),
     bush("plant == 0 ? bushes : 0", "leaves", ["px", "h - 0.05", "pz"], "bw / 2", "tall * (0.38 + 0.08 * rand(b * 3 + 60))", "bl / 2", "min(0.36, 0.07 + 0.36 * min(min(bw, bl), tall))", bed("b")),
     # low flowers: a mound of leaves, and heads of petals round a yellow middle
     bush("plant == 1 ? bushes : 0", "ceil(leaves * 0.7)", ["px", "h - 0.06", "pz"], "bw / 2", "tall * 0.4", "bl / 2", "min(0.3, 0.06 + 0.36 * min(min(bw, bl), tall))", bed("b"), seed=300),
     lathe([[0, 0], ["fs", "fs * 0.55"], ["fs * 0.92", "fs * 0.7"], ["fs * 0.3", "fs * 0.3"], [0, "fs * 0.34"]], bloom_at, "flower", NEAR, let=blossom, count="plant == 1 ? blooms : 0", turn=["90 - el", "az", 0]),
     box("fs * 1.8", "fs * 0.6", "fs * 1.8", bloom_at, "flower", [1, 1], let=blossom, count="plant == 1 ? ceil(blooms / 2) : 0", turn=["90 - el", "az", 0]),
     card_("tuft", "leaf", "min(tall, 0.3 + 0.8 * min(iw, il)) * (0.75 + 0.35 * rand(i * 5 + 1))", "(tall + 0.05) * (0.72 + 0.28 * rand(i * 5 + 2))", "plant == 2 ? blades : 0", dict(b="floor(i / 3)", ang="b * 137.5", rr="sqrt((b + 0.5) / (blades / 3)) * 0.88"),
           ["(form == 1 ? rr * sin(ang) : 2 * rand(b * 5 + 71) - 1) * max(0, iw / 2 - 0.05 - tall * 0.12)", "h - 0.05", "(form == 1 ? rr * cos(ang) : 2 * rand(b * 5 + 72) - 1) * max(0, il / 2 - 0.05 - tall * 0.12)"], ["-4 - 14 * rand(i * 5 + 3)", "i * 120 + 50 * rand(b * 5 + 73)", 0], ALL)],
    dict(tk="form == 2 ? 0.048 : 0.05", dp="form == 1 ? w : d", iw="form == 1 ? w * 0.92 - 2 * tk : w - 2 * tk", il="form == 1 ? iw : d - 2 * tk", apart="max(0.46, sqrt(iw * il / 11))", nx="form == 1 ? 1 : max(1, round(iw / apart))", nz="form == 1 ? 1 : max(1, round(il / apart))", bushes="form == 1 ? (w < 1.1 ? 1 : min(9, 1 + round(w * w * 1.2))) : nx * nz",
         bw="form == 1 ? (bushes == 1 ? iw : iw * 0.52) : iw / nx * 1.06", bl="form == 1 ? bw : il / nz * 1.06", leaves="floor(min(64, 340 / bushes))", blooms="min(90, round(iw * il * 44 + 6))", blades="3 * min(130, round(iw * il * 26 + 4))", rows="max(2, round((h - 0.07) / 0.12))", bh="(h - 0.07) / rows"),
    over="max(0.24, plant == 2 ? tall * 0.36 : 0)", loose=True, anchors=[anchor("edge", "hand", [0, "h", "dp / 2 + 0.1"], 180)], facts=[fact("soil", "Terra", "Soil", "iw * il * (h - 0.1) * 1000", "count")])

# ------------------------------------------------------------------ doghouse
board = dict(lo="i < rows ? y0 + i * rise_ : he + (i - rows) * peak_", hi="lo + (i < rows ? rise_ : peak_) - 0.003", whole="lo >= sp + r ? 1 : 0")
gable_x = lambda y: f"max(0.003, min(1, (yg - ({y})) / (yg - he)) * wb / 2)"  # half the gable's width at a height
hole_x = lambda y: f"(({y}) < sp ? r : sqrt(max(0, r * r - (({y}) - sp) * (({y}) - sp))))"  # half the arched door's
rungs = [f"lo + (hi - lo) * {q} / 3" for q in range(4)]
left_board = [[f"-{gable_x('lo')}", "lo"], *[[f"whole ? {gable_x(y)} : -{hole_x(y)}", y] for y in rungs], [f"-{gable_x('hi')}", "hi"]]  # above the arch it is the whole board
right_board = [[f"{hole_x('lo')}", "lo"], [gable_x("lo"), "lo"], [gable_x("hi"), "hi"], *[[hole_x(y), y] for y in reversed(rungs[1:])]]
doghouse = recipe("doghouse", "Doghouse", M + "from 60 x 70 cm for small dogs to 1.00 x 1.30 m for large ones, door 5 cm higher than the shoulder, floor raised 5 cm off the ground", ["w", "h", "deep"],
    [W(0.8, 0.5, 1.5), D(0.95, 0.6, 1.8), H(0.85, 0.55, 1.5), length("door", "Largura da porta", "Door width", 0.36, 0.2, 0.7), switch("bowl", "Pote de água", "Water bowl", True), switch("bed", "Almofada", "Cushion", True),
     WOOD("oak_natural", "Tábuas", "Boards"), stuff("trim", "Molduras", "Trim", "painted_white", "wood paint"), stuff("tile", "Telhado", "Roof", "roof_shingle", "roofing wood paint"), stuff("cloth", "Almofada", "Cushion", "cloth_petrol", "fabric", "bed")],
    [box(0.06, 0.055, "db - 0.06", [f"{side} * (wb / 2 - 0.09)", 0, "zh"], "wood", MID, count=2, round=0.004, grain="z"), box("wb - 0.036", 0.018, "db - 0.036", [0, "y0", "zh"], "wood", ALL, hide="left right front back", grain="x"),
     box(0.018, "rise_ - 0.003", "db - 0.036", [f"{side} * (wb / 2 - 0.009)", "y0 + rise_ * floor(i / 2)", "zh"], "wood", MID, count="rows * 2", round=0.003, grain="z"), box(0.018, "he - y0", "db - 0.036", [f"{side} * (wb / 2 - 0.009)", "y0", "zh"], "wood", FAR, count=2, hide="top bottom", grain="z"),
     prism(0.018, left_board, [0, 0, "zh + db / 2 - 0.009"], "wood", ALL, let=board, count="rows + peaks", grain="x"), prism(0.018, right_board, [0, 0, "zh + db / 2 - 0.009"], "wood", ALL, let=board, count="rows + peaks", when="!whole", grain="x"),
     prism(0.018, [[f"-{gable_x('lo')}", "lo"], [gable_x("lo"), "lo"], [gable_x("hi"), "hi"], [f"-{gable_x('hi')}", "hi"]], [0, 0, "zh - db / 2 + 0.009"], "wood", ALL, let=board, count="rows + peaks", grain="x"),
     # the arch of the door, its two jambs and a sill
     lathe([["r - 0.006", 0], ["r + 0.034", 0], ["r + 0.034", 0.014, 0.003], ["r - 0.006", 0.014, 0.003], ["r - 0.006", 0]], [0, "sp", "zh + db / 2 - 0.002"], "trim", MID, sweep=180, turn=[90, 0, 0]), box(0.04, "sp - y0 - 0.03", 0.014, [f"{side} * (r + 0.014)", "y0 + 0.03", "zh + db / 2 + 0.005"], "trim", MID, count=2, round=0.003, hide="top", grain="y"),
     box("2 * r + 0.08", 0.03, 0.03, [0, "y0 - 0.002", "zh + db / 2 + 0.002"], "trim", MID, round=0.004, grain="x"), box(0.022, "he - y0 - 0.004", 0.022, [f"{side} * (wb / 2 + 0.002)", "y0", f"zh + {fore} * (db / 2 + 0.002)"], "trim", MID, count=4, round=0.003, grain="y", hide="top"),
     gable_roof("w / 2", "h - 0.012", "slope_", "d - 0.024", "zh", "tile", thick="0.022"), chevron("w / 2 + 0.002", "slope_", 0.055, 0.014, [0, "h - 0.008", "zh + (i == 0 ? 1 : -1) * (d / 2 - 0.007)"], "trim", ALL, count=2, round=0.002), chevron(0.06, "slope_", 0.012, "d - 0.03", [0, "h", "zh"], "trim", MID, grain="z"),
     puff("wb - 0.1", 0.075, "db - 0.12", [0, "y0 + 0.017", "zh"], "cloth", MID, when="bed", round=0.03, crown=0.014, seam=0.004),
     lathe([[0, 0], [0.095, 0], [0.105, 0.012, 0.006], [0.09, 0.055, 0.004], [0.08, 0.055, 0.004], [0.068, 0.02, 0.006], [0, 0.018]], ["w / 2 - 0.16", 0, "deep / 2 - 0.115"], "ceramic_terracotta", MID, when="bowl"), cyl(0.0745, 0.004, ["w / 2 - 0.16", 0.038, "deep / 2 - 0.115"], "water", MID, when="bowl")],
    dict(deep="d + (bowl ? 0.27 : 0)", zh="bowl ? -0.135 : 0", wb="w - 0.1", db="d - 0.13", y0="0.055", slope_="min(33, atan2(h - 0.32, wb / 2))", yg="h - 0.012 - 0.022 / cos(slope_) - 0.001", he="yg - wb / 2 * tan(slope_)", rows="max(2, round((he - y0) / 0.095))", rise_="(he - y0) / rows", peaks="max(1, round((yg - he) / 0.095))", peak_="(yg - he) / peaks",
         r="min(min(door / 2, wb / 2 - 0.075), (yg - y0 - 0.06) * cos(slope_) - 0.05)", sp="clamp(he - r * 0.4, y0 + 0.06, min(he, yg - (r + 0.05) / cos(slope_)))"),
    clear=dict(front=0.4), anchors=[anchor("in", "lie", [0, "y0 + 0.09", "zh"], 0), anchor("drink", "stand", ["w / 2 - 0.16", 0, "deep / 2 + 0.25"], 180, when="bowl")], facts=[fact("inside", "Área interna", "Inside area", "(wb - 0.04) * (db - 0.04)", "m2")])

# ------------------------------------------------------------------ bird bath
bird_bath = recipe("bird_bath", "Bird bath", M + "bowl of 40 to 60 cm with 3 to 5 cm of water, pedestal of 60 to 90 cm", ["w", "h + (bird ? 0.1 : 0)", "w"],
    [length("w", "Diâmetro da bacia", "Basin diameter", 0.56, 0.36, 0.95, "r"), H(0.8, 0.4, 1.2, "Altura da borda", "Rim height"), choice("form", "Pedestal", "Pedestal", "turned", ("turned", "Torneado", "Turned"), ("fluted", "Coluna canelada", "Fluted column"), ("pebbles", "Pedras empilhadas", "Stacked stones")),
     switch("bird", "Passarinho", "Bird", True), STONE("concrete_fair", "Pedestal", "Pedestal"), stuff("bowl", "Bacia", "Basin", "concrete_fair", "stone ceramic metal clay"), stuff("plume", "Passarinho", "Bird", "flower_yellow", "flower paint", "bird")],
    [box("ft * 2", 0.05, "ft * 2", [0, 0, 0], "stone", ALL, when="form < 2", round=0.008),
     lathe([["ft * 0.86", 0], ["ft * 0.92", 0.012, 0, 0.012], ["ft * 0.86", 0.045], ["ft * 0.62", 0.06, 0, -0.014], ["ft * 0.36", "0.06 + (tall - 0.06) * 0.2"], ["ft * 0.42", "0.06 + (tall - 0.06) * 0.23", 0, "ft * 0.12"], ["ft * 0.26", "0.06 + (tall - 0.06) * 0.72"], ["ft * 0.4", "0.06 + (tall - 0.06) * 0.76", 0, 0.008], ["ft * 0.4", "0.06 + (tall - 0.06) * 0.82"], ["ft * 0.3", "0.06 + (tall - 0.06) * 0.86", 0, -0.01], ["ft * 0.62", "tall"]], [0, 0.05, 0], "stone", MID, when="form == 0"),
     lathe([["ft * 0.86", 0], ["ft * 0.9", 0.012, 0, 0.01], ["ft * 0.84", 0.04], ["ft * 0.62", 0.055], ["ft * 0.56", "tall - 0.05"], ["ft * 0.74", "tall - 0.035", 0, 0.006], ["ft * 0.74", "tall - 0.008"], ["ft * 0.6", "tall"]], [0, 0.05, 0], "stone", MID, when="form == 1"),
     lathe([["ft * 0.86", 0], ["ft * 0.45", "tall * 0.2"], ["ft * 0.4", "tall"]], [0, 0.05, 0], "stone", FAR, when="form < 2"), lathe([["ft * 0.5", 0], ["w / 2", "rim - 0.02"], ["w / 2", "rim"], [0, "rim - 0.02"]], [0, "h - rim", 0], "bowl", FAR),
     bar(0.007, [[0, 0.115, 0], [0, "tall - 0.012", 0]], ["ft * 0.585 * cos(i * 30)", 0, "ft * 0.585 * sin(i * 30)"], "stone", NEAR, count="form == 1 ? 12 : 0", turn=[0, "-i * 30", 0]),
     puff("ft * 2 * (1 - 0.055 * i) * (0.92 + 0.16 * rand(i * 3))", "each * 1.14", "ft * 2 * (1 - 0.055 * i) * (0.86 + 0.14 * rand(i * 3 + 1))", ["(rand(i * 3 + 2) - 0.5) * 0.02", "each * i - (i > 0 ? each * 0.07 : 0)", "(rand(i * 3 + 4) - 0.5) * 0.02"], ["granite_grey", "stone", "granite_beige"], ALL, count="form == 2 ? stones : 0", round="each * 0.44", crown="each * 0.16", turn=[0, "rand(i * 3 + 5) * 180", 0]),
     lathe([[0, 0], [0.07, 0], ["ft * 0.62 + 0.01", 0.004, 0, "w * 0.05"], ["w / 2 - 0.006", "rim - 0.028"], ["w / 2", "rim - 0.022", 0.004], ["w / 2", "rim", 0.007], ["w / 2 - 0.032", "rim", 0.007], ["w / 2 - 0.05", "rim - 0.014", 0, "-w * 0.035"], [0, 0.028]], [0, "h - rim", 0], "bowl", MID),
     cyl("w / 2 - 0.046", 0.002, [0, "h - 0.018", 0], "water", ALL),
     # a small bird on the rim, leaning over the water: body, head, beak, tail, wings and legs
     lathe([[0, 0], [0.009, 0.008], [0.021, 0.034, 0, 0.003], [0.02, 0.058, 0, 0.003], [0, 0.08]], ["bx + 0.028", "h + 0.026", "bz"], "plume", MID, when="bird", turn=[0, 0, 52]), ball(0.0165, ["bx - 0.036", "h + 0.079", "bz"], "plume", MID, when="bird"),
     cyl(0.0048, 0.016, ["bx - 0.057", "h + 0.069", "bz"], "brass", NEAR, top=0.0008, when="bird", turn=[0, 0, 100]), ball(0.0026, ["bx - 0.044", "h + 0.084", "bz + (i == 0 ? -1 : 1) * 0.0135"], "iron_black", NEAR, count=2, when="bird"),
     box(0.05, 0.004, 0.016, ["bx + 0.045", "h + 0.018", "bz"], "lacquer_graphite", NEAR, when="bird", turn=[0, 0, -32], round=0.001), prism(0.005, [[-0.022, -0.008, 0.006], [0.03, -0.004, 0.001], [-0.018, 0.014, 0.008]], ["bx + 0.002", "h + 0.051", "bz + (i == 0 ? -1 : 1) * 0.0195"], "lacquer_graphite", NEAR, count=2, when="bird", turn=[0, 0, -34]),
     bar(0.0014, [[0, 0, 0], [0.003, 0.034, 0]], ["bx", "h - 0.001", "bz + (i == 0 ? -1 : 1) * 0.008"], "brass", NEAR, count=2, when="bird")],
    dict(rim="clamp(w * 0.16, 0.07, 0.12)", tall="h - rim - (form < 2 ? 0.05 : 0)", ft="clamp(w * 0.28, 0.12, 0.2)", stones="max(3, round(tall / 0.1))", each="tall / stones", bx="(w / 2 - 0.016) * cos(24)", bz="(w / 2 - 0.016) * sin(24)"),
    over=0.045, anchors=[anchor("water", "water", [0, "h - 0.02", 0], 0), anchor("look", "stand", [0, 0, "w / 2 + 0.5"], 180)], facts=[fact("litres", "Litros de água", "Litres of water", "3.1416 * (w / 2 - 0.05) * (w / 2 - 0.05) * 0.03 * 1000", "count")])

# ------------------------------------------------------------------ statue
ring_line = [[f"cos({a}) * rt", f"sin({a}) * rt"] for a in range(0, 361, 36)]  # the section of a ring
torus = lambda radius: [[f"{radius} + {x}", y] for x, y in ring_line]


def band_at(q, way):  # an edge of the twisted ribbon after q of its bands: wide in the middle, narrower at both ends
    wide = f"{way} * wide * (0.62 + 0.38 * sin(180 * ({q}) / bands))"
    return [f"{wide} * cos(({q}) * twist / bands)", f"tall * ({q}) / bands", f"{wide} * sin(({q}) * twist / bands)"]


statue = recipe("statue", "Statue", M + "garden pieces of 60 cm to 1.60 m on a pedestal of 40 cm to 1.00 m; original shapes, not modelled on any existing work", ["max(pw + 0.1, reach)", "h", "max(pw + 0.1, reach)"],
    [length("pw", "Largura do pedestal", "Plinth width", 0.5, 0.3, 1.2, "r"), H(1.8, 0.8, 4, "Altura total", "Overall height"), length("ph", "Altura do pedestal", "Plinth height", 0.7, 0.3, 1.6, "y", at=[0, 0, 0]),
     choice("form", "Peça", "Piece", "rings", ("rings", "Anéis entrelaçados", "Interlocked rings"), ("ribbon", "Fita torcida", "Twisted ribbon"), ("sphere", "Esfera", "Sphere"), ("obelisk", "Obelisco", "Obelisk"), ("urn", "Urna", "Urn"), ("owl", "Coruja", "Owl")),
     count("hoops", "Anéis", "Rings", 4, 2, 7, "form == 0"), angle("twist", "Torção", "Twist", 270, 0, 720, "form == 1", 15), stuff("art", "Peça", "Piece", "brass", "metal stone wood paint clay"), STONE("granite_grey", "Pedestal", "Plinth")],
    [box("pw + 0.1", 0.06, "pw + 0.1", [0, 0, 0], "stone", ALL, round=0.008), box("pw + 0.05", 0.035, "pw + 0.05", [0, 0.06, 0], "stone", MID, round=0.01), box("pw", "pe - 0.165", "pw", [0, 0.095, 0], "stone", ALL, round=0.006), box("pw + 0.045", 0.025, "pw + 0.045", [0, "pe - 0.07", 0], "stone", MID, round=0.008), box("pw + 0.08", 0.045, "pw + 0.08", [0, "pe - 0.045", 0], "stone", ALL, round=0.01),
     # rings that share one leaning axle, each one just inside the last, and one more round their middle
     on_form(0, cyl("rt * 3.2", 0.02, [0, "pe", 0], "art", MID, round=0.004), cyl("rt * 1.5", "foot - 0.02", [0, "pe + 0.02", 0], "art", ALL, top="rt * 1.1"),
             part("lathe", "art", MID, [0, "yc", 0], points=torus("(big - 2.04 * rt * i)"), count="hoops - 1", turn=[90, "180 * i / max(1, hoops - 1) + 20", 23]), part("lathe", "art", MID, [0, "yc", 0], points=torus("big"), turn=[0, 0, 23]),
             tube("rt", [[f"big * cos({a})", 0, f"big * sin({a})"] for a in [*range(0, 360, 30), 0]], [0, "yc", 0], "art", FAR, count=3, turn=["i > 0 ? 90 : 0", "i * 90 + 20", 23]),
             tube("rt * 0.55", [["(big + 0.05) * sin(23)", "-(big + 0.05) * cos(23)", 0], ["-(big + 0.05) * sin(23)", "(big + 0.05) * cos(23)", 0]], [0, "yc", 0], "art", MID), ball("rt * 2.6", [0, "yc", 0], "art", MID)),
     on_form(1, sheet("0.03 + 0.012 * tall", [band_at("i", -1), band_at("i", 1), band_at("i + 1", 1), band_at("i + 1", -1)], [0, "pe", 0], "art", ALL, sag=0, count="bands")),
     on_form(2, cyl("ra * 0.42", 0.05, [0, "pe", 0], "art", ALL, top="ra * 0.34", round=0.006), lathe([[0, "-ra", 0, "ra"], [0, "ra"]], [0, "h - ra", 0], "art", ALL)),
     on_form(3, box("wide * 2 + 0.05", 0.04, "wide * 2 + 0.05", [0, "pe", 0], "art", ALL, round=0.006), box("wide * 2", "tall - 0.04 - wide * 1.3", "wide * 2", [0, "pe + 0.04", 0], "art", ALL, turn=[180, 0, 0], taper=0.7, round=0.004, grain="y"), box("wide * 1.4", "wide * 1.3", "wide * 1.4", [0, "h - wide * 1.3", 0], "art", ALL, turn=[180, 0, 0], taper=0.02, grain="y")),
     on_form(4, lathe([["ra * 0.62", 0], ["ra * 0.62", "0.05 * tall"], ["ra * 0.3", "0.09 * tall", 0, "-0.02 * tall"], ["ra * 0.2", "0.17 * tall"], ["ra * 0.28", "0.2 * tall", 0, "0.006 * tall"], ["ra * 0.28", "0.225 * tall"], ["ra * 0.96", "0.55 * tall", 0, "ra * 0.16"], ["ra * 0.92", "0.66 * tall", 0, "ra * 0.05"], ["ra * 0.6", "0.75 * tall", 0, "-ra * 0.06"], ["ra * 0.78", "0.82 * tall", 0, "-ra * 0.05"], ["ra * 0.8", "0.845 * tall"], ["ra * 0.6", "0.86 * tall"], ["ra * 0.16", "0.945 * tall", 0, "ra * 0.1"], ["ra * 0.14", "0.955 * tall"], [0, "tall", 0, "0.022 * tall"]], [0, "pe", 0], "art", MID), lathe([["ra * 0.6", 0], ["ra * 0.24", "0.2 * tall"], ["ra", "0.6 * tall"], ["ra * 0.8", "0.84 * tall"], [0, "tall"]], [0, "pe", 0], "art", FAR),
             tube("max(0.008, ra * 0.07)", [["ra * 0.88", "0.6 * tall", 0], ["ra * 1.24", "0.66 * tall", 0], ["ra * 1.14", "0.8 * tall", 0], ["ra * 0.72", "0.8 * tall", 0]], [0, "pe", 0], "art", MID, bend="ra * 0.18", count=2, turn=[0, "180 * i", 0])),
     # an owl of simple volumes: an egg, two wings, eyes in their discs, a beak and two ears, on a short log
     on_form(5, cyl("ra * 0.72", "0.1 * tall", [0, "pe", 0], "stone", ALL, round=0.008), lathe([["ra * 0.46", 0], ["ra * 0.92", "0.32 * bird_", 0, "ra * 0.1"], ["ra * 0.8", "0.66 * bird_", 0, "ra * 0.05"], ["ra * 0.84", "0.78 * bird_", 0, "ra * 0.05"], [0, "0.97 * bird_", 0, "ra * 0.24"]], [0, "by", 0], "art", MID), lathe([["ra * 0.5", 0], ["ra * 1.05", "0.35 * bird_"], ["ra * 0.95", "0.8 * bird_"], [0, "bird_"]], [0, "by", 0], "art", FAR),
             puff("ra * 0.34", "0.6 * bird_", "ra * 1.24", [f"{side} * ra * 0.86", "by + 0.1 * bird_", "-ra * 0.12"], "art", MID, count=2, round="ra * 0.15", crown="ra * 0.05", turn=[8, 0, f"{side} * -5"]),
             cyl("ra * 0.36", "ra * 0.12", [f"{side} * ra * 0.33", "by + 0.755 * bird_ - ra * 0.06", "ra * 0.76"], "art", MID, count=2, turn=[82, f"{side} * 16", 0], round="ra * 0.03"), ball("ra * 0.17", [f"{side} * ra * 0.345", "by + 0.757 * bird_", "ra * 0.79"], "stone", MID, count=2),
             cyl("ra * 0.13", "ra * 0.34", [0, "by + 0.68 * bird_ - ra * 0.17", "ra * 0.92"], "art", MID, top="ra * 0.012", turn=[158, 0, 0]), cyl("ra * 0.17", "ra * 0.46", [f"{side} * ra * 0.44", "by + 0.88 * bird_ - ra * 0.16", "ra * 0.16"], "art", MID, top="ra * 0.015", count=2, turn=[8, 0, f"{side} * -20"]),
             lathe([["ra * 0.14", 0], ["ra * 0.2", "ra * 0.06"], [0, "ra * 0.2"]], [f"{side} * ra * 0.26 + (floor(i / 2) - 1) * ra * 0.13", "by - ra * 0.03", "ra * 0.62"], "art", NEAR, count=6))],
    dict(ra="form == 2 ? min((h - min(ph, h - 0.35)) / 2 - 0.02, pw * 0.7) : min((h - min(ph, h - 0.35)) * 0.36, pw * 0.66)", pe="form == 2 ? h - 2 * ra - 0.03 : max(min(ph, h - 0.35), form > 3 ? h - 3.5 * ra : 0)", tall="h - pe", rt="clamp(tall * 0.016, 0.009, 0.03)", foot="tall * 0.16", big="(tall - foot - 0.05 - rt) / 2", yc="h - big - rt - 0.045", bands="max(4, ceil(twist / 24))", wide="min(pw * 0.42, tall * 0.18)",
         by="pe + 0.1 * tall - 0.004", bird_="0.9 * tall", reach="form == 0 ? 2 * (big + rt) : form == 2 ? 2 * ra : form == 4 ? 2.7 * ra : form == 5 ? 2.26 * ra : 0"),
    loose=True, over=0.05, anchors=[anchor("look", "stand", [0, 0, "max(pw / 2 + 0.05, reach / 2) + 0.9"], 180)], facts=[fact("piece", "Altura da peça", "Height of the piece", "tall", "m")])

# ------------------------------------------------------------------ fountain
lip = dict(k="floor(i / threads)", a="360 * (i % threads + 0.5 * (k % 2)) / threads", yk="top_y - drop * k", low_="k == tiers - 1 ? curb - 0.077 : yk - drop - 0.012", rk="r_top * pow(grow, k)", out="min(0.05, rk * 0.22)")
fountain_basin = dict(yk="top_y - drop * i", rk="r_top * pow(grow, i)", db_="0.035 + rk * 0.24")
garden_fountain = recipe("garden_fountain", "Garden fountain", M + "basin of 1.20 to 3.00 m with the rim at 35-45 cm (serves as a bench), bowls of decreasing radius, water depth of 15 to 25 cm; submersible pump of 1,000 to 3,000 l/h", ["w", "h", "form == 0 ? w : deep"],
    [length("w", "Largura ou diâmetro", "Width or diameter", 1.7, 0.9, 4, "r"), H(1.75, 1, 3.5), choice("form", "Forma", "Shape", "tiers", ("tiers", "Taças empilhadas", "Tiers"), ("wall", "Painel com bicas", "Wall with spouts")), count("tiers", "Taças", "Basins", 2, 1, 4, "form == 0"),
     length("curb", "Altura do tanque", "Pool height", 0.38, 0.2, 0.55, "y", at=["form == 0 ? w / 2 : 0", 0, 0], still="floor"), ratio("flow", "Volume de água", "Water flow", 0.6, 0), switch("lamps", "Luz no tanque", "Pool lights", True), STONE("concrete_fair", "Pedra", "Stone"), stuff("lining", "Revestimento", "Lining", "tile_sea", "tile stone ceramic")],
    [on_form(0,
        lathe([[0, 0], ["w / 2 - 0.03", 0], ["w / 2 - 0.03", 0.05], ["w / 2 - 0.05", 0.062], ["w / 2 - 0.05", "curb - 0.075"], ["w / 2", "curb - 0.05"], ["w / 2", "curb - 0.012"], ["w / 2 - 0.012", "curb"], ["w / 2 - 0.138", "curb"], ["w / 2 - 0.15", "curb - 0.012"], ["w / 2 - 0.15", "curb - 0.05"], ["w / 2 - 0.13", "curb - 0.05"]], [0, 0, 0], "stone", ALL),
        lathe([["w / 2 - 0.13", "curb - 0.05"], ["w / 2 - 0.13", 0.06], [0, 0.055]], [0, 0, 0], "lining", MID), cyl("w / 2 - 0.131", 0.003, [0, "curb - 0.08", 0], "water", ALL),
        # the shaft between one basin and the next
        lathe([["rs", 0], ["rs", "seg * 0.05"], ["rs * 0.56", "seg * 0.16"], ["rs * 0.52", "seg * 0.24"], ["rs * 0.74", "seg * 0.44"], ["rs * 0.7", "seg * 0.58"], ["rs * 0.5", "seg * 0.8"], ["rs * 0.66", "seg * 0.88"], ["rs * 0.9", "seg"]], [0, "foot_y", 0], "stone", NEAR, let=dict(**fountain_basin, foot_y="i == tiers - 1 ? 0.05 : yk - drop - 0.02", seg="yk - db_ - foot_y + 0.012", rs="0.05 + rk * 0.2"), count="tiers"),
        cyl("0.04 + w * 0.04", "top_y - 0.05", [0, 0.05, 0], "stone", FROM_MID, top="0.03 + r_top * 0.1"), lathe([["rk * 0.3", 0], ["rk", "db_ - 0.02"], ["rk", "db_"], [0, "db_ - 0.06"]], [0, "yk - db_", 0], "stone", FROM_MID, let=fountain_basin, count="tiers"),
        lathe([["rk * 0.24", 0], ["rk * 0.3", "db_ * 0.1"], ["rk * 0.72", "db_ * 0.32"], ["rk - 0.008", "db_ - 0.026"], ["rk", "db_ - 0.022"], ["rk", "db_"], ["rk - 0.026", "db_ - 0.002"], ["rk * 0.6", "db_ * 0.6"], [0, "db_ * 0.5"]], [0, "yk - db_", 0], "stone", NEAR, let=fountain_basin, count="tiers"),
        cyl("rk - 0.042", 0.003, [0, "yk - 0.014", 0], "water", MID, let=fountain_basin, count="tiers"),
        lathe([["r_top * 0.3", 0], ["r_top * 0.32", 0.014], ["r_top * 0.15", 0.03], ["r_top * 0.24", "0.48 * tip"], ["r_top * 0.1", "0.8 * tip"], ["r_top * 0.08", "tip"], [0, "tip"]], [0, "top_y - 0.02", 0], "stone", NEAR),
        # threads of water over each lip, beads that run down them, and foam where they land
        bar("0.0022 + 0.0016 * rand(i * 3)", [["rk - 0.02", "yk - 0.006", 0], ["rk + 0.004", "yk + 0.005", 0], ["rk + out * 0.8", "yk - 0.06", 0], ["rk + out", "low_", 0]], [0, 0, 0], "water_foam", MID, let=lip, count="flow > 0 ? tiers * threads : 0", turn=[0, "a", 0]),
        box("0.009 + 0.004 * rand(i * 5)", "drip * 0.42", "0.009 + 0.004 * rand(i * 5)", ["(rk + out) * cos(a)", "yk - 0.06 - drip * (f + 1)", "-(rk + out) * sin(a)"], "water_foam", NEAR, let=dict(p="floor(i / beads)", f="i % beads", k="floor(p / threads)", a="360 * (p % threads + 0.5 * (k % 2)) / threads", yk="top_y - drop * k", rk="r_top * pow(grow, k)", out="min(0.05, rk * 0.22)"), taper=0.35, turn=[180, 0, 0], hide="top bottom", count="flow > 0 ? min(300, tiers * threads * beads) : 0", moves="water"),
        lathe([["0.016 + 0.008 * rand(i * 3 + 1)", 0], [0, 0.006]], ["(rk + out) * cos(a)", "low_", "-(rk + out) * sin(a)"], "water_foam", MID, let=lip, count="flow > 0 ? tiers * threads : 0"),
        bar("0.002 + 0.0015 * flow", [[0, 0, 0], [0.012, "jet * 0.7", 0], ["r_top * 0.15", "jet * 0.96", 0], ["r_top * 0.29", "jet", 0], ["r_top * 0.43", "jet * 0.8", 0], ["r_top * 0.52", "jet * 0.3", 0], ["r_top * 0.56", "-tip", 0]], [0, "top_y - 0.02 + tip", 0], "water_foam", MID, count="flow > 0 ? 6 : 0", turn=[0, "60 * i", 0])),
     on_form(1,
        # a framed panel, a trough at its foot, and one spout every 60 cm
        box("w - 0.1", "h - 0.1", 0.12, [0, 0, "-deep / 2 + 0.1"], "stone", ALL, round=0.006), box("w - 0.44", "h - curb - 0.32", 0.012, [0, "curb + 0.08", "-deep / 2 + 0.165"], "lining", ALL, hide="back"),
        box(0.16, "h - 0.101", 0.17, [f"{side} * (w / 2 - 0.12)", 0, "-deep / 2 + 0.11"], "stone", ALL, count=2, round=0.008, grain="y"), box("w - 0.02", 0.05, 0.22, [0, "h - 0.12", "-deep / 2 + 0.12"], "stone", ALL, round=0.008), box("w", 0.072, 0.24, [0, "h - 0.072", "-deep / 2 + 0.12"], "stone", ALL, round=0.012),
        box("w - 0.02", "curb - 0.05", 0.1, [0, 0, "deep / 2 - 0.07"], "stone", ALL, round=0.008), box(0.1, "curb - 0.051", "deep - 0.32", [f"{side} * (w / 2 - 0.0608)", 0, 0.045], "stone", ALL, count=2, hide="front back"), box("w", 0.05, 0.16, [0, "curb - 0.05", "deep / 2 - 0.08"], "stone", ALL, round=0.012), box(0.16, 0.0495, "deep - 0.36", [f"{side} * (w / 2 - 0.08)", "curb - 0.05", 0.02], "stone", ALL, count=2, round=0.01, hide="front back"),
        box("w - 0.2", 0.02, "deep - 0.3", [0, 0.04, 0.02], "lining", MID, hide="left right front back bottom"), box("w - 0.215", 0.003, "deep - 0.27", [0, "curb - 0.085", 0.01], "water", ALL, hide="left right front back"),
        lathe([[0.075, 0], [0.08, 0.008, 0.003], [0.055, 0.014], [0.05, 0.022, 0, 0.004], [0.02, 0.03], [0, 0.03]], ["sx_", "sy_", "-deep / 2 + 0.17"], "brass", MID, let=dict(sx_="(i - (spouts - 1) / 2) * w_s", sy_="spout_y"), count="spouts", turn=[90, 0, 0]),
        tube(0.014, [[0, 0, 0], [0, 0.006, 0.09], [0, -0.02, 0.125]], ["(i - (spouts - 1) / 2) * w_s", "spout_y", "-deep / 2 + 0.18"], "brass", MID, count="spouts", bend=0.05),
        tube("0.004 + 0.007 * flow", [[0, 0, 0], [0, -0.06, 0.028], [0, "(curb - 0.09 - spout_y) * 0.5", 0.065], [0, "curb - 0.09 - spout_y + 0.02", 0.085]], ["(i - (spouts - 1) / 2) * w_s", "spout_y - 0.018", "-deep / 2 + 0.305"], "water_foam", MID, count="flow > 0 ? spouts : 0", bend=0.2),
        lathe([[0.012, 0], ["0.035 + 0.05 * flow", 0], [0.016, 0.012]], ["(i - (spouts - 1) / 2) * w_s", "curb - 0.0825", "-deep / 2 + 0.39"], "water_foam", MID, count="flow > 0 ? spouts : 0")),
     cyl(0.045, 0.03, ["form == 0 ? (w / 2 - 0.2) * cos(i * 120 + 30) : (i - 1) * (w - 0.6) / 2", 0.06, "form == 0 ? (w / 2 - 0.2) * sin(i * 120 + 30) : 0.02"], "steel_brushed", NEAR, count="lamps ? 3 : 0"), cyl(0.034, 0.004, ["form == 0 ? (w / 2 - 0.2) * cos(i * 120 + 30) : (i - 1) * (w - 0.6) / 2", 0.09, "form == 0 ? (w / 2 - 0.2) * sin(i * 120 + 30) : 0.02"], "bulb_warm", NEAR, count="lamps ? 3 : 0")],
    dict(deep="clamp(w * 0.5, 0.6, 1.1)", tip="0.12", top_y="h - tip - 0.13", jet="h - top_y - tip + 0.012", drop="(top_y - curb) / tiers * (tiers > 1 ? 0.92 : 0)", grow="tiers > 1 ? pow(2.7, 1 / max(1, tiers - 1)) : 1", r_top="tiers > 1 ? w * 0.11 : w * 0.25", threads="round(5 + 6 * flow)", drip="0.18", beads="clamp(floor((drop > 0 ? drop : top_y - curb) / drip) - 1, 1, 6)",
         spouts="max(1, round((w - 0.5) / 0.6))", w_s="(w - 0.44) / spouts", spout_y="curb + (h - curb - 0.24) * 0.62"),
    over=0.03, clear=dict(front=0.6), moving=[dict(id="water", name=two("Água", "Water"), kind="slide", axis=[0, -1, 0], each="form == 0 && flow > 0 ? 1 : 0", open="drip", seconds=0.22, loop=True)],
    lights=[dict(at=["form == 0 ? (w / 2 - 0.2) * cos(i * 120 + 30) : (i - 1) * (w - 0.6) / 2", 0.16, "form == 0 ? (w / 2 - 0.2) * sin(i * 120 + 30) : 0.02"], count=3, lumens=300, kelvin=3000, when="lamps")],
    anchors=[anchor("curb", "sit", ["form == 0 ? (w / 2 - 0.1) * sin(i * 90 + 45) : (i - 1.5) * w / 4.6", "curb", "form == 0 ? (w / 2 - 0.1) * cos(i * 90 + 45) : deep / 2 - 0.08"], "form == 0 ? i * 90 + 45 : 0", count=4), anchor("water", "water", [0, "curb - 0.08", "form == 0 ? w / 2 - 0.2 : 0.1"], 0)],
    facts=[fact("litres", "Litros de água", "Litres of water", "form == 0 ? 3.1416 * (w / 2 - 0.13) * (w / 2 - 0.13) * (curb - 0.14) * 1000 : (w - 0.2) * (deep - 0.3) * (curb - 0.14) * 1000", "count")])

# ------------------------------------------------------------------ garden swing
FRAME = lambda d="timber": choice("frame", "Estrutura", "Frame", d, ("timber", "Madeira", "Timber"), ("steel", "Tubo de aço", "Steel tube"))
seat_x = "(k - (seats_ - 1) / 2) * gap_"
garden_swing = recipe("garden_swing", "Garden swing", M + "crossbeam at 2.20-2.50 m, seat of 45 x 20 cm at 45-50 cm above the ground, 60 cm between swings and 45 cm to the frame, legs splayed 20 degrees", ["w", "h", "d"],
    [W(3, 1.4, 5), D(2, 1.2, 2.8), H(2.4, 1.8, 3.2), count("seats", "Balanços", "Swings", 2, 1, 4), FRAME(), choice("kind", "Assento", "Seat", "plank", ("plank", "Tábua", "Plank"), ("belt", "Cinta de borracha", "Rubber belt"), ("tyre", "Pneu", "Tyre")),
     choice("hang", "Suspensão", "Hung by", "rope", ("rope", "Corda", "Rope"), ("chain", "Corrente", "Chain"), when="kind < 2"), stuff("body", "Estrutura", "Frame", "oak_natural", "wood paint metal"), stuff("seat", "Assento", "Seat", "lacquer_terracotta", "wood paint", "kind == 0")],
    [# timber: a squared beam on two trestles, with ties, plates and pads
     on_form(0, box("w", 0.13, 0.09, [0, "h - 0.13", 0], "body", ALL, round=0.006, grain="x"), bar(0.042, [[0, 0.024, "(i < 2 ? 1 : -1) * (d / 2 - 0.06)"], [0, "h - 0.16", "(i < 2 ? 1 : -1) * 0.062"]], [f"{side} * ex", 0, 0], "body", ALL, count=4),
             box(0.05, 0.09, "2 * leg_z - 0.05", [f"{side} * ex", "tie", 0], "body", MID, count=2, round=0.004, grain="z"), box(0.006, 0.17, 0.2, [f"{side} * ex + (i < 2 ? -1 : 1) * 0.0465", "h - 0.27", 0], "iron_black", MID, count=4, round=0.002),
             cyl(0.009, 0.108, [f"{side} * ex", "(i < 2 ? h - 0.17 : h - 0.24) - 0.054", "(i < 2 ? 0 : 0.055)"], "steel_brushed", NEAR, count=4, turn=[0, 0, 90]), by="frame"),
     on_form(1, tube(0.034, [["-w / 2 + 0.034", 0, 0], ["w / 2 - 0.034", 0, 0]], [0, "h - 0.036", 0], "body", ALL), tube(0.026, [[0, 0.016, "d / 2 - 0.05"], [0, "h - 0.05", 0.012], [0, "h - 0.05", -0.012], [0, 0.016, "0.05 - d / 2"]], [f"{side} * ex", 0, 0], "body", ALL, count=2, bend=0.06),
             tube(0.017, [[0, "tie + 0.04", "-leg_z"], [0, "tie + 0.04", "leg_z"]], [f"{side} * ex", 0, 0], "body", MID, count=2), cyl(0.036, 0.07, [f"{side} * ex", "h - 0.071", 0], "body", NEAR, count=2, turn=[0, 0, 90], round=0.004), by="frame"),
     box(0.2, 0.03, 0.2, [f"{side} * ex", 0, f"{fore} * (d / 2 - 0.1)"], "concrete_fair", MID, count=4, round=0.006),
     # an eye under the beam for each rope, and the ropes or chains
     cyl(0.008, 0.05, [f"{seat_x} + (kind == 2 ? 0 : (i % 2 == 0 ? -1 : 1) * half)", "yh - 0.012", 0], "steel_brushed", NEAR, let=dict(k="kind == 2 ? i : floor(i / 2)"), count="ropes * seats_"),
     tube(0.0085, [[0, "yh", 0], [0, "kind == 2 ? low + 2 * rt_ - 0.06 : kind == 1 ? low + 0.1 : low - 0.012", 0]], [f"{seat_x} + (kind == 2 ? 0 : (i % 2 == 0 ? -1 : 1) * half)", 0, 0], "rope_sisal", ALL, let=dict(k="kind == 2 ? i : floor(i / 2)"), count="kind == 2 || hang == 0 ? ropes * seats_ : 0", moves="seat"),
     chains("2 * seats_", "(floor(k / 2) - (seats_ - 1) / 2) * gap_ + (k % 2 == 0 ? -1 : 1) * half", ("yh", 0), ("kind == 1 ? low + 0.09 : low + 0.035", 0), "steel_brushed", "seat", "round((yh - low) / 0.048)", when="kind < 2 && hang == 1"),
     box("2 * half + 0.1", 0.032, 0.2, ["(i - (seats_ - 1) / 2) * gap_", "low", 0], "seat", ALL, count="kind == 0 ? seats_ : 0", round=0.007, grain="x", moves="seat"),
     ball(0.021, ["(floor(i / 2) - (seats_ - 1) / 2) * gap_ + (i % 2 == 0 ? -1 : 1) * half", "low - 0.016", 0], "rope_sisal", NEAR, count="kind == 0 && hang == 0 ? 2 * seats_ : 0", moves="seat"), cyl(0.018, 0.012, ["(floor(i / 2) - (seats_ - 1) / 2) * gap_ + (i % 2 == 0 ? -1 : 1) * half", "low + 0.031", 0], "steel_brushed", NEAR, count="kind == 0 && hang == 1 ? 2 * seats_ : 0", moves="seat"),
     tube(0.08, [["-half", 0.1, 0], ["-half * 0.86", 0.025, 0], ["-half * 0.4", 0, 0], ["half * 0.4", 0, 0], ["half * 0.86", 0.025, 0], ["half", 0.1, 0]], ["(i - (seats_ - 1) / 2) * gap_", "low", 0], "rubber", ALL, count="kind == 1 ? seats_ : 0", section="flat", thick=0.009, bend=0.1, moves="seat"),
     box(0.05, 0.05, 0.012, ["(floor(i / 2) - (seats_ - 1) / 2) * gap_ + (i % 2 == 0 ? -1 : 1) * half", "low + 0.075", 0], "steel_brushed", NEAR, count="kind == 1 ? 2 * seats_ : 0", round=0.002, moves="seat"),
     lathe([["rt_ * 0.52", -0.06], ["rt_ * 0.62", -0.082], ["rt_ * 0.92", -0.078], ["rt_", -0.05], ["rt_", 0.05], ["rt_ * 0.92", 0.078], ["rt_ * 0.62", 0.082], ["rt_ * 0.52", 0.06], ["rt_ * 0.7", 0.055], ["rt_ * 0.7", -0.055], ["rt_ * 0.52", -0.06]], ["(i - (seats_ - 1) / 2) * gap_", "low + rt_", 0], "rubber", ALL, count="kind == 2 ? seats_ : 0", turn=[90, 0, 0], moves="seat"),
     box(0.03, "rt_ * 0.4 + 0.02", 0.18, ["(i - (seats_ - 1) / 2) * gap_", "low + rt_ * 1.62 - 0.01", 0], "rope_sisal", NEAR, count="kind == 2 ? seats_ : 0", round=0.008, moves="seat")],
    dict(ex="w / 2 - (frame == 0 ? 0.16 : 0.12)", seats_="min(seats, max(1, floor((w - 0.55) / (kind == 2 ? 0.75 : 0.62))))", gap_="(w - 0.55) / seats_", half="0.2", ropes="kind == 2 ? 1 : 2", low="kind == 2 ? 0.32 : 0.46", rt_="0.3", yh="h - (frame == 0 ? 0.13 : 0.07)", tie="h * 0.34", leg_z="lerp(d / 2 - 0.05, 0.05, (tie + 0.045) / (h - 0.14))"),
    clear=dict(front=1.2, back=1.2), moving=[sway("seat", "Balanços (duplo clique move um)", "Swings (double click moves one)", "seats_", [0, "yh", 0], "i % 2 == 0 ? 28 : -24")],
    anchors=[anchor("seat", "sit", ["(i - (seats_ - 1) / 2) * gap_", "kind == 2 ? 0.45 : low + 0.032", 0], 0, count="seats_"), anchor("push", "stand", ["(i - (seats_ - 1) / 2) * gap_", 0, -0.8], 0, count="seats_")], facts=[fact("places", "Balanços", "Swings", "seats_"), fact("gap", "Entre um e outro", "Between swings", "gap_", "m")])

# ------------------------------------------------------------------ porch swing
porch_swing = recipe("porch_swing", "Porch swing", M + "seat of 1.20 to 1.80 m at 43-46 cm above the floor, 50 cm deep, backrest of 50 cm tilted 12 degrees, 8 cm clear to the frame", ["w", "h", "d"],
    [W(2, 1.3, 3), D(1.35, 1.1, 1.9), H(2.1, 1.8, 2.6), switch("canopy", "Toldo", "Canopy", True), switch("soft", "Almofadas", "Cushions", True), WOOD("teak", "Madeira", "Timber"), METAL("steel_brushed", "Correntes", "Chains", k="metal paint"), stuff("cloth", "Tecido", "Fabric", "cloth_sand", "fabric", "canopy || soft")],
    [box("w", 0.13, 0.08, [0, "yb - 0.13", 0], "wood", ALL, round=0.006, grain="x"), box(0.08, 0.07, "d", [f"{side} * ex", 0, 0], "wood", ALL, count=2, round=0.006, grain="z"),
     bar(0.036, [[0, 0.055, "(i < 2 ? 1 : -1) * (d / 2 - 0.14)"], [0, "yb - 0.15", "(i < 2 ? 1 : -1) * 0.05"]], [f"{side} * ex", 0, 0], "wood", ALL, count=4), box(0.04, 0.07, "2 * leg_z", [f"{side} * ex", "tie", 0], "wood", MID, count=2, round=0.004, grain="z"),
     box(0.006, 0.15, 0.17, [f"{side} * ex + (i < 2 ? -1 : 1) * 0.0405", "yb - 0.25", 0], "metal", MID, count=4, round=0.002),
     # the bench: bearers, slats, arms and a back of upright laths
     box(0.05, 0.06, 0.52, [f"{side} * (sw / 2 - 0.05)", 0.36, -0.01], "wood", MID, count=2, round=0.004, grain="z", moves="seat"), box("sw", 0.024, 0.082, [0, 0.42, "-0.215 + 0.094 * i"], "wood", MID, count=5, round=0.004, grain="x", moves="seat"), box("sw", 0.03, 0.5, [0, 0.415, -0.02], "wood", FAR, moves="seat"),
     box("sw", 0.07, 0.026, [0, "i == 0 ? 0.47 : 0.88", "i == 0 ? -0.268 : -0.355"], "wood", MID, count=2, turn=[-12, 0, 0], round=0.005, grain="x", moves="seat"), box(0.052, 0.4, 0.014, ["(i - (laths - 1) / 2) * (sw - 0.1) / laths", 0.505, -0.311], "wood", MID, count="laths", turn=[-12, 0, 0], round="laths > 24 ? 0 : 0.002", grain="y", moves="seat"), box("sw", 0.46, 0.03, [0, 0.47, -0.31], "wood", FAR, turn=[-12, 0, 0], moves="seat"),
     box(0.07, 0.026, 0.56, [f"{side} * (sw / 2 - 0.035)", 0.655, -0.03], "wood", MID, count=2, round=0.006, grain="z", moves="seat"), box(0.045, 0.25, 0.045, [f"{side} * (sw / 2 - 0.045)", 0.41, 0.2], "wood", MID, count=2, round=0.004, grain="y", moves="seat"),
     cyl(0.015, 0.02, [f"{side} * (sw / 2 - 0.03)", 0.68, f"{fore} * 0.21 - 0.02"], "metal", NEAR, count=4, moves="seat"), tube(0.006, [[-0.012, 0.0, 0], [-0.012, -0.03, 0], [0.012, -0.03, 0], [0.012, 0.0, 0]], [f"{side} * (sw / 2 - 0.03)", "yb - 0.128", 0], "metal", NEAR, count=2, bend=0.012),
     chains(4, "(k % 2 == 0 ? -1 : 1) * (sw / 2 - 0.03)", ("yb - 0.155", "0"), ("0.7", "(k < 2 ? 0.19 : -0.23)"), "metal", "seat", "round((yb - 0.85) / 0.046)"),
     cushion_row("pads", "-sw / 2 + 0.045 + (sw - 0.09) * (i + 0.5) / pads", "(sw - 0.09) / pads - 0.008"),
     # the canopy: a cloth over two rails, with a hem that hangs
     on("canopy", [box("w - 0.04", 0.03, 0.04, [0, "h - 0.034", 0], "wood", MID, round=0.003, grain="x"), box(0.05, "h - yb - 0.02", 0.05, [f"{side} * ex", "yb - 0.002", 0], "wood", MID, count=2, round=0.003), bar(0.014, [["0", "h - 0.03", 0], ["0", "h - 0.03 - cy_", "(i < 2 ? 1 : -1) * cz_"]], [f"{side} * ex", 0, 0], "wood", MID, count=4), box("w - 0.04", 0.026, 0.026, [0, "h - 0.056 - cy_", "(i == 0 ? 1 : -1) * cz_"], "wood", MID, count=2, round=0.003, grain="x"),
                   sheet(0.005, [["-w / 2", "h - 0.001", 0], ["w / 2", "h - 0.001", 0], ["w / 2", "h - 0.012 - cy_", "s_ * (cz_ + 0.02)"], ["-w / 2", "h - 0.012 - cy_", "s_ * (cz_ + 0.02)"]], [0, 0, 0], "cloth", ALL, let=dict(s_="i == 0 ? 1 : -1"), count=2),
                   box("w / hems - 0.004", "0.112 - 0.012 * (i % 2)", 0.004, ["-w / 2 + w * (i % hems + 0.5) / hems", "h - 0.124 - cy_ + 0.012 * (i % 2)", "(i < hems ? 1 : -1) * (cz_ + 0.022)"], "cloth", MID, count="2 * hems")])],
    dict(yb="h - (canopy ? 0.34 : 0)", ex="w / 2 - 0.1", sw="w - 0.44", tie="0.82", leg_z="lerp(d / 2 - 0.14, 0.05, (tie + 0.035) / (yb - 0.15))", laths="max(6, round((sw - 0.1) / 0.105))", pads="soft ? max(1, round(sw / 0.62)) : 0", places="max(1, round(sw / 0.6))", cz_="min(0.62, d / 2 - 0.03)", cy_="0.2", hems="max(4, round(w / 0.22))"),
    clear=dict(front=0.7, back=0.3), over=0.03, moving=[sway("seat", "Balanço", "Swing", 1, [0, "yb - 0.15", 0], 13)], anchors=[anchor("seat", "sit", ["(i - (places - 1) / 2) * sw / places", "soft ? 0.51 : 0.445", 0.02], 0, count="places")], facts=[fact("places", "Lugares", "Seats", "places"), fact("bench", "Largura do assento", "Seat width", "sw", "m")])

# ------------------------------------------------------------------ hammock
# the cloth is a grid of small panes: `u` runs from hook to hook, `t` across. It hangs in a parabola, narrows to its ends and lifts its sides
pane = dict(c="i % across", g="floor(i / across)", ua="-1 + 2 * g / along", ub="-1 + 2 * (g + 1) / along", va="-1 + 2 * c / across", vb="-1 + 2 * (c + 1) / across")
wide_at = lambda u: f"d / 2 * (0.34 + 0.62 * pow(cos(90 * ({u})), 0.8))"
drop_at = lambda u: f"low + (hook - 0.02 - low) * pow(reach * abs({u}) / span_, 2)"
cloth_at = lambda u, v: [f"reach * ({u})", f"{drop_at(u)} + (0.12 + 0.12 * cos(90 * ({u}))) * ({v}) * ({v}) * min(1, d)", f"{wide_at(u)} * ({v})"]
hem = dict(g="floor(i / 2)", s_="i % 2 == 0 ? -1 : 1", ua="-1 + 2 * g / along", ub="-1 + 2 * (g + 1) / along")
lower = lambda q, by, out: [q[0], f"{q[1]} - ({by})", f"{q[2]} + s_ * ({out})"]
STRIPES = "weave == 2 ? 0 : weave == 1 ? c % 2 : (c == 1 || c == across - 2 || c == (across - 1) / 2 ? 1 : 0)"
EIGHTH = dict(ua="-1 + g / 4", ub="-1 + (g + 1) / 4", um="(ua + ub) / 2", dx="reach / 4")
minus = lambda a, b: f"({a}) - ({b})"
hammock = recipe("hammock", "Hammock", M + "double hammock with cloth of 2.40 x 1.60 m, 3.60 to 4.20 m between hooks, hooks at 1.60-1.80 m on posts or 1.20-1.40 m on a stand, cloth 40-50 cm above the ground, side fringes of 15 to 20 cm", ["w", "h", "deep"],
    [W(3.5, 2.6, 5), D(1.15, 0.8, 1.6, "Largura do pano", "Cloth width"), H(1.35, 1.1, 2.2, "Altura dos ganchos", "Hook height"), length("low", "Altura do pano no meio", "Cloth height at the middle", 0.45, 0.3, 0.75),
     choice("stand", "Suporte", "Stand", "arc", ("arc", "Arco de madeira", "Timber arc"), ("steel", "Tubo de aço", "Steel tube"), ("posts", "Dois mourões", "Two posts")), choice("weave", "Listras", "Stripes", "broad", ("broad", "Largas", "Broad"), ("fine", "Alternadas", "Alternate"), ("none", "Pano liso", "Plain")), switch("fringe", "Varandas com franja", "Fringed sides", True),
     stuff("cloth", "Pano", "Cloth", "cloth_cream", "fabric"), stuff("band", "Listras", "Stripes", "cloth_terracotta", "fabric", "weave < 2"), stuff("body", "Suporte", "Stand", "walnut_warm", "wood metal paint")],
    [on_form(0, tube(0.036, [[f"span_ * {q}", f"0.108 + (h - 0.12) * {(max(0, abs(q) - 0.34) / 0.66) ** 1.7:.4f}", 0] for q in (-1, -0.93, -0.85, -0.76, -0.66, -0.55, -0.45, -0.34, 0.34, 0.45, 0.55, 0.66, 0.76, 0.85, 0.93, 1)], [0, 0, 0], "body", ALL, section="flat", thick=0.07), box(0.09, 0.075, "deep - 0.02", [f"{side} * span_ * 0.33", 0, 0], "body", ALL, count=2, round=0.008, grain="z"),
             cyl(0.014, 0.009, [f"{side} * span_ * 0.33", 0.142, 0], "steel_brushed", NEAR, count=2), by="stand"),
     on_form(1, tube(0.026, [["-span_", "h - 0.01", 0], ["-w * 0.31", 0.036, 0], ["w * 0.31", 0.036, 0], ["span_", "h - 0.01", 0]], [0, 0, 0], "body", ALL, bend=0.2), tube(0.022, [[0, 0.03, "-deep / 2 + 0.03"], [0, 0.03, "deep / 2 - 0.03"]], [f"{side} * w * 0.3", 0, 0], "body", ALL, count=2), cyl(0.027, 0.05, [f"{side} * w * 0.3", 0.005, f"{fore} * (deep / 2 - 0.045)"], "rubber", NEAR, count=4, turn=[90, 0, 0], round=0.004), by="stand"),
     on_form(2, cyl(0.075, "h + 0.22", [f"{side} * (w / 2 - 0.09)", 0, 0], "body", ALL, count=2, top=0.066, round=0.008, grain="y"), cyl(0.13, 0.05, [f"{side} * (w / 2 - 0.13)", 0, 0], "concrete_fair", MID, count=2, round=0.012), by="stand"),
     tube(0.006, [[0, 0.0, 0], ["(i == 0 ? 1 : -1) * 0.05", 0.0, 0], ["(i == 0 ? 1 : -1) * 0.075", -0.022, 0], ["(i == 0 ? 1 : -1) * 0.05", -0.044, 0]], [f"{side} * (span_ + 0.03)", "hook + 0.022", 0], "steel_brushed", NEAR, count=2, bend=0.02),
     # everything that hangs sways about the line of the hooks
     sheet(0.004, [cloth_at("ua", "va"), cloth_at("ub", "va"), cloth_at("ub", "vb"), cloth_at("ua", "vb")], [0, 0, 0], ["cloth", "band"], MID, let=pane, count="along * across", pick=STRIPES, moves="net"),
     tube("0.0045", [[f"{side} * (span_ - 0.02)", "hook - 0.02", 0], [f"{side} * (reach * 0.5 + span_ * 0.5)", f"({cloth_at(1, 'v_')[1]} + hook - 0.02) / 2 - 0.02", f"{wide_at(1)} * v_ * 0.62"], [f"{side} * (reach - 0.012)", cloth_at(1, "v_")[1], f"{wide_at(1)} * v_ * 0.98"]], [0, 0, 0], "rope_sisal", MID, let=dict(v_="-1 + 2 * floor(i / 2) / 8"), count=18, moves="net"),
     sheet(0.002, [cloth_at("ua", "s_"), cloth_at("ub", "s_"), lower(cloth_at("ub", "s_"), "0.12 + 0.018 * ((g + 1) % 2)", 0.012), lower(cloth_at("ua", "s_"), "0.12 + 0.018 * (g % 2)", 0.012)], [0, 0, 0], "cloth", MID, let=hem, count="fringe ? along * 2 : 0", moves="net"),
     box(0.036, "0.1 + 0.02 * rand(i)", 0.005, ["reach * (ua + (ub - ua) * o_)", f"{drop_at('ua + (ub - ua) * o_')} + 0.12 * min(1, d) * (1 + cos(90 * (ua + (ub - ua) * o_))) - 0.205 - 0.02 * rand(i)", f"{wide_at('ua + (ub - ua) * o_')} * s_ + s_ * 0.013"], "cloth", NEAR, taper=0.6, let=dict(o_="(floor(i / 2) % 3 + 0.5) / 3", g="floor(i / 6)", s_="i % 2 == 0 ? -1 : 1", ua="-1 + 2 * g / along", ub="-1 + 2 * (g + 1) / along"), count="fringe ? along * 6 : 0", hide="top bottom", moves="net"),
     # from afar: eight lengths of seven strips, their hanging sides, three cords at each end
     box("sqrt(dx * dx + dy * dy) * 1.06", 0.012, "sqrt(ry * ry + rz * rz)", ["reach * um", cloth_at("um", "vm")[1] + " - 0.006", cloth_at("um", "vm")[2]], ["cloth", "band"], FAR, count="8 * across", pick=STRIPES, turn=["-atan2(ry * cos(slope_), rz)", 0, "slope_"], hide="left right front back", moves="net",
         let={**pane, **EIGHTH, "vm": "(va + vb) / 2", "dy": minus(cloth_at("ub", "vm")[1], cloth_at("ua", "vm")[1]), "slope_": "atan2(dy, dx)", "ry": minus(cloth_at("um", "vb")[1], cloth_at("um", "va")[1]), "rz": minus(cloth_at("um", "vb")[2], cloth_at("um", "va")[2])}),
     box("sqrt(dx * dx + dy * dy + dz * dz)", 0.13, 0.008, ["reach * um", f"({cloth_at('ua', 1)[1]} + {cloth_at('ub', 1)[1]}) / 2 - 0.13", f"({wide_at('ua')} + {wide_at('ub')}) / 2 * s_"], "cloth", FAR, count="fringe ? 16 : 0", turn=[0, "-s_ * atan2(dz, sqrt(dx * dx + dy * dy))", "atan2(dy, dx)"], hide="left right top bottom", moves="net",
         let={"g": "floor(i / 2)", "s_": "i % 2 == 0 ? -1 : 1", **EIGHTH, "dy": minus(cloth_at("ub", 1)[1], cloth_at("ua", 1)[1]), "dz": minus(wide_at("ub"), wide_at("ua"))}),
     tube(0.008, [[f"{side} * (span_ - 0.02)", "hook - 0.02", 0], [f"{side} * (reach - 0.012)", cloth_at(1, "v_")[1], f"{wide_at(1)} * v_ * 0.98"]], [0, 0, 0], "rope_sisal", FAR, let=dict(v_="floor(i / 2) - 1"), count=6, moves="net")],
    dict(deep="max(d, stand == 2 ? 0 : 1)", span_="w / 2 - (stand == 2 ? 0.2 : 0.06)", hook="stand == 1 ? h - 0.05 : h - 0.04", reach="span_ - 0.42", along="round(reach * 2 / 0.13)", across="7"),
    clear=dict(front=0.5, back=0.5), over=0.24, loose=True, moving=[sway("net", "Rede", "Hammock", 1, [0, "hook", 0], 16, 1.4)],
    anchors=[anchor("rest", "lie", [0, "low + 0.02", 0], 90), anchor("seat", "sit", [0, "low + 0.03", 0], 0)], facts=[fact("span", "Entre ganchos", "Between hooks", "2 * span_", "m"), fact("cloth", "Comprimento do pano", "Cloth length", "2 * reach", "m")])

# ------------------------------------------------------------------ clothes line
wave = lambda a, w_: [[f"({w_}) * {q / 8 - 0.5}", f"{a} * {math.sin(q * 2.1):.3f}"] for q in range(9)]
folds = [*wave("0.018", "wc"), *[[x, f"{z} + 0.006"] for x, z in reversed(wave("0.018", "wc"))]]  # a hung cloth seen from above, with its folds
SHIRT = [[-0.2, -0.62, 0.01], [0.2, -0.62, 0.01], [0.21, -0.2], [0.31, -0.29, 0.01], [0.39, -0.17, 0.01], [0.2, 0.0, 0.03], [0.08, 0.012], [0, -0.05], [-0.08, 0.012], [-0.2, 0.0, 0.03], [-0.39, -0.17, 0.01], [-0.31, -0.29, 0.01], [-0.21, -0.2]]
SHORTS = [[-0.24, -0.5, 0.01], [-0.03, -0.52, 0.01], [0, -0.24], [0.03, -0.52, 0.01], [0.24, -0.5, 0.01], [0.19, 0.012, 0.01], [-0.19, 0.012, 0.01]]
WASHING = ["cloth_cream", "cloth_petrol", "cloth_mustard", "linen", "cloth_terracotta", "duvet", "cloth_blush"]
hung = dict(k="i", s="form == 1 ? floor(k / 4) : (hung_ < slots ? floor((k + 0.5) * slots / max(1, hung_)) : k % slots)", l_="form == 1 ? 0 : (s * 2 + floor(k / slots)) % rows", yaw="form == 1 ? (k % 4) * 90 - 90 : 0", u="(s - (slots - 1) / 2) * pitch", v="form == 1 ? rim_ : (l_ - (rows - 1) / 2) * gap_", xk="u * cos(yaw) + v * sin(yaw)", zk="v * cos(yaw) - u * sin(yaw)", yk="form == 1 ? h - 0.03 : line_y - dip * (1 - pow(2 * abs(u + span_ / 2 - bay_ * (floor((u + span_ / 2) / bay_) + 0.5)) / bay_, 2)) - 0.001", kind="floor(rand(k * 3 + 11) * 3.99)")
cloth_moves = dict(count="hung_", moves="wind")
clothes_line = recipe("clothes_line", "Clothes line", M + "lines 1.70-1.90 m above the ground, 15 to 20 cm between lines, span of up to 5 m with 3 to 5 cm of sag, a third post beyond that; rotary clothes line of 2 to 3 m per side with four arms", ["w", "h", "form == 1 ? w : d"],
    [W(4, 1.6, 7), D(0.6, 0.3, 1.2, when="form == 0"), H(1.9, 1.6, 2.2), choice("form", "Modelo", "Type", "posts", ("posts", "Dois postes", "Two posts"), ("rotary", "Giratório", "Rotary")), count("load", "Roupas penduradas", "Clothes hung", 5, 0, 12), METAL("galvanised", "Estrutura", "Frame", k="metal paint wood"), stuff("cord", "Linhas", "Lines", "plastic_white", "plastic metal")],
    [on_form(0, tube(0.026, [[0, 0.03, 0], [0, "h - 0.03", 0]], ["span_ * ((i % np_) / (np_ - 1) - 0.5)", 0, 0], "metal", ALL, count="np_"), tube(0.018, [[0, 0, "-d / 2 + 0.02"], [0, 0, "d / 2 - 0.02"]], ["span_ * ((i % np_) / (np_ - 1) - 0.5)", "h - 0.022", 0], "metal", ALL, count="np_"), tube(0.011, [[0, "h - 0.3", 0], [0, "h - 0.036", "(floor(i / np_) == 0 ? 1 : -1) * (d / 2 - 0.08)"]], ["span_ * ((i % np_) / (np_ - 1) - 0.5)", 0, 0], "metal", MID, count="2 * np_"),
             cyl(0.11, 0.045, ["span_ * ((i % np_) / (np_ - 1) - 0.5)", 0, 0], "concrete_fair", MID, count="np_", round=0.012), cyl(0.007, 0.03, [f"{side} * (span_ / 2 - 0.02)", "h - 0.06", "(floor(i / 2) - (rows - 1) / 2) * gap_"], "steel_brushed", NEAR, count="rows * 2"),
             bar(0.0022, [["bay_ * {:.3f}".format(q / 8 - 0.5), f"line_y - dip * {1 - (q / 4 - 1) ** 2:.4f}", 0] for q in range(9)], ["bay_ * (floor(i / rows) - (np_ - 2) / 2)", 0, "(i % rows - (rows - 1) / 2) * gap_"], "cord", MID, count="rows * (np_ - 1)")),
     on_form(1, tube(0.028, [[0, 0.03, 0], [0, "h - 0.45", 0]], [0, 0, 0], "metal", ALL), cyl(0.15, 0.045, [0, 0, 0], "concrete_fair", MID, round=0.012), cyl(0.045, 0.1, [0, "h - 0.55", 0], "metal", MID, round=0.006, moves="spin"), tube(0.022, [[0, "h - 0.5", 0], [0, "h - 0.12", 0]], [0, 0, 0], "metal", MID, moves="spin"),
             bar(0.012, [["0.04 * cx", "h - 0.5", "0.04 * cz"], ["rim_ * cx", "h - 0.02", "rim_ * cz"]], [0, 0, 0], "metal", ALL, let=dict(cx=side, cz=fore), count=4, moves="spin"), bar(0.007, [["0.02 * cx", "h - 0.14", "0.02 * cz"], ["rim_ * 0.5 * cx", "h - 0.265", "rim_ * 0.5 * cz"]], [0, 0, 0], "metal", MID, let=dict(cx=side, cz=fore), count=4, moves="spin"),
             bar(0.0022, [["-a", 0, "-a"], ["a", 0, "-a"], ["a", 0, "a"], ["-a", 0, "a"], ["-a", 0, "-a"]], [0, "h - 0.5 + 0.48 * f - 0.008 + 0.02 * (1 - f)", 0], "cord", MID, let=dict(f="1 - 0.17 * i", a="rim_ * f"), count="round(clamp(rim_ / 0.28, 2, 4))", moves="spin")),
     # the washing: towels with folds, shirts, shorts and small cloths, each one held by two pegs
     prism("drop_", folds, ["xk", "yk - drop_ / 2 + 0.008", "zk"], WASHING, NEAR, turn=[-90, "yaw", 0], grain="y", let=dict(**hung, wc="kind == 0 ? 0.66 : 0.4", drop_="kind == 0 ? 1.05 : 0.55"), when="kind == 0 || kind == 3", pick="k * 3 + 1", **cloth_moves),
     prism(0.012, SHIRT, ["xk", "yk", "zk"], WASHING, NEAR, let=hung, when="kind == 1", pick="k * 3 + 1", turn=[0, "yaw", 0], grain="y", **cloth_moves), prism(0.012, SHORTS, ["xk", "yk", "zk"], WASHING, NEAR, let=hung, when="kind == 2", pick="k * 3 + 1", turn=[0, "yaw", 0], grain="y", **cloth_moves),
     box("kind == 0 ? 0.64 : kind == 1 ? 0.5 : 0.4", "kind == 0 ? 1.04 : 0.55", 0.012, ["xk", "yk - (kind == 0 ? 1.03 : 0.54)", "zk"], WASHING, FROM_MID, let=hung, pick="k * 3 + 1", turn=[0, "yaw", 0], **cloth_moves),
     box(0.012, 0.062, 0.026, ["xk + e * cos(yaw)", "yk - 0.03", "zk - e * sin(yaw)"], ["oak_pale", "plastic_blue", "plastic_red"], NEAR, let=dict(**{**hung, "k": "floor(i / 2)"}, e="(i % 2 == 0 ? -1 : 1) * (kind == 0 ? 0.27 : 0.15)"), pick="floor(rand(i) * 2.99)", count="hung_ * 2", turn=[0, "yaw", 0], round=0.002, moves="wind")],
    dict(span_="w - 0.22", np_="w > 5 ? 3 : 2", bay_="span_ / (np_ - 1)", rows="max(2, 1 + round((d - 0.08) / 0.17))", gap_="(d - 0.08) / (rows - 1)", line_y="h - 0.05", dip="0.012 + 0.007 * bay_", rim_="w / 2 - 0.02", slots="max(1, floor((form == 1 ? 2 * rim_ - 0.3 : span_ - 0.3) / 0.8))", pitch="(form == 1 ? 2 * rim_ - 0.3 : span_ - 0.3) / slots", hung_="min(load, form == 1 ? 4 * slots : slots * rows)"),
    clear=dict(front=0.6, back=0.6), over=0.06, loose=True, moving=[dict(id="spin", name=two("Varal", "Line"), kind="hinge", axis=[0, 1, 0], each="form == 1 ? 1 : 0", at=[0, 0, 0], open=360, seconds=9, loop=True),
        dict(id="wind", name=two("Roupas ao vento", "Clothes in the wind"), say=two(["Balançar", "Parar"], ["Blow", "Rest"]), on="spin", kind="hinge", each="hung_", seconds=1.2, open="8 + 14 * rand(i + 3)", axis=["form == 1 ? cos((i % 4) * 90 - 90) : 1", 0, "form == 1 ? -sin((i % 4) * 90 - 90) : 0"],
             at=["form == 1 ? rim_ * sin((i % 4) * 90 - 90) : 0", "form == 1 ? h - 0.03 : line_y - dip * 0.7", "form == 1 ? rim_ * cos((i % 4) * 90 - 90) : ((((hung_ < slots ? floor((i + 0.5) * slots / max(1, hung_)) : i % slots) * 2 + floor(i / slots)) % rows) - (rows - 1) / 2) * gap_"])],
    anchors=[anchor("hang", "stand", [0, 0, "form == 1 ? w / 2 + 0.3 : d / 2 + 0.35"], 180)], facts=[fact("metres", "Metros de linha", "Metres of line", "form == 1 ? 8 * rim_ * 3 : rows * span_", "m"), fact("clothes", "Roupas", "Clothes", "hung_")])

# ------------------------------------------------------------------ vegetable bed
crop = "(plant == 0 ? (z % 5 == 0 ? 2 : z % 5 == 1 ? 0 : z % 5 == 2 ? 1 : z % 5) : plant == 1 ? (z % 2) * 3 : plant == 2 ? 1 + (z % 2) * 3 : 2)"  # 0 lettuce, 1 carrots, 2 tomatoes, 3 purple lettuce, 4 chives


def patch(each, across, along, leaves="1", spread=0.0):
    """Where plant `p` of patch `z` stands: `across` plants wide and `along` deep, each with `leaves` pieces (`q` is the piece)."""
    j = lambda k: f"(rand(z * 97 + p * 5 + {k}) - 0.5) * {spread}"
    return dict(z=f"floor(i / ({each} * {leaves}))", p=f"floor(i / {leaves}) % ({each})", q=f"i % {leaves}", kind=crop, px=f"-iw / 2 + zone * (z + (p % {across} + 0.5) / {across}) + {j(0)}", pz=f"-il / 2 + il * (floor(p / {across}) + 0.5) / {along} + {j(1)}")


heads, tufts, vines = "2 * lines", "3 * drills", "2 * canes"
fronds = lambda picture, m, wide, high, code: card_(picture, m, f"{wide} * grow * (0.85 + 0.3 * rand(i + 5))", f"{high} * grow * (0.8 + 0.4 * rand(i + 9))", f"zones * {tufts} * 2", patch(tufts, 3, "drills", "2", 0.03), ["px", "ys - 0.012", "pz"], ["-6 - 12 * rand(i + 2)", "q * 90 + 60 * rand(z * 31 + p)", 0], MID, when=f"kind == {code}")
vegetable_bed = recipe("vegetable_bed", "Vegetable bed", M + "bed 1.00 to 1.20 m wide (reach from both sides), 20 to 60 cm high; lettuce every 25-30 cm, carrot every 8-10 cm, tomato every 50 cm with a stake of 1.20 to 1.80 m", ["w", "h + tall", "d"],
    [W(2.6, 1, 5), D(1.1, 0.6, 1.6), H(0.35, 0.15, 0.8, "Altura do canteiro", "Bed height"), choice("form", "Borda", "Sides", "boards", ("boards", "Tábuas", "Boards"), ("masonry", "Alvenaria", "Masonry")), choice("plant", "Hortaliças", "Vegetables", "mixed", ("mixed", "Variadas", "Mixed"), ("leaves", "Alfaces", "Lettuces"), ("roots", "Cenoura e cebolinha", "Carrots and chives"), ("tomatoes", "Tomates", "Tomatoes")),
     ratio("grow", "Crescimento", "Growth", 1, 0.35, 1), WOOD("oak_natural", "Tábuas e tutores", "Boards and canes"), STONE("brick_red", "Alvenaria", "Masonry", "form == 1", "masonry stone")],
    [on_form(0, box("w - 0.08", "bh - 0.004", 0.03, [0, "bh * (i % rows)", "(i < rows ? 1 : -1) * (d / 2 - 0.025)"], "wood", MID, count="rows * 2", round=0.004, grain="x"), box(0.03, "bh - 0.004", "d - 0.08", ["(i < rows ? 1 : -1) * (w / 2 - 0.025)", "bh * (i % rows)", 0], "wood", MID, count="rows * 2", round=0.004, grain="z"),
             box("w", "h", "d", [0, 0, 0], "wood", FAR, hide="bottom", grain="x"), box(0.075, "h + 0.02", 0.075, [f"{side} * (w / 2 - 0.0385)", 0, f"{fore} * (d / 2 - 0.0385)"], "wood", MID, count=4, round=0.005, grain="y"), cyl(0.007, 0.004, [f"{side} * (w / 2 - 0.038)", "bh * (floor(i / 2) + 0.5) - 0.002", "d / 2 + 0.0015"], "steel_brushed", NEAR, count="rows * 2", turn=[90, 0, 0])),
     on_form(1, box("w - 0.02", "h - 0.04", 0.1, [0, 0, "(i == 0 ? 1 : -1) * (d / 2 - 0.06)"], "stone", ALL, count=2, joined=True, hide="bottom", grain="x"), box(0.1, "h - 0.04", "d - 0.22", [f"{side} * (w / 2 - 0.06)", 0, 0], "stone", ALL, count=2, joined=True, hide="front back bottom", grain="z"),
             box("w", 0.04, 0.13, [0, "h - 0.04", "(i == 0 ? 1 : -1) * (d / 2 - 0.065)"], "concrete_fair", ALL, count=2, round=0.008), box(0.13, 0.0395, "d - 0.26", [f"{side} * (w / 2 - 0.065)", "h - 0.04", 0], "concrete_fair", ALL, count=2, round=0.008, hide="front back")),
     box("iw + 0.01", 0.05, "il + 0.01", [0, "ys - 0.05", 0], "soil", MID, hide="bottom left right front back"), box("iw", 0.0301, "il", [0, "h - 0.02", 0], "soil", FAR, hide="bottom"), puff("zone - 0.08", 0.07, "il - 0.04", ["-iw / 2 + zone * (i + 0.5)", "ys - 0.035", 0], "soil", NEAR, count="zones", round=0.03, crown=0.02),
     # lettuces: a rosette of leaves round a pale heart
     card_("leaf", ["leaf_lime", "leaf_wine"], "grow * (q < 6 ? 0.2 : 0.15) * (0.9 + 0.2 * rand(i))", "grow * (q < 6 ? 0.2 : 0.17)", f"zones * {heads} * 9", patch(heads, 2, "lines", "9", 0.02), ["px", "ys + 0.004", "pz"], ["q < 6 ? -58 - 10 * rand(i + 4) : -24", "q * (q < 6 ? 60 : 120) + 40 * rand(p + z * 13)", 0], MID, when="kind == 0 || kind == 3", pick="kind == 3 ? 1 : 0"),
     lathe([["grow * 0.045", 0], ["grow * 0.06", "grow * 0.075"], [0, "grow * 0.12"]], ["px", "ys - 0.004", "pz"], ["leaf_lime", "leaf_wine"], NEAR, let=patch(heads, 2, "lines", "1", 0.02), count=f"zones * {heads}", when="kind == 0 || kind == 3", pick="kind == 3 ? 1 : 0"),
     fronds("spray", "leaf_hedge", 0.17, 0.26, 1), fronds("tuft", "leaf_deep", 0.16, 0.34, 4), cyl("0.016 * grow", 0.02, ["px", "ys - 0.012", "pz"], "carrot_skin", NEAR, top="0.012 * grow", let=patch(tufts, 3, "drills", "1", 0.03), count=f"zones * {tufts}", when="kind == 1"),
     # tomatoes: a cane to each plant, leaves up its height and fruit that hangs
     cyl(0.009, "tall_t + 0.08", ["px", "ys - 0.02", "pz"], "wood", MID, let=patch(vines, 2, "canes"), count=f"zones * {vines}", when="kind == 2", top=0.007, grain="y"), bar(0.007, [[0, "ys + tall_t - 0.05", "-il / 2 + 0.06"], [0, "ys + tall_t - 0.05", "il / 2 - 0.06"]], ["-iw / 2 + zone * (z + (i % 2 + 0.5) / 2) + 0.016", 0, 0], "wood", MID, let=dict(z="floor(i / 2)", kind=crop), count="zones * 2", when="kind == 2"),
     card_("spray", "leaf_hedge", "0.31 * (0.5 + 0.5 * grow) * (0.85 + 0.3 * rand(i + 5))", "0.3 * (0.5 + 0.5 * grow)", f"zones * {vines} * 8", patch(vines, 2, "canes", "8"), ["px", "ys + 0.02 + (tall_t * 0.92 - 0.2 * grow) * q / 8", "pz"], ["-52 + 4 * q", "q * 137.5 + 90 * rand(p + z * 7)", 0], MID, when="kind == 2"),
     ball("0.026 + 0.01 * rand(i)", ["px + 0.06 * sin(q * 110 + 60 * p)", "ys + tall_t * (0.24 + 0.22 * q)", "pz + 0.06 * cos(q * 110 + 60 * p)"], "tomato_skin", NEAR, let=patch(vines, 2, "canes", "3"), count=f"grow > 0.6 ? zones * {vines} * 3 : 0", when="kind == 2"),
     # a stake with the name of the plant at the front of each patch
     box(0.018, 0.16, 0.006, ["-iw / 2 + zone * (i + 0.5)", "ys - 0.03", "il / 2 - 0.03"], "wood", NEAR, count="zones", grain="y"), box(0.075, 0.045, 0.005, ["-iw / 2 + zone * (i + 0.5)", "ys + 0.1", "il / 2 - 0.0245"], "painted_white", NEAR, count="zones", round=0.001, turn=[-8, 0, 0]),
     box("zone * (kind == 2 ? 0.4 : 0.86)", "kind == 2 ? tall_t * 0.9 : 0.16 * grow", "il * 0.86", ["-iw / 2 + zone * (z + 0.5)", "h", 0], ["leaf_hedge", "leaf_lime"], FAR, let=dict(z="i", kind=crop), count="zones", pick="kind == 0 ? 1 : 0", hide="bottom")],
    dict(tk="form == 0 ? 0.04 : 0.11", iw="w - 2 * tk", il="d - 2 * tk", ys="h - 0.035", rows="max(1, round(h / 0.16))", bh="h / rows", zones="clamp(round(iw / 0.62), 1, 6)", zone="iw / zones", lines="clamp(round(il / 0.29), 1, 4)", drills="clamp(round(il / 0.17), 2, 7)", canes="clamp(round(il / 0.48), 1, 3)", tall_t="0.35 + 0.8 * grow", tall="plant == 0 || plant == 3 ? tall_t + 0.03 : plant == 2 ? 0.36 * grow : 0.18 * grow"),
    over=0.13, loose=True, clear=dict(front=0.5, back=0.5), anchors=[anchor("tend", "stand", ["(floor(i / 2) - 0.5) * w / 2", 0, "(i % 2 == 0 ? 1 : -1) * (d / 2 + 0.3)"], "i % 2 == 0 ? 180 : 0", count=4)], facts=[fact("area", "Área de plantio", "Planted area", "iw * il", "m2"), fact("soil", "Litros de terra", "Litres of soil", "iw * il * ys * 1000", "count")])

# ------------------------------------------------------------------ shed
lie = lambda x: f"(yg - abs({x}) * tan(slope_))"  # the underside of the roof over x
wz = lambda k: f"((({k}) + 0.5) * pane_ - panes * pane_ / 2)"  # the middle of a window
lamp_z = "-db / 2 + db * (i + 0.5) / lamps + 0.2"
in_door = "(abs(x_) < dw / 2 + 0.095)"


def gable_wall(z, grain, when, door=False, m="body"):
    """A gable end 45 mm thick; with `door` it is cut from the floor up."""
    gap = [["-dw / 2", "fl"], ["-dw / 2", "dh"], ["dw / 2", "dh"], ["dw / 2", "fl"]] if door else []
    return prism(0.045, [["-wb / 2", "fl"], *gap, ["wb / 2", "fl"], ["wb / 2", "he"], [0, "yg"], ["-wb / 2", "he"]], [0, 0, z], m, ALL, when=when, grain=grain, joined=True)


def side_walls(grain, when):
    whole = lambda x, cond: box(0.045, "he - fl", "db - 0.09", [x, "fl", 0], "body", ALL, when=f"({when}) && ({cond})", grain=grain, joined=True, hide="front back")
    hole = [["-ww / 2", "wy"], ["ww / 2", "wy"], ["ww / 2", "wy + wh"], ["-ww / 2", "wy + wh"]]
    cut_ = [["-pane_ / 2", "fl"], ["pane_ / 2", "fl"], ["pane_ / 2", "he"], ["-pane_ / 2", "he"]]  # one stretch of wall to each window
    return [whole("-wb / 2 + 0.0225", "1"), whole("wb / 2 - 0.0225", "!win"), prism(0.045, cut_, ["wb / 2 - 0.0225", 0, wz("i")], "body", ALL, holes=[hole], count="panes", turn=[0, -90, 0], when=f"({when}) && win", grain=grain, joined=True)]


shed = recipe("shed", "Shed", M + "from 2.00 x 2.00 m to 6.00 x 4.00 m, 1.80 m clear at the side wall, double door of 1.40 to 1.60 m by 1.95 m, roof with a 20 to 35% slope, floor 10 cm above the ground", ["w", "h", "d"],
    [W(3.5, 1.8, 6), D(3, 1.6, 8), H(2.5, 2.15, 4, "Altura da cumeeira", "Ridge height"), angle("pitch", "Inclinação do telhado", "Roof pitch", 18, 8, 40), choice("skin", "Paredes", "Walls", "boards", ("boards", "Tábuas com mata-junta", "Board and batten"), ("sheet", "Chapa ondulada", "Corrugated sheet")),
     choice("leafs", "Porta", "Door", "double", ("single", "Simples", "Single"), ("double", "Dupla", "Double")), switch("win", "Janelas", "Windows", True), switch("shelf", "Prateleiras", "Shelves", True),
     stuff("body", "Paredes", "Walls", "oak_smoked", "wood paint sheet metal"), stuff("trim", "Molduras e porta", "Trim and doors", "painted_white", "wood paint metal"), stuff("tile", "Telhado", "Roof", "roof_shingle", "roofing sheet metal")],
    [box("wb + 0.06", "fl - 0.002", "db + 0.06", [0, 0, 0], "concrete_fair", ALL, round=0.01, joined=True), box("wb - 0.09", 0.012, "db - 0.09", [0, "fl - 0.002", 0], "floor_planks", MID, hide="bottom left right front back", joined=True),
     gable_wall("db / 2 - 0.0225", "y", "skin == 0", True), gable_wall("db / 2 - 0.0225", "x", "skin == 1", True), gable_wall("0.0225 - db / 2", "y", "skin == 0"), gable_wall("0.0225 - db / 2", "x", "skin == 1"), side_walls("y", "skin == 0"), side_walls("z", "skin == 1"),
     # battens over the joints of the boards: they stop at the slope, the door and the window
     box(0.034, "long_", 0.014, ["x_", "y_", "(i < nf ? 1 : -1) * (db / 2 + 0.007)"], "body", NEAR, let=dict(x_="-wb / 2 + wb * (i % nf + 0.5) / nf", y_=f"i < nf && {in_door} ? dh + 0.08 : fl", long_=f"{lie('x_')} - y_ - 0.03"), count="skin == 0 ? 2 * nf : 0", when="long_ > 0.01", hide="top bottom back", grain="y"),
     box(0.014, "over_ && q == 0 ? wy - 0.06 - fl : over_ ? he - wy - wh - 0.06 : he - fl", 0.034, ["(k < ns ? 1 : -1) * (wb / 2 + 0.007)", "over_ && q == 1 ? wy + wh + 0.06 : fl", "z_"], "body", NEAR, let=dict(k="floor(i / 2)", q="i % 2", z_="-db / 2 + db * (k % ns + 0.5) / ns", over_="win && k < ns && abs((z_ + panes * pane_ / 2) % pane_ - pane_ / 2) < ww / 2 + 0.05"), count="skin == 0 ? 4 * ns : 0", when="q == 0 || over_", hide="top bottom", grain="y"),
     box(0.075, "he - fl - 0.01", 0.075, [f"{side} * (wb / 2 - 0.016)", "fl + 0.001", f"{fore} * (db / 2 - 0.016)"], "trim", MID, count=4, round=0.003, hide="top bottom", grain="y"),
     # the roof and its boards
     gable_roof("w / 2", "h - 0.016", "slope_", "d - 0.036", 0, "tile", thick="0.03"), chevron("w / 2 + 0.002", "slope_", 0.1, 0.018, [0, "h - 0.01", "(i == 0 ? 1 : -1) * (d / 2 - 0.009)"], "trim", ALL, count=2, round=0.003), chevron(0.11, "slope_", 0.014, "d - 0.04", [0, "h", 0], "trim", ALL, grain="z"),
     bar(0.035, [["-wb / 2 + 0.05", "he - 0.06", 0], [0, "yg - 0.055", 0], ["wb / 2 - 0.05", "he - 0.06", 0]], [0, 0, "-db / 2 + db * (i + 1) / (trusses + 1)"], "floor_planks", NEAR, count="trusses"), bar(0.03, [["-wb / 2 + 0.05", "he - 0.03", 0], ["wb / 2 - 0.05", "he - 0.03", 0]], [0, 0, "-db / 2 + db * (i + 1) / (trusses + 1)"], "floor_planks", NEAR, count="trusses", when="he > 1.95"),
     # the door: its frame, then leaves of boards with ledges, a brace, straps and a pull
     box(0.08, "dh - fl + 0.02", 0.018, [f"{side} * (dw / 2 + 0.035)", "fl", "db / 2 + 0.009"], "trim", MID, count=2, round=0.003, grain="y"), box("dw - 0.01", 0.075, 0.018, [0, "dh - 0.055", "db / 2 + 0.0085"], "trim", MID, round=0.003, hide="left right", grain="x"),
     box("lw / planks - 0.003", "lh", 0.022, ["lx + lw * (q + 0.5) / planks", "fl + 0.012", "zd"], "trim", MID, let=dict(k="floor(i / planks)", q="i % planks", lx="-dw / 2 + 0.006 + (lw + 0.004) * k"), count="leaves * planks", round=0.003, grain="y", moves="door"), box("lw", "lh", 0.022, ["-dw / 2 + 0.006 + (lw + 0.004) * i + lw / 2", "fl + 0.012", "zd"], "trim", FAR, count="leaves", hide="left right top bottom", grain="y", moves="door"),
     box("lw - 0.02", 0.1, 0.02, ["-dw / 2 + 0.006 + (lw + 0.004) * k + lw / 2", "fl + 0.012 + (q == 0 ? 0.14 : q == 1 ? lh * 0.5 - 0.05 : lh - 0.26)", "zd + 0.021"], "trim", MID, let=dict(k="floor(i / 3)", q="i % 3"), count="leaves * 3", round=0.003, grain="x", moves="door"),
     box(0.09, "sqrt(bx_ * bx_ + by_ * by_) - 0.03", 0.018, ["-dw / 2 + 0.006 + (lw + 0.004) * k + lw / 2", "fl + 0.012 + (q == 0 ? 0.24 : lh * 0.5 + 0.05) + by_ / 2 - (sqrt(bx_ * bx_ + by_ * by_) - 0.03) / 2", "zd + 0.02"], "trim", NEAR, let=dict(k="floor(i / 2)", q="i % 2", bx_="lw - 0.14", by_="lh * 0.5 - (q == 0 ? 0.29 : 0.31)", way="k == 0 ? -1 : 1"), count="leaves * 2", turn=[0, 0, "way * atan2(bx_, by_)"], hide="top bottom", grain="y", moves="door"),
     box(0.3, 0.036, 0.006, ["k == 0 ? -dw / 2 + 0.16 : dw / 2 - 0.16", "fl + 0.012 + (q == 0 ? 0.172 : lh - 0.228)", "zd + 0.034"], "iron_black", NEAR, let=dict(k="floor(i / 2)", q="i % 2"), count="leaves * 2", round=0.0015, moves="door"), cyl(0.009, 0.06, ["(k == 0 ? -1 : 1) * (dw / 2 - 0.002)", "fl + (q == 0 ? 0.172 : lh - 0.228)", "zd + 0.034"], "iron_black", NEAR, let=dict(k="floor(i / 2)", q="i % 2"), count="leaves * 2"),
     tube(0.008, [[0, 0, 0], [0, 0, 0.035], [0, 0.16, 0.035], [0, 0.16, 0]], ["leaves == 1 ? dw / 2 - 0.09 : (i == 0 ? -1 : 1) * 0.06", "fl + 1.02", "zd + 0.011"], "iron_black", NEAR, count="leaves", bend=0.018, moves="door"),
     # a window hung from its head, with a cross of glazing bars
     on("win", [box(0.022, "wh + 0.1", 0.055, ["wb / 2 + 0.009", "wy - 0.05", wz("k") + " + (q == 0 ? -1 : 1) * (ww / 2 + 0.0225)"], "trim", MID, let=dict(k="floor(i / 2)", q="i % 2"), count="2 * panes", round=0.003, grain="y"), box(0.022, 0.055, "ww - 0.01", ["wb / 2 + 0.0085", "q == 0 ? wy + wh - 0.005 : wy - 0.05", wz("k")], "trim", MID, let=dict(k="floor(i / 2)", q="i % 2"), count="2 * panes", round=0.003, hide="front back", grain="z"),
                box(0.03, "wh - 0.012", 0.035, ["wb / 2 - 0.02", "wy + 0.006", wz("k") + " + (q == 0 ? -1 : 1) * (ww / 2 - 0.0235)"], "trim", MID, let=dict(k="floor(i / 2)", q="i % 2"), count="2 * panes", moves="window", grain="y"), box(0.03, 0.035, "ww - 0.082", ["wb / 2 - 0.02", "q == 0 ? wy + 0.006 : wy + wh - 0.041", wz("k")], "trim", MID, let=dict(k="floor(i / 2)", q="i % 2"), count="2 * panes", moves="window", grain="z"),
                box(0.02, "wh - 0.08", 0.02, ["wb / 2 - 0.02", "wy + 0.04", wz("i")], "trim", MID, count="panes", moves="window"), box(0.016, 0.02, "ww - 0.08", ["wb / 2 - 0.02", "wy + wh / 2 - 0.01", wz("i")], "trim", MID, count="panes", moves="window"), box(0.004, "wh - 0.078", "ww - 0.078", ["wb / 2 - 0.02", "wy + 0.039", wz("i")], "glass_smoke", ALL, count="panes", moves="window", hide="top bottom front back")]),
     # shelves along the back, with boxes and tins on them
     on("shelf", [box("wb - 0.16", 0.024, 0.36, [0, "fl + 0.45 * (i + 1) - 0.024", "-db / 2 + 0.24"], "pine", NEAR, count=3, round=0.002, grain="x"), box(0.045, 1.5, 0.045, ["-wb / 2 + 0.11 + (wb - 0.22) * floor(i / 2) / (posts_ - 1)", "fl + 0.01", "-db / 2 + (i % 2 == 0 ? 0.075 : 0.445)"], "pine", NEAR, count="posts_ * 2", grain="y"),
                  box("0.22 + 0.16 * rand(i * 5)", "0.14 + 0.14 * rand(i * 5 + 1)", 0.26, ["-wb / 2 + 0.36 + (wb - 0.72) * (i % goods) / max(1, goods - 1)", "fl + 0.45 * (floor(i / goods) + 1)", "-db / 2 + 0.25"], ["cardboard", "plastic_blue", "crate", "plastic_red"], NEAR, count="goods * 2", pick="i + floor(rand(i * 5 + 2) * 1.99)", round=0.006),
                  cyl(0.055, 0.13, ["-wb / 2 + 0.25 + (wb - 0.5) * (i + 0.5) / tins", "fl + 1.35", "-db / 2 + 0.24"], ["steel_brushed", "plastic_white", "lacquer_sage"], NEAR, count="tins")]),
     cyl(0.05, 0.02, [0, "yg - 0.12", lamp_z], "plastic_white", NEAR, count="lamps"), ball(0.032, [0, "yg - 0.15", lamp_z], "bulb_warm", NEAR, count="lamps"), bar(0.004, [[0, "yg - 0.02", 0], [0, "yg - 0.1", 0]], [0, 0, lamp_z], "rubber", NEAR, count="lamps")],
    dict(ev="0.14", wb="w - 2 * ev", db="d - 2 * ev", fl="0.1", slope_="min(pitch, atan2(h - 1.93, w / 2))", yg="h - 0.016 - 0.031 / cos(slope_)", he="yg - wb / 2 * tan(slope_)", leaves="leafs == 1 ? 2 : 1", dw="leafs == 1 ? min(1.6, wb - 0.4) : min(0.9, wb - 0.4)", dh="min(fl + 2, yg - (dw / 2 + 0.08) * tan(slope_) - 0.1)", lw="(dw - 0.008 - leaves * 0.004) / leaves", lh="dh - fl - 0.02", planks="max(4, round(lw / 0.14))", zd="db / 2 - 0.0115",
         nf="max(6, round(wb / 0.2))", ns="max(5, round(db / 0.2))", trusses="max(1, round(db / 1.2) - 1)", lamps="max(1, round(db / 3.2))", panes="max(1, round(db / 2.7))", pane_="(db - 0.09) / panes", ww="min(0.9, pane_ * 0.45)", wh="min(0.6, he - 1.35)", wy="he - 0.2 - wh", posts_="max(2, 1 + round(wb / 1.3))", goods="max(2, round(wb / 0.62))", tins="max(2, round(wb / 0.4))"),
    clear=dict(front="lw + 0.2"), over=0.03, moving=[dict(id="door", name=two("Porta", "Door"), kind="hinge", axis=[0, 1, 0], each="leaves", at=["(i == 0 ? -1 : 1) * dw / 2", 0, "zd + 0.034"], open="i == 0 ? -112 : 112", seconds=1), dict(id="window", name=two("Janelas", "Windows"), kind="hinge", axis=[0, 0, 1], each="win ? panes : 0", at=["wb / 2 - 0.005", "wy + wh", 0], open=32, seconds=0.8)],
    lights=[dict(at=[0, "yg - 0.2", lamp_z], count="lamps", lumens=700, kelvin=3000)], anchors=[anchor("handle", "hand", ["leaves == 1 ? dw / 2 - 0.09 : 0.06", 1.2, "db / 2 + 0.1"], 180), anchor("in", "stand", [0, "fl + 0.01", 0], 180)], facts=[fact("area", "Área interna", "Inside area", "(wb - 0.09) * (db - 0.09)", "m2"), fact("eaves", "Pé-direito na lateral", "Height at the eaves", "he - fl", "m")])

# ------------------------------------------------------------------ tool shed
# the outer tools keep their blades clear of the side and of the divider
hook = lambda i: f"-w / 2 + 0.06 + (tools_ == 1 ? bay / 2 : 0.1 + (bay - 0.1 - (tools_ % 4 == 0 ? 0.15 : tools_ % 4 == 1 ? 0.11 : tools_ % 4 == 2 ? 0.17 : 0.1)) * ({i}) / max(1, tools_ - 1))"
nail = dict(x_=hook("i"), z_="-db / 2 + 0.1 + 0.07 * (i % 2)", what="i % 4")
hang = lambda code, *parts: [{**q, "let": lets(**nail), "count": "tools_", "when": f"what == {code}"} for q in flat_list(list(parts))]
tool_shed = recipe("tool_shed", "Tool shed", M + "cabinet of 80 cm to 2.00 m by 50 to 90 cm and 1.80 to 2.10 m high, single-pitch roof with a 15% fall; tools with 1.20 m handles hung up", ["w", "h", "d"],
    [W(1.5, 0.7, 2.6), D(0.8, 0.55, 1.2), H(1.95, 1.7, 2.4), count("tools", "Ferramentas", "Tools", 5, 0, 8), count("shelves", "Prateleiras", "Shelves", 3, 1, 5, "w >= 1.05"), stuff("body", "Tábuas", "Boards", "oak_natural", "wood paint metal"), stuff("trim", "Molduras", "Trim", "walnut_warm", "wood paint metal"), stuff("tile", "Telhado", "Roof", "sheet_graphite", "sheet roofing metal")],
    [box(0.09, 0.07, 0.09, [f"{side} * (wb / 2 - 0.06)", 0, f"{fore} * (db / 2 - 0.06)"], "concrete_fair", MID, count=4, round=0.005), box("wb - 0.04", 0.022, "db - 0.04", [0, 0.07, 0], "body", ALL, hide="left right front back", grain="x"),
     # walls of upright boards: the sides follow the slope of the roof
     prism(0.018, [["-db / 2 + 0.0195", 0.07], ["db / 2", 0.07], ["db / 2", "hf"], ["-db / 2 + 0.0195", "hb"]], [f"{side} * (wb / 2 - 0.009)", 0, 0], "body", ALL, count=2, turn=[0, -90, 0], grain="y"), box("wb", "hb - 0.07", 0.018, [0, 0.07, "-db / 2 + 0.009"], "body", ALL, grain="y"),
     box(0.012, "lerp(hb, hf, (z_ + db / 2) / db) - 0.09", 0.03, [f"{side} * (wb / 2 + 0.006)", 0.071, "z_"], "body", NEAR, let=dict(z_="-db / 2 + db * (floor(i / 2) + 1) / laths"), count="2 * (laths - 1)", hide="top bottom", grain="y"), box(0.03, "hb - 0.09", 0.012, ["-wb / 2 + wb * (i + 1) / (planks * 2)", 0.071, "-db / 2 - 0.006"], "body", NEAR, count="planks * 2 - 1", hide="top bottom front", grain="y"),
     box("post_", "(i < 2 ? hf : hb) - 0.08", "post_", [f"{side} * (wb / 2 + 0.006 - post_ / 2)", 0.0695, f"{fore} * (db / 2 + 0.006 - post_ / 2)"], "trim", MID, let=dict(post_="i < 2 ? 0.05 : 0.026"), count=4, round=0.003, hide="top bottom", grain="y"), box("wb - 0.06", 0.07, 0.03, [0, "hf - 0.08", "db / 2 - 0.012"], "trim", ALL, round=0.003, hide="left right", grain="x"), box("wb - 0.06", 0.045, 0.03, [0, 0.0705, "db / 2 - 0.012"], "trim", MID, round=0.003, hide="left right", grain="x"),
     # a single slope that drains to the back
     prism(0.022, [["-w / 2", 0], ["w / 2", 0], ["w / 2", "run_"], ["-w / 2", "run_"]], [0, "h - 0.012 - sin(fall) * run_ - 0.011 * cos(fall)", "-d / 2 + 0.012 * sin(fall)"], "tile", ALL, turn=["fall - 90", 180, 0], fit=True, grain="x"), box("w - 0.01", 0.06, 0.016, [0, "h - 0.076", "d / 2 - 0.012"], "trim", MID, round=0.003, grain="x"),
     # doors: boards on ledges, long hinges, a turning latch
     box("lw / planks - 0.003", "lh", 0.018, ["lx + lw * (q + 0.5) / planks", 0.119, "db / 2 + 0.014"], "body", MID, let=dict(k="floor(i / planks)", q="i % planks", lx="-dw / 2 + (lw + 0.004) * k"), count="leaves * planks", round=0.003, grain="y", moves="door"), box("lw", "lh", 0.018, ["-dw / 2 + (lw + 0.004) * i + lw / 2", 0.119, "db / 2 + 0.014"], "body", FAR, count="leaves", hide="left right top bottom", grain="y", moves="door"), box("lw - 0.02", 0.08, 0.016, ["-dw / 2 + (lw + 0.004) * k + lw / 2", "0.119 + (q == 0 ? 0.13 : lh - 0.21)", "db / 2 + 0.031"], "trim", MID, let=dict(k="floor(i / 2)", q="i % 2"), count="leaves * 2", round=0.003, grain="x", moves="door"),
     box("min(0.24, lw - 0.06)", 0.03, 0.005, ["k == 0 ? -dw / 2 + min(0.24, lw - 0.06) / 2 + 0.01 : dw / 2 - min(0.24, lw - 0.06) / 2 - 0.01", "0.119 + (q == 0 ? 0.155 : lh - 0.185)", "db / 2 + 0.0415"], "iron_black", NEAR, let=dict(k="floor(i / 2)", q="i % 2"), count="leaves * 2", round=0.001, moves="door"),
     cyl(0.007, 0.05, ["(k == 0 ? -1 : 1) * (dw / 2 + 0.002)", "0.119 + (q == 0 ? 0.145 : lh - 0.195)", "db / 2 + 0.036"], "iron_black", NEAR, let=dict(k="floor(i / 2)", q="i % 2"), count="leaves * 2"), tube(0.006, [[0, 0, 0], [0, 0, 0.03], [0, 0.12, 0.03], [0, 0.12, 0]], ["leaves == 1 ? dw / 2 - 0.05 : (i == 0 ? -1 : 1) * 0.045", 0.98, "db / 2 + 0.023"], "iron_black", NEAR, count="leaves", bend=0.014, moves="door"),
     # inside: a rail with the long tools, a divider and shelves with pots, tins and a watering can
     box("bay - 0.02", 0.06, 0.02, ["-w / 2 + 0.06 + bay / 2", "hang_y", "-db / 2 + 0.03"], "trim", NEAR, grain="x"), cyl(0.006, "z_ + db / 2 + 0.02", ["x_", "hang_y + 0.03 - (z_ + db / 2 + 0.02) / 2", "-db / 2 + 0.02 + (z_ + db / 2 + 0.02) / 2"], "steel_brushed", NEAR, let=nail, count="tools_", turn=[90, 0, 0]),
     cyl(0.013, 1.12, ["x_", "hang_y - 1.0", "z_ + 0.018"], ["oak_pale", "oak_natural"], NEAR, let=nail, count="tools_", grain="y"),
     hang(0, prism(0.005, [[-0.03, -0.3, 0.02], [0.03, -0.3, 0.02], [0.085, -0.2, 0.03], [0.088, 0, 0.006], [-0.088, 0, 0.006], [-0.085, -0.2, 0.03]], ["x_", "hang_y - 0.92", "z_ + 0.018"], "steel_brushed", NEAR, turn=[4, 0, 0]), tube(0.01, [[-0.05, 0, 0], [-0.045, 0.075, 0], [0.045, 0.075, 0], [0.05, 0, 0], [-0.05, 0, 0]], ["x_", "hang_y + 0.1", "z_ + 0.018"], "plastic_red", NEAR, bend=0.012)),
     hang(1, box(0.3, 0.02, 0.016, ["x_", "hang_y - 1.02", "z_ + 0.03"], "lacquer_sage", NEAR, round=0.003)), box(0.006, 0.07, 0.006, [hook("floor(i / 11) * 4 + 1") + " - 0.14 + 0.028 * (i % 11)", "hang_y - 1.085", "-db / 2 + 0.2"], "lacquer_sage", NEAR, count="floor((tools_ + 2) / 4) * 11", hide="top"),
     hang(2, tube(0.007, [[0, 0.06, 0], [0, -0.05, 0.0], [0, -0.08, 0.06]], ["x_", "hang_y - 1.02", "z_ + 0.018"], "steel_brushed", NEAR, bend=0.02), prism(0.004, [[-0.08, -0.06, 0.004], [0.08, -0.06, 0.004], [0.07, 0.05, 0.02], [-0.07, 0.05, 0.02]], ["x_", "hang_y - 1.12", "z_ + 0.085"], "steel_brushed", NEAR, turn=[-28, 0, 0])),
     hang(3, box(0.26, 0.05, 0.045, ["x_", "hang_y - 1.03", "z_ + 0.018"], "plastic_blue", NEAR, round=0.006), box(0.25, 0.13, 0.04, ["x_", "hang_y - 1.155", "z_ + 0.018"], "rope_sisal", NEAR)),
     on("w >= 1.05", [box(0.018, "hb - 0.13", "db - 0.09", ["-w / 2 + 0.06 + bay", 0.092, -0.01], "body", NEAR, grain="y"), box("room - 0.02", 0.018, "db - 0.1", ["w / 2 - 0.06 - room / 2", "0.092 + rack * (i + 1)", -0.012], "body", NEAR, count="shelves", round=0.002, grain="x"),
                       lathe([[0, 0], [0.052, 0], [0.07, 0.1], [0.078, 0.1], [0.078, 0.128], [0.068, 0.128], [0.058, 0.05]], ["w / 2 - 0.06 - room / 2 + (i - (pots - 1) / 2) * 0.17", 0.092, "0.02 + 0.04 * (i % 2)"], "terracotta", NEAR, count="rack > 0.16 ? pots : 0"),
                       cyl("0.036 + 0.012 * rand(i)", "0.1 + 0.05 * rand(i + 3)", ["w / 2 - 0.06 - room / 2 + (i % pots - (pots - 1) / 2) * 0.17", "0.11 + rack * (floor(i / pots) + 1)", "0.03 - 0.05 * rand(i + 6)"], ["plastic_white", "steel_brushed", "plastic_green", "plastic_yellow"], NEAR, count="shelves > 1 && rack > 0.18 ? pots * (shelves - 1) : 0", pick="floor(rand(i + 8) * 3.99)"),
                       cyl(0.085, 0.15, ["w / 2 - 0.06 - room / 2 + 0.03", "0.11 + rack * shelves", 0], "plastic_green", NEAR, top=0.075, round=0.005), tube(0.011, [[-0.07, 0.03, 0], [-0.17, 0.16, 0]], ["w / 2 - 0.06 - room / 2 + 0.03", "0.11 + rack * shelves", 0], "plastic_green", NEAR), tube(0.008, [[0.075, 0.03, 0], [0.12, 0.09, 0], [0.09, 0.19, 0], [-0.03, 0.19, 0], [-0.06, 0.145, 0]], ["w / 2 - 0.06 - room / 2 + 0.03", "0.11 + rack * shelves", 0], "plastic_green", NEAR, bend=0.03)])],
    dict(wb="w - 0.1", db="d - 0.12", fall="atan2(0.15 * d, d)", run_="(d - 0.012) / cos(fall)", hf="h - 0.044 - tan(fall) * (d / 2 - db / 2)", hb="hf - tan(fall) * db", leaves="w < 0.9 ? 1 : 2", dw="wb - 0.07", lw="(dw - (leaves - 1) * 0.004) / leaves", lh="hf - 0.205", planks="max(3, round(lw / 0.13))", laths="max(3, round(db / 0.15))",
         bay="w >= 1.05 ? (w - 0.12) * 0.56 : w - 0.12", room="w - 0.12 - bay", tools_="min(tools, max(1, floor(bay / 0.15)))", hang_y="min(1.36, hb - 0.22)", rack="(hb - 0.42) / shelves", pots="max(1, floor((room - 0.03) / 0.17))"),
    clear=dict(front="lw + 0.1"), over=0.03, moving=[dict(id="door", name=two("Portas", "Doors"), kind="hinge", axis=[0, 1, 0], each="leaves", at=["(i == 0 ? -1 : 1) * dw / 2", 0, "db / 2 + 0.036"], open="i == 0 ? -108 : 108", seconds=0.9)],
    anchors=[anchor("handle", "hand", ["leaves == 1 ? dw / 2 - 0.05 : 0.045", 1.04, "d / 2 + 0.08"], 180), anchor("stand", "stand", [0, 0, "d / 2 + 0.55"], 180)], facts=[fact("tools", "Ferramentas", "Tools", "tools_"), fact("volume", "Volume interno", "Inside volume", "(wb - 0.04) * (db - 0.04) * hb * 1000", "count")])

# ------------------------------------------------------------------ greenhouse
half_arch = [k * 22.5 for k in range(1, 8)]
span_at = lambda x: f"(form == 0 ? he + (hr - he) * (1 - abs({x}) / x0) : he + (hr - he) * sqrt(max(0, 1 - ({x}) * ({x}) / (x0 * x0))))"  # the height of the roof over x
arch_point = lambda a, out="0": [f"-(x0 + {out}) * cos({a})", f"he + (hr - he + {out}) * sin({a})"]
rib = lambda out="0", foot="0": [[f"-(x0 + {out})", foot, 0], [f"-(x0 + {out})", "he", 0], *[[*arch_point(a, out), 0] for a in half_arch], [f"x0 + {out}", "he", 0], [f"x0 + {out}", foot, 0]]
frame_g = lambda out="0", foot="0": [[f"-(x0 + {out})", foot, 0], [f"-(x0 + {out})", "he", 0], [0, f"hr + {out}", 0], [f"x0 + {out}", "he", 0], [f"x0 + {out}", foot, 0]]
crown_y = "(form == 0 ? he + (hr - he) * 0.617 : he + (hr - he) * 0.924) + skin_"  # where the opening lights end; over x = 0.383 of the half span
light = lambda z0, z1: [["s_ * 0.004", "hr + skin_", z0], ["s_ * 0.004", "hr + skin_", z1], ["s_ * 0.383 * (x0 + skin_)", crown_y, z1], ["s_ * 0.383 * (x0 + skin_)", crown_y, z0]]
end_gable = [["-x0", "foot"], ["-x0", "he"], [0, "hr"], ["x0", "he"], ["x0", "foot"]]
end_arch = [["-x0", "foot"], ["-x0", "he"], *[arch_point(a) for a in half_arch], ["x0", "he"], ["x0", "foot"]]


def end_wall(outline, z, when, door):
    """The clear end of the house, cut round the door."""
    turned = list(reversed(outline))  # anticlockwise: up on the right, down on the left
    gap = [["-dw / 2", "foot"], ["-dw / 2", "dh"], ["dw / 2", "dh"], ["dw / 2", "foot"]] if door else []
    return prism(0.006, [*turned, *gap], [0, 0, z], "cover", ALL, when=when)


pot_x = "(b == 2 ? (i % 2 == 0 ? -0.28 : 0.28) : (b == 0 ? -1 : 1) * (x0 - 0.12 - deck / 2) + ((k % 2) - 0.5) * deck * 0.5)"
potted = dict(b="k % benches_", pz_="-d / 2 + 0.7 + (d - 1.4) * (floor(k / benches_) + 0.5) / max(1, ceil(pots / benches_))", px_=pot_x)
greenhouse = recipe("greenhouse", "Greenhouse", M + "modules of 1.50 to 3.00 m, headroom of 2.00 to 3.00 m, galvanised steel tube of 60 mm, glass of 4 to 6 mm or film of 150 microns, roof vent opening of 15 to 25% of the area, benches at 80 cm", ["w", "h", "d"],
    [W(6, 3, 12), D(12, 4, 36, "Comprimento", "Length"), H(4, 2.6, 6, "Altura da cumeeira", "Ridge height"), length("eave", "Altura das laterais", "Side height", 2.3, 1.7, 3.5, "y", at=["w / 2", 0, 0], still="floor"), length("bay", "Módulo", "Bay", 2, 1.5, 3, step=0.1), choice("form", "Forma", "Shape", "gable", ("gable", "Duas águas", "Gable"), ("arch", "Arco", "Arch")),
     switch("tables", "Bancadas com plantas", "Benches with plants", True), stuff("cover", "Vidro ou filme", "Glass or film", "glass", "glass"), METAL("alu_white", "Estrutura", "Frame", k="metal paint"), STONE("concrete_fair", "Mureta", "Curb")],
    [# curb, gravel and a path down the middle
     box(0.14, 0.28, "d - 0.02", [f"{side} * (w / 2 - 0.08)", 0, 0], "stone", ALL, count=2, round=0.008, joined=True, grain="z"), box("w - 0.3", 0.279, 0.14, [0, 0, "-d / 2 + 0.08"], "stone", ALL, round=0.008, hide="left right", joined=True, grain="x"), box("(w - 0.3 - dw) / 2", 0.279, 0.14, [f"{side} * (w - 0.3 + dw) / 4", 0, "d / 2 - 0.08"], "stone", ALL, count=2, round=0.008, joined=True, grain="x"),
     box("w - 0.3", 0.02, "d - 0.3", [0, 0, 0], "gravel", ALL, hide="bottom left right front back", joined=True), box("path_", 0.035, "d - 0.17", [0, 0, 0.068], "paving", MID, hide="bottom", joined=True),
     # portals, the lighter ribs between them and the rails that tie them
     on_form(0, bar(0.03, frame_g(foot="0.035"), [0, 0, "-d / 2 + 0.08 + (d - 0.16) * i / bays"], "metal", MID, count="bays + 1"), bar(0.013, frame_g("0.012", "0.28"), [0, 0, "-d / 2 + 0.08 + (d - 0.16) * (i + 0.5) / bays"], "metal", MID, count="bays"), bar(0.035, frame_g(foot="0.035"), [0, 0, "-d / 2 + 0.08 + (d - 0.16) * i / 2"], "metal", FAR, count=3)),
     on_form(1, bar(0.03, rib(foot="0.035"), [0, 0, "-d / 2 + 0.08 + (d - 0.16) * i / bays"], "metal", MID, count="bays + 1"), bar(0.013, rib("0.012", "0.28"), [0, 0, "-d / 2 + 0.08 + (d - 0.16) * (i + 0.5) / bays"], "metal", MID, count="bays"), bar(0.035, rib(foot="0.035"), [0, 0, "-d / 2 + 0.08 + (d - 0.16) * i / 2"], "metal", FAR, count=3)),
     bar(0.022, [[0, 0, "-d / 2 + 0.06"], [0, 0, "d / 2 - 0.06"]], ["i < 2 ? (i * 2 - 1) * x0 : i == 2 ? 0 : (i == 3 ? -1 : 1) * 0.383 * x0", "i < 2 ? he : i == 2 ? hr : " + crown_y + " - skin_", 0], "metal", ALL, count=5), box(0.05, 0.03, "d - 0.1", [f"{side} * (x0 + 0.005)", 0.28, 0], "metal", MID, count=2),
     # the covering: sides, lower roof, then the crown where every other pane opens
     box(0.005, "he - 0.3", "d - 0.1", [f"{side} * (x0 + skin_)", 0.3, 0], "cover", ALL, count=2, hide="top bottom front back"),
     on_form(0, sheet(0.005, [["s_ * (x0 + skin_)", "he", "-d / 2 + 0.05"], ["s_ * (x0 + skin_)", "he", "d / 2 - 0.05"], ["s_ * 0.383 * (x0 + skin_)", crown_y, "d / 2 - 0.05"], ["s_ * 0.383 * (x0 + skin_)", crown_y, "-d / 2 + 0.05"]], [0, 0, 0], "cover", ALL, let=dict(s_=side), count=2)),
     on_form(1, sheet(0.005, [["s_ * (x0 + skin_) * cos(a0)", "he + (hr - he + skin_) * sin(a0)", "-d / 2 + 0.05"], ["s_ * (x0 + skin_) * cos(a0)", "he + (hr - he + skin_) * sin(a0)", "d / 2 - 0.05"], ["s_ * (x0 + skin_) * cos(a0 + 22.5)", "he + (hr - he + skin_) * sin(a0 + 22.5)", "d / 2 - 0.05"], ["s_ * (x0 + skin_) * cos(a0 + 22.5)", "he + (hr - he + skin_) * sin(a0 + 22.5)", "-d / 2 + 0.05"]], [0, 0, 0], "cover", ALL, let=dict(s_=side, a0="floor(i / 2) * 22.5"), count=6)),
     sheet(0.005, light("z_ + 0.004", "z_ + step_ - 0.004"), [0, 0, 0], "cover", ALL, let=dict(s_="i % 2 == 0 ? -1 : 1", z_="-d / 2 + 0.05 + step_ * i"), count="bays"), sheet(0.005, light("z_ + 0.012", "z_ + step_ - 0.012"), [0, 0, 0], "cover", ALL, let=dict(s_="i % 2 == 0 ? 1 : -1", z_="-d / 2 + 0.05 + step_ * i"), count="bays", moves="light"),
     bar(0.012, [*light("z_ + 0.03", "z_ + step_ - 0.03"), light("z_ + 0.03", "z_ + step_ - 0.03")[0]], [0, 0.012, 0], "metal", MID, let=dict(s_="i % 2 == 0 ? 1 : -1", z_="-d / 2 + 0.05 + step_ * i"), count="bays", moves="light"),
     end_wall(end_gable, "-d / 2 + 0.03", "form == 0", False), end_wall(end_gable, "d / 2 - 0.03", "form == 0", True), end_wall(end_arch, "-d / 2 + 0.03", "form == 1", False), end_wall(end_arch, "d / 2 - 0.03", "form == 1", True),
     bar(0.016, [["x_", f"(i < posts_ && abs(x_) < dw / 2 + 0.03) ? dh : 0.28", 0], ["x_", f"{span_at('x_')} - 0.01", 0]], [0, 0, "(i < posts_ ? 1 : -1) * (d / 2 - 0.05)"], "metal", MID, let=dict(x_="-x0 + 2 * x0 * (i % posts_ + 1) / (posts_ + 1)"), count="posts_ * 2"), bar(0.016, [["-x0", "he", 0], ["x0", "he", 0]], [0, 0, "(i == 0 ? 1 : -1) * (d / 2 - 0.05)"], "metal", MID, count=2),
     # double doors of the same bar and glass
     bar(0.026, [["-dw / 2 - 0.01", 0.02, 0], ["-dw / 2 - 0.01", "dh + 0.01", 0], ["dw / 2 + 0.01", "dh + 0.01", 0], ["dw / 2 + 0.01", 0.02, 0]], [0, 0, "d / 2 - 0.045"], "metal", ALL), bar(0.02, [["-lw / 2 + 0.02", 0.065, 0], ["lw / 2 - 0.02", 0.065, 0], ["lw / 2 - 0.02", "dh - 0.045", 0], ["-lw / 2 + 0.02", "dh - 0.045", 0], ["-lw / 2 + 0.02", 0.065, 0]], [f"{side} * (lw / 2 + 0.003)", 0, "d / 2 - 0.026"], "metal", ALL, count=2, moves="door"),
     box("lw - 0.05", 0.05, 0.03, [f"{side} * (lw / 2 + 0.003)", 0.92, "d / 2 - 0.026"], "metal", MID, count=2, hide="left right", moves="door"), box("lw - 0.06", "dh - 0.13", 0.005, [f"{side} * (lw / 2 + 0.003)", 0.08, "d / 2 - 0.026"], "cover", ALL, count=2, hide="left right top bottom", moves="door"), tube(0.008, [[0, 0, 0], [0, 0, 0.03], [0, 0.16, 0.03], [0, 0.16, 0]], [f"{side} * 0.024", 1.04, "d / 2 - 0.006"], "iron_black", NEAR, count=2, bend=0.012, moves="door"),
     # benches along the sides, one more in the middle of a wide house, and their pots
     on("tables", [box("i == 2 ? 1.2 : deck", 0.03, "d - 0.9", ["i == 2 ? 0 : (i == 0 ? -1 : 1) * (x0 - 0.12 - deck / 2)", 0.78, "-0.05"], "galvanised", ALL, count="benches_", grain="z"), box(0.02, 0.07, "d - 0.88", ["b == 2 ? (i % 2 - 0.5) * 1.22 : (b == 0 ? -1 : 1) * (x0 - 0.12 - deck / 2) + (i % 2 - 0.5) * (deck + 0.02)", 0.775, "-0.05"], "galvanised", MID, let=dict(b="floor(i / 2)"), count="benches_ * 2", hide="bottom"),
                   bar(0.016, [["-0.5 * wide_ + 0.04", 0.02, 0], ["-0.5 * wide_ + 0.04", 0.765, 0], ["0.5 * wide_ - 0.04", 0.765, 0], ["0.5 * wide_ - 0.04", 0.02, 0]], ["b == 2 ? 0 : (b == 0 ? -1 : 1) * (x0 - 0.12 - deck / 2)", 0, "-d / 2 + 0.6 + (d - 1.3) * floor(i / benches_) / (legs - 1)"], "galvanised", NEAR, let=dict(b="i % benches_", wide_="b == 2 ? 1.2 : deck"), count="legs * benches_"),
                   box("0.17 + 0.05 * rand(i + 4)", 0.16, "0.17 + 0.05 * rand(i + 4)", ["px_", 0.811, "pz_"], ["terracotta", "plastic_black"], MID, taper=0.78, let=dict(k="i", **potted), count="pots", pick="floor(rand(i) * 1.99)", hide="bottom"),
                   card_("clump", ["leaf_hedge", "leaf_lime", "leaf_deep"], "0.36 + 0.14 * rand(k)", "0.34 + 0.2 * rand(k + 50)", "2 * pots", dict(k="floor(i / 2)", **{**potted, "px_": pot_x.replace("i % 2 ==", "k % 2 ==")}), ["px_", 0.9, "pz_"], [-14, "i * 90 + 60 * rand(k + 9)", 0], MID, pick="floor(rand(k + 20) * 2.99)", when="rand(k + 31) < 0.6"),
                   card_("spray", ["leaf_hedge", "leaf_lime", "leaf_deep"], "0.34 + 0.14 * rand(k)", "0.42 + 0.26 * rand(k + 50)", "2 * pots", dict(k="floor(i / 2)", **{**potted, "px_": pot_x.replace("i % 2 ==", "k % 2 ==")}), ["px_", 0.93, "pz_"], [-14, "i * 90 + 60 * rand(k + 9)", 0], MID, pick="floor(rand(k + 20) * 2.99)", when="rand(k + 31) >= 0.6"),
                   box("i == 2 ? 0.9 : deck * 0.8", 0.35, "d - 1.4", ["i == 2 ? 0 : (i == 0 ? -1 : 1) * (x0 - 0.12 - deck / 2)", 0.82, "-0.05"], "leaf_hedge", FAR, count="benches_", hide="bottom")])],
    dict(x0="w / 2 - 0.09", skin_="0.036", hr="h - 0.066", he="min(eave, hr - 0.5)", foot="0.28", bays="max(2, round(d / bay))", step_="(d - 0.1) / bays", dw="min(1.6, w * 0.4)", dh="min(2.1, he - 0.06)", lw="dw / 2", posts_="max(3, 2 * round(x0 / 1.1) - 1)", deck="min(0.95, x0 - 0.75)", path_="w > 7.2 ? 0.9 : min(1.5, 2 * (x0 - 0.12 - deck) - 0.1)", benches_="w > 7.2 ? 3 : 2", legs="clamp(1 + round((d - 1.3) / 2), 2, 14)", pots="min(108, benches_ * round((d - 1.4) / 0.3))"),
    clear=dict(front=1), over=0.04, moving=[dict(id="door", name=two("Portas", "Doors"), kind="hinge", axis=[0, 1, 0], each=2, at=["(i == 0 ? -1 : 1) * dw / 2", 0, "d / 2 - 0.006"], open="i == 0 ? -100 : 100", seconds=1), dict(id="light", name=two("Ventilação do teto", "Roof lights"), kind="hinge", axis=[0, 0, 1], each="bays", at=[0, "hr + skin_", 0], open="i % 2 == 0 ? 32 : -32", seconds=2)],
    anchors=[anchor("in", "walk", [0, 0.04, "d / 2 + 0.6"], 180), anchor("work", "stand", ["(i % 2 == 0 ? -1 : 1) * path_ * 0.25", 0.04, "-d / 2 + d * (i + 0.5) / 4"], "i % 2 == 0 ? -90 : 90", count=4, when="tables")], facts=[fact("area", "Área interna", "Inside area", "(w - 0.3) * (d - 0.3)", "m2"), fact("bays", "Módulos", "Bays", "bays"), fact("bench", "Metros de bancada", "Metres of bench", "tables ? benches_ * (d - 0.9) : 0", "m")])

held(statue, "pw", "max(pw, (h - ph) * 0.32)")  # a plinth that carries what stands on it
held(garden_fountain, "w", "form == 0 ? max(w, h / 1.6) : w")

if __name__ == "__main__":
    save(bench, planter, doghouse, bird_bath, statue, garden_fountain, garden_swing, porch_swing, hammock, clothes_line, vegetable_bed, shed, tool_shed, greenhouse)
