class_name ObjectFinisher
extends RefCounted
## The finish of a mesh, studio/js/wear.js in GDScript: what no recipe has to say for itself. It rounds every edge that stands free, breaks those of
## old materials, lets broad old faces lie uneven, and gives every corner four masks for the layered shader: openness, edge, sky, a number of its own.
##
## It never goes over the triangles the object may have. It takes far longer than the mesh itself, so [ObjectLibrary] runs it on a thread of its own
## once the hand rests; native/finish.cpp does the same some fifty times as fast.

## Points nearer than a third of this are one, in metres.
const _CELL: float = 1e-4
const _NONE: int = 1 << 62
## Godot's triangles run clockwise, seen from outside; here they run the other way.
const _TURNED: Array[int] = [0, 2, 1]
## What a material is rounded by when it does not say so itself.
const _ROUND: Dictionary[String, float] = {
	"wood": 0.0025, "metal": 0.0015, "stone": 0.006, "concrete": 0.012, "brick": 0.006, "plaster": 0.008, "stucco": 0.010, "ceramic": 0.003,
	"porcelain": 0.004, "laminate": 0.0015, "panel": 0.002, "terrazzo": 0.004, "paint": 0.002, "emulsion": 0.006, "slate": 0.002, "roofing": 0.003,
	"tile": 0.002,
}


## How the edges and faces of a material are finished.
class Wear extends RefCounted:
	var round_by: float = 0.0
	var chip: float = 0.0
	var uneven: float = 0.0
	## It has weather: its corners are asked how open they lie.
	var masks: bool = false
	## A tuft: lit as the ground it stands on.
	var soft: bool = false
	var crown: bool = false


class _Edge extends RefCounted:
	var a: int
	var b: int
	var t: int
	var u: int = -1
	var j: int = 0
	var many: int = 1
	var sharp: bool = false
	var border: bool = false
	var free: bool = false


class _Body extends RefCounted:
	var points: PackedVector3Array = PackedVector3Array()
	var corners: PackedInt32Array = PackedInt32Array()
	var normals: PackedVector3Array = PackedVector3Array()
	var uvs: PackedVector2Array = PackedVector2Array()
	var own: PackedInt32Array = PackedInt32Array()
	var strip: PackedByteArray = PackedByteArray()
	var edges: Array[_Edge] = []
	var by_key: Dictionary[int, _Edge] = {}
	var on_edge: Dictionary[int, bool] = {}
	var broken: Dictionary[int, float] = {}
	var stood: Dictionary[int, Vector3] = {}
	var carried: bool = false
	var wide: float = 0.0
	var least: float = INF
	var area: float = 0.0

	func triangles() -> int:
		return floori(corners.size() / 3.0)

	func add(a: int, b: int, c: int, n: PackedVector3Array, uv: PackedVector2Array, of: int, taken: bool) -> void:
		if a == b or b == c or a == c:
			return
		var _grown: int = 0
		corners.append_array(PackedInt32Array([a, b, c]))
		normals.append_array(n)
		uvs.append_array(uv)
		_grown = int(own.append(of)) + int(strip.append(int(taken)))

	func put(t: int, a: int, b: int, c: int, n: PackedVector3Array, uv: PackedVector2Array) -> void:
		corners[t * 3] = a
		corners[t * 3 + 1] = b
		corners[t * 3 + 2] = c
		for k: int in 3:
			normals[t * 3 + k] = n[k]
			uvs[t * 3 + k] = uv[k]

	func copy_of() -> _Body:
		var c: _Body = _Body.new()
		c.points = points.duplicate()
		c.corners = corners.duplicate()
		c.normals = normals.duplicate()
		c.uvs = uvs.duplicate()
		c.own = own.duplicate()
		c.strip = strip.duplicate()
		c.carried = carried
		c.wide = wide
		return c


class _Job extends RefCounted:
	var spans: Array[ObjectMesher.Span] = []
	var wear: Wear
	var size: float = 0.0
	var lo: Vector3 = Vector3.ZERO
	var hi: Vector3 = Vector3.ZERO
	var as_is: bool = false
	var many: bool = false
	var body: _Body = null
	## Where its points stood before the wall went uneven, and which answer each of its corners waits for.
	var still: PackedVector3Array = PackedVector3Array()
	var lights: Dictionary[Vector4i, int] = {}


## Points that ask how open they lie: all of an object together, so that every thread has its share.
class _Asked extends RefCounted:
	var places: PackedVector3Array = PackedVector3Array()
	var ways: PackedVector3Array = PackedVector3Array()
	var told: PackedVector2Array = PackedVector2Array()


class _Sector extends RefCounted:
	var members: PackedInt32Array = PackedInt32Array()
	var from: _Edge
	var to: _Edge
	var from_t: int
	var to_t: int
	var at: int
	var moved: bool = false


var _rays: TriangleMesh = null
var _level: int = 0
var _grounded: bool = true
static var _spread: PackedVector4Array = PackedVector4Array()
static var _sky: PackedVector3Array = PackedVector3Array()


## The wear of a material as materials.json tells it.
static func wear_of(e: Dictionary) -> Wear:
	var w: Wear = Wear.new()
	var said: Dictionary = e.get("wear", {})
	w.round_by = said.get("round", _ROUND.get(str(e.get("finish", "")), 0.0))
	w.chip = said.get("chip", 0.0)
	w.uneven = said.get("uneven", 0.0)
	w.masks = e.has("weather")
	w.soft = e.has("soft")
	w.crown = str(e.get("soft", "")) == "crown"
	return w


## `buckets` and `spans`: what [ObjectMesher] made; `wears`: of each bucket. Gives new buckets, with `colour`.
func finish(buckets: Array[ObjectMesher.Bucket], spans: Array[ObjectMesher.Span], wears: Array[Wear], most: int, level: int, object_seed: int, grounded: bool) -> Array[ObjectMesher.Bucket]:
	_level = level
	_grounded = grounded
	_directions()
	var count: int = 0
	var faces: PackedVector3Array = PackedVector3Array()
	for b: ObjectMesher.Bucket in buckets:
		count += b.triangles()
		if not b.double: # leaves let the sky through
			for i: int in b.index:
				var _grown: bool = faces.append(b.position[i])
	_rays = null
	if not faces.is_empty():
		_rays = TriangleMesh.new()
		if not _rays.create_from_faces(faces):
			_rays = null
	var jobs: Array[_Job] = _sorted_out(buckets, spans, wears)
	var by: Array[_Job] = jobs.filter(func(j: _Job) -> bool: return not j.as_is)
	by.sort_custom(func(a: _Job, b: _Job) -> bool: return a.size > b.size)
	var room: float = _take_edges(by, buckets, float(most - count))
	_cut_faces(by, room)
	var made: Array[ObjectMesher.Bucket] = []
	for b: ObjectMesher.Bucket in buckets:
		made.append(b.like())
	_set_down(jobs, by, buckets, made, wears, object_seed)
	_rays = null
	return made.filter(func(b: ObjectMesher.Bucket) -> bool: return not b.index.is_empty())


# ---------------------------------------------------------------- chance

static func _chance(x: int, y: int, z: int) -> float:
	var h: int = (x * 374761393 + y * 668265263 + z * 1440662683) & 0xffffffff
	h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
	return float(h ^ (h >> 16)) / 4294967296.0


