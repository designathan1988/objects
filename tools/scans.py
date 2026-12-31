"""Photographed surfaces (photogrammetry, CC0) as they are: brings them from Poly Haven, keeps their true colours and their true scale, and writes their materials and licences.
Usage: python3 tools/scans.py [names]      reads tools/scans.json; without names: those whose pictures are missing. Then python3 tools/make_materials.py
One line of tools/scans.json:  "scan_ashlar": {"asset": "sandstone_blocks_05", "kind": "courses", "materials": [["castle_squared", "stone", null, 0.94, "masonry", ["Pedra", "Stone"], {...}]]}
  asset      its name at https://polyhaven.com/a/<asset>; its true size is asked there
  kind       how the shader lays it so that nothing repeats (addons/objects/shaders/surface.gdshaderinc): "hex" (render, concrete, rubble, earth: what has no courses), "courses" (stones or bricks between level joints:
             each course is moved by itself; where the joints lie is found here), "bond" (the picture is one kind of stone; the shader cuts and sets the stones), "plain" (as it is)
  turn       true: a quarter turn, for grain that must run along u
  even       0 to 1: how much its large light and dark places are taken out
  clean      share of the mean below which a spot is dirt, and is taken out
  crop       [left, top, side] in shares: only this square of it
  from       "ambientcg": from https://ambientcg.com/a/<asset> instead; `metres` says how much it shows
  birch      true: white paper bark, on which the pores and tears of the scan stay black, with the black scars of old boughs
  joints     [wide, high]: false joints scratched into plaster, in running bond
  materials  [name, finish, colour or null for the scan's own, roughness, family, [pt, en], more]
Nothing old or dirty is painted into a picture: that is the shader's work, from what the mesh knows of itself. `own` is the mean colour of the picture: the shader divides by it where a player wants another colour."""
import io, json, os, subprocess, sys, zipfile
import numpy as np
from PIL import Image, ImageFile
from scipy import ndimage as nd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT, BOOK = os.path.join(ROOT, "objects", "textures"), os.path.join(ROOT, "tools", "scans.json")
KEPT = os.path.join(ROOT, "sheets", "work", "scans")  # as they came; git does not keep them
SIDE = 1024  # the most the game takes
ImageFile.MAXBLOCK = 1 << 24
lin = lambda s: np.where(s <= 0.04045, s / 12.92, ((s + 0.055) / 1.055) ** 2.4)
srgb = lambda l: np.where(l <= 0.0031308, l * 12.92, 1.055 * np.clip(l, 0, None) ** (1 / 2.4) - 0.055)
soft = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
hexa = lambda rgb: "#" + "".join(f"{int(v * 255 + 0.5):02x}" for v in srgb(np.asarray(rgb)))


def get(url):
    return subprocess.run(["curl", "-sS", "-f", "-L", "-m", "60", "-A", "texture-import/1.0", url], capture_output=True, check=True).stdout


def scan(asset, res="1k", metres=None):
    """Its three pictures, and how many metres it shows. `metres`: it lies at ambientCG, which does not tell its size."""
    folder = os.path.join(KEPT, asset)
    os.makedirs(folder, exist_ok=True)
    note = os.path.join(folder, "info.json")
    if metres and not os.path.exists(note):
        pack = zipfile.ZipFile(io.BytesIO(get(f"https://ambientcg.com/get?file={asset}_1K-JPG.zip")))
        one = lambda end: pack.read(next(n for n in pack.namelist() if n.endswith(f"_{end}.jpg")))
        grey = lambda end: np.asarray(Image.open(io.BytesIO(one(end))).convert("L"))
        open(os.path.join(folder, "colour.jpg"), "wb").write(one("Color")), open(os.path.join(folder, "normal.jpg"), "wb").write(one("NormalGL"))
        open_ = grey("AmbientOcclusion") if any(n.endswith("_AmbientOcclusion.jpg") for n in pack.namelist()) else 0 * grey("Roughness") + 255
        Image.fromarray(np.dstack([open_, grey("Roughness"), 0 * grey("Roughness")])).save(os.path.join(folder, "arm.jpg"), quality=95)
        json.dump(dict(metres=metres, holder="ambientCG.com"), open(note, "w"))
    if not os.path.exists(note):
        info, files = (json.loads(get(f"https://api.polyhaven.com/{k}/{asset}")) for k in ("info", "files"))
        for kind, name in (("Diffuse", "colour"), ("nor_gl", "normal"), ("arm", "arm")):
            open(os.path.join(folder, name + ".jpg"), "wb").write(get(files[kind][res]["jpg"]["url"]))
        json.dump(dict(metres=info["dimensions"][0] / 1000, holder=", ".join(info["authors"])), open(note, "w"))
    read = lambda n: np.asarray(Image.open(os.path.join(folder, n + ".jpg")).convert("RGB"), np.float32) / 255
    return lin(read("colour")), read("normal") * 2 - 1, read("arm"), json.load(open(note))


