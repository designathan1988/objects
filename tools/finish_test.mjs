// The finish of one object, alone: how long it takes, what it gives, whether it stays closed. Usage: node tools/finish_test.mjs id [level] [values as JSON]
import { readFile } from 'node:fs/promises';
import { build } from '../recipe.js';
import { mesh, Bucket } from '../studio/js/mesh.js';
import { finish } from '../studio/js/wear.js';
const [id, level = '0', values = '{}'] = process.argv.slice(2), read = async p => JSON.parse(await readFile(new URL(`../${p}`, import.meta.url)));
const index = await read('objects/index.json'), book = new Map((await read('objects/materials.json')).materials.map(m => [m.name, m])), o = index.objects.find(q => q.id === id), recipe = await read(o.path);
const parts = build(recipe, { ...Object.fromEntries(recipe.params.map(p => [p.id, p.default])), ...JSON.parse(values) }, 1, recipe.place === 'run' ? { len: 3, turn: 0 } : {}), spans = []; let t = performance.now(); const kept = mesh(parts, +level, {}, new Map(), spans), t1 = performance.now() - t; t = performance.now();
const before = [...kept.values()].reduce((a, b) => a + b.indices / 3, 0), done = finish(kept, spans, { book: n => book.get(n.split('#')[0]), most: o.most[+level], grounded: true, Bucket, level: +level }), t2 = performance.now() - t, after = [...done.values()].reduce((a, b) => a + b.indices / 3, 0);
let bad = 0; for (const b of done.values()) for (let i = 0; i < b.vertices * 3; i++) if (!Number.isFinite(b.position[i]) || !Number.isFinite(b.normal[i])) bad++;
console.log(id, 'level', level, `parts ${parts.length}, triangles ${before} -> ${after} (may have ${o.most[+level]}), mesh ${t1.toFixed(1)} ms, finish ${t2.toFixed(0)} ms, not numbers ${bad}`);
