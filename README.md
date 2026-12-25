# City objects

Parametric objects for a city-building game. Every object is a text recipe; the same recipe is drawn by the studio page now, and by the Godot add-on and the C++ core in the next stages.

```
python studio/serve.py        opens the studio at http://localhost:8000
```

| Where | What |
|---|---|
| `objects/objects/<group>/<id>.json` | the recipes |
| `objects/materials.json`, `objects/textures/` | materials, shared textures, licences |
| `objects/pictures/<id>.png` | 512 x 512 pictures for the game's list |
| `objects/export/today_furniture.json` | the 73 pieces in the form the game reads today |
| `recipe.py`, `recipe.js` | the interpreters, held to `reference/golden.json` |
| `studio/` | the page |
| `check_objects.py` | holds a delivery to the contract |
| `tools/` | textures, materials, pictures, sheets, measures |
| `docs/HOW_TO_ADD.md` | how to make a new object |
| `sheets/` | what was looked at before each stage was shown |

Tests:

```
python check_objects.py objects
node recipe.js
node tools/test_mesh.mjs
node tools/bench.mjs
```

`examples/` and `reference/` came with the kit. `golden.json` kept every value it had and gained the new fields.
