"""Bodies, faces and beasts built from measures taken on real sculptures (tools/sculpt.py): a net of points for each level, multiplied by the recipe's own size, and a relief picture for what is finer than the net."""
import json
import os

from lib import *

MEASURES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "measures")


def measured(name, size, at=(0, 0, 0), m="stone", levels=(0, 1, 2), **k):
    """The body measured under `name`, `size` high (a formula), at `at`; one surface a level, each with the same relief."""
    book = json.load(open(os.path.join(MEASURES, name + ".json")))
    let = dict(k.pop("let", None) or {})
    n_ = "ms"
    let[n_] = f"({size}) / {book['unit']}"
    out = []
    for lv in levels:
        net = book["nets"][lv]
        across, points = net["across"], net["points"]
        rows = len(points) // across
        out.append(shell(across, [[f"{n_}*{v}" if v else 0 for v in p] for p in points], 0.002, list(at), m, (lv, lv), points=[[round(c / (across - 1), 5), round(r / (rows - 1), 5)] for r in range(rows) for c in range(across)], picture="carved_" + name, steps=1, hide="back left right top bottom", let=let, **k))
    return out


def source_of(*names):
    return "; ".join(json.load(open(os.path.join(MEASURES, n + ".json")))["source"] for n in names)
