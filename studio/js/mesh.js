// Turns the plain parts of a recipe (recipe.js `build`) into triangles. No library: the add-on and the game's core carry the same code.
// Texture coordinates are metres: u runs along the grain. Every count is the one recipe.js `triangles` tells.
import { flat, bent, ring, eased, labelled, triangles, sides, tubeSides, latheSides, ballSides, hashed, skinned, onSkin, shelled } from '../../recipe.js';

const RAD = Math.PI / 180, ENDS = [[-1, -1], [1, -1], [1, 1], [-1, 1]];

/** Triangles that share one material and move together. */
export class Bucket {
  constructor() { this.position = new Float32Array(3 * 512); this.normal = new Float32Array(3 * 512); this.uv = new Float32Array(2 * 512); this.index = new Uint32Array(3 * 1024); this.vertices = 0; this.indices = 0 }
  clear() { this.vertices = 0; this.indices = 0 }
  roomFor(v, i) {
    if ((this.vertices + v) * 3 > this.position.length) { const n = Math.max(this.vertices + v, this.position.length / 3 * 2); for (const [k, w] of [['position', 3], ['normal', 3], ['uv', 2]]) { const a = new Float32Array(n * w); a.set(this[k]); this[k] = a } }
    if (this.indices + i > this.index.length) { const a = new Uint32Array(Math.max(this.indices + i, this.index.length * 2)); a.set(this.index); this.index = a }
  }
}

// The part being drawn: its bucket, its turn, its place and where its texture starts.
let joined = false, along = 0; // a joined part takes its texture from where it stands, so that its neighbours carry it on
let to = null, m = null, ax = 0, ay = 0, az = 0, ou = 0, ov = 0;
function vertex(x, y, z, nx, ny, nz, u, v) {
  const at = to.vertices++, p = at * 3, q = at * 2;
  if (m) { const X = x, Y = y, Z = z, a = nx, b = ny, c = nz; x = m[0] * X + m[1] * Y + m[2] * Z; y = m[3] * X + m[4] * Y + m[5] * Z; z = m[6] * X + m[7] * Y + m[8] * Z; nx = m[0] * a + m[1] * b + m[2] * c; ny = m[3] * a + m[4] * b + m[5] * c; nz = m[6] * a + m[7] * b + m[8] * c }
  to.position[p] = x + ax; to.position[p + 1] = y + ay; to.position[p + 2] = z + az; to.normal[p] = nx; to.normal[p + 1] = ny; to.normal[p + 2] = nz; if (joined) [u, v] = laid(looks(nx, ny, nz), x + ax, y + ay, z + az);
  to.uv[q] = u + ou; to.uv[q + 1] = v + ov; return at;
}
/** Which way a face looks most: along x, y or z. `even`: how much it may look another way and still count as the first of them. */
function looks(x, y, z, even = 0) { const a = Math.abs(x) + even, b = Math.abs(y) + even, c = Math.abs(z); return a >= b && a >= c ? 0 : b >= c ? 1 : 2 }
/** Where a joined texture lies on a point of a face that looks along `side`. */
const laid = (side, x, y, z) => side === 0 ? (along === 1 ? [y, z] : [z, y]) : side === 1 ? (along === 2 ? [z, x] : [x, z]) : along === 1 ? [y, x] : [x, y];
/** A joined texture is laid on from one side for the whole of a triangle: where its corners look different ways, it gets corners of its own. */
function settled(corners) {
  const P = to.position, N = to.normal, sides = corners.map(k => looks(N[k * 3], N[k * 3 + 1], N[k * 3 + 2])); if (sides[0] === sides[1] && sides[1] === sides[2]) return corners;
  const [a, b, c] = corners.map(k => k * 3), u = [0, 1, 2].map(k => P[b + k] - P[a + k]), w = [0, 1, 2].map(k => P[c + k] - P[a + k]), n = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]], l = Math.hypot(...n), side = l > 1e-12 ? looks(n[0] / l, n[1] / l, n[2] / l, 1e-3) : sides[0];
  return corners.map((k, i) => { if (sides[i] === side) return k; const at = to.vertices++, p = k * 3; for (let j = 0; j < 3; j++) { P[at * 3 + j] = P[p + j]; N[at * 3 + j] = N[p + j] } to.uv.set(laid(side, P[p], P[p + 1], P[p + 2]), at * 2); return at });
}
function tri(a, b, c) { if (joined) [a, b, c] = settled([a, b, c]); to.index[to.indices++] = a; to.index[to.indices++] = b; to.index[to.indices++] = c }
function quad(a, b, c, d) { tri(a, b, c); tri(a, c, d) }
function turning(t) { // about x, then y, then z
  if (!t[0] && !t[1] && !t[2]) return null; const [cx, cy, cz] = t.map(d => Math.cos(d * RAD)), [sx, sy, sz] = t.map(d => Math.sin(d * RAD));
  return [cz * cy, cz * sy * sx - sz * cx, cz * sy * cx + sz * sx, sz * cy, sz * sy * sx + cz * cx, sz * sy * cx - cz * sx, -sy, cy * sx, cy * cx];
}
const longest = s => s[0] >= s[1] && s[0] >= s[2] ? 0 : s[1] >= s[2] ? 1 : 2, grainOf = (p, s) => p.grain ? 'xyz'.indexOf(p.grain) : longest(s);

