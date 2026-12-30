// What makes a surface of the real world out of small pictures: they are laid so that nothing repeats, stones are set one by one, and the weather goes where it goes in life.
// The studio reads this very file (studio/js/materials.js): only what both languages know stands here. Lengths are metres. No uniforms: everything is handed over.
//   hex_*    after "Practical Real-Time Hex-Tiling", M. S. Mikkelsen, JCGT 11(2), 2022; github.com/mmikk/hextile-demo, MIT, (c) 2022 mmikk
// `chance_map`: textures/chance.png. Each of its channels is spread evenly from 0 to 1, so that "more than 0.8" is a fifth of the surface:
//   r clouds, g clouds with fine detail, b spots (0 in their middle), a threads that run upwards

// A picture's rows run downwards in the game and upwards in the studio, which names S_ROW itself.
#ifndef S_ROW
#define S_ROW(q) vec2((q).x, -(q).y)
#endif

vec2 s_hash2(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973));
	q += dot(q, q.yzx + 33.33);
	return fract((q.xx + q.yz) * q.zy);
}

// A normal map's x and y, 0 to 1, as a direction: the game packs them so, the third number is worked out.
vec3 s_relief(vec2 q) {
	q = q * 2.0 - 1.0;
	return vec3(q, sqrt(max(0.04, 1.0 - dot(q, q))));
}

float s_hash(vec2 p) {
	return s_hash2(p + 17.17).x;
}

float s_ramp(float lo, float hi, float x) {
	return smoothstep(lo, hi, x);
}

mat2 s_turn(float a) {
	float c = cos(a);
	float s = sin(a);
	return mat2(vec2(c, s), vec2(-s, c));
}

// The three hexagons that share a point: how much of each, and which they are.
void hex_grid(vec2 st, out vec3 share, out vec2 a, out vec2 b, out vec2 c) {
	vec2 k = vec2(st.x - st.y * 0.57735027, st.y * 1.15470054);
	vec2 id = floor(k);
	vec2 f = k - id;
	float z = 1.0 - f.x - f.y;
	float s = z < 0.0 ? 1.0 : 0.0;
	float s2 = 2.0 * s - 1.0;
	share = vec3(-z * s2, s - f.y * s2, s - f.x * s2);
	a = id + vec2(s, s);
	b = id + vec2(s, 1.0 - s);
	c = id + vec2(1.0 - s, s);
}

// A picture laid in hexagons, each one moved, and turned by at most `spin`. uv: in pictures. Slopes come out as (dx, dy) of the relief.
void hex_layer(sampler2D colour_map_, sampler2D normal_map_, sampler2D orm_map_, vec2 uv, float spin, float grain, out vec3 colour, out vec2 slope, out vec3 orm) {
	vec3 w;
	vec2 id1;
	vec2 id2;
	vec2 id3;
	hex_grid(uv * 1.9, w, id1, id2, id3);
	vec2 dx = dFdx(uv);
	vec2 dy = dFdy(uv);
	vec2 h1 = s_hash2(id1);
	vec2 h2 = s_hash2(id2);
	vec2 h3 = s_hash2(id3);
	mat2 r1 = s_turn((h1.x - 0.5) * 2.0 * spin);
	mat2 r2 = s_turn((h2.x - 0.5) * 2.0 * spin);
	mat2 r3 = s_turn((h3.x - 0.5) * 2.0 * spin);
	vec2 u1 = r1 * uv + h1 * 7.3;
	vec2 u2 = r2 * uv + h2 * 7.3;
	vec2 u3 = r3 * uv + h3 * 7.3;
	vec3 c1 = textureGrad(colour_map_, S_ROW(u1), S_ROW(r1 * dx), S_ROW(r1 * dy)).rgb;
	vec3 c2 = textureGrad(colour_map_, S_ROW(u2), S_ROW(r2 * dx), S_ROW(r2 * dy)).rgb;
	vec3 c3 = textureGrad(colour_map_, S_ROW(u3), S_ROW(r3 * dx), S_ROW(r3 * dy)).rgb;
	vec3 lum = vec3(0.299, 0.587, 0.114);
	vec3 weight = w * mix(vec3(1.0), 2.0 * vec3(dot(c1, lum), dot(c2, lum), dot(c3, lum)), 0.6);
	weight = pow(max(weight, vec3(0.0001)), vec3(grain));
	weight /= weight.x + weight.y + weight.z;
	colour = c1 * weight.x + c2 * weight.y + c3 * weight.z;
	vec3 n1 = s_relief(textureGrad(normal_map_, S_ROW(u1), S_ROW(r1 * dx), S_ROW(r1 * dy)).xy);
	vec3 n2 = s_relief(textureGrad(normal_map_, S_ROW(u2), S_ROW(r2 * dx), S_ROW(r2 * dy)).xy);
	vec3 n3 = s_relief(textureGrad(normal_map_, S_ROW(u3), S_ROW(r3 * dx), S_ROW(r3 * dy)).xy);
	slope = (n1.xy / max(n1.z, 0.2)) * r1 * weight.x + (n2.xy / max(n2.z, 0.2)) * r2 * weight.y + (n3.xy / max(n3.z, 0.2)) * r3 * weight.z;
	orm = textureGrad(orm_map_, S_ROW(u1), S_ROW(r1 * dx), S_ROW(r1 * dy)).rgb * weight.x + textureGrad(orm_map_, S_ROW(u2), S_ROW(r2 * dx), S_ROW(r2 * dy)).rgb * weight.y + textureGrad(orm_map_, S_ROW(u3), S_ROW(r3 * dx), S_ROW(r3 * dy)).rgb * weight.z;
}

