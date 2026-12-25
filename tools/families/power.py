"""city.power, first half: the grid. Towers, lines, what stands in a substation, cabinets. Before them the kit that power2.py, water.py and
water2.py share: pipes with flanges and valves, handwheels, guard rails, ladders with cages, lattice towers, insulators.
Usage: python3 tools/families/power.py"""
import math

from parts import *

M = "Medidas usuais: "
W = lambda d, lo, hi, pt="Largura", en="Width", axis="x", **k: length("w", pt, en, d, lo, hi, axis, **k)
D = lambda d, lo, hi, pt="Profundidade", en="Depth", **k: length("d", pt, en, d, lo, hi, "z", **k)
H = lambda d, lo, hi, pt="Altura", en="Height", **k: length("h", pt, en, d, lo, hi, "y", **k)
CONC = lambda d="concrete_fair", pt="Concreto", en="Concrete", id="conc", k="stone wall masonry", when=None: stuff(id, pt, en, d, k, when)
GUARD = lambda d="safety_yellow", when=None: stuff("guard", "Guarda-corpo", "Guard rail", d, "paint metal", when)
SKIN = lambda d="ceramic_terracotta", when=None: stuff("skin", "Isoladores", "Insulators", d, "ceramic glass", when)
LAY = dict(x=[0, 0, 90], y=None, z=[90, 0, 0])

# ------------------------------------------------------------------ the kit: rods, plates and struts


def rod(r, long, mid, axis, m, lv=MID, top=None, **k):
    """A round bar or a disc about its middle, along an axis."""
    return cyl(r, long, [mid[0], v(mid[1], f"-({long}) / 2"), mid[2]], m, lv, top, turn=LAY[axis], **k)


def hoop(r, t, at, m, lv=MID, up=None, **k):
    """A ring round a vertical axis: `t` half its thickness across, `up` half its height."""
    u = t if up is None else up
    return lathe([[f"({r}) - {t}", f"-({u})"], [f"({r}) + {t}", f"-({u})"], [f"({r}) + {t}", u], [f"({r}) - {t}", u], [f"({r}) - {t}", f"-({u})"]], at, m, lv, **k)


def round_at(r, a, y="0", x="0", z="0"):
    """On a circle, `a` degrees from the front (+z) towards +x."""
    return [v(x, f"({r}) * sin({a})"), y, v(z, f"({r}) * cos({a})")]


def slab(points, h, y, m, lv=ALL, **k):
    """An outline (x, z) seen from above, raised by h from y."""
    return upright([[p[0], f"-({p[1]})", *p[2:]] for p in points][::-1], h, [0, y, 0], m, lv, **k)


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
        out.append(strut({**ends, "y1": f"ya + {wide / 2}", "y2": f"yb + {wide / 2}"}, f"8 * ({n}) * ({towers})", 0.012, m, NEAR, thick=wide, let=x, hide="top bottom left right", **kw))
    if levels:
        out.append(strut(dict(x1="tx_ - wb * c + wb * e", y1="yb", z1="wb * c + wb * e", x2="tx_ + wb * c + wb * e", y2="yb", z2="wb * c - wb * e"), f"4 * ({n}) * ({towers})", wide, m, MID, let=dict(base(4), f="j % 4", **face), **kw))
    if legs:
        q = dict(base(8), f="floor(j / 2) % 4", s="j % 2", **face)
        ax, az = lambda w, a: f"s * ({w} - ({a})) + (1 - s) * {w}", lambda w, a: f"s * {w} + (1 - s) * ({w} - ({a}))"
        put = lambda w, a, y: [f"tx_ + ({ax(w, a)}) * c + ({az(w, a)}) * e", y, f"({az(w, a)}) * c - ({ax(w, a)}) * e"]
        out.append(sheet(0.03, [put("wa", 0, "ya"), put("wa", leg, "ya"), put("wb", leg, "yb"), put("wb", 0, "yb")], [0, 0, 0], m, MID, let=q, count=f"8 * ({n}) * ({towers})", **kw))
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


def flange(r, mid, axis="x", m="metal", thick=0.07, n=10, many=None, let=None, lv=MID, bolt=0.034, **k):
    """Two bolted flanges round a pipe of radius r, drawn as one disc with its bolts through."""
    own = dict(let=dict(k="i", **(let or {})), count=many) if many else (dict(let=let) if let else {})
    return [rod(f"({r}) * 1.26 + 0.035", thick, mid, axis, m, lv, **own, **k), bolts(f"({r}) * 1.13 + 0.018", n, mid, axis, f"({thick}) + 0.05", many=many, let=let, size=bolt, **k)]


RING = [(math.cos(math.radians(a * 30)), math.sin(math.radians(a * 30))) for a in range(12)]
FACE = dict(y=None, z=[90, 0, 0], x=[0, 0, 90])


