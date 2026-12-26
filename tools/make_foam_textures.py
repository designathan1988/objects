"""Foam on water, drawn here from nothing: lace with holes that grow, dense at one end and torn to threads at the other. Usage: python3 tools/make_foam_textures.py
Writes card_foam_run.png (where a jet or a chute runs out: dense at the top edge, thin at the bottom) and card_foam_patch.png (a drifting patch) into
objects/textures. They are pictures for a `card` that lies on the water: turn [-90, 0, 0], a centimetre above it, two of them one over the other."""
import os
import numpy as np
from PIL import Image
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "objects", "textures")
N = 512


def cells(rng, across, down, bend):
    """Distance to the nearest and to the second nearest of points strewn over a grid: their difference is small on the walls between bubbles."""
    y, x = np.mgrid[0:N, 0:N] / N
    x, y = np.clip(x + (bend[0] - 0.5) * 0.16, 0, 0.999), np.clip(y + (bend[1] - 0.5) * 0.16, 0, 0.999)  # bubbles drift: no straight walls
    px, py = rng.random((down + 4, across + 4)), rng.random((down + 4, across + 4))
    gx, gy = np.floor(x * across).astype(int), np.floor(y * down).astype(int); best = np.full((2, N, N), 9.0)
    for j in range(-2, 3):
        for i in range(-2, 3):
            q = np.hypot((gx + i + px[gy + j + 2, gx + i + 2]) - x * across, (gy + j + py[gy + j + 2, gx + i + 2]) - y * down)
            near = np.minimum(best[0], q); best[1] = np.where(q < best[0], best[0], np.minimum(best[1], q)); best[0] = near
    return best


def cloud(rng, first=3, octaves=5):
    """Soft noise between 0 and 1."""
    out, most = np.zeros((N, N)), 0
    for k in range(octaves):
        n = first * 2 ** k; g = Image.fromarray(np.float32(rng.random((n + 1, n + 1)))).resize((N, N), Image.BICUBIC); out += np.asarray(g) * 0.55 ** k; most += 0.55 ** k
    out /= most; return np.clip((out - out.min()) / (out.max() - out.min()), 0, 1)


def lace(rng, dense):
    """dense: 1 = closed foam, 0 = none. Walls of bubbles of three sizes, each kept where the foam is dense enough for it."""
    bent, bend = cloud(rng, 4, 4), (cloud(rng, 6, 3), cloud(rng, 6, 3)); walls = np.zeros((N, N))
    for across, weight in ((10, 0.92), (21, 0.86), (46, 0.7)):
        a, b = cells(rng, across, int(across * 1.15), bend); walls = np.maximum(walls, weight * np.clip(1 - (b - a) / 0.6, 0, 1) ** 0.8)
    return dense * 1.5 + (walls - 0.66) * 1.0 + (bent - 0.5) * 1.5


def save(name, field, rng):
    soft = np.clip(field * 5 + 0.5, 0, 1); grey = 0.40 + 0.1 * np.clip(field, 0, 1) + 0.05 * (cloud(rng, 24, 3) - 0.5)
    edge = np.minimum.reduce([np.arange(N)[None, :].repeat(N, 0), np.arange(N)[::-1][None, :].repeat(N, 0), np.arange(N)[:, None].repeat(N, 1), np.arange(N)[::-1][:, None].repeat(N, 1)]) / N
    soft *= np.clip(edge * 60, 0, 1); srgb = np.where(grey <= 0.0031308, grey * 12.92, 1.055 * grey ** (1 / 2.4) - 0.055)
    Image.fromarray(np.uint8(np.dstack([srgb * 0.985, srgb, srgb, soft]) * 255 + 0.5)).save(os.path.join(OUT, f"card_{name}.png"), optimize=True)


if __name__ == "__main__":
    y, x = np.mgrid[0:N, 0:N] / N
    rng = np.random.default_rng(7); side = np.clip(np.minimum(x, 1 - x) * 7, 0, 1); save("foam_run", lace(rng, (0.62 - 0.98 * y ** 0.8) - 0.75 * (1 - side) ** 1.5 - 0.5 * np.clip(0.06 - y, 0, 1) / 0.06), rng)
    rng = np.random.default_rng(23); r = np.hypot(x - 0.5, y - 0.5) * 2; save("foam_patch", lace(rng, 0.22 - 0.66 * r ** 1.6), rng)
