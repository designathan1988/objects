class_name DemoPlace
extends Node3D
## One of the four places of the studio, put together with the add-on. Keys: 1 to 4 another place, N day or night, O open and close, L level of distance,
## V another seed, H handles, C the other camera, M the measurement.

const _LEVELS: Array[String] = ["perto", "médio", "longe"]

@export var which: StringName = &"room"

## An object of the place, with the view that shows it.
class Thing extends RefCounted:
	var item: DemoPlaces.Item
	var view: ObjectView
	## 1 where it hangs on the outer face of its wall, -1 on the inner one, 0 where it cuts the wall or has none.
	var hangs: int
	## The height of the floor, the table or the roof it stands on.
	var y: float


## An opening in the ground: a pool, the soil round a tree.
class Pit extends RefCounted:
	var outline: PackedVector2Array # x and -z, so that seen from above it runs anticlockwise
	var y: float


var library: ObjectLibrary = ObjectLibrary.new()
var things: Array[Thing] = []

var _place: DemoPlaces.Place
var _wall_nodes: Array[Node3D] = []
var _rooms: Array[MeshInstance3D] = []
var _light: DemoLight = DemoLight.new()
var _camera: DemoCamera = DemoCamera.new()
var _text: Label = Label.new()
var _marks: Node3D = Node3D.new()
var _backdrop: ShaderMaterial = ShaderMaterial.new()
var _night: bool = false
var _open: bool = false
var _near: bool = false
var _level: int = 0


func _ready() -> void:
	_place = DemoPlaces.place(which)
	add_child(_light)
	add_child(_camera)
	add_child(_marks)
	_camera.far = 400.0
	var layer: CanvasLayer = CanvasLayer.new()
	add_child(layer)
	_text.position = Vector2(12.0, 8.0)
	_text.add_theme_color_override(&"font_color", Color.WHITE)
	_text.add_theme_color_override(&"font_outline_color", Color.BLACK)
	_text.add_theme_constant_override(&"outline_size", 5)
	layer.add_child(_text)
	for item: DemoPlaces.Item in _place.items:
		_put(item)
	for t: Thing in things: # small things stand on what is under them, once all is there
		if t.item.wall < 0 and _is_small(t):
			t.y = _height(t)
			_stand(t)
	_ground()
	for k: int in _place.walls.size():
		_wall_nodes.append(_cut(k))
	for box: AABB in _place.rooms:
		_rooms.append(_lit_room(box))
	show_near(false)
	set_night(false)


## Scenery is a recipe like any other, only that it comes from no file.
func _scenery(id: String, parts: Array[Dictionary], under: Node3D) -> void:
	library.add(ObjectRecipe.new({"id": id, "name": {}, "place": "ground", "box": [1.0, 1.0, 1.0], "params": [], "parts": parts}))
	var view: ObjectView = ObjectView.new()
	under.add_child(view)
	view.setup(library, StringName(id), {}, 1)


# ---------------------------------------------------------------- where things stand (studio/js/world.js)

func _put(item: DemoPlaces.Item) -> void:
	var t: Thing = Thing.new()
	t.item = item
	t.view = ObjectView.new()
	add_child(t.view)
	if item.wall >= 0:
		t.view.set_wall(_place.walls[item.wall].thick)
	t.view.set_path(item.path)
	t.view.setup(library, item.id, item.values, item.seed_number)
	if t.view.model == null:
		t.view.queue_free()
		return
	for part: StringName in item.shares:
		t.view.open(part, item.shares[part])
	things.append(t)
	t.hangs = _hangs(t.view.recipe)
	t.y = item.y if item.wall >= 0 or not item.path.is_empty() else _height(t)
	_stand(t)
	t.view.light(item.on)


## What it has to do with a wall: it cuts it (0), or it hangs on its outer (1) or its inner (-1) face.
static func _hangs(recipe: ObjectRecipe) -> int:
	match recipe.place:
		&"facade": return 1
		&"wall": return -1
		&"run", &"opening": return 0
	if recipe.place == &"area" or (recipe.data.has("mount") and str(recipe.data.get("rest", "")) != "ceiling"):
		match str(recipe.data.get("against", "")):
			"outside": return 1
			"inside": return -1
	return 0


