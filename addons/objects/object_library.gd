class_name ObjectLibrary
extends RefCounted
## The recipes, the materials and the meshes made of them. One library serves a whole game.
##
## Objects with the same recipe, values, seed and level use the same meshes: `take` counts who uses them and `drop` lets them go. Many equal
## objects are best drawn by one [ObjectCrowd] (`crowd`).

const SHADERS: String = "res://addons/objects/shaders/%s.gdshader"
## How far each level reaches, in metres: near, then medium; the far one goes on.
const REACH: Array[float] = [12.0, 40.0]
## Up to this size (metres, the longest side) REACH holds as it stands. A larger object fills more of the picture, so its levels reach as many
## times further as it is larger: a level is changed where the object looks as small as this one does at REACH.
const REACH_FOR: float = 3.0
## The shader each finish takes; what glows, shines like cloth, is a metal or carries a picture goes before it.
const _SHADER_OF: Dictionary[String, String] = {
	"wood": "wood", "laminate": "wood", "fibre": "cloth", "porcelain": "porcelain", "ceramic": "porcelain", "epoxy": "porcelain",
	"metal": "metal", "foil": "metal", "glass": "glass", "tile": "floor", "wall_tile": "floor", "large_tile": "floor", "mosaic": "floor",
	"terrazzo": "floor", "vinyl_tile": "floor", "vinyl_sheet": "floor", "quarry_tile": "floor", "stone": "masonry", "concrete": "masonry",
	"brick": "masonry", "stucco": "masonry", "plaster": "masonry", "emulsion": "masonry", "panel": "masonry", "roofing": "masonry",
	"slate": "masonry",
}


## One mesh of an object: all that stands still in a piece of it, or one moving thing.
class Body extends RefCounted:
	var mesh: ArrayMesh = ArrayMesh.new()
	## Where its piece stands: a run is made of many.
	var place: Transform3D
	## The moving thing it is, or nothing, and which one of them.
	var moves: StringName
	## All that moves in its stretch of a run, or in the whole object.
	var moving: Array[ObjectRecipe.Moving] = []
	var which: int
	## By surface.
	var materials: Array[StringName] = []
	var doubles: Array[bool] = []
	var pictures: Array[StringName] = []


## The meshes for one set of values at one level, shared by all objects that have them.
class Model extends RefCounted:
	var key: String
	var uses: int = 1
	var level: int
	var bodies: Array[Body] = []
	var details: ObjectRecipe.Details
	var box: AABB
	var triangles: int
	## How long it took to make: the recipe's sums, the triangles and the hand-over to the graphics card.
	var sums_ms: float
	var mesh_ms: float
	var hand_ms: float


var folder: String
## How strong one lumen of an object's lamps shines, beside the sun of the scene. Of no account where the project uses physical light units.
var lumen: float = 0.012
## Whether the lamps of objects cast shadows.
var lamp_shadows: bool = true

var _paths: Dictionary[StringName, String] = {}
var _recipes: Dictionary[StringName, ObjectRecipe] = {}
var _entries: Dictionary[StringName, Dictionary] = {}
var _models: Dictionary[String, Model] = {}
var _materials: Dictionary[String, ShaderMaterial] = {}
var _shaders: Dictionary[String, Shader] = {}
var _textures: Dictionary[String, Texture2D] = {}


## `objects_folder`: where materials.json, textures/ and objects/<group>/<id>.json are.
func _init(objects_folder: String = "res://objects") -> void:
	folder = objects_folder
	var read: Variant = JSON.parse_string(FileAccess.get_file_as_string(folder.path_join("materials.json")))
	if read is Dictionary:
		var book: Dictionary = read
		var list: Array = book.get("materials", [])
		for e: Dictionary in list:
			_entries[StringName(str(e["name"]))] = e
	else:
		push_error("ObjectLibrary: no materials.json in %s" % folder)
	var root: String = folder.path_join("objects")
	for group: String in DirAccess.get_directories_at(root):
		for file: String in DirAccess.get_files_at(root.path_join(group)):
			if file.get_extension() == "json":
				_paths[StringName(file.get_basename())] = root.path_join(group).path_join(file)


# ---------------------------------------------------------------- recipes

func ids() -> Array[StringName]:
	return _paths.keys()


