"""What a real thing will not do however far its handles are dragged. `held(recipe, name, rule)` puts `rule` in the place of a measure in every sum of
the recipe: a pier dragged to 12 m grows thicker, a beam dragged to 14 m grows deeper, a roof stops at the steepest slope that is built. The control keeps
its own range; the object and its box take the nearest measure that can stand. `rule` may use the parameters, never the recipe's own `let`."""
import re


def held(recipe, name, rule):
    new = name + "_held"
    word = re.compile(rf"(?<![\w.]){name}(?!\w)")
    keep = {"id", "name", "source", "group", "place", "params", "shape", "material", "levels", "moves", "kind", "on", "with", "unit", "say", "today", "clear_of", "grain", "hide", "section", "picture"}

    def walk(v):
        if isinstance(v, str):
            return word.sub(new, v)
        if isinstance(v, list):
            return [walk(x) for x in v]
        if isinstance(v, dict):
            return {k: x if k in keep else walk(x) for k, x in v.items()}
        return v

    for key in [k for k in recipe if k not in keep]:
        recipe[key] = walk(recipe[key])
    recipe.setdefault("let", []).insert(0, {"id": new, "is": rule})
    return recipe
