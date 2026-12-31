"""Single leaves, twigs, petals and flowers cut out of photographs (Poly Haven and ambientCG, CC0; tools/fetch_plants.py), without their colour: what make_leaves.py and make_plants.py set together into their pictures.
`one(kind, chance)` gives a leaf standing on its foot: its light (1 is the mean) and its cover."""
import glob, os
import numpy as np
from PIL import Image
from scipy import ndimage as nd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEPT = os.path.join(ROOT, "sheets", "work", "scans")
G2 = "grass_medium_02"
PE, SE, S1, S2, S4, AN, CA, PA, GA, UR, EM, L10, L14, L19, L23, FIR, PINE, FE = "periwinkle_plant", "searsia_lucida", "shrub_01", "shrub_02", "shrub_04", "anthurium_botany_01", "calathea_orbifolia_01", "pachira_aquatica_01", "flower_gazania", "flower_ursinia", "flower_empodium", "leafset010", "leafset014", "leafset019", "leafset023", "fir_tree_01", "pine_tree_01", "fern_02"
# where they lie in the pictures (shares: x0, y0, x1, y1) and how far each is turned to stand on its foot (degrees, anticlockwise)
PIECES = {
    "ovate": [(PE, .31, .78, .62, .98, 62), (PE, .61, .78, .89, .98, 58), (S1, .205, .40, .475, .75, -14), (S1, .71, .435, .925, .735, 12)],
    "small": [(SE, .05, .07, .20, .22, -50), (SE, .28, .13, .455, .24, -115), (SE, .50, .02, .60, .21, -168), (SE, .03, .20, .18, .40, -30), (SE, .18, .22, .335, .405, -32), (SE, .36, .22, .505, .40, -133), (S4, .53, .07, .625, .345, 6), (S4, .60, .38, .71, .59, -16), (S4, .235, .64, .33, .92, -4), (S4, .375, .69, .485, .93, -12), (S4, .54, .68, .655, .89, -14)],
    "lance": [(S2, .185, .29, .31, .85, 0), (S2, .51, .31, .63, .86, 0), (S2, .68, .41, .80, .84, -11), (S2, .82, .36, .95, .83, -11)],
    "large": [(AN, .03, .05, .46, .23, 98), (AN, .48, .02, 1.0, .24, 88), (AN, .22, .31, .65, .50, 97), (AN, .01, .48, .69, .73, -96), (AN, .77, .42, .96, .96, -8), (AN, .04, .72, .72, .98, 86)],
    "round": [(CA, .035, .03, .42, .47, 0), (CA, .455, .01, .88, .44, 0), (CA, .035, .51, .42, .95, 0), (CA, .455, .51, .88, .95, 0)],
    "palmate": [(PA, .03, .03, .46, .54, 0), (PA, .49, .03, .89, .46, 0), (PA, .01, .45, .46, .99, 0)],
    "lobed": [(GA, .02, .31, .555, .60, 67), (GA, .27, .51, .75, .69, -82), (GA, .60, .07, .93, .28, 248)],
    "petal": [(GA, .02, .08, .175, .18, 240), (GA, .20, .19, .34, .30, -46), (GA, .56, .05, .72, .14, 252), (GA, .70, .24, .86, .335, 242), (GA, .89, .19, .985, .35, -28)],
    "blade": [(G2, .01, .02, .13, .97, 0), (G2, .13, .15, .30, .98, 0), (G2, .62, .15, .80, .90, 0), (G2, .86, .02, .99, 1.0, 0)],
    "five": [(PE, .28, .24, .53, .49, 0), (PE, .785, .59, .965, .775, 0)],
    "ray": [(GA, .015, .655, .34, .985, 0), (UR, .47, .225, .78, .485, 0)],
    "maple": [(L10, .56, .03, .91, .47, 0), (L10, .055, .03, .48, .475, 12), (L10, .59, .485, .912, .985, 5), (L10, .06, .485, .45, .995, 2)],
    "serrate": [(L14, .378, .015, .63, .475, 0), (L14, .72, .035, .95, .47, 0), (L14, .045, .04, .27, .512, 0), (L14, .395, .515, .645, .975, 0), (L14, .712, .52, .945, .975, 0), (L14, .05, .53, .31, .97, 0)],
    "heart": [(L23, .515, .01, .999, .33, 90), (L23, .015, .02, .48, .30, 90), (L23, .025, .35, .485, .655, 90), (L23, .505, .36, .999, .65, 90), (L23, .005, .68, .495, .985, 90), (L23, .545, .69, .985, .975, 90)],
    "cedar": [(L19, .275, .05, .72, .28, -90), (L19, .065, .30, .91, .62, -90), (L19, .03, .63, .94, .985, -90)],
    "fir": [(FIR, .649, .037, .94, .372, 0), (FIR, .209, .044, .432, .314, 0), (FIR, .303, .40, .64, .775, 0), (FIR, .632, .449, .96, .833, 0)],
    "firtip": [(FIR, .536, .096, .592, .231, 0)],
    "pinetwig": [(PINE, .03, .035, .245, .445, 0), (PINE, .648, .339, .939, .521, 80)],
    "frond": [(FE, .085, .10, .235, .955, 0), (FE, .315, .015, .455, .77, 0), (FE, .515, .50, .645, .97, 0), (FE, .705, .10, .84, .90, 0)],
    "six": [(EM, .57, .51, .755, .70, 0), (EM, .57, .745, .75, .94, 0)],
}
NEEDLED = {"cedar", "fir", "firtip", "pinetwig", "palmate", "frond"}  # too fine to be opened: what touches the largest body belongs to it
WHOLE = {"five", "ray", "six"}  # flowers: seen from the front, their middle is their place
kept = {}


