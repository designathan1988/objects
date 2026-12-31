"""build.doors, of other lands and times: portals and doors drawn from photographs, with the heads of arches.py. Usage: python3 tools/make.py openings_world.py"""
from arches import *
import json, re

M = "Usual sizes: "
W = lambda d, lo, hi, pt="Largura do vão", en="Opening width": length("w", pt, en, d, lo, hi, "x")
H = lambda d, lo, hi, pt="Altura do vão", en="Opening height": length("h", pt, en, d, lo, hi, "y")
WALL = lambda d=0.3, hi=1.5: {**wall(d), "max": hi}
STONE = lambda d="limestone", pt="Pedra", en="Stone", id="stone", when=None: stuff(id, pt, en, d, "stone masonry rock wall wood paint", when)
FACE = lambda d="wall_render", when=None: stuff("face", "Parede junto ao arco", "Wall beside the arch", d, "wall stone masonry plaster earth rock paint", when)
INNER = lambda when=None: stuff("inner", "Parede por dentro", "Wall inside", "wall_paint", "wall stone masonry plaster earth rock paint", when)
TIMBER = lambda d="oak_smoked", when=None, pt="Madeira das folhas", en="Wood of the leaves": stuff("leaf", pt, en, d, "wood paint metal", when)
IRON = lambda d="iron_black", when=None: stuff("iron", "Ferragens", "Ironwork", d, "metal paint", when)
STAND = lambda: [anchor("pass", "stand", [0, 0, "(i == 0 ? 1 : -1) * (wall / 2 + 0.7)"], "i == 0 ? 180 : 0", count=2)]
when_ = lambda c, parts: [{**p, "when": f"({p['when']}) && ({c})" if "when" in p else c} for p in flat_list(parts)]
side = "(i % 2 == 0 ? -1 : 1)"
spike = lambda s, tall, x, y, z, a, m, lv=NEAR, **k: box(s, tall, s, [x, f"{y} - ({tall}) / 2", f"{z} + ({tall}) / 2"], m, lv, turn=[-90, 0, a], taper=0.12, hide="top", **k)  # a little pyramid on an upright face, its point to the front


def stud(r, x, y, z, m, n, let=None, when=None, lv=NEAR, tall=0.72, **k):
    """A nail with a domed head, on a face that looks to the front."""
    return skin([[0, 0, 0], [0, 0, f"({r}) * {num(tall * 0.62)}"], [0, 0, f"({r}) * {tall}"]], [[r, r], [f"({r}) * 0.72", f"({r}) * 0.72"], [f"({r}) * 0.08", f"({r}) * 0.08"]], [x, y, z], m, lv, steps=1, around=8, hide="bottom top", count=n, let=let, when=when, **k)


def panelled(x, y, z, wide, tall, panels, n, m="leaf", stile="0.1", thick=0.06, both=False, let=None, when=None, **k):
    """A leaf as a joiner makes it: stiles and rails, in every opening a sunk board with a raised and bevelled field, and a moulding round it that is seen
    from afar. (x, y): the middle of its foot, z: its middle; `panels`: from where to where each one goes, above the foot."""
    kw = dict(count=n, let=let, when=when, **k)
    pw_ = f"(({wide}) - 2 * ({stile}))"
    holes = [[[f"-{pw_} / 2", a], [f"{pw_} / 2", a], [f"{pw_} / 2", b], [f"-{pw_} / 2", b]] for a, b in panels]
    out = [prism(thick, [[f"-({wide}) / 2", 0], [f"({wide}) / 2", 0], [f"({wide}) / 2", tall], [f"-({wide}) / 2", tall]], [x, y, z], m, MID, holes=holes, grain="y", round=0.004, **kw), box(f"({wide}) - 0.06", f"({tall}) - 0.06", 0.018, [x, f"{y} + 0.03", z], m, MID, grain="y", **kw), box(wide, tall, thick, [x, y, z], m, FAR, grain="y", **kw)]
    for a, b in panels:
        ph_ = f"(({b}) - ({a}))"
        for s in (1, -1) if both else (1,):
            out += [box(f"{pw_} - 0.1", 0.024, f"{ph_} - 0.1", [x, f"{y} + (({a}) + ({b})) / 2 - 0.012", f"{z} + {s} * 0.02"], m, MID, turn=[-90 * s, 0, 0], taper=0.78, hide="top", grain="z", **kw),
                    part("tube", m, NEAR, [x, f"{y} + (({a}) + ({b})) / 2", f"{z}"], points=[[0.03, f"{thick / 2 - 0.002}"], [0.006, f"{thick / 2 + 0.012}"], [-0.008, f"{thick / 2 + 0.01}"], [-0.032, 0.008]] if s > 0 else [[-0.032, -0.008], [-0.008, f"-{thick / 2 + 0.01}"], [0.006, f"-{thick / 2 + 0.012}"], [0.03, f"-{thick / 2 - 0.002}"]], path=[[f"{pw_} / 2", 0, 0], [f"{pw_} / 2", f"{ph_} / 2", 0], [f"-{pw_} / 2", f"{ph_} / 2", 0], [f"-{pw_} / 2", f"-{ph_} / 2", 0], [f"{pw_} / 2", f"-{ph_} / 2", 0], [f"{pw_} / 2", 0, 0]], **kw)]
    return out


def boards(A, half, foot, spring, z, thick, nb, n=1, m="leaf", x0="0", every=2, let=None, when=None, gap=0.007, lv=MID, **k):
    """A leaf of real boards under the head A: each of its own thickness, eased at both edges so that the joint between two is a groove that is seen from afar.
    `half`: how far they reach from the middle x0; nb: how many; the head's springing lies at `spring`, their foot at `foot`. n > 1: all of it n times."""
    lets_ = {"b_": f"i % ({nb})", "l_": f"floor(i / ({nb}))", **(let or {}), "u0": f"-({half}) + 2 * ({half}) * b_ / ({nb}) + {gap / 2}", "u1": f"-({half}) + 2 * ({half}) * (b_ + 1) / ({nb}) - {gap / 2}", "u2": "(u0 + u1) / 2"}
    lets_.update({f"e{j}": A.top(f"u{j}", every) for j in range(3)})
    return prism(f"({thick}) * (0.94 + 0.12 * rand(b_ * 3 + 1))", [["u0", 0], ["u1", 0], ["u1", f"({spring}) - ({foot}) + e1"], ["u2", f"({spring}) - ({foot}) + e2"], ["u0", f"({spring}) - ({foot}) + e0"]], [x0, foot, z], m, lv, let=lets_, count=f"({n}) * ({nb})", when=when, round=0.007, grain="y", **k)


def strap(x, y, z, long_, way, n, m="iron", let=None, when=None, tall=0.06, lv=MID, **k):
    """A strap hinge that is seen: a bar that narrows from the hinge to a spear, domed nails along it."""
    kw = dict(count=n, let=let, when=when, **k)
    return [skin([[f"({way}) * -0.02", 0, 0], [f"({way}) * ({long_}) * 0.1", 0, 0], [f"({way}) * ({long_}) * 0.86", 0, 0], [f"({way}) * ({long_}) * 0.9", 0, 0], [f"({way}) * ({long_}) * 0.95", 0, 0], [f"({way}) * ({long_})", 0, 0]], [[tall * 0.5, 0.011, 0.004], [tall * 0.5, 0.011, 0.004], [tall * 0.34, 0.009, 0.004], [tall * 0.26, 0.008, 0.004], [tall * 0.62, 0.007, 0.004], [0.002, 0.002, 0.002]], [x, y, z], m, lv, steps=1, around=8, square=0.6, **kw)]


def curl(x, y, z, h, w_, out, turn, n, m="stone", let=None, when=None, lv=NEAR, around=8, steps=2, tip=0.5, **k):
    """A carved leaf that grows upwards along the stone, swells, turns out and curls its tip over: capitals, crockets, bands of foliage. h: how high,
    w_: half its width, out: how far its tip stands out. It grows along y and looks to z before it is turned."""
    q = lambda a, b: [0, f"({h}) * {a}", f"({out}) * {b}"]
    r = lambda a, b: [f"({w_}) * {num(a)}", f"({out}) * {b} + ({w_}) * 0.1", f"({w_}) * 0.12", 0.0]
    return skin([q(0, 0.04), q(0.3, 0.16), q(0.62, 0.34), q(0.9, 0.66), q(0.97, 0.98), q(0.8, 1.06)], [r(0.5, 0.1), r(0.82, 0.12), r(1.0, 0.13), r(0.8, 0.13), r(tip, 0.14), r(tip * 0.4, 0.05)], [x, y, z], m, lv, turn=turn, cup=-0.32, count=n, let=let, when=when, around=around, steps=steps, hide="bottom", **k)


def rosette_(x, y, z, r, deep, n, m="stone", let=None, when=None, lobes_=6, lv=NEAR, around=24, **k):
    """A flower in relief on a face that looks to the front: lobes round a button."""
    return [skin([[0, 0, -0.004], [0, 0, f"({deep}) * 0.55"], [0, 0, f"({deep}) * 0.8"], [0, 0, f"({deep}) * 0.55"]], [[f"({r})", f"({r})", f"({r})", 0.34], [f"({r}) * 0.93", f"({r}) * 0.93", f"({r}) * 0.93", 0.34], [f"({r}) * 0.6", f"({r}) * 0.6", f"({r}) * 0.6", 0.3], [f"({r}) * 0.25", f"({r}) * 0.25", f"({r}) * 0.25", 0.0]], [x, y, z], m, lv, folds=lobes_, steps=1, around=around, count=n, let=let, when=when, hide="bottom", **k), stud(f"({r}) * 0.3", x, y, f"{z} + ({deep}) * 0.45", m, n, let=let, when=when, tall=0.9, **k)]


def bud_(x, y, z, h, w_, out, turn, n, m="aged", let=None, when=None, lv=NEAR, around=6, **k):
    """The bud under the corner of a capital: a leaf that leans out and rolls over. h: how high, w_: half its width, out: how far it stands out."""
    q = lambda a, b: [0, f"({h}) * {a}", f"({out}) * {b}"]
    r = lambda a, b: [f"({w_}) * {a}", f"({w_}) * {b}", f"({w_}) * {num(b * 0.7)}"]
    return skin([q(-0.12, -0.20), q(0.62, 0.22), q(0.87, 0.55), q(0.82, 1.14), q(0.55, 0.92)], [r(0.70, 0.50), r(0.86, 0.34), r(1.00, 0.32), r(0.68, 0.34), r(0.08, 0.08)], [x, y, z], m, lv, turn=turn, cup=-0.14, count=n, around=around, steps=1, let=let, when=when, hide="bottom", **k)


# A crocket measured on those of the gallery of Notre-Dame in Paris: how far up the slope, how far out from it, half its depth, half its width; its height being 1.
CROCKET = [(-0.26, -0.26, 0.44, 0.30), (-0.04, 0.00, 0.40, 0.27), (0.22, 0.24, 0.31, 0.23), (0.48, 0.47, 0.24, 0.22), (0.69, 0.71, 0.21, 0.23), (0.74, 0.95, 0.24, 0.26), (0.58, 1.10, 0.26, 0.27), (0.40, 1.04, 0.20, 0.20), (0.32, 0.93, 0.03, 0.03)]


def along_(q):
    """A place on it, q from 0 at the root to 1 at the eye of the knob: up, out, half depth, half width, and which way it is going."""
    q = min(max(q, 0), 0.9999) * (len(CROCKET) - 1)
    k, f = int(q), q - int(q)
    P = [CROCKET[min(max(k + e, 0), len(CROCKET) - 1)] for e in (-1, 0, 1, 2)]
    at = [0.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3) for a, b, c, d in zip(*P)]
    go = [0.5 * ((c - a) + 2 * (2 * a - 5 * b + 4 * c - d) * f + 3 * (3 * b - a - 3 * c + d) * f * f) for a, b, c, d in zip(*[r[:2] for r in P])]
    l = math.hypot(*go)
    return (*at, go[0] / l, go[1] / l)


def crocket(x, y, z, size, turn, n, m="aged", let=None, when=None, lv=NEAR, lobes_=3, coat=True, poor=0, **k):
    """A crocket: a stout stalk, broad where it leaves the stone, rises in one S and ends in a solid knob; over its back lies one leaf with a raised rib,
    veins, and lobes at each side turned down close to it. It grows along y, stands out to z. lobes_: 3 for a great one, 2 for one no bigger than a hand.
    coat=False: the bare body; poor: 1, 2: ever fewer rings of it, for one seen from afar."""
    kw = dict(let=let, when=when, count=n, turn=turn, **k)
    great = lobes_ == 3
    ways = [along_(q) for q in ((0, 0.20, 0.40, 0.55, 0.65, 0.73, 0.81, 0.90, 1.0) if great else (0, 0.16, 0.40, 0.58, 0.74, 0.88, 1.0) if coat else ((0, 0.30, 0.58, 0.80, 1.0), (0, 0.46, 0.76, 0.93), (0, 0.55, 0.85))[poor])]
    out = [skin([[0, f"({size}) * {num(w[0])}", f"({size}) * {num(w[1])}"] for w in ways], [[f"({size}) * {num(w[3])}", f"({size}) * {num(w[2])}", f"({size}) * {num(w[2])}"] for w in ways], [x, y, z], m, lv, around=8 if great else 4 if poor else 6, steps=1, hide="bottom", **kw)]
    if not coat:
        return out
    U = (1, 0.60, 0, -0.60, -1) if great else (1, 0.5, 0, -0.5, -1)
    rows = 10 if great else 5
    path = []
    for j in range(rows):  # a great leaf has two rows to a lobe, so that it is round, a small one has one; between them runs a notch
        up, off, deep, wide, dy, dz = along_((0.10, 0.20, 0.30, 0.38, 0.47, 0.55, 0.61, 0.68, 0.75, 0.83)[j] if great else 0.17 + 0.66 * j / 4)
        lobe = (j % 3 > 0) * (0.9 if j % 3 == 1 else 1.0) if great else j % 2
        ends = great and j in (0, rows - 1)  # there it goes into the stone
        for u in U:
            if great:
                a = math.radians((74 + 26 * lobe) * u if abs(u) == 1 else 58 * u / 0.60)
                f = 0.90 if ends else 1.18 + 0.44 * lobe if abs(u) == 1 else 1.34 if u == 0 else 1.06 + 0.30 * lobe
            else:
                a = math.radians((78 + 26 * lobe) * u)
                f = 1.10 + abs(u) ** 2.5 * (0.10 + (0.62 if j < 3 else 0.5) * lobe) + (0.20 if u == 0 else 0) - (0.09 if abs(u) == 0.5 and not lobe else 0) + (0.05 if abs(u) == 0.5 and lobe else 0)
            s, c = f * wide * math.sin(a), f * deep * math.cos(a)  # aside; away from the stalk's middle, on its back
            path.append([f"({size}) * {num(s)}", f"({size}) * {num(up + c * dz)}", f"({size}) * {num(off - c * dy)}"])
    return out + [shell(len(U), path, f"({size}) * 0.05", [x, y, z], m, lv, steps=1, hide="bottom top" if great else "back left right top bottom", **kw)]


def rosace(x, y, z, r, deep, petals=8, m="aged", n=1, let=None, when=None, lv=NEAR, poor=False):
    """A great flower cut free of its ground: eight broad petals with a rib, their edges turned up and their tips rolled over, eight smaller ones between and
    over them, a bud in a ring of beads. It looks to the front.
    poor: only the broad petals and the bud, for medium."""
    U = (-1, -0.72, -0.34, -0.09, 0, 0.09, 0.34, 0.72, 1)
    V = ((0.0, 0.42, 0.10), (0.22, 0.66, 0.30), (0.46, 0.94, 0.42), (0.68, 1.0, 0.62), (0.85, 0.80, 0.92), (0.95, 0.46, 1.0), (1.0, 0.10, 0.80))  # along it: how far, how wide, how high
    out = []
    for f, start, wide, up, shift, us in ((0.80, 0.20, 0.36, 0.78, 0.0, U), (0.46, 0.12, 0.21, 1.0, 0.5, (-1, -0.5, 0, 0.5, 1))) if not poor else ((0.80, 0.20, 0.38, 0.78, 0.0, (-1, 0, 1)),):
        path = []
        for v, w_, high in (V[0], V[3], V[5]) if poor else V if up < 0.9 else V[:1] + V[2:]:
            for u in us:
                edge = 0.34 * abs(u) ** 2.4 * (1 - 0.5 * v) - (0.0 if abs(u) > 0.05 else -0.13) - (0.10 if 0.05 < abs(u) < 0.2 else 0)
                path.append([f"({r}) * {num(u * w_ * wide)}", f"({r}) * {num(start + f * v)}", f"({deep}) * {num(up * high + edge * 0.7)}"])
        out.append(shell(len(us), path, f"({deep}) * 0.22", [x, y, z], m, lv, steps=1, turn=[0, 0, f"360 * ((i % {petals}) + {shift}) / {petals}"], count=f"{n} * {petals}", let=let, when=when, hide="back"))
    if poor:
        return out + [stud(f"({r}) * 0.42", x, y, z, m, n, let=let, when=when, lv=lv, tall=0.4)]
    return out + [stud(f"({r}) * 0.13", x, y, f"{z} + ({deep}) * 0.35", m, n, let=let, when=when, tall=1.1), stud(f"({r}) * 0.035", f"{x} + ({r}) * 0.185 * cos(40 * i)", f"{y} + ({r}) * 0.185 * sin(40 * i)", f"{z} + ({deep}) * 0.62", m, f"{n} * 9", let=let, when=when, tall=1.2)]


HUNG = lambda xh, z, open_="86": dict(id="leaf", name=two("Folhas", "Leaves"), kind="hinge", axis=[0, 1, 0], each="leaves ? 2 : 0", at=[f"i == 0 ? -({xh}) : {xh}", 0, z], open=f"(i == 0 ? 1 : -1) * {open_}", seconds=1.6)

# ------------------------------------------------------------------ the carved portal: rings that step out of the wall, each a roll and a hollow full of leaves, on shafts with leaf capitals
from openings_world2 import roll_ring, cusped
A = Head("a", "w", ("pointed", "round"), n=12)
zo = lambda o: f"(zw + 0.05 + ({o} + 1) * sd)"
order = [["-0.5 * st", "-dep"], ["0.5 * st + 0.004", "-dep"], ["0.5 * st + 0.004", 0], ["0.4 * st", "0.05 * st"], ["0.32 * st", "-0.03 * st"], ["0.26 * st", "-hd"], ["-0.06 * st", "-hd"]] + [[f"-0.29 * st + 0.21 * st * {num(math.cos(math.radians(a)))}", f"0.21 * st * {num(math.sin(math.radians(a)))}"] for a in (0, 32, 64, 96, 128, 160, 220)]
garland = [["0.3 * st", "-0.06 * st"], ["0.24 * st", "0.07 * st"], ["0.11 * st", "0.12 * st"], ["-0.02 * st", "0.07 * st"], ["-0.08 * st", "-0.06 * st"]]  # the band of foliage between its two rolls
order_far = [["-0.5 * st", "-dep"], ["0.5 * st + 0.004", "-dep"], ["0.5 * st + 0.004", 0], ["0.1 * st", "-hd * 0.5"], ["-0.12 * st", "0.15 * st"], ["-0.42 * st", "0.15 * st"], ["-0.5 * st", "-0.1 * st"]]
nook = dict(o="floor(i / 2)", s=side, x="s * (aa + (o + 0.5) * st)", z=zo("o") + " - cr * 1.25")
on_shaft = lambda k, ph, r, y, h, w_, out, **q: bud_(f"x + ({r}) * sin({ph})", y, f"z + ({r}) * cos({ph})", h, w_, out, [0, ph, 0], f"{k} * 2 * orders", let={"o": f"floor(i / {2 * k})", "e": f"i % {k}", "s": f"floor(i / {k}) % 2 == 0 ? -1 : 1", "x": nook["x"], "z": nook["z"]}, **q)
gable = lambda lv, every: prism("zf - zw", [["bb", "-spring"], ["bb", "y1"], [0, "y2"]] + A.right("dd", every)[::-1] + [[A.at(0, "dd")[0], "-spring"]], [0, "spring", "(zf + zw) / 2"], "aged", lv, count=2, turn=[0, "i * 180", 0], when="crown < 2", joined=True)
top_of = "0"
for k_ in range(0, 13, 2):
    x_, y_ = A.at(k_, "dd")
    top_of = f"max({top_of}, {y_} + slope * ({x_}))"
