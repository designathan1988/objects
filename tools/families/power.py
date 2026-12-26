"""city.power, first half: the grid. Towers, lines, what stands in a substation, cabinets. Before them the kit that power2.py, water.py and
water2.py share: pipes with flanges and valves, handwheels, guard rails, ladders with cages, lattice towers, insulators.
Usage: python3 tools/families/power.py"""
import math

from parts import *

M = "Usual sizes: "
W = lambda d, lo, hi, pt="Largura", en="Width", axis="x", **k: length("w", pt, en, d, lo, hi, axis, **k)
D = lambda d, lo, hi, pt="Profundidade", en="Depth", **k: length("d", pt, en, d, lo, hi, "z", **k)
H = lambda d, lo, hi, pt="Altura", en="Height", **k: length("h", pt, en, d, lo, hi, "y", **k)
CONC = lambda d="concrete_fair", pt="Concreto", en="Concrete", id="conc", k="stone wall masonry", when=None: stuff(id, pt, en, d, k, when)
GUARD = lambda d="safety_yellow", when=None: stuff("guard", "Guarda-corpo", "Guard rail", d, "paint metal", when)
SKIN = lambda d="ceramic_brown", when=None: stuff("skin", "Isoladores", "Insulators", d, "ceramic glass", when)
LAY = dict(x=[0, 0, 90], y=None, z=[90, 0, 0])

# ------------------------------------------------------------------ the kit: rods, plates and struts


def rod(r, long, mid, axis, m, lv=MID, top=None, **k):
    """A round bar or a disc about its middle, along an axis."""
    return cyl(r, long, [mid[0], v(mid[1], f"-({long}) / 2"), mid[2]], m, lv, top, turn=LAY[axis], **k)


EIGHT = [[math.cos(math.radians(a * 45 + 22.5)), math.sin(math.radians(a * 45 + 22.5))] for a in range(8)]


def rod8(r, long, mid, axis, m, lv=MID, **k):
    """A thin pipe of eight flat sides about its middle: for many, a quarter of what a turned one costs."""
    return prism(long, [[f"({r}) * {a:.4f}", f"({r}) * {b:.4f}"] for a, b in EIGHT], mid, m, lv, turn=dict(x=[0, 90, 0], y=[90, 0, 0], z=None)[axis], **k)


FOURTEEN = [[math.cos(math.radians(a * 360 / 14)), math.sin(math.radians(a * 360 / 14))] for a in range(14)]


def disc(r, long, mid, axis, m, lv=MID, **k):
    """A flange, a cap or a collar about its middle: fourteen flat sides, a third of what a turned one costs."""
    return prism(long, [[f"({r}) * {a:.4f}", f"({r}) * {b:.4f}"] for a, b in FOURTEEN], mid, m, lv, turn=dict(x=[0, 90, 0], y=[90, 0, 0], z=None)[axis], **k)


def hoop(r, t, at, m, lv=MID, up=None, **k):
    """A ring round a vertical axis: `t` half its thickness across, `up` half its height."""
    u = t if up is None else up
    return lathe([[f"({r}) - {t}", f"-({u})"], [f"({r}) + {t}", f"-({u})"], [f"({r}) + {t}", u], [f"({r}) - {t}", u], [f"({r}) - {t}", f"-({u})"]], at, m, lv, **k)


def round_at(r, a, y="0", x="0", z="0"):
    """On a circle, `a` degrees from the front (+z) towards +x."""
    return [v(x, f"({r}) * sin({a})"), y, v(z, f"({r}) * cos({a})")]


def slab(points, h, y, m, lv=ALL, x=0, z=0, **k):
    """An outline (x, z), anticlockwise seen from above, raised by h from y."""
    return upright([[p[0], f"-({p[1]})", *p[2:]] for p in points], h, [x, y, z], m, lv, **k)


def strut(ends, count, wide, m, lv=ALL, thick=0.012, let=None, hide="top bottom front back", **k):
    """A flat steel from (x1, y1, z1) to (x2, y2, z2), four triangles: its two broad faces look away from the way it runs. `ends` are sums, `let` the ones before them."""
    own = dict(let or {}, **ends, dx="x2 - x1", dy="y2 - y1", dz="z2 - z1", dl="sqrt(dx * dx + dy * dy + dz * dz)")
    return box(thick, "dl", wide, ["(x1 + x2) / 2", "(y1 + y2) / 2 - dl / 2", "(z1 + z2) / 2"], m, lv, let=own, count=count, turn=["atan2(sqrt(dx * dx + dz * dz), dy)", "atan2(dx, dz)", 0], hide=hide, **k)


POST = dict(hide="top bottom")  # a square strut: all four sides
MAST = ["metal", "signal_orange", "alu_white"]


def lattice(n, y0, y1, b0, b1, wide=0.09, leg=0.16, m="metal", pick=None, towers="1", tx="0", lv=ALL, legs=True, flat_=0, levels=True, near=True):
    """A square lattice between two heights: n panels of crossed braces between four legs that lean from half width b0 to b1; the panels keep
    their proportions, so they grow shorter as it narrows. `towers`: how many, `tx`: where each stands (g tells them apart)."""
    way = f"pow(({b1}) / ({b0}), %s / ({n}))"
    wk = lambda k: f"({b0}) * " + way % k
    yk = lambda w, k: f"({y0}) + (({y1}) - ({y0})) * ({k}) / ({n})" if flat_ else f"({y0}) + (({y1}) - ({y0})) * (({b0}) - {w}) / (({b0}) - ({b1}))"
    base = lambda q: dict(g=f"floor(i / ({q} * ({n})))", j=f"i % ({q} * ({n}))", k=f"floor(j / {q})", wa=wk("k"), wb=wk("(k + 1)"), ya=yk("wa", "k"), yb=yk("wb", "k + 1"), tx_=tx)
    face = dict(c="cos(f * 90)", e="sin(f * 90)")
    kw = dict(pick=pick) if pick else {}
    x = dict(base(8), f="floor(j / 2) % 4", s="j % 2 == 0 ? 1 : -1", o=f"s * {wide / 6:.4f}", **face)
    ends = dict(x1="tx_ + s * wa * c + (wa + o) * e", y1="ya", z1="(wa + o) * c - s * wa * e", x2="tx_ - s * wb * c + (wb + o) * e", y2="yb", z2="(wb + o) * c + s * wb * e")
    out = [strut(ends, f"8 * ({n}) * ({towers})", wide, m, lv, let=x, **kw)]
    if near:  # the other side of each angle bar
        out.append(strut({**ends, "y1": f"ya + {wide / 2}", "y2": f"yb + {wide / 2}"}, f"8 * ({n}) * ({towers})", 0.012, m, NEAR, thick=round(wide * 0.7, 3), let=x, hide="top bottom left right", **kw))
    if levels:
        out.append(strut(dict(x1="tx_ - wb * c + wb * e", y1="yb", z1="wb * c + wb * e", x2="tx_ + wb * c + wb * e", y2="yb", z2="wb * c - wb * e"), f"4 * ({n}) * ({towers})", wide, m, MID, let=dict(base(4), f="j % 4", **face), **kw))
    if legs:
        out.append(strut(dict(x1="tx_ + wa * c", y1="ya", z1="wa * e", x2="tx_ + wb * c", y2="yb", z2="wb * e"), f"4 * ({n}) * ({towers})", leg, m, MID, thick=leg, let=dict(base(4), c="j % 2 * 2 - 1", e="j % 4 < 2 ? -1 : 1"), **POST, **kw))
        out.append(strut(dict(x1=f"tx_ + ({b0}) * c", y1=y0, z1=f"({b0}) * e", x2=f"tx_ + ({b1}) * c", y2=y1, z2=f"({b1}) * e"), f"4 * ({towers})", leg, m if isinstance(m, str) else m[:2], FAR, thick=leg, let=dict(g="floor(i / 4)", tx_=tx, c="(i % 2) * 2 - 1", e="(i % 4 < 2 ? -1 : 1)"), **POST, **({"pick": pick.split("?")[0] + "? 1 : 0"} if pick else {})))
    return out


# ------------------------------------------------------------------ the kit: pipes
def bolts(r, n, mid, axis, long, m="steel", size=0.034, many=None, let=None, lv=NEAR, **k):
    """n bolts round a circle, through a flange `long` thick. `many` flanges: k tells them apart, q the bolts."""
    a = f"((q + 0.5) * 360 / ({n}))"
    c, s = f"({r}) * cos({a})", f"({r}) * sin({a})"
    at = dict(x=[mid[0], v(mid[1], c), v(mid[2], s)], y=[v(mid[0], c), mid[1], v(mid[2], s)], z=[v(mid[0], c), v(mid[1], s), mid[2]])[axis]
    size_ = dict(x=[long, size, size], y=[size, long, size], z=[size, size, long])[axis]
    at[1] = v(at[1], f"-({size_[1]}) / 2")
    own = dict(k=f"floor(i / ({n}))", q=f"i % ({n})", **(let or {}))
    return box(*size_, at, m, lv, let=own, count=f"({n}) * ({many})" if many else n, **k)


def flange(r, mid, axis="x", m="metal", thick=0.07, n=10, many=None, let=None, lv=MID, bolt=0.034, make=disc, **k):
    """Two bolted flanges round a pipe of radius r, drawn as one disc with its bolts through."""
    own = dict(let=dict(k="i", **(let or {})), count=many) if many else (dict(let=let) if let else {})
    return [make(f"({r}) * 1.26 + 0.035", thick, mid, axis, m, lv, **own, **k), bolts(f"({r}) * 1.13 + 0.018", n, mid, axis, f"({thick}) + ({bolt}) * 1.5", many=many, let=let, size=bolt, **k)]


def mouth(r, mid, axis="x", way="1", thick=0.05, make=disc, lv=MID, **k):
    """The dark bore of a pipe that ends in a flange `thick` deep, on its outer face: `way` along the axis."""
    at = [v(q, f"({way}) * ({thick} / 2 + 0.001)") if a == axis else q for a, q in zip("xyz", mid)]
    return make(f"({r}) * 0.94", 0.004, at, axis, "shadow_gap", lv, **k)


RING = [(math.cos(math.radians(a * 22.5)), math.sin(math.radians(a * 22.5))) for a in range(16)]
FACE = dict(y=None, z=[90, 0, 0], x=[0, 0, 90])


def handwheel(r, at, m="safety_red", axis="y", thick=0.013, lv=MID, **k):
    """A wheel with four spokes and its hub, turning about `axis`."""
    ring = lambda step: [[f"({r}) * {c:.4f}", 0, f"({r}) * {s:.4f}"] for c, s in (RING + RING[:1])[::step]]
    spoke = lambda a: [[f"({r}) * {-RING[a][0]:.4f}", 0, f"({r}) * {-RING[a][1]:.4f}"], [f"({r}) * {RING[a][0]:.4f}", 0, f"({r}) * {RING[a][1]:.4f}"]]
    return [bar(thick, ring(1), at, m, NEAR, turn=FACE[axis], **k), *([bar(thick, ring(2), at, m, [1, lv[1]], turn=FACE[axis], **k)] if lv != NEAR else []), *[bar(thick * 0.8, spoke(a), at, m, lv, turn=FACE[axis], **k) for a in (0, 4)], rod(thick * 2.2, thick * 4, at, axis, "steel", NEAR, **k)]


def turning(id, pt, en, at, axis="y", open_=1080, seconds=4, each=1, **k):
    return dict(id=id, name=two(pt, en), kind="hinge", axis=dict(x=[1, 0, 0], y=[0, 1, 0], z=[0, 0, 1])[axis], each=each, at=at, open=open_, seconds=seconds, **k)


SHUT = dict(pt=["Fechar", "Abrir"], en=["Close", "Open"])


def gate_valve(r, at, m="paint", axis="x", moves="wheel", wheel="safety_red", make=disc, lv=ALL, far=False, **k):
    """A gate valve on a pipe of radius r: body, flanges, bonnet, yoke, stem and handwheel. Its height above the pipe's axis is 4.7 r + 0.16; the wheel turns about y through `at`; `far`: it keeps its flanges and wheel from afar."""
    x, y, z = at
    up, nut = lambda e: v(y, e), f"clamp(({r}) * 0.2, 0.012, 0.034)"
    end = lambda s: [v(x, f"{s} * ({r}) * 1.25") if axis == "x" else x, y, v(z, f"{s} * ({r}) * 1.25") if axis == "z" else z]
    return [rod(f"({r}) * 1.12", f"({r}) * 2.5", at, axis, m, lv, **k), flange(r, end("(-1)"), axis, m, thick=0.05, n=8, make=make, bolt=nut, lv=ALL if far else MID, **k), flange(r, end("1"), axis, m, thick=0.05, n=8, make=make, bolt=nut, lv=ALL if far else MID, **k), cyl(f"({r}) * 0.95", f"({r}) * 1.7", at, m, lv, top=f"({r}) * 0.72", **k), make(f"({r}) * 1.12", 0.05, [x, up(f"({r}) * 1.7 + 0.025"), z], "y", m, MID, **k), bolts(f"({r}) * 0.98", 8, [x, up(f"({r}) * 1.7 + 0.025"), z], "y", f"0.05 + {nut}", size=nut, **k),
            cyl(f"({r}) * 0.8", f"({r}) * 0.7", [x, up(f"({r}) * 1.7 + 0.05"), z], m, lv if far else MID, top=f"({r}) * 0.34", **k), *[box(f"({r}) * 0.14 + 0.012", f"({r}) * 1.7", f"({r}) * 0.2 + 0.012", [v(x, f"{s} * ({r}) * 0.36"), up(f"({r}) * 2.3 + 0.05"), z], m, NEAR, **k) for s in (-1, 1)], make(f"({r}) * 0.5 + 0.01", 0.04, [x, up(f"({r}) * 4 + 0.06"), z], "y", m, NEAR, **k), rod8(f"({r}) * 0.1 + 0.008", f"({r}) * 2.4 + 0.1", [x, up(f"({r}) * 3.5 + 0.1"), z], "y", "steel", lv if far else MID, **k), handwheel(f"({r}) * 1.05 + 0.05", [x, up(f"({r}) * 4.2 + 0.1"), z], wheel, thick=0.014, moves=moves, lv=lv if far else MID, **k)]


def dial(r, at, m="steel", moves=None, needle=40, lv=MID, many=None, let=None, **k):
    """A pressure gauge that looks to the front: case, white dial with its marks, needle. `at`: the middle of its face; `many`: how many, k tells them apart."""
    x, y, z = at
    one = dict(let=dict(k="i", **(let or {})), count=many) if many else dict(let=let)
    marks = dict(let=dict(k="floor(i / 10)", q="i % 10", **(let or {})), count=f"10 * ({many or 1})")
    fr = lambda dz: v(z, dz)
    return [rod(r, 0.035, [x, y, fr(-0.0175)], "z", m, lv, **one, **k), rod(f"({r}) * 0.88", 0.002, [x, y, fr(0.001)], "z", "sign_white", lv, **one, **k), box(f"({r}) * 0.035", f"({r}) * 0.16", 0.001, [v(x, f"({r}) * 0.72 * sin(q * 30 - 135)"), v(y, f"({r}) * 0.72 * cos(q * 30 - 135) - ({r}) * 0.08"), fr(0.0028)], ["sign_black", "safety_red"], NEAR, pick="q > 6 ? 1 : 0", turn=[0, 0, "135 - q * 30"], hide="back", **marks, **k),
            box(f"({r}) * 0.06", f"({r}) * 0.8", 0.002, [v(x, f"({r}) * 0.26 * sin({needle})"), v(y, f"({r}) * 0.26 * cos({needle}) - ({r}) * 0.4"), fr(0.0042)], "safety_red", NEAR, turn=[0, 0, f"-({needle})"], moves=moves, **one, **k), rod(f"({r}) * 0.1", 0.004, [x, y, fr(0.0055)], "z", "sign_black", NEAR, **one, **k)]


