class_name ObjectMesher
extends RefCounted
## Turns the plain parts of a recipe into triangles: studio/js/mesh.js in GDScript, triangle for triangle.
##
## Texture coordinates are metres, u along the grain; v runs down, as Godot's pictures do. Triangles run clockwise, Godot's front.
## GDScript is slow at single vertices and quick at whole arrays: a form is drawn once about its own origin, and every copy of it is laid
## down with one native turn and shift. A mesher that is kept remembers its forms, so that dragging a handle draws again only what changed.

const _SIDES: Array[StringName] = [&"left", &"right", &"bottom", &"top", &"back", &"front"]
const _LABEL: StringName = &"label"
## The masks of a corner that has not been finished: open, no edge, under the sky.
const BARE: Color = Color(1.0, 0.0, 1.0, 0.5)


## Triangles that share one material and move together. Its number arrays are what [ArrayMesh] takes.
class Bucket extends RefCounted:
	var material: StringName
	var picture: StringName
	var double: bool
	## The moving thing it belongs to, or nothing, and which one of them.
	var moves: StringName
	var which: int
	var position: PackedVector3Array = PackedVector3Array()
	var normal: PackedVector3Array = PackedVector3Array()
	var uv: PackedVector2Array = PackedVector2Array()
	## x, y, z along u, and the way of the binormal: a normal map needs it.
	var tangent: PackedVector4Array = PackedVector4Array()
	var index: PackedInt32Array = PackedInt32Array()
	## Openness, edge, sky and a number of its own, for the layered shader; empty until [ObjectFinisher] has been at it.
	var colour: PackedColorArray = PackedColorArray()

	## One that is empty, of the same material.
	func like() -> Bucket:
		var b: Bucket = Bucket.new()
		b.material = material
		b.picture = picture
		b.double = double
		b.moves = moves
		b.which = which
		return b

	func triangles() -> int:
		return int(index.size() / 3.0)

	func arrays(with_tangents: bool) -> Array:
		var out: Array = []
		var _error: int = out.resize(Mesh.ARRAY_MAX)
		out[Mesh.ARRAY_VERTEX] = position
		out[Mesh.ARRAY_NORMAL] = normal
		out[Mesh.ARRAY_TEX_UV] = uv
		out[Mesh.ARRAY_INDEX] = index
		if with_tangents:
			out[Mesh.ARRAY_TANGENT] = tangent.to_byte_array().to_float32_array()
		if colour.is_empty():
			var bare: PackedColorArray = PackedColorArray()
			var _sized: int = bare.resize(position.size())
			bare.fill(BARE)
			out[Mesh.ARRAY_COLOR] = bare
		else:
			out[Mesh.ARRAY_COLOR] = colour
		return out


## Which triangles are whose part: indices `from` to `to` of a bucket.
class Span extends RefCounted:
	var part: int
	var copy: int
	## Leaves and cushions: the finish leaves them alone.
	var as_is: bool
	## A net of leaves: it has a light side and a dark one of its own.
	var bough: bool
	## It goes on from the span before: one part of several materials.
	var more: bool
	var bucket: int
	var from: int
	var to: int


## A net of leaves: many faces of one cut-out picture, whose backs the recipe leaves out. Like a card it is seen from both sides, and is not worn.
static func is_leafy(c: ObjectRecipe.Common) -> bool:
	return c.shape == &"shell" and not c.picture.is_empty() and not String(c.picture).begins_with("carved_") and c.hide.has("back")


## A form's triangles about its own origin, for one of its materials. `role`: nothing for the part's own, else a side or "label".
class _Skin extends RefCounted:
	var role: StringName
	var position: PackedVector3Array
	var normal: PackedVector3Array
	var uv: PackedVector2Array
	var tangent: PackedVector4Array
	var index: PackedInt32Array


class _Kept extends RefCounted:
	var form: ObjectRecipe.Form
	var level: int
	var skins: Array[_Skin]


## What `flat` gives, with the places of its rings: the outline first, then its holes.
class _Rings extends RefCounted:
	var points: PackedFloat64Array = PackedFloat64Array()
	var from: Array[int] = [0]


var _forms: Dictionary[int, _Kept] = {}
var _skins: Array[_Skin] = []
var _role: StringName = &""
# The skin being drawn: longer than needed, `_n` vertices and `_m` indices of it used.
var _p: PackedVector3Array = PackedVector3Array()
var _q: PackedVector3Array = PackedVector3Array()
var _t: PackedVector2Array = PackedVector2Array()
var _g: PackedVector4Array = PackedVector4Array()
var _i: PackedInt32Array = PackedInt32Array()
var _n: int = 0
var _m: int = 0
# A box whose foot is narrower than its top, and half its size.
var _foot: float = 1.0
var _half: Vector3 = Vector3.ZERO
# Prisms of one outline share its cut.
var _cut_of: PackedFloat64Array = PackedFloat64Array()
var _cut_made: PackedInt32Array = PackedInt32Array()


## Every triangle of `parts` at `level`, by material and by what moves together. `each`: how many of each moving thing there are.
## `spans`, where given, is told which triangles are whose part ([ObjectFinisher] asks for that).
func fill(parts: Array[ObjectRecipe.Part], level: int, each: Dictionary[StringName, int] = {}, spans: Variant = null) -> Array[Bucket]:
	var out: Array[Bucket] = []
	var told: Array[Span] = []
	var number: Dictionary[Bucket, int] = {}
	var groups: Dictionary[String, Dictionary] = {}
	var group: Dictionary = {}
	var last: ObjectRecipe.Common = null
	var last_which: int = -1
	for p: ObjectRecipe.Part in parts:
		var c: ObjectRecipe.Common = p.common
		if level < c.levels[0] or level > c.levels[1]:
			continue
		var which: int = 0
		if c.moves:
			var many: int = each.get(c.moves, 1)
			which = floori(p.copy * many / float(c.of))
		var leafy: bool = is_leafy(c)
		var double: bool = leafy or c.shape == &"card" or (c.shape == &"sheet" and level == 2)
		if c != last or which != last_which:
			var tail: String = "%s|%d|%s|%d" % [c.picture, int(double), c.moves, which]
			if not groups.has(tail):
				groups[tail] = {}
			group = groups[tail]
			last = c
			last_which = which
		var basis: Basis = Basis.IDENTITY
		var at: Vector3 = Vector3(p.at[0], p.at[1], p.at[2])
		var is_turned: bool = p.turn[0] != 0.0 or p.turn[1] != 0.0 or p.turn[2] != 0.0
		if is_turned:
			var r: PackedFloat64Array = ObjectRecipe.turning(p.turn)
			basis = Basis(Vector3(r[0], r[3], r[6]), Vector3(r[1], r[4], r[7]), Vector3(r[2], r[5], r[8]))
			if c.shape == &"box" or c.shape == &"puff" or c.shape == &"cyl": # those turn about their middle
				var lift: Vector3 = Vector3(0.0, p.form.size[1] / 2.0, 0.0)
				at += lift - basis * lift
		var span: Span = null
		for s: _Skin in _drawn(p, level):
			var material: StringName = p.material if s.role.is_empty() else p.label_material if s.role == _LABEL else c.faces.get(s.role, p.material)
			var b: Bucket = group.get(material)
			if b == null:
				b = Bucket.new()
				b.material = material
				b.picture = c.picture
				b.double = double
				b.moves = c.moves
				b.which = which
				group[material] = b
				number[b] = out.size()
				out.append(b)
			var from: int = b.index.size()
			_lay(s, b, Transform3D(basis, at), is_turned, p)
			if spans == null or b.index.size() == from:
				continue
			if span == null or span.bucket != number[b]:
				var next: Span = Span.new()
				next.part = c.part
				next.copy = p.copy
				next.as_is = leafy or c.shape == &"card" or c.shape == &"puff"
				next.bough = leafy
				next.more = span != null
				next.bucket = number[b]
				next.from = from
				told.append(next)
				span = next
			span.to = b.index.size()
	if spans != null:
		var list: Array[Span] = spans
		list.assign(told)
	return out


## Forgets the forms: when the parts are no longer copies of the same recipe's.
func forget() -> void:
	_forms.clear()


## A part's triangles about its origin, drawn anew only where its form is not the last one of that part.
func _drawn(p: ObjectRecipe.Part, level: int) -> Array[_Skin]:
	var kept: _Kept = _forms.get(p.common.part)
	if kept != null and (kept.form == p.form or kept.form.row == p.form.row) and kept.level == level:
		return kept.skins
	_skins = []
	_role = &""
	_n = 0
	_m = 0
	_foot = 1.0
	match p.common.shape:
		&"box": _box(p, level == 0)
		&"cyl": _cyl(p, level)
		&"ball": _ball(p, level)
		&"puff": _puff(p, level)
		&"prism": _prism(p, level)
		&"lathe": _lathe(p, level)
		&"tube": _tube(p, level)
		&"skin": _body(p, level)
		&"shell": _shell(p, level)
		&"sheet": _sheet(p, level)
		_: _card(p)
	_close()
	kept = _Kept.new()
	kept.form = p.form
	kept.level = level
	kept.skins = _skins
	_forms[p.common.part] = kept
	return _skins


## Lays a form where its part stands.
func _lay(s: _Skin, b: Bucket, place: Transform3D, is_turned: bool, p: ObjectRecipe.Part) -> void:
	var c: ObjectRecipe.Common = p.common
	var first: int = b.position.size()
	var positions: PackedVector3Array = place * s.position
	b.position.append_array(positions)
	var normals: PackedVector3Array = Transform3D(place.basis, Vector3.ZERO) * s.normal if is_turned else s.normal
	b.normal.append_array(normals)
	var own: PackedInt32Array = s.index
	if c.joined: # its texture is taken from where it stands, so that its neighbours carry it on
		own = _join(b, positions, normals, c.grain, s.index, first)
	else:
		if c.fit or c.shape == &"card" or (c.shape == &"shell" and not p.form.points.is_empty()):
			b.uv.append_array(s.uv)
		else: # each piece gets its own cut of the board
			var k: int = c.part * 131 + p.copy
			b.uv.append_array(Transform2D(0.0, Vector2(ObjectFormula.hashed(k, 1) * 3.0, -ObjectFormula.hashed(k, 2) * 3.0)) * s.uv)
		if is_turned:
			var tangents: PackedVector4Array = s.tangent.duplicate()
			for k: int in tangents.size():
				var g: Vector4 = tangents[k]
				var v: Vector3 = place.basis * Vector3(g.x, g.y, g.z)
				tangents[k] = Vector4(v.x, v.y, v.z, g.w)
			b.tangent.append_array(tangents)
		else:
			b.tangent.append_array(s.tangent)
	if first == 0:
		b.index = own.duplicate()
		return
	var indices: PackedInt32Array = own.duplicate()
	for k: int in indices.size():
		indices[k] += first
	b.index.append_array(indices)


