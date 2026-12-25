// Objects in a place: hosts, holds, room to move. The page and the photographer both use it, so a photograph shows what the page shows.
import * as THREE from 'three';
import { ObjectView, defaults } from './view.js';
import { mesh } from './mesh.js';
import { SCENES, bench, person } from './scenes.js';

const RAD = Math.PI / 180, RUN = 10; // a straight longer than this is built in stretches
/** Meshes for loose parts. */
export function draw(parts, materials, group, level = 0) {
  const made = []; for (const [key, b] of mesh(parts.map((p, k) => ({ part: k, copy: 0, ...p })), level)) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(b.position.slice(0, b.vertices * 3), 3)); g.setAttribute('normal', new THREE.BufferAttribute(b.normal.slice(0, b.vertices * 3), 3)); g.setAttribute('uv', new THREE.BufferAttribute(b.uv.slice(0, b.vertices * 2), 2)); g.setIndex(new THREE.BufferAttribute(b.index.slice(0, b.indices), 1)); const x = new THREE.Mesh(g, materials.three(key.split('|')[0])); x.castShadow = x.receiveShadow = !x.material.transparent; group.add(x); made.push(x) }
  return made;
}
const overlap = (a, b) => { // two boxes on the ground, each turned its own way
  if (a.y1 <= b.y0 + 0.012 || b.y1 <= a.y0 + 0.012) return false; const d = [b.x - a.x, b.z - a.z]; for (const t of [a.turn, b.turn]) for (const n of [[Math.cos(t), -Math.sin(t)], [Math.sin(t), Math.cos(t)]]) { const reach = q => { const u = [Math.cos(q.turn), -Math.sin(q.turn)], v = [Math.sin(q.turn), Math.cos(q.turn)]; return Math.abs(u[0] * n[0] + u[1] * n[1]) * q.hx + Math.abs(v[0] * n[0] + v[1] * n[1]) * q.hz }; if (Math.abs(d[0] * n[0] + d[1] * n[1]) >= reach(a) + reach(b) - 0.004) return false } return true;
};

