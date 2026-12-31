// An object of the studio: a recipe, its values and its triangles. Equal objects share one Model.
import * as THREE from 'three';
import { build, details, bounds, settle, turned } from '../../recipe.js';
import { FIRE } from './fire.js';
import { mesh, Bucket } from './mesh.js';
import { finish } from './wear.js';
import { assemble } from './run.js';

const RAD = Math.PI / 180, HEAD = 2.1, UP = new THREE.Vector3(0, 1, 0);
/** The pieces of a run along `path` ([x, z] in metres): one per straight, one per corner, one per end. Anything else is one piece. */
function pieces(recipe, values, seed, path) {
  if (recipe.place !== 'run') return [{ which: 'parts', extra: {}, at: [0, 0], turn: 0 }];
  const p = path?.length > 1 ? path : [[-1.5, 0], [1.5, 0]], closed = p.length > 3 && Math.hypot(p[0][0] - p[p.length - 1][0], p[0][1] - p[p.length - 1][1]) < 0.01, out = [], n = p.length - 1, way = k => Math.atan2(-(p[k + 1][1] - p[k][1]), p[k + 1][0] - p[k][0]) / RAD;
  for (let k = 0; k < n; k++) { const len = Math.hypot(p[k + 1][0] - p[k][0], p[k + 1][1] - p[k][1]); if (len > 0.05) out.push({ which: 'parts', extra: { len, turn: 0 }, at: [(p[k][0] + p[k + 1][0]) / 2, (p[k][1] + p[k + 1][1]) / 2], turn: way(k) }) }
  const bend = (a, b) => ((b - a + 540) % 360) - 180, corner = (k, a, b) => out.push({ which: 'corner', extra: { len: 1, turn: bend(a, b) }, at: p[k], turn: a });
  for (let k = 1; k < n; k++) corner(k, way(k - 1), way(k)); if (closed) corner(0, way(n - 1), way(0));
  else { out.push({ which: 'end', extra: { len: 1, turn: 180 }, at: p[0], turn: way(0) + 180 }, { which: 'end', extra: { len: 1, turn: 0 }, at: p[n], turn: way(n - 1) }) }
  return out;
}

/** The masks of corners that were not finished: open, no edge, under the sky. */
const bare = n => { const a = new Uint8Array(n * 4); for (let k = 0; k < n; k++) { a[k * 4] = a[k * 4 + 2] = 255; a[k * 4 + 3] = 128 } return a };
class Piece {
  constructor() { this.kept = new Map(); this.geometry = new Map() }
  fill(parts, level, each, how = null) { // `how`: the finish of wear.js: what a material is, how many triangles there may be
    const spans = how ? [] : null; mesh(parts, level, each, this.kept, spans); const done = how ? finish(this.kept, spans, { ...how, Bucket, level }) : this.kept; this.show(done);
  }
  /** A run whose straights, corners and ends are one body, with what is bitten out of it. */
  whole(places, level, each, how, bites) { const spans = []; assemble(places, level, each, this.kept, spans, bites); this.show(how ? finish(this.kept, spans, { ...how, Bucket, level }) : this.kept) }
  /** Puts triangles on: those of the mesh, or later the finished ones. */
  show(done) {
    const live = new Set(); this.triangles = 0; for (const b of done.values()) this.triangles += b.indices / 3;
    for (const [key, b] of done) {
      live.add(key); let g = this.geometry.get(key);
      if (!g || g.userData.room !== b.position) { g?.dispose(); g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(b.position, 3)); g.setAttribute('normal', new THREE.BufferAttribute(b.normal, 3)); g.setAttribute('uv', new THREE.BufferAttribute(b.uv, 2)); const masks = b.colour ?? bare(b.position.length / 3); g.setAttribute('wear', new THREE.BufferAttribute(masks, 4, true)); g.setIndex(new THREE.BufferAttribute(b.index, 1)); g.userData.room = b.position; if (b.index !== g.index.array) throw Error('room'); this.geometry.set(key, g) }
      else { if (g.index.array !== b.index) g.setIndex(new THREE.BufferAttribute(b.index, 1)); for (const [a, n] of [[g.attributes.position, b.vertices * 3], [g.attributes.normal, b.vertices * 3], [g.attributes.uv, b.vertices * 2], [g.index, b.indices]]) { a.clearUpdateRanges(); a.addUpdateRange(0, n); a.needsUpdate = true } }
      g.setDrawRange(0, b.indices); g.boundingSphere ??= new THREE.Sphere(); const s = g.boundingSphere, low = [Infinity, Infinity, Infinity], high = [-Infinity, -Infinity, -Infinity]; for (let k = 0; k < b.vertices * 3; k++) { const v = b.position[k], a = k % 3; if (v < low[a]) low[a] = v; if (v > high[a]) high[a] = v } s.center.set((low[0] + high[0]) / 2, (low[1] + high[1]) / 2, (low[2] + high[2]) / 2); s.radius = Math.hypot(high[0] - low[0], high[1] - low[1], high[2] - low[2]) / 2;
    }
    for (const [key, g] of this.geometry) if (!live.has(key)) { g.dispose(); this.geometry.delete(key) }
  }
  dispose() { for (const g of this.geometry.values()) g.dispose(); this.geometry.clear(); this.kept.clear() }
}

