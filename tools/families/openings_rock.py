"""The shape of the cliff round the door of a cave house (door_cave in openings_world.py), and of the lime on it (tools/make_openings_textures.py): both read it here, so
that the lime follows the hollows. x from the middle of the door, y from the ground, in metres, for a front of 3.7 x 3 m; the recipe carries the points along as it grows."""
import math

DOOR, HEAD, WINDOW = (0.481, 1.723), 0.327, (-1.475, 1.72, 0.21)  # half the door's width and the height of its springing; the rise of its head; the window's middle and half its size


def noise(x, y, k):
    """Smooth chance between -1 and 1: one hill or hollow to a unit."""
    def at(i, j):
        h = (i * 374761393 + j * 668265263 + k * 144269) & 0xFFFFFFFF
        h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
        return ((h ^ (h >> 16)) & 0xFFFF) / 32767.5 - 1
    i, j = math.floor(x), math.floor(y)
    u, v = x - i, y - j
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    return (at(i, j) * (1 - u) + at(i + 1, j) * u) * (1 - v) + (at(i, j + 1) * (1 - u) + at(i + 1, j + 1) * u) * v


# (x, y, how far to each side, how far up and down, how far out: metres)
MASSES = [(0.05, 2.74, 1.2, 0.26, 0.30), (0.2, 2.42, 0.9, 0.14, -0.10), (-1.47, 1.12, 0.46, 0.34, -0.22), (-1.45, 1.86, 0.62, 0.42, 0.14), (-2.2, 1.35, 0.42, 1.1, 0.22), (-1.9, 0.3, 0.5, 0.4, 0.22), (-1.65, 2.6, 0.72, 0.26, 0.28),
          (1.1, 1.75, 0.34, 1.1, 0.27), (0.84, 0.72, 0.26, 0.4, -0.12), (1.2, 0.25, 0.4, 0.3, 0.16), (-0.86, 2.2, 0.3, 0.3, -0.13), (-0.98, 0.42, 0.36, 0.36, 0.18), (-0.72, 1.45, 0.24, 0.45, 0.10), (0.78, 2.9, 0.35, 0.3, -0.10), (1.25, 1.1, 0.2, 0.22, -0.16), (-1.05, 0.98, 0.25, 0.2, -0.10)]


def far_from_door(x, y):
    """How far a place is from the edge of the door's hollow (below nought: within it)."""
    a, s = DOOR
    if y <= s:
        return abs(x) - a
    return (math.hypot(x / a, (y - s) / HEAD) - 1) * (a + HEAD) / 2 if abs(x) < a and y < s + HEAD else math.hypot(max(abs(x) - a * 0.6, 0), max(y - s - HEAD * 0.6, 0)) - HEAD * 0.4


def cliff(x, y, door=True):
    """How far the rock stands out of the wall's face: 0.25 at the door, hollows and masses elsewhere."""
    z = 0.27 + 0.055 * noise(x * 2.1 + 3, y * 2.1, 1) + 0.03 * noise(x * 4.6, y * 4.6 + 9, 2)
    for cx, cy, rx, ry, out in MASSES:
        q = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
        z += out * math.exp(-1.6 * q)
    z = 0.07 + math.log1p(math.exp((z - 0.07) * 22)) / 22  # never through the wall behind it
    if door:
        t = min(max((far_from_door(x, y) - 0.03) / 0.3, 0), 1)
        z = 0.25 + (z - 0.25) * t * t * (3 - 2 * t)
    return z
