"""The reference interpreter of an object's recipe (PROMPT.md, section 5): what the studio (JavaScript), the Godot add-on (GDScript) and
the game (C++) must all compute, to the last decimal that matters. No library, no eval.

    recipe = json.load(open("objects/interior/bookshelf.json"))
    parts = build(recipe, {"w": 2.4, "h": 2.0}, seed=7)      # a list of parts with plain numbers, ready to be drawn
"""
import functools
import math
import re

SHAPES = {"box": 3, "cyl": 3, "ball": 1, "puff": 3, "prism": 1, "lathe": 0, "tube": 0, "sheet": 1, "card": 2, "skin": 0, "shell": 1}
TODAY = ("box", "cyl", "ball", "puff")  # what the game draws already
TOKEN = re.compile(r"\s*(?:(\d+\.?\d*(?:[eE][-+]?\d+)?|\.\d+)|([A-Za-z_]\w*)|(<=|>=|==|!=|&&|\|\||[-+*/%()<>!?:,]))")
MOST_COPIES = 512


class RecipeError(Exception):
    pass


def hashed(seed, k):
    """0 <= x < 1, the same in every language: 32-bit whole numbers alone (Math.imul in JavaScript)."""
    h = (int(seed) * 73856093 ^ int(k) * 19349663) & 0xFFFFFFFF
    h ^= h >> 16
    h = h * 0x7FEB352D & 0xFFFFFFFF
    h ^= h >> 15
    h = h * 0x846CA68B & 0xFFFFFFFF
    h ^= h >> 16
    return h / 4294967296.0


def rounded(x):
    return math.floor(x + 0.5)  # a half goes up, below nought too: never the language's own rounding


FUNCTIONS = {
    "min": min, "max": max, "abs": abs, "floor": math.floor, "ceil": math.ceil, "round": rounded,
    "clamp": lambda x, a, b: max(a, min(b, x)), "lerp": lambda a, b, t: a + (b - a) * t, "step": lambda edge, x: 1.0 if x >= edge else 0.0,
    "sqrt": lambda x: math.sqrt(max(x, 0)), "pow": lambda x, y: math.pow(max(x, 0), y),
    "sin": lambda d: math.sin(math.radians(d)), "cos": lambda d: math.cos(math.radians(d)), "tan": lambda d: math.tan(math.radians(d)),
    "atan2": lambda y, x: math.degrees(math.atan2(y, x)),
}


def value(text, names, seed=0):
    """The number a formula says. Numbers pass as they are; comparisons give 1 or 0; angles are degrees; rand(k) is the object's own chance."""
    if not isinstance(text, str):
        if isinstance(text, bool) or not isinstance(text, (int, float)):
            raise RecipeError(f"not a formula: {text!r}")
        return float(text)
    out = read(text)(names, seed)
    if not math.isfinite(out):
        raise RecipeError(f"{text!r}: no number")
    return out


@functools.lru_cache(maxsize=65536)
def read(text):
    """A formula read once, as a function of the names and the seed. Both sides of a "? :" are always worked out."""
    tokens, at = [], 0
    while at < len(text.rstrip()):
        m = TOKEN.match(text, at)
        if not m:
            raise RecipeError(f"cannot read {text!r} at {text[at:]!r}")
        tokens.append(m.group(1) or m.group(2) or m.group(3))
        at = m.end()
    tokens.append("")
    place = [0]

    def peek():
        return tokens[place[0]]

    def take(wanted=None):
        t = tokens[place[0]]
        if wanted is not None and t != wanted:
            raise RecipeError(f"{text!r}: wanted {wanted!r}, found {t!r}")
        place[0] += 1
        return t

    def choice():
        test = either()
        if peek() != "?":
            return test
        take()
        yes = choice()
        take(":")
        no = choice()

        def chosen(names, seed):
            t, a, b = test(names, seed), yes(names, seed), no(names, seed)
            return a if t else b
        return chosen

    def pair(f, left, right):
        return lambda names, seed: f(left(names, seed), right(names, seed))

    def chain(below, signs):
        def level():
            left = below()
            while peek() in signs:
                sign, right = take(), below()
                left = pair(signs[sign], left, right)
            return left
        return level

    def one():
        t = take()
        if t == "-":
            inner = one()
            return lambda names, seed: -inner(names, seed)
        if t == "!":
            inner = one()
            return lambda names, seed: 0.0 if inner(names, seed) else 1.0
        if t == "(":
            inside = choice()
            take(")")
            return inside
        if t and (t[0].isdigit() or t[0] == "."):
            number = float(t)
            return lambda names, seed: number
        if peek() == "(":
            take()
            given = [] if peek() == ")" else [choice()]
            while peek() == ",":
                take()
                given.append(choice())
            take(")")
            if t == "rand":
                return lambda names, seed: hashed(seed, given[0](names, seed))
            if t not in FUNCTIONS:
                raise RecipeError(f"{text!r}: no function {t}")
            function = FUNCTIONS[t]

            def call(names, seed):
                try:
                    return float(function(*[g(names, seed) for g in given]))
                except TypeError:
                    raise RecipeError(f"{text!r}: {t} takes other values") from None
            return call
        if t == "pi":
            return lambda names, seed: math.pi

        def named_value(names, seed):
            if t not in names:
                raise RecipeError(f"{text!r}: nothing is called {t!r}")
            return float(names[t])
        return named_value

    def share(a, b):
        if b == 0:
            raise RecipeError(f"{text!r}: divides by nought")
        return a / b

    truth = lambda f: lambda a, b: 1.0 if f(a, b) else 0.0
    product = chain(one, {"*": lambda a, b: a * b, "/": share, "%": lambda a, b: a - b * math.floor(share(a, b))})
    total = chain(product, {"+": lambda a, b: a + b, "-": lambda a, b: a - b})
    order = chain(total, {"<": truth(lambda a, b: a < b), ">": truth(lambda a, b: a > b), "<=": truth(lambda a, b: a <= b), ">=": truth(lambda a, b: a >= b)})
    same = chain(order, {"==": truth(lambda a, b: a == b), "!=": truth(lambda a, b: a != b)})
    both = chain(same, {"&&": truth(lambda a, b: a and b)})
    either = chain(both, {"||": truth(lambda a, b: a or b)})
    out = choice()
    take("")
    return out


