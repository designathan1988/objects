"""Walls of old monuments and castles, laid here stone by stone: each block takes its face from the rock of rock_colour.jpg (CC0), its own tone, worn edges and a joint; stains lie over all.
Usage: python3 tools/make_monument_textures.py [name ...]      writes monument_*_colour.jpg, _normal.jpg and _orm.jpg into objects/textures
Every one closes on itself on all four sides; the colour is neutral (its mean is 0.5 in linear light), so one picture serves every stone."""
import os, sys
import numpy as np
from PIL import Image
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "objects", "textures")
S, ONLY = 2048, set(sys.argv[1:])
srgb = lambda a: np.where(a <= 0.0031308, a * 12.92, 1.055 * np.maximum(a, 0) ** (1 / 2.4) - 0.055)
lin = lambda a: np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
soft = lambda a, lo, hi: (lambda t: t * t * (3 - 2 * t))(np.clip((a - lo) / (hi - lo), 0, 1))
fy, fx = np.fft.fftfreq(S)[:, None], np.fft.fftfreq(S)[None]


def band(rng, low, high, stretch=1.0):
    """Wrapping noise between two sizes of detail (pixels), of mean 0 and deviation 1; `stretch` draws it out, up and down."""
    f = np.hypot(fx, fy * stretch)
    a = np.fft.ifft2(np.fft.fft2(rng.standard_normal((S, S))) * (np.exp(-(f * low) ** 2 * 2) - np.exp(-(f * high) ** 2 * 2))).real
    return (a - a.mean()) / a.std()


def picture(name):
    return lin(np.asarray(Image.open(os.path.join(OUT, name + "_colour.jpg")).convert("RGB"), np.float32) / 255)


def cut(rng, low, high, whole=S):
    """Lengths between low and high that fill the whole exactly."""
    out = []
    while sum(out) < whole - high:
        out.append(rng.uniform(low, high))
    left = whole - sum(out)
    out += [left] if left >= low else []
    return np.array(out) * whole / sum(out)


