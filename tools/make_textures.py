"""Makes objects/textures/ from CC0 sources and from nothing at all (procedural). Usage: python tools/make_textures.py folder/of/sources [name ...] (only these)
Every picture: colour is neutral, its mean is 0.5 in linear light, so albedo = rgb x map x 2 and a colour changes without a new texture;
normal has Y up; orm holds occlusion, roughness (0.5 = what the material says) and metal. The grain runs along u."""
import os, sys
import numpy as np
from PIL import Image, ImageFile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "objects", "textures")
SRC = sys.argv[1]
ONLY = set(sys.argv[2:])
rng = np.random.default_rng(7)
ImageFile.MAXBLOCK = 1 << 24  # room for a whole picture: the encoder cannot wait

lin = lambda s: np.where(s <= 0.04045, s / 12.92, ((s + 0.055) / 1.055) ** 2.4)
srgb = lambda l: np.where(l <= 0.0031308, l * 12.92, 1.055 * np.clip(l, 0, None) ** (1 / 2.4) - 0.055)


def picture(path, size=1024):
    im = Image.open(path).convert("RGB")
    if im.size[0] == 2 * im.size[1]:  # half a picture: laid twice, never stretched
        two = Image.new("RGB", (im.size[0], im.size[0]))
        two.paste(im, (0, 0))
        two.paste(im, (0, im.size[1]))
        im = two
    if im.size != (size, size):
        im = im.resize((size, size), Image.LANCZOS)
    return np.asarray(im, np.float32) / 255


def blurred(a, sigma):
    """A wrapping blur, by its spectrum."""
    fy, fx = np.fft.fftfreq(a.shape[0])[:, None], np.fft.fftfreq(a.shape[1])[None]
    g = np.exp(-2 * (np.pi * sigma) ** 2 * (fx ** 2 + fy ** 2))
    return np.fft.ifft2(np.fft.fft2(a, axes=(0, 1)) * (g[..., None] if a.ndim == 3 else g), axes=(0, 1)).real


def band(size, low, high, stretch=1.0):
    """Wrapping noise between two sizes of detail (pixels), of mean 0 and deviation 1; `stretch` draws it out along u."""
    fy, fx = np.fft.fftfreq(size)[:, None], np.fft.fftfreq(size)[None] * stretch
    f = np.hypot(fx, fy)
    a = np.fft.ifft2(np.fft.fft2(rng.standard_normal((size, size))) * (np.exp(-(f * low) ** 2 * 2) - np.exp(-(f * high) ** 2 * 2))).real
    return (a - a.mean()) / a.std()


def neutral(colour, contrast=1.0, even=0.0, hue=1.0):
    """Linear colour with a mean of 0.5 in each channel; `even` takes out what is lighter or darker over large areas."""
    c = lin(colour)
    if even:
        wide = blurred(c, 90)
        c = c / (wide / wide.mean((0, 1)) * even + (1 - even))
    c = c / c.mean((0, 1))
    grey = c.mean(2, keepdims=True)
    c = 1 + ((grey + (c - grey) * hue) - 1) * contrast
    c = np.clip(c / c.mean((0, 1)) * 0.5, 0.0, 1.0)
    return c


def save(name, colour, normal, rough, ao=None, metal=None, size=1024):
    if ONLY and name not in ONLY:
        return
    os.makedirs(OUT, exist_ok=True)
    n = lambda a: Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255 + 0.5))
    fit = lambda im: im if im.size == (size, size) else im.resize((size, size), Image.LANCZOS)
    ao = np.ones_like(rough) if ao is None else ao
    metal = np.ones_like(rough) if metal is None else metal
    r = np.clip(rough / max(rough.mean(), 1e-3) * 0.5, 0.05, 1)
    for tag, a, q in (("colour", srgb(colour), 90), ("normal", normal, 92), ("orm", np.dstack([ao, r, metal]), 88)):
        fit(n(a)).save(os.path.join(OUT, f"{name}_{tag}.jpg"), quality=q, subsampling=0 if tag != "orm" else 2, optimize=True)
    print(name, "mean", np.round(colour.mean((0, 1)), 3))


