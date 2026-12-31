"""interior.security_transit: the chamber of a parliament. Curved desks of polished wood with sofas behind them (sheets/work/refs/parliament_bench 1 and 3) or long grey desks with swivel chairs (2), in rows
round a well where the table and the chair of whoever presides stand. The members sit at the back (-z) and look to +z. A row is told from the middle of its desk: `a` metres further out, or z towards the
middle. Usage: python3 tools/make.py public_house.py --ways"""
from public_kit import *
from public_ornament import leaf, scallop, spread

MIDONLY = [1, 1]
OLD, NEW_ = "form == 0", "form == 1"
# one piece of desk is a segment s_ of a row q_; f_ is its middle, in degrees from the back towards the right; the gangways keep their width in every row
SEG = {"q_": "floor(K / sg_)", "s_": "K % sg_", "rq_": "ri + pitch * q_", "gq_": "ais > 0 ? 2 * atan2(0.55, rq_) : 0", "pq_": "(arc - ais * gq_) / sg_", "yq_": "0.04 + rise * q_"}
own_ = lambda k, div="1": {a: b.replace("K", k if div == "1" else f"floor({k} / {div})") for a, b in SEG.items()}


def along(points, m, lv=MID, short=0.0, **k):
    """An outline (how far out from the middle of the desk, height) carried along every piece of every row; `short`: how much sooner it ends, in metres."""
    cut = f"(pq_ - {R4(2 * short)} * 180 / pi / rq_)" if short else "pq_"
    return lathe([[f"rq_ + {R4(a)}", R4(b)] for a, b in points], [0, "yq_", "zc"], m, lv, sweep=cut, count="rn_ * sg_", let=lets(**own_("i"), f_="0 - arc / 2 + pq_ * (s_ + 0.5) + gq_ * s_"), turn=[0, f"90 - f_ - {cut} / 2", 0], **k)


def seats(parts, wide=0.68, when="1", off=0.5, more=0):
    """Something at every seat of every piece, or with `off` 0 and `more` 1 at every joint between seats."""
    div = f"(mx_ + {more})"
    many = {**own_("k", div), "nn_": f"max(1, floor(rq_ * pq_ * pi / 180 / {wide}))", "kc_": f"k % {div}"}
    test = f"kc_ < nn_ + {more}" + ("" if when == "1" else f" && {when}")
    return on(test, fan(f"rn_ * sg_ * {div}", "rq_", f"0 - arc / 2 + (pq_ + gq_) * s_ + pq_ * (kc_ + {off}) / nn_", parts, y="yq_", **many))


def ends(make, inset):
    """Something at both ends of every piece, `inset` metres in: make(side), side 1 at its right end."""
    return [fan("rn_ * sg_", "rq_", f"0 - arc / 2 + (pq_ + gq_) * s_ + pq_ * {(1 + s) // 2} - {s} * {R4(inset)} * 180 / pi / rq_", make(s), y="yq_", **own_("k")) for s in (1, -1)]


# ------------------------------------------------------------------ the old kind: a desk with a sloping top, panels, drawers; a sofa with a rolled back and rolled arms
TOP = closed([0.3, 0.728], [0.318, 0.742], [0.312, 0.768], [0.296, 0.774], [-0.16, 0.8], [-0.29, 0.803], [-0.312, 0.79], [-0.306, 0.764], [-0.288, 0.752], [-0.27, 0.728])
FRONT = closed([-0.215, 0.0], [-0.215, 0.73], [-0.245, 0.73], [-0.245, 0.1], [-0.262, 0.085], [-0.27, 0.0])
SOFA = [(1.2, 0.12), (1.235, 0.3), (1.24, 0.6), (1.235, 0.8), (1.2, 0.88), (1.12, 0.905), (1.045, 0.87), (1.025, 0.78), (1.05, 0.6), (1.03, 0.5), (0.97, 0.455), (0.8, 0.462), (0.62, 0.45), (0.545, 0.4), (0.535, 0.3), (0.56, 0.13)]
soft = spline(SOFA, 2)
handle = lambda x, y, z: rod(0.006, [[R4(x - 0.045), R4(y), z], [R4(x - 0.04), R4(y - 0.012), R4(z - 0.022)], [R4(x + 0.04), R4(y - 0.012), R4(z - 0.022)], [R4(x + 0.045), R4(y), z]], "brass", lv=NEAR, sides=4)
pedestal = [box(0.34, 0.63, 0.4, [0, 0.1, -0.02], "wood", MID, hide="top bottom front"), box(0.36, 0.1, 0.42, [0, 0, -0.02], "wood", NEAR, hide="top bottom front"),
            *[q for y, h in ((0.13, 0.26), (0.41, 0.13), (0.56, 0.13)) for q in (box(0.29, R4(h - 0.02), 0.012, [0, y, -0.226], "wood", NEAR, hide="front"), handle(0, y + h * 0.5, -0.232))]]  # seen by whoever sits: its face looks out