## Lays a joined texture on, and gives the triangles, whose corners may be new: a joined texture is laid on from one side for the whole of a
## triangle, so where its corners look different ways it gets corners of its own.
func _join(b: Bucket, positions: PackedVector3Array, normals: PackedVector3Array, grain: StringName, index: PackedInt32Array, first: int) -> PackedInt32Array:
	var sides: PackedByteArray = PackedByteArray()
	var _error: int = sides.resize(positions.size())
	for k: int in positions.size():
		sides[k] = _looks(normals[k], 0.0)
	var out: PackedInt32Array = index.duplicate()
	var laid: PackedByteArray = sides.duplicate()
	for k: int in range(0, index.size() - 2, 3):
		var x: int = index[k]
		var y: int = index[k + 1]
		var z: int = index[k + 2]
		if sides[x] == sides[y] and sides[y] == sides[z]:
			continue
		var n: Vector3 = (positions[y] - positions[x]).cross(positions[z] - positions[x])
		var side: int = _looks(n.normalized(), 1e-3) if n.length_squared() > 1e-20 else sides[x]
		for i: int in 3:
			var old: int = index[k + i]
			if sides[old] != side:
				out[k + i] = b.position.size() - first
				var _full: bool = b.position.append(positions[old])
				_full = b.normal.append(normals[old])
				_full = laid.append(side)
	var from: int = b.uv.size()
	_error = b.uv.resize(from + laid.size())
	_error = b.tangent.resize(from + laid.size())
	var uvs: PackedVector2Array = b.uv
	var tangents: PackedVector4Array = b.tangent
	for k: int in laid.size():
		var q: Vector3 = b.position[first + k]
		var n: Vector3 = b.normal[first + k]
		var u: Vector3 = Vector3.RIGHT
		var v: Vector3 = Vector3.UP
		if laid[k] == 0:
			u = Vector3.UP if grain == &"y" else Vector3.BACK
			v = Vector3.BACK if grain == &"y" else Vector3.UP
		elif laid[k] == 1:
			u = Vector3.BACK if grain == &"z" else Vector3.RIGHT
			v = Vector3.RIGHT if grain == &"z" else Vector3.BACK
		elif grain == &"y":
			u = Vector3.UP
			v = Vector3.RIGHT
		uvs[from + k] = Vector2(q.dot(u), -q.dot(v))
		var t: Vector3 = _along(u, n)
		tangents[from + k] = Vector4(t.x, t.y, t.z, 1.0 if n.cross(u).dot(v) >= 0.0 else -1.0)
	return out


## Which way a face looks most: along x (0), y or z. `even`: how much it may look another way and still count as the first of them.
static func _looks(n: Vector3, even: float) -> int:
	var a: Vector3 = n.abs()
	if a.x + even >= a.y + even and a.x + even >= a.z:
		return 0
	return 1 if a.y + even >= a.z else 2


# ---------------------------------------------------------------- drawing

## Makes room for a form's next triangles.
func _room(vertices: int, triangles: int) -> void:
	if _p.size() < _n + vertices:
		var size: int = maxi(_n + vertices, _p.size() * 2)
		var _error: int = _p.resize(size)
		_error = _q.resize(size)
		_error = _t.resize(size)
		_error = _g.resize(size)
	if _i.size() < _m + triangles * 3:
		var _error: int = _i.resize(maxi(_m + triangles * 3, _i.size() * 2))


## What is drawn next belongs to another material of the part.
func _open(role: StringName) -> void:
	if role != _role:
		_close()
		_role = role


func _close() -> void:
	if _m > 0:
		if _foot != 1.0 and _role != _LABEL:
			_taper()
		var s: _Skin = _Skin.new()
		s.role = _role
		s.position = _p.slice(0, _n)
		s.normal = _q.slice(0, _n)
		s.uv = _t.slice(0, _n)
		s.tangent = _g.slice(0, _n)
		s.index = _i.slice(0, _m)
		_skins.append(s)
	_n = 0
	_m = 0


## A vertex: its place, normal and texture, `t` along u and `way` 1 where normal x t runs along v.
func _put(at: Vector3, n: Vector3, u: float, v: float, t: Vector3, way: float) -> void:
	_p[_n] = at
	_q[_n] = n
	_t[_n] = Vector2(u, -v)
	_g[_n] = Vector4(t.x, t.y, t.z, way)
	_n += 1


func _tri(a: int, b: int, c: int) -> void:
	_i[_m] = a
	_i[_m + 1] = c
	_i[_m + 2] = b
	_m += 3


func _quad(a: int, b: int, c: int, d: int) -> void:
	_i[_m] = a
	_i[_m + 1] = c
	_i[_m + 2] = b
	_i[_m + 3] = a
	_i[_m + 4] = d
	_i[_m + 5] = c
	_m += 6


## `t` laid on the surface whose normal is `n`.
static func _along(t: Vector3, n: Vector3) -> Vector3:
	var on: Vector3 = t - n * n.dot(t)
	if on.length_squared() < 1e-8:
		on = n.cross(Vector3.RIGHT if absf(n.x) < 0.7 else Vector3.UP)
	return on.normalized()


## A tangent laid on the surface whose normal is n; its fourth number stays.
static func square_to(t: Vector4, n: Vector3) -> Vector4:
	var on: Vector3 = _along(Vector3(t.x, t.y, t.z), n)
	return Vector4(on.x, on.y, on.z, t.w)


static func _axis(k: int) -> Vector3:
	return Vector3.RIGHT if k == 0 else Vector3.UP if k == 1 else Vector3.BACK


## Which axis the grain follows: the longest side where nothing is said.
static func _grain(c: ObjectRecipe.Common, x: float, y: float, z: float) -> int:
	match c.grain:
		&"x": return 0
		&"y": return 1
		&"z": return 2
	return _longest(x, y, z)


static func _longest(x: float, y: float, z: float) -> int:
	return 0 if x >= y and x >= z else 1 if y >= z else 2


# ---------------------------------------------------------------- box

func _box(p: ObjectRecipe.Part, near: bool) -> void:
	var f: ObjectRecipe.Form = p.form
	var c: ObjectRecipe.Common = p.common
	var h: Vector3 = Vector3(f.size[0], f.size[1], f.size[2]) / 2.0
	var grain: int = _grain(c, f.size[0], f.size[1], f.size[2])
	if near and f.bow > 0.0:
		_bowed(p, h, grain)
		return
	_foot = f.taper
	_half = h
	var e: int = ObjectRecipe.eased(f.rounding) if near and f.rounding > 0.0 else 0
	_ease_box(h, grain, e, minf(f.rounding, minf(h.x, minf(h.y, h.z)) * 0.98) if e > 0 else 0.0, c.hide, c.faces, f)


## The axis u runs along on the face across axis k: the grain; where that comes out of the face, u is level on an upright one (courses of brick go
## round a pier) and follows the longer side of a flat one.
static func _on_face(grain: int, k: int, way: float, h: Vector3) -> int:
	if grain != k:
		return grain
	if k != 1:
		return 2 - k
	return 0 if h.x > h.z or (h.x == h.z and way < 0.0) else 2


func _ease_box(h: Vector3, grain: int, e: int, r: float, hide: PackedStringArray, faces: Dictionary[StringName, StringName], f: ObjectRecipe.Form) -> void:
	_room(32 + 24 * (e + 1) + 4 * (e + 1) * (e + 2), 14 + 24 * e + 8 * e * e)
	var i: Vector3 = h - Vector3(r, r, r) # where the flats end
	var up: Vector3 = Vector3(0.0, h.y, 0.0)
	for side: int in 6:
		if hide.has(_SIDES[side]):
			continue
		if not faces.is_empty():
			_open(_SIDES[side] if faces.has(_SIDES[side]) else &"")
		# The normal's axis and way, and the two axes that run anticlockwise seen from outside.
		var k: int = side >> 1
		var way: float = 1.0 if side & 1 else -1.0
		var a: int = (k + 1) % 3 if side & 1 else (k + 2) % 3
		var b: int = (k + 2) % 3 if side & 1 else (k + 1) % 3
		var u_is_b: bool = _on_face(grain, k, way, h) == b
		var n: Vector3 = Vector3.ZERO
		n[k] = way
		var ea: Vector3 = _axis(a) * i[a]
		var eb: Vector3 = _axis(b) * i[b]
		var middle: Vector3 = n * h[k] + up
		var t: Vector3 = _axis(b if u_is_b else a)
		var first: int = _n
		if u_is_b:
			_put(middle - ea - eb, n, -i[b], -i[a], t, -1.0)
			_put(middle + ea - eb, n, -i[b], i[a], t, -1.0)
			_put(middle + ea + eb, n, i[b], i[a], t, -1.0)
			_put(middle - ea + eb, n, i[b], -i[a], t, -1.0)
		else:
			_put(middle - ea - eb, n, -i[a], -i[b], t, 1.0)
			_put(middle + ea - eb, n, i[a], -i[b], t, 1.0)
			_put(middle + ea + eb, n, i[a], i[b], t, 1.0)
			_put(middle - ea + eb, n, -i[a], i[b], t, 1.0)
		_quad(first, first + 1, first + 2, first + 3)
	if e > 0:
		_open(&"")
		_box_edges(h, i, grain, e, r, up)
		_box_corners(i, grain, e, r, up)
	if f != null and f.labelled():
		_stick(f, h, h.z)


## The edges that run along k.
func _box_edges(h: Vector3, i: Vector3, grain: int, e: int, r: float, up: Vector3) -> void:
	for k: int in 3:
		var a: int = (k + 1) % 3
		var b: int = (k + 2) % 3
		var ek: Vector3 = _axis(k)
		var ea: Vector3 = _axis(a)
		var eb: Vector3 = _axis(b)
		for x: float in [-1.0, 1.0]:
			# u runs along the edge or round it, as on the face beside it.
			var along: bool = _on_face(grain, a, x, h) == k
			for y: float in [-1.0, 1.0]:
				var first: int = _n
				var turn: float = x * y
				for q: int in e + 1:
					var t: float = q / float(e) * PI / 2.0
					var ca: float = cos(t)
					var cb: float = sin(t)
					var n: Vector3 = ea * (x * ca) + eb * (y * cb)
					var over: float = y * (i[b] + t * r)
					var across: Vector3 = eb * ca - ea * (turn * cb)
					var on: Vector3 = ea * (x * (i[a] + r * ca)) + eb * (y * (i[b] + r * cb)) + up
					if along:
						_put(on - ek * i[k], n, -i[k], over, ek, -x)
						_put(on + ek * i[k], n, i[k], over, ek, -x)
					else:
						_put(on - ek * i[k], n, over, -i[k], across, x)
						_put(on + ek * i[k], n, over, i[k], across, x)
				for q: int in e:
					var o: int = first + q * 2
					if turn > 0.0:
						_quad(o, o + 2, o + 3, o + 1)
					else:
						_quad(o, o + 1, o + 3, o + 2)