def settle(recipe, chosen=None):
    """Every parameter's value: the chosen one held to its limits and its step, else its own. A choice is its place in the list, a switch
    0 or 1; a material keeps its name."""
    chosen, names, materials = chosen or {}, {}, {}
    for p in recipe["params"]:
        v = chosen.get(p["id"], p["default"])
        if p["type"] == "material":
            materials[p["id"]] = v
        elif p["type"] == "choice":
            options = [o["id"] for o in p["options"]]
            if v not in options:
                raise RecipeError(f"{p['id']}: no option {v!r}")
            names[p["id"]] = float(options.index(v))
        elif p["type"] == "switch":
            names[p["id"]] = 1.0 if v else 0.0
        else:
            low, high, step = (value(p[k], names) for k in ("min", "max", "step"))
            v = max(low, min(high, float(v)))
            names[p["id"]] = max(low, min(high, low + rounded((v - low) / step) * step)) if step > 0 else v
    return names, materials


def build(recipe, chosen=None, seed=0, extra=None, which="parts", today=False):
    """The parts with their numbers. `extra`: what the place gives: `len`, a run's length between two corners, and `turn`, a corner's
    degrees. `which`: "parts", or a run's "corner" or "end". `today`: as the game draws it now, before it knows the new shapes."""
    names, materials = settle(recipe, chosen)
    names.update(extra or {})
    for l in recipe.get("let", []):
        names[l["id"]] = value(l["is"], names, seed)
    out = []
    for n, p in enumerate(recipe.get(which, [])):
        if p.get("today") == ("skip" if today else "only"):
            continue
        if p["shape"] not in SHAPES:
            raise RecipeError(f"part {n}: no shape {p['shape']!r}")
        count = rounded(value(p.get("count", 1), {**names, "i": 0}, seed))
        if count > MOST_COPIES:
            raise RecipeError(f"part {n}: {count} copies ({MOST_COPIES} at most)")
        for i in range(max(count, 0)):
            here = {**names, "i": float(i), "n": float(count)}
            f = lambda v: value(v, here, seed)
            for l in p.get("let", []):  # the part's own names, worked out for each copy
                here[l["id"]] = f(l["is"])
            if not f(p.get("when", 1)):
                continue
            material = p["material"]
            if isinstance(material, list):  # one of several, chosen for each copy: books, goods, stones
                material = material[int(math.floor(f(p.get("pick", "i")))) % len(material)]
            material = materials.get(material, material)
            made = dict(part=n, copy=i, shape=p["shape"], size=[f(v) for v in p.get("size", [])], at=[f(v) for v in p.get("at", [0, 0, 0])], turn=[f(v) for v in p.get("turn", [0, 0, 0])], round=f(p.get("round", 0)), material=material, levels=[int(v) for v in p.get("levels", [0, 0])])
            for k in ("points", "path"):
                if k in p:
                    made[k] = [[f(v) for v in point] for point in p[k]]
            for k in ("radius", "bend", "sag", "thick", "sweep", "taper", "bow", "crown", "seam", "oval", "folds", "square", "cup", "steps", "around", "twist", "across"):
                if k in p:
                    made[k] = f(p[k])
            for k in ("moves", "today", "picture", "section", "grain", "hide", "joined", "fit", "flat"):
                if k in p:
                    made[k] = p[k]
            if "moves" in p:
                made["of"] = count  # copy i belongs to the moving thing floor(i * each / of)
            if "holes" in p:
                made["holes"] = [[[f(v) for v in point] for point in hole] for hole in p["holes"]]
            if "label" in p:  # a picture's worth of colour laid on a box's front: a title, a price, a brand
                l = p["label"]
                own = l["material"][int(math.floor(f(l.get("pick", "i")))) % len(l["material"])] if isinstance(l["material"], list) else l["material"]
                made["label"] = dict(material=materials.get(own, own), at=[f(v) for v in l["at"]])
            if "faces" in p:
                made["faces"] = {side: materials.get(m, m) for side, m in p["faces"].items()}
            out.append(made)
    return out


