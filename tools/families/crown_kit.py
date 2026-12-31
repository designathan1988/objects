"""The crown of a tree made of boughs that have a body. A bough is one part: a net of many leafy faces that stand round a tip as they grow there, a coat of them over its light side and
sprays that reach out of it in all directions, so that no crown shows the flat card it is made of. The wood that carries them is drawn through rings: it bends and thins out, and a limb leaves the trunk with a swelling.
Most of a tree's triangles stand in its leaves; the wood that they hide has few."""
import numpy as np
from lib import *

UNIT = 1000  # a bough one long


def sprays(cards):
    """One net of many faces: each is [its places, 2 to a row][their places in the picture], from its foot up. Between two of them the net runs through single points, which draw nothing."""
    path, spots = [], []
    for places, laid in cards:
        rows = len(places) // 2
        if path:
            path += [path[-1], path[-1], places[0], places[0]]
            spots += [spots[-1], spots[-1], laid[0], laid[0]]
        path += places
        spots += laid
    return path, spots


def card(foot, way, face, long, wide, droop=0.12, box=(0, 0, 1, 1), flip=False, bent=True):
    """A leafy face from `foot` along `way`, looking towards `face`: bent once, so that it is never seen as a line."""
    way = np.asarray(way, float); way /= np.linalg.norm(way)
    face = np.asarray(face, float); face = face - way * (face @ way); face /= np.linalg.norm(face)
    side = np.cross(way, face)
    u0, v0, u1, v1 = box
    if flip:
        u0, u1 = u1, u0
    out, laid = [], []
    for q in ((0, 0.5, 1) if bent else (0, 1)):
        c = np.asarray(foot, float) + way * long * q - face * droop * long * q * q * 2 + face * droop * long * q
        for s in (-1, 1):
            out.append(c + side * s * wide / 2 + (face * -0.10 * wide if q == 0.5 else 0))
            laid.append([u0 if s < 0 else u1, v0 + (v1 - v0) * q])
    return out, laid


def tuft(seed, coat=7, reach=6, *, bent=True, size=0.62, flat=0.62, spread=1.35, far=0.70):
    """The faces of one bough, foot at 0, its tip at y = 1, its light side towards +z: `coat` faces laid over a dome, `reach` sprays that grow out of it, `far` long. `flat`: how thick it is for its width."""
    r = np.random.default_rng(seed)
    faces = []
    for k in range(coat):  # over the light side: each looks out from the middle of the bough
        a = spread * (2 * ((k * 0.618 + 0.13) % 1) - 1)
        q = 0.30 + 0.60 * (k + 0.5) / coat
        out = np.array([np.sin(a) * 1.0, 0.9 * (q - 0.45), np.cos(a) * 0.9]); out /= np.linalg.norm(out)
        at = np.array([0, 0.46, 0]) + out * np.array([0.40, 0.44, flat * 0.52]) * r.uniform(0.85, 1.1)
        up = np.array([np.sin(a) * 0.5 + r.uniform(-0.4, 0.4), 1.0, -0.35 * q])
        up = up - out * (up @ out); up /= np.linalg.norm(up)
        s = size * r.uniform(0.9, 1.15)
        faces.append(card(at - up * s * 0.5, up, out + r.uniform(-0.35, 0.35, 3), s, s * 0.98, 0.16, flip=r.random() < 0.5, bent=bent))
    for k in range(reach):  # they show their leaves beyond the coat, and bow under their own weight
        a = 1.45 * (2 * (k + 0.5) / reach - 1) + r.uniform(-0.15, 0.15)
        way = np.array([np.sin(a), np.cos(a) * 0.9 + 0.25, r.uniform(-0.50, 0.40)])
        faces.append(card(np.array([0.16 * np.sin(a), 0.20 + 0.14 * np.cos(a), r.uniform(-0.05, 0.12)]), way, [r.uniform(-0.6, 0.6), r.uniform(-0.6, 0.2), 1.0 if r.random() < 0.65 else -0.7], far * (1.06 - 0.12 * abs(a)) * r.uniform(0.9, 1.1), size * 0.95, 0.24, flip=r.random() < 0.5, bent=bent))
    return faces


