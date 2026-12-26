"""The catalogue as a page: every object of the list in its category, with its picture and whether it is done.
Usage: python3 tools/make_gallery.py      writes dist/gallery and prints which of its files are new since dist/gallery/sent.json
       python3 tools/make_gallery.py --sent      remembers that what is there now is online
gallery/state.json says what no file can tell: `redo` (id: why) `review` (made, but not yet looked at again alone)
and `approved`: what is ready of the second list (phase 5 and on); the rest of it stays "in production", even with a recipe."""
import base64, csv, datetime, hashlib, json, os, shutil, sys
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import recipe as R
from build_index import GROUPS

OUT, KINDS = os.path.join(ROOT, "dist", "gallery"), {"city": "Cidade", "build": "Construção", "interior": "Interior", "nature": "Natureza"}
mark = lambda path: hashlib.sha1(open(path, "rb").read()).hexdigest()[:10]
metres = lambda v: f"{v:.2f}".replace(".", ",")


def told(o, path):
    """What a recipe says of itself: its size as it comes, its controls, what moves."""
    r = json.load(open(os.path.join(ROOT, path), encoding="utf8"))
    try:
        box = R.details(r, {}, 0, {"len": 3} if r["place"] == "run" else None)["box"]
        size = [metres(v) for v in box]
    except (R.RecipeError, KeyError, TypeError):
        size = []
    moves = ", ".join(dict.fromkeys(m["name"]["pt"] for m in r.get("moving", []) if "name" in m and "with" not in m))
    return dict(pt=r["name"]["pt"], en=r["name"]["en"], size=size, changes=[p["name"]["pt"] for p in r["params"]], moves=moves, light=bool(r.get("lights")))


def main(sent):
    small_ones = os.path.join(ROOT, "dist", "gallery_pictures")
    for folder in (small_ones, os.path.join(OUT, "img")):
        os.makedirs(folder, exist_ok=True)
    kept = os.path.join(OUT, "sent.json")
    state = json.load(open(os.path.join(ROOT, "gallery", "state.json"), encoding="utf8"))
    made = {o["id"]: o for o in json.load(open(os.path.join(ROOT, "objects", "index.json"), encoding="utf8"))["objects"]}
    objects = []
    for row in csv.DictReader(open(os.path.join(ROOT, "reference", "objects.csv"), encoding="utf-8-sig"), delimiter=";"):
        i, group = row["id"], row["group"]
        o = dict(id=i, pt=row["name_pt"], en="", group=group, where=f"{KINDS[group.split('.')[0]]}, {GROUPS[group]}", state="todo", picture="")
        if i in made and (int(row["phase"]) < 5 or i in state["approved"]):
            o |= told(o, made[i]["path"]) | dict(state="redo" if i in state["redo"] else "review" if i in state["review"] else "done")
            o |= dict(note=state["redo"][i]) if i in state["redo"] else {}
            photo, small = os.path.join(ROOT, "objects", "pictures", i + ".png"), os.path.join(small_ones, i + ".webp")
            if os.path.exists(photo):
                if not os.path.exists(small) or os.path.getmtime(small) < os.path.getmtime(photo):
                    Image.open(photo).save(small, quality=84, method=4)
                o["picture"] = mark(small)[:6]
        objects.append(o)
    kinds = [dict(name=name, groups=[dict(id=g, name=label) for g, label in GROUPS.items() if g.startswith(kind + ".")]) for kind, name in KINDS.items()]
    packs = {}  # one file of pictures for each group, so that an update is a few files and not a thousand
    for o in objects:
        if o["picture"]:
            packs.setdefault(o["group"], {})[o["id"]] = base64.b64encode(open(os.path.join(small_ones, o["id"] + ".webp"), "rb").read()).decode()
    for group, pictures in packs.items():
        with open(os.path.join(OUT, "img", group.replace(".", "-") + ".json"), "w") as f:
            json.dump(pictures, f)
    now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-3)))
    with open(os.path.join(OUT, "catalog.json"), "w", encoding="utf8") as f:
        f.write(f'{{"when": "{now:%d/%m/%Y às %H:%M}", "kinds": {json.dumps(kinds, ensure_ascii=False)},\n"objects": [\n' + ",\n".join(json.dumps(o, ensure_ascii=False) for o in objects) + "\n]}\n")
    for name in ("index.html", "cover.jpg"):
        shutil.copy(os.path.join(ROOT, "gallery", name), OUT)
    files = {os.path.relpath(os.path.join(d, n), OUT): mark(os.path.join(d, n)) for d, _, names in os.walk(OUT) for n in names if n != "sent.json"}
    if sent:
        return json.dump(files, open(kept, "w"))
    before = json.load(open(kept)) if os.path.exists(kept) else {}
    new = sorted(f for f, m in files.items() if before.get(f) != m)
    print(f"{len(objects)} objects, {sum(o['state'] != 'todo' for o in objects)} made, {sum(bool(o['picture']) for o in objects)} with a picture; {len(new)} files to send")
    json.dump(new, open(os.path.join(ROOT, "dist", "gallery_new.json"), "w"))


if __name__ == "__main__":
    main("--sent" in sys.argv)
