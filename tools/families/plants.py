"""nature.plants: shrubs, flowers, grasses, ferns and bamboo; the others are in plants2.py and plants3.py. Usage: python3 tools/families/plants.py
Leaves are cards with the pictures of tools/make_plants.py. The same large cards serve the three levels, so that outline and tone hold; the near
view adds small ones between them."""
import sys
from math import cos, pi, sin

from lib import *
from tree_kit import facing
from plant_bodies import body, bowed
from tree_growth import limbed

M = "Usual sizes: "
W = lambda v, lo, hi, axis="x", pt="Largura", en="Width": length("w", pt, en, v, lo, hi, axis)
D = lambda v, lo, hi: length("d", "Comprimento", "Length", v, lo, hi, "z")
H = lambda v, lo, hi, pt="Altura", en="Height": length("h", pt, en, v, lo, hi, "y")
DENSE = lambda v=0.7: ratio("dense", "Densidade", "Density", v, 0.2, 1)
BLOOM = lambda v, when=None: ratio("bloom", "Flores", "Flowers", v, when=when)
LEAF = lambda v="leaf_hedge", when=None: stuff("leaf", "Cor da folha", "Leaf colour", v, "leaf", when)
FLOWER = lambda v="flower_pink", when=None, id="flower", pt="Cor da flor", en="Flower colour": stuff(id, pt, en, v, "flower", when)
area = lambda is_="w * d": fact("area", "Área", "Area", is_, "m2")
r = lambda k: f"rand(i * 11 + {k})"

# ------------------------------------------------------------------ how a card is laid


def along(lean, az, roll="0"):
    """A part whose up leans `lean` degrees from upright towards `az`, turned by `roll` about its own length: (its sums, its turn). Its up is (yx, yy, yz)."""
    return dict(ce=f"cos({lean})", se=f"sin({lean})", ca=f"-cos({az})", sa=f"-sin({az})", cf=f"cos({roll})", sf=f"sin({roll})",
                xx="ca * cf - ce * sa * sf", xy="-se * sf", xz="-sa * cf - ce * ca * sf", yx="-se * sa", yy="ce", yz="-se * ca"), ["atan2(yz, ce * ca * cf - sa * sf)", "atan2(-xz, sqrt(xx * xx + xy * xy))", "atan2(xy, xx)"]


def lying(picture, m, many, own, middle, el, az, size, levels, spin="360 * " + r(9), **k):
    """Cards that lie on a body: `middle` is where each one's middle stands."""
    sums, turn = facing("up_", "to_", spin)
    return body(picture, m, "wide_", "wide_", many, sums, [f"{q} - wide_ / 2 * y{a}" for q, a in zip(middle, "xyz")], turn, levels, more={**own, "wide_": size, "up_": el, "to_": az}, **k)


def rising(picture, m, many, own, foot, lean, az, wide, long, levels, **k):
    """Cards that stand on their foot and lean `lean` degrees from upright towards `az`, their face up."""
    return body(picture, m, wide, long, many, {}, foot, [f"-({lean})", f"({az}) + 180", 0], levels, more=own, **k)


def arch(picture, m, many, own, foot, az, wide, long, lean0, lean1, levels, **k):
    """A long leaf: from `lean0` degrees at its foot it bends over to `lean1` at its tip."""
    return bowed(f"{picture}_whole", m, many, own, foot, az, wide, long, lean0, lean1, levels, **k)


SPOT = dict(ux="(i * 0.7548776662 + rand(91)) % 1 - 0.5", uz="(i * 0.5698402910 + rand(92)) % 1 - 0.5")  # spread evenly over an area, however many there are
CELLS = lambda each: dict(gx=f"max(1, round(w / {each}))", gz=f"max(1, round(d / {each}))", plants="gx * gz")
HOLD = lambda each: dict(c_=f"floor(i / ({each}))", k_=f"i % ({each})", bx="((c_ % gx + 0.5 + 0.3 * (rand(c_ * 7 + 41) - 0.5) * (gx > 1 ? 1 : 0)) / gx - 0.5) * w", bz="((floor(c_ / gx) + 0.5 + 0.3 * (rand(c_ * 7 + 42) - 0.5) * (gz > 1 ? 1 : 0)) / gz - 0.5) * d")  # copy i is part k_ of plant c_ of the bed


def dome(picture, m, many, size, levels, seed=0, low=-0.6, lump="lumps", grow="1", tilt=26, up=(30, 0.6), own=None, k="i", each=None, lean=None, at=("0", "cy", "0"), radii=("rx", "ry", "rz"), **more):
    """A crown: cards spread evenly over an egg that swells and sinks a little, each one looking out and up (`up`: at its waist, and how much more
    for each degree higher). With `own` and `k` there are several crowns of `each` cards."""
    sums = dict(own or {}, rise_=f"1 - ({k} + 0.5) / ({each or many}) * {1 - low}", e_="atan2(rise_, sqrt(max(0, 1 - rise_ * rise_)))", a_=f"{k} * 137.508 + 360 * rand({seed + 7})",
                f_=f"({grow}) * (1 + {lump} * (sin(a_ * 2 + e_ * 1.7 + 360 * rand(5)) + sin(a_ * 3 - e_ * 3 + 360 * rand(6))) / 2)")
    middle = [f"{at[0]} + {radii[0]} * f_ * cos(e_) * sin(a_)", f"{at[1]} + {radii[1]} * f_ * rise_", f"{at[2]} + {radii[2]} * f_ * cos(e_) * cos(a_)"]
    apart = (f" + {lean} * (i % 3 == 0 ? 1 : -0.5)", f" + {lean} * (i % 3 == 0 ? 0 : i % 3 == 1 ? 1 : -1)") if lean else ("", "")  # three cards to a head, leaning apart
    return lying(picture, m, many, sums, middle, f"clamp({up[0]} + {up[1]} * e_ + {2 * tilt} * ({r(seed + 1)} - 0.5){apart[0]}, -5, 88)", f"a_ + {3 * tilt} * ({r(seed + 2)} - 0.5){apart[1]}", f"({size}) * (0.8 + 0.4 * {r(seed + 3)})", levels, **more)


# ------------------------------------------------------------------ shrubs
def shoots(picture, m, many, size, levels, seed, low=-0.3, **k):
    """Young twigs that stand out of a crown and break its outline."""
    rnd = lambda q: f"rand(i * 11 + {seed + q})"
    own = dict(rise_=f"1 - (i + 0.5) / ({many}) * {1 - low}", e_="atan2(rise_, sqrt(max(0, 1 - rise_ * rise_)))", a_=f"i * 137.508 + 360 * rand({seed})", s_=f"({size}) * (0.75 + 0.5 * {rnd(1)})", **{f"b{q}": f"r{q} * (1 - s_ * 0.62 / min(max(rx, ry), 2 * r{q}))" for q in "xyz"})
    return rising(picture, m, many, own, ["bx * cos(e_) * sin(a_)", "cy + by * rise_", "bz * cos(e_) * cos(a_)"], f"clamp(78 - e_ * 0.85, 4, 84) + 24 * ({rnd(2)} - 0.5)", f"a_ + 50 * ({rnd(3)} - 0.5)", "s_ * 0.8", "s_", levels, **k)


