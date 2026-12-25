// Which lines of a recipe weigh most. Usage: node tools/heavy.mjs id[,id…] [level]
import { readFileSync, readdirSync } from 'node:fs';
import { build, triangles } from '../recipe.js';
const [ids, level = '0'] = process.argv.slice(2), root = new URL('../objects/objects/', import.meta.url);
for (const f of readdirSync(root, { recursive: true }).filter(f => ids.split(',').includes(f.replace(/^.*[\\/]|\.json$/g, '')))) {
  const recipe = JSON.parse(readFileSync(new URL(f.replaceAll('\\', '/'), root), 'utf8')), made = build(recipe, {}), sums = new Map(); let all = 0;
  for (const p of made.parts ?? made) if (p.levels[0] <= +level && p.levels[1] >= +level) { const t = triangles(p, +level), s = sums.get(p.part) ?? [0, 0, p.shape, p.material]; s[0] += t; s[1]++; sums.set(p.part, s); all += t }
  console.log(f, all); for (const [part, [t, n, shape, material]] of [...sums].sort((a, b) => b[1][0] - a[1][0]).slice(0, 8)) console.log(`  part ${part}: ${t} triangles, ${n} x ${shape} ${material}`);
}
