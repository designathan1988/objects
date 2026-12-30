"""Pieces to build with, not buildings: a wall that leans, battlements for the top of any wall, a gun embrasure for any wall. A bastion, a casemate, a tower or a castle is what a player draws with them.
Usage: python3 tools/make.py kit_walls.py --only id --ways"""
from monument_kit import *

TH = "min(abs(turn), 150)"
T_ = f"min(tan({TH} / 2), 2.4)"  # how far the mitre of a corner runs on, for each metre from the line
UP = ("turn > 0.5", 1), ("turn < -0.5", -1)  # which side is the outer one: the front where the line turns to the left


def mitre(z, side, k):
    """A point of an outer corner, `z` from the line on the outer side. k: 0 where the straight ends, 1 on the mitre, 2 where the next one begins. Gives x, z."""
    return [("0", f"{side} * ({z})"), (f"({z}) * {T_}", f"{side} * ({z})"), (f"({z}) * sin({TH})", f"{side} * ({z}) * cos({TH})")][k]


def face(path, m, uv, levels=ALL, **k):
    """A flat piece of a wall's skin: four points, seen from its front left to right, below first."""
    return shell(2, path, 0.05, [0, 0, 0], m, levels, points=uv, steps=1, flat=True, hide="back left right top bottom", **k)


# ------------------------------------------------------------------ a wall that leans
def rows(lean, pd="pd"):
    """The outline of one side from its foot to its head, with its plinth (the outer side alone has one): (height, distance from the line)."""
    out = lambda y: f"(t / 2 + {lean} * (h - ({y})))"
    return [("0", f"{out('0')} + {pd}"), ("pl", f"{out('pl')} + {pd}"), ("pl + pd * 0.8", out("pl + pd * 0.8")), ("h", out("h"))]


def leaning():
    parts, corner, end = [], [], []
    for lean, side, m in (("front_lean", 1, "front"), ("back_lean", -1, "back")):
        r = rows(lean, "pd" if side > 0 else "0")
        for q, ((y0, z0), (y1, z1)) in enumerate(zip(r, r[1:])):
            when = dict(when="plinth > 0") if q < 2 else {}
            a, b = ("-len / 2", "len / 2") if side > 0 else ("len / 2", "-len / 2")
            parts.append(face([[a, y0, f"{side} * ({z0})"], [b, y0, f"{side} * ({z0})"], [a, y1, f"{side} * ({z1})"], [b, y1, f"{side} * ({z1})"]], m, [[a, y0], [b, y0], [a, f"{y0} + 0.18" if q == 1 else y1], [b, f"{y0} + 0.18" if q == 1 else y1]], **when))
            for w, s in UP:
                if s != side:
                    continue
                for k in (0, 1):  # up to the mitre, and on from it
                    i, j = (k, k + 1) if side > 0 else (k + 1, k)
                    P = lambda z, y, c: [mitre(z, side, c)[0], y, mitre(z, side, c)[1]]
                    along = lambda z, c: {0: "0", 1: f"({z}) * {T_}" if k == 0 else f"0 - ({z}) * {T_}", 2: "0"}[c]  # led on from the straight before it, then back from the one after it
                    corner.append(face([P(z0, y0, i), P(z0, y0, j), P(z1, y1, i), P(z1, y1, j)], m, [[along(z0, i), y0], [along(z0, j), y0], [along(z1, i), f"{y0} + 0.18" if q == 1 else y1], [along(z1, j), f"{y0} + 0.18" if q == 1 else y1]], when=f"({w})" + (" && plinth > 0" if q < 2 else "")))
    F, B = rows("front_lean"), rows("back_lean", "0")
    for q, (y0, y1) in enumerate((("0", "pl"), ("pl", "pl + pd * 0.8"), ("pl + pd * 0.8", "h"))):
        L = lambda k: f"(turn > 90 ? ({B[k][1]}) : ({F[k][1]}))"
        R = lambda k: f"(turn > 90 ? ({F[k][1]}) : ({B[k][1]}))"
        end.append(face([[0, y0, L(q)], [0, y0, f"0 - {R(q)}"], [0, y1, L(q + 1)], [0, y1, f"0 - {R(q + 1)}"]], "front", [[f"0 - {L(q)}", y0], [R(q), y0], [f"0 - {L(q + 1)}", y1], [R(q + 1), y1]], **(dict(when="plinth > 0") if q < 2 else {})))
    # its top: bare masonry, or a coping
    tf, tb = "(t / 2)", "(t / 2)"
    parts.append(face([["-len / 2", "h", tf], ["len / 2", "h", tf], ["-len / 2", "h", f"-{tb}"], ["len / 2", "h", f"-{tb}"]], "top", [["-len / 2", tf], ["len / 2", tf], ["-len / 2", f"-{tb}"], ["len / 2", f"-{tb}"]]))
    for w, side in UP:
        o = [mitre(tf, side, k) for k in range(3)]
        inner = (f"0 - {tb} * {T_}", f"{-side} * {tb}")
        q = [o[0], o[1], inner, o[2]] if side > 0 else [o[1], o[0], o[2], inner]
        corner.append(face([[x, "h" if (x, z) != inner else "h + 0.004", z] for x, z in q], "top", [[x, z] for x, z in q], when=w))
    # the cordon: a roll near the head of the front, all along and round the corners
    roll = lambda r: arc("0", "0", r, -90, 90, 7) + [["-0.06", r], ["-0.06", f"0 - {r}"]]
    zc = "(t / 2 + front_lean * (h - cy))"
    cd = dict(when="cordon > 0")
    parts.append(part("tube", "trim", MID, [0, "cy", 0], points=roll("rc"), path=[["-len / 2", 0, zc], ["len / 2", 0, zc]], **cd))
    corner.append(part("tube", "trim", MID, [0, "cy", 0], points=roll("rc"), path=[[0, 0, zc], [mitre(zc, 1, 1)[0], 0, mitre(zc, 1, 1)[1]], [mitre(zc, 1, 2)[0], 0, mitre(zc, 1, 2)[1]]], when="cordon > 0 && turn > 0.5"))
    return parts, corner, end


