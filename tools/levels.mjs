// Holds the three distances against each other: the same outline and the same tone near, medium and far. Usage: node tools/levels.mjs [part of the work, of how many] [id,id]
// Prints, worst first, what share of the outline differs and how far the tone moves; writes sheets/work/levels_<part>.json.
import { readFile, writeFile } from 'node:fs/promises';
import { serve, browser } from './shoot.mjs';
const [part = 0, of = 1, only] = [+(process.argv[2] ?? 0), +(process.argv[3] ?? 1), process.argv[4]?.split(',')], index = JSON.parse(await readFile(new URL('../objects/index.json', import.meta.url))), list = index.objects.filter((o, k) => only ? only.includes(o.id) : k % of === part), [server, url] = await serve(), b = await browser(), out = []; let next = 0;
await Promise.all([0, 1].map(async () => {
  const page = await b.newPage(); page.on('pageerror', e => console.log(e.message)); await page.goto(`${url}/studio/shots.html`); await page.waitForFunction('window.ready', null, { timeout: 60000 });
  while (next < list.length) {
    const o = list[next++], told = await page.evaluate(async ({ id, run }) => {
      const side = 112, seen = []; for (const level of [0, 1, 2]) { const r = await window.photographer.object(id, {}, { width: side, height: side, clear: true, samples: 6, azimuth: 36, raise: 20, margin: 1.05, level, ...(run ? { path: [[-1.9, 0], [1.9, 0]] } : {}) }), im = new Image(); im.src = r.url; await im.decode(); const c = document.createElement('canvas'); c.width = c.height = side; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(im, 0, 0); seen.push(g.getImageData(0, 0, side, side).data) }
      const near = seen[0], tone = d => { let s = [0, 0, 0], n = 0; for (let k = 0; k < d.length; k += 4) if (d[k + 3] > 127) { n++; for (let w = 0; w < 3; w++) s[w] += d[k + w] } return s.map(v => v / Math.max(n, 1)) };
      return [1, 2].map(level => { const d = seen[level]; let both = 0, either = 0; for (let k = 3; k < d.length; k += 4) { const a = near[k] > 127, c = d[k] > 127; both += a && c; either += a || c } const A = tone(near), B = tone(d); return { outline: +(1 - both / Math.max(either, 1)).toFixed(3), tone: +Math.hypot(...A.map((v, w) => v - B[w])).toFixed(1) } });
    }, { id: o.id, run: o.place === 'run' }).catch(e => (console.log(o.id, e.message.split('\n')[0]), null)); if (told) out.push({ id: o.id, medium: told[0], far: told[1] });
  }
}));
await b.close(); server.close(); await writeFile(new URL(`../sheets/work/levels_${part}.json`, import.meta.url), JSON.stringify(out));
const bad = o => Math.max(o.medium.outline * 1.6, o.far.outline, o.medium.tone / 60, o.far.tone / 90); out.sort((a, b) => bad(b) - bad(a)); for (const o of out.slice(0, 25)) console.log(o.id.padEnd(24), 'medium', o.medium.outline, o.medium.tone, ' far', o.far.outline, o.far.tone); console.log(out.length, 'objects compared');
