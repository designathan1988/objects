shader_type spatial;
// Panes, blocks and coloured glass. What a pane throws back is added to what shows through it, never dimmed by it: hence the light already
// multiplied by its share. Two faces shine, so it throws back twice what one surface does.
render_mode blend_premul_alpha, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;

#include "res://addons/objects/shaders/common.gdshaderinc"

uniform float alpha : hint_range(0.0, 1.0) = 0.3;
uniform float glow = 0.0;
uniform float takes = 1.0; // nought for a flame that burns: it gives light and takes none, or its own lamp would bleach it

void fragment() {
	float edge = pow(1.0 - clamp(abs(dot(NORMAL, VIEW)), 0.0, 1.0), 5.0);
	vec3 body = painted(UV / tile_m);
	ALBEDO = body * (alpha > 0.5 ? 0.8 : 0.22) * alpha;
	EMISSION = body * glow * 9.0;
	ALBEDO *= takes;
	ROUGHNESS = clamp(rough, 0.03, 1.0);
	METALLIC = 0.0;
	SPECULAR = 0.745; // a refractive index of 1.85
	ALPHA = clamp(alpha + (1.0 - alpha) * (0.04 + 0.96 * edge), 0.0, 1.0);
}
