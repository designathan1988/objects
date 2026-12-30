"""Reads a photograph in metres: from points picked on it and where they lie on the object, it finds the camera and the sizes that are not known (least squares, scipy). What is left between the two is the error of proportion.
Usage: python3 tools/measure.py id[:n] ...     reads reference/sheets/<id>.json and writes back `camera`, `sizes` and `error` of its n-th view; tools/look.py then draws the object from the very place the photographer stood.
A sheet: {"must": [what makes it what it is, in words], "views": [{"photo": "1.jpg", "form": {values of the recipe that this photograph shows}, "eye": 1.6, "free": {"w": 7, ...}, "points": {"name": [["x", "y", "z"], [u, v]]}}]}
Points are sums of the free sizes, in metres, as in a recipe. `eye`: how high the camera stood, where one can tell: it sets the scale; or give a size in `known`."""
import json, os, sys
import numpy as np
from PIL import Image
from scipy.optimize import least_squares
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHEETS, REFS = os.path.join(ROOT, "reference", "sheets"), os.path.join(ROOT, "sheets", "work", "refs")


def looks(position, yaw, pitch, roll):
    cy, sy, cp, sp, cr, sr = *(f(a) for a in (yaw, pitch) for f in (np.cos, np.sin)), np.cos(roll), np.sin(roll)
    back = np.array([sy * cp, sp, cy * cp])  # from what is looked at to the eye
    right = np.array([cy, 0, -sy])
    up = np.cross(back, right)
    return right * cr + up * sr, up * cr - right * sr, back


def seen(points, cam, size):
    position, f = cam[:3], cam[6]
    r, u, b = looks(position, *cam[3:6])
    d = points - position
    x, y, z = d @ r, d @ u, -(d @ b)
    z = np.maximum(z, 0.05)
    return np.stack([size[0] / 2 + f * size[0] * x / z, size[1] / 2 - f * size[0] * y / z], 1)


def solve(view, size):
    names, start = list(view.get("free", {})), np.array(list(view.get("free", {}).values()), float)
    said = [compile(e, "point", "eval") for p, _ in view["points"].values() for e in map(str, p)]
    at = np.array([uv for _, uv in view["points"].values()], float)
    place = lambda sizes: np.array([eval(e, {"__builtins__": {}}, dict(zip(names, sizes), **view.get("known", {}))) for e in said], float).reshape(-1, 3)

    def left(v):
        cam, sizes = v[:7], v[7:]
        out = [(seen(place(sizes), cam, size) - at).ravel() / size[0] * 100, (sizes / start - 1) * 0.15]
        if view.get("eye") is not None:
            out.append([(cam[1] - view["eye"]) * 4])
        return np.concatenate(out)
    best, mid = None, place(start).mean(0)
    for yaw in range(0, 360, 30):
        for f in (0.8, 1.4):
            far = np.ptp(place(start), 0).max() * f * 1.5
            y = np.radians(yaw)
            v0 = np.concatenate([[mid[0] + far * np.sin(y), view.get("eye", mid[1] + 1), mid[2] + far * np.cos(y), y, 0.0, 0.0, f], start])
            low = np.concatenate([[-np.inf] * 6, [0.45], start * 0.35])
            high = np.concatenate([[np.inf] * 6, [6.0], start * 2.8])
            try:
                got = least_squares(left, v0, bounds=(low, high), max_nfev=200, loss="soft_l1")
            except ValueError:
                continue
            if best is None or got.cost < best.cost:
                best = got
    cam, sizes = best.x[:7], best.x[7:]
    off = np.hypot(*(seen(place(sizes), cam, size) - at).T)
    return cam, dict(zip(names, sizes.round(3).tolist())), off


def main(args):
    for a in args:
        id, _, n = a.partition(":")
        path = os.path.join(SHEETS, id + ".json")
        sheet = json.load(open(path, encoding="utf8"))
        for k, view in enumerate(sheet["views"]):
            if "points" not in view or n and int(n) != k + 1:
                continue
            size = Image.open(os.path.join(REFS, id, view["photo"])).size
            cam, sizes, off = solve(view, size)
            r, u, b = looks(cam[:3], *cam[3:6])
            view["camera"] = dict(at=cam[:3].round(4).tolist(), to=(cam[:3] - b * 10).round(4).tolist(), up=u.round(5).tolist(), fov=round(float(np.degrees(2 * np.arctan(size[1] / size[0] / 2 / cam[6]))), 3), size=list(size))
            view["sizes"], view["error"] = sizes, dict(mean=round(float(off.mean() / size[0] * 100), 2), most=round(float(off.max() / size[0] * 100), 2))
            print(id, view["photo"], sizes, "error % of the picture's width", view["error"], {q: round(float(o), 1) for q, o in zip(view["points"], off)}, "eye at", view["camera"]["at"], "fov", view["camera"]["fov"])
        json.dump(sheet, open(path, "w", encoding="utf8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main(sys.argv[1:])
