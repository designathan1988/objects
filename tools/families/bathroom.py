"""Bathroom ceramics: toilets, bidet, washbasin, urinal and baths. Usage: python tools/families/bathroom.py
Porcelain is drawn as one skin: a wall's outline (how far out from the plan, height) carried round a plan of arcs and straights that meet
without a corner, by lathes and prisms. bathroom2.py uses the same helpers for what is metal, glass and paper."""
from parts import *
import parts as shared

M = "Market sizes: "
W = lambda d, lo, hi, pt="Largura", en="Width", **k: length("w", pt, en, d, lo, hi, "x", **k)
D = lambda d, lo, hi, pt="Profundidade", en="Depth", **k: length("d", pt, en, d, lo, hi, "z", **k)
H = lambda d, lo, hi, pt="Altura", en="Height", **k: length("h", pt, en, d, lo, hi, "y", **k)
WARE = lambda pt="Louça", en="Ware", id="ware", d="porcelain", kinds="ceramic": stuff(id, pt, en, d, kinds)
CHROME = lambda pt="Metais", en="Fittings", when=None: METAL("chrome", pt, en, when=when)


# ------------------------------------------------------------------ plans and skins
class Dee:
    """A plan whose front is three arcs that meet without a corner. `half` its half width, `front` how far its tip is from its origin, `rc` the radius
    of its flanks, `phi` half the angle of its nose; behind, straight to `back` (corners `rb`, or open against a wall when None) or, without `back`,
    the same as in front. rc under half: a soft rectangle; over it: an egg. `sums()` go in the recipe's `let`."""

    def __init__(s, k, half, front, rc, phi, back=None, rb=None, at=("0", "0")):
        s.k, s.half, s.front, s.rc, s.phi, s.back, s.rb, s.at = k, half, front, rc, phi, back, rb, at
        s.f, s.zf, s.zc = k + "f", k + "z", k + "c"

    def sums(s):
        return {s.f: f"({s.rc}) + (({s.half}) - ({s.rc})) / sin({s.phi})", s.zf: f"({s.front}) - {s.f}", s.zc: f"{s.zf} + ({s.f} - ({s.rc})) * cos({s.phi})"}

    def like(s, back, rb=None):
        return Dee(s.k, s.half, s.front, s.rc, s.phi, back, rb, s.at)

    def pieces(s):
        cx, side = f"({s.half}) - ({s.rc})", 90 - s.phi
        out = [("arc", "0", s.zf, s.f, side, 2 * s.phi), ("arc", cx, s.zc, s.rc, 0, side), ("arc", f"-({cx})", s.zc, s.rc, 90 + s.phi, side)]
        if s.back is None:
            out += [("arc", "0", f"-{s.zf}", s.f, 270 - s.phi, 2 * s.phi), ("arc", cx, f"-{s.zc}", s.rc, -side, side), ("arc", f"-({cx})", f"-{s.zc}", s.rc, 180, side)]
        end = f"-{s.zc}" if s.back is None else f"-(({s.back}) - ({s.rb or 0}))"
        out += [("run", s.half, f"({s.zc} + ({end})) / 2", 0, f"{s.zc} - ({end})"), ("run", f"-({s.half})", f"({s.zc} + ({end})) / 2", 180, f"{s.zc} - ({end})")]
        if s.back is not None and s.rb:
            bx = f"({s.half}) - ({s.rb})"
            out += [("arc", bx, end, s.rb, -90, 90), ("arc", f"-({bx})", end, s.rb, 180, 90), ("run", "0", f"-({s.back})", -90, f"2 * ({bx})")]
        return out

    def outline(s, o="0", dx="0", dz="0"):
        """The plan `o` further out, as an `upright` outline (x, -z), moved by dx, dz."""
        jx, jz, wide = f"({s.f} + ({o})) * sin({s.phi})", f"({s.zf} + ({s.f} + ({o})) * cos({s.phi}))", f"(({s.half}) + ({o}))"
        flank, nose = f"(({s.rc}) + ({o})) * (1 - cos({(90 - s.phi) / 2}))", f"({s.f} + ({o})) * (1 - cos({s.phi}))"
        if s.back is None:
            pts = [[jx, f"-{jz}", 0, flank], [wide, f"-{s.zc}"], [wide, s.zc, 0, flank], [jx, jz, 0, nose], [f"-({jx})", jz, 0, flank], [f"-{wide}", s.zc], [f"-{wide}", f"-{s.zc}", 0, flank], [f"-({jx})", f"-{jz}", 0, nose]]
        else:
            far, r = f"({s.back}) + ({o if s.rb else 0})", f"max(0, ({s.rb or 0}) + ({o}))" if s.rb else 0
            pts = [[jx, f"-{jz}", 0, flank], [wide, f"-{s.zc}"], [wide, far, r], [f"-{wide}", far, r], [f"-{wide}", f"-{s.zc}", 0, flank], [f"-({jx})", f"-{jz}", 0, nose]]
        return moved(pts, dx, dz)


class Rect:
    """A rectangle with round corners, half wide, half deep: the same helpers as `Dee`."""

    def __init__(s, half, deep, r, at=("0", "0")):
        s.half, s.deep, s.r, s.at = half, deep, r, at

    def pieces(s):
        x, z = f"({s.half}) - ({s.r})", f"({s.deep}) - ({s.r})"
        return [("arc", x, z, s.r, 0, 90), ("arc", f"-({x})", z, s.r, 90, 90), ("arc", f"-({x})", f"-({z})", s.r, 180, 90), ("arc", x, f"-({z})", s.r, 270, 90),
                ("run", s.half, "0", 0, f"2 * ({z})"), ("run", f"-({s.half})", "0", 180, f"2 * ({z})"), ("run", "0", s.deep, 90, f"2 * ({x})"), ("run", "0", f"-({s.deep})", 270, f"2 * ({x})")]

    def outline(s, o="0", dx="0", dz="0"):
        x, z, r = f"(({s.half}) + ({o}))", f"(({s.deep}) + ({o}))", f"max(0, ({s.r}) + ({o}))"
        return moved([[x, f"-{z}", r], [x, z, r], [f"-{x}", z, r], [f"-{x}", f"-{z}", r]], dx, dz)


def moved(points, dx, dz):
    return points if (dx, dz) == ("0", "0") else [[v(p[0], dx), v(p[1], f"-({dz})"), *p[2:]] for p in points]


def skin(plan, wall_, m, lv=MID, y="0", **k):
    """A wall's outline [out, height, round, bow], up the outside or down the inside, and closed by a point buried in the body, carried round the plan."""
    parts, (x, z) = [], plan.at
    for p in plan.pieces():
        if p[0] == "arc":
            _, cx, cz, r, start, sweep = p
            parts.append(lathe([[v(r, q[0]), *q[1:]] for q in wall_], [v(x, cx), y, v(z, cz)], m, lv, sweep=sweep, turn=[0, -(start + sweep), 0], **k))
        else:
            _, cx, cz, way, long = p
            parts.append(prism(f"max(0.001, {long})", wall_, [v(x, cx), y, v(z, cz)], m, lv, turn=[0, -way, 0], **{**k, "when": f"({long}) > 0.002" + (f" && ({k['when']})" if "when" in k else "")}))
    return parts


def plate(plan, h, y, m, lv=MID, o="0", hole=None, ho="0", **k):
    """The plan filled, h thick, its foot at y; `hole`: another plan cut out of it, `ho` further out."""
    if hole:
        k["holes"] = [hole.outline(ho, v(hole.at[0], f"-({plan.at[0]})"), v(hole.at[1], f"-({plan.at[1]})"))]
    return upright(plan.outline(o), h, [plan.at[0], y, plan.at[1]], m, lv, **k)


