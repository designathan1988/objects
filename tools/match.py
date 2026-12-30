"""The object drawn from the very place the photographer stood, beside the photograph, at the photograph's own size.
Usage: python3 tools/match.py id[:view] ...      wants reference/sheets/<id>.json with a `camera` (tools/measure.py). Writes sheets/work/look/<id>_match<k>.png"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make
from look import OUT, beside
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main(args):
    os.makedirs(OUT, exist_ok=True)
    jobs, after = [], []
    for a in args:
        id, _, n = a.partition(":")
        for k, view in enumerate(json.load(open(os.path.join(ROOT, "reference", "sheets", id + ".json"), encoding="utf8"))["views"]):
            if "camera" not in view or n and int(n) != k + 1:
                continue
            w, h = view["camera"]["size"]
            high = 960
            out = os.path.join(OUT, f"{id}_match{k + 1}.png")
            jobs.append(dict(id=id, values=view.get("form", {}), o={"width": round(w * high / h), "height": high, "samples": 6, "mood": view.get("mood", "day"), "camera": view["camera"]}, out=out))
            after.append((out, os.path.join(ROOT, "sheets", "work", "refs", id, view["photo"])))
    for told, (out, photograph) in zip(make.ask(jobs), after):
        print({k: v for k, v in told.items() if k != "out"})
        if not told.get("fault"):
            beside(out, photograph, out, 960)


if __name__ == "__main__":
    main(sys.argv[1:])