parts, corner, end = leaning()
wall_battered = recipe("wall_battered", "Leaning wall", M + "ramparts 3 to 12 m high and 1 to 6 m thick at the head whose face leans back 10 to 25 cm in each metre, retaining walls 5 to 10 cm, plinths of 30 cm to 1.20 m that stand out 10 to 20 cm, a roll of 20 to 40 cm under the parapet", ["len", "h", "t + 2 * max(front_lean, back_lean) * h + 2 * pd"],
    [length("h", "Altura", "Height", 4, 0.4, 14, "y"), length("t", "Espessura no topo", "Thickness at the head", 1.2, 0.2, 6, "z", step=0.05), ratio("front_lean", "Inclinação da frente", "Lean of the front", 0.15, 0, 0.5), ratio("back_lean", "Inclinação de trás", "Lean of the back", 0.0, 0, 0.5), length("plinth", "Altura do embasamento", "Height of the plinth", 0, 0, 2, step=0.05),
     length("cordon", "Raio do cordão", "Radius of the cordon", 0.14, 0, 0.3, step=0.01), length("drop", "Cordão abaixo do topo", "Cordon below the head", 0.3, 0.1, 3, step=0.05, when="cordon > 0"), stuff("front", "Frente", "Front", "fort_render", "masonry concrete"), stuff("back", "Trás", "Back", "castle_rubble", "masonry concrete"), stuff("top", "Topo", "Top", "castle_trim_dark", "masonry concrete ground"), stuff("trim", "Cordão", "Cordon", "castle_trim_dark", "masonry concrete", "cordon > 0")],
    parts, dict(pd="plinth > 0 ? 0.14 : 0", pl="min(plinth, 0.6 * h)", rc="min(cordon, 0.2 * h)", cy="max(rc + 0.02, h - drop - rc)"), corner=corner, end=end, over=0.4, loose=True, place="run", facts=[fact("foot", "Espessura no pé", "Thickness at the foot", "t + (front_lean + back_lean) * h + pd", "m"), fact("volume", "Alvenaria por metro", "Masonry in each metre", "(t + (front_lean + back_lean) * h / 2) * h", "m3")])


# ------------------------------------------------------------------ battlements for the top of any wall
def wedge(z0, z1, y0, high, m, side=1, levels=ALL, when=None, **k):
    """What a band between z0 and z1 beside the line needs on the outside of a corner."""
    p = [mitre(z0, side, 0), mitre(z1, side, 0), mitre(z1, side, 1), mitre(z1, side, 2), mitre(z0, side, 2), mitre(z0, side, 1)]
    p = [[x, f"0 - ({z})"] for x, z in p]
    w = f"({UP[0][0] if side > 0 else UP[1][0]})" + (f" && ({when})" if when else "")
    return prism(high, p if side > 0 else p[::-1], [0, f"({y0}) + ({high}) / 2", 0], m, levels, turn=[-90, 0, 0], when=w, joined=True, **k)


