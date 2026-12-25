shader_type spatial;
// Paint, plastic, rubber, paper: what is of one colour, or nearly.
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;

#include "res://addons/objects/shaders/common.gdshaderinc"

void fragment() {
	vec2 uv = UV / tile_m;
	vec3 wear = worn(uv);
	ALBEDO = painted(uv);
	AO = wear.r;
	ROUGHNESS = wear.g;
	METALLIC = wear.b;
	NORMAL_MAP = texture(normal_map, uv).rgb;
	NORMAL_MAP_DEPTH = relief;
	CLEARCOAT = coat;
	CLEARCOAT_ROUGHNESS = 0.28;
}
