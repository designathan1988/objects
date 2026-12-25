class_name DemoMeasure
extends Node3D
## Places thousands of varied objects and measures what they cost on this machine: on the screen, and in user://measure.txt.
##
## Equal objects stand together, as a street's windows do, and share their meshes: one ObjectCrowd each, near, medium or far by its distance.
## After `--` on the command line: objects=5000 each=10 seconds=5 quit (close when done).

const _GAP: float = 0.6
const _WIDEST: float = 14.0
const _BUDGET_MS: float = 30.0 # of every frame while the objects are being placed

## How many objects in all, and how many of them are equal.
@export var objects: int = 5000
@export var each: int = 10
## How long each view is measured, after a second to settle.
@export var seconds: float = 5.0
## Close the program once it is done.
@export var quits: bool = false


## What was seen from one place.
class View extends RefCounted:
	var title: String
	var eye: Vector3
	var target: Vector3
	var walk: Vector3 = Vector3.ZERO # metres a second
	var frames: Array[float] = []
	var cpu: Array[float] = []
	var gpu: Array[float] = []
	var calls: int = 0
	var triangles: int = 0
	var levels: PackedInt32Array = PackedInt32Array([0, 0, 0])


var library: ObjectLibrary = ObjectLibrary.new()

var _crowds: Array[ObjectCrowd] = []
var _placed: int = 0
var _tried: int = 0
var _refused: Dictionary[StringName, String] = {}
var _random: RandomNumberGenerator = RandomNumberGenerator.new()
var _next: Vector2 = Vector2.ZERO # where the next crowd goes
var _deep: float = 0.0 # of the row being filled
var _wide: float = 0.0
var _views: Array[View] = []
var _now: int = -1
var _since: float = 0.0
var _last: int = 0 # the clock at the last frame: the delta of _process is smoothed and never tells of a long one
var _turn: int = 0
var _camera: DemoCamera = DemoCamera.new()
var _light: DemoLight = DemoLight.new()
var _text: Label = Label.new()
var _started: int = Time.get_ticks_msec()
var _report: String = ""
var _is_done: bool = false


func _ready() -> void:
	for said: String in OS.get_cmdline_user_args():
		var pair: PackedStringArray = said.split("=")
		match pair[0]:
			"objects": objects = pair[1].to_int()
			"each": each = pair[1].to_int()
			"seconds": seconds = pair[1].to_float()
			"quit": quits = true
	_random.seed = 7 # the same objects every time
	_wide = sqrt(float(objects)) * 3.2
	add_child(_light)
	add_child(_camera)
	_camera.far = 1000.0
	_camera.look_from(Vector3(0.0, 40.0, 40.0), Vector3(_wide / 2.0, 0.0, -_wide / 2.0))
	var layer: CanvasLayer = CanvasLayer.new()
	add_child(layer)
	_text.position = Vector2(12.0, 8.0)
	_text.add_theme_color_override(&"font_color", Color.WHITE)
	_text.add_theme_color_override(&"font_outline_color", Color.BLACK)
	_text.add_theme_constant_override(&"outline_size", 5)
	layer.add_child(_text)
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)


func _process(_delta: float) -> void:
	var clock: int = Time.get_ticks_usec()
	var passed: float = (clock - _last) / 1000000.0 if _last > 0 else 0.0
	_last = clock
	if _placed < objects and _tried < objects * 4:
		var until: int = Time.get_ticks_usec() + int(_BUDGET_MS * 1000.0)
		while _placed < objects and Time.get_ticks_usec() < until:
			_place_more()
		_text.text = "Colocando objetos: %d de %d" % [_placed, objects]
		return
	if _now < 0:
		_plan_views()
	_look()
	if _now < _views.size():
		_measure(_views[_now], passed)
	elif not _is_done:
		_is_done = true
		_finish()


# ---------------------------------------------------------------- the objects

