# Fitting the game (urbs)

The game keeps a copy of this repository in `references/objects` and has its plan for taking it in: `_refactor/notes/references/objects.md` and `_refactor/notes/design/port-objects.md` there. This page says what a new copy brings beside the 1,139 recipes that plan was made on, and what holds us to it. Nothing here asks the game to change its plan.

## What is held

| The game asks | Held by |
|---|---|
| A recipe has only the keys and the closed words its strict reader knows (17 records) | `reference/contract.json`, taken from the game's own copy; `check_objects.py` refuses anything else. A new key enters there only when the game has agreed |
| Identity by text, for ever | No id is given another meaning. Gone since the copy: `tower_round` (a whole tower: the game's player builds towers). No saved city can hold it, and no old number points to it |
| The C++ comes whole: C++20, no library, no exception, nothing global that changes | `tools/game_build.sh` compiles it with the flags of the game's platform `game`: C++23, `-fno-exceptions`, `-Werror=global-constructors`, `switch-enum`, `cast-qual`, `thread-safety` and the rest. The namespace is `city::objects::recipes`, so `city::Part` of the game and `Part` here no longer meet |
| Angles through `std::sin(...)` and its kin, so that the rounded ones can take their place | Only what the simulation measures needs it: `recipe.cpp`. `run.cpp` also calls `std::tan`, `std::asin`, `std::atan2`, `std::hypot` and `std::fmod`; `finish.cpp` is drawing alone |
| Pictures of 1024 at most | `check_objects.py` |

## The pieces, and who owns them

The player designs the building; the recipes are what it is built of. The whole castles that were drawn for a while are gone. What came in their place:

| id | place | what it is | by the game's table (`port-objects.md`, 4.2) |
|---|---|---|---|
| `wall_battered` | run | a wall that leans, any thickness, plinth, cordon | body: wall |
| `battlements` | run, `rest: "top"` | crown for any wall, plain or on corbels | body: guard |
| `corner_turret` | run, `rest: "top"` | turrets at the outer corners of a wall | body: guard |
| `gun_embrasure` | opening | in steps or splayed; also a deep window | body: opening |
| `portcullis`, `drawbridge` | opening | what closes a gate in a thick wall | body: opening |
| `moat` | run, `cut` with `d` | a ditch, wet or dry, a wall or a bank on each side | a lot's ground |
| `earth_bank` | run | a rampart, a berm | a lot's ground |
| `palisade` | run | split trunks, a walk behind, a gate | body: fence |
| `sentry_box` | ground | a box of boards | a lot's piece |
| `plate` | structure | gained `bevel`: its upper edge cut back all round | body: plate |

`rest: "top"` was already a word of the recipes: here it says that the run lies on the head of a wall drawn along the same line. `cut` with `w` and `d` on a run: the ditch is `d` wide all along the path.

## A wall drawn by the player, with holes in it (`native/run.h`)

Where the body gives the wall's solid, nothing of this is needed: a recipe is its lining. Where the recipe *is* the wall, three calls make it:

```cpp
using namespace city::objects::recipes;
std::vector<Place> where = places(path);                    // straights, corners, ends
std::vector<Bite> bites{{1, hole(details_of_the_window.cut.value(), sill)}};  // moved along the straight by the caller
if (Fault f = run.make(recipe, ask, where, 0, bites)) return f;   // one mesh, seen from the first place
double thick = bites[0].front - bites[0].back;              // the window's "wall": its parameter that comes from the host
double middle = (bites[0].front + bites[0].back) / 2;       // and how far from the wall's line it stands
```

- The straights are cut where two would stand in each other at an inner corner, their textures go on along the whole path, and the sides of the hole are made. A leaning wall gives the thickness at the top of the hole, so nothing stands out of it.
- Not for a run in which something moves (a fence with its gate): there each place is a mesh of its own, as before.
- The same in GDScript (`ObjectRun`) and in the studio (`run.js`); all three are held to `reference/runs.json`.

## The finish (`native/finish.h`)

Edges rounded or broken, old walls uneven, and four bytes a vertex for the shader: openness, edge, sky, a number of the part's own. It is drawing only: a function of the mesh, the materials' `wear` and a seed; the simulation never asks for it.

| Measured on this machine (g++ 13, release, one thread) | |
|---|---|
| A tower's wall, 27 m round and 9 m high, with two openings: put together | 0.2 ms, 222 triangles |
| the same, finished | about 0.25 s, 57,000 triangles near |
| middle and far | under 17,000 and 400 |

So it is a job for a worker, once the hand rests; while a handle is dragged the bare mesh is what is drawn, and the middle level serves until the near one is ready. It never goes over the triangles the object may have at that level (`most` in `objects/index.json`, three numbers), and a great body is cut no finer than 35 cm. Its key in a mesh cache is that of the bare mesh.

## Materials: what is new, all of it optional

Every key the game already reads is as it was. A material without the new ones is drawn as before.

| Key | What it holds |
|---|---|
| `own` | the mean colour of its picture, as `#rrggbb`: the picture is in true colour, and `rgb / own` is what recolours it |
| `surface` | `kind`: `plain`, `hex` (one picture laid at chance in a net of triangles, so that it never repeats) or `courses` (shifted course by course along the joints; `courses` holds their heights as shares of the picture); `spin`: 1 where it may also turn |
| `weather` | `how`: eight amounts from 0 to 1: grime, runs, damp, moss, lichen, bare edges, washed tops, change of tone; `damp_m`: how high damp climbs |
| `wear` | metres: `round`, `chip`, `uneven`, for the finish |
| `coat_over` | a coat with holes in it: `under` (another material), `keep` (share left), `patch_m`, `rgb`, `rim` |
| `soft` | true: a tuft, lit as the ground it stands on |

The shader's functions stand in `addons/objects/shaders/surface.gdshaderinc`, without a uniform of their own, so that they can be called from the game's one material; `textures/chance.png` is the only picture they need besides the material's. They are a hex tiling after Mikkelsen (JCGT 2022; his code is MIT) and noise read from that picture.

Weather belongs to the place, not to the material: `exposed` (an instance uniform, 1 in the open, 0 under a roof) takes rain, damp, moss and lichen away, and leaves wear and a little soot. `aloft` is how many metres its foot stands above the ground: water rises in the lowest metre of what stands on it, never in an upper window. `lot` (nought to seven) keeps two alike from carrying the same stains. `sheltered: true` in `objects/index.json` says how a thing usually stands; the game knows better for each one it places.

## Open

- Nothing here has run on Direct3D 12 or on a graphics card: this machine draws through SwiftShader. The game's own bench is the judge of its cost.
- The layered shader reads each picture up to three times where `hex` is used. Where that is too dear, `plain` is the fall-back: the same material without `surface`.
- Outlines drawn by the player for slabs and roofs: a parameter still cannot hold one.
