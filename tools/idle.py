"""Controls that change nothing: every parameter is moved through its range, in the object as it comes and in some drawn by chance, wherever
the panel shows it ("when"). Usage: python3 tools/idle.py [part of] [--only id,id]
Says how often a parameter made no difference to parts, runs, lamps, moving parts, facts or places, and which other choice it follows: that
one belongs in its "when". Ends that only thin out at the largest sizes are told too, when they are a third of the times or more."""
import glob, json, os, random, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import recipe as R

TIMES = 9


def drawn(recipe, chance):
    out = {}
    for p in recipe["params"]:
        if p["type"] == "choice":
            out[p["id"]] = chance.choice([o["id"] for o in p["options"]])
        elif p["type"] == "switch":
            out[p["id"]] = chance.random() < 0.5
        elif p["type"] != "material":
            out[p["id"]] = chance.uniform(p["min"], p["max"])
    return out


def seen(recipe, chosen, extra):
    whole = [R.build(recipe, chosen, 7, extra, which) for which in ("parts", "corner", "end")] + [R.details(recipe, chosen, 7, extra)]
    return json.dumps(whole + [R.value(recipe[k], R.named(recipe, chosen, 7, extra), 7) for k in ("mount", "sill") if k in recipe], sort_keys=True, default=str)


def values(p):
    if p["type"] == "material":
        return ["one", "another"]
    if p["type"] == "choice":
        return [o["id"] for o in p["options"]]
    return [False, True] if p["type"] == "switch" else [p["min"] + (p["max"] - p["min"]) * k / 3 for k in range(4)]


def reason(recipe, still, alive):
    """The one choice or switch that tells the idle times from the others."""
    for q in recipe["params"]:
        if q["type"] in ("choice", "switch"):
            idle, busy = ({str(c.get(q["id"], q["default"])) for c in some} for some in (still, alive))
            if idle and busy and not idle & busy:
                return f", idle when {q['id']} is {' or '.join(sorted(idle))}"
    return ""


def idle(recipe):
    chance, extra, out = random.Random("idle" + recipe["id"]), ({"len": 3.0, "turn": 90.0} if recipe["place"] == "run" else {}), []
    for p in recipe["params"]:
        if p.get("from") or recipe["place"] == "opening" and p["id"] == "sill":  # what the wall gives, and where the opening sits in it
            continue
        still, alive, tries = [], [], 0
        while len(still) + len(alive) < TIMES and tries < 60:
            chosen, tries = ({} if tries == 0 else drawn(recipe, chance)), tries + 1
            if not R.value(p.get("when", 1), R.settle(recipe, chosen)[0]):
                continue
            first, *others = values(p)
            base = seen(recipe, {**chosen, p["id"]: first}, extra)
            (alive if any(seen(recipe, {**chosen, p["id"]: v}, extra) != base for v in reversed(others)) else still).append(chosen)
        if not still and not alive:
            out.append(f"{recipe['id']}.{p['id']}: never shown")
        elif still:
            why = reason(recipe, still, alive)
            if why or len(still) >= TIMES / 3:
                out.append(f"{recipe['id']}.{p['id']}: no difference {len(still)} times in {len(still) + len(alive)}{why}")
    return out


if __name__ == "__main__":
    numbers = [int(a) for a in sys.argv[1:3] if a.isdigit()]
    part, of = numbers if len(numbers) == 2 else (0, 1)
    only, done, found = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None, 0, []
    for path in sorted(glob.glob(os.path.join(HERE, "objects", "objects", "**", "*.json"), recursive=True))[part::of]:
        recipe = json.load(open(path, encoding="utf-8"))
        if only and recipe["id"] not in only:
            continue
        found += idle(recipe)
        done += 1
    print("\n".join(found))
    print(f"{done} objects, {len(found) or 'no'} idle control{'s' if len(found) != 1 else ''}")
