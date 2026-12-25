// The roadway is ground too, and past the edge of the ground a thing is shown in red rather than not at all.
import { tools } from './lib.mjs';
export default async ({ page }) => { const t = tools(page);
  await page.evaluate(() => studio.go('street')); await page.waitForTimeout(600); const n = await page.evaluate(() => studio.world.items.length); await page.evaluate(() => document.querySelector('[data-object="street_planter"]').click()); await page.waitForFunction(() => studio.app.placing);
  const over = async (...p) => { await page.mouse.move(...await t.at(...p), { steps: 3 }); await page.waitForTimeout(300); return page.evaluate(() => { const p = studio.app.placing; return { why: p.why, y: p.item?.y ?? null } }) };
  const past = await over(2, 0, 11.4); t.check('past the edge it is shown, and why it will not stay', past.why === 'floor' && past.y !== null);
  const road = await over(2, -0.13, 5); t.check('on the roadway there is room', road.why === null && road.y === -0.13);
  await page.mouse.click(...await t.at(2, -0.13, 5)); await page.waitForTimeout(300); t.check('and after the click it is in the scene', await page.evaluate(() => studio.world.items.length) === n + 1);
};