# ------------------------------------------------------------------ the kit: to walk and to climb
def rail(x0, z0, x1, z1, y, n, m="guard", toe=True, lv=ALL, when=None, foot_="0", **k):
    """A straight guard 1.10 m high from one point to another, over n spans: posts, two rails, a toe board (NR 12)."""
    w = dict(when=when, **k)
    x, z = f"lerp({x0}, {x1}, i / ({n}))", f"lerp({z0}, {z1}, i / ({n}))"
    out = [box(0.04, f"1.09 + {foot_}", 0.04, [x, v(y, f"-({foot_})"), z], m, MID, count=f"({n}) + 1", hide="top bottom", **w), tube(0.022, [[x0, v(y, 1.1), z0], [x1, v(y, 1.1), z1]], [0, 0, 0], m, lv, **w), bar(0.015, [[x0, v(y, 0.65), z0], [x1, v(y, 0.65), z1]], [0, 0, 0], m, lv, **w)]
    return out + ([sheet(0.005, [[x0, v(y, 0.01), z0], [x1, v(y, 0.01), z1], [x1, v(y, 0.16), z1], [x0, v(y, 0.16), z0]], [0, 0, 0], m, MID, **w)] if toe else [])


def rail_ring(r, y, n, m="guard", x="0", z="0", lv=ALL, when=None, toe=True, gap=None, **k):
    """The same guard on a circle. `gap`: (angle, degrees) of an opening, for the head of a stair."""
    w = dict(when=when, **k)
    at, wide = gap or ("0", "0")
    ring = lambda t, up, yy, lv_: lathe([[f"({r}) - {t}", f"-({up})"], [f"({r}) + {t}", f"-({up})"], [f"({r}) + {t}", up], [f"({r}) - {t}", up], [f"({r}) - {t}", f"-({up})"]], [x, v(y, yy), z], m, lv_, **(dict(sweep=f"360 - ({wide})", turn=[0, f"{at} - 90 + ({wide}) / 2", 0]) if gap else {}), **w)
    a = f"({at} + ({wide}) / 2 + (360 - ({wide})) * i / ({n}))"
    return [box(0.04, 1.09, 0.04, round_at(r, a, y, x, z), m, MID, count=f"({n}) + 1" if gap else n, turn=[0, a, 0], hide="top bottom", **w), ring(0.02, 0.02, 1.1, lv), ring(0.013, 0.013, 0.65, NEAR)] + ([ring(0.004, 0.075, 0.09, NEAR)] if toe else [])


HALF_CAGE = [[-0.3, 0.02], [-0.34, 0.34], [-0.17, 0.68], [0.17, 0.68], [0.34, 0.34], [0.3, 0.02]]


def ladder(at, y0, y1, yaw="0", m="metal", cage="1", above=1.05, when=None, out=0.2):
    """A fixed ladder 40 cm wide up a wall, 20 cm off it, rungs every 28 cm; over 3.50 m it has a cage from 2.20 m up. `at`: the point of the wall behind it, `yaw`: where it looks."""
    x, z = at
    w, t = dict(when=when), [0, yaw, 0]
    top = f"({y1}) + {above}"
    caged = f"({y1}) - ({y0}) > 3.5 && ({cage})"
    nr = f"clamp(floor((({y1}) - ({y0})) / 0.28), 1, 90)"  # on a chimney of 200 m nobody counts them
    nh = f"max(1, ceil(({top} - ({y0}) - 2.2) / 1.25))"
    cw = dict(when=f"({when}) && {caged}" if when else caged)
    parts = [bar(0.022, [[f"{sg} * 0.21", y0, out], [f"{sg} * 0.21", top, out]], [x, 0, z], m, ALL, turn=t, count=2, **w), box(0.4, 0.024, 0.024, [v(x, f"{out} * sin({yaw})"), f"({y0}) + (({y1}) - ({y0})) * (i + 0.7) / ({nr})", v(z, f"{out} * cos({yaw})")], m, MID, turn=t, count=nr, hide="left right bottom", **w),
             bar(0.014, [[f"{sx} * 0.21", 0, out], [f"{sx} * 0.21", 0, 0.004]], [x, f"({y0}) + 0.5 + (({y1}) - ({y0}) - 0.7) * floor(i / 2) / max(1, round((({y1}) - ({y0})) / 3))", z], m, MID, turn=t, count=f"2 * (max(1, round((({y1}) - ({y0})) / 3)) + 1)", **w),
             tube(0.028, [[a, 0, v(out, b)] for a, b in HALF_CAGE], [x, f"({y0}) + 2.2 + ({top} - ({y0}) - 2.25) * i / ({nh})", z], m, NEAR, turn=t, count=f"{nh} + 1", section="square", **cw), *[bar(0.012, [[a, f"({y0}) + 2.18", v(out, b)], [a, f"{top} - 0.03", v(out, b)]], [x, 0, z], m, ALL if q in (0, 2) else MID, turn=t, **cw) for q, (a, b) in enumerate(HALF_CAGE[1:5])]]
    return parts


def lamp_red(at):
    """An obstruction light on its little stand: `at` its foot. Lit while the switch `lit` is on."""
    x, y, z = at
    return [cyl(0.05, 0.16, at, "lacquer_graphite", MID, when="lit", round=0.006), cyl(0.085, 0.2, [x, v(y, 0.16), z], "led_red", ALL, when="lit", round=0.03)]


BEACON = switch("lit", "Luz de obstáculo", "Obstruction light", True)
red_light = lambda at, **k: dict(at=at, lumens=120, kelvin=1800, when="lit", **k)


def warning(at, size, yaw="0", m="sign_yellow", count=None, let=None, **k):
    """The electric risk sign: a triangle with its flash. `at`: the middle of its back."""
    x, y, z = at
    s = f"({size})"
    kw = dict(turn=[0, yaw, 0], count=count, let=let, **k)
    front = lambda e: [v(x, f"{e} * sin({yaw})"), y, v(z, f"{e} * cos({yaw})")]
    tri = lambda q: [[f"-{s} * {0.5 * q:.3f}", f"-{s} * {0.3 * q:.3f}"], [f"{s} * {0.5 * q:.3f}", f"-{s} * {0.3 * q:.3f}"], [0, f"{s} * {0.56 * q:.3f}"]]
    bolt = [[0.06, 0.25], [-0.03, 0.25], [-0.1, -0.01], [-0.015, -0.01], [-0.06, -0.24], [0.11, 0.07], [0.02, 0.07]]
    return [prism(0.004, tri(1), front(0.003), "sign_black", MID, **kw), prism(0.002, tri(0.84), front(0.006), m, MID, **kw), prism(0.002, [[f"{s} * {a}", f"{s} * {b}"] for a, b in bolt], front(0.008), "sign_black", NEAR, **kw)]


# ------------------------------------------------------------------ the kit: insulators


def drum(r, h, at, m, lv=MID, **k):
    """A short round of fourteen flat sides: a cap, a collar, a shed. A third of what a turned one costs."""
    return upright([[f"({r}) * {a:.4f}", f"({r}) * {b:.4f}"] for a, b in FOURTEEN], h, at, m, lv, **k)


def string(at, nd, count, let=None, m="skin", r=0.14, when=None, most=110):
    """Suspension strings: `nd` discs 146 mm apart that hang from `at` (k tells the strings apart), with the clamp that holds the wire.
    Where all the strings together would have more than `most` discs, each has as many as leave them within it."""
    x, y, z = at
    own, kw, few = let or {}, dict(when=when), f"min({nd}, floor({most} / max({count}, 1)))"
    long = f"0.146 * ({nd})"
    return [upright([[f"{r * a:.4f}", f"{r * b:.4f}"] for a, b in EIGHT], 0.05, [x, v(y, f"-0.18 - {long} * (q + 0.5) / {few}"), z], m, NEAR, let=dict(k=f"floor(i / {few})", q=f"i % {few}", **own), count=f"({count}) * {few}", **kw), box(0.05, f"{long} + 0.36", 0.05, [x, v(y, f"-{long} - 0.36"), z], "galvanised", NEAR, let=dict(k="i", **own), count=count, **kw),
            box(0.2, f"{long} + 0.2", 0.2, [x, v(y, f"-{long} - 0.2"), z], m, FROM_MID, let=dict(k="i", **own), count=count, hide="top bottom", **kw), box(0.3, 0.09, 0.08, [x, v(y, f"-{long} - 0.44"), z], "steel", MID, let=dict(k="i", **own), count=count, round=0.01, **kw)]


hang = lambda nd: f"(0.146 * ({nd}) + 0.4)"  # how far under the arm the wire runs


def post(r, h, at, ns, count="1", let=None, m="skin", fine=False, when=None, slim=False):
    """Post insulators h high with ns sheds, steel caps at both ends. `at`: the foot; k tells them apart. `fine`: turned sheds, for few; `slim`: core and caps of eight sides, for many."""
    x, y, z = at
    own, kw = let or {}, dict(when=when)
    one, each = dict(let=dict(k="i", **own), count=count), dict(let=dict(k=f"floor(i / ({ns}))", q=f"i % ({ns})", **own), count=f"({count}) * ({ns})")
    yq = v(y, f"0.08 + (({h}) - 0.2) * (q + 0.5) / ({ns})")
    shed = cyl(r, 0.04, [x, yq, z], m, NEAR, top=f"({r}) * 0.62", **each, **kw) if fine else drum(r, 0.03, [x, yq, z], m, NEAR, **each, **kw)
    round_ = (lambda r_, h_, p_, m_, lv_, **q_: rod8(r_, h_, [p_[0], v(p_[1], f"({h_}) / 2"), p_[2]], "y", m_, lv_, **q_)) if slim else drum
    return [round_(f"({r}) * 0.62", h, at, m, NEAR, **one, **kw), shed, cyl(f"({r}) * 0.88", h, at, m, [1, 1], **one, **kw), box(f"({r}) * 1.5", h, f"({r}) * 1.5", at, m, FAR, hide="bottom", **one, **kw), round_(f"({r}) * 0.8", 0.07, at, "galvanised", NEAR, **one, **kw), round_(f"({r}) * 0.8", 0.06, [x, v(y, f"({h}) - 0.06"), z], "galvanised", NEAR, **one, **kw)]


# ------------------------------------------------------------------ lattice towers of the high voltage
KV = choice("kv", "Tensão", "Voltage", "kv138", ("kv69", "69 kV", "69 kV"), ("kv138", "138 kV", "138 kV"), ("kv230", "230 kV", "230 kV"))
# shared by the towers and the line: discs in a string, distance between arms, the heights of waist, arms and top
TOWER = dict(nd="kv == 0 ? 5 : kv == 1 ? 9 : 14", sp="min(2.4 + nd * 0.25, h * 0.15)", yt="h - clamp(h * 0.09, 2.2, 4.5)", yw="yt - 2 * sp - 1.2", hw="clamp(h * 0.024, 0.5, 1.2)", ht="hw * 0.7", n1="clamp(round(yw / (hb + hw) / 1.15), 3, 6)", n2="4")
ARM_Y = "(yt - 1.1 - sp * a)"
HALF_Y = lambda y: f"lerp(hw, ht, (({y}) - yw) / (yt - yw))"


def arms(rows="3", reach="arm * (a == 1 ? 1 : 0.8)", blunt="0.05", up="0.9", towers="1", tx="0", when=None, m="metal", pick=None, lacing=True, y=ARM_Y):
    """The lattice arms of a tower: `rows` one over the other, on both sides; a counts from the top, s is the side. `blunt`: half the width of their ends."""
    kw = dict(when=when, **(dict(pick=pick) if pick else {}))
    base = lambda q: dict(b=f"floor(i / {q})", q=f"i % {q}", s=f"b % 2 == 0 ? 1 : -1", a=f"floor(b / 2) % ({rows})", g=f"floor(b / (2 * ({rows})))", tx_=tx, y_=y, r_=reach, hx=HALF_Y("y_"), hu=HALF_Y(f"y_ + {up}"), e_=blunt, u=f"q % 2 == 0 ? 1 : -1")
    total = f"2 * ({rows}) * ({towers})"
    chords = dict(x1="tx_ + u * (q < 2 ? hx : hu)", y1=f"y_ + (q < 2 ? 0 : {up})", z1="s * (q < 2 ? hx : hu)", x2="tx_ + u * e_", y2="y_ + (q < 2 ? 0 : 0.1)", z2="s * r_")
    out = [strut(chords, f"4 * {total}", 0.1, m, MID, thick=0.07, let=base(4), **POST, **kw), strut(chords, f"4 * {total}", 0.12, m, FAR, let=base(4), **kw)]
    if lacing:  # at a third and two thirds of the way: uprights and slants on both sides, a tie underneath
        low, high = lambda t: [f"lerp(u * hx, u * e_, {t})", "y_", f"s * lerp(hx, r_, {t})"], lambda t: [f"lerp(u * hu, u * e_, {t})", f"y_ + lerp({up}, 0.1, {t})", f"s * lerp(hu, r_, {t})"]
        t = "((floor(q / 2) % 2 + 1) / 3)"
        a, b = low(t), [f"q < 4 ? {p} : {r}" for p, r in zip(high(t), high(f"({t} - 1 / 3)"))]
        out += [strut(dict(x1=f"tx_ + {a[0]}", y1=a[1], z1=a[2], x2=f"tx_ + ({b[0]})", y2=b[1], z2=b[2]), f"8 * {total}", 0.06, m, MID, let=base(8), **kw), strut(dict(x1="tx_ - lerp(hx, e_, (q + 1) / 3)", y1="y_", z1="s * lerp(hx, r_, (q + 1) / 3)", x2="tx_ + lerp(hx, e_, (q + 1) / 3)", y2="y_", z2="z1"), f"2 * {total}", 0.012, m, MID, thick=0.06, let=base(2), hide="top bottom left right", **kw)]
    return out


BAND = "paint_on ? 1 + k % 2 : 0"
UPPER = "paint_on ? 1 + (k + n1) % 2 : 0"


def feet(size=0.9, high=0.35):
    return [box(size, high, size, [f"{sx} * hb", 0, f"{sz} * hb"], "concrete_fair", ALL, count=4, round=0.03, hide="bottom"), box(size * 0.6, 0.12, size * 0.6, [f"{sx} * hb", high - 0.002, f"{sz} * hb"], "concrete_fair", MID, count=4, taper=0.8, turn=[180, 0, 0], hide="top")]


def signs(y="2.6"):
    """The electric risk plate and the tower's number on a bar across the front face."""
    z = f"(lerp(hb, hw, {y} / yw) + 0.03)"
    return [box(f"2 * {z} - 0.08", 0.07, 0.03, [0, f"{y} - 0.035", z], "metal", MID, hide="left right"), box(0.5, 0.5, 0.008, [-0.4, f"{y} - 0.25", f"{z} + 0.022"], "sign_white", MID), warning([-0.4, f"{y} - 0.02", f"{z} + 0.026"], 0.42), box(0.44, 0.26, 0.008, [0.35, f"{y} - 0.13", f"{z} + 0.022"], "sign_black", MID), box(0.05, 0.13, 0.004, ["0.23 + 0.09 * i", f"{y} - 0.065", f"{z} + 0.028"], "sign_yellow", NEAR, count=4)]