def handwheel(r, at, m="safety_red", axis="y", thick=0.013, lv=MID, **k):
    """A wheel with three spokes and its hub, turning about `axis`."""
    ring = [[f"({r}) * {c:.4f}", 0, f"({r}) * {s:.4f}"] for c, s in RING]
    return [bar(thick, ring + ring[:1], at, m, lv, turn=FACE[axis], **k), *[bar(thick * 0.8, [[f"({r}) * {-RING[a][0]:.4f}", 0, f"({r}) * {-RING[a][1]:.4f}"], [f"({r}) * {RING[a][0]:.4f}", 0, f"({r}) * {RING[a][1]:.4f}"]], at, m, lv, turn=FACE[axis], **k) for a in (0, 3)], rod(thick * 2.2, thick * 4, at, axis, "steel", NEAR, **k)]


def turning(id, pt, en, at, axis="y", open_=1080, seconds=4, each=1, **k):
    return dict(id=id, name=two(pt, en), kind="hinge", axis=dict(x=[1, 0, 0], y=[0, 1, 0], z=[0, 0, 1])[axis], each=each, at=at, open=open_, seconds=seconds, **k)


SHUT = dict(pt=["Fechar", "Abrir"], en=["Close", "Open"])


def gate_valve(r, at, m="paint", axis="x", moves="wheel", wheel="safety_red", **k):
    """A gate valve on a pipe of radius r: body, flanges, bonnet, yoke, stem and handwheel. Its height above the pipe's axis is 4.7 r + 0.16; the wheel turns about y through `at`."""
    x, y, z = at
    up = lambda e: v(y, e)
    end = lambda s: [v(x, f"{s} * ({r}) * 1.25") if axis == "x" else x, y, v(z, f"{s} * ({r}) * 1.25") if axis == "z" else z]
    return [rod(f"({r}) * 1.12", f"({r}) * 2.5", at, axis, m, ALL, **k), flange(r, end("(-1)"), axis, m, thick=0.05, n=8, **k), flange(r, end("1"), axis, m, thick=0.05, n=8, **k), cyl(f"({r}) * 0.95", f"({r}) * 1.7", at, m, ALL, top=f"({r}) * 0.72", **k), cyl(f"({r}) * 1.12", 0.05, [x, up(f"({r}) * 1.7"), z], m, MID, round=0.005, **k), bolts(f"({r}) * 0.98", 8, [x, up(f"({r}) * 1.7 + 0.025"), z], "y", 0.09, size=0.026, **k),
            cyl(f"({r}) * 0.8", f"({r}) * 0.7", [x, up(f"({r}) * 1.7 + 0.05"), z], m, MID, top=f"({r}) * 0.34", **k), *[box(f"({r}) * 0.14 + 0.012", f"({r}) * 1.7", f"({r}) * 0.2 + 0.012", [v(x, f"{s} * ({r}) * 0.36"), up(f"({r}) * 2.3 + 0.05"), z], m, MID, **k) for s in (-1, 1)], cyl(f"({r}) * 0.5 + 0.01", 0.04, [x, up(f"({r}) * 4 + 0.04"), z], m, MID, **k), cyl(f"({r}) * 0.1 + 0.008", f"({r}) * 2.4 + 0.1", [x, up(f"({r}) * 2.3 + 0.05"), z], "steel", MID, **k), handwheel(f"({r}) * 1.05 + 0.05", [x, up(f"({r}) * 4.2 + 0.1"), z], wheel, thick=0.014, moves=moves, **k)]


def dial(r, at, m="steel", moves=None, needle=40, lv=MID, **k):
    """A pressure gauge that looks to the front: case, white dial with its marks, needle. `at`: the middle of its face."""
    x, y, z = at
    fr = lambda dz: v(z, dz)
    return [rod(r, 0.035, [x, y, fr(-0.0175)], "z", m, lv, **k), rod(f"({r}) * 0.88", 0.002, [x, y, fr(0.001)], "z", "sign_white", lv, **k), box(f"({r}) * 0.035", f"({r}) * 0.16", 0.001, [v(x, f"({r}) * 0.72 * sin(i * 30 - 135)"), v(y, f"({r}) * 0.72 * cos(i * 30 - 135) - ({r}) * 0.08"), fr(0.0028)], ["sign_black", "sign_black", "safety_red"], NEAR, pick="i > 6 ? 2 : 0", count=10, turn=[0, 0, "135 - i * 30"], hide="back", **k),
            box(f"({r}) * 0.06", f"({r}) * 0.8", 0.002, [v(x, f"({r}) * 0.26 * sin({needle})"), v(y, f"({r}) * 0.26 * cos({needle}) - ({r}) * 0.4"), fr(0.0042)], "safety_red", NEAR, turn=[0, 0, f"-({needle})"], moves=moves, **k), rod(f"({r}) * 0.1", 0.004, [x, y, fr(0.0055)], "z", "sign_black", NEAR, **k)]


