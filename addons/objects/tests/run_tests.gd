extends SceneTree
## The add-on's tests: godot --headless --path <project> --script res://addons/objects/tests/run_tests.gd
##
## After `--`, all optional: only=sofa,table (those recipes alone); golden=/path/golden.json examples=/path/examples/objects (the project's
## own files instead of the copies kept here). The exit code is 1 on any fault, an error or a warning of the engine included.

const Report: GDScript = preload("report.gd")
const GoldenTest: GDScript = preload("golden_test.gd")
const RecipesTest: GDScript = preload("recipes_test.gd")
const ViewsTest: GDScript = preload("views_test.gd")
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
	_materials(report, library)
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
