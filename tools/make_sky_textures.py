"""Draws the sky of a planetarium into objects/textures, for `card`: card_stars_1.png and card_stars_2.png (round stars of four sizes, cut by their alpha) and card_milky_1.png to
card_milky_3.png with card_milky_first.png and card_milky_last.png for its two ends (three pieces of one band of the Milky Way that follow one another from left to right and join again; it is cut along its own ragged edge, where it has
already the colour of the sky, `sky_` #101a3f under the material `milky_` #6a7088). From nothing but numbers. Usage: python3 tools/make_sky_textures.py"""
import os
import numpy as np
from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "objects", "textures")
LAST = 0  # which of the three the far end of the band is, in tools/families/public_stars.py
lin = lambda s: np.where(s <= 0.04045, s / 12.92, ((s + 0.055) / 1.055) ** 2.4)
srgb = lambda l: np.where(l <= 0.0031308, l * 12.92, 1.055 * np.clip(l, 0, None) ** (1 / 2.4) - 0.055)
colour = lambda h: lin(np.array([int(h[k:k + 2], 16) / 255 for k in (1, 3, 5)]))


def stars(name, seed, many=150, size=1024, fine=4):
    chance = np.random.default_rng(seed)
    im = Image.new("RGBA", (size * fine, size * fine), (188, 188, 188, 0))
    d = ImageDraw.Draw(im)
    for r, share in ((2.6, 0.6), (3.6, 0.25), (5.0, 0.11), (7.0, 0.04)):
        for _ in range(int(many * share)):
            x, y = chance.uniform(0.02, 0.98, 2) * size * fine
            d.ellipse((x - r * fine, y - r * fine, x + r * fine, y + r * fine), fill=(188, 188, 188, 255))
    im = im.resize((size, size), Image.LANCZOS)
    a = np.array(im)
    a[..., :3] = 188
    Image.fromarray(a).save(os.path.join(OUT, f"card_{name}.png"), optimize=True)


def milky(high=512, seed=7):
    chance = np.random.default_rng(seed)
    wide = high * 3
    fy, fx = np.meshgrid(np.fft.fftfreq(high * 2) * high * 2, np.fft.fftfreq(wide) * wide / 3, indexing="ij")

    def noise(waves, spread=0.5, stretch=1.0):
        f = np.hypot(fx * stretch, fy / 2)
        n = np.real(np.fft.ifft2(np.fft.fft2(chance.normal(size=(high * 2, wide))) * np.exp(-(np.log(np.maximum(f, 1e-3) / waves) / spread) ** 2)))
        return (n / n.std())[:high]
    y = np.linspace(-1, 1, high)[:, None]
    middle = y + 0.09 * noise(1.2, 0.4)
    band = np.exp(-(middle / 0.42) ** 2)
    clouds = np.clip(0.72 + 0.26 * noise(3) + 0.2 * noise(7) + 0.12 * noise(16), 0, 1.7)
    lane = 1 - 0.72 * np.exp(-((middle + 0.05 + 0.07 * noise(4, 0.5, 0.6)) / 0.075) ** 2) * np.clip(0.75 + 0.35 * noise(2.2), 0, 1)  # the dark dust along its middle
    light = band * clouds * lane * np.clip((1 - np.abs(y)) / 0.22, 0, 1)
    grain = np.zeros((high, wide))
    for _ in range(5200):
        gx, gy = chance.integers(0, wide), int(np.clip(chance.normal(0.5, 0.17), 0.02, 0.98) * high)
        grain[gy, gx] = max(grain[gy, gx], chance.uniform(0.15, 1) ** 2)
    sky, body, core = colour("#101a3f"), colour("#6a7088"), np.array([0.125, 0.135, 0.205])
    def piece(k, name, fade=0):
        """One third of the band; `fade` lets it thin out towards its left (-1) or its right end (1)."""
        x = np.linspace(0, 1, high)[None, :]
        keep = np.ones((1, high)) if not fade else np.clip((x if fade < 0 else 1 - x) * 1.5, 0, 1) ** 1.3
        own = slice(k * high, (k + 1) * high)
        weak = light[:, own] * keep
        tone = sky + (core - sky) * weak[..., None] + grain[:, own, None] * np.clip(weak * 1.5, 0, 1)[..., None] * 0.3
        edge = weak + 0.035 * fine_[:, own] * np.clip(weak * 9, 0, 1)
        rgb = np.uint8(np.clip(srgb(tone / (2 * body)), 0, 1) * 255 + 0.5)
        Image.fromarray(np.dstack([rgb, np.uint8(np.clip((edge - 0.05) * 14 + 0.5, 0, 1) * 255)])).save(os.path.join(OUT, f"card_{name}.png"), optimize=True)
    fine_ = noise(40, 0.4)
    for k in range(3):
        piece(k, f"milky_{k + 1}")
    piece(0, "milky_first", -1)
    piece(LAST, "milky_last", 1)


if __name__ == "__main__":
    stars("stars_1", 3)
    stars("stars_2", 4)
    milky()
