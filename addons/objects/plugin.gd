@tool
extends EditorPlugin
## The add-on works without being switched on. Switched on, it sees that the textures of the objects are imported for a 3D scene: Godot
## takes a new picture for a flat one, whole on the graphics card and without the smaller copies that keep it still far away.

const TEXTURES: String = "res://objects/textures"
const _WANTED: Dictionary[String, Variant] = {
	"compress/mode": 2, # held compressed on the graphics card: a sixth of the memory
	"mipmaps/generate": true,
	"detect_3d/compress_to": 0, # nothing left to detect
}


func _enter_tree() -> void:
	_prepare.call_deferred()


func _prepare() -> void:
	var files: EditorFileSystem = EditorInterface.get_resource_filesystem()
	while files.is_scanning() or files.is_importing():
		await get_tree().process_frame
		if not is_inside_tree():
			return
	var again: PackedStringArray = []
	for name_now: String in DirAccess.get_files_at(TEXTURES):
		if name_now.get_extension() == "import" and _corrected(TEXTURES.path_join(name_now)):
			again.append_array([TEXTURES.path_join(name_now.get_basename())])
	if not again.is_empty():
		print("City objects: %d textures imported again for 3D" % again.size())
		files.reimport_files(again)


## Writes the settings a texture ought to have; false where it has them already.
static func _corrected(path: String) -> bool:
	var said: ConfigFile = ConfigFile.new()
	if said.load(path) != OK or said.get_value("remap", "importer", "") != "texture":
		return false
	var wanted: Dictionary[String, Variant] = _WANTED.duplicate()
	if path.contains("_normal."):
		wanted["compress/normal_map"] = 1 # two channels in full instead of three in part
	var changed: bool = false
	for key: String in wanted:
		if said.get_value("params", key, null) != wanted[key]:
			said.set_value("params", key, wanted[key])
			changed = true
	return changed and said.save(path) == OK
