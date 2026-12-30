"""What furniture and equipment share: cabinets, fronts that open, worktops, basins and taps, chairs, cushions, castors, screens, goods.
Every position is a formula or a number. Functions that move something give (parts, moving). `k` counts copies; `more` adds a part's own sums."""
import math
import re

from lib import *

sg, sx, sz = "(i == 0 ? -1 : 1)", "(i % 2 == 0 ? -1 : 1)", "(i < 2 ? -1 : 1)"
PULL = choice("pull", "Puxador", "Handle", "bar", ("bar", "Barra", "Bar"), ("knob", "Botão", "Knob"), ("cut", "Cava", "Finger pull"), ("none", "Sem (toque)", "None (push)"))
WOODS = "wood paint"
CABINET = lambda d="oak_natural", pt="Corpo", en="Body", id="body": stuff(id, pt, en, d, WOODS)
FRONT = lambda d="lacquer_white", pt="Frentes", en="Fronts", id="front", when=None: stuff(id, pt, en, d, "wood paint metal", when)
METAL = lambda d="steel_brushed", pt="Metal", en="Metal", id="metal", when=None: stuff(id, pt, en, d, "metal paint", when)
TOP = lambda d="granite_grey", pt="Tampo", en="Top", id="top", when=None: stuff(id, pt, en, d, "stone wood metal", when)
CLOTH = lambda d="cloth_petrol", pt="Tecido", en="Fabric", id="cloth", when=None: stuff(id, pt, en, d, "fabric leather", when)
v = lambda *t: " + ".join(f"({q})" for q in t if q not in (0, "0", None)) or "0"
on = lambda cond, parts: [{**p, "when": f"({p['when']}) && ({cond})" if "when" in p else cond} for p in flat_list(parts)]


def cuts(n):
    """Spokes round a circle, for what is drawn as a polygon."""
    return [(math.cos(math.radians(a * 360 / n)), math.sin(math.radians(a * 360 / n))) for a in range(n)]


def plain_today(parts, *instead):
    """For the pieces the game has today (`today=dict(kind=..., set=...)`): its table knows only boxes, cylinders, balls and puffs, none of them turned.
    Everything else and the small details are left out there; `instead` are the plain parts that stand in for them, drawn nowhere else."""
    out = []
    for p in flat_list(parts):
        turned = any(str(t) not in ("0", "0.0") for t in p.get("turn", []))
        out.append({**p, "today": "skip"} if p["shape"] not in ("box", "cyl", "ball", "puff") or turned or p["levels"] == NEAR else p)
    return out + [{**{k: x for k, x in p.items() if k != "levels"}, "today": "only"} for p in flat_list(list(instead))]


# ------------------------------------------------------------------ cabinets
def carcass(w, h, d, at=(0, 0, 0), m="body", t="0.018", shelves="1", columns="1", back=True, plinth="0", open_front=False, top=True, lv=MID):
    """A box of boards: sides, bottom, top (not under a sink: `top=False`), back, uprights between columns and shelves in each. `at` is the middle of its foot; its front is at z + d / 2."""
    x, y, z = at
    p = f"({plinth})"
    iw = f"(({w}) - 2 * {t})"
    cw = f"({iw} / ({columns}))"
    out = [box(t, f"({h}) - {p}", d, [v(x, f"{sg} * (({w}) - {t}) / 2"), v(y, p), z], m, ALL, count=2, round=0.001, grain="y"), box(iw, t, f"({d}) - 0.001", [x, v(y, f"i == 0 ? {p} : ({h}) - {t}"), z], m, ALL, count=2 if top else 1, hide="left right", grain="x"),
           box(t, f"({h}) - {p} - 2 * {t}", f"({d}) - 0.012", [v(x, f"-{iw} / 2 + {cw} * (i + 1)"), v(y, p, t), v(z, 0.0005)], m, lv, count=f"({columns}) - 1", hide="top bottom", grain="y"),
           box(f"{cw} - {t}", "0.016", f"({d}) - 0.03", [v(x, f"-{iw} / 2 + {cw} * (i % ({columns}) + 0.5)"), v(y, p, f"(({h}) - {p}) * (floor(i / ({columns})) + 1) / (({shelves}) + 1)"), v(z, -0.008)], m, lv if open_front else NEAR, count=f"({shelves}) * ({columns})", hide="left right", grain="x")]
    if back:
        out.append(box(iw, f"({h}) - {p} - 2 * {t}", "0.006", [x, v(y, p, t), v(z, f"-({d}) / 2 + 0.004")], m, lv, hide="left right top bottom", grain="y"))
    if plinth != "0":
        out.append(box(f"({w}) - 0.004", p, "0.016", [x, y, v(z, f"({d}) / 2 - 0.06")], m, ALL, when=f"{p} > 0.01", hide="left right top bottom", grain="x"))
    return out


