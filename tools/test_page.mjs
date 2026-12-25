// Drives the studio page through its tests, two at a time. Usage: node tools/test_page.mjs [room,copies,...]   PAGE=/dist/page/index.html for the packed page
import { spawn } from 'node:child_process';
import { readdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
const here = fileURLToPath(new URL('.', import.meta.url)), names = process.argv[2]?.split(',') ?? readdirSync(`${here}page_tests`).filter(f => f !== 'lib.mjs' && f !== 'placing.mjs').map(f => f.replace('.mjs', '')); let next = 0, bad = 0; // placing.mjs takes minutes: it is asked for by name
const run = name => new Promise(done => { let said = ''; const c = spawn(process.execPath, [`${here}drive.mjs`, `${here}page_tests/${name}.mjs`]); c.stdout.on('data', d => said += d); c.stderr.on('data', d => said += d); c.on('close', code => { const held = said.split('\n').filter(l => l.startsWith('ok')).length; if (code) bad++; console.log(`${name}: ${held} hold${code ? '\n' + said.split('\n').filter(l => !l.startsWith('ok')).join('\n') : ''}`); done() }) });
await Promise.all([0, 1].map(async () => { while (next < names.length) await run(names[next++]) }));
console.log(bad ? `${bad} of ${names.length} with a fault` : `${names.length} tests, no fault`); process.exitCode = bad ? 1 : 0;
