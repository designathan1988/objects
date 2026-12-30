extends RefCounted
## Puts every object in a scene, plays with it and takes it away again: at the end no mesh, no node and no resource may be left.

const Report: GDScript = preload("report.gd")

var _report: Report
var _library: ObjectLibrary
var _tree: SceneTree


func _init(report: Report, library: ObjectLibrary, tree: SceneTree) -> void:
	_report = report
	_library = library
	_tree = tree


func run(ids: Array[StringName]) -> void:
	_shared()
	_crowded()
	_run()
	_pierced()
	var handles: int = 0
	var opened: int = 0
	var count: PackedInt64Array = PackedInt64Array([0, 0, 0])
	for turn: int in 3: # the first turn, with every object, fills the library's stores; after it, with one in eight, nothing may grow
		for k: int in range(0, ids.size(), 1 if turn == 0 else 8):
			var id: StringName = ids[k]
			var view: ObjectView = ObjectView.new()
			_tree.root.add_child(view)
			view.set_wall(0.2)
			view.setup(_library, id, {}, 3)
			if view.model == null:
				view.free()
				continue
			if turn == 0:
				handles += _handles(view)
				opened += _moved(view)
			_played(view)
			view.release()
			if _library.model_count() != 0:
				_report.wrong("%s: %d models left after release" % [id, _library.model_count()])
			view.queue_free()
		await _tree.create_timer(_library.rest_s + 0.2).timeout # what waits for a hand to rest has given up by then
		await _tree.process_frame
		count[turn] = int(Performance.get_monitor(Performance.OBJECT_COUNT))
	if count[2] > count[1]:
		_report.wrong("%d objects before, %d after the same once more: something leaks" % [count[1], count[2]])
	if Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT) > 0.0:
		_report.wrong("%d nodes without a parent are left" % Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT))
	_report.done("%d objects shown, %d handles, %d moving things opened and closed; models left %d, engine objects %d then %d" % [ids.size(), handles, opened, _library.model_count(), count[1], count[2]])


## Values, levels and lamps, there and back.
func _played(view: ObjectView) -> void:
	var before: String = view.model.key
	for p: ObjectRecipe.Param in view.recipe.params:
		if p.data.has("handle") and str(p.data.get("from", "")) != "host":
			var limits: PackedFloat64Array = view.recipe.limits_of(p.id)
			view.change(p.id, limits[1])
			view.change(p.id, limits[0])
			view.change(p.id, p.fallback)
			break
	view.set_level(2)
	view.light(true)
	view.set_level(1)
	view.light(false)
	view.set_level(0)
	if view.model.key != before:
		_report.wrong("%s is another object after it was changed back" % view.recipe.id)


func _handles(view: ObjectView) -> int:
	var all: Array[ObjectHandle] = view.handles()
	for h: ObjectHandle in all:
		if not h.at.is_finite():
			_report.wrong("%s: a handle stands nowhere" % view.recipe.id)
		for p: ObjectHandle.Pull in h.pulls:
			if p.low > p.high or p.value < p.low - 1e-6 or p.value > p.high + 1e-6:
				_report.wrong("%s: %s is %s, not between %s and %s" % [view.recipe.id, p.param, p.value, p.low, p.high])
			var far: float = p.after(p.axis * 1000.0)
			if absf(far - p.high) > p.step + 1e-6:
				_report.wrong("%s: %s pulled as far as it goes gives %s, not %s" % [view.recipe.id, p.param, far, p.high])
	return all.size()


## Opens every moving thing halfway and whole, and closes it: closed, everything is where it was.
func _moved(view: ObjectView) -> int:
	var shut: Array[Transform3D] = _places(view)
	for share: float in [0.5, 1.0, 0.0]:
		for part: StringName in view.moving_parts():
			view.open(part, share)
		for place: Transform3D in _places(view):
			if not place.is_finite():
				_report.wrong("%s opened %s: a part is nowhere" % [view.recipe.id, share])
	var again: Array[Transform3D] = _places(view)
	for k: int in shut.size():
		if not shut[k].is_equal_approx(again[k]):
			_report.wrong("%s does not close as it was" % view.recipe.id)
	return view.model.details.moving.size()


static func _places(view: ObjectView) -> Array[Transform3D]:
	var out: Array[Transform3D] = []
	for x: Node in view.get_children(true):
		if x is MeshInstance3D:
			var mesh: MeshInstance3D = x
			out.append(mesh.transform)
	return out


## Equal objects share their meshes, others do not, and a change of one leaves the other alone.
func _shared() -> void:
	var views: Array[ObjectView] = []
	for k: int in 4:
		var view: ObjectView = ObjectView.new()
		_tree.root.add_child(view)
		view.setup(_library, &"table", {&"w": 1.6 if k < 3 else 1.9}, k)
		views.append(view)
	if _library.model_count() != 2 or views[0].model != views[1].model or views[0].model.uses != 3:
		_report.wrong("three equal tables and another one make %d models" % _library.model_count())
	views[0].change(&"w", 2.4)
	if _library.model_count() != 3 or views[1].model.uses != 2:
		_report.wrong("changing one table changed the others")
	views[0].change(&"w", 1.6)
	if _library.model_count() != 2 or views[0].model != views[1].model:
		_report.wrong("a table changed back does not share again")
	Engine.print_error_messages = false # this one is meant
	views[0].change(&"shape", "no such shape")
	Engine.print_error_messages = true
	if views[0].values.has(&"shape") or views[0].model != views[1].model:
		_report.wrong("a value the recipe refuses changes the table")
	views[0].release()
	for view: ObjectView in views: # one is released and freed, the others are only freed
		view.free()
	if _library.model_count() != 0:
		_report.wrong("%d models left after the tables were freed" % _library.model_count())


