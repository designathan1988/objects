shader_type spatial;
// Surfaces of the open air: a photograph laid so that nothing repeats, a coat that may have come off, and the weather of its place.
// What each corner knows of itself (openness, edge, sky, a number of its own) comes in COLOR, from the finish of the mesh.
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;

#include "res://addons/objects/shaders/surface.gdshaderinc"
#include "res://addons/objects/shaders/carved.gdshaderinc"

uniform vec3 tint : source_color = vec3(1.0);
uniform vec3 own : source_color = vec3(0.5); // the mean colour of the picture
uniform float rough : hint_range(0.0, 1.0) = 0.9;
uniform float metal : hint_range(0.0, 1.0) = 0.0;
uniform float tile_m = 1.0;
uniform float detail : hint_range(0.0, 1.0) = 1.0;
uniform float relief = 1.0;
uniform float coat : hint_range(0.0, 1.0) = 0.0;
uniform sampler2D colour_map : source_color, hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_map : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable; // Y up
uniform sampler2D orm_map : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D chance_map : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;

uniform int laid = 0; // 0 as it is, 1 in hexagons, 2 course by course, 3 stone by stone
uniform float spin = 0.15;
uniform mat4 beds;
uniform float many = 1.0;
uniform vec4 bond_size = vec4(0.6, 0.3, 0.008, 0.5);
uniform vec4 bond_shape = vec4(0.01, 0.012, 0.2, 0.15);

uniform bool coated = false; // what lies under the coat, how much of it is left
uniform vec3 under_tint : source_color = vec3(0.5);
uniform vec3 under_own : source_color = vec3(0.5);
uniform vec4 coat_how = vec4(1.0, 2.0, 1.0, 1.0); // share left, metres of a patch, its scale beside the other picture, height of the rim
uniform sampler2D under_colour_map : source_color, hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D under_normal_map : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D under_orm_map : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;

uniform bool weathered = true;
instance uniform float lot = 0.0; // two alike side by side do not carry the same stains
instance uniform float aloft = 0.0; // metres from the ground to the foot of the object: water rises in the lowest metre only
instance uniform float exposed : hint_range(0.0, 1.0) = 1.0; // 0 where the object stands under a roof
uniform vec4 weather_a = vec4(0.0); // grime, runs, damp, moss
uniform vec4 weather_b = vec4(0.0); // lichen, bare edges, washed, unevenness of tone
uniform float damp_m = 0.8;
uniform vec3 moss_colour : source_color = vec3(0.333, 0.376, 0.184);
uniform vec3 bare_colour : source_color = vec3(0.6);

varying vec3 spot;
varying vec3 looks;

void vertex() {
	spot = VERTEX + vec3(lot * 3.7, aloft, lot * 5.3);
	looks = NORMAL;
	stands = VERTEX;
}

void fragment() {
	vec2 uv = vec2(UV.x, -UV.y) / tile_m; // rows upwards, as the include counts them
	vec4 wear = COLOR;
#ifdef CARVED
	vec4 cut = texture(carve_map, UV);
	uv = stone_at(stands, normalize(looks)) / tile_m;
	wear.r *= mix(0.25, 1.0, cut.b);
	ALPHA = cut.a;
	ALPHA_SCISSOR_THRESHOLD = cut_from;
#endif
	vec3 colour;
	vec3 orm;
	vec2 slope;
	if (laid == 1) {
		hex_layer(colour_map, normal_map, orm_map, uv, spin, 7.0, colour, slope, orm);
	} else if (laid == 2) {
		course_layer(colour_map, normal_map, orm_map, uv, beds, many, colour, slope, orm);
	} else if (laid == 3) {
		float joint;
		float stone;
		bond_layer(colour_map, normal_map, orm_map, chance_map, uv * tile_m, tile_m, bond_size, bond_shape, colour, slope, orm, joint, stone);
	} else {
		colour = texture(colour_map, S_ROW(uv)).rgb;
		vec3 n = texture(normal_map, S_ROW(uv)).xyz * 2.0 - 1.0;
		n.z = sqrt(max(0.04, 1.0 - dot(n.xy, n.xy)));
		slope = n.xy / n.z;
		orm = texture(orm_map, S_ROW(uv)).rgb;
	}
	vec3 way = normalize(looks);
	colour = s_tinted(mix(own, colour, detail), own, tint);
	if (coated) {
		vec3 colour_2;
		vec3 orm_2;
		vec2 slope_2;
		vec2 rim;
		hex_layer(under_colour_map, under_normal_map, under_orm_map, uv * coat_how.z, 0.12, 7.0, colour_2, slope_2, orm_2);
		colour_2 = s_tinted(colour_2, under_own, under_tint);
		float left = coat_left(chance_map, spot, way, wear, coat_how.x, coat_how.y, rim);
		colour = mix(colour_2, colour, left);
		slope = mix(slope_2, slope, left) + rim * coat_how.w;
		orm = mix(orm_2 * vec3(0.92, 1.0, 1.0), orm, left);
	}
	float roughness_ = clamp(orm.g * rough * 2.0, 0.04, 1.0);
	float shade = orm.r;
	slope *= relief;
#ifdef CARVED
	slope = slope * 0.5 + chiselled(cut.rg);
	shade *= cut.b;
#endif
	if (weathered) {
		vec4 how_a = weather_a;
		vec4 how_b = weather_b;
		s_shelter(exposed, how_a, how_b);
		weather_layer(chance_map, spot, way, wear, how_a, how_b, damp_m, moss_colour, bare_colour, colour, roughness_, slope, shade);
	}
	ALBEDO = max(colour, vec3(0.0));
	AO = shade;
	ROUGHNESS = roughness_;
	METALLIC = metal;
	NORMAL_MAP = normalize(vec3(slope, 1.0)) * 0.5 + 0.5;
	CLEARCOAT = coat;
	CLEARCOAT_ROUGHNESS = 0.28;
}
