// Categories and search.
import { tools } from './lib.mjs';
export default async ({ page }) => { const t = tools(page), n = () => page.locator('.card').count(); await page.waitForTimeout(500);
  const all = await n(); await page.selectOption('#kind', 'city'); const city = await n(); await page.selectOption('#kind', 'build.doors'); const doors = await n(); await page.fill('#search', 'vidro'); const glass = await n(); await page.selectOption('#kind', ''); const every = await n(); await page.fill('#search', '');
  t.log('cards', { all, city, doors, glass, every }); t.check('the list follows its category', doors === await t.get(() => studio.library.index.objects.filter(o => o.group === 'build.doors').length) && city < all && glass < doors && every > glass && await n() === all);
  const ms = await page.evaluate(() => { const s = document.getElementById('search'), t = performance.now(); for (const w of ['m', 'me', 'mes', 'mesa', '']) { s.value = w; s.oninput() } document.body.offsetHeight; return (performance.now() - t) / 5 }); t.log('ms for each letter typed', +ms.toFixed(1)); };
