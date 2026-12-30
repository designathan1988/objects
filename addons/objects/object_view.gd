class_name ObjectView
extends Node3D
## One object in a scene.
##
## [codeblock]
## var library: ObjectLibrary = ObjectLibrary.new()
## var window: ObjectView = ObjectView.new()
## add_child(window)
## window.set_wall(0.2)
## window.setup(library, &"casement", {&"w": 1.8, &"bars": 2}, 7)
## window.open(&"leaf", 0.5)
## [/codeblock]

const _LAMP_REACH: float = 14.0 # and further for what hangs high
const _HIGH: float = 4.0 # above this a lamp lights a street: the eye opens at night, and it counts for more
const SOFT: float = 3.0 # seconds until what runs in a loop is at its full speed

## The meshes, the points of use, the opening it cuts and the facts, all shared and only to be read; null before `setup` and after `release`.
var model: ObjectLibrary.Model = null
var recipe: ObjectRecipe = null
var library: ObjectLibrary = null
var values: Dictionary[StringName, Variant] = {}
var object_seed: int = 0
var level: int = 0
var path: PackedVector2Array = PackedVector2Array()
var is_lit: bool = false
## How far the weather reaches it: 1 in the open, 0 under a roof; below nought it is as such a thing usually stands.
var exposure: float = -1.0
## Metres from the ground to its foot; below nought it is as such a thing usually stands.
var height: float = -1.0

var _wall: float = 0.0
var _bites: Array[ObjectRun.Bite] = []
var _shares: Dictionary[StringName, float] = {}
var _shown: Array[MeshInstance3D] = []
var _lamps: Array[Light3D] = []
var _ways: Dictionary[ObjectRecipe.Moving, _Way] = {}
var _hung: Array[Transform3D] = [] # where each lamp is while nothing has moved
var _meshers: Array[ObjectMesher] = []
var _running: Dictionary[StringName, Tween] = {}


## Shows the object `id` with these values; a value that is not given is the recipe's own. May be called again for another object.
func setup(with_library: ObjectLibrary, id: StringName, with_values: Dictionary[StringName, Variant], with_seed: int) -> void:
	if library != null and library != with_library:
		release()
	library = with_library
	var wanted: ObjectRecipe = library.recipe(id)
	if wanted == null:
		return
	if wanted != recipe:
		_meshers.clear()
		_shares.clear()
	recipe = wanted
	values = with_values.duplicate()
	object_seed = with_seed
	var _shown_now: bool = _refresh()


## Changes one value. Only the parts whose form it changes are drawn again. A value the recipe refuses is an error and changes nothing.
func change(param: StringName, value: Variant) -> void:
	var had: bool = values.has(param)
	var was: Variant = values.get(param)
	values[param] = value
	if not _refresh():
		if had:
			values[param] = was
		else:
			var _gone: bool = values.erase(param)


## The way of a run, such as a fence or a gutter: x and z in metres, in the object's own axes. A path that ends where it begins closes.
func set_path(way: PackedVector2Array) -> void:
	path = way
	var _shown_now: bool = _refresh()


## What is taken out of a run for openings: see [ObjectRun].
func set_bites(bites: Array[ObjectRun.Bite]) -> void:
	_bites = bites
	var _shown_now: bool = _refresh()


## The thickness of the wall an opening is in, in metres: it takes the place of the parameters that come "from the host". Nought gives
## them back their own value.
func set_wall(thickness: float) -> void:
	_wall = thickness
	var _shown_now: bool = _refresh()


## The values as the recipe takes them, with what the wall imposes.
func chosen() -> Dictionary[StringName, Variant]:
	var out: Dictionary[StringName, Variant] = values.duplicate()
	if _wall > 0.0 and recipe != null:
		for p: ObjectRecipe.Param in recipe.params:
			if str(p.data.get("from", "")) == "host":
				out[p.id] = _wall
	return out


## Every number the recipe knows by a name, its own sums included.
func numbers() -> Dictionary[StringName, float]:
	return recipe.named(chosen(), object_seed, recipe.pieces(path)[0].extra) if recipe != null else {} as Dictionary[StringName, float]


