"""Palms: ringed trunks that lean or stand as columns, and long leaves that arch, each in three lengths."""
from tree_kit import *
from crown_kit import aimed, arched, boughs


def palm(*, stems="1", trunk, foot=1.35, belly=0, pieces=10, rings=0.16, relief=1.05, slim=0.75, shaft=None, many="24", first=80, last=-38, sag=(16, 16), reach=0.90, fan=None, bark="bark", leaf_="frond", fold=(26, 26)):
    """Gives (let, parts). The recipe has h, w, lean and leaf. `trunk`: radius (a formula); `foot`, `slim`, `belly`: how wide it is below, above and at the
    middle beside that; `rings`: metres from one leaf scar to the next; `shaft`: length of the smooth green sleeve under the leaves; `many`: leaves on a
    stem; `first`, `last`: the elevation of the youngest and of the oldest leaf; `sag`: how much each length bows under the one before, new and old; `reach`: how far a leaf
    gets from the trunk, as a share of its length;
    `fan`: a test of the leaf shaped as a hand; `leaf_`: the picture of a feather leaf; `fold`: how far its halves hang from the rib, and how much more towards its tip (degrees)."""
    sh = shaft or "0"
    hand = lambda as_fan, as_feather: f"({fan} ? {as_fan} : {as_feather})" if fan else as_feather  # a hand reaches farther than a feather and hangs lower
    let = dict(cr="w / 2", stems_=stems, spread_="stems_ > 1 ? cr * 0.30 : 0", lf=f"min((cr - spread_) / {hand('1.06', str(reach))}, 0.85 * h)", ls=sh, yt=f"h - {hand('0.80', '0.66')} * lf", off="tan(lean) * yt", r0=trunk, nf=many, eo=f"lerp(15, {last}, {hand('clamp(yt / lf - 0.9, 0, 1)', 'pow(min(1, yt / lf), 3)')})", a0="360 * rand(3)", np_=f"stems_ > 1 ? 4 : {pieces}", nr=f"clamp(round((yt - ls) / {rings}), 3, floor(64 / stems_))")
    stem = dict(ca0="a0 + 360 * c / stems_", bx="stems_ > 1 ? 0.10 * cr * sin(ca0) : 0", bz="stems_ > 1 ? 0.10 * cr * cos(ca0) : 0", yy="yt * (stems_ > 1 ? 1 - 0.38 * rand(c + 11) * (c > 0) : 1)", tx="off + spread_ * sin(ca0)", tz="spread_ * cos(ca0)")
    X, Z = lambda t: f"(bx + (tx - bx) * (2 * {t} - {t} * {t}) * (0.6 + 0.4 * {t}))", lambda t: f"(bz + (tz - bz) * (2 * {t} - {t} * {t}) * (0.6 + 0.4 * {t}) + 0.012 * yy * sin({t} * 200 + 90 * rand(5)) * (1 - {t}))"
    R = lambda t: f"(r0 * (lerp(1, {slim}, {t}) + {belly} * sin(180 * {t}) + {foot - 1} * pow(1 - min(1, {t} * 9), 2)))"
    top = "1 - ls / yy"
    parts = [wood(X("ta"), "yy * ta - (ta > 0 ? 0 : 0.05)", Z("ta"), X("tb"), "yy * tb", Z("tb"), R("ta"), R("tb"), bark, ALL, "stems_ * np_", {"c": "floor(i / np_)", **stem, "t9": top, "ta": "t9 * pow((i % np_) / np_, 1.3)", "tb": "t9 * pow((i % np_ + 1) / np_, 1.3)"}, lap=0.1)]
    if rings:
        parts.append(cyl(f"{R('t')} * {relief}", "min(0.05, 0.3 * (yy - ls) / nr)", [X("t"), "yy * t - 0.02", Z("t")], bark, NEAR, top=f"{R('t')} * 1.004", let={"c": "floor(i / nr)", **stem, "t": f"({top}) * (i % nr + 0.8) / nr"}, count="stems_ * nr", turn=[0, 0, f"atan2({X('t')} - {X('(t + 0.02)')}, 0.02 * yy)"], grain="y"))
    if shaft:
        parts.append(lathe([[0.001, 0], ["r0 * 0.80", 0], ["r0 * 0.98", "ls * 0.12"], ["r0 * 0.86", "ls * 0.45"], ["r0 * 0.62", "ls * 0.85"], ["r0 * 0.42", "ls * 1.08"], [0.001, "ls * 1.1"]], ["tx", "yy - ls - 0.01", "tz"], "sleeve", ALL, let={"c": "i", **stem}, count="stems_"))

    # a leaf: three lengths, each lower than the one before; two pictures of each, a little apart, give it body
    leaf = {**stem, "tk": "(k + 0.5) / nf", "e0": f"lerp({first}, eo, pow(tk, 0.85)) + 12 * (rand(k * 5 + 61) - 0.5)", "dr": f"lerp({sag[0]}, {sag[1]}, tk) + 8 * rand(k * 5 + 62)", "ak": "a0 + k * 137.508 + c * 71 + 16 * (rand(k * 5 + 63) - 0.5)",
            "lk": "lf * (0.88 + 0.12 * rand(k * 5 + 64)) * (0.72 + 0.28 * min(1, 4 * tk))", "e1": "e0 - dr", "e2": "e1 - dr * 1.4", "sk": "sin(ak)", "ck": "cos(ak)"}
    foots = ["tx + sk * r0 * 0.4", "yy + 0.02 - 0.25 * r0 * tk", "tz + ck * r0 * 0.4"]
    reach = lambda n: " + ".join(["0"] + [f"cos(e{q})" for q in range(n)]), lambda n: " + ".join(["0"] + [f"sin(e{q})" for q in range(n)])
    at = lambda n: [f"{foots[0]} + sk * lk / 3 * ({reach[0](n)})", f"{foots[1]} + lk / 3 * ({reach[1](n)})", f"{foots[2]} + ck * lk / 3 * ({reach[0](n)})"]
    index = {"c": "floor(i / nf)", "k": "i % nf", **leaf}
    feather = f"!({fan})" if fan else None
    # four ages of leaf, from the one that stands to the one that hangs: each a net that bows as far as its age asks for
    for n in range(4):
        old = (n + 0.5) / 4
        own = {**index, "c": "i % stems_", "k": f"min(nf - 1, ceil(nf / 4) * {n} + floor(i / stems_))"}
        pose, turn = aimed("ak", "e0 + 4", "26 * (rand(k * 5 + 65) - 0.5)")
        for levels, rows in ((NEAR, 10), ((1, 1), 6), (FAR, 3)):
            net = arched(8 + 2.5 * (sag[0] + (sag[1] - sag[0]) * old), rows=rows, wide=0.33, fold=fold[0] + 10 * old, flop=fold[1])
            parts.append(boughs(leaf_, "leaf", "lk * 1.04", "stems_ * ceil(nf / 4)", {**own, **pose}, foots, turn, levels, net, " && ".join(x for x in (f"ceil(nf / 4) * {n} + floor(i / stems_) < nf", feather) if x), across=3))
    if fan:
        parts += [tube("0.008 * lf", [at(0), [f"{foots[0]} + sk * lk * 0.42 * cos(e0)", f"{foots[1]} + lk * 0.42 * sin(e0)", f"{foots[2]} + ck * lk * 0.42 * cos(e0)"]], [0, 0, 0], "leaf", MID, let=index, count="stems_ * nf", when=fan)]
        parts += [leaves("fan", "leaf", "lk * 0.78", "lk * 0.78", "stems_ * nf", index, [f"{foots[0]} + sk * lk * 0.34 * cos(e0)", f"{foots[1]} + lk * 0.34 * sin(e0)", f"{foots[2]} + ck * lk * 0.34 * cos(e0)"], f"ak + {side * 8}", f"e0 - {14 + 14 * side} - dr", f"{side * 16}", levels, fan) for side, levels in ((1, ALL), (-1, MID))]
    return let, parts


