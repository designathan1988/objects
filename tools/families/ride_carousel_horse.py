"""The galloping horse of the carousel, in metres: x towards its tail, y up, z towards its near flank, the pole at x = 0. `ride_carousel.py` sets it in its places and
`tools/make_ride_textures.py` paints its sides: a face of a prism with `fit` shows its picture at its own x and y, moved by SHIFT so that the edges, which show the
lowest 20 cm of the picture, get plain coat.
Mane, tail, legs and straps are bodies swept along a line that tapers, their edges rounded."""
import math

R4 = lambda v: round(v, 4)
SHIFT, TILE = (0.8, 0.86), 2.0
turned = lambda q: q if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1])) > 0 else q[::-1]


def limb(*spine):
    """The outline round a middle line: points (x, y, how thick there)."""
    left, right = [], []
    for k, (x, y, t) in enumerate(spine):
        (ax, ay, _), (bx, by, _) = spine[max(k - 1, 0)], spine[min(k + 1, len(spine) - 1)]
        l = math.hypot(bx - ax, by - ay)
        nx, ny = (ay - by) / l * t / 2, (bx - ax) / l * t / 2
        left.append([R4(x + nx), R4(y + ny)])
        right.append([R4(x - nx), R4(y - ny)])
    return turned(right + left[::-1])


def fine(points, closed=True, steps=12):
    """A smooth line through the points; what stands behind x and y (a thickness) is carried along."""
    many, out = len(points), []
    for k in range(many if closed else many - 1):
        a, b, c, d = (points[(k + q) % many if closed else min(max(k + q, 0), many - 1)] for q in (-1, 0, 1, 2))
        out += [tuple(0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in range(len(b))) for t in (q / steps for q in range(steps))]
    return out if closed else out + [tuple(points[-1])]


def evened(points, n, closed=True):
    """The same line told again by `n` points at even steps."""
    line = fine(points, closed)
    ring = line + line[:1] if closed else line
    far = [0.0]
    for p, q in zip(ring, ring[1:]):
        far.append(far[-1] + math.dist(p[:2], q[:2]))
    out, k = [], 0
    for q in range(n):
        s = far[-1] * q / (n if closed else n - 1)
        while k < len(ring) - 2 and far[k + 1] < s:
            k += 1
        t = (s - far[k]) / max(far[k + 1] - far[k], 1e-9)
        out.append([R4(a + (b - a) * t) for a, b in zip(ring[k], ring[k + 1])])
    return out


def grown(points, by):
    """An outline moved outwards by `by`, or inwards."""
    out, n = [], len(points)
    for k in range(n):
        (ax, ay), (x, y), (bx, by_) = points[k - 1], points[k], points[(k + 1) % n]
        la, lb = math.hypot(x - ax, y - ay), math.hypot(bx - x, by_ - y)
        nx, ny = (y - ay) / la + (by_ - y) / lb, (ax - x) / la + (x - bx) / lb
        l = max(0.35, (nx * nx + ny * ny) / 2)
        out.append([R4(x + nx * by / l), R4(y + ny * by / l)])
    return out


