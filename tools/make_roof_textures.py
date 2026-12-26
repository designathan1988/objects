"""Pictures for roofs, drawn here from nothing. Usage: python3 tools/make_roof_textures.py      writes tile_joints, reed_face, reed_ends, palm_fibre and gilt_scroll, each _{colour,normal,orm}.jpg, into objects/textures
tile_joints: a row of half-round tiles laid one on the other. u runs up the slope, five tiles to a picture (tile_m 1.35 gives courses of 27 cm); each tile begins at its lower end
with a small lip, sinks a little towards its upper end, and is there in the shade of the lip of the next one. The joints wander by a hair, as laid by hand, and no two tiles
have quite the same tone. Neutral: mean 0.5 in linear light; seamless both ways.
reed_face: a dressed coat of water reed seen from outside (tile_m 1.2): the last 3 to 6 cm of many thousand stalks, v up the slope, each one's cut end pale and standing a little out,
the gap under it dark; faint level bands where it was beaten into place. reed_ends: the same stalks cut across, as at the eaves (tile_m 0.4): rings of pale straw, hollow, packed.
palm_fibre: the coarse black-brown fibre of the sugar palm (tile_m 2.4): strands of 20 to 50 cm that hang straight down, dark between them, with darker sunken patches; and
palm_moss_1 to _4: the very same strands, 85, 60, 35 and 14 of a hundred of them green or, where the sun reaches, yellowish with moss, so that one picture runs on into the next.
house_panels: a painted and carved house front (tile_m 1.4): upright panels of small flowers on dark red between dark posts, with thin white and pale blue lines; an own drawing.
card_palm_fringe.png: the same strands where a layer ends, for a `card`: their torn ends at the top, their upper ends lost among each other at its foot; it repeats sideways.
gilt_scroll: carved scrolls with flame-shaped leaves, gold on a dark red ground (tile_m 0.8 to 1.1); an own drawing. Its colours are its own; metal where it is gilt."""
import ast
import os

import numpy as np
from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "objects", "textures")
SIZE, TILES, METRES = 1024, 5, 1.35
srgb = lambda a: np.where(a <= 0.0031308, a * 12.92, 1.055 * np.maximum(a, 0) ** (1 / 2.4) - 0.055)


def noise(rng, cells_v, cells_u):
    """Soft noise that closes on itself both ways, -1 to 1."""
    grid = rng.uniform(-1, 1, (cells_v, cells_u))
    v, u = np.arange(SIZE) / SIZE * cells_v, np.arange(SIZE) / SIZE * cells_u
    v0, u0 = v.astype(int), u.astype(int)
    ease = lambda t: t * t * (3 - 2 * t)
    fv, fu = ease(v - v0)[:, None], ease(u - u0)[None, :]
    at = lambda dv, du: grid[np.ix_((v0 + dv) % cells_v, (u0 + du) % cells_u)]
    return (at(0, 0) * (1 - fu) + at(0, 1) * fu) * (1 - fv) + (at(1, 0) * (1 - fu) + at(1, 1) * fu) * fv


def save(name, tone, height, deep, ao, rough, scale=None):
    """`tone` in linear light, one number or three a point; `height` in shares, `deep` how many pixels one share is high."""
    tone = tone if tone.ndim == 3 else np.repeat(tone[:, :, None], 3, 2)
    tone = np.clip(tone * (scale or 0.5 / tone.mean()), 0.01, 0.99)
    dx, dy = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * deep / 2, (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * deep / 2
    n = np.dstack([-dx, dy, np.ones_like(height)])
    n = n / np.linalg.norm(n, axis=2, keepdims=True) * 0.5 + 0.5
    for tag, a in (("colour", srgb(tone)), ("normal", n), ("orm", np.dstack([ao, rough * 0.5 / rough.mean(), np.ones_like(rough)]))):
        Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255 + 0.5)).save(os.path.join(OUT, f"{name}_{tag}.jpg"), quality=90)
    print(f"{name}: mean {tone.mean():.3f} in linear light")


STRAW = np.array([1.12, 1.0, 0.82]), np.array([0.98, 1.0, 1.04])  # golden, and grey: over the material's own colour


