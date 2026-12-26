extends RefCounted
## Holds ObjectRecipe to golden.json: formulas, parts, boxes, triangle counts, outlines, paths and details, every value it has.

const CLOSE: float = 2e-6
const Report: GDScript = preload("report.gd")

var _report: Report
var _seen: int = 0


func _init(report: Report) -> void:
	_report = report


func run(golden_path: String, examples: String) -> void:
	var said: Variant = JSON.parse_string(FileAccess.get_file_as_string(golden_path))
	if not said is Dictionary:
		_report.wrong("no golden.json at %s" % golden_path)
		return
	var gold: Dictionary = said
	_formulas(_list(gold, "formulas"))
	_builds(_list(gold, "builds"), examples)
	_shapes(_list(gold, "shapes"))
	_outlines(_list(gold, "outlines"))
	_paths(_list(gold, "paths"))
	_details(_list(gold, "details"))
	_report.done("golden.json: %d values" % _seen)


func _formulas(list: Array) -> void:
	for g: Dictionary in list:
		var names: Dictionary = g["names"]
		var number: int = g["seed"]
		_same(ObjectRecipe.value(g["formula"], names, number), g["value"], str(g["formula"]))
	for bad: String in ["1 +", "nobody * 2", "1 / (2 - 2)", "min(1)", "wrong(3)", "sqrt(1, 2)", "2 $ 3", "(1", "pow(10, 400)"]:
		if not is_nan(ObjectRecipe.value(bad)):
			_report.wrong("'%s' ought to be refused" % bad)


func _builds(list: Array, examples: String) -> void:
	for g: Dictionary in list:
		var recipe: ObjectRecipe = ObjectRecipe.from_file(examples.path_join("%s.json" % g["object"]))
		if recipe == null:
			_report.wrong("no recipe %s in %s" % [g["object"], examples])
			continue
		var parts: Array[ObjectRecipe.Part] = _build(recipe, g)
		_same(parts.size(), g["count"], "%s count" % recipe.id)
		_parts(parts, _list(g, "parts"), recipe.id)


func _shapes(list: Array) -> void:
	for g: Dictionary in list:
		var said: Dictionary = g["recipe"]
		var recipe: ObjectRecipe = ObjectRecipe.new(said)
		var parts: Array[ObjectRecipe.Part] = _build(recipe, g)
		_same(parts.size(), _list(g, "parts").size(), "%s count" % recipe.id)
		_parts(parts, _list(g, "parts"), recipe.id)
		var limits: Array = _list(g, "bounds")
		var low: Array = limits[0]
		var high: Array = limits[1]
		_same(ObjectRecipe.bounds(parts), low + high, "%s bounds" % recipe.id)
		var counts: Array = _list(g, "triangles")
		for k: int in mini(parts.size(), counts.size()):
			_same([ObjectRecipe.triangles(parts[k], 0), ObjectRecipe.triangles(parts[k], 1), ObjectRecipe.triangles(parts[k], 2)], counts[k], "%s triangles of %d" % [recipe.id, k])


func _outlines(list: Array) -> void:
	for g: Dictionary in list:
		var level: int = g["level"]
		var closed: bool = g["closed"]
		var got: PackedFloat64Array = ObjectRecipe.flat(_points(_list(g, "points")), level, closed)
		var plain: Array = []
		for k: int in range(0, got.size(), 6):
			plain.append([got[k], got[k + 1]])
		_same(plain, g["flat"], "outline")


func _paths(list: Array) -> void:
	for g: Dictionary in list:
		var level: int = g["level"]
		var bend: float = g["bend"]
		var got: PackedFloat64Array = ObjectRecipe.bent(_points(_list(g, "path")), bend, level)
		var plain: Array = []
		for k: int in range(0, got.size(), 3):
			plain.append([got[k], got[k + 1], got[k + 2]])
		_same(plain, g["bent"], "path")


func _details(list: Array) -> void:
	for g: Dictionary in list:
		var said: Dictionary = g["recipe"]
		var chosen: Dictionary = g["chosen"]
		var number: int = g["seed"]
		var got: ObjectRecipe.Details = ObjectRecipe.new(said).details(chosen, number)
		var want: Dictionary = g["details"]
		_same(got.box, want["box"], "details box")
		_same(got.below, want["below"], "details below")
		_same(got.clear, want["clear"], "details clear")
		_same(got.cut, want.get("cut", {}), "details cut")
		for name: String in ["moving", "lights", "anchors", "facts"]:
			var things: Array = got.get(name)
			var wanted: Array = want[name]
			_same(things.size(), wanted.size(), "details %s" % name)
			for k: int in mini(things.size(), wanted.size()):
				var thing: RefCounted = things[k]
				var d: Dictionary = wanted[k]
				for key: String in d:
					_same(thing.get(key), d[key], "details %s %d %s" % [name, k, key])