## A recipe, read the first time it is asked for; null where there is none.
func recipe(id: StringName) -> ObjectRecipe:
	if not _recipes.has(id):
		var made: ObjectRecipe = ObjectRecipe.from_file(_paths[id]) if _paths.has(id) else null
		if made == null:
			push_error("ObjectLibrary: no recipe '%s' in %s" % [id, folder])
			return null
		_recipes[id] = made
	return _recipes[id]


## Takes in a recipe that is in no file: a game's own.
func add(own: ObjectRecipe) -> void:
	_recipes[own.id] = own
	_paths[own.id] = ""


## Which level to draw at a distance from the eye, in metres. `size`: the longest side of the object, as it stands in the world.
static func level_at(distance: float, size: float = 0.0) -> int:
	distance *= REACH_FOR / maxf(size, REACH_FOR)
	return 0 if distance < REACH[0] else 1 if distance < REACH[1] else 2


# ---------------------------------------------------------------- meshes

## The meshes for these values, made now or shared with whoever has them. `path`: a run's way, x and z in metres. `old`: what the caller
## had until now; it is given back, or made over where nobody else uses it. `meshers`: kept by a caller who will ask again and again.
## Null, and an error, where the recipe cannot be worked out: then `old` stays.
func take(recipe_now: ObjectRecipe, values: Dictionary, object_seed: int, path: PackedVector2Array, level: int, old: Model = null, meshers: Array[ObjectMesher] = []) -> Model:
	var settled: ObjectRecipe.Settled = recipe_now.settle(values)
	if not recipe_now.fault.is_empty():
		push_error("%s: %s" % [recipe_now.id, recipe_now.fault])
		return null
	var key: String = "%s|%d|%s|%s|%s|%d" % [recipe_now.id, recipe_now.get_instance_id(), settled.numbers, settled.materials.values(), path, level]
	if recipe_now.has_chance: # only then does the seed change anything
		key += "|%d" % object_seed
	var model: Model = _models.get(key)
	if model != null:
		if model != old:
			model.uses += 1
			drop(old)
		return model
	var was: bool = old != null and old.uses == 1
	model = _made(recipe_now, values, object_seed, path, level, old if was else null, meshers)
	if model == null:
		push_error("%s: %s" % [recipe_now.id, recipe_now.fault])
		return null
	if was:
		var _gone: bool = _models.erase(old.key)
	else:
		drop(old)
	model.key = key
	_models[key] = model
	return model


## Gives meshes back; the last one to do so frees them.
func drop(model: Model) -> void:
	if model == null:
		return
	model.uses -= 1
	if model.uses == 0:
		var _gone: bool = _models.erase(model.key)


## How many different sets of meshes there are now.
func model_count() -> int:
	return _models.size()


func mesh_count() -> int:
	var n: int = 0
	for m: Model in _models.values():
		n += m.bodies.size()
	return n


## Who uses what: a model's name and how often, for a game that looks for a leak.
func uses() -> Dictionary[String, int]:
	var out: Dictionary[String, int] = {}
	for m: Model in _models.values():
		out[m.key] = m.uses
	return out