def strands(name, seed, metres, many, longs, wides, leaning, pale, relief):
    """A slope of stalks or strands, each lying over those further up. `pale`: how much lighter its lower end is."""
    rng = np.random.default_rng(seed)
    pixel = metres / SIZE
    top, tone = np.full((SIZE, SIZE), -9.0), np.zeros((SIZE, SIZE, 3))
    for _ in range(many):
        long, wide, lean = rng.uniform(*longs) / pixel, rng.uniform(*wides) / pixel, rng.normal(0, leaning)
        u, v = rng.uniform(0, SIZE), rng.uniform(0, SIZE)  # its cut end, the lower one: further down the picture
        rows, cols = np.arange(int(v - long) - 1, int(v) + 2), np.arange(int(u - wide - abs(lean) * long) - 1, int(u + wide + abs(lean) * long) + 2)
        along = (v - rows)[:, None] / long  # 0 at the cut end, 1 where it goes under the others
        across = (cols[None, :] - u - lean * (v - rows)[:, None]) / (wide / 2)
        inside = (along >= 0) & (along <= 1) & (np.abs(across) < 1)
        lift = rng.uniform(0, 1.0) + 0.9 * (1 - along) + 0.35 * np.sqrt(np.clip(1 - across ** 2, 0, 1))
        at = np.ix_(rows % SIZE, cols % SIZE)
        seen = inside & (lift > top[at])
        mix, base = rng.beta(2, 1.6), rng.uniform(0.42, 1.3)
        cut = along * long < 3.2  # the cut face catches the light
        shade = base * (0.72 + 0.28 * np.sqrt(np.clip(1 - across ** 2, 0, 1))) * np.where(cut, pale, 1 - 0.55 * along)
        colour = shade[:, :, None] * (STRAW[0] * mix + STRAW[1] * (1 - mix))
        top[at] = np.where(seen, lift, top[at])
        tone[at] = np.where(seen[:, :, None], colour, tone[at])
    low = top.min(where=top > -8, initial=0)
    top = np.where(top < -8, low, top)
    # what lies deep, right under a cut end, is dark
    above = np.maximum.reduce([np.roll(top, k, 0) for k in (1, 3, 5, 8)])  # further up the slope
    gap = np.clip((above - top - 0.3) / 0.8, 0, 1)
    if pale < 1.1:  # long strands: dark beside those that lie higher, too
        beside = np.maximum.reduce([np.roll(top, k, 1) for k in (-3, -2, -1, 1, 2, 3)])
        gap = np.maximum(gap, np.clip((beside - top - 0.25) / 0.9, 0, 1))
    v = np.arange(SIZE)[:, None] / SIZE
    bands = 1 + 0.045 * np.sin(2 * np.pi * (4 * v + 0.05 * noise(rng, 4, 5))) + 0.05 * noise(rng, 7, 3) + 0.05 * noise(rng, 20, 9)
    tone = tone * (1 - 0.8 * gap)[:, :, None] * bands[:, :, None]
    save(name, tone, top, relief, 1 - 0.75 * gap, 0.5 + 0.05 * noise(rng, 30, 30))


def reed_ends():
    rng = np.random.default_rng(32)
    pixel, step = 0.4 / SIZE, 15  # a stalk every 6 mm
    many = SIZE // step
    pitch = SIZE / many
    v, u = np.meshgrid(np.arange(SIZE) + 0.5, np.arange(SIZE) + 0.5, indexing="ij")
    best, tone, height = np.full((SIZE, SIZE), 9.0), np.zeros((SIZE, SIZE, 3)), np.zeros((SIZE, SIZE))
    for r in range(many):
        for c in range(many):
            y, x = (r + 0.5 + rng.uniform(-0.3, 0.3)) * pitch, (c + 0.5 + 0.5 * (r % 2) + rng.uniform(-0.3, 0.3)) * pitch
            size, deep, base, mix = pitch * rng.uniform(0.5, 0.78), rng.uniform(0, 1), rng.uniform(0.45, 1.1), rng.beta(2.4, 1.4)
            rows, cols = np.arange(int(y - size) - 1, int(y + size) + 2), np.arange(int(x - size) - 1, int(x + size) + 2)
            far = np.hypot(rows[:, None] + 0.5 - y, (cols[None, :] + 0.5 - x) * rng.uniform(0.85, 1.2)) / size
            at = np.ix_(rows % SIZE, cols % SIZE)
            seen = (far < 1) & (far + (1 - deep) * 0.5 < best[at])
            ring = np.where(far < 0.3, 0.45, 1.15) * np.clip((1 - far) * 6, 0.35, 1)
            best[at] = np.where(seen, far + (1 - deep) * 0.5, best[at])
            tone[at] = np.where(seen[:, :, None], (base * ring)[:, :, None] * (STRAW[0] * mix + STRAW[1] * (1 - mix)), tone[at])
            height[at] = np.where(seen, 0.5 + 0.9 * deep - 0.4 * (far < 0.3) - 0.5 * np.clip(far - 0.75, 0, 1), height[at])
    dark = best > 8
    tone = np.where(dark[:, :, None], 0.1, tone) * (1 + 0.16 * noise(rng, 9, 9) + 0.1 * noise(rng, 24, 24))[:, :, None]
    save("reed_ends", tone, height, 4.5, np.where(dark, 0.3, 1.0) * (0.7 + 0.3 * np.clip(height, 0, 1)), 0.5 + 0.05 * noise(rng, 30, 30))


