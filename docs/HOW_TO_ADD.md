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
| `lathe` | none | `points` (radius, y), going up outside and back down inside; `sweep` in degrees; `oval`: how wide along x for 1 along z (an egg, a bath tub, a boat) |
| `tube` | none | `path`, `radius`, `bend`, `section`: `round`, `square` or `flat` (then `thick`). A path that ends where it began is a ring. With `points` (x, y) in place of `radius`, that outline is swept along the path and mitred at its corners: mouldings, gutters, handrails. A path never holds the same point twice |
| `skin` | none | **a body**: a smooth closed surface through rings, for whatever grew or was carved: limbs, necks, horns, fish, petals and leaves that curl, falling cloth, flames, twisted shafts. `path`: the middle of each ring. `points`, as many: `[half width, front, back, fold]`: how far it stands out sideways, in front and behind (back left out: as in front), how deep its folds are there (0 to 0.95). In front is +z, or up where the body starts along z. `folds`: how many grooves run along it. `twist`: degrees it turns about itself from end to end (less than one fold from row to row: raise `steps`). `cup`: how far its sides bend forward, as a share of the half width (a leaf: -0.3 to 0.4). `square`: 0 round to 1 nearly a box. `steps`: rows from ring to ring near (4, at most 8). `around`: sides, when 8 to 32 by its size is not right. `hide: ["bottom", "top"]` leaves its two ends open where they stand inside another body. Four to eight rings make a limb; put a ring where the outline changes, end in a small ring for a tip. It costs 2 x sides x rows. Bodies overlap: let one sink well into the other |
| `shell` | thickness | **a surface**: smooth and curved both ways, through a net of points: webs of vaults, domes, free roofs and walls, sails, cloth that hangs or is worn, saddle seats, snow, rock faces, curling tiles. `path` holds the points row after row, `across` says how many make a row. Seen from the front a row goes from left to right, and the next row lies above it; the points lie on the front, the thickness behind. A row that ends where it began goes round (a dome, a bowl); a last row all in one point closes the top. `steps`: how finely it bends from point to point (4, at most 8; take 2, 4 or 8: the medium view keeps every second one, and 3 leaves them uneven). `flat: true`: straight between the points, with sharp edges (folded plates, facets, panes). `hide`: `front`, `back`, `left`, `right`, `top`, `bottom` leaves out what nobody sees. `grain: "y"` turns its texture; `grain: "z"` lays it on from in front, as a picture on a wall (rock, earth, snow: use it where rows are of very different lengths). `points`, one `[u, v]` for each point of `path`: where that point lies in the picture, in metres; it bends with the net. For one picture that has to run from rib to rib or from edge to edge of a piece that narrows (panels of a vault, coffers of a dome, cells of a honeycomb, tiles towards a crown): give the corners of a piece the corners of the picture. Then `grain` does nothing to its faces, and the picture is not shifted from copy to copy; the rims are measured as before. Three points draw an arc well, five a half circle. It costs 4 x steps x steps a cell, half of that with its back hidden |
| `sheet` | thickness | four `points`, `sag`, `thick`; `flat: true` for a plain panel that does not bend (12 triangles in place of 192) |
| `card` | width, height from its foot | `picture`. Foam on water: `foam_run` (where a jet or chute runs out) and `foam_patch`, material `foam_white`, turned [-90, yaw, 0] and laid a centimetre over the water |

`at` is the foot of a `box`, `cyl` or `puff`. `turn` is in degrees about X, then Y, then Z; those three turn about their middle, the others about their origin.

**An object is built again at every step of a drag.** `make.py` measures it (`node tools/speed.mjs ids`): at most 40 ms on the page for its parts, most take under 10. What costs time is a long sum repeated in every point and copy: say it once in the recipe's own `let`, and let the points take the result; a part's `let` is worked out again for each copy.

Each part may also have:

- `count`, `i` (which copy), `n` (how many) and `when`. Never call a sum `n` or `i`.
- `let`: its own sums, worked out for each copy. Use it whenever a formula appears twice; it is also what keeps dragging fast.
- `material`: a parameter, a material of `materials.json`, or a list with `pick`, for books, goods and stones.
- `grain`: `x`, `y` or `z`. Without it the grain follows the longest side.
- `joined`: neighbours carry the same texture on (walls, slabs, kerbs). Without it each piece gets its own cut of the board.
- `fit`: the texture starts at the part's own corner, so that tiles and slats are whole there.
- `levels`: `[0, 0]` near only, `[0, 2]` always. Give the far view its own few blocks. The brief's distances (near to 12 m, medium to 40 m) hold for an object of up to 3 m; a larger one keeps each level as many times further as it is larger, for it fills more of the picture (`ObjectLibrary.level_at`): 30 m, near to 120 m and medium to 400 m. No level may show a hole, change its tone or turn anything over.
- `moves`: the id of something in `moving`. The copies are shared out in order among its `each`.
- `today`: `"skip"` or `"only"`, for the table the game reads today.

## 5. What works

- `moving`: `kind`, `axis`, `at`, `open`, `seconds`, `each`, `name`. The kinds:
  - `hinge` turns by `open` degrees, `slide` goes `open` metres;
  - `track` follows a path (a sectional door that goes up and under the ceiling), `fold` closes leaves one on the other.
  - `loop: true` runs without end and `open` is one whole turn or one pitch: fans, wheels, escalators, clock hands.
  - `level: true` keeps what rides a track upright, `on: "<id>"` rides on another moving thing. `with: "<id>"` runs whenever that loop runs and has no button of its own: the cabins of a wheel, the hour hand. What is no loop itself opens while that loop runs and closes when it stops: the chairs that fly outwards. Of two that are no loops, the one `with` the other opens just as far as that one: the ram and the boom it lifts. What waits for its door (a rack behind the front of a dishwasher) is a `track` run from out to in, backwards, `with` the door: `after(...)` in `tools/families/parts.py` writes it.
  - `sway: true`, on a loop, goes to and fro: `open` to one side, back, and as far to the other, once in `seconds`: a swing, a pendulum.
  - `fall: true`, on a looping `track` whose `path` ends where it began, is a train on its circuit: slow up to the highest point, then as fast as the drop makes it, and braked before it is home. `hold` (seconds of rest at the highest point, 0), `brake` (metres a second lost every second, 7) and `slow` (metres a second on the way up, 2.2) may be given: a drop tower waits at the top and brakes hard; `seconds` is the whole round, the rest included. A circuit with more than one crest, or with water that stops a boat, takes `drag` instead of `brake` and `hold`: the part of its speed lost for every metre (about 0.01 on a wet chute, 0.002 on rails), and `wet` in its place at or below the height `pool` (0.12 in a splash pool); the speed is then worked out from stretch to stretch. `apart: true` gives each copy its own clock, from where it is drawn: boats that follow one another far apart, where the cars of one train share one. On a track a thing is turned from one stretch to the next as little as can be: it goes over in a loop and comes home the right way up.
  - `say`: `{"pt": ["Subir", "Descer"], "en": ["Up", "Down"]}` names the button, when opening and closing are not the words.
- `lights`: `at`, `lumens`, `kelvin`, `cone`, and `moves`: the moving thing the lamp rides on, its copies shared out as those of a part are.
- `anchors`: `sit`, `lie`, `sit_at`, `hand`, `stand`, `walk`, `surface`, `power`, `water`; `face` is where the person looks.
- `facts`: numbers told to the player: seats, steps, the height of a riser.

## 6. Where it stands

`place` comes from the list: `floor`, `ground`, `surface`, `structure`, `flight`, `opening`, `wall`, `facade`, `ceiling`, `roof`, `run`, `area`. A `facade` hangs on the outside of a wall and a `wall` on its inside. These fields of the recipe say the rest, each only where it is true:

- `against`: `outside`, `inside` or `wall`. It leans on that face of a wall, with its back at z = -depth / 2. The studio shows the wall behind it.
- `mount`: the height it is usually hung at, a number or a formula (parameters and `let` sums both count). Without `against` it is the height of the worktop a small thing stands on: a microwave oven. The studio puts such things, and those of place `surface`, on the nearest top that has an anchor of kind `surface`.
- `rest`: `ceiling` hangs from above, `top` stands on the top of a wall.
- `recess`: it goes into the wall, not out of it: a loggia, a shop window.
- `cut`: the hole it opens. In a wall: `w` and `h`, with `rise` for an arched head, `foot` for a round foot, `y` for how high it begins, `back` and `side` for a corner window. In the ground or in a floor: `w` and `d` (a pool, a trapdoor). If its flat rim is a `prism` with a hole, turned -90 about x at y = 0, the ground opens along that hole: that is how a round pool is made. How high a window stands is its own parameter, called `sill`.
- `below`: how far it goes under y = 0. `over`: how far small parts leave the box. `loose`: it does not fill its box.
- `beside`: one side of it leans on a wall. `arrive: false`: a stair that needs no landing at its top.

## 7. Runs

A fence, a wall or a guard has `len` (the straight between two corners). `parts` draws what lies between the two ends, never the posts at the ends themselves. `corner` stands on the corner, with X along the straight that arrives and `turn` positive to the left; `turn` is 0 where a straight over 10 m is broken. `end` has X pointing out of the run. There `turn` is 180 at the start of the run and 0 at its finish: what has a face and a back is led the other way at the start (see `strip` in `walls.py`).

A run in which nothing moves is made one body: its straights are cut where two of them would stand in each other at an inner corner, the texture of `joined` parts and of shells with their own `points` goes on along the whole path, and doors and windows open holes in it. So a straight is drawn from end to end as if it stood alone, and a corner draws what lies outside, between the two straights: `strips`, `wedge` and `mitre` in `tools/families/castle_kit.py` do both at once for any outline. `rest: "top"` sets a run on the head of a wall drawn along the same line; `cut` with `w` and `d` makes it a ditch `d` wide.

The pieces of a castle are pieces: the player builds the tower. No whole building is a recipe.

## 8. Colours and textures

A material is a line in `tools/make_materials.py`, or in a file of its own in `tools/materials/` (then run `python tools/make_materials.py`; `python tools/list_materials.py` shows the ones there are). Textures are neutral: their mean is 0.5 in linear light, so `albedo = rgb x map x 2` and a new colour needs no new picture. The same holds for roughness. A player's own colour is written after the name: `"oak#7a5230"`.

A new texture is a line in `tools/make_textures.py`. Take only CC0, MIT, BSD, Apache 2.0, OFL or CC BY, and write the licence down.

## 9. Look, then check

One command does the round, in seconds: `tools/make.py` writes the family, checks what changed and draws it large beside its photograph.

```
python tools/photos.py wall_log "log cabin wall"       photographs of the real thing, before the first line is written
python tools/make.py walls_world.py                    writes, checks and draws the objects whose recipe changed
python tools/make.py walls_world.py --ways             also near where it has most to see, from below, the back, both ends of the sizes, the corners, opened, and each option
python tools/make.py walls_world.py --done             also the picture of the catalogue
```

Look at `sheets/work/make/<id>.png` one by one. What the command is made of, and what it does not cover:

```
python studio/serve.py                                 the studio, with the recipe beside the object
python tools/build_index.py                            puts it in the list
node tools/pictures.mjs stool                          its picture
python tools/cost.py objects/objects/interior/stool.json    where its triangles go
python tools/bake_today.py                             the game's table of today
python check_objects.py objects                        the contract
python tools/extremes.py --only stool                  the contract, with several measures at their ends at once
node tools/side_by_side.mjs stool stool.jpg            near, medium and far beside each other
node tools/bench.mjs stool                             how long it takes to be built again
```

Look at six sizes before calling it done: put them in `tools/families/sizes/<file>.json` and run `node tools/sheets.mjs six interior.dining 8 stool`.

Many objects of one kind are quicker to write together: see `docs/FAMILIES.md`. The recipe stays the only thing the game reads, and a recipe changed by hand is never written over by its family.