def climbing():
    """Step bolts up one leg, and the wires that keep people off, 4 m up."""
    w = "lerp(hb, hw, yc / yw)"
    return [box(0.17, 0.02, 0.02, [f"lerp(hb, hw, yc / yw) + 0.07", "yc", f"lerp(hb, hw, yc / yw) - 0.02"], "steel", NEAR, let=dict(yc="4.6 + 0.4 * i"), count="min(24, floor((yw - 4.8) / 0.4))"),
            strut(dict(x1="-a_ * c + a_ * e", y1="yc", z1="a_ * c + a_ * e", x2="a_ * c + a_ * e", y2="yc", z2="a_ * c - a_ * e"), 12, 0.02, "galvanised", MID, thick=0.02, let=dict(f="i % 4", yc="3.7 + 0.18 * floor(i / 4)", a_=f"{w} + 0.12 + 0.13 * floor(i / 4)", c="cos(f * 90)", e="sin(f * 90)")), strut(dict(x1="u * a0", y1=3.62, z1="t * a0", x2="u * (a0 + 0.48)", y2=4.12, z2="t * (a0 + 0.48)"), 4, 0.05, "galvanised", MID, thick=0.05, let=dict(yc="3.7", a0=w, u=sx, t=sz), **POST)]


PAINT = switch("paint_on", "Pintura de sinalização aérea", "Aviation paint", False)
CABLES = switch("wires", "Trechos dos cabos", "Lengths of the wires", True)
PANEL = dict(w0="hb * pow(hw / hb, p_ / n1)", w1="hb * pow(hw / hb, (p_ + 1) / n1)", q0="0.3 + (yw - 0.3) * (hb - w0) / (hb - hw)", q1="0.3 + (yw - 0.3) * (hb - w1) / (hb - hw)")


def joints(size, most=5):
    """The bolted plates of the body: one where two braces cross in each panel of each face, two where the legs take them, on each face."""
    x = dict(p_="floor(i / 4)", **PANEL, t_="w0 / (w0 + w1)", wm="lerp(w0, w1, t_) + 0.03", c="cos(i * 90)", e="sin(i * 90)")
    leg = dict(p_="floor(i / 8)", s=sx, f="floor(i / 2) % 4", **PANEL, wj="w1 - 0.1", c="cos(f * 90)", e="sin(f * 90)")
    return [box(size, size, 0.02, ["wm * e", f"lerp(q0, q1, t_) - {size / 2}", "wm * c"], "metal", NEAR, let=x, count=f"4 * min(n1, {most})", turn=[0, "i * 90", 45]), box(size, size * 1.5, 0.018, [f"s * (wj - {size / 2 - 0.09}) * c + (w1 + 0.08) * e", f"q1 - {size * 0.75}", f"(w1 + 0.08) * c - s * (wj - {size / 2 - 0.09}) * e"], "metal", NEAR, let=leg, count=f"8 * min(n1, {most})", turn=[0, "f * 90", 0])]


def halved(m, width=0.06, many=2):
    """The short members that halve the long legs and braces of the lowest panels."""
    return strut(dict(x1="s * wa * c + wa * e", y1="ya", z1="wa * c - s * wa * e", x2="s * wd * c + wm * e", y2="ym", z2="wm * c - s * wd * e"), 8 * many, width, m, MID, pick="paint_on ? 1 + p_ % 2 : 0", let=dict(p_="floor(i / 8)", f="floor(i / 2) % 4", s=sx, **PANEL, wa="lerp(w0, w1, 0.5)", ya="(q0 + q1) / 2", t_="0.27", ym="lerp(q0, q1, t_)", wm="lerp(w0, w1, t_)", wd="w0 - (w0 + w1) * t_", c="cos(f * 90)", e="sin(f * 90)"))


def earthed(x="hb", z="hb"):
    """The copper wire that takes a leg to the earth electrode, on two opposite feet."""
    return tube(0.012, [[f"{sg} * ({x} + 0.02)", 1.1, f"{sg} * ({z} + 0.12)"], [f"{sg} * ({x} + 0.3)", 0.42, f"{sg} * ({z} + 0.3)"], [f"{sg} * ({x} + 0.47)", 0.3, f"{sg} * ({z} + 0.36)"], [f"{sg} * ({x} + 0.47)", 0, f"{sg} * ({z} + 0.36)"]], [0, 0, 0], "copper", NEAR, count=2)
SIX = dict(s_="i % 2 == 0 ? 1 : -1", a="floor(i / 2)", ay_=ARM_Y)
pylon = recipe("pylon", "Transmission tower", M + "lattice suspension tower of 24 to 60 m, base of 5 to 12 m, three levels of arms every 3.50 to 6 m, string of 5 discs at 69 kV, 9 at 138 kV and 14 at 230 kV (254 mm disc every 146 mm), vibration dampers about 1 m from the clamp, one earth wire at the peak, bolted plates at the joints, each tower earthed; concrete footing at each leg", ["w + 0.9", "h", "max(w + 0.9, reach + 0.2)"],
    [H(32, 24, 60), W(6.4, 4, 13, "Abertura da base", "Base width"), length("reach", "Envergadura dos braços", "Arm span", 9.6, 7, 18, "z"), choice("form", "Circuitos", "Circuits", "double", ("double", "Dois, três fases de cada lado", "Two, three phases a side"), ("single", "Um, fases alternadas", "One, staggered phases")), KV, CABLES, PAINT, BEACON, stuff("metal", "Aço", "Steel", "galvanised", "metal paint"), SKIN()],
    [feet(), lattice("n1", 0.3, "yw", "hb", "hw", m=MAST, pick=BAND), lattice("n2", "yw", "yt", "hw", "ht", 0.07, 0.13, m=MAST, pick=UPPER, near=False),
     # the bracing that halves the long legs of the two lowest panels
     halved(MAST), joints(0.26), earthed(),
     # the peak that carries the earth wire
     strut(dict(x1=f"{sx} * ht", y1="yt", z1=f"{sz} * ht", x2=f"{sx} * 0.05", y2="h", z2=f"{sz} * 0.05"), 4, 0.11, MAST, ALL, thick=0.11, pick="paint_on ? 1 + n1 % 2 : 0", **POST), strut(dict(x1="-a_ * c + a_ * e", y1="(yt + h) / 2", z1="a_ * c + a_ * e", x2="a_ * c + a_ * e", y2="(yt + h) / 2", z2="a_ * c - a_ * e"), 4, 0.06, "metal", MID, let=dict(a_="(ht + 0.05) / 2", c="cos(i * 90)", e="sin(i * 90)")), box(0.2, 0.1, 0.2, [0, "h - 0.1", 0], "metal", MID),
     arms(when="form == 0 || s == (a == 1 ? 1 : -1)", m=MAST, pick="paint_on ? 1 + a % 2 : 0"), string([0, "ay_ - 0.02", "s_ * (arm * (a == 1 ? 1 : 0.8) - 0.04)"], "nd", 6, dict(s_="k % 2 == 0 ? 1 : -1", a="floor(k / 2)", ay_=ARM_Y), when="form == 0 || s_ == (a == 1 ? 1 : -1)"),
     # a length of each conductor through its clamp, with the dampers that still the wind's hum, and of the earth wire over the peak
     on("wires", [bar(0.02, [[f"wl_ * {t}", f"-0.03 * wl_ * {t * t:.3f}", 0] for t in (-1, -0.5, 0, 0.5, 1)], [0, "ay_ - 0.146 * nd - 0.46", "s_ * (arm * (a == 1 ? 1 : 0.8) - 0.04)"], "alu_natural", MID, let=SIX, count=6, when="form == 0 || s_ == (a == 1 ? 1 : -1)"), bar(0.02, [["-wl_", "-0.03 * wl_", 0], [0, 0, 0], ["wl_", "-0.03 * wl_", 0]], [0, "ay_ - 0.146 * nd - 0.46", "s_ * (arm * (a == 1 ? 1 : 0.8) - 0.04)"], "alu_natural", FAR, let=SIX, count=6, when="form == 0 || s_ == (a == 1 ? 1 : -1)"),
        box(0.13, 0.07, 0.07, [f"(floor(i / 2) % 2 * 2 - 1) * 1.05 + {sx} * 0.17", "ay_ - 0.146 * nd - 0.553", "s_ * (arm * (a == 1 ? 1 : 0.8) - 0.04)"], "galvanised", NEAR, let=dict(SIX, a="floor(i / 8)", s_="floor(i / 4) % 2 == 0 ? 1 : -1"), count=24, when="form == 0 || s_ == (a == 1 ? 1 : -1)"), box(0.46, 0.014, 0.014, ["(i % 2 * 2 - 1) * 1.05", "ay_ - 0.146 * nd - 0.515", "s_ * (arm * (a == 1 ? 1 : 0.8) - 0.04)"], "steel", NEAR, let=dict(SIX, a="floor(i / 4)", s_="floor(i / 2) % 2 == 0 ? 1 : -1"), count=12, when="form == 0 || s_ == (a == 1 ? 1 : -1)"),
        bar(0.012, [["-wl_", "-0.02 * wl_", 0], [0, 0, 0], ["wl_", "-0.02 * wl_", 0]], [0, "h - 0.2", 0.12], "galvanised", MID), box(0.16, 0.12, 0.1, [0, "h - 0.27", 0.12], "steel", NEAR)]),
     signs(), climbing(), lamp_red([0, "h - 0.01", 0])],
    dict(hb="w / 2", arm="reach / 2", wl_="hb + 0.42", **TOWER), loose=True, over=0.4,
    lights=[red_light([0, "h + 0.4", 0])], anchors=[anchor("wire", "power", [0, "yt - 1.1 - sp - 0.146 * nd - 0.4", "i == 0 ? arm : -arm"], 0, count=2)], facts=[fact("phases", "Fases", "Phases", "form == 0 ? 6 : 3"), fact("low", "Altura do fio mais baixo na torre", "Height of the lowest wire at the tower", "yt - 1.1 - 2 * sp - 0.146 * nd - 0.4", "m"), fact("span", "Vão usual até a próxima torre", "Usual span to the next tower", "h * 9", "m")])

# the angle tower: heavy, its strings pulled out along both spans, a jumper from one to the other
TEN = dict(k_="k", s_="k % 2 == 0 ? 1 : -1", a="floor(k / 2) % 3", way="k < 6 ? 1 : -1", ay_=ARM_Y, ya_="bend / 2", px="way * 0.42", pz="s_ * arm * (a == 1 ? 1 : 0.86)", ux="way * cos(ya_)", uz="-sin(ya_)", tilt_="8")
along = lambda t: [f"px + ux * ({t}) * cos(8)", f"ay_ - ({t}) * sin(8)", f"pz + uz * ({t}) * cos(8)"]
STR = "(0.146 * nd + 0.35)"
JUMP = dict(s_="i % 2 == 0 ? 1 : -1", a="floor(i / 2)", ay_=ARM_Y, j_=f"{STR} * cos(bend / 2) * 0.99", zj=f"s_ * arm * (a == 1 ? 1 : 0.86) - {STR} * sin(bend / 2) * 0.99", dj="0.9 + 0.07 * nd")
corner_ = recipe("pylon_corner", "Angle tower", M + "tension tower for angles of 10 to 60 degrees, base 40 to 60% wider than that of the suspension tower, each phase dead-ended on both sides by horizontal strings and carried on by a jumper that keeps its clearance under the arm, two earth wires dead-ended on the horns; height of 22 to 45 m", ["w + 1.4", "h", "max(w + 1.4, reach + 0.6)"],
    [H(27, 22, 48), W(9, 6, 16, "Abertura da base", "Base width"), length("reach", "Envergadura dos braços", "Arm span", 10.4, 8, 18, "z"), angle("bend", "Ângulo da linha", "Line angle", 40, 0, 60), KV, PAINT, BEACON, stuff("metal", "Aço", "Steel", "galvanised", "metal paint"), SKIN("glass_green")],
    [feet(1.4, 0.5), lattice("n1", 0.45, "yw", "hb", "hw", 0.13, 0.24, m=MAST, pick=BAND), lattice("n2", "yw", "yt", "hw", "ht", 0.1, 0.18, m=MAST, pick=UPPER, near=False),
     halved(MAST, 0.09), joints(0.36, 2), earthed(),
     # a head with two horns for the earth wires, which end there on both sides and are joined by a jumper
     tube(0.013, [["way * 0.05", "h - 0.09", "s * arm * 0.52"], ["way * (0.05 + 0.4 * cos(bend / 2))", "h - 0.13", "s * arm * 0.52 - 0.4 * sin(bend / 2)"], ["way * (0.05 + 3 * cos(bend / 2))", "h - 0.36", "s * arm * 0.52 - 3 * sin(bend / 2)"]], [0, 0, 0], "galvanised", MID, let=dict(s=sz, way=sx), count=4), tube(0.028, [["way * (0.05 + 0.2 * cos(bend / 2))", "h - 0.105", "s * arm * 0.52 - 0.2 * sin(bend / 2)"], ["way * (0.05 + 0.6 * cos(bend / 2))", "h - 0.145", "s * arm * 0.52 - 0.6 * sin(bend / 2)"]], [0, 0, 0], "steel", NEAR, let=dict(s=sz, way=sx), count=4), bar(0.012, [["-0.05 - 0.6 * cos(bend / 2)", "h - 0.16", "s * arm * 0.52 - 0.6 * sin(bend / 2)"], ["-0.3", "h - 0.42", "s * arm * 0.52 + s * 0.16"], ["0.3", "h - 0.42", "s * arm * 0.52 + s * 0.16"], ["0.05 + 0.6 * cos(bend / 2)", "h - 0.16", "s * arm * 0.52 - 0.6 * sin(bend / 2)"]], [0, 0, 0], "galvanised", NEAR, let=dict(s=sg), count=2),
     strut(dict(x1=f"{sx} * ht", y1="yt", z1="s * ht", x2=f"{sx} * 0.07", y2="h", z2="s * arm * 0.52"), 4, 0.12, "metal", ALL, thick=0.12, let=dict(s=sz), **POST), strut(dict(x1=f"{sx} * ht", y1="yt - 1.1", z1="s * ht", x2=f"{sx} * 0.07", y2="h - 0.1", z2="s * arm * 0.52"), 4, 0.1, "metal", MID, thick=0.1, let=dict(s=sz), **POST), box(0.24, 0.12, 0.2, [0, "h - 0.13", f"{sg} * arm * 0.52"], "metal", MID, count=2), strut(dict(x1=f"{sx} * lerp(ht, 0.07, 0.45)", y1="lerp(yt, h, 0.45)", z1="s * lerp(ht, arm * 0.52, 0.45)", x2="x1", y2="lerp(yt - 1.1, h - 0.1, 0.45)", z2="z1"), 4, 0.07, "metal", MID, let=dict(s=sz)),
     arms(reach="arm * (a == 1 ? 1 : 0.86)", blunt="0.42", up="1.1", m=MAST, pick="paint_on ? 1 + a % 2 : 0"), box(0.98, 0.14, 0.12, [0, "ay_ - 0.02", "(i % 2 == 0 ? 1 : -1) * arm * (a == 1 ? 1 : 0.86)"], "metal", MID, let=dict(a="floor(i / 2)", ay_=ARM_Y), count=6),
     # twelve strings, their yoke and clamp, a stub of wire, the jumpers underneath
     prism(0.05, [[0.135 * a, 0.135 * b] for a, b in EIGHT], along("0.2 + 0.146 * q"), "skin", NEAR, let=dict(k="floor(i / nd)", q="i % nd", **TEN), count="nd > 9 ? 0 : 12 * nd", turn=[8, "atan2(ux, uz)", 0]),
     tube(0.1, [along(0.15), along("0.146 * nd + 0.15")], [0, 0, 0], "skin", [1, 1], let=dict(k="i", **TEN), count=12), strut({f"{c}{w}": e for w, t in ((1, 0), (2, STR)) for c, e in zip("xyz", along(t))}, 12, 0.22, "skin", FAR, thick=0.2, let=dict(k="i", **TEN), **POST), strut({f"{c}{w}": e for w, t in ((1, STR), (2, f"{STR} + 2.6")) for c, e in zip("xyz", along(t))}, 12, 0.05, "alu_natural", FAR, thick=0.05, let=dict(k="i", **TEN)), tube(0.1, [along(0.15), along("0.146 * nd + 0.15")], [0, 0, 0], "skin", NEAR, let=dict(k="i", **TEN), count="nd > 9 ? 12 : 0"), tube(0.02, [along(0), along(f"{STR} + 0.1"), along(f"{STR} + 2.6")], [0, 0, 0], "alu_natural", MID, let=dict(k="i", **TEN), count=12), box(0.12, 0.12, 0.3, [along(STR)[0], f"{along(STR)[1]} - 0.06", along(STR)[2]], "steel", MID, let=dict(k="i", **TEN), count=12, turn=[8, "atan2(ux, uz)", 0], round=0.02),
     bar(0.022, [[f"(j_ + 0.42) * {t}", f"ay_ - 0.02 * nd - 0.08 - (dj - 0.02 * nd - 0.08) * {1 - t * t:.4f}", f"zj + s_ * {0.1 * (1 - t * t):.4f}"] for t in (-1, -0.92, -0.75, -0.5, -0.25, 0, 0.25, 0.5, 0.75, 0.92, 1)], [0, 0, 0], "alu_natural", MID, let=JUMP, count=6),
     tube(0.025, [["-j_ - 0.42", "ay_ - 0.02 * nd - 0.08", "zj"], [0, "ay_ - dj", "zj + s_ * 0.1"], ["j_ + 0.42", "ay_ - 0.02 * nd - 0.08", "zj"]], [0, 0, 0], "alu_natural", FAR, let=JUMP, count=6),
     signs("3.0"), climbing(), lamp_red([0, "yt + 0.02", 0]), box(0.5, 0.06, 0.5, [0, "yt - 0.04", 0], "metal", MID, when="lit"), box("2 * ht", 0.08, 0.08, [0, "yt - 0.1", 0], "metal", MID, when="lit")],
    dict(hb="w / 2", arm="reach / 2", **{**TOWER, "n1": "clamp(round(yw / (hb + hw) / 1.15), 3, 5)", "n2": "3", "hw": "clamp(h * 0.04, 0.9, 1.8)", "yt": "h - 2.4"}), loose=True, over=2.6,
    lights=[red_light([0, "yt + 0.5", 0])], anchors=[anchor("wire", "power", ["i == 0 ? 4 : -4", "yt - 1.1 - sp", "arm - 1"], "i == 0 ? 90 : -90", count=2)], facts=[fact("bend", "Ângulo entre os vãos", "Angle between the spans", "180 - bend", "deg"), fact("strings", "Cadeias", "Strings", 12)])

