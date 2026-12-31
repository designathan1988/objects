"""What stands in the place of a flat card in the small plants: a tuft of leaves with depth, a head of flowers that is round, a flower that opens like a cup, a sheaf of grass that is seen from all sides. Each is one net of many
faces in the place where the card would stand: foot at 0, one wide (x) and one high (y), its light side towards +z. A long leaf is one net that bends by the recipe's own formulas."""
import re

import numpy as np
from lib import *
from crown_kit import arched, card, sprays

UNIT = 1000


def pad(seed, many=7, *, size=0.56, deep=0.20, bent=False):
    """A tuft of leaves: rosettes that look their own ways, those in the middle foremost."""
    r = np.random.default_rng(seed)
    faces = []
    for k in range(many):
        a, q = 2.39996 * k + r.uniform(-0.2, 0.2), np.sqrt(k / max(1, many - 1))
        at = np.array([0.27 * q * np.sin(a), 0.5 + 0.27 * q * np.cos(a), deep * (1 - q * q) + r.uniform(-0.03, 0.05)])
        out = np.array([0.9 * q * np.sin(a), 0.9 * q * np.cos(a), 1.0]) + r.uniform(-0.25, 0.25, 3)
        turn = r.uniform(0, 2 * np.pi)
        up = np.array([np.sin(turn), np.cos(turn), 0]); up = up - out * (up @ out) / (out @ out); up /= np.linalg.norm(up)
        s = size * r.uniform(0.85, 1.12)
        faces.append(card(at - up * s / 2, up, out, s, s, 0.10, flip=r.random() < 0.5, bent=bent))
    return sprays(faces) + (2,)


def dish(high, power, *, n=5, sink=0.0, rim=0.0):
    """One picture over a round body: `high` in its middle (a head of flowers; below 0 a cup), falling away towards its rim as the `power` of the way there; `rim`: how far it is drawn in at its edge."""
    path, laid = [], []
    for v in np.linspace(0, 1, n):
        for u in np.linspace(0, 1, n):
            x, y = u - 0.5, v - 0.5
            q = min(1.0, 2 * np.hypot(x, y))
            f = 1 - rim * q * q
            path.append(np.array([x * f, 0.5 + y * f, high * (1 - q ** power) + sink])); laid.append([u, v])
    return path, laid, n


def sheaf(seed, many=3, *, lean=8, bent=True):
    """Blades from one foot: fans that cross, each leaning a little out."""
    r = np.random.default_rng(seed)
    faces = []
    for k in range(many):
        a = np.radians(34) * (k - (many - 1) / 2) * 2 / max(1, many - 1) + r.uniform(-0.08, 0.08)  # not square to each other: where the sheaf leans far out its sides stay off the ground
        t = np.radians(lean * r.uniform(0.3, 1.3)) * (1 if k % 2 else -1)
        face = np.array([np.sin(a), 0, np.cos(a)])
        faces.append(card(0.03 * face * (1 if k % 2 else -1), np.array([0, 1, 0]) + face * np.tan(t), face, r.uniform(0.86, 1.0), 1.0, 0.16, flip=r.random() < 0.5, bent=bent))
    return sprays(faces) + (2,)


def blade(bend, rows, fold=22):
    """One broad leaf that bows and is folded along its rib."""
    (path, laid), = arched(bend, rows=rows, wide=1.0, fold=fold)
    return path, laid, 3


NETS = {  # near, medium; from afar the flat card serves
    "pad": (pad(3), pad(5, 4, size=0.66)), "head": (dish(0.40, 2.6, n=7, rim=0.16), dish(0.40, 2.6, n=4, rim=0.16)), "mound": (dish(0.16, 2.0, n=5), dish(0.16, 2.0, n=3)), "cup": (dish(-0.26, 1.5, n=7, sink=0.26, rim=0.12), dish(-0.26, 1.5, n=4, sink=0.26, rim=0.12)),
    "blade": (blade(46, 6), blade(46, 3)), "thin_pad": (pad(31, 5, size=0.64), pad(33, 3, size=0.74)), "loose": (pad(21, 6, size=0.42, deep=0.26), pad(23, 4, size=0.52, deep=0.24)), "field": (pad(25, 11, size=0.30, deep=0.22), pad(27, 6, size=0.38, deep=0.20)), "ear": (sheaf(15, 3, lean=2), sheaf(17, 2, lean=2, bent=False)),
    "sheaf": (sheaf(7, lean=5), sheaf(9, 2, lean=5, bent=False)), "stand": (sheaf(15, 3, lean=9), sheaf(17, 2, lean=9, bent=False)), "fan": (sheaf(11, 2, lean=14), sheaf(13, 2, lean=14, bent=False))}
BODY = {"leaf": "blade", "fig_leaf": "blade", "clovers": "pad", "bush": "pad", "bush_fine": "pad", "bush_long": "pad", "clump": "pad", "ivy": "pad", "vine": "pad", "posy": "head", "pompom": "head", "hibiscus": "cup", "daisies": "mound", "daisies_heart": "mound",
        "arching": "sheaf", "wheat": "stand", "rice": "stand", "lavender": "stand", "rose": "head", "turf": "sheaf", "reed": "sheaf", "tuft": "sheaf", "crown_smallleaf": "fan", "bamboo": "fan", "panicle": "ear", "corn": "fan", "corn_one": "fan", "cane": "fan", "coffee": "fan"}


fewer = lambda count, share: count if share == 1 else f"ceil(({count}) * {share})"


