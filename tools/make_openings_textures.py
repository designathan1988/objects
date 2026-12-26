"""Pictures for the doors and windows of other lands, drawn here from nothing: tile painted with stems, flowers and leaves, its borders, and the small panes of old glass.
Usage: python3 tools/make_openings_textures.py      writes stone_worn, carved_foliage, rock_limed, cable, arabesque, arabesque_band, glass_flowers, glass_scroll, glass_beads and the pictures card_glass_*.png into objects/textures
Every one closes on itself on all four sides. They carry their own colours: a material that uses one is #ffffff."""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "families")]
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "objects", "textures")
srgb = lambda a: np.where(a <= 0.0031308, a * 12.92, 1.055 * np.maximum(a, 0) ** (1 / 2.4) - 0.055)
lin = lambda a: np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
S = 2048


def save(name, im, height, strength, rough, ao, size=1024):
    """`im`: colours as they should be seen; the maps hold half of that light, for a colour of the palette doubles it."""
    c = lin(np.asarray(im.convert("RGB").resize((size, size), Image.LANCZOS), float) / 255) * 0.5
    h = np.asarray(height.convert("L").filter(ImageFilter.GaussianBlur(3)).resize((size, size), Image.LANCZOS), float) / 255
    dx, dy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * strength, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * strength
    v = np.dstack([-dx, dy, np.ones_like(h)])
    for tag, a in (("colour", srgb(c)), ("normal", v / np.linalg.norm(v, axis=2, keepdims=True) * 0.5 + 0.5), ("orm", np.dstack([1 - ao * (1 - h), np.full_like(h, 0.5) * 0 + rough + 0.12 * (1 - h), np.ones_like(h)]))):
        Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255 + 0.5)).save(os.path.join(OUT, f"{name}_{tag}.jpg"), quality=90, optimize=True)


def blur(a, r):
    """A field of numbers made soft over r points; it closes on itself."""
    f = [np.exp(-2 * (np.pi * r * np.fft.fftfreq(k)) ** 2) for k in a.shape]
    return np.float32(np.fft.ifft2(np.fft.fft2(a) * f[0][:, None] * f[1][None, :]).real)


class Sheet:
    """A drawing that goes on over its edges: everything is drawn nine times."""
    def __init__(self, ground):
        self.ground = ground
        self.im, self.h = Image.new("RGB", (S, S), ground), Image.new("L", (S, S), 150)
        self.a, self.b = ImageDraw.Draw(self.im), ImageDraw.Draw(self.h)

    def each(self):
        return [(i * S, j * S) for i in (-1, 0, 1) for j in (-1, 0, 1)]

    def poly(self, p, fill, up=235, edge=None, w=0):
        xs, ys = [q[0] for q in p], [q[1] for q in p]
        for ox, oy in self.each():
            if max(xs) + ox < -20 or min(xs) + ox > S + 20 or max(ys) + oy < -20 or min(ys) + oy > S + 20:
                continue
            q = [(x + ox, y + oy) for x, y in p]
            if edge:
                self.a.line(q + q[:2], fill=edge, width=w * 2, joint="curve")
                self.b.line(q + q[:2], fill=60, width=w * 2, joint="curve")
            self.a.polygon(q, fill=fill)
            self.b.polygon(q, fill=up)

    def line(self, p, fill, w, up=235, edge=None, ew=0):
        for ox, oy in self.each():
            q = [(x + ox, y + oy) for x, y in p]
            for f, width, u in ([(edge, w + 2 * ew, 60)] if edge else []) + [(fill, w, up)]:
                self.a.line(q, fill=f, width=int(width), joint="curve")
                self.b.line(q, fill=u, width=int(width), joint="curve")
                r = width / 2
                for x, y in (q[0], q[-1]):
                    self.a.ellipse((x - r, y - r, x + r, y + r), fill=f)
                    self.b.ellipse((x - r, y - r, x + r, y + r), fill=u)

    def disc(self, x, y, r, fill, up=235, edge=None, w=0):
        self.poly([(x + r * math.cos(t * math.pi / 16), y + r * math.sin(t * math.pi / 16)) for t in range(32)], fill, up, edge, w)

    def flower(self, x, y, r, n, petal, heart, edge, turn=0.0, second=None):
        pts = []
        for k in range(n * 12):
            t = 2 * math.pi * k / (n * 12)
            q = 0.62 + 0.38 * abs(math.cos(n * t / 2)) ** 0.7
            pts.append((x + r * q * math.cos(t + turn), y + r * q * math.sin(t + turn)))
        self.poly(pts, petal, 235, edge, 5)
        for k in range(n):
            t = 2 * math.pi * (k + 0.5) / n + turn
            self.line([(x + r * 0.3 * math.cos(t), y + r * 0.3 * math.sin(t)), (x + r * 0.6 * math.cos(t), y + r * 0.6 * math.sin(t))], second or edge, 4, 120)
        self.disc(x, y, r * 0.3, heart, 250, edge, 3)

    def leaf(self, x, y, length, wide, turn, fill, edge, curl=0.25):
        c, s, left, right = math.cos(turn), math.sin(turn), [], []
        for k in range(13):
            t = k / 12
            mid, half = curl * length * math.sin(t * math.pi * 0.9) * t, wide * math.sin(math.pi * t ** 0.75) ** 0.8 / 2 if 0 < t < 1 else 0
            for out, d in ((left, half), (right, -half)):
                u, v = t * length, mid + d
                out.append((x + u * c - v * s, y + u * s + v * c))
        self.poly(left + right[::-1], fill, 235, edge, 4)


def spiral(x, y, r, way, start, turns=1.45, n=60):
    return [(x + r * (1 - 0.86 * (k / n) ** 0.9) * math.cos(start + way * 2 * math.pi * turns * k / n), y + r * (1 - 0.86 * (k / n) ** 0.9) * math.sin(start + way * 2 * math.pi * turns * k / n)) for k in range(n + 1)]


def stems(sh, rows, cols, r, stem, edge, w, petals, hearts, leaves, big, rng, spin=0.0):
    """Stems that leave one another and wind up round a flower, right and left by turns."""
    for j in range(rows):
        for i in range(cols):
            x, y = (i + (0.5 if j % 2 else 0.0) + 0.25) * S / cols, (j + 0.5) * S / rows
            way, a = (1 if (i + j) % 2 else -1), spin + (i * 1.7 + j * 2.3) % 6.28
            arm = spiral(x, y, r, way, a)
            reach = [(x + r * 1.0 * math.cos(a) + d * math.cos(a - way * 1.1), y + r * math.sin(a) + d * math.sin(a - way * 1.1)) for d in np.linspace(r * 1.05, 0, 14)]
            sh.line(reach + arm, stem, w, 220, edge, 4)
            for k in (5, 12, 19, 27, 36):
                (px, py), (qx, qy) = arm[k], arm[k + 1]
                t = math.atan2(qy - py, qx - px)
                sh.leaf(px, py, r * (0.42 - k * 0.004), r * 0.17, t - way * (0.9 + 0.3 * rng.random()), leaves[(i + j + k) % len(leaves)], edge, -0.25 * way)
                if k in (12, 27):
                    sh.leaf(px, py, r * 0.3, r * 0.13, t + way * 1.0, leaves[(i + j + k + 1) % len(leaves)], edge, 0.25 * way)
            for k in (8, 23, 33):
                px, py = arm[k]
                t = math.atan2(arm[k + 1][1] - py, arm[k + 1][0] - px) - way * math.pi / 2
                sh.flower(px + r * 0.2 * math.cos(t), py + r * 0.2 * math.sin(t), r * 0.105, 5, petals[(i + k) % len(petals)], hearts[k % len(hearts)], edge, rng.random() * 6)
            sh.flower(x, y, r * big, 8 if (i + j) % 3 else 6, petals[(i * 2 + j) % len(petals)], hearts[(i + j) % len(hearts)], edge, rng.random() * 6)
            sh.flower(*reach[0], r * 0.19, 6, petals[(i + j + 1) % len(petals)], hearts[(i + j + 1) % len(hearts)], edge, rng.random() * 6)


def sown(sh, tries, need, make, rng):
    """Small flowers and leaves wherever the ground is still bare: `need` is how far around it has to be."""
    ground = np.asarray(sh.im)[1, 1] * 0 + np.array(Image.new("RGB", (1, 1), sh.ground).getpixel((0, 0)))
    for _ in range(tries):
        x, y = rng.integers(0, S, 2)
        t = np.linspace(0, 2 * math.pi, 17)[:-1]
        ring = np.array([[int(y + r * math.sin(a)) % S, int(x + r * math.cos(a)) % S] for r in (0, need * 0.5, need) for a in t])
        if all((np.array(sh.im.getpixel((int(b), int(a)))) == ground).all() for a, b in ring):
            make(x, y)


INK, MILK, OCHRE, SKY, LEAFY, ROSE = "#10214f", ["#e6e4d6", "#dcdcd0", "#ecebe0"], ["#e3b04a", "#d99f38", "#eec468"], ["#4fb3b8", "#3f9fa8", "#74c6c4"], ["#5fa07a", "#4c8f86", "#86b58a"], ["#b5563a", "#a4472f"]


