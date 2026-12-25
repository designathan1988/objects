# Continue the city objects

You are taking over the parametric objects of a commercial city-building game (Godot 4.7.2, Forward+, Direct3D 12, C++ core). `city-objects-source.zip` is the whole project; `city-objects-sheets.zip` holds only the large sheets of phase 1 (`sheets/phase1/`), to be laid over it. **Phase 1 is finished: 614 of 1,048 objects.** Your work is what stands under "What to do now", then phase 2, then phase 3.

## Read first, in this order

1. `docs/BRIEF.md`: the owner's own words, in Portuguese. It is the contract. Where this file and the brief differ, the brief wins.
2. `README.md`: what is where, and how to run each test.
3. `docs/HOW_TO_ADD.md`: the recipe, the shapes, the coordinates.
4. `docs/FAMILIES.md`: how recipes are written in families, and what goes wrong.
5. `recipe.py`, whole. Then one finished family close to what you will write.

Then say in a few lines what your environment has and what it lacks, and start. Do not ask what the brief already answers.

## How to work with the owner

- Write to the owner in Brazilian Portuguese, in short sentences. Code, file names, folders, documents and every other artefact are in English. Object names are in Portuguese and English; the texts of the page are in Portuguese.
- Work fast. The owner asked for parallel agents "keeping the necessary rigour". Give each agent its own family files, so that no two write the same file, and look at everything they deliver yourself.
- Show large images at each stage without being asked. Look at each one first and repair what is ugly.
- Say plainly what was not tested. Never invent a performance number or the number of a norm.
- When the checker complains, repair the recipe, never the checker.
- Save at every finished group. The archive comes without git history: start with `git init` and one commit. In a temporary machine, also send the owner a new archive at every stage.

## Set up

- Python 3.11 or later. The checker, the interpreters and the families need nothing else; `tools/make_*.py` and the pictures need `numpy` and `Pillow`.
- Node 20 or later with Playwright and its Chromium, for the pictures, the sheets and the tests of the page. If it is not found, set `PLAYWRIGHT` to the folder that holds `node_modules`.
- ImageMagick (`convert`, `montage`), for the sheets.
- Godot 4.7.2. A C++20 compiler and CMake.
- Two browser renders at a time at most when there is no graphics card.

Prove that the archive arrived whole before you change anything:

```
python check_objects.py objects --phase 1        "614 objects, no fault", 4 to 5 minutes
node recipe.js                                   "11966 values, all the same"
node tools/test_mesh.mjs                         "100 meshes, no fault"
node tools/test_page.mjs                         "12 tests, no fault"
```

## What is proved

All of this was run on the final recipes, on a Linux cloud machine without a graphics card.

| What | Result |
|---|---|
| The contract, whole, phase 1 | 614 objects, no fault |
| `tools/extremes.py`: several measures at their ends at once | 614 objects, no fault |
| `golden.json` in JavaScript, GDScript and C++ | all the same |
| The mesher on every recipe, about 348,000 meshes | no fault |
| C++ on every recipe | no fault |
| Godot, in a new empty project, warnings as errors | import, 614 objects shown, 4,030 handles, 761 moving things: no fault |
| The page, driven as a person would, plain and packed | 12 tests, no fault |
| Near, medium and far (`tools/levels.mjs`) | the 97 that stood out were repaired and looked at; the whole list was not measured again |
| The 73 pieces of today's game | exported in order; 45 are baked from recipes, the other 28 belong to phase 2 and keep the game's own data until then |

After those runs only the panel's rule for the leaf colour of the two ipês changed, and it passed the checker.

## What is not proved: say so whenever it matters

- A real graphics card, Windows, Direct3D 12, touch, and browsers other than Chromium.
- The brief's speed goals. The C++ rebuild had a median under 0.1 ms on a busy cloud machine. In the page most objects are rebuilt in under 4 ms, but some took 6 to 7 ms there (`attic`, `kitchen_tower`, `chandelier`). Measure with `node tools/bench.mjs`, and ask the owner to run `demo/measure.tscn` on their own machine.
- In Godot, GDScript rebuilds a large bookshelf in 40 to 60 ms: a drag may stutter there. The C++ core is the cure.
- The numbers of norms in `source` (NBR 9050, 14006, 16071, 5419, NM 195, CONTRAN, CONAMA, RBAC 155 and others) came from memory. They must be checked in the official texts before the game is sold.
- `tools/godot_view/view.sh`: its parts worked, but the script was tidied afterwards and not run again.

## What to do now

1. **Update the page online.** The owner tries the objects at https://claude.ai/artifact/PiAepSntwMTN8FUhxtC5Yo (private, slug `b7e87e4d-54b4-4357-a501-96a23acdd88c`). It shows the 614 objects from before the last repairs and lacks the "Esvaziar" and "Como veio" buttons. Run `python tools/pack_page.py`, test it with `PAGE=/dist/page/index.html node tools/test_page.mjs`, then update that same artifact with the files of `dist/page`: 256 files and 64 MB at most in one call, so send the textures apart. If you cannot reach it, make a new one and give the owner the link.
2. **Look at the demo's lot at night in Godot.** The street, the room and the front were looked at (`sheets/godot/night.jpg`); the lot was not.
3. **Make the sheets again where they are older than the repairs.** In `sheets/phase1/` only `build_stairs.jpg` is new. The others show the objects as they come, which did not change, except `bay_window`, `bike_station`, `shop_counter`, `shrub_flowering` and `flower_bed`; the `_sizes` sheets may show older extremes.
4. **Repair the weak points below**, then start phase 2.

