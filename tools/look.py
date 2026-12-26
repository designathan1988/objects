"""The coordinator's look at an object, large, always beside the photograph of the real thing at the same height. Alone, a clean new thing looks good.
Usage: python3 tools/look.py id[,zoom] ...      zoom of the near view, 2.6 to 3.4
Writes into sheets/work/look/: <id>_beside1.png (whole, beside photograph 1), <id>_beside2.png (near, beside photograph 2), <id>_near.png, <id>_below.png and <id>_levels.jpg (near, medium, far).
Photographs: sheets/work/refs/<id>/ (`python3 tools/photos.py --chosen id` brings them); what to see in each: docs/REVIEW.md. Open one picture at a time."""
import glob, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make
from PIL import Image
OUT = os.path.join(make.HERE, "sheets", "work", "look")


def beside(ours, photograph, out, high=1000):
    pictures = [Image.open(p).convert("RGB") for p in (ours, photograph)]
    pictures = [p.resize((p.width * high // p.height, high), Image.LANCZOS) for p in pictures]
    sheet = Image.new("RGB", (sum(p.width for p in pictures) + 10, high), "white")
    sheet.paste(pictures[0], (0, 0))
    sheet.paste(pictures[1], (pictures[0].width + 10, 0))
    sheet.save(out)


def main(args):
    os.makedirs(OUT, exist_ok=True)
    looks = make.looks()
    for id, zoom in [(a.split(",") + ["3.2"])[:2] for a in args]:
        look, at = looks.get(id, {}), lambda name: os.path.join(OUT, f"{id}_{name}")
        shot, values = {"width": 1300, "height": 1000, "samples": 8, "margin": 1.03, **look.get("shot", {})}, look.get("values", {})
        near = {**shot, "zoom": float(zoom), "rich": True}
        jobs = [(shot, "whole.png"), (near, "near.png"), ({**near, "azimuth": shot.get("azimuth", 34) - 45, "raise": -12}, "below.png")]
        jobs += [({**shot, "width": 950, "height": 950, "samples": 5, "level": k}, f"level{k}.png") for k in range(3)]
        for _, name in jobs:  # never an old picture taken for a new one
            if os.path.exists(at(name)):
                os.remove(at(name))
        told = make.ask([dict(id=id, values=values, o=o, out=at(name)) for o, name in jobs])
        faults = [t["fault"] for t in told if t.get("fault")]
        print(id, [t.get("triangles") for t in told[3:]], "triangles near, medium, far;", told[0].get("parts"), "parts", *faults[:2], flush=True)
        if faults:
            continue
        for k, name in ((1, "whole.png"), (2, "near.png")):
            for photograph in glob.glob(os.path.join(make.HERE, "sheets", "work", "refs", id, f"{k}.*")):
                beside(at(name), photograph, at(f"beside{k}.png"))
        sheet = Image.new("RGB", (2870, 950), "white")
        for k in range(3):
            sheet.paste(Image.open(at(f"level{k}.png")).convert("RGB"), (k * 960, 0))
            os.remove(at(f"level{k}.png"))
        sheet.save(at("levels.jpg"), quality=90)


if __name__ == "__main__":
    main(sys.argv[1:])
