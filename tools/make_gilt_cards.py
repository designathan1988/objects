"""Draws the carved ornament of a theatre box as it is seen from in front, from the very bodies of tools/families/public_ornament.py and public_stage.py, into objects/textures for `card`, for the medium view:
card_gilt_scroll.png (the right half of the running scroll), card_gilt_medal.png (the frame of the medallion, its field left open), card_gilt_lamp.png and card_gilt_flames.png (the bracket over a post, and its
flames alone), card_gilt_lamp_half.png and card_gilt_flames_half.png (its right half, for the ends), card_gilt_post.png and card_gilt_post_half.png (what hangs down a post, its head and foot), card_gilt_star.png and card_gilt_drop.png (the shell on the hanging of the royal box, the leaves down its pilasters). Grey: the material
gives the colour. Each shape is a little fuller than the body, so that it holds when it is small. Usage: python3 tools/make_gilt_cards.py"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.dirname(HERE), os.path.join(HERE, "families")]
import recipe as R
import public_ornament as O
import public_stage as S

OUT = os.path.join(os.path.dirname(HERE), "objects", "textures")
NAMES = dict(d=2.2, w=5.3, lift=0.6, arc=40, bw=1.9, st=20, arc_=40, tt=0, bq=1.9, rise=2.5, nn=1, ts_=1, ry_=0, r0=8.0)
FINE, DENSE = 3, 640  # points drawn for one kept, points to a metre
LIGHT = np.array([-0.35, 0.62, 0.7]) / np.linalg.norm([-0.35, 0.62, 0.7])
plain = lambda q: R.value(q, NAMES) if isinstance(q, str) else [plain(w) for w in q] if isinstance(q, (list, tuple)) else q


def faces(p, turned=False):
    """The small faces of a part that look to the front: (four or more corners, how light). `turned`: with the turn the part has."""
    m = np.eye(3)
    if turned and p.get("turn"):
        for axis, deg in enumerate(p["turn"]):
            m = np.array(S.about(axis, deg)) @ m
    p = {**p, **{a: plain(p[a]) for a in ("at", "path", "points", "size") if a in p}, "part": 0}
    at, out = np.array(p["at"], float), []

    def add(corners):
        c = np.array(corners, float) @ m.T
        n = np.cross(c[2] - c[0], c[-1] - c[1])
        n = n / (np.linalg.norm(n) or 1)
        if abs(n[2]) > 1e-3:
            n = n * np.sign(n[2])
            out.append((c + at, 0.62 + 0.62 * max(0, float(n @ LIGHT)) + 0.3 * max(0, float(n @ LIGHT)) ** 8))
    if p["shape"] == "skin":
        n, rows = R.skinned(p, 0)
        net = [[R.on_skin(p, row, 2 * math.pi * k / n) for k in range(n)] for row in rows]
        for a, b in zip(net, net[1:]):
            for k in range(n):
                add([a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]])
        add(net[-1])
    elif p["shape"] == "shell":
        n = int(p["across"])
        rows = [p["path"][k:k + n] for k in range(0, len(p["path"]), n)]
        for a, b in zip(rows, rows[1:]):
            for k in range(n - 1):
                add([a[k], a[k + 1], b[k + 1], b[k]])
    elif p["shape"] == "tube" and abs(p["path"][0][2] - p["path"][-1][2]) < 1e-6 and max(q[1] for q in p["path"]) > 0.05:  # a ring that lies on the wall: outside, crown, inside
        mid = np.mean(p["path"][:-1], 0)
        for a, b in zip(p["path"], p["path"][1:]):
            ring = [[mid + (np.array(q) - mid) * (1 + w) + [0, 0, z] for w, z in ((-0.16, 0), (-0.06, 0.012), (0.07, 0.012), (0.16, 0))] for q in (a, b)]
            for k in range(3):
                add([ring[0][k], ring[0][k + 1], ring[1][k + 1], ring[1][k]])
    elif p["shape"] == "tube":  # a moulding mitred round a post: its front face
        half, z = max(q[0] for q in p["path"]), max(q[2] for q in p["path"])
        left = min(q[0] for q in p["path"])
        for (a, y), (b, h) in zip(p["points"][1:], p["points"][2:]):
            x0, x1 = (-half - a, -half - b) if left < -0.01 else (0, 0)
            add([[x0, y, z + a], [half + a, y, z + a], [half + b, h + 1e-4, z + b], [x1, h + 1e-4, z + b]])
    elif p["shape"] == "prism" and turned:
        add([[x, y, p["size"][0] / 2] for x, y in p["points"]])
    elif p["shape"] == "prism" and p.get("turn"):  # the foot of a post, told from its side
        ys, wide = [q[1] for q in p["points"]], p["size"][0] / 2
        add([[-wide, min(ys), 0.05], [wide, min(ys), 0.05], [wide, max(ys), 0.05], [-wide, max(ys), 0.05]])
    return out


def draw(name, parts, x0, x1, y0, y1, fuller=0.01, which=None, field=None):
    """The picture of what lies between x0 and x1, y0 and y1, every shape fuller by so many metres."""
    wide, high = round((x1 - x0) * DENSE), round((y1 - y0) * DENSE)
    tone, mask = Image.new("L", (wide * FINE, high * FINE), 0), Image.new("L", (wide * FINE, high * FINE), 0)
    d, e = ImageDraw.Draw(tone), ImageDraw.Draw(mask)
    todo = [f for p in O.flat_list(parts) if p["levels"] == [0, 0] and (which or (lambda m: m == "gilt"))(p["material"]) for f in faces(p)]
    assert todo, name
    for corners, light in sorted(todo, key=lambda f: f[0][:, 2].mean()):
        flat = [((x - x0) * DENSE * FINE, (y1 - y) * DENSE * FINE) for x, y, _ in corners]
        d.polygon(flat, fill=int(min(255, 188 * light)))
        e.polygon(flat, fill=255)
    a, g = np.asarray(mask.resize((wide, high), Image.LANCZOS), float) / 255, np.asarray(tone.resize((wide, high), Image.LANCZOS), float)
    def blur(q, r):
        k = np.exp(-(np.arange(-math.ceil(3 * r), math.ceil(3 * r) + 1) / r) ** 2 / 2)
        for axis in (0, 1):
            q = np.apply_along_axis(lambda line: np.convolve(np.pad(line, len(k) // 2), k / k.sum(), "valid"), axis, q)
        return q
    r = fuller * DENSE
    grown = np.clip((blur(a, r * 0.7) - 0.16) * 6, 0, 1)
    near = blur(g, r) / np.maximum(blur(a, r), 1e-3)  # beyond the body its own tone goes on
    g = np.where(a > 0.6, g / np.maximum(a, 0.6), near)
    alpha = np.maximum(a, grown)
    if field:  # an oval left open
        yy, xx = np.mgrid[0:high, 0:wide]
        alpha = np.where(((x0 + xx / DENSE - field[0]) / field[2]) ** 2 + ((y1 - yy / DENSE - field[1]) / field[3]) ** 2 < 1, 0, alpha)
    Image.fromarray(np.dstack([np.uint8(np.clip(g, 0, 255))] * 3 + [np.uint8(alpha * 255)])).save(os.path.join(OUT, f"card_{name}.png"), optimize=True)


if __name__ == "__main__":
    flame = lambda m: m == "bulb_flame"
    draw("gilt_scroll", O.scroll(0), *S.CARD_SCROLL)
    draw("gilt_medal", O.cartouche(0), *S.CARD_MEDAL, field=(0, -0.012, 0.08, 0.103))
    draw("gilt_lamp", S.lamp, *S.CARD_LAMP)
    draw("gilt_flames", S.lamp, *S.CARD_LAMP, fuller=0.012, which=flame)
    draw("gilt_lamp_half", S.half_lamp(1), 0, *S.CARD_LAMP[1:])
    draw("gilt_flames_half", S.half_lamp(1), 0, *S.CARD_LAMP[1:], fuller=0.012, which=flame)
    draw("gilt_star", [{**q, "at": [0, 0, 0]} for q in O.flat_list(S.STAR)], *S.CARD_STAR)
    draw("gilt_drop", S.DROP, *S.CARD_DROP)
    top = plain(S.HEAD)
    draw("gilt_post", S.post, *S.CARD_POST, 0.88, top, 0.007)
    draw("gilt_post_half", S.half_post(1), 0, S.CARD_POST[1], 0.88, top, 0.007)
