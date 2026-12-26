"""What the monuments and the fortress share: places on the faces of a building, mouldings, arches, small turned pieces. No objects are written here."""
import math
from lib import *

M = "Usual sizes: "
STONE = lambda d, pt="Pedra", en="Stone", id="stone", when=None: stuff(id, pt, en, d, "masonry stone rock", when)
when_ = lambda c, parts: [{**p, "when": f"({p['when']}) && ({c})" if "when" in p else c} for p in flat_list(parts)]
W_ = lambda d, lo, hi, pt="Largura", en="Width": length("w", pt, en, d, lo, hi, "x")
D_ = lambda d, lo, hi, pt="Profundidade", en="Depth": length("d", pt, en, d, lo, hi, "z")
H_ = lambda d, lo, hi, pt="Altura", en="Height": length("h", pt, en, d, lo, hi, "y")


def ring(x, z, y=0, cz=0):
    """A path round a rectangle of half sizes x and z, so that an outline's first number points outward and its second up."""
    a, b = f"({cz}) + ({z})", f"({cz}) - ({z})"
    return [[f"-({x})", y, a], [x, y, a], [x, y, b], [f"-({x})", y, b], [f"-({x})", y, a]]


def moulding(points, x, z, material, levels=ALL, y=0, cz=0, cx=0, at=None, **k):
    """An outline (outward, up) that goes round a rectangle and is mitred at its corners."""
    return part("tube", material, levels, at or [cx, 0, 0], points=points, path=ring(x, z, y, cz), **k)


def on_face(u, y, out, yaw, cz=0, cx=0):
    """A place on one of the faces round the middle: u to the right on it, `out` from the middle, yaw where it looks."""
    return [f"({cx}) + ({u}) * cos({yaw}) + ({out}) * sin({yaw})", y, f"({cz}) - ({u}) * sin({yaw}) + ({out}) * cos({yaw})"]


# ------------------------------------------------------------------ pieces of buildings that several monuments share
def cornice(y, high, out, x, z, material, levels=MID, cx=0, cz=0, at=None, **k):
    """A classical cornice round a rectangle: bed, ovolo, corona with its drip, cyma. `high` and `out` are its size."""
    o, u = (lambda a: f"{a} * ({out})"), (lambda a: f"{a} * ({high})")
    pts = [[0, 0], [o(0.10), 0], [o(0.12), u(0.13)], [o(0.20), u(0.16)], [o(0.34), u(0.30)], [o(0.36), u(0.38)], [o(0.74), u(0.40)], [o(0.76), u(0.66)], [o(0.82), u(0.70)], [o(0.88), u(0.86)], [o(1), u(0.92)], [o(1), high], ["-0.12", high], ["-0.12", 0]]
    return part("tube", material, levels, at or [cx, 0, 0], points=pts, path=ring(x, z, y, cz), **k)


def arc(cx, cy, r, a, b, n):
    """Points on an arc from a to b degrees, both ends with it: where many arches are drawn, their corners are counted here and not by the mesher."""
    return [[f"{cx} + ({r}) * {math.cos(math.radians(a + (b - a) * k / n)):.4f}", f"{cy} + ({r}) * {math.sin(math.radians(a + (b - a) * k / n)):.4f}"] for k in range(n + 1)]


arch_line = lambda cx, y0, hw, hs, n=8: [[f"{cx} - ({hw})", y0], [f"{cx} + ({hw})", y0], *arc(cx, f"{y0} + ({hs})", hw, 0, 180, n)]  # an opening with a round head, anticlockwise


def arch_piece(w, r, high, deep, at, material, levels=ALL, n=8, **k):
    """The piece of wall over an arch: as wide as the bay, from the springing up."""
    return prism(deep, [[f"-({w}) / 2", 0], *arc("0", "0", r, 180, 0, n), [f"({w}) / 2", 0], [f"({w}) / 2", high], [f"-({w}) / 2", high]], at, material, levels, **k)


def arch_band(r, wide, deep, at, material, levels=MID, n=8, **k):
    """An archivolt: the half ring over an arch."""
    return prism(deep, [*arc("0", "0", f"{r} + {wide}", 0, 180, n), *arc("0", "0", r, 180, 0, n)], at, material, levels, **k)


def arch_ring(hw, hs, wide, deep, at, material, levels=MID, foot=True, n=8, **k):
    """A frame round an opening with a round head, with a sill or down to the ground."""
    o = f"({hw} + {wide})"
    if foot:
        return prism(deep, [[f"-{o}", f"-({wide})"], [o, f"-({wide})"], *arc("0", hs, o, 0, 180, n)], at, material, levels, holes=[arch_line("0", "0", hw, hs, n)], **k)
    return prism(deep, [[f"-{o}", 0], [f"-({hw})", 0], *arc("0", hs, hw, 180, 0, n), [hw, 0], [o, 0], *arc("0", hs, o, 0, 180, n)], at, material, levels, **k)


def turned_post(r, h, at, material, levels=MID, around=8, **k):
    """A baluster, an urn, a small column: a body turned on the lathe, light enough to be set in rows."""
    rings = [(0, 0.75), (0.34, 1.0), (0.80, 0.42), (1, 0.8)]
    return skin([[0, f"{a} * ({h})", 0] for a, _ in rings], [[f"{b} * ({r})"] * 2 for _, b in rings], at, material, levels, around=around, steps=1, **k)


def urn(r, h, at, material, levels=MID, **k):
    """An urn with a knob, for the corners of a balustrade."""
    rings = [(0, 0.62), (0.08, 0.55), (0.14, 0.26), (0.34, 0.86), (0.48, 1.0), (0.62, 0.78), (0.74, 0.28), (0.87, 0.42), (1, 0.03)]
    return skin([[0, f"{a} * ({h})", 0] for a, _ in rings], [[f"{b} * ({r})"] * 2 for _, b in rings], at, material, levels, around=14, steps=2, **k)