panel = [box(0.5, 0.5, 0.014, [0, 0.16, 0.252], "wood", NEAR, hide="back"), box(0.4, 0.4, 0.014, [0, 0.21, 0.264], "wood", NEAR, hide="back")]
end_ = lambda s: [box(0.075, 0.728, 0.5, [0, 0, -0.005], "wood", MID, hide="top bottom"), box(0.1, 0.09, 0.54, [0, 0, -0.005], "wood", NEAR, hide="bottom"), box(0.014, 0.42, 0.34, [s * 0.043, 0.2, -0.005], "wood", NEAR, hide="left" if s > 0 else "right"), *[box(0.085, 0.07, 0.05, [0, 0.655, z], "wood", NEAR, hide="top") for z in (0.262, -0.272)]]
arm_ = lambda s: [skin([[0, 0.38, -0.5], [0, 0.38, -0.535], [0, 0.38, -0.7], [0, 0.39, -0.95], [0, 0.4, -1.13], [0, 0.4, -1.2]], [[0.075, 0.2, 0.24], [0.1, 0.235, 0.26], [0.105, 0.24, 0.27], [0.105, 0.25, 0.28], [0.1, 0.3, 0.3], [0.07, 0.24, 0.26]], [0, 0, 0], "leather", MID, square=0.55, around=16, steps=1)]
seam = [rod(0.0045, [[0, R4(y + 0.002), R4(-a)] for a, y in soft[11:27]], "leather_seam", lv=NEAR, sides=3)]
old_ = on(OLD, [along(TOP, "wood", ALL), along(FRONT, "wood", MID), along(closed([0.285, 0.655], [0.285, 0.735], [0.262, 0.735], [0.262, 0.655]), "wood", NEAR), along(closed(*soft), "leather", MID, 0.1), along(closed([1.19, 0.0], [1.19, 0.14], [0.6, 0.14], [0.6, 0.0]), "ebony_", MID, 0.04),
                 seats(panel), seats(pedestal, wide=1.3, off=0, more=1, when="kc_ > 0 && kc_ < nn_"), seats(seam, off=0, more=1, when="kc_ > 0 && kc_ < nn_"), ends(end_, 0.045), ends(arm_, 0.1),
                 along(closed([0.27, 0.0], [0.27, 0.73], [-0.26, 0.73], [-0.26, 0.0]), "wood", FAR), along(closed([1.23, 0.0], [1.23, 0.9], [1.05, 0.9], [1.03, 0.46], [0.54, 0.44], [0.54, 0.0]), "leather", FAR)])