# ------------------------------------------------------------------ the kit: to walk and to climb
def rail(x0, z0, x1, z1, y, n, m="guard", toe=True, lv=ALL, when=None, foot_="0", **k):
    """A straight guard 1.10 m high from one point to another, over n spans: posts, two rails, a toe board (NR 12)."""
    w = dict(when=when, **k)
    x, z = f"lerp({x0}, {x1}, i / ({n}))", f"lerp({z0}, {z1}, i / ({n}))"
    out = [box(0.04, f"1.09 + {foot_}", 0.04, [x, v(y, f"-({foot_})"), z], m, MID, count=f"({n}) + 1", hide="top bottom", **w), tube(0.022, [[x0, v(y, 1.1), z0], [x1, v(y, 1.1), z1]], [0, 0, 0], m, lv, **w), bar(0.015, [[x0, v(y, 0.65), z0], [x1, v(y, 0.65), z1]], [0, 0, 0], m, lv, **w)]
    return out + ([sheet(0.005, [[x0, v(y, 0.01), z0], [x1, v(y, 0.01), z1], [x1, v(y, 0.16), z1], [x0, v(y, 0.16), z0]], [0, 0, 0], m, MID, **w)] if toe else [])


def rail_ring(r, y, n, m="guard", x="0", z="0", lv=ALL, when=None, toe=True, **k):
    """The same guard on a circle."""
    w = dict(when=when, **k)
    return [box(0.04, 1.09, 0.04, round_at(r, f"i * 360 / ({n})", y, x, z), m, MID, count=n, turn=[0, f"i * 360 / ({n})", 0], hide="top bottom", **w), hoop(r, 0.02, [x, v(y, 1.1), z], m, lv, **w), hoop(r, 0.013, [x, v(y, 0.65), z], m, MID, **w)] + ([hoop(r, 0.004, [x, v(y, 0.09), z], m, NEAR, up=0.075, **w)] if toe else [])


HALF_CAGE = [[-0.3, 0.02], [-0.34, 0.34], [-0.17, 0.68], [0.17, 0.68], [0.34, 0.34], [0.3, 0.02]]


def ladder(at, y0, y1, yaw="0", m="metal", cage="1", above=1.05, when=None, out=0.2, feet="0"):
    """A fixed ladder 40 cm wide up a wall, 20 cm off it, rungs every 28 cm; over 3.50 m it has a cage from 2.20 m up. `at`: the point of the wall behind it, `yaw`: where it looks."""
    x, z = at
    w, t = dict(when=when), [0, yaw, 0]
    top = f"({y1}) + {above}"
    caged = f"({y1}) - ({y0}) > 3.5 && ({cage})"
    nh = f"max(1, ceil(({top} - ({y0}) - 2.2) / 1.25))"
    cw = dict(when=f"({when}) && {caged}" if when else caged)
    parts = [bar(0.022, [[f"{sg} * 0.21", y0, out], [f"{sg} * 0.21", top, out]], [x, 0, z], m, ALL, turn=t, count=2, **w), bar(0.011, [[-0.2, 0, out], [0.2, 0, out]], [x, f"({y0}) + 0.28 * (i + 0.7)", z], m, MID, turn=t, count=f"floor((({y1}) - ({y0})) / 0.28)", **w),
             bar(0.014, [[f"{sx} * 0.21", 0, out], [f"{sx} * 0.21", 0, 0.004]], [x, f"({y0}) + 0.5 + (({y1}) - ({y0}) - 0.7) * floor(i / 2) / max(1, round((({y1}) - ({y0})) / 3))", z], m, MID, turn=t, count=f"2 * (max(1, round((({y1}) - ({y0})) / 3)) + 1)", **w),
             tube(0.028, [[a, 0, v(out, b)] for a, b in HALF_CAGE], [x, f"({y0}) + 2.2 + ({top} - ({y0}) - 2.25) * i / ({nh})", z], m, MID, turn=t, count=f"{nh} + 1", section="square", **{**cw}), *[bar(0.012, [[a, f"({y0}) + 2.18", v(out, b)], [a, f"{top} - 0.03", v(out, b)]], [x, 0, z], m, ALL if q in (0, 2) else MID, turn=t, **cw) for q, (a, b) in enumerate(HALF_CAGE[1:5])]]
    return parts


def lamp_red(at, m="steel"):
    """An obstruction light on its little stand: `at` its foot. Lit while the switch `lit` is on."""
    x, y, z = at
    return [cyl(0.05, 0.16, at, "lacquer_graphite", MID, when="lit", round=0.006), cyl(0.085, 0.2, [x, v(y, 0.16), z], "led_red", ALL, when="lit", round=0.03)]


BEACON = switch("lit", "Luz de obstáculo", "Obstruction light", True)
red_light = lambda at, **k: dict(at=at, lumens=120, kelvin=1800, when="lit", **k)
steps_up = lambda n, w, rise, run, x, z, m, lv=ALL, y="0": box(w, f"({rise}) * (({n}) - i)", run, [x, y, f"({z}) + ({run}) * (i + 0.5)"], m, lv, count=n, joined=True, hide="bottom")


