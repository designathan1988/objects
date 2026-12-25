// recipe.py in JavaScript: the same recipe, the same numbers (reference/golden.json; run `node recipe.js` to compare). No library.
export const SHAPES = { box: 3, cyl: 3, ball: 1, puff: 3, prism: 1, lathe: 0, tube: 0, sheet: 1, card: 2 };
const TOKEN = /\s*(?:(\d+\.?\d*(?:[eE][-+]?\d+)?|\.\d+)|([A-Za-z_]\w*)|(<=|>=|==|!=|&&|\|\||[-+*/%()<>!?:,]))/y, RAD = Math.PI / 180, MOST_COPIES = 512;

export function hashed(seed, k) {
  let h = Math.imul(seed, 73856093) ^ Math.imul(k, 19349663);
  h ^= h >>> 16; h = Math.imul(h, 0x7FEB352D); h ^= h >>> 15; h = Math.imul(h, 0x846CA68B); h ^= h >>> 16;
  return (h >>> 0) / 4294967296;
}
export const rounded = x => Math.floor(x + 0.5);
export const FUNCTIONS = {
  min: Math.min, max: Math.max, abs: Math.abs, floor: Math.floor, ceil: Math.ceil, round: rounded,
  clamp: (x, a, b) => Math.max(a, Math.min(b, x)), lerp: (a, b, t) => a + (b - a) * t, step: (edge, x) => x >= edge ? 1 : 0,
  sqrt: x => Math.sqrt(Math.max(x, 0)), pow: (x, y) => Math.pow(Math.max(x, 0), y),
  sin: d => Math.sin(d * RAD), cos: d => Math.cos(d * RAD), tan: d => Math.tan(d * RAD), atan2: (y, x) => Math.atan2(y, x) / RAD,
};
const LEVELS = [
  { '||': (a, b) => a || b ? 1 : 0 }, { '&&': (a, b) => a && b ? 1 : 0 }, { '==': (a, b) => +(a === b), '!=': (a, b) => +(a !== b) },
  { '<': (a, b) => +(a < b), '>': (a, b) => +(a > b), '<=': (a, b) => +(a <= b), '>=': (a, b) => +(a >= b) },
  { '+': (a, b) => a + b, '-': (a, b) => a - b }, { '*': (a, b) => a * b, '/': (a, b) => { if (b === 0) throw Error('divides by nought'); return a / b }, '%': (a, b) => { if (b === 0) throw Error('divides by nought'); return a - b * Math.floor(a / b) } },
];
const made = new Map(); // a formula is read once: dragging evaluates it again and again

