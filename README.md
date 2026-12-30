# City objects

Parametric objects for a city-building game. Every object is a text recipe. The same recipe is drawn by the studio page, by the Godot add-on and by the C++ core. All three phases are whole, and the fairground rides too: 1,079 objects in 59 groups, the first eight of a second list (`reference/proposed_objects.csv`) included.

```
python studio/serve.py        opens the studio at http://localhost:8000
```

| Where | What |
|---|---|
| `objects/objects/<build, interior, city, nature>/<id>.json` | the recipes |
| `objects/materials.json`, `objects/textures/` | materials, shared textures, licences |
| `objects/pictures/<id>.png` | 512 x 512 pictures for the game's list |
| `objects/export/today_furniture.json` | the 73 pieces in the form the game reads today |
| `addons/objects/` | the Godot 4.7.2 add-on, with its own README and tests |
| `demo/` | four places and a measurement in Godot: start with `demo/README.md` |
| `native/` | the C++20 interpreter and mesher, with its own README and tests |
| `studio/` | the page |
| `recipe.py`, `recipe.js` | the interpreters, held to `reference/golden.json` |
| `check_objects.py` | holds a delivery to the contract |
| `tools/families/` | how the recipes are written, group by group: see `docs/FAMILIES.md` |
| `tools/` | textures, materials, pictures, sheets, measures |
| `docs/HOW_TO_ADD.md` | how to make a new object |
| `docs/STANDARDS.md` | every standard named in a recipe: what it says, where that was read, whether the shape agrees |
| `docs/BRIEF.md` | what the owner asked for, in the owner's words |
| `docs/GAME.md` | how all of it fits the game (urbs), what is new since the game's copy, and what holds it |
| `CONTINUE.md` | where the work stands and how to go on with it |
| `gallery/` | the catalogue page of all objects: `tools/make_gallery.py` |
| `sheets/phase1/` to `phase4/` | every object as it comes, and three of each group in six sizes (4: the rides) |
| `tools/godot_view/` | pictures of the demo in Godot on a machine without a graphics card |

## Tests

```
python check_objects.py objects --phase 4          the contract, on all of them, some minutes
python tools/extremes.py 0 4                       the same questions where several measures are at their ends, on a quarter of the objects
node recipe.js                                     the numbers of golden.json
node tools/test_mesh.mjs                           the mesher, on the shapes of golden.json
node tools/test_mesh.mjs recipes 0 3               the mesher, on a third of the recipes (then 1 3 and 2 3)
python tools/idle.py 0 3                           controls that change nothing, on a third of the objects
python tools/levels.py --part 0 4                  near against medium and far, at the size at which each takes over, on a quarter of the objects
python tools/negative_powers.py 0 1                 powers and roots of negative numbers, which stand a part wrong without a word
node tools/bench.mjs                               how long a rebuild takes
node tools/low.mjs [ids]                           how low every moving thing comes, at rest and in its run
node tools/graze.mjs <id>                          what touches what while it runs: 426 moments of a ride
node tools/test_page.mjs                           the studio, driven as a person would; needs Playwright
GROUP=city node tools/test_page.mjs placing        every object of a group added to its scene, some minutes
```

`addons/objects/README.md` and `native/README.md` tell how to run theirs.

A family of recipes (`python tools/families/<name>.py`) never writes over a recipe that was changed by hand. After writing recipes run `python tools/build_index.py` and `python tools/bake_today.py`.

`examples/` and `reference/` came with the kit. `golden.json` kept every value it had and gained the new fields.