// ---------------------------------------------------------------- box
const NAMES = ['left', 'right', 'bottom', 'top', 'back', 'front'], FACES = [[0, -1, 2, 1], [0, 1, 1, 2], [1, -1, 0, 2], [1, 1, 2, 0], [2, -1, 1, 0], [2, 1, 0, 1]]; // normal axis, way, and the two axes that run anticlockwise seen from outside
function box(p, near, open) {
  const s = p.size, h = [s[0] / 2, s[1] / 2, s[2] / 2], grain = grainOf(p, s), hidden = p.hide ?? [];
  if (near && p.bow > 0) return bowed(p, h, grain, open);
  const e = near && p.round > 0 ? eased(p.round) : 0, r = e ? Math.min(p.round, Math.min(...h) * 0.98) : 0, taper = p.taper ?? 1;
  const at = [0, 0, 0], n = [0, 0, 0];
  const put = (u, v) => { // at, n: from the middle of the box
    if (taper === 1) return vertex(at[0], at[1] + h[1], at[2], n[0], n[1], n[2], u, v); let [x, y, z] = at, [nx, ny, nz] = n;
    if (taper !== 1) { const k = taper + (1 - taper) * (y / s[1] + 0.5); x *= k; z *= k; ny -= (1 - taper) * (Math.abs(nx) * h[0] + Math.abs(nz) * h[2]) / s[1]; const l = Math.hypot(nx, ny, nz); nx /= l; ny /= l; nz /= l }
    return vertex(x, y + h[1], z, nx, ny, nz, u, v);
  };
  const axes = f => { const [k, , a, b] = FACES[f]; return (grain === k && k !== 1 ? b === 2 - k : grain === b || grain !== a && h[a] < h[b]) ? [b, a] : [a, b] }; // which way u and v run on a face; where the grain comes out of an upright one, u is level: courses of brick go round a pier
  for (let f = 0; f < 6; f++) {
    const [k, way, a, b] = FACES[f], name = NAMES[f]; if (hidden.includes(name)) continue;
    open(p.faces?.[name] ?? p.material); const [gu, gv] = axes(f), c = to.vertices;
    for (const [i, j] of ENDS) { at[k] = way * h[k]; at[a] = i * (h[a] - r); at[b] = j * (h[b] - r); n[0] = n[1] = n[2] = 0; n[k] = way; put(at[gu], at[gv]) }
    quad(c, c + 1, c + 2, c + 3);
  }
  if (labelled(p)) stick(p, h, h[2], h[1], open);
  if (!e) return; open(p.material);
  for (let k = 0; k < 3; k++) for (const i of [-1, 1]) for (const j of [-1, 1]) { // the edges that run along k
    const a = (k + 1) % 3, b = (k + 2) % 3, turn = i * j, f = a * 2 + (i > 0 ? 1 : 0), [gu, gv] = axes(f), row = [];
    for (let q = 0; q <= e; q++) { const t = q / e * Math.PI / 2, ca = Math.cos(t), cb = Math.sin(t), arc = t * r; for (const w of [-1, 1]) { at[k] = w * (h[k] - r); at[a] = i * (h[a] - r + r * ca); at[b] = j * (h[b] - r + r * cb); n[k] = 0; n[a] = i * ca; n[b] = j * cb; const along = at[k], over = j * (h[b] - r + arc); row.push(put(gu === k ? along : over, gu === k ? over : along)) } }
    for (let q = 0; q < e; q++) { const o = q * 2; if (turn > 0) quad(row[o], row[o + 2], row[o + 3], row[o + 1]); else quad(row[o], row[o + 1], row[o + 3], row[o + 2]) }
  }
  for (const i of [-1, 1]) for (const j of [-1, 1]) for (const l of [-1, 1]) { // the corners
    const rows = [], [gu, gv] = axes(i > 0 ? 1 : 0), out = i * j * l > 0;
    for (let q = 0; q <= e; q++) { const row = []; for (let w = 0; w <= q; w++) { const t = q / e * Math.PI / 2, f = q ? w / q * Math.PI / 2 : 0; n[0] = i * Math.cos(t); n[1] = j * Math.sin(t) * Math.cos(f); n[2] = l * Math.sin(t) * Math.sin(f); at[0] = i * (h[0] - r) + r * n[0]; at[1] = j * (h[1] - r) + r * n[1]; at[2] = l * (h[2] - r) + r * n[2]; row.push(put(at[gu], at[gv])) } rows.push(row) }
    for (let q = 0; q < e; q++) for (let w = 0; w <= q; w++) { const a = rows[q][w], b = rows[q + 1][w], c = rows[q + 1][w + 1]; out ? tri(a, b, c) : tri(a, c, b); if (w < q) { const d = rows[q][w + 1]; out ? tri(a, c, d) : tri(a, d, c) } }
  }
}
/** The label on the front: four shares of its width and height, a hair above the face. */
function stick(p, h, z, lift, open) { const [x0, y0, x1, y1] = p.label.at, w = h[0] * 2, t = h[1] * 2, up = lift - h[1]; open(p.label.material); quad(...[[x0, y0], [x1, y0], [x1, y1], [x0, y1]].map(([x, y]) => vertex((x - 0.5) * w, y * t + up, z + 0.0004, 0, 0, 1, x * w, y * t))) }
function bowed(p, h, grain, open) { // a front that swells by p.bow: spines of books, old screens
  const b = Math.min(p.bow, h[2]), plan = [[-h[0], h[2] - b], [-h[0] * 0.5, h[2] - b * 0.22], [h[0] * 0.5, h[2] - b * 0.22], [h[0], h[2] - b], [h[0], -h[2]], [-h[0], -h[2]]], hidden = p.hide ?? [], H = h[1] * 2, lean = Math.min(0.9, b / h[0] * 1.4);
  const is = side => !hidden.includes(side) && (open(p.faces?.[side] ?? p.material), true), wall = (i, j, na, nb) => { const [x0, z0] = plan[i], [x1, z1] = plan[j], l = Math.hypot(x1 - x0, z1 - z0), g = grain === 1; quad(...[[x0, 0, z0, na, 0], [x1, 0, z1, nb, l], [x1, H, z1, nb, l], [x0, H, z0, na, 0]].map(([x, y, z, n, u]) => vertex(x, y, z, n[0], 0, n[1], g ? y : u + x0, g ? u + x0 : y))) }, lay = a => { const l = Math.hypot(a, 1); return [a / l, 1 / l] };
  if (is('front')) { wall(0, 1, lay(-lean), lay(-lean * 0.4)); wall(1, 2, lay(-lean * 0.4), lay(lean * 0.4)); wall(2, 3, lay(lean * 0.4), lay(lean)) }
  if (is('right')) wall(3, 4, [1, 0], [1, 0]); if (is('back')) wall(4, 5, [0, -1], [0, -1]); if (is('left')) wall(5, 0, [-1, 0], [-1, 0]);
  if (labelled(p)) stick(p, h, h[2] - b * 0.22, h[1], open);
  for (const [side, y, way] of [['top', H, 1], ['bottom', 0, -1]]) if (is(side)) { const c = plan.map(([x, z]) => vertex(x, y, z, 0, way, 0, x, z)); for (let k = 1; k < 5; k++) way > 0 ? tri(c[0], c[k], c[k + 1]) : tri(c[0], c[k + 1], c[k]) }
}