func _stand(t: Thing) -> void:
	var item: DemoPlaces.Item = t.item
	if item.wall >= 0:
		var w: DemoPlaces.Wall = _place.walls[item.wall]
		var out: float = 0.0
		var deep: float = t.view.model.details.box[2]
		if t.hangs != 0: # its back against the wall's face, or its front flush with it
			out = t.hangs * (w.thick / 2.0 + (0.003 - deep / 2.0 if t.view.recipe.data.has("recess") else deep / 2.0 + 0.002))
		var up: float = t.view.numbers().get(&"sill", 0.0) if t.hangs == 0 else 0.0
		t.view.transform = _stands(w) * Transform3D(Basis(Vector3.UP, PI if t.hangs < 0 else 0.0), Vector3(item.along, t.y + up, out))
	elif item.path.is_empty():
		t.view.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(item.turn)), Vector3(item.at.x, t.y, item.at.y))
	else:
		t.view.position.y = t.y


static func _stands(w: DemoPlaces.Wall) -> Transform3D:
	return Transform3D(Basis(Vector3.UP, deg_to_rad(w.turn)), w.at)


## The height a thing stands at: on what carries it, under the ceiling, sunk in the ground, on its floor or on the roof.
func _height(t: Thing) -> float:
	var top: float = _carried(t)
	if not is_nan(top):
		return top
	var recipe: ObjectRecipe = t.view.recipe
	var y: float = -INF
	for f: DemoPlaces.Floor in _place.floors:
		if f.area.has_point(t.item.at) and (f.y < 0.5 or recipe.place == &"roof"):
			y = maxf(y, f.y)
	if y == -INF:
		y = 0.0
	if str(recipe.data.get("rest", "")) == "ceiling":
		return y + _place.ceiling - t.view.model.details.box[1]
	if recipe.data.get("mount") is String:
		return y + recipe.numbers_of([recipe.data["mount"]], t.view.chosen(), t.view.object_seed)[0]
	return y


## Small things stand on a table or a worktop, not on the floor: a lamp, a microwave oven.
static func _is_small(t: Thing) -> bool:
	var data: Dictionary = t.view.recipe.data
	if t.view.recipe.place == &"surface":
		return true
	if not t.item.path.is_empty() or not [&"floor", &"ground"].has(t.view.recipe.place) or data.has("against") or data.has("rest"):
		return false
	var mount: Variant = data.get("mount")
	return mount is float and mount > 0.0


## The top of what is under a small thing, or NAN: then it stands on the floor.
func _carried(t: Thing) -> float:
	var top: float = NAN
	if not _is_small(t):
		return top
	for o: Thing in things:
		if o == t or not o.item.path.is_empty() or (o.item.wall >= 0 and o.hangs == 0) or _is_small(o):
			continue
		var box: PackedFloat64Array = o.view.model.details.box
		var at: Vector3 = o.view.transform.affine_inverse() * Vector3(t.item.at.x, 0.0, t.item.at.y)
		if absf(at.x) >= box[0] / 2.0 or absf(at.z) >= box[2] / 2.0:
			continue
		for a: ObjectRecipe.Anchor in o.view.model.details.anchors:
			if a.kind == &"surface" and a.at[1] > 0.0 and not o.view.position.y + a.at[1] <= top:
				top = o.view.position.y + a.at[1]
	return top


# ---------------------------------------------------------------- the ground

