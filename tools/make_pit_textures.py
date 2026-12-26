"""Draws what an orchestra pit is made of into objects/textures, with normals and roughness: bass_back_*, bass_belly_*, cello_back_*, cello_belly_* (varnish that follows the outline of the instrument: dark towards the
rim, a pale worn line along it, the flame of maple across the back, worn grey in its middle; straight spruce on the belly) and pit_floor_* (boards painted black, worn through). A picture of a plate covers
SPAN lengths of the body both ways, the middle of the plate at its left edge. From nothing but numbers. Usage: python3 tools/make_pit_textures.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "families"))
from public_kit import BASS_LINE, CELLO_LINE, spline
from make_sea_textures import colour, noise, relief

SPAN = 1.02
soft = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
mix = lambda a, b, t: a * (1 - t[..., None]) + b * t[..., None]


def plate(name, curves, belly, seed, size=768):
    chance = np.random.default_rng(seed)
    y = (1 - (np.arange(size) + 0.5) / size)[:, None] * SPAN * np.ones((1, size))
    x = np.abs(((np.arange(size) + 0.5) / size * SPAN + SPAN / 2) % SPAN - SPAN / 2)[None, :] * np.ones((size, 1))
    line = np.array([q for c in curves for q in spline(c, 12)])
    d = np.full((size, size), 9.0)
    for a, b in zip(line, line[1:]):  # how far each point is from the rim
        ab = b - a
        t = np.clip(((x - a[0]) * ab[0] + (y - a[1]) * ab[1]) / max(1e-12, ab @ ab), 0, 1)
        d = np.minimum(d, np.hypot(x - a[0] - t * ab[0], y - a[1] - t * ab[1]))
    big, fine = noise(chance, size, size, 3), noise(chance, size, size, 9)
    if belly:
        grain = np.sin(2 * np.pi * (x * 62 + 0.25 * noise(chance, size, size, 2))) * 0.5 + 0.5
        tone = mix(colour("#4a1d0a"), colour("#8f4d1c"), soft(d + 0.012 * big, 0.0, 0.12)) * (0.86 + 0.2 * grain[..., None])
        dust = np.exp(-((x / 0.075) ** 2 + ((y - 0.5) / 0.1) ** 2)) * np.clip(0.7 + 0.3 * fine, 0, 1)  # rosin under the strings
        tone, worn = mix(tone, colour("#b08a62"), 0.45 * dust), 0.5 * dust
    else:
        fy, fx = np.meshgrid(np.fft.fftfreq(size) * size, np.fft.fftfreq(size) * size, indexing="ij")
        n = np.real(np.fft.ifft2(np.fft.fft2(chance.normal(size=(size, size))) * np.exp(-((np.abs(fy) - 30) / 9) ** 2 - (fx / 5) ** 2)))
        n = np.take_along_axis(n / n.std(), np.minimum((x / SPAN * size).astype(int), size - 1), 1)  # the two halves of the back mirror one another
        tone = mix(colour("#240b05"), colour("#5f2210"), soft(d + 0.014 * big, 0.0, 0.13)) * (1 + 0.2 * np.clip(n, -1.6, 1.6)[..., None])
        worn = np.exp(-(x / 0.105) ** 2) * soft(y, 0.12, 0.3) * soft(-y, -0.9, -0.7) * np.clip(0.55 + 0.42 * big + 0.22 * fine, 0, 1)
        tone = mix(tone, colour("#6f5c50"), 0.62 * worn)
        tone *= 1 - 0.45 * np.exp(-(x / 0.0016) ** 2)[..., None]  # the joint in its middle
    rim = np.exp(-((d - 0.0085) / 0.0032) ** 2) * np.clip(0.75 + 0.3 * fine, 0.2, 1)
    tone = mix(tone, colour("#b98d5e"), 0.85 * rim) * (1 - 0.6 * np.exp(-(d / 0.003) ** 2))[..., None]
    relief(name, 0.98 + 0.004 * fine, 0.5, tone, 0.5)
    rough(name, 0.5 + 0.34 * np.clip(worn, 0, 1))


def rough(name, map_):
    from PIL import Image
    from make_sea_textures import OUT
    Image.fromarray(np.uint8(np.clip(np.dstack([np.full_like(map_, 0.98), map_, np.zeros_like(map_)]), 0, 1) * 255)).save(os.path.join(OUT, f"{name}_orm.jpg"), quality=90)


def boards(size=1024, metres=3.6, planks=24):
    chance = np.random.default_rng(17)
    v, u = (np.mgrid[0:size, 0:size] + 0.5) / size
    row = np.floor(v * planks).astype(int)
    across = v * planks - row  # 0..1 over one board
    starts, own = chance.uniform(0, 1, planks)[row], chance.uniform(0.82, 1.18, (planks, 2))
    half = (((u + starts) % 1) * 2).astype(int)
    end = np.abs((((u + starts) % 1) * 2) % 1 - 0.5)
    gap = np.maximum(np.exp(-((np.minimum(across, 1 - across)) / 0.035) ** 2), np.exp(-((0.5 - end) / 0.0016) ** 2))
    fy, fx = np.meshgrid(np.fft.fftfreq(size) * size, np.fft.fftfreq(size) * size, indexing="ij")
    n = np.real(np.fft.ifft2(np.fft.fft2(chance.normal(size=(size, size))) * np.exp(-((np.abs(fy) - 150) / 90) ** 2 - (fx / 14) ** 2)))
    grain = n / n.std()
    paths, patch, chips = noise(chance, size, size, 1.6, 0.45), noise(chance, size, size, 9), np.real(np.fft.ifft2(np.fft.fft2(chance.normal(size=(size, size))) * np.exp(-(np.hypot(fy / 42, fx / 13) - 1) ** 2 / 0.3)))
    chips /= chips.std()
    bare = soft(0.62 * paths + 0.42 * patch + 0.42 * chips + 0.3 * grain + 0.35 * np.exp(-((np.minimum(across, 1 - across) - 0.06) / 0.07) ** 2), 0.95, 1.25)
    scratch = np.zeros((size, size))
    for _ in range(420):
        x, y, a, long = chance.uniform(0, size), chance.uniform(0, size), chance.uniform(0, 6.283), chance.uniform(10, 150)
        bend, s = chance.uniform(-0.004, 0.004), np.arange(int(long))
        px, py = (x + s * np.cos(a + bend * s)).astype(int) % size, (y + s * np.sin(a + bend * s)).astype(int) % size
        scratch[py, px] = np.maximum(scratch[py, px], chance.uniform(0.25, 0.9))
    wood = colour("#6d5a48") * (own[row, half] * (1 + 0.16 * grain))[..., None]
    paint = colour("#1b1a1b") * (1 + 0.1 * patch)[..., None]
    tone = mix(paint, wood, bare)
    tone = mix(tone, colour("#7d746a"), 0.55 * scratch)
    tone = mix(tone, colour("#6b665f"), np.clip(0.12 + 0.07 * paths + 0.04 * patch, 0, 0.3))  # dust
    tone *= (1 - 0.8 * gap)[..., None]
    relief("pit_floor", np.clip(0.9 - 0.7 * gap - 0.05 * bare - 0.04 * scratch, 0, 1), 1.6, tone, 0.5)
    rough("pit_floor", 0.42 + 0.14 * bare + 0.05 * scratch)


if __name__ == "__main__":
    for k, (name, curves) in enumerate((("bass", BASS_LINE), ("cello", CELLO_LINE))):
        plate(f"{name}_back", curves, False, 31 + k)
        plate(f"{name}_belly", curves, True, 41 + k)
    boards()