class Web:
    """Painted tile as at Isfahan: two webs of thin stems that wind over one another, small flowers of many kinds, small leaves. Lengths are metres; `scale`:
    points to a metre as drawn, four times finer than what is kept. Everything that crosses an edge comes in again at the other one, unless `open_`."""
    def __init__(self, wide, high, scale, ground, seed, open_=False):
        self.k, self.w, self.h_, self.open_ = scale, round(wide * scale), round(high * scale), open_
        self.im, self.rng, self.full = Image.new("RGB", (self.w, self.h_), ground), np.random.default_rng(seed), np.zeros((round(high * 200) + 1, round(wide * 200) + 1), bool)
        self.d, self.size = ImageDraw.Draw(self.im), (wide, high)

    def one(self, c):
        return c[self.rng.integers(len(c))] if isinstance(c, list) else c

    def spots(self, xs, ys):
        if self.open_:
            return [(0, 0)]
        return [(i * self.w, j * self.h_) for i in (-1, 0, 1) for j in (-1, 0, 1) if max(xs) + i * self.w > -9 and min(xs) + i * self.w < self.w + 9 and max(ys) + j * self.h_ > -9 and min(ys) + j * self.h_ < self.h_ + 9]

    def poly(self, p, fill, edge=INK, w=0.0011):
        q = [(x * self.k, y * self.k) for x, y in p]
        for ox, oy in self.spots([a for a, _ in q], [b for _, b in q]):
            r = [(a + ox, b + oy) for a, b in q]
            if edge:
                self.d.line(r + r[:2], fill=edge, width=max(1, round(w * 2 * self.k)), joint="curve")
            self.d.polygon(r, fill=self.one(fill))

    def line(self, p, fill, w, edge=INK):
        q = [(x * self.k, y * self.k) for x, y in p]
        for ox, oy in self.spots([a for a, _ in q], [b for _, b in q]):
            r = [(a + ox, b + oy) for a, b in q]
            for f, width in ((edge, w + 0.0016), (fill, w)):
                if f:
                    self.d.line(r, fill=f, width=max(1, round(width * self.k)), joint="curve")

    def disc(self, x, y, r, fill, edge=INK):
        self.poly([(x + r * math.cos(v), y + r * math.sin(v)) for v in np.linspace(0, 2 * math.pi, 19)[:-1]], fill, edge)

    def mark(self, x, y, r):
        for a in range(int((x - r) * 200), int((x + r) * 200) + 1):
            for b in range(int((y - r) * 200), int((y + r) * 200) + 1):
                if self.open_ and not (0 <= b < self.full.shape[0] and 0 <= a < self.full.shape[1]):
                    continue
                self.full[b % (self.full.shape[0] - 1), a % (self.full.shape[1] - 1)] = True

    def bare(self, x, y, r):
        b, a = [int(v * 200) for v in (y, x)]
        n = int(r * 200)
        rows, cols = np.arange(b - n, b + n + 1) % (self.full.shape[0] - 1), np.arange(a - n, a + n + 1) % (self.full.shape[1] - 1)
        return not self.full[np.ix_(rows, cols)].any()

    # ---- what grows on it
    def leaf(self, x, y, l, w, turn, fill, curl=0.3):
        c, s, a, b = math.cos(turn), math.sin(turn), [], []
        for k in range(9):
            u = k / 8
            m, h = curl * l * u * u, w / 2 * math.sin(math.pi * u ** 0.7) ** 0.8 if 0 < k < 8 else 0
            for out, v in ((a, m + h), (b, m - h)):
                out.append((x + u * l * c - v * s, y + u * l * s + v * c))
        self.poly(a + b[::-1], fill)
        self.mark(x + l / 2 * c, y + l / 2 * s, w * 0.4)

    def round_(self, x, y, r, n, petal, heart, turn=0.0):
        for k in range(n):
            v = turn + 2 * math.pi * k / n
            px, py, q = x + r * 0.58 * math.cos(v), y + r * 0.58 * math.sin(v), r * min(0.46, 1.9 * math.sin(math.pi / n) * 0.62)
            self.poly([(px + (q * 1.05 * math.cos(e) * math.cos(v) - q * math.sin(e) * math.sin(v)), py + (q * 1.05 * math.cos(e) * math.sin(v) + q * math.sin(e) * math.cos(v))) for e in np.linspace(0, 2 * math.pi, 11)[:-1]], petal)
        self.disc(x, y, r * 0.30, heart)
        self.mark(x, y, r)

    def lotus(self, x, y, r, turn, coats):
        """A lotus seen from the side: coats of petals one within the other, a point at the top."""
        c, s = math.cos(turn), math.sin(turn)
        for k, (f, colour) in enumerate(coats):
            q, pts, n = r * f, [], 7 - 2 * k
            for e in range(n * 6 + 1):
                v = math.pi * (0.10 + 1.80 * e / (n * 6)) + math.pi / 2 + math.pi * 0.5
                bump = 0.84 + 0.16 * abs(math.sin(math.pi * e / 6)) ** 0.6
                g = 1 + 0.45 * math.exp(-((e / (n * 6) - 0.5) / 0.09) ** 2)
                a, b = q * bump * g * -math.cos(v - math.pi / 2 - math.pi * 0.5), q * bump * math.sin(v - math.pi / 2 - math.pi * 0.5) * 0.86
                pts.append((x + (a + r * 0.15) * c - b * s, y + (a + r * 0.15) * s + b * c))
            self.poly(pts, colour)
        self.leaf(x - r * 0.75 * c, y - r * 0.75 * s, r * 0.9, r * 0.5, turn + 2.3, LEAFY, -0.3)
        self.leaf(x - r * 0.75 * c, y - r * 0.75 * s, r * 0.9, r * 0.5, turn - 2.3, LEAFY, 0.3)
        self.mark(x, y, r)

    def web(self, cols, rows, r, stem, w, flowers, big, leaves, off=(0.0, 0.0), turns=1.55, loose=0.0):
        """Stems that wind in on themselves, right and left by turns, each fed by its neighbour; small things all along them, a large flower in the eye."""
        wide, high = self.size
        jobs = []
        for j in range(rows):
            for i in range(cols):
                x, y, way = (i + 0.25 + (0.5 if j % 2 else 0) + off[0]) * wide / cols, (j + 0.5 + off[1]) * high / rows, 1 if (i + j) % 2 else -1
                x, y = x + loose * (self.rng.random() - 0.5) * wide / cols, y + loose * (self.rng.random() - 0.5) * high / rows
                a0 = self.rng.random() * 6.28
                arm = [(x + r * (1 - 0.80 * (k / 60) ** 0.9) * math.cos(a0 + way * 6.283 * turns * k / 60), y + r * (1 - 0.80 * (k / 60) ** 0.9) * math.sin(a0 + way * 6.283 * turns * k / 60)) for k in range(61)]
                reach = [(arm[0][0] + q * math.cos(a0 - way * 1.2) , arm[0][1] + q * math.sin(a0 - way * 1.2)) for q in np.linspace(r * 0.9, 0, 9)[:-1]]
                self.line(reach + arm, stem, w)
                jobs.append((x, y, way, arm, reach))
        for x, y, way, arm, reach in jobs:
            for k in range(2, 54, 4):
                t_ = math.atan2(arm[k + 1][1] - arm[k][1], arm[k + 1][0] - arm[k][0])
                s = way if (k // 4) % 2 else -way
                l = r * (0.25 - 0.0018 * k)
                self.leaf(*arm[k], l, l * 0.45, t_ - s * (0.7 + 0.5 * self.rng.random()), self.one(leaves), -0.35 * s)
            for k in range(4, 50, 9):
                t_ = math.atan2(arm[k + 1][1] - arm[k][1], arm[k + 1][0] - arm[k][0]) - way * math.pi / 2 * (1 if k % 2 else -1)
                q = r * (0.092 + 0.045 * self.rng.random())
                self.flower(arm[k][0] + q * 0.7 * math.cos(t_), arm[k][1] + q * 0.7 * math.sin(t_), q, flowers, t_)
            self.flower(*reach[0], r * 0.17, big, self.rng.random() * 6.28)
            self.flower(x, y, r * 0.24, big, self.rng.random() * 6.28)

    def flower(self, x, y, r, kinds, turn):
        kind, petal, heart = kinds[self.rng.integers(len(kinds))]
        if kind == "lotus":
            self.lotus(x, y, r, turn, [(1.0, petal), (0.72, heart), (0.42, MILK)])
        elif kind == "bud":
            self.leaf(x - r * 0.8 * math.cos(turn), y - r * 0.8 * math.sin(turn), r * 1.9, r * 1.1, turn, petal, 0.0)
            self.leaf(x - r * 0.8 * math.cos(turn), y - r * 0.8 * math.sin(turn), r * 1.1, r * 0.6, turn, heart, 0.0)
        else:
            self.round_(x, y, r, int(kind), petal, heart, turn)

    def sow(self, tries, need, r, kinds):
        wide, high = self.size
        for _ in range(tries):
            x, y = self.rng.random() * wide, self.rng.random() * high
            if self.bare(x, y, need):
                self.flower(x, y, r * (0.8 + 0.4 * self.rng.random()), kinds, self.rng.random() * 6.28)

    def tiles(self, side, by=0.05, joint=0.0011):
        """It is painted on squares of tile: every one has its own fire, and the joints are seen from near."""
        a = np.asarray(self.im, np.float32)
        nx, ny = max(1, round(self.size[0] / side)), max(1, round(self.size[1] / side))
        f = 1 + by * (self.rng.random((ny, nx, 1)) * 2 - 1) + by * 0.5 * (self.rng.random((ny, nx, 3)) * 2 - 1)
        rows, cols = np.minimum(np.arange(self.h_) * ny // self.h_, ny - 1), np.minimum(np.arange(self.w) * nx // self.w, nx - 1)
        a = a * f[rows][:, cols]
        for n, many, axis in ((nx, self.w, 1), (ny, self.h_, 0)):
            q = np.abs((np.arange(many) + 0.5) / many * n % 1 - 0.5)
            dark = 1 - 0.38 * (q > 0.5 - joint / 2 / (self.size[1 - axis] / n))
            a *= dark[None, :, None] if axis else dark[:, None, None]
        self.im = Image.fromarray(np.uint8(np.clip(a, 0, 255)))
        self.d = ImageDraw.Draw(self.im)
        return self


SMALL = [("5", MILK, ROSE), ("5", MILK, OCHRE), ("6", MILK, SKY), ("5", OCHRE, ROSE), ("bud", MILK, ROSE), ("bud", OCHRE, MILK), ("5", SKY, MILK)]
LARGE = [("lotus", OCHRE, SKY), ("lotus", MILK, OCHRE), ("lotus", SKY, OCHRE), ("8", MILK, OCHRE), ("8", OCHRE, ROSE), ("lotus", MILK, ROSE)]


def tilework(name, im, rough=0.2, size=(2048, 1024)):
    """A picture of tile as three maps; its relief is only the ridge of glaze along each colour."""
    grey = np.asarray(im.convert("L").resize((size[1], size[1]), Image.LANCZOS), np.float32) / 255
    c = lin(np.asarray(im.resize((size[0], size[0]), Image.LANCZOS), float) / 255) * 0.5
    wav = blur(np.random.default_rng(2).random(grey.shape) - 0.5, 22)
    h = blur(grey, 1.0) * 1.2 + wav / wav.std() * 1.1
    v = np.dstack([-(np.roll(h, -1, 1) - np.roll(h, 1, 1)), np.roll(h, -1, 0) - np.roll(h, 1, 0), np.ones_like(h)])
    for tag, a in (("colour", srgb(c)), ("normal", v / np.linalg.norm(v, axis=2, keepdims=True) * 0.5 + 0.5), ("orm", np.dstack([np.ones_like(h), np.full_like(h, 0.5), np.ones_like(h)]))):
        Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255 + 0.5)).save(os.path.join(OUT, f"{name}_{tag}.jpg"), quality=87, optimize=True)


def field(wide, high, seed, ground="#2759bb", cols=5, rows=5, r=0.098, scale=3600, open_=False, dense=1.0, loose=0.0, small=None, big=None, leaves=None):
    g, few, big = Web(wide, high, scale, ground, seed, open_), small or SMALL, big or LARGE
    g.web(cols, rows, r * 1.02, "#d8a844", 0.0026, few, big, leaves or [LEAFY, SKY, LEAFY], (0.31, 0.2), 1.3, loose)
    g.web(cols, rows, r, "#dfe0d2", 0.0036, few, big, leaves or [SKY, LEAFY, SKY, OCHRE], loose=loose)
    g.sow(round(2600 * wide * high * dense), 0.013, 0.0065, few)
    return g