## Opens a door, a drawer or a window: `part` is the id of a moving thing, or "id:2" for the third of them alone; `share` from 0 to 1.
func open(part: StringName, share: float) -> void:
	_shares[part] = share
	_pose()


## Opens or closes as fast as the real thing. What runs round and round, as an escalator does, runs until it is told to go to nought.
func swing(part: StringName, share: float) -> void:
	if model == null:
		return
	var whose: String = String(part).get_slice(":", 0)
	var along: Array[StringName] = []
	for m: ObjectRecipe.Moving in model.details.moving:
		if String(m.with) == whose and String(m.id) != whose and not along.has(m.id):
			along.append(m.id)
	for m: ObjectRecipe.Moving in model.details.moving:
		if String(m.id) != whose:
			continue
		if not is_inside_tree(): # nobody is there to see it move
			open(part, share)
			for id: StringName in along:
				open(id, share)
		elif m.loop:
			_set_going(m, along, share > 0.0)
		else:
			var from: float = _shares.get(part, 0.0)
			_glide(part, from, share, maxf(m.seconds * absf(share - from), 0.01), 0.0)
		return


## A ride with everything that runs along with it is set going, or runs down and comes to rest: what opened first closes last.
func _set_going(lead: ObjectRecipe.Moving, along: Array[StringName], going: bool) -> void:
	var all: Array[ObjectRecipe.Moving] = [lead]
	for m: ObjectRecipe.Moving in model.details.moving:
		if along.has(m.id):
			along.erase(m.id)
			all.append(m)
	var least: float = 4.0
	for m: ObjectRecipe.Moving in all:
		if not m.loop:
			least = maxf(least, m.seconds)
	var long: float = 0.0
	for m: ObjectRecipe.Moving in all:
		if m.loop:
			var from: float = _shares.get(m.id, 0.0)
			long = maxf(long, 2.0 * m.seconds * (_rest_after(m, from, least * 0.5 / m.seconds) - from))
	long = maxf(least, minf(20.0 if lead.kind == &"track" else 12.0, long)) # seconds until all is still, so that nothing goes faster than it ran
	for m: ObjectRecipe.Moving in all:
		var from: float = _shares.get(m.id, 0.0)
		if not m.loop:
			_glide(m.id, from, 1.0 if going else 0.0, m.seconds, 0.0 if going else long - m.seconds)
			continue
		var tween: Tween = _fresh(m.id)
		if going:
			var at_speed: float = from + SOFT * 0.5 / m.seconds
			var _start: MethodTweener = tween.set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN).tween_method(func(x: float) -> void: open(m.id, fposmod(x, 1.0)), from, at_speed, SOFT)
			var _then: CallbackTweener = tween.tween_callback(_run_on.bind(m.id, at_speed, m.seconds))
		else:
			var _rest: MethodTweener = tween.set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT).tween_method(func(x: float) -> void: open(m.id, fposmod(x, 1.0)), from, _rest_after(m, from, least * 0.5 / m.seconds), long)
			var _done: CallbackTweener = tween.tween_callback(open.bind(m.id, 0.0))


## The next share at which a loop is at rest, at least `least` further on: a swing hangs down twice a round, what turns over many times is back
## at every whole turn.
static func _rest_after(m: ObjectRecipe.Moving, from: float, least: float) -> float:
	var turns: float = absf(m.open) / 360.0
	var step: float = 1.0
	if m.sway:
		step = 0.5
	elif m.kind == &"hinge" and turns >= 2.0 and is_equal_approx(turns, roundf(turns)):
		step = 1.0 / turns
	return ceilf((from + least) / step - 0.000001) * step


func _fresh(part: StringName) -> Tween:
	if _running.has(part):
		_running[part].kill()
	var tween: Tween = create_tween()
	_running[part] = tween
	return tween


func _glide(part: StringName, from: float, to: float, seconds: float, wait: float) -> void:
	var tween: Tween = _fresh(part)
	if wait > 0.0:
		var _wait: IntervalTweener = tween.tween_interval(wait)
	var _run: MethodTweener = tween.set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT).tween_method(func(x: float) -> void: open(part, x), from, to, seconds)


