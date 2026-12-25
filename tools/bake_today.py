"""Writes objects/export/today_furniture.json: the game's 73 pieces in the form it reads today. A piece whose recipe exists is baked from it; the
others stay as the game has them. Usage: python tools/bake_today.py"""
import glob, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import recipe as R

today = json.load(open(os.path.join(ROOT, "reference", "today_furniture.json"), encoding="utf8"))
book = {m["name"]: m for m in json.load(open(os.path.join(ROOT, "objects", "materials.json"), encoding="utf8"))["materials"]}
made = {}
for path in sorted(glob.glob(os.path.join(ROOT, "objects", "objects", "*", "*.json"))):
    r = json.load(open(path, encoding="utf8"))
    if "today" in r:
        made[r["today"]["kind"]] = r
palette = [dict(name=p["name"], finish=p["finish"], rgb=p["rgb"]) for p in today["palette"]]
for r in made.values():
    main = next((p["default"] for p in r["params"] if p["type"] == "material"), None)
    for name in ([main] if main else []) + [p["material"] for p in R.build(r, r["today"].get("set"), today=True) if p["levels"][0] == 0]:
        if name not in {p["name"] for p in palette}:
            palette.append({k: book[name][k] for k in ("name", "finish", "rgb")})
names = [p["name"] for p in palette]
models = [R.bake(made[m["kind"]], names) if m["kind"] in made else m for m in today["models"]]
out = {**today, "palette": palette, "models": models}
os.makedirs(os.path.join(ROOT, "objects", "export"), exist_ok=True)
json.dump(out, open(os.path.join(ROOT, "objects", "export", "today_furniture.json"), "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
print(f"{len(models)} pieces, {len(made)} baked from recipes ({', '.join(made)}), {len(palette)} colours")