func _crowded() -> void:
	var places: Array[Transform3D] = []
	for k: int in 60:
		places.append(Transform3D(Basis.IDENTITY, Vector3(k, 0.0, 0.0)))
	var crowd: ObjectCrowd = _library.crowd(&"table", {}, 1, places)
	_tree.root.add_child(crowd)
	if crowd.count(2) != 60 or _library.model_count() != 1:
		_report.wrong("a crowd begins with %d far ones and %d models" % [crowd.count(2), _library.model_count()])
	if crowd.look_from(Vector3.ZERO) != 40 or crowd.count(0) != 12 or crowd.count(1) != 28 or _library.model_count() != 3:
		_report.wrong("a crowd seen from its end: %d near, %d medium, %d far, %d models" % [crowd.count(0), crowd.count(1), crowd.count(2), _library.model_count()])
	if crowd.look_from(Vector3.ZERO) != 0:
		_report.wrong("a crowd changes though nobody moved")
	crowd.free()
	if _library.model_count() != 0:
		_report.wrong("%d models left after the crowd was freed" % _library.model_count())


## A run follows its path: a straight, a corner and two ends, and the same closed has no end.
func _run() -> void:
	var fence: ObjectRecipe = _library.recipe(&"fence_picket")
	var open_run: Array[ObjectRecipe.Place] = fence.pieces(PackedVector2Array([Vector2.ZERO, Vector2(4.0, 0.0), Vector2(4.0, -3.0)]))
	var closed: Array[ObjectRecipe.Place] = fence.pieces(PackedVector2Array([Vector2.ZERO, Vector2(4.0, 0.0), Vector2(4.0, -3.0), Vector2(0.0, -3.0), Vector2.ZERO]))
	var long: Array[ObjectRecipe.Place] = fence.pieces(PackedVector2Array([Vector2.ZERO, Vector2(25.0, 0.0)]))
	var told: Array[String] = []
	for places: Array[ObjectRecipe.Place] in [open_run, closed, long] as Array[Array]:
		var kinds: Array[String] = []
		for p: ObjectRecipe.Place in places:
			kinds.append("%s %.1f %.0f" % [p.which, p.extra[&"len"], p.extra[&"turn"]])
		told.append(", ".join(PackedStringArray(kinds)))
	var want: Array[String] = [
		"parts 4.0 0, parts 3.0 0, corner 1.0 90, end 1.0 180, end 1.0 0",
		"parts 4.0 0, parts 3.0 0, parts 4.0 0, parts 3.0 0, corner 1.0 90, corner 1.0 90, corner 1.0 90, corner 1.0 90",
		"parts 8.3 0, parts 8.3 0, parts 8.3 0, corner 1.0 0, corner 1.0 0, end 1.0 180, end 1.0 0",
	]
	for k: int in 3:
		if told[k] != want[k]:
			_report.wrong("a run is cut into %s, not %s" % [told[k], want[k]])


## An opening in a wall that was drawn: the wall gives way, tells how thick it is there, and the opening stands in the hole.
func _pierced() -> void:
	if _library.recipe(&"wall_battered") == null or _library.recipe(&"gun_embrasure") == null:
		return
	var wall: ObjectView = ObjectView.new()
	var gun: ObjectView = ObjectView.new()
	_tree.root.add_child(wall)
	_tree.root.add_child(gun)
	wall.path = PackedVector2Array([Vector2(-4.0, 3.0), Vector2(4.0, 3.0), Vector2(4.0, -3.0)])
	wall.setup(_library, &"wall_battered", {&"h": 5.0, &"t": 1.0, &"front_lean": 0.1, &"cordon": 0.0}, 1)
	gun.setup(_library, &"gun_embrasure", {&"w": 1.2, &"h": 0.8, &"sill": 1.0}, 1)
	ObjectRun.pierce(wall, [ObjectRun.Opening.new(gun, 11.0)])
	var deep: float = gun.chosen()[&"wall"]
	if absf(deep - 1.32) > 0.002: # a metre at the head, and a tenth of the 3.20 m between that and the top of the hole
		_report.wrong("a leaning wall is %.3f m thick over the hole, not 1.32" % deep)
	if gun.position.distance_to(Vector3(4.16, 1.0, 0.0)) > 0.002 or absf(angle_difference(gun.rotation.y, PI / 2.0)) > 0.001:
		_report.wrong("the opening stands at %s, turned %.1f degrees, not in the middle of its wall" % [gun.position, rad_to_deg(gun.rotation.y)])
	for view: ObjectView in [wall, gun]:
		view.release()
		view.free()