func _box_corners(i: Vector3, grain: int, e: int, r: float, up: Vector3) -> void:
	for x: float in [-1.0, 1.0]:
		var u_is_y: bool = grain == 1
		var along: Vector3 = Vector3.UP if u_is_y else Vector3.BACK
		for y: float in [-1.0, 1.0]:
			for z: float in [-1.0, 1.0]:
				var first: int = _n
				var out: bool = x * y * z > 0.0
				for q: int in e + 1:
					var t: float = q / float(e) * PI / 2.0
					for w: int in q + 1:
						var s: float = w / float(q) * PI / 2.0 if q > 0 else 0.0
						var n: Vector3 = Vector3(x * cos(t), y * sin(t) * cos(s), z * sin(t) * sin(s))
						var on: Vector3 = Vector3(x * i.x, y * i.y, z * i.z) + n * r
						_put(on + up, n, on.y if u_is_y else on.z, on.z if u_is_y else on.y, _along(along, n), x if u_is_y else -x)
				for q: int in e:
					var a: int = first + ((q * (q + 1)) >> 1)
					var b: int = a + q + 1
					for w: int in q + 1:
						if out:
							_tri(a + w, b + w, b + w + 1)
						else:
							_tri(a + w, b + w + 1, b + w)
						if w < q:
							if out:
								_tri(a + w, b + w + 1, a + w + 1)
							else:
								_tri(a + w, a + w + 1, b + w + 1)


## Draws a box's foot in: `_foot` is its share of the top.
func _taper() -> void:
	var h: Vector3 = _half
	for k: int in _n:
		var at: Vector3 = _p[k]
		var share: float = _foot + (1.0 - _foot) * at.y / (2.0 * h.y)
		_p[k] = Vector3(at.x * share, at.y, at.z * share)
		var n: Vector3 = _q[k]
		n = Vector3(n.x, n.y - (1.0 - _foot) * (absf(n.x) * h.x + absf(n.z) * h.z) / (2.0 * h.y), n.z).normalized()
		_q[k] = n
		var g: Vector4 = _g[k]
		var t: Vector3 = _along(Vector3(g.x, g.y, g.z), n)
		_g[k] = Vector4(t.x, t.y, t.z, g.w)


## The label on the front: four shares of its width and height, a hair above the face.
func _stick(f: ObjectRecipe.Form, h: Vector3, z: float) -> void:
	_open(_LABEL)
	_room(4, 2)
	var w: float = h.x * 2.0
	var t: float = h.y * 2.0
	var l: PackedFloat64Array = f.label_at
	var first: int = _n
	for k: int in 4:
		var x: float = l[0] if k == 0 or k == 3 else l[2]
		var y: float = l[1] if k < 2 else l[3]
		_put(Vector3((x - 0.5) * w, y * t, z + 0.0004), Vector3.BACK, x * w, y * t, Vector3.RIGHT, 1.0)
	_quad(first, first + 1, first + 2, first + 3)


## A front that swells: spines of books, old screens.
func _bowed(p: ObjectRecipe.Part, h: Vector3, grain: int) -> void:
	var c: ObjectRecipe.Common = p.common
	var b: float = minf(p.form.bow, h.z)
	var lean: float = minf(0.9, b / h.x * 1.4)
	var plan: PackedVector2Array = PackedVector2Array([Vector2(-h.x, h.z - b), Vector2(-h.x * 0.5, h.z - b * 0.22), Vector2(h.x * 0.5, h.z - b * 0.22), Vector2(h.x, h.z - b), Vector2(h.x, -h.z), Vector2(-h.x, -h.z)])
	var normals: PackedVector2Array = PackedVector2Array([Vector2(-lean, 1.0).normalized(), Vector2(-lean * 0.4, 1.0).normalized(), Vector2(lean * 0.4, 1.0).normalized(), Vector2(lean, 1.0).normalized()])
	_room(36, 22)
	if _shown(c, &"front"):
		for k: int in 3:
			_wall(plan[k], plan[k + 1], normals[k], normals[k + 1], h.y * 2.0, grain == 1)
	if _shown(c, &"right"):
		_wall(plan[3], plan[4], Vector2.RIGHT, Vector2.RIGHT, h.y * 2.0, grain == 1)
	if _shown(c, &"back"):
		_wall(plan[4], plan[5], Vector2.UP, Vector2.UP, h.y * 2.0, grain == 1)
	if _shown(c, &"left"):
		_wall(plan[5], plan[0], Vector2.LEFT, Vector2.LEFT, h.y * 2.0, grain == 1)
	for way: float in [1.0, -1.0]:
		if not _shown(c, &"top" if way > 0.0 else &"bottom"):
			continue
		_room(6, 4)
		var first: int = _n
		for q: Vector2 in plan:
			_put(Vector3(q.x, h.y * 2.0 if way > 0.0 else 0.0, q.y), Vector3(0.0, way, 0.0), q.x, q.y, Vector3.RIGHT, -way)
		for k: int in range(1, 5):
			if way > 0.0:
				_tri(first, first + k, first + k + 1)
			else:
				_tri(first, first + k + 1, first + k)
	if p.form.labelled():
		_stick(p.form, h, h.z - b * 0.22)


func _shown(c: ObjectRecipe.Common, side: StringName) -> bool:
	if c.hide.has(side):
		return false
	_open(side if c.faces.has(side) else &"")
	return true


## An upright face between two points of a plan (x, z), with their normals.
func _wall(a: Vector2, b: Vector2, na: Vector2, nb: Vector2, high: float, upright: bool) -> void:
	_room(4, 2)
	var l: float = a.distance_to(b)
	var first: int = _n
	for k: int in 4:
		var on_b: bool = k == 1 or k == 2
		var q: Vector2 = b if on_b else a
		var n: Vector2 = nb if on_b else na
		var y: float = high if k > 1 else 0.0
		var u: float = a.x + (l if on_b else 0.0)
		if upright:
			_put(Vector3(q.x, y, q.y), Vector3(n.x, 0.0, n.y), y, u, Vector3.UP, -1.0)
		else:
			_put(Vector3(q.x, y, q.y), Vector3(n.x, 0.0, n.y), u, y, Vector3(n.y, 0.0, -n.x), 1.0)
	_quad(first, first + 1, first + 2, first + 3)


# ---------------------------------------------------------------- cyl, ball

func _cyl(p: ObjectRecipe.Part, level: int) -> void:
	var f: ObjectRecipe.Form = p.form
	var r0: float = f.size[0]
	var h: float = f.size[1]
	var r1: float = f.size[2]
	var most: float = maxf(r0, r1)
	var n: int = ObjectRecipe.sides(most, level)
	var e: float = minf(f.rounding, minf(minf(r0, r1) * 0.9, h * 0.45)) if level == 0 and f.rounding > 0.0 else 0.0
	var slope: float = (r0 - r1) / h
	var l: float = sqrt(1.0 + slope * slope)
	var along: bool = p.common.grain == &"y" if p.common.grain else h >= 2.0 * most
	# Each ring: its radius and height, and its normal outwards and upwards.
	var rings: PackedFloat64Array = PackedFloat64Array([r0, 0.0, 1.0 / l, slope / l, r1, h, 1.0 / l, slope / l])
	if e > 0.0 or (level == 0 and f.rounding > 0.0):
		rings = PackedFloat64Array([r0 - e, 0.0, 0.0, -1.0, r0, e, 1.0 / l, slope / l, r1, h - e, 1.0 / l, slope / l, r1 - e, h, 0.0, 1.0])
	var count: int = rings.size() >> 2
	_room((n + 1) * count + 2 * n, 2 * n * count)
	for q: int in count:
		var r: float = rings[q * 4]
		var y: float = rings[q * 4 + 1]
		var out: float = rings[q * 4 + 2]
		var up: float = rings[q * 4 + 3]
		for k: int in n + 1:
			var a: float = k / float(n) * TAU
			var c: float = cos(a)
			var s: float = sin(a)
			var about: float = a * most
			if along:
				_put(Vector3(r * c, y, r * s), Vector3(c * out, up, s * out), y, about, Vector3(-up * c, out, -up * s), 1.0)
			else:
				_put(Vector3(r * c, y, r * s), Vector3(c * out, up, s * out), about, y, Vector3(-s, 0.0, c), -1.0)
	for q: int in count - 1:
		for k: int in n:
			var a: int = q * (n + 1) + k
			var b: int = a + n + 1
			_quad(a, b, b + 1, a + 1)
	for way: float in [-1.0, 1.0]:
		var r: float = rings[0] if way < 0.0 else rings[(count - 1) * 4]
		var first: int = _n
		for k: int in n:
			var a: float = k / float(n) * TAU
			var x: float = r * cos(a)
			var z: float = r * sin(a)
			_put(Vector3(x, 0.0 if way < 0.0 else h, z), Vector3(0.0, way, 0.0), x, z, Vector3.RIGHT, -way)
		for k: int in range(1, n - 1):
			if way > 0.0:
				_tri(first, first + k + 1, first + k)
			else:
				_tri(first, first + k, first + k + 1)


func _ball(p: ObjectRecipe.Part, level: int) -> void:
	var r: float = p.form.size[0]
	var n: int = ObjectRecipe.ball_sides(r, level)
	var half: int = n >> 1
	_room((half + 1) * (n + 1), 2 * n * (half - 1))
	for q: int in half + 1:
		var b: float = q / float(half) * PI
		for k: int in n + 1:
			var a: float = k / float(n) * TAU
			var out: Vector3 = Vector3(sin(b) * cos(a), -cos(b), sin(b) * sin(a))
			_put(out * r, out, a * r, b * r, Vector3(-sin(a), 0.0, cos(a)), -1.0)
	for q: int in half:
		for k: int in n:
			var a: int = q * (n + 1) + k
			var b: int = a + n + 1
			if q > 0:
				_tri(a, b, a + 1)
			if q + 1 < half:
				_tri(a + 1, b, b + 1)


# ---------------------------------------------------------------- puff: a cushion
## A corner eased by more than this shows its sides: it gets twice as many.
const PLUMP: float = 0.035


