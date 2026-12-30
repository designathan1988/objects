"""Wild growth from photographed leaves and blades (Poly Haven, CC0): cuts single leaves out of the scans and sets them together to dense tufts, brambles and weeds, each a picture for `card` in its true colours.
Usage: python3 tools/growth.py [names]      writes objects/textures/card_wild_*.png and tools/growth.json (what came from where, for the licences)
A picture of SIDE x SIDE shows `wide` metres. What stands behind is darker, what is near the ground too: that is the shade a flat card cannot throw. Use them with the material `growth`."""
import glob, json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT, KEPT, SIDE = os.path.join(ROOT, "objects", "textures"), os.path.join(ROOT, "sheets", "work", "scans"), 512
# where the pieces lie in the scans, in shares of the picture: x0, y0, x1, y1, how long the piece is in life (metres), and the turn that makes it stand on its foot
G2, BE, NE, DO, DA, S3, SO, FE = "grass_medium_02", "grass_bermuda_01", "nettle_plant", "weed_plant_02", "dandelion_01", "shrub_03", "shrub_sorrel_01", "fern_02"
PIECES = {
    "blade": [(G2, .01, .02, .13, .97, .62, 0), (G2, .13, .15, .30, .98, .55, 0), (G2, .31, .22, .38, .74, .34, 0), (G2, .62, .15, .80, .90, .50, 0), (G2, .86, .02, .99, 1.0, .64, 0), (G2, .80, .72, .87, 1.0, .20, 0)],
    "dry": [(G2, .53, .43, .62, .82, .34, 0), (G2, .13, .15, .30, .98, .55, 0), (G2, .62, .15, .80, .90, .50, 0), (G2, .01, .02, .13, .97, .62, 0)],
    "sprig": [(BE, .05, .67, .20, .99, .22, 0), (BE, .22, .62, .37, .99, .25, 0), (BE, .41, .67, .62, .99, .22, 0), (BE, .68, .64, .87, .99, .24, 0), (BE, .53, .35, .73, .55, .13, 0), (BE, .77, .31, .95, .56, .16, 0), (BE, .35, .02, .47, .32, .18, 0)],
    "nettle": [(NE, .01, .05, .20, .26, .075, -60), (NE, .34, .14, .55, .34, .08, 20), (NE, .02, .29, .24, .47, .08, -80), (NE, .50, .37, .68, .57, .08, 25), (NE, .02, .55, .21, .72, .07, -75), (NE, .37, .61, .60, .86, .10, 0), (NE, .59, .60, .77, .75, .07, 70), (NE, .78, .57, .99, .74, .08, 65), (NE, .79, .76, .98, .93, .07, 60), (NE, .28, .41, .43, .59, .06, 30)],
    "dock": [(DO, .24, .0, .70, .29, .20, 80), (DO, .75, .16, 1.0, .52, .17, 0), (DO, .14, .48, .68, .77, .24, 75), (DO, .33, .76, .93, 1.0, .24, 82), (DO, .03, .10, .26, .58, .2, 170), (DO, .26, .30, .66, .43, .16, 80)],
    "rosette": [(DA, .03, .21, .20, .93, .20, 0), (DA, .20, .2, .40, .79, .18, 180), (DA, .30, .77, .93, 1.0, .20, 92), (DA, .50, .66, .99, .84, .16, 265)],
    "spike": [(S3, .74, .25, .92, .88, .45, -8)],
    "clover": [(SO, .0, .01, .40, .36, .05, 180), (SO, .44, .01, .87, .39, .05, 0), (SO, .01, .42, .42, .80, .05, 0)],
    "fern": [(FE, .06, .10, .23, .95, .55, 0), (FE, .30, .02, .46, .76, .5, 0), (FE, .70, .10, .87, .96, .55, 0), (FE, .52, .50, .68, .96, .32, 0)],
    "yellow": [(DA, .57, .02, .79, .25, .04, 0), (DA, .80, .02, 1.0, .25, .04, 0)],
}
kept = {}


def piece(kind, k):
    """One leaf alone: colour and cover, its foot below."""
    if (kind, k) in kept:
        return kept[kind, k]
    name, x0, y0, x1, y1, long, turn = PIECES[kind][k]
    folder = os.path.join(KEPT, "plant_" + name)
    c = np.asarray(Image.open(glob.glob(folder + "/colour.*")[0]).convert("RGB"), np.float32)
    a = np.asarray(Image.open(glob.glob(folder + "/alpha.*")[0]).convert("L").resize(c.shape[1::-1]), np.float32)
    h, w = a.shape
    cut = np.s_[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]
    c, a = c[cut], a[cut]
    mark, n = nd.label(a > 100)
    if n > 1:  # what else lies in the frame, and the threads between the leaves of the scan
        size = nd.sum(a > 100, mark, range(1, n + 1))
        a = np.where(nd.binary_dilation(mark == 1 + int(np.argmax(size)), iterations=1), a, 0)
    body = nd.binary_opening(a > 100, iterations=2) if kind in ("nettle", "dock", "clover", "rosette") else a > 100
    a = np.where(nd.binary_dilation(body, iterations=3), a, 0)
    dark = c.max(2) < 9  # black gaps of the scan
    a = np.where(dark, 0, a)
    a = np.minimum(a, nd.minimum_filter(a, 3))  # the dark rim of the cut
    im = Image.fromarray(np.uint8(np.dstack([c, a]))).rotate(turn, Image.BICUBIC, expand=True)
    im = im.crop(im.getchannel("A").getbbox())
    kept[kind, k] = im, long
    return kept[kind, k]


