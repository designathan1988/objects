"""Gathers what the studio page loads into dist/page, with its index at the root, ready for any plain web host.
Recipes go in some files for each kind and the pictures of the list on one sheet for each group; only the textures some recipe can use go along.
Usage: python tools/pack_page.py"""
import json, os, shutil
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT, SIDE, COLUMNS = os.path.join(ROOT, "dist", "page"), 184, 6  # twice the 92 px of a card
at = lambda *p: os.path.join(ROOT, *p)
out = lambda *p: os.path.join(OUT, *p)

shutil.rmtree(OUT, ignore_errors=True)
for folder in ("objects/recipes", "objects/sheets", "objects/textures"):
    os.makedirs(out(folder))
html = open(at("studio", "index.html"), encoding="utf8").read()
open(out("index.html"), "w", encoding="utf8").write(html.replace('"./style.css"', '"./studio/style.css"').replace('"./vendor/', '"./studio/vendor/').replace('"./js/app.js"', '"./studio/js/app.js"'))
shutil.copy(at("recipe.js"), OUT)
for folder in ("studio/js", "studio/vendor", "studio/skies"):
    shutil.copytree(at(folder), out(folder))
os.remove(out("studio", "js", "shots.js"))  # the photographer stays at home
shutil.copy(at("studio/style.css"), out("studio/style.css"))
shutil.copy(at("objects/materials.json"), out("objects/materials.json"))

index, groups, cards, bundles = json.load(open(at("objects/index.json"), encoding="utf8")), {}, set(), {}
for o in index["objects"]:
    groups.setdefault(o["group"], []).append(o)
for group, objects in groups.items():
    rows, texts = -(-len(objects) // COLUMNS), {}
    sheet = Image.new("RGBA", (SIDE * COLUMNS, SIDE * rows))
    for k, o in enumerate(objects):
        texts[o["id"]] = open(at(o["path"]), encoding="utf8").read()
        cards |= {p["picture"] for part in ("parts", "corner", "end") for p in json.loads(texts[o["id"]]).get(part) or [] if "picture" in p}
        sheet.paste(Image.open(at(o["picture"])).convert("RGBA").resize((SIDE, SIDE), Image.LANCZOS), (k % COLUMNS * SIDE, k // COLUMNS * SIDE))
        o["picture"] = f"objects/sheets/{group}.webp#{k},{COLUMNS},{rows}"
    kind, weight = group.split(".")[0], sum(map(len, texts.values()))  # small groups of a kind share a file: a host may take 512 files at most
    bins = bundles.setdefault(kind, []); home = next((b for b in bins if b[0] + weight < 900_000), None)
    if home is None:
        bins.append(home := [0, {}])
    home[0] += weight; home[1].update(texts)
    sheet.save(out("objects", "sheets", f"{group}.webp"), quality=86, method=4)
for kind, bins in bundles.items():
    for k, (_, texts) in enumerate(bins):
        json.dump(texts, open(out("objects", "recipes", f"{kind}_{k}.json"), "w", encoding="utf8"), ensure_ascii=False, indent=0)
        for o in index["objects"]:
            if o["id"] in texts:
                o["path"] = f"objects/recipes/{kind}_{k}.json#{o['id']}"
json.dump(index, open(out("objects/index.json"), "w", encoding="utf8"), ensure_ascii=False, indent=0)

book = open(at("objects/materials.json"), encoding="utf8").read()
for name in sorted(os.listdir(at("objects/textures"))):
    if name[5:-4] in cards if name.startswith("card_") else f"textures/{name}" in book:
        shutil.copy(at("objects/textures", name), out("objects/textures", name))
        if name.endswith(".jpg") and os.path.getsize(out("objects/textures", name)) > 250_000:  # over a network, half the weight for a loss nobody sees
            Image.open(at("objects/textures", name)).save(out("objects/textures", name), quality=80, optimize=True, progressive=False)
files = [os.path.join(p, f) for p, _, fs in os.walk(OUT) for f in fs]
print(len(files), "files,", round(sum(os.path.getsize(f) for f in files) / 1e6, 1), "MB in dist/page")
assert len(files) <= 512, "more files than the host takes in one page"