def warning(at, size, yaw="0", m="sign_yellow", count=None, let=None, **k):
    """The electric risk sign: a triangle with its flash. `at`: the middle of its back."""
    x, y, z = at
    s = f"({size})"
    kw = dict(turn=[0, yaw, 0], count=count, let=let, **k)
    front = lambda e: [v(x, f"{e} * sin({yaw})"), y, v(z, f"{e} * cos({yaw})")]
    tri = lambda q: [[f"-{s} * {0.5 * q:.3f}", f"-{s} * {0.3 * q:.3f}"], [f"{s} * {0.5 * q:.3f}", f"-{s} * {0.3 * q:.3f}"], [0, f"{s} * {0.56 * q:.3f}"]]
    bolt = [[0.02, -0.21], [0.0, -0.09], [0.11, -0.0], [-0.03, 0.24], [-0.02, 0.06], [-0.1, 0.03]]
    return [prism(0.004, tri(1), front(0.003), "sign_black", MID, **kw), prism(0.002, tri(0.84), front(0.006), m, MID, **kw), prism(0.002, [[f"{s} * {a}", f"{s} * {b}"] for a, b in bolt], front(0.008), "sign_black", NEAR, **kw)]


# ------------------------------------------------------------------ the kit: insulators
OCTO = [[math.cos(math.radians(a * 45 + 22.5)), math.sin(math.radians(a * 45 + 22.5))] for a in range(8)]
FOURTEEN = [[math.cos(math.radians(a * 360 / 14)), math.sin(math.radians(a * 360 / 14))] for a in range(14)]


def string(at, nd, count, let=None, m="skin", r=0.14, when=None, most=110):
    """Suspension strings: `nd` discs 146 mm apart that hang from `at` (k tells the strings apart), with the clamp that holds the wire.
    Where there would be more than `most` discs, a string is one long-rod insulator."""
    discs = f"({count}) * ({nd}) <= {most}"
    x, y, z = at
    own, kw = let or {}, dict(when=when)
    return [upright([[f"{r * a:.4f}", f"{r * b:.4f}"] for a, b in OCTO], 0.05, [x, v(y, "-0.25 - 0.146 * q"), z], m, NEAR, let=dict(k=f"floor(i / ({nd}))", q=f"i % ({nd})", **own), count=f"{discs} ? ({count}) * ({nd}) : 0", **kw), cyl(0.085, f"0.146 * ({nd}) - 0.02", [x, v(y, f"-0.146 * ({nd}) - 0.14"), z], m, NEAR, let=dict(k="i", **own), count=f"{discs} ? 0 : {count}", **kw), box(0.03, f"0.146 * ({nd}) + 0.36", 0.03, [x, v(y, f"-0.146 * ({nd}) - 0.36"), z], "steel", NEAR, let=dict(k="i", **own), count=count, **kw),
            box(0.2, f"0.146 * ({nd}) - 0.02", 0.2, [x, v(y, f"-0.146 * ({nd}) - 0.14"), z], m, FROM_MID, let=dict(k="i", **own), count=count, hide="top bottom", **kw), box(0.3, 0.09, 0.08, [x, v(y, f"-0.146 * ({nd}) - 0.44"), z], "steel", MID, let=dict(k="i", **own), count=count, round=0.01, **kw)]


hang = lambda nd: f"(0.146 * ({nd}) + 0.4)"  # how far under the arm the wire runs


def post(r, h, at, ns, count="1", let=None, m="skin", fine=False, when=None, lv=ALL):
    """Post insulators h high with ns sheds, steel caps at both ends. `at`: the foot; k tells them apart. `fine`: turned sheds, for few."""
    x, y, z = at
    own, kw = let or {}, dict(when=when)
    one, each = dict(let=dict(k="i", **own), count=count), dict(let=dict(k=f"floor(i / ({ns}))", q=f"i % ({ns})", **own), count=f"({count}) * ({ns})")
    yq = v(y, f"0.08 + (({h}) - 0.2) * (q + 0.5) / ({ns})")
    shed = cyl(r, 0.04, [x, yq, z], m, NEAR, top=f"({r}) * 0.62", **each, **kw) if fine else upright([[f"({r}) * {a:.4f}", f"({r}) * {b:.4f}"] for a, b in FOURTEEN], 0.03, [x, yq, z], m, NEAR, **each, **kw)
    return [cyl(f"({r}) * 0.6", h, at, m, NEAR, **one, **kw), shed, cyl(f"({r}) * 0.88", h, at, m, [1, lv[1]], **one, **kw), cyl(f"({r}) * 0.8", 0.07, at, "galvanised", MID, **one, **kw), cyl(f"({r}) * 0.8", 0.06, [x, v(y, f"({h}) - 0.06"), z], "galvanised", MID, **one, **kw)]


# ------------------------------------------------------------------ lattice towers of the high voltage
KV = choice("kv", "Tensão", "Voltage", "kv138", ("kv69", "69 kV", "69 kV"), ("kv138", "138 kV", "138 kV"), ("kv230", "230 kV", "230 kV"))
# shared by the towers and the line: discs in a string, distance between arms, the heights of waist, arms and top
TOWER = dict(nd="kv == 0 ? 5 : kv == 1 ? 9 : 14", sp="min(2.4 + nd * 0.25, h * 0.15)", yt="h - clamp(h * 0.09, 2.2, 4.5)", yw="yt - 2 * sp - 1.2", hw="clamp(h * 0.024, 0.5, 1.2)", ht="hw * 0.7", n1="clamp(round(yw / (hb + hw) / 1.15), 3, 6)", n2="4")
ARM_Y = "(yt - 1.1 - sp * a)"
HALF_Y = lambda y: f"lerp(hw, ht, (({y}) - yw) / (yt - yw))"


