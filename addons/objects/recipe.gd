class_name ObjectRecipe
extends RefCounted
## A recipe (objects/<group>/<id>.json) and its interpreter: recipe.py in GDScript, the same numbers (tests/golden.json).
##
## Metres and degrees; X right, Y up, Z to the front. Every number is a 64-bit float: Vector3 holds 32 bits and is left to the mesher.
## GDScript has no exceptions: a call that cannot be answered gives an empty list and says why in `fault`.

const MOST_COPIES: int = 512
const SHAPES: Array[StringName] = [&"box", &"cyl", &"ball", &"puff", &"prism", &"lathe", &"tube", &"sheet", &"card", &"skin", &"shell"]
## A straight longer than this is built in stretches.
const LONGEST_STRAIGHT: float = 10.0
const _NUMBERS: Array[StringName] = [&"radius", &"bend", &"sag", &"thick", &"sweep", &"taper", &"bow", &"crown", &"seam", &"oval", &"folds", &"square", &"cup", &"steps", &"around", &"twist", &"across"]
const _PLACED: int = 6 # a row of numbers begins with a part's place and turn; what follows is its form


## Something the player may change.
class Param extends RefCounted:
	var id: StringName
	## length, angle, count, ratio, number, choice, switch or material.
	var type: StringName
	## Its name by language: pt, en.
	var name: Dictionary
	var unit: String
	var fallback: Variant
	## The ids of a choice.
	var options: Array[String] = []
	## All that the file says of it: handle, kinds, when, from, the options' names.
	var data: Dictionary
	var _limits: ObjectFormula.Sums = null


## What all copies of a part share.
class Common extends RefCounted:
	var part: int
	var shape: StringName
	var levels: PackedInt32Array
	var of: int
	var moves: StringName
	var picture: StringName
	var section: StringName
	var grain: StringName
	var hide: PackedStringArray
	var joined: bool
	var fit: bool
	var flat: bool
	var faces: Dictionary[StringName, StringName]
	## "skip" where the game of today does without it.
	var today: StringName


## What makes a part's shape. Copies of equal form share one, so their triangles are worked out once.
class Form extends RefCounted:
	## Every number of it in a row, to tell equal forms by.
	var row: PackedFloat64Array
	var size: PackedFloat64Array
	var rounding: float
	var points: Array[PackedFloat64Array] = []
	var path: Array[PackedFloat64Array] = []
	var holes: Array[Array] = []
	var label_at: PackedFloat64Array = PackedFloat64Array()
	## NAN where the recipe says nothing.
	var radius: float = NAN
	var thick: float = NAN
	var crown: float = NAN
	var bend: float = 0.0
	var sag: float = 0.0
	var sweep: float = 360.0
	var taper: float = 1.0
	var bow: float = 0.0
	var seam: float = 0.0
	var oval: float = 1.0 # a lathe drawn wider or narrower along x
	# Of a skin: its folds, how square it is, how far its sides bend forward, its rows from ring to ring, its sides and its twist.
	var folds: float = 0.0
	var square: float = 0.0
	var cup: float = 0.0
	var steps: float = 4.0
	var around: float = NAN
	var twist: float = 0.0
	var across: float = 0.0 # of a shell: how many points of its path make a row

	func labelled() -> bool:
		return label_at.size() == 4 and label_at[2] > label_at[0] and label_at[3] > label_at[1]


## One copy of a part, with plain numbers.
class Part extends RefCounted:
	var common: Common
	var form: Form
	var copy: int
	var at: PackedFloat64Array
	var turn: PackedFloat64Array
	var material: StringName
	var label_material: StringName


class Moving extends RefCounted:
	var id: StringName
	var index: int
	var of: int
	## hinge, slide, track or fold.
	var kind: StringName
	var axis: PackedFloat64Array
	var at: PackedFloat64Array
	var open: float
	var seconds: float
	var start: float = 0.0
	var span: float = 0.0
	var width: float = 0.0
	## Runs round and round, as the steps of an escalator.
	var loop: bool
	## A loop that goes to and fro: `open` to one side, and as far to the other.
	var sway: bool
	## A train on its circuit: slow up to the highest point, then as fast as the drop makes it.
	var fall: bool
	var hold: float = 0.0 # seconds of rest at the highest point
	var brake: float = 7.0 # metres a second, lost every second before it is home
	var slow: float = 2.2 # metres a second, on the way up
	## Each copy runs by its own clock, from where it is drawn.
	var apart: bool
	var drag: float = -1.0 # lost for every metre; below nothing: the train runs from its one crest
	var wet: float = -1.0 # the same at or below the height `pool`
	var pool: float = -INF
	## Carried along its path always upright.
	var level: bool
	## The moving thing it rides on.
	var on: StringName
	var with: StringName # runs whenever that one runs, and has no switch of its own
	var path: Array[PackedFloat64Array] = []


class Lamp extends RefCounted:
	var at: PackedFloat64Array
	var lumens: float
	var kelvin: float
	var cone: float
	var turn: PackedFloat64Array
	var moves: StringName # what it rides on, and which copy of that
	var which: int


## A point of use: sit, lie, hand, power, water... `face` is where the person looks.
class Anchor extends RefCounted:
	var id: StringName
	var kind: StringName
	var at: PackedFloat64Array
	var face: float


class Fact extends RefCounted:
	var id: StringName
	var value: float
	var unit: String


## All that is not a part.
class Details extends RefCounted:
	var box: PackedFloat64Array
	var below: float
	var clear: Dictionary[StringName, float] = {}
	## The opening a door or a window cuts; empty for all others.
	var cut: Dictionary[StringName, float] = {}
	var moving: Array[Moving] = []
	var lights: Array[Lamp] = []
	var anchors: Array[Anchor] = []
	var facts: Array[Fact] = []


## A piece of a run: a straight ("parts"), a "corner" or an "end", where it stands and what it is told.
class Place extends RefCounted:
	var which: StringName = &"parts"
	var extra: Dictionary[StringName, float] = {}
	var at: Vector3 = Vector3.ZERO
	var turn: float = 0.0


## The chosen values held to their limits.
class Settled extends RefCounted:
	var numbers: Array[float] = []
	var materials: Dictionary[StringName, StringName] = {}

	func own(m: StringName) -> StringName:
		return materials.get(m, m)


## A sum with a name, and where its number goes.
class _Let extends RefCounted:
	var slots: Array[int] = []
	var sums: ObjectFormula.Sums


## Every name a formula sees once the place has said its own (`len` and `turn` of a run).
class _Scope extends RefCounted:
	var names: Array[String]
	var lets: Array[_Let] = []
	var plans: Dictionary[StringName, Array] = {}
	var loose: Dictionary[String, ObjectFormula.Sums] = {}


## A part of the recipe made ready: what never changes, what is the same for all copies, and what each copy works out.
class _Plan extends RefCounted:
	var common: Common
	var names: Array[String]
	var count: ObjectFormula.Sums
	var slot_i: int
	var slot_n: int
	var once: Array[_Let] = []
	var each: Array[_Let] = []
	var lent: Array[int] = [] # places of the recipe's own names that a part gives another meaning: every copy finds the recipe's again
	var when: ObjectFormula.Sums = null
	var row: PackedFloat64Array = PackedFloat64Array()
	var still: ObjectFormula.Sums = null
	var still_at: Array[int] = []
	var moving: ObjectFormula.Sums = null
	var moving_at: Array[int] = []
	var ends: int
	var size: int
	var round_at: int
	var points: Array[int] = []
	var path: Array[int] = []
	var holes: Array[Array] = []
	var numbers: Dictionary[StringName, int] = {}
	var label_at: int = -1
	var materials: Array[StringName] = []
	var pick_at: int = -1
	var label_materials: Array[StringName] = []
	var label_pick_at: int = -1
	var faces: Dictionary[StringName, StringName] = {}


var id: StringName
## run, opening, facade, structure, flight, roof, area, wall, ground, floor, ceiling or surface.
var place: StringName
var params: Array[Param] = []
## The file as it is.
var data: Dictionary
## Whether the seed changes anything: without rand() in it, all seeds give the same object.
var has_chance: bool
## Why the last call gave nothing; empty when all went well.
var fault: String = ""

var _number_names: Array[String] = []
var _scopes: Dictionary[String, _Scope] = {}


func _init(said: Dictionary) -> void:
	data = said
	id = _word(said, "id")
	place = _word(said, "place")
	has_chance = JSON.stringify(said).contains("rand(")
	for d: Dictionary in _list(said, "params"):
		var p: Param = Param.new()
		p.id = _word(d, "id")
		p.type = _word(d, "type")
		p.name = d.get("name", {})
		p.unit = d.get("unit", "")
		p.fallback = d.get("default")
		p.data = d
		for o: Dictionary in _list(d, "options"):
			p.options.append(_word(o, "id"))
		params.append(p)
		if p.type == &"material":
			continue
		if p.type != &"choice" and p.type != &"switch":
			p._limits = ObjectFormula.Sums.new([ObjectFormula.read(d.get("min")), ObjectFormula.read(d.get("max")), ObjectFormula.read(d.get("step"))], _number_names)
		_number_names.append(p.id)


## Reads a recipe's file; null where it cannot be read.
static func from_file(path: String) -> ObjectRecipe:
	var read: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not read is Dictionary:
		return null
	var said: Dictionary = read
	return ObjectRecipe.new(said)


