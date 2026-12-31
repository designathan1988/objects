"""Draws the leaf, frond and flower pictures of the trees into objects/textures (card_<name>.png), from nothing but numbers.
Usage: python tools/make_leaves.py [name ...] (only these)
Their names begin with crown_, so that no other family's picture is touched.
As every card: neutral grey whose mean is 0.5 in linear light, the outline in the alpha, the foot at the bottom centre. The masses and the gaps are
drawn wide on purpose: they must outlive the small pictures that a tree is drawn with from afar."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import leaf_photos

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "objects", "textures")
FINE = 3  # drawn so many times larger, then made smaller
lin = lambda s: np.where(s <= 0.04045, s / 12.92, ((s + 0.055) / 1.055) ** 2.4)
srgb = lambda l: np.where(l <= 0.0031308, l * 12.92, 1.055 * np.clip(l, 0, None) ** (1 / 2.4) - 0.055)
way = lambda a: np.array([np.sin(a), np.cos(a)])  # 0 points up, positive to the right
ALONG = np.linspace(0, 1, 9)
oval = lambda q: np.sin(np.pi * q ** 0.8)
lance = lambda q: np.sin(np.pi * np.clip(q, 0, 1) ** 0.62) ** 0.9
ginkgo = lambda q: np.where(q < 0.36, 0.045, np.clip((q - 0.34) / 0.44, 0, 1) ** 1.1) * np.clip((1.02 - q) / 0.10, 0, 1) ** 0.5  # a thin stalk and a fan
lobed = lambda q: np.sin(np.pi * q ** 1.15) * (0.74 + 0.30 * np.cos(q * 6.2832 * 3.5))


class Picture:
    """A sheet of size `w` x `h` (pixels); places are shares of its width, from the bottom left corner, y up."""

    def __init__(self, name, w=512, h=512, seed=5):
        self.name, self.w, self.h, self.chance = name, w, h, np.random.default_rng(seed)
        self.im = Image.new("RGBA", (w * FINE, h * FINE), (150, 150, 150, 0))
        self.d = ImageDraw.Draw(self.im)
        self.which = np.random.default_rng(seed + 900)  # which photograph a leaf is taken from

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
        kind = shape if isinstance(shape, str) else {id(oval): "small", id(lance): "lance", id(lobed): "lobed"}.get(id(shape))
        if kind and long * self.w * FINE > 10:
            return self.photo(kind, foot, a, long, wide, f, hook, shade)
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

    def photo(self, kind, foot, a, long, wide, f, hook, shade):
        """A photographed leaf in place of a drawn one; what lies under it is in its shadow."""
        k = self.w * FINE
        got = leaf_photos.one(kind, self.which, long * k, wide * k * 1.12, np.degrees(a), hook)
        if got is None:
            return
        light, cover, (fx, fy) = got
        x, y = self.at(foot)
        off = int(0.007 * k)
        pad = 2 * off
        x0, y0 = int(x) - fx - pad, int(y) - fy - pad
        grown = np.pad(cover, pad)
        X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(self.im.width, x0 + grown.shape[1]), min(self.im.height, y0 + grown.shape[0])
        if X1 <= X0 or Y1 <= Y0:
            return
        part = np.s_[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
        under = np.asarray(self.im.crop((X0, Y0, X1, Y1)), np.float32) / 255
        c, solid = lin(under[..., 0]), under[..., 3]
        if shade:
            dark = np.asarray(Image.fromarray(np.uint8(np.roll(grown, (off, -off // 2), (0, 1)) * 255)).filter(ImageFilter.GaussianBlur(off * 0.6)), np.float32)[part] / 255
            c = c * (1 - min(0.9, 1.2 - shade) * dark)
        cover, light = grown[part], np.pad(light, pad, mode="edge")[part]
        lit = 1 + 0.16 * float(way(a + np.pi / 2) @ np.array([-0.5, 0.86]))
        c = c * (1 - cover) + np.clip(0.5 * f * lit * light, 0, 1) * cover
        out = np.dstack([srgb(c)] * 3 + [solid + (1 - solid) * cover])
        self.im.paste(Image.fromarray(np.uint8(np.clip(out, 0, 1) * 255 + 0.5), "RGBA"), (X0, Y0))

    def twig(self, kind, foot, a, long, f, shade=0.45, bend=0.0):
        """A photographed twig, as wide for its length as it grew."""
        self.photo(kind, foot, a, long, long * float(np.mean([leaf_photos.slim(kind, k) for k in range(len(leaf_photos.PIECES[kind]))])), f, bend, shade)

    def save(self, mean=0.5):
        a = np.asarray(self.im.resize((self.w, self.h), Image.LANCZOS), np.float64) / 255
        c, solid = lin(a[..., 0]), a[..., 3]
        c = np.clip(c * mean / ((c * solid).sum() / solid.sum()), 0, 1)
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


def spray(name, long, wide, shape=oval, *, arms=11, twigs=5, every=0.03, angle=0.85, ahead=0.8, hook=0.16, droop=0.0, seed=5, bend=0.5):
    """A branch end as it grows: a stem, arms that leave it on both sides, twigs on the arms, and leaves one after another along every twig. No
    leaf hides more than its neighbour's half and the sky is seen between the twigs; what lies behind is dark, what lies in front is light."""
    p = Picture(name, seed=seed)
    stem = curve((0.5, 0), p.some(-0.06, 0.06), 0.80, p.some(-0.2, 0.2), 12)
    p.line(stem, 0.012, 0.45)
    lines = [(stem[7:], 1.1)]
    for k in range(arms):
        q, sg = (k + 0.6) / arms, 1 if k % 2 else -1
        root = stem[min(11, int(1 + q * 11))]
        size = 0.44 * np.sin(np.pi * (0.20 + 0.72 * q)) ** 0.8 * p.some(0.8, 1.12) + 0.06
        a = sg * angle * (1.25 - 0.55 * q) * p.some(0.8, 1.15)
        arm = curve(root, a, size, -a * bend + droop * sg, 8)
        p.line(arm, 0.007, 0.5)
        lines.append((arm[2:], p.some(0.6, 1.35)))
        for j in range(twigs):
            r, s = (j + p.some(0.3, 0.9)) / twigs, 1 if j % 2 else -1
            foot, way_ = arm[min(7, int(1 + r * 7))], np.arctan2(*(arm[-1] - arm[0]))
            twig = curve(foot, way_ + s * p.some(0.55, 1.0), size * p.some(0.26, 0.48), -s * 0.35, 5)
            p.line(twig, 0.004, 0.5)
            lines.append((twig, p.some(0.5, 1.5)))
    leaves = []
    for line, own in lines:
        run = np.cumsum([0] + [np.hypot(*(b - a)) for a, b in zip(line, line[1:])])
        many = max(2, int(run[-1] / every))
        for k in range(many + 1):
            at = min(len(line) - 2, int(np.searchsorted(run, k / many * run[-1], "right")) - 1)
            part = (k / many * run[-1] - run[at]) / max(1e-6, run[at + 1] - run[at])
            c, a = line[at] + (line[at + 1] - line[at]) * part, np.arctan2(*(line[at + 1] - line[at]))
            sg = 0 if k == many else 1 if k % 2 else -1
            leaves.append((0.12 + 0.95 * own * p.some(0.45, 1.5), c, a + sg * ahead * p.some(0.7, 1.3), long * p.some(0.72, 1.12) * (0.75 + 0.25 * (k < many * 0.8))))
    for f, c, a, size in sorted(leaves, key=lambda v: v[0]):
        end = c + way(a) * size  # none is cut off at the edge of the card
        if 0.01 < end[0] < 0.99 and 0.0 < end[1] < 0.99:
            p.leaf(c, a, size, wide * p.some(0.75, 1.1), f, shape, p.some(-hook, hook), shade=0.45)
    p.save()


