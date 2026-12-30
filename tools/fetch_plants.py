"""Fetches the photographed leaves of Poly Haven's plants (CC0) into sheets/work/scans/plant_<asset>: colour, alpha, info.json (holder).   Usage: python3 tools/fetch_plants.py asset [asset ...]"""
import json, os, sys, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "asset-fetch"}), timeout=40).read()


for name in sys.argv[1:]:
    folder = os.path.join(ROOT, "sheets", "work", "scans", "plant_" + name)
    os.makedirs(folder, exist_ok=True)
    files, info = json.loads(get(f"https://api.polyhaven.com/files/{name}")), json.loads(get(f"https://api.polyhaven.com/info/{name}"))
    kinds = {k.lower(): v for k, v in files.items() if isinstance(v, dict)}
    got = []
    for want, told in (("colour", ("diffuse", "diff", "col")), ("alpha", ("alpha", "opacity"))):
        for key in [k for k in kinds if any(k.startswith(t) or k.endswith("_" + t) for t in told)]:
            size = next((r for r in ("2k", "1k", "4k") if r in kinds[key]), None)
            form = next((f for f in ("jpg", "png") if size and f in kinds[key][size]), None)
            if form:
                url = kinds[key][size][form]["url"]
                extra = "" if want not in got else "_" + key
                open(os.path.join(folder, f"{want}{extra}.{form}"), "wb").write(get(url))
                got.append(want)
    json.dump(dict(holder=", ".join(info.get("authors", {})), url=f"https://polyhaven.com/a/{name}"), open(os.path.join(folder, "info.json"), "w"))
    print(name, got, [k for k in kinds])
