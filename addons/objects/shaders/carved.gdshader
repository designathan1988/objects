shader_type spatial;
// Ornament in metal, painted wood and all else that has no layered surface of its own.
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;

#include "res://addons/objects/shaders/common.gdshaderinc"
#include "res://addons/objects/shaders/carved.gdshaderinc"

varying vec3 looks;

void vertex() {
	stands = VERTEX;
	looks = NORMAL;
}

void fragment() {
#ifdef CARVED
	vec4 cut = texture(carve_map, UV);
	vec2 uv = stone_at(stands, normalize(looks)) / tile_m;
	uv.y = -uv.y;
	vec3 wear = worn(uv);
	ALBEDO = painted(uv);
	AO = wear.r * cut.b;
	ROUGHNESS = wear.g;
	METALLIC = wear.b;
	NORMAL_MAP = normalize(vec3(chiselled(cut.rg), 1.0)) * 0.5 + 0.5;
	CLEARCOAT = coat;
	CLEARCOAT_ROUGHNESS = 0.28;
	ALPHA = cut.a;
	ALPHA_SCISSOR_THRESHOLD = cut_from;
#endif
}
