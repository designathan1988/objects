class_name ObjectRun
extends RefCounted
## A run as one body, and openings in it.
##
## The straights, corners and ends of a wall are meshed one by one, cut where two of them would stand in each other, their textures led on
## along the whole path, openings bitten out, and put together. The finish then sees one wall without a seam.
##
## [codeblock]
## var wall: ObjectView = ... # a wall that leans, along a path
## var gun: ObjectView = ... # an embrasure
## ObjectRun.pierce(wall, [ObjectRun.Opening.new(gun, 4.2)])
## [/codeblock]


## An opening, how far from the start of the path its middle is, and how high above the foot of the wall it stands beside its own sill.
class Opening extends RefCounted:
	var view: ObjectView
	var along: float
	var y: float
	var home: int = -1

	func _init(with_view: ObjectView, far: float, high: float = 0.0) -> void:
		view = with_view
		along = far
		y = high


## What is taken out of one straight: an outline without hollows, anticlockwise, x from the straight's middle. Afterwards `front` and
## `back` tell how thick the wall is all round it.
class Bite extends RefCounted:
	var straight: int
	var outline: PackedVector2Array
	var front: float = INF
	var back: float = -INF


class _Corner extends RefCounted:
	var p: Vector3
	var n: Vector3
	var uv: Vector2
	var t: Vector4

	func to(b: _Corner, share: float) -> _Corner:
		var c: _Corner = _Corner.new()
		c.p = p.lerp(b.p, share)
		c.n = n.lerp(b.n, share)
		c.uv = uv.lerp(b.uv, share)
		c.t = t
		return c


## A stretch of a bite's edge that runs over a face of the wall.
class _Rim extends RefCounted:
	var t0: float
	var t1: float
	var z0: float
	var z1: float
	var bucket: int
	var part: int
	var copy: int

	func at(t: float) -> float:
		return lerpf(z0, z1, (t - t0) / (t1 - t0))


const _NEAR: float = 2e-5
const _FLOOR: float = 0.003

var _out: Array[ObjectMesher.Bucket] = []
var _names: Dictionary[String, int] = {}


## The outline an opening takes out of a wall: x from its middle, y from the foot of the wall.
static func hole(cut: Dictionary[StringName, float], y: float) -> PackedVector2Array:
	var w: float = cut[&"w"] / 2.0
	var rise: float = cut.get(&"rise", 0.0)
	var foot: float = cut.get(&"foot", 0.0)
	var top: float = y + cut[&"h"] - rise
	var all: PackedVector2Array = PackedVector2Array([Vector2(-w, y + foot)])
	for q: Vector2 in _bow(w, foot):
		all.append_array(PackedVector2Array([Vector2(q.x, y + foot - q.y)]))
	all.append_array(PackedVector2Array([Vector2(w, y + foot)]))
	all.append_array(PackedVector2Array([Vector2(w, top)]))
	for q: Vector2 in _bow(w, rise):
		all.append_array(PackedVector2Array([Vector2(-q.x, top + q.y)]))
	all.append_array(PackedVector2Array([Vector2(-w, top)]))
	var out: PackedVector2Array = PackedVector2Array()
	for k: int in all.size():
		if all[k].distance_to(all[(k + 1) % all.size()]) > 1e-5:
			out.append_array(PackedVector2Array([all[k]]))
	return out


static func _bow(half: float, high: float) -> PackedVector2Array:
	var out: PackedVector2Array = PackedVector2Array()
	if high < 0.002:
		return out
	var r: float = (half * half + high * high) / 2.0 / high
	var far: float = asin(minf(1.0, half / r))
	var wide: float = PI - far if high > half else far
	for k: int in range(1, 12):
		var t: float = -wide + 2.0 * wide * k / 12.0
		out.append_array(PackedVector2Array([Vector2(r * sin(t), r * cos(t) - r + high)]))
	return out


