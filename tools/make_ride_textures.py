"""Pictures for the rides, drawn here from nothing: the twist of a brass pole, the painted checks of a step, sheets of a rink's floor.
Usage: python3 tools/make_ride_textures.py      writes twist, checks_red, checks_blue, rink_floor the sides and trunks of the carousel's horses and the picture card_mesh.png into objects/textures
A twisted pole is a `cyl` with `fit`, its radius tile_m / (2 pi): the twist then closes round it. Checks go on a riser as tall as tile_m."""
import math
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "objects", "textures")
sys.path.append(os.path.join(HERE, "families"))
import ride_carousel_horse as horse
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


class Brush:
    """Paints in the horse's own metres on a square picture `tile` metres wide."""
    def __init__(self, ground, tile, shift, size):
        self.k, self.shift, self.size = size / tile, shift, size
        self.im = Image.new("RGB", (size, size), ground)
        self.d = ImageDraw.Draw(self.im)

    def at(self, points):
        return [((p[0] + self.shift[0]) * self.k, self.size - (p[1] + self.shift[1]) * self.k) for p in points]

    def fill(self, points, colour):
        self.d.polygon(self.at(points), fill=colour)

    def dot(self, x, y, r, colour, flat=1.0):
        (px, py), = self.at([(x, y)])
        self.d.ellipse([px - r * self.k, py - r * flat * self.k, px + r * self.k, py + r * flat * self.k], fill=colour)

    def stroke(self, points, colour, wide=None, by=0.0, off=0.0):
        """A line that swells and thins: points (x, y, how wide), or all as wide as `wide`. `by`: so much wider; `off`: moved up."""
        for x, y, *t in horse.fine([(*p[:2], wide if wide else p[2]) for p in points], False, 40):
            self.dot(x, y + off, max(t[0] / 2 + by, 0.0006), colour)

    def scroll(self, points, colour, edge, light):
        """A gilt leaf: a dark edge, the leaf, a light along its back."""
        self.stroke(points, edge, by=0.0045)
        self.stroke(points, colour)
        self.stroke([(x, y, t * 0.22) for x, y, t in points], light, off=0.004)


curl = lambda x, y, r, start, turns, wide, n=9, tail=0.25: [(x + r * (1 - 0.8 * q / (n - 1)) * math.cos(math.radians(start + 360 * turns * q / (n - 1))), y + r * (1 - 0.8 * q / (n - 1)) * math.sin(math.radians(start + 360 * turns * q / (n - 1))), wide * (tail + (1 - tail) * math.sin(math.pi * min(1, 0.15 + q / (n - 1))))) for q in range(n)]
GILT, GLOW, SEAM = "#d99a1e", "#ffe28a", "#5a2a10"
COATS = {"cream": ("#f0dcae", "#b88a4c", "#1f5aa8", "#b3202a", "#7a4a20"), "grey": ("#eceae6", "#8f959e", "#b3202a", "#1f5aa8", "#4a4c55"), "black": ("#24232b", "#0c0b10", "#c0262c", "#2a72c4", "#d99a1e"), "bay": ("#a3582a", "#5e2a12", "#17704a", "#e9d9a8", "#3c1a0c")}


