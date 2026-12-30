# City objects for Godot 4.7.2

Objects made from text recipes: change a value and the object is built again. GDScript only, nothing to compile, no other library.

## Install

1. Copy the folder `addons/objects` and the folder `objects` (recipes, `materials.json`, `textures`) into the project, both at its root.
2. Open the project once, so that Godot imports the textures and learns the new classes. Without the editor: `godot --headless --import`.
3. Recommended: Project > Project Settings > Plugins > switch on *City objects*. It imports the textures again for 3D, compressed on the
   graphics card and with smaller copies for the distance. Without it all works, but starts more slowly and takes six times the memory.

If the `objects` folder is somewhere else, say so: `ObjectLibrary.new("res://my/objects")`.

## Use

```gdscript
extends Node3D

var library: ObjectLibrary = ObjectLibrary.new() # one for the whole game

func _ready() -> void:
	var sofa: ObjectView = ObjectView.new()
	add_child(sofa)
	sofa.setup(library, &"sofa", {&"w": 2.6, &"cloth": "cloth_navy"}, 7) # what is not given is the recipe's own
	sofa.change(&"pillows", 3)

	var window: ObjectView = ObjectView.new()
	add_child(window)
	window.set_wall(0.2) # the wall it is in
	window.setup(library, &"casement", {&"w": 1.8}, 1)
	window.swing(&"leaf", 1.0) # opens as fast as a real one; open(&"leaf", 0.5) puts it there at once

	var fence: ObjectView = ObjectView.new()
	add_child(fence)
	fence.set_path(PackedVector2Array([Vector2(0, 0), Vector2(6, 0), Vector2(6, -4)])) # x and z, in metres
	fence.setup(library, &"fence_picket", {}, 1)
```

| `ObjectView` | |
|---|---|
| `setup(library, id, values, object_seed)`, `change(param, value)` | shows it; changes one value |
| `set_path(way)`, `set_wall(thickness)` | the way of a run; the wall of an opening |
| `handles()` | an `ObjectHandle` for each handle: where, along what, limits; `dragged(by)` gives the new values; `stay(before, after)` how far to move the object so that the side across from the handle stays where it is |
| `open(part, share)`, `swing(part, share)`, `moving_parts()` | doors, drawers, windows, escalators |
| `light(on)` | its lamps, and what glows |
| `set_level(level)` | 0 near, 1 medium, 2 far; `ObjectLibrary.level_at(distance, size)` says which: up to 3 m of `size` (`model.box`, longest side) near reaches 12 m and medium 40 m, larger objects keep their levels as many times further |
| `model.details` | points of use, the opening to cut, free space, facts for the player |
| `release()` | gives the meshes back; a view that is freed does so by itself |

A wall drawn along a path takes doors and windows: it gives way to them, each hears how thick the wall is there and stands in its place, also in a wall that leans.

```gdscript
	var wall: ObjectView = ObjectView.new()
	add_child(wall)
	wall.set_path(PackedVector2Array([Vector2(-4, 3), Vector2(4, 3), Vector2(4, -3)])) # going round so that the outside lies on the right hand: the front looks there
	wall.setup(library, &"wall_battered", {&"h": 5.0}, 1)
	ObjectRun.pierce(wall, [ObjectRun.Opening.new(window, 4.0)]) # its middle, metres along the path; call it again after the wall has changed
```

Objects with the same values share their meshes. Many equal ones are best drawn in one go, each at the level its distance asks:

```gdscript
	var crowd: ObjectCrowd = library.crowd(&"casement", {&"w": 1.2}, 1, places) # places: Array[Transform3D]
	add_child(crowd)
	crowd.look_from(camera.global_position) # now and then, not in every frame
```

Metres and degrees; X right, Y up, Z to the front. The origin is the middle of the foot; of a door or a window, the middle of the opening at
its foot, on the wall's axis, with +Z outside. `recipe.params` holds all a panel needs: names, kinds, limits.

A mistake in a recipe is an error in the console with the formula that has it, and the object stays as it was.

Made for the Forward+ renderer. The Compatibility renderer shows it too, but adds shadowed light to the rest in the wrong space, so all looks
too bright there.

## Files

`formula.gd` reads a formula, `recipe.gd` is `recipe.py` in GDScript, `mesher.gd` is the studio's `mesh.js`, `object_library.gd` keeps recipes,
materials and meshes, `object_view.gd`, `object_crowd.gd` and `object_handle.gd` are for the scene, `shaders/` has one shader for each family
of materials, `plugin.gd` sees to the textures.

## Tests

```
godot --headless --path <project> --script res://addons/objects/tests/run_tests.gd
```

The exit code is 0 when there is no fault. `-- only=sofa,table` tests those alone. `tests/golden.json` and `tests/examples/` are copies of the
project's `reference/golden.json` and `examples/objects/`; to test against the originals: `-- golden=<path> examples=<path>`.

## What was tested

With Godot 4.7.2 on Linux, without a graphics card:

- In a new, empty project with only the two folders copied in: the import, the editor, the example above and the tests, without an error or a
  warning. Every script also with every GDScript warning turned into an error, those of `res://addons` included.
- Every run of the list along three paths, put together as one body, one of them with a hole in it, against `tests/runs.json` (a copy of `reference/runs.json`, which `node tools/run_test.mjs --gold` writes).
- All values of `golden.json`; 1,071 recipes at three levels, 5,208 more builds at the ends of their values.
- Mesh for mesh against the studio's `mesh.js`, by sums over each mesh: as many triangles, the same area, places and normals. Texture
  coordinates differ only where two directions tie, on rounded edges and equal sides.
- The shaders in the Forward+ renderer, drawn by a processor (SwiftShader), in the demo's places by day and by night.
- An exported pack, with one place of the demo and the tests of three recipes.

Not tested: a real graphics card, and so no number of its speed or memory; Windows; the Mobile renderer.

## Measure

`demo/measure.tscn` sets out 5,000 objects and writes frames per second, milliseconds of graphics card and processor, draw calls, triangles,
video memory and how long an object takes to be built again. See `demo/README.md`.