## Smooth chance between -1 and 1 at a point of space.
static func _noise(x: float, y: float, z: float) -> float:
	var i: int = floori(x)
	var j: int = floori(y)
	var k: int = floori(z)
	var a: float = x - i
	var b: float = y - j
	var c: float = z - k
	a = a * a * (3.0 - 2.0 * a)
	b = b * b * (3.0 - 2.0 * b)
	c = c * c * (3.0 - 2.0 * c)
	var low: float = lerpf(lerpf(_chance(i, j, k), _chance(i + 1, j, k), a), lerpf(_chance(i, j + 1, k), _chance(i + 1, j + 1, k), a), b)
	var high: float = lerpf(lerpf(_chance(i, j, k + 1), _chance(i + 1, j, k + 1), a), lerpf(_chance(i, j + 1, k + 1), _chance(i + 1, j + 1, k + 1), a), b)
	return 2.0 * lerpf(low, high, c) - 1.0


## How far an old surface has gone from where it was built, at a point: the same for whatever stands there.
static func _bend(a: float, p: Vector3) -> Vector3:
	var q: Vector3 = p * 0.55
	var m: Vector3 = p * 2.3
	var f: Vector3 = p * 7.1
	return a * Vector3(
			_noise(q.x + 11.3, q.y - 11.3, q.z + 22.6) + 0.6 * _noise(m.x - 4.7, m.y + 4.7, m.z) + 0.35 * _noise(f.x + 9.1, f.y, f.z - 9.1),
			0.5 * (_noise(q.x + 23.9, q.y - 23.9, q.z + 47.8) + 0.6 * _noise(m.x - 8.3, m.y + 8.3, m.z)),
			_noise(q.x + 37.1, q.y - 37.1, q.z + 74.2) + 0.6 * _noise(m.x - 15.7, m.y + 15.7, m.z) + 0.35 * _noise(f.x + 2.9, f.y, f.z - 2.9))


static func _directions() -> void:
	if not _spread.is_empty():
		return
	var spread: PackedVector4Array = PackedVector4Array()
	var _grown: bool = false
	for i: int in 16:
		var r: float = sqrt((i + 0.5) / 16.0)
		var a: float = i * 2.399963
		_grown = spread.append(Vector4(r * cos(a), r * sin(a), sqrt(1.0 - r * r), 0.12 + 1.3 * fposmod(i * 0.618034, 1.0)))
	var sky: PackedVector3Array = PackedVector3Array()
	for at: Vector2 in [Vector2.ZERO, Vector2(0.45, 0.0), Vector2(-0.22, 0.39), Vector2(-0.22, -0.39), Vector2(0.25, 0.75), Vector2(-0.75, -0.1)]:
		_grown = sky.append(Vector3(at.x, 1.0, at.y).normalized())
	_sky = sky
	_spread = spread


# ---------------------------------------------------------------- which triangles are finished together

static func _key(a: int, b: int) -> int:
	return a << 32 | b if a < b else b << 32 | a


static func _gathered(buckets: Array[ObjectMesher.Bucket], spans: Array[ObjectMesher.Span]) -> _Body:
	var g: _Body = _Body.new()
	var known: Dictionary[Vector3i, int] = {}
	var _grown: bool = false
	for which: int in spans.size():
		var s: ObjectMesher.Span = spans[which]
		var b: ObjectMesher.Bucket = buckets[s.bucket]
		var seen: Dictionary[int, int] = {}
		for i: int in range(s.from, s.to, 3):
			var ids: PackedInt32Array = PackedInt32Array([0, 0, 0])
			for k: int in 3:
				var v: int = b.index[i + _TURNED[k]]
				var at: int = seen.get(v, -1)
				if at < 0:
					at = _point(g.points, known, b.position[v])
					if at == g.points.size():
						_grown = g.points.append(b.position[v])
					seen[v] = at
				ids[k] = at
			if ids[0] == ids[1] or ids[1] == ids[2] or ids[0] == ids[2]:
				continue
			g.corners.append_array(ids)
			for k: int in 3:
				_grown = g.normals.append(b.normal[b.index[i + _TURNED[k]]])
				_grown = g.uvs.append(b.uv[b.index[i + _TURNED[k]]])
			_grown = g.own.append(which)
			_grown = g.strip.append(0)
	return g


## The point that lies there, or the next number where there is none yet.
static func _point(points: PackedVector3Array, known: Dictionary[Vector3i, int], p: Vector3) -> int:
	var c: Vector3 = p / _CELL
	var lo: Vector3i = Vector3i((c - Vector3.ONE * 0.34).floor())
	var hi: Vector3i = Vector3i((c + Vector3.ONE * 0.34).floor())
	for x: int in range(lo.x, hi.x + 1):
		for y: int in range(lo.y, hi.y + 1):
			for z: int in range(lo.z, hi.z + 1):
				var v: int = known.get(Vector3i(x, y, z), -1)
				if v >= 0:
					var d: Vector3 = (points[v] - p).abs()
					if d.x + d.y + d.z < _CELL * 0.6:
						return v
	known[Vector3i(c.floor())] = points.size()
	return points.size()


static func _counted(g: _Body) -> Dictionary[int, int]:
	var many: Dictionary[int, int] = {}
	for t: int in range(0, g.corners.size(), 3):
		for k: int in 3:
			var key: int = _key(g.corners[t + k], g.corners[t + (k + 1) % 3])
			many[key] = many.get(key, 0) + 1
	return many


func _sorted_out(buckets: Array[ObjectMesher.Bucket], spans: Array[ObjectMesher.Span], wears: Array[Wear]) -> Array[_Job]:
	var jobs: Array[_Job] = []
	for s: ObjectMesher.Span in spans:
		if not s.more or jobs.is_empty():
			var j: _Job = _Job.new()
			j.as_is = s.as_is
			j.wear = wears[s.bucket]
			jobs.append(j)
		jobs[-1].spans.append(s)
	var bodies: Dictionary[String, _Job] = {}
	var kept: Array[_Job] = []
	for j: _Job in jobs:
		if j.as_is:
			kept.append(j)
			continue
		var lo: Vector3 = Vector3.ONE * 1e9
		var hi: Vector3 = Vector3.ONE * -1e9
		for s: ObjectMesher.Span in j.spans:
			var b: ObjectMesher.Bucket = buckets[s.bucket]
			for i: int in range(s.from, s.to):
				var p: Vector3 = b.position[b.index[i]]
				lo = lo.min(p)
				hi = hi.max(p)
		j.size = (hi - lo).length()
		j.lo = lo
		j.hi = hi
		# open pieces of old materials that move together are one body: wall and roof break together, whatever each is made of
		if j.wear.masks and j.spans.size() == 1 and _counted(_gathered(buckets, j.spans)).values().has(1):
			var b: ObjectMesher.Bucket = buckets[j.spans[0].bucket]
			var key: String = "%s|%s|%d|%s|%d" % ["" if j.wear.chip > 0.0 else String(b.material), b.picture, int(b.double), b.moves, b.which]
			var all: _Job = bodies.get(key)
			if all != null:
				var w: Wear = Wear.new()
				w.round_by = maxf(all.wear.round_by, j.wear.round_by)
				w.chip = maxf(all.wear.chip, j.wear.chip)
				w.uneven = maxf(all.wear.uneven, j.wear.uneven)
				w.masks = true
				all.wear = w
				all.spans.append(j.spans[0])
				all.size = maxf(all.size, j.size)
				all.lo = all.lo.min(j.lo)
				all.hi = all.hi.max(j.hi)
				all.many = true
				continue
			bodies[key] = j
		kept.append(j)
	return kept


