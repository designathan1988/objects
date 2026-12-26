# Making a batch of the second list

For whoever makes some of the objects of `reference/proposed_objects.csv` (the column `what_it_opens` says what each is for). The owner is demanding, looks at everything large, and has said two things that rule all others: quality like the real thing, and no more slowness.

## Read, once, in this order

`docs/FAMILIES.md` and `docs/HOW_TO_ADD.md` whole; `tools/families/lib.py`; `tools/families/walls_world.py`, the model of this list; one finished family close to yours. `docs/BRIEF.md` (Portuguese) is the contract. Not more: start.

## The round

1. **Photographs of your whole batch in one call**: `python3 tools/photos.py <file with id: search words>`. Open `sheets/work/photos/<id>.jpg`, search again where it shows something else (once or twice, not ten times), write the number of the best in `sheets/work/photos/<id>/pick.txt`. Draw from what they show: how it stands, what carries what, how many, how thick, which way it turns.
2. Write 6 to 10 objects at a time in your family file, the common core first.
3. `python3 tools/make.py <file>.py` : writes, checks, draws each one large beside its photograph. Open `sheets/work/make/<id>.png` **one by one**. Note every fault of every object, mend them all at once, run again: only what changed is redone.
4. `--ways` when the first picture is right: back, smallest, largest, corners, open, each option. Open every one of those sheets too. Mend, again at once.
5. `--done` for those finished. Then the next 6 to 10.

Two or three rounds for each group of objects are enough when all faults are mended together. An object goes on when you would show it to the owner without a word of excuse; what stays below that is told in the report.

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