## The scenery on the ground and the lawns, open where a pool or a pit goes down into them, and the plain they lie in.
func _ground() -> void:
	var pits: Array[Pit] = _pits()
	var parts: Array[Dictionary] = _place.parts.duplicate()
	for q: Rect2 in _place.grass:
		parts.append({"shape": "box", "size": [q.size.x, 0.1, q.size.y], "at": [q.get_center().x, -0.1, q.get_center().y], "material": "grass", "levels": [0, 2], "joined": true})
	var open: Array[Dictionary] = []
	for part: Dictionary in parts:
		open.append_array(_dug(part, pits))
	_scenery("%s_ground" % which, open, self)
	for q: Rect2 in _place.grass:
		_lawn(q, pits)
	var plain: MeshInstance3D = MeshInstance3D.new()
	var disc: PlaneMesh = PlaneMesh.new()
	disc.size = Vector2.ONE * (44.0 if _place.plain else 190.0)
	_backdrop.shader = load("res://backdrop.gdshader")
	_backdrop.render_priority = -5
	disc.material = _backdrop
	plain.mesh = disc
	plain.position.y = -0.125 if _place.plain else -0.27
	plain.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(plain)
	var middles: PackedVector4Array = PackedVector4Array()
	var error: int = middles.resize(8)
	if error == OK:
		for k: int in mini(pits.size(), 8):
			var box: Rect2 = _around(pits[k].outline)
			middles[k] = Vector4(box.get_center().x, -box.get_center().y, box.size.x / 2.0, box.size.y / 2.0)
	_backdrop.set_shader_parameter(&"pits", middles)


func _pits() -> Array[Pit]:
	var out: Array[Pit] = []
	for t: Thing in things:
		var cut: Dictionary[StringName, float] = t.view.model.details.cut
		if not cut.has(&"d") or t.view.model.details.below <= 0.0 or t.view.recipe.place == &"opening":
			continue
		var pit: Pit = Pit.new()
		pit.y = t.view.position.y
		var corners: Array[Vector2] = []
		for q: Vector2 in [Vector2(-0.5, 0.5), Vector2(0.5, 0.5), Vector2(0.5, -0.5), Vector2(-0.5, -0.5)] as Array[Vector2]:
			var at: Vector3 = t.view.transform * Vector3(q.x * cut[&"w"], 0.0, q.y * cut[&"d"])
			corners.append(Vector2(at.x, -at.z))
		pit.outline = PackedVector2Array(corners)
		out.append(pit)
	return out


static func _around(outline: PackedVector2Array) -> Rect2:
	var box: Rect2 = Rect2(outline[0], Vector2.ZERO)
	for q: Vector2 in outline:
		box = box.expand(q)
	return box


## A slab of the ground without the pits: what is left of it as outlines lying on their back. One that no pit touches stays as it is.
static func _dug(part: Dictionary, pits: Array[Pit]) -> Array[Dictionary]:
	var said_size: Array = part["size"]
	var said_at: Array = part["at"]
	var size: PackedFloat64Array = PackedFloat64Array(said_size)
	var at: PackedFloat64Array = PackedFloat64Array(said_at)
	var x: float = size[0] / 2.0
	var z: float = size[2] / 2.0
	var left: Array[PackedVector2Array] = [PackedVector2Array([Vector2(at[0] - x, -at[2] - z), Vector2(at[0] + x, -at[2] - z), Vector2(at[0] + x, -at[2] + z), Vector2(at[0] - x, -at[2] + z)])]
	var is_open: bool = false
	for pit: Pit in pits:
		if at[1] + size[1] > pit.y + 0.05 or not _around(left[0]).grow(0.001).intersects(_around(pit.outline)):
			continue
		var rest: Array[PackedVector2Array] = []
		var holes: Array[PackedVector2Array] = []
		for outline: PackedVector2Array in left:
			if Geometry2D.is_polygon_clockwise(outline):
				holes.append(outline) # an earlier pit's
			else:
				rest.append_array(Geometry2D.clip_polygons(outline, pit.outline))
		left = rest + holes
		is_open = true
	if not is_open:
		return [part]
	var out: Array[Dictionary] = []
	for outline: PackedVector2Array in left:
		if Geometry2D.is_polygon_clockwise(outline):
			continue
		var holes: Array[Array] = []
		for hole: PackedVector2Array in left:
			if Geometry2D.is_polygon_clockwise(hole) and Geometry2D.is_point_in_polygon(hole[0], outline):
				hole.reverse()
				holes.append(_listed(hole))
				hole.reverse()
		out.append({"shape": "prism", "size": [size[1]], "points": _listed(outline), "holes": holes, "at": [0.0, at[1] + size[1] / 2.0, 0.0], "turn": [-90.0, 0.0, 0.0], "material": part["material"], "levels": [0, 2], "joined": true})
	return out


