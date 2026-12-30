"""Checks a delivery of parametric objects against the game's contract (PROMPT.md, section 5).
Usage: python check_objects.py path/to/objects [--phase N] [--only id,id]      N: every object of the list up to that phase must be there
Prints one line per fault and exits with 1 when there is any. No library needed."""
import csv, json, multiprocessing, os, random, re, struct, sys
import recipe as R

HERE = os.path.dirname(os.path.abspath(__file__))
RULES = json.load(open(os.path.join(HERE, "reference", "rules.json"), encoding="utf8"))
TODAY = json.load(open(os.path.join(HERE, "reference", "today_furniture.json"), encoding="utf8"))
LIST = {row["id"]: row for row in csv.DictReader(open(os.path.join(HERE, "reference", "objects.csv"), encoding="utf-8-sig"), delimiter=";")}
TRIES = 40
PART_FIELDS = {"shape", "let", "size", "at", "turn", "round", "material", "levels", "count", "when", "points", "path", "holes", "radius", "bend", "sag", "thick", "sweep", "taper", "bow", "crown", "seam", "oval", "folds", "square", "cup", "steps", "around", "twist", "across", "moves", "today", "picture", "section", "grain", "hide", "faces", "pick", "label", "joined", "fit", "flat"}
SIDES = {"left", "right", "bottom", "top", "back", "front"}
KINDS = {"length", "angle", "count", "ratio", "number", "choice", "switch", "material"}


def second_list(id):
    return int(LIST.get(id, {}).get("phase") or 0) >= 5


def limits(group, id=None):
    """Triangles near, medium and far. The second list (phase 5 and on) is carved work, monuments and whole rooms: it has the room of a tree, and a few
    that are a whole room have their own."""
    most = next(v for k, v in RULES["triangles_most"].items() if group.startswith(k))
    room = RULES["triangles_most_room"].get(id) or (RULES["triangles_most_carved"] if second_list(id) else most)  # what is carved leaf by leaf has its own room
    return [max(a, b) for a, b in zip(most, room)]


def sets(recipe):
    """Its own values, all at their least, all at their most, each alone at both, then chance."""
    span = [p for p in recipe["params"] if p["type"] in ("length", "angle", "count", "ratio", "number")]
    pick = [p for p in recipe["params"] if p["type"] in ("choice", "switch")]
    every = lambda p: [o["id"] for o in p["options"]] if p["type"] == "choice" else [False, True]
    yield "as it comes", {}
    yield "all least", {p["id"]: p["min"] for p in span}
    yield "all most", {p["id"]: p["max"] for p in span}
    for p in span:
        for k in ("min", "max"):
            yield f"{p['id']} {k}", {p["id"]: p[k]}
    for p in pick:
        for v in every(p):
            yield f"{p['id']} {v}", {p["id"]: v}
    chance = random.Random(recipe["id"])
    for n in range(TRIES):
        numbers = {p["id"]: chance.uniform(R.value(p["min"], {}), R.value(p["max"], {})) if not isinstance(p["min"], str) and not isinstance(p["max"], str) else p["default"] for p in span}
        yield f"chance {n}", {**numbers, **{p["id"]: chance.choice(every(p)) for p in pick}}


def names_of(recipe, chosen, extra):
    return R.named(recipe, chosen, 7, extra)


def stretched(a, b, axis, grew):
    """Whether going from `a` to `b` did no more than stretch every part along `axis`."""
    if len(a) != len(b) or len(a) < 3:
        return False
    (la, ha), (lb, hb) = (zip(*[(R.bounds([p])[0][axis], R.bounds([p])[1][axis]) for p in parts]) for parts in (a, b))
    return all(abs((hb[k] - lb[k]) - (ha[k] - la[k]) * grew) < 1e-4 for k in range(len(a)))


CONTRACT = json.load(open(os.path.join(HERE, "reference", "contract.json"), encoding="utf8"))


def unknown_to_the_game(recipe):
    """What the game's strict reader would refuse: keys it does not know, words that are not in its closed sets (reference/contract.json)."""
    out = []

    def look(kind, o):
        out.extend(f"{kind}.{k}" for k in o if k not in CONTRACT["keys"][kind])
        out.extend(f"{kind}.{k} {v!r}" for k, v in o.items() if f"{kind}.{k}" in CONTRACT["words"] and v not in CONTRACT["words"][f"{kind}.{k}"])

    look("recipe", recipe)
    for p in recipe["params"]:
        look("param", p)
        look("handle", p.get("handle", {}))
        [look("option", o) for o in p.get("options", [])]
    for p in [p for which in ("parts", "corner", "end") for p in recipe.get(which, [])]:
        look("part", p)
        look("label", p.get("label", {}))
        look("faces", p.get("faces", {}))
        [look("sum", q) for q in p.get("let", [])]
    [look("sum", q) for q in recipe.get("let", [])]
    for key, kind in (("moving", "moving"), ("lights", "lamp"), ("anchors", "anchor"), ("facts", "fact")):
        [look(kind, o) for o in recipe.get(key, [])]
    for key in ("clear", "cut", "today"):
        look(key, recipe.get(key, {}))
    return sorted(set(out))