PICKS = ("bush", "bush_fine", "bush_long")
FOLIAGE = lambda v="broad": choice("foliage", "Tipo de folha", "Leaf type", v, ("broad", "Larga", "Broad"), ("fine", "Miúda", "Small"), ("long", "Comprida", "Long"))
# on a thin plant (`slim`) the leaves are smaller and there are more of them; `least` is how small they may be and still cover it: a thin side makes room for it.
# The heart is a cushion, or a round plate where one side is far less than the two others.
EGG = lambda base, most, **k: dict(least=f"1.5 * sqrt((w * d + w * h + d * h) / {most})", rx="min(w / 2 * 0.84, max(w * 0.2, w / 2 - least * 0.4))", ry="h * 0.46", rz="min(d / 2 * 0.84, max(d * 0.2, d / 2 - least * 0.4))", cy="h * 0.48", skin="2.72 * (rx * rz + rx * ry + rz * ry)", slim="min(min(w, d), h)", thin="min(min(rx, rz), ry)", plate="thin < 0.4 * (rx + ry + rz - thin - max(max(rx, rz), ry))", many=f"clamp(round(max(2.72 * ((w * d + w * h + d * h) * 0.18) * ({base}), skin * (8 + 6 * dense) / (slim * slim))), 40, {most})", big="sqrt(skin / many) * 2.15", hearts="clamp(round(max(w, d) / min(min(w, d), h)), 1, 3)", hr="min(min(rx, rz), ry) * 0.86", **k)
HEART = [puff("rx * 1.44", "ry * 1.5", "rz * 1.44", [0, "cy - ry * 0.8", 0], "leaf", MID, round="min(rx, min(ry, rz)) * 0.7", crown="ry * 0.12", when="!plate"),
         prism("1.4 * thin", [[f"0.8 * (rx > thin ? rx : rz) * {cos(k * pi / 8):.4f}", f"0.8 * (ry > thin ? ry : rz) * {sin(k * pi / 8):.4f}"] for k in range(16)], [0, "cy", 0], "leaf", ALL, turn=["ry > thin ? 0 : 90", "rx > thin ? 0 : 90", 0], round="thin * 0.3", when="plate"),
         ball("hr", ["w > d ? (hearts > 1 ? (i / (hearts - 0.999) * 2 - 1) * (rx - hr) : 0) : 0", "max(cy - ry * 0.1, hr)", "w > d ? 0 : (hearts > 1 ? (i / (hearts - 0.999) * 2 - 1) * (rz - hr) : 0)"], "leaf", FAR, count="plate ? 0 : hearts")]
STEMS = tube("0.007 + 0.008 * rand(i + 60)", [[0, 0, 0], ["rx * 0.16 * sin(a_)", "h * 0.22", "rz * 0.16 * cos(a_)"], ["rx * 0.5 * sin(a_)", "h * 0.45", "rz * 0.5 * cos(a_)"]], ["rx * 0.12 * sin(a_)", 0, "rz * 0.12 * cos(a_)"], "bark", MID, let=dict(a_="i * 137.5 + 40 * rand(i + 50)"), count=7)
LEAVES = [dome(p, "leaf", f"foliage == {k} ? many : 0", "big", ALL, low=-0.66, tilt=30) for k, p in enumerate(PICKS)]


def grown_shrub(leaves_, when, deep, **shape):
    """A shrub left to grow: stems that leave the ground together, bend outwards and fork, twigs with their leaves in layers. `leaves_`: (picture, when it is asked for). `deep`: how deep it is for its width. Gives (let, parts)."""
    let, made = None, []
    for n, (picture, asked) in enumerate(leaves_):
        own, parts = limbed(picture, first=dict(bole="0.012 * h", age="0.5", lean="0"), **shape)
        let = {**own, "cs": f"min({own['cs']}, 0.42 * d)"}  # a thin one has shorter twigs
        wood_ = [p for p in parts if not p.get("picture")]
        for p in (wood_ if n == 0 else []) + [p for p in parts if p.get("picture")]:
            p = dict(p)
            test = " && ".join(x for x in (when, asked if p.get("picture") else None, p.get("when")) if x)
            if p.get("count") == "nt":
                p["levels"] = NEAR  # from farther off its leaves hide them
            if p["shape"] == "skin":
                p["path"] = [[x, y, f"({z}) * ({deep})"] for x, y, z in p["path"]]
            else:
                p["at"] = [p["at"][0], p["at"][1], f"({p['at'][2]}) * ({deep})"]
            made.append({**p, "when": test})
    return let, made


NATURAL, NATURAL_PARTS = grown_shrub([("leafy", "foliage == 0"), ("tiny", "foliage == 1"), ("mango", "foliage == 2")], "form == 0", "d / w", thick=0.0062, flare=1.0, roots=0, crooked=0.01, into=0.015, limbs=(5, 1.0, 7), rise=(-0.45, 0.74), arch=0.62, inner=0.62, share=1.35, snake=0.09, per=5, fork=44, lift=16, spread=0.62, crown=0.44, low=-0.95, full=1.1,
                                      twigs=4, layer="plate", droop=6, tilt=40, card=(0.46, 0.16, 0.05, 0.62))
only = lambda parts: [{**p, "when": f"form == 1 && ({p['when']})" if p.get("when") else "form == 1"} for p in flat_list(parts)]
shrub = recipe("shrub", "Shrub", M + "garden shrub 0.50 to 3.00 m high and about as wide, leaves of 2 to 8 cm, branches from the ground up", ["w", "h", "d"],
    [W(1.4, 0.4, 4), D(1.4, 0.4, 4), H(1.2, 0.3, 3.5), FOLIAGE(), choice("form", "Poda", "Trim", "natural", ("natural", "Natural", "Natural"), ("rounded", "Arredondada", "Rounded")), DENSE(), LEAF()],
    [NATURAL_PARTS, only([HEART, STEMS, LEAVES])], {**NATURAL, **EGG("20 + 16 * dense", 140, lumps="0.03")}, over="0.08 + max(0.7 * big, 1.1 * cs)", loose=True)