static func _listed(outline: PackedVector2Array) -> Array:
	var out: Array = []
	for q: Vector2 in outline:
		out.append([q.x, q.y])
	return out


## Blades that stand up from a lawn, the same every time.
func _lawn(area: Rect2, pits: Array[Pit]) -> void:
	var chance: RandomNumberGenerator = RandomNumberGenerator.new()
	chance.seed = 7
	var tuft: SurfaceTool = SurfaceTool.new()
	tuft.begin(Mesh.PRIMITIVE_TRIANGLES)
	for k: int in 9:
		var foot: Vector2 = Vector2.from_angle(chance.randf() * TAU) * chance.randf() * 0.055
		var side: Vector2 = Vector2.from_angle(chance.randf() * TAU) * chance.randf_range(0.0035, 0.0065)
		var lean: float = chance.randf_range(-0.02, 0.02)
		for at: Vector3 in [Vector3(foot.x - side.x, 0.0, foot.y - side.y), Vector3(foot.x + side.x, 0.0, foot.y + side.y), Vector3(foot.x + lean, chance.randf_range(0.028, 0.062), foot.y + lean * 0.6)] as Array[Vector3]:
			tuft.set_normal(Vector3.UP)
			tuft.set_tangent(Plane(1.0, 0.0, 0.0, 1.0))
			tuft.set_uv(Vector2(0.1 * k, at.y * 10.0))
			tuft.add_vertex(at)
	var many: MultiMesh = MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.mesh = tuft.commit()
	many.instance_count = mini(26000, int(area.get_area() * 75.0))
	var n: int = 0
	for tries: int in many.instance_count * 3:
		var at: Vector2 = area.position + Vector2(chance.randf(), chance.randf()) * area.size
		if n == many.instance_count:
			break
		if _is_bare(at, pits):
			continue
		many.set_instance_transform(n, Transform3D(Basis(Vector3.UP, chance.randf() * TAU).scaled(Vector3.ONE * chance.randf_range(0.7, 1.5)), Vector3(at.x, 0.0, at.y)))
		n += 1
	many.visible_instance_count = n
	var blades: MultiMeshInstance3D = MultiMeshInstance3D.new()
	blades.multimesh = many
	blades.material_override = library.material(&"grass", true)
	blades.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(blades)


func _is_bare(at: Vector2, pits: Array[Pit]) -> bool:
	for q: Rect2 in _place.bare:
		if q.grow(0.02).has_point(at):
			return true
	for pit: Pit in pits:
		if Geometry2D.is_point_in_polygon(Vector2(at.x, -at.y), pit.outline):
			return true
	return false


# ---------------------------------------------------------------- walls

## A wall with the holes its openings cut: two skins, the outer one thick and the inner one thin.
func _cut(index: int) -> Node3D:
	var w: DemoPlaces.Wall = _place.walls[index]
	var half: float = w.length / 2.0
	var holes: Array[Array] = []
	var bites: Array[Array] = [] # a hole down to the ground is a bite out of the outline
	for t: Thing in things:
		if t.item.wall != index or (t.hangs != 0 and not t.view.recipe.data.has("recess")):
			continue
		var cut: Dictionary[StringName, float] = t.view.model.details.cut
		var at: Vector3 = _stands(w).affine_inverse() * t.view.position
		var a: float = at.x - cut[&"w"] / 2.0
		var b: float = at.x + cut[&"w"] / 2.0
		var rise: float = cut.get(&"rise", 0.0)
		var foot: float = cut.get(&"foot", 0.0)
		var spring: float = at.y + cut[&"h"] - rise
		if at.y + foot <= 0.002:
			bites.append([a, [[a, 0.0], [a, spring, 0.0, -rise], [b, spring], [b, 0.0]]])
		elif foot > 0.0 and cut[&"h"] - rise - foot < 0.002: # round all about
			holes.append([[a, at.y + foot, 0.0, foot], [b, at.y + foot, 0.0, rise]])
		else:
			holes.append([[a, at.y + foot, 0.0, foot], [b, at.y + foot], [b, spring, 0.0, rise], [a, spring]])
	bites.sort_custom(func(p: Array, q: Array) -> bool: return p[0] < q[0])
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
	var parts: Array[Dictionary] = [
		{"shape": "prism", "size": [w.thick - SKIN], "points": line, "holes": holes, "at": [0.0, 0.0, SKIN / 2.0], "material": w.outside, "joined": true, "levels": [0, 2]},
		{"shape": "prism", "size": [SKIN], "points": inner, "holes": holes, "at": [0.0, 0.0, -w.thick / 2.0 + SKIN / 2.0], "material": w.inside, "joined": true, "levels": [0, 2]},
	]
	if _place.skirting:
		var from: float = -half + 0.15
		bites.append([half - 0.15, [[0.0], [0.0], [0.0], [half]]])
		for bite: Array in bites: # between the doors
			var to: float = bite[0]
			if to - from > 0.03:
				parts.append({"shape": "box", "size": [to - from, 0.08, 0.014], "at": [(from + to) / 2.0, 0.0, -w.thick / 2.0 - 0.007], "round": 0.003, "material": "painted_white", "levels": [0, 2]})
			var points: Array = bite[1]
			var end: Array = points[3]
			from = end[0]
	var node: Node3D = Node3D.new()
	add_child(node)
	node.transform = _stands(w)
	_scenery("%s_wall_%d" % [which, index], parts, node)
	return node


