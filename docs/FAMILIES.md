# Writing a family of objects

A family is one Python file in `tools/families/` that writes many recipes with short helpers (`lib.py`). The recipe (JSON) is what the studio and the game read; the family is only how it is written. Read `HOW_TO_ADD.md` first (the recipe, the shapes, the coordinates), then one finished family close to yours: `structure*.py` (blocks and frames), `runs*.py` (runs), `facade.py`, `roofs*.py`, `doors*.py` and `windows*.py` (what opens), `stairs2.py` (what runs without end or rides on another part), and for furniture `objects/objects/interior/{sofa,table,bookshelf,floor_lamp}.json`.

## What every object must be

1. **Its own**: the `id`, Portuguese name, group and place of `reference/objects.csv`, real measures, its own look. When the list gives a size (`today_w_m`, `today_d_m`, `today_h_m`), the object comes in that size by default. `source` (in Portuguese) says the Brazilian norm or "Medidas de mercado: ...", with numbers. Never invent a norm: if you are not sure of its number, write "Medidas de mercado".
2. **Rebuilt, never stretched**: a thickness is a number or a gentle `clamp`; what repeats has a `count` that comes from a real spacing.
3. **Whole**: real thickness, eased edges at level 0 (1 to 5 mm on furniture and metal, 10 to 25 mm on masonry), gaps between doors, bolts, hinges, feet, handles. Nothing floats, nothing crosses, no two faces in the same plane (they flicker: keep 1 mm apart). At least two materials.
4. **Working**: what opens, turns, slides or lights in life does so (`moving`, `lights`), and the points of use exist (`anchors`: `sit`, `lie`, `sit_at`, `hand`, `stand`, `walk`, `surface`, `power`, `water`).
5. **Honest parameters**: about ten at most, clear names in Portuguese and English, in a logical order (sizes, options, materials). Each one changes something; if it only counts in some cases it carries `when` and the panel hides it. No minimum or maximum may break the object.
6. **No brand**, no logo, no copied design, no person. Screens, labels and books are invented.
7. **Light**: triangles as it comes, near/medium/far: `build.doors`, `build.windows` 4000/1000/200; `build.structure` 4000/1200/300; other `build` 8000/2400/500; `interior.kitchen` 12000/3500/600; other `interior` 6000/1800/350; `city` 12000/3500/700; `nature.trees` 25000/7000/900; other `nature` 8000/2000/300. Four times that when grown. At most 600 parts and 512 copies of one part. Level 0 is up to 12 m, 1 up to 40 m, 2 beyond.

## The helpers of `lib.py`

- Parameters: `length(id, pt, en, default, low, high, axis, still=, step=, at=, moves=, when=)` (with an `axis` "x", "y", "z" or "r" it gets a handle), `count`, `ratio`, `angle`, `choice(id, pt, en, default, (id, pt, en), ...)`, `switch`, `stuff(id, pt, en, default, "kinds of materials", when)`, `wall()` (thickness taken from the host).
- Parts: `box(w, h, d, at, material, levels, **k)`, `cyl(r, h, at, m, lv, top=)`, `ball`, `puff`, `prism(deep, points, at, m)`, `lathe(points, at, m, sweep=)`, `tube(r, path, at, m, bend=)`, `bar` (square tube), `sheet(thick, 4 points, at, m, sag=)` (flat when it has no `sag`), `profile(points (z, y), long, at, m)` drawn along x, `upright(points (x, -z), h, at, m)` raised, `card_(picture, m, w, h, count, let, at, turn, levels)` for leaves (`clump`, `spray`, `vine`, `tuft`, `leaf`), `corner(...)` and `mitre(...)` for runs.
- Levels: `NEAR` [0,0], `MID` [0,1], `ALL` [0,2], `FAR` [2,2], `FROM_MID` [1,2], or a list. Give the far view its own few blocks.
- `recipe(id, english, source, box, params, parts, let_dict, **more)`; `more` may hold `cut clear below against beside arrive mount rest recess fixed over loose plain moving lights anchors facts corner end today`.
- `save(*recipes)` writes them.