## What runs in a loop goes on at its full speed.
func _run_on(part: StringName, from: float, seconds: float) -> void:
	var tween: Tween = _fresh(part)
	var _run: MethodTweener = tween.set_loops().tween_method(func(x: float) -> void: open(part, fposmod(x, 1.0)), from, from + 1.0, seconds)


## The ids of what moves, each once; what only runs along with another is left out.
func moving_parts() -> Array[StringName]:
	var out: Array[StringName] = []
	if model != null:
		for m: ObjectRecipe.Moving in model.details.moving:
			if m.with.is_empty() and not out.has(m.id):
				out.append(m.id)
	return out


## Turns the object's lamps on or off, with what glows.
func light(on: bool) -> void:
	if is_lit == on:
		return
	is_lit = on
	_dress()


## 0 near, 1 medium, 2 far. ObjectLibrary.level_at gives the level for a distance.
func set_level(to: int) -> void:
	if level == to:
		return
	level = to
	var _shown_now: bool = _refresh()


## Gives the meshes back to the library and shows nothing. A view that is freed does so by itself.
func release() -> void:
	for t: Tween in _running.values():
		t.kill()
	_running.clear()
	for x: MeshInstance3D in _shown:
		x.queue_free()
	_shown.clear()
	for l: Light3D in _lamps:
		l.queue_free()
	_lamps.clear()
	_hung.clear()
	_meshers.clear()
	_let_go()


## The box round the object as it stands closed, in its own axes.
func box() -> AABB:
	return model.box if model != null else AABB()


func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE:
		_let_go()


func _let_go() -> void:
	if library != null:
		library.drop(model)
	model = null


## Takes the meshes for the values as they are now; false where there are none.
func _refresh() -> bool:
	if recipe == null or library == null:
		return false
	_ways.clear()
	var kept: Array[ObjectMesher] = _meshers
	if model == null: # most objects are built once: only one that is changed keeps its forms
		kept = []
	var got: ObjectLibrary.Model = library.take(recipe, chosen(), object_seed, path, level, model, kept, _bites)
	if got == null:
		return false
	model = got
	_dress()
	return true


## Puts the meshes in the scene, with their materials.
func _dress() -> void:
	if model == null:
		return
	while _shown.size() > model.bodies.size():
		var spare: MeshInstance3D = _shown.pop_back()
		spare.queue_free()
	while _shown.size() < model.bodies.size():
		var more: MeshInstance3D = MeshInstance3D.new()
		add_child(more, false, Node.INTERNAL_MODE_BACK)
		_shown.append(more)
	for k: int in model.bodies.size():
		var body: ObjectLibrary.Body = model.bodies[k]
		_shown[k].mesh = body.mesh
		_shown[k].transform = body.place
		_shown[k].visible = true
		_shown[k].set_instance_shader_parameter(&"aloft", height if height >= 0.0 else 40.0 if library.is_aloft(recipe.id) else 0.0)
		_shown[k].set_instance_shader_parameter(&"lot", float(posmod(object_seed, 8)))
		_shown[k].set_instance_shader_parameter(&"exposed", exposure if exposure >= 0.0 else 0.0 if library.is_sheltered(recipe.id) else 1.0)
		for s: int in body.materials.size(): # the mesh is shared, so a lamp that is on shines on this object alone
			_shown[k].set_surface_override_material(s, library.material(body.materials[s], body.doubles[s], true, body.pictures[s]) if is_lit and library.glows(body.materials[s]) else null)
	_pose()
	_shine()


# ---------------------------------------------------------------- what moves

## Puts every moving mesh where its share says.
func _pose() -> void:
	if model == null:
		return
	for k: int in model.bodies.size():
		var body: ObjectLibrary.Body = model.bodies[k]
		if body.moves.is_empty():
			continue
		for m: ObjectRecipe.Moving in body.moving:
			if m.id == body.moves and m.index == body.which:
				var now: Transform3D = _moved(m, body.moving)
				_shown[k].visible = not is_zero_approx(now.basis.determinant())
				if _shown[k].visible:
					_shown[k].transform = body.place * now
				break
	_ride()


