// The 512 x 512 pictures of the list: same light, same camera, nothing behind. Usage: node tools/pictures.mjs [id ...] (all without an id), or --missing
import { existsSync } from 'node:fs';
import { readFile, writeFile } from 'node:fs/promises';
import { serve, browser } from './shoot.mjs';
const index = JSON.parse(await readFile(new URL('../objects/index.json', import.meta.url))), args = process.argv.slice(2), missing = args[0] === '--missing', want = missing ? [] : args, list = index.objects.filter(o => missing ? !existsSync(new URL(`../objects/pictures/${o.id}.png`, import.meta.url)) : !want.length || want.includes(o.id)), [server, url] = await serve(), b = await browser();
const LOOKS = { bookshelf: { seed: 5 } }, RUN = { path: [[-1.9, 0], [1.9, 0]] }; // a run is shown as one stretch
const CEILING = { raise: -18 };
await Promise.all([0, 1, 2, 3].map(async k => { const mine = list.filter((_, n) => n % 4 === k); if (!mine.length) return; const page = await b.newPage(); page.on('pageerror', e => console.log(e.message)); await page.goto(`${url}/studio/shots.html`); await page.waitForFunction('window.ready', null, { timeout: 60000 }); for (const o of mine) { const r = await page.evaluate(([id, more]) => window.photographer.object(id, {}, { width: 512, height: 512, clear: true, samples: 72, azimuth: 36, raise: 22, fov: 20, margin: 1.05, ...more }), [o.id, { ...(o.place === 'run' ? RUN : {}), ...(/^ceiling_/.test(o.id) ? CEILING : {}), ...LOOKS[o.id] }]); await writeFile(new URL(`../objects/pictures/${o.id}.png`, import.meta.url), Buffer.from(r.url.split(',')[1], 'base64')); console.log(o.id) } }));
await b.close(); server.close();