def check(recipe, path, materials, say):
    for k in ("id", "name", "group", "place", "box", "params", "parts"):
        if k not in recipe:
            return say(f"{path}: lacks {k!r}")
    if strange := unknown_to_the_game(recipe):
        say(f"{path}: the game does not know {', '.join(strange[:5])}")
    if os.path.splitext(os.path.basename(path))[0] != recipe["id"]:
        say(f"{path}: the file and the id differ")
    if recipe["id"] in LIST and recipe["group"] != LIST[recipe["id"]]["group"]:
        say(f"{path}: its group is {LIST[recipe['id']]['group']}")
    if recipe["place"] not in RULES["places"]:
        say(f"{path}: no place {recipe['place']!r}")
    seen = set()
    for thing in [recipe] + recipe["params"] + [o for p in recipe["params"] for o in p.get("options", [])]:
        if not all(thing.get("name", {}).get(k) for k in ("pt", "en")):
            say(f"{path}: {thing.get('id')} needs its name in Portuguese and in English")
    for p in recipe["params"]:
        if p["id"] in seen or p["id"] in R.FUNCTIONS or p["id"] in ("i", "n", "len", "turn", "pi", "rand") or not re.fullmatch(r"[a-z][a-z0-9_]*", p["id"]):
            say(f"{path}: the parameter {p['id']!r} cannot be called that")
        seen.add(p["id"])
        if p["type"] not in KINDS:
            say(f"{path}: {p['id']}: no type {p['type']!r}")
        elif p["type"] == "material" and p["default"] not in materials:
            say(f"{path}: {p['id']}: no material {p['default']!r}")
        elif p["type"] in ("length", "angle", "count", "ratio", "number"):
            if any(k not in p for k in ("min", "max", "step", "unit")):
                return say(f"{path}: {p['id']} needs min, max, step and unit")
            if not isinstance(p["min"], str) and not isinstance(p["max"], str) and not p["min"] <= p["default"] <= p["max"]:
                say(f"{path}: {p['id']}: its own value lies outside its limits")
    for l in recipe.get("let", []):
        if l["id"] in seen or l["id"] in R.FUNCTIONS or l["id"] in ("i", "n", "len", "turn", "pi", "rand") or not re.fullmatch(r"[a-z][a-z0-9_]*", l["id"]):
            say(f"{path}: \"let\" cannot use the name {l['id']!r}")
    for which in ("parts", "corner", "end"):
        for n, p in enumerate(recipe.get(which, [])):
            if set(p) - PART_FIELDS:
                return say(f"{path}: {which} {n}: no field is called {sorted(set(p) - PART_FIELDS)}")
            if set(p.get("hide", [])) - SIDES or set(p.get("faces", {})) - SIDES:
                return say(f"{path}: {which} {n}: a box has the faces {sorted(SIDES)}")
            own = {q["id"] for q in recipe["params"] if q["type"] == "material"}
            for m in (p["material"] if isinstance(p["material"], list) else [p["material"]]) + list(p.get("faces", {}).values()) + (lambda l: l if isinstance(l, list) else [l])(p.get("label", {}).get("material", [])):
                if m not in materials and m not in own:
                    return say(f"{path}: {which} {n}: no material {m!r}")
    dragged = {a for p in recipe["params"] if "handle" in p for a in ("xz" if p["handle"]["axis"] == "r" else p["handle"]["axis"])}
    wanted = {"run": {"y"}, "area": {"x", "z"}, "opening": {"x", "y"}}.get(recipe["place"], {"x", "y", "z"})
    if not recipe.get("plain") and not wanted <= dragged | set(recipe.get("fixed", "")):
        say(f"{path}: nothing is dragged along {sorted(wanted - dragged)}: a handle for each, or \"fixed\": the axes a real one never changes")
    extra, most, first = ({"len": 3.0, "turn": 90.0} if recipe["place"] == "run" else {}), limits(recipe["group"], recipe["id"]), None
    for title, chosen in sets(recipe):
        try:
            parts, names = R.build(recipe, chosen, 7, extra), names_of(recipe, chosen, extra)
            for which in ("corner", "end"):
                R.bounds(R.build(recipe, chosen, 7, extra, which) or parts)
            R.details(recipe, chosen, 7, extra)
            for p in recipe["params"]:  # "when": the panel shows it only while it does something
                R.value(p.get("when", 1), R.settle(recipe, chosen)[0])
            box = [R.value(v, names, 7) for v in recipe["box"]]
            under = R.value(recipe.get("below", 0), names, 7)
            over = R.value(recipe.get("over", RULES["over_m"]), names, 7)
        except R.RecipeError as fault:
            return say(f"{path}: {title}: {fault}")
        except (KeyError, IndexError, TypeError, ValueError) as fault:
            return say(f"{path}: {title}: a part is not whole ({type(fault).__name__}: {fault})")
        first = first or parts
        if not parts:
            return say(f"{path}: {title}: nothing is left of it")
        room = RULES["parts_most_carved"] if second_list(recipe["id"]) or recipe["id"] in RULES["triangles_most_room"] else RULES["parts_most_of"].get(recipe["group"], RULES["parts_most"])
        if len(parts) > room:
            return say(f"{path}: {title}: {len(parts)} parts ({room} at most)")
        for p in parts:
            if p["material"] not in materials:
                return say(f"{path}: part {p['part']}: no material {p['material']!r}")
            if len(p["size"]) != R.SHAPES[p["shape"]] or any(v < RULES["least_m"] for v in p["size"]):
                return say(f"{path}: {title}: part {p['part']} ({p['shape']}) has the size {[round(v, 4) for v in p['size']]}")
            if not 0 <= p["levels"][0] <= p["levels"][1] <= 2:
                return say(f"{path}: part {p['part']}: levels go from 0 to 2")
        low, high = R.bounds(parts)
        for axis, name in enumerate("xyz"):
            a, b = (-under, box[1]) if axis == 1 else (-box[axis] / 2, box[axis] / 2)
            if low[axis] < a - over or high[axis] > b + over:
                return say(f"{path}: {title}: reaches {low[axis]:.3f} to {high[axis]:.3f} m along {name}, its box is {a:.3f} to {b:.3f}")
            if high[axis] - low[axis] < (b - a) * 0.9 - 0.06 and not recipe.get("loose"):
                return say(f"{path}: {title}: fills {high[axis] - low[axis]:.3f} m of the {b - a:.3f} it was asked along {name}")
        for level, name in enumerate(("near", "medium", "far")):
            try:
                count = sum(R.triangles(p, level) for p in parts if p["levels"][0] <= level <= p["levels"][1])
            except ZeroDivisionError:
                return say(f"{path}: {title}: a path has two points in one place")
            if title == "as it comes" and count == 0:
                say(f"{path}: nothing is drawn at the {name} level")
            if count > most[level] * (1 if title == "as it comes" else RULES["grown"]):
                return say(f"{path}: {title}: {count} triangles at the {name} level ({most[level]} as it comes, {RULES['grown']} times that when grown)")
        alone = re.fullmatch(r"(\w+) max", title)
        if alone and not recipe.get("plain"):
            p = next(q for q in recipe["params"] if q["id"] == alone.group(1))
            axis = "xyz".find(p.get("handle", {}).get("axis", "-"))
            if axis >= 0 and p["max"] > p["default"] and stretched(first, parts, axis, p["max"] / p["default"]):
                say(f"{path}: {p['id']} only stretches it: thicknesses must hold and parts must be added")
    for m in recipe.get("moving", []):
        if (m.get("sway") or m.get("fall")) and not m.get("loop"):
            say(f"{path}: {m['id']}: sway and fall belong to a loop")
        if "with" in m and not any(q["id"] == m["with"] and (q.get("loop") or not m.get("loop")) and "with" not in q for q in recipe["moving"]):
            say(f"{path}: {m['id']} goes with {m['with']!r}, which has no button of its own or is no loop")
    for m in {p["moves"] for p in recipe["parts"] + recipe.get("lights", []) if "moves" in p} - {m["id"] for m in recipe.get("moving", [])}:
        say(f"{path}: {m!r} moves and no \"moving\" says how")
    if recipe["place"] == "opening" and "cut" not in recipe:
        say(f"{path}: an opening says what it cuts (\"cut\")")