## The number a formula says, or NAN. For what is not in a recipe; a recipe's own formulas are read once and kept.
static func value(formula: Variant, names: Dictionary = {}, object_seed: int = 0) -> float:
	var known: Array[String] = []
	var numbers: Array[float] = []
	for k: String in names:
		known.append(k)
		numbers.append(names[k])
	var chance: ObjectFormula.Chance = ObjectFormula.Chance.new(object_seed)
	var out: PackedFloat64Array = ObjectFormula.Sums.new([ObjectFormula.read(formula)], known).work(numbers, chance)
	return out[0] if out.size() == 1 else NAN


# ---------------------------------------------------------------- values

## Every parameter's value: the chosen one held to its limits and its step, else its own. A choice is its place in the list, a switch 0 or
## 1; a material keeps its name.
func settle(chosen: Dictionary = {}) -> Settled:
	fault = ""
	var out: Settled = Settled.new()
	var chance: ObjectFormula.Chance = ObjectFormula.Chance.new()
	for p: Param in params:
		var v: Variant = chosen.get(p.id, p.fallback)
		match p.type:
			&"material":
				out.materials[p.id] = StringName(str(v))
			&"choice":
				var k: int = p.options.find(str(v))
				if k < 0:
					chance.fail("%s: no option '%s'" % [p.id, v])
				out.numbers.append(float(k))
			&"switch":
				out.numbers.append(1.0 if v else 0.0)
			_:
				if not (v is float or v is int):
					chance.fail("%s: no number: %s" % [p.id, v])
					break
				var limits: PackedFloat64Array = p._limits.work(out.numbers, chance)
				if limits.is_empty():
					break
				var x: float = v
				x = maxf(limits[0], minf(limits[1], x))
				if limits[2] > 0.0:
					x = maxf(limits[0], minf(limits[1], limits[0] + _rounded((x - limits[0]) / limits[2]) * limits[2]))
				out.numbers.append(x)
	fault = chance.fault
	return out


## A number parameter's least, most and step as things stand now.
func limits_of(param: StringName, chosen: Dictionary = {}) -> PackedFloat64Array:
	var settled: Settled = settle(chosen)
	for p: Param in params:
		if p.id == param and p._limits != null:
			return p._limits.work(settled.numbers.slice(0, _number_names.find(param)), ObjectFormula.Chance.new())
	return PackedFloat64Array()


## Every name a formula of the recipe may use, with its number.
func named(chosen: Dictionary = {}, object_seed: int = 0, extra: Dictionary[StringName, float] = {}) -> Dictionary[StringName, float]:
	var out: Dictionary[StringName, float] = {}
	var settled: Settled = settle(chosen)
	if not fault.is_empty():
		return out
	var chance: ObjectFormula.Chance = ObjectFormula.Chance.new(object_seed)
	var scope: _Scope = _scope(extra)
	var numbers: Array[float] = _begin(settled, extra, scope, chance)
	fault = chance.fault
	for k: int in (scope.names.size() if fault.is_empty() else 0):
		out[StringName(scope.names[k])] = numbers[k]
	return out


func _scope(extra: Dictionary[StringName, float]) -> _Scope:
	var key: String = ",".join(PackedStringArray(extra.keys()))
	var scope: _Scope = _scopes.get(key)
	if scope != null:
		return scope
	scope = _Scope.new()
	_scopes[key] = scope
	scope.names = _number_names.duplicate()
	for k: StringName in extra:
		if not scope.names.has(k):
			scope.names.append(k)
	scope.lets = _read_lets(_list(data, "let"), scope.names)
	return scope


## The sums of a "let" in as few goes as their order allows. `names` gains theirs.
static func _read_lets(list: Array, names: Array[String]) -> Array[_Let]:
	var out: Array[_Let] = []
	var known: Array[String] = names.duplicate()
	var now: Array[String] = []
	var formulas: Array[ObjectFormula] = []
	var slots: Array[int] = []
	for k: int in list.size() + 1:
		var name: String = ""
		var f: ObjectFormula = null
		if k < list.size():
			var l: Dictionary = list[k]
			name = l["id"]
			f = ObjectFormula.read(l["is"])
		var waits: bool = f == null or now.has(name)
		if f != null:
			for n: String in f.names:
				waits = waits or now.has(n)
		if waits and not formulas.is_empty():
			var let: _Let = _Let.new()
			let.sums = ObjectFormula.Sums.new(formulas, known)
			let.slots = slots
			out.append(let)
			for n: String in now:
				if not known.has(n):
					known.append(n)
			now = []
			formulas = []
			slots = []
		if f != null:
			if not names.has(name):
				names.append(name)
			now.append(name)
			formulas.append(f)
			slots.append(names.find(name))
	return out


func _begin(settled: Settled, extra: Dictionary[StringName, float], scope: _Scope, chance: ObjectFormula.Chance) -> Array[float]:
	var numbers: Array[float] = settled.numbers.duplicate()
	var _error: int = numbers.resize(scope.names.size())
	for k: StringName in extra:
		numbers[scope.names.find(k)] = extra[k]
	for l: _Let in scope.lets:
		_work_let(l, numbers, chance)
	return numbers


static func _work_let(l: _Let, numbers: Array[float], chance: ObjectFormula.Chance) -> void:
	var got: PackedFloat64Array = l.sums.work(numbers, chance)
	var k: int = 0
	for x: float in got:
		numbers[l.slots[k]] = x
		k += 1


# ---------------------------------------------------------------- parts

## The parts with their numbers. `extra`: what the place gives: `len`, a run's length between two corners, and `turn`, a corner's degrees.
## `which`: "parts", or a run's "corner" or "end".
func build(chosen: Dictionary = {}, object_seed: int = 0, extra: Dictionary[StringName, float] = {}, which: StringName = &"parts") -> Array[Part]:
	var out: Array[Part] = []
	var settled: Settled = settle(chosen)
	if not fault.is_empty():
		return out
	var chance: ObjectFormula.Chance = ObjectFormula.Chance.new(object_seed)
	var scope: _Scope = _scope(extra)
	var numbers: Array[float] = _begin(settled, extra, scope, chance)
	if not scope.plans.has(which):
		scope.plans[which] = _plans(which, scope.names)
	for plan: _Plan in scope.plans[which]:
		if not chance.fault.is_empty():
			break
		_copies(plan, numbers.duplicate(), settled, chance, out)
	fault = chance.fault
	if not fault.is_empty():
		out.clear()
	return out


func _copies(plan: _Plan, numbers: Array[float], settled: Settled, chance: ObjectFormula.Chance, out: Array[Part]) -> void:
	if not SHAPES.has(plan.common.shape):
		chance.fail("part %d: no shape '%s'" % [plan.common.part, plan.common.shape])
		return
	var _error: int = numbers.resize(plan.names.size())
	numbers[plan.slot_i] = 0.0
	var counted: PackedFloat64Array = plan.count.work(numbers, chance)
	if counted.is_empty():
		return
	var count: int = int(_rounded(counted[0]))
	if count > MOST_COPIES:
		chance.fail("part %d: %d copies (%d at most)" % [plan.common.part, count, MOST_COPIES])
	if count < 1 or count > MOST_COPIES:
		return
	numbers[plan.slot_n] = float(count)
	var c: Common = plan.common
	if c.of != count or not plan.faces.is_empty(): # what is shared changes with the count and the chosen materials
		c = _common_again(plan, count, settled)
	for l: _Let in plan.once:
		_work_let(l, numbers, chance)
	var row: PackedFloat64Array = PackedFloat64Array()
	var last: Form = null
	var kept: Array[float] = []
	for at: int in plan.lent:
		kept.append(numbers[at])
	for i: int in count:
		numbers[plan.slot_i] = float(i)
		for k: int in plan.lent.size():
			numbers[plan.lent[k]] = kept[k]
		for l: _Let in plan.each:
			_work_let(l, numbers, chance)
		if plan.when != null:
			var there: PackedFloat64Array = plan.when.work(numbers, chance)
			if there.is_empty():
				return
			if there[0] == 0.0:
				continue
		if row.is_empty(): # only now: what no copy needs is never worked out
			row = plan.row.duplicate()
			if plan.still != null and not plan.still.work_into(numbers, chance, row, plan.still_at):
				return
		if plan.moving != null and not plan.moving.work_into(numbers, chance, row, plan.moving_at):
			return
		var p: Part = Part.new()
		p.common = c
		p.copy = i
		p.at = row.slice(0, 3)
		p.turn = row.slice(3, _PLACED)
		p.material = settled.own(plan.materials[0] if plan.pick_at < 0 else plan.materials[posmod(floori(row[plan.pick_at]), plan.materials.size())])
		if plan.label_at >= 0:
			p.label_material = settled.own(plan.label_materials[0] if plan.label_pick_at < 0 else plan.label_materials[posmod(floori(row[plan.label_pick_at]), plan.label_materials.size())])
		var form: PackedFloat64Array = row.slice(_PLACED, plan.ends)
		if last == null or form != last.row:
			last = _formed(plan, row, form)
		p.form = last
		out.append(p)


