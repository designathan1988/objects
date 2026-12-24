// Holds the mesher to recipe.js `triangles`, to closed surfaces and to outward faces. Usage: node tools/test_mesh.mjs
import { readFileSync } from 'node:fs';
import { build, triangles, bounds } from '../recipe.js';
import { mesh } from '../studio/js/mesh.js';
const gold = JSON.parse(readFileSync(new URL('../reference/golden.json', import.meta.url), 'utf8')); let bad = 0, seen = 0;
const fail = text => { if (bad++ < 40) console.log(text) };
for (const g of gold.shapes) for (const p of build(g.recipe, g.chosen, g.seed)) for (let level = 0; level < 3; level++) {
  if (level < p.levels[0] || level > p.levels[1]) continue; seen++;
  const made = [...mesh([p], level, {}, new Map()).values()], count = made.reduce((n, b) => n + b.indices / 3, 0), told = triangles(p, level), name = `${p.shape} (part ${p.part}) level ${level}`;
  if (p.shape === 'lathe' ? count > told : count !== told) fail(`${name}: ${count} triangles, ${told} told`);
  const edges = new Map(), [low, high] = bounds([p]); let volume = 0, facing = 0, all = 0, nan = false;
  for (const b of made) for (let k = 0; k < b.indices; k += 3) {
    const t = [0, 1, 2].map(i => { const v = b.index[k + i]; return { p: [...b.position.slice(v * 3, v * 3 + 3)], n: [...b.normal.slice(v * 3, v * 3 + 3)] } }), [A, B, C] = t.map(v => v.p);
    for (const v of t) { if ([...v.p, ...v.n].some(Number.isNaN)) nan = true; for (let i = 0; i < 3; i++) if (v.p[i] < low[i] - 0.006 || v.p[i] > high[i] + 0.006) fail(`${name}: leaves its box by ${Math.max(low[i] - v.p[i], v.p[i] - high[i]).toFixed(4)} along ${'xyz'[i]}`); if (Math.abs(Math.hypot(...v.n) - 1) > 0.02) fail(`${name}: a normal of length ${Math.hypot(...v.n)}`) }
    const u = B.map((v, i) => v - A[i]), w = C.map((v, i) => v - A[i]), N = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]], size = Math.hypot(...N); if (size > 1e-10) { all++; if (t.reduce((s, v) => s + (N[0] * v.n[0] + N[1] * v.n[1] + N[2] * v.n[2]) / size, 0) > 0.6) facing++ }
    volume += (A[0] * N[0] + A[1] * N[1] + A[2] * N[2]) / 6; const key = q => q.map(v => Math.round(v * 2e4)).join(); for (const [a, b2] of [[A, B], [B, C], [C, A]]) { const f = key(a) + '>' + key(b2), r = key(b2) + '>' + key(a); if (key(a) === key(b2)) continue; if (edges.get(r) > 0) edges.set(r, edges.get(r) - 1); else edges.set(f, (edges.get(f) ?? 0) + 1) }
  }
  if (nan) fail(`${name}: NaN`); if (facing < all * 0.98) fail(`${name}: ${all - facing} of ${all} faces look the wrong way`);
  const openEdges = [...edges.values()].reduce((a, b) => a + b, 0), solid = !p.hide && p.shape !== 'card' && !(p.shape === 'sheet' && level) && !(p.shape === 'puff' && p.seam && !level) && !(p.shape === 'lathe' && p.part === 8);
  if (solid && openEdges) fail(`${name}: ${openEdges} open edges`); if (solid && volume <= 0) fail(`${name}: turned inside out`);
}
console.log(bad ? `${bad} faults` : `${seen} meshes, no fault`); process.exitCode = bad ? 1 : 0;
