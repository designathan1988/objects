"""Stones, cliffs and dead trunks built from measures of real ones (tools/sculpt.py). A form is turned, drawn wider or higher and set down as a recipe asks; moss grows on what looks at the sky; plants stand on its ledges."""
import json
import math
import os

import numpy as np

from lib import *
from sculpted import MEASURES, source_of

FORMS = ("rock_round", "rock_block", "rock_layered", "rock_wedge", "rock_flat", "rock_split")
MANY = 10000  # a measure is a whole number of these shares of the height


def book(name):
    return json.load(open(os.path.join(MEASURES, name + ".json")))


def nets(name, level):
    """[(points, where each lies on the relief picture)] of one level; the fourth level serves small ones seen from afar."""
    b = book(name)
    if "nets" in b:
        p = np.array(b["nets"][level]["points"], float).reshape(-1, b["nets"][level]["across"], 3) / MANY
        v, u = np.meshgrid(np.linspace(0, 1, p.shape[0]), np.linspace(0, 1, p.shape[1]), indexing="ij")
        return [(p, np.stack([u, v], -1))]
    return [(np.array(q["points"], float).reshape(-1, q["across"], 3) / MANY, np.array(q["laid"], float).reshape(-1, q["across"], 2) / MANY if "laid" in q else None) for q in book(name)["patches"][level]]


def box_of(name):
    """Half its width, half its depth, in shares of its height."""
    p = np.concatenate([n.reshape(-1, 3) for n, _ in nets(name, 0)])
    return float(np.abs(p[:, 0]).max()), float(np.abs(p[:, 2]).max())


def spot(p, x="kx", y="ky", z="kz"):
    return [f"{k}*{round(float(v) * MANY)}" if round(float(v) * MANY) else 0 for k, v in zip((x, y, z), p)]


def scales(name, sx, sy, sz):
    """What a measure is multiplied by, so that the form is 2 sx wide, sy high and 2 sz deep."""
    wide, deep = box_of(name)
    return dict(kx=f"({sx}) / {wide * MANY:.0f}", ky=f"({sy}) / {MANY}", kz=f"({sz}) / {deep * MANY:.0f}")


def rock(name, m, many, own, size, at, turn, levels=ALL, use=(0, 1, 2), when=None, mirror=False, **k):
    """A real stone; `mirror`: seen in a mirror, so that two of one form stand side by side and are not the same. `size`: (half its width, its height, half its depth); `at`: the middle of its foot; `use`: which net serves near, at the medium level and afar."""
    out, let = [], {**own, **scales(name, *size)}
    for lv in range(levels[0], levels[1] + 1):
        for points, laid in nets(name, use[lv]):
            if mirror:
                points, laid = points[:, ::-1] * [-1, 1, 1], None if laid is None else laid[:, ::-1]
            skin = dict(points=[[float(u), float(v)] for u, v in laid.reshape(-1, 2)], picture="carved_" + name) if laid is not None else {}
            out.append(shell(points.shape[1], [spot(p) for p in points.reshape(-1, 3)], 0.002, list(at), m, (lv, lv), steps=1, hide="back left right top bottom", let=let, count=many, turn=turn, when=when, **skin, **k))
    return out


