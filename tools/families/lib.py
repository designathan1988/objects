"""What the families of objects share: short names for parameters and parts, and the pieces that many recipes repeat (wall layers, corners,
door leaves). A family writes plain recipes; the recipe is what the studio and the game read.
A recipe edited by hand is safe: `save` leaves it alone and says so (its `hand` field, or a content that is not what the family last wrote)."""
import csv, hashlib, json, os, re, sys
try:
    import fcntl
except ImportError:  # Windows has none: there, write one family at a time
    fcntl = None

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [ROOT, os.path.join(ROOT, "tools")]
from tidy import dump

LIST = {r["id"]: r for r in csv.DictReader(open(os.path.join(ROOT, "reference", "objects.csv"), encoding="utf-8-sig"), delimiter=";")}
WRITTEN = os.path.join(HERE, "written.json")
NEAR, MID, ALL, FAR, FROM_MID = [0, 0], [0, 1], [0, 2], [2, 2], [1, 2]

# ------------------------------------------------------------------ parameters
two = lambda pt, en: dict(pt=pt, en=en)


def number(id, pt, en, kind, unit, default, low, high, step, axis=None, still=None, at=None, when=None, **more):
    p = dict(id=id, name=two(pt, en), type=kind, unit=unit, min=low, max=high, step=step, default=default)
    if axis:
        p["handle"] = dict(axis=axis, still=still or {"y": "floor"}.get(axis, "middle"), **({"at": at} if at else {}), **more)
    if when:
        p["when"] = when
    return p


def length(id, pt, en, default, low, high, axis=None, still=None, step=None, **more):
    return number(id, pt, en, "length", "m", default, low, high, step or (0.001 if axis else 0.005 if high <= 0.6 else 0.01), axis, still, **more)


count = lambda id, pt, en, default, low, high, when=None: number(id, pt, en, "count", "count", default, low, high, 1, when=when)
ratio = lambda id, pt, en, default, low=0, high=1, when=None: number(id, pt, en, "ratio", "ratio", default, low, high, 0.05, when=when)
angle = lambda id, pt, en, default, low, high, when=None, step=1: number(id, pt, en, "angle", "deg", default, low, high, step, when=when)


def choice(id, pt, en, default, *options, when=None):
    p = dict(id=id, name=two(pt, en), type="choice", default=default, options=[dict(id=a, name=two(b, c)) for a, b, c in options])
    return {**p, "when": when} if when else p


def switch(id, pt, en, default, when=None):
    p = dict(id=id, name=two(pt, en), type="switch", default=default)
    return {**p, "when": when} if when else p


def stuff(id, pt, en, default, kinds, when=None):
    p = dict(id=id, name=two(pt, en), type="material", kinds=kinds.split(), default=default)
    return {**p, "when": when} if when else p


def only(cond, p):
    """The parameter, shown in the panel only while it does something."""
    return {**p, "when": f"({p['when']}) && ({cond})" if "when" in p else cond}


wall = lambda default=0.15: {**length("wall", "Espessura da parede", "Wall thickness", default, 0.09, 0.5, step=0.01), "from": "host"}
def lets(**k):
    """Names worked out in this order; one that needs another comes after it, whatever order they were written in."""
    asks = {a: {q for q in re.findall(r"[A-Za-z_]\w*", str(b)) if q in k and q != a} for a, b in k.items()}
    out, left = [], list(k)
    while left:
        a = next((a for a in left if not asks[a] & set(left)), left[0])
        left.remove(a)
        out.append(a)
    return [dict(id=a, **{"is": k[a]}) for a in out]

UNITS = {"l": "L", "l/min": "L/min", "m²": "m2", "m³": "m3", "percent": "%"}  # one way to write each
fact = lambda id, pt, en, is_, unit="count", **k: dict([("id", id), ("name", two(pt, en)), ("is", str(is_)), ("unit", UNITS.get(unit, unit))], **k)
anchor = lambda id, kind, at, face=0, **k: dict(id=id, kind=kind, at=at, face=face, **k)

# ------------------------------------------------------------------ parts


def part(shape, material, levels, at=(0, 0, 0), **k):
    k = {a: b for a, b in k.items() if b is not None}
    for a in ("hide",):
        if isinstance(k.get(a), str):
            k[a] = k[a].split()
    if isinstance(k.get("let"), dict):
        k["let"] = lets(**k["let"])
    return dict(shape=shape, **{a: k.pop(a) for a in ("let", "size", "points", "path") if a in k}, at=list(at), **k, material=material, levels=levels)


def box(w, h, d, at, material, levels=MID, **k):
    return part("box", material, levels, at, size=[w, h, d], **k)


def cyl(r, h, at, material, levels=MID, top=None, **k):
    return part("cyl", material, levels, at, size=[r, h, r if top is None else top], **k)


