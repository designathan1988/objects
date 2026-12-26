"""Draws the sea of an oceanarium into objects/textures. For `card`: card_sea.png (the far wall of a tank: one blue, lighter where the day falls in, with the ghosts of fish far off), card_sea_side.png
(the same without fish), card_sea_upper.png (its upper half, for over a tunnel), card_sea_top.png (the surface seen from below, with the net of light that plays in it), card_bubbles.png (a column of air that rises), card_shoal.png (a ball of small fish, for the medium and the far view). To be laid on bodies, with their normals and roughness:
card_twigs_1.png and card_twigs_2.png (the furred arms of a soft coral), spotted_* (the skin of a whale shark, for its fins), shark_whole_* (the same for its body: once along it from the nose, once round it), coral_polyp_* and coral_arm_* (fine fuzz), sea_ground_* (rippled sand under a net of light), fish_jack_*, fish_tuna_*, fish_reef_* (the skins of three fish). From nothing but numbers. Usage: python3 tools/make_sea_textures.py"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "objects", "textures")
lin = lambda s: np.where(s <= 0.04045, s / 12.92, ((s + 0.055) / 1.055) ** 2.4)
srgb = lambda l: np.where(l <= 0.0031308, l * 12.92, 1.055 * np.clip(l, 0, None) ** (1 / 2.4) - 0.055)
colour = lambda h: lin(np.array([int(h[k:k + 2], 16) / 255 for k in (1, 3, 5)]))
save = lambda rgb, name: Image.fromarray(np.uint8(np.clip(srgb(rgb), 0, 1) * 255 + 0.5)).save(os.path.join(OUT, name), **(dict(quality=90) if name.endswith("jpg") else dict(optimize=True)))


def noise(chance, high, wide, waves, spread=0.5):
    """Soft noise that joins at its edges, with about `waves` waves from top to bottom."""
    fy, fx = np.meshgrid(np.fft.fftfreq(high) * high, np.fft.fftfreq(wide) * high, indexing="ij")
    f = np.exp(-(np.log(np.maximum(np.hypot(fx, fy), 1e-3) / waves) / spread) ** 2)
    n = np.real(np.fft.ifft2(np.fft.fft2(chance.normal(size=(high, wide))) * f))
    return n / n.std()


def relief(name, height, deep, rgb, rough):
    """The three pictures of a surface: colour, normals (green up) and shade, roughness, metal."""
    save(rgb, f"{name}_colour.jpg")
    dx, dy = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * deep, (np.roll(height, 1, 0) - np.roll(height, -1, 0)) * deep
    n = np.dstack([-dx, -dy, np.ones_like(dx)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    Image.fromarray(np.uint8(n * 127.5 + 127.5)).save(os.path.join(OUT, f"{name}_normal.jpg"), quality=92)
    shade = np.clip(0.55 + 0.45 * height, 0, 1)
    Image.fromarray(np.uint8(np.dstack([shade, np.full_like(shade, rough / 2), np.zeros_like(shade)]) * 255)).save(os.path.join(OUT, f"{name}_orm.jpg"), quality=90)


def fish(d, x, y, long, way, tone, high=0.3):
    """A small fish on a drawing: a leaf and a forked tail."""
    a = [(0.5, 0), (0.3, -0.75), (0.02, -1), (-0.25, -0.6), (-0.36, -0.14), (-0.5, -0.9), (-0.44, 0), (-0.5, 0.9), (-0.36, 0.14), (-0.25, 0.6), (0.02, 1), (0.3, 0.75)]
    d.polygon([(x + way * u * long, y + v * long * high / 2) for u, v in a], fill=tone)


def water():
    chance = np.random.default_rng(3)
    high, wide = 640, 1280
    y = np.linspace(0, 1, high)
    stops = [(0, "#93e6ff"), (0.05, "#4fc4fb"), (0.2, "#1f9df5"), (0.5, "#0a79ea"), (0.8, "#0860d6"), (0.93, "#1572d8"), (1, "#3c9ce4")]
    tone = np.stack([np.interp(y, [s for s, _ in stops], [colour(h)[k] for _, h in stops]) for k in range(3)], 1)[:, None, :]
    cloud = 1 + 0.07 * noise(chance, high, wide, 1.6)[..., None] + 0.03 * noise(chance, high, wide, 5)[..., None]
    top = np.exp(-y / 0.16)[:, None, None] * np.clip(noise(chance, high, wide, 2.6), 0, 3)[..., None] * 0.09  # where the day falls in, as broad soft patches
    sea = tone * cloud + top * colour("#bff0ff")
    save(sea, "card_sea_side.png")
    save(sea[:int(high * 0.52)], "card_sea_upper.png")
    ghosts = Image.new("L", (wide * 2, high * 2), 0)
    d = ImageDraw.Draw(ghosts)
    for _ in range(90):
        fish(d, chance.uniform(0.02, 0.98) * wide * 2, chance.uniform(0.12, 0.86) * high * 2, chance.uniform(14, 40), chance.choice([-1, 1]), int(chance.uniform(40, 120)), chance.uniform(0.28, 0.42))
    veil = np.asarray(ghosts.filter(ImageFilter.GaussianBlur(2.2)).resize((wide, high), Image.LANCZOS))[..., None] / 255
    save(sea * (1 - veil) + veil * colour("#8fd0f4"), "card_sea.png")


def surface():
    chance = np.random.default_rng(21)
    size = 768
    net = np.zeros((size, size))
    for waves, share in ((5, 0.6), (9, 0.4)):
        n = noise(chance, size, size, waves, 0.35) + 0.5 * noise(chance, size, size, waves * 1.7, 0.35)
        net += share * np.exp(-(np.abs(n) / 0.16) ** 0.8)  # bright where two slopes of the waves meet
    glow = np.clip(0.5 + 0.22 * noise(chance, size, size, 1.6), 0, 1)
    tone = colour("#2f9fe6") * (1 - glow[..., None]) + colour("#7fd4f7") * glow[..., None]
    save(tone + np.clip(net, 0, 1)[..., None] * colour("#9fe0f5") * 0.55, "card_sea_top.png")


def bubbles():
    chance = np.random.default_rng(8)
    high, wide, fine = 1024, 256, 3
    im = Image.new("L", (wide * fine, high * fine), 0)
    d = ImageDraw.Draw(im)
    for _ in range(1500):
        t = chance.uniform(0, 1) ** 0.8  # 0 at the stone they come from, 1 at the surface
        x, y, r = wide * (0.5 + (0.05 + 0.3 * t) * chance.normal() * 0.6), high * (1 - t), chance.uniform(1.1, 3.6) * (0.6 + 0.6 * t)
        if r < x < wide - r and r < y < high - r:
            d.ellipse([(x - r) * fine, (y - r * 0.8) * fine, (x + r) * fine, (y + r * 0.8) * fine], fill=255)
    a = np.asarray(im.resize((wide, high), Image.LANCZOS))
    Image.fromarray(np.dstack([np.full((high, wide), 188, np.uint8)] * 3 + [a])).save(os.path.join(OUT, "card_bubbles.png"), optimize=True)


def shoal():
    """Some six hundred small fish in a closed ball, nearly all one way, brighter where the light falls from above."""
    chance = np.random.default_rng(4)
    size, fine = 768, 3
    im = Image.new("RGBA", (size * fine, size * fine), (150, 170, 165, 0))
    d = ImageDraw.Draw(im)
    spots = []
    for _ in range(640):
        a, r, z = chance.uniform(0, 6.283), 0.46 * chance.uniform(0, 1) ** 0.5, chance.uniform(0, 1)
        spots.append((z, 0.5 + r * np.cos(a), 0.5 + r * np.sin(a) * 0.95))
    for z, x, y in sorted(spots):
        k = (0.5 + 0.5 * z) * (1.12 - 0.4 * y) * chance.uniform(0.82, 1.1)
        fish(d, x * size * fine, y * size * fine, 0.046 * size * fine * (0.8 + 0.3 * z), 1 if chance.uniform() < 0.95 else -1, tuple(int(min(255, c * k)) for c in (196, 214, 196)) + (255,), 0.34)
    im.resize((size, size), Image.LANCZOS).save(os.path.join(OUT, "card_shoal.png"), optimize=True)


def spotted():
    """0.8 m of the skin of a whale shark, to the right along the body: small pale spots of many sizes, faint pale bars between their rows."""
    chance = np.random.default_rng(11)
    size, many, fine = 768, 13, 3
    im = Image.new("L", (size * fine, size * fine), 0)
    d = ImageDraw.Draw(im)
    step = size * fine / many
    for p in range(many):
        for q in range(many):
            if chance.uniform() < 0.1:
                continue
            x, y, r, tone = (p + 0.5 + chance.uniform(-0.3, 0.3)) * step, (q + 0.5 * (p % 2) + chance.uniform(-0.3, 0.3)) * step, step * chance.choice([0.09, 0.13, 0.18], p=[0.35, 0.45, 0.2]), int(chance.uniform(150, 255))
            for a in (-size * fine, 0, size * fine):
                for b in (-size * fine, 0, size * fine):
                    d.ellipse([x + a - r * 1.15, y + b - r, x + a + r * 1.15, y + b + r], fill=tone)
    spots = np.asarray(im.filter(ImageFilter.GaussianBlur(fine * 1.6)).resize((size, size), Image.LANCZOS)) / 255
    x = ((np.arange(size) / size * many)[None, :] + 0.12 * noise(chance, size, size, 4)) % 1
    line = np.exp(-(np.minimum(x, 1 - x) / 0.06) ** 2) * np.clip(0.4 + 0.5 * noise(chance, size, size, 7), 0, 1) * 0.28
    pale = np.clip(np.maximum(spots, line), 0, 1)[..., None] * 0.95
    base = colour("#2f5d80") * (1 + 0.12 * noise(chance, size, size, 5)[..., None] + 0.05 * noise(chance, size, size, 30)[..., None])
    relief("spotted", 0.5 + 0.12 * noise(chance, size, size, 80), 0.5, base * (1 - pale) + pale * colour("#c4dae4"), 0.55)


SHARK = 0.5531  # the way round a whale shark, in its lengths, as recipe.py lays a picture on its rings (tools/families/public_sea.py)


def shark_whole():
    """One length to the right from the nose, once round upwards from the middle of a side. Grey-blue back with spots in loose rows and faint bars, thinning out where the grey fades into the white belly over a
    hand's breadth; three soft ridges on each flank, five gills, an eye."""
    chance, size = np.random.default_rng(23), 1536
    u, v = np.meshgrid((np.arange(size) + 0.5) / size, 1 - (np.arange(size) + 0.5) / size)
    turn = 360 * (v % SHARK) / SHARK
    side = np.where(turn < 90, turn, np.where(turn < 270, 180 - turn, turn - 360))  # degrees over the middle of the nearer side: 90 the back, -90 the belly
    chin = np.clip((0.13 - u) / 0.09, 0, 1)
    edge = side + 4 * noise(chance, size, size, 5) + 1.6 * noise(chance, size, size, 24)
    grey = np.clip((edge + 32 + 34 * chin) / 26, 0, 1)
    grey = grey * grey * (3 - 2 * grey)
    im = Image.new("L", (size * 2, size * 2), 0)
    d = ImageDraw.Draw(im)
    step = 0.0205
    for a in range(int(1 / step)):
        for b in range(int(SHARK / step) + 1):
            if chance.uniform() < 0.12:
                continue
            x, y = (a + 0.5 + chance.uniform(-0.28, 0.28)) * step, (b + 0.5 * (a % 2) + chance.uniform(-0.28, 0.28)) * step
            q = step * chance.choice([0.13, 0.19, 0.26], p=[0.35, 0.45, 0.2]) * (0.7 if x < 0.12 else 1)
            for lap in (0, SHARK):
                yy = 1 - (y + lap)
                d.ellipse([(x - q) * size * 2, (yy - q) * size * 2, (x + q) * size * 2, (yy + q) * size * 2], fill=int(chance.uniform(140, 250)))
    spots = np.asarray(im.filter(ImageFilter.GaussianBlur(2.4)).resize((size, size), Image.LANCZOS)) / 255
    bar = (u / step + 0.1 * noise(chance, size, size, 6)) % 1
    bars = np.exp(-(np.minimum(bar, 1 - bar) / 0.07) ** 2) * np.clip(0.35 + 0.5 * noise(chance, size, size, 8), 0, 1) * 0.3
    pale = np.clip(np.maximum(spots, bars), 0, 1) * np.clip((side + 26) / 34, 0, 1)
    along = np.clip((u - 0.16) / 0.12, 0, 1) * np.clip((0.86 - u) / 0.16, 0, 1)
    ridge = sum(np.exp(-((side - s - 3 * np.sin(6 * u)) / 3.4) ** 2) for s in (20, 42, 64)) * along
    back = colour("#2c5674") * (1 + 0.12 * noise(chance, size, size, 5) + 0.05 * noise(chance, size, size, 40))[..., None] * (0.9 + 0.22 * ridge)[..., None]
    tone = back * (1 - pale)[..., None] + colour("#c6dae3") * pale[..., None]
    tone = tone * grey[..., None] + colour("#dfe9ec") * (1 - grey)[..., None]
    for k in range(5):
        slit = np.exp(-((u - 0.205 - 0.0155 * k - 0.004 * ((side - 2) / 18) ** 2) / 0.0014) ** 2) * np.clip((21 - np.abs(side - 2)) / 5, 0, 1)
        tone = tone * (1 - 0.72 * slit)[..., None]
    far = np.hypot(u - 0.0665, (side - 7) / 360 * SHARK * 1.25)
    for q, h in ((0.0078, "#6f8ea0"), (0.0056, "#0b1318")):
        k = np.clip((q - far) / 0.0012 + 0.5, 0, 1)[..., None]
        tone = tone * (1 - k) + k * colour(h)
    relief("shark_whole", np.clip(0.3 + 0.6 * ridge + 0.02 * noise(chance, size, size, 120), 0, 1), 2.4, tone, 0.5)