field = dict(gx="slope == 0 ? (i == 0 ? -1 : 1) * (bb - pier - gr * 0.6) : i == 0 ? 0 : (i == 1 ? -1 : 1) * gr * 1.1", gy="slope == 0 ? y2 - gr * 1.75 : i == 0 ? gm + gr * 1.12 : gm - gr * 0.76")  # three pierced circles in the gable, or one in each corner under a level cornice
zig = [[f"{sg} * (ac + (aq + (i + {0.86 if k % 2 else 0.5}) * st) * cos(as + (ae - as) * {num(k / 22)}))" if k < 22 else "0", f"ao + (aq + (i + {0.86 if k % 2 else 0.5}) * st) * sin(as + (ae - as) * {num(k / 22)})", 0] for sg, ks in ((1, range(0, 23)), (-1, range(21, -1, -1))) for k in ks]
TOPS = "spring + y1"  # where the piers end
PX = dict(pcx=f"{side} * (bb - pw2 / 2)")
carved = recipe("portal_carved", "Carved portal", M + "doorways of 1.20 to 5 m by 2.20 to 7 m under a round or pointed arch; two to six orders stepping out 20 to 40 cm each, a shaft of 10 to 22 cm in every step, a lintel of 30 to 60 cm and a tympanum over it; whole portals of 4 to 12 m",
    ["2 * bb + 0.2", "spring + (crown == 2 ? ar + (dd + pier * 0.6 + 0.12) * av12 : y2 + 0.75)", "2 * zf + 0.2"],
    [W(1.9, 1.2, 6), H(2.7, 2.1, 8, "Altura até a verga", "Height to the lintel"), WALL(), count("orders", "Arquivoltas", "Orders of the arch", 3, 1, 6), A.choice("pointed"), A.height(0.35), choice("carve", "Entalhe", "Carving", "leaves_", ("leaves_", "Folhagem", "Foliage"), ("zigzag", "Zigue-zague", "Zigzag"), ("plain", "Só molduras", "Mouldings only")),
     choice("crown", "Coroamento", "Crown", "gable", ("gable", "Gablete", "Gable"), ("cornice", "Cornija reta", "Level cornice"), ("bare", "Só os arcos", "Arches alone")), switch("relief", "Tímpano esculpido", "Carved tympanum", True), switch("post", "Pilar no meio", "Post in the middle", False), switch("leaves", "Folhas de madeira", "Timber leaves", True), choice("hue", "Pedra", "Stone", "limestone", ("limestone", "Calcário", "Limestone"), ("sandstone", "Arenito", "Sandstone"), ("grey", "Calcário cinza", "Grey limestone"), ("red", "Arenito vermelho", "Red sandstone")), TIMBER("oak_smoked", "leaves"), IRON(when="leaves")],
    [# the rings of the arch, and the stepped jambs with their shafts under them
     A.sweep(order, "spring", "stone", NEAR, "(i + 0.5) * st", 0.002, z=zo("i"), let=dict(dep=f"{zo('i')} - zw"), count="orders"), A.sweep(order_far, "spring", "stone", [1, 1], "(i + 0.5) * st", 0.002, 2, z=zo("i"), let=dict(dep=f"{zo('i')} - zw"), count="orders"), A.band("i * st", "(i + 1) * st", f"{zo('i')} - zw", "spring", f"({zo('i')} + zw) / 2", "stone", FAR, "0", 4, count="orders"),
     box("st + 0.004", "spring", "zj - zw", ["s * (aa + (o + 0.5) * st)", 0, "(zj + zw) / 2"], "stone", ALL, let=dict(o="floor(i / 2)", s=side, zj=zo("o") + " - cr * 2.1"), count="2 * orders", hide="top bottom back", joined=True, grain="y"),
     tube("cr", [[0, "0.02", 0], [0, "spring - ch", 0]], ["x", 0, "z"], "stone", ALL, let=nook, count="2 * orders", grain="y"),
     # bases: a square block, two rolls with a hollow between; a ring half way up
     box("st + 0.012", 0.17, "sd + cr * 1.2", ["s * (aa + (o + 0.5) * st)", 0, zo("o") + " - sd / 2 - cr * 0.1"], "stone", MID, let=nook, count="2 * orders", hide="bottom back", joined=True, round=0.006),
     skin([[0, a, 0] for a in (0.16, 0.205, 0.235, 0.255, 0.285, 0.31, 0.335)], [[f"cr * {a}", f"cr * {a}"] for a in (1.5, 1.52, 1.3, 1.12, 1.16, 1.24, 1.0)], ["x", 0, "z"], "stone", NEAR, let=nook, count="2 * orders", steps=1, around=12, hide="bottom top"), skin([[0, a, 0] for a in (0.16, 0.22, 0.32)], [[f"cr * {a}", f"cr * {a}"] for a in (1.5, 1.4, 1.0)], ["x", 0, "z"], "stone", [1, 1], let=nook, count="2 * orders", steps=1, around=8, hide="bottom top"), skin([[0, a, 0] for a in (-0.045, 0, 0.045)], [[f"cr * {a}", f"cr * {a}"] for a in (0.98, 1.36, 0.98)], ["x", "spring * 0.52", "z"], "stone", NEAR, let=nook, count="2 * orders", steps=1, around=12, hide="bottom top"),
     # capitals: a ring, a bell all covered with leaves, and three great buds that carry the corners of the abacus
     skin([[0, a, 0] for a in (0, 0.018, 0.036)], [[f"cr * {a}", f"cr * {a}"] for a in (0.98, 1.24, 1.0)], ["x", "spring - ch", "z"], "stone", NEAR, let=nook, count="2 * orders", steps=1, around=14, hide="bottom top"),
     skin([[0, a, 0] for a in ("0.03", "0.2 * cb", "0.42 * cb", "0.7 * cb", "cb + 0.002")], [[f"cr * {a}", f"cr * {a}"] for a in (1.0, 1.16, 1.12, 1.34, 1.66)], ["x", "spring - ch", "z"], "carved", NEAR, let=nook, count="2 * orders", steps=1, around=14, hide="bottom top"), cyl("cr", "ch", ["x", "spring - ch", "z"], "carved", FROM_MID, top="cr * 1.6", let=nook, count="2 * orders", hide="top bottom"),
     on_shaft(3, "(e - 1) * 45", "cr * 1.0", "spring - ch + 0.4 * cb", "cb * 0.66", "cr * (e == 1 ? 0.42 : 0.52)", "cr * (e == 1 ? 0.6 : 0.95)"),
     *[box(f"st + {a}", h_, f"sd + cr * 1.2 + {a}", ["s * (aa + (o + 0.5) * st)", f"spring - {y_}", zo("o") + " - sd / 2 + cr * 0.16"], "stone", lv, let=nook, count="2 * orders", hide="back", round=0.006, joined=True) for a, h_, y_, lv, r_ in ((0.0, 0.045, 0.09, NEAR, 0.012), (0.03, 0.05, 0.048, MID, 0.014))],
     # a garland of foliage between the rolls of every ring; or a zigzag roll
     A.sweep(garland, "spring", "carved", NEAR, "(i + 0.5) * st", 0.002, z=zo("i"), count="carve == 0 ? orders : 0"), A.sweep([garland[k] for k in (0, 2, 4)], "spring", "carved", [1, 1], "(i + 0.5) * st", 0.002, 2, z=zo("i") + " + 0.02 * st", count="carve == 0 ? orders : 0"),
     part("tube", "stone", NEAR, [0, "spring", zo("i") + " - 0.004"], points=[["0.085 * st", "-0.03 * st"], ["0.07 * st", "0.09 * st"], [0, "0.15 * st"], ["-0.07 * st", "0.09 * st"], ["-0.085 * st", "-0.03 * st"]], path=zig, count="carve == 1 ? orders : 0"),
     # the mass they are cut in: a gable, its moulded coping with crockets, a finial, pierced circles in its field
     gable(NEAR, 1), gable([1, 1], 2), gable(FAR, 4), A.band("dd", "dd + pier * 0.6", "zf - zw", "spring", "(zf + zw) / 2", "stone", MID, "spring", 1, when="crown == 2", joined=True), A.band("dd", "dd + pier * 0.6", "zf - zw", "spring", "(zf + zw) / 2", "stone", FAR, "spring", 4, when="crown == 2"),
     A.sweep([[-0.05, -0.03], [0.07, -0.03], [0.075, 0.03], [0.045, 0.075], [0.01, 0.09], [-0.03, 0.07], [-0.045, 0.02]], "spring", "stone", NEAR, "crown == 2 ? dd + pier * 0.6 - 0.03 : dd + 0.05", down=0.05, z="zf"), A.sweep([[-0.05, -0.03], [0.075, -0.03], [0.055, 0.07], [-0.03, 0.08]], "spring", "stone", [1, 1], "crown == 2 ? dd + pier * 0.6 - 0.03 : dd + 0.05", 0.05, 2, z="zf"), rosette_(f"{side} * (ax0 + (crown == 2 ? dd + pier * 0.6 - 0.03 : dd + 0.05))", "spring - 0.11", "zf", 0.09, 0.09, 2, lobes_=5, around=20),
     part("tube", "stone", MID, [0, "spring", "(zf + zw) / 2"], points=[["(zw - zf) / 2 - 0.1", 0.0], ["(zf - zw) / 2", -0.01], ["(zf - zw) / 2", 0.13], ["(zw - zf) / 2 + 0.03", 0.15], ["(zw - zf) / 2 - 0.05", 0.12], ["(zw - zf) / 2 - 0.09", 0.07]], path=[[f"{g} * (bb + ce)", f"y2 + (y1 - slope * ce - y2) * {abs(g)}", 0] for g in (1, 0.95, 0.07, 0, -0.07, -0.95, -1)], when="crown < 2"),
     part("tube", "stone", FAR, [0, "spring", "(zf + zw) / 2"], points=[["(zw - zf) / 2 - 0.1", 0.0], ["(zf - zw) / 2", -0.01], ["(zf - zw) / 2", 0.13]], path=[["bb + ce", "y1 - slope * ce", 0], [0, "y2", 0], ["-bb - ce", "y1 - slope * ce", 0]], when="crown < 2"),
     crocket("s * bb * c_", "spring + y2 - slope * bb * c_ + 0.13", "zf - 0.06", "ck", [0, "s * 90", "s * (atan2(1, slope) - 6)"], "crown == 0 ? 2 * nc : 0", let=dict(c_="0.06 + 0.80 * (floor(i / 2) + 0.5) / nc", s=side)),
     crocket("s * bb * c_", "spring + y2 - slope * bb * c_ + 0.13", "zf - 0.06", "ck", [0, "s * 90", "s * (atan2(1, slope) - 6)"], "crown == 0 ? 2 * nc : 0", let=dict(c_="0.06 + 0.80 * (floor(i / 2) + 0.5) / nc", s=side), lobes_=2, coat=False, lv=[1, 1]),
     crocket("s * bb * c_", "spring + y2 - slope * bb * c_ + 0.13", "zf - 0.06", "ck", [0, "s * 90", "s * (atan2(1, slope) - 6)"], "crown == 0 ? 2 * nc : 0", let=dict(c_="0.06 + 0.80 * (floor(i / 2) + 0.5) / nc", s=side), lobes_=2, coat=False, poor=2, lv=FAR),
     when_("crown == 0", [skin([[0, a, 0] for a in (-0.05, 0.1, 0.17, 0.2, 0.23, 0.42, 0.55, 0.6, 0.66)], [[a, a] for a in (0.09, 0.07, 0.06, 0.1, 0.06, 0.045, 0.075, 0.05, 0.004)], [0, "spring + y2 + 0.1", "zf - 0.12"], "aged", NEAR, steps=1, around=14), crocket("0.035 * sin(45 + 90 * i)", "spring + y2 + (i < 4 ? 0.31 : 0.50)", "zf - 0.12 + 0.035 * cos(45 + 90 * i)", "i < 4 ? 0.155 : 0.105", [0, "45 + 90 * i", 0], 8, lobes_=2), skin([[0, a, 0] for a in (-0.05, 0.12, 0.26, 0.42, 0.55, 0.66)], [[a, a] for a in (0.09, 0.07, 0.07, 0.045, 0.075, 0.004)], [0, "spring + y2 + 0.1", "zf - 0.12"], "aged", [1, 1], steps=1, around=8, hide="bottom"), crocket("0.035 * sin(45 + 90 * i)", "spring + y2 + (i < 4 ? 0.31 : 0.50)", "zf - 0.12 + 0.035 * cos(45 + 90 * i)", "i < 4 ? 0.155 : 0.105", [0, "45 + 90 * i", 0], 8, lobes_=2, coat=False, poor=1, lv=[1, 1]), box(0.24, 0.76, 0.24, [0, "spring + y2 - 0.04", "zf - 0.12"], "aged", FAR, turn=[180, 0, 0], taper=0.1)]),
     part("tube", "aged", NEAR, ["gx", "spring + gy", "zf - 0.003"], points=[[0.05, 0], [0.033, 0.042], [0, 0.06], [-0.033, 0.042], [-0.05, 0]], path=[[f"gr * {num(math.cos(math.radians(a)))}", f"gr * {num(math.sin(math.radians(a)))}", 0] for a in range(0, 361, 15)], count="crown == 0 ? 3 : crown == 1 ? 2 : 0", let=field, when="gr > 0.12"), [q_ for q_ in cusped(4, "gx", "spring + gy", "gr * 0.86", 0.018, "crown == 0 ? 3 : crown == 1 ? 2 : 0", field, "gr > 0.12", z="zf + 0.02", per=7, size=1.12, edge=(-20, 90, 200), disc_=20) if q_["levels"][0] == 0], prism(0.09, circle("gr * 0.98", 16), ["gx", "spring + gy", "zf + 0.012"], "aged", [1, 1], holes=[foils(4, "gr * 0.80", 5, 1.12)], count="crown == 0 ? 3 : crown == 1 ? 2 : 0", let=field, when="gr > 0.12"),
     # under a level cornice: a row of leaves
     curl("-bb + 2 * bb * (i + 0.5) / nd", "spring + y2 - 0.2", "zf - 0.005", 0.2, 0.07, 0.13, [0, 0, 0], "crown == 1 ? nd : 0", tip=0.9),
     # the piers at both sides, a strip of foliage up their fronts, and their pinnacles
     when_("crown == 0", [box("pw2", f"{TOPS} + 0.25", "zf + 0.09 - zw", ["pcx", 0, "(zf + 0.09 + zw) / 2"], "stone", ALL, let=PX, count=2, hide="bottom back", joined=True, grain="y"), box("pw2 + 0.08", 0.24, "zf + 0.13 - zw", ["pcx", 0, "(zf + 0.13 + zw) / 2"], "stone", MID, let=PX, count=2, round=0.006, hide="bottom back"), box("pw2 + 0.04", 0.05, "zf + 0.11 - zw", ["pcx", 0.24, "(zf + 0.11 + zw) / 2"], "stone", NEAR, let=PX, count=2, round=0.006, hide="bottom back"),
         *[box(f"pw2 + {a}", h_, f"zf + 0.09 + {a / 2} - zw", ["pcx", f"{TOPS} + {y_}", f"(zf + 0.09 + {a / 2} + zw) / 2"], "stone", MID, let=PX, count=2, round=0.006, hide="back") for a, h_, y_ in ((0.05, 0.05, 0.2), (0.1, 0.07, 0.25))],
         when_("relief", [box("pw2 * 0.6", f"{TOPS} - 0.32", 0.03, ["pcx", 0.4, "zf + 0.1"], "carved_strip", MID, let=PX, count=2, joined=True, hide="back", round=0.006), *[box(0.022, f"{TOPS} - 0.32", 0.04, [f"pcx + {s_} * (pw2 * 0.3 + 0.016)", 0.4, "zf + 0.1"], "stone", NEAR, let=PX, count=2, hide="back top bottom", round=0.006) for s_ in (1, -1)]]),
         # pinnacles: a square shaft with a small gable to each side, a steep pyramid with three leaves up every edge, a flower on its point
         box("pw2 * 0.86", "pw2 * 1.25 + 0.08", "pw2 * 0.86", ["pcx", f"{TOPS} + 0.24", "pcz"], "stone", ALL, let=PX, count=2, hide="bottom", grain="y"),
         prism("pw2 * 1.02", [["-pw2 * 0.5", 0], ["pw2 * 0.5", 0], ["pw2 * 0.5", "pw2 * 0.10"], [0, "pw2 * 0.98"], ["-pw2 * 0.5", "pw2 * 0.10"]], ["(i < 2 ? -1 : 1) * (bb - pw2 / 2)", f"{TOPS} + 0.32 + pw2 * 0.80", "pcz"], "aged", MID, count=4, turn=[0, "90 * (i % 2)", 0], round=0.012),
         prism("pw2 * 0.90", [["-pw2 * 0.24", 0], ["pw2 * 0.24", 0], ["pw2 * 0.24", "pw2 * 0.34"], ["pw2 * 0.13", "pw2 * 0.56"], [0, "pw2 * 0.68"], ["-pw2 * 0.13", "pw2 * 0.56"], ["-pw2 * 0.24", "pw2 * 0.34"]], ["(i < 2 ? -1 : 1) * (bb - pw2 / 2)", f"{TOPS} + 0.32 + pw2 * 0.10", "pcz"], "carved", NEAR, count=4, turn=[0, "90 * (i % 2)", 0]),
         box("pw2 * 0.70", "pw2 * 2.6", "pw2 * 0.70", ["pcx", f"{TOPS} + 0.32 + pw2 * 1.2", "pcz"], "stone", ALL, let=PX, count=2, turn=[180, 0, 0], taper=0.12),
         crocket("pcx + rr_ * sin(e % 2 == 0 ? 45 : -45)", f"{TOPS} + 0.32 + pw2 * (1.32 + 2.6 * t_)", "pcz + rr_ * cos(e % 2 == 0 ? 45 : -45)", "pw2 * (0.32 - 0.035 * floor(e / 2))", [0, "e % 2 == 0 ? 45 : -45", 0], 12, let=dict(e="i % 6", s="i < 6 ? -1 : 1", pcx="s * (bb - pw2 / 2)", t_="0.20 + 0.24 * floor(e / 2)", rr_="pw2 * 0.46 * (1 - 0.88 * t_)"), lobes_=2),
         crocket("pcx + rr_ * sin(e % 2 == 0 ? 45 : -45)", f"{TOPS} + 0.32 + pw2 * (1.32 + 2.6 * t_)", "pcz + rr_ * cos(e % 2 == 0 ? 45 : -45)", "pw2 * (0.32 - 0.035 * floor(e / 2))", [0, "e % 2 == 0 ? 45 : -45", 0], 12, let=dict(e="i % 6", s="i < 6 ? -1 : 1", pcx="s * (bb - pw2 / 2)", t_="0.20 + 0.24 * floor(e / 2)", rr_="pw2 * 0.46 * (1 - 0.88 * t_)"), lobes_=2, coat=False, poor=1, lv=[1, 1]),
         crocket("pcx + rr_ * sin(e % 2 == 0 ? 135 : -135)", f"{TOPS} + 0.32 + pw2 * (1.32 + 2.6 * t_)", "pcz + rr_ * cos(e % 2 == 0 ? 135 : -135)", "pw2 * (0.32 - 0.035 * floor(e / 2))", [0, "e % 2 == 0 ? 135 : -135", 0], 12, let=dict(e="i % 6", s="i < 6 ? -1 : 1", pcx="s * (bb - pw2 / 2)", t_="0.20 + 0.24 * floor(e / 2)", rr_="pw2 * 0.46 * (1 - 0.88 * t_)"), lobes_=2, coat=False),
         crocket("pcx + rr_ * sin(e % 2 == 0 ? 135 : -135)", f"{TOPS} + 0.32 + pw2 * (1.32 + 2.6 * t_)", "pcz + rr_ * cos(e % 2 == 0 ? 135 : -135)", "pw2 * (0.32 - 0.035 * floor(e / 2))", [0, "e % 2 == 0 ? 135 : -135", 0], 12, let=dict(e="i % 6", s="i < 6 ? -1 : 1", pcx="s * (bb - pw2 / 2)", t_="0.20 + 0.24 * floor(e / 2)", rr_="pw2 * 0.46 * (1 - 0.88 * t_)"), lobes_=2, coat=False, poor=2, lv=[1, 1]),
         crocket("(i < 4 ? -1 : 1) * (bb - pw2 / 2) + 0.05 * pw2 * sin(90 * i)", f"{TOPS} + 0.32 + pw2 * 3.80", "pcz + 0.05 * pw2 * cos(90 * i)", "pw2 * 0.26", [0, "90 * i", 0], 8, lobes_=2), crocket("(i < 4 ? -1 : 1) * (bb - pw2 / 2) + 0.05 * pw2 * sin(90 * i)", f"{TOPS} + 0.32 + pw2 * 3.80", "pcz + 0.05 * pw2 * cos(90 * i)", "pw2 * 0.26", [0, "90 * i", 0], 8,lobes_=2, coat=False, poor=1, lv=[1, 1]), skin([[0, 0, 0], [0, "pw2 * 0.30", 0], [0, "pw2 * 0.44", 0], [0, "pw2 * 0.60", 0]], [["pw2 * 0.07", "pw2 * 0.07"], ["pw2 * 0.05", "pw2 * 0.05"], ["pw2 * 0.10", "pw2 * 0.10"], [0.004, 0.004]], [f"{side} * (bb - pw2 / 2)", f"{TOPS} + 0.32 + pw2 * 3.7", "pcz"], "aged", NEAR, steps=1, around=8, count=2, hide="bottom")]),
     # a second band of foliage along the outer arch
     A.sweep([[0.055, -0.01], [0.045, 0.03], [0.0, 0.05], [-0.045, 0.03], [-0.055, -0.01]], "spring", "carved", NEAR, "dd + 0.18", 0.0, z="zf", when="carve == 0 && crown < 2"), A.sweep([[0.055, -0.01], [0.0, 0.05], [-0.055, -0.01]], "spring", "carved", [1, 1], "dd + 0.18", 0.0, 2, z="zf", when="carve == 0 && crown < 2"),
     # lintel and tympanum: a frieze of leaves, a vine that winds out from the middle
     box("2 * aa + 0.06", "lh", 0.16, [0, "h", "zw + 0.085"], "stone", MID, joined=True, round=0.008), box("2 * aa + 0.06", "lh", 0.16, [0, "h", "zw + 0.085"], "carved_lintel", FAR, joined=True, when="relief"), box("2 * aa + 0.06", "lh", 0.16, [0, "h", "zw + 0.085"], "stone", FAR, joined=True, when="!relief"), A.fill("0.03", 0.1, "spring", "zw + 0.055", "aged", NEAR, down="0.01", every=1, joined=True), A.fill("0.03", 0.1, "spring", "zw + 0.055", "aged", [1, 1], down="0.01", every=4, joined=True), A.fill("0.03", 0.1, "spring", "zw + 0.055", "carved_field", FAR, down="0.01", every=4, joined=True, when="relief"), A.fill("0.03", 0.1, "spring", "zw + 0.055", "aged", FAR, down="0.01", every=4, joined=True, when="!relief"), box("2 * aa", 0.035, 0.05, [0, "i == 0 ? h + 0.01 : spring - 0.045", "zw + 0.175"], "stone", NEAR, count=2, hide="left right back", round=0.006),
     when_("relief", [profile([["zw + 0.16", "h + 0.04"], ["zw + 0.21", "h + 0.052"], ["zw + 0.235", "h + lh / 2"], ["zw + 0.21", "h + lh - 0.052"], ["zw + 0.16", "h + lh - 0.04"]], "2 * aa - 0.01", [0, 0, 0], "carved_lintel", MID, joined=True, hide="left right"), A.fill(-0.045, 0.05, "spring", "zw + 0.095", "carved_field", MID, down="-0.05", every=1, joined=True),
         *[part("tube", "aged", NEAR, [0, "spring + my", "zw + 0.118"], points=[[f"{k} * 0.034", 0], [f"{k} * 0.022", 0.034], [0, 0.046], [f"-{k} * 0.022", 0.034], [f"-{k} * 0.034", 0]], path=[[f"{f} * mr * {num(math.cos(math.radians(a)))}", f"{f} * mr * {num(math.sin(math.radians(a)))}", 0] for a in range(0, 361, 10)]) for f, k in ((1.1, 1.0),)], cyl("mr * 1.1", 0.03, [0, "spring + my - 0.015", "zw + 0.12"], "aged", MID, turn=[90, 0, 0]), rosace("0", "spring + my", "zw + 0.13", "mr * 0.97", "0.03 + 0.17 * mr"), rosace("0", "spring + my", "zw + 0.13", "mr * 0.97", "0.03 + 0.17 * mr", lv=[1, 1], poor=True),
         rosette_("(i == 0 ? -1 : 1) * sx_", "spring + sy_", "zw + 0.118", "mr * 0.42", "0.03 + 0.14 * mr", 2, "aged", lobes_=8, around=24), part("tube", "aged", NEAR, ["(i == 0 ? -1 : 1) * sx_", "spring + sy_", "zw + 0.118"], points=[[0.02, 0], [0, 0.03], [-0.02, 0]], path=[[f"mr * 0.46 * {num(math.cos(math.radians(a)))}", f"mr * 0.46 * {num(math.sin(math.radians(a)))}", 0] for a in range(0, 361, 15)], count=2)]),
     when_("post", [box("pw", "h", "pw * 1.2", [0, 0, "zw - 0.02"], "stone", ALL, hide="bottom", joined=True, round=0.006), box("pw * 1.35", 0.16, "pw * 1.5", [0, "h - 0.16", "zw - 0.02"], "stone", MID, round=0.006), box("pw * 1.3", 0.28, "pw * 1.45", [0, 0, "zw - 0.02"], "stone", MID, hide="bottom", round=0.006), curl("(i % 3 - 1) * pw * 0.34", "h - 0.5", "zw - 0.02 + pw * 0.6", 0.34, "pw * 0.16", "pw * 0.24", [0, 0, 0], 3, tip=0.9)]),
     # the leaves: true boards, straps that narrow to a spear, domed nails
     box(0.051, "h", "zl + 0.165 + wall / 2", [f"{side} * (aa - 0.0255)", 0, "(zl + 0.165 - wall / 2) / 2"], "leaf", ALL, count="leaves ? 2 : 0", hide="top bottom", grain="y"), box(0.03, "h", 0.05, [f"{side} * (aa - 0.066)", 0, "zl + 0.068"], "leaf", MID, count="leaves ? 2 : 0", hide="top bottom", grain="y"), box("w - 0.1", 0.066, "zl + 0.165 + wall / 2", [0, "h - 0.066", "(zl + 0.165 - wall / 2) / 2"], "leaf", ALL, when="leaves", hide="left right"), box("w - 0.1", 0.03, 0.05, [0, "h - 0.092", "zl + 0.068"], "leaf", MID, when="leaves", hide="left right"), box(0.12, "h", 0.03, [f"{side} * (aa + 0.055)", 0, "-wall / 2 - 0.0145"], "stone", MID, count=2, hide="bottom"), box("2 * aa + 0.23", 0.12, 0.03, [0, "h - 0.005", "-wall / 2 - 0.0145"], "stone", MID),
     box("lw / nb - 0.008", "h - 0.08", "0.05 * (0.94 + 0.12 * rand(i))", ["(i < nb ? -1 : 1) * (0.003 + lw * (i % nb + 0.5) / nb)", 0.012, "zl + 0.012"], "leaf", MID, count="leaves ? 2 * nb : 0", grain="y", round=0.006, moves="leaf"), box("lw", "h - 0.08", 0.03, ["(i == 0 ? -1 : 1) * (lw / 2 + 0.003)", 0.012, "zl - 0.02"], "leaf", ALL, count="leaves ? 2 : 0", grain="x", moves="leaf"), box("lw - 0.06", 0.16, 0.035, ["(i < 3 ? -1 : 1) * lw / 2", "0.2 + (h - 0.6) * (i % 3) / 2", "zl - 0.052"], "leaf", MID, count="leaves ? 6 : 0", round=0.006, grain="x", moves="leaf"),
     box(0.05, "h - 0.1", 0.03, [0.002, 0.012, "zl + 0.05"], "leaf", MID, count="leaves ? 2 : 0", when="i == 1", grain="y", round=0.006, moves="leaf"),
     strap("(i < 3 ? -1 : 1) * (aa - 0.056)", "0.28 + (h - 0.6) * (i % 3) / 2", "zl + 0.04", "lw * 0.86", "(i < 3 ? 1 : -1)", "leaves ? 6 : 0", tall=0.075, moves="leaf"), stud(0.017, "(i < 9 ? -1 : 1) * (aa - 0.1 - lw * 0.27 * (i % 3))", "0.28 + (h - 0.6) * (floor(i / 3) % 3) / 2", "zl + 0.049", "iron", "leaves ? 18 : 0", moves="leaf"),
     part("tube", "iron", NEAR, ["(i == 0 ? -1 : 1) * 0.12", 1.1, "zl + 0.06"], points=[[0.009, -0.006], [0, 0.01], [-0.009, -0.006]], path=[[num(0.075 * math.cos(math.radians(a))), num(-0.07 + 0.075 * math.sin(math.radians(a))), num(0.004 - 0.008 * math.sin(math.radians(a)))] for a in range(0, 361, 24)], count="leaves ? 2 : 0", moves="leaf"), skin([[0, 0, 0], [0, 0, 0.012], [0, 0, 0.03]], [[0.055, 0.055], [0.046, 0.046], [0.012, 0.012]], ["(i == 0 ? -1 : 1) * 0.12", 1.1, "zl + 0.036"], "iron", NEAR, count="leaves ? 2 : 0", steps=1, around=16, hide="bottom", moves="leaf")],
    {"zw": "wall / 2", "st": "clamp(w * 0.13, 0.22, 0.46)", "sd": "clamp(w * 0.1, 0.18, 0.38)", "cr": "min(st * 0.3, sd * 0.4)", "ch": "clamp(st * 1.45, 0.3, 0.62)", "cb": "ch - 0.09", "hd": "carve == 1 ? 0.001 : 0.1 * st", "lh": "clamp(w * 0.15, 0.26, 0.6)", "spring": "h + lh", **A.let, "dd": "orders * st", "pier": "clamp(w * 0.22, 0.38, 0.95)", "bb": "aa + dd + pier", "zf": zo("orders - 1"), "pw2": "pier * 0.7", "pcz": "zf + 0.09 - pw2 / 2", "slope": "crown == 0 ? 1.25 : 0", "y2": f"{top_of} + (crown == 0 ? 0.3 : 0.32)", "y1": "y2 - slope * bb",
     "ce": "crown == 0 ? -pw2 / 2 : 0.06", "gm": "ar + dd + (y2 - ar - dd) * 0.48", "gr": "crown == 0 ? min((y2 - ar - dd) * 0.155, 0.6) : min(pier * 0.8 + dd * 0.12, 0.6)",
     "ck": "clamp(0.12 + 0.052 * w, 0.18, 0.44)", "nc": "max(3, round(bb * 1.6 / (3.6 * ck)))", "nd": "max(5, round(2 * bb / 0.26))", "mr": "min(0.3 * ar, 0.34 * aa)", "my": "min(1.25 * mr + 0.03, 0.46 * ar)", "sx_": "0.66 * aa", "sy_": "0.46 * mr + 0.07", "pw": "clamp(w * 0.12, 0.2, 0.45)", "zl": "-wall / 2 + 0.07", "lw": "aa - 0.056", "nb": "max(3, min(16, round(lw / 0.2)))"},
    cut=dict(w="w", h="h"), clear=dict(front=2, back="w / 2"), over="max(0.95, sd * (orders + 0.5))", loose=True, moving=[HUNG("aa - 0.052", "zl - 0.036")], anchors=STAND(), facts=[fact("clear", "Vão livre", "Clear opening", "w - (leaves ? 0.1 : 0) - (post ? pw : 0)", "m"), fact("height", "Altura do portal", "Height of the portal", "spring + (crown == 2 ? ar + dd : y2)", "m")])


# ------------------------------------------------------------------ the iwan, from the mosque of Isfahan: a tiled frame, a turquoise cable along the arch, and behind it a half vault of hanging cells under a shell
HUES = ("limestone", "sandstone", "grey", "red")
for p_ in carved["parts"]:  # one stone for all of it; the picture of the carving in three sizes, so that a leaf is about a twelfth of the field it fills
    if p_["material"] == "aged":
        p_.update(material=[f"aged_{h_}" for h_ in HUES], pick="hue")
    elif p_["material"] == "stone":
        p_.update(material=[f"worn_{h_}" for h_ in HUES], pick="hue")
    elif p_["material"] == "carved":
        p_.update(material=[f"carved_{h_}" for h_ in HUES], pick="hue")
    elif p_["material"].startswith("carved_"):
        size_ = {"carved_field": "(w < 2.5 ? 0 : w < 4.2 ? 1 : 2)", "carved_lintel": "(lh > 0.42 ? 1 : 0)", "carved_strip": "(pw2 > 0.42 ? 1 : 0)"}[p_["material"]]
        p_.update(material=[f"carved_{h_}{tag}" for tag in ("", "_2", "_3") for h_ in HUES], pick=f"hue + 4 * {size_}")