def arabesque():
    """The tile of the frame: blue, a dense web. And that of the cells: darker, more white and ochre in it."""
    tilework("arabesque", field(2.0, 2.0, 3, "#2759bb", 11, 11, 0.088, 2800, loose=0.5).tiles(0.2).im)
    tilework("arabesque_pale", field(0.8, 0.8, 8, "#34529a", 5, 6, 0.074, 4400, dense=2.4, loose=0.4, **WARM).tiles(0.16, 0.09).im, size=(1024, 1024))
    cool = dict(small=[("5", MILK, ROSE), ("6", MILK, SKY), ("5", SKY, MILK), ("5", ["#2f55a8"], MILK), ("bud", MILK, ROSE)], big=[("lotus", MILK, SKY), ("lotus", ["#2f55a8"], MILK), ("8", MILK, ROSE)], leaves=[["#2f55a8"], SKY, LEAFY, MILK])
    tilework("arabesque_rust", field(0.8, 0.8, 12, "#b57a38", 5, 6, 0.074, 4400, dense=2.0, loose=0.4, **cool).tiles(0.16, 0.09).im, size=(1024, 1024))
    honeycomb()
    cell()


RUST = ["#c27a38", "#ad6830", "#d08c42"]
WARM = dict(small=[("5", MILK, ROSE), ("5", MILK, OCHRE), ("6", MILK, OCHRE), ("5", OCHRE, ROSE), ("5", OCHRE, MILK), ("bud", RUST, OCHRE), ("5", RUST, MILK), ("5", SKY, MILK)], big=[("lotus", OCHRE, RUST), ("lotus", RUST, OCHRE), ("8", MILK, OCHRE), ("8", OCHRE, ROSE), ("lotus", SKY, OCHRE)], leaves=[RUST, OCHRE, LEAFY, RUST, SKY])


