"""The one loose pillow of every bed and seat: a body full almost to its edge, in a case whose sides are drawn in between its corners."""
from parts import *


def pillow(w, d, t, at, m, lean, yaw=0, roll=0, **k):
    """at: its very middle; lean: how far its upper edge is raised, 0 lying and 90 upright; what fills it has slid a little towards its lower edge."""
    down, turn = 0.007, [yaw, roll]
    body = puff(f"({w}) * 0.985", t, f"({d}) * 0.985", [at[0], v(at[1], f"-({t}) / 2 - {down} * sin({lean})"), v(at[2], f"{down} * cos({lean})")], m, MID, turn=[lean, *turn], round=f"({t}) * 0.38", crown=f"({t}) * 0.34", **k)
    case = []
    for x0, y0, x1, y1 in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1)):
        for q in (0.025, 0.28, 0.72, 0.975):
            x, y, drawn = (x0 + (x1 - x0) * q) / 2, (y0 + (y1 - y0) * q) / 2, 1 - 0.28 * q * (1 - q)
            x, y = (x * drawn, y) if x0 == x1 else (x, y * drawn)
            case.append([f"({w}) * {x:.4g}", f"({d}) * {y:.4g}"])
    return [body, prism(0.01, case, at, m, NEAR, turn=[f"({lean}) - 90", *turn], **k)]


def propped(w, d, t, x, y, z, m, lean, yaw=0, **k):
    """A pillow that leans back: its lower edge rests at (y, z)."""
    return pillow(w, d, t, [x, v(y, f"({d}) / 2 * sin({lean}) - 0.012"), v(z, f"-({d}) / 2 * cos({lean})")], m, lean, yaw, **k)