PROUD = lambda k, out: dict(radii=[f"min({q} * {k}, {q} + {out})" for q in ("rx", "ry", "rz")])  # flowers stand a little out of the crown
TOP_DROP = " - 0.05 * max(0, rise_)"  # the leaves close flat at the top: a head there sits lower, or it hovers
LOW_TOP = lambda proud: dict(radii=[proud["radii"][0], f"({proud['radii'][1]}{TOP_DROP})", proud["radii"][2]])
BLOSSOM = dict(seed=600, low=-0.42, up=(24, 0.7), lump="lumps")
flowering = recipe("shrub_flowering", "Flowering shrub", M + "azalea of 0.60 to 1.50 m with flowers of 4 to 6 cm in clusters, hydrangea of 0.80 to 1.50 m with heads of 15 to 25 cm, hibiscus of 1.00 to 3.00 m with flowers of 8 to 15 cm", ["w", "h", "d"],
    [W(1.3, 0.4, 3.6), D(1.3, 0.4, 3.6), H(1.15, 0.35, 3), choice("kind", "Espécie", "Species", "azalea", ("azalea", "Azaleia", "Azalea"), ("hydrangea", "Hortênsia", "Hydrangea"), ("hibiscus", "Hibisco", "Hibiscus")), DENSE(), BLOOM(0.7), LEAF(), FLOWER("flower_magenta", "bloom > 0")],
    [HEART, STEMS, dome("bush_fine", "leaf", "kind == 0 ? many : 0", "big", ALL, low=-0.66),
     dome("bush", "leaf", "kind > 0 ? many : 0", "big", ALL, low=-0.66),
     dome("posy", "flower", "kind == 0 ? heads : 0", "min(0.30, slim * 0.6)", ALL, as_="loose", **PROUD(1.05, 0.04), **BLOSSOM), dome("posy", "flower", "kind == 0 ? 2 * heads : 0", "min(0.20, slim * 0.45)", NEAR, as_="loose", **PROUD(1.06, 0.05), **{**BLOSSOM, "seed": 700}),
     dome("posy", "flower", "kind == 1 ? heads : 0", "min(0.25, slim * 0.5)", ALL, **LOW_TOP(PROUD(1.13, 0.08)), **BLOSSOM), dome("posy", "flower", "kind == 1 ? heads * 3 : 0", "min(0.17, slim * 0.35)", NEAR, 600, low=-0.42, up=(24, 0.7), tilt=0, radii=[f"(min({q} * 1.13, {q} + 0.08) + min(0.03, 0.03 * {q} / rx){TOP_DROP if q == 'ry' else ''})" for q in ("rx", "ry", "rz")], k="floor(i / 3)", each="heads", lean="34"),
     dome("hibiscus", "flower", "kind == 2 ? heads : 0", "min(0.15, slim * 0.35)", ALL, **PROUD(1.15, 0.09), **BLOSSOM)],
    EGG("17 + 14 * dense", 112, lumps="0.1", heads="min(40, round(bloom * skin * (kind == 0 ? 24 : kind == 1 ? 13 : 12)))"), over="0.03 + 0.7 * big", loose=True)

# a clipped plant: where each card lies on a block (its five faces by their share), a ball, a cone, or balls on a stem
FACE = dict(u_="(i * 0.61803 + rand(3)) % 1 * (2 * w * h + 2 * d * h + w * d)", fa="u_ < w * h ? 0 : u_ < 2 * w * h ? 1 : u_ < 2 * w * h + d * h ? 2 : u_ < 2 * (w + d) * h ? 3 : 4", p_="(i * 0.7548777 + rand(4)) % 1 - 0.5", q_="(i * 0.5698403 + rand(8)) % 1",
            px="fa < 2 || fa == 4 ? p_ * (w - s0) : (fa == 2 ? 1 : -1) * (w / 2 - 0.03)", py="fa == 4 ? h - 0.05 : s0 / 2 + q_ * (h - s0)", pz="fa < 2 ? (fa == 0 ? 1 : -1) * (d / 2 - 0.03) : fa == 4 ? (q_ - 0.5) * (d - s0) : p_ * (d - s0)")


def clipped(many, size, levels, seed):
    jitter = f"24 * ({r(seed + 1)} - 0.4)"
    cone = dict(q_="1 - sqrt(1 - (i + 0.5) / many_ * 0.985)", a_="i * 137.508")
    return [lying("bush_fine", "leaf", f"form == 0 ? {many} : 0", dict(s0=size, **FACE), ["px", "py", "pz"], f"(fa == 4 ? 84 : 14) + {jitter}", f"(fa == 0 ? 0 : fa == 1 ? 180 : fa == 2 ? 90 : 270) + 24 * ({r(seed + 2)} - 0.5)", f"s0 * (0.9 + 0.2 * {r(seed)})", levels),
            dome("bush_fine", "leaf", f"form == 1 ? {many} : 0", size, levels, seed, low=-0.84, lump="0", tilt=9, up=(12, 0.9), at=("0", "h / 2", "0"), radii=("(w / 2 - 0.05)", "(h / 2 - 0.04)", "(d / 2 - 0.05)")),
            lying("bush_fine", "leaf", f"form == 2 ? {many} : 0", dict(many_=many, **cone), ["(w / 2 - 0.04) * (1 - q_) * sin(a_)", "0.10 + (h - 0.12) * q_", "(d / 2 - 0.04) * (1 - q_) * cos(a_)"], f"slope + {jitter}", f"a_ + 24 * ({r(seed + 2)} - 0.5)", f"({size}) * (0.9 + 0.2 * {r(seed)}) * (1 - 0.35 * q_)", levels),
            dome("bush_fine", "leaf", f"form == 3 ? 3 * floor(({many}) / 3) : 0", f"({size}) * (1 - 0.2 * b_)", levels, seed, low=-0.9, lump="0", tilt=9, up=(12, 0.9), own=dict(b_="i % 3", br="ball_r * (1 - 0.24 * b_)", by="h - ball_r * (b_ == 0 ? 4.27 : b_ == 1 ? 2.12 : 0.52)"), k="floor(i / 3)", each=f"floor(({many}) / 3)", at=("0", "by", "0"), radii=("(br * flat_x)", "br", "(br * flat_z)"))]


topiary = recipe("hedge_plant", "Clipped shrub", M + "boxwood or myrtle clipped at 30 cm to 2.50 m, leaves of 1 to 2.5 cm, clipped straight, as a ball, as a cone or as balls on a trunk", ["w", "h", "d"],
    [W(0.9, 0.3, 3), D(0.9, 0.3, 3), H(0.9, 0.3, 3), choice("form", "Poda", "Trim", "ball", ("block", "Bloco", "Block"), ("ball", "Bola", "Ball"), ("cone", "Cone", "Cone"), ("tiers", "Bolas em tronco", "Balls on a stem")), DENSE(), LEAF("leaf_deep")],
    [puff("w - 0.12", "h - 0.08", "d - 0.12", [0, 0.02, 0], "leaf", ALL, round=0.04, crown=0.003, when="form == 0"), puff("w - 0.14", "h - 0.12", "d - 0.14", [0, 0.05, 0], "leaf", MID, round="min(w, min(d, h)) * 0.46", crown="min(w, h) * 0.04", when="form == 1"),
     ball("min(min(w, d), h) / 2 - 0.04", [0, "h / 2", 0], "leaf", FAR, when="form == 1"), box("w * 0.64", "h * 0.88", "d * 0.64", [0, 0.06, 0], "leaf", ALL, when="form == 2", turn=[180, 0, 0], taper=0.1),
     ball("ball_r * (1 - 0.24 * i) * 0.86 * min(1, min(flat_x, flat_z))", [0, "h - ball_r * (i == 0 ? 4.27 : i == 1 ? 2.12 : 0.52)", 0], "leaf", ALL, count="form == 3 ? 3 : 0"), cyl("clamp(h * 0.018, 0.012, 0.035)", "h * 0.8", [0, 0, 0], "bark", ALL, when="form == 3"), cyl("clamp(min(w, d) * 0.03, 0.012, 0.04)", 0.12, [0, 0, 0], "bark", MID, when="form < 3"),
     clipped("many", "size_", ALL, 0), clipped("fine", "size_ * 0.72", NEAR, 300)],
    dict(ball_r="h / 5.4", flat_x="w / 2 / ball_r", flat_z="d / 2 / ball_r", slope="atan2(min(w, d) / 2, h) + 6", skin="form == 0 ? 2 * (w + d) * h + w * d : form == 1 ? 1.05 * (w * d + w * h + d * h) : form == 2 ? 0.9 * (w + d) * h : 9 * w * d", many="clamp(round(skin * (26 + 14 * dense)), 45, 142)", fine="round(many * 0.95)", size_="min(sqrt(skin / many) * 1.75, min(0.6, form == 3 ? ball_r * 0.85 : min(min(w, d), h) * 0.55))"),
    over=0.30, loose=True)

