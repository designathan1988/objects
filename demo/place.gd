class_name DemoPlace
extends Node3D
## One of the four places, put together with the add-on. Keys: 1 to 4 another place, N day or night, O open and close, L level of distance,
## V another seed, H handles, C the other camera, M the measurement.

const _LEVELS: Array[String] = ["perto", "médio", "longe"]

@export var which: StringName = &"room"

var library: ObjectLibrary = ObjectLibrary.new()
var views: Array[ObjectView] = []

var _place: DemoPlaces.Place
var _wall_nodes: Array[Node3D] = []
var _on_wall: Dictionary[ObjectView, int] = {}
var _always_on: Array[ObjectView] = []
var _rooms: Array[MeshInstance3D] = []
var _light: DemoLight = DemoLight.new()
var _camera: DemoCamera = DemoCamera.new()
var _text: Label = Label.new()
var _marks: Node3D = Node3D.new()
var _night: bool = false
var _open: bool = false
var _near: bool = false
var _level: int = 0


func _ready() -> void:
	_place = DemoPlaces.place(which)
	add_child(_light)
	add_child(_camera)
	add_child(_marks)
	_camera.fov = _place.fov
	_camera.far = 400.0
	_camera.look_from(_place.eye, _place.target)
	var layer: CanvasLayer = CanvasLayer.new()
	add_child(layer)
	_text.position = Vector2(12.0, 8.0)
	_text.add_theme_color_override(&"font_color", Color.WHITE)
	_text.add_theme_color_override(&"font_outline_color", Color.BLACK)
	_text.add_theme_constant_override(&"outline_size", 5)
	layer.add_child(_text)
	_scenery("%s_ground" % which, _place.parts, self)
	for item: DemoPlaces.Item in _place.items:
		_put(item)
	for k: int in _place.walls.size():
		_wall_nodes.append(_cut(k))
	for box: AABB in _place.rooms:
		_rooms.append(_lit_room(box))
	set_night(false)


## Scenery is a recipe like any other, only that it comes from no file.
func _scenery(id: String, parts: Array[Dictionary], under: Node3D) -> void:
	library.add(ObjectRecipe.new({"id": id, "name": {}, "place": "ground", "box": [1.0, 1.0, 1.0], "params": [], "parts": parts}))
	var view: ObjectView = ObjectView.new()
	under.add_child(view)
	view.setup(library, StringName(id), {}, 1)


func _put(item: DemoPlaces.Item) -> void:
	var view: ObjectView = ObjectView.new()
	add_child(view)
	if item.wall >= 0:
		view.set_wall(_place.walls[item.wall].thick)
	view.set_path(item.path)
	view.setup(library, item.id, item.values, item.seed_number)
	if item.wall >= 0:
		var w: DemoPlaces.Wall = _place.walls[item.wall]
		view.transform = _stands(w) * Transform3D(Basis.IDENTITY, Vector3(item.along, item.y + _sill(view), 0.0))
		_on_wall[view] = item.wall
	else:
		view.position = Vector3(item.at.x, item.y, item.at.y)
		view.rotation_degrees.y = item.turn
	if item.on:
		_always_on.append(view)
	views.append(view)


static func _stands(w: DemoPlaces.Wall) -> Transform3D:
	return Transform3D(Basis(Vector3.UP, deg_to_rad(w.turn)), w.at)


static func _sill(view: ObjectView) -> float:
	return view.numbers().get(&"sill", 0.0)


## A wall with the holes its openings cut: two skins, the outer one thick and the inner one thin.
func _cut(index: int) -> Node3D:
	var w: DemoPlaces.Wall = _place.walls[index]
	var half: float = w.length / 2.0
	var holes: Array[Array] = []
	var bites: Array[Array] = [] # a hole down to the ground is a bite out of the outline
	for view: ObjectView in _on_wall:
		if _on_wall[view] != index or view.model == null:
			continue
		var cut: Dictionary[StringName, float] = view.model.details.cut
		var at: Vector3 = _stands(w).affine_inverse() * view.position
		var wide: float = cut[&"w"] / 2.0
		var rise: float = cut.get(&"rise", 0.0)
		var top: float = at.y + cut[&"h"]
		if at.y > 0.002:
			holes.append([[at.x - wide, at.y], [at.x + wide, at.y], [at.x + wide, top - rise, 0.0, rise], [at.x - wide, top - rise]])
		else:
			bites.append([at.x, [[at.x - wide, 0.0], [at.x - wide, top - rise, 0.0, -rise], [at.x + wide, top - rise], [at.x + wide, 0.0]]])
	bites.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	var line: Array = [[-half, 0.0]]
	for bite: Array in bites:
		var points: Array = bite[1]
		line.append_array(points)
	line.append_array([[half, 0.0], [half, w.high]])
	if w.notch != Vector3.ZERO:
		line.append_array([[w.notch.y, w.high], [w.notch.y, w.notch.z], [w.notch.x, w.notch.z], [w.notch.x, w.high]])
	line.append([-half, w.high])
	const SKIN: float = 0.02
	var inner: Array = line.map(func(q: Array) -> Array:
		var out: Array = q.duplicate()
		var x: float = q[0]
		out[0] = clampf(x, -half + w.inset, half - w.inset)
		return out)
	var node: Node3D = Node3D.new()
	add_child(node)
	node.transform = _stands(w)
	_scenery("%s_wall_%d" % [which, index], [
		{"shape": "prism", "size": [w.thick - SKIN], "points": line, "holes": holes, "at": [0.0, 0.0, SKIN / 2.0], "material": w.outside, "joined": true, "levels": [0, 2]},
		{"shape": "prism", "size": [SKIN], "points": inner, "holes": holes, "at": [0.0, 0.0, -w.thick / 2.0 + SKIN / 2.0], "material": w.inside, "joined": true, "levels": [0, 2]},
	], node)
	return node


