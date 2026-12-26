"""Stone for the columns and statues, drawn here from nothing: old marble without any direction in it, and the same with the brown grey wash that
rain leaves low down: it stands at the foot of the picture and fades upwards. Usage: python3 tools/make_columns_textures.py      writes weathered_marble, washed_marble, combed_marble and the carved plaster
nasrid_arch, nasrid_niche, nasrid_lace and nasrid_panel into objects/textures
Both close on themselves on all four sides. The maps hold half the light: a material that uses one keeps its own colour."""
import os
import numpy as np
from PIL import Image
from make_openings_textures import OUT, Relief, blur, srgb

N = 1024


def field(rng, r, across=None):
    """Noise as soft as `r` points, from -1 to 1 for the most part; `across`: softer or sharper along the rows than up the columns."""
    a = rng.standard_normal((N, N))
    f = [np.exp(-2 * (np.pi * k * np.fft.fftfreq(N)) ** 2) for k in (r, across or r)]
    a = np.fft.ifft2(np.fft.fft2(a) * f[0][:, None] * f[1][None, :]).real
    return a / (a.std() * 2)


def save(name, light, height, strength, rough):
    """`light`: how bright each point is beside the colour of the material, for red, green and blue."""
    v = np.dstack([-(np.roll(height, -1, 1) - np.roll(height, 1, 1)) * strength, (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * strength, np.ones_like(height)])
    maps = dict(colour=srgb(np.clip(light * 0.5, 0, 1)), normal=v / np.linalg.norm(v, axis=2, keepdims=True) * 0.5 + 0.5, orm=np.dstack([np.clip(1 + 0.25 * np.minimum(height, 0), 0, 1), np.clip(rough - 0.06 * height, 0, 1), np.ones_like(height)]))
    for tag, a in maps.items():
        Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255 + 0.5)).save(os.path.join(OUT, f"{name}_{tag}.jpg"), quality=90, optimize=True)


rng = np.random.default_rng(11)
grain, patch, cloud = field(rng, 2), field(rng, 9), field(rng, 60)
pits = 0.12 * np.clip(field(rng, 3) - 0.8, 0, 1) + 0.08 * np.clip(field(rng, 9) - 1.0, 0, 1)  # where the surface has gone
height = 0.05 * grain + 0.07 * patch - pits
tone = 1 + 0.03 * grain + 0.05 * patch + 0.07 * cloud - 0.1 * np.clip(pits, 0, 1)
warm = 0.025 * field(rng, 90)
marble = np.dstack([tone * (1 + warm), tone, tone * (1 - 1.3 * warm)])
save("weathered_marble", marble, height, 0.55, 0.5)

up = 1 - np.arange(N)[:, None] / N  # how high in the picture, from its foot
fade = np.clip(1 - up / 0.18, 0, 1) ** 0.8  # the wash stands at the foot and is gone at a fifth of the height; above it the two marbles are one
fade = np.maximum(fade, np.clip((up - 0.97) / 0.03, 0, 1))  # and the picture closes on itself
runs = np.clip(0.5 + 0.8 * field(rng, 80, 6) + 0.45 * field(rng, 36, 15) + 0.3 * patch, 0, 1) * fade  # what the rain has carried down
washed = marble * (1 - runs[:, :, None] * (1 - np.array([0.66, 0.57, 0.47])))
save("washed_marble", washed, height, 0.55, 0.5)