# ------------------------------------------------------------------ a line: towers and what they carry
TX = "(g - spans / 2) * span"
WIRE = dict(g="floor(i / 8)", u="i % 8", s_="u % 2 == 0 ? 1 : -1", a="floor(u / 2)", top_="a == 3", xm="(g + 0.5 - spans / 2) * span", ay_=f"top_ ? h - 0.1 : {ARM_Y} - {hang('nd')}", zw="top_ ? 0 : s_ * (arm * (a == 1 ? 1 : 0.8) - 0.04)", dw="sag * span * (top_ ? 0.8 : 1)")


def conductor(ts, lv, r):
    return bar(r, [[f"span * {t - 0.5:.4g}", f"ay_ - dw * {4 * t * (1 - t):.4g}", 0] for t in ts], ["xm", 0, "zw"], "alu_natural", lv, let=WIRE, count="8 * spans", when="(form2 == 0 || top_ || s_ == (a == 1 ? 1 : -1)) && u < 7")


DAVIT = dict(g="floor(i / 6)", s_="i % 2 == 0 ? 1 : -1", a="floor(i / 2) % 3", ay_=ARM_Y, r_="arm * (a == 1 ? 1 : 0.8)")
line_ = recipe("power_line", "Transmission line", M + "tubular steel pole of 22 to 45 m, 60 cm to 1.40 m in diameter at the foot, spans of 60 to 200 m in urban areas and 300 to 450 m in the countryside, sag of 1.5 to 4% of the span, orange balls of 60 cm every 30 m on the shield wire", ["l + (hold == 2 ? 0.1 : 1.6)", "h", "max(reach + 0.2, hold == 1 ? h * 0.2 + 0.9 : 1.6)"],
    [length("l", "Comprimento da linha", "Line length", 90, 40, 360, "x"), H(30, 24, 48), length("reach", "Envergadura dos braços", "Arm span", 8.4, 6, 16, "z"), length("gap", "Vão máximo", "Longest span", 120, 60, 200, step=5, when="hold != 1"), number("sag", "Flecha dos cabos", "Sag", "ratio", "ratio", 0.03, 0.01, 0.06, 0.005), choice("hold", "Apoios", "Supports", "mono", ("mono", "Postes tubulares de aço", "Tubular steel poles"), ("lattice", "Torres treliçadas", "Lattice towers"), ("none", "Só os cabos", "Wires only")), choice("form2", "Circuitos", "Circuits", "double", ("double", "Dois", "Two"), ("single", "Um", "One")), KV, switch("balls", "Esferas de sinalização", "Marker balls", True), stuff("metal", "Aço", "Steel", "galvanised", "metal paint", "hold < 2"), SKIN(when="hold < 2")],
    [conductor([k / 14 for k in range(15)], MID, 0.022), conductor([0, 0.2, 0.5, 0.8, 1], FAR, 0.03), ball(0.3, ["(g + (q + 1) / (nb + 1) - spans / 2) * span", "h - 0.1 - sag * span * 0.8 * 4 * ((q + 1) / (nb + 1)) * (1 - (q + 1) / (nb + 1))", 0], ["signal_orange", "sign_white"], ALL, let=dict(g="floor(i / nb)", q="i % nb"), pick="i % 2", count="balls ? nb * spans : 0"),
     string([TX, "ay_ - 0.02", "s_ * (arm * (a == 1 ? 1 : 0.8) - 0.04)"], "nd", "6 * nt", dict(g="floor(k / 6)", s_="k % 2 == 0 ? 1 : -1", a="floor(k / 2) % 3", ay_=ARM_Y), when="form2 == 0 || s_ == (a == 1 ? 1 : -1)", most="(hold == 1 ? 90 : 110)"),
     # tubular poles: three lengths slipped into each other, arms that rise a little
     on("hold == 0", [cyl("r0 + 0.55", 0.5, [TX, 0, 0], "concrete_fair", ALL, let=dict(g="i"), count="nt", round=0.03), cyl("r0 + 0.2", 0.06, [TX, 0.5, 0], "metal", MID, let=dict(g="i"), count="nt"), bolts("r0 + 0.12", 8, [TX.replace("g", "k"), 0.56, 0], "y", 0.2, many="nt", size=0.05), cyl("lerp(r0, r1, q / 3) + 0.012 * (3 - q)", "(h - 0.5) / 3 + 0.03", [TX, "0.5 + (h - 0.53) * q / 3", 0], "metal", MID, top="lerp(r0, r1, (q + 1) / 3) + 0.012 * (3 - q)", let=dict(g="floor(i / 3)", q="i % 3"), count="3 * nt"), cyl("r0 + 0.02", "h - 0.5", [TX, 0.5, 0], "metal", FAR, top="r1", let=dict(g="i"), count="nt"),
        strut(dict(x1=TX, y1="ay_ + 0.05", z1="s_ * (r_ + 0.05)", x2=TX, y2="ay_ + 0.02 - r_ * 0.14", z2="s_ * r1 * 0.6"), "6 * nt", 0.27, "metal", MID, thick=0.27, taper=0.5, round=0.02, let=DAVIT, when="form2 == 0 || s_ == (a == 1 ? 1 : -1)", hide=""),
        box(0.05, 0.16, 0.12, [TX, "ay_ - 0.1", "s_ * (r_ - 0.04)"], "steel", NEAR, let=DAVIT, count="6 * nt", when="form2 == 0 || s_ == (a == 1 ? 1 : -1)"), box(0.3, 0.14, 0.12, [TX, "h - 0.17", 0], "steel", MID, let=dict(g="i"), count="nt"), box("2 * r1 + 0.02", 0.02, "2 * r1 + 0.02", [TX, "h - 0.03", 0], "metal", MID, let=dict(g="i"), count="nt"), box(0.03, 0.03, 0.16, [TX, "3.2 + 0.55 * (i % 10)", "(i % 2 == 0 ? 1 : -1) * (lerp(r0, r1, (3.2 + 0.55 * (i % 10)) / h) + 0.09)"], "steel", NEAR, let=dict(g="floor(i / 10)"), count="nt < 3 ? 10 * nt : 0"), strut(dict(x1=TX, y1="ay_ + 0.02 - r_ * 0.16", z1="0", x2=TX, y2="ay_ + 0.09", z2="s_ * r_"), "6 * nt", 0.2, "metal", FAR, thick=0.2, let=DAVIT, when="form2 == 0 || s_ == (a == 1 ? 1 : -1)", **POST), upright([[f"rc * {a:.4f}", f"rc * {b:.4f}"] for a, b in FOURTEEN], 0.34, [TX, "ay_ - r_ * 0.16 - 0.15", 0], "metal", MID, let=dict(g="floor(i / 3)", a="i % 3", ay_=ARM_Y, r_="arm * (a == 1 ? 1 : 0.8)", rc="lerp(r0, r1, (ay_ - r_ * 0.16) / h) + 0.06"), count="3 * nt"), box(0.02, 0.5, 0.5, [f"{TX} + r0 + 0.02", 2.4, 0], "sign_yellow", MID, let=dict(g="i"), count="nt")]),
     on("hold == 1", [lattice("n1", 0.3, "yw", "hb", "hw", towers="nt", tx=TX, near=False), lattice("n2", "yw", "yt", "hw", "ht", 0.07, 0.13, towers="nt", tx=TX, near=False, levels=False), arms(towers="nt", tx=TX, lacing=False, when="form2 == 0 || s == (a == 1 ? 1 : -1)"), strut(dict(x1=f"{TX} + {sx} * ht", y1="yt", z1="(i % 4 < 2 ? -1 : 1) * ht", x2=f"{TX} + {sx} * 0.05", y2="h", z2="(i % 4 < 2 ? -1 : 1) * 0.05"), "4 * nt", 0.11, "metal", ALL, thick=0.11, let=dict(g="floor(i / 4)"), **POST), box(0.9, 0.35, 0.9, [f"{TX} + {sx} * hb", 0, "(i % 4 < 2 ? -1 : 1) * hb"], "concrete_fair", MID, let=dict(g="floor(i / 4)"), count="4 * nt", hide="bottom")])],
    dict(spans="hold == 1 ? (l > 180 ? 2 : 1) : clamp(ceil(l / gap - 0.001), 1, 3)", span="l / spans", nt="hold == 2 ? 0 : spans + 1", hb="h * 0.1", arm="reach / 2", **{**TOWER, "n1": "3", "n2": "2"}, r0="clamp(h * 0.0165, 0.36, 0.75)", r1="r0 * 0.42", nb="clamp(round(span / 30) - 1, 1, 6)"), loose=True, over="h * 0.1 + 0.6",
    anchors=[anchor("ends", "power", ["(i - 0.5) * l", "yt - 1.1 - sp", "arm"], "i == 0 ? -90 : 90", count=2)], facts=[fact("spans", "Vãos", "Spans", "spans"), fact("span", "Comprimento de cada vão", "Length of each span", "span", "m"), fact("clear", "Altura livre no meio do vão", "Clear height at mid-span", f"yt - 1.1 - 2 * sp - {hang('nd')} - sag * span", "m")])

# ------------------------------------------------------------------ the substation
def fan(r, at, axis="z", moves="fans", count=None, let=None, m="lacquer_graphite", when=None, guard_="steel", way="1"):
    """An axial fan in its ring behind a guard: the blades turn about `axis` (y or z). `way`: 1 when the guard looks forward, -1 back."""
    own = lambda q=1: dict(let=dict(k="i" if q == 1 else f"floor(i / {q})", q="0" if q == 1 else f"i % {q}", **(let or {})), count=f"({count or 1}) * {q}", when=when)
    x, y, z = at
    wall_ = [[f"({r}) + 0.012", -0.09], [f"({r}) + 0.03", 0.09], [r, 0.09], [r, -0.09]]
    blade = box(f"({r}) * 1.84", f"({r}) * 0.3", 0.012, [x, v(y, f"-({r}) * 0.15"), z], m, MID, turn=[0, 22, "q * 90"], moves=moves, **own(2)) if axis == "z" else box(f"({r}) * 1.84", 0.012, f"({r}) * 0.3", [x, v(y, -0.006), z], m, MID, turn=[0, "q * 90", 0], moves=moves, **own(2))
    ring = [lathe(q, at, m, lv, turn=[90, 0, 0] if axis == "z" else None, **own()) for q, lv in ((wall_, NEAR), (wall_[:2], [1, 1]))]
    front = [x, y, v(z, f"({way}) * 0.1")] if axis == "z" else [x, v(y, 0.1), z]
    hoops = lathe([[f"({r}) * 0.6 + 0.005", 0], [f"({r}) * 0.6", 0.006], [f"({r}) * 0.6 - 0.005", 0]], front, guard_, NEAR, turn=[90, 0, 0] if axis == "z" else None, **own())
    bars = box(f"({r}) * 2.05", 0.008, 0.008, [front[0], v(front[1], -0.004), front[2]], guard_, NEAR, turn=[0, 0, "q * 60"] if axis == "z" else [0, "q * 60", 0], **own(3))
    return [ring, blade, rod8(f"({r}) * 0.2", 0.1, at, axis, m, MID, moves=moves, **own()), hoops, bars, rod8(f"({r}) + 0.02", 0.17, at, axis, "shadow_gap", FAR, **own())]


def fan14(r, at, count, let=None, moves="fans", way="1", m="lacquer_graphite", when=None):
    """The same fan, looking along z, in a ring of fourteen flat sides: a third of what the turned one costs, for banks of many."""
    x, y, z = at
    own = lambda q=1: dict(let=dict(k="i" if q == 1 else f"floor(i / {q})", q="0" if q == 1 else f"i % {q}", **(let or {})), count=f"({count}) * {q}", when=when)
    circle = lambda t: [[f"({r} + {t}) * {a:.4f}", f"({r} + {t}) * {b:.4f}"] for a, b in FOURTEEN]
    front = v(z, f"({way}) * 0.075")
    return [prism(0.14, circle(0.035), at, m, NEAR, holes=[circle(0.008)], **own()), rod8(f"({r}) + 0.03", 0.14, at, "z", "shadow_gap", FROM_MID, **own()), box(f"({r}) * 1.9", f"({r}) * 0.34", 0.012, [x, v(y, f"-({r}) * 0.17"), z], m, NEAR, turn=[0, 24, "q * 90"], moves=moves, **own(2)), rod8(f"({r}) * 0.24", 0.09, at, "z", m, NEAR, moves=moves, **own()),
            box(f"({r}) * 2.05", 0.008, 0.008, [x, v(y, -0.004), front], "steel", NEAR, turn=[0, 0, "q * 60"], **own(3)), rod8(f"({r}) * 0.3", 0.01, [x, y, front], "z", "steel", NEAR, **own())]


