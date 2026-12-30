"""One picture, quickly: python3 tools/one.py out.png id '{"values":{}, "azimuth":30, ...}' (what is not a value goes to the camera)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make
out, id, o = sys.argv[1], sys.argv[2], json.loads(sys.argv[3] if len(sys.argv) > 3 else "{}")
look = make.looks().get(id, {})
values = {**look.get("values", {}), **o.pop("values", {})}
print(make.ask([dict(id=id, values=values, o={"width": 1300, "height": 1000, "samples": 8, "margin": 1.03, **look.get("shot", {}), **o}, out=os.path.abspath(out))]))
