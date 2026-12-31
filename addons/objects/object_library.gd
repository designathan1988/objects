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
	## Counts how often it was made over: a finish that comes too late for it is thrown away.
	var turn: int = 0
	## What was taken out of a run for openings, and how thick the wall is round each.
	var bites: Array[ObjectRun.Bite] = []
	## Whether its edges, breaks and masks are there.
	var finished: bool = false


## What a finish needs, kept until its thread is done.
class _Rough extends RefCounted:
	var buckets: Array[ObjectMesher.Bucket] = []
	var spans: Array[ObjectMesher.Span] = []
	var place: Transform3D
	var moving: Array[ObjectRecipe.Moving] = []
	var most: int


## A model has got its finish: whoever draws copies of its meshes looks again.
signal refined(model: Model)

var folder: String
## How strong one lumen of an object's lamps shines, beside the sun of the scene. Of no account where the project uses physical light units.
var lumen: float = 0.012
## Whether the lamps of objects cast shadows.
var lamp_shadows: bool = true
## Whether meshes are finished: edges rounded and broken, masks for the weather. It is done on a thread, once the values have rested for `rest_s`.
var finishing: bool = true
var rest_s: float = 0.25
## Whether to wait for the finish: for pictures and tests.
var at_once: bool = false

var _paths: Dictionary[StringName, String] = {}
var _recipes: Dictionary[StringName, ObjectRecipe] = {}
var _entries: Dictionary[StringName, Dictionary] = {}
var _models: Dictionary[String, Model] = {}
var _materials: Dictionary[String, ShaderMaterial] = {}
var _shaders: Dictionary[String, Shader] = {}
var _textures: Dictionary[String, Texture2D] = {}
var _wears: Dictionary[StringName, ObjectFinisher.Wear] = {}
## How many triangles each object may have near, medium and far: index.json.
var _most: Dictionary[StringName, Array] = {}
var _sheltered: Dictionary[StringName, bool] = {}
var _aloft: Dictionary[StringName, bool] = {}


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
	var index: Variant = JSON.parse_string(FileAccess.get_file_as_string(folder.path_join("index.json"))) if FileAccess.file_exists(folder.path_join("index.json")) else null
	if index is Dictionary:
		var told: Dictionary = index
		var all: Array = told.get("objects", [])
		for o: Dictionary in all:
			if o.has("most"):
				_most[StringName(str(o["id"]))] = o["most"]
			if o.get("sheltered", false):
				_sheltered[StringName(str(o["id"]))] = true
			if o.get("aloft", false):
				_aloft[StringName(str(o["id"]))] = true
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
func take(recipe_now: ObjectRecipe, values: Dictionary, object_seed: int, path: PackedVector2Array, level: int, old: Model = null, meshers: Array[ObjectMesher] = [], bites: Array[ObjectRun.Bite] = []) -> Model:
	var settled: ObjectRecipe.Settled = recipe_now.settle(values)
	if not recipe_now.fault.is_empty():
		push_error("%s: %s" % [recipe_now.id, recipe_now.fault])
		return null
	var key: String = "%s|%d|%s|%s|%s|%d" % [recipe_now.id, recipe_now.get_instance_id(), settled.numbers, settled.materials.values(), path, level]
	if recipe_now.has_chance: # only then does the seed change anything
		key += "|%d" % object_seed
	for b: ObjectRun.Bite in bites:
		key += "|%d %s" % [b.straight, b.outline]
	var model: Model = _models.get(key)
	if model != null:
		if model != old:
			model.uses += 1
			drop(old)
		return model
	var was: bool = old != null and old.uses == 1
	model = _made(recipe_now, values, object_seed, path, level, old if was else null, meshers, bites)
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


