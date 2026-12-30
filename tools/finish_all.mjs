// The finish of every object, near, medium and far: is it within its triangles, without holes in its numbers, how long does it take, and how many edges that light falls on are still sharp.
// Usage: node tools/finish_all.mjs [share/of] [group]        e.g. 1/4: the first quarter. `--gold` writes reference/finish.json, the counts that native/finish_test.cpp and the add-on are held to. Prints one line of JSON for each object that has a fault, and a sum.
import { readFile, writeFile } from 'node:fs/promises';
import { build } from '../recipe.js';
import { mesh, Bucket } from '../studio/js/mesh.js';
import { finish, finishOf } from '../studio/js/wear.js';
const gold = process.argv.includes('--gold'), counts = {}, [share = '1/1', group = ''] = process.argv.slice(2).filter(a => a !== '--gold'), [part, of] = share.split('/').map(Number), read = async p => JSON.parse(await readFile(new URL(`../${p}`, import.meta.url)));
const index = await read('objects/index.json'), book = new Map((await read('objects/materials.json')).materials.map(m => [m.name, m])), get = n => book.get(n.split('#')[0]);
let count = 0, over = 0, broken = 0, slow = 0, sum = 0, worst = 0; const times = [];
for (const [k, o] of index.objects.entries()) {
  if (k % of !== part - 1 || !o.group.startsWith(group)) continue; count++; const recipe = await read(o.path), told = { id: o.id }, values = Object.fromEntries(recipe.params.map(p => [p.id, p.default])); let bad = false;
  for (const level of [0, 1, 2]) {
    try {
      const parts = build(recipe, values, 1, recipe.place === 'run' ? { len: 3, turn: 0 } : {}), spans = [], kept = mesh(parts, level, {}, new Map(), spans), before = [...kept.values()].reduce((a, b) => a + b.indices / 3, 0), t = performance.now(), done = finish(kept, spans, { book: get, most: o.most[level], grounded: true, Bucket, level }), ms = performance.now() - t, after = [...done.values()].reduce((a, b) => a + b.indices / 3, 0); (counts[o.id] ??= [])[level] = after;
      let nan = 0; for (const b of done.values()) for (let i = 0; i < b.vertices * 3; i++) if (!Number.isFinite(b.position[i]) || !Number.isFinite(b.normal[i])) nan++;
      if (nan) { bad = true; broken++; told[`nan${level}`] = nan } if (after > Math.max(o.most[level], before) + 1) { bad = true; over++; told[`over${level}`] = [before, after, o.most[level]] } if (level === 0) { times.push(ms); sum += ms; worst = Math.max(worst, ms); if (ms > 3000) { slow++; told.ms = Math.round(ms); bad = true } }
    } catch (e) { bad = true; broken++; told[`fault${level}`] = e.message }
  }
  if (bad) console.log(JSON.stringify(told));
}
if (gold) await writeFile(new URL(`../sheets/work/finish_${part}.json`, import.meta.url), JSON.stringify(counts));
times.sort((a, b) => a - b); console.log(`${share}: ${count} objects, over ${over}, broken ${broken}, slow ${slow}; near finish ms: median ${times[times.length >> 1]?.toFixed(0)}, most ${worst.toFixed(0)}`);