## Pieces of one wall become one body: an edge gets the corners of its neighbours that lie on it, so that both sides share every point.
static func _knit(g: _Body) -> void:
	for turn: int in 3:
		var many: Dictionary[int, int] = _counted(g)
		var found: Dictionary[int, bool] = {}
		var n: int = g.triangles()
		for t: int in n:
			for k: int in 3:
				var a: int = g.corners[t * 3 + k]
				var b: int = g.corners[t * 3 + (k + 1) % 3]
				if many[_key(a, b)] == 1:
					found[a] = true
					found[b] = true
		if found.is_empty():
			return
		var ends: Array[int] = found.keys()
		ends.sort_custom(func(a: int, b: int) -> bool: return g.points[a].x < g.points[b].x)
		var xs: PackedFloat32Array = PackedFloat32Array()
		for v: int in ends:
			var _grown: bool = xs.append(g.points[v].x)
		var cut: bool = false
		for t: int in n:
			for k: int in 3:
				var i0: int = t * 3 + k
				var i1: int = t * 3 + (k + 1) % 3
				var i2: int = t * 3 + (k + 2) % 3
				var a: Vector3 = g.points[g.corners[i0]]
				var b: Vector3 = g.points[g.corners[i1]]
				var d: Vector3 = b - a
				var l: float = d.length()
				var on: Array[Vector2] = []
				var i: int = xs.bsearch(minf(a.x, b.x) - 3e-4)
				while i < ends.size() and xs[i] <= maxf(a.x, b.x) + 3e-4:
					var q: int = ends[i]
					i += 1
					if q == g.corners[i0] or q == g.corners[i1]:
						continue
					var e: Vector3 = g.points[q] - a
					var f: float = e.dot(d) / (l * l)
					if f * l >= 5e-4 and (1.0 - f) * l >= 5e-4 and (e - d * f).length() < 3e-4:
						on.append(Vector2(f, q))
				if on.is_empty():
					continue
				on.sort()
				cut = true
				on.append(Vector2(1.0, g.corners[i1]))
				var last: int = g.corners[i0]
				var was: float = 0.0
				var third: int = g.corners[i2]
				var n0: Vector3 = g.normals[i0]
				var n1: Vector3 = g.normals[i1]
				var n2: Vector3 = g.normals[i2]
				var u0: Vector2 = g.uvs[i0]
				var u1: Vector2 = g.uvs[i1]
				var u2: Vector2 = g.uvs[i2]
				var first: bool = true
				for q: Vector2 in on:
					var ns: PackedVector3Array = PackedVector3Array([n0.lerp(n1, was), n0.lerp(n1, q.x), n2])
					var us: PackedVector2Array = PackedVector2Array([u0.lerp(u1, was), u0.lerp(u1, q.x), u2])
					if first:
						g.put(t, last, int(q.y), third, ns, us)
					else:
						g.add(last, int(q.y), third, ns, us, g.own[t], false)
					first = false
					was = q.x
					last = int(q.y)
				break # a triangle is cut along one edge a round
		if not cut:
			return


# ---------------------------------------------------------------- the edges where the light breaks

static func _normal(g: _Body, t: int) -> Vector3:
	var a: Vector3 = g.points[g.corners[t * 3]]
	return (g.points[g.corners[t * 3 + 1]] - a).cross(g.points[g.corners[t * 3 + 2]] - a)


static func _corner(g: _Body, t: int, v: int) -> int:
	for k: int in 3:
		if g.corners[t * 3 + k] == v:
			return t * 3 + k
	return -1


func _creases(g: _Body) -> void:
	g.edges = []
	g.by_key = {}
	for t: int in g.triangles():
		for k: int in 3:
			var a: int = g.corners[t * 3 + k]
			var b: int = g.corners[t * 3 + (k + 1) % 3]
			var key: int = _key(a, b)
			var e: _Edge = g.by_key.get(key)
			if e == null:
				e = _Edge.new()
				e.a = a
				e.b = b
				e.t = t
				g.by_key[key] = e
				g.edges.append(e)
			else:
				e.many += 1
				e.u = t
				e.j = k
	for e: _Edge in g.edges:
		if e.many != 2:
			e.border = true
			continue
		var n: Vector3 = _normal(g, e.t).normalized()
		var m: Vector3 = _normal(g, e.u).normalized()
		if n.dot(m) > 0.90:
			continue
		# a round thing drawn with few sides is not sharp: its two faces share the way they look
		if g.normals[_corner(g, e.t, e.a)].dot(g.normals[_corner(g, e.u, e.a)]) > 0.94 and g.normals[_corner(g, e.t, e.b)].dot(g.normals[_corner(g, e.u, e.b)]) > 0.94:
			continue
		e.sharp = true
		var a: Vector3 = g.points[e.a]
		if (g.points[g.corners[e.u * 3 + (e.j + 2) % 3]] - a).dot(n) >= -1e-6:
			continue
		var mid: Vector3 = (a + g.points[e.b]) / 2.0
		if _grounded and mid.y < 0.012 and minf(n.y, m.y) < -0.7:
			continue
		# does another part carry the face on, or lie against it? then this is a joint in a surface, not an edge
		if _blocked(mid + m * 0.007 + n * 0.0045, -n, 0.009) or _blocked(mid + n * 0.007 + m * 0.0045, -m, 0.009):
			g.carried = true
			continue
		e.free = true


func _blocked(from: Vector3, way: Vector3, far: float) -> bool:
	return _rays != null and not _rays.intersect_segment(from, from + way * far).is_empty()


# ---------------------------------------------------------------- finer triangles

## Cuts every edge that is too long in two, over and over, never leaving a gap. `only`: the sharp edges alone, by their keys; empty for all.
static func _split(g: _Body, step: float, only: Dictionary[int, bool], rounds: int, room: float) -> void:
	var sharp: bool = not only.is_empty()
	var slack: float = 1.0
	var tries: int = 0
	var turn: int = 0
	while turn < rounds:
		turn += 1
		var n: int = g.triangles()
		var middle: Dictionary[int, int] = {}
		var added: int = 0
		var longest: float = step * slack
		for t: int in n:
			for k: int in 3:
				var a: int = g.corners[t * 3 + k]
				var b: int = g.corners[t * 3 + (k + 1) % 3]
				var key: int = _key(a, b)
				var m: int = middle.get(key, 0)
				if m == 0:
					m = -2 if (not sharp or only.has(key)) and g.points[a].distance_squared_to(g.points[b]) > longest * longest else -1
					middle[key] = m
				if m == -2:
					added += 1
		if added == 0:
			return
		if n + added > room: # what fits: the longest ones alone
			tries += 1
			if tries > 8:
				return
			slack *= 1.3
			turn -= 1
			continue
		var in_strip: Dictionary[int, bool] = {}
		if not g.on_edge.is_empty():
			for t: int in n:
				if g.strip[t]:
					for k: int in 3:
						in_strip[_key(g.corners[t * 3 + k], g.corners[t * 3 + (k + 1) % 3])] = true
		for key: int in middle:
			if middle[key] != -2:
				continue
			var a: int = key >> 32
			var b: int = key & 0xffffffff
			var at: int = g.points.size()
			var _grown: bool = g.points.append((g.points[a] + g.points[b]) / 2.0)
			middle[key] = at
			if sharp:
				only[_key(a, at)] = true
				only[_key(at, b)] = true
			if in_strip.has(key):
				g.on_edge[at] = true
				g.broken[at] = (g.broken.get(a, 0.0) + g.broken.get(b, 0.0)) / 2.0
		for t: int in n:
			_cut_one(g, t, middle)


