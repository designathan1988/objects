"""Draws the wind's ripples on dry sand into objects/textures/wind_ripples_{colour,normal,orm}.jpg, from nothing but numbers. Usage: python3 tools/make_sand_texture.py
One tile is 1.2 m: ten crests that run along u, 12 cm apart, gentle where the wind climbs them and steep behind, forked and wandering as real ones."""
import os
import numpy as np
from PIL import Image

OUT, S = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "objects", "textures"), 1024
rng = np.random.default_rng(11)
y, x = np.mgrid[0:S, 0:S] / S * 2 * np.pi


def field(most, power):
    """A wandering field that closes at the tile's edges, between -1 and 1."""
    f = sum(rng.normal() / (1 + a * a + b * b) ** power * np.cos(a * x + b * y + rng.uniform(0, 6.28)) for a in range(-most, most + 1) for b in range(most + 1) if a or b)
    return f / np.abs(f).max()


phase = (10 * y + 2.2 * field(3, 0.7) + 0.5 * field(9, 0.5)) % (2 * np.pi) / (2 * np.pi)
crest = np.where(phase < 0.68, np.sin(phase / 0.68 * np.pi / 2) ** 1.4, np.cos(np.clip((phase - 0.68) / 0.32, 0, 1) * np.pi / 2).clip(0) ** 1.2)
h = crest * (0.62 + 0.38 * field(4, 0.6)) * 6 + 0.35 * rng.normal(size=(S, S))
for _ in range(2):  # sand is soft
    h = (h * 2 + np.roll(h, 1, 0) + np.roll(h, -1, 0) + np.roll(h, 1, 1) + np.roll(h, -1, 1)) / 6
dx, dy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.9, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.9
normal = np.dstack([-dx, dy, np.ones_like(h)])
normal = normal / np.linalg.norm(normal, axis=2, keepdims=True) * 0.5 + 0.5
tone = 0.5 * (0.90 + 0.20 * crest) * (1 + 0.05 * rng.normal(size=(S, S)))
tone *= 0.5 / tone.mean()
grey = 1.055 * np.clip(tone, 0.004, 1) ** (1 / 2.4) - 0.055
orm = np.dstack([0.86 + 0.14 * crest, np.full((S, S), 0.5), np.ones((S, S))])
for tag, a, q in (("colour", np.dstack([grey] * 3), 88), ("normal", normal, 90), ("orm", orm, 85)):
    Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255 + 0.5)).save(os.path.join(OUT, f"wind_ripples_{tag}.jpg"), quality=q, optimize=True)
