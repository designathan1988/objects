"""Pictures of the fairground, drawn here from nothing: rows of round bulbs in their sockets, and painted panels with scrolls.
Usage: python3 tools/make_fair_textures.py      writes bulbs, bulbs_mixed and fair_scroll into objects/textures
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


bulbs("bulbs", [(1, 1, 1)])
bulbs("bulbs_mixed", [(1.0, 0.16, 0.1), (1.0, 0.72, 0.14), (0.12, 0.42, 1.0), (0.14, 0.85, 0.3)])
scrolls()