/** Triangles for one set of values. Kept by `Models` and shared. */
class Model {
  constructor() { this.pieces = []; this.uses = 0; this.turn = 0; this.seenBy = new Set() }
  make(recipe, values, seed, path, level, how = null, later = null, bites = []) {
    this.turn++; this.rough = [];
    const list = pieces(recipe, values, seed, path); while (this.pieces.length > list.length) this.pieces.pop().dispose(); while (this.pieces.length < list.length) this.pieces.push(new Piece());
    this.places = list; this.details = details(recipe, values, seed, list[0].extra); const all = m => Object.fromEntries(m.map(q => [q.id, q.of])); this.each = all(this.details.moving); this.triangles = 0; this.partCount = 0; const low = [Infinity, Infinity, Infinity], high = [-Infinity, -Infinity, -Infinity];
    const one = recipe.place === 'run' && !this.details.moving.length, share = one ? Math.min(4, Math.max(1, list.reduce((n, q) => n + (q.which === 'parts' ? q.extra.len : 0), 0) / 10)) : 1; // a run is one body; a long one may have more triangles
    list.forEach((place, k) => { const parts = build(recipe, values, seed, place.extra, place.which); place.parts = this.pieces[k].parts = parts; this.partCount += parts.length; place.moving = k && this.details.moving.length ? details(recipe, values, seed, place.extra).moving : this.details.moving; if (one) { if (k) this.pieces[k].show(new Map()) } else this.pieces[k].fill(parts, level, all(place.moving), how && { ...how, seed, most: k ? Math.max(0, (how.most - this.triangles) / (list.length - k)) : how.most * (list.length > 1 ? 0.7 : 1) }); // each stretch of a run has its own doors, hung where its own length puts them
      if (later && !one) this.rough.push({ parts, level, each: all(place.moving), seed, grounded: later.grounded, most: k ? later.most * 0.3 / (list.length - 1) : later.most * (list.length > 1 ? 0.7 : 1) });
      this.triangles += this.pieces[k].triangles;
      if (parts.length) { const [a, b] = bounds(parts), c = Math.cos(place.turn * RAD), s = Math.sin(place.turn * RAD); for (const x of [a[0], b[0]]) for (const z of [a[2], b[2]]) { const X = place.at[0] + x * c + z * s, Z = place.at[1] - x * s + z * c; low[0] = Math.min(low[0], X); high[0] = Math.max(high[0], X); low[2] = Math.min(low[2], Z); high[2] = Math.max(high[2], Z) } low[1] = Math.min(low[1], a[1]); high[1] = Math.max(high[1], b[1]) } });
    if (one) { const own = bites.map(b => ({ ...b })); this.pieces[0].whole(list, level, {}, how && { ...how, seed, most: how.most * share }, own); this.depths = own; this.triangles = this.pieces[0].triangles; if (later) this.rough.push({ places: list.map(({ which, extra, at, turn, parts }) => ({ which, extra, at, turn, parts })), bites, level, each: {}, seed, grounded: later.grounded, most: later.most * share }) }
    this.bounds = [low, high]; this.halves = this.flat = null;
  }
  /** Whether one part of it lies over nearly all of its ground: a paving, a bed, the rim of a pool. */
  get covers() { if (this.flat !== null) return this.flat; const [low, high] = this.room[0], area = (high[0] - low[0]) * (high[2] - low[2]); return this.flat = this.pieces[0].parts.some(p => { const [a, b] = bounds([p]); return a[1] < 0.06 && b[1] > -0.02 && (b[0] - a[0]) * (b[2] - a[2]) > area * 0.8 }) }
  /** What it takes of the ground and what it takes above one's head: under a crown, an arm or a parasol there is room for other things. */
  get room() {
    if (this.halves) return this.halves; const [low, high] = this.bounds; if (high[1] < HEAD + 0.4 || this.pieces.length !== 1) return this.halves = [this.bounds]; const under = [[Infinity, low[1], Infinity], [-Infinity, HEAD, -Infinity]], over = [[Infinity, HEAD, Infinity], [-Infinity, high[1], -Infinity]];
    for (const p of this.pieces[0].parts) { const [a, b] = bounds([p]); for (const [half, there] of [[under, a[1] < HEAD - 0.05], [over, b[1] > HEAD]]) if (there) for (const k of [0, 2]) { half[0][k] = Math.min(half[0][k], a[k]); half[1][k] = Math.max(half[1][k], b[k]) } }
    return this.halves = [under, over].filter(h => h[0][0] < h[1][0]);
  }
  dispose() { for (const p of this.pieces) p.dispose() }
}
export class Models {
  constructor() { this.made = new Map(); this.how = this.later = () => null; this.rest = () => {} }
  key(recipe, values, seed, path, level, bites) { return `${bites?.length ? JSON.stringify(bites) : ''}${recipe.id}|${recipe.version ?? 0}|${JSON.stringify(values)}|${seed}|${path ? JSON.stringify(path) : ''}|${level}` }
  take(recipe, values, seed, path, level, old, bites = []) {
    const key = this.key(recipe, values, seed, path, level, bites); let m = this.made.get(key); if (m && m === old) return m;
    if (m) { m.uses++; this.drop(old); return m }
    if (old && old.uses === 1) { m = old; this.made.delete(m.key) } else { m = new Model(); m.uses = 1; if (old) this.drop(old) }
    const later = this.later(recipe, level); try { m.make(recipe, values, seed, path, level, this.how(recipe, level), later, bites) } catch (e) { if (m === old) this.made.set(m.key, m); throw e } m.key = key; this.made.set(key, m); if (later) this.rest(m); return m;
  }
  drop(m) { if (m && --m.uses === 0) { this.made.delete(m.key); m.dispose() } }
}