export class World {
  constructor(stage, library) { this.stage = stage; this.library = library; this.group = new THREE.Group(); stage.scene.add(this.group); this.items = []; this.walls = []; this.night = false; this.level = 0 }
  clear() { for (const i of this.items) i.view.release(); this.items = []; this.group.traverse(o => { if (o.isMesh && !o.userData.view) o.geometry.dispose() }); this.group.clear(); this.upper = null; this.walls = []; this.lit = []; this.figure = null }
  /** `place`: a scene's name, or a recipe to look at alone. `items`: what was there when it was left. */
  async open(place, items = null) {
    const recipe = typeof place === 'object' ? place : null, s = recipe ? bench(recipe) : SCENES[place](), list = items ?? s.items; for (const i of list) await this.library.recipe(i.id); this.clear(); this.scene = s; this.place = recipe ? 'object' : place;
    this.still = new THREE.Group(); this.group.add(this.still); const m = this.library.materials; draw(s.parts, m, this.still); this.still.add(this.backdrop(s.ground === 'studio')); this.stage.plain = s.ground === 'studio'; for (const g of s.grass ?? []) this.lawn(g, s.bare ?? []);
    this.walls = s.walls.map((w, k) => ({ ...w, index: k, group: new THREE.Group() })); for (const w of this.walls) { w.group.position.set(...w.at); w.group.rotation.y = w.turn * RAD; w.group.updateMatrixWorld(); this.group.add(w.group) } for (const i of list) this.put(i, true); for (const w of this.walls) this.cut(w); this.deck(); this.rooms(); this.setNight(this.night);
  }
  backdrop(plain) { // a floor that melts into what is behind it
    const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d'), r = g.createRadialGradient(128, 128, 10, 128, 128, 127); r.addColorStop(0, '#fff'); r.addColorStop(0.4, '#fff'); r.addColorStop(1, '#000'); g.fillStyle = r; g.fillRect(0, 0, 256, 256); const base = this.library.materials.three('person'), m = base.clone(); m.onBeforeCompile = base.onBeforeCompile; m.customProgramCacheKey = () => 'backdrop'; m.color.set(plain ? 0xb5b8b7 : 0x8f9284); m.alphaMap = new THREE.CanvasTexture(c); m.transparent = true; m.roughness = 1; m.specularIntensity = 0; m.depthWrite = false; const x = new THREE.Mesh(new THREE.CircleGeometry(!plain ? 95 : this.place === 'object' ? 16 : 22, 64), m); x.rotation.x = -Math.PI / 2; x.position.y = !plain ? -0.27 : this.place === 'object' ? -0.0015 : -0.125; x.receiveShadow = true; x.renderOrder = -5; this.plane = x; this.plain = plain; return x;
  }
  lawn([x0, x1, z0, z1], bare) { // the ground, and blades that stand up from it
    draw([{ shape: 'box', size: [x1 - x0, 0.1, z1 - z0], at: [(x0 + x1) / 2, -0.1, (z0 + z1) / 2], turn: [0, 0, 0], round: 0, material: 'grass', levels: [0, 2], joined: true }], this.library.materials, this.still); let seed = 7; const chance = () => (seed = (seed * 16807) % 2147483647) / 2147483647, blades = [], normals = [], uv = [];
    for (let k = 0; k < 9; k++) { const a = chance() * 6.28, r = chance() * 0.055, x = Math.cos(a) * r, z = Math.sin(a) * r, t = chance() * 6.28, w = 0.0035 + 0.003 * chance(), h = 0.028 + 0.034 * chance(), l = 0.02 * (chance() - 0.5) * 2; blades.push(x - Math.cos(t) * w, 0, z - Math.sin(t) * w, x + Math.cos(t) * w, 0, z + Math.sin(t) * w, x + l, h, z + l * 0.6); for (let i = 0; i < 3; i++) { normals.push(0, 1, 0); uv.push(0.1 * k, 0.1 * i) } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(blades, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(normals, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); const n = Math.min(26000, Math.floor((x1 - x0) * (z1 - z0) * 75)), x = new THREE.InstancedMesh(g, this.library.materials.three('grass', { double: true }), n), M = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), at = new THREE.Vector3(), size = new THREE.Vector3(), shade = new THREE.Color(); let k = 0;
    for (let tries = 0; k < n && tries < n * 3; tries++) { at.set(x0 + chance() * (x1 - x0), 0, z0 + chance() * (z1 - z0)); if (bare.some(b => at.x > b[0] - 0.02 && at.x < b[1] + 0.02 && at.z > b[2] - 0.02 && at.z < b[3] + 0.02)) continue; const s = 0.7 + 0.8 * chance(); x.setMatrixAt(k, M.compose(at, q.setFromAxisAngle(up, chance() * 6.28), size.set(s, s, s))); x.setColorAt(k, shade.setHSL(0.19 + 0.05 * chance(), 0.22 + 0.16 * chance(), 0.66 + 0.24 * chance())); k++ } x.count = k; x.receiveShadow = true; x.castShadow = false; this.still.add(x);
  }
  rooms() { // rooms behind windows: a warm glow that fades towards the floor
    this.lit = []; const c = document.createElement('canvas'); c.width = 4; c.height = 64; const g = c.getContext('2d'), r = g.createLinearGradient(0, 0, 0, 64); r.addColorStop(0, '#fff'); r.addColorStop(0.3, '#e9e9e9'); r.addColorStop(1, '#6b6b6b'); g.fillStyle = r; g.fillRect(0, 0, 4, 64); const fade = new THREE.CanvasTexture(c); fade.colorSpace = THREE.SRGBColorSpace;
    for (const q of this.scene.rooms ?? []) if (q.lit) { const m = new THREE.MeshBasicMaterial({ map: fade, side: THREE.BackSide }); m.color.setRGB(0.42, 0.255, 0.12); const x = new THREE.Mesh(new THREE.BoxGeometry(q.w - 0.04, q.h - 0.02, q.d - 0.02), m); x.position.set(q.x, q.y + q.h / 2 + 0.005, q.z); x.visible = false; this.group.add(x); this.lit.push(x) }
  }
  setNight(night) { this.night = night; this.plane?.material.color.set(this.plain ? (night ? 0x4a4c50 : 0xb5b8b7) : 0x8f9284); for (const x of this.lit ?? []) x.visible = night; const f = this.scene.fill[night ? 'night' : 'day'], lamps = this.items.filter(i => i.on).length; this.stage.fill(night && lamps ? f.map((v, k) => v + [0.085, 0.062, 0.040][k] * Math.min(2, lamps) * (this.scene.cutaway ? 1 : 0.15)) : f) }
  showPerson(on, at = null) { this.figure?.removeFromParent(); this.figure = null; if (!on) return; const g = this.figure = new THREE.Group(); draw(person, this.library.materials, g); const p = at ?? this.personAt(); g.position.set(...p); this.group.add(g); this.stage.touch() }
  personAt() { if (this.place !== 'object') return { room: [0.15, 0, -1.75], facade: [2.4, 0, 1.8], lot: [-0.8, 0.03, 3.6], street: [-1.6, 0, 0.2] }[this.place]; const [low] = this.items[0].view.model.bounds; return this.scene.follow ? [-this.items[0].view.model.details.cut.w / 2 - 0.95, 0, 0.6] : [low[0] - 0.55, 0, Math.min(0.4, this.items[0].view.model.bounds[1][2])] }

  // ------------------------------------------------------------ objects
  /** Adds one: { id, values, seed, at, turn, wall, s, path, shares, on }. */
  put(plan, quiet = false) {
    const recipe = this.library.recipes.get(plan.id), v = new ObjectView(this.library), item = { id: plan.id, recipe, values: { ...(plan.values ?? {}) }, seed: plan.seed ?? 1, at: [...(plan.at ?? [0, 0])], y: plan.y ?? 0, turn: plan.turn ?? 0, wall: plan.wall ?? null, s: plan.s ?? 0, path: plan.path?.map(p => [...p]) ?? null, shares: { ...(plan.shares ?? {}) }, on: !!plan.on, view: v };
    v.level = this.level; v.shares = item.shares; v.on = item.on; if (item.wall !== null) v.host = this.hosted(item); v.setup(recipe, { ...defaults(recipe), ...item.values }, item.seed, this.stretched(item.path)); this.items.push(item); this.group.add(v.group); if (item.wall === null && !item.path) item.y = this.floorAt(...item.at)?.y ?? 0; this.set(item); if (!quiet && item.wall !== null) this.cut(this.walls[item.wall]); return item;
  }
  hosted(item) { const w = this.walls[item.wall]; return item.recipe.params.some(p => p.from === 'host') && !this.scene.follow ? { wall: w.t } : {} }
  /** Corners where a long straight is broken into stretches. */
  stretched(path) { if (!path) return null; const out = [path[0]]; for (let k = 1; k < path.length; k++) { const [a, b] = [path[k - 1], path[k]], n = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / RUN); for (let i = 1; i <= n; i++) out.push([a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n]) } return out }
  remove(item) { this.items = this.items.filter(i => i !== item); item.view.release(); if (item.wall !== null) this.cut(this.walls[item.wall]) }
  /** Builds it again after a value changed. */
  refresh(item) { const v = item.view; v.values = { ...defaults(item.recipe), ...item.values }; v.seed = item.seed; v.path = this.stretched(item.path); v.host = item.wall !== null ? this.hosted(item) : {}; v.shares = item.shares; v.on = item.on; v.refresh(); this.set(item); if (item.wall !== null) this.cut(this.walls[item.wall]); this.deck() }
  number(item, id) { return item.view.names()[id] }
  set(item) {
    const g = item.view.group; if (item.wall !== null) { const w = this.walls[item.wall], y = this.number(item, 'sill') ?? 0, c = Math.cos(w.turn * RAD), s = Math.sin(w.turn * RAD); g.position.set(w.at[0] + item.s * c, w.at[1] + item.y + y, w.at[2] - item.s * s); g.rotation.y = w.turn * RAD } else if (item.path) { g.position.set(0, item.y, 0); g.rotation.y = 0 } else { g.position.set(item.at[0], item.y, item.at[1]); g.rotation.y = item.turn * RAD } g.updateMatrixWorld(true);
  }
  /** The wall's faces with their holes. */
  cut(w) {
    for (const x of [...w.group.children]) { x.geometry.dispose(); x.removeFromParent() } const mine = this.items.filter(i => i.wall === w.index); if (this.scene.follow) { const d = mine[0].view.model.details.cut, y = this.number(mine[0], 'sill') ?? 0, t = this.number(mine[0], 'wall') ?? 0.15, side = this.number(mine[0], 'shutter') ? d.w * 0.5 : 0; w.len = d.w + 1.3 + side * 2; w.h = y + d.h + 0.45; w.t = t }
    const h = w.h, L = w.len / 2, holes = mine.map(i => { const d = i.view.model.details.cut, y = i.y + (this.number(i, 'sill') ?? 0), rise = d.rise ?? 0, x = i.s; return [[x - d.w / 2, y], [x + d.w / 2, y], [x + d.w / 2, y + d.h - rise, 0, rise], [x - d.w / 2, y + d.h - rise]] }), flush = holes.filter(q => q[0][1] > 0.002), low = holes.filter(q => q[0][1] <= 0.002).sort((a, b) => a[0][0] - b[0][0]), foot = [[-L, 0]]; for (const q of low) foot.push([q[0][0], 0], [q[3][0], q[3][1], 0, -(q[2][3] ?? 0)], [q[2][0], q[2][1]], [q[1][0], 0]); const outline = [...foot, [L, 0], [L, h], ...(w.notch ? [[w.notch.to, h], [w.notch.to, w.notch.y], [w.notch.from, w.notch.y], [w.notch.from, h]] : []), [-L, h]]; // a hole down to the ground is a bite, not a hole
    const skin = 0.02, trim = (list, by) => list.map(([x, ...q]) => [Math.max(-L + by, Math.min(L - by, x)), ...q]), part = (deep, z, material, by = 0) => ({ shape: 'prism', size: [deep], points: by ? trim(outline, by) : outline, holes: flush, at: [0, 0, z], turn: [0, 0, 0], round: 0, material, joined: true, levels: [0, 2] }), parts = [part(w.t - skin, skin / 2, w.out), part(skin, -w.t / 2 + skin / 2, w.in, w.inset ?? 0)];
    if (this.scene.skirt) { let from = -L; for (const [a, b] of [...low.map(q => [q[0][0], q[1][0]]), [L, L]]) { const x0 = Math.max(from, -L + 0.15), x1 = Math.min(a, L - 0.15); if (x1 - x0 > 0.03) parts.push({ shape: 'box', size: [x1 - x0, 0.08, 0.014], at: [(x0 + x1) / 2, 0, -w.t / 2 - 0.007], turn: [0, 0, 0], round: 0.003, material: 'painted_white', levels: [0, 2] }); from = b } }
    for (const x of draw(parts, this.library.materials, w.group)) x.userData.wall = w; if (this.scene.follow) { w.group.position.set(0, 0, 0) }
  }
  floorAt(x, z) { return (this.scene.floors ?? []).filter(f => x >= f.x0 && x <= f.x1 && z >= f.z0 && z <= f.z1).sort((a, b) => b.y - a.y).find(f => f.y < 0.5 || this.upstairs) }
  // ------------------------------------------------------------ room to be
  boxes(item) {
    const v = item.view, out = []; if (item.path) { v.model.pieces.forEach((p, k) => { const place = v.model.places[k]; if (place.which !== 'parts') return; out.push({ x: place.at[0], z: place.at[1], hx: place.extra.len / 2, hz: 0.06, turn: place.turn * RAD, y0: item.y, y1: item.y + v.model.bounds[1][1] }) }); return out }
    const [low, high] = v.model.bounds, t = item.turn * RAD, c = Math.cos(t), s = Math.sin(t), mx = (low[0] + high[0]) / 2, mz = (low[2] + high[2]) / 2; return [{ x: item.at[0] + mx * c + mz * s, z: item.at[1] - mx * s + mz * c, hx: (high[0] - low[0]) / 2, hz: (high[2] - low[2]) / 2, turn: t, y0: item.y + low[1], y1: item.y + high[1] }];
  }
  /** Why it cannot be where it is, or null. */
  clash(item) {
    if (this.place === 'object') return null;
    if (item.wall !== null) { const w = this.walls[item.wall], d = item.view.model.details.cut, y = item.y + (this.number(item, 'sill') ?? 0), side = this.number(item, 'shutter') ? d.w / 2 + 0.05 : 0; if (Math.abs(item.s) + d.w / 2 > w.len / 2 - 0.12 || y + d.h > w.h - 0.1 || (w.storeys && w.storeys.some(f => f > item.y && y + d.h > f - 0.2))) return 'wall'; for (const o of this.items) { if (o === item || o.wall !== item.wall) continue; const e = o.view.model.details.cut, q = o.y + (this.number(o, 'sill') ?? 0), wide = this.number(o, 'shutter') ? e.w / 2 + 0.05 : 0; if (Math.abs(o.s - item.s) < (d.w + e.w) / 2 + 0.08 + side + wide && y < q + e.h + 0.05 && q < y + d.h + 0.05) return 'opening' } return null }
    const mine = this.boxes(item); if (!item.path) { const f = this.floorAt(...item.at); if (!f) return 'floor' }
    for (const w of this.walls) { const h = { x: w.at[0], z: w.at[2], hx: w.len / 2, hz: w.t / 2, turn: w.turn * RAD, y0: w.at[1], y1: w.at[1] + w.h }; if (mine.some(b => overlap(b, h))) return 'wall' }
    for (const o of this.items) if (o !== item && o.wall === null && this.boxes(o).some(q => mine.some(b => overlap(b, q)))) return 'object'; return null;
  }
  /** Walls that stand between the eye and the room step aside, with what hangs on them. */
  aside(camera) { if (!this.scene?.cutaway) return false; let changed = false; for (const w of this.walls) { const n = [Math.sin(w.turn * RAD), Math.cos(w.turn * RAD)], show = (camera.position.x - w.at[0]) * n[0] + (camera.position.z - w.at[2]) * n[1] < 0.25; if (w.group.visible !== show) { w.group.visible = show; for (const i of this.items) if (i.wall === w.index) i.view.group.visible = show; changed = true } } return changed }
  setLevel(level) { this.level = level; for (const i of this.items) i.view.setLevel(level); for (const i of this.items) this.set(i) }
  /** The slab a stair arrives at: only where it is looked at alone. */
  deck() { this.upper?.traverse(o => o.geometry?.dispose()); this.upper?.removeFromParent(); this.upper = null; if (!this.scene.arrive || !this.items[0]) return; const i = this.items[0], a = i.view.model.details.anchors.find(q => q.id === 'top'); if (!a) return; const n = i.view.names(), way = Math.sign(a.at[2]) || -1, z = a.at[2] - way * 0.4, g = this.upper = new THREE.Group(); draw([{ shape: 'box', size: [n.w + 1.4, 0.16, 1.3], at: [0, a.at[1] - 0.16, z + way * 0.655], turn: [0, 0, 0], round: 0.004, material: 'concrete_fair', joined: true, levels: [0, 2] }], this.library.materials, g); this.group.add(g) }
  save() { return this.items.map(({ id, values, seed, at, y, turn, wall, s, path, shares, on }) => ({ id, values, seed, at, y, turn, wall, s, path, shares, on })) }
  counts() { return this.items.reduce((c, i) => ({ triangles: c.triangles + i.view.model.triangles, parts: c.parts + i.view.model.partCount }), { triangles: 0, parts: 0 }) }
}
