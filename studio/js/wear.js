// The finish of a mesh: what no recipe has to say for itself. It takes the triangles of any shape and
//   1. rounds every edge that stands free, as wide as its material asks (reference: docs/BRIEF.md, 4: 1 to 5 mm in furniture, 10 to 25 mm in masonry). Where the material is old the width changes along the edge: that is a chipped edge;
//   2. cuts broad old faces smaller and lets them lie uneven, as the hand and the years left them;
//   3. writes four masks into every corner, which the shader turns into weather:  open (1 free, 0 in a corner), edge (1 on an edge), rain (1 under the sky, 0 sheltered), own (a chance number of the part).
// It never goes over the triangles the object may have: when there is little room, the greatest parts are served first. No library: the add-on and the game's core carry the same code.

export const PLAIN = { round: 0.002, chip: 0, uneven: 0, cell: 0 }; // what a material is when it says nothing
const BY_FINISH = { wood: 0.0025, metal: 0.0015, stone: 0.006, concrete: 0.012, brick: 0.006, plaster: 0.008, stucco: 0.010, ceramic: 0.003, porcelain: 0.004, laminate: 0.0015, panel: 0.002, terrazzo: 0.004, paint: 0.002, emulsion: 0.006, slate: 0.002, roofing: 0.003, tile: 0.002 };
/** How the edges and faces of a material are finished. */
export const finishOf = e => { const w = e?.wear ?? {}; return { round: w.round ?? BY_FINISH[e?.finish] ?? 0, chip: w.chip ?? 0, uneven: w.uneven ?? 0, cell: w.cell ?? (w.uneven || w.chip ? 0.6 : 0), masks: !!e?.weather } };

// ------------------------------------------------------------------ chance: one lattice for every program
const hash3 = (x, y, z) => { let h = (Math.imul(x, 374761393) + Math.imul(y, 668265263) + Math.imul(z, 1440662683)) | 0; h = Math.imul(h ^ (h >>> 13), 1274126177); h ^= h >>> 16; return (h >>> 0) / 4294967296 };
/** Smooth chance between -1 and 1 at a point of space. */
export function noise3(x, y, z) {
  const i = Math.floor(x), j = Math.floor(y), k = Math.floor(z); let a = x - i, b = y - j, c = z - k; a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b); c = c * c * (3 - 2 * c);
  const l = (p, q, t) => p + (q - p) * t, at = (di, dj, dk) => hash3(i + di, j + dj, k + dk);
  return 2 * l(l(l(at(0, 0, 0), at(1, 0, 0), a), l(at(0, 1, 0), at(1, 1, 0), a), b), l(l(at(0, 0, 1), at(1, 0, 1), a), l(at(0, 1, 1), at(1, 1, 1), a), b), c) - 1;
}

// ------------------------------------------------------------------ rays
/** All triangles of an object in a tree of boxes. */
export class Rays {
  constructor(tris) { // Float32Array, nine numbers each
    const n = tris.length / 9, order = new Uint32Array(n), mid = new Float32Array(n * 3); this.t = tris; this.n = n;
    for (let i = 0; i < n; i++) { order[i] = i; for (let k = 0; k < 3; k++) mid[i * 3 + k] = (tris[i * 9 + k] + tris[i * 9 + 3 + k] + tris[i * 9 + 6 + k]) / 3 }
    this.box = []; this.link = []; this.order = order; if (n) this.grow(mid, 0, n);
    this.box = new Float32Array(this.box); this.link = new Int32Array(this.link); this.stack = new Int32Array(128);
  }
  grow(mid, from, to) {
    const { t, order } = this, me = this.link.length / 2, b = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9], c = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9];
    for (let q = from; q < to; q++) { const i = order[q]; for (let k = 0; k < 3; k++) { for (let w = 0; w < 3; w++) { const v = t[i * 9 + w * 3 + k]; if (v < b[k]) b[k] = v; if (v > b[k + 3]) b[k + 3] = v } const v = mid[i * 3 + k]; if (v < c[k]) c[k] = v; if (v > c[k + 3]) c[k + 3] = v } }
    this.box.push(...b); this.link.push(from, to); if (to - from <= 4) return me;
    let axis = 0; for (let k = 1; k < 3; k++) if (c[k + 3] - c[k] > c[axis + 3] - c[axis]) axis = k; const cut = (c[axis] + c[axis + 3]) / 2; let i = from, j = to - 1;
    while (i <= j) { if (mid[order[i] * 3 + axis] < cut) i++; else { const s = order[i]; order[i] = order[j]; order[j] = s; j-- } } if (i === from || i === to) i = (from + to) >> 1;
    this.grow(mid, from, i); const right = this.grow(mid, i, to); this.link[me * 2] = -right - 1; this.link[me * 2 + 1] = 0; return me; // the left one follows at once
  }
  /** Is there anything on the way from o along d, nearer than `far`? */
  blocked(ox, oy, oz, dx, dy, dz, far) {
    if (!this.n) return false; const { box, link, order, t, stack } = this, ix = 1 / (dx || 1e-12), iy = 1 / (dy || 1e-12), iz = 1 / (dz || 1e-12); let top = 0; stack[top++] = 0;
    while (top) {
      const me = stack[--top], q = me * 6; let a = (box[q] - ox) * ix, b = (box[q + 3] - ox) * ix, lo = Math.min(a, b), hi = Math.max(a, b);
      a = (box[q + 1] - oy) * iy; b = (box[q + 4] - oy) * iy; lo = Math.max(lo, Math.min(a, b)); hi = Math.min(hi, Math.max(a, b)); a = (box[q + 2] - oz) * iz; b = (box[q + 5] - oz) * iz; lo = Math.max(lo, Math.min(a, b)); hi = Math.min(hi, Math.max(a, b));
      if (hi < 0 || lo > hi || lo > far) continue; const from = link[me * 2];
      if (from < 0) { stack[top++] = -from - 1; stack[top++] = me + 1; continue }
      for (let w = from; w < link[me * 2 + 1]; w++) {
        const i = order[w] * 9, ax = t[i], ay = t[i + 1], az = t[i + 2], ux = t[i + 3] - ax, uy = t[i + 4] - ay, uz = t[i + 5] - az, vx = t[i + 6] - ax, vy = t[i + 7] - ay, vz = t[i + 8] - az;
        const px = dy * vz - dz * vy, py = dz * vx - dx * vz, pz = dx * vy - dy * vx, det = ux * px + uy * py + uz * pz; if (Math.abs(det) < 1e-14) continue; const k = 1 / det, sx = ox - ax, sy = oy - ay, sz = oz - az, r = (sx * px + sy * py + sz * pz) * k; if (r < 0 || r > 1) continue;
        const cx = sy * uz - sz * uy, cy = sz * ux - sx * uz, cz = sx * uy - sy * ux, s = (dx * cx + dy * cy + dz * cz) * k; if (s < 0 || r + s > 1) continue; const at = (vx * cx + vy * cy + vz * cz) * k; if (at > 0 && at < far) return true;
      }
    }
    return false;
  }
}

