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
        c = c / (c * stone[..., None]).sum((0, 1)) * stone.sum() * 0.5
    save(name, c, n, np.clip(0.5 + 0.04 * rough - 0.05 * (grey - 1), 0.35, 0.62), ao, True) if lime_rgb[2] > 1 else save(name, c, n, np.clip(0.5 + 0.04 * rough - 0.05 * (grey - 1), 0.35, 0.62), ao)


def save(name, c, n, rough, ao, own=False):
    """`own`: the colours carry their own measure (0.5 = as light as the material says) and are not evened."""
    for _ in () if own else range(2):
        c = np.clip(c / c.mean((0, 1)) * 0.5, 0, 1)
    c = np.clip(c, 0, 1)
    for tag, a, q in (("colour", c, 88), ("normal", n, 90), ("orm", np.dstack([ao, rough / rough.mean() * 0.5, np.ones_like(ao)]), 86)):
        small = np.clip(a.reshape(S // 2, 2, S // 2, 2, 3).mean((1, 3)), 0, 1)
        Image.fromarray(np.uint8((srgb(small) if tag == "colour" else small) * 255 + 0.5)).save(os.path.join(OUT, f"{name}_{tag}.jpg"), quality=q, optimize=True)
    print(name, np.round(c.mean((0, 1)), 3))


def castle(name, seed, heights, ratio, joint, wander, wear, tone, eaten=0.12, split=0.28, corner=(0.02, 0.06), holes=False, only_base=False, tile=6.0):
    """The wall of a castle, six metres of it: courses of very different height, stones cut and set by hand, some eaten back, some dark or reddish, over them the patches of centuries that do not mind the stones.
    Three pictures of one bond that go over into one another upwards: `_foot` (green and dark at its lower edge), the wall itself, `_high` (black at its upper edge, with runs below the string course)."""
    if ONLY and name not in ONLY:
        return
    rng, P, src = np.random.default_rng(seed), S / tile, picture("rock")
    yy, xx = np.mgrid[0:S, 0:S]
    x = (xx + wander * P * band(rng, 60, 420) + 0.3 * wander * P * band(rng, 12, 60)) % S
    y = (yy + wander * P * band(rng, 60, 520) + 0.3 * wander * P * band(rng, 12, 60)) % S
    rows = cut(rng, heights[0] * P, heights[1] * P)
    edges = np.concatenate([[0], np.cumsum(rows)])
    r = np.clip(np.searchsorted(edges, y, "right") - 1, 0, len(rows) - 1)
    u, v, wide, high, block, many = (np.zeros((S, S), np.float32) for _ in range(4)), None, None, None, np.zeros((S, S), int), 0
    u, v, wide, high = u
    for k, tall in enumerate(rows):
        w = cut(rng, max(0.12 * P, ratio[0] * tall), min(0.95 * P, ratio[1] * tall))
        e, start, on = np.concatenate([[0], np.cumsum(w)]), rng.uniform(0, S), r == k
        q = (x[on] - start) % S
        b = np.clip(np.searchsorted(e, q, "right") - 1, 0, len(w) - 1)
        up = y[on] - edges[k]
        two = np.where((rng.random(len(w)) < split) & (tall > 0.28 * P), rng.uniform(0.36, 0.64, len(w)), 0.0)[b] * tall  # a tall course is made up of two stones here and there
        lower = up > two
        u[on], wide[on], v[on], high[on], block[on] = q - e[b], w[b], np.where(lower, up - two, up), np.where(lower, tall - two, two), many + 2 * b + lower
        many += 2 * len(w)
    big = rng.uniform(*corner, many)[block] * P
    du, dv = np.minimum(u, wide - u), np.minimum(v, high - v)
    d = np.where((du < big) & (dv < big), big - np.hypot(np.maximum(big - du, 0), np.maximum(big - dv, 0)), np.minimum(du, dv)) / P
    lot = rng.random(many)
    rough, fine = band(rng, 5, 40), band(rng, 2, 9)
    j = joint * (1 + 0.4 * band(rng, 10, 70)) + 1.6 * joint * soft(band(rng, 50, 260), 0.5, 1.5) + 0.0010 * fine
    stone, fall = soft(d, j, j + 0.004), soft(d, j, j + wear * np.clip(1 + 0.6 * band(rng, 16, 90), 0.3, 3))
    ou, ov, k = rng.integers(0, 1024, many)[block], rng.integers(0, 1024, many)[block], 512 / P
    skin = src[(np.int64(yy * k) + ov) % 1024, (np.int64(xx * k) + ou) % 1024]
    skin = 1 + (skin / skin.mean((0, 1)) - 1) * 0.6
    grey = skin.mean(2)
    own = np.exp(rng.normal(0, tone, many)) * np.where(lot < 0.08, 0.64, np.where(lot > 0.90, 1.16, 1.0))
    c = skin * (own[block] * (1 + 0.06 * rough))[..., None]
    red = ((lot > 0.10) & (lot < 0.17)).astype(float)
    hue = np.maximum(rng.normal(0, 0.035, many), -0.02)
    c = c * np.dstack([1 + 0.12 * red[block] + hue[block], 1 - 0.05 * red[block], 1 - 0.16 * red[block] - hue[block]])
    back = ((lot > 0.20) & (lot < 0.20 + eaten)).astype(float)[block]  # the stones that are eaten back
    c *= (0.70 + 0.30 * fall)[..., None] * (1 - 0.42 * back * np.exp(-np.maximum(v / P - j, 0) / 0.035) - 0.10 * back)[..., None]
    lime = 0.40 * (1 + 0.10 * fine + 0.14 * rough)
    c = c * stone[..., None] + (lime * (1 - stone))[..., None] * np.array([1.0, 0.95, 0.86])
    pit = soft(band(rng, 3, 13) + 0.5 * band(rng, 40, 200) + 0.7 * back, 1.7, 2.6) * stone
    c *= (1 - 0.45 * pit)[..., None]
    hole = np.zeros((S, S))
    if holes:  # where the scaffolding stood: square holes in rows
        for a in range(3):
            for b in range(4):
                cx, cy, q = (b + 0.25 + 0.5 * (a % 2) + rng.uniform(-0.05, 0.05)) * S / 4, (a + 0.5 + rng.uniform(-0.02, 0.02)) * S / 3, rng.uniform(0.05, 0.07) * P
                hole = np.maximum(hole, 1 - soft(np.maximum(np.abs((xx - cx + S / 2) % S - S / 2), np.abs((yy - cy + S / 2) % S - S / 2)) + 1.5 * rough, q, q + 5))
        c *= (1 - 0.93 * hole)[..., None]
    # patches of one to four metres, over stones and joints alike
    wash = lambda c, rgb, k: c * (1 + (np.array(rgb) - 1) * k[..., None])
    broad = lambda: band(rng, 230, 1300)
    c = wash(c, (1.20, 1.00, 0.66), 0.85 * soft(broad() + 0.18 * rough, 0.25, 1.4))
    c = wash(c, (0.66, 0.67, 0.65), 0.85 * soft(broad() + 0.25 * rough + 0.15 * band(rng, 20, 120, 3), 0.35, 1.5))
    c = wash(c, (0.84, 0.97, 0.70), 0.75 * soft(broad() + 0.18 * rough, 0.3, 1.4))
    blot = soft(band(rng, 26, 80) + 0.55 * band(rng, 200, 900) + 0.12 * fine, 1.55, 1.95) * stone
    pale = lambda c, k: c * (1 - k)[..., None] + np.array([1.42, 1.41, 1.26]) * (k * (1 + 0.10 * rough))[..., None]
    h = fall * (0.012 + rng.normal(0, 0.004, many)[block]) - 0.022 * back * fall + (grey - 1) * 0.005 + rough * 0.0012 + fine * 0.0004 - pit * 0.008 - 0.05 * hole
    h += fall * ((2 * u - wide) * rng.normal(0, 0.012, many)[block] + (2 * v - high) * rng.normal(0, 0.012, many)[block]) / P * 0.5
    H = h * P
    dx, dy = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) * 0.5, (np.roll(H, -1, 0) - np.roll(H, 1, 0)) * 0.5
    n = np.dstack([-dx, dy, np.ones_like(h)])
    n = n / np.linalg.norm(n, axis=2, keepdims=True) * 0.5 + 0.5
    ao, dull = np.clip(0.42 + 0.58 * soft(d, 0, joint + wear), 0, 1) * (1 - 0.4 * pit), np.clip(0.5 + 0.04 * rough, 0.35, 0.62)
    base = pale(c, 0.62 * blot)
    scale = 0.5 / base.mean((0, 1)).mean()  # one measure for the three: dark is dark
    save(name, base * scale, n, dull, ao, True)
    if only_base:
        return
    up = 1 - yy / S  # 0 at the lower edge of the picture, 1 at the upper
    lump, streak = band(rng, 120, 800), band(rng, 14, 120, 7)
    black = soft(up + 0.085 * lump + 0.045 * streak + 0.02 * rough, 0.30, 0.68)
    f1, col = np.fft.fftfreq(S), np.int64(xx + 0.02 * P * band(rng, 40, 260, 3)) % S
    line = lambda size: (lambda a: (a - a.mean()) / a.std())(np.fft.ifft(np.fft.fft(rng.standard_normal(S)) * np.exp(-2 * (np.pi * size * P) ** 2 * f1 ** 2)).real)
    for size, share, low, long in ((0.03, 0.45, 0.10, 0.36), (0.07, 0.6, 0.12, 0.46), (0.17, 0.6, 0.12, 0.42)):  # runs from the string course, which stands at 0.62 of the picture
        a, b = line(size), line(size * 1.4)
        fade = np.clip(1 - np.maximum(0.62 - up, 0) / (low + (long - low) * soft(b, -1.2, 1.6))[col], 0, 1) * (up < 0.64)
        black = np.maximum(black, share * soft(a[col] + 0.15 * rough + 0.1 * fine, 0.3, 1.1) * fade ** 0.8)
    soot = c.mean(2, keepdims=True) * np.array([0.330, 0.335, 0.325]) + 0.35 * c * 0.33
    save(name + "_high", pale(c * (1 - 0.92 * black)[..., None] + soot * (0.92 * black)[..., None], 0.62 * blot * (1 - 0.35 * black)) * scale, n, dull, ao, True)
    damp, tide = soft(0.50 - up + 0.075 * lump + 0.03 * rough, 0.0, 0.34), soft(0.085 - up + 0.012 * lump + 0.010 * rough, 0.0, 0.05)
    save(name + "_foot", pale(wash(wash(c, (0.62, 0.74, 0.50), 0.85 * damp), (0.46, 0.46, 0.44), 0.9 * tide), 0.62 * blot * (1 - 0.6 * tide)) * scale, n, dull, ao, True)


def plain_tiles():
    """Old plain tiles, each of its own fire: orange, yellow, brown, a grey one with lichen; each lies a little askew over the next."""
    if ONLY and "monument_tiles" not in ONLY:
        return
    rng, m, tall, wide = np.random.default_rng(113), 3.0, 20, 17
    yy, xx = np.mgrid[0:S, 0:S]
    r = np.int64(yy / S * tall)
    shift = 0.5 * (r % 2) + rng.uniform(-0.08, 0.08, tall)[r]
    q = (xx / S * wide + shift) % wide
    b = np.int64(q)
    n = r * wide + b
    off = rng.normal(0, 0.045, tall * wide)[n] + rng.normal(0, 0.05, tall * wide)[n] * (q % 1 - 0.5)  # its lower edge is not in line
    t = yy / S * tall % 1 + off
    side = np.minimum(q % 1, 1 - q % 1) * m / wide
    lot = rng.random(tall * wide)[n]
    c = np.ones((S, S, 1)) * np.array([1.0, 1.0, 1.0])
    for lo, hi, rgb in ((0.0, 0.14, (1.22, 1.32, 1.30)), (0.14, 0.30, (0.62, 0.66, 0.78)), (0.30, 0.38, (0.68, 0.98, 1.55)), (0.38, 0.50, (1.10, 0.86, 0.72))):
        c = np.where(((lot >= lo) & (lot < hi))[..., None], np.array(rgb), c)
    rough, fine = band(rng, 5, 50), band(rng, 2, 9)
    c = c * (np.exp(rng.normal(0, 0.13, tall * wide)[n]) * (1 + 0.06 * rough + 0.03 * fine))[..., None]
    c *= (1 - 0.35 * soft(band(rng, 200, 1100) + 0.3 * rough, 0.5, 1.7))[..., None]
    spot = soft(band(rng, 8, 34) + 0.6 * band(rng, 100, 700), 1.7, 2.2) * 0.6
    c = c * (1 - spot)[..., None] + np.array([0.95, 1.45, 1.9]) * spot[..., None]
    gap = np.maximum(1 - soft(side, 0.002, 0.007), np.exp(-np.maximum(t, 0) / 0.05) * 0.9)
    c *= (1 - 0.72 * gap)[..., None]
    h = 0.016 * np.clip(t, 0, 1) + 0.0012 * rough - 0.006 * (1 - soft(side, 0.001, 0.008)) + rng.normal(0, 0.05, tall * wide)[n] * (q % 1 - 0.5) * 0.06
    H = h * S / m
    dx, dy = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) * 0.5, (np.roll(H, -1, 0) - np.roll(H, 1, 0)) * 0.5
    v = np.dstack([-np.clip(dx, -1.5, 1.5), np.clip(dy, -1.5, 1.5), np.ones_like(h)])
    save("monument_tiles", c / c.mean() * 0.5, v / np.linalg.norm(v, axis=2, keepdims=True) * 0.5 + 0.5, np.clip(0.5 + 0.03 * rough, 0.4, 0.6), 1 - 0.5 * gap, True)


