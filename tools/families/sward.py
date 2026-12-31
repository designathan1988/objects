"""A lawn that stands as thick as grass does: slices of the same fifteen thousand blades (tools/make_sward.py), one above the other. Two triangles a slice, whatever the size of the lawn."""
import math

from lib import *
from carving import num

SLICES = (0.16, 0.38, 0.62, 0.86)


def sward(wide, deep, at, tall, leaf="leaf", tip=None, when=None, oval=False, many=(2, 1), tufts=9, bare=False, rims=(28, 16), **k):
    """Grass over `wide` by `deep` metres about `at` (its foot), `tall` metres high. `many`: how often the four slices are used near and from the middle distance; `oval`: the lawn is an ellipse as large as that; `bare`: the slices alone, for many small pieces (`count`); `rims`: the most strips round the rim of an oval, near and middle."""
    out = []
    x, y, z = at
    ring = [(math.cos(a * math.pi / 8), math.sin(a * math.pi / 8)) for a in range(17)]
    for lv in (0, 1):
        n = many[lv]
        for j in range(n):
            for s, share in enumerate(SLICES):
                up = f"{y} + ({tall}) * {num(share + (0.11 if n > 1 and j else 0) - (0.055 if n > 1 else 0))}"
                shift = 0.37 * j
                place = lambda u, v: [f"({wide}) * {num(u / 2)} / 0.6 + {num(shift)}", f"({deep}) * {num(v / 2)} / 0.6 + {num(shift * 1.7)}"]
                spot = lambda u, v: [f"({wide}) * {num(u / 2)}", 0, f"({deep}) * {num(v / 2)}"]
                corners = [*[(c, s_) for c, s_ in reversed(ring)], *[(0, 0)] * 17] if oval else [(-1, 1), (1, 1), (-1, -1), (1, -1)]
                out.append(shell(17 if oval else 2, [spot(*c) for c in corners], 0.001, [x, up, z], tip if tip and share > 0.8 else leaf, (lv, lv), steps=1, picture=f"sward_{s + 1}", points=[place(*c) for c in corners], hide="back left right top bottom", when=when, **k))
    if bare:
        return out
    fw, fd = f"({wide})", f"({deep})"
    for lv in (0, 1):  # blades that lean over the rim, so that the slices are not seen from the side, and tufts that stand a little above the rest
        cw, most = (0.28 * 28 / rims[0], rims[0]) if lv == 0 else (0.45 * 16 / rims[1], rims[1])
        rim = f"clamp(round(2 * ({fw} + {fd}) / {cw * 0.72}), 8, {most * 4})"
        if oval:
            edge = dict(a_=f"360 * (i + 0.5) / n", bx=f"{fw} / 2 * cos(a_)", bz=f"{fd} / 2 * sin(a_)", yaw_=f"atan2({fd} * cos(a_), {fw} * sin(a_))")
            out.append(card_("lawn", leaf, f"3.1416 * ({fw} + {fd}) / 2 / n * 1.5", f"({tall}) * (0.95 + 0.3 * rand(i * 3))", rim.replace("2 * (", "1.57 * ("), edge, [f"{x} + bx * 0.985", y, f"{z} + bz * 0.985"], ["10 + 12 * rand(i * 3 + 1)", "yaw_", 0], (lv, lv), plain=True, when=when, **k))
        else:  # along each side two rows of the same strip, out of step
            for long, far, turn in ((fw, fd, 0), (fd, fw, 90)):
                for s in (1, -1):
                    for row in range(2 - lv):
                        lean, up, shift = 0.10 + 0.16 * row, f"({tall}) * {1.12 - 0.12 * row:.2f}", 0.5 * row + 0.23 * (s + 1)
                        foot, tip = f"{s} * ({far} / 2 - {0.010 + 0.012 * row:.3f})", f"{s} * ({far} / 2 - {0.010 + 0.012 * row:.3f} + ({tall}) * {lean:.2f})"
                        ends = [f"{e} * {long} / 2" for e in ((1, -1) if (s > 0) == (turn == 0) else (-1, 1))][::-1]
                        put = (lambda q, y_, o: [q, y_, o]) if turn == 0 else (lambda q, y_, o: [o, y_, q])
                        out.append(shell(2, [put(ends[0], 0, foot), put(ends[1], 0, foot), put(ends[0], up, tip), put(ends[1], up, tip)], 0.001, [x, y, z], leaf, (lv, lv), steps=1, picture="lawn", points=[[f"{shift:.2f}", 0.02], [f"{long} / 0.36 + {shift:.2f}", 0.02], [f"{shift:.2f}", 0.98], [f"{long} / 0.36 + {shift:.2f}", 0.98]], hide="left right top bottom", when=when, **k))
    if not tufts:
        return out
    round_ = " && ux_ * ux_ + uz_ * uz_ < 0.8" if oval else ""
    out.append(card_("lawn", leaf, "min(0.34, 0.5 * min(%s, %s))" % (fw, fd), f"({tall}) * (1.05 + 0.35 * rand(i * 5 + 2))", f"clamp(round({fw} * {fd} * {tufts}), 1, 110)", dict(ux_="1.7 * rand(i * 5 + 3) - 0.85", uz_="1.7 * rand(i * 5 + 4) - 0.85"), [f"{x} + ux_ * ({fw} / 2 - 0.09)", y, f"{z} + uz_ * ({fd} / 2 - 0.09)"], ["-26 + 52 * rand(i * 5 + 5)", "360 * rand(i * 5 + 6)", 0], NEAR, plain=True, when=(f"({when})" if when else "1") + round_, **k))
    return out

