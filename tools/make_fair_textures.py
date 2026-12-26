"""Pictures of the fairground, drawn here from nothing: rows of round bulbs in their sockets, panels with scrolls, landscapes as painted on rounding boards.
Usage: python3 tools/make_fair_textures.py      writes bulbs, bulbs_mixed, fair_scroll and three landscapes, fair_painting_1 to 3, into objects/textures
A strip of bulbs is a box or a prism 12 cm wide with `fit`: the bulbs stand in the middle of it, one every 12 cm."""
import os
import numpy as np
from PIL import Image, ImageDraw
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "objects", "textures")
srgb = lambda a: np.where(a <= 0.0031308, a * 12.92, 1.055 * np.maximum(a, 0) ** (1 / 2.4) - 0.055)


def save(name, colour, height, strength, rough, ao):
    dx, dy = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * strength, (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * strength
    v = np.dstack([-dx, dy, np.ones_like(height)])
    normal = v / np.linalg.norm(v, axis=2, keepdims=True) * 0.5 + 0.5
    for tag, a in (("colour", srgb(colour)), ("normal", normal), ("orm", np.dstack([ao, rough, np.ones_like(rough)]))):
        Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255 + 0.5)).save(os.path.join(OUT, f"{name}_{tag}.jpg"), quality=92, subsampling=0, optimize=True)


