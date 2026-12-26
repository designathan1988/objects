"""Pictures for the rides, drawn here from nothing: the twist of a brass pole, the painted checks of a step, sheets of a rink's floor.
Usage: python3 tools/make_ride_textures.py      writes twist, checks_red, checks_blue, rink_floor and the picture card_mesh.png into objects/textures
A twisted pole is a `cyl` with `fit`, its radius tile_m / (2 pi): the twist then closes round it. Checks go on a riser as tall as tile_m."""
import os
import numpy as np
from PIL import Image
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "objects", "textures")
srgb = lambda a: np.where(a <= 0.0031308, a * 12.92, 1.055 * np.maximum(a, 0) ** (1 / 2.4) - 0.055)
linear = lambda text: np.array([((int(text[k:k + 2], 16) / 255 + 0.055) / 1.055) ** 2.4 for k in (0, 2, 4)])


def save(name, colour, height, strength, rough, ao):
    dx, dy = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * strength, (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * strength
    v = np.dstack([-dx, dy, np.ones_like(height)])
    normal = v / np.linalg.norm(v, axis=2, keepdims=True) * 0.5 + 0.5
    for tag, a in (("colour", srgb(colour)), ("normal", normal), ("orm", np.dstack([ao, rough, np.ones_like(rough)]))):
        Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255 + 0.5)).save(os.path.join(OUT, f"{name}_{tag}.jpg"), quality=92, subsampling=0, optimize=True)


def twist(size=256):
    """Two round strands wound about each other; their lie is 45 degrees."""
    y, x = np.mgrid[0:size, 0:size] / size
    swell = np.abs(np.sin(2 * np.pi * (x + y)))
    c = (0.12 + 0.5 * swell ** 0.7)
    save("twist", np.dstack([c, c * (0.9 + 0.1 * swell), c * (0.72 + 0.28 * swell)]), swell ** 0.6 * size * 0.09, 0.9, 0.55 - 0.3 * swell, 0.45 + 0.55 * swell)


def checks(name, ground, size=256):
    """A white square on a coloured ground, a gold line above and below it."""
    y, x = np.mgrid[0:size, 0:size] / size
    white, line = (np.abs(x - 0.5) < 0.26) & (np.abs(y - 0.5) < 0.27), (np.abs(np.abs(y - 0.5) - 0.41) < 0.022)
    c = np.where(white[..., None], linear("f4ede0"), np.where(line[..., None], linear("d9a63a"), linear(ground))) * 0.5
    save(name, c, np.where(white, 1.0, 0.0), 0.25, np.full_like(x, 0.42), np.ones_like(x))


def rink(size=1024):
    """Steel sheets of 1 x 2 m laid in rows, polished by the cars, with countersunk screws along their edges and the marks of many wheels."""
    rng = np.random.default_rng(5)
    y, x = np.mgrid[0:size, 0:size] / size * 2.0
    column = (x > 1).astype(int)
    along = (y + column) % 2.0
    edge = np.minimum(np.minimum(x % 1.0, 1 - x % 1.0), np.minimum(along, 2 - along))
    small = lambda n: np.asarray(Image.fromarray(np.float32(np.tile(rng.random((n, n)), (3, 3)))).resize((size * 3, size * 3), Image.BICUBIC))[size:2 * size, size:2 * size]
    c = 0.47 + 0.1 * (small(6) - 0.5) + 0.07 * (small(48) - 0.5) + np.where(column == 1, 0.03, 0.0)
    for _ in range(46):  # arcs left by tyres; each is drawn where it wraps round the tile as well
        cx, cy, r, w, a0, span, dark = *rng.random(2) * 2, 0.4 + rng.random() * 0.9, 0.006 + rng.random() * 0.012, rng.random() * 2 * np.pi, 0.5 + rng.random() * 1.6, 0.03 + rng.random() * 0.09
        for ox in (-2, 0, 2):
            for oy in (-2, 0, 2):
                dx, dy = x - cx - ox, y - cy - oy
                c = c - dark * np.exp(-((np.hypot(dx, dy) - r) / w) ** 2) * (((np.arctan2(dy, dx) - a0) % (2 * np.pi)) < span)
    joint = np.exp(-(edge / 0.005) ** 2)
    c = c * (1 - 0.75 * joint)
    screw = np.zeros_like(x)
    for u in (0.035, 0.965):
        for v in np.arange(0.1, 2.0, 0.3):
            screw = np.maximum(screw, np.exp(-(np.hypot(x % 1.0 - u, along - v) / 0.011) ** 4))
    c = c * (1 - 0.45 * screw)
    save("rink_floor", np.dstack([c, c, c]), (1 - joint) * 2 - screw, 0.8, np.clip(0.34 + 0.25 * (small(24) - 0.5) + 0.3 * joint, 0.1, 1), 1 - 0.5 * joint)



def mesh(cells=24, size=1536):
    """Wire netting as seen through: hexagons of galvanised wire, `cells` across; what is not wire is clear."""
    y, x = np.mgrid[0:size, 0:size] / size * cells
    rows = round(cells / np.sqrt(3)) * 2
    y = y * rows / cells * np.sqrt(3) / 2
    far = np.full_like(x, 9.0)
    near = np.full_like(x, 9.0)
    for ox, oy in ((0, 0), (0.5, np.sqrt(3) / 2)):  # how far to the nearest two middles of the hexagons
        for kx in (0, 1):
            for ky in (0, 1):
                gx, gy = np.floor(x - ox) + kx + ox, (np.floor((y - oy) / np.sqrt(3)) + ky) * np.sqrt(3) + oy
                d = np.hypot(x - gx, y - gy)
                near, far = np.minimum(near, d), np.where(d < near, near, np.minimum(far, d))
    wire = np.clip((0.11 - (far - near)) / 0.03, 0, 1)
    grey = np.full_like(x, 0.5)
    Image.fromarray(np.uint8(np.dstack([srgb(grey)] * 3 + [wire]) * 255 + 0.5)).save(os.path.join(OUT, "card_mesh.png"), optimize=True)


twist()
mesh()
checks("checks_red", "a81c22")
checks("checks_blue", "1c4b96")
rink()
