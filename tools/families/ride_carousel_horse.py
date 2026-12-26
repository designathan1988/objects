"""The galloping horse of the carousel, in metres: x towards its tail, y up, z towards its near flank, the pole at x = 0. `ride_carousel.py` sets it in its places and
`tools/make_ride_textures.py` paints its sides: a face of a prism with `fit` shows its picture at its own x and y, moved by SHIFT so that the edges, which show the
lowest 20 cm of the picture, get plain coat.
Mane, tail, legs and straps are bodies swept along a line that tapers, their edges rounded."""
import math

R4 = lambda v: round(v, 4)
SHIFT, TILE = (0.8, 0.86), 2.0
facing = lambda q: q if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1])) > 0 else q[::-1]


def limb(*spine):
    """The outline round a middle line: points (x, y, how thick there)."""
    left, right = [], []
    for k, (x, y, t) in enumerate(spine):
        (ax, ay, _), (bx, by, _) = spine[max(k - 1, 0)], spine[min(k + 1, len(spine) - 1)]
        l = math.hypot(bx - ax, by - ay)
        nx, ny = (ay - by) / l * t / 2, (bx - ax) / l * t / 2
        left.append([R4(x + nx), R4(y + ny)])
        right.append([R4(x - nx), R4(y - ny)])
    return facing(right + left[::-1])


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
# the middle lines of the legs, near fore, off fore, near hind, off hind, down to the pastern; then the hooves
BONES = [[(-0.15, 0.115, 0.1), (-0.165, 0.065, 0.185), (-0.185, 0.0, 0.205), (-0.225, -0.065, 0.18), (-0.3, -0.13, 0.13), (-0.455, -0.205, 0.086), (-0.565, -0.29, 0.066), (-0.635, -0.385, 0.062)], [(-0.12, 0.095, 0.1), (-0.13, 0.045, 0.185), (-0.145, -0.02, 0.205), (-0.175, -0.095, 0.18), (-0.23, -0.18, 0.13), (-0.35, -0.29, 0.086), (-0.44, -0.4, 0.066), (-0.488, -0.5, 0.062)],
         [(0.6, 0.155, 0.1), (0.61, 0.1, 0.21), (0.622, 0.02, 0.25), (0.65, -0.065, 0.22), (0.705, -0.14, 0.155), (0.8, -0.225, 0.092), (0.875, -0.31, 0.066), (0.92, -0.4, 0.062)], [(0.56, 0.145, 0.1), (0.568, 0.09, 0.21), (0.578, 0.01, 0.25), (0.593, -0.085, 0.22), (0.625, -0.18, 0.155), (0.7, -0.29, 0.092), (0.765, -0.39, 0.066), (0.79, -0.49, 0.062)]]
