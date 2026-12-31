"""Measures a real sculpture or an anatomical model of a free licence, and writes what a recipe needs to build one like it: a net of measured points for each of the three levels, and one relief picture with all that is finer than the net.
Nothing is imported: the model stays outside the project. What comes in are sizes (whole numbers, in shares of the height) that a recipe multiplies by its own, and a picture like those of tools/carve.py.
Usage: python3 tools/sculpt.py name ...      reads tools/sculpt.json; models are kept in sheets/work/sculpt/<asset>/ (git does not keep them). Needs numpy, scipy, trimesh, embreex and Pillow, only to measure.
One piece of tools/sculpt.json:
  "asset"    folder of the model; "from": its page, its holder and its licence
  "turn"     degrees about y so that it looks along +z, "tip" degrees about x after it (90: what was up looks along +z);  "cut": [low, high] in shares of its height: what is measured
  "axis"     [[share of the height, x, z, tilt] ...]: a line inside the body, from its foot to its crown, and how far the feelers point up (90: straight up) from there
  "face"     degrees from which an open face, a cliff, is looked at (45: half from above), and "trim" [left, right, low, high]: the shares of it that are measured
  "front"    how much denser the columns stand in front than behind;  "nets": [[columns, rows] ...] for near, medium and far
  "rings"    [[columns, rows] ...] for a fish: its body in rings, its fins in a picture of its side, card_<name>.png
  "each"     [share, share, null]: every body by itself (the bones of a skeleton), but for those with less than this share of the surface; null: all as one. "quads" then says how many triangles;  "skin": bodies with more than this share are covered evenly all the same
  "side"     size of the relief picture
  "stout"    how much stouter (shares of the height) the body is made while its surface is shared out;  "pictured": 3 where the far net has the relief too, because it serves near for small ones;  "back": true for what stands open behind;  "ball": the widest hole in a hollow cast;  "lid": boards [x0, y0, z0, x1, y1, z1] over larger ones
  "floor"    a shell that stands open below: how high its foot is looked at, to close it with a floor of that shape
  "eighth"   1 or -1: a capital made whole from the right or the left half of the face that looks along +z
  "sorts"    [[bodies of the first material], [of the second] ...]: all measured as one, each mesh then of the material of what lies nearest
  "shade"    how much of the darkness in the hollows is kept (1: all)
  "grow"     what is worn over the body: the same body so much stouter (shares of the height)
  "paint"    true: its own colours too, as <name>_colour, _normal and _orm; "tones" and "looks" paint it anew
  "quads"    [near, medium, far]: how many four-sided meshes (a fourth number: for small ones seen from afar). Then the body is covered with even nets that fit together, whatever its limbs, wings and folds, and needs no axis"""
import json, math, os, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOK, KEPT, OUT = os.path.join(ROOT, "tools", "sculpt.json"), os.path.join(ROOT, "sheets", "work", "sculpt"), os.path.join(ROOT, "tools", "families", "measures")
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def model(asset, turn=0.0, tip=0.0):
    """The model, one metre high, standing on y = 0 in the middle, and its own relief picture where it has one."""
    import trimesh
    folder = os.path.join(KEPT, asset)
    name = next(f for e in (".gltf", ".glb", ".obj", ".stl", ".ply") for f in sorted(os.listdir(folder)) if f.lower().endswith(e))
    m = trimesh.load(os.path.join(folder, name), process=False)
    m = m.to_geometry() if isinstance(m, trimesh.Scene) else m
    a = math.radians(turn)
    v = m.vertices @ np.array([[math.cos(a), 0, -math.sin(a)], [0, 1, 0], [math.sin(a), 0, math.cos(a)]])
    b = math.radians(tip)
    v = v @ np.array([[1, 0, 0], [0, math.cos(b), math.sin(b)], [0, -math.sin(b), math.cos(b)]])
    low, high = v.min(0), v.max(0)
    v = (v - [(low[0] + high[0]) / 2, low[1], (low[2] + high[2]) / 2]) / (high[1] - low[1])
    uv = getattr(m.visual, "uv", None)
    out = trimesh.Trimesh(v, m.faces, process=False)
    relief = [os.path.join(folder, "textures", f) for f in os.listdir(os.path.join(folder, "textures"))] if os.path.isdir(os.path.join(folder, "textures")) else []
    relief = next((f for f in relief if "nor_gl" in f), None)
    mat = getattr(m.visual, "material", None)
    model.paint = getattr(mat, "baseColorTexture", None) or getattr(mat, "image", None)  # its colours, where a recipe asks for them
    if relief is None and getattr(mat, "normalTexture", None) is not None:
        relief = mat.normalTexture
    return out, uv, relief


def pieces(m):
    """The bodies a model is made of, largest first: for each its triangles."""
    import trimesh
    w = trimesh.Trimesh(m.vertices, m.faces, process=False)
    w.merge_vertices(merge_tex=True, merge_norm=True)
    c = trimesh.graph.connected_components(w.face_adjacency, nodes=np.arange(len(w.faces)))
    return sorted(c, key=lambda k: -w.area_faces[k].sum())


def within(m, plan):
    """Only what is to be measured: between two heights, not what the boxes in "without" hold (a base, a pole, a second figure) nor what reaches into those in "not_in", and not the bodies in "drop", or none but those in "only", counted from the largest. "alone": true measures what is left by itself, one high and standing in the middle; "long": true, as long as one, its middle at nought: fish."""
    low, high = plan.get("cut", [-9, 9])
    c = m.triangles_center
    keep = (c[:, 1] > low) & (c[:, 1] < high)
    for x0, y0, z0, x1, y1, z1 in plan.get("without", []):
        keep &= ~((c > [x0, y0, z0]) & (c < [x1, y1, z1])).all(1)
    for x0, y0, z0, x1, y1, z1 in plan.get("not_in", []):  # nor any triangle with a corner in one of these
        keep &= ~((m.vertices > [x0, y0, z0]) & (m.vertices < [x1, y1, z1])).all(1)[m.faces].any(1)
    if "drop" in plan:
        all_ = pieces(m)
        for k in plan["drop"]:
            keep[all_[k]] = False
    if "only" in plan:
        all_ = pieces(m)
        keep &= np.isin(np.arange(len(m.faces)), np.concatenate([all_[k] for k in plan["only"]]))
    import trimesh
    if not keep.all():
        m = trimesh.Trimesh(m.vertices, m.faces[keep], process=False)
    if plan.get("alone") or plan.get("long"):
        used = m.vertices[np.unique(m.faces)]
        lo, hi = used.min(0), used.max(0)
        m = trimesh.Trimesh((m.vertices - [(lo[0] + hi[0]) / 2, lo[1], (lo[2] + hi[2]) / 2]) / (max(hi - lo) if plan.get("long") else hi[1] - lo[1]), m.faces, process=False)
        if plan.get("long"):  # as long as one, its middle at nought
            m = trimesh.Trimesh(m.vertices - [0, (hi[1] - lo[1]) / 2 / max(hi - lo), 0], m.faces, process=False)
    return m