# ------------------------------------------------------------------ flowers
rim = lambda n_, long, deep, x, z, **k: box(f"{long} / {n_} - 0.006", "hr + 0.012 * rand(i + 5) * (edge == 1 ? 1 : 0)", deep, [x, 0, z], "rim", MID, round="edge == 1 ? 0.018 : 0.005", hide="bottom", **k)
IN_BED = dict(jit="layout == 0 ? 0.8 : 0.25", ux="(i % beds % gx + 0.5 + jit * (rand(i * 11 + 91) - 0.5)) / gx - 0.5", uz="(floor(i % beds / gx) + 0.5 + jit * (rand(i * 11 + 92) - 0.5)) / gz - 0.5", px="ux * (a - min(hs * 0.7, a * 0.6))", pz="uz * (b - min(hs * 0.7, b * 0.6))")
HIGH = dict(IN_BED, hy="h - 0.03 - 0.2 * h * rand(i * 11 + 30)", qx="px", qz="pz")  # the bunches on top, and those that fill in between them
LOW = dict(IN_BED, hy="h - 0.05 - 0.36 * h * rand(i * 11 + 40)", qx="clamp(px + hs * 1.1 * (rand(i * 11 + 41) - 0.5), hs * 0.32 - a / 2, a / 2 - hs * 0.32)", qz="clamp(pz + hs * (layout == 1 ? 0.2 : 1.1) * (rand(i * 11 + 42) - 0.5), hs * 0.32 - b / 2, b / 2 - hs * 0.32)")


def bunches(picture, m, k, spot, size, levels, lift=0, each=1, **more):
    seed = 31 if spot is HIGH else 43
    return lying(picture, m, f"kind == {k} ? {each} * beds : 0", spot, [f"qx + {lift} * ce * sa", f"hy + {lift} * se", f"qz + {lift} * ce * ca"], f"{'46 + 38' if spot is HIGH else '30 + 44'} * rand(i * 11 + {seed})", f"atan2(qx, qz) + 70 * (rand(i * 11 + {seed + 1}) - 0.5)", f"hs * {size}", levels, spin="77 * i", **more)


COLOURS = dict(m=["flower", "flower2"], pick="layout == 1 ? floor(i % beds / gx) % 2 : rand(i * 11 + 33) < 0.5 ? 0 : 1")
flower_bed = recipe("flower_bed", "Flower bed", M + "flower bed with soil 5 to 10 cm above the floor, flowers 15 to 60 cm high, one plant every 15 to 25 cm, edging of 6 to 15 cm", ["w", "h", "d"],
    [W(1.4, 0.5, 5), D(1.4, 0.5, 5), H(0.4, 0.22, 0.8), choice("kind", "Flor", "Flower", "daisy", ("daisy", "Margarida", "Daisy"), ("marigold", "Cravo-de-defunto", "Marigold"), ("bunch", "Beijinho", "Busy lizzie")), choice("layout", "Disposição", "Layout", "mixed", ("mixed", "Misturadas", "Mixed"), ("rows", "Em fileiras", "In rows")),
     choice("edge", "Borda", "Edge", "stones", ("none", "Sem borda", "None"), ("stones", "Pedras", "Stones"), ("bricks", "Tijolos", "Bricks"), ("timber", "Madeira", "Timber")), DENSE(0.8), FLOWER("flower_white", pt="Primeira cor", en="First colour"), FLOWER("flower_pink", id="flower2", pt="Segunda cor", en="Second colour"), LEAF("leaf_fresh"), stuff("rim", "Material da borda", "Edge material", "granite_grey", "stone clay masonry wood", "edge > 0")],
    [box("a", 0.07, "b", [0, 0, 0], "soil", ALL, hide="bottom", round="edge == 0 ? 0.03 : 0"), profile([["-b * 0.46", 0], ["b * 0.46", 0, 0, 0.04]], "a * 0.94", [0, 0.069, 0], "soil", MID, joined=True),
     rim("nx", "w", "eg", "-w / 2 + w * (i % nx + 0.5) / nx", "(i < nx ? 1 : -1) * (d / 2 - eg / 2)", count="edge > 0 ? 2 * nx : 0", grain="x"), box("eg", "hr + 0.012 * rand(i + 95) * (edge == 1 ? 1 : 0)", "(d - 2 * eg) / nz - 0.006", ["(i < nz ? 1 : -1) * (w / 2 - eg / 2)", 0, "-d / 2 + eg + (d - 2 * eg) * (i % nz + 0.5) / nz"], "rim", MID, count="edge > 0 ? 2 * nz : 0", round="edge == 1 ? 0.018 : 0.005", hide="bottom", grain="z"),
     box("i < 2 ? w : eg", "hr", "i < 2 ? eg : d - 2 * eg", ["i < 2 ? 0 : (i == 2 ? 1 : -1) * (w / 2 - eg / 2)", 0, "i < 2 ? (i == 0 ? 1 : -1) * (d / 2 - eg / 2) : 0"], "rim", FAR, count="edge > 0 ? 4 : 0", hide="bottom"),
     lying("bush", "leaf", "beds", IN_BED, ["px", "0.09 + (h - 0.2) * (0.3 + 0.35 * rand(i * 11 + 20))", "pz"], "60 + 28 * rand(i * 11 + 21)", "atan2(ux, uz) + 90 * (rand(i * 11 + 22) - 0.5)", "hs * 1.25", ALL),
     rising("crown_smallleaf", "leaf", "beds * 2", dict(px="(rand(i * 11 + 91) - 0.5) * (a - min(h * 0.7, a * 0.6))", pz="(rand(i * 11 + 92) - 0.5) * (b - min(h * 0.7, b * 0.6))"), ["px", 0.075, "pz"], "8 + 30 * open_ * rand(i * 11 + 23)", "atan2(px, pz) + 160 * (rand(i * 11 + 24) - 0.5)", "min(h - 0.12, min(a, b) * 0.6) * (0.7 + 0.2 * rand(i * 11 + 25))", "(h - 0.12) * (0.75 + 0.2 * rand(i * 11 + 26))", NEAR),
     [[bunches(pic, k=k, spot=HIGH, size=high, levels=MID, each=2, as_=net, **COLOURS), bunches("daisies" if pic == "daisy" else pic, k=k, spot=HIGH, size=1.5 * high, levels=FAR, **COLOURS), bunches(pic, k=k, spot=LOW, size=low, levels=NEAR, as_=net, **COLOURS)] for k, (pic, high, low, net) in enumerate((("daisy", 0.70, 0.56, "field"), ("pompom", 0.45, 0.36, "head"), ("posy", 0.62, 0.5, "loose")))],
     # the hearts of the daisies: the same cards again, a hair in front
     bunches("daisy_heart", "flower_heart", 0, HIGH, 0.70, MID, 0.004, each=2, as_="field"), bunches("daisy_heart", "flower_heart", 0, LOW, 0.56, NEAR, 0.004, as_="field")],
    dict(eg="edge == 0 ? 0 : edge == 3 ? 0.05 : 0.1", hr="edge == 1 ? 0.1 : edge == 2 ? 0.09 : 0.12", a="w - 2 * eg", b="d - 2 * eg", nx="clamp(round(w / (edge == 1 ? 0.3 : edge == 2 ? 0.21 : 1.4)), 1, 12)", nz="clamp(round((d - 2 * eg) / (edge == 1 ? 0.3 : edge == 2 ? 0.21 : 1.4)), 1, 12)", cells="clamp(round(min(a * b, 1.58) * (14 + 24 * dense)), 6, 33)", gx="max(1, round(sqrt(cells * a / b)))", gz="max(1, round(cells / gx))", beds="gx * gz", hs="clamp(sqrt(a * b / beds) * 1.45, 0.16, 0.62)", open_="clamp(min(a, b) / h * 0.4, 0.2, 1)"),
    over="0.66 * hs", loose=True, facts=[area(), fact("seedlings", "Mudas", "Seedlings", "round(a * b * 25)")])