def mass(name, long, wide, shape=oval, *, clumps=13, each=22, size=0.105, fan=2.3, hook=0.2, hang=0.0, seed=5, mean=0.5):
    """A whole bough: clumps of small leaves at the ends of fine twigs, strewn over the card without a middle or a side that matches the other, the
    sky between them, each clump light above and dark below. `long`, `wide`: a leaf's true size over the card's; `hang`: how far the
    leaves point to the ground instead of outwards. `mean`: its tone; what stands inside
    a crown is drawn dark."""
    p = Picture(name, seed=seed)
    r, ends = p.chance, []
    for _ in range(9000):  # a ragged field: four overlapping rounds, none in the middle
        k = r.integers(4)
        c = np.array([(0.24, 0.68), (0.74, 0.76), (0.58, 0.40), (0.38, 0.20)][k]) + way(p.some(0, 6.283)) * np.sqrt(r.random()) * (0.21, 0.20, 0.27, 0.17)[k]
        if 0.06 < c[0] < 0.94 and 0.06 < c[1] < 0.94 and all(np.hypot(*(c - o)) > size * p.some(1.05, 1.7) for o in ends):
            ends.append(c)
        if len(ends) == clumps:
            break
    hub = np.array([[0.40, 0.42], [0.60, 0.50], [0.50, 0.24]])
    for h in hub:
        p.line([(0.5, 0.0), (0.5, 0.12), h], 0.009, 0.40)
    leaves = []
    for c in ends:
        h = hub[np.argmin(np.hypot(*(hub - c).T))]
        p.line([h, (h + c) / 2 + np.array([p.some(-0.03, 0.03), 0.02]), c], 0.005, 0.42)
        own, out, flat = p.some(0.62, 1.32), np.arctan2(*(c - h)), p.some(0.55, 0.85)
        for k in range(each):
            q = k / each  # the outermost and lowest first
            a = p.some(-np.pi, np.pi)
            off = way(a) * size * np.sqrt(1 - 0.9 * q) * p.some(0.35, 1.0) * np.array([1.0, flat])
            ahead = (1 - hang) * out + hang * np.pi * (1 if off[0] > 0 else -1) + fan * p.some(-0.5, 0.5) + 0.7 * (1 - hang) * np.sin(a - out)
            above = 0.5 + 0.5 * np.clip(off[1] / (size * flat), -1, 1)
            leaves.append((own * (0.30 + 0.55 * q + 0.65 * above) * p.some(0.5, 1.5), c + off, ahead, long * p.some(0.72, 1.12), wide * p.some(0.8, 1.1)))
    for f, foot, a, l, w in sorted(leaves, key=lambda v: v[0]):
        end = foot + way(a) * l
        if 0.01 < min(end) and max(end) < 0.99:
            p.leaf(foot, a, l, w, f, shape, p.some(-hook, hook), shade=0.38, rib=l > 0.07)
    p.save(mean)


def bough(name, long, wide, shape=oval, knots=9, apart=0.215, size=0.155, leaves=40, hook=0.16, seed=5):
    """A forked branch end of dense knots of leaves: what is clipped, or far away."""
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


