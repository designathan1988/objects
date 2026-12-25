shader_type spatial;
// Cloth, carpet and leather: the threads that stand up catch the light at the edges.
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;

#include "res://addons/objects/shaders/common.gdshaderinc"

uniform float sheen : hint_range(0.0, 1.0) = 0.0;

void fragment() {
	vec2 uv = UV / tile_m;
	vec3 wear = worn(uv);
	ALBEDO = painted(uv);
	AO = wear.r;
	ROUGHNESS = wear.g;
	METALLIC = wear.b;
	NORMAL_MAP = texture(normal_map, uv).rgb;
	NORMAL_MAP_DEPTH = relief;
	RIM = sheen * 0.4;
	RIM_TINT = 0.65;
}
