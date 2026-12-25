"""Writes a recipe the way the others are written: a line for each parameter, count and part. Usage: python tools/tidy.py file.json ...
Other tools import `dump`."""
import json, sys

ROWS = ("params", "let", "parts", "corner", "end", "moving", "anchors", "facts", "lights")


def dump(recipe):
    line, out = lambda x: json.dumps(x, ensure_ascii=False), []
    for k, v in recipe.items():
        out.append(f' "{k}": [\n' + ",\n".join("  " + line(x) for x in v) + "\n ]" if k in ROWS and v else f' "{k}": {line(v)}')
    return "{\n" + ",\n".join(out) + "\n}\n"


if __name__ == "__main__":
    for path in sys.argv[1:]:
        text = dump(json.load(open(path, encoding="utf8")))
        open(path, "w", encoding="utf8").write(text)