# ------------------------------------------------------------------ the new kind: thin grey desks to the floor, swivel chairs in two halves, a microphone to each
pad = lambda path, rings, m, n=12, **k: skin([[R4(c) for c in q] for q in path], [[R4(c) for c in q] for q in rings], [0, 0, 0], m, NEAR, around=n, steps=1, **k)
SOFT = ((0.6, 0.45), (0.92, 0.85), (1.0, 1.0), (1.0, 1.0), (0.97, 1.0), (0.86, 0.85), (0.6, 0.45))
chair_ = [pad([(0, y, z) for y, z in ((0.455, -0.41), (0.458, -0.44), (0.46, -0.52), (0.458, -0.66), (0.458, -0.8), (0.465, -0.88), (0.47, -0.905))], [(0.25 * a, 0.05 * b) for a, b in SOFT], "seat_", square=0.5),
          *[pad([(s * 0.118, y, z) for y, z in ((0.53, -0.9), (0.56, -0.905), (0.66, -0.915), (0.78, -0.925), (0.9, -0.945), (1.0, -0.965), (1.03, -0.97))], [(0.115 * a, 0.042 * b) for a, b in SOFT], "seat_", square=0.6, cup=0.12) for s in (1, -1)],
          rod(0.02, [[0, 0.1, -0.66], [0, 0.42, -0.66]], "metal", lv=NEAR, sides=6), rod(0.014, [[0, 0.4, -0.7], [0, 0.4, -0.95], [0, 0.62, -0.99]], "metal", lv=NEAR, sides=4), *[rod(0.012, [[0, 0.1, -0.66], [R4(0.27 * si(a)), 0.045, R4(-0.66 + 0.27 * co(a))]], "metal", lv=NEAR, sides=4) for a in range(36, 396, 72)],
          *[rod(0.013, [[s * 0.21, 0.44, -0.6], [s * 0.29, 0.46, -0.6], [s * 0.3, 0.66, -0.56], [s * 0.3, 0.67, -0.82], [s * 0.24, 0.62, -0.93]], "lacquer_black", lv=NEAR, sides=4) for s in (1, -1)],
          prism(0.5, [[-0.99, 0.55], [-0.88, 0.42], [-0.41, 0.42], [-0.41, 0.5], [-0.86, 0.51], [-0.93, 1.02], [-1.0, 1.02]], [0, 0, 0], "seat_", MIDONLY, turn=[0, -90, 0]), box(0.05, 0.42, 0.05, [0, 0, -0.66], "metal", MIDONLY, hide="top bottom")]
desk_set = [box(0.2, 0.012, 0.13, [0.14, 0.742, 0.03], "lacquer_black", NEAR, hide="bottom"), rod(0.005, [[-0.12, 0.742, 0.13], [-0.12, 0.86, 0.12], [-0.12, 0.95, 0.06], [-0.12, 0.965, 0.0]], "lacquer_black", lv=NEAR, sides=3), pole(0.011, 0.05, [-0.12, 0.945, -0.02], "lacquer_black", NEAR, 6), box(0.3, 0.004, 0.21, [0.0, 0.742, -0.13], "paper_plain_", NEAR, hide="bottom")]
new_ = on(NEW_, [along(closed([0.27, 0.71], [0.275, 0.742], [-0.27, 0.742], [-0.27, 0.755], [-0.3, 0.755], [-0.3, 0.71]), "desk", ALL), along(closed([-0.2, 0.0], [-0.2, 0.712], [-0.235, 0.712], [-0.235, 0.0]), "desk", ALL, 0.03), along(closed([-0.23, 0.0], [-0.23, 0.07], [-0.245, 0.07], [-0.245, 0.0]), "metal", NEAR, 0.04),
                  seats(chair_, wide="far_"), seats(desk_set, wide="far_"), ends(lambda s: [box(0.035, 0.71, 0.47, [0, 0, 0.0], "desk", MID, hide="top bottom")], 0.05), seats([box(0.012, 0.6, 0.006, [0, 0.07, 0.2365], "metal", NEAR, hide="back")], wide="far_", off=0, more=1, when="kc_ > 0 && kc_ < nn_"),
                  along(closed([1.0, 0.42], [1.0, 1.02], [0.92, 1.02], [0.88, 0.5], [0.42, 0.5], [0.42, 0.42]), "seat_", FAR, 0.12)])