# banks of radiators: b the bank, s the side of the tank it stands on
FIN = dict(b="floor(i / (2 * nf))", s="floor(i / nf) % 2 == 0 ? 1 : -1", q="i % nf", xb="-tl / 2 + tl * (b + 0.5) / nb")
FANS = dict(b="floor(k / (2 * nv))", s="floor(k / nv) % 2 == 0 ? 1 : -1", u="nv == 1 ? 0 : (k % nv) * 2 - 1", xb="-tl / 2 + tl * (b + 0.5) / nb")
KTWO = dict(b="floor(i / 4)", s="floor(i / 2) % 2 == 0 ? 1 : -1", top_="i % 2", xb="-tl / 2 + tl * (b + 0.5) / nb")
PAINTED = lambda d="lacquer_sage", pt="Pintura", en="Paint", id="paint", when=None: stuff(id, pt, en, d, "paint metal", when)
HX = lambda k: f"tl * (-0.2 + 0.29 * {k})"  # the three high voltage bushings
transformer = recipe("substation_transformer", "Power transformer", M + "power transformer of 15 to 60 MVA, 138/13.8 kV: 5 to 9 m by 4 to 6 m by 4.50 to 6.50 m; radiators with fins every 5 to 10 cm on both long sides and fans of 60 cm; oil conservator above the highest point of the oil, joined to the tank by a pipe that rises to it through the gas relay, silica gel breather at a man's height; on-load tap changer with its drive box at the end; high-voltage bushings of 1.50 to 2.20 m, low-voltage ones of 40 to 50 cm. NBR 13231 (protection of substations against fire): basin with crushed stone under the whole machine, fire wall 30 cm higher than the conservator and 60 cm longer than the oil-filled parts at each end", ["w", "h", "d"],
    [W(7, 5.4, 11, "Comprimento", "Length"), D(5.2, 4.4, 7, "Largura", "Width"), H(5.6, 4.6, 7), switch("cool", "Ventiladores", "Cooling fans", True), switch("fire", "Parede corta-fogo", "Fire wall", True), switch("basin", "Bacia de contenção", "Oil basin", True), PAINTED("lacquer_sage", "Tanque e radiadores", "Tank and radiators"), SKIN(), CONC("concrete_fair", "Bacia e parede", "Basin and wall", when="basin || fire")],
    [on("basin", [box("w", 0.26, 0.2, [0, 0, f"{sg} * (d / 2 - 0.1)"], "conc", ALL, count=2, round=0.015, joined=True), box(0.2, 0.26, "d - 0.4", [f"{sg} * (w / 2 - 0.1)", 0, 0], "conc", ALL, count=2, round=0.015, joined=True, hide="front back"), box("w - 0.4", 0.14, "d - 0.4", [0, 0, 0], "gravel", ALL, hide="bottom left right front back", joined=True)]),
     # the fire wall behind, over the whole length of the basin and above the conservator, with the joints of its three pours
     on("fire", [box("w", "h * 0.92 - 0.08", 0.26, [0, 0, "-d / 2 + 0.13"], "conc", ALL, joined=True), box("w + 0.06", 0.08, 0.34, [0, "h * 0.92 - 0.08", "-d / 2 + 0.14"], "conc", MID, round=0.015), box("w", 0.01, 0.004, [0, "h * 0.92 * (i + 1) / 4", "-d / 2 + 0.262"], "shadow_gap", NEAR, count=3), box(0.01, "h * 0.92 - 0.1", 0.004, ["-w / 2 + w * (i + 1) / 4", 0, "-d / 2 + 0.262"], "shadow_gap", NEAR, count=3)]),
     # plinths, rails, wheels
     box("w - 1", 0.3, 0.4, [0, 0, f"zc + {sg} * td * 0.32"], "concrete_fair", ALL, count=2, round=0.012), box("w - 1", 0.12, 0.06, [0, 0.3, f"zc + {sg} * td * 0.32"], "steel", MID, count=2), rod8(0.14, 0.09, [f"{sx} * tl * 0.36", 0.55, f"zc + {sz} * td * 0.32"], "z", "lacquer_graphite", MID, count=4), box("tl * 0.86", 0.1, 0.14, [0, "y0 - 0.1", f"zc + {sg} * td * 0.32"], "paint", NEAR, count=2),
     # tank: ribs, rim, cover with its bolts, lugs to lift it by, manhole, the earth wires at two corners
     box("tl", "th", "td", [0, "y0", "zc"], "paint", ALL, round=0.02), box("0.05", "th - 0.12", "td + 0.14", ["-tl / 2 + 0.1 + (tl - 0.2) * i / nr", "y0 + 0.02", "zc"], "paint", MID, count="nr + 1"), box("tl + 0.14", 0.06, "td * 0.96", [0, "y0 + 0.3 + (th - 0.7) * i", "zc"], "paint", MID, count=2), box("tl + 0.22", 0.05, "td + 0.22", [0, "y1 - 0.05", "zc"], "paint", ALL, round=0.004), box("tl + 0.18", 0.05, "td + 0.18", [0, "y1 + 0.004", "zc"], "paint", MID, round=0.004),
     box(0.035, 0.14, 0.035, ["-tl / 2 - 0.02 + (tl + 0.04) * (i % 13 + 0.5) / 13", "y1 - 0.07", "zc + (i < 13 ? -1 : 1) * (td / 2 + 0.085)"], "steel", NEAR, count=26), box(0.06, 0.24, 0.12, [f"{sx} * (tl / 2 - 0.2)", "y1 - 0.34", f"zc + {sz} * (td / 2 + 0.06)"], "paint", NEAR, count=4), drum(0.24, 0.07, ["tl * 0.24", "y1 + 0.05", "zc - td * 0.04"], "paint", NEAR), tube(0.01, [[f"{sg} * (tl / 2 + 0.02)", 0.86, "zc + td / 2 - 0.1"], [f"{sg} * (tl / 2 + 0.12)", 0.6, "zc + td / 2 - 0.1"], [f"{sg} * (tl / 2 + 0.12)", 0.1, "zc + td / 2 - 0.1"]], [0, 0, 0], "copper", NEAR, count=2, section="square"),
     # radiators on both long sides, their headers with a valve at the top and the bottom of each, their fans
     box(0.022, "rh", "rd", ["xb - bw / 2 + bw * (q + 0.5) / nf", "yr", "zc + s * (td / 2 + 0.24 + rd / 2)"], "paint", NEAR, let=FIN, count="2 * nb * nf", hide="bottom"), box("bw / 13", "rh", "rd", ["xb - bw / 2 + bw * (q + 0.5) / 6", "yr", "zc + s * (td / 2 + 0.24 + rd / 2)"], "paint", [1, 1], let=dict(b="floor(i / 12)", s="floor(i / 6) % 2 == 0 ? 1 : -1", q="i % 6", xb="-tl / 2 + tl * (b + 0.5) / nb"), count="12 * nb", hide="bottom"), box("bw / 7", "rh", "rd", ["-tl / 2 + tl * (floor(i / 8) + 0.5) / nb + bw * (i % 4 - 1.5) / 4", "yr", "zc + (floor(i / 4) % 2 == 0 ? 1 : -1) * (td / 2 + 0.24 + rd / 2)"], "paint", FAR, count="8 * nb", hide="bottom"),
     rod8(0.06, "bw + 0.04", ["xb", "yr + 0.1 + top_ * (rh - 0.2)", "zc + s * (td / 2 + 0.24)"], "x", "paint", MID, let=KTWO, count="4 * nb"), rod8(0.05, 0.26, ["xb", "yr + 0.1 + top_ * (rh - 0.2)", "zc + s * (td / 2 + 0.12)"], "z", "paint", MID, let=KTWO, count="4 * nb"), box(0.17, 0.17, 0.05, ["xb", "yr + 0.015 + top_ * (rh - 0.2)", "zc + s * (td / 2 + 0.1)"], "steel", NEAR, let=KTWO, count="nb > 3 ? 0 : 4 * nb"), box(0.024, 0.05, 0.14, ["xb + 0.1", "yr + 0.1 + top_ * (rh - 0.2)", "zc + s * (td / 2 + 0.12)"], "safety_red", NEAR, let=KTWO, count="nb > 3 ? 0 : 4 * nb"),
     on("cool", [fan14("rf", ["xb + u * (rf + 0.06)", "yr + rh * 0.3", "zc + s * (td / 2 + 0.33 + rd)"], "2 * nb * nv", FANS, way="s"), box("bw * 0.96", "0.05", "0.05", ["xb", "yr + rh * 0.3 + (i % 2 == 0 ? -1 : 1) * (rf + 0.06) - 0.025", "zc + s * (td / 2 + 0.24 + rd + 0.03)"], "galvanised", NEAR, let=dict(b="floor(i / 4)", s="i % 4 < 2 ? 1 : -1", xb="-tl / 2 + tl * (b + 0.5) / nb"), count="4 * nb")]),
     # high voltage: turrets with the box of their current transformers, porcelain, head and terminal; the neutral beside them; low voltage behind
     drum(0.25, 0.42, [HX("i"), "y1 + 0.05", "zc + td * 0.24"], "paint", MID, count=3), drum(0.31, 0.05, [HX("i"), "y1 + 0.45", "zc + td * 0.24"], "paint", MID, count=3), box(0.2, 0.18, 0.12, [HX("i"), "y1 + 0.16", "zc + td * 0.24 + 0.28"], "paint", NEAR, count=3), post(0.17, "hb", [HX("k"), "y1 + 0.5", "zc + td * 0.24"], "nsh", 3), drum(0.12, 0.2, [HX("i"), "y1 + 0.5 + hb", "zc + td * 0.24"], "alu_natural", MID, count=3), rod8(0.028, 0.12, [HX("i"), "h - 0.06", "zc + td * 0.24"], "y", "alu_natural", MID, count=3), box(0.16, 0.07, 0.016, [HX("i"), "h - 0.08", "zc + td * 0.24"], "alu_natural", NEAR, count=3),
     post(0.1, 0.5, ["tl * 0.42 - tl * 0.12 * k", "y1 + 0.054", "zc - td * 0.3"], 3, 4), box(0.07, 0.16, 0.02, ["tl * 0.42 - tl * 0.12 * i", "y1 + 0.55", "zc - td * 0.3"], "copper", MID, count=4),
     # the oil conservator across the left end on its two brackets, with the level gauge; the pipe that rises to it through the gas relay and its valves
     rod("rc", "lc", ["xk", "yc", "zc"], "z", "paint", ALL), disc("rc + 0.035", 0.05, ["xk", "yc", f"zc + {sg} * (lc / 2 - 0.03)"], "z", "paint", MID, count=2), bolts("rc + 0.005", 12, ["xk", "yc", "zc + lc / 2 - 0.03"], "z", 0.09, size=0.026), box(0.14, "yc - y1 - rc * 0.7", 0.1, ["xk + 0.16", "y1 + 0.05", f"zc + {sg} * lc * 0.26"], "paint", ALL, count=2), strut(dict(x1="-tl / 2 - 0.01", y1="y1 - 0.5", z1=f"zc + {sg} * lc * 0.26", x2="xk - rc * 0.5", y2="yc - rc * 0.6", z2="z1"), 2, 0.09, "paint", MID, thick=0.09, **POST), rod(0.13, 0.03, ["xk", "yc", "zc + lc / 2 + 0.012"], "z", "sign_white", MID), box(0.02, 0.16, 0.012, ["xk", "yc - 0.07", "zc + lc / 2 + 0.03"], "safety_red", NEAR, turn=[0, 0, 40]),
     tube(0.045, [["xk + rc * 0.5", "yc - rc * 0.8", "zc - lc * 0.12"], ["xk + rc * 0.5", "y1 + 0.42", "zc - lc * 0.12"], ["-tl / 2 + 0.95", "y1 + 0.34", "zc - lc * 0.12"], ["-tl / 2 + 0.95", "y1 + 0.03", "zc - lc * 0.12"]], [0, 0, 0], "paint", MID, section="square"), box(0.2, 0.2, 0.18, ["-tl / 2 + 0.66", "y1 + 0.28", "zc - lc * 0.12"], "lacquer_graphite", MID, round=0.015), box(0.1, 0.1, 0.004, ["-tl / 2 + 0.66", "y1 + 0.33", "zc - lc * 0.12 + 0.092"], "lens_amber", NEAR), box(0.04, 0.17, 0.17, ["-tl / 2 + 0.66 + (i - 0.5) * 0.3", "y1 + 0.29", "zc - lc * 0.12"], "steel", NEAR, count=2),
     # its breather with the silica gel, within reach
     tube(0.018, [["xk", "yc + rc * 0.7", "zc + lc / 2"], ["xk", "yc + rc * 0.7", "zc + lc / 2 + 0.1"], ["xk - 0.1", "yc - rc", "zc + td / 2 - 0.12"], ["xk - 0.1", 1.75, "zc + td / 2 - 0.12"]], [0, 0, 0], "paint", MID, section="square"), drum(0.06, 0.26, ["xk - 0.1", 1.47, "zc + td / 2 - 0.12"], "lens_amber", MID), drum(0.07, 0.03, ["xk - 0.1", "1.45 + 0.27 * i", "zc + td / 2 - 0.12"], "steel", NEAR, count=2),
     # the tap changer: its head on the cover, its drive box at the left end and the shaft from one to the other
     drum(0.25, 0.2, ["-tl / 2 + 0.6", "y1 + 0.05", "zc + td * 0.26"], "paint", MID), rod8(0.02, "0.42 - (xk + tl / 2)", ["(-tl / 2 + 0.36 + xk - 0.06) / 2", "y1 + 0.16", "zc + td * 0.26"], "x", "steel", NEAR), box(0.12, 0.14, 0.12, ["xk - 0.12", "y1 + 0.09", "zc + td * 0.26"], "steel", NEAR), rod8(0.02, "y1 - 1.68", ["xk - 0.12", "(y1 + 1.86) / 2", "zc + td * 0.1"], "y", "steel", NEAR), box(0.26, 0.8, 0.44, ["xk - 0.16", 0.95, "zc + td * 0.02"], "paint", MID, round=0.012), box(0.012, 0.7, 0.36, ["xk - 0.296", 1.0, "zc + td * 0.02"], "paint", NEAR, round=0.004), box(0.006, 0.09, 0.14, ["xk - 0.304", 1.5, "zc + td * 0.02"], "glass_smoke", NEAR), box("0.05 - (xk + tl / 2)", 0.06, 0.3, ["(-tl / 2 + xk - 0.03) / 2", "1.0 + 0.6 * i", "zc + td * 0.02"], "paint", NEAR, count=2),
     # the control box with its door, dials above it, nameplate and drain valve, the ladder beside it
     box(0.42, 1.24, "cd", ["tl / 2 + 0.3", 0.95, "zd"], "paint", ALL, round=0.008), box(0.02, 1.16, "cd - 0.06", ["tl / 2 + 0.515", 0.99, "zd"], "plastic_white", MID), box(0.03, 1.2, "cd - 0.02", ["tl / 2 + 0.54", 0.97, "zd"], "paint", ALL, round=0.006, moves="door"), box(0.03, 0.2, 0.03, ["tl / 2 + 0.57", 1.5, "zd + cd / 2 - 0.12"], "steel", NEAR, moves="door", round=0.006), warning(["tl / 2 + 0.556", 1.8, "zd - 0.05"], 0.3, "90", moves="door"), box(0.03, 0.1, "(cd - 0.2) / 5 - 0.01", ["tl / 2 + 0.52", "1.16 + 0.3 * floor(i / 5)", "zd - cd / 2 + 0.1 + (cd - 0.2) * (i % 5 + 0.5) / 5"], ["plastic_grey", "plastic_black", "lacquer_blue"], NEAR, count=15), box(0.02, 0.03, "cd - 0.16", ["tl / 2 + 0.52", "1.08 + 0.3 * i", "zd"], "plastic_grey", NEAR, count=3),
     disc(0.11, 0.05, ["tl / 2 + 0.05", 2.42, "zd + 0.15 - 0.3 * i"], "x", "steel", MID, count="th > 1.95 ? 2 : 0"), disc(0.095, 0.004, ["tl / 2 + 0.078", 2.42, "zd + 0.15 - 0.3 * i"], "x", "sign_white", MID, count="th > 1.95 ? 2 : 0"), box(0.003, 0.09, 0.007, ["tl / 2 + 0.082", 2.4, "zd + 0.15 - 0.3 * i"], "safety_red", NEAR, count="th > 1.95 ? 2 : 0", turn=["40 - 70 * i", 0, 0]), tube(0.02, [["tl / 2 + 0.3", 0.95, "zd - 0.18 + 0.18 * i"], ["tl / 2 + 0.3", 0.12, "zd - 0.18 + 0.18 * i"]], [0, 0, 0], "plastic_black", MID, count=3, section="square"), ladder(["tl / 2 + 0.03", "zc + td / 2 - 0.3"], "0.14", "y1", "90", "galvanised", above=0.5), box(0.01, 0.2, 0.3, ["tl / 2 + 0.076", "y1 - 0.42", "zc + td / 2 - 0.85"], "steel_brushed", NEAR), rod8(0.05, 0.3, ["tl / 2 + 0.12", "y0 + 0.12", "zc - td / 2 + 0.16"], "x", "steel", NEAR), handwheel(0.08, ["tl / 2 + 0.2", "y0 + 0.24", "zc - td / 2 + 0.16"], axis="y", thick=0.008, lv=NEAR)],
    dict(zc="fire ? 0.12 : 0", tl="w - 2.7", td="(d - 0.7) * 0.36", y0="0.7", hb="clamp(h * 0.34, 1.5, 2.3) - 0.2", y1="h - hb - 0.82", th="y1 - y0", nr="max(3, round(tl / 0.7))", nb="clamp(round(tl / 1.9), 2, 4)", nv="nb > 2 ? 1 : 2", bw="min(tl / nb - 0.16, 1.7)", nf="floor(clamp(bw / 0.095, 8, min(16, 48 / nb)))", rd="(d - 0.7 - td) / 2 - 0.5 - (fire ? 0.16 : 0)", rh="th * 0.92", yr="y0 - 0.06", rf="min(0.34, bw * (nv == 2 ? 0.2 : 0.3))", nsh="round(hb / 0.14)", rc="clamp(h * 0.066, 0.3, 0.44)", lc="td + 0.6", xk="-tl / 2 - 0.06", yc="y1 + rc + 0.52", cd="min(0.85, td * 0.52)", zd="zc - td / 2 + cd / 2 + 0.06"), loose=True, over=0.05,
    moving=[dict(id="fans", name=two("Ventiladores", "Fans"), kind="hinge", loop=True, axis=[0, 0, 1], each="cool ? 2 * nb * nv : 0", at=["-tl / 2 + tl * (floor(i / (2 * nv)) + 0.5) / nb + (nv == 1 ? 0 : (i % nv) * 2 - 1) * (rf + 0.06)", "yr + rh * 0.3", 0], open=360, seconds=0.8), dict(id="door", name=two("Porta do painel", "Panel door"), kind="hinge", axis=[0, 1, 0], each=1, at=["tl / 2 + 0.525", 0, "zd - cd / 2 + 0.01"], open=105, seconds=1.2)],
    anchors=[anchor("panel", "hand", ["tl / 2 + 0.6", 1.5, "zd"], -90), anchor("line", "power", [HX("i"), "h", "zc + td * 0.24"], 0, count=3), anchor("feeders", "power", ["tl * 0.24", "y1 + 0.7", "zc - td * 0.3"], 180)], facts=[fact("power", "Potência (MVA)", "Power (MVA)", "round(tl * td * th * 3.2)"), fact("oil", "Óleo (litros)", "Oil (litres)", "round(tl * td * th * 720 / 100) * 100"), fact("fins", "Aletas", "Fins", "2 * nb * nf")])

