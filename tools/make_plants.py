"""Draws the leaves, fronds and flowers of the plants for `card`: objects/textures/card_<name>.png, from nothing at all.
Neutral grey, its mean 0.5 in linear light, the outline in the alpha, the foot at the bottom centre. A long leaf is drawn once and cut in
three from foot to tip (name_1, name_2, name_3), so that three cards end to end can bend like an arch. Usage: python3 tools/make_plants.py [name ...]"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import leaf_photos

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "objects", "textures")
ONLY = set(sys.argv[1:])
SIZE, K = 512, 3  # pixels of a picture, and how many times finer it is drawn

lin = lambda s: np.where(s <= 0.04045, s / 12.92, ((s + 0.055) / 1.055) ** 2.4)
srgb = lambda l: np.where(l <= 0.0031308, l * 12.92, 1.055 * np.clip(l, 0, None) ** (1 / 2.4) - 0.055)
code = lambda f: np.uint8(np.clip(srgb(np.clip(np.asarray(f, float) * 0.5, 0, 1)), 0, 1) * 255 + 0.5)  # a tone of 1 is the middle grey
LIGHT = np.array([-0.5, 0.86])

# how wide a leaf is from foot (0) to tip (1)
OVATE = lambda s: np.sin(np.pi * np.clip(s, 0, 1) ** 0.75)
ROUND = lambda s: np.sqrt(np.clip(1 - (2 * s - 1) ** 2, 0, 1))
LANCE = lambda s: np.clip(s, 0, 1) ** 0.45 * np.clip(1 - s, 0, 1) ** 0.85 * 1.62
BLADE = lambda s: np.clip(1 - np.clip(s, 0, 1) ** 2.2, 0, 1)
PETAL = lambda s: np.clip(s, 0, 1) ** 0.7 * np.sqrt(np.clip(1 - s ** 5, 0, 1))


def curve(s, at, wide):
    """A smooth line through what `at` and `wide` say: the outline of a leaf."""
    q = np.linspace(-0.1, 1.1, 481)
    v = np.convolve(np.pad(np.interp(q, at, wide), 45, mode="edge"), np.hanning(91) / np.hanning(91).sum(), "valid")
    return np.interp(s, q, v)


def spread(q, r):
    """The mean of a square of 2 r + 1 pixels round each pixel."""
    for axis in (0, 1):
        total = np.cumsum(np.pad(q, [(r + 1, r) if k == axis else (0, 0) for k in (0, 1)]), axis)
        q = (np.take(total, range(2 * r + 1, total.shape[axis]), axis) - np.take(total, range(total.shape[axis] - 2 * r - 1), axis)) / (2 * r + 1)
    return q


class Board:
    """x runs from -0.5 to 0.5, y from 0 at the foot up to `tall`."""

    def __init__(self, tall=1, seed=1):
        self.k, self.tall, self.chance = SIZE * K, tall, np.random.default_rng(seed)
        self.tone, self.mask = Image.new("L", (self.k, self.k * tall), 128), Image.new("L", (self.k, self.k * tall), 0)
        self.t, self.m = ImageDraw.Draw(self.tone), ImageDraw.Draw(self.mask)
        self.which = np.random.default_rng(seed + 900)  # which photograph a leaf is taken from

    def px(self, p):
        p = np.asarray(p, float)
        return [(float(x), float(y)) for x, y in zip((p[:, 0] + 0.5) * self.k, (self.tall - p[:, 1]) * self.k)]

    def fill(self, p, f):
        q = self.px(p)
        self.t.polygon(q, fill=int(code(f)))
        self.m.polygon(q, fill=255)

    def shade(self, p, strength=0.45, soft=0.008, off=(0.004, -0.008)):
        """The shadow a leaf throws on those below it."""
        q, r = np.asarray(self.px(np.asarray(p) + np.asarray(off))), soft * self.k
        x0, y0 = np.floor(q.min(0) - 3 * r).astype(int)
        x1, y1 = np.ceil(q.max(0) + 3 * r).astype(int)
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, self.k), min(y1, self.k * self.tall)
        if x1 <= x0 or y1 <= y0:
            return
        s = Image.new("L", (x1 - x0, y1 - y0), 0)
        ImageDraw.Draw(s).polygon([(x - x0, y - y0) for x, y in q], fill=int(255 * strength))
        self.tone.paste(20, (x0, y0), s.filter(ImageFilter.GaussianBlur(r)))

    def blade(self, spine, left, right, tone, across=6, shadow=0.45):
        """A leaf along `spine`, `left` and `right` of it as wide as they say; `tone(s, t)` with s from foot to tip, t from -1 to 1 across."""
        p, d = np.asarray(spine, float), np.gradient(np.asarray(spine, float), axis=0)
        d /= np.maximum(np.hypot(*d.T), 1e-9)[:, None]
        n, t, s = np.stack([-d[:, 1], d[:, 0]], 1), np.linspace(-1, 1, across + 1), np.linspace(0, 1, len(p))
        off = np.where(t[None] < 0, -t[None] * np.asarray(left)[:, None], -t[None] * np.asarray(right)[:, None])
        v = p[:, None] + n[:, None] * off[..., None]
        outline = np.concatenate([v[:, 0], v[::-1, -1]])
        if shadow:
            self.shade(outline, shadow)
        sm, tm = np.meshgrid((s[1:] + s[:-1]) / 2, (t[1:] + t[:-1]) / 2, indexing="ij")
        sm = np.repeat(((s_ := np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))]))[1:] + s_[:-1])[:, None] / 2 / s_[-1], across, 1)
        f = np.broadcast_to(tone(sm, tm), sm.shape)
        self.fill(outline, float(f.mean()))
        for i in range(len(p) - 1):
            for j in range(across):
                self.t.polygon(self.px([v[i, j], v[i + 1, j], v[i + 1, j + 1], v[i, j + 1]]), fill=int(code(f[i, j])))

    def leaf(self, foot, way, long, wide, f=1.0, shape=OVATE, curl=0.0, veins=6, fold=0.2, rib=0.3, steps=14, across=8, shadow=0.45, teeth=0.0):
        """One leaf from `foot`, `way` degrees from upright (right is above 0). `curl` bends it, `fold` is how much its halves differ in light."""
        kind = {id(OVATE): "ovate" if long > 0.2 or teeth else "small", id(ROUND): "ovate", id(LANCE): "lance", id(PETAL): "petal"}.get(id(shape))
        if kind and long * self.k > 10:
            self.photo(kind, foot, way + curl * 0.5, long, wide, f, np.radians(curl) * 0.35, shadow)
            a = np.radians(way + curl * np.linspace(0, 1, 9))
            return np.asarray(foot, float) + np.concatenate([[[0, 0]], np.cumsum(np.stack([np.sin(a), np.cos(a)], 1)[1:] * long / 8, 0)])
        s = np.linspace(0, 1, steps + 1) if teeth or steps > 16 else (1 - np.cos(np.pi * np.linspace(0, 1, steps + 1))) / 2  # finer where it rounds
        a = np.radians(way + curl * s)
        step = np.stack([np.sin(a), np.cos(a)], 1)
        p = np.asarray(foot, float) + np.concatenate([[[0, 0]], np.cumsum((step[1:] + step[:-1]) / 2 * np.diff(s)[:, None] * long, 0)])
        w = np.maximum(shape(s), 0) * wide / 2 * (1 - teeth * (np.arange(steps + 1) % 2)) + long * 0.004
        side = np.array([-np.cos(np.radians(way)), np.sin(np.radians(way))]) @ LIGHT  # how the left half faces the light

        def tone(u, t):
            vein = np.exp(-(((u * veins - 0.7 * np.abs(t)) % 1 - 0.5) / 0.13) ** 2) * 0.14 if veins else 0
            return f * (1 - fold * np.sign(t) * (0.35 + side) + vein * np.abs(t) ** 0.3 + rib * np.exp(-(t * wide * self.k / 9) ** 2) - 0.12 * np.abs(t) ** 3 + 0.12 * (u - 0.5))
        self.blade(p, w, w, tone, across, shadow)
        return p

    def photo(self, kind, at, way, long, wide, f, bend=0.0, shadow=0.45, which=None):
        """A photographed leaf or flower in place of a drawn one; what lies under it is in its shadow."""
        got = leaf_photos.one(kind, self.which, long * self.k, wide * self.k * 1.1, way, bend, which)
        if got is None:
            return
        light, cover, (fx, fy) = got
        x, y = self.px([at])[0]
        ys, xs = np.nonzero(cover > 0.4)
        if len(xs) and (x - fx + xs.min() < 2 or x - fx + xs.max() > self.tone.width - 3 or y - fy + ys.min() < 2):
            return  # no leaf is cut off by the rim of its picture
        off = int(0.008 * self.k)
        pad = 2 * off
        x0, y0 = int(x) - fx - pad, int(y) - fy - pad
        grown = np.pad(cover, pad)
        X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(self.tone.width, x0 + grown.shape[1]), min(self.tone.height, y0 + grown.shape[0])
        if X1 <= X0 or Y1 <= Y0:
            return
        part = np.s_[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
        c = lin(np.asarray(self.tone.crop((X0, Y0, X1, Y1)), np.float32) / 255) * 2
        if shadow:
            c = c * (1 - min(0.92, shadow + 0.36) * np.asarray(Image.fromarray(np.uint8(np.roll(grown, (off, -off // 2), (0, 1)) * 255)).filter(ImageFilter.GaussianBlur(off * 0.7)), np.float32)[part] / 255)
        cover, light = grown[part], np.pad(light, pad, mode="edge")[part]
        lit = 1 + 0.16 * float(np.array([-np.cos(np.radians(way)), np.sin(np.radians(way))]) @ LIGHT) if kind not in leaf_photos.WHOLE else 1
        self.tone.paste(Image.fromarray(code(c * (1 - cover) + f * lit * light * cover)), (X0, Y0))
        solid = np.asarray(self.mask.crop((X0, Y0, X1, Y1)), np.float32) / 255
        self.mask.paste(Image.fromarray(np.uint8((solid + (1 - solid) * cover) * 255 + 0.5)), (X0, Y0))

    def stem(self, path, r0, r1, f=0.8, shadow=0.3):
        p = np.asarray(path, float)
        r = np.linspace(r0, r1, len(p))
        self.blade(p, r, r, lambda s, t: f * (1.15 - 0.45 * (t + 0.3) ** 2), 4, shadow)

    def lobed(self, at, way, size, f, rays, shadow=0.45):
        """A leaf with lobes: `rays` are (degrees from its axis, length) round from one side of the stalk to the other, tips and hollows in turn."""
        a = np.radians([way + d for d, _ in rays])
        q = np.asarray(at) + np.stack([np.sin(a), np.cos(a)], 1) * np.array([l for _, l in rays])[:, None] * size
        ring = np.concatenate([[at], q])
        if shadow:
            self.shade(ring, shadow)
        self.fill(ring, f)
        for k in range(len(q) - 1):
            tip = k if k % 2 else k + 1  # hollow, tip, hollow: each lobe has a light and a dark half
            lit = 0.24 * (np.array([-np.cos(a[tip]), np.sin(a[tip])]) @ LIGHT + 0.2) * (1 if k % 2 else -1)
            self.t.polygon(self.px([at, q[k], q[k + 1]]), fill=int(code(f * (1 - lit))))
        for k in range(1, len(q), 2):
            self.t.line(self.px([at, np.asarray(at) * 0.12 + q[k] * 0.88]), fill=int(code(f * 1.5)), width=max(2, int(size * self.k * 0.012)))

    def ball(self, at, r, f, shadow=0.5):
        a = np.linspace(0, 2 * np.pi, 25)[:-1]
        c = np.stack([np.cos(a), np.sin(a)], 1)
        self.shade(np.asarray(at) + c * r, shadow)
        self.fill(np.asarray(at) + c * r, f * 0.6)
        for q in np.linspace(0.9, 0.12, 9):
            self.t.polygon(self.px(np.asarray(at) + LIGHT * r * 0.4 * (1 - q) + c * r * q), fill=int(code(f * (0.6 + 0.75 * (1 - q)))))

    def save(self, name, pieces=1):
        a = np.asarray(self.mask.resize((SIZE, SIZE * self.tall), Image.BOX), float) / 255
        k = K
        c, m = lin(np.asarray(self.tone, float) / 255), np.asarray(self.mask, float) / 255
        small = lambda q: q.reshape(SIZE * self.tall, k, SIZE, k).mean((1, 3))
        c = small(c * m) / np.maximum(small(m), 1e-6)
        c = c * 0.5 / (c * a).sum() * a.sum()
        wide, sure = c * a, a.copy()  # beyond the outline the colour goes on, so that no grey rim shows from afar
        for r in (2, 6, 18):
            blur, weight = spread(wide, r), spread(sure, r)
            c = np.where(sure > 0.02, c, blur / np.maximum(weight, 1e-6))
            wide, sure = np.where(sure > 0.02, wide, blur), np.where(sure > 0.02, sure, weight)
        c = np.where(sure > 1e-4, np.clip(c, 0, 1), 0.5)
        rgba = np.uint8(np.dstack([srgb(c)] * 3 + [a]).clip(0, 1) * 255 + 0.5)
        for j in range(pieces):
            part = rgba[SIZE * (pieces - 1 - j):SIZE * (pieces - j)]
            Image.fromarray(part, "RGBA").save(os.path.join(OUT, f"card_{name}{f'_{j + 1}' if pieces > 1 else ''}.png"), optimize=True)
        print("card", name, "covers", round(float(a.mean()), 2))


# ------------------------------------------------------------------ what is drawn


def cushion(seed, many, long, wide, shape=OVATE, low=0.5, high=1.35, veins=5, reach=0.44, loose=70, draw=None, knots=0):
    """Leaves that point every way, the dark ones inside and below, the light ones on top; in `knots` with the
    soil seen between them, if it says how many."""
    b = Board(1, seed)
    r = b.chance
    homes = [(j * 137.5 + 40 * r.random(), 0.40 * np.sqrt((j + 0.5) / knots)) for j in range(knots)]
    for i in range(many):
        t = i / many
        far, a = reach * r.random() ** 0.62 * (1 - 0.25 * t), r.random() * 360
        at = np.array([far * np.sin(np.radians(a)), 0.5 + far * np.cos(np.radians(a))])
        if knots:
            round_, off = homes[i % knots]
            at = np.array([off * np.sin(np.radians(round_)), 0.5 + off * np.cos(np.radians(round_))]) + r.normal(size=2) * 0.034
        way, l = a + (r.random() - 0.5) * 2 * loose, long * (0.75 + 0.5 * r.random())
        f = low + (high - low) * (0.4 * r.random() + 0.6 * t)
        d = np.array([np.sin(np.radians(way)), np.cos(np.radians(way))])
        at = np.clip(at - d * l * 0.35, -0.49, 0.99)
        end = at + d * l
        if max(abs(end[0]), abs(end[1] - 0.5)) > 0.485:
            continue
        if draw:
            draw(b, at, way, l, f)
        else:
            b.leaf(at, way, l, wide * (0.85 + 0.3 * r.random()), f, shape, (r.random() - 0.5) * 50, veins, steps=10, across=6)
    return b


def shoots(seed, arms, pairs, long, wide, shape=OVATE, angle=52, heart=26, veins=5):
    """Shoots that spread from the middle, seen from their tips: dense within, single leaves at the rim, so that neighbours melt together."""
    b = Board(1, seed)
    r = b.chance
    for ring in (1, 0):
        for k in range(arms):
            a = (k + 0.5 * ring + 0.5 * r.random()) * 360 / arms
            reach = (0.44 if ring else 0.34) * (0.8 + 0.2 * r.random()) - long * 0.5
            d = np.array([np.sin(np.radians(a)), np.cos(np.radians(a))])
            b.stem([(0, 0.5), d * reach / 2 + [0, 0.5], d * reach + [0, 0.5]], 0.005, 0.003, 0.6)
            for j in range(pairs + 1):
                q = 1 - j / (pairs + 1) if j else 1
                f = (0.62 if ring else 0.85) + 0.5 * r.random() + 0.12 * q
                at = d * reach * q + [0, 0.5]
                for side in (-1, 1) if j else (0,):
                    b.leaf(at, a + side * angle * (0.8 + 0.4 * r.random()), min(long * (0.8 + 0.4 * r.random()), 0.49 - reach * q + 0.1), wide * (0.85 + 0.3 * r.random()), f, shape, (r.random() - 0.5) * 40, veins, steps=14, across=10)
    for i in range(heart):
        a, far = i * 137.5, 0.2 * np.sqrt(1 - i / heart)
        b.leaf((far * np.sin(np.radians(a)) * 0.6, 0.5 + far * np.cos(np.radians(a)) * 0.6), a + 40 * (r.random() - 0.5), long * (0.7 + 0.3 * r.random()), wide * 0.9, 0.95 + 0.5 * i / heart, shape, 0, veins, steps=12, across=6)
    return b


def twigs(seed, stems, spread, leaves, long, wide, angle, shape=LANCE, droop=0.0, high=0.95, low=0.12, veins=0, f0=0.65, f1=1.3, thick=0.006, pairs=False, teeth=0.0):
    """Twigs that rise from one foot, their leaves in turn on one side and the other, the last one at the tip."""
    b = Board(1, seed)
    r = b.chance
    for k in range(stems):
        a = (k - (stems - 1) / 2) / max(1, (stems - 1) / 2) * spread + (r.random() - 0.5) * 8
        tall, bend = high * (0.8 + 0.2 * r.random()) * (1 - 0.18 * abs(a) / 60), a * 0.5
        s = np.linspace(0, 1, 15)
        w = np.radians(a + bend * s)
        p = np.concatenate([[[0, 0]], np.cumsum(np.stack([np.sin(w), np.cos(w)], 1)[1:] * tall / 14, 0)])
        b.stem(p, thick, thick * 0.4, 0.75)
        for j in range(leaves):
            q = low + (1 - low) * (j + 0.5 * r.random()) / leaves
            at = np.array([np.interp(q, s, p[:, 0]), np.interp(q, s, p[:, 1])])
            for side in (1, -1) if pairs else ((1,) if j % 2 else (-1,)):
                way = a + bend * q + side * angle * (1 - 0.55 * q) * (0.8 + 0.4 * r.random())
                l = long * (0.75 + 0.45 * r.random()) * (1 - 0.35 * max(0, q - 0.6))
                b.leaf(at, way, l, wide * (0.85 + 0.3 * r.random()), f0 + (f1 - f0) * (0.5 * r.random() + 0.5 * q), shape, droop * np.sign(way) * (0.6 + 0.8 * r.random()), veins, steps=12, across=6, teeth=teeth)
        b.leaf(p[-2], a + bend, long * 0.8, wide * 0.9, f1, shape, droop * 0.5 * np.sign(a + 0.1), veins, steps=12, across=6, teeth=teeth)
    return b


def fern(seed=3, pairs=42):
    b = Board(3, seed)
    r = b.chance
    b.stem([(0, y) for y in np.linspace(0, 2.96, 30)], 0.02, 0.006, 0.9)
    for k in range(pairs):
        s = (k + 0.5) / pairs
        y = 0.16 + 2.74 * s ** 0.93
        l = 0.475 * min(1, 0.45 + 2.6 * s) * (1 - s ** 2.6) ** 0.9 + 0.035
        for side in (-1, 1):
            way = side * (84 - 38 * s + (r.random() - 0.5) * 8)
            lobes = 1 - 0.24 * (np.arange(21) % 2)
            shape = lambda u: np.interp(u, [0, 0.08, 0.35, 1], [0.7, 1, 0.92, 0.05]) * np.interp(u * 20, np.arange(21), lobes)
            b.leaf((0, y + side * 0.012), way, l, 0.112 * (1 - 0.35 * s), 0.8 + 0.35 * r.random() + 0.25 * s, shape, -side * 14, 0, 0.16, 0.28, steps=20, across=4, shadow=0.5)
    b.stem([(0, y) for y in np.linspace(0, 2.9, 30)], 0.014, 0.004, 1.35, 0)
    return b


def tree_fern(seed=5, pairs=26):
    b = Board(3, seed)
    r = b.chance
    b.stem([(0, y) for y in np.linspace(0, 2.96, 30)], 0.026, 0.006, 0.55)
    for k in range(pairs):
        s = (k + 0.5) / pairs
        y, l = 0.22 + 2.7 * s ** 0.94, 0.47 * min(1, 0.4 + 2.4 * s) * (1 - s ** 3) ** 0.9 + 0.03
        for side in (-1, 1):
            way, f = side * (80 - 32 * s + (r.random() - 0.5) * 8), 0.75 + 0.4 * r.random() + 0.2 * s
            d = np.array([np.sin(np.radians(way)), np.cos(np.radians(way))])
            foot = np.array([0, y])
            b.stem([foot, foot + d * l * 0.5, foot + d * l], 0.006, 0.002, 0.9)
            for j in range(13):
                q = (j + 0.6) / 13.5
                for up in (-1, 1):
                    b.leaf(foot + d * l * q, way + up * 62, 0.062 * (1 - q ** 2.2) + 0.012, 0.024, f * (0.9 + 0.25 * r.random()), BLADE, 0, 0, 0.1, 0.25, steps=4, across=2, shadow=0.35 if up > 0 else 0)
    return b


def fan(seed, many, wide, lean, arch, long=0.96, low=0.5, high=1.4, foot=0.12):
    """Blades of grass from one foot, those behind darker; they lean `lean` degrees at most and bend over by `arch` more."""
    b = Board(1, seed)
    r = b.chance
    for i in range(many):
        t, a = i / many, (r.random() * 2 - 1)
        lean_, bend = a * lean, a * arch * (0.5 + 0.8 * r.random())
        l = long * (0.55 + 0.45 * r.random())
        x = a * foot + (r.random() - 0.5) * 0.04
        while True:  # shorten what would leave the picture
            q = np.radians(lean_ + bend * np.linspace(0, 1, 16) ** 1.5)
            end = np.cumsum(np.stack([np.sin(q), np.cos(q)], 1) * l / 16, 0)
            if np.abs(end[:, 0] + x).max() < 0.485 and end[:, 1].max() < 0.985:
                break
            l *= 0.94
        s = np.linspace(0, 1, 17)
        p = np.concatenate([[[x, 0]], end + [x, 0]])
        f = low + (high - low) * (0.55 * t + 0.45 * r.random())
        w = wide / 2 * np.clip(1 - s ** 2.4, 0.03, 1) * (0.75 + 0.5 * r.random())
        b.blade(p, w, w, lambda u, v: f * (0.72 + 0.42 * u + 0.22 * np.sign(v) * np.sign(a)), 2, 0.35)
    return b


def strap(seed=8):
    """A long leaf with a pale rib and waved edges: corn, cane, reeds."""
    b = Board(3, seed)
    s = np.linspace(0, 1, 91)
    w = np.interp(s, [0, 0.12, 0.35, 0.6, 0.85, 1], [0.30, 0.42, 0.47, 0.42, 0.24, 0.01])
    wave = lambda q: 0.025 * np.sin(s * 34 + q) * np.sin(np.pi * s)
    tone = lambda u, t: 0.95 * (1 + 0.16 * np.sign(t) * (0.6 + 0.4 * np.sin(u * 34 + 2 * t)) + 0.07 * np.sin(t * 46) + 0.55 * np.exp(-(t / 0.055) ** 2) - 0.1 * np.abs(t) ** 2 + 0.12 * u)
    b.blade(np.stack([0 * s, 2.985 * s], 1), w + wave(0), w + wave(1.8), tone, 48, 0)
    return b


def banana(seed=9):
    """A broad leaf that the wind has torn along its veins into strips."""
    b = Board(3, seed)
    r = b.chance
    half = lambda y: np.interp(y, [0, 0.2, 0.42, 0.9, 1.6, 2.3, 2.75, 2.95], [0.0, 0.0, 0.3, 0.45, 0.475, 0.42, 0.26, 0.0])
    for side in (-1, 1):
        y = 0.2
        while y < 2.93:
            l = min(0.05 + 0.24 * r.random() ** 1.3, 2.95 - y)
            gap, deep = (0.0, 0) if r.random() < 0.25 else (0.012 + 0.05 * r.random(), 0.3 + 0.6 * r.random())
            slope, tilt, f = 0.16, (r.random() - 0.5) * 0.34, 0.94 + 0.24 * r.random()
            q = np.linspace(0, 1, 9)
            line = lambda v, cut: np.stack([side * half(v + 0.02) * q, v + slope * q * min(1, half(v + 0.02) / 0.3) + cut * np.clip((q - deep) / max(1 - deep, 0.01), 0, 1)], 1)
            low, high = line(y, gap * 0.5), line(y + l, -gap * 0.5 if y + l < 2.94 else 0)
            rows = 14
            strip = np.concatenate([low, high[::-1]])
            b.fill(strip, f)
            for j in range(rows):
                a0, a1 = j / rows, (j + 1) / rows
                for c in range(8):
                    m = lambda a, k: low[k] * (1 - a) + high[k] * a
                    v = f * (1 + tilt * (a0 - 0.5) * 1.6 + 0.09 * (1 if int((y + a0 * l) * 60) % 2 else -1) * (0.4 + 0.6 * q[c]) + side * 0.07 - 0.14 * q[c] ** 2 + 0.16 * (1 - q[c]) ** 4)
                    b.t.polygon(b.px([m(a0, c), m(a0, c + 1), m(a1, c + 1), m(a1, c)]), fill=int(code(v)))
            y += l
    b.stem([(0, y) for y in np.linspace(0, 2.94, 40)], 0.035, 0.006, 1.5, 0.35)
    return b


def paddle(seed=10):
    b = Board(1, seed)
    b.stem([(0, 0), (0, 0.1), (0, 0.2)], 0.035, 0.035, 1.3)
    s = np.linspace(0, 1, 181)
    w = 0.47 * curve(s, [0, 0.03, 0.12, 0.3, 0.55, 0.78, 0.92, 1], [0, 0.2, 0.62, 0.95, 1, 0.8, 0.45, 0])
    tone = lambda u, t: (1 + 0.2 * np.sign(-t) + 0.10 * np.sin((u * 1.0 - 0.13 * np.abs(t)) * 150) + 0.7 * np.exp(-(t / 0.05) ** 2) - 0.16 * np.abs(t) ** 2)
    b.blade(np.stack([0 * s, 0.05 + 0.94 * s], 1), w, w * 0.96, tone, 40, 0)
    return b


def flower(b, at, r, petals, wide, f=1.0, shape=PETAL, spin=0.0, veins=0, heart=0.16, shadow=0.45):
    """A flower seen from the front."""
    if shape is PETAL and petals == 5 or petals >= 13:
        b.photo("five" if petals == 5 else "ray", at, spin, 2 * r, 2 * r / 1.1, f, 0, shadow)
        return
    for k in range(petals):
        way = spin + 360 * k / petals
        b.leaf(at, way, r, r * wide, f * (0.86 + 0.22 * b.chance.random()), shape, (b.chance.random() - 0.5) * 14, veins, 0.10, 0.10, steps=22, across=12, shadow=shadow)
    if heart:
        b.ball(at, r * heart, f * 0.62, 0.3)


def tuft(seed=44, many=52):
    """Grass that stands on one foot: the blades behind dark, those before them light."""
    b = Board(1, seed)
    r = b.chance
    for k in range(many):
        t, out = k / many, 2 * r.random() - 1
        b.photo("blade", (out * 0.10, 0), out * 34 + 10 * (r.random() - 0.5), (0.62 + 0.36 * r.random()) * (1 - 0.22 * abs(out)), 0.05 + 0.03 * r.random(), (0.5 + 0.8 * t) * (0.85 + 0.3 * r.random()), out * 0.28 + 0.2 * (r.random() - 0.5), 0.35)
    return b


def single():
    """One leaf that fills its picture."""
    b = Board(1, 45)
    b.photo("ovate", (0, 0.004), 0, 0.985, 0.78, 1.0, 0, 0, which=2)
    return b


def daisy(seed=11):
    b = Board(1, seed)
    long_petal = lambda s: np.interp(s, [0, 0.2, 0.7, 0.92, 1], [0.35, 0.7, 1, 0.75, 0.15])
    flower(b, (0, 0.5), 0.485, 19, 0.30, 0.92, long_petal, 6, 0, 0)
    flower(b, (0, 0.5), 0.44, 17, 0.28, 1.1, long_petal, 0, 0, 0.0)
    return b


def posy(seed=12, many=26):
    """Many small flowers close together: what flowers in bunches."""
    b = Board(1, seed)
    for i in range(many):
        t = i / many
        a, far = i * 137.5, 0.37 * np.sqrt(1 - t)  # the middle ones last, on top
        r = 0.12 * (0.85 + 0.3 * b.chance.random())
        flower(b, (far * np.sin(np.radians(a)), 0.5 + far * np.cos(np.radians(a))), r, 5, 0.95, 0.45 + 0.85 * t * b.chance.random() ** 0.4, PETAL, b.chance.random() * 72, 0, 0.13)
    return b


def daisies(only_hearts=False, seed=30, many=15):
    """A bunch of daisies from above; their hearts are a picture of their own, laid over it in another colour."""
    b = Board(1, seed)
    long_petal = lambda s: np.interp(s, [0, 0.2, 0.7, 0.92, 1], [0.35, 0.7, 1, 0.75, 0.15])
    for i in range(many):
        t = i / many
        a, far, size = i * 137.5, 0.35 * np.sqrt(1 - t), 0.132 * (0.85 + 0.3 * b.chance.random())
        at, spin = (far * np.sin(np.radians(a)), 0.5 + far * np.cos(np.radians(a))), b.chance.random() * 40
        if only_hearts:
            b.ball(at, size * 0.27, 1, 0)
        else:
            flower(b, at, size, 13, 0.36, 0.8 + 0.35 * t, long_petal, spin, 0, 0)
    return b


def hibiscus(seed=31):
    """Five broad petals that overlap, and the long stamen."""
    b = Board(1, seed)
    broad = lambda s: curve(s, [0, 0.3, 0.7, 0.92, 1.02], [0.1, 0.72, 1.05, 0.95, 0.2])
    for k in range(5):
        way = k * 72 + 8
        b.leaf((0, 0.5), way, 0.475, 0.50, 0.92 + 0.12 * (k % 2), broad, 0, 0, 0.12, 0.12, steps=24, across=12)
        for z in (-0.5, 0, 0.5):
            b.leaf((0, 0.5), way + z * 32, 0.36, 0.012, 1.16, BLADE, 0, 0, 0, 0, steps=4, across=2, shadow=0)
        b.leaf((0, 0.5), way, 0.15, 0.10, 0.45, LANCE, 0, 0, 0, 0, steps=8, across=4, shadow=0)
    b.stem([(0, 0.5), (0.05, 0.58), (0.09, 0.69)], 0.014, 0.010, 1.5)
    for i in range(16):
        b.ball((0.06 + 0.05 * b.chance.random(), 0.61 + 0.10 * b.chance.random()), 0.013, 1.7, 0.2)
    return b


def reed(seed=32):
    """The upright straps of a cattail."""
    b = Board(1, seed)
    for i in range(17):
        a, t = (b.chance.random() * 2 - 1), i / 17
        s = np.linspace(0, 1, 21)
        l = 0.97 * (0.62 + 0.38 * b.chance.random())
        q = np.radians(a * 9 + a * 26 * s ** 3)
        p = np.concatenate([[[0, 0]], np.cumsum(np.stack([np.sin(q), np.cos(q)], 1)[1:] * l / 20, 0)]) + [a * 0.22, 0]
        w = 0.016 * np.clip(1 - s ** 4, 0.05, 1)
        f = 0.6 + 0.7 * (0.5 * t + 0.5 * b.chance.random())
        b.blade(p, w, w, lambda u, v: f * (0.8 + 0.3 * u + 0.16 * np.sign(v)), 2, 0.35)
    return b


def stand(seed, stalks, leaves, long, wide, first, arc, tassel=False, ears=False):
    """Three or so stalks of a crop seen from the side, their long leaves arching to left and right."""
    b = Board(1, seed)
    r = b.chance
    for k in range(stalks):
        x, tall = ((k + 0.5) / stalks - 0.5) * 0.62 + 0.03 * (r.random() - 0.5), (0.80 if tassel else 0.72) * (0.92 + 0.12 * r.random())
        dark = 0.72 + 0.28 * (k % 2)
        b.stem([(x, 0), (x + 0.008, tall / 2), (x, tall)], 0.013, 0.006, dark * 0.95)
        for j in range(1, 14):
            b.stem([(x - 0.013, tall * j / 14), (x + 0.013, tall * j / 14)], 0.002, 0.002, dark * 0.6, 0)
        for j in range(leaves):
            q, side = (j + 0.4 + 0.3 * r.random()) / leaves, 1 if (j + k) % 2 else -1
            l = long * (0.75 + 0.35 * r.random()) * (1 - 0.35 * abs(q - 0.45))
            s = np.linspace(0, 1, 25)
            for _ in range(20):
                a = np.radians(side * (first * (1 - 0.35 * q) + arc * (0.8 + 0.4 * r.random()) * s ** 1.3))
                p = np.concatenate([[[0, 0]], np.cumsum(np.stack([np.sin(a), np.cos(a)], 1)[1:] * l / 24, 0)]) + [x, tall * (0.10 + 0.88 * q)]
                if np.abs(p[:, 0]).max() < 0.49 and p[:, 1].max() < 0.985 and p[:, 1].min() > 0.01:
                    break
                l *= 0.93
            w = wide / 2 * np.interp(s, [0, 0.15, 0.4, 0.75, 1], [0.5, 0.95, 1, 0.6, 0.04])
            f = dark * (0.75 + 0.45 * r.random() + 0.2 * q)
            b.blade(p, w, w, lambda u, v: f * (1 + 0.17 * np.sign(v) * side + 0.35 * np.exp(-(v / 0.2) ** 2) + 0.12 * (0.5 - u)), 6, 0.4)
        if ears:
            for side in (1, -1)[:1 + k % 2]:
                b.leaf((x + side * 0.012, tall * (0.40 + 0.06 * k % 3)), side * 16, 0.13, 0.042, 1.15, OVATE, 0, 0, 0.22, 0, steps=10, across=6)
        if tassel:
            for z in (-34, 30, -16, 14, 0):
                b.leaf((x, tall * 0.985), z, 0.15 * (0.8 + 0.3 * r.random()), 0.013, 1.35, OVATE, z * 0.8, 0, 0.1, 0, steps=8, across=2)
    return b


def petal():
    b = Board(1, 37)
    b.leaf((0, 0.01), 0, 0.97, 0.62, 1, lambda s: curve(s, [0, 0.3, 0.6, 0.85, 1.01], [0.25, 0.85, 1.05, 0.7, 0]), 0, 0, 0.08, 0.10, steps=40, across=12, shadow=0)
    return b


def cactus_pad(seed=33):
    b = Board(1, seed)
    s = np.linspace(0, 1, 61)
    w = 0.46 * curve(s, [0, 0.04, 0.2, 0.6, 0.85, 0.96, 1.01], [0.12, 0.26, 0.6, 1.02, 0.84, 0.5, 0])
    b.blade(np.stack([0 * s, 0.985 * s], 1), w, w, lambda u, t: 0.95 * (1.05 - 0.22 * (t * 0.8 + 0.15) ** 2 - 0.1 * t + 0.12 * u), 24, 0)
    for row in range(7):
        for k in range(-3, 4):
            y, x = 0.14 + 0.125 * row, (k + 0.5 * (row % 2)) * 0.135
            if abs(x) < np.interp(y / 0.985, s, w) - 0.04:
                b.ball((x, y), 0.013, 1.6, 0.35)
    return b


def pad_spines(seed=38):
    """The spines of one face of a pad, to be laid over it."""
    b = Board(1, seed)
    for row in range(7):
        for k in range(-3, 4):
            y, x = 0.14 + 0.125 * row, (k + 0.5 * (row % 2)) * 0.135
            if abs(x) < 0.46 * np.interp(y, [0, 0.2, 0.6, 0.85, 1], [0.12, 0.6, 1, 0.8, 0.2]) - 0.03:
                for j in range(6):
                    b.leaf((x, y), j * 60 + 40 * b.chance.random(), 0.05 * (0.6 + 0.5 * b.chance.random()), 0.0085, 0.9 + 0.3 * b.chance.random(), BLADE, 0, 0, 0, 0, steps=3, across=2, shadow=0)
                b.ball((x, y), 0.011, 0.6, 0)
    return b


def pods(seed=34):
    """A ripe soy plant: bare stalks hung with pods."""
    b = Board(1, seed)
    r = b.chance
    for k in range(5):
        a = (k - 2) * 13 + 6 * (r.random() - 0.5)
        d = np.array([np.sin(np.radians(a)), np.cos(np.radians(a))])
        l = 0.93 * (0.82 + 0.18 * r.random())
        b.stem([(0, 0), d * l / 2, d * l], 0.008, 0.004, 0.75)
        for j in range(11):
            for side in (-1, 1):
                b.leaf(d * l * (0.14 + 0.083 * j), a + side * (38 + 30 * r.random()), 0.095, 0.026, 0.75 + 0.6 * r.random(), OVATE, side * 24, 0, 0.2, 0, steps=8, across=4)
    return b


def pompom(seed=13):
    """Rings of petals, the outer ones first: marigold, carnation, dahlia."""
    b = Board(1, seed)
    for ring in range(8):
        q = 1 - ring / 8
        flower(b, (0, 0.5), 0.485 * q ** 0.85, int(9 + 14 * q), 0.42 + 0.5 * (1 - q), 0.75 + 0.5 * (1 - q), PETAL, ring * 13, 0, 0)
    return b


def clover_leaf(b, at, way, size, f):
    """Three round leaflets, each with its pale arrow."""
    for k in (-1, 1, 0):
        a = way + 118 * k
        heart = lambda s: np.interp(s, [0, 0.35, 0.7, 0.93, 1], [0.12, 0.72, 1, 0.8, 0.45])
        p = b.leaf(at, a, size, size * 0.92, f, heart, 0, 6, 0.14, 0.22, steps=12, across=8, shadow=0.45)
        d, n = (p[-1] - p[0]) / size, np.array([-(p[-1] - p[0])[1], (p[-1] - p[0])[0]]) / size
        for side in (-1, 1):
            c = np.asarray(at) + d * size * 0.62
            b.t.polygon(b.px([c, c + n * side * size * 0.30 - d * size * 0.2, c + n * side * size * 0.30 - d * size * 0.3, c - d * size * 0.12]), fill=int(code(f * 1.5)))


def clovers():
    return cushion(15, 120, 0.15, 0, draw=lambda b, at, way, l, f: clover_leaf(b, at, way, l * 0.62, f), reach=0.43)


IVY = [(-158, 0.34), (-122, 0.66), (-90, 0.55), (-55, 0.84), (-26, 0.62), (0, 1.05), (26, 0.62), (55, 0.84), (90, 0.55), (122, 0.66), (158, 0.34)]


def ivy_mat():
    b = Board(1, 16)
    r = b.chance
    for i in range(300):
        t = i / 300
        x, y = (r.random() - 0.5) * 0.80, 0.11 + 0.82 * r.random()
        if (abs(x) / 0.4) ** 3 + (abs(y - 0.52) / 0.41) ** 3 > 1.12 - 0.35 * r.random():
            continue
        l = 0.085 * (0.7 + 0.6 * r.random())
        b.lobed((x, y + 0.03), 180 + (r.random() - 0.5) * 110, l, 0.5 + 0.95 * (0.45 * r.random() + 0.55 * t), IVY)
    return b


def ivy_trail():
    b = Board(1, 17)
    r = b.chance
    for k, a in enumerate((-13, 9, 0)):
        s = np.linspace(0, 1, 20)
        x = np.sin(np.radians(a)) * s * 0.9 + 0.035 * np.sin(s * 9 + k * 2) * s
        p = np.stack([x, 0.90 * s * (1 - 0.12 * abs(k - 2))], 1)
        b.stem(p, 0.006, 0.003, 0.6)
        for j in range(11):
            q, side = (j + 0.6) / 11, 1 if j % 2 else -1
            at = np.array([np.interp(q, s, p[:, 0]), np.interp(q, s, p[:, 1])]) + [side * 0.05, 0.015]
            b.lobed(at, side * 62 + a + (r.random() - 0.5) * 40, 0.115 * (1.1 - 0.5 * q) * (0.8 + 0.4 * r.random()), 0.7 + 0.6 * r.random(), IVY)
    return b


def plume(seed=18):
    """A feather of fine silky hairs: pampas grass."""
    b = Board(1, seed)
    r = b.chance
    b.stem([(0, 0), (0, 0.5), (0.0, 0.9)], 0.012, 0.004, 0.8)
    tufts = [(r.random() ** 0.85, r.random(), r.random()) for _ in range(46)]  # it hangs together in locks, with gaps between them
    for i in range(1350):
        lock = tufts[i % 46]
        q = np.clip(lock[0] + 0.05 * r.normal(), 0, 1)
        y, side = 0.05 + 0.72 * q, -1 if (i % 46) % 2 else 1
        l = 0.36 * np.interp(q, [0, 0.15, 0.5, 1], [0.40, 0.95, 0.85, 0.60]) * (0.45 + 0.35 * lock[1] + 0.35 * r.random())
        b.leaf((side * 0.01 * r.random(), y), side * (10 + 34 * lock[2] * (1 - 0.5 * q) + 10 * r.normal() * 0.6), l, 0.0075, 0.62 + 0.62 * r.random() * (0.6 + 0.4 * i / 1500) + 0.12 * side, BLADE, side * 34 * r.random(), 0, 0, 0, steps=5, across=1, shadow=0.0 if i % 3 else 0.12)
    return b


def panicle(seed=19):
    """The open head of a tall grass: thin branches with small grains."""
    b = Board(1, seed)
    r = b.chance
    b.stem([(0, 0), (0.0, 0.5), (0.0, 0.97)], 0.008, 0.004, 0.9)
    for k in range(17):
        q = k / 17
        for side in (-1, 1):
            way, l = side * (58 - 40 * q + 14 * r.random()), 0.40 * (1 - q) ** 0.9 * (0.55 + 0.45 * r.random()) + 0.03
            p = b.leaf((0, 0.12 + 0.72 * q), way, l, 0.008, 0.9, BLADE, side * 26, 0, 0, 0, steps=10, across=1, shadow=0)
            for j in range(3, 11):
                for z in (-1, 1):
                    b.leaf(p[j], way + z * 28, 0.042, 0.017, 0.75 + 0.55 * r.random(), OVATE, 0, 0, 0.2, 0, steps=5, across=2, shadow=0.25)
    b.leaf((0, 0.84), 0, 0.15, 0.03, 1.2, OVATE, 0, 0, steps=6, across=2)
    return b


def spines(seed=20):
    b = Board(1, seed)
    for k in range(13):
        a = k * 360 / 13 + 10 * b.chance.random()
        b.leaf((0, 0.5), a, 0.48 * (0.65 + 0.35 * b.chance.random()), 0.034, 0.9 + 0.3 * b.chance.random(), BLADE, 0, 0, 0.1, 0, steps=3, across=2, shadow=0)
    b.ball((0, 0.5), 0.075, 0.8, 0)
    return b


def lily_pad(seed=21):
    """The face of a great round floating leaf: ribs that fork from the middle, and the skin raised between them."""
    b = Board(1, seed)
    a = np.linspace(0, 2 * np.pi, 289)
    c = np.stack([np.sin(a), np.cos(a)], 1)
    r = np.linspace(0, 0.49, 81)
    b.fill(np.array([0, 0.5]) + c[:-1] * 0.49, 1)
    for i in range(80):
        for j in range(288):
            q, w = (r[i] + r[i + 1]) / 2 / 0.49, (j + 0.5) / 288
            ribs = 12 if q < 0.35 else 24 if q < 0.68 else 48
            line = np.exp(-(((w * ribs) % 1 - 0.5) / ribs * 2 * np.pi * q / 0.012) ** 2)
            f = 0.93 + 0.36 * line + 0.07 * np.sin(q * 60 + 1.5 * np.sin(w * 2 * np.pi * 24)) - 0.16 * q ** 4 + 0.15 * np.exp(-(q / 0.05) ** 2)
            b.t.polygon(b.px(np.array([0, 0.5]) + np.array([c[j] * r[i], c[j + 1] * r[i], c[j + 1] * r[i + 1], c[j] * r[i + 1]])), fill=int(code(f)))
    return b


def salad(seed, ruffle, veins, pale):
    """A broad garden leaf with a pale fleshy rib that forks: lettuce (curled edges) and cabbage (plain ones)."""
    b = Board(1, seed)
    r = b.chance
    s = np.linspace(0, 1, 161)
    base = 0.45 * curve(s, [0, 0.12, 0.35, 0.65, 0.9, 1.0], [0.14, 0.42, 0.88, 1.03, 0.8, 0.15])
    frill = lambda q: ruffle * (np.sin(s * 47 + q) + 0.7 * np.sin(s * 83 + 2 * q)) * s ** 0.6
    curl = [r.random() * 6 for _ in range(4)]

    def tone(u, t):
        fork = np.exp(-(((u * veins - 1.5 * np.abs(t) ** 0.8) % 1 - 0.5) / 0.10) ** 2) * np.clip(1 - np.abs(t), 0, 1)
        rim = np.abs(t) ** 2 * (np.sin(u * 47 + curl[0] * np.sign(t)) + np.sin(u * 83 + curl[1])) * 0.16 * (ruffle * 25)
        return 0.86 * (1 + 0.10 * np.sign(-t) + 0.34 * fork + pale * np.exp(-(t / (0.10 * (1.3 - u))) ** 2) + rim + 0.20 * (u - 0.4) + 0.05 * np.sin(u * 60 + t * 40))
    b.blade(np.stack([0 * s, 0.965 * s], 1), base + frill(0.4), base + frill(2.1), tone, 60, 0)
    return b


def rosette(seed=40):
    """A head of lettuce or a cabbage from above: broad leaves with waved edges, the pale ones within."""
    b = Board(1, seed)
    broad = lambda s: curve(s, [0, 0.2, 0.6, 0.9, 1.01], [0.3, 0.62, 1.05, 0.85, 0.25]) * (1 + 0.035 * np.sin(s * 26))
    for ring in range(4):
        q = 1 - ring * 0.23
        flower(b, (0, 0.5), 0.485 * q, 8 - ring, 0.95, 0.72 + 0.2 * ring, broad, ring * 27, 5, 0, 0.45)
    return b


def ears(seed=61, many=26, grain="wheat", ripe=True):
    """A handful of a corn crop from one foot: thin stalks, a few narrow blades, and on each stalk its ear: two rows of grains that overlap, with their awns; rice hangs its grains on a bent spray."""
    b = Board(1, seed)
    r = b.chance
    for k in range(many // 2):  # the blades among the stalks
        out = 2 * r.random() - 1
        b.photo("blade", (out * 0.12, 0), out * 26 + 8 * (r.random() - 0.5), 0.42 + 0.3 * r.random(), 0.035, 0.55 + 0.35 * r.random(), out * 0.5, 0.3)
    for k in range(many):
        t, out = k / many, (2 * ((k * 0.618) % 1) - 1)
        long = (0.72 + 0.10 * r.random()) * (1 - 0.08 * abs(out))
        s = np.linspace(0, 1, 15)
        a = np.radians(out * (7 + 14 * s ** 2) + 3 * (r.random() - 0.5))
        p = np.concatenate([[[0, 0]], np.cumsum(np.stack([np.sin(a), np.cos(a)], 1)[1:] * long / 14, 0)]) + [out * 0.13, 0]
        f = 0.62 + 0.55 * t
        b.stem(p, 0.0045, 0.0032, f * 0.92, 0.25)
        at, way = p[-1], float(np.degrees(a[-1])) + out * 8
        if grain == "wheat":
            for j in range(9):  # an ear, 9 pairs of grains
                q = np.radians(way + out * 2 * j)
                for side in (-1, 1):
                    g = at + 0.0045 * side * np.array([np.cos(q), -np.sin(q)])
                    b.stem([g, g + 0.105 * np.array([np.sin(q + 0.16 * side), np.cos(q + 0.16 * side)])], 0.0012, 0.0006, f * 0.95, 0)  # its awn
                    b.leaf(g, np.degrees(q) + 17 * side, 0.030, 0.0145, f * (1.05 + 0.2 * r.random()), LANCE, 0, 0, 0.12, 0, 6, 4, 0.35)
                at = at + 0.0165 * np.array([np.sin(q), np.cos(q)])
        else:
            for j in range(7):  # rice: sprays that hang over
                q = np.radians(way + (1 if out > 0 else -1) * (14 + 13 * j))
                for side in (-1, 0, 1):
                    g = at + 0.010 * side * np.array([np.cos(q), -np.sin(q)])
                    b.leaf(g, np.degrees(q) + 24 * side, 0.027, 0.012, f * (1.05 + 0.2 * r.random()), LANCE, 0, 0, 0.12, 0, 6, 4, 0.35)
                at = at + 0.020 * np.array([np.sin(q), np.cos(q)])
    return b


def lavender(seed=62, many=30):
    """The flowering stems of lavender: thin square stalks, each with whorls of small flowers at its top."""
    b = Board(1, seed)
    r = b.chance
    for k in range(many):
        t, out = k / many, (2 * ((k * 0.618) % 1) - 1)
        long = (0.66 + 0.14 * r.random()) * (1 - 0.10 * abs(out))
        s = np.linspace(0, 1, 9)
        a = np.radians(out * (16 + 8 * s) + 4 * (r.random() - 0.5))
        p = np.concatenate([[[0, 0]], np.cumsum(np.stack([np.sin(a), np.cos(a)], 1)[1:] * long / 8, 0)]) + [out * 0.07, 0]
        f = 0.62 + 0.6 * t
        b.stem(p, 0.0040, 0.0030, f * 0.5, 0.2)
        q, at = a[-1], p[-1]
        for j in range(8):
            wide = 0.030 * (1 - 0.055 * j) if j else 0.018
            for side in (-1, -0.35, 0.35, 1):
                b.leaf(at, np.degrees(q) + 44 * side, wide, wide * 0.62, f * (0.85 + 0.4 * r.random()), OVATE, 0, 0, 0.15, 0, 5, 4, 0.4)
            at = at + 0.0205 * np.array([np.sin(q), np.cos(q)])
    return b


def rose(seed=63):
    """A rose from the front: broad petals that lie over one another in a spiral, each with its edge turned over in the light."""
    b = Board(1, seed)
    broad = lambda s: curve(s, [0, 0.15, 0.5, 0.82, 0.95, 1.01], [0.42, 0.72, 1.06, 1.0, 0.72, 0.35])
    for k in range(30):
        q = 1 - k / 30
        far, size = 0.20 * q ** 0.9, 0.055 + 0.255 * q ** 0.8
        way = k * 137.5
        at = np.array([far * 0.55 * np.sin(np.radians(way)), 0.5 + far * 0.55 * np.cos(np.radians(way))])
        b.leaf(at, way + 8, size, size * (1.22 + 0.2 * (1 - q)), 0.62 + 0.34 * (1 - q) + 0.1 * b.chance.random(), broad, 0, 0, 0.05, 0, 20, 14, 0.62)
    b.ball((0, 0.5), 0.014, 0.6, 0.3)
    return b


def feathers(seed=24):
    """The soft divided leaves of a carrot."""
    b = Board(1, seed)
    r = b.chance
    for k, a in enumerate((-34, 32, -19, 17, -5, 5)):
        l = 0.93 * (0.8 + 0.2 * r.random())
        w = np.radians(a + np.linspace(0, a * 0.9, 16))
        p = np.concatenate([[[0, 0]], np.cumsum(np.stack([np.sin(w), np.cos(w)], 1)[1:] * l / 15, 0)])
        b.stem(p, 0.008, 0.003, 0.9)
        for j in range(5, 16):
            q = (j - 5) / 10
            for side in (-1, 1):
                way, m = np.degrees(w[j]) + side * (56 - 20 * q), 0.17 * (1 - 0.72 * q)
                d = np.array([np.sin(np.radians(way)), np.cos(np.radians(way))])
                b.stem([p[j], p[j] + d * m / 2, p[j] + d * m], 0.004, 0.002, 0.9, 0)
                for e in np.linspace(0.2, 1, 6):
                    for z in (-1, 0, 1):
                        b.leaf(p[j] + d * m * e, way + z * 48, 0.036, 0.015, 0.75 + 0.55 * r.random() + 0.04 * k, OVATE, 0, 0, 0.12, 0, steps=4, across=2, shadow=0.25)
    return b


def soy_leaf(b, at, way, l, f):
    d = lambda a: np.array([np.sin(np.radians(a)), np.cos(np.radians(a))])
    for side in (-1, 1):
        b.leaf(at, way + side * 72, l * 0.72, l * 0.5, f * 0.94, OVATE, 0, 5, steps=10, across=6)
    b.stem([at, at + d(way) * l * 0.25], 0.004, 0.004, 1.1, 0)
    b.leaf(at + d(way) * l * 0.22, way, l * 0.8, l * 0.55, f, OVATE, 0, 5, steps=10, across=6)


def berries(seed=26):
    """Fruit in tight knots round a twig, one knot at every joint: coffee."""
    b = Board(1, seed)
    r = b.chance
    b.stem([(0, 0.02), (0.01, 0.5), (0, 0.98)], 0.018, 0.012, 0.5, 0)
    for k in range(4):
        y = 0.14 + 0.24 * k
        for j in range(19):
            a, far = j * 2.4 + r.random(), 0.115 * np.sqrt(1 - j / 19)
            b.ball((far * np.cos(a) * 1.15, y + far * np.sin(a) * 0.72), 0.041 * (0.85 + 0.3 * r.random()), 0.45 + 0.85 * j / 19)
    return b


def tomatoes(seed=41):
    """Trusses of round fruit on their green stalk's line."""
    b = Board(1, seed)
    for k, (x, y) in enumerate(((0.02, 0.18), (-0.12, 0.32), (0.13, 0.36), (-0.03, 0.44), (-0.17, 0.58), (0.10, 0.62), (-0.04, 0.72), (0.06, 0.86))):
        b.ball((x, y), 0.105 * (0.85 + 0.25 * b.chance.random()), 0.85 + 0.35 * (k % 2))
    return b