def grown(id, en, source, params, made, parts=(), **more):
    own, body = made
    return recipe(id, en, source, ["w + 2 * abs(tan(lean)) * h", "h", "w"], params, [body, list(parts)], own, **{**dict(over="0.15 + 0.13 * w", loose=True, below=0.06, facts=[TRUNK, SHADE]), **more})


THICK = lambda d, a, b: length("d", "Diâmetro do tronco", "Trunk diameter", d, a, b, step=0.01)
FRONDS = lambda d, a, b: count("fronds", "Folhas", "Leaves", d, a, b)

coconut = grown("tree_coconut", "Coconut palm", "Usual sizes: tall coconut palm 6 to 22 m high, leaning trunk of 25 to 35 cm with rings, leaves of 4 to 5.50 m, coconut of 20 to 30 cm",
                [H(17.5, 3, 22), W(7.2, 4, 11), THICK(0.28, 0.16, 0.45), FRONDS(26, 10, 34), count("nuts", "Cocos", "Coconuts", 9, 0, 20), LEAN(9, 25), LEAF("crown_fresh"), BARK("bark_grey")],
                palm(trunk="d / 2", foot=1.7, slim=0.72, many="fronds", first=82, last=-72, sag=(16, 22), rings=0.15),
                parts=[ball("0.105 + 0.02 * rand(i + 71)", ["off + sin(i * 137.5 + a0) * (r0 + 0.13 + 0.10 * (i % 3))", "yt - 0.30 - 0.14 * (i % 3) - 0.08 * rand(i + 72)", "cos(i * 137.5 + a0) * (r0 + 0.13 + 0.10 * (i % 3))"], "grove_coconut", MID, count="nuts")])
