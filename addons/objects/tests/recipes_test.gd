extends RefCounted
## Builds every recipe there is, at three levels: the triangles are as many as ObjectRecipe.triangles tells, every number is a number,
## every material is known, and what a kept mesher draws while a handle is dragged is what a new one draws.

const Report: GDScript = preload("report.gd")

var _report: Report
var _library: ObjectLibrary
var _parts: int = 0
var _triangles: PackedInt64Array = PackedInt64Array([0, 0, 0])
var _told: Dictionary[String, bool] = {}


func _init(report: Report, library: ObjectLibrary) -> void:
	_report = report
	_library = library


func run(ids: Array[StringName]) -> void:
	_lent()
	var built: int = 0
	var variants: int = 0
	for id: StringName in ids:
		var recipe: ObjectRecipe = _library.recipe(id)
		if recipe == null:
			_report.wrong("%s cannot be read" % id)
			continue
		if _build(recipe, {}, true):
			built += 1
		for values: Dictionary[StringName, Variant] in _extremes(recipe):
			if _build(recipe, values, false):
				variants += 1
		_dragged(recipe)
	_report.done("%d recipes built, %d parts, %d + %d + %d triangles near, medium and far; %d more builds at the ends of their values" % [built, _parts, _triangles[0], _triangles[1], _triangles[2], variants])


## All numbers at their least, all at their most, and every choice and switch by itself.
static func _extremes(recipe: ObjectRecipe) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for end: String in ["min", "max"]:
		var values: Dictionary[StringName, Variant] = {}
		for p: ObjectRecipe.Param in recipe.params:
			if p.data.has(end) and p.data[end] is float:
				values[p.id] = p.data[end]
		out.append(values)
	for p: ObjectRecipe.Param in recipe.params:
		if p.type == &"switch":
			out.append({p.id: not p.fallback} as Dictionary[StringName, Variant])
		for option: String in p.options:
			if option != str(p.fallback):
				out.append({p.id: option} as Dictionary[StringName, Variant])
	return out


## A part may give a name of the recipe another meaning: every copy starts from the recipe's again.
func _lent() -> void:
	var recipe: ObjectRecipe = ObjectRecipe.new({"id": "lent", "name": {"pt": "", "en": ""}, "group": "build.walls", "place": "floor", "box": [1, 1, 1], "params": [], "let": [{"id": "a", "is": "1"}],
		"parts": [{"shape": "box", "size": [1, 1, 1], "at": ["b", 0, 0], "material": "oak", "levels": [0, 2], "count": 3, "let": [{"id": "b", "is": "a + i"}, {"id": "a", "is": "5 * i"}]}]})
	var at: PackedFloat64Array = PackedFloat64Array()
	for p: ObjectRecipe.Part in recipe.build():
		at = at + PackedFloat64Array([p.at[0]])
	if at != PackedFloat64Array([1.0, 2.0, 3.0]):
		_report.wrong("a name of the recipe lent to a part is not given back: %s" % at)


func _build(recipe: ObjectRecipe, values: Dictionary[StringName, Variant], whole: bool) -> bool:
	var path: PackedVector2Array = PackedVector2Array([Vector2(-2.0, 0.0), Vector2(1.7, 0.0), Vector2(1.7, -2.5)])
	for place: ObjectRecipe.Place in recipe.pieces(path):
		var details: ObjectRecipe.Details = recipe.details(values, 5, place.extra)
		if details == null:
			_report.wrong("%s %s: %s" % [recipe.id, values, recipe.fault])
			return false
		var parts: Array[ObjectRecipe.Part] = recipe.build(values, 5, place.extra, place.which)
		if not recipe.fault.is_empty():
			_report.wrong("%s %s %s: %s" % [recipe.id, place.which, values, recipe.fault])
			return false
		var each: Dictionary[StringName, int] = {}
		for m: ObjectRecipe.Moving in details.moving:
			each[m.id] = m.of
		if whole:
			_parts += parts.size()
		for level: int in ([0, 1, 2] if whole else [2]) as Array[int]:
			_mesh(recipe, parts, level, each, whole)
	return true


func _mesh(recipe: ObjectRecipe, parts: Array[ObjectRecipe.Part], level: int, each: Dictionary[StringName, int], whole: bool) -> void:
	var told: int = 0
	for p: ObjectRecipe.Part in parts:
		if level >= p.common.levels[0] and level <= p.common.levels[1]:
			told += ObjectRecipe.triangles(p, level) - _flat_ones(p, level)
	var made: int = 0
	for b: ObjectMesher.Bucket in ObjectMesher.new().fill(parts, level, each):
		made += b.triangles()
		_sound(recipe.id, level, b)
	if made != told:
		_report.wrong("%s level %d: %d triangles, %d told" % [recipe.id, level, made, told])
	if whole:
		_triangles[level] += made