// ---------------------------------------------------------------- cyl, ball
function cyl(p, level) {
  const [r0, h, r1] = p.size, n = sides(Math.max(r0, r1), level), e = level === 0 && p.round > 0 ? Math.min(p.round, r0 * 0.9, r1 * 0.9, h * 0.45) : 0, slope = (r0 - r1) / h, l = Math.hypot(1, slope), along = p.grain ? p.grain === 'y' : h >= 2 * Math.max(r0, r1);
  const rings = level === 0 && p.round > 0 ? [[r0 - e, 0, 0, -1], [r0, e, 1 / l, slope / l], [r1, h - e, 1 / l, slope / l], [r1 - e, h, 0, 1]] : [[r0, 0, 1 / l, slope / l], [r1, h, 1 / l, slope / l]], first = [], wide = 2 * Math.PI * Math.max(r0, r1);
  for (const [r, y, out, up] of rings) { first.push(to.vertices); for (let k = 0; k <= n; k++) { const a = k / n * 2 * Math.PI, c = Math.cos(a), s = Math.sin(a), round = k / n * wide; vertex(r * c, y, r * s, c * out, up, s * out, along ? y : round, along ? round : y) } }
  for (let q = 0; q + 1 < rings.length; q++) for (let k = 0; k < n; k++) { const a = first[q] + k, b = first[q + 1] + k; quad(a, b, b + 1, a + 1) }
  for (const [r, y, way] of [[rings[0][0], 0, -1], [rings[rings.length - 1][0], h, 1]]) { const c = to.vertices; for (let k = 0; k < n; k++) { const a = k / n * 2 * Math.PI; vertex(r * Math.cos(a), y, r * Math.sin(a), 0, way, 0, r * Math.cos(a), r * Math.sin(a)) } for (let k = 1; k + 1 < n; k++) way > 0 ? tri(c, c + k + 1, c + k) : tri(c, c + k, c + k + 1) }
}
function ball(p, level) {
  const r = p.size[0], n = ballSides(r, level), half = n / 2, first = to.vertices;
  for (let q = 0; q <= half; q++) for (let k = 0; k <= n; k++) { const b = q / half * Math.PI, a = k / n * 2 * Math.PI, x = Math.sin(b) * Math.cos(a), y = -Math.cos(b), z = Math.sin(b) * Math.sin(a); vertex(x * r, y * r, z * r, x, y, z, a * r, b * r) }
  for (let q = 0; q < half; q++) for (let k = 0; k < n; k++) { const a = first + q * (n + 1) + k, b = a + n + 1; if (q > 0) tri(a, b, a + 1); if (q + 1 < half) tri(a + 1, b, b + 1) }
}

// ---------------------------------------------------------------- puff: a cushion
const PLUMP = 0.035; // a corner eased by more than this shows its sides: it gets twice as many
let px = 0, py = 0, pz = 0; // where `swell` puts a point
function puff(p, level) {
  const s = p.size, thin = longest([-s[0], -s[1], -s[2]]), h = [s[0] / 2, s[1] / 2, s[2] / 2], least = Math.min(h[0], h[1], h[2]), r = Math.min(p.round > 0 ? p.round : least * 0.6, least * 0.98), crown = Math.min(p.crown ?? s[thin] * 0.12, s[thin] * 0.46), sag = Math.min(p.sag ?? 0, s[thin] * 0.4), A = (thin + 1) % 3, B = (thin + 2) % 3;
  if (level === 2) return box({ ...p, round: 0 }, false, () => {});
  const plump = crown / (s[thin] * 0.46), power = 2.6 - plump, pull = plump > 0.6 ? 0.07 * plump : 0, side = pull ? 0 : crown * 0.5, hA = h[A], hB = h[B], hT = h[thin]; // a loose pillow: thin rim, full middle, sides drawn in between its corners
  const swell = (x, y, z) => { // from the eased box to the swollen cushion
    const qa = A === 0 ? x : A === 1 ? y : z, qb = B === 0 ? x : B === 1 ? y : z, qt = thin === 0 ? x : thin === 1 ? y : z, a = qa / hA, b = qb / hB, t = qt / hT, full = (1 - Math.pow(Math.min(1, Math.abs(a)), power)) * (1 - Math.pow(Math.min(1, Math.abs(b)), power));
    const oa = qa * (1 - side / hA * t * t) * (1 - pull * (1 - b * b)), ob = qb * (1 - side / hB * t * t) * (1 - pull * (1 - a * a)); let ot = qt * (1 - crown / hT * (1 - full)); if (t > 0 && sag) ot -= sag * t * Math.exp(-2.6 * (a * a + b * b));
    if (thin === 1) { px = ob; py = ot; pz = oa } else if (thin === 2) { px = oa; py = ob; pz = ot } else { px = ot; py = oa; pz = ob }
  };
  const near = level === 0, list = k => { const i = h[k] - r, line = near ? k === thin ? [[-1, -i], [0, -i], [0, 0], [0, i], [1, i]] : [[-1, -i], [0, -i], [0, -i * 0.55], [0, 0], [0, i * 0.55], [0, i], [1, i]] : [[-1, -i], [0, -i], [0, i], [1, i]]; if (near && r > PLUMP) { line.splice(1, 0, [-0.4142, -i]); line.splice(-1, 0, [0.4142, i]) } return line };
  const seams = [], e = least * 0.002 + 1e-5, d = [0, 0, 0], q = [0, 0, 0];
  for (let f = 0; f < 6; f++) {
    const [k, way, a, b] = FACES[f], la = list(a), lb = list(b), first = to.vertices, rim = k === thin && near && p.seam > 0 ? [] : null, w = la.length;
    for (let j = 0; j < lb.length; j++) for (let i = 0; i < w; i++) {
      d[k] = way; d[a] = la[i][0]; d[b] = lb[j][0]; const l = Math.hypot(d[0], d[1], d[2]), nx = d[0] / l, ny = d[1] / l, nz = d[2] / l; q[k] = way * (h[k] - r) + r * d[k] / l; q[a] = la[i][1] + r * d[a] / l; q[b] = lb[j][1] + r * d[b] / l;
      const big = Math.abs(nx) > 0.7, u = big ? ny : nx; let tx = (big ? 0 : 1) - u * nx, ty = (big ? 1 : 0) - u * ny, tz = -u * nz; const vx = ny * tz - nz * ty, vy = nz * tx - nx * tz, vz = nx * ty - ny * tx; // two ways along the surface, moved as the cushion swells
      swell(q[0], q[1], q[2]); const ox = px, oy = py, oz = pz; swell(q[0] + tx * e, q[1] + ty * e, q[2] + tz * e); const ax1 = px - ox, ay1 = py - oy, az1 = pz - oz; swell(q[0] + vx * e, q[1] + vy * e, q[2] + vz * e); const bx = px - ox, by = py - oy, bz = pz - oz, cx = ay1 * bz - az1 * by, cy = az1 * bx - ax1 * bz, cz = ax1 * by - ay1 * bx, ln = Math.hypot(cx, cy, cz) || 1;
      vertex(ox, oy + h[1], oz, cx / ln, cy / ln, cz / ln, q[a], q[b]); if (rim && (i === 0 || j === 0 || i === w - 1 || j === lb.length - 1)) rim[j * w + i] = [[ox, oy, oz], [cx / ln, cy / ln, cz / ln]];
    }
    for (let j = 0; j + 1 < lb.length; j++) for (let i = 0; i + 1 < w; i++) { const c = first + j * w + i; quad(c, c + 1, c + w + 1, c + w) }
    if (rim) { const loop = [], v = lb.length; for (let i = 0; i < w - 1; i++) loop.push(rim[i]); for (let j = 0; j < v - 1; j++) loop.push(rim[j * w + w - 1]); for (let i = w - 1; i > 0; i--) loop.push(rim[(v - 1) * w + i]); for (let j = v - 1; j > 0; j--) loop.push(rim[j * w]); seams.push(loop) }
  }
  for (const loop of seams) { // the cord sewn round the edge
    const n = loop.length, c = p.seam, first = to.vertices; let run = 0;
    for (let k = 0; k <= n; k++) {
      const [o, N] = loop[k % n], B = loop[(k + n - 1) % n][0], F = loop[(k + 1) % n][0], x = F[0] - B[0], y = F[1] - B[1], z = F[2] - B[2], l = Math.hypot(x, y, z) || 1, sx = (N[1] * z - N[2] * y) / l, sy = (N[2] * x - N[0] * z) / l, sz = (N[0] * y - N[1] * x) / l; run += Math.hypot(o[0] - B[0], o[1] - B[1], o[2] - B[2]);
      for (let i = -1; i < 2; i++) { const f = i ? 0.35 : 1, g = i * 0.94, a = N[0] * f + sx * g, b = N[1] * f + sy * g, d = N[2] * f + sz * g, ln = Math.hypot(a, b, d), u = i ? -c * 0.25 : c; vertex(o[0] + sx * i * c + N[0] * u, o[1] + sy * i * c + N[1] * u + h[1], o[2] + sz * i * c + N[2] * u, a / ln, b / ln, d / ln, run, (i + 1) * c) }
    }
    for (let k = 0; k < n; k++) for (const w of [0, 1]) { const a = first + k * 3 + w; quad(a, a + 3, a + 4, a + 1) }
  }
}