def upward(name, level, least=0.25, lift=0.006):
    """The faces that look at the sky, as one chain of strips a little above the stone: (across, points, where each lies on a picture seen from above). Where the stone falls away the picture is read
    nearer its rim, where it is bare, so that the moss frays out before the faces end."""
    all_, strips, (wide, deep) = nets(name, level), [], box_of(name)
    key, sums, faces = lambda p: tuple(np.round(p * 3000).astype(int)), {}, []
    for points, _ in all_:
        n = np.cross(points[1:, 1:] - points[:-1, :-1], points[1:, :-1] - points[:-1, 1:])
        n = n if name.startswith("cliff") or outward_(points) else -n
        for r, c in np.ndindex(n.shape[:2]):
            for q in ((r, c), (r + 1, c), (r, c + 1), (r + 1, c + 1)):
                sums[key(points[q])] = sums.get(key(points[q]), 0) + n[r, c]
        faces.append(n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9))
    for (points, _), n in zip(all_, faces):
        way = np.array([[sums.get(key(p), np.zeros(3)) for p in row] for row in points])
        way = way / np.maximum(np.linalg.norm(way, axis=-1, keepdims=True), 1e-9)
        x, z = points[..., 0] / wide, points[..., 2] / deep
        far = np.maximum(np.hypot(x, z), 1e-3)
        to = np.minimum(1.05, far + 2.0 * np.maximum(0, 0.80 - way[..., 1])) / far
        net = np.concatenate([points + way * lift, np.stack([np.clip(0.5 + 0.46 * x * to, 0.01, 0.99), np.clip(0.5 + 0.46 * z * to, 0.01, 0.99)], -1)], -1)
        up = n[..., 1] > least
        for r in range(up.shape[0]):
            c = 0
            while c < up.shape[1]:
                if not up[r, c]:
                    c += 1
                    continue
                e = c
                while e < up.shape[1] and up[r, e]:
                    e += 1
                s = np.stack([net[r, c:e + 1], net[r + 1, c:e + 1]], 1)
                strips.append(s if np.cross(s[1:, 1, :3] - s[:-1, 0, :3], s[1:, 0, :3] - s[:-1, 1, :3])[:, 1].sum() < 0 else s[:, ::-1])  # all with the same side up
                c = e
    out, here = [], np.zeros(3)
    while strips:
        k = min(range(len(strips)), key=lambda q: np.linalg.norm(strips[q][0, :, :3].mean(0) - here))
        s = strips.pop(k)
        out += ([np.repeat(s[:1, :1], 2, 1)] if out else []) + [s[:1], s, s[-1:]] + ([np.repeat(s[-1:, 1:], 2, 1)] if strips else [])
        here = s[-1, :, :3].mean(0)
    if not out:
        return None
    p = np.concatenate(out).reshape(-1, 5)
    return 2, p[:, :3], p[:, 3:]


def outward_(points):
    """Whether a net's faces, as its corners follow one another, look away from the stone's middle."""
    n = np.cross(points[1:, 1:] - points[:-1, :-1], points[1:, :-1] - points[:-1, 1:])
    middle = (points[1:, 1:] + points[:-1, :-1]) / 2 - [0, 0.45, 0]
    return bool((n * middle).sum() > 0)


def mossed(name, much, many, own, size, at, turn, levels=ALL, use=(0, 1, 2), when=None, m="moss_rock", least=0.25):
    """Moss on the faces that look at the sky; `much`, from 0 to 1, chooses how far it has crept."""
    out, let = [], {**own, **scales(name, *size)}
    for lv in range(levels[0], levels[1] + 1):
        made = upward(name, use[lv], least, (0.006, 0.009, 0.014)[lv])
        if made is None:
            continue
        across, points, laid = made
        for k, (low, high) in enumerate(((0.05, 0.34), (0.34, 0.67), (0.67, 1.01))):
            asked = f"({much}) >= {low} && ({much}) < {high}" + (f" && ({when})" if when else "")
            out.append(shell(across, [spot(p) for p in points], 0.001, list(at), m, (lv, lv), points=[[round(float(u), 3), round(float(v), 3)] for u, v in laid], picture=f"moss_{k + 1}", steps=1, hide="back left right top bottom", let=let, count=many, turn=turn, when=asked))
    return out