WHITE, GREEN, ROSE, DARK = "#dcd3c2", "#34493c", "#b98478", "#17140f"


class Marble:
    """A panel of inlaid marble as a picture of its own (card_inlay_*.png), stretched over the panel it is made for. Coordinates in shares of its width; y runs up."""
    def __init__(self, tall, ground=WHITE, wide=512):
        from PIL import ImageDraw
        self.k, self.tall, self.w = 4 * wide, tall, wide
        self.im = Image.new("RGB", (self.k, int(self.k * tall)), ground)
        self.d = ImageDraw.Draw(self.im)

    def p(self, pts, fill):
        self.d.polygon([(x * self.k, (self.tall - y) * self.k) for x, y in pts], fill=fill)

    def r(self, x0, y0, x1, y1, fill):
        self.p([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], fill)

    def frame(self, at, wide, fill, inside):
        self.r(at, at, 1 - at, self.tall - at, fill), self.r(at + wide, at + wide, 1 - at - wide, self.tall - at - wide, inside)

    def star(self, x, y, r, n, fill, inner=0.45, turn=0.0):
        self.p([(x + r * (1 if k % 2 == 0 else inner) * np.sin(np.pi * k / n + turn), y + r * (1 if k % 2 == 0 else inner) * np.cos(np.pi * k / n + turn)) for k in range(2 * n)], fill)

    def ogive(self, x, y, hw, hs, fill, sharp=2.0):
        """A pointed arch; `sharp`: the radius of its arcs in half widths."""
        R, a = sharp * hw, np.arccos((sharp - 1) / sharp)
        right = [(x + hw - R + R * np.cos(t), y + hs + R * np.sin(t)) for t in np.linspace(0, a, 24)]
        self.p([(x - hw, y), (x + hw, y), *right, *[(2 * x - u, v) for u, v in right[::-1]]], fill)

    def foil(self, x, y, r, n, fill, turn=0.0):
        for k in range(n):
            a = 2 * np.pi * k / n + turn
            u, v, q = (x + 0.55 * r * np.sin(a)) * self.k, (self.tall - y - 0.55 * r * np.cos(a)) * self.k, 0.5 * r * self.k
            self.d.ellipse((u - q, v - q, u + q, v + q), fill=fill)
        u, v, q = x * self.k, (self.tall - y) * self.k, 0.3 * r * self.k
        self.d.ellipse((u - q, v - q, u + q, v + q), fill=fill)

    def layers(self, name, seed, slabs=0.0):
        """One picture for each colour (_g green, _r rose, _d dark), pale on nothing: the material of the card gives it its colour, and where the drawing is white the wall is seen. `slabs`: how high the slabs are, each of its own tone."""
        rng, size = np.random.default_rng(seed), (self.w, max(8, int(self.w * self.tall)))
        tone = band(rng, 60, 500)[: size[1], : size[0]] * 0.05
        if slabs:
            rows, cols = int(self.tall / slabs) + 2, 5
            y, x = np.mgrid[0:size[1], 0:size[0]]
            r = np.int64(y / self.w / slabs)
            tone = tone + rng.normal(0, 0.11, (rows, cols))[r, np.int64(x / size[0] * 2 + 0.5 * (r % 2))] - 0.10 * (np.abs(y / self.w / slabs - np.round(y / self.w / slabs)) < 0.012 / slabs)
        light = np.round(srgb(np.clip(0.5 * (1 + tone), 0, 1)) * 48) / 48
        full = np.asarray(self.im)
        for tag, colour in (("g", GREEN), ("r", ROSE), ("d", DARK)):
            mask = (full == np.array(Image.new("RGB", (1, 1), colour).getpixel((0, 0)))).all(2)
            if mask.any():
                a = np.asarray(Image.fromarray(np.uint8(mask * 255)).resize(size, Image.LANCZOS))
                Image.fromarray(np.dstack([np.uint8(light * 255)] * 3 + [a])).save(os.path.join(OUT, f"card_{name}_{tag}.png"), optimize=True)
        print(name, size)


