"""Photographs of the real thing, before the first line is written, for a whole family at once. They are only looked at: they stay in sheets/work,
which git does not keep, and nothing of them goes into the game.
Search by the name of a real building or make ("Karnak hypostyle column capital"), never by the plain word ("Egyptian column"): the plain word brings anything.
Usage: python3 tools/photos.py id "what to search for" [id "..."] ...      or a file with one `id: search` a line
       python3 tools/photos.py --chosen [ids]      the photographs already chosen for the second list (reference/photographs.json), into sheets/work/refs/<id>/ in their order
       python3 tools/photos.py --keep id folder/1 folder/3 ...      chooses: copies them there and notes where they come from
Short searches of two or three words find most; long ones come back empty.
Puts them in sheets/work/photos/<id>/, with where they come from in from.txt, and lays them side by side in sheets/work/photos/<id>.jpg."""
import glob, io, json, os, re, shutil, subprocess, sys, urllib.parse
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOLDER, MANY = os.path.join(HERE, "sheets", "work", "photos"), 6
REFS, BOOK = os.path.join(HERE, "sheets", "work", "refs"), os.path.join(HERE, "reference", "photographs.json")


def get(url):
    return subprocess.run(["curl", "-sS", "-m", "25", "-f", "-A", "Mozilla/5.0 (X11; Linux x86_64) reference-viewer/1.0", url], capture_output=True).stdout


def fetch(job):
    id, query = job
    page = get("https://www.flickr.com/search/?" + urllib.parse.urlencode(dict(text=query, sort="relevance"))).decode("utf-8", "replace")
    found = list(dict.fromkeys(re.findall(r"live\.staticflickr\.com(?:\\?/)(\d+)(?:\\?/)(\d+)_([0-9a-f]+)", page)))[:MANY]
    folder = os.path.join(FOLDER, id)
    os.makedirs(folder, exist_ok=True)
    for old in glob.glob(os.path.join(folder, "*")):  # the choice too: it was among other pictures
        os.remove(old)
    pictures, kept = [], []
    for url in [f"https://live.staticflickr.com/{a}/{b}_{c}_b.jpg" for a, b, c in found]:
        try:
            im = Image.open(io.BytesIO(get(url))).convert("RGB")
        except OSError:
            continue
        im.thumbnail((1024, 1024))
        pictures.append(im)
        kept.append(url)
        im.save(os.path.join(folder, f"{len(pictures)}.jpg"), quality=88)
    if pictures:
        open(os.path.join(folder, "from.txt"), "w", encoding="utf-8").write("\n".join([query, *kept]) + "\n")
        wide, high = 660, 500
        sheet = Image.new("RGB", (wide * 3, high * ((len(pictures) + 2) // 3)), "#dddddd")
        for k, im in enumerate(pictures):
            small = im.copy()
            small.thumbnail((wide - 8, high - 8))
            sheet.paste(small, (k % 3 * wide + (wide - small.width) // 2, k // 3 * high + (high - small.height) // 2))
        for k in range(len(pictures)):
            ImageDraw.Draw(sheet).text((k % 3 * wide + 12, k // 3 * high + 8), str(k + 1), fill="white", stroke_fill="black", stroke_width=3, font_size=34)
        sheet.save(os.path.join(FOLDER, id + ".jpg"), quality=85)
    return f"{id}: {len(pictures)} photographs of {query!r}"


def chosen(ids):
    """What docs/REVIEW.md speaks of, brought again. A photograph without an address is named with the words it was found by."""
    book = json.load(open(BOOK, encoding="utf-8"))
    jobs = [(i, k, p) for i, list_ in book.items() if not ids or i in ids for k, p in enumerate(list_, 1)]

    def one(job):
        i, k, p = job
        out = os.path.join(REFS, i, f"{k}.jpg")
        if os.path.exists(out):
            return None
        try:
            im = Image.open(io.BytesIO(get(p["url"]))).convert("RGB") if p["url"] else None
        except OSError:
            im = None
        if im is None:
            return f"{i} {k}: not there; it was found by {p['words']!r}"
        os.makedirs(os.path.dirname(out), exist_ok=True)
        im.thumbnail((1024, 1024))
        im.save(out, quality=88)
    with ThreadPoolExecutor(6) as pool:
        lost = [t for t in pool.map(one, jobs) if t]
    print("\n".join(lost + [f"{len(jobs) - len(lost)} of {len(jobs)} photographs are in sheets/work/refs"]))


def keep(id, picks):
    book, folder = json.load(open(BOOK, encoding="utf-8")), os.path.join(REFS, id)
    shutil.rmtree(folder, ignore_errors=True)
    os.makedirs(folder)
    book[id] = []
    for k, pick in enumerate(picks, 1):
        name, n = pick.split("/")
        shutil.copy(os.path.join(FOLDER, name, n + ".jpg"), os.path.join(folder, f"{k}.jpg"))
        lines = open(os.path.join(FOLDER, name, "from.txt"), encoding="utf-8").read().split("\n")
        book[id].append(dict(words=lines[0], url=lines[int(n)]))
    json.dump(book, open(BOOK, "w", encoding="utf-8"), indent=0, ensure_ascii=False)
    print(id, len(picks), "kept; write in docs/REVIEW.md what to see in each")


if __name__ == "__main__":
    args = sys.argv[1:]
    if args[:1] == ["--chosen"]:
        sys.exit(chosen(args[1:]))
    if args[:1] == ["--keep"]:
        sys.exit(keep(args[1], args[2:]))
    jobs = [[s.strip() for s in line.split(":", 1)] for line in open(args[0], encoding="utf-8") if ":" in line] if len(args) == 1 else list(zip(args[::2], args[1::2]))
    with ThreadPoolExecutor(6) as pool:
        for told in pool.map(fetch, jobs):
            print(told)