static func _cut_one(g: _Body, t: int, middle: Dictionary[int, int]) -> void:
	var v: PackedInt32Array = g.corners.slice(t * 3, t * 3 + 3)
	var m: PackedInt32Array = PackedInt32Array([middle[_key(v[0], v[1])], middle[_key(v[1], v[2])], middle[_key(v[2], v[0])]])
	var many: int = int(m[0] >= 0) + int(m[1] >= 0) + int(m[2] >= 0)
	if many == 0:
		return
	var n: PackedVector3Array = g.normals.slice(t * 3, t * 3 + 3)
	var u: PackedVector2Array = g.uvs.slice(t * 3, t * 3 + 3)
	var o: int = g.own[t]
	var s: bool = g.strip[t] != 0
	if many == 3:
		var n0: Vector3 = (n[0] + n[1]).normalized()
		var n1: Vector3 = (n[1] + n[2]).normalized()
		var n2: Vector3 = (n[2] + n[0]).normalized()
		var u0: Vector2 = (u[0] + u[1]) / 2.0
		var u1: Vector2 = (u[1] + u[2]) / 2.0
		var u2: Vector2 = (u[2] + u[0]) / 2.0
		g.put(t, m[0], m[1], m[2], PackedVector3Array([n0, n1, n2]), PackedVector2Array([u0, u1, u2]))
		g.add(v[0], m[0], m[2], PackedVector3Array([n[0], n0, n2]), PackedVector2Array([u[0], u0, u2]), o, s)
		g.add(m[0], v[1], m[1], PackedVector3Array([n0, n[1], n1]), PackedVector2Array([u0, u[1], u1]), o, s)
		g.add(m[2], m[1], v[2], PackedVector3Array([n2, n1, n[2]]), PackedVector2Array([u2, u1, u[2]]), o, s)
		return
	if many == 1:
		var k: int = 0 if m[0] >= 0 else 1 if m[1] >= 0 else 2
		var i: int = (k + 1) % 3
		var j: int = (k + 2) % 3
		var nh: Vector3 = (n[k] + n[i]).normalized()
		var uh: Vector2 = (u[k] + u[i]) / 2.0
		g.put(t, v[k], m[k], v[j], PackedVector3Array([n[k], nh, n[j]]), PackedVector2Array([u[k], uh, u[j]]))
		g.add(m[k], v[i], v[j], PackedVector3Array([nh, n[i], n[j]]), PackedVector2Array([uh, u[i], u[j]]), o, s)
		return
	var w: int = 0 if m[0] < 0 else 1 if m[1] < 0 else 2 # from corner w to corner x is the whole edge
	var x: int = (w + 1) % 3
	var y: int = (w + 2) % 3
	var na: Vector3 = (n[x] + n[y]).normalized()
	var nb: Vector3 = (n[y] + n[w]).normalized()
	var ua: Vector2 = (u[x] + u[y]) / 2.0
	var ub: Vector2 = (u[y] + u[w]) / 2.0
	g.put(t, m[x], v[y], m[y], PackedVector3Array([na, n[y], nb]), PackedVector2Array([ua, u[y], ub]))
	if g.points[v[w]].distance_squared_to(g.points[m[x]]) < g.points[v[x]].distance_squared_to(g.points[m[y]]):
		g.add(v[w], v[x], m[x], PackedVector3Array([n[w], n[x], na]), PackedVector2Array([u[w], u[x], ua]), o, s)
		g.add(v[w], m[x], m[y], PackedVector3Array([n[w], na, nb]), PackedVector2Array([u[w], ua, ub]), o, s)
	else:
		g.add(v[w], v[x], m[y], PackedVector3Array([n[w], n[x], nb]), PackedVector2Array([u[w], u[x], ub]), o, s)
		g.add(v[x], m[x], m[y], PackedVector3Array([n[x], na, nb]), PackedVector2Array([u[x], ua, ub]), o, s)


## Needles make light and dirt run in streaks: inside a plane face the longer diagonal gives way to the shorter one, as long as that mends anything.
static func _relax(g: _Body, passes: int) -> void:
	for turn: int in passes:
		var n: int = g.triangles()
		var pairs: Dictionary[int, int] = {} # an edge: the corner it was first met at, or how many pairs there were, below nought
		var ones: PackedInt32Array = PackedInt32Array()
		var others: PackedInt32Array = PackedInt32Array()
		for c: int in n * 3:
			var key: int = _key(g.corners[c], g.corners[c - 2 if c % 3 == 2 else c + 1])
			var met: int = pairs.get(key, _NONE)
			if met == _NONE:
				pairs[key] = c
			elif met >= 0:
				var _grown: bool = ones.append(met)
				_grown = others.append(c)
				pairs[key] = -ones.size()
			else:
				others[-met - 1] = -1 # three meet there
		var done: PackedByteArray = PackedByteArray()
		var _sized: int = done.resize(n)
		var turned: bool = false
		var met_first: PackedInt64Array = PackedInt64Array() # in the order in which the edges were first met, as the studio takes them
		for q: int in ones.size():
			if others[q] >= 0:
				var _grown: bool = met_first.append(ones[q] << 32 | others[q])
		met_first.sort()
		for both: int in met_first:
			var ia: int = both >> 32
			var jb: int = both & 0xffffffff
			var t: int = floori(ia / 3.0)
			var u: int = floori(jb / 3.0)
			if done[t] or done[u] or g.own[t] != g.own[u] or g.strip[t] != g.strip[u]:
				continue
			var ib: int = ia - 2 if ia % 3 == 2 else ia + 1
			var ic: int = ib - 2 if ib % 3 == 2 else ib + 1
			var ja: int = jb - 2 if jb % 3 == 2 else jb + 1
			var jd: int = ja - 2 if ja % 3 == 2 else ja + 1
			var c: int = g.corners[ic]
			var d: int = g.corners[jd]
			if c == d or g.corners[jb] != g.corners[ib]:
				continue
			var a_: Vector3 = g.points[g.corners[ia]]
			var b_: Vector3 = g.points[g.corners[ib]]
			var c_: Vector3 = g.points[c]
			var d_: Vector3 = g.points[d]
			if (a_ - c_).angle_to(b_ - c_) + (a_ - d_).angle_to(b_ - d_) < PI + 1e-3:
				continue
			var looks: Vector3 = _normal(g, t).normalized()
			if looks.dot(_normal(g, u).normalized()) < 0.9995 or not g.normals[ia].is_equal_approx(g.normals[ja]) or not g.normals[ib].is_equal_approx(g.normals[jb]):
				continue
			if g.uvs[ia].distance_to(g.uvs[ja]) > 1e-3 or g.uvs[ib].distance_to(g.uvs[jb]) > 1e-3:
				continue
			if (d_ - a_).cross(c_ - a_).dot(looks) <= 1e-9 or (b_ - d_).cross(c_ - d_).dot(looks) <= 1e-9 or pairs.has(_key(c, d)):
				continue # the quad must bulge at both ends
			var a: int = g.corners[ia]
			var b: int = g.corners[ib]
			var na: Vector3 = g.normals[ia]
			var nb: Vector3 = g.normals[ib]
			var nc: Vector3 = g.normals[ic]
			var nd: Vector3 = g.normals[jd]
			var ua: Vector2 = g.uvs[ia]
			var ub: Vector2 = g.uvs[ib]
			var uc: Vector2 = g.uvs[ic]
			var ud: Vector2 = g.uvs[jd]
			g.put(t, a, d, c, PackedVector3Array([na, nd, nc]), PackedVector2Array([ua, ud, uc]))
			g.put(u, d, b, c, PackedVector3Array([nd, nb, nc]), PackedVector2Array([ud, ub, uc]))
			done[t] = 1
			done[u] = 1
			turned = true
		if not turned:
			return


# ---------------------------------------------------------------- takes every free edge off