def palm():
    rng = np.random.default_rng(33)
    pixel, many = 2.4 / SIZE, 14500
    lush = 0.55 * noise(rng, 3, 8) + 0.3 * noise(rng, 7, 19) + 0.25 * noise(rng, 2, 3)  # where moss grows: tongues that run down the slope
    sunny, sunk = noise(rng, 3, 5) + 0.4 * noise(rng, 9, 12), 0.75 * noise(rng, 3, 37) + 0.45 * noise(rng, 5, 71)
    top, tone, rank, sun = np.full((SIZE, SIZE), -9.0), np.zeros((SIZE, SIZE)), np.ones((SIZE, SIZE)), np.zeros((SIZE, SIZE))
    ends_u, ends_v = rng.uniform(0, SIZE, many), rng.uniform(0, SIZE, many)
    grows = lush[ends_v.astype(int), ends_u.astype(int)] + rng.normal(0, 0.1, many)
    order = np.empty(many)
    order[np.argsort(-grows)] = np.arange(many) / many  # 0: the first to be green, 1: the last
    for k in range(many):
        long, wide, lean, u, v = rng.uniform(0.2, 0.5) / pixel, rng.uniform(0.006, 0.014) / pixel, rng.normal(0, 0.03), ends_u[k], ends_v[k]
        rows, cols = np.arange(int(v - long) - 1, int(v) + 2), np.arange(int(u - wide - abs(lean) * long) - 1, int(u + wide + abs(lean) * long) + 2)
        along = (v - rows)[:, None] / long
        across = (cols[None, :] - u - lean * (v - rows)[:, None]) / (wide / 2)
        lift = rng.uniform(0, 1.0) + 0.9 * (1 - along) + 0.35 * np.sqrt(np.clip(1 - across ** 2, 0, 1))
        at = np.ix_(rows % SIZE, cols % SIZE)
        seen = (along >= 0) & (along <= 1) & (np.abs(across) < 1) & (lift > top[at])
        shade = (rng.uniform(0.2, 0.4) if rng.random() < 0.12 else rng.uniform(0.5, 1.3)) * (0.7 + 0.3 * np.sqrt(np.clip(1 - across ** 2, 0, 1))) * (1 - 0.5 * along)
        for field, value in ((top, lift), (tone, shade), (rank, order[k]), (sun, np.clip(0.5 + 0.7 * sunny[int(v), int(u)] + rng.normal(0, 0.15), 0, 1))):
            field[at] = np.where(seen, value, field[at])
    top = np.where(top < -8, top.min(where=top > -8, initial=0), top)
    above, beside = (np.maximum.reduce([np.roll(top, k, axis) for k in steps]) for axis, steps in ((0, (1, 3, 5, 8)), (1, (-2, -1, 1, 2))))
    gap = np.maximum(np.clip((above - top - 0.3) / 0.8, 0, 1), np.clip((beside - top - 0.25) / 0.9, 0, 1))
    deep = np.clip((sunk - 0.12) / 0.5, 0, 1)  # long narrow streaks where strands are gone: faint, so that no eye finds where the picture repeats
    tone = tone * (1 - 0.75 * gap) * (1 - 0.24 * deep)
    scale, height = 0.5 / tone.mean(), top - 0.4 * deep
    green = np.array([0.84, 0.97, 0.62]) * (1 - sun[:, :, None]) + np.array([1.34, 1.22, 0.7]) * sun[:, :, None]
    for name, share in (("palm_fibre", 0.0), ("palm_moss_1", 0.85), ("palm_moss_2", 0.6), ("palm_moss_3", 0.35), ("palm_moss_4", 0.14)):
        moss = np.clip((share - rank) / 0.05, 0, 1)[:, :, None]
        save(name, tone[:, :, None] * (1 - moss + moss * green), height, 3.4, 1 - 0.75 * gap, 0.5 + 0.05 * noise(rng, 30, 30), scale)


def house_panels():
    big = SIZE * 2
    red, dark, gold, pale, blue, green = (118, 40, 26), (30, 22, 20), (196, 138, 62), (226, 214, 190), (128, 160, 186), (62, 84, 60)
    paint, relief = Image.new("RGB", (big, big), red), Image.new("L", (big, big), 60)
    pens = ImageDraw.Draw(paint), ImageDraw.Draw(relief)

    def shape(points, colour, high):
        for dy in (-big, 0, big):
            moved = [(x, y + dy) for x, y in points]
            pens[0].polygon(moved, fill=colour)
            pens[1].polygon(moved, fill=high)

    def petal(x, y, way, long, wide, colour, high):
        t = np.linspace(0, 1, 9)
        w = wide * np.sin(np.pi * t ** 0.8)
        side = [(long * a, b) for a, b in zip(t, w)] + [(long * a, -b) for a, b in zip(t[::-1], w[::-1])]
        shape([(x + a * np.cos(way) - b * np.sin(way), y + a * np.sin(way) + b * np.cos(way)) for a, b in side], colour, high)
    panel, post = big // 2, big * 0.075
    step = big / 12  # flowers stand 12 cm apart
    for n in range(2):
        x0 = n * panel
        for c in range(4):
            x = x0 + post + (panel - post) * (c + 0.5) / 4
            for r in range(12):
                y = (r + 0.5 * (c % 2)) * step
                for way in (0.6, 2.54, 3.74, 5.68):  # leaves that reach to the next flower
                    petal(x, y, way, step * 0.62, step * 0.09, gold if (r + c) % 2 else green, 150)
                for k in range(8):
                    petal(x, y, k * np.pi / 4, step * 0.3, step * 0.075, pale if (r + c) % 3 == 0 else gold, 220)
                shape([(x + step * 0.07 * np.cos(a), y + step * 0.07 * np.sin(a)) for a in np.linspace(0, 6.28, 14)], dark, 255)
        for a, b, colour, high in ((0, post, dark, 200), (post * 0.12, post * 0.2, blue, 215), (post * 0.8, post * 0.88, blue, 215), (post * 1.06, post * 1.17, pale, 130), (panel - post * 0.17, panel - post * 0.06, pale, 130)):
            for pen, value in zip(pens, (colour, high)):
                pen.rectangle([x0 + a, 0, x0 + b, big], fill=value)
    rng = np.random.default_rng(36)
    colour = np.asarray(paint.resize((SIZE, SIZE), Image.LANCZOS)) / 255.0
    height = np.asarray(relief.resize((SIZE, SIZE), Image.LANCZOS)) / 255.0
    worn = 1 + 0.12 * noise(rng, 9, 9) + 0.08 * noise(rng, 60, 60)
    colour = np.where(colour <= 0.04045, colour / 12.92, ((colour + 0.055) / 1.055) ** 2.4) * worn[:, :, None]
    save("house_panels", colour, height, 7, np.clip(0.55 + 0.6 * height, 0, 1), 0.5 + 0.04 * noise(rng, 30, 30), 1.0)