// ------------------------------------------------------------------ the mesh of one part while it is worked on
// Corners carry normal and texture (5 numbers); points are shared. `P`: points, `T`: three points of each triangle, `C`: three times five numbers of each triangle.
const CELL = 1e-4; // points nearer than a third of this are one
class Points {
  constructor(P = []) { this.P = P; this.known = new Map() }
  at(x, y, z) {
    const c = [x, y, z].map(v => v / CELL), near = c.map(v => { const a = Math.floor(v - 0.34), b = Math.floor(v + 0.34); return a === b ? [a] : [a, b] });
    for (const i of near[0]) for (const j of near[1]) for (const k of near[2]) { const v = this.known.get(`${i},${j},${k}`); if (v !== undefined && Math.abs(this.P[v * 3] - x) + Math.abs(this.P[v * 3 + 1] - y) + Math.abs(this.P[v * 3 + 2] - z) < CELL * 0.6) return v }
    const v = this.P.length / 3; this.P.push(x, y, z); this.known.set(`${Math.floor(c[0])},${Math.floor(c[1])},${Math.floor(c[2])}`, v); return v;
  }
}
function gather(spans) {
  const points = new Points(), P = points.P, T = [], C = [], own = [];
  spans.forEach((s, which) => {
    const { b, i0, i1 } = s, p = b.position, n = b.normal, u = b.uv, seen = new Map();
    for (let i = i0; i < i1; i += 3) {
      const ids = [0, 1, 2].map(k => { const v = b.index[i + k]; let at = seen.get(v); if (at === undefined) seen.set(v, at = points.at(p[v * 3], p[v * 3 + 1], p[v * 3 + 2])); return at });
      if (ids[0] === ids[1] || ids[1] === ids[2] || ids[0] === ids[2]) continue; T.push(...ids); own.push(which);
      for (let k = 0; k < 3; k++) { const v = b.index[i + k]; C.push(n[v * 3], n[v * 3 + 1], n[v * 3 + 2], u[v * 2], u[v * 2 + 1]) }
    }
  });
  return { P, T, C, own };
}
/** The open edges of a mesh: those with a triangle on one side only. */
function borders(g) { const many = new Map(), { T } = g; for (let t = 0; t < T.length; t += 3) for (let k = 0; k < 3; k++) { const key = edgeKey(T[t + k], T[t + (k + 1) % 3]); many.set(key, (many.get(key) ?? 0) + 1) } return many }
/** Pieces of one wall become one body: an open edge gets the corners of its neighbours that lie on it, so that both sides share every point. */
function knit(g) {
  const { P, T, C, own } = g;
  for (let round = 0; round < 3; round++) {
    const many = borders(g), open = [], ends = new Set(); for (let t = 0; t < T.length / 3; t++) for (let k = 0; k < 3; k++) { const a = T[t * 3 + k], b = T[t * 3 + (k + 1) % 3]; open.push([t, k]); if (many.get(edgeKey(a, b)) === 1) { ends.add(a); ends.add(b) } }
    if (!ends.size) return; const list = [...ends].sort((a, b) => P[a * 3] - P[b * 3]), xs = list.map(v => P[v * 3]), first = x => { let lo = 0, hi = xs.length; while (lo < hi) { const m = (lo + hi) >> 1; if (xs[m] < x) lo = m + 1; else hi = m } return lo }; let cuts = 0; const done = new Set();
    for (const [t, k] of open) {
      if (done.has(t)) continue; const v = [0, 1, 2].map(i => T[t * 3 + (k + i) % 3]), c = [0, 1, 2].map(i => C.slice((t * 3 + (k + i) % 3) * 5, (t * 3 + (k + i) % 3) * 5 + 5)), a = v[0] * 3, b = v[1] * 3, d = [0, 1, 2].map(i => P[b + i] - P[a + i]), l2 = dot(d, d), l = Math.sqrt(l2), on = [];
      const lo = Math.min(P[a], P[b]) - 3e-4, hi = Math.max(P[a], P[b]) + 3e-4;
      for (let i = first(lo); i < list.length && xs[i] <= hi; i++) { const q = list[i]; if (q === v[0] || q === v[1]) continue; const e = [0, 1, 2].map(w => P[q * 3 + w] - P[a + w]), f = dot(e, d) / l2; if (f * l < 5e-4 || (1 - f) * l < 5e-4) continue; if (Math.hypot(e[0] - d[0] * f, e[1] - d[1] * f, e[2] - d[2] * f) < 3e-4) on.push([f, q]) }
      if (!on.length) continue; on.sort((x, y) => x[0] - y[0]); done.add(t); cuts++; const row = [[0, v[0]], ...on, [1, v[1]]], corner = f => [0, 1, 2, 3, 4].map(w => c[0][w] + (c[1][w] - c[0][w]) * f);
      for (let q = 0; q + 1 < row.length; q++) { const ids = [row[q][1], row[q + 1][1], v[2]], cs = [corner(row[q][0]), corner(row[q + 1][0]), c[2]]; if (q === 0) { for (let i = 0; i < 3; i++) { T[t * 3 + i] = ids[i]; for (let w = 0; w < 5; w++) C[(t * 3 + i) * 5 + w] = cs[i][w] } } else { T.push(...ids); for (const x of cs) C.push(...x); own.push(own[t]) } }
    }
    if (!cuts) return;
  }
}
/** Tests ask here whether a mesh that was closed stays closed. */
export const debug = { on: false, told: [], bodies: [] };
const STRIP = 1048576; // added to the number of a triangle's span where it belongs to a taken-off edge
const edgeKey = (a, b) => a < b ? a * 1048576 + b : b * 1048576 + a;
function faceNormal(g, t, out) { const { P, T } = g, a = T[t * 3] * 3, b = T[t * 3 + 1] * 3, c = T[t * 3 + 2] * 3, x = P[b] - P[a], y = P[b + 1] - P[a + 1], z = P[b + 2] - P[a + 2], u = P[c] - P[a], v = P[c + 1] - P[a + 1], w = P[c + 2] - P[a + 2]; let nx = y * w - z * v, ny = z * u - x * w, nz = x * v - y * u; const l = Math.hypot(nx, ny, nz) || 1; out[0] = nx / l; out[1] = ny / l; out[2] = nz / l; return l / 2 }

