"""Stone for the columns and statues, drawn here from nothing: old marble without any direction in it, and the same with the brown grey wash that
rain leaves low down: it stands at the foot of the picture and fades upwards. Usage: python3 tools/make_columns_textures.py      writes weathered_marble and washed_marble into objects/textures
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
pits = 0.12 * np.clip(field(rng, 3) - 0.8, 0, 1) + 0.08 * np.clip(field(rng, 9) - 1.0, 0, 1)  # where the surface has gone
height = 0.05 * grain + 0.07 * patch - pits
tone = 1 + 0.03 * grain + 0.05 * patch + 0.07 * cloud - 0.1 * np.clip(pits, 0, 1)
warm = 0.025 * field(rng, 90)
marble = np.dstack([tone * (1 + warm), tone, tone * (1 - 1.3 * warm)])
save("weathered_marble", marble, height, 0.55, 0.5)

up = 1 - np.arange(N)[:, None] / N  # how high in the picture, from its foot
fade = np.clip(1 - up / 0.18, 0, 1) ** 0.8  # the wash stands at the foot and is gone at a fifth of the height; above it the two marbles are one
fade = np.maximum(fade, np.clip((up - 0.97) / 0.03, 0, 1))  # and the picture closes on itself
runs = np.clip(0.5 + 0.8 * field(rng, 80, 6) + 0.45 * field(rng, 36, 15) + 0.3 * patch, 0, 1) * fade  # what the rain has carried down
washed = marble * (1 - runs[:, :, None] * (1 - np.array([0.66, 0.57, 0.47])))
save("washed_marble", washed, height, 0.55, 0.5)
