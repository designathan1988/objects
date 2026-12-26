"""Stone for the columns and statues, drawn here from nothing: old marble without any direction in it, and the same with the brown wash that rain
leaves low down and in the hollows. Usage: python3 tools/make_columns_textures.py      writes weathered_marble and washed_marble into objects/textures
Both close on themselves on all four sides. The maps hold half the light: a material that uses one keeps its own colour."""
import os
import numpy as np
from PIL import Image
from make_openings_textures import OUT, blur, srgb

N = 1024


def field(rng, r, across=None):
    """Noise as soft as `r` points, from -1 to 1 for the most part; `across`: softer or sharper along the rows than up the columns."""
    a = rng.standard_normal((N, N))
    f = [np.exp(-2 * (np.pi * k * np.fft.fftfreq(N)) ** 2) for k in (r, across or r)]
    a = np.fft.ifft2(np.fft.fft2(a) * f[0][:, None] * f[1][None, :]).real
    return a / (a.std() * 2)


def save(name, light, height, strength, rough):
    """`light`: how bright each point is beside the colour of the material, for red, green and blue."""
    v = np.dstack([-(np.roll(height, -1, 1) - np.roll(height, 1, 1)) * strength, (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * strength, np.ones_like(height)])
    maps = dict(colour=srgb(np.clip(light * 0.5, 0, 1)), normal=v / np.linalg.norm(v, axis=2, keepdims=True) * 0.5 + 0.5, orm=np.dstack([np.clip(1 + 0.25 * np.minimum(height, 0), 0, 1), np.clip(rough - 0.06 * height, 0, 1), np.ones_like(height)]))
    for tag, a in maps.items():
        Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255 + 0.5)).save(os.path.join(OUT, f"{name}_{tag}.jpg"), quality=90, optimize=True)


rng = np.random.default_rng(11)
grain, patch, cloud = field(rng, 2), field(rng, 9), field(rng, 60)
pits = np.clip(field(rng, 4) - 0.75, 0, 1) * 1.6 + np.clip(field(rng, 11) - 0.95, 0, 1) * 1.4  # where the surface has gone
height = 0.1 * grain + 0.16 * patch - pits
tone = 1 + 0.03 * grain + 0.05 * patch + 0.07 * cloud - 0.22 * np.clip(pits, 0, 1)
warm = 0.05 * field(rng, 90)
marble = np.dstack([tone * (1 + warm), tone, tone * (1 - 1.3 * warm)])
save("weathered_marble", marble, height, 0.55, 0.5)

runs = np.clip(0.55 + 0.75 * field(rng, 150, 9) + 0.4 * field(rng, 60, 26) + 0.3 * patch, 0, 1) ** 1.2  # what the rain has carried down
stain = np.array([0.72, 0.5, 0.32])
washed = marble * (1 - runs[:, :, None] * 0.72 * (1 - stain))
save("washed_marble", washed / washed.mean((0, 1)).max(), height - 0.15 * runs, 0.6, 0.5)