def palm_fringe():
    rng = np.random.default_rng(35)
    size = 512
    tone, top = np.zeros((size, size)), np.full((size, size), -9.0)
    x = np.arange(size)
    for _ in range(620):
        u, wide, reach, lean = rng.uniform(0, size), rng.uniform(3, 8.5), size * min(0.99, 0.42 + 0.5 * rng.beta(1.6, 1.5)), rng.normal(0, 0.05)
        base, lift = rng.uniform(0.35, 1.35), rng.uniform(0, 1)
        up = np.arange(int(size * 0.2 * rng.beta(1, 1.6)), int(reach))  # from near the foot
        mid = u + lean * up + 5 * np.sin(up / 90 + u)
        w = wide * np.clip((reach - up) / 60, 0.12, 1)
        off = (x[None, :] - mid[:, None] + size / 2) % size - size / 2
        inside = np.abs(off) < w[:, None] / 2
        rows = size - 1 - up
        seen = inside & (lift > top[rows])
        shade = base * (0.7 + 0.3 * np.sqrt(np.clip(1 - (2 * off / w[:, None]) ** 2, 0, 1))) * (0.72 + 0.4 * up[:, None] / size)
        tone[rows] = np.where(seen, shade, tone[rows])
        top[rows] = np.where(seen, lift, top[rows])
    solid = top > -8
    beside = np.maximum.reduce([np.roll(top, k, 1) for k in (-2, -1, 1, 2)])
    tone = tone * (1 - 0.6 * np.clip((beside - top - 0.15) / 0.7, 0, 1))
    tone = np.where(solid, tone * 0.47 / tone[solid].mean(), 0.25)
    rgba = np.dstack([srgb(np.clip(tone[:, :, None] * (1.05, 1.0, 0.92), 0.01, 0.99)), solid * 1.0])
    Image.fromarray(np.uint8(rgba * 255 + 0.5), "RGBA").save(os.path.join(OUT, "card_palm_fringe.png"), optimize=True)
    print(f"card_palm_fringe: {solid.mean():.2f} of it covered")