def cell():
    """What one hollow cell of the half vault is painted with: a pointed arch, a line of straw and one of turquoise within its edge, a lobed medallion with a
    flower in its middle, leaves and small flowers round it, the left half as the right one. The cell's net is laid on it from edge to edge (`points`)."""
    n, k = 0.5, 4000
    g, gold, deep = field(n, n, 71, "#34529a", 4, 4, 0.062, k, True, 2.6, 0.3, **WARM), field(n, n, 72, "#b9792f", 5, 5, 0.05, k, True), field(n, n, 73, "#23407f", 6, 6, 0.042, k, True)
    c, low = n / 2, n * 0.56
    drop = lambda f: [(c + 0.098 * f * math.sin(v) * (1 - 0.10 * abs(math.cos(4 * v))), low - 0.125 * f * math.cos(v) * (1 + 0.22 * max(0, math.cos(v)) ** 8) * (1 - 0.06 * abs(math.sin(4 * v)))) for v in np.linspace(0, 2 * math.pi, 121)[:-1]]
    paste(g, gold, drop(1.0), w=0.0045)
    paste(g, deep, drop(0.66), w=0.0035)
    g.round_(c, low, 0.036, 10, OCHRE, ROSE)
    g.round_(c, low, 0.022, 8, MILK, OCHRE)
    for s in (-1, 1):
        for q in (0.35, 0.95, 1.5):
            g.leaf(c + s * 0.005, low - 0.036, 0.046, 0.016, -math.pi / 2 + s * q, SKY, 0.3 * s)
        g.leaf(c, low - 0.150, 0.042, 0.018, -math.pi / 2 + s * 0.7, MILK, 0.4 * s)
        g.leaf(c, low + 0.134, 0.042, 0.018, math.pi / 2 + s * 0.9, MILK, -0.4 * s)
    g.im = mirrored(g.im)
    arc = [((1 - (-0.945 + 1.945 * math.cos(math.radians(60.9 * u)))) ** 1.4, math.sin(math.radians(60.9 * u)) / math.sin(math.radians(60.9))) for u in (0, 0.3, 0.55, 0.78, 1)]
    line = [(a / 2 * n, n * (1 - b)) for a, b in arc] + [(n - a / 2 * n, n * (1 - b)) for a, b in arc[-2::-1]]
    y, x = (np.mgrid[0:g.h_, 0:g.w] + 0.5) / k
    far = np.full(x.shape, 9.0)
    for (x0, y0), (x1, y1) in zip(line, line[1:] + line[:1]):
        u = np.clip(((x - x0) * (x1 - x0) + (y - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2), 0, 1)
        far = np.minimum(far, np.hypot(x - x0 - u * (x1 - x0), y - y0 - u * (y1 - y0)))
    a = np.asarray(g.im, np.float32)
    for middle, half, colour in ((0.036, 0.0035, (228, 218, 180)), (0.026, 0.0045, (72, 160, 160)), (0.010, 0.012, (214, 199, 142)), (0.0225, 0.0012, (16, 33, 79)), (0.0315, 0.0012, (16, 33, 79))):
        m = np.clip((half - np.abs(far - middle)) * k + 0.5, 0, 1)[..., None]
        a = a * (1 - m) + np.array(colour, np.float32) * m
    tilework("arabesque_cell", Image.fromarray(np.uint8(np.clip(a, 0, 255))), size=(1024, 512))


def honeycomb():
    """The half vault as it is seen from afar: tiers of pointed niches, broad and narrow by turns, dark under the arch and lit at the foot, kites of ochre between
    them, over all of it a net of light ribs with a turquoise line. Four cells wide, four tiers high."""
    n, k = 1.7, 1300
    blue, rust = field(n, n, 9, "#34529a", 11, 12, 0.074, k, dense=1.8, loose=0.4, **WARM), field(n, n, 10, "#b57a38", 11, 12, 0.074, k, dense=1.6, loose=0.4)
    y, x = (np.mgrid[0:blue.h_, 0:blue.w] + 0.5) / blue.w * 4
    tier = np.floor(y)
    even = tier % 2 == 0
    x = (x + np.where(even, 0, 0.5)) % 4
    cell = np.floor(x)
    left, right = cell + np.where(even, np.where(cell % 2 == 0, -0.15, 0.15), 0), cell + 1 + np.where(even, np.where(cell % 2 == 0, 0.15, -0.15), 0)
    for q in (-1, 1):  # what a foot moved past belongs to the neighbour
        out = np.where(even, (x - right) * q > 0 if q > 0 else (left - x) > 0, False)
        cell = np.where(out, cell + q, cell)
        left, right = np.where(out, cell + np.where(cell % 2 == 0, -0.15, 0.15), left), np.where(out, cell + 1 + np.where(cell % 2 == 0, 0.15, -0.15), right)
    wide = (right - left) / 2
    u, v = x - (left + right) / 2, y - tier  # v: down from the crown
    v = 1 - v
    edge = wide * np.clip(1 - v ** 2.2, 0, 1) ** 0.7
    inside = np.abs(u) < edge
    a = np.where(inside[..., None], np.asarray(blue.im, np.float32) * (0.62 + 0.5 * (1 - v) ** 1.1)[..., None], np.asarray(rust.im, np.float32) * 0.92)
    d = np.abs(np.abs(u) - edge) * np.where(v > 0.75, 0.55 + 1.4 * (1 - v), 1.0)
    line = np.minimum(d, np.minimum(v, 1 - v) * 1.6 + 0.02)
    m, blue_ = np.clip(3.0 - line / 0.026, 0, 1)[..., None], np.clip(1.6 - np.abs(np.abs(u) - edge + 0.045) / 0.012, 0, 1)[..., None]
    a = a * (1 - m) + np.array([214, 199, 142], np.float32) * m
    a = a * (1 - blue_) + np.array([72, 158, 160], np.float32) * blue_
    blue.im = Image.fromarray(np.uint8(np.clip(a, 0, 255)))
    tilework("honeycomb", blue.im, size=(1024, 1024))


def scallop(cx, cy, rx, ry, n, deep=0.10, turn=0.0):
    return [(cx + rx * (1 - deep + deep * abs(math.cos(n * v / 2)) ** 0.55) * math.cos(v + turn), cy + ry * (1 - deep + deep * abs(math.cos(n * v / 2)) ** 0.55) * math.sin(v + turn)) for v in np.linspace(0, 2 * math.pi, 40 * n + 1)[:-1]]


def paste(g, other, outline, edge=MILK, w=0.004, second=OCHRE):
    """Another painting within an outline, edged by two fine lines."""
    m = Image.new("L", g.im.size, 0)
    ImageDraw.Draw(m).polygon([(x * g.k, y * g.k) for x, y in outline], fill=255)
    g.im.paste(other.im, (0, 0), m)
    g.d = ImageDraw.Draw(g.im)
    for c, f in ((INK, 2.6), (edge[0] if isinstance(edge, list) else edge, 1.0), (INK, 0.22)):
        q = [(x * g.k, y * g.k) for x, y in outline]
        g.d.line(q + q[:2], fill=c, width=max(1, round(w * f * g.k)), joint="curve")


def mirrored(im):
    """The right half is the left one turned round, as every painted panel is."""
    w = im.width // 2
    half = im.crop((0, 0, w, im.height))
    out = im.copy()
    out.paste(half.transpose(Image.FLIP_LEFT_RIGHT), (im.width - w, 0))
    return out


def keep_card(im, name, size, colours=200, mask=None):
    im = im.resize(size, Image.LANCZOS)
    if mask is None:
        im.quantize(colours, Image.MEDIANCUT, dither=Image.NONE).convert("RGB").quantize(colours).save(os.path.join(OUT, f"card_{name}.png"), optimize=True)
    else:
        im = im.convert("RGBA")
        im.putalpha(mask.resize(size, Image.LANCZOS))
        im.save(os.path.join(OUT, f"card_{name}.png"), optimize=True)


def border(g, x0, y0, x1, y1, wide, ground, flowers, leaves, stem):
    """A running border within a rectangle: a wave of stem with a flower in every bend, between two fine lines."""
    k = g.k
    for a, b, c, d in ((x0, y0, x1, y0 + wide), (x0, y1 - wide, x1, y1), (x0, y0, x0 + wide, y1), (x1 - wide, y0, x1, y1)):
        g.d.rectangle((a * k, b * k, c * k, d * k), fill=ground)
    for a, b, c, d in ((x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)):
        l = math.hypot(c - a, d - b)
        ux, uy = (c - a) / l, (d - b) / l
        nx, ny = -uy, ux  # inwards
        n = 2 * round((l - 2 * wide) / wide / 1.5)
        at = lambda s, o: (a + ux * (wide + (l - 2 * wide) * s) + nx * wide * (0.5 + o), b + uy * (wide + (l - 2 * wide) * s) + ny * wide * (0.5 + o))
        g.line([at(s, 0.27 * math.sin(math.pi * n * s)) for s in np.linspace(0, 1, n * 8 + 1)], stem, wide * 0.035)
        t_ = math.atan2(uy, ux)
        for j in range(n):
            s, o = (j + 0.5) / n, (1 if j % 2 == 0 else -1)
            g.flower(*at(s, -0.10 * o), wide * 0.21, flowers, t_ + math.pi / 2 * o)
            for e in (-0.32, 0.32):
                g.leaf(*at(s + e / n, 0.27 * o * math.cos(math.pi * e)), wide * 0.26, wide * 0.11, t_ + (0.8 if e > 0 else 2.3) * o, leaves, 0.3 * o)
        g.round_(a + (nx + ux) * wide / 2, b + (ny + uy) * wide / 2, wide * 0.33, 8, MILK, OCHRE)
    for f, c, w in ((0, MILK, 0.05), (1, MILK, 0.05), (0.055, INK, 0.02), (0.945, INK, 0.02), (1.06, OCHRE, 0.045)):
        e = wide * f
        g.d.rectangle(((x0 + e) * k, (y0 + e) * k, (x1 - e) * k, (y1 - e) * k), outline=c if isinstance(c, str) else c[0], width=max(1, round(wide * w * k)))


def panels():
    panel("tile_panel", 0.7, 1.4, 1.0, (1024, 2048))
    panel("tile_panel_low", 1.0, 1.32, 1.12, (1280, 1690))
    square()


def panel(name, w, h, big, size):
    """A whole panel: two borders, a field that ends in a cusped arch, a pointed medallion in its middle with a finial above and below, corners."""
    k, mid = 2200, h * 0.57
    g = field(w, h, 21, "#2a5fc4", round(w / 0.14), round(h / 0.155), 0.066, k, True)
    g.im = mirrored(g.im)
    g.d = ImageDraw.Draw(g.im)
    top = field(w, h, 22, "#4a9f95", round(w / 0.117), round(h / 0.127), 0.056, k, True)
    top.im = mirrored(top.im)
    a, b = 0.105, w - 0.105  # the field between the borders
    m, half = w / 2, (b - a) / 2
    arch = [(a, 0.60), (a, 0.40)] + [(m - half * (1 - s) + (0.016 * abs(math.sin(5 * math.pi * s)) * (1 - s)), 0.40 - 0.25 * math.sin(math.pi / 2 * s ** 0.8) - 0.012 * abs(math.sin(5 * math.pi * s))) for s in np.linspace(0, 1, 60)]
    arch += [(2 * m - x, y) for x, y in arch[::-1]]
    paste(g, top, [(a, 0.105), (b, 0.105)] + arch[::-1], w=0.0036)
    inner = field(w, h, 23, "#c99a3c", round(w / 0.100), round(h / 0.108), 0.046, k, True)
    inner.im = mirrored(inner.im)
    navy = field(w, h, 24, "#173a86", round(w / 0.117), round(h / 0.127), 0.055, k, True)
    navy.im = mirrored(navy.im)
    drop = lambda f, cy: [(m + 0.125 * big * f * math.sin(v) * (1 - 0.10 * abs(math.cos(4 * v))), cy - 0.215 * big * f * math.cos(v) * (1 + 0.16 * math.cos(v) ** 8) * (1 - 0.06 * abs(math.sin(4 * v)))) for v in np.linspace(0, 2 * math.pi, 181)[:-1]]
    for cy, f in ((mid - 0.275 * big, 0.24), (mid + 0.275 * big, 0.24)):
        paste(g, inner, drop(f, cy), w=0.0026)
    sky = field(w, h, 25, "#3fa3a6", round(w / 0.100), round(h / 0.108), 0.046, k, True)
    sky.im = mirrored(sky.im)
    paste(g, sky, drop(1.0, mid), w=0.0036)
    paste(g, navy, drop(0.66, mid), w=0.003)
    paste(g, inner, drop(0.32, mid), w=0.0026)
    for x in (a, b):
        paste(g, inner, [(min(max(px, a), b), py) for px, py in scallop(x, h - 0.105, 0.12, 0.12, 8)], w=0.003)
    border(g, 0.012, 0.012, w - 0.012, h - 0.012, 0.062, "#ddd2a8", [("6", ["#2a5fc4"], OCHRE), ("5", ROSE, MILK), ("lotus", ["#2a5fc4"], OCHRE)], LEAFY, "#3a6a8a")
    border(g, 0.077, 0.077, w - 0.077, h - 0.077, 0.026, "#1c3f8c", [("5", MILK, OCHRE)], SKY, "#e3b04a")
    g.im = mirrored(g.im)
    g.d = ImageDraw.Draw(g.im)
    g.d.rectangle((0, 0, g.w - 1, g.h_ - 1), outline="#e9e3cf", width=round(0.009 * k))
    keep_card(g.tiles(0.175, 0.045).im, name, size, 220)


def square():
    """The square panel at the top of the frame: ochre flowers on blue round a cross of gold, corners of turquoise, the same two borders."""
    n, k = 0.7, 3000
    c = n / 2
    g, gold, sky = field(n, n, 61, "#2f63c2", 6, 6, 0.056, k, True), field(n, n, 62, "#c7a247", 7, 7, 0.046, k, True), field(n, n, 63, "#3fa3a6", 7, 7, 0.046, k, True)
    for x in (0.105, n - 0.105):
        for y in (0.105, n - 0.105):
            paste(g, sky, [(min(max(px, 0.105), n - 0.105), min(max(py, 0.105), n - 0.105)) for px, py in scallop(x, y, 0.105, 0.105, 8)], w=0.003)
    for x, y in ((c - 0.135, c), (c + 0.135, c), (c, c - 0.135), (c, c + 0.135)):
        paste(g, sky, scallop(x, y, 0.036, 0.036, 6), w=0.0024)
    paste(g, gold, scallop(c, c, 0.122, 0.122, 8, 0.2), w=0.0034)
    paste(g, field(n, n, 64, "#173a86", 7, 7, 0.046, k, True), scallop(c, c, 0.062, 0.062, 8, 0.14), w=0.0028)
    g.round_(c, c, 0.030, 10, MILK, OCHRE)
    border(g, 0.012, 0.012, n - 0.012, n - 0.012, 0.062, "#ddd2a8", [("6", ["#2a5fc4"], OCHRE), ("5", ROSE, MILK), ("lotus", ["#2a5fc4"], OCHRE)], LEAFY, "#3a6a8a")
    border(g, 0.077, 0.077, n - 0.077, n - 0.077, 0.026, "#1c3f8c", [("5", MILK, OCHRE)], SKY, "#e3b04a")
    g.im = mirrored(g.im)
    g.d = ImageDraw.Draw(g.im)
    g.d.rectangle((0, 0, g.w - 1, g.h_ - 1), outline="#e9e3cf", width=round(0.009 * k))
    keep_card(g.tiles(0.175, 0.045).im, "tile_panel_square", (1024, 1024), 220)


def frieze():
    """One length of the great band, 0.42 m square: a lobed medallion, half of one at each end, borders above and below. It goes on at both sides."""
    n, k = 0.42, 5200
    g = field(n, n, 31, "#2f55b4", 5, 5, 0.043, k)
    mild = field(n, n, 32, "#e4dcc0", 5, 5, 0.043, k)
    navy = field(n, n, 33, "#1a3a84", 5, 5, 0.043, k)
    for x in (0.0, n):
        paste(g, mild, [(min(max(px, -0.01), n + 0.01), py) for px, py in scallop(x, n / 2, 0.075, 0.10, 8)], w=0.0028)
        paste(g, navy, [(min(max(px, -0.01), n + 0.01), py) for px, py in scallop(x, n / 2, 0.04, 0.055, 8)], w=0.0022)
    paste(g, navy, scallop(n / 2, n / 2, 0.128, 0.128, 8, 0.16), w=0.003)
    paste(g, mild, scallop(n / 2, n / 2, 0.092, 0.092, 8, 0.12, math.pi / 8), w=0.0026)
    paste(g, navy, scallop(n / 2, n / 2, 0.05, 0.05, 8, 0.12), w=0.0022)
    g.round_(n / 2, n / 2, 0.034, 10, MILK, OCHRE)
    for y0, y1 in ((0.0, 0.055), (n - 0.055, n)):
        g.d.rectangle((0, y0 * k, g.w, y1 * k), fill="#3a9c9f")
        ym = (y0 + y1) / 2
        g.line([(x, ym + 0.011 * math.sin(2 * math.pi * x / n * 5)) for x in np.linspace(-0.02, n + 0.02, 160)], "#f2eddc", 0.002)
        for j in range(-1, 11):
            x, o = (j + 0.5) * n / 10, 1 if j % 2 == 0 else -1
            g.flower(x, ym - 0.006 * o, 0.0105, [("5", MILK, OCHRE), ("5", OCHRE, ROSE)], 0.0)
            g.leaf(x + 0.012, ym + 0.007 * o, 0.014, 0.006, -0.7 * o, ["#1c3f8c"], 0.2)
        for y in (y0 + 0.003, y1 - 0.003):
            g.d.rectangle((0, (y - 0.0022) * k, g.w, (y + 0.0022) * k), fill="#f2eddc")
    keep_card(g.tiles(0.14, 0.05).im, "tile_frieze", (1024, 1024), 200)


def rays():
    """What the half shell is lined with: one gore, 0.2 m wide at its foot; a net of pointed ovals, a flower in each, ochre and brown on night blue."""
    n, k = 0.2, 10000
    g = Web(n, n, k, "#14204a", 41)
    rows = 4
    for j in range(rows):
        for i in range(4):
            x, y = (i + (0.5 if j % 2 else 0.0)) * n / 4, (j + 0.5) * n / rows
            rx, ry = n / 8 * 0.94, n / rows * 0.94
            oval = lambda f: [(x + rx * f * math.sin(v) * abs(math.sin(v)) ** 0.25, y - ry * f * math.cos(v)) for v in np.linspace(0, 2 * math.pi, 49)[:-1]]
            g.poly(oval(1.0), OCHRE, INK, 0.0008)
            g.poly(oval(0.86), ["#7a4a24", "#1f3f8a"][(i + j) % 2], INK, 0.0006)
            for s in (-1, 1):
                g.leaf(x, y + ry * 0.62, ry * 0.52, ry * 0.2, -math.pi / 2 + s * 0.6, SKY, -0.3 * s)
            g.round_(x, y - ry * 0.05, rx * 0.62, 6, MILK, ROSE)
            g.disc(x, y - ry * 0.68, rx * 0.16, OCHRE)
    tilework("arabesque_rays", g.im, size=(1024, 1024))


def medallion():
    """The one medallion in a corner of the frame: a cusped square of turquoise with ochre leaves, night blue and a flower within."""
    n, k = 0.44, 4400
    c = n / 2
    g = field(n, n, 51, "#38a2a4", 6, 6, 0.04, k, True)
    navy, gold = field(n, n, 52, "#1a3a84", 6, 6, 0.036, k, True), field(n, n, 53, "#cfa040", 7, 7, 0.032, k, True)
    out = scallop(c, c, 0.214, 0.214, 12, 0.10)
    base = Web(n, n, k, "#38a2a4", 54, True)
    paste(base, g, out, w=0.004)
    paste(base, navy, scallop(c, c, 0.150, 0.150, 8, 0.2), w=0.0034)
    paste(base, gold, scallop(c, c, 0.104, 0.104, 8, 0.16, math.pi / 8), w=0.003)
    paste(base, navy, scallop(c, c, 0.062, 0.062, 8, 0.12), w=0.0026)
    base.round_(c, c, 0.046, 12, MILK, OCHRE)
    m = Image.new("L", base.im.size, 0)
    ImageDraw.Draw(m).polygon([(x * k, y * k) for x, y in scallop(c, c, 0.2185, 0.2185, 12, 0.10)], fill=255)
    keep_card(base.im, "tile_medallion", (768, 768), mask=m)


def distance(mask):
    """How far every point within the mask is from its edge, in points: worn away ring by ring, straight and slanting by turns."""
    out, m, k = np.zeros(mask.shape, np.float32), mask.copy(), 0
    while m.any() and k < 60:
        out += m
        n = m & np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1)
        m = n & np.roll(m, (1, 1), (0, 1)) & np.roll(m, (-1, -1), (0, 1)) & np.roll(m, (1, -1), (0, 1)) & np.roll(m, (-1, 1), (0, 1)) if k % 2 else n
        k += 1
    return out