static func _common_again(plan: _Plan, count: int, settled: Settled) -> Common:
	var old: Common = plan.common
	var c: Common = Common.new()
	c.part = old.part
	c.shape = old.shape
	c.levels = old.levels
	c.of = count
	c.moves = old.moves
	c.picture = old.picture
	c.section = old.section
	c.grain = old.grain
	c.hide = old.hide
	c.joined = old.joined
	c.fit = old.fit
	c.flat = old.flat
	c.today = old.today
	for side: StringName in plan.faces:
		c.faces[side] = settled.own(plan.faces[side])
	plan.common = c
	return c


static func _formed(plan: _Plan, row: PackedFloat64Array, form: PackedFloat64Array) -> Form:
	var f: Form = Form.new()
	f.row = form
	f.size = row.slice(_PLACED, _PLACED + plan.size)
	f.rounding = row[plan.round_at]
	var at: int = plan.round_at + 1
	for n: int in plan.points:
		f.points.append(row.slice(at, at + n))
		at += n
	for n: int in plan.path:
		f.path.append(row.slice(at, at + n))
		at += n
	for hole: Array[int] in plan.holes:
		var ring_points: Array[PackedFloat64Array] = []
		for n: int in hole:
			ring_points.append(row.slice(at, at + n))
			at += n
		f.holes.append(ring_points)
	if plan.label_at >= 0:
		f.label_at = row.slice(plan.label_at, plan.label_at + 4)
	for k: StringName in plan.numbers:
		var x: float = row[plan.numbers[k]]
		match k:
			&"radius": f.radius = x
			&"thick": f.thick = x
			&"crown": f.crown = x
			&"bend": f.bend = x
			&"sag": f.sag = x
			&"sweep": f.sweep = x
			&"taper": f.taper = x
			&"bow": f.bow = x
			&"seam": f.seam = x
			&"oval": f.oval = x
			&"folds": f.folds = x
			&"square": f.square = x
			&"cup": f.cup = x
			&"steps": f.steps = x
			&"around": f.around = x
			&"twist": f.twist = x
			&"across": f.across = x
	return f


func _plans(which: StringName, names: Array[String]) -> Array[_Plan]:
	var out: Array[_Plan] = []
	var list: Array = _list(data, which)
	for k: int in list.size():
		var d: Dictionary = list[k]
		if _word(d, "today") != &"only": # that one is for the table the game of today reads
			out.append(_plan(k, d, names))
	return out


static func _plan(k: int, d: Dictionary, base: Array[String]) -> _Plan:
	var plan: _Plan = _Plan.new()
	var c: Common = Common.new()
	c.part = k
	c.shape = _word(d, "shape")
	var levels: Array = _list(d, "levels")
	c.levels = PackedInt32Array(levels) if levels.size() == 2 else PackedInt32Array([0, 0])
	c.moves = _word(d, "moves")
	c.picture = _word(d, "picture")
	c.section = _word(d, "section") if d.has("section") else &"round"
	c.grain = _word(d, "grain")
	c.hide = PackedStringArray(_list(d, "hide"))
	c.joined = _yes(d, "joined")
	c.fit = _yes(d, "fit")
	c.flat = _yes(d, "flat")
	c.today = _word(d, "today")
	c.of = -1
	plan.common = c
	# Its names: the recipe's, then i and n, then its own.
	plan.names = base.duplicate()
	for n: String in ["i", "n"]:
		if not plan.names.has(n):
			plan.names.append(n)
	plan.slot_i = plan.names.find("i")
	plan.slot_n = plan.names.find("n")
	var counting: Array[String] = plan.names.duplicate()
	if not base.has("n"): # the count cannot ask how many there are; a name nobody can write keeps the place
		counting[plan.slot_n] = "0"
	plan.count = ObjectFormula.Sums.new([ObjectFormula.read(d.get("count", 1.0))], counting)
	# What changes from copy to copy is worked out for each; all else once.
	var moving: Array[String] = ["i"]
	var once: Array = []
	var each: Array = []
	for l: Dictionary in _list(d, "let"):
		var name: String = _word(l, "id")
		if base.has(name) and not plan.lent.has(base.find(name)):
			plan.lent.append(base.find(name))
		if base.has(name) or _moves(ObjectFormula.read(l["is"]), moving):
			moving.append(name)
			each.append(l)
		else:
			once.append(l)
	plan.once = _read_lets(once, plan.names)
	plan.each = _read_lets(each, plan.names)
	if d.has("when"):
		plan.when = ObjectFormula.Sums.new([ObjectFormula.read(d["when"])], plan.names)
	var said: Array = []
	said.append_array(_row(d, "at"))
	said.append_array(_row(d, "turn"))
	var size: Array = _list(d, "size")
	plan.size = size.size()
	said.append_array(size)
	plan.round_at = said.size()
	said.append(d.get("round", 0.0))
	for q: Array in _list(d, "points"):
		plan.points.append(q.size())
		said.append_array(q)
	for q: Array in _list(d, "path"):
		plan.path.append(q.size())
		said.append_array(q)
	for hole: Array in _list(d, "holes"):
		var sizes: Array[int] = []
		for q: Array in hole:
			sizes.append(q.size())
			said.append_array(q)
		plan.holes.append(sizes)
	for name: StringName in _NUMBERS:
		if d.has(name):
			plan.numbers[name] = said.size()
			said.append(d[name])
	plan.ends = said.size()
	if d.has("label"):
		var label: Dictionary = d["label"]
		plan.label_at = said.size()
		said.append_array(_list(label, "at"))
		plan.ends = said.size()
		plan.label_materials = _materials(label["material"])
		if label["material"] is Array:
			plan.label_pick_at = said.size()
			said.append(label.get("pick", "i"))
	plan.materials = _materials(d["material"])
	if d["material"] is Array:
		plan.pick_at = said.size()
		said.append(d.get("pick", "i"))
	if d.has("faces"):
		var faces: Dictionary = d["faces"]
		for side: String in faces:
			plan.faces[StringName(side)] = _word(faces, side)
	# The numbers that are formulas, in two goes.
	var still: Array[ObjectFormula] = []
	var each_time: Array[ObjectFormula] = []
	var _error: int = plan.row.resize(said.size())
	for q: int in said.size():
		if said[q] is float or said[q] is int:
			plan.row[q] = said[q]
			continue
		var f: ObjectFormula = ObjectFormula.read(said[q])
		if _moves(f, moving):
			each_time.append(f)
			plan.moving_at.append(q)
		else:
			still.append(f)
			plan.still_at.append(q)
	if not still.is_empty():
		plan.still = ObjectFormula.Sums.new(still, plan.names)
	if not each_time.is_empty():
		plan.moving = ObjectFormula.Sums.new(each_time, plan.names)
	return plan


static func _moves(f: ObjectFormula, moving: Array[String]) -> bool:
	for n: String in f.names:
		if moving.has(n):
			return true
	return false


static func _materials(said: Variant) -> Array[StringName]:
	var out: Array[StringName] = []
	if said is Array:
		for m: String in said:
			out.append(StringName(m))
	else:
		out.append(StringName(str(said)))
	return out


# ---------------------------------------------------------------- details

## All that is not a part: the box, what moves, lights, points of use, the opening cut, the free space and the facts told to the player.
## What repeats is written out one by one, so nobody works out `each` or `count` again. Null where it cannot be worked out.
func details(chosen: Dictionary = {}, object_seed: int = 0, extra: Dictionary[StringName, float] = {}) -> Details:
	var settled: Settled = settle(chosen)
	if not fault.is_empty():
		return null
	var chance: ObjectFormula.Chance = ObjectFormula.Chance.new(object_seed)
	var scope: _Scope = _scope(extra)
	var ask: _Ask = _Ask.new()
	ask.scope = scope
	ask.chance = chance
	ask.numbers = _begin(settled, extra, scope, chance)
	var out: Details = Details.new()
	out.box = ask.row(_list(data, "box"))
	out.below = ask.one(data.get("below", 0.0))
	out.clear = ask.all(_table(data, "clear"))
	out.cut = ask.all(_table(data, "cut"))
	for m: Dictionary in _list(data, "moving"):
		var n: int = ask.many(m.get("each", 1.0))
		for i: int in n:
			if ask.copy(m, i, n):
				out.moving.append(_moving(m, i, n, ask))
	for l: Dictionary in _list(data, "lights"):
		var n: int = ask.many(l.get("count", 1.0))
		for i: int in n:
			if ask.copy(l, i, n):
				var x: Lamp = Lamp.new()
				x.at = ask.row(_list(l, "at"))
				x.lumens = ask.one(l["lumens"])
				x.kelvin = ask.one(l["kelvin"])
				x.cone = ask.one(l.get("cone", 360.0))
				x.turn = ask.row(_row(l, "turn"))
				x.moves = _word(l, "moves")
				for m: Moving in out.moving:
					if m.id == x.moves:
						x.which = floori(i * m.of / float(n))
				out.lights.append(x)
	for a: Dictionary in _list(data, "anchors"):
		var n: int = ask.many(a.get("count", 1.0))
		for i: int in n:
			if ask.copy(a, i, n):
				var x: Anchor = Anchor.new()
				x.id = _word(a, "id")
				x.kind = _word(a, "kind")
				x.at = ask.row(_list(a, "at"))
				x.face = ask.one(a.get("face", 0.0))
				out.anchors.append(x)
	ask.alone()
	for q: Dictionary in _list(data, "facts"):
		if ask.one(q.get("when", 1.0)) != 0.0:
			var x: Fact = Fact.new()
			x.id = _word(q, "id")
			x.value = ask.one(q["is"])
			x.unit = q.get("unit", "")
			out.facts.append(x)
	fault = chance.fault
	return out if fault.is_empty() else null