## The wall gives way to the openings; each hears how thick the wall is there and stands in its place, turned as the wall is.
static func pierce(host: ObjectView, openings: Array[Opening]) -> void:
	if host.recipe == null or host.model == null:
		return
	var places: Array[ObjectRecipe.Place] = host.recipe.pieces(host.path)
	var starts: Dictionary[int, float] = {}
	var far: float = 0.0
	for k: int in places.size():
		if places[k].which == &"parts":
			starts[k] = far
			far += places[k].extra[&"len"]
	var bites: Array[Bite] = []
	var whose: Array[Opening] = []
	for o: Opening in openings:
		var cut: Dictionary[StringName, float] = o.view.model.details.cut
		var outline: PackedVector2Array = hole(cut, o.y + _sill(o.view))
		for k: int in starts:
			o.home = k if o.along >= starts[k] - 1e-6 else o.home
		for k: int in starts:
			var at: float = o.along - starts[k] - places[k].extra[&"len"] / 2.0
			if absf(places[k].turn - places[o.home].turn) > 0.01 or absf(at) - cut[&"w"] / 2.0 > places[k].extra[&"len"] / 2.0:
				continue
			var bite: Bite = Bite.new()
			bite.straight = k
			for q: Vector2 in outline:
				bite.outline.append_array(PackedVector2Array([Vector2(q.x + at, -0.5 if q.y < _FLOOR else q.y)])) # down to the ground it is a bite out of the foot
			bites.append(bite)
			whose.append(o)
	host.set_bites(bites)
	for o: Opening in openings:
		var front: float = INF
		var back: float = -INF
		for k: int in host.model.bites.size():
			if whose[k] == o:
				front = minf(front, host.model.bites[k].front)
				back = maxf(back, host.model.bites[k].back)
		if front <= back or is_inf(front):
			continue
		o.view.set_wall(front - back)
		var place: ObjectRecipe.Place = places[o.home]
		var stand: Transform3D = Transform3D(Basis(Vector3.UP, deg_to_rad(place.turn)), place.at)
		var there: Vector3 = Vector3(o.along - starts[o.home] - place.extra[&"len"] / 2.0, o.y + _sill(o.view), (front + back) / 2.0)
		o.view.transform = host.transform * Transform3D(stand.basis, stand * there)


static func _sill(view: ObjectView) -> float:
	return view.numbers().get(&"sill", 0.0)


## Puts the places of a run together, seen from the first of them. `parts`: what each is made of. `spans` is filled as ObjectMesher does.
func join(places: Array[ObjectRecipe.Place], parts: Array[Array], level: int, meshers: Array[ObjectMesher], bites: Array[Bite], spans: Array[ObjectMesher.Span]) -> Array[ObjectMesher.Bucket]:
	var from: PackedFloat64Array = PackedFloat64Array()
	var bends: PackedVector2Array = PackedVector2Array()
	_measure(places, from, bends)
	var home: Transform3D = Transform3D(Basis(Vector3.UP, deg_to_rad(places[0].turn)), places[0].at).affine_inverse()
	for b: Bite in bites:
		b.front = INF
		b.back = -INF
	for k: int in places.size():
		var mine: Array[ObjectRecipe.Part] = []
		mine.assign(parts[k])
		var own: Array[ObjectMesher.Span] = []
		var buckets: Array[ObjectMesher.Bucket] = meshers[k].fill(mine, level, {}, own)
		var led: Dictionary[int, bool] = {}
		for p: ObjectRecipe.Part in mine:
			if p.common.joined or (p.common.shape == &"shell" and p.form.points.size() > 0 and p.common.picture.is_empty() and not p.common.fit):
				led[p.common.part] = true
		var here: Array[Bite] = []
		for b: Bite in bites:
			if b.straight == k:
				here.append(b)
		_add(places[k], from[k], bends[k], buckets, own, led, here, home * Transform3D(Basis(Vector3.UP, deg_to_rad(places[k].turn)), places[k].at), spans)
	return _out


## How far along the path each place is, and how the path bends at both ends of each straight.
func _measure(places: Array[ObjectRecipe.Place], from: PackedFloat64Array, bends: PackedVector2Array) -> void:
	var far: float = 0.0
	for p: ObjectRecipe.Place in places:
		var _added: bool = from.append(far)
		_added = bends.append(Vector2.ZERO)
		if p.which == &"parts":
			far += p.extra[&"len"]
	for k: int in places.size():
		var p: ObjectRecipe.Place = places[k]
		if p.which != &"parts":
			continue
		var long: float = p.extra[&"len"]
		var way: Vector3 = Basis(Vector3.UP, deg_to_rad(p.turn)) * Vector3(long / 2.0, 0.0, 0.0)
		for n: int in places.size():
			var c: ObjectRecipe.Place = places[n]
			if c.which == &"parts":
				continue
			var starts: bool = c.at.distance_to(p.at - way) < 0.004
			var ends: bool = c.at.distance_to(p.at + way) < 0.004
			var turn: float = c.extra.get(&"turn", 0.0)
			if c.which == &"corner":
				if starts:
					bends[k].x = turn
				if ends:
					bends[k].y = turn
					from[n] = from[k] + long
			elif starts and turn > 90.0:
				from[n] = from[k]
			elif ends and turn <= 90.0:
				from[n] = from[k] + long


