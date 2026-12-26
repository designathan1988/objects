"""Pictures of food lying in heaps, drawn here from nothing: fruit, vegetables, meat, and what a buffet keeps warm. The heap itself is a dome in the recipe; the things in it are here, with their relief.
Usage: python3 tools/make_food_textures.py [name ...]      writes them into objects/textures, 512 x 512 for 0.4 m (a picture carries its own colours: its material is #bcbcbc)"""
import sys

import numpy as np
from PIL import ImageFile

asked, sys.argv = sys.argv[1:], [sys.argv[0], "none"]  # the tool below draws whatever its command line names: nothing
import make_waste_textures as heap

ImageFile.MAXBLOCK = 1 << 22  # grains by the thousand make large files
heap.N = N = 512
PX = N / 0.4  # points to a metre
heap.rng = rng = np.random.default_rng(11)
Pile, linear, save, small = heap.Pile, heap.linear, heap.save, heap.small
shade = lambda q, k: q * np.asarray(k)[..., None]
one = lambda q: (lambda u, v, w: shade(q, 0.86 + 0.28 * w))


def spots(count, gap):
    """Places that keep off one another, across the picture's edges too, in the order they are laid."""
    out = np.empty((0, 2))
    for _ in range(count * 40):
        p = rng.random(2) * N
        if not len(out) or np.hypot(*((p - out + N / 2) % N - N / 2).T).min() > gap:
            out = np.vstack([out, p])
            if len(out) == count:
                break
    return out


def lumps(name, ground, many, size, paints, turn=None, strength=0.3, rough=0.4, ragged=0.05, square=2.1, folds=2.0, layers=2, paint=one, sauce=None, light=0.0):
    """Things of `size` metres (half length, half width) in layers. paints: colours to choose from; paint(q): how one of colour q is painted; sauce: what stands in the gaps; light: how much of the ground's own colour the shadows between small grains keep."""
    p = Pile(linear(ground))
    a, b = size[0] * PX, size[1] * PX
    for layer in range(layers):
        for x, y in spots(many, b * 1.25):
            q, k = linear(paints[rng.integers(len(paints))]), 0.88 + 0.24 * rng.random()
            t = rng.random() * np.pi if turn is None else rng.normal(*turn)
            p.lay(x, y, a * k, b * k, t, paint(q), square=square, ragged=ragged, puff=b * k, rough=rough, folds=folds, bevel=max(2.0, b * 0.35), lift=layer * b * 0.4)
    p.c = np.maximum(p.c, linear(ground) * light)
    if sauce:
        level = np.percentile(p.h, 34)
        low = p.h < level
        p.c[low], p.h[low], p.r[low], p.ao[low] = shade(linear(sauce), 0.9 + 0.2 * small(9))[low], level, 0.18, 0.9
    save(name, p.c, p.h, strength, np.clip(p.r + 0.1 * small(16), 0, 1), p.ao)


def apple(q):
    a, d, gold = rng.random() * 6.3, 0.2 + rng.random() * 0.75, linear("d9a94a")

    def paint(u, v, w):
        x, y = u - d * np.cos(a), v - d * np.sin(a)
        r, t = np.hypot(x, y), np.arctan2(y, x)
        side = np.clip(0.4 + 0.6 * np.cos(np.arctan2(v, u) - 2 * a), 0, 1) * np.clip(np.hypot(u, v) * 1.4, 0, 1)  # one cheek is yellow, the other red
        streak = np.clip(side * (0.55 + 0.7 * (w - 0.5)) + 0.1 * np.sin(t * 31 + 19 * w) * side, 0, 0.75)
        c = shade(q, 1 - streak) + shade(gold, streak)
        c = c * np.clip(0.35 + r * 3.4, 0, 1)[..., None]  # the hollow round the stalk
        return np.where((np.hypot(x * 1.4, y * 3) < 0.13)[..., None], linear("3a2716"), c)
    return paint


def orange(q):
    a, d = rng.random() * 6.3, rng.random() * 0.6
    return lambda u, v, w: np.where((np.hypot(u - d * np.cos(a), v - d * np.sin(a)) < 0.075)[..., None], linear("6b7a34"), shade(q, 0.9 + 0.2 * w))


def banana(q):
    return lambda u, v, w: np.where((np.abs(u) > 0.9)[..., None], linear("4a3a1c"), shade(q, (0.95 + 0.12 * w) * (1 - 0.22 * (np.abs(v - 0.15) < 0.09) - 0.15 * (np.abs(v + 0.45) < 0.08))))


def cucumber(q):
    pale, f, g = linear("a9b84a"), 5 + 3 * rng.random(), rng.random()

    def paint(u, v, w):
        k = np.clip(np.sin(v * f + 6 * g) * 0.8 - 0.55 + 0.7 * w + 0.35 * u * (g - 0.5), 0, 0.75)
        return np.where((np.abs(u) > 0.93)[..., None], linear("b9b27a"), shade(q, 1 - k) + shade(pale, k))
    return paint


