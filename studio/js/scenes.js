// The places where objects are put together. Walls are hosts: an opening cuts them. Everything here is scenery of the studio, made of the same shapes and materials.
const box = (size, at, material, more = {}) => ({ shape: 'box', size, at, turn: [0, 0, 0], round: 0, material, levels: [0, 2], joined: true, ...more });
const slab = (x0, x1, z0, z1, y, thick, material, more) => box([x1 - x0, thick, z1 - z0], [(x0 + x1) / 2, y - thick, (z0 + z1) / 2], material, more);
/** A straight wall: `at` the middle of its foot, `turn` in degrees; its +z looks outside. */
const wall = (at, turn, len, h, t, out, inside, more = {}) => ({ at, turn, len, h, t, out, in: inside, ...more });

/** Four walls, floors, a flat roof with its parapet, and rooms that can be lit at night. */
function house({ x, z, w, d, floors = 1, rise = 3, out = 'wall_render', trim = 'concrete_fair', base = 0.15, parapet = 0.5, cells = 2, lit = [], gap = null }) {
  const t = 0.2, h = floors * rise + base, storeys = Array.from({ length: floors }, (_, f) => base + f * rise), walls = [wall([x, 0, z + d / 2 - t / 2], 0, w, h + parapet, t, out, 'wall_paint', { name: 'front', inset: t, storeys }), wall([x, 0, z - d / 2 + t / 2], 180, w, h + parapet, t, out, 'wall_paint', { name: 'back', inset: t, storeys }), wall([x + w / 2 - t / 2, 0, z], 90, d - 2 * t + 0.04, h + parapet, t, out, 'wall_paint', { name: 'right', inset: 0.02, storeys, notch: gap && { from: z - gap[1], to: z - gap[0], y: h } }), wall([x - w / 2 + t / 2, 0, z], -90, d - 2 * t + 0.04, h + parapet, t, out, 'wall_paint', { name: 'left', inset: 0.02, storeys })];
  const parts = [], rooms = [];
  for (let f = 0; f <= floors; f++) parts.push(slab(x - w / 2 + t, x + w / 2 - t, z - d / 2 + t, z + d / 2 - t, base + f * rise, f ? 0.16 : base, f === floors ? 'concrete_fair' : 'floor_planks'));
  parts.push(box([w + 0.06, 0.05, t + 0.08], [x, h + parapet, z + d / 2 - t / 2], trim, { round: 0.008 }), box([w + 0.06, 0.05, t + 0.08], [x, h + parapet, z - d / 2 + t / 2], trim, { round: 0.008 }), ...(gap ? [[z - d / 2 + t - 0.05, gap[0]], [gap[1], z + d / 2 - t + 0.05]] : [[z - d / 2 + t - 0.05, z + d / 2 - t + 0.05]]).map(([a, b]) => box([t + 0.08, 0.05, b - a], [x + w / 2 - t / 2, h + parapet, (a + b) / 2], trim, { round: 0.008 })), box([t + 0.08, 0.05, d - 2 * t + 0.1], [x - w / 2 + t / 2, h + parapet, z], trim, { round: 0.008 }));
  for (let f = 0; f < floors; f++) for (let c = 0; c < cells; c++) { const cw = (w - 2 * t) / cells, cx = x - w / 2 + t + cw * (c + 0.5), y = base + f * rise; if (c) parts.push(box([0.1, rise - 0.16, d - 2 * t], [cx - cw / 2, y, z], 'wall_paint')); rooms.push({ x: cx, y, z, w: cw - 0.1, h: rise - 0.16, d: d - 2 * t, lit: lit.includes(f * cells + c) }) }
  return { walls, parts, rooms, roof: { x0: x - w / 2 + t, x1: x + w / 2 - t, z0: z - d / 2 + t, z1: z + d / 2 - t, y: h } };
}
const skirting = (x0, x1, z0, z1) => [box([x1 - x0, 0.08, 0.014], [(x0 + x1) / 2, 0, z0 + 0.007], 'painted_white', { round: 0.003 }), box([x1 - x0, 0.08, 0.014], [(x0 + x1) / 2, 0, z1 - 0.007], 'painted_white', { round: 0.003 }), box([0.014, 0.08, z1 - z0], [x0 + 0.007, 0, (z0 + z1) / 2], 'painted_white', { round: 0.003 }), box([0.014, 0.08, z1 - z0], [x1 - 0.007, 0, (z0 + z1) / 2], 'painted_white', { round: 0.003 })];

