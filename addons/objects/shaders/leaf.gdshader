shader_type spatial;
// Leaves, blades and fronds on flat cards, cut out by their picture and seen from both sides. Light from behind shines through them.
render_mode blend_mix, depth_draw_opaque, cull_disabled, diffuse_burley, specular_schlick_ggx;

uniform vec3 tint : source_color = vec3(1.0);
uniform float rough : hint_range(0.0, 1.0) = 0.6;
uniform float metal : hint_range(0.0, 1.0) = 0.0;
uniform float tile_m = 1.0; // of no use here: a card's picture covers it once
uniform bool soft = false; // a tuft looks upwards on both its sides
uniform float through : hint_range(0.0, 1.0) = 0.25;
uniform sampler2D colour_map : source_color, hint_default_white, filter_linear_mipmap_anisotropic, repeat_disable;

void fragment() {
	if (soft && !FRONT_FACING) {
		NORMAL = -NORMAL;
	}
	vec4 leaf = texture(colour_map, UV);
	ALBEDO = tint * leaf.rgb * 2.0 * mix(0.42, 1.0, COLOR.r); // within a crown it is dark
	ALPHA = leaf.a;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
	ROUGHNESS = rough;
	METALLIC = metal;
	BACKLIGHT = ALBEDO * through;
}