I, B = Head("a", "w", ("tudor", "pointed"), limits=dict(tudor=(0.8, 1.02, 1.2), pointed=(1.02, 1.25, 1.7))), Head("b", "dw + 0.1", ("tudor",), form="0", rise="(dw + 0.1) * 0.42", n=12, limits=dict(tudor=(0.4, 0.8, 1.2)))
TILE = lambda id, d, pt, en, when=None: stuff(id, pt, en, d, "tile ceramic masonry stone wall clay plaster", when)
BOXED = [["aa", 0], ["aa", "dv"], ["-aa", "dv"], ["-aa", 0]]
BOW = [(-0.945 + 1.945 * math.cos(math.radians(60.9 * k / 3)), 1.945 * math.sin(math.radians(60.9 * k / 3)) / 1.7) for k in range(4)]  # a pointed arch, half its width and its height being 1
RING = lambda r, k=8: [[f"{r} * {num(math.cos(math.radians(360 * j / k + 180 / k)))}", f"{r} * {num(math.sin(math.radians(360 * j / k + 180 / k)))}"] for j in range(k)]
lev = lambda t: f"(-vb + ts_ * (({t}) + 0.85))"  # the height of a tier above the springing; what is under the lowest one is where its hoods run down the wall


TIERS = 7  # the lines of the tiers, 0 to the most there can be; what each is worth is said once, in the recipe's own `let`
def tier_lets():
    """The height of every line, the half width of the arch there (rt), and of the honeycomb's own line half its width (wt), how deep it lies (dt), how round it is (mt)."""
    line = lambda k, T: {f"yt{k}": lev(T), f"rt{k}": I.reach(f"yt{k}"), f"wt{k}": f"max(0.05, min(rt{k}, aa - 0.52 * cell0) - 0.014)", f"dt{k}": f"dl_ * (1 - 0.5 * pow(({T}) / tiers, 1.15))", f"mt{k}": f"min(1, 0.06 + 1.0 * ({T}) / tiers)"}
    out = {"cm_": "nn_ - 2 * cb", "cn_": "nn_ / 2", "ch_": "cm_ / 2", "dl_": "dv - 0.05 - 1.0 * cell0"}
    for k in range(TIERS):
        out.update(line(k, str(k)))
    return {**out, **line("_half", "3.5"), **line("_last", "tiers")}


def of_tier(name, t):
    """What a line is worth, by its number: a formula that looks it up."""
    if str(t).isdigit():
        return f"{name}{t}"
    if t in ("3.5", "tiers"):
        return f"{name}{'_half' if t == '3.5' else '_last'}"
    var, more = (t[:-4], 1) if t.endswith(" + 1") else (t, 0)
    return "".join(f"{var} == {k} ? {name}{k + more} : " for k in range(TIERS - 1 - more)) + f"{name}{TIERS - 1}"


def plan(k, t, half=False):
    """The line of a tier seen from above: at the foot it follows the three walls, higher up it draws in to half an oval and comes forward. wa, da: half its width, how deep."""
    said = str(t).isdigit() or t in ("3.5", "tiers")
    y, d, m = [of_tier(q, t) for q in ("yt", "dt", "mt")] if said else (f"-vb + ts_ * ({t} + 0.85)", f"dl_ * (1 - 0.5 * pow(({t}) / tiers, 1.15))", f"min(1, 0.06 + ({t}) / tiers)")
    return {f"y{k}": y, f"wa{k}": of_tier("wt", t), f"da{k}": d, f"om{k}": m, **({f"ra{k}": of_tier("rt", t)} if half else {})}


def place_(name, pos):
    """Where along the line it is: P counts the cells from the right end, `cb` being the first corner and nn_ - cb the second. u: across, from 1 to -1; e: into the depth, 0 to 1; c, s: the same on the oval."""
    P = f"p{name}"
    return {P: f"clamp({pos}, 0, nn_)", f"uw_{name}": f"clamp(1 - 2 * ({P} - cb) / cm_, -1, 1)", f"ew_{name}": f"min(1, min({P}, nn_ - {P}) / cb)", f"vw_{name}": f"45 * (1 - uw_{name}) + ({P} * 2 < nn_ ? 45 * ew_{name} : 90 - 45 * ew_{name})", f"cw_{name}": f"cos(vw_{name})", f"sw_{name}": f"sin(vw_{name})"}


def spot(name, pos, k, wall=False):
    """A place on the line of tier k; wall: and the place on the wall behind it."""
    P = f"p{name}"
    out = {**place_(name, pos), f"x{name}": f"wa{k} * (uw_{name} * (1 - om{k}) + om{k} * cw_{name})", f"q{name}": f"da{k} * (ew_{name} * (1 - om{k}) + om{k} * sw_{name})"}
    if wall:
        out.update({f"X{name}": f"{P} < cb + 0.01 ? aa - 0.004 : {P} > nn_ - cb - 0.01 ? 0.004 - aa : x{name}", f"Q{name}": f"ew_{name} < 0.99 ? q{name} : dv - 0.03"})
    return out


ARC = [((1 - (-0.945 + 1.945 * math.cos(math.radians(60.9 * u)))) ** 1.4, math.sin(math.radians(60.9 * u)) / math.sin(math.radians(60.9))) for u in (0, 0.3, 0.55, 0.78, 1)]  # a pointed arch from its foot to its crown, broad in the shoulder: how far in, how high
def out_(k):
    """Which way is outwards at a point of that arch, in shares of the way across and up."""
    (g0, b0), (g1, b1) = ARC[max(k - 1, 0)], ARC[min(k + 1, len(ARC) - 1)]
    a, b = b1 - b0, 0.62 * (g1 - g0)
    return (0.0, 1.0) if k == len(ARC) - 1 else (a / math.hypot(a, b), b / math.hypot(a, b))


THIN = (0.5, 0.62, 0.8, 1.0, 1.0)  # how wide a rib is along the arch, its foot slender: there two of them meet
mix = lambda **k: " + ".join(f"{num(c)} * {n}" for n, c in k.items() if abs(c) > 1e-4) or "0"
QUARTER = [(1 - math.cos(math.pi / 2 * r / 4), 1 - math.sin(math.pi / 2 * r / 4)) for r in range(5)]  # from the wall to the front: how far out, how far still below


def cells_(when):
    """The half vault, honeycomb as at Isfahan. A cell is one hollow shell: from a round base that lies back in the vault it rises and leans out to a pointed
    arch whose feet stand on the crowns of the two cells under it. Broad ones and narrow ones by turns in every other tier. Between two arches a hollow kite
    opens from the foot they share and carries the base of the next cell. Flat ribs of light glaze lie over all their edges. The lowest cells are niches: their
    hoods run back and down to the wall and end there in arches, and where two hoods meet a bracket tapers to the wall. In the two corners a great one reaches
    over two tiers. The lower edge climbs in steps from the corners to the middle of the wall. nn_: cells of a tier, an odd number, so that a broad one is in the middle."""
    n, many_ = "nn_", "(nn_ + 1)"
    near_ = lambda m: f"abs(abs({m} - cn_) - ch_)"  # how many cells it is from the nearer corner
    there = lambda t, m: f"{near_(m)} < ({t} == 0 ? 2 : {t} == 1 ? 2.5 : 99)"  # is there a cell of tier t with its middle at m
    lean = lambda k: f"({near_(k)} < 1.5 ? 0 : ({k}) % 2 == 0 ? -0.15 : 0.15)"  # feet of the even tiers move together in pairs
    base = {"t_": f"floor(i / {many_})", "c_": f"i % {many_}", "ev": "t_ % 2 == 0 ? 1 : 0", "o_": "ev ? 0 : -0.5", **plan(0, "t_"), **plan(1, "t_ + 1"), "sg": "0.10 * ts_", "sh": "t_ == tiers - 1 ? 0 : 0.10 * ts_"}
    foot = lambda k: f"{k} + o_ + (ev ? {lean(k)} : 0)"
    crown = lambda k: f"{k} + o_ + 0.5 + (ev ? 0 : {lean(k)})"
    back = lambda a, b, f: {"le": f"max(0.02, sqrt((x{b} - x{a}) * (x{b} - x{a}) + (q{b} - q{a}) * (q{b} - q{a})))", "exe": f"(q{b} - q{a}) * {f}", "eqe": f"(x{a} - x{b}) * {f}"}  # into the vault, square to a chord
    mid = "(c_ + o_ + 0.5)"
    great = f"(t_ < 2 && {near_(mid)} < 0.6)"
    carried = f"t_ > 0 && ({there('(t_ - 1)', mid + ' - 0.5')} || {there('(t_ - 1)', mid + ' + 0.5')})"
    one = {**base, **spot("a", foot("c_"), 0), **spot("b", foot("(c_ + 1)"), 0), **spot("c", crown("c_"), 1), **back("a", "b", 0.52), "hw": "min(rb_, 0.12 * le)", "nx": "(xa - xb) / le", "nq": "(qa - qb) / le", "hx": "hw * nx", "hq": "hw * nq"}
    kite = {**base, **spot("a", foot("c_"), 0), **spot("c", crown("(c_ - 1)"), 1), **spot("d", crown("c_"), 1), **back("c", "d", 0.52)}
    in_tier = f"({when}) && c_ < {n} + (1 - ev) && !{great}"
    many = f"tiers * {many_}"
    mine = dict(let={**one, "t_": f"floor(i / {many_}) + 1"}, count=f"(tiers - 1) * {many_}", when=f"{in_tier} && {there('t_', mid)} && {carried}")
    edged = dict(let=one, count=many, when=f"{in_tier} && {there('t_', mid)}")
    fk = "(c_ + o_)"
    theirs = dict(let=kite, count=many, when=f"({when}) && (ev || c_ > 0) && !(t_ == 0 && {near_("c_")} < 0.5) && ({there('t_', fk + ' - 0.5')} || {there('t_', fk + ' + 0.5')})")
    at = [0, "spring + y0", "zv"]
    inner, out = "left right top bottom", []
    for lv, arc, rows_, hood in ((NEAR, (0, 1, 2, 3, 4), 5, QUARTER), ([1, 1], (0, 2, 4), 2, QUARTER[::2])):
        fine = lv == NEAR
        cols = [(-1, k) for k in arc] + [(1, k) for k in arc[-2::-1]]  # from the left foot over the crown to the right one
        path, laid = [], []
        for r in range(rows_ + 1):
            f = math.pi / 2 * r / rows_
            up, over = math.sin(f), 1 - math.cos(f)
            for j, (sd, e) in enumerate(cols):
                g, b = ARC[e]
                c = -math.cos(math.pi * j / (len(cols) - 1))  # along the base: -1 at the left foot (b), 1 at the right one (a)
                deep = math.sqrt(max(0, 1 - c * c)) * (1 - over)
                k = dict(a=(1 + c) / 2 * (1 - over) + ((1 - g) * over if sd > 0 else 0), b=(1 - c) / 2 * (1 - over) + ((1 - g) * over if sd < 0 else 0), c=g * over)
                q = r / rows_  # in the picture of a cell, half a metre square: from its foot to its arch
                laid.append([float(num(0.5 * (j / (len(cols) - 1) * (1 - q) + (g / 2 if sd < 0 else 1 - g / 2) * q))), float(num(0.5 * b * q))])
                path.append([mix(xa=k["a"], xb=k["b"], xc=k["c"], exe=deep), f"ts_ * {num(b * up)} - sg * {num((1 - c * c) * (1 - over))}", f"-({mix(qa=k['a'], qb=k['b'], qc=k['c'], eqe=deep)})"])
        flare = []
        for g, b in [ARC[e] for e in arc]:
            for c in ((-1, -0.5, 0, 0.5, 1) if fine else (-1, 0, 1)):
                deep = math.sqrt(max(0, 1 - c * c)) * g
                flare.append([mix(xa=1 - g, xd=(1 - c) / 2 * g, xc=(1 + c) / 2 * g, exe=deep), f"ts_ * {num(b)} - sh * {num((1 - c * c) * g * g)}", f"-({mix(qa=1 - g, qd=(1 - c) / 2 * g, qc=(1 + c) / 2 * g, eqe=deep)})"])
        out += [shell(len(cols), path, 0.01, at, "cells", lv, points=laid, steps=1, hide="back " + inner, **mine), shell(5 if fine else 3, flare, 0.01, at, "tile_arabesque_rust", lv, steps=1, hide="back " + inner, **theirs)]

        def rib(places, half, off, before, m, kw, hide="back left right" if fine else "back left right top bottom", thick=0.016):
            """A flat band along an arch, before its edge: off, half: where its middle lies and half its width, in shares of hw."""
            return shell(len(places), [[f"{mix(xa=(1 - ARC[e][0]) * (sd > 0), xb=(1 - ARC[e][0]) * (sd < 0), xc=ARC[e][0])} + {num((off + s * half) * THIN[e] * out_(e)[0] * sd)} * hx + {before} * nq", f"ts_ * {num(ARC[e][1])} + hw * {num((off + s * half) * THIN[e] * out_(e)[1])}",
                                           f"-({mix(qa=(1 - ARC[e][0]) * (sd > 0), qb=(1 - ARC[e][0]) * (sd < 0), qc=ARC[e][0])} + {num((off + s * half) * THIN[e] * out_(e)[0] * sd)} * hq - {before} * nx)"] for s in (-1, 1) for sd, e in places], thick, at, m, lv, steps=1, hide=hide, **kw)
        out += [rib(cols, 1.0, 0.0, 0.014, "glaze_straw", edged)] + ([rib(cols, 0.16, -0.42, 0.018, "glaze_turquoise", edged, "back " + inner)] if fine else [])
        # the light line along the round base of a cell
        if fine:
            out.append(shell(7, [[f"{mix(xa=(1 + c) / 2, xb=(1 - c) / 2, exe=math.sqrt(max(0, 1 - c * c)))} + 0.012 * nq", f"{s} * hw * 0.5 - sg * {num(1 - c * c)}", f"-({mix(qa=(1 + c) / 2, qb=(1 - c) / 2, eqe=math.sqrt(max(0, 1 - c * c)))} - 0.012 * nx)"] for s in (-1, 1) for c in [-math.cos(math.pi * j / 6) for j in range(7)]], 0.012, at, "glaze_straw", lv, steps=1, hide="back left right", **mine))
        # the hoods of the lowest cells, half by half: an open cell has both; where a tier stops, the half arch of the kite that is there has one
        for hs in (0, 1):
            f_, next_ = ("c_", mid + " - 1") if hs == 0 else ("(c_ + 1)", mid + " + 1")
            lets = {**base, **spot("a", foot(f_), 0, True), **spot("c", crown("c_"), 1, True), "lw": "max(0.02, sqrt((Xc - Xa) * (Xc - Xa) + (Qc - Qa) * (Qc - Qa)))", "nx": "(Xa - Xc) / lw", "nq": "(Qa - Qc) / lw", "wx_": f"pa < cb ? -1 : pa > {n} - cb ? 1 : 0", "wq_": "wx_ == 0 ? -1 : 0"}
            kw = dict(let=lets, count=f"3 * {many_}", when=f"{in_tier} && ({there('t_', mid)} ? !({carried}) : {there('t_', next_)})")
            order_ = arc[::-1] if hs == 0 else arc
            out.append(shell(len(order_), [[mix(Xa=(1 - F) * (1 - ARC[e][0]), Xc=(1 - F) * ARC[e][0], xa=F * (1 - ARC[e][0]), xc=F * ARC[e][0]), f"ts_ * {num(ARC[e][1] - 0.85 * down)}", f"-({mix(Qa=(1 - F) * (1 - ARC[e][0]), Qc=(1 - F) * ARC[e][0], qa=F * (1 - ARC[e][0]), qc=F * ARC[e][0])})"] for F, down in hood for e in order_], 0.01, at, "tile_arabesque_pale", lv, steps=1, hide="back " + inner, **kw))
            # where the hood meets the wall, the light line that makes an arched panel of it
            out.append(shell(len(order_), [[f"{mix(Xa=1 - ARC[e][0], Xc=ARC[e][0])} + rb_ * {num(s * 0.6 * (0.16, 0.6, 0.9, 1, 1)[e] * out_(e)[0])} * nx + 0.012 * wx_", f"ts_ * {num(ARC[e][1] - 0.85)} + rb_ * {num(s * 0.6 * (0.16, 0.6, 0.9, 1, 1)[e] * out_(e)[1])}", f"-({mix(Qa=1 - ARC[e][0], Qc=ARC[e][0])} + rb_ * {num(s * 0.6 * (0.16, 0.6, 0.9, 1, 1)[e] * out_(e)[0])} * nq + 0.012 * wq_)"] for s in (-1, 1) for e in order_], 0.012, at, "glaze_straw", lv, steps=1, hide="back left right", **kw))
            half = {**{k: v for k, v in lets.items() if k not in ("lw", "nx", "nq", "wx_", "wq_")}, "le": "2 * max(0.02, sqrt((xc - xa) * (xc - xa) + (qc - qa) * (qc - qa)))", "hw": "min(rb_, 0.12 * le)", "nx": "2 * (xa - xc) / le", "nq": "2 * (qa - qc) / le", "fx": f"nq * {-1 if hs else 1}", "fq": f"nx * {1 if hs else -1}"}
            out.append(shell(len(order_), [[f"{mix(xa=1 - ARC[e][0], xc=ARC[e][0])} + hw * {num(s * THIN[e] * out_(e)[0])} * nx + 0.014 * fx", f"ts_ * {num(ARC[e][1])} + hw * {num(s * THIN[e] * out_(e)[1])}", f"-({mix(qa=1 - ARC[e][0], qc=ARC[e][0])} + hw * {num(s * THIN[e] * out_(e)[0])} * nq + 0.014 * fq)"] for s in (-1, 1) for e in order_], 0.016, at, "glaze_straw", lv, steps=1, hide="back left right", let=half, count=f"3 * {many_}", when=f"{in_tier} && !({there('t_', mid)}) && {there('t_', next_)}"))
        # every foot ends in a small drop; a free one is a bracket: its edge runs back to the wall and tapers
        if fine:
            out.append(skin([[0, "-0.24 * ts_", 0], [0, "-0.08 * ts_", 0], [0, "0.10 * ts_", 0]], [[0.004, 0.004], ["rb_ * 0.72", 0.02], ["rb_ * 1.05", 0.024]], ["xa", "spring + y0", "zv - qa + 0.006"], "glaze_straw", lv, steps=1, around=4, turn=[0, "atan2(qd - qc, xc - xd)", 0], hide="top", **theirs))
        free = {**base, **spot("a", foot("c_"), 0, True), "ux": f"pa < cb - 0.01 || pa > {n} - cb + 0.01 ? 0 : 1", "uq": f"pa < cb - 0.01 ? -1 : pa > {n} - cb + 0.01 ? 1 : 0"}  # u: along the wall behind it, to the right as one looks at it
        out.append(shell(3, [[f"{mix(Xa=1 - F, xa=F)} + {u} * rb_ * {num(0.10 + 0.75 * F ** 0.8)} * ux", f"-0.85 * ts_ * {num(down)} - {num(0.010 + (0.016 if u == 0 else 0))}", f"-({mix(Qa=1 - F, qa=F)} + {u} * rb_ * {num(0.10 + 0.75 * F ** 0.8)} * uq) + {num(0.008 * (1 - F))}"] for F, down in hood for u in (-1, 0, 1)], 0.012, at, "glaze_straw", lv, steps=1, hide="back bottom", let=free, count=f"3 * {many_}", when=f"({when}) && (ev || c_ > 0) && !(t_ == 0 && {near_("c_")} < 0.5) && ({there('t_', fk + ' - 0.5')} || {there('t_', fk + ' + 0.5')}) && (t_ == 0 || !({there('(t_ - 1)', fk)}))"))
        # the great ones: their edge is that of the three small ones they take the place of, their hood goes to the two walls and into the corner
        big = {"m_": f"i == 0 ? cb : {n} - cb", **plan(0, "0"), **plan(1, "1"), **plan(2, "2"), **spot("a", "m_ - 1", 0, True), **spot("b", "m_ + 1", 0, True), **spot("g", "m_ - 0.5", 1, True), **spot("h", "m_ + 0.5", 1, True), **spot("c", "m_", 2, True), **back("a", "b", 0.52), "hw": "rb_", "nx": "(xa - xb) / le", "nq": "(qa - qb) / le", "hx": "hw * nx", "hq": "hw * nq"}
        edge = [(dict(b=1 - ARC[e][0], h=ARC[e][0]), ARC[e][1], -1, e) for e in arc] + [(dict(h=1 - ARC[e][0], c=ARC[e][0]), 1 + ARC[e][1], -1, e) for e in arc[1:]]
        edge += [({dict(b="a", h="g", c="c")[q]: v for q, v in k.items()}, b, 1, e) for k, b, _, e in edge[-2::-1]]
        kw = dict(let=big, count=2, when=when)
        pick_ = lambda k, small, large, F: mix(**{small + a: v * F for a, v in k.items()}, **{large + a: v * (1 - F) for a, v in k.items()})
        out.append(shell(len(edge), [[pick_(k, "x", "X", F), f"ts_ * {num(b - 0.85 * down)}", f"-({pick_(k, 'q', 'Q', F)})"] for F, down in hood for k, b, _, _ in edge], 0.01, at, "tile_arabesque_pale", lv, steps=1, hide="back " + inner, **kw))
        for m, half, off, before in (("glaze_straw", 1.0, 0.0, 0.016), ("glaze_turquoise", 0.16, -0.42, 0.02))[:2 if fine else 1]:
            out.append(shell(len(edge), [[f"{pick_(k, 'x', 'X', 1)} + {num((off + s * half) * THIN[e] * out_(e)[0] * sd)} * hx + {before} * nq", f"ts_ * {num(b)} + hw * {num((off + s * half) * THIN[e] * out_(e)[1])}", f"-({pick_(k, 'q', 'Q', 1)} + {num((off + s * half) * THIN[e] * out_(e)[0] * sd)} * hq - {before} * nx)"] for s in (-1, 1) for k, b, sd, e in edge], 0.016, at, m, lv, steps=1, hide="back left right", **kw))
    # a plate round the foot of the half shell, cut along the last line: a piece to every stretch of it
    ring = {**plan(0, "tiers"), **spot("a", "i + (tiers % 2) * 0.5", 0), **spot("b", "i + 1 + (tiers % 2) * 0.5", 0)}
    out.append(upright([["xa", "0.002 + qa"], ["xb", "0.002 + qb"], ["xb * 1.45", "0.002 + qb * 1.45"], ["xa * 1.45", "0.002 + qa * 1.45"]][::-1], 0.045, [0, "spring + y0 - 0.006", "zv - 0.002"], "glaze_turquoise", MID, let=ring, count="nn_ - tiers % 2", when=when, joined=True))
    # by the arch: what stands before the first cell of every tier; the lowest one comes down to the wall as the hoods do
    edge_ = {"t_": "floor(i / 2) + 2", **plan(0, "t_", True), **plan(1, "t_ + 1", True)}
    out.append(prism(0.02, [["wa0 - 0.004", 0], [f"max(wa0, ra0) + 0.02", 0], [f"max(wa1, ra1) + 0.02", "ts_"], ["wa1 - 0.004", "ts_"]], [0, "spring + y0", "zv - 0.012"], "tile_arabesque_pale", MID, let=edge_, count="2 * (tiers - 2)", when=when, turn=[0, "i % 2 == 0 ? 0 : 180", 0]))
    out.append(prism(0.02, [["aa + 0.02", "-0.86 * ts_"], ["aa + 0.02", 0.001]] + [[f"{num(F)} * (wa0 - 0.004) + {num(1 - F)} * (aa - 0.004)", f"-0.85 * ts_ * {num(down)}"] for F, down in QUARTER[::-1]], [0, "spring + y0", "zv - 0.012"], "tile_arabesque_pale", MID, let={"t_": "2", **plan(0, "t_")}, count=2, when=when, turn=[0, "i * 180", 0]))
    # from afar: one skin from the wall to the half shell with its cells painted on. Its lower edge follows the steps: low about the corners, high in the middle
    places = ["nn_", "nn_ - cb + 2", "nn_ - cb", "nn_ - cb - 2", "nn_ - cb - 2.6", "nn_ / 2", "cb + 2.6", "cb + 2", "cb", "cb - 2", "0"]
    names, rows = {**plan(0, "0"), **plan(1, "2"), **plan(2, "3.5"), **plan(3, "tiers")}, []
    low = lambda c: c in (1, 2, 3, 7, 8, 9)
    laid = [[f"-0.425 * ({pos})", f"0.425 * ({0 if low(c) else 2} + {num(T)})"] for T in (-0.4, 0.3) for c, pos in enumerate(places)] + [[f"-0.425 * ({pos})", f"0.425 * ({T})"] for T in ("2.6", "3.5", "tiers") for pos in places]  # where it lies in the picture: one cell to a cell
    for c, pos in enumerate(places):
        names.update(spot(str(c), pos, 0 if low(c) else 1, True))
    for F, down in ((0, 1), (1, 0)):
        rows += [[mix(**{f"x{c}": F, f"X{c}": 1 - F}), f"y{0 if low(c) else 1} + ts_ * {num(0.3 * F - 0.7 * down)}", f"-({mix(**{f'q{c}': F, f'Q{c}': 1 - F})})"] for c in range(11)]
    for r in (1, 2, 3):
        rows += [[f"wa{r} * (uw_{c} * (1 - om{r}) + om{r} * cw_{c})", f"y{r} + ts_ * {0.6 if r == 1 else 0}", f"-da{r} * (ew_{c} * (1 - om{r}) + om{r} * sw_{c})"] for c in range(11)]
    out.append(shell(11, rows, 0.01, [0, "spring", "zv"], "tile_honeycomb", FAR, points=laid, steps=1, hide="back " + inner, let=names, when=when))
    out.append(prism(0.02, [["wa0 - 0.004", 0], ["aa - 0.004", "-0.7 * ts_"], ["aa + 0.02", "-0.7 * ts_"], ["max(wa1, ra1) + 0.02", "y1 - y0"], ["max(wa2, ra2) + 0.02", "y2 - y0"], ["wa2 - 0.004", "y2 - y0"], ["wa1 - 0.004", "y1 - y0"]], [0, "spring + y0", "zv - 0.012"], "tile_arabesque_pale", FAR, let={**plan(0, "2"), **plan(1, "3.5", True), **plan(2, "tiers", True)}, count=2, when=when, turn=[0, "i * 180", 0]))
    return out