def lay(sheet, rng, kind, foot, size, lean, bend, light, wide, tint=(1, 1, 1), across=1.0):
    """Sets a leaf on the sheet. foot: (x, y) in metres from the lower left corner; size: times its length in life; lean, bend: degrees, and how far its tip hangs over."""
    im, long = piece(kind, int(rng.integers(len(PIECES[kind]))))
    P = SIDE * 2 / wide
    high = max(4, int(long * size * P))
    im = im.resize((max(2, int(im.width * high / im.height * across)), high), Image.LANCZOS)
    if rng.random() < 0.5:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    a = np.asarray(im, np.float32)
    if abs(bend) > 0.01:  # the tip hangs over: every row moves aside with the square of its height
        t = 1 - np.arange(high) / high
        move = bend * high * t ** 2.2
        pad = int(abs(bend) * high) + 2
        a = np.pad(a, ((0, 0), (pad, pad), (0, 0)))
        yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
        a = np.dstack([nd.map_coordinates(a[..., k], [yy, xx - move[:, None]], order=1, mode="constant") for k in range(4)])
    im = Image.fromarray(np.uint8(np.clip(a, 0, 255)))
    box = Image.new("RGBA", (2 * max(im.size) + 4,) * 2)
    box.paste(im, (box.width // 2 - im.width // 2, box.height // 2 - im.height))
    box = box.rotate(lean, Image.BICUBIC)
    a = np.asarray(box, np.float32)
    x, y = int(foot[0] * P - box.width / 2), int(sheet.shape[0] - foot[1] * P - box.height / 2)
    X0, Y0, X1, Y1 = max(0, x), max(0, y), min(sheet.shape[1], x + box.width), min(sheet.shape[0], y + box.height)
    if X1 <= X0 or Y1 <= Y0:
        return
    a = a[Y0 - y:Y1 - y, X0 - x:X1 - x]
    cover = a[..., 3:] / 255
    up = (sheet.shape[0] - np.arange(Y0, Y1)) / P  # metres over the ground
    shade = light * (0.42 + 0.58 * np.clip(up / 0.22, 0, 1))[:, None, None]
    colour = a[..., :3] * shade * np.array(tint)
    part = sheet[Y0:Y1, X0:X1]
    part[..., :3] = part[..., :3] * (1 - cover) + colour * cover
    part[..., 3:] = np.maximum(part[..., 3:], a[..., 3:])


def grass(rng, wide, many, tall, dry, green=(1, 1, 1)):
    s = np.zeros((SIDE * 2, SIDE * 2, 4), np.float32)
    for k in range(many):
        d = k / many  # from behind to the front
        x = wide / 2 + (rng.random() - 0.5) * wide * 0.78 * (0.55 + 0.45 * rng.random())
        out = (x / wide - 0.5) * 2
        kind = "dry" if rng.random() < dry else "sprig" if rng.random() < 0.12 else "blade"
        big = tall * (0.45 + 0.6 * rng.random()) * (1 - 0.35 * out * out) / (0.5 if kind != "sprig" else 0.21)
        tone = 0.85 + 0.35 * rng.random()
        tint = tuple(np.array(green) * tone * (np.array([1.05, 1.0, 0.78]) if rng.random() < dry * 0.8 else 1)) if kind != "dry" else (tone * 1.34, tone * 1.22, tone * 1.02)
        lay(s, rng, kind, (x, -0.01), big * 0.9, -out * 24 + 22 * (rng.random() - 0.5), out * 0.30 + 0.5 * (rng.random() - 0.5), 0.6 + 0.62 * d, wide, tint, 0.8 if kind != "sprig" else 1.0)
    return s


def bramble(rng, wide, many, tall):
    s = np.zeros((SIDE * 2, SIDE * 2, 4), np.float32)
    for k in range(26):
        lay(s, rng, "dry" if rng.random() < 0.4 else "blade", (wide * (0.1 + 0.8 * rng.random()), 0), tall * 1.7 * (0.5 + 0.7 * rng.random()), 50 * (rng.random() - 0.5), 0.5 * (rng.random() - 0.5), 0.55, wide, (0.95, 0.9, 0.75))
    top = lambda x: tall * (0.55 + 0.45 * np.sin(np.pi * np.clip(x / wide, 0, 1)) ** 0.7) * (0.8 + 0.2 * np.sin(x * 23 / wide + 1) * np.sin(x * 11 / wide))
    for k in range(many):
        d = k / many
        x = wide * (0.05 + 0.90 * rng.random())
        y = top(x) * (rng.random() ** 0.75) * (1.08 - 0.25 * d)
        red = rng.random()
        tint = (1.35, 0.95, 0.55) if red < 0.06 else (1.15, 1.08, 0.75) if red < 0.25 else (0.92, 1.0, 0.85)
        lay(s, rng, "nettle", (x, y - 0.02), 0.42 + 0.42 * rng.random(), 360 * rng.random() if rng.random() < 0.3 else 110 * (rng.random() - 0.5), 0.15 * (rng.random() - 0.5), (0.6 + 0.95 * d) * (0.75 + 0.35 * y / tall), wide, tint, 0.75 + 0.35 * rng.random())
    return s


def weeds(rng, wide, tall):
    s = grass(rng, wide, 170, tall * 0.8, 0.3)
    for k in range(9):
        x = wide * (0.2 + 0.6 * rng.random())
        lay(s, rng, "dock", (x, 0), tall * 2.6 * (0.6 + 0.5 * rng.random()), -(x / wide - 0.5) * 80 + 30 * (rng.random() - 0.5), 0.2 * (rng.random() - 0.5), 0.9 + 0.05 * k, wide, (1, 1, 0.9))
    for k in range(4):
        lay(s, rng, "spike", (wide * (0.25 + 0.5 * rng.random()), 0), tall * 2.1 * (0.8 + 0.3 * rng.random()), 26 * (rng.random() - 0.5), 0.1, 1.0, wide)
    front = grass(rng, wide, 110, tall * 0.5, 0.25)
    a = front[..., 3:] / 255
    s[..., :3] = s[..., :3] * (1 - a) + front[..., :3] * a
    s[..., 3:] = np.maximum(s[..., 3:], front[..., 3:])
    return s


def low(rng, wide, tall):
    s = grass(rng, wide, 240, tall * 0.8, 0.22)
    for k in range(110):
        x = wide * (0.06 + 0.88 * rng.random())
        lay(s, rng, "clover" if rng.random() < 0.75 else "rosette", (x, tall * 0.45 * rng.random() - 0.01), (0.7 + 0.5 * rng.random()) * (1 if rng.random() < 0.75 else 0.55), 70 * (rng.random() - 0.5), 0, 0.8 + 0.5 * k / 110, wide, (0.95, 1, 0.85), 0.8)
    for k in range(3):
        lay(s, rng, "yellow", (wide * (0.2 + 0.6 * rng.random()), tall * (0.6 + 0.3 * rng.random())), 0.9, 360 * rng.random(), 0, 1.05, wide)
    return s


def fern(rng, wide, tall):
    s = np.zeros((SIDE * 2, SIDE * 2, 4), np.float32)
    for k in range(17):
        out = (k % 9) / 8 * 2 - 1
        lay(s, rng, "fern", (wide / 2 + out * 0.03, 0), tall / 0.5 * (0.75 + 0.3 * rng.random()) * (1 - 0.18 * abs(out)), -out * 74 + 10 * (rng.random() - 0.5), out * 0.25, 0.55 + 0.03 * k, wide, (1, 1, 0.9), 1.1)
    return s


MAKE = {  # metres the picture is wide, how, seed
    "grass_1": (0.8, lambda r, w: grass(r, w, 300, 0.52, 0.22)), "grass_2": (0.8, lambda r, w: grass(r, w, 280, 0.44, 0.45)), "grass_dry": (0.8, lambda r, w: grass(r, w, 290, 0.50, 0.80)),
    "bramble_1": (0.9, lambda r, w: bramble(r, w, 520, 0.58)), "bramble_2": (0.9, lambda r, w: bramble(r, w, 420, 0.42)), "weeds": (0.9, lambda r, w: weeds(r, w, 0.36)), "low": (0.7, lambda r, w: low(r, w, 0.17)), "fern": (1.0, lambda r, w: fern(r, w, 0.55)),
}


def main(args):
    for name in args or MAKE:
        wide, how = MAKE[name]
        s = how(np.random.default_rng(sum(map(ord, name)) * 101), wide)
        a = s[..., 3] > 90
        near = nd.distance_transform_edt(~a, return_distances=False, return_indices=True)  # the colour goes on beyond the edge, so that no dark rim shows
        colour = s[..., :3][near[0], near[1]]
        out = np.dstack([colour, np.clip((s[..., 3] - 60) * 1.6, 0, 255)])
        Image.fromarray(np.uint8(np.clip(out, 0, 255))).resize((SIDE, SIDE), Image.LANCZOS).quantize(255, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.FLOYDSTEINBERG).convert("RGBA").save(os.path.join(OUT, f"card_wild_{name}.png"), optimize=True)
        print(name, f"{(np.asarray(Image.open(os.path.join(OUT, f'card_wild_{name}.png')))[..., 3] > 127).mean():.0%} covered", flush=True)
    used = sorted({p[0] for ps in PIECES.values() for p in ps})
    json.dump([dict(asset=n, holder=json.load(open(os.path.join(KEPT, "plant_" + n, "info.json")))["holder"]) for n in used], open(os.path.join(ROOT, "tools", "growth.json"), "w"), indent=0)


if __name__ == "__main__":
    main(sys.argv[1:])