def gilt_scroll():
    rng = np.random.default_rng(34)
    big, half = SIZE * 2, 4
    sheet = Image.new("L", (big, big), 0)
    pen, cell = ImageDraw.Draw(sheet), big / half

    def fill(points):
        for dx in (-big, 0, big):
            for dy in (-big, 0, big):
                pen.polygon([(x + dx, y + dy) for x, y in points], fill=255)

    def ribbon(line, wide):
        """A band along `line`, as broad at each point as `wide` says."""
        way = np.gradient(line, axis=0)
        way /= np.linalg.norm(way, axis=1, keepdims=True) + 1e-9
        side = np.stack([-way[:, 1], way[:, 0]], 1) * wide[:, None] / 2
        fill([tuple(p) for p in line + side] + [tuple(p) for p in (line - side)[::-1]])
    t = np.linspace(0, 1, 70)
    flame = lambda foot, way, bend, long, wide: ribbon(np.array([foot + long * np.array([np.cos(way + bend * k * 0.5), np.sin(way + bend * k * 0.5)]) * k for k in np.linspace(0, 1, 16)]), wide * np.sin(np.pi * np.clip(0.22 + 0.78 * np.linspace(0, 1, 16), 0, 1)) ** 0.7 + 1)  # noqa: E731
    for r in range(half):
        for c in range(half):
            hand, mid = 1 if r % 2 else -1, np.array([(c + 0.5 + 0.5 * (r % 2)) * cell, (r + 0.5) * cell])
            # a stem that waves from cell to cell under the scrolls, and the scroll that rolls up out of it
            x = np.linspace(-0.5, 0.5, 30)
            ribbon(np.stack([mid[0] + x * cell, mid[1] + cell * (0.44 - 0.07 * np.cos(2 * np.pi * x))], 1), np.full(30, cell * 0.045))
            angle, away = np.pi / 2 - hand * np.radians(560) * t, cell * (0.375 - 0.31 * t)
            ribbon(mid + np.stack([np.cos(angle), np.sin(angle)], 1) * away[:, None], cell * (0.07 - 0.03 * t))
            fill([(mid[0] + cell * 0.065 * np.cos(a), mid[1] + cell * 0.065 * np.sin(a)) for a in np.linspace(0, 6.283, 24)[:-1]])
            for k in range(9):  # flames on the outer side of the scroll that lie down along it
                at = 0.05 + 0.055 * k
                a, d = np.pi / 2 - hand * np.radians(560) * at, cell * (0.375 - 0.31 * at)
                flame(mid + d * np.array([np.cos(a), np.sin(a)]), a - hand * 0.75, -hand * 1.1, cell * rng.uniform(0.2, 0.27), cell * 0.1)
            for k in range(7):  # and smaller ones within
                at = 0.12 + 0.07 * k
                a, d = np.pi / 2 - hand * np.radians(560) * at, cell * (0.375 - 0.31 * at)
                flame(mid + d * np.array([np.cos(a), np.sin(a)]), a + np.pi + hand * 0.8, hand * 1.0, cell * 0.12, cell * 0.06)
            for way in (-1.0, -0.5, 0, 0.5, 1.0):  # a palmette where four scrolls meet
                flame(mid + np.array([0.5 * cell, 0.42 * cell]), -np.pi / 2 + way, way * 0.7, cell * (0.3 - 0.07 * abs(way)), cell * 0.085)
                flame(mid + np.array([0.5 * cell, 0.46 * cell]), np.pi / 2 + way, way * 0.7, cell * (0.17 - 0.03 * abs(way)), cell * 0.06)
    mask = np.asarray(sheet.resize((SIZE, SIZE), Image.LANCZOS)) / 255.0
    f = np.fft.fftfreq(SIZE)
    soft = lambda a, w: np.real(np.fft.ifft2(np.fft.fft2(a) * np.exp(-2 * (np.pi * w) ** 2 * (f[:, None] ** 2 + f[None, :] ** 2))))  # noqa: E731
    dome = np.clip(soft(mask, 5) * 1.6 - 0.6, 0, 1) * mask
    height = 0.55 * soft(mask, 1.2) + 0.75 * dome
    shade = np.clip(1 - 1.1 * np.clip(soft(mask, 7) - 0.15, 0, 1) * (1 - mask), 0.25, 1)
    gold, ground = np.array([0.83, 0.5, 0.135]), np.array([0.13, 0.016, 0.013])
    tone = mask[:, :, None] * gold * (0.62 + 0.5 * dome + 0.05 * noise(rng, 40, 40))[:, :, None] + (1 - mask)[:, :, None] * ground * shade[:, :, None]
    dx, dy = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * 5, (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * 5
    n = np.dstack([-dx, dy, np.ones_like(height)])
    n = n / np.linalg.norm(n, axis=2, keepdims=True) * 0.5 + 0.5
    for tag, a in (("colour", srgb(np.clip(tone, 0, 1))), ("normal", n), ("orm", np.dstack([shade, np.where(mask > 0.5, 0.55, 1.0), mask]))):
        Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255 + 0.5)).save(os.path.join(OUT, f"gilt_scroll_{tag}.jpg"), quality=92)
    print(f"gilt_scroll: {mask.mean():.2f} of it gilt")


GOLD, BROWN, RED = np.array([0.72, 0.4, 0.075]), np.array([0.13, 0.05, 0.012]), np.array([0.105, 0.011, 0.009])


def gilding():
    """Leaf gold on carved wood: shallow dents and strokes of the tool, brown where it lies deep."""
    rng = np.random.default_rng(41)
    height = 0.5 * noise(rng, 9, 9) + 0.35 * noise(rng, 23, 17) + 0.16 * noise(rng, 70, 40)
    hollow = np.clip((-height - 0.35) / 0.8, 0, 1)
    worn = np.clip((noise(rng, 14, 14) + 0.6 * noise(rng, 90, 90) - 1.15) / 0.4, 0, 1)
    tone = np.ones((SIZE, SIZE, 3)) * (1 + 0.08 * noise(rng, 6, 6))[:, :, None]
    tone = tone * (1 - hollow[:, :, None] * np.array([0.42, 0.56, 0.72])) * (1 - worn[:, :, None] * np.array([0.5, 0.66, 0.75]))
    save("gilt_dents", tone, height, 9, 1 - 0.35 * hollow, 0.5 + 0.1 * noise(rng, 30, 30) + 0.25 * worn, 0.5)