def bulbs(name, colours, size=256):
    """One bulb in the middle of its square; the pitch is the square."""
    y, x = np.mgrid[0:size, 0:size] / size - 0.5
    r = np.hypot(x, y)
    dome, ring = np.sqrt(np.clip(1 - (r / 0.3) ** 2, 0, 1)), np.exp(-((r - 0.355) / 0.03) ** 2)
    glass = np.clip((0.31 - r) / 0.015, 0, 1)
    shine = 0.62 + 0.38 * dome + 0.5 * np.exp(-(((x + 0.1) ** 2 + (y + 0.12) ** 2) / 0.0022))
    one = [np.dstack([glass * shine * c + (1 - glass) * (0.17 + 0.1 * ring) for c in colour]) for colour in colours]
    n = len(one)
    pic = np.roll(np.roll(np.vstack([np.hstack([one[(i + 2 * j) % n] for i in range(n)]) for j in range(n)]), size // 2, 0), size // 2, 1)
    square = lambda a: np.roll(np.roll(np.tile(a, (n, n)), size // 2, 0), size // 2, 1)
    save(name, pic, square(dome * 0.3 + ring * 0.05) * size, 0.9, square(np.where(glass > 0.5, 0.25, 0.6)), square(1 - 0.5 * np.exp(-((r - 0.32) / 0.02) ** 2)))


def scrolls(size=1024):
    """Leaves and curls in raised gold leaf round an oval field: a quarter of it, mirrored twice."""
    big = size * 2
    im = Image.new("L", (big, big), 0)
    d = ImageDraw.Draw(im)
    def curl(cx, cy, r, start, turns, way, thick):
        points = [(cx + r * (1 - 0.86 * t) * np.cos(start + way * 2 * np.pi * turns * t), cy + r * (1 - 0.86 * t) * np.sin(start + way * 2 * np.pi * turns * t), thick * (1 - 0.7 * t)) for t in np.linspace(0, 1, 220)]
        for x, y, w in points:
            d.ellipse([x - w, y - w, x + w, y + w], fill=255)
        x, y, w = points[-1]
        d.ellipse([x - w * 3.2, y - w * 3.2, x + w * 3.2, y + w * 3.2], fill=255)
    u = big / 1000
    for cx, cy, r, a, t, way, w in ((150, 160, 120, 0.4, 1.3, 1, 15), (330, 110, 86, 3.4, 1.2, -1, 12), (110, 340, 88, 1.8, 1.2, -1, 12), (455, 95, 52, 0.2, 1.1, 1, 9), (95, 460, 52, 1.4, 1.1, 1, 9)):
        curl(cx * u, cy * u, r * u, a, t, way, w * u)
    for k in range(9):  # beads round the oval field
        a = np.pi / 2 * (k + 0.5) / 9
        x, y = 500 - 330 * np.cos(a), 500 - 330 * np.sin(a)
        d.ellipse([(x - 13) * u, (y - 13) * u, (x + 13) * u, (y + 13) * u], fill=255)
    d.rectangle([0, 0, big, 22 * u], fill=255)
    d.rectangle([0, 0, 22 * u, big], fill=255)
    half = im.crop((0, 0, big // 2, big // 2)).resize((size // 2, size // 2), Image.LANCZOS)
    q = np.asarray(half, np.float32) / 255
    full = np.block([[q, q[:, ::-1]], [q[::-1], q[::-1, ::-1]]])
    blur = np.asarray(Image.fromarray(np.uint8(full * 255)).resize((size // 4, size // 4), Image.BOX).resize((size, size), Image.BICUBIC), np.float32) / 255
    y, x = np.mgrid[0:size, 0:size] / size * 2 - 1
    field = 0.36 + 0.16 * np.clip(1 - (x ** 2 + y ** 2) * 1.6, 0, 1)
    c = field * (1 - full) + 0.95 * full
    save("fair_scroll", np.dstack([c, c * (1 - 0.14 * full), c * (1 - 0.42 * full)]), blur * 9, 1.0, 0.5 - 0.15 * full, 0.75 + 0.25 * full)


def noise(rng, h, w, cells, rough=0.55, layers=5):
    """Soft noise between 0 and 1, of several sizes one over the other."""
    out, most = np.zeros((h, w)), 0
    for k in range(layers):
        n = cells * 2 ** k
        a = np.asarray(Image.fromarray(np.float32(rng.random((n + 3, n * w // h + 3)))).resize((w + w // n, h + h // n), Image.BICUBIC))[:h, :w]
        out += a * rough ** k
        most += rough ** k
    return np.clip(out / most * 1.5 - 0.25, 0, 1)


def painting(name, seed, sky, far, near, water, h=512, w=1024):
    """A landscape in oil: sky, ridges that fade with distance, water or meadow, trees dabbed on with a brush."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w] / np.array([h, w])[:, None, None]
    lay = lambda a, c, m: a * (1 - m[..., None]) + np.asarray(c) * m[..., None]
    pic = lay(np.ones((h, w, 3)) * sky[0], sky[1], np.clip(y * 1.9, 0, 1))
    cloud = noise(rng, h, w, 3)
    pic = lay(pic, (1.0, 0.95, 0.88), np.clip((cloud - 0.52) * 3.4, 0, 0.92) * np.clip(1 - y * 1.7, 0, 1))
    pic = lay(pic, (0.62, 0.6, 0.68), np.clip((np.roll(cloud, -9, 0) - cloud) * 7, 0, 0.5) * np.clip(1 - y * 1.9, 0, 1))
    for k in range(4):  # ridges, the far ones pale
        line = 0.4 + 0.055 * k - (0.2 - 0.045 * k) * sum(np.interp(np.arange(w), np.linspace(0, w, 5 * 2 ** j + 1), rng.random(5 * 2 ** j + 1)) * 0.5 ** j for j in range(5)) / 1.4
        shade = noise(rng, h, w, 9)
        c = np.asarray(far) * (1 - k / 4) + np.asarray(near) * 0.7 * (k / 4)
        pic = lay(pic, c, 1.0 * (y > line)) * (1 - (0.42 * (shade - 0.5) * (y > line))[..., None])
    ground = 0.6 + 0.02 * np.sin(x * 5)
    stroke = np.asarray(Image.fromarray(np.uint8(noise(rng, h, w // 8, 24) * 255)).resize((w, h), Image.BICUBIC)) / 255
    if water:
        pic = lay(pic, water, 1.0 * (y > ground)) * (1 + (0.5 * (stroke - 0.45) * (y > ground))[..., None])
        pic = lay(pic, (1, 0.92, 0.74), np.clip((stroke - 0.66) * 6, 0, 1) * (y > ground) * np.exp(-((x - 0.6) / 0.09) ** 2))
    bank = 0.8 + 0.09 * np.sin(x * 4 + seed) if water else ground
    pic = lay(pic, near, 1.0 * (y > bank)) * (1 + (0.6 * (noise(rng, h, w, 20) - 0.5) * (y > bank))[..., None])
    im = Image.fromarray(np.uint8(np.clip(pic, 0, 1) * 255))
    d = ImageDraw.Draw(im)
    for tx, foot, size in sorted(((rng.uniform(0.03, 0.34) if k % 2 else rng.uniform(0.68, 0.97), rng.uniform(0.7, 0.93), rng.uniform(0.2, 0.4)) for k in range(8)), key=lambda t: t[1]):
        cx, fy, r = tx * w, foot * h, size * h / 2
        lobes = [(0, 0.1, 0.75)] + [(rng.uniform(-0.75, 0.75), rng.uniform(-0.35, 0.5), rng.uniform(0.35, 0.6)) for _ in range(5)]
        d.line([(cx, fy), (cx + 0.06 * r, fy - 1.5 * r)], fill=(58, 40, 26), width=max(3, int(r * 0.12)))
        for n in range(900):  # dabs, dark below and on the right, light where the sun falls
            a, q = rng.uniform(0, 2 * np.pi), rng.random() ** 0.6
            lobe = lobes[n % len(lobes)]
            px, py = cx + (lobe[0] + np.cos(a) * q * lobe[2]) * r, fy - (1.6 + lobe[1]) * r + np.sin(a) * q * r * 0.75 * lobe[2]
            sun = np.clip(0.55 - 0.45 * np.cos(a - 0.8) * q + rng.normal(0, 0.14), 0.1, 1.2) * (0.3 + 0.7 * n / 900)
            b = rng.uniform(0.035, 0.085) * r
            d.ellipse([px - b, py - b * 0.7, px + b, py + b * 0.7], fill=tuple(int(np.clip(v * 255 * (0.45 + 1.0 * sun), 0, 255)) for v in np.asarray(near) * (1.0, 1.0, 0.8)))
    c = np.asarray(im, np.float32) / 255
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    save(name, c, noise(rng, h, w, 40, 0.6, 3), 1.2, np.full((h, w), 0.5), np.ones((h, w)))


bulbs("bulbs", [(1, 1, 1)])
bulbs("bulbs_mixed", [(1.0, 0.16, 0.1), (1.0, 0.72, 0.14), (0.12, 0.42, 1.0), (0.14, 0.85, 0.3)])
scrolls()
painting("fair_painting_1", 3, ((0.36, 0.56, 0.78), (0.93, 0.86, 0.74)), (0.55, 0.62, 0.74), (0.34, 0.46, 0.16), (0.34, 0.52, 0.6))
painting("fair_painting_2", 11, ((0.45, 0.5, 0.72), (0.98, 0.74, 0.5)), (0.66, 0.56, 0.62), (0.4, 0.42, 0.16), (0.52, 0.5, 0.56))
painting("fair_painting_3", 29, ((0.3, 0.52, 0.78), (0.86, 0.9, 0.86)), (0.5, 0.6, 0.62), (0.42, 0.52, 0.18), None)