THREE = [FLOWER("flower_red", pt="Primeira cor", en="First colour"), FLOWER("flower_white", id="flower2", pt="Segunda cor", en="Second colour"), FLOWER("flower_purple", id="flower3", pt="Terceira cor", en="Third colour")]
HEAD_AT = dict(SPOT, sh="h * (0.62 + 0.36 * rand(i * 11 + 50))", tx="0.12 * (rand(i * 11 + 51) - 0.5)", tz="0.12 * (rand(i * 11 + 52) - 0.5)", px="ux * (w - 0.14)", pz="uz * (d - 0.14)", kind_="i % 3")
wild = recipe("wildflowers", "Wildflowers", M + "wildflowers of 20 cm to 1.00 m, flowers of 3 to 8 cm on thin stems among the grass, 10 to 30 per square metre", ["w", "h", "d"],
    [W(1.6, 0.4, 3.2), D(1.6, 0.4, 3.2), H(0.6, 0.2, 1.1), DENSE(), BLOOM(0.7), *[dict(p, when="bloom > 0") for p in THREE], LEAF("leaf_fresh")],
    [rising("arching", "leaf", "many", dict(SPOT, s_="h * (0.66 + 0.3 * rand(i * 11 + 1))"), ["ux * (w - min(w * 0.7, s_ * 0.7))", 0, "uz * (d - min(d * 0.7, s_ * 0.7))"], "4 + 16 * open_ * rand(i * 11 + 2)", "atan2(ux, uz) + 200 * (rand(i * 11 + 3) - 0.5)", "min(s_, slim * 0.7)", "s_ * 0.86", ALL),
     rising("turf", "leaf", "round(many * 1.4)", dict(s_="h * (0.35 + 0.3 * rand(i * 11 + 6))", px="(rand(i * 11 + 4) - 0.5) * (w - min(w * 0.7, s_ * 0.9))", pz="(rand(i * 11 + 5) - 0.5) * (d - min(d * 0.7, s_ * 0.9))"), ["px", 0, "pz"], "10 * open_ + 26 * open_ * rand(i * 11 + 7)", "atan2(px, pz) + 200 * (rand(i * 11 + 8) - 0.5)", "min(s_ * 1.3, slim * 0.7)", "s_", NEAR),
     tube(0.0022, [[0, 0, 0], ["-tx * 0.4", "sh * 0.5", "-tz * 0.4"], ["tx", "sh", "tz"]], ["px", 0, "pz"], "leaf_fresh", NEAR, let=HEAD_AT, count="heads"),
     [lying(pic, name, "heads", HEAD_AT, ["px + tx", "sh + 0.004", "pz + tz"], "24 + 44 * rand(i * 11 + 53)", "360 * rand(i * 11 + 54)", f"{size} * (0.8 + 0.5 * rand(i * 11 + 55))", MID, when=f"kind_ == {k}") for k, (pic, name, size) in enumerate((("hibiscus", "flower", 0.095), ("daisy", "flower2", 0.085), ("posy", "flower3", 0.1)))],
     cyl(0.013, 0.008, ["px + tx", "sh + 0.003", "pz + tz"], "flower_heart", NEAR, top=0.006, let=HEAD_AT, count="heads", when="kind_ == 1"),
     [lying("posy", name, "round(heads * 0.5)", HEAD_AT, ["px + tx", "sh", "pz + tz"], "50 + 30 * rand(i * 11 + 56)", "360 * rand(i * 11 + 57)", 0.16, FAR, when=f"kind_ == {k}") for k, name in enumerate(("flower", "flower2", "flower3"))]],
    dict(many="clamp(round(w * d * (14 + 20 * dense)), 8, 70)", heads="round(bloom * clamp(w * d * 52, 12, 58))", slim="min(w, d)", open_="clamp(slim / h * 0.6, 0.2, 1)"), over="0.14 + 0.22 * h", loose=True, facts=[area()])