def frieze(x, y, z, long_, tall, n=1, along="x", when=None):
    """A band of painted tile: whole lengths of one picture, as many as fit, so that it begins and ends with its pattern."""
    m = f"max(1, round(({long_}) / ({tall})))"
    u = f"(floor(i / {n}) + 0.5 - {m} / 2) * ({long_}) / {m}"
    return part("card", "tile_picture", ALL, [f"{x} + {u}", y, z] if along == "x" else [x, y, f"{z} + {u}"], size=[f"({long_}) / {m}", tall], picture="tile_frieze", count=f"{n} * {m}", when=when, turn=None if along == "x" else [0, 90, 0])


def framed(x, y, wide, tall, z, n, picture, when=None, turn=None):
    """A painted panel, whole with its borders, within two raised fillets. (x, y): the middle of its foot."""
    kw = dict(count=n, when=when, turn=turn)
    rect = lambda d: [[f"({wide}) / 2 - {d}", d], [f"({wide}) / 2 - {d}", f"({tall}) - {d}"], [f"-({wide}) / 2 + {d}", f"({tall}) - {d}"], [f"-({wide}) / 2 + {d}", d]]
    return [prism(0.034, rect(0), [x, y, z], "body", MID, holes=[rect(0.022)], **kw), prism(0.026, rect(0.02), [x, y, z], "glaze_turquoise", NEAR, holes=[rect(0.034)], **kw), part("card", "tile_picture", ALL, [x, f"{y} + 0.028", z] if turn else [x, f"{y} + 0.028", f"{z} + 0.006"], size=[f"({wide}) - 0.056", f"({tall}) - 0.056"], picture=picture, **kw)]


def rosette(x, y, z, r, n):
    """The one medallion in a corner of the frame."""
    return [part("card", "tile_picture", ALL, [x, f"{y} - ({r})", f"{z} + 0.012"], size=[f"2 * ({r})", f"2 * ({r})"], picture="tile_medallion", count=n)]


line3 = [[0.014, -0.014], [0.014, 0.014], [-0.014, 0.014], [-0.014, -0.014]]
half_frame = lambda every, d, lv, m, z, t_, off, top_="hh": prism(t_, [[f"hw - ({off})", "-spring"], [f"hw - ({off})", f"({top_}) - spring"], [0, f"({top_}) - spring"]] + I.right(d, every)[::-1] + [[I.at(0, d)[0], "-spring"]], [0, "spring", z], m, lv, count=2, turn=[0, "i * 180", 0], joined=True)
spandrel = lambda every, lv: prism(0.02, [["sx", "-0.02"], ["sx", "sy - spring"], [0, "sy - spring"]] + I.right(0.13, every)[::-1] + [[I.at(0, 0.13)[0], "-0.02"]], [0, "spring", "zf + 0.01"], "tile", lv, count=2, turn=[0, "i * 180", 0], joined=True)
iwan = recipe("portal_iwan", "Iwan portal", M + "arches of 3 to 12 m by 5 to 20 m in a frame that rises 1 to 3 m over them, niches 2 to 6 m deep, four to nine tiers of cells in the half vault, a door of 1.20 to 2.20 m at the back",
    ["2 * hw + 0.1", "hh + 0.3", "wall + 2 * depth"],
    [W(4.0, 2.6, 8, "Largura do arco", "Width of the arch"), H(5.6, 4.0, 12, "Altura do arco", "Height of the arch"), WALL(0.3), length("depth", "Profundidade do nicho", "Depth of the niche", 1.45, 1.1, 4), length("fw", "Largura da moldura", "Width of the frame", 1.0, 0.5, 2.5, step=0.05), I.choice("tudor"), I.height(0.6),
     choice("vault", "Meia abóbada", "Half vault", "cells", ("cells", "Mocárabes", "Muqarnas"), ("smooth", "Lisa, com nervuras", "Smooth, ribbed")), count("tiers", "Fiadas de mocárabes", "Tiers of cells", 5, 4, 6, "vault == 0"), switch("leaves", "Folhas da porta", "Leaves of the door", True),
     TILE("tile", "tile_arabesque", "Azulejo", "Tile"), TILE("cells", "tile_cell", "Azulejo das células", "Tile of the cells", "vault == 0"), TILE("body", "brick_fire", "Corpo e avesso", "Body and back"), STONE("travertine", "Rodapé de pedra", "Stone dado"), TIMBER("walnut_warm", "leaves")],
    [half_frame(2, 0, NEAR, "body", "zf - 0.045", 0.09, 0), half_frame(2, 0, [1, 1], "body", "zf - 0.045", 0.09, 0), box("hw - aa - 0.03", "hh", "fd - 0.08", [f"{side} * (hw + aa + 0.03) / 2", 0, "zw + (fd - 0.08) / 2"], "body", MID, count=2, hide="bottom", joined=True), box("2 * aa + 0.08", "hh - hi - 0.06", "fd - 0.08", [0, "hi + 0.06", "zw + (fd - 0.08) / 2"], "body", MID, joined=True, hide="left right"), half_frame(4, 0, FAR, "tile", "zw + fd / 2", "fd", 0), I.band(-0.014, 0.004, 0.1, "spring", "zf - 0.052", "glaze_turquoise", NEAR, "spring", 2),
     # the frame: a border along the top, spandrels, panels one over another at the sides
     box("hw - sx", "sy - 1", 0.02, [f"{side} * (sx + hw) / 2", 1, "zf + 0.008"], "body", FAR, count=2, hide="top bottom back"), spandrel(1, NEAR), spandrel(2, [1, 1]), box("2 * hw - 0.1", "fb", 0.02, [0, "hh - fb - 0.07", "zf + 0.01"], "tile", MID, joined=True), frieze("0", "hh - fb - 0.07", "zf + 0.0215", "2 * hw - 0.06", "fb"), box("2 * hw - 0.02", 0.035, 0.05, [0, "i == 0 ? hh - 0.07 : hh - fb - 0.105", "zf + 0.022"], "glaze_turquoise", MID, count=2), box("2 * hw - 0.02", 0.022, 0.034, [0, "i == 0 ? hh - 0.035 : hh - fb - 0.127", "zf + 0.014"], "glaze_cream", NEAR, count=2),
     box("2 * hw + 0.1", 0.09, "fd + 0.1", [0, "hh", "zw + fd / 2 + 0.03"], "body", ALL, round=0.006), box("2 * hw + 0.02", 0.05, "fd + 0.04", [0, "hh + 0.09", "zw + fd / 2 + 0.01"], "glaze_turquoise", ALL),
     I.sweep([[0.016, -0.014], [0, 0.016], [-0.016, -0.014]], "spring", "glaze_cream", NEAR, 0.128, "spring - 1", z="zf + 0.012"), box(0.03, "sy - 1", 0.034, [f"{side} * (sx + 0.008)", 1, "zf + 0.014"], "glaze_cream", MID, count=2, hide="top bottom back"),
     framed(f"{side} * (sx + hw + 0.0) / 2", "1.0 + ph_ * floor(i / 2) + 0.02", "hw - sx - 0.07", "ph_ - 0.04", "zf + 0.014", "2 * np_", "tile_panel", "hw - sx > 0.36"),
     framed(f"{side} * (sx + hw + 0.0) / 2", "sy - sq_ + 0.02", "hw - sx - 0.07", "sq_ - 0.04", "zf + 0.014", 2, "tile_panel_square", "hw - sx > 0.36"),
     rosette(f"{side} * xs", "ys", "zf + 0.02", "rs", 2),
     # the cable: a twisted cord of glazed tile
     part("tube", "cable_turquoise", NEAR, [0, "spring", "zf + 0.014"], radius="rp", path=[[*q, 0] for q in I.line(0.045, "spring - 1.1")]), I.band(-0.01, 0.1, 0.09, "spring", "zf + 0.02", "glaze_turquoise", [1, 1], "spring - 1.1", 2), I.band(-0.01, 0.1, 0.09, "spring", "zf + 0.02", "glaze_turquoise", FAR, "spring - 1.1", 4),
     # the foot of the frame: slabs of stone, a turned vase under each end of the cable
     box("hw - ax0 - 0.17", 0.96, 0.05, [f"{side} * (hw + ax0 + 0.17) / 2", 0, "zf + 0.022"], "stone", ALL, count=2, hide="bottom back", joined=True), box("hw - ax0 + 0.02", 0.14, 0.09, [f"{side} * (hw + ax0 + 0.01) / 2", 0, "zf + 0.04"], "stone", NEAR, count=2, hide="bottom back"), box(0.17, 0.6, 0.17, [f"{side} * (ax0 + 0.05)", 0.5, "zf + 0.01"], "stone", FROM_MID, count=2, hide="top bottom"), box(0.2, 0.5, 0.18, [f"{side} * (ax0 + 0.05)", 0, "zf + 0.01"], "stone", ALL, count=2, hide="bottom"),
     skin([[0, 0, 0], [0, 0.05, 0], [0, 0.17, 0], [0, 0.29, 0], [0, 0.46, 0], [0, 0.55, 0], [0, 0.6, 0]], [[0.085, 0.085], [0.062, 0.062], [0.1, 0.1], [0.106, 0.106], [0.055, 0.055], [0.083, 0.083], [0.085, 0.085]], [f"{side} * (ax0 + 0.05)", 0.5, "zf + 0.01"], "stone", NEAR, steps=1, around=16, count=2),
     # the niche: a box of masonry whose inside is lined
     box(0.2, "hi + 0.25", "depth", [f"{side} * (aa + 0.1)", 0, "zb + depth / 2"], "body", ALL, count=2, hide="bottom", joined=True), box("2 * aa + 0.4", 0.2, "depth + 0.2", [0, "hi + 0.05", "zb + depth / 2 - 0.1"], "body", ALL, joined=True), box("aa - dw / 2 + 0.15", "hi + 0.05", 0.2, [f"{side} * (aa + 0.25 + dw / 2) / 2", 0, "zb - 0.1"], "body", ALL, count=2, hide="bottom", joined=True), box("dw + 0.1", "hi + 0.05 - dh - br", 0.2, [0, "dh + br", "zb - 0.1"], "body", ALL, joined=True, hide="left right"), B.wall("dw + 0.1", "br", 0.2, "dh", "body", NEAR, z="zb - 0.1"), B.wall("dw + 0.1", "br", 0.2, "dh", "body", FROM_MID, every=3, z="zb - 0.1"),
     box(0.03, "hi - 1", "dv - 0.002", [f"{side} * (aa + 0.013)", 1, "zb + dv / 2"], "tile", ALL, count=2, joined=True, hide="top bottom"), box("aa - dw / 2 - 0.05", "hi - 1", 0.03, [f"{side} * (aa + dw / 2 + 0.05) / 2", 1, "zb + 0.013"], "tile", ALL, count=2, joined=True, hide="top bottom"), box("dw + 0.1", "hi - dh - br", 0.03, [0, "dh + br", "zb + 0.013"], "tile", ALL, joined=True, hide="top bottom"), B.wall("dw + 0.1", "br", 0.03, "dh", "tile", NEAR, z="zb + 0.013"), B.wall("dw + 0.1", "br", 0.03, "dh", "tile", FROM_MID, every=3, z="zb + 0.013"), box("2 * aa + 0.02", 0.03, "dv - 0.01", [0, "hi + 0.026", "zb + dv / 2"], "tile", ALL, hide="left right front back"),
     # the running border under the vault, on the three walls, and its fillets
     box("2 * aa", "bh_", 0.02, [0, "yb_", "zb + 0.036"], "tile", MID, joined=True), frieze("0", "yb_", "zb + 0.048", "2 * aa - 0.02", "bh_"), frieze(f"{side} * (aa - 0.022)", "yb_", "zb + dv / 2", "dv - 0.04", "bh_", 2, "z"), box(0.02, "bh_", "dv - 0.03", [f"{side} * (aa - 0.01)", "yb_", "zb + dv / 2"], "tile", MID, count=2, joined=True), box("2 * aa - 0.06", 0.022, 0.04, [0, "yb_ + (i == 0 ? -0.02 : bh_)", "zb + 0.045"], "glaze_cream", NEAR, count=2), box(0.04, 0.022, "dv - 0.03", [f"{side} * (aa - 0.012)", "yb_ + (i < 2 ? -0.02 : bh_)", "zb + dv / 2"], "glaze_cream", NEAR, count=4),
     framed(f"{side} * (aa + dw / 2 + 0.24) / 2", 1.06, "aa - dw / 2 - 0.34", "yb_ - 1.14", "zb + 0.036", 2, "tile_panel_low", "yb_ > 1.7"), framed(f"{side} * (aa - 0.01)", 1.06, "dv - 0.3", "yb_ - 1.14", "zb + dv / 2", 2, "tile_panel_low", "yb_ > 1.7", turn=[0, 90, 0]),
     box(0.05, 1.0, "dv - 0.002", [f"{side} * (aa - 0.0)", 0, "zb + dv / 2"], "stone", ALL, count=2, joined=True, hide="bottom"), box("aa - dw / 2 - 0.2", 1.0, 0.05, [f"{side} * (aa + dw / 2 + 0.2) / 2", 0, "zb + 0.025"], "stone", ALL, count=2, joined=True, hide="bottom"), box(0.075, 0.12, "dv - 0.004", [f"{side} * (aa - 0.012)", 0, "zb + dv / 2"], "stone", NEAR, count=2, hide="bottom"), box("aa - dw / 2 - 0.2", 0.12, 0.075, [f"{side} * (aa + dw / 2 + 0.2) / 2", 0, "zb + 0.0375"], "stone", NEAR, count=2, hide="bottom"),
     # the door: a pointed arch of tile edged in turquoise, a wooden frame, two panelled leaves
     B.band(0.0, 0.15, 0.06, "dh", "zb + 0.045", "tile_arabesque_pale", NEAR, "dh", 1), B.sweep([[f"0.022 * {num(math.cos(math.radians(a)))}", f"0.022 * {num(math.sin(math.radians(a)))}"] for a in range(45, 405, 90)], "dh", "glaze_turquoise", NEAR, 0.16, "dh", 2, z="zb + 0.07"), B.sweep(line3, "dh", "glaze_cream", NEAR, 0.004, "dh", 2, z="zb + 0.07"), B.fill(-0.0, 0.05, "dh", "zb - 0.03", "tile", NEAR, 0.0, 1), B.fill(-0.0, 0.05, "dh", "zb - 0.03", "tile", [1, 1], 0.0, 3), B.fill(-0.0, 0.05, "dh", "zb - 0.03", "tile", FAR, 0.0, 6), B.band(0.0, 0.2, 0.066, "dh", "zb + 0.045", "tile_arabesque_pale", [1, 1], "dh", 3), B.band(0.0, 0.2, 0.066, "dh", "zb + 0.045", "tile_arabesque_pale", FAR, "dh", 6), B.band(0.145, 0.185, 0.09, "dh", "zb + 0.052", "glaze_turquoise", [1, 1], "dh", 3), B.band(0.145, 0.185, 0.09, "dh", "zb + 0.052", "glaze_turquoise", FAR, "dh", 6),
     box(0.09, "dh", 0.16, [f"{side} * (dw / 2 + 0.005)", 0, "zb - 0.06"], "leaf", ALL, count=2, hide="top bottom", round=0.006, grain="y"), box("dw + 0.1", 0.1, 0.17, [0, "dh - 0.06", "zb - 0.06"], "leaf", ALL, grain="x"), box("dw - 0.085", 0.034, 0.024, [0, "dh - 0.088", "zb - 0.031"], "leaf", MID, grain="x"),
     panelled("(i == 0 ? -1 : 1) * (dw / 4 - 0.02)", 0.01, "zb - 0.075", "dw / 2 - 0.043", "dl", [(0.16, "dl * 0.36 - 0.055"), ("dl * 0.36 + 0.055", "dl * 0.76 - 0.055"), ("dl * 0.76 + 0.055", "dl - 0.11")], "leaves ? 2 : 0", stile="0.105", moves="leaf"),
     stud(0.019, "(i < 12 ? -1 : 1) * (0.055 + (dw / 2 - 0.15) * (i % 3) / 2)", "0.01 + (r_ == 0 ? 0.08 : r_ == 1 ? dl * 0.36 : r_ == 2 ? dl * 0.76 : dl - 0.055)", "zb - 0.046", "brass", "leaves ? 24 : 0", let=dict(r_="floor((i % 12) / 3)"), moves="leaf"),
     box(0.042, "dh - 0.09", 0.034, [0.002, 0.02, "zb - 0.028"], "leaf", NEAR, count="leaves ? 2 : 0", when="i == 1", moves="leaf", grain="y"), skin([[0, 0, 0], [0, 0, 0.012], [0, 0, 0.022]], [[0.046, 0.046], [0.038, 0.038], [0.008, 0.008]], ["(i == 0 ? -1 : 1) * 0.072", "0.01 + dl * 0.56", "zb - 0.045"], "brass", NEAR, count="leaves ? 2 : 0", steps=1, around=18, hide="bottom", moves="leaf"),
     part("tube", "brass", NEAR, ["(i == 0 ? -1 : 1) * 0.072", "0.01 + dl * 0.56 - 0.036", "zb - 0.026"], points=RING(0.008, 3), path=[[num(0.04 * math.cos(math.radians(a))), num(0.04 * math.sin(math.radians(a))), num(0.006 - 0.008 * math.sin(math.radians(a)))] for a in range(0, 361, 30)], count="leaves ? 2 : 0", moves="leaf"),
     # the vault
     framed("0", "spring - vb + 0.08 * ts_", "1.65 * ts_", "1.65 * ts_", "zb + 0.036", 1, "tile_panel_square", "vault == 0"), cells_("vault == 0"),
     part("lathe", "tile_rays", MID, [0, "spring + st_", "zv"], points=[[f"{num(max(math.sin(math.radians(v)), 0.001))} * sd_", f"{num(math.cos(math.radians(v)))} * (ar * 0.97 - st_)"] for v in range(0, 91, 10)], sweep=180, oval="sa_ / sd_", when="vault == 0", grain="x"), part("lathe", "tile_rays", FAR, [0, "spring + st_", "zv"], points=[[f"{num(max(math.sin(math.radians(v)), 0.001))} * sd_", f"{num(math.cos(math.radians(v)))} * (ar * 0.97 - st_)"] for v in range(0, 91, 45)], sweep=180, oval="sa_ / sd_", when="vault == 0", grain="x"),
     part("tube", "glaze_turquoise", NEAR, [0, "spring + st_", "zv"], points=[[0.024, -0.02], [0.024, 0.02], [-0.024, 0.02], [-0.024, -0.02]], path=[[f"sa_ * {num(0.985 * math.cos(math.radians(a)))}", 0, f"-sd_ * {num(0.985 * math.sin(math.radians(a)))} - 0.002"] for a in range(0, 181, 10)], when="vault == 0"),
     skin([[0, 0.02, 0], [0, -0.05, 0], [0, -0.085, 0]], [[0.16, 0.16], [0.11, 0.11], [0.02, 0.02]], [0, "spring + ar * 0.96", "zv - 0.16"], "glaze_turquoise", NEAR, steps=1, around=20, hide="bottom", when="vault == 0"),
     when_("vault == 1", [part("lathe", "tile", MID, [0, "spring", "zv"], points=[[f"max(ax{k}, 0) * (dv - 0.04) / aa", f"ay{k}"] for k in range(12, -1, -1)], sweep=180, oval="aa * 0.995 / (dv - 0.04)"), part("lathe", "tile", FAR, [0, "spring", "zv"], points=[[f"max(ax{k}, 0) * (dv - 0.04) / aa", f"ay{k}"] for k in range(12, -1, -3)], sweep=180, oval="aa * 0.995 / (dv - 0.04)"), part("tube", "glaze_cream", NEAR, [0, "spring", "zv"], points=[[0.03, -0.02], [0.03, 0.02], [-0.03, 0.02], [-0.03, -0.02]], path=[[f"max(ax{k}, 0.03) * 0.985 * cos(b)", f"ay{k} - 0.01", f"-max(ax{k}, 0.03) * 0.985 * (dv - 0.04) / aa * sin(b)"] for k in range(0, 13)], let=dict(b="180 * (i + 0.5) / 9"), count=9), part("tube", "glaze_cream", [1, 1], [0, "spring", "zv"], points=[[0.03, -0.02], [0.03, 0.02], [-0.03, 0.02], [-0.03, -0.02]], path=[[f"max(ax{k}, 0.03) * 0.985 * cos(b)", f"ay{k} - 0.01", f"-max(ax{k}, 0.03) * 0.985 * (dv - 0.04) / aa * sin(b)"] for k in range(0, 13, 3)], let=dict(b="180 * (i + 0.5) / 9"), count=9), upright(BOXED + [[f"aa * 0.985 * {num(math.cos(math.radians(a)))}", f"0.002 + (dv - 0.05) * {num(math.sin(math.radians(a)))}"] for a in range(180, -1, -9)], 0.1, [0, "spring - 0.08", "zv - 0.004"], "glaze_turquoise", MID), upright(BOXED + [[f"aa * 0.985 * {num(math.cos(math.radians(a)))}", f"0.002 + (dv - 0.05) * {num(math.sin(math.radians(a)))}"] for a in range(180, -1, -30)], 0.1, [0, "spring - 0.08", "zv - 0.004"], "glaze_turquoise", FAR)])],
    {"zw": "wall / 2", "fd": "0.32", "zf": "zw + fd", "zb": "zw - depth", "zv": "zf - 0.095", "dv": "zv - zb", "hw": "w / 2 + fw", **I.let, "vb": "vault == 0 ? 0.5 * ar : 0", "dw": "clamp(w * 0.32, 1.1, 2.2)", **B.let, "hi": "max(h, (ar + vb + br + 2.36) / 0.945)", "hh": "hi + clamp(fw * 1.1, 0.7, 2.2)", "spring": "hi - ar", "ts_": "(vb + 0.58 * ar) / (tiers + 0.85)", "nr0_": "2 * (aa + dv - 0.8) / (1.15 * ts_)", "nn_": "nr0_ < 12 ? 11 : nr0_ < 15.5 ? 13 : nr0_ < 19 ? 17 : 21", "cell0": "2 * (w / 2 + depth) / nn_", "rb_": "0.034 * clamp(w / 4, 0.75, 1.7)", "cb": "clamp(round(nn_ * (dv - 0.05 - cell0) / (2 * (aa + dv - 0.05 - 1.5 * cell0))), 2, 5)", "fb": "clamp(fw * 0.42, 0.24, 0.8)", "sx": "max(aa + 0.2, min(hw - 0.05, aa + 0.2))", "sy": "hh - fb - 0.12", "sq_": "hw - sx - 0.03", "np_": "clamp(round((sy - sq_ - 1) / ((hw - sx) * 2)), 1, 6)", "ph_": "(sy - sq_ - 1) / np_", "ew": "max(0.05, hw - sx - 0.34)",
     "xi": "sx - 0.04", "yi": "sy - 0.03", "rs": "clamp(0.13 * aa, 0.1, 0.5)", "xs": "xi - rs * 1.5", "ys": "yi - rs * 1.5", "rp": "clamp(w * 0.016, 0.06, 0.12)", "bh_": "clamp(hi * 0.055, 0.22, 0.6)", "yb_": "spring - vb - 0.14 - bh_", "dh": "min(yb_ - br - 0.24, dw * 1.75)", "dl": "dh - 0.075",
     "st_": f"{lev('tiers')}", "sa_": f"max(0.05, {I.reach(lev('tiers'))} - 0.014)", "sd_": "(dv - 0.05 - 1.0 * cell0) * 0.5", **tier_lets()},
    cut=dict(w="w", h="hi"), clear=dict(front=2, back="depth"), over=0.7, loose=True, moving=[HUNG("dw / 2 - 0.04", "zb - 0.105")], anchors=[anchor("niche", "stand", [0, 0, "zw - depth * 0.45"], 180)], facts=[fact("clear", "Vão da porta", "Door opening", "dw - 0.1", "m"), fact("height", "Altura do pórtico", "Height of the portal", "hh", "m")])


def only_used(p):
    """A part without the names of its own that nothing in it asks for: each of them would be worked out again for every copy."""
    if "let" not in p:
        return p
    words = lambda o: set(re.findall(r"[A-Za-z_][A-Za-z0-9_]*", json.dumps(o)))
    asked = set().union(*(words(v) for k, v in p.items() if k not in ("let", "material", "shape", "hide", "levels")))
    keep = []
    for l in reversed(p["let"]):
        if l["id"] in asked:
            keep.append(l)
            asked |= words(l["is"])
    return {**p, "let": keep[::-1]}


iwan["parts"] = [only_used(p_) for p_ in iwan["parts"]]

# ------------------------------------------------------------------ the great door, from Marrakesh and from two English churches: studs in full rows, hinges that branch into scrolls, bands of iron; a small door in the large one
G = Head("a", "w - 0.07 - 2 * fw_", ("horseshoe", "pointed", "round", "segmental"), n=15, limits=dict(horseshoe=(1.25, 1.52, 1.75), pointed=(1.1, 1.5, 2.2)))


def stilted(d, every=1):
    """The right half of the arch as the leaf and the wall behind it know it: a horseshoe does not draw in there, it goes straight down from its widest."""
    return [[f"(ay{k} <= ao + 0.001 ? aa + {d} : {x})", y] for k, (x, y) in zip(range(0, G.n + 1, every), G.right(d, every))]


LEAF_ = 0.018  # how far the leaves reach behind the stone
leaf_top = lambda x: f"({G.top(f'({x}) * aa / (aa + {LEAF_})')} + {LEAF_})"  # above the springing
leaf_half = lambda every=1: [["0.004", "0.02 - spring"], [f"aa + {LEAF_}", "0.02 - spring"]] + stilted(LEAF_, every)[:-1] + [["0.004", f"ar + {LEAF_} * av15 * 0.98"]]
flip = lambda pts: [[f"-({x})", y] for x, y in pts][::-1]
IN_WICKET = lambda x, y, more="0": f"(has && {x} < 0 && abs({x} - wx) < ww / 2 + {more} && {y} > wy - {more} && {y} < wy + wh + {more})"


def nail_(x, y, n, let, when=None, m="iron", mv="leaf"):
    """A large nail: its head a low dome with eight soft facets; from farther off a small pyramid."""
    ring = lambda f, g: [f"nr_ * {f}", f"nr_ * {f}", f"nr_ * {f}", g]
    return [skin([[0, 0, 0], [0, 0, "nr_ * 0.42"], [0, 0, "nr_ * 0.74"]], [ring(1, 0.10), ring(0.8, 0.13), ring(0.12, 0.0)], [x, y, "zb"], m, NEAR, steps=1, folds=8, around=16, hide="bottom top", let=let, when=when, count=n, moves=mv),
            skin([[0, 0, 0], [0, 0, "nr_ * 0.7"]], [["nr_", "nr_"], ["nr_ * 0.2", "nr_ * 0.2"]], [x, y, "zb"], m, [1, 1], steps=1, around=4, hide="bottom top", let=let, when=when, count=n, moves=mv)]