/** A path as a thing that moves along it needs it: how far each corner is, how the thing is turned on each stretch (turned from one to the
 *  next as little as can be, so that a train goes over in a loop and comes home the right way up), and when it is where, if it falls. */
const ways = new WeakMap();
function way(path) {
  let w = ways.get(path); if (w) return w; const at = path.map(q => new THREE.Vector3(...q)), far = [0], turn = [], dir = []; let q = new THREE.Quaternion();
  for (let k = 1; k < at.length; k++) { const d = at[k].clone().sub(at[k - 1]), l = d.length(); far.push(far[k - 1] + l); if (l < 1e-9) { dir.push(dir.at(-1) ?? new THREE.Vector3(1, 0, 0)); turn.push(q); continue } d.divideScalar(l); if (dir.length) q = new THREE.Quaternion().setFromUnitVectors(dir.at(-1), d).multiply(q); dir.push(d); turn.push(q) }
  w = { at, far, turn, dir, whole: far.at(-1), round: at[0].distanceTo(at.at(-1)) < 1e-6 }; ways.set(path, w); return w;
}
const stretch = (w, s) => { let k = 0; while (k < w.dir.length - 1 && s > w.far[k + 1]) k++; return k };
const about = (w, s) => w.round ? ((s % w.whole) + w.whole) % w.whole : s;
/** The point of a path at a distance from its start: past an open end it stays there, before it the first straight goes on, a ring goes round. */
function along(w, s) { s = about(w, s); if (s >= w.whole) return w.at.at(-1).clone(); const k = s < 0 ? 0 : stretch(w, s); return w.at[k].clone().addScaledVector(w.dir[k], s - w.far[k]) }
/** How far a train is after a share of its round: slowly up to the highest point, `hold` seconds of rest there, then as fast as the drop makes
 *  it, and braked before it is home. With `drag` (lost for every metre, `wet` instead at or below the height `pool`) the speed is worked out from
 *  stretch to stretch, over as many crests as there are; `apart` gives each copy its own clock, from where it is drawn. */