func _made(recipe_now: ObjectRecipe, values: Dictionary, object_seed: int, path: PackedVector2Array, level: int, over: Model, meshers: Array[ObjectMesher], bites: Array[ObjectRun.Bite]) -> Model:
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
	model.turn += 1
	model.finished = false
	var rough: Array[_Rough] = []
	var handing: int = 0
	var last: StringName = &""
	var one: bool = recipe_now.place == &"run" and details.moving.is_empty() # a run is one body
	var share: float = 1.0 # and a long one may have more triangles
	if one:
		handing = _run_together(places, all, level, meshers, bites, model, spare, rough)
		var long: float = 0.0
		for p: ObjectRecipe.Place in places:
			long += p.extra[&"len"] if p.which == &"parts" else 0.0
		share = clampf(long / 10.0, 1.0, 4.0)
	for k: int in 0 if one else places.size():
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
		var spans: Array[ObjectMesher.Span] = []
		var ask: Variant = null
		if finishing:
			ask = spans
		var buckets: Array[ObjectMesher.Bucket] = meshers[k].fill(parts, level, each, ask)
		var from: int = Time.get_ticks_usec()
		var place: Transform3D = Transform3D(Basis(Vector3.UP, deg_to_rad(places[k].turn)), places[k].at)
		if finishing:
			var r: _Rough = _Rough.new()
			r.buckets = buckets
			r.spans = spans
			r.place = place
			r.moving = hung[k].moving
			rough.append(r)
		if not (finishing and at_once):
			_hand_over(buckets, place, hung[k].moving, model, spare)
		handing += Time.get_ticks_usec() - from
	if finishing:
		var most: Array = _most.get(recipe_now.id, [24000, 6000, 900])
		_share_out(rough, most, level)
		rough[0].most = int(rough[0].most * share)
		var grounded: bool = recipe_now.place in [&"ground", &"run", &"area", &"floor"]
		if at_once:
			var done: Array[Array] = []
			for r: _Rough in rough:
				done.append(_finish_one(r, level, object_seed, grounded))
			_put_on(model, rough, done, spare)
		else:
			_finish_later.call_deferred(model, rough, level, object_seed, grounded)
	model.box = AABB()
	for b: Body in model.bodies:
		var box: AABB = b.place * b.mesh.get_aabb()
		model.box = box if model.box.size == Vector3.ZERO else model.box.merge(box)
	model.sums_ms = (built - start) / 1000.0
	model.hand_ms = handing / 1000.0
	model.mesh_ms = (Time.get_ticks_usec() - built) / 1000.0 - model.hand_ms
	return model


## The straights, corners and ends of a run put together, with what is bitten out of them. Gives how long the hand-over took.
func _run_together(places: Array[ObjectRecipe.Place], parts: Array[Array], level: int, meshers: Array[ObjectMesher], bites: Array[ObjectRun.Bite], model: Model, spare: Array[Body], rough: Array[_Rough]) -> int:
	while meshers.size() < places.size():
		meshers.append(ObjectMesher.new())
	for k: int in places.size():
		meshers[k].forget() # a corner may stand where a straight was
	var r: _Rough = _Rough.new()
	r.buckets = ObjectRun.new().join(places, parts, level, meshers, bites, r.spans)
	r.place = Transform3D(Basis(Vector3.UP, deg_to_rad(places[0].turn)), places[0].at)
	model.bites = bites
	var from: int = Time.get_ticks_usec()
	if finishing:
		rough.append(r)
	if not (finishing and at_once):
		_hand_over(r.buckets, r.place, r.moving, model, spare)
	return Time.get_ticks_usec() - from


## A run is made of many pieces: its straight takes most of what it may have, its corners and ends the rest.
static func _share_out(rough: Array[_Rough], most: Array, level: int) -> void:
	var all: float = most[level]
	for k: int in rough.size():
		var has: int = 0
		for b: ObjectMesher.Bucket in rough[k].buckets:
			has += b.triangles()
		rough[k].most = maxi(has, int(all if rough.size() == 1 else all * 0.7 if k == 0 else all * 0.3 / (rough.size() - 1)))


func _finish_one(r: _Rough, level: int, object_seed: int, grounded: bool) -> Array[ObjectMesher.Bucket]:
	var wears: Array[ObjectFinisher.Wear] = []
	for b: ObjectMesher.Bucket in r.buckets:
		wears.append(wear(b.material))
	return ObjectFinisher.new().finish(r.buckets, r.spans, wears, r.most, level, object_seed, grounded)


