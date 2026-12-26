"""Draws broken water for `card` into objects/textures: card_jet.png (a jet that rises, widens and breaks up) and card_fall.png (a curtain that
falls from a rim: strands above, drops below); card_chute.png (fast water on a slope: threads that run down it, joined to itself on all four sides, so that
cards may follow one another down a curve) and card_chute_start.png (the same threads, each beginning at a height of its own; card_chute goes on below it) and
card_chute_end.png (each ending at a depth of its own). From nothing but numbers. Neutral grey whose mean is 0.5 in linear light, the outline in the alpha.
Usage: python3 tools/make_water_cards.py"""
import os
import numpy as np
from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "objects", "textures")
FINE = 4  # drawn so many times larger, then made smaller
lin = lambda s: np.where(s <= 0.04045, s / 12.92, ((s + 0.055) / 1.055) ** 2.4)
srgb = lambda l: np.where(l <= 0.0031308, l * 12.92, 1.055 * np.clip(l, 0, None) ** (1 / 2.4) - 0.055)


class Sheet:
    def __init__(self, name, w, h, seed):
        self.name, self.w, self.h, self.chance = name, w, h, np.random.default_rng(seed)
        self.im = Image.new("RGBA", (w * FINE, h * FINE), (188, 188, 188, 0))
        self.d = ImageDraw.Draw(self.im)

    def tone(self):
        return (int(self.chance.uniform(150, 222)),) * 3 + (255,)

    def drop(self, x, y, wide, tall):
        """A drop with its middle at (x, y), shares of the sheet from its bottom left corner; wide and tall in pixels."""
        x, y, wide, tall = x * self.w * FINE, (1 - y) * self.h * FINE, wide * FINE / 2, tall * FINE / 2
        self.d.ellipse((x - wide, y - tall, x + wide, y + tall), fill=self.tone())

    def save(self):
        im = np.asarray(self.im.resize((self.w, self.h), Image.BOX), float) / 255
        a, c = im[..., 3], lin(im[..., 0])
        c = c * 0.5 / (c[a > 0.5].mean())
        Image.fromarray(np.uint8(np.clip(np.dstack([srgb(c)] * 3 + [a]), 0, 1) * 255 + 0.5), "RGBA").save(os.path.join(OUT, f"card_{self.name}.png"), optimize=True)
        print(f"card_{self.name} covers {(a > 0.5).mean():.2f}")


def jet():
    s = Sheet("jet", 256, 1024, 5)
    r = s.chance
    edge = lambda y: 0.05 + 0.27 * min(1, y / 0.82) ** 1.6 if y < 0.82 else 0.32 * max(0, 1 - ((y - 0.82) / 0.17) ** 2) ** 0.5  # half the width of the rising water
    for _ in range(5200):  # the rising water: close below, torn above
        y = r.uniform(0, 0.985)
        x = 0.5 + edge(y) * np.clip(r.normal(0, 0.42), -1, 1)
        s.drop(x, y, r.uniform(2, 4.5 + 3 * y), r.uniform(9, 30) * (1.25 - y))
    for _ in range(620):  # what falls back beside it
        y = r.uniform(0, 0.93) ** 0.8
        s.drop(0.5 + r.choice((-1, 1)) * (edge(y) + r.uniform(0, 0.17) * (1.1 - 0.4 * y)), y, r.uniform(1.6, 4), r.uniform(3, 11))
    for _ in range(260):  # splash at its foot
        s.drop(0.5 + r.normal(0, 0.17), abs(r.normal(0, 0.018)), r.uniform(2, 6), r.uniform(2, 6))
    s.save()


def fall():
    s = Sheet("fall", 512, 512, 9)
    r = s.chance
    for _ in range(120):  # strands that leave the rim and tear
        x, y, wide = r.uniform(0, 1), 1.0, r.uniform(2, 7)
        torn = r.uniform(0.25, 0.8)
        while y > 0:
            long = r.uniform(14, 70) if y > torn else r.uniform(5, 18)
            s.drop(x, y - long / 1024, wide * r.uniform(0.7, 1.1), long)
            y -= long / 512 * (0.8 if y > torn else r.uniform(1.3, 2.6))
            x += r.normal(0, 0.0025)
    for _ in range(700):
        y = r.uniform(0, 1) ** 1.5
        s.drop(r.uniform(0, 1), y, r.uniform(1.8, 4), r.uniform(4, 13))
    s.save()


def chute():
    s, t, e = (Sheet("chute" + n, 512, 512, 31) for n in ("", "_start", "_end"))
    r, TAU, rows = s.chance, 2 * np.pi, s.h * FINE
    v = (np.arange(rows) + 0.5) / rows  # from the top down
    wave = lambda low, high, many: sum(r.uniform(low, high) * np.sin(TAU * (n * v + r.uniform())) for n in many)
    knots = np.array([(k + r.uniform(0.1, 0.9)) / 15 for k in range(15)])
    for k in range(56):  # threads in loose bundles, blue between them; each swells and thins, some part for a while
        x = knots[k % 15] + r.normal(0, 0.017) if k < 38 else r.uniform(0, 1)
        half = r.choice((1.3, 2.1, 3.4), p=(0.5, 0.35, 0.15)) * r.uniform(0.8, 1.3) / 512
        middle, wide, begin = x + wave(0.0002, 0.001, (1, 2)), half * np.clip(0.8 + wave(0.1, 0.36, (1, 2, 3)), 0, 1.5), r.uniform(0.04, 0.9)
        over = r.uniform(0.25, 0.97)
        tone = r.uniform(178, 206) + wave(2, 6, (1, 2, 4))
        for sheet, own in ((s, wide), (t, wide * np.clip((v - begin) / 0.16, 0, 1) ** 0.6), (e, wide * np.clip((over - v) / 0.2, 0, 1) ** 0.6)):
            for row in np.nonzero(own * sheet.w * FINE > 1.2)[0]:
                for side in (-1, 0, 1):
                    m, w = (middle[row] + side) * sheet.w * FINE, own[row] * sheet.w * FINE
                    if m + w > 0 and m - w < sheet.w * FINE:
                        sheet.d.line((m - w, int(row), m + w, int(row)), fill=(int(tone[row]),) * 3 + (255,))
    s.save()
    t.save()
    e.save()


if __name__ == "__main__":
    jet()
    fall()
    chute()