# ------------------------------------------------------------------ the pan of a toilet or a bidet
def pan(tip, back, x="0", hung="0", water=True):
    """A bowl with its nose at z = tip and its tail `back` behind the plan's origin (30 cm behind the nose). `hung`: 1 where it hangs on the wall.
    `hw` is its half width, `foot` 0 for a curved foot, 1 for a closed one. Gives (parts, sums, plan, the hole's plan)."""
    zo = f"{tip} - 0.3"
    body = Dee("p", "hw", 0.3, "hw * 1.4", 55, back, None, (x, zo))
    hole = Dee("q", "hw * 0.74", "hw * 0.95", "hw * 1.11", 50, at=(x, f"{tip} - 0.048 - hw * 0.95"))
    foot_wall = [["fo", 0], ["fo", 0.02, 0.012], *[[f"nk + (fo - nk) * {round((1 - t) ** 2, 3)}", f"0.032 + (rim * 0.3 - 0.032) * {t}"] for t in (0, 0.4, 1)], *[[f"nk * {round(1 - t * t * (3 - 2 * t), 3)}", f"rim * 0.3 + (rim * 0.7 - 0.07) * {t}"] for t in (0.2, 0.42, 0.62, 0.82)], [0, "rim - 0.07"], [0, "rim - 0.024"], [-0.105, "rim * 0.6"], [-0.105, 0]]
    hung_wall = [[-0.1, "rim - 0.29"], *[[f"-0.1 * {round(1 - (1 - (1 - t) ** 2) ** 0.5, 3)}", f"rim - 0.29 + 0.19 * {t}"] for t in (0.05, 0.16, 0.34, 0.6)], [0, "rim - 0.1"], [0, "rim - 0.024"], [-0.102, "rim - 0.12"]]
    parts = []
    if hung != "1":
        k = {} if hung == "0" else dict(when=f"!({hung})")
        parts += skin(body, foot_wall, "ware", **k) + [box("hw * 2 - 0.2", "rim - 0.04", 0.01, [x, 0, v(zo, f"-({back})", 0.006)], "ware", **k)]
    if hung != "0":
        k = {} if hung == "1" else dict(when=hung)
        parts += skin(body, hung_wall, "ware", **k) + [plate(body, 0.012, "rim - 0.29", "ware", NEAR, o="-0.098", **k)]
    parts += [plate(body.like(back, "0.03"), 0.038, "rim - 0.038", "ware", o="0.003", hole=hole, round=0.011),
              skin(hole, [[0.001, "rim - 0.016"], [0.001, "rim - 0.05"], [-0.04, "rim - 0.17", 0.07], ["-hw * 0.4", "rim - 0.215"], [-0.036, "rim - 0.217"], [0.01, "rim - 0.1"]], "ware"),
              plate(hole, 0.01, "rim - 0.224", "ware", o="-hw * 0.38")]
    if water:
        parts += [plate(hole, 0.004, "rim - 0.19", "water", NEAR, o="-hw * 0.3"), cyl(0.03, 0.0015, [x, "rim - 0.214", hole.at[1]], "shadow_gap", NEAR, hide="bottom")]
    return parts, {**body.sums(), **hole.sums()}, body, hole


def seat_and_lid(body, hole, zp, x="0"):
    """A seat and a lid on hinges at z = zp, both of the bowl's own plan."""
    top = body.like(f"({body.at[1]}) - ({zp}) - 0.006", "0.045")
    parts = [plate(top, 0.017, "sit - 0.017", "seat", o="0.003", hole=hole, ho="-0.012", round=0.007, moves="seat"), plate(top, 0.015, "sit + 0.003", "seat", ALL, o="0.001", round=0.007, moves="lid"),
             box(0.036, "sit - rim + 0.014", 0.024, [v(x, f"{sg} * 0.075"), "rim", f"{zp} - 0.012"], "metal", NEAR, count=2, round=0.004), box(0.02, "sit - 0.0175 - rim", 0.012, [v(x, f"{sx} * hw * 0.84"), "rim", f"i < 2 ? {body.at[1]} + 0.07 : {zp} + 0.06"], "rubber", NEAR, count=4, hide="bottom")]
    move = lambda id, pt, en, open_=-94, **k: dict(id=id, name=two(pt, en), kind="hinge", axis=[1, 0, 0], at=[x, "sit + 0.001", zp], open=open_, seconds=0.8, **k)
    return parts, [move("lid", "Tampa", "Lid"), move("seat", "Assento", "Seat", "both ? -94 : 0", **{"with": "lid"})]  # never the seat alone: it would go through the lid


def cistern(w, h, y, z, x, **k):
    """A close-coupled cistern from y to h, its lid and its two-part button; z: its middle."""
    body, d = Rect(f"({w}) / 2 - 0.006", "0.085", "0.045", (x, z)), dict(k)
    tall = f"(({h}) - 0.034 - ({y}))"
    return [skin(body, [[-0.02, 0], [-0.007, 0.012, 0.014], [0, f"{tall} * 0.55"], [0, f"{tall} + 0.01"], [-0.044, f"{tall} * 0.5"]], "ware", NEAR, y, **d), plate(body, 0.01, v(y, 0.0004), "ware", NEAR, o="-0.018", **d), plate(body, 0.03, f"({h}) - 0.034", "ware", ALL, o="0.004", round=0.011, **d),
            cyl(0.027, 0.0025, [x, f"({h}) - 0.0045", z], "metal", NEAR, hide="bottom", **d), lathe([[0.0, 0.002], [0.0, 0.0045], [0.0225, 0.0045], [0.0225, 0.0]][::-1], [v(x, "(i == 0 ? 1 : -1) * 0.0008"), f"({h}) - 0.0045", z], "metal", NEAR, count=2, sweep=180, turn=[0, "i == 0 ? -90 : 90", 0], **d),
            box(f"({w}) - 0.012", f"({h}) - 0.034 - ({y})", 0.17, [x, y, z], "ware", FROM_MID, **d)]


def wall_valve(x, y, z, w="0.12", h="0.12"):
    """A flush plate on the wall with its two buttons; y: its middle, z: the wall."""
    return [box(w, h, 0.012, [x, v(y, f"-({h}) / 2"), v(z, 0.0065)], "metal", ALL, round=0.004), box(f"({w}) * 0.42", f"({h}) * 0.7", 0.006, [v(x, f"{sg} * ({w}) * 0.225"), v(y, f"-({h}) * 0.35"), v(z, 0.0135)], "metal", NEAR, count=2, round=0.002, hide="back")]


def hose(x, y, z, top, tx, tz, **k):
    """An angle valve on the wall and the flexible tube that climbs from it to (tx, top, tz)."""
    return [cyl(0.022, 0.006, [x, v(y, -0.003), v(z, 0.0035)], "metal", NEAR, turn=[90, 0, 0], round=0.002, **k), tube(0.009, [[x, y, z], [x, y, v(z, 0.05)]], [0, 0, 0], "metal", NEAR, **k), ball(0.014, [x, y, v(z, 0.05)], "metal", NEAR, **k),
            tube(0.006, [[x, y, v(z, 0.05)], [x, v(y, "0.05"), v(z, 0.055)], [tx, f"({top}) - 0.05", tz], [tx, top, tz]], [0, 0, 0], "metal", NEAR, bend=0.03, **k)]