// Stones in courses, each one of its own length, height, tone and piece of the picture. at: metres.
//   size: length, height, joint, how unlike they are (0 to 1)      shape: how far the joint lies back, how round the arris, how much each swells, how unlike their tones
void bond_layer(sampler2D colour_map_, sampler2D normal_map_, sampler2D orm_map_, sampler2D chance_map_, vec2 at, float tile_m_, vec4 size, vec4 shape, out vec3 colour, out vec2 slope, out vec3 orm, out float joint, out float stone) {
	float pair = floor(at.y / (2.0 * size.y));
	float in_pair = at.y / (2.0 * size.y) - pair;
	float cut = 0.5 + (s_hash(vec2(pair, 3.0)) - 0.5) * 0.5 * size.w;
	float upper = step(cut, in_pair);
	float row = pair * 2.0 + upper;
	float high = 2.0 * size.y * mix(cut, 1.0 - cut, upper);
	float y = (in_pair - upper * cut) * 2.0 * size.y;
	float along = at.x / (2.0 * size.x) + mix(0.25 * mod(row, 2.0), s_hash(vec2(row, 7.0)), step(0.02, size.w));
	float duo = floor(along);
	float in_duo = along - duo;
	float split = 0.5 + (s_hash(vec2(duo, row + 0.5)) - 0.5) * 0.7 * size.w;
	float right = step(split, in_duo);
	float wide = 2.0 * size.x * mix(split, 1.0 - split, right);
	float x = (in_duo - right * split) * 2.0 * size.x;
	vec2 id = vec2(duo * 2.0 + right, row);
	vec2 chance = s_hash2(id + 0.5);
	stone = s_hash(id * 1.7 + 5.0);
	vec2 ragged = texture(chance_map_, S_ROW(at * 1.3)).rg - 0.5;
	vec2 near = min(vec2(x, y), vec2(wide - x, high - y)) + ragged * 0.35 * shape.y;
	vec2 side = sign(vec2(wide, high) * 0.5 - vec2(x, y));
	float edge = min(near.x, near.y) - 0.5 * size.z;
	float corner = shape.y - length(max(vec2(shape.y) - near + 0.5 * size.z, vec2(0.0)));
	edge = min(edge, corner);
	float width = max(length(vec2(length(dFdx(at)), length(dFdy(at)))) * 0.7, 0.0008);
	joint = 1.0 - s_ramp(-width, width + 0.0012, edge);
	vec2 dx = dFdx(at) / tile_m_;
	vec2 dy = dFdy(at) / tile_m_;
	vec2 flip = vec2(chance.x > 0.5 ? 1.0 : -1.0, 1.0);
	vec2 u = (at * flip) / tile_m_ + chance * 9.7;
	colour = textureGrad(colour_map_, S_ROW(u), S_ROW(dx * flip), S_ROW(dy * flip)).rgb;
	vec3 n = s_relief(textureGrad(normal_map_, S_ROW(u), S_ROW(dx * flip), S_ROW(dy * flip)).xy);
	slope = n.xy / max(n.z, 0.2) * flip;
	orm = textureGrad(orm_map_, S_ROW(u), S_ROW(dx * flip), S_ROW(dy * flip)).rgb;
	float arris = 1.0 - s_ramp(0.0, shape.y, edge);
	vec2 to_side = near.x < near.y ? vec2(-side.x, 0.0) : vec2(0.0, -side.y);
	float fade = clamp(shape.y / width * 0.5, 0.0, 1.0);
	slope += to_side * arris * (1.0 - joint) * 1.1 * fade;
	slope += -(vec2(x / wide, y / high) - 0.5) * vec2(-2.0) * shape.z * (1.0 - joint);
	slope += (s_hash2(id + 31.0) - 0.5) * 0.10 * size.w;
	colour *= 1.0 + (stone - 0.5) * 2.0 * shape.w;
	orm.r *= mix(1.0, 0.45, joint * clamp(shape.x * 60.0, 0.0, 1.0)) * mix(1.0, 0.86, arris);
	slope *= mix(1.0, 0.35, joint);
}

