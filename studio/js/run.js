// A run as one body: the straights, corners and ends of a wall are made one by one, cut where two of them would stand in each other, their textures led on along the whole path, openings bitten out, and put together. The finish (wear.js) then sees one wall without a seam.
import { mesh, Bucket } from './mesh.js';
const RAD = Math.PI / 180, NEAR = 2e-5;

/** Where each place lies along the path, and how the path bends at both ends of each straight. */
export function along(places) {
  let s = 0, last = null; const straights = places.filter(p => p.which === 'parts'), corners = places.filter(p => p.which === 'corner'), at = new Map();
  for (const p of straights) { p.from = s; s += p.extra.len; p.bend = [0, 0] }
  const ends = p => { const c = Math.cos(p.turn * RAD) * p.extra.len / 2, z = -Math.sin(p.turn * RAD) * p.extra.len / 2; return [[p.at[0] - c, p.at[1] - z], [p.at[0] + c, p.at[1] + z]] }, same = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]) < 0.004;
  for (const p of straights) { const [a, b] = ends(p); for (const c of corners) { if (same(c.at, a)) p.bend[0] = c.extra.turn; if (same(c.at, b)) { p.bend[1] = c.extra.turn; c.from = p.from + p.extra.len } } for (const e of places) if (e.which === 'end') { if (same(e.at, a) && e.extra.turn > 90) e.from = p.from; else if (same(e.at, b) && e.extra.turn < 90) e.from = p.from + p.extra.len } }
  return s;
}

/** One corner of a triangle: x y z, its way nx ny nz, its texture u v. */
const between = (a, b, t) => a.map((v, k) => v + (b[k] - v) * t);
/** A flat piece cut by a line in plan or in front: [what lies where f >= 0, what lies where f < 0]. */
function halves(piece, f) {
  const d = piece.map(f); if (d.every(v => v >= -NEAR)) return [piece, null]; if (d.every(v => v <= NEAR)) return [null, piece]; const yes = [], no = [];
  piece.forEach((p, k) => { const n = (k + 1) % piece.length, q = piece[n]; if (d[k] >= 0) yes.push(p); if (d[k] <= 0) no.push(p); if (d[k] * d[n] < 0) { const c = between(p, q, d[k] / (d[k] - d[n])); yes.push(c); no.push(c) } });
  return [yes.length > 2 ? yes : null, no.length > 2 ? no : null];
}