# ------------------------------------------------------------------ the floor: a step to each row with a strip of brass on its edge
OUTER = "ri + pitch * (i + 2) - 0.5 - (i + 2 == rn_ ? pitch - 1.86 : 0)"  # where the step of row i + 1 ends
RISEN = "rn_ > 1 && rise > 0"
steps_ = [lathe([[OUTER, 0], [OUTER, "0.04 + rise * (i + 1)"], ["ri + pitch * (i + 1) - 0.5", "0.04 + rise * (i + 1)"], ["ri + pitch * (i + 1) - 0.5", 0], [OUTER, 0]], [0, 0, "zc"], "floor_", ALL, sweep="arc", count="rn_ - 1", turn=[0, "90 - arc / 2", 0], when=RISEN),
          lathe([["ri + pitch * (i + 1) - 0.462", "0.0425 + rise * (i + 1)"], ["ri + pitch * (i + 1) - 0.503", "0.0425 + rise * (i + 1)"], ["ri + pitch * (i + 1) - 0.503", "0.015 + rise * (i + 1)"], ["ri + pitch * (i + 1) - 0.462", "0.0425 + rise * (i + 1)"]], [0, 0, "zc"], "brass", MID, sweep="arc", count="rn_ - 1", turn=[0, "90 - arc / 2", 0], when=RISEN)]
ground = [box("w", 0.04, "dd", [0, 0, 0], "floor_", ALL)]

# ------------------------------------------------------------------ who presides. Told from the middle of the table (z = 0), +z away from the members
TW, TL = 0.66, 1.2  # half its width, half its length
panels_ = lambda n, long, x, z, yaw: [box(R4(long / n - 0.12), 0.46, 0.014, [R4(x + ((q + 0.5) / n - 0.5) * long * co(yaw)), 0.2, R4(z - ((q + 0.5) / n - 0.5) * long * si(yaw))], "wood", NEAR, turn=[0, yaw, 0]) for q in range(n)]
table_ = [box(2 * TW, 0.03, 2 * TL, [0, 0.775, 0], "wood", ALL, round=0.01), box(2 * TW - 0.05, 0.04, 2 * TL - 0.05, [0, 0.737, 0], "wood", NEAR, hide="top bottom"), box(2 * TW - 0.2, 0.7, 2 * TL - 0.2, [0, 0.04, 0], "wood", ALL, hide="top bottom"), box(2 * TW - 0.14, 0.1, 2 * TL - 0.14, [0, 0.04, 0], "wood", NEAR, hide="bottom"), *[box(0.13, 0.7, 0.13, [R4(s * (TW - 0.1)), 0.04, R4(t * (TL - 0.1))], "wood", NEAR, hide="top bottom") for s in (1, -1) for t in (1, -1)],
          *panels_(3, 2 * TL - 0.34, TW - 0.098, 0, 90), *panels_(3, 2 * TL - 0.34, 0.098 - TW, 0, 90), *panels_(1, 2 * TW - 0.3, 0, TL - 0.098, 0), box(2 * TW - 0.46, 0.4, 0.012, [0, 0.24, 0.094 - TL], "shadow_gap", NEAR, hide="back"), part("card", "brass", MID, [0, 0.24, 0.085 - TL], size=[2 * TW - 0.46, 0.4], picture="mesh"),
          # on it: two lamps with green shades, books, the mace on its rests
          *[q for s in (1, -1) for q in (pole(0.075, 0.02, [s * 0.44, 0.805, 0.2], "brass", NEAR, 16), rod(0.009, [[s * 0.44, 0.82, 0.2], [s * 0.44, 1.12, 0.2]], "brass", lv=NEAR, sides=6), lathe(closed([0.07, 0.0], [0.13, -0.055], [0.126, -0.058], [0.066, -0.004]), [s * 0.44, 1.14, 0.2], "glass_green_", MID, oval=1.5), box(0.12, 0.02, 0.06, [s * 0.44, 1.085, 0.2], "bulb_flame", NEAR))],
          *[box(0.2, 0.045, 0.28, [R4(-0.3 + 0.01 * q), R4(0.805 + 0.046 * q), -0.45], m, NEAR, turn=[0, 6 * q - 5, 0], faces=dict(left="book_page", front="book_page", back="book_page"), hide="bottom") for q, m in enumerate(("leather_oxblood", "leather_tan", "leather_oxblood"))],
          skin([[0.12, 0.88, z] for z in (-0.95, -0.9, -0.84, -0.8, -0.78, -0.2, -0.17, -0.13)], [[a, a] for a in (0.02, 0.062, 0.07, 0.05, 0.017, 0.017, 0.03, 0.012)], [0, 0, 0], "gilt_leaf", MID, around=12, steps=1), *[box(0.12, 0.06, 0.03, [0.12, 0.805, z], "wood", NEAR, hide="bottom") for z in (-0.7, -0.28)]]