## One more crowd: the next recipe with values of its own.
func _place_more() -> void:
	var ids: Array[StringName] = library.ids()
	var id: StringName = ids[_tried % ids.size()]
	_tried += 1
	if _refused.has(id):
		return
	var recipe: ObjectRecipe = library.recipe(id)
	if recipe == null:
		_refused[id] = "cannot be read"
		return
	var values: Dictionary[StringName, Variant] = _varied(recipe)
	var number: int = _random.randi_range(1, 1000)
	var details: ObjectRecipe.Details = recipe.details(values, number, recipe.pieces(PackedVector2Array())[0].extra)
	if details != null: # what the recipe itself refuses is told in the report
		for place: ObjectRecipe.Place in recipe.pieces(PackedVector2Array()):
			var _parts: Array[ObjectRecipe.Part] = recipe.build(values, number, place.extra, place.which)
			if not recipe.fault.is_empty():
				break
	if not recipe.fault.is_empty():
		_refused[id] = recipe.fault
		return
	var probe: ObjectLibrary.Model = library.take(recipe, values, number, PackedVector2Array(), 2)
	var box: AABB = probe.box
	library.drop(probe)
	if box.size == Vector3.ZERO or maxf(box.size.x, maxf(box.size.y, box.size.z)) > _WIDEST:
		return
	var many: int = mini(each, objects - _placed)
	var across: int = ceili(sqrt(many * (box.size.z + _GAP) / (box.size.x + _GAP)))
	var down: int = ceili(many / float(across))
	var step: Vector2 = Vector2(box.size.x + _GAP, box.size.z + _GAP)
	if _next.x + step.x * across > _wide and _next.x > 0.0:
		_next = Vector2(0.0, _next.y + _deep + 2.0)
		_deep = 0.0
	var places: Array[Transform3D] = []
	for k: int in many:
		var at: Vector3 = Vector3(step.x * (k % across) - box.position.x, -box.position.y, -step.y * floorf(k / float(across)) - box.end.z)
		places.append(Transform3D(Basis.IDENTITY, at))
	var crowd: ObjectCrowd = library.crowd(id, values, number, places)
	crowd.position = Vector3(_next.x, 0.0, -_next.y)
	add_child(crowd)
	_crowds.append(crowd)
	_placed += many
	_next.x += step.x * across + 1.0
	_deep = maxf(_deep, step.y * down)


## Values drawn about the recipe's own: sizes within a fifth, any choice, any material of the same family.
func _varied(recipe: ObjectRecipe) -> Dictionary[StringName, Variant]:
	var out: Dictionary[StringName, Variant] = {}
	for p: ObjectRecipe.Param in recipe.params:
		match p.type:
			&"choice":
				out[p.id] = p.options[_random.randi_range(0, p.options.size() - 1)]
			&"switch":
				out[p.id] = _random.randf() < 0.5
			&"material":
				var own: StringName = StringName(str(p.fallback))
				var family: String = str(library.entry(own).get("family", ""))
				if not family.is_empty() and _random.randf() < 0.5:
					var alike: Array[StringName] = library.material_names().filter(func(m: StringName) -> bool: return str(library.entry(m).get("family", "")) == family)
					own = alike[_random.randi_range(0, alike.size() - 1)]
				out[p.id] = own
			_:
				var usual: float = p.fallback
				out[p.id] = usual * _random.randf_range(0.8, 1.2)
	return out


## Levels by distance, an eighth of the crowds in each frame.
func _look() -> void:
	_turn = (_turn + 1) % 8
	for k: int in range(_turn, _crowds.size(), 8):
		var _changed: int = _crowds[k].look_from(_camera.position)


# ---------------------------------------------------------------- the measure

func _plan_views() -> void:
	var deep: float = _next.y + _deep
	_views = [
		_view("Da rua, parado", Vector3(_wide * 0.5, 1.7, -deep * 0.5), Vector3(_wide, 1.0, -deep), Vector3.ZERO),
		_view("Do alto, tudo à vista", Vector3(-6.0, 32.0, 14.0), Vector3(_wide * 0.5, 0.0, -deep * 0.5), Vector3.ZERO),
		_view("Andando a 5 m/s", Vector3(_wide * 0.2, 1.7, -deep * 0.3), Vector3(_wide, 1.0, -deep), Vector3(4.0, 0.0, -3.0)),
	]
	library.add(ObjectRecipe.new({"id": "ground", "name": {}, "place": "ground", "box": [1.0, 0.1, 1.0], "params": [], "parts": [{"shape": "box", "size": [_wide + 200.0, 0.1, deep + 200.0], "at": [_wide / 2.0, -0.102, -deep / 2.0], "material": "paving", "joined": true, "levels": [0, 2]}]}))
	var ground: ObjectView = ObjectView.new()
	add_child(ground)
	ground.setup(library, &"ground", {}, 1)
	_begin(0)


static func _view(title: String, eye: Vector3, target: Vector3, walk: Vector3) -> View:
	var v: View = View.new()
	v.title = title
	v.eye = eye
	v.target = target
	v.walk = walk
	return v


func _begin(k: int) -> void:
	_now = k
	_since = 0.0
	if k < _views.size():
		_camera.look_from(_views[k].eye, _views[k].target)


func _measure(v: View, passed: float) -> void:
	_since += passed
	_camera.position += v.walk * passed
	_text.text = "%s: %.1f s" % [v.title, _since]
	if _since < 1.0:
		return
	var viewport: RID = get_viewport().get_viewport_rid()
	v.frames.append(passed * 1000.0)
	v.cpu.append(RenderingServer.viewport_get_measured_render_time_cpu(viewport) + RenderingServer.get_frame_setup_time_cpu())
	v.gpu.append(RenderingServer.viewport_get_measured_render_time_gpu(viewport))
	if _since > 1.0 + seconds:
		for type: RenderingServer.ViewportRenderInfoType in [RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_SHADOW] as Array[RenderingServer.ViewportRenderInfoType]:
			v.calls += RenderingServer.viewport_get_render_info(viewport, type, RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME)
			v.triangles += RenderingServer.viewport_get_render_info(viewport, type, RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME)
		for level: int in 3:
			for crowd: ObjectCrowd in _crowds:
				v.levels[level] += crowd.count(level)
		_begin(_now + 1)