def handles(n, x, y, z, moves, upright, pull="pull", m="metal", long="0.14", more=None):
    """The handle chosen by the `pull` parameter (PULL), one to each of n fronts. x, y: its middle; z: the face of the front."""
    l = dict(k="i", **(more or {}))
    turned = [0, 0, 90] if not upright else None
    rod = [[0, f"-({long}) / 2", 0], [0, f"-({long}) / 2", 0.028], [0, f"({long}) / 2", 0.028], [0, f"({long}) / 2", 0]] if upright else [[f"-({long}) / 2", 0, 0], [f"-({long}) / 2", 0, 0.028], [f"({long}) / 2", 0, 0.028], [f"({long}) / 2", 0, 0]]
    return [bar(0.0045, rod, [x, y, z], m, NEAR, let=l, count=n, when=f"{pull} == 0", moves=moves), lathe([[0, 0], [0.006, 0], [0.006, 0.012], [0.014, 0.018], [0.014, 0.026], [0, 0.028]], [x, y, z], m, NEAR, let=l, count=n, when=f"{pull} == 1", turn=[90, 0, 0], moves=moves),
            box("0.012" if upright else long, long if upright else "0.012", "0.0012", [x, v(y, f"-({long}) / 2") if upright else v(y, -0.006), v(z, 0.0003)], "shadow_gap", NEAR, let=l, count=n, when=f"{pull} == 2", moves=moves)]


def after(id, name, way, lead, wait=0.8, each=1, when=None, seconds=1.0, **k):
    """What stands behind a door, a lid or a shutter and slides out with it: it has no button of its own, stays where it is until `lead` is `wait`
    of its way open, and then comes out by `way` (x, y, z). A moving thing past the end of its path rests there: so the path is run from out to in, backwards."""
    far = " + ".join(f"pow({q}, 2)" for q in way if q != 0)
    whole = f"sqrt({far}) / {round(1 - wait, 3)}"
    return dict(id=id, name=two(*name), kind="track", level=True, axis=[0, 0, 1], at=[0, 0, 0], each=each, path=[list(way), [0, 0, 0]], start=whole, span=0.01, open=f"-{whole}", seconds=seconds, **{"with": lead}, **({"when": when} if when else {}), **k)


def behind_all(parts, id, leaves, things):
    """For `after` behind several leaves that open one by one: `id` gets `leaves` empty copies before its `things` ones, so that no single leaf
    brings out what stands behind another. A thing's own number, in the moving part's formulas, is then `i - leaves`."""
    out = []
    for p in flat_list(parts):
        if p.get("moves") == id:
            shift = lambda x: re.sub(r"\bi\b", "i_", x) if isinstance(x, str) else [shift(q) for q in x] if isinstance(x, list) else {k: shift(q) for k, q in x.items()} if isinstance(x, dict) else x
            own = {k: shift(q) if k in ("size", "at", "turn", "round", "when", "pick", "points", "path", "taper") else q for k, q in p.items() if k != "let"}
            first = [dict(id="i_", **{"is": f"i - ({leaves}) * ({p['count']}) / max(1, {things})"})]
            p = {**own, "when": f"i_ >= 0 && ({own.get('when', 1)})", "count": f"({p['count']}) * (1 + ({leaves}) / max(1, {things}))", "let": first + [{**q, "is": shift(q["is"])} for q in p.get("let", [])]}
        out.append(p)
    return out