def feathers(name, long=0.165, twigs=15, seed=9, mean=0.5):
    """A whole bough of leaves twice divided, at true size: one after another along fine twigs, each a rib with pairs of small feathers and the sky
    between them. `long`: a leaf's length over the card's. Jacarandá, sibipiruna, flamboyant."""
    p = Picture(name, seed=seed)
    ends = scattered(p, twigs, 0.95 * long, 0.40, (0.20, 0.90))
    hubs = np.array([[0.40, 0.36], [0.60, 0.46], [0.50, 0.16]])
    for h in hubs:
        p.line([(0.5, 0.0), (0.5, 0.10), h], 0.009, 0.40)
    leaves = []
    for c in ends:
        h, own = hubs[np.argmin(np.hypot(*(hubs - c).T))], p.some(0.6, 1.35)
        twig = [h * (1 - q) ** 2 + 2 * q * (1 - q) * ((h + c) / 2 + np.array([p.some(-0.05, 0.05), 0.03])) + c * q * q for q in np.linspace(0, 1, 13)]
        p.line(twig, 0.005, 0.42)
        for k in range(5, 13):
            ahead, sg = np.arctan2(*(twig[min(12, k + 1)] - twig[k - 1])), 1 if k % 2 else -1
            leaves.append((own * (0.45 + 0.08 * k) * p.some(0.6, 1.4), twig[k], ahead + (sg * p.some(0.65, 1.15) if k < 12 else 0), long * p.some(0.75, 1.12), sg))
    for f, foot, a, size, sg in sorted(leaves, key=lambda v: v[0]):
        rib = curve(foot, a, size, sg * p.some(0.0, 0.6), 10)
        if not (0.01 < rib[-1].min() and rib[-1].max() < 0.99):
            continue
        p.line(rib, 0.0032, f * 0.8)
        for k in range(2, 11):
            q, ahead = k / 10, np.arctan2(*(rib[k] - rib[k - 1]))
            small = 0.33 * size * np.sin(np.pi * (0.20 + 0.66 * q)) ** 0.8
            for s in (-1, 1) if k < 10 else (-0.45, 0.45):
                p.leaf(rib[k], ahead + s * p.some(0.95, 1.2), small * p.some(0.8, 1.1), 0.050 * size, f * p.some(0.7, 1.3), lambda w: np.clip(5 * w, 0, 1) * np.clip(4 * (1 - w), 0, 1) ** 0.6, -s * 0.15, shade=0, rib=False, steps=np.linspace(0, 1, 7))
    p.save(mean)


def petals(p, c, r, f, many=5, heart=True):
    """An open flower seen from its front, a little on the side: a photographed one."""
    if many == 5 and r * p.w * FINE > 9:
        return p.photo("five", c, p.some(0, 6.28), 2.1 * r, 2.1 * r * p.some(0.66, 1.0), f, 0, 0.5)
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


def blossom(name, heads=46, ball=0.046, r=0.0165, many=15, seed=3):
    """Round heads of trumpet flowers at the ends of bare twigs, the sky between them: ipê."""
    p = Picture(name, seed=seed)
    ends = scattered(p, heads, ball * 1.75, 0.45, (0.06, 0.94))
    forked(p, ends, 0.012, 0.28)
    for c in ends:
        own, size = p.some(0.75, 1.25), ball * p.some(0.72, 1.12)
        for k in range(many):
            q, a = k / many, p.some(0, 6.283)
            s = size * np.sqrt(1 - q) * p.some(0.75, 1.05)  # the rim first, what looks at us last
            petals(p, c + way(a) * s, r * p.some(0.85, 1.2), own * (0.42 + 1.15 * q + 0.30 * np.cos(a)) * p.some(0.8, 1.2))
    p.save()


def bloom(name, heads=30, r=0.0215, each=9, wide=0.052, seed=19):
    """Single open flowers, loose along the twigs: flamboyant, paineira, quaresmeira."""
    p = Picture(name, seed=seed)
    ends = scattered(p, heads, 0.115, 0.44, (0.07, 0.93))
    forked(p, ends, 0.010, 0.35)
    for c in ends:
        own = p.some(0.7, 1.3)
        for k in range(each):
            a, s = p.some(0, 6.283), wide * p.some(0.35, 1.25)
            petals(p, c + way(a) * s * np.array([1.2, 0.8]), r * p.some(0.8, 1.15), own * (0.5 + 1.0 * k / each) * p.some(0.8, 1.2))
    p.save()


def panicles(name, many=22, size=0.20, wide=0.044, r=0.0125, flowers=74, seed=4, upright=False):
    """Loose cones of small bells or stars, each at the end of its own twig: jacarandá (they nod), sibipiruna (`upright` spikes)."""
    p = Picture(name, seed=seed)
    ends = scattered(p, many, 0.120, 0.42, (0.05, 0.78))
    forked(p, ends, 0.010, 0.3)
    for c in ends:
        a = p.some(-0.25, 0.25) + (c[0] - 0.5) * (0.9 if upright else 2.4)
        long, own = size * p.some(0.75, 1.15), p.some(0.7, 1.3)
        line = curve(c, a, long, p.some(-0.3, 0.3), 10)
        p.line(line, 0.005, 0.4)
        for k in range(flowers):
            q = p.chance.random() ** 0.85
            spot = line[min(9, int(q * 10))] + way(a + np.pi / 2) * p.some(-1, 1) * wide * (1.08 - q) ** 0.7
            petals(p, spot, r * (1.2 - 0.45 * q), own * (0.40 + 1.1 * k / flowers) * p.some(0.7, 1.3), heart=False)
    p.save()