## The numbers of a list of formulas of this recipe, NAN where one cannot be worked out: where a handle stands.
func numbers_of(said: Array, chosen: Dictionary, object_seed: int, extra: Dictionary[StringName, float] = {}) -> PackedFloat64Array:
	var settled: Settled = settle(chosen)
	var ask: _Ask = _Ask.new()
	ask.scope = _scope(extra)
	ask.chance = ObjectFormula.Chance.new(object_seed)
	ask.numbers = _begin(settled, extra, ask.scope, ask.chance)
	return ask.row(said)


static func _moving(m: Dictionary, i: int, n: int, ask: _Ask) -> Moving:
	var x: Moving = Moving.new()
	x.id = _word(m, "id")
	x.index = i
	x.of = n
	x.kind = _word(m, "kind")
	x.axis = ask.row(_list(m, "axis"))
	x.at = ask.row(_row(m, "at"))
	x.open = ask.one(m["open"])
	x.seconds = ask.one(m["seconds"])
	x.start = ask.one(m.get("start", 0.0))
	x.span = ask.one(m.get("span", 0.0))
	x.width = ask.one(m.get("width", 0.0))
	x.hold = ask.one(m.get("hold", x.hold))
	x.brake = ask.one(m.get("brake", x.brake))
	x.slow = ask.one(m.get("slow", x.slow))
	x.drag = ask.one(m.get("drag", x.drag))
	x.wet = ask.one(m.get("wet", x.drag))
	if m.has("pool"):
		x.pool = ask.one(m["pool"])
	x.apart = _yes(m, "apart")
	x.loop = _yes(m, "loop")
	x.level = _yes(m, "level")
	x.sway = _yes(m, "sway")
	x.fall = _yes(m, "fall")
	x.on = _word(m, "on")
	x.with = _word(m, "with")
	for q: Array in _list(m, "path"):
		x.path.append(ask.row(q))
	return x


## Works out loose formulas against a recipe's names, with i and n behind them.
class _Ask extends RefCounted:
	var scope: _Scope
	var chance: ObjectFormula.Chance
	var numbers: Array[float]
	var i: float = NAN
	var n: float = NAN

	func alone() -> void:
		i = NAN
		n = NAN

	func many(said: Variant) -> int:
		i = 0.0
		n = NAN
		return int(ObjectRecipe._rounded(one(said)))

	func copy(d: Dictionary, k: int, of: int) -> bool:
		i = float(k)
		n = float(of)
		return one(d.get("when", 1.0)) != 0.0

	func one(said: Variant) -> float:
		if said is float or said is int:
			return said
		var key: String = "%d%d %s" % [int(is_nan(i)), int(is_nan(n)), said]
		var sums: ObjectFormula.Sums = scope.loose.get(key)
		var here: Array[float] = numbers.duplicate()
		if not is_nan(i):
			here.append(i)
		if not is_nan(n):
			here.append(n)
		if sums == null: # the copy's own i and n stand before anything of that name
			var names: Array[String] = scope.names.duplicate()
			for name: String in (["i", "n"] if not is_nan(n) else ["i"] if not is_nan(i) else []) as Array[String]:
				if names.has(name):
					names[names.find(name)] = "0"
				names.append(name)
			sums = ObjectFormula.Sums.new([ObjectFormula.read(said)], names)
			scope.loose[key] = sums
		var out: PackedFloat64Array = sums.work(here, chance)
		return out[0] if not out.is_empty() else 0.0

	func row(said: Array) -> PackedFloat64Array:
		var out: Array[float] = []
		for x: Variant in said:
			out.append(one(x))
		return PackedFloat64Array(out)

	func all(said: Dictionary) -> Dictionary[StringName, float]:
		var out: Dictionary[StringName, float] = {}
		for k: String in said:
			out[StringName(k)] = one(said[k])
		return out


# ---------------------------------------------------------------- runs

## The pieces of a run along `path` (x and z in metres): one per straight, one per corner, one per end. Anything else is one piece.
func pieces(path: PackedVector2Array) -> Array[Place]:
	var out: Array[Place] = []
	if place != &"run":
		out.append(Place.new())
		return out
	var p: PackedVector2Array = stretched(path if path.size() > 1 else PackedVector2Array([Vector2(-1.5, 0.0), Vector2(1.5, 0.0)]))
	var n: int = p.size() - 1
	var closed: bool = p.size() > 3 and p[0].distance_to(p[n]) < 0.01
	var way: Array[float] = []
	for k: int in n:
		var d: Vector2 = p[k + 1] - p[k]
		way.append(rad_to_deg(atan2(-d.y, d.x)))
		if d.length() > 0.05:
			out.append(_place(&"parts", d.length(), 0.0, (p[k] + p[k + 1]) / 2.0, way[k]))
	for k: int in range(1, n):
		out.append(_place(&"corner", 1.0, _bend(way[k - 1], way[k]), p[k], way[k - 1]))
	if closed:
		out.append(_place(&"corner", 1.0, _bend(way[n - 1], way[0]), p[0], way[n - 1]))
	else:
		out.append(_place(&"end", 1.0, 180.0, p[0], way[0] + 180.0))
		out.append(_place(&"end", 1.0, 0.0, p[n], way[n - 1]))
	return out


## The path with its long straights broken into stretches.
static func stretched(path: PackedVector2Array) -> PackedVector2Array:
	var out: Array[Vector2] = [path[0]]
	for k: int in range(1, path.size()):
		var n: int = maxi(1, ceili(path[k - 1].distance_to(path[k]) / LONGEST_STRAIGHT - 1e-6))
		for i: int in range(1, n + 1):
			out.append(path[k - 1].lerp(path[k], float(i) / n))
	return PackedVector2Array(out)


static func _place(which: StringName, length: float, corner: float, at: Vector2, turned_by: float) -> Place:
	var q: Place = Place.new()
	q.which = which
	q.extra = {&"len": length, &"turn": corner}
	q.at = Vector3(at.x, 0.0, at.y)
	q.turn = turned_by
	return q


static func _bend(a: float, b: float) -> float:
	return fposmod(b - a + 540.0, 360.0) - 180.0


# ---------------------------------------------------------------- outlines

## How many flat faces a round of radius `r` is drawn with: its edge strays less than half a millimetre near.
static func sides(r: float, level: int = 0) -> int:
	var n: int = maxi(8, mini(48, ceili(111.0 * sqrt(maxf(r, 0.0)))))
	return n if level == 0 else maxi(6, n >> 1) if level == 1 else maxi(4, n >> 2)


## In how many steps a box's rounded edge is drawn.
static func eased(r: float) -> int:
	return 1 if r <= 0.006 else 2 if r <= 0.02 else 3 if r <= 0.045 else 4


## Twice an outline's area: above nought where it runs anticlockwise.
static func area(points: Array[PackedFloat64Array]) -> float:
	var sum: float = 0.0
	for k: int in points.size():
		sum += points[k - 1][0] * points[k][1] - points[k][0] * points[k - 1][1]
	return sum


## An outline's points [x, y, round, bow] as plain points, six numbers each: x, y, the normal of the edge that ends there and of the edge
## that begins there. `round` eases a corner by an arc of that radius (held to what its two edges have room for); `bow` swells the edge to
## the next point by that many metres, outwards where the outline runs anticlockwise. A corner beside a bowed edge is never rounded.
static func flat(points: Array[PackedFloat64Array], level: int = 0, closed: bool = true) -> PackedFloat64Array:
	var n: int = points.size()
	var out: PackedFloat64Array = PackedFloat64Array()
	var came: Dictionary[int, Vector2] = {} # the normal a bowed edge brings to the point it ends at
	for i: int in n:
		var p: PackedFloat64Array = points[i]
		var x: float = p[0]
		var y: float = p[1]
		var bow: float = p[3] if p.size() > 3 else 0.0
		var before: PackedFloat64Array = points[i - 1]
		var after: PackedFloat64Array = points[(i + 1) % n]
		var placed: bool = false
		if p.size() > 2 and p[2] > 0.0 and (closed or (i > 0 and i < n - 1)) and (before.size() < 4 or before[3] == 0.0) and bow == 0.0:
			var r_before: float = before[2] if before.size() > 2 and (closed or i > 1) else 0.0
			var r_after: float = after[2] if after.size() > 2 and (closed or i < n - 2) else 0.0
			placed = _ease(x, y, p[2], before, after, r_before, r_after, level, out)
		if not placed:
			_put(out, x, y, NAN, NAN)
		if bow != 0.0 and (closed or i < n - 1):
			var dx: float = after[0] - x
			var dy: float = after[1] - y
			var half: float = sqrt(dx * dx + dy * dy) / 2.0
			if half > 1e-9:
				var b: float = absf(bow)
				var way: float = 1.0 if bow > 0.0 else -1.0
				var radius: float = (half * half + b * b) / (2.0 * b)
				var turn: float = 4.0 * atan(b / half)
				var cx: float = x + dx / 2.0 + way * dy / (2.0 * half) * (b - radius)
				var cy: float = y + dy / 2.0 - way * dx / (2.0 * half) * (b - radius)
				var steps: int = maxi(2, ceili(sides(radius, level) * turn / TAU - 1e-9))
				out[-2] = way * (x - cx) / radius
				out[-1] = way * (y - cy) / radius
				for j: int in range(1, steps + 1):
					var c: float = cos(turn * j / steps)
					var s: float = way * sin(turn * j / steps)
					var ox: float = (x - cx) * c - (y - cy) * s
					var oy: float = (x - cx) * s + (y - cy) * c
					if j < steps:
						_put(out, cx + ox, cy + oy, way * ox / radius, way * oy / radius)
					else:
						came[(i + 1) % n] = Vector2(way * ox / radius, way * oy / radius)
	return _smoothed(_kept(out, closed), points, came, closed)