class Relief:
    """Stone carved in leaves: a field of heights on a sheet that closes on itself. What is laid later lies over what was there."""
    def __init__(self, size=1024):
        self.n, self.h = size, np.zeros((size, size), np.float32)

    def lay(self, polys, up, soft, grooves=(), lift=0.35, groove=5):
        """polys: outlines in shares of the sheet; up: how high; soft: over how many points its edge rounds off; grooves: lines cut into it."""
        n = self.n
        every = [q for p in polys for q in p]
        x0, y0 = math.floor(min(q[0] for q in every) * n) - 8, math.floor(min(q[1] for q in every) * n) - 8
        w, h = math.ceil(max(q[0] for q in every) * n) + 8 - x0, math.ceil(max(q[1] for q in every) * n) + 8 - y0
        im, cutl = Image.new("L", (w, h), 0), Image.new("L", (w, h), 0)
        d, e = ImageDraw.Draw(im), ImageDraw.Draw(cutl)
        for q in polys:
            d.polygon([(x * n - x0, y * n - y0) for x, y in q], fill=255)
        for q in grooves:
            e.line([(x * n - x0, y * n - y0) for x, y in q], fill=255, width=groove, joint="curve")
        m = np.asarray(im) > 127
        body = np.sqrt(np.clip(distance(m) / soft, 0, 1)) * up
        if grooves:
            body -= up * 0.45 * np.asarray(cutl.filter(ImageFilter.GaussianBlur(groove * 0.45)), np.float32) / 255
        rows, cols = np.arange(y0, y0 + h) % n, np.arange(x0, x0 + w) % n
        here = self.h[np.ix_(rows, cols)]
        self.h[np.ix_(rows, cols)] = np.where(m, here.mean(where=m) * lift + body, here)

    def leaf(self, x, y, length, wide, turn, up, lobes_=3, curl=0.2, lift=0.35):
        """A leaf with pairs of lobes and a point, its ribs cut in."""
        c, s, half, ribs = math.cos(turn), math.sin(turn), [], []
        place = lambda u, v: (x + (u * c - (v + curl * u * u / length) * s), y + (u * s + (v + curl * u * u / length) * c))
        env = lambda u: math.sin(math.pi * u ** 0.75) ** 0.7 if 0 < u < 1 else 0
        for side in (1, -1):
            edge = []
            for k in range(61):
                u = k / 60
                q = u * (lobes_ + 0.6)
                bite = 1 - 0.46 * (0.5 + 0.5 * math.cos(2 * math.pi * q)) ** 3 * (0.4 < q < lobes_ + 0.3)
                edge.append(place(u * length, side * wide / 2 * env(u) * bite))
            half.append(edge)
            for j in range(lobes_):
                u = (j + 0.6) / (lobes_ + 0.6)
                ribs.append([place(max(u - 0.2, 0.02) * length, 0), place((u + 0.03) * length, side * wide * 0.36 * env(u))])
        ribs.append([place(0.02 * length, 0), place(0.9 * length, 0)])
        self.lay([half[0] + half[1][::-1]], up, max(3, wide * self.n * 0.17), ribs, lift, max(3, int(wide * self.n * 0.045)))

    def stem(self, pts, w_, up):
        out = [[], []]
        for k, (x, y) in enumerate(pts):
            (x0, y0), (x1, y1) = pts[max(k - 1, 0)], pts[min(k + 1, len(pts) - 1)]
            l = math.hypot(x1 - x0, y1 - y0) or 1
            for j, s in enumerate((1, -1)):
                out[j].append((x - (y1 - y0) / l * w_ / 2 * s, y + (x1 - x0) / l * w_ / 2 * s))
        self.lay([[a, b, d, c] for (a, b), (c, d) in zip(zip(out[0], out[0][1:]), zip(out[1], out[1][1:]))], up, w_ * self.n * 0.5, lift=0.4)

    def disc(self, x, y, r, up, lift=0.6):
        self.lay([[(x + r * math.cos(v), y + r * math.sin(v)) for v in np.linspace(0, 2 * math.pi, 33)[:-1]]], up, r * self.n * 0.9, lift=lift)

    def flower(self, x, y, r, n, up, turn=0.0, lift=0.35):
        for k in range(n):
            self.leaf(x, y, r, r * 2.3 * math.sin(math.pi / n), turn + 2 * math.pi * k / n, up, 1, 0.0, lift)
        self.disc(x, y, r * 0.24, up * 0.8)

    def save(self, name, seed, deep=70.0):
        """The colour is the stone's own grain, darker where it lies deep, for a colour of the palette to tint."""
        rng, h = np.random.default_rng(seed), blur(self.h, 1.5)
        hidden = np.clip(sum(np.clip(blur(h, r) - h, 0, None) * f for r, f in ((4, 0.9), (12, 1.0), (30, 0.9))), 0, 1)
        grain = blur(rng.random(h.shape) - 0.5, 1.2) * 2.2 + blur(rng.random(h.shape) - 0.5, 14) * 12
        ao = np.clip(1.06 - 2.3 * hidden, 0.10, 1)
        light = (0.62 + 0.22 * grain) * (0.26 + 0.74 * ao) * (0.92 + 0.14 * np.clip(h, 0, 1))
        stain = blur(rng.random(h.shape) - 0.5, 34)
        light *= 1 - 0.20 * np.clip(stain / stain.std() - 0.2, 0, 1.6)
        light *= 0.46 / light.mean()
        dx, dy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * deep / 2 + (np.roll(grain, -1, 1) - grain) * 0.3, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * deep / 2 + (np.roll(grain, -1, 0) - grain) * 0.3
        v = np.dstack([-dx, dy, np.full_like(h, 1.0)])
        for tag, a in (("colour", srgb(np.dstack([light, light * 0.99, light * 0.97]))), ("normal", v / np.linalg.norm(v, axis=2, keepdims=True) * 0.5 + 0.5), ("orm", np.dstack([ao, np.full_like(h, 0.5), np.ones_like(h)]))):
            Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255 + 0.5)).save(os.path.join(OUT, f"{name}_{tag}.jpg"), quality=90, optimize=True)


def carved():
    """Foliage as on the arches of a cathedral: stout stems that wind right and left, great lobed leaves upon them, a flower in every eye, the ground between cut deep."""
    rng, r, eyes, cols, rows = np.random.default_rng(5), Relief(), [], 3, 4
    arms = []
    for j in range(rows):
        for i in range(cols):
            x, y, way = (i + (0.5 if j % 2 else 0.0) + 0.25) / cols, (j + 0.5) / rows, 1 if (i + j) % 2 else -1
            a0 = 1.9 * i + 2.1 * j
            arms.append((way, [(x + 0.142 * (1 - 0.70 * k / 40) * math.cos(a0 + way * 7.4 * k / 40), y + 0.142 * (1 - 0.70 * k / 40) * math.sin(a0 + way * 7.4 * k / 40)) for k in range(41)]))
            eyes.append((x, y, 8 if (i + j) % 2 else 5))
    for way, arm in arms:
        r.stem(arm, 0.026, 0.7)
    for way, arm in arms:
        for k in (0, 6, 12, 19, 27):
            t_ = math.atan2(arm[k + 1][1] - arm[k][1], arm[k + 1][0] - arm[k][0])
            r.leaf(*arm[k], 0.155 - 0.0016 * k, 0.105, t_ - way * (0.8 + 0.3 * rng.random()), 0.72, 2, -0.35 * way, 0.2)
            if k in (6, 19):
                r.leaf(*arm[k], 0.10, 0.07, t_ + way * 1.15, 0.66, 1, 0.3 * way, 0.2)
    for x, y, k in eyes:
        r.flower(x, y, 0.066, k, 0.8, rng.random(), 0.2)
    r.save("carved_foliage", 5, 90.0)


def worn():
    dressed('stone_worn', True)
    dressed('stone_aged', False)  # the same stone in one piece, for what is carved out of a single block


def dressed(name, joints):
    """Old dressed limestone: blocks that meet in thin joints across the grain (along u only, so that an arch shows its voussoirs and a shaft its drums), every
    block a little its own, pits, rain stains and grey lichen. For a colour of the palette to tint."""
    n, rng = 1024, np.random.default_rng(31)
    u = (np.arange(n) + 0.5) / n
    at = np.array([0.0, 0.23, 0.52, 0.76])  # where the joints lie, in shares of the picture
    d = np.min(np.abs((u[None, :] - at[:, None] + 0.5) % 1 - 0.5), 0) * n
    wav = blur(rng.random((n, n)) - 0.5, 20) * 60
    joint = np.exp(-((d[None, :] + wav * 0.08) / 2.6) ** 2)
    joint = joint * joints
    block = joints * np.array([0.02, -0.05, 0.05, -0.02])[np.searchsorted(at, u, "right") - 1][None, :] * np.exp(-0.0)
    fine, mid, wide = (blur(rng.random((n, n)) - 0.5, r) for r in (1.1, 7, 60))
    fine, mid, wide = (x / x.std() for x in (fine, mid, wide))
    pits = np.clip(blur(rng.random((n, n)) - 0.5, 2.2) / 0.0365 - 1.9, 0, 1.5)
    lichen = np.clip(wide * 0.7 + mid * 0.55 - 0.9, 0, 1)
    rain = blur(rng.random((n, n)) - 0.5, 3)
    f = np.fft.fft2(rain) * np.exp(-2 * (np.pi * 70 * np.fft.fftfreq(n)) ** 2)[None, :]
    rain = np.fft.ifft2(f).real
    rain = np.clip(rain / rain.std() - 0.6, 0, 2)
    light = 0.5 * (1 + block + 0.045 * fine + 0.06 * mid + 0.07 * wide) * (1 - 0.42 * joint) * (1 - 0.30 * np.clip(pits, 0, 1)) * (1 - 0.26 * lichen) * (1 - 0.07 * rain)
    light *= 0.48 / light.mean()
    c = np.dstack([light, light * (0.99 + 0.012 * lichen), light * (0.965 + 0.05 * lichen)])
    h = -1.6 * joint - 1.1 * pits + 0.10 * fine + 0.30 * mid
    dx, dy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.55, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.55
    v = np.dstack([-dx, dy, np.ones_like(h)])
    for tag, a in (("colour", srgb(c)), ("normal", v / np.linalg.norm(v, axis=2, keepdims=True) * 0.5 + 0.5), ("orm", np.dstack([1 - 0.5 * joint - 0.3 * np.clip(pits, 0, 1), np.full_like(h, 0.5), np.ones_like(h)]))):
        Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255 + 0.5)).save(os.path.join(OUT, f"{name}_{tag}.jpg"), quality=90, optimize=True)


