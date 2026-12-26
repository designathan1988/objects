"""city.signals: traffic lights and road signs. Usage: python tools/families/signals.py
What is read looks to the front (+z). Letters and pictograms are flat outlines made here from strokes; each colour of a plate stands 1.4 mm before the one under it."""
from facade import DIGIT, S
from lamps import Aim, feed, foot
from parts import *

M = "Medidas de mercado: "
MBST = "Manual Brasileiro de Sinalização de Trânsito (CONTRAN), "
LAYER = 0.0014

# ------------------------------------------------------------------ strokes
# Letters one unit high: what facade.py has, and the rest. No stroke touches itself, for each one becomes an outline; one that ends where it begins is a ring.
BOWL = [[0, 0.46], [0, 1], [0.42, 1], [0.6, 0.86], [0.6, 0.6], [0.42, 0.46], [0, 0.46]]
SIX = [[0, 0.36], [0, 0.18], [0.18, 0], [0.38, 0], [0.56, 0.18], [0.56, 0.38], [0.38, 0.54], [0.18, 0.54], [0, 0.36]]
round_about = lambda line: [[0.56 - x, 1 - y] for x, y in line]
NUMBER = {**DIGIT, 4: [[[0.4, 0], [0.4, 1], [0, 0.3], [0.3, 0.3]], [[0.28, 0.3], [0.58, 0.3]]], 6: [SIX, [[0.46, 1], [0.2, 0.74], [0, 0.42], [0, 0.3]]], 9: [round_about(SIX), round_about([[0.46, 1], [0.2, 0.74], [0, 0.42], [0, 0.3]])]}
GLYPH = {**{c: S[c] for c in "ACEFIJKLMNOSTUVWXYÁÉ"}, "B": (0.62, [[[0, 0.53], [0, 1], [0.42, 1], [0.56, 0.88], [0.56, 0.66], [0.42, 0.53], [0, 0.53]], [[0, 0], [0, 0.53], [0.44, 0.53], [0.62, 0.4], [0.62, 0.14], [0.46, 0], [0, 0]]]), "D": (0.68, [[[0, 0], [0, 1], [0.42, 1], [0.68, 0.76], [0.68, 0.24], [0.42, 0], [0, 0]]]),
         "P": (0.6, [BOWL, [[0, 0], [0, 0.46]]]), "R": (0.62, [BOWL, [[0, 0], [0, 0.46]], [[0.32, 0.46], [0.62, 0]]]), "G": (0.7, [[[0.68, 0.82], [0.5, 1], [0.2, 1], [0, 0.78], [0, 0.22], [0.2, 0], [0.5, 0], [0.7, 0.18], [0.7, 0.46], [0.42, 0.46]]]), "H": (0.66, [[[0, 0], [0, 1]], [[0.66, 0], [0.66, 1]], [[0, 0.52], [0.66, 0.52]]]), "Z": (0.6, [[[0, 1], [0.6, 1], [0, 0], [0.6, 0]]]),
         "k": (0.46, [[[0, 0], [0, 1]], [[0.44, 0.68], [0.06, 0.32]], [[0.18, 0.42], [0.46, 0]]]), "m": (0.84, [[[0, 0], [0, 0.68]], [[0, 0.52], [0.16, 0.66], [0.3, 0.66], [0.42, 0.52], [0.42, 0]], [[0.42, 0.52], [0.58, 0.66], [0.72, 0.66], [0.84, 0.52], [0.84, 0]]]), "h": (0.46, [[[0, 0], [0, 1]], [[0, 0.52], [0.16, 0.66], [0.32, 0.66], [0.46, 0.52], [0.46, 0]]]), "/": (0.4, [[[0, -0.1], [0.4, 1.1]]]),
         " ": (0.12, []), ".": (0, [[[0, 0], [0, 0.04]]]), "-": (0.26, [[[0, 0.48], [0.26, 0.48]]]), **{str(d): (0.34 if d == 1 else 0.56, lines) for d, lines in NUMBER.items()}}
GLYPH.update({"Ã": (0.72, GLYPH["A"][1] + [[[0.1, 1.2], [0.26, 1.3], [0.44, 1.2], [0.6, 1.3]]]), "Ç": (0.68, GLYPH["C"][1] + [[[0.36, -0.1], [0.42, -0.2], [0.28, -0.28]]]), "Ê": (0.56, GLYPH["E"][1] + [[[0.1, 1.17], [0.27, 1.32], [0.44, 1.17]]]), "Ó": (0.74, GLYPH["O"][1] + [[[0.32, 1.17], [0.48, 1.33]]]), "Í": (0, GLYPH["I"][1] + [[[-0.04, 1.17], [0.12, 1.33]]])})
long_of = lambda text: sum(GLYPH[c][0] for c in text) + 0.3 * (len(text) - 1)
doubled = lambda p: sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1]))  # twice the area: above nought when it runs anticlockwise


def outline(line, r=0.075, soft=0.17):
    """A stroke of half width r as an outline (and the hole of a ring), its gentle corners eased by an arc. Ends and points on the lines 0 and 1 are cut level."""
    closed = line[0] == line[-1]
    p = line[:-1] if closed else line
    n = len(p)
    ways = [(lambda x, y: (x / math.hypot(x, y), y / math.hypot(x, y)))(p[(k + 1) % n][0] - p[k][0], p[(k + 1) % n][1] - p[k][1]) for k in range(n if closed else n - 1)]
    sides = ([], [])
    for k, (x, y) in enumerate(p):
        a, b = ways[k - 1] if closed or k else None, ways[k] if closed or k < n - 1 else None
        level = {0: -r, 1: 1 + r}.get(y)
        for side, s in zip(sides, (1, -1)):
            off = lambda w: (x - s * w[1] * r, y + s * w[0] * r)
            cut = lambda w: (off(w)[0] + (level - off(w)[1]) * w[0] / w[1], level, 0)
            if not (a and b):
                w = a or b
                side.append(cut(w) if level is not None and abs(w[1]) > 0.4 else (*off(w), 0))
                continue
            c, outer = a[0] * b[0] + a[1] * b[1], (a[0] * b[1] - a[1] * b[0]) * s < 0
            reach = math.sqrt(2 / (1 + c))
            if outer and reach > 1.4 and level is not None and min(abs(a[1]), abs(b[1])) > 0.2:
                side += [cut(a), cut(b)]
            elif outer and reach > 2.2:
                side += [(off(a)[0] + a[0] * r * 0.6, off(a)[1] + a[1] * r * 0.6, 0), (off(b)[0] - b[0] * r * 0.6, off(b)[1] - b[1] * r * 0.6, 0)]
            else:
                side.append((x - s * (a[1] + b[1]) * r / (1 + c), y + s * (a[0] + b[0]) * r / (1 + c), max(0.01, soft + (r if outer else -r)) if soft and reach < 1.2 else 0))
    if not closed:
        return sides[1] + sides[0][::-1], None
    rings = [q if doubled(q) > 0 else q[::-1] for q in sorted(sides, key=lambda q: -abs(doubled(q)))]
    return rings[0], rings[1]


def scaled(points, by="c", dx=0.0):
    return [[f"{by} * {p[0] + dx:.4g}", f"{by} * {p[1]:.4g}", *([f"{by} * {q:.4g}" if q else 0 for q in p[2:]] if any(p[2:]) else [])] for p in points]


def pick(values, by="q"):
    """One of a list of numbers, chosen by a count."""
    if len(set(values)) == 1:
        return f"{values[0]:.4g}"
    return "".join(f"{by} == {k} ? {x:.4g} : " for k, x in enumerate(values[:-1])) + f"{values[-1]:.4g}"


def lettering(a, words, cap, side, up, out, m, when=None, lv=MID, r=0.075, soft=0.17, **k):
    """The words of a list on the plate `a`, each centred on (side, up): word j is there while `when` holds. A letter's outline is written once for all the
    words that use it; `cap`, `side`, `up` and `when` may use j and wj, the word's length for letters one unit high. Long texts go without `soft`, which rounds
    the corners at twice the triangles."""
    where = {}
    for j, text in enumerate(words):
        x = -long_of(text) / 2
        for c in text:
            where.setdefault(c, []).append((j, x))
            x += GLYPH[c][0] + 0.3
    out_ = []
    for c, rows in where.items():
        for line in GLYPH[c][1]:
            ring, hole = outline(line, r, soft)
            out_.append(a.face(LAYER, scaled(ring), f"({side}) + c * u", up, out, m, lv, times=len(rows), when=when, let=dict(j=pick([j for j, _ in rows]), u=pick([x for _, x in rows]), wj=pick([long_of(words[j]) for j, _ in rows]), c=cap), **({"holes": [scaled(hole)]} if hole else {}), **k))
    return out_


def draw(a, items, c, side, up, out, m, flip=False, lv=ALL, **k):
    """A pictogram c high about (side, up): ("line", points, half width), ("dot", x, y, radius) or ("area", points, hole)."""
    parts, s = [], -1 if flip else 1
    for kind, *it in items:
        if kind == "dot":
            parts.append(a.drum(f"c * {it[2]}", LAYER, f"({side}) + c * {s * it[0]}", f"({up}) + c * {it[1]}", out, m, lv, let=dict(c=c), **k))
            continue
        ring, hole = outline([[s * x, y] for x, y in it[0]], it[1], it[2] if len(it) > 2 else 0.1) if kind == "line" else ([(s * q[0], *q[1:]) for q in it[0]], it[1] if len(it) > 1 else None)
        ring = ring if doubled(ring) > 0 else ring[::-1]
        parts.append(a.face(LAYER, scaled(ring), side, up, out, m, lv, let=dict(c=c), **({"holes": [scaled(hole)]} if hole else {}), **k))
    return parts


def limb(x0, y0, x1, y1, r0, r1=None):
    """An arm or a leg: thick r0 at one end, r1 at the other, round at both."""
    r1, l = r1 or r0, math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / l, (y1 - y0) / l
    at = lambda x, y, r, s, t: (x + ux * r * t - uy * r * s, y + uy * r * t + ux * r * s, r * 0.95)
    return ("area", [at(x0, y0, r0, -1, -1), at(x1, y1, r1, -1, 1), at(x1, y1, r1, 1, 1), at(x0, y0, r0, 1, -1)])


moved = lambda items, s=1, dx=0.0, dy=0.0: [("dot", dx + s * it[0], dy + s * it[1], s * it[2]) if kind == "dot" else (kind, [(dx + s * q[0], dy + s * q[1], *[s * e for e in q[2:]]) for q in it[0]], *([s * it[1]] if kind == "line" else [])) for kind, *it in items]
WALKING = [("dot", 0.03, 0.9, 0.085), limb(0.0, 0.73, -0.02, 0.5, 0.082, 0.068), limb(0.0, 0.45, 0.12, 0.25, 0.056, 0.05), limb(0.12, 0.25, 0.19, 0.05, 0.048, 0.036), limb(0.19, 0.034, 0.27, 0.036, 0.03), limb(-0.03, 0.46, -0.11, 0.26, 0.056, 0.048), limb(-0.11, 0.26, -0.27, 0.09, 0.046, 0.034), limb(-0.27, 0.08, -0.24, 0.02, 0.028), limb(0.03, 0.74, 0.16, 0.55, 0.04, 0.034), limb(0.16, 0.55, 0.28, 0.58, 0.032, 0.026), limb(-0.03, 0.74, -0.17, 0.57, 0.04, 0.034), limb(-0.17, 0.57, -0.17, 0.42, 0.032, 0.026)]
STANDING = [("dot", 0, 0.9, 0.085), limb(0, 0.7, 0, 0.5, 0.108, 0.085), limb(-0.055, 0.5, -0.055, 0.045, 0.05, 0.042), limb(0.055, 0.5, 0.055, 0.045, 0.05, 0.042), limb(-0.155, 0.75, -0.17, 0.47, 0.036, 0.03), limb(0.155, 0.75, 0.17, 0.47, 0.036, 0.03)]
HEADED = [(-0.075, -0.5), (0.075, -0.5), (0.075, 0.1), (0.3, 0.1), (0, 0.5), (-0.3, 0.1), (-0.075, 0.1)]  # an arrow that points up
turned_ = lambda pts, d: [(x * math.cos(math.radians(d)) - y * math.sin(math.radians(d)), x * math.sin(math.radians(d)) + y * math.cos(math.radians(d))) for x, y in pts]
arrow = lambda d=0: [("area", turned_(HEADED, d))]  # d degrees to the left