function compile(text) { // (names, seed) => number
  const tokens = []; TOKEN.lastIndex = 0; const end = text.trimEnd().length;
  while (TOKEN.lastIndex < end) { const at = TOKEN.lastIndex, m = TOKEN.exec(text); if (!m) throw Error(`cannot read ${text} at ${text.slice(at)}`); tokens.push(m[1] ?? m[2] ?? m[3]) }
  tokens.push(''); let place = 0; const peek = () => tokens[place], take = wanted => { const t = tokens[place]; if (wanted !== undefined && t !== wanted) throw Error(`${text}: wanted ${wanted}, found ${t}`); place++; return t };
  const choice = () => { const test = level(0); if (peek() !== '?') return test; take(); const yes = choice(); take(':'); const no = choice(); return (n, s) => { const a = yes(n, s), b = no(n, s); return test(n, s) ? a : b } };
  const level = k => { if (k === LEVELS.length) return one(); let left = level(k + 1); while (Object.hasOwn(LEVELS[k], peek())) { const f = LEVELS[k][take()], a = left, b = level(k + 1); left = (n, s) => { const x = a(n, s), y = b(n, s); return f(x, y) } } return left };
  const one = () => {
    const t = take(); if (t === '-') { const a = one(); return (n, s) => -a(n, s) } if (t === '!') { const a = one(); return (n, s) => a(n, s) ? 0 : 1 } if (t === '(') { const a = choice(); take(')'); return a } if (/^[\d.]/.test(t)) { const v = parseFloat(t); return () => v }
    if (peek() === '(') { take(); const given = peek() === ')' ? [] : [choice()]; while (peek() === ',') { take(); given.push(choice()) } take(')'); if (t === 'rand') return (n, s) => hashed(s, Math.trunc(given[0](n, s))); if (!Object.hasOwn(FUNCTIONS, t)) throw Error(`${text}: no function ${t}`); return (n, s) => FUNCTIONS[t](...given.map(g => g(n, s))) }
    if (t === 'pi') return () => Math.PI; if (!/^[A-Za-z_]/.test(t)) throw Error(`${text}: a value is missing`); return n => { if (!Object.hasOwn(n, t)) throw Error(`${text}: nothing is called ${t}`); return n[t] }
  };
  const out = choice(); take(''); return out;
}
export function value(text, names, seed = 0) {
  if (typeof text === 'number') return text; if (typeof text !== 'string') throw Error(`not a formula: ${text}`);
  let f = made.get(text); if (!f) made.set(text, f = compile(text)); const v = f(names, seed); if (!Number.isFinite(v)) throw Error(`${text}: no number`); return v;
}
export function settle(recipe, chosen = {}) {
  const names = {}, materials = {};
  for (const p of recipe.params) {
    let v = Object.hasOwn(chosen, p.id) ? chosen[p.id] : p.default;
    if (p.type === 'material') materials[p.id] = v; else if (p.type === 'choice') { const i = p.options.findIndex(o => o.id === v); if (i < 0) throw Error(`${p.id}: no option ${v}`); names[p.id] = i } else if (p.type === 'switch') names[p.id] = v ? 1 : 0;
    else { const [low, high, step] = ['min', 'max', 'step'].map(k => value(p[k], names)); v = Math.max(low, Math.min(high, v)); names[p.id] = step > 0 ? Math.max(low, Math.min(high, low + rounded((v - low) / step) * step)) : v }
  }
  return { names, materials };
}
export function build(recipe, chosen = {}, seed = 0, extra = {}, which = 'parts', today = false) {
  const { names, materials } = settle(recipe, chosen); Object.assign(names, extra); for (const l of recipe.let ?? []) names[l.id] = value(l.is, names, seed); const out = [];
  (recipe[which] ?? []).forEach((p, part) => {
    if (p.today === (today ? 'skip' : 'only')) return; if (!Object.hasOwn(SHAPES, p.shape)) throw Error(`part ${part}: no shape ${p.shape}`);
    const count = rounded(value(p.count ?? 1, { ...names, i: 0 }, seed)); if (count > MOST_COPIES) throw Error(`part ${part}: ${count} copies`);
    for (let i = 0; i < count; i++) {
      const here = { ...names, i, n: count }, f = v => value(v, here, seed); if (!f(p.when ?? 1)) continue;
      const own = Array.isArray(p.material) ? p.material[Math.floor(f(p.pick ?? 'i')) % p.material.length] : p.material;
      const q = { part, copy: i, shape: p.shape, size: (p.size ?? []).map(f), at: (p.at ?? [0, 0, 0]).map(f), turn: (p.turn ?? [0, 0, 0]).map(f), round: f(p.round ?? 0), material: materials[own] ?? own, levels: p.levels ?? [0, 0] };
      for (const k of ['points', 'path']) if (p[k]) q[k] = p[k].map(point => point.map(f)); for (const k of ['radius', 'bend', 'sag', 'thick', 'sweep', 'taper', 'bow', 'crown', 'seam']) if (k in p) q[k] = f(p[k]); for (const k of ['moves', 'today', 'picture', 'section', 'grain', 'hide', 'joined']) if (k in p) q[k] = p[k]; if (p.moves) q.of = count;
      if (p.holes) q.holes = p.holes.map(h => h.map(point => point.map(f))); if (p.label) { const l = p.label, mine = Array.isArray(l.material) ? l.material[Math.floor(f(l.pick ?? 'i')) % l.material.length] : l.material; q.label = { material: materials[mine] ?? mine, at: l.at.map(f) } } if (p.faces) q.faces = Object.fromEntries(Object.entries(p.faces).map(([side, m]) => [side, materials[m] ?? m])); out.push(q);
    }
  }); return out;
}