# ------------------------------------------------------------------ grasses
SEEDS = lambda v, pt="Espigas", en="Seed heads": ratio("seeds", pt, en, v)
FOOT = lambda out: [f"{out} * sqrt((i + 0.5) / many) * sin(i * 137.508)", 0, f"{out} * sqrt((i + 0.5) / many) * cos(i * 137.508)"]
EAR = dict(az_="i * 137.508 + 40 * rand(i + 70)", to_="w * 0.34 * (0.3 + 0.7 * rand(i + 71))", top_="h * (0.6 + 0.2 * rand(i + 72))")
tuft = recipe("grass_tuft", "Grass tuft", M + "tuft 10 to 60 cm high and about as wide, blades of 2 to 6 mm", ["w", "h", "w"],
    [W(0.45, 0.12, 1.4, "r"), H(0.32, 0.08, 0.8), DENSE(), SEEDS(0.3), LEAF("leaf_fresh"), stuff("ear", "Cor das espigas", "Seed head colour", "plume_gold", "plume", "seeds > 0")],
    [rising("arching", "leaf", "many", dict(t_="sqrt((i + 0.5) / many)"), FOOT("w * 0.17"), "(3 + 30 * t_ * rand(i * 11 + 1)) * open_", "i * 137.508 + 60 * (rand(i * 11 + 2) - 0.5)", "w * (0.46 + 0.14 * rand(i * 11 + 3))", "h * (1.02 - 0.3 * t_ * rand(i * 11 + 4))", ALL),
     rising("turf", "leaf", "many", dict(t_="sqrt((i + 0.5) / many)"), FOOT("w * 0.24"), "(8 + 34 * t_ * rand(i * 11 + 5)) * open_", "i * 137.508 + 100 * (rand(i * 11 + 6) - 0.5)", "w * (0.4 + 0.2 * rand(i * 11 + 7))", "h * (0.62 + 0.2 * rand(i * 11 + 8))", NEAR),
     tube(0.0014, [[0, 0, 0], ["to_ * 0.3 * sin(az_)", "top_ * 0.55", "to_ * 0.3 * cos(az_)"], ["to_ * sin(az_)", "top_", "to_ * cos(az_)"]], [0, 0, 0], "leaf_straw", NEAR, let=EAR, count="ears"),
     rising("panicle", "ear", "ears", EAR, ["to_ * 0.9 * sin(az_)", "top_ * 0.93", "to_ * 0.9 * cos(az_)"], "24 + 16 * rand(i + 73)", "az_", "clamp(h * 0.3, 0.05, 0.16)", "clamp(h * 0.42, 0.06, 0.24)", MID)],
    dict(many="clamp(round((10 + 16 * dense) * (0.5 + 1.8 * w)), 10, 90)", ears="round(seeds * (6 + 22 * w))", open_="clamp(w / h * 1.1, 0.2, 1)"), over="0.17 + 0.26 * h", loose=True)

CULM = dict(SPOT, px="ux * (w - 0.45)", pz="uz * (d - 0.45)", az_="360 * rand(i * 11 + 20)", sh="h * (0.48 + 0.29 * rand(i * 11 + 21))")
tall = recipe("tall_grass", "Tall grass", M + "guinea grass 1.00 to 3.00 m high in clumps, blades 1 to 3.5 cm wide, panicles of 20 to 50 cm", ["w", "h", "d"],
    [W(1.6, 0.5, 5), D(1.4, 0.5, 5), H(1.7, 0.7, 3.2), DENSE(), SEEDS(0.5, "Panículas", "Seed heads"), ratio("dry", "Folhas secas", "Dry leaves", 0.25), LEAF("leaf_hedge"), stuff("ear", "Cor das panículas", "Seed head colour", "plume_wine", "plume", "seeds > 0")],
    [rising("arching", ["leaf", "leaf_straw"], "many", dict(SPOT, s_="h * (0.72 + 0.26 * rand(i * 11 + 1))"), ["ux * (w - 0.5)", 0, "uz * (d - 0.5)"], "1 + 8 * open_ * rand(i * 11 + 2)", "atan2(ux, uz) + 200 * (rand(i * 11 + 3) - 0.5)", "clamp(s_ * 0.6, 0.25, min(1.1, min(w, d) * 0.6))", "s_", ALL, pick="rand(i * 11 + 9) < dry * 0.7 ? 1 : 0"),
     rising("reed", ["leaf", "leaf_straw"], "many", dict(SPOT, s_="h * (0.5 + 0.4 * rand(i * 11 + 4))"), ["ux * (w - 0.3)", 0, "uz * (d - 0.3)"], "2 + 14 * open_ * rand(i * 11 + 5)", "atan2(ux, uz) + 220 * (rand(i * 11 + 6) - 0.5)", "min(s_ * 0.4, min(w, d) * 0.6)", "s_", NEAR, pick="rand(i * 11 + 10) < dry ? 1 : 0"),
     tube(0.0035, [[0, 0, 0], [0, "sh * 0.6", 0], ["0.09 * sin(az_)", "sh", "0.09 * cos(az_)"]], ["px", 0, "pz"], "leaf_fresh", NEAR, let=CULM, count="ears"),
     rising("panicle", "ear", "ears", CULM, ["px + 0.09 * sin(az_)", "sh - 0.01", "pz + 0.09 * cos(az_)"], "5 + 9 * rand(i * 11 + 22)", "az_", "clamp(h * 0.16, 0.14, 0.34)", "h * 0.24", ALL), rising("panicle", "ear", "ears", CULM, ["px + 0.09 * sin(az_)", "sh - 0.01", "pz + 0.09 * cos(az_)"], "4", "az_ + 90", "clamp(h * 0.16, 0.14, 0.34)", "h * 0.235", NEAR)],
    dict(many="clamp(round(min(w * d, 4.54) * (18 + 26 * dense)), 14, 108)", ears="round(seeds * clamp(w * d * 12, 4, 27))", open_="clamp(min(w, d) / h, 0.25, 1)"), over="0.24 + 0.18 * h", loose=True, facts=[area()])

PLUME = dict(t_="sqrt((i + 0.5) / heads)", az_="i * 137.508 + 30 * rand(i + 80)", ln="((kind == 0 ? 3 + 12 * t_ : 10 + 32 * t_) + 5 * rand(i + 81)) * open_", sl="min(h - pl, w * 0.42 / max(0.1, sin(ln))) * (0.88 + 0.13 * rand(i + 82))", px="w * 0.07 * t_ * sin(az_)", pz="w * 0.07 * t_ * cos(az_)")
stalk_top = ["px + sl * sin(ln) * sin(az_)", "sl * cos(ln)", "pz + sl * sin(ln) * cos(az_)"]


def plumes(roll, levels):
    sums, turn = along("ln * 1.3 + 10", "az_", roll)
    return card_("plume", "ear", "pl * (kind == 0 ? 0.62 : 0.5)", "pl", "heads", sums, stalk_top, turn, levels, more=PLUME)


