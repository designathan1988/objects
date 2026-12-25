shader_type spatial;
// Water: glass with ripples that wander two ways.
render_mode blend_premul_alpha, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;

#include "res://addons/objects/shaders/common.gdshaderinc"

uniform float alpha : hint_range(0.0, 1.0) = 0.62;
uniform float drift = 0.03; // metres a second

void fragment() {
	vec2 uv = UV / tile_m;
	float edge = pow(1.0 - clamp(abs(dot(NORMAL, VIEW)), 0.0, 1.0), 5.0);
	ALBEDO = painted(uv) * (alpha > 0.5 ? 0.8 : 0.22) * alpha;
	ROUGHNESS = clamp(rough, 0.03, 1.0);
	METALLIC = 0.0;
	SPECULAR = 0.745;
	vec2 way = vec2(TIME * drift / tile_m);
	NORMAL_MAP = mix(texture(normal_map, uv + way).rgb, texture(normal_map, uv.yx * 1.31 - way * 0.8).rgb, 0.5);
	NORMAL_MAP_DEPTH = relief;
	ALPHA = clamp(alpha + (1.0 - alpha) * (0.04 + 0.96 * edge), 0.0, 1.0);
}