## 10. What grew, was carved or was woven

A face, a body, an animal, a stone, a leaf or a cloth is never built by hand from boxes and rings: it is measured or it is grown. Which method serves what:

| What | How | Where |
|---|---|---|
| Statues, busts, masks, animals, skulls, capitals with figures | A scanned original with a free licence is read once, laid as nets of quads (near, medium, 90, 28 faces across) with its relief as a picture `carved_<name>` | `tools/sculpt.py`, `tools/sculpt.json`; one at a time, it needs much memory |
| Rocks, cliffs, dead trunks | The same, from measured stones: `rock(name, material, many, own, size, at, turn)`; six forms, mirrored and turned so that no two look alike. A cliff is a height field (`"face"` in `sculpt.json`) | `tools/families/true_rocks.py`, `ground.py` |
| Moss | Strips laid on the faces that look at the sky, frayed at their rim: `mossed(...)`, `moss_over(...)` | `true_rocks.py` |
| Trees | Trunk, limbs and twigs grown by age, then crowns hung on the twigs, so that branches show through the leaves: `limbed`, `tiers` | `tree_growth.py`, `crown_kit.py` |
| Leaves, tufts, ferns, crops | A picture on a net that bends (`body`), never a flat card: `rising`, `arch`, `card_` choose it by the picture's name. `thin` says what share stands at each level: every so many are left out all over, never the last ones | `plant_bodies.py`, `plants.py` |
| Cloth that hangs or lies | A cloth let fall over its bed, table or rail and frozen | `tools/drape.py` |
| Clothes on a line, a hanger or a hook | Cut from their pattern, sewn, hung and let fall; what comes to rest is read along the pattern itself, so that a T-shirt takes 170 to 510 triangles: `measured("washed_shirt", ...)`, `"rack_shirt"`, `"rack_dress"`, `"rack_coat"`, `"hook_coat"` | `python3 tools/drape.py washing` or `wardrobe`: a new garment is a pattern and its pegs |
| Shoes and boots | One surface through the sections of a last: `shoe(TRAINER, ...)`, `LOAFER`, `BOOT` | `tools/families/footwear.py` |
| A lawn | Four slices of the same fifteen thousand blades, one above the other, and a rim of blades: `sward(wide, deep, at, tall)`; two triangles a slice, whatever its size | `tools/families/sward.py`, `tools/make_sward.py` |
| A heap of stones, clods, popcorn | The heap is one smooth surface with a picture of what it is made of (`heap`, `low_heap`), and on it loose ones, each a measured stone in its lightest net: `cobble(form, material, many, ...)`, 50 to 80 triangles | `ground.py`, `true_rocks.py` |
| Pictures in frames, icons, prints | Paintings out of copyright, or drawn by the tools with their own marks | `make_museum_prints.py`, `make_icons.py` |

A shell that carries `points` and a picture `carved_...` is measured: `lighten.py` never cuts it, for that opens cracks between its fields.

**Links that move.** One motion turns, slides or sways; a crank with its rod needs several, one riding on another. A straight stroke is two circles of half its length that turn against each other, each carried level by its own counter-turn (`steam_engine` in `crafts.py`): four hinges with `on`, all `with` the wheel. Where no such chain says it truly (a beam with its pitman), the thing stands still; it never comes apart.

**Far views.** A `shell` with `steps` swings a little beyond its own points. From the middle distance on give it `steps=1`: `native/test.cpp` measures every mesh against its box.

**Lying cylinders.** `rod(r, long, middle, material, way="x")` lies along x or z about its middle. A `cyl` that is turned turns about its own middle, not its foot.

## 11. When a shape is missing

Never write code for one object. Add the shape, or a field, to all of these, for everybody:

1. `recipe.py` (`SHAPES`, `build`, `corners`, `triangles`) and `recipe.js`, the same.
2. `studio/js/mesh.js`, with exactly the triangles that `triangles` tells.
3. `check_objects.py` (`PART_FIELDS`).
4. `tools/make_golden.py`, then `node recipe.js` and `node tools/test_mesh.mjs`.