def band():
    """A running border: linked eight-lobed medallions, night blue and turquoise, stems between them."""
    rng = np.random.default_rng(9)
    sh = Sheet("#1f2f63")
    stems(sh, 4, 4, 225, "#d8cfae", "#0f1a3e", 10, ["#ece6d4", "#d9a64a"], ["#c48a2c", "#2f8f93"], ["#4fa5a4", "#d8cfae", "#cfa04a"], 0.24, rng, 1.0)
    for i in range(2):
        for j in range(2):
            x, y = (i + 0.5) * S / 2, (j + 0.5) * S / 2
            for r, fill, up in ((400, "#e6dfca", 240), (372, "#2f8a90", 200), (300, "#e6dfca", 240), (280, "#23489a", 180)):
                sh.poly([(x + r * (0.86 + 0.14 * abs(math.cos(4 * t))) * math.cos(t), y + r * (0.86 + 0.14 * abs(math.cos(4 * t))) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 161)[:-1]], fill, up, "#0f1a3e", 5)
            for k in range(8):
                t = math.pi * k / 4
                sh.leaf(x + 90 * math.cos(t), y + 90 * math.sin(t), 170, 78, t, "#d9a64a" if k % 2 else "#ece6d4", "#0f1a3e", 0.0)
                sh.flower(x + 336 * math.cos(t + 0.39), y + 336 * math.sin(t + 0.39), 26, 5, "#ece6d4", "#c48a2c", "#0f1a3e")
            sh.flower(x, y, 105, 8, "#ece6d4", "#c48a2c", "#0f1a3e")
    sown(sh, 5000, 50, lambda x, y: (sh.leaf(x - 40, y + 10, 90, 38, rng.random() * 6, ["#4fa5a4", "#cfa04a"][rng.integers(2)], "#0f1a3e"), sh.flower(x, y, 34, 5, "#ece6d4", "#c48a2c", "#0f1a3e", rng.random() * 6)), rng)
    save("arabesque_band", sh.im, sh.h, 5.0, 0.12, 0.35)


def pane(sh, p, colour, rng, lead=11, spread=26):
    """One piece of glass: its colour a little its own, darker near its lead."""
    c = [int(colour[k:k + 2], 16) for k in (1, 3, 5)]
    d = rng.integers(-spread, spread)
    c = tuple(int(np.clip(v * (1 + d / 110) + rng.integers(-7, 8), 0, 255)) for v in c)
    sh.poly(p, "#%02x%02x%02x" % c, 210)
    sh.line(p + p[:1], "#101214", lead, 90)


def weather(im, rng):
    """Bubbles and streaks: old glass is never even."""
    n = np.asarray(Image.fromarray(np.uint8(rng.random((128, 128)) * 255)).resize((S, S), Image.BICUBIC), float) / 255
    m = np.asarray(Image.fromarray(np.uint8(rng.random((512, 40)) * 255)).resize((S, S), Image.BICUBIC), float) / 255
    a = np.asarray(im, float) * (0.80 + 0.26 * n + 0.14 * m)[..., None]
    return Image.fromarray(np.uint8(np.clip(a, 0, 255)))


def flowers():
    """The ground of the great windows: blue lozenges in leads, a red flower where they meet."""
    rng = np.random.default_rng(4)
    sh = Sheet("#101214")
    n, blues, reds = 8, ["#1f3fa6", "#2a55c4", "#18308a", "#3567cf"], ["#b31a26", "#8f1420", "#c9303a"]
    w, h = S / n, S / n
    for j in range(2 * n):
        for i in range(n):
            x, y = (i + (0.5 if j % 2 else 0)) * w, j * h / 2
            pane(sh, [(x, y - h / 2), (x + w / 2, y), (x, y + h / 2), (x - w / 2, y)], blues[(i * 3 + j * 5) % 4], rng)
    for j in range(2 * n):
        for i in range(n):
            x, y = (i + (0.5 if j % 2 else 0)) * w, j * h / 2 + h / 2
            for k in range(4):
                t = math.pi / 2 * k + math.pi / 4
                pane(sh, [(x, y)] + [(x + 58 * math.cos(t + d) * f, y + 58 * math.sin(t + d) * f) for d, f in ((-0.5, 0.72), (-0.22, 1), (0.22, 1), (0.5, 0.72))], reds[(i + j + k) % 3], rng, 8)
            sh.disc(x, y, 15, "#e9e4cf", 230, "#101214", 5)
    save("glass_flowers", weather(sh.im, rng), sh.h, 3.0, 0.16, 0.3)


def scroll():
    """Red ground, white and green stems with small leaves, blue between: the ground behind the medallions."""
    rng = np.random.default_rng(6)
    sh = Sheet("#101214")
    n = 10
    for j in range(n):
        for i in range(n):
            q = lambda a, b: ((a + 0.24 * math.sin(2.3 * a + 5.1 * b) * (0 < a % n)) * S / n, (b + 0.24 * math.cos(4.7 * a + 1.9 * b) * (0 < b % n)) * S / n)
            pane(sh, [q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1)], ["#a3141f", "#8d101b", "#b8222d", "#9a1520"][(i * 7 + j * 3) % 4], rng, 9)
    for j in range(4):
        for i in range(4):
            x, y, way = (i + (0.5 if j % 2 else 0) + 0.25) * S / 4, (j + 0.5) * S / 4, 1 if (i + j) % 2 else -1
            arm = spiral(x, y, 236, way, i * 1.7 + j * 2.3, 1.35, 40)
            sh.line(arm, "#e4e6d8", 17, 230, "#101214", 9)
            for k in (2, 7, 12, 18, 25):
                t = math.atan2(arm[k + 1][1] - arm[k][1], arm[k + 1][0] - arm[k][0])
                sh.leaf(*arm[k], 150, 74, t - way * 1.0, ["#2f7d4a", "#e1b13c", "#2a55c4", "#e4e6d8"][(i + k) % 4], "#101214", -0.3 * way)
                sh.leaf(*arm[k], 104, 52, t + way * 1.0, ["#2a55c4", "#2f7d4a"][k % 2], "#101214", 0.3 * way)
            sh.flower(x, y, 80, 6, "#2a55c4", "#e1b13c", "#101214")
    save("glass_scroll", weather(sh.im, rng), sh.h, 3.0, 0.16, 0.3)


def beads():
    """Borders: along x a row of red and blue panes with a white pearl in each, between two white lines. One height of the picture is one border."""
    rng = np.random.default_rng(8)
    sh = Sheet("#101214")
    n = 8
    for i in range(n):
        x0, x1 = i * S / n, (i + 1) * S / n
        pane(sh, [(x0, 330), (x1, 330), (x1, S - 330), (x0, S - 330)], ["#1f3fa6", "#a8161f"][i % 2], rng, 26)
        c = ((x0 + x1) / 2, S / 2)
        sh.poly([(c[0], c[1] - 330), (c[0] + 74, c[1]), (c[0], c[1] + 330), (c[0] - 74, c[1])], ["#e1b13c", "#e4e6d8"][i % 2], 230, "#101214", 13)
        for y in (150, S - 150):
            pane(sh, [(x0, y - 130), (x1, y - 130), (x1, y + 130), (x0, y + 130)], ["#e4e6d8", "#d8dcc8"][i % 2], rng, 26)
    save("glass_beads", weather(sh.im, rng), sh.h, 3.0, 0.16, 0.3, 512)


BLUE, RED, GREEN, GOLD, WHITE, DEEP, PALE = ["#1f3fa6", "#2a55c4", "#18308a", "#3b6fd6"], ["#a8161f", "#c22a33", "#8d101b", "#b51d28"], ["#2f7d4a", "#3f9a5a", "#226238"], ["#e1b13c", "#d39a28", "#edc65c"], ["#ece9d8", "#dcdcc8", "#f4f1e2"], ["#4a1f6e", "#5a2a86"], ["#8fb6d8", "#a9c9de"]