def florentine():
    """The inlaid work of the marble tower, drawn in white, green and rose: panels, bands, and its windows and cornice as they are seen from farther away."""
    if ONLY and "florentine" not in ONLY:
        return
    def narrow(m, x, y, w, H):
        """A tall narrow panel: green, white, green, and a rose field with a small lozenge at its middle."""
        q = lambda at, c: m.r(x + at * w, y + at * w, x + w - at * w, y + H - at * w, c)
        q(0, GREEN), q(0.09, WHITE), q(0.22, GREEN), q(0.275, ROSE)
        for r, c in ((0.17, WHITE), (0.10, GREEN)):
            m.star(x + w / 2, y + H / 2, r * w, 2, c, 0.72)
        for v in (0.55 * w, H - 0.55 * w):
            m.star(x + w / 2, y + v, 0.10 * w, 4, WHITE, 0.4)
    m = Marble(7.0, WHITE, 256)
    for y in (0, 3.58):  # white with green frames, and a narrow rose field in the middle
        q = lambda at, c, side=None: m.r(side or at, y + at, 1 - (side or at), y + 3.42 - at, c)
        q(0, GREEN), q(0.09, WHITE), q(0.19, GREEN), q(0.235, WHITE), q(0.40, ROSE, 0.335)
        m.star(0.5, y + 1.71, 0.26, 2, WHITE, 0.72), m.star(0.5, y + 1.71, 0.19, 2, GREEN, 0.72), m.star(0.5, y + 1.71, 0.10, 2, WHITE, 0.72)
    m.layers("inlay_pair", 1, 0.55)
    m = Marble(1.46, WHITE, 1024)
    [narrow(m, x, k * 0.49, 0.10, 0.48) for x in (0.004, 0.896) for k in range(3)]
    m.layers("inlay_sides", 15, 0.12)
    m = Marble(1.5, GREEN)  # a panel with a lozenge
    m.frame(0.05, 0.0, WHITE, WHITE), m.frame(0.14, 0.03, GREEN, ROSE)
    for r, c in ((0.31, WHITE), (0.265, GREEN), (0.225, WHITE), (0.19, GREEN)):
        m.p([(0.5, 0.75 - r * 1.5), (0.5 + r, 0.75), (0.5, 0.75 + r * 1.5), (0.5 - r, 0.75)], c)
    m.star(0.5, 0.75, 0.10, 4, WHITE, 0.4)
    for x in (0.24, 0.76):
        for y in (0.27, 1.23):
            m.star(x, y, 0.045, 4, WHITE, 0.4)
    m.layers("inlay_lozenge", 2, 0.5)
    m = Marble(1.5, GREEN)  # the same with a six-sided field
    m.frame(0.05, 0.0, WHITE, WHITE), m.frame(0.14, 0.03, GREEN, WHITE)
    six = lambda r: [(0.5 + r * np.sin(np.pi * k / 3), 0.75 + r * 1.35 * np.cos(np.pi * k / 3)) for k in range(6)]
    m.p(six(0.33), GREEN), m.p(six(0.295), WHITE), m.p(six(0.255), ROSE), m.star(0.5, 0.75, 0.15, 6, WHITE, 0.5), m.star(0.5, 0.75, 0.09, 6, GREEN, 0.5)
    m.layers("inlay_six", 3, 0.5)
    for name, field, seed in (("inlay_niche", ROSE, 4), ("inlay_niche_green", GREEN, 5)):  # a niche under a pointed arch
        m = Marble(2.0, GREEN)
        m.frame(0.045, 0.0, WHITE, WHITE), m.frame(0.12, 0.028, GREEN, WHITE)
        m.ogive(0.5, 0.24, 0.27, 0.98, GREEN), m.ogive(0.5, 0.275, 0.235, 0.945, WHITE), m.ogive(0.5, 0.31, 0.185, 0.90, field)
        m.foil(0.5, 1.24, 0.12, 4, WHITE), m.foil(0.5, 1.24, 0.085, 4, field if field == GREEN else ROSE)
        for x in (0.235, 0.765):
            m.star(x, 1.69, 0.06, 4, ROSE, 0.45)
        m.layers(name, seed, 0.45)
    # the field over a window: white, green lines in steep triangles one in another, a row of teeth along the gable, small rose hearts
    for name, H, top, seed in (("inlay_gable", 1.5, 0.80, 6), ("inlay_gable_top", 1.08, 0.66, 7)):
        m = Marble(H, WHITE, 1024)
        apex, foot = top * H, 0.015
        def nest(A, B, C, rings):
            sides = [np.hypot(*(np.subtract(q, p))) for p, q in ((B, C), (C, A), (A, B))]
            mid = sum(np.multiply(p, s) for p, s in zip((A, B, C), sides)) / sum(sides)
            for s, c in rings:
                m.p([tuple(mid + (np.array(p) - mid) * s) for p in (A, B, C)], c)
        m.r(0, 0, 1, H, GREEN), m.r(0.018, 0.0, 0.982, H - 0.018, WHITE)
        slope = lambda f, out=0.0: (0.5 - 0.5 * (1 - 2 * foot) * (1 - f) - out, apex * f)
        for side in (0, 1):
            turn = (lambda q: (1 - q[0], q[1])) if side else (lambda q: q)
            corner = [turn((0.035, 0.10 * H)), turn((0.035, H - 0.035)), turn((0.485, H - 0.035))]
            nest(*corner, ((1.0, GREEN), (0.87, WHITE), (0.72, GREEN), (0.60, WHITE), (0.42, ROSE)))
            n = 15
            for k in range(n):  # teeth
                p0, p1 = slope(k / n), slope((k + 1) / n)
                m.p([turn(p0), turn(p1), turn((p0[0] - 0.022, p1[1] - 0.012))], GREEN)
        m.p([slope(0), (0.5, apex), (1 - slope(0)[0], 0)], WHITE)  # under the gable
        nest((0.5, apex * 0.90), (0.5 - 0.40 * 0.42, apex * 0.50), (0.5 + 0.40 * 0.42, apex * 0.50), ((1.0, GREEN), (0.80, WHITE), (0.0, WHITE)))
        m.foil(0.5, apex * 0.615, 0.050, 4, GREEN), m.foil(0.5, apex * 0.615, 0.034, 4, ROSE)
        m.layers(name, seed, 0.2)
    # bands: eight-pointed stars, small lozenges, a row of small arches; four to a picture, or two where there is less room
    for many, tag in ((4, ""), (2, "_short")):
        k = 1 / many
        m = Marble(k, WHITE, 1024 if many == 4 else 512)
        for i in range(many):
            x, y = (i + 0.5) * k, 0.5 * k
            m.star(x, y, 0.40 * k, 4, GREEN, 0.54), m.star(x, y, 0.40 * k, 4, GREEN, 0.54, np.pi / 4), m.star(x, y, 0.25 * k, 4, WHITE, 0.5), m.star(x, y, 0.14 * k, 4, ROSE, 0.6)
        for i in range(many + 1):
            [m.star(i * k, y, 0.13 * k, 2, ROSE, 0.7) for y in (0.22 * k, 0.78 * k)]
        m.r(0, 0, 1, 0.05 * k, GREEN), m.r(0, 0.95 * k, 1, k, GREEN)
        m.layers("band_stars" + tag, 8)
    m = Marble(0.25, WHITE, 1024)
    for i in range(4):
        for a, b in ((0.0, 0.0), (0.125, 0.0)):
            x, y = i * 0.25 + 0.0625 + a, 0.125
            for r, c in ((0.060, GREEN), (0.046, WHITE), (0.036, ROSE if a else GREEN), (0.016, WHITE)):
                m.p([(x + r, y), (x, y + 1.45 * r), (x - r, y), (x, y - 1.45 * r)], c)
    m.r(0, 0, 1, 0.012, GREEN), m.r(0, 0.238, 1, 0.25, GREEN)
    m.layers("band_lozenge", 9)
    m = Marble(0.25, WHITE, 1024)
    m.r(0, 0, 1, 0.012, GREEN), m.r(0, 0.238, 1, 0.25, GREEN), m.r(0, 0.028, 1, 0.038, ROSE)
    for i in range(12):
        x = (i + 0.5) / 12
        m.ogive(x, 0.05, 0.034, 0.10, GREEN), m.ogive(x, 0.05, 0.025, 0.10, ROSE if i % 2 else WHITE), m.star(x - 1 / 24, 0.215, 0.012, 4, ROSE, 0.4)
    m.layers("band_arcade", 10)
    # windows as they are seen from farther away: only what is dark in them
    for name, tall, breast, xs, half, eyes, seed in (("window_twin", 3.6, 0.68, (0.25, 0.75), 0.20, ((0.5, 0.31, 0.17),), 11), ("window_triple", 2.55, 0.46, (0.17, 0.5, 0.83), 0.135, ((0.34, 0.21, 0.10), (0.66, 0.21, 0.10), (0.5, 0.37, 0.105)), 12)):
        m, spring = Marble(tall, WHITE), tall - 0.5
        [m.ogive(x, breast, half, spring - breast - (0.28 if len(xs) == 2 else 0.16), DARK) for x in xs]
        for x, y, r in eyes:
            m.foil(x, spring + (0.21 if len(xs) == 2 else y - 0.02), r, 4, DARK)
        for q in (-0.33, 0, 0.33):
            m.foil(0.5 + q, breast / 2, min(0.36 * breast, 0.13), 4, DARK)
        m.layers(name, seed)
    m, q = Marble(0.262, WHITE, 1024), 1 / 14  # between the corbels
    for i in range(14):
        x = (i + 0.5) * q
        m.p([(x - 0.31 * q, 0.0), (x + 0.31 * q, 0.0), (x + 0.36 * q, 0.150), (x + 0.36 * q, 0.175), (x - 0.36 * q, 0.175), (x - 0.36 * q, 0.150)], DARK)
        m.foil(x, 0.180, 0.42 * q, 3, DARK, 0.0), m.ogive(x, 0.176, 0.17 * q, 0.014, DARK)
    m.layers("cornice", 13)
    m = Marble(0.084, WHITE, 1024)
    [m.foil((i + 0.5) * q, 0.042, 0.030, 4, DARK) for i in range(14)]
    m.layers("parapet", 14)