### Known weak points

- `piano`, as a grand: the stick crosses the lid when it is half open.
- `awning`: the arms stay where they are when the cloth folds.
- `toilet`: the seat passes through the closed lid if it is lifted alone.
- `crash_cushion` has a nose at both ends.
- Racks that slide out can do so with the door shut.
- The light of a lamp that moves (track, desk lamp) stays where it was.
- `library_shelf`, at its largest, looks half empty.
- `floor_raised` over about 50 m²: the plates grow beyond the size chosen, to stay under 600 parts.
- Some handles stop having effect near an end, because one measure limits another inside the recipe. The checker does not take a sum as `min` or `max`, so the limit cannot be shown in the panel.
- The page's Godot twin looks too bright in the Compatibility renderer. The game uses Forward+.

## Phase 2: 361 objects, then phase 3: 73

The list is `reference/objects.csv`. Take the groups in this order, whole ones only.

**Phase 2**

| Kind | Groups |
|---|---|
| build | lot_special 18, systems 32 |
| interior | culture 18, decor 26, electronics 17, health 20, hotel_bank 9, industry 25, kids 10, laundry 8, security_transit 17, sport 17, worship 11 |
| city | bridges 14, power 20, rail 15, sport 14, waste 12, water 24, works 20 |
| nature | ground 14 |

**Phase 3**

| Kind | Groups |
|---|---|
| city | airport 10, events 16, farm 15, telecom 8, waterfront 14 |
| interior | beauty_pets 10 |

### For each group

1. Look up the real measures of each object. Where you are not sure of a norm's number, write "Medidas de mercado".
2. Write one family file in `tools/families/`, from the helpers of `lib.py` and `parts.py`. A shape that is missing goes into all the interpreters, the meshers, the checker, `golden.json` and the documents, and you tell the owner.
3. Write how each is shown in `looks/`, and the six sizes of three of them in `sizes/`.
4. Run, until each is silent:

```
python tools/families/<file>.py
python tools/build_index.py
node tools/pictures.mjs --missing
python check_objects.py objects --only <ids>
python tools/extremes.py --only <ids>            several measures at their ends
python tools/idle.py --only <ids>                controls that do nothing: give them a "when"
node tools/levels.mjs 0 1 <ids>                  far tone under about 30, medium under about 18
```

5. Look at `node tools/side_by_side.mjs <ids> <file>.jpg`, at the sheet of the group and at the sheet of sizes. Repair, and look again.
6. Add every object to its scene: `GROUP=<group> node tools/test_page.mjs placing`.
7. Pieces with a `today` name in the list: `python tools/bake_today.py` must say it baked them. After phase 2 all 73 come from recipes.
8. Commit, and show the owner the two sheets.

### For each stage

- The whole checker with `--phase N`, `extremes.py` on all, the mesher on all, the C++ test, and Godot in a new empty project with warnings as errors.
- The four scenes, near and far, day and night. After a change in `studio/js/scenes.js`, run `node demo/from_studio.mjs`.
- Page packed, tested and updated online. Archive sent.
- A last message of a few lines: what is ready, what was not tested, what is missing.

## What this project learned the hard way

- **The checker is not enough.** It passed objects that lost their dial from afar, broke when two measures met at their ends, or showed controls that did nothing. That is why `extremes.py`, `idle.py`, `levels.mjs` and `side_by_side.mjs` exist. Use them from the first object of a group, not at the end.
- **Look at the back, from below and at the far level.** A `sheet` has one face only from afar and shades itself: use a thin box there.
- **Give the far view its own few blocks**, with the colours of the near ones. A tall white block in place of plates is seen at once.
- **Thickness, spacing and count come from real life**, and are held with `min`, `max` and `clamp`. Hold a count so that all three levels together stay under 600 parts.
- **`box` is the game's collision.** It follows what is drawn. `over`, `below` and `loose` are only for what truly spills.
- **Lamps**: a lamp with a `cone` is a spotlight aimed by `turn`; what glows throws no shadow while it is lit; above 4 m a lamp counts 2.4 times. The page and Godot do the same: change both together.
- **A recipe changed by hand is never written over by its family** (`tools/families/written.json` remembers). Change the family, not the JSON.
- **A saved scene in the browser hides a new one**: "Como veio" brings it back. The page keeps only the scenes that were changed.
- **Two agents that write the same family file lose work.** Share out files, not objects.

## Done means

What section 9 of the brief says, and also: no fault in `extremes.py`, no idle control without a reason you can name, and every sheet looked at by you.