function fallen(w, share, m) {
  const { hold = 0, brake = 7, slow = 2.2, drag, wet = drag, pool = -Infinity } = m, n = 240, find = t => { let k = 0; while (k < n - 1 && w.times[k + 1] < t) k++; return (k + (t - w.times[k]) / (w.times[k + 1] - w.times[k])) / n * w.whole };
  const when = far => { const at = far / w.whole * n, k = Math.min(n - 1, Math.floor(at)); return w.times[k] + (w.times[k + 1] - w.times[k]) * (at - k) };
  if (!w.times) {
    const top = Math.max(...w.at.map(q => q.y)), high = w.at.findIndex(q => q.y > top - 1e-6), ds = w.whole / n, y = Array.from({ length: n + 1 }, (_, k) => along(w, k * ds).y), t = [0]; if (w.round) y[n] = y[0];
    if (drag !== undefined) { let v2 = slow * slow; const v = []; for (let k = 0; k < 2 * n; k++) { const j = k % n; v2 = Math.max(slow * slow, (v2 + 19.6 * (y[j] - y[j + 1])) * Math.exp(-2 * (Math.min(y[j], y[j + 1]) <= pool ? wet : drag) * ds)); v[j] = Math.sqrt(v2) } for (let k = 0; k < n; k++) t.push(t[k] + ds / v[k]) } // twice round, so that it closes
    else for (let k = 0; k < n; k++) { const s = (k + 0.5) * ds; t.push(t[k] + ds / (s < w.far[high] ? slow : Math.min(Math.sqrt(slow * slow + 2 * 9.8 * Math.max(0, top - along(w, s).y)), Math.sqrt(slow * slow + 2 * brake * (w.whole - s))))) }
    w.times = t; w.top = { far: w.far[high], time: when(w.far[high]) };
  }
  const rest = drag === undefined ? hold : 0, whole = w.times[n] + rest, own = m.apart ? when(about(w, m.start)) : 0, t = ((own + (rest && own > w.top.time ? rest : 0)) / whole + share) % 1 * whole;
  return share >= 1 && !m.apart ? w.whole : t < w.top.time ? find(t) : t < w.top.time + rest ? w.top.far : find(t - rest);
}

