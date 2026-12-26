// How low what moves on a ride comes while it runs: the lowest point of every moving thing over the ground, at rest and over the whole run. Usage: node tools/low.mjs [id ...]
import { readFile } from 'node:fs/promises'; import { serve, browser } from './shoot.mjs';
const index = JSON.parse(await readFile(new URL('../objects/index.json', import.meta.url))), want = process.argv.slice(2), ids = index.objects.filter(o => want.length ? want.includes(o.id) : o.group === 'city.rides').map(o => o.id);
const [server, url] = await serve(), b = await browser(), page = await b.newPage(); page.on('pageerror', e => console.log(e.message)); await page.goto(`${url}/studio/shots.html`); await page.waitForFunction('window.ready');
for (const id of ids) {
  const out = await page.evaluate(async id => {
    const { ObjectView } = await import('./js/view.js'), lib = window.photographer.library;
    const r = await lib.recipe(id), v = new ObjectView(lib).setup(r, {}, 0), all = v.model.details.moving, T = v.group.position.constructor, q = new T(); const low = {};
    const measure = key => { v.pose(); v.group.updateMatrixWorld(true); for (const m of v.meshes) { const who = m.userData.moves; if (!who) continue; const G = m.geometry, g = G.attributes.position, ix = G.index, from = G.drawRange.start, to = Math.min(from + G.drawRange.count, ix ? ix.count : g.count); let y = 99; const e = m.matrixWorld.elements; for (let q = from; q < to; q++) { const k = ix ? ix.getX(q) : q; const h = e[1] * g.getX(k) + e[5] * g.getY(k) + e[9] * g.getZ(k) + e[13]; if (h < y) y = h } const n = who; (low[n] ??= {})[key] = Math.min(low[n][key] ?? 99, y) } };
    measure('rest'); const led = new Set(all.filter(m => m.with).map(m => m.id)), loops = all.filter(m => m.loop); for (let k = 0; k < 24; k++) { for (const m of all) if (m.loop) v.shares[m.id] = (k / 24 * (loops[0].seconds / m.seconds)) % 1; else if (led.has(m.id)) v.shares[m.id] = 1; measure('run') } return { low };
  }, id).catch(e => ({ fault: e.message.slice(0, 200) }));
  console.log(id.padEnd(22), out.fault ?? Object.entries(out.low).filter(([, v]) => v.run !== v.rest).map(([k, v]) => `${k} ${v.rest.toFixed(2)} > ${v.run.toFixed(2)}`).join('   '));
}
await b.close(); server.close();
