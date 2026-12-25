// How long an object takes to be built again while it is dragged, on this machine, one thread. Usage: node tools/bench.mjs [id ...]
import { readFileSync } from 'node:fs';
import { build, details, bounds } from '../recipe.js';
import { mesh } from '../studio/js/mesh.js';
const read = p => JSON.parse(readFileSync(new URL(p, import.meta.url), 'utf8')), want = process.argv.slice(2);
for (const o of read('../objects/index.json').objects) {
  if (want.length && !want.includes(o.id)) continue; const r = read(`../${o.path}`), q = r.params.find(p => p.handle), kept = new Map(), a = [], b = [], all = [], extra = r.place === 'run' ? { len: 3, turn: 0 } : {};
  for (let k = 0; k < 260; k++) { const chosen = { [q.id]: q.min + (q.max - q.min) * (0.15 + 0.35 * (k % 37) / 37) }, t0 = performance.now(), d = details(r, chosen, 7, extra), parts = build(r, chosen, 7, extra), t1 = performance.now(); mesh(parts, 0, Object.fromEntries(d.moving.map(m => [m.id, m.of])), kept); bounds(parts); const t2 = performance.now(); if (k > 60) { a.push(t1 - t0); b.push(t2 - t1); all.push(t2 - t0) } }
  const mid = (l, s) => l.sort((x, y) => x - y)[Math.floor(l.length * s)].toFixed(2); console.log(o.id.padEnd(16), `sums ${mid(a, 0.5)} ms, triangles ${mid(b, 0.5)} ms, together ${mid(all, 0.5)} ms, worst in twenty ${mid(all, 0.95)} ms`);
}