def named(recipe, chosen=None, seed=0, extra=None):
    """Every name a formula of the recipe may use, with its number."""
    names, _ = settle(recipe, chosen)
    names.update(extra or {})
    for l in recipe.get("let", []):
        names[l["id"]] = value(l["is"], names, seed)
    return names


def details(recipe, chosen=None, seed=0, extra=None):
    """All that is not a part: the box, what moves, lights, points of use, the opening cut, the free space and the facts told to the player.
    What repeats is written out one by one, so nobody works out `each` or `count` again."""
    names = named(recipe, chosen, seed, extra)
    f = lambda v, here=names: value(v, here, seed)
    many = lambda things, count: [(t, {**names, "i": float(i), "n": float(n)}) for t in things for n in [rounded(f(t.get(count, 1), {**names, "i": 0}))] for i in range(max(n, 0))]
    row = lambda v, here: [f(x, here) for x in v]
    out = dict(box=[f(v) for v in recipe["box"]], below=f(recipe.get("below", 0)), clear={k: f(v) for k, v in recipe.get("clear", {}).items()})
    if "cut" in recipe:
        out["cut"] = {k: f(v) for k, v in recipe["cut"].items()}
    out["moving"] = [dict(id=m["id"], index=int(h["i"]), of=int(h["n"]), kind=m["kind"], axis=row(m["axis"], h), at=row(m.get("at", [0, 0, 0]), h), open=f(m["open"], h), seconds=f(m["seconds"], h), **{k: f(m[k], h) for k in ("start", "span", "width", "hold", "brake", "slow", "drag", "wet", "pool") if k in m}, **{k: m[k] for k in ("loop", "sway", "fall", "apart", "level", "on", "with") if k in m}, **({"path": [row(q, h) for q in m["path"]]} if "path" in m else {})) for m, h in many(recipe.get("moving", []), "each") if f(m.get("when", 1), h)]
    each = {m["id"]: m["of"] for m in out["moving"]}  # a lamp that rides on a moving thing is told which one, as a part's copy is
    out["lights"] = [dict(at=row(l["at"], h), lumens=f(l["lumens"], h), kelvin=f(l["kelvin"], h), cone=f(l.get("cone", 360), h), turn=row(l.get("turn", [0, 0, 0]), h), **(dict(moves=l["moves"], which=int(h["i"] * each.get(l["moves"], 1) // h["n"])) if "moves" in l else {})) for l, h in many(recipe.get("lights", []), "count") if f(l.get("when", 1), h)]
    out["anchors"] = [dict(id=a["id"], kind=a["kind"], at=row(a["at"], h), face=f(a.get("face", 0), h)) for a, h in many(recipe.get("anchors", []), "count") if f(a.get("when", 1), h)]
    out["facts"] = [dict(id=x["id"], value=f(x["is"]), unit=x.get("unit", "")) for x in recipe.get("facts", []) if f(x.get("when", 1))]
    return out


def turned(v, turn):
    """`v` turned about X, then Y, then Z, in degrees."""
    x, y, z = v
    for axis, d in enumerate(turn):
        c, s = math.cos(math.radians(d)), math.sin(math.radians(d))
        if axis == 0:
            y, z = y * c - z * s, y * s + z * c
        elif axis == 1:
            x, z = x * c + z * s, -x * s + z * c
        else:
            x, y = x * c - y * s, x * s + y * c
    return x, y, z


def sides(r, level=0):
    """How many flat faces a round of radius `r` is drawn with: its edge strays less than half a millimetre near."""
    n = max(8, min(48, math.ceil(111 * math.sqrt(max(r, 0)))))
    return (n, max(6, n >> 1), max(4, n >> 2))[level]


def flat(points, level=0, closed=True):
    """An outline's points [x, y, round, bow] as plain points. `round` eases a corner by an arc of that radius (held to what its two
    edges have room for); `bow` swells the edge to the next point by that many metres, outwards where the outline runs anticlockwise.
    A corner beside a bowed edge is never rounded."""
    p = [tuple(q) + (0.0,) * (4 - len(q)) for q in points]
    n, out = len(p), []
    for i, (x, y, r, bow) in enumerate(p):
        before, after = p[i - 1], p[(i + 1) % n]
        inside = closed or 0 < i < n - 1
        placed = False
        if r > 0 and inside and before[3] == 0 and bow == 0:
            ax, ay, bx, by = before[0] - x, before[1] - y, after[0] - x, after[1] - y
            la, lb = math.hypot(ax, ay), math.hypot(bx, by)
            if la > 1e-9 and lb > 1e-9:
                ax, ay, bx, by = ax / la, ay / la, bx / lb, by / lb
                between = math.acos(max(-1.0, min(1.0, ax * bx + ay * by)))
                if 1e-3 < between < math.pi - 1e-3:
                    half = math.tan(between / 2)
                    ra, rb = before[2] if closed or i > 1 else 0.0, after[2] if closed or i < n - 2 else 0.0
                    reach = min(r / half, la * r / (r + ra), lb * r / (r + rb))
                    ease, turn = reach * half, math.pi - between
                    mx, my = ax + bx, ay + by
                    lm = math.hypot(mx, my)
                    far = ease / math.sin(between / 2)
                    cx, cy = x + mx / lm * far, y + my / lm * far
                    sx, sy = x + ax * reach - cx, y + ay * reach - cy
                    way = 1.0 if ay * bx - ax * by > 0 else -1.0
                    steps = max(1, math.ceil(sides(ease, level) * turn / (2 * math.pi) - 1e-9))
                    for j in range(steps + 1):
                        c, s = math.cos(turn * j / steps), way * math.sin(turn * j / steps)
                        out.append((cx + sx * c - sy * s, cy + sx * s + sy * c))
                    placed = True
        if not placed:
            out.append((x, y))
        if bow != 0 and (closed or i < n - 1):
            dx, dy = after[0] - x, after[1] - y
            half = math.hypot(dx, dy) / 2
            if half > 1e-9:
                b = abs(bow)
                way = 1.0 if bow > 0 else -1.0
                radius, turn = (half * half + b * b) / (2 * b), 4 * math.atan(b / half)
                nx, ny = way * dy / (2 * half), -way * dx / (2 * half)
                cx, cy = x + dx / 2 + nx * (b - radius), y + dy / 2 + ny * (b - radius)
                steps = max(2, math.ceil(sides(radius, level) * turn / (2 * math.pi) - 1e-9))
                for j in range(1, steps):
                    c, s = math.cos(turn * j / steps), way * math.sin(turn * j / steps)
                    out.append((cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c))
    kept = [q for k, q in enumerate(out) if (k == 0 and not closed) or math.hypot(q[0] - out[k - 1][0], q[1] - out[k - 1][1]) > 1e-7]
    return kept


def area(points):
    """Twice an outline's area: above nought where it runs anticlockwise."""
    return sum(points[k - 1][0] * points[k][1] - points[k][0] * points[k - 1][1] for k in range(len(points)))


def bent(path, bend, level=0):
    """A tube's path with its corners bent by the radius `bend`. A path that ends where it begins is a ring."""
    ring = len(path) > 3 and all(abs(a - b) < 1e-9 for a, b in zip(path[0], path[-1]))
    p = path[:-1] if ring else path
    n, out = len(p), []
    for i, q in enumerate(p):
        if bend <= 0 or not (ring or 0 < i < n - 1):
            out.append(tuple(q))
            continue
        a, b = [u - v for u, v in zip(p[i - 1], q)], [u - v for u, v in zip(p[(i + 1) % n], q)]
        la, lb = math.sqrt(sum(v * v for v in a)), math.sqrt(sum(v * v for v in b))
        between = math.acos(max(-1.0, min(1.0, sum(u * v for u, v in zip(a, b)) / max(la * lb, 1e-12))))
        if not 1e-2 < between < math.pi - 1e-2:
            out.append(tuple(q))
            continue
        a, b = [v / la for v in a], [v / lb for v in b]
        half = math.tan(between / 2)
        reach = min(bend / half, la * (0.5 if ring or i > 1 else 1.0), lb * (0.5 if ring or i < n - 2 else 1.0))
        turn = math.pi - between
        steps = max(1, math.ceil(sides(reach * half, level) * turn / (2 * math.pi) / (1 if level == 0 else 2) - 1e-9))
        middle = [u + v for u, v in zip(a, b)]
        lm = math.sqrt(sum(v * v for v in middle))
        far = reach * half / math.sin(between / 2)
        c = [q[k] + middle[k] / lm * far for k in range(3)]
        s, e = [q[k] + a[k] * reach - c[k] for k in range(3)], [q[k] + b[k] * reach - c[k] for k in range(3)]
        for j in range(steps + 1):
            t = turn * j / steps
            u, v = math.sin(turn - t) / math.sin(turn), math.sin(t) / math.sin(turn)
            out.append(tuple(c[k] + s[k] * u + e[k] * v for k in range(3)))
    return out + [out[0]] if ring else out


def skinned(p, level=0):
    """A skin: a smooth closed body through rings. `path` holds the middle of each ring, `points` what the ring is like there: [half its
    width, how far it stands out in front, how far behind (nought: as in front), how deep its folds go, 0 to 0.95]. In front is +z, or up
    where the body starts along z. Gives (how many sides, rows of [middle, across, front, half width, front, behind, fold, run]).
    `steps`: rows from ring to ring, near (4). `twist`: degrees it turns about its own path from end to end. Lower levels take fewer of the
    same rows, so the body never moves."""
    path, rings = p["path"], p["points"]
    m = len(path)
    if m < 2 or len(rings) != m:
        raise RecipeError(f"part {p['part']}: a skin has a ring in `points` for each point of its path, two at least")
    steps = max(1, min(8, rounded(p.get("steps", 4))))
    v = []
    for q, o in zip(path, rings):
        o = list(o) + [0.0] * (4 - len(o))
        v.append([q[0], q[1], q[2], o[0], o[1], o[2] if o[2] > 0 else o[1], o[3]])
    h = [max(1e-6, math.sqrt(math.sqrt(sum((v[i + 1][k] - v[i][k]) ** 2 for k in range(6))))) for i in range(m - 1)]
    slope = []
    for i in range(m):
        if i in (0, m - 1):
            j = 0 if i == 0 else m - 2
            slope.append([(v[j + 1][k] - v[j][k]) / h[j] for k in range(7)])
        else:
            slope.append([((v[i][k] - v[i - 1][k]) / h[i - 1] * h[i] + (v[i + 1][k] - v[i][k]) / h[i] * h[i - 1]) / (h[i - 1] + h[i]) for k in range(7)])
    way = (0.0, 1.0, 0.0)
    for i in range(m - 1):
        d = [v[i + 1][k] - v[i][k] for k in range(3)]
        l = math.sqrt(sum(x * x for x in d))
        if l > 1e-9:
            way = tuple(x / l for x in d)
            break
    rows, front, run, last = [], None, 0.0, None
    for i in range(m - 1):
        for j in range(steps + (i == m - 2)):
            u = j / steps
            a, b, c, e = 2 * u ** 3 - 3 * u * u + 1, (u ** 3 - 2 * u * u + u) * h[i], 3 * u * u - 2 * u ** 3, (u ** 3 - u * u) * h[i]
            q = [a * v[i][k] + b * slope[i][k] + c * v[i + 1][k] + e * slope[i + 1][k] for k in range(7)]
            a, b, e = 6 * u * u - 6 * u, (3 * u * u - 4 * u + 1) * h[i], (3 * u * u - 2 * u) * h[i]
            d = [a * v[i][k] + b * slope[i][k] - a * v[i + 1][k] + e * slope[i + 1][k] for k in range(3)]
            l = math.sqrt(sum(x * x for x in d))
            if l > 1e-9:
                way = tuple(x / l for x in d)
            if front is None:
                front = (0.0, 1.0, 0.0) if abs(way[2]) > 0.9 else (0.0, 0.0, 1.0)
            on = sum(x * y for x, y in zip(front, way))
            f = [x - y * on for x, y in zip(front, way)]
            l = math.sqrt(sum(x * x for x in f))
            if l > 1e-6:
                front = tuple(x / l for x in f)
            if last:
                run += math.sqrt(sum((x - y) ** 2 for x, y in zip(q[:3], last)))
            last = q[:3]
            across = (way[1] * front[2] - way[2] * front[1], way[2] * front[0] - way[0] * front[2], way[0] * front[1] - way[1] * front[0])
            rows.append([tuple(q[:3]), across, front, max(0.0004, q[3]), max(0.0004, q[4]), max(0.0004, q[5]), max(0.0, min(0.95, q[6])), run, way, i * steps + j])
    twist = math.radians(p.get("twist", 0))
    if twist and run > 0:
        for w in rows:
            c, e = math.cos(twist * w[7] / run), math.sin(twist * w[7] / run)
            w[1], w[2] = tuple(x * c + y * e for x, y in zip(w[1], w[2])), tuple(y * c - x * e for x, y in zip(w[1], w[2]))
    wide, folds = max(max(o[3], o[4], o[5]) for o in v), max(0, rounded(p.get("folds", 0)))
    n = max(4, min(64, rounded(p["around"]))) if "around" in p else max(8, min(32, math.ceil(70 * math.sqrt(max(wide, 0)) - 1e-9)))
    if level == 2:
        n = max(4, n >> 2)
    elif folds:
        each = folds * (4 if level == 0 else 2)
        n = each * max(1, math.ceil((n if level == 0 else n / 2) / each - 1e-9))
    elif level == 1:
        n = max(6, n >> 1)
    stride = (1, (steps + 1) // 2, steps)[level]
    return n, [w for w in rows if w[9] % steps % stride == 0]


def on_skin(p, row, turn):
    """The point of a skin's row at `turn` (radians): 0 across, a quarter in front."""
    c, s = math.cos(turn), math.sin(turn)
    c, s = 0.0 if abs(c) < 1e-9 else c, 0.0 if abs(s) < 1e-9 else s
    square, folds, deep = max(0.0, min(1.0, p.get("square", 0))), max(0, rounded(p.get("folds", 0))), 1.0
    if folds:
        deep = 1 - row[6] * (0.5 - 0.5 * math.cos(folds * turn))
    if square > 0:
        e = 1 - 0.75 * square
        c, s = math.copysign(math.pow(abs(c), e), c), math.copysign(math.pow(abs(s), e), s)
    x = row[3] * c * deep
    z = (row[4] if s >= 0 else row[5]) * s * deep + p.get("cup", 0) * row[3] * c * c
    return tuple(o + a * x + f * z for o, a, f in zip(row[0], row[1], row[2]))


def eased_line(line, steps, closed):
    """A smooth line through points: `steps` stretches from each to the next. It bends as an arc would at its two ends; one that ends where
    it began goes round without a corner."""
    m, h = len(line), [max(1e-6, math.sqrt(math.sqrt(sum((b[k] - a[k]) ** 2 for k in range(3))))) for a, b in zip(line, line[1:])]
    way = [[(b[k] - a[k]) / w for k in range(3)] for a, b, w in zip(line, line[1:], h)]
    slope = [None] * m
    for i in range(m):
        j = i - 1 if i else m - 2  # the stretch before it, and the one after
        l = i if i < m - 1 else 0
        if 0 < i < m - 1 or closed:
            slope[i] = [(way[j][k] * h[l] + way[l][k] * h[j]) / (h[j] + h[l]) for k in range(3)]
    if not closed:
        slope[0] = [2 * a - b for a, b in zip(way[0], slope[1])] if m > 2 else way[0]
        slope[m - 1] = [2 * a - b for a, b in zip(way[m - 2], slope[m - 2])] if m > 2 else way[0]
    out = []
    for i in range(m - 1):
        for j in range(steps):
            u = j / steps
            a, b, c, e = 2 * u ** 3 - 3 * u * u + 1, (u ** 3 - 2 * u * u + u) * h[i], 3 * u * u - 2 * u ** 3, (u ** 3 - u * u) * h[i]
            out.append([a * line[i][k] + b * slope[i][k] + c * line[i + 1][k] + e * slope[i + 1][k] for k in range(3)])
    return out + [list(line[m - 1])]


def shelled(p, level=0):
    """A shell: a smooth surface of a certain thickness through a net of points. `path` holds them row after row, `across` in each row.
    Seen from the front, a row goes from left to right and the next row lies above it; the points lie on the front, the thickness behind.
    A row that ends where it began goes round, and so do rows that end with the first one. `flat`: straight from point to point, with edges.
    `points`, one for each of them: its place in the picture (u, v in metres), which bends with the net; without it the picture is measured.
    Gives (rows, points in a row, round across, round up, points, normals, ways across, ways up), all row after row. Lower levels take fewer
    of the same points."""
    path, n = p["path"], rounded(p.get("across", 0))
    if n < 2 or len(path) < 2 * n or len(path) % n:
        raise RecipeError(f"part {p['part']}: a shell has `across` points in each row, two at least, and two rows at least")
    if "points" in p and len(p["points"]) != len(path):
        raise RecipeError(f"part {p['part']}: a shell that says where it lies in its picture has one of `points` for each point of its path")
    m, steps = len(path) // n, 1 if p.get("flat") else max(1, min(8, rounded(p.get("steps", 4))))
    same = lambda a, b: all(abs(x - y) < 1e-6 for x, y in zip(a, b))
    around, along = all(same(path[r * n], path[r * n + n - 1]) for r in range(m)), all(same(path[c], path[(m - 1) * n + c]) for c in range(n))
    rows = [eased_line(path[r * n:r * n + n], steps, around) for r in range(m)]
    columns = [eased_line([row[c] for row in rows], steps, along) for c in range(len(rows[0]))]
    stride = (1, (steps + 1) >> 1, steps)[level]
    keep = lambda count: [k for k in range(count) if k % steps % stride == 0]
    at = [[columns[c][r] for c in keep(len(columns))] for r in keep(len(columns[0]))]
    R, C = len(at), len(at[0])
    less = lambda a, b: [x - y for x, y in zip(a, b)]
    size = lambda v: math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2])

    def way(get, k, many, closed):  # along a line of points; at its ends as an arc would go on
        if 0 < k < many - 1:
            return less(get(k + 1), get(k - 1))
        if closed:
            return less(get(1), get(many - 2))
        a, b, c = (0, 1, 2) if k == 0 else (many - 1, many - 2, many - 3)
        d = [4 * y - 3 * x - z for x, y, z in zip(get(a), get(b), get(c))] if many > 2 else less(get(b), get(a))
        return d if k == 0 else [-x for x in d]

    P, N, T, S = [], [], [], []
    whole = _cross(less(at[-1][-1], at[0][0]), less(at[-1][0], at[0][-1]))
    for r in range(R):
        for c in range(C):
            t, s = way(lambda k: at[r][k], c, C, around), way(lambda k: at[k][c], r, R, along)
            if size(t) < 1e-9:  # a row drawn together in one point: as the next one goes
                q = r + 1 if r < R - 1 else r - 1
                t = way(lambda k: at[q][k], c, C, around)
            if size(s) < 1e-9:
                q = c + 1 if c < C - 1 else c - 1
                s = way(lambda k: at[k][q], r, R, along)
            v = _cross(t, s)
            if size(v) < 1e-14:
                v = whole if size(whole) > 1e-14 else [0.0, 0.0, 1.0]
            l = size(v)
            P.append(at[r][c]), N.append([x / l for x in v]), T.append(t), S.append(s)
    for rim in ([c for c in range(C)], [(R - 1) * C + c for c in range(C)], [r * C for r in range(R)], [r * C + C - 1 for r in range(R)]):
        if all(size(less(P[k], P[rim[0]])) < 1e-9 for k in rim):  # a rim drawn together in one point looks one way
            v = [sum(N[k][i] for k in rim) for i in range(3)]
            l = size(v)
            for k in rim if l > 1e-9 else ():
                N[k] = [x / l for x in v]
    return R, C, around, along, P, N, T, S


def _cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def corners(p):
    """The points a part reaches, in the object's axes: enough for its box."""
    s, at, kind = p["size"], p["at"], p["shape"]
    if kind in ("box", "puff"):
        middle, local = [at[0], at[1] + s[1] / 2, at[2]], [(x * s[0] / 2, y * s[1] / 2, z * s[2] / 2) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    elif kind == "cyl":
        middle = [at[0], at[1] + s[1] / 2, at[2]]
        local = [(r * math.cos(a * math.pi / 8), y * s[1] / 2, r * math.sin(a * math.pi / 8)) for r, y in ((s[0], -1), (s[2], 1)) for a in range(16)]
    elif kind == "ball":
        return [tuple(at[k] + d * s[0] * (k == axis) for k in range(3)) for axis in range(3) for d in (-1, 1)]
    elif kind == "prism":  # an outline (x, y) pushed `size[0]` deep, half each way along z
        if area(p["points"]) < 0:
            raise RecipeError(f"part {p['part']}: a prism's outline runs anticlockwise")
        middle, local = at, [(x, y, z * s[0] / 2) for x, y in flat(p["points"]) for z in (-1, 1)]
    elif kind == "lathe":  # an outline (radius, y) turned about y, `sweep` degrees from +x towards -z (a whole turn unless it says)
        sweep = p.get("sweep", 360)
        middle, local = at, [(r * p.get("oval", 1) * math.cos(math.radians(a * sweep / 16)), y, -r * math.sin(math.radians(a * sweep / 16))) for r, y in flat(p["points"], 0, False) for a in range(17)]
    elif kind == "tube":  # a round, square or flat bar along a path
        r = max([p.get("radius", 0)] + [abs(v) for line in (p.get("points", []), flat(p.get("points", []))) for q in line for v in q[:2]])  # an arc may rise beyond its points
        middle, local = at, [(x + dx * r, y + dy * r, z + dz * r) for x, y, z in p["path"] for dx in (-1, 1) for dy in (-1, 1) for dz in (-1, 1)]
    elif kind == "skin":  # its outer line, without the folds
        whole = {**p, "folds": 0}
        middle, local = at, [on_skin(whole, row, a * math.pi / 8) for row in skinned(whole)[1] for a in range(16)]
    elif kind == "shell":
        _, _, _, _, P, N, _, _ = shelled(p)
        middle, local = at, [tuple(q[k] - n[k] * back for k in range(3)) for back in (0, s[0]) for q, n in zip(P, N)]
    elif kind == "sheet" and p.get("flat"):  # a plain panel between four corners: its own thickness counts
        a, b, c, d = p["points"]
        middle, local = at, []
        less = lambda q, o: [x - y for x, y in zip(q, o)]
        for corner, u, w in ((a, less(b, a), less(d, a)), (b, less(b, a), less(c, b)), (c, less(c, d), less(c, b)), (d, less(c, d), less(d, a))):
            across = [w[1] * u[2] - w[2] * u[1], w[2] * u[0] - w[0] * u[2], w[0] * u[1] - w[1] * u[0]]
            long = math.sqrt(sum(v * v for v in across)) or 1.0
            local += [tuple(q + v / long * way * p.get("thick", s[0]) / 2 for q, v in zip(corner, across)) for way in (-1, 1)]
    elif kind == "sheet":  # four corners, a sag at its middle, a thickness
        a, b, c, d = p["points"]
        middle, local = at, [tuple((a[k] * (1 - s) + b[k] * s) * (1 - t) + (d[k] * (1 - s) + c[k] * s) * t - (p.get("sag", 0) * 16 * s * (1 - s) * t * (1 - t) if k == 1 else 0) for k in range(3)) for s in (i / 6 for i in range(7)) for t in (j / 6 for j in range(7))]
    else:  # card: a leaf's or a cloth's picture, wide and high from its foot
        middle, local = at, [(x * s[0] / 2, y * s[1], 0) for x in (-1, 1) for y in (0, 1)]
    return [tuple(m + v for m, v in zip(middle, turned(q, p["turn"]))) for q in local]


def bounds(parts):
    points = [q for p in parts for q in corners(p)]
    return [min(q[k] for q in points) for k in range(3)], [max(q[k] for q in points) for k in range(3)]


def labelled(p):
    l = p.get("label")
    return bool(l) and l["at"][2] > l["at"][0] and l["at"][3] > l["at"][1]


def eased(r):
    """In how many steps a box's rounded edge is drawn."""
    return 1 if r <= 0.006 else 2 if r <= 0.02 else 3 if r <= 0.045 else 4


def triangles(p, level=0):
    """What a part costs at a level (0 near, 1 medium, 2 far): the count the studio's mesher gives. Only the near one draws eased edges;
    round parts lose sides."""
    s, kind, near = p["size"], p["shape"], level == 0
    hidden = len(p.get("hide", []))
    if kind == "box" and labelled(p):
        return 2 + triangles({k: v for k, v in p.items() if k != "label"}, level)
    if kind == "box":
        if near and p.get("bow", 0) > 0:  # a front that swells: three faces across it
            return 20 - sum(4 if h in ("top", "bottom") else 2 for h in p.get("hide", []))
        e = eased(p["round"]) if near and p["round"] > 0 else 0
        return 12 + 24 * e + 8 * e * e - 2 * hidden
    if kind == "cyl":
        return (8 if near and p["round"] > 0 else 4) * sides(max(s[0], s[2]), level) - 4
    if kind == "ball":
        n = (max(12, min(28, math.floor(sides(s[0]) * 0.36) * 2)), 10, 6)[level]
        return 2 * n * (n // 2 - 1)
    if kind == "puff":
        least = min(s) / 2
        plump = min(p["round"] if p.get("round", 0) > 0 else least * 0.6, least * 0.98) > 0.035
        return ((640 if plump else 336) + ((256 if plump else 192) if p.get("seam", 0) > 0 else 0), 108, 12)[level]
    if kind == "prism":
        holes = p.get("holes", [])
        n = len(flat(p["points"], level)) + sum(len(flat(h, level)) for h in holes)
        return 2 * n + 2 * (n - 2 + 2 * len(holes)) + (4 * n if near and p["round"] > 0 else 0)
    if kind == "lathe":
        sweep, points = p.get("sweep", 360), flat(p["points"], level, False)
        around = max(2, math.ceil(sides(max(q[0] for q in points), level) * sweep / 360 - 1e-9))
        return 2 * (len(points) - 1) * around + (0 if sweep >= 360 else 2 * (len(points) - 2))
    if kind == "tube":
        path = bent(p["path"], p.get("bend", 0), level)
        ring = len(path) > 3 and all(abs(a - b) < 1e-9 for a, b in zip(path[0], path[-1]))
        n = tube_sides(p, level)
        return 2 * n * (len(path) - 1) + (0 if ring else 2 * (n - 2))
    if kind == "skin":
        n, rows = skinned(p, level)
        return 2 * n * (len(rows) - 1) + n * (2 - len({"bottom", "top"} & set(p.get("hide", []))))
    if kind == "shell":
        R, C, around, along, P = shelled(p, level)[:5]
        hide = p.get("hide", [])
        faces = sum(k not in hide for k in ("front", "back"))
        rims = 0 if along else 2 * (C - 1) * sum(k not in hide for k in ("bottom", "top"))
        seen = 0  # where corners meet in one point there is nothing to see
        for k in ((r * C + c for r in range(R - 1) for c in range(C - 1)) if faces else ()):
            a, b, c, d = P[k], P[k + 1], P[k + C + 1], P[k + C]
            if a != c:
                seen += (a != b and b != c) + (a != d and d != c)
        return seen * faces + rims + (0 if around else 2 * (R - 1) * sum(k not in hide for k in ("left", "right")))
    return ((12, 4, 2) if p.get("flat") else (192, 16, 2))[level] if kind == "sheet" else 2


def tube_sides(p, level=0):
    if "points" in p:  # a moulding: its own outline drawn along the path
        return len(flat(p["points"], level))
    if p.get("section", "round") != "round":
        return 8 if level == 0 else 4
    n = max(6, min(16, math.ceil(90 * math.sqrt(p.get("radius", 0)))))
    return (n, max(4, n >> 1), 3)[level]


def bake(recipe, palette):
    """The object as the game's own table holds it today (reference/today_furniture.json models[]): its four shapes alone, plain numbers.
    recipe["today"] = {"kind": the game's name, "set": parameters, "lift": how high it hangs}"""
    now = recipe["today"]
    names, _ = settle(recipe, now.get("set"))
    lift, rows = value(now.get("lift", 0), names), []
    for p in build(recipe, now.get("set"), today=True):
        if p["levels"][0] > 0:
            continue
        if p["shape"] not in TODAY or any(abs(t) > 1e-6 for t in p["turn"]):
            raise RecipeError(f"part {p['part']}: the game of today draws no turned part and no {p['shape']}: mark it \"today\": \"skip\"")
        s = p["size"] + [0.0] * (3 - len(p["size"]))
        row = dict(shape=p["shape"], size_x=s[0], size_y=s[1], size_z=s[2], at_x=p["at"][0], at_y=p["at"][1] + lift, at_z=p["at"][2], colour_index=palette.index(p["material"]), copies=1, spin=1, round_radius=p["round"], step_x=0.0, step_y=0.0, step_z=0.0, grow_x=0.0, grow_y=0.0, grow_z=0.0, extra_colours=[], heights=[])
        rows.append({k: round(v, 5) if isinstance(v, float) else v for k, v in row.items()})
    main = next((p["default"] for p in recipe["params"] if p["type"] == "material"), palette[0])
    return dict(kind=now["kind"], finish_colour=main, parts=rows)
