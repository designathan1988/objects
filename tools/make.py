"""From the family's file to a verdict and a picture, in one go. It does again only what changed.
Usage: python3 tools/make.py <family.py> [--only id,id] [--all]      writes; checks and draws those whose recipe changed since the last time (--all: every one)
       ... --ways      also its back, its smallest, its largest, opened, and each of its options
       ... --done      also what the catalogue shows (objects/pictures)
Look at sheets/work/make/<id>.png, one by one: the object, large, beside the photograph chosen in sheets/work/photos/<id>/ (the first, or pick.txt)."""
import contextlib, glob, hashlib, json, multiprocessing, os, re, subprocess, sys, tempfile, time, urllib.request
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [HERE, os.path.join(HERE, "tools")]
OUT, NOTE, PROVED = os.path.join(HERE, "sheets", "work", "make"), os.path.join(tempfile.gettempdir(), "city_desk.json"), os.path.join(HERE, "sheets", "work", "proved.json")
RUN = {"path": [[-1.9, 0], [1.9, 0]]}


@contextlib.contextmanager
def alone(name, seats=1):
    """One at a time, or as many as there are seats: several people may work on this machine at once."""
    try:
        import fcntl
    except ImportError:  # Windows: there, one at a time by agreement
        yield
        return
    files = [open(os.path.join(tempfile.gettempdir(), f"city_{name}_{k}.lock"), "w") for k in range(seats)]
    while True:
        for f in files:
            with contextlib.suppress(BlockingIOError):
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                yield
                for g in files:
                    g.close()
                return
        time.sleep(0.2)


