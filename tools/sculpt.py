"""Measures a real sculpture or an anatomical model of a free licence, and writes what a recipe needs to build one like it: a net of measured points for each of the three levels, and one relief picture with all that is finer than the net.
Nothing is imported: the model stays outside the project. What comes in are sizes (whole numbers, in shares of the height) that a recipe multiplies by its own, and a picture like those of tools/carve.py.
Usage: python3 tools/sculpt.py name ...      reads tools/sculpt.json; models are kept in sheets/work/sculpt/<asset>/ (git does not keep them). Needs numpy, scipy, trimesh, embreex and Pillow, only to measure.
One piece of tools/sculpt.json:
  "asset"    folder of the model; "from": its page, its holder and its licence
  "turn"     degrees about y so that it looks along +z;  "cut": [low, high] in shares of its height: what is measured
  "axis"     [[share of the height, x, z, tilt] ...]: a line inside the body, from its foot to its crown, and how far the feelers point up (90: straight up) from there
  "front"    how much denser the columns stand in front than behind;  "nets": [[columns, rows] ...] for near, medium and far
  "side"     size of the relief picture"""
import json, math, os, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOK, KEPT, OUT = os.path.join(ROOT, "tools", "sculpt.json"), os.path.join(ROOT, "sheets", "work", "sculpt"), os.path.join(ROOT, "tools", "families", "measures")
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def model(asset, turn=0.0, keep=None):
    """The model, one metre high, standing on y = 0 in the middle, and its own relief picture where it has one."""
    import trimesh
    folder = os.path.join(KEPT, asset)
    name = next(f for e in (".gltf", ".glb", ".obj", ".stl", ".ply") for f in sorted(os.listdir(folder)) if f.lower().endswith(e))
    m = trimesh.load(os.path.join(folder, name), process=False)
    m = m.to_geometry() if isinstance(m, trimesh.Scene) else m
    a = math.radians(turn)
    v = m.vertices @ np.array([[math.cos(a), 0, -math.sin(a)], [0, 1, 0], [math.sin(a), 0, math.cos(a)]])
    low, high = v.min(0), v.max(0)
    v = (v - [(low[0] + high[0]) / 2, low[1], (low[2] + high[2]) / 2]) / (high[1] - low[1])
    uv = getattr(m.visual, "uv", None)
    out = trimesh.Trimesh(v, m.faces, process=False)
    relief = [os.path.join(folder, "textures", f) for f in os.listdir(os.path.join(folder, "textures"))] if os.path.isdir(os.path.join(folder, "textures")) else []
    relief = next((f for f in relief if "nor_gl" in f), None)
    return out, uv, relief


def within(m, plan):
    """Only what is to be measured: between two heights, and not what the boxes in "without" hold (a base, a neighbour, a second figure)."""
    low, high = plan.get("cut", [-9, 9])
    c = m.triangles_center
    keep = (c[:, 1] > low) & (c[:, 1] < high)
    for x0, y0, z0, x1, y1, z1 in plan.get("without", []):
        keep &= ~((c > [x0, y0, z0]) & (c < [x1, y1, z1])).all(1)
    import trimesh
    return m if keep.all() else trimesh.Trimesh(m.vertices, m.faces[keep], process=False)


def outward(m, start, way):
    """Where feelers from inside leave the body for good: the last place each one meets."""
    far = 4.0
    place, ray, tri = m.ray.intersects_location(start + way * far, -way, multiple_hits=False)
    hit = np.full(len(start), np.nan)
    hit[ray] = far - np.linalg.norm(place - (start + way * far)[ray], axis=1)
    return hit