## The triangles of a lathe that `triangles` counts and nobody draws: those that would have no width at its axis, and one at each cut end
## of a closed outline. The studio's mesher leaves out the same.
static func _flat_ones(p: ObjectRecipe.Part, level: int) -> int:
	if p.common.shape != &"lathe":
		return 0
	var line: PackedFloat64Array = ObjectRecipe.flat(p.form.points, level, false)
	var last: int = line.size() - 6
	var out: int = 0
	if p.form.sweep < 360.0 and Vector2(line[0] - line[last], line[1] - line[last + 1]).length() < 1e-7:
		out += 2
	for k: int in range(0, line.size(), 6):
		if line[k] <= 1e-7:
			out += ObjectRecipe.lathe_sides(line, p.form.sweep, level) * (1 if k == 0 or k == last else 2)
	return out


func _sound(id: StringName, level: int, b: ObjectMesher.Bucket) -> void:
	var n: int = b.position.size()
	if b.normal.size() != n or b.uv.size() != n or b.tangent.size() != n:
		_report.wrong("%s level %d: lists of unequal length" % [id, level])
		return
	var bad: int = 0
	for k: int in n:
		var t: Vector4 = b.tangent[k]
		if not b.position[k].is_finite() or not b.uv[k].is_finite() or not t.is_finite() or absf(b.normal[k].length_squared() - 1.0) > 0.05:
			bad += 1
	if bad > 0:
		_report.wrong("%s level %d, %s: %d of %d vertices are no good" % [id, level, b.material, bad, n])
	if level < 2: # nobody sees it from afar
		_relief(id, level, b)
	for i: int in b.index:
		if i < 0 or i >= n:
			_report.wrong("%s level %d: a triangle asks for vertex %d of %d" % [id, level, i, n])
			break
	if not _library.has_material(b.material) and not _told.has(b.material):
		_told[b.material] = true
		_report.wrong("%s: no material '%s'" % [id, b.material])


## What is folded on purpose where nobody sees it: the corner of a panelling is 2 mm long, and the back of its moulding crosses itself in the wall.
const FOLDED: Array[StringName] = [&"wainscot"]


## Tangents say which way the relief of a texture lies: along its u, and `w` on which side its v runs. Told from the triangles themselves.
func _relief(id: StringName, level: int, b: ObjectMesher.Bucket) -> void:
	var seen: float = 0.0
	var wrong: float = 0.0
	for k: int in range(0, b.index.size() - 2, 3 * (1 + (b.index.size() >> 12))):
		var i: int = b.index[k]
		var p: Vector3 = b.position[b.index[k + 1]] - b.position[i]
		var q: Vector3 = b.position[b.index[k + 2]] - b.position[i]
		var s: Vector2 = b.uv[b.index[k + 1]] - b.uv[i]
		var t: Vector2 = b.uv[b.index[k + 2]] - b.uv[i]
		var area: float = s.x * t.y - t.x * s.y
		if absf(area) < 1e-7 or p.cross(q).length_squared() < 1e-14:
			continue
		var u: Vector3 = (p * t.y - q * s.y) / area
		var v: Vector3 = (p * t.x - q * s.x) / area # its v runs up, as the texture itself runs down
		var g: Vector4 = b.tangent[i]
		var along: Vector3 = Vector3(g.x, g.y, g.z)
		var second: Vector4 = b.tangent[b.index[k + 1]]
		var third: Vector4 = b.tangent[b.index[k + 2]]
		if along.dot(Vector3(second.x, second.y, second.z)) < 0.5 or along.dot(Vector3(third.x, third.y, third.z)) < 0.5: # where a joined texture passes from one side to the next, its corners go different ways
			continue
		var size: float = p.cross(q).length()
		seen += size
		if along.dot(u) < 0.0 or b.normal[i].cross(along).dot(v) * g.w < 0.0:
			wrong += size
	if FOLDED.has(id):
		return
	if wrong > seen * (0.05 if level == 0 else 0.1): # from afar a twisted shaft has too few rows to follow its turn
		_report.wrong("%s level %d, %s: the relief of %.1f%% of its surface lies the wrong way" % [id, level, b.material, wrong / seen * 100.0])


## What is drawn again by a mesher that remembers must be what a new one draws.
func _dragged(recipe: ObjectRecipe) -> void:
	var param: ObjectRecipe.Param = null
	for p: ObjectRecipe.Param in recipe.params:
		if param == null and p.data.has("handle"):
			param = p
	if param == null:
		return
	var extra: Dictionary[StringName, float] = recipe.pieces(PackedVector2Array())[0].extra
	var kept: ObjectMesher = ObjectMesher.new()
	var limits: PackedFloat64Array = recipe.limits_of(param.id)
	for share: float in [0.4, 0.45, 0.4]:
		var parts: Array[ObjectRecipe.Part] = recipe.build({param.id: lerpf(limits[0], limits[1], share)}, 5, extra)
		var a: Array[ObjectMesher.Bucket] = kept.fill(parts, 0)
		var b: Array[ObjectMesher.Bucket] = ObjectMesher.new().fill(parts, 0)
		var same: bool = a.size() == b.size()
		for k: int in (a.size() if same else 0):
			same = same and a[k].material == b[k].material and a[k].position == b[k].position and a[k].normal == b[k].normal and a[k].uv == b[k].uv and a[k].index == b[k].index
		if not same:
			_report.wrong("%s: dragging %s draws something else than building it anew" % [recipe.id, param.id])
			return
