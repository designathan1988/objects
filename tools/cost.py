"""Where an object's triangles go. Usage: python tools/cost.py objects/objects/interior/sofa.json [w=2.4 ...]"""
import collections, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import recipe as R

r = json.load(open(sys.argv[1], encoding="utf8"))
chosen = {k: (v if not v.replace(".", "").replace("-", "").isdigit() else float(v)) for k, v in (a.split("=") for a in sys.argv[2:])}
parts = R.build(r, chosen, 7, {"len": 3.0, "turn": 90.0} if r["place"] == "run" else {})
for level in range(3):
    cost, many = collections.Counter(), collections.Counter()
    for p in parts:
        if p["levels"][0] <= level <= p["levels"][1]:
            cost[(p["part"], p["shape"])] += R.triangles(p, level)
            many[(p["part"], p["shape"])] += 1
    print(f"level {level}: {sum(cost.values())} triangles, {sum(many.values())} parts:", ", ".join(f"{k[1]} {k[0]} x{many[k]} = {v}" for k, v in cost.most_common(8)))