/** What an opening takes out of a wall: its outline, [x, y] from the middle of its foot, anticlockwise. */
export function hole(cut, y = 0) {
  const w = cut.w / 2, rise = cut.rise ?? 0, foot = cut.foot ?? 0, bow = (a, b, high, up) => { if (high < 0.002) return []; const half = Math.abs(b - a) / 2, r = (half * half + high * high) / 2 / high, far = Math.asin(Math.min(1, half / r)), wide = high > half ? Math.PI - far : far, out = []; for (let k = 1; k < 12; k++) { const t = -wide + 2 * wide * k / 12; out.push([Math.sign(b - a) * r * Math.sin(t), up * (r * Math.cos(t) - r + high)]) } return out };
  return [[-w, y + foot], ...bow(-w, w, foot, -1).map(([x, v]) => [x, y + foot + v]), [w, y + foot], [w, y + cut.h - rise], ...bow(w, -w, rise, 1).map(([x, v]) => [x, y + cut.h - rise + v]), [-w, y + cut.h - rise]].filter(([x, v], k, all) => { const q = all[(k + 1) % all.length]; return Math.hypot(q[0] - x, q[1] - v) > 1e-5 });
}
/** What a run digs out of the ground, a ditch along its path: a rectangle for each straight, as much longer as its corners need. Together they are the ditch. */
export function ditches(view) {
  const cut = view.model.details.cut; if (!cut?.d || !view.recipe.below) return []; const all = view.model.places, at = (p, way) => { const t = p.turn * RAD, l = way * p.extra.len / 2; return [p.at[0] + Math.cos(t) * l, p.at[1] - Math.sin(t) * l] };
  return all.filter(p => p.which === 'parts').map(p => { const more = [-1, 1].map(way => { const [x, z] = at(p, way), c = all.find(q => q.which === 'corner' && Math.hypot(q.at[0] - x, q.at[1] - z) < 0.004); return c ? cut.d / 2 * Math.tan(Math.min(Math.abs(c.extra.turn), 150) / 2 * RAD) : 0 }), t = p.turn * RAD, off = (more[1] - more[0]) / 2; return { at: [p.at[0] + Math.cos(t) * off, p.at[1] - Math.sin(t) * off], turn: p.turn, w: p.extra.len + more[0] + more[1], d: cut.d } });
}
/** Openings in a wall that was drawn. `list`: { view, along: how far from the start of the path, y }. The wall gives way to them, each hears how thick the wall is there and stands in its place, turned as the wall is. */
export function pierce(host, list) {
  const straights = host.model.places.map((p, k) => ({ p, k })).filter(q => q.p.which === 'parts'); let s = 0; const lie = straights.map(({ p, k }) => { const from = s; s += p.extra.len; return { p, k, from } }), bites = [], whose = [];
  for (const o of list) { const recipe = o.view.recipe, sill = o.view.host.sill ?? o.view.values.sill ?? recipe.params.find(q => q.id === 'sill')?.default ?? 0, outline = hole(o.view.model.details.cut, (o.y ?? 0) + sill), half = o.view.model.details.cut.w / 2; o.home = lie.find(q => o.along >= q.from - 1e-6 && o.along <= q.from + q.p.extra.len + 1e-6) ?? lie.at(-1);
    for (const q of lie) { const at = o.along - q.from - q.p.extra.len / 2; if (Math.abs(q.p.turn - o.home.p.turn) > 0.01 || Math.abs(at) - half > q.p.extra.len / 2) continue; bites.push({ straight: q.k, outline: outline.map(([x, y]) => [x + at, y < 0.003 ? -0.5 : y]) }); whose.push(o) } } // down to the ground it is a bite out of the foot
  host.bites = bites; host.refresh();
  for (const o of list) { const mine = host.model.depths.filter((_, k) => whose[k] === o), front = Math.min(...mine.map(b => b.front)), back = Math.max(...mine.map(b => b.back)); if (!(front > back)) continue;
    if (o.view.recipe.params.some(p => p.from === 'host')) { o.view.host = { ...o.view.host, wall: front - back }; o.view.refresh() } const { p, from } = o.home, x = o.along - from - p.extra.len / 2, z = (front + back) / 2, t = p.turn * RAD, c = Math.cos(t), e = Math.sin(t), v = new THREE.Vector3(p.at[0] + x * c + z * e, (o.y ?? 0) + (o.view.host.sill ?? o.view.values.sill ?? 0), p.at[1] - x * e + z * c); host.group.updateMatrixWorld(); o.view.group.position.copy(v.applyMatrix4(host.group.matrixWorld)); o.view.group.rotation.y = host.group.rotation.y + t }
}