def piece(kind, k):
    if (kind, k) in kept:
        return kept[kind, k]
    name, x0, y0, x1, y1, turn = PIECES[kind][k]
    folder = os.path.join(KEPT, "plant_" + name)
    c = np.asarray(Image.open(sorted(glob.glob(folder + "/colour.*"))[0]).convert("RGB"), np.float32) / 255
    a = np.asarray(Image.open(glob.glob(folder + "/alpha.*")[0]).convert("L").resize(c.shape[1::-1]), np.float32) / 255
    h, w = a.shape
    cut = np.s_[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]
    light, a = (np.where(c[cut] <= 0.04045, c[cut] / 12.92, ((c[cut] + 0.055) / 1.055) ** 2.4) @ np.float32([0.25, 0.6, 0.15])), a[cut]
    body = a > 0.4 if kind in NEEDLED - {"palmate"} else nd.binary_opening(a > 0.4, iterations=1 if kind in ("petal", "small", "palmate", "blade", "maple", "serrate", "heart") else 7 if kind == "lance" else 3)  # stalks of the neighbours and threads of the scan fall away
    mark, n = nd.label(nd.binary_dilation(body, iterations=9 if kind == "palmate" else 4) if kind in NEEDLED else body)
    if n > 1:
        size = nd.sum(body, mark, range(1, n + 1))
        body = body & (mark == 1 + int(np.argmax(size)))
    a = np.where(nd.binary_dilation(body, iterations=2), a, 0)
    if kind not in NEEDLED or kind == "palmate":
        a = np.minimum(a, nd.minimum_filter(a, 3))
    mean = light[a > 0.5].mean()
    light = np.clip(light / mean, 0, 3)
    near = nd.distance_transform_edt(a < 0.5, return_distances=False, return_indices=True)
    light = light[near[0], near[1]]
    im = [Image.fromarray(np.float32(q)).rotate(turn, Image.BICUBIC, expand=True) for q in (light, a)]
    ys, xs = np.nonzero(np.asarray(im[1]) > 0.3)
    box = (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)
    kept[kind, k] = [np.asarray(q.crop(box), np.float32) for q in im]
    return kept[kind, k]


def one(kind, chance, high, wide, turn, bend=0.0, which=None):
    """A leaf `high` and `wide` pixels large, turned `turn` degrees to the right about its foot: light, cover, and where its foot lies in them."""
    light, cover = piece(kind, int(chance.integers(len(PIECES[kind]))) if which is None else which)
    high, wide = max(3, int(high)), max(2, int(wide))
    flip = chance.random() < 0.5
    small = [np.asarray(Image.fromarray(q[:, ::-1] if flip else q).resize((wide, high), Image.LANCZOS if high < q.shape[0] else Image.BICUBIC), np.float32) for q in (light, cover)]
    if abs(bend) > 0.01:
        t = 1 - np.arange(high) / high
        move, pad = bend * high * t ** 2, int(abs(bend) * high) + 2
        yy, xx = np.mgrid[0:high, 0:wide + 2 * pad]
        small = [nd.map_coordinates(np.pad(q, ((0, 0), (pad, pad)), mode="edge" if j == 0 else "constant"), [yy, xx - move[:, None]], order=1, mode="nearest" if j == 0 else "constant") for j, q in enumerate(small)]
        wide += 2 * pad
    side = 2 * int(np.hypot(high, wide)) + 6 if kind not in WHOLE else int(np.hypot(high, wide)) + 6
    out = []
    for j, q in enumerate(small):
        im = Image.fromarray(np.full((side, side), 1.0 if j == 0 else 0.0, np.float32))
        im.paste(Image.fromarray(np.float32(q)), (side // 2 - wide // 2, side // 2 - high if kind not in WHOLE else side // 2 - high // 2))
        out.append(np.asarray(im.rotate(-turn, Image.BILINEAR), np.float32))
    ys, xs = np.nonzero(out[1] > 0.02)
    if not len(ys):
        return None
    cut = np.s_[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return out[0][cut], np.clip(out[1][cut], 0, 1), (side // 2 - xs.min(), side // 2 - ys.min())


def slim(kind, which):
    """How wide it is for its height."""
    light, _ = piece(kind, which)
    return light.shape[1] / light.shape[0]


def sheet(path):
    """Every piece upright, to see that each stands on its foot."""
    rows = [Image.new("L", (12 * 150, 170), 60) for _ in PIECES]
    for row, kind in zip(rows, PIECES):
        for k in range(len(PIECES[kind])):
            l, a = piece(kind, k)
            im, m = Image.fromarray(np.uint8(np.clip(l * 110, 0, 255))), Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255))
            f = min(146 / im.width, 166 / im.height)
            size = (max(1, int(im.width * f)), max(1, int(im.height * f)))
            row.paste(im.resize(size), (k * 150 + 2, 168 - size[1]), m.resize(size))
    out = Image.new("L", (12 * 150, 170 * len(rows)))
    [out.paste(r, (0, 170 * j)) for j, r in enumerate(rows)]
    out.save(path)


if __name__ == "__main__":
    import sys
    sheet(sys.argv[1])