## How a cushion swells, from its eased box to its full shape.
class _Swell extends RefCounted:
	var thin: int
	var a: int
	var b: int
	var h: Vector3
	var crown: float
	var power: float
	var pull: float
	var side: float
	var sag: float

	## Where the point `q` of the eased box goes, and there the normal of the surface whose normal was `d`.
	func at(q: Vector3, d: Vector3) -> Basis:
		var x: float = q[a] / h[a]
		var y: float = q[b] / h[b]
		var t: float = q[thin] / h[thin]
		var bulge_x: float = 1.0 - pow(minf(1.0, absf(x)), power)
		var bulge_y: float = 1.0 - pow(minf(1.0, absf(y)), power)
		var flat_by: float = crown / h[thin]
		var dent: float = sag * exp(-2.6 * (x * x + y * y)) if t > 0.0 and sag > 0.0 else 0.0
		var in_a: float = (1.0 - side / h[a] * t * t) * (1.0 - pull * (1.0 - y * y))
		var in_b: float = (1.0 - side / h[b] * t * t) * (1.0 - pull * (1.0 - x * x))
		var in_t: float = 1.0 - flat_by * (1.0 - bulge_x * bulge_y)
		var out: Vector3 = q
		out[a] = q[a] * in_a
		out[b] = q[b] * in_b
		out[thin] = q[thin] * in_t - dent * t
		# How the three move with x, y and t, each a share of the half size: the normal follows from it.
		var along_x: Vector3 = Vector3.ZERO
		along_x[a] = in_a
		along_x[b] = q[b] * (1.0 - side / h[b] * t * t) * pull * 2.0 * x / h[a]
		along_x[thin] = (q[thin] * flat_by * bulge_y * -power * pow(absf(x), power - 1.0) * signf(x) + dent * t * 5.2 * x) / h[a]
		var along_y: Vector3 = Vector3.ZERO
		along_y[a] = q[a] * (1.0 - side / h[a] * t * t) * pull * 2.0 * y / h[b]
		along_y[b] = in_b
		along_y[thin] = (q[thin] * flat_by * bulge_x * -power * pow(absf(y), power - 1.0) * signf(y) + dent * t * 5.2 * y) / h[b]
		var along_t: Vector3 = Vector3.ZERO
		along_t[a] = q[a] * -2.0 * side / h[a] * t * (1.0 - pull * (1.0 - y * y)) / h[thin]
		along_t[b] = q[b] * -2.0 * side / h[b] * t * (1.0 - pull * (1.0 - x * x)) / h[thin]
		along_t[thin] = in_t - dent / h[thin]
		var normal: Vector3 = along_y.cross(along_t) * d[a] + along_t.cross(along_x) * d[b] + along_x.cross(along_y) * d[thin]
		return Basis(out, normal.normalized(), Vector3.ZERO)


func _puff(p: ObjectRecipe.Part, level: int) -> void:
	var f: ObjectRecipe.Form = p.form
	var h: Vector3 = Vector3(f.size[0], f.size[1], f.size[2]) / 2.0
	if level == 2:
		_ease_box(h, _grain(p.common, h.x, h.y, h.z), 0, 0.0, PackedStringArray(), {}, null)
		return
	var w: _Swell = _Swell.new()
	w.h = h
	w.thin = _longest(-h.x, -h.y, -h.z)
	w.a = (w.thin + 1) % 3
	w.b = (w.thin + 2) % 3
	var thick: float = h[w.thin] * 2.0
	var least: float = minf(h.x, minf(h.y, h.z))
	var r: float = minf(f.rounding if f.rounding > 0.0 else least * 0.6, least * 0.98)
	w.crown = minf(thick * 0.12 if is_nan(f.crown) else f.crown, thick * 0.46)
	w.sag = minf(f.sag, thick * 0.4)
	var plump: float = w.crown / (thick * 0.46) # a loose pillow: thin rim, full middle, sides drawn in between its corners
	w.power = 2.6 - plump
	w.pull = 0.07 * plump if plump > 0.6 else 0.0
	w.side = 0.0 if w.pull > 0.0 else w.crown * 0.5
	var seams: Array[PackedVector3Array] = []
	for side: int in 6:
		var rim: PackedVector3Array = _swollen(side, w, r, level == 0, f.seam > 0.0)
		if not rim.is_empty():
			seams.append(rim)
	for rim: PackedVector3Array in seams:
		_cord(rim, f.seam, h.y)


## The stops along one side of a cushion's face: which way they lean out, and where they stand.
static func _stops(i: float, near: bool, across: bool, plump: bool) -> PackedVector2Array:
	if not near:
		return PackedVector2Array([Vector2(-1.0, -i), Vector2(0.0, -i), Vector2(0.0, i), Vector2(1.0, i)])
	var line: PackedVector2Array = PackedVector2Array([Vector2(-1.0, -i), Vector2(0.0, -i), Vector2(0.0, 0.0), Vector2(0.0, i), Vector2(1.0, i)]) if across \
			else PackedVector2Array([Vector2(-1.0, -i), Vector2(0.0, -i), Vector2(0.0, -i * 0.55), Vector2(0.0, 0.0), Vector2(0.0, i * 0.55), Vector2(0.0, i), Vector2(1.0, i)])
	if plump:
		var _made: int = line.insert(1, Vector2(-0.4142, -i))
		_made = line.insert(line.size() - 1, Vector2(0.4142, i))
	return line


## One of a cushion's six faces. Gives the points and normals of its rim, in turn, where a cord is sewn on.
func _swollen(side: int, w: _Swell, r: float, near: bool, sewn: bool) -> PackedVector3Array:
	var h: Vector3 = w.h
	var k: int = side >> 1
	var way: float = 1.0 if side & 1 else -1.0
	var a: int = (k + 1) % 3 if side & 1 else (k + 2) % 3
	var b: int = (k + 2) % 3 if side & 1 else (k + 1) % 3
	var la: PackedVector2Array = _stops(h[a] - r, near, a == w.thin, r > PLUMP)
	var lb: PackedVector2Array = _stops(h[b] - r, near, b == w.thin, r > PLUMP)
	var wide: int = la.size()
	var high: int = lb.size()
	var up: Vector3 = Vector3(0.0, h.y, 0.0)
	var first: int = _n
	_room(wide * high, 2 * (wide - 1) * (high - 1))
	for j: int in high:
		for i: int in wide:
			var d: Vector3 = Vector3.ZERO
			d[k] = way
			d[a] = la[i].x
			d[b] = lb[j].x
			d = d.normalized()
			var q: Vector3 = d * r
			q[k] += way * (h[k] - r)
			q[a] += la[i].y
			q[b] += lb[j].y
			var swollen: Basis = w.at(q, d)
			_put(swollen.x + up, swollen.y, q[a], q[b], _along(_axis(a), swollen.y), 1.0)
	for j: int in high - 1:
		for i: int in wide - 1:
			var c: int = first + j * wide + i
			_quad(c, c + 1, c + wide + 1, c + wide)
	var rim: PackedVector3Array = PackedVector3Array()
	if sewn and near and k == w.thin:
		var places: Array[int] = []
		for i: int in wide - 1:
			places.append(first + i)
		for j: int in high - 1:
			places.append(first + j * wide + wide - 1)
		for i: int in range(wide - 1, 0, -1):
			places.append(first + (high - 1) * wide + i)
		for j: int in range(high - 1, 0, -1):
			places.append(first + j * wide)
		for c: int in places:
			rim.append_array(PackedVector3Array([_p[c] - up, _q[c]]))
	return rim


## The cord sewn round the edge.
func _cord(rim: PackedVector3Array, c: float, lift: float) -> void:
	var n: int = rim.size() >> 1
	var first: int = _n
	var run: float = 0.0
	_room(3 * (n + 1), 4 * n)
	for k: int in n + 1:
		var o: Vector3 = rim[k % n * 2]
		var out: Vector3 = rim[k % n * 2 + 1]
		var before: Vector3 = rim[(k + n - 1) % n * 2]
		var way: Vector3 = (rim[(k + 1) % n * 2] - before).normalized()
		var side: Vector3 = out.cross(way)
		run += o.distance_to(before)
		for i: int in [-1, 0, 1]:
			var normal: Vector3 = (out * (0.35 if i != 0 else 1.0) + side * (i * 0.94)).normalized()
			var on: Vector3 = o + side * (i * c) + out * (-c * 0.25 if i != 0 else c)
			_put(on + Vector3(0.0, lift, 0.0), normal, run, (i + 1) * c, _along(way, normal), 1.0)
	for k: int in n:
		for w: int in 2:
			var a: int = first + k * 3 + w
			_quad(a, a + 3, a + 4, a + 1)


# ---------------------------------------------------------------- prism

static func _cross(p: PackedFloat64Array, a: int, b: int, c: int) -> float:
	return (p[b * 2] - p[a * 2]) * (p[c * 2 + 1] - p[a * 2 + 1]) - (p[b * 2 + 1] - p[a * 2 + 1]) * (p[c * 2] - p[a * 2])


## Cuts an outline (anticlockwise, holes clockwise) into triangles; gives places in the list of all points. `all`: x and y of each point,
## the outline first; `from`: where each ring begins, and the end.
static func cut(all: PackedFloat64Array, from: Array[int]) -> PackedInt32Array:
	var loop: Array[int] = []
	for k: int in from[1]:
		loop.append(k)
	var holes: Array[PackedFloat64Array] = [] # by their rightmost point, so that no bridge crosses a hole still to come
	for h: int in range(1, from.size() - 1):
		var far: int = from[h]
		for k: int in range(from[h], from[h + 1]):
			if all[k * 2] > all[far * 2]:
				far = k
		holes.append(PackedFloat64Array([all[far * 2], far, from[h], from[h + 1]]))
	holes.sort_custom(func(a: PackedFloat64Array, b: PackedFloat64Array) -> bool: return a[0] > b[0] or (a[0] == b[0] and a[2] < b[2]))
	var waiting: Array[Array] = []
	for hole: PackedFloat64Array in holes:
		var ring: Array[int] = []
		for k: int in range(int(hole[2]), int(hole[3])):
			ring.append(k)
		waiting.append(ring)
	for hole: PackedFloat64Array in holes:
		loop = _bridged(all, loop, int(hole[1]), int(hole[2]), int(hole[3]), waiting)
		waiting.pop_front()
	return _clipped(all, loop)


## The loop with a hole joined to it, by a bridge from the hole's rightmost point to the nearest point that sees it.
## `waiting`: this hole and those still to come, which no bridge may cross either.
static func _bridged(all: PackedFloat64Array, loop: Array[int], far: int, first: int, end: int, waiting: Array[Array]) -> Array[int]:
	var n: int = loop.size()
	var ax: float = all[far * 2]
	var ay: float = all[far * 2 + 1]
	var best: int = 0
	var least: float = INF
	for k: int in n:
		var id: int = loop[k]
		var dx: float = all[id * 2] - ax
		var dy: float = all[id * 2 + 1] - ay
		var d: float = sqrt(dx * dx + dy * dy)
		if d >= least:
			continue
		var i: int = loop[(k + n - 1) % n]
		var j: int = loop[(k + 1) % n]
		var left: bool = _cross(all, i, id, far) >= 0.0
		var right: bool = _cross(all, id, j, far) >= 0.0
		if (left and right) if _cross(all, i, id, j) >= 0.0 else (left or right):
			if not _crossed(all, loop, far, id) and not waiting.any(func(ring: Array[int]) -> bool: return _crossed(all, ring, far, id)):
				best = k
				least = d
	var out: Array[int] = loop.slice(0, best + 1)
	for k: int in range(far, end):
		out.append(k)
	for k: int in range(first, far + 1):
		out.append(k)
	out.append_array(loop.slice(best))
	return out