def fronds(names, seed=6, leaflets=27):
    """A long feather leaf in three lengths, foot, middle and tip, so that three cards can carry its arch: narrow leaflets with the sky between them."""
    for part, name in enumerate(names):
        p = Picture(name, 256, 512, seed + part)
        for f, off, share in ((0.45, 0.5, 0.80), (1.2, 0.0, 1.0)):
            for k in range(-6, leaflets + 1):
                q = (part + (k + off) / leaflets) / 3  # along the whole leaf
                y = (k + off) / leaflets * 2
                if not 0.05 < q < 0.995 or (part == 0 and y < 0.30) or (part > 0 and y < -0.4):
                    continue
                grow = min(1, 0.35 + (q - 0.05) * 5.0) * min(1, 0.34 + (1 - q) * 2.4)
                for sg in (-1, 1):
                    a = (1.02 - 0.62 * q) + p.some(-0.16, 0.16)
                    p.leaf((0.5, y), sg * a, 0.62 * share * grow * p.some(0.70, 1.08), 0.034, f * p.some(0.65, 1.35), lance, sg * p.some(-0.16, 0.10), shade=0.4)
        thick = (0.050, 0.030, 0.016)
        top = 1.98 if part < 2 else 1.7
        p.d.polygon([p.at(q) for q in ((0.5 - thick[part] / 2, 0), (0.5 + thick[part] / 2, 0), (0.5 + (thick + (0.004,))[part + 1] / 2, top), (0.5 - (thick + (0.004,))[part + 1] / 2, top))], fill=p.tone(1.5))
        p.save()


def frond(name, leaflets=58, *, long=0.62, thin=0.030, stiff=1.0, seed=6):
    """A feather leaf from its foot to its tip, for one net that arches: leaflets longest at a third of it, the lowest short, all pointing on towards the tip."""
    p, tall = Picture(name, 340, 1024, seed), 1024 / 340
    for f, off, share in ((0.42, 0.5, 0.86), (1.15, 0.0, 1.0)):
        for k in range(leaflets):
            q = 0.07 + 0.92 * (k + off) / leaflets
            grow = min(1, 0.40 + (q - 0.07) * 4.0) * (1 - max(0, q - 0.35) / 0.65) ** 0.62 * 0.98 + 0.05
            for sg in (-1, 1):
                a = (1.12 - 0.80 * q) * stiff + p.some(-0.10, 0.10)
                size = min(long * share * grow * p.some(0.86, 1.06), 0.49 / max(0.2, np.sin(a)), (tall * 0.995 - q * tall * 0.97) / max(0.25, np.cos(a)))
                p.leaf((0.5, q * tall * 0.97), sg * a, size, thin * (1.15 - 0.4 * q), f * p.some(0.70, 1.30), lance, sg * p.some(-0.05, 0.12), shade=0.4)
    p.d.polygon([p.at(q) for q in ((0.474, 0), (0.526, 0), (0.504, tall * 0.97), (0.496, tall * 0.97))], fill=p.tone(1.5))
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


def branch(name, kind, long, *, rows=9, fan=1.05, wide=0.46, hang=0.0, tips=None, seed=41, mean=0.5, layers=((0.42, 0.5, 1.0), (0.85, 0.0, 0.92), (1.45, 0.3, 0.72))):
    """The branch of a conifer seen from above: photographed twigs on both sides of its stem, longest at a third of its length, dark ones behind, light ones before. `hang`: how far they bow to
    the ground instead (a card that stands upright is seen as a curtain); `tips`: the kind of twig at its end."""
    p = Picture(name, seed=seed)
    p.line([(0.5, 0), (0.5, 0.45), (0.5, 0.88)], 0.016, 0.5)
    for f, off, share in layers:
        for k in reversed(range(rows)):
            q = (k + off + p.some(-0.15, 0.15)) / rows
            y = 0.04 + 0.80 * q
            room = wide * min(1, 0.45 + 2.4 * q) * (1 - 0.72 * max(0, q - 0.25) / 0.75)
            for sg in (-1, 1):
                a = fan * (1 - 0.55 * q) + p.some(-0.18, 0.18)
                size = min(long * p.some(0.85, 1.15), room / max(0.25, np.sin(a)), (0.96 - y) / max(0.3, np.cos(a))) * share
                p.twig(kind, (0.5 + sg * 0.004, y), sg * (a + hang), size, f * p.some(0.75, 1.25), bend=sg * p.some(-0.1, 0.12))
    for f, share in ((0.7, 1.0), (1.4, 0.8)):
        p.twig(tips or kind, (0.5, 0.95 - 0.30 * share), p.some(-0.1, 0.1), 0.30 * share, f)
    p.save(mean)


def tufts(name, kind, long, many, *, field=0.36, fan=2.6, seed=43, mean=0.5):
    """A cushion of photographed twigs that all look outwards from its middle, light above and dark below: the clumps of needles at the end of a pine's bough."""
    p = Picture(name, seed=seed)
    hub, r, made = np.array([0.5, 0.42]), p.chance, []
    p.line([(0.5, 0), (0.5, 0.2), hub], 0.012, 0.45)
    for k in range(many):
        a = np.pi * p.some(-1, 1)
        foot = hub + way(a) * field * np.sqrt(r.random()) * np.array([1.0, 0.8])
        out = np.arctan2(*(foot - hub + np.array([0, 0.10]))) + fan * p.some(-0.5, 0.5) * 0.5
        size = long * p.some(0.8, 1.15)
        end = foot + way(out) * size
        if 0.02 < min(end) and max(end) < 0.98:
            made.append((p.some(0.35, 1.1) + 1.1 * (foot[1] - 0.2), foot, out, size))
    for f, foot, a, l in sorted(made, key=lambda v: v[0]):
        p.line([hub, (hub + foot) / 2 + np.array([0, -0.02]), foot], 0.008, 0.35)
    for f, foot, a, l in sorted(made, key=lambda v: v[0]):
        p.twig(kind, foot, a, l, f)
    p.save(mean)