/** The edges where the light breaks: `free` ones stand out into the open. */
function creases(g, rays, grounded) {
  const { P, T, C } = g, edges = new Map(), n = T.length / 3;
  for (let t = 0; t < n; t++) for (let k = 0; k < 3; k++) { const a = T[t * 3 + k], b = T[t * 3 + (k + 1) % 3], key = edgeKey(a, b), e = edges.get(key); if (!e) edges.set(key, { a, b, t, k, u: -1, j: 0, many: 1 }); else { e.many++; e.u = t; e.j = k } }
  const A = [0, 0, 0], B = [0, 0, 0];
  for (const e of edges.values()) {
    e.sharp = false; if (e.many !== 2) { e.border = true; continue } faceNormal(g, e.t, A); faceNormal(g, e.u, B); if (A[0] * B[0] + A[1] * B[1] + A[2] * B[2] > 0.90) continue;
    // a round thing drawn with few sides is not sharp: its two faces share the way they look
    const corner = (t, v) => { for (let k = 0; k < 3; k++) if (T[t * 3 + k] === v) return (t * 3 + k) * 5; return 0 }; let alike = 0; for (const v of [e.a, e.b]) { const x = corner(e.t, v), y = corner(e.u, v); if (C[x] * C[y] + C[x + 1] * C[y + 1] + C[x + 2] * C[y + 2] > 0.94) alike++ } if (alike === 2) continue;
    e.sharp = true; const o = T[e.u * 3 + (e.j + 2) % 3] * 3, a = e.a * 3; e.convex = (P[o] - P[a]) * A[0] + (P[o + 1] - P[a + 1]) * A[1] + (P[o + 2] - P[a + 2]) * A[2] < -1e-6; if (!e.convex) continue;
    e.free = true; if (!rays) continue; const b = e.b * 3, x = (P[a] + P[b]) / 2, y = (P[a + 1] + P[b + 1]) / 2, z = (P[a + 2] + P[b + 2]) / 2;
    if (grounded && y < 0.012 && Math.min(A[1], B[1]) < -0.7) { e.free = false; continue }
    // does another part carry the face on, or lie against it? then this is a joint in a surface, not an edge
    for (const [F, G] of [[A, B], [B, A]]) { const s = 0.007, up = 0.0045; if (rays.blocked(x + G[0] * s + F[0] * up, y + G[1] * s + F[1] * up, z + G[2] * s + F[2] * up, -F[0], -F[1], -F[2], up * 2)) { e.free = false; g.carried = true; break } }
  }
  g.edges = edges; return g;
}

/** Cuts every edge that is too long in two, over and over, never leaving a gap. `most(a, b, key)`: how long it may be. */
function split(g, most, rounds, room) {
  const { P, T, C, own } = g; let slack = 1, tries = 0;
  for (let round = 0; round < rounds; round++) {
    const middle = new Map(), n = T.length / 3; let added = 0;
    for (let t = 0; t < n; t++) for (let k = 0; k < 3; k++) { const a = T[t * 3 + k], b = T[t * 3 + (k + 1) % 3], key = edgeKey(a, b); if (middle.has(key)) { if (middle.get(key) !== -1) added++; continue } const l = Math.hypot(P[a * 3] - P[b * 3], P[a * 3 + 1] - P[b * 3 + 1], P[a * 3 + 2] - P[b * 3 + 2]); if (l > most(a, b, key) * slack) { middle.set(key, -2); added++ } else middle.set(key, -1) }
    if (!added) return; if (n + added > room) { if (tries++ > 7) return; slack *= 1.3; round--; continue } // what fits: the longest ones alone
    const inStrip = g.broken ? new Set() : null; if (inStrip) for (let t = 0; t < n; t++) if (own[t] >= STRIP) for (let k = 0; k < 3; k++) inStrip.add(edgeKey(T[t * 3 + k], T[t * 3 + (k + 1) % 3]));
    for (const [key, v] of middle) if (v === -2) { const a = Math.floor(key / 1048576), b = key % 1048576, at = P.length / 3; P.push((P[a * 3] + P[b * 3]) / 2, (P[a * 3 + 1] + P[b * 3 + 1]) / 2, (P[a * 3 + 2] + P[b * 3 + 2]) / 2); middle.set(key, at); g.halved?.(a, b, at); if (inStrip?.has(key)) { g.onEdge.set(at, 1); g.broken.set(at, ((g.broken.get(a) ?? 0) + (g.broken.get(b) ?? 0)) / 2) } }
    for (let t = 0; t < n; t++) {
      const v = [T[t * 3], T[t * 3 + 1], T[t * 3 + 2]], m = [0, 1, 2].map(k => { const x = middle.get(edgeKey(v[k], v[(k + 1) % 3])); return x >= 0 ? x : -1 }), many = (m[0] >= 0) + (m[1] >= 0) + (m[2] >= 0); if (!many) continue;
      const c = [0, 1, 2].map(k => C.slice((t * 3 + k) * 5, (t * 3 + k) * 5 + 5)), half = k => { const a = c[k], b = c[(k + 1) % 3], x = a[0] + b[0], y = a[1] + b[1], z = a[2] + b[2], l = Math.hypot(x, y, z) || 1; return [x / l, y / l, z / l, (a[3] + b[3]) / 2, (a[4] + b[4]) / 2] };
      const put = (at, ids, cs) => { if (at < 0) { T.push(...ids); for (const q of cs) C.push(...q); own.push(own[t]) } else { for (let k = 0; k < 3; k++) { T[at * 3 + k] = ids[k]; for (let w = 0; w < 5; w++) C[(at * 3 + k) * 5 + w] = cs[k][w] } } };
      if (many === 3) { const h = [half(0), half(1), half(2)]; put(t, [m[0], m[1], m[2]], h); put(-1, [v[0], m[0], m[2]], [c[0], h[0], h[2]]); put(-1, [m[0], v[1], m[1]], [h[0], c[1], h[1]]); put(-1, [m[2], m[1], v[2]], [h[2], h[1], c[2]]) }
      else if (many === 1) { const k = m.findIndex(x => x >= 0), i = (k + 1) % 3, j = (k + 2) % 3, h = half(k); put(t, [v[k], m[k], v[j]], [c[k], h, c[j]]); put(-1, [m[k], v[i], v[j]], [h, c[i], c[j]]) }
      else { const k = m.findIndex(x => x < 0), i = (k + 1) % 3, j = (k + 2) % 3, h1 = half(i), h2 = half(j); put(t, [m[i], v[j], m[j]], [h1, c[j], h2]); // v[k] v[i] is the whole edge
        const d1 = dist(P, v[k], m[i]), d2 = dist(P, v[i], m[j]); if (d1 < d2) { put(-1, [v[k], v[i], m[i]], [c[k], c[i], h1]); put(-1, [v[k], m[i], m[j]], [c[k], h1, h2]) } else { put(-1, [v[k], v[i], m[j]], [c[k], c[i], h2]); put(-1, [v[i], m[i], m[j]], [c[i], h1, h2]) } }
    }
  }
}
/** Needles make light and dirt run in streaks: inside a plane face the longer diagonal gives way to the shorter one (Delaunay), as long as that mends anything. */
function relax(g, passes = 4) {
  const { P, T, C, own } = g, n = T.length / 3, A = [0, 0, 0], B = [0, 0, 0];
  const near = (x, y) => { let d = 0; for (let k = 0; k < 5; k++) d += Math.abs(C[x + k] - C[y + k]); return d < 2e-3 };
  for (let pass = 0; pass < passes; pass++) {
    const edges = new Map(); for (let t = 0; t < n; t++) for (let k = 0; k < 3; k++) { const key = edgeKey(T[t * 3 + k], T[t * 3 + (k + 1) % 3]), e = edges.get(key); if (!e) edges.set(key, [t, k, -1, 0, 1]); else { e[2] = t; e[3] = k; e[4]++ } }
    const done = new Uint8Array(n); let turned = 0;
    for (const [t, k, u, j, many] of edges.values()) {
      if (many !== 2 || done[t] || done[u] || own[t] !== own[u]) continue; const a = T[t * 3 + k], b = T[t * 3 + (k + 1) % 3], c = T[t * 3 + (k + 2) % 3], d = T[u * 3 + (j + 2) % 3]; if (c === d || T[u * 3 + j] !== b) continue;
      const v = (p, q) => [P[q * 3] - P[p * 3], P[q * 3 + 1] - P[p * 3 + 1], P[q * 3 + 2] - P[p * 3 + 2]], turn = (p, q, r) => { const x = v(p, q), y = v(p, r); return Math.acos(Math.max(-1, Math.min(1, dot(x, y) / (Math.hypot(...x) * Math.hypot(...y) || 1)))) }; if (turn(c, a, b) + turn(d, a, b) < Math.PI + 1e-3) continue;
      faceNormal(g, t, A); faceNormal(g, u, B); if (A[0] * B[0] + A[1] * B[1] + A[2] * B[2] < 0.9995) continue; const at = (q, w) => (q * 3 + w % 3) * 5; if (!near(at(t, k), at(u, j + 1)) || !near(at(t, k + 1), at(u, j))) continue;
      const fits = (p, q, r) => { const x = v(p, q), y = v(p, r); return (x[1] * y[2] - x[2] * y[1]) * A[0] + (x[2] * y[0] - x[0] * y[2]) * A[1] + (x[0] * y[1] - x[1] * y[0]) * A[2] > 1e-9 }; if (!fits(a, d, c) || !fits(d, b, c)) continue; // the quad must bulge at both ends
      if (edges.has(edgeKey(c, d))) continue; const ca = C.slice(at(t, k), at(t, k) + 5), cb = C.slice(at(t, k + 1), at(t, k + 1) + 5), cc = C.slice(at(t, k + 2), at(t, k + 2) + 5), cd = C.slice(at(u, j + 2), at(u, j + 2) + 5), put = (q, ids, cs) => { for (let i = 0; i < 3; i++) { T[q * 3 + i] = ids[i]; for (let w = 0; w < 5; w++) C[(q * 3 + i) * 5 + w] = cs[i][w] } };
      put(t, [a, d, c], [ca, cd, cc]); put(u, [d, b, c], [cd, cb, cc]); done[t] = done[u] = 1; turned++;
    }
    if (!turned) return;
  }
}
const dist = (P, a, b) => Math.hypot(P[a * 3] - P[b * 3], P[a * 3 + 1] - P[b * 3 + 1], P[a * 3 + 2] - P[b * 3 + 2]);