def throne(k=1.0):
    """The high chair of whoever presides: carved frame, leather back between two posts under a shell, rolled arms. It looks to -z."""
    H_ = 1.62
    arch = curved([(-0.4, 1.3), (0.4, 1.3), (0.4, H_, 0.05), (0.27, H_ + 0.03, 0.04), (0.2, H_ + 0.2, 0.12), (-0.2, H_ + 0.2, 0.12), (-0.27, H_ + 0.03, 0.04), (-0.4, H_, 0.05)], 5)
    back = [prism(0.07, arch, [0, 0, 0.33], "wood", MID), *[box(0.085, 1.3, 0.09, [s * 0.36, 0.0, 0.33], "wood", MID, hide="top bottom") for s in (1, -1)], box(0.66, 0.12, 0.06, [0, 0.5, 0.33], "wood", NEAR), box(0.66, 0.8, 0.02, [0, 0.5, 0.36], "wood", MID),
            pad([(0, y, z) for y, z in ((0.56, 0.3), (0.59, 0.285), (0.75, 0.275), (0.95, 0.275), (1.15, 0.28), (1.3, 0.29), (1.33, 0.305))], [(0.29 * a, 0.05 * b) for a, b in SOFT], "leather", square=0.7), *[skin([[s * 0.36, R4(y), 0.33] for y in (H_ - 0.02, H_ + 0.03, H_ + 0.09, H_ + 0.13, H_ + 0.17)], [[a, a] for a in (0.03, 0.022, 0.045, 0.03, 0.006)], [0, 0, 0], "wood", NEAR, around=10, steps=1) for s in (1, -1)]]
    seat = [box(0.72, 0.12, 0.62, [0, 0.3, 0.03], "wood", MID, hide="top"), pad([(0, y, z) for y, z in ((0.45, -0.29), (0.453, -0.26), (0.46, -0.15), (0.455, 0.02), (0.455, 0.18), (0.45, 0.27), (0.44, 0.3))], [(0.3 * a, 0.07 * b) for a, b in SOFT], "leather", square=0.6)]
    arms = [q for s in (1, -1) for q in (skin([[s * 0.36, 0.3, -0.26], [s * 0.36, 0.42, -0.255], [s * 0.36, 0.6, -0.24], [s * 0.36, 0.68, -0.24]], [[0.03, 0.03], [0.045, 0.045], [0.03, 0.03], [0.036, 0.036]], [0, 0, 0], "wood", NEAR, around=8, steps=1), skin([[s * 0.36, 0.715, -0.34], [s * 0.36, 0.715, -0.31], [s * 0.36, 0.715, -0.1], [s * 0.36, 0.73, 0.15], [s * 0.36, 0.76, 0.31]], [[0.03, 0.03], [0.055, 0.045], [0.05, 0.035], [0.045, 0.03], [0.035, 0.03]], [0, 0, 0], "wood", MID, around=10, steps=1), box(0.07, 0.3, 0.07, [s * 0.32, 0, -0.24], "wood", MID, hide="top bottom"))]
    crest = [{**q, "turn": [0, 180, 0]} for q in flat_list([scallop(0, H_ - 0.02, 0.26, 0.19, "wood", 0.0, at=(0, 0, 0.29)), leaf(0, H_, 172, 0.17, 0.075, 40, "wood", at=(0, 0, 0.285)), leaf(0, H_, 8, 0.17, 0.075, -40, "wood", at=(0, 0, 0.285)), spread(0, 1.42, 0.46, 0.05, "wood", 0.0, at=(0, 0, 0.292), body=0.09)])]
    whole = [*back, *seat, *arms, *crest, box(0.72, 1.3, 0.12, [0, 0.45, 0.33], "leather", FAR, hide="bottom"), box(0.74, 0.46, 0.62, [0, 0, 0.0], "wood", FAR, hide="bottom")]
    return whole if k == 1 else scaled(whole, k)