func _made(recipe_now: ObjectRecipe, values: Dictionary, object_seed: int, path: PackedVector2Array, level: int, over: Model, meshers: Array[ObjectMesher]) -> Model:
	var start: int = Time.get_ticks_usec()
	var places: Array[ObjectRecipe.Place] = recipe_now.pieces(path)
	var details: ObjectRecipe.Details = recipe_now.details(values, object_seed, places[0].extra)
	if details == null:
		return null
	var all: Array[Array] = [] # everything is worked out before the old meshes are touched
	var hung: Array[ObjectRecipe.Details] = [details] # each stretch of a run has its own doors, hung where its own length puts them
	for k: int in places.size():
		all.append(recipe_now.build(values, object_seed, places[k].extra, places[k].which))
		if k > 0:
			hung.append(details if details.moving.is_empty() else recipe_now.details(values, object_seed, places[k].extra))
		if not recipe_now.fault.is_empty():
			return null
	var built: int = Time.get_ticks_usec()
	var model: Model = over if over != null else Model.new()
	var spare: Array[Body] = model.bodies
	model.bodies = []
	model.level = level
	model.details = details
	model.triangles = 0
	var handing: int = 0
	var last: StringName = &""
	for k: int in places.size():
		if meshers.size() <= k:
			meshers.append(ObjectMesher.new())
		elif places[k].which != last and k > 0:
			meshers[k].forget() # a corner may stand where a straight was
		last = places[k].which
		var parts: Array[ObjectRecipe.Part] = []
		parts.assign(all[k])
		var each: Dictionary[StringName, int] = {}
		for m: ObjectRecipe.Moving in hung[k].moving:
			each[m.id] = m.of
		var buckets: Array[ObjectMesher.Bucket] = meshers[k].fill(parts, level, each)
		var from: int = Time.get_ticks_usec()
		var place: Transform3D = Transform3D(Basis(Vector3.UP, deg_to_rad(places[k].turn)), places[k].at)
		_hand_over(buckets, place, hung[k].moving, model, spare)
		handing += Time.get_ticks_usec() - from
	model.box = AABB()
	for b: Body in model.bodies:
		var box: AABB = b.place * b.mesh.get_aabb()
		model.box = box if model.box.size == Vector3.ZERO else model.box.merge(box)
	model.sums_ms = (built - start) / 1000.0
	model.hand_ms = handing / 1000.0
	model.mesh_ms = (Time.get_ticks_usec() - built) / 1000.0 - model.hand_ms
	return model


## Makes meshes of the triangles, over the old ones while there are any.
func _hand_over(buckets: Array[ObjectMesher.Bucket], place: Transform3D, moving: Array[ObjectRecipe.Moving], model: Model, spare: Array[Body]) -> void:
	var bodies: Dictionary[String, Body] = {}
	for bucket: ObjectMesher.Bucket in buckets:
		var name: String = "%s|%d" % [bucket.moves, bucket.which]
		var body: Body = bodies.get(name)
		if body == null:
			body = Body.new()
			if not spare.is_empty(): # the same mesh made over: whoever shows it need not be told
				var was: Body = spare.pop_front()
				body.mesh = was.mesh
				body.mesh.clear_surfaces()
			body.place = place
			body.moves = bucket.moves
			body.moving = moving
			body.which = bucket.which
			bodies[name] = body
			model.bodies.append(body)
		var surface: int = body.mesh.get_surface_count()
		body.mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, bucket.arrays(has_relief(bucket.material)))
		body.mesh.surface_set_material(surface, material(bucket.material, bucket.double, false, bucket.picture))
		body.materials.append(bucket.material)
		body.doubles.append(bucket.double)
		body.pictures.append(bucket.picture)
		model.triangles += bucket.triangles()


# ---------------------------------------------------------------- materials

## What materials.json says of a material. A name may carry a colour of its own: "oak#7a5230" is oak in another colour, same textures.
func entry(name: StringName) -> Dictionary:
	return _entries.get(StringName(String(name).get_slice("#", 0)), {})


func has_material(name: StringName) -> bool:
	return not entry(name).is_empty()


func material_names() -> Array[StringName]:
	return _entries.keys()


func colour(name: StringName) -> Color:
	var own: PackedStringArray = String(name).split("#")
	return Color.html(own[1] if own.size() > 1 else str(entry(name).get("rgb", "ff00ff")))


## Whether it has a normal map, and so needs tangents.
func has_relief(name: StringName) -> bool:
	return entry(name).get("maps") is Dictionary


func glows(name: StringName) -> bool:
	return entry(name).has("glow")