/** Takes every free edge off. `width(point)`: how much, at a point. The new faces look the way of both their neighbours: light runs round them. */
function round_(g, width, folded) {
  const { P, T, C, own, edges } = g, n = T.length / 3, at = new Map(), N = new Float32Array(n * 3), out = [0, 0, 0];
  for (let t = 0; t < n; t++) { faceNormal(g, t, out); N.set(out, t * 3) }
  const about = new Map(); for (const e of edges.values()) if (e.free) for (const v of [e.a, e.b]) about.set(v, []);
  if (!about.size) return; for (let t = 0; t < n; t++) for (let k = 0; k < 3; k++) about.get(T[t * 3 + k])?.push(t * 3 + k);
  const broken = new Map(), places = P.slice(), moved = new Int32Array(n * 3).fill(-1), sharpAt = [];
  for (const [v, corners] of about) {
    // the sectors of the faces round this point, from sharp edge to sharp edge
    const next = new Map(), prev = new Map(); for (const c of corners) { const t = (c / 3) | 0, k = c % 3; next.set(c, edges.get(edgeKey(v, T[t * 3 + (k + 2) % 3]))); prev.set(c, edges.get(edgeKey(v, T[t * 3 + (k + 1) % 3]))) } // anticlockwise: leaves by the edge to the corner before it
    const across = (e, t) => { const u = e.t === t ? e.u : e.t; if (u < 0 || e.many !== 2) return -1; for (let k = 0; k < 3; k++) if (T[u * 3 + k] === v) return u * 3 + k; return -1 };
    const left = new Set(corners), x = P[v * 3], y = P[v * 3 + 1], z = P[v * 3 + 2]; let least = Infinity; for (const c of corners) for (const e of [next.get(c), prev.get(c)]) if (e.sharp || e.border) least = Math.min(least, dist(P, e.a, e.b));
    let w = Math.min(width(x, y, z), g.least ? g.least * 0.42 : Infinity); const ring = []; broken.set(v, g.wide ? Math.min(1, Math.max(0, w / g.wide - 1.5)) : 0);
    while (left.size) {
      let start = left.values().next().value, guard = 0; const first = start; for (;;) { const e = prev.get(start); if (e.sharp || e.many !== 2) break; const c = across(e, (start / 3) | 0); if (c < 0 || c === first || guard++ > 64) break; start = c }
      const sector = []; let c = start; for (;;) { sector.push(c); left.delete(c); const e = next.get(c); if (e.sharp || e.many !== 2) break; const d = across(e, (c / 3) | 0); if (d < 0 || d === start || sector.includes(d)) break; c = d }
      left.delete(first); ring.push({ sector, from: prev.get(start), to: next.get(sector[sector.length - 1]), fromTri: (start / 3) | 0, toTri: (sector[sector.length - 1] / 3) | 0 });
    }
    let steep = 1; for (const q of ring) if (q.from.free) { const a = q.from.t * 3, b = q.from.u * 3, c = N[a] * N[b] + N[a + 1] * N[b + 1] + N[a + 2] * N[b + 2]; steep = Math.min(steep, Math.sqrt(Math.max(0.02, (1 - c) / 2)) / 0.707) } if (g.wide && w > g.wide * 1.6) w = Math.min(w / Math.max(0.36, steep), Math.max(w, least * 0.6));
    const inward = (e, t) => { const o = e.a === v ? e.b : e.a, dx = P[o * 3] - x, dy = P[o * 3 + 1] - y, dz = P[o * 3 + 2] - z, l = Math.hypot(dx, dy, dz) || 1, nx = N[t * 3], ny = N[t * 3 + 1], nz = N[t * 3 + 2]; const d = [dx / l, dy / l, dz / l], m = [ny * d[2] - nz * d[1], nz * d[0] - nx * d[2], nx * d[1] - ny * d[0]], q = T[t * 3] + T[t * 3 + 1] + T[t * 3 + 2] - v - o, s = Math.sign(m[0] * (P[q * 3] - x) + m[1] * (P[q * 3 + 1] - y) + m[2] * (P[q * 3 + 2] - z)) || 1; return { d, m: m.map(k => k * s), l, free: !!e.free, still: !e.sharp && e.many === 2 } };
    for (const s of ring) {
      const a = inward(s.from, s.fromTri), b = inward(s.to, s.toTri); let d = [0, 0, 0];
      if (s.from === s.to || (a.still && b.still)) d = [0, 0, 0];
      else if (a.free && b.free) { const k = a.m[0] * b.m[0] + a.m[1] * b.m[1] + a.m[2] * b.m[2], q = w / Math.max(0.35, 1 + k); d = [0, 1, 2].map(i => (a.m[i] + b.m[i]) * q); if (k > 0.985) d = [0, 1, 2].map(i => (a.m[i] + b.m[i]) * w / 2) }
      else if (a.free || b.free) { const f = a.free ? a : b, o = a.free ? b : a; if (o.still) d = f.m.map(k => k * w); else { const k = Math.min(w * 1.0, o.l * 0.45); d = o.d.map(q => q * k) } }
      if (Math.hypot(...d) < 1e-6) { s.at = v; s.d = null } else { s.at = places.length / 3; places.push(x + d[0], y + d[1], z + d[2]); s.d = d }
      for (const c of s.sector) { moved[c] = s.at; at.set(c, s) }
    }
    sharpAt.push([v, ring]);
  }
  // texture follows the corner where it went
  const T0 = T.slice(), C0 = C.slice();
  for (let t = 0; t < n; t++) { let any = false; for (let k = 0; k < 3; k++) if (moved[t * 3 + k] >= 0 && moved[t * 3 + k] !== T0[t * 3 + k]) any = true; if (!any) continue;
    const a = T0[t * 3] * 3, b = T0[t * 3 + 1] * 3, c = T0[t * 3 + 2] * 3, e1 = [0, 1, 2].map(i => P[b + i] - P[a + i]), e2 = [0, 1, 2].map(i => P[c + i] - P[a + i]), aa = dot(e1, e1), ab = dot(e1, e2), bb = dot(e2, e2), det = aa * bb - ab * ab || 1, uv = k => [C0[(t * 3 + k) * 5 + 3], C0[(t * 3 + k) * 5 + 4]], u0 = uv(0), u1 = uv(1), u2 = uv(2);
    for (let k = 0; k < 3; k++) { const s = at.get(t * 3 + k); if (!s?.d) continue; const p = dot(s.d, e1), q = dot(s.d, e2), r = (p * bb - q * ab) / det, w = (q * aa - p * ab) / det; T[t * 3 + k] = s.at; C[(t * 3 + k) * 5 + 3] += r * (u1[0] - u0[0]) + w * (u2[0] - u0[0]); C[(t * 3 + k) * 5 + 4] += r * (u1[1] - u0[1]) + w * (u2[1] - u0[1]) } }
  g.P = places; const cornerAt = (t, v) => { for (let k = 0; k < 3; k++) if (T0[t * 3 + k] === v) return t * 3 + k; return -1 }, edge = g.onEdge ??= new Map();
  g.broken ??= new Map(); for (const [v, ring] of sharpAt) for (const q of ring) g.broken.set(q.at, broken.get(v) ?? 0);
  // the strip along each edge; where it is broken a row of points in its middle lies deeper
  for (const e of edges.values()) if (e.free) {
    const a1 = cornerAt(e.t, e.a), a2 = cornerAt(e.t, e.b), b1 = cornerAt(e.u, e.a), b2 = cornerAt(e.u, e.b); if (Math.min(a1, a2, b1, b2) < 0) continue; const [p, q] = [T[a1], T[a2]], [r, s] = [T[b1], T[b2]], from_t = own[e.t] % STRIP <= own[e.u] % STRIP, o = from_t ? own[e.t] : own[e.u]; for (const v of [p, q, r, s]) edge.set(v, 1);
    const carry = (near, far, v) => { const c = C.slice(far * 5, far * 5 + 5), A = T[near], B = T[far], wide_ = dist(places, A, B), gone = Math.hypot(places[A * 3] - P[v * 3], places[A * 3 + 1] - P[v * 3 + 1], places[A * 3 + 2] - P[v * 3 + 2]) || 1; c[3] = C[near * 5 + 3] + (C0[near * 5 + 3] - C[near * 5 + 3]) * wide_ / gone; c[4] = C[near * 5 + 4] + (C0[near * 5 + 4] - C[near * 5 + 4]) * wide_ / gone; return c }; const plainly = i => C.slice(i * 5, i * 5 + 5), c1 = from_t ? plainly(a1) : carry(b1, a1, e.a), c2 = from_t ? plainly(a2) : carry(b2, a2, e.b), d1 = from_t ? carry(a1, b1, e.a) : plainly(b1), d2 = from_t ? carry(a2, b2, e.b) : plainly(b2);
    const tri = (ids, cs) => { if (ids[0] === ids[1] || ids[1] === ids[2] || ids[0] === ids[2]) return; T.push(...ids); for (const c of cs) C.push(...c); own.push(o % STRIP + STRIP) };
    if (folded) { // from t to u: t's edge runs a -> b
      const mid = (v, x, y) => { const key = `m${v}`; let k = g.mids?.get(key); if (k !== undefined) return k; const X = P[v * 3], Y = P[v * 3 + 1], Z = P[v * 3 + 2], mx = (places[x * 3] + places[y * 3]) / 2, my = (places[x * 3 + 1] + places[y * 3 + 1]) / 2, mz = (places[x * 3 + 2] + places[y * 3 + 2]) / 2, f = folded(X, Y, Z); k = places.length / 3; places.push(mx + (X - mx) * f, my + (Y - my) * f, mz + (Z - mz) * f); (g.mids ??= new Map()).set(key, k); (g.stood ??= new Map()).set(k, [X, Y, Z]); g.broken.set(k, broken.get(v) ?? 0); edge.set(k, 1); return k };
      const plain = v => g.corner.get(v) > 2, m1 = plain(e.a) ? -1 : mid(e.a, p, r), m2 = plain(e.b) ? -1 : mid(e.b, q, s), blend = (i, j) => { const x = i[0] + j[0], y = i[1] + j[1], z = i[2] + j[2], l = Math.hypot(x, y, z) || 1; return [x / l, y / l, z / l, (i[3] + j[3]) / 2, (i[4] + j[4]) / 2] };
      const [A1, A2, B1, B2] = [c1, c2, d1, d2], M1 = blend(c1, d1), M2 = blend(c2, d2);
      if (m1 >= 0 && m2 >= 0) { tri([q, p, m1], [A2, A1, M1]); tri([q, m1, m2], [A2, M1, M2]); tri([m2, m1, r], [M2, M1, B1]); tri([m2, r, s], [M2, B1, B2]) }
      else if (m1 >= 0) { tri([q, p, m1], [A2, A1, M1]); tri([q, m1, s], [A2, M1, B2]); tri([m1, r, s], [M1, B1, B2]) }
      else if (m2 >= 0) { tri([q, p, m2], [A2, A1, M2]); tri([p, r, m2], [A1, B1, M2]); tri([m2, r, s], [M2, B1, B2]) }
      else { tri([q, p, r], [c2, c1, d1]); tri([q, r, s], [c2, d1, d2]) }
    } else { tri([q, p, r], [c2, c1, d1]); tri([q, r, s], [c2, d1, d2]) }
  }
  // the corner that is left open where three and more meet
  for (const [v, ring] of sharpAt) { if (ring.length < 3) continue; const order = [ring[0]], rest = new Set(ring.slice(1)); while (rest.size) { const last = order[order.length - 1]; let found = null; for (const s of rest) if (s.from === last.to) { found = s; break } if (!found) break; order.push(found); rest.delete(found) } if (order.length < 3) continue; for (const s of order) edge.set(s.at, 1);
    for (let k = 1; k + 1 < order.length; k++) { const q = [order[0], order[k], order[k + 1]], ids = q.map(s => s.at), cs = q.map(s => s.sector[0]); const [i, j, l] = ids; if (i === j || j === l || i === l) continue; T.push(i, j, l); for (const c of cs) for (let w = 0; w < 5; w++) C.push(C[c * 5 + w]); own.push(own[(cs[0] / 3) | 0] % STRIP + STRIP) } }
}
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];

