// Photographs for tools/shoot.mjs: the same recipes, materials and light as the page, with nobody at the screen.
import * as THREE from 'three';
import { Stage } from './stage.js';
import { dig, Materials, pits, PITS } from './materials.js';
import { Library, ObjectView, defaults, ditches, pierce } from './view.js';
import { World } from './world.js';

const ROOT = new URL('../../', import.meta.url), json = async path => (await fetch(new URL(path, ROOT))).json();
const stage = new Stage(document.getElementById('view'), { headless: true }); await stage.load();
const materials = new Materials(await json('objects/materials.json'), new URL('objects/', ROOT)); materials.even = 2; await materials.first; const library = new Library(materials, await json('objects/index.json'), ROOT), used = [];
const clear = () => { while (used.length) { const v = used.pop(); if (v.release) v.release(); else v.removeFromParent() } };
async function place(id, values = {}, { seed = 1, x = 0, y = 0, z = 0, turn = 0, open = {}, on = false, path = null, level = 0, bites = [] } = {}) {
  const recipe = await library.recipe(id), v = new ObjectView(library); v.level = level; v.shares = { ...open }; v.on = on; v.bites = bites; v.setup(recipe, { ...defaults(recipe), ...values }, seed, path); v.group.position.set(x, y, z); v.group.rotation.y = turn * Math.PI / 180; stage.scene.add(v.group); used.push(v); return v;
}
/** A floor that fades into the backdrop. */
function floor(colour = 0xb5b8b7, radius = 14) {
  const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d'), r = g.createRadialGradient(128, 128, 20, 128, 128, 127); r.addColorStop(0, '#fff'); r.addColorStop(0.55, '#fff'); r.addColorStop(1, '#000'); g.fillStyle = r; g.fillRect(0, 0, 256, 256);
  const m = new THREE.Mesh(new THREE.CircleGeometry(radius, 64), materials.three('person').clone()); m.material.onBeforeCompile = materials.three('person').onBeforeCompile; m.material.customProgramCacheKey = () => 'floor'; dig(m.material); m.material.color.set(colour); m.material.alphaMap = new THREE.CanvasTexture(c); m.material.transparent = true; m.material.roughness = 1; m.material.specularIntensity = 0; m.rotation.x = -Math.PI / 2; m.position.y = -0.001; m.receiveShadow = true; m.renderOrder = -5; stage.scene.add(m); used.push(m); return m;
}
function frame(low, high, { azimuth = 36, raise = 24, fov = 20, margin = 1.06, look = null, distance = null, camera = null } = {}) {
  if (camera) { const cam = stage.camera, at = new THREE.Vector3(...camera.at), d = at.distanceTo(new THREE.Vector3((low[0] + high[0]) / 2, (low[1] + high[1]) / 2, (low[2] + high[2]) / 2)); cam.up.set(...(camera.up ?? [0, 1, 0])); cam.fov = camera.fov; cam.near = 0.1; cam.far = d * 6 + 60; cam.position.copy(at); cam.lookAt(...camera.to); cam.updateProjectionMatrix(); cam.updateMatrixWorld(); cam.up.set(0, 1, 0); return } // from where a photographer stood (tools/measure.py)
  const cam = stage.camera, a = azimuth * Math.PI / 180, e = raise * Math.PI / 180, way = new THREE.Vector3(Math.sin(a) * Math.cos(e), Math.sin(e), Math.cos(a) * Math.cos(e)), c = look ? new THREE.Vector3(...look) : new THREE.Vector3((low[0] + high[0]) / 2, (low[1] + high[1]) / 2, (low[2] + high[2]) / 2);
  cam.fov = fov; cam.near = 0.05; cam.far = 4000; cam.updateProjectionMatrix(); let d = distance ?? 1; if (!distance) for (let k = 0; k < 24; k++) { // step back, and slide, until the box just fits
    cam.position.copy(c).addScaledVector(way, d); cam.lookAt(c); cam.updateMatrixWorld(); let l = 9, r = -9, b = 9, t = -9; for (const x of [low[0], high[0]]) for (const y of [low[1], high[1]]) for (const z of [low[2], high[2]]) { const q = new THREE.Vector3(x, y, z).project(cam); if (q.z > 1) { r = 9; continue } l = Math.min(l, q.x); r = Math.max(r, q.x); b = Math.min(b, q.y); t = Math.max(t, q.y) }
    const size = Math.max((r - l) / 2, (t - b) / 2) * margin; if (!Number.isFinite(size) || size > 4) { d *= 2; continue } const right = new THREE.Vector3().setFromMatrixColumn(cam.matrixWorld, 0), up = new THREE.Vector3().setFromMatrixColumn(cam.matrixWorld, 1), H = Math.tan(fov * Math.PI / 360) * d; c.addScaledVector(right, (l + r) / 2 * H * cam.aspect).addScaledVector(up, (b + t) / 2 * H); d *= size;
  }
  cam.position.copy(c).addScaledVector(way, d); cam.lookAt(c); cam.near = Math.max(0.05, d * 0.1); cam.far = d * 6 + 60; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
}
const reach = list => { const b = new THREE.Box3(); for (const v of list) { const [low, high] = v.model.bounds; for (const x of [low[0], high[0]]) for (const y of [low[1], high[1]]) for (const z of [low[2], high[2]]) b.expandByPoint(v.group.updateMatrixWorld() ?? new THREE.Vector3(x, y, z).applyMatrix4(v.group.matrixWorld)) } return [b.min.toArray(), b.max.toArray()] };
/** What the eye finds of one object: a lid as far as it is open, and of a pit only what stands above the ground, where there is one. */
const seen = (v, recipe, bare) => { v.group.updateMatrixWorld(true); const b = new THREE.Box3().setFromObject(v.group, true), [low, high] = reach([v]); if (b.isEmpty()) return [low, high]; if (!bare && ['ground', 'floor', 'run', 'area'].includes(recipe.place)) b.min.y = Math.max(b.min.y, 0); return [b.min.toArray(), b.max.toArray()] };
/** Turns the camera to where the object has most to see: the middle of the window of a close picture that holds most points of its mesh, those that look at the eye. */
function richest(v, zoom) {
  const cam = stage.camera, n = 48, w = Math.max(1, Math.round(n / zoom)), many = new Float64Array(n * n), sum = new Float64Array(n * n * 3), q = new THREE.Vector3(), f = new THREE.Vector3(), seen = new Set();
  for (const x of v.meshes) { const p = x.geometry?.attributes?.position, g = x.geometry?.attributes?.normal; if (!p || !x.visible) continue; x.updateWorldMatrix(true, false); const turn = new THREE.Matrix3().getNormalMatrix(x.matrixWorld);
    for (let i = 0; i < p.count; i++) { q.fromBufferAttribute(p, i).applyMatrix4(x.matrixWorld); if (g && f.fromBufferAttribute(g, i).applyMatrix3(turn).dot(cam.position) <= f.dot(q)) continue; const key = `${q.x.toFixed(3)} ${q.y.toFixed(3)} ${q.z.toFixed(3)}`; if (seen.has(key)) continue; seen.add(key); const at = [q.x, q.y, q.z]; q.project(cam); const a = Math.floor((q.x + 1) / 2 * n), b = Math.floor((q.y + 1) / 2 * n); if (a < 0 || b < 0 || a >= n || b >= n) continue; const k = b * n + a; many[k]++; for (let j = 0; j < 3; j++) sum[k * 3 + j] += at[j] } }
  let best = 0, to = null; for (let b = 0; b <= n - w; b++) for (let a = 0; a <= n - w; a++) { let c = 0; const m = [0, 0, 0]; for (let j = b; j < b + w; j++) for (let i = a; i < a + w; i++) { const k = j * n + i; c += many[k]; for (let l = 0; l < 3; l++) m[l] += sum[k * 3 + l] } if (c > best) { best = c; to = m.map(x => x / c) } }
  if (to) { cam.lookAt(...to); cam.updateMatrixWorld() }
}
const shoot = (samples, type = 'image/png') => { stage.still(samples); return stage.renderer.domElement.toDataURL(type, 0.95) };