static func _mitre(turn: float) -> float:
	return tan(deg_to_rad(signf(turn) * minf(absf(turn), 150.0) / 2.0))


func _add(place: ObjectRecipe.Place, from: float, bend: Vector2, buckets: Array[ObjectMesher.Bucket], own: Array[ObjectMesher.Span], led: Dictionary[int, bool], bites: Array[Bite], move: Transform3D, spans: Array[ObjectMesher.Span]) -> void:
	var straight: bool = place.which == &"parts"
	var half: float = place.extra[&"len"] / 2.0 if straight else 0.0
	var tilt: Vector2 = Vector2(_mitre(bend.x), _mitre(bend.y)) if straight else Vector2.ZERO
	var bent: float = place.extra.get(&"turn", 0.0)
	var turn: float = deg_to_rad(bent)
	var next: Vector3 = Vector3(cos(turn), 0.0, -sin(turn)) if place.which == &"corner" else Vector3.RIGHT
	var rims: Array[Array] = []
	for b: Bite in bites:
		for _edge: int in b.outline.size():
			rims.append([] as Array[_Rim])
	var into: PackedInt32Array = PackedInt32Array()
	var known: Array[Dictionary] = []
	for b: ObjectMesher.Bucket in buckets:
		var name: String = "%s|%s|%d|%s|%d" % [b.material, b.picture, int(b.double), b.moves, b.which]
		if not _names.has(name):
			_names[name] = _out.size()
			_out.append(b.like())
		var _added: bool = into.append(_names[name])
		known.append({})
	for s: ObjectMesher.Span in own:
		var b: ObjectMesher.Bucket = buckets[s.bucket]
		var to: ObjectMesher.Bucket = _out[into[s.bucket]]
		var start: int = to.index.size()
		var is_led: bool = led.has(s.part) and from + half > 0.0
		for i: int in range(s.from, s.to, 3):
			var ids: PackedInt32Array = b.index.slice(i, i + 3)
			var shift: Vector2 = _shift(b, ids, next) * (from + half) if is_led else Vector2.ZERO
			var touched: bool = not s.as_is and _touches(b, ids, half, tilt, bites)
			if not touched:
				var seen: Dictionary = known[s.bucket]
				for id: int in ids:
					var name: Vector3 = Vector3(id, shift.x, shift.y)
					if not seen.has(name):
						seen[name] = to.position.size()
						_put(to, b.position[id], b.normal[id], b.uv[id] + shift, b.tangent[id], move)
					var place_of: int = seen[name]
					var _index: bool = to.index.append(place_of)
				continue
			var triangle: Array[_Corner] = []
			for id: int in ids:
				var c: _Corner = _Corner.new()
				c.p = b.position[id]
				c.n = b.normal[id]
				c.uv = b.uv[id] + shift
				c.t = b.tangent[id]
				triangle.append(c)
			for piece: Array[_Corner] in _cut(triangle, half, tilt, bites, rims, into[s.bucket], s):
				var first: int = to.position.size()
				for c: _Corner in piece:
					_put(to, c.p, c.n, c.uv, c.t, move)
				for k: int in range(1, piece.size() - 1):
					to.index.append_array(PackedInt32Array([first, first + k, first + k + 1]))
		if to.index.size() > start:
			spans.append(_span(s.part, s.copy, s.as_is, s.more and not spans.is_empty() and spans[-1].part == s.part and spans[-1].copy == s.copy, into[s.bucket], start, to.index.size()))
			spans[-1].bough = s.bough
	var row: int = 0
	for b: Bite in bites:
		for k: int in b.outline.size():
			var list: Array[_Rim] = []
			list.assign(rims[row + k])
			_reveal(b, k, list, from + half, move, spans)
		row += b.outline.size()


static func _span(part: int, copy: int, as_is: bool, more: bool, bucket: int, from: int, to: int) -> ObjectMesher.Span:
	var s: ObjectMesher.Span = ObjectMesher.Span.new()
	s.part = part
	s.copy = copy
	s.as_is = as_is
	s.more = more
	s.bucket = bucket
	s.from = from
	s.to = to
	return s