// ---------------------------------------------------------------- prism
const cross = (a, b, c) => (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
/** Whether something of `rings` stands between a and b: an edge across the way, or a corner on it. */
function blocked(a, b, all, rings) {
  const same = (p, q) => p[0] === q[0] && p[1] === q[1], x = b[0] - a[0], y = b[1] - a[1], long = x * x + y * y;
  for (const ring of rings) for (let k = 0; k < ring.length; k++) {
    const c = all[ring[k]], e = all[ring[(k + 1) % ring.length]], C = cross(a, b, c); if (same(c, a) || same(c, b)) continue; const t = (c[0] - a[0]) * x + (c[1] - a[1]) * y;
    if (Math.abs(C) <= 1e-9 * long && t > 0 && t < long) return true; if (same(e, a) || same(e, b)) continue; if (C * cross(a, b, e) < 0 && cross(c, e, a) * cross(c, e, b) < 0) return true;
  }
  return false;
}
/** Cuts an outline (anticlockwise, holes clockwise) into triangles; gives places in the list of all points, outline first. */
export function cut(outline, holes = []) {
  const all = [...outline, ...holes.flat()]; let loop = outline.map((_, k) => k), start = outline.length;
  const parts = holes.map(h => { const ids = h.map((_, k) => start + k); start += h.length; return ids }).sort((a, b) => Math.max(...b.map(k => all[k][0])) - Math.max(...a.map(k => all[k][0])));
  for (const [at, ids] of parts.entries()) { // a bridge from the hole's rightmost point to a point that sees it
    let far = 0; ids.forEach((id, k) => { if (all[id][0] > all[ids[far]][0]) far = k }); const a = all[ids[far]]; let best = -1, least = Infinity;
    loop.forEach((id, k) => { const b = all[id], d = Math.hypot(b[0] - a[0], b[1] - a[1]); if (d >= least) return; const i = all[loop[(k + loop.length - 1) % loop.length]], j = all[loop[(k + 1) % loop.length]]; const inside = cross(i, b, j) >= 0 ? cross(i, b, a) >= 0 && cross(b, j, a) >= 0 : cross(i, b, a) >= 0 || cross(b, j, a) >= 0; if (!inside) return; if (blocked(a, b, all, [loop, ...parts.slice(at)])) return; best = k; least = d });
    if (best < 0) best = 0; loop = [...loop.slice(0, best + 1), ...ids.slice(far), ...ids.slice(0, far + 1), ...loop.slice(best)];
  }
  const out = []; let guard = loop.length * loop.length + 8, k = 0;
  while (loop.length > 3 && guard-- > 0) {
    const n = loop.length, i = loop[(k + n - 1) % n], j = loop[k % n], l = loop[(k + 1) % n], a = all[i], b = all[j], c = all[l]; let ear = cross(a, b, c) > 1e-14;
    if (ear) for (const o of loop) { if (o === i || o === j || o === l) continue; const q = all[o]; if ((q[0] === a[0] && q[1] === a[1]) || (q[0] === b[0] && q[1] === b[1]) || (q[0] === c[0] && q[1] === c[1])) continue; if (cross(a, b, q) >= -1e-12 && cross(b, c, q) >= -1e-12 && cross(c, a, q) >= -1e-12) { ear = false; break } }
    if (ear) { out.push([i, j, l]); loop.splice(k % n, 1); k = Math.max(0, k % n - 1) } else k = (k + 1) % n;
  }
  while (loop.length > 3) { out.push([loop[0], loop[1], loop[2]]); loop.splice(1, 1) } // what is left is flat
  out.push([loop[0], loop[1], loop[2]]); return out;
}
let lastOutline = null, lastCut = null; // copies of one part share their outline
function prism(p, level) {
  const deep = p.size[0], z = deep / 2, near = level === 0, rings = [flat(p.points, level), ...(p.holes ?? []).map(h => flat([...h].reverse().map((q, k, all) => [q[0], q[1], q[2] ?? 0, -(all[(k + 1) % all.length][3] ?? 0)]), level))];
  let lx = Infinity, hx = -Infinity, ly = Infinity, hy = -Infinity; for (const q of rings[0]) { lx = Math.min(lx, q[0]); hx = Math.max(hx, q[0]); ly = Math.min(ly, q[1]); hy = Math.max(hy, q[1]) }
  const grain = grainOf(p, [hx - lx, hy - ly, deep]), e = near && p.round > 0 ? Math.min(p.round, z * 0.9, (hx - lx) * 0.4, (hy - ly) * 0.4) : 0;
  const inset = rings.map(r => e ? r.map(q => { const d = Math.max(0.3, 1 + q[2] * q[4] + q[3] * q[5]); return [q[0] - e * (q[2] + q[4]) / d, q[1] - e * (q[3] + q[5]) / d] }) : r)
  // the caps are cut along the eased edge, which a curved hole near it needs; where a corner is tighter than its edge is soft, that edge would fold over, and they are cut as drawn
  const folds = e && rings.some((r, w) => r.some((q, k) => { const n = (k + 1) % r.length, a = inset[w][k], b = inset[w][n], x = r[n][0] - q[0], y = r[n][1] - q[1]; return x * x + y * y > 1e-12 && (b[0] - a[0]) * x + (b[1] - a[1]) * y <= 0 })), lines = (folds ? rings : inset).map(r => r.map(q => [q[0], q[1]])), key = JSON.stringify(lines); if (key !== lastOutline) { lastOutline = key; lastCut = cut(lines[0], lines.slice(1)) }
  for (const way of [1, -1]) { const first = to.vertices; for (const r of inset) for (const q of r) vertex(q[0], q[1], way * z, 0, 0, way, grain === 1 ? q[1] : q[0], grain === 1 ? q[0] : q[1]); for (const [a, b, c] of lastCut) way > 0 ? tri(first + a, first + b, first + c) : tri(first + a, first + c, first + b) }
  rings.forEach((r, w) => { let run = 0; const n = r.length;
    for (let k = 0; k < n; k++) {
      const a = r[k], b = r[(k + 1) % n], l = Math.hypot(b[0] - a[0], b[1] - a[1]), put = (q, nx, ny, nz, zz, s) => vertex(q[0], q[1], zz, nx, ny, nz, grain === 2 ? zz : s, grain === 2 ? s : zz), o = z - e;
      quad(put(a, a[4], a[5], 0, -o, run), put(b, b[2], b[3], 0, -o, run + l), put(b, b[2], b[3], 0, o, run + l), put(a, a[4], a[5], 0, o, run));
      if (e) { const ia = inset[w][k], ib = inset[w][(k + 1) % n]; quad(put(a, a[4], a[5], 0, o, run), put(b, b[2], b[3], 0, o, run + l), put(ib, 0, 0, 1, z, run + l), put(ia, 0, 0, 1, z, run)); quad(put(ia, 0, 0, -1, -z, run), put(ib, 0, 0, -1, -z, run + l), put(b, b[2], b[3], 0, -o, run + l), put(a, a[4], a[5], 0, -o, run)) }
      run += l;
    } });
}

// ---------------------------------------------------------------- lathe
function lathe(p, level) {
  const points = flat(p.points, level, false), sweep = p.sweep ?? 360, n = latheSides(p, points, level), wide = Math.max(...points.map(q => q[0])), tall = Math.max(...points.map(q => q[1])) - Math.min(...points.map(q => q[1])), along = p.grain ? p.grain === 'y' : sweep >= 360 && tall > 2 * wide, o = p.oval ?? 1; let run = 0;
  const put = (x, y, z, nx, ny, nz, u, v) => { if (o === 1) return vertex(x, y, z, nx, ny, nz, u, v); const l = Math.hypot(nx / o, ny, nz) || 1; vertex(x * o, y, z, nx / o / l, ny / l, nz / l, u, v) }; // drawn wider or narrower across: an egg, a bath tub
  for (let q = 0; q + 1 < points.length; q++) {
    const a = points[q], b = points[q + 1], l = Math.hypot(b[0] - a[0], b[1] - a[1]), first = to.vertices;
    for (let k = 0; k <= n; k++) { const t = k / n * sweep * RAD, c = Math.cos(t), s = -Math.sin(t), round = k / n * sweep * RAD * wide; put(a[0] * c, a[1], a[0] * s, a[4] * c, a[5], a[4] * s, along ? run : round, along ? round : run); put(b[0] * c, b[1], b[0] * s, b[2] * c, b[3], b[2] * s, along ? run + l : round, along ? round : run + l) }
    for (let k = 0; k < n; k++) { const i = first + k * 2; if (a[0] > 1e-7) tri(i, i + 2, i + 1); if (b[0] > 1e-7) tri(i + 1, i + 2, i + 3) } run += l;
  }
  if (sweep < 360) { const same = Math.hypot(points[0][0] - points[points.length - 1][0], points[0][1] - points[points.length - 1][1]) < 1e-7, outline = same ? points.slice(0, -1) : points, faces = outline.length > 2 ? cut(outline) : []; // a sheet without thickness has no cut face
    for (const [t, way] of [[0, 1], [sweep * RAD, -1]]) { const c = Math.cos(t), s = -Math.sin(t), first = to.vertices, N = [-s * way, 0, c * way]; for (const q of outline) put(q[0] * c, q[1], q[0] * s, N[0], 0, N[2], q[0], q[1]); for (const [i, j, k] of faces) way > 0 ? tri(first + i, first + j, first + k) : tri(first + i, first + k, first + j) } }
}

// ---------------------------------------------------------------- skin
/** A body through rings: every point looks out along the cross of the two ways over the surface. */
function skin(p, level) {
  const { n, rows } = skinned(p, level), many = rows.length, at = rows.map(w => Array.from({ length: n }, (_, i) => onSkin(p, w, i / n * 2 * Math.PI))), round = Math.max(...rows.map(w => (w.x + (w.z + w.y) / 2) / 2)), level_ = p.grain === 'x', first = to.vertices;
  for (let r = 0; r < many; r++) for (let i = 0; i <= n; i++) {
    const k = i % n, a = at[Math.min(many - 1, r + 1)][k], b = at[Math.max(0, r - 1)][k], c = at[r][(k + 1) % n], d = at[r][(k + n - 1) % n], s0 = a[0] - b[0], s1 = a[1] - b[1], s2 = a[2] - b[2], t0 = c[0] - d[0], t1 = c[1] - d[1], t2 = c[2] - d[2];
    let x = s1 * t2 - s2 * t1, y = s2 * t0 - s0 * t2, z = s0 * t1 - s1 * t0; const l = Math.hypot(x, y, z); if (l > 1e-14) { x /= l; y /= l; z /= l } else { const w = rows[r], e = Math.cos(k / n * 2 * Math.PI), f = Math.sin(k / n * 2 * Math.PI); x = w.a[0] * e + w.f[0] * f; y = w.a[1] * e + w.f[1] * f; z = w.a[2] * e + w.f[2] * f }
    const u = rows[r].run, v = i / n * 2 * Math.PI * round, q = at[r][k]; vertex(q[0], q[1], q[2], x, y, z, level_ ? v : u, level_ ? u : v);
  }
  for (let r = 0; r + 1 < many; r++) for (let i = 0; i < n; i++) { const k = first + r * (n + 1) + i; quad(k, k + n + 1, k + n + 2, k + 1) }
  for (const [r, side, out] of [[0, 'bottom', -1], [many - 1, 'top', 1]]) { if (p.hide?.includes(side)) continue; const w = rows[r], c = to.vertices; for (let i = 0; i < n; i++) { const q = at[r][i], t = i / n * 2 * Math.PI; vertex(q[0], q[1], q[2], w.way[0] * out, w.way[1] * out, w.way[2] * out, w.x * Math.cos(t), w.z * Math.sin(t)) } vertex(w.o[0], w.o[1], w.o[2], w.way[0] * out, w.way[1] * out, w.way[2] * out, 0, 0); for (let i = 0; i < n; i++) if (out > 0) tri(c + n, c + (i + 1) % n, c + i); else tri(c + n, c + i, c + (i + 1) % n) } // round their middle: a line with folds is no plain polygon
}

// ---------------------------------------------------------------- shell
/** A smooth surface through a net of points: its front, its back a thickness behind it, and the rims between them. The texture is measured from the middle of each row, and up each column, unless `points` say where it lies. */
function shell(p, level) {
  const { R, C, around, along, P, N, T, S, laid } = shelled(p, level), thick = p.size[0], shown = k => !p.hide?.includes(k), mid = C >> 1, U = Array(R * C), V = Array(R * C), far = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]), turned = p.grain === 'y', put = (k, back, n, way, u, v) => vertex(P[k][0] - N[k][0] * back, P[k][1] - N[k][1] * back, P[k][2] - N[k][2] * back, n[0] * way, n[1] * way, n[2] * way, turned ? v : u, turned ? u : v);
  const face = laid ? (k, back, n, way) => vertex(P[k][0] - N[k][0] * back, P[k][1] - N[k][1] * back, P[k][2] - N[k][2] * back, n[0] * way, n[1] * way, n[2] * way, laid[k][0], laid[k][1]) : (k, back, n, way) => put(k, back, n, way, U[k], V[k]); // where the recipe says how it lies in its picture
  const plain = laid && ['left', 'right', 'top', 'bottom'].every(k => !shown(k)); // no rim and its own place in the picture: nothing is measured along it
  if (!plain) for (let r = 0; r < R; r++) { const o = r * C; U[o + mid] = 0; for (let c = mid + 1; c < C; c++) U[o + c] = U[o + c - 1] + far(P[o + c], P[o + c - 1]); for (let c = mid - 1; c >= 0; c--) U[o + c] = U[o + c + 1] - far(P[o + c], P[o + c + 1]); for (let c = 0; c < C; c++) V[o + c] = r ? V[o - C + c] + far(P[o + c], P[o - C + c]) : 0 }
  if (around && !plain) { let sum = 0; for (let r = 0; r < R; r++) sum += U[r * C + C - 1] - U[r * C]; for (let r = 0; r < R; r++) { const o = r * C, long = U[o + C - 1] - U[o]; for (let c = 0; c < C; c++) U[o + c] = long > 1e-9 ? U[o + c] / long * sum / R : (c - mid) / (C - 1) * sum / R } } // rings of any size carry the picture as often: it is drawn together, never askew
  const same = (a, b) => P[a][0] === P[b][0] && P[a][1] === P[b][1] && P[a][2] === P[b][2], lay = (way, a, b, c, d, k) => { if (way < 0) [b, d] = [d, b]; const cross = !same(k, k + C + 1), l = !(same(k, k + 1) || same(k + 1, k + C + 1)), u = !(same(k, k + C) || same(k + C, k + C + 1)); if (cross && (way < 0 ? u : l)) tri(a, b, c); if (cross && (way < 0 ? l : u)) tri(a, c, d) }; // where corners meet in one point there is nothing to see
  if (p.grain === 'z') for (let k = 0; k < R * C; k++) { U[k] = P[k][0]; V[k] = P[k][1] } // laid on from in front: rock, earth, snow
  to.roomFor(2 * (p.flat ? 4 * (R - 1) * (C - 1) : R * C) + 4 * (R + C) + (p.joined ? 12 * (R - 1) * (C - 1) : 0), 0); // more corners than its triangles tell: those that meet in one point
  for (const [side, back, way] of [['front', 0, 1], ['back', thick, -1]]) { if (!shown(side)) continue; const first = to.vertices;
    if (p.flat) for (let r = 0; r + 1 < R; r++) for (let c = 0; c + 1 < C; c++) { const k = r * C + c, q = [k, k + 1, k + C + 1, k + C], at = q.map(i => P[i].map((v, w) => v - N[i][w] * back)), a = at[2].map((v, w) => v - at[0][w]), b = at[3].map((v, w) => v - at[1][w]), n = [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], l = Math.hypot(...n), f = l > 1e-14 ? n.map(v => v / l) : N[k], i = to.vertices; for (const j of q) face(j, back, f, way); lay(way, i, i + 1, i + 2, i + 3, k) }
    else { for (let k = 0; k < R * C; k++) face(k, back, N[k], way); for (let r = 0; r + 1 < R; r++) for (let c = 0; c + 1 < C; c++) { const k = r * C + c, i = first + k; lay(way, i, i + 1, i + C + 1, i + C, k) } }
  }
  for (const [side, from, step, many, ways, out, shut] of [['bottom', 0, 1, C, S, -1, along], ['right', C - 1, C, R, T, 1, around], ['top', (R - 1) * C, 1, C, S, 1, along], ['left', 0, C, R, T, -1, around]]) { if (shut || !shown(side)) continue; const first = to.vertices, along_ = step === 1 ? U : V, on = (side === 'bottom' || side === 'right');
    for (let j = 0; j < many; j++) { const k = from + step * j, n = N[k], w = ways[k], d = w[0] * n[0] + w[1] * n[1] + w[2] * n[2], o = [w[0] - n[0] * d, w[1] - n[1] * d, w[2] - n[2] * d], l = Math.hypot(...o) || 1, f = o.map(v => v / l); put(k, 0, f, out, along_[k], 0); put(k, thick, f, out, along_[k], -thick) }
    for (let j = 0; j + 1 < many; j++) { const i = first + 2 * j; if (on) quad(i, i + 1, i + 3, i + 2); else quad(i, i + 2, i + 3, i + 1) } }
}