// Chance on a face that looks along n: laid on from the two sides it looks at most, melting into one another, so that nothing is torn where a round body turns. `tall`: how much longer it is upwards.
vec4 s_chance(sampler2D chance_map_, vec3 p, vec3 n, float scale, float tall, vec2 from) {
	vec3 a = pow(abs(n), vec3(6.0));
	a /= a.x + a.y + a.z;
	vec2 side_x = vec2(p.z, p.y * tall) * scale + from;
	vec2 side_z = vec2(p.x, p.y * tall) * scale + from + 0.37;
	vec2 top = p.xz * scale + from + 0.71;
	vec3 px = dFdx(p) * scale;
	vec3 py = dFdy(p) * scale;
	vec4 c = vec4(0.0);
	if (a.x > 0.02) {
		c += a.x * textureGrad(chance_map_, S_ROW(side_x), S_ROW(vec2(px.z, px.y * tall)), S_ROW(vec2(py.z, py.y * tall)));
	}
	if (a.z > 0.02) {
		c += a.z * textureGrad(chance_map_, S_ROW(side_z), S_ROW(vec2(px.x, px.y * tall)), S_ROW(vec2(py.x, py.y * tall)));
	}
	if (a.y > 0.02) {
		c += a.y * textureGrad(chance_map_, S_ROW(top), S_ROW(px.xz), S_ROW(py.xz));
	}
	return c;
}

