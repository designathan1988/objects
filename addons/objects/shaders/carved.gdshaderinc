// Carved ornament (tools/carve.py): a relief picture on a plain form, cut out by its alpha. Red and green say which way the stone looks, blue how open it lies.
// It covers its part once, by the part's own places in the picture; the stone, wood or metal is laid on it by where it stands.
#ifdef CARVED
uniform sampler2D carve_map : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float cut_from = 0.5; // 0.82: only what stands proud of the ground
#endif
varying vec3 stands;

vec2 stone_at(vec3 p, vec3 n) {
	n = abs(n);
	return n.y > max(n.x, n.z) * 1.4 ? p.xz : vec2(n.x > n.z ? p.z : p.x, p.y);
}

vec2 chiselled(vec2 q) { // the slopes of the relief
	q = q * 2.0 - 1.0;
	return q / max(sqrt(max(0.0, 1.0 - dot(q, q))), 0.25);
}