/** How far an old surface has gone from where it was built, at a point: the same for whatever stands there. */
function bend(a, x, y, z, to) { const low = q => noise3(x * 0.55 + q, y * 0.55 - q, z * 0.55 + 2 * q), mid = q => noise3(x * 2.3 - q, y * 2.3 + q, z * 2.3), fine = q => noise3(x * 7.1 + q, y * 7.1, z * 7.1 - q); to[0] = a * (low(11.3) + 0.6 * mid(4.7) + 0.35 * fine(9.1)); to[1] = 0.5 * a * (low(23.9) + 0.6 * mid(8.3)); to[2] = a * (low(37.1) + 0.6 * mid(15.7) + 0.35 * fine(2.9)) }

// ------------------------------------------------------------------ the whole object
const SPREAD = Array.from({ length: 16 }, (_, i) => { const r = Math.sqrt((i + 0.5) / 16), a = i * 2.399963, z = Math.sqrt(1 - r * r); return [r * Math.cos(a), r * Math.sin(a), z, 0.12 + 1.3 * ((i * 0.618034) % 1)] });
const SKY = [[0, 0], [0.45, 0.0], [-0.22, 0.39], [-0.22, -0.39], [0.25, 0.75], [-0.75, -0.1]].map(([x, z]) => { const l = Math.hypot(x, 1, z); return [x / l, 1 / l, z / l] });