def arms(rows="3", sides_="2", reach="arm * (a == 1 ? 1 : 0.8)", blunt="0.05", up="0.9", towers="1", tx="0", when=None, m="metal", pick=None, lacing=True, y=ARM_Y):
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
pylon = recipe("pylon", "Transmission tower", M + "torre de suspensão treliçada de 24 a 60 m, base de 5 a 12 m, três níveis de braços a cada 3,50 a 6 m, cadeia de 5 discos em 69 kV, 9 em 138 kV e 14 em 230 kV (disco de 254 mm a cada 146 mm); sapata de concreto em cada pé", ["w + 0.9", "h", "max(w + 0.9, reach + 0.2)"],
    [H(32, 24, 60), W(6.4, 4, 13, "Abertura da base", "Base width"), length("reach", "Envergadura dos braços", "Arm span", 9.6, 7, 18, "z"), choice("form", "Circuitos", "Circuits", "double", ("double", "Dois, três fases de cada lado", "Two, three phases a side"), ("single", "Um, fases alternadas", "One, staggered phases")), KV, PAINT, BEACON, stuff("metal", "Aço", "Steel", "galvanised", "metal paint"), SKIN()],
    [feet(), lattice("n1", 0.3, "yw", "hb", "hw", m=MAST, pick=BAND), lattice("n2", "yw", "yt", "hw", "ht", 0.07, 0.13, m=MAST, pick=UPPER, near=False),
     # the bracing that halves the long legs of the two lowest panels
     strut(dict(x1="s * wa * c + wa * e", y1="ya", z1="wa * c - s * wa * e", x2="s * wd * c + wm * e", y2="ym", z2="wm * c - s * wd * e"), 16, 0.06, MAST, MID, pick="paint_on ? 1 + p_ % 2 : 0", let=dict(p_="floor(i / 8)", f="floor(i / 2) % 4", s=sx, w0="hb * pow(hw / hb, p_ / n1)", w1="hb * pow(hw / hb, (p_ + 1) / n1)", q0="0.3 + (yw - 0.3) * (hb - w0) / (hb - hw)", q1="0.3 + (yw - 0.3) * (hb - w1) / (hb - hw)", wa="lerp(w0, w1, 0.5)", ya="(q0 + q1) / 2", t_="0.27", ym="lerp(q0, q1, t_)", wm="lerp(w0, w1, t_)", wd="w0 - (w0 + w1) * t_", c="cos(f * 90)", e="sin(f * 90)")),
     # the peak that carries the earth wire
     strut(dict(x1=f"{sx} * ht", y1="yt", z1=f"{sz} * ht", x2=f"{sx} * 0.05", y2="h", z2=f"{sz} * 0.05"), 4, 0.11, MAST, ALL, thick=0.11, pick="paint_on ? 1 + n1 % 2 : 0", **POST), strut(dict(x1="-a_ * c + a_ * e", y1="(yt + h) / 2", z1="a_ * c + a_ * e", x2="a_ * c + a_ * e", y2="(yt + h) / 2", z2="a_ * c - a_ * e"), 4, 0.06, "metal", MID, let=dict(a_="(ht + 0.05) / 2", c="cos(i * 90)", e="sin(i * 90)")), box(0.2, 0.1, 0.2, [0, "h - 0.1", 0], "metal", MID),
     arms(when="form == 0 || s == (a == 1 ? 1 : -1)", m=MAST, pick="paint_on ? 1 + a % 2 : 0"), string([0, "ay_ - 0.02", "s_ * (arm * (a == 1 ? 1 : 0.8) - 0.04)"], "nd", 6, dict(s_="k % 2 == 0 ? 1 : -1", a="floor(k / 2)", ay_=ARM_Y), when="form == 0 || s_ == (a == 1 ? 1 : -1)"),
     signs(), climbing(), lamp_red([0, "h - 0.01", 0])],
    dict(hb="w / 2", arm="reach / 2", **TOWER), loose=True, over=0.4,
    lights=[red_light([0, "h + 0.4", 0])], anchors=[anchor("wire", "power", [0, "yt - 1.1 - sp - 0.146 * nd - 0.4", "i == 0 ? arm : -arm"], 0, count=2)], facts=[fact("phases", "Fases", "Phases", "form == 0 ? 6 : 3"), fact("low", "Altura do fio mais baixo na torre", "Height of the lowest wire at the tower", "yt - 1.1 - 2 * sp - 0.146 * nd - 0.4", "m"), fact("span", "Vão usual até a próxima torre", "Usual span to the next tower", "h * 9", "m")])

