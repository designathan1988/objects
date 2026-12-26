"""Draws an open score into objects/textures for `card`: card_score.png and card_score_lit.png (the same under a small lamp: bright below it, dim at the corners), two pages with staves, bars and notes that are no known music. The ink is cut out by the alpha, so that the
paper may glow under a lamp and the dark desk behind it shows as ink. From nothing but numbers. Usage: python3 tools/make_score_textures.py"""
import os
import numpy as np
from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "objects", "textures")
W, H, FINE = 1024, 640, 3

if __name__ == "__main__":
    chance = np.random.default_rng(5)
    ink = Image.new("L", (W * FINE, H * FINE), 255)
    d = ImageDraw.Draw(ink)
    s = lambda *v: tuple(q * FINE for q in v)
    d.rectangle(s(W / 2 - 1.5, 0, W / 2 + 1.5, H), fill=0)  # the fold
    for page in (0, 1):
        x0, x1 = page * W / 2 + 34, (page + 1) * W / 2 - 34
        for row in range(9):
            y, gap = 46 + row * 65, 6.4
            for k in range(5):
                d.line(s(x0, y + k * gap, x1, y + k * gap), fill=0, width=int(1.5 * FINE))
            for x in [x0, *np.linspace(x0, x1, 5)[1:]]:
                d.line(s(x, y, x, y + 4 * gap), fill=0, width=int(2 * FINE))
            x, place = x0 + 26, 4.0
            while x < x1 - 16:
                place = float(np.clip(place + chance.integers(-3, 4), -2, 9))
                many = int(chance.choice([1, 2, 4], p=[0.4, 0.3, 0.3]))
                heads = []
                for q in range(many):
                    if x > x1 - 14:
                        break
                    at = float(np.clip(place + chance.integers(-2, 3), -2, 9))
                    yy = y + at * gap / 2
                    d.ellipse(s(x - 4.6, yy - 3.4, x + 4.6, yy + 3.4), fill=0)
                    heads.append((x, yy))
                    x += 15
                up = -1 if sum(h[1] for h in heads) / len(heads) > y + 2 * gap else 1
                end = (min if up < 0 else max)(h[1] for h in heads) + up * 23
                for hx, hy in heads:
                    d.line(s(hx - up * 4, hy, hx - up * 4, end), fill=0, width=int(1.7 * FINE))
                if len(heads) > 1:
                    d.line(s(heads[0][0] - up * 4, end, heads[-1][0] - up * 4, end), fill=0, width=int(4.4 * FINE))
                x += float(chance.uniform(6, 16))
    a = np.array(ink.resize((W, H), Image.LANCZOS))
    Image.fromarray(np.dstack([np.full((H, W), 188, np.uint8)] * 3 + [a])).save(os.path.join(OUT, "card_score.png"), optimize=True)
    v, u = (np.mgrid[0:H, 0:W] + 0.5) / [[[H]], [[W]]]
    pool = 0.2 + 0.8 * np.exp(-((u - 0.52) / 0.36) ** 2 - ((v - 0.24) / 0.5) ** 2)  # how much of the lamp's light falls there
    tone = np.dstack([188 * pool ** (g / 2.2) for g in (0.9, 1.0, 1.25)])
    Image.fromarray(np.dstack([np.uint8(tone), a])).save(os.path.join(OUT, "card_score_lit.png"), optimize=True)