def eightfold(m, side):
    """A capital is the same eight times over: the best half of its best face (the one at +z; `side` 1: the half towards +x) is cut out, mirrored and set round, and what time broke elsewhere is whole again."""
    import trimesh
    m = trimesh.Trimesh(m.vertices, m.faces, process=False)
    for n in ((side, 0, 0), (-side, 0, 1)):  # what lies on the far side of a plane through the axis goes, a triangle that crosses it is cut
        v, f = np.asarray(m.vertices), np.asarray(m.faces)
        off = v @ np.array(n, float); near = off[f] >= 0
        more, faces = [], [f[near.all(1)]]
        for c in f[near.any(1) & ~near.all(1)]:
            line = []
            for a, b in zip(c, np.roll(c, -1)):
                if off[a] >= 0:
                    line.append(a)
                if (off[a] >= 0) != (off[b] >= 0):
                    t = off[a] / (off[a] - off[b]); line.append(len(v) + len(more)); more.append(v[a] * (1 - t) + v[b] * t)
            faces.append(np.array([[line[0], line[k], line[k + 1]] for k in range(1, len(line) - 1)]))
        m = trimesh.Trimesh(np.concatenate([v, more]), np.concatenate(faces), process=False)
        m.remove_unreferenced_vertices()
    v, f, out, faces = m.vertices, m.faces, [], []
    for q in range(4):
        a = math.pi / 2 * q
        turn_ = np.array([[math.cos(a), 0, -math.sin(a)], [0, 1, 0], [math.sin(a), 0, math.cos(a)]])
        for k in (1, -1):
            faces.append(f[:, ::k] + sum(map(len, out))); out.append((v * [k, 1, 1]) @ turn_)
    return trimesh.Trimesh(np.concatenate(out), np.concatenate(faces), process=False)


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


def face_of(m, plan, columns, rows):
    """An open face, a cliff: looked at along its own slope, on an even grid. Its sides are straight, so that the next one, seen in a mirror, joins it."""
    from scipy import ndimage as nd
    t = math.radians(plan["face"])
    n, up = np.array([0, math.sin(t), math.cos(t)]), np.array([0, math.cos(t), -math.sin(t)])
    u0, u1, v0, v1 = plan.get("trim", [0.05, 0.95, 0.03, 0.97])
    x, y, far = m.vertices[:, 0], m.vertices @ up, (m.vertices @ n).max() + 0.1
    U, V = np.meshgrid(x.min() + (x.max() - x.min()) * np.linspace(u0, u1, 400), y.min() + (y.max() - y.min()) * np.linspace(v0, v1, 400))
    start = U.reshape(-1, 1) * [1, 0, 0] + V.reshape(-1, 1) * up + n * far
    at, ray, _ = m.ray.intersects_location(start, np.tile(-n, (len(start), 1)), multiple_hits=False)
    high = np.full(len(start), np.nan)
    high[ray] = at @ n
    high = high.reshape(U.shape)
    gap = np.isnan(high)
    high = high[tuple(nd.distance_transform_edt(gap, return_distances=False, return_indices=True))]
    high = np.where(nd.binary_dilation(gap, iterations=6), nd.gaussian_filter(high, 5), nd.median_filter(high, 5))
    r, c = np.meshgrid(np.linspace(0, 399, rows), np.linspace(0, 399, columns), indexing="ij")
    take = lambda a: nd.map_coordinates(a, [r, c], order=1)
    return take(U)[..., None] * [1, 0, 0] + take(V)[..., None] * up + take(high)[..., None] * n


def smooth_net(grid, wide, high, closed=True, chain=False):
    """The net as the engine draws it: flat between its points, its normals those of recipe.py `shelled`, melting from point to point."""
    from scipy import ndimage as nd
    sys.path.insert(0, ROOT)
    from recipe import shelled
    rows, columns = grid.shape[:2]
    said = np.concatenate([grid[:1], grid, grid[-1:]]) if columns == 2 and chain else grid  # as it stands among others in one chain (chained)
    made = shelled(dict(part=0, shape="shell", size=[0.002], path=np.round(said, 4).reshape(-1, 3).tolist(), across=columns, steps=1), 0)
    normal = np.array(made[5], float).reshape(len(said), columns, 3)[1 if len(said) > rows else 0:][:rows]
    v, u = np.meshgrid((np.arange(high) + 0.5) / high * (rows - 1), (np.arange(wide) + 0.5) / wide * (columns - 1), indexing="ij")
    at = lambda f: np.stack([nd.map_coordinates(f[..., k], [v, u], order=1, mode="nearest") for k in range(3)], -1)
    r, c = np.minimum(v.astype(int), rows - 2), np.minimum(u.astype(int), columns - 2)
    fv, fu = (v - r)[..., None], (u - c)[..., None]
    du = (grid[r, c + 1] - grid[r, c]) * (1 - fv) + (grid[r + 1, c + 1] - grid[r + 1, c]) * fv
    dv = (grid[r + 1, c] - grid[r, c]) * (1 - fu) + (grid[r + 1, c + 1] - grid[r, c + 1]) * fu
    return at(grid), du, dv, unit(at(normal))


def relief(m, uv, own, grid, side, name):
    """What the net leaves out, as a picture: which way the true surface looks, seen from the net, and how open it lies."""
    from PIL import Image
    from scipy import ndimage as nd
    import trimesh
    high = side
    p, du, dv, n = smooth_net(grid, side, high)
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
        pic = np.asarray((Image.open(own) if isinstance(own, str) else own).convert("RGB"), np.float32) / 127.5 - 1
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