static func _put(out: PackedFloat64Array, x: float, y: float, nx: float, ny: float) -> void:
	out.append_array(PackedFloat64Array([x, y, nx, ny, nx, ny]))


## The arc that eases a corner; false where there is no room or no corner.
static func _ease(x: float, y: float, r: float, before: PackedFloat64Array, after: PackedFloat64Array, r_before: float, r_after: float, level: int, out: PackedFloat64Array) -> bool:
	var ax: float = before[0] - x
	var ay: float = before[1] - y
	var bx: float = after[0] - x
	var by: float = after[1] - y
	var la: float = sqrt(ax * ax + ay * ay)
	var lb: float = sqrt(bx * bx + by * by)
	if la <= 1e-9 or lb <= 1e-9:
		return false
	ax /= la
	ay /= la
	bx /= lb
	by /= lb
	var between: float = acos(clampf(ax * bx + ay * by, -1.0, 1.0))
	if between <= 1e-3 or between >= PI - 1e-3:
		return false
	var half: float = tan(between / 2.0)
	var reach: float = minf(r / half, minf(la * r / (r + r_before), lb * r / (r + r_after)))
	var ease_by: float = reach * half
	var turn: float = PI - between
	var mx: float = ax + bx
	var my: float = ay + by
	var lm: float = sqrt(mx * mx + my * my)
	var far: float = ease_by / sin(between / 2.0)
	var cx: float = x + mx / lm * far
	var cy: float = y + my / lm * far
	var sx: float = x + ax * reach - cx
	var sy: float = y + ay * reach - cy
	var way: float = 1.0 if ay * bx - ax * by > 0.0 else -1.0
	var steps: int = maxi(1, ceili(sides(ease_by, level) * turn / TAU - 1e-9))
	for j: int in steps + 1:
		var c: float = cos(turn * j / steps)
		var s: float = way * sin(turn * j / steps)
		var dx: float = sx * c - sy * s
		var dy: float = sx * s + sy * c
		_put(out, cx + dx, cy + dy, way * dx / ease_by, way * dy / ease_by)
	return true


## Without the points that stand on the one before.
static func _kept(all: PackedFloat64Array, closed: bool) -> PackedFloat64Array:
	var size: int = all.size()
	var out: PackedFloat64Array = PackedFloat64Array()
	var last: int = size - 6
	for k: int in range(0, size, 6):
		var dx: float = all[k] - all[last]
		var dy: float = all[k + 1] - all[last + 1]
		if (k == 0 and not closed) or sqrt(dx * dx + dy * dy) > 1e-7:
			out.append_array(all.slice(k, k + 6))
		last = k
	return out


## The normals the arcs left open: a turn under 40 degrees is drawn as a curve, any other as an edge.
static func _smoothed(q: PackedFloat64Array, points: Array[PackedFloat64Array], came: Dictionary[int, Vector2], closed: bool) -> PackedFloat64Array:
	var m: int = _count(q)
	for i: int in came:
		for k: int in m:
			if q[k * 6] == points[i][0] and q[k * 6 + 1] == points[i][1]:
				q[k * 6 + 2] = came[i].x
				q[k * 6 + 3] = came[i].y
				break
	var edges: PackedFloat64Array = PackedFloat64Array()
	for k: int in m: # the outward normal of the edge that begins at k
		var o: int = (k + 1) % m * 6
		var dx: float = q[o] - q[k * 6]
		var dy: float = q[o + 1] - q[k * 6 + 1]
		var l: float = sqrt(dx * dx + dy * dy)
		edges.append_array(PackedFloat64Array([dy / l, -dx / l] if l > 0.0 else [0.0, 0.0]))
	for k: int in m:
		var at: int = k * 6
		var first: bool = not closed and k == 0
		var final: bool = not closed and k == m - 1
		var e: int = (k + m - 1) % m * 2
		var f: int = k * 2
		if is_nan(q[at + 2]) and is_nan(q[at + 4]) and not first and not final and edges[e] * edges[f] + edges[e + 1] * edges[f + 1] >= 0.766:
			var sx: float = edges[e] + edges[f]
			var sy: float = edges[e + 1] + edges[f + 1]
			var l: float = sqrt(sx * sx + sy * sy)
			q[at + 2] = sx / l
			q[at + 3] = sy / l
			q[at + 4] = sx / l
			q[at + 5] = sy / l
			continue
		if is_nan(q[at + 2]):
			q[at + 2] = edges[f if first else e]
			q[at + 3] = edges[(f if first else e) + 1]
		if is_nan(q[at + 4]):
			q[at + 4] = edges[e if final else f]
			q[at + 5] = edges[(e if final else f) + 1]
	return q


## A path that ends where it begins.
static func ring(path: PackedFloat64Array) -> bool:
	var n: int = path.size()
	return n > 9 and absf(path[0] - path[n - 3]) < 1e-9 and absf(path[1] - path[n - 2]) < 1e-9 and absf(path[2] - path[n - 1]) < 1e-9


## A tube's path with its corners bent by the radius `bend`, three numbers a point.
static func bent(path: Array[PackedFloat64Array], bend: float, level: int = 0) -> PackedFloat64Array:
	var all: PackedFloat64Array = PackedFloat64Array()
	for q: PackedFloat64Array in path:
		all.append_array(q)
	var loop: bool = ring(all)
	var n: int = path.size() - 1 if loop else path.size()
	if bend <= 0.0:
		return all
	var out: PackedFloat64Array = PackedFloat64Array()
	for i: int in n:
		var q: PackedFloat64Array = path[i]
		if not (loop or (i > 0 and i < n - 1)):
			out.append_array(q)
			continue
		var a: PackedFloat64Array = _less(path[(i + n - 1) % n], q)
		var b: PackedFloat64Array = _less(path[(i + 1) % n], q)
		var la: float = sqrt(_dot(a, a))
		var lb: float = sqrt(_dot(b, b))
		var between: float = acos(clampf(_dot(a, b) / maxf(la * lb, 1e-12), -1.0, 1.0))
		if not (between > 1e-2 and between < PI - 1e-2):
			out.append_array(q)
			continue
		var half: float = tan(between / 2.0)
		var reach: float = minf(bend / half, minf(la * (0.5 if loop or i > 1 else 1.0), lb * (0.5 if loop or i < n - 2 else 1.0)))
		var turn: float = PI - between
		var steps: int = maxi(1, ceili(sides(reach * half, level) * turn / TAU / (1.0 if level == 0 else 2.0) - 1e-9))
		var middle: PackedFloat64Array = PackedFloat64Array([a[0] / la + b[0] / lb, a[1] / la + b[1] / lb, a[2] / la + b[2] / lb])
		var far: float = reach * half / sin(between / 2.0) / sqrt(_dot(middle, middle))
		for j: int in steps + 1:
			var t: float = turn * j / steps
			var u: float = sin(turn - t) / sin(turn)
			var v: float = sin(t) / sin(turn)
			var on: PackedFloat64Array = q.duplicate()
			for k: int in 3:
				var c: float = q[k] + middle[k] * far
				on[k] = c + (q[k] + a[k] / la * reach - c) * u + (q[k] + b[k] / lb * reach - c) * v
			out.append_array(on)
	if loop:
		out.append_array(out.slice(0, 3))
	return out


static func _less(a: PackedFloat64Array, b: PackedFloat64Array) -> PackedFloat64Array:
	return PackedFloat64Array([a[0] - b[0], a[1] - b[1], a[2] - b[2]])


static func _dot(a: PackedFloat64Array, b: PackedFloat64Array) -> float:
	return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


# ---------------------------------------------------------------- where a part reaches