def doors(n, x, y, z, w, h, m="front", id="door", name=("Portas", "Doors"), pull="pull", metal="metal", t="0.018", style="flat", glass="glass", high=False, pairs=True, only=None, open_=95, lv=ALL):
    """n hinged doors side by side over a width w: x the middle, y their foot, z the back of the leaf. `style`: flat, frame (a panel in a frame) or glass."""
    lw, k = f"(({w}) / ({n}))", "i"
    left = f"(({n}) == 1 || {k} % 2 == 0)" if pairs else "1"  # the side of the hinge
    cx = v(x, f"-({w}) / 2 + {lw} * (k + 0.5)")
    kw = dict(moves=id, when=only)
    out = []
    if style == "flat":
        out.append(box(f"{lw} - 0.003", f"({h}) - 0.003", t, [cx, v(y, 0.0015), v(z, f"{t} / 2")], m, lv, let=dict(k="i"), count=n, round=0.0015, grain="y", **kw))
    else:
        out += [box("0.06", f"({h}) - 0.003", t, [v(x, f"-({w}) / 2 + {lw} * (k + 0.5) + {sx} * ({lw} / 2 - 0.0315)"), v(y, 0.0015), v(z, f"{t} / 2")], m, lv, let=dict(k="floor(i / 2)"), count=f"({n}) * 2", round=0.0015, grain="y", **kw), box(f"{lw} - 0.123", "0.06", t, [cx, v(y, f"i % 2 == 0 ? 0.0015 : ({h}) - 0.0615"), v(z, f"{t} / 2")], m, lv, let=dict(k="floor(i / 2)"), count=f"({n}) * 2", hide="left right", round=0.0015, grain="x", **kw),
                box(f"{lw} - 0.121", f"({h}) - 0.121", "0.005" if style == "glass" else "0.009", [cx, v(y, 0.0605), v(z, f"{t} / 2")], glass if style == "glass" else m, lv, let=dict(k="i"), count=n, hide="left right top bottom", grain="y", **kw)]
    hy = v(y, f"({h}) - 0.14") if not high else v(y, 0.14)
    hs = handles(n, v(x, f"-({w}) / 2 + {lw} * (k + 0.5) + ({left.replace('i %', 'k %')} ? 1 : -1) * ({lw} / 2 - 0.035)"), hy, v(z, t), id, True, pull, metal)
    out += on(only, hs) if only else hs
    move = dict(id=id, name=two(*name), kind="hinge", axis=[0, 1, 0], each=n, at=[v(x, f"-({w}) / 2 + {lw} * ({left} ? i : i + 1)"), 0, v(z, t)], open=f"{left} ? -{open_} : {open_}", seconds=0.7)
    return out, move


def drawers(columns, rows, x, y, z, w, h, d, m="front", inner="body", id="drawer", name=("Gavetas", "Drawers"), pull="pull", metal="metal", t="0.018", out_=0.8, only=None):
    """Drawers in columns and rows, with their boxes behind: z is the back of the front, d how deep the box goes."""
    lw, lh, n = f"(({w}) / ({columns}))", f"(({h}) / ({rows}))", f"({columns}) * ({rows})"
    cx, cy = v(x, f"-({w}) / 2 + {lw} * (k % ({columns}) + 0.5)"), v(y, f"{lh} * floor(k / ({columns}))")
    kw = dict(moves=id, when=only)
    one = dict(k="i")
    parts = [box(f"{lw} - 0.003", f"{lh} - 0.003", t, [cx, v(cy, 0.0015), v(z, f"{t} / 2")], m, ALL, let=one, count=n, round=0.0015, grain="x", **kw),
             box("0.012", f"{lh} * 0.62", f"({d}) - 0.02", [v(cx, f"{sx} * ({lw} / 2 - 0.03)"), v(cy, f"{lh} * 0.12"), v(z, f"-({d}) / 2")], inner, NEAR, let=dict(k="floor(i / 2)"), count=f"{n} * 2", hide="bottom", grain="z", **kw), box(f"{lw} - 0.06", "0.008", f"({d}) - 0.026", [cx, v(cy, f"{lh} * 0.12"), v(z, f"-({d}) / 2")], inner, NEAR, let=one, count=n, hide="left right", **kw), box(f"{lw} - 0.06", f"{lh} * 0.62", "0.012", [cx, v(cy, f"{lh} * 0.12"), v(z, f"-({d}) + 0.0175")], inner, NEAR, let=one, count=n, hide="bottom left right", **kw)]
    hs = handles(n, cx, v(cy, f"{lh} * 0.62"), v(z, t), id, False, pull, metal, long=f"min(0.16, {lw} * 0.45)")
    parts += on(only, hs) if only else hs
    return parts, dict(id=id, name=two(*name), kind="slide", axis=[0, 0, 1], each=n, open=f"({d}) * {out_}", seconds=0.6)


