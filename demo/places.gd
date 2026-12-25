class_name DemoPlaces
extends RefCounted
## The four places of the studio (studio/js/scenes.js) in a simple form: a room, a front, a lot and a stretch of street. All of it is data:
## walls that openings cut, scenery made of the same shapes and materials as the objects, and the objects with where they stand.


## A straight wall: `at` the middle of its foot; its +z looks outside.
class Wall extends RefCounted:
	var at: Vector3
	var turn: float
	var length: float
	var high: float
	var thick: float
	var outside: String
	var inside: String
	## How much shorter its inner skin is at each end, where another wall meets it.
	var inset: float = 0.0
	## A piece missing from its top, for a stair that arrives: from and to along the wall, and down to which height.
	var notch: Vector3 = Vector3.ZERO


## An object of the place. On a wall it stands `along` from the wall's middle; else `at` (x, z) on the ground, or along a `path`.
class Item extends RefCounted:
	var id: StringName
	var values: Dictionary[StringName, Variant] = {}
	var seed_number: int = 1
	var wall: int = -1
	var along: float = 0.0
	var at: Vector2 = Vector2.ZERO
	var y: float = 0.0
	var turn: float = 0.0
	var path: PackedVector2Array = PackedVector2Array()
	## Its lamps are on by day too.
	var on: bool = false


class Place extends RefCounted:
	var title: String
	var walls: Array[Wall] = []
	var parts: Array[Dictionary] = []
	var items: Array[Item] = []
	## Rooms behind windows that are lit at night.
	var rooms: Array[AABB] = []
	var eye: Vector3
	var target: Vector3
	var fov: float = 34.0
	var near_eye: Vector3
	var near_target: Vector3
	## Walls that stand between the eye and the room are not drawn.
	var cutaway: bool = false


static func names() -> Array[StringName]:
	return [&"room", &"facade", &"lot", &"street"]


static func place(which: StringName) -> Place:
	match which:
		&"facade": return _facade()
		&"lot": return _lot()
		&"street": return _street()
	return _room()


# ---------------------------------------------------------------- pieces of scenery

static func _box(size: Vector3, at: Vector3, material: String, rounding: float = 0.0) -> Dictionary:
	return {"shape": "box", "size": [size.x, size.y, size.z], "at": [at.x, at.y, at.z], "round": rounding, "material": material, "levels": [0, 2], "joined": true}


## A slab whose top is at `y`.
static func _slab(x0: float, x1: float, z0: float, z1: float, y: float, thick: float, material: String) -> Dictionary:
	return _box(Vector3(x1 - x0, thick, z1 - z0), Vector3((x0 + x1) / 2.0, y - thick, (z0 + z1) / 2.0), material)


static func _wall(at: Vector3, turn: float, length: float, high: float, thick: float, outside: String, inside: String, inset: float) -> Wall:
	var w: Wall = Wall.new()
	w.at = at
	w.turn = turn
	w.length = length
	w.high = high
	w.thick = thick
	w.outside = outside
	w.inside = inside
	w.inset = inset
	return w


static func _hung(id: StringName, wall: int, along: float, y: float, values: Dictionary[StringName, Variant], seed_number: int = 1) -> Item:
	var i: Item = Item.new()
	i.id = id
	i.wall = wall
	i.along = along
	i.y = y
	i.values = values
	i.seed_number = seed_number
	return i


static func _stood(id: StringName, at: Vector2, y: float, turn: float, values: Dictionary[StringName, Variant], seed_number: int = 1) -> Item:
	var i: Item = Item.new()
	i.id = id
	i.at = at
	i.y = y
	i.turn = turn
	i.values = values
	i.seed_number = seed_number
	return i


static func _run(id: StringName, path: PackedVector2Array, values: Dictionary[StringName, Variant]) -> Item:
	var i: Item = Item.new()
	i.id = id
	i.path = path
	i.values = values
	return i