def lobed(few=False, off=None, big_=1.0):
    """The outline cut in the plaster round the arch, as at Marrakesh: round lobes with a small tongue between two of them. The right half, from its foot to the crown."""
    out = [["jb_", "-spring"], ["jb_", f"{G.at(0, off or 'dl_')[1]} - 0.9 * lp_"]]
    for k in range(1 if not few else 1, G.n + 1, 2 if few else 1):
        px, py = G.at(k, off or "dl_")
        ux, uy = ("0", "1") if k == G.n else (f"au{k}", f"av{k}")
        big = k % 2 == 1
        if few:
            shape = [(-0.85, -0.5), (-0.5, 0.7), (0.5, 0.7), (0.85, -0.5)]
        elif big:
            shape = [(-0.60, -0.55), (-0.66, 0.1)] + [(-0.66 * math.cos(math.pi * j / 8), 0.1 + 0.70 * math.sin(math.pi * j / 8)) for j in range(1, 8)] + [(0.66, 0.1), (0.60, -0.55)]
        else:
            shape = [(-0.10, -0.55), (-0.11, -0.2), (0, -0.04), (0.11, -0.2), (0.10, -0.55)]
        if k == G.n:
            shape = [(1.16 * x_, 1.16 * y_ if y_ > 0 else y_) for x_, y_ in shape]
            shape = [q for q in shape if q[0] <= 0.001] + ([(0, 0.8)] if few else [(0, 0.97)])
        shape = [(x_ * big_ if big else x_, y_ * big_) for x_, y_ in shape]
        out += [["0" if k == G.n and abs(s) < 0.001 else f"{px} - {num(s)} * lp_ * {uy} + {num(r)} * lp_ * {ux}", f"{py} + {num(s)} * lp_ * {ux} + {num(r)} * lp_ * {uy}"] for s, r in shape]
    return out


def alfiz(right, lv):
    """The raised field of plaster with that outline cut out of it."""
    return prism(0.09, [["pw_", "-spring"], ["pw_", "pt_"], ["-pw_", "pt_"], ["-pw_", "-spring"]] + [[f"-({x})", y] for x, y in right[:-1]] + right[::-1], [0, "spring", "zf_ + 0.032"], "trim", lv, when="frame == 0", round=0.006)


def spandrel():
    """The field of plaster carved all over with leafwork; a smooth margin is left along the lobes and round the edge."""
    out = []
    for lv in (NEAR, [1, 1]):
        right = lobed(lv != NEAR, "dl_ + 0.10 * lp_", 1.12)
        out.append(prism(0.012, [["pw_ - 0.09", "-spring + 0.45"], ["pw_ - 0.09", "pt_ - 0.09"], ["0.09 - pw_", "pt_ - 0.09"], ["0.09 - pw_", "-spring + 0.45"], ["-jb_ - 0.04", "-spring + 0.45"], ["-jb_ - 0.04", right[1][1]]] + [[f"-({x})", y] for x, y in right[2:-1]] + right[:1:-1] + [["jb_ + 0.04", right[1][1]], ["jb_ + 0.04", "-spring + 0.45"]], [0, "spring", "zf_ + 0.0785"], "trim", lv, when="frame == 0", picture="carved_arabesque", hide="back"))
    return out


def voussoirs(lv):
    """Stones of even width with a key at the crown, their joints on the arch's own lines."""
    out, z, deep = [], "zs + (fd + 0.05) / 2", "fd + 0.05"
    def lean(q, r, s=0.0045):
        l = f"sqrt(pow(abs(({r[0]}) - ({q[0]})), 2) + pow(abs(({r[1]}) - ({q[1]})), 2) + 0.000001)"
        return [f"{q[0]} + {s} * (({r[0]}) - ({q[0]})) / {l}", f"{q[1]} + {s} * (({r[1]}) - ({q[1]})) / {l}"]
    for k in range(0, G.n - 1, 2):
        inner, outer = [G.at(j, -0.004) for j in (k, k + 1, k + 2)], [G.at(j, "sw") for j in (k, k + 1, k + 2)]
        inner, outer = [lean(inner[0], inner[1]), inner[1], lean(inner[2], inner[1])], [lean(outer[0], outer[1]), outer[1], lean(outer[2], outer[1])]
        out.append(prism(deep, outer + inner[::-1], [0, "spring", z], "aged", lv, count=2, turn=[0, "i * 180", 0], round=0.007))
    n = G.n
    a0, b0 = lean(G.at(n - 1, -0.004), G.at(n, -0.004)), lean(G.at(n - 1, "sw + 0.05"), G.at(n, "sw + 0.05"))
    return out + [prism("fd + 0.075", [b0, G.at(n, "sw + 0.05"), [f"-({b0[0]})", b0[1]], [f"-({a0[0]})", a0[1]], G.at(n, -0.004), a0], [0, "spring", "zs + (fd + 0.075) / 2"], "aged", lv, round=0.007)]


moulding = [["-0.5 * os_", "-0.5 * sd_ - 0.004"], ["0.5 * os_ + 0.003", "-0.5 * sd_ - 0.004"], ["0.5 * os_ + 0.003", "0.5 * sd_"], ["0.36 * os_", "0.5 * sd_"], ["0.29 * os_", "0.5 * sd_ - 0.13 * os_"], ["0.15 * os_", "0.5 * sd_ - 0.21 * os_"], ["0.0", "0.5 * sd_ - 0.15 * os_"]] + [[f"-0.25 * os_ + 0.2 * os_ * {num(math.cos(math.radians(v)))}", f"0.5 * sd_ - 0.08 * os_ + 0.2 * os_ * {num(math.sin(math.radians(v)))}"] for v in (20, 60, 100, 140, 180, 225)] + [["-0.5 * os_", "0.5 * sd_ - 0.36 * os_"]]

# a hinge that branches: every stem is a flat bar that thins out, drawn in shares of the scroll's radius about its middle; +a: towards the lock, +b: away from the strap
SCROLL = [(1.0 * (1 - 0.60 * ((v + 100) / 440) ** 1.35) * math.cos(math.radians(v)), 1.02 + 1.0 * (1 - 0.60 * ((v + 100) / 440) ** 1.35) * math.sin(math.radians(v))) for v in range(-100, 341, 20)]
hook = lambda x, y, way, r, turn, start=0.0, n=11: [(x + r * ((1 - 0.55 * k / n) * math.cos(math.radians(start + turn * k / n)) - math.cos(math.radians(start))) * 1.0, y + r * way * ((1 - 0.55 * k / n) * math.sin(math.radians(start + turn * k / n)) - math.sin(math.radians(start)))) for k in range(n + 1)]
HINGE = dict(l_="floor(i / (2 * nh_))", h_="floor((i % (2 * nh_)) / 2)", v_="i % 2 == 0 ? 1 : -1", yh="yh0 + h_ * yhp", rh="yh <= spring + ao ? aa : " + G.reach("yh - spring"), lh="rh - 0.09", sr="min(0.315 * lh, 0.30 * yhp, 0.36 * yh0 + 0.1)", way_="l_ == 0 ? 1 : -1", x0_="l_ == 0 ? 0.03 - rh : rh - 0.03", bw_="clamp(sr * 0.078, 0.011, 0.03)")


def stem(pts, thick=1.0, lv=NEAR, tip=0.45):
    m = len(pts) - 1
    return skin([[f"way_ * (0.52 * lh + sr * {num(a)})", f"v_ * sr * {num(b)}", 0] for a, b in pts], [[f"bw_ * {num(thick * (1 - (1 - tip) * k / m))}", f"bw_ * {num(0.75 * thick * (1 - 0.35 * k / m))}", 0.004] for k in range(m + 1)], ["x0_", "yh", "zb"], "iron", lv, steps=1, around=6, square=0.4, let=HINGE, count="4 * nh_", moves="leaf")


def leaf_(a, b, way, r, folds=3):
    """The end of a stem, hammered out into a leaf of three lobes. way: where it points, in degrees."""
    return skin([[0, 0, 0.001], [0, 0, "bw_ * 0.6"], [0, 0, "bw_ * 0.95"]], [[f"sr * {r}", f"sr * {r}", f"sr * {r}", 0.52], [f"sr * {num(r * 0.8)}", f"sr * {num(r * 0.8)}", f"sr * {num(r * 0.8)}", 0.5], [f"sr * {num(r * 0.2)}", f"sr * {num(r * 0.2)}", f"sr * {num(r * 0.2)}", 0.0]], [f"x0_ + way_ * (0.52 * lh + sr * {num(a)})", f"yh + v_ * sr * {num(b)}", "zb"], "iron", NEAR, steps=1, folds=folds, around=15, hide="bottom top", let=HINGE, count="4 * nh_", moves="leaf", turn=[0, 0, f"atan2(v_ * {num(math.sin(math.radians(way)))}, way_ * {num(math.cos(math.radians(way)))})"])


def smooth_(p, k=3):
    """A curve through these points."""
    out = []
    for a in range(len(p) - 1):
        q = [p[max(a - 1, 0)], p[a], p[a + 1], p[min(a + 2, len(p) - 1)]]
        for j in range(k):
            u = j / k
            out.append(tuple(0.5 * (2 * q[1][c] + (q[2][c] - q[0][c]) * u + (2 * q[0][c] - 5 * q[1][c] + 4 * q[2][c] - q[3][c]) * u * u + (3 * q[1][c] - q[0][c] - 3 * q[2][c] + q[3][c]) * u ** 3) for c in (0, 1)))
    return out + [p[-1]]


def scrolls():
    inner = [(0.10, 2.0), (0.34, 1.72), (0.38, 1.42), (0.22, 1.2), (0.02, 1.24), (-0.06, 1.42)]
    inner = smooth_(inner)
    out = [stem(SCROLL, 1.15), stem(SCROLL[::2] + SCROLL[-1:] if len(SCROLL) % 2 == 0 else SCROLL[::2], 1.15, [1, 1]), stem(inner, 0.8), leaf_(SCROLL[-1][0] + 0.02, SCROLL[-1][1] + 0.12, 80, 0.21), leaf_(-0.10, 1.54, 110, 0.19)]
    for (x, y), way, r, start, turn, w_, end in (((0.80, 1.66), 1, 0.24, 180, -250, 0.7, 30), ((-0.42, 1.90), 1, 0.24, 270, 250, 0.7, 200), ((0.97, 0.66), 1, 0.20, 90, -230, 0.65, -20), ((1.35, 0.0), 1, 0.30, 270, 260, 0.8, 160), ((-1.15, 0.0), 1, 0.26, 270, -250, 0.7, 20)):
        q = hook(x, y, way, r, turn, start)
        out += [stem(q, w_), leaf_(*q[-1], end, 0.16)]
    return out


def knocker(x, y, n, mv, size=1.0, **k):
    """A round plate with a toothed rim, a boss, and a long ring that hangs from it."""
    s = num(size)
    loop = [(0.0, -0.02), (0.018, -0.05), (0.022, -0.13), (0.052, -0.17), (0.075, -0.225), (0.062, -0.285), (0.0, -0.315), (-0.062, -0.285), (-0.075, -0.225), (-0.052, -0.17), (-0.022, -0.13), (-0.018, -0.05), (0.0, -0.02)]
    return [prism(0.008, [[f"{s} * {num((0.082 if j % 2 else 0.066) * math.cos(2 * math.pi * j / 44))}", f"{s} * {num((0.082 if j % 2 else 0.066) * math.sin(2 * math.pi * j / 44))}"] for j in range(44)], [x, y, "zb + 0.005"], "iron", NEAR, count=n, moves=mv, **k),
            skin([[0, 0, 0], [0, 0, 0.012], [0, 0, 0.024], [0, 0, 0.045]], [[0.058 * size, 0.058 * size], [0.046 * size, 0.046 * size], [0.02 * size, 0.02 * size], [0.012 * size, 0.012 * size]], [x, y, "zb + 0.008"], "iron", NEAR, steps=1, around=16, hide="bottom", count=n, moves=mv, **k),
            part("tube", "iron", NEAR, [x, y, "zb + 0.036"], radius=0.0095 * size, path=[[f"{s} * {a}", f"{s} * {b}", num(-0.012 * min(1, abs(b) / 0.2))] for a, b in loop], count=n, moves=mv, **k), box(0.13 * size, 0.27 * size, 0.012, [x, f"{y} - {num(0.29 * size)}", "zb + 0.02"], "iron", [1, 1], count=n, moves=mv, **k)]


GRID = dict(l_="floor(i / (rows_ * (cols_ + 1)))", q_="i % (rows_ * (cols_ + 1))", c_="q_ % (cols_ + 1)", r_="floor(q_ / (cols_ + 1))", x_="(l_ == 0 ? -1 : 1) * (0.058 + c_ * cp_)", y_="ry0 + r_ * rp_", tp_=leaf_top("abs(x_)"))
MEET = dict(l_="floor(i / (rows_ * sm_ + 4))", k_="i % (rows_ * sm_ + 4)", x_="l_ == 0 ? -0.058 : 0.058", y_="ry0 + k_ * rp_ / sm_")
BAND = dict(l_="floor(i / rows_)", r_="i % rows_", y_="ry0 + r_ * rp_", rx="y_ <= spring + ao ? aa : " + G.reach("y_ - spring"), cutw="has && l_ == 0 && y_ > wy - 0.06 && y_ < wy + wh + 0.06 ? 1 : 0", e0="0.106", e1="cutw ? bw + 0.003 : rx - 0.012")
monumental = recipe("door_monumental", "Monumental door", M + "openings of 1.80 to 5 m by 2.80 to 8 m, leaves of 7 to 12 cm of boards on a frame, nails with heads of 5 to 12 cm in rows every 35 to 60 cm, iron bands of 6 to 10 cm, a small door of 65 to 90 cm by 1.60 to 1.90 m",
    ["2 * ew_", "eh_", "wall + 0.34"],
    [W(2.4, 1.6, 6), H(3.9, 2.6, 9), WALL(0.45), G.choice("horseshoe"), G.height(0.5), choice("frame", "Moldura", "Surround", "lobed_", ("lobed_", "Recorte de lóbulos no reboco", "Lobed outline in plaster"), ("mouldings", "Arquivoltas de pedra", "Stepped stone mouldings"), ("stones", "Aduelas", "Dressed stones")),
     choice("iron_", "Ferragens das folhas", "Iron on the leaves", "nails", ("nails", "Cravos em fiadas e ferrolho", "Nails in rows, a bolt"), ("scrolls", "Dobradiças de volutas", "Hinges with scrolls"), ("bands", "Cintas cravejadas e argolas", "Studded bands, ring knockers")), switch("door", "Porta pequena na folha", "Small door in the leaf", False, "iron_ != 1"),
     TIMBER("walnut_warm"), stuff("iron", "Ferragens", "Ironwork", "iron_forged", "metal paint"), stuff("trim", "Reboco da moldura", "Plaster of the surround", "stucco_warm", "wall stone masonry plaster earth rock paint", "frame == 0"), choice("hue", "Pedra da moldura", "Stone of the surround", "sandstone", ("limestone", "Calcário", "Limestone"), ("sandstone", "Arenito", "Sandstone"), ("grey", "Calcário cinza", "Grey limestone"), ("red", "Arenito vermelho", "Red sandstone"), when="frame > 0"), FACE(when="frame > 0"), INNER()],
    [# the wall: before the leaves it follows the arch, behind them it is wider, so that they shut against it
     when_("frame == 0", [G.wall("w", "topd", "fd", "spring", "trim", NEAR, z="zfm"), G.wall("w", "topd", "fd", "spring", "trim", [1, 1], every=3, z="zfm"), G.wall("w", "topd", "fd", "spring", "trim", FAR, every=5, z="zfm"), box(0.037, "spring", "fd", [f"{side} * (aa + 0.0175)", 0, "zfm"], "trim", ALL, count=2, hide="top bottom back", joined=True)]),
     when_("frame > 0", [G.wall("w", "topd", "fd", "spring", "face", NEAR, z="zfm", d="fw_"), G.wall("w", "topd", "fd", "spring", "face", [1, 1], every=3, z="zfm", d="fw_"), G.wall("w", "topd", "fd", "spring", "face", FAR, every=5, z="zfm", d="fw_"), box("0.037", "spring", "fd", [f"{side} * (aa + fw_ + 0.0175)", 0, "zfm"], "face", ALL, count=2, hide="top bottom back", joined=True)]),
     *[prism("bd_", [["w / 2 + 0.002", 0], ["w / 2 + 0.002", "hi - spring"], [0, "hi - spring"]] + stilted(0.035, e)[::-1], [0, "spring", "zs - bd_ / 2"], "inner", lv, count=2, turn=[0, "i * 180", 0], joined=True) for lv, e in ((NEAR, 1), ([1, 1], 3), (FAR, 5))], box("fw_ + 0.002", "spring", "bd_", [f"{side} * (aa + 0.035 + fw_ / 2)", 0, "zs - bd_ / 2"], "inner", ALL, count=2, when="fw_ > 0", hide="top bottom", joined=True),
     # where a horseshoe draws in: a corbel in two steps
     *[prism("fd + 0.012", [["aa + 0.03", 0.002], ["ax0", 0.002], ["ax0", "-0.05 * aa"], ["ax0 + 0.10 * dg_", "-0.09 * aa"], ["ax0 + 0.34 * dg_", "-0.15 * aa"], ["ax0 + 0.52 * dg_", "-0.20 * aa"], ["ax0 + 0.58 * dg_", "-0.24 * aa"], ["ax0 + 0.46 * dg_", "-0.24 * aa"], ["ax0 + 0.46 * dg_", "-0.41 * aa"], ["aa", "-0.41 * aa"], ["aa + 0.03", "-0.41 * aa"]], [0, "spring", "zfm"], m_, ALL, count=2, turn=[0, "i * 180", 0], when=f"form == 0 && {c}") for m_, c in (("trim", "frame == 0"), ("stone", "frame > 0"))],
     # the plaster: a flat field round the arch, and the raised one with the lobes cut out of it
     when_("frame == 0", [*[prism(0.016, [["pw_ - 0.03", "-spring"], ["pw_ - 0.03", "pt_ - 0.03"], ["0.03 - pw_", "pt_ - 0.03"], ["0.03 - pw_", "-spring"], ["-aa", "-spring"], ["-aa", "-0.41 * aa"]] + G.line(0, 0, e)[::-1] + [["aa", "-0.41 * aa"], ["aa", "-spring"]], [0, "spring", "zf_ + 0.006"], "trim", lv) for lv, e in ((NEAR, 1), ([1, 1], 3), (FAR, 5))]]), spandrel(), alfiz(lobed(), NEAR), alfiz(lobed(True), MID[1:] * 2), alfiz([["jb_", "-spring"], ["jb_", 0]] + [[x, y] for x, y in G.right("dl_ + 0.2 * lp_", 5)], FAR),
     # three orders of stone, each a roll and a hollow, on plinths; a hood over them that ends in two bosses
     when_("frame == 1", [*[G.sweep(moulding, "spring", "stone", NEAR, f"({j} + 0.5) * os_", "spring - 0.3", z=f"zs + {j + 0.5} * sd_") for j in range(3)], *[G.band(f"{j} * os_", f"({j} + 1) * os_", "sd_ + 0.004", "spring", f"zs + ({j} + 0.5) * sd_", "stone", [1, 1], "spring - 0.002", 3) for j in range(3)], G.band("0", "3 * os_", "fd - 0.05", "spring", "zfm - 0.02", "stone", FAR, "spring - 0.002", 5),
         box("os_ + 0.022", 0.34, "sd_ + 0.03", [f"{side} * (aa + (floor(i / 2) + 0.5) * os_ + 0.006)", 0, "zs + (floor(i / 2) + 0.5) * sd_ + 0.012"], "stone", MID, count=6, round=0.012, hide="bottom back"), G.sweep([[-0.045, -0.02], [0.05, -0.02], [0.056, 0.03], [0.03, 0.072], [0.0, 0.085], [-0.022, 0.066], [-0.03, 0.028]], "spring", "stone", NEAR, "fw_ + 0.045", 0.04, z="zf_"), G.sweep([[-0.045, -0.02], [0.054, -0.02], [0.02, 0.085], [-0.026, 0.06]], "spring", "stone", [1, 1], "fw_ + 0.045", 0.04, 3, z="zf_"),
         skin([[0, 0.03, 0], [0, -0.02, 0.012], [0, -0.085, 0.01], [0, -0.14, -0.01], [0, -0.165, -0.02]], [[0.05, 0.05, 0.05, 0.0], [0.085, 0.078, 0.06, 0.22], [0.09, 0.084, 0.06, 0.26], [0.055, 0.05, 0.04, 0.2], [0.012, 0.012, 0.012, 0.0]], [f"{side} * (ax0 + fw_ + 0.05)", "spring - 0.03", "zf_ + 0.02"], "stone", MID, folds=7, around=20, steps=2, count=2)]),
     # dressed stones round the arch and up the jambs, mortar between them
     when_("frame == 2", [voussoirs(NEAR), G.band(0, "sw - 0.012", "fd + 0.036", "spring", "zs + (fd + 0.036) / 2", "mortar_rough", NEAR, "0", 1), G.band(-0.004, "sw", "fd + 0.05", "spring", "zs + (fd + 0.05) / 2", "aged", [1, 1], "0", 3), G.band(-0.004, "sw", "fd + 0.05", "spring", "zs + (fd + 0.05) / 2", "aged", FAR, "0", 5),
         box("sw * (r_ % 2 == 0 ? 0.74 : 1.12) + 0.004", "spring / nq - 0.009", "fd + 0.05", [f"{side} * (jx_ + (sw * (r_ % 2 == 0 ? 0.74 : 1.12) - 0.004) / 2)", "spring * r_ / nq + 0.0045", "zs + (fd + 0.05) / 2"], "aged", MID, let=dict(r_="floor(i / 2)", jx_="form == 0 && spring * (r_ + 0.6) / nq < spring - 0.41 * aa ? aa : form == 0 ? aa : ax0"), count="2 * nq", round=0.007), box("sw * 0.7", "spring", "fd + 0.036", [f"{side} * (aa + sw * 0.35)", 0, "zs + (fd + 0.036) / 2"], "mortar_rough", NEAR, count=2, hide="bottom top"), box("sw * 0.93", "spring", "fd + 0.05", [f"{side} * (aa + sw * 0.465)", 0, "zs + (fd + 0.05) / 2"], "aged", FAR, count=2, hide="bottom top")]),
     box("2 * (aa + fw_) + (frame == 0 ? 0.3 : 0.1)", 0.05, "wall + 0.2", [0, -0.012, 0.12], "worn_grey", MID, round=0.014, hide="bottom"),
     # the leaves: a close layer of planks behind, boards before it; those over the small door stop above it
     prism(0.032, leaf_half(), [0, "spring", "zl - 0.022"], "leaf", MID, moves="leaf", count=2, when="i == 1 || !has", turn=[0, "i == 0 ? 180 : 0", 0], grain="y"), prism(0.032, flip(leaf_half()), [0, "spring", "zl - 0.022"], "leaf", MID, holes=[[["wx - ww / 2", "wy - spring"], ["wx + ww / 2", "wy - spring"], ["wx + ww / 2", "wy + wh - spring"], ["wx - ww / 2", "wy + wh - spring"]]], when="has", moves="leaf", grain="y"), prism(0.078, leaf_half(5), [0, "spring", "zl"], "leaf", FAR, moves="leaf", count=2, turn=[0, "i == 0 ? 180 : 0", 0], grain="y"),
     prism("0.045 * (0.95 + 0.10 * rand(i * 3 + 1))", [["xl_", "ft_"], ["xr_", "ft_"], ["xr_", "spring + tr_"], ["xm_", "spring + tm_"], ["xl_", "spring + tl_"]], [0, 0, "zl + 0.016"], "leaf", MID, moves="leaf", grain="y", round=0.007, count="2 * nb",
           let=dict(l_="floor(i / nb)", b_="i % nb", u0="0.003 + bw * b_ + 0.0035", u1="0.003 + bw * (b_ + 1) - 0.0035", xl_="l_ == 0 ? -u1 : u0", xr_="l_ == 0 ? -u0 : u1", xm_="(xl_ + xr_) / 2", tl_=leaf_top("abs(xl_)"), tr_=leaf_top("abs(xr_)"), tm_=leaf_top("abs(xm_)"), ft_="has && l_ == 0 && b_ >= 1 && b_ < 1 + wn ? wy + wh + 0.004 : 0.02")),
     when_("has", [box("bw - 0.007", "wh - 0.008", 0.045, ["-(0.003 + bw * (i + 1.5))", "wy + 0.004", "zl + 0.016"], "leaf", MID, count="wn", grain="y", round=0.007, moves="wicket"), box("ww - 0.01", "wh - 0.01", 0.032, ["wx", "wy + 0.005", "zl - 0.022"], "leaf", MID, grain="y", moves="wicket"), box("ww", "wy - 0.024", 0.045, ["wx", 0.02, "zl + 0.016"], "leaf", MID, grain="x", round=0.007, moves="leaf"),
         box("ww - 0.15", 0.12, 0.035, ["wx", "wy + 0.14 + i * (wh - 0.4)", "zl - 0.054"], "leaf", NEAR, count=2, round=0.008, grain="x", moves="wicket"), box(0.05, 0.11, 0.012, ["wx - ww / 2 + 0.045", "wy + 0.2 + i * (wh - 0.5)", "zb + 0.004"], "iron", NEAR, count=2, round=0.004, moves="wicket")]),
     # where they meet, a strip behind, on the leaf that opens first; round the small door a frame that laps over the back of the leaf
     box(0.07, "spring + tk_ - 0.024", 0.026, [0.0, 0.024, "zl - 0.0505"], "leaf", MID, let=dict(tk_=leaf_top("0.036")), count=2, when="i == 1", moves="leaf", grain="y"), prism(0.022, [["wx - ww / 2 - 0.022", "wy - 0.022"], ["wx + ww / 2 + 0.022", "wy - 0.022"], ["wx + ww / 2 + 0.022", "wy + wh + 0.022"], ["wx - ww / 2 - 0.022", "wy + wh + 0.022"]], [0, 0, "zl - 0.049"], "leaf", MID, holes=[[["wx - ww / 2 + 0.07", "wy + 0.07"], ["wx + ww / 2 - 0.07", "wy + 0.07"], ["wx + ww / 2 - 0.07", "wy + wh - 0.07"], ["wx - ww / 2 + 0.07", "wy + wh - 0.07"]]], when="has", moves="wicket", grain="y"),
     # behind: ledges, and a brace on each leaf
     box("aa - 0.16", "clamp(aa * 0.13, 0.12, 0.22)", 0.04, ["(l_ == 0 ? -1 : 1) * (aa + 0.06) / 2", "r_ == 0 ? 0.16 : r_ == 1 ? spring * 0.52 : max(spring - 0.22, wy + wh + 0.05)", "zl - 0.057"], "leaf", MID, let=dict(l_="floor(i / 3)", r_="i % 3"), count=6, when="!has || l_ == 1 || r_ == 2", round=0.008, grain="x", moves="leaf"), box("sqrt(pow(aa - 0.3, 2) + pow(spring * 0.36, 2))", 0.12, 0.036, ["(i == 0 ? -1 : 1) * (aa + 0.02) / 2", "0.16 + spring * 0.18 + 0.04", "zl - 0.056"], "leaf", NEAR, count=2, when="!has || i == 1", grain="x", moves="leaf", turn=[0, 0, "(i == 0 ? 1 : -1) * atan2(spring * 0.36, aa - 0.3)"]),
     # nails: full rows across both leaves, and two close columns where they meet
     when_("iron_ != 1", [nail_("x_", "y_", "2 * rows_ * (cols_ + 1)", GRID, f"y_ < spring + tp_ - 1.7 * nr_ && !{IN_WICKET('x_', 'y_', 'nr_')}"), nail_("x_", "y_", "2 * rows_ * (cols_ + 1)", GRID, f"{IN_WICKET('x_', 'y_', '(-1.1 * nr_)')}", mv="wicket"), nail_("x_", "y_", "2 * (rows_ * sm_ + 4)", MEET, "k_ % sm_ > 0 && y_ < spring + ar - 2.4 * nr_ && !(iron_ == 0 && !has && k_ == kb_)")]),
     # a bolt that slides across, the shoes the leaves turn on
     when_("iron_ == 0 && !has", [box("0.62 * aa", 0.05, 0.006, ["-0.31 * aa - 0.03", "yb_ - 0.025", "zb + 0.003"], "iron", NEAR, moves="leaf", hide="back"), box(0.1, 0.05, 0.006, [0.066, "yb_ - 0.025", "zb + 0.003"], "iron", NEAR, count=2, when="i == 1", moves="leaf", hide="back"), part("tube", "iron", MID, [0, "yb_", "zb + 0.026"], radius=0.0125, path=[["-0.6 * aa", 0, 0], [0.105, 0, 0]], moves="bolt"),
         part("tube", "iron", NEAR, ["(i == 0 ? -0.56 : i == 1 ? -0.3 : 0) * aa - (i == 2 ? 0.05 : 0)", "yb_", "zb"], radius=0.007, path=[[0, 0.026, 0], [0, 0.024, 0.03], [0, 0.012, 0.045], [0, -0.012, 0.045], [0, -0.024, 0.03], [0, -0.026, 0]], count=3, moves="leaf"), part("tube", "iron", NEAR, [0.068, "yb_", "zb"], radius=0.007, path=[[0, 0.026, 0], [0, 0.024, 0.03], [0, 0.012, 0.045], [0, -0.012, 0.045], [0, -0.024, 0.03], [0, -0.026, 0]], count=2, when="i == 1", moves="leaf"),
         skin([[0, 0.014, 0], [0, -0.03, 0.006], [0, -0.13, 0.008], [0, -0.17, 0.006], [0, -0.2, 0.004]], [[0.013, 0.008], [0.011, 0.005], [0.011, 0.005], [0.024, 0.006], [0.004, 0.004]], ["-0.42 * aa", "yb_", "zb + 0.032"], "iron", NEAR, steps=1, around=8, moves="bolt")]),
     when_("iron_ == 0", [prism(0.009, [[0.0, 0.0]] + [[f"{num(-(0.17 + 0.05 * abs(math.sin(math.radians(v) * 5))) * math.cos(math.radians(v)))} * sf_", f"{num((0.17 + 0.05 * abs(math.sin(math.radians(v) * 5))) * math.sin(math.radians(v)))} * sf_"] for v in range(90, -1, -6)], ["aa - 0.004", 0.035, "zb + 0.004"], "iron", MID, count=2, when="i == 1", moves="leaf"), prism(0.009, [[0.0, 0.0]] + [[f"{num((0.17 + 0.05 * abs(math.sin(math.radians(v) * 5))) * math.cos(math.radians(v)))} * sf_", f"{num((0.17 + 0.05 * abs(math.sin(math.radians(v) * 5))) * math.sin(math.radians(v)))} * sf_"] for v in range(0, 91, 6)], ["0.004 - aa", 0.035, "zb + 0.004"], "iron", MID, moves="leaf"),
         *[part("tube", "iron", NEAR, [f"{side} * (aa - 0.004)", 0.035, "zb + 0.009"], radius=0.006, path=[[f"-{side} * {num(r * math.cos(math.radians(v)))} * sf_", f"{num(r * math.sin(math.radians(v)))} * sf_", 0] for v in range(2, 91, 11)], count=2, moves="leaf") for r in (0.06, 0.115)]]),
     # bands of iron, their ring knockers
     when_("iron_ == 2", [box("e1 - e0", "2.9 * nr_", 0.006, ["(l_ == 0 ? -1 : 1) * (e0 + e1) / 2", "y_ - 1.45 * nr_", "zb - 0.001"], "iron", ALL, let=BAND, when="e1 - e0 > 0.05", count="2 * rows_", moves="leaf", hide="back"), box("max(0.01, rx - 0.012 - e2)", "2.9 * nr_", 0.006, ["-(rx - 0.012 + e2) / 2", "y_ - 1.45 * nr_", "zb - 0.001"], "iron", ALL, let={**BAND, "e2": "0.007 + bw * (1 + wn)"}, when="cutw && rx - e2 > 0.05", count="rows_", moves="leaf", hide="back"), box("ww - 0.012", "2.9 * nr_", 0.006, ["wx", "y_ - 1.45 * nr_", "zb - 0.001"], "iron", ALL, let=BAND, when="cutw && l_ == 0 && y_ > wy + 0.06 && y_ < wy + wh - 0.06", count="rows_", moves="wicket", hide="back"),
         prism(0.007, [["-0.046", "0.03 - spring"], ["0.046", "0.03 - spring"], ["0.046", leaf_top("0.104") + " - 0.03"], ["-0.046", leaf_top("0.104") + " - 0.03"]], [f"{side} * 0.058", "spring", "zb"], "iron", ALL, count=2, moves="leaf"), knocker("i == 0 ? -kx_ : kx_", "yk_", 2, "leaf", 1.15, when="i == 1 || !has"), knocker("wx + ww * 0.28", "yk_", 1, "wicket", 1.0, when="has")]),
     when_("iron_ == 1", [strap("x0_", "yh", "zb", "lh", "way_", "2 * nh_", tall=0.075, lv=ALL, let={**HINGE, "l_": "floor(i / nh_)", "h_": "i % nh_"}, moves="leaf"), stud(0.014, "x0_ + way_ * lh * (0.06 + 0.24 * k_)", "yh", "zb + 0.008", "iron", "8 * nh_", let={"k_": "i % 4", **HINGE, "l_": "floor(i / (4 * nh_))", "h_": "floor((i % (4 * nh_)) / 4)"}, moves="leaf"), cyl(0.02, 0.12, ["x0_ - way_ * 0.03", "yh - 0.06", "zb + 0.004"], "iron", NEAR, count="2 * nh_", let={**HINGE, "l_": "floor(i / nh_)", "h_": "i % nh_"}, moves="leaf"),
         scrolls(), knocker("i == 0 ? -0.11 : 0.11", "yk_", 2, "leaf", 0.8, when="i == 1")])],
    {"os_": "frame == 1 ? clamp(w * 0.055, 0.08, 0.2) : 0", "fw_": "3 * os_", **G.let, "topd": "ar + (0.035 + fw_) * av15", "hi": "max(h, topd + 1.95)", "spring": "hi - topd", "zl": "-wall / 2 + 0.09", "zb": "zl + 0.0385", "zs": "zl + 0.056", "zf_": "max(wall / 2, zs + 0.07)", "fd": "zf_ - zs", "zfm": "(zf_ + zs) / 2", "bd_": "zs + wall / 2", "sd_": "fd / 3", "dg_": "aa - ax0", "sw": "clamp(w * 0.13, 0.2, 0.5)", "nq": "max(3, round(spring / 0.4))",
     "dl_": "clamp(0.34 * aa, 0.2, 0.9)", "lp_": "sqrt(pow(abs(ax7 + dl_ * au7 - ax8 - dl_ * au8), 2) + pow(abs(ay7 + dl_ * av7 - ay8 - dl_ * av8), 2))", "jb_": "aa + 0.36 * dl_", "pw_": "aa + dl_ + 1.6 * lp_", "pt_": "ar + dl_ + 1.5 * lp_", "ew_": "frame == 0 ? pw_ : frame == 1 ? w / 2 + 0.12 : aa + 1.12 * sw", "eh_": "spring + (frame == 0 ? pt_ : frame == 1 ? topd + 0.12 : ar + (sw + 0.05) * av15)",
     "nb": f"clamp(round((aa + {LEAF_}) / 0.2), 3, 12)", "bw": f"(aa + {LEAF_ - 0.003}) / nb", "wn": "clamp(round(0.76 / bw), 2, max(2, nb - 2))", "has": "door && iron_ != 1 && nb >= 4 ? 1 : 0", "ww": "wn * bw", "wx": "-(0.003 + bw * (1 + wn / 2))", "wy": "0.16", "wh": "min(1.85, spring - 0.25)",
     "nr_": "iron_ == 2 ? clamp(0.012 * w, 0.026, 0.042) : clamp(0.021 * w, 0.034, 0.062)", "cols_": "iron_ == 2 ? clamp(round((aa - 0.12) / 0.125), 4, 22) : clamp(round((aa - 0.12) / 0.2), 3, 10)", "cp_": "(aa - 0.058 - 1.6 * nr_) / cols_", "ry0": "0.15", "rp0": "iron_ == 2 ? 0.86 : 0.43", "rows_": "max(2, round((spring + ar - 0.4) / rp0) + 1)", "rp_": "(spring + ar - 0.4) / (rows_ - 1)", "sm_": "iron_ == 2 ? 6 : 2", "kb_": "2 * round((1.35 - ry0) / rp_ - 0.5) + 1", "yb_": "ry0 + kb_ * rp_ / 2", "sf_": "clamp(w / 2.4, 0.8, 1.6)",
     "nh_": "clamp(round((spring + 0.4 * ar) / 1.55), 2, 5)", "yh0": "(spring + 0.5 * ar) * (nh_ == 2 ? 0.24 : 0.17)", "yhp": "((spring + 0.42 * ar) - yh0) / (nh_ - 0.55)", "kx_": "0.058 + max(2, round(0.26 / cp_)) * cp_ + cp_ / 2", "yk_": "iron_ == 2 ? ry0 + rp_ * max(1, round((1.3 - ry0) / rp_)) : yh0 + 0.5 * yhp"},
    cut=dict(w="w", h="hi"), clear=dict(front=1.5, back="w / 2"), over=0.2, loose=True,
    moving=[dict(id="leaf", name=two("Folhas", "Leaves"), kind="hinge", axis=[0, 1, 0], each=2, at=[f"i == 0 ? -(aa + {LEAF_}) : aa + {LEAF_}", 0, "zl - 0.038"], open="(i == 0 ? 1 : -1) * 86", seconds=1.8), dict(id="wicket", name=two("Porta pequena", "Small door"), kind="hinge", axis=[0, 1, 0], each="has ? 1 : 0", at=["wx - ww / 2", 0, "zl - 0.038"], open=88, seconds=0.9, on="leaf"), dict(id="bolt", name=two("Ferrolho", "Bolt"), kind="slide", axis=[1, 0, 0], each="iron_ == 0 && !has ? 1 : 0", open="-0.125", seconds=0.5, on="leaf")],
    anchors=STAND(), facts=[fact("clear", "Vão livre", "Clear opening", "2 * (form == 0 ? ax0 : aa)", "m"), fact("height", "Altura do vão", "Clear height", "spring + ar", "m")])
