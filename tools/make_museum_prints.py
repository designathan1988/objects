"""Old tapestries, paintings and carpets as things to hang and lay: photographs of the Cleveland Museum of Art (CC0), cut free of their edges, with the ribs of the wool, the thread of the canvas or the pile as relief. The photographs lie in sheets/work/<folder>/<number>.jpg (git does not keep them).
Usage: python3 tools/make_museum_prints.py [name ...]"""
import os
import sys

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK, OUT, SIDE = os.path.join(ROOT, "sheets", "work"), os.path.join(ROOT, "objects", "textures"), 1024
Image.MAX_IMAGE_PIXELS = None
# the photograph, and what of it is kept: left, top, right, bottom, in shares
PIECES = {
    "wool_garden": ("tapestry/136290", 0.035, 0.035, 0.965, 0.955), "wool_harvest": ("tapestry/130167", 0.075, 0.055, 0.945, 0.925), "wool_skating": ("tapestry/130169", 0.045, 0.055, 0.955, 0.935), "wool_music": ("tapestry/136289", 0.045, 0.045, 0.955, 0.945), "wool_flowers": ("tapestry/122570", 0.36, 0.13, 0.64, 0.87),
    "canvas_poplars": ("paintings/135310", 0.015, 0.012, 0.985, 0.985), "canvas_windmill": ("paintings/143234", 0.01, 0.012, 0.99, 0.985), "canvas_still": ("paintings/315934", 0.01, 0.012, 0.99, 0.985), "canvas_portrait": ("paintings/153603", 0.012, 0.012, 0.985, 0.985), "canvas_planes": ("paintings/125249", 0.012, 0.012, 0.985, 0.985), "canvas_hay": ("paintings/148215", 0.012, 0.02, 0.988, 0.98),
    "pile_lotto": ("paintings/172571", 0.067, 0.029, 0.955, 0.972), "pile_turkmen": ("paintings/166488", 0.040, 0.050, 0.955, 0.925)}


def piece(name):
    from scipy import ndimage as nd
    work, x0, y0, x1, y1 = PIECES[name]
    kind = name.split("_")[0]
    im = Image.open(os.path.join(WORK, work + ".jpg")).convert("RGB")
    w, h = im.size
    cut = im.crop((round(x0 * w), round(y0 * h), round(x1 * w), round(y1 * h)))
    a = np.asarray(cut.resize((SIDE, SIDE), Image.LANCZOS), np.float32) / 255
    a = np.clip((a - 0.02) * 1.04, 0, 1)
    grey = a.mean(-1)
    y, x = np.mgrid[:SIDE, :SIDE]
    lines = 0.5 + 0.5 * np.sin(2 * np.pi * y / 5.0)  # the warp lies under the wool as fine ribs
    if kind == "canvas":  # threads both ways, and the strokes stand up
        lines = 0.25 * (np.sin(2 * np.pi * y / 3.5) + np.sin(2 * np.pi * x / 3.5)) + 0.5
        high, rough, dark = 0.16 * lines + 2.6 * (grey - nd.gaussian_filter(grey, 5, mode="nearest")), 0.52, 0.03
    elif kind == "pile":
        tufts = nd.gaussian_filter(np.random.default_rng(3).normal(size=grey.shape), 1.3); tufts /= tufts.std()
        high, rough, dark = 0.30 * tufts + 0.35 * lines + 1.2 * (grey - nd.gaussian_filter(grey, 6, mode="nearest")), 0.96, 0.22
        lines = np.clip(0.5 + 0.25 * tufts, 0, 1)
    else:
        high, rough, dark = 0.55 * lines + 1.6 * (grey - nd.gaussian_filter(grey, 6, mode="nearest")), 0.94, 0.14
    gy, gx = np.gradient(high)
    n = np.dstack([-gx * 0.5, gy * 0.5, np.ones_like(high)]); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    save = lambda end, q, quality: Image.fromarray((np.clip(q, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, f"{name}_{end}.jpg"), quality=quality)
    save("colour", a, 88), save("normal", n * 0.5 + 0.5, 82), save("orm", np.dstack([1 - dark + dark * lines, np.full_like(high, rough), np.zeros_like(high)]), 78)
    print(f"{name}: {round(cut.size[0] / cut.size[1], 4)} times as wide as high")


for k in sys.argv[1:] or PIECES:
    piece(k)