legs = lambda n: [limb(*evened(bone, n, closed=False)) for bone in BONES]
HOOVES = [limb(tuple(a + (b - a) * 0.88 for a, b in zip(bone[-2][:2], bone[-1][:2])) + (0.078,), (bone[-1][0] + (bone[-1][0] - bone[-2][0]) * 0.75, bone[-1][1] + (bone[-1][1] - bone[-2][1]) * 0.75, 0.115)) for bone in BONES]
# the trunk as a turned body: how thick, and how far back; under the cloth it keeps a finger's breadth inside it
TRUNK = [[0.0, -0.375], [0.1, -0.345], [0.168, -0.24], [0.183, 0.48], [0.155, 0.65], [0.09, 0.728], [0.0, 0.752]]
# the saddle cloth lies round the barrel of the body, all the way: its outline seen from behind, and from where to where along the body
BARREL, CLOTHED = [[R4(0.196 * math.cos(math.radians(360 * q / 12))), R4(0.192 * math.sin(math.radians(360 * q / 12)))] for q in range(12)], (-0.125, 0.435)
GIRTH = sum(math.dist(p, q) for p, q in zip(BARREL, BARREL[1:] + BARREL[:1]))
WIDE = 1.25  # how wide the picture of a cloth is
arc = lambda r, a0, a1, n: [[R4(r * math.cos(math.radians(a0 + (a1 - a0) * q / n))), R4(r * math.sin(math.radians(a0 + (a1 - a0) * q / n)))] for q in range(n + 1)]
FLAPS = arc(0.226, 6, 174, 8) + arc(0.19, 170, 10, 5)  # the saddle's leather, bent over the back, thin at its lower edges
SKULL = [[-0.16, 0.42], [-0.155, 0.585], [-0.25, 0.606], [-0.345, 0.551], [-0.402, 0.505], [-0.375, 0.445], [-0.29, 0.36], [-0.2, 0.36]]  # the wide part of the head: brow and jowl
CLOTH = [[-0.1, 0.235], [-0.135, 0.09], [-0.12, -0.05], [-0.02, -0.115], [0.13, -0.1], [0.29, -0.13], [0.42, -0.085], [0.47, 0.04], [0.45, 0.205], [0.3, 0.155], [0.1, 0.16]]
SEAT = [[-0.055, 0.29], [-0.045, 0.16], [0.35, 0.16], [0.37, 0.28], [0.335, 0.305], [0.26, 0.24], [0.13, 0.213], [0.02, 0.255], [-0.025, 0.31]]
ROLL = [[R4(0.4 + 0.05 * math.cos(math.radians(45 * q + 22))), R4(0.225 + 0.05 * math.sin(math.radians(45 * q + 22)))] for q in range(8)]
STRAP = [[-0.115, 0.1, 0.168], [-0.2, 0.05, 0.188], [-0.3, 0.02, 0.152], [-0.388, 0.01, 0.066], [-0.388, 0.01, -0.066], [-0.3, 0.02, -0.152], [-0.2, 0.05, -0.188], [-0.115, 0.1, -0.168]]
# from the poll down to the withers: each springs from the crest, falls forward over the neck and curls back at its end
SPRINGS = [[(-0.1, 0.635, 0.042), (-0.16, 0.595, 0.072), (-0.225, 0.52, 0.086), (-0.235, 0.43, 0.076), (-0.19, 0.375, 0.06), (-0.135, 0.39, 0.048), (-0.135, 0.435, 0.042)], [(-0.045, 0.57, 0.042), (-0.1, 0.52, 0.074), (-0.17, 0.435, 0.09), (-0.185, 0.335, 0.078), (-0.135, 0.275, 0.062), (-0.075, 0.29, 0.048), (-0.078, 0.337, 0.042)],
           [(0.01, 0.49, 0.042), (-0.04, 0.435, 0.074), (-0.115, 0.345, 0.09), (-0.135, 0.245, 0.078), (-0.085, 0.185, 0.062), (-0.026, 0.2, 0.048), (-0.03, 0.247, 0.042)], [(0.055, 0.395, 0.042), (0.01, 0.345, 0.07), (-0.055, 0.265, 0.084), (-0.07, 0.175, 0.072), (-0.022, 0.125, 0.058), (0.03, 0.14, 0.046), (0.026, 0.182, 0.042)], [(0.085, 0.31, 0.042), (0.065, 0.26, 0.066), (0.02, 0.2, 0.07), (0.035, 0.145, 0.056), (0.085, 0.15, 0.044), (0.092, 0.187, 0.042)]]
ends = lambda spine, soft: spine if soft else [*spine[:-2], [*spine[-2][:2], R4(spine[-2][2] * 0.75)], [*spine[-1][:2], 0.008]]  # an edge that is not rounded runs out to a point
locks = lambda n, soft=True: [limb(*ends(evened(q, n, closed=False), soft)) for q in SPRINGS]
FORELOCK = limb(*evened([(-0.12, 0.622, 0.042), (-0.2, 0.638, 0.056), (-0.275, 0.6, 0.054), (-0.305, 0.54, 0.046), (-0.27, 0.51, 0.042)], 5, closed=False))
STREAMS = [[(0.69, 0.12, 0.05), (0.78, 0.15, 0.09), (0.885, 0.075, 0.102), (0.9, -0.06, 0.088), (0.945, -0.145, 0.066), (1.01, -0.14, 0.05), (1.015, -0.09, 0.042)], [(0.69, 0.08, 0.05), (0.79, 0.06, 0.09), (0.84, -0.07, 0.096), (0.81, -0.2, 0.08), (0.85, -0.285, 0.06), (0.915, -0.275, 0.048), (0.915, -0.228, 0.042)], [(0.69, 0.14, 0.05), (0.81, 0.2, 0.08), (0.945, 0.15, 0.09), (0.985, 0.03, 0.074), (1.045, -0.02, 0.056), (1.095, 0.01, 0.045), (1.08, 0.055, 0.042)]]
tail = lambda n, soft=True: [limb(*ends(evened(q, n, closed=False), soft)) for q in STREAMS]
SHAPE = [[-0.35, 0.08], [-0.385, -0.1], [-0.58, -0.24], [-0.73, -0.45], [-0.66, -0.47], [-0.5, -0.3], [-0.28, -0.2], [0.02, -0.205], [0.46, -0.125], [0.66, -0.24], [0.82, -0.56], [0.9, -0.52], [0.8, -0.22], [0.76, -0.06], [0.93, -0.16], [0.95, 0.1], [0.68, 0.18], [0.22, 0.15], [0.09, 0.2], [-0.02, 0.48], [-0.16, 0.66], [-0.34, 0.57], [-0.57, 0.39], [-0.47, 0.27], [-0.31, 0.34]]  # the whole of it, from twelve metres on
SHADE = [[-0.35, 0.0], [-0.65, -0.37], [0.0, -0.21], [0.87, -0.49], [0.74, 0.16], [0.0, 0.2], [-0.28, 0.61]]  # and from far away