## Lamps go with what they ride on.
func _ride() -> void:
	for k: int in _lamps.size():
		var l: ObjectRecipe.Lamp = model.details.lights[k]
		for m: ObjectRecipe.Moving in model.details.moving:
			if m.id == l.moves and m.index == l.which:
				var now: Transform3D = _moved(m, model.details.moving)
				_lamps[k].visible = not is_zero_approx(now.basis.determinant())
				if _lamps[k].visible:
					_lamps[k].transform = now * _hung[k]
				break


func _share(m: ObjectRecipe.Moving) -> float:
	var whose: StringName = m.id
	if not m.loop and not m.with.is_empty(): # a ram that goes with the boom it lifts takes the boom's share
		for x: ObjectRecipe.Moving in model.details.moving:
			if x.id == m.with and not x.loop:
				whose = x.id
				break
	var share: float = _shares.get(StringName("%s:%d" % [whose, m.index]), _shares.get(whose, 0.0))
	return sin(TAU * share) if m.sway else share


## Where a moving thing is now; of no size where it is rolled up. What rides on another one goes with it.
func _moved(m: ObjectRecipe.Moving, all: Array[ObjectRecipe.Moving]) -> Transform3D:
	var share: float = _share(m)
	var axis: Vector3 = _vector(m.axis).normalized()
	var at: Vector3 = _vector(m.at)
	var out: Transform3D = Transform3D.IDENTITY
	match m.kind:
		&"slide":
			out.origin = axis * (m.open * share)
		&"track":
			var way: _Way = _route(m)
			var s: float = (way.fallen(share, m) if m.apart else m.start + way.fallen(share, m)) if m.fall else m.start + m.open * share
			if m.level: # carried along, always upright: the steps of an escalator
				out.origin = way.point(s) - way.point(m.start)
			else: # both ends of a panel stay on the rail
				var was: Vector3 = way.point(m.start - m.span / 2.0)
				var from: Vector3 = way.point(m.start + m.span / 2.0) - was
				var a: Vector3 = way.point(s - m.span / 2.0)
				var to: Vector3 = way.point(s + m.span / 2.0) - a
				if to.length() <= m.span * 0.25: # on the drum
					return Transform3D(Basis.from_scale(Vector3.ZERO), a)
				var q: Quaternion = way.turns[way.stretch(s)] * way.turns[way.stretch(m.start)].inverse()
				out.basis = Basis(Quaternion((q * from).normalized(), to.normalized()) * q)
				out.origin = a - out.basis * was
		&"fold": # panels that close like a concertina, hung from the first one's edge
			var t: float = deg_to_rad(m.open * share)
			var odd: bool = m.index % 2 == 1
			out.basis = Basis(axis, t if odd else -t)
			var edge: Vector3 = Vector3(at.x - m.index * m.width + m.index * m.width * cos(t), at.y, at.z + (m.width * sin(t) if odd else 0.0))
			out.origin = edge - out.basis * at
		_: # hinge
			out.basis = Basis(axis, deg_to_rad(m.open * share))
			out.origin = at - out.basis * at
	if not m.on.is_empty():
		var under: Array[ObjectRecipe.Moving] = []
		for x: ObjectRecipe.Moving in all:
			if x.id == m.on:
				under.append(x)
		if not under.is_empty():
			return _moved(under[floori(m.index * under.size() / float(m.of))], all) * out
	return out


