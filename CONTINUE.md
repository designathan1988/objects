# Continue the city objects

You are taking over the parametric objects of a commercial city-building game (Godot 4.7.2, Forward+, Direct3D 12, C++ core). The whole project is at https://github.com/designathan1988/objects (public, by the owner's choice). **The first list is finished: 1,048 objects and 23 rides (1,071).** The work now is the second list, `reference/proposed_objects.csv` (299 new objects and 11 lines that extend old ones): 30 accepted (`gallery/state.json`, `approved`, counts the paratrooper too), 38 more drawn but not accepted, the rest not begun.

## Where the second list stands (26 December 2026)

Accepted, do not touch: vault_barrel vault_groin vault_rib vault_fan shell_hypar, wall_timber_frame wall_log wall_siding wall_rammed wall_adobe wall_bamboo wall_polygonal wall_paper, portal_carved portal_iwan door_cave window_tracery window_rose, roof_asian roof_tier roof_thatch roof_horn, pyramid_stepped bell_tower, theatre_box orchestra_pit cinema_projector planetarium telescope, ride_paratrooper.

Under way, with what is still wrong (the maker was stopped in the middle; look first, some of it may be done):

| Object, family file | Still to mend |
|---|---|
| `column_figure`, columns_world | Body, cloth, locks and poses accepted. The HEAD is to be carved by the measures in `docs/REVIEW.md`, "Carved heads", seen level: egg with the narrow end down, forehead and nose one upright line, lips two soft rolls whose corners lie far back, hair parted in the middle in eight or nine fine waves. Back hair finer and shallower. The owner refused this statue once: be strict |
| `aquarium_tank`, public_sea | From the public's place right. Near: take out the golden plate, brain coral as winding ropes, cream coral with 25 to 40 thin arms, ten sides on the nearest fingers, the shark's belly fading softly, tunas at medium with a true outline |
| `roof_thai`, roofs_world | Roof, tiles, finials right. Gold as metal, not wax; the serpent a flat band with raised edge in full hooks; slats as overlapping fins; the gable one composition round the wheel; no saw teeth at medium, no white slits at far |
| `tower_round`, monuments | Form right. Wall: large weather patches, courses of unequal height, worn stones; a wall of small rough stones for the tiled kind; windows staggered, with bonded jambs; lantern inside; windows flush at far |
| `vault_catalan`, vaults_world | Drawn, never judged |
| `door_monumental`, openings_world | Drawn anew from its photographs, never judged |
| `parliament_bench`, `casino_table`, public_world | Being redone, never judged |
| `column_moorish`, columns_world | Double capital: hanging cells, double mouldings, lace as material, warm gold. Never judged since |
| `roof_polygon` roof_half_hip roof_gambrel roof_monitor roof_tented (its part 12 lacks brackets in a sum), roofs_world | MEND, see `docs/REVIEW.md` |
| the other columns, `bracket_dougong`, `entablature`, windows and doors of openings_world | REDO or MEND, see `docs/REVIEW.md` |

Then, in this order: the rest of openings, roofs, columns and Gothic pieces; vaults and free forms; monuments and fortress (gatehouse, machicolation, bastion take the merlons of tower_round: every 2.4 m, two thirds stone, 0.9 m on a parapet of 1 m, 0.45 m thick, wall 1.4 m); public places; trees and gardens (with cliff_piece REDO and tea_cups MEND); walls; facades; stairs; ceilings and floors; site; bridges; heavy works; the future; hearths, rooms, lights, worship and crafts. Last the 11 lines that extend old pieces.

**Photographs are chosen for all of them.** What to see in each is in `docs/REVIEW.md`. They are not in the repository: `python3 tools/photos.py --chosen [ids]` brings them into `sheets/work/refs/<id>/` from `reference/photographs.json`. Where an address is missing it says by which words the picture was found: search again and `--keep`.

## The method the owner asked for

The coordinator does not draw objects: they look, find why a thing is wrong, give the right reference and order it redone. Makers (agents, one family file each) read `docs/BRIEF_FOR_MAKERS.md` and send ONE object at a time.

