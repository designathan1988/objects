"""Pictures for the doors and windows of other lands, drawn here from nothing: tile painted with stems, flowers and leaves, its borders, and the small panes of old glass.
Usage: python3 tools/make_openings_textures.py      writes arabesque, arabesque_band, glass_flowers, glass_scroll, glass_beads into objects/textures
Every one closes on itself on all four sides. They carry their own colours: a material that uses one is #ffffff."""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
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


def arabesque():
    rng = np.random.default_rng(3)
    sh = Sheet("#23489a")
    stems(sh, 4, 4, 272, "#a9c9c6", "#132a63", 9, ["#ece6d4", "#e9e2cc", "#d9a64a"], ["#c48a2c", "#2f8f93"], ["#4fa5a4", "#cfa04a", "#8fb9b4", "#e6dfca"], 0.27, rng)
    more = lambda x, y: (sh.leaf(x - 46, y + 14, 104, 44, -0.5 + rng.random() * 6, ["#4fa5a4", "#cfa04a", "#e6dfca"][rng.integers(3)], "#132a63"), sh.flower(x, y, 40, 5, ["#ece6d4", "#d9a64a", "#ece6d4"][rng.integers(3)], "#2f8f93", "#132a63", rng.random() * 6))
    sown(sh, 5000, 62, more, rng)
    sown(sh, 6000, 34, lambda x, y: sh.flower(x, y, 21, 5, ["#cfd9d2", "#4fa5a4"][rng.integers(2)], "#d9a64a", "#132a63", rng.random() * 6), rng)
    save("arabesque", sh.im, sh.h, 5.0, 0.12, 0.35)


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


if __name__ == "__main__":
    for f in (arabesque, band, flowers, scroll, beads):
        f()
        print(f.__name__)
