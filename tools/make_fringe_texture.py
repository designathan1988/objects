"""Fringe of cushions, throws and rugs, drawn here from nothing: twisted yarns that leave the cloth side by side and part a little towards their ends.
Usage: python3 tools/make_fringe_texture.py. Writes objects/textures/card_fringe.png, a picture for a `card`: foot at the cloth, loose ends at the top."""
import os
import numpy as np
from PIL import Image
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "objects", "textures", "card_fringe.png")
N, YARNS = 512, 15

if __name__ == "__main__":
    rng = np.random.default_rng(11); y, x = np.mgrid[0:N, 0:N] / N
    up = 1 - y; tone, cover, front = np.zeros((N, N)), np.zeros((N, N)), np.full((N, N), -1.0)
    for k in range(2 * YARNS):  # a row behind, then the row in front, half a yarn aside
        near, pitch = k >= YARNS, 1 / YARNS
        foot, stray, wave, long = (k % YARNS + (0.5 if near else 0.05)) * pitch, rng.normal(0, 0.032), rng.uniform(0, 6.28), rng.uniform(0.84, 0.99)
        middle = foot + stray * up ** 1.6 + 0.007 * np.sin(up * 7 + wave) * up
        half = 0.47 * pitch * (1 - 0.22 * up) * np.clip((long - up) * 26, 0, 1) ** 0.5
        across = np.divide(x - middle, half, out=np.full((N, N), 9.0), where=half > 1e-4)
        edge = np.clip((1 - np.abs(across)) * half * N * 0.9, 0, 1)
        twist = 0.5 + 0.5 * np.sin((up * 34 + across * 0.62 + wave) * 2 * np.pi)
        own = (0.30 if near else 0.17) + 0.2 * np.sqrt(np.clip(1 - across ** 2, 0, 1)) * (1 if near else 0.6) + 0.09 * twist
        tone = np.where(edge > 0.02, own * edge + tone * (1 - edge), tone); cover = np.maximum(cover, edge)
    hem = np.clip((0.07 - up) * 60, 0, 1); cover = np.maximum(cover, hem); tone = tone * (1 - hem) + hem * (0.4 + 0.08 * np.sin(x * 2 * np.pi * 40))
    srgb = 1.055 * np.clip(tone, 0.0031308, 1) ** (1 / 2.4) - 0.055
    Image.fromarray(np.uint8(np.dstack([srgb, srgb, srgb, cover]) * 255 + 0.5)).save(OUT, optimize=True)