## Waits until the hand rests, finishes on a thread, and puts the result on if the model is still the same.
func _finish_later(model: Model, rough: Array[_Rough], level: int, object_seed: int, grounded: bool) -> void:
	var tree: SceneTree = Engine.get_main_loop() as SceneTree
	if tree == null:
		return
	var turn: int = model.turn
	for r: _Rough in rough: # what the thread will ask for is made here: a dictionary is not written from two sides
		for b: ObjectMesher.Bucket in r.buckets:
			var _known: ObjectFinisher.Wear = wear(b.material)
	await tree.create_timer(rest_s).timeout
	if model.turn != turn or model.uses == 0:
		return
	var done: Array[Array] = []
	var work: Callable = func() -> void:
		for r: _Rough in rough:
			done.append(_finish_one(r, level, object_seed, grounded))
	var task: int = WorkerThreadPool.add_task(work, false, "finish of an object")
	while not WorkerThreadPool.is_task_completed(task):
		await tree.process_frame
	var _waited: int = WorkerThreadPool.wait_for_task_completion(task)
	if model.turn == turn and model.uses > 0:
		_put_on(model, rough, done, model.bodies)
		refined.emit(model)


func _put_on(model: Model, rough: Array[_Rough], done: Array[Array], spare: Array[Body]) -> void:
	model.bodies = []
	model.triangles = 0
	model.finished = true
	for k: int in rough.size():
		var buckets: Array[ObjectMesher.Bucket] = []
		buckets.assign(done[k])
		_hand_over(buckets, rough[k].place, rough[k].moving, model, spare)


## How a material is finished.
func wear(name: StringName) -> ObjectFinisher.Wear:
	var base: StringName = StringName(String(name).get_slice("#", 0))
	if not _wears.has(base):
		_wears[base] = ObjectFinisher.wear_of(entry(base))
	return _wears[base]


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
		body.mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, bucket.arrays(has_relief(bucket.material) or is_carved(bucket.picture)))
		body.mesh.surface_set_material(surface, material(bucket.material, bucket.double, false, bucket.picture))
		body.materials.append(bucket.material)
		body.doubles.append(bucket.double)
		body.pictures.append(bucket.picture)
		model.triangles += bucket.triangles()


# ---------------------------------------------------------------- materials

## What materials.json says of a material. A name may carry a colour of its own: "oak#7a5230" is oak in another colour, same textures.
func entry(name: StringName) -> Dictionary:
	return _entries.get(StringName(String(name).get_slice("#", 0)), {})


## Whether an object stands under a roof as it comes: rain and moss do not reach it.
func is_sheltered(id: StringName) -> bool:
	return _sheltered.has(id)


## Whether its foot stands off the ground as it comes: no water rises in it.
func is_aloft(id: StringName) -> bool:
	return _aloft.has(id)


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


## Whether a part's picture is carved ornament, laid on its own material, and not the picture of a leaf.
static func is_carved(picture: StringName) -> bool:
	return String(picture).begins_with("carved_")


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
	var carved: bool = is_carved(picture)
	made.shader = _shader(_shader_of(e, picture), double, carved)
	made.resource_name = name
	made.set_shader_parameter(&"tint", colour(name))
	made.set_shader_parameter(&"rough", e.get("rough", 0.6))
	made.set_shader_parameter(&"metal", e.get("metal", 0.0))
	made.set_shader_parameter(&"tile_m", e.get("tile_m", 1.0))
	if carved:
		made.set_shader_parameter(&"carve_map", _texture("textures/%s.png" % String(picture).trim_suffix("~"), true))
		made.set_shader_parameter(&"cut_from", 0.82 if String(picture).ends_with("~") else 0.5) # with a ~ only what stands proud of the ground
	if not picture.is_empty() and not carved and not e.has("flame"):
		made.set_shader_parameter(&"colour_map", _texture("textures/card_%s.png" % picture))
		if e.has("soft"):
			made.set_shader_parameter(&"soft", true)
	elif e.has("surface") and e.get("maps") is Dictionary:
		_layered(made, e, name)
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


