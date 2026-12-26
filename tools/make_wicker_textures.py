"""Draws woven willow into objects/textures from nothing but numbers. Usage: python3 tools/make_wicker_textures.py
wicker_weave: rods of willow 9 mm thick that pass before and behind upright stakes 36 mm apart, by turns; the square of 14.4 cm joins itself on all sides.
Neutral grey whose mean is 0.5 in linear light: the material gives the colour."""
import os
import numpy as np
from PIL import Image
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "objects", "textures")
srgb = lambda a: np.where(a <= 0.0031308, a * 12.92, 1.055 * np.maximum(a, 0) ** (1 / 2.4) - 0.055)


def save(name, colour, height, strength, rough, ao):
    dx, dy = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * strength, (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * strength
    v = np.dstack([-dx, dy, np.ones_like(height)])
    normal = v / np.linalg.norm(v, axis=2, keepdims=True) * 0.5 + 0.5
    for tag, a in (("colour", srgb(colour)), ("normal", normal), ("orm", np.dstack([ao, rough, np.zeros_like(rough)]))):
        Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255 + 0.5)).save(os.path.join(OUT, f"{name}_{tag}.jpg"), quality=90, optimize=True)


def wicker(size=1024, rows=16, stakes=4):
    r = np.random.default_rng(3)
    y, x = (np.mgrid[0:size, 0:size] + 0.5) / size
    row = np.floor(y * rows).astype(int)
    v = (y * rows - row) * 2 - 1  # across the rod, -1 to 1
    sway = np.cos(np.pi * (x * stakes - 0.5) + np.pi * row)  # before a stake, then behind the next
    rod = np.sqrt(np.clip(1 - v ** 2, 0, 1)) * 0.5 + 0.42 * sway
    u = ((x * stakes) % 1 - 0.5) / 0.13  # the stakes stand where the rods are farthest forward or back
    stake = np.where(abs(u) < 1, np.sqrt(np.clip(1 - u ** 2, 0, 1)) * 0.45 - 0.05, -1)
    height = np.maximum(rod, stake)
    tone = r.uniform(0.78, 1.2, rows)[row] * np.where(rod >= stake, 1, 0.85)
    grain = np.zeros((size, size))
    for k in range(1, 5):  # streaks along each rod
        lines = r.normal(0, 1, (size, 8 * k))
        at = x * 8 * k
        a, b = np.floor(at).astype(int) % (8 * k), (np.floor(at).astype(int) + 1) % (8 * k)
        iy = np.broadcast_to(np.arange(size)[:, None], (size, size))
        grain += (lines[iy, a] * (1 - at % 1) + lines[iy, b] * (at % 1)) * 0.03
    depth = np.clip((height + 0.45) / 1.35, 0, 1)
    colour = tone * (1 + grain) * (0.3 + 0.7 * depth ** 0.8)
    colour *= 0.5 / colour.mean()
    save("wicker_weave", np.dstack([colour] * 3), height * size / rows * 0.32, 0.5, 0.62 + 0.2 * (1 - depth), 0.45 + 0.55 * depth)
    print("wicker_weave")


wicker()