// The weather. wear: openness, edge, sky, a number of the part's own (written by the mesher). how1: grime, streaks, damp, moss; how2: lichen, bare edges, bleached where rain washes, unevenness of tone. All 0 to 1.
void weather_layer(sampler2D chance_map_, vec3 p, vec3 n, vec4 wear, vec4 how1, vec4 how2, float damp_m, vec3 moss_tint, vec3 bare_tint, inout vec3 colour, inout float rough_, inout vec2 slope, inout float shade) {
	float upright = 1.0 - s_ramp(0.35, 0.8, abs(n.y));
	float up = s_ramp(0.35, 0.9, n.y);
	vec4 far = s_chance(chance_map_, p, n, 0.083, 1.0, vec2(0.0));
	vec4 mid = s_chance(chance_map_, p, n, 0.41, 1.0, vec2(0.3));
	vec4 fine = s_chance(chance_map_, p, n, 2.3, 1.0, vec2(0.7));
	float open = wear.r;
	float hollow = 1.0 - open;
	// tone: broad clouds, and each piece a little unlike the next
	colour *= 1.0 + how2.w * ((far.r - 0.5) * 0.55 + (mid.r - 0.5) * 0.35 + (wear.a - 0.5) * 0.5);
	// what the rain reaches is washed pale, what it does not keeps its soot
	float washed = s_ramp(0.35, 0.95, wear.b * 0.7 + far.g * 0.3) * how2.z;
	colour = mix(colour, mix(colour, vec3(dot(colour, vec3(0.33))), 0.35) * 1.28, washed * 0.6);
	float soot = how1.x * s_ramp(0.30, 1.05, hollow * 1.15 + (1.0 - wear.b) * 0.30 + (mid.g - 0.5) * 0.55 + (fine.g - 0.5) * 0.18);
	colour *= mix(vec3(1.0), vec3(0.34, 0.325, 0.30), soot);
	rough_ = mix(rough_, min(1.0, rough_ * 1.08), soot);
	// runs: threads that hang from what juts out and from the head of the wall, broken by the clouds
	vec4 run = s_chance(chance_map_, p, n, 0.17, 0.22, vec2(0.13));
	vec4 thread = s_chance(chance_map_, p, n, 0.71, 0.13, vec2(0.4));
	float runs = upright * how1.y * s_ramp(0.50, 0.92, run.a * 0.46 + thread.a * 0.18 + far.g * 0.24 + mid.r * 0.16) * (0.45 + 0.55 * s_ramp(0.15, 0.8, wear.b));
	colour *= mix(vec3(1.0), vec3(0.40, 0.40, 0.385), runs * 0.85);
	// water that rises out of the ground: its edge wanders, just over it lies a pale line of salts
	float level = damp_m * (0.45 + 0.75 * far.r + 0.30 * mid.r);
	float outside = 0.15 + 0.85 * s_ramp(0.05, 0.45, wear.b); // under a roof nothing of the kind
	float wet = outside * upright * how1.z * (1.0 - s_ramp(level * 0.35, level, p.y + (fine.r - 0.5) * 0.12));
	float salt = outside * upright * how1.z * s_ramp(level * 0.9, level, p.y) * (1.0 - s_ramp(level, level * 1.25 + 0.02, p.y)) * s_ramp(0.55, 0.9, mid.g);
	colour *= mix(vec3(1.0), vec3(0.56, 0.56, 0.50), wet);
	colour = mix(colour, vec3(0.62, 0.60, 0.55), salt * 0.35);
	rough_ *= mix(1.0, 0.86, wet);
	// lichen: round spots, pale grey and here and there yellow, where light and rain come
	float spots = how2.x * s_ramp(0.62, 0.98, (1.0 - s_chance(chance_map_, p, n, 0.77, 1.0, vec2(0.0)).b) * 0.55 + (1.0 - fine.b) * 0.25 + far.g * 0.34) * s_ramp(0.35, 0.9, wear.b) * (0.55 + 0.45 * up);
	colour = mix(colour, mix(vec3(0.42, 0.43, 0.38), vec3(0.47, 0.33, 0.08), s_ramp(0.52, 0.66, mid.r)), clamp(spots, 0.0, 1.0) * 0.75);
	// edges: rubbed and broken, the stone shows its inside
	float bare = how2.y * wear.g * s_ramp(0.30, 0.75, mid.g * 0.55 + fine.g * 0.55);
	colour = mix(colour, bare_tint * (0.8 + 0.4 * fine.g), clamp(bare, 0.0, 1.0) * 0.7);
	// moss: in what stays wet, never where the sun dries the open face
	float seat = up * 0.50 + wet * 0.55 + hollow * 0.42 + (far.g - 0.5) * 0.55 + (mid.g - 0.5) * 0.65;
	float moss = how1.w * s_ramp(0.42, 0.62, seat * (0.6 + 0.6 * how1.w) + (fine.g - 0.5) * 0.22);
	colour = mix(colour, moss_tint * (0.55 + 0.9 * fine.g) * mix(vec3(1.0), vec3(1.25, 1.05, 0.7), mid.r), clamp(moss, 0.0, 1.0));
	slope = mix(slope, slope * 0.5 + (fine.rg - 0.5) * 0.9, moss);
	rough_ = mix(rough_, 1.0, moss);
	shade *= mix(1.0, 0.62 + 0.38 * open, 0.85);
}

// Under a roof no rain falls: runs, damp, moss, lichen and washed tops stay away, soot keeps to the corners, wear stays. exposed: 1 in the open, 0 under a roof.
void s_shelter(float exposed, inout vec4 how1, inout vec4 how2) {
	how1 *= vec4(mix(0.12, 1.0, exposed), exposed, exposed, exposed);
	how2 *= vec4(exposed, mix(0.6, 1.0, exposed), exposed, mix(0.45, 1.0, exposed));
}

