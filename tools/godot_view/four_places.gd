extends SceneTree
var n: int = 0
var p: DemoPlace
var a: PackedStringArray
var wait: int = 3
var step: int = 0
func _initialize() -> void:
	a = OS.get_cmdline_user_args()
	root.size = Vector2i(960, 540)
	p = load("res://%s.tscn" % a[1]).instantiate(); root.add_child(p)
	print("ready ", Time.get_ticks_msec())
func snap(what: String) -> void:
	root.get_texture().get_image().save_png("%s_%s_%s.png" % [a[0], a[1], what]); print("snap ", what, " ", Time.get_ticks_msec())
func _process(_d: float) -> bool:
	n += 1
	if step == 0 and n == 1:
		for x: Node in p.find_children("*", "WorldEnvironment", true, false): x.environment.ssao_enabled = false
		for x: Node in p.find_children("*", "Label", true, false): x.visible = false
	if n < (10 if step == 2 else 4): return false # the sky's light on shiny things takes some frames to change
	n = 0
	match step:
		0: snap("day_far"); p.show_near(true)
		1: snap("day_near"); p.set_night(true); p.show_near(false)
		2: snap("night_far"); p.show_near(true)
		3: snap("night_near"); return true
	step += 1
	return false