def carrot(q):
    return lambda u, v, w: shade(q, 0.94 + 0.12 * w - 0.2 * (np.sin(u * 40 + 5 * w) > 0.93))


def leafy(q):
    vein = linear("dfe6b4")
    return lambda u, v, w: np.where(((np.abs(v) < 0.05) | (np.abs(np.abs(v) - 1.5 * np.abs((u * 3) % 1 - 0.5)) < 0.035))[..., None], (q + vein) / 2, shade(q, 0.75 + 0.5 * w))


def popcorn():
    """Burst grains: each a cluster of round puffs, white where it stands out, golden in its creases."""
    y, x = np.mgrid[:N, :N]
    h, white, gold = np.zeros((N, N)), linear("fffaec"), linear("e2b95e")
    for layer in range(3):
        for cx, cy in spots(420, 0.0105 * PX):
            size, turn = (0.0085 + 0.003 * rng.random()) * PX, rng.random() * 6.3
            for k in range(6):
                a, out = turn + k * 1.26 + 0.5 * rng.random(), 0 if k == 5 else size * (0.62 + 0.2 * rng.random())
                r = size * (0.42 + 0.16 * rng.random())
                d2 = ((x - cx - out * np.cos(a) + N / 2) % N - N / 2) ** 2 + ((y - cy - out * np.sin(a) + N / 2) % N - N / 2) ** 2
                h = np.maximum(h, np.where(d2 < r * r, np.sqrt(np.clip(r * r - d2, 0, None)) + layer * size * 0.3 + (0.2 * size if k == 5 else 0), 0))
    deep = np.clip((sum(np.roll(h, (a, b), (0, 1)) for a in (-5, 0, 5) for b in (-5, 0, 5)) / 9 - h) / (0.0035 * PX), 0, 1)  # how far a point lies below what is round it
    save("food_popcorn", shade(white, 1 - 0.6 * deep) + shade(gold, 0.6 * deep * (0.6 + 0.4 * small(24))), h, 0.42, np.full((N, N), 0.85), 1 - 0.35 * deep)


def roast(q):
    """Skin browned where it stood out, darkest at the bone's end."""
    burnt = linear("6b3512")
    return lambda u, v, w: (lambda k: shade(q, 1 - k) + shade(burnt, k))(np.clip(1.5 * (w - 0.42) + 0.5 * np.clip(u - 0.5, 0, 1), 0, 0.85))


def bean(q):
    return lambda u, v, w: np.where((np.hypot(u * 1.5, v + 0.75) < 0.3)[..., None], q * 1.9, shade(q, 0.8 + 0.4 * w))


def marbled():
    """Raw beef cut across: fine fibres, veins of fat that branch."""
    n = [small(k) for k in (3, 7, 15, 34, 70)]
    vein = lambda q, wide: np.clip(1 - np.abs(q - 0.5) / wide, 0, 1) ** 1.5
    veins = np.clip(vein(0.8 * n[1] + 0.2 * n[3], 0.05) * np.clip(n[0] * 2 - 0.5, 0, 1) + 0.5 * vein(0.75 * n[2] + 0.25 * n[4], 0.05) * np.clip(n[1] * 2 - 0.7, 0, 1), 0, 0.8)
    save("food_marbled", shade(linear("a52a2c"), (0.75 + 0.35 * n[1] + 0.2 * n[4]) * (1 - veins)) + shade(linear("efd9cc"), veins), 3 * n[3] + 2 * n[4] + 1.5 * veins, 0.35, 0.32 + 0.2 * n[3], np.ones((N, N)))


def apple_skin():
    """The skin of one apple, stalk at the top: red over yellow in fine streaks."""
    along = np.repeat(small(90)[:1], N, 0) * 0.6 + np.repeat(small(34)[:1], N, 0) * 0.4
    k = np.clip(0.35 * (along - 0.4) + 1.9 * (small(3, 2) - 0.6) + 0.5 * (small(24) - 0.5), 0, 0.7)
    save("food_apple_skin", shade(linear("a51d1c"), (1 - k) * (0.85 + 0.3 * small(6))) + shade(linear("dba94c"), k), np.zeros((N, N)), 0.1, np.full((N, N), 0.3), np.ones((N, N)))


def sausage():
    """Coarse mince seen through the skin: red with crumbs of fat."""
    p, crumbs = Pile(linear("a8443a")), [linear(q) for q in ("e6b9a6", "c4685a", "8f2f2a", "b5503f")]
    for x, y in spots(700, 6):
        p.lay(x, y, 5 + 7 * rng.random(), 4 + 4 * rng.random(), rng.random() * 3.1, one(crumbs[rng.integers(4)]), ragged=0.3, puff=1.5, folds=2, bevel=6)
    p.c = np.maximum(p.c, linear("a8443a") * 0.75)
    save("food_sausage", p.c, p.h, 0.15, np.full((N, N), 0.3), np.ones((N, N)))