if __name__ == "__main__":
    florentine()
    masonry("monument_ashlar", 3.6, (0.27, 0.42), (0.42, 0.95), 0.005, 0.020, 5, even=0.75)        # Bodiam: squared stone, no two courses alike
    masonry("monument_blocks", 4.0, (0.30, 0.37), (0.42, 0.78), 0.005, 0.024, 11, tone=0.12, hue=0.022, stain=0.16, pits=0.007, wander=0.003, even=0.0, broad=(150, 900), small=0.45, streak=2.0, runs=1.15)  # Chichen Itza: level courses, and streaks that run down from the cornice at the upper edge
    masonry("monument_cornice", 2.0, (0.5, 0.5), (0.20, 0.42), 0.006, 0.026, 23, tone=0.12, hue=0.022, stain=0.72, pits=0.007, wander=0.003, even=0.3, equal=4, top=2.6, small=0.6, streak=3.0)  # upright stones of half a metre, black where the rain stands on them
    masonry("monument_long", 4.0, (4, 4), (0.75, 1.6), 0.004, 0.018, 29, tone=0.07, hue=0.015, stain=0.35, pits=0.006, courses=False, streak=1.0, even=0.6)  # long plain stones, no level joint: steps, sills, smooth walls
    castle("monument_castle", 71, (0.15, 0.45), (0.9, 2.5), 0.0055, 0.0085, 0.022, 0.13)  # Bodiam: squared stone
    castle("monument_rubble", 97, (0.09, 0.24), (0.9, 2.8), 0.0075, 0.016, 0.026, 0.20, eaten=0.18, split=0.0, corner=(0.02, 0.05))  # Harlech: field stones, hardly squared
    castle("monument_putlog", 131, (0.08, 0.19), (1.0, 3.0), 0.0085, 0.018, 0.030, 0.17, eaten=0.22, split=0.0, corner=(0.02, 0.05), holes=True, only_base=True)  # Carcassonne: small rough stones, the holes of the scaffolding
    plain_tiles()
    masonry("monument_brick", 1.3, (0.064, 0.066), (0.20, 0.29), 0.0055, 0.005, 31, tone=0.22, hue=0.05, stain=0.30, pits=0.002, wander=0.0016, mortar=1.0, face=0.4, lean=0.012, even=0.7, big=0.007, lime_rgb=(1.05, 1.75, 2.0))  # thin old bricks in pale lime
    masonry("monument_copper", 2.4, (0.78, 0.82), (0.55, 0.62), 0.004, 0.014, 53, tone=0.05, hue=0.02, stain=0.62, pits=0.0, wander=0.0006, mortar=0.65, face=0.12, lean=0.012, streak=6.0, even=0.7, big=0.0, rust=(1.55, 0.85, 0.75))  # sheets of old copper, rain in long streaks
    masonry("monument_slabs", 4.0, (0.55, 0.75), (0.9, 1.7), 0.0012, 0.003, 83, tone=0.045, hue=0.012, stain=0.14, pits=0.0, wander=0.0004, mortar=0.72, face=0.12, lean=0.002, even=0.6, big=0.0)  # smooth slabs of white marble, nearly without joints