## What a house is told.
class House extends RefCounted:
	var x: float
	var z: float
	var w: float
	var d: float
	var floors: int = 1
	var rise: float = 3.0
	var outside: String = "wall_render"
	var base: float = 0.15
	var parapet: float = 0.5
	var cells: int = 2
	var lit: Array[int] = []
	var gap: Vector2 = Vector2.ZERO

	func _init(at_x: float, at_z: float, wide: float, deep: float) -> void:
		x = at_x
		z = at_z
		w = wide
		d = deep


## Four walls (front, back, right, left), floors, a flat roof with its parapet, and rooms that can be lit at night.
static func _house(p: Place, h: House) -> void:
	const T: float = 0.2
	var high: float = h.floors * h.rise + h.base
	var all: float = high + h.parapet
	var trim: String = "concrete_fair"
	p.walls.append(_wall(Vector3(h.x, 0.0, h.z + h.d / 2.0 - T / 2.0), 0.0, h.w, all, T, h.outside, "wall_paint", T))
	p.walls.append(_wall(Vector3(h.x, 0.0, h.z - h.d / 2.0 + T / 2.0), 180.0, h.w, all, T, h.outside, "wall_paint", T))
	p.walls.append(_wall(Vector3(h.x + h.w / 2.0 - T / 2.0, 0.0, h.z), 90.0, h.d - 2.0 * T + 0.04, all, T, h.outside, "wall_paint", 0.02))
	p.walls.append(_wall(Vector3(h.x - h.w / 2.0 + T / 2.0, 0.0, h.z), -90.0, h.d - 2.0 * T + 0.04, all, T, h.outside, "wall_paint", 0.02))
	if h.gap != Vector2.ZERO:
		p.walls[-2].notch = Vector3(h.z - h.gap.y, h.z - h.gap.x, high)
	for f: int in h.floors + 1:
		p.parts.append(_slab(h.x - h.w / 2.0 + T, h.x + h.w / 2.0 - T, h.z - h.d / 2.0 + T, h.z + h.d / 2.0 - T, h.base + f * h.rise, 0.16 if f > 0 else h.base, "concrete_fair" if f == h.floors else "floor_planks"))
	for way: float in [-1.0, 1.0]:
		p.parts.append(_box(Vector3(h.w + 0.06, 0.05, T + 0.08), Vector3(h.x, all, h.z + way * (h.d / 2.0 - T / 2.0)), trim, 0.008))
	var from: float = h.z - h.d / 2.0 + T - 0.05
	var to: float = h.z + h.d / 2.0 - T + 0.05
	p.parts.append(_box(Vector3(T + 0.08, 0.05, to - from), Vector3(h.x - h.w / 2.0 + T / 2.0, all, h.z), trim, 0.008))
	var stretches: Array[Vector2] = [Vector2(from, to)]
	if h.gap != Vector2.ZERO:
		stretches = [Vector2(from, h.gap.x), Vector2(h.gap.y, to)]
	for q: Vector2 in stretches:
		p.parts.append(_box(Vector3(T + 0.08, 0.05, q.y - q.x), Vector3(h.x + h.w / 2.0 - T / 2.0, all, (q.x + q.y) / 2.0), trim, 0.008))
	var wide: float = (h.w - 2.0 * T) / h.cells
	for f: int in h.floors:
		for c: int in h.cells:
			var cx: float = h.x - h.w / 2.0 + T + wide * (c + 0.5)
			var y: float = h.base + f * h.rise
			if c > 0:
				p.parts.append(_box(Vector3(0.1, h.rise - 0.16, h.d - 2.0 * T), Vector3(cx - wide / 2.0, y, h.z), "wall_paint"))
			if h.lit.has(f * h.cells + c):
				var size: Vector3 = Vector3(wide - 0.14, h.rise - 0.18, h.d - 2.0 * T - 0.02)
				p.rooms.append(AABB(Vector3(cx - size.x / 2.0, y + 0.005, h.z - size.z / 2.0), size))


# ---------------------------------------------------------------- the four places

