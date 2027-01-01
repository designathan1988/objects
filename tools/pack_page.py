"""Gathers what the studio page loads into dist/page, with its index at the root, ready for any plain web host.
Recipes go in files of about a megabyte and the pictures of the list on one sheet for each group; only the textures some recipe can use go along, in bundles.
Usage: python tools/pack_page.py"""
import base64, io, json, os, shutil
from concurrent.futures import ProcessPoolExecutor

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
    bins = bundles.setdefault(group.split(".")[0], [])  # recipes of a kind share files of a megabyte at most, for a host may take 512 files; a big one has a file of its own
    for i, text in texts.items():
        home = next((q for q in bins[-3:] if q[0] + len(text) < 1_000_000), None)
        if home is None:
            bins.append(home := [0, {}])
        home[0] += len(text)
        home[1][i] = text
    sheet.save(out("objects", "sheets", f"{group}.webp"), quality=86, method=4)
for kind, bins in bundles.items():
    for k, (_, texts) in enumerate(bins):
        json.dump(texts, open(out("objects", "recipes", f"{kind}_{k}.json"), "w", encoding="utf8"), ensure_ascii=False, indent=0)
        for o in index["objects"]:
            if o["id"] in texts:
                o["path"] = f"objects/recipes/{kind}_{k}.json#{o['id']}"
json.dump(index, open(out("objects/index.json"), "w", encoding="utf8"), ensure_ascii=False, indent=0)

# the pictures: lighter ones than the game's, for a network, and many to a bundle; what belongs together (the colour, the relief and the shade of one material) lies side by side
book, carved, places, bundle, room = open(at("objects/materials.json"), encoding="utf8").read(), {c.replace("~", "") for c in cards if c.startswith("carved_")}, {}, {}, 2_100_000


def light(name):
    """One picture as WebP; what has not changed since the last time is taken from dist/light."""
    kept = at("dist", "light", name + ".webp")
    if os.path.exists(kept) and os.path.getmtime(kept) > max(os.path.getmtime(at("objects/textures", name)), os.path.getmtime(os.path.abspath(__file__))):
        return name, open(kept, "rb").read()
    im, out_ = Image.open(at("objects/textures", name)), io.BytesIO()
    relief = name.endswith("_normal.jpg") or name.startswith("carved_")
    if name.endswith("_orm.jpg") and im.width > 512:
        im = im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
    im.save(out_, "WEBP", quality=90 if relief else 82, method=4, alpha_quality=100, exact=True)
    open(kept, "wb").write(out_.getvalue())
    return name, out_.getvalue()


def close():
    global bundle
    if bundle:
        json.dump(bundle, open(out("objects", "textures", f"{number:03d}.json"), "w"), separators=(",", ":"))
        bundle = {}


used = [n for n in sorted(os.listdir(at("objects/textures"))) if (n[5:-4] in cards if n.startswith("card_") else n[:-4] in carved if n.startswith("carved_") else n == "chance.png" or f"textures/{n}" in book)]
number = 0
os.makedirs(at("dist", "light"), exist_ok=True)
with ProcessPoolExecutor(4) as pool:
    for name, data in pool.map(light, used, chunksize=8):
        if sum(map(len, bundle.values())) + len(data) * 4 // 3 > room and not name.endswith(("_normal.jpg", "_orm.jpg")):
            close()
            number += 1
        places[f"textures/{name}"] = f"textures/{number:03d}.json"
        bundle[f"textures/{name}"] = base64.b64encode(data).decode()
close()
number += 1
for name in used:  # what the swatches of the panel show
    if name.endswith("_colour.jpg"):
        small = io.BytesIO()
        Image.open(at("objects/textures", name)).convert("RGB").resize((96, 96), Image.LANCZOS).save(small, "WEBP", quality=80, method=4)
        places[f"small/textures/{name}"] = f"textures/{number:03d}.json"
        bundle[f"small/textures/{name}"] = base64.b64encode(small.getvalue()).decode()
close()
page = open(out("index.html"), encoding="utf8").read()
assert "<script" in page
open(out("index.html"), "w", encoding="utf8").write(page.replace("<script", f"<script>globalThis.TEXTURES = {json.dumps(places, separators=(',', ':'))}; globalThis.SURFACE = {json.dumps(open(at('addons/objects/shaders/surface.gdshaderinc'), encoding='utf8').read())}</script>\n<script", 1))
files = [os.path.join(p, f) for p, _, fs in os.walk(OUT) for f in fs]
print(len(files), "files,", round(sum(os.path.getsize(f) for f in files) / 1e6, 1), "MB in dist/page")
assert len(files) <= 512, "more files than the host takes in one page"