# ---------------------------------------------------------------- bodies with limbs, wings and folds: nets that fit together without a gap
def lighter(m, most):
    """The same body in fewer triangles, every place of it one corner."""
    import fast_simplification
    import trimesh
    w = trimesh.Trimesh(m.vertices, m.faces, process=False)
    w.merge_vertices(merge_tex=True, merge_norm=True)
    if len(w.faces) > most:
        v, f = fast_simplification.simplify(w.vertices.astype(np.float32), w.faces.astype(np.int32), 1 - most / len(w.faces))
        w = trimesh.Trimesh(v, f, process=False)
        w.merge_vertices()
    w.update_faces(w.nondegenerate_faces())
    big = [np.asarray(c) for c in trimesh.graph.connected_components(w.face_adjacency, nodes=np.arange(len(w.faces)))]
    area = w.area_faces
    keep = np.concatenate([c for c in big if area[c].sum() > 0.0004 * area.sum()])
    w.update_faces(np.isin(np.arange(len(w.faces)), keep))
    w.remove_unreferenced_vertices()
    return w


def off_from(m, points):
    """How far the points lie from a body: a few at a time, for a far one asks for much of it."""
    import trimesh
    return np.concatenate([trimesh.proximity.closest_point(m, points[k:k + 100])[1] for k in range(0, len(points), 100)])


def stout(w, plan):
    """The same body a little stouter all round and closed, to share out its surface on: so nothing thin (a tail, a brim, a hand) falls apart. The points go back to the true surface afterwards."""
    from scipy import ndimage as nd
    from skimage.measure import marching_cubes
    import trimesh
    more, pitch = plan.get("stout", 0.006), plan.get("grain", 0.0042)
    dots = trimesh.sample.sample_surface(w, int(w.area / pitch ** 2 * 3), seed=5)[0]
    ball = plan.get("ball", 0.016)  # what a ball of this size cannot reach from outside lies within: a hollow cast with holes for a pole or a bolt
    room = more + ball + 5 * pitch  # the ball must be able to roll all round it
    low = w.vertices.min(0) - room
    size = np.ceil((w.vertices.max(0) + room - low) / pitch).astype(int)
    full = np.zeros(size, bool)
    full[tuple(((dots - low) / pitch).astype(int).T)] = True
    far = nd.distance_transform_edt(~full) * pitch
    body = far <= more
    for x0, y0, z0, x1, y1, z1 in plan.get("lid", []):  # a board over a large opening
        a, b = (np.clip(((np.array(q) - low) / pitch).astype(int), 0, size) for q in ((x0, y0, z0), (x1, y1, z1)))
        body[a[0]:b[0], a[1]:b[1], a[2]:b[2]] = True
    if plan.get("floor"):  # a shell that stands open below: closed with a floor of the shape its foot has
        k, up = int(round(room / pitch)), max(2, int(round(plan["floor"] / pitch)))
        foot = nd.binary_fill_holes(nd.binary_closing(np.pad(body[:, k:k + up].any(1), 30), iterations=25))[30:-30, 30:-30]
        body[:, k:k + 3] |= foot[:, None]
    if plan.get("closed", True):  # hollow scans stand open below, or behind: a board closes them while they are filled
        k = int(round(room / pitch))
        for axis, end in ((1, 0),) + (((2, 0),) if plan.get("back") else ()):
            board = np.zeros_like(body)
            at = [slice(None)] * 3
            at[axis] = k - 2 if end == 0 else -k + 2
            shade = body.any(axis)
            board[tuple(at)] = nd.binary_fill_holes(nd.binary_closing(shade, iterations=6))
            body = nd.binary_fill_holes(body | board) & ~(board & ~body)
        body = nd.binary_opening(body, iterations=1) | (far <= more)
        clear = far > more + ball if ball else np.ones_like(body)
        named, _ = nd.label(clear)
        rim = np.unique(np.concatenate([named[k].ravel() for k in (0, -1)] + [named[:, k].ravel() for k in (0, -1)] + [named[:, :, k].ravel() for k in (0, -1)]))
        outside = np.isin(named, rim[rim > 0])
        shut, many = nd.label((nd.distance_transform_edt(~outside) * pitch > ball + 1.5 * pitch) & ~body)
        if many:
            deep = nd.maximum(far, shut, np.arange(1, many + 1))
            body |= np.isin(shut, np.nonzero(deep > more + 0.6 * ball)[0] + 1)
            body = nd.binary_fill_holes(body)
    field = nd.gaussian_filter(nd.distance_transform_edt(body) - nd.distance_transform_edt(~body), plan.get("soft", 0.9))
    v, f, _, _ = marching_cubes(field.astype(np.float32), 0.0)
    out = trimesh.Trimesh(v * pitch + low + pitch / 2, f[:, ::-1], process=True)
    if out.volume < 0:
        out.invert()
    c = sorted(trimesh.graph.connected_components(out.face_adjacency, nodes=np.arange(len(out.faces))), key=len, reverse=True)
    out.update_faces(np.isin(np.arange(len(out.faces)), np.concatenate([k for k in c if len(k) > 0.01 * len(out.faces)])))
    out.remove_unreferenced_vertices()
    return out


def one_side(v, f, w):
    """In open cloth the tool turns some meshes over: neighbours are made to look the same way, and every piece that hangs together the way the body looks there."""
    import trimesh
    beside, shown = {}, np.zeros(len(f), int)
    for q, c in enumerate(f):
        for k in range(4):
            a, b = int(c[k]), int(c[(k + 1) % 4])
            if a != b:
                beside.setdefault((min(a, b), max(a, b)), []).append((q, a < b))
    near = [[] for _ in f]
    for both in beside.values():
        if len(both) == 2:
            (p, a), (q, b) = both
            near[p].append((q, a != b)), near[q].append((p, a != b))  # alike when they run the shared edge opposite ways
    n = np.cross(v[f[:, 2]] - v[f[:, 0]], v[f[:, 3]] - v[f[:, 1]])
    says = (n * w.face_normals[trimesh.proximity.closest_point(w, v[f].mean(1))[2]]).sum(1)
    for start in range(len(f)):
        if shown[start]:
            continue
        shown[start], group, k = 1, [start], 0
        while k < len(group):
            for q, alike in near[group[k]]:
                if not shown[q]:
                    shown[q] = shown[group[k]] * (1 if alike else -1)
                    group.append(q)
            k += 1
        if (says[group] * shown[group]).sum() < 0:
            shown[group] *= -1
    f = f.copy()
    f[shown < 0] = f[shown < 0][:, ::-1]
    return f


