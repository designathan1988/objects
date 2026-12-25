class_name ObjectFormula
extends RefCounted
## One formula of a recipe, read once.
##
## GDScript is slow at sums, so a formula becomes the source of Godot's own [Expression], which works them out natively. Nothing of a
## recipe gets there unread: only numbers, the recipe's names (with "v_" before them) and the functions listed here.
## recipe.py is the reference: angles are degrees, a comparison gives 1 or 0, both sides of a "? :" are always worked out.

const TOKEN: String = "\\G\\s*(?:([0-9]+\\.?[0-9]*(?:[eE][-+]?[0-9]+)?|\\.[0-9]+)|([A-Za-z_][A-Za-z_0-9]*)|(<=|>=|==|!=|&&|\\|\\||[-+*/%()<>!?:,]))"
## How tightly each sign holds, from the loosest.
const HOLDS: Dictionary[String, int] = {
	"||": 0, "&&": 1, "==": 2, "!=": 2, "<": 3, ">": 3, "<=": 3, ">=": 3, "+": 4, "-": 4, "*": 5, "/": 5, "%": 5,
}
const TIGHTEST: int = 5
## How many values each function takes; -1 is two or more.
const TAKES: Dictionary[String, int] = {
	"min": -1, "max": -1, "abs": 1, "floor": 1, "ceil": 1, "round": 1, "clamp": 3, "lerp": 3, "step": 2, "sqrt": 1, "pow": 2,
	"sin": 1, "cos": 1, "tan": 1, "atan2": 2, "rand": 1,
}

## As the recipe says it.
var text: String
## The same for [Expression]; it gives a float.
var code: String = "0.0"
## The names it uses.
var names: Array[String] = []
## Why it cannot be read, or nothing.
var fault: String = ""

var _tokens: Array[String] = []
var _place: int = 0


## A piece of a formula on its way to [Expression]: `truth` where it gives yes or no, `fixed` where it is a number that is not nought.
class Said extends RefCounted:
	var code: String
	var truth: bool
	var fixed: bool

	func _init(source: String, is_truth: bool = false, is_fixed: bool = false) -> void:
		code = source
		truth = is_truth
		fixed = is_fixed

	func number() -> String:
		return "float(%s)" % code if truth else code

	func yes() -> String:
		return code if truth else "(%s != 0.0)" % code


## What an object's chance and its mistakes are kept in. [Expression] calls `rand` and `share` by name.
class Chance extends RefCounted:
	var number: int
	var fault: String = ""

	func _init(object_seed: int = 0) -> void:
		number = object_seed

	func rand(k: float) -> float:
		var h: int = (number * 73856093 ^ int(k) * 19349663) & 0xFFFFFFFF # `hashed`, without the call: this one is asked for every book
		h ^= h >> 16
		h = h * 0x7FEB352D & 0xFFFFFFFF
		h ^= h >> 15
		h = h * 0x846CA68B & 0xFFFFFFFF
		h ^= h >> 16
		return h / 4294967296.0

	func share(a: float, b: float) -> float:
		if b == 0.0:
			fail("divides by nought")
			return 0.0
		return a / b

	func fail(why: String) -> void:
		if fault.is_empty():
			fault = why


## Several formulas worked out in one go. `known` gives the names in the order the numbers come in.
class Sums extends RefCounted:
	var fault: String = ""
	var _said: String
	var _count: int
	var _onwards: Array[int] = []
	var _expression: Expression = Expression.new()

	func _init(formulas: Array[ObjectFormula], known: Array[String]) -> void:
		var codes: Array[String] = []
		var said: Array[String] = []
		for f: ObjectFormula in formulas:
			codes.append(f.code)
			said.append(f.text)
			if fault.is_empty():
				fault = f.fault
			for n: String in f.names:
				if fault.is_empty() and not known.has(n):
					fault = "'%s': nothing is called '%s'" % [f.text, n]
		_said = ", ".join(said)
		_count = formulas.size()
		_onwards.assign(range(_count))
		var inputs: Array[String] = []
		for n: String in known:
			inputs.append("v_" + n)
		if fault.is_empty() and _expression.parse("[%s]" % ", ".join(codes), inputs) != OK:
			fault = "'%s': %s" % [_said, _expression.get_error_text()]

	## Their numbers, or an empty list and `chance.fault`.
	func work(numbers: Array[float], chance: Chance) -> PackedFloat64Array:
		var out: PackedFloat64Array = PackedFloat64Array()
		var _error: int = out.resize(_count)
		if work_into(numbers, chance, out, _onwards):
			return out
		return PackedFloat64Array()

	## Puts each number in its place of `row`; false and `chance.fault` where one cannot be worked out.
	func work_into(numbers: Array[float], chance: Chance, row: PackedFloat64Array, places: Array[int]) -> bool:
		if not fault.is_empty():
			chance.fail(fault)
			return false
		var got: Array = _expression.execute(numbers, chance, false)
		var sum: float = 0.0 # one that is no number spoils the sum
		var k: int = 0
		for x: float in got:
			row[places[k]] = x
			sum += x
			k += 1
		if is_finite(sum) and k == _count and chance.fault.is_empty():
			return true
		if not chance.fault.contains("'"):
			chance.fault = "'%s': %s" % [_said, "no number" if chance.fault.is_empty() else chance.fault]
		return false


## 0 <= x < 1, the same in every language: 32-bit whole numbers alone.
static func hashed(object_seed: int, k: int) -> float:
	var h: int = (object_seed * 73856093 ^ k * 19349663) & 0xFFFFFFFF
	h ^= h >> 16
	h = h * 0x7FEB352D & 0xFFFFFFFF
	h ^= h >> 15
	h = h * 0x846CA68B & 0xFFFFFFFF
	h ^= h >> 16
	return h / 4294967296.0