ornamental = recipe("ornamental_grass", "Ornamental grass", M + "pampas grass of 1.50 to 3.00 m with plumes of 40 to 70 cm, fountain grass of 0.70 to 1.20 m with spikes of 15 to 25 cm, thin blades that arch over", ["w", "h", "w"],
    [W(1.7, 0.5, 3.5, "r"), H(2.2, 0.6, 3.2), choice("kind", "Espécie", "Species", "pampas", ("pampas", "Capim-dos-pampas", "Pampas grass"), ("fountain", "Capim-do-texas", "Fountain grass")), DENSE(), BLOOM(0.7), LEAF("leaf_hedge"), stuff("ear", "Cor das plumas", "Plume colour", "plume_cream", "plume", "bloom > 0")],
    [rising("arching", "leaf", "many", dict(t_="sqrt((i + 0.5) / many)"), FOOT("w * 0.1"), "(2 + 40 * t_ * (0.6 + 0.4 * rand(i * 11 + 1))) * open_", "i * 137.508", "w * (0.36 + 0.10 * rand(i * 11 + 2))", "mound * (1.02 - 0.12 * t_ - 0.1 * rand(i * 11 + 3))", ALL),
     rising("arching", "leaf", "many", dict(t_="sqrt((i + 0.5) / many)"), FOOT("w * 0.12"), "(10 + 50 * t_ * rand(i * 11 + 4)) * open_", "i * 137.508 + 70", "w * (0.28 + 0.10 * rand(i * 11 + 5))", "mound * (0.62 + 0.25 * rand(i * 11 + 6))", NEAR),
     tube("kind == 0 ? 0.005 : 0.0018", [[0, 0, 0], ["sl * sin(ln) * sin(az_) * 0.4", "sl * cos(ln) * 0.5", "sl * sin(ln) * cos(az_) * 0.4"], ["sl * sin(ln) * sin(az_)", "sl * cos(ln)", "sl * sin(ln) * cos(az_)"]], ["px", 0, "pz"], "cane_straw", MID, let=PLUME, count="heads"), tube(0.007, [["px", 0, "pz"], stalk_top], [0, 0, 0], "cane_straw", FAR, let=PLUME, count="heads"), plumes("0", ALL), plumes("60", ALL), {**plumes("120", MID), "when": "kind == 0"},
     lathe([[0.001, 0], ["pl * 0.012", "pl * 0.2"], ["pl * 0.010", "pl * 0.55"], [0.001, "pl * 0.8"]], stalk_top, "ear", MID, let=PLUME, count="heads", turn=["ln * 1.3 + 10", "az_", 0])],
    dict(mound="h * (kind == 0 ? 0.62 : 0.72)", pl="kind == 0 ? clamp(h * 0.3, 0.3, 0.75) : clamp(h * 0.2, 0.1, 0.26)", many="clamp(round((22 + 26 * dense) * (0.5 + 0.35 * w)), 18, 100)", heads="round(bloom * (kind == 0 ? 7 + 6 * w : 14 + 18 * w))", open_="clamp(w / h * 1.3, 0.25, 1)"), over="0.32 + 0.14 * h", loose=True)

# ------------------------------------------------------------------ ferns
fern = recipe("fern", "Fern", M + "fern 30 cm to 1.20 m high, fronds of 40 cm to 1.30 m by 12 to 30 cm, 12 to 30 in each clump, one clump every 80 cm to 1.20 m", ["w", "h", "d"],
    [W(1.2, 0.4, 4), D(1.2, 0.4, 4), H(0.7, 0.25, 1.3), DENSE(), angle("droop", "Caimento das frondes", "Droop of the fronds", 105, 50, 130), LEAF("leaf_fresh")],
    [arch("fern", "leaf", "plants * each", dict(HOLD("each"), t_="(k_ + 0.5) / each", lg="min(rx * 1.35, ry / 0.56 * (1 - t_) + rx / 0.86 * t_) * (0.82 + 0.18 * rand(i * 11 + 1))"), ["bx", 0.01, "bz"], "k_ * 137.508 + 24 * rand(i * 11 + 2) + c_ * 50", "lg * (0.25 + 0.05 * rand(i * 11 + 3))", "lg", "24 * t_ + 9 * rand(i * 11 + 4)", "l0 + droop * (0.5 + 0.68 * t_) + 20 * (rand(i * 11 + 5) - 0.5)", ALL),
     # the young ones, still curled at the tip
     tube("0.0035 + 0.002 * rand(i + 30)", [[0, 0, 0], [0, "cr", 0], [0, "cr + 0.03", 0.012], [0, "cr + 0.04", 0.034], [0, "cr + 0.024", 0.048], [0, "cr + 0.008", 0.036], [0, "cr + 0.016", 0.022]], ["bx + 0.02 * sin(i * 80)", 0, "bz + 0.02 * cos(i * 80)"], "leaf_fresh", NEAR, let=dict(HOLD(3), cr="ry * (0.22 + 0.24 * rand(i + 31))"), count="3 * plants", turn=[0, "i * 100 + 40 * rand(i + 32)", 0]),
     cyl("0.05 + 0.02 * rand(i + 8)", 0.05, ["bx", 0, "bz"], "trunk_fern", MID, top=0.03, count="plants", let=HOLD(1))],
    dict(CELLS(1.15), rx="min(w / gx, d / gz) * 0.5 * (plants > 1 ? 1.05 : 1)", ry="h", each="min(floor(188 / plants), round(16 + 28 * dense))"), over="0.2 + 0.06 * max(w, d)", loose=True)

TRUNK_TOP = ["lean_ * h * sin(40)", "trunk", "lean_ * h * cos(40)"]
tree_fern = recipe("tree_fern", "Tree fern", M + "tree fern of 1.50 to 6.00 m, trunk of 10 to 25 cm covered in fibres, crown of 12 to 25 fronds of 1.00 to 2.50 m", ["w", "h", "w"],
    [W(3, 1.2, 5, "r"), H(3.2, 1.3, 7), length("thick", "Grossura do tronco", "Trunk thickness", 0.17, 0.08, 0.35), DENSE(), ratio("dry", "Frondes secas", "Dead fronds", 0.4), LEAF("leaf_hedge")],
    [tube("thick / 2", [[0, 0, 0], ["lean_ * h * sin(40) * 0.35", "trunk * 0.5", "lean_ * h * cos(40) * 0.35"], TRUNK_TOP], [0, 0, 0], "trunk_fern", ALL), lathe([[0, 0], ["thick * 0.95", 0], ["thick * 0.62", 0.12], ["thick * 0.5", 0.32]], [0, 0, 0], "trunk_fern", MID), lathe([["thick * 0.5", 0], ["thick * 0.78", 0.16], ["thick * 0.6", 0.3], [0, 0.36]], ["lean_ * h * sin(40)", "trunk - 0.2", "lean_ * h * cos(40)"], "trunk_fern", MID), cyl("thick * 0.6", 0.36, ["lean_ * h * sin(40)", "trunk - 0.2", "lean_ * h * cos(40)"], "trunk_fern", FAR, top="thick * 0.4", hide="bottom"),
     box("thick * 0.2", 0.09, "thick * 0.2", ["qx + thick * 0.5 * sin(az_)", "qy", "qz + thick * 0.5 * cos(az_)"], "trunk_fern", NEAR, let=dict(q_="(i + 0.5) / stubs", az_="i * 137.508", qy="0.2 + (trunk - 0.3) * q_", qx="lean_ * h * sin(40) * pow(q_, 1.5)", qz="lean_ * h * cos(40) * pow(q_, 1.5)"), count="stubs", turn=[24, "az_", 0], taper=0.5, hide="bottom"),
     arch("tree_fern", "leaf", "each", dict(t_="(i + 0.5) / each", lg="reach * (0.86 + 0.14 * rand(i * 11 + 1)) * (0.86 + 0.14 * t_)"), [TRUNK_TOP[0], "trunk + 0.06", TRUNK_TOP[2]], "i * 137.508 + 16 * rand(i * 11 + 2)", "lg * 0.33", "lg", "4 + low_ + (40 - low_) * t_ + 6 * rand(i * 11 + 4)", "l0 + 88 + 16 * rand(i * 11 + 5)", ALL),
     arch("tree_fern", "leaf_straw", "dead", dict(lg="min(reach * 0.8, trunk * 0.95) * (0.75 + 0.25 * rand(i * 11 + 61))"), [TRUNK_TOP[0], "trunk - 0.04", TRUNK_TOP[2]], "i * 137.508 + 60 + 30 * rand(i * 11 + 62)", "lg * 0.3", "lg", "100 + 10 * rand(i * 11 + 64)", "l0 + 66", MID),
     tube("thick * 0.09 * young", [[0, 0, 0], *[[0, f"{y} * young", f"{z} * young"] for y, z in ((0.34, 0.03), (0.44, 0.08), (0.44, 0.16), (0.36, 0.19), (0.31, 0.13), (0.35, 0.1))]], [TRUNK_TOP[0], "trunk", TRUNK_TOP[2]], "trunk_fern", NEAR, count=4, turn=[0, "i * 90 + 40 * rand(i + 90)", 0], bend="0.04 * young")],
    dict(lean_="min(0.04, 0.06 * w / h) * rand(2)", reach="w / 2 / 0.86", trunk="max(0.3, h - reach * 0.42)", young="min(1, reach / 1.4)", low_="max(0, (0.3 + reach * 0.42 - h) / reach * 240)", each="round(14 + 16 * dense)", dead="round(dry * 9)", stubs="clamp(round(trunk * 24), 8, 120)"), over="max(0.51 * thick, 0.14 + 0.09 * w)", loose=True)

