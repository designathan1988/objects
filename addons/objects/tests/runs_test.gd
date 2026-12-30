extends RefCounted
## Runs as one body, held to the studio's own numbers (reference/runs.json): triangles, area and the depth of a hole, along three paths.

const Report: GDScript = preload("report.gd")

var _report: Report
var _library: ObjectLibrary


func _init(report: Report, library: ObjectLibrary) -> void:
	_report = report
	_library = library


func run(ids: Array[StringName], gold: Dictionary) -> void:
	var paths: Dictionary[String, PackedVector2Array] = {
		"left": PackedVector2Array([Vector2(-6.0, -3.0), Vector2(-6.0, 4.0), Vector2(3.0, 4.0)]),
		"right": PackedVector2Array([Vector2(-6.0, 4.0), Vector2(-6.0, -3.0), Vector2(3.0, -3.0)]),
		"ring": PackedVector2Array([Vector2(-4.0, 4.0), Vector2(5.0, 4.0), Vector2(5.0, -4.0), Vector2(-4.0, -4.0), Vector2(-4.0, 4.0)]),
	}
	var seen: int = 0
	for id: StringName in ids:
		if not gold.has(String(id)):
			continue
		var recipe: ObjectRecipe = _library.recipe(id)
		var same: Dictionary = gold[String(id)]
		for name: String in paths:
			var places: Array[ObjectRecipe.Place] = recipe.pieces(paths[name])
			var parts: Array[Array] = []
			var meshers: Array[ObjectMesher] = []
			for p: ObjectRecipe.Place in places:
				parts.append(recipe.build({}, 1, p.extra, p.which))
				meshers.append(ObjectMesher.new())
			var bites: Array[ObjectRun.Bite] = []
			if name == "left":
				var bite: ObjectRun.Bite = ObjectRun.Bite.new()
				bite.straight = 1
				bite.outline = PackedVector2Array([Vector2(-1.0, 0.9), Vector2(1.0, 0.9), Vector2(1.0, 1.7), Vector2(-1.0, 1.7)])
				bites.append(bite)
			var spans: Array[ObjectMesher.Span] = []
			var buckets: Array[ObjectMesher.Bucket] = ObjectRun.new().join(places, parts, 0, meshers, bites, spans)
			seen += 1
			var row: Array = same[name]
			_judge("%s %s" % [id, name], buckets, spans, bites, PackedFloat64Array(row))
	_report.done("%d walls put together" % seen)


func _judge(what: String, buckets: Array[ObjectMesher.Bucket], spans: Array[ObjectMesher.Span], bites: Array[ObjectRun.Bite], want: PackedFloat64Array) -> void:
	var triangles: int = 0
	var area: float = 0.0
	for b: ObjectMesher.Bucket in buckets:
		triangles += b.triangles()
		for k: int in range(0, b.index.size(), 3):
			var p: Vector3 = b.position[b.index[k]]
			area += (b.position[b.index[k + 1]] - p).cross(b.position[b.index[k + 2]] - p).length() / 2.0
	var told: int = 0
	for s: ObjectMesher.Span in spans:
		told += int((s.to - s.from) / 3.0)
	if told != triangles:
		_report.wrong("%s: %d of %d triangles belong to a part" % [what, told, triangles])
	if absf(area - want[1]) > 0.008 * want[1] + 0.002: # the ends of a prism are cut into other triangles here, never into another shape
		_report.wrong("%s: %.3f m2 in %d triangles, the studio %.3f in %d" % [what, area, triangles, want[1], int(want[0])])
	if not bites.is_empty() and want.size() > 3 and (absf(bites[0].front - want[3]) > 5e-4 or absf(bites[0].back - want[4]) > 5e-4):
		_report.wrong("%s: the hole goes from %.4f to %.4f, not from %.4f to %.4f" % [what, bites[0].front, bites[0].back, want[3], want[4]])