## A lit room seen through a window: a warm box, seen from inside.
func _lit_room(box: AABB) -> MeshInstance3D:
	var shape: BoxMesh = BoxMesh.new()
	shape.size = box.size
	var glow: StandardMaterial3D = StandardMaterial3D.new()
	glow.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	glow.cull_mode = BaseMaterial3D.CULL_FRONT
	glow.albedo_color = Color(0.61, 0.49, 0.35)
	shape.material = glow
	var x: MeshInstance3D = MeshInstance3D.new()
	x.mesh = shape
	x.position = box.get_center()
	x.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(x)
	return x


# ---------------------------------------------------------------- what the keys do

func set_night(night: bool) -> void:
	_night = night
	library.lumen = 0.024 if night else 0.012
	var lamps: int = 0
	for t: Thing in things:
		if t.item.on:
			lamps += 1
			t.view.light(false) # made again, as strong as the hour asks
			t.view.light(true)
	var fill: Vector3 = _place.fill[1 if night else 0]
	if night: # what the lamps throw back from the walls
		fill += Vector3(0.085, 0.062, 0.040) * mini(2, lamps) * (0.6 if _place.cutaway else 0.15)
	_light.set_night(night, _place.plain, fill)
	_backdrop.set_shader_parameter(&"tint", (Color("4a4c50") if night else Color("b5b8b7")) if _place.plain else Color("8f9284"))
	for x: MeshInstance3D in _rooms:
		x.visible = night
	_tell()


func set_level(level: int) -> void:
	_level = level
	for t: Thing in things:
		t.view.set_level(level)
	_tell()


func open_all(opens: bool) -> void:
	_open = opens
	for t: Thing in things:
		for part: StringName in t.view.moving_parts():
			t.view.swing(part, 1.0 if opens else 0.0)


func show_near(near: bool) -> void:
	_near = near
	var eye: DemoPlaces.Eye = _place.near if near else _place.far
	_camera.fov = eye.fov
	_camera.look_from(eye.from, eye.to)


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
	for t: Thing in things:
		for h: ObjectHandle in t.view.handles():
			var x: MeshInstance3D = MeshInstance3D.new()
			x.mesh = dot
			_marks.add_child(x)
			x.global_position = t.view.to_global(h.at)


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
			for t: Thing in things:
				t.view.setup(library, t.view.recipe.id, t.view.values, t.view.object_seed + 1)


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
		for t: Thing in things:
			if t.item.wall == k:
				t.view.visible = seen


func _tell() -> void:
	var triangles: int = 0
	for t: Thing in things:
		triangles += t.view.model.triangles
	_text.text = "%s\n%d objetos, %d triângulos, nível %s\n1-4 lugar   N noite   O abrir   L nível   C câmera   V variar   H alças   M medir\nWASD QE voar, botão direito olhar" % [_place.title, things.size(), triangles, _LEVELS[_level]]