/** Makes the places of a run into `kept`, seen from the first of them. `bites`: per straight, outlines [[x, y], ...] anticlockwise and hollow nowhere. */
export function assemble(places, level, each, kept = new Map(), spans = [], bites = []) {
  for (const b of kept.values()) b.clear(); along(places); const home = places[0], h0 = -home.turn * RAD;
  for (const b of bites) { b.front = Infinity; b.back = -Infinity }
  places.forEach((place, which) => {
    const own = [], local = mesh(place.parts, level, each, new Map(), own), t = place.turn * RAD, c = Math.cos(t), s = Math.sin(t), c0 = Math.cos(h0), s0 = Math.sin(h0), dx = place.at[0] - home.at[0], dz = place.at[1] - home.at[1];
    const turn = (x, z) => { const X = x * c + z * s, Z = -x * s + z * c; return [X * c0 + Z * s0, -X * s0 + Z * c0] }, [ox, oz] = [dx * c0 + dz * s0, -dx * s0 + dz * c0];
    const straight = place.which === 'parts', L = straight ? place.extra.len / 2 : 0, from = (place.from ?? 0) + L, tilt = straight ? place.bend.map(q => Math.tan(Math.sign(q) * Math.min(Math.abs(q), 150) / 2 * RAD)) : [0, 0], a = (place.extra.turn ?? 0) * RAD, next = place.which === 'corner' ? [Math.cos(a), -Math.sin(a)] : null;
    const sides = []; if (tilt[1]) sides.push(q => L + q[2] * tilt[1] - q[0]); if (tilt[0]) sides.push(q => L + q[2] * tilt[0] + q[0]); const mine = straight ? bites.filter(b => b.straight === which) : [], walls = mine.map(b => b.outline.map(() => []));
    for (const span of own) {
      const part = place.parts.find(p => (p.part ?? 0) === span.part) ?? {}, led = part.joined || part.shape === 'shell' && part.points && !part.picture && !part.fit, /* a picture, and what is "fit", stays where the recipe lays it */ kin = { ...span, spans: [] };
      for (const { key, b, i0, i1 } of span.spans) {
        let to = kept.get(key); if (!to) kept.set(key, to = new Bucket()); const start = to.indices, known = new Map();
        const corner = k => [b.position[k * 3], b.position[k * 3 + 1], b.position[k * 3 + 2], b.normal[k * 3], b.normal[k * 3 + 1], b.normal[k * 3 + 2], b.uv[k * 2], b.uv[k * 2 + 1]];
        const put = q => { const n = to.vertices++, [x, z] = turn(q[0], q[2]), [nx, nz] = turn(q[3], q[5]); to.position[n * 3] = x + ox; to.position[n * 3 + 1] = q[1]; to.position[n * 3 + 2] = z + oz; to.normal[n * 3] = nx; to.normal[n * 3 + 1] = q[4]; to.normal[n * 3 + 2] = nz; to.uv[n * 2] = q[6]; to.uv[n * 2 + 1] = q[7]; return n };
        for (let k = i0; k < i1; k += 3) {
          const ids = [b.index[k], b.index[k + 1], b.index[k + 2]], tri = ids.map(corner); let U = 0, V = 0;
          if (led && from) { const e = tri[1].map((v, j) => v - tri[0][j]), f = tri[2].map((v, j) => v - tri[0][j]), n = [tri[0][3], tri[0][5]], way = next && Math.abs(n[0] * next[0] + n[1] * next[1]) < Math.abs(n[0]) ? next : [1, 0], nx = e[1] * f[2] - e[2] * f[1], ny = e[2] * f[0] - e[0] * f[2], nz = e[0] * f[1] - e[1] * f[0], area = nx * nx + ny * ny + nz * nz; // how the texture runs along the path
            if (area > 1e-16) { const g = j => ((e[j] * (f[1] * nz - f[2] * ny) + f[j] * (ny * e[2] - nz * e[1])) * way[0] + (e[j] * (f[0] * ny - f[1] * nx) + f[j] * (nx * e[1] - ny * e[0])) * way[1]) / area; U = Math.round(g(6)) * from; V = Math.round(g(7)) * from } }
          let left = [tri], cut = false; if (!span.card) { for (const f of sides) left = left.flatMap(p => { const [yes, no] = halves(p, f); if (no) cut = true; return yes ? [yes] : [] });
            mine.forEach((bite, w) => { left = left.flatMap(p => { let rest = p; const out = []; bite.outline.forEach((a, j) => { if (!rest) return; const z = bite.outline[(j + 1) % bite.outline.length], ex = z[0] - a[0], ey = z[1] - a[1], l = Math.hypot(ex, ey), [inside, outside] = halves(rest, q => (ex * (q[1] - a[1]) - ey * (q[0] - a[0])) / l); if (outside) out.push(outside); rest = inside }); if (!rest) return [p]; cut = true;
              bite.outline.forEach((a, j) => { const z = bite.outline[(j + 1) % bite.outline.length], ex = z[0] - a[0], ey = z[1] - a[1], l = Math.hypot(ex, ey), on = q => Math.abs(ex * (q[1] - a[1]) - ey * (q[0] - a[0])) / l < 1e-4, at = q => ((q[0] - a[0]) * ex + (q[1] - a[1]) * ey) / l / l; rest.forEach((q, k) => { const r = rest[(k + 1) % rest.length]; if (on(q) && on(r) && Math.abs(at(q) - at(r)) > 1e-5) walls[w][j].push({ t0: Math.min(at(q), at(r)), t1: Math.max(at(q), at(r)), z0: at(q) < at(r) ? q[2] : r[2], z1: at(q) < at(r) ? r[2] : q[2], key, kin }) }) }); return out }) }) }
          if (!left.length) continue; to.roomFor(left.reduce((n, p) => n + p.length, 0), left.reduce((n, p) => n + (p.length - 2) * 3, 0)); const led_ = q => { const r = q.slice(); r[6] += U; r[7] += V; return r };
          if (!cut) { for (const [j, id] of ids.entries()) { const name = `${id}|${U}|${V}`; let n = known.get(name); if (n === undefined) known.set(name, n = put(led_(tri[j]))); to.index[to.indices++] = n } continue }
          for (const p of left) { const n = p.map(q => put(led_(q))); for (let j = 1; j < n.length - 1; j++) { to.index[to.indices++] = n[0]; to.index[to.indices++] = n[j]; to.index[to.indices++] = n[j + 1] } }
        }
        if (to.indices > start) kin.spans.push({ key, b: to, i0: start, i1: to.indices });
      }
      if (kin.spans.length) spans.push(kin);
    }
    // the reveals: from the wall's outer face to its inner one, all round the bite
    mine.forEach((bite, w) => bite.outline.forEach((a, j) => {
      const z = bite.outline[(j + 1) % bite.outline.length], ex = z[0] - a[0], ey = z[1] - a[1], l = Math.hypot(ex, ey), list = walls[w][j]; if (!list.length || a[1] < 0.003 && z[1] < 0.003) return; const cuts = [...new Set(list.flatMap(q => [q.t0, q.t1]).map(t => +t.toFixed(4)))].sort((p, q) => p - q);
      for (let k = 0; k < cuts.length - 1; k++) {
        const t0 = cuts[k], t1 = cuts[k + 1], mid = (t0 + t1) / 2, there = list.filter(q => q.t0 < mid && q.t1 > mid), at = (q, t) => q.z0 + (q.z1 - q.z0) * (t - q.t0) / (q.t1 - q.t0); if (there.length < 2) continue; const front = there.reduce((p, q) => at(p, mid) > at(q, mid) ? p : q), back = there.reduce((p, q) => at(p, mid) < at(q, mid) ? p : q); if (at(front, mid) - at(back, mid) < 0.003) continue; for (const t of [t0, t1]) { bite.front = Math.min(bite.front, at(front, t)); bite.back = Math.max(bite.back, at(back, t)) } // how thick the wall is all round it
        const to = kept.get(front.key), n = to.vertices, i0 = to.indices, wide = Math.abs(ex) > Math.abs(ey); to.roomFor(4, 6);
        for (const [t, q] of [[t0, front], [t1, front], [t1, back], [t0, back]]) { const x = a[0] + ex * t, y = a[1] + ey * t, zz = at(q, t), [X, Z] = turn(x, zz), [nx, nz] = turn(-ey / l, 0), v = to.vertices++; to.position.set([X + ox, y, Z + oz], v * 3); to.normal.set([nx, ex / l, nz], v * 3); to.uv.set(wide ? [x + from, zz] : [zz, y], v * 2) }
        to.index.set([n, n + 1, n + 2, n, n + 2, n + 3], i0); to.indices += 6; let kin = front.kin.reveal; if (!kin) { spans.push(kin = front.kin.reveal = { part: front.kin.part, copy: front.kin.copy, card: false, spans: [] }) } const last = kin.spans.at(-1); if (last?.key === front.key && last.i1 === i0) last.i1 = to.indices; else kin.spans.push({ key: front.key, b: to, i0, i1: to.indices });
      }
    }));
  });
  for (const [key, b] of kept) if (!b.indices) kept.delete(key); return kept;
}