def tuned(normal, strength):
    v = normal * 2 - 1
    v[..., :2] -= v[..., :2].mean((0, 1))
    v[..., :2] *= strength
    v[..., 2] = np.sqrt(np.clip(1 - (v[..., :2] ** 2).sum(2), 0.05, 1))
    return v / np.linalg.norm(v, axis=2, keepdims=True) * 0.5 + 0.5


def from_height(h, strength):
    dx, dy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * strength, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * strength
    v = np.dstack([-dx, dy, np.ones_like(h)])  # rows run down, Y runs up
    return v / np.linalg.norm(v, axis=2, keepdims=True) * 0.5 + 0.5


def turned(colour, normal, *flat):
    """A quarter turn, so that an upright grain runs along u."""
    v = np.rot90(normal * 2 - 1).copy()
    v = np.dstack([-v[..., 1], v[..., 0], v[..., 2]]) * 0.5 + 0.5
    return (np.rot90(colour).copy(), v) + tuple(np.rot90(a).copy() for a in flat)


def haven(name, out, upright=False, contrast=1.0, even=0.6, strength=1.0, hue=1.0):
    if ONLY and out not in ONLY:
        return
    p = lambda k: os.path.join(SRC, f"{name}_{k}.jpg")
    c, n, arm = picture(p("diffuse")), picture(p("nor_gl")), picture(p("arm"))
    ao, rough = arm[..., 0], arm[..., 1]
    if upright:
        c, n, ao, rough = turned(c, n, ao, rough)
    save(out, neutral(c, contrast, even, hue), tuned(n, strength), rough, ao)


def ambient(name, out, contrast=1.0, even=0.6, strength=1.0, hue=1.0, crop=None, upright=False):
    if ONLY and out not in ONLY:
        return
    p = lambda k: os.path.join(SRC, name, f"{name}_1K-JPG_{k}.jpg")
    c, n, rough = picture(p("Color")), picture(p("NormalGL")), picture(p("Roughness"))[..., 0]
    ao = picture(p("AmbientOcclusion"))[..., 0] if os.path.exists(p("AmbientOcclusion")) else None
    if upright:
        c, n, rough, ao = turned(c, n, rough, np.ones_like(rough) if ao is None else ao)
    save(out, neutral(c, contrast, even, hue), tuned(n, strength), rough, ao)


def leaf(name, size=256):
    """A leaf's picture for `card`: neutral colour, its outline in the alpha. The foot is at the bottom."""
    y, x = np.mgrid[0:size, 0:size].astype(np.float32)
    v, u = 1 - (y + 0.5) / size, (x + 0.5) / size - 0.5
    wide = 0.40 * np.sin(np.pi * np.clip((v - 0.06) / 0.92, 0, 1) ** 0.72)
    inside = np.clip((wide - np.abs(u)) * size * 0.5, 0, 1) * (v > 0.06)
    stalk = np.clip((0.012 - np.abs(u)) * size * 0.6, 0, 1) * (v < 0.4)
    vein = np.exp(-(((v - 0.75 * np.abs(u)) * 9 % 1 - 0.5) / 0.09) ** 2) * 0.16 + np.exp(-(u / 0.008) ** 2) * 0.28
    c = np.clip(0.5 * (0.86 + 0.5 * v * 0.4 + vein + 0.10 * (np.abs(u) / np.maximum(wide, 1e-3))), 0, 1)
    a = np.clip(inside + stalk, 0, 1)
    rgba = np.dstack([srgb(c)] * 3 + [a])
    Image.fromarray(np.uint8(np.clip(rgba, 0, 1) * 255 + 0.5), "RGBA").save(os.path.join(OUT, f"card_{name}.png"), optimize=True)