royal = grown("tree_royal_palm", "Royal palm", "Usual sizes: royal palm 10 to 30 m high, grey column 40 to 60 cm in diameter, green crownshaft of 1.50 to 2 m, leaves of 3 to 5 m",
              [H(15.5, 4, 32), W(8.2, 3, 10), THICK(0.5, 0.25, 0.75), FRONDS(18, 8, 24), LEAN(0, 6), LEAF("crown_dark"), stuff("sleeve", "Palmito", "Crownshaft", "crown_shaft", "crown"), BARK("bark_smooth")],
              palm(trunk="d / 2", foot=1.35, belly=0.12, slim=0.72, shaft="clamp(0.11 * h, 0.4, 2)", many="fronds", first=78, last=-28, sag=(16, 20), rings=0.26, relief=1.018))
KIND = choice("kind", "Tipo de folha", "Leaf type", "feather", ("feather", "Pluma (jerivá)", "Feather (queen palm)"), ("fan", "Leque (carnaúba)", "Fan (carnauba)"))
palm_ = grown("tree_palm", "Palm", "Usual sizes: jerivá and carnauba palms 6 to 15 m high, trunk of 20 to 35 cm, leaves of 2 to 4 m; clumps of up to five stems",
              [H(7.5, 2, 16), W(5, 2, 9), KIND, count("stems", "Troncos", "Stems", 1, 1, 5), THICK(0.3, 0.08, 0.4), FRONDS(20, 8, 24), LEAN(3, 20), LEAF("crown_mid"), BARK("bark_grey")],
              palm(stems="stems", trunk="d / 2 / (stems > 1 ? 1.6 : 1)", foot=1.25, belly=0.05, slim=0.85, many="stems > 1 ? min(fronds, 14) : fronds", first=80, last=-72, sag=(28, 13), reach=0.83, rings=0.2, relief=1.03, fan="kind == 1"))

if __name__ == "__main__":
    save(coconut, royal, palm_)