export class ObjectView {
  constructor(library) { this.library = library; this.group = new THREE.Group(); this.meshes = []; this.shares = {}; this.on = false; this.level = 0; this.path = null; this.host = {}; this.bites = []; this.time = 0 }
  setup(recipe, values, seed, path = null) { this.recipe = recipe; this.values = { ...values }; this.seed = seed; this.path = path; this.refresh(); return this }
  change(id, value) { this.values[id] = value; this.refresh() }
  /** Values as the recipe takes them: only what differs from its own, plus what the host (a wall) imposes. */
  chosen() { const out = {}; for (const p of this.recipe.params) { const v = this.host[p.id] ?? this.values[p.id]; if (v !== undefined && v !== p.default) out[p.id] = v } return out }
  names() { return settle(this.recipe, this.chosen()).names }
  refresh() {
    const start = performance.now(); this.model?.seenBy.delete(this); this.model = this.library.models.take(this.recipe, this.chosen(), this.seed, this.path, this.level, this.model, this.bites); this.model.seenBy.add(this); this.dress(); this.time = performance.now() - start; this.recipe.stamp ??= 0;
  }
  dress() {
    const book = this.library.materials, m = this.model, want = []; this.pivots = {};
    m.pieces.forEach((piece, k) => { for (const [key, geometry] of piece.geometry) want.push({ key, geometry, place: m.places[k] }) });
    while (this.meshes.length > want.length) { const x = this.meshes.pop(); x.removeFromParent() }
    want.forEach(({ key, geometry, place }, k) => {
      let x = this.meshes[k]; if (!x) { x = new THREE.Mesh(); this.meshes.push(x); this.group.add(x) } const [material, picture, double, moves, which] = key.split('|');
      x.geometry = geometry; x.material = book.three(material, { double: double === '1', lit: this.on, picture, sheltered: this.sheltered ?? this.library.sheltered(this.recipe), lot: this.seed, aloft: this.library.aloft(this.recipe) }); const glass = x.material.transparent; x.layers.set(x.material.userData.fire ? FIRE : 0); x.customDepthMaterial = double === '1' && !picture ? THIN : x.material.userData.depth; x.castShadow = !glass && !(this.on && book.get(material)?.glow); x.receiveShadow = !glass; x.renderOrder = glass ? 2 : 0; x.userData.view = this; x.userData.moves = moves; x.userData.which = +which; x.userData.place = place;
      x.position.set(place.at[0], 0, place.at[1]); x.rotation.set(0, place.turn * RAD, 0); x.matrixAutoUpdate = true;
    }); this.pose(); this.shine();
  }
  /** Where a moving thing is now: { q, p, seen }. What rides on another one (`on`) goes with it. */
  placed(m, all = this.model.details.moving) {
    const lead = m.with && !m.loop && all.find(x => x.id === m.with && !x.loop), told = lead ? this.shares[`${lead.id}:${m.index}`] ?? this.shares[lead.id] ?? 0 : this.shares[`${m.id}:${m.index}`] ?? this.shares[m.id] ?? 0, share = m.sway ? Math.sin(2 * Math.PI * told) : told, axis = new THREE.Vector3(...m.axis), q = new THREE.Quaternion(), p = new THREE.Vector3(); let seen = true;
    if (m.kind === 'track') { const w = way(m.path), gone = m.fall ? fallen(w, share, m) - (m.apart ? m.start : 0) : m.open * share, s = m.start + gone;
      if (m.level) p.copy(along(w, s)).sub(along(w, m.start)); // carried along, always upright: the steps of an escalator
      else { // both ends of a panel stay on the rail
        const half = m.span / 2, was = along(w, m.start - half), from = along(w, m.start + half).sub(was).normalize(), a = along(w, s - half), to = along(w, s + half).sub(a), size = to.length(), k0 = stretch(w, about(w, m.start)), k = stretch(w, about(w, s));
        q.copy(w.turn[k]).multiply(w.turn[k0].clone().invert()); if (size > 1e-5) q.premultiply(new THREE.Quaternion().setFromUnitVectors(from.clone().applyQuaternion(q), to.normalize())); p.copy(a).sub(was.applyQuaternion(q)); seen = size > m.span * 0.25 } }
    else if (m.kind === 'fold') { // panels that close like a concertina, hung from the first one's edge
      const t = m.open * share * RAD, odd = m.index % 2, turn = odd ? t : -t, edge = new THREE.Vector3(...m.at), first = m.at[0] - m.index * m.width; q.setFromAxisAngle(axis.normalize(), turn); p.set(first + m.index * m.width * Math.cos(t), edge.y, edge.z + (odd ? m.width * Math.sin(t) : 0)).sub(edge.applyQuaternion(q)) }
    else if (m.kind === 'slide') p.copy(axis.normalize().multiplyScalar(m.open * share));
    else { q.setFromAxisAngle(axis.normalize(), m.open * share * RAD); const at = new THREE.Vector3(...m.at); p.copy(at).sub(at.clone().applyQuaternion(q)) }
    if (m.on) { const under = all.filter(x => x.id === m.on), carrier = under[Math.floor(m.index * under.length / m.of)]; if (carrier) { const c = this.placed(carrier, all); p.applyQuaternion(c.q).add(c.p); q.premultiply(c.q); seen &&= c.seen } }
    return { q, p, seen };
  }
  /** Puts every moving mesh where its share says, within its own stretch. */
  pose() {
    for (const x of this.meshes) { const { moves, which, place } = x.userData; if (!moves) continue; const m = place.moving.find(q => q.id === moves && q.index === which); if (!m) continue; const { q, p, seen } = this.placed(m, place.moving), turn = new THREE.Quaternion().setFromAxisAngle(UP, place.turn * RAD); x.quaternion.copy(turn).multiply(q); x.position.copy(p.applyQuaternion(turn)).add(new THREE.Vector3(place.at[0], 0, place.at[1])); x.visible = seen }
    this.ride();
  }
  /** Lamps go with what they ride on. */
  ride() { this.lamps?.forEach(x => { const l = x.userData.lamp, m = l.moves && this.model.details.moving.find(q => q.id === l.moves && q.index === l.which); if (!m) { x.position.set(...l.at); x.quaternion.identity() } else { const { q, p, seen } = this.placed(m); x.quaternion.copy(q); x.position.set(...l.at).applyQuaternion(q).add(p); x.visible = seen } x.userData.at = x.position.toArray() }) }
  open(id, share) { this.shares[id] = share; this.pose() }
  light(on) { if (this.on === on) return; this.on = on; this.dress() }
  shine() {
    this.lamps ??= []; const list = this.on && this.library.dark ? this.model.details.lights : []; while (this.lamps.length > list.length) this.lamps.pop().removeFromParent();
    list.forEach((l, k) => { // a lamp that throws its light one way is a spot: straight down, unless it is turned
      const spot = (l.cone ?? 360) <= 170, half = Math.min(l.cone ?? 360, 170) * RAD / 2; let x = this.lamps[k]; if (x && x.isSpotLight !== (spot || undefined)) { x.removeFromParent(); x = null }
      if (!x) { x = spot ? new THREE.SpotLight() : new THREE.PointLight(); this.lamps[k] = x; this.group.add(x); if (spot) x.add(x.target); x.castShadow = true; x.shadow.mapSize.set(512, 512); x.shadow.camera.near = spot ? 0.06 : 0.03; x.shadow.bias = spot ? -0.0012 : -0.002; x.shadow.normalBias = 0.02; x.shadow.radius = 3; x.shadow.intensity = 0.72; x.decay = 2 }
      x.userData.lamp = l; x.distance = Math.max(14, l.at[1] * 2.6); x.shadow.camera.far = x.distance; x.color.copy(kelvin(l.kelvin)).lerp(WHITE, 0.3); x.color.g = Math.min(1, x.color.g * 1.16); // the eye makes up for part of the warmth, and the film turns the rest from orange to pink: a little green keeps it amber
      if (spot) { x.angle = half; x.penumbra = 0.6; x.target.position.set(...turned([0, -1, 0], l.turn ?? [0, 0, 0])) } x.userData.lumens = l.lumens; x.intensity = l.lumens / (spot ? 2 * Math.PI * (1 - Math.cos(half)) : 4 * Math.PI) * this.library.lumen * (l.at[1] > 4 ? 2.4 : 1) }); // out of doors at night the eye opens: a street lamp counts for more
    this.ride();
  }
  setLevel(level) { if (level === this.level) return; this.level = level; this.refresh() }
  release() { this.library.models.drop(this.model); this.model = null; this.group.removeFromParent() }
}
/** The colour of a lamp by its temperature, brightest channel 1. */
const WHITE = new THREE.Color(1, 1, 1);
export function kelvin(k) { const t = k / 100, c = x => Math.max(0, Math.min(255, x)) / 255; const r = t <= 66 ? 255 : 329.7 * Math.pow(t - 60, -0.1332), g = t <= 66 ? 99.47 * Math.log(t) - 161.12 : 288.12 * Math.pow(t - 60, -0.0755), b = t >= 66 ? 255 : t <= 19 ? 0 : 138.52 * Math.log(t - 10) - 305.04; return new THREE.Color().setRGB(c(r), c(g), c(b), THREE.SRGBColorSpace) }