def bed_joints(arm, normal, least):
    """Where the level joints of a coursed wall lie, as shares of its height from its lower edge: the rows that are darkest in the hollows and lean most."""
    row = -nd.gaussian_filter1d(arm[..., 0].mean(1), 2, mode="wrap") + 0.5 * nd.gaussian_filter1d(np.abs(normal[..., 1]).mean(1), 2, mode="wrap")
    row = row - nd.uniform_filter1d(row, int(len(row) * 0.2), mode="wrap")
    n, found = len(row), []
    for i in np.argsort(-row):
        if row[i] < 0.35 * row.max():
            break
        if all(min(abs(i - j), n - abs(i - j)) > least * n for j in found):
            found.append(int(i))
    beds = sorted(round(1 - (i + 0.5) / n, 4) for i in found)
    while len(beds) > 16:  # the shader holds sixteen: thin courses go two by two
        beds = beds[::2]
    return beds


def make(name, line):
    c, n, arm, info = scan(line["asset"], metres=line.get("metres"))
    if line.get("turn"):  # x of the normal becomes y
        c, arm, n = np.rot90(c), np.rot90(arm), np.rot90(n)
        n = np.dstack([-n[..., 1], n[..., 0], n[..., 2]])
    metres = info["metres"]
    if line.get("crop"):  # a square of it, where the rest shows something else
        x0, y0, side = (round(v * c.shape[0]) for v in line["crop"])
        c, n, arm, metres = c[y0:y0 + side, x0:x0 + side], n[y0:y0 + side, x0:x0 + side], arm[y0:y0 + side, x0:x0 + side], metres * line["crop"][2]
    if line.get("clean"):  # what lies on it, straw and dirt, is brought near to its own colour
        light = c.mean(-1, keepdims=True)
        c = np.where(light < line["clean"] * light.mean(), c.mean((0, 1)) * line["clean"] * np.maximum(light / (line["clean"] * light.mean()), 0.94), c)
    if line.get("even"):
        c = c * np.dstack([(c[..., k].mean() / nd.gaussian_filter(c[..., k], c.shape[0] / 8, mode="wrap")) ** line["even"] for k in range(3)])
    if line.get("birch"):
        g = c.mean(-1)
        g = g / nd.gaussian_filter(g, 40, mode="wrap")
        deep = np.clip(1.25 * soft(0.80 - g, 0.0, 0.34) + soft(0.72 - arm[..., 0], 0, 0.3), 0, 1)  # its pores and tears
        chance, scars = np.random.default_rng(8), np.zeros_like(g)
        y, x = np.mgrid[0:g.shape[0], 0:g.shape[1]] / g.shape[0]
        for k in range(9):  # the black brows over old boughs: broad across the trunk (v), low along it (u)
            u0, v0, a, b = chance.random(), chance.random(), chance.uniform(0.012, 0.030), chance.uniform(0.05, 0.11)
            du, dv = (x - u0 + 0.5) % 1 - 0.5, (y - v0 + 0.5) % 1 - 0.5
            scars = np.maximum(scars, 1 - soft(np.hypot((du + 1.6 * dv * dv / b) / a, dv / b) + 0.5 * (g - 1), 0.55, 1.1))
        dark = np.clip(np.maximum(deep, scars), 0, 1)[..., None]
        c = lin(np.array([0.875, 0.855, 0.82])) * (0.80 + 0.20 * np.clip(g, 0.4, 1.6))[..., None] * (1 - dark) + lin(np.array([0.17, 0.15, 0.14])) * dark
    if line.get("joints"):
        size = c.shape[0]
        nx, ny = max(1, round(metres / line["joints"][0])), 2 * max(1, round(metres / line["joints"][1] / 2))
        y, x = np.mgrid[0:size, 0:size] / size
        off = lambda v, k: np.abs((v * k + 0.5) % 1 - 0.5) * metres / k  # metres to the nearest joint
        waver = nd.gaussian_filter(np.random.default_rng(3).standard_normal((size, size)), 9, mode="wrap") * 0.03
        cut = np.maximum(1 - soft(off(y, ny) + waver, 0.002, 0.008), 1 - soft(off(x + (np.floor(y * ny) % 2) * 0.5 / nx, nx) + waver, 0.002, 0.008))
        c = c * (1 - 0.45 * cut)[..., None]
        gy, gx = np.gradient(nd.gaussian_filter(cut, 1.0, mode="wrap"))
        n = n + np.dstack([gx * 1.6, -gy * 1.6, 0 * gx])
        arm = np.dstack([arm[..., 0] * (1 - 0.4 * cut), arm[..., 1], arm[..., 2]])
    own = c.mean((0, 1))
    enc = lambda a: Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255 + 0.5)).resize((min(SIDE, a.shape[1]),) * 2, Image.LANCZOS)
    enc(srgb(c)).save(os.path.join(OUT, name + "_colour.jpg"), quality=88, optimize=True)
    enc(n / np.linalg.norm(n, axis=2, keepdims=True) * 0.5 + 0.5).save(os.path.join(OUT, name + "_normal.jpg"), quality=90, optimize=True)
    enc(np.dstack([arm[..., 0], np.clip(0.5 + (arm[..., 1] - arm[..., 1].mean()) * 0.8, 0.2, 0.8), arm[..., 2]])).save(os.path.join(OUT, name + "_orm.jpg"), quality=84, optimize=True)
    told = dict(tile_m=round(metres, 3), own=hexa(own), holder=info["holder"])
    if line.get("kind") == "courses":
        told["courses"] = bed_joints(arm, n, line.get("least", 0.07))
    return told


def main(args):
    book = json.load(open(BOOK, encoding="utf8"))
    for name in args or [n for n in book if not os.path.exists(os.path.join(OUT, n + "_colour.jpg"))]:
        book[name]["is"] = make(name, book[name])
        print(name, book[name]["is"], flush=True)
    open(BOOK, "w", encoding="utf8").write("{\n" + ",\n".join(f" {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" for k, v in book.items()) + "\n}\n")
    out = []
    for name, line in book.items():
        for id, finish, rgb, rough, family, label, more in line.get("materials", []):
            more, told = dict(more), line["is"]
            laid = {"kind": line.get("kind", "hex"), **({"courses": told["courses"]} if "courses" in told else {}), **more.pop("surface", {})}
            out.append([id, finish, rgb or told["own"], name, rough, more.pop("metal", 0), family, label, {"tile_m": told["tile_m"], "own": told["own"], "surface": laid, **more}])
    rows = ",\n ".join(json.dumps(r, ensure_ascii=False) for r in out)
    open(os.path.join(ROOT, "tools", "materials", "scans.json"), "w", encoding="utf8").write('{"materials": [\n ' + rows + "\n]}\n")


if __name__ == "__main__":
    main(sys.argv[1:])
