shader_type spatial;
// Tiles, terrazzo and vinyl: the joints are in the pictures, so that they keep their size when a floor grows.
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
	CLEARCOAT_ROUGHNESS = 0.2;
}
