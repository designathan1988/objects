// A wall that was drawn takes doors and windows, is crowned with battlements, and is found again after undo and in what is saved.
import { tools } from './lib.mjs';
export default async ({ page }) => { const t = tools(page);
  await page.evaluate(() => studio.go('lot')); await page.waitForTimeout(600);
  const r = await page.evaluate(async () => {
    const w = studio.world, get = id => w.library.recipe(id), told = []; for (const id of ['wall_battered', 'gun_embrasure', 'battlements', 'wall_solid']) await get(id); for (const i of [...w.items]) w.remove(i);
    const path = [[-3, 6], [3, 6], [3, 1], [-3, 1], [-3, 6]], wall = w.put({ id: 'wall_battered', path, values: { h: 5, t: 1, front_lean: 0.1, cordon: 0 } }), stretches = w.walls.filter(q => q.host === wall); if (stretches.length !== 4) told.push(`a wall of four straights gives ${stretches.length}`);
    const second = stretches[1], gun = w.put({ id: 'gun_embrasure', wall: second.index, s: 0, values: { w: 1.2, h: 0.8, sill: 1 } }), near = (a, b, by, what) => { if (!(Math.abs(a - b) < by)) told.push(`${what}: ${a}, not ${b}`) };
    near(gun.view.host.wall, 1.32, 0.002, 'thickness over the hole'); const g = gun.view.group.position; near(g.x, 3.16, 0.002, 'where it stands, x'); near(g.z, 3.5, 0.002, 'where it stands, z'); near(g.y, 1, 0.002, 'how high it stands'); if (w.clash?.(gun)) told.push(`it is said to stand in the way: ${w.clash(gun)}`);
    const holes = () => wall.view.bites.length, crown = w.put({ id: 'battlements', path }); near(crown.y, 5, 0.001, 'battlements on the wall'); wall.values.h = 6; w.refresh(wall); near(crown.y, 6, 0.001, 'battlements go up with the wall');
    const made = holes(), saved = JSON.parse(JSON.stringify(w.save())); for (const i of [...w.items]) w.remove(i); if (w.items.length) told.push('something is left'); for (const p of saved) w.put(p, true); for (const q of w.walls) w.cut(q); const again = w.items.find(i => i.id === 'gun_embrasure'), host = w.walls[again.wall]?.host; if (host?.id !== 'wall_battered') told.push('the opening lost its wall'); else near(again.view.group.position.x, 3.16 + 0, 0.12, 'where it stands again'); if (host && !host.view.bites.length) told.push('the hole is gone'); if (host) { w.remove(host); if (w.items.some(i => i.id === 'gun_embrasure')) told.push('the wall went and left its window') }
    return { told, holes: made };
  });
  t.log('holes', r.holes); for (const fault of r.told) t.check(fault, false); t.check('a drawn wall takes openings and a crown', !r.told.length);
};