static func _put(to: ObjectMesher.Bucket, p: Vector3, n: Vector3, uv: Vector2, t: Vector4, move: Transform3D) -> void:
	var _added: bool = to.position.append(move * p)
	_added = to.normal.append(move.basis * n)
	_added = to.uv.append(uv)
	var way: Vector3 = move.basis * Vector3(t.x, t.y, t.z)
	_added = to.tangent.append(Vector4(way.x, way.y, way.z, t.w))


## How the texture of a triangle runs along the path: a metre of the way is so much of u and v.
static func _shift(b: ObjectMesher.Bucket, ids: PackedInt32Array, next: Vector3) -> Vector2:
	var e: Vector3 = b.position[ids[1]] - b.position[ids[0]]
	var f: Vector3 = b.position[ids[2]] - b.position[ids[0]]
	var n: Vector3 = e.cross(f)
	var area: float = n.length_squared()
	if area < 1e-16:
		return Vector2.ZERO
	var looks: Vector3 = b.normal[ids[0]]
	var way: Vector3 = next if absf(looks.dot(next)) < absf(looks.x) else Vector3.RIGHT
	var along: Vector2 = Vector2(f.cross(n).dot(way), n.cross(e).dot(way)) / area # shares of e and f in one metre of the way
	var du: Vector2 = b.uv[ids[1]] - b.uv[ids[0]]
	var dv: Vector2 = b.uv[ids[2]] - b.uv[ids[0]]
	return (du * along.x + dv * along.y).round()


static func _touches(b: ObjectMesher.Bucket, ids: PackedInt32Array, half: float, tilt: Vector2, bites: Array[Bite]) -> bool:
	if tilt != Vector2.ZERO:
		for id: int in ids:
			var p: Vector3 = b.position[id]
			if (tilt.y != 0.0 and half + p.z * tilt.y - p.x < -_NEAR) or (tilt.x != 0.0 and half + p.z * tilt.x + p.x < -_NEAR):
				return true
	if bites.is_empty():
		return false
	var box: Rect2 = Rect2(b.position[ids[0]].x, b.position[ids[0]].y, 0.0, 0.0)
	for id: int in ids:
		box = box.expand(Vector2(b.position[id].x, b.position[id].y))
	for bite: Bite in bites:
		var hold: Rect2 = Rect2(bite.outline[0], Vector2.ZERO)
		for q: Vector2 in bite.outline:
			hold = hold.expand(q)
		if hold.intersects(box, true):
			return true
	return false


## A flat piece cut by a line: what lies where the measure is not below nought, and the rest. Either may be empty.
static func _halves(piece: Array[_Corner], measure: PackedFloat64Array) -> Array[Array]:
	var yes: Array[_Corner] = []
	var no: Array[_Corner] = []
	var most: float = -INF
	var least: float = INF
	for d: float in measure:
		most = maxf(most, d)
		least = minf(least, d)
	if least >= -_NEAR:
		return [piece, no]
	if most <= _NEAR:
		return [yes, piece]
	for k: int in piece.size():
		var n: int = (k + 1) % piece.size()
		if measure[k] >= 0.0:
			yes.append(piece[k])
		if measure[k] <= 0.0:
			no.append(piece[k])
		if measure[k] * measure[n] < 0.0:
			var c: _Corner = piece[k].to(piece[n], measure[k] / (measure[k] - measure[n]))
			yes.append(c)
			no.append(c)
	if yes.size() < 3:
		yes.clear()
	if no.size() < 3:
		no.clear()
	return [yes, no]


func _cut(triangle: Array[_Corner], half: float, tilt: Vector2, bites: Array[Bite], rims: Array[Array], bucket: int, span: ObjectMesher.Span) -> Array[Array]:
	var left: Array[Array] = [triangle]
	for end: int in 2:
		var slope: float = tilt.y if end == 0 else tilt.x
		if slope == 0.0:
			continue
		var kept: Array[Array] = []
		for piece: Array[_Corner] in left:
			var measure: PackedFloat64Array = PackedFloat64Array()
			for c: _Corner in piece:
				var _added: bool = measure.append(half + c.p.z * slope - (c.p.x if end == 0 else -c.p.x))
			var yes: Array[_Corner] = []
			yes.assign(_halves(piece, measure)[0])
			if not yes.is_empty():
				kept.append(yes)
		left = kept
	var row: int = 0
	for b: Bite in bites:
		var kept: Array[Array] = []
		for piece: Array[_Corner] in left:
			var rest: Array[_Corner] = piece
			var outside: Array[Array] = []
			for k: int in b.outline.size():
				if rest.is_empty():
					break
				var a: Vector2 = b.outline[k]
				var way: Vector2 = (b.outline[(k + 1) % b.outline.size()] - a).normalized()
				var measure: PackedFloat64Array = PackedFloat64Array()
				for c: _Corner in rest:
					var _added: bool = measure.append(way.x * (c.p.y - a.y) - way.y * (c.p.x - a.x))
				var both: Array[Array] = _halves(rest, measure)
				if not both[1].is_empty():
					outside.append(both[1])
				rest = [] as Array[_Corner]
				rest.assign(both[0])
			if rest.is_empty():
				kept.append(piece)
				continue
			kept.append_array(outside)
			for k: int in b.outline.size():
				_note(b, k, rest, rims[row + k], bucket, span)
		left = kept
		row += b.outline.size()
	return left