## Whether something of a ring stands between a and b: an edge across the way, or a corner on it.
static func _crossed(all: PackedFloat64Array, ring: Array[int], a: int, b: int) -> bool:
	var x: float = all[b * 2] - all[a * 2]
	var y: float = all[b * 2 + 1] - all[a * 2 + 1]
	var whole: float = x * x + y * y
	for q: int in ring.size():
		var c: int = ring[q - 1]
		var e: int = ring[q]
		if _same(all, c, a) or _same(all, c, b):
			continue
		var side: float = _cross(all, a, b, c)
		var t: float = (all[c * 2] - all[a * 2]) * x + (all[c * 2 + 1] - all[a * 2 + 1]) * y
		if absf(side) <= 1e-9 * whole and t > 0.0 and t < whole:
			return true
		if _same(all, e, a) or _same(all, e, b):
			continue
		if side * _cross(all, a, b, e) < 0.0 and _cross(all, c, e, a) * _cross(all, c, e, b) < 0.0:
			return true
	return false


static func _same(p: PackedFloat64Array, a: int, b: int) -> bool:
	return p[a * 2] == p[b * 2] and p[a * 2 + 1] == p[b * 2 + 1]


## Cuts ears off a loop until nothing is left.
static func _clipped(all: PackedFloat64Array, loop: Array[int]) -> PackedInt32Array:
	var out: Array[int] = []
	var guard: int = loop.size() * loop.size() + 8
	var k: int = 0
	while loop.size() > 3 and guard > 0:
		guard -= 1
		var n: int = loop.size()
		var i: int = loop[(k + n - 1) % n]
		var j: int = loop[k % n]
		var l: int = loop[(k + 1) % n]
		if _is_ear(all, loop, i, j, l):
			out.append_array([i, j, l])
			loop.remove_at(k % n)
			k = maxi(0, k % n - 1)
		else:
			k = (k + 1) % n
	while loop.size() > 3: # what is left is flat
		out.append_array([loop[0], loop[1], loop[2]])
		loop.remove_at(1)
	if loop.size() == 3: # an outline drawn together to a line has no face
		out.append_array([loop[0], loop[1], loop[2]])
	return PackedInt32Array(out)


static func _is_ear(all: PackedFloat64Array, loop: Array[int], i: int, j: int, l: int) -> bool:
	if _cross(all, i, j, l) <= 1e-14:
		return false
	var ax: float = all[i * 2]
	var ay: float = all[i * 2 + 1]
	var bx: float = all[j * 2]
	var by: float = all[j * 2 + 1]
	var cx: float = all[l * 2]
	var cy: float = all[l * 2 + 1]
	for o: int in loop:
		var x: float = all[o * 2]
		var y: float = all[o * 2 + 1]
		if (bx - ax) * (y - ay) - (by - ay) * (x - ax) < -1e-12 or (cx - bx) * (y - by) - (cy - by) * (x - bx) < -1e-12 or (ax - cx) * (y - cy) - (ay - cy) * (x - cx) < -1e-12:
			continue
		if (x == ax and y == ay) or (x == bx and y == by) or (x == cx and y == cy):
			continue
		return false
	return true


## The outline and its holes as plain points; a hole runs the other way round, so that its normals look into it.
static func _ringed(f: ObjectRecipe.Form, level: int) -> _Rings:
	var out: _Rings = _Rings.new()
	out.points.append_array(ObjectRecipe.flat(f.points, level))
	out.from.append(int(out.points.size() / 6.0))
	for hole: Array[PackedFloat64Array] in f.holes:
		var back: Array[PackedFloat64Array] = []
		var n: int = hole.size()
		for k: int in n:
			var q: PackedFloat64Array = hole[n - 1 - k]
			var after: PackedFloat64Array = hole[(2 * n - 2 - k) % n]
			back.append(PackedFloat64Array([q[0], q[1], q[2] if q.size() > 2 else 0.0, -after[3] if after.size() > 3 else 0.0]))
		out.points.append_array(ObjectRecipe.flat(back, level))
		out.from.append(int(out.points.size() / 6.0))
	return out


## Whether an edge turns back on itself once it is eased.
static func _folds(drawn: PackedFloat64Array, inset: PackedFloat64Array, from: Array[int]) -> bool:
	for w: int in from.size() - 1:
		for k: int in range(from[w], from[w + 1]):
			var n: int = (k + 1 if k + 1 < from[w + 1] else from[w]) * 2
			var o: int = k * 2
			var x: float = drawn[n] - drawn[o]
			var y: float = drawn[n + 1] - drawn[o + 1]
			if x * x + y * y > 1e-12 and (inset[n] - inset[o]) * x + (inset[n + 1] - inset[o + 1]) * y <= 0.0:
				return true
	return false


func _prism(p: ObjectRecipe.Part, level: int) -> void:
	var f: ObjectRecipe.Form = p.form
	var z: float = f.size[0] / 2.0
	var rings: _Rings = _ringed(f, level)
	var q: PackedFloat64Array = rings.points
	var n: int = rings.from[-1]
	var low: Vector2 = Vector2(INF, INF)
	var high: Vector2 = Vector2(-INF, -INF)
	for k: int in rings.from[1]:
		var at: Vector2 = Vector2(q[k * 6], q[k * 6 + 1])
		low = low.min(at)
		high = high.max(at)
	var wide: Vector2 = high - low
	var grain: int = _grain(p.common, wide.x, wide.y, f.size[0])
	var eases: bool = level == 0 and f.rounding > 0.0
	var e: float = minf(f.rounding, minf(z * 0.9, minf(wide.x, wide.y) * 0.4)) if eases else 0.0
	var inset: PackedFloat64Array = PackedFloat64Array()
	var _error: int = inset.resize(n * 2)
	var drawn: PackedFloat64Array = PackedFloat64Array()
	_error = drawn.resize(n * 2)
	for k: int in n:
		var o: int = k * 6
		var d: float = maxf(0.3, 1.0 + q[o + 2] * q[o + 4] + q[o + 3] * q[o + 5])
		inset[k * 2] = q[o] - e * (q[o + 2] + q[o + 4]) / d
		inset[k * 2 + 1] = q[o + 1] - e * (q[o + 3] + q[o + 5]) / d
		drawn[k * 2] = q[o]
		drawn[k * 2 + 1] = q[o + 1]
	# the caps are cut along the eased edge, which a curved hole near it needs; where a corner is tighter than its edge is soft, that edge would fold over, and they are cut as drawn
	var line: PackedFloat64Array = drawn if eases and _folds(drawn, inset, rings.from) else inset
	if line != _cut_of:
		_cut_of = line
		_cut_made = cut(line, rings.from)
	_room(2 * n + (12 if eases else 4) * n, 2 * int(_cut_made.size() / 3.0) + (6 if eases else 2) * n)
	for way: float in [1.0, -1.0]:
		var first: int = _n
		for k: int in n:
			var x: float = inset[k * 2]
			var y: float = inset[k * 2 + 1]
			_put(Vector3(x, y, way * z), Vector3(0.0, 0.0, way), y if grain == 1 else x, x if grain == 1 else y, Vector3.UP if grain == 1 else Vector3.RIGHT, -way if grain == 1 else way)
		for k: int in range(0, _cut_made.size(), 3):
			if way > 0.0:
				_tri(first + _cut_made[k], first + _cut_made[k + 1], first + _cut_made[k + 2])
			else:
				_tri(first + _cut_made[k], first + _cut_made[k + 2], first + _cut_made[k + 1])
	for w: int in rings.from.size() - 1:
		var run: float = 0.0
		var first: int = rings.from[w]
		var end: int = rings.from[w + 1]
		for k: int in range(first, end):
			var o: int = k * 6
			var after: int = k + 1 if k + 1 < end else first
			var b: int = after * 6
			var on_a: Vector2 = Vector2(q[o], q[o + 1])
			var on_b: Vector2 = Vector2(q[b], q[b + 1])
			var na: Vector2 = Vector2(q[o + 4], q[o + 5])
			var nb: Vector2 = Vector2(q[b + 2], q[b + 3])
			var on: float = run + on_a.distance_to(on_b)
			var deep: float = z - e
			_strip(on_a, on_b, on_a, on_b, na, nb, -deep, deep, run, on, grain == 2, 0.0, 0.0)
			if eases:
				var ia: Vector2 = Vector2(inset[k * 2], inset[k * 2 + 1])
				var ib: Vector2 = Vector2(inset[after * 2], inset[after * 2 + 1])
				_strip(on_a, on_b, ia, ib, na, nb, deep, z, run, on, grain == 2, 0.0, 1.0)
				_strip(ia, ib, on_a, on_b, na, nb, -z, -deep, run, on, grain == 2, -1.0, 0.0)
			run = on


## A strip of a prism's rim: from a, b at the depth `za` to c, d at `zb`. `na`, `nb`: the outline's normals there; `ca`, `cb`: nought where
## the strip looks along them, 1 or -1 where it looks along z.
func _strip(a: Vector2, b: Vector2, c: Vector2, d: Vector2, na: Vector2, nb: Vector2, za: float, zb: float, run: float, on: float, deep_grain: bool, ca: float, cb: float) -> void:
	var first: int = _n
	_rim(a, na, ca, za, run, deep_grain)
	_rim(b, nb, ca, za, on, deep_grain)
	_rim(d, nb, cb, zb, on, deep_grain)
	_rim(c, na, cb, zb, run, deep_grain)
	_quad(first, first + 1, first + 2, first + 3)


func _rim(q: Vector2, n: Vector2, looks: float, z: float, run: float, deep_grain: bool) -> void:
	var normal: Vector3 = Vector3(n.x, n.y, 0.0) if looks == 0.0 else Vector3(0.0, 0.0, looks)
	if deep_grain:
		_put(Vector3(q.x, q.y, z), normal, z, run, Vector3.BACK if looks == 0.0 else Vector3(-looks * n.x, -looks * n.y, 0.0), -1.0)
	else:
		_put(Vector3(q.x, q.y, z), normal, run, z, Vector3(-n.y, n.x, 0.0), 1.0)


# ---------------------------------------------------------------- lathe