static func _width(p: Vector3, wide: float, chip: float, slow: float) -> float:
	var s: Vector3 = p * slow * 0.6
	var c: float = _noise(p.x * 17.0 + 5.5, p.y * 17.0, p.z * 17.0)
	var k: float = maxf(0.0, _noise(s.x + 8.3, s.y, s.z + 3.9) * 0.95 + _noise(p.x * 1.9 + 3.1, p.y * 1.9, p.z * 1.9) * 0.42 + _noise(p.x * 5.7, p.y * 5.7 + 7.7, p.z * 5.7) * 0.38 + c * 0.16 - 0.10)
	return wide * (1.0 + 0.35 * c) + chip * minf(1.15, 1.5 * k * k + 0.45 * k)


static func _across(g: _Body, e: _Edge, t: int, v: int) -> int:
	if e.many != 2:
		return -1
	return _corner(g, e.u if e.t == t else e.t, v)


static func _next(g: _Body, c: int) -> _Edge:
	var t: int = floori(c / 3.0) * 3
	return g.by_key[_key(g.corners[c], g.corners[t + (c - t + 2) % 3])]


static func _before(g: _Body, c: int) -> _Edge:
	var t: int = floori(c / 3.0) * 3
	return g.by_key[_key(g.corners[c], g.corners[t + (c - t + 1) % 3])]


## The faces round a point, from sharp edge to sharp edge.
static func _sectors(g: _Body, around: PackedInt32Array, v: int) -> Array[_Sector]:
	var left: Dictionary[int, bool] = {}
	for c: int in around:
		left[c] = true
	var ring: Array[_Sector] = []
	while not left.is_empty():
		var first: int = left.keys()[0]
		var start: int = first
		for guard: int in 64:
			var e: _Edge = _before(g, start)
			if e.sharp or e.many != 2:
				break
			var c: int = _across(g, e, floori(start / 3.0), v)
			if c < 0 or c == first:
				break
			start = c
		var s: _Sector = _Sector.new()
		var now: int = start
		while true:
			var _grown: bool = s.members.append(now)
			var _gone: bool = left.erase(now)
			var e: _Edge = _next(g, now)
			if e.sharp or e.many != 2:
				break
			var d: int = _across(g, e, floori(now / 3.0), v)
			if d < 0 or d == start or s.members.has(d):
				break
			now = d
		var _gone_too: bool = left.erase(first)
		s.from = _before(g, start)
		s.to = _next(g, now)
		s.from_t = floori(start / 3.0)
		s.to_t = floori(now / 3.0)
		s.at = v
		ring.append(s)
	return ring


## Which way an edge runs from the point v, and which way lies inside the face t beside it.
static func _inward(g: _Body, e: _Edge, t: int, v: int, n: Vector3) -> Array[Vector3]:
	var other: int = e.b if e.a == v else e.a
	var d: Vector3 = (g.points[other] - g.points[v]).normalized()
	var m: Vector3 = n.cross(d)
	var third: int = g.corners[t * 3] + g.corners[t * 3 + 1] + g.corners[t * 3 + 2] - v - other
	return [d, m if m.dot(g.points[third] - g.points[v]) >= 0.0 else -m]


func _round_off(g: _Body, chip: float, slow: float, old: bool) -> void:
	var n: int = g.triangles()
	var looks: PackedVector3Array = PackedVector3Array()
	var _grown: bool = false
	for t: int in n:
		_grown = looks.append(_normal(g, t).normalized())
	var around: Dictionary[int, PackedInt32Array] = {}
	for e: _Edge in g.edges:
		if e.free:
			around[e.a] = PackedInt32Array()
			around[e.b] = PackedInt32Array()
	if around.is_empty():
		return
	for c: int in g.corners.size():
		if around.has(g.corners[c]):
			var list: PackedInt32Array = around[g.corners[c]]
			_grown = list.append(c)
			around[g.corners[c]] = list
	var sharp: Dictionary[int, int] = {}
	for e: _Edge in g.edges:
		if e.sharp:
			sharp[e.a] = sharp.get(e.a, 0) + 1
			sharp[e.b] = sharp.get(e.b, 0) + 1
	var places: PackedVector3Array = g.points.duplicate()
	var was: PackedInt32Array = g.corners.duplicate()
	var uv_was: PackedVector2Array = g.uvs.duplicate()
	var rings: Array[Array] = []
	var broken: Dictionary[int, float] = {}
	var goes: Dictionary[int, int] = {} # where a corner goes: kept until all are known, for the sectors read the old numbers
	for v: int in around:
		var at: Vector3 = g.points[v]
		var least: float = INF
		for c: int in around[v]:
			for e: _Edge in [_next(g, c), _before(g, c)]:
				if e.sharp or e.border:
					least = minf(least, g.points[e.a].distance_to(g.points[e.b]))
		var w: float = minf(_width(at, g.wide, chip, slow) if old else g.wide, g.least * 0.42)
		broken[v] = clampf(w / g.wide - 1.5, 0.0, 1.0)
		var ring: Array[_Sector] = _sectors(g, around[v], v)
		var steep: float = 1.0 # a shallow edge must go back further to lose as much of its depth
		for s: _Sector in ring:
			if s.from.free:
				steep = minf(steep, sqrt(maxf(0.02, (1.0 - looks[s.from.t].dot(looks[s.from.u])) / 2.0)) / 0.707)
		if w > g.wide * 1.6:
			w = minf(w / maxf(0.36, steep), maxf(w, least * 0.6))
		for s: _Sector in ring:
			var a: Array[Vector3] = _inward(g, s.from, s.from_t, v, looks[s.from_t])
			var b: Array[Vector3] = _inward(g, s.to, s.to_t, v, looks[s.to_t])
			var a_still: bool = not s.from.sharp and s.from.many == 2
			var b_still: bool = not s.to.sharp and s.to.many == 2
			var d: Vector3 = Vector3.ZERO
			if s.from == s.to or (a_still and b_still):
				pass
			elif s.from.free and s.to.free:
				var k: float = a[1].dot(b[1])
				d = (a[1] + b[1]) * (w / 2.0 if k > 0.985 else w / maxf(0.35, 1.0 + k))
			elif s.from.free:
				d = a[1] * w if b_still else b[0] * minf(w, g.points[s.to.a].distance_to(g.points[s.to.b]) * 0.45)
			elif s.to.free:
				d = b[1] * w if a_still else a[0] * minf(w, g.points[s.from.a].distance_to(g.points[s.from.b]) * 0.45)
			if d.length() >= 1e-6:
				s.at = places.size()
				s.moved = true
				_grown = places.append(at + d)
				for c: int in s.members: # its texture follows the corner where it goes
					var t: int = floori(c / 3.0) * 3
					var e1: Vector3 = g.points[was[t + 1]] - g.points[was[t]]
					var e2: Vector3 = g.points[was[t + 2]] - g.points[was[t]]
					var aa: float = e1.dot(e1)
					var ab: float = e1.dot(e2)
					var bb: float = e2.dot(e2)
					var det: float = aa * bb - ab * ab
					if is_zero_approx(det):
						det = 1.0
					var x: float = d.dot(e1)
					var y: float = d.dot(e2)
					g.uvs[c] += (x * bb - y * ab) / det * (uv_was[t + 1] - uv_was[t]) + (y * aa - x * ab) / det * (uv_was[t + 2] - uv_was[t])
					goes[c] = s.at
			g.broken[s.at] = broken[v]
		rings.append(ring)
	for c: int in goes:
		g.corners[c] = goes[c]
	_strips(g, places, was, uv_was, broken, sharp, old)
	_caps(g, rings)
	g.points = places


