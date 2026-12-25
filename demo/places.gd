class_name DemoPlaces
extends RefCounted
## The four places of the studio: a room, a front, a lot and a stretch of street. They come from the studio itself, as data (places.json, made
## by from_studio.mjs): walls that openings cut, scenery made of the same shapes and materials as the objects, and the objects with where
## they stand.

const FILE: String = "res://places.json"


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
	var inset: float
	## A piece missing from its top, for a stair that arrives: from and to along the wall, and down to which height.
	var notch: Vector3 = Vector3.ZERO


## An object of the place. On a wall it is `along` from the wall's middle and `y` over its foot; else at `at` (x, z), or along a `path`.
class Item extends RefCounted:
	var id: StringName
	var values: Dictionary[StringName, Variant] = {}
	var seed_number: int
	var wall: int
	var along: float
	var at: Vector2
	var y: float
	var turn: float
	var path: PackedVector2Array = PackedVector2Array()
	## How far each moving thing is open.
	var shares: Dictionary[StringName, float] = {}
	## Its lamps are on.
	var on: bool


## A floor to stand on: x and z, and its height.
class Floor extends RefCounted:
	var area: Rect2
	var y: float


class Eye extends RefCounted:
	var from: Vector3
	var to: Vector3
	var fov: float


class Place extends RefCounted:
	var title: String
	var walls: Array[Wall] = []
	var parts: Array[Dictionary] = []
	var items: Array[Item] = []
	var floors: Array[Floor] = []
	var ceiling: float
	## Rooms behind windows that are lit at night.
	var rooms: Array[AABB] = []
	## Lawns, and where no blade grows on them.
	var grass: Array[Rect2] = []
	var bare: Array[Rect2] = []
	## Light that comes from all round, beside the sky's, by day and by night.
	var fill: Array[Vector3] = []
	## A room is looked at alone, before a plain wall; the others stand under the sky.
	var plain: bool
	## Walls that stand between the eye and the room are not drawn.
	var cutaway: bool
	var skirting: bool
	var far: Eye
	var near: Eye


static func names() -> Array[StringName]:
	return [&"room", &"facade", &"lot", &"street"]


static func place(which: StringName) -> Place:
	var p: Place = Place.new()
	var read: Variant = JSON.parse_string(FileAccess.get_file_as_string(FILE))
	if not read is Dictionary:
		push_error("no %s" % FILE)
		return p
	var all: Dictionary = read
	var d: Dictionary = all[String(which)]
	p.title = d["title"]
	p.plain = d["ground"] == "studio"
	p.cutaway = d.get("cutaway", false)
	p.skirting = d.get("skirt", false)
	p.ceiling = d.get("ceiling", 2.7)
	var fill: Dictionary = d["fill"]
	p.fill = [_vector(fill, "day"), _vector(fill, "night")]
	var eyes: Dictionary = d["cameras"]
	p.far = _eye(eyes, "far")
	p.near = _eye(eyes, "near")
	p.parts.assign(_list(d, "parts"))
	for w: Dictionary in _list(d, "walls"):
		p.walls.append(_wall(w))
	for i: Dictionary in _list(d, "items"):
		p.items.append(_item(i))
	for f: Dictionary in _list(d, "floors"):
		var x: Floor = Floor.new()
		x.area = _rect([f["x0"], f["x1"], f["z0"], f["z1"]])
		x.y = f["y"]
		p.floors.append(x)
	for q: Array in _list(d, "grass"):
		p.grass.append(_rect(q))
	for q: Array in _list(d, "bare"):
		p.bare.append(_rect(q))
	for r: Dictionary in _list(d, "rooms"):
		if r["lit"]:
			var size: Vector3 = Vector3(_number(r, "w") - 0.04, _number(r, "h") - 0.02, _number(r, "d") - 0.02)
			p.rooms.append(AABB(Vector3(_number(r, "x") - size.x / 2.0, _number(r, "y") + 0.005, _number(r, "z") - size.z / 2.0), size))
	return p


static func _wall(d: Dictionary) -> Wall:
	var w: Wall = Wall.new()
	w.at = _vector(d, "at")
	w.turn = d["turn"]
	w.length = d["len"]
	w.high = d["h"]
	w.thick = d["t"]
	w.outside = d["out"]
	w.inside = d["in"]
	w.inset = d.get("inset", 0.0)
	if d.has("notch"):
		var notch: Dictionary = d["notch"]
		w.notch = Vector3(_number(notch, "from"), _number(notch, "to"), _number(notch, "y"))
	return w


static func _item(d: Dictionary) -> Item:
	var i: Item = Item.new()
	i.id = StringName(str(d["id"]))
	i.seed_number = d.get("seed", 1)
	i.wall = d.get("wall", -1)
	i.along = d.get("s", 0.0)
	i.y = d.get("y", 0.0)
	i.turn = d.get("turn", 0.0)
	i.on = d.get("on", false)
	if d.has("at"):
		i.at = _point(_list(d, "at"))
	for q: Array in _list(d, "path"):
		i.path.append_array([_point(q)])
	var values: Dictionary = d.get("values", {})
	for k: String in values:
		i.values[StringName(k)] = values[k]
	var shares: Dictionary = d.get("shares", {})
	for k: String in shares:
		i.shares[StringName(k)] = shares[k]
	return i


static func _eye(eyes: Dictionary, which: String) -> Eye:
	var d: Dictionary = eyes[which]
	var e: Eye = Eye.new()
	e.from = _vector(d, "from")
	e.to = _vector(d, "to")
	e.fov = d["fov"]
	return e


static func _list(d: Dictionary, key: String) -> Array:
	return d.get(key, [])


static func _number(d: Dictionary, key: String) -> float:
	return d[key]


static func _vector(d: Dictionary, key: String) -> Vector3:
	var x: PackedFloat64Array = PackedFloat64Array(_list(d, key))
	return Vector3(x[0], x[1], x[2])


static func _point(said: Array) -> Vector2:
	var x: PackedFloat64Array = PackedFloat64Array(said)
	return Vector2(x[0], x[1])


## x from and to, z from and to.
static func _rect(said: Array) -> Rect2:
	var x: PackedFloat64Array = PackedFloat64Array(said)
	return Rect2(x[0], x[2], x[1] - x[0], x[3] - x[2])