func _note(b: Bite, edge: int, piece: Array[_Corner], rims: Array[_Rim], bucket: int, span: ObjectMesher.Span) -> void:
	var a: Vector2 = b.outline[edge]
	var along: Vector2 = b.outline[(edge + 1) % b.outline.size()] - a
	var long: float = along.length()
	for k: int in piece.size():
		var p: Vector3 = piece[k].p
		var q: Vector3 = piece[(k + 1) % piece.size()].p
		var from: Vector2 = Vector2(p.x, p.y) - a
		var to: Vector2 = Vector2(q.x, q.y) - a
		if absf(along.cross(from)) / long > 1e-4 or absf(along.cross(to)) / long > 1e-4:
			continue
		var t0: float = from.dot(along) / long / long
		var t1: float = to.dot(along) / long / long
		if absf(t0 - t1) < 1e-5:
			continue
		var r: _Rim = _Rim.new()
		r.t0 = minf(t0, t1)
		r.t1 = maxf(t0, t1)
		r.z0 = p.z if t0 < t1 else q.z
		r.z1 = q.z if t0 < t1 else p.z
		r.bucket = bucket
		r.part = span.part
		r.copy = span.copy
		rims.append(r)


## One side of a hole, from the wall's outer face to its inner one.
func _reveal(b: Bite, edge: int, rims: Array[_Rim], from: float, move: Transform3D, spans: Array[ObjectMesher.Span]) -> void:
	var a: Vector2 = b.outline[edge]
	var z: Vector2 = b.outline[(edge + 1) % b.outline.size()]
	if rims.is_empty() or (a.y < _FLOOR and z.y < _FLOOR):
		return
	var way: Vector2 = (z - a).normalized()
	var stops: Array[float] = []
	for r: _Rim in rims:
		for t: float in [r.t0, r.t1]:
			if not stops.any(func(had: float) -> bool: return absf(had - t) < 1e-4):
				stops.append(t)
	stops.sort()
	for k: int in stops.size() - 1:
		var mid: float = (stops[k] + stops[k + 1]) / 2.0
		var front: _Rim = null
		var back: _Rim = null
		for r: _Rim in rims:
			if r.t0 < mid and r.t1 > mid:
				front = r if front == null or r.at(mid) > front.at(mid) else front
				back = r if back == null or r.at(mid) < back.at(mid) else back
		if front == null or front.at(mid) - back.at(mid) < 0.003:
			continue
		var to: ObjectMesher.Bucket = _out[front.bucket]
		var first: int = to.position.size()
		var start: int = to.index.size()
		var flat: bool = absf(way.x) > absf(way.y)
		for corner: int in 4:
			var t: float = stops[k] if corner == 0 or corner == 3 else stops[k + 1]
			var deep: float = (front if corner < 2 else back).at(t)
			var p: Vector2 = a.lerp(z, t)
			if corner < 2:
				b.front = minf(b.front, deep)
			else:
				b.back = maxf(b.back, deep)
			_put(to, Vector3(p.x, p.y, deep), Vector3(-way.y, way.x, 0.0), Vector2(p.x + from, -deep) if flat else Vector2(deep, -p.y), Vector4(1.0, 0.0, 0.0, signf(way.x)) if flat else Vector4(0.0, 0.0, 1.0, -signf(way.y)), move)
		to.index.append_array(PackedInt32Array([first, first + 2, first + 1, first, first + 3, first + 2]))
		spans.append(_span(front.part, front.copy, false, false, front.bucket, start, to.index.size()))