## A new face along each edge, in the picture of one side. Where the edge is broken a row of points in its middle lies deeper.
static func _strips(g: _Body, places: PackedVector3Array, was: PackedInt32Array, uv_was: PackedVector2Array, broken: Dictionary[int, float], sharp: Dictionary[int, int], old: bool) -> void:
	var mids: Dictionary[int, int] = {}
	for e: _Edge in g.edges:
		if not e.free:
			continue
		var c: PackedInt32Array = PackedInt32Array()
		for q: Vector2i in [Vector2i(e.t, e.a), Vector2i(e.t, e.b), Vector2i(e.u, e.a), Vector2i(e.u, e.b)]:
			for k: int in 3:
				if was[q.x * 3 + k] == q.y:
					var _grown: bool = c.append(q.x * 3 + k)
					break
		if c.size() < 4:
			continue
		var p: int = g.corners[c[0]]
		var q: int = g.corners[c[1]]
		var r: int = g.corners[c[2]]
		var s: int = g.corners[c[3]]
		for v: int in [p, q, r, s]:
			g.on_edge[v] = true
		var from_t: bool = g.own[e.t] <= g.own[e.u]
		var own: int = g.own[e.t] if from_t else g.own[e.u]
		var u: PackedVector2Array = PackedVector2Array([g.uvs[c[0]], g.uvs[c[1]], g.uvs[c[2]], g.uvs[c[3]]])
		for k: int in 2: # the picture runs on from the one side all along
			var near: int = k if from_t else k + 2
			var far: int = k + 2 if from_t else k
			var stood: Vector3 = g.points[e.a if k == 0 else e.b]
			var gone: float = places[g.corners[c[near]]].distance_to(stood)
			var share: float = places[g.corners[c[near]]].distance_to(places[g.corners[c[far]]]) / (gone if gone > 0.0 else 1.0)
			u[far] = u[near] + (uv_was[c[near]] - u[near]) * share
		var n: PackedVector3Array = PackedVector3Array([g.normals[c[0]], g.normals[c[1]], g.normals[c[2]], g.normals[c[3]]])
		var m1: int = -1
		var m2: int = -1
		if old:
			m1 = -1 if sharp.get(e.a, 0) > 2 else _mid(g, places, mids, broken, e.a, p, r)
			m2 = -1 if sharp.get(e.b, 0) > 2 else _mid(g, places, mids, broken, e.b, q, s)
		var h1: Vector3 = (n[0] + n[2]).normalized()
		var h2: Vector3 = (n[1] + n[3]).normalized()
		var w1: Vector2 = (u[0] + u[2]) / 2.0
		var w2: Vector2 = (u[1] + u[3]) / 2.0
		if m1 >= 0 and m2 >= 0:
			g.add(q, p, m1, PackedVector3Array([n[1], n[0], h1]), PackedVector2Array([u[1], u[0], w1]), own, true)
			g.add(q, m1, m2, PackedVector3Array([n[1], h1, h2]), PackedVector2Array([u[1], w1, w2]), own, true)
			g.add(m2, m1, r, PackedVector3Array([h2, h1, n[2]]), PackedVector2Array([w2, w1, u[2]]), own, true)
			g.add(m2, r, s, PackedVector3Array([h2, n[2], n[3]]), PackedVector2Array([w2, u[2], u[3]]), own, true)
		elif m1 >= 0:
			g.add(q, p, m1, PackedVector3Array([n[1], n[0], h1]), PackedVector2Array([u[1], u[0], w1]), own, true)
			g.add(q, m1, s, PackedVector3Array([n[1], h1, n[3]]), PackedVector2Array([u[1], w1, u[3]]), own, true)
			g.add(m1, r, s, PackedVector3Array([h1, n[2], n[3]]), PackedVector2Array([w1, u[2], u[3]]), own, true)
		elif m2 >= 0:
			g.add(q, p, m2, PackedVector3Array([n[1], n[0], h2]), PackedVector2Array([u[1], u[0], w2]), own, true)
			g.add(p, r, m2, PackedVector3Array([n[0], n[2], h2]), PackedVector2Array([u[0], u[2], w2]), own, true)
			g.add(m2, r, s, PackedVector3Array([h2, n[2], n[3]]), PackedVector2Array([w2, u[2], u[3]]), own, true)
		else:
			g.add(q, p, r, PackedVector3Array([n[1], n[0], n[2]]), PackedVector2Array([u[1], u[0], u[2]]), own, true)
			g.add(q, r, s, PackedVector3Array([n[1], n[2], n[3]]), PackedVector2Array([u[1], u[2], u[3]]), own, true)


static func _mid(g: _Body, places: PackedVector3Array, mids: Dictionary[int, int], broken: Dictionary[int, float], v: int, x: int, y: int) -> int:
	if mids.has(v):
		return mids[v]
	var at: Vector3 = g.points[v]
	var half: Vector3 = (places[x] + places[y]) / 2.0
	var k: int = places.size()
	var _grown: bool = places.append(half + (at - half) * (0.42 - 0.5 * maxf(0.0, _noise(at.x * 9.0 + 2.2, at.y * 9.0, at.z * 9.0)) - 0.18 * _noise(at.x * 23.0, at.y * 23.0 + 1.3, at.z * 23.0)))
	mids[v] = k
	g.stood[k] = at
	g.broken[k] = broken[v]
	g.on_edge[k] = true
	return k


## The corner that is left open where three edges and more meet.
static func _caps(g: _Body, rings: Array[Array]) -> void:
	for all: Array in rings:
		var ring: Array[_Sector] = []
		ring.assign(all)
		if ring.size() < 3:
			continue
		var order: Array[_Sector] = [ring.pop_front()]
		var found: bool = true
		while found:
			found = false
			for s: _Sector in ring:
				if s.from == order[-1].to:
					order.append(s)
					ring.erase(s)
					found = true
					break
		if order.size() < 3:
			continue
		for s: _Sector in order:
			g.on_edge[s.at] = true
		for k: int in range(1, order.size() - 1):
			var c: PackedInt32Array = PackedInt32Array([order[0].members[0], order[k].members[0], order[k + 1].members[0]])
			g.add(order[0].at, order[k].at, order[k + 1].at, PackedVector3Array([g.normals[c[0]], g.normals[c[1]], g.normals[c[2]]]), PackedVector2Array([g.uvs[c[0]], g.uvs[c[1]], g.uvs[c[2]]]), g.own[floori(c[0] / 3.0)], true)


## First the edges: the greatest parts first, as long as there is room.
func _take_edges(by: Array[_Job], buckets: Array[ObjectMesher.Bucket], room: float) -> float:
	for j: _Job in by:
		var g: _Body = _gathered(buckets, j.spans)
		if j.many:
			var raw: int = g.triangles()
			_knit(g)
			if g.triangles() - raw > maxf(0.0, room):
				g = _gathered(buckets, j.spans) # there is no room for that
			room -= g.triangles() - raw
		_creases(g)
		g.carried = g.carried or j.many
		g.wide = j.wear.round_by
		j.body = g
		var before: int = g.triangles()
		var old: bool = j.wear.chip > 0.0
		var free: int = 0
		var run: float = 0.0
		for e: _Edge in g.edges:
			if e.free:
				free += 1
				run += g.points[e.a].distance_to(g.points[e.b])
		if free == 0 or g.wide <= 0.0 or _level == 2 or (_level == 1 and not (old and j.size > 4.0)) or room < free * (6 if old else 4):
			continue
		var whole: _Body = g.copy_of()
		var coarse: float = 1.0
		for go: int in 3:
			var thin: float = INF # thin things keep their body: never more than two fifths of the thinnest side
			for e: _Edge in g.edges:
				if e.sharp or e.border:
					thin = minf(thin, g.points[e.a].distance_to(g.points[e.b]))
			if old:
				var only: Dictionary[int, bool] = {}
				for e: _Edge in g.edges:
					if e.free:
						only[_key(e.a, e.b)] = true
				_split(g, coarse * maxf(maxf(0.45 if _level > 0 else 0.10, minf(0.5, j.size / 40.0)), run * 8.0 / (room * 0.5)), only, 8, before + room * 0.3)
				_creases(g)
			g.least = thin
			var box: Vector3 = j.hi - j.lo
			var across: float = minf(box.x, minf(box.y, box.z))
			var slight: float = clampf(across / 0.8, 0.25, 1.0) # a thin body loses little pieces
			var great: float = clampf(minf(j.size / 4.5, across / 1.5), 1.0, 3.2) # what breaks off a great body is greater: here a third of its edges is gone, there they stand
			_round_off(g, j.wear.chip * great * slight, 1.1 / great, old)
			if g.triangles() - before <= room:
				break
			g = whole.copy_of() # too much: coarser, and at last as it was
			_creases(g)
			j.body = g
			coarse *= 2.2
			if not old:
				break
		room -= g.triangles() - before
	return room


