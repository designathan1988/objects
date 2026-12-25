"""Makes objects/textures/ from CC0 sources and from nothing at all (procedural). Usage: python tools/make_textures.py folder/of/sources
Every picture: colour is neutral, its mean is 0.5 in linear light, so albedo = rgb x map x 2 and a colour changes without a new texture;
normal has Y up; orm holds occlusion, roughness (0.5 = what the material says) and metal. The grain runs along u."""
import os, sys
import numpy as np
from PIL import Image, ImageFile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "objects", "textures")
SRC = sys.argv[1]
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
    p = lambda k: os.path.join(SRC, f"{name}_{k}.jpg")
    c, n, arm = picture(p("diffuse")), picture(p("nor_gl")), picture(p("arm"))
    ao, rough = arm[..., 0], arm[..., 1]
    if upright:
        c, n, ao, rough = turned(c, n, ao, rough)
    save(out, neutral(c, contrast, even, hue), tuned(n, strength), rough, ao)


def ambient(name, out, contrast=1.0, even=0.6, strength=1.0, hue=1.0, crop=None):
    p = lambda k: os.path.join(SRC, name, f"{name}_1K-JPG_{k}.jpg")
    c, n, rough = picture(p("Color")), picture(p("NormalGL")), picture(p("Roughness"))[..., 0]
    ao = picture(p("AmbientOcclusion"))[..., 0] if os.path.exists(p("AmbientOcclusion")) else None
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