## What the layered shader is told of a material.
func _layered(made: ShaderMaterial, e: Dictionary, name: StringName) -> void:
	var laid: Dictionary = e["surface"]
	var maps: Dictionary = e["maps"]
	made.set_shader_parameter(&"own", Color.html(str(e.get("own", "bcbcbc"))))
	made.set_shader_parameter(&"detail", e.get("detail", 1.0))
	made.set_shader_parameter(&"relief", e.get("normal", 1.0))
	made.set_shader_parameter(&"coat", e.get("coat", 0.0))
	made.set_shader_parameter(&"colour_map", _texture(str(maps["color"])))
	made.set_shader_parameter(&"normal_map", _texture(str(maps["normal"]), true))
	made.set_shader_parameter(&"orm_map", _texture(str(maps["orm"])))
	made.set_shader_parameter(&"chance_map", _texture("textures/chance.png"))
	made.set_shader_parameter(&"laid", ["plain", "hex", "courses", "bond"].find(str(laid.get("kind", "plain"))))
	made.set_shader_parameter(&"spin", laid.get("spin", 0.15))
	var beds: Array = laid.get("courses", [])
	var sixteen: PackedFloat32Array = PackedFloat32Array()
	var _sized: int = sixteen.resize(16)
	for k: int in mini(16, beds.size()):
		sixteen[k] = beds[k]
	made.set_shader_parameter(&"beds", Projection(_four(sixteen, 0), _four(sixteen, 4), _four(sixteen, 8), _four(sixteen, 12)))
	made.set_shader_parameter(&"many", float(mini(16, beds.size())))
	for part: String in ["size", "shape"]:
		if laid.has(part):
			var numbers: Array = laid[part]
			made.set_shader_parameter(StringName("bond_" + part), _four(PackedFloat32Array(numbers), 0))
	made.set_shader_parameter(&"weathered", e.has("weather"))
	if e.has("weather"):
		var w: Dictionary = e["weather"]
		var said: Array = w["how"]
		var how: PackedFloat32Array = PackedFloat32Array(said)
		made.set_shader_parameter(&"weather_a", _four(how, 0))
		made.set_shader_parameter(&"weather_b", _four(how, 4))
		made.set_shader_parameter(&"damp_m", w.get("damp_m", 0.8))
		made.set_shader_parameter(&"moss_colour", Color.html(str(w.get("moss_rgb", "55602f"))))
		var inside: Color = colour(name).srgb_to_linear() * 1.35
		made.set_shader_parameter(&"bare_colour", Color.html(str(w["bare_rgb"])) if w.has("bare_rgb") else inside.lerp(Color(0.5, 0.48, 0.44), 0.25).linear_to_srgb())
	if e.has("coat_over"):
		var c: Dictionary = e["coat_over"]
		var under: Dictionary = entry(StringName(str(c["under"])))
		var its: Dictionary = under["maps"]
		made.set_shader_parameter(&"coated", true)
		made.set_shader_parameter(&"under_tint", Color.html(str(c.get("rgb", under["rgb"]))))
		made.set_shader_parameter(&"under_own", Color.html(str(under.get("own", "bcbcbc"))))
		made.set_shader_parameter(&"under_colour_map", _texture(str(its["color"])))
		made.set_shader_parameter(&"under_normal_map", _texture(str(its["normal"]), true))
		made.set_shader_parameter(&"under_orm_map", _texture(str(its["orm"])))
		var here: float = e.get("tile_m", 1.0)
		var there: float = under.get("tile_m", 1.0)
		var keep: float = c.get("keep", 1.0)
		var patch: float = c.get("patch_m", 2.0)
		var rim: float = c.get("rim", 1.0)
		made.set_shader_parameter(&"coat_how", Vector4(keep, patch, here / there, rim))


static func _four(n: PackedFloat32Array, from: int) -> Vector4:
	return Vector4(n[from], n[from + 1], n[from + 2], n[from + 3])


static func _shader_of(e: Dictionary, picture: StringName) -> String:
	if e.has("flame"):
		return "flame"
	if is_carved(picture):
		return "surface" if e.has("surface") and e.get("maps") is Dictionary else "carved"
	if not picture.is_empty():
		return "leaf"
	if e.has("surface") and e.get("maps") is Dictionary:
		return "surface"
	if e.has("glow"):
		return "lamp" if e.get("finish") != "glass" else "glass"
	if e.has("sheen"):
		return "cloth"
	if e.get("finish") == "glass" and e.get("maps") is Dictionary:
		return "water"
	if e.has("vary"):
		return "masonry"
	return _SHADER_OF.get(str(e.get("finish", "")), "plain")


## A shader by name. One that is seen from both sides, or carries carved ornament, is the same with another setting: that is no parameter, so it is
## another shader.
func _shader(name: String, double: bool, carved: bool = false) -> Shader:
	var key: String = "%s|%d|%d" % [name, int(double), int(carved)]
	if not _shaders.has(key):
		var one: Shader = load(SHADERS % name)
		var code: String = one.code
		if double:
			code = code.replace("cull_back", "cull_disabled")
		if carved:
			code = code.replace("shader_type spatial;", "shader_type spatial;\n#define CARVED")
		if code != one.code:
			one = Shader.new()
			one.code = code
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
