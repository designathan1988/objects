// Photographs. Usage: node tools/shoot.mjs jobs.json      jobs: [{ call, args, out }], run in one browser, without a graphics card.
import { createServer } from 'node:http';
import { readFile, writeFile, mkdir } from 'node:fs/promises';
import { dirname, extname, join, normalize } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';

const ROOT = dirname(dirname(fileURLToPath(import.meta.url))), TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.css': 'text/css', '.png': 'image/png', '.jpg': 'image/jpeg', '.woff2': 'font/woff2' };
export function serve(port = 0) { return new Promise(done => { const s = createServer(async (q, a) => { try { const path = normalize(decodeURIComponent(new URL(q.url, 'http://x').pathname)); const data = await readFile(join(ROOT, path)); a.writeHead(200, { 'content-type': TYPES[extname(path)] ?? 'application/octet-stream', 'cache-control': 'no-store' }); a.end(data) } catch { a.writeHead(404); a.end() } }).listen(port, () => done([s, `http://localhost:${s.address().port}`])) }) }
/** From this project or a folder above it, from the folder named in PLAYWRIGHT, or from where a cloud machine keeps it. */
function playwright() { for (const at of [import.meta.url, process.env.PLAYWRIGHT, '/opt/node-tools/node_modules/']) try { if (at) return createRequire(at)('playwright') } catch { /* not there: the next place */ } throw new Error('Playwright is missing: npm install playwright && npx playwright install chromium') }
export async function browser(options = {}) { const { chromium } = playwright(); return chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'], ...options }) }
if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const jobs = JSON.parse(await readFile(process.argv[2], 'utf8')), [server, url] = await serve(), b = await browser(), page = await b.newPage({ viewport: { width: 800, height: 600 } }); page.on('console', m => { if (['error', 'warning'].includes(m.type()) && !/GPU stall|GL Driver/.test(m.text())) console.log(`[${m.type()}] ${m.text().slice(0, 900)}`) }); page.on('pageerror', e => console.log('[page]', e.stack?.slice(0, 900)));
  await page.goto(`${url}/studio/shots.html`); await page.waitForFunction('window.ready', null, { timeout: 120000 });
  for (const j of jobs) { const t = Date.now(), r = await page.evaluate(([call, args]) => window.photographer[call](...args), [j.call, j.args]); await mkdir(dirname(j.out), { recursive: true }); await writeFile(j.out, Buffer.from(r.url.split(',')[1], 'base64')); console.log(j.out.split('/').pop(), `${((Date.now() - t) / 1000).toFixed(1)} s`, JSON.stringify(r.triangles ?? ''), r.parts ?? '') }
  await b.close(); server.close();
}
