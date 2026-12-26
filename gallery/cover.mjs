// The opening picture of the catalogue: the studio's street, with more of the catalogue in it (cover.json).
// Usage: node gallery/cover.mjs out.png 2000 940 16      then save it as gallery/cover.jpg
import { writeFile, readFile } from 'node:fs/promises';
import { serve, browser } from '../tools/shoot.mjs';
const [out, W, H, samples, mood = 'night'] = [process.argv[2], +process.argv[3], +process.argv[4], +process.argv[5], process.argv[6]], extra = JSON.parse(await readFile(new URL('./cover.json', import.meta.url)));
const [s, u] = await serve(), b = await browser(), p = await b.newPage(); p.on('pageerror', e => console.log(e.message)); p.on('console', m => m.type() === 'error' && console.log(m.text())); await p.goto(`${u}/studio/shots.html`); await p.waitForFunction('window.ready');
const t = Date.now(), r = await p.evaluate(async ([x, o]) => { const { SCENES } = await import('./js/scenes.js'), items = [...SCENES.street().items.filter(i => !x.without.includes(i.id)), ...x.items]; return window.photographer.scene('street', { ...o, items, camera: x.camera }) }, [extra, { width: W, height: H, samples, mood }]);
await writeFile(out, Buffer.from(r.url.split(',')[1], 'base64')); console.log((Date.now() - t) / 1000, 's', r.triangles, r.parts); await b.close(); s.close();