/** `kept`: the buckets of mesh.js; `spans`: which triangles are whose part. Gives every bucket a `colour` of its own (four numbers a corner) and new triangles. `most`: how many the object may have. */
export function finish(kept, spans, { book, most = Infinity, seed = 1, grounded = true, scale = 1, Bucket, level = 0, masks = true } = {}) { // level 0: everything; 1: only what is seen from twelve metres: great breaks, uneven walls, masks; 2: masks
  let count = 0; for (const b of kept.values()) count += b.indices / 3; const raw = new Float32Array(count * 9); let w = 0;
  for (const [key, b] of kept) { if (/\|1\|/.test(key.replace(/^[^|]*/, ''))) continue; for (let i = 0; i < b.indices; i++) { const v = b.index[i] * 3; raw[w++] = b.position[v]; raw[w++] = b.position[v + 1]; raw[w++] = b.position[v + 2] } } // leaves let the sky through
  const rays = new Rays(raw.subarray(0, w)), jobs = [];
  for (const s of spans) { const ways = s.spans.map(q => finishOf(book(q.key.split('|')[0]))), f = ways[0]; if (!f || s.card) { jobs.push({ s, f: null, size: 0 }); continue } let lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (const q of s.spans) for (let i = q.i0; i < q.i1; i++) for (let k = 0; k < 3; k++) { const v = q.b.position[q.b.index[i] * 3 + k]; if (v < lo[k]) lo[k] = v; if (v > hi[k]) hi[k] = v } jobs.push({ s, f, size: Math.hypot(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]), lo, hi }) }
  const bodies = new Map(); for (const j of jobs) { if (!j.f || !j.f.masks || j.s.spans.length !== 1) continue; let open = false; for (const n of borders(gather(j.s.spans)).values()) if (n === 1) { open = true; break } if (!open) continue; const key = j.f.chip > 0 ? j.s.spans[0].key.replace(/^[^|]*/, '') : j.s.spans[0].key, b = bodies.get(key); if (!b) bodies.set(key, j); else { b.f = { round: Math.max(b.f.round, j.f.round), chip: Math.max(b.f.chip, j.f.chip), uneven: Math.max(b.f.uneven, j.f.uneven), cell: b.f.cell, masks: true }; // wall and roof break together, whatever each is made of
      b.s = { ...b.s, spans: [...b.s.spans, ...j.s.spans] }; b.size = Math.max(b.size, j.size); b.lo = b.lo.map((v, k) => Math.min(v, j.lo[k])); b.hi = b.hi.map((v, k) => Math.max(v, j.hi[k])); b.many = true; j.gone = true } }
  for (let k = jobs.length - 1; k >= 0; k--) if (jobs[k].gone) jobs.splice(k, 1);
  let room = most - count; const by = jobs.filter(j => j.f).sort((a, b) => b.size - a.size);
  // first the edges: the greatest parts first, as long as there is room
  for (const j of by) {
    const bare = j.s.spans.reduce((a, q) => a + (q.i1 - q.i0) / 3, 0); let g0 = gather(j.s.spans); if (j.many) { knit(g0); if (g0.T.length / 3 - bare > Math.max(0, room)) g0 = gather(j.s.spans) } const g = creases(g0, rays, grounded); if (j.many) g.carried = true; const before = g.T.length / 3; room -= before - bare; const old = j.f.chip > 0, wide = j.f.round * scale, own = j.s.own ?? 0; let free = 0, run = 0; for (const e of g.edges.values()) if (e.free) { free++; run += dist(g.P, e.a, e.b) }
    j.g = g; g.wide = wide; if (!free || wide <= 0 || level === 2 || (level === 1 && !(old && j.size > 4))) continue; if (room < free * (old ? 6 : 4)) continue; const whole = { P: g.P.slice(), T: g.T.slice(), C: g.C.slice(), own: g.own.slice() }, limit = room; let coarse = 1;
    for (let go = 0; go < 3; go++, coarse *= 2.2) {
    // thin things keep their body: never more than two fifths of the thinnest side
    let thin = Infinity; for (const e of g.edges.values()) if (e.sharp || e.border) thin = Math.min(thin, dist(g.P, e.a, e.b)); g.least = thin;
    if (old) { const inside = room * 0.3, step = coarse * Math.max(level ? 0.45 : 0.10, Math.min(0.5, j.size / 40), run * 8 / (room * 0.5)), sharp = new Set([...g.edges.values()].filter(e => e.free).map(e => edgeKey(e.a, e.b))); g.halved = (a, b, m) => { const k = edgeKey(a, b); if (sharp.has(k)) { sharp.delete(k); sharp.add(edgeKey(a, m)); sharp.add(edgeKey(m, b)) } }; split(g, (a, b, k) => sharp.has(k) ? step : Infinity, 8, before + inside); g.halved = null; creases(g, rays, grounded); g.least = thin }
    g.corner = new Map(); for (const e of g.edges.values()) if (e.sharp) for (const v of [e.a, e.b]) g.corner.set(v, (g.corner.get(v) ?? 0) + 1);
    // what breaks off a great body is greater: here a third of its edges is gone, there they stand
    const across = Math.min(...j.hi.map((v, k) => v - j.lo[k])), great = Math.min(3.2, Math.max(1, Math.min(j.size / 4.5, across / 1.5))), slight = Math.min(1, Math.max(0.25, across / 0.8)), chip = j.f.chip * scale * great * slight, /* a thin body loses little pieces */ slow = 1.1 / great, width = !old ? () => wide : (x, y, z) => { const where = noise3(x * slow * 0.6 + 8.3, y * slow * 0.6, z * slow * 0.6 + 3.9), a = noise3(x * 1.9 + 3.1, y * 1.9, z * 1.9), b = noise3(x * 5.7, y * 5.7 + 7.7, z * 5.7), c = noise3(x * 17 + 5.5, y * 17, z * 17), k = Math.max(0, where * 0.95 + a * 0.42 + b * 0.38 + c * 0.16 - 0.10); return wide * (1 + 0.35 * c) + chip * Math.min(1.15, 1.5 * k * k + 0.45 * k) };
    if (debug.on) { g.wasOpen = [...borders(g).values()].filter(n => n % 2 === 1).length }
    round_(g, width, old ? (x, y, z) => 0.42 - 0.5 * Math.max(0, noise3(x * 9 + 2.2, y * 9, z * 9)) - 0.18 * noise3(x * 23, y * 23 + 1.3, z * 23) : null); if (g.T.length / 3 - before <= limit) break; Object.assign(g, { P: whole.P.slice(), T: whole.T.slice(), C: whole.C.slice(), own: whole.own.slice(), onEdge: null, broken: null, stood: null, mids: null }); creases(g, rays, grounded); if (!old) break; } // too much: coarser, and at last as it was
    room -= g.T.length / 3 - before; if (debug.on) debug.told.push(`${j.s.part}.${j.s.copy} ${before} ${g.T.length / 3}`);
    if (debug.on) { const Q = new Points(), P = g.P, same = P.map ? Array.from({ length: P.length / 3 }, (_, v) => Q.at(P[v * 3], P[v * 3 + 1], P[v * 3 + 2])) : [], T = []; for (let t = 0; t < g.T.length; t += 3) { const [a, b, c] = [same[g.T[t]], same[g.T[t + 1]], same[g.T[t + 2]]]; if (a !== b && b !== c && a !== c) T.push(a, b, c) } const now = [...borders({ T })].filter(([, n]) => n % 2 === 1).map(([k]) => [Math.floor(k / 1048576), k % 1048576].map(v => [0, 1, 2].map(i => Q.P[v * 3 + i].toFixed(3)).join(' ')).join(' to ')); if (now.length > g.wasOpen) debug.told.push(`${j.s.spans[0].key} parts ${j.s.spans.length}: open edges ${g.wasOpen} -> ${now.length}; ${now.slice(0, 5).join(' | ')}`) }
  }
  if (debug.on) debug.told.push(`room after the edges ${room}`);
  // then broad old faces, with what room there is: so fine that it just fills it
  const broad = by.filter(j => j.g && (j.f.uneven > 0 || (masks && j.f.masks))); let area = 0; const o = [0, 0, 0]; for (const j of broad) { j.area = 0; for (let t = 0; t < j.g.T.length / 3; t++) j.area += faceNormal(j.g, t, o); area += j.area }
  if (area > 0 && room > 60 && level < 2) { const cell = Math.max(level ? 0.5 : 0.09, Math.sqrt(4.6 * area / room)); for (const j of broad) { const now = j.g.T.length / 3, c = Math.min(Math.max(cell, Math.min(level ? 0.9 : 0.35, j.size / 24)), 1.4), /* no finer than the eye asks of so great a body: the game shows thousands at once */ n = Math.min(6, Math.ceil(Math.log2(Math.max(1, j.size / c))) + 1), share = Math.max(0, room) * Math.max(j.area / area, 0.02) * 1.25; relax(j.g, 5); split(j.g, () => c, n, now + Math.min(share, room)); relax(j.g, 3); room -= j.g.T.length / 3 - now } }
  const crown = crownOf(jobs, book), lead = by.find(j => j.g && j.f.uneven > 0 && (j.many || j.size > 2)), made = new Map();
  for (const j of jobs) {
    if (!j.g) { copy(made, j.s, Bucket, book(j.s.spans[0]?.key.split('|')[0])?.soft, crown); continue } const { P, T, C, own } = j.g, f = j.f, n = T.length / 3, many = P.length / 3, edge = j.g.onEdge, mine = j.g.carried ? 0.5 : hash3(j.s.part * 7 + 1, j.s.copy + 3, seed);
    const shift = (x, y, z, to) => bend(f.uneven * scale, x, y, z, to), still = f.uneven > 0 && level < 2 ? P.slice() : P;
    if (f.uneven > 0 && level < 2) { const to = [0, 0, 0]; for (let i = 0; i < many; i++) { if (grounded && P[i * 3 + 1] < 0.004) continue; shift(P[i * 3], P[i * 3 + 1], P[i * 3 + 2], to); P[i * 3] += to[0]; P[i * 3 + 1] += to[1]; P[i * 3 + 2] += to[2] } }
    if (!f.uneven && lead && j.size < 4 && level < 2) { const c = [0, 0, 0], to = [0, 0, 0]; for (let i = 0; i < many; i++) for (let k = 0; k < 3; k++) c[k] += P[i * 3 + k] / many; bend(lead.f.uneven * scale, ...c, to); for (let i = 0; i < many; i++) for (let k = 0; k < 3; k++) P[i * 3 + k] += to[k] }
    // where the surface was moved, the way it looks leans with it: a sum over the place alone, so that the next piece of the same wall leans alike
    if (f.uneven > 0 && level < 2) { const h = 0.03, at = [0, 0, 0], done = new Map(); for (let c = 0; c < n * 3; c++) { const v = T[c], nx = C[c * 5], ny = C[c * 5 + 1], nz = C[c * 5 + 2], key = `${v},${nx.toFixed(2)},${ny.toFixed(2)},${nz.toFixed(2)}`; let q = done.get(key); if (!q) { const x = still[v * 3], y = still[v * 3 + 1], z = still[v * 3 + 2], lies = (X, Y, Z) => { shift(X, Y, Z, at); return at[0] * nx + at[1] * ny + at[2] * nz }, gx = (lies(x + h, y, z) - lies(x - h, y, z)) / (2 * h), gy = (lies(x, y + h, z) - lies(x, y - h, z)) / (2 * h), gz = (lies(x, y, z + h) - lies(x, y, z - h)) / (2 * h), k = gx * nx + gy * ny + gz * nz, a = nx - gx + k * nx, b = ny - gy + k * ny, d = nz - gz + k * nz, l = Math.hypot(a, b, d) || 1; done.set(key, q = [a / l, b / l, d / l]) } C[c * 5] = q[0]; C[c * 5 + 1] = q[1]; C[c * 5 + 2] = q[2] } }
    // a break is as it lies: its faces look their own way, a rounded edge looks the way of both its neighbours
    if (f.chip > 0 && j.g.broken) { const sum = new Map(), fn = [0, 0, 0]; for (let t = 0; t < n; t++) { if (own[t] < STRIP) continue; const area_ = faceNormal(j.g, t, fn); for (let k = 0; k < 3; k++) { const q = sum.get(T[t * 3 + k]) ?? [0, 0, 0]; for (let i = 0; i < 3; i++) q[i] += fn[i] * area_; sum.set(T[t * 3 + k], q) } } for (let c = 0; c < n * 3; c++) { if (own[(c / 3) | 0] < STRIP) continue; const b = j.g.broken.get(T[c]) ?? 0; if (b <= 0) continue; const s = sum.get(T[c]), l = Math.hypot(...s) || 1, x = C[c * 5] * (1 - b) + s[0] / l * b, y = C[c * 5 + 1] * (1 - b) + s[1] / l * b, z = C[c * 5 + 2] * (1 - b) + s[2] / l * b, m = Math.hypot(x, y, z) || 1; C[c * 5] = x / m; C[c * 5 + 1] = y / m; C[c * 5 + 2] = z / m } }
    if (debug.on && j.many) debug.bodies.push(j.g);
    const shade = new Map(), look = (v, c) => { // how open a point is, and how much sky stands over it
      const nx = C[c], ny = C[c + 1], nz = C[c + 2], key = `${v},${Math.round(nx * 2)},${Math.round(ny * 2)},${Math.round(nz * 2)}`; let s = shade.get(key); if (s) return s; if (!masks || !f.masks) { shade.set(key, s = [1, 1]); return s }
      const was = j.g.stood?.get(v), x = (was ? was[0] : still[v * 3]) + nx * 0.02, y = (was ? was[1] : still[v * 3 + 1]) + ny * 0.02, z = (was ? was[2] : still[v * 3 + 2]) + nz * 0.02, tx = Math.abs(ny) < 0.9 ? [-nz, 0, nx] : [0, nz, -ny], l = Math.hypot(...tx) || 1, a = tx.map(q => q / l), b = [ny * a[2] - nz * a[1], nz * a[0] - nx * a[2], nx * a[1] - ny * a[0]]; let open = 0;
      for (const [r, q, h, far] of SPREAD) { const dx = a[0] * r + b[0] * q + nx * h, dy = a[1] * r + b[1] * q + ny * h, dz = a[2] * r + b[2] * q + nz * h; if ((grounded && dy < 0 && y + dy * far < 0) || rays.blocked(x, y, z, dx, dy, dz, far)) continue; open++ }
      let sky = 0; for (const [dx, dy, dz] of SKY) if (!rays.blocked(x + nx * 0.03, y + ny * 0.03 + 0.01, z + nz * 0.03, dx + nx * 0.25, dy, dz + nz * 0.25, 7)) sky++; s = [open / SPREAD.length, sky / SKY.length]; shade.set(key, s); return s };
    const corners = new Map();
    for (let t = 0; t < n; t++) { const s = j.s.spans[own[t] % STRIP]; let b = made.get(s.key); if (!b) { made.set(s.key, b = new Bucket()); b.colour = new Uint8Array(4 * b.position.length / 3) } b.roomFor(3, 3); if (b.colour.length < b.position.length / 3 * 4) { const c = new Uint8Array(b.position.length / 3 * 4); c.set(b.colour); b.colour = c }
      const strip = own[t] >= STRIP; for (let k = 0; k < 3; k++) { const v = T[t * 3 + k], c = (t * 3 + k) * 5, key = `${s.key}|${strip ? 1 : 0}|${v},${C[c].toFixed(3)},${C[c + 1].toFixed(3)},${C[c + 2].toFixed(3)},${C[c + 3].toFixed(4)},${C[c + 4].toFixed(4)}`; let at = corners.get(key);
        if (at === undefined) { at = b.vertices++; corners.set(key, at); for (let i = 0; i < 3; i++) { b.position[at * 3 + i] = P[v * 3 + i]; b.normal[at * 3 + i] = C[c + i] } b.uv[at * 2] = C[c + 3]; b.uv[at * 2 + 1] = C[c + 4]; const [open, sky] = look(v, c); b.colour[at * 4] = open * 255; b.colour[at * 4 + 1] = strip && edge?.get(v) ? 255 * (0.35 + 0.65 * (j.g.broken?.get(v) ?? 0)) : 0; b.colour[at * 4 + 2] = sky * 255; b.colour[at * 4 + 3] = mine * 255 }
        b.index[b.indices++] = at } }
  }
  return made;
}
/** All leaves of an object together: the middle and the half sizes of the room they fill. */
function crownOf(jobs, book) {
  const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (const j of jobs) if (!j.g) for (const q of j.s.spans) if (book(q.key.split('|')[0])?.soft === 'crown') for (let i = q.i0; i < q.i1; i++) for (let k = 0; k < 3; k++) { const v = q.b.position[q.b.index[i] * 3 + k]; if (v < lo[k]) lo[k] = v; if (v > hi[k]) hi[k] = v }
  return hi[0] < lo[0] ? null : { c: lo.map((v, k) => (v + hi[k]) / 2), h: lo.map((v, k) => Math.max(0.02, (hi[k] - v) / 2)) };
}
/** How a leaf of a crown is lit: as the body all of them make together, darker within. A bough has a body of its own and shows its light and its dark side (`bough`); a card looks out of the crown whichever way it stands. Gives the way it looks and, last, how far out it lies. */
function asCrown(crown, p, n, v, to, bough) {
  const q = [0, 1, 2].map(k => (p[v + k] - crown.c[k]) / crown.h[k]), out = q.map(a => a * a * a), side = n[v] * out[0] + n[v + 1] * out[1] + n[v + 2] * out[2] < 0 && !bough ? -0.3 : bough ? 0.9 : 0.3, x = out[0] + n[v] * side, y = out[1] + 0.3 + n[v + 1] * side, z = out[2] + n[v + 2] * side, l = Math.hypot(x, y, z) || 1, far = Math.max(Math.abs(q[0]), q[1] > 0 ? q[1] : -0.35 * q[1], Math.abs(q[2])), t = Math.min(1, Math.max(0, (far - 0.3) / 0.65));
  to[0] = x / l; to[1] = y / l; to[2] = z / l; to[3] = t * t * (3 - 2 * t) * (0.8 + 0.1 * (q[1] + 1));
}
function copy(made, s, Bucket, soft = false, crown = null) { // leaves, cloth and pictures as they are; `soft`: a tuft is lit as the ground it stands on, a crown as one body, or every card of it would show its own side of the sun
  for (const q of s.spans) { let b = made.get(q.key); if (!b) { made.set(q.key, b = new Bucket()); b.colour = new Uint8Array(4 * b.position.length / 3) } const own = new Map();
    for (let i = q.i0; i < q.i1; i++) { const v = q.b.index[i]; let at = own.get(v); b.roomFor(1, 1); if (b.colour.length < b.position.length / 3 * 4) { const c = new Uint8Array(b.position.length / 3 * 4); c.set(b.colour); b.colour = c } if (at === undefined) { at = b.vertices++; own.set(v, at); b.position.set(q.b.position.subarray(v * 3, v * 3 + 3), at * 3); let far = 1; if (soft === 'crown' && crown) { const to = [0, 1, 0, 1]; asCrown(crown, q.b.position, q.b.normal, v * 3, to, s.bough); b.normal.set(to.slice(0, 3), at * 3); far = to[3] } else if (soft) { const x = q.b.normal[v * 3] * 0.3, z = q.b.normal[v * 3 + 2] * 0.3, l = Math.hypot(x, 1, z); b.normal.set([x / l, 1 / l, z / l], at * 3) } else b.normal.set(q.b.normal.subarray(v * 3, v * 3 + 3), at * 3); b.uv.set(q.b.uv.subarray(v * 2, v * 2 + 2), at * 2); b.colour.set([Math.floor(255 * far + 0.5), 0, 255, 128], at * 4) } b.index[b.indices++] = at } }
}