/** Recipes, materials and models of the studio. */
/** A sheet seen from afar has one face, drawn from both sides: it casts its shadow from a little behind, or it would lie in its own shade. */
const THIN = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 6 });
export class Library {
  constructor(materials, index, root) { this.materials = materials; this.index = index; this.root = root; this.recipes = new Map(); this.files = new Map(); this.models = new Models(); const told = (recipe, level) => ({ book: name => materials.get(name), most: index.objects.find(o => o.id === recipe.id)?.most?.[level] ?? Infinity, grounded: ["ground", "run", "area", "floor"].includes(recipe.place) }); this.finishing = 'now'; // 'now': before the picture is taken; 'later': when the hand rests, in a worker; false: never
    this.models.how = (recipe, level) => this.finishing === 'now' ? told(recipe, level) : null; this.models.later = (recipe, level) => this.finishing === 'later' ? told(recipe, level) : null; this.models.rest = m => this.refine(m); this.asked = new Map(); this.refreshed = () => {}; this.lumen = 0.016; this.dark = true }
  /** A recipe as it is written: a file of its own, or, in the packed page, one entry (`file#id`) of its group's file. */
  async text(id) { const [file, key] = this.index.objects.find(o => o.id === id).path.split('#'); if (!this.files.has(file)) this.files.set(file, fetch(new URL(file, this.root)).then(r => { if (!r.ok) throw new Error(`${file}: ${r.status}`); return key ? r.json() : r.text() })); try { const t = await this.files.get(file); return key ? t[key] : t } catch (e) { this.files.delete(file); throw e } }
  /** Under a roof as it comes. */
  sheltered(recipe) { return !!this.index.objects.find(o => o.id === recipe.id)?.sheltered }
  /** Its foot stands off the ground. */
  aloft(recipe) { return !!this.index.objects.find(o => o.id === recipe.id)?.aloft }
  /** Finishes a model once it has rested, beside the page's own work. */
  refine(m) {
    clearTimeout(m.timer); const turn = m.turn; m.timer = setTimeout(() => {
      if (m.turn !== turn || !m.uses) return; const book = {}; for (const r of m.rough) for (const p of r.parts ?? r.places.flatMap(q => q.parts)) for (const n of [p.material, p.label?.material, ...Object.values(p.faces ?? {})]) if (n) { const e = this.materials.get(n); if (e) book[n.split('#')[0]] = { finish: e.finish, wear: e.wear, weather: !!e.weather, soft: e.soft } }
      const pieces = m.rough.map(r => ({ ...r, book })), done = list => { if (m.turn !== turn || !m.uses) return; m.triangles = 0; list.forEach((p, k) => { m.pieces[k].show(new Map(p)); m.triangles += m.pieces[k].triangles }); for (const v of m.seenBy) v.dress(); this.refreshed() };
      try { this.worker ??= Object.assign(new Worker(new URL('./refine.js', import.meta.url), { type: 'module' }), { onmessage: ({ data }) => { const back = this.asked.get(data.ask); this.asked.delete(data.ask); if (data.fault) console.error(data.fault); else back?.(data.done) }, onerror: () => { this.worker = null; this.alone = true } }) } catch { this.alone = true }
      if (this.alone) return void import('./refine.js').then(({ refined }) => done(pieces.map(refined))); const ask = this.count = (this.count ?? 0) + 1; this.asked.set(ask, done); this.worker.postMessage({ ask, pieces });
    }, 220);
  }
  async recipe(id) { if (!this.recipes.has(id)) this.recipes.set(id, JSON.parse(await this.text(id))); return this.recipes.get(id) }
}
export const defaults = recipe => Object.fromEntries(recipe.params.map(p => [p.id, p.default]));
