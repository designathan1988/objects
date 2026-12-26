"""Pictures for what is thrown away, drawn here from nothing: pressed cardboard, crushed bottles, crushed cans, film and mixed plastics, laid stone.
Usage: python3 tools/make_waste_textures.py [name ...]      writes them into objects/textures, 1024 x 1024 for one metre
Here a picture carries its own colours: its material has the colour #bcbcbc, which leaves them as they are."""
import os, sys
import numpy as np
from PIL import Image
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "objects", "textures")
N = 1024
srgb = lambda a: np.where(a <= 0.0031308, a * 12.92, 1.055 * np.maximum(a, 0) ** (1 / 2.4) - 0.055)
linear = lambda t: np.array([((int(t[k:k + 2], 16) / 255 + 0.055) / 1.055) ** 2.4 for k in (0, 2, 4)])
rng = np.random.default_rng(7)


def save(name, colour, height, strength, rough, ao, metal=None):
    dx, dy = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * strength, (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * strength
    v = np.dstack([-dx, dy, np.ones_like(height)])
    normal = v / np.linalg.norm(v, axis=2, keepdims=True) * 0.5 + 0.5
    for tag, a in (("colour", srgb(colour)), ("normal", normal), ("orm", np.dstack([ao, rough, np.ones_like(rough) if metal is None else metal]))):
        Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255 + 0.5)).save(os.path.join(OUT, f"{name}_{tag}.jpg"), quality=90, subsampling=0, optimize=True)


def small(n, m=None):
    """Smooth noise from 0 to 1 that repeats at the edges, n by m lumps across the picture."""
    a = np.float32(np.tile(rng.random((m or n, n)), (3, 3)))
    return np.asarray(Image.fromarray(a).resize((N * 3, N * 3), Image.BICUBIC))[N:2 * N, N:2 * N]


class Pile:
    """A picture made by laying things on it one after the other, each over those before and round the edges."""

    def __init__(self, ground):
        self.c, self.h, self.ao = np.ones((N, N, 3)) * ground, np.zeros((N, N)), np.full((N, N), 0.35)
        self.r, self.m = np.full((N, N), 0.7), np.zeros((N, N))
        self.crease = [small(k) for k in (14, 28, 60)]

    def lay(self, cx, cy, a, b, turn, paint, square=3.0, ragged=0.12, puff=9.0, lift=0.0, rough=0.4, metal=0.0, folds=10.0, bevel=5.0):
        """A thing of half sizes a and b in points. paint(u, v, w) gives its colour; u and v run from -1 to 1, w is noise."""
        R = int(np.hypot(a, b) * 1.15) + 4
        ys, xs = np.mgrid[int(cy) - R:int(cy) + R, int(cx) - R:int(cx) + R]
        dx, dy, c, s = xs - cx, ys - cy, np.cos(turn), np.sin(turn)
        u, v = (dx * c + dy * s) / a, (dy * c - dx * s) / b
        iy, ix = ys % N, xs % N
        sh = int(rng.integers(N))
        w1, w2, w3 = (q[iy, (ix + sh) % N] for q in self.crease)
        d = (np.abs(u) ** square + np.abs(v) ** square) ** (1 / square) * (1 + ragged * (w2 - 0.5) * 2)
        mask = d < 1
        edge = np.clip((1 - d) * min(a, b) / bevel, 0, 1)
        height = lift + puff * (np.clip(1 - d ** 2, 0, 1) ** 0.5) + folds * (np.abs(w2 - 0.5) + 0.5 * np.abs(w3 - 0.5)) * edge
        col = paint(u, v, w1) * (0.62 + 0.38 * edge + 0.35 * (w2 - 0.5))[..., None]
        # a shadow round it, on what lies beneath
        near = (d >= 1) & (d < 1 + 5 / min(a, b))
        self.c[iy[near], ix[near]] *= 0.6
        self.ao[iy[near], ix[near]] *= 0.7
        self.c[iy[mask], ix[mask]] = col[mask]
        self.h[iy[mask], ix[mask]] = height[mask]
        self.ao[iy[mask], ix[mask]] = (0.55 + 0.45 * edge)[mask]
        self.r[iy[mask], ix[mask]] = rough
        self.m[iy[mask], ix[mask]] = metal


flat = lambda q: (lambda u, v, w: np.ones(u.shape + (3,)) * q)