func _build(recipe: ObjectRecipe, g: Dictionary) -> Array[ObjectRecipe.Part]:
	var chosen: Dictionary = g["chosen"]
	var number: int = g["seed"]
	var said: Dictionary = g["extra"]
	var extra: Dictionary[StringName, float] = {}
	for k: String in said:
		extra[StringName(k)] = said[k]
	var parts: Array[ObjectRecipe.Part] = recipe.build(chosen, number, extra)
	if not recipe.fault.is_empty():
		_report.wrong("%s: %s" % [recipe.id, recipe.fault])
	return parts


func _parts(got: Array[ObjectRecipe.Part], want: Array, where: String) -> void:
	for k: int in mini(got.size(), want.size()):
		var plain: Dictionary = as_dictionary(got[k])
		var d: Dictionary = want[k]
		for key: String in d:
			_same(plain.get(key), d[key], "%s part %d %s" % [where, k, key])


## A part as recipe.py writes it.
static func as_dictionary(p: ObjectRecipe.Part) -> Dictionary:
	var c: ObjectRecipe.Common = p.common
	var f: ObjectRecipe.Form = p.form
	return {
		"part": c.part, "copy": p.copy, "shape": c.shape, "size": f.size, "at": p.at, "turn": p.turn, "round": f.rounding,
		"material": p.material, "levels": c.levels, "points": f.points, "path": f.path, "holes": f.holes, "radius": f.radius, "bend": f.bend,
		"sag": f.sag, "thick": f.thick, "sweep": f.sweep, "taper": f.taper, "bow": f.bow, "crown": f.crown, "seam": f.seam, "oval": f.oval, "folds": f.folds, "square": f.square, "cup": f.cup, "steps": f.steps, "around": f.around, "twist": f.twist, "across": f.across, "moves": c.moves,
		"of": c.of, "picture": c.picture, "section": c.section, "grain": c.grain, "hide": c.hide, "joined": c.joined, "fit": c.fit,
		"flat": c.flat, "faces": c.faces, "today": c.today, "label": {"material": p.label_material, "at": f.label_at},
	}


static func _points(list: Array) -> Array[PackedFloat64Array]:
	var out: Array[PackedFloat64Array] = []
	for q: Array in list:
		out.append(PackedFloat64Array(q))
	return out


static func _list(d: Dictionary, key: String) -> Array:
	return d.get(key, [])


## Compares two values whatever they are; numbers may stray by two millionths.
func _same(got: Variant, want: Variant, where: String) -> void:
	if want is Dictionary:
		var a: Dictionary = got if got is Dictionary else {}
		var b: Dictionary = want
		_seen += 1
		if a.size() != b.size():
			_report.wrong("%s: %s, not %s" % [where, got, want])
			return
		for k: Variant in b:
			_same(a.get(k), b[k], "%s.%s" % [where, k])
	elif want is Array:
		var a: Array = _as_list(got)
		var b: Array = want
		_seen += 1
		if a.size() != b.size():
			_report.wrong("%s: %s, not %s" % [where, got, want])
			return
		for k: int in b.size():
			_same(a[k], b[k], where)
	elif want is float or want is int:
		_seen += 1
		var b: float = want
		var a: float = got if (got is float or got is int) else NAN
		if not absf(a - b) <= CLOSE:
			_report.wrong("%s: %s, not %s" % [where, got, want])
	else:
		_seen += 1
		if str(got) != str(want):
			_report.wrong("%s: %s, not %s" % [where, got, want])


static func _as_list(x: Variant) -> Array:
	match typeof(x):
		TYPE_ARRAY:
			return x
		TYPE_PACKED_FLOAT64_ARRAY:
			var a: PackedFloat64Array = x
			return Array(a)
		TYPE_PACKED_INT32_ARRAY:
			var a: PackedInt32Array = x
			return Array(a)
		TYPE_PACKED_STRING_ARRAY:
			var a: PackedStringArray = x
			return Array(a)
	return [x]
