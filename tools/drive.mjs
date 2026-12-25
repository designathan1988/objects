// Opens the studio page as a person would and takes pictures of it. Usage: node tools/drive.mjs steps.mjs   (steps export default async ({ page, shot }) => ..., and may export `expected`, a pattern of messages that are meant to come)
import { resolve } from 'node:path';
import { serve, browser } from './shoot.mjs';
const [server, url] = await serve(), b = await browser(), { default: steps, expected } = await import(resolve(process.argv[2])), wide = +(process.env.WIDE ?? 1440), high = +(process.env.HIGH ?? 860), page = await b.newPage({ viewport: { width: wide, height: high }, hasTouch: wide < 700 }); let faults = 0;
page.on('console', m => { if (['error', 'warning'].includes(m.type()) && !/GPU stall|GL Driver|fonts\.g|ERR_|net::/.test(m.text()) && !expected?.test(m.text())) { faults++; console.log(`[${m.type()}] ${m.text().slice(0, 700)}`) } }); page.on('pageerror', e => { faults++; console.log('[page]', e.stack?.slice(0, 900)) });
await page.goto(`${url}${process.env.PAGE ?? "/studio/index.html"}`); await page.waitForFunction('window.studio', null, { timeout: 60000 });
if (!process.env.FINE) await page.evaluate(() => { const { stage, app, size } = window.studio; stage.goal = 0; stage.quality = 0; app.sharp = 0.35; size() }); // no graphics card here: draw little, test much
try { await steps({ page, shot: async (path, wait = 1200) => { await page.waitForTimeout(wait); await page.screenshot({ path }) } }) } finally { await b.close(); server.close(); console.log(faults ? `${faults} faults on the page` : 'no fault on the page'); if (faults) process.exitCode = 1 }