def quads_of(w, many, plan, on=None):
    """The body covered with even four-sided meshes that follow its form (Instant Meshes, a tool of a free licence), laid on its true surface. Corners go round leftwards, seen from outside."""
    import pynanoinstantmeshes as nim
    import trimesh
    f, ask = [], int(many)
    while len(f) == 0 and ask < 40 * many:  # so few that it gives none at all: a few more
        sys.stdout.flush()
        out, quiet = os.dup(1), os.open(os.devnull, os.O_WRONLY)  # it tells all it does
        os.dup2(quiet, 1)
        v, f = nim.remesh(np.asarray((on or w).vertices, np.float32), np.asarray((on or w).faces, np.uint32), -1, face_count=max(ask // 4, 6), creaseAngle=float(plan.get("crease", 0)), smooth_iter=int(plan.get("even", 2)), deterministic=True, align_to_boundaries=bool(plan.get("open", False)))
        os.dup2(out, 1), os.close(out), os.close(quiet)
        ask = int(ask * 1.7)
    v, f = np.array(v, float), np.array(f, int)
    near = trimesh.proximity.closest_point(w, v)[0]
    v = np.where((np.linalg.norm(near - v, axis=1) < 0.02 + plan.get("stout", 0.006))[:, None], near, v)
    if f.shape[1] == 3:
        f = np.c_[f, f[:, 2]]
    f = one_side(v, f, w) if plan.get("open") else mended(v, f)
    return v, f


def spare(q, many):
    """The body `q` in so many triangles, kept where it bends most, and two and two of them joined in one mesh where they lie most alike."""
    import fast_simplification
    v, f = np.asarray(q.vertices, np.float32), np.asarray(q.faces, np.int32)
    if len(f) > many:
        v, f = fast_simplification.simplify(v, f, target_count=int(many), agg=4)
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0])]
    n = unit(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]))
    way = {(int(c[k]), int(c[(k + 1) % 3])): (t, k) for t, c in enumerate(f) for k in range(3)}
    pairs = sorted((-float(n[t] @ n[way[(b, a)][0]]), t, k, *way[(b, a)]) for (a, b), (t, k) in way.items() if a < b and (b, a) in way)
    free, out = np.ones(len(f), bool), []
    for alike, t, k, u, l in pairs:
        if alike < -0.5 and free[t] and free[u]:
            free[t] = free[u] = False
            a, b, c, d = f[t][k], f[u][(l + 2) % 3], f[t][(k + 1) % 3], f[t][(k + 2) % 3]  # the edge they share runs from a to c
            out.append([a, b, c, d])
    out += [[*c, c[2]] for c in f[free]]
    return np.asarray(v, float), np.array(out, int)


def bone_by_bone(m, many, least, plan):
    """What is made of many bodies that lie close (the bones of a skeleton): each by itself, so that the gaps between them stay open, in `many` triangles all together, shared out by the root of their area. Bodies of less than `least` of all the surface are left out."""
    import trimesh
    whole = pieces(m)
    area = np.array([m.area_faces[c].sum() for c in whole]); area /= area.sum()
    whole = [(c, a, k) for k, (c, a) in enumerate(zip(whole, area)) if a > least]
    lo, hi = 0.0, 4.0 * many  # none has fewer than eight
    share = lambda k: [max(8, k * a ** 0.6 * (2.5 if a > plan.get("skin", 1) else 1)) for _, a, _ in whole]
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if sum(share(mid)) < many else (lo, mid)
    v, f, n, bone_by_bone.which = [], [], 0, []
    for (c, a, k), t in zip(whole, share(lo)):
        q = trimesh.Trimesh(m.vertices, m.faces[c], process=False); q.remove_unreferenced_vertices(); q.merge_vertices(merge_tex=True, merge_norm=True)
        p, g = spare(q, round(t)) if a < plan.get("skin", 1) else quads_of(q, t / 2, plan, stout(q, plan))  # a broad skin shows every edge: even meshes there
        v.append(p), f.append(g + n); n += len(p)
        bone_by_bone.which += [k] * len(g)  # the body each mesh is of
    return np.concatenate(v), np.concatenate(f)