export function named(recipe, chosen = {}, seed = 0, extra = {}) {
  const { names } = settle(recipe, chosen); Object.assign(names, extra); for (const l of recipe.let ?? []) names[l.id] = value(l.is, names, seed); return names;
}
/** All that is not a part, written out one by one: box, moving, lights, anchors, cut, clear, facts (recipe.py `details`). */
export function details(recipe, chosen = {}, seed = 0, extra = {}) {
  const names = named(recipe, chosen, seed, extra), f = (v, here = names) => value(v, here, seed), all = o => Object.fromEntries(Object.entries(o ?? {}).map(([k, v]) => [k, f(v)]));
  const many = (things, count, make) => (things ?? []).flatMap(t => { const n = rounded(f(t[count] ?? 1, { ...names, i: 0 })), out = []; for (let i = 0; i < n; i++) { const h = { ...names, i, n }; if (f(t.when ?? 1, h)) out.push(make(t, v => f(v, h), i, n)) } return out });
  const out = { box: recipe.box.map(v => f(v)), below: f(recipe.below ?? 0), clear: all(recipe.clear) }; if (recipe.cut) out.cut = all(recipe.cut);
  out.moving = many(recipe.moving, 'each', (m, g, index, of) => ({ id: m.id, index, of, kind: m.kind, axis: m.axis.map(g), at: (m.at ?? [0, 0, 0]).map(g), open: g(m.open), seconds: g(m.seconds) }));
  out.lights = many(recipe.lights, 'count', (l, g) => ({ at: l.at.map(g), lumens: g(l.lumens), kelvin: g(l.kelvin), cone: g(l.cone ?? 360), turn: (l.turn ?? [0, 0, 0]).map(g) }));
  out.anchors = many(recipe.anchors, 'count', (a, g) => ({ id: a.id, kind: a.kind, at: a.at.map(g), face: g(a.face ?? 0) }));
  out.facts = (recipe.facts ?? []).filter(x => f(x.when ?? 1)).map(x => ({ id: x.id, value: f(x.is), unit: x.unit ?? '' }));
  return out;
}

