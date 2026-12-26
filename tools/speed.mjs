// How long the page takes to build an object's parts again, as while it is dragged. Recipes grow slow when every point repeats a long sum: say it once, in the recipe's own `let`.
// Usage: node tools/speed.mjs [ids]      without ids: all, the slowest first. Ends with 1 when one of the ids given is over LIMIT.
import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url'; import { build } from '../recipe.js';
const LIMIT = 40, here = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'objects'), ids = process.argv.slice(2), told = [];
for (const o of JSON.parse(fs.readFileSync(path.join(here, 'index.json'))).objects) {
  if (ids.length && !ids.includes(o.id)) continue; const file = path.join(here, '..', o.path); if (!fs.existsSync(file)) continue;
  const recipe = JSON.parse(fs.readFileSync(file)), run = recipe.place === 'run' ? { len: 3, first: 1, last: 1 } : {}, again = () => build(recipe, {}, 0, run); again(); let best = Infinity; for (let k = 0; k < 3; k++) { const t = performance.now(); again(); best = Math.min(best, performance.now() - t) } told.push([best, o.id, fs.statSync(file).size >> 10]);
}
told.sort((a, b) => b[0] - a[0]); for (const [ms, id, kb] of ids.length ? told : told.slice(0, 25)) console.log(`${id}: built again in ${ms.toFixed(1)} ms, ${kb} KB${ms > LIMIT ? `   TOO SLOW, over ${LIMIT} ms` : ''}`);
if (ids.length && told.some(([ms]) => ms > LIMIT)) process.exitCode = 1;
