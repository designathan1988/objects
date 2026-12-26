"""Adds to reference/golden.json what the kit's own does not hold: the optional fields, outlines, bent paths and `details`.
The kit's formulas and builds are never touched. Usage: python tools/make_golden.py"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import recipe as R

near = lambda x: round(x, 9) if isinstance(x, float) else [near(v) for v in x] if isinstance(x, (list, tuple)) else {k: near(v) for k, v in x.items()} if isinstance(x, dict) else x
num = lambda i, default, low, high: dict(id=i, type="length", min=low, max=high, step=0.01, unit="m", default=default)
shapes = dict(id="golden_shapes", box=["w", "h", "w"], params=[num("w", 1.2, 0.2, 4), num("h", 0.8, 0.2, 3), dict(id="skin", type="material", default="oak")], parts=[
    dict(shape="box", size=["w", 0.03, 0.4], at=[0, "h", 0], round=0.004, material="skin", grain="x", hide=["bottom", "back"], faces=dict(top="skin", front="white"), levels=[0, 2]),
    dict(shape="box", size=[0.03, 0.2, 0.15], bow=0.004, count=5, at=["i * 0.04", 0, 0], material=["red", "blue", "skin"], pick="floor(rand(i) * 3)", hide=["back", "bottom"], label=dict(material=["gold", "skin"], pick="floor(rand(i + 50) * 2)", at=[0.3, 0.7, "i % 2 == 0 ? 0.7 : 0", 0.8]), levels=[0, 0]),
    dict(shape="box", size=[0.05, "h", 0.05], taper=0.6, round=0.03, material="skin"),
    dict(shape="cyl", size=[0.02, "tall", 0.03], count=3, let=[dict(id="tall", **{"is": "h * (0.5 + rand(i))"}), dict(id="half", **{"is": "tall / 2"})], at=["i * half", 0, 0], when="half > 0.05", round=0.002, material="skin", levels=[0, 2]),
    dict(shape="ball", size=["w * 0.02"], material="skin", levels=[0, 2]),
    dict(shape="puff", size=["w / 2", 0.16, 0.6], round=0.04, crown=0.02, sag=0.01, seam=0.004, material="skin", levels=[0, 2]),
    dict(shape="prism", size=[0.05], points=[["-w / 2", 0], ["w / 2", 0, 0.05], ["w / 2", "h", 0, "w * 0.2"], ["-w / 2", "h"]], holes=[[[-0.1, 0.1, 0.02], [0.1, 0.1, 0.02], [0.1, 0.3, 0.02], [-0.1, 0.3, 0.02]]], round=0.003, turn=[0, 30, 10], material="skin", levels=[0, 2]),
    dict(shape="lathe", points=[[0, 0], [0.2, 0, 0.02], [0.15, "h"], [0, "h"]], material="skin", levels=[0, 2]),
    dict(shape="lathe", points=[[0.4, 0], [0.45, 0], [0.45, 0.05], [0.4, 0.05]], sweep="90 + w * 10", oval="0.5 + w / 10", turn=[90, 0, 0], material="skin", levels=[0, 2]),
    dict(shape="tube", radius=0.02, bend=0.08, path=[[0, 0, 0], ["w", 0, 0], ["w", "h", 0]], material="skin", levels=[0, 2]),
    dict(shape="tube", radius=0.015, thick=0.006, section="flat", bend=0.05, path=[[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0], [0, 0, 0]], material="skin", levels=[0, 1]),
    dict(shape="tube", points=[[-0.05, 0], [0.05, 0], [0.05, 0.04, 0.01], [-0.05, 0.08]], path=[[-0.5, 0, 0], [0, 0, 0], [0.3, 0, -0.4]], material="skin", levels=[0, 2]),
    dict(shape="sheet", flat=True, size=[0.03], points=[[-0.5, 0, 0.2], [0.4, 0.1, 0.3], [0.5, 0.6, -0.1], [-0.4, 0.5, -0.2]], material="skin", levels=[0, 2]),
    dict(shape="sheet", size=[0.002], points=[[0, 0, 0], [1, 0, 0], [1, 0.2, 1], [0, 0.2, 1]], sag=0.1, thick=0.002, material="skin", levels=[0, 2]),
    dict(shape="card", size=[0.2, 0.3], picture="leaf", material="skin", levels=[0, 2]),
    dict(shape="skin", path=[[0, 0, 0], [0.02, "h * 0.4", 0.03], [0, "h", 0]], points=[[0.12, 0.1], [0.2, 0.16, 0.1], [0.05, 0.05]], material="skin", levels=[0, 2]),
    dict(shape="skin", path=[[0, 0, 0], [0, 0.5, 0.05], [0, 1, 0]], points=[[0.25, 0.2, 0.2, 0.2], [0.2, 0.18, 0.15, 0.3], [0.15, 0.14, 0, 0.1]], folds=9, twist="w * 10", steps=5, around=20, material="skin", levels=[0, 2]),
    dict(shape="skin", path=[[0, 0, 0], [0, 0.1, 0.05], [0, 0.16, 0.14], [0, 0.13, 0.25], [0, 0.04, 0.3]], points=[[0.03, 0.006], [0.07, 0.006], [0.08, 0.005], [0.05, 0.004], [0.002, 0.002]], cup=0.2, turn=[0, 30, 10], material="skin", levels=[0, 1]),
    dict(shape="skin", path=[[0, 0, 0], [0, 0, 0.3], [0.2, 0, 0.5]], points=[[0.1, 0.08], [0.09, 0.09], [0.04, 0.03]], square=0.6, hide=["bottom"], material="skin", levels=[0, 2]),
    dict(shape="shell", size=[0.05], across=3, path=[["-w / 2", 0, 0], [0, 0, 0.1], ["w / 2", 0, 0], ["-w / 2", "h", 0.3], [0, "h * 1.2", 0.3], ["w / 2", "h", 0.35], ["-w / 2", "h * 1.5", 0.9], [0, "h * 1.9", 0.8], ["w / 2", "h * 1.5", 0.9]], hide=["left"], material="skin", levels=[0, 2]),
    dict(shape="shell", size=[0.02], across=7, steps=3, path=[[f"cos({a}) * 0.6 * {k}", f"h * {y}", f"-sin({a}) * 0.6 * {k}"] for k, y in ((1, 0), (0.8, 0.6), (0, 0.9)) for a in (0, 60, 120, 180, 240, 300, 360)], material="skin", grain="y", levels=[0, 2]),
    dict(shape="shell", size=[0.04], across=5, flat=True, path=[[x, "h" if x in (-0.25, 0.25) else "h - 0.2", z] for z in (0.8, 0, -0.8) for x in (-0.5, -0.25, 0, 0.25, 0.5)], turn=[0, 20, 0], material="skin", levels=[0, 1]),
    dict(shape="shell", size=[0.03], across=3, steps=3, path=[[f"{x} * {k}", f"h * {y}", z] for k, y, z in (("w * 0.1", 0, 0), ("w * 0.3", 0.5, 0.1), ("w * 0.5", 0.8, 0.4)) for x in (-1, 0, 1)], points=[[f"{x} * w", f"h * {y}"] for y in (0, 0.6, 1.2) for x in (0, 0.5, 1)], material="skin", levels=[0, 2]),
    dict(shape="shell", size=[0.01], across=2, flat=True, path=[["w", 0, 0], ["w", 0, -1], ["w + 0.2", 1, 0], ["w + 0.2", 1, -1]], points=[[0, 1], [0, 0], [1, 1], [1, 0]], material="skin", levels=[0, 1])])
shapes["let"] = [dict(id="leaves", **{"is": "ceil(w / 0.7)"})]
shapes["cut"] = dict(w="w", h="h")
shapes["clear"] = dict(front="w / 2")
shapes["moving"] = [dict(id="leaf", kind="hinge", axis=[0, 1, 0], each="leaves", at=["i * w / leaves", 0, 0.03], open="i % 2 == 0 ? -85 : 85", seconds=0.8), dict(id="roll", kind="track", axis=[1, 0, 0], each=3, at=[0, "i * 0.4 + 0.2", 0], start="i * 0.4 + 0.2", span=0.4, path=[[0, 0, 0], [0, "h", 0], [0, "h + 0.2", -0.2], [0, "h + 0.2", -2]], open="h", seconds=3, fall=True, hold="w / 2", brake=20, slow="1 + i", drag=0.01, wet="w / 10", pool="h / 4", apart=True), dict(id="folds", kind="fold", axis=[0, 1, 0], each=4, at=["i * 0.2", 0, 0], width=0.2, open=80, seconds=1), dict(id="steps", kind="track", level=True, loop=True, axis=[1, 0, 0], each=3, at=[0, 0, 0], start="i * 0.4", span=0.4, path=[[0, 0, 0], [0, "h", -1]], open=0.4, seconds=0.8, on="leaf", sway=True, **{"with": "roll"})]
shapes["lights"] = [dict(at=[0, "h", 0], lumens=800, kelvin=2700, count=2, when="i == 0 || w > 1"), dict(at=["i * 0.3", 1, 0], lumens=300, kelvin=3000, cone=60, count=6, moves="roll")]
shapes["anchors"] = [dict(id="seat", kind="sit", count="leaves", at=["(i + 0.5) * w / n", 0.4, 0], face="i * 90")]
shapes["facts"] = [dict(id="leaves", **{"is": "leaves"}, unit="count")]

path = os.path.join(ROOT, "reference", "golden.json")
gold = json.load(open(path, encoding="utf8"))
gold = {k: gold[k] for k in ("what", "formulas", "builds")}
gold["shapes"], gold["details"] = [], []
for chosen, seed in (({}, 0), ({"w": 3.1, "h": 0.4, "skin": "walnut#804020"}, 42)):
    parts = R.build(shapes, chosen, seed)
    gold["shapes"].append(near(dict(recipe=shapes, chosen=chosen, seed=seed, extra={}, parts=parts, bounds=R.bounds(parts), triangles=[[R.triangles(p, l) for l in range(3)] for p in parts])))
    gold["details"].append(near(dict(recipe=shapes, chosen=chosen, seed=seed, extra={}, details=R.details(shapes, chosen, seed))))
outlines = [([[-1, 0], [1, 0], [1, 2, 0, 1], [-1, 2]], True), ([[-1, -0.5, 0.5], [1, -0.5, 0.5], [1, 0.5, 0.5], [-1, 0.5, 0.5]], True), ([[0, 0], [0.4, 0, 0.1, -0.05], [0.3, 0.5, 0.2], [0, 0.6]], False), ([[0, 0, 0, -0.1], [1, 0], [1, 1, 9], [0, 1]], True)]
gold["outlines"] = [near(dict(points=p, level=l, closed=c, flat=R.flat(p, l, c))) for p, c in outlines for l in range(3)]
gold["paths"] = [near(dict(path=p, bend=b, level=l, bent=R.bent(p, b, l))) for p, b in (([[0, 0, 0], [1, 0, 0], [1, 1, 0], [1, 1, 2]], 0.2), ([[0, 0, 0], [1, 0, 0], [1, 1, 0.5], [0, 1, 0], [0, 0, 0]], 0.7)) for l in (0, 1)]
json.dump(gold, open(path, "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
print("golden.json:", {k: len(v) for k, v in gold.items() if isinstance(v, list)})