# --- woods
haven("oak_veneer_01", "wood_oak", upright=True, contrast=0.7, strength=1.2)
haven("walnut_veneer", "wood_walnut", upright=True, contrast=1.9, strength=1.2)
haven("teak_veneer", "wood_figured", contrast=1.0, strength=1.2)
haven("white_maple_veneer", "wood_fine", contrast=1.3, strength=1.5)
haven("wood_floor", "floor_planks", upright=True, contrast=0.9, even=0.2)
# --- cloth
ambient("Fabric030", "cloth_weave", contrast=1.45, even=0.9, hue=0.4)
ambient("Fabric066", "cloth_linen", contrast=0.8, even=0.9, hue=0.4)
# --- stone, ground, metal
ambient("Granite002A", "granite", contrast=0.62, even=1.0)
ambient("Concrete034", "concrete", contrast=0.9, even=0.7)
ambient("Plaster001", "render", contrast=0.8, even=0.9, strength=0.8)
ambient("Asphalt031", "asphalt", contrast=0.8, even=0.95)
ambient("Grass005", "grass", contrast=0.9, even=0.85)
ambient("Metal009", "metal_brushed", contrast=0.35, even=0.9, hue=0.0, strength=0.6)

# --- masonry and floors
ambient("Bricks059", "brick", contrast=0.9, even=0.6)
ambient("Bricks066", "block", contrast=0.9, even=0.6)
ambient("Bricks075A", "rubble", contrast=0.9, even=0.5)
ambient("Bricks076A", "ashlar", contrast=0.9, even=0.5)
ambient("Marble012", "marble", contrast=0.8, even=0.3)
ambient("Marble016", "marble_dark", contrast=0.8, even=0.3)
ambient("Travertine009", "travertine", contrast=1.0, even=0.4)
ambient("Terrazzo005", "terrazzo", contrast=1.0, even=0.6)
ambient("Gravel022", "gravel", contrast=0.9, even=0.7)
ambient("Carpet016", "carpet", contrast=0.8, even=0.9, hue=0.3)
ambient("DiamondPlate008C", "tread_plate", contrast=0.6, even=0.9, hue=0.0)

# --- from nothing
S = 512  # a rolled emulsion: the skin a paint roller leaves
h = band(S, 3, 9) * 0.7 + band(S, 10, 30) * 0.5
c = 0.5 * (1 + 0.010 * band(S, 40, 160) + 0.006 * h)
save("paint_rolled", np.dstack([c] * 3), from_height(h, 0.055), 1 + 0.05 * h, size=S)