# the angle tower: heavy, its strings pulled out along both spans, a jumper from one to the other
TEN = dict(k_="k", s_="k % 2 == 0 ? 1 : -1", a="floor(k / 2) % 3", way="k < 6 ? 1 : -1", ay_=ARM_Y, ya_="bend / 2", px="way * 0.42", pz="s_ * arm * (a == 1 ? 1 : 0.86)", ux="way * cos(ya_)", uz="-sin(ya_)", tilt_="8")
along = lambda t: [f"px + ux * ({t}) * cos(8)", f"ay_ - ({t}) * sin(8)", f"pz + uz * ({t}) * cos(8)"]
STR = "(0.146 * nd + 0.35)"
JUMP = dict(s_="i % 2 == 0 ? 1 : -1", a="floor(i / 2)", ay_=ARM_Y, j_=f"{STR} * cos(bend / 2) * 0.99", zj=f"s_ * arm * (a == 1 ? 1 : 0.86) - {STR} * sin(bend / 2) * 0.99", dj="0.9 + 0.07 * nd")
corner_ = recipe("pylon_corner", "Angle tower", M + "torre de ancoragem em ângulo de 10 a 60 graus, base 40 a 60% mais larga que a de suspensão, cadeias duplas na horizontal e jumper de um lado ao outro; altura de 22 a 45 m", ["w + 1.4", "h", "max(w + 1.4, reach + 0.6)"],
    [H(27, 22, 48), W(9, 6, 16, "Abertura da base", "Base width"), length("reach", "Envergadura dos braços", "Arm span", 10.4, 8, 18, "z"), angle("bend", "Ângulo da linha", "Line angle", 40, 0, 60), KV, PAINT, BEACON, stuff("metal", "Aço", "Steel", "galvanised", "metal paint"), SKIN("glass_green")],
    [feet(1.4, 0.5), lattice("n1", 0.45, "yw", "hb", "hw", 0.13, 0.24, m=MAST, pick=BAND), lattice("n2", "yw", "yt", "hw", "ht", 0.1, 0.18, m=MAST, pick=UPPER, near=False),
     # a head with two horns for the earth wires
     strut(dict(x1=f"{sx} * ht", y1="yt", z1="s * ht", x2=f"{sx} * 0.07", y2="h", z2="s * arm * 0.52"), 4, 0.12, "metal", ALL, thick=0.12, let=dict(s=sz), **POST), strut(dict(x1=f"{sx} * ht", y1="yt - 1.1", z1="s * ht", x2=f"{sx} * 0.07", y2="h - 0.1", z2="s * arm * 0.52"), 4, 0.1, "metal", MID, thick=0.1, let=dict(s=sz), **POST), box(0.24, 0.12, 0.2, [0, "h - 0.13", f"{sg} * arm * 0.52"], "metal", MID, count=2), strut(dict(x1=f"{sx} * lerp(ht, 0.07, 0.45)", y1="lerp(yt, h, 0.45)", z1="s * lerp(ht, arm * 0.52, 0.45)", x2="x1", y2="lerp(yt - 1.1, h - 0.1, 0.45)", z2="z1"), 4, 0.07, "metal", MID, let=dict(s=sz)),
     arms(reach="arm * (a == 1 ? 1 : 0.86)", blunt="0.42", up="1.1", m=MAST, pick="paint_on ? 1 + a % 2 : 0"), box(0.98, 0.14, 0.12, [0, "ay_ - 0.02", "(i % 2 == 0 ? 1 : -1) * arm * (a == 1 ? 1 : 0.86)"], "metal", MID, let=dict(a="floor(i / 2)", ay_=ARM_Y), count=6),
     # twelve strings, their yoke and clamp, a stub of wire, the jumpers underneath
     prism(0.05, [[0.135 * a, 0.135 * b] for a, b in OCTO], along("0.2 + 0.146 * q"), "skin", NEAR, let=dict(k="floor(i / nd)", q="i % nd", **TEN), count="nd > 9 ? 0 : 12 * nd", turn=[8, "atan2(ux, uz)", 0]),
     tube(0.1, [along(0.15), along("0.146 * nd + 0.15")], [0, 0, 0], "skin", [1, 1], let=dict(k="i", **TEN), count=12), strut({f"{c}{w}": e for w, t in ((1, "0.15"), (2, "0.146 * nd + 0.15")) for c, e in zip("xyz", along(t))}, 12, 0.22, "skin", FAR, thick=0.2, let=dict(k="i", **TEN), **POST), tube(0.1, [along(0.15), along("0.146 * nd + 0.15")], [0, 0, 0], "skin", NEAR, let=dict(k="i", **TEN), count="nd > 9 ? 12 : 0"), tube(0.02, [along(0), along(f"{STR} + 0.1"), along(f"{STR} + 2.6")], [0, 0, 0], "alu_natural", MID, let=dict(k="i", **TEN), count=12), box(0.12, 0.12, 0.3, [along(STR)[0], f"{along(STR)[1]} - 0.06", along(STR)[2]], "steel", MID, let=dict(k="i", **TEN), count=12, turn=[8, "atan2(ux, uz)", 0], round=0.02),
     tube(0.02, [[f"-({x})", y, z] if w < 0 else [x, y, z] for w, (x, y, z) in ((-1, ("j_ + 0.42", "ay_ - 0.146 * nd * 0.14 - 0.08", "zj")), (-1, ("j_ * 0.8 + 0.3", "ay_ - dj * 0.75", "zj + s_ * 0.05")), (1, (0, "ay_ - dj", "zj + s_ * 0.1")), (1, ("j_ * 0.8 + 0.3", "ay_ - dj * 0.75", "zj + s_ * 0.05")), (1, ("j_ + 0.42", "ay_ - 0.146 * nd * 0.14 - 0.08", "zj")))], [0, 0, 0], "alu_natural", MID, let=JUMP, count=6, bend=0.5),
     tube(0.025, [["-j_ - 0.42", "ay_ - 0.02 * nd - 0.08", "zj"], [0, "ay_ - dj", "zj + s_ * 0.1"], ["j_ + 0.42", "ay_ - 0.02 * nd - 0.08", "zj"]], [0, 0, 0], "alu_natural", FAR, let=JUMP, count=6),
     signs("3.0"), climbing(), lamp_red([0, "yt + 0.02", 0]), box(0.5, 0.06, 0.5, [0, "yt - 0.04", 0], "metal", MID, when="lit"), box("2 * ht", 0.08, 0.08, [0, "yt - 0.1", 0], "metal", MID, when="lit")],
    dict(hb="w / 2", arm="reach / 2", **{**TOWER, "n2": "3", "hw": "clamp(h * 0.04, 0.9, 1.8)", "yt": "h - 2.4"}), loose=True, over=2.6,
    lights=[red_light([0, "yt + 0.5", 0])], anchors=[anchor("wire", "power", ["i == 0 ? 4 : -4", "yt - 1.1 - sp", "arm - 1"], "i == 0 ? 90 : -90", count=2)], facts=[fact("bend", "Ângulo entre os vãos", "Angle between the spans", "180 - bend", "deg"), fact("strings", "Cadeias", "Strings", 12)])