def twigs(name, seed):
    """A soft coral from the side: from the head of its trunk many thin arms rise a little and hang, every one furred with tiny branchlets that end in a bright knob."""
    chance, size, fine = np.random.default_rng(seed), 768, 2
    im = Image.new("RGBA", (size * fine, size * fine), (150, 150, 150, 0))
    d = ImageDraw.Draw(im)
    dot = lambda x, y, q, tone: d.ellipse([(x - q) * size * fine, (1 - y - q) * size * fine, (x + q) * size * fine, (1 - y + q) * size * fine], fill=(int(tone), int(tone), int(tone), 255))
    arms = []
    for _ in range(46):
        way, deep, low = chance.choice((-1, 1)), chance.uniform(0.45, 1), chance.uniform(0, 1)
        x0, y0 = 0.5 + way * (0.03 + 0.2 * low) * chance.uniform(0.4, 1.1), 0.34 + 0.4 * low + chance.uniform(-0.05, 0.05)
        up = chance.uniform() < 0.3
        arms.append((deep, x0, y0, way * chance.uniform(0.08, 0.27), chance.uniform(0.18, 0.4) if up else chance.uniform(0.02, 0.2), chance.uniform(0.15, 0.3) if up else chance.uniform(0.2, 0.42), chance.uniform(0, 6.3)))
    for deep, x0, y0, out, rise, fall, wave in sorted(arms):
        for s in np.linspace(0, 1, 70):
            x, y = x0 + out * s + 0.012 * np.sin(5 * s + wave), y0 + rise * s - fall * s * s
            if y < 0.02:
                break
            dot(x, y, 0.0085 * (1.15 - 0.55 * s), 125 * deep + 30)
            for _ in range(3):
                a, long = chance.uniform(0, 6.283), chance.uniform(0.011, 0.024) * (1.1 - 0.35 * s)
                tone = (128 + 70 * chance.uniform() + 30 * np.sin(a)) * (0.55 + 0.45 * deep)
                for k in (0.45, 0.75, 1.0):
                    dot(x + long * k * np.cos(a), y + long * k * np.sin(a), 0.003 + 0.0018 * k, min(250, tone * (0.8 + 0.25 * k)))
    im.resize((size, size), Image.LANCZOS).save(os.path.join(OUT, f"card_{name}.png"), optimize=True)


