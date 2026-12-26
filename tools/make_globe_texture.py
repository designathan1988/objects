"""The printed map of the school globe: two square pictures, each half of the Earth (180 by 180 degrees, equirectangular): sea with its shallows, lands with their deserts,
forests and ranges, lakes, rivers, parallels and meridians every 15 degrees, the equator, the tropics and the polar circles. No names, no borders.
Coasts, lakes and rivers: Natural Earth 1:110m (public domain, https://github.com/nvkelso/natural-earth-vector, naturalearthdata.com), kept in tools/data/globe_coasts.json.
Usage: python3 tools/make_globe_texture.py                         writes objects/textures/globe_{west,east}_colour.jpg and globe_{normal,orm}.jpg
       python3 tools/make_globe_texture.py --coasts <folder>       first takes the coasts afresh from ne_110m_land, _lakes and _rivers_lake_centerlines (.geojson)
A picture carries its own colours: its material has the colour #bcbcbc, which leaves them as they are. The west half goes from 150 E over the date line to 30 W."""
import json, os, sys
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT, COASTS = os.path.join(ROOT, "objects", "textures"), os.path.join(ROOT, "tools", "data", "globe_coasts.json")
N, S, SEAM = 1024, 3, -30  # points across a picture, how much finer it is drawn, where the first half ends
W, H = 2 * N * S, N * S
colour = lambda t: np.array([int(t[k:k + 2], 16) for k in (0, 2, 4)], float)


def coasts(folder):
    out, inner = {}, []
    for key, name in (("land", "ne_110m_land"), ("lakes", "ne_110m_lakes"), ("rivers", "ne_110m_rivers_lake_centerlines")):
        lines = []
        for f in json.load(open(os.path.join(folder, name + ".geojson"), encoding="utf8"))["features"]:
            g = f["geometry"]
            c = g["coordinates"]
            lines += {"Polygon": lambda: c[:1], "MultiPolygon": lambda: [p[0] for p in c], "LineString": lambda: [c], "MultiLineString": lambda: c}[g["type"]]()
            if key == "land":  # an opening in the land: the Caspian Sea
                inner += {"Polygon": lambda: c[1:], "MultiPolygon": lambda: [r for p in c for r in p[1:]]}[g["type"]]()
        out[key] = [[[round(x, 2), round(y, 2)] for x, y, *_ in line] for line in lines]
    out["seas"] = [[[round(x, 2), round(y, 2)] for x, y, *_ in line] for line in inner]
    os.makedirs(os.path.dirname(COASTS), exist_ok=True)
    json.dump(dict(source="Natural Earth 1:110m, public domain, https://github.com/nvkelso/natural-earth-vector", **out), open(COASTS, "w"), separators=(",", ":"))


def rounded(line, times=2, ring=True):
    """Chaikin: each corner cut twice, so that a coast bends and does not break."""
    p = np.array(line, float)
    if ring and np.allclose(p[0], p[-1]):
        p = p[:-1]
    for _ in range(times):
        q = np.roll(p, -1, 0) if ring else p[1:]
        a = p if ring else p[:-1]
        far = np.abs(q - a).max(1, keepdims=True) > 40  # the edge of the map itself stays straight
        p = np.stack([np.where(far, a, a * 0.75 + q * 0.25), np.where(far, q, a * 0.25 + q * 0.75)], 1).reshape(-1, 2)
    return p


# longitude to a place in the picture: it starts 180 degrees west of the seam
px = lambda p: [(((x - SEAM - 180) / 360) * W, (90 - y) / 180 * H) for x, y in p]


def shore(line):
    """The coast without what is no coast: where the map cuts Antarctica at the date line and at the pole."""
    p, out, now = np.array(line, float), [], []
    edge = lambda a, b: (abs(a[0]) > 179.9 and abs(b[0]) > 179.9) or (a[1] < -89 or b[1] < -89)
    for a, b in zip(p[:-1], p[1:]):
        if edge(a, b):
            out, now = out + [now], []
        else:
            now = (now or [a]) + [b]
    return [q for q in out + [now] if len(q) > 1]