def mended(v, f):
    """The tool leaves a few meshes out where its rows end: every hole is closed with a band of meshes laid across it."""
    for _ in range(3):
        way = {}
        for c in f:
            for a, b in zip(c, np.roll(c, -1)):
                if a != b:
                    way.setdefault((int(a), int(b)), 0)
        rim = {}
        for a, b in way:
            if (b, a) not in way:
                rim.setdefault(b, []).append(a)  # the hole runs the other way round
        more = []
        while rim:
            start = next(iter(rim)); line, at = [start], start
            while True:
                to = rim[at].pop()
                if not rim[at]:
                    del rim[at]
                if to in line:  # a round closed: what led to it goes on
                    k = line.index(to); loop, line = line[k:], line[:k + 1]
                    at = to
                    n = len(loop)
                    if n > 2:
                        best = min(range(n), key=lambda t: sum(np.linalg.norm(v[loop[(t + j) % n]] - v[loop[(t - 1 - j) % n]]) for j in range(n // 2)))
                        q = [loop[(best + j) % n] for j in range(n)]
                        for j in range((n - 1) // 2):
                            a, b, c, d = q[j], q[j + 1], q[n - 2 - j], q[n - 1 - j]
                            more.append([a, b, c, d] if b != c else [a, b, d, d])
                    if at not in rim:
                        if len(line) > 1 and line[0] in rim:
                            at = line[0]; line = [at]
                            continue
                        break
                else:
                    line.append(to); at = to
                    if at not in rim:
                        break
        if not more:
            break
        f = np.concatenate([f, np.array(more, int)])
    return f


def patches_of(f):
    """The meshes gathered into the largest fields of rows and columns they allow, each mesh once."""
    edge = {}
    for q, c in enumerate(f):
        for k in range(4):
            a, b = int(c[k]), int(c[(k + 1) % 4])
            if a != b:
                edge[(a, b)] = (q, k)
    free = np.ones(len(f), bool)

    def beyond(q, turn, side):
        """The neighbour over a side (0 below, 1 right, 2 above, 3 left) of a mesh that is turned, and how that one is turned."""
        c = f[q]
        k = (side + turn) % 4
        hit = edge.get((int(c[(k + 1) % 4]), int(c[k])))
        if hit is None:
            return None
        other, e = hit
        return other, (e - (side + 2)) % 4  # its opposite side lies against ours

    def grow(seed, most=40):
        cells, used = [[(seed, 0)]], {seed}
        ok = lambda n: n is not None and free[n[0]] and n[0] not in used
        stuck = set()
        while len(stuck) < 4:
            best = None
            for side in range(4):
                if side in stuck:
                    continue
                line = {0: cells[0], 2: cells[-1], 1: [r[-1] for r in cells], 3: [r[0] for r in cells]}[side]
                if (len(cells) if side in (0, 2) else len(cells[0])) >= most:
                    stuck.add(side); continue
                new = [beyond(q, t, side) for q, t in line]
                along = 1 if side in (0, 2) else 2
                good = all(ok(n) for n in new) and len({n[0] for n in new}) == len(new) and all(beyond(*new[k], along) == new[k + 1] for k in range(len(new) - 1))
                if not good:
                    stuck.add(side); continue
                if best is None or len(new) > len(best[1]):
                    best = (side, new)
            if best is None:
                break
            side, new = best
            used.update(n[0] for n in new)
            stuck = {k for k in stuck if k == side}  # a wider field may go on where a narrow one could not, and the other way about
            stuck = set()
            if side == 0: cells.insert(0, new)
            elif side == 2: cells.append(new)
            else:
                for r, n in zip(cells, new):
                    r.append(n) if side == 1 else r.insert(0, n)
        return cells

    rng, out, left = np.random.default_rng(3), [], list(range(len(f)))
    while free.any():
        left = [q for q in left if free[q]]
        tries = left if len(left) < 1200 else [left[k] for k in rng.integers(0, len(left), 60)]
        cells = max((grow(q) for q in tries), key=lambda c: len(c) * len(c[0]) * (1 + 0.05 * min(len(c), len(c[0]))))
        for r in cells:
            for q, _ in r:
                free[q] = False
        corner = lambda cell, k: int(f[cell[0]][(k + cell[1]) % 4])
        rows = [[corner(c, 0) for c in r] + [corner(r[-1], 1)] for r in cells]
        rows.append([corner(c, 3) for c in cells[-1]] + [corner(cells[-1][-1], 2)])
        out.append(np.array(rows))
    return out


def chained(fields):
    """All strips of a level in one net two points wide, one after another. Between two of them the net draws together in a point and opens again: what lies there has no width, and the doubled ends leave the normals as they are."""
    out = [q for q in fields if not q.get("strip")]
    strips = [q for q in fields if q.get("strip")]
    if not strips:
        return out
    left, start = [(q["points"], q.get("laid")) for q in strips], np.zeros(3)
    points, laid = [], []
    while left:  # each time the one that begins nearest to where the last one ended
        k = min(range(len(left)), key=lambda k: np.linalg.norm(left[k][0][0].mean(0) - start))
        p, l = left.pop(k)
        first, last = np.repeat(p[:1, :1], 2, 1), np.repeat(p[-1:, 1:], 2, 1)
        points += ([first] if points else []) + [p[:1], p, p[-1:]] + ([last] if left else [])
        if l is not None:
            laid += ([np.repeat(l[:1, :1], 2, 1)] if laid else []) + [l[:1], l, l[-1:]] + ([np.repeat(l[-1:, 1:], 2, 1)] if left else [])
        start = p[-1].mean(0)
    return out + [dict(points=np.concatenate(points), **({"laid": np.concatenate(laid)} if laid else {}))]


def swimmer(m, plan):
    """A fish, its nose at +z, one long: its body without the fins as rings round a line through its thickest places, for the three levels."""
    from scipy import ndimage as nd
    rows, ys = 160, np.linspace(-0.45, 0.45, 181)
    zs = np.linspace(-0.485, 0.497, rows)
    y, z = np.meshgrid(ys, zs)
    side_ = {}
    for way in (1, -1):
        o = np.stack([np.full(y.size, 3.0 * way), y.ravel(), z.ravel()], -1)
        at, ray, _ = m.ray.intersects_location(o, np.tile([-way, 0, 0], (len(o), 1)), multiple_hits=False)
        x = np.full(y.size, np.nan); x[ray] = at[:, 0]
        side_[way] = x.reshape(y.shape)
    thick = np.nan_to_num(side_[1] - side_[-1])
    most = thick.max(1, keepdims=True)
    lie = np.where(thick > 0.45 * most, thick, 0) ** 2
    cy = nd.gaussian_filter1d((lie * ys).sum(1) / np.maximum(lie.sum(1), 1e-12), 5)
    mid = np.nan_to_num((side_[1] + side_[-1]) / 2)
    cx = nd.gaussian_filter1d((lie * mid).sum(1) / np.maximum(lie.sum(1), 1e-12), 5)
    many = 72
    turn = np.linspace(-math.pi, math.pi, many, endpoint=False) + math.pi / many
    way = np.stack([np.sin(turn), np.cos(turn), 0 * turn], -1)
    o = np.stack([cx, cy, zs], -1)
    start = np.repeat(o[:, None], many, 1).reshape(-1, 3); d = np.tile(way, (rows, 1))
    at, ray, _ = m.ray.intersects_location(start, d, multiple_hits=False)
    r = np.full(len(start), np.nan); r[ray] = np.linalg.norm(at - start[ray], axis=1)
    r = r.reshape(rows, many)
    far_ = np.nan_to_num(np.nanmedian(np.where(np.isnan(r), np.nan, r), 1, keepdims=True), nan=0.004)
    r = np.where(np.isnan(r), far_, r)
    r = nd.percentile_filter(np.concatenate([r, r, r], 1), 30, size=(1, 11))[:, many:2 * many]  # where a fin springs the feeler runs into it: the neighbours know better
    r = nd.gaussian_filter(nd.median_filter(np.concatenate([r, r, r], 1), (5, 3)), (1.5, 1.2))[:, many:2 * many]
    out = []
    for k, (columns, lines) in enumerate(plan["rings"]):
        share = np.linspace(0, 1, lines); at_ = (share + 0.10 * np.sin(2 * math.pi * share)) * (rows - 1)  # closer at both ends
        pick = np.linspace(0, many, columns) - many / 2 / 1.0 + many / 2
        grid = np.zeros((lines, columns, 3))
        for a, line in enumerate(at_):
            i, t = min(int(line), rows - 2), line - min(int(line), rows - 2)
            rr, oo = r[i] * (1 - t) + r[i + 1] * t, o[i] * (1 - t) + o[i + 1] * t
            for b in range(columns):
                q = pick[b] % many; j = int(q); u = q - j
                ang = -math.pi + math.pi / many + q * 2 * math.pi / many
                rad = rr[j % many] * (1 - u) + rr[(j + 1) % many] * u
                grid[a, b] = oo + rad * np.array([math.sin(ang), math.cos(ang), 0])
        grid[-1] = [o[-1][0], o[-1][1], 0.5]
        grid = grid[:, ::-1]  # seen from outside a row runs from left to right, and the next lies towards the nose
        out.append([dict(points=grid, level=k)])
    return out


def side_card(m, uv, name, side=512):
    """What a fish looks like from its right side (from +x: its tail on the left), cut to its outline: fins and all. It covers from -0.6 to 0.54 of its length and 0.36 up and down."""
    from PIL import Image
    from scipy import ndimage as nd
    import trimesh
    w, h = side, int(round(side * 0.72 / 1.14))
    z, y = np.meshgrid(-0.6 + (np.arange(w * 2) + 0.5) / (w * 2) * 1.14, 0.36 - (np.arange(h * 2) + 0.5) / (h * 2) * 0.72)
    o = np.stack([np.full(z.size, 3.0), y.ravel(), z.ravel()], -1)
    at, ray, hit = m.ray.intersects_location(o, np.tile([-1.0, 0, 0], (len(o), 1)), multiple_hits=False)
    bary = trimesh.triangles.points_to_barycentric(m.triangles[hit], at)
    st = (uv[m.faces[hit]] * bary[..., None]).sum(1)
    pic = np.asarray(model.paint.convert("RGB"), np.float32); hh, ww = pic.shape[:2]
    c = np.zeros((z.size, 3), np.float32); a = np.zeros(z.size, np.float32)
    c[ray] = np.stack([nd.map_coordinates(pic[..., k], [(1 - st[:, 1]) % 1 * hh - 0.5, st[:, 0] % 1 * ww - 0.5], order=1, mode="wrap") for k in range(3)], -1); a[ray] = 1
    c, a = c.reshape(h * 2, w * 2, 3), a.reshape(h * 2, w * 2)
    near = nd.distance_transform_edt(a == 0, return_distances=False, return_indices=True)
    c = c[tuple(near)]
    small = lambda q: q.reshape(h, 2, w, 2, -1).mean((1, 3))
    out = np.dstack([small(c), small(a) * 255])
    Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8), "RGBA").save(os.path.join(ROOT, "objects", "textures", f"card_{name}.png"), optimize=True)


each_of = lambda plan, k: (plan.get("each") or [None])[min(k, len(plan.get("each") or [None]) - 1)]


def nets_of(m, uv, own_pic, plan, name):
    """All of a body: its nets for the three levels, and one picture for the finest of what the nets of the first two leave out."""
    import trimesh
    from PIL import Image
    from scipy import ndimage as nd
    w = lighter(m, plan.get("work", 120000))
    side, levels = plan.get("side", 1024), []
    on = stout(w, plan) if plan.get("stout", 0.006) and "quads" in plan else None
    if "rings" in plan:
        levels = swimmer(m, plan)
        side_card(m, uv, name, plan.get("side", 512))
        for q in [q for l in levels for q in l]:
            q["sort"] = 0
    for k, many in enumerate(plan.get("quads", [])):
        v, f = quads_of(w, many, plan, on) if not each_of(plan, k) else bone_by_bone(m, many, each_of(plan, k), plan)
        together = plan.get("together", [8, 8, 40])[min(k, 2)]  # fields of fewer meshes than this go as single strips into one chain
        out = []
        kind = np.zeros(len(f), int)
        if "_sorts" in plan and each_of(plan, k):
            sort_of = {b: n for n, group in enumerate(plan["sorts"]) for b in group}
            kind = np.array([sort_of.get(b, 0) for b in bone_by_bone.which])
        elif "_sorts" in plan:
            kind = np.argmin([off_from(q, v[f].mean(1)) - 0.007 * n for n, q in enumerate(plan["_sorts"])], axis=0)  # what is worn over wins where both lie alike
            from scipy.sparse import coo_matrix
            corner = coo_matrix((np.ones(f.size), (np.repeat(np.arange(len(f)), 4), f.ravel())), shape=(len(f), len(v))).tocsr()
            beside = corner @ corner.T
            for _ in range(3):  # and no mesh stands alone among others
                kind = np.argmax([beside @ (kind == n) for n in range(len(plan["_sorts"]))], axis=0)
            edge = {}
            for q, c in enumerate(f):
                for a, b in zip(c, np.roll(c, -1)):
                    edge.setdefault((min(a, b), max(a, b)), set()).add(int(kind[q]))
            hem = np.array([e for e, k_ in edge.items() if len(k_) > 1 and e[0] != e[1]])
            if len(hem):  # where two materials meet, the zigzag of the meshes is drawn into a line
                many_ = np.bincount(hem.ravel(), minlength=len(v))
                at_ = np.nonzero(many_)[0]
                for _ in range(10):
                    sum_ = np.zeros_like(v)
                    np.add.at(sum_, hem[:, 0], v[hem[:, 1]]), np.add.at(sum_, hem[:, 1], v[hem[:, 0]])
                    v[at_] = 0.4 * v[at_] + 0.6 * sum_[at_] / many_[at_, None]
                v[at_] = trimesh.proximity.closest_point(w, v[at_])[0]
        for n, p in [(n, p) for n in range(kind.max() + 1) if (kind == n).any() for p in patches_of(f[kind == n])]:
            r, c = p.shape[0] - 1, p.shape[1] - 1
            if r * c >= together:
                out.append(dict(points=v[p], level=k, sort=n))
                continue
            p = p if r >= c else np.rot90(p)
            out += [dict(points=v[p[:, q:q + 2]], level=k, strip=True, sort=n) for q in range(p.shape[1] - 1)]
        levels.append(out)
    span = lambda g: (np.linalg.norm(np.diff(g, axis=1), axis=2).mean(0).sum(), np.linalg.norm(np.diff(g, axis=0), axis=2).mean(1).sum())
    for q in [q for l in levels for q in l]:  # each field lies down, so that they share a picture well
        if not q.get("strip") and "rings" not in plan and span(q["points"])[1] > span(q["points"])[0]:
            q["points"] = np.rot90(q["points"]).copy()
    fields = [q for l in levels[:plan.get("pictured", 2)] for q in l]

    def pack(scale):
        x = y = row = 0
        for q in fields:
            a, b = span(q["points"])
            t = scale * (1 if q["level"] == 0 else 0.45)
            q["px"] = np.maximum(np.ceil(np.array([a, b]) * t).astype(int), [2 * (q["points"].shape[1] - 1), 2 * (q["points"].shape[0] - 1)])
        for q in sorted(fields, key=lambda q: -q["px"][1]):
            pw, ph = q["px"]
            if x + pw + 4 > side:
                x, y, row = 0, y + row, 0
            if y + ph + 4 > side or pw + 4 > side:
                return False
            q["at"] = (x + 2, y + 2)
            x, row = x + pw + 4, max(row, ph + 4)
        return True
    lo, hi = 1.0, 6000.0
    for _ in range(24):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if pack(mid) else (lo, mid)
    if not pack(lo):
        raise SystemExit(f"{name}: its fields do not fit on one picture")
    picture = np.zeros((side, side, 4), np.float32); picture[...] = (0.5, 0.5, 1, 1)
    vn = m.vertex_normals
    P, N, T, slot = [], [], [], []
    for q in fields:
        pw, ph = q["px"]
        p, du, dv, n = smooth_net(q["points"], pw, ph, chain=q.get("strip", False))
        P.append(p.reshape(-1, 3)); N.append(n.reshape(-1, 3)); T.append(du.reshape(-1, 3)); slot.append((q, pw * ph))
    P, N, T = map(np.concatenate, (P, N, T))
    T = unit(T - N * (T * N).sum(-1, keepdims=True)); B = np.cross(N, T)
    reach = plan.get("reach", 0.02)
    look, where = N.copy(), P.copy()
    at, ray, hit = m.ray.intersects_location(P + N * reach, -N, multiple_hits=False)
    far = np.linalg.norm(at - (P + N * reach)[ray], axis=1)
    ok = far < 2 * reach
    at, ray, hit = at[ok], ray[ok], hit[ok]
    bary = trimesh.triangles.points_to_barycentric(m.triangles[hit], at)
    true = unit((vn[m.faces[hit]] * bary[..., None]).sum(1))
    if own_pic is not None and uv is not None:
        true = own_relief(m, uv, own_pic, hit, bary, true)
    good = (true * N[ray]).sum(1) > 0
    look[ray[good]], where[ray[good]] = true[good], at[good]
    q3 = np.stack([(look * T).sum(-1), (look * B).sum(-1), (look * N).sum(-1)], -1)
    q3[:, 2] = np.maximum(q3[:, 2], 0.2); q3 = unit(q3)
    colour = None
    if plan.get("paint"):  # its own colours, as they were seen
        from PIL import Image as I
        pic = np.asarray(model.paint.convert("RGB"), np.float32)
        st = (uv[m.faces[hit]] * bary[..., None]).sum(1)
        hh, ww = pic.shape[:2]
        colour = np.full((len(P), 3), np.nan)
        colour[ray] = np.stack([nd.map_coordinates(pic[..., k], [(1 - st[:, 1]) % 1 * hh - 0.5, st[:, 0] % 1 * ww - 0.5], order=1, mode="wrap") for k in range(3)], -1)
        lost = np.isnan(colour[:, 0])
        if lost.any():
            from scipy.spatial import cKDTree as Tree
            colour[lost] = colour[~lost][Tree(P[~lost]).query(P[lost])[1]]
    # how open the body lies, felt from its own corners
    rays = unit(np.random.default_rng(7).normal(size=(96, 3)))
    wn = w.vertex_normals
    lit, sum_ = np.zeros(len(wn)), np.zeros(len(wn))
    for r in rays:
        k = wn @ r
        on = k > 0.05
        free = ~w.ray.intersects_any(w.vertices[on] + wn[on] * 0.003, np.tile(r, (on.sum(), 1)))
        lit[on] += k[on] * free; sum_[on] += k[on]
    lit = np.clip(lit / np.maximum(sum_, 1e-6), 0, 1) ** 0.8
    from scipy.spatial import cKDTree
    d, k = cKDTree(w.vertices).query(where, 8)
    d = (np.clip((wn[k] * look[:, None]).sum(-1), 0, 1) + 1e-4) / (d + 1e-5)  # of what looks the same way
    ao = 1 - plan.get("shade", 1.0) * (1 - (lit[k] * d).sum(1) / d.sum(1))
    start, seen = 0, np.zeros((side, side, 3), np.float32) + 128
    for q, many in slot:
        pw, ph = q["px"]; x0, y0 = q["at"]
        part = slice(start, start + many); start += many
        put = np.dstack([(q3[part, 0] * 0.5 + 0.5).reshape(ph, pw), (q3[part, 1] * 0.5 + 0.5).reshape(ph, pw), ao[part].reshape(ph, pw), np.ones((ph, pw))])
        if colour is not None:
            seen[y0 - 2:y0 + ph + 2, x0 - 2:x0 + pw + 2] = np.pad(colour[part].reshape(ph, pw, 3), ((2, 2), (2, 2), (0, 0)), mode="edge")
        picture[y0 - 2:y0 + ph + 2, x0 - 2:x0 + pw + 2] = np.pad(put, ((2, 2), (2, 2), (0, 0)), mode="edge")
        rows, columns = q["points"].shape[:2]
        fu, fv = np.meshgrid(np.linspace(0, 1, columns), np.linspace(0, 1, rows))
        q["laid"] = np.stack([(x0 + fu * pw) / side, (y0 + fv * ph) / side], -1)
    levels = [[{**q, "sort": n} for n in sorted({q["sort"] for q in l}) for q in chained([q for q in l if q["sort"] == n])] for l in levels]
    byte = lambda a: (np.clip(a[::-1], 0, 1) * 255 + 0.5).astype(np.uint8)
    to = lambda end: os.path.join(ROOT, "objects", "textures", name + end)
    if colour is None:
        Image.fromarray(byte(picture), "RGBA").save(os.path.join(ROOT, "objects", "textures", f"carved_{name}.png"), optimize=True)
        return levels, lo
    z = np.sqrt(np.clip(1 - ((picture[..., :2] * 2 - 1) ** 2).sum(-1), 0.04, 1))
    Image.fromarray(byte(np.dstack([picture[..., :2], z * 0.5 + 0.5]))).save(to("_normal.jpg"), quality=88)
    Image.fromarray(byte(np.dstack([picture[..., 2], np.full((side, side), 0.5), np.zeros((side, side))]))).save(to("_orm.jpg"), quality=85)
    for end, look in painted(seen, picture[..., 2], plan).items():
        Image.fromarray(byte(look)).save(to(end + "_colour.jpg"), quality=88)
    return levels, lo


def painted(seen, open_, plan):
    """The colours of the model, evened and brought to life: {"": as they are} or, with "looks", painted anew. A look names the paint of each of the "tones" the model shows, from the darkest to the lightest; its shades stay."""
    c = np.clip(seen / 255, 0, 1)
    if plan.get("light"):
        c = np.clip(c * plan["light"], 0, 1)
    if "looks" not in plan:
        return {"": c}
    hexa = lambda t: np.array([int(t[k:k + 2], 16) / 255 for k in (1, 3, 5)])
    tones = np.array([hexa(t) for t in plan["tones"]])
    to = lambda a: np.concatenate([a.mean(-1, keepdims=True) * 0.55, (a - a.mean(-1, keepdims=True)) * 3.2], -1)
    far = np.linalg.norm(to(c)[..., None, :] - to(tones), axis=-1)
    share = np.exp(-(far / 0.045) ** 2) + 1e-9
    share /= share.sum(-1, keepdims=True)
    shade = np.clip(c.mean(-1, keepdims=True) / np.maximum((share[..., None] * tones).sum(-2).mean(-1, keepdims=True), 0.05), 0.55, 1.35)
    return {"_" + key: np.clip((share[..., None] * np.array([hexa(t) for t in paints])).sum(-2) * shade, 0, 1) for key, paints in plan["looks"].items()}


def own_relief(m, uv, own, tris, bary, true):
    """The finest relief, that the model's own picture carries."""
    from PIL import Image
    from scipy import ndimage as nd
    pic = np.asarray((Image.open(own) if isinstance(own, str) else own).convert("RGB"), np.float32) / 127.5 - 1
    f = m.faces[tris]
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
    return unit(T * s[:, 0:1] + B * s[:, 1:2] + true * s[:, 2:3])


def measure(name):
    plan = json.load(open(BOOK))[name]
    m, uv, own = model(plan["asset"], plan.get("turn", 0), plan.get("tip", 0))
    if plan.get("mirror"):  # the other of a pair
        import trimesh
        m = trimesh.Trimesh(m.vertices * [-1, 1, 1], m.faces[:, ::-1], process=False)
    if plan.get("grow"):  # what is worn over the body: the body itself, so much stouter
        import trimesh
        m.merge_vertices(merge_tex=True, merge_norm=True)
        m = trimesh.Trimesh(m.vertices + m.vertex_normals * plan["grow"], m.faces, process=False)
        uv = own = None
    if "sorts" in plan:  # what each material covers
        all_ = pieces(m)
        plan["_sorts"] = [lighter(within(m, {**{k: v for k, v in plan.items() if k in ("alone", "cut", "without")}, "only": group}), 24000) for group in plan["sorts"]]
        plan["only"] = sum(plan["sorts"], [])
    m = within(m, plan)
    if plan.get("eighth"):
        m, uv, own = eightfold(m, plan["eighth"]), None, None
    if "quads" in plan or "rings" in plan:
        levels, dots = nets_of(m, uv, own, plan, name)
        os.makedirs(OUT, exist_ok=True)
        whole = lambda x: np.round(x * 10000).astype(int).reshape(-1, len(x.shape) and x.shape[-1]).tolist()
        json.dump(dict(source=plan.get("from") or json.load(open(os.path.join(KEPT, plan["asset"], "source.json")))["source"], unit=10000, painted=bool(plan.get("paint")), patches=[[dict(across=q["points"].shape[1], points=whole(q["points"]), **({"sort": q["sort"]} if q.get("sort") else {}), **({"laid": whole(q["laid"])} if "laid" in q else {})) for q in l] for l in levels]), open(os.path.join(OUT, name + ".json"), "w"), separators=(",", ":"))
        print(f"{name}: {len(m.faces)} triangles measured; fields {[len(l) for l in levels]}, triangles {[sum(2 * (q['points'].shape[0] - 1) * (q['points'].shape[1] - 1) for q in l) for l in levels]}, {dots:.0f} dots to its height")
        return
    nets = [(face_of if "face" in plan else feel)(m, plan, *n) for n in plan["nets"]]
    off, blind = relief(m, uv, own, nets[0], plan.get("side", 1024), name)
    if "face" in plan:  # what was trimmed is one high again, and stands in the middle
        low, tall = nets[0].reshape(-1, 3).min(0), np.ptp(nets[0][..., 1])
        middle = (low + nets[0].reshape(-1, 3).max(0)) / 2
        nets = [(g - [middle[0], low[1], middle[2]]) / tall for g in nets]
    os.makedirs(OUT, exist_ok=True)
    json.dump(dict(source=plan.get("from") or json.load(open(os.path.join(KEPT, plan["asset"], "source.json")))["source"], unit=10000, nets=[dict(across=g.shape[1], points=np.round(g * 10000).astype(int).reshape(-1, 3).tolist()) for g in nets]), open(os.path.join(OUT, name + ".json"), "w"), separators=(",", ":"))
    print(f"{name}: {len(m.faces)} triangles measured; nets {[g.shape[:2] for g in nets]}; the net lies {off * 1000:.2f} thousandths of the height off, {blind:.1%} of the picture felt nothing")


if __name__ == "__main__":
    for n in sys.argv[1:]:
        measure(n)