def feel(m, plan, columns, rows):
    """The net: rows from the foot to the crown, every one going once round, denser where the body bends most and in front."""
    axis = np.array(plan["axis"], float)
    fine_r, fine_c = 1200, 360
    t = np.linspace(0, 1, fine_r)
    knots = np.linspace(0, 1, len(axis))
    lay = lambda k: np.interp(t, knots, axis[:, k])
    o = np.stack([lay(1), lay(0), lay(2)], -1)
    tilt = np.radians(lay(3))
    turn = np.linspace(-math.pi, math.pi, fine_c, endpoint=False)
    way = np.stack([np.cos(tilt)[:, None] * np.sin(turn), np.sin(tilt)[:, None] * np.ones(fine_c), np.cos(tilt)[:, None] * np.cos(turn)], -1)
    start = np.repeat(o[:, None], fine_c, 1)
    r = outward(m, start.reshape(-1, 3), way.reshape(-1, 3)).reshape(fine_r, fine_c)
    from scipy import ndimage as nd
    if np.isnan(r).any():  # a feeler that found nothing takes its neighbours' word
        gap = np.isnan(r)
        r = r[tuple(nd.distance_transform_edt(gap, return_distances=False, return_indices=True))]
    at = start + way * r[..., None]
    # every column spreads its own rows, and then every row its own columns, by how far the body runs and how sharply it bends there: so a line of the net comes to lie along every ridge
    sharp = plan.get("sharp", 1.0)

    def spread(net, many, weight, round_):
        """Along the first axis: `many` places, the work of each of them the same."""
        near = nd.gaussian_filter1d(net, 2, axis=0, mode="wrap" if round_ else "nearest")
        step = np.linalg.norm(np.diff(net, axis=0, append=net[:1] if round_ else net[-1:]), axis=2)
        step = np.minimum(step, 4 * np.median(step))
        way = unit(np.diff(near, axis=0, append=near[:1] if round_ else near[-1:]))
        bend = np.linalg.norm(np.diff(way, axis=0, append=way[:1] if round_ else way[-1:]), axis=2)
        if not round_:
            bend[-2:] = 0
        bend = np.minimum(bend, 0.5)
        pace = step / step.sum(0).mean() + sharp * 0.5 * bend / np.maximum(bend.sum(0).mean(), 1e-9)
        pace = nd.gaussian_filter1d(pace, len(net) / 260, axis=0, mode="wrap" if round_ else "nearest")
        pace = nd.gaussian_filter1d(pace, net.shape[1] / 60, axis=1, mode="nearest" if round_ else "wrap") * weight
        pace = pace / pace.sum(0) + 0.25 / len(net)
        cum = np.concatenate([np.zeros((1, net.shape[1])), np.cumsum(pace, 0)]); cum /= cum[-1]
        full = np.concatenate([net, net[:1] if round_ else net[-1:]])
        return np.stack([np.stack([np.interp(np.interp(np.linspace(0, 1, many), cum[:, c], np.arange(len(net) + 1)), np.arange(len(net) + 1), full[:, c, k]) for c in range(net.shape[1])], 1) for k in range(3)], -1)

    dense = 1 + (plan.get("front", 2.0) - 1) * np.exp(-(np.abs(turn) / 1.15) ** 4)
    part = spread(at, rows, 1.0, False)
    grid = spread(part.transpose(1, 0, 2), columns, dense[:, None], True).transpose(1, 0, 2)
    grid[:, -1] = grid[:, 0]
    if axis[-1, 3] >= 89:
        grid[-1] = grid[-1].mean(0)
    return grid


def smooth_net(grid, wide, high, closed=True):
    """The net drawn as the engine draws it: a bicubic surface through its points."""
    from scipy.interpolate import RectBivariateSpline
    rows, columns = grid.shape[:2]
    a, b = np.linspace(0, 1, rows), np.linspace(0, 1, columns)
    pad = 4
    round_ = np.concatenate([grid[:, -1 - pad:-1], grid, grid[:, 1:1 + pad]], 1) if closed else grid
    bb = np.concatenate([b[:pad] - 0 - pad * (b[1] - b[0]), b, b[-1] + (np.arange(pad) + 1) * (b[1] - b[0])]) if closed else b
    v, u = (np.arange(high) + 0.5) / high, (np.arange(wide) + 0.5) / wide
    f = [RectBivariateSpline(a, bb, round_[..., k], kx=1, ky=1) for k in range(3)]
    p = np.stack([g(v, u) for g in f], -1)
    f3 = [RectBivariateSpline(a, bb, round_[..., k], kx=3, ky=3) for k in range(3)]
    du, dv = np.stack([g(v, u, dy=1) for g in f3], -1), np.stack([g(v, u, dx=1) for g in f3], -1)
    return p, du, dv