## The points a part reaches, in the object's axes, three numbers each: enough for its box.
static func corners(p: Part) -> PackedFloat64Array:
	var f: Form = p.form
	var s: PackedFloat64Array = f.size
	var local: PackedFloat64Array = PackedFloat64Array()
	var lift: float = 0.0
	match p.common.shape:
		&"box", &"puff":
			lift = s[1] / 2.0
			for x: float in [-0.5, 0.5]:
				for y: float in [-0.5, 0.5]:
					for z: float in [-0.5, 0.5]:
						local.append_array([x * s[0], y * s[1], z * s[2]])
		&"cyl":
			lift = s[1] / 2.0
			for a: int in 16:
				var c: float = cos(a * PI / 8.0)
				var d: float = sin(a * PI / 8.0)
				local.append_array([s[0] * c, -s[1] / 2.0, s[0] * d, s[2] * c, s[1] / 2.0, s[2] * d])
		&"ball":
			for axis: int in 3:
				for way: float in [-1.0, 1.0]:
					var q: PackedFloat64Array = p.at.duplicate()
					q[axis] += way * s[0]
					local.append_array(q)
			return local
		&"prism": # an outline (x, y) pushed `size[0]` deep, half each way along z
			var line: PackedFloat64Array = flat(f.points)
			for k: int in range(0, line.size(), 6):
				local.append_array([line[k], line[k + 1], -s[0] / 2.0, line[k], line[k + 1], s[0] / 2.0])
		&"lathe": # an outline (radius, y) turned about y, `sweep` degrees from +x towards -z
			var line: PackedFloat64Array = flat(f.points, 0, false)
			for k: int in range(0, line.size(), 6):
				for a: int in 17:
					var t: float = deg_to_rad(a * f.sweep / 16.0)
					local.append_array([line[k] * f.oval * cos(t), line[k + 1], -line[k] * sin(t)])
		&"tube": # a round, square or flat bar along a path
			var r: float = 0.0 if is_nan(f.radius) else f.radius
			for q: PackedFloat64Array in f.points:
				r = maxf(r, maxf(absf(q[0]), absf(q[1])))
			if not f.points.is_empty(): # an arc may rise beyond its points
				var line: PackedFloat64Array = flat(f.points)
				for k: int in range(0, line.size(), 6):
					r = maxf(r, maxf(absf(line[k]), absf(line[k + 1])))
			for q: PackedFloat64Array in f.path:
				for x: float in [-r, r]:
					for y: float in [-r, r]:
						for z: float in [-r, r]:
							local.append_array([q[0] + x, q[1] + y, q[2] + z])
		&"skin": # its outer line, without the folds
			var body: Skinned = skinned(f)
			for row: int in range(0, body.rows.size(), SKIN_ROW):
				for a: int in 16:
					local.append_array(on_skin(f, body.rows, row, a * PI / 8.0, 0))
		&"shell":
			var net: Net = shelled(p)
			for back: float in PackedFloat64Array([0.0, f.size[0]]):
				for k: int in net.at.size():
					var _full: bool = local.append(net.at[k] - net.normal[k] * back)
		&"sheet":
			if p.common.flat:
				_panel_corners(f, local)
			else:
				_cloth_corners(f, local)
		_: # card: a leaf's or a cloth's picture, wide and high from its foot
			local.append_array([-s[0] / 2.0, 0.0, 0.0, -s[0] / 2.0, s[1], 0.0, s[0] / 2.0, 0.0, 0.0, s[0] / 2.0, s[1], 0.0])
	var b: PackedFloat64Array = turning(p.turn)
	var out: PackedFloat64Array = PackedFloat64Array()
	for k: int in range(0, local.size(), 3):
		var x: float = local[k]
		var y: float = local[k + 1]
		var z: float = local[k + 2]
		out.append_array([p.at[0] + b[0] * x + b[1] * y + b[2] * z, p.at[1] + lift + b[3] * x + b[4] * y + b[5] * z, p.at[2] + b[6] * x + b[7] * y + b[8] * z])
	return out


## A plain panel between four corners: its own thickness counts.
static func _panel_corners(f: Form, local: PackedFloat64Array) -> void:
	var thick: float = f.size[0] if is_nan(f.thick) else f.thick
	for k: int in 4: # at each corner, the panel's two edges
		var u: PackedFloat64Array = _less(f.points[1], f.points[0]) if k < 2 else _less(f.points[2], f.points[3])
		var w: PackedFloat64Array = _less(f.points[3], f.points[0]) if k == 0 or k == 3 else _less(f.points[2], f.points[1])
		var across: PackedFloat64Array = PackedFloat64Array([w[1] * u[2] - w[2] * u[1], w[2] * u[0] - w[0] * u[2], w[0] * u[1] - w[1] * u[0]])
		var long: float = sqrt(_dot(across, across))
		if long == 0.0:
			long = 1.0
		for way: float in [-0.5, 0.5]:
			var on: PackedFloat64Array = f.points[k].duplicate()
			for a: int in 3:
				on[a] += across[a] / long * way * thick
			local.append_array(on)


## Four corners, a sag at its middle.
static func _cloth_corners(f: Form, local: PackedFloat64Array) -> void:
	for i: int in 7:
		for j: int in 7:
			var s: float = i / 6.0
			var t: float = j / 6.0
			var on: PackedFloat64Array = f.points[0].duplicate()
			for k: int in 3:
				var x: float = (f.points[0][k] * (1.0 - s) + f.points[1][k] * s) * (1.0 - t) + (f.points[3][k] * (1.0 - s) + f.points[2][k] * s) * t
				on[k] = x - (f.sag * 16.0 * s * (1.0 - s) * t * (1.0 - t) if k == 1 else 0.0)
			local.append_array(on)


## The rows of the matrix that turns about X, then Y, then Z, in degrees.
static func turning(turn: PackedFloat64Array) -> PackedFloat64Array:
	var cx: float = cos(deg_to_rad(turn[0]))
	var sx: float = sin(deg_to_rad(turn[0]))
	var cy: float = cos(deg_to_rad(turn[1]))
	var sy: float = sin(deg_to_rad(turn[1]))
	var cz: float = cos(deg_to_rad(turn[2]))
	var sz: float = sin(deg_to_rad(turn[2]))
	return PackedFloat64Array([cz * cy, cz * sy * sx - sz * cx, cz * sy * cx + sz * sx, sz * cy, sz * sy * sx + cz * cx, sz * sy * cx - cz * sx, -sy, cy * sx, cy * cx])


## The box round some parts: its lowest point, then its highest.
static func bounds(parts: Array[Part]) -> PackedFloat64Array:
	var out: PackedFloat64Array = PackedFloat64Array([INF, INF, INF, -INF, -INF, -INF])
	for p: Part in parts:
		var q: PackedFloat64Array = corners(p)
		for k: int in q.size():
			var a: int = k % 3
			out[a] = minf(out[a], q[k])
			out[a + 3] = maxf(out[a + 3], q[k])
	return out


# ---------------------------------------------------------------- what it costs

## What a part costs at a level (0 near, 1 medium, 2 far): the count the mesher gives. Only the near one draws eased edges; round parts
## lose sides.
static func triangles(p: Part, level: int = 0) -> int:
	var f: Form = p.form
	var s: PackedFloat64Array = f.size
	var near: bool = level == 0
	match p.common.shape:
		&"box":
			var label: int = 2 if f.labelled() else 0
			var hide: PackedStringArray = p.common.hide
			if near and f.bow > 0.0: # a front that swells: three faces across it
				var less: int = 0
				for side: String in hide:
					less += 4 if side == "top" or side == "bottom" else 2
				return label + 20 - less
			var e: int = eased(f.rounding) if near and f.rounding > 0.0 else 0
			return label + 12 + 24 * e + 8 * e * e - 2 * hide.size()
		&"cyl":
			return (8 if near and f.rounding > 0.0 else 4) * sides(maxf(s[0], s[2]), level) - 4
		&"ball":
			var n: int = ball_sides(s[0], level)
			return 2 * n * ((n >> 1) - 1)
		&"puff":
			var least: float = minf(f.size[0], minf(f.size[1], f.size[2])) / 2.0
			var plump: bool = minf(f.rounding if f.rounding > 0.0 else least * 0.6, least * 0.98) > 0.035
			return (640 if plump else 336) + ((256 if plump else 192) if f.seam > 0.0 else 0) if near else 108 if level == 1 else 12
		&"prism":
			var n: int = _count(flat(f.points, level))
			for hole: Array[PackedFloat64Array] in f.holes:
				n += _count(flat(hole, level))
			return 2 * n + 2 * (n - 2 + 2 * f.holes.size()) + (4 * n if near and f.rounding > 0.0 else 0)
		&"lathe":
			var points: PackedFloat64Array = flat(f.points, level, false)
			return 2 * (_count(points) - 1) * lathe_sides(points, f.sweep, level) + (0 if f.sweep >= 360.0 else 2 * (_count(points) - 2))
		&"tube":
			var path: PackedFloat64Array = bent(f.path, f.bend, level)
			var n: int = tube_sides(p, level)
			return 2 * n * (int(path.size() / 3.0) - 1) + (0 if ring(path) else 2 * (n - 2))
		&"skin":
			var body: Skinned = skinned(f, level)
			var hide: PackedStringArray = p.common.hide
			return 2 * body.sides * (int(body.rows.size() / float(SKIN_ROW)) - 1) + body.sides * (int(not hide.has("bottom")) + int(not hide.has("top")))
		&"shell":
			var net: Net = shelled(p, level)
			var hide: PackedStringArray = p.common.hide
			var up: int = net.rows - 1
			var over: int = net.wide - 1
			var seen: int = 0
			for r: int in up:
				for c: int in over:
					var k: int = r * net.wide + c
					if same_point(net.at, k, k + net.wide + 1): # where corners meet in one point there is nothing to see
						continue
					seen += int(not (same_point(net.at, k, k + 1) or same_point(net.at, k + 1, k + net.wide + 1)))
					seen += int(not (same_point(net.at, k, k + net.wide) or same_point(net.at, k + net.wide, k + net.wide + 1)))
			var out: int = seen * (int(not hide.has("front")) + int(not hide.has("back")))
			if not net.along:
				out += 2 * over * (int(not hide.has("bottom")) + int(not hide.has("top")))
			if not net.around:
				out += 2 * up * (int(not hide.has("left")) + int(not hide.has("right")))
			return out
		&"sheet":
			return ([12, 4, 2] if p.common.flat else [192, 16, 2])[level]
	return 2


