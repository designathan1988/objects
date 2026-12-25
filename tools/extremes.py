"""The checker's own questions, asked where several measures are at their ends at once: python3 tools/extremes.py [part of] [--only id,id]
The checker takes each measure to its ends alone, all together, and then by chance, which hardly ever meets a corner of the range."""
import glob, json, os, random, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import check_objects as C

CORNERS = 36


def corners(recipe):
    span = [p for p in recipe["params"] if p["type"] in ("length", "angle", "count", "ratio", "number")]
    pick = [p for p in recipe["params"] if p["type"] in ("choice", "switch")]
    chance = random.Random("corners" + recipe["id"])
    yield "as it comes", {}
    for n in range(CORNERS):
        chosen = {p["id"]: p[chance.choice(("min", "max"))] for p in span}
        chosen.update({p["id"]: chance.choice([o["id"] for o in p["options"]] if p["type"] == "choice" else [False, True]) for p in pick})
        for p in span:  # an end that follows from another measure is written as a sum
            if isinstance(chosen[p["id"]], str):
                chosen[p["id"]] = 1e9 if chosen[p["id"]] == p["max"] else -1e9
        yield f"corner {chosen}", chosen


if __name__ == "__main__":
    numbers = [int(a) for a in sys.argv[1:3] if a.isdigit()]
    part, of = numbers if len(numbers) == 2 else (0, 1)
    only = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
    materials = {m["name"]: m for m in json.load(open(os.path.join(HERE, "objects", "materials.json"), encoding="utf-8"))["materials"]}
    C.sets, faults, done = corners, [], 0
    for path in sorted(glob.glob(os.path.join(HERE, "objects", "objects", "**", "*.json"), recursive=True))[part::of]:
        recipe = json.load(open(path, encoding="utf-8"))
        if only and recipe["id"] not in only:
            continue
        C.check(recipe, recipe["id"], materials, faults.append)
        done += 1
    print("\n".join(faults))
    print(f"{done} objects, {len(faults) or 'no'} fault{'s' if len(faults) > 1 else ''} at the corners")
    sys.exit(1 if faults else 0)
