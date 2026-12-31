"""Bodies, faces and beasts built from measures taken on real sculptures (tools/sculpt.py): a net of points for each level, multiplied by the recipe's own size, and a relief picture for what is finer than the net."""
import json
import os

from lib import *

MEASURES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "measures")


def measured(name, size, at=(0, 0, 0), m="stone", levels=(0, 1, 2), pulls=(), use=(0, 1, 2), flat=1, **k):
    """The body measured under `name`, `size` high (a formula), at `at`; one surface a level, each with the same relief. `m`: a material, or a tuple of them for a body of several.
    `pulls` [(formula from 0 to 1, f)]: how far each point is drawn elsewhere, f(x, y, z) -> (dx, dy, dz) in shares of the height: a neck that rises, a tail that swings.
    `use`: which of the measured nets serves near, medium and far (one of many in a row takes a lighter one). `flat`: how deep it stands in its wall: 1 as measured, less for a relief (a number or a formula)."""
    book = json.load(open(os.path.join(MEASURES, name + ".json")))
    let = dict(k.pop("let", None) or {})
    n_ = "v"
    let[n_] = f"({size}) / {book['unit']}"
    unit_ = book["unit"]
    if flat != 1:
        let["f_"] = f"{n_} * ({flat})"
    for n, (how, _) in enumerate(pulls):
        let[f"p{n}_"] = f"{n_} * ({how})"

    def point(p):
        out = [f"{n if flat != 1 else n_}*{v}" if v else 0 for n, v in zip((n_, n_, "f_"), p)]
        for n, (_, f) in enumerate(pulls):
            for a, d in enumerate(f(*[v / unit_ for v in p])):
                d = round(d * unit_)
                if d:
                    out[a] = f"{out[a] if out[a] else ''}{'+' if d > 0 and out[a] else ''}p{n}_*{d}" if d > 0 else f"{out[a] if out[a] else '0'}-p{n}_*{-d}"
        return out
    out = []
    if "patches" in book:  # many small reliefs
        for lv in levels:
            for q in book["patches"][use[lv]]:
                skin_ = dict(points=[[u / 1e4, v / 1e4] for u, v in q["laid"]], **({} if book.get("painted") else dict(picture="carved_" + name))) if "laid" in q else {}
                out.append(shell(q["across"], [point(p) for p in q["points"]], 0.002, list(at), m[q.get("sort", 0)] if isinstance(m, tuple) else m, (lv, lv), steps=1, hide="back left right top bottom", let=let, **skin_, **k))
        return out
    for lv in levels:
        net = book["nets"][lv]
        across, points = net["across"], net["points"]
        rows = len(points) // across
        out.append(shell(across, [point(p) for p in points], 0.002, list(at), m, (lv, lv), points=[[round(c / (across - 1), 5), round(r / (rows - 1), 5)] for r in range(rows) for c in range(across)], picture="carved_" + name, steps=1, hide="back left right top bottom", let=let, **k))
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