// ---------------------------------------------------------------- tube
/** Which way each stretch of a path goes, and how far. Two bends may meet in one point: a stretch of no length goes the way of its neighbour. */
function straights(path, dir) {
  for (let k = 0; k + 1 < path.length; k++) { const d = path[k + 1].map((v, w) => v - path[k][w]), l = Math.hypot(...d); dir.push(l > 1e-9 ? [d[0] / l, d[1] / l, d[2] / l, l] : null) }
  for (let k = 0; k < dir.length; k++) dir[k] ??= [...(dir[k - 1] ?? dir.find(Boolean) ?? [0, 1, 0, 0]).slice(0, 3), 0];
}
/** An outline (side, up) drawn along a path, mitred at its corners: mouldings, casings, gutters. */
function sweep(p, level) {
  const path = bent(p.path, p.bend ?? 0, level), closed = ring(path), line = flat(p.points, level), n = line.length, segs = path.length - 1, dir = [], X = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], unit = v => { const l = Math.hypot(...v) || 1; return v.map(x => x / l) }, dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; let run = 0;
  straights(path, dir); let side = unit(X(dir[0], Math.abs(dir[0][1]) > 0.95 ? [0, 0, 1] : [0, 1, 0])), ends = [];
  for (let k = 0; k < segs; k++) {
    const d = dir[k]; if (k > 0) { const b = dir[k - 1], axis = X(b, d), s = Math.hypot(...axis), c = dot(b, d); if (s > 1e-6) { const u = axis.map(v => v / s), w = X(u, side), g = dot(u, side) * (1 - c); side = unit(side.map((v, z) => v * c + w[z] * s + u[z] * g)) } } const up = X(side, d), first = to.vertices; let around = 0;
    const spot = (end, x, y) => { const q = path[k + end]; let o = side.map((v, z) => v * x + up[z] * y); if (closed || (k + end > 0 && k + end < segs)) { const a = dir[(k + end + segs - 1) % segs], b = dir[(k + end) % segs], plane = unit([a[0] + b[0], a[1] + b[1], a[2] + b[2]]), f = dot(o, plane) / dot(d, plane); o = o.map((v, z) => v - d[z] * f) } return q.map((v, z) => v + o[z]) };
    for (let w = 0; w < n; w++) { const i = to.vertices, a = line[w], b = line[(w + 1) % n], l = Math.hypot(b[0] - a[0], b[1] - a[1]); for (const end of [0, 1]) for (const [q, nx, ny, v] of [[a, a[4], a[5], around], [b, b[2], b[3], around + l]]) { const at = spot(end, q[0], q[1]); vertex(at[0], at[1], at[2], side[0] * nx + up[0] * ny, side[1] * nx + up[1] * ny, side[2] * nx + up[2] * ny, run + end * d[3], v) } quad(i, i + 2, i + 3, i + 1); around += l } // a joined quad may have taken corners of its own
    if (!closed) for (const end of [0, 1]) if ((k === 0 && !end) || (k === segs - 1 && end)) ends.push([end, line.map(q => spot(end, q[0], q[1])), d]); run += d[3];
  }
  const faces = ends.length ? cut(line) : []; for (const [end, list, d] of ends) { const way = end ? 1 : -1, first = to.vertices; list.forEach((q, k) => vertex(q[0], q[1], q[2], d[0] * way, d[1] * way, d[2] * way, line[k][0], line[k][1])); for (const [a, b, c] of faces) end ? tri(first + a, first + c, first + b) : tri(first + a, first + b, first + c) }
}
function tube(p, level) {
  if (p.points) return sweep(p, level);
  const path = bent(p.path, p.bend ?? 0, level), closed = ring(path), n = tubeSides(p, level), r = p.radius ?? 0.01, kind = p.section ?? 'round', segs = path.length - 1, dir = [];
  straights(path, dir);
  const section = []; // across (side, up) with normals
  if (kind === 'round') for (let k = 0; k < n; k++) { const a = k / n * 2 * Math.PI; section.push([Math.cos(a) * r, Math.sin(a) * r, Math.cos(a), Math.sin(a)]) }
  else { const w = r, t = kind === 'flat' ? (p.thick ?? r) / 2 : r; if (n === 4) for (const [i, j] of [[1, -1], [1, 1], [-1, 1], [-1, -1]]) section.push([i * w, j * t, i * 0.707, j * 0.707]); else { const e = Math.min(w, t) * 0.25; for (const [x, y, nx, ny] of [[w, -t + e, 1, 0], [w, t - e, 1, 0], [w - e, t, 0, 1], [-w + e, t, 0, 1], [-w, t - e, -1, 0], [-w, -t + e, -1, 0], [-w + e, -t, 0, -1], [w - e, -t, 0, -1]]) section.push([x, y, nx, ny]) } }
  const X = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], unit = v => { const l = Math.hypot(...v) || 1; return v.map(x => x / l) }, dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  let side = unit(X(dir[0], Math.abs(dir[0][1]) > 0.95 ? [0, 0, 1] : [0, 1, 0])), run = 0, ends = [];
  const joint = k => { const a = dir[(k + segs - 1) % segs], b = dir[k % segs]; if (!closed && (k === 0 || k === segs)) return null; return { plane: unit([a[0] + b[0], a[1] + b[1], a[2] + b[2]]), smooth: dot(a, b) > 0.8 } }, around = section.reduce((s, q, k) => s + Math.hypot(q[0] - section[(k + 1) % n][0], q[1] - section[(k + 1) % n][1]), 0);
  for (let k = 0; k < segs; k++) {
    const d = dir[k]; if (k > 0) { const b = dir[k - 1], axis = X(b, d), s = Math.hypot(...axis), c = dot(b, d); if (s > 1e-6) { const u = axis.map(v => v / s), w = X(u, side), g = dot(u, side) * (1 - c); side = unit(side.map((v, z) => v * c + w[z] * s + u[z] * g)) } } const up = X(side, d), first = to.vertices;
    for (const end of [0, 1]) { const q = path[k + end], j = joint(k + end), t = d;
      for (let w = 0; w <= n; w++) { const c = section[w % n]; let o = side.map((v, z) => v * c[0] + up[z] * c[1]), N = side.map((v, z) => v * c[2] + up[z] * c[3]); if (j) { const f = dot(o, j.plane) / dot(t, j.plane); o = o.map((v, z) => v - t[z] * f); if (j.smooth) { const g = dot(N, j.plane); N = unit(N.map((v, z) => v - j.plane[z] * g)) } } vertex(q[0] + o[0], q[1] + o[1], q[2] + o[2], N[0], N[1], N[2], run + end * d[3], w / n * around); if (w < n && !closed && ((k === 0 && !end) || (k === segs - 1 && end))) (ends[end] ??= { at: q, d, list: [] }).list.push(o) } }
    for (let w = 0; w < n; w++) { const a = first + w, b = first + n + 1 + w; quad(a, b, b + 1, a + 1) } run += d[3];
  }
  ends.forEach((c, end) => { const way = end ? 1 : -1, first = to.vertices; for (const o of c.list) vertex(c.at[0] + o[0], c.at[1] + o[1], c.at[2] + o[2], c.d[0] * way, c.d[1] * way, c.d[2] * way, o[0], o[1] + o[2]); for (let w = 1; w + 1 < n; w++) end ? tri(first, first + w + 1, first + w) : tri(first, first + w, first + w + 1) });
}