## The numbers of a row of a skin: its middle, the way across, the way to the front and the way on, half its width, how far it stands out
## in front and behind, how deep its folds go, and how far along it lies.
const SKIN_ROW: int = 17


class Skinned extends RefCounted:
	var sides: int = 0
	var rows: PackedFloat64Array = PackedFloat64Array()


static func skin_folds(f: Form) -> int:
	return maxi(0, int(_rounded(f.folds)))


## A smooth closed body through rings: recipe.py `skinned`.
static func skinned(f: Form, level: int = 0) -> Skinned:
	var out: Skinned = Skinned.new()
	var m: int = f.path.size()
	if m < 2 or f.points.size() != m:
		return out
	var steps: int = clampi(int(_rounded(f.steps)), 1, 8)
	var v: Array[PackedFloat64Array] = []
	var wide: float = -INF
	for i: int in m:
		var o: PackedFloat64Array = f.points[i].duplicate()
		var _error: int = o.resize(4)
		var q: PackedFloat64Array = f.path[i]
		v.append(PackedFloat64Array([q[0], q[1], q[2], o[0], o[1], o[2] if o[2] > 0.0 else o[1], o[3]]))
		wide = maxf(wide, maxf(v[i][3], maxf(v[i][4], v[i][5])))
	var h: PackedFloat64Array = PackedFloat64Array()
	for i: int in m - 1:
		var sum: float = 0.0
		for k: int in 6:
			sum += (v[i + 1][k] - v[i][k]) * (v[i + 1][k] - v[i][k])
		var _full: bool = h.append(maxf(1e-6, sqrt(sqrt(sum))))
	var slope: Array[PackedFloat64Array] = []
	for i: int in m:
		var s: PackedFloat64Array = PackedFloat64Array()
		var j: int = 0 if i == 0 else m - 2
		for k: int in 7:
			var x: float = (v[j + 1][k] - v[j][k]) / h[j]
			if i > 0 and i < m - 1:
				x = ((v[i][k] - v[i - 1][k]) / h[i - 1] * h[i] + (v[i + 1][k] - v[i][k]) / h[i] * h[i - 1]) / (h[i - 1] + h[i])
			var _full: bool = s.append(x)
		slope.append(s)
	var way: PackedFloat64Array = PackedFloat64Array([0.0, 1.0, 0.0])
	for i: int in m - 1:
		var d: PackedFloat64Array = PackedFloat64Array([v[i + 1][0] - v[i][0], v[i + 1][1] - v[i][1], v[i + 1][2] - v[i][2]])
		if _over(d, 1e-9):
			way = d
			break
	var front: PackedFloat64Array = PackedFloat64Array()
	var last: PackedFloat64Array = PackedFloat64Array()
	var run: float = 0.0
	var at: int = 0
	var stride: int = 1 if level == 0 else (steps + 1) >> 1 if level == 1 else steps
	for i: int in m - 1:
		for j: int in steps + (1 if i == m - 2 else 0):
			var u: float = j / float(steps)
			var a: float = 2.0 * u * u * u - 3.0 * u * u + 1.0
			var b: float = (u * u * u - 2.0 * u * u + u) * h[i]
			var c: float = 3.0 * u * u - 2.0 * u * u * u
			var e: float = (u * u * u - u * u) * h[i]
			var q: PackedFloat64Array = PackedFloat64Array()
			for k: int in 7:
				var _full: bool = q.append(a * v[i][k] + b * slope[i][k] + c * v[i + 1][k] + e * slope[i + 1][k])
			a = 6.0 * u * u - 6.0 * u
			b = (3.0 * u * u - 4.0 * u + 1.0) * h[i]
			e = (3.0 * u * u - 2.0 * u) * h[i]
			var d: PackedFloat64Array = PackedFloat64Array()
			for k: int in 3:
				var _full: bool = d.append(a * v[i][k] + b * slope[i][k] - a * v[i + 1][k] + e * slope[i + 1][k])
			if _over(d, 1e-9):
				way = d
			if front.is_empty():
				front = PackedFloat64Array([0.0, 1.0, 0.0]) if absf(way[2]) > 0.9 else PackedFloat64Array([0.0, 0.0, 1.0])
			var on: float = _dot(front, way)
			var lies: PackedFloat64Array = PackedFloat64Array([front[0] - way[0] * on, front[1] - way[1] * on, front[2] - way[2] * on])
			if _over(lies, 1e-6):
				front = lies
			if not last.is_empty():
				run += sqrt((q[0] - last[0]) * (q[0] - last[0]) + (q[1] - last[1]) * (q[1] - last[1]) + (q[2] - last[2]) * (q[2] - last[2]))
			last = q
			if at % steps % stride == 0:
				out.rows.append_array([q[0], q[1], q[2], way[1] * front[2] - way[2] * front[1], way[2] * front[0] - way[0] * front[2], way[0] * front[1] - way[1] * front[0],
					front[0], front[1], front[2], way[0], way[1], way[2], maxf(0.0004, q[3]), maxf(0.0004, q[4]), maxf(0.0004, q[5]), clampf(q[6], 0.0, 0.95), run])
			at += 1
	var twist: float = deg_to_rad(f.twist)
	if twist != 0.0 and run > 0.0:
		for row: int in range(0, out.rows.size(), SKIN_ROW):
			var c: float = cos(twist * out.rows[row + 16] / run)
			var e: float = sin(twist * out.rows[row + 16] / run)
			for k: int in range(row + 3, row + 6):
				var a: float = out.rows[k]
				out.rows[k] = a * c + out.rows[k + 3] * e
				out.rows[k + 3] = out.rows[k + 3] * c - a * e
	var n: int = clampi(int(_rounded(f.around)), 4, 64) if not is_nan(f.around) else clampi(ceili(70.0 * sqrt(maxf(wide, 0.0)) - 1e-9), 8, 32)
	var folds: int = skin_folds(f)
	if level == 2:
		n = maxi(4, n >> 2)
	elif folds > 0:
		var each: int = folds * (4 if level == 0 else 2)
		n = each * maxi(1, ceili((float(n) if level == 0 else n / 2.0) / each - 1e-9))
	elif level == 1:
		n = maxi(6, n >> 1)
	out.sides = n
	return out


## Whether three numbers are longer than `least`; if so they are made one long.
static func _over(d: PackedFloat64Array, least: float) -> bool:
	var l: float = sqrt(_dot(d, d))
	if l <= least:
		return false
	for k: int in 3:
		d[k] /= l
	return true


## The point of a skin's row at `turn` (radians): 0 across, a quarter in front.
static func on_skin(f: Form, rows: PackedFloat64Array, row: int, turn: float, folds: int) -> PackedFloat64Array:
	var c: float = cos(turn)
	var s: float = sin(turn)
	if absf(c) < 1e-9:
		c = 0.0
	if absf(s) < 1e-9:
		s = 0.0
	var deep: float = 1.0 - rows[row + 15] * (0.5 - 0.5 * cos(folds * turn)) if folds > 0 else 1.0
	var square: float = clampf(f.square, 0.0, 1.0)
	if square > 0.0:
		var e: float = 1.0 - 0.75 * square
		c = signf(c) * pow(absf(c), e)
		s = signf(s) * pow(absf(s), e)
	var x: float = rows[row + 12] * c * deep
	var z: float = (rows[row + 13] if s >= 0.0 else rows[row + 14]) * s * deep + f.cup * rows[row + 12] * c * c
	return PackedFloat64Array([rows[row] + rows[row + 3] * x + rows[row + 6] * z, rows[row + 1] + rows[row + 4] * x + rows[row + 7] * z, rows[row + 2] + rows[row + 5] * x + rows[row + 8] * z])


## A smooth surface through a net of points, row after row, three numbers a point: where it is, where it looks, the way across, the way up.
class Net extends RefCounted:
	var rows: int = 0
	var wide: int = 0
	var around: bool = true # each row ends where it began
	var along: bool = true # the last row lies on the first
	var at: PackedFloat64Array = PackedFloat64Array()
	var normal: PackedFloat64Array = PackedFloat64Array()
	var over: PackedFloat64Array = PackedFloat64Array()
	var up: PackedFloat64Array = PackedFloat64Array()
	var laid: PackedFloat64Array = PackedFloat64Array() # u, v and nought in its picture, where the recipe says them; empty where they are measured