dais = [box("min(4.6, w * 0.5)", 0.16, 1.9, [0, 0.04, 2.95], "floor_", ALL), box("min(4.1, w * 0.44)", 0.16, 1.55, [0, 0.2, 3.1], "floor_", ALL), *[box(f"min({a}, w * {b}) + 0.01", 0.02, 0.03, [0, y, z], "brass", NEAR) for a, b, y, z in ((4.6, 0.5, 0.185, 2.005), (4.1, 0.44, 0.345, 2.33))]]
rug = [box(2.5, 0.012, 3.4, [0, 0.04, -0.1], "rug_red", MID, hide="bottom"), *[box(a, 0.004, b, [x, 0.052, R4(z - 0.1)], "rug_gold", NEAR, hide="bottom") for a, b, x, z in ((2.3, 0.03, 0, 1.6), (2.3, 0.03, 0, -1.6), (0.03, 3.2, 1.14, 0), (0.03, 3.2, -1.14, 0), (2.06, 0.015, 0, 1.48), (2.06, 0.015, 0, -1.48), (0.015, 2.96, 1.02, 0), (0.015, 2.96, -1.02, 0))]]
old_chair = on(OLD, [table_, rug, shifted_(0, 0.36, 3.35, throne()), *[shifted_(f"{s} * min(1.25, w * 0.14)", 0.36, 3.4, throne(0.8)) for s in (1, -1)], *[shifted_(s * 0.34, 0.052, 1.62, throne(0.72)) for s in (1, -1)]])
# the new kind: a raised bench closed in front, a lectern, a curved table for those who write down what is said
BX = "min(2.1, w * 0.2)"
turned_chair = posed(chair_[:-2] + chair_[-2:], about(1, 180))
new_chair = on(NEW_, [box(f"2 * {BX}", 0.75, 0.05, [0, 0.36, 2.55], "desk", ALL), *[box(0.05, 0.75, 1.3, [f"{s} * {BX}", 0.36, 3.2], "desk", ALL) for s in (1, -1)], box(f"2 * {BX} + 0.06", 0.03, 0.5, [0, 1.11, 2.74], "desk", ALL), *[shifted_(f"{x} * {BX} * 0.6", 0.36, 2.72, turned_chair) for x in (-1, 0, 1)], *[rod(0.006, [[f"{x} * {BX} * 0.6", 1.14, 2.75], [f"{x} * {BX} * 0.6", 1.3, 2.78], [f"{x} * {BX} * 0.6", 1.38, 2.88]], "lacquer_black", lv=NEAR, sides=3) for x in (-1, 0, 1)],
                      box(0.6, 1.0, 0.34, [0, 0.04, 1.1], "desk", ALL, taper=0.92, hide="bottom"), box(0.68, 0.03, 0.46, [0, 1.06, 1.1], "desk", MID, turn=[14, 0, 0]), *[rod(0.005, [[s * 0.12, 1.08, 0.95], [s * 0.1, 1.24, 0.98], [s * 0.05, 1.32, 1.1]], "lacquer_black", lv=NEAR, sides=3) for s in (1, -1)],
                      lathe(closed([2.3, 0.72], [2.3, 0.75], [1.75, 0.75], [1.75, 0.72]), [0, 0.04, 2.0], "desk", ALL, sweep=52, turn=[0, 64, 0]), lathe(closed([1.86, 0.0], [1.86, 0.72], [1.82, 0.72], [1.82, 0.0]), [0, 0.04, 2.0], "desk", ALL, sweep=48, turn=[0, 66, 0])])