def check_today(folder, recipes, materials, say):
    path = os.path.join(folder, "export", "today_furniture.json")
    if not os.path.exists(path):
        return say(f"{path} does not exist")
    table = json.load(open(path, encoding="utf8"))
    kinds = [m["kind"] for m in TODAY["models"]]
    if [m["kind"] for m in table["models"]] != kinds:
        return say(f"{path}: must hold the {len(kinds)} kinds of today, in their order")
    for p in table["palette"]:
        if p["finish"] not in RULES["finishes"] or not re.fullmatch(r"#[0-9a-fA-F]{6}", p["rgb"]):
            say(f"{path}: the palette's {p['name']} has no finish or colour of the game")
    if len({p["name"] for p in table["palette"]}) != len(table["palette"]):
        say(f"{path}: two colours of the palette share a name")
    fields = set(TODAY["models"][0]["parts"][0])
    made = {r["today"]["kind"]: r for r in recipes if "today" in r}
    names = [p["name"] for p in table["palette"]]
    for m in table["models"]:
        for p in m["parts"]:
            if set(p) != fields or p["shape"] not in R.TODAY or not 0 <= p["colour_index"] < len(names) or any(isinstance(v, float) and abs(v) > 100 for v in p.values()):
                say(f"{path}: {m['kind']}: a part is not of the table's form")
                break
        if m["finish_colour"] not in names:
            say(f"{path}: {m['kind']}: no colour {m['finish_colour']!r}")
        if m["kind"] in made:
            try:
                if R.bake(made[m["kind"]], names)["parts"] != m["parts"]:
                    say(f"{path}: {m['kind']} is not what its recipe bakes")
            except (R.RecipeError, ValueError) as fault:
                say(f"{path}: {m['kind']}: {fault}")