def masonry(name, tile, tall, wide, joint, wear, seed, tone=0.12, hue=0.05, stain=0.45, pits=0.004, wander=0.0045, mortar=0.5, rock="rock", courses=True, streak=2.5, face=0.55, lean=0.010, even=0.0, big=0.035, equal=0, shade=0.0, rust=(1.0, 1.0, 1.0), broad=(60, 420), small=1.0, top=0.0, runs=0.0, lime_rgb=(1.0, 0.97, 0.9), tints=()):
    """`tile`: metres of the picture; `tall`, `wide`: the blocks, least and most; `joint`, `wear`: half the joint and the worn edge beside it, in metres; `mortar`: how light the joint is beside the stone."""
    if ONLY and name not in ONLY:
        return
    rng, P, src = np.random.default_rng(seed), S / tile, picture(rock)
    y, x = np.mgrid[0:S, 0:S].astype(np.float32)
    x = (x + band(rng, 34, 200) * wander * P) % S
    y = (y + band(rng, 34, 260) * wander * P * 0.7) % S if courses else y
    rows = cut(rng, tall[0] * P, tall[1] * P) if courses else np.array([float(S)])
    rows = np.full(equal, S / equal) if equal else rows
    edges = np.concatenate([[0], np.cumsum(rows)])
    r = np.clip(np.searchsorted(edges, y, "right") - 1, 0, len(rows) - 1)
    lo, hi, block, first = np.zeros((S, S), np.float32), np.zeros((S, S), np.float32), np.zeros((S, S), int), 0
    for k in range(len(rows)):
        w = cut(rng, wide[0] * P, wide[1] * P)
        e, start, on = np.concatenate([[0], np.cumsum(w)]), rng.uniform(0, S), r == k
        q = (x[on] - start) % S
        b = np.clip(np.searchsorted(e, q, "right") - 1, 0, len(w) - 1)
        lo[on], hi[on], block[on] = q - e[b], e[b + 1] - q, first + b
        first += len(w)
    du, dv = np.minimum(lo, hi), (np.minimum(y - edges[r], edges[r + 1] - y) if courses else np.full_like(lo, S))
    big = big * P  # corners of the stones are worn round
    d = np.where((du < big) & (dv < big), big - np.hypot(np.maximum(big - du, 0), np.maximum(big - dv, 0)), np.minimum(du, dv)) / P
    own = lambda s: rng.normal(0, s, first)[block]
    rough, fine = band(rng, 5, 40), band(rng, 2, 9)
    edge = joint * (1 + 0.35 * band(rng, 10, 60)) + 0.2 * joint * fine
    stone = soft(d, edge, edge + 0.004)  # where there is stone, not joint
    fall = soft(d, edge, edge + wear * np.clip(1 + 0.6 * band(rng, 16, 90), 0.25, 3))
    ou, ov = rng.integers(0, 1024, first)[block], rng.integers(0, 1024, first)[block]
    k = 512 / P  # the rock's own scale: two metres in 1024
    yy, xx = np.mgrid[0:S, 0:S]
    skin = src[(np.int64(yy * k) + ov) % 1024, (np.int64(xx * k) + ou) % 1024]
    skin = 1 + (skin / skin.mean((0, 1)) - 1) * face
    grey = skin.mean(2)
    c = skin * (np.exp(own(tone)) * (1 + 0.06 * rough))[..., None]
    warm = np.maximum(own(hue), -0.35 * hue)  # some are browner, hardly one is bluer
    c *= np.dstack([1 + warm, 1 + 0.25 * warm, 1 - warm])
    c *= (0.72 + 0.28 * fall)[..., None] if mortar < 1 else 1
    lime = mortar * (1 + 0.10 * fine + 0.12 * rough)
    c = c * stone[..., None] + (lime * (1 - stone))[..., None] * np.array(lime_rgb)
    # what a few hundred years leave: dark lichen that runs down, pale spots, and pits
    old = 0.55 * band(rng, *broad, streak) / max(small, 0.6) + 0.3 * small * band(rng, 20, 120, streak) + 0.22 * rough + 0.14 * fine + 0.3 * (grey - 1)
    if top:  # rain stands on the upper edge of a course and runs down from it
        old += top * np.exp(-(y - edges[r]) / rows[r] / (0.35 + 0.16 * band(rng, 30, 140, 3)).clip(0.08, 1)) - 0.25 * top
    dark = stain * soft(old, 0.25, 1.5)
    if runs:  # what the rain has carried down from the cornice, which stands on the upper edge of the picture: streaks of many widths, dark above and thinning
        g, f1 = np.zeros((S, S)), np.fft.fftfreq(S)
        noise = lambda wide: (lambda a: (a - a.mean()) / a.std())(np.fft.ifft(np.fft.fft(rng.standard_normal(S)) * np.exp(-2 * (np.pi * wide * P) ** 2 * f1 ** 2)).real)
        yy, col = np.mgrid[0:S, 0:S]
        col = np.int64(col + 0.012 * P * band(rng, 40, 200, 3)) % S
        for wide, share, low, high in ((0.022, 0.5, 0.3, 1.5), (0.05, 0.6, 0.3, 2.4), (0.12, 0.6, 0.4, 2.9), (0.30, 0.55, 0.3, 2.2)):
            n1, n2 = noise(wide), noise(wide * 1.4)
            long = low + (high - low) * soft(n2, -1.2, 1.6)
            v = np.clip(1 - yy / P / long[col], 0, 1)
            g = np.maximum(g, share * soft(n1[col] + 0.16 * rough + 0.12 * fine, 0.35, 1.1) * v ** 0.8)
        dark = np.maximum(dark, runs * g * (1 + 0.10 * rough))
    dark = np.clip(dark, 0, 0.9)[..., None]
    c *= (1 - dark * (2 - np.array(rust))) * (1 + 0.12 * soft(-old, 0.6, 1.6))[..., None]
    spots = soft(band(rng, 6, 26) + 0.4 * band(rng, 60, 300), 1.9, 2.5) * 0.5
    c = c * (1 - 0.35 * spots)[..., None] + np.array([1.35, 1.32, 1.12]) * (0.35 * spots)[..., None]
    hole = soft(band(rng, 3, 12) + 0.5 * band(rng, 30, 140), 1.7, 2.6) * stone
    c *= (1 - 0.45 * hole)[..., None]
    for rgb, low, high, share in tints:  # lichen and iron in the stone, over many blocks
        c *= 1 + (np.array(rgb) - 1) * (share * soft(band(rng, low, high, 1.3) + 0.25 * rough + 0.2 * (own(1.0)), 0.1, 1.5))[..., None]
    if shade:  # dirt lies where a step meets the next, and feet have worn its edge pale
        down = (edges[r + 1] - y) / P
        c *= (1 - shade * np.exp(-np.maximum(down, 0) / 0.035))[..., None] * (1 + 0.22 * np.exp(-np.maximum(y - edges[r], 0) / P / 0.03))[..., None]
    if even:  # what is lighter or darker over large areas would be seen again and again on a big wall
        f = np.exp(-2 * (np.pi * 170) ** 2 * (fx ** 2 + fy ** 2))
        broad = np.fft.ifft2(np.fft.fft2(c.mean(2)) * f).real
        c /= (broad / broad.mean() * even + 1 - even)[..., None]
    h = fall * (0.012 + own(0.0035)) + (grey - 1) * 0.004 * face + rough * 0.0011 + fine * 0.0004 - hole * pits
    ru, rv = own(lean), own(lean)
    h += fall * ((lo - hi) * ru + ((y - edges[r]) - (edges[r + 1] - y)) * rv * courses) / P * 0.5
    H = h * P
    dx, dy = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) * 0.5, (np.roll(H, -1, 0) - np.roll(H, 1, 0)) * 0.5
    v = np.dstack([-dx, dy, np.ones_like(h)])
    n = v / np.linalg.norm(v, axis=2, keepdims=True) * 0.5 + 0.5
    ao = np.clip(0.45 + 0.55 * soft(d, 0, joint + wear), 0, 1) * (1 - 0.4 * hole)
    if equal and shade:  # the middle of a row lies where the texture begins
        c, n, rough, grey, ao = (np.roll(a, S // equal // 2, 0) for a in (c, n, rough, grey, ao))
    if lime_rgb[2] > 1:  # pale lime between red bricks: the colour of the brick tints the whole picture, so the lime is bluer here than it will be seen
        c = c / (c * stone[..., None]).sum((0, 1)) * stone.sum()
    save(name, c, n, np.clip(0.5 + 0.04 * rough - 0.05 * (grey - 1), 0.35, 0.62), ao, lime_rgb[2] > 1)


def save(name, c, n, rough, ao, lime=False):
    if lime:
        c = np.clip(c * 0.5, 0, 1)
    else:
        c = np.clip(c / c.mean((0, 1)) * 0.5, 0, 1)
        c = np.clip(c / c.mean((0, 1)) * 0.5, 0, 1)
    for tag, a, q in (("colour", c, 88), ("normal", n, 90), ("orm", np.dstack([ao, rough / rough.mean() * 0.5, np.ones_like(ao)]), 86)):
        small = np.clip(a.reshape(S // 2, 2, S // 2, 2, 3).mean((1, 3)), 0, 1)
        Image.fromarray(np.uint8((srgb(small) if tag == "colour" else small) * 255 + 0.5)).save(os.path.join(OUT, f"{name}_{tag}.jpg"), quality=q, optimize=True)
    print(name, np.round(c.mean((0, 1)), 3))


def inlay():
    """Bands of small stones let into white marble: lozenges of green with a rose heart, little crosses between them. Two by two to a picture, a lozenge at its corner."""
    if ONLY and "monument_inlay" not in ONLY:
        return
    from PIL import ImageDraw
    rng, white, green, rose = np.random.default_rng(61), "#d8cfbd", "#33483b", "#9a6256"
    im = Image.new("RGB", (S, S), white)
    d, q = ImageDraw.Draw(im), S / 2
    for i in range(-1, 3):
        for j in range(-1, 3):
            x, y = i * q, j * q
            z = lambda r, c: d.polygon([(x + r, y), (x, y + r), (x - r, y), (x, y - r)], fill=c)
            z(q * 0.47, green), z(q * 0.36, white), z(q * 0.30, green if (i + j) % 2 else rose), z(q * 0.13, white)
            u, v, a, b = x + q / 2, y + q / 2, q * 0.17, q * 0.05
            d.rectangle((u - a, v - b, u + a, v + b), fill=rose), d.rectangle((u - b, v - a, u + b, v + a), fill=rose)
    c = lin(np.asarray(im, np.float32) / 255) * 0.5 * np.clip(1 + 0.07 * band(rng, 5, 40) + 0.05 * band(rng, 40, 300), 0.6, 1.4)[..., None]
    small = lambda a: a.reshape(S // 4, 4, S // 4, 4, 3).mean((1, 3))
    flat = np.ones((S, S, 1)) * np.array([[[0.5, 0.5, 1.0]]])
    for tag, a in (("colour", srgb(small(c))), ("normal", small(flat)), ("orm", small(np.dstack([np.ones((S, S)), 0.5 + 0.03 * band(rng, 5, 60), np.ones((S, S))])))):
        Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255 + 0.5)).save(os.path.join(OUT, f"monument_inlay_{tag}.jpg"), quality=90, optimize=True)
    print("monument_inlay")


if __name__ == "__main__":
    inlay()
    masonry("monument_ashlar", 3.6, (0.27, 0.42), (0.42, 0.95), 0.005, 0.020, 5, even=0.75)        # Bodiam: squared stone, no two courses alike
    masonry("monument_blocks", 4.0, (0.30, 0.37), (0.42, 0.78), 0.005, 0.024, 11, tone=0.12, hue=0.022, stain=0.16, pits=0.007, wander=0.003, even=0.0, broad=(150, 900), small=0.45, streak=2.0, runs=1.15)  # Chichen Itza: level courses, and streaks that run down from the cornice at the upper edge
    masonry("monument_cornice", 2.0, (0.5, 0.5), (0.20, 0.42), 0.006, 0.026, 23, tone=0.12, hue=0.022, stain=0.72, pits=0.007, wander=0.003, even=0.3, equal=4, top=2.6, small=0.6, streak=3.0)  # upright stones of half a metre, black where the rain stands on them
    masonry("monument_long", 4.0, (4, 4), (0.75, 1.6), 0.004, 0.018, 29, tone=0.07, hue=0.015, stain=0.35, pits=0.006, courses=False, streak=1.0, even=0.6)  # long plain stones, no level joint: steps, sills, smooth walls
    masonry("monument_castle", 4.0, (0.24, 0.37), (0.34, 0.82), 0.005, 0.022, 71, tone=0.14, hue=0.03, stain=0.42, pits=0.006, wander=0.0035, even=0.4, broad=(130, 800), small=0.6, streak=2.0, tints=(((0.86, 0.98, 0.74), 150, 700, 0.8), ((1.22, 1.0, 0.68), 90, 500, 0.7), ((0.62, 0.60, 0.58), 100, 600, 0.6)))  # Bodiam: squared stone under green and ochre lichen
    masonry("monument_brick", 1.3, (0.064, 0.066), (0.20, 0.29), 0.0055, 0.005, 31, tone=0.22, hue=0.05, stain=0.30, pits=0.002, wander=0.0016, mortar=1.0, face=0.4, lean=0.012, even=0.7, big=0.007, lime_rgb=(1.05, 1.75, 2.0))  # thin old bricks in pale lime
    masonry("monument_copper", 2.4, (0.78, 0.82), (0.55, 0.62), 0.004, 0.014, 53, tone=0.05, hue=0.02, stain=0.62, pits=0.0, wander=0.0006, mortar=0.65, face=0.12, lean=0.012, streak=6.0, even=0.7, big=0.0, rust=(1.55, 0.85, 0.75))  # sheets of old copper, rain in long streaks