def carved(name, wide, high, middle, free, cap, seed, extra=None):
    """One carved panel, mirrored about its middle: scrolls that grow out of a round thing at `middle` (x, y, radius) and get smaller towards the edges.
    `free(x, y)`: how far a place is from the edge; `cap(d)`: how large a scroll may be at a distance from the middle. Metres."""
    rng, big = np.random.default_rng(seed), SIZE * 2
    paint = Image.new("L", (big, big), 0)
    pen = ImageDraw.Draw(paint)
    at = lambda pts: [((x / wide + 0.5) * big, (1 - y / high) * big) for x, y in pts]  # noqa: E731

    def ribbon(line, wide_, both=True):
        """A band with a round back and a dark line on either side."""
        line = np.asarray(line, float)
        way = np.gradient(line, axis=0)
        way /= np.linalg.norm(way, axis=1, keepdims=True) + 1e-9
        side = np.stack([-way[:, 1], way[:, 0]], 1) * np.asarray(wide_)[:, None] / 2
        for hand in ((1, -1) if both else (1,)):
            for share, value in ((1.0, 90), (0.8, 160), (0.58, 205), (0.36, 235), (0.16, 255)):
                q = [(hand * x, y) for x, y in [*(line + side * share), *(line - side * share)[::-1]]]
                pen.polygon(at(q), fill=value)

    def leaf(foot, way, bend, long, wide_, both=True):
        k = np.linspace(0, 1, 14)
        ribbon(np.stack([foot[0] + long * np.cumsum(np.cos(way + bend * k)) / 14, foot[1] + long * np.cumsum(np.sin(way + bend * k)) / 14], 1), wide_ * np.sin(np.pi * np.clip(0.2 + 0.8 * k, 0, 1)) ** 0.75 + 0.002, both)

    def knob(x, y, r, both=True):
        for hand in ((1, -1) if both else (1,)):
            for share, value in ((1.0, 90), (0.86, 170), (0.65, 215), (0.4, 245), (0.2, 255)):
                pen.polygon(at([(hand * x + r * share * np.cos(a), y + r * share * np.sin(a)) for a in np.linspace(0, 6.283, 26)[:-1]]), fill=value)
    x, y = np.meshgrid(np.linspace(0, wide / 2, 220), np.linspace(0, high, 200))
    room = np.minimum(free(x, y), np.hypot(x - middle[0], y - middle[1]) - middle[2])
    room = np.minimum(room, x + 0.0)
    far, placed = np.hypot(x - middle[0], y - middle[1]) - middle[2], []
    while len(placed) < 170:
        r = np.minimum(room, cap(far))
        k = np.unravel_index(np.argmax(r - 0.05 * far * (r > 0.08)), r.shape)
        if r[k] < 0.032:
            break
        placed.append((x[k], y[k], r[k]))
        room = np.minimum(room, np.hypot(x - x[k], y - y[k]) - r[k])
    hands = []
    for n, (cx, cy, r) in enumerate(placed):
        near = min(range(n), key=lambda o: np.hypot(cx - placed[o][0], cy - placed[o][1]) - placed[o][2] - r, default=None)
        mother = placed[near] if near is not None and np.hypot(cx - placed[near][0], cy - placed[near][1]) - placed[near][2] < np.hypot(cx - middle[0], cy - middle[1]) - middle[2] else (*middle[:2], middle[2])
        hand = -hands[near] if near is not None and mother is placed[near] else (1 if cy > middle[1] else -1)
        hands.append(hand)
        a0 = np.arctan2(mother[1] - cy, mother[0] - cx)
        if r < 0.075:  # what is left between the scrolls is filled with leaves that point away from where they grow
            for turn, long in ((0, 2.3), (0.75, 1.7), (-0.75, 1.7)):
                leaf((cx + r * np.cos(a0), cy + r * np.sin(a0)), a0 + np.pi + turn, -turn * 0.8, r * long, r * 0.85)
            continue
        t = np.linspace(0, 1, 60)
        ang, out = a0 + hand * 9.6 * t, r * (0.94 - 0.7 * t ** 0.85)
        for k in range(9):  # flames on the outer side, laid along the scroll
            s = 0.03 + 0.072 * k
            a, d = a0 + hand * 9.6 * s, r * (0.94 - 0.7 * s ** 0.85)
            leaf((cx + d * np.cos(a), cy + d * np.sin(a)), a + hand * 0.55, hand * 1.25, r * (0.62 - 0.03 * k) * rng.uniform(0.9, 1.1), r * 0.29)
        ribbon(np.stack([cx + out * np.cos(ang), cy + out * np.sin(ang)], 1), r * (0.33 - 0.12 * t))
        for k in range(5):
            s = 0.16 + 0.12 * k
            a, d = a0 + hand * 9.6 * s, r * (0.94 - 0.7 * s ** 0.85)
            leaf((cx + d * np.cos(a), cy + d * np.sin(a)), a + np.pi - hand * 0.9, hand * 0.9, r * 0.34, r * 0.18)
        knob(cx, cy, r * 0.22)
    if extra:
        extra(ribbon, leaf, knob)
    height = np.asarray(paint.resize((SIZE, SIZE), Image.LANCZOS)) / 255.0
    f = np.fft.fftfreq(SIZE)
    soft = lambda a, w: np.real(np.fft.ifft2(np.fft.fft2(a) * np.exp(-2 * (np.pi * w) ** 2 * (f[:, None] ** 2 + f[None, :] ** 2))))  # noqa: E731
    gilt = np.clip((height - 0.2) / 0.12, 0, 1)
    lit = np.clip((height - 0.36) / 0.42, 0, 1) ** 1.2
    shade = np.clip(0.3 + 1.1 * (soft(height, 2) - 0.75 * soft(height, 9) + 0.2), 0.25, 1)
    tone = (1 - gilt)[:, :, None] * RED * shade[:, :, None] + gilt[:, :, None] * (BROWN + (GOLD - BROWN) * lit[:, :, None]) * (1 + 0.06 * noise(rng, 30, 30))[:, :, None]
    relief = soft(height, 1.2)
    dx, dy = (np.roll(relief, -1, 1) - np.roll(relief, 1, 1)) * 4.5, (np.roll(relief, -1, 0) - np.roll(relief, 1, 0)) * 4.5
    n = np.dstack([-dx, dy, np.ones_like(height)])
    n = n / np.linalg.norm(n, axis=2, keepdims=True) * 0.5 + 0.5
    for tag, a in (("colour", srgb(np.clip(tone, 0, 1))), ("normal", n), ("orm", np.dstack([shade, np.where(gilt > 0.5, 0.5, 1.0), gilt]))):
        Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255 + 0.5)).save(os.path.join(OUT, f"{name}_{tag}.jpg"), quality=92)
    print(f"{name}: {len(placed)} scrolls and leaves a side, {(height > 0.3).mean():.2f} of the picture gilt")


