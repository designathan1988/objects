shader_type spatial;
// Fire. A flame is a card with a finish of its own: not a picture, but a body of hot gas in a wind of noise that rises. The noise belongs to
// the place, not to the card, so that cards that cross one another cut the same flame. It gives light and takes none.
// The same sums are in studio/js/fire.js: change both together.
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled;

uniform vec3 tint = vec3(1.0, 0.45, 0.08); // as the screen shows it
uniform float tile_m = 0.3; // how large a flame is, in metres
uniform float power = 1.6; // how much brighter than white paper: what makes it glow where the scene has glow

varying vec3 place;
varying vec3 side;

float spark(vec3 p) { p = fract(p * vec3(0.1031, 0.1030, 0.0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }
float smoke(vec3 p) {
	vec3 i = floor(p), f = fract(p); f = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
	return mix(mix(mix(spark(i), spark(i + vec3(1, 0, 0)), f.x), mix(spark(i + vec3(0, 1, 0)), spark(i + vec3(1, 1, 0)), f.x), f.y),
		mix(mix(spark(i + vec3(0, 0, 1)), spark(i + vec3(1, 0, 1)), f.x), mix(spark(i + vec3(0, 1, 1)), spark(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
// uv: across and up the card; at: where it is, in flames' sizes; t: seconds. Gives the light it adds, and how much it hides.
vec4 flame(vec2 uv, vec3 at, float t, vec3 rgb) {
	float y = uv.y, up = t * 1.9;
	vec3 q = vec3(at.x, at.y * 0.72 - up, at.z);
	float lean = (smoke(q * vec3(1.3, 1.1, 1.3) + 7.0) - 0.5) * 1.5 + (smoke(q * vec3(3.1, 2.4, 3.1)) - 0.5) * 0.7;
	float x = uv.x * 2.0 - 1.0 + lean * smoothstep(0.05, 0.9, y);
	float wide = 0.74 * pow(max(1.0 - y, 0.0), 0.62) * (0.55 + 0.45 * smoothstep(0.0, 0.22, y));
	float n = smoke(q * vec3(3.4, 2.2, 3.4) + 3.0) * 0.6 + smoke(q * vec3(7.5, 4.6, 7.5) + 11.0) * 0.4;
	float body = 1.0 - abs(x) / max(wide, 0.02) + (n - 0.52) * (0.7 + 2.3 * y) - 0.42 * y * y;
	float a = smoothstep(0.0, 0.5, body) * smoothstep(0.0, 0.07, y) * smoothstep(1.0, 0.86, y) * smoothstep(1.0, 0.8, abs(uv.x * 2.0 - 1.0));
	float heat = clamp(body * 0.95 - y * 0.42 + 0.06, 0.0, 1.0);
	vec3 hot = rgb + (1.0 - rgb) * vec3(1.0, 0.86, 0.5);
	vec3 c = mix(rgb * vec3(0.72, 0.34, 0.2), rgb, smoothstep(0.0, 0.34, heat)); c = mix(c, hot, smoothstep(0.3, 0.86, heat));
	return vec4(c * a, a * (0.5 + 0.35 * heat));
}

void vertex() {
	place = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	side = mat3(MODEL_MATRIX) * NORMAL;
}

void fragment() {
	float turned = abs(dot(normalize(side), normalize(CAMERA_POSITION_WORLD - place)));
	vec4 c = flame(vec2(UV.x, 1.0 - UV.y), place / tile_m, mod(TIME, 600.0), tint) * smoothstep(0.06, 0.5, turned);
	ALBEDO = pow(max(c.rgb / max(c.a, 0.001), vec3(0.0)), vec3(2.2)) * c.a * power;
	ALPHA = c.a;
}