## recipe.py `eased_line`: a smooth line through the `m` points of `line` that begin at `from` and lie `step` apart. `by`: the line whose
## lengths it goes by, where `line` holds something else that goes along it.
static func _eased_line(line: PackedFloat64Array, from: int, step: int, m: int, steps: int, closed: bool, out: PackedFloat64Array, by: PackedFloat64Array) -> void:
	var h: PackedFloat64Array = PackedFloat64Array()
	var way: PackedFloat64Array = PackedFloat64Array()
	var slope: PackedFloat64Array = PackedFloat64Array()
	var _error: int = slope.resize(m * 3)
	for i: int in m - 1:
		var a: int = (from + step * i) * 3
		var b: int = a + step * 3
		var x: float = by[b] - by[a]
		var y: float = by[b + 1] - by[a + 1]
		var z: float = by[b + 2] - by[a + 2]
		var l: float = maxf(1e-6, sqrt(sqrt(x * x + y * y + z * z)))
		var _full: bool = h.append(l)
		way.append_array([(line[b] - line[a]) / l, (line[b + 1] - line[a + 1]) / l, (line[b + 2] - line[a + 2]) / l])
	for i: int in m:
		var j: int = i - 1 if i > 0 else m - 2
		var l: int = i if i < m - 1 else 0
		if (i > 0 and i < m - 1) or closed:
			for k: int in 3:
				slope[i * 3 + k] = (way[j * 3 + k] * h[l] + way[l * 3 + k] * h[j]) / (h[j] + h[l])
	if not closed:
		var last: int = (m - 1) * 3
		for k: int in 3:
			slope[k] = 2.0 * way[k] - slope[3 + k] if m > 2 else way[k]
			slope[last + k] = 2.0 * way[last - 3 + k] - slope[last - 3 + k] if m > 2 else way[k]
	for i: int in m - 1:
		var p: int = (from + step * i) * 3
		for j: int in steps:
			var u: float = j / float(steps)
			var a: float = 2.0 * u * u * u - 3.0 * u * u + 1.0
			var b: float = (u * u * u - 2.0 * u * u + u) * h[i]
			var c: float = 3.0 * u * u - 2.0 * u * u * u
			var e: float = (u * u * u - u * u) * h[i]
			for k: int in 3:
				var _full: bool = out.append(a * line[p + k] + b * slope[i * 3 + k] + c * line[p + step * 3 + k] + e * slope[i * 3 + 3 + k])
	var end: int = (from + step * (m - 1)) * 3
	out.append_array([line[end], line[end + 1], line[end + 2]])


## Whether two points of a net are one.
static func same_point(at: PackedFloat64Array, a: int, b: int) -> bool:
	return at[a * 3] == at[b * 3] and at[a * 3 + 1] == at[b * 3 + 1] and at[a * 3 + 2] == at[b * 3 + 2]


static func shelled(p: Part, level: int = 0) -> Net:
	var out: Net = Net.new()
	var f: Form = p.form
	var n: int = int(_rounded(f.across))
	if n < 2 or f.path.size() < 2 * n or f.path.size() % n != 0 or (not f.points.is_empty() and f.points.size() != f.path.size()):
		return out
	var m: int = int(f.path.size() / float(n))
	var steps: int = 1 if p.common.flat else clampi(int(_rounded(f.steps)), 1, 8)
	var net: PackedFloat64Array = PackedFloat64Array()
	for q: PackedFloat64Array in f.path:
		net.append_array(q)
	for r: int in m:
		out.around = out.around and _same(net, r * n, r * n + n - 1)
	for c: int in n:
		out.along = out.along and _same(net, c, (m - 1) * n + c)
	var wide: int = (n - 1) * steps + 1
	var high: int = (m - 1) * steps + 1
	var rows: PackedFloat64Array = PackedFloat64Array()
	var columns: PackedFloat64Array = PackedFloat64Array()
	for r: int in m:
		_eased_line(net, r * n, 1, n, steps, out.around, rows, net)
	for c: int in wide:
		_eased_line(rows, c, wide, m, steps, out.along, columns, rows)
	var places: PackedFloat64Array = PackedFloat64Array() # its place in the picture bends as the net does
	var lines: PackedFloat64Array = PackedFloat64Array()
	var all: PackedFloat64Array = PackedFloat64Array()
	for q: PackedFloat64Array in f.points:
		places.append_array([q[0], q[1], 0.0])
	if not places.is_empty():
		for r: int in m:
			_eased_line(places, r * n, 1, n, steps, out.around, lines, net)
		for c: int in wide:
			_eased_line(lines, c, wide, m, steps, out.along, all, rows)
	var stride: int = 1 if level == 0 else (steps + 1) >> 1 if level == 1 else steps
	for r: int in high:
		if r % steps % stride != 0:
			continue
		out.rows += 1
		for c: int in wide:
			if c % steps % stride == 0:
				var k: int = (c * high + r) * 3
				out.at.append_array([columns[k], columns[k + 1], columns[k + 2]])
				if not all.is_empty():
					out.laid.append_array([all[k], all[k + 1], 0.0])
	out.wide = int(out.at.size() / 3.0 / out.rows)
	var R: int = out.rows
	var C: int = out.wide
	var whole: PackedFloat64Array = _crossed(_apart(out.at, R * C - 1, 0), _apart(out.at, (R - 1) * C, C - 1))
	for r: int in R:
		for c: int in C:
			var t: PackedFloat64Array = _way(out.at, r * C, 1, c, C, out.around)
			var s: PackedFloat64Array = _way(out.at, c, C, r, R, out.along)
			if _dot(t, t) < 1e-18: # a row drawn together in one point: as the next one goes
				t = _way(out.at, (r + 1 if r < R - 1 else r - 1) * C, 1, c, C, out.around)
			if _dot(s, s) < 1e-18:
				s = _way(out.at, c + 1 if c < C - 1 else c - 1, C, r, R, out.along)
			var v: PackedFloat64Array = _crossed(t, s)
			if _dot(v, v) < 1e-28:
				v = whole.duplicate() if _dot(whole, whole) > 1e-28 else PackedFloat64Array([0.0, 0.0, 1.0])
			var _long: bool = _over(v, 0.0)
			out.normal.append_array(v)
			out.over.append_array(t)
			out.up.append_array(s)
	for rim: Array[int] in [[0, 1, C] as Array[int], [(R - 1) * C, 1, C] as Array[int], [0, C, R] as Array[int], [C - 1, C, R] as Array[int]] as Array[Array]: # a rim drawn together in one point looks one way
		var one: bool = true
		var v: PackedFloat64Array = PackedFloat64Array([0.0, 0.0, 0.0])
		for j: int in rim[2]:
			var k: int = rim[0] + rim[1] * j
			var d: PackedFloat64Array = _apart(out.at, k, rim[0])
			one = one and _dot(d, d) < 1e-18
			for i: int in 3:
				v[i] += out.normal[k * 3 + i]
		if one and _over(v, 1e-9):
			for j: int in rim[2]:
				for i: int in 3:
					out.normal[(rim[0] + rim[1] * j) * 3 + i] = v[i]
	return out


static func _same(list: PackedFloat64Array, a: int, b: int) -> bool:
	return absf(list[a * 3] - list[b * 3]) < 1e-6 and absf(list[a * 3 + 1] - list[b * 3 + 1]) < 1e-6 and absf(list[a * 3 + 2] - list[b * 3 + 2]) < 1e-6


static func _apart(list: PackedFloat64Array, a: int, b: int) -> PackedFloat64Array:
	return PackedFloat64Array([list[a * 3] - list[b * 3], list[a * 3 + 1] - list[b * 3 + 1], list[a * 3 + 2] - list[b * 3 + 2]])


static func _crossed(a: PackedFloat64Array, b: PackedFloat64Array) -> PackedFloat64Array:
	return PackedFloat64Array([a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]])


## Which way a line of points goes at its point `k`: at its ends as an arc would go on.
static func _way(list: PackedFloat64Array, from: int, step: int, k: int, many: int, closed: bool) -> PackedFloat64Array:
	if k > 0 and k < many - 1:
		return _apart(list, from + step * (k + 1), from + step * (k - 1))
	if closed:
		return _apart(list, from + step, from + step * (many - 2))
	var a: int = from + step * (0 if k == 0 else many - 1)
	var b: int = from + step * (1 if k == 0 else many - 2)
	var d: PackedFloat64Array = _apart(list, b, a)
	if many > 2:
		var c: int = from + step * (2 if k == 0 else many - 3)
		for i: int in 3:
			d[i] = 4.0 * list[b * 3 + i] - 3.0 * list[a * 3 + i] - list[c * 3 + i]
	if k > 0:
		for i: int in 3:
			d[i] = -d[i]
	return d


static func _count(line: PackedFloat64Array) -> int:
	return int(line.size() / 6.0)


static func ball_sides(r: float, level: int) -> int:
	return maxi(12, mini(28, floori(sides(r) * 0.36) * 2)) if level == 0 else 10 if level == 1 else 6


static func lathe_sides(points: PackedFloat64Array, sweep: float, level: int) -> int:
	var wide: float = -INF
	for k: int in range(0, points.size(), 6):
		wide = maxf(wide, points[k])
	return maxi(2, ceili(sides(wide, level) * sweep / 360.0 - 1e-9))


static func tube_sides(p: Part, level: int = 0) -> int:
	if not p.form.points.is_empty(): # a moulding: its own outline drawn along the path
		return _count(flat(p.form.points, level))
	if p.common.section != &"round":
		return 8 if level == 0 else 4
	var n: int = maxi(6, mini(16, ceili(90.0 * sqrt(0.0 if is_nan(p.form.radius) else p.form.radius))))
	return n if level == 0 else maxi(4, n >> 1) if level == 1 else 3


# ---------------------------------------------------------------- reading the file

static func _rounded(x: float) -> float:
	return floorf(x + 0.5)


static func _word(d: Dictionary, key: String) -> StringName:
	return StringName(str(d.get(key, "")))


static func _yes(d: Dictionary, key: String) -> bool:
	return true if d.get(key, false) else false


static func _list(d: Dictionary, key: String) -> Array:
	return d.get(key, [])


static func _table(d: Dictionary, key: String) -> Dictionary:
	return d.get(key, {})


## Three numbers or formulas, noughts where the file says nothing.
static func _row(d: Dictionary, key: String) -> Array:
	return d.get(key, [0.0, 0.0, 0.0])