def fringe(seed, many=9, *, rows=5, wide=0.42, long=(1.7, 3.0)):
    """A branch whose twigs hang: foot at 0, tip at y = 1, down is -z. Strands leave it one after another to both sides, bow over and fall, each to its own length; a few lie along it and hide where they start."""
    r = np.random.default_rng(seed)
    faces = []
    for k in range(many):
        sg, y = (-1 if k % 2 else 1), (k + r.uniform(0.1, 0.9)) / many
        fall, off, slant, flip = r.uniform(*long), sg * r.uniform(0.10, 0.34), r.uniform(-0.9, 0.9), r.random() < 0.5
        side, places, laid = np.array([np.sin(slant), np.cos(slant), 0]), [], []
        for q in np.linspace(0, 1, rows):
            p = q ** 1.35  # the first piece is short: it bows there
            c = np.array([off * (1 - (1 - min(1, p / 0.22)) ** 2), y + 0.10 * min(1, p / 0.22), 0.06 * np.sin(np.pi * min(1, p / 0.20)) - fall * max(0, p - 0.05)])
            for s in (-1, 1):
                places.append(c + side * s * wide / 2 * (0.5 + 0.5 * min(1, p / 0.25)))
                laid.append([0 if (s < 0) != flip else 1, q])
        faces.append((places, laid))
    for k in range(3):
        a = (k - 1) * 0.5 + r.uniform(-0.1, 0.1)
        faces.append(card([0, 0.02, 0.03], [np.sin(a), np.cos(a), 0.10], [0, 0, 1], 1.15, 0.34, 0.22, flip=k == 1))
    return faces


def fir_bough(seed, forks=4, hung=5, *, bent=True, hang=0.40, across=0.80):
    """The bough of a spruce: foot at 0, tip at y = 1, its upper side towards +z: a flat spray along the whole of it, others that fork from it, and twigs that hang from it like a curtain."""
    r = np.random.default_rng(seed)
    faces = [card([0, 0.0, 0.0], [0, 1, 0.02], [0, 0, 1], 1.0, across * 0.80, 0.10, bent=bent)]
    for k in range(forks):
        sg, y = (-1 if k % 2 else 1), 0.10 + 0.50 * k / max(1, forks - 1)
        a = np.radians(r.uniform(26, 44))
        faces.append(card([0, y, 0.01], [sg * np.sin(a), np.cos(a), r.uniform(-0.10, 0.06)], [sg * r.uniform(-0.5, 0.1), 0, 1], (0.86 - 0.62 * y) * r.uniform(0.9, 1.1), across * 0.62, 0.16, flip=k % 2 == 0, bent=bent))
    for k in range(hung):
        y = 0.22 + 0.68 * (k + r.uniform(0.2, 0.8)) / max(1, hung)
        faces.append(card([r.uniform(-0.10, 0.10) * (1 - y), y, 0.02], [r.uniform(-0.25, 0.25), 0.22, -1], [(-1 if k % 2 else 1), r.uniform(-0.3, 0.3), 0], hang * (1.15 - 0.55 * y) * r.uniform(0.8, 1.15), 0.42 * r.uniform(0.85, 1.1), 0.10, flip=k % 3 == 0, bent=bent))
    return faces


def plate(seed, side=6, over=3, *, bent=True, size=0.52, lift=22, fall=0.16):
    """The leafy end of a branch as a broad-leaved tree bears it: foot at 0, tip at y = 1, its light side towards +z. Sprays leave its twig to both sides in one layer, a few stand up over it; between them one sees through."""
    r = np.random.default_rng(seed)
    faces = [card([0, 0.44, 0.0], [r.uniform(-0.12, 0.12), 1, 0.05], [0, 0, 1], size * 1.08, size * 0.98, fall, flip=r.random() < 0.5, bent=bent)]
    for k in range(side):
        sg, y = (-1 if k % 2 else 1), 0.10 + 0.62 * (k + r.uniform(0.1, 0.9)) / side
        a = np.radians(r.uniform(42, 74) - 18 * y)
        faces.append(card([0, y, 0], [sg * np.sin(a), np.cos(a), r.uniform(-0.18, 0.14)], [sg * r.uniform(-0.5, 0.3), r.uniform(-0.4, 0.2), 1], size * (1.10 - 0.25 * y) * r.uniform(0.85, 1.12), size * 0.92, fall, flip=r.random() < 0.5, bent=bent))
    for k in range(over):
        y, a = 0.18 + 0.55 * (k + r.uniform(0.2, 0.8)) / over, r.uniform(-0.9, 0.9)
        up = np.tan(np.radians(lift + r.uniform(0, 26)))
        faces.append(card([0, y, 0.01], [np.sin(a), np.cos(a), up], [r.uniform(-0.5, 0.5), -0.7, 0.8], size * r.uniform(0.80, 1.0), size * 0.88, fall * 1.3, flip=r.random() < 0.5, bent=bent))
    if bent:  # the twig itself: the stem in the picture, drawn out along the whole of it, in two ribbons that cross
        for face in ([0, 0, 1], [1, 0, 0]):
            faces.append(card([0, -0.02, 0], [0, 1, 0.02], face, 0.66, 0.018, 0, box=(0.493, 0.01, 0.507, 0.10), bent=False))
    return faces