def bottles():
    p = Pile(linear("5a6468"))
    clear = [linear(q) for q in ("dfe6e6", "cfdadb", "c3d0d2", "e6eaea", "b9cace", "d5dcd9")]
    tint = [linear(q) for q in ("4f9a68", "7fb58f", "78b0cf", "9cc4d8", "8a6a3f")]
    label = [linear(q) for q in ("c8322b", "2560a8", "e8b62c", "f1efe9", "2f8f4e", "e4762b", "7a3f8f")]
    for k in range(620):
        body = tint[rng.integers(len(tint))] if rng.random() < 0.2 else clear[rng.integers(len(clear))]
        band = label[rng.integers(len(label))] if rng.random() < 0.42 else None
        at, wide = rng.random() * 0.8 - 0.4, 0.13 + rng.random() * 0.13

        def paint(u, v, w, body=body, band=band, at=at, wide=wide):
            q = np.ones(u.shape + (3,)) * body * (0.8 + 0.35 * np.cos(u * 26 + 5 * w)[..., None] * (np.abs(u) > 0.35)[..., None] * 0.5)
            if band is not None:
                q = np.where((np.abs(u - at) < wide)[..., None], band * (0.85 + 0.3 * w[..., None]), q)
            return q
        x, y, t = rng.random() * N, rng.random() * N, rng.normal(0, 0.55) + (np.pi / 2 if rng.random() < 0.18 else 0)
        a, b = 78 + rng.random() * 46, 25 + rng.random() * 17
        p.lay(x, y, a, b, t, paint, square=2.6, ragged=0.2, puff=11, rough=0.22, folds=22)
        if rng.random() < 0.4:
            q = [linear(z) for z in ("1f5fb0", "f0f0ee", "c8322b", "2f8f4e", "1f5fb0")][rng.integers(5)]
            p.lay(x + np.cos(t) * (a + 5), y + np.sin(t) * (a + 5), 10, 14, t, flat(q), square=5, ragged=0.03, puff=5, rough=0.4, folds=2)
    save("bale_bottles", p.c, p.h, 0.17, p.r + 0.12 * small(20), p.ao)


def cans():
    p = Pile(linear("3a3b3c"))
    paints = [linear(q) for q in ("b9242a", "b9242a", "1d4f9c", "d9dcdd", "2c7d47", "d8a326", "e6e6e2", "1b1c1f", "6fa8d4", "c9ced0")]
    bare = linear("c4c8ca")
    for k in range(1150):
        one, two_ = paints[rng.integers(len(paints))], paints[rng.integers(len(paints))]
        kind, at = rng.random(), rng.random() - 0.5

        def paint(u, v, w, one=one, two_=two_, kind=kind, at=at):
            q = np.ones(u.shape + (3,)) * (bare if kind < 0.45 else one)
            if kind > 0.6:
                q = np.where((np.abs(v - at + 0.5 * u) < 0.28)[..., None], two_, q)
            return np.where((np.abs(u) > 0.86)[..., None], bare, q)
        lid = rng.random() < 0.22
        a, b = (30 + 6 * rng.random(),) * 2 if lid else (50 + 14 * rng.random(), 26 + 12 * rng.random())

        def top(u, v, w):
            r = np.hypot(u, v)
            return np.ones(u.shape + (3,)) * bare * (0.75 + 0.35 * (np.abs(r - 0.78) > 0.06))[..., None]
        p.lay(rng.random() * N, rng.random() * N, a, b, rng.random() * np.pi, top if lid else paint, square=2.2 if lid else 4.5, ragged=0.16, puff=8, rough=0.33, metal=1.0, folds=26)
    save("bale_cans", p.c, p.h, 0.18, p.r + 0.15 * small(24), p.ao, p.m * 0.7)


def films():
    p = Pile(linear("6d6f70"))
    paints = [linear(q) for q in ("eceeed", "dfe3e4", "d5dadb", "c9d0d2", "eceeed", "b7bfc2", "dcdcd6", "2d5fa6", "262729", "d9b13a", "c8322b", "3a8f55", "7db4d6", "e4762b")]
    for k in range(900):
        q = paints[min(len(paints) - 1, int(rng.random() ** 1.5 * len(paints)))]
        other = paints[rng.integers(len(paints))]
        print_ = rng.random() < 0.2

        def paint(u, v, w, q=q, other=other, print_=print_):
            c = np.ones(u.shape + (3,)) * q * (0.86 + 0.3 * w[..., None])
            return np.where(((np.abs(v) < 0.35) & (np.abs(u) < 0.5))[..., None], other, c) if print_ else c
        p.lay(rng.random() * N, rng.random() * N, 24 + 74 * rng.random() ** 2, 14 + 34 * rng.random() ** 1.6, rng.normal(0, 0.7), paint, square=1.6 + rng.random() * 2, ragged=0.42, puff=6, rough=0.32, folds=34)
    save("bale_films", p.c, p.h, 0.15, p.r + 0.15 * small(20), p.ao)


