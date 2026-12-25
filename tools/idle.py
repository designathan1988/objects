"""Controls that change nothing: every parameter is moved through its range, in the object as it comes and in some drawn by chance, wherever
the panel shows it ("when"). Usage: python3 tools/idle.py [part of] [--only id,id]
Says how often a parameter made no difference to parts, runs, lamps, moving parts, facts or places, when that is more than a third of the times."""
import glob, json, os, random, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import recipe as R

TIMES = 7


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
    return json.dumps(whole, sort_keys=True, default=str)


def idle(recipe):
    chance, extra, out = random.Random("idle" + recipe["id"]), ({"len": 3.0, "turn": 90.0} if recipe["place"] == "run" else {}), []
    for p in recipe["params"]:
        if p["type"] == "material":
            continue
        still, shown, tries = 0, 0, 0
        while shown < TIMES and tries < 60:
            chosen, tries = ({} if tries == 0 else drawn(recipe, chance)), tries + 1
            names = R.settle(recipe, chosen)[0]
            if not R.value(p.get("when", 1), names):
                continue
            shown += 1
            values = [o["id"] for o in p["options"]] if p["type"] == "choice" else [False, True] if p["type"] == "switch" else [p["min"], p["max"]]
            still += len({seen(recipe, {**chosen, p["id"]: v}, extra) for v in values}) < 2
        if not shown:
            out.append(f"{recipe['id']}.{p['id']}: never shown")
        elif still > shown / 3:
            out.append(f"{recipe['id']}.{p['id']}: no difference {still} times in {shown}")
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
