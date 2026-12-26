"""Enters objects into the catalogue once they were LOOKED AT (tools/look.py) and hold beside their photograph, near, from below, in every option and at three distances.
Usage: python3 tools/accept.py id ...      a minute or some for a large recipe: run it in the background
Notes them in gallery/state.json (`approved`), draws their list picture, runs the checks on them, makes the catalogue. Then: update the catalogue page with the files named in dist/gallery_new.json, and
`python3 tools/make_gallery.py --sent`; commit; show the owner the picture beside the photograph. `--back id ...` takes an approval back."""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main(args):
    back, ids = "--back" in args, [a for a in args if a != "--back"]
    path = os.path.join(HERE, "gallery", "state.json")
    state = json.load(open(path))
    state["approved"] = [i for i in state["approved"] if i not in ids] if back else state["approved"] + [i for i in ids if i not in state["approved"]]
    json.dump(state, open(path, "w"), indent=1)
    if not back:
        some, python = ",".join(ids), sys.executable
        work = [subprocess.Popen(c, cwd=HERE, stdout=subprocess.PIPE, text=True) for c in (["node", "tools/pictures.mjs", *ids], [python, "tools/extremes.py", "--only", some], [python, "tools/idle.py", "--only", some], [python, "check_objects.py", "objects", "--only", some], ["node", "tools/speed.mjs", *ids])]
        for w in work:
            print((w.communicate()[0].strip().split("\n") or [""])[-1][:200], "" if w.returncode == 0 else "   LOOK: it did not end well", flush=True)
    subprocess.run([sys.executable, "tools/make_gallery.py"], cwd=HERE)
    print("to send:", open(os.path.join(HERE, "dist", "gallery_new.json")).read())


if __name__ == "__main__":
    main(sys.argv[1:])