let world = null;
window.photographer = {
  /** One object. `clear`: nothing behind it, for the game's list. */
  async object(id, values, o = {}) {
    clear(); stage.size(o.width ?? 512, o.height ?? 512); stage.mood(o.mood ?? 'studio'); stage.clear = !!o.clear; stage.scene.background = o.clear ? null : stage.scene.background; stage.plain = true; const recipe = await library.recipe(id); stage.under = recipe.rest === 'ceiling' && recipe.group === 'build.finishes'; const buried = /^-/.test(String(recipe.mount ?? '')), housed = !o.clear && !buried; let v; /* a footing lies in the ground, where no camera sees it: it is shown standing on it */ if (housed) { world ??= new World(stage, library); world.night = o.mood === 'night'; const { bench } = await import('./scenes.js'), plan = bench(recipe).items[0]; await world.open(recipe, [{ ...plan, values, seed: o.seed ?? 1, shares: o.open, on: o.on, ...(o.path ? { path: o.path } : {}) }]); world.setLevel(o.level ?? 0); if (o.person) world.showPerson(true); v = world.items[0].view } else { v = await place(id, values, o); if (!o.clear) floor() } await materials.ready(); const box = seen(v, recipe, o.clear), W = world?.walls?.[0]; if (housed && world.scene.follow && W) { box[0][0] = -W.len / 2; box[1][0] = W.len / 2; box[0][1] = 0; box[1][1] = W.h } if (o.person && world.figure) { box[0][0] = Math.min(box[0][0], world.figure.position.x - 0.35); box[0][1] = 0 } const [low, high] = box; if (o.room) { const c = [0, 2].map(k => (low[k] + high[k]) / 2), [w, h, d] = o.room; frame([c[0] - w / 2, 0, c[1] - d / 2], [c[0] + w / 2, h, c[1] + d / 2], o) } else frame(low, high, o); if (o.rich) richest(v, o.zoom ?? 1); if (o.zoom) { stage.camera.zoom = o.zoom; stage.camera.updateProjectionMatrix() }
    stage.focus.center.set((low[0] + high[0]) / 2, (low[1] + high[1]) / 2, (low[2] + high[2]) / 2); stage.focus.radius = Math.hypot(high[0] - low[0], high[1] - low[1], high[2] - low[2]) / 2 * 1.15 + 0.1; const url = shoot(o.samples ?? 64); stage.camera.zoom = 1; const told = { url, triangles: v.model.triangles, parts: v.model.partCount }; if (housed) world.clear(); return told;
  },
  /** Many in one picture: [{ id, values, x, z, turn, ... }]. */
  async group(list, o = {}) {
    clear(); stage.under = false; stage.size(o.width ?? 1920, o.height ?? 1080); stage.mood(o.mood ?? 'studio'); stage.clear = false; const views = []; for (const q of list) views.push(await place(q.id, q.values, q)); list.forEach((q, k) => { const mine = list.map((o, n) => ({ ...o, view: views[n] })).filter(o => o.into === k); if (mine.length) pierce(views[k], mine) }); let k = 0; for (const v of views) if (v.path) for (const q of ditches(v)) { if (k >= PITS) break; const t = q.turn * Math.PI / 180; pits.uPits.value[k].set(q.at[0], q.at[1], q.w / 2, q.d / 2); pits.uPitTurns.value[k].set(Math.cos(t), Math.sin(t), v.group.position.y); pits.uPitPoints.value[k++] = 0 } pits.uPitCount.value = k; floor(undefined, o.floor ?? 30); await materials.ready(); const [low, high] = reach(views); frame(low, high, o);
    stage.focus.center.set((low[0] + high[0]) / 2, (low[1] + high[1]) / 2, (low[2] + high[2]) / 2); stage.focus.radius = Math.hypot(high[0] - low[0], high[1] - low[1], high[2] - low[2]) / 2 * 1.1; return { url: shoot(o.samples ?? 64, 'image/png'), triangles: views.map(v => v.model.triangles) };
  },
  /** One of the four places, as the page opens it. */
  async scene(name, o = {}) {
    clear(); stage.size(o.width ?? 1600, o.height ?? 900); stage.clear = false; world ??= new World(stage, library); world.night = o.mood === 'night'; world.level = o.level ?? 0; await world.open(name, o.items ?? null); stage.mood(o.mood ?? 'day'); world.setNight(o.mood === 'night'); if (o.person) world.showPerson(true); const c = o.camera?.from ? o.camera : world.scene.cameras[o.camera ?? 'far'], cam = stage.camera;
    cam.fov = c.fov; cam.position.set(...c.from); cam.lookAt(...c.to); cam.near = 0.1; cam.far = 220; cam.updateProjectionMatrix(); cam.updateMatrixWorld(); world.aside(cam); await materials.ready(); const f = world.scene.focus; stage.focus.center.set(f[0], f[1], f[2]); stage.focus.radius = f[3]; const url = shoot(o.samples ?? 64); const counts = world.counts(); world.clear(); return { url, triangles: counts.triangles, parts: counts.parts };
  },
  /** A recipe that is not in the list. */
  async loose(recipe, o = {}) { library.recipes.set(recipe.id, recipe); return this.object(recipe.id, {}, o) },
  async bounds(id, values, path) { const r = await library.recipe(id), v = new ObjectView(library).setup(r, { ...defaults(r), ...values }, 1, path), b = v.model.bounds; v.release(); return b },
  stage, library, THREE,
};
window.ready = true;