## A path as a thing that moves along it needs it: how far each corner is, how the thing is turned on each stretch (turned from one to the next
## as little as can be, so that a train goes over in a loop and comes home the right way up), and when it is where, if it falls.
class _Way extends RefCounted:
	const STEPS: int = 240
	var at: PackedVector3Array
	var far: PackedFloat64Array = [0.0]
	var headings: PackedVector3Array
	var turns: Array[Quaternion] = []
	var is_round: bool
	var _times: PackedFloat64Array
	var _top: float = 0.0 # how far the highest point is
	var _top_time: float = 0.0

	func _init(path: Array[PackedFloat64Array]) -> void:
		var q: Quaternion = Quaternion.IDENTITY
		for p: PackedFloat64Array in path:
			var _more: bool = at.append(Vector3(p[0], p[1], p[2]))
		for k: int in range(1, at.size()):
			var d: Vector3 = at[k] - at[k - 1]
			var _more: bool = far.append(far[k - 1] + d.length())
			if d.length() < 1e-6:
				d = headings[-1] if k > 1 else Vector3.RIGHT
			else:
				d = d.normalized()
				if k > 1:
					q = Quaternion(headings[-1], d) * q
			_more = headings.append(d)
			turns.append(q)
		is_round = at[0].distance_to(at[-1]) < 1e-4

	func stretch(distance: float) -> int:
		var s: float = _about(distance)
		var k: int = 0
		while k < headings.size() - 1 and s > far[k + 1]:
			k += 1
		return k

	## Past an open end it stays there, before it the first straight goes on, a ring goes round.
	func point(distance: float) -> Vector3:
		var s: float = _about(distance)
		if s >= far[-1]:
			return at[-1]
		var k: int = stretch(s)
		return at[k] + headings[k] * (s - far[k])

	## How far a train is after a share of its round: slowly up to the highest point, `hold` seconds of rest there, then as fast as
	## the drop makes it, and braked before it is home. With `drag` the speed is worked out from stretch to stretch, over as many
	## crests as there are; `apart` gives each copy its own clock.
	func fallen(share: float, m: ObjectRecipe.Moving) -> float:
		if _times.is_empty():
			_reckon(m)
		var rest: float = m.hold if m.drag < 0.0 else 0.0
		var whole: float = _times[STEPS] + rest
		if share >= 1.0 and not m.apart:
			return far[-1]
		var own: float = 0.0
		if m.apart:
			own = _when(_about(m.start))
			if own > _top_time:
				own += rest
		var now: float = fposmod(own / whole + share, 1.0) * whole
		if now < _top_time:
			return _found(now)
		return _top if now < _top_time + rest else _found(now - rest)

	func _reckon(m: ObjectRecipe.Moving) -> void:
		var top: float = -INF
		var high: int = 0
		for k: int in at.size():
			if at[k].y > top + 1e-4:
				top = at[k].y
				high = k
		var step: float = far[-1] / STEPS
		var v: PackedFloat64Array = []
		var _more: int = v.resize(STEPS)
		if m.drag >= 0.0:
			var heights: PackedFloat64Array = []
			for k: int in STEPS + 1:
				var _put: bool = heights.append(point(k * step).y)
			if is_round:
				heights[STEPS] = heights[0]
			var square: float = m.slow * m.slow
			for k: int in 2 * STEPS: # twice round, so that it closes
				var j: int = k % STEPS
				var lost: float = m.wet if minf(heights[j], heights[j + 1]) <= m.pool else m.drag
				square = maxf(m.slow * m.slow, (square + 19.6 * (heights[j] - heights[j + 1])) * exp(-2.0 * lost * step))
				v[j] = sqrt(square)
		else:
			for k: int in STEPS:
				var s: float = (k + 0.5) * step
				v[k] = m.slow if s < far[high] else minf(sqrt(m.slow * m.slow + 19.6 * maxf(0.0, top - point(s).y)), sqrt(m.slow * m.slow + 2.0 * m.brake * (far[-1] - s)))
		var t: float = 0.0
		var _first: bool = _times.append(0.0)
		for k: int in STEPS:
			t += step / v[k]
			var _put: bool = _times.append(t)
		_top = far[high]
		_top_time = _when(_top)

	func _when(distance: float) -> float:
		var along: float = distance / far[-1] * STEPS
		var n: int = mini(STEPS - 1, floori(along))
		return _times[n] + (_times[n + 1] - _times[n]) * (along - n)

	func _found(t: float) -> float:
		var n: int = 0
		while n < STEPS - 1 and _times[n + 1] < t:
			n += 1
		return (n + (t - _times[n]) / (_times[n + 1] - _times[n])) / STEPS * far[-1]

	func _about(distance: float) -> float:
		return fposmod(distance, far[-1]) if is_round else distance