def merlon_outline():
    """Four heads: square, swallow tail, stepped, round. x across, y from the sill of the gaps."""
    a, m = "(mr / 2)", "mh"
    return [[[f"-{a}", 0], [a, 0], [a, m], [f"-{a}", m]],
            [[f"-{a}", 0], [a, 0], [a, f"0.62 * {m}"], [f"1.12 * {a}", m], [f"0.55 * {a}", f"0.93 * {m}"], [0, f"0.56 * {m}"], [f"-0.55 * {a}", f"0.93 * {m}"], [f"-1.12 * {a}", m], [f"-{a}", f"0.62 * {m}"]],
            [[f"-{a}", 0], [a, 0], [a, f"0.34 * {m}"], [f"0.66 * {a}", f"0.34 * {m}"], [f"0.66 * {a}", f"0.67 * {m}"], [f"0.32 * {a}", f"0.67 * {m}"], [f"0.32 * {a}", m], [f"-0.32 * {a}", m], [f"-0.32 * {a}", f"0.67 * {m}"], [f"-0.66 * {a}", f"0.67 * {m}"], [f"-0.66 * {a}", f"0.34 * {m}"], [f"-{a}", f"0.34 * {m}"]],
            [[f"-{a}", 0], [a, 0], *[[f"{math.cos(math.radians(q)):.4f} * {a}", f"max(0, {m} - {a}) + {math.sin(math.radians(q)):.4f} * min({a}, {m})"] for q in range(0, 181, 15)]]]


