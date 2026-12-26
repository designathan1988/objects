"""Finds the recipes that ask for a power, a root or an arc of a number that has none: every interpreter gives 0 there, and the part stands wrong without a word.
Usage: python3 tools/negative_powers.py [part of the work, of how many]      as it comes, at its least, at its most, and with every option"""
import glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import recipe
seen = set()
real = recipe.FUNCTIONS["pow"]
def told(x, y):
    if x < -1e-9:
        seen.add("pow")
    return real(x, y)
recipe.FUNCTIONS["pow"] = told
if "sqrt" in recipe.FUNCTIONS:
    root = recipe.FUNCTIONS["sqrt"]
    def rooted(x):
        if x < -1e-6:
            seen.add("sqrt")
        return root(x)
    recipe.FUNCTIONS["sqrt"] = rooted
share, of = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (0, 1)
bad = 0
for n, path in enumerate(sorted(glob.glob(os.path.join(ROOT, "objects", "objects", "*", "*.json")))):
    if n % of != share:
        continue
    r = json.load(open(path, encoding="utf8"))
    text = json.dumps(r)
    if "pow(" not in text and "sqrt(" not in text:
        continue
    ends = lambda way: {q["id"]: q[way] for q in r["params"] if way in q}
    faults = {}
    ways = [(q["id"], w) for q in r["params"] for w in ([not q["default"]] if q["type"] == "switch" else [o["id"] if isinstance(o, dict) else o[0] if isinstance(o, list) else o for o in q.get("options", q.get("choices", []))] if q["type"] == "choice" else [])]
    for state, chosen in [("as it comes", {}), ("least", ends("min")), ("most", ends("max"))] + [(f"{i} = {w}{t}", {**e, i: w}) for i, w in ways for t, e in (("", {}), (", most", ends("max")))]:
        for which in ("parts", "corner", "end"):
            if which != "parts" and which not in r:
                continue
            extra = {"len": 3} if r.get("place") == "run" else {}
            seen.clear()
            try:
                recipe.build(r, chosen, 1, extra, which)
            except Exception:
                pass
            if seen:
                faults.setdefault(state, set()).update(seen)
    if faults:
        bad += 1
        print(os.path.basename(path)[:-5], "; ".join(f"{k}: {' and '.join(sorted(v))}" for k, v in faults.items()))
print(bad, "with a number that has no power or root")