def worktop(w, d, y, m="top", t="0.03", at=(0, 0), splash="0", lv=ALL):
    """A worktop with its front edge eased, and an upstand against the wall if asked."""
    x, z = at
    out = [box(w, t, d, [x, y, z], m, lv, round=0.003, grain="x")]
    if splash != "0":
        out.append(box(w, splash, "0.012", [x, v(y, t), v(z, f"-({d}) / 2 + 0.006")], m, lv, round=0.002, when=f"({splash}) > 0.01", grain="x"))
    return out


# ------------------------------------------------------------------ water
def ring_box(w, d, h, t, at, m, lv=ALL, floor_t="0.008", when=None, count=None, let=None):
    """An open box: four walls and a floor. For sinks, planters, trays, drawers without a front. `at`: the middle of its foot."""
    x, y, z = at
    c = f"({count}) * 2" if count else 2
    s = sg if not count else sx
    kw = dict(when=when, let=let)
    return [box(w, h, t, [x, y, v(z, f"{s} * (({d}) - ({t})) / 2")], m, lv, count=c, round=0.0015, **kw), box(t, h, f"({d}) - 2 * ({t})", [v(x, f"{s} * (({w}) - ({t})) / 2"), y, z], m, lv, count=c, round=0.0015, hide="front back", **kw), box(f"({w}) - 2 * ({t})", floor_t, f"({d}) - 2 * ({t})", [x, y, z], m, lv, count=count, hide="left right front back", **kw)]


def counter_with_sink(w, d, y, sw, sd, m="top", sink="steel_brushed", t="0.03", x="0", z="0", sz_="0.02", deep="0.18", bowls="1", gap="0.04"):
    """A worktop with real holes and the bowls that hang in them. sw, sd: one bowl; sz_: how far the bowls stand forward of the middle."""
    span = f"(({bowls}) * ({sw}) + (({bowls}) - 1) * ({gap}))"
    bx = v(x, f"-{span} / 2 + (({sw}) + ({gap})) * k + ({sw}) / 2")
    zz = v(z, sz_)
    front, back = f"(({d}) / 2 - ({sz_}) - ({sd}) / 2)", f"(({d}) / 2 + ({sz_}) - ({sd}) / 2)"
    out = [box(w, t, front, [x, y, v(z, f"({d}) / 2 - {front} / 2")], m, ALL, joined=True), box(w, t, back, [x, y, v(z, f"-({d}) / 2 + {back} / 2")], m, ALL, joined=True), box(f"(({w}) - {span}) / 2", t, sd, [v(x, f"{sg} * (({w}) + {span}) / 4"), y, zz], m, ALL, count=2, hide="front back", joined=True), box(gap, t, sd, [v(x, f"-{span} / 2 + (({sw}) + ({gap})) * (i + 1) - ({gap}) / 2"), y, zz], m, ALL, count=f"({bowls}) - 1", hide="front back", joined=True)]
    out += [box(f"q < 2 ? ({sw}) + 0.006 : 0.004", f"{deep}", f"q < 2 ? 0.004 : ({sd})", [v(bx, f"q < 2 ? 0 : (q == 2 ? -1 : 1) * (({sw}) / 2 + 0.001)"), v(y, t, f"-({deep}) + 0.001"), v(zz, f"q < 2 ? (q == 0 ? -1 : 1) * (({sd}) / 2 + 0.001) : 0")], sink, MID, let=dict(k="floor(i / 4)", q="i % 4"), count=f"({bowls}) * 4"), box(sw, 0.004, sd, [bx, v(y, t, f"-({deep})"), zz], sink, ALL, let=dict(k="i"), count=bowls, hide="left right front back"), cyl(0.04, 0.003, [bx, v(y, t, f"-({deep}) + 0.004"), v(zz, f"-({sd}) * 0.18")], "steel", NEAR, let=dict(k="i"), count=bowls, hide="bottom"), cyl(0.026, 0.0035, [bx, v(y, t, f"-({deep}) + 0.004"), v(zz, f"-({sd}) * 0.18")], "shadow_gap", NEAR, let=dict(k="i"), count=bowls, hide="bottom")]
    return out


