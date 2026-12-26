"""The same interpreter, quicker: each formula is turned once into Python's own code instead of a tree of small functions. `recipe.py` stays the
one that says what is right; this only hurries the tools that ask it the same things thousands of times.
Import it before the checks. To prove that nothing changed: python3 tools/fast.py      every formula of every recipe, both ways, to the last bit"""
import functools, math, os, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import recipe as R

plain = R.read
SIGNS = [("||",), ("&&",), ("==", "!="), ("<", ">", "<=", ">="), ("+", "-"), ("*", "/", "%")]


def source(text):
    """The formula as an expression of Python. Only what `recipe.read` accepts gets here, and only numbers and calls to our own functions leave."""
    tokens, place, made = [t for m in R.TOKEN.finditer(text.rstrip()) for t in [m.group(1) or m.group(2) or m.group(3)]] + [""], [0], [0]

    def take():
        place[0] += 1
        return tokens[place[0] - 1]

    def choice():
        test = level(0)
        if tokens[place[0]] != "?":
            return test
        take()
        yes = choice()
        take()
        no = choice()
        made[0] += 1
        c, a, b = (f"{k}{made[0]}" for k in ("c_", "a_", "b_"))
        return f"(({c}:={test}),({a}:={yes}),({b}:={no}),{a} if {c} else {b})[3]"  # both sides are always worked out

    def level(k):
        if k == len(SIGNS):
            return one()
        left = level(k + 1)
        while tokens[place[0]] in SIGNS[k]:
            sign, right = take(), level(k + 1)
            if sign in "+-*":
                left = f"({left}{sign}{right})"
            elif sign in "/%":
                left = f"{'share' if sign == '/' else 'rest'}({left},{right})"
            elif sign in ("&&", "||"):
                left = f"{'both' if sign == '&&' else 'either'}({left},{right})"
            else:
                left = f"(1.0 if {left}{sign}{right} else 0.0)"
        return left

    def one():
        t = take()
        if t == "-":
            return f"(-{one()})"
        if t == "!":
            return f"(0.0 if {one()} else 1.0)"
        if t == "(":
            inside = choice()
            take()
            return f"({inside})"
        if t[0].isdigit() or t[0] == ".":
            return repr(float(t))
        if tokens[place[0]] == "(":
            take()
            given = [] if tokens[place[0]] == ")" else [choice()]
            while tokens[place[0]] == ",":
                take()
                given.append(choice())
            take()
            return f"hashed(seed,{given[0]})" if t == "rand" else f"float(F_{t}({','.join(given)}))"
        return repr(math.pi) if t == "pi" else f"float(names[{t!r}])"
    return choice()


def share(a, b):
    if b == 0:
        raise R.RecipeError("divides by nought")
    return a / b


KNOWN = {"share": share, "rest": lambda a, b: a - b * math.floor(share(a, b)), "both": lambda a, b: 1.0 if a and b else 0.0, "either": lambda a, b: 1.0 if a or b else 0.0,
         "hashed": R.hashed, "float": float, "__builtins__": {}, **{f"F_{k}": f for k, f in R.FUNCTIONS.items()}}


@functools.lru_cache(maxsize=262144)
def read(text):
    slow = plain(text)  # it says what is wrong with a formula that cannot be read
    quick = eval(compile("lambda names,seed:" + source(text), "<formula>", "eval"), KNOWN)

    def told(names, seed):
        try:
            return quick(names, seed)
        except Exception:
            return slow(names, seed)  # the same fault, in the words of the one that is right
    return told


R.read = read


def same(path):
    """How many answers were held against each other, and those that differ."""
    import json, random
    recipe, chance, held, wrong = json.load(open(path, encoding="utf-8")), random.Random(path), 0, []
    extra = {"len": 3.0, "turn": 90.0} if recipe["place"] == "run" else {}
    for turn in range(3):
        chosen = {p["id"]: chance.choice([o["id"] for o in p["options"]]) if p["type"] == "choice" else chance.random() < 0.5 if p["type"] == "switch" else chance.uniform(p["min"], p["max"]) for p in recipe["params"] if turn and p["type"] != "material" and not isinstance(p.get("min"), str) and not isinstance(p.get("max"), str)}
        answers = []
        for reader in (plain, read):
            R.read = reader
            try:
                answers.append(repr([R.build(recipe, chosen, 7, extra, w) for w in ("parts", "corner", "end")] + [R.details(recipe, chosen, 7, extra)]))
            except R.RecipeError as fault:
                answers.append(str(fault))
        held += 1
        if answers[0] != answers[1]:
            wrong.append(f"{recipe['id']}: draw {turn}: the two do not agree")
    return held, wrong


if __name__ == "__main__":
    import glob, multiprocessing
    with multiprocessing.Pool() as pool:
        told = pool.map(same, sorted(glob.glob(os.path.join(HERE, "objects", "objects", "**", "*.json"), recursive=True)), 8)
    wrong = [w for _, ws in told for w in ws]
    print("\n".join(wrong) or f"{sum(n for n, _ in told)} whole builds of {len(told)} objects, the same to the last bit")
    sys.exit(1 if wrong else 0)
