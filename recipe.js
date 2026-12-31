// recipe.py in JavaScript: the same recipe, the same numbers (reference/golden.json; run `node recipe.js` to compare). No library.
export const SHAPES = { box: 3, cyl: 3, ball: 1, puff: 3, prism: 1, lathe: 0, tube: 0, sheet: 1, card: 2, skin: 0, shell: 1 };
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
const nought = () => { throw Error('divides by nought') };
const SIGNS = [
  { '||': (a, b) => (n, s) => { const x = a(n, s), y = b(n, s); return x || y ? 1 : 0 } }, { '&&': (a, b) => (n, s) => { const x = a(n, s), y = b(n, s); return x && y ? 1 : 0 } },
  { '==': (a, b) => (n, s) => a(n, s) === b(n, s) ? 1 : 0, '!=': (a, b) => (n, s) => a(n, s) !== b(n, s) ? 1 : 0 },
  { '<': (a, b) => (n, s) => a(n, s) < b(n, s) ? 1 : 0, '>': (a, b) => (n, s) => a(n, s) > b(n, s) ? 1 : 0, '<=': (a, b) => (n, s) => a(n, s) <= b(n, s) ? 1 : 0, '>=': (a, b) => (n, s) => a(n, s) >= b(n, s) ? 1 : 0 },
  { '+': (a, b) => (n, s) => a(n, s) + b(n, s), '-': (a, b) => (n, s) => a(n, s) - b(n, s) },
  { '*': (a, b) => (n, s) => a(n, s) * b(n, s), '/': (a, b) => (n, s) => { const x = a(n, s), y = b(n, s); return y === 0 ? nought() : x / y }, '%': (a, b) => (n, s) => { const x = a(n, s), y = b(n, s); return y === 0 ? nought() : x - y * Math.floor(x / y) } },
];
const made = new Map(); // a formula is read once: dragging works it out again and again
let turnOf = 0; // grows whenever the names a formula sees may have changed; what does not hold a moving name is worked out once a turn