def battlement():
    zo, zi = "zo", "(zo - t)"
    mid = f"({zo} - t / 2)"
    X = "-len / 2 + (i + 0.5) * len / mn"
    parts = [box("len", "sill", "t", [0, 0, mid], "stone", ALL, joined=True, grain="x", hide="left right")]
    slit = [["-0.05", "0.12"], ["0.05", "0.12"], ["0.05", "min(0.75, mh - 0.15)"], ["-0.05", "min(0.75, mh - 0.15)"]]
    for k, line in enumerate(merlon_outline()):
        w = f"form == {k}"
        parts += [prism("t", line, [X, "sill - 0.004", mid], "stone", MID, count="mn", when=f"{w} && !slits", joined=True, grain="x"), prism("t", line, [X, "sill - 0.004", mid], "stone", MID, count="mn", when=f"{w} && slits", holes=[slit], joined=True, grain="x")]
    parts += [box("mr", "mh * (form == 1 ? 0.85 : form == 2 ? 0.8 : 1)", "t", [X, "sill - 0.004", mid], "stone", FAR, count="mn", joined=True, grain="x", hide="bottom")]
    cap = [["-0.05", 0], ["t + 0.05", 0], ["t + 0.05", 0.05], ["t / 2", 0.16], ["-0.05", 0.05]]
    parts += [prism("mr + 0.1", cap, [X, "sill + mh - 0.004", zi], "cap", MID, count="mn", when="coping && form == 0", turn=[0, -90, 0]), prism("max(0.05, pw - mr - 0.10)", [["-0.04", 0], ["t + 0.04", 0], ["t + 0.04", 0.03], ["-0.04", 0.07]], ["-len / 2 + i * len / mn", "sill - 0.004", zi], "cap", MID, count="mn + 1", let=dict(at_="i"), when="coping && i > 0 && i < mn", turn=[0, -90, 0])]
    # carried on corbels over the wall's face, gaps between them through which one looks down
    nc, s = "max(1, round(len / 0.72))", "len / max(1, round(len / 0.72))"
    out = "jut"
    steps = [["-0.02", 0], [f"0.14 * {out}", 0], [f"0.34 * {out}", "0.10 * ch"], [f"0.38 * {out}", "0.30 * ch"], [f"0.58 * {out}", "0.36 * ch"], [f"0.72 * {out}", "0.48 * ch"], [f"0.74 * {out}", "0.64 * ch"], [f"0.92 * {out}", "0.70 * ch"], [out, "0.84 * ch"], [out, "ch"], ["-0.02", "ch"]]
    far = [["-0.02", 0], [f"0.25 * {out}", 0], [out, "0.72 * ch"], [out, "ch"], ["-0.02", "ch"]]
    xc = f"-len / 2 + i * {s}"
    r = f"({s} / 2 - 0.13)"
    j = dict(when="corbels")
    vault = lambda half: [[f"0 - {half} - 0.13", 0], *[[f"{math.cos(math.radians(q)):.4f} * {half}", f"{math.sin(math.radians(q)):.4f} * {r}"] for q in range(180, -1, -20)], [f"{half} + 0.13", 0], [f"{half} + 0.13", f"{r} + 0.10"], [f"0 - {half} - 0.13", f"{r} + 0.10"]]
    parts += [prism(0.26, steps, [xc, "0 - ch", "zo - jut"], "cap", NEAR, count=nc, turn=[0, -90, 0], **j), prism(0.26, far, [xc, "0 - ch", "zo - jut"], "cap", FROM_MID, count=nc, turn=[0, -90, 0], **j),
              prism(0.22, vault(r), [f"-len / 2 + (i + 0.5) * {s}", f"0 - {r} - 0.09", "zo - 0.12"], "cap", MID, count=nc, **j)]
    corner = [wedge("max(0, zo - t)", "max(0.02, zo)", "0", "sill", "stone", 1, when="zo > 0.02"), wedge("0", "max(0.01, t - zo)", "0", "sill", "stone", -1, when="t - zo > 0.02")]
    corner += [wedge("max(0, zo - t)", "max(0.02, zo)", "sill - 0.004", "mh * (form == 1 ? 0.85 : 1)", "stone", 1, when="zo > 0.15"), wedge("max(0, zo - t) - (zo > t ? 0.05 : 0)", "max(0.02, zo) + 0.05", "sill + mh - 0.008", "0.09", "cap", 1, levels=MID, when="zo > 0.15 && coping && form == 0")]
    parts.append(box("len", 0.1, "zo - 0.23", [0, -0.106, "(zo - 0.23) / 2"], "cap", ALL, joined=True, when="corbels && zo > 0.35", hide="left right"))  # the walk behind the parapet, carried by them
    corner.append(wedge("0", "max(0.02, zo - 0.23)", "-0.106", "0.1", "cap", 1, when="corbels && zo > 0.35"))
    w = "corbels && turn > 0.5"
    wide = f"((zo - 0.12) * {T_})"  # from the last corbel to the one on the corner
    half = f"max(0.03, {wide} / 2 - 0.13)"
    corner += [prism(0.26, steps, [f"(zo - jut) * {T_}", "0 - ch", "zo - jut"], "cap", MID, turn=[0, f"0 - 90 + {TH} / 2", 0], when=w), prism(0.26, steps, [0, "0 - ch", "zo - jut"], "cap", MID, turn=[0, -90, 0], when=w),
               prism(0.22, vault(half), [f"{wide} / 2", f"0 - {r} - 0.09", "zo - 0.12"], "cap", MID, when=f"{w} && {wide} > 0.4"), prism(0.22, vault(half), [f"(zo - 0.12) * sin({TH}) - {wide} / 2 * cos({TH})", f"0 - {r} - 0.09", f"(zo - 0.12) * cos({TH}) + {wide} / 2 * sin({TH})"], "cap", MID, turn=[0, TH, 0], when=f"{w} && {wide} > 0.4")]
    parts.append(box("len", 0.22, 0.2, [0, "-0.32", "zo - 0.12"], "cap", FAR, joined=True, when="corbels", hide="left right top"))
    corner += [wedge("max(0, zo - 0.22)", "max(0.02, zo - 0.02)", "-0.32", "0.22", "cap", 1, levels=FAR, when="corbels && zo > 0.25"), prism(0.26, far, [f"(zo - jut) * {T_}", "0 - ch", "zo - jut"], "cap", FAR, turn=[0, f"0 - 90 + {TH} / 2", 0], when=w), prism(0.26, far, [0, "0 - ch", "zo - jut"], "cap", FAR, turn=[0, -90, 0], when=w)]
    end = [prism(0.26, steps, ["0 - 0.13", "0 - ch", "zo - jut"], "cap", MID, turn=[0, -90, 0], when="corbels && turn < 90")]  # the last one
    for z0, z1, y0, y1, m, w in (("zo", "(zo - t)", "0", "sill", "stone", None), ("(zo - 0.23)", "0", "-0.106", "-0.006", "cap", "corbels && zo > 0.35")):  # its cut ends; at the start of the run front and back have changed places
        L, R_ = f"(turn > 90 ? 0 - {z1} : {z0})", f"(turn > 90 ? 0 - {z0} : {z1})"
        end.append(face([[0, y0, L], [0, y0, R_], [0, y1, L], [0, y1, R_]], m, [[f"0 - {L}", y0], [f"0 - {R_}", y0], [f"0 - {L}", y1], [f"0 - {R_}", y1]], **(dict(when=w) if w else {})))
    return parts, corner, end