func _lathe(p: ObjectRecipe.Part, level: int) -> void:
	var f: ObjectRecipe.Form = p.form
	var q: PackedFloat64Array = ObjectRecipe.flat(f.points, level, false)
	var count: int = int(q.size() / 6.0)
	var n: int = ObjectRecipe.lathe_sides(q, f.sweep, level)
	var wide: float = -INF
	var low: float = INF
	var high: float = -INF
	for k: int in count:
		wide = maxf(wide, q[k * 6])
		low = minf(low, q[k * 6 + 1])
		high = maxf(high, q[k * 6 + 1])
	var along: bool = p.common.grain == &"y" if p.common.grain else f.sweep >= 360.0 and high - low > 2.0 * wide
	var whole: float = deg_to_rad(f.sweep)
	var o_x: float = f.oval # drawn wider or narrower across: an egg, a bath tub
	var run: float = 0.0
	_room((count - 1) * (n + 1) * 2 + 2 * count, 2 * (count - 1) * n + 2 * count)
	for k: int in count - 1:
		var a: int = k * 6
		var b: int = a + 6
		var l: float = Vector2(q[b] - q[a], q[b + 1] - q[a + 1]).length()
		var first: int = _n
		for i: int in n + 1:
			var t: float = i / float(n) * whole
			var c: float = cos(t)
			var s: float = -sin(t)
			var about: float = t * wide
			var na: Vector3 = _across(Vector3(q[a + 4] * c, q[a + 5], q[a + 4] * s), o_x)
			var nb: Vector3 = _across(Vector3(q[b + 2] * c, q[b + 3], q[b + 2] * s), o_x)
			if along:
				_put(Vector3(q[a] * c * o_x, q[a + 1], q[a] * s), na, run, about, Vector3(-q[a + 5] * c, q[a + 4], -q[a + 5] * s), -1.0)
				_put(Vector3(q[b] * c * o_x, q[b + 1], q[b] * s), nb, run + l, about, Vector3(-q[b + 3] * c, q[b + 2], -q[b + 3] * s), -1.0)
			else:
				_put(Vector3(q[a] * c * o_x, q[a + 1], q[a] * s), na, about, run, Vector3(s, 0.0, -c), 1.0)
				_put(Vector3(q[b] * c * o_x, q[b + 1], q[b] * s), nb, about, run + l, Vector3(s, 0.0, -c), 1.0)
		for i: int in n:
			var o: int = first + i * 2
			if q[a] > 1e-7:
				_tri(o, o + 2, o + 1)
			if q[b] > 1e-7:
				_tri(o + 1, o + 2, o + 3)
		run += l
	if f.sweep < 360.0:
		_lathe_ends(q, count, whole, o_x)


## The outward way of a face once it is drawn wider or narrower along x.
static func _across(out: Vector3, o_x: float) -> Vector3:
	return out if o_x == 1.0 else Vector3(out.x / o_x, out.y, out.z).normalized()


## The two cut faces of a lathe that does not go all the way round.
func _lathe_ends(q: PackedFloat64Array, count: int, whole: float, o_x: float) -> void:
	var last: int = (count - 1) * 6
	var n: int = count - 1 if Vector2(q[0] - q[last], q[1] - q[last + 1]).length() < 1e-7 else count
	var line: PackedFloat64Array = PackedFloat64Array()
	for k: int in n:
		line.append_array(q.slice(k * 6, k * 6 + 2))
	if n < 3: # a sheet without thickness has no cut face
		return
	var faces: PackedInt32Array = cut(line, [0, n])
	for way: float in [1.0, -1.0]:
		var t: float = 0.0 if way > 0.0 else whole
		var c: float = cos(t)
		var s: float = -sin(t)
		_flat_face(faces, way > 0.0)
		for k: int in n:
			_put(Vector3(line[k * 2] * c * o_x, line[k * 2 + 1], line[k * 2] * s), _across(Vector3(-s * way, 0.0, c * way), o_x), line[k * 2], line[k * 2 + 1], Vector3(c, 0.0, s), way)


## The triangles of a cut outline, its points to come next; the other way round where it is seen from behind.
func _flat_face(faces: PackedInt32Array, onwards: bool) -> void:
	for k: int in range(0, faces.size(), 3):
		if onwards:
			_tri(_n + faces[k], _n + faces[k + 1], _n + faces[k + 2])
		else:
			_tri(_n + faces[k], _n + faces[k + 2], _n + faces[k + 1])


# ---------------------------------------------------------------- skin

## A smooth body through rings: every point looks out along the cross of the two ways over the surface.
func _body(p: ObjectRecipe.Part, level: int) -> void:
	var f: ObjectRecipe.Form = p.form
	var body: ObjectRecipe.Skinned = ObjectRecipe.skinned(f, level)
	var n: int = body.sides
	if n == 0:
		return
	var many: int = int(body.rows.size() / float(ObjectRecipe.SKIN_ROW))
	var folds: int = ObjectRecipe.skin_folds(f)
	var at: PackedFloat64Array = PackedFloat64Array()
	var about: float = 0.0
	for r: int in many:
		var row: int = r * ObjectRecipe.SKIN_ROW
		about = maxf(about, (body.rows[row + 12] + (body.rows[row + 13] + body.rows[row + 14]) / 2.0) / 2.0)
		for i: int in n:
			at.append_array(ObjectRecipe.on_skin(f, body.rows, row, i / float(n) * TAU, folds))
	var level_grain: bool = p.common.grain == &"x"
	_room(many * (n + 1) + 2 * (n + 1), 2 * (many - 1) * n + 2 * n)
	var first: int = _n
	for r: int in many:
		var row: int = r * ObjectRecipe.SKIN_ROW
		var way: Vector3 = Vector3(body.rows[row + 9], body.rows[row + 10], body.rows[row + 11])
		for i: int in n + 1:
			var k: int = i % n
			var a: int = (mini(many - 1, r + 1) * n + k) * 3
			var b: int = (maxi(0, r - 1) * n + k) * 3
			var c: int = (r * n + (k + 1) % n) * 3
			var d: int = (r * n + (k + n - 1) % n) * 3
			var s0: float = at[a] - at[b]
			var s1: float = at[a + 1] - at[b + 1]
			var s2: float = at[a + 2] - at[b + 2]
			var t0: float = at[c] - at[d]
			var t1: float = at[c + 1] - at[d + 1]
			var t2: float = at[c + 2] - at[d + 2]
			var x: float = s1 * t2 - s2 * t1
			var y: float = s2 * t0 - s0 * t2
			var z: float = s0 * t1 - s1 * t0
			var l: float = sqrt(x * x + y * y + z * z)
			var turn: float = k / float(n) * TAU
			var out: Vector3 = Vector3(x / l, y / l, z / l) if l > 1e-14 else Vector3(body.rows[row + 3], body.rows[row + 4], body.rows[row + 5]) * cos(turn) + Vector3(body.rows[row + 6], body.rows[row + 7], body.rows[row + 8]) * sin(turn)
			var q: int = (r * n + k) * 3
			var u: float = body.rows[row + 16]
			var v: float = i / float(n) * TAU * about
			var on: Vector3 = Vector3(s0, s1, s2) # along a row of its points: with a twist that winds round it
			var along: Vector3 = _along(on if on.length_squared() > 1e-12 else way, out)
			if level_grain:
				_put(Vector3(at[q], at[q + 1], at[q + 2]), out, v, u, out.cross(along), -1.0)
			else:
				_put(Vector3(at[q], at[q + 1], at[q + 2]), out, u, v, along, 1.0)
	for r: int in many - 1:
		for i: int in n:
			var k: int = first + r * (n + 1) + i
			_quad(k, k + n + 1, k + n + 2, k + 1)
	for top: int in 2: # round their middle: a line with folds is no plain polygon
		if p.common.hide.has("top" if top == 1 else "bottom"):
			continue
		var r: int = (many - 1) * top
		var row: int = r * ObjectRecipe.SKIN_ROW
		var way: Vector3 = Vector3(body.rows[row + 9], body.rows[row + 10], body.rows[row + 11]) * (1.0 if top == 1 else -1.0)
		var t: Vector3 = Vector3(body.rows[row + 3], body.rows[row + 4], body.rows[row + 5])
		var on: float = 1.0 if way.cross(t).dot(Vector3(body.rows[row + 6], body.rows[row + 7], body.rows[row + 8])) >= 0.0 else -1.0
		var c: int = _n
		for i: int in n:
			var turn: float = i / float(n) * TAU
			var q: int = (r * n + i) * 3
			_put(Vector3(at[q], at[q + 1], at[q + 2]), way, body.rows[row + 12] * cos(turn), body.rows[row + 13] * sin(turn), t, on)
		_put(Vector3(body.rows[row], body.rows[row + 1], body.rows[row + 2]), way, 0.0, 0.0, t, on)
		for i: int in n:
			if top == 1:
				_tri(c + n, c + (i + 1) % n, c + i)
			else:
				_tri(c + n, c + i, c + (i + 1) % n)


# ---------------------------------------------------------------- shell

