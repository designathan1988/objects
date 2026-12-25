"""Gathers what the studio page loads into dist/page, with its index at the root, ready for any plain web host. Usage: python tools/pack_page.py"""
import os, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "dist", "page")
shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT)
html = open(os.path.join(ROOT, "studio", "index.html"), encoding="utf8").read()
open(os.path.join(OUT, "index.html"), "w", encoding="utf8").write(html.replace('"./style.css"', '"./studio/style.css"').replace('"./vendor/', '"./studio/vendor/').replace('"./js/app.js"', '"./studio/js/app.js"'))
shutil.copy(os.path.join(ROOT, "recipe.js"), OUT)
for folder in ("studio/js", "studio/vendor", "studio/skies", "objects/objects", "objects/textures", "objects/pictures"):
    shutil.copytree(os.path.join(ROOT, folder), os.path.join(OUT, folder))
for name in ("studio/style.css", "objects/materials.json", "objects/index.json"):
    shutil.copy(os.path.join(ROOT, name), os.path.join(OUT, name))
os.remove(os.path.join(OUT, "studio", "js", "shots.js"))  # the photographer stays at home
files = [os.path.join(p, f) for p, _, fs in os.walk(OUT) for f in fs]
print(len(files), "files,", round(sum(os.path.getsize(f) for f in files) / 1e6, 1), "MB in dist/page")