SEAT = stuff("seat", "Assento e tampa", "Seat and lid", "plastic_china", "paint wood plastic")
BOTH = switch("both", "O assento sobe com a tampa", "The seat goes up with the lid", False)
SIT = lambda d, lo, hi: length("sit", "Altura do assento", "Seat height", d, lo, hi, step=0.005)
FOOT = choice("foot", "Pé", "Foot", "curved", ("curved", "Curvo", "Curved"), ("closed", "Fechado até o piso", "Closed to the floor"))
FLUSH = lambda d: choice("flush", "Descarga", "Flush", d, ("cistern", "Caixa acoplada", "Close-coupled cistern"), ("valve", "Válvula na parede", "Wall valve"))
FEET = dict(fo="foot == 0 ? -0.062 : -0.03", nk="foot == 0 ? -0.088 : -0.034")
CAPS = lambda tip, x="0": cyl(0.009, 0.012, [v(x, f"{sg} * (hw + fo - 0.004)"), 0.02, f"{tip} - 0.33"], "plastic_white", NEAR, count=2, turn=[0, 0, 90])  # over the bolts of the foot


def floor_pan(tip, wall_z, x="0"):
    """What the toilet and the accessible toilet share: the pan, its seat, its cistern or its valve. wall_z: the wall's face."""
    zc = f"{wall_z} + 0.097"
    bowl, sums, body, hole = pan(tip, f"{tip} - 0.3 - ({wall_z}) - (flush == 0 ? 0.03 : 0.075)", x)
    tops, moves = seat_and_lid(body, hole, f"({wall_z} + 0.232)", x)
    parts = [bowl, tops, CAPS(tip, x), cistern("cw", "ch", "rim + 0.004", zc, x, when="flush == 0"), hose(v(x, "-cw / 2 + 0.03"), 0.18, wall_z, "rim + 0.02", v(x, "-cw / 2 + 0.05"), zc, when="flush == 0"),
             on("flush == 1", [tube(0.021, [[x, "rim - 0.085", v(wall_z, 0.001)], [x, "rim - 0.085", v(wall_z, 0.09)]], [0, 0, 0], "metal"), cyl(0.04, 0.008, [x, "rim - 0.089", v(wall_z, 0.0045)], "metal", NEAR, turn=[90, 0, 0]), wall_valve(x, 1.04, wall_z)]),
             box("hw * 1.5", "rim * 0.55", f"{tip} - ({wall_z}) - 0.17", [x, 0, f"({tip} + ({wall_z})) / 2 - 0.03"], "ware", FAR), plate(body.like(f"{tip} - 0.3 - ({wall_z}) - 0.05"), "rim * 0.45", "rim * 0.55", "ware", FAR)]
    return parts, sums, moves


parts, sums, moves = floor_pan("d / 2", "-d / 2")
toilet = recipe("toilet", "Toilet", M + "close-coupled toilet of 36 to 46 cm by 66 to 78 cm and 76 to 82 cm high, seat at 40-44 cm, waste outlet 30 cm from the wall, flush valve at 1.00-1.10 m", ["flush == 0 ? w : min(w, 2 * hw + 0.01)", "flush == 0 ? h : 1.1", "d"],
    [W(0.45, 0.36, 0.5), D(0.7, 0.66, 0.8), H(0.8, 0.7, 0.95, "Altura da caixa", "Cistern height", when="flush == 0"), SIT(0.42, 0.36, 0.46), FLUSH("cistern"), FOOT, WARE(), SEAT, BOTH, CHROME("Botão e metais", "Button and fittings")],
    plain_today(parts, puff("hw * 1.95", 0.4, 0.5, [0, 0, 0.08], "ware"), box(0.22, 0.16, 0.42, [0, 0, -0.04], "ware", round=0.05), box(0.24, 0.1, 0.24, [0, 0.29, -0.2], "ware", round=0.02), puff("hw * 2 + 0.01", 0.03, 0.46, [0, 0.4, 0.11], "seat"), puff("hw * 2", 0.026, 0.45, [0, 0.428, 0.11], "seat"), box("w - 0.012", "h - 0.43", 0.17, [0, 0.396, "-d / 2 + 0.097"], "ware", round=0.04), box("w", 0.03, 0.18, [0, "h - 0.034", "-d / 2 + 0.097"], "ware", round=0.012), cyl(0.024, 0.004, [0, "h - 0.004", "-d / 2 + 0.097"], "metal")),
    dict(hw="clamp(w * 0.41, 0.165, 0.19)", cw="w - 0.004", ch="h", rim="sit - 0.022", **FEET, **sums), against="inside", clear=dict(front=0.6), today=dict(kind="toilet", set=dict(w=0.45, d=0.7, h=0.8)), moving=moves,
    anchors=[anchor("seat", "sit", [0, "sit", "d / 2 - 0.25"], 0), anchor("stand", "stand", [0, 0, "d / 2 + 0.3"], 180), anchor("flush", "hand", [0, "flush == 0 ? h : 1.04", "flush == 0 ? -d / 2 + 0.1 : -d / 2 + 0.02"], 0), anchor("water", "water", [0, 0.18, "-d / 2"], 0)], facts=[fact("sit", "Altura do assento", "Seat height", "sit", "m")])

bowl, sums, body, hole = pan("d2", "d - 0.301", hung="1")
tops, moves = seat_and_lid(body, hole, "(d2 - d + 0.058)")
toilet_wall = recipe("toilet_wall", "Wall-hung toilet", M + "wall-hung toilet of 35 to 38 cm by 50 to 58 cm, seat at 40-48 cm, flush plate at 1.00-1.10 m, casing 12 to 20 cm deep and 1.00 to 1.30 m high", ["panel ? wide : w", "h", "d + deep"],
    [W(0.37, 0.34, 0.4, "Largura da bacia", "Bowl width"), D(0.53, 0.5, 0.6, "Profundidade da bacia", "Bowl depth"), H(1.15, 1, 1.4, "Altura do conjunto", "Height of the set"), SIT(0.42, 0.38, 0.5), switch("panel", "Painel com caixa embutida", "Panel with hidden cistern", True), length("wide", "Largura do painel", "Panel width", 0.8, 0.5, 1.6, when="panel"), WARE(), SEAT, BOTH, stuff("face", "Painel", "Panel", "lacquer_sage", "paint wood stone", "panel"), CHROME("Placa de descarga", "Flush plate")],
    [bowl, tops, wall_valve("0", "h - 0.16", "d2 - d", w="0.24", h="0.16"),
     on("panel", [box("wide", "h - 0.026", "deep - 0.001", [0, 0, "-(d + deep) / 2 + deep / 2"], "face", ALL, round=0.002, grain="y"), box("wide + 0.012", 0.025, "deep + 0.011", [0, "h - 0.025", "-(d + deep) / 2 + deep / 2 + 0.0055"], "face", ALL, round=0.003, grain="x")]),
     plate(body, 0.24, "rim - 0.24", "ware", FAR, o="-0.01")],
    dict(hw="w / 2 - 0.003", deep="panel ? 0.15 : 0", d2="(d + deep) / 2", rim="sit - 0.022", **sums), against="inside", loose=True, clear=dict(front=0.6), moving=moves,
    anchors=[anchor("seat", "sit", [0, "sit", "d2 - 0.25"], 0), anchor("stand", "stand", [0, 0, "d2 + 0.3"], 180), anchor("flush", "hand", [0, "h - 0.16", "d2 - d + 0.02"], 0), anchor("water", "water", [0, "h - 0.3", "-d2"], 0)], facts=[fact("sit", "Altura do assento", "Seat height", "sit", "m")])


