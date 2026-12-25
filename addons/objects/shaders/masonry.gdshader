shader_type spatial;
// Masonry, plaster, concrete, stone, roofing and the ground: broad surfaces, a little lighter here and darker there so that the picture
// does not show its repeats.
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;

#include "res://addons/objects/shaders/common.gdshaderinc"

uniform float vary : hint_range(0.0, 1.0) = 0.0;

varying vec3 world_at;

float chance(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float patches(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(chance(i), chance(i + vec2(1.0, 0.0)), f.x), mix(chance(i + vec2(0.0, 1.0)), chance(i + vec2(1.0, 1.0)), f.x), f.y);
}

void vertex() {
	world_at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 uv = UV / tile_m;
	vec3 wear = worn(uv);
	ALBEDO = painted(uv);
	if (vary > 0.0) {
		vec2 q = world_at.xz + world_at.y;
		float n = patches(q * 0.45) * 0.5 + patches(q * 1.7 + 9.0) * 0.3 + patches(q * 6.0) * 0.2;
		ALBEDO *= 1.0 + (n - 0.5) * vary * 2.0;
	}
	AO = wear.r;
	ROUGHNESS = wear.g;
	METALLIC = wear.b;
	NORMAL_MAP = texture(normal_map, uv).rgb;
	NORMAL_MAP_DEPTH = relief;
}