# combed hair: left, the tail as one sees it from behind, forty strands a side that leave its middle steeply and turn over to the edge; right, a sheaf of
# wavy locks that run down side by side
x, y = (np.arange(N)[None, :] + 0.5) / N, 1 - (np.arange(N)[:, None] + 0.5) / N
a = np.clip(np.abs(x * 4 - 1), 0, 1)
strand = 40 * y + 1.2 * np.sin(7 * y + 3 * a) * a - 6.4 * (a ** 0.5 - 1.02 * a ** 2.1)
tail = 0.72 * np.abs(np.sin(np.pi * strand)) ** 0.8 + 0.3 * np.abs(np.sin(np.pi * 2.6 * strand + 1)) - 0.9 * np.exp(-(a / 0.03) ** 2)
b = x * 2 - 1
turn = 4.4 * y + 0.3 * np.sin(4.7 * b) + 0.12 * np.sin(12.1 * b + 1)  # how far each lock is in its waves: neighbours nearly together
lock = 8.5 * b + 0.62 * np.sin(2 * np.pi * turn)
sheaf = 0.85 * np.abs(np.sin(np.pi * lock)) ** 0.7 + 0.24 * np.abs(np.sin(np.pi * 3 * lock)) + 0.3 * np.cos(2 * np.pi * turn + 1.2)
hair = blur(np.where(x < 0.5, tail, sheaf).astype(np.float32), 1.6)
hidden = np.clip((blur(hair, 7) - hair) * 1.1, 0, 1)
save("combed_marble", marble * (1 - 0.42 * hidden[:, :, None]), hair + height, 1.6, 0.5)


# ---- the carved plaster of the Moorish capitals: each picture is laid on one piece from edge to edge
class Carving(Relief):
    """A field of heights drawn in the measures of the piece it is made for: `wide` by `high`, from its lower left corner."""

    def __init__(self, wide, high):
        super().__init__(N)
        self.wide, self.high = wide, high

    def lay(self, polys, up, soft, grooves=(), lift=0.35, groove=5):
        to = lambda lines: [[(x / self.wide, 1 - y / self.high) for x, y in q] for q in lines]
        super().lay(to(polys), up, soft, to(grooves), lift, groove)

    def ring(self, x, y, r0, r1, up, a0=0, a1=360, soft=6):
        out = [[(x + r * np.cos(v), y + r * np.sin(v)) for v in np.radians(np.linspace(a0, a1, 73))] for r in (r0, r1)]
        self.lay([[a, b, d, c] for a, b, c, d in zip(out[0], out[0][1:], out[1], out[1][1:])], up, soft, lift=0.1)

    def bar(self, x0, y0, x1, y1, up, soft=6):
        self.lay([[(x0, y0), (x1, y0), (x1, y1), (x0, y1)]], up, soft, lift=0.1)

    def scroll(self, x, y, r, start, way, up, turns=1.35, w=0.022):
        """A stem that winds in to a bud, with half leaves on its outer side."""
        arm = [(x + r * (1 - 0.78 * (k / 36) ** 0.9) * np.cos(np.radians(start) + way * 2 * np.pi * turns * k / 36), y + r * (1 - 0.78 * (k / 36) ** 0.9) * np.sin(np.radians(start) + way * 2 * np.pi * turns * k / 36)) for k in range(37)]
        self.stem(arm, w, up)
        for k in (2, 7, 12, 18):
            t = np.arctan2(arm[k + 1][1] - arm[k][1], arm[k + 1][0] - arm[k][0])
            self.leaf(*arm[k], r * (0.62 - 0.015 * k), r * 0.36, t - way * 0.75, up, 1, -0.4 * way, 0.2)
        self.disc(*arm[-1], r * 0.24, up)

    def finish(self, name, deep=60.0, base=0.0):
        """Dark and warm where it lies deep, pale where hands and weather have worn the edges."""
        h = blur(self.h, 1.2)
        hidden = np.clip(sum(np.clip(blur(h, r) - h, 0, None) * f for r, f in ((4, 0.8), (12, 0.9), (32, 0.9))) + base * (1 - np.clip(h / 0.5, 0, 1)), 0, 1)
        worn = np.clip((h - blur(h, 9)) * 2.2, 0, 1)
        tone = (1 + 0.04 * grain + 0.06 * patch + 0.06 * cloud)[:, :, None]
        light = tone * (np.array([1.0, 0.97, 0.92]) * (1 - hidden[:, :, None]) + np.array([0.42, 0.27, 0.14]) * hidden[:, :, None]) * (1 + worn[:, :, None] * np.array([0.1, 0.16, 0.26]))
        save(name, light / 1.12, h + 0.02 * grain, deep / 2, 0.5)