## Then broad old faces, with what room there is: so fine that it just fills it.
func _cut_faces(by: Array[_Job], room: float) -> void:
	if _level > 1:
		return
	var area: float = 0.0
	for j: _Job in by:
		if j.wear.uneven > 0.0 or j.wear.masks:
			for t: int in j.body.triangles():
				j.body.area += _normal(j.body, t).length() / 2.0
			area += j.body.area
	if area <= 0.0 or room <= 60.0:
		return
	var cell: float = minf(1.4, maxf(0.5 if _level > 0 else 0.09, sqrt(4.6 * area / room)))
	for j: _Job in by:
		if not (j.wear.uneven > 0.0 or j.wear.masks):
			continue
		var now: int = j.body.triangles()
		var share: float = maxf(0.0, room) * maxf(j.body.area / area, 0.02) * 1.25
		_relax(j.body, 5)
		var own: float = minf(maxf(cell, minf(0.9 if _level > 0 else 0.35, j.size / 24.0)), 1.4) # no finer than the eye asks of so great a body: the game shows thousands at once
		_split(j.body, own, {}, mini(6, ceili(log(maxf(1.0, j.size / own)) / log(2.0)) + 1), now + minf(share, room))
		_relax(j.body, 3)
		room -= j.body.triangles() - now


# ---------------------------------------------------------------- and everything into its bucket

func _set_down(jobs: Array[_Job], by: Array[_Job], buckets: Array[ObjectMesher.Bucket], made: Array[ObjectMesher.Bucket], wears: Array[Wear], object_seed: int) -> void:
	var lead: float = 0.0
	for j: _Job in by:
		if j.wear.uneven > 0.0 and (j.many or j.size > 2.0):
			lead = j.wear.uneven
			break
	# how far each point of the old bodies has gone, worked out on all threads at once
	var places: PackedVector3Array = PackedVector3Array()
	var stands: Dictionary[_Job, int] = {}
	for j: _Job in by:
		if j.wear.uneven > 0.0 and _level < 2:
			stands[j] = places.size()
			places.append_array(j.body.points)
	var far: Array = _spread_out(places.size(), func(from: int, to: int) -> PackedVector3Array:
		var out: PackedVector3Array = PackedVector3Array()
		var at: int = 0
		var amount: float = 0.0
		var owners: Array[_Job] = stands.keys()
		for v: int in range(from, to):
			while at < owners.size() and stands[owners[at]] <= v:
				amount = owners[at].wear.uneven
				at += 1
			var _grown: bool = out.append(Vector3.ZERO if _grounded and places[v].y < 0.004 else _bend(amount, places[v]))
		return out)
	var gone: PackedVector3Array = PackedVector3Array()
	for part: PackedVector3Array in far:
		gone.append_array(part)
	var asked: _Asked = _Asked.new()
	for j: _Job in jobs:
		if j.as_is:
			continue
		var g: _Body = j.body
		j.still = g.points
		if stands.has(j):
			j.still = g.points.duplicate()
			var first: int = stands[j]
			for v: int in g.points.size():
				g.points[v] += gone[first + v]
			_lean(g, j.still)
		elif j.wear.uneven <= 0.0 and lead > 0.0 and j.size < 4.0 and _level < 2 and not g.points.is_empty(): # light things that hang on an old wall move with it
			var middle: Vector3 = Vector3.ZERO
			for p: Vector3 in g.points:
				middle += p / g.points.size()
			var to: Vector3 = _bend(lead, middle)
			for v: int in g.points.size():
				g.points[v] += to
			j.still = g.points
		if j.wear.chip > 0.0 and not g.broken.is_empty():
			_break_up(g)
		if j.wear.masks:
			_ask(j, asked)
	var seen: Array = _spread_out(asked.places.size(), func(from: int, to: int) -> PackedVector2Array:
		var out: PackedVector2Array = PackedVector2Array()
		for q: int in range(from, to):
			var _grown: bool = out.append(_look(asked.places[q], asked.ways[q]))
		return out)
	for part: PackedVector2Array in seen:
		asked.told.append_array(part)
	var crown: AABB = _crown_of(jobs, buckets, wears)
	for j: _Job in jobs:
		if j.as_is:
			for s: ObjectMesher.Span in j.spans:
				_copied(buckets[s.bucket], made[s.bucket], s, wears[s.bucket], crown)
			continue
		var mine: float = 0.5 if j.body.carried else _chance(j.spans[0].part * 7 + 1, j.spans[0].copy + 3, object_seed)
		_laid_down(j, j.body, asked, made, mine)


## What `work` gives for each stretch of 0 to `many`, one after the other, worked out on all threads.
static func _spread_out(many: int, work: Callable) -> Array:
	var stretches: int = clampi(ceili(many / 256.0), 1, OS.get_processor_count() * 4)
	var out: Array = []
	var _sized: int = out.resize(stretches)
	var one: Callable = func(k: int) -> void: out[k] = work.call(floori(many * k / float(stretches)), floori(many * (k + 1) / float(stretches)))
	if stretches == 1:
		one.call(0)
	else:
		WorkerThreadPool.wait_for_group_task_completion(WorkerThreadPool.add_group_task(one, stretches, -1, true, "finish of an object"))
	return out


## Which way a corner looks, coarsely: the light of a point is asked for once for each.
static func _side(v: int, n: Vector3) -> Vector4i:
	return Vector4i(v, floori(n.x * 2.0 + 0.5), floori(n.y * 2.0 + 0.5), floori(n.z * 2.0 + 0.5))


static func _ask(j: _Job, asked: _Asked) -> void:
	var g: _Body = j.body
	for c: int in g.corners.size():
		var v: int = g.corners[c]
		var side: Vector4i = _side(v, g.normals[c])
		if not j.lights.has(side):
			j.lights[side] = asked.places.size()
			var stood: Vector3 = g.stood.get(v, j.still[v])
			var _grown: bool = asked.places.append(stood)
			_grown = asked.ways.append(g.normals[c])


## Where the surface was moved, the way it looks leans with it: every face adds how far it has turned.
static func _lean(g: _Body, still: PackedVector3Array) -> void:
	var sum: Dictionary[Vector4i, Vector3] = {}
	var weight: Dictionary[Vector4i, float] = {}
	var keys: Array[Vector4i] = []
	for t: int in g.triangles():
		var a: Vector3 = still[g.corners[t * 3]]
		var was: Vector3 = (still[g.corners[t * 3 + 1]] - a).cross(still[g.corners[t * 3 + 2]] - a)
		var size: float = was.length()
		var turned: Vector3 = (_normal(g, t).normalized() - was / maxf(size, 1e-12)) * size
		for k: int in 3:
			var n: Vector3 = g.normals[t * 3 + k]
			var key: Vector4i = Vector4i(g.corners[t * 3 + k], roundi(n.x * 50.0), roundi(n.y * 50.0), roundi(n.z * 50.0))
			sum[key] = sum.get(key, Vector3.ZERO) + turned
			weight[key] = weight.get(key, 0.0) + size
			keys.append(key)
	for c: int in keys.size():
		g.normals[c] = (g.normals[c] + sum[keys[c]] / maxf(weight[keys[c]], 1e-12)).normalized()