# ------------------------------------------------------------------ bamboo
# a cane: joint after joint along a curve that leans out more and more towards its tip
CANE = dict(ang="c_ * 137.508 + 30 * rand(c_ * 7 + 1)", far="sqrt((c_ + 0.5) / canes)", hc="h * (1 - 0.46 * pow(rand(c_ * 7 + 2), 1.2)) * 0.99", out="(0.3 + 0.7 * far) * (0.6 + 0.4 * rand(c_ * 7 + 3))", rc="thick / 2 * (0.75 + 0.4 * rand(c_ * 7 + 4))")
AT = lambda q: [f"((far * foot_x + out * reach_x * pow({q}, 2)) * sin(ang))", f"(hc * ({q}) * (1 - 0.24 * pow({q}, 4)))", f"((far * foot_z + out * reach_z * pow({q}, 2)) * cos(ang))"]
JOINT = dict(c_="floor(i / joints)", k_="i % joints", **CANE, **{f"{a}{j}": f for j, q in enumerate(("(k_ * 0.62 / joints)", "((k_ + 1) * 0.62 / joints)")) for a, f in zip("xyz", AT(q))}, flat_="sqrt((x1 - x0) * (x1 - x0) + (z1 - z0) * (z1 - z0))", sl="sqrt(pow(flat_, 2) + pow(y1 - y0, 2))")
curve = lambda qs: [AT(q) for q in qs]


def sprays(many, seed, low, size, levels):
    """Leaves in hanging sprays along the canes, from `low` up to the tips."""
    own = dict(c_="i % canes", **CANE, q_=f"{low} + {1 - low} * pow(rand(i * 11 + {seed}), 0.7)", b_=f"ang + 300 * (rand(i * 11 + {seed + 1}) - 0.5)", s0=f"spray * {size} * (0.8 + 0.4 * rand(i * 11 + {seed + 2}))")
    x, y, z = AT("q_")
    return lying("bamboo", "leaf", many, own, [f"{x} + s0 * 0.36 * sin(b_)", f"max({y} - s0 * 0.12, s0 * 0.4)", f"{z} + s0 * 0.36 * cos(b_)"], f"14 + 36 * rand(i * 11 + {seed + 3})", "b_", "s0", levels, spin=f"180 + 130 * (rand(i * 11 + {seed + 4}) - 0.5)")


bamboo = recipe("bamboo", "Bamboo", M + "culms 2 to 12 cm in diameter and 2 to 15 m high, nodes every 25 to 50 cm, leaves of 8 to 25 cm, clump that opens out at the top", ["w", "h", "d"],
    [W(4.2, 0.8, 7), D(4.2, 0.8, 7), H(6.5, 1.5, 12), length("thick", "Grossura dos colmos", "Cane thickness", 0.05, 0.015, 0.14), DENSE(), LEAF("leaf_fresh"), stuff("cane", "Cor dos colmos", "Cane colour", "cane_yellow", "cane")],
    [lathe([["rj * 1.0", 0], ["rj * 1.17", 0.010], ["rj * 0.96", 0.022], ["rj * 0.91", "sl + 0.004"]], ["x0", "y0", "z0"], "cane", NEAR, count="canes * joints", let=dict(JOINT, rj="rc * (1 - 0.3 * k_ / joints)"), turn=["atan2(flat_, y1 - y0)", "atan2(x1 - x0, z1 - z0)", 0]),
     tube("rc * 0.48", curve(("0.61", "0.78", "0.9", "1")), [0, 0, 0], "cane", NEAR, count="canes", let=dict(c_="i", **CANE)), tube("rc * 0.84", curve(("0", "0.62")), [0, 0, 0], "cane", [1, 1], count="canes", let=dict(c_="i", **CANE)), tube("rc * 0.5", curve(("0.62", "0.85", "1")), [0, 0, 0], "cane", [1, 1], count="canes", let=dict(c_="i", **CANE)),
     tube("rc * 0.8", curve(("0", "0.6", "1")), [0, 0, 0], "cane", FAR, count="min(8, canes)", let=dict(c_="i", **CANE)),
     sprays("leaves", 0, 0.42, 0.95, ALL), sprays("leaves", 500, 0.36, 0.75, NEAR)],
    dict(joints="clamp(round(h * 0.62 / 0.42), 3, 6)", leaves="clamp(round((40 + 50 * dense) * min(1.23, 0.5 + w * d * h / 58)), 30, 88)", canes="clamp(round((7 + 10 * dense) * (0.5 + w * d / 11)), 3, min(floor(96 / joints), floor((585 - 4 * leaves) / (joints + 3))))", spray="min(min(1.3, h * 0.4), min(sqrt(w * d * h / leaves) * 1.25, min(w, d) * 0.3))", foot_x="max(w * 0.10, w / 2 - h * 0.3 - spray * 0.5)", foot_z="max(d * 0.10, d / 2 - h * 0.3 - spray * 0.5)", reach_x="max(0.05, w / 2 - foot_x - spray * 0.5)", reach_z="max(0.05, d / 2 - foot_z - spray * 0.5)"),
    over="0.03 + 0.56 * spray", loose=True, facts=[fact("canes", "Colmos", "Canes", "canes")])

if __name__ == "__main__":
    sys.modules["plants"] = sys.modules["__main__"]
    from plants2 import MORE
    from plants3 import CROPS

    save(shrub, flowering, topiary, flower_bed, wild, tuft, tall, ornamental, fern, tree_fern, bamboo, *MORE, *CROPS)