# ------------------------------------------------------------------ NBR 9050
def rail(r, path, when=None, count=None):
    """A grab bar: a tube whose two ends stand on the wall by a flange with its screws. path: in the object's axes; its ends are the wall."""
    out = [tube(r, path, [0, 0, 0], "metal", ALL, bend=0.035, when=when, count=count)]
    for a, b in ((path[0], path[1]), (path[-1], path[-2])):
        side = a[2] == b[2]  # it stands on a side wall, else on the back wall
        out.append(cyl(0.036, 0.006, [a[0], v(a[1], -0.003), a[2]], "metal", NEAR, turn=[0, 0, 90] if side else [90, 0, 0], when=when, count=count))
    return out


xb, s_ = "(side == 0 ? -1 : 1) * (w / 2 - 0.48)", "(side == 0 ? -1 : 1)"
parts, sums, moves = floor_pan("d / 2 - 0.5", "-d / 2", xb)
hb, face = "(flush == 0 ? 0.89 : 0.75)", f"{s_} * (w / 2 - 0.0035)"
stand = f"{s_} * (w / 2 - 0.0625)"
toilet_accessible = recipe("toilet_accessible", "Accessible toilet", "NBR 9050: rim of the bowl at 43-45 cm and at most 46 cm with the seat; bars of 80 cm at 75 cm above the floor beside and behind (up to 89 cm over a close-coupled cistern), vertical bar of 70 cm placed 30 cm in front of the bowl, tube of 3 to 4.5 cm at least 4 cm from the wall; axis of the bowl 40 cm from the face of the bar; transfer space of 80 cm by 1.20 m", ["w", 1.55, "d"],
    [W(1, 1, 1.3, "Largura, da parede lateral à ponta da barra", "Width, from the side wall to the end of the bar"), D(1.2, 1.16, 1.3), SIT(0.46, 0.43, 0.46), choice("side", "Parede lateral", "Side wall", "left", ("left", "À esquerda", "Left"), ("right", "À direita", "Right")), FLUSH("valve"), switch("post", "Barra vertical", "Vertical bar", True), WARE(), SEAT, BOTH, METAL("steel_brushed", "Barras e metais", "Bars and fittings")],
    [parts, rail(0.0175, [[face, 0.75, "d / 2 - 0.8 + 0.04"], [stand, 0.75, "d / 2 - 0.8 + 0.04"], [stand, 0.75, "d / 2 - 0.04"], [face, 0.75, "d / 2 - 0.04"]]),
     rail(0.0175, [[f"{s_} * (w / 2 - 0.18 + 0.04)", hb, "-d / 2 + 0.0035"], [f"{s_} * (w / 2 - 0.18 + 0.04)", hb, "-d / 2 + 0.0625"], [f"{s_} * (-w / 2 + 0.06)", hb, "-d / 2 + 0.0625"], [f"{s_} * (-w / 2 + 0.06)", hb, "-d / 2 + 0.0035"]]),
     rail(0.0175, [[face, 0.88, "d / 2 - 0.2"], [stand, 0.88, "d / 2 - 0.2"], [stand, 1.51, "d / 2 - 0.2"], [face, 1.51, "d / 2 - 0.2"]], when="post")],
    dict(hw="0.182", cw="0.42", ch="0.82", foot="1", rim="sit - 0.022", **FEET, **sums), against="inside", beside=True, fixed="y", loose=True, clear=dict(front=0.7, left="side == 0 ? 0 : 0.8", right="side == 0 ? 0.8 : 0"), moving=moves,
    anchors=[anchor("seat", "sit", [xb, "sit", "d / 2 - 0.75"], 0), anchor("transfer", "stand", [f"{s_} * (-w / 2 - 0.4)", 0, "d / 2 - 0.9"], 0), anchor("bar", "hand", [stand, 0.75, "d / 2 - 0.4"], "side == 0 ? -90 : 90"), anchor("flush", "hand", [xb, "flush == 0 ? 0.82 : 1.04", "-d / 2 + 0.02"], 0), anchor("water", "water", [xb, 0.18, "-d / 2"], 0)],
    facts=[fact("sit", "Altura do assento", "Seat height", "sit", "m"), fact("bars", "Altura das barras", "Bar height", hb, "m")])

bowl, sums, body, hole = pan("d / 2", "d - 0.3 - (foot == 2 ? 0.001 : 0.025)", hung="foot == 2", water=False)
bidet = recipe("bidet", "Bidet", M + "bidet of 35 to 40 cm by 52 to 60 cm, rim at 36-42 cm above the floor, beside the toilet with 20 to 30 cm clear between the two; hand spray or mixer on the deck", ["w", "h", "d"],
    [W(0.37, 0.34, 0.4), D(0.57, 0.5, 0.65), H(0.39, 0.36, 0.42, "Altura da borda", "Rim height"), choice("foot", "Pé", "Foot", "curved", ("curved", "Curvo", "Curved"), ("closed", "Fechado até o piso", "Closed to the floor"), ("hung", "Suspenso", "Wall-hung")), choice("mix", "Torneira", "Tap", "lever", ("lever", "Misturador", "Mixer"), ("two", "Dois registros e ducha", "Two valves and a spray")), WARE(), CHROME()],
    [bowl, plate(hole, 0.003, "rim - 0.214", "ware", NEAR, o="-hw * 0.375"), cyl(0.024, 0.003, [0, "rim - 0.212", hole.at[1]], "metal", NEAR, hide="bottom"), cyl(0.012, 0.0035, [0, "rim - 0.212", hole.at[1]], "shadow_gap", NEAR, hide="bottom"),
     cyl(0.014, 0.004, [0, "rim - 0.075", f"{hole.at[1]} - hw * 0.95 + 0.012"], "metal", NEAR, turn=[78, 0, 0]),
     on("foot != 2", [CAPS("d / 2")]), tap([0, "rim", "zt"], kind="low", when="mix == 0", reach="0.13"),
     on("mix == 1", [cyl(0.02, 0.008, ["(i - 1) * 0.075", "rim", "zt"], "metal", NEAR, count=3, round=0.002), cyl(0.013, 0.03, [f"{sg} * 0.075", "rim + 0.006", "zt"], "metal", MID, count=2), box(0.05, 0.012, 0.012, [f"{sg} * 0.075", "rim + 0.036", "zt"], "metal", NEAR, count=2, round=0.003), box(0.012, 0.012, 0.05, [f"{sg} * 0.075", "rim + 0.0365", "zt"], "metal", NEAR, count=2, round=0.003), tube(0.01, [[0, "rim", "zt"], [0, "rim + 0.05", "zt"], [0, "rim + 0.06", "zt + 0.05"]], [0, 0, 0], "metal", MID, bend=0.02)]),
     plate(body, "rim * 0.5", "rim * 0.5", "ware", FAR), box("hw * 1.5", "rim * 0.5 - (foot == 2 ? 0.1 : 0)", "d - 0.17", [0, "foot == 2 ? 0.1 : 0", -0.05], "ware", FAR)],
    dict(hw="w / 2 - 0.003", rim="h", zt="-d / 2 + 0.055", fo="foot == 1 ? -0.03 : -0.062", nk="foot == 1 ? -0.034 : -0.088", **sums), against="inside", over=0.18, clear=dict(front=0.5),
    anchors=[anchor("seat", "sit", [0, "h", "d / 2 - 0.25"], 180), anchor("stand", "stand", [0, 0, "d / 2 + 0.3"], 180), anchor("water", "water", [0, 0.18, "-d / 2"], 0)])

