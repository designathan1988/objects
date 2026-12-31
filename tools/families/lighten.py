"""Makes a recipe light enough for the room its group has, by taking away what the eye misses least.
A profile loses the point that lies nearest to the line between its neighbours, a skin or a shell the ring, a round body a side of its many: each
step is the one that saves most for the least error in metres. The room is the checker's (reference/rules.json); nothing here changes it.
lib.py calls it for every recipe that comes out too heavy."""
import copy
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import recipe as R
import check_objects as C


PLUMP = 0.035  # as in studio/js/mesh.js


def off(a, b, c):
    """How far b lies from the line a to c."""
    u, w = [q - p for p, q in zip(a, c)], [q - p for p, q in zip(a, b)]
    n = sum(x * x for x in u)
    t = max(0, min(1, sum(x * y for x, y in zip(u, w)) / n)) if n > 1e-12 else 0
    return math.sqrt(sum((y - t * x) ** 2 for x, y in zip(u, w)))


def turned(path, n):
    """By how many degrees a path turns at a point."""
    a, b = [q - p for p, q in zip(path[n - 1], path[n])], [q - p for p, q in zip(path[n], path[n + 1])]
    l = math.hypot(*a) * math.hypot(*b)
    return math.degrees(math.acos(max(-1, min(1, sum(p * q for p, q in zip(a, b)) / l)))) if l > 1e-12 else 180


def numbers(part, key):
    return [[float(v) for v in q[:3]] for q in part[key]]


def without(key, *gone):
    return lambda p: {**p, key: [q for k, q in enumerate(p[key]) if k not in gone]}


def with_(**new):
    return lambda p: {**p, **new}