# ------------------------------------------------------------------ a line: towers and what they carry
TX = "(g - spans / 2) * span"
WIRE = dict(g="floor(i / 8)", u="i % 8", s_="u % 2 == 0 ? 1 : -1", a="floor(u / 2)", top_="a == 3", xm="(g + 0.5 - spans / 2) * span", ay_=f"top_ ? h - 0.1 : {ARM_Y} - {hang('nd')}", zw="top_ ? 0 : s_ * (arm * (a == 1 ? 1 : 0.8) - 0.04)", dw="sag * span * (top_ ? 0.8 : 1)")


def conductor(ts, lv, r):
    return bar(r, [[f"span * {t - 0.5:.4g}", f"ay_ - dw * {4 * t * (1 - t):.4g}", 0] for t in ts], ["xm", 0, "zw"], "alu_natural", lv, let=WIRE, count="8 * spans", when="(form2 == 0 || top_ || s_ == (a == 1 ? 1 : -1)) && u < 7")


DAVIT = dict(g="floor(i / 6)", s_="i % 2 == 0 ? 1 : -1", a="floor(i / 2) % 3", ay_=ARM_Y, r_="arm * (a == 1 ? 1 : 0.8)")
line_ = recipe("power_line", "Transmission line", M + "poste tubular de aço de 22 a 45 m com 60 cm a 1,40 m de diâmetro no pé, vãos de 60 a 200 m em área urbana e 300 a 450 m no campo, flecha de 1,5 a 4% do vão, esferas laranja de 60 cm a cada 30 m no cabo para-raios", ["l + (hold == 2 ? 0.1 : 1.6)", "h", "max(reach + 0.2, hold == 1 ? h * 0.2 + 0.9 : 1.6)"],
    [length("l", "Comprimento da linha", "Line length", 90, 40, 360, "x"), H(30, 24, 48), length("reach", "Envergadura dos braços", "Arm span", 8.4, 6, 16, "z"), length("gap", "Vão máximo", "Longest span", 120, 60, 200, step=5, when="hold != 1"), number("sag", "Flecha dos cabos", "Sag", "ratio", "ratio", 0.03, 0.01, 0.06, 0.005), choice("hold", "Apoios", "Supports", "mono", ("mono", "Postes tubulares de aço", "Tubular steel poles"), ("lattice", "Torres treliçadas", "Lattice towers"), ("none", "Só os cabos", "Wires only")), choice("form2", "Circuitos", "Circuits", "double", ("double", "Dois", "Two"), ("single", "Um", "One")), KV, switch("balls", "Esferas de sinalização", "Marker balls", True), stuff("metal", "Aço", "Steel", "galvanised", "metal paint", "hold < 2"), SKIN(when="hold < 2")],
    [conductor([k / 14 for k in range(15)], MID, 0.022), conductor([0, 0.2, 0.5, 0.8, 1], FAR, 0.03), ball(0.3, ["(g + (q + 1) / (nb + 1) - spans / 2) * span", "h - 0.1 - sag * span * 0.8 * 4 * ((q + 1) / (nb + 1)) * (1 - (q + 1) / (nb + 1))", 0], ["signal_orange", "sign_white"], ALL, let=dict(g="floor(i / nb)", q="i % nb"), pick="i % 2", count="balls ? nb * spans : 0"),
     string([TX, "ay_ - 0.02", "s_ * (arm * (a == 1 ? 1 : 0.8) - 0.04)"], "nd", "6 * nt", dict(g="floor(k / 6)", s_="k % 2 == 0 ? 1 : -1", a="floor(k / 2) % 3", ay_=ARM_Y), when="form2 == 0 || s_ == (a == 1 ? 1 : -1)"),
     # tubular poles: three lengths slipped into each other, arms that rise a little
     on("hold == 0", [cyl("r0 + 0.55", 0.5, [TX, 0, 0], "concrete_fair", ALL, let=dict(g="i"), count="nt", round=0.03), cyl("r0 + 0.2", 0.06, [TX, 0.5, 0], "metal", MID, let=dict(g="i"), count="nt"), bolts("r0 + 0.12", 8, [TX.replace("g", "k"), 0.56, 0], "y", 0.2, many="nt", size=0.05), cyl("lerp(r0, r1, q / 3) + 0.012 * (3 - q)", "(h - 0.5) / 3 + 0.03", [TX, "0.5 + (h - 0.53) * q / 3", 0], "metal", MID, top="lerp(r0, r1, (q + 1) / 3) + 0.012 * (3 - q)", let=dict(g="floor(i / 3)", q="i % 3"), count="3 * nt"), cyl("r0 + 0.02", "h - 0.5", [TX, 0.5, 0], "metal", FAR, top="r1", let=dict(g="i"), count="nt"),
        tube("0.1", [[0, "ay_ + 0.02 - r_ * 0.16", "s_ * r1 * 0.9"], [0, "ay_ + 0.09", "s_ * r_ * 0.62"], [0, "ay_ + 0.09", "s_ * r_"]], [TX, 0, 0], "metal", MID, let=DAVIT, count="6 * nt", when="form2 == 0 || s_ == (a == 1 ? 1 : -1)"), strut(dict(x1=TX, y1="ay_ + 0.02 - r_ * 0.16", z1="0", x2=TX, y2="ay_ + 0.09", z2="s_ * r_"), "6 * nt", 0.2, "metal", FAR, thick=0.2, let=DAVIT, when="form2 == 0 || s_ == (a == 1 ? 1 : -1)", **POST), upright([[f"rc * {a:.4f}", f"rc * {b:.4f}"] for a, b in FOURTEEN], 0.34, [TX, "ay_ - r_ * 0.16 - 0.15", 0], "metal", MID, let=dict(g="floor(i / 3)", a="i % 3", ay_=ARM_Y, r_="arm * (a == 1 ? 1 : 0.8)", rc="lerp(r0, r1, (ay_ - r_ * 0.16) / h) + 0.06"), count="3 * nt"), box(0.02, 0.5, 0.5, [f"{TX} + r0 + 0.02", 2.4, 0], "sign_yellow", MID, let=dict(g="i"), count="nt")]),
     on("hold == 1", [lattice("n1", 0.3, "yw", "hb", "hw", towers="nt", tx=TX, near=False), lattice("n2", "yw", "yt", "hw", "ht", 0.07, 0.13, towers="nt", tx=TX, near=False, levels=False), arms(towers="nt", tx=TX, lacing=False, when="form2 == 0 || s == (a == 1 ? 1 : -1)"), strut(dict(x1=f"{TX} + {sx} * ht", y1="yt", z1="(i % 4 < 2 ? -1 : 1) * ht", x2=f"{TX} + {sx} * 0.05", y2="h", z2="(i % 4 < 2 ? -1 : 1) * 0.05"), "4 * nt", 0.11, "metal", ALL, thick=0.11, let=dict(g="floor(i / 4)"), **POST), box(0.9, 0.35, 0.9, [f"{TX} + {sx} * hb", 0, "(i % 4 < 2 ? -1 : 1) * hb"], "concrete_fair", MID, let=dict(g="floor(i / 4)"), count="4 * nt", hide="bottom")])],
    dict(spans="hold == 1 ? (l > 180 ? 2 : 1) : clamp(ceil(l / gap - 0.001), 1, 3)", span="l / spans", nt="hold == 2 ? 0 : spans + 1", hb="h * 0.1", arm="reach / 2", **{**TOWER, "n1": "3", "n2": "2"}, r0="clamp(h * 0.0165, 0.36, 0.75)", r1="r0 * 0.42", nb="clamp(round(span / 30) - 1, 1, 6)"), loose=True, over="h * 0.1 + 0.6",
    anchors=[anchor("ends", "power", ["(i - 0.5) * l", "yt - 1.1 - sp", "arm"], "i == 0 ? -90 : 90", count=2)], facts=[fact("spans", "Vãos", "Spans", "spans"), fact("span", "Comprimento de cada vão", "Length of each span", "span", "m"), fact("clear", "Altura livre no meio do vão", "Clear height at mid-span", f"yt - 1.1 - 2 * sp - {hang('nd')} - sag * span", "m")])

if __name__ == "__main__":
    sys.modules["power"] = sys.modules["__main__"]

    save(pylon, corner_, line_)