PICTURES = {
    "bush": lambda: shoots(1, 9, 3, 0.165, 0.085),
    "bush_fine": lambda: shoots(2, 15, 7, 0.075, 0.043, ROUND, 58, 60, 0),
    "bush_long": lambda: shoots(3, 10, 3, 0.24, 0.052, LANCE, 40, 26, 0),
    "fern": fern, "tree_fern": tree_fern,
    "bamboo": lambda: twigs(4, 5, 50, 9, 0.30, 0.054, 56, LANCE, 36, 0.84, 0.16),
    "turf": lambda: fan(6, 85, 0.020, 26, 45, 0.94, foot=0.30),
    "clump": lambda: cushion(41, 360, 0.12, 0.066, low=0.22, high=1.7, reach=0.46), "spray": lambda: twigs(42, 9, 42, 10, 0.145, 0.085, 48, OVATE, high=0.9, f0=0.5, f1=1.35), "vine": lambda: twigs(43, 7, 42, 7, 0.21, 0.17, 48, OVATE, high=0.88, f0=0.5, f1=1.35, teeth=0.01),
    "tuft": tuft,
    "arching": lambda: fan(7, 110, 0.013, 38, 105, 1.15, foot=0.07),
    "strap": strap, "banana": banana, "posy": posy, "pompom": pompom,
    "clovers": clovers, "ivy": ivy_mat, "ivy_trail": ivy_trail, "plume": plume, "panicle": panicle, "wheat": ears, "rice": lambda: ears(64, 24, "rice"), "lavender": lavender, "rose": rose, "spines": spines, "lily_pad": lily_pad,
    "lettuce": lambda: salad(22, 0.022, 5, 0.6), "cabbage": lambda: salad(23, 0.006, 4, 0.75), "feathers": feathers,
    "tomato": lambda: twigs(25, 3, 38, 8, 0.25, 0.11, 62, OVATE, 14, 0.82, 0.18, 4, teeth=0.22, pairs=True),
    "soy": lambda: cushion(27, 110, 0.120, 0, draw=soy_leaf, low=0.35, high=1.5, knots=17),
    "coffee": lambda: twigs(28, 5, 36, 7, 0.17, 0.062, 60, OVATE, 14, 0.84, 0.16, 5, 0.42, 1.45, pairs=True),
    "berries": berries, "tomatoes": tomatoes, "daisies": daisies, "daisies_heart": lambda: daisies(True), "reed": reed, "cactus_pad": cactus_pad, "pad_spines": pad_spines, "pods": pods,
    "petal": petal, "corn": lambda: stand(35, 3, 10, 0.42, 0.058, 36, 96, True, True), "corn_one": lambda: stand(39, 1, 12, 0.56, 0.062, 34, 100, True, True), "rosette": rosette, "cane": lambda: stand(36, 6, 8, 0.50, 0.030, 14, 118),
}
PIECES = {"fern": 3, "tree_fern": 3, "strap": 3, "banana": 3}
for name, draw in PICTURES.items():
    if not ONLY or name in ONLY:
        draw().save(name, PIECES.get(name, 1))