parts, corner, end = battlement()
battlements = recipe("battlements", "Battlements", M + "parapets 35 to 60 cm thick and 0.80 to 1.10 m high under gaps of 40 to 90 cm, merlons of 0.80 to 2 m by 0.70 to 1.20 m high; carried on corbels every 60 to 80 cm that stand out 30 to 80 cm", ["len", "sill + mh", "2 * max(abs(zo), abs(zo - t))"],
    [length("sill", "Altura do peitoril", "Height of the sill", 0.95, 0.3, 1.4, step=0.05), length("mh", "Altura da ameia", "Height of the merlons", 0.9, 0.3, 1.6, "y", step=0.05), length("mw", "Largura da ameia", "Width of the merlons", 1.1, 0.35, 2.4, step=0.05), length("gap", "Vão entre ameias", "Gap between them", 0.6, 0.25, 1.4, step=0.05), length("t", "Espessura", "Thickness", 0.45, 0.2, 1, "z", step=0.05),
     choice("form", "Desenho da ameia", "Head of the merlons", "square", ("square", "Reta", "Square"), ("swallow", "Rabo de andorinha", "Swallow tail"), ("stepped", "Em degraus", "Stepped"), ("round", "Redonda", "Round")), length("zo", "Face de fora até a linha", "Outer face from the line", 0.6, 0, 3, step=0.05), switch("slits", "Seteira em cada ameia", "A slit in each merlon", False), switch("corbels", "Sobre mísulas", "On corbels", False), switch("coping", "Capa de pedra", "Stone coping", True, "form == 0"),
     stuff("stone", "Alvenaria", "Masonry", "castle_squared_gold_dark", "masonry concrete"), stuff("cap", "Capas e mísulas", "Copings and corbels", "castle_trim_gold_dark", "masonry concrete", "corbels || coping && form == 0")],
    parts, dict(mn="max(1, floor(len / (mw + gap) + 0.35))", pw="len / max(1, floor(len / (mw + gap) + 0.35))", mr="mw * len / max(1, floor(len / (mw + gap) + 0.35)) / (mw + gap)", jut="clamp(1.1 * t, 0.3, 0.7)", ch="0.95"), corner=corner, end=end, rest="top", below="corbels ? ch : 0", over=1.0, loose=True, place="run", facts=[fact("merlons", "Ameias no trecho", "Merlons in the run", "mn"), fact("gaps", "Vão real", "Actual gap", "pw - mr", "m")])


