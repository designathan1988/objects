// Near, medium and far of some objects, side by side. Usage: node tools/side_by_side.mjs id,id,... out.jpg
import { execFileSync } from 'node:child_process';
import { mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { serve, browser } from './shoot.mjs';
const ids = process.argv[2].split(','), index = JSON.parse(await readFile(new URL('../objects/index.json', import.meta.url))).objects, [server, url] = await serve(), b = await browser(), work = await mkdtemp(join(tmpdir(), 'levels-')), files = [], jobs = ids.flatMap(id => [0, 1, 2].map(level => ({ id, level }))); let next = 0;
await Promise.all([0, 1, 2].map(async () => {
  const page = await b.newPage(); page.on('pageerror', e => console.log(e.message)); await page.goto(`${url}/studio/shots.html`); await page.waitForFunction('window.ready');
  while (next < jobs.length) {
    const n = next++, { id, level } = jobs[n], run = index.find(o => o.id === id).place === 'run', file = join(work, `${n}.png`), r = await page.evaluate(([id, level, run]) => window.photographer.object(id, {}, { width: 300, height: 240, samples: 8, azimuth: 36, raise: 18, margin: 1.05, level, ...(run ? { path: [[-1.9, 0], [1.9, 0]] } : {}) }), [id, level, run]);
    await writeFile(file, Buffer.from(r.url.split(',')[1], 'base64')); execFileSync('convert', [file, '-font', 'DejaVu-Sans', '-pointsize', '13', '-gravity', 'SouthWest', '-annotate', '+5+4', `${level ? '' : id + ' '}${r.triangles}`, file]); files[n] = file;
  }
}));
await b.close(); server.close(); execFileSync('montage', [...files, '-tile', '6x', '-geometry', '+1+1', '-background', '#fff', '-quality', '90', process.argv[3]]); await rm(work, { recursive: true });