def compound(name, pairs=21, *, w=460, h=1024, wide=0.46, angle=1.12, seed=51, first=0.10):
    """A frond twice divided: photographed fern leaves as the leaflets of a greater one."""
    p = Picture(name, w, h, seed)
    tall = h / w
    p.line([(0.5, 0), (0.5, tall * 0.5), (0.5, tall * 0.97)], 0.016, 0.9)
    for f, off in ((0.5, 0.5), (1.2, 0.0)):
        for k in range(pairs):
            q = first + (0.95 - first) * (k + off) / pairs
            grow = min(1, 0.45 + 4.5 * (q - first)) * (1 - max(0, q - 0.28) / 0.72) ** 0.85 + 0.05
            for sg in (-1, 1):
                a = angle - 0.42 * q + p.some(-0.05, 0.05)
                size = min(wide * grow * p.some(0.92, 1.06) / max(0.3, np.sin(a)), 0.485 / max(0.3, np.sin(a)))
                p.twig("frond", (0.5, q * tall), sg * a, size, f * p.some(0.8, 1.2), bend=-sg * 0.10)
    p.twig("frond", (0.5, 0.90 * tall), 0, 0.095 * tall, 1.2)
    p.save()


def whole(name, of):
    """The three pieces of a long leaf put end to end again."""
    parts = [Image.open(os.path.join(OUT, f"card_{of}_{k}.png")).convert("RGBA") for k in (3, 2, 1)]
    out = Image.new("RGBA", (parts[0].width, sum(q.height for q in parts)))
    y = 0
    for q in parts:
        out.paste(q, (0, y)); y += q.height
    out.resize((round(1024 * out.width / out.height), 1024), Image.LANCZOS).save(os.path.join(OUT, f"card_{name}.png"), optimize=True)
    print(f"card_{name}")


def one_leaf(name, kind, which, w=512, h=1024):
    """One photographed leaf as it is."""
    p = Picture(name, w, h, 61)
    light, cover = leaf_photos.piece(kind, which)
    tall = h / w
    p.line([(0.5, 0), (0.5, 0.08 * tall)], 0.020, 1.2)
    got = leaf_photos.one(kind, p.which, 0.965 * tall * p.w * FINE, 0.94 * p.w * FINE, 0, 0, which=which)
    c, a, (fx, fy) = got
    x, y = p.at((0.5, 0.02 * tall))
    im = Image.fromarray(np.uint8(np.dstack([srgb(np.clip(0.5 * c, 0, 1))] * 3 + [a]) * 255 + 0.5), "RGBA")
    p.im.alpha_composite(im.crop((max(0, fx - int(x)), max(0, fy - int(y)), im.width, im.height)), (max(0, int(x) - fx), max(0, int(y) - fy)))
    p.save()


def open_flower(name, seed=63):
    """A broad flower of five petals that overlap (a photographed one, drawn large), with the long stamen of a hibiscus."""
    p = Picture(name, seed=seed)
    for f, turn, s in ((0.75, 0.63, 0.90), (1.05, 0.0, 0.88)):
        p.photo("five", (0.5, 0.5), turn, s, s, f, 0, 0.6)
    for k in range(10):
        a = 0.45 + p.some(-0.02, 0.02)
        c = np.array([0.5, 0.5]) + way(a) * 0.026 * k
        x, y = p.at(c); e = (0.017 - 0.0007 * k) * p.w * FINE
        p.d.ellipse([x - e, y - e, x + e, y + e], fill=p.tone(1.7))
    for k in range(34):
        c = np.array([0.5, 0.5]) + way(0.45 + p.some(-0.22, 0.22)) * p.some(0.15, 0.31)
        x, y = p.at(c); e = p.some(0.006, 0.011) * p.w * FINE
        p.d.ellipse([x - e, y - e, x + e, y + e], fill=p.tone(p.some(1.5, 2.0)))
    p.save()


def one_daisy(name, heart=False):
    """One photographed daisy, or its heart alone, which takes a colour of its own."""
    p = Picture(name, 256, 256, 65)
    if not heart:
        p.photo("ray", (0.5, 0.5), 0.3, 0.94, 0.94, 1.0, 0, 0)
    else:
        for k in range(150):
            q = np.sqrt((150 - k) / 150)
            c = np.array([0.5, 0.5]) + way(k * 2.39996) * 0.135 * q
            x, y = p.at(c); e = 0.020 * p.w * FINE
            p.d.ellipse([x - e, y - e, x + e, y + e], fill=p.tone(p.some(0.7, 1.4) * (1.25 - 0.5 * q)))
    p.save()


def thorns(name, many=12, w=128, h=1024, seed=67):
    """What stands along the rib of a cactus: a small cushion of wool, and stiff thorns that spread from it to all sides, one over the other."""
    p = Picture(name, w, h, seed)
    tall = h / w
    for k in range(many):
        c = np.array([0.5, tall * (k + 0.5) / many])
        for j in range(22):
            a, long = p.some(0, 6.283), p.some(0.20, 0.47)
            tip = c + way(a) * long * np.array([1.0, 0.9])
            p.d.line([p.at(c), p.at(tip)], fill=p.tone(p.some(0.7, 1.5)), width=max(3, int(0.022 * w * FINE)))
        for j in range(4):
            a = np.pi * j / 2 + p.some(-0.3, 0.3)
            p.d.line([p.at(c), p.at(c + way(a) * p.some(0.36, 0.48))], fill=p.tone(1.7), width=max(4, int(0.034 * w * FINE)))
        x, y = p.at(c); e = 0.075 * w * FINE
        p.d.ellipse([x - e, y - e, x + e, y + e], fill=p.tone(1.1))
    p.save()


