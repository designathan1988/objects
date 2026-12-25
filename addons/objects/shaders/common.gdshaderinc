// What every material of the objects shares. Its pictures are neutral, their mean is 0.5 in linear light, so that
//   albedo = tint x picture x 2      roughness = rough x picture x 2
// and a new colour needs no new picture. UV is in metres; `tile_m` is how many metres a picture covers.

uniform vec3 tint : source_color = vec3(1.0);
uniform float rough : hint_range(0.0, 1.0) = 0.6;
uniform float metal : hint_range(0.0, 1.0) = 0.0;
uniform float tile_m = 1.0;
uniform float neutral = 1.0; // 2 where there are pictures, 1 where there are none: white stands for them
uniform float detail : hint_range(0.0, 1.0) = 1.0; // how much of the picture shows: paint lets little of the grain through
uniform float relief = 1.0;
uniform float coat : hint_range(0.0, 1.0) = 0.0; // varnish, glaze
uniform sampler2D colour_map : source_color, hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_map : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable; // Y up
uniform sampler2D orm_map : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable; // shade of its hollows, roughness, metal

vec3 painted(vec2 uv) {
	return tint * mix(vec3(1.0), texture(colour_map, uv).rgb * neutral, detail);
}

vec3 worn(vec2 uv) { // shade, roughness, metal
	vec3 orm = texture(orm_map, uv).rgb;
	return vec3(orm.r, clamp(orm.g * rough * neutral, 0.03, 1.0), orm.b * metal);
}

vec3 raised(vec2 uv) { // the normal map, its slopes `relief` times as steep
	vec2 lean = texture(normal_map, uv).xy * 2.0 - 1.0;
	float up = sqrt(max(0.0, 1.0 - dot(lean, lean)));
	return normalize(vec3(lean * relief, max(up, 0.01))) * 0.5 + 0.5;
}