// ---------------------------------------------------------------- sheet, card
function sheet(p, level) {
  const [a, b, c, d] = p.points, n = p.flat ? 1 : [6, 2, 1][level], sag = level < 2 ? p.sag ?? 0 : 0, thick = p.thick ?? p.size[0], grid = [], lu = Math.hypot(...b.map((v, k) => v - a[k])), lv = Math.hypot(...d.map((v, k) => v - a[k]));
  const X = (v, w) => [v[1] * w[2] - v[2] * w[1], v[2] * w[0] - v[0] * w[2], v[0] * w[1] - v[1] * w[0]], whole = X(d.map((v, k) => v - b[k]), c.map((v, k) => v - a[k])); // the sheet as a whole: what a corner looks to where two corners are one
  const at = (s, t) => { const q = [0, 1, 2].map(k => (a[k] * (1 - s) + b[k] * s) * (1 - t) + (d[k] * (1 - s) + c[k] * s) * t); q[1] -= sag * 16 * s * (1 - s) * t * (1 - t); return q };
  for (let j = 0; j <= n; j++) for (let i = 0; i <= n; i++) { const s = i / n, t = j / n, e = 1e-3, q = at(s, t), u = at(s + e, t).map((v, k) => v - q[k]), w = at(s, t + e).map((v, k) => v - q[k]), S = X(w, u), N = Math.hypot(...S) > 1e-14 ? S : whole, l = Math.hypot(...N) || 1; grid.push([q, N.map(v => v / l), s * lu, t * lv]) }
  for (const way of level === 2 ? [1] : [1, -1]) { const first = to.vertices; for (const [q, N, u, v] of grid) vertex(...q.map((x, k) => x + N[k] * way * thick / 2), N[0] * way, N[1] * way, N[2] * way, u, v); for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const k = first + j * (n + 1) + i; way > 0 ? quad(k, k + n + 1, k + n + 2, k + 1) : quad(k, k + 1, k + n + 2, k + n + 1) } }
  if (level === 0) for (const [from, step, count] of [[0, 1, n], [n, n + 1, n], [(n + 1) * (n + 1) - 1, -1, n], [n * (n + 1), -(n + 1), n]]) for (let k = 0; k < count; k++) { const g = grid[from + step * k], h = grid[from + step * (k + 1)], t = h[0].map((v, w) => v - g[0][w]), N = g[1], T = Math.hypot(...t) > 1e-9 ? t : [-N[1] || 1e-3, N[0], 0], o = [T[1] * N[2] - T[2] * N[1], T[2] * N[0] - T[0] * N[2], T[0] * N[1] - T[1] * N[0]], l = Math.hypot(...o) || 1, c = [[g, 1], [g, -1], [h, -1], [h, 1]].map(([q, w]) => vertex(...q[0].map((x, z) => x + q[1][z] * w * thick / 2), -o[0] / l, -o[1] / l, -o[2] / l, q[2] + (Math.abs(step) > 1 ? w * thick / 2 : 0), q[3] + (Math.abs(step) > 1 ? 0 : w * thick / 2))); quad(c[0], c[3], c[2], c[1]) }
}
function card(p) { const [w, h] = p.size, c = [[-1, 0], [1, 0], [1, 1], [-1, 1]].map(([x, y]) => vertex(x * w / 2, y * h, 0, 0, 0, 1, (x + 1) / 2 - ou, y - ov)); quad(...c) }