TORSO = [[-0.355, 0.07], [-0.32, -0.07], [-0.19, -0.165], [0.03, -0.195], [0.28, -0.165], [0.48, -0.125], [0.64, -0.14], [0.735, -0.05], [0.75, 0.07], [0.68, 0.175], [0.54, 0.205], [0.36, 0.165], [0.18, 0.135], [0.02, 0.17], [-0.14, 0.235], [-0.29, 0.21]]
NECK = [[-0.345, 0.05], [-0.22, -0.04], [-0.02, 0.08], [0.055, 0.2], [0.01, 0.37], [-0.07, 0.52], [-0.17, 0.59], [-0.28, 0.48], [-0.325, 0.3]]
HEAD = [[-0.16, 0.585], [-0.25, 0.605], [-0.345, 0.55], [-0.455, 0.462], [-0.535, 0.418], [-0.568, 0.376], [-0.55, 0.332], [-0.455, 0.346], [-0.53, 0.292], [-0.525, 0.256], [-0.46, 0.246], [-0.35, 0.285], [-0.24, 0.325], [-0.165, 0.42]]
CHEEK = [[R4(-0.262 + 0.085 * math.cos(math.radians(45 * q + 22))), R4(0.418 + 0.085 * math.sin(math.radians(45 * q + 22)))] for q in range(8)]
EAR = limb((-0.165, 0.565, 0.036), (-0.17, 0.635, 0.05), (-0.195, 0.705, 0.014))
LID = limb((-0.372, 0.498, 0.012), (-0.342, 0.525, 0.024), (-0.3, 0.512, 0.012))
EYE = (-0.336, 0.5)
FORE = [limb((-0.15, 0.09, 0.1), (-0.165, 0.0, 0.21), (-0.3, -0.13, 0.13), (-0.455, -0.2, 0.08), (-0.565, -0.29, 0.054), (-0.64, -0.39, 0.056), (-0.69, -0.48, 0.096)), limb((-0.13, 0.07, 0.1), (-0.13, -0.02, 0.21), (-0.23, -0.18, 0.13), (-0.35, -0.29, 0.08), (-0.44, -0.4, 0.054), (-0.49, -0.505, 0.056), (-0.53, -0.6, 0.096))]
HIND = [limb((0.6, 0.16, 0.12), (0.605, 0.03, 0.27), (0.7, -0.13, 0.16), (0.8, -0.225, 0.084), (0.875, -0.31, 0.056), (0.92, -0.4, 0.056), (0.965, -0.49, 0.094)), limb((0.57, 0.15, 0.12), (0.565, 0.02, 0.27), (0.62, -0.17, 0.16), (0.7, -0.29, 0.084), (0.765, -0.39, 0.056), (0.79, -0.49, 0.056), (0.825, -0.585, 0.094))]
CLOTH = [[-0.1, 0.235], [-0.135, 0.09], [-0.12, -0.05], [-0.02, -0.115], [0.13, -0.1], [0.29, -0.13], [0.42, -0.085], [0.47, 0.04], [0.45, 0.205], [0.3, 0.155], [0.1, 0.16]]
SADDLE = [[-0.045, 0.265], [-0.02, 0.1], [0.05, 0.0], [0.15, -0.035], [0.25, 0.0], [0.31, 0.11], [0.37, 0.285], [0.29, 0.225], [0.17, 0.19], [0.05, 0.21]]
ROLL = [[R4(0.4 + 0.052 * math.cos(math.radians(45 * q + 22))), R4(0.215 + 0.052 * math.sin(math.radians(45 * q + 22)))] for q in range(8)]
STRAP = [[-0.09, 0.115, 0.203], [-0.2, 0.05, 0.198], [-0.31, 0.02, 0.15], [-0.375, 0.02, 0.0], [-0.31, 0.02, -0.15], [-0.2, 0.05, -0.198], [-0.09, 0.115, -0.203]]
lock = lambda n, *spine: limb(*evened(list(spine), n, closed=False))
# from the poll down to the withers: each springs from the crest, falls forward over the neck and curls back at its end
MANE = [lock(5, (-0.115, 0.615, 0.03), (-0.165, 0.575, 0.095), (-0.215, 0.49, 0.08), (-0.205, 0.415, 0.05), (-0.155, 0.405, 0.02)), lock(5, (-0.055, 0.56, 0.03), (-0.1, 0.505, 0.105), (-0.165, 0.415, 0.085), (-0.16, 0.33, 0.052), (-0.105, 0.32, 0.02)),
        lock(5, (0.0, 0.48, 0.03), (-0.05, 0.42, 0.11), (-0.12, 0.335, 0.09), (-0.12, 0.245, 0.055), (-0.062, 0.232, 0.02)), lock(5, (0.045, 0.38, 0.03), (0.0, 0.325, 0.105), (-0.065, 0.25, 0.085), (-0.06, 0.175, 0.052), (-0.005, 0.165, 0.02)), lock(5, (0.075, 0.29, 0.03), (0.055, 0.24, 0.085), (0.005, 0.2, 0.07), (0.01, 0.155, 0.04), (0.05, 0.155, 0.02))]
FORELOCK = lock(4, (-0.13, 0.62, 0.03), (-0.2, 0.632, 0.066), (-0.275, 0.605, 0.05), (-0.31, 0.555, 0.02))
TAIL = [lock(5, (0.7, 0.14, 0.05), (0.8, 0.15, 0.105), (0.885, 0.05, 0.1), (0.89, -0.075, 0.07), (0.955, -0.12, 0.022)), lock(5, (0.7, 0.1, 0.05), (0.8, 0.06, 0.095), (0.835, -0.07, 0.09), (0.81, -0.19, 0.06), (0.865, -0.245, 0.022)), lock(5, (0.7, 0.16, 0.05), (0.82, 0.195, 0.085), (0.94, 0.13, 0.085), (0.975, 0.025, 0.055), (1.035, 0.03, 0.02))]
SHAPE = [[-0.35, 0.08], [-0.385, -0.1], [-0.58, -0.24], [-0.73, -0.45], [-0.66, -0.47], [-0.5, -0.3], [-0.28, -0.2], [0.02, -0.205], [0.46, -0.125], [0.66, -0.24], [0.82, -0.56], [0.9, -0.52], [0.8, -0.22], [0.76, -0.06], [0.93, -0.16], [0.95, 0.1], [0.68, 0.18], [0.22, 0.15], [0.09, 0.2], [-0.02, 0.48], [-0.16, 0.66], [-0.34, 0.57], [-0.57, 0.39], [-0.47, 0.27], [-0.31, 0.34]]  # the whole of it, from twelve metres on
SHADE = [[-0.35, 0.0], [-0.65, -0.37], [0.0, -0.21], [0.87, -0.49], [0.74, 0.16], [0.0, 0.2], [-0.28, 0.61]]  # and from far away
