shader_type spatial;
// The plain a place lies in: it melts into what is behind it, and opens where a pool goes down.
render_mode blend_mix, depth_draw_never, cull_back, diffuse_burley, specular_disabled;

uniform vec3 tint : source_color = vec3(0.5);
uniform vec4 pits[8]; // x and z of the middle, half the width and half the depth

varying vec3 at;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	for (int k = 0; k < 8; k++) {
		vec2 q = abs(at.xz - pits[k].xy);
		if (q.x < pits[k].z && q.y < pits[k].w) {
			discard;
		}
	}
	ALBEDO = tint;
	ROUGHNESS = 1.0;
	ALPHA = 1.0 - smoothstep(0.4, 1.0, length(UV - 0.5) * 2.0);
}