# ------------------------------------------------------------------ plates on a post
z_of = lambda n: f"zf + {LAYER * (n - 0.5):.4g}"  # the middle of the n-th colour
PLATE = Aim([0, "yc", 0], yaw="k * 180", n="1 + both")
disc = lambda a, e, deep, out, m, lv: a.drum(f"w / 2 - ({e})", deep, 0, 0, out, m, lv)
octagon = lambda a, e, deep, out, m, lv: a.face(deep, [[f"(w / 2 - ({e})) * {x:.5g}", f"(w / 2 - ({e})) * {y:.5g}", 0.012] for x, y in [(math.cos(math.radians(22.5 + 45 * k)) / math.cos(math.radians(22.5)), math.sin(math.radians(22.5 + 45 * k)) / math.cos(math.radians(22.5))) for k in range(8)]], 0, 0, out, m, lv)
diamond = lambda a, e, deep, out, m, lv: a.face(deep, [[f"(w - 2 * ({e})) * {x}", f"(w - 2 * ({e})) * {y}", f"max(0.008, w * 0.09 - ({e}))"] for x, y in ((0, -0.70711), (0.70711, 0), (0, 0.70711), (-0.70711, 0))], 0, 0, out, m, lv)
give_way = lambda a, e, deep, out, m, lv: a.face(deep, [[f"(w - 3.4641 * ({e})) * {x}", f"(w - 3.4641 * ({e})) * {y}", f"max(0.01, w * 0.055 - ({e}) * 0.4)"] for x, y in ((0, -0.57735), (0.5, 0.28868), (-0.5, 0.28868))], 0, 0, out, m, lv)