PX = "(k - 1) * ps"
breaker = recipe("switchgear", "Circuit breaker", M + "SF6 gas circuit breaker of 145 kV: three poles every 1.70 to 2.50 m, porcelain column of 1.20 to 1.60 m under the chamber of 1.20 to 1.50 m, structure of 2 to 2.50 m, total height of 4.60 to 6.50 m; one spring drive in a cabinet 1 m above the ground that moves the three poles through a rod, SF6 pipe and density gauge common to the three; current enters under the chamber and leaves at its top", ["w", "h", "form == 0 ? 1.24 : d"],
    [W(4.4, 3.2, 8, "Largura dos três polos", "Width of the three poles"), H(5.4, 4.6, 7.5), D(1.3, 1, 3.4, "Comprimento da câmara", "Chamber length", when="form == 1"), choice("form", "Câmaras", "Chambers", "one", ("one", "Uma por polo, de pé", "One a pole, upright"), ("two", "Duas por polo, em T", "Two a pole, T-shaped")), switch("closed", "Indicador de ligado", "Closed indicator", True), SKIN("ceramic_brown"), METAL("galvanised", "Estrutura", "Frame"), PAINTED("alu_white", "Armário", "Drive box")],
    [box(0.62, 0.3, 0.62, ["(i * 2 - 1) * lx", 0, 0], "concrete_fair", ALL, count=2, round=0.015, hide="bottom"), box(0.42, 0.025, 0.42, ["(i * 2 - 1) * lx", 0.3, 0], "metal", MID, count=2), box(0.2, "hf - 0.325", 0.2, ["(i * 2 - 1) * lx", 0.325, 0], "metal", ALL, count=2, hide="top bottom", round=0.01), prism(0.014, [[0, 0], [0.12, 0], [0, 0.26]], ["(i < 4 ? -1 : 1) * lx + 0.1 * cos(i * 90)", 0.325, "-0.1 * sin(i * 90)"], "metal", NEAR, count=8, turn=[0, "i * 90", 0]), box(0.035, 0.08, 0.035, [f"(i < 4 ? -1 : 1) * lx + {sx} * 0.16", 0.325, "(i % 4 < 2 ? -1 : 1) * 0.16"], "steel", NEAR, count=8),
     box("w - 0.5", 0.26, 0.22, [0, "hf", 0], "metal", ALL, round=0.008), box("w - 0.52", 0.02, 0.3, [0, "hf + 0.26 * i - 0.02 * i", 0], "metal", MID, count=2), bar(0.03, [["(i * 2 - 1) * lx", "hf - 0.7", 0], ["(i * 2 - 1) * (lx - 0.6)", "hf", 0]], [0, 0, 0], "metal", MID, count=2),
     # the poles: crank case, column, chamber
     box(0.36, 0.2, 0.36, ["(i - 1) * ps", "hf + 0.26", 0], "alu_natural", ALL, count=3, round=0.03), drum(0.2, 0.05, ["(i - 1) * ps", "hf + 0.46", 0], "alu_natural", MID, count=3), post(0.15, "hs", [PX, "hf + 0.5", 0], "n1", 3),
     on("form == 0", [cyl(0.21, 0.24, ["(i - 1) * ps", "hf + 0.5 + hs", 0], "alu_natural", ALL, count=3), post(0.18, "hc", [PX, "hf + 0.74 + hs", 0], "n2", 3), cyl(0.2, 0.12, ["(i - 1) * ps", "h - 0.12", 0], "alu_natural", MID, count=3, round=0.03), box(0.1, 0.03, 0.5, ["(floor(i / 2) - 1) * ps", "i % 2 == 0 ? hf + 0.6 + hs : h - 0.09", "i % 2 == 0 ? 0.36 : -0.36"], "alu_natural", MID, count=6), cyl(0.012, 0.05, ["(floor(i / 4) - 1) * ps + (i % 2 == 0 ? -0.025 : 0.025)", "(i % 4 < 2 ? hf + 0.6 + hs : h - 0.09) + 0.005", "(i % 4 < 2 ? 1 : -1) * 0.54"], "steel", NEAR, count=12)]),
     on("form == 1", [box(0.44, 0.44, 0.44, ["(i - 1) * ps", "h - 0.5", 0], "alu_natural", ALL, count=3, round=0.05), rod(0.11, "d / 2 - 0.34", ["(floor(i / 2) - 1) * ps", "h - 0.28", f"{sx} * (d / 4 + 0.04)"], "z", "skin", NEAR, count=6), rod(0.16, "d / 2 - 0.34", ["(floor(i / 2) - 1) * ps", "h - 0.28", f"{sx} * (d / 4 + 0.04)"], "z", "skin", FROM_MID, count=6), prism(0.03, [[0.18 * a, 0.18 * b] for a, b in FOURTEEN], ["(floor(i / (2 * n3)) - 1) * ps", "h - 0.28", "(floor(i / n3) % 2 == 0 ? -1 : 1) * (0.26 + (d / 2 - 0.42) * (i % n3 + 0.5) / n3)"], "skin", NEAR, count="6 * n3"), rod(0.17, 0.12, ["(floor(i / 2) - 1) * ps", "h - 0.28", f"{sx} * (d / 2 - 0.08)"], "z", "alu_natural", ALL, count=6, round=0.02), box(0.1, 0.24, 0.03, ["(floor(i / 2) - 1) * ps", "h - 0.24", f"{sx} * (d / 2 - 0.05)"], "alu_natural", MID, count=6), tube(0.05, [[0, "h - 0.05", "-d * 0.32"], [0, "h - 0.05", "d * 0.32"]], ["(i - 1) * ps", 0, 0], "skin", MID, count=3, when="d > 2")]),
     # the rod that moves the three poles together, the gas pipe that joins them with its density gauge, the drive box
     rod8(0.03, "2 * ps", [0, "hf + 0.36", 0.26], "x", "steel", MID), box(0.05, 0.12, 0.12, ["(i - 1) * ps", "hf + 0.3", 0.22], "steel", NEAR, count=3), strut(dict(x1="0.3", y1="hf + 0.36", z1="0.29", x2="0.3", y2="yb + 1.0", z2="0.29"), 1, 0.04, "steel", MID, thick=0.04, **POST),
     tube(0.012, [["-ps", "hf + 0.31", 0.3], ["ps", "hf + 0.31", 0.3]], [0, 0, 0], "copper", NEAR), tube(0.012, [["(i - 1) * ps", "hf + 0.31", 0.31], ["(i - 1) * ps", "hf + 0.31", 0.1]], [0, 0, 0], "copper", NEAR, count=3), tube(0.012, [["-0.3", "hf + 0.31", 0.31], ["-0.3", "yb + 0.98", 0.31]], [0, 0, 0], "copper", NEAR), dial(0.06, ["-0.3", "hf - 0.12", 0.36], needle=30),
     box(0.12, "hf - yb - 1.02", 0.12, [0, "yb + 1.02", 0], "metal", ALL, hide="top bottom"), box(0.86, 1.02, 0.3, [0, "yb", -0.02], "paint", ALL), box(0.02, 1.02, 0.25, [f"{sg} * 0.42", "yb", 0.255], "paint", ALL, count=2), box(0.82, 0.02, 0.25, [0, "yb + 1.0 * i", 0.255], "paint", MID, count=2), box(0.94, 0.03, 0.6, [0, "yb + 1.02", 0.09], "paint", MID, round=0.006), box(0.8, 0.96, 0.01, [0, "yb + 0.03", 0.136], "plastic_grey", MID),
     # inside: the closing spring between its plates, the motor that winds it with its gear, coils, relays and terminals
     rod8(0.055, 0.34, [-0.27, "yb + 0.4", 0.215], "y", "iron_black", NEAR), drum(0.072, 0.014, [-0.27, "yb + 0.245 + 0.042 * i", 0.215], "steel", NEAR, count=8), box(0.17, 0.02, 0.12, [-0.27, "yb + 0.21 + 0.37 * i", 0.215], "steel", NEAR, count=2), rod8(0.055, 0.2, [0.02, "yb + 0.26", 0.215], "x", "lacquer_blue", NEAR), disc(0.09, 0.03, [0.16, "yb + 0.32", 0.215], "z", "steel", NEAR), box(0.13, 0.17, 0.07, ["-0.05 + 0.16 * i", "yb + 0.44", 0.215], ["lacquer_graphite", "plastic_black"], NEAR, pick="i", count=2), box(0.075, 0.1, 0.06, ["-0.02 + 0.09 * i", "yb + 0.7", 0.215], ["plastic_black", "plastic_white", "plastic_black", "lacquer_blue"], NEAR, count=4), box(0.6, 0.045, 0.04, [0, "yb + 0.86", 0.16], "sign_yellow", NEAR), box(0.6, 0.04, 0.035, [0, "yb + 0.09", 0.16], "plastic_grey", NEAR),
     box(0.82, 0.98, 0.03, [0, "yb + 0.02", 0.395], "paint", ALL, round=0.006, moves="door"), box(0.2, 0.14, 0.006, [-0.2, "yb + 0.72", 0.413], "sign_black", NEAR, moves="door"), box(0.16, 0.1, 0.004, [-0.2, "yb + 0.74", 0.417], ["led_green", "led_red"], NEAR, pick="closed", moves="door"), *[{**p, "moves": "door"} for p in dial(0.07, [0.18, "yb + 0.79", 0.446], needle=20)], box(0.03, 0.16, 0.04, [0.34, "yb + 0.42", 0.428], "steel", NEAR, round=0.008, moves="door"), warning([-0.1, "yb + 0.36", 0.411], 0.3, moves="door"), tube(0.025, [[-0.25, "yb", 0], [-0.25, 0.03, 0]], ["0.25 * i", 0, 0.05], "plastic_black", MID, count=3), box(0.84, 0.1, 0.36, [0, 0, 0.05], "concrete_fair", MID, round=0.015, hide="bottom"),
     # the frame earthed at both feet
     bar(0.012, [["(i * 2 - 1) * lx + 0.112", 1.2, 0.06], ["(i * 2 - 1) * lx + 0.112", 0.34, 0.06], ["(i * 2 - 1) * lx + 0.32", 0.31, 0.06], ["(i * 2 - 1) * lx + 0.32", 0, 0.06]], [0, 0, 0], "copper", NEAR, count=2)],
    dict(ps="(w - 0.8) / 2", lx="ps * 0.62", hf="clamp(h * 0.4, 1.9, 2.8)", hs="form == 0 ? (h - hf - 0.86) * 0.52 : h - hf - 1", hc="form == 0 ? h - hf - 0.86 - hs : 1", n1="clamp(round(hs / 0.1), 6, 20)", n2="clamp(round(hc / 0.1), 6, 20)", n3="clamp(round((d / 2 - 0.3) / 0.1), 2, 14)", yb="0.85"), loose=True, over=0.05,
    moving=[dict(id="door", name=two("Porta do comando", "Drive box door"), kind="hinge", axis=[0, 1, 0], each=1, at=[-0.4, 0, 0.385], open=-110, seconds=1.2)],
    anchors=[anchor("drive", "hand", [0.34, "yb + 0.5", 0.5], 180), anchor("line", "power", ["(i - 1) * ps", "h - 0.08", 0], 0, count=3)], facts=[fact("poles", "Polos", "Poles", 3), fact("spacing", "Distância entre polos", "Pole spacing", "ps", "m")])