for p_ in monumental["parts"]:
    if p_["material"] in ("stone", "aged"):
        p_.update(material=[f"{'worn' if p_['material'] == 'stone' else 'aged'}_{h_}" for h_ in HUES], pick="hue")

# ------------------------------------------------------------------ the moon gate: a circle whose foot is cut by the floor
N = Head("a", "w", ("horseshoe",), form="0", rise="w - sink", n=24, limits=dict(horseshoe=(1.2, 1.9, 1.985)), legs=False)
R8 = "(aa / cos(22.5))"
eight = lambda d: [[f"({R8} + ({d}) * 1.0824) * {num(math.cos(math.radians(a)))}", f"({R8} + ({d}) * 1.0824) * {num(math.sin(math.radians(a)))}"] for a in [22.5 + 45 * k for k in range(8)]]
moon = recipe("door_moon", "Moon gate", M + "circles of 1.60 to 3 m across, their foot 5 to 25 cm under the floor so that one steps over a short sill; ring of grey brick or stone of 8 to 25 cm standing 2 to 6 cm out of both faces; also as an octagon",
    ["w + 2 * rim", "w - sink + rim", "wall + 0.12"],
    [W(2.3, 1.4, 5, "Diâmetro", "Diameter"), length("sink", "Quanto o piso corta o círculo", "How much the floor cuts off", 0.14, 0.04, 0.6), WALL(0.3), choice("shape", "Forma", "Shape", "moon", ("moon", "Lua cheia", "Full moon"), ("eight", "Octógono", "Octagon")), length("rim", "Largura do aro", "Width of the ring", 0.16, 0.06, 0.4), choice("trim", "Aro", "Ring", "smooth", ("smooth", "Pedra lisa", "Smooth stone"), ("brick", "Tijolos em leque", "Fanned bricks"), ("round_", "Bordão", "Rounded")), switch("leaves", "Duas folhas de madeira", "Two timber leaves", False), STONE("limestone_grey", "Aro e soleira", "Ring and sill"), TIMBER("lacquer_vermilion", "leaves"), FACE(), INNER("shape == 0")],
    [when_("shape == 0", [N.wall("w", "ar", "wall", 0, "face", NEAR, inside="inner"), N.wall("w", "ar", "wall", 0, "face", FROM_MID, every=4),
        N.band(-0.02, "trim == 0 ? rim : 0.03", "wall + (trim == 0 ? 0.08 : 0.02)", 0, 0, "stone", NEAR), N.band(-0.02, "rim", "wall + 0.08", 0, 0, "stone", [1, 1], every=2), N.band(-0.02, "rim", "wall + 0.08", 0, 0, "stone", FAR, every=4),
        *[N.sweep([["q_", 0], ["q_ * 0.87", f"{s} * q_ * 0.5"], ["q_ * 0.5", f"{s} * q_ * 0.87"], [0, f"{s} * q_"], ["-0.5 * q_", f"{s} * q_ * 0.87"], ["-0.87 * q_", f"{s} * q_ * 0.5"], ["-q_", 0]][::int(s)], 0, "stone", NEAR, "rim / 2 + 0.01", let=dict(q_="rim / 2"), z=f"{s} * (wall / 2 - 0.004)", when="trim == 2") for s in ("1", "-1")],
        when_("trim == 1", N.stones(0.0, "rim", "wall + 0.07", 0, 0, "stone", NEAR, each=1, joint=0.008)),
        N.half(-0.024, 0.05, 0.003, 0, 0, "leaf", ALL, count="leaves ? 2 : 0", moves="leaf", every=2, grain="y"), box(0.006, "ao + hc - 0.03 - yb", 0.056, ["x", "yb", 0], "ebonised", NEAR, let=dict(k="floor(i / 6)", x="(k == 0 ? -1 : 1) * aa * (i % 6 + 1) / 7", hc="sqrt(aa * aa - x * x) - 0.024", yb="max(0.012, ao - hc)"), count="leaves ? 12 : 0", moves="leaf", hide="left right top bottom"),
        box("aa * 0.62", 0.09, 0.078, ["(i < 2 ? -1 : 1) * aa * 0.36", "ao + (i % 2 == 0 ? -0.5 : 0.42) * aa", 0], "leaf", NEAR, count="leaves ? 4 : 0", round=0.005, moves="leaf")]),
     when_("shape == 1", [prism("wall", [["aa + 0.002", "0.4142 * aa"], ["aa + 0.002", "aa + 0.002"], ["0.4142 * aa", "aa + 0.002"]], [0, "ao", 0], "face", ALL, count=2, turn=[0, "i * 180", 0], joined=True), prism("wall", [["0.4142 * aa + aa - ao", "-ao"], ["aa + 0.002", "-ao"], ["aa + 0.002", "-0.4142 * aa"]], [0, "ao", 0], "face", ALL, count=2, turn=[0, "i * 180", 0], joined=True),
        prism("wall + 0.08", eight("rim"), [0, "ao", 0], "stone", ALL, holes=[eight(-0.02)], round="trim == 2 ? 0.03 : 0.006"), prism(0.05, [["0.003", "-ao + 0.012"], ["0.4142 * aa + aa - ao - 0.03", "-ao + 0.012"], ["aa - 0.026", "-0.4142 * aa"], ["aa - 0.026", "0.4142 * aa"], ["0.4142 * aa", "aa - 0.026"], ["0.003", "aa - 0.026"]], [0, "ao", 0], "leaf", ALL, count="leaves ? 2 : 0", turn=[0, "i == 0 ? 180 : 0", 0], moves="leaf", grain="y")]),
     lathe([[0.05, -0.008], [0.064, 0], [0.05, 0.008], [0.036, 0], [0.05, -0.008]], ["(i < 2 ? -1 : 1) * 0.12", "ao", "i % 2 == 0 ? 0.045 : -0.045"], "brass", NEAR, count="leaves ? 4 : 0", turn=[90, 0, 0], moves="leaf"),
     box("2 * ax0 + 0.07", 0.032, "wall + 0.1", [0, -0.012, 0], "stone", MID, round=0.004)],
    {**N.let}, cut=dict(w="w", h="ar"), below="sink + rim", fixed="y", over=0.2, loose=True, clear=dict(front=1, back=1), moving=[{**HUNG("aa - 0.03", 0, "88"), "each": "leaves ? 2 : 0"}], anchors=STAND(), facts=[fact("clear", "Passagem no piso", "Passage at the floor", "2 * ax0", "m")])

# ------------------------------------------------------------------ paper leaves in grooves
of_ = lambda per: dict(k=f"floor(i / ({per}))", j=f"i % ({per})", z="(k % 2 == 0 ? 1 : -1) * 0.0185", x="-w / 2 + jw + (k + 0.5) * (iw / nl) + (k % 2 == 0 ? 0.5 : -0.5) * lap")
paper = recipe("door_paper", "Sliding paper door", M + "leaves of 80 to 95 cm by 1.75 to 2.10 m and 28 to 32 mm thick on two grooves, bars of 6 to 9 mm every 15 to 30 cm, a board of 30 to 45 cm at the foot, lintel board of 9 to 12 cm, transom of 30 to 50 cm over it",
    ["w + 0.08", "h + 0.11", "wall + 0.06"],
    [W(1.8, 1.2, 7.2), H(2.0, 1.75, 3.2), WALL(0.12, 0.5), choice("style", "Folhas", "Leaves", "board", ("grid", "Papel e varetas", "Paper and bars"), ("board", "Tábua no pé", "Board at the foot"), ("view", "Vidro no pé", "Glass at the foot"), ("solid", "Papel cego", "Solid paper")), length("leaf_w", "Largura de cada folha", "Width of each leaf", 0.9, 0.6, 1.3, step=0.05), count("cols", "Varetas em pé", "Upright bars", 3, 1, 8, "style != 3"), count("rows", "Varetas deitadas", "Level bars", 6, 1, 14, "style != 3"), length("transom", "Altura da bandeira (0 = sem)", "Transom height (0 = none)", 0, 0, 0.8, step=0.05), stuff("wood", "Madeira", "Wood", "oak_natural", "wood paint"), stuff("paper", "Papel", "Paper", "paper_shoji", "paper fabric glass"), stuff("rim_", "Aro das folhas", "Rim of the leaves", "ebonised", "wood paint", "style == 3")],
    [box("jw", "h", "wall + 0.02", [f"{side} * (w - jw) / 2", 0, 0], "wood", ALL, count=2, round=0.002, hide="bottom", grain="y"), box("iw", 0.03, "wall + 0.02", [0, 0, 0], "wood", ALL, hide="left right bottom", grain="x"), box("iw", 0.045, "max(0.09, wall * 0.9)", [0, "dh", 0], "wood", ALL, hide="left right", grain="x", round=0.002), box("iw", 0.045, "wall + 0.02", [0, "h - 0.045", 0], "wood", ALL, hide="left right", grain="x", round=0.002, when="tr > 0"),
     box("w + 0.08", 0.1, 0.024, [0, "dh + 0.012", "(i == 0 ? 1 : -1) * (wall / 2 + 0.016)"], "wood", ALL, count=2, round=0.003, grain="x"), box(0.055, "h - dh - 0.11", 0.018, [f"{side} * (w / 2 - 0.0)", "dh + 0.112", "(i < 2 ? 1 : -1) * (wall / 2 + 0.015)"], "wood", MID, count="tr > 0 ? 4 : 0", grain="y"), box(0.055, "dh + 0.01", 0.018, [f"{side} * (w / 2 - 0.0)", 0, "(i < 2 ? 1 : -1) * (wall / 2 + 0.015)"], "wood", MID, count=4, grain="y", hide="bottom"),
     box("iw", 0.006, 0.014, [0, 0.0285, "(i == 0 ? 1 : -1) * 0.0185"], "ebonised", NEAR, count=2, hide="left right bottom"),
     # the leaves: frame, bars, paper behind the bars
     box("lw - 0.05", "lh - low - 0.05", 0.003, ["x", "0.034 + low", "z - 0.004"], "paper", ALL, let=of_(1), count="style == 3 ? 0 : nl", hide="left right top bottom", moves="leaf"), box("lw - 0.02", "lh - 0.02", 0.02, ["x", 0.044, "z"], "paper", ALL, let=of_(1), count="style == 3 ? nl : 0", moves="leaf", grain="y"),
     box(0.034, "lh", 0.028, ["x + (j == 0 ? -1 : 1) * (lw / 2 - 0.017)", 0.034, "z"], "wood", ALL, let=of_(2), count="style == 3 ? 0 : 2 * nl", round=0.002, hide="top bottom", moves="leaf", grain="y"), box("lw - 0.068", "j == 0 ? 0.055 : 0.04", 0.028, ["x", "j == 0 ? 0.034 : j == 1 ? 0.034 + lh - 0.04 : 0.034 + low - 0.03", "z"], "wood", ALL, let=of_(3), count="style == 3 ? 0 : 3 * nl", when="j < 2 || style > 0", round=0.002, hide="left right", moves="leaf", grain="x"),
     box(0.014, "lh", 0.028, ["x + (j == 0 ? -1 : 1) * (lw / 2 - 0.007)", 0.034, "z"], "rim_", ALL, let=of_(2), count="style == 3 ? 2 * nl : 0", round=0.003, moves="leaf", grain="y"), box("lw - 0.028", 0.014, 0.028, ["x", "0.034 + j * (lh - 0.014)", "z"], "rim_", ALL, let=of_(2), count="style == 3 ? 2 * nl : 0", hide="left right", moves="leaf", grain="x"),
     box(0.008, "lh - low - 0.05", 0.012, ["x - lw / 2 + 0.034 + (lw - 0.068) * (j + 1) / (cols + 1)", "0.034 + low", "z + 0.004"], "wood", MID, let=of_("cols"), count="style == 3 ? 0 : min(480, nl * cols)", hide="top bottom back", moves="leaf", grain="y"), box("lw - 0.068", 0.008, 0.011, ["x", "0.034 + low + (lh - low - 0.04) * (j + 1) / (rows + 1)", "z + 0.0042"], "wood", MID, let=of_("rows"), count="style == 3 ? 0 : min(480, nl * rows)", hide="left right back", moves="leaf", grain="x"),
     box("lw - 0.06", "low - 0.07", 0.009, ["x", 0.075, "z"], "wood", ALL, let=of_(1), count="style == 1 ? nl : 0", hide="left right top bottom", moves="leaf", grain="x"), box("lw - 0.06", "low - 0.07", 0.004, ["x", 0.075, "z"], "glass", ALL, let=of_(1), count="style == 2 ? nl : 0", hide="left right top bottom", moves="leaf"),
     cyl(0.027, "style == 3 ? 0.022 : 0.03", ["x + (k % 2 == 0 ? -1 : 1) * (lw / 2 - (style == 3 ? 0.07 : 0.017))", "0.92 - 0.012", "z"], "iron_black", NEAR, let=of_(1), count="style == 3 ? nl : 0", turn=[90, 0, 0], moves="leaf"), box(0.016, 0.07, 0.03, ["x + (k % 2 == 0 ? -1 : 1) * (lw / 2 - 0.017)", 0.9, "z"], "ebonised", NEAR, let=of_(1), count="style == 3 ? 0 : nl", moves="leaf"),
     # the light over the lintel
     box("iw", "tr", 0.004, [0, "dh + 0.045", -0.006], "paper", ALL, when="tr > 0", hide="left right top bottom"), box(0.009, "tr", 0.016, ["-iw / 2 + iw * (i + 1) / nt", "dh + 0.045", 0.004], "wood", MID, count="tr > 0 ? nt - 1 : 0", hide="top bottom", grain="y"), box("iw", 0.009, 0.015, [0, "dh + 0.045 + tr * (i + 1) / 3 - 0.0045", 0.0042], "wood", MID, count="tr > 0 ? 2 : 0", hide="left right", grain="x")],
    dict(jw="0.045", iw="w - 2 * jw", nl="2 * max(1, round(iw / (2 * leaf_w)))", lap="0.034", lw="iw / nl + lap", tr="transom > 0.1 ? min(transom, h - 1.75) : 0", dh="tr > 0.05 ? h - tr - 0.09 : h - 0.045", lh="dh - 0.03", low="style == 1 ? 0.4 : style == 2 ? min(0.7, lh * 0.36) : 0.05", nt="max(4, round(iw / 0.12))"),
    cut=dict(w="w", h="h"), clear=dict(front=0.6, back=0.6), over=0.06, loose=True,
    moving=[dict(id="leaf", name=two("Folhas", "Leaves"), kind="slide", axis=[1, 0, 0], each="nl", open="(floor(i / 2) % 2 == 0 ? (i % 2 == 1 ? -1 : 0) : (i % 2 == 0 ? 1 : 0)) * (lw - lap - 0.02)", seconds=0.9)], anchors=STAND(), facts=[fact("leaves", "Folhas", "Leaves", "nl"), fact("clear", "Vão livre", "Clear opening", "iw / 2", "m")])
