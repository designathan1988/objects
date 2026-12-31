"""Shoes and boots: one surface through the sections of a last from heel to toe, on a sole of the same outline. For shelves full of them: about two hundred triangles each."""
import math

from lib import *
from carving import num

# from heel to toe: (along, half the width, height of the upper there, how far its top is drawn in, how open it is: 1 where the ankle goes in)
TRAINER = ((-0.139, 0.001, 0.060, 0.5, 0), (-0.132, 0.026, 0.094, 0.55, 0), (-0.108, 0.034, 0.100, 0.62, 1), (-0.070, 0.036, 0.090, 0.66, 1), (-0.030, 0.0365, 0.094, 0.62, 1), (0.004, 0.039, 0.100, 0.52, 0), (0.042, 0.0445, 0.074, 0.50, 0), (0.080, 0.0470, 0.056, 0.60, 0), (0.112, 0.0410, 0.047, 0.66, 0), (0.134, 0.028, 0.037, 0.6, 0), (0.147, 0.001, 0.016, 0.4, 0))
LOAFER = ((-0.137, 0.001, 0.046, 0.5, 0), (-0.130, 0.025, 0.072, 0.60, 0), (-0.106, 0.032, 0.074, 0.72, 1), (-0.066, 0.0335, 0.058, 0.78, 1), (-0.026, 0.0345, 0.057, 0.72, 1), (0.008, 0.038, 0.068, 0.56, 0), (0.046, 0.0425, 0.057, 0.52, 0), (0.084, 0.0440, 0.045, 0.60, 0), (0.118, 0.0375, 0.037, 0.62, 0), (0.142, 0.023, 0.029, 0.55, 0), (0.155, 0.001, 0.012, 0.4, 0))
BOOT = ((-0.139, 0.001, 0.12, 0.6, 0), (-0.134, 0.028, 0.15, 0.80, 0), (-0.112, 0.036, 0.15, 0.96, 1), (-0.070, 0.0385, 0.15, 0.98, 1), (-0.026, 0.038, 0.15, 0.94, 1), (0.006, 0.038, 0.142, 0.62, 0), (0.030, 0.041, 0.098, 0.50, 0), (0.070, 0.0455, 0.066, 0.58, 0), (0.108, 0.0420, 0.054, 0.64, 0), (0.134, 0.029, 0.042, 0.6, 0), (0.148, 0.001, 0.018, 0.4, 0))
ACROSS = ((-1, 0.0, 0), (-1, 0.55, 0), (-1, 0.93, 1), (0, 1, 1), (1, 0.93, 1), (1, 0.55, 0), (1, 0.0, 0))  # places round a section, up its left side and down its right one: side, share of the height, 1 where the top is drawn in


def shoe(last, m, sole, at, count, let=None, when=None, pick=None, sole_pick=None, turn=(0, 0, 0), size=1, laces=None, lace_pick=None, tall=None, side="1", levels=NEAR, foot=0.024, **k):
    """`at`: the middle of its foot. `last`: one of those above; `tall`: how high a boot goes (a formula). `side`: 1 or -1, the right or the left one; `turn`: tipped about x or turned about y, not both; `m`, `sole`, `laces`: materials."""
    kw = dict(let=let, when=when, count=count, turn=list(turn), **k)
    points = []
    for way, share, top in ACROSS:
        for z, w, h, narrow, open_ in last:
            x = w * (narrow if top else 1.03 if share else 0.97)
            y = h * (0.45 if open_ and way == 0 else share)  # the hole the ankle goes in
            lean = 0.010 * max(0, (z - 0.02) / 0.12) ** 2  # the toe bends inwards
            x_ = way * x * size
            up = foot * size + y * size
            if tall and h > 0.09 and y > 0.5 * h:
                up = f"{num(foot * size + 0.09 * size)} + ({tall} - {num(foot * size + 0.09 * size)}) * {num((y - 0.42 * h) / (0.58 * h) * (h - 0.09) / 0.06)}"
            points.append([f"{num(x_)} - {side} * {num(lean * size)}" if lean > 1e-4 else num(x_), up if isinstance(up, str) else num(up), num(z * size)])
    ring = [(w * 1.10 + 0.002, z * 1.02) for z, w, *_ in last]
    outline = [[f"{num(x * size)} - {side} * {num(0.010 * size * max(0, (z - 0.02) / 0.12) ** 2)}", num(-z * size)] for x, z in ring[1:-1:2]] + [[f"{num(-x * size)} - {side} * {num(0.010 * size * max(0, (z - 0.02) / 0.12) ** 2)}", num(-z * size)] for x, z in ring[1:-1:2][::-1]]
    high_ = foot * size + 0.006
    out = [shell(len(last), points, 0.002, at, m, levels, steps=1, pick=pick, hide="back left right top bottom", **kw),
           prism(num(high_), [[a, b] for a, b in outline][::-1], [at[0], f"{at[1]} + {num(high_ / 2)} * cos({turn[0]})", f"{at[2]} + {num(high_ / 2)} * sin({turn[0]})"], sole, levels, pick=sole_pick, **{**kw, "turn": [f"{turn[0]} - 90", turn[1], 0]})]
    if laces:
        out.append(sheet(0.002, [[num(-0.013 * size), num((foot + 0.0965) * size), num(0.014 * size)], [num(0.013 * size), num((foot + 0.0965) * size), num(0.014 * size)], [num(0.015 * size), num((foot + 0.0675) * size), num(0.060 * size)], [num(-0.015 * size), num((foot + 0.0675) * size), num(0.060 * size)]], at, laces, levels, pick=lace_pick, **kw))
    return out
