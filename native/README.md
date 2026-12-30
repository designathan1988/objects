# The recipes in C++

`recipe.py` and `studio/js/mesh.js` for the game's core: C++20 and its standard library, nothing else. A recipe is read and compiled once; after that no name is looked up.

| File | What |
|---|---|
| `recipe.h`, `recipe.cpp` | JSON, formulas, `settle`, `build`, `named`, `details`, and the sums `flat`, `bent`, `corners`, `bounds`, `sides`, `triangles` |
| `mesh.h`, `mesh.cpp` | parts to triangles, by material and by what moves together |
| `test.cpp` | holds all of it to `reference/golden.json`, then draws every recipe of `objects/objects` |
| `bench.cpp` | how long each object takes to be built again |

## Build

```
cmake -S native -B /tmp/city && cmake --build /tmp/city -j2
/tmp/city/city_objects_test              golden.json, then every recipe
/tmp/city/city_objects_bench             the table of times; also --turns N, --len metres, --level L, ids
```

In the game: `add_subdirectory(native)` and link `city_objects`. Tried with g++ 13 and clang++ 18, both on GCC's library; not yet with Visual Studio, nor with LLVM's own library, which reads a `double` with `std::from_chars` only from version 20 on. Without CMake, give the compiler `-ffp-contract=off` (`/fp:precise`): a product and a sum joined into one step change the last decimal from one processor to another.

## Use

```cpp
city::objects::recipes::Recipe recipe;                                                      // read once, kept
if (city::objects::recipes::Fault f = city::objects::recipes::Recipe::read(text, recipe)) return log(f.text);
city::objects::recipes::Built built; city::objects::recipes::Details details; city::objects::recipes::Mesh mesh;                // kept while the object is dragged
city::objects::recipes::Ask ask;
ask.seed = 7;
ask.choose("w", 2.4);                                                     // a number, true or false, or a name
ask.choose("wood", "walnut#804020");
if (city::objects::recipes::Fault f = recipe.build(ask, built)) return log(f.text);
if (city::objects::recipes::Fault f = recipe.details(ask, details)) return log(f.text);
if (city::objects::recipes::Fault f = mesh.make(built, 0, details.each)) return log(f.text);
for (const city::objects::recipes::Bucket& b : mesh.buckets()) draw(b.material, b.position.all(), b.normal.all(), b.uv.all(), b.index.all());
```

- A run also needs `ask.len` and `ask.turn`; its corner and its end are `recipe.build(ask, built, city::objects::recipes::List::corner)` and `List::end`.
- `settle` gives each parameter's value, with its least, greatest and step. A value beyond its limits is held to them.
- `Bucket::moving` and `which` say which thing of `details.moving` moves it: the same `id` and `index`.
- `city::objects::recipes::value` reads one formula alone, such as a parameter's `when`.

## Faults, threads, memory

- Nothing here throws, except `std::bad_alloc` when memory ends. Whatever may fail gives a `Fault`, true when something went wrong, with the reason in words. After a fault, what was being filled is not to be used.
- Nothing global ever changes. A `Recipe` never changes once read: any number of threads may build from the same one at once. `Built`, `Details` and `Mesh` belong to one thread at a time.
- `Built` and `Details` own the numbers their spans point to, until the next build into them, and hold on to the compiled recipe. A `Mesh` holds nothing of either.
- Kept and used again, they ask for no memory once they have grown to the object's size. The first build into new ones takes up to three times as long.

## How it is made fast

A formula becomes steps over numbered places. What does not change from copy to copy is worked out once, the rest for sixteen copies side by side. An outline is cut into triangles again only when it is another one, and copies that differ only in place, turn and material take the vertices of the first.

## Where it differs from the others

It follows `recipe.py` wherever `recipe.js` differs, and gives the vertices of `mesh.js` one for one. Two things hang on the last decimal, in both: which of its two axes a `joined` face at exactly 45 degrees takes its texture from, and which of two bridges of one length leads to a hole. There the two may choose differently, each time rightly.

What it refuses is what `recipe.py` and its checker refuse (a part with too few sizes or points already in `build`), but for two things. A count over 65536 of a moving thing, a light or an anchor is a fault here; `recipe.py` has no limit. And where a part's `when` is nought for all its copies, its own `let` is not worked out, so a fault in it is not told.
