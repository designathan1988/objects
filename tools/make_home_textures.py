"""Pictures for the home, drawn here from nothing: washed cotton with its creases, for what is laid loosely over a bed.
Usage: python3 tools/make_home_textures.py      writes creases_colour, creases_normal and creases_orm into objects/textures; one picture is 1.4 m wide"""
import os
import numpy as np
from PIL import Image
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "objects", "textures")
srgb = lambda a: np.where(a <= 0.0031308, a * 12.92, 1.055 * np.maximum(a, 0) ** (1 / 2.4) - 0.055)
SIZE = 1024
rng = np.random.default_rng(12)
fy, fx = np.meshgrid(np.fft.fftfreq(SIZE) * SIZE, np.fft.fftfreq(SIZE) * SIZE, indexing="ij")


def noise(waves, wide=0.45, lean=0, stretch=1.0):
    """Noise that repeats at the edges: about `waves` swells across; `stretch`: so much longer along the angle `lean`."""
    a = np.radians(lean)
    f = np.hypot((fx * np.cos(a) + fy * np.sin(a)) * stretch, -fx * np.sin(a) + fy * np.cos(a))
    out = np.real(np.fft.ifft2(np.fft.fft2(rng.normal(size=(SIZE, SIZE))) * np.exp(-(np.log(np.maximum(f, 1e-3) / waves) / wide) ** 2)))
    return out / out.std()


creases = np.zeros((SIZE, SIZE))
for waves, lean, stretch, high in ((2.6, 25, 3.2, 1.0), (3.6, -35, 3.6, 0.8), (6, 70, 3.4, 0.4), (9, 10, 3.0, 0.2)):  # rounded backs and broad valleys, where the cloth is pushed together
    creases += high * np.clip(0.4 + 0.6 * noise(2.2), 0, 1.4) * np.exp(-(np.abs(noise(waves, 0.35, lean, stretch)) * 1.9) ** 1.6)
creases = np.real(np.fft.ifft2(np.fft.fft2(creases) * np.exp(-(np.hypot(fx, fy) / 55) ** 2)))
height = creases * 7.5 + noise(2.5) * 1.6 + noise(180, 0.3) * 0.05
dx, dy = np.roll(height, -1, 1) - np.roll(height, 1, 1), np.roll(height, -1, 0) - np.roll(height, 1, 0)
v = np.dstack([-dx, dy, np.ones_like(height)])
normal = v / np.linalg.norm(v, axis=2, keepdims=True) * 0.5 + 0.5
raised = creases - creases.mean()
shade = np.clip(1 + raised * 0.06 + noise(200, 0.3) * 0.012, 0.8, 1.2)
orm = np.dstack([np.clip(0.93 + 0.1 * raised, 0.7, 1), np.full_like(height, 0.5), np.ones_like(height)])
for tag, a in (("colour", srgb(np.dstack([shade] * 3) * 0.5 / shade.mean())), ("normal", normal), ("orm", orm)):
    Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255 + 0.5)).save(os.path.join(OUT, f"creases_{tag}.jpg"), quality=90, subsampling=0, optimize=True)