# ------------------------------------------------------------------ washbasin
SOFT, HARD = Dee("p", "w / 2 - 0.002", "d / 2 - 0.002", "min(0.13, d * 0.32)", 36, "d / 2", "0.02"), Rect("w / 2 - 0.002", "d / 2 - 0.001", "0.028")
soft_in, hard_in = Dee("q", "wi", "(d - 0.145) / 2", "ri", 30, at=("0", "0.0375")), Rect("w / 2 - 0.045", "(d - 0.145) / 2", "0.05", ("0", "0.0375"))


def basin(outer, inner, when):
    """The deck with its hole, the bowl inside and the belly under it."""
    k, io = dict(when=when), "ri * 0.92" if inner is soft_in else "0.048"
    return [plate(outer, 0.042, "h - 0.042", "ware", hole=inner, round=0.009, **k), skin(outer.like("d / 2 - 0.001") if isinstance(outer, Dee) else outer, [["-0.075 - bd", "h - 0.17"], *[[f"-0.004 - (0.066 + bd) * {round(1 - (1 - (1 - t) ** 2) ** 0.5, 3)}", f"h - 0.17 + 0.1 * {t}"] for t in (0, 0.06, 0.2, 0.42, 0.7, 1)], [-0.004, "h - 0.028"], ["-0.076 - bd", "h - 0.1"]] if isinstance(outer, Dee) else [[-0.027, "h - 0.17"], [-0.012, "h - 0.165", 0.015], [-0.004, "h - 0.09", 0.1], [-0.004, "h - 0.028"], [-0.0275, "h - 0.1"]], "ware", **k),
            plate(outer, 0.01, "h - 0.17", "ware", NEAR, o="-0.07 - bd" if isinstance(outer, Dee) else "-0.026", **k), skin(inner, [[0.001, "h - 0.016"], [0.001, "h - 0.06", 0.03], [f"-{io} * 0.4", "h - 0.125", 0.03], [f"-{io}", "h - 0.133"], [0, "h - 0.136"], [0.006, "h - 0.08"]], "ware", **k), plate(inner, 0.008, "h - 0.1405", "ware", o=f"0.002 - {io}", **k)]


column = Dee("s", 0.085, 0.1, 0.06, 42, "0.095", None, ("0", "-d / 2 + 0.1"))
washbasin = recipe("washbasin", "Washbasin", M + "washbasin of 40 to 60 cm by 32 to 50 cm, rim at 80-85 cm above the floor, pedestal of 17 to 20 cm; NBR 9050: accessible washbasin wall-hung, rim at 78-80 cm, clearance of 73 cm underneath and bars on both sides", ["w + (bars ? 0.17 : 0)", "h + top_", "d"],
    [W(0.5, 0.4, 0.7), D(0.42, 0.36, 0.52), H(0.82, 0.65, 0.9, "Altura da borda", "Rim height"), choice("form", "Apoio", "Support", "column", ("column", "Coluna", "Pedestal"), ("half", "Meia coluna", "Half pedestal"), ("hung", "Suspenso, sifão aparente", "Wall-hung, trap in sight")), choice("shape", "Formato", "Shape", "soft", ("soft", "Curvo", "Curved"), ("square", "Reto", "Straight")), choice("mix", "Torneira", "Tap", "low", ("low", "Baixa", "Low"), ("high", "Bica alta", "High spout")), switch("bars", "Barras de apoio laterais", "Grab bars at the sides", False), WARE(), CHROME()],
    plain_today([basin(SOFT, soft_in, "shape == 0"), basin(HARD, hard_in, "shape == 1"), cyl(0.022, 0.003, [0, "h - 0.1325", 0.02], "metal", NEAR, hide="bottom"), cyl(0.011, 0.0035, [0, "h - 0.1325", 0.02], "shadow_gap", NEAR, hide="bottom"), cyl(0.011, 0.004, [0, "h - 0.068", "0.0375 - (d - 0.145) / 2 + 0.002"], "metal", NEAR, turn=[90, 0, 0]),
     tap([0, "h", "-d / 2 + 0.055"], kind="low", when="mix == 0", reach="0.14"), tap([0, "h", "-d / 2 + 0.055"], kind="high", when="mix == 1", reach="0.15"),
     skin(column, [[0.022, 0], [0.022, 0.02, 0.012], [-0.006, 0.1, 0.12], [-0.008, "h * 0.5", 0.5], [0.028, "h - 0.165"], [-0.04, "h * 0.6"], [-0.04, 0]], "ware", ALL, when="form == 0"),
     skin(column, [[-0.045, "h - 0.42"], [-0.02, "h - 0.42", 0.02], [0.004, "h - 0.36", 0.1], [0.028, "h - 0.165"], [-0.046, "h - 0.2"]], "ware", ALL, when="form == 1"), plate(column, 0.01, "h - 0.4195", "ware", NEAR, o="-0.044", when="form == 1"),
     on("form == 2", [cyl(0.016, 0.08, [0, "h - 0.25", 0.02], "metal"), cyl(0.031, 0.085, [0, "h - 0.33", 0.02], "metal", round=0.006), tube(0.015, [[0, "h - 0.27", 0.02], [0, "h - 0.27", "-d / 2 + 0.002"]], [0, 0, 0], "metal"), cyl(0.034, 0.006, [0, "h - 0.273", "-d / 2 + 0.0035"], "metal", NEAR, turn=[90, 0, 0], round=0.002), hose("-0.1", "h - 0.32", "-d / 2", "h - 0.165", "-0.02", "-d / 2 + 0.06"), hose("0.1", "h - 0.32", "-d / 2", "h - 0.165", "0.02", "-d / 2 + 0.062")]),
     on("bars", [rail(0.0165, [[f"{q} * (w / 2 + 0.065)", "h - 0.02", "-d / 2 + 0.0035"], [f"{q} * (w / 2 + 0.065)", "h - 0.02", "d / 2 - 0.02"], [f"{q} * (w / 2 + 0.065)", "h - 0.17", "d / 2 - 0.02"], [f"{q} * (w / 2 + 0.065)", "h - 0.17", "-d / 2 + 0.0035"]]) for q in (-1, 1)]),
     plate(SOFT, 0.13, "h - 0.13", "ware", FAR, when="shape == 0"), box("w - 0.01", 0.15, "d - 0.01", [0, "h - 0.15", 0], "ware", FAR, when="shape == 1")],
        cyl(0.09, "h - 0.16", [0, 0, "-d / 2 + 0.12"], "ware", top=0.11), box("w - 0.08", 0.06, "d - 0.08", [0, "h - 0.17", -0.01], "ware", round=0.028), box("w", 0.09, "(d - 0.27) / 2 + 0.03", [0, "h - 0.11", "-d / 2 + ((d - 0.27) / 2 + 0.03) / 2"], "ware", round=0.018), box("w", 0.09, "(d - 0.27) / 2 - 0.03", [0, "h - 0.11", "d / 2 - ((d - 0.27) / 2 - 0.03) / 2"], "ware", round=0.018), box(0.05, 0.09, 0.29, [f"{sg} * (w / 2 - 0.025)", "h - 0.11", 0.03], "ware", count=2, round=0.018), cyl(0.02, 0.003, [0, "h - 0.11", 0.03], "metal"), cyl(0.012, 0.11, [0, "h", "-d / 2 + 0.05"], "metal"), box(0.02, 0.02, 0.12, [0, "h + 0.1", "-d / 2 + 0.1"], "metal", round=0.007)),
    dict(top_="mix == 0 ? 0.13 : 0.36", bd="min(0.015, d * 0.03)", wi="min(w / 2 - 0.045, (d - 0.145) * 0.87)", ri="clamp(((d - 0.145) / 2 - 0.268 * wi) / 0.732, 0.03, 0.1)", **SOFT.sums(), **soft_in.sums(), **column.sums()), against="inside", loose=True, over=0.05, clear=dict(front=0.6), today=dict(kind="washbasin", set=dict(w=0.5, d=0.42, h=0.82)),
    anchors=[anchor("stand", "stand", [0, 0, "d / 2 + 0.3"], 180), anchor("tap", "hand", [0, "h + 0.12", "-d / 2 + 0.06"], 0), anchor("water", "water", [0, "h - 0.32", "-d / 2"], 0)], facts=[fact("rim", "Altura da borda", "Rim height", "h", "m")])