Everything is a string formula or a number. Parameters and `let` names are used in formulas; a choice is its place in the list (0, 1, ...), a switch 0 or 1. **A material cannot be tested in a formula.**

Useful fields of a part: `round`, `taper`, `bow`, `turn` (degrees about X, then Y, then Z), `count` and `i`, `let` (its own sums, in order; use it when a formula repeats), `when`, `hide` ("top bottom left right front back"), `grain` ("x", "y", "z"), `joined=True` (texture goes on over neighbours: walls, slabs), `fit=True` (texture starts at the part's corner: roofs), `moves`, `faces`, `label`, `pick` with a list of materials.

`moving`: `dict(id, name=two(pt, en), kind="hinge"|"slide"|"track"|"fold", axis, at, open, seconds, each)`; copy k of a part with `count` n belongs to thing floor(k * each / n). `loop=True` runs without end (fans, wheels, escalators: `open` is one whole turn or one pitch), `level=True` keeps what rides a track upright, `on="other id"` rides on another moving thing, `say=dict(pt=["Subir", "Descer"], en=["Up", "Down"])` names the button.

For the bench and for placing: `against="outside"|"inside"` shows a wall behind (its face at z = -depth / 2; objects of place `facade` and `wall` get it alone), `recess=True` puts the wall's face at the front (a loggia, a shop window) and cuts `cut=dict(w, h)` in it, `mount` is the height a thing is usually hung at, `rest="ceiling"` hangs it from above.

## Furniture and equipment: `parts.py`

`from parts import *` (it brings `lib` too) and look at `home_base.py`, three finished pieces made with it. It has: parameters `PULL`, `CABINET()`, `FRONT()`, `METAL()`, `TOP()`, `CLOTH()`; `carcass(w, h, d, at, ...)` (boards, uprights, shelves; `top=False` under a sink); `doors(...)` and `drawers(...)`, which give `(parts, moving)` with their handles and boxes; `worktop(...)`, `counter_with_sink(...)` (real holes and bowls), `tap(at, kind="high"|"low"|"wall")`, `ring_box(...)` (an open box); `cushion(...)`, `legs4(...)`, `castors(...)`; `screen(w, h, at, lean, look="app"|"chart"|"list")`; `boxes_on(...)`, `bottles(...)`, `GOODS`; `v(a, b, ...)` adds formulas, `on(cond, parts)` puts a `when` on many parts. A handle stands out 28 mm: give `over=0.035`.

Real measures that must hold: seat 42 to 46 cm, table 73 to 76 cm, worktop 85 to 92 cm by 60 cm, bar 1.05 to 1.10 m, eye level 1.60 m, 60 cm of table for each person, 5 mm gaps round appliances. Things hung on a wall belong to place `floor` in the list: they still hang at their real height from the floor (their box begins at y = 0 of the object; give `mount`, the height, and `against="inside"` so that the bench shows the wall behind them).

The pieces with a `today` name in `reference/objects.csv` also need `today=dict(kind="<that name>", set=dict(w=..., d=..., h=...))` with the list's size, and `plain_today(parts, plain boxes...)` round their parts; then `python3 tools/bake_today.py` must say it baked them, with no error. Their size in the list is their default size unless it is plainly wrong for a real one (then say so).

## What goes wrong, and what to do

- `if False else`, dead code and unused parameters are not left behind.
- Never call a parameter or a `let` `n`, `i`, `t0` twice, `len`, `turn`, `pi`, `rand` or the name of a function (`step`, `min`, `floor`...), and never the same name for a parameter and a `let`.
- Both sides of `? :` are always worked out: guard divisions with `max(x, 1)`, and `%` too.
- A `let` may only use what stands before it.
- `count=0` or a `when` that is false is how a part is left out; its sizes are then not looked at.
- Minimum size of any part: 0.0005 m. A path never holds the same point twice. A prism's outline runs anticlockwise (its holes too).
- A tube's bounds count its radius on every side: use `over` for the few centimetres. `over` (how far parts may leave the box), `below` (how far under y = 0) and `loose` (does not fill its box) only when true.
- Costly shapes: `puff` (about 330 triangles near), `ball`, `lathe` with many points, a `box` with `round` above 0.011 (92 instead of 44), many round `cyl`. Use `bar` for thin rods, `hide="top bottom"`, `NEAR` for details, no `round` when there are over 100 copies (`round="cond ? 0 : 0.003"`).
- Leaves: a card must look up and out to be lit (`turn=[-3 - 14 * rand, yaw, roll]`), outside a body that has the same leaf material.
- Glass is hard to see on a plain ground: give it a frame, or use `glass_smoke`.
- A plate's corner may be less round than its edge is soft, and its holes may stand in line: the three meshers see to it (`tools/test_mesh.mjs` holds them to that).
- The far view of a `sheet` has one face only. Look at every object at `"level": 1` and `2` too, or run `node tools/levels.mjs 0 1 id,id`: it tells how far outline and tone move away.
- Rows of things: vary with `rand(i * 7 + k)`; the seed gives each object its own.

## Order of work: quick and right the first time

1. Read the list for your groups: `python3 tools/list_group.py interior.decor` prints id, name, place, what can be changed, and the size the game has today.
2. Settle the common core first (a frame, a body, a leg, a set of controls), then write ten to fifteen objects at a time in one file, not one by one.
3. `python3 tools/finish.py <file>.py` after every few objects: it writes them and asks everything that needs no picture (the contract, several measures at their ends at once, controls that do nothing, the mesher). Seconds.
4. `python3 tools/finish.py <file>.py --look`: near against medium and far, and the sheet of all. Open the sheet and look at every object as a buyer of the game would. Repair, and look again at those only (`--only id,id --look`).
5. Three objects of each group in six sizes: `sizes/<file>.json`, then `env SHEET=work/<file> node tools/sheets.mjs six <group> 8 id,id,id`. Look.
6. What moves: look at it open (`looks` with `open`), and from behind and below where the player can get.

What cost most in phase 1, and is cheap when done at once:

- **The far view is part of the object.** Write it together with the near one: a few blocks of the same colours in the same places. What was filled stays filled, what was open stays open, a dial stays a dial. No tall white block in place of plates.
- **Think of the ends.** A count is held with `min(...)` so that the parts of all levels together stay under 600 when everything is at its largest; a size is never `a - b` without a `max`; a leaf, a bolt, a moulding shrinks with a small object; `box` follows what is drawn.
- **A control that does nothing in one form carries a `when`**: `only("form != 2", METAL(...))`. That holds for materials too.
- **A limit cannot be a sum** (`"max": "h - 1"` is refused by the checker): hold the value in a `let`.
- **Two objects that look alike are one object too few.** Each has its own silhouette and its own use.

## Commands

```
python3 tools/list_group.py <group>                                    what is wanted
python3 tools/finish.py <file>.py [--only id,id] [--look]              write, index, and every question at once
node tools/side_by_side.mjs id,id sheets/work/levels.jpg               near, medium and far beside each other
python3 tools/cost.py objects/objects/<kind>/<id>.json                 where the triangles go
env SHEET=work/<file> node tools/sheets.mjs six <group> 8 id,id,id     three of them in six sizes -> sheets/work/<file>_sizes.jpg
```

`tools/families/looks/<file>.json` says how each object is shown: `{"id": {"values": {...}, "shot": {"azimuth": 32, "raise": 18, "margin": 1.1, "zoom": 1, "open": {"door": 0.6, "door:1": 0.3}, "on": true, "mood": "night"}}}` (azimuth 0 looks at the front, 180 at the back; raise below 0 looks from underneath; `on` lights its lamps). `tools/families/sizes/<file>.json` holds the six sizes: `{"group": {"id": [[{values}, "texto em português"], ... six]}}`. A material that is missing goes in `tools/materials/<file>.json`: `{"materials": [[name, finish, "#rrggbb", texture set or null, roughness, metal, family, [pt, en], {"alpha": 0.5, "glow": 1.0}]]}`, then `python3 tools/make_materials.py`; look at the ones that exist first (`python3 tools/list_materials.py`).