static func _middle(list: Array[float], share: float) -> float:
	if list.is_empty():
		return 0.0
	var sorted: Array[float] = list.duplicate()
	sorted.sort()
	return sorted[clampi(int(sorted.size() * share), 0, sorted.size() - 1)]


func _finish() -> void:
	var blind: bool = DisplayServer.get_name() == "headless"
	var lines: Array[String] = [
		"Medição de %s" % Time.get_datetime_string_from_system(false, true),
		"%s, %s, %d x %d, Godot %s" % [RenderingServer.get_video_adapter_name(), RenderingServer.get_current_rendering_method(), get_viewport().get_visible_rect().size.x, get_viewport().get_visible_rect().size.y, Engine.get_version_info()["string"]],
	]
	lines.append("%d objetos, %d receitas, %d conjuntos de valores, %d malhas agora; colocados em %.1f s" % [_placed, library.ids().size() - _refused.size(), _crowds.size(), library.mesh_count(), (Time.get_ticks_msec() - _started) / 1000.0])
	if blind: # nothing was drawn, so there is nothing to tell
		lines.append("SEM PLACA DE VÍDEO (--headless): quadros, tempos, desenhos e memória não foram medidos.")
	else:
		lines.append("Memória de vídeo: %.0f MB, das quais texturas %.0f MB e malhas %.0f MB" % [_mega(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED), _mega(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED), _mega(RenderingServer.RENDERING_INFO_BUFFER_MEM_USED)])
	lines.append("")
	for v: View in (_views if not blind else [] as Array[View]):
		var mean: float = 0.0
		for x: float in v.frames:
			mean += x / v.frames.size()
		lines.append("%s: %.0f quadros/s em média, 1 em 20 quadros passa de %.1f ms" % [v.title, 1000.0 / mean if mean > 0.0 else 0.0, _middle(v.frames, 0.95)])
		lines.append("   placa de vídeo %.2f ms (95%%: %.2f), processador %.2f ms (95%%: %.2f)" % [_middle(v.gpu, 0.5), _middle(v.gpu, 0.95), _middle(v.cpu, 0.5), _middle(v.cpu, 0.95)])
		lines.append("   %d desenhos, %d triângulos (com as sombras); objetos perto %d, médio %d, longe %d" % [v.calls, v.triangles, v.levels[0], v.levels[1], v.levels[2]])
	lines.append("")
	lines.append_array(_rebuilds())
	if not _refused.is_empty():
		lines.append("")
		lines.append("Receitas recusadas:")
		for id: StringName in _refused:
			lines.append("   %s: %s" % [id, _refused[id]])
	_report = "\n".join(PackedStringArray(lines))
	print(_report)
	var file: FileAccess = FileAccess.open("user://measure.txt", FileAccess.WRITE)
	if file != null and file.store_string(_report + "\n"):
		print("Gravado em ", ProjectSettings.globalize_path("user://measure.txt"))
	_text.text = _report + "\n\nGravado em %s\nW A S D para voar" % ProjectSettings.globalize_path("user://measure.txt")
	if quits:
		get_tree().quit()


static func _mega(what: RenderingServer.RenderingInfo) -> float:
	return RenderingServer.get_rendering_info(what) / 1048576.0


## How long an object takes to be made again while a handle is dragged: its width moves back and forth, 60 times.
func _rebuilds() -> Array[String]:
	var out: Array[String] = ["Refazer um objeto ao arrastar a largura (perto; em GDScript, neste processador):"]
	for id: StringName in [&"sofa", &"bookshelf", &"casement", &"table", &"stair_straight", &"fence_picket"] as Array[StringName]:
		if not library.ids().has(id):
			continue
		var view: ObjectView = ObjectView.new()
		add_child(view)
		view.setup(library, id, {}, 1)
		var param: StringName = &"w" if view.numbers().has(&"w") else &"h"
		var limits: PackedFloat64Array = view.recipe.limits_of(param)
		var all: Array[float] = []
		var sums: Array[float] = []
		var mesh: Array[float] = []
		var hand: Array[float] = []
		for k: int in 60:
			var start: int = Time.get_ticks_usec()
			view.change(param, lerpf(limits[0], limits[1], 0.35 + 0.3 * pingpong(k / 20.0, 1.0)))
			all.append((Time.get_ticks_usec() - start) / 1000.0)
			sums.append(view.model.sums_ms)
			mesh.append(view.model.mesh_ms)
			hand.append(view.model.hand_ms)
		out.append("   %s: %.1f ms (95%%: %.1f), contas %.1f, triângulos %.1f, entrega %.1f; %d triângulos" % [id, _middle(all, 0.5), _middle(all, 0.95), _middle(sums, 0.5), _middle(mesh, 0.5), _middle(hand, 0.5), view.model.triangles])
		view.release()
		view.queue_free()
	return out