BX = "(-l / 2 + 0.3 + (l - 0.6) * %s / nb)"
COLOURS = ["lacquer_blue", "sign_white", "safety_red"]
bus = recipe("busbar", "Substation busbar", M + "rigid busbar of aluminium tube of 80 to 160 mm on post insulators, phases every 1.50 to 3 m, gantries every 5 to 7 m, conductor 4.50 to 6 m above the ground; three-pole disconnector that opens upwards, with a blade of 1.40 to 2 m, three posts to each pole (jaw, turning post, hinge) and one drive for all; every support earthed; usual phase colours: blue, white and red", ["l", "h + (blade ? 0.06 : 0)", "d"],
    [length("l", "Comprimento", "Length", 12, 7, 48, "x"), D(4.6, 3.2, 9, "Largura das três fases", "Width of the three phases"), H(5, 4.2, 8), length("pitch", "Distância entre pórticos", "Support spacing", 6, 4, 8, step=0.1), length("across", "Diâmetro do tubo", "Tube diameter", 0.12, 0.08, 0.2), switch("blade", "Chave seccionadora", "Disconnector", True), switch("cover", "Capas com a cor da fase", "Phase colour sleeves", True), SKIN(), METAL("galvanised", "Pórticos", "Supports")],
    [# portals: two lattice-braced posts and a beam
     box(0.6, 0.3, 0.6, [BX % "floor(i / 2)", 0, f"{sx} * lz"], "concrete_fair", ALL, count="2 * (nb + 1)", round=0.015, hide="bottom"), box(0.4, 0.02, 0.4, [BX % "floor(i / 2)", 0.3, f"{sx} * lz"], "metal", NEAR, count="2 * (nb + 1)"), box(0.18, "hf - 0.32", 0.18, [BX % "floor(i / 2)", 0.32, f"{sx} * lz"], "metal", ALL, count="2 * (nb + 1)", hide="top bottom"), box(0.2, 0.2, "d - 0.3", [BX % "i", "hf", 0], "metal", ALL, count="nb + 1"),
     strut(dict(x1=BX % "floor(i / 2)", y1="hf - 0.75", z1=f"{sx} * lz", x2="x1", y2="hf + 0.02", z2=f"{sx} * (lz - 0.75)"), "2 * (nb + 1)", 0.08, "metal", MID, thick=0.08, **POST), box(0.34, 0.02, 0.34, [BX % "floor(i / 3)", "hf + 0.2", "(i % 3 - 1) * pz"], "metal", NEAR, count="3 * (nb + 1)"),
     post(0.13, "hi", [BX % "(floor(k / 3) + blade)", "hf + 0.22", "(k % 3 - 1) * pz"], "ns", "3 * (nb + 1 - blade)", slim=True), bar(0.011, [[0.1, "hf + 0.1", 0], [0.1, 0.34, 0], [0.31, 0.3, 0], [0.31, 0, 0]], [BX % "i", 0, "lz"], "copper", NEAR, count="nb + 1"),
     # tubes with their clamps, sleeves in the colour of the phase and rounded ends
     rod("across / 2", "l / 2 - x0", ["(l / 2 + x0) / 2", "yt", "(i - 1) * pz"], "x", "alu_natural", ALL, count=3), rod("across * 0.62", 0.05, ["l / 2 - 0.02", "yt", "(i - 1) * pz"], "x", "alu_natural", NEAR, count=3, round=0.02), box(0.16, "across * 0.5 + 0.08", "across + 0.06", [BX % "(floor(i / 3) + blade)", "yt - across / 2 - 0.05", "(i % 3 - 1) * pz"], "alu_natural", MID, count="3 * (nb + 1 - blade)", round=0.004), rod("across / 2 + 0.004", 0.5, ["x0 + (l / 2 - x0) * 0.5 - 0.1", "yt", "(i - 1) * pz"], "x", COLOURS, ALL, count="cover ? 3 : 0"), rod("across / 2 + 0.02", 0.1, [BX % "(floor(i / 3) + 0.5)", "yt", "(i % 3 - 1) * pz"], "x", "steel", NEAR, count="3 * nb", when="floor(i / 3) >= blade"),
     # the disconnector, one base to each pole over two beams: the post of the jaw, the post that turns and lifts the blade, the post of the hinge with the terminal
     on("blade", [box(0.6, 0.3, 0.6, ["xh + 0.25", 0, f"{sg} * lz"], "concrete_fair", ALL, count=2, round=0.015, hide="bottom"), box(0.18, "hf - 0.3", 0.18, ["xh + 0.25", 0.3, f"{sg} * lz"], "metal", ALL, count=2, hide="top bottom"), box(0.2, 0.2, "d - 0.3", ["xh + 0.25", "hf", 0], "metal", ALL), box("xh + l / 2 + 0.65", 0.1, 0.2, ["(xh - l / 2 + 0.75) / 2 + 0.05", "hf + 0.2", "(i - 1) * pz"], "metal", ALL, count=3), post(0.13, "hi - 0.1", ["k % 3 == 0 ? -l / 2 + 0.3 : k % 3 == 1 ? xh : xh + 0.5", "hf + 0.31", "(floor(k / 3) - 1) * pz"], "ns", 9, slim=True),
        # heads: the jaw with its fingers, arcing horn and line terminal; the housing of the crank over the other two
        box(0.3, 0.09, 0.16, ["-l / 2 + 0.3", "yt - across / 2 - 0.05", "(i - 1) * pz"], "alu_natural", MID, count=3, round=0.01), box(0.2, 0.17, 0.02, ["-l / 2 + 0.38", "yt - 0.09", f"(floor(i / 2) - 1) * pz + {sx} * 0.055"], "copper", MID, count=6), bar(0.008, [["-l / 2 + 0.36", "yt", 0.075], ["-l / 2 + 0.36", "yt + 0.1", 0.1], ["-l / 2 + 0.56", "yt + 0.22", 0.1]], [0, 0, "(i - 1) * pz"], "steel", MID, count=3), box(0.3, 0.018, 0.1, ["-l / 2 + 0.05", "yt - 0.06", "(i - 1) * pz"], "alu_natural", ALL, count=3, hide="bottom"), box(0.022, 0.03, 0.022, ["-l / 2 - 0.05 + 0.08 * (i % 2)", "yt - 0.05", "(floor(i / 2) - 1) * pz"], "steel", NEAR, count=6),
        box(0.72, 0.1, 0.17, ["xh + 0.25", "yt - across / 2 - 0.06", "(i - 1) * pz"], "alu_natural", ALL, count=3, round=0.01), box(0.16, 0.13, 0.03, ["xh", "yt - 0.07", f"(floor(i / 2) - 1) * pz + {sx} * 0.075"], "alu_natural", MID, count=6), rod8(0.035, 0.22, ["xh", "yt", "(i - 1) * pz"], "z", "steel", MID, count=3), drum(0.1, 0.05, ["xh", "yt - across / 2 - 0.1", "(i - 1) * pz"], "steel", NEAR, count=3),
        # blades: an aluminium tube with a copper tongue
        rod8(0.038, "xh + l / 2 - 0.5", ["(xh - l / 2 + 0.5) / 2", "yt", "(i - 1) * pz"], "x", "alu_natural", ALL, count=3, moves="blades"), box(0.24, 0.075, 0.03, ["-l / 2 + 0.4", "yt - 0.037", "(i - 1) * pz"], "copper", MID, count=3, moves="blades"),
        # the drive: cranks under the turning posts, the pipe that joins the three poles, the shaft down to the motor box with its hand crank
        drum(0.09, 0.09, ["xh", "hf + 0.12", "(i - 1) * pz"], "steel", NEAR, count=3), box(0.05, 0.03, 0.24, ["xh - 0.02", "hf + 0.09", "(i - 1) * pz + 0.1"], "steel", NEAR, count=3), rod8(0.03, "2 * pz + 0.66", ["xh - 0.02", "hf + 0.08", 0.14], "z", "steel", MID), rod8(0.028, "hf - 1.1", ["xh - 0.02", "(hf + 1.2) / 2", "pz + 0.42"], "y", "steel", MID), box(0.12, 0.12, 0.12, ["xh - 0.02", "hf + 0.02", "pz + 0.42"], "steel", NEAR), box(0.4, 0.56, 0.3, ["xh - 0.02", 0.72, "pz + 0.42"], "alu_white", ALL, round=0.012), box(0.34, 0.5, 0.01, ["xh - 0.02", 0.75, "pz + 0.575"], "alu_white", NEAR, round=0.003), box(0.03, 0.03, 0.12, ["xh + 0.04", 0.95, "pz + 0.62"], "steel", NEAR), box(0.035, 0.26, 0.035, ["xh + 0.04", 0.95, "pz + 0.68"], "safety_red", MID, round=0.006), warning(["xh - 0.09", 1.08, "pz + 0.582"], 0.13), box(0.09, "0.72", 0.09, ["xh - 0.02", 0, "pz + 0.42"], "metal", MID, hide="top bottom"), box(0.4, 0.12, 0.4, ["xh - 0.02", 0, "pz + 0.42"], "concrete_fair", MID)])],
    dict(nb="clamp(round((l - 0.6) / pitch), 1, 8)", pz="(d - 0.6) / 2", lz="min(pz * 0.75, 2.6)", hi="clamp(h * 0.27, 1.15, 1.9)", hf="h - hi - 0.22 - across - 0.03", yt="h - across / 2", ns="clamp(floor(108 / (3 * (nb + 1) + 6 * blade)), 3, clamp(round(hi / 0.17), 5, 9))", xh="-l / 2 + 2.05", x0="blade ? xh + 0.5 : -l / 2"), loose=True, over=0.55,
    moving=[dict(id="blades", name=two("Seccionadora", "Disconnector"), kind="hinge", axis=[0, 0, 1], each="blade ? 1 : 0", at=["xh", "yt", 0], open=-82, seconds=3)],
    anchors=[anchor("ends", "power", ["l / 2", "yt", "(i - 1) * pz"], 90, count=3), anchor("crank", "hand", ["xh", 1.0, "pz + 1.0"], 180, when="blade")], facts=[fact("supports", "Pórticos", "Supports", "nb + 1 + blade"), fact("current", "Corrente do tubo (A)", "Tube current (A)", "round(across * 180) * 100")])

IX = "(k - (many - 1) / 2) * gap"
SECT = dict(p="floor(i / nh)", k="floor(p / ns)", q="i % nh", y_="yi + (p % ns) * hs")
stack = recipe("insulator_stack", "Post insulator", M + "porcelain post insulator: units of 1 to 1.50 m with a diameter of 25 to 36 cm, sheds every 5 to 7 cm in two sizes, 1.20 m at 138 kV and 2.30 m at 230 kV, corona ring of 40 to 80 cm, steel base of 1 to 2.50 m on a concrete block", ["(many - 1) * gap + side", "h", "side"],
    [H(3.4, 1.6, 8), length("size", "Diâmetro das saias", "Shed diameter", 0.34, 0.2, 0.5, step=0.01), length("stand", "Altura da base", "Stand height", 1.3, 0, 3, step=0.05), count("many", "Quantidade", "How many", 1, 1, 6), length("gap", "Distância entre eles", "Spacing", 1.6, 0.9, 4, step=0.05, when="many > 1"), switch("corona", "Anel anticorona", "Grading ring", True), switch("wire", "Conector com cabo", "Clamp with its cable", True), SKIN(), METAL("galvanised", "Base", "Stand")],
    [box("side", 0.3, "side", ["(i - (many - 1) / 2) * gap", 0, 0], "concrete_fair", ALL, count="many", round=0.02, hide="bottom"),
     # a small lattice stand: four angles and their braces, plates at both ends
     on("st > 0.25", [box("side - 0.2", 0.02, "side - 0.2", ["(floor(i / 2) - (many - 1) / 2) * gap", "i % 2 == 0 ? 0.3 : 0.28 + st", 0], "metal", MID, count="2 * many", round=0.003), box(0.05, "st - 0.04", 0.05, ["(floor(i / 4) - (many - 1) / 2) * gap + (i % 2 == 0 ? -1 : 1) * ws", 0.32, "(i % 4 < 2 ? -1 : 1) * ws"], "metal", ALL, count="4 * many", hide="top bottom"),
        strut(dict(x1=f"{IX} + s * ws * c + ws * e", y1="0.33 + (st - 0.06) * f_ / nl", z1="ws * c - s * ws * e", x2=f"{IX} - s * ws * c + ws * e", y2="0.33 + (st - 0.06) * (f_ + 1) / nl", z2="ws * c + s * ws * e"), "4 * nl * many", 0.04, "metal", MID, let=dict(k="floor(i / (4 * nl))", f_="floor(i / 4) % nl", s="(i + f_) % 2 == 0 ? 1 : -1", c="cos(i * 90)", e="sin(i * 90)")), box(0.03, 0.07, 0.03, [f"(floor(i / 4) - (many - 1) / 2) * gap + {sx} * (ws + 0.055)", 0.32, "(i % 4 < 2 ? -1 : 1) * (ws + 0.055)"], "steel", NEAR, count="4 * many")]),
     # the porcelain, in sections bolted one on the other
     cyl("size * 0.29", "ns * hs", ["(i - (many - 1) / 2) * gap", "yi", 0], "skin", NEAR, count="many"), cyl("size * 0.45", "ns * hs", ["(i - (many - 1) / 2) * gap", "yi", 0], "skin", [1, 1], count="many"), cyl("size * 0.42", "ns * hs", ["(i - (many - 1) / 2) * gap", "yi", 0], "skin", FAR, count="many"), cyl("size * (q % 2 == 0 ? 0.5 : 0.43)", 0.034, [IX, "y_ + 0.09 + (hs - 0.18) * (q + 0.5) / nh", 0], "skin", NEAR, top="size * 0.32", let=SECT, count="many * ns * nh"),
     drum("size * 0.4", 0.07, [IX, "yi + p_ * hs + (p_ == ns ? -0.07 : 0)", 0], "metal", MID, let=dict(k="floor(i / (ns + 1))", p_="i % (ns + 1)"), count="many * (ns + 1)"), drum("size * 0.4", 0.07, [IX, "yi + (i % max(1, ns - 1) + 1) * hs - 0.075", 0], "metal", MID, let=dict(k="floor(i / max(1, ns - 1))"), count="many * (ns - 1)"), bolts("size * 0.34", 6, [IX, "yi + 0.075", 0], "y", 0.05, many="many", size=0.026),
     # what holds the conductor, and the ring that shares out the field
     box("size * 0.5", 0.025, "size * 0.5", ["(i - (many - 1) / 2) * gap", "h - 0.12", 0], "alu_natural", MID, count="many", round=0.004), on("wire", [box(0.16, 0.05, 0.1, ["(i - (many - 1) / 2) * gap", "h - 0.095", 0], "alu_natural", MID, count="many", round=0.008), rod(0.024, "max(0.5, side - 0.1)", ["(i - (many - 1) / 2) * gap", "h - 0.03", 0], "z", "alu_natural", ALL, count="many"), box(0.16, 0.022, 0.08, ["(i - (many - 1) / 2) * gap", "h - 0.022", 0], "alu_natural", NEAR, count="many", round=0.004)]),
     on("corona", [tube(0.028, [[f"size * {c:.4f} * 0.95", 0, f"size * {s:.4f} * 0.95"] for c, s in RING + RING[:1]], ["(i - (many - 1) / 2) * gap", "h - 0.3", 0], "alu_natural", ALL, count="many"), bar(0.01, [["size * 0.93", "h - 0.3", 0], ["size * 0.24", "h - 0.11", 0]], ["(floor(i / 4) - (many - 1) / 2) * gap", 0, 0], "alu_natural", MID, count="4 * many", turn=[0, "i * 90 + 45", 0])])],
    dict(side="max(0.62, size * 1.95)", ws="size * 0.4", st="min(stand, h - 1.5)", yi="0.3 + (st > 0.25 ? st : 0)", ns="max(1, round((h - 0.12 - yi) / 1.25))", hs="(h - 0.12 - yi) / ns", nh="clamp(round((hs - 0.18) / 0.065), 5, floor(min(18, 180 / (many * ns))))", nl="max(1, min(4, round(st / 0.5)))"), fixed="xz", loose=True, over=0.02,
    anchors=[anchor("wire", "power", ["(i - (many - 1) / 2) * gap", "h", 0], 0, count="many")], facts=[fact("sections", "Gomos em cada um", "Sections in each", "ns"), fact("kv", "Tensão suportada (kV)", "Voltage held (kV)", "round((h - yi) * 105 / 5) * 5"), fact("sheds", "Saias em cada um", "Sheds on each", "ns * nh")])