S = 1024  # polished porcelain, four plates of 60 cm to a picture, a 2 mm joint
y, x = np.mgrid[0:S, 0:S]
plate = S // 2
edge = np.minimum(np.minimum(x % plate, plate - 1 - x % plate), np.minimum(y % plate, plate - 1 - y % plate)).astype(np.float32)
joint = np.clip((edge - 0.6) / 1.2, 0, 1)
tone = rng.uniform(-0.035, 0.035, (2, 2))[y // plate, x // plate]
cloud = band(S, 24, 90) * 0.022 + band(S, 5, 14) * 0.012
c = 0.5 * (1 + tone + cloud) * (0.62 + 0.38 * joint)
save("floor_porcelain", np.dstack([c, c * (1 - 0.01 * (1 - joint)), c * (1 - 0.03 * (1 - joint))]), from_height(np.clip((edge - 0.4) / 2.4, 0, 1), 0.8), np.where(joint > 0.5, 0.30, 0.85), 0.6 + 0.4 * np.clip(edge / 3, 0, 1))

conc = neutral(picture(os.path.join(SRC, "Concrete034", "Concrete034_1K-JPG_Color.jpg")), 1.0, 0.85)  # paving slabs, 40 cm, 5 mm joints
cells = 4
plate = S // cells
edge = np.minimum(np.minimum(x % plate, plate - 1 - x % plate), np.minimum(y % plate, plate - 1 - y % plate)).astype(np.float32)
joint = np.clip((edge - 1.2) / 1.6, 0, 1)
tone = rng.uniform(-0.11, 0.11, (cells, cells))[y // plate, x // plate]
grit = band(S, 1.2, 3)
c = conc * ((1 + tone + 0.045 * grit) * (0.42 + 0.58 * joint))[..., None]
c = c / c.mean((0, 1)) * 0.5
save("paving", np.clip(c, 0, 1), from_height(np.clip((edge - 0.6) / 4, 0, 1) * 1.2 + grit * 0.035, 0.9), np.where(joint > 0.5, 0.8, 0.95) * (1 + 0.04 * grit), 0.45 + 0.55 * np.clip(edge / 4, 0, 1))

cells = 4  # glazed tiles, 15 cm, a 3 mm joint, each a hair out of true
plate = S // cells
edge = np.minimum(np.minimum(x % plate, plate - 1 - x % plate), np.minimum(y % plate, plate - 1 - y % plate)).astype(np.float32)
joint = np.clip((edge - 2.2) / 1.6, 0, 1)
tone, tipx, tipy = (rng.uniform(-0.03, 0.03, (cells, cells))[y // plate, x // plate] for _ in range(3))
c = 0.5 * (1 + tone) * (0.72 + 0.28 * joint)
n = from_height(np.clip((edge - 2.0) / 7, 0, 1) ** 0.6 * 1.5, 0.8) * 2 - 1
n[..., 0] += tipx * joint * 0.5
n[..., 1] += tipy * joint * 0.5
save("tile_small", np.dstack([c] * 3), n / np.linalg.norm(n, axis=2, keepdims=True) * 0.5 + 0.5, np.where(joint > 0.5, 0.35, 1.0), 0.6 + 0.4 * np.clip(edge / 5, 0, 1))

ambient("RoofingTiles014A", "tile_barrel", contrast=1.0, even=0.6)
ambient("RoofingTiles012A", "tile_roman", contrast=1.0, even=0.7)
ambient("RoofingTiles003", "slate", contrast=0.6, even=0.7, hue=0.5)
ambient("RoofingTiles001", "scales", contrast=0.6, even=0.8, hue=0.4)
ambient("ThatchedRoof001A", "thatch", contrast=1.1, even=0.7)
ambient("PavingStones070", "cobble", contrast=0.8, even=0.6, hue=0.8)
ambient("PavingStones147", "mosaic", contrast=1.0, even=0.8, hue=0.6)
ambient("PavingStones092", "paver", contrast=0.8, even=0.6, hue=0.3)  # with all its hue the joints turned green
ambient("Bark012", "bark", contrast=0.9, even=0.7, upright=True)
ambient("OfficeCeiling001", "ceiling_tile", contrast=1.0, even=0.9)
ambient("Moss002", "moss", contrast=0.8, even=0.8, hue=0.8)
ambient("Ground048", "soil", contrast=0.8, even=0.8)
ambient("Rock030", "rock", contrast=0.8, even=0.7, hue=0.7)
ambient("TactilePaving002", "tactile", contrast=0.6, even=0.9, hue=0.3)

S = 512  # corrugated sheet: eight waves across u, that run down the slope along v
h = np.repeat(np.sin(2 * np.pi * 8 * (np.arange(S) + 0.5) / S)[None, :], S, 0)
g = -np.gradient(h, axis=1) * S / (8 * 76) * 9 * 0.115
n = np.dstack([g, np.zeros((S, S)), np.ones((S, S))])
save("corrugated", np.dstack([0.5 + 0.0 * h] * 3), n / np.linalg.norm(n, axis=2, keepdims=True) * 0.5 + 0.5, np.ones((S, S)), 0.78 + 0.22 * h, size=S)

S = 512  # water: small waves that close on themselves
y, x = np.mgrid[0:S, 0:S] / S * 2 * np.pi
h = sum(a * np.sin(kx * x + ky * y + f) for kx, ky, a, f in ((3, 1, 0.5, 0.2), (-2, 4, 0.4, 1.1), (5, -3, 0.25, 2.3), (1, 6, 0.3, 0.7), (-7, -4, 0.16, 3.1), (9, 5, 0.1, 4.0), (-6, 10, 0.08, 5.2), (13, -8, 0.05, 1.9)))
save("ripple", np.full((S, S, 3), 0.5), from_height(h, 1.6), np.ones((S, S)), size=S)


def sprays(name, size, draws, wide, long, shade, lean, stems=True, narrow=False):
    """Leaves on their twigs, or a tuft of grass, for `card`: neutral colour, outline in the alpha, foot at the bottom."""
    if ONLY and f"card_{name}" not in ONLY:
        return
    from PIL import ImageDraw
    k, chance = 3, np.random.default_rng(11)
    im = Image.new("RGBA", (size * k, size * k), (128, 128, 128, 0))
    d = ImageDraw.Draw(im)
    at = lambda u, v: (u * size * k, (1 - v) * size * k)
    tone = lambda f: tuple([int(255 * float(srgb(np.float32(min(1, 0.5 * f)))))] * 3) + (255,)
    for i in range(draws):
        t = i / draws
        if narrow:  # blades from one foot
            u0, a, l = 0.5 + 0.14 * (chance.random() - 0.5), (chance.random() - 0.5) * lean, long * (0.55 + 0.45 * chance.random())
            p = [(u0 + a * s * s * l, 0.0 + l * s) for s in np.linspace(0, 1, 9)]
            left, right = [], []
            for j, (u, v) in enumerate(p):
                w = wide * (1 - (j / 8) ** 1.6) / 2
                left.append(at(u - w, v))
                right.append(at(u + w, v))
            d.polygon(left + right[::-1], fill=tone(shade[0] + (shade[1] - shade[0]) * chance.random()))
            continue
        twig, s = i % 5, 0.12 + 0.86 * t
        a = (twig - 2) * 0.33
        root = (0.5 + np.sin(a) * s * 0.52, s * np.cos(a * 0.8) * 0.94 + 0.02)
        if stems and i < 5:
            d.line([at(0.5, 0), at(0.5 + np.sin(a) * 0.5, np.cos(a * 0.8) * 0.9)], fill=tone(0.7), width=max(2, int(size * k * 0.008)))
        way = a + (chance.random() - 0.5) * lean
        l, w = long * (0.75 + 0.5 * chance.random()), wide * (0.8 + 0.4 * chance.random())
        axis, side = np.array([np.sin(way), np.cos(way)]), np.array([np.cos(way), -np.sin(way)])
        c = np.array(root)
        outline = [c + axis * l * q + side * w * np.sin(np.pi * q ** 0.8) * sg / 2 for sg in (1, -1) for q in (np.linspace(0, 1, 9) if sg > 0 else np.linspace(1, 0, 9))]
        f = shade[0] + (shade[1] - shade[0]) * (0.35 * chance.random() + 0.65 * t)
        d.polygon([at(*q) for q in outline], fill=tone(f))
        d.line([at(*c), at(*(c + axis * l * 0.9))], fill=tone(f * 1.25), width=max(1, int(size * k * 0.003)))
    im = im.resize((size, size), Image.LANCZOS)
    a = np.asarray(im, np.float32)
    im = Image.fromarray(np.uint8(np.dstack([np.where(a[..., 3:] > 0, a[..., :3], 128), a[..., 3:]])), "RGBA")
    im.save(os.path.join(OUT, f"card_{name}.png"), optimize=True)
    print("card", name)


def clump(name, size, draws, long, wide, shade):
    """A dense cushion of small leaves that points every way: hedges, shrubs and crowns."""
    if ONLY and f"card_{name}" not in ONLY:
        return
    from PIL import ImageDraw
    k, chance = 3, np.random.default_rng(23)
    im = Image.new("RGBA", (size * k, size * k), (128, 128, 128, 0))
    d = ImageDraw.Draw(im)
    tone = lambda f: tuple([int(255 * float(srgb(np.float32(min(1, 0.5 * f)))))] * 3) + (255,)
    for i in range(draws):
        t = i / draws  # from the dark inside to the light outside
        r, a = 0.47 * chance.random() ** 0.72, chance.random() * 6.2832
        c = np.array([0.5 + r * np.cos(a), 0.5 + r * np.sin(a) * 0.96])
        way = a + (chance.random() - 0.5) * 2.4
        l, w = long * (0.7 + 0.6 * chance.random()), wide * (0.8 + 0.4 * chance.random())
        axis, side = np.array([np.cos(way), np.sin(way)]), np.array([-np.sin(way), np.cos(way)])
        q = np.linspace(0, 1, 9)
        half = lambda g, grow=1.0, off=0.0: [c + np.array([off, -off]) + axis * l * grow * (e - 0.3) + side * w * grow * np.sin(np.pi * e ** 0.8) * g / 2 for e in q]
        f = shade[0] + (shade[1] - shade[0]) * (0.5 * chance.random() + 0.5 * t)
        at = lambda p: (float(np.clip(p[0], 0.004, 0.996)) * size * k, (1 - float(np.clip(p[1], 0.004, 0.996))) * size * k)
        d.polygon([at(p) for p in half(1, 1.1, 0.004) + half(-1, 1.1, 0.004)[::-1]], fill=tone(f * 0.42))  # its shadow on those below
        lit = 0.8 + 0.4 * (side @ np.array([-0.5, 0.86]))
        d.polygon([at(p) for p in half(1) + [c + axis * l * (e - 0.3) for e in q[::-1]]], fill=tone(f * lit))
        d.polygon([at(p) for p in half(-1) + [c + axis * l * (e - 0.3) for e in q[::-1]]], fill=tone(f * (1.6 - lit)))
    a = np.asarray(im.resize((size, size), Image.LANCZOS), np.float32)
    Image.fromarray(np.uint8(np.dstack([np.where(a[..., 3:] > 0, a[..., :3], 128), a[..., 3:]])), "RGBA").save(os.path.join(OUT, f"card_{name}.png"), optimize=True)
    print("card", name)


def foliage(name, size, draws, long, wide):
    """A wall of the same leaves that closes on itself: what stands behind the cards, and all there is from afar."""
    if ONLY and name not in ONLY:
        return
    from PIL import ImageDraw
    chance = np.random.default_rng(31)
    im, tall = Image.new("L", (size, size), 26), Image.new("L", (size, size), 0)
    d, e = ImageDraw.Draw(im), ImageDraw.Draw(tall)
    for i in range(draws):
        t, c, way = i / draws, chance.random(2), chance.random() * 6.2832
        l, w = long * (0.7 + 0.6 * chance.random()), wide * (0.8 + 0.4 * chance.random())
        axis, side, q = np.array([np.cos(way), np.sin(way)]), np.array([-np.sin(way), np.cos(way)]), np.linspace(0, 1, 9)
        half = lambda g, grow=1.0, off=0.0: [c + off + axis * l * grow * (k - 0.3) + side * w * grow * np.sin(np.pi * k ** 0.8) * g / 2 for k in q]
        f, lit = 0.42 + 1.0 * (0.4 * chance.random() + 0.6 * t), 0.8 + 0.4 * (side @ np.array([-0.5, -0.86]))
        tone = lambda v: int(255 * float(srgb(np.float32(min(1, 0.5 * v)))))
        for ox in (-1, 0, 1):
            for oy in (-1, 0, 1):
                at = lambda p: (float(p[0] + ox) * size, float(p[1] + oy) * size)
                if not (-0.15 < c[0] + ox < 1.15 and -0.15 < c[1] + oy < 1.15):
                    continue
                spine = [c + axis * l * (k - 0.3) for k in q[::-1]]
                d.polygon([at(p) for p in half(1, 1.12, 0.004) + half(-1, 1.12, 0.004)[::-1]], fill=tone(f * 0.35))
                d.polygon([at(p) for p in half(1) + spine], fill=tone(f * lit))
                d.polygon([at(p) for p in half(-1) + spine], fill=tone(f * (1.6 - lit)))
                e.polygon([at(p) for p in half(1) + half(-1)[::-1]], fill=int(40 + 215 * t))
    c, h = lin(np.asarray(im, np.float32) / 255), np.asarray(tall, np.float32) / 255
    save(name, np.dstack([c * 0.5 / c.mean()] * 3).clip(0, 1), from_height(blurred(h, 1.2), 1.6), np.ones_like(h), 0.35 + 0.65 * h)


foliage("foliage", 1024, 1500, 0.075, 0.044)
clump("clump", 512, 430, 0.085, 0.05, (0.45, 1.75))
sprays("spray", 512, 90, 0.085, 0.15, (0.55, 1.35), 1.9)
sprays("vine", 512, 46, 0.17, 0.2, (0.6, 1.3), 2.2)
sprays("tuft", 256, 46, 0.035, 0.98, (0.55, 1.35), 0.9, narrow=True)

S = 256  # the edges of a book's pages
line = np.repeat(rng.normal(0, 1, (S, 1)), S, 1) * 0.10 + band(S, 2, 6, 6) * 0.02
c = np.clip(0.5 * (1 + line), 0, 1)
save("paper_edge", np.dstack([c] * 3), from_height(line, 1.2), np.ones((S, S)), size=S)


def sky(name, out, most, gain):
    """A sky for light and for what glass shows: 1024 x 512, value = (picture / 255) squared x `most`. The sun is taken out: it is a light."""
    raw = open(os.path.join(SRC, name + ".hdr"), "rb").read()
    at = raw.index(b"\n\n") + 2
    end = raw.index(b"\n", at)
    _, high, _, wide = raw[at:end].split()
    high, wide, p, rows = int(high), int(wide), end + 1, []
    data = np.frombuffer(raw, np.uint8)
    for _ in range(high):
        p += 4
        row = np.empty((4, wide), np.uint8)
        for k in range(4):
            i = 0
            while i < wide:
                n = int(data[p])
                if n > 128:
                    row[k, i:i + n - 128] = data[p + 1]
                    i, p = i + n - 128, p + 2
                else:
                    row[k, i:i + n] = data[p + 1:p + 1 + n]
                    i, p = i + n, p + 1 + n
        rows.append(row)
    a = np.stack(rows).astype(np.float32)
    rgb = np.moveaxis(a[:, :3], 1, 2) * np.exp2(a[:, 3] - 136)[..., None] * gain
    print(name, rgb.shape, "median", np.median(rgb), "max", rgb.max())
    lum = rgb.max(2, keepdims=True)
    rgb = rgb * np.minimum(1, most * 0.9 / np.maximum(lum, 1e-6))
    Image.fromarray(np.uint8(np.sqrt(np.clip(rgb / most, 0, 1)) * 255 + 0.5)).save(os.path.join(ROOT, "studio", "skies", out + ".jpg"), quality=93, subsampling=0)


if ONLY:
    sys.exit()
leaf("leaf")
os.makedirs(os.path.join(ROOT, "studio", "skies"), exist_ok=True)
sky("kloofendal_48d_partly_cloudy_puresky", "day", 6.0, 2.6)
# the night: deep blue above, a town's glow along the horizon, a dark ground
v = (np.arange(512) + 0.5) / 512
up = np.cos(v * np.pi)
high = np.clip(up, 0, 1)[:, None]
glow = np.exp(-np.abs(up) * 7)[:, None]
night = (np.array([[0.035, 0.055, 0.105]]) * (0.55 + 0.45 * high) + np.array([[0.13, 0.085, 0.045]]) * glow) * np.where(up > 0, 1, 0.35)[:, None]
wave = 1 + 0.35 * np.sin((np.arange(1024) / 1024 * 2 * np.pi + 1.0))[None, :, None] * glow[:, None]
Image.fromarray(np.uint8(np.sqrt(np.clip(night[:, None] * wave / 0.3, 0, 1)) * 255 + rng.uniform(0, 1, (512, 1024, 3)))).save(os.path.join(ROOT, "studio", "skies", "night.jpg"), quality=95, subsampling=0)