ball = lambda r, at, material, levels=NEAR, **k: part("ball", material, levels, at, size=[r], **k)
puff = lambda w, h, d, at, material, levels=MID, **k: part("puff", material, levels, at, size=[w, h, d], **k)
prism = lambda deep, points, at, material, levels=MID, **k: part("prism", material, levels, at, size=[deep], points=points, **k)
rod = lambda r, long, at, material, levels=MID, way="x", **k: cyl(r, long, [at[0], f"({at[1]}) - ({long}) / 2", at[2]], material, levels, turn=k.pop("turn", [0, 0, 90] if way == "x" else [90, 0, 0]), **k)  # a cylinder that lies along x or z; `at` is its middle: what is turned turns about its own middle
lathe = lambda points, at, material, levels=MID, **k: part("lathe", material, levels, at, points=points, **k)
tube = lambda r, path, at, material, levels=MID, **k: part("tube", material, levels, at, radius=r, path=path, **k)
sheet = lambda thick, points, at, material, levels=MID, **k: part("sheet", material, levels, at, size=[thick], points=points, flat=True if "sag" not in k else None, **k)
skin = lambda path, rings, at, material, levels=MID, **k: part("skin", material, levels, at, path=path, points=rings, **k)  # a body through rings: limbs, leaves, cloth (docs/HOW_TO_ADD.md, section 4)
shell = lambda across, path, thick, at, material, levels=MID, **k: part("shell", material, levels, at, size=[thick], across=across, path=path, **k)  # a curved surface through a net of points, row after row (docs/HOW_TO_ADD.md, section 4)
bar = lambda r, path, at, material, levels=MID, **k: tube(r, path, at, material, levels, section="square", **k)


def card_(picture, m, w, h, count, let, at, turn, levels=NEAR, more=None, plain=False, **k):
    """Leaves: a picture, `count` times, each one leaning its own way. A picture that has a body of its own (plant_bodies.py) stands there as one, unless it is asked for `plain`."""
    if not plain:
        import plant_bodies
        if picture in plant_bodies.BODY or "as_" in k:
            return plant_bodies.body(picture, m, w, h, count, let, at, turn, levels, more=more, **{"thin": (0.55, 0.45, 0.45), **k})
    k.pop("thin", None)
    return part("card", m, levels, at, size=[w, h], let={**(more or {}), **let} or None, count=count, turn=turn, picture=picture, **k)


def profile(points, long, at, material, levels=MID, **k):
    """An outline (z forward, y up), anticlockwise, drawn out along x."""
    return prism(long, points, at, material, levels, turn=[0, -90, 0], **k)


def upright(points, h, at, material, levels=MID, **k):
    """An outline seen from above (x, -z), anticlockwise, raised by h."""
    return prism(h, points, [at[0], f"{at[1]} + ({h}) / 2" if at[1] else f"({h}) / 2", at[2]], material, levels, turn=[-90, 0, 0], **k)


def corner(front, back, y, h, material, back_material=None, levels=ALL, **k):
    """What two straights leave open outside their corner: `front` and `back` are how far each face stands from the path."""
    out, a = [], "min(abs(turn), 150)"
    if front:
        out.append(upright([[0, 0], [0, f"-({front})"], [f"({front}) * tan({a} / 2)", f"-({front})"], [f"({front}) * sin({a})", f"-({front}) * cos({a})"]], h, [0, y, 0], material, levels, when="turn > 0.5", joined=True, **k))
    if back:
        out.append(upright([[0, 0], [f"({back}) * sin({a})", f"({back}) * cos({a})"], [f"({back}) * tan({a} / 2)", back], [0, back]], h, [0, y, 0], back_material or material, levels, when="turn < -0.5", joined=True, **k))
    return out


def mitre(points, y, material, levels=ALL, **k):
    """The same moulding turned round a corner, inner or outer. `points`: (z, y), as in `profile`."""
    return part("tube", material, levels, [0, y, 0], points=points, path=[[-0.002, 0, 0], [0, 0, 0], ["0.002 * cos(turn)", 0, "-0.002 * sin(turn)"]], when="abs(turn) > 0.5", **k)


# ------------------------------------------------------------------ a recipe


def flat_list(parts):
    return [p for q in parts for p in (flat_list(q) if isinstance(q, list) else [q])]


def recipe(id, en, source, box_, params, parts, let=None, pt=None, place=None, **more):
    row = LIST[id]
    r = dict(id=id, name=two(pt or row["name_pt"].replace("’", "'"), en), group=row["group"], place=place or row["place"], source=source, box=box_)
    order = ("cut", "clear", "below", "against", "beside", "arrive", "mount", "rest", "recess", "fixed", "over", "loose", "plain")
    r.update({k: more[k] for k in order if k in more})
    r["params"] = params
    if let:
        r["let"] = lets(**let) if isinstance(let, dict) else let
    r["parts"] = flat_list(parts)
    r.update({k: (flat_list(v) if k in ("corner", "end") else v) for k, v in more.items() if k not in order})
    return r


def whole(path, text):
    """Writes a file so that whoever reads it meanwhile finds the old one or the new one, never half."""
    with open(path + ".new", "w", encoding="utf8") as f:
        f.write(text)
    os.replace(path + ".new", path)