# ------------------------------------------------------------------ urinal
bowl = Dee("p", "w / 2 - 0.002", "d / 2", 0.13, 40, "d / 2")
urinal = recipe("urinal", "Urinal", M + "urinal of 34 to 45 cm by 30 to 38 cm, rim at 60-65 cm above the floor for adults and 40-50 cm for children; NBR 9050: rim at 60-65 cm and two vertical bars of 70 cm, 60 cm apart and 75 cm above the floor", ["bars ? 0.64 : w", "max(h, bars * (1.45 - hang))", "d"],
    [W(0.4, 0.34, 0.46), D(0.35, 0.3, 0.4), H(0.72, 0.62, 0.9, "Altura do conjunto", "Height of the set"), length("lip", "Altura da borda até o piso", "Lip height from the floor", 0.62, 0.4, 0.65), choice("flush", "Descarga", "Flush", "push", ("push", "Válvula de pressão", "Push valve"), ("sensor", "Sensor na parede", "Wall sensor")), switch("bars", "Barras de apoio (NBR 9050)", "Grab bars", False), WARE(), CHROME()],
    plain_today([skin(bowl, [*[[round(-0.085 * (1 - (1 - (1 - t) ** 2) ** 0.5), 4), round(0.19 * t, 4)] for t in (0, 0.05, 0.16, 0.34, 0.6, 1)], [0, 0.29, 0.013], [-0.03, 0.29, 0.013], [-0.036, 0.22, 0.05], [-0.07, 0.1, 0.05], [-0.098, 0.075]], "ware"), plate(bowl, 0.012, 0, "ware", NEAR, o="-0.084"), plate(bowl, 0.01, 0.0655, "ware", o="-0.096"),
     profile([["-d / 2", 0.21], ["-d / 2 + 0.2", 0.21], ["-d / 2 + 0.2", 0.284], ["-d / 2 + 0.14", 0.33, 0.12], ["-d / 2 + 0.105", "hb - 0.06", 0.2], ["-d / 2 + 0.085", "hb", 0.04], ["-d / 2", "hb"]], 0.03, [f"{sg} * (w / 2 - 0.018)", 0, 0], "ware", count=2, round=0.012),
     upright([["-w / 2 + 0.03", "d / 2 - 0.055", 0, -0.01], ["w / 2 - 0.03", "d / 2 - 0.055"], ["w / 2 - 0.03", "d / 2 - 0.001"], ["-w / 2 + 0.03", "d / 2 - 0.001"]], "hb - 0.09", [0, 0.07, 0], "ware"),
     profile([["-d / 2", "hb - 0.05"], ["-d / 2 + 0.07", "hb - 0.045", 0.02], ["-d / 2 + 0.084", "hb - 0.0015", 0.02], ["-d / 2", "hb - 0.0015"]], "w - 0.043", [0, 0, 0], "ware"),
     cyl(0.03, 0.003, [0, 0.0752, "0.02"], "metal", NEAR, hide="bottom"), cyl(0.0035, 0.0012, ["0.017 * cos(i * 60)", 0.078, "0.02 + 0.017 * sin(i * 60)"], "shadow_gap", NEAR, count=6, hide="bottom"),
     box("w * 0.4", 0.012, 0.012, [0, "hb - 0.07", "-d / 2 + 0.055"], "ware", NEAR, round=0.005),
     on("flush == 0", [cyl(0.03, 0.01, [0, "hb - 0.002", "-d / 2 + 0.045"], "metal", NEAR, round=0.003), cyl(0.0125, "h - 0.055 - hb", [0, "hb", "-d / 2 + 0.045"], "metal"), cyl(0.024, 0.06, [0, "h - 0.06", "-d / 2 + 0.045"], "metal", round=0.004), cyl(0.016, 0.045, [0, "h - 0.0525", "-d / 2 + 0.0225"], "metal", NEAR, turn=[90, 0, 0]), cyl(0.017, 0.024, [0, "h - 0.042", "-d / 2 + 0.08"], "metal", NEAR, turn=[90, 0, 0], round=0.004)]),
     on("flush == 1", [box(0.12, 0.12, 0.01, [0, "h - 0.12", "-d / 2 + 0.0055"], "metal", MID, round=0.004), box(0.05, 0.026, 0.0015, [0, "h - 0.07", "-d / 2 + 0.0113"], "screen_dark", NEAR), cyl(0.0025, 0.0015, [0.0, "h - 0.0585", "-d / 2 + 0.0125"], "led_red", NEAR, turn=[90, 0, 0])]),
     rail(0.0175, [["i * 0.6 - 0.3", "0.75 - hang", "-d / 2 + 0.0035"], ["i * 0.6 - 0.3", "0.75 - hang", "-d / 2 + 0.0625"], ["i * 0.6 - 0.3", "1.45 - hang", "-d / 2 + 0.0625"], ["i * 0.6 - 0.3", "1.45 - hang", "-d / 2 + 0.0035"]], when="bars", count=2),
     # from afar: the same bowl, hollow, between two cheeks and a back
     skin(bowl, [[-0.07, 0], [0, 0.15], [0, 0.29], [-0.033, 0.29], [-0.07, 0.1]], "ware", FAR), plate(bowl, 0.02, 0.09, "ware", FAR, o="-0.06"),
     profile([["-d / 2", 0.21], ["-d / 2 + 0.2", 0.21], ["-d / 2 + 0.2", 0.284], ["-d / 2 + 0.12", 0.36], ["-d / 2 + 0.085", "hb"], ["-d / 2", "hb"]], 0.03, [f"{sg} * (w / 2 - 0.018)", 0, 0], "ware", FAR, count=2), box("w - 0.06", "hb - 0.07", 0.054, [0, 0.07, "-d / 2 + 0.028"], "ware", FAR, hide="bottom left right"), box("w - 0.043", 0.046, 0.08, [0, "hb - 0.0475", "-d / 2 + 0.041"], "ware", FAR, hide="left right"),
     on("flush == 0", [box(0.024, "h - 0.055 - hb", 0.024, [0, "hb", "-d / 2 + 0.045"], "metal", FAR, hide="top bottom"), box(0.046, 0.06, 0.046, [0, "h - 0.06", "-d / 2 + 0.045"], "metal", FAR)]), box(0.12, 0.12, 0.01, [0, "h - 0.12", "-d / 2 + 0.0055"], "metal", FAR, when="flush == 1")],
        box("w * 0.9", "hb", 0.1, [0, 0, "-d / 2 + 0.05"], "ware", round=0.03), box("w * 0.9", 0.29, "d - 0.09", [0, 0, 0.035], "ware", round=0.06), box("w * 0.68", 0.004, "d - 0.17", [0, 0.29, 0.04], "shadow_gap", round=0.001), cyl(0.016, "h - hb - 0.05", [0, "hb", "-d / 2 + 0.045"], "metal"), box(0.05, 0.06, 0.05, [0, "h - 0.06", "-d / 2 + 0.045"], "metal", round=0.01)),
    dict(hang="lip - 0.29", hb="h - 0.15", **bowl.sums()), against="inside", mount="lip - 0.29", over=0.04, clear=dict(front=0.6), today=dict(kind="urinal", set=dict(w=0.4, d=0.35, h=0.72), lift="lip - 0.29"),
    anchors=[anchor("stand", "stand", [0, "0 - hang", "d / 2 + 0.2"], 180), anchor("flush", "hand", [0, "h - 0.04", "-d / 2 + 0.09"], 0), anchor("water", "water", [0, "h - 0.04", "-d / 2"], 0)], facts=[fact("lip", "Altura da borda", "Lip height", "lip", "m")])