## The material, made the first time it is asked for. `double`: seen from both sides; `lit`: what glows does; `picture`: a card's own.
func material(name: StringName, double: bool = false, lit: bool = false, picture: StringName = &"") -> ShaderMaterial:
	var key: String = "%s|%d|%d|%s" % [name, int(double), int(lit), picture]
	var made: ShaderMaterial = _materials.get(key)
	if made != null:
		return made
	var e: Dictionary = entry(name)
	if e.is_empty():
		push_error("ObjectLibrary: no material '%s'" % name)
	made = ShaderMaterial.new()
	made.shader = _shader(_shader_of(e, picture), double)
	made.resource_name = name
	made.set_shader_parameter(&"tint", colour(name))
	made.set_shader_parameter(&"rough", e.get("rough", 0.6))
	made.set_shader_parameter(&"metal", e.get("metal", 0.0))
	made.set_shader_parameter(&"tile_m", e.get("tile_m", 1.0))
	if not picture.is_empty() and not e.has("flame"):
		made.set_shader_parameter(&"colour_map", _texture("textures/card_%s.png" % picture))
	elif e.get("maps") is Dictionary:
		var maps: Dictionary = e["maps"]
		made.set_shader_parameter(&"neutral", 2.0)
		made.set_shader_parameter(&"detail", e.get("detail", 1.0))
		made.set_shader_parameter(&"relief", e.get("normal", 1.0))
		made.set_shader_parameter(&"colour_map", _texture(str(maps["color"])))
		made.set_shader_parameter(&"normal_map", _texture(str(maps["normal"]), true))
		made.set_shader_parameter(&"orm_map", _texture(str(maps["orm"])))
	for extra: String in ["coat", "sheen", "vary", "alpha"]:
		if e.has(extra):
			made.set_shader_parameter(StringName(extra), e[extra])
	if e.has("glow"):
		made.set_shader_parameter(&"glow", e["glow"] if lit else 0.0)
	_materials[key] = made
	return made


static func _shader_of(e: Dictionary, picture: StringName) -> String:
	if e.has("flame"):
		return "flame"
	if not picture.is_empty():
		return "leaf"
	if e.has("glow"):
		return "lamp" if e.get("finish") != "glass" else "glass"
	if e.has("sheen"):
		return "cloth"
	if e.get("finish") == "glass" and e.get("maps") is Dictionary:
		return "water"
	if e.has("vary"):
		return "masonry"
	return _SHADER_OF.get(str(e.get("finish", "")), "plain")


## A shader by name. One that is seen from both sides is the same with its culling off: that is no parameter, so it is another shader.
func _shader(name: String, double: bool) -> Shader:
	var key: String = "%s|%d" % [name, int(double)]
	if not _shaders.has(key):
		var one: Shader = load(SHADERS % name)
		if double and one.code.contains("cull_back"):
			var both: Shader = Shader.new()
			both.code = one.code.replace("cull_back", "cull_disabled")
			one = both
		_shaders[key] = one
	return _shaders[key]


## A texture as Godot imported it. Without the plugin's import settings it has no smaller copies of itself (mipmaps) and would flicker far
## away: then they are made here, at the cost of a slower start and of more video memory.
func _texture(path: String, relief: bool = false) -> Texture2D:
	if not _textures.has(path):
		var one: Texture2D = load(folder.path_join(path)) if ResourceLoader.exists(folder.path_join(path)) else null
		if one == null:
			push_error("ObjectLibrary: no texture %s" % folder.path_join(path))
		elif not one.has_mipmaps():
			var image: Image = one.get_image()
			if image != null and not image.is_compressed() and image.generate_mipmaps(relief) == OK:
				one = ImageTexture.create_from_image(image)
		_textures[path] = one
	return _textures[path]


# ---------------------------------------------------------------- many equal objects

## Many equal objects in one go: see [ObjectCrowd].
func crowd(id: StringName, values: Dictionary[StringName, Variant], object_seed: int, places: Array[Transform3D]) -> ObjectCrowd:
	var out: ObjectCrowd = ObjectCrowd.new()
	out.setup(self, id, values, object_seed, places)
	return out


## The colour of a lamp by its temperature, its brightest channel 1.
static func kelvin(k: float) -> Color:
	var t: float = k / 100.0
	var r: float = 255.0 if t <= 66.0 else 329.7 * pow(t - 60.0, -0.1332)
	var g: float = 99.47 * log(t) - 161.12 if t <= 66.0 else 288.12 * pow(t - 60.0, -0.0755)
	var b: float = 255.0 if t >= 66.0 else 0.0 if t <= 19.0 else 138.52 * log(t - 10.0) - 305.04
	return Color(clampf(r / 255.0, 0.0, 1.0), clampf(g / 255.0, 0.0, 1.0), clampf(b / 255.0, 0.0, 1.0))


## The colour a lamp of that temperature is given: the eye makes up for part of its warmth, and a little green keeps it amber where a
## screen would turn it pink.
static func lamp_colour(k: float) -> Color:
	var c: Color = kelvin(k).srgb_to_linear().lerp(Color.WHITE, 0.3)
	c.g = minf(1.0, c.g * 1.16)
	return c.linear_to_srgb()