def polyps():
    """A surface of fine short fuzz, for every coral; `coral_arm`: the same over one metre of a branch from its pale tip, on the left, to its foot."""
    size, chance = 1024, np.random.default_rng(14)
    fuzz = np.clip(0.5 + 0.2 * noise(chance, size, size, 210, 0.22) + 0.14 * noise(chance, size, size, 110, 0.25), 0, 1) ** 1.2
    drift = 0.07 * noise(chance, size, size, 7) + 0.05 * noise(chance, size, size, 22)
    relief("coral_polyp", fuzz, 3.2, np.repeat((0.24 + 0.4 * fuzz + drift)[..., None], 3, 2), 0.85)
    x = (np.arange(size) / size)[None, :]
    body, tip = (0.22 + 0.36 * fuzz + drift) * (1.12 - 0.6 * np.clip(x / 0.7, 0, 1)), np.exp(-(x / 0.045) ** 2)
    relief("coral_arm", fuzz, 3.2, np.repeat((body * (1 - tip) + (0.75 + 0.25 * fuzz) * tip)[..., None], 3, 2), 0.85)


def sand():
    """2.4 m of the ground of the sea: ripples, and over them the net of light that the waves throw down."""
    size, chance = 1024, np.random.default_rng(19)
    y = np.arange(size)[:, None] / size
    x = np.arange(size)[None, :] / size
    ripple = np.sin(2 * np.pi * (26 * y + 0.3 * noise(chance, size, size, 2.2) + 0.12 * np.sin(2 * np.pi * 2 * x)))
    ripple = np.sign(ripple) * np.abs(ripple) ** 0.8 * np.clip(0.65 + 0.35 * noise(chance, size, size, 3), 0.1, 1.2)
    net = np.zeros((size, size))
    for waves, share in ((4, 0.65), (7, 0.45)):
        n = noise(chance, size, size, waves, 0.33) + 0.45 * noise(chance, size, size, waves * 1.8, 0.33)
        net += share * np.exp(-(np.abs(n) / 0.12) ** 0.85)
    grain = 0.05 * noise(chance, size, size, 150)
    tone = 0.38 + 0.05 * ripple + grain + 0.42 * np.clip(net, 0, 1)
    relief("sea_ground", np.clip(0.5 + 0.3 * ripple + grain, 0, 1), 3, np.repeat(tone[..., None], 3, 2), 0.9)