static func _room() -> Place:
	const W: float = 6.4
	const D: float = 4.8
	const H: float = 2.7
	const T: float = 0.15
	const X: float = W / 2.0
	const Z: float = D / 2.0
	var p: Place = Place.new()
	p.title = "Um cômodo com paredes"
	p.cutaway = true
	p.walls = [
		_wall(Vector3(0.0, 0.0, -Z - T / 2.0), 180.0, W + 2.0 * T, H, T, "wall_render", "wall_paint", T),
		_wall(Vector3(-X - T / 2.0, 0.0, 0.0), -90.0, D + 0.04, H, T, "wall_render", "wall_paint_deep", 0.02),
		_wall(Vector3(X + T / 2.0, 0.0, 0.0), 90.0, D + 0.04, H, T, "wall_render", "wall_paint", 0.02),
		_wall(Vector3(0.0, 0.0, Z + T / 2.0), 0.0, W + 2.0 * T, H, T, "wall_render", "wall_paint", T),
	]
	p.parts = [_slab(-X, X, -Z, Z, 0.0, 0.12, "floor_planks"), _box(Vector3(W, 0.08, 0.014), Vector3(0.0, 0.0, -Z + 0.007), "painted_white", 0.003), _box(Vector3(0.014, 0.08, D), Vector3(-X + 0.007, 0.0, 0.0), "painted_white", 0.003)]
	var lamp: Item = _stood(&"floor_lamp", Vector2(-2.72, -1.86), 0.0, 0.0, {})
	lamp.on = true
	p.items = [
		_stood(&"sofa", Vector2(-2.4, 0.35), 0.0, 90.0, {&"w": 2.9, &"chaise": "right", &"pillows": 3, &"place": 0.7}, 3),
		lamp,
		_stood(&"table", Vector2(1.45, 0.85), 0.0, 0.0, {&"w": 2.0, &"d": 0.95, &"shape": "soft", &"legs": "splayed"}),
		_stood(&"bookshelf", Vector2(1.85, -2.19), 0.0, 0.0, {&"w": 2.4, &"h": 2.15, &"base": "doors", &"bay": 0.8}, 5),
		_hung(&"casement", 0, 0.95, 0.0, {&"w": 2.1, &"h": 1.35, &"sill": 0.95, &"leaf": 0.7}),
		_hung(&"casement", 1, 0.35, 0.0, {&"w": 1.6, &"h": 1.4, &"sill": 1.0, &"arch": 0.35, &"bars": 2, &"metal": "painted_white"}),
	]
	p.eye = Vector3(6.6, 6.0, 9.4)
	p.target = Vector3(0.0, 0.62, -0.1)
	p.fov = 33.0
	p.near_eye = Vector3(2.6, 1.6, 2.3)
	p.near_target = Vector3(-1.5, 0.8, -1.2)
	return p


static func _facade() -> Place:
	var p: Place = Place.new()
	p.title = "Uma fachada com vãos"
	var h: House = House.new(0.0, -4.0, 13.0, 8.0)
	h.floors = 3
	h.cells = 4
	h.base = 0.5
	h.lit = [0, 1, 3, 5, 6, 8, 11]
	_house(p, h)
	for f: int in [1, 2]:
		for c: int in 4:
			var tall: bool = f == 1
			p.items.append(_hung(&"casement", 0, -4.8 + c * 3.2, 0.5 + f * 3.0, {&"w": 1.45 if tall else 1.5, &"h": 1.9 if tall else 1.35, &"sill": 0.45 if tall else 1.0, &"bars": 2 if tall else 1, &"shutter": tall, &"metal": "painted_white", &"timber": "painted_sage", &"setback": 0.55}, f * 4 + c))
	for along: float in [-4.35, 4.35]:
		p.items.append(_hung(&"casement", 0, along, 0.5, {&"w": 2.6, &"h": 2.35, &"sill": 0.25, &"arch": 0.55, &"bars": 2, &"metal": "painted_white", &"leaf": 0.65}))
	p.items.append(_hung(&"casement", 0, 0.0, 0.5, {&"w": 1.6, &"h": 2.6, &"sill": 0.0, &"arch": 0.4, &"bars": 3, &"metal": "painted_white", &"leaf": 0.75}))
	p.items.append(_stood(&"stair_straight", Vector2(0.0, 0.46), 0.0, 0.0, {&"w": 2.4, &"h": 0.5, &"l": 0.6, &"rail": "none", &"tread": "granite_grey", &"body": "concrete_fair"}))
	for y: float in [3.4, 6.4, 9.42]:
		p.parts.append(_box(Vector3(13.08, 0.16, 0.07), Vector3(0.0, y, 0.035), "concrete_fair", 0.01))
	p.parts.append_array([
		_box(Vector3(13.06, 0.5, 0.05), Vector3(0.0, 0.0, 0.025), "concrete_dark", 0.006), _slab(-12.0, 12.0, 0.0, 3.2, 0.0, 0.12, "paving"),
		_box(Vector3(24.0, 0.15, 0.14), Vector3(0.0, -0.15, 3.27), "kerb", 0.015), _slab(-12.0, 12.0, 3.34, 10.0, -0.13, 0.12, "asphalt"),
		_slab(-12.0, 12.0, -9.0, 0.0, -0.01, 0.1, "concrete_dark"),
	])
	p.eye = Vector3(9.5, 6.2, 21.0)
	p.target = Vector3(0.0, 4.7, -0.5)
	p.near_eye = Vector3(2.9, 5.1, 6.0)
	p.near_target = Vector3(-0.4, 4.75, 0.0)
	return p


