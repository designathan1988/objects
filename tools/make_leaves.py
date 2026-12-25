"""Draws the leaf, frond and flower pictures of the trees into objects/textures (card_<name>.png), from nothing but numbers.
Usage: python tools/make_leaves.py [name ...] (only these)
Their names begin with crown_, so that no other family's picture is touched.
As every card: neutral grey whose mean is 0.5 in linear light, the outline in the alpha, the foot at the bottom centre. The masses and the gaps are
drawn wide on purpose: they must outlive the small pictures that a tree is drawn with from afar."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "objects", "textures")
FINE = 3  # drawn so many times larger, then made smaller
lin = lambda s: np.where(s <= 0.04045, s / 12.92, ((s + 0.055) / 1.055) ** 2.4)
srgb = lambda l: np.where(l <= 0.0031308, l * 12.92, 1.055 * np.clip(l, 0, None) ** (1 / 2.4) - 0.055)
way = lambda a: np.array([np.sin(a), np.cos(a)])  # 0 points up, positive to the right
ALONG = np.linspace(0, 1, 9)
oval = lambda q: np.sin(np.pi * q ** 0.8)
lance = lambda q: np.sin(np.pi * np.clip(q, 0, 1) ** 0.62) ** 0.9
lobed = lambda q: np.sin(np.pi * q ** 1.15) * (0.74 + 0.30 * np.cos(q * 6.2832 * 3.5))


class Picture:
    """A sheet of size `w` x `h` (pixels); places are shares of its width, from the bottom left corner, y up."""

    def __init__(self, name, w=512, h=512, seed=5):
        self.name, self.w, self.h, self.chance = name, w, h, np.random.default_rng(seed)
        self.im = Image.new("RGBA", (w * FINE, h * FINE), (150, 150, 150, 0))
        self.d = ImageDraw.Draw(self.im)

    def at(self, p):
        k = self.w * FINE
        return float(np.clip(p[0], 0.003, 0.997)) * k, self.h * FINE - float(np.clip(p[1], 0, self.h / self.w - 0.003)) * k

    def tone(self, f):
        return (int(255 * float(srgb(np.float64(min(1.0, 0.5 * f))))),) * 3 + (255,)

    def some(self, low, high):
        return low + (high - low) * self.chance.random()

    def line(self, points, thick, f):
        """A twig that thins out towards its end."""
        points = [np.asarray(p, float) for p in points]
        for k in range(len(points) - 1):
            wide = max(1.6, thick * (1 - 0.65 * k / max(1, len(points) - 1)) * self.w * FINE)
            a, b = self.at(points[k]), self.at(points[k + 1])
            self.d.line([a, b], fill=self.tone(f), width=int(wide))
            self.d.ellipse([b[0] - wide / 2, b[1] - wide / 2, b[0] + wide / 2, b[1] + wide / 2], fill=self.tone(f))

    def leaf(self, foot, a, long, wide, f, shape=oval, hook=0.0, steps=ALONG, shade=0.4, rib=True):
        """One leaf from its foot along `a`: its shadow, two halves that the light takes differently, and its rib. `hook` bends it."""
        axis, side = way(a), way(a + np.pi / 2)
        spine = [np.asarray(foot) + axis * long * q + side * hook * long * q * q for q in steps]
        edge = lambda g, grow=1.0: [c + side * wide * grow * shape(q) * g / 2 for c, q in zip(spine, steps)]
        if shade:
            low = np.array([0.005, -0.008])
            self.d.polygon([self.at(p + low) for p in edge(1, 1.16) + edge(-1, 1.16)[::-1]], fill=self.tone(f * shade))
        lit = 1 + 0.24 * float(side @ np.array([-0.5, 0.86]))
        self.d.polygon([self.at(p) for p in edge(1) + spine[::-1]], fill=self.tone(f * lit))
        self.d.polygon([self.at(p) for p in edge(-1) + spine[::-1]], fill=self.tone(f * (2 - lit)))
        if rib:
            self.d.line([self.at(p) for p in spine[:-1]], fill=self.tone(f * 1.25), width=max(1, int(self.w * FINE * 0.0022)))

    def save(self):
        a = np.asarray(self.im.resize((self.w, self.h), Image.LANCZOS), np.float64) / 255
        c, solid = lin(a[..., 0]), a[..., 3]
        c = np.clip(c * 0.5 / ((c * solid).sum() / solid.sum()), 0, 1)
        grey = np.where(solid > 0, srgb(c), srgb(np.float64(0.32)))
        Image.fromarray(np.uint8(np.dstack([grey] * 3 + [solid]) * 255 + 0.5), "RGBA").save(os.path.join(OUT, f"card_{self.name}.png"), optimize=True)
        print(f"card_{self.name} covers {(solid > 0.5).mean():.2f}, mean {(c * solid).sum() / solid.sum():.2f}")


def curve(foot, a, long, bend, steps=6):
    """Points along a twig that leaves `foot` in the direction `a` and turns by `bend`."""
    out, step = [np.asarray(foot, float)], long / steps
    for k in range(steps):
        out.append(out[-1] + way(a + bend * (k + 0.5) / steps) * step)
    return out


def scattered(p, many, apart, wide=0.40, high=(0.16, 0.86)):
    """Places over a card that keep their distance and leave the corners free, the farthest from the foot first."""
    out = []
    for _ in range(4000):
        c = np.array([0.5 + p.some(-1, 1) * wide, p.some(*high)])
        if abs(c[0] - 0.5) < wide * np.sin(np.pi * min(1, 0.22 + 0.66 * c[1])) ** 0.6 and all(np.hypot(*(c - o)) > apart for o in out):
            out.append(c)
        if len(out) == many:
            break
    return sorted(out, key=lambda c: -np.hypot(c[0] - 0.5, c[1]))


def forked(p, ends, thick=0.013, f=0.5):
    """The twigs that carry what stands at `ends`: they leave one stem one after another."""
    p.line([(0.5, 0), (0.5, 0.22), (0.5 + 0.02, 0.45)], thick, f)
    for c in ends:
        root = np.array([0.5, min(0.42, 0.10 + 0.42 * c[1] * p.some(0.5, 0.9))])
        p.line([root, (root + c) / 2 + np.array([0, 0.03]), c], thick * 0.6, f)


def bough(name, long, wide, shape=oval, knots=9, apart=0.215, size=0.155, leaves=40, hook=0.16, seed=5):
    """A forked branch end: knots of leaves with the sky between them, each dark inside and below and light above. The knots are what is still seen
    from afar, so that one card never looks like one leaf."""
    p = Picture(name, seed=seed)
    ends = scattered(p, knots, apart)
    forked(p, ends)
    for c in ends:
        own, r, out = p.some(0.72, 1.28), size * p.some(0.72, 1.35), np.arctan2(c[0] - 0.5, c[1] - 0.12)
        long_way, squeeze = way(p.some(0, np.pi)), p.some(0.45, 0.9)  # no knot is round: a round one looks like one leaf from afar
        for k in range(leaves):
            t = k / leaves  # the outer ring first, the light ones in the middle last
            a = p.some(-np.pi, np.pi)
            ahead = a * 0.75 + out * 0.4 + p.some(-0.5, 0.5)
            off = way(a) * r * (0.95 - 0.9 * t) * p.some(0.5, 1.05)
            foot = c + off * squeeze + long_way * (off @ long_way) * (1 / squeeze - squeeze) * 0.8 - way(ahead) * long * 0.4
            above = 0.5 + 0.5 * np.clip((foot[1] - c[1]) / r, -1, 1)
            f = own * (0.30 + 0.75 * t + 0.62 * above * (0.35 + 0.65 * t)) * p.some(0.58, 1.42)
            p.leaf(foot, ahead, long * p.some(0.72, 1.12), wide * p.some(0.72, 1.1), f, shape, p.some(-hook, hook))
    p.save()


def feathers(name, seed=9, many=16):
    """Fine leaves twice divided, each a small feather that arches off the twig: jacarandá, sibipiruna, flamboyant."""
    p = Picture(name, seed=seed)
    ends = scattered(p, many, 0.145, 0.36, (0.14, 0.74))
    forked(p, ends)
    for c in ends:
        for layer in range(3):
            f = p.some(0.8, 1.25) * (0.45, 0.85, 1.5)[layer]
            a = np.arctan2(c[0] - 0.5, 0.30) * 1.1 + (layer - 1) * p.some(0.45, 0.95) + p.some(-0.3, 0.3)
            line = curve(c, a, p.some(0.17, 0.24), 0.5 * np.sign(a), 12)
            p.line(line, 0.004, f)
            for k in range(1, 13):
                ahead, q = np.arctan2(*(line[k] - line[k - 1])), k / 12
                small = 0.058 * np.sin(np.pi * min(1, 0.16 + 0.80 * q)) ** 0.7
                for sg in (-1, 1):
                    p.leaf(line[k], ahead + sg * p.some(0.9, 1.2), small, 0.0135, f * p.some(0.85, 1.15), lance, -sg * 0.18, shade=0.45, rib=False)
    p.save()


def petals(p, c, r, f, many=5, heart=True):
    """An open flower seen from its front, a little on the side."""
    turn, flat = p.some(0, 6.28), p.some(0.62, 1.0)
    lean = p.some(0, np.pi)
    squeeze = lambda v: (v @ way(lean)) * flat * way(lean) + (v @ way(lean + np.pi / 2)) * way(lean + np.pi / 2)
    for grow, g, low in ((1.12, f * 0.42, np.array([0.004, -0.007])), (1.0, f, 0)):
        for k in range(many):
            a = turn + k * 2 * np.pi / many
            tip = [c + low + squeeze(way(a + e * 0.62) * r * grow * s) for e, s in ((-0.25, 0.1), (-0.95, 0.62), (-0.8, 0.92), (-0.3, 1.0), (0, 0.93), (0.3, 1.0), (0.8, 0.92), (0.95, 0.62), (0.25, 0.1))]
            p.d.polygon([p.at(q) for q in tip], fill=p.tone(g * (0.84 + 0.32 * (0.5 + 0.5 * np.cos(a + 0.5)))))
    if heart:
        x, y = p.at(c)
        e = r * 0.17 * p.w * FINE
        p.d.ellipse([x - e, y - e, x + e, y + e], fill=p.tone(f * 0.55))


def blossom(name, heads, r, many, spread, seed=3):
    """Flowers in round heads at the ends of the twigs, thick enough to hide the leaves."""
    p = Picture(name, seed=seed)
    where = []
    for k in range(400):
        a, s = p.some(0, 6.283), 0.40 * np.sqrt(p.chance.random())
        c = np.array([0.5, 0.52]) + way(a) * s * np.array([1.02, 1.02])
        if all(np.hypot(*(c - o)) > spread * 1.18 for o in where):
            where.append(c)
        if len(where) == heads:
            break
    for c in where:
        p.line([(0.5, 0.0), (0.5 + (c[0] - 0.5) * 0.35, c[1] * 0.5), c], 0.008, 0.55)
    for c in sorted(where, key=lambda c: -c[1]):
        for k in range(many):
            t = k / many
            a, s = p.some(0, 6.283), spread * np.sqrt(p.chance.random()) * (1.05 - 0.35 * t)
            petals(p, c + way(a) * s, r * p.some(0.8, 1.15), (0.5 + 0.95 * t) * p.some(0.88, 1.12) * (0.88 + 0.25 * np.cos(a)))
    p.save()


def panicles(name, seed=4):
    """Loose cones of small flowers, each at the end of its own twig: sibipiruna, jacarandá."""
    p = Picture(name, seed=seed)
    ends = scattered(p, 13, 0.165, 0.38, (0.10, 0.76))
    forked(p, ends)
    for c in ends:
        a, size, own = np.arctan2(c[0] - 0.5, c[1] + 0.25) * 1.1 + p.some(-0.45, 0.45), p.some(0.17, 0.25), p.some(0.75, 1.25)
        line = curve(c, a, size, p.some(-0.4, 0.4), 10)
        p.line(line, 0.005, 0.6)
        for k in range(75):
            q = p.chance.random() ** 0.8
            spot = line[min(9, int(q * 10))] + way(a + np.pi / 2) * p.some(-1, 1) * 0.062 * (1.06 - q) ** 0.8
            petals(p, spot, 0.019 * (1.2 - 0.4 * q), own * (0.45 + 1.05 * k / 75) * p.some(0.75, 1.25), heart=False)
    p.save()


def fronds(names, seed=6):
    """A long feather leaf in three lengths, foot, middle and tip, so that three cards can carry its arch."""
    for part, name in enumerate(names):
        p = Picture(name, 256, 512, seed + part)
        for f, off in ((0.5, 0.45), (1.25, 0.0)):
            for k in range(-7, 30):
                q = (part + (k + off) / 29) / 3  # along the whole leaf
                y = (k + off) / 29 * 2
                if not 0.05 < q < 0.995 or (part == 0 and y < 0.30) or (part > 0 and y < -0.4):
                    continue
                grow = min(1, 0.35 + (q - 0.05) * 5.0) * min(1, 0.30 + (1 - q) * 2.6)
                for sg in (-1, 1):
                    a = (1.05 - 0.55 * q) + p.some(-0.10, 0.10)
                    p.leaf((0.5, y), sg * a, 0.60 * grow * p.some(0.70, 1.08), 0.050, f * p.some(0.78, 1.2), lance, sg * p.some(-0.10, 0.05), shade=0.45)
        thick = (0.050, 0.030, 0.016)
        top = 1.98 if part < 2 else 1.7
        p.d.polygon([p.at(q) for q in ((0.5 - thick[part] / 2, 0), (0.5 + thick[part] / 2, 0), (0.5 + (thick + (0.004,))[part + 1] / 2, top), (0.5 - (thick + (0.004,))[part + 1] / 2, top))], fill=p.tone(1.5))
        p.save()


def fan(name, blades=34, seed=7):
    """A palm leaf shaped as a hand."""
    p = Picture(name, seed=seed)
    heart = np.array([0.5, 0.40])
    p.line([(0.5, 0), heart], 0.018, 1.1)
    for k in sorted(range(blades), key=lambda k: -abs(k - blades / 2 + 0.5)):
        a = ((k + 0.5) / blades * 2 - 1) * 2.45
        size = 0.55 * (1 - 0.12 * abs(a)) * p.some(0.94, 1.04)
        size = min(size, 0.49 / max(0.05, abs(np.sin(a))), 0.585 / max(0.05, np.cos(a)) if np.cos(a) > 0 else 1, 0.38 / max(0.05, -np.cos(a)) if np.cos(a) < 0 else 1)
        p.leaf(heart, a, size, 0.088, (0.85 + 0.35 * (k % 2)) * p.some(0.88, 1.12), lambda q: np.clip(q * 1.75, 0, 1) * np.clip((1 - q) * 2.4, 0, 1) ** 0.85, p.some(-0.05, 0.05), shade=0.5)
    p.save()


def needles(name, twigs, size, long, thin, seed=8, fanned=1.35, stout=0.0):
    """Shoots clad in needles: pines (long and thin) and araucária (short, stout, thick on the shoot)."""
    p = Picture(name, seed=seed)
    p.line([(0.5, 0), (0.5, 0.5)], 0.014, 0.6)
    for f, share in ((0.42, 1.0), (0.85, 0.8), (1.5, 0.62)):
        for t in range(twigs):
            a = ((t + p.some(0.2, 0.8)) / twigs * 2 - 1) * fanned
            foot = np.array([0.5 + 0.06 * np.sin(a), 0.03 + 0.42 * p.chance.random()])
            far = min(p.some(0.8, 1.05) * size, (0.485 - long * 0.55) / max(0.12, abs(np.sin(a))), (0.985 - long * 0.7 - foot[1]) / max(0.12, np.cos(a)))
            line = curve(foot, a, far, -a * 0.25, 10)
            p.line(line, 0.010 + stout, f * 0.7)
            for k in range(int(far / 0.0105)):
                q = p.chance.random()
                j = min(9, int(q * 10))
                c, ahead = line[j] + (line[j + 1] - line[j]) * (q * 10 - j), np.arctan2(*(line[j + 1] - line[j]))
                for sg in (-1, 1):
                    p.leaf(c, ahead + sg * p.some(0.25, 0.95), long * p.some(0.7, 1.1) * share ** 0.3, thin, f * p.some(0.75, 1.25), lance, steps=np.linspace(0, 1, 4), shade=0.5, rib=False)
            p.leaf(line[-1], np.arctan2(*(line[-1] - line[-2])), long * 0.9, thin * 1.5, f * 1.1, lance, shade=0, rib=False)
    p.save()


def plume(name, seed=12):
    """Upright spires of scale leaves, ragged at the top: cypress, thuja."""
    p = Picture(name, seed=seed)
    for f, many, r0 in ((0.38, 9, 0.066), (0.85, 9, 0.058), (1.55, 8, 0.050)):
        for t in range(many):
            x = (t + p.some(0.1, 0.9)) / many * 2 - 1
            foot = np.array([0.5 + x * 0.30, p.some(0.02, 0.34)])
            line = curve(foot, x * 0.30 + p.some(-0.10, 0.10), (0.97 - foot[1]) * p.some(0.62, 1.0) * (1 - 0.30 * abs(x)), -x * 0.3, 22)
            for k in range(1, 23):
                ahead, r = np.arctan2(*(line[k] - line[k - 1])), r0 * (1.06 - k / 23) ** 0.8
                for sg in (-1, 1):
                    p.leaf(line[k - 1], ahead + sg * p.some(0.35, 0.8), r * 1.5, 0.022, f * p.some(0.75, 1.25), oval, shade=0.5, rib=False, steps=np.linspace(0, 1, 5))
    p.save()


def strands(name, long, wide, many, every, seed=13, spread=0.40):
    """Twigs that hang, leaves one after another: willow. The foot is where they hang from."""
    p, tall = Picture(name, 256, 1024, seed), 4
    for f in (0.5, 0.9, 1.45):
        for t in range(many):
            x, size = ((t + p.some(0.1, 0.9)) / many * 2 - 1) * spread, tall * p.some(0.68, 0.97)
            put = lambda q: np.array([0.5 + x * min(1, 0.25 + q * 1.8) + 0.035 * np.sin(q * 5 + t * 2.1 + f * 3), size * q])
            line = [put(q) for q in np.linspace(0, 1, 16)]
            p.line(line, 0.012, f * 0.75)
            steps = int(size / every)
            for k in range(1, steps + 1):
                q, sg = k / steps, 1 if k % 2 else -1
                p.leaf(put(q), sg * p.some(0.25, 0.75) if k < steps else 0, long * p.some(0.75, 1.1) * (1 - 0.3 * q), wide * p.some(0.8, 1.1), f * p.some(0.8, 1.2), lance, -sg * 0.12, shade=0.45)
    p.save()


def twigs(name, seed=15):
    """The bare end of a branch, forked again and again."""
    p = Picture(name, seed=seed)

    def grow(foot, a, size, thick, depth):
        line = curve(foot, a, size, p.some(-0.5, 0.5), 5)
        p.line(line, thick, 0.75 + 0.2 * depth * p.some(0.6, 1.2))
        if depth < 3:
            for k in range(2 if depth else 6):
                sg = 1 if k % 2 else -1
                q = 5 if (depth and k == 0) else 1 + (k * 4) // 6 if not depth else 3
                grow(line[q], a + sg * p.some(0.32, 0.72), size * p.some(0.52, 0.74), thick * 0.72, depth + 1)
    grow((0.5, 0.0), 0.0, 0.46, 0.026, 0)
    p.save()


DRAWN = {
    "crown_bough": lambda n: bough(n, 0.082, 0.047, knots=10, apart=0.19, leaves=48),
    "crown_oakleaf": lambda n: bough(n, 0.110, 0.072, lobed, knots=10, apart=0.19, leaves=36, seed=21),
    "crown_mango": lambda n: bough(n, 0.19, 0.040, lance, knots=8, apart=0.23, leaves=40, size=0.13, seed=17),
    "crown_smallleaf": lambda n: bough(n, 0.066, 0.041, knots=11, apart=0.19, size=0.135, leaves=54, seed=31),
    "crown_canopy": lambda n: bough(n, 0.048, 0.031, knots=15, apart=0.165, size=0.118, leaves=74, seed=41),
    "crown_feather": feathers,
    "crown_blossom": lambda n: blossom(n, 10, 0.036, 62, 0.120),
    "crown_bloom": lambda n: blossom(n, 15, 0.040, 20, 0.082, seed=19),
    "crown_panicle": panicles,
    "crown_frond_a": lambda n: fronds(("crown_frond_a", "crown_frond_b", "crown_frond_c")),
    "crown_fan": fan,
    "crown_needle": lambda n: needles(n, 7, 0.62, 0.085, 0.0075),
    "crown_monkey": lambda n: needles(n, 11, 0.70, 0.058, 0.017, seed=10, fanned=1.5, stout=0.012),
    "crown_plume": plume,
    "crown_willow": lambda n: strands(n, 0.36, 0.055, 5, 0.12),
    "crown_gum": lambda n: bough(n, 0.17, 0.027, lance, knots=9, apart=0.21, leaves=38, size=0.12, hook=0.30, seed=14),
    "crown_twig": twigs,
}
if __name__ == "__main__":
    only = sys.argv[1:]
    for name, draw in DRAWN.items():
        if not only or name in only:
            draw(name)