## A surface through a net of points: its front, its back a thickness behind it, and the rims between them. The texture is measured from the
## middle of each row, and up each column, unless `points` say where it lies.
func _shell(p: ObjectRecipe.Part, level: int) -> void:
	var net: ObjectRecipe.Net = ObjectRecipe.shelled(p, level)
	var high: int = net.rows
	var wide: int = net.wide
	if high == 0:
		return
	var all: int = high * wide
	var hide: PackedStringArray = p.common.hide
	var turned: bool = p.common.grain == &"y"
	var at: PackedVector3Array = PackedVector3Array()
	var look: PackedVector3Array = PackedVector3Array()
	var over: PackedVector3Array = PackedVector3Array()
	var u: PackedFloat64Array = PackedFloat64Array()
	var v: PackedFloat64Array = PackedFloat64Array()
	var _error: int = u.resize(all) + v.resize(all)
	for k: int in all:
		var _full: bool = at.append(Vector3(net.at[k * 3], net.at[k * 3 + 1], net.at[k * 3 + 2]))
		_full = look.append(Vector3(net.normal[k * 3], net.normal[k * 3 + 1], net.normal[k * 3 + 2]))
		_full = over.append(Vector3(net.over[k * 3], net.over[k * 3 + 1], net.over[k * 3 + 2]))
	for r: int in high:
		var o: int = r * wide
		for c: int in range((wide >> 1) + 1, wide):
			u[o + c] = u[o + c - 1] + at[o + c].distance_to(at[o + c - 1])
		for c: int in range((wide >> 1) - 1, -1, -1):
			u[o + c] = u[o + c + 1] - at[o + c].distance_to(at[o + c + 1])
		for c: int in wide:
			v[o + c] = v[o - wide + c] + at[o + c].distance_to(at[o - wide + c]) if r > 0 else 0.0
	if net.around: # rings of any size carry the picture as often: it is drawn together, never askew
		var sum: float = 0.0
		for r: int in high:
			sum += (u[r * wide + wide - 1] - u[r * wide]) / high
		for r: int in high:
			var o: int = r * wide
			var run: float = u[o + wide - 1] - u[o]
			for c: int in wide:
				u[o + c] = u[o + c] / run * sum if run > 1e-6 else (c - (wide >> 1)) / float(wide - 1) * sum
	var flat_on: bool = p.common.grain == &"z"
	if flat_on: # laid on from in front: rock, earth, snow
		for k: int in all:
			u[k] = at[k].x
			v[k] = at[k].y
	var given: bool = not net.laid.is_empty()
	var laid: bool = given or flat_on # the picture does not simply follow the rows: which way it runs, and whether it lies mirrored, is worked out
	var iu: PackedFloat64Array = u # where the faces take the picture from; the rims go by what is measured
	var iv: PackedFloat64Array = v
	var hand_of: PackedFloat64Array = PackedFloat64Array()
	if laid:
		iu = PackedFloat64Array()
		iv = PackedFloat64Array()
		for k: int in all:
			var _full: bool = iu.append(net.laid[k * 3] if given else u[k])
			_full = iv.append(net.laid[k * 3 + 1] if given else v[k])
		for k: int in all:
			var up: Vector3 = Vector3(net.up[k * 3], net.up[k * 3 + 1], net.up[k * 3 + 2])
			var a: Vector2 = Vector2(over[k].x, over[k].y)
			var b: Vector2 = Vector2(up.x, up.y)
			if given:
				var r: int = int(k / float(wide))
				var row: PackedFloat64Array = ObjectRecipe._way(net.laid, r * wide, 1, k % wide, wide, net.around)
				var column: PackedFloat64Array = ObjectRecipe._way(net.laid, k % wide, wide, r, high, net.along)
				a = Vector2(row[0], row[1])
				b = Vector2(column[0], column[1])
			var goes: Vector4 = _laid(over[k], up, a, b)
			over[k] = Vector3(goes.x, goes.y, goes.z)
			var _full: bool = hand_of.append(goes.w)
	_room(2 * (4 * (high - 1) * (wide - 1) if p.common.flat else all) + 4 * (high + wide), 4 * (high - 1) * (wide - 1) + 4 * (high + wide))
	for side: int in 2:
		if hide.has("back" if side == 1 else "front"):
			continue
		var back: float = p.form.size[0] * side
		var way: float = 1.0 - 2.0 * side
		var first: int = _n
		if not p.common.flat:
			for k: int in all:
				_net_put(at[k] - look[k] * back, look[k] * way, iu[k], iv[k], over[k], way * (hand_of[k] if laid else 1.0), turned and not laid)
		for r: int in high - 1:
			for c: int in wide - 1:
				var k: int = r * wide + c
				var i: int = first + k
				var next: int = wide
				if p.common.flat:
					var a: Vector3 = at[k] - look[k] * back
					var b: Vector3 = at[k + 1] - look[k + 1] * back
					var d: Vector3 = at[k + wide + 1] - look[k + wide + 1] * back
					var e: Vector3 = at[k + wide] - look[k + wide] * back
					var n: Vector3 = (d - a).cross(e - b)
					n = n.normalized() if n.length_squared() > 1e-28 else look[k]
					i = _n
					var foot: Vector3 = b - a if a != b else d - e
					var head: Vector3 = d - e if d != e else b - a
					var hand: float = way
					if laid:
						var goes: Vector4 = _laid(foot, e - a if e != a else d - b, Vector2(iu[k + 1] - iu[k], iv[k + 1] - iv[k]), Vector2(iu[k + wide] - iu[k], iv[k + wide] - iv[k]))
						foot = Vector3(goes.x, goes.y, goes.z)
						head = foot
						hand = way * goes.w
					_net_put(a, n * way, iu[k], iv[k], foot, hand, turned and not laid)
					_net_put(b, n * way, iu[k + 1], iv[k + 1], foot, hand, turned and not laid)
					_net_put(e, n * way, iu[k + wide], iv[k + wide], head, hand, turned and not laid)
					_net_put(d, n * way, iu[k + wide + 1], iv[k + wide + 1], head, hand, turned and not laid)
					next = 2
				if ObjectRecipe.same_point(net.at, k, k + wide + 1): # where corners meet in one point there is nothing to see
					continue
				var lower: bool = not (ObjectRecipe.same_point(net.at, k, k + 1) or ObjectRecipe.same_point(net.at, k + 1, k + wide + 1))
				var upper: bool = not (ObjectRecipe.same_point(net.at, k, k + wide) or ObjectRecipe.same_point(net.at, k + wide, k + wide + 1))
				if side == 0 and lower:
					_tri(i, i + 1, i + next + 1)
				if upper:
					_tri(i, i + next + 1 if side == 0 else i + next, i + next if side == 0 else i + next + 1)
				if side == 1 and lower:
					_tri(i, i + next + 1, i + 1)
	var rims: PackedStringArray = PackedStringArray(["bottom", "right", "top", "left"])
	var starts: PackedInt32Array = PackedInt32Array([0, wide - 1, (high - 1) * wide, 0])
	for rim: int in 4:
		if hide.has(rims[rim]) or (net.along if rim % 2 == 0 else net.around):
			continue
		var from: int = starts[rim]
		var step: int = 1 if rim % 2 == 0 else wide
		var first: int = _n
		var many: int = wide if rim % 2 == 0 else high
		for j: int in many:
			var k: int = from + step * j
			var w: Vector3 = Vector3(net.up[k * 3], net.up[k * 3 + 1], net.up[k * 3 + 2]) if rim % 2 == 0 else Vector3(net.over[k * 3], net.over[k * 3 + 1], net.over[k * 3 + 2])
			var out: Vector3 = (w - look[k] * w.dot(look[k])).normalized() * (1.0 if rim == 1 or rim == 2 else -1.0)
			var run: float = u[k] if rim % 2 == 0 else v[k]
			var one: int = maxi(j - 1, 0) * step + from
			var two: int = mini(j + 1, many - 1) * step + from
			var goes_on: bool = u[two] >= u[one] if rim % 2 == 0 else v[two] >= v[one] # laid on from in front, a picture may run against the rim
			var along: Vector3 = _along((at[two] - at[one]) * (1.0 if goes_on else -1.0), out)
			var hand: float = 1.0 if out.cross(along).dot(look[k]) >= 0.0 else -1.0
			for down: float in PackedFloat64Array([0.0, p.form.size[0]]):
				if turned:
					_put(at[k] - look[k] * down, out, -down, run, look[k], -hand)
				else:
					_put(at[k] - look[k] * down, out, run, -down, along, hand)
		for j: int in many - 1:
			var i: int = first + 2 * j
			if rim < 2:
				_quad(i, i + 1, i + 3, i + 2)
			else:
				_quad(i, i + 2, i + 3, i + 1)


## Which way a picture runs that is laid on a face: `t` and `s` are two ways along it, `a` and `b` how far one goes in the picture along
## each. The fourth number is -1 where the picture lies mirrored.
static func _laid(t: Vector3, s: Vector3, a: Vector2, b: Vector2) -> Vector4:
	var turn: float = a.cross(b)
	if absf(turn) < 1e-12:
		return Vector4(t.x, t.y, t.z, 1.0)
	var on: Vector3 = ((t * b.y - s * a.y) * signf(turn)).normalized() # of length one: in a net of small meshes it would pass for none
	return Vector4(on.x, on.y, on.z, signf(turn))


## A point of a shell's face: `across` the way its row goes, `way` 1 on the front and -1 on the back.
func _net_put(at: Vector3, n: Vector3, u: float, v: float, across: Vector3, way: float, turned: bool) -> void:
	var t: Vector3 = _along(across, n)
	if turned:
		_put(at, n, v, u, n.cross(t) * way, -way)
	else:
		_put(at, n, u, v, t, way)


# ---------------------------------------------------------------- tube

## A bar drawn along a path, mitred at its corners: a pipe, a square or flat bar, or a moulding with an outline of its own.
func _tube(p: ObjectRecipe.Part, level: int) -> void:
	var f: ObjectRecipe.Form = p.form
	var bent: PackedFloat64Array = ObjectRecipe.bent(f.path, f.bend, level)
	var closed: bool = ObjectRecipe.ring(bent)
	var path: PackedVector3Array = PackedVector3Array()
	var _error: int = path.resize(int(bent.size() / 3.0))
	for k: int in path.size():
		path[k] = Vector3(bent[k * 3], bent[k * 3 + 1], bent[k * 3 + 2])
	var segments: int = path.size() - 1
	# Which way each stretch runs, and the axes across it: turned from one stretch to the next as little as they can be.
	var ways: PackedVector3Array = PackedVector3Array()
	var sides: PackedVector3Array = PackedVector3Array()
	_error = ways.resize(segments)
	_error = sides.resize(segments)
	var way: Vector3 = Vector3.ZERO
	for k: int in range(segments - 1, -1, -1): # a bend that takes a whole straight leaves two points in one place: that one runs as the next
		if path[k].distance_squared_to(path[k + 1]) > 1e-12:
			way = (path[k + 1] - path[k]).normalized()
		ways[k] = way
	for k: int in segments:
		if ways[k] == Vector3.ZERO:
			ways[k] = ways[k - 1] if k > 0 else Vector3.RIGHT
		if k == 0:
			sides[k] = ways[k].cross(Vector3.BACK if absf(ways[k].y) > 0.95 else Vector3.UP).normalized()
			continue
		var axis: Vector3 = ways[k - 1].cross(ways[k])
		var s: float = axis.length()
		sides[k] = sides[k - 1] if s <= 1e-6 else sides[k - 1].rotated(axis / s, atan2(s, ways[k - 1].dot(ways[k]))).normalized()
	if f.points.is_empty():
		_bar(p, level, path, ways, sides, closed)
	else:
		_moulding(ObjectRecipe.flat(f.points, level), path, ways, sides, closed)


## The plane two stretches meet in at a point of the path, by its normal; nothing at the ends.
static func _joint(k: int, ways: PackedVector3Array, closed: bool) -> Vector3:
	var n: int = ways.size()
	if not closed and (k == 0 or k == n):
		return Vector3.ZERO
	return (ways[(k + n - 1) % n] + ways[k % n]).normalized()


## The outline of a bar across its path (side, up), with its normals: four numbers a point.
static func _section(p: ObjectRecipe.Part, level: int) -> PackedFloat64Array:
	var n: int = ObjectRecipe.tube_sides(p, level)
	var r: float = 0.01 if is_nan(p.form.radius) else p.form.radius
	var out: PackedFloat64Array = PackedFloat64Array()
	if p.common.section == &"round":
		for k: int in n:
			var c: float = cos(k / float(n) * TAU)
			var s: float = sin(k / float(n) * TAU)
			out.append_array([c * r, s * r, c, s])
		return out
	var t: float = (r if is_nan(p.form.thick) else p.form.thick) / 2.0 if p.common.section == &"flat" else r
	if n == 4:
		return PackedFloat64Array([r, -t, 0.707, -0.707, r, t, 0.707, 0.707, -r, t, -0.707, 0.707, -r, -t, -0.707, -0.707])
	var e: float = minf(r, t) * 0.25
	return PackedFloat64Array([r, -t + e, 1.0, 0.0, r, t - e, 1.0, 0.0, r - e, t, 0.0, 1.0, -r + e, t, 0.0, 1.0, -r, t - e, -1.0, 0.0, -r, -t + e, -1.0, 0.0, -r + e, -t, 0.0, -1.0, r - e, -t, 0.0, -1.0])