# ------------------------------------------------------------------ baths
WATER = ratio("water", "Água", "Water", 0.75)


def spout(x, y, z, **k):
    """A bath mixer on a shelf: a spout that falls to +z, two handles and a hand shower lying in its rest with its hose."""
    return [cyl(0.026, 0.008, [v(x, "(i - 1.5) * 0.09"), y, z], "metal", NEAR, count=4, **k), tube(0.015, [[0, 0, 0], [0, 0.11, 0], [0, 0.115, 0.1], [0, 0.085, 0.13]], [v(x, -0.045), y, z], "metal", MID, bend=0.03, **k),
            cyl(0.017, 0.045, [v(x, "i == 0 ? -0.135 : 0.045"), y, z], "metal", MID, count=2, round=0.004, **k), box(0.008, 0.008, 0.05, [v(x, "i == 0 ? -0.135 : 0.045"), v(y, 0.045), v(z, 0.015)], "metal", NEAR, count=2, round=0.002, **k),
            cyl(0.012, 0.05, [v(x, 0.135), y, z], "metal", NEAR, **k), tube(0.011, [[0, 0.055, -0.03], [0, 0.075, 0.09], [0, 0.09, 0.13]], [v(x, 0.135), y, z], "metal", NEAR, bend=0.04, **k), cyl(0.032, 0.016, [v(x, 0.135), v(y, 0.078), v(z, 0.145)], "metal", MID, turn=[105, 0, 0], round=0.004, **k)]


tub = Rect("w / 2 - 0.075", "d / 2 - 0.105", 0.17, ("0", "0.03"))
edge = Rect("w / 2", "d / 2", 0.02)
sink_ = "(-0.01 - 0.065 * (h - 0.08 - level) / (h - 0.24))"  # how far in the sloping wall stands at the water's height
bath = recipe("bath", "Bathtub", M + "built-in bath of 1.40 to 1.90 m by 70 to 90 cm and 45 to 60 cm high, 40 cm of water depth, rim of 7 to 10 cm, whirlpool jets every 35 cm", ["w", "h", "d"],
    [W(0.8, 0.7, 1.1), D(1.7, 1.4, 2, "Comprimento", "Length"), H(0.6, 0.45, 0.65), WATER, choice("mix", "Metais", "Taps", "deck", ("deck", "Na borda, com ducha", "On the rim, with hand shower"), ("wall", "Na parede", "On the wall")), switch("jets", "Hidromassagem", "Whirlpool jets", False), switch("rest_", "Encosto de cabeça", "Headrest", True), WARE("Banheira", "Tub"), stuff("face", "Painel", "Panel", "oak_natural", "wood paint stone tile ceramic"), CHROME("Torneira e ralo", "Tap and drain")],
    plain_today([plate(edge, 0.042, "h - 0.042", "ware", hole=tub, round=0.012), skin(tub, [[0.001, "h - 0.018"], [-0.01, "h - 0.08", 0.04], [-0.075, 0.16, 0.08], [-0.15, 0.15], [-0.06, 0.145], [0.01, "h - 0.12"]], "ware"), plate(tub, 0.01, 0.1405, "ware", o="-0.146"),
     plate(tub, 0.004, "level - 0.004", "water", ALL, o=f"{sink_} + 0.003", when="water > 0.04"),
     box(0.018, "h - 0.105", "(d - 0.03) / nl - 0.004", [f"{sx} * (w / 2 - 0.024)", 0.062, "-d / 2 + 0.015 + (d - 0.03) / nl * (floor(i / 2) + 0.5)"], "face", ALL, count="nl * 2", round=0.0015, grain="y"), box("w - 0.072", "h - 0.105", 0.018, [0, 0.062, f"{sg} * (d / 2 - 0.026)"], "face", ALL, count=2, round=0.0015, grain="y"),
     box("w - 0.11", 0.066, "d - 0.11", [0, 0, 0], "shadow_gap", ALL, hide="top bottom"), box(0.012, "h - 0.1", "d - 0.08", [f"{sg} * (w / 2 - 0.041)", 0.06, 0], "shadow_gap", NEAR, count=2, hide="top bottom"),
     cyl(0.03, 0.003, [0, 0.1503, "-d / 2 + 0.38"], "metal", NEAR, hide="bottom"), cyl(0.018, 0.0036, [0, 0.1503, "-d / 2 + 0.38"], "shadow_gap", NEAR, hide="bottom"), cyl(0.032, 0.012, [0, "h - 0.15", "-d / 2 + 0.155"], "metal", NEAR, turn=[81, 0, 0], round=0.003),
     on("jets", [cyl(0.026, 0.01, [f"{sx} * (w / 2 - 0.075 - 0.058)", 0.27, "-d / 2 + 0.38 + (d - 0.7) * floor(i / 2) / max(nj - 1, 1)"], "metal", NEAR, count="nj * 2", turn=[0, 0, f"{sx} * 82"], round=0.003), cyl(0.011, 0.0025, [f"{sx} * (w / 2 - 0.075 - 0.065)", 0.2725, "-d / 2 + 0.38 + (d - 0.7) * floor(i / 2) / max(nj - 1, 1)"], "shadow_gap", NEAR, count="nj * 2", turn=[0, 0, f"{sx} * 82"])]),
     puff(0.36, 0.17, 0.06, [0, "h - 0.115", "d / 2 - 0.098"], "leather_white", MID, when="rest_", turn=[14, 0, 0], crown=0.018, seam=0.002),
     box(0.085, 0.042, "d", [f"{sg} * (w / 2 - 0.0425)", "h - 0.042", 0], "ware", FAR, count=2), box("w - 0.17", 0.042, 0.12, [0, "h - 0.042", f"{sg} * (d / 2 - 0.06)"], "ware", FAR, count=2),
     spout("0", "h", "-d / 2 + 0.065", when="mix == 0"), on("mix == 1", [tap([0, "h + 0.12", "-d / 2"], kind="wall", reach="0.2")])],
        box(0.085, "h - 0.03", "d", [f"{sg} * (w / 2 - 0.0425)", 0.03, 0], "ware", count=2, round=0.038), box("w", "h - 0.03", 0.12, [0, 0.03, f"{sg} * (d / 2 - 0.06)"], "ware", count=2, round=0.05), box("w - 0.14", 0.15, "d - 0.2", [0, 0.03, 0], "ware", round=0.012), box("w - 0.16", 0.004, "d - 0.23", [0, "level - 0.004", 0], "water", when="water > 0.04"), cyl(0.011, 0.14, [0, "h", "-d / 2 + 0.03"], "metal"), box(0.018, 0.018, 0.15, [0, "h + 0.13", "-d / 2 + 0.096"], "metal", round=0.007)),
    dict(nl="max(2, round(d / 0.6))", nj="max(2, round((d - 0.7) / 0.35) + 1)", level="0.17 + (h - 0.12 - 0.17) * water"), against="inside", over=0.16, clear=dict(front=0, right=0.6), today=dict(kind="bath", set=dict(w=0.8, d=1.7, h=0.6)),
    anchors=[anchor("lie", "lie", [0, 0.16, 0.1], 180), anchor("stand", "stand", ["w / 2 + 0.3", 0, 0], -90), anchor("tap", "hand", [0, "h + 0.05", "-d / 2 + 0.07"], 0), anchor("water", "water", [0, "h - 0.1", "-d / 2"], 0)], facts=[fact("litres", "Água", "Water", "water > 0.04 ? round((w - 0.24) * (d - 0.3) * (level - 0.15) * 1000) : 0", "L")])

