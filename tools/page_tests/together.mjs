// What runs with another thing has no button of its own, and starts and stops with it; a lamp goes with what it rides on.
import { tools } from './lib.mjs';
export default async ({ page }) => { const { get, check } = tools(page), shares = () => get(() => ({ ...studio.app.chosen.shares })), one = async id => { await page.evaluate(id => studio.go('object', id), id); await page.waitForFunction(id => studio.app.chosen?.id === id, id) };
  for (const [id, lead, rider] of [['ferris_wheel', 'wheel', 'cabins'], ['carousel', 'deck', 'horse']]) {
    await one(id); check(`${id}: one button for both`, await page.getByRole('button', { name: 'Ligar' }).count() === 1);
    await page.getByRole('button', { name: 'Ligar' }).click(); await page.waitForTimeout(900); const now = await shares(); check(`${id}: both run`, now[lead] > 0 && now[rider] > 0); if (id === 'ferris_wheel') check('the cabins keep to their places on the wheel', Math.abs(now.wheel - now.cabins) < 1e-9);
    await page.getByRole('button', { name: 'Parar' }).click(); await page.waitForFunction(() => !studio.app.moving.size, null, { timeout: 40000 }); const rest = await shares(); check(`${id}: both run down to where they began`, rest[lead] === 0 && rest[rider] === 0) }
  await one('desk_lamp'); await page.getByText('Luz acesa').click(); await page.waitForTimeout(200); const spot = () => get(() => studio.app.chosen.view.lamps[0].position.toArray()), was = await spot();
  await page.evaluate(() => { const r = document.getElementById('m-turn_'); r.value = 1; r.dispatchEvent(new Event('input')); r.dispatchEvent(new Event('change')) }); await page.waitForTimeout(200); const is = await spot(); check('the light turns with the lamp', Math.hypot(...is.map((v, k) => v - was[k])) > 0.05);
};