def head(seed, across=3, around=5, *, heart=0.40):
    """A ball of stiff leaves round the end of an arm: foot at 0, the arm runs along y. Pictures whose leaves all come out of one point (`heart`, a share of their height) cross there in every direction."""
    r = np.random.default_rng(seed)
    faces = []
    for k in range(across):  # they hold the arm between them
        a = np.pi * (k + r.uniform(-0.1, 0.1)) / across
        faces.append(card([0, -heart, 0], [0, 1, 0], [np.sin(a), 0, np.cos(a)], 1.0, 1.0, 0, bent=False))
    for k in range(around):
        a, lean = 2 * np.pi * (k + r.uniform(-0.2, 0.2)) / around, np.radians(r.uniform(48, 80))
        way = np.array([np.sin(a) * np.sin(lean), np.cos(lean), np.cos(a) * np.sin(lean)])
        faces.append(card(-heart * 0.95 * way, way, [np.cos(a), r.uniform(0.2, 0.9), -np.sin(a)], 0.95, 0.95, 0, bent=False))
    return faces


def skirt(seed, many=8):
    """Dead leaves that lie back along an arm like shingles: the arm runs from y = 0 to y = 1, they hang from it towards its foot."""
    r = np.random.default_rng(seed)
    faces = []
    for k in range(many):
        a, y = 2.4 * k, 0.12 + 0.86 * (k + 0.5) / many
        out = np.array([np.sin(a), 0, np.cos(a)])
        faces.append(card(np.array([0, y, 0]) + out * 0.02, out * 0.55 + np.array([0, -1.0, 0]), out + np.array([0, 0.4, 0]), 0.42 * r.uniform(0.85, 1.2), 0.42, 0, box=(0.05, 0.36, 0.95, 1.0), flip=k % 2 == 0, bent=False))
    return faces


def arched(bend, *, rows=9, wide=0.30, fold=28, rise=0.0, flop=0.0, first=0.12):
    """A palm leaf as one net of three points across: it leaves its foot along y and bows by `bend` degrees on the way, its light side towards +z; its two halves hang from the rib by `fold` degrees, by `flop` more towards its tip."""
    path, laid, c, a = [], [], np.zeros(3), 0.0
    for k in range(rows):
        q = k / (rows - 1)
        if k:
            a = np.radians(bend) * ((q - 0.5 / (rows - 1)) ** 1.25)
            c = c + np.array([0, np.cos(a), -np.sin(a)]) / (rows - 1)
        up = np.array([0, np.sin(a), np.cos(a)])
        f = np.radians(fold + flop * q)
        half = wide / 2
        for s in (-1, 0, 1):
            path.append(c + s * half * np.cos(f) * np.array([1.0, 0, 0]) - abs(s) * half * np.sin(f) * up)
            laid.append([0.5 + 0.5 * s, q])
    return [(path, laid)]


def boughs(picture, m, s, count, let, foot, turn, levels, faces, when=None, across=2):
    """The bough `faces` as one part, `s` long (a formula)."""
    path, spots = sprays(faces)
    say = lambda p: [f"kb*{round(float(x) * UNIT)}" if round(float(x) * UNIT) else 0 for x in p]
    return shell(across, [say(p) for p in path], 0.0012, foot, m, levels, points=[[round(float(u), 3), round(float(v), 3)] for u, v in spots], picture=picture if picture.startswith("crown_") else f"crown_{picture}", steps=1, hide="back left right top bottom",
                 let={**let, "kb": f"({s}) / {UNIT}"}, count=count, when=when, turn=turn)


def aimed(az, el, ro):
    """How a part turns whose foot is at its place, whose tip points to the azimuth `az` at the elevation `el`, turned by `ro` about itself; its light side (+z) looks up."""
    pose = dict(az_=az, el_=el, ro_=f"180 + {ro}", ca_="cos(az_)", sa_="sin(az_)", ce_="cos(el_)", se_="sin(el_)", cr_="cos(ro_)", sr_="sin(ro_)", rx_="ca_ * cr_ + sa_ * se_ * sr_", ry_="0 - ce_ * sr_", rz_="ca_ * se_ * sr_ - sa_ * cr_")
    return pose, ["atan2(ce_ * ca_, ca_ * se_ * cr_ + sa_ * sr_)", "atan2(0 - rz_, sqrt(rx_ * rx_ + ry_ * ry_))", "atan2(ry_, rx_)"]


def grown(path, radii, material, levels, count=1, let=None, when=None, around=None, steps=None, **k):
    """Wood through rings: `path` its middles, `radii` as many."""
    return skin(path, [[f"{r}", f"{r}"] for r in radii], [0, 0, 0], material, levels, let=let, count=count, when=when, around=around, steps=steps, **k)
