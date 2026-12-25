# How to add an object

An object is one text file. No code, no model. This is the whole way, from nothing.

## 1. Find it in the list

`reference/objects.csv` gives the `id`, the group and how it is placed. The file is `objects/objects/<build|interior|city|nature>/<id>.json`.

## 2. Look up its real measures

Brazilian codes where they exist (stairs, guards, access, signs), common market sizes for the rest. Write where they came from in `source`.

## 3. Write the recipe

```json
{
 "id": "stool", "name": {"pt": "Banqueta", "en": "Stool"}, "group": "interior.dining", "place": "floor",
 "source": "Market sizes: seat at 45, 65 or 75 cm, 30 to 38 cm across",
 "box": ["w", "h", "w"],
 "params": [
  {"id": "w", "name": {"pt": "Largura", "en": "Width"}, "type": "length", "unit": "m", "min": 0.28, "max": 0.5, "step": 0.001, "default": 0.34, "handle": {"axis": "r", "still": "middle"}},
  {"id": "h", "name": {"pt": "Altura", "en": "Height"}, "type": "length", "unit": "m", "min": 0.4, "max": 0.85, "step": 0.001, "default": 0.65, "handle": {"axis": "y", "still": "floor"}},
  {"id": "wood", "name": {"pt": "Madeira", "en": "Wood"}, "type": "material", "kinds": ["wood"], "default": "oak_natural"}
 ],
 "let": [{"id": "rings", "is": "h > 0.55 ? 2 : 1"}],
 "parts": [
  {"shape": "cyl", "size": ["w / 2", 0.035, "w / 2"], "at": [0, "h - 0.035", 0], "round": 0.006, "grain": "x", "material": "wood", "levels": [0, 2]},
  {"shape": "cyl", "size": [0.014, "h - 0.035", 0.018], "let": [{"id": "a", "is": "i * 90 + 45"}], "at": ["cos(a) * w * 0.36", 0, "sin(a) * w * 0.36"], "count": 4, "material": "wood", "levels": [0, 1]}
 ],
 "anchors": [{"id": "seat", "kind": "sit", "at": [0, "h", 0], "face": 0}]
}
```

Metres and degrees. X right, Y up, Z to the front. The origin is the middle of the foot of the box. For a door or a window it is the middle of the opening, at its foot, on the wall's axis, and +Z is the outside.

What keeps an object right when it is dragged:

- A thickness is a number or a gentle `clamp`, never a share of the width.
- What repeats has a `count` that comes from a real spacing: `round(w / 0.64)` seats, `ceil(h / 0.18)` steps.
- `min` and `max` never let it break. The checker tries both ends of every parameter and 40 draws.
- A parameter that does nothing in some cases carries `"when"`, and the panel hides it then.

## 4. The shapes

| Shape | `size` | Also |
|---|---|---|
| `box` | width, height, depth | `round`, `taper` (foot over top, up to 1), `bow` (front swells), `faces` (another material on a side), `hide` (sides nobody sees), `label` (a colour laid on the front) |
| `cyl` | radius at the foot, height, radius at the top | `round` |
| `ball` | radius; `at` is its middle | |
| `puff` | width, height, depth | a cushion: `round`, `crown` (how much the broad faces swell), `sag`, `seam` (radius of the cord) |
| `prism` | depth | `points` (x, y) anticlockwise, `holes`, `round`. A point may be `[x, y, round, bow]`: a corner eased by an arc, an edge swollen by so many metres |
| `lathe` | none | `points` (radius, y), going up outside and back down inside; `sweep` in degrees |
| `tube` | none | `path`, `radius`, `bend`, `section`: `round`, `square` or `flat` (then `thick`). A path that ends where it began is a ring |
| `sheet` | thickness | four `points`, `sag`, `thick` |
| `card` | width, height from its foot | `picture` |

`at` is the foot of a `box`, `cyl` or `puff`. `turn` is in degrees about X, then Y, then Z; those three turn about their middle, the others about their origin.

Each part may also have:

- `count`, `i` (which copy), `n` (how many) and `when`. Never call a sum `n` or `i`.
- `let`: its own sums, worked out for each copy. Use it whenever a formula appears twice; it is also what keeps dragging fast.
- `material`: a parameter, a material of `materials.json`, or a list with `pick`, for books, goods and stones.
- `grain`: `x`, `y` or `z`. Without it the grain follows the longest side.
- `joined`: neighbours carry the same texture on (walls, slabs, kerbs). Without it each piece gets its own cut of the board.
- `levels`: `[0, 0]` near only, `[0, 2]` always. Give the far view its own few blocks.
- `moves`: the id of something in `moving`. The copies are shared out in order among its `each`.
- `today`: `"skip"` or `"only"`, for the table the game reads today.

## 5. What works

- `moving`: `kind` `hinge` (degrees) or `slide` (metres), `axis`, `at`, `open`, `seconds`, `each`, `name`.
- `lights`: `at`, `lumens`, `kelvin`, `cone`.
- `anchors`: `sit`, `lie`, `sit_at`, `hand`, `stand`, `walk`, `surface`, `power`, `water`; `face` is where the person looks.
- `facts`: numbers told to the player: seats, steps, the height of a riser.

## 6. Runs

A fence, a wall or a guard has `len` (the straight between two corners). `parts` draws what lies between the two ends, never the posts at the ends themselves. `corner` stands on the corner, with X along the straight that arrives and `turn` positive to the left; `turn` is 0 where a straight over 10 m is broken. `end` has X pointing out of the run.

## 7. Colours and textures

A material is a line in `tools/make_materials.py`. Textures are neutral: their mean is 0.5 in linear light, so `albedo = rgb x map x 2` and a new colour needs no new picture. The same holds for roughness. A player's own colour is written after the name: `"oak#7a5230"`.

A new texture is a line in `tools/make_textures.py`. Take only CC0, MIT, BSD, Apache 2.0, OFL or CC BY, and write the licence down.

## 8. Look, then check

```
python studio/serve.py                                 the studio, with the recipe beside the object
python tools/build_index.py                            puts it in the list
node tools/pictures.mjs stool                          its picture
python tools/cost.py objects/objects/interior/stool.json    where its triangles go
python tools/bake_today.py                             the game's table of today
python check_objects.py objects                        the contract
node tools/bench.mjs stool                             how long it takes to be built again
```

Look at six sizes before calling it done: add it to `SIZES` in `tools/sheets.mjs` and run `node tools/sheets.mjs sizes stool`.

## 9. When a shape is missing

Never write code for one object. Add the shape, or a field, to all of these, for everybody:

1. `recipe.py` (`SHAPES`, `build`, `corners`, `triangles`) and `recipe.js`, the same.
2. `studio/js/mesh.js`, with exactly the triangles that `triangles` tells.
3. `check_objects.py` (`PART_FIELDS`).
4. `tools/make_golden.py`, then `node recipe.js` and `node tools/test_mesh.mjs`.