def ask(jobs):
    """The desk draws them; it is called to work if nobody is there."""
    def send():
        port = json.load(open(NOTE))["port"]
        return json.load(urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{port}/draw", json.dumps(jobs).encode()), timeout=1200))
    try:
        return send()
    except (OSError, ValueError):
        pass
    with alone("desk"):
        with contextlib.suppress(OSError, ValueError):
            return send()  # somebody else has called it meanwhile
        if os.path.exists(NOTE):
            os.remove(NOTE)
        subprocess.Popen(["node", os.path.join(HERE, "tools", "desk.mjs")], cwd=HERE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        for _ in range(120):
            time.sleep(0.25)
            if os.path.exists(NOTE):
                time.sleep(0.1)
                return send()
        raise SystemExit("the desk does not answer: node tools/desk.mjs")


def question(job):
    """One question about one recipe, in a process of its own: the same checks as check_objects.py, extremes.py and idle.py."""
    kind, path = job
    import fast  # noqa: F401  the same answers, sooner
    import check_objects as C, extremes, idle
    recipe, faults = json.load(open(path, encoding="utf-8")), []
    materials = {m["name"]: m for m in json.load(open(os.path.join(HERE, "objects", "materials.json"), encoding="utf-8"))["materials"]}
    if kind == "idle controls":
        try:
            faults = [f"{recipe['id']}: {q}" for q in idle.idle(recipe)]
        except C.R.RecipeError as fault:  # it cannot even be built: the contract says where
            faults = [f"{recipe['id']}: {fault}"]
    else:
        C.sets, usual = (extremes.corners if kind == "corners" else C.sets), C.sets
        C.check(recipe, path if kind != "corners" else recipe["id"], materials, faults.append)
        C.sets = usual
    return kind, recipe["id"], faults


def judge(ids, paths):
    """What was proved of a recipe, by the same checkers, is not asked again."""
    code = b"".join(open(os.path.join(HERE, f), "rb").read() for f in ("recipe.py", "check_objects.py", "reference/rules.json", "tools/extremes.py", "tools/idle.py", "objects/materials.json", "studio/js/mesh.js"))
    mark = lambda i: hashlib.sha1(code + open(paths[i], "rb").read()).hexdigest()
    proved = json.load(open(PROVED)) if os.path.exists(PROVED) else {}
    left = [i for i in ids if proved.get(i) != mark(i)]
    faults = []
    if left:
        with alone("judge", 2), ProcessPoolExecutor(2, multiprocessing.get_context("spawn")) as pool:  # never a fork: the desk is being asked in a thread, and a forked lock is never let go
            mesher = ThreadPoolExecutor(1).submit(subprocess.run, ["node", "tools/test_mesh.mjs", "recipes", ",".join(left)], cwd=HERE, capture_output=True, text=True)
            for kind, id, found in pool.map(question, [(k, paths[i]) for i in left for k in ("contract", "corners", "idle controls")]):
                faults += [(id, f"{kind}: {f}") for f in found]
            faults += [("mesher", line) for line in (mesher.result().stdout + mesher.result().stderr).split("\n") if line.strip() and not re.search(r"no fault|objects, \d+ fault", line)]
        if not any(i == "mesher" for i, _ in faults):
            with alone("proved"):
                proved = json.load(open(PROVED)) if os.path.exists(PROVED) else {}
                proved.update({i: mark(i) for i in left if not any(k == i for k, _ in faults)})
                with open(PROVED + ".new", "w") as f:
                    json.dump(proved, f)
                os.replace(PROVED + ".new", PROVED)
    return left, faults


def looks():
    out = {}
    for f in [os.path.join(HERE, "tools", "families", "looks.json"), *glob.glob(os.path.join(HERE, "tools", "families", "looks", "*.json"))]:
        out.update(json.load(open(f, encoding="utf-8")))
    return out


# Where one level gives way to the next an object is as large as 3 m look at 12 m, and at 40 m: on a screen 1080 high that is this many points.
GIVES_WAY = {"medium": (1, 200), "far": (2, 60)}


def far_enough(id):
    """Near against medium and far, each at the size at which it takes over: the same outline, the same tone, and nothing that jumps to the eye."""
    import numpy as np
    from PIL import Image
    out = []
    for (name, (level, _)), share, most, jumps in zip(GIVES_WAY.items(), (0.2, 0.42), (18, 30), (0.2, 0.45)):
        (a, A), (b, B) = [(p[:, :, 3] > 127, p[:, :, :3] * (p[:, :, 3:] / 255) + 128 * (1 - p[:, :, 3:] / 255)) for p in
                          (np.asarray(Image.open(os.path.join(OUT, "levels", f"{id}_{name}_{k}.png")).convert("RGBA"), float) for k in (0, level))]
        either = max((a | b).sum(), 1)
        apart, moved = 1 - (a & b).sum() / either, float(np.linalg.norm(A[a].mean(0) - B[b].mean(0))) if a.any() and b.any() else 0
        soft = lambda c: sum(np.roll(c, (i, j), (0, 1)) for i in (-1, 0, 1) for j in (-1, 0, 1)) / 9
        jump = float((np.linalg.norm(soft(A) - soft(B), axis=2) > 45)[a | b].sum() / either)
        if apart > share or moved > most or jump > jumps:
            out.append(f"{name}: outline {apart:.2f} apart ({share} at most), tone {moved:.0f} ({most} at most), {jump:.2f} of it another colour ({jumps} at most)")
    return out


def beside(id):
    """The photograph beside the object, at the same height."""
    from PIL import Image
    folder, file = os.path.join(HERE, "sheets", "work", "photos", id), os.path.join(OUT, id + ".png")
    pick, given = os.path.join(folder, "pick.txt"), os.path.join(HERE, "sheets", "work", "refs", id)
    if os.path.isdir(given):  # chosen by the coordinator: these count
        folder, pick = given, ""
    elif os.path.isdir(folder) and not os.path.exists(pick):
        return " (NO PHOTOGRAPH CHOSEN: look at sheets/work/photos/" + id + ".jpg and write the number of one that shows this very thing in pick.txt, or search again)"
    photo = os.path.join(folder, (open(pick).read().strip() if pick and os.path.exists(pick) else "1") + ".jpg")
    if os.path.exists(photo):
        a, b = Image.open(file).convert("RGB"), Image.open(photo).convert("RGB")
        b = b.resize((min(900, b.width * a.height // b.height), a.height) if b.width * a.height // b.height <= 900 else (900, b.height * 900 // b.width))
        both = Image.new("RGB", (a.width + b.width + 10, a.height), "white")
        both.paste(a, (0, 0))
        both.paste(b, (a.width + 10, 0))
        both.save(file)
        return ""
    return " (NO PHOTOGRAPH)"


def ways(recipe, look):
    """What else has to be seen of it."""
    span = [p for p in recipe["params"] if p["type"] == "length" and "handle" in p and not isinstance(p["min"], str) and not isinstance(p["max"], str)]
    shot = look.get("shot", {})
    yield "close", {}, dict(zoom=3.4, rich=True)  # where it has most to see: a column's capital, not its shaft
    yield "from below", {}, dict(zoom=3.4, rich=True, azimuth=shot.get("azimuth", 34) - 50, **{"raise": -14})
    yield "medium", {}, dict(level=1)  # as large as the near view, where nobody will see it so large: whatever is black, turned over or missing shows
    yield "far", {}, dict(level=2)
    yield "back", {}, dict(azimuth=(look.get("shot", {}).get("azimuth", 34) + 180))
    yield "smallest", {p["id"]: p["min"] for p in span}, {}
    yield "largest", {p["id"]: p["max"] for p in span}, {}
    if recipe["place"] == "run":
        yield "corners", {}, dict(path=[[-1.6, -1.4], [-1.6, 0.6], [1.2, 0.6], [2.0, -0.8]], **{"raise": 26})
    if recipe.get("moving"):
        yield "open", {}, dict(open={m["id"]: 0.12 if m.get("loop") else 0.8 for m in recipe["moving"]})
    for p in recipe["params"]:
        if p["type"] == "choice":
            for o in p["options"]:
                if o["id"] != look.get("values", {}).get(p["id"], p["default"]):
                    yield f"{p['id']}={o['id']}", {p["id"]: o["id"]}, {}
        elif p["type"] == "switch":
            yield f"{p['id']}={not p['default']}", {p["id"]: not p["default"]}, {}


def main(args):
    start, only = time.time(), args[args.index("--only") + 1].split(",") if "--only" in args else None
    file = next(a for a in args if not a.startswith("--") and a != ",".join(only or []))
    path = os.path.join(HERE, "tools", "families", os.path.basename(file).removesuffix(".py") + ".py")
    text = open(path, encoding="utf-8").read()
    listed = {line.split(";")[0] for line in open(os.path.join(HERE, "reference", "objects.csv"), encoding="utf-8-sig")}
    ids = [i for i in dict.fromkeys(re.findall(r'(?m)(?:^\w+ = \w+|recipe)\(\s*"(\w+)"', text)) if i in listed]
    known = {o["id"]: o["path"] for o in json.load(open(os.path.join(HERE, "objects", "index.json"), encoding="utf-8"))["objects"]}
    read = lambda i, book: open(os.path.join(HERE, book[i]), "rb").read() if i in book and os.path.exists(os.path.join(HERE, book[i])) else None
    before = {i: read(i, known) for i in ids}
    done = subprocess.run([sys.executable, path], cwd=HERE, capture_output=True, text=True)
    if done.returncode or "recipes written" not in done.stdout:
        return print("\n".join((done.stdout + done.stderr).strip().split("\n")[-6:]) or "nothing was written")
    if "left alone" in done.stdout:
        print(done.stdout.strip())
    with alone("index"):
        subprocess.run([sys.executable, "tools/build_index.py"], cwd=HERE, capture_output=True)
    known = {o["id"]: o["path"] for o in json.load(open(os.path.join(HERE, "objects", "index.json"), encoding="utf-8"))["objects"]}
    missing = [i for i in ids if i not in known]
    ids = [i for i in ids if i in known and (i in only if only else "--all" in args or read(i, known) != before[i] or not os.path.exists(os.path.join(OUT, i + ".png")))]
    if missing:
        print("not saved:", ", ".join(missing))
    if not ids:
        return print("nothing changed")
    paths, look = {i: os.path.join(HERE, known[i]) for i in ids}, looks()
    recipes = {i: json.load(open(paths[i], encoding="utf-8")) for i in ids}
    base = lambda i: {**(RUN if recipes[i]["place"] == "run" else {}), "azimuth": 34, "raise": 18, "margin": 1.06, "seed": 3, **look.get(i, {}).get("shot", {})}
    jobs = [dict(id=i, values=look.get(i, {}).get("values", {}), o={**base(i), "width": 1400, "height": 1050, "samples": 6}, out=os.path.join(OUT, i + ".png")) for i in ids]
    jobs += [dict(id=i, o={**(RUN if recipes[i]["place"] == "run" else {}), "width": side, "height": side, "clear": True, "samples": 6, "azimuth": 36, "raise": 20, "margin": 1.05, "level": k}, out=os.path.join(OUT, "levels", f"{i}_{name}_{k}.png")) for i in ids for name, (level, side) in GIVES_WAY.items() for k in (0, level)]
    others = {i: list(ways(recipes[i], look.get(i, {})))[:14] for i in ids} if "--ways" in args else {}
    jobs += [dict(id=i, values={**look.get(i, {}).get("values", {}), **v}, o={**base(i), "width": 800, "height": 600, "samples": 4, **o}, out=os.path.join(OUT, "ways", f"{i}_{k}.png")) for i, ws in others.items() for k, (_, v, o) in enumerate(ws)]
    if "--done" in args:
        done_ = subprocess.Popen(["node", "tools/pictures.mjs", *ids], cwd=HERE, stdout=subprocess.DEVNULL)
    drawn = ThreadPoolExecutor(1).submit(ask, jobs)
    asked, faults = judge(ids, paths)
    told = drawn.result()
    slow = {line.split(":")[0]: line.split(": ", 1)[1] for line in subprocess.run(["node", "tools/speed.mjs", *ids], cwd=HERE, capture_output=True, text=True).stdout.split("\n") if "TOO SLOW" in line}
    if "--done" in args:
        done_.wait()
    for i in ids:
        mine = [f for k, f in faults if k == i] + [t["fault"] for t in told if t["id"] == i and "fault" in t]
        mine += [slow[i] + ": say a long sum once, in the recipe's own `let`, not in every point and copy"] if i in slow else []
        mine += far_enough(i) if not any("fault" in t for t in told if t["id"] == i) else []
        main_ = next(t for t in told if t["out"].endswith(f"make/{i}.png"))
        print(f"{i}: {main_.get('parts')} parts, {main_.get('triangles')} triangles{beside(i) if 'fault' not in main_ else ''}: " + ("ok" if not mine else ""))
        for f in mine[:6]:
            print("   ", f[:300])
        if i in others:
            from PIL import Image, ImageDraw
            tiles, wide = [Image.open(os.path.join(OUT, "ways", f"{i}_{k}.png")).convert("RGB") for k in range(len(others[i]))], 2 if len(others[i]) < 5 else 3
            sheet = Image.new("RGB", (wide * 806, (len(tiles) + wide - 1) // wide * 606), "white")
            for k, (im, (name, _, _)) in enumerate(zip(tiles, others[i])):
                ImageDraw.Draw(im).text((12, 10), name, fill="black", font_size=24)
                sheet.paste(im, (k % wide * 806, k // wide * 606))
            sheet.save(os.path.join(OUT, i + "_ways.jpg"), quality=90)
    for f in [f for k, f in faults if k == "mesher"][:8]:
        print("mesher:", f[:300])
    print(f"{len(ids)} drawn, {len(asked)} checked, {time.time() - start:.1f} s. Look: sheets/work/make/")


if __name__ == "__main__":
    main(sys.argv[1:])