BAY = lambda q: dict(k=f"floor(i / {q})", q=f"i % {q}", xk="-w / 2 + bw * (k + 0.5)")
bay = lambda q=1: dict(let=BAY(q), count=f"nb * {q}")
cabinet = recipe("control_cabinet", "Control cabinet", M + "steel control panel of 60 to 80 cm per door, 1.80 to 2.20 m high, 40 to 80 cm deep, base of 10 cm, protection rating IP54 or higher, buttons between 80 cm and 1.60 m above the ground, door that opens 120 degrees; mounting plate in orange (RAL 2004), main breaker with its bars at the top, terminals and earth bar at the foot, cables through a gland plate in the floor", ["w", "h", "d + 0.12"],
    [W(1.6, 0.6, 6), H(2.15, 1.4, 2.6), D(0.6, 0.35, 1.2), length("leaf", "Largura de cada porta", "Width of each door", 0.8, 0.5, 1, step=0.05), switch("rain", "Pingadeira para ficar ao tempo", "Rain hood, for outdoors", True), switch("duct", "Eletrodutos na lateral", "Conduits at the side", True), PAINTED("alu_white", "Painel", "Cabinet"), METAL("lacquer_graphite", "Base e fechos", "Plinth and handles")],
    [box("w - 0.02", 0.1, "d - 0.04", [0, 0, "zc"], "metal", ALL, round=0.004), box("w", "ht - 0.1", 0.02, [0, 0.1, "zc - d / 2 + 0.01"], "paint", ALL), box("0.02", "ht - 0.1", "d - 0.02", [f"{sg} * (w / 2 - 0.01)", 0.1, "zc + 0.01"], "paint", ALL, count=2, round=0.002), box("w - 0.04", 0.02, "d - 0.02", [0, "i == 0 ? 0.1 : ht - 0.02", "zc + 0.01"], "paint", ALL, count=2, hide="left right"), box(0.03, "ht - 0.14", 0.03, ["-w / 2 + bw * (i + 1)", 0.12, "zc + d / 2 - 0.02"], "paint", MID, count="nb - 1"), box("w - 0.05", "ht - 0.16", 0.01, [0, 0.13, "zc + d / 2 - 0.03"], "shadow_gap", FAR),
     on("rain", [prism("d + 0.12", [["-w / 2 - 0.05", "ht"], ["w / 2 + 0.05", "ht"], ["w / 2 + 0.05", "ht + 0.03"], [0, "h"], ["-w / 2 - 0.05", "ht + 0.03"]], [0, 0, 0], "paint", ALL, round=0.003)]), box(0.05, 0.05, 0.02, [f"{sx} * (w / 2 - 0.08)", "ht - 0.0", f"zc + {sz} * d * 0.35"], "steel", NEAR, count=4, when="!rain", round=0.006),
     # inside: the plate with the main breaker over its three bars, four rows of devices with their ducts, terminals, the earth bar, the cables that come up through the floor, a lamp
     box(0.16, 0.2, 0.09, ["-w / 2 + bw * 0.3", "ht - 0.31", "zc - d / 2 + 0.11"], "plastic_black", NEAR, round=0.004), box(0.03, 0.06, 0.03, ["-w / 2 + bw * 0.3", "ht - 0.23", "zc - d / 2 + 0.165"], "safety_red", NEAR), box("bw * 0.36", 0.018, 0.008, ["-w / 2 + bw * 0.68", "ht - 0.17 - 0.05 * i", "zc - d / 2 + 0.11"], "copper", NEAR, count=3), box(0.03, 0.14, 0.05, ["-w / 2 + bw * (i == 0 ? 0.53 : 0.83)", "ht - 0.29", "zc - d / 2 + 0.085"], "ceramic_brown", NEAR, count=2),
     box("bw * 0.24", 0.22, 0.12, ["xk + (q - 0.5) * bw * 0.36", "ht - 0.33", "zc - d / 2 + 0.125"], ["plastic_grey", "lacquer_graphite"], NEAR, pick="q", let=BAY(2), count="fine ? nb * 2 : 0", when="k > 0", round=0.004), box("bw * 0.12", 0.05, 0.004, ["xk + (q - 0.5) * bw * 0.36", "ht - 0.2", "zc - d / 2 + 0.188"], "screen_blue", NEAR, let=BAY(2), count="fine ? nb * 2 : 0", when="k > 0"),
     box("(bw - 0.2) / 14", 0.05, 0.045, ["xk - bw / 2 + 0.1 + (bw - 0.2) * (q + 0.5) / 14", 0.255, "zc - d / 2 + 0.09"], ["plastic_grey", "sign_yellow", "plastic_grey", "lacquer_blue"], NEAR, pick="q == 0 ? 1 : q > 9 ? 3 : 0", let=BAY(14), count="fine ? nb * 14 : 0"), box("bw - 0.24", 0.024, 0.006, ["xk", 0.165, "zc - d / 2 + 0.08"], "copper", NEAR, when="fine", **bay()), tube(0.014, [["xk - bw * 0.3 + 0.07 * q", 0.12, "zc + 0.02"], ["xk - bw * 0.3 + 0.07 * q", 0.19, "zc - 0.03"], ["xk - bw * 0.32 + 0.085 * q", 0.25, "zc - d / 2 + 0.11"]], [0, 0, 0], ["plastic_black", "lacquer_blue"], NEAR, pick="q % 4 == 3 ? 1 : 0", let=BAY(6), count="fine ? nb * 6 : 0", section="square"), box("bw - 0.14", 0.012, 0.14, ["xk", 0.112, "zc + 0.02"], "steel", NEAR, when="fine", **bay()),
     box("bw - 0.08", "ht - 0.3", 0.004, ["xk", 0.2, "zc - d / 2 + 0.06"], "signal_orange", MID, **bay()), box("bw - 0.12", 0.05, 0.05, ["xk", "yd0 + yd_ * q / 4", "zc - d / 2 + 0.09"], "plastic_grey", NEAR, **bay(5)), box("bw - 0.16", 0.012, 0.03, ["xk", "yd0 + yd_ * (q + 0.55) / 4", "zc - d / 2 + 0.077"], "steel", NEAR, **bay(4)),
     box("wd * (0.7 + 0.24 * rand(i * 3 + 1))", "0.09 + 0.05 * rand(floor(q / 7) + k * 5)", "0.07 + 0.03 * rand(floor(q / 7))", ["xk - bw / 2 + 0.08 + wd * (q % 7 + 0.5)", "yd0 + yd_ * (floor(q / 7) + 0.55) / 4 - 0.05", "zc - d / 2 + 0.13"], ["plastic_white", "plastic_grey", "plastic_black", "lacquer_blue"], NEAR, pick="floor(rand(i * 3) * 3.99)", let=dict(BAY(28), wd="(bw - 0.16) / 7"), count="fine ? nb * 28 : 0"), box(0.014, 0.02, 0.004, ["xk - bw / 2 + 0.08 + (bw - 0.16) * (q % 7 + 0.5) / 7", "yd0 + yd_ * (floor(q / 7) + 0.55) / 4 + 0.02", "zc - d / 2 + 0.184"], ["led_green", "led_red", "led_green"], NEAR, pick="i % 3", let=BAY(14), count="fine ? nb * 14 : 0"), box("bw * 0.5", 0.03, 0.04, ["xk", "ht - 0.056", "zc + d / 2 - 0.12"], "lamp_strip", NEAR, **bay()),
     # doors: hinges, swing handle, vents, screen or meters, lamps and buttons
     box("bw - 0.006", "ht - 0.112", 0.022, ["xk", 0.106, "zf"], "paint", ALL, round=0.004, moves="door", **bay()), box("bw - 0.05", "ht - 0.16", 0.012, ["xk", 0.13, "zf - 0.017"], "plastic_grey", NEAR, moves="door", **bay()), box("bw * 0.5", 0.24, 0.03, ["xk", "ht * 0.42", "zf - 0.036"], "plastic_white", NEAR, round=0.004, moves="door", **bay()), box("bw - 0.2", 0.03, 0.02, ["xk", "0.3 + (ht - 0.7) * q", "zf - 0.03"], "steel", NEAR, moves="door", let=BAY(2), count="fine ? 2 * nb : 0"), tube(0.012, [["xk - bw / 2 + 0.06", "ht - 0.5", "zf - 0.03"], ["xk - bw / 2 + 0.1", "ht - 0.6", "zf - 0.05"], ["xk - bw / 2 + 0.1", "ht * 0.55", "zf - 0.04"], ["xk", "ht * 0.55", "zf - 0.035"]], [0, 0, 0], "plastic_black", NEAR, bend=0.04, moves="door", **bay()), rod(0.011, 0.09, ["xk - bw / 2 + 0.006", "0.35 + (ht - 0.6) * q / 2", "zf + 0.012"], "y", "metal", NEAR, moves="door", **bay(3)), box(0.04, 0.2, 0.012, ["xk + bw / 2 - 0.06", "ht * 0.5 - 0.1", "zf + 0.016"], "metal", MID, round=0.004, moves="door", **bay()), box(0.022, 0.15, 0.018, ["xk + bw / 2 - 0.06", "ht * 0.5 - 0.09", "zf + 0.03"], "steel", NEAR, round=0.006, moves="door", **bay()),
     box("bw * 0.4", 0.008, 0.012, ["xk", "0.2 + 0.024 * q", "zf + 0.014"], "metal", NEAR, moves="door", **bay(6)), box("bw * 0.44", 0.17, 0.008, ["xk", 0.18, "zf + 0.012"], "metal", FROM_MID, moves="door", **bay()),
     [{**p, "moves": "door", "let": lets(**BAY(1)), "count": "nb", "when": "k % 2 == 0"} for p in screen("min(0.34, bw * 0.5)", 0.22, ["xk - 0.02", "min(1.55, ht - 0.35)", "zf + 0.013"], look="chart") if "count" not in p], box("0.022", "0.02 + 0.1 * rand(i)", 0.001, ["xk - 0.13 + 0.032 * q", "min(1.55, ht - 0.35) - 0.08", "zf + 0.0152"], "screen_blue", NEAR, moves="door", when="k % 2 == 0", **bay(8)),
     rod(0.052, 0.012, ["xk - 0.02 + (q - 1) * min(0.16, bw * 0.26)", "min(1.6, ht - 0.3)", "zf + 0.016"], "z", "sign_black", MID, moves="door", when="k % 2 == 1", **bay(3)), rod(0.045, 0.002, ["xk - 0.02 + (q - 1) * min(0.16, bw * 0.26)", "min(1.6, ht - 0.3)", "zf + 0.0235"], "z", "sign_white", MID, moves="door", when="k % 2 == 1", **bay(3)), box(0.003, 0.036, 0.001, ["xk - 0.02 + (q - 1) * min(0.16, bw * 0.26) - 0.008", "min(1.6, ht - 0.3) - 0.012", "zf + 0.0252"], "safety_red", NEAR, moves="door", when="k % 2 == 1", turn=[0, 0, "40 - 30 * q"], **bay(3)),
     rod(0.016, 0.02, ["xk - 0.02 + (q - 1.5) * min(0.085, bw * 0.13)", "min(1.38, ht - 0.52)", "zf + 0.02"], "z", ["led_green", "lens_amber", "led_red", "sign_white"], NEAR, pick="q", moves="door", **bay(4)), rod(0.019, 0.026, ["xk - 0.02 + (q - 1) * min(0.1, bw * 0.16)", "min(1.26, ht - 0.62)", "zf + 0.022"], "z", ["safety_green", "sign_black", "safety_red"], NEAR, pick="q", moves="door", **bay(3)), warning(["xk", "ht * 0.42", "zf + 0.011"], "min(0.2, bw * 0.3)", count="nb", let=dict(k="i", xk="-w / 2 + bw * (k + 0.5)"), moves="door"),
     on("duct", [tube(0.025, [["w / 2 + 0.0", "ht * 0.7", "zc - 0.1 + 0.1 * i"], ["w / 2 + 0.06", "ht * 0.7", "zc - 0.1 + 0.1 * i"], ["w / 2 + 0.06", 0, "zc - 0.1 + 0.1 * i"]], [0, 0, 0], "galvanised", MID, count=3, bend=0.05), box(0.03, 0.04, 0.32, ["w / 2 + 0.03", 0.4, "zc"], "steel", NEAR), box(0.09, "ht * 0.7", 0.26, ["w / 2 + 0.05", 0, "zc"], "galvanised", FAR)])],
    dict(nb="max(1, round(w / leaf))", bw="w / nb", ht="h - (rain ? 0.12 : 0)", zc="-0.05", zf="zc + d / 2 + 0.014", fine="nb < 5", yd0="0.36", yd_="ht - 0.86"), over=0.11,
    moving=[dict(id="door", name=two("Portas", "Doors"), kind="hinge", axis=[0, 1, 0], each="nb", at=["-w / 2 + bw * i", 0, "zf + 0.012"], open=-115, seconds=1)],
    lights=[dict(at=["-w / 2 + bw * (i + 0.5)", "ht - 0.1", "zc + d / 2 - 0.12"], lumens=300, kelvin=5000, count="min(nb, 3)")], anchors=[anchor("panel", "hand", ["-w / 2 + bw * (i + 0.5)", "min(1.26, ht - 0.62)", "d / 2 + 0.3"], 180, count="nb"), anchor("feed", "power", ["w / 2 + 0.05", 0.05, "zc"], 90)], clear=dict(front="bw"), facts=[fact("doors", "Portas", "Doors", "nb")])

if __name__ == "__main__":
    sys.modules["power"] = sys.modules["__main__"]

    save(pylon, corner_, line_, transformer, breaker, bus, stack, cabinet)
