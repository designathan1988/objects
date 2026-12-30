// The desk: one browser that stays warm and draws for everybody, in turn, so that nobody starts a browser, waits for a lock or asks again.
// Usage: node tools/desk.mjs          tools/make.py starts it by itself; it goes home after 30 minutes without work.
// POST /draw  [{ id, values, o, out }]  (values: a list of things = one picture of them together, as `photographer.group`)  o: as `photographer.object` in studio/js/shots.js. Answers when all are drawn. Recipes and materials are read anew
// for each request, so a picture is never of yesterday's recipe.
import { createServer } from 'node:http';
import { mkdir, writeFile, rm, stat } from 'node:fs/promises';
import { dirname, join } from 'node:path';
import { tmpdir } from 'node:os';
import { serve, browser } from './shoot.mjs';
const NOTE = join(tmpdir(), 'city_desk.json'), HOME = 30 * 60e3, PAGES = +(process.env.PAGES ?? 2), [files, url] = await serve(), b = await browser(), pages = [], waiting = []; let last = Date.now(), round = 0;
const open = async () => { const p = await b.newPage(); p.faults = []; let broken; const fails = new Promise((_, no) => { broken = no }); fails.catch(() => 0); p.on('pageerror', e => { p.faults.push(e.message); broken(e) }); p.on('console', m => { if (m.type() === 'error') p.faults.push(m.text().slice(0, 400)) }); await p.goto(`${url}/studio/shots.html`); try { await Promise.race([p.waitForFunction('window.ready', null, { timeout: 60000 }), fails]) } catch (e) { await p.close(); throw e } p.round = 0; p.stamp = await stamp(); return p };
/** When the page itself or the materials change, the page is opened again. */
const stamp = async () => Math.max(...await Promise.all(['objects/materials.json', 'recipe.js', ...['shots', 'stage', 'materials', 'view', 'mesh', 'wear', 'run', 'refine', 'world', 'scenes'].map(n => `studio/js/${n}.js`), 'addons/objects/shaders/surface.gdshaderinc'].map(async f => (await stat(new URL(`../${f}`, import.meta.url))).mtimeMs)));
for (let k = 0; k < PAGES; k++) pages.push(null);
/** The page takes work until there is none. */
async function work(k) {
  while (waiting.length) {
    const j = waiting.shift(); last = Date.now(); let p;
    try {
      if (pages[k] && !pages[k].isClosed() && pages[k].stamp !== await stamp()) await pages[k].close(); if (!pages[k] || pages[k].isClosed()) pages[k] = await open(); p = pages[k]; p.faults.length = 0;
      const r = await p.evaluate(async ([id, values, o, fresh]) => { const { library, object, group } = window.photographer; if (fresh) { library.recipes.clear(); library.files.clear(); library.index = await (await fetch(new URL('../objects/index.json', location.href))).json() } return Array.isArray(values) ? group(values, o) : object(id, values, o) }, [j.id, j.values ?? {}, j.o ?? {}, p.round !== j.round]);
      p.round = j.round; await mkdir(dirname(j.out), { recursive: true }); await writeFile(j.out, Buffer.from(r.url.split(',')[1], 'base64')); j.done({ id: j.id, out: j.out, triangles: r.triangles, parts: r.parts, seconds: +((Date.now() - last) / 1000).toFixed(1), ...(p.faults.length ? { fault: p.faults[0] } : {}) });
    } catch (e) { j.done({ id: j.id, out: j.out, fault: e.message.split('\n')[0] }); await p?.close().catch(() => 0) } // a page that failed is not trusted again
  }
  busy[k] = false;
}
const busy = pages.map(() => false), rouse = () => pages.forEach((_, k) => { if (!busy[k] && waiting.length) { busy[k] = true; work(k) } });
const desk = createServer(async (q, a) => { if (q.url === '/go') { a.end('bye'); return stop() } let body = ''; for await (const c of q) body += c; const mine = ++round, told = await Promise.all((q.url === '/draw' ? JSON.parse(body) : []).map(j => new Promise(done => { waiting.push({ ...j, round: mine, done }); rouse() }))); a.writeHead(200, { 'content-type': 'application/json' }); a.end(JSON.stringify(told)) });
desk.requestTimeout = 0; desk.listen(0, '127.0.0.1', () => writeFile(NOTE, JSON.stringify({ port: desk.address().port, pid: process.pid })));
async function stop() { await rm(NOTE, { force: true }); await b.close(); files.close(); process.exit(0) }
setInterval(() => { if (Date.now() - last > HOME && !waiting.length) stop() }, 60e3); process.on('SIGTERM', stop);