def gables():
    # above: a triangle 4.5 m wide and 3 m high; the wheel stands at 0.36 of the height (tools/families/roofs_world.py)
    slope = np.hypot(4.5 / 2, 3.0)
    ring = lambda r, w: lambda ribbon: ribbon([(r * np.cos(a), 1.08 + r * np.sin(a)) for a in np.linspace(0, 6.3, 90)], np.full(90, w), False)  # noqa: E731

    def round_wheel(ribbon, leaf, knob):
        ring(0.6, 0.075)(ribbon)
        ring(0.5, 0.05)(ribbon)
        for a in np.linspace(0, 2 * np.pi, 37)[:-1]:
            knob(0.55 * np.cos(a), 1.08 + 0.55 * np.sin(a), 0.022, False)
        for a in np.linspace(0, 2 * np.pi, 21)[:-1]:  # small flames round the ring
            leaf((0.63 * np.cos(a), 1.08 + 0.63 * np.sin(a)), a, 0.5, 0.13, 0.07, False)
        for r, y in ((0.11, 1.9), (0.08, 2.12), (0.055, 2.28)):  # and a bud above it on the axis
            for turn in (-0.9, -0.45, 0, 0.45, 0.9):
                leaf((0, y - r), np.pi / 2 + turn, -turn, r * 2.4, r * 0.8, False)
    carved("gable_upper", 4.5, 3.0, (0, 1.08, 0.66), lambda x, y: np.minimum(y - 0.05, ((4.5 / 2 - x) * 3.0 - y * 4.5 / 2) / slope - 0.05), lambda d: np.clip(0.4 - 0.13 * d, 0.06, 0.4), 42, round_wheel)

    def lower(ribbon, leaf, knob):
        for k in range(10, 0, -1):  # a flower in the middle: three rounds of petals
            for r, n, w in ((0.5, 16, 0.15), (0.34, 12, 0.13), (0.2, 8, 0.12)):
                if k == {0.5: 10, 0.34: 6, 0.2: 2}[r]:
                    for a in np.linspace(0, 2 * np.pi, n + 1)[:-1]:
                        leaf((0.05 * np.cos(a), 1.2 + 0.05 * np.sin(a)), a, 0.25, r, w, False)
        knob(0, 1.2, 0.09, False)
        for x in np.arange(0.11, 3.4, 0.22):  # leaves that hang in a row under the string
            leaf((x, 2.7), -np.pi / 2, 0, 0.34, 0.17)
            leaf((x + 0.11, 2.7), -np.pi / 2, 0, 0.2, 0.1)
        ribbon([(x, 0.04) for x in np.linspace(-3.4, 3.4, 40)], np.full(40, 0.06), False)
    carved("gable_lower", 6.8, 2.7, (0, 1.2, 0.54), lambda x, y: np.minimum(np.minimum(y - 0.1, 2.36 - y), 3.36 - x), lambda d: np.clip(0.52 - 0.115 * d, 0.07, 0.52), 43, lower)


