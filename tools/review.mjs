// Every object as it looks now, to be judged one by one: 768 pixels, few samples, the side its catalogue picture shows. Skips what was drawn after its recipe last changed.
// Usage: node tools/review.mjs <file with ids, a line each, in the order wanted> [pages]     writes sheets/work/now/<id>.jpg and, against the catalogue's picture, sheets/work/now/<id>.json: how far outline and colour have moved
import { mkdir, readdir, readFile, stat, writeFile } from 'node:fs/promises'; import { existsSync } from 'node:fs'; import { serve, browser } from './shoot.mjs';
const HERE = new URL('..', import.meta.url), at = p => new URL(p, HERE), read = async p => JSON.parse(await readFile(at(p))), index = new Map((await read('objects/index.json')).objects.map(o => [o.id, o])), looks = {}, places = 'tools/families/looks/'; for (const f of ['tools/families/looks.json', ...(await readdir(at(places))).filter(f => f.endsWith('.json')).map(f => places + f)]) Object.assign(looks, await read(f));
const running = await read('tools/pictures_running.json'), ids = (await readFile(process.argv[2], 'utf8')).split(/\s+/).filter(i => index.has(i)), pages = +(process.argv[3] ?? 2), OUT = at('sheets/work/now/'); await mkdir(OUT, { recursive: true });
const age = async f => existsSync(f) ? (await stat(f)).mtimeMs : 0, todo = []; for (const id of ids) if (await age(new URL(`${id}.jpg`, OUT)) < await age(at(index.get(id).path))) todo.push(id);
const [files, url] = await serve(), b = await browser(); let done = 0; const start = Date.now();
const job = o => { const { azimuth, raise } = looks[o.id]?.shot ?? {}, more = { azimuth: 36, raise: 22 }; if (azimuth !== undefined && Math.abs(((azimuth - 36 + 540) % 360) - 180) > 50) more.azimuth = azimuth; if (raise < 0 || raise > 34) more.raise = raise; if (/^ceiling_/.test(o.id)) more.raise = -18; if (o.place === 'run') more.path = looks[o.id]?.path ?? [[-1.9, 0], [1.9, 0]]; if (running[o.id]) more.open = running[o.id]; return more };
await Promise.all(Array.from({ length: pages }, async () => {
  let page = null; const open = async () => { page = await b.newPage(); await page.goto(`${url}/studio/shots.html`); await page.waitForFunction('window.ready', null, { timeout: 60000 }) }; await open(); let since = 0;
  while (todo.length) {
    const id = todo.shift(); if (++since > 60) { await page.close(); await open(); since = 1 }
    try {
      const r = await page.evaluate(async ([id, more]) => {
        const { object } = window.photographer, t = performance.now(), got = await object(id, {}, { width: 768, height: 768, clear: true, samples: 5, fov: 20, margin: 1.05, ...more }), load = src => new Promise((yes, no) => { const i = new Image(); i.onload = () => yes(i); i.onerror = no; i.src = src }), im = await load(got.url), c = document.createElement('canvas'); c.width = c.height = 768; const g = c.getContext('2d'); g.fillStyle = '#c9ccca'; g.fillRect(0, 0, 768, 768); g.drawImage(im, 0, 0); const jpg = c.toDataURL('image/jpeg', 0.9); let moved = null;
        try { const was = await load(new URL(`../objects/pictures/${id}.png`, location.href).href), n = 96, small = i => { const q = document.createElement('canvas'); q.width = q.height = n; const h = q.getContext('2d'); h.drawImage(i, 0, 0, n, n); return h.getImageData(0, 0, n, n).data }, A = small(was), B = small(im); let both = 0, any = 0, tone = 0; for (let k = 0; k < A.length; k += 4) { const a = A[k + 3] > 100, z = B[k + 3] > 100; any += a || z; if (a && z) { both++; tone += (Math.abs(A[k] - B[k]) + Math.abs(A[k + 1] - B[k + 1]) + Math.abs(A[k + 2] - B[k + 2])) / 3 } } moved = { outline: +(1 - both / Math.max(1, any)).toFixed(3), colour: +(tone / Math.max(1, both)).toFixed(1) } } catch { }
        return { jpg, moved, triangles: got.triangles, ms: Math.round(performance.now() - t) };
      }, [id, job(index.get(id))]);
      await writeFile(new URL(`${id}.jpg`, OUT), Buffer.from(r.jpg.split(',')[1], 'base64')); await writeFile(new URL(`${id}.json`, OUT), JSON.stringify({ moved: r.moved, triangles: r.triangles, ms: r.ms }));
    } catch (e) { console.log(id, e.message.split('\n')[0]); await page.close().catch(() => 0); await open() }
    if (++done % 20 === 0) console.log(`${done} drawn, ${todo.length} to go, ${Math.round((Date.now() - start) / 1000)} s`);
  }
}));
console.log(`${done} drawn in ${Math.round((Date.now() - start) / 1000)} s`); await b.close(); files.close(); process.exit(0);