/**
 * Every triangle of `parts` at `level`, by material and by what moves together.
 * `each`: how many of each moving thing there are. `kept`: buckets of the last call, used again so that dragging makes no rubbish.
 * Gives Map "material|picture|both sides|moving|which" -> Bucket. `spans`, if given, is told which triangles are whose part (wear.js).
 */
/** A net of leaves: many faces of one cut-out picture, whose backs the recipe leaves out. Like a card it is seen from both sides, and is not worn. */
const isLeafy = p => p.shape === 'shell' && !!p.picture && !p.picture.startsWith('carved_') && !!p.hide?.includes('back');
export function mesh(parts, level = 0, each = {}, kept = new Map(), spans = null) {
  for (const b of kept.values()) b.clear(); const near = level === 0;
  for (const p of parts) {
    if (level < p.levels[0] || level > p.levels[1]) continue;
    const which = p.moves ? Math.floor(p.copy * (each[p.moves] ?? 1) / p.of) : 0, leafy = isLeafy(p), tail = `|${p.picture ?? ''}|${p.shape === 'card' || leafy || (p.shape === 'sheet' && level === 2) ? 1 : 0}|${p.moves ?? ''}|${which}`;
    const mine = spans && { part: p.part ?? 0, copy: p.copy ?? 0, card: p.shape === 'card' || p.shape === 'puff' || leafy, bough: leafy, spans: [] }, shut = () => { const q = mine.spans[mine.spans.length - 1]; if (q) q.i1 = q.b.indices; if (q && q.i1 === q.i0) mine.spans.pop() }; if (mine) spans.push(mine);
    const room = triangles(p, level), open = material => { const key = material + tail; if (mine) shut(); to = kept.get(key); if (!to) kept.set(key, to = new Bucket()); if (mine && mine.spans[mine.spans.length - 1]?.key !== key) mine.spans.push({ key, b: to, i0: to.indices, i1: to.indices }); to.roomFor(room * (p.joined ? 6 : 3) + 64, room * 3) };
    open(p.material); const lift = p.shape === 'box' || p.shape === 'puff' ? p.size[1] / 2 : p.shape === 'cyl' ? p.size[1] / 2 : 0; m = turning(p.turn);
    [ax, ay, az] = p.at; if (m && lift) { ax -= m[1] * lift; ay += lift - m[4] * lift; az -= m[7] * lift } // boxes and rounds turn about their middle
    joined = !!p.joined; along = p.grain ? 'xyz'.indexOf(p.grain) : 0; const own = !(joined || p.fit || (p.shape === 'shell' && p.points)); ou = !own ? 0 : hashed(p.part * 131 + p.copy, 1) * 3; ov = !own ? 0 : hashed(p.part * 131 + p.copy, 2) * 3;
    if (p.shape === 'box') box(p, near, open); else if (p.shape === 'cyl') cyl(p, level); else if (p.shape === 'ball') ball(p, level); else if (p.shape === 'puff') puff(p, level); else if (p.shape === 'prism') prism(p, level); else if (p.shape === 'lathe') lathe(p, level); else if (p.shape === 'tube') tube(p, level); else if (p.shape === 'skin') skin(p, level); else if (p.shape === 'shell') shell(p, level); else if (p.shape === 'sheet') sheet(p, level); else card(p); if (mine) shut();
  }
  for (const [key, b] of kept) if (!b.indices) kept.delete(key); return kept;
}