oval = Dee("p", "w / 2", "d / 2", "w * 1.05", 60, at=("0", "off"))
tz = "-(d + 2 * off) / 2 + 0.09"
bath_freestanding = recipe("bath_freestanding", "Freestanding bathtub", M + "freestanding bath of 1.50 to 1.85 m by 72 to 90 cm and 55 to 65 cm high, rim of 3 to 4 cm, feet of 12 to 15 cm, floor-standing tap at 0.90-1.05 m", ["w", "mix ? max(h, 0.98) : h", "d + 2 * off"],
    [W(0.78, 0.7, 0.95), D(1.7, 1.45, 2, "Comprimento", "Length"), H(0.6, 0.55, 0.72), choice("base", "Base", "Base", "claw", ("claw", "Pés de garra", "Claw feet"), ("floor", "Apoiada no piso", "On the floor")), switch("mix", "Torneira de piso", "Floor tap", True), WATER, switch("tray", "Bandeja", "Bath tray", True), stuff("out", "Por fora", "Outside", "lacquer_graphite", "paint ceramic metal stone"), WARE("Por dentro", "Inside"), METAL("brass", "Pés e torneira", "Feet and tap")],
    [skin(oval, [[-0.13, "yb"], [-0.09, "yb", 0.05], [-0.05, "yb + 0.2"], [-0.0025, "h - 0.028"]], "out"),
     skin(oval, [[0, "h - 0.034"], [0, "h", 0.01], [-0.038, "h", 0.01], [-0.044, "h - 0.05"], [-0.11, "yb + 0.12", 0.06], [-0.2, "yb + 0.06"], [-0.11, "yb + 0.055"], [-0.03, "h - 0.034"]], "ware"), plate(oval, 0.01, "yb + 0.0505", "ware", o="-0.196"),
     plate(oval, 0.004, "level - 0.004", "water", o="-0.044 - 0.066 * (h - 0.05 - level) / (h - 0.17 - yb) + 0.002", when="water > 0.04"),
     cyl(0.03, 0.003, [0, "yb + 0.0603", "off - d * 0.24"], "metal", NEAR, hide="bottom"), cyl(0.018, 0.0036, [0, "yb + 0.0603", "off - d * 0.24"], "shadow_gap", NEAR, hide="bottom"), cyl(0.03, 0.012, [0, "h - 0.13", "off - d / 2 + 0.057"], "metal", NEAR, turn=[81, 0, 0]),
     on("base == 0", [ball(0.026, [f"{sx} * (w * 0.33 + 0.03)", 0.026, f"off + {sz} * (d * 0.3 + 0.038)"], "metal", NEAR, count=4),
                      shared.skin([[f"{sx} * {a}", b, f"{sz} * {c}"] for a, b, c in ((-0.012, "yb + 0.09", -0.016), (0.022, "yb + 0.045", 0.026), (0.036, "yb + 0.005", 0.044), (0.018, "yb * 0.5", 0.024), (0.022, 0.05, 0.029), (0.032, 0.034, 0.041), (0.044, 0.022, 0.056), (0.049, 0.012, 0.062))], [[0.05, 0.012], [0.046, 0.017], [0.036, 0.021], [0.018, 0.017], [0.023, 0.017], [0.029, 0.013], [0.024, 0.009], [0.008, 0.004]], [f"{sx} * w * 0.33", 0, f"off + {sz} * d * 0.3"], "metal", NEAR, count=4, steps=1, around=9), box(0.045, "yb + 0.03", 0.045, [f"{sx} * (w * 0.33 + 0.02)", 0, f"off + {sz} * (d * 0.3 + 0.026)"], "metal", FROM_MID, count=4)]),
     plate(oval, 0.026, 0, "shadow_gap", ALL, o="-0.14", when="base == 1"),
     on("mix", [cyl(0.045, 0.01, [0, 0, tz], "metal", NEAR), tube(0.016, [[0, 0, tz], [0, 0.93, tz], [0, 0.95, f"{tz} + 0.2"], [0, 0.9, f"{tz} + 0.225"]], [0, 0, 0], "metal", ALL, bend=0.022), box(0.075, 0.04, 0.05, [0, 0.78, tz], "metal", MID, round=0.008), cyl(0.014, 0.05, [f"{sg} * 0.06", 0.775, tz], "metal", NEAR, count=2, turn=[0, 0, 90]),
                tube(0.011, [[0.075, 0.74, f"{tz} + 0.035"], [0.075, 0.9, f"{tz} + 0.035"], [0.075, 0.94, f"{tz} + 0.07"]], [0, 0, 0], "metal", NEAR, bend=0.03), cyl(0.03, 0.014, [0.075, 0.931, f"{tz} + 0.078"], "metal", NEAR, turn=[50, 0, 0], round=0.004), box(0.03, 0.014, 0.05, [0.06, 0.8, f"{tz} + 0.025"], "metal", NEAR, round=0.003), tube(0.0065, [[0.075, 0.74, f"{tz} + 0.035"], [0.09, 0.42, f"{tz} + 0.03"], [0.055, 0.36, f"{tz} + 0.012"], [0.02, 0.45, tz], [0.012, 0.76, tz]], [0, 0, 0], "metal", NEAR, bend=0.02)]),
     on("tray", [box("w + 0.03", 0.014, 0.2, [0, "h + 0.001", "off + 0.18"], "teak", MID, round=0.004, grain="x"), box("w - 0.2", 0.016, 0.012, [0, "h + 0.015", f"off + 0.18 + {sg} * 0.09"], "teak", NEAR, count=2, round=0.003), box(0.13, "0.022", 0.11, ["-w * 0.22", "h + 0.015 + 0.0225 * i", "off + 0.18"], "cloth_cream", NEAR, count=2, round=0.006), cyl(0.035, 0.075, ["w * 0.05", "h + 0.015", "off + 0.18"], "glass_amber", NEAR), box(0.07, 0.022, 0.05, ["w * 0.24", "h + 0.015", "off + 0.18"], "ceramic_sand", NEAR, round=0.006)]),
     plate(oval, "h - yb - 0.03", "yb", "out", FAR, o="-0.05"), plate(oval, 0.03, "h - 0.03", "ware", FAR), plate(oval, 0.002, "h + 0.001", "water", FAR, o="-0.045", when="water > 0.04")],
    dict(off="mix ? 0.09 : 0", yb="base == 0 ? 0.13 : 0.02", level="yb + 0.09 + (h - 0.09 - yb - 0.09) * water", **oval.sums()), over=0.1, clear=dict(front=0.5, right=0.6),
    anchors=[anchor("lie", "lie", [0, "yb + 0.07", "off + 0.1"], 180), anchor("stand", "stand", ["w / 2 + 0.3", 0, 0], -90), anchor("tap", "hand", [0, 0.8, tz], 0, when="mix"), anchor("water", "water", [0, 0, tz], 0)], facts=[fact("litres", "Água", "Water", "water > 0.04 ? round((w - 0.22) * (d - 0.25) * 0.8 * (level - yb - 0.06) * 1000) : 0", "L")])

if __name__ == "__main__":
    save(toilet, toilet_wall, toilet_accessible, bidet, washbasin, urinal, bath, bath_freestanding)