def tap(at, m="metal", kind="high", count=None, let=None, when=None, reach="0.17"):
    """A mixer: `high` swan neck, `low` for a basin, `wall` out of the wall. `at`: its foot; the water falls in front (+z)."""
    kw = dict(count=count, let=let, when=when)
    if kind == "high":
        return [cyl(0.024, 0.01, at, m, NEAR, round=0.002, **kw), tube(0.012, [[0, 0, 0], [0, 0.3, 0], [0, 0.36, f"({reach}) * 0.35"], [0, 0.3, reach], [0, 0.24, reach]], at, m, MID, bend=0.06, **kw), tube(0.007, [[0.02, 0.06, 0], [0.085, 0.085, 0]], at, m, NEAR, **kw)]
    if kind == "low":
        return [cyl(0.023, 0.008, at, m, NEAR, round=0.002, **kw), tube(0.014, [[0, 0, 0], [0, 0.11, 0], [0, 0.125, f"({reach}) * 0.5"], [0, 0.1, f"({reach}) * 0.8"]], at, m, MID, bend=0.03, **kw), tube(0.006, [[0, 0.106, -0.003], [0, 0.165, -0.03]], at, m, NEAR, **kw)]
    return [cyl(0.03, 0.01, [at[0], v(at[1], -0.005), v(at[2], 0.005)], m, NEAR, turn=[90, 0, 0], **kw), tube(0.012, [[0, 0, 0], [0, 0, reach], [0, -0.03, reach]], at, m, MID, bend=0.02, **kw), tube(0.006, [[0.045, 0, 0.02], [0.1, 0.0, 0.035]], at, m, NEAR, **kw)]


# ------------------------------------------------------------------ to sit on
def cushion(w, h, d, at, m="cloth", lv=ALL, crown=0.014, seam=0.004, **k):
    """A seat or a back with volume and its cord: never a hard box."""
    return puff(w, h, d, at, m, lv, round=f"min(0.045, min({h}, {d}) * 0.42)", crown=crown, seam=seam, **k)


def legs4(w, d, h, size=0.03, m="frame", lean=4, at=(0, 0, 0), square=False, lv=ALL, foot=True):
    """Four legs that open outwards by `lean` degrees; w, d: their feet's outside. Their tops end at h."""
    x, y, z = at
    off = f"({h}) * tan({lean})"
    px, pz = f"(({w}) - ({size})) / 2", f"(({d}) - ({size})) / 2"
    make = bar if square else tube
    out = [make(f"({size}) / 2", [[f"{sx} * ({px})", 0.004 if foot else 0, f"{sz} * ({pz})"], [f"{sx} * ({px} - {off})", h, f"{sz} * ({pz} - {off})"]], [x, y, z], m, lv, count=4)]
    if foot:
        out.append(cyl(f"({size}) * 0.55", 0.006, [v(x, f"{sx} * ({px})"), y, v(z, f"{sz} * ({pz})")], "rubber", NEAR, count=4))
    return out


