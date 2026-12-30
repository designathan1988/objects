"""The ledger of what was looked at, one by one and large, on the present engine: reference/verdicts.csv.
Usage: python tools/verdict.py ok a b c        good as it is
       python tools/verdict.py redo a "what is wrong"
       python tools/verdict.py left [n]       the next n not looked at that have a new picture, in the order of the game's port"""
import csv, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOK, NOW = os.path.join(ROOT, "reference", "verdicts.csv"), os.path.join(ROOT, "sheets", "work", "now")


def main():
    book = {r["id"]: r for r in csv.DictReader(open(BOOK, encoding="utf8"))} if os.path.exists(BOOK) else {}
    known = [o["id"] for o in json.load(open(os.path.join(ROOT, "objects", "index.json"), encoding="utf8"))["objects"]]
    what, rest = sys.argv[1], sys.argv[2:]
    if what == "left":
        order = open(os.environ["ORDER"]).read().split() if "ORDER" in os.environ else known
        left = [i for i in order if i not in book and os.path.exists(os.path.join(NOW, i + ".jpg"))]
        print(len(book), "judged,", sum(r["verdict"] == "redo" for r in book.values()), "to redo;", " ".join(left[:int(rest[0]) if rest else 16]))
        return
    note = rest.pop() if what == "redo" else ""
    for i in rest:
        assert i in known, i
        book[i] = dict(id=i, verdict=what, note=note)
    with open(BOOK, "w", encoding="utf8", newline="") as f:
        w = csv.DictWriter(f, ["id", "verdict", "note"], lineterminator="\n")
        w.writeheader()
        w.writerows(book[i] for i in sorted(book) if i in known)
    print(len(book), "judged of", len(known))


if __name__ == "__main__":
    main()
