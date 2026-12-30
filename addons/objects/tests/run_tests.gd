extends SceneTree
## The add-on's tests: godot --headless --path <project> --script res://addons/objects/tests/run_tests.gd
##
## After `--`, all optional: only=sofa,table (those recipes alone); golden=/path/golden.json examples=/path/examples/objects (the project's
## own files instead of the copies kept here). The exit code is 1 on any fault, an error or a warning of the engine included.

const Report: GDScript = preload("report.gd")
const GoldenTest: GDScript = preload("golden_test.gd")
const RecipesTest: GDScript = preload("recipes_test.gd")
const ViewsTest: GDScript = preload("views_test.gd")
const RunsTest: GDScript = preload("runs_test.gd")
const HERE: String = "res://addons/objects/tests"
const MOST_FRAMES: int = 300

var _frames: int = 0


func _initialize() -> void:
	var said: Dictionary[String, String] = {"golden": HERE + "/golden.json", "examples": HERE + "/examples", "only": ""}
	for word: String in OS.get_cmdline_user_args():
		said[word.get_slice("=", 0)] = word.get_slice("=", 1)
	var report: Report = Report.new()
	OS.add_logger(report)
	var golden: GoldenTest = GoldenTest.new(report)
	golden.run(said["golden"], said["examples"])
	var library: ObjectLibrary = ObjectLibrary.new()
	var ids: Array[StringName] = []
	for id: StringName in library.ids():
		if said["only"].is_empty() or said["only"].split(",").has(String(id)):
			ids.append(id)
	var recipes: RecipesTest = RecipesTest.new(report, library)
	recipes.run(ids)
	var runs: RunsTest = RunsTest.new(report, library)
	var gold: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(HERE + "/runs.json"))
	runs.run(ids, gold)
	_materials(report, library)
	_plates(report)
	_reach(report)
	var views: ViewsTest = ViewsTest.new(report, library, self)
	await views.run(ids)
	print("no fault" if report.faults == 0 else "%d faults" % report.faults)
	OS.remove_logger(report)
	quit(1 if report.faults > 0 else 0)


## A script that breaks off stops silently in Godot: the tests take a few frames, so after many they are lost.
func _process(_delta: float) -> bool:
	_frames += 1
	if _frames == MOST_FRAMES:
		print("the tests broke off")
		quit(1)
	return false


## Plates with holes in straight rows: nothing is lost and nothing is covered twice.
## The level for a distance: as the README says up to 3 m, and as many times further as an object is larger.
func _reach(report: Report) -> void:
	var asked: Array[Vector3] = [Vector3(11, 1, 0), Vector3(13, 1, 1), Vector3(41, 3, 2), Vector3(13, 6, 0), Vector3(25, 6, 1), Vector3(200, 60, 0), Vector3(900, 60, 2), Vector3(41, 0, 2)]
	for q: Vector3 in asked: # how far, how large, which level
		if ObjectLibrary.level_at(q.x, q.y) != int(q.z):
			report.wrong("level_at(%s, %s) is %d, not %d" % [q.x, q.y, ObjectLibrary.level_at(q.x, q.y), int(q.z)])


func _plates(report: Report) -> void:
	for columns: int in range(1, 7):
		for rows: int in range(1, 7):
			var w: float = 1.0 / columns
			var h: float = 1.0 / rows
			var all: PackedFloat64Array = PackedFloat64Array([0.0, 0.0, 1.0, 0.0, 1.0, 1.0, 0.0, 1.0])
			var from: Array[int] = [0, 4]
			for i: int in columns:
				for j: int in rows:
					var x: float = (i + 0.2) * w
					var y: float = (j + 0.2) * h
					all.append_array(PackedFloat64Array([x, y, x, y + h * 0.6, x + w * 0.6, y + h * 0.6, x + w * 0.6, y]))
					from.append(from[-1] + 4)
			var sum: float = 0.0
			var faces: PackedInt32Array = ObjectMesher.cut(all, from)
			for k: int in range(0, faces.size(), 3):
				var a: int = faces[k] * 2
				var b: int = faces[k + 1] * 2
				var c: int = faces[k + 2] * 2
				sum += absf((all[b] - all[a]) * (all[c + 1] - all[a + 1]) - (all[b + 1] - all[a + 1]) * (all[c] - all[a])) / 2.0
			if absf(sum - 0.64) > 1e-9:
				report.wrong("a plate with %d x %d holes: %.4f of it, 0.64 wanted" % [columns, rows, sum])


## Every material can be made, both ways and lit, and finds its pictures.
func _materials(report: Report, library: ObjectLibrary) -> void:
	var shaders: Dictionary[String, int] = {}
	for name: StringName in library.material_names():
		for lit: bool in [false, true]:
			for double: bool in [false, true]:
				var m: ShaderMaterial = library.material(name, double, lit)
				var file: String = m.shader.resource_path.get_file().get_basename()
				if not double and not lit:
					shaders[file] = shaders.get(file, 0) + 1
	var leaf: ShaderMaterial = library.material(&"leaf", true, false, &"leaf")
	if leaf.get_shader_parameter(&"colour_map") == null:
		report.wrong("a leaf's card has no picture")
	report.done("%d materials: %s" % [library.material_names().size(), shaders])