def drawn(lines, wide=None, ring=True):
    im = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(im)
    for line in lines:
        p = rounded(line, ring=ring)
        for turn in (-360, 0, 360, 720):
            q = px(p + [turn, 0])
            if max(a for a, _ in q) > 0 and min(a for a, _ in q) < W:
                d.polygon(q, fill=255) if wide is None else d.line(q, fill=255, width=wide)
    return im


def soft(im, r):
    """Blurred round the whole Earth, so that nothing shows where the picture begins."""
    a = np.asarray(im)
    m = min(W, int(r * 4) + 2)
    b = Image.fromarray(np.hstack([a[:, -m:], a, a[:, :m]])).filter(ImageFilter.GaussianBlur(r))
    return np.asarray(b, float)[:, m:-m] / 255


def noise(seed, *sizes):
    rng, out = np.random.default_rng(seed), np.zeros((H, W))
    for k, s in enumerate(sizes):
        a = np.float32(rng.random((s, 2 * s)))
        out += np.asarray(Image.fromarray(np.hstack([a[:, -4:], a, a[:, :4]])).resize((W + 8 * W // (2 * s), H), Image.BICUBIC))[:, 4 * W // (2 * s):][:, :W] / 2 ** k
    return (out - out.mean()) / out.std()


def main():
    data = json.load(open(COASTS))
    lakes, rivers = drawn(data["lakes"]), drawn(data["rivers"], 4, False)
    land_ = ImageChops.subtract(drawn(data["land"]), drawn(data["seas"]))
    land, near = np.asarray(land_, float)[..., None] / 255, soft(land_, 26)[..., None]
    lat, lon = 90 - (np.arange(H) + 0.5) / H * 180, (np.arange(W) + 0.5) / W * 360 + SEAM + 180
    lon = (lon + 180) % 360 - 180
    LA, LO = lat[:, None], lon[None, :]
    n1, n2 = noise(3, 12, 30, 70), noise(9, 40, 110, 260)
    even = np.clip((np.cos(np.radians(LA)) - 0.25) / 0.45, 0, 1)  # near a pole the picture is drawn together: spots would become rays
    n1, n2 = n1 * even, n2 * even
    spot = lambda la, lo, a, b, turn=0: np.exp(-(((LA - la) * np.cos(np.radians(turn)) - (LO - lo) * np.sin(np.radians(turn))) / a) ** 2 - (((LO - lo) * np.cos(np.radians(turn)) + (LA - la) * np.sin(np.radians(turn))) / b) ** 2)
    # the sea: deep blue, lighter towards the poles, pale along the coasts
    c = colour("3f7fa6") + (colour("6aa3bd") - colour("3f7fa6")) * (np.abs(LA) / 90)[..., None] ** 2 + n1[..., None] * 2.0
    c = c + (colour("a9d3dc") - c) * np.clip(near * 1.7, 0, 0.85)
    # the land by its climate
    L = np.abs(LA + 3 * n1) * np.ones((1, W))
    g = np.stack([np.interp(L, (0, 12, 24, 36, 50, 60, 70, 80), [colour(q)[k] for q in ("5f9a55", "7fae5e", "b9bd74", "a9bd78", "8fb273", "7fa078", "a9ab90", "d9dcd6")]) for k in range(3)], 2)
    dry = sum(q * s for q, s in ((spot(23, 5, 8.5, 26), 1.3), (spot(22, 27, 8, 14), 1.0), (spot(23, 48, 9, 11, -30), 1.2), (spot(32, 58, 6, 10), 0.9), (spot(42, 62, 5, 10), 0.8), (spot(41, 88, 5, 14), 1.1), (spot(43, 106, 4, 9), 0.9), (spot(27, 71, 5, 5), 0.6),
                                 (spot(-25, 130, 7, 13), 1.2), (spot(-23, 20, 6, 6), 0.8), (spot(35, -113, 7, 7), 0.8), (spot(28, -105, 6, 4), 0.6), (spot(-23, -69, 9, 2.5), 0.9), (spot(-44, -69, 8, 3), 0.7), (spot(8, 46, 5, 5), 0.6)))
    g = g + (colour("e3c98a") - g) * np.clip(dry * (1 + 0.12 * n2), 0, 1)[..., None]
    high = sum(q * s for q, s in ((spot(33, 88, 5, 13), 1.2), (spot(37, 73, 3, 5), 0.9), (spot(50, 92, 2.5, 9, 0), 0.6), (spot(42.5, 78, 1.5, 7), 0.6), (spot(-10, -75.3, 9, 1.8, 27), 1.0), (spot(-29, -69.6, 12, 1.6), 1.0), (spot(3, -75.7, 6, 1.6, -18), 0.8),
                                  (spot(44, -110, 9, 3.5, 24), 0.9), (spot(57, -126, 9, 3, 40), 0.8), (spot(62.5, -150, 1.8, 7), 0.8), (spot(46.4, 10, 1.0, 5), 0.8), (spot(9, 39, 4, 2.5), 0.7), (spot(42.6, 44, 1, 5, -12), 0.7), (spot(61, 59, 8, 1.2), 0.6), (spot(64.5, 13.5, 5, 1.6, -40), 0.6),
                                  (spot(-28, 28.8, 3, 1.5), 0.5), (spot(-5, 141, 1.2, 6, -14), 0.6), (spot(64, 140, 4, 9), 0.6), (spot(32, -5, 1.2, 5, 20), 0.6), (spot(33, 47, 5, 1.6, 45), 0.6)))
    g = g + (colour("a9794f") - g) * np.clip(high * (0.85 + 0.22 * n2), 0, 0.9)[..., None]
    g = g * (1 + 0.025 * n2[..., None])
    ice = np.clip(sum((spot(74, -41, 9, 17), spot(66, -45, 5, 7))) * 2.4 + (LA < -60) * 2.0 + np.clip((np.abs(LA) - 79) / 4, 0, 1), 0, 1)[..., None]
    g = g + (colour("f3f5f2") - g) * ice
    c = c + (g - c) * land
    # lakes and rivers, the line of the coast
    water = np.maximum(soft(lakes, 1.2), soft(rivers, 1.0) * 0.8)[..., None] * land
    c = c + (colour("5b97b5") - c) * water
    coast = soft(drawn([q for line in data["land"] + data["seas"] for q in shore(line)], 5, False), 1.0)[..., None]
    c = c + (colour("3b5a63") - c) * coast * 0.75
    # the net of degrees
    net = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(net)
    for q in range(-180, 181, 15):
        x = ((q - SEAM - 180) % 360) / 360 * W
        for turn in (0, W):
            d.line([(x + turn, H * 10 / 180), (x + turn, H * 170 / 180)], fill=120, width=4)
    for q in range(-75, 90, 15):
        d.line([(0, (90 - q) / 180 * H), (W, (90 - q) / 180 * H)], fill=230 if q == 0 else 120, width=7 if q == 0 else 4)
    for q in (23.44, -23.44, 66.56, -66.56):
        for x in range(0, W, 48):
            d.line([(x, (90 - q) / 180 * H), (x + 26, (90 - q) / 180 * H)], fill=200, width=5)
    c = c + (colour("f7f1dc") - c) * (soft(net, 0.8)[..., None] * 0.62)
    im = Image.fromarray(np.uint8(np.clip(c, 0, 255))).resize((2 * N, N), Image.LANCZOS)
    for k, name in enumerate(("west", "east")):
        im.crop((k * N, 0, k * N + N, N)).save(os.path.join(OUT, f"globe_{name}_colour.jpg"), quality=92, subsampling=0, optimize=True)
    # printed paper under varnish: flat and even
    for name, q in (("normal", (128, 128, 255)), ("orm", (255, 128, 0))):
        Image.new("RGB", (16, 16), q).save(os.path.join(OUT, f"globe_{name}.jpg"), quality=95)
    print("globe_west, globe_east", N, "x", N)


if __name__ == "__main__":
    if "--coasts" in sys.argv:
        coasts(sys.argv[sys.argv.index("--coasts") + 1])
    main()