func _route(m: ObjectRecipe.Moving) -> _Way:
	if not _ways.has(m):
		_ways[m] = _Way.new(m.path)
	return _ways[m]


static func _vector(v: PackedFloat64Array) -> Vector3:
	return Vector3(v[0], v[1], v[2])


# ---------------------------------------------------------------- lamps

func _shine() -> void:
	for l: Light3D in _lamps:
		l.queue_free()
	_lamps.clear()
	_hung.clear()
	if not is_lit:
		return
	for l: ObjectRecipe.Lamp in model.details.lights:
		var lamp: Light3D
		var reach: float = maxf(_LAMP_REACH, l.at[1] * 2.6)
		var whole: float = 4.0 * PI # how much of all round it shines into
		if l.cone < 175.0: # hangs down unless it is turned
			var spot: SpotLight3D = SpotLight3D.new()
			spot.spot_range = reach
			whole = TAU * (1.0 - cos(deg_to_rad(l.cone / 2.0)))
			spot.spot_attenuation = 2.0
			spot.spot_angle = l.cone / 2.0
			var r: PackedFloat64Array = ObjectRecipe.turning(l.turn)
			var way: Vector3 = -Vector3(r[1], r[4], r[7])
			spot.basis = Basis.looking_at(way, Vector3.BACK if absf(way.y) > 0.9 else Vector3.UP)
			lamp = spot
		else:
			var bulb: OmniLight3D = OmniLight3D.new()
			bulb.omni_range = reach
			bulb.omni_attenuation = 2.0 # as the square of the distance
			lamp = bulb
		lamp.position = _vector(l.at)
		lamp.light_color = ObjectLibrary.lamp_colour(l.kelvin)
		lamp.light_energy = l.lumens / whole * library.lumen / PI * (2.4 if l.at[1] > _HIGH else 1.0) # Godot's 1 is pi times a candela's worth
		lamp.light_intensity_lumens = l.lumens # only where the project uses physical light units
		lamp.shadow_enabled = library.lamp_shadows
		add_child(lamp, false, Node.INTERNAL_MODE_BACK)
		_lamps.append(lamp)
		_hung.append(lamp.transform)
	_ride()


# ---------------------------------------------------------------- handles