def relief(m, uv, own, grid, side, name):
    """What the net leaves out, as a picture: which way the true surface looks, seen from the net, and how open it lies."""
    from PIL import Image
    from scipy import ndimage as nd
    import trimesh
    high = side
    p, du, dv = smooth_net(grid, side, high)
    n = unit(np.cross(du, dv))
    if (n[..., 2] * p[..., 2]).mean() < 0:
        n = -n
    tu = unit(du - n * (du * n).sum(-1, keepdims=True))
    tv = unit(np.cross(n, tu))
    tv *= np.sign((tv * dv).sum(-1, keepdims=True) + 1e-12)
    P, N = p.reshape(-1, 3), n.reshape(-1, 3)
    reach = 0.05
    place, ray, tri = m.ray.intersects_location(P + N * reach, -N, multiple_hits=False)
    far = np.full(len(P), 9.0)
    far[ray] = np.linalg.norm(place - (P + N * reach)[ray], axis=1)
    tris, where = np.full(len(P), -1), np.zeros((len(P), 3))
    good = far[ray] < 2 * reach
    tris[ray[good]], where[ray[good]] = tri[good], place[good]
    bary = trimesh.triangles.points_to_barycentric(m.triangles[tris[tris >= 0]], where[tris >= 0])
    look = np.array(N)
    vn = m.vertex_normals
    true = unit((vn[m.faces[tris[tris >= 0]]] * bary[..., None]).sum(1))
    if own is not None and uv is not None:  # the finest relief the sculptor's own picture carries
        pic = np.asarray(Image.open(own).convert("RGB"), np.float32) / 127.5 - 1
        f = m.faces[tris[tris >= 0]]
        st = (uv[f] * bary[..., None]).sum(1)
        h, w = pic.shape[:2]
        s = np.stack([nd.map_coordinates(pic[..., k], [(1 - st[:, 1]) % 1 * h - 0.5, st[:, 0] % 1 * w - 0.5], order=1, mode="wrap") for k in range(3)], -1)
        e1, e2 = m.vertices[f[:, 1]] - m.vertices[f[:, 0]], m.vertices[f[:, 2]] - m.vertices[f[:, 0]]
        d1, d2 = uv[f[:, 1]] - uv[f[:, 0]], uv[f[:, 2]] - uv[f[:, 0]]
        det = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]
        det = np.where(np.abs(det) < 1e-14, 1e-14, det)[:, None]
        T = (e1 * d2[:, 1:2] - e2 * d1[:, 1:2]) / det
        B = (e2 * d1[:, 0:1] - e1 * d2[:, 0:1]) / det
        T = unit(T - true * (T * true).sum(-1, keepdims=True))
        B = unit(B - true * (B * true).sum(-1, keepdims=True))
        true = unit(T * s[:, 0:1] + B * s[:, 1:2] + true * s[:, 2:3])
    look[tris >= 0] = true
    look = look.reshape(high, side, 3)
    q = np.stack([(look * tu).sum(-1), (look * tv).sum(-1), (look * n).sum(-1)], -1)
    q[..., 2] = np.maximum(q[..., 2], 0.18)
    q = unit(q)
    # how open every place of the model lies: felt from its own corners, then laid into the picture
    rng = np.random.default_rng(7)
    ways = unit(rng.normal(size=(72, 3)))
    few = side // 4
    pp, dd, ee = smooth_net(grid, few, few)
    base = (where.reshape(high, side, 3)[2::4, 2::4], look[2::4, 2::4], (tris.reshape(high, side) >= 0)[2::4, 2::4])
    at_, up_ = np.where(base[2][..., None], base[0], p[2::4, 2::4]).reshape(-1, 3), base[1].reshape(-1, 3)
    open_, sum_ = np.zeros(len(at_)), np.zeros(len(at_))
    for w in ways:
        c = up_ @ w
        on = c > 0.05
        hit = m.ray.intersects_any(at_[on] + up_[on] * 0.002, np.tile(w, (on.sum(), 1)))
        open_[on] += c[on] * ~hit
        sum_[on] += c[on]
    ao = (open_ / np.maximum(sum_, 1e-6)).reshape(few, few)
    ao = nd.zoom(nd.gaussian_filter(ao, 0.7, mode="nearest"), side / few, order=1)
    ao = np.clip(ao, 0, 1) ** 0.8
    rgba = np.dstack([q[..., 0] * 0.5 + 0.5, q[..., 1] * 0.5 + 0.5, ao, np.ones((high, side))])[::-1]
    Image.fromarray((np.clip(rgba, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA").save(os.path.join(ROOT, "objects", "textures", f"carved_{name}.png"), optimize=True)
    return float(np.median(np.abs(far[ray][good] - reach))), float((tris < 0).mean())


def measure(name):
    plan = json.load(open(BOOK))[name]
    m, uv, own = model(plan["asset"], plan.get("turn", 0))
    m = within(m, plan)
    nets = [feel(m, plan, *n) for n in plan["nets"]]
    off, blind = relief(m, uv, own, nets[0], plan.get("side", 1024), name)
    os.makedirs(OUT, exist_ok=True)
    json.dump(dict(source=plan["from"], unit=10000, nets=[dict(across=g.shape[1], points=np.round(g * 10000).astype(int).reshape(-1, 3).tolist()) for g in nets]), open(os.path.join(OUT, name + ".json"), "w"), separators=(",", ":"))
    print(f"{name}: {len(m.faces)} triangles measured; nets {[g.shape[:2] for g in nets]}; the net lies {off * 1000:.2f} thousandths of the height off, {blind:.1%} of the picture felt nothing")


if __name__ == "__main__":
    for n in sys.argv[1:]:
        measure(n)
