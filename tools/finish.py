"""Everything a family of objects has to pass, in one go and as short as it can be told: only what is wrong is printed.
Usage: python3 tools/finish.py <family.py> [...]              writes them and asks every question that needs no picture: seconds
       python3 tools/finish.py <family.py> [...] --look       then the pictures: levels, the sheet of all, near-medium-far of what stands out
       ... --only id,id   for some of them"""
import contextlib, glob, json, os, re, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
try:
    import fcntl
except ImportError:
    fcntl = None
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEATS = 2  # so many at once may draw


@contextlib.contextmanager
def held(*names):
    """Waits for one of the locks."""
    files = [open(n, "w") for n in names]
    while fcntl:
        for f in files:
            with contextlib.suppress(BlockingIOError):
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                yield
                return
        time.sleep(0.5)
    yield


def run(*command, keep=lambda line: True):
    done = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
    lines = [line for line in (done.stdout + done.stderr).split("\n") if line.strip() and keep(line)]
    return done.returncode, lines


def tell(title, lines, most=14):
    print(f"{title}: " + ("ok" if not lines else ""))
    for line in lines[:most]:
        print("   ", line[:330])
    if len(lines) > most:
        print(f"    and {len(lines) - most} more")


def writer(path):
    """The file that writes a family: itself, or the one that gathers it (doors.py saves what doors2.py holds)."""
    text = open(path, encoding="utf-8").read()
    if re.search(r"^\s*(?:save|keep)\(", text, re.M):
        return path
    name = os.path.basename(path)[:-3]
    for other in sorted(glob.glob(os.path.join(ROOT, "tools", "families", "*.py"))):
        if other != path and re.search(rf"\bimport\b.*\b{name}\b|\bfrom {name}\b", open(other, encoding="utf-8").read()):
            found = writer(other)
            if found:
                return found
    return None


def main(args):
    look, only = "--look" in args, args[args.index("--only") + 1].split(",") if "--only" in args else None
    files = [a if a.endswith(".py") else a + ".py" for a in args if not a.startswith("--") and a != ",".join(only or [])]
    ids = []
    for f in files:
        path = os.path.join(ROOT, "tools", "families", os.path.basename(f))
        code, lines = run(sys.executable, writer(path) or path)
        if code or not any("recipes written" in l for l in lines):
            return tell(f, lines[-6:] or ["nothing was written: no family file saves it"])
        if any("left alone" in l for l in lines):
            tell(f, [l for l in lines if "left alone" in l])
        ids += re.findall(r'(?m)(?:^\w+ = \w+|recipe)\(\s*"(\w+)"', open(path, encoding="utf-8").read())
    index = os.path.join(ROOT, "objects", "index.json")
    with held(os.path.join(ROOT, "tools", "families", ".lock")):
        run(sys.executable, "tools/build_index.py")
    known = {o["id"]: o for o in json.load(open(index, encoding="utf-8"))["objects"]}
    ids = [i for i in dict.fromkeys(ids) if i in known and (not only or i in only)]
    if not ids:
        return print("no object of these files is in the index: is save(...) called for them?")
    some, silent = ",".join(ids), r"no fault|no idle|objects, \d+ fault"
    wrong = lambda line: not re.search(silent, line) and "pictures/" not in line
    with ThreadPoolExecutor(2) as pool:
        asked = {"contract": ("check_objects.py", "objects", "--only", some), "corners": ("tools/extremes.py", "--only", some), "idle controls": ("tools/idle.py", "--only", some)}
        answers = {k: pool.submit(run, sys.executable, *v, keep=wrong) for k, v in asked.items()}
        answers["mesher"] = pool.submit(run, "node", "tools/test_mesh.mjs", "recipes", some, keep=wrong)
        for title, answer in answers.items():
            tell(title, answer.result()[1])
    if not look:
        return print(f"{len(ids)} objects. Next: --look")
    with held(*(os.path.join(tempfile.gettempdir(), f"city_render_{k}.lock") for k in range(SEATS))):
        lines, stand_out = run("node", "tools/levels.mjs", os.path.basename(files[0])[:-3], "1", some)[1], []
        for line in lines:
            m = re.match(r"(\w+)\s+medium ([\d.]+) ([\d.]+)\s+far ([\d.]+) ([\d.]+)", line)
            if m and (float(m[3]) > 18 or float(m[5]) > 30 or float(m[2]) > 0.2 or float(m[4]) > 0.42):
                stand_out.append((m[1], line))
        tell("near, medium and far (tone at most 18 and 30)", [line for _, line in stand_out], 40)
        for group in dict.fromkeys(known[i]["group"] for i in ids):
            mine, name = [i for i in ids if known[i]["group"] == group], f"work/{group.replace('.', '_')}_{os.path.basename(files[0])[:-3]}"
            subprocess.run(["node", "tools/sheets.mjs", "group", group, "8", ",".join(mine)], cwd=ROOT, env={**os.environ, "SHEET": name}, capture_output=True)
            print(f"look at sheets/{name}.jpg")
        if stand_out:
            beside = f"sheets/work/levels_{os.path.basename(files[0])[:-3]}.jpg"
            run("node", "tools/side_by_side.mjs", ",".join(i for i, _ in stand_out[:12]), beside)
            print(f"look at {beside}")


if __name__ == "__main__":
    main(sys.argv[1:])