def saw(name, w=512, h=1024, teeth=17, seed=69):
    """The teeth along both edges of an agave leaf, and the thorn at its tip; between them nothing."""
    p = Picture(name, w, h, seed)
    tall = h / w
    half = lambda q: 0.445 * np.interp(q, [0, 0.12, 0.35, 0.55, 0.80, 0.97, 1], [0.66, 0.68, 0.90, 1.0, 0.66, 0.05, 0.0])
    for sg in (-1, 1):
        edge = [(0.5 + sg * half(q), q * tall) for q in np.linspace(0.02, 0.97, 60)]
        p.d.line([p.at(q) for q in edge], fill=p.tone(0.7), width=int(0.008 * w * FINE))
        for k in range(teeth):
            q = 0.10 + 0.82 * k / teeth
            x, y = 0.5 + sg * half(q), q * tall
            p.d.polygon([p.at((x - sg * 0.004, y - 0.030)), p.at((x + sg * 0.040, y + 0.034)), p.at((x - sg * 0.004, y + 0.016))], fill=p.tone(p.some(0.8, 1.3)))
    p.d.polygon([p.at((0.482, 0.955 * tall)), p.at((0.518, 0.955 * tall)), p.at((0.5, 0.999 * tall))], fill=p.tone(1.0))
    p.save()


def margin(name, w=512, h=1024, seed=71):
    """The pale bands along both edges of a striped agave leaf."""
    p = Picture(name, w, h, seed)
    tall = h / w
    half = lambda q: 0.485 * np.interp(q, [0, 0.12, 0.35, 0.55, 0.80, 0.97, 1], [0.66, 0.68, 0.90, 1.0, 0.66, 0.05, 0.0])
    q = np.linspace(0.02, 0.97, 60)
    for sg in (-1, 1):
        inner = [(0.5 + sg * half(v) * (0.64 + 0.03 * np.sin(v * 31)), v * tall) for v in q]
        p.d.polygon([p.at((0.5 + sg * half(v), v * tall)) for v in q] + [p.at(v) for v in inner[::-1]], fill=p.tone(1.0))
    p.save()


def snowed(name, of, seed=47):
    """The snow that lies on such a branch: it fills its twigs up to soft ridges, and has slid off here and there. Laid a hair above the green."""
    from scipy import ndimage as nd
    a = np.asarray(Image.open(os.path.join(OUT, f"card_{of}.png")), np.float64)[..., 3] / 255
    chance = np.random.default_rng(seed)
    noise = lambda k: (lambda q: q / q.std())(nd.gaussian_filter(chance.standard_normal(a.shape), k))
    depth = nd.gaussian_filter(a, 5) + 0.10 * noise(4) + 0.13 * noise(16) - 0.52
    solid = np.clip(depth / 0.035 + 0.5, 0, 1)
    high = nd.gaussian_filter(np.clip(depth, 0, 0.3), 2)
    gy, gx = np.gradient(high)
    light = np.clip(0.5 + 9 * gy - 5 * gx + 0.5 * high, 0.24, 0.86)
    light *= 0.5 / ((light * solid).sum() / solid.sum())
    Image.fromarray(np.uint8(np.dstack([srgb(np.clip(light, 0, 1))] * 3 + [solid]) * 255 + 0.5), "RGBA").save(os.path.join(OUT, f"card_{name}.png"), optimize=True)
    print(f"card_{name} covers {(solid > 0.5).mean():.2f}")


def rosette(name, blades=120, long=0.44, thin=0.032, seed=45):
    """A head of stiff daggers, all from one stem: yucca. The old ones hang back and are dry, the young ones stand up and are light."""
    p = Picture(name, seed=seed)
    heart, dagger = np.array([0.5, 0.40]), lambda q: np.clip(0.55 + 2.5 * q, 0, 1) * np.clip((1 - q) * 1.25, 0, 1)
    p.line([(0.5, 0), heart], 0.030, 0.35)
    for k in range(blades):
        q = k / blades  # from behind to the front
        a = p.some(-1, 1) * (2.7 - 1.3 * q)
        size = long * p.some(0.82, 1.05) * (1.0 if q < 0.7 else 0.9 - 0.8 * (q - 0.7))
        p.leaf(heart + way(a) * 0.02, a, size, thin, (0.35 + 0.95 * q) * (0.85 + 0.25 * np.cos(a)) * p.some(0.75, 1.25), dagger, p.some(-0.04, 0.04), steps=np.linspace(0, 1, 6), shade=0.45, rib=False)
    p.save()


