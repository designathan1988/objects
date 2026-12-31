"""Bodies, faces and beasts built from measures taken on real sculptures (tools/sculpt.py): a net of points for each level, multiplied by the recipe's own size, and a relief picture for what is finer than the net."""
import json
import os

from lib import *

MEASURES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "measures")


def measured(name, size, at=(0, 0, 0), m="stone", levels=(0, 1, 2), **k):
    """The body measured under `name`, `size` high (a formula), at `at`; one surface a level, each with the same relief. `m`: a material, or a tuple of them for a body of several."""
    book = json.load(open(os.path.join(MEASURES, name + ".json")))
    let = dict(k.pop("let", None) or {})
    n_ = "v"
    let[n_] = f"({size}) / {book['unit']}"
    out = []
    if "patches" in book:  # many small reliefs
        for lv in levels:
            for q in book["patches"][lv]:
                skin_ = dict(points=[[u / 1e4, v / 1e4] for u, v in q["laid"]], **({} if book.get("painted") else dict(picture="carved_" + name))) if "laid" in q else {}
                out.append(shell(q["across"], [[f"{n_}*{v}" if v else 0 for v in p] for p in q["points"]], 0.002, list(at), m[q.get("sort", 0)] if isinstance(m, tuple) else m, (lv, lv), steps=1, hide="back left right top bottom", let=let, **skin_, **k))
        return out
    for lv in levels:
        net = book["nets"][lv]
        across, points = net["across"], net["points"]
        rows = len(points) // across
        out.append(shell(across, [[f"{n_}*{v}" if v else 0 for v in p] for p in points], 0.002, list(at), m, (lv, lv), points=[[round(c / (across - 1), 5), round(r / (rows - 1), 5)] for r in range(rows) for c in range(across)], picture="carved_" + name, steps=1, hide="back left right top bottom", let=let, **k))
    return out


def source_of(*names):
    return "; ".join(json.load(open(os.path.join(MEASURES, n + ".json")))["source"] for n in names)


def reach_of(name):
    """How far a measured body reaches sideways (left, right) and back and forth (back, front), in shares of its height."""
    net = json.load(open(os.path.join(MEASURES, name + ".json")))
    points = [p for q in (sum(net["patches"], []) if "patches" in net else net["nets"]) for p in q["points"]]
    x, z = [p[0] / net["unit"] for p in points], [p[2] / net["unit"] for p in points]
    return min(x), max(x), min(z), max(z)


def by(param, values):
    """A formula that takes the k-th value when a choice stands on its k-th option."""
    out = f"({values[-1]})"
    for k in range(len(values) - 2, -1, -1):
        out = f"({param} == {k} ? {values[k]} : {out})"
    return out


wide_of = lambda n: round(2 * max(map(abs, reach_of(n)[:2])), 3)
deep_of = lambda n: round(2 * max(map(abs, reach_of(n)[2:])), 3)
