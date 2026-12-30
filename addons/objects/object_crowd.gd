class_name ObjectCrowd
extends Node3D
## Many equal objects, each with a place of its own, drawn by a few [MultiMesh]: one for each mesh at each level of distance.
##
## A MultiMesh is seen or not seen as a whole, so a crowd ought to be near together: a street's windows, not a city's.

## The far ones cast no shadow unless this is set before `setup`.
var far_shadows: bool = false
var library: ObjectLibrary = null

var _recipe: ObjectRecipe = null
var _values: Dictionary[StringName, Variant] = {}
var _seed: int = 0
var _places: Array[Transform3D] = []
var _level_of: PackedInt32Array = PackedInt32Array()
var _size: float = 0.0 # its longest side
var _levels: Array[_Level] = [null, null, null]


## One level: its meshes, and every place's numbers as a MultiMesh takes them.
class _Level extends RefCounted:
	var model: ObjectLibrary.Model
	var shown: Array[MultiMeshInstance3D] = []
	var rows: Array[PackedFloat32Array] = []


## Shows the object `id` at every one of `places`, all far away until `look_from` is called.
func setup(with_library: ObjectLibrary, id: StringName, values: Dictionary[StringName, Variant], object_seed: int, places: Array[Transform3D]) -> void:
	release()
	library = with_library
	_recipe = library.recipe(id)
	if _recipe == null:
		return
	_values = values.duplicate()
	_seed = object_seed
	_places = places
	var _error: int = _level_of.resize(places.size())
	_level_of.fill(2)
	_show(2)
	if _levels[2] != null and _levels[2].model != null:
		_size = _levels[2].model.box.get_longest_axis_size()


## Draws each object as its distance from the eye asks. Gives how many changed; when none does it costs next to nothing.
func look_from(eye: Vector3) -> int:
	if _recipe == null:
		return 0
	var from: Vector3 = to_local(eye) if is_inside_tree() else eye
	var changed: int = 0
	var touched: Array[bool] = [false, false, false]
	for k: int in _places.size():
		var level: int = ObjectLibrary.level_at(_places[k].origin.distance_to(from), _size * _places[k].basis.x.length())
		if level != _level_of[k]:
			touched[_level_of[k]] = true
			touched[level] = true
			_level_of[k] = level
			changed += 1
	for level: int in 3:
		if touched[level]:
			_show(level)
	return changed


## The model drawn at a level, or null while nobody is that near.
func model(level: int) -> ObjectLibrary.Model:
	return _levels[level].model if _levels[level] != null else null


func size() -> int:
	return _places.size()


## How many are drawn at a level now.
func count(level: int) -> int:
	return _level_of.count(level)


## Gives the meshes back. A crowd that is freed does so by itself.
func release() -> void:
	for level: int in 3:
		if _levels[level] != null:
			for x: MultiMeshInstance3D in _levels[level].shown:
				x.queue_free()
	_let_go()
	_places = []
	_recipe = null


func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE:
		_let_go()


func _let_go() -> void:
	for level: int in 3:
		if _levels[level] != null:
			library.drop(_levels[level].model)
			_levels[level] = null


## Fills a level's MultiMeshes with the places that are at that level; its meshes are made the first time.
func _show(level: int) -> void:
	var l: _Level = _levels[level]
	if l == null:
		if _level_of.count(level) == 0:
			return
		l = _made(level)
		if l == null:
			return
		_levels[level] = l
	var n: int = _level_of.count(level)
	for k: int in l.shown.size():
		var numbers: PackedFloat32Array = PackedFloat32Array()
		for p: int in _places.size():
			if _level_of[p] == level:
				numbers.append_array(l.rows[k].slice(p * 12, p * 12 + 12))
		var _error: int = numbers.resize(_places.size() * 12)
		l.shown[k].multimesh.buffer = numbers
		l.shown[k].multimesh.visible_instance_count = n
		l.shown[k].visible = n > 0


func _made(level: int) -> _Level:
	var l: _Level = _Level.new()
	l.model = library.take(_recipe, _values, _seed, PackedVector2Array(), level)
	if l.model == null:
		return null
	for body: ObjectLibrary.Body in l.model.bodies:
		var row: PackedFloat32Array = PackedFloat32Array()
		for place: Transform3D in _places:
			var t: Transform3D = place * body.place
			row.append_array(PackedFloat32Array([t.basis.x.x, t.basis.y.x, t.basis.z.x, t.origin.x, t.basis.x.y, t.basis.y.y, t.basis.z.y, t.origin.y, t.basis.x.z, t.basis.y.z, t.basis.z.z, t.origin.z]))
		l.rows.append(row)
		var many: MultiMesh = MultiMesh.new()
		many.transform_format = MultiMesh.TRANSFORM_3D
		many.mesh = body.mesh
		many.instance_count = _places.size()
		var x: MultiMeshInstance3D = MultiMeshInstance3D.new()
		x.multimesh = many
		x.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if level < 2 or far_shadows else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		x.set_instance_shader_parameter(&"aloft", 40.0 if library.is_aloft(_recipe.id) else 0.0)
		x.set_instance_shader_parameter(&"exposed", 0.0 if library.is_sheltered(_recipe.id) else 1.0)
		add_child(x, false, Node.INTERNAL_MODE_BACK)
		l.shown.append(x)
	return l