def choices(built, level):
    """What may be taken from a part: (error in metres, what is done to it). `built`: one of its copies, in numbers; what is done to it holds for its formulas too."""
    shape = built["shape"]
    if shape == "lathe" and len(built["points"]) > 3:
        line, q = built["points"], [p[:2] for p in numbers(built, "points")]
        for k in range(1, len(q) - 1):
            if not any(len(line[n]) > 3 and line[n][3] for n in (k - 1, k)):
                left = q[:k] + q[k + 1:]
                sharp = max([turned(left, n) for n in range(max(1, k - 1), min(len(left) - 1, k + 1))] or [0]) > 40 >= max(turned(q, n) for n in range(max(1, k - 1), min(len(q) - 1, k + 2)))
                yield (8 if sharp else 2.5) * off(q[k - 1], q[k], q[k + 1]), without("points", k)  # it shows all round, against the sky; and a curve that breaks turns into an edge
        for k, p in enumerate(line):
            if len(p) > 2 and p[2] > 0:  # a round corner drawn sharp
                yield 0.3 * p[2], lambda p, k=k: {**p, "points": [v[:2] if n == k else v for n, v in enumerate(p["points"])]}
    if shape == "tube" and len(built["path"]) > 3:
        q = numbers(built, "path")
        for k in range(1, len(q) - 1 if off(q[0], q[-1], q[0]) > 1e-6 or len(q) > 7 else 0):  # a ring keeps six sides
            left = q[:k] + q[k + 1:]
            if max(turned(left, n) for n in range(max(1, k - 1), min(len(left) - 1, k + 1))) < 95:  # sharper, and the mitre shoots out
                yield off(q[k - 1], q[k], q[k + 1]), without("path", k)
        if len(built.get("points", [])) > 4:
            q = [p[:2] for p in numbers(built, "points")]
            for k in range(len(q)):
                yield 1.5 * off(q[k - 1], q[k], q[(k + 1) % len(q)]), without("points", k)
    if shape == "skin":
        path, rings = numbers(built, "path"), [(q + [0] * 3)[:2] for q in numbers(built, "points")]
        wide, steps = max(max(abs(v) for v in q[:3]) for q in rings), int(built.get("steps", 4) or 4)
        all_ = [[*a, *b] for a, b in zip(path, rings)]
        bend = [off(all_[k - 1], all_[k], all_[k + 1]) for k in range(1, len(path) - 1)]
        if steps > 1:
            yield max(bend or [0]) / 2 * (1 / (steps - 1) ** 2 - 1 / steps ** 2), with_(steps=steps - 1)
        elif len(path) > 3:
            for k, e in enumerate(bend):
                yield e, lambda p, k=k + 1: without("path", k)(without("points", k)(p))
        n, folds = R.skinned(built, 0)[0], int(built.get("folds", 0) or 0)
        least = max(5 if wide < 0.02 else 6 if wide < 0.05 else 8 if wide < 0.12 else 12, 2 * folds)
        if n - 2 >= least:
            deep = max([q[3] for q in built["points"] if len(q) > 3] or [0]) if folds else 0
            yield wide * (math.cos(math.pi / n) - math.cos(math.pi / (n - 2))) * (1 + 6 * deep), with_(around=n - 2)
    if shape == "shell" and not (built.get("points") and str(built.get("picture", "")).startswith("carved_")):  # one field of a measured body fits its neighbours point by point: it is never cut
        n, path, steps = int(built["across"]), numbers(built, "path"), 1 if built.get("flat") else int(built.get("steps", 4) or 4)
        m, at, part_of = len(path) // n, lambda r, c: path[r * n + c], 1 if steps == 1 else 0.5
        row = [max(off(at(r - 1, c), at(r, c), at(r + 1, c)) for c in range(n)) for r in range(1, m - 1)]
        col = [max(off(at(r, c - 1), at(r, c), at(r, c + 1)) for r in range(m)) for c in range(1, n - 1)]
        cut = lambda away, across: lambda p: {**p, "across": across, **{key: [q for k, q in enumerate(p[key]) if not away(k)] for key in ("path", "points") if key in p}}
        if steps > 1:
            yield max(row + col + [0]) / 4 * (1 / (steps - 1) ** 2 - 1 / steps ** 2), with_(steps=steps - 1)
        if m > 3:
            r = min(range(m - 2), key=row.__getitem__) + 1
            yield row[r - 1] * part_of, cut(lambda k, r=r: k // n == r, n)
        if n > 3 and not built.get("flat"):
            c = min(range(n - 2), key=col.__getitem__) + 1
            yield col[c - 1] * part_of, cut(lambda k, c=c: k % n == c, n - 1)
    if shape == "prism":  # an outline, and the holes in it
        for name, line in [(None, built["points"])] + list(enumerate(built.get("holes", []))):
            q = [p[:2] for p in line]
            for k in range(len(q) if len(q) > 5 else 0):
                if not any(len(line[a]) > 3 and line[a][3] for a in (k, k - 1)):
                    yield off(q[k - 1], q[k], q[(k + 1) % len(q)]), without("points", k) if name is None else lambda p, k=k, name=name: {**p, "holes": [[v for a, v in enumerate(h) if a != k] if b == name else h for b, h in enumerate(p["holes"])]}
    if shape == "puff" and level == 0:
        least = min(built["size"]) / 2
        ease = min(built["round"] if built.get("round", 0) > 0 else least * 0.6, least * 0.98)
        if ease > PLUMP:  # a cushion eased by no more than this needs half the sides at its corners
            yield 0.3 * (ease - PLUMP), lambda p: {**p, "round": PLUMP if "part" in p or not p.get("round") else f"min({p['round']}, {PLUMP})"}
        if built.get("seam", 0) > 0:
            yield 1.5 * built["seam"], lambda p: {a: b for a, b in p.items() if a != "seam"}
    if shape in ("box", "prism", "cyl") and level == 0 and built.get("round"):
        yield built["round"] * 0.35, lambda p: {a: 0.0 if a == "round" and isinstance(b, float) and "part" in p else b for a, b in p.items() if a != "round" or "part" in p}
    if level > 0:  # seen from afar it may stay away altogether
        low, high = R.bounds([built])
        yield sorted(b - a for a, b in zip(low, high))[1] / 2 * 0.6, None


def built(recipe, chosen):
    return R.build(recipe, chosen, 7, {"len": 3.0, "turn": 90.0} if recipe["place"] == "run" else {})


def looks(recipe):
    """As it comes, then every choice alone."""
    return [(title, chosen) for title, chosen in C.sets(recipe) if not chosen or len(chosen) == 1 and not title.endswith((" min", " max"))]


def lighten(recipe, within=0.99, say=True):
    """Goes on until the recipe, as it comes and in each of its choices, stands within the room; tells the greatest error it made at each level."""
    most, worst = C.limits(recipe["group"], recipe["id"]), [0, 0, 0]
    for title, chosen in looks(recipe):
        for level in (0, 1, 2):
            lighter(recipe, chosen, level, most[level] * within * (1 if title == "as it comes" else C.RULES["grown"]), worst)
    recipe["parts"] = [r for r in recipe["parts"] if r.get("levels", [0, 2])[0] <= r.get("levels", [0, 2])[1]]
    if say:
        print(recipe["id"], "lightened, off by at most", ", ".join(f"{1000 * w:.1f} mm" for w in worst))
    return recipe


def lighter(recipe, chosen, level, most, worst):
    raws, made, now, ways = recipe["parts"], {}, {}, {}
    for raw in raws:
        raw["levels"] = list(raw.get("levels", [0, 2]))
    for p in built(recipe, chosen):
        made.setdefault(p["part"], []).append(p)

    def weigh(k):
        now[k] = sum(R.triangles(p, level) for p in made.get(k, [])) if raws[k]["levels"][0] <= level <= raws[k]["levels"][1] else 0
        ways[k] = []

    def find(k):
        if any(l["id"] == "v" for l in raws[k].get("let", [])):  # a body measured by tools/sculpt.py has its own nets for each level, and pictures that fit them
            return
        for error, change in choices(made[k][0], level) if now[k] else []:
            saved = now[k] - (sum(R.triangles(change(p), level) for p in made[k]) if change else 0)
            if saved > 0:
                ways[k].append(((error + 2e-5) ** 1.7 / saved, error, change))

    [weigh(k) for k in range(len(raws))]
    if sum(now.values()) <= most:
        return
    [find(k) for k in range(len(raws))]
    while sum(now.values()) > most:
        found = [(min(w, key=lambda q: q[0]), k) for k, w in ways.items() if w]
        if not found:
            break
        (_, error, change), k = min(found, key=lambda q: q[0][0])
        worst[level] = max(worst[level], error)
        low, high = raws[k]["levels"]
        if change is None:
            raws[k]["levels"] = [low, level - 1] if low < level else [level + 1, high]  # empty when it stood at this level alone
        else:
            new, copies = change(raws[k]), [change(p) for p in made[k]]
            if low < level:  # the nearer ones keep the finer body
                raws[k]["levels"] = [low, level - 1]
                raws.append({**new, "levels": [level, high]})
                made[len(raws) - 1] = copies
                weigh(len(raws) - 1)
                find(len(raws) - 1)
            elif high > level and level == 0:
                raws.append({**raws[k], "levels": [1, high]})
                made[len(raws) - 1], now[len(raws) - 1], ways[len(raws) - 1] = made[k], 0, []
                raws[k], made[k] = {**new, "levels": [0, 0]}, copies
            else:
                raws[k], made[k] = {**new, "levels": [low, high]}, copies
        weigh(k)
        find(k)


def too_heavy(recipe):
    most = C.limits(recipe["group"], recipe["id"])
    for title, chosen in looks(recipe):
        try:
            parts = built(recipe, chosen)
        except R.RecipeError:
            return False  # the checker tells why
        if any(sum(R.triangles(p, level) for p in parts if p["levels"][0] <= level <= p["levels"][1]) > most[level] * (1 if title == "as it comes" else C.RULES["grown"]) for level in (0, 1, 2)):
            return True
    return False