def moss_over(across, path, much, levels, let=None, count=1, at=(0, 0, 0), m="moss_rock", turns=1.0, when=None):
    """A sheet of moss over any net of points (`across` to a row, rows follow one another); `turns`: how many times its picture goes round."""
    rows = len(path) // across
    laid = [[round(0.01 + 0.98 * turns * c / (across - 1), 3), round(0.01 + 0.98 * r / (rows - 1), 3)] for r in range(rows) for c in range(across)]
    return [shell(across, path, 0.001, list(at), m, levels, points=laid, picture=f"moss_{k + 1}", steps=1, hide="back left right top bottom", let=let, count=count, when=f"({much}) >= {low} && ({much}) < {high}" + (f" && ({when})" if when else "")) for k, (low, high) in enumerate(((0.05, 0.34), (0.34, 0.67), (0.67, 1.01)))]


def ledges(name, many, least=0.8, low=0.1, high=1.0):
    """`many` places on a form where a plant can stand, far from one another: [(x, y, z)] in shares of its half width, its height and its half depth."""
    spots, (wide, deep) = [], box_of(name)
    for points, _ in nets(name, 0):
        n = np.cross(points[1:, 1:] - points[:-1, :-1], points[1:, :-1] - points[:-1, 1:])
        n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)
        n = n if name.startswith("cliff") or outward_(points) else -n
        mid = (points[1:, 1:] + points[:-1, :-1]) / 2
        spots += list(mid[(n[..., 1] > least) & (mid[..., 1] > low) & (mid[..., 1] < high)])
    spots = np.array(spots)
    taken = [int(np.argmax(spots[:, 1]))]
    while len(taken) < min(many, len(spots)):
        d = np.min([np.linalg.norm(spots - spots[t], axis=1) for t in taken], axis=0)
        taken.append(int(np.argmax(d)))
    return [(spots[t][0] / wide, spots[t][1], spots[t][2] / deep) for t in taken]


def listed(k, values):
    """The k-th of some numbers, as a formula."""
    out = f"{values[-1]:.3f}"
    for q in range(len(values) - 2, -1, -1):
        out = f"({k} == {q} ? {values[q]:.3f} : {out})"
    return out


def cobble_of(name, across=8, rows=6):
    """A measured stone felt from its middle: a closed net of `rows` rings of `across` points, light enough for hundreds of them. The points, as (rows, across + 1, 3), in shares of its height."""
    triangles = []
    for p, _ in nets(name, 0):
        a, b, c, d = p[:-1, :-1], p[:-1, 1:], p[1:, 1:], p[1:, :-1]
        triangles += [np.stack([a, b, c], -2).reshape(-1, 3, 3), np.stack([a, c, d], -2).reshape(-1, 3, 3)]
    t = np.concatenate(triangles)
    middle = np.array([0, 0.48, 0])
    e1, e2, s = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0], middle - t[:, 0]
    out = np.zeros((rows, across + 1, 3))
    for r in range(rows):
        up = math.radians(-90 + 180 * r / (rows - 1))
        for c in range(across):
            a = 2 * math.pi * (c + 0.5 * (r % 2)) / across
            d = np.array([math.cos(up) * math.sin(a), math.sin(up), math.cos(up) * math.cos(a)])
            h = np.cross(d, e2); f = (e1 * h).sum(-1); ok = np.abs(f) > 1e-12; g = np.where(ok, 1 / np.where(ok, f, 1), 0)
            u = g * (s * h).sum(-1); q = np.cross(s, e1); v = g * (q @ d); far = g * (e2 * q).sum(-1)
            hit = ok & (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (far > 1e-6)
            out[r, c] = middle + d * (far[hit].max() if hit.any() else 0.4)
        out[r, across] = out[r, 0]
    return out


def cobble(name, m, many, own, size, at, turn, levels=NEAR, across=8, rows=6, when=None, **k):
    """One of a great heap of stones: the measured form in its lightest net. `size` as in `rock`."""
    p = cobble_of(name, across, rows)
    return shell(across + 1, [spot(q) for q in p.reshape(-1, 3)], 0.002, list(at), m, levels, steps=1, hide="back left right top bottom", let={**own, **scales(name, *size)}, count=many, turn=turn, when=when, **k)