def plume(name, sprays=95, seed=12):
    """Many fine sprays that all press upwards, each narrow at its foot and running out in a point, strewn so that no card ends in a line: cypress."""
    p = Picture(name, seed=seed)
    made = []
    for k in range(sprays):
        x, low = p.some(-1, 1), p.some(0.0, 0.68)
        made.append((p.some(0.25, 1.7) * (0.8 + 0.4 * low), np.array([0.5 + x * (0.24 + 0.20 * np.sin(np.pi * min(1, low + 0.2))), low]), x * 0.16 + p.some(-0.14, 0.14), min(0.97 - low, p.some(0.20, 0.36)), -x * 0.2 + p.some(-0.2, 0.2)))
    for f, foot, a, long, bend in sorted(made, key=lambda v: v[0]):
        line = curve(foot, a, long, bend, 18)
        for k in range(18):
            q, ahead = k / 18, np.arctan2(*(line[k + 1] - line[k]))
            for sg in (-1, 1):  # side twigs, longest a third of the way up
                p.leaf(line[k], ahead + sg * p.some(0.22, 0.55), 0.056 * np.sin(np.pi * (0.12 + 0.86 * q ** 0.75)) * p.some(0.6, 1.2) + 0.010, 0.0085, f * (0.55 + 0.75 * q) * p.some(0.65, 1.35), lance, -sg * 0.12, shade=0.4, rib=False, steps=np.linspace(0, 1, 5))
        p.leaf(line[-2], np.arctan2(*(line[-1] - line[-2])), 0.045, 0.010, f * 1.3, lance, shade=0, rib=False)
    p.save()


def strands(name, long, wide, many, every, seed=13, spread=0.40, shape=lance):
    """Twigs that hang, leaves one after another: willow, birch. The foot is where they hang from."""
    p, tall = Picture(name, 256, 1024, seed), 4
    for f in (0.5, 0.9, 1.45):
        for t in range(many):
            x, size = ((t + p.some(0.1, 0.9)) / many * 2 - 1) * spread, tall * p.some(0.68, 0.97)
            put = lambda q: np.array([0.5 + x * min(1, 0.04 + q * 2.4) + 0.035 * min(1, 4 * q) * np.sin(q * 5 + t * 2.1 + f * 3), size * q])
            line = [put(q) for q in np.linspace(0, 1, 16)]
            p.line(line, 0.012, f * 0.75)
            steps = int(size / every)
            for k in range(1, steps + 1):
                q, sg = k / steps, 1 if k % 2 else -1
                p.leaf(put(q), sg * p.some(0.25, 0.75) if k < steps else 0, long * p.some(0.75, 1.1) * (1 - 0.3 * q), wide * p.some(0.8, 1.1), f * p.some(0.8, 1.2), shape, -sg * 0.12, shade=0.45)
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


def moss(name, share):
    """Moss as it creeps over a stone: cushions that join, with a frayed edge. `share`: how much of the stone it covers. The three pictures come from one field, so that more of it holds what less of it held."""
    from scipy import ndimage as nd
    n, r = 512, np.random.default_rng(71)
    field = np.zeros((n, n))
    for cells, much in ((3, 1.0), (7, 0.8), (17, 0.55), (41, 0.35), (97, 0.34), (230, 0.30)):
        g = r.normal(size=(cells + 3, cells + 3))
        at = np.linspace(1, cells + 1, n, endpoint=False)
        field += much * nd.map_coordinates(g, np.meshgrid(at, at, indexing="ij"), order=3)
    y, x = np.mgrid[0:n, 0:n] * 2.0 / n - 1
    field -= 3.0 * np.maximum(0, np.hypot(x, y) - 0.50) + 40 * np.maximum(0, np.hypot(x, y) - 0.80)  # it thins out towards the sides, where a stone falls away
    field = (field.argsort(axis=None).argsort().reshape(n, n) + 0.5) / n / n
    a = np.clip((field - (1 - share)) * 9 + 0.5, 0, 1)
    look = np.asarray(Image.open(os.path.join(OUT, "moss_colour.jpg")).convert("L").resize((n, n)), float) / 255
    l = lin(look)
    l = l / l.mean() * (0.72 + 0.5 * np.clip((field - (1 - share)) * 5, 0, 1))  # darker where it is thin
    l *= 0.5 / l[a > 0.5].mean()
    g = (srgb(np.clip(l, 0, 1)) * 255).astype(np.uint8)
    Image.fromarray(np.dstack([g, g, g, (a * 255).astype(np.uint8)]), "RGBA").save(os.path.join(OUT, f"card_{name}.png"), optimize=True)
    print(f"card_{name} covers {(a > 0.5).mean():.2f}")