def spread(share, count, thing):
    """The same places when only this share of the copies stands: every so many of them are left out all over, never the last ones, or a row would end bare."""
    if share >= 1 or thing is None:
        return thing
    if isinstance(thing, str):
        return re.sub(r"\bi\b", "iq_", re.sub(r"\bn\b", f"({count})", thing))
    if isinstance(thing, dict):
        return {k: spread(share, count, v) for k, v in thing.items()}
    if isinstance(thing, (list, tuple)):
        return type(thing)(spread(share, count, v) for v in thing)
    return thing


def body(picture, m, wide, long, count, let, at, turn, levels=NEAR, more=None, flat_=None, as_=None, thin=(1, 1, 1), **k):
    """As `card_`, with the net that belongs to the picture where it is seen from near (`as_`: another one of NETS); `flat_`: the picture that serves from afar; `thin`: the share of them that stands near, at the medium level and afar
    (one of these covers more than the card did: where their places are drawn by lot, fewer do)."""
    kind = as_ or BODY.get(picture)
    if not kind or (levels[0] == 2):
        return card_(picture, m, wide, long, count, let, at, turn, levels, more=more, plain=True, **k)
    out, own = [], {**(more or {}), **(let or {})}
    square = wide == long
    own_ = {**own, "kw": f"({wide}) / {UNIT}", **({} if square else {"kl": f"({long}) / {UNIT}"})}
    say = lambda v, n: f"{n}*{round(float(v) * UNIT)}" if round(float(v) * UNIT) else 0
    for lv, (path, laid, across) in enumerate(NETS[kind]):
        if levels[0] <= lv <= levels[1]:
            q = lambda thing: spread(thin[lv], count, thing)
            let_ = {**q(own_), **({"iq_": f"floor(i / {thin[lv]})"} if thin[lv] < 1 else {})}
            out.append(shell(across, [[say(p[0], "kw"), say(p[1], "kw" if square else "kl"), say(p[2], "kw")] for p in path], 0.0012, q(at), m, (lv, lv), points=[[round(float(u), 3), round(float(v), 3)] for u, v in laid], picture=picture, steps=1, hide="back left right top bottom", let=let_, count=fewer(count, thin[lv]), turn=q(turn), **{key: q(v) if key in ("when", "pick") else v for key, v in k.items()}))
    if levels[1] == 2:
        q = lambda thing: spread(thin[2], count, thing)
        out.append(card_(flat_ or picture, m, q(wide), q(long), fewer(count, thin[2]), {**q(own), **({"iq_": f"floor(i / {thin[2]})"} if thin[2] < 1 else {})}, q(at), q(turn), FAR, plain=True, **{key: q(v) if key in ("when", "pick") else v for key, v in k.items()}))
    return out


def bowed(picture, m, many, own, foot, az, wide, long, lean0, lean1, levels, fold=24, slim=None, **k):
    """A long leaf as one net: from `lean0` degrees at its foot it bends over to `lean1` at its tip, its halves hanging by `fold` degrees from its rib. `slim`: how wide the
    net is at each share of its length ((share, width), ...), where a stiff leaf carries it."""
    out = []
    for lv, n in ((0, 7), (1, 3), (2, 1)):
        if not levels[0] <= lv <= levels[1]:
            continue
        sums = dict(own, **({} if az == "az_" else {"az_": az}), lo=f"({long}) / {n}", wi=f"({wide}) / 2", l0=lean0, l1=lean1, sz_="sin(az_)", cz_="cos(az_)", fc="wi * %.4f" % np.cos(np.radians(fold)), fs="wi * %.4f" % np.sin(np.radians(fold)))
        r, y = "0", "0"
        rows = [("0", "0", "l0")]
        for j in range(n):
            sums[f"a{j}"] = f"l0 + (l1 - l0) * {(j + 0.5) / n:.4f}"
            sums[f"r{j}"] = f"{r} + lo * sin(a{j})"
            sums[f"y{j}"] = f"{y} + lo * cos(a{j})"
            r, y = f"r{j}", f"y{j}"
            rows.append((r, y, f"a{j}"))
        path, laid = [], []
        for q, (r, y, a) in enumerate(rows):
            f = 1 if slim is None else round(float(np.interp(q / n, *zip(*slim))), 3)
            fs, fc = ("fs", "fc") if f == 1 else (f"fs * {f}", f"fc * {f}")
            for s in (1, 0, -1):  # its upper side looks at the sky
                if s:
                    path.append([f"({r} + {fs} * cos({a})) * sz_ {'+' if s > 0 else '-'} {fc} * cz_", f"{y} - {fs} * sin({a})", f"({r} + {fs} * cos({a})) * cz_ {'-' if s > 0 else '+'} {fc} * sz_"])
                else:
                    path.append([f"{r} * sz_", y, f"{r} * cz_"])
                laid.append([round(0.5 - 0.5 * s * f, 4), round(q / n, 4)])
        out.append(shell(3, path, 0.0012, foot, m, (lv, lv), points=laid, picture=picture, steps=1, hide="back left right top bottom", let=sums, count=many, **k))
    return out


def strip(picture, m, wide, points, count, own, at, levels, turn=None, **k):
    """A band of one picture that follows a line of places [across, up, out], a net two points wide: thorns along a rib."""
    n = len(points)
    path = [[f"{x} {'-' if s < 0 else '+'} ({wide}) / 2" if x != "0" else f"{'0 - ' if s < 0 else ''}({wide}) / 2", y, z] for x, y, z in points for s in (-1, 1)]
    return shell(2, path, 0.0012, at, m, levels, points=[[u, round(j / (n - 1), 4)] for j in range(n) for u in (0, 1)], picture=picture, steps=1, hide="back left right top bottom", let=own, count=count, turn=turn, **k)
