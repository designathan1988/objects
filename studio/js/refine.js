// The finish of a mesh beside the page's own work: a worker makes the triangles again and finishes them (wear.js), so that a handle is dragged without a hitch and the edges, breaks and masks come when the hand rests.
import { mesh, Bucket } from './mesh.js';
import { assemble } from './run.js';
import { finish } from './wear.js';

/** One piece of an object: its parts, what its materials are, how many triangles it may have. Gives [[key, { position, normal, uv, colour, index }]], cut to size. */
export function refined({ parts, places, bites, level, each, book, most, seed, grounded }) {
  const spans = [], kept = places ? assemble(places, level, each, new Map(), spans, bites) : mesh(parts, level, each, new Map(), spans), done = finish(kept, spans, { book: name => book[name.split('#')[0]], most, seed, grounded, level, Bucket });
  return [...done].filter(([, b]) => b.indices).map(([key, b]) => [key, { position: b.position.slice(0, b.vertices * 3), normal: b.normal.slice(0, b.vertices * 3), uv: b.uv.slice(0, b.vertices * 2), colour: b.colour.slice(0, b.vertices * 4), index: b.index.slice(0, b.indices), vertices: b.vertices, indices: b.indices }]);
}
if (typeof WorkerGlobalScope !== 'undefined' && self instanceof WorkerGlobalScope) self.onmessage = ({ data }) => {
  try { const done = data.pieces.map(refined); self.postMessage({ ask: data.ask, done }, done.flatMap(p => p.flatMap(([, b]) => [b.position.buffer, b.normal.buffer, b.uv.buffer, b.colour.buffer, b.index.buffer]))) } catch (e) { self.postMessage({ ask: data.ask, fault: e.message }) }
};