## A break is as it lies: its faces look their own way; a rounded edge looks the way of both its neighbours.
static func _break_up(g: _Body) -> void:
	var sum: Dictionary[int, Vector3] = {}
	for t: int in g.triangles():
		if g.strip[t]:
			var n: Vector3 = _normal(g, t)
			for k: int in 3:
				var v: int = g.corners[t * 3 + k]
				sum[v] = sum.get(v, Vector3.ZERO) + n
	for t: int in g.triangles():
		if g.strip[t]:
			for k: int in 3:
				var v: int = g.corners[t * 3 + k]
				var b: float = g.broken.get(v, 0.0)
				if b > 0.0:
					g.normals[t * 3 + k] = (g.normals[t * 3 + k] * (1.0 - b) + sum[v].normalized() * b).normalized()


func _laid_down(j: _Job, g: _Body, asked: _Asked, made: Array[ObjectMesher.Bucket], mine: float) -> void:
	var laid: Dictionary[Array, int] = {}
	var _grown: bool = false
	for t: int in g.triangles():
		var which: int = j.spans[g.own[t]].bucket
		var b: ObjectMesher.Bucket = made[which]
		var strip: bool = g.strip[t] != 0
		var first: int = b.position.size()
		var three: PackedInt32Array = PackedInt32Array([0, 0, 0])
		for k: int in 3:
			var c: int = t * 3 + k
			var v: int = g.corners[c]
			var n: Vector3 = g.normals[c]
			var u: Vector2 = g.uvs[c]
			var key: Array = [v, which, strip, Vector3i((n * 700.0).round()), Vector2i((u * 8000.0).round())]
			var at: int = laid.get(key, -1)
			if at < 0:
				at = b.position.size()
				laid[key] = at
				var light: Vector2 = asked.told[j.lights[_side(v, n)]] if j.wear.masks else Vector2.ONE
				_grown = b.position.append(g.points[v])
				_grown = b.normal.append(n)
				_grown = b.uv.append(u)
				_grown = b.colour.append(Color(light.x, 0.35 + 0.65 * _share_broken(g, v) if strip and g.on_edge.has(v) else 0.0, light.y, mine))
			three[k] = at
		b.index.append_array(PackedInt32Array([three[0], three[2], three[1]]))
		# the way of u over the face, for the relief: a corner keeps the first it is given
		if b.position.size() > first:
			var way: Vector4 = _way(b, three[0], three[1], three[2])
			while b.tangent.size() < b.position.size():
				_grown = b.tangent.append(ObjectMesher.square_to(way, b.normal[b.tangent.size()]))


static func _way(b: ObjectMesher.Bucket, i: int, j: int, k: int) -> Vector4:
	var e: Vector3 = b.position[j] - b.position[i]
	var f: Vector3 = b.position[k] - b.position[i]
	var p: Vector2 = b.uv[j] - b.uv[i]
	var q: Vector2 = b.uv[k] - b.uv[i]
	var det: float = p.x * q.y - q.x * p.y
	if absf(det) < 1e-14:
		return Vector4(1.0, 0.0, 0.0, 1.0)
	var t: Vector3 = (e * q.y - f * p.y) / det
	var down: Vector3 = (f * p.x - e * q.x) / det # v runs downwards in Godot, a relief upwards
	return Vector4(t.x, t.y, t.z, -1.0 if e.cross(f).cross(t).dot(down) > 0.0 else 1.0)


## A break is bare, a rounded edge only rubbed.
static func _share_broken(g: _Body, v: int) -> float:
	return g.broken.get(v, 0.0)


## How open a point is, and how much sky stands over it.
func _look(p: Vector3, n: Vector3) -> Vector2:
	var at: Vector3 = p + n * 0.02
	var a: Vector3 = (Vector3(-n.z, 0.0, n.x) if absf(n.y) < 0.9 else Vector3(0.0, n.z, -n.y)).normalized()
	var b: Vector3 = n.cross(a)
	var open: int = 0
	for s: Vector4 in _spread:
		var d: Vector3 = a * s.x + b * s.y + n * s.z
		if not (_grounded and d.y < 0.0 and at.y + d.y * s.w < 0.0) and not _blocked(at, d, s.w):
			open += 1
	var seen: int = 0
	for d: Vector3 in _sky:
		if not _blocked(at + n * 0.03 + Vector3(0.0, 0.01, 0.0), d + Vector3(n.x * 0.25, 0.0, n.z * 0.25), 7.0):
			seen += 1
	return Vector2(open / 16.0, seen / 6.0)


## All leaves of an object together: the room they fill.
static func _crown_of(jobs: Array[_Job], buckets: Array[ObjectMesher.Bucket], wears: Array[Wear]) -> AABB:
	var box: AABB = AABB()
	var first: bool = true
	for j: _Job in jobs:
		if not j.as_is:
			continue
		for s: ObjectMesher.Span in j.spans:
			if not wears[s.bucket].crown:
				continue
			var a: ObjectMesher.Bucket = buckets[s.bucket]
			for i: int in range(s.from, s.to):
				var p: Vector3 = a.position[a.index[i]]
				if first:
					box = AABB(p, Vector3.ZERO)
					first = false
				else:
					box = box.expand(p)
	return box


## Leaves, cushions and pictures as they are; a tuft is lit as the ground it stands on, a crown as one body, or every card of it would show its own side of the sun.
static func _copied(a: ObjectMesher.Bucket, b: ObjectMesher.Bucket, s: ObjectMesher.Span, wear: Wear, crown: AABB) -> void:
	var half: Vector3 = (crown.size * 0.5).max(Vector3(0.02, 0.02, 0.02))
	var middle: Vector3 = crown.get_center()
	var own: Dictionary[int, int] = {}
	var _grown: bool = false
	for i: int in range(s.from, s.to):
		var v: int = a.index[i]
		var at: int = own.get(v, -1)
		if at < 0:
			at = b.position.size()
			own[v] = at
			var n: Vector3 = a.normal[v]
			_grown = b.position.append(a.position[v])
			var shade: Color = ObjectMesher.BARE
			if wear.crown:
				var q: Vector3 = (a.position[v] - middle) / half
				var out: Vector3 = q * q * q
				n = (out + Vector3(0.0, 0.3, 0.0) + n * (0.9 if s.bough else -0.3 if n.dot(out) < 0.0 else 0.3)).normalized() # a bough shows its light and its dark side; a card looks out of the crown whichever way it stands
				var t: float = clampf((maxf(absf(q.x), maxf(q.y if q.y > 0.0 else -0.35 * q.y, absf(q.z))) - 0.3) / 0.65, 0.0, 1.0)
				shade.r = t * t * (3.0 - 2.0 * t) * (0.8 + 0.1 * (q.y + 1.0))
			elif wear.soft:
				n = Vector3(n.x * 0.3, 1.0, n.z * 0.3).normalized()
			_grown = b.normal.append(n)
			_grown = b.uv.append(a.uv[v])
			_grown = b.tangent.append(a.tangent[v])
			_grown = b.colour.append(shade)
		_grown = b.index.append(at)