// A coat over what lies beneath (render, limewash, paint): it holds in the lee and comes off at edges, at the foot and in patches. thick: how high its broken rim stands. Gives how much of it is left.
float coat_left(sampler2D chance_map_, vec3 p, vec3 n, vec4 wear, float keep, float patch_m, out vec2 rim) {
	float broad = 0.60 * s_chance(chance_map_, p, n, 0.21 / patch_m, 1.0, vec2(0.0)).g + 0.27 * s_chance(chance_map_, p, n, 0.93 / patch_m, 1.0, vec2(0.21)).g;
	float a = broad + 0.13 * s_chance(chance_map_, p, n, 4.1 / patch_m, 1.0, vec2(0.6)).g;
	float bias = wear.g * 0.22 + (1.0 - s_ramp(0.0, 0.9, p.y)) * 0.10 - (1.0 - wear.r) * 0.08 - (1.0 - wear.b) * 0.16;
	float left = keep + 0.02 - a - bias;
	float soft_ = max(fwidth(a) * 1.2, 0.006);
	// the rim of what is left stands up: its slope across the picture, turned into one along the face
	vec2 across = vec2(dFdx(left), dFdy(left));
	vec2 step_ = vec2(length(dFdx(p)), length(dFdy(p)));
	rim = -across / max(step_, vec2(0.0001)) * (1.0 - s_ramp(0.0, 0.05, abs(left))) * 0.05;
	rim = clamp(rim, vec2(-0.9), vec2(0.9));
	return s_ramp(-soft_, soft_, left);
}

// Courses of a photographed wall, each moved along by itself and set in another order in every height of the picture. uv: in pictures; beds: up to sixteen heights of level joints, `many` of them.
void course_layer(sampler2D colour_map_, sampler2D normal_map_, sampler2D orm_map_, vec2 uv, mat4 beds, float many, out vec3 colour, out vec2 slope, out vec3 orm) {
	float block = floor(uv.y);
	float rest = uv.y - block;
	int n = int(many + 0.5);
	int first = int(floor(s_hash(vec2(block, 11.0)) * many));
	float from = 0.0;
	float bed = 0.0;
	float row = 0.0;
	for (int k = 0; k < 16; k++) {
		if (k >= n) {
			break;
		}
		int i = (first + k) % n;
		int j = (i + 1) % n;
		float here = beds[i / 4][i % 4];
		float high = beds[j / 4][j % 4] - here;
		high = high <= 0.0 ? high + 1.0 : high;
		bed = here;
		row = float(k);
		if (rest < from + high || k == n - 1) {
			break;
		}
		from += high;
	}
	vec2 chance = s_hash2(vec2(row, block) + 0.31);
	float way = chance.y > 0.5 ? 1.0 : -1.0;
	vec2 u = vec2(uv.x * way + chance.x * 13.7, bed + rest - from);
	vec2 dx = dFdx(uv) * vec2(way, 1.0);
	vec2 dy = dFdy(uv) * vec2(way, 1.0);
	colour = textureGrad(colour_map_, S_ROW(u), S_ROW(dx), S_ROW(dy)).rgb;
	vec3 n_ = s_relief(textureGrad(normal_map_, S_ROW(u), S_ROW(dx), S_ROW(dy)).xy);
	slope = n_.xy / max(n_.z, 0.2) * vec2(way, 1.0);
	orm = textureGrad(orm_map_, S_ROW(u), S_ROW(dx), S_ROW(dy)).rgb;
}

// Another colour for a photographed stone: near the photograph's own it only shifts, far from it the hues of the photograph give way, or brown made grey would show blue.
vec3 s_tinted(vec3 colour, vec3 own, vec3 tint) {
	vec3 lum = vec3(0.299, 0.587, 0.114);
	vec3 moved = colour * tint / max(own, vec3(0.004));
	vec3 plain_ = tint * dot(colour, lum) / max(dot(own, lum), 0.004);
	vec3 a = own / max(dot(own, lum), 0.004);
	vec3 b = tint / max(dot(tint, lum), 0.004);
	return mix(moved, plain_, clamp(length(a - b) * 1.6, 0.0, 0.85));
}