def cards():
    """Sheets of cardboard pressed flat, seen from their edges; here and there a flap that was folded over them."""
    y, x = np.mgrid[0:N, 0:N]
    wave = 26 * (small(3, 4) - 0.5) + 8 * (small(9, 12) - 0.5)
    line = (y + wave) % N
    cuts_ = [0.0]
    while cuts_[-1] < N - 9:
        cuts_.append(cuts_[-1] + 4 + rng.random() ** 2 * 15)
    cuts_[-1] = N
    cuts_ = np.array(cuts_)
    k = np.clip(np.searchsorted(cuts_, line, side="right") - 1, 0, len(cuts_) - 2)
    low, high = cuts_[k], cuts_[k + 1]
    t = (line - low) / (high - low)
    browns = np.array([linear(q) for q in ("a87f52", "b98f62", "97704a", "c6a076", "8c6640", "b0885c", "a37a4e", "d9d2c4", "b4926c")])
    pick = rng.integers(len(browns), size=len(cuts_))
    pick[rng.random(len(cuts_)) < 0.75] = rng.integers(7)
    tone = 0.78 + 0.4 * rng.random(len(cuts_))
    fluted = rng.random(len(cuts_)) < 0.6
    c = browns[pick[k]] * tone[k][..., None]
    c = c * (1 - 0.35 * (fluted[k] & (np.abs(t - 0.5) < 0.3)) * (np.sin(x * 2 * np.pi / 8.0) > 0))[..., None]
    seam = np.clip(np.minimum(t, 1 - t) * (high - low) / 1.8, 0, 1)
    c = c * (0.3 + 0.7 * seam)[..., None] * (0.85 + 0.3 * small(40, 6))[..., None]
    p = Pile(0.1)
    p.c, p.h, p.ao, p.r = c, seam * 3 + 5 * rng.random(len(cuts_))[k] + 7 * small(20, 30), 0.35 + 0.65 * seam, np.full((N, N), 0.9)
    inks = [linear(q) for q in ("5f4227", "20324f", "8f2a22", "2f5f3d", "3a2c1e")]
    for q in range(64):
        b_, ink, white = browns[rng.integers(7)] * (0.9 + 0.35 * rng.random()), inks[rng.integers(len(inks))], rng.random() < 0.12
        words = rng.random() < 0.4

        def paint(u, v, w, b_=b_, ink=ink, white=white, words=words):
            z = np.ones(u.shape + (3,)) * (linear("e4e1d8") if white else b_) * (0.93 + 0.05 * np.sin(u * 60))[..., None]
            mark = (np.abs(v - 0.1) < 0.16) & (np.abs(u) < 0.6) & (np.sin(u * 27) > -0.35)
            return np.where((mark & words)[..., None], ink, z)
        p.lay(rng.random() * N, rng.random() * N, 50 + 130 * rng.random(), 7 + 52 * rng.random() ** 1.8, rng.normal(0, 0.09), paint, square=26, ragged=0.07, puff=0, lift=9, rough=0.88, folds=16, bevel=2.5)
    save("bale_cards", p.c, p.h, 0.2, p.r, p.ao)


def stones():
    """Stones laid by hand without mortar: one round after the other, the gaps between them dark."""
    p = Pile(linear("25211d"))
    greys = [linear(q) for q in ("8f8d88", "a39f97", "7c7a77", "b0aaa0", "8a847a", "97908a")]
    for turn_ in range(2):
        for k in range(150):
            g = greys[rng.integers(len(greys))]
            p.lay(rng.random() * N, rng.random() * N, 52 + 50 * rng.random(), 40 + 34 * rng.random(), rng.normal(0, 0.5), lambda u, v, w, g=g: g * (0.75 + 0.5 * w[..., None]) * np.ones(u.shape + (3,)), square=2.6 + rng.random() * 2, ragged=0.22, puff=34, rough=0.92, folds=16)
    save("laid_stone", p.c, p.h, 0.14, p.r, p.ao)


for f in (cards, bottles, cans, films, stones):
    if not sys.argv[1:] or f.__name__ in sys.argv[1:]:
        f()
        print(f.__name__)
