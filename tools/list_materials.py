"""The materials by family, one line each. Usage: python3 tools/list_materials.py [family ...]"""
import collections, json, os, sys

book = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "objects", "materials.json"), encoding="utf8"))["materials"]
kinds = collections.defaultdict(list)
for m in book:
    kinds[m.get("family", "(no family)")].append(m["name"])
for k, names in sorted(kinds.items()):
    if not sys.argv[1:] or k in sys.argv[1:]:
        print(f"{k}: {' '.join(names)}")
