"""What the trees share: pieces of wood from one point to another, cards of leaves that look where they are told, and the parameters that every tree has. How a tree grows is told in tree_growth.py."""
from lib import *

chance = lambda k, a=0, b=1: f"({a} + ({b} - ({a})) * rand({k}))"
bow = lambda a, g, b, t: f"((1 - {t}) * (1 - {t}) * {a} + 2 * {t} * (1 - {t}) * {g} + {t} * {t} * {b})"  # a point of a curve from a to b, drawn towards g


def wood(x0, y0, z0, x1, y1, z1, r0, r1, material, levels, count=1, let=None, when=None, lap=0.25, **k):
    """A tapered piece from one point to another, `lap` of its radius longer at each end, so that a bend shows no gap."""
    own = {**(let or {}), "x0_": x0, "y0_": y0, "z0_": z0, "dx_": f"{x1} - x0_", "dy_": f"{y1} - y0_", "dz_": f"{z1} - z0_", "ra_": r0, "rb_": r1,
           "flat_": "sqrt(dx_ * dx_ + dz_ * dz_)", "dl_": f"max(0.002, sqrt(flat_ * flat_ + dy_ * dy_)) + {lap} * (ra_ + rb_)"}
    return cyl("ra_", "dl_", ["x0_ + dx_ / 2", "y0_ + dy_ / 2 - dl_ / 2", "z0_ + dz_ / 2"], material, levels, top="rb_", let=own, count=count, when=when, turn=["atan2(flat_, dy_)", "atan2(dx_, dz_)", 0], grain="y", **k)


def leaves(picture, m, long, wide, count, let, foot, az, el, roll, levels=NEAR, when=None):
    """Cards whose foot is at `foot` and whose tip points to the azimuth `az` (0 is +z, 90 is +x) at the elevation `el`, turned by `roll` about their
    own stem. The face that looks up is the lit one: from outside, tips that hang (below 0) or lean back over the crown (above 90) show it.
    `picture`: one of tools/make_leaves.py, without its crown_, or the common "clump"."""
    pose = dict(az_=az, el_=el, ro_=roll, ca_="cos(az_)", sa_="sin(az_)", ce_="cos(el_)", se_="sin(el_)", cr_="cos(ro_)", sr_="sin(ro_)", rx_="ca_ * cr_ + sa_ * se_ * sr_", ry_="0 - ce_ * sr_", rz_="ca_ * se_ * sr_ - sa_ * cr_")
    return part("card", m, levels, foot, size=[wide, long], let={**let, **pose}, count=count, when=when, picture=picture if picture in ("clump", "bush_fine") else f"crown_{picture}",
                turn=["atan2(ce_ * ca_, ca_ * se_ * cr_ + sa_ * sr_)", "atan2(0 - rz_, sqrt(rx_ * rx_ + ry_ * ry_))", "atan2(ry_, rx_)"])


def facing(el, az, spin="0"):
    """A card that looks `el` degrees up towards `az`, turned by `spin` in its own plane: (its sums, its turn). Its up is (yx, yy, yz)."""
    return dict(ce=f"cos({el})", se=f"sin({el})", ca=f"cos({az})", sa=f"sin({az})", cf=f"cos({spin})", sf=f"sin({spin})",
                xx="ca * cf - se * sa * sf", xy="ce * sf", xz="-sa * cf - se * ca * sf", yx="-se * sa * cf - ca * sf", yy="ce * cf", yz="sa * sf - se * ca * cf"), ["atan2(yz, ce * ca)", "atan2(-xz, sqrt(xx * xx + xy * xy))", "atan2(xy, xx)"]


H = lambda d, a, b: length("h", "Altura", "Height", d, a, b, "y", step=0.01)
W = lambda d, a, b: length("w", "Largura da copa", "Crown width", d, a, b, "r", step=0.01)
BOLE = lambda d, a, b: length("bole", "Altura do primeiro galho", "Height of the first limb", d, a, b, "y", at=[0, 0, 0], step=0.01)
AGE = lambda d=0.5: ratio("age", "Idade", "Age", d)
DENSE = lambda d=0.85, when=None: ratio("dense", "Folhagem", "Foliage", d, 0.3, 1, when=when)
LEAN = lambda d=0, top=15: angle("lean", "Inclinação", "Lean", d, 0, top)
LEAF = lambda d, when=None: stuff("leaf", "Folha", "Leaf", d, "crown", when)
FLOWER = lambda d, when=None: stuff("flower", "Flor", "Flower", d, "blossom", when)
BARK = lambda d: stuff("bark", "Casca", "Bark", d, "bark")
SEASON = lambda d, bloom=True: choice("season", "Estação", "Season", d, ("leaf", "Com folhas", "In leaf"), *([("bloom", "Florida", "In bloom")] if bloom else []), ("bare", "Sem folhas", "Bare"))


def lifted(parts, by):
    """The same parts, standing `by` higher."""
    return [{**p, "at": [p["at"][0], f"{p['at'][1]} + {by}", p["at"][2]]} for p in flat_list(parts)]


TRUNK = fact("trunk", "Diâmetro do tronco", "Trunk diameter", "2 * r0", "m")
SHADE = fact("shade", "Sombra ao meio-dia", "Shade at noon", "pi * w * w / 4", "m2")


def tree(id, en, source, params, made, let=None, parts=(), **more):
    own, body = made
    return recipe(id, en, source, ["w + 2 * abs(tan(lean)) * h" if any(p["id"] == "lean" for p in params) else "w", "h", "w"], params, [body, list(parts)], {**own, **(let or {})}, **{**dict(over="0.3 + 0.9 * cs", loose=True, below=0.06, facts=[TRUNK, SHADE]), **more})
