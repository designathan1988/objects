// One object, one large picture: what it is judged by. Usage: node tools/look.mjs id[,id] [folder] [back] [open] [below] [level=2] [w=2.4,h=1]
// Writes <folder>/<id>.png, 1400 x 1050. A sheet shows that a group belongs together; a fault is seen only here.
import { mkdir, readdir, readFile, writeFile } from 'node:fs/promises';
import { serve, browser } from './shoot.mjs';
const [ids, folder = 'sheets/work/look', ...how] = process.argv.slice(2), index = JSON.parse(await readFile(new URL('../objects/index.json', import.meta.url))).objects, looks = {}, places = new URL('families/looks/', import.meta.url); await mkdir(folder, { recursive: true });
for (const f of ['../looks.json', ...await readdir(places)]) if (f.endsWith('.json')) Object.assign(looks, JSON.parse(await readFile(new URL(f, places))));
const values = Object.fromEntries(how.filter(h => h.includes('=') && !h.startsWith('level=')).flatMap(h => h.split(',')).map(h => { const [k, v] = h.split('='); return [k, v === 'true' ? true : v === 'false' ? false : Number.isFinite(+v) ? +v : v] })), level = +(how.find(h => h.startsWith('level='))?.slice(6) ?? 0);
const [server, url] = await serve(), b = await browser(), page = await b.newPage(); page.on('pageerror', e => console.log(e.message)); await page.goto(`${url}/studio/shots.html`); await page.waitForFunction('window.ready', null, { timeout: 60000 });
for (const id of ids.split(',')) {
  const o = index.find(o => o.id === id); if (!o) { console.log(`${id}: not in the index`); continue } const recipe = JSON.parse(await readFile(new URL(`../${o.path}`, import.meta.url))), shot = looks[id]?.shot ?? {}, open = how.includes('open') ? Object.fromEntries((recipe.moving ?? []).map(m => [m.id, m.loop ? 0.12 : 0.8])) : shot.open;
  const r = await page.evaluate(([id, v, a]) => window.photographer.object(id, v, a), [id, { ...looks[id]?.values, ...values }, { width: 1400, height: 1050, samples: 20, azimuth: 34, raise: 18, margin: 1.06, seed: 3, ...shot, ...(open ? { open } : {}), level, ...(how.includes('back') ? { azimuth: (shot.azimuth ?? 34) + 180 } : {}), ...(how.includes('below') ? { raise: -20 } : {}) }]);
  const file = `${folder}/${id}${how.map(h => `_${h.replace(/[^a-z0-9]+/gi, '')}`).join('')}.png`; await writeFile(file, Buffer.from(r.url.split(',')[1], 'base64')); console.log(file, r.triangles);
}
await b.close(); server.close();