static func _lot() -> Place:
	var p: Place = Place.new()
	p.title = "Um lote com cerca, casa e escada para o terraço"
	var h: House = House.new(-0.9, -4.6, 8.4, 6.8)
	h.parapet = 0.9
	h.outside = "wall_render_deep"
	h.lit = [0, 1]
	h.gap = Vector2(-7.3, -6.25)
	_house(p, h)
	p.parts.append_array([
		_slab(3.3, 4.72, -7.4, -6.1, 3.15, 0.18, "concrete_fair"), _box(Vector3(0.12, 1.0, 1.3), Vector3(4.72, 3.15, -6.75), "wall_render_deep", 0.008),
		_box(Vector3(1.48, 1.0, 0.12), Vector3(4.04, 3.15, -7.4), "wall_render_deep", 0.008), _box(Vector3(0.16, 2.97, 0.16), Vector3(4.62, 0.0, -7.32), "concrete_fair"),
		_slab(-1.7, 0.1, -1.2, 7.4, 0.03, 0.13, "paving"), _slab(-5.1, 5.6, -1.2, 0.9, 0.05, 0.15, "floor_porcelain_light"), _slab(-9.0, 9.0, 7.4, 10.0, 0.0, 0.12, "paving"),
		_box(Vector3(18.0, 0.15, 0.14), Vector3(0.0, -0.15, 10.07), "kerb", 0.015), _slab(-9.0, 9.0, 10.14, 14.0, -0.13, 0.12, "asphalt"), _slab(-9.0, 9.0, -9.5, 7.4, 0.0, 0.1, "grass"),
	])
	p.items = [
		_hung(&"casement", 0, -2.1, 0.15, {&"w": 2.4, &"h": 2.15, &"sill": 0.0, &"leaf": 0.6, &"shutter": false, &"metal": "alu_bronze"}),
		_hung(&"casement", 0, 2.1, 0.15, {&"w": 1.8, &"h": 1.4, &"sill": 0.95, &"metal": "alu_bronze", &"bars": 1}),
		_stood(&"stair_straight", Vector2(4.1, -3.55), 0.0, 0.0, {&"w": 1.1, &"h": 3.15, &"l": 5.1, &"structure": "beams", &"body": "iron_black", &"risers": false, &"rail": "both", &"tread": "teak"}),
		_stood(&"table", Vector2(-3.3, -0.05), 0.05, 0.0, {&"w": 2.0, &"d": 0.9, &"legs": "portal", &"frame": "iron_black", &"top": "teak"}),
		_run(&"fence_picket", PackedVector2Array([Vector2(-7.6, -8.6), Vector2(-7.6, 7.0), Vector2(-1.95, 7.0)]), {&"h": 1.1, &"cap": "pyramid"}),
		_run(&"fence_picket", PackedVector2Array([Vector2(0.35, 7.0), Vector2(7.6, 7.0), Vector2(7.6, -8.6)]), {&"h": 1.1, &"cap": "pyramid"}),
	]
	p.eye = Vector3(13.5, 9.2, 19.5)
	p.target = Vector3(0.0, 0.7, -0.4)
	p.near_eye = Vector3(4.2, 1.7, 10.4)
	p.near_target = Vector3(-1.0, 1.1, 1.6)
	return p