1. `python3 tools/look.py id,2.8`, then open its pictures ONE BY ONE, large, never a sheet of many: `_beside1.png` (whole, beside the photograph), `_near`, `_below`, `_levels.jpg`; and `sheets/work/make/<id>_ways.jpg` for the options and the back.
2. Faults go back with their cause and numbers measured on the photograph. A face is measured on a head seen level, never from below.
3. What holds: `python3 tools/accept.py id` (in the background, it can take minutes), update the catalogue page, `python3 tools/make_gallery.py --sent`, commit and push.
4. **Show the owner each accepted object here in the chat, large, beside its real photograph**, with a short caption in Portuguese.
5. `node tools/speed.mjs id`: 40 ms at most to build again; `make.py` measures it too. In C++ carved objects take up to 6 ms, over the 1 ms the brief asks: tell the owner so.
6. A push after every commit, without being asked: `git push origin main` (the hook that did it lives only in the old machine).

## Read first, in this order

1. `docs/BRIEF.md`: the owner's own words, in Portuguese. It is the contract. Where this file and the brief differ, the brief wins.
2. `README.md`: what is where, and how to run each test.
3. `docs/HOW_TO_ADD.md`: the recipe, the shapes, the coordinates, what moves.
4. `docs/FAMILIES.md`: how recipes are written in families, and what goes wrong.
5. `docs/STANDARDS.md`: every standard a recipe names, where it was read, whether the shape agrees.
6. `recipe.py`, whole. Then one finished family close to what you will write.

Do not ask what the brief already answers.

## How to work with the owner

- Write to the owner in Brazilian Portuguese, in short sentences. Code, file names, folders, documents, and **every word written on an object** are in English. Object names are in Portuguese and English; the texts of the pages are in Portuguese.
- **Look for photographs before making or judging a thing, and set yours beside them from the same side.** The owner sees at once what was made from memory.
- Look at every picture yourself, large and one by one, before the owner does. A sheet of small pictures hides faults.
- Fire, foam and leaves must never look like cut paper.
- Commit and push at every step. The repository stays public.
- Say plainly what was not tested. Never invent a performance number, or the number of a standard.
- When the checker complains, repair the recipe, never the checker.
- **The list of rides is closed**: repair them, add nothing.

## Fast, without letting go of anything

The owner's word: no more slowness, and not by adding agents. What made the first 1,071 slow was measured: queues for the browser and plain waiting took two thirds of the time inside commands. So: photographs for the whole family first, one file for the family, `tools/make.py` for the round (seconds), faults mended all at once, the whole battery once a delivery. `docs/FAMILIES.md`, "Order of work", says it step by step. The first eight made that way took 14 minutes, looked at from every side.

## Set up

- Python 3.11 or later; `numpy` and `Pillow` for the textures and the pictures. Node 20 or later with Playwright and its Chromium (`PLAYWRIGHT` may point at the folder that holds `node_modules`). ImageMagick for the sheets. Godot 4.7.2. A C++20 compiler and CMake.
- Two browser renders at a time at most when there is no graphics card.

Prove that what you have is whole before you change anything:

```
python check_objects.py objects --phase 4        "1139 objects, no fault" (several minutes)
node recipe.js                                   "13394 values, all the same"
node tools/test_mesh.mjs                         "172 meshes, no fault"
node tools/test_page.mjs                         "17 tests, no fault"
```

## What is proved

Run on the final recipes, on a Linux cloud machine without a graphics card.

| What | Result |
|---|---|
| The contract, whole (`check_objects.py --phase 4`) | 1,071 objects, no fault |
| `extremes.py`: several measures at their ends at once | 1,071 objects, no fault |
| `idle.py`: controls that change nothing | none |
| `golden.json` in JavaScript, Python, GDScript and C++ | all the same |
| The mesher on every recipe | about 845,000 meshes, no fault |
| C++ on every recipe | no fault |
| Godot 4.7.2, a project with only the two folders | 1,071 objects shown, 7,177 handles, 2,700 moving things opened and closed: no fault, nothing left in memory; the demo runs |
| The page, driven as a person would, plain and packed | 17 tests, no fault |
| What a ride touches while it runs (`graze.mjs`) | wheels, bearings, cords in their pulleys; nothing else that was found |
| `negative_powers.py` | two, both in the half of a condition that is not used |
| The sheets of six sizes | every row looked at; 43 objects mended for what they showed |
| The 73 pieces of today's game | all baked from recipes |

## What is not proved: say so whenever it matters