## A lit room seen through a window: a warm box, seen from inside.
func _lit_room(box: AABB) -> MeshInstance3D:
	var shape: BoxMesh = BoxMesh.new()
	shape.size = box.size
	var glow: StandardMaterial3D = StandardMaterial3D.new()
	glow.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	glow.cull_mode = BaseMaterial3D.CULL_FRONT
	glow.albedo_color = Color(0.68, 0.54, 0.38)
	shape.material = glow
	var x: MeshInstance3D = MeshInstance3D.new()
	x.mesh = shape
	x.position = box.get_center()
	x.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(x)
	return x


func set_night(night: bool) -> void:
	_night = night
	library.lumen = 0.03 if night else 0.012
	_light.set_night(night, which == &"room")
	for x: MeshInstance3D in _rooms:
		x.visible = night
	for view: ObjectView in views:
		view.light(false)
		view.light(night or _always_on.has(view))
	_tell()


func set_level(level: int) -> void:
	_level = level
	for view: ObjectView in views:
		view.set_level(level)
	_tell()


func open_all(opens: bool) -> void:
	_open = opens
	for view: ObjectView in views:
		for part: StringName in view.moving_parts():
			view.swing(part, 1.0 if opens else 0.0)


func show_near(near: bool) -> void:
	_near = near
	_camera.look_from(_place.near_eye if near else _place.eye, _place.near_target if near else _place.target)


## A dot at each handle: what a game would let the player drag.
func show_handles(shown: bool) -> void:
	for x: Node in _marks.get_children():
		x.queue_free()
	if not shown:
		return
	var dot: SphereMesh = SphereMesh.new()
	dot.radius = 0.04
	dot.height = 0.08
	var paint: StandardMaterial3D = StandardMaterial3D.new()
	paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	paint.no_depth_test = true
	paint.albedo_color = Color(0.95, 0.6, 0.1)
	dot.material = paint
	for view: ObjectView in views:
		for h: ObjectHandle in view.handles():
			var x: MeshInstance3D = MeshInstance3D.new()
			x.mesh = dot
			_marks.add_child(x)
			x.global_position = view.to_global(h.at)


func _unhandled_key_input(event: InputEvent) -> void:
	var key: InputEventKey = event
	if not key.pressed or key.echo:
		return
	match key.keycode:
		KEY_1, KEY_2, KEY_3, KEY_4:
			_go("res://%s.tscn" % DemoPlaces.names()[key.keycode - KEY_1])
		KEY_M:
			_go("res://measure.tscn")
		KEY_N:
			set_night(not _night)
		KEY_O:
			open_all(not _open)
		KEY_L:
			set_level((_level + 1) % 3)
		KEY_C:
			show_near(not _near)
		KEY_H:
			show_handles(_marks.get_child_count() == 0)
		KEY_V:
			for view: ObjectView in views:
				view.setup(library, view.recipe.id, view.values, view.object_seed + 1)


func _go(scene: String) -> void:
	if get_tree().change_scene_to_file(scene) != OK:
		push_error("no scene %s" % scene)


func _process(_delta: float) -> void:
	if not _place.cutaway:
		return
	for k: int in _wall_nodes.size(): # walls that stand between the eye and the room step aside, with what hangs on them
		var out: Vector3 = _wall_nodes[k].basis.z
		var seen: bool = (_camera.position - _wall_nodes[k].position).dot(out) < 0.25
		_wall_nodes[k].visible = seen
		for view: ObjectView in _on_wall:
			if _on_wall[view] == k:
				view.visible = seen


func _tell() -> void:
	var triangles: int = 0
	for view: ObjectView in views:
		triangles += view.model.triangles if view.model != null else 0
	_text.text = "%s\n%d objetos, %d triângulos, nível %s\n1-4 lugar   N noite   O abrir   L nível   C câmera   V variar   H alças   M medir\nWASD QE voar, botão direito olhar" % [_place.title, views.size(), triangles, _LEVELS[_level]]