export const sides = (r, level = 0) => { const n = Math.max(8, Math.min(48, Math.ceil(111 * Math.sqrt(Math.max(r, 0))))); return level === 0 ? n : level === 1 ? Math.max(6, n >> 1) : Math.max(4, n >> 2) };
const between = (ax, ay, bx, by) => Math.acos(Math.max(-1, Math.min(1, ax * bx + ay * by)));
/** recipe.py `flat`, with each point's normals beside it: [x, y, nx in, ny in, nx out, ny out], `in` for the edge that ends there. */
export function flat(points, level = 0, closed = true) {
  const n = points.length, p = points.map(q => [q[0], q[1], q[2] ?? 0, q[3] ?? 0]), out = [];
  const put = (x, y, a = null, b = a) => out.push([x, y, a, b]);
  for (let i = 0; i < n; i++) {
    const [x, y, r, bow] = p[i], before = p[(i + n - 1) % n], after = p[(i + 1) % n], inside = closed || (i > 0 && i < n - 1); let placed = false;
    if (r > 0 && inside && before[3] === 0 && bow === 0) {
      let ax = before[0] - x, ay = before[1] - y, bx = after[0] - x, by = after[1] - y; const la = Math.hypot(ax, ay), lb = Math.hypot(bx, by);
      if (la > 1e-9 && lb > 1e-9) {
        ax /= la; ay /= la; bx /= lb; by /= lb; const wide = between(ax, ay, bx, by);
        if (wide > 1e-3 && wide < Math.PI - 1e-3) {
          const half = Math.tan(wide / 2), ra = closed || i > 1 ? before[2] : 0, rb = closed || i < n - 2 ? after[2] : 0, reach = Math.min(r / half, la * r / (r + ra), lb * r / (r + rb));
          const ease = reach * half, turn = Math.PI - wide, mx = ax + bx, my = ay + by, lm = Math.hypot(mx, my), far = ease / Math.sin(wide / 2), cx = x + mx / lm * far, cy = y + my / lm * far, sx = x + ax * reach - cx, sy = y + ay * reach - cy;
          const way = ay * bx - ax * by > 0 ? 1 : -1, steps = Math.max(1, Math.ceil(sides(ease, level) * turn / (2 * Math.PI) - 1e-9));
          for (let j = 0; j <= steps; j++) { const c = Math.cos(turn * j / steps), s = way * Math.sin(turn * j / steps), dx = sx * c - sy * s, dy = sx * s + sy * c; put(cx + dx, cy + dy, [way * dx / ease, way * dy / ease]) }
          placed = true;
        }
      }
    }
    if (!placed) put(x, y);
    if (bow !== 0 && (closed || i < n - 1)) {
      const dx = after[0] - x, dy = after[1] - y, half = Math.hypot(dx, dy) / 2;
      if (half > 1e-9) {
        const b = Math.abs(bow), way = bow > 0 ? 1 : -1, radius = (half * half + b * b) / (2 * b), turn = 4 * Math.atan(b / half), nx = way * dy / (2 * half), ny = -way * dx / (2 * half), cx = x + dx / 2 + nx * (b - radius), cy = y + dy / 2 + ny * (b - radius);
        const steps = Math.max(2, Math.ceil(sides(radius, level) * turn / (2 * Math.PI) - 1e-9)), at = j => { const c = Math.cos(turn * j / steps), s = way * Math.sin(turn * j / steps); return [(x - cx) * c - (y - cy) * s, (x - cx) * s + (y - cy) * c] }, normal = v => [way * v[0] / radius, way * v[1] / radius];
        out[out.length - 1][3] = normal(at(0)); for (let j = 1; j < steps; j++) { const v = at(j); put(cx + v[0], cy + v[1], normal(v)) } p[(i + 1) % n].came = normal(at(steps));
      }
    }
  }
  const kept = out.filter((q, k) => (k === 0 && !closed) || Math.hypot(q[0] - out[(k + out.length - 1) % out.length][0], q[1] - out[(k + out.length - 1) % out.length][1]) > 1e-7), m = kept.length;
  for (let i = 0; i < n; i++) if (p[i].came) { const q = kept.find(k => k[0] === p[i][0] && k[1] === p[i][1]); if (q) q[2] = p[i].came }
  const edge = k => { const a = kept[k], b = kept[(k + 1) % m], dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1; return [dy / l, -dx / l] };
  const mild = kept.map((q, k) => { if (q[2] || q[3] || (!closed && (k === 0 || k === m - 1))) return null; const a = edge((k + m - 1) % m), b = edge(k); if (a[0] * b[0] + a[1] * b[1] < 0.766) return null; const l = Math.hypot(a[0] + b[0], a[1] + b[1]); return [(a[0] + b[0]) / l, (a[1] + b[1]) / l] }); // a turn under 40 degrees is drawn as a curve
  kept.forEach((q, k) => { if (mild[k]) q[2] = q[3] = mild[k] });
  return kept.map((q, k) => { const a = q[2] ?? (k > 0 || closed ? edge((k + m - 1) % m) : edge(0)), b = q[3] ?? (k < m - 1 || closed ? edge(k) : edge(m - 2)); return [q[0], q[1], a[0], a[1], b[0], b[1]] });
}
export const area = p => p.reduce((sum, q, k) => { const o = p[(k + p.length - 1) % p.length]; return sum + o[0] * q[1] - q[0] * o[1] }, 0);
export const ring = path => path.length > 3 && path[0].every((v, k) => Math.abs(v - path[path.length - 1][k]) < 1e-9);
export function bent(path, bend, level = 0) {
  const loop = ring(path), p = loop ? path.slice(0, -1) : path, n = p.length, out = [];
  for (let i = 0; i < n; i++) {
    const q = p[i]; if (bend <= 0 || !(loop || (i > 0 && i < n - 1))) { out.push([...q]); continue }
    let a = p[(i + n - 1) % n].map((v, k) => v - q[k]), b = p[(i + 1) % n].map((v, k) => v - q[k]); const la = Math.hypot(...a), lb = Math.hypot(...b), wide = Math.acos(Math.max(-1, Math.min(1, (a[0] * b[0] + a[1] * b[1] + a[2] * b[2]) / Math.max(la * lb, 1e-12))));
    if (!(wide > 1e-2 && wide < Math.PI - 1e-2)) { out.push([...q]); continue }
    a = a.map(v => v / la); b = b.map(v => v / lb); const half = Math.tan(wide / 2), reach = Math.min(bend / half, la * (loop || i > 1 ? 0.5 : 1), lb * (loop || i < n - 2 ? 0.5 : 1)), turn = Math.PI - wide, steps = Math.max(1, Math.ceil(sides(reach * half, level) * turn / (2 * Math.PI) / (level === 0 ? 1 : 2) - 1e-9));
    const m = a.map((v, k) => v + b[k]), lm = Math.hypot(...m), far = reach * half / Math.sin(wide / 2), c = q.map((v, k) => v + m[k] / lm * far), s = q.map((v, k) => v + a[k] * reach - c[k]), e = q.map((v, k) => v + b[k] * reach - c[k]);
    for (let j = 0; j <= steps; j++) { const t = turn * j / steps, u = Math.sin(turn - t) / Math.sin(turn), v = Math.sin(t) / Math.sin(turn); out.push(c.map((w, k) => w + s[k] * u + e[k] * v)) }
  }
  return loop ? [...out, out[0]] : out;
}
export function turned([x, y, z], turn) {
  for (let axis = 0; axis < 3; axis++) { if (!turn[axis]) continue; const c = Math.cos(turn[axis] * RAD), s = Math.sin(turn[axis] * RAD); if (axis === 0) [y, z] = [y * c - z * s, y * s + z * c]; else if (axis === 1) [x, z] = [x * c + z * s, -x * s + z * c]; else [x, y] = [x * c - y * s, x * s + y * c] }
  return [x, y, z];
}
export function corners(p) {
  const s = p.size, at = p.at, kind = p.shape, both = [-1, 1], local = []; let middle = at;
  if (kind === 'box' || kind === 'puff') { middle = [at[0], at[1] + s[1] / 2, at[2]]; for (const x of both) for (const y of both) for (const z of both) local.push([x * s[0] / 2, y * s[1] / 2, z * s[2] / 2]) }
  else if (kind === 'cyl') { middle = [at[0], at[1] + s[1] / 2, at[2]]; for (const [r, y] of [[s[0], -1], [s[2], 1]]) for (let a = 0; a < 16; a++) local.push([r * Math.cos(a * Math.PI / 8), y * s[1] / 2, r * Math.sin(a * Math.PI / 8)]) }
  else if (kind === 'ball') return [0, 1, 2].flatMap(axis => both.map(d => at.map((v, k) => v + (k === axis ? d * s[0] : 0))));
  else if (kind === 'prism') { if (area(p.points) < 0) throw Error(`part ${p.part}: a prism's outline runs anticlockwise`); for (const [x, y] of flat(p.points)) for (const z of both) local.push([x, y, z * s[0] / 2]) }
  else if (kind === 'lathe') { const sweep = p.sweep ?? 360; for (const [r, y] of flat(p.points, 0, false)) for (let a = 0; a < 17; a++) local.push([r * Math.cos(a * sweep / 16 * RAD), y, -r * Math.sin(a * sweep / 16 * RAD)]) }
  else if (kind === 'tube') { const r = p.radius ?? 0; for (const [x, y, z] of p.path) for (const a of both) for (const b of both) for (const c of both) local.push([x + a * r, y + b * r, z + c * r]) }
  else if (kind === 'sheet') { const [a, b, c, d] = p.points; for (let i = 0; i < 7; i++) for (let l = 0; l < 7; l++) { const s = i / 6, t = l / 6; local.push([0, 1, 2].map(k => (a[k] * (1 - s) + b[k] * s) * (1 - t) + (d[k] * (1 - s) + c[k] * s) * t - (k === 1 ? (p.sag ?? 0) * 16 * s * (1 - s) * t * (1 - t) : 0))) } } else for (const x of both) for (const y of [0, 1]) local.push([x * s[0] / 2, y * s[1], 0]);
  return local.map(q => turned(q, p.turn).map((v, k) => v + middle[k]));
}
export function bounds(parts) {
  const low = [Infinity, Infinity, Infinity], high = [-Infinity, -Infinity, -Infinity];
  for (const p of parts) for (const q of corners(p)) for (let k = 0; k < 3; k++) { if (q[k] < low[k]) low[k] = q[k]; if (q[k] > high[k]) high[k] = q[k] } return [low, high];
}
export const labelled = p => !!p.label && p.label.at[2] > p.label.at[0] && p.label.at[3] > p.label.at[1];
export const eased = r => r <= 0.006 ? 1 : r <= 0.02 ? 2 : r <= 0.045 ? 3 : 4;
export function tubeSides(p, level = 0) { if ((p.section ?? 'round') !== 'round') return level === 0 ? 8 : 4; const n = Math.max(6, Math.min(16, Math.ceil(90 * Math.sqrt(p.radius ?? 0)))); return level === 0 ? n : level === 1 ? Math.max(4, n >> 1) : 3 }
export const latheSides = (p, points, level) => Math.max(2, Math.ceil(sides(Math.max(...points.map(q => q[0])), level) * (p.sweep ?? 360) / 360 - 1e-9));
export const ballSides = (r, level) => [Math.min(16, Math.floor(sides(r) / 2) * 2), 10, 6][level];
/** What a part costs at a level: the count mesh.js gives (recipe.py `triangles`). */
export function triangles(p, level = 0) {
  const s = p.size, kind = p.shape, near = level === 0, hidden = p.hide?.length ?? 0;
  if (kind === 'box' && labelled(p)) return 2 + triangles({ ...p, label: null }, level);
  if (kind === 'box') { if (near && p.bow > 0) return 20 - (p.hide ?? []).reduce((n, h) => n + (h === 'top' || h === 'bottom' ? 4 : 2), 0); const e = near && p.round > 0 ? eased(p.round) : 0; return 12 + 24 * e + 8 * e * e - 2 * hidden }
  if (kind === 'cyl') return (near && p.round > 0 ? 8 : 4) * sides(Math.max(s[0], s[2]), level) - 4;
  if (kind === 'ball') { const n = ballSides(s[0], level); return 2 * n * (n / 2 - 1) }
  if (kind === 'puff') return [336 + (p.seam > 0 ? 192 : 0), 108, 12][level];
  if (kind === 'prism') { const holes = p.holes ?? [], n = flat(p.points, level).length + holes.reduce((m, h) => m + flat(h, level).length, 0); return 2 * n + 2 * (n - 2 + 2 * holes.length) + (near && p.round > 0 ? 4 * n : 0) }
  if (kind === 'lathe') { const points = flat(p.points, level, false); return 2 * (points.length - 1) * latheSides(p, points, level) + ((p.sweep ?? 360) >= 360 ? 0 : 2 * (points.length - 2)) }
  if (kind === 'tube') { const path = bent(p.path, p.bend ?? 0, level), n = tubeSides(p, level); return 2 * n * (path.length - 1) + (ring(path) ? 0 : 2 * (n - 2)) }
  return kind === 'sheet' ? [192, 16, 2][level] : 2;
}