class Glass:
    """A picture of leaded glass on nothing: every piece of its own colour, dark leads between. Lengths are shares of half the canvas, from its middle, y up."""
    def __init__(self, seed, wide=1024, high=1024):
        self.w, self.h_, self.rng = wide * 2, high * 2, np.random.default_rng(seed)
        self.im, self.mask = Image.new("RGB", (self.w, self.h_), "#0d0f12"), Image.new("L", (self.w, self.h_), 0)
        self.d, self.m, self.k = ImageDraw.Draw(self.im), ImageDraw.Draw(self.mask), wide

    def px(self, p):
        return [(self.w / 2 + x * self.k, self.h_ / 2 - y * self.k) for x, y in p]

    def piece(self, p, colours, lead=9, shade=True):
        c = colours[self.rng.integers(len(colours))]
        c = [int(c[k:k + 2], 16) for k in (1, 3, 5)]
        f = 0.86 + 0.3 * self.rng.random()
        q = self.px(p)
        self.d.polygon(q, fill=tuple(int(min(255, v * f)) for v in c))
        self.m.polygon(q, fill=255)
        self.d.line(q + q[:2], fill="#0d0f12", width=lead, joint="curve")
        self.m.line(q + q[:2], fill=255, width=lead, joint="curve")

    def ring(self, r0, r1, n, colours, x=0.0, y=0.0, a0=0.0, a1=360.0, lead=9, by_turns=True):
        for k in range(n):
            a, b = math.radians(a0 + (a1 - a0) * k / n), math.radians(a0 + (a1 - a0) * (k + 1) / n)
            s = [a + (b - a) * j / 5 for j in range(6)]
            self.piece([(x + r1 * math.cos(v), y + r1 * math.sin(v)) for v in s] + [(x + r0 * math.cos(v), y + r0 * math.sin(v)) for v in s[::-1]], colours[k % len(colours)] if by_turns else colours, lead)

    def disc(self, x, y, r, colours, lead=9):
        self.piece([(x + r * math.cos(t), y + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 41)[:-1]], colours, lead)

    def leaf(self, x, y, length, wide, deg, colours, curl=0.0, lead=8, vein=True):
        c, s, a, b, mid = math.cos(math.radians(deg)), math.sin(math.radians(deg)), [], [], []
        for k in range(15):
            t = k / 14
            m, h = curl * length * math.sin(t * math.pi) * 0.6, wide / 2 * math.sin(math.pi * t ** 0.8) ** 0.85 if 0 < k < 14 else 0
            for out, d in ((a, h), (b, -h), (mid, 0)):
                u, v = t * length, m + d
                out.append((x + u * c - v * s, y + u * s + v * c))
        self.piece(a + b[::-1], colours, lead)
        if vein:
            self.d.line(self.px(mid[1:-3]), fill="#20242a", width=4)

    def beads(self, r0, r1, n, x=0.0, y=0.0, a0=0.0, a1=360.0, pair=None):
        self.ring(r0, r1, n, pair or [RED, BLUE], x, y, a0, a1)
        for k in range(n):
            a = math.radians(a0 + (a1 - a0) * (k + 0.5) / n)
            self.disc(x + (r0 + r1) / 2 * math.cos(a), y + (r0 + r1) / 2 * math.sin(a), (r1 - r0) * 0.27, WHITE if k % 2 else GOLD, 6)

    def medal(self, x, y, r, ground, inner, n=8, border=True):
        """Border of beads, a ring of leaves that follow one another, a flower in the middle."""
        r1 = r
        if border:
            self.ring(r * 0.965, r, 36, [WHITE], x, y, lead=6)
            self.beads(r * 0.83, r * 0.96, 24, x, y)
            self.ring(r * 0.795, r * 0.828, 30, [WHITE], x, y, lead=6)
            r1 = r * 0.79
        self.ring(r1 * 0.62, r1, 2 * n, [ground], x, y)
        for k in range(n):
            a = 360 * k / n
            for d, colours, turn, size in ((0.0, GREEN, 58, 0.52), (180 / n, WHITE if k % 2 else GOLD, 40, 0.36)):
                q = math.radians(a + d)
                self.leaf(x + r1 * 0.68 * math.cos(q), y + r1 * 0.68 * math.sin(q), r1 * size, r1 * 0.17, a + d + turn, colours, 0.35)
        self.ring(r1 * 0.58, r1 * 0.625, 3 * n, [WHITE], x, y, lead=6)
        self.ring(r1 * 0.2, r1 * 0.575, n, [inner], x, y, 180 / n, 360 + 180 / n)
        for k in range(n):
            self.leaf(x, y, r1 * 0.54, r1 * 0.23, 360 * (k + 0.5) / n, RED if inner is BLUE else BLUE, 0, 8, False)
        for k in range(n):
            self.leaf(x, y, r1 * 0.5, r1 * 0.21, 360 * k / n, WHITE, 0, 8)
        self.disc(x, y, r1 * 0.15, GOLD)
        self.ring(r1 * 0.07, r1 * 0.115, 6, [RED], x, y, lead=5)

    def quarries(self, x0, x1, y0, y1, step, a=BLUE, b=RED, tall=1.35):
        """Lozenges with a small red flower where they meet."""
        nx, ny = int((x1 - x0) / step) + 2, int((y1 - y0) / (step * tall)) + 2
        for j in range(-1, 2 * ny):
            for i in range(-1, nx):
                x, y = x0 + (i + (0.5 if j % 2 else 0)) * step, y0 + j * step * tall / 2
                self.piece([(x, y - step * tall / 2), (x + step / 2, y), (x, y + step * tall / 2), (x - step / 2, y)], a, 8)
        for j in range(-1, 2 * ny):
            for i in range(-1, nx):
                x, y = x0 + (i + (0.5 if j % 2 else 0)) * step, y0 + (j + 1) * step * tall / 2
                for k in range(4):
                    self.leaf(x, y, step * 0.25, step * 0.15, 90 * k + 45, b, 0, 5, False)
                self.disc(x, y, step * 0.055, WHITE, 4)

    def bare(self, x, y, r):
        """Nothing here: another picture, or none, fills this round."""
        self.m.polygon(self.px([(x + r * math.cos(t), y + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 73)[:-1]]), fill=0)

    def keep(self, p):
        """Nothing outside this outline stays."""
        m = Image.new("L", (self.w, self.h_), 0)
        ImageDraw.Draw(m).polygon(self.px(p), fill=255)
        self.mask = Image.fromarray(np.minimum(np.asarray(self.mask), np.asarray(m)))

    def save(self, name, full=False):
        n = np.asarray(Image.fromarray(np.uint8(self.rng.random((90, 90)) * 255)).resize((self.w, self.h_), Image.BICUBIC), float) / 255
        m = np.asarray(Image.fromarray(np.uint8(self.rng.random((400, 36)) * 255)).resize((self.w, self.h_), Image.BICUBIC), float) / 255
        a = np.asarray(self.im, float) * (0.84 + 0.22 * n + 0.14 * m)[..., None]
        im = Image.fromarray(np.uint8(np.clip(a, 0, 255))).convert("RGBA")
        im.putalpha(Image.new("L", im.size, 255) if full else self.mask)
        im.resize((self.w // 4, self.h_ // 4), Image.LANCZOS).save(os.path.join(OUT, f"card_{name}.png"), optimize=True)


def medals():
    g = Glass(11)
    g.medal(0, 0, 0.99, BLUE, RED)
    g.save("glass_medal_blue")
    g = Glass(12)
    g.medal(0, 0, 0.99, RED, BLUE)
    g.save("glass_medal_red")
    g = Glass(13)  # the eye of a rose
    g.ring(0.955, 0.99, 48, [WHITE], lead=6)
    g.beads(0.83, 0.95, 36)
    for k in range(12):
        a = math.radians(30 * k)
        g.ring(0.6, 0.825, 1, [RED if k % 2 else BLUE], 0, 0, 30 * k - 15, 30 * k + 15)
        g.leaf(0.6 * math.cos(a), 0.6 * math.sin(a), 0.21, 0.13, 30 * k, WHITE if k % 2 else GOLD, 0)
    g.medal(0, 0, 0.6, RED, BLUE, 12, False)
    g.save("glass_eye")


def petal():
    """A light that widens from its foot to a head of three lobes: 1 wide, 1.42 high."""
    g = Glass(14, 1024, 1456)
    top = 1456 / 1024
    g.quarries(-1, 1, -top, top, 0.34)
    for s in (-1, 1):  # borders along the slanting sides
        for k in range(14):
            y0, y1 = -top + 1.75 * k / 14, -top + 1.75 * (k + 1) / 14
            e = lambda y: s * (0.42 + 0.5 * (y + top) / 1.75)
            g.piece([(e(y0), y0), (e(y1), y1), (e(y1) - s * 0.13, y1), (e(y0) - s * 0.13, y0)], RED if k % 2 else WHITE)
    g.medal(0, 0.42, 0.66, RED, BLUE, 8)
    for k in range(3):
        g.leaf(0, -top + 0.12, 0.62 - 0.12 * (k != 1), 0.24, 90 + (k - 1) * 24, [GREEN, GOLD, GREEN][k], 0)
    g.save("glass_petal", True)


def moon():
    """What a half circle at the rim holds: 2 wide, 1 high, its round side down; the rim's own curve along the top."""
    g = Glass(15, 1024, 560)
    top = 560 / 1024
    for k in range(9):
        for j in range(4):
            q = lambda a, b: (-1 + 2 * a / 9 + 0.05 * math.sin(3 * a + 5 * b), -top + 2 * top * b / 4 + 0.05 * math.cos(4 * a + b))
            g.piece([q(k, j), q(k + 1, j), q(k + 1, j + 1), q(k, j + 1)], RED)
    for s in (-1, 1):
        for x, y, l, w, a, c in ((0.42, -0.02, 0.4, 0.2, 14, GREEN), (0.46, -0.06, 0.34, 0.17, -38, WHITE), (0.62, 0.05, 0.3, 0.16, 48, GOLD), (0.42, 0.06, 0.3, 0.15, 62, BLUE)):
            g.leaf(s * x, y, l, w, a if s > 0 else 180 - a, c, 0.2 * s)
    for k in range(20):
        x0, x1 = -1 + k / 10, -1 + (k + 1) / 10
        c = lambda x: top - 0.10 * x * x
        g.piece([(x0, c(x0) - 0.17), (x1, c(x1) - 0.17), (x1, c(x1)), (x0, c(x0))], BLUE if k % 2 else RED)
        g.disc((x0 + x1) / 2, c((x0 + x1) / 2) - 0.085, 0.034, WHITE, 5)
    g.medal(0, -0.1, 0.42, BLUE, RED, 8)
    g.save("glass_moon", True)


def wheel():
    """What lies behind three circles within a circle, and behind three such wheels and three circles within the great one: the leads go round the stone, with a border along it."""
    at = lambda d, a: (d * math.cos(math.radians(a)), d * math.sin(math.radians(a)))
    g = Glass(17, 1024, 1024)
    for j, (r0, r1, n) in enumerate(((0, 0.2, 6), (0.2, 0.42, 12), (0.42, 0.64, 18), (0.64, 0.86, 30))):
        g.ring(r0, r1, n, [BLUE if j % 2 else DEEP], 0, 0, 7 * j, 360 + 7 * j)
    for k in range(3):
        a = 30 + 120 * k
        for d, turn, l, w, c in ((0.42, 0, 0.42, 0.2, GOLD), (0.44, 42, 0.36, 0.17, GREEN), (0.44, -42, 0.36, 0.17, GREEN), (0.02, 0, 0.3, 0.15, WHITE)):
            g.leaf(*at(d, a), l, w, a + turn, c, 0.004 * turn)
    g.beads(0.87, 0.985, 44)
    for k in range(3):
        x, y = at(0.5527, 90 + 120 * k)
        g.ring(0.49, 0.565, 26, [RED, RED, WHITE], x, y)
        g.bare(x, y, 0.46)
    g.save("glass_wheel")
    g = Glass(18, 2048, 2048)
    for j, (r0, r1, n) in enumerate(((0, 0.12, 6), (0.12, 0.3, 18), (0.3, 0.46, 30), (0.46, 0.62, 42), (0.62, 0.78, 54), (0.78, 0.92, 66))):
        g.ring(r0, r1, n, [BLUE if j % 2 else RED], 0, 0, 3 * j, 360 + 3 * j)
    for k in range(3):
        for s in (-1, 1):
            a = 30 + 120 * k + s * 27
            for d, turn, l, w, c in ((0.71, 0, 0.21, 0.1, GOLD), (0.72, 58, 0.17, 0.08, GREEN), (0.72, -58, 0.17, 0.08, GREEN), (0.8, 90, 0.17, 0.07, WHITE), (0.8, -90, 0.17, 0.07, WHITE)):
                g.leaf(*at(d, a), l, w, a + turn, c, 0.003 * turn)
        g.leaf(*at(0.1, 30 + 120 * k), 0.24, 0.1, 30 + 120 * k, WHITE)
    g.beads(0.925, 0.995, 84)
    for d, a, r in [(0.536, 90 + 120 * k, 0.486) for k in range(3)] + [(0.776, 30 + 120 * k, 0.222) for k in range(3)]:
        x, y = at(d, a)
        g.ring(r - 0.004, r + 0.036, int(r * 110), [WHITE, BLUE, BLUE], x, y, lead=7)
        g.bare(x, y, r - 0.03)
    g.save("glass_field")


def lights():
    """Panels for a tall light, one on another: a border at both sides, then a medallion on lozenges, or a stem with leaves; and what fills its pointed head. The first two are 1 wide and 1.25 high."""
    for name, seed in (("glass_panel_a", 21), ("glass_panel_b", 22)):
        g = Glass(seed, 1024, 1280)
        top = 1.25
        if name.endswith("a"):
            g.quarries(-1, 1, -top, top, 0.32)
        else:
            for k in range(6):
                for j in range(8):
                    q = lambda a, b: (-0.8 + 1.6 * a / 6 + (0.05 * math.sin(3 * a + 5 * b) if 0 < a < 6 else 0), -top + 2 * top * b / 8 + (0.05 * math.cos(4 * a + b) if 0 < b < 8 else 0))
                    g.piece([q(k, j), q(k + 1, j), q(k + 1, j + 1), q(k, j + 1)], RED)
        for s in (-1, 1):
            for k in range(12):
                y0, y1 = -top + 2 * top * k / 12, -top + 2 * top * (k + 1) / 12
                g.piece([(s * 0.985, y0), (s * 0.80, y0), (s * 0.80, y1), (s * 0.985, y1)], RED if k % 2 else BLUE)
                g.disc(s * 0.892, (y0 + y1) / 2, 0.052, WHITE if k % 2 else GOLD, 6)
            for k in range(10):
                y0, y1 = -top + 2 * top * k / 10, -top + 2 * top * (k + 1) / 10
                g.piece([(s * 0.80, y0), (s * 0.755, y0), (s * 0.755, y1), (s * 0.80, y1)], WHITE, 6)
        if name.endswith("a"):
            g.medal(0, 0, 0.74, RED, BLUE, 8)
            for x in (-1, 1):
                for y in (-1, 1):
                    g.leaf(0.22 * x, 1.18 * y, 0.46, 0.2, math.degrees(math.atan2(-y * 0.55, x)), GREEN, 0.1 * x * y)
        else:
            wave = lambda y: 0.34 * math.sin(math.pi * y / top)
            ys = np.linspace(-top, top, 40)
            g.piece([(wave(y) - 0.032, y) for y in ys] + [(wave(y) + 0.032, y) for y in ys[::-1]], WHITE, 7)
            for k in range(8):
                y = -top + 2 * top * (k + 0.5) / 8
                s = 1 if k % 2 else -1
                g.leaf(wave(y), y, 0.44, 0.24, 90 - s * 58, [GREEN, GOLD, GREEN, BLUE][k % 4], -0.2 * s)
                g.leaf(wave(y), y - 0.05, 0.34, 0.18, 90 + s * 64, [WHITE, GREEN, GOLD, GREEN][k % 4], 0.2 * s)
            for y in (-top / 2, top / 2):
                x = -wave(y) * 0.9
                for k in range(5):
                    g.leaf(x, y, 0.2, 0.13, 72 * k + 12, WHITE if y > 0 else GOLD, 0, 6, False)
                g.disc(x, y, 0.05, RED if y < 0 else GOLD, 6)
        for y in (-top, top):
            g.d.line(g.px([(-1, y), (1, y)]), fill="#0d0f12", width=26)
        g.save(name, True)
    g = Glass(23, 1024, 1024)
    g.quarries(-1, 1, -1, 1, 0.28)
    for k in range(5):
        a = 90 + (k - 2) * 34
        g.leaf(0, -0.86, 0.95 - 0.12 * abs(k - 2), 0.3, a, [GREEN, GOLD, WHITE, GOLD, GREEN][k], 0.03 * (k - 2))
    g.medal(0, -0.22, 0.42, BLUE, RED, 8)
    side = [(-0.89 + 1.89 * math.cos(math.radians(k)), -1 + 2 * math.sin(math.radians(k)) / math.sin(math.radians(61.9))) for k in np.linspace(0, 61.9, 16)]
    g.keep(side + [(-x, y) for x, y in side[::-1]])
    g.save("glass_head")


def lancet():
    """The head of a narrow light under crossing arches: 1 wide, 1.8 high."""
    g, top = Glass(24, 1024, 1843), 1.8
    g.quarries(-1, 1, -top, top, 0.28)
    for k in range(5):
        g.leaf(0, -1.7, 0.95 - 0.12 * abs(k - 2), 0.3, 90 + (k - 2) * 34, [GREEN, GOLD, WHITE, GOLD, GREEN][k], 0.03 * (k - 2))
    g.medal(0, -0.95, 0.5, BLUE, RED, 8)
    for y, l in ((-0.42, 0.5), (0.0, 0.42), (0.38, 0.34)):
        for s in (-1, 1):
            g.leaf(0, y, l * 0.72, l * 0.34, 90 - s * 48, GREEN, 0.1 * s)
        g.leaf(0, y, l * 1.05, l * 0.4, 90, [GOLD, WHITE, RED][int((y + 0.42) / 0.41 + 0.4)], 0)
    r = (1 + (2 * top) ** 2) / 2  # the arch of two arcs that is 2 wide and 3.6 high
    side = [(1 - r + r * math.cos(v), -top + r * math.sin(v)) for v in np.linspace(0, math.asin(2 * top / r), 18)]
    g.keep(side + [(-x, y) for x, y in side[::-1]])
    g.save("glass_lancet")


def quatre():
    g = Glass(16)
    n = 9
    for i in range(n):
        for j in range(n):
            x, y = -1 + 2 * i / n, -1 + 2 * j / n
            g.piece([(x, y), (x + 2 / n, y), (x + 2 / n, y + 2 / n), (x, y + 2 / n)], BLUE if (i + j) % 2 else GOLD)
    for k in range(4):
        g.leaf(0, 0, 0.82, 0.36, 90 * k, WHITE)
        g.leaf(0, 0, 0.5, 0.2, 90 * k + 45, RED)
    g.disc(0, 0, 0.15, GOLD)
    g.save("glass_quatre", True)


def limed():
    """The cliff round the door of a cave house, 6 m of it, the door in the middle at its foot: rock (rock_*.jpg), dark where it is hollow, and old lime that
    lies thick at the door, spreads wide and wears away in patches. The rock's own shape comes from tools/families/openings_rock.py."""
    from openings_rock import cliff, far_from_door
    n, metres = 2048, 6.0
    read = lambda tag: np.tile(np.asarray(Image.open(os.path.join(OUT, f"rock_{tag}.jpg")).convert("RGB").resize((n // 2, n // 2), Image.LANCZOS), float) / 255, (2, 2, 1))
    rng, rock, normal, orm = np.random.default_rng(12), lin(read("colour")), read("normal"), read("orm")
    few = 300  # the shape is smooth: worked out on a coarse grid
    at = [((c + 0.5) / few * metres - metres / 2, metres - (r + 0.5) / few * metres) for r in range(few) for c in range(few)]
    grow = lambda q: np.asarray(Image.fromarray(np.float32(np.array(q).reshape(few, few))).resize((n, n), Image.BICUBIC))
    z, d = grow([cliff(x, y) for x, y in at]), grow([far_from_door(x, y) for x, y in at])
    y_ = metres * (1 - (np.arange(n)[:, None] + 0.5) / n)
    soft = lambda r: blur(z, r)
    hollow = np.clip((soft(150) - z) / 0.16, -1, 1)
    field = sum(w * np.asarray(Image.fromarray(np.float32(np.tile(rng.random((q, q)), (3, 3)))).resize((3 * n, 3 * n), Image.BICUBIC))[n:2 * n, n:2 * n] for q, w in ((7, 0.36), (17, 0.3), (46, 0.2), (170, 0.14)))
    grey = rock.mean(2)
    field = (field - field.mean()) / field.std() * 0.28 + 0.08 * (grey - grey.mean()) / grey.std()
    wear = np.clip((d - 0.10) / 1.25, 0, 1.6) * 1.05 - 0.40 + 0.22 * np.clip(hollow, 0, 1) + 0.5 * np.clip((y_ - 2.75) / 0.5, 0, 1) + 0.25 * np.clip((0.22 - y_) / 0.22, 0, 1)
    k = np.clip((field - wear) / 0.07, 0, 1)
    k = np.where(d > 1.45, 0, k)
    thin = np.clip((field - wear) / 0.5, 0, 1)  # where it is nearly gone the rock shows through
    k = (k * (0.72 + 0.28 * thin))[..., None]
    earth, white = np.array([lin(np.array(int(c, 16) / 255)) for c in ("ad", "95", "72")]), np.array([lin(np.array(int(c, 16) / 255)) for c in ("ee", "e6", "d2")])
    shade = (1 - 0.34 * np.clip(hollow, 0, 1) + 0.10 * np.clip(-hollow, 0, 1))[..., None]
    stain = (0.90 + 0.10 * np.clip(field * 2 + 0.6, 0, 1))[..., None]
    c = (earth * rock * (1 - k) + 0.5 * white * stain * (0.84 + 0.16 * np.clip(grey / np.percentile(grey, 80), 0, 1))[..., None] * k) * shade
    for tag, a in (("colour", srgb(c)), ("normal", 0.5 + (normal - 0.5) * (1 - 0.5 * k)), ("orm", orm)):
        a = np.roll(a, n // 2, 1)  # x = 0, the middle of the door, is where the picture begins
        Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255 + 0.5)).save(os.path.join(OUT, f"rock_limed_{tag}.jpg"), quality=86, optimize=True)


def cable():
    """The lie of a twisted cable of glazed tile: ridges that lean, close to one another; one picture is two strands. A colour of the palette tints it."""
    y, x = np.mgrid[0:S, 0:S] / S
    h = np.abs(np.sin(2 * np.pi * (x + y))) ** 0.55
    c = 0.30 + 0.72 * h
    im = Image.fromarray(np.uint8(np.clip(np.dstack([c, c, c]), 0, 1) * 255))
    save("cable", im, Image.fromarray(np.uint8(h * 255)), 16.0, 0.10, 0.6, 256)


if __name__ == "__main__":
    for f in (panels, frieze, worn, carved, limed, lancet, lights, rays, medallion, wheel, medals, petal, moon, quatre, cable, arabesque, band, flowers, scroll, beads):
        f()
        print(f.__name__)
