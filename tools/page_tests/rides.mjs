// A fairground ride has one button for its whole run: what rises, leans or flies goes with what turns, and all is at rest again when it has stopped.
import { tools } from './lib.mjs';
export default async ({ page }) => { const { get, check } = tools(page), shares = () => get(() => ({ ...studio.app.chosen.shares })), pose = () => get(() => { const v = studio.app.chosen.view; v.group.updateMatrixWorld(true); return v.meshes.map(m => m.matrixWorld.elements.slice(12, 15).map(x => Math.round(x * 1000) / 1000)).flat() });
  for (const id of ['chair_swing', 'enterprise', 'drop_tower']) {
    await page.evaluate(id => studio.go('object', id), id); await page.waitForFunction(id => studio.app.chosen?.id === id, id); const button = page.getByRole('button', { name: 'Ligar' });
    check(`${id}: one button for the whole ride`, await button.count() === 1); const with_ = await get(() => [...new Set(studio.app.chosen.view.model.details.moving.filter(m => m.with).map(m => m.id))]), was = await pose();
    await button.click(); await page.waitForTimeout(2500); const now = await shares(); check(`${id}: all that belongs to it runs`, with_.every(k => now[k] > 0)); check(`${id}: it has moved`, JSON.stringify(await pose()) !== JSON.stringify(was));
    await page.getByRole('button', { name: 'Parar' }).click(); await page.waitForFunction(() => !studio.app.moving.size, null, { timeout: 40000 }); const rest = await shares(); check(`${id}: all is down and still`, Object.values(rest).every(v => v === 0)); check(`${id}: it stands as it stood`, JSON.stringify(await pose()) === JSON.stringify(was)) }
};
