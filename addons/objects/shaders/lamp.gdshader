shader_type spatial;
// What glows when the object's lamps are on: a bulb, a shade, a signal.
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;

#include "res://addons/objects/shaders/common.gdshaderinc"

uniform float glow = 0.0; // nought while the lamps are off
uniform float takes = 1.0; // nought for a flame that burns: it gives light and takes none, or its own lamp would bleach it

void fragment() {
	if (IN_SHADOW_PASS && glow > 0.0) {
		discard; // the light stands inside what glows, and has to get out
	}
	vec2 uv = UV / tile_m;
	vec3 wear = worn(uv);
	ALBEDO = painted(uv);
	AO = wear.r;
	ROUGHNESS = wear.g;
	METALLIC = wear.b;
	NORMAL_MAP = raised(uv);
	EMISSION = ALBEDO * glow * (neutral > 1.5 ? 1.5 : 9.0);
	ALBEDO *= takes;
}