paper["parts"] = [{**p, "when": f"({p.get('when', '1')}) && tr > 0.05" if p.get("when") == "tr > 0" else p["when"]} if "when" in p else p for p in paper["parts"]]

# ------------------------------------------------------------------ the round door: one disc of boards on long hinges
Q = Head("a", "w", ("horseshoe",), form="0", rise="w - sink", n=24, limits=dict(horseshoe=(1.2, 1.9, 1.985)), legs=False)
chord = "sqrt(max(0.0001, rl * rl - x * x))"
round_ = recipe("door_round", "Round door", M + "circles of 1.20 to 2.10 m, leaf of 5 to 8 cm of boards on ledges with a rim of bent wood, casing of 12 to 20 cm; the foot of the circle 3 to 12 cm under the floor",
    ["w + 2 * rim", "w - sink + rim", "wall + 0.3"],
    [W(1.75, 1.2, 3, "Diâmetro", "Diameter"), length("sink", "Quanto o piso corta o círculo", "How much the floor cuts off", 0.08, 0.03, 0.35), WALL(0.3), length("rim", "Largura do aro", "Width of the casing", 0.15, 0.06, 0.35), choice("style", "Folha", "Leaf", "boards", ("boards", "Tábuas em pé", "Upright boards"), ("rays", "Em raios", "Rays")), switch("glazed", "Olho de vidro", "Glazed eye", False), choice("hand", "Dobradiça", "Hinge side", "left", ("left", "À esquerda", "Left"), ("right", "À direita", "Right")), TIMBER("painted_jade", None, "Cor da folha", "Colour of the leaf"), stuff("frame", "Aro", "Casing", "oak_natural", "wood paint stone masonry"), IRON("iron_black"), FACE(), INNER()],
    [Q.wall("w", "ar", "wall", 0, "face", NEAR, inside="inner"), Q.wall("w", "ar", "wall", 0, "face", FROM_MID, every=4), Q.band(-0.035, 0.012, "wall + 0.03", 0, 0, "frame", NEAR), Q.band(-0.035, "rim", 0.05, 0, "wall / 2 + 0.025", "frame", NEAR), Q.band(-0.035, "rim", 0.05, 0, "wall / 2 + 0.025", "frame", [1, 1], every=2), Q.band(-0.08, -0.02, 0.03, 0, "zl + 0.052", "frame", NEAR), Q.band(0.0, "rim * 0.7", 0.03, 0, "-wall / 2 - 0.015", "frame", MID, every=2), Q.band(-0.035, "rim", "wall + 0.08", 0, 0.01, "frame", FAR, every=6),
     Q.sweep([[0.024, 0], [0.012, 0.02], [-0.012, 0.02], [-0.024, 0]], 0, "frame", NEAR, "rim - 0.03", z="wall / 2 + 0.049"), box("2 * ax0 + 0.03", 0.03, "wall + 0.06", [0, -0.01, 0], "frame", MID, hide="bottom"),
     when_("!glazed", [Q.fill(-0.045, 0.045, 0.026, "zl", "leaf", MID, every=2, moves="leaf", grain="y")]), prism(0.045, Q.line(-0.045, every=2), [0, 0.026, "zl"], "leaf", MID, holes=[circle("eye", 16, "0", "ao")], when="glazed", moves="leaf", grain="y"), Q.fill(-0.045, 0.05, 0.026, "zl", "leaf", FAR, every=6, moves="leaf", grain="y"),
     Q.band(-0.13, -0.045, 0.062, 0.026, "zl", "leaf", NEAR, moves="leaf"),
     box(0.006, "2 * hc - (cutl > 0 ? cutl : 0)", 0.048, ["x", "ao + 0.026 - hc + (cutl > 0 ? cutl : 0)", "zl"], "ebonised", NEAR, let=dict(rl="aa - 0.12", x="-rl + 2 * rl * (i + 1) / nb", hc=chord, cutl="hc - ao + 0.09"), count="style == 0 ? nb - 1 : 0", when="!glazed || abs(x) > eye + 0.03", hide="left right top bottom", moves="leaf"),
     box("rl - in_", 0.009, 0.048, ["cos(b) * (rl + in_) / 2", "ao + 0.026 + sin(b) * (rl + in_) / 2 - 0.0045", "zl"], "ebonised", NEAR, let=dict(b="i * 22.5 + 11.25", in_="glazed ? eye + 0.03 : 0.1", rl="abs(sin(b)) > 0.01 && sin(b) < 0 ? min(aa - 0.12, (ao - 0.08) / -sin(b)) : aa - 0.12"), count="style == 1 ? 16 : 0", turn=[0, 0, "b"], hide="left right top bottom", moves="leaf"),
     # behind: ledges and a brace; in front: straps from the hinge, a pull in the middle
     box("2 * hw_ - 0.03", 0.14, 0.03, [0, "ao + (i - 1) * aa * 0.52 - 0.07 + 0.026", "zl - 0.0365"], "leaf", MID, let=dict(hw_="sqrt(max(0.01, (aa - 0.13) * (aa - 0.13) - pow(aa * 0.52 * abs(i - 1) + 0.07, 2)))"), count=3, when="i != 1 || !glazed", moves="leaf", round=0.004),
     box("long_ + 0.1", 0.05, 0.008, ["hs * (-(xs_) + (long_ - 0.1) / 2)", "ao + (i == 0 ? -1 : 1) * aa * 0.45", "zl + 0.0345"], "iron", MID, let=dict(xs_="aa * 0.86", long_="aa * 1.05"), count=2, moves="leaf", round=0.002),
     part("tube", "iron", NEAR, ["hs * aa * 0.17", "ao + (floor(i / 2) == 0 ? -1 : 1) * aa * 0.45 + 0.025", "zl + 0.0345"], points=[[0.004, -0.016], [0.004, 0.016], [-0.004, 0.016], [-0.004, -0.016]], path=[[f"{num(math.sin(math.radians(a)) * f)} * 0.1 * aa * hs", f"{num(1 - math.cos(math.radians(a)) * f)} * 0.1 * aa * (i % 2 == 0 ? 1 : -1)", 0] for a, f in ((0, 1), (40, 1), (80, 1), (120, 0.97), (160, 0.92), (200, 0.84), (240, 0.73), (280, 0.6))], count=4, moves="leaf"),
     cyl(0.016, 0.14, ["-hs * (aa - 0.055)", "ao + (i == 0 ? -1 : 1) * aa * 0.45 - 0.045", "zl + 0.04"], "iron", NEAR, count=2),
     lathe([[0, 0], [0.05, 0], [0.05, 0.008], [0.018, 0.014], [0.018, 0.04], [0.05, 0.056], [0.052, 0.074], [0, 0.092]], ["glazed ? hs * (aa * 0.62) : 0", "ao + 0.026", "zl + 0.0225"], "brass", NEAR, turn=[90, 0, 0], moves="leaf"), lathe([[0, 0], [0.03, 0], [0.012, 0.012], [0.012, 0.03], [0.03, 0.04], [0, 0.058]], ["hs * aa * 0.72", "ao + 0.026", "zl - 0.0225"], "brass", NEAR, turn=[-90, 0, 0], moves="leaf"),
     when_("glazed", [cyl("eye + 0.004", 0.008, [0, "ao - 0.004", "zl"], "glass", ALL, turn=[90, 0, 0], moves="leaf"), prism(0.07, circle("eye + 0.045", 20), [0, "ao", "zl"], "frame", MID, holes=[circle("eye - 0.012", 16)], moves="leaf"), box("2 * eye", 0.02, 0.04, [0, "ao - 0.01", "zl"], "frame", NEAR, count=2, turn=[0, 0, "i * 90"], moves="leaf")])],
    {**Q.let, "zl": "wall / 2 - 0.1", "hs": "hand == 0 ? 1 : -1", "nb": "max(5, round((2 * aa - 0.24) / 0.15))", "eye": "clamp(aa * 0.2, 0.12, 0.3)"},
    cut=dict(w="w", h="ar"), below="sink + rim", fixed="y", over=0.2, loose=True, clear=dict(front=1, back="w"), moving=[dict(id="leaf", name=two("Porta", "Door"), kind="hinge", axis=[0, 1, 0], at=["-hs * (aa - 0.05)", 0, "zl - 0.0225"], open="hs * 88", seconds=1.2)],
    anchors=[*STAND(), anchor("handle", "hand", [0, "ao", "(i == 0 ? 1 : -1) * (wall / 2 + 0.05)"], "i == 0 ? 180 : 0", count=2)], facts=[fact("clear", "Passagem no piso", "Passage at the floor", "2 * ax0", "m")])

# ------------------------------------------------------------------ the door in the cliff, from the cave houses of Guadix: the rock is the wall. It hides all that is cut, and the door stands deep in it
V, Y_ = Head("a", "2 * ma", ("elliptical",), form="0", rise="ma * 0.62", limits=dict(elliptical=(0.2, 0.6, 1))), Head("b", "dw", ("elliptical",), form="0", rise="dw * 0.34", limits=dict(elliptical=(0.2, 0.6, 1)))
CAVE = {"dw": "clamp(w * 0.26, 0.85, 1.15)", **Y_.let, "dh": "shut == 2 ? 1.6 : min(2.05, h - 0.45)", "bs_": "dh - br", "ma": "min(w * 0.4, h * 0.62)", **V.let, "dx": "shut == 0 ? min(w * 0.14, w / 2 - dw / 2 - 0.5) : shut == 1 ? ma * 0.22 : -w * 0.12", "ms_": "shut == 1 ? min(h * 0.86, h - 0.3) - ar : bs_", "grow_": "clamp(h / 3, 1, 1.5)", "ox": "w * 0.6135", "oy": "h * 1.12",
     "zr_": "wall / 2 + lip * 0.66", "zd": "-wall / 2 + 0.06 + (shut == 1 ? wall / 2 + 0.05 - 0.12 : 0)", "wt": "0.34", "zs": "shut == 1 ? zd + 0.12 : 0", "lit_": "lit && shut < 2 && w > 2.9 ? 1 : 0", "ws": "0.2", "wx": "shut == 1 ? (dx - dw / 2 - ma) / 2 - 0.02 : (dx - dw / 2 - w / 2) / 2 - 0.05", "wy": "shut == 1 ? 1.45 : 1.72", "xm": "shut == 0 && lit_ ? min(wx + ws + 0.36, (wx + ws + dx - dw / 2) / 2) : -ox", "zw_": "shut == 1 ? zs + wt / 2 + 0.03 : wall / 2 + lip * 0.68", "nt_": "round((dw + 0.75) / 0.17)", "yp_": "dh + 0.3", "rr": "dh * 0.54", "rt": "0.28", "zc_": "wall / 2 + lip + 0.16"}


def CAVE_NAMES(shut):
    """What every name is worth in the size the front comes in, for one way of closing it."""
    names = dict(w=3.7, h=3.0, wall=0.5, lip=0.38, lit=1.0, porch=1.0, lime=1.0, shut=float(shut))
    for a, b in CAVE.items():
        names[a] = R.value(str(b), names)
    return names


import recipe as R
from openings_rock import WINDOW, cliff, noise
SIDE = [0, 0.15, 0.3, 0.45, 0.59, 0.69, 0.76, 0.82, 0.9, 1]  # the heights at which two nets meet: the same for both
WIGGLE = [0, 0.07, -0.05, 0.06, -0.06, 0.02, 0.05, 0.03, -0.04, 0]  # and how crooked the line is


def net(cols, rows, names, shape, when, m, levels=NEAR, steps=2, at0="0", front="zr_", laid=True, **k):
    """The face of the rock round a hole, in one smooth piece. cols: for every column the point on the hole's edge and the one at the outer edge. rows: (metres
    from the hole, the share of the way to the outer edge that it never passes, z of its own, or None: the rock's). How the rock swells and sinks at every
    point is worked out here, once, for the size it comes in (`shape(x, y)`, metres), and goes along as the front grows. at0: from where x is measured. laid: the picture is laid on from in front, one metre of it to a metre."""
    let, path, ring = {}, [], cols[0] == cols[-1]
    num_ = lambda f: R.value(str(f), names)
    x0 = num_(at0)
    for c, (px, py, qx, qy) in enumerate(cols):
        let.update({f"p{c}": f"{px} - ({at0})", f"q{c}": py, f"u{c}": f"{qx} - ({at0}) - p{c}", f"v{c}": f"{qy} - q{c}", f"l{c}": f"max(0.05, sqrt(u{c} * u{c} + v{c} * v{c}))"})
    here = dict(names)
    for a, b in let.items():
        here[a] = R.value(b, here)
    left, right, top = min(num_(q[2]) for q in cols), max(num_(q[2]) for q in cols), max(num_(q[3]) for q in cols)
    for r, (d, share, z) in enumerate(rows):
        for c in range(len(cols)):
            c_ = 0 if ring and c == len(cols) - 1 else c  # a ring ends in the very point where it began
            kk = min(d / here[f"l{c_}"], share)
            x, y = here[f"p{c_}"] + here[f"u{c_}"] * kk, here[f"q{c_}"] + here[f"v{c_}"] * kk
            X, k_ = x + x0, num(kk) if z is None else f"min({d} / l{c_}, {share})"  # near the hole in metres, farther out in shares of the way
            fx = fy = 0.0
            if z is None:
                far = min(X + num_("ox") + 0.02, num_("ox") + 0.02 - X, num_("oy") + 0.02 - y)  # how far from where it dives into the wall
                s = min(max(far / 0.9, 0), 1)
                grow = 0.5 * (1 - (1 - s) ** 2) + 0.5 * s * s * (3 - 2 * s)
                out = (shape(x, y) + 0.09) * grow - 0.09
                if share < 1 and d > 0.3:  # what juts out hangs over a little: points climb towards the higher side
                    e, soft = 0.04, min(1, ((1 - kk) * 3.2) ** 2) * 0.13
                    fx, fy = ((shape(x + s_ * e, y + t_ * e) - shape(x - s_ * e, y - t_ * e)) / (2 * e) * soft for s_, t_ in ((1, 0), (0, 1)))
                    fx, fy = max(-0.09, min(0.09, fx)), max(-0.09, min(0.09, fy))
                    if y < 0.02:
                        fy = 0.0
                z_ = f"lip * {num(out / 0.38)}"
            else:
                z_ = z
            path.append([f"p{c_} + u{c_} * {k_}" + (f" + {num(fx)}" if abs(fx) > 0.002 else ""), f"q{c_} + v{c_} * {k_}" + (f" + {num(fy)}" if abs(fy) > 0.002 else ""), z_])
    return shell(len(cols), path, 0.012, [at0, 0, "wall / 2"], m, levels, let=let, when=when, steps=steps, hide="back", **(dict(grain="z", fit=True) if laid else {}), **k)


def outer(n2, left, seam=False):
    """The outer edge of a net that stands on the ground: up at the left, along the top, down at the right. seam: another net joins at the left."""
    wav = lambda k: num(0.09 * math.sin(k * 2.4) * math.sin(k * 1.1 + 1))
    return [(f"{left} + {WIGGLE[k] if seam else wav(k + 3)}", f"oy * {num(v)}") for k, v in enumerate(SIDE)] + [(f"lerp({left}, ox, {num(k / n2)})", f"oy + {wav(k + 20)}") for k in range(1, n2)] + [(f"ox + {wav(k + 40)}", f"oy * {num(v)}") for k, v in enumerate(SIDE[::-1])]


def hole_edge(H, legs_, n1, x="0", every=1, salt=0):
    """Points along a head and its two legs, from the left foot to the right one; no leg is quite straight."""
    lean = lambda k: num(0.016 * math.sin(k * 2.3 + salt))
    return [(f"{x} - ({H.at(0)[0]}) + {lean(k)}", f"({legs_}) * {num(k / n1)}") for k in range(n1)] + [(f"{x} + {a}", f"({legs_}) + {b}") for a, b in H.line(0, 0, every)[::-1]] + [(f"{x} + ({H.at(0)[0]}) + {lean(k + 9)}", f"({legs_}) * {num(k / n1)}") for k in range(n1 - 1, -1, -1)]


DOOR_NET = lambda left, seam: [(a, b, c, d) for (a, b), (c, d) in zip(hole_edge(Y_, "bs_", 7, "dx", 2), outer(8, left, seam))]
MOUTH_NET = [(a, b, c, d) for (a, b), (c, d) in zip(hole_edge(V, "ms_", 7, "0", 2), outer(8, "-ox"))]
RING_ = [(-1, 2 * v - 1) for v in SIDE] + [(-0.5, 1), (0, 1), (0.5, 1)] + [(1, 2 * v - 1) for v in SIDE[::-1]] + [(0.5, -1), (0, -1), (-0.5, -1), (-1, -1)]  # clockwise, so that a row goes from left to right where it is above


def window_net():
    out = []
    for k, (a, b) in enumerate(RING_):
        k %= len(RING_) - 1  # it ends where it began
        g = math.atan2(b, a)
        side_ = f"xm + {WIGGLE[2 * len(SIDE) + 2 - k]}" if a == 1 else f"-ox + {num(0.1 * math.sin(k * 2.1))}" if a == -1 else f"lerp(-ox, xm, {num((a + 1) / 2)})"
        out.append((f"wx + ws * {num(1.06 * abs(math.cos(g)) ** 0.8 * math.copysign(1, math.cos(g)))}", f"wy + ws * {num((1.12 if b > 0 else 0.98) * abs(math.sin(g)) ** 0.8 * math.copysign(1, math.sin(g)))}", side_, f"oy * {num((b + 1) / 2)}" + (f" + {num(0.1 * math.sin(k * 1.9))}" if b == 1 and abs(a) < 1 else "")))
    return out


IN_ = lambda f: [(0, 0.1, "-wall - 0.012"), (0.004, 0.1, f"{f} - 0.2"), (0.012, 0.1, f"{f} - 0.1"), (0.045, 0.15, f"{f} - 0.024"), (0.11, 0.2, f"{f} - 0.002")]  # the reveal, and round its edge
OUT_ = [(0.21, 0.29, None), (0.34, 0.4, None), (0.48, 0.52, None), (0.63, 0.63, None), (0.8, 0.74, None), (1.0, 0.85, None), (9, 0.94, None), (9, 1, None)]


def rock_face():
    """Door, mouth and window: each its own net; the door's and the window's have the same points where they meet, and the rock runs on over both."""
    at_door, at_mouth, deep = CAVE_NAMES(0), CAVE_NAMES(1), CAVE_NAMES(2)
    fz, wz = f"lip * {num(0.25 / 0.38)}", f"lip * {num(cliff(*WINDOW[:2]) / 0.38)}"
    other = lambda x, y: cliff(x + 0.5, y, False)
    xs, oy = at_door["xm"] - at_door["dx"], at_door["oy"]

    def joined_(x, y):
        """The rock, level across the line where the two nets meet, so that both look the same way there and the line is not seen."""
        v = min(max(y / oy, 0), 1)
        k = next(k for k in range(len(SIDE) - 1) if v <= SIDE[k + 1])
        u = (v - SIDE[k]) / (SIDE[k + 1] - SIDE[k])
        line = xs + WIGGLE[k] + (WIGGLE[k + 1] - WIGGLE[k]) * u * u * (3 - 2 * u)
        w = math.exp(-((x - line) / 0.13) ** 2)
        return cliff(x, y) * (1 - w) + cliff(line, y) * w

    out = []
    far_door, far_window = (0, 3, 6, 9, 11, 13, 15, 17, 20, 23, 26), (0, 3, 6, 9, 11, 13, 16, 19, 22, 24, 26)  # from afar: the corners stay, and where two nets meet both keep the same heights
    for lv, every, st in ((NEAR, 1, 2), ([1, 1], 1, 1), (FAR, 2, 1)):
        k = dict(levels=lv, steps=st)
        # where two nets meet, medium does without the row next to the last: so near the seam it would leave a slit
        thin = lambda rows, seam=False: rows if st == 2 or every == 1 and not seam else [q for q in rows if q[1] != 0.94] if every == 1 else [rows[r] for r in ((0, 3, 6, 8) if seam else (0, 3, 5, 7, 8))]
        inner_ = lambda rows: rows if every == 1 else rows[::2]
        cols = lambda q, few=far_door: q if every == 1 else [q[c] for c in few]
        for lime, m in ((1, "cliff_door"), (0, "rock_")):
            c = f"shut == 0 && {'lime' if lime else '!lime'}"
            out.append(net(cols(DOOR_NET("xm", True)), inner_(IN_(fz)), at_door, cliff, c, "limewash" if lime else m, at0="dx", laid=False, **{**k, "steps": 3 if st == 2 else 1}))
            for q, w_ in ((True, "lit_"), (False, "!lit_")):
                out.append(net(cols(DOOR_NET("xm" if q else "-ox", q)), thin([IN_(fz)[4]] + OUT_, q), at_door, joined_ if q else cliff, f"{c} && {w_}", m, at0="dx", **{**k, "steps": st if q or every == 2 else 2}))
            out.append(net(cols(window_net(), far_window), thin([IN_(wz)[4]] + OUT_, True), at_door, joined_, f"{c} && lit_", m, at0="dx", **k))
        out.append(net(cols(window_net(), far_window), inner_(IN_(wz)), at_door, cliff, "shut == 0 && lit_", "rock_", at0="dx", laid=False, **k))
        for q, names, w_ in ((DOOR_NET("-ox", False), deep, "shut == 2"), (MOUTH_NET, at_mouth, "shut == 1")):
            out.append(net(cols(q), inner_(IN_(fz)), names, other, w_, "rock_", at0="0", laid=False, **k))
            out.append(net(cols(q), thin([IN_(fz)[4]] + OUT_), names, other, w_, "rock_", at0="0", **k))
    return out


def lumps(places, m, when=None):
    """Stones that fell: every one its own, half in the ground. places: (x, z before the wall, size)."""
    out = []
    for k, (x, z, s_) in enumerate(places):
        q = lambda j, k=k: noise(k * 3.7 + 0.5, j * 1.9 + 0.5, 7)
        path, rings = [], []
        for j in range(6):
            u, e = j / 5 * 2 - 1, (1 - (j / 5 * 2 - 1) ** 2 * 0.86) ** 0.5
            path.append([num(u * s_ * 0.6), num(s_ * (0.1 + 0.12 * q(j))), num(0.12 * s_ * q(j + 9))])
            rings.append([num(s_ * (0.42 + 0.17 * q(j + 20)) * e), num(s_ * (0.33 + 0.17 * q(j + 30)) * e), num(s_ * (0.3 + 0.1 * q(j + 40)) * e), 0])
        out.append(skin(path, rings, [x, 0, f"wall / 2 + lip * 0.85 + {num(z)}"], m, MID, turn=[num(14 * q(50)), num(180 * q(51)), num(16 * q(52))], steps=2, around=10, square=num(0.35 + 0.3 * abs(q(53))), when=when))
    return out


def heap(x0, x1, n, salt, when=None):
    """Earth against the foot of the cliff: it thins out over the ground."""
    path = []
    for r, (zz, yy) in enumerate(((0.46, -0.02), (0.3, 0.03), (0.14, 0.075), (-0.04, 0.15), (-0.32, 0.2))):
        for c in range(n):
            u = c / (n - 1)
            e = math.sin(math.pi * min(max(u, 0.02), 0.98)) ** 0.5
            path.append([f"lerp({x0}, {x1}, {num(u)})", num(yy * e * (1 + 0.4 * noise(c * 0.8 + salt, r * 0.7, 3)) if r else -0.02), f"wall / 2 + lip * 0.7 + {num(zz * (0.55 + 0.45 * e) * (1 + 0.3 * noise(c * 0.7 + salt, r + 5, 4)))}"])
    return shell(n, path, 0.01, [0, 0, 0], "rock_", ALL, steps=2, hide="back", when=when)


def bitten(q, deep, z, m, lv, when, holes=None, top="h", half="w / 2 + 0.01"):
    """A wall as wide as the cut, with an opening down to the floor."""
    return prism(deep, [[q[0][0], 0], [half, 0], [half, top], [f"-({half})", top], [f"-({half})", 0], [q[-1][0], 0]] + [[x, y] for x, y in q[::-1]], [0, 0, z], m, lv, when=when, holes=holes, joined=True)