def picture_size(path):
    """Width and height out of the head of a PNG or a JPEG; nought where it is neither."""
    data = open(path, "rb").read()
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", data[16:24])
    at = 2
    while data[:2] == b"\xff\xd8" and at + 9 < len(data):
        kind, long = data[at + 1], struct.unpack(">H", data[at + 2:at + 4])[0]
        if 0xC0 <= kind <= 0xCF and kind not in (0xC4, 0xC8, 0xCC):
            return struct.unpack(">HH", data[at + 5:at + 9])[::-1]
        at += 2 + long
    return 0, 0


def check_one(job):
    """One recipe, in a process of its own: the same checks, on as many objects at a time as there are cores to spare."""
    recipe, path, materials = job
    faults = []
    check(recipe, path, materials, faults.append)
    return faults


def main(folder, phase, only=None):
    faults, recipes, jobs, pictures = [], [], [], []
    say = faults.append
    book = json.load(open(os.path.join(folder, "materials.json"), encoding="utf8"))
    materials = {m["name"]: m for m in book["materials"]}
    for m in book["materials"]:
        if m.get("finish") not in RULES["finishes"] or not re.fullmatch(r"#[0-9a-fA-F]{6}", m.get("rgb", "")):
            say(f"materials.json: {m['name']} needs one of the game's finishes and a colour")
        for picture in (m.get("maps") or {}).values():
            if not os.path.exists(os.path.join(folder, picture)):
                say(f"materials.json: {m['name']}: {picture} does not exist")
    for name in sorted(os.listdir(os.path.join(folder, "textures"))) if os.path.isdir(os.path.join(folder, "textures")) else []:
        wide, high = picture_size(os.path.join(folder, "textures", name))
        if max(wide, high) > 1024:
            say(f"textures/{name} is {wide} x {high}: 1024 at most")
    for place, _, files in os.walk(os.path.join(folder, "objects")):
        for name in sorted(f for f in files if f.endswith(".json")):
            path = os.path.join(place, name)
            try:
                r = json.load(open(path, encoding="utf8"))
            except ValueError as fault:
                say(f"{path}: {fault}")
                continue
            recipes.append(r)
            if only and r.get("id") not in only:
                continue
            jobs.append((r, os.path.relpath(path, folder), materials))
            picture = os.path.join(folder, "pictures", f"{r.get('id')}.png")
            head = open(picture, "rb").read(26) if os.path.exists(picture) else b""
            if len(head) < 26 or struct.unpack(">II", head[16:24]) != (512, 512) or head[25] != 6:
                pictures.append(f"pictures/{r.get('id')}.png must be a PNG of 512 x 512 with transparency")
    with multiprocessing.Pool(max(1, (os.cpu_count() or 2) - 1)) as pool:
        for found in pool.imap(check_one, jobs, chunksize=1):
            faults.extend(found)
    faults.extend(pictures)
    ids = [r.get("id") for r in recipes]
    for i in sorted({i for i in ids if ids.count(i) > 1}):
        say(f"two objects are called {i}")
    missing = [i for i, row in LIST.items() if int(row["phase"]) <= phase and i not in ids]
    if missing:
        say(f"{len(missing)} objects of the list up to phase {phase} are missing: {', '.join(missing[:12])}{' ...' if len(missing) > 12 else ''}")
    if phase >= 1 or os.path.exists(os.path.join(folder, "export")):
        check_today(folder, recipes, materials, say)
    for s in book.get("licences") or [{}]:
        if not all(s.get(k) for k in ("what", "source", "licence", "holder")):
            say("materials.json: each licence needs what, source, licence and holder")
    print("\n".join(faults) or f"{len(recipes)} objects, no fault")
    sys.exit(1 if faults else 0)


if __name__ == "__main__":
    args = sys.argv[1:]
    main(args[0], int(args[args.index("--phase") + 1]) if "--phase" in args else 0, set(args[args.index("--only") + 1].split(",")) if "--only" in args else None)