/** Reads a formula. `moving`: the names that change from copy to copy (i, and the part's own "let"). Gives (names, seed) => number. */
function compile(text, moving) {
  const tokens = []; TOKEN.lastIndex = 0; const end = text.trimEnd().length;
  while (TOKEN.lastIndex < end) { const at = TOKEN.lastIndex, m = TOKEN.exec(text); if (!m) throw Error(`cannot read ${text} at ${text.slice(at)}`); tokens.push(m[1] ?? m[2] ?? m[3]) }
  tokens.push(''); let place = 0; const peek = () => tokens[place], take = wanted => { const t = tokens[place]; if (wanted !== undefined && t !== wanted) throw Error(`${text}: wanted ${wanted}, found ${t}`); place++; return t };
  const q = (run, moves, plain = false) => ({ run, moves, plain }), once = x => { if (x.moves || x.plain) return x.run; const f = x.run; let when = -1, v = 0; return (n, s) => { if (when !== turnOf) { v = f(n, s); when = turnOf } return v } };
  const join = (make, ...parts) => { const moves = parts.some(x => x.moves); return q(make(...parts.map(x => moves ? once(x) : x.run)), moves) };
  const choice = () => { const test = level(0); if (peek() !== '?') return test; take(); const yes = choice(); take(':'); const no = choice(); return join((t, y, z) => (n, s) => { const a = y(n, s), b = z(n, s); return t(n, s) ? a : b }, test, yes, no) };
  const level = k => { if (k === SIGNS.length) return one(); let left = level(k + 1); while (Object.hasOwn(SIGNS[k], peek())) { const f = SIGNS[k][take()]; left = join(f, left, level(k + 1)) } return left };
  const one = () => {
    const t = take(); if (t === '-') return join(a => (n, s) => -a(n, s), one()); if (t === '!') return join(a => (n, s) => a(n, s) ? 0 : 1, one()); if (t === '(') { const a = choice(); take(')'); return a } if (/^[\d.]/.test(t)) { const v = parseFloat(t); return q(() => v, false, true) }
    if (peek() === '(') {
      take(); const given = peek() === ')' ? [] : [choice()]; while (peek() === ',') { take(); given.push(choice()) } take(')'); if (t === 'rand') return join(a => (n, s) => hashed(s, Math.trunc(a(n, s))), given[0]); if (!Object.hasOwn(FUNCTIONS, t)) throw Error(`${text}: no function ${t}`); const f = FUNCTIONS[t];
      return join((a, b, c, ...more) => more.length ? (n, s) => f(a(n, s), b(n, s), c(n, s), ...more.map(g => g(n, s))) : c ? (n, s) => f(a(n, s), b(n, s), c(n, s)) : b ? (n, s) => f(a(n, s), b(n, s)) : a ? (n, s) => f(a(n, s)) : () => f(), ...given);
    }
    if (t === 'pi') return q(() => Math.PI, false, true); if (!/^[A-Za-z_]/.test(t)) throw Error(`${text}: a value is missing`); return q(n => { const v = n[t]; if (v === undefined) throw Error(`${text}: nothing is called ${t}`); return v }, moving.includes(t), true);
  };
  const out = choice(); take(''); return once(out);
}
const NONE = [], COPY = ['i'];
function read(text, moving) { const key = moving === NONE ? text : `${moving.join()}|${text}`; let f = made.get(key); if (!f) made.set(key, f = compile(text, moving)); return f }
const sound = (v, text) => { if (!Number.isFinite(v)) throw Error(`${text}: no number`); return v };
export function value(text, names, seed = 0) { if (typeof text === 'number') return text; if (typeof text !== 'string') throw Error(`not a formula: ${text}`); turnOf++; return sound(read(text, NONE)(names, seed), text) }
/** A field of a part, read once: a number, or a list of them, gives back a function of the names. */
const field = (x, moving) => { if (typeof x === 'number') return () => x; if (typeof x !== 'string') throw Error(`not a formula: ${x}`); const f = read(x, moving); return (n, s) => sound(f(n, s), x) }, row = (list, moving) => { const fs = list.map(x => field(x, moving)), k = fs.length; return (n, s) => { const out = new Array(k); for (let i = 0; i < k; i++) out[i] = fs[i](n, s); return out } }, rows = (list, moving) => { const fs = list.map(x => row(x, moving)); return (n, s) => fs.map(f => f(n, s)) };
const plans = new WeakMap(), NUMBERS = ['radius', 'bend', 'sag', 'thick', 'sweep', 'taper', 'bow', 'crown', 'seam', 'oval', 'folds', 'square', 'cup', 'steps', 'around', 'twist', 'across'], WORDS = ['moves', 'today', 'picture', 'section', 'grain', 'hide', 'joined', 'fit', 'flat'];
function planned(p) {
  let plan = plans.get(p); if (plan) return plan; const own = p.let ?? [], moving = own.length ? [...COPY, ...own.map(l => l.id)] : COPY, F = x => field(x, moving); plan = { let: own.map(l => [l.id, F(l.is)]), when: F(p.when ?? 1), size: row(p.size ?? [], moving), at: row(p.at ?? [0, 0, 0], moving), turn: row(p.turn ?? [0, 0, 0], moving), round: F(p.round ?? 0), levels: p.levels ?? [0, 0], lists: [], numbers: [], words: WORDS.filter(k => k in p), pick: Array.isArray(p.material) ? F(p.pick ?? 'i') : null };
  for (const k of ['points', 'path']) if (p[k]) plan.lists.push([k, rows(p[k], moving)]); for (const k of NUMBERS) if (k in p) plan.numbers.push([k, F(p[k])]); if (p.holes) plan.holes = p.holes.map(h => rows(h, moving)); if (p.label) plan.label = { at: row(p.label.at, moving), pick: Array.isArray(p.label.material) ? F(p.label.pick ?? 'i') : null }; plans.set(p, plan); return plan;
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
  const { names, materials } = settle(recipe, chosen); Object.assign(names, extra); for (const l of recipe.let ?? []) names[l.id] = value(l.is, names, seed); const out = [], own = m => materials[m] ?? m, one = (m, pick, n) => own(pick ? m[(Math.floor(pick(n, seed)) % m.length + m.length) % m.length] : m);
  (recipe[which] ?? []).forEach((p, part) => {
    if (p.today === (today ? 'skip' : 'only')) return; if (!Object.hasOwn(SHAPES, p.shape)) throw Error(`part ${part}: no shape ${p.shape}`); const here = Object.assign(Object.create(names), { i: 0 }); // it sees the names of the recipe without copying them
    const count = rounded(value(p.count ?? 1, here, seed)); if (count > MOST_COPIES) throw Error(`part ${part}: ${count} copies`); if (count < 1) return; here.n = count; const g = planned(p); turnOf++;
    for (let i = 0; i < count; i++) {
      here.i = i; for (const [id] of g.let) if (id in names) here[id] = names[id]; for (const [id, f] of g.let) here[id] = f(here, seed); if (!g.when(here, seed)) continue;
      const q = { part, copy: i, shape: p.shape, size: g.size(here, seed), at: g.at(here, seed), turn: g.turn(here, seed), round: g.round(here, seed), material: one(p.material, g.pick, here), levels: g.levels };
      for (const [k, f] of g.lists) q[k] = f(here, seed); for (const [k, f] of g.numbers) q[k] = f(here, seed); for (const k of g.words) q[k] = p[k]; if (p.moves) q.of = count; // copy i belongs to the moving thing floor(i * each / of)
      if (g.holes) q.holes = g.holes.map(f => f(here, seed)); if (g.label) q.label = { material: one(p.label.material, g.label.pick, here), at: g.label.at(here, seed) }; if (p.faces) q.faces = Object.fromEntries(Object.entries(p.faces).map(([side, m]) => [side, own(m)])); out.push(q);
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
  out.moving = many(recipe.moving, 'each', (m, g, index, of) => ({ id: m.id, index, of, kind: m.kind, axis: m.axis.map(g), at: (m.at ?? [0, 0, 0]).map(g), open: g(m.open), seconds: g(m.seconds), ...Object.fromEntries(['start', 'span', 'width', 'hold', 'brake', 'slow', 'drag', 'wet', 'pool'].filter(k => k in m).map(k => [k, g(m[k])])), ...Object.fromEntries(['loop', 'sway', 'fall', 'apart', 'level', 'on', 'with'].filter(k => k in m).map(k => [k, m[k]])), ...(m.path ? { path: m.path.map(q => q.map(g)) } : {}) }));
  const each = Object.fromEntries(out.moving.map(m => [m.id, m.of])); // a lamp that rides on a moving thing is told which one, as a part's copy is
  out.lights = many(recipe.lights, 'count', (l, g, i, n) => ({ at: l.at.map(g), lumens: g(l.lumens), kelvin: g(l.kelvin), cone: g(l.cone ?? 360), turn: (l.turn ?? [0, 0, 0]).map(g), ...(l.moves ? { moves: l.moves, which: Math.floor(i * (each[l.moves] ?? 1) / n) } : {}) }));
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
/** recipe.py `skinned`: a smooth closed body through rings. Rows of { o middle, a across, f front, x half width, z front, y behind, fold, run, way, at }. */
export function skinned(p, level = 0) {
  const m = p.path.length, hyp = Math.hypot; if (m < 2 || p.points?.length !== m) throw Error(`part ${p.part}: a skin has a ring in "points" for each point of its path, two at least`);
  const steps = Math.max(1, Math.min(8, rounded(p.steps ?? 4))), v = p.path.map((q, i) => { const [x, z, y = 0, d = 0] = p.points[i]; return [q[0], q[1], q[2], x, z, y > 0 ? y : z, d] }), h = [], slope = [];
  for (let i = 0; i < m - 1; i++) { let sum = 0; for (let k = 0; k < 6; k++) sum += (v[i + 1][k] - v[i][k]) ** 2; h.push(Math.max(1e-6, Math.sqrt(Math.sqrt(sum)))) }
  for (let i = 0; i < m; i++) { const j = i === 0 ? 0 : m - 2; slope.push(v[i].map((_, k) => i === 0 || i === m - 1 ? (v[j + 1][k] - v[j][k]) / h[j] : ((v[i][k] - v[i - 1][k]) / h[i - 1] * h[i] + (v[i + 1][k] - v[i][k]) / h[i] * h[i - 1]) / (h[i - 1] + h[i]))) }
  let way = [0, 1, 0], front = null, run = 0, last = null; const all = [];
  for (let i = 0; i < m - 1; i++) { const d = [0, 1, 2].map(k => v[i + 1][k] - v[i][k]), l = hyp(...d); if (l > 1e-9) { way = d.map(x => x / l); break } }
  for (let i = 0; i < m - 1; i++) for (let j = 0; j < steps + (i === m - 2 ? 1 : 0); j++) {
    const u = j / steps; let a = 2 * u ** 3 - 3 * u * u + 1, b = (u ** 3 - 2 * u * u + u) * h[i], c = 3 * u * u - 2 * u ** 3, e = (u ** 3 - u * u) * h[i];
    const q = v[i].map((x, k) => a * x + b * slope[i][k] + c * v[i + 1][k] + e * slope[i + 1][k]); a = 6 * u * u - 6 * u; b = (3 * u * u - 4 * u + 1) * h[i]; e = (3 * u * u - 2 * u) * h[i];
    const d = [0, 1, 2].map(k => a * v[i][k] + b * slope[i][k] - a * v[i + 1][k] + e * slope[i + 1][k]), l = hyp(...d); if (l > 1e-9) way = d.map(x => x / l);
    front ??= Math.abs(way[2]) > 0.9 ? [0, 1, 0] : [0, 0, 1]; const on = front[0] * way[0] + front[1] * way[1] + front[2] * way[2], f = front.map((x, k) => x - way[k] * on), w = hyp(...f); if (w > 1e-6) front = f.map(x => x / w);
    if (last) run += hyp(q[0] - last[0], q[1] - last[1], q[2] - last[2]); last = q;
    all.push({ o: [q[0], q[1], q[2]], a: [way[1] * front[2] - way[2] * front[1], way[2] * front[0] - way[0] * front[2], way[0] * front[1] - way[1] * front[0]], f: front, x: Math.max(0.0004, q[3]), z: Math.max(0.0004, q[4]), y: Math.max(0.0004, q[5]), fold: Math.max(0, Math.min(0.95, q[6])), run, way, at: i * steps + j });
  }
  const twist = (p.twist ?? 0) * RAD; if (twist && run > 0) for (const w of all) { const c = Math.cos(twist * w.run / run), e = Math.sin(twist * w.run / run), a = w.a, f = w.f; w.a = a.map((x, k) => x * c + f[k] * e); w.f = f.map((y, k) => y * c - a[k] * e) }
  const wide = Math.max(...v.map(o => Math.max(o[3], o[4], o[5]))), folds = Math.max(0, rounded(p.folds ?? 0)); let n = p.around !== undefined ? Math.max(4, Math.min(64, rounded(p.around))) : Math.max(8, Math.min(32, Math.ceil(70 * Math.sqrt(Math.max(wide, 0)) - 1e-9)));
  if (level === 2) n = Math.max(4, n >> 2); else if (folds) { const each = folds * (level === 0 ? 4 : 2); n = each * Math.max(1, Math.ceil((level === 0 ? n : n / 2) / each - 1e-9)) } else if (level === 1) n = Math.max(6, n >> 1);
  const stride = [1, (steps + 1) >> 1, steps][level]; return { n, rows: all.filter(w => w.at % steps % stride === 0) };
}
/** recipe.py `eased_line`: a smooth line through points. `by`: the line whose lengths it goes by, where `line` holds something else that goes along it. */
function easedLine(line, steps, closed, by = line) {
  const m = line.length, h = [], way = [], slope = Array(m), out = [], D = line[0].length === 2 ? [0, 1] : [0, 1, 2]; for (let i = 0; i + 1 < m; i++) { let a = by[i], b = by[i + 1]; h.push(Math.max(1e-6, Math.sqrt(Math.sqrt((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2 + (b[2] - a[2]) ** 2)))); a = line[i]; b = line[i + 1]; way.push(D.map(k => (b[k] - a[k]) / h[i])) }
  for (let i = 0; i < m; i++) { const j = i ? i - 1 : m - 2, l = i < m - 1 ? i : 0; if ((i > 0 && i < m - 1) || closed) slope[i] = D.map(k => (way[j][k] * h[l] + way[l][k] * h[j]) / (h[j] + h[l])) }
  if (!closed) { slope[0] = m > 2 ? D.map(k => 2 * way[0][k] - slope[1][k]) : way[0]; slope[m - 1] = m > 2 ? D.map(k => 2 * way[m - 2][k] - slope[m - 2][k]) : way[0] }
  for (let i = 0; i + 1 < m; i++) for (let j = 0; j < steps; j++) { const u = j / steps, a = 2 * u ** 3 - 3 * u * u + 1, b = (u ** 3 - 2 * u * u + u) * h[i], c = 3 * u * u - 2 * u ** 3, e = (u ** 3 - u * u) * h[i], p = line[i], q = line[i + 1], f = slope[i], g = slope[i + 1]; if (D.length === 2) out.push([a * p[0] + b * f[0] + c * q[0] + e * g[0], a * p[1] + b * f[1] + c * q[1] + e * g[1]]); else out.push([a * p[0] + b * f[0] + c * q[0] + e * g[0], a * p[1] + b * f[1] + c * q[1] + e * g[1], a * p[2] + b * f[2] + c * q[2] + e * g[2]]) }
  out.push(line[m - 1]); return out;
}
/** recipe.py `shelled`: a smooth surface through a net of points. { R rows, C in a row, around, along, P points, N normals, T ways across, S ways up, laid [u, v] in its picture, or null where that is measured }, row after row. */
export function shelled(p, level = 0) {
  const path = p.path, n = rounded(p.across ?? 0); if (n < 2 || path.length < 2 * n || path.length % n) throw Error(`part ${p.part}: a shell has "across" points in each row, two at least, and two rows at least`);
  if (p.points && p.points.length !== path.length) throw Error(`part ${p.part}: a shell that says where it lies in its picture has one of "points" for each point of its path`);
  const m = path.length / n, steps = p.flat ? 1 : Math.max(1, Math.min(8, rounded(p.steps ?? 4))), same = (a, b) => Math.abs(a[0] - b[0]) < 1e-6 && Math.abs(a[1] - b[1]) < 1e-6 && Math.abs(a[2] - b[2]) < 1e-6; let around = true, along = true; for (let r = 0; r < m && around; r++) around &&= same(path[r * n], path[r * n + n - 1]); for (let c = 0; c < n && along; c++) along &&= same(path[c], path[(m - 1) * n + c]);
  let P = [], laid = null, R = m, C = n;
  if (steps === 1) { P = path; laid = p.points ?? null } // straight from point to point: the net as it is
  else {
    const rows = []; for (let r = 0; r < m; r++) rows.push(easedLine(path.slice(r * n, r * n + n), steps, around)); const columns = rows[0].map((_, c) => easedLine(rows.map(row => row[c]), steps, along)), stride = [1, (steps + 1) >> 1, steps][level], keep = count => Array.from({ length: count }, (_, k) => k).filter(k => k % steps % stride === 0), over = keep(columns.length);
    const up = keep(columns[0].length); for (const r of up) for (const c of over) P.push(columns[c][r]); R = up.length; C = over.length;
    if (p.points) { const lines = rows.map((_, r) => easedLine(p.points.slice(r * n, r * n + n), steps, around, path.slice(r * n, r * n + n))), all = columns.map((_, c) => easedLine(lines.map(l => l[c]), steps, along, rows.map(row => row[c]))); laid = up.flatMap(r => over.map(c => all[c][r])) } // its place in the picture bends as the net does
  }
  const N = new Array(R * C), T = new Array(R * C), S = new Array(R * C), size = v => Math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2]), less = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const way = (from, step, k, many, closed) => { if (k > 0 && k < many - 1) return less(P[from + step * (k + 1)], P[from + step * (k - 1)]); if (closed) return less(P[from + step], P[from + step * (many - 2)]); const e = k === 0 ? 1 : -1, a = P[from + step * k], b = P[from + step * (k + e)]; if (many <= 2) return k === 0 ? less(b, a) : less(a, b); const c = P[from + step * (k + 2 * e)]; return [e * (4 * b[0] - 3 * a[0] - c[0]), e * (4 * b[1] - 3 * a[1] - c[1]), e * (4 * b[2] - 3 * a[2] - c[2])] };
  const whole = cross(less(P[R * C - 1], P[0]), less(P[(R - 1) * C], P[C - 1]));
  for (let r = 0; r < R; r++) for (let c = 0; c < C; c++) {
    let t = way(r * C, 1, c, C, around), s = way(c, C, r, R, along); if (size(t) < 1e-9) t = way((r < R - 1 ? r + 1 : r - 1) * C, 1, c, C, around); if (size(s) < 1e-9) s = way(c < C - 1 ? c + 1 : c - 1, C, r, R, along);
    let v = cross(t, s), l = size(v); if (l < 1e-14) { v = size(whole) > 1e-14 ? whole : [0, 0, 1]; l = size(v) } const k = r * C + c; N[k] = [v[0] / l, v[1] / l, v[2] / l]; T[k] = t; S[k] = s;
  }
  for (const [from, step, many] of [[0, 1, C], [(R - 1) * C, 1, C], [0, C, R], [C - 1, C, R]]) { // a rim drawn together in one point looks one way
    let one = true; for (let j = 1; one && j < many; j++) { const a = P[from + step * j], b = P[from]; one = Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]) < 1e-9 } if (!one) continue;
    const v = [0, 0, 0]; for (let j = 0; j < many; j++) for (let i = 0; i < 3; i++) v[i] += N[from + step * j][i]; const l = size(v); if (l > 1e-9) for (let j = 0; j < many; j++) N[from + step * j] = [v[0] / l, v[1] / l, v[2] / l];
  }
  return { R, C, around, along, P, N, T, S, laid };
}
/** recipe.py `on_skin`: the point of a skin's row at `turn` (radians): 0 across, a quarter in front. */
export function onSkin(p, row, turn) {
  let c = Math.cos(turn), s = Math.sin(turn), deep = 1; if (Math.abs(c) < 1e-9) c = 0; if (Math.abs(s) < 1e-9) s = 0; const square = Math.max(0, Math.min(1, p.square ?? 0)), folds = Math.max(0, rounded(p.folds ?? 0)); if (folds) deep = 1 - row.fold * (0.5 - 0.5 * Math.cos(folds * turn));
  if (square > 0) { const e = 1 - 0.75 * square; c = Math.sign(c) * Math.pow(Math.abs(c), e); s = Math.sign(s) * Math.pow(Math.abs(s), e) }
  const x = row.x * c * deep, z = (s >= 0 ? row.z : row.y) * s * deep + (p.cup ?? 0) * row.x * c * c; return row.o.map((o, k) => o + row.a[k] * x + row.f[k] * z);
}
export function corners(p) {
  const s = p.size, at = p.at, kind = p.shape, both = [-1, 1], local = []; let middle = at;
  if (kind === 'box' || kind === 'puff') { middle = [at[0], at[1] + s[1] / 2, at[2]]; for (const x of both) for (const y of both) for (const z of both) local.push([x * s[0] / 2, y * s[1] / 2, z * s[2] / 2]) }
  else if (kind === 'cyl') { middle = [at[0], at[1] + s[1] / 2, at[2]]; for (const [r, y] of [[s[0], -1], [s[2], 1]]) for (let a = 0; a < 16; a++) local.push([r * Math.cos(a * Math.PI / 8), y * s[1] / 2, r * Math.sin(a * Math.PI / 8)]) }
  else if (kind === 'ball') return [0, 1, 2].flatMap(axis => both.map(d => at.map((v, k) => v + (k === axis ? d * s[0] : 0))));
  else if (kind === 'prism') { if (area(p.points) < 0) throw Error(`part ${p.part}: a prism's outline runs anticlockwise`); for (const [x, y] of flat(p.points)) for (const z of both) local.push([x, y, z * s[0] / 2]) }
  else if (kind === 'lathe') { const sweep = p.sweep ?? 360; for (const [r, y] of flat(p.points, 0, false)) for (let a = 0; a < 17; a++) local.push([r * (p.oval ?? 1) * Math.cos(a * sweep / 16 * RAD), y, -r * Math.sin(a * sweep / 16 * RAD)]) }
  else if (kind === 'tube') { const r = Math.max(p.radius ?? 0, ...[...(p.points ?? []), ...flat(p.points ?? [])].flatMap(q => [Math.abs(q[0]), Math.abs(q[1])])); for (const [x, y, z] of p.path) for (const a of both) for (const b of both) for (const c of both) local.push([x + a * r, y + b * r, z + c * r]) }
  else if (kind === 'skin') { const whole = { ...p, folds: 0 }; for (const row of skinned(whole).rows) for (let a = 0; a < 16; a++) local.push(onSkin(whole, row, a * Math.PI / 8)) }
  else if (kind === 'shell') { const { P, N } = shelled(p); for (const back of [0, s[0]]) P.forEach((q, k) => local.push([q[0] - N[k][0] * back, q[1] - N[k][1] * back, q[2] - N[k][2] * back])) }
  else if (kind === 'sheet' && p.flat) { const [a, b, c, d] = p.points, less = (q, o) => q.map((x, k) => x - o[k]); for (const [corner, u, w] of [[a, less(b, a), less(d, a)], [b, less(b, a), less(c, b)], [c, less(c, d), less(c, b)], [d, less(c, d), less(d, a)]]) { const across = [w[1] * u[2] - w[2] * u[1], w[2] * u[0] - w[0] * u[2], w[0] * u[1] - w[1] * u[0]], long = Math.sqrt(across[0] * across[0] + across[1] * across[1] + across[2] * across[2]) || 1; for (const way of both) local.push(corner.map((q, k) => q + across[k] / long * way * (p.thick ?? s[0]) / 2)) } }
  else if (kind === 'sheet') { const [a, b, c, d] = p.points; for (let i = 0; i < 7; i++) for (let l = 0; l < 7; l++) { const s = i / 6, t = l / 6; local.push([0, 1, 2].map(k => (a[k] * (1 - s) + b[k] * s) * (1 - t) + (d[k] * (1 - s) + c[k] * s) * t - (k === 1 ? (p.sag ?? 0) * 16 * s * (1 - s) * t * (1 - t) : 0))) } } else for (const x of both) for (const y of [0, 1]) local.push([x * s[0] / 2, y * s[1], 0]);
  return local.map(q => turned(q, p.turn).map((v, k) => v + middle[k]));
}
export function bounds(parts) {
  const low = [Infinity, Infinity, Infinity], high = [-Infinity, -Infinity, -Infinity];
  for (const p of parts) for (const q of corners(p)) for (let k = 0; k < 3; k++) { if (q[k] < low[k]) low[k] = q[k]; if (q[k] > high[k]) high[k] = q[k] } return [low, high];
}
export const labelled = p => !!p.label && p.label.at[2] > p.label.at[0] && p.label.at[3] > p.label.at[1];
export const eased = r => r <= 0.006 ? 1 : r <= 0.02 ? 2 : r <= 0.045 ? 3 : 4;
export function tubeSides(p, level = 0) { if (p.points) return flat(p.points, level).length; if ((p.section ?? 'round') !== 'round') return level === 0 ? 8 : 4; const n = Math.max(6, Math.min(16, Math.ceil(90 * Math.sqrt(p.radius ?? 0)))); return level === 0 ? n : level === 1 ? Math.max(4, n >> 1) : 3 }
export const latheSides = (p, points, level) => Math.max(2, Math.ceil(sides(Math.max(...points.map(q => q[0])), level) * (p.sweep ?? 360) / 360 - 1e-9));
export const ballSides = (r, level) => [Math.max(12, Math.min(28, Math.floor(sides(r) * 0.36) * 2)), 10, 6][level];
/** What a part costs at a level: the count mesh.js gives (recipe.py `triangles`). */
export function triangles(p, level = 0) {
  const s = p.size, kind = p.shape, near = level === 0, hidden = p.hide?.length ?? 0;
  if (kind === 'box' && labelled(p)) return 2 + triangles({ ...p, label: null }, level);
  if (kind === 'box') { if (near && p.bow > 0) return 20 - (p.hide ?? []).reduce((n, h) => n + (h === 'top' || h === 'bottom' ? 4 : 2), 0); const e = near && p.round > 0 ? eased(p.round) : 0; return 12 + 24 * e + 8 * e * e - 2 * hidden }
  if (kind === 'cyl') return (near && p.round > 0 ? 8 : 4) * sides(Math.max(s[0], s[2]), level) - 4;
  if (kind === 'ball') { const n = ballSides(s[0], level); return 2 * n * (n / 2 - 1) }
  if (kind === 'puff') { const least = Math.min(...s) / 2, plump = Math.min(p.round > 0 ? p.round : least * 0.6, least * 0.98) > 0.035; return [(plump ? 640 : 336) + (p.seam > 0 ? plump ? 256 : 192 : 0), 108, 12][level] }
  if (kind === 'prism') { const holes = p.holes ?? [], n = flat(p.points, level).length + holes.reduce((m, h) => m + flat(h, level).length, 0); return 2 * n + 2 * (n - 2 + 2 * holes.length) + (near && p.round > 0 ? 4 * n : 0) }
  if (kind === 'lathe') { const points = flat(p.points, level, false); return 2 * (points.length - 1) * latheSides(p, points, level) + ((p.sweep ?? 360) >= 360 ? 0 : 2 * (points.length - 2)) }
  if (kind === 'skin') { const { n, rows } = skinned(p, level); return 2 * n * (rows.length - 1) + n * (2 - ['bottom', 'top'].filter(k => p.hide?.includes(k)).length) }
  if (kind === 'tube') { const path = bent(p.path, p.bend ?? 0, level), n = tubeSides(p, level); return 2 * n * (path.length - 1) + (ring(path) ? 0 : 2 * (n - 2)) }
  if (kind === 'shell') { const { R, C, around, along, P } = shelled(p, level), shown = (...k) => k.filter(v => !p.hide?.includes(v)).length, same = (a, b) => P[a][0] === P[b][0] && P[a][1] === P[b][1] && P[a][2] === P[b][2]; let seen = 0; /* where corners meet in one point there is nothing to see */ for (let r = 0; r + 1 < R; r++) for (let c = 0; c + 1 < C; c++) { const k = r * C + c; if (!same(k, k + C + 1)) seen += (same(k, k + 1) || same(k + 1, k + C + 1) ? 0 : 1) + (same(k, k + C) || same(k + C, k + C + 1) ? 0 : 1) } return seen * shown('front', 'back') + (along ? 0 : 2 * (C - 1) * shown('bottom', 'top')) + (around ? 0 : 2 * (R - 1) * shown('left', 'right')) }
  return kind === 'sheet' ? (p.flat ? [12, 4, 2] : [192, 16, 2])[level] : 2;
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
