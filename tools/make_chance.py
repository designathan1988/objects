"""objects/textures/chance.png: four fields of chance that wrap, each spread evenly from 0 to 1, which the layered shader makes all weather from (addons/objects/shaders/surface.gdshaderinc).
r clouds, g clouds with fine detail, b round spots (0 in their middle), a threads that run upwards. Usage: python3 tools/make_chance.py"""
import os
import numpy as np
from PIL import Image
from scipy import ndimage as nd
S, rng = 512, np.random.default_rng(20261230)


def g(sig, stretch=1.0):
    a = nd.gaussian_filter(rng.standard_normal((S, S)), (sig * stretch, sig), mode="wrap")
    return (a - a.mean()) / a.std()


def even(a):
    r = np.empty(S * S)
    r[np.argsort(a, axis=None, kind="stable")] = np.linspace(0, 1, S * S)
    return r.reshape(S, S)


clouds = even(g(46) + 0.55 * g(21) + 0.28 * g(9))
detail = even(g(40) + 0.8 * g(18) + 0.62 * g(8) + 0.5 * g(3.6) + 0.36 * g(1.6) + 0.22 * g(0.7))
pts, size, (yy, xx), d = rng.random((130, 2)) * S, 0.45 + 1.1 * rng.random(130) ** 2, np.mgrid[0:S, 0:S], np.full((S, S), 1e9)
wob = g(5) * 2.2 + g(2) * 0.8
for (x, y), k in zip(pts, size):
    dx, dy = np.abs(xx - x), np.abs(yy - y)
    d = np.minimum(d, (np.hypot(np.minimum(dx, S - dx), np.minimum(dy, S - dy)) + wob) / k)
threads = even(g(2.2, 26) + 0.8 * g(5, 20) + 0.6 * g(1.0, 14) + 0.8 * g(30, 3))
out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "objects", "textures", "chance.png")
Image.fromarray(np.uint8(np.dstack([clouds, detail, even(d), threads]) * 255 + 0.5), "RGBA").save(out, optimize=True)