# Three kinds of fish, their bodies told in tools/families/public_sea.py: `girth`: the way round one, in lengths of the fish
GIRTH = dict(jack=0.7226, tuna=0.5957, reef=0.8482)


def fish_skins():
    """One length of the fish to the right from its nose, once round it upwards from the middle of a side: over the back, down the other side, under the belly. Dark back, shining side, pale belly, an eye, a gill, a mouth."""
    size = 512
    u, v = np.meshgrid((np.arange(size) + 0.5) / size, 1 - (np.arange(size) + 0.5) / size)
    for kind, back, side, belly, seed in (("jack", "#3c6679", "#9fbcc4", "#dbe6e4", 3), ("tuna", "#20405e", "#8aa7b8", "#d5dfe2", 5), ("reef", "#c79a2c", "#e0bf4a", "#efe0a0", 7)):
        chance, girth = np.random.default_rng(seed), GIRTH[kind]
        turn = 2 * np.pi * (v % girth) / girth
        up = np.sin(turn)
        soft = lambda a, b: np.clip((up + 0.05 * noise(chance, size, size, 12) - a) / (b - a), 0, 1)[..., None]
        tone = colour(belly) + (colour(side) - colour(belly)) * soft(-0.75, -0.3)
        tone = tone + (colour(back) - tone) * soft(0.2, 0.62)
        scales = 1 + 0.09 * noise(chance, size, size, 90)[..., None] * (np.abs(up)[..., None] < 0.9)
        if kind == "tuna":  # wavy lines on its back
            scales = scales * (1 - 0.35 * (np.sin(2 * np.pi * (24 * u + 0.6 * up)) > 0.45)[..., None] * soft(0.35, 0.6))
        if kind == "jack":  # its yellow line from the eye to the tail
            band = np.exp(-((up - 0.16) / 0.09) ** 2)[..., None] * np.clip((u - 0.12) / 0.1, 0, 1)[..., None]
            tone = tone * (1 - 0.55 * band) + 0.55 * band * colour("#cfae45")
        tone = tone * scales
        across = np.minimum(np.abs(turn), np.minimum(np.abs(turn - np.pi), np.abs(turn - 2 * np.pi))) * girth / (2 * np.pi) * np.where(up >= 0, 1, -1)  # how far above the middle of the nearer side
        far = np.hypot(u - 0.105, across - 0.02)
        gill = np.exp(-((u - 0.215 + 1.2 * (across - 0.01) ** 2 * 12) / 0.006) ** 2) * (np.abs(across) < 0.09)
        mouth = np.exp(-((across + 0.014 + 0.12 * u) / 0.004) ** 2) * (u < 0.06)
        tone = tone * (1 - 0.55 * np.maximum(gill, mouth))[..., None]
        for r, h in ((0.021, "#d8dccb"), (0.0135, "#0a1016")):
            k = np.clip((r - far) / 0.003 + 0.5, 0, 1)[..., None]
            tone = tone * (1 - k) + k * colour(h)
        relief(f"fish_{kind}", 0.5 + 0.1 * noise(chance, size, size, 90), 0.6, tone, 0.5)


if __name__ == "__main__":
    for make in (water, surface, bubbles, shoal, spotted, shark_whole, polyps, sand, fish_skins):
        make()
    twigs("twigs_1", 5)
    twigs("twigs_2", 9)