def rounded_rings(r):
    """A ring drawn as a tube through eight or twelve points shows its corners from near: there it gets the points of the circle between them, two or four times as many. Only a closed path of eight sides and more whose turns are all alike is one, and no wider than a metre: a frame may be meant to have eight sides."""
    import math
    sys.path.insert(0, ROOT) if ROOT not in sys.path else None
    import recipe as R
    rings = [(k, p) for k, p in enumerate(r["parts"]) if p.get("shape") == "tube" and "bend" not in p and p.get("levels", [0])[0] == 0 and 9 <= len(p.get("path") or []) <= 13 and all(len(q) == 3 for q in p["path"])]
    if not rings:
        return
    room = {"len": 3, "turn": 0} if r["place"] == "run" else {}
    span = lambda q, w: q[w] if w in q and not isinstance(q[w], str) else q["default"]
    looks = []
    for w in ("default", "max", "min"):
        try:
            looks.append(R.build(r, {q["id"]: span(q, w) for q in r["params"]}, 7, room))
        except Exception:
            pass
    for k, p in rings:
        paths = [q["path"] for look in looks for q in look if q["part"] == k and q["shape"] == "tube"]
        n = len(p["path"]) - 1
        def regular(q):
            v = [[b - a for a, b in zip(q[j], q[j + 1])] for j in range(n)]
            long_ = [math.hypot(*x) for x in v]
            if math.dist(q[0], q[-1]) > 1e-5 or min(long_) < 1e-6:
                return False
            return all(abs(math.degrees(math.acos(max(-1, min(1, sum(x * y for x, y in zip(v[j], v[(j + 1) % n])) / long_[j] / long_[(j + 1) % n])))) - 360 / n) < 1.5 for j in range(n)) and max(long_) < 1.02 * min(long_) and 0.2 < sum(long_) < 3.2
        if not paths or n % 2 or not all(regular(q) for q in paths):
            continue
        still = lambda axis, j=n // 2: all(abs(q[0][axis] + q[j][axis]) < 1e-6 for q in paths)  # its middle lies at nought there
        path = p["path"]
        while n < 16:
            far, near = 0.5 / math.cos(math.pi / n), 0.5 - 0.5 / math.cos(math.pi / n)
            def between(a, b, axis):
                heart = (path[0][axis], path[n // 2][axis])
                if all(not isinstance(x, str) for x in (a, b, *heart)):
                    return round((a + b) * far + sum(heart) * near, 5)
                if a == b == heart[0] == heart[1]:
                    return a
                return f"(({a}) + ({b})) * {far:.5f}" + ("" if still(axis) else f" + (({heart[0]}) + ({heart[1]})) * {near:.5f}")
            path = [q for j in range(n) for q in (path[j], [between(path[j][c], path[j + 1][c], c) for c in range(3)])] + [path[-1]]
            n *= 2
        low, high = p["levels"] if "levels" in p else (0, 2)
        near = {**p, "path": path, "levels": [0, 0]}
        if not isinstance(near.get("radius", 0), str) and not isinstance(near.get("thick", 0), str) and "points" not in near:  # fewer corners across, twice the points round it: no more triangles than before
            kind, half = near.get("section", "round"), near.get("radius", 0.01)
            if kind in ("square", "flat"):
                other = near.get("thick", half) / 2 if kind == "flat" else half
                near["points"] = [[-half, -other], [half, -other], [half, other], [-half, other]]
            elif half < 0.012:
                near["points"] = [[round(half * math.cos(math.radians(60 * a)), 5), round(half * math.sin(math.radians(60 * a)), 5)] for a in range(6)]
            if "points" in near:
                near = {a: b for a, b in near.items() if a not in ("section", "radius", "thick")}
        if high > 0:
            r["parts"].append(near)
            p["levels"] = [1, high]
        else:
            r["parts"][k] = near


def save(*recipes):
    from lighten import lighten, too_heavy
    lock = open(os.path.join(HERE, ".lock"), "w")
    if fcntl:
        fcntl.flock(lock, fcntl.LOCK_EX)  # families may be written side by side
    known = json.load(open(WRITTEN)) if os.path.exists(WRITTEN) else {}
    mark = lambda t: hashlib.sha1(t.encode()).hexdigest()[:16]
    done, kept = 0, []
    for r in recipes:
        rounded_rings(r)
        if not os.environ.get("AS_DRAWN") and too_heavy(r):
            lighten(r)
        folder = os.path.join(ROOT, "objects", "objects", r["group"].split(".")[0])
        os.makedirs(folder, exist_ok=True)
        path, text = os.path.join(folder, r["id"] + ".json"), dump(r)
        if os.path.exists(path):
            now = open(path, encoding="utf8").read()
            if now != text and known.get(r["id"]) != mark(now):
                kept.append(r["id"])
                continue
        whole(path, text)
        known[r["id"]] = mark(text)
        done += 1
    whole(WRITTEN, json.dumps(known, indent=0, sort_keys=True))
    print(f"{done} recipes written" + (f"; edited by hand and left alone: {', '.join(kept)}" if kept else ""))