def panel(wide, high):
    """A rectangle with eased corners."""
    return lambda a, e, deep, out, m, lv: a.face(deep, [[f"{s} * (({wide}) / 2 - {e})", f"{t} * (({high}) / 2 - {e})", max(0.006, 0.03 - e)] for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 0, 0, out, m, lv)


def plate(a, shape, *colours):
    """The metal sheet, bare behind, and its colours from the back one to the front one: (material, how far inside the edge), and which one
    when the material is a list."""
    return [shape(a, 0, 0.003, "zf - 0.0015", "alu_natural", ALL)] + [{**shape(a, e, LAYER, z_of(n + 1), m, ALL), **({"pick": which[0]} if which else {})} for n, (m, e, *which) in enumerate(colours)]


POST = [choice("post", "Poste", "Post", "round", ("round", "Tubo redondo", "Round tube"), ("square", "Quadrado", "Square")), stuff("pole", "Material do poste", "Post material", "galvanised", "metal paint wood")]
BOTH = switch("both", "Placa nos dois lados", "Sign on both sides", False)
ON_POST = dict(pr="0.03 + post * 0.005", zf="pr + 0.0151")


def post(top, grips, x="0", n="1"):
    """A post set in a small block, with its cap and the clamps that hold the plate; `x` and the heights in `grips` may use k, the post."""
    let = dict(let=dict(k="i"), count=n)
    return [cyl(0.14, 0.045, [x, 0, 0], "concrete_fair", ALL, round=0.01, **let), cyl("pr", top, [x, 0, 0], "pole", ALL, when="post == 0", **let), box("2 * pr", top, "2 * pr", [x, 0, 0], "pole", ALL, when="post == 1", round=0.006, grain="y", **let), box("2 * pr + 0.006", 0.014, "2 * pr + 0.006", [x, f"{top} - 0.004", 0], "plastic_black", NEAR, when="post == 1", round=0.004, **let), cyl("pr + 0.003", 0.014, [x, f"{top} - 0.004", 0], "plastic_black", NEAR, when="post == 0", round=0.005, **let),
            *[box("2 * pr + 0.05", 0.034, "2 * pr + 0.024", [x, f"{y} - 0.017", 0], "galvanised", MID, round=0.003, **let) for y in grips], *[cyl(0.006, 0.05, [f"{x} + {sx} * (pr + 0.014)", f"{y} - 0.025", 0], "steel", NEAR, let=dict(k="floor(i / 2)"), count=f"({n}) * 2") for y in grips]]


def sign(id, en, source, size, shape, colours, art, params=(), let=None, up=0.5, down=0.5, wide=1, head=0.4, grips=(-0.28, 0.28), low=2.1, both=True, **more):
    """A traffic sign on its post. `up`, `down`, `wide`: what the plate reaches from its middle, in shares of w; `head`: how high behind it the post goes."""
    return recipe(id, en, source, [f"w * {wide}", f"yc + w * {up}", 0.14], [length("w", *size, "x"), length("low", "Altura livre sob a placa", "Clear height under the sign", low, 0.8, 3, "y"), *params, *POST, *([BOTH] if both else [])], [post(f"(yc + w * {head})", [f"(yc + w * {g})" for g in grips]), plate(PLATE if both else ONE, shape, *colours), art],
                  dict(yc=f"low + w * {down}", **ON_POST, **(let or {})), fixed="z", loose=True, over=0.09, anchors=[anchor("read", "stand", [0, 0, 2], 180)], **more)


ONE = Aim([0, "yc", 0])
UNDER = "poste de 5 a 7,5 cm, borda de baixo entre 2,00 e 2,50 m na cidade"
SIZE = lambda d=0.6, lo=0.4, hi=1.2, pt="Largura da placa", en="Sign width": (pt, en, d, lo, hi)

stop = sign("sign_stop", "Stop sign", MBST + "R-1 Parada obrigatória: octógono vermelho com orla e letras brancas; medidas usuais de 60 cm a 1,00 m, " + UNDER, SIZE(0.7), octagon, [("sign_red", 0), ("sign_white", 0.012), ("sign_red", 0.032)], lettering(PLATE, ["PARE"], "w * 0.22", 0, "-w * 0.11", z_of(4), "sign_white", lv=ALL, r=0.085))
yield_ = sign("sign_yield", "Give way sign", MBST + "R-2 Dê a preferência: triângulo de ponta para baixo, branco com orla vermelha; medidas usuais de 75 cm a 1,00 m de lado, " + UNDER, SIZE(0.8, 0.5, 1.3, "Lado da placa", "Side of the sign"), give_way, [("sign_red", 0), ("sign_white", "w * 0.11")], [], up=0.28868, down=0.57735, head=0.24, grips=(-0.2, 0.16))


def digits(a, value, cap, side, up, out, m, places=3, lv=ALL, **k):
    """A whole number of up to `places` digits, centred, without noughts before it."""
    return [a.face(LAYER, scaled(ring, dx=-0.28), f"({side}) + c * 0.86 * (q - (n_ - 1) / 2)", up, out, m, lv, times=places, when=f"q < n_ && d_ == {d}", let=dict(v_=value, n_=" + ".join(["1"] + [f"(v_ >= {10 ** p})" for p in range(1, places)]), d_=f"floor(v_ / pow(10, max(n_ - 1 - q, 0)) + 0.0001) % 10", c=cap), **({"holes": [scaled(hole, dx=-0.28)]} if hole else {}), **k) for d in range(10) for ring, hole in (outline(line, 0.082) for line in NUMBER[d])]


speed = sign("sign_speed", "Speed limit sign", MBST + "R-19 Velocidade máxima permitida: círculo branco com orla vermelha, número e km/h em preto; medidas usuais de 50 cm a 1,00 m, " + UNDER, SIZE(), disc, [("sign_red", 0), ("sign_white", "w * 0.095")], [digits(PLATE, "limit", "w * (limit >= 100 ? 0.27 : 0.36)", 0, "limit >= 100 ? -w * 0.08 : -w * 0.13", z_of(3), "sign_black"), lettering(PLATE, ["km/h"], "w * 0.1", 0, "-w * 0.29", z_of(3), "sign_black", r=0.085)],
    params=[number("limit", "Limite", "Limit", "number", "km/h", 60, 10, 120, 10)])

# ------------------------------------------------------------------ orders and warnings
RULE = MBST + "{}; medidas usuais de 50 cm a 1,00 m, " + UNDER
below = lambda y, cond: Aim([0, f"yc - w * {y}", 0], yaw="k * 180", n="1 + both", when=cond)  # a smaller plate under the sign
small = lambda a, wide, high, m: [panel(wide, high)(a, 0, 0.003, "zf - 0.0015", "alu_natural", ALL), panel(wide, high)(a, 0, LAYER, z_of(1), m, ALL)]
STRETCH = choice("stretch", "Placa de trecho", "Stretch plate", "none", ("none", "Sem", "None"), ("left", "Seta à esquerda", "Arrow left"), ("right", "Seta à direita", "Arrow right"), ("two", "Duas setas", "Both arrows"))
SLASH = [("line", [[-0.33, 0.33], [0.33, -0.33]], 0.045)]
TIP = [("area", [(-0.36, 0), (-0.2, -0.075), (-0.2, 0.075)])]
strip = below(0.64, "stretch > 0")
no_parking = sign("sign_no_parking", "No parking sign", RULE.format("R-6a Proibido estacionar, R-6b Estacionamento regulamentado e R-6c Proibido parar e estacionar: círculo branco com orla vermelha e letra E"), SIZE(), disc, [("sign_red", 0), ("sign_white", "w * 0.095")],
    [lettering(PLATE, ["E"], "w * 0.42", 0, "-w * 0.21", z_of(3), "sign_black", lv=ALL, r=0.1), draw(PLATE, SLASH, "w", 0, 0, z_of(4), "sign_red", when="rule != 1"), draw(PLATE, SLASH, "w", 0, 0, z_of(5), "sign_red", flip=True, when="rule == 2"), small(strip, "w * 0.9", "w * 0.22", "sign_white"), draw(strip, [("line", [[-0.22, 0], [0.22, 0]], 0.02)], "w", 0, 0, z_of(2), "sign_red"), draw(strip, TIP, "w", 0, 0, z_of(2), "sign_red", when="stretch != 2"), draw(strip, TIP, "w", 0, 0, z_of(2), "sign_red", flip=True, when="stretch != 1")],
    params=[choice("rule", "Regra", "Rule", "parking", ("parking", "Proibido estacionar", "No parking"), ("allowed", "Estacionamento permitido", "Parking allowed"), ("stopping", "Proibido parar e estacionar", "No stopping")), STRETCH], down="(0.5 + (stretch > 0 ? 0.27 : 0))")
no_entry = sign("sign_no_entry", "No entry sign", RULE.format("R-3 Sentido proibido: círculo vermelho com faixa branca"), SIZE(), disc, [("sign_white", 0), ("sign_red", "w * 0.018")], PLATE.face(LAYER, [[f"w * {x}", f"w * {y}", "w * 0.012"] for x, y in ((-0.36, -0.075), (0.36, -0.075), (0.36, 0.075), (-0.36, 0.075))], 0, 0, z_of(3), "sign_white", ALL))

YELLOW = [("sign_yellow", 0), ("sign_black", "w * 0.03"), ("sign_yellow", "w * 0.055")]
WARN = dict(up=0.70711, down=0.70711, wide=1.41421, head=0.52, grips=(-0.36, 0.36))
SIDE = lambda d=0.6: SIZE(d, 0.4, 1, "Lado da placa", "Side of the sign")
CAUTION = MBST + "{}: losango amarelo com orla preta, lado de 45 a 60 cm ou mais em via rápida, " + UNDER
STRIPES = [("area", [(-0.35 + 0.152 * k, -0.57), (-0.258 + 0.152 * k, -0.57), (-0.216 + 0.13 * k, -0.45), (-0.296 + 0.13 * k, -0.45)]) for k in range(5)]
ZEBRA = lambda default: switch("stripes", "Com a faixa de pedestres", "With the crossing", default)
lift = "w * (stripes ? 0.075 : 0)"
pedestrian = sign("sign_pedestrian", "Pedestrian crossing sign", CAUTION.format("A-32a Trânsito de pedestres e A-32b Passagem sinalizada de pedestres"), SIDE(), diamond, YELLOW, [draw(PLATE, moved(WALKING, 0.98, 0, -0.42), "w * 0.72", 0, lift, z_of(4), "sign_black"), draw(PLATE, STRIPES, "w * 0.72", 0, lift, z_of(4), "sign_black", when="stripes")], params=[ZEBRA(True)], **WARN)
BAG = [("area", [(-0.21, 0.52, 0.03), (-0.085, 0.5, 0.02), (-0.07, 0.74, 0.03), (-0.18, 0.76, 0.04)])]
PLAIN = [("dot", 0.03, 0.9, 0.09), ("line", [[0, 0.8], [-0.02, 0.45]], 0.1), ("line", [[-0.02, 0.45], [0.2, 0.02]], 0.05), ("line", [[-0.02, 0.45], [-0.26, 0.04]], 0.05)]  # the same walker for the far view
pair_of = lambda one: moved(one, 0.86, -0.17, -0.42) + moved(one, 0.66, 0.25, -0.42)
word = below(0.88, "word")
school = sign("sign_school", "School sign", CAUTION.format("A-33a Área escolar e A-33b Passagem sinalizada de escolares"), SIDE(), diamond, YELLOW, [draw(PLATE, pair_of(WALKING + BAG), "w * 0.72", 0, lift, z_of(4), "sign_black", lv=MID), draw(PLATE, pair_of(PLAIN), "w * 0.72", 0, lift, z_of(4), "sign_black", lv=FAR), draw(PLATE, STRIPES, "w * 0.72", 0, lift, z_of(4), "sign_black", when="stripes"), small(word, "w * 1.02", "w * 0.24", "sign_yellow"), lettering(word, ["ESCOLA"], "w * 0.13", 0, "-w * 0.065", z_of(2), "sign_black", r=0.085)],
    params=[ZEBRA(False), switch("word", "Placa ESCOLA embaixo", "ESCOLA plate below", True)], **{**WARN, "down": "(0.70711 + (word ? 0.29 : 0))"})

CURVE = [("line", [[-0.16, -0.46], [-0.16, -0.08], [0.1, 0.2]], 0.075, 0.25), ("area", [(0.3, 0.41), (-0.03, 0.27), (0.17, 0.07)])]
CAR = [("area", [(-0.27, 0.0, 0.03), (0.27, 0.0, 0.03), (0.27, 0.16, 0.05), (0.19, 0.2, 0.02), (0.13, 0.38, 0.05), (-0.13, 0.38, 0.05), (-0.19, 0.2, 0.02), (-0.27, 0.16, 0.05)], [(-0.14, 0.2), (0.14, 0.2), (0.1, 0.32, 0.02), (-0.1, 0.32, 0.02)]), ("area", [(-0.23, -0.07), (-0.13, -0.07), (-0.13, 0.02), (-0.23, 0.02)]), ("area", [(0.13, -0.07), (0.23, -0.07), (0.23, 0.02), (0.13, 0.02)])]
SKID = [("line", [[0.02 + dx, -0.12], [-0.09 + dx, -0.2], [-0.09 + dx, -0.27], [0.09 + dx, -0.36], [0.09 + dx, -0.42], [0.0 + dx, -0.5]], 0.032, 0.06) for dx in (-0.18, 0.18)]
WORKER = [("dot", -0.02, 0.36, 0.085), limb(-0.1, 0.22, -0.2, -0.02, 0.085, 0.07), limb(-0.2, -0.05, -0.07, -0.22, 0.055, 0.048), limb(-0.07, -0.22, -0.1, -0.42, 0.046, 0.04), limb(-0.22, -0.05, -0.3, -0.24, 0.055, 0.046), limb(-0.3, -0.24, -0.4, -0.42, 0.044, 0.04), limb(-0.06, 0.2, 0.08, 0.06, 0.038, 0.032), limb(-0.1, 0.18, -0.01, -0.04, 0.036, 0.032), ("line", [[-0.08, 0.02], [0.2, -0.2]], 0.022), ("area", [(0.16, -0.24), (0.27, -0.33), (0.33, -0.22), (0.22, -0.13)]), ("area", [(0.1, -0.46), (0.42, -0.46), (0.37, -0.31, 0.05), (0.23, -0.36, 0.04)])]
KINDS = [("right", "Curva à direita (A-2b)", "Curve to the right", CURVE), ("left", "Curva à esquerda (A-2a)", "Curve to the left", None), ("cross", "Cruzamento (A-6)", "Crossroads", [("line", [[0, -0.42], [0, 0.42]], 0.085), ("line", [[-0.42, 0], [0.42, 0]], 0.085)]), ("bump", "Lombada (A-18)", "Speed bump", [("area", [(-0.5, -0.2), (0.5, -0.2), (0.5, -0.1), (0.3, -0.1, 0.05), (0.17, 0.13, 0.12), (-0.17, 0.13, 0.12), (-0.3, -0.1, 0.05), (-0.5, -0.1)])]),
         ("slippery", "Pista escorregadia (A-28)", "Slippery road", CAR + SKID), ("two_way", "Mão dupla adiante (A-25)", "Two-way traffic", moved([("area", turned_(HEADED, 0))], 0.86, -0.2, 0) + moved([("area", turned_(HEADED, 180))], 0.86, 0.2, 0)), ("signal", "Semáforo à frente (A-14)", "Traffic lights ahead", [("area", [(-0.17, -0.45, 0.05), (0.17, -0.45, 0.05), (0.17, 0.45, 0.05), (-0.17, 0.45, 0.05)])]), ("works", "Obras (A-24)", "Road works", moved(WORKER, 0.82, 0.01, 0.01))]
GROUND = ["sign_yellow", "sign_orange"]  # works are announced on orange
LAMPS3 = [("dot", 0, 0.28 - 0.28 * k, 0.105) for k in range(3)]
warning = sign("sign_warning", "Warning sign", CAUTION.format("placas de advertência A-2, A-6, A-14, A-18, A-24 (fundo laranja), A-25 e A-28"), SIDE(), diamond, [(GROUND, 0, "kind == 7"), ("sign_black", "w * 0.03"), (GROUND, "w * 0.055", "kind == 7")],
    [[draw(PLATE, CURVE if a == "left" else art, "w * 0.8", 0, 0, z_of(4), "sign_black", flip=a == "left", when=f"kind == {n}") for n, (a, _, _, art) in enumerate(KINDS)], [draw(PLATE, [LAMPS3[k]], "w * 0.8", 0, 0, z_of(5), m, when="kind == 6") for k, m in enumerate(("sign_red", "sign_yellow", "sign_green"))]],
    params=[choice("kind", "Aviso", "Warning", "right", *[(a, pt, en) for a, pt, en, _ in KINDS])], **WARN)

# ------------------------------------------------------------------ names and services
PLACES = ["VILA AURORA", "SERRA DO VENTO", "PORTO SERENO", "CENTRO", "LAGOA CLARA", "MONTE DO SOL", "PRAIA DO FAROL", "RODOVIÁRIA"]  # invented
LONGEST = max(long_of(q) for q in PLACES)  # so that every line of a panel has letters of one height
title = lambda s: " ".join(q.capitalize() if q not in ("DO", "DA", "DOS", "DAS") else q.lower() for q in s.split())
FIRST = lambda list_, d=0, id="place", pt="Primeiro destino", en="First destination": choice(id, pt, en, f"n{d}", *[(f"n{k}", title(s), title(s)) for k, s in enumerate(list_)])
SHEET = lambda d="sign_green", pt="Cor do painel", en="Panel colour": stuff("sheet_", pt, en, d, "sign")
bordered = lambda a, wide, high, e=0.02, m="sheet_": plate(a, panel(wide, high), (m, 0), ("sign_white", e), (m, round(e * 1.6, 3)))
row = f"((j - place + {len(PLACES)}) % {len(PLACES)})"
rows_ = Aim([0, "yc + hp / 2 - 0.09 - lh * (k + 0.5)", 0], n="lines")
direction = recipe("sign_direction", "Direction sign", MBST + "sinalização de indicação: painel verde com orla, letras e setas brancas, letras de 10 a 25 cm conforme a velocidade, borda de baixo a 2,00 m ou mais", ["w", "yc + hp / 2", 0.16],
    [length("w", "Largura do painel", "Panel width", 2.4, 1.2, 4.5, "x"), length("low", "Altura livre sob a placa", "Clear height under the sign", 2.1, 1, 3.5, "y"), count("lines", "Linhas", "Lines", 3, 1, 4), FIRST(PLACES), choice("way", "Seta", "Arrow", "up", ("left", "À esquerda", "Left"), ("up", "Em frente", "Ahead"), ("right", "À direita", "Right")), length("cap", "Altura das letras", "Letter height", 0.17, 0.1, 0.28), SHEET(), *POST],
    [post("(yc + hp * 0.42)", ["(yc - hp * 0.3)", "(yc + hp * 0.3)"], x="(w > 1.5 ? (k - 0.5) * w * 0.6 : 0)", n="(w > 1.5 ? 2 : 1)"), bordered(ONE, "w", "hp"),
     lettering(ONE, PLACES, f"min(cap, (w - 0.2 - az) / {LONGEST:.3f})", "way == 2 ? -az / 2 : az / 2", f"hp / 2 - 0.09 - lh * ({row} + 0.5) - c / 2", z_of(4), "sign_white", when=f"{row} < lines", soft=0), [draw(rows_, arrow(d), "lh * 0.62", "(way == 2 ? 1 : -1) * (w / 2 - 0.08 - az * 0.45)", 0, z_of(4), "sign_white", when=f"way == {n}") for n, d in enumerate((90, 0, -90))],
     box("w - 0.12", 0.008, LAYER, [0, "yc + hp / 2 - 0.094 - lh * (i + 1)", z_of(4)], "sign_white", MID, count="lines - 1", hide="back"), box("(w - 0.2 - az) * 0.8", "min(cap, w * 0.08) * 0.5", LAYER, ["way == 2 ? -az / 2 : az / 2", "yc + hp / 2 - 0.09 - lh * (i + 0.5) - min(cap, w * 0.08) * 0.25", z_of(4)], "sign_white", FAR, count="lines", hide="back")],
    dict(lh="cap * 1.85", hp="lines * lh + 0.18", az="lh * 0.8", yc="low + hp / 2", **ON_POST), fixed="z", loose=True, over=0.09, anchors=[anchor("read", "stand", [0, 0, 4], 180)], facts=[fact("read", "Distância de leitura", "Reading distance", "cap * 500", "m")])

STREETS = ["RUA DO FAROL", "RUA DAS PIPAS", "RUA SERENA", "AV. DO SOL", "RUA DA AURORA", "RUA DOS IPÊS", "AV. BEIRA-RIO", "TV. DO LIMOEIRO"]
corner_ = Aim([0, "k < 2 ? y1 : y2", 0], yaw="(k % 2) * 180 + (k < 2 ? 0 : 90)", n="(mount == 1 ? 1 : other > 0 ? 4 : 2)")
street = recipe("sign_street", "Street name sign", M + "placa esmaltada azul de 45 a 60 cm por 20 a 25 cm, letras brancas de 5 a 8 cm, a 2,50 m do chão ou mais, em poste próprio na esquina ou na parede", ["mount == 0 ? max(w, 0.3) : w", "h", "mount == 0 && other > 0 ? w : 0.14"],
    [length("h", "Altura", "Height", 2.9, 2.2, 3.6, "y"), length("w", "Largura da placa", "Plate width", 0.6, 0.4, 1, "x"), choice("mount", "Fixação", "Fixing", "pole", ("pole", "Em poste", "On a pole"), ("wall", "Na parede", "On a wall")), FIRST(STREETS, 0, "name", "Nome da rua", "Street name"), choice("other", "Rua que cruza", "Crossing street", "n1", ("none", "Sem", "None"), *[(f"n{k}", title(s), title(s)) for k, s in enumerate(STREETS)], when="mount == 0"), switch("zone", "Linha do bairro", "District line", True), SHEET("sign_blue", "Cor da placa", "Plate colour"), stuff("pole", "Poste", "Post", "galvanised", "metal paint", "mount == 0")],
    [on("mount == 0", [cyl(0.14, 0.045, [0, 0, 0], "concrete_fair", ALL, round=0.01), cyl("pr", "h - 0.02", [0, 0, 0], "pole", ALL), cyl("pr + 0.006", 0.03, [0, "h - 0.03", 0], "pole", MID, round=0.006), box("2 * pr + 0.03", 0.03, "2 * zf - 0.006", [0, "(i < 2 ? y1 : y2) + (i % 2 == 0 ? 1 : -1) * hp * 0.32 - 0.015", 0], "galvanised", MID, count="other > 0 ? 4 : 2", round=0.003, turn=[0, "i < 2 ? 0 : 90", 0])]), cyl(0.012, 0.022, [f"{sx} * (w / 2 - 0.05)", f"y1 + {sz} * (hp / 2 - 0.04) - 0.011", "zf - 0.0135"], "galvanised", MID, count="mount == 1 ? 4 : 0", turn=[90, 0, 0]),
     bordered(corner_, "w", "hp", 0.012), lettering(corner_, STREETS, "min(hp * 0.34, (w - 0.09) / wj)", 0, "zone ? hp * 0.4 - c - hp * 0.02 : -c / 2", z_of(4), "sign_white", when="j == (k < 2 ? name : other - 1)", r=0.085, soft=0), lettering(corner_, ["BAIRRO DO PORTO"], "min(hp * 0.16, (w - 0.14) / wj)", 0, "-hp * 0.31", z_of(4), "sign_white", when="zone", lv=NEAR, r=0.085, soft=0), corner_.box("w * 0.7", "hp * 0.08", LAYER, 0, "-hp * 0.23", z_of(4), "sign_white", [1, 1], when="zone", hide="back"), corner_.box("w - 0.08", 0.004, LAYER, 0, "-hp * 0.06", z_of(4), "sign_white", MID, when="zone", hide="back")],
    dict(hp="w * 0.4", pr="0.03", zf="mount == 1 ? 0 - 0.0445 : pr + 0.0151", y2="h - 0.05 - hp / 2", y1="mount == 0 && other > 0 ? h - 0.08 - hp * 1.5 : h - 0.05 - hp / 2"), fixed="z", loose=True, over=0.09, anchors=[anchor("read", "stand", [0, 0, 1.5], 180)])

CROSS = ("area", [(-0.13, -0.38), (0.13, -0.38), (0.13, -0.13), (0.38, -0.13), (0.38, 0.13), (0.13, 0.13), (0.13, 0.38), (-0.13, 0.38), (-0.13, 0.13), (-0.38, 0.13), (-0.38, -0.13), (-0.13, -0.13)])
PUMP = [("area", [(-0.27, -0.36, 0.02), (0.09, -0.36, 0.02), (0.09, 0.38, 0.05), (-0.27, 0.38, 0.05)], [(-0.2, 0.1), (0.02, 0.1), (0.02, 0.29), (-0.2, 0.29)]), ("area", [(-0.32, -0.42), (0.14, -0.42), (0.14, -0.35), (-0.32, -0.35)]), ("line", [[0.08, 0.02], [0.18, 0.02], [0.18, -0.24], [0.3, -0.24], [0.3, 0.2], [0.17, 0.33]], 0.028, 0.05)]
WOMAN = [("dot", 0, 0.9, 0.085), ("area", [(-0.2, 0.3, 0.03), (0.2, 0.3, 0.03), (0.075, 0.78, 0.06), (-0.075, 0.78, 0.06)]), limb(-0.06, 0.32, -0.06, 0.045, 0.045, 0.038), limb(0.06, 0.32, 0.06, 0.045, 0.045, 0.038), limb(-0.12, 0.74, -0.24, 0.47, 0.034, 0.028), limb(0.12, 0.74, 0.24, 0.47, 0.034, 0.028)]
PHONE = [("line", [[-0.31, 0.08], [-0.31, 0.2], [-0.18, 0.32], [0.18, 0.32], [0.31, 0.2], [0.31, 0.08]], 0.062, 0.12), ("area", [(-0.4, 0.02, 0.02), (-0.2, 0.02, 0.02), (-0.2, 0.13), (-0.4, 0.13)]), ("area", [(0.2, 0.02, 0.02), (0.4, 0.02, 0.02), (0.4, 0.13), (0.2, 0.13)]), ("area", [(-0.32, -0.36, 0.04), (0.32, -0.36, 0.04), (0.3, -0.12, 0.08), (0.14, 0.14, 0.04), (-0.14, 0.14, 0.04), (-0.3, -0.12, 0.08)], [(0.12 * math.cos(math.radians(30 * k)), -0.11 + 0.12 * math.sin(math.radians(30 * k))) for k in range(12)]), ("dot", 0, -0.11, 0.05)]
FOOD = [("line", [[-0.17, -0.38], [-0.17, 0.05]], 0.034), ("line", [[-0.28, 0.38], [-0.28, 0.16], [-0.17, 0.08], [-0.06, 0.16], [-0.06, 0.38]], 0.026, 0.06), ("line", [[-0.17, 0.05], [-0.17, 0.38]], 0.024), ("line", [[0.17, -0.38], [0.17, 0.02]], 0.034), ("area", [(0.13, -0.02), (0.22, -0.02), (0.27, 0.14), (0.25, 0.3, 0.06), (0.13, 0.39)])]
PLANE = [("area", [(-0.035, -0.3), (0, -0.33), (0.035, -0.3), (0.16, -0.4), (0.16, -0.33), (0.05, -0.2), (0.055, -0.04), (0.42, -0.2), (0.42, -0.11), (0.06, 0.16), (0.055, 0.32, 0.05), (0, 0.43, 0.03), (-0.055, 0.32, 0.05), (-0.06, 0.16), (-0.42, -0.11), (-0.42, -0.2), (-0.055, -0.04), (-0.05, -0.2), (-0.16, -0.33), (-0.16, -0.4)])]
SERVICES = [("hospital", "Hospital", "Hospital", [CROSS]), ("parking", "Estacionamento", "Parking", [("line", [[0.2, 0.34], [-0.2, 0.34], [-0.2, -0.34], [0.2, -0.34]], 0.07), ("line", [[-0.2, 0], [0.13, 0]], 0.07)]), ("fuel", "Posto de combustível", "Fuel", PUMP), ("toilet", "Banheiro", "Toilets", moved(STANDING, 0.72, -0.22, -0.36) + moved(WOMAN, 0.72, 0.22, -0.36) + [("line", [[0, -0.36], [0, 0.36]], 0.01)]), ("phone", "Telefone", "Telephone", PHONE), ("food", "Restaurante", "Restaurant", FOOD), ("airport", "Aeroporto", "Airport", PLANE),
            ("info", "Informações", "Information", [("dot", 0, 0.3, 0.085), ("line", [[-0.1, 0.1], [0.03, 0.1], [0.03, -0.34]], 0.06), ("line", [[-0.14, -0.34], [0.18, -0.34]], 0.05)])]
info = sign("sign_info", "Service sign", MBST + "sinalização de serviços auxiliares: painel azul com quadro branco e pictograma, 50 a 80 cm de largura, " + UNDER, SIZE(0.6, 0.4, 1.2), panel("w", "w * tall"), [("sheet_", 0), ("sign_white", 0.014), ("sheet_", 0.022)],
    [panel("w * 0.8", "w * 0.8")(Aim([0, "yc + (way > 0 ? w * 0.15 : 0)", 0], yaw="k * 180", n="1 + both"), 0, LAYER, z_of(4), "sign_white", ALL), [draw(PLATE, art, "w * 0.8", 0, "way > 0 ? w * 0.15 : 0", z_of(5), "sign_red" if a == "hospital" else "sign_black", when=f"kind == {n}") for n, (a, _, _, art) in enumerate(SERVICES)], [draw(PLATE, arrow(d), "w * 0.24", 0, "-w * 0.415", z_of(4), "sign_white", when=f"way == {n + 1}") for n, d in enumerate((90, 0, -90))]],
    params=[choice("kind", "Serviço", "Service", "hospital", *[(a, pt, en) for a, pt, en, _ in SERVICES]), choice("way", "Seta", "Arrow", "none", ("none", "Sem", "None"), ("left", "À esquerda", "Left"), ("up", "Em frente", "Ahead"), ("right", "À direita", "Right")), SHEET("sign_blue")], let=dict(tall="(way > 0 ? 1.32 : 1)"), up="(way > 0 ? 0.66 : 0.5)", down="(way > 0 ? 0.66 : 0.5)")

# ---- over the road
def lattice(n, x0, x1, y0, y1, z0, z1, r=0.045):
    """A box truss along x between two heights and two depths: four chords, frames and diagonals in n bays."""
    long, at = f"(({x1}) - ({x0}))", lambda t: f"({x0}) + (({x1}) - ({x0})) * ({t}) / ({n})"
    return [bar(r, [[x0, 0, 0], [x1, 0, 0]], [0, f"i < 2 ? {y0} : {y1}", f"i % 2 == 0 ? {z0} : {z1}"], "metal", ALL, count=4), bar(r * 0.6, [[0, y0, 0], [0, y1, 0]], [at("floor(i / 2)"), 0, f"i % 2 == 0 ? {z0} : {z1}"], "metal", NEAR, count=f"(({n}) + 1) * 2"), bar(r * 0.6, [[0, 0, z0], [0, 0, z1]], [at("floor(i / 2)"), f"i % 2 == 0 ? {y0} : {y1}", 0], "metal", NEAR, count=f"(({n}) + 1) * 2"),
            bar(r * 0.55, [[at("m_"), f"m_ % 2 == 0 ? {y0} : {y1}", 0], [at("m_ + 1"), f"m_ % 2 == 0 ? {y1} : {y0}", 0]], [0, 0, f"i % 2 == 0 ? {z0} : {z1}"], "metal", MID, let=dict(m_="floor(i / 2)"), count=f"({n}) * 2"), bar(r * 0.55, [[at("i"), 0, f"i % 2 == 0 ? {z0} : {z1}"], [at("i + 1"), 0, f"i % 2 == 0 ? {z1} : {z0}"]], [0, y1, 0], "metal", NEAR, count=n), box(long, f"({y1}) - ({y0})", f"({z1}) - ({z0})", [f"(({x0}) + ({x1})) / 2", y0, f"(({z0}) + ({z1})) / 2"], "screen_mesh", FAR, hide="left right")]


over_row = f"((j - place - 2 * k + {4 * len(PLACES)}) % {len(PLACES)})"
over = Aim(["-w / 2 + 0.55 + bay * (k + 0.5)", "yc", 0], n="panels")
sign_gantry = recipe("sign_gantry", "Sign gantry", MBST + "sinalização de indicação suspensa: altura livre de 5,50 m ou mais, painéis verdes de 1,60 a 2,40 m de altura com letras de 25 a 40 cm e uma seta por faixa; treliça metálica de 8 a 30 m", ["w", "h + ph + 0.15", 1.3],
    [length("w", "Vão do pórtico", "Gantry span", 11, 7, 30, "x"), length("h", "Altura livre", "Clear height", 5.8, 4.5, 7.5, "y"), count("panels", "Painéis", "Panels", 2, 1, 5), length("ph", "Altura dos painéis", "Panel height", 1.8, 1.4, 2.6, step=0.1), FIRST(PLACES), switch("exit_", "Saída no último painel", "Exit on the last panel", True), switch("lamps", "Luminárias dos painéis", "Panel lamps", True), SHEET(), stuff("metal", "Estrutura", "Structure", "galvanised", "metal paint")],
    [box(0.9, 0.35, 1.3, [f"{sg} * (w / 2 - 0.45)", 0, 0], "concrete_fair", ALL, count=2, round=0.02), box(0.5, 0.025, 1.1, [f"{sg} * (w / 2 - 0.3)", 0.35, 0], "metal", MID, count=2, round=0.004), cyl(0.02, 0.06, [f"(i < 6 ? -1 : 1) * (w / 2 - 0.3 + {sx} * 0.2)", 0.375, "(floor(i % 6 / 2) - 1) * 0.46"], "steel", NEAR, count=12),
     cyl(0.095, "h + ph - 0.28", [f"{sx} * (w / 2 - 0.3)", 0.37, f"{sz} * 0.33"], "metal", ALL, count=4), cyl(0.1, 0.02, [f"{sx} * (w / 2 - 0.3)", "h + ph + 0.085", f"{sz} * 0.33"], "metal", NEAR, count=4, round=0.005), bar(0.024, [[0, "1.0 + step_ * m_", "m_ % 2 == 0 ? -0.33 : 0.33"], [0, "1.0 + step_ * (m_ + 1)", "m_ % 2 == 0 ? 0.33 : -0.33"]], [f"{sx} * (w / 2 - 0.3)", 0, 0], "metal", MID, let=dict(m_="floor(i / 2)", step_="(h + 0.1 - 1.0) / 4"), count=8),
     lattice("nb", "-w / 2 + 0.3", "w / 2 - 0.3", "yc - 0.45", "yc + 0.45", "-0.33", "0.33"),
     bordered(over, "pw", "ph", 0.035), box(0.06, "ph * 0.9", 0.05, [f"-w / 2 + 0.55 + bay * (floor(i / 2) + 0.5) + {sx} * pw * 0.3", "yc - ph * 0.45", 0.395], "metal", MID, count="panels * 2", round=0.003),
     lettering(over, PLACES, f"min(ph * 0.17, (pw - 0.4) / {LONGEST:.3f})", 0, f"ph * 0.36 - ph * 0.27 * {over_row} - c", z_of(4), "sign_white", when=f"{over_row} < 2", soft=0),
     [draw(over, arrow(d), "ph * 0.27", 0, "-ph * 0.3", z_of(4), "sign_white", when=w) for d, w in ((180, "!(exit_ && k == n_last)"), (-45, "exit_ && k == n_last"))], over.box("pw * 0.7", "ph * 0.1", LAYER, 0, "ph * 0.27 - ph * 0.27 * q", z_of(4), "sign_white", FAR, times=2, hide="back"),
     on("lamps", [bar(0.02, [[0, 0, 0.35], [0, -0.05, 0.95]], [f"-w / 2 + 0.55 + bay * (floor(i / 2) + 0.5) + {sx} * pw * 0.28", "h + 0.06", 0], "metal", MID, count="panels * 2"), box("pw * 0.2", 0.05, 0.12, [f"-w / 2 + 0.55 + bay * (floor(i / 2) + 0.5) + {sx} * pw * 0.28", "h - 0.02", 0.95], "lacquer_graphite", MID, count="panels * 2", round=0.008, turn=[-25, 0, 0]), box("pw * 0.18", 0.006, 0.08, [f"-w / 2 + 0.55 + bay * (floor(i / 2) + 0.5) + {sx} * pw * 0.28", "h + 0.0285", 0.938], "lamp_cool", MID, count="panels * 2", turn=[-25, 0, 0])])],
    dict(yc="h + ph / 2", bay="(w - 1.1) / panels", pw="min(bay - 0.15, ph * 2.6)", zf="0.4215", nb="max(4, round((w - 0.6) / 1.2))", n_last="panels - 1"), fixed="z", loose=True, over=0.4, clear=dict(front=2),
    lights=[dict(at=["-w / 2 + 0.55 + (w - 1.1) * (i + 0.5) / min(panels, 4)", "h + 0.25", 1.15], lumens=4000, kelvin=5000, count="min(panels, 4)", when="lamps")], anchors=[anchor("read", "stand", [0, 0, 12], 180)], facts=[fact("lanes", "Faixas que cabem embaixo", "Lanes that fit under it", "floor((w - 1.4) / 3.5)")])

# ------------------------------------------------------------------ traffic lights
LENSES = ["signal_red", "signal_amber", "signal_green", "lens_red", "lens_amber", "lens_green"]
GLOWS = dict(pick="q + (lit == q ? 0 : 3)")
LIT = choice("lit", "Luz acesa", "Lamp that is lit", "green", ("red", "Vermelho", "Red"), ("amber", "Amarelo", "Amber"), ("green", "Verde", "Green"), ("off", "Apagado", "Off"))
LENS = choice("lens", "Diâmetro da lente", "Lens diameter", "d300", ("d200", "200 mm", "200 mm"), ("d300", "300 mm", "300 mm"))
CASE = lambda d="lacquer_black", pt="Caixa", en="Housing": stuff("body", pt, en, d, "paint metal plastic")
TIMER = [switch("timer", "Contagem regressiva", "Countdown", True), number("seconds", "Segundos", "Seconds", "count", "count", 25, 0, 99, 1, when="timer")]
STEEL = lambda d="galvanised", pt="Poste", en="Post": stuff("metal", pt, en, d, "metal paint")
LAMP = dict(ld="0.2 + 0.1 * lens", sec="ld + 0.05")  # the lens and the section of the housing it sits in
glimmer = lambda at, n, when="lit < 3", **k: {**dict(at=at, lumens=40, kelvin="lit == 0 ? 1200 : lit == 1 ? 2000 : 7000", count=n, when=when), **k}


def vehicle(a, extra=True):
    """The head with three lamps: `a` stands at the middle of its front. Visors, doors, the backplate and the countdown over it."""
    up = "(1 - q) * sec"
    out = [a.box("sec", "3 * sec", 0.15, 0, 0, -0.075, "body", ALL, round=0.012), a.box("sec - 0.012", "sec - 0.012", 0.01, 0, up, 0.004, "body", NEAR, times=3, round=0.004), a.drum("ld / 2", 0.02, 0, up, 0.014, LENSES, ALL, times=3, top="ld * 0.44", **GLOWS),
           a.ring([["ld / 2 + 0.012", 0], ["ld / 2 + 0.012", "ld * 0.85"], ["ld / 2 + 0.007", "ld * 0.85"], ["ld / 2 + 0.007", 0]], 0, up, 0.006, "body", MID, times=3, sweep=180), a.box(0.005, "ld * 0.26", "ld * 0.8", "(q % 2 == 0 ? -1 : 1) * (ld / 2 + 0.0095)", "(1 - floor(q / 2)) * sec - ld * 0.13", "0.006 + ld * 0.4", "body", MID, times=6),
           a.face(0.005, [[f"{s} * (sec / 2 + 0.13)", f"{t_} * (1.5 * sec + 0.13)", 0.07] for s, t_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 0, 0, -0.1, "sign_black", ALL, when="back")]
    if extra:
        out += [a.box("sec * 1.15", "sec * 0.95", 0.12, 0, "1.5 * sec + sec * 0.5 + 0.02 + (back ? 0.115 : 0)", -0.06, "body", ALL, when="timer", round=0.012), a.box("sec * 1.05", "sec * 0.85", 0.004, 0, "1.5 * sec + sec * 0.5 + 0.02 + (back ? 0.115 : 0)", 0.002, "sign_black", MID, when="timer", hide="back"), a.box("sec * 1.15", 0.012, 0.12, 0, "2.5 * sec + 0.008 + (back ? 0.115 : 0)", 0.06, "body", MID, when="timer"), a.box(0.03, 0.27, 0.014, "(q == 0 ? -1 : 1) * sec * 0.3", "1.5 * sec + 0.075", -0.112, "metal", MID, times=2, when="timer")]
        number_ = digits(a, "seconds", "sec * 0.56", 0, "1.5 * sec + sec * 0.22 + 0.02 + (back ? 0.115 : 0)", 0.0052, ["signal_red", "signal_amber", "signal_green", "lens_red"], places=2, lv=MID, pick="lit")
        out += on("timer", number_)
    return out


head_top = "(1.5 * sec + (back ? 0.13 : 0) + (timer ? sec : 0))"
arm_heads = Aim(["xp - arm + 0.3 + every * k", "ya", 0.27], n="heads")
pole_head = Aim(["xp", "2.4 + 1.5 * sec", "r0 + 0.32"], when="low_")
traffic = recipe("traffic_signal", "Traffic light", MBST + "sinalização semafórica: lentes de 200 ou 300 mm, grupo focal sobre a pista com 5,50 m livres, repetidor no poste a 2,40 m ou mais; braço de 3 a 7 m", ["arm + 0.8", f"ya + {head_top}", 1.2],
    [length("h", "Altura livre sobre a pista", "Clear height over the road", 5.5, 4.5, 6.5, "y"), length("arm", "Avanço do braço", "Arm reach", 4.5, 3, 8, "x"), count("heads", "Semáforos no braço", "Heads on the arm", 2, 1, 3), LENS, LIT, switch("low_", "Repetidor no poste", "Repeater on the post", True), *TIMER, switch("back", "Anteparo preto", "Black backplate", True), STEEL("galvanised", "Poste e braço", "Post and arm"), CASE()],
    [foot("0", s=0.42, x="xp"), cyl("r0", "ya + 0.22 - 0.078", ["xp", 0.078, 0], "metal", ALL, top="r0 * 0.86"), cyl("r0 * 0.86 + 0.006", 0.015, ["xp", "ya + 0.215", 0], "metal", MID, round=0.005), cyl(0.07, "arm - r0 - 0.05", ["xp - r0 - 0.05 - (arm - r0 - 0.05) / 2", "ya - (arm - r0 - 0.05) / 2", 0], "metal", ALL, top=0.045, turn=[0, 0, 90]), cyl(0.135, 0.02, ["xp - r0 - 0.03 - 0.022 * i", "ya - 0.01", 0], "metal", MID, count=2, turn=[0, 0, 90], round=0.003), cyl(0.01, 0.075, ["xp - r0 - 0.041", "ya - 0.0375 + 0.108 * sin(i * 60 + 30)", "0.108 * cos(i * 60 + 30)"], "steel", NEAR, count=6, turn=[0, 0, 90]), box("r0 * 1.1", 0.24, 0.13, ["xp - r0 * 0.75", "ya - 0.12", 0], "metal", MID, round=0.005), ball(0.046, ["xp - arm", "ya", 0], "metal", NEAR),
     box(0.09, 0.2, 0.17, ["xp - arm + 0.3 + every * i", "ya - 0.1", 0.03], "metal", MID, count="heads", round=0.006), vehicle(arm_heads), vehicle(pole_head, extra=False), box(0.05, 0.04, "0.32 - 0.13 + 0.02", ["xp", "2.4 + 1.5 * sec + (i == 0 ? -1 : 1) * sec - 0.02", "r0 + (0.32 - 0.15) / 2"], "metal", MID, count="low_ ? 2 : 0", round=0.004), cyl("r0 + 0.01", 0.05, ["xp", "2.4 + 1.5 * sec + (i == 0 ? -1 : 1) * sec - 0.025", 0], "metal", MID, count="low_ ? 2 : 0", round=0.004)],
    dict(**LAMP, r0="0.06 + arm * 0.008", xp="arm / 2 + 0.05", ya="h + 1.5 * sec + (back ? 0.13 : 0)", every="heads > 1 ? min(3.4, (arm - 0.9) / max(heads - 1, 1)) : 0"), fixed="z", loose=True, over=0.12, lights=[glimmer(["xp - arm + 0.3 + every * i", "ya + (1 - lit) * sec", 0.42], "heads")], anchors=[feed("xp"), anchor("door", "hand", ["xp", 0.7, 0.2], 180)], facts=[fact("reach", "Faixas cobertas", "Lanes covered", "ceil(arm / 3.5)")])

# the crossing light: a standing figure and a walking one
def small_foot(x="0", z="0"):
    return [box(0.36, 0.05, 0.36, [x, 0, z], "concrete_fair", ALL, round=0.012, hide="bottom"), cyl(0.115, 0.014, [x, 0.05, z], "metal", MID, round=0.003), cyl(0.012, 0.022, [v(x, f"{sx} * 0.062"), 0.064, v(z, f"{sz} * 0.062")], "steel", NEAR, count=4)]


walker = Aim([0, "yc", "(k == 0 ? 1 : -1) * 0.235"], yaw="k * 180", n="1 + both")
button = Aim([0, 1.05, "(k == 0 ? 1 : -1) * 0.052"], yaw="k * 180", n="1 + both", when="push")
crossing = recipe("pedestrian_signal", "Pedestrian light", MBST + "sinalização semafórica de pedestres: boneco parado vermelho em cima e caminhando verde embaixo, lentes de 200 a 250 mm, altura livre de 2,10 m ou mais; botoeira entre 0,80 e 1,20 m (ABNT NBR 9050)", [0.36, "yc + sq + (timer ? sq * 0.95 : 0) + 0.12", 0.86],
    [length("low", "Altura livre", "Clear height", 2.2, 2, 2.8, "y"), choice("lit", "Luz acesa", "Lamp that is lit", "green", ("red", "Vermelho, parado", "Red, stand"), ("green", "Verde, siga", "Green, walk"), ("off", "Apagado", "Off")), length("ld", "Tamanho da lente", "Lens size", 0.21, 0.18, 0.28), *TIMER, switch("push", "Botão de travessia", "Push button", True), switch("both", "Dois lados", "Both sides", False), STEEL(), CASE()],
    [small_foot(), cyl(0.045, "yc + sq + (timer ? sq * 0.95 : 0) + 0.04", [0, 0.06, 0], "metal", ALL), cyl(0.048, 0.02, [0, "yc + sq + (timer ? sq * 0.95 : 0) + 0.095", 0], "metal", MID, round=0.006), box(0.05, 0.035, 0.11, [0, "yc + (i % 2 == 0 ? -1 : 1) * sq * 0.6 - 0.0175", "(i < 2 ? 1 : -1) * 0.075"], "metal", MID, count="2 + 2 * both", round=0.004), cyl(0.053, 0.04, [0, "yc + (i == 0 ? -1 : 1) * sq * 0.6 - 0.02", 0], "metal", MID, count=2, round=0.003),
     walker.box("sq", "2 * sq", 0.12, 0, 0, -0.06, "body", ALL, round=0.01), walker.box("ld", "ld", 0.004, 0, "(0.5 - q) * sq", 0.002, "sign_black", ALL, times=2, hide="back"), walker.box("ld + 0.012", 0.005, 0.12, 0, "(1 - q) * sq - 0.016", 0.06, "body", MID, times=2), walker.box(0.005, "ld * 0.8", 0.12, "(q % 2 == 0 ? -1 : 1) * (ld / 2 + 0.005)", "(0.5 - floor(q / 2)) * sq + ld * 0.1", 0.06, "body", MID, times=4),
     draw(walker, moved(STANDING, 0.84, 0, -0.42), "ld", 0, "sq * 0.5", 0.0052, ["signal_red", "lens_red"], lv=MID, pick="lit == 0 ? 0 : 1"), draw(walker, moved(WALKING, 0.84, 0, -0.42), "ld", 0, "-sq * 0.5", 0.0052, ["signal_green", "lens_green"], lv=MID, pick="lit == 1 ? 0 : 1"), walker.box("ld * 0.3", "ld * 0.7", 0.002, 0, "(0.5 - q) * sq", 0.0052, LENSES, FAR, times=2, pick="q * 2 + (lit == q ? 0 : 3)"),
     on("timer", [walker.box("sq", "sq * 0.9", 0.1, 0, "sq * 1.47", -0.06, "body", ALL, round=0.01), walker.box("sq - 0.03", "sq * 0.9 - 0.03", 0.004, 0, "sq * 1.47", -0.008, "sign_black", MID, hide="back"), *digits(walker, "seconds", "sq * 0.5", 0, "sq * 1.22", -0.0052, ["signal_red", "signal_green", "lens_red"], places=2, pick="lit")]),
     button.box(0.115, 0.2, 0.06, 0, 0, 0.02, "safety_yellow", ALL, round=0.012), button.drum(0.034, 0.01, 0, -0.03, 0.054, "sign_black", MID, round=0.003), button.drum(0.025, 0.016, 0, -0.03, 0.062, "steel_brushed", MID, round=0.005), button.box(0.075, 0.07, 0.0014, 0, 0.052, 0.0507, "sign_white", NEAR, hide="back"), draw(button, moved(WALKING, 1, 0, -0.5), 0.06, 0, 0.052, 0.0521, "sign_black", lv=NEAR), button.drum(0.004, 0.004, 0.042, -0.075, 0.051, "led_red", NEAR)],
    dict(sq="ld + 0.05", yc="low + sq"), fixed="xz", loose=True, over=0.05, lights=[glimmer([0, "yc + (0.5 - lit) * sq", "(i == 0 ? 1 : -1) * 0.36"], "1 + both", when="lit < 2", kelvin="lit == 0 ? 1200 : 7000")], anchors=[anchor("button", "hand", [0, 1.05, 0.12], 180, when="push"), feed()], facts=[fact("steps", "Metros que se atravessa andando", "Metres crossed at a walk", "seconds * 1.2", "m", when="timer")])

lane_heads = Aim(["-w / 2 + 0.6 + (w - 1.2) * (k + 0.5) / lanes", "ya", "zb + 0.2"], n="lanes")
gantry = recipe("signal_gantry", "Signal gantry", MBST + "sinalização semafórica: um grupo focal por faixa de 3,00 a 3,60 m, altura livre de 5,50 m; pórtico metálico de 8 a 24 m", ["w", f"ya + {head_top} + 0.02", 1.2],
    [length("w", "Vão do pórtico", "Gantry span", 9, 5.5, 24, "x"), length("h", "Altura livre sobre a pista", "Clear height over the road", 5.5, 4.5, 6.5, "y"), choice("beam_", "Viga", "Beam", "tube", ("tube", "Tubo", "Tube"), ("truss", "Treliça", "Truss")), LENS, LIT, switch("left_", "Seta à esquerda na primeira faixa", "Left arrow in the first lane", True), *TIMER, switch("back", "Anteparo preto", "Black backplate", True), STEEL("galvanised", "Pórtico", "Gantry"), CASE()],
    [box(0.7, 0.12, 1.0, [f"{sg} * (w / 2 - 0.35)", 0, 0], "concrete_fair", ALL, count=2, round=0.015), cyl(0.27, 0.025, [f"{sg} * (w / 2 - 0.35)", 0.12, 0], "metal", MID, count=2, round=0.004), cyl(0.018, 0.05, [f"(i < 8 ? -1 : 1) * (w / 2 - 0.35) + 0.225 * cos(i * 45)", 0.145, "0.225 * sin(i * 45)"], "steel", NEAR, count=16), cyl(0.13, "ytop - 0.135", [f"{sg} * (w / 2 - 0.35)", 0.135, 0], "metal", ALL, count=2, top=0.115), cyl(0.125, 0.02, [f"{sg} * (w / 2 - 0.35)", "ytop - 0.002", 0], "metal", MID, count=2, round=0.006), box(0.1, 0.36, 0.03, [f"{sg} * (w / 2 - 0.35)", 0.6, 0.122], "metal", MID, count=2, round=0.004),
     on("beam_ == 0", [cyl(0.095, "w - 0.9", [0, "ya - (w - 0.9) / 2", 0], "metal", ALL, turn=[0, 0, 90]), cyl(0.16, 0.022, [f"{sx} * (w / 2 - 0.5 - 0.024 * floor(i / 2))", "ya - 0.011", 0], "metal", MID, count=4, turn=[0, 0, 90], round=0.003), box(0.18, 0.3, 0.2, [f"{sg} * (w / 2 - 0.42)", "ya - 0.15", 0], "metal", MID, count=2, round=0.006)]), on("beam_ == 1", lattice("nb", "-w / 2 + 0.42", "w / 2 - 0.42", "ya - 0.3", "ya + 0.3", "-0.22", "0.22", 0.035)),
     box(0.09, "beam_ ? 0.66 : 0.24", 0.06, ["-w / 2 + 0.6 + (w - 1.2) * (i + 0.5) / lanes", "ya - (beam_ ? 0.33 : 0.12)", "zb + 0.025"], "metal", MID, count="lanes", round=0.006), vehicle(lane_heads), lane_heads.drum("ld / 2 + 0.001", 0.022, 0, "(1 - q) * sec", 0.015, "sign_black", MID, times=3, when="left_ && k == 0"), lane_heads.face(LAYER, scaled(turned_(HEADED, 90)), 0, "(1 - q) * sec", 0.0268, LENSES, MID, times=3, let=dict(c="ld * 0.7"), when="left_ && k == 0", **GLOWS)],
    dict(**LAMP, ya="h + 1.5 * sec + (back ? 0.13 : 0)", ytop="ya + 0.4", zb="beam_ ? 0.255 : 0.085", lanes="max(1, floor((w - 1.2) / 3.2))", nb="max(4, round((w - 0.84) / 0.9))"), fixed="z", loose=True, over=0.12, clear=dict(front=2), lights=[glimmer(["-w / 2 + 0.6 + (w - 1.2) * (i + 0.5) / lanes", "ya + (1 - lit) * sec", "zb + 0.4"], "min(lanes, 4)")], anchors=[feed("w / 2 - 0.35")], facts=[fact("lanes", "Faixas", "Lanes", "lanes")])

# ---- flashing lamps and cameras
SOME = [("cross", "Cruzamento", "Crossroads"), ("bump", "Lombada", "Speed bump"), ("slippery", "Pista escorregadia", "Slippery road")]
blink = Aim(["pair == 1 ? 0 : (k - 0.5) * 0.5", "yl", 0.16], n="pair")
low_sign = Aim([0, "yl - 0.3 - 0.42426", 0], when="sign_ > 0")
flashing = recipe("flashing_signal", "Flashing warning light", MBST + "sinalização semafórica de advertência: lente amarela de 200 ou 300 mm em pisca, uma ou duas; medidas de mercado: poste de 3 a 4 m, painel solar de 20 a 40 W", ["pair == 2 ? 1.0 : sign_ > 0 ? 0.86 : 0.5", "h", 0.7],
    [length("h", "Altura", "Height", 3.6, 2.8, 4.5, "y"), count("pair", "Luzes", "Lamps", 2, 1, 2), choice("phase", "Luz acesa", "Lamp that is lit", "all", ("all", "Todas", "All"), ("first", "Esquerda", "Left"), ("second", "Direita", "Right"), ("off", "Apagada", "Off")), LENS, switch("sun_", "Painel solar", "Solar panel", True), choice("sign_", "Placa embaixo", "Sign below", "cross", ("none", "Sem", "None"), *SOME), STEEL(), CASE("safety_yellow")],
    [small_foot(), cyl(0.045, "h - 0.06 - (sun_ ? 0.16 : 0.03)", [0, 0.06, 0], "metal", ALL), cyl(0.048, 0.02, [0, "h - 0.03 - (sun_ ? 0.14 : 0)", 0], "metal", MID, round=0.006), bar(0.02, [[-0.3, 0, 0], [0.3, 0, 0]], [0, "yl", 0.02], "metal", ALL, when="pair == 2"), box(0.11, 0.09, 0.1, [0, "yl - 0.045", 0.01], "metal", MID, round=0.006), blink.box(0.06, 0.1, 0.09, 0, 0, -0.125, "metal", MID, round=0.004),
     blink.drum("ld / 2 + 0.03", 0.1, 0, 0, -0.05, "body", ALL, round=0.012), blink.drum("ld / 2", 0.02, 0, 0, 0.004, ["signal_amber", "lens_amber"], ALL, top="ld * 0.44", pick="phase == 0 || phase == k + 1 ? 0 : 1"), blink.ring([["ld / 2 + 0.012", 0], ["ld / 2 + 0.012", "ld * 0.8"], ["ld / 2 + 0.007", "ld * 0.8"], ["ld / 2 + 0.007", 0]], 0, 0, -0.001, "body", MID, sweep=180), blink.box(0.005, "ld * 0.22", "ld * 0.75", "(q == 0 ? -1 : 1) * (ld / 2 + 0.0095)", "-ld * 0.11", "ld * 0.375", "body", MID, times=2),
     on("sun_", [box(0.42, 0.025, 0.32, [0, "h - 0.115", -0.02], "alu_natural", ALL, turn=[20, 0, 0], round=0.003), box(0.39, 0.002, 0.29, [0, "h - 0.0915", -0.0115], "solar_blue", ALL, turn=[20, 0, 0], hide="bottom"), box(0.06, 0.05, 0.06, [0, "h - 0.165", 0], "metal", MID, round=0.004), box(0.2, 0.26, 0.12, [0, "yl - 0.13", -0.11], "alu_white", MID, round=0.008)]),
     plate(low_sign, diamond, *YELLOW), [draw(low_sign, art, "w * 0.8", 0, 0, z_of(4), "sign_black", when=f"sign_ == {[a for a, _, _ in SOME].index(name) + 1}") for name, _, _, art in KINDS if name in [a for a, _, _ in SOME]], box(0.13, 0.034, 0.11, [0, "yl - 0.3 - 0.42426 + (i == 0 ? -0.2 : 0.2) - 0.017", 0.004], "galvanised", MID, count="sign_ > 0 ? 2 : 0", round=0.003)],
    dict(w="0.6", zf="0.0641", ld="0.2 + 0.1 * lens", yl="h - (sun_ ? 0.36 : 0.22) - ld * 0.35"), fixed="xz", loose=True, over=0.1, lights=[dict(at=["pair == 1 ? 0 : (i - 0.5) * 0.5", "yl", 0.42], lumens=30, kelvin=2000, count="pair", when="phase == 0 || phase == i + 1")], anchors=[feed()])

CAMS = Aim(["form == 1 ? xp - arm + 0.5 + (arm - 1.2) * k / max(cams - 1, 1) : 0", "form == 1 ? tall - 0.22 : tall - 0.2 - 0.42 * k", "form == 1 ? 0.12 : 0.1"], tilt="form == 1 ? -28 : -10", n="cams", when="form < 2")
LIMIT = Aim(["xp", "form == 0 ? tall - 0.68 - 0.42 * (cams - 1) : form == 1 ? 2.6 : tall - 0.36", 0])
TOTEM = Aim([0, "tall - 0.98", 0.15], when="form == 2")
camera = recipe("speed_camera", "Speed camera", M + "caixa de medidor de 24 por 20 por 40 cm, a 3 ou 4 m num poste ou a 5 m sobre as faixas; lombada eletrônica de até 2,80 m com mostrador de 50 cm; placa R-19 junto (" + MBST[:-2] + ")", ["form == 1 ? arm + 0.6 : 0.8", "tall", 0.8],
    [choice("form", "Tipo", "Type", "pole", ("pole", "Caixas no poste", "Boxes on a pole"), ("arm", "Braço sobre as faixas", "Arm over the lanes"), ("totem", "Lombada eletrônica", "Speed display")), length("h", "Altura", "Height", 3.6, 2.4, 6.5, "y"), length("arm", "Avanço do braço", "Arm reach", 4, 2.5, 8, "x", when="form == 1"), count("cams", "Câmeras", "Cameras", 2, 1, 3, when="form < 2"), number("limit", "Limite", "Limit", "number", "km/h", 60, 20, 120, 10), number("speed", "Velocidade no mostrador", "Speed on the display", "count", "km/h", 52, 5, 140, 1, when="form == 2"), only("form != 2", STEEL()), CASE("alu_white")],
    [on("form < 2", [small_foot("xp"), cyl("rp", "tall - 0.08", ["xp", 0.06, 0], "metal", ALL), cyl("rp + 0.004", 0.02, ["xp", "tall - 0.022", 0], "metal", MID, round=0.006), box(0.3, 0.42, 0.17, ["xp", 1.1, "0 - rp - 0.09"], "body", MID, round=0.012), box(0.26, 0.38, 0.004, ["xp", 1.12, "0 - rp - 0.1765"], "body", NEAR, round=0.0015), box("2 * rp + 0.04", 0.034, "rp + 0.03", ["xp", "(form == 1 ? 2.6 : tall - 0.68 - 0.42 * (cams - 1)) + (i == 0 ? -0.12 : 0.09)", "rp / 2"], "galvanised", MID, count=2, round=0.003)]),
     on("form == 1", [cyl(0.055, "arm - rp", ["xp - rp - (arm - rp) / 2", "tall - 0.15 - (arm - rp) / 2", 0], "metal", ALL, top=0.04, turn=[0, 0, 90]), cyl(0.11, 0.018, ["xp - rp - 0.03", "tall - 0.159", 0], "metal", MID, turn=[0, 0, 90], round=0.003), ball(0.041, ["xp - arm", "tall - 0.15", 0], "metal", NEAR), tube(0.02, [["xp - rp * 0.8", "tall - 0.9", 0], ["xp - arm * 0.35", "tall - 0.19", 0]], [0, 0, 0], "metal", MID)]),
     # each camera: the housing with its hood, the window with lens and infrared lamps, a bracket
     CAMS.box(0.24, 0.2, 0.4, 0, 0, 0.12, "body", ALL, round=0.012), CAMS.box(0.27, 0.008, 0.47, 0, 0.108, 0.135, "body", MID, round=0.003), CAMS.box(0.2, 0.16, 0.004, 0, 0, 0.3215, "screen_dark", ALL, hide="back"), CAMS.ring([[0.03, 0], [0.042, 0], [0.042, 0.012], [0.03, 0.012], [0.03, 0]], -0.045, 0.02, 0.3235, "steel", NEAR), CAMS.drum(0.03, 0.006, -0.045, 0.02, 0.3265, "glass_cobalt", NEAR), CAMS.drum(0.008, 0.004, "0.03 + 0.024 * (q % 3)", "0.045 - 0.024 * floor(q / 3)", 0.3255, "led_red", NEAR, times=9), CAMS.box(0.07, 0.05, 0.1, 0, -0.02, -0.1, "metal", MID, round=0.004),
     # the totem with its display and two yellow lamps
     on("form == 2", [box(0.8, 0.12, 0.42, [0, 0, 0], "concrete_fair", ALL, round=0.012), box(0.68, "tall - 0.3", 0.3, [0, 0.12, 0], "body", ALL, round=0.02), box(0.52, 0.46, 0.02, [0, 0.42, 0.146], "body", NEAR, round=0.004), box(0.34, 0.1, 0.16, [0, "tall - 0.182", 0], "body", MID, round=0.01), cyl(0.05, 0.07, [f"{sg} * 0.1", "tall - 0.084", 0], "signal_amber", MID, count=2, round=0.02)]),
     TOTEM.box(0.54, 0.4, 0.012, 0, 0, 0.002, "sign_black", ALL, round=0.003), digits(TOTEM, "speed", "0.24", 0, -0.09, 0.0092, ["signal_red", "signal_green"], pick="speed > limit ? 0 : 1"), lettering(TOTEM, ["km/h"], "0.05", 0, -0.17, 0.0092, "signal_amber", soft=0), TOTEM.box(0.2, 0.14, 0.012, 0, -0.42, 0.002, "screen_dark", MID, round=0.003), TOTEM.drum(0.035, 0.01, 0, -0.42, 0.013, "glass_cobalt", NEAR),
     plate(LIMIT, disc, ("sign_red", 0), ("sign_white", "w * 0.095")), digits(LIMIT, "limit", "w * (limit >= 100 ? 0.27 : 0.36)", 0, "limit >= 100 ? -w * 0.08 : -w * 0.13", z_of(3), "sign_black"), lettering(LIMIT, ["km/h"], "w * 0.1", 0, "-w * 0.29", z_of(3), "sign_black", r=0.085)],
    dict(tall="form == 1 ? max(h, 5) : form == 2 ? min(h, 2.8) : h", w="0.46", rp="form == 1 ? 0.075 : 0.05", xp="form == 1 ? arm / 2 : 0", zf="form == 2 ? 0.1545 : rp + 0.035"), fixed="z", loose=True, over=0.15, lights=[dict(at=[0, "tall - 0.98", 0.45], lumens=30, kelvin="speed > limit ? 1200 : 7000", when="form == 2")], anchors=[feed("xp")], facts=[fact("excess", "Acima do limite", "Over the limit", "max(0, speed - limit)", "km/h", when="form == 2")])

# ------------------------------------------------------------------ works
TAPE = lambda t: f"-(l - base) / 2 + each_ * (bay + {t})"
X_ = "-(l - base) / 2 + each_ * i"
cone = recipe("road_cone", "Traffic cone", "ABNT NBR 15071 (cones para sinalização viária); medidas de mercado: 50 ou 75 cm de altura, base quadrada de 30 a 40 cm, duas faixas brancas refletivas, um cone a cada 1 a 3 m", ["max(l, base)", "h + (lamp ? 0.17 : 0)", "base"],
    [length("l", "Comprimento da fila", "Row length", 3.6, 0.4, 20, "x"), length("h", "Altura do cone", "Cone height", 0.75, 0.3, 1, "y"), length("gap", "Distância entre cones", "Cone spacing", 1.6, 0.8, 4, step=0.1), switch("tape", "Fita zebrada", "Striped tape", False), switch("lamp", "Pisca no topo", "Flashing lamp on top", False), stuff("cone_", "Cone", "Cone", "plastic_orange", "plastic paint"), stuff("stripe", "Faixas", "Bands", "sign_white", "paint plastic")],
    [box("base", 0.028, "base", [X_, 0, 0], "rubber", ALL, count="cones", round=0.008), box("base * 0.86", 0.012, "base * 0.86", [X_, 0.027, 0], "cone_", MID, count="cones", round=0.005), lathe([["r0", 0], ["r0 * 0.94", 0.012, 0.004], ["r1", "hc - 0.006", 0.003], ["r1 - 0.005", "hc"], ["r1 - 0.006", "hc - 0.05"], [0, "hc - 0.05"]], [X_, 0.038, 0], "cone_", MID, count="cones"), cyl("r0", "hc", [X_, 0.038, 0], "cone_", FAR, count="cones", top="r1"),
     cyl("lerp(r0 * 0.94, r1, y_) + 0.003", "hc * 0.17", ["-(l - base) / 2 + each_ * floor(i / 2)", "0.038 + hc * y_", 0], "stripe", MID, let=dict(y_="i % 2 == 0 ? 0.36 : 0.66"), count="cones * 2", top="lerp(r0 * 0.94, r1, y_ + 0.17) + 0.003"), cyl("lerp(r0, r1, 0.36) + 0.004", "hc * 0.45", [X_, "0.038 + hc * 0.36", 0], "stripe", FAR, count="cones", top="lerp(r0, r1, 0.81) + 0.004"),
     on("lamp", [cyl("r1 * 0.8", 0.07, [X_, "h - 0.045", 0], "plastic_black", NEAR, count="cones", round=0.004), box("r1 * 1.5", 0.07, "r1 * 1.5", [X_, "h - 0.045", 0], "plastic_black", [1, 1], count="cones", hide="top bottom"), box(0.1, 0.045, 0.05, [X_, "h + 0.02", 0], "safety_yellow", MID, count="cones", round=0.006), cyl(0.048, 0.055, [X_, "h + 0.085", 0], "signal_amber", ALL, count="cones", turn=[90, 0, 0], round=0.012)]),
     sheet(0.0012, [[TAPE("t0"), "yt - 4 * drop * t0 * (1 - t0) - 0.035", 0], [TAPE("t1"), "yt - 4 * drop * t1 * (1 - t1) - 0.035", 0], [TAPE("t1"), "yt - 4 * drop * t1 * (1 - t1) + 0.035", 0], [TAPE("t0"), "yt - 4 * drop * t0 * (1 - t0) + 0.035", 0]], [0, 0, 0], ["sign_orange", "sign_white"], MID, let=dict(bay="floor(i / strips)", t0="(i % strips) / strips", t1="t0 + 1 / strips"), count="tape ? (cones - 1) * strips : 0", pick="i % 2"), box("each_ - r1", 0.05, 0.002, ["-(l - base) / 2 + each_ * (i + 0.5)", "yt - drop * 0.7 - 0.025", 0], "sign_orange", FAR, count="tape ? cones - 1 : 0", hide="left right top bottom")],
    dict(base="clamp(h * 0.52, 0.22, 0.42)", hc="h - 0.038", r0="base * 0.36", r1="clamp(h * 0.036, 0.018, 0.034)", cones="max(1, 1 + floor((l - base) / gap + 0.001))", each_="cones > 1 ? (l - base) / max(cones - 1, 1) : 0", yt="h - 0.09", drop="min(each_ * 0.045, yt / 2)", strips="each_ < 1.2 ? 6 : 10"), fixed="z", loose=True, over=0.02, lights=[dict(at=["-(l - base) / 2 + each_ * i", "h + 0.1", 0.14], lumens=10, kelvin=2000, count="min(cones, 4)", when="lamp")], anchors=[anchor("carry", "hand", ["-(l - base) / 2", "h", 0], 180)], facts=[fact("cones", "Cones", "Cones", "cones")])

BOARD = Aim([0, "hr - 0.13 - bay_ * floor(k / 2)", "(k % 2 == 0 ? 1 : -1) * lerp(foot_, 0.024, (hr - 0.13 - bay_ * floor(k / 2)) / hr)"], yaw="k % 2 * 180", tilt="lean", n="rails * 2")
NOTE = Aim([0, "yn", "lerp(foot_, 0.024, yn / hr) + 0.012"], tilt="lean", when="note > 0")
L_ = "lamps == 1 ? 0 : (i - 0.5) * (w - 0.24)"
barrier = recipe("road_barrier", "Road barrier", M + "cavalete dobrável de 1,00 a 1,50 m por 1,00 m de altura, tábuas de 15 a 20 cm com faixas laranja e brancas de 15 cm a 45 graus, pisca amarelo de 18 cm", ["w", "h", "2 * foot_ + 0.06"],
    [length("w", "Largura", "Width", 1.3, 0.8, 2.6, "x"), length("h", "Altura", "Height", 1.25, 0.9, 1.7, "y"), count("rails", "Tábuas de cada lado", "Boards on each side", 2, 1, 3), choice("note", "Placa", "Notice", "none", ("none", "Sem", "None"), ("works", "OBRAS", "OBRAS (works)"), ("detour", "DESVIO", "DESVIO (detour)")), count("lamps", "Piscas", "Flashing lamps", 1, 0, 2), switch("lit", "Pisca aceso", "Lamp lit", True, when="lamps > 0"), stuff("stripe", "Faixas", "Stripes", "sign_orange", "paint plastic"), stuff("frame", "Armação", "Frame", "galvanised", "metal wood paint")],
    [bar(0.02, [[0, 0.012, "sd * foot_"], [0, "hr", "sd * 0.024"]], [f"(i < 2 ? -1 : 1) * (w / 2 - 0.12)", 0, 0], "frame", ALL, let=dict(sd=sx), count=4), box(0.06, 0.018, 0.07, [f"(i < 2 ? -1 : 1) * (w / 2 - 0.12)", 0, f"{sx} * foot_"], "rubber", MID, count=4, round=0.005), box("w - 0.2", 0.03, 0.03, [0, 0.2, f"{sg} * lerp(foot_, 0.024, 0.215 / hr)"], "frame", MID, count=2, round=0.003), cyl(0.012, "w - 0.16", [0, "hr - 0.02 - (w - 0.16) / 2", 0], "steel", MID, turn=[0, 0, 90]), tube(0.004, [[0, 0.32, "-lerp(foot_, 0.024, 0.32 / hr)"], [0, 0.27, 0], [0, 0.32, "lerp(foot_, 0.024, 0.32 / hr)"]], [f"{sg} * (w / 2 - 0.12)", 0, 0], "steel", NEAR, count=2, bend=0.2),
     BOARD.box("w", 0.17, 0.018, 0, 0, 0.03, "sign_white", ALL, round=0.003), BOARD.face(LAYER, [["-pitch / 4 - 0.082", -0.082], ["pitch / 4 - 0.082", -0.082], ["pitch / 4 + 0.082", 0.082], ["-pitch / 4 + 0.082", 0.082]], "-w / 2 + 0.082 + pitch * (q + 0.36)", 0, 0.0397, "stripe", ALL, times="ns"), BOARD.drum(0.009, 0.004, "(q == 0 ? -1 : 1) * (w / 2 - 0.12)", 0, 0.0418, "steel", NEAR, times=2),
     NOTE.box("0.62", 0.24, 0.004, 0, 0, 0.034, "sign_orange", ALL, round=0.001), [lettering(NOTE, [t_], 0.11, 0, -0.055, 0.0367, "sign_black", when=f"note == {n + 1}", r=0.085) for n, t_ in enumerate(("OBRAS", "DESVIO"))],
     on("lamps > 0", [cyl(0.012, 0.09, [L_, "hr - 0.03", 0], "steel", ALL, count="lamps"), box(0.13, 0.08, 0.07, [L_, "hr + 0.04", 0], "safety_yellow", ALL, count="lamps", round=0.01), cyl(0.075, 0.05, [L_, "hr + 0.165", 0], "safety_yellow", ALL, count="lamps", turn=[90, 0, 0], round=0.01), cyl(0.066, 0.076, [L_, "hr + 0.152", 0], ["lens_amber", "signal_amber"], ALL, count="lamps", turn=[90, 0, 0], round=0.014, pick="lit")])],
    dict(hr="h - (lamps > 0 ? 0.27 : 0)", foot_="clamp(hr * 0.27, 0.2, 0.36)", lean="atan2(foot_ - 0.024, hr)", bay_="(hr - 0.4) / max(rails - 0.35, 1)", yn="hr - 0.13 - (rails > 1 ? bay_ / 2 : 0.215)", ns="max(3, round((w - 0.164) / 0.32))", pitch="(w - 0.164) / ns"), fixed="z", loose=True, over=0.05, lights=[dict(at=["lamps == 1 ? 0 : (i - 0.5) * (w - 0.24)", "hr + 0.19", 0.2], lumens=20, kelvin=2000, count="lamps", when="lit")], anchors=[anchor("read", "stand", [0, 0, 2], 180)])

if __name__ == "__main__":
    save(stop, yield_, speed, no_parking, no_entry, pedestrian, school, warning, direction, street, info, sign_gantry, traffic, crossing, gantry, flashing, camera, cone, barrier)