# ------------------------------------------------------------------ a gun embrasure for any wall
def embrasure():
    N = 5
    out = []
    W, H_ = "w", "h"
    hole = lambda k: (f"(w / 2 * (1 - (1 - waist) * ({k})))", f"(h * (1 - waist_h) * ({k}) * 0.62)", f"(h - h * (1 - waist_h) * ({k}) * 0.38)")
    # stepped: as many frames as there are steps, one behind the other
    d = "((wall - 0.08) / steps)"
    k = "(steps > 1 ? i / max(1, steps - 1) : 1)"
    a, y0, y1 = hole(k)
    out.append(prism(f"{d} + 0.003", [["-w / 2 - fr", "-fr"], ["w / 2 + fr", "-fr"], ["w / 2 + fr", "h + fr"], ["-w / 2 - fr", "h + fr"]], [0, 0, f"wall / 2 - 0.04 - (i + 0.5) * {d}"], "stone", ALL, count="steps", when="form == 0", holes=[[[f"0 - {a}", y0], [a, y0], [a, y1], [f"0 - {a}", y1]]]))
    # splayed: four slopes from the mouth to the waist, the same again widening inwards behind it
    zf, zw, zb = "(wall / 2 + 0.015)", "(wall / 2 - 0.62 * wall)", "(0 - wall / 2 - 0.015)"
    a, y0, y1 = hole("1")
    for z0, z1, s0, s1 in ((zf, zw, "0", "1"), (zw, zb, "1", "0.45")):
        A, B = hole(s0), hole(s1)
        L = f"({z0} - {z1})"
        for p, uv in (([[f"0 - {A[0]}", A[1], z0], [A[0], A[1], z0], [f"0 - {B[0]}", B[1], z1], [B[0], B[1], z1]], "x"), ([[A[0], A[2], z0], [f"0 - {A[0]}", A[2], z0], [B[0], B[2], z1], [f"0 - {B[0]}", B[2], z1]], "x"),
                      ([[f"0 - {A[0]}", A[1], z0], [f"0 - {B[0]}", B[1], z1], [f"0 - {A[0]}", A[2], z0], [f"0 - {B[0]}", B[2], z1]], "y"), ([[B[0], B[1], z1], [A[0], A[1], z0], [B[0], B[2], z1], [A[0], A[2], z0]], "y")):
            out.append(face(p, "stone", [[q[0], q[2]] if uv == "x" else [q[2], q[1]] for q in p], when="form == 1"))
    out.append(box("w + 0.7", 0.22, 0.4, [0, "h + 0.06", "wall / 2 + 0.12"], "stone", ALL, when="hood", grain="x"))
    # an iron shutter in two leaves, inside
    a, y0, y1 = hole("form == 0 ? 1 : 0.45")
    for m, s in (("leaf_a", -1), ("leaf_b", 1)):
        out += [box(f"{a} + 0.05", f"{y1} - {y0} + 0.1", 0.018, [f"{s} * ({a} / 2 + 0.028)", f"{y0} - 0.05", "0 - wall / 2 - 0.10"], "iron", ALL, moves=m, when="shutter"), box(f"{a}", 0.05, 0.014, [f"{s} * ({a} / 2 + 0.028)", f"{y0} + (0.12 + i * 0.66) * ({y1} - {y0})", "0 - wall / 2 - 0.116"], "iron", NEAR, count=2, moves=m, when="shutter")]
    return out


gun_embrasure = recipe("gun_embrasure", "Gun embrasure", M + "mouths of 0.60 to 3 m by 0.50 to 1.40 m that narrow to 15 to 80 cm, in 3 to 5 steps of 15 to 40 cm or in one splay; sills 0.70 to 1.20 m above the floor", ["w + 2 * fr", "h", "wall"],
    [length("w", "Largura da boca", "Width of the mouth", 1.6, 0.3, 6, "x"), length("h", "Altura da boca", "Height of the mouth", 0.9, 0.3, 2.4, "y"), length("sill", "Peitoril", "Sill", 0.9, 0, 6, step=0.05), {**length("wall", "Espessura da parede", "Thickness of the wall", 1.2, 0.2, 6, step=0.05), "from": "host"}, choice("form", "Forma", "Shape", "steps", ("steps", "Em degraus", "In steps"), ("splay", "Em leque", "Splayed")), count("steps", "Degraus", "Steps", 4, 1, 7, "form == 0"),
     ratio("waist", "Largura do estreito", "Width of the waist", 0.32, 0.08, 1), ratio("waist_h", "Altura do estreito", "Height of the waist", 0.5, 0.2, 1), switch("hood", "Pala", "Hood", False), switch("shutter", "Portinhola de ferro", "Iron shutter", False), stuff("stone", "Guarnição", "Lining", "concrete_old", "masonry concrete"), stuff("iron", "Ferro", "Iron", "iron_wrought", "metal rust", "shutter")],
    embrasure(), dict(fr="0.3"), cut=dict(w="w", h="h"), over=0.6, loose=True, place="opening",
    moving=[dict(id="leaf_a", name=two("Portinhola", "Shutter"), kind="hinge", axis=[0, 1, 0], at=["0 - w / 2", 0, "0 - wall / 2 - 0.10"], open=110, seconds=1.4, when="shutter"), {"id": "leaf_b", "with": "leaf_a", "name": two("Portinhola", "Shutter"), "kind": "hinge", "axis": [0, 1, 0], "at": ["w / 2", 0, "0 - wall / 2 - 0.10"], "open": -110, "seconds": 1.4, "when": "shutter"}],
    anchors=[anchor("gun", "stand", [0, 0, "0 - wall / 2 - 0.7"], 0)], facts=[fact("waist", "Estreito", "Waist", "w * waist", "m")])

save(wall_battered, battlements, gun_embrasure)