func _bar(p: ObjectRecipe.Part, level: int, path: PackedVector3Array, ways: PackedVector3Array, sides: PackedVector3Array, closed: bool) -> void:
	var section: PackedFloat64Array = _section(p, level)
	var n: int = section.size() >> 2
	var segments: int = ways.size()
	var around: float = 0.0
	for k: int in n:
		var o: int = (k + 1) % n * 4
		around += Vector2(section[k * 4] - section[o], section[k * 4 + 1] - section[o + 1]).length()
	_room(segments * 2 * (n + 1) + 2 * n, 2 * n * segments + 2 * n)
	var run: float = 0.0
	for k: int in segments:
		var d: Vector3 = ways[k]
		var side: Vector3 = sides[k]
		var up: Vector3 = side.cross(d)
		var first: int = _n
		for end: int in 2:
			var plane: Vector3 = _joint(k + end, ways, closed)
			var smooth: bool = plane != Vector3.ZERO and ways[(k + end + segments - 1) % segments].dot(ways[(k + end) % segments]) > 0.8
			if end == 1:
				run += path[k].distance_to(path[k + 1])
			for w: int in n + 1:
				var c: int = w % n * 4
				var o: Vector3 = side * section[c] + up * section[c + 1]
				var normal: Vector3 = side * section[c + 2] + up * section[c + 3]
				if plane != Vector3.ZERO:
					o -= d * (o.dot(plane) / d.dot(plane))
					if smooth:
						normal = (normal - plane * normal.dot(plane)).normalized()
				_put(path[k + end] + o, normal, run, w / float(n) * around, _along(d, normal), 1.0)
		for w: int in n:
			var a: int = first + w
			var b: int = first + n + 1 + w
			_quad(a, b, b + 1, a + 1)
	if closed:
		return
	for end: int in 2:
		var d: Vector3 = ways[(segments - 1) * end]
		var side: Vector3 = sides[(segments - 1) * end]
		var up: Vector3 = side.cross(d)
		var normal: Vector3 = d if end == 1 else -d
		var t: Vector3 = _along(Vector3.RIGHT, normal)
		var first: int = _n
		for w: int in n:
			var o: Vector3 = side * section[w * 4] + up * section[w * 4 + 1]
			_put(path[segments * end] + o, normal, o.x, o.y + o.z, t, 1.0 if normal.cross(t).dot(Vector3(0.0, 1.0, 1.0)) >= 0.0 else -1.0)
		for w: int in range(1, n - 1):
			if end == 1:
				_tri(first, first + w + 1, first + w)
			else:
				_tri(first, first + w, first + w + 1)


## An outline (side, up) drawn along a path: mouldings, casings, gutters.
func _moulding(line: PackedFloat64Array, path: PackedVector3Array, ways: PackedVector3Array, sides: PackedVector3Array, closed: bool) -> void:
	var n: int = int(line.size() / 6.0)
	var segments: int = ways.size()
	_room(segments * 4 * n + 2 * n, 2 * n * segments + 2 * n)
	var run: float = 0.0
	for k: int in segments:
		var d: Vector3 = ways[k]
		var side: Vector3 = sides[k]
		var up: Vector3 = side.cross(d)
		var length: float = path[k].distance_to(path[k + 1])
		var planes: PackedVector3Array = PackedVector3Array([_joint(k, ways, closed), _joint(k + 1, ways, closed)])
		var around: float = 0.0
		for w: int in n:
			var a: int = w * 6
			var b: int = (w + 1) % n * 6
			var l: float = Vector2(line[b] - line[a], line[b + 1] - line[a + 1]).length()
			var na: Vector3 = side * line[a + 4] + up * line[a + 5]
			var nb: Vector3 = side * line[b + 2] + up * line[b + 3]
			var first: int = _n
			for end: int in 2:
				_put(path[k + end] + _mitred(side * line[a] + up * line[a + 1], d, planes[end]), na, run + end * length, around, d, 1.0)
				_put(path[k + end] + _mitred(side * line[b] + up * line[b + 1], d, planes[end]), nb, run + end * length, around + l, d, 1.0)
			_quad(first, first + 2, first + 3, first + 1)
			around += l
		run += length
	if closed:
		return
	var plain: PackedFloat64Array = PackedFloat64Array()
	for w: int in n:
		plain.append_array(line.slice(w * 6, w * 6 + 2))
	var faces: PackedInt32Array = cut(plain, [0, n])
	for end: int in 2:
		var d: Vector3 = ways[(segments - 1) * end]
		var side: Vector3 = sides[(segments - 1) * end]
		var up: Vector3 = side.cross(d)
		_flat_face(faces, end == 0)
		for w: int in n:
			_put(path[segments * end] + side * plain[w * 2] + up * plain[w * 2 + 1], d if end == 1 else -d, plain[w * 2], plain[w * 2 + 1], side, -1.0 if end == 1 else 1.0)


## A point beside the path moved along it into the plane of a joint.
static func _mitred(o: Vector3, d: Vector3, plane: Vector3) -> Vector3:
	return o if plane == Vector3.ZERO else o - d * (o.dot(plane) / d.dot(plane))


# ---------------------------------------------------------------- sheet, card

func _sheet(p: ObjectRecipe.Part, level: int) -> void:
	var f: ObjectRecipe.Form = p.form
	var c: PackedVector3Array = PackedVector3Array()
	var _error: int = c.resize(4)
	for k: int in 4:
		c[k] = Vector3(f.points[k][0], f.points[k][1], f.points[k][2])
	var n: int = 1 if p.common.flat or level == 2 else 2 if level == 1 else 6
	var sag: float = f.sag if level < 2 else 0.0
	var half: float = (f.size[0] if is_nan(f.thick) else f.thick) / 2.0
	var lu: float = c[0].distance_to(c[1])
	var lv: float = c[0].distance_to(c[3])
	_room(2 * (n + 1) * (n + 1) + 16 * n, 4 * n * n + 8 * n)
	var face: Vector3 = (c[3] - c[1]).cross(c[2] - c[0]).normalized() # for a panel whose two corners meet: there is no other normal there
	var lifts: PackedVector3Array = PackedVector3Array()
	_error = lifts.resize((n + 1) * (n + 1))
	# The two ways along the cloth come from its sum, not from a small step: 32 bits hold no thousandth of a metre well.
	for j: int in n + 1:
		for i: int in n + 1:
			var s: float = i / float(n)
			var t: float = j / float(n)
			var at: Vector3 = c[0].lerp(c[1], s).lerp(c[3].lerp(c[2], s), t)
			var u: Vector3 = (c[1] - c[0]).lerp(c[2] - c[3], t)
			var v: Vector3 = (c[3] - c[0]).lerp(c[2] - c[1], s)
			at.y -= sag * 16.0 * s * (1.0 - s) * t * (1.0 - t)
			u.y -= sag * 16.0 * (1.0 - 2.0 * s) * t * (1.0 - t)
			v.y -= sag * 16.0 * s * (1.0 - s) * (1.0 - 2.0 * t)
			var normal: Vector3 = v.cross(u).normalized()
			if normal == Vector3.ZERO:
				normal = face
			lifts[j * (n + 1) + i] = normal * half
			_put(at + lifts[j * (n + 1) + i], normal, s * lu, t * lv, _along(u, normal), -1.0)
	var wide: int = n + 1
	var first: int = _n - wide * wide
	for j: int in n:
		for i: int in n:
			var k: int = first + j * wide + i
			_quad(k, k + wide, k + wide + 1, k + 1)
	if level == 2:
		return
	for k: int in wide * wide:
		var g: Vector4 = _g[first + k]
		var o: Vector2 = _t[first + k]
		_put(_p[first + k] - lifts[k] * 2.0, -_q[first + k], o.x, -o.y, Vector3(g.x, g.y, g.z), 1.0)
	var under: int = first + wide * wide
	for j: int in n:
		for i: int in n:
			var k: int = under + j * wide + i
			_quad(k, k + 1, k + wide + 1, k + wide)
	if level > 0:
		return
	_hem(first, 0, 1, n, lifts, half)
	_hem(first, n, wide, n, lifts, half)
	_hem(first, wide * wide - 1, -1, n, lifts, half)
	_hem(first, n * wide, -wide, n, lifts, half)


## The edge of a sheet along one of its four sides: `from` the first point of its upper face, which begins at `first`, `step` to the next.
func _hem(first: int, from: int, step: int, count: int, lifts: PackedVector3Array, half: float) -> void:
	for k: int in count:
		var a: int = from + step * k
		var b: int = a + step
		var way: Vector3 = _p[first + b] - lifts[b] - _p[first + a] + lifts[a] # along the cloth's middle
		var out: Vector3 = _q[first + a].cross(way).normalized()
		if out == Vector3.ZERO: # a side of no length
			out = _along(Vector3.UP, _q[first + a])
		var next: int = _n
		for q: int in 4:
			var o: int = a if q < 2 else b
			var up: float = 1.0 if q == 0 or q == 3 else -1.0
			var uv: Vector2 = _t[first + o]
			var face: Vector3 = _q[first + o]
			var on: Vector3 = way if step > 0 else -way # along the cloth, as its texture grows
			if absi(step) == 1:
				var t: Vector3 = _along(on, out)
				_put(_p[first + o] - lifts[o] * (1.0 - up), out, uv.x, -uv.y + up * half, t, 1.0 if out.cross(t).dot(face) >= 0.0 else -1.0)
			else: # the texture goes across the edge as well as along it
				var t: Vector3 = _along(face, out)
				_put(_p[first + o] - lifts[o] * (1.0 - up), out, uv.x + up * half, -uv.y, t, 1.0 if out.cross(t).dot(on) >= 0.0 else -1.0)
		_quad(next, next + 3, next + 2, next + 1)


func _card(p: ObjectRecipe.Part) -> void:
	var w: float = p.form.size[0]
	var h: float = p.form.size[1]
	_room(4, 2)
	for k: int in 4:
		var x: float = 0.0 if k == 0 or k == 3 else 1.0
		var y: float = 0.0 if k < 2 else 1.0
		_put(Vector3((x - 0.5) * w, y * h, 0.0), Vector3.BACK, x, y - 1.0, Vector3.RIGHT, 1.0)
	_quad(0, 1, 2, 3)