## The handles to drag: in the object's own axes, with what they move and between which limits. A pull goes to `change`, value by value.
func handles() -> Array[ObjectHandle]:
	var out: Array[ObjectHandle] = []
	if model == null:
		return out
	var d: ObjectRecipe.Details = model.details
	var settled: Dictionary[StringName, Variant] = chosen()
	var now: Dictionary[StringName, float] = numbers()
	var by: Dictionary[String, ObjectRecipe.Param] = {}
	for p: ObjectRecipe.Param in recipe.params:
		var h: Dictionary = _handle_of(p)
		if not h.is_empty() and not h.has("at") and not by.has(str(h["axis"])):
			by[str(h["axis"])] = p
	if recipe.place == &"run":
		var tall: ObjectRecipe.Param = by.get("y")
		_run_handles(out, tall, settled, now)
		return out
	var opening: bool = recipe.place == &"opening" and d.cut.has(&"w") and d.cut.has(&"h")
	var wall: float = now.get(&"wall", 0.15)
	var size: Vector3 = Vector3(d.cut[&"w"], d.cut[&"h"], wall + 0.06) if opening else _vector(d.box)
	var half: Vector3 = Vector3(size.x / 2.0, size.y, size.z / 2.0)
	var front: float = half.z if opening else 0.0
	var is_round: bool = by.has("r")
	var x: ObjectRecipe.Param = by.get("x", by.get("r"))
	var y: ObjectRecipe.Param = by.get("y")
	var z: ObjectRecipe.Param = by.get("z")
	if x != null:
		var high: float = half.y * 0.86 if is_round else half.y / 2.0 if opening else minf(half.y * 0.5, 1.1)
		for side: float in ([1.0] if _handle_of(x).get("still") == "left" else [-1.0, 1.0]) as Array[float]:
			var out_by: float = now[x.id] / 2.0 if is_round else half.x
			out.append(_handle(&"axis", Vector3(side * out_by, high, front), [_pull(x, Vector3(side, 0.0, 0.0), settled, now)]))
	if y != null:
		out.append(_handle(&"axis", Vector3(0.0, half.y, front), [_pull(y, Vector3.UP, settled, now)]))
	if z != null:
		for side: float in [-1.0, 1.0]:
			out.append(_handle(&"axis", Vector3(0.0, minf(half.y * 0.3, 0.5), side * half.z), [_pull(z, Vector3(0.0, 0.0, side), settled, now)]))
	for a: float in [-1.0, 1.0]:
		if x != null and z != null:
			for b: float in [-1.0, 1.0]:
				out.append(_handle(&"corner", Vector3(a * half.x, 0.015, b * half.z), [_pull(x, Vector3(a, 0.0, 0.0), settled, now), _pull(z, Vector3(0.0, 0.0, b), settled, now)]))
		if opening and x != null and y != null:
			out.append(_handle(&"corner", Vector3(a * half.x, half.y, half.z), [_pull(x, Vector3(a, 0.0, 0.0), settled, now), _pull(y, Vector3.UP, settled, now)]))
	for p: ObjectRecipe.Param in recipe.params: # those that say themselves where they stand
		var h: Dictionary = _handle_of(p)
		if h.has("at"):
			var said: Array = h["at"]
			var at: Vector3 = _vector(recipe.numbers_of(said, settled, object_seed))
			var one: ObjectHandle = _handle(&"axis", Vector3(at.x, at.y, half.z) if opening else at, [_pull(p, _way(str(h["axis"])), settled, now, 1.0)])
			one.moves_place = str(h.get("moves", "")) == "place"
			out.append(one)
	return out


## A run has its height, the points of its path and, between them, where a new point may be drawn out.
func _run_handles(out: Array[ObjectHandle], high: ObjectRecipe.Param, settled: Dictionary[StringName, Variant], now: Dictionary[StringName, float]) -> void:
	if high != null:
		out.append(_handle(&"axis", model.bodies[0].place.origin + Vector3(0.0, model.details.box[1], 0.0), [_pull(high, Vector3.UP, settled, now)]))
	for k: int in path.size():
		var one: ObjectHandle = _handle(&"point", Vector3(path[k].x, 0.02, path[k].y), [])
		one.point = k
		out.append(one)
	for k: int in path.size() - 1:
		var middle: Vector2 = (path[k] + path[k + 1]) / 2.0
		var one: ObjectHandle = _handle(&"between", Vector3(middle.x, 0.02, middle.y), [])
		one.point = k
		out.append(one)


static func _handle(kind: StringName, at: Vector3, pulls: Array[ObjectHandle.Pull]) -> ObjectHandle:
	var h: ObjectHandle = ObjectHandle.new()
	h.kind = kind
	h.at = at
	h.pulls = pulls
	return h


func _pull(p: ObjectRecipe.Param, axis: Vector3, settled: Dictionary[StringName, Variant], now: Dictionary[StringName, float], rate: float = 0.0) -> ObjectHandle.Pull:
	var pull: ObjectHandle.Pull = ObjectHandle.Pull.new()
	var limits: PackedFloat64Array = recipe.limits_of(p.id, settled)
	pull.param = p.id
	pull.axis = axis
	pull.rate = rate if rate > 0.0 else 2.0 if _handle_of(p).get("still") == "middle" else 1.0
	pull.is_side = rate <= 0.0 and absf(axis.y) < 0.5
	pull.value = now[p.id]
	pull.low = limits[0]
	pull.high = limits[1]
	pull.step = limits[2]
	pull.unit = p.unit
	return pull


static func _handle_of(p: ObjectRecipe.Param) -> Dictionary:
	return p.data.get("handle", {})


static func _way(axis: String) -> Vector3:
	return Vector3.RIGHT if axis == "x" else Vector3.UP if axis == "y" else Vector3.BACK
