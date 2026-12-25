// Writes places.json: the four places of the studio (studio/js/scenes.js) as plain data, so that nobody copies them by hand.
// Run it again after scenes.js has changed: node demo/from_studio.mjs
import { writeFileSync } from 'node:fs';
import { SCENES } from '../studio/js/scenes.js';

const TAKEN = ['title', 'cutaway', 'skirt', 'ceiling', 'ground', 'fill', 'cameras', 'floors', 'grass', 'bare', 'rooms', 'walls', 'items', 'parts'];
const round = x => typeof x === 'number' ? +x.toFixed(5) : Array.isArray(x) ? x.map(round) : x && typeof x === 'object' ? Object.fromEntries(Object.entries(x).filter(([, v]) => v !== null && v !== undefined).map(([k, v]) => [k, round(v)])) : x;
const lines = list => `[\n   ${list.map(x => JSON.stringify(x)).join(',\n   ')}\n  ]`; // one thing a line, so that a change can be read
const scenes = Object.entries(SCENES).filter(([name]) => name !== 'free'); // bare ground is the studio's own
const places = scenes.map(([name, make]) => { const s = round(make()); return ` "${name}": {\n${TAKEN.filter(k => s[k] !== undefined).map(k => `  "${k}": ${['rooms', 'walls', 'items', 'parts'].includes(k) ? lines(s[k]) : JSON.stringify(s[k])}`).join(',\n')}\n }` });
writeFileSync(new URL('places.json', import.meta.url), `{\n "made_by": "node demo/from_studio.mjs, of studio/js/scenes.js",\n${places.join(',\n')}\n}\n`);
console.log('demo/places.json:', scenes.map(([name, make]) => `${name} ${make().items.length} objects`).join(', '));