if (typeof process !== 'undefined' && process.argv?.[1]?.endsWith('recipe.js')) {
  const { readFileSync } = await import('node:fs'), read = p => JSON.parse(readFileSync(new URL(p, import.meta.url), 'utf8')), gold = read('reference/golden.json'); let wrong = 0, seen = 0;
  const same = (a, b, where) => { seen++; if (typeof b === 'number' ? !(Math.abs(a - b) <= 2e-6) : Array.isArray(b) ? !(Array.isArray(a) && a.length === b.length && b.every((x, k) => same(a[k], x, where))) : a !== b) { if (wrong++ < 10) console.log(where, a, b); return false } return true };
  for (const g of gold.formulas) same(value(g.formula, g.names, g.seed), g.value, g.formula);
  for (const g of gold.builds) { const parts = build(read(`examples/objects/${g.object}.json`), g.chosen, g.seed, g.extra); same(parts.length, g.count, g.object); g.parts.forEach((p, k) => { for (const f in p) same(parts[k]?.[f], p[f], `${g.object} part ${k} ${f}`) }) }
  for (const g of gold.shapes ?? []) { const parts = build(g.recipe, g.chosen, g.seed, g.extra), at = g.recipe.id; same(parts.length, g.parts.length, at); g.parts.forEach((p, k) => { for (const f in p) if (f === 'faces' || f === 'label') same(JSON.stringify(Object.entries(parts[k][f] ?? {}).flat()), JSON.stringify(Object.entries(p[f]).flat()), at); else same(parts[k]?.[f], p[f], `${at} part ${k} ${f}`) }); same(bounds(parts), g.bounds, `${at} bounds`); same(parts.map(p => [0, 1, 2].map(l => triangles(p, l))), g.triangles, `${at} triangles`) }
  for (const g of gold.outlines ?? []) same(flat(g.points, g.level, g.closed).map(q => q.slice(0, 2)), g.flat, 'outline'); for (const g of gold.paths ?? []) same(bent(g.path, g.bend, g.level), g.bent, 'path');
  for (const g of gold.details ?? []) { const d = details(g.recipe, g.chosen, g.seed, g.extra); const deep = (a, b, where) => { if (b && typeof b === 'object' && !Array.isArray(b)) for (const k in b) deep(a?.[k], b[k], `${where}.${k}`); else if (Array.isArray(b) && b.some(x => typeof x === 'object')) { same(a?.length, b.length, where); b.forEach((x, k) => deep(a?.[k], x, `${where}[${k}]`)) } else same(a, b, where) }; deep(d, g.details, 'details') }
  console.log(wrong ? `${wrong} differ` : `golden.json: ${seen} values, all the same`); process.exitCode = wrong ? 1 : 0;
}