# one arch with its piers, a pitch wide and 1.35 high from the foot of the piers; the opening itself is not carved
R, SPRING, APEX = 0.40, 0.45, 0.88
c = Carving(1.0, 1.35)
for x in (0.0, 1.0):  # the fan in the corner between two arches: leaves from the head of the pier
    for a in (90, 62, 118, 38, 142, 16, 164):
        c.leaf(x, 0.72, 0.40 - 0.0012 * abs(a - 90), 0.105, np.radians(a), 0.7, 1, 0.25 * (a - 90) / 90, 0.25)
    c.bar(x - 0.075, 0.03, x + 0.075, 0.40, 0.75)  # the pier: a little key cut into it
    c.bar(x - 0.03, 0.08, x + 0.075, 0.34, 0.12)
    c.bar(x - 0.005, 0.12, x + 0.03, 0.34, 0.7)
c.ring(0.5, SPRING, R + 0.065, R + 0.1, 0.85, 0, 180)  # the second moulding
for x, y in ((0.445, 1.08), (0.555, 1.08), (0.5, 1.135), (0.5, 1.025)):  # a rosette of four rings
    c.ring(x, y, 0.032, 0.07, 0.95)
c.bar(0.0, 1.24, 1.0, 1.33, 0.9)
c.finish("nasrid_arch")

# a niche: a round hollow, below it two flutes with a rib between them that part above like a palm
c = Carving(1.0, 2.0)
c.h[:] = 0.5
c.stem([(0.5, 0.0), (0.5, 1.05), (0.5, 1.12)], 0.05, 0.8)
for s in (-1, 1):
    c.stem([(0.5 + s * 0.2 * (1 - np.cos(v)), 1.02 + 0.2 * np.sin(v)) for v in np.linspace(0, np.pi, 19)] + [(0.5 + s * 0.4, 0.6)], 0.04, 0.75)
c.finish("nasrid_niche", 45.0, 0.25)

# lace: scrolls of leaves that leave no ground bare, twice as wide as high
c = Carving(1.0, 0.5)
for j, y in enumerate((0.13, 0.38)):
    for i in range(4):
        c.scroll((i + 0.5 * j + 0.25) / 4, y, 0.105, 200 if (i + j) % 2 else -20, 1 if (i + j) % 2 else -1, 0.75, w=0.02)
for j, y in enumerate((0.13, 0.38)):
    for i in range(4):
        x = (i + 0.5 * j + 0.5) / 4
        for a in (90, 40, 140, -90, -40, -140):
            c.leaf(x, y, 0.105, 0.042, np.radians(a), 0.62, 1, 0.2, 0.2)
        c.disc(x, y, 0.022, 0.9)
c.finish("nasrid_lace")

# one panel of the neck: a slim arch between two shafts, filled with one plant
c = Carving(0.365, 0.86)
for s in (-1, 1):
    mid = 0.1825
    for y, r in ((0.12, 0.052), (0.24, 0.054), (0.36, 0.052), (0.475, 0.046)):
        c.scroll(mid + s * 0.066, y, r, 270 if s > 0 else -90, s, 0.72, w=0.013)
    for y in (0.06, 0.18, 0.30, 0.42, 0.53, 0.62):
        c.leaf(mid, y, 0.085, 0.034, np.radians(90 - s * 38), 0.66, 1, 0.2, 0.2)
        c.leaf(mid + s * 0.118, y, 0.07, 0.03, np.radians(90 + s * 22), 0.6, 1, 0.2, 0.2)
    c.bar(mid + s * 0.1825 - 0.018, 0.0, mid + s * 0.1825 + 0.018, 0.66, 0.9)
    c.bar(mid + s * 0.146 - 0.006, 0.0, mid + s * 0.146 + 0.006, 0.66, 0.8)
c.stem([(0.1825, 0.0), (0.1825, 0.6)], 0.012, 0.75)
c.ring(0.1825, 0.63, 0.138, 0.152, 0.85, 0, 180)
for y in (0.12, 0.24, 0.36, 0.48, 0.6):
    c.flower(0.1825, y, 0.034, 6, 0.85)
c.leaf(0.1825, 0.6, 0.15, 0.07, np.pi / 2, 0.8, 2, 0.0, 0.2)
c.finish("nasrid_panel")