door_line = lambda d, every=1: [[f"dx + {x}", f"bs_ + {y}"] for x, y in Y_.line(d, 0, every)]
square = lambda x, y, w_, h_: [[f"{x} - {w_}", f"{y} - {h_}"], [f"{x} + {w_}", f"{y} - {h_}"], [f"{x} + {w_}", f"{y} + {h_}"], [f"{x} - {w_}", f"{y} + {h_}"]]
niche = lambda e: [[f"wx - ws - {e}", f"wy - ws - {e}"], [f"wx + ws + {e}", f"wy - ws - {e}"], [f"wx + ws + {e}", f"wy + ws * 0.6 + {e}"], [f"wx + ws * 0.6 + {e} * 0.7", f"wy + ws + {e}"], [f"wx - ws * 0.6 - {e} * 0.7", f"wy + ws + {e}"], [f"wx - ws - {e}", f"wy + ws * 0.6 + {e}"]]
half_pipe = lambda r, t_: [[f"{r} * {num(math.cos(math.radians(v)))}", f"{r} * {num(math.sin(math.radians(v)))}"] for v in range(0, 181, 30)] + [[f"({r} - {t_}) * {num(math.cos(math.radians(v)))}", f"({r} - {t_}) * {num(math.sin(math.radians(v)))}"] for v in range(180, -1, -30)]
cave = recipe("door_cave", "Cave door", M + "cave houses: doors of 80 cm to 1.10 m by 1.80 to 2.10 m set 40 to 90 cm deep in soft rock, windows of 30 to 50 cm with bars, walls of cut stone of 30 to 50 cm across wider mouths; rolling stones of 1.20 to 1.80 m across and 25 to 45 cm thick",
    ["w + 1", "h + 0.6", "wall + 2 * lip + 0.6"],
    [W(3.7, 2.4, 5.2, "Largura cortada na parede", "Width cut in the wall"), H(3.0, 2.5, 4.2, "Altura cortada", "Height cut"), WALL(0.5), choice("shut", "Fechamento", "Closing", "cliff", ("cliff", "Porta na própria rocha", "Door in the rock itself"), ("wall_", "Boca fechada com parede de pedra", "Mouth closed by a stone wall"), ("disc", "Pedra de rolar", "Rolling stone")), length("lip", "Quanto a rocha avança", "How far the rock stands out", 0.38, 0.22, 0.65), switch("lit", "Janela com grade", "Barred window", True, "shut < 2"), switch("porch", "Beiral de telhas", "Porch of tiles", True, "shut == 0"),
     stuff("rock_", "Rocha", "Rock", "cliff_ochre", "rock stone earth", "!(shut == 0 && lime)"), switch("lime", "Caiado em volta da porta", "Limewash round the door", True, "shut == 0"), STONE("stone_ashlar", "Pedra da parede", "Stone of the wall", when="shut == 1"), TIMBER("oak_smoked", "shut < 2", "Porta", "Door"), INNER()],
    [rock_face(),
     # behind the rock: the wall that fills the cut, finished to the room
     Y_.band(-0.012, 0.11, 0.024, "bs_", "-wall / 2 - 0.008", "inner", MID, "bs_", 2, x="dx", when="shut != 1"), *[bitten(door_line(0.06, 2), "wall + 0.002", 0, "inner", MID, f"shut != 1 && {c}", h_) for c, h_ in (("lit_", [square("wx", "wy", "ws", "ws")]), ("!lit_", None))], *[bitten([[x if x == "0" else x, f"ms_ + {y}"] for x, y in V.line(0.05, 0, 2)], "wall + 0.002", 0, "inner", MID, "shut == 1")],
     # a wall of cut stone across a wide mouth
     when_("shut == 1", [*[prism("wt", [[door_line(0.0)[0][0], 0], ["ma + 0.06", 0]] + [[x, f"ms_ + {y}"] for x, y in V.line(0.06, 0, 2)] + [["-ma - 0.06", 0], [door_line(0.0)[-1][0], 0]] + door_line(0.0)[::-1], [0, 0, "zs"], "stone", ALL, holes=h_, when=c, joined=True) for c, h_ in (("lit_", [square("wx", "wy", "ws", "ws")]), ("!lit_", None))],
         Y_.band(0.0, 0.17, 0.05, "bs_", "zs + wt / 2 + 0.008", "limestone", FROM_MID, "0", 3, x="dx"), Y_.stones(0.0, 0.17, 0.05, "bs_", "zs + wt / 2 + 0.008", "limestone", NEAR, each=3, joint=0.008, x="dx", round=0.008), box(0.17, "bs_ / 5 - 0.008", 0.05, [f"dx + {side} * (dw / 2 + 0.085)", "bs_ * floor(i / 2) / 5 + 0.004", "zs + wt / 2 + 0.008"], "limestone", MID, count=10, round=0.008), box(0.17, "bs_", 0.05, [f"dx + {side} * (dw / 2 + 0.085)", 0, "zs + wt / 2 + 0.008"], "limestone", FAR, count=2, hide="top bottom back")]),
     # the window: a rounded niche, bars, shutters of dark glass
     when_("lit_", [prism(0.06, niche(0.09), [0, 0, "zs + wt / 2 + 0.012"], "limestone", ALL, holes=[niche(0.0)], round=0.01, when="shut == 1"), part("tube", "iron_black", NEAR, [0, "wy - ws", "zw_ - 0.14"], radius=0.0085, path=[["wx + (i - 2) * ws * 0.4", 0, 0], ["wx + (i - 2) * ws * 0.4 + 0.01 * (rand(i) - 0.5)", "ws * 1.96", 0]], count=5), *[box("2 * ws", 0.02, 0.01, ["wx", f"wy + {f} * ws", "zw_ - 0.14"], "iron_black", MID) for f in (-0.35, 0.35)],
         box(0.016, "2 * ws", 0.016, ["wx + (i - 2) * ws * 0.4", "wy - ws", "zw_ - 0.14"], "iron_black", [1, 1], count=5, hide="top bottom"), box("i < 3 ? 0.03 : 2 * ws", "i < 3 ? 2 * ws : 0.03", 0.02, ["wx + (i < 3 ? (i - 1) * ws * 0.5 : 0)", "i < 3 ? wy - ws : wy - 0.015", "zw_ - 0.14"], "iron_black", FAR, count=4),
         box("2 * ws", "2 * ws", 0.008, ["wx", "wy - ws", "-wall / 2 + 0.06"], "glass_smoke", ALL, hide="left right top bottom"), box("i < 2 ? 0.045 : 2 * ws + 0.09", "i < 2 ? 2 * ws : 0.045", 0.05, ["wx + (i < 2 ? (i == 0 ? -1 : 1) * (ws + 0.0225) : 0)", "i < 2 ? wy - ws : i == 2 ? wy - ws - 0.045 : wy + ws", "-wall / 2 - 0.005"], "leaf", MID, count=4), box(0.03, "2 * ws", 0.03, ["wx", "wy - ws", "-wall / 2 + 0.06"], "leaf", NEAR)]),
     # the door: planks on ledges, strap hinges, a latch
     when_("shut < 2", [boards(Y_, "dw / 2 - 0.012", 0.03, "bs_ - 0.012", "zd", 0.045, 5, x0="dx", moves="leaf"), Y_.fill(-0.03, 0.014, "bs_", "zd - 0.01", "leaf", MID, "bs_ - 0.04", 2, x="dx", moves="leaf", grain="y"), Y_.fill(0.02, 0.045, "bs_", "zd", "leaf", FAR, "bs_ - 0.02", 4, x="dx", moves="leaf", grain="y"),
         box("dw - 0.1", 0.15, 0.032, ["dx", "0.24 + i * (bs_ - 0.5) / 2", "zd - 0.037"], "leaf", MID, count=3, moves="leaf", grain="x", round=0.006), strap("dx - dw / 2 + 0.02", "0.3 + i * (bs_ - 0.52)", "zd + 0.026", "dw * 0.8", "1", 2, m="iron_black", moves="leaf"), stud(0.014, "dx - dw * 0.4 + dw * 0.2 * (i % 3)", "0.3 + floor(i / 3) * (bs_ - 0.52)", "zd + 0.034", "iron_black", 6, moves="leaf"),
         part("tube", "iron_black", NEAR, ["dx + dw / 2 - 0.12", 1.02, "zd + 0.022"], radius=0.008, path=[[0, 0.09, 0], [0, 0.09, 0.045], [0, -0.09, 0.045], [0, -0.09, 0]], bend=0.02, moves="leaf"), box(0.13, 0.022, 0.012, ["dx + dw / 2 - 0.1", 1.15, "zd + 0.029"], "iron_black", NEAR, moves="leaf"), box(0.07, "bs_", 0.06, [f"dx + {side} * (dw / 2 + 0.01)", 0, "zd - 0.054"], "leaf", MID, count=2, hide="top bottom", grain="y"), Y_.band(-0.026, 0.04, 0.06, "bs_", "zd - 0.054", "leaf", MID, "0", 2, x="dx")]),
     # the worn step before it, and what has fallen from the cliff
     prism(0.09, [["-dw / 2 - 0.26", -0.3], ["-dw * 0.1", -0.33], ["dw / 2 + 0.2", -0.29], ["dw / 2 + 0.31", 0.02], ["dw / 2 + 0.2", 0.36], ["-dw / 2 - 0.2", 0.36], ["-dw / 2 - 0.3", 0.08]], ["dx", 0.035, "zr_ + 0.08"], "rock_", MID, turn=[-90, 0, 0], round=0.03, when="shut < 2"),
     lumps([("-ox + 0.5", 0.3, 0.36), ("-ox + 0.82", 0.46, 0.16), ("-ox + 1.1", 0.24, 0.25), ("(dx - dw / 2 - ox) / 2 + 0.22", 0.36, 0.3), ("(dx - dw / 2 - ox) / 2 + 0.55", 0.5, 0.12), ("dx - dw / 2 - 0.5", 0.3, 0.2)], "rock_", "shut == 0"), lumps([("ox - 0.5", 0.34, 0.38), ("ox - 0.86", 0.46, 0.15), ("ox - 0.24", 0.5, 0.2)], "rock_"),
     heap("-ox - 0.05", "dx - dw / 2 - 0.3", 12, 1, "shut == 0"), heap("dx + dw / 2 + 0.32", "ox + 0.05", 7, 5, "shut == 0"), heap("ma + 0.06", "ox + 0.05", 6, 9, "shut == 1"), heap("-ox - 0.05", "-ma - 0.06", 6, 12, "shut == 1"),
     # a porch of old tiles on poles let into the rock
     when_("porch && shut == 0", [part("tube", "tile_old", NEAR, ["dx + (c_ - (nt_ - 1) / 2) * 0.17 + 0.012 * (rand(i) - 0.5)", "yp_ + 0.1 * (1 - r_)", "zr_ + 0.03 + 0.3 * r_"], points=half_pipe("0.092", "0.013"), path=[[0, 0, -0.17], [0, 0, 0.21]], let={"r_": "floor(i / nt_)", "c_": "i % nt_"}, count="2 * nt_", turn=["17 + 8 * (rand(i + 3) - 0.5)", "9 * (rand(i + 8) - 0.5)", "8 * (rand(i + 18) - 0.5)"], when="rand(i + 21) > 0.06"),
         part("tube", "tile_old", NEAR, ["dx + (c_ - nt_ / 2) * 0.17", "yp_ + 0.05 + 0.1 * (1 - r_)", "zr_ + 0.02 + 0.3 * r_"], points=[[f"-({x})", f"-({y})"] for x, y in half_pipe("0.092", "0.013")], path=[[0, 0, -0.17], [0, 0, 0.2]], let={"r_": "floor(i / (nt_ + 1))", "c_": "i % (nt_ + 1)"}, count="2 * nt_ + 2", turn=[17, 0, 0]), box("nt_ * 0.17 + 0.1", 0.18, 0.6, ["dx", "yp_ - 0.04", "zr_ + 0.1"], "tile_old", FROM_MID, turn=[17, 0, 0]),
         part("tube", "weathered", MID, ["dx + (i - 1.5) * (nt_ * 0.17 - 0.1) / 3", "yp_ - 0.09", "zr_"], radius="0.026 + 0.008 * rand(i)", path=[[0, 0.1, -0.3], [0, 0.01, 0.12], [0, -0.095, 0.5]], count=4, grain="z"), part("tube", "weathered", MID, ["dx", "yp_ - 0.13", "zr_ + 0.42"], radius=0.03, path=[["-nt_ * 0.085 - 0.06", 0, 0], [0, 0.015, 0], ["nt_ * 0.085 + 0.06", -0.01, 0]])]),
     # the stone that rolls before a low passage, and the channel it runs in
     when_("shut == 2", [prism("rt", [[f"({x}) * (0.985 + 0.03 * rand({k}))", f"({y}) * (0.985 + 0.03 * rand({k}))"] for k, (x, y) in enumerate(circle("rr", 40))], ["dx", "rr + 0.02", "zc_"], "rock_", ALL, holes=[circle("rr * 0.13", 16)], round=0.03, moves="roll"), cyl("rr * 0.16", "rt * 0.6", ["dx", "rr + 0.02 - rt * 0.3", "zc_ - 0.02"], "rock_", ALL, turn=[90, 0, 0], moves="roll"),
         prism("rt + 0.34", [["-rr * 0.9", -0.02], ["dw * 1.05 + rr * 0.95", -0.02], ["dw * 1.05 + rr * 1.0", 0.24], ["dw * 1.05 + rr * 0.72", 0.1], ["dw * 1.05", 0.015], [0, 0.015], ["-rr * 0.5", 0.05], ["-rr * 0.98", 0.2]], ["dx", 0, "zc_ + 0.02"], "rock_", MID, round=0.03), prism(0.14, [["-rr * 0.95", -0.02], ["dw * 1.05 + rr * 0.95", -0.02], ["dw * 1.05 + rr * 0.8", 0.2], ["dw * 0.6", 0.15], ["-rr * 0.3", 0.17], ["-rr * 0.9", 0.24]], ["dx", 0, "zc_ + rt / 2 + 0.12"], "rock_", NEAR, round=0.045)])],
    CAVE,
    cut=dict(w="w", h="h"), clear=dict(front=1.2, back=1), over="1 + lip", loose=True,
    moving=[dict(id="leaf", name=two("Porta", "Door"), kind="hinge", axis=[0, 1, 0], each="shut < 2 ? 1 : 0", at=["dx - dw / 2", 0, "zd - 0.022"], open=86, seconds=1.1),
            dict(id="push", name=two("Pedra", "Stone"), kind="slide", axis=[1, 0, 0], each="shut == 2 ? 1 : 0", open="dw * 1.05", seconds=3), dict(id="roll", name=two("Giro da pedra", "Turn of the stone"), kind="hinge", axis=[0, 0, 1], each="shut == 2 ? 1 : 0", at=["dx", "rr + 0.02", 0], open="-dw * 1.05 / rr * 180 / pi", seconds=3, on="push", **{"with": "push"})],
    anchors=STAND(), facts=[fact("clear", "Vão da porta", "Door opening", "dw", "m")])

# ------------------------------------------------------------------ the doors of a hangar
def sheeted(k, n, mv, when):
    """Leaves of ribbed sheet on their frame. k: which one, from the copy `u`; n: how many; the one numbered dk has a door for people in it."""
    P = lambda per: dict(u=f"floor(i / ({per}))", q=f"i % ({per})", k=k, px="kind == 0 ? 0 : -iw / 2 + iw * (k + 0.5) / np", py="kind == 0 ? 0.03 + (1 - k) * ih / 2 : 0.05", zp="kind == 1 ? 0.03 - 0.2 * min(k, np - 1 - k) : 0.04")
    sheet_ = lambda x, y, w_, h_, count_, let, c: box(w_, h_, 0.045, [x, y, "zp"], "skin", MID, let=let, count=count_, moves=mv, when=c, grain="x", joined=True)
    return when_(when, [box("pw", "ph", 0.045, ["px", "py", "zp"], "skin", FAR, let=P(1), count=n, moves=mv, grain="x", joined=True),
        sheet_("px", "py", "pw", "ph - (k < gk ? gb : 0)", n, P(1), "k != dk"), sheet_("px", "py + ph - gt", "pw", "gt", f"gb > 0 ? {n} : 0", P(1), "k < gk"), box("pw - 0.1", "gb - gt", 0.012, ["px", "py + ph - gb", "zp"], "glass_smoke", MID, let=P(1), count=f"gb > 0 ? {n} : 0", when="k < gk", moves=mv, hide="left right top bottom"),
        sheet_("q == 0 ? (px - pw / 2 + dx - 0.47) / 2 : q == 1 ? (dx + 0.47 + px + pw / 2) / 2 : dx", "q == 2 ? py + 2.1 : py", "q == 0 ? max(0.01, dx - 0.47 - px + pw / 2) : q == 1 ? max(0.01, px + pw / 2 - dx - 0.47) : 0.94", "q == 2 ? max(0.01, ph - (k < gk ? gb : 0) - 2.1) : ph - (k < gk ? gb : 0)", f"dk >= 0 ? 3 * ({n}) : 0", P(3), "k == dk"),
        box("q < 2 ? pw : 0.09", "q < 2 ? 0.11 : ph - 0.22", "fdp", ["q < 2 ? px : px + (q == 2 ? -1 : 1) * (pw / 2 - 0.045)", "q == 0 ? py : q == 1 ? py + ph - 0.11 : py + 0.11", "zp - 0.022 - fdp / 2"], "steel_", MID, let=P(4), count=f"4 * ({n})", moves=mv),
        box(0.08, "ph - 0.22", "fdp * 0.9", ["px - pw / 2 + pw * (q + 1) / (nm + 1)", "py + 0.11", "zp - 0.022 - fdp * 0.45"], "steel_", MID, let=P("nm"), count=f"min(400, ({n}) * nm)", when="k != dk || abs(px - pw / 2 + pw * (q + 1) / (nm + 1) - dx) > 0.55", moves=mv, hide="top bottom"), box("pw - 0.18", 0.07, "fdp * 0.8", ["px", "py + ph * (q + 1) / (nr + 1) - 0.035", "zp - 0.022 - fdp * 0.4"], "steel_", MID, let=P("nr"), count=f"({n}) * nr", when="k != dk || py + ph * (q + 1) / (nr + 1) > 2.3", moves=mv, hide="left right"),
        box("k == dk ? dx - 0.52 - px + pw / 2 : pw", 0.2, 0.004, ["k == dk ? (px - pw / 2 + dx - 0.52) / 2 : px", "py + 0.03", "zp + 0.0246"], "safety_yellow", ALL, let=P(1), count=f"stripes ? {n} : 0", when="kind != 0 || k == 1", moves=mv),
        box("max(0.01, px + pw / 2 - dx - 0.52)", 0.2, 0.004, ["(px + pw / 2 + dx + 0.52) / 2", "py + 0.03", "zp + 0.0246"], "safety_yellow", MID, let=P(1), count=f"stripes && dk >= 0 ? {n} : 0", when="k == dk", moves=mv),
        prism(0.003, [[0, 0], [0.12, 0], [0.32, 0.2], [0.2, 0.2]], ["dx + 0.55 + 0.4 * q", "py + 0.03", "zp + 0.028"], "black", NEAR, let=P("ns"), count=f"stripes && dk >= 0 ? min(480, ({n}) * ns) : 0", when="k == dk && dx + 0.92 + 0.4 * q < px + pw / 2", moves=mv),
        prism(0.003, [[0, 0], [0.12, 0], [0.32, 0.2], [0.2, 0.2]], ["px - pw / 2 + 0.03 + 0.4 * q", "py + 0.03", "zp + 0.028"], "black", NEAR, let=P("ns"), count=f"stripes ? min(480, ({n}) * ns) : 0", when="(kind != 0 || k == 1) && 0.4 * q + 0.36 < (k == dk ? dx - 0.52 - px + pw / 2 : pw)", moves=mv)])


def for_people(mv, holder, when):
    return when_(when, [box(0.9, 2.04, 0.045, ["dx", 0.09, 0.03], "steel_", ALL, moves=mv), box("i < 2 ? 0.05 : 1.0", "i < 2 ? 2.13 : 0.05", 0.09, ["dx + (i == 0 ? -0.485 : i == 1 ? 0.485 : 0)", "i < 2 ? 0.05 : 2.14", 0.015], "steel_", MID, count=3, moves=holder), box(0.13, 0.022, 0.13, ["dx + 0.35", 1.05, 0.03], "steel_brushed", NEAR, moves=mv), box(0.4, 0.5, 0.055, ["dx", 1.4, 0.03], "glass_smoke", NEAR, moves=mv), box(0.92, 0.04, 0.09, ["dx", 0.05, 0.015], "safety_yellow", NEAR, moves=holder)])


zg = "-wall / 2 - (kind == 1 ? 0.1 * np : 0.15) - 0.2"
hang = recipe("door_industrial", "Hangar door", M + "openings of 9 to 30 m by 4 to 12 m; two panels that fold up on belts, leaves of 3 to 6 m on parallel floor rails, or concertina leaves of 1 to 1.50 m; ribbed sheet on a frame of steel tube of 80 to 200 mm, a door of 90 cm by 2.10 m for people",
    ["w + 0.7", "h + 0.75", "wall + 1.6"],
    [W(10, 4, 36), H(5, 3.2, 14), WALL(0.25, 0.6), choice("kind", "Como abre", "How it opens", "lift", ("lift", "Dobra para cima", "Folds upwards"), ("slide", "Folhas de correr", "Sliding leaves"), ("fold", "Sanfonada", "Concertina")), length("leaf_w", "Largura de cada folha", "Width of each leaf", 2.5, 1.2, 6, step=0.1, when="kind == 1"), switch("lights_", "Faixa de vidro", "Band of glass", True), switch("door", "Porta para pessoas", "Door for people", True, "kind == 1 || kind == 0 && h > 4.9"), switch("stripes", "Faixas de aviso", "Warning stripes", True), stuff("skin", "Chapa", "Sheet", "sheet_blue", "sheet metal paint wood"), stuff("steel_", "Estrutura", "Frame", "machine_grey", "metal paint")],
    [box(0.36, "h", "wall + 0.16", [f"{side} * (w / 2 - 0.01)", 0, 0], "steel_", ALL, count=2, hide="bottom"), box("w + 0.34", 0.3, "wall + 0.16", [0, "h - 0.05", 0], "steel_", ALL),
     box("w + 0.3", 0.12, 0.12, [0, "h + (i == 0 ? 0.0 : 0.55)", zg], "steel_", MID, count=2), box("sqrt(gs * gs + 0.2)", 0.07, 0.07, ["-w / 2 + gs * (i + 0.5)", "h + 0.3", zg], "steel_", NEAR, count="ng", turn=[0, 0, "(i % 2 == 0 ? 1 : -1) * atan2(0.43, gs)"], hide="left right"), box(0.14, 0.12, f"abs({zg}) - wall / 2 + 0.05", [f"{side} * (w / 2 + 0.04)", "h + (i < 2 ? 0 : 0.0)", f"({zg} - wall / 2) / 2"], "steel_", MID, count=2),
     sheeted("0", "1", "upper", "kind == 0"), sheeted("1", "1", "lower", "kind == 0"), sheeted("u", "np", "leaf", "kind == 1"), sheeted("u", "np / 2", "left", "kind == 2"), sheeted("np - 1 - u", "np / 2", "right", "kind == 2"),
     for_people("wicket", "lower", "dk >= 0 && kind == 0"), for_people("side_door", None, "dk >= 0 && kind == 1"),
     when_("kind == 0", [cyl(0.05, "w - 0.5", [0, "h - 0.1 - (w - 0.5) / 2", "-wall / 2 - 0.32"], "steel_brushed", MID, turn=[0, 0, 90], hide="top bottom"), cyl(0.13, 0.14, ["-w / 2 + w * (i + 0.5) / nbelt", "h - 0.17", "-wall / 2 - 0.32"], "steel_", NEAR, count="nbelt", turn=[0, 0, 90]), box(0.06, 0.2, "wall * 0.5 + 0.3", ["-w / 2 + w * (i + 0.5) / nbelt + 0.13", "h - 0.18", "-wall * 0.25 - 0.2"], "steel_", NEAR, count="nbelt"), box(0.5, 0.4, 0.4, ["-w / 2 + 0.6", "h - 0.3", "-wall / 2 - 0.34"], "safety_yellow", MID, round=0.03),
         *[box(0.09, y1, 0.008, ["-w / 2 + w * (i + 0.5) / nbelt", y0, -0.09], "safety_yellow", MID, count="nbelt", moves=mv, hide="left right top bottom") for y0, y1, mv in ((0.03, "ih / 2 - 0.02", "lower"), ("0.03 + ih / 2", "ih / 2 - 0.02", "upper"))]]),
     when_("kind == 1", [box("iw", 0.03, 0.05, [0, 0, "-0.042 - 0.2 * i"], "steel_brushed", MID, count="np / 2", hide="bottom left right"), box("iw", 0.12, 0.05, [0, "ih - 0.02", "0.055 - 0.2 * i"], "steel_", MID, count="np / 2 + 1", hide="left right"), cyl(0.05, 0.04, ["-iw / 2 + iw * (floor(i / 2) + 0.5) / np + (i % 2 == 0 ? -1 : 1) * (pw / 2 - 0.4)", 0.03, "-0.042 - 0.2 * min(floor(i / 2), np - 1 - floor(i / 2))"], "iron_black", NEAR, count="2 * np", turn=[90, 0, 0], moves="leaf")]),
     when_("kind == 2", [box("iw", 0.1, 0.12, [0, "ih - 0.0", 0.01], "steel_", MID, hide="left right"), box("iw", 0.025, 0.07, [0, 0, 0.01], "steel_brushed", MID, hide="bottom left right")])],
    dict(iw="w - 0.38", ih="h - 0.06", np="kind == 0 ? 2 : kind == 1 ? 2 * clamp(round(iw / (2 * leaf_w)), 1, 6) : 4 * clamp(round(iw / 5), 1, 6)", pw="kind == 0 ? iw - 0.04 : kind == 1 ? iw / np + 0.06 : iw / np - 0.012", ph="kind == 0 ? ih / 2 - 0.02 : ih - 0.07", fdp="kind == 2 ? 0.05 : 0.1", nm="kind == 0 ? max(1, round(iw / 1.6)) - 1 : kind == 1 ? max(0, round(iw / np / 1.5) - 1) : 0", nr="kind == 0 ? max(1, round(ih / 3) - 1) : max(1, round(ih / 1.6) - 1)", gb="lights_ ? (kind == 0 ? clamp(ih * 0.2, 0.6, 1.3) : min(1.5, ih * 0.26)) : 0", gt="gb * 0.35", gk="kind == 0 ? 1 : np",
         dk="door && kind == 0 && ph > 2.35 ? 1 : door && kind == 1 ? 0 : -1", dx="kind == 0 ? iw * 0.28 : -iw / 2 + iw / np * 0.55", ng="2 * max(2, round(w / 1.6))", gs="w / ng", nbelt="max(2, round(w / 3))", ns="floor(pw / 0.4)"),
    cut=dict(w="w", h="h"), clear=dict(front="kind == 0 ? h / 2 : 1", back=1.2), over=2.2, loose=True,
    moving=[dict(id="upper", name=two("Porta", "Door"), kind="hinge", axis=[1, 0, 0], each="kind == 0 ? 1 : 0", at=[0, "0.02 + ih", -0.09], open=-80, seconds=8), dict(id="lower", name=two("Folha de baixo", "Lower panel"), kind="hinge", axis=[1, 0, 0], each="kind == 0 ? 1 : 0", at=[0, "0.02 + ih / 2", -0.09], open=160, seconds=8, on="upper", **{"with": "upper"}),
            dict(id="leaf", name=two("Folhas", "Leaves"), kind="slide", axis=[1, 0, 0], each="kind == 1 ? np : 0", open="(i < np / 2 ? -i : np - 1 - i) * iw / np", seconds=6), *[dict(id=id_, name=two(a, b), kind="fold", axis=[0, 1, 0], each="kind == 2 ? np / 2 : 0", at=[f"{s} * (-iw / 2 + iw / np * i)", 0, 0.01], width=f"{s} * iw / np", open=f"{s} * 80", seconds=6) for id_, a, b, s in (("left", "Lado esquerdo", "Left side", "1"), ("right", "Lado direito", "Right side", "-1"))],
            dict(id="wicket", name=two("Porta para pessoas", "Door for people"), kind="hinge", axis=[0, 1, 0], each="dk >= 0 && kind == 0 ? 1 : 0", at=["dx - 0.45", 0, 0.007], open=85, seconds=0.9, on="lower"), dict(id="side_door", name=two("Porta para pessoas", "Door for people"), kind="hinge", axis=[0, 1, 0], each="dk >= 0 && kind == 1 ? 1 : 0", at=["dx - 0.45", 0, 0.052], open=-85, seconds=0.9)],
    anchors=STAND(), facts=[fact("leaves", "Folhas", "Leaves", "np"), fact("clear", "Vão com tudo aberto", "Opening with all open", "kind == 0 ? iw : kind == 1 ? iw - 2 * iw / np : iw * 0.8", "m")])

if __name__ == "__main__":
    save(carved, iwan, monumental, moon, paper, round_, cave, hang)