## Reads a formula, or takes a number as it is.
static func read(said: Variant) -> ObjectFormula:
	var f: ObjectFormula = ObjectFormula.new()
	if said is float or said is int:
		var x: float = said
		f.text = str(x)
		f.code = var_to_str(x)
		return f
	if not said is String:
		f.text = str(said)
		f.fault = "not a formula: %s" % f.text
		return f
	f.text = said
	f._parse()
	return f


func _parse() -> void:
	var pattern: RegEx = RegEx.create_from_string(TOKEN)
	var end: int = text.strip_edges(false, true).length()
	var at: int = 0
	while at < end:
		var m: RegExMatch = pattern.search(text, at)
		if m == null:
			fault = "cannot read '%s' at '%s'" % [text, text.substr(at)]
			return
		_tokens.append(m.get_string(1) + m.get_string(2) + m.get_string(3))
		at = m.get_end()
	_tokens.append("")
	var all: Said = _choice()
	_need("")
	code = all.number()
	_tokens.clear()


func _peek() -> String:
	return _tokens[_place]


func _take() -> String:
	var t: String = _tokens[_place]
	_place = mini(_place + 1, _tokens.size() - 1)
	return t


func _need(wanted: String) -> void:
	var t: String = _take()
	if t != wanted and fault.is_empty():
		fault = "'%s': wanted '%s', found '%s'" % [text, wanted, t]


func _choice() -> Said:
	var test: Said = _level(0)
	if _peek() != "?":
		return test
	var _mark: String = _take()
	var yes: Said = _choice()
	_need(":")
	var no: Said = _choice()
	return Said.new("[%s, %s][int(%s)]" % [no.number(), yes.number(), test.yes()])


func _level(k: int) -> Said:
	if k > TIGHTEST:
		return _one()
	var left: Said = _level(k + 1)
	while HOLDS.get(_peek(), -1) == k:
		left = _joined(_take(), left, _level(k + 1))
	return left


func _joined(mark: String, a: Said, b: Said) -> Said:
	match mark:
		"||":
			return Said.new("(%s or %s)" % [a.yes(), b.yes()], true)
		"&&":
			return Said.new("(%s and %s)" % [a.yes(), b.yes()], true)
		"/":
			return Said.new(("(%s / %s)" if b.fixed else "share(%s, %s)") % [a.number(), b.number()])
		"%":
			var parts: String = "(%s / %s)" if b.fixed else "share(%s, %s)"
			return Said.new("(%s - %s * floorf(%s))" % [a.number(), b.number(), parts % [a.number(), b.number()]])
		"+", "-", "*":
			return Said.new("(%s %s %s)" % [a.number(), mark, b.number()])
	return Said.new("(%s %s %s)" % [a.number(), mark, b.number()], true)


func _one() -> Said:
	var t: String = _take()
	match t:
		"-":
			return Said.new("(-%s)" % _one().number())
		"!":
			return Said.new("(not %s)" % _one().yes(), true)
		"(":
			var inside: Said = _choice()
			_need(")")
			return inside
	if not t.is_empty() and (t[0] == "." or t[0].is_valid_int()):
		var x: float = t.to_float()
		return Said.new(var_to_str(x), false, x != 0.0)
	if _peek() == "(":
		return _call(t)
	if t == "pi":
		return Said.new("PI", false, true)
	if not t.is_valid_ascii_identifier():
		if fault.is_empty():
			fault = "'%s': a value is missing" % text
		return Said.new("0.0")
	if not names.has(t):
		names.append(t)
	return Said.new("v_" + t)


func _call(function: String) -> Said:
	_need("(")
	var given: Array[String] = []
	if _peek() != ")":
		given.append(_choice().number())
		while _peek() == ",":
			_need(",")
			given.append(_choice().number())
	_need(")")
	var wanted: int = TAKES.get(function, 0)
	if (given.size() < 2 if wanted < 0 else given.size() != wanted) or wanted == 0:
		if fault.is_empty():
			fault = ("'%s': no function %s" if wanted == 0 else "'%s': %s takes other values") % [text, function]
		return Said.new("0.0")
	match function:
		"min", "max":
			var out: String = given[0]
			for k: int in range(1, given.size()):
				out = "%sf(%s, %s)" % [function, out, given[k]]
			return Said.new(out)
		"abs", "floor", "ceil":
			return Said.new("%sf(%s)" % [function, given[0]])
		"round":
			return Said.new("floorf(%s + 0.5)" % given[0]) # a half goes up, below nought too
		"clamp":
			return Said.new("maxf(%s, minf(%s, %s))" % [given[1], given[2], given[0]]) # not clampf: the low limit wins where they cross
		"lerp":
			return Said.new("lerpf(%s, %s, %s)" % [given[0], given[1], given[2]])
		"step":
			return Said.new("(%s >= %s)" % [given[1], given[0]], true)
		"sqrt":
			return Said.new("sqrt(maxf(%s, 0.0))" % given[0])
		"pow":
			return Said.new("pow(maxf(%s, 0.0), %s)" % [given[0], given[1]])
		"atan2":
			return Said.new("rad_to_deg(atan2(%s, %s))" % [given[0], given[1]])
		"rand":
			return Said.new("rand(%s)" % given[0])
	return Said.new("%s(deg_to_rad(%s))" % [function, given[0]]) # sin, cos, tan