def castors(n, x, z, m="plastic_black", r="0.025", y="0", let=None):
    """Twin wheels under a fork, one at each (x, z); x, z and `let` speak of k, the number of the castor."""
    return [cyl(r, 0.016, [v(x, f"{sx} * 0.013"), v(y, f"({r}) - 0.008"), z], m, NEAR, let=dict(k="floor(i / 2)", **(let or {})), count=f"({n}) * 2", turn=[0, 0, 90], round=0.003), cyl(0.008, "0.03", [x, v(y, f"({r}) * 1.6"), z], "steel", NEAR, let=dict(k="i", **(let or {})), count=n), box("0.05", f"({r}) * 2", "0.05", [x, y, z], m, FROM_MID, let=dict(k="i", **(let or {})), count=n)]


# ------------------------------------------------------------------ screens and goods
def screen(w, h, at, lean=0, look="app", m="screen_dark", lv=ALL, turn_y=0, moves=None):
    """A dark glass with an invented picture on it. at: the middle of its face; `look`: app, chart, list, map, clock."""
    x, y, z = at
    t = [lean, turn_y, 0] if (lean or turn_y) else None
    c, s = f"cos({lean})", f"sin({lean})"
    on_ = lambda u, r, lift: [v(x, u), v(y, f"({r}) * {c}", f"-({lift}) * {s}"), v(z, f"({r}) * {s}", f"({lift}) * {c}")]  # a point on the leaning face (turn_y is for the caller to avoid with lean)
    tile = lambda u, r, a, b, q, **k: box(a, b, 0.0008, [on_(u, r, 0.0018)[0], v(on_(u, r, 0.0018)[1], f"-({b}) / 2"), on_(u, r, 0.0018)[2]], q, NEAR, turn=t, hide="back left right top bottom", moves=moves, **k)
    out = [box(w, h, 0.003, [x, v(y, f"-({h}) / 2"), z], m, lv, turn=t, moves=moves)]
    W, H = f"({w})", f"({h})"
    if look == "app":
        out += [tile(0, f"{H} * 0.4", f"{W} * 0.92", f"{H} * 0.1", "screen_blue"), tile(f"-{W} * 0.3 + {W} * 0.3 * (i % 3)", f"{H} * 0.16 - {H} * 0.27 * floor(i / 3)", f"{W} * 0.25", f"{H} * 0.2", ["screen_white", "screen_green", "screen_orange"], count=6, pick="i % 3"), tile(0, f"-{H} * 0.41", f"{W} * 0.92", f"{H} * 0.06", "screen_white")]
    if look == "chart":
        out += [tile(f"-{W} * 0.36 + {W} * 0.09 * i", f"-{H} * 0.34 + {H} * (0.12 + 0.4 * rand(i + 3)) / 2", f"{W} * 0.06", f"{H} * (0.12 + 0.4 * rand(i + 3))", "screen_blue", count=9), tile(0, f"{H} * 0.38", f"{W} * 0.86", f"{H} * 0.06", "screen_white")]
    if look == "list":
        out += [tile(f"-{W} * 0.05", f"{H} * 0.36 - {H} * 0.13 * i", f"{W} * (0.5 + 0.28 * rand(i))", f"{H} * 0.05", "screen_white", count=6), tile(f"{W} * 0.38", f"{H} * 0.36 - {H} * 0.13 * i", f"{W} * 0.1", f"{H} * 0.05", "screen_green", count=6)]
    return out


def boxes_on(n, x, y, z, w, d, h, mats, seed="0", lv=NEAR, moves=None, let=None):
    """n packets standing in a row over a width w: each has its own width, height and colour. y may use k."""
    l = dict(k="i", **(let or {}), wk=f"({w}) / ({n})")
    return [box(f"wk * (0.72 + 0.2 * rand(k * 5 + 1 + {seed}))", f"({h}) * (0.6 + 0.4 * rand(k * 5 + 2 + {seed}))", f"({d}) * (0.7 + 0.25 * rand(k * 5 + 3 + {seed}))", [v(x, f"-({w}) / 2 + wk * (k + 0.5)"), y, z], mats, lv, let=l, count=n, pick=f"floor(rand(k * 5 + 4 + {seed}) * {len(mats) - 0.01})", round=0.002, moves=moves)]


