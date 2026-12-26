# Making a batch of the second list

For whoever makes some of the objects of `reference/proposed_objects.csv` (the column `what_it_opens` says what each is for). The owner is demanding, looks at everything large, and has said two things that rule all others: quality like the real thing, and no more slowness.

## Read, once, in this order

`docs/FAMILIES.md` and `docs/HOW_TO_ADD.md` whole; `tools/families/lib.py`; `tools/families/walls_world.py`, the model of this list; one finished family close to yours. `docs/BRIEF.md` (Portuguese) is the contract. Not more: start.

## The round: three objects at a time, and none passes without the coordinator

The first 43 of this list were made fast and badly: drawn from memory beside photographs of something else, judged on small pictures, called done by the one who made them. So:

1. **The photographs are given**: `sheets/work/refs/<id>/`, and what to see in each in `docs/REVIEW.md`. Open every one. Write down what carries what, how many, how thick, how the parts meet. If one is missing or does not show what you need, search by the name of a real building (`tools/photos.py`), and say so.
2. **Take three objects, no more.** Draw them from the photographs, with the room for triangles that carved work has now (`triangles_most_carved` in `reference/rules.json`).
3. `python3 tools/make.py <file>.py --only id,id,id --ways`. Open `sheets/work/make/<id>.png` alone, beside photograph 1. Write at least five differences between the two; mend them; draw again; until the differences left are not worth a word. Then the sheet of ways: near where it has most to see, from below (loose ends, holes and ragged backs show there), medium and far (same outline, same tones, nothing black, nothing upside down: the measure lets that pass), back, ends, options.
   **Judge it beside the photograph, at the same size and from the same side, never alone.** Alone, a clean new thing looks good; beside the real one it shows what is missing: proportion, thickness, the carving that fills every ground, wear and colour. What was made by a human hand (figures, capitals, carving) is drawn by measure: lay the outline of the photograph over yours and read the differences in numbers.
4. **Send the three to the coordinator by SendMessage ("main")**: ids, and for each what still differs from the photograph. Go on with the next three while you wait. What comes back with faults is mended before anything else.
5. `--done` only for what the coordinator accepted.

## What is asked of each

- It looks like its photograph, from the front, the back, above, and inside where one goes in. Nothing floats, nothing crosses, nothing ends in the air, no black hole where a face is missing, no two faces in one plane.
- It is rebuilt, never stretched: thicknesses are numbers or gentle clamps, what repeats is counted. The ranges are wide enough for the use the list gives it (a nave, a keep, a stadium), as the limits allow.
- Options are what makes it serve many styles: two to four real variants, each seen by you. No parameter that does nothing.
- What opens in life opens, what lights lights. People can sit, stand and walk where they would (`anchors`).
- Names in Portuguese and English. **Everything written on an object is in English.** No brand, no copied artwork, no real person's face, no holy text: ornament and geometry instead. Places of worship are treated with respect and true to their tradition.
- `source`, in English: "Usual sizes: ..." with real ranges you are sure of. **Never the number of a standard you have not read.**
- Fire, foam, thatch and leaves never look like cut paper.
- A wall opening that is not a plain arch: `cut` a rectangle and draw the piece of wall that fills its corners, with a material parameter for the wall's finish. `cut` knows only `w`, `h` and a round `rise`.
- Limits: `reference/rules.json` (parts, triangles near, medium and far; times four when grown).

## So that several can work at once

- Yours: your family file(s), `tools/materials/<file>.json`, `tools/families/looks/<file>.json`. Nothing else is changed: not `lib.py`, `parts.py`, the interpreters, the studio, the checker, the tools or `reference/objects.csv`. If something is missing there, or a row has the wrong place or group, say exactly what in the report and work around it meanwhile.
- No git, no page, no gallery, no whole checker, no Godot, no browser of your own, no `sleep`. `make.py` queues by itself.
- Scratch files only in a folder of your own under the session's scratchpad. Downloaded pictures are only looked at.
- Rides: `city.rides` takes only what your task names.

## The report, in at most 20 lines

What is made; what you looked at; what does not satisfy you and why; what you did not check; what was missing in the tools. Claim nothing you did not see.