def painted_horse(name, size=3072, kept=1536):
    """The side of a horse as a fairground painter does it: shaded muscles, scrolls on shoulder and haunch, bridle, eye with its lids, red nostril, teeth, bands on
    the legs, dark hooves."""
    coat, shade, one, two, line = COATS[name]
    b = Brush(coat, horse.TILE, horse.SHIFT, size)
    # muscles: soft dark lines first
    soft = Image.new("L", (size, size), 0)
    s = Brush(coat, horse.TILE, horse.SHIFT, size)
    s.im, s.d = soft, ImageDraw.Draw(soft)
    for path in (((-0.33, 0.02, 0.03), (-0.2, -0.06, 0.05), (-0.05, -0.17, 0.04)), ((0.47, -0.1, 0.03), (0.5, 0.05, 0.05), (0.56, 0.16, 0.03)), ((0.62, -0.13, 0.03), (0.71, -0.03, 0.05), (0.74, 0.08, 0.03)), ((-0.19, 0.4, 0.02), (-0.27, 0.33, 0.045), (-0.34, 0.3, 0.02)), ((-0.42, 0.42, 0.012), (-0.35, 0.44, 0.03), (-0.29, 0.5, 0.012)), ((-0.1, 0.28, 0.03), (-0.2, 0.16, 0.05), (-0.3, 0.12, 0.03))):
        s.stroke(path, 200)
    for bone in horse.BONES:
        s.stroke([(x + t * 0.3, y - t * 0.3, 0.018) for x, y, t in bone[1:]], 190)
    mask = np.asarray(soft.resize((kept, kept), Image.BOX).filter(ImageFilter.GaussianBlur(kept * 0.006)), np.float32)[..., None] / 255
    if name == "grey":
        rng = np.random.default_rng(4)
        for _ in range(420):
            b.dot(rng.uniform(-0.35, 0.85), rng.uniform(-0.4, 0.55), rng.uniform(0.006, 0.014), "#f8f7f4")
            b.dot(rng.uniform(-0.35, 0.85), rng.uniform(-0.4, 0.55), rng.uniform(0.004, 0.009), "#d2d3d6")
    # shoulder and haunch: a coloured field in a gilt frame, a scroll that rolls up in it, leaves that run out down the leg
    for cx, cy, r, way, field in ((0.625, 0.045, 0.098, 1, one), (-0.165, 0.005, 0.078, -1, two)):
        b.dot(cx, cy, r * 1.12, SEAM)
        b.dot(cx, cy, r * 1.06, GILT)
        b.dot(cx, cy, r * 0.92, field)
        turned = lambda points: [(cx + way * (x - cx), y, t) for x, y, t in points]
        b.scroll(turned(curl(cx + r * 0.1, cy, r * 0.74, 200, 1.25, r * 0.3)), GILT, SEAM, GLOW)
        for a in (20, 75, 130):
            b.scroll(turned([(cx + r * 0.95 * math.cos(math.radians(a)), cy + r * 0.95 * math.sin(math.radians(a)), r * 0.05), (cx + r * 1.2 * math.cos(math.radians(a + 14)), cy + r * 1.2 * math.sin(math.radians(a + 14)), r * 0.16), (cx + r * 1.22 * math.cos(math.radians(a + 34)), cy + r * 1.22 * math.sin(math.radians(a + 34)), r * 0.03)]), two if field == one else one, SEAM, GLOW)
        b.dot(cx + way * r * 0.1, cy, r * 0.13, "#f6e6bd")
    for path in (((0.655, -0.07, 0.012), (0.72, -0.13, 0.036), (0.79, -0.175, 0.02), (0.81, -0.215, 0.006)), ((-0.215, -0.075, 0.012), (-0.295, -0.105, 0.034), (-0.375, -0.145, 0.02), (-0.42, -0.185, 0.006)), ((0.6, -0.08, 0.01), (0.625, -0.15, 0.028), (0.68, -0.23, 0.006)), ((-0.16, -0.085, 0.01), (-0.215, -0.155, 0.028), (-0.29, -0.23, 0.006))):
        b.scroll(path, GILT, SEAM, GLOW)
    # legs: a painted band round the shin
    for bone in horse.BONES:
        (ax, ay, _), (bx, by, _) = bone[-2:]
        dx, dy = bx - ax, by - ay
        l = math.hypot(dx, dy)
        band = lambda u0, u1, colour: b.fill([(ax + dx * u - dy / l * w, ay + dy * u + dx / l * w) for u, w in ((u0, -0.05), (u0, 0.05), (u1, 0.05), (u1, -0.05))], colour)
        band(-0.05, 0.62, GILT)
        band(0.06, 0.5, one)
    # neck: a ribbon with a gilt edge that runs down in front of the mane
    ribbon = [(-0.265, 0.34, 0.03), (-0.255, 0.24, 0.075), (-0.215, 0.13, 0.085), (-0.16, 0.06, 0.03)]
    b.stroke(ribbon, SEAM, by=0.011)
    b.stroke(ribbon, GILT, by=0.007)
    b.stroke(ribbon, one)
    for u, (x, y, t) in enumerate(horse.fine(ribbon, False, 2)[1:-1]):
        b.dot(x, y, 0.013, GLOW if u % 2 else two)
        b.dot(x, y, 0.006, SEAM)
    # head: bridle with its buckle, rosettes, red nostril, teeth, eye
    for path in (((-0.215, 0.61), (-0.225, 0.5), (-0.27, 0.41), (-0.345, 0.35), (-0.44, 0.338)), ((-0.43, 0.5), (-0.425, 0.42), (-0.425, 0.35), (-0.43, 0.24)), ((-0.205, 0.565), (-0.29, 0.59))):
        b.stroke([(*p, 0.034) for p in path], SEAM, by=0.004)
        b.stroke([(*p, 0.034) for p in path], two)
        b.stroke([(*p, 0.034) for p in path], GILT, wide=0.007, off=0.011)
        b.stroke([(*p, 0.034) for p in path], GILT, wide=0.007, off=-0.011)
    for x, y in ((-0.222, 0.545), (-0.426, 0.372)):
        b.dot(x, y, 0.03, SEAM)
        b.dot(x, y, 0.026, GILT)
        b.dot(x, y, 0.015, one)
        b.dot(x, y, 0.007, GLOW)
    b.stroke(((-0.53, 0.4, 0.01), (-0.505, 0.415, 0.03), (-0.48, 0.405, 0.012)), "#2a0c0c", by=0.008)
    b.stroke(((-0.527, 0.4, 0.008), (-0.505, 0.413, 0.022), (-0.485, 0.405, 0.008)), "#d8242a")
    b.stroke(((-0.6, 0.325, 0.045), (-0.52, 0.322, 0.042), (-0.455, 0.346, 0.016)), "#a8161c")
    for x, y0, y1 in [(-0.545 + 0.022 * q, 0.352 + 0.001 * q, 0.334) for q in range(4)] + [(-0.52 + 0.022 * q, 0.29 + 0.012 * q, 0.31 + 0.009 * q) for q in range(3)]:
        b.fill([(x - 0.009, y0), (x + 0.009, y0), (x + 0.008, y1), (x - 0.008, y1)], "#fbf6e6")
    ex, ey = horse.EYE
    almond = lambda grow: [(ex + (0.036 + grow) * math.cos(a), ey + (0.02 + grow) * math.sin(a) * (1 if math.sin(a) > 0 else 0.8)) for a in np.linspace(0, 2 * math.pi, 40)]
    b.fill(almond(0.011), "#2a1210")
    b.fill(almond(0.0), "#fdfaf0")
    b.dot(ex - 0.006, ey, 0.0185, "#6b3410")
    b.dot(ex - 0.006, ey, 0.0105, "#0b0808")
    b.dot(ex - 0.012, ey + 0.007, 0.0045, "#ffffff")
    b.stroke(((ex - 0.05, ey + 0.006, 0.004), (ex - 0.01, ey + 0.037, 0.009), (ex + 0.045, ey + 0.02, 0.004)), line)
    b.stroke(((ex - 0.045, ey - 0.024, 0.003), (ex, ey - 0.032, 0.006), (ex + 0.04, ey - 0.018, 0.003)), line)
    # what the edges show is plain coat
    k = b.k
    for y0, y1 in ((0, 0.23), (1.77, 2.0)):
        b.d.rectangle([0, size - y1 * k, size, size - y0 * k], fill=coat)
    pic = np.asarray(b.im.resize((kept, kept), Image.LANCZOS), np.float32) / 255
    dark = linear(shade[1:])
    pic = np.where(pic <= 0.04045, pic / 12.92, ((pic + 0.055) / 1.055) ** 2.4)
    pic = pic * (1 - 0.55 * mask) + dark * 0.55 * mask
    high = np.asarray(b.im.convert("L").resize((kept // 2, kept // 2), Image.LANCZOS), np.float32) / 255
    Image.fromarray(np.uint8(np.clip(srgb(pic * 0.5), 0, 1) * 255 + 0.5)).save(os.path.join(OUT, f"horse_{name}_colour.jpg"), quality=88, subsampling=0, optimize=True)
    return high


def horse_relief(high):
    """One relief and one gloss for all the horses: enamel, the painted lines a little raised."""
    dx, dy = np.roll(high, -1, 1) - np.roll(high, 1, 1), np.roll(high, -1, 0) - np.roll(high, 1, 0)
    v = np.dstack([-dx * 0.9, dy * 0.9, np.ones_like(high)])
    normal = v / np.linalg.norm(v, axis=2, keepdims=True) * 0.5 + 0.5
    rough = np.full_like(high, 0.5)
    for tag, a in (("normal", normal), ("orm", np.dstack([np.ones_like(rough), rough, np.ones_like(rough)]))):
        for name in COATS:
            Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255 + 0.5)).save(os.path.join(OUT, f"horse_{name}_{tag}.jpg"), quality=88, subsampling=0, optimize=True)


CLOTHS = {"blue": ("#1d4fa0", "#dce6f2"), "red": ("#a81c26", "#f2dfb4"), "green": ("#17704a", "#ecdca6"), "purple": ("#5b2a86", "#f0d9a0")}


def trunk(coat, cloth, size=2100, kept=1050):
    """What lies round the trunk of a horse, unrolled: along the body to the right, round it upwards, from the off flank over the back to the near flank and the
    belly. A striped cloth in a scrolled border with gilt cords and a fringe, a girth under the belly, and the coat before and behind it."""
    (ground, stripe), hide = CLOTHS[cloth], COATS[coat][0]
    b = Brush(hide, horse.WIDE, (0, 0), size)
    x0, x1, once = horse.RUNS[3], horse.RUNS[5], horse.GIRTH
    if coat == "grey":
        rng = np.random.default_rng(6)
        for _ in range(330):
            b.dot(rng.uniform(0, 1.3), rng.uniform(0, once), rng.uniform(0.006, 0.014), "#f8f7f4")
            b.dot(rng.uniform(0, 1.3), rng.uniform(0, once), rng.uniform(0.004, 0.009), "#d2d3d6")
    box = lambda xa, ya, xb, yb, colour: b.fill([(xa, ya), (xb, ya), (xb, yb), (xa, yb)], colour)
    for y0, y1, hem, up in ((0, once * 210 / 360, once * 210 / 360, -1), (once * 330 / 360, once, once * 330 / 360, 1)):  # over the back; and what is left of it below the off flank
        box(x0 - 0.016, y0, x1 + 0.014, y1, ground)
        many = round((x1 - x0 - 0.2) / 0.028) | 1
        for q in range(0, many, 2):
            box(x0 + 0.1 + (x1 - x0 - 0.2) * q / many, y0, x0 + 0.1 + (x1 - x0 - 0.2) * (q + 1) / many, y1, stripe)
        for x in (x0 + 0.005, x0 + 0.09, x1 - 0.1, x1 - 0.015):
            box(x, y0, x + 0.01, y1, GILT)
        box(x0, hem, x1, hem + up * 0.1, ground)
        for off in (0.03, 0.094):
            box(x0 + 0.005, hem + up * off, x1 - 0.005, hem + up * (off + 0.01), GILT)
        for q in range(int((x1 - x0) / 0.013) + 1):
            box(x0 + q * 0.013 + 0.0015, hem - up * 0.022, x0 + q * 0.013 + 0.0115, hem + up * 0.028, "#e3a72c" if q % 2 else "#f1c04a")
        for q in range(round((x1 - x0 - 0.1) / 0.055)):
            b.scroll(curl(x0 + 0.055 + q * 0.055, hem + up * 0.067, 0.018, 90 * (q % 4), 1.1 if q % 2 else -1.1, 0.008, 7), GILT, SEAM, GLOW)
    for q in range(round(once * 235 / 360 / 0.055)):
        y = (once * 340 / 360 + 0.055 * q) % once
        if not once * 205 / 360 < y < once * 335 / 360:
            for x in (x0 + 0.05, x1 - 0.053):
                b.scroll(curl(x, y, 0.018, 90 * (q % 4), 1.1 if q % 2 else -1.1, 0.008, 7), GILT, SEAM, GLOW)
    box(x0 + 0.21, once * 209 / 360, x0 + 0.29, once * 331 / 360, "#8f1219")  # the girth
    for x in (x0 + 0.215, x0 + 0.279):
        box(x, once * 209 / 360, x + 0.006, once * 331 / 360, GILT)
    pic = np.asarray(b.im.resize((kept, kept), Image.LANCZOS), np.float32) / 255
    high = pic.mean(2)
    pic = np.where(pic <= 0.04045, pic / 12.92, ((pic + 0.055) / 1.055) ** 2.4)
    save(f"trunk_{coat}", pic * 0.5, high, 0.9, np.full((kept, kept), 0.5), np.ones((kept, kept)))


def strands(size=512):
    """Carved hair: grooves that run along and swing a little; neutral, for gilt or cream."""
    y, x = np.mgrid[0:size, 0:size] / size
    v = y + 0.035 * np.sin(2 * np.pi * x) + 0.012 * np.sin(2 * np.pi * (2 * x + 0.3))
    h = 0.55 * np.abs(np.sin(np.pi * 4 * v)) ** 0.5 + 0.3 * np.abs(np.sin(np.pi * (11 * v + 0.4 * np.sin(2 * np.pi * x)))) ** 0.7 + 0.15
    c = 0.17 + 0.42 * h
    save("strands", np.dstack([c, c * (0.88 + 0.12 * h), c * (0.7 + 0.3 * h)]), h * 3.5, 1.0, 0.6 - 0.25 * h, 0.5 + 0.5 * h)

twist()
mesh()
checks("checks_red", "a81c22")
checks("checks_blue", "1c4b96")
rink()
strands()
for coat in COATS:
    relief = painted_horse(coat)
horse_relief(relief)
for coat, cloth in zip(COATS, ("red", "blue", "green", "purple")):
    trunk(coat, cloth)
