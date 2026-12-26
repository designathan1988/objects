"""Draws the sea of an oceanarium into objects/textures. For `card`: card_sea.png (the far wall of a tank: one blue, lighter where the day falls in, with the ghosts of fish far off), card_sea_side.png
(the same without fish), card_sea_upper.png (its upper half, for over a tunnel), card_sea_top.png (the surface seen from below, with the net of light that plays in it), card_bubbles.png (a column of air that rises), card_shoal.png (a ball of small fish, for the medium and the far view). To be laid on bodies, with their normals and roughness:
spotted_* (the skin of a whale shark: pale spots in rows between pale lines), coral_brain_* (winding ridges), coral_polyp_* (close grains), coral_arm_* (one metre of a branch from its pale tip, on the left, to its foot). From nothing but numbers. Usage: python3 tools/make_sea_textures.py"""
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
    chance = np.random.default_rng(4)
    size, fine = 512, 3
    im = Image.new("RGBA", (size * fine, size * fine), (170, 180, 160, 0))
    d = ImageDraw.Draw(im)
    for _ in range(260):
        a, r = chance.uniform(0, 6.283), 0.44 * chance.uniform(0, 1) ** 0.6
        x, y = 0.5 + r * np.cos(a), 0.5 + r * np.sin(a) * 0.92
        k = int(chance.uniform(150, 235) * (1.1 - 0.35 * y))
        fish(d, x * size * fine, y * size * fine, 0.062 * size * fine, 1 if chance.uniform() < 0.92 else -1, (k, min(255, k + 8), int(k * 0.86), 255), 0.32)
    im.resize((size, size), Image.LANCZOS).save(os.path.join(OUT, "card_shoal.png"), optimize=True)


def spotted():
    """0.8 m of skin: to the right along the body."""
    chance = np.random.default_rng(11)
    size, many, fine = 512, 8, 3
    im = Image.new("L", (size * fine, size * fine), 0)
    d = ImageDraw.Draw(im)
    step = size * fine / many
    dot = lambda x, y, r, tone: [d.ellipse([x + a - r, y + b - r, x + a + r, y + b + r], fill=tone) for a in (-size * fine, 0, size * fine) for b in (-size * fine, 0, size * fine)]
    for p in range(many):
        for q in range(many):
            dot((p + 0.5 + chance.uniform(-0.12, 0.12)) * step, (q + 0.5 * (p % 2) + chance.uniform(-0.12, 0.12)) * step, step * chance.uniform(0.13, 0.21), int(chance.uniform(190, 255)))
    spots = np.asarray(im.filter(ImageFilter.GaussianBlur(fine * 1.2)).resize((size, size), Image.LANCZOS)) / 255
    x = (np.arange(size) / size * many) % 1
    line = np.exp(-((np.minimum(x, 1 - x)) / 0.045) ** 2)[None, :] * np.clip(0.55 + 0.4 * noise(chance, size, size, 6), 0, 1) * 0.5
    pale = np.clip(np.maximum(spots, line), 0, 1)[..., None]
    base = colour("#345a74") * (1 + 0.1 * noise(chance, size, size, 5)[..., None])
    relief("spotted", 0.5 + 0.12 * noise(chance, size, size, 60), 0.6, base * (1 - pale) + pale * colour("#c3d6df"), 0.55)


def corals():
    size, chance = 512, np.random.default_rng(6)
    fy, fx = np.meshgrid(np.fft.fftfreq(size) * size, np.fft.fftfreq(size) * size, indexing="ij")
    ring = np.exp(-((np.hypot(fx, fy) - 12) / 2.4) ** 2)
    h = chance.normal(size=(size, size))
    for _ in range(60):  # one width of ridge kept, high and low driven apart: it winds as a brain coral does
        h = np.real(np.fft.ifft2(np.fft.fft2(h) * ring))
        h = np.tanh(2.2 * h / h.std())
    h = np.real(np.fft.ifft2(np.fft.fft2(h) * np.exp(-(np.hypot(fx, fy) / 42) ** 2)))
    h = np.clip((h - h.min()) / (h.max() - h.min()), 0, 1)
    grain = 1 + 0.08 * noise(chance, size, size, 70)[..., None]
    tone = (0.2 + 0.62 * h ** 1.2)[..., None] * grain
    relief("coral_brain", h, 9, np.repeat(tone, 3, 2), 0.8)
    p = np.full((size, size), 9.0)
    gy, gx = np.mgrid[0:size, 0:size]
    many = 20
    for a in range(many):
        for b in range(many):
            x, y = (a + 0.5 * (b % 2) + chance.uniform(-0.2, 0.2)) * size / many, (b + 0.5 + chance.uniform(-0.2, 0.2)) * size / many
            dx, dy = np.abs(gx - x) % size, np.abs(gy - y) % size
            p = np.minimum(p, np.hypot(np.minimum(dx, size - dx), np.minimum(dy, size - dy)) / (size / many))
    h = np.sqrt(np.clip(1 - (p / 0.56) ** 2, 0, 1)) * (1 - 0.5 * np.exp(-(p / 0.13) ** 2))  # a grain with a small mouth in its middle
    tone = (0.36 + 0.26 * h)[..., None]
    relief("coral_polyp", h, 5, np.repeat(tone, 3, 2), 0.8)


def arms():
    """From the tip: pale and smooth, then the colour of the coral, its grains standing out, darker towards the foot."""
    size, chance = 1024, np.random.default_rng(14)
    x = (np.arange(size) / size)[None, :]
    bumps = np.clip(0.5 + 0.3 * noise(chance, size, size, 52, 0.22) + 0.12 * noise(chance, size, size, 22, 0.3), 0, 1)
    h = bumps * np.clip((x + 0.02) / 0.05, 0.35, 1)
    body = (0.2 + 0.3 * bumps) * (1.12 - 0.55 * np.clip(x / 0.75, 0, 1))
    tip = np.exp(-(x / 0.05) ** 2)
    tone = (body * (1 - tip) + 0.98 * tip)[..., None] * np.array([1.0, 1.0, 1.0]) + (tip * 0.0)[..., None]
    relief("coral_arm", h, 7, np.repeat(tone[..., :1], 3, 2), 0.75)


if __name__ == "__main__":
    for make in (water, surface, bubbles, shoal, spotted, corals, arms):
        make()
