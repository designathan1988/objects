// Scenes and objects asked for faster than the network brings them, and a network that fails.
import { tools } from './lib.mjs';
export const expected = /Failed to fetch/;
export default async ({ page }) => {
  const { check, get } = tools(page), wait = {}, stands = () => get(() => ({ place: studio.world.place, app: studio.app.place, ids: studio.world.items.map(i => i.id), saved: Object.keys(studio.app.saved), says: document.getElementById('say').textContent })), click = what => page.evaluate(what => document.querySelector(what).click(), what);
  const file = await get(() => Object.fromEntries(studio.library.index.objects.map(o => [o.id, o.path.split('#')[0]]))), hold = (id, ms) => { wait[file[id]] = ms }; // the packed page brings a whole group in one file
  await page.route(url => /objects\/(objects|recipes)\//.test(url.pathname), async r => { const ms = Object.entries(wait).find(([f]) => r.request().url().endsWith(f))?.[1] ?? 150; if (ms === Infinity) return r.abort(); await new Promise(f => setTimeout(f, ms)); await r.continue() });
  hold('newsstand', 3000); await click('[data-place="street"]'); await page.waitForTimeout(100); await click('[data-place="room"]'); await page.waitForFunction(() => studio.world.place === 'room', null, { timeout: 60000 }); await page.waitForTimeout(3500); let s = await stands();
  check('the last scene asked for is the one shown', s.place === 'room' && s.app === 'room' && s.ids.includes('armchair')); check('nothing is kept under a wrong name', !s.saved.includes('street') && !s.saved.includes('room'));
  await click('[data-place="object"]'); await page.waitForFunction(() => studio.world.place === 'object', null, { timeout: 60000 }); hold('bed', 2500); await click('[data-object="bed"]'); await page.waitForTimeout(100); await click('[data-object="toilet"]'); await page.waitForTimeout(4000); s = await stands(); check('and the last object', s.ids.join() === 'toilet');
  const far = await get(() => studio.library.index.objects.find(o => o.group.startsWith('interior.') && o.id !== 'bed' && !studio.library.files.has(o.path.split('#')[0])).id); hold(far, Infinity); await click(`[data-object="${far}"]`); // one whose file is not here yet: a packed file brings many
  await page.waitForTimeout(1500); s = await stands(); check('without a network it says so and stays where it was', s.ids.join() === 'toilet' && /internet/.test(s.says));
  hold(far, 0); await click(`[data-object="${far}"]`); await page.waitForFunction(id => studio.world.items[0]?.id === id, far, { timeout: 20000 }).catch(() => {}); check('and comes when the network is back', (await stands()).ids.join() === far);
};