DRAWN = {
    "crown_bough": lambda n: spray(n, 0.072, 0.040),
    "crown_leafy": lambda n: mass(n, 0.066, 0.032, clumps=26, each=15, size=0.095, fan=4.2, seed=5),
    "crown_leafy_in": lambda n: mass(n, 0.066, 0.032, clumps=26, each=15, size=0.095, fan=4.2, seed=55, mean=0.23),
    "crown_shoots": lambda n: mass(n, 0.095, 0.022, lance, clumps=9, each=13, size=0.055, fan=2.8, seed=77),
    "crown_oakleaf": lambda n: mass(n, 0.076, 0.040, lobed, clumps=24, each=14, size=0.098, fan=4.0, seed=21),
    "crown_oakleaf_in": lambda n: mass(n, 0.076, 0.040, lobed, clumps=24, each=14, size=0.098, fan=4.0, seed=71, mean=0.23),
    "crown_mango": lambda n: mass(n, 0.086, 0.020, lance, clumps=52, each=17, size=0.054, hang=0.35, seed=17),
    "crown_mango_in": lambda n: mass(n, 0.086, 0.020, lance, clumps=52, each=17, size=0.054, hang=0.35, seed=67, mean=0.23),
    "crown_smallleaf": lambda n: spray(n, 0.058, 0.032, arms=12, twigs=5, every=0.026, seed=31),
    "crown_tiny": lambda n: mass(n, 0.060, 0.032, clumps=26, each=16, size=0.092, fan=4.2, seed=31),
    "crown_tiny_in": lambda n: mass(n, 0.060, 0.032, clumps=26, each=16, size=0.092, fan=4.2, seed=81, mean=0.23),
    "crown_canopy": lambda n: mass(n, 0.044, 0.023, clumps=38, each=17, size=0.088, fan=4.2, seed=41),
    "crown_canopy_in": lambda n: mass(n, 0.044, 0.023, clumps=38, each=17, size=0.088, fan=4.2, seed=91, mean=0.23),
    "crown_feather": feathers,
    "crown_feather_in": lambda n: feathers(n, seed=59, mean=0.23),
    "crown_blossom": blossom,
    "crown_bloom": bloom,
    "crown_panicle": panicles,
    "crown_spike": lambda n: panicles(n, 24, 0.17, 0.034, 0.0115, 70, 6, True),
    "crown_frond_a": lambda n: fronds(("crown_frond_a", "crown_frond_b", "crown_frond_c")),
    "crown_frond": frond,
    "crown_frond_stiff": lambda n: frond(n, 66, long=0.50, thin=0.024, stiff=0.72, seed=8),
    "crown_fan": fan,
    "crown_needle": lambda n: needles(n, 13, 0.70, 0.075, 0.0065, fanned=1.45),
    "crown_monkey": lambda n: needles(n, 11, 0.70, 0.058, 0.017, seed=10, fanned=1.5, stout=0.012),
    "crown_plume": plume,
    "crown_willow": lambda n: strands(n, 0.25, 0.034, 6, 0.075),
    "crown_gum": lambda n: mass(n, 0.090, 0.0135, lance, clumps=24, each=26, size=0.080, fan=1.3, hook=0.3, hang=0.85, seed=14),
    "crown_gum_in": lambda n: mass(n, 0.090, 0.0135, lance, clumps=24, each=26, size=0.080, fan=1.3, hook=0.3, hang=0.85, seed=64, mean=0.23),
    "crown_maple": lambda n: mass(n, 0.128, 0.104, "maple", clumps=24, each=11, size=0.092, fan=3.0, hang=0.25, seed=23),
    "crown_maple_in": lambda n: mass(n, 0.128, 0.104, "maple", clumps=24, each=11, size=0.092, fan=3.0, hang=0.25, seed=73, mean=0.23),
    "crown_serrate": lambda n: mass(n, 0.074, 0.044, "serrate", clumps=26, each=15, size=0.095, fan=3.4, hang=0.2, seed=25),
    "crown_serrate_in": lambda n: mass(n, 0.074, 0.044, "serrate", clumps=26, each=15, size=0.095, fan=3.4, hang=0.2, seed=75, mean=0.23),
    "crown_heart": lambda n: mass(n, 0.070, 0.048, "heart", clumps=26, each=15, size=0.092, fan=3.2, hang=0.45, seed=27),
    "crown_heart_in": lambda n: mass(n, 0.070, 0.048, "heart", clumps=26, each=15, size=0.092, fan=3.2, hang=0.45, seed=77, mean=0.23),
    "crown_ginkgo": lambda n: mass(n, 0.078, 0.074, ginkgo, clumps=26, each=13, size=0.090, fan=3.4, hang=0.35, seed=29),
    "crown_ginkgo_in": lambda n: mass(n, 0.078, 0.074, ginkgo, clumps=26, each=13, size=0.090, fan=3.4, hang=0.35, seed=79, mean=0.23),
    "crown_olive": lambda n: mass(n, 0.074, 0.0145, lance, clumps=30, each=24, size=0.080, fan=2.6, seed=33),
    "crown_olive_in": lambda n: mass(n, 0.074, 0.0145, lance, clumps=30, each=24, size=0.080, fan=2.6, seed=83, mean=0.23),
    "crown_strand": lambda n: strands(n, 0.125, 0.066, 6, 0.085, spread=0.40, shape="serrate"),
    "crown_fir": lambda n: branch(n, "fir", 0.52, rows=5, fan=0.95, layers=((0.55, 0.5, 0.75), (1.2, 0.0, 1.0))),
    "crown_cedar": lambda n: branch(n, "cedar", 0.24, rows=13, fan=0.95, wide=0.40, layers=((0.45, 0.5, 1.0), (0.9, 0.0, 0.9), (1.5, 0.3, 0.6))),
    "crown_pine": lambda n: tufts(n, "pinetwig", 0.40, 34, field=0.29),
    "crown_pine_in": lambda n: tufts(n, "pinetwig", 0.40, 34, field=0.29, seed=93, mean=0.23),
    "crown_snow": lambda n: snowed(n, "crown_fir"),
    "crown_yucca": rosette,
    "crown_twig": twigs,
    "fern_whole": compound,
    "tree_fern_whole": lambda n: compound(n, 26, w=400, wide=0.44, angle=1.25, seed=53, first=0.07),
    "banana_whole": lambda n: whole(n, "banana"),
    "strap_whole": lambda n: whole(n, "strap"),
    "paddle": lambda n: one_leaf(n, "ovate", 0),
    "hibiscus": open_flower,
    "leaf": lambda n: one_leaf(n, "heart", 1, 512, 640),
    "fig_leaf": lambda n: one_leaf(n, "ovate", 1, 512, 768),
    "moss_1": lambda n: moss(n, 0.17),
    "moss_2": lambda n: moss(n, 0.31),
    "moss_3": lambda n: moss(n, 0.45),
    "thorn_row": thorns,
    "agave_saw": saw,
    "agave_margin": margin,
    "daisy": one_daisy,
    "daisy_heart": lambda n: one_daisy(n, True),
}
if __name__ == "__main__":
    only = sys.argv[1:]
    for name, draw in DRAWN.items():
        if not only or name in only:
            draw(name)
