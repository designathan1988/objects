"""Photographs of the real thing, before the first line is written, for a whole family at once. They are only looked at: they stay in sheets/work,
which git does not keep, and nothing of them goes into the game.
Search by the name of a real building or make ("Karnak hypostyle column capital"), never by the plain word ("Egyptian column"): the plain word brings anything.
Usage: python3 tools/photos.py id "what to search for" [id "..."] ...      or a file with one `id: search` a line
Puts them in sheets/work/photos/<id>/, with where they come from in from.txt, and lays them side by side in sheets/work/photos/<id>.jpg."""
import glob, io, os, re, subprocess, sys, urllib.parse
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOLDER, MANY = os.path.join(HERE, "sheets", "work", "photos"), 6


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


if __name__ == "__main__":
    args = sys.argv[1:]
    jobs = [[s.strip() for s in line.split(":", 1)] for line in open(args[0], encoding="utf-8") if ":" in line] if len(args) == 1 else list(zip(args[::2], args[1::2]))
    with ThreadPoolExecutor(6) as pool:
        for told in pool.map(fetch, jobs):
            print(told)
