class_name DemoLight
extends Node3D
## The sun or the moon, the sky, and the light from all round, for the demo's places: as strong as the studio's (studio/js/stage.js, MOODS).

var _sun: DirectionalLight3D = DirectionalLight3D.new()
var _sky: ProceduralSkyMaterial = ProceduralSkyMaterial.new()
var _air: Environment = Environment.new()


func _ready() -> void:
	var sky: Sky = Sky.new()
	sky.sky_material = _sky
	_air.sky = sky
	_air.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	_air.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	_air.adjustment_enabled = true
	_air.ssao_enabled = true
	_air.ssao_radius = 0.5
	_air.ssao_intensity = 1.5
	var world: WorldEnvironment = WorldEnvironment.new()
	world.environment = _air
	add_child(world)
	_sun.shadow_enabled = true
	_sun.directional_shadow_max_distance = 60.0
	_sun.light_angular_distance = 0.5
	_sky.sun_angle_max = 6.0
	add_child(_sun)
	set_night(false, false)


## `plain`: before a plain wall instead of the sky. `fill`: light from all round beside the sky's, red, green and blue in linear light.
func set_night(night: bool, plain: bool, fill: Vector3 = Vector3.ZERO) -> void:
	_sun.look_at_from_position((Vector3(0.5, 0.9, -0.35) if night else Vector3(-0.55, 0.92, 0.62)) * 10.0, Vector3.ZERO)
	_sun.light_color = _shown(Vector3(0.74, 0.82, 1.0) if night else Vector3(1.0, 0.925, 0.80))
	_sun.light_energy = 0.04 if night else 1.3
	_sky.sky_top_color = _shown(Vector3(0.012, 0.020, 0.045) if night else Vector3(0.105, 0.25, 0.50))
	_sky.sky_horizon_color = _shown(Vector3(0.090, 0.075, 0.070) if night else Vector3(0.60, 0.71, 0.80))
	_sky.ground_horizon_color = _sky.sky_horizon_color
	_sky.ground_bottom_color = _sky.sky_horizon_color
	_air.background_mode = Environment.BG_COLOR if plain else Environment.BG_SKY
	_air.background_color = _shown(Vector3(0.010, 0.012, 0.018) if night else Vector3(0.80, 0.80, 0.77))
	var all: Vector3 = (Vector3(0.012, 0.014, 0.019) if night else Vector3(0.31, 0.345, 0.385)) + fill
	var most: float = maxf(all.x, maxf(all.y, all.z))
	_air.ambient_light_color = _shown(all / most)
	_air.ambient_light_energy = most
	_air.tonemap_exposure = 2.3 if night else 0.72 # the eye widens
	# By day the film keeps the colours of the materials, as the studio's does; by night it must not burn out beside a lamp.
	_air.tonemap_mode = Environment.TONE_MAPPER_AGX if night else Environment.TONE_MAPPER_LINEAR
	_air.adjustment_contrast = 1.0 if night else 1.08
	_air.adjustment_saturation = 1.2 if night else 1.08


## A colour of the studio, which reckons in linear light.
static func _shown(c: Vector3) -> Color:
	return Color(c.x, c.y, c.z).linear_to_srgb()