def bottles(n, x, y, z, w, mats=("glass_green", "glass_amber", "glass_smoke"), h="0.29", r="0.036", lv=NEAR, let=None, moves=None, cap=True):
    """n bottles in a row over a width w."""
    l = dict(k="i", **(let or {}), hb=f"({h}) * (0.85 + 0.2 * rand(k * 3 + 1))")
    return [lathe([[r, 0], [r, "hb * 0.57"], [f"({r}) * 0.88", "hb * 0.655"], [f"({r}) * 0.5", "hb * 0.745"], [f"({r}) * 0.38", "hb * 0.82"], [f"({r}) * 0.38", "hb"], *([[0, "hb"]] if cap else [])], [v(x, f"-({w}) / 2 + ({w}) / ({n}) * (k + 0.5)"), y, z], list(mats), lv, let=l, count=n, pick=f"floor(rand(k * 3 + 2) * {len(mats) - 0.01})", moves=moves)]


SOLE = [[-0.020, 0.140], [-0.036, 0.118], [-0.044, 0.075], [-0.039, 0.02], [-0.034, -0.03], [-0.038, -0.085], [-0.032, -0.120], [-0.014, -0.136], [0.014, -0.136], [0.032, -0.120], [0.038, -0.085], [0.034, -0.03], [0.039, 0.02], [0.044, 0.075], [0.036, 0.118], [0.020, 0.140]]  # from above, its toe to the front


LAST = [(-0.128, 0.020, 0.030, 0.034), (-0.112, 0.031, 0.040, 0.056), (-0.075, 0.034, 0.043, 0.059), (-0.035, 0.034, 0.039, 0.053), (0.005, 0.035, 0.032, 0.042), (0.045, 0.040, 0.026, 0.031), (0.085, 0.041, 0.022, 0.026), (0.115, 0.032, 0.019, 0.021), (0.134, 0.015, 0.016, 0.011)]  # along the foot: half width, middle height, how far up from it


def shoe(at, mats, soles, pick, pick_sole, lv=NEAR, plain=False, **own):
    """One shoe, its toe to the front: `at` is the ground under its middle. `plain`: one of many in a cupboard."""
    x, y, z = at
    last = [LAST[k] for k in (1, 3, 5, 7, 8)] if plain else LAST
    return [upright(SOLE[1::3] if plain else SOLE, 0.018, at, soles, NEAR, pick=pick_sole, **own), skin([[0, h_, z_] for z_, _, h_, _ in last], [[w_, h_ - 0.012, up] for _, w_, h_, up in last], at, mats, lv, pick=pick, steps=1, around=8 if plain else 10, square=0.25, **own),
            lathe([[0.024, 0], [0, 0.005]] if plain else [[0.024, 0], [0.0225, 0.006], [0, 0.0045]], [x, f"{y} + 0.0935", f"({z}) - 0.077"], "shadow_gap", NEAR, oval=0.72, **own),
            None if plain else skin([[0, 0.098, -0.048], [0, 0.071, 0.012], [0, 0.058, 0.034]], [[0.014, 0.006], [0.016, 0.0055], [0.008, 0.003]], at, mats, NEAR, pick=pick, steps=1, around=6, **own)]


GOODS = ["plastic_red", "plastic_blue", "plastic_yellow", "plastic_green", "plastic_white", "plastic_orange", "cardboard"]


def fire(at, wide, tall, many=1, m="fire", seed=0, levels=ALL, let=None, **k):
    """Flames: each is three cards that cross, of a material whose finish is a flame. `q` is the flame's number, for `at`, `wide`, `tall` and `let`."""
    return part("card", m, levels, at, size=[wide, tall], picture="flame", count=f"3 * ({many})", let={"q": "floor(i / 3)", **(let or {})}, turn=[0, f"60 * (i % 3) + 60 * rand(q + {seed})", 0], **k)