def gilt_boards():
    """The gilded boards of a Thai gable as pictures for farther off, from the very lines tools/families/roofs_world.py builds them of."""
    lines = {}
    for node in ast.parse(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "families", "roofs_world.py"), encoding="utf-8").read()).body:
        if isinstance(node, ast.Assign):
            try:
                names, values = node.targets[0], ast.literal_eval(node.value)
            except ValueError:
                continue
            lines.update(zip([n.id for n in names.elts], values) if isinstance(names, ast.Tuple) else [(names.id, values)])
    low, high = lines["BOARD_LOW"], lines["BOARD_HIGH"]
    for name, long, tail, waves in (("upper", lines["UPPER"], lines["TAIL"], lines["UPPER_WAVES"]), ("lower", lines["LOWER"], lines["SHORT"], lines["LOWER_WAVES"])):
        wide = 1024 if name == "upper" else 512
        tall, k = round(wide * (high - low) / long), 4
        paint, solid = Image.new("RGB", (wide * k, tall * k), (0, 0, 0)), Image.new("L", (wide * k, tall * k), 0)
        pens = ImageDraw.Draw(paint), ImageDraw.Draw(solid)
        put = lambda pts: [((1 - u / long) * wide * k, (high - v) / (high - low) * tall * k) for u, v in pts]  # the slope runs up to the right  # noqa: E731
        colour = lambda t: tuple(int(255 * c) for c in srgb(np.clip(BROWN + (GOLD - BROWN) * t, 0, 1)))  # noqa: E731
        strands_ = [tail, *[[(u0 + u, v, w) for u, v, w in lines["WAVE"]] for u0 in waves]]
        smooth = []
        for line in strands_:
            a = np.array(line)
            t = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(a[:, :2], axis=0).T))])
            fine = np.stack([np.interp(np.linspace(0, t[-1], 160), t, a[:, c]) for c in range(3)], 1)
            for _ in range(3):
                fine[4:-4] = sum(np.roll(fine, o, 0) for o in range(-4, 5))[4:-4] / 9
            smooth.append(fine)
        under = lambda u: max([np.interp(u, f[:, 0], f[:, 1]) for f in smooth if f[0, 0] <= u <= f[:, 0].max()], default=-0.12)  # noqa: E731
        step = lines["FIN"]
        for n in range(int((long + 0.1) / step)):  # the fins
            for share, light in ((1.0, 0.02), (0.72, 0.4), (0.4, 0.72)):
                top, foot = [], []
                for a in np.linspace(-0.5, 0.5, 7):
                    u, v = 0.06 + (n + 0.5 + a * share) * step - 0.3, lines["FINS_TO"] - 0.1 * (2 * abs(a)) ** 2.5
                    top.append((u, v - (1 - share) * 0.02))
                    while v > under(min(max(u, 0), long)):
                        u, v = u + 0.0042, v - 0.01
                    foot.append((u, v))
                for pen, value in zip(pens, (colour(light), 255)):
                    pen.polygon(put(top + foot[::-1]), fill=value)
        for f in smooth:  # the serpents over them: brown at the edge, bright on the raised rims
            way = np.gradient(f[:, :2], axis=0)
            way /= np.linalg.norm(way, axis=1, keepdims=True)
            side = np.stack([-way[:, 1], way[:, 0]], 1) * f[:, 2:]
            for share, light in ((1.12, 0.0), (1.0, 0.8), (0.9, 1.35), (0.72, 0.62), (0.6, 1.0)):
                q = [tuple(p) for p in f[:, :2] + side * share] + [tuple(p) for p in (f[:, :2] - side * share)[::-1]]
                for pen, value in zip(pens, (colour(light), 255)):
                    pen.polygon(put(q), fill=value)
        a = np.asarray(solid.resize((wide, tall), Image.BOX)) / 255.0
        c = np.asarray(paint.resize((wide, tall), Image.BOX)) / 255.0 / np.maximum(a, 1e-3)[:, :, None]
        c = np.where(a[:, :, None] > 0.02, c, np.array(colour(0.6)) / 255.0)
        Image.fromarray(np.uint8(np.clip(np.dstack([c, a]), 0, 1) * 255 + 0.5), "RGBA").save(os.path.join(OUT, f"card_gilt_board_{name}.png"), optimize=True)
        print(f"card_gilt_board_{name}: {wide} x {tall}, {(a > 0.5).mean():.2f} of it covered")


def main():
    rng = np.random.default_rng(27)
    v, u = np.meshgrid(np.arange(SIZE) / SIZE, np.arange(SIZE) / SIZE, indexing="ij")
    wander = 0.012 * np.sin(2 * np.pi * (3 * v + 0.13)) + 0.008 * np.sin(2 * np.pi * (5 * v + 0.6))  # shares of a tile
    place = u * TILES + wander
    tile, s = np.floor(place).astype(int) % TILES, place % 1
    smooth = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
    lip = smooth(0, 0.018, s) * (1 - smooth(0.05, 0.1, s))
    height = 0.62 * (1 - s) * smooth(0, 0.012, s) + 0.38 * lip  # in shares of the lip
    fine = 0.5 * noise(rng, 96, 96) + 0.5 * noise(rng, 220, 220)
    height = height + 0.018 * fine
    shade = smooth(0.93, 0.995, s)
    # tone: each tile its own, in broad bands across the rows; stains that run down; a paler worn lip; the joint dark
    bands = rng.uniform(-1, 1, (9, TILES))
    soft = noise(rng, 14, 6)
    tone = 1 + 0.13 * bands[(v * 9).astype(int) % 9, tile] * (0.6 + 0.4 * np.cos(2 * np.pi * (v * 9 % 1 - 0.5))) + 0.10 * soft + 0.07 * noise(rng, 40, 12) + 0.05 * fine
    tone = tone * (1 + 0.16 * lip) * (1 - 0.62 * shade)
    tone = np.clip(tone * 0.5 / tone.mean(), 0.02, 0.98)
    pixel = METRES / SIZE
    deep = 0.011 / (2 * pixel)
    dx, dy = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * deep, (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * deep
    n = np.dstack([-dx, dy, np.ones_like(height)])
    n = n / np.linalg.norm(n, axis=2, keepdims=True) * 0.5 + 0.5
    ao = 1 - 0.65 * shade
    rough = 0.5 + 0.06 * soft + 0.05 * fine - 0.05 * lip
    rough = rough * 0.5 / rough.mean()
    for tag, a in (("colour", np.repeat(srgb(tone)[:, :, None], 3, 2)), ("normal", n), ("orm", np.dstack([ao, rough, np.ones_like(rough)]))):
        Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255 + 0.5)).save(os.path.join(OUT, f"tile_joints_{tag}.jpg"), quality=90)
    print(f"tile_joints: mean {tone.mean():.3f} in linear light")


if __name__ == "__main__":
    main()
    strands("reed_face", 31, 1.2, 26000, (0.03, 0.062), (0.0045, 0.0072), 0.09, 1.3, 3.4)
    palm()
    house_panels()
    palm_fringe()
    reed_ends()
    gilt_scroll()
    gilding()
    gables()
    gilt_boards()