presiding = on("chair", shifted_(0, 0, "zt", [dais, old_chair, new_chair]))

house = recipe("parliament_bench", "Parliament benches", M + "65 to 75 cm of desk for each member, desks of 74 to 78 cm by 50 to 65 cm, rows 1.80 to 2.10 m apart with a step of 10 to 20 cm, sofas 42 to 46 cm high at the seat, gangways of 1.10 m, the presiding chair 30 to 60 cm over the floor", ["w", "tall_", "dd"],
    [W(13, 6, 24), count("rows", "Fileiras", "Rows", 3, 1, 5), angle("arc", "Curva do plenário", "Curve of the chamber", 140, 20, 180), length("rise", "Degrau de cada fileira", "Step of each row", 0.12, 0, 0.3, step=0.01), length("pitch", "Distância entre fileiras", "Distance between rows", 1.9, 1.8, 2.4, step=0.05), count("ais", "Corredores", "Gangways", 1, 0, 3), choice("form", "Montagem", "Layout", "sofa", ("sofa", "Mesas de madeira e sofás", "Wooden desks and sofas"), ("desk", "Bancadas e cadeiras giratórias", "Long desks and swivel chairs")), switch("chair", "Mesa da presidência", "Presiding table", True),
     WOOD("mahogany_polish", "Madeira", "Wood", when=OLD), stuff("leather", "Couro", "Leather", "leather_oxblood", "leather fabric", OLD), stuff("desk", "Bancadas", "Desks", "lacquer_graphite", "paint wood stone", NEW_), stuff("seat_", "Cadeiras", "Chairs", "cloth_violet", "fabric leather", NEW_), stuff("floor_", "Piso", "Floor", "carpet_crimson", "carpet parquet wood stone"), stuff("metal", "Metal das cadeiras", "Metal of the chairs", "graphite", "metal paint", NEW_)],
    [ground, steps_, old_, new_, presiding],
    dict(sg_="ais + 1", far_="max(0.75, rn_ * (ri + pitch * (rn_ - 1) / 2) * arc * pi / 180 / 64)", rb="w / (2 * sin(arc / 2))", rn_="clamp(floor((rb - 1.36 - 1.9) / pitch) + 1, 1, rows)", ri="rb - 1.36 - pitch * (rn_ - 1)", mx_="max(1, floor((ri + pitch * (rn_ - 1)) * arc * pi / 180 / sg_ / 0.66))", dd="max(rb - (ri - 0.5) * cos(arc / 2), chair ? rb - ri + 7.3 : 0)", zc="rb - dd / 2", zt="zc - ri + 2.35", tall_="max(rise * (rn_ - 1) + 1.1, chair ? 2.3 : 0)"),
    fixed="y z", over=0.3, loose=True, clear=dict(front=0.5),
    anchors=[anchor("member", "sit", ["(ri + (form == 0 ? 0.8 : 0.66)) * sin((i + 0.5) * arc / 8 - arc / 2)", 0.5, "zc - (ri + (form == 0 ? 0.8 : 0.66)) * cos((i + 0.5) * arc / 8 - arc / 2)"], "arc / 2 - (i + 0.5) * arc / 8", count=8), anchor("chair", "sit", [0, 0.82, "zt + 3.38"], 180, when="chair")],
    facts=[fact("rows", "Fileiras que cabem", "Rows that fit", "rn_"), fact("seats", "Lugares", "Seats", "floor(rn_ * (ri + pitch * (rn_ - 1) / 2) * (arc - ais * 2 * atan2(0.55, ri + pitch * (rn_ - 1) / 2)) * pi / 180 / (form == 0 ? 0.68 : far_))")],
    lights=[dict(at=["(i * 2 - 1) * 0.44", 1.06, "zt + 0.2"], count=2, lumens=350, kelvin=2700, when="chair && form == 0")])

if __name__ == "__main__":
    save(house)
