"""Holds near against medium and far, each at the size at which it takes over in the game (make.py, GIVES_WAY): the same outline, the same tone,
and nothing that jumps to the eye when the level changes.
Usage: python3 tools/levels.py [id ...]                what is given, or all
       python3 tools/levels.py --part 0 4              the first of four parts of all (an hour's work: run the parts one after another)
Prints what fails, worst last, and writes sheets/work/levels.json. The pictures lie in sheets/work/make/levels/<id>_<level>_<0, 1 or 2>.png."""
import json, os, sys
import make


def main(args):
    index = json.load(open(os.path.join(make.HERE, "objects", "index.json"), encoding="utf-8"))["objects"]
    runs = {o["id"] for o in index if o["place"] == "run"}
    ids = [a for a in args if not a.startswith("--") and not a.isdigit()] or [o["id"] for o in index]
    if "--part" in args:
        part, of = (int(a) for a in args[args.index("--part") + 1:][:2])
        ids = ids[part::of]
    os.makedirs(os.path.join(make.OUT, "levels"), exist_ok=True)
    file = os.path.join(make.HERE, "sheets", "work", "levels.json")
    told = json.load(open(file)) if os.path.exists(file) else {}
    for k in range(0, len(ids), 12):
        some = ids[k:k + 12]
        make.ask([dict(id=i, o={**(make.RUN if i in runs else {}), "width": side, "height": side, "clear": True, "samples": 6, "azimuth": 36, "raise": 20, "margin": 1.05, "level": n},
                       out=os.path.join(make.OUT, "levels", f"{i}_{name}_{n}.png")) for i in some for name, (level, side) in make.GIVES_WAY.items() for n in (0, level)])
        told.update({i: make.far_enough(i) for i in some})
        json.dump(told, open(file, "w"), indent=1)
    bad = {i: told[i] for i in ids if told[i]}
    for i, faults in sorted(bad.items(), key=lambda q: len(q[1])):
        print(i, "; ".join(faults))
    print(len(ids), "objects,", len(bad), "whose levels differ too much" if bad else "no fault")


if __name__ == "__main__":
    main(sys.argv[1:])