static func _street() -> Place:
	var p: Place = Place.new()
	p.title = "Um trecho de rua"
	var a: House = House.new(-9.5, -7.6, 8.0, 7.0)
	a.floors = 2
	a.base = 0.5
	a.lit = [0, 3]
	var b: House = House.new(0.0, -7.9, 9.0, 7.0)
	b.base = 0.32
	b.parapet = 0.7
	b.outside = "wall_render_deep"
	b.lit = [0, 1]
	var c: House = House.new(9.6, -7.6, 7.6, 7.0)
	c.floors = 2
	c.base = 0.5
	c.outside = "wall_paint_deep"
	c.lit = [1, 2]
	for h: House in [a, b, c] as Array[House]:
		_house(p, h)
	for f: int in 2:
		for way: float in [-1.0, 1.0]:
			p.items.append(_hung(&"casement", 0, way * 2.0, 0.5 + f * 3.0, {&"w": 1.7, &"h": 1.3 if f > 0 else 1.7, &"sill": 1.0 if f > 0 else 0.6, &"bars": 1, &"shutter": f == 1, &"metal": "painted_white", &"timber": "painted_navy"}))
			p.items.append(_hung(&"casement", 8, way * 1.9, 0.5 + f * 3.0, {&"w": 1.4, &"h": 1.5, &"sill": 0.9, &"metal": "graphite", &"leaf": 0.7}))
	for along: float in [-2.2, 2.2]:
		p.items.append(_hung(&"casement", 4, along, 0.32, {&"w": 2.2, &"h": 1.6, &"sill": 0.85, &"arch": 0.35, &"bars": 2, &"metal": "painted_white", &"leaf": 0.55}))
	p.items.append(_run(&"fence_picket", PackedVector2Array([Vector2(-13.4, -1.5), Vector2(-5.6, -1.5)]), {&"h": 1.0, &"head": "round", &"cap": "ball"}))
	for x: float in [-5.0, 0.9]:
		p.items.append(_run(&"fence_picket", PackedVector2Array([Vector2(x, -1.5), Vector2(x + 4.1, -1.5)]), {&"h": 1.25, &"head": "gothic", &"kerb": 0.3, &"dip": 0.12, &"stone": "granite_beige", &"wood": "painted_sage"}))
	p.items.append(_run(&"fence_picket", PackedVector2Array([Vector2(5.8, -1.5), Vector2(13.4, -1.5)]), {&"h": 1.4, &"slat": 0.1, &"gap": 0.02, &"head": "flat", &"cap": "flat", &"wood": "teak"}))
	p.parts.append_array([
		_slab(-15.0, 15.0, -1.3, 1.2, 0.0, 0.12, "paving"), _box(Vector3(30.0, 0.15, 0.14), Vector3(0.0, -0.15, 1.27), "kerb", 0.015),
		_slab(-15.0, 15.0, 1.34, 7.9, -0.13, 0.12, "asphalt"), _box(Vector3(30.0, 0.15, 0.14), Vector3(0.0, -0.15, 7.97), "kerb", 0.015),
		_slab(-15.0, 15.0, 8.04, 10.6, 0.0, 0.12, "paving"), _slab(-0.8, 0.8, -4.4, -1.3, 0.02, 0.12, "paving"), _slab(-15.0, 15.0, -11.5, -1.3, 0.0, 0.1, "grass"),
	])
	for k: int in 9:
		p.parts.append(_slab(-13.0 + k * 3.2, -11.2 + k * 3.2, 4.55, 4.67, -0.127, 0.004, "road_paint"))
	p.eye = Vector3(15.5, 9.0, 21.0)
	p.target = Vector3(0.4, 1.2, -2.6)
	p.fov = 36.0
	p.near_eye = Vector3(4.4, 1.65, 3.6)
	p.near_target = Vector3(-3.6, 1.5, -3.4)
	return p