export const SCENES = {
  room() {
    const W = 6.4, D = 4.8, H = 2.7, t = 0.15, x = W / 2, z = D / 2;
    return { name: 'Cômodo', title: 'Um cômodo com paredes', cutaway: true, fill: { day: [0.10, 0.095, 0.085], night: [0.012, 0.009, 0.007] }, ground: 'studio',
      walls: [wall([0, 0, -z - t / 2], 180, W + 2 * t, H, t, 'wall_render', 'wall_paint', { inset: t }), wall([-x - t / 2, 0, 0], -90, D + 0.04, H, t, 'wall_render', 'wall_paint_deep', { inset: 0.02 }), wall([x + t / 2, 0, 0], 90, D + 0.04, H, t, 'wall_render', 'wall_paint', { inset: 0.02 }), wall([0, 0, z + t / 2], 0, W + 2 * t, H, t, 'wall_render', 'wall_paint', { inset: t })],
      parts: [slab(-x, x, -z, z, 0, 0.12, 'floor_planks')], skirt: true, floors: [{ x0: -x, x1: x, z0: -z, z1: z, y: 0, kind: 'floor' }],
      items: [
        { id: 'sofa', at: [-2.4, 0.35], turn: 90, values: { w: 2.9, chaise: 'right', pillows: 3, place: 0.7 }, seed: 3 }, { id: 'floor_lamp', at: [-2.72, -1.86], turn: 0, on: true },
        { id: 'table', at: [1.45, 0.85], turn: 0, values: { w: 2.0, d: 0.95, shape: 'soft', legs: 'splayed' } }, { id: 'bookshelf', at: [1.85, -2.19], turn: 0, values: { w: 2.4, h: 2.15, base: 'doors', bay: 0.8 }, seed: 5 },
        { id: 'casement', wall: 0, s: 0.95, values: { w: 2.1, h: 1.35, sill: 0.95, leaf: 0.7 } }, { id: 'casement', wall: 1, s: 0.35, values: { w: 1.6, h: 1.4, sill: 1.0, arch: 0.35, bars: 2, metal: 'painted_white' } }],
      cameras: { far: { from: [6.6, 6.0, 9.4], to: [0, 0.62, -0.1], fov: 33 }, near: { from: [2.6, 1.6, 2.3], to: [-1.5, 0.8, -1.2], fov: 46 } }, focus: [0, 1, 0, 4.6] };
  },
  facade() {
    const b = house({ x: 0, z: -4, w: 13, d: 8, floors: 3, rise: 3, cells: 4, base: 0.5, lit: [0, 1, 3, 5, 6, 8, 11] }), items = [];
    for (let f = 1; f < 3; f++) for (let c = 0; c < 4; c++) items.push({ id: 'casement', wall: 0, s: -4.8 + c * 3.2, values: { w: f === 1 ? 1.45 : 1.5, h: f === 1 ? 1.9 : 1.35, sill: f === 1 ? 0.45 : 1.0, bars: f === 1 ? 2 : 1, shutter: f === 1, metal: 'painted_white', timber: 'painted_sage', setback: 0.55 }, y: 0.5 + f * 3, seed: f * 4 + c });
    items.push({ id: 'casement', wall: 0, s: -4.35, y: 0.5, values: { w: 2.6, h: 2.35, sill: 0.25, arch: 0.55, bars: 2, metal: 'painted_white', leaf: 0.65 } }, { id: 'casement', wall: 0, s: 4.35, y: 0.5, values: { w: 2.6, h: 2.35, sill: 0.25, arch: 0.55, bars: 2, metal: 'painted_white', leaf: 0.65 } }, { id: 'casement', wall: 0, s: 0, y: 0.5, values: { w: 1.6, h: 2.6, sill: 0, arch: 0.4, bars: 3, metal: 'painted_white', leaf: 0.75 }, shares: { leaf: 0 } });
    items.push({ id: 'stair_straight', at: [0, 0.46], turn: 0, values: { w: 2.4, h: 0.5, l: 0.6, rail: 'none', tread: 'granite_grey', body: 'concrete_fair' } });
    const band = y => box([13.08, 0.16, 0.07], [0, y, 0.035], 'concrete_fair', { round: 0.01 });
    return { name: 'Fachada', title: 'Uma fachada com vãos', fill: { day: [0, 0, 0], night: [0, 0, 0] }, walls: b.walls, rooms: b.rooms, ground: 'sky',
      parts: [...b.parts, band(3.4), band(6.4), band(9.42), box([13.06, 0.5, 0.05], [0, 0, 0.025], 'concrete_dark', { round: 0.006 }), slab(-12, 12, 0, 3.2, 0, 0.12, 'paving'), box([24, 0.15, 0.14], [0, -0.15, 3.27], 'kerb', { round: 0.015 }), slab(-12, 12, 3.34, 10, -0.13, 0.12, 'asphalt'), slab(-12, 12, -9, 0, -0.01, 0.1, 'concrete_dark')],
      floors: [{ x0: -12, x1: 12, z0: 0, z1: 3.2, y: 0, kind: 'ground' }], items, cameras: { far: { from: [9.5, 6.2, 21], to: [0, 4.7, -0.5], fov: 34 }, near: { from: [2.9, 5.1, 6.0], to: [-0.4, 4.75, 0], fov: 34 } }, focus: [0, 4.6, -1, 9] };
  },
  lot() {
    const b = house({ x: -0.9, z: -4.6, w: 8.4, d: 6.8, floors: 1, rise: 3, cells: 2, base: 0.15, parapet: 0.9, out: 'wall_render_deep', lit: [0, 1], gap: [-7.3, -6.25] }), low = (size, at) => box(size, at, 'wall_render_deep', { round: 0.008 });
    return { name: 'Lote', title: 'Um lote com cerca, casa e escada para o terraço', fill: { day: [0, 0, 0], night: [0, 0, 0] }, walls: b.walls, rooms: b.rooms, ground: 'sky',
      parts: [...b.parts, slab(3.3, 4.72, -7.4, -6.1, 3.15, 0.18, 'concrete_fair'), low([0.12, 1.0, 1.3], [4.72, 3.15, -6.75]), low([1.48, 1.0, 0.12], [4.04, 3.15, -7.4]), box([0.16, 2.97, 0.16], [4.62, 0, -7.32], 'concrete_fair'), slab(-1.7, 0.1, -1.2, 7.4, 0.03, 0.13, 'paving'), slab(-5.1, 5.6, -1.2, 0.9, 0.05, 0.15, 'floor_porcelain_light'), slab(-9, 9, 7.4, 10.0, 0, 0.12, 'paving'), box([18, 0.15, 0.14], [0, -0.15, 10.07], 'kerb', { round: 0.015 }), slab(-9, 9, 10.14, 14, -0.13, 0.12, 'asphalt')],
      grass: [[-9, 9, -9.5, 7.4]], bare: [[-1.7, 0.1, -1.2, 7.4], [-5.1, 5.6, -1.2, 0.9], [-5.1, 3.3, -8, -1.2]],
      floors: [{ x0: -9, x1: 9, z0: -9.5, z1: 7.4, y: 0, kind: 'ground' }, { x0: -5.1, x1: 5.6, z0: -1.2, z1: 0.9, y: 0.05, kind: 'ground' }, { x0: -9, x1: 9, z0: 7.4, z1: 10, y: 0, kind: 'ground' }, { ...b.roof, kind: 'floor' }],
      items: [
        { id: 'casement', wall: 0, s: -2.1, y: 0.15, values: { w: 2.4, h: 2.15, sill: 0, leaf: 0.6, shutter: false, metal: 'alu_bronze' } }, { id: 'casement', wall: 0, s: 2.1, y: 0.15, values: { w: 1.8, h: 1.4, sill: 0.95, metal: 'alu_bronze', bars: 1 } },
        { id: 'stair_straight', at: [4.1, -3.55], turn: 0, values: { w: 1.1, h: 3.15, l: 5.1, structure: 'beams', body: 'iron_black', risers: false, rail: 'both', tread: 'teak' } },
        { id: 'table', at: [-3.3, -0.05], turn: 0, values: { w: 2.0, d: 0.9, legs: 'portal', frame: 'iron_black', top: 'teak' } },
        { id: 'fence_picket', path: [[-7.6, -8.6], [-7.6, 7.0], [-1.95, 7.0]], values: { h: 1.1, cap: 'pyramid' } }, { id: 'fence_picket', path: [[0.35, 7.0], [7.6, 7.0], [7.6, -8.6]], values: { h: 1.1, cap: 'pyramid' } }],
      cameras: { far: { from: [13.5, 9.2, 19.5], to: [0, 0.7, -0.4], fov: 34 }, near: { from: [4.2, 1.7, 10.4], to: [-1.0, 1.1, 1.6], fov: 42 } }, focus: [0, 1, -0.6, 12] };
  },
  street() {
    const A = house({ x: -9.5, z: -7.6, w: 8, d: 7, floors: 2, cells: 2, base: 0.5, out: 'wall_render', lit: [0, 3] }), B = house({ x: 0, z: -7.9, w: 9, d: 7, floors: 1, cells: 2, base: 0.32, parapet: 0.7, out: 'wall_render_deep', lit: [0, 1] }), C = house({ x: 9.6, z: -7.6, w: 7.6, d: 7, floors: 2, cells: 2, base: 0.5, out: 'wall_paint_deep', lit: [1, 2] }), items = [], win = (wallAt, s, y, values) => items.push({ id: 'casement', wall: wallAt, s, y, values });
    for (const f of [0, 1]) for (const c of [-1, 1]) { win(0, c * 2, 0.5 + f * 3, { w: 1.7, h: f ? 1.3 : 1.7, sill: f ? 1.0 : 0.6, bars: 1, shutter: f === 1, metal: 'painted_white', timber: 'painted_navy' }); win(8, c * 1.9, 0.5 + f * 3, { w: 1.4, h: 1.5, sill: 0.9, metal: 'graphite', leaf: 0.7 }) }
    win(4, -2.2, 0.32, { w: 2.2, h: 1.6, sill: 0.85, arch: 0.35, bars: 2, metal: 'painted_white', leaf: 0.55 }); win(4, 2.2, 0.32, { w: 2.2, h: 1.6, sill: 0.85, arch: 0.35, bars: 2, metal: 'painted_white', leaf: 0.55 });
    items.push({ id: 'fence_picket', path: [[-13.4, -1.5], [-5.6, -1.5]], values: { h: 1.0, head: 'round', cap: 'ball' } }, { id: 'fence_picket', path: [[-5.0, -1.5], [-0.9, -1.5]], values: { h: 1.25, head: 'gothic', kerb: 0.3, dip: 0.12, stone: 'granite_beige', wood: 'painted_sage' } }, { id: 'fence_picket', path: [[0.9, -1.5], [5.0, -1.5]], values: { h: 1.25, head: 'gothic', kerb: 0.3, dip: 0.12, stone: 'granite_beige', wood: 'painted_sage' } }, { id: 'fence_picket', path: [[5.8, -1.5], [13.4, -1.5]], values: { h: 1.4, slat: 0.1, gap: 0.02, head: 'flat', cap: 'flat', wood: 'teak' } });
    const dash = Array.from({ length: 9 }, (_, k) => slab(-13 + k * 3.2, -11.2 + k * 3.2, 4.55, 4.67, -0.127, 0.004, 'road_paint'));
    return { name: 'Rua', title: 'Um trecho de rua', fill: { day: [0, 0, 0], night: [0, 0, 0] }, walls: [...A.walls, ...B.walls, ...C.walls], rooms: [...A.rooms, ...B.rooms, ...C.rooms], ground: 'sky',
      parts: [...A.parts, ...B.parts, ...C.parts, slab(-15, 15, -1.3, 1.2, 0, 0.12, 'paving'), box([30, 0.15, 0.14], [0, -0.15, 1.27], 'kerb', { round: 0.015 }), slab(-15, 15, 1.34, 7.9, -0.13, 0.12, 'asphalt'), box([30, 0.15, 0.14], [0, -0.15, 7.97], 'kerb', { round: 0.015 }), slab(-15, 15, 8.04, 10.6, 0, 0.12, 'paving'), slab(-0.8, 0.8, -4.4, -1.3, 0.02, 0.12, 'paving'), ...dash],
      grass: [[-15, 15, -11.5, -1.3]], bare: [[-13.5, -5.5, -11.1, -4.1], [-4.5, 4.5, -11.4, -4.4], [5.8, 13.4, -11.1, -4.1], [-0.8, 0.8, -4.4, -1.3]], floors: [{ x0: -15, x1: 15, z0: -11.5, z1: 1.2, y: 0, kind: 'ground' }, { x0: -15, x1: 15, z0: 8.04, z1: 10.6, y: 0, kind: 'ground' }], items,
      cameras: { far: { from: [15.5, 9.0, 21], to: [0.4, 1.2, -2.6], fov: 36 }, near: { from: [4.4, 1.65, 3.6], to: [-3.6, 1.5, -3.4], fov: 46 } }, focus: [0, 2, -2.5, 16] };
  },
};
/** Where one object is looked at alone. An opening is shown in a piece of wall, a fence round a corner, a stair up to its floor. */
export function bench(recipe) {
  const s = { name: 'Objeto', title: '', walls: [], parts: [], floors: [{ x0: -30, x1: 30, z0: -30, z1: 30, y: 0, kind: 'floor' }], ground: 'studio', fill: { day: [0, 0, 0], night: [0.01, 0.01, 0.012] }, items: [{ id: recipe.id, at: [0, 0], turn: 0 }] };
  if (recipe.place === 'opening' && recipe.cut?.d) s.items[0].y = 0.7;
  else if (recipe.place === 'opening') { s.items = [{ id: recipe.id, wall: 0, s: 0 }]; s.follow = true; s.walls = [wall([0, 0, 0], 0, 3, 3, 0.15, 'wall_render', 'wall_paint')] }
  if (recipe.place === 'flight') s.arrive = true;
  if (recipe.place === 'run') s.items = [{ id: recipe.id, y: recipe.rest === 'ceiling' ? 0.7 : 0, path: /fences|guards/.test(recipe.group) ? [[-3.4, 0], [1.4, 0], [1.4, -2.6]] : [[-1.7, 0], [1.3, 0], [1.3, -1.7]] }];
  s.against = recipe.against ?? { facade: 'outside', wall: 'inside' }[recipe.place]; s.deep = typeof recipe.mount === 'undefined'; if (typeof recipe.mount === 'number') s.items[0].y = recipe.mount;
  return s;
}
/** Somebody 1.75 m tall, to judge sizes by. */
export const person = (() => {
  const p = (shape, size, at, more = {}) => ({ part: 0, copy: 0, shape, size, at, turn: [0, 0, 0], round: 0, material: 'person', levels: [0, 2], ...more });
  return [p('ball', [0.108], [0, 1.642, 0.01]), p('cyl', [0.058, 0.12, 0.05], [0, 1.45, 0]), p('puff', [0.42, 0.5, 0.22], [0, 1.0, 0], { round: 0.1, crown: 0.02 }), p('puff', [0.35, 0.24, 0.21], [0, 0.82, 0], { round: 0.1, crown: 0.015 }), ...[-1, 1].flatMap(s => [p('cyl', [0.045, 0.84, 0.082], [s * 0.088, 0.05, 0]), p('puff', [0.092, 0.075, 0.26], [s * 0.09, 0, 0.045], { round: 0.035, crown: 0.01 }), p('cyl', [0.03, 0.62, 0.046], [s * 0.247, 0.82, 0], { turn: [0, 0, s * 4] }), p('ball', [0.044], [s * 0.27, 0.8, 0.01])])];
})();