def cabbage():
    """Leaves folded one over another, each with its pale ribs."""
    p, tones = Pile(linear("8fae58")), [linear(q) for q in ("9cbc62", "b4cc80", "86a84e", "c3d696")]
    for k in range(26):
        q = tones[rng.integers(4)]

        def paint(u, v, w, q=q):
            r, t = np.hypot(u + 1, v), np.arctan2(v, u + 1)
            rib = np.clip(np.clip(1 - np.abs((t * 5) % 1 - 0.5) * r * 9, 0, 1) * 0.8 + np.clip(1 - np.abs(v) * 14, 0, 1), 0, 1)
            return shade(q, 0.8 + 0.3 * w) + shade(linear("e9efcf") * 0.45, rib)
        p.lay(rng.random() * N, rng.random() * N, 120 + 50 * rng.random(), 90 + 30 * rng.random(), rng.random() * 6.3, paint, ragged=0.1, puff=10, folds=7, rough=0.42, bevel=5, square=2.2)
    save("food_cabbage", p.c, p.h, 0.3, p.r, 0.4 + 0.6 * p.ao)


DRAW = dict(
    apples=lambda: lumps("food_apples", "2a0f0a", 60, (0.038, 0.037), ("a81f1d", "b8292a", "9a1a1c", "b53a26"), paint=apple, rough=0.25, strength=0.4),
    oranges=lambda: lumps("food_oranges", "4a2408", 60, (0.038, 0.038), ("e2790f", "e88a1c", "db6d0c"), paint=orange, rough=0.45, strength=0.4),
    bananas=lambda: lumps("food_bananas", "4a3b10", 70, (0.085, 0.018), ("e6bd2c", "eac63c", "dcb024"), paint=banana, turn=(0.0, 0.16), square=2.4, strength=0.35, rough=0.45),
    cucumbers=lambda: lumps("food_cucumbers", "0f1c0a", 62, (0.08, 0.021), ("2f5a22", "274d1e", "3a6a28"), paint=cucumber, turn=(0.0, 0.3), square=2.7, strength=0.4, rough=0.32),
    carrots=lambda: lumps("food_carrots", "3c1804", 80, (0.085, 0.014), ("dd6a14", "e27a20", "d25c0e"), paint=carrot, turn=(0.0, 0.2), square=1.7, strength=0.4, rough=0.5),
    potatoes=lambda: lumps("food_potatoes", "3a2a16", 80, (0.042, 0.03), ("c09a60", "b18a50", "cba872", "a67e48"), ragged=0.1, square=2.3, strength=0.4, rough=0.85, folds=4),
    popcorn=popcorn,
    mince=lambda: lumps("food_mince", "6e1a1a", 1500, (0.012, 0.0032), ("a83232", "b84a44", "8f2426", "c86a60", "dba090"), square=2.6, strength=0.45, rough=0.35, folds=0.5, light=0.8),
    cubes=lambda: lumps("food_cubes", "4a1012", 170, (0.018, 0.016), ("8f2528", "a03032", "7f1d22", "b5605a"), square=5, strength=0.35, rough=0.33, ragged=0.12),
    rice=lambda: lumps("food_rice_heap", "f0eadb", 1900, (0.0064, 0.0024), ("f4f0e4", "ece6d6", "faf7ee"), strength=0.5, rough=0.6, folds=0.2, light=0.6),
    beans=lambda: lumps("food_beans_heap", "2c1610", 1100, (0.0068, 0.0045), ("5a2c1e", "6a3626", "4a2218"), paint=bean, strength=0.4, rough=0.22, sauce="3a1c12", light=1.0),
    stew=lambda: lumps("food_stew", "5a2410", 130, (0.021, 0.017), ("7a3a1c", "8c4a26", "6a2e16", "c9772a", "7f8f3a"), square=3.4, ragged=0.16, strength=0.35, rough=0.3, sauce="8a3412"),
    pasta=lambda: lumps("food_pasta", "a8481c", 420, (0.02, 0.0062), ("ecc46a", "e6b656", "f0cf80", "dd8a3c"), square=4, strength=0.4, rough=0.4, sauce="b8401a"),
    chicken=lambda: lumps("food_grilled", "4a2810", 90, (0.034, 0.024), ("c98a4a", "b87738", "d49a5c"), paint=roast, square=2.0, ragged=0.16, strength=0.35, rough=0.42),
    greens=lambda: lumps("food_greens", "1c300c", 260, (0.034, 0.021), ("5f8f2e", "7aa83c", "4c7a26", "93bb54"), paint=leafy, square=1.9, ragged=0.3, strength=0.4, rough=0.45, folds=9),
    tomatoes=lambda: lumps("food_tomatoes", "4a0c08", 150, (0.02, 0.0175), ("c4281c", "d23a24", "b81f18"), strength=0.4, rough=0.2),
    corn=lambda: lumps("food_corn", "7a5a10", 1100, (0.0058, 0.0048), ("ecc030", "f2cc48", "e0ae20"), square=3, strength=0.45, rough=0.35, light=0.9),
    apple_skin=apple_skin, marbled=marbled, sausage=sausage, cabbage=cabbage)
for name in asked or DRAW:
    DRAW[name]()
