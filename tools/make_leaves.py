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
        kind = {id(oval): "small", id(lance): "lance", id(lobed): "lobed"}.get(id(shape))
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


def blossom(name, heads=15, ball=0.078, r=0.027, many=26, seed=3):
    """Round heads of trumpet flowers at the ends of bare twigs, the sky between them: ipê."""
    p = Picture(name, seed=seed)
    ends = scattered(p, heads, ball * 2.05, 0.38, (0.14, 0.86))
    forked(p, ends, 0.012, 0.28)
    for c in ends:
        own, size = p.some(0.75, 1.25), ball * p.some(0.72, 1.12)
        for k in range(many):
            q, a = k / many, p.some(0, 6.283)
            s = size * np.sqrt(1 - q) * p.some(0.75, 1.05)  # the rim first, what looks at us last
            petals(p, c + way(a) * s, r * p.some(0.85, 1.2), own * (0.42 + 1.15 * q + 0.30 * np.cos(a)) * p.some(0.8, 1.2))
    p.save()


def bloom(name, heads=15, r=0.032, each=9, wide=0.066, seed=19):
    """Single open flowers, loose along the twigs: flamboyant, paineira, quaresmeira."""
    p = Picture(name, seed=seed)
    ends = scattered(p, heads, 0.165, 0.40, (0.12, 0.88))
    forked(p, ends, 0.010, 0.35)
    for c in ends:
        own = p.some(0.7, 1.3)
        for k in range(each):
            a, s = p.some(0, 6.283), wide * p.some(0.35, 1.25)
            petals(p, c + way(a) * s * np.array([1.2, 0.8]), r * p.some(0.8, 1.15), own * (0.5 + 1.0 * k / each) * p.some(0.8, 1.2))
    p.save()


def panicles(name, many=14, size=0.24, wide=0.050, r=0.0165, flowers=62, seed=4, upright=False):
    """Loose cones of small bells or stars, each at the end of its own twig: jacarandá (they nod), sibipiruna (`upright` spikes)."""
    p = Picture(name, seed=seed)
    ends = scattered(p, many, 0.155, 0.38, (0.08, 0.72))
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
    "crown_spike": lambda n: panicles(n, 16, 0.21, 0.044, 0.0155, 66, 6, True),
    "crown_frond_a": lambda n: fronds(("crown_frond_a", "crown_frond_b", "crown_frond_c")),
    "crown_fan": fan,
    "crown_needle": lambda n: needles(n, 13, 0.70, 0.075, 0.0065, fanned=1.45),
    "crown_monkey": lambda n: needles(n, 11, 0.70, 0.058, 0.017, seed=10, fanned=1.5, stout=0.012),
    "crown_plume": plume,
    "crown_willow": lambda n: strands(n, 0.25, 0.034, 6, 0.075),
    "crown_gum": lambda n: mass(n, 0.090, 0.0135, lance, clumps=24, each=26, size=0.080, fan=1.3, hook=0.3, hang=0.85, seed=14),
    "crown_gum_in": lambda n: mass(n, 0.090, 0.0135, lance, clumps=24, each=26, size=0.080, fan=1.3, hook=0.3, hang=0.85, seed=64, mean=0.23),
    "crown_twig": twigs,
}
if __name__ == "__main__":
    only = sys.argv[1:]
    for name, draw in DRAWN.items():
        if not only or name in only:
            draw(name)