- A real graphics card, Windows, Direct3D 12, touch, and browsers other than Chromium. Ask the owner to run `demo/measure.tscn` on their own machine.
- The brief's speed goals. A rebuild stayed under 40 ms in the page for what was measured on a busy machine; some rides took more there (`music_express`, `kamikaze`, `flying_planes`, `mexican_hat`, `bungee_trampoline`). Measure with `node tools/bench.mjs <id>` on a quiet one. In Godot, GDScript is slower than the page; the C++ core is the cure.
- **Likeness.** Every group was gone through against photographs, but a good photograph was found for only part of the objects; the rest were judged by eye and knowledge. Weakest there: office, school, hotel and security (8 of 71 with a photograph), lot (3 of 66), bridges and rail (15 of 63).
- **Standards.** Most ABNT texts are sold: many rows of `docs/STANDARDS.md` rest on pages that quote them. Have the ones that matter read in the official text before the game is sold.

## What to do next

0. **The second list**, as told at the top. A slab or a roof over any plan needs an outline drawn by the player: recipes take only measures and a path today, so all four interpreters need that first (slab_free, roof_free).
0. **Before a delivery**: `python3 tools/levels.py` over all in parts (about an hour, never yet run over all since it was written), the whole Godot test (last whole run before `shell` took `points`; 18 objects tested since), and the studio page, which does not have the newest objects nor the shapes `skin` and `shell`.
1. **What the owner decides**: `sign_no_parking` shows a P, because everything written is in English. In Brazil the sign always shows an E.
2. **Handles that stop having effect near an end**: 43 handles do nothing on 30 % or more of their way at the usual sizes, because one measure limits another inside the recipe. `recipe.py` already takes a sum as `min` or `max`; `check_objects.py` (`sets`), `extremes.py`, `idle.py`, `studio/js/panel.js` and `studio/js/app.js` take them as plain numbers. Teach those, then write the limits in the recipes.
3. **Speed on a real machine**, near, medium and far, with a city of thousands.
4. **The weak points below**, as the owner sees fit.

### Known weak points

- `tree_palm` has a longer free trunk than the photographs; `tree_mango` has few red shoots; the leaf pads of `bonsai` run together.
- `hydro_gate`: the white threads of the water are too dark in the shadow of the piers.
- `pantry`, `tool_cabinet`: with everything open, a single leaf shut by a double click goes through what is out.
- `awning`, about 1 m wide and 2 m deep: a folded elbow sticks out past the side.
- `library_shelf`, `book_cart`: the books stand in blocks of one colour.
- `coal_conveyor` over 30 m: checked by eye at five lengths only.
- `bridge_truss` as a railway over 90 m: the sleepers lie too far apart, because of the 600-part limit.
- `edging` 40 cm high: one brick stands out at the corner. `surface` at 0.5 m overflows its edging.
- `globe` grows in eight steps, one print for each ball: a `fit` that lays a picture once over a whole lathe would free it.
- The page's Godot twin looks too bright in the Compatibility renderer. The game uses Forward+.

## What this project learned the hard way

- **The checker is not enough.** It passed objects that lost their dial from afar, broke when two measures met at their ends, or showed controls that did nothing: `extremes.py`, `idle.py`, `levels.py` and `side_by_side.mjs` exist for that. It also passed rides that hit the ground: `low.mjs` and `graze.mjs` exist for that.
- **A ride is judged while it runs and when it is stopped at any moment**, the first second included.
- **Look at the back, from below, open, half open and at the far level.**
- **Thickness, spacing and count come from real life**, and are held with `min`, `max` and `clamp`. All three levels together stay under 600 parts (1,400 for rides).
- **A crown is boughs, not leaves**: one card shows a whole bough of small leaves of true size. The same holds for heaps of food and for foam.
- **A recipe changed by hand is never written over by its family** (`tools/families/written.json` remembers). Change the family, not the JSON.
- **Every texture needs a licence line**: `python tools/make_materials.py` says WITHOUT A LICENCE when one is missing.
- **Two agents that write the same file lose work.** Share out files, not objects.

## Pages the owner uses

- The catalogue of the game, whose name is Urbs, by category, with a picture of every object (what is ready of the second list is named in `gallery/state.json`, `approved`, once it was looked at): https://claude.ai/artifact/BAiajWYKKwjzjezwJpQDF7. `python tools/build_index.py`, `python tools/make_gallery.py`, update that artifact with the files of `dist/gallery_new.json`, then `python tools/make_gallery.py --sent`.
- The page to try the objects: https://claude.ai/artifact/PiAepSntwMTN8FUhxtC5Yo. `python tools/pack_page.py`, test with `PAGE=/dist/page/index.html node tools/test_page.mjs`, then update it with the files of `dist/page` (256 files and 64 MB at most in one call).

Both are private to the owner. If you cannot reach them, make new ones and give the owner the links.
