class_name DemoLight
extends Node3D
## The sun or the moon, and the sky, for the demo's places.

var _sun: DirectionalLight3D = DirectionalLight3D.new()
var _sky: ProceduralSkyMaterial = ProceduralSkyMaterial.new()
var _air: Environment = Environment.new()


func _ready() -> void:
	var sky: Sky = Sky.new()
	sky.sky_material = _sky
	_air.sky = sky
	_air.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	_air.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	_air.tonemap_mode = Environment.TONE_MAPPER_AGX
	_air.ssao_enabled = true
	_air.ssao_radius = 0.5
	_air.ssao_intensity = 1.5
	var world: WorldEnvironment = WorldEnvironment.new()
	world.environment = _air
	add_child(world)
	_sun.shadow_enabled = true
	_sun.directional_shadow_max_distance = 60.0
	_sun.light_angular_distance = 0.5
	add_child(_sun)
	set_night(false, false)


## `plain`: behind a room there is a plain studio, not the sky.
func set_night(night: bool, plain: bool) -> void:
	var way: Vector3 = Vector3(0.5, 0.9, -0.35) if night else Vector3(-0.55, 0.92, 0.62)
	_sun.look_at_from_position(way * 10.0, Vector3.ZERO)
	_sun.light_color = Color(0.86, 0.91, 1.0) if night else Color(1.0, 0.96, 0.9)
	_sun.light_energy = 0.05 if night else 1.4
	_sky.sky_top_color = Color(0.02, 0.035, 0.08) if night else Color(0.32, 0.5, 0.74)
	_sky.sky_horizon_color = Color(0.07, 0.07, 0.1) if night else Color(0.72, 0.8, 0.86)
	_sky.ground_horizon_color = _sky.sky_horizon_color
	_sky.ground_bottom_color = Color(0.05, 0.05, 0.05) if night else Color(0.42, 0.41, 0.38)
	_sky.sun_angle_max = 6.0
	_air.background_mode = Environment.BG_COLOR if plain else Environment.BG_SKY
	_air.background_color = Color(0.05, 0.055, 0.07) if night else Color(0.86, 0.86, 0.84)
	_air.ambient_light_color = Color(0.55, 0.64, 0.85) if night else Color(0.8, 0.84, 0.88)
	_air.ambient_light_energy = (0.03 if plain else 0.06) if night else 0.55
	_air.tonemap_exposure = 2.3 if night else 1.0 # the eye widens
