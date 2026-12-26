"""build.roofs of other lands: straw, stone, cloth, snow, turf; and what stands on a roof. Usage: python3 tools/make.py roofs_world2.py"""
from roofs_world import *

STONE = lambda d, pt="Pedra", en="Stone", id="stone", when=None, kinds="rock stone masonry": stuff(id, pt, en, d, kinds, when)
R_ = lambda d, lo, hi, pt="Diâmetro", en="Diameter": length("w", pt, en, d, lo, hi, "r")

# ------------------------------------------------------------------ straw: courses laid one on the other round any plan
FORMS = ("cottage", "Quatro águas de cantos moles", "Soft-cornered hip"), ("gable", "Duas águas", "Gabled"), ("round_", "Redonda", "Round"), ("oca", "Oca, até o chão", "Oca, down to the ground"), ("gassho", "Gassho, bem íngreme", "Gassho, very steep")


def round_path(k, gap="gap"):
    """A rounded rectangle seen from above, anticlockwise from the middle of the front: half sizes ra and rb, corners of radius rr, `gap` left open in front."""
    out = [[f"{gap} / 2", 0, "rb"]]
    for sx, sz, turned in ((1, 1, 0), (1, -1, 1), (-1, -1, 0), (-1, 1, 1)):
        for j in range(k + 1):
            p, q = math.sin(math.radians(90 * j / k)), math.cos(math.radians(90 * j / k))
            if turned:
                p, q = q, p
            out.append([f"{sx} * (ra - rr + rr * {p:.4f})", 0, f"{sz} * (rb - rr + rr * {q:.4f})"])
    return out + [[f"-({gap}) / 2", 0, "rb"]]


IN = lambda u: f"(form == 3 ? tb * (1 - cos(88 * ({u}))) : tb * ({u}))"  # how far in, and how high, the straw is at the share u of the way up
UP = lambda u: f"(form == 3 ? hs * sin(88 * ({u})) / sin(88) : ye + (hs - ye) * ({u}))"
COURSE_ = dict(u0="c / kk", u1="(c + 1) / kk", i0=IN("u0"), i1=IN("u1"), y0=UP("u0"), y1=UP("u1"), ang="atan2(y1 - y0, i1 - i0)", lx="sqrt((i1 - i0) * (i1 - i0) + (y1 - y0) * (y1 - y0)) + (c < kk - 1 ? 0.12 : 0)",
               ra="aa - i0", rb="bb - i0", rr="form == 2 || form == 3 ? rb - 0.015 : max(0.1, min(rb - 0.02, 0.9 - 0.5 * u0))", gap="form == 3 && c < kd - 0.5 ? dw : 0", lip="0.015 + 0.05 * shag")
SLAB = [["lip * sin(ang)", "lip * cos(ang)"], ["-lx * cos(ang)", "lx * sin(ang)"], ["-lx * cos(ang) - tk * sin(ang)", "lx * sin(ang) - tk * cos(ang)"], ["-tk * sin(ang) * 0.94 - 0.0", "-tk * cos(ang)"]]
ringed, flat_ = "form != 1 && form != 4", "(form == 1 || form == 4)"
# Loose straw: strip after strip along every course, all the way round. `row_` strips to a side of a course; more of them at the eaves, where a course is longer.
tuft_ = dict(rw="floor(i / per)", c="rw % kk", k_="i % per", sd=f"{flat_} ? floor(k_ / (per / 2)) : k_ < pa ? 0 : k_ < 2 * pa ? 1 : k_ < 2 * pa + pb ? 2 : 3", **COURSE_, pn=f"{flat_} ? per / 2 : sd < 2 ? pa : pb", kn=f"{flat_} ? k_ % (per / 2) : sd < 2 ? k_ % pa : (k_ - 2 * pa) % pb", lh="aa - 0.02",
             half=f"{flat_} ? lh : sd < 2 ? ra : rb", lat="half * (2 * (kn + 0.5 + 0.5 * (rand(i * 7 + 1) - 0.5)) / pn - 1) * 0.99", far_="sd < 2 ? rb : ra", over_=f"{ringed} ? max(0, abs(lat) - (half - rr)) : 0", dep="far_ - rr + sqrt(max(0, rr * rr - over_ * over_))",
             yaw="sd < 2 ? sd * 180 : sd * 180 - 270", tilt=f"over_ > 0 ? (lat < 0 ? -1 : 1) * atan2(over_, sqrt(max(0.0001, rr * rr - over_ * over_))) : 0", hh_="(0.1 + 0.55 * shag) * (0.7 + 0.6 * rand(i * 7 + 2))")
thatch = recipe("roof_thatch", "Thick thatched roof", M + "water reed or straw 25 to 45 cm thick, slope of 45 to 60 degrees, ridge renewed every 10 to 15 years; Japanese gassho roofs of 60 degrees; ocas of 6 to 30 m, 5 to 10 m high", ["2 * aa", "h", "2 * bb"],
    [W(7.6, 3, 30), only("form != 2", D(4.6, 3, 16)), H(3.6, 2, 13, "Altura", "Height"), choice("form", "Forma", "Form", "cottage", *FORMS), length("eave", "Beiral", "Eaves", 0.5, 0.2, 1.4, step=0.05, when="form != 3"), length("thick", "Espessura da palha", "Thickness of the straw", 0.35, 0.25, 0.6), ratio("shag", "Quanto é desgrenhada", "How shaggy", 0.35), stuff("straw", "Palha", "Straw", "straw_brown", "straw"), stuff("ridge", "Palha da cumeeira", "Ridge straw", "straw_gold", "straw"), WALL("wall_white", when="form == 1 || form == 4"), WOOD("weathered")],
    [sweep(SLAB, round_path(4), "straw", MID, [0, "y0", 0], let={"c": "i", **COURSE_, "tk": "c == 0 ? th : th * 0.8"}, count=f"{ringed} ? kk : 0"),
     sweep(SLAB, round_path(2), "straw", FAR, [0, "y0", 0], let={"c": "i * 3", **{**COURSE_, "u1": "min(1, (c + 3) / kk)"}, "tk": "th"}, count=f"{ringed} ? ceil(kk / 3) : 0"),
     # the eaves: straw cut across, its ends showing
     sweep([["0.004", "0.004 - th * 0.06"], ["-th * sin(ang) * 0.9 + 0.004", "-th * cos(ang) * 0.94"], ["-th * sin(ang) * 0.9 - 0.05", "-th * cos(ang) * 0.94 + 0.02"], ["-0.05", "-th * 0.04"]][::-1], round_path(4), "straw_ends", MID, ["0", "y0 - 0.004", 0], let={"c": "0", **COURSE_}, when=f"{ringed} && form != 3"),
     sweep(SLAB, [["-lh", 0, "rb"], ["lh", 0, "rb"]], "straw", ALL, [0, "y0", 0], let={"c": "i % kk", **COURSE_, "lh": "aa - 0.03 * (c % 2)", "tk": "c == 0 ? th : th * 0.86"}, turn=[0, "floor(i / kk) * 180", 0], count=f"{flat_} ? 2 * kk : 0"),
     sweep([["0.004", "0.004 - th * 0.06"], ["-th * sin(ang) * 0.9 + 0.004", "-th * cos(ang) * 0.94"], ["-th * sin(ang) * 0.9 - 0.05", "-th * cos(ang) * 0.94 + 0.02"], ["-0.05", "-th * 0.04"]][::-1], [["-aa + 0.02", 0, "rb"], ["aa - 0.02", 0, "rb"]], "straw_ends", MID, [0, "y0 - 0.004", 0], let={"c": "0", **COURSE_}, turn=[0, "i * 180", 0], count=f"{flat_} ? 2 : 0"),
     *[sheet(0.02, [[f"s * (aa + 0.004)", "ye - th * cs", "q * bb - q * th * sn"], [f"s * (aa + 0.004)", "ye - 0.01", "q * (bb - 0.01)"], [f"s * (aa + 0.004)", "hs - 0.02", "q * 0.02"], [f"s * (aa + 0.004)", "hs - th / cs", "q * 0.01"]], [0, 0, 0], "straw_ends", MID, let=dict(s="i < 2 ? -1 : 1", q="i % 2 == 0 ? -1 : 1", sn="sin(sl)", cs="cos(sl)"), count=f"{flat_} ? 4 : 0")],
     # loose straw over every step, and hanging from the eaves
     part("card", "straw", NEAR, ["lat * cos(yaw) + (dep + (lip + 0.012) * sin(ang)) * sin(yaw)", "y0 + (lip + 0.012) * cos(ang) + 0.05 * sin(ang)", "(dep + (lip + 0.012) * sin(ang)) * cos(yaw) - lat * sin(yaw)"], size=["2 * half / pn * (1.35 + 0.4 * rand(i * 7 + 3))", "hh_ + 0.05"], let=tuft_, turn=["-(90 + ang - 5 * rand(i * 7 + 4))", "yaw + tilt + 180", 0], count="shag > 0.02 ? per * kk : 0", when="half > 0.12 && (abs(lat) > dw / 2 + 0.25 || c > kd - 0.5 || form != 3 || sd != 0)", picture="lawn"),
     # the ridge: a saddle of straw held down by rods; a knot on a round roof; bundles and crossed poles in Japan
     sweep([["-rw", "-rw * tan(sl) + 0.05"], ["-rw * 0.96", "-rw * tan(sl) + 0.13"], [-0.1, 0.12], [0, 0.15], [0.1, 0.12], ["rw * 0.96", "-rw * tan(sl) + 0.13"], ["rw", "-rw * tan(sl) + 0.05"], [0, 0.02]][::-1], [["-rl", "hs", 0], ["rl", "hs", 0]], "ridge", ALL, let=dict(rw="0.42"), when="form < 2 && rl > 0.4"),
     prism(0.05, [[f"0.17 * {math.cos(math.radians(a)):.3f}", f"0.17 * {math.sin(math.radians(a)):.3f}"] for a in range(180, 361, 30)], ["-rl + (2 * rl) * (floor(i / 2) + 0.5) / ng", "hs - 0.41 * tan(sl) + 0.1", "q * 0.405"], "ridge", MID, let=dict(q="i % 2 == 0 ? 1 : -1"), turn=["q * (sl - 90)", 0, 0], count="form < 2 && rl > 0.4 ? 2 * ng : 0"),
     tube(0.013, [["-rl + 0.03", "hs - dz * tan(sl) + 0.135", "q * dz"], ["rl - 0.03", "hs - dz * tan(sl) + 0.135", "q * dz"]], [0, 0, 0], "wood", NEAR, let=dict(q="i % 2 == 0 ? 1 : -1", dz="i < 2 ? 0.14 : 0.36"), count="form < 2 && rl > 0.4 ? 4 : 0"),
     tube(0.011, [["x - 0.17 * v", "hs - 0.14 * tan(sl) + 0.145", "q * 0.14"], ["x + 0.17 * v", "hs - 0.36 * tan(sl) + 0.145", "q * 0.36"]], [0, 0, 0], "wood", NEAR, let=dict(q="i % 2 == 0 ? 1 : -1", v="i % 4 < 2 ? 1 : -1", x="-rl + 2 * rl * (floor(i / 4) + 0.5) / ng"), count="form < 2 && rl > 0.4 ? 4 * ng : 0"),
     lathe([[0, -0.1], [0.55, "-0.5 * tan(sl)"], [0.5, "-0.42 * tan(sl) + 0.08"], [0.2, 0.08], [0.13, 0.2], [0.19, 0.3], [0.17, 0.42], [0.05, 0.5], [0, 0.5]], [0, "hs - 0.02", 0], "ridge", ALL, when="form == 2 || (form == 0 && rl <= 0.4)"),
     *[lathe([[0.15, 0], [0.165, 0.02], [0.165, 0.05], [0.15, 0.07]], [0, "hs + 0.16", 0], "wood", NEAR, when="form == 2 || (form == 0 && rl <= 0.4)")],
     tube("0.2", [["-rl - 0.1", "hs + 0.04", 0], ["-rl * 0.5", "hs - 0.02", 0], ["rl * 0.5", "hs - 0.02", 0], ["rl + 0.1", "hs + 0.04", 0]], [0, 0, 0], "ridge", ALL, when="form >= 3 && rl > 0.1", bend=0.5),
     tube("0.035", [["x", "hs - 0.75", "-0.5 * v"], ["x", "hs + 0.42", "0.24 * v"]], [0, 0, 0], "wood", MID, let=dict(v="i % 2 == 0 ? 1 : -1", x="(-rl + 0.3) + (2 * rl - 0.6) * floor(i / 2) / (ng2 - 1) + v * 0.045"), count="form >= 3 && rl > 0.5 ? 2 * ng2 : 0"), tube(0.045, [["-rl - 0.05", "hs + 0.24", 0], ["rl + 0.05", "hs + 0.24", 0]], [0, 0, 0], "wood", MID, when="form == 4"),
     # the frame, seen from inside
     tube("0.045", [["x0", "ue(0.02)", "z0"], ["x0 + (x1 - x0) * ie(0.35)", "ue(0.35)", "z0 + (z1 - z0) * ie(0.35)"], ["x0 + (x1 - x0) * ie(0.7)", "ue(0.7)", "z0 + (z1 - z0) * ie(0.7)"], ["x1", "ue(0.985)", "z1"]], [0, 0, 0], "wood", NEAR, let=dict(sd="floor(i / nr) % 2", ph="(i % nr + 0.5) / nr", an="i * 360 / (2 * nr) + 360 / (4 * nr)", off="th * 0.95",
          x0=f"form == 2 || form == 3 ? cos(an) * (bb - off) + (cos(an) < 0 ? -1 : 1) * (aa - bb) : (2 * ph - 1) * (aa - 0.35)", z0="form == 2 || form == 3 ? sin(an) * (bb - off) : (sd ? -1 : 1) * (bb - off)", x1="form == 2 || form == 3 ? (cos(an) < 0 ? -1 : 1) * (aa - bb) + cos(an) * 0.05 : clamp(x0, -rl, rl)", z1="form == 2 || form == 3 ? sin(an) * 0.05 : (sd ? -1 : 1) * 0.05"), count="2 * nr"),
     tube(0.03, round_path(3, "gap2"), [0, "ue(u0)", 0], "wood", NEAR, let=dict(c="i + 1", u0="(i + 1) / 4.6", ra="aa - th * 1.12 - (aa - (aa - tb)) * ie(u0)", rb="bb - th * 1.12 - tb * ie(u0)", rr="form == 2 || form == 3 ? rb - 0.015 : 0.12", gap2="form == 3 && ue(u0) < 2 ? dw : 0"), count=f"{ringed} ? 4 : 0", when="rb > 0.15"),
     box("2 * aa - 0.3", 0.07, 0.07, [0, "ue(u_) - 0.02", "(i % 2 == 0 ? 1 : -1) * (bb - th * 1.12 - tb * u_)"], "wood", NEAR, let=dict(u_="(floor(i / 2) + 1) / 4.6"), count=f"{flat_} ? 8 : 0", grain="x"),
     # what stands under it: plates; the gable wall with its small windows; the doorway of an oca
     box("w", 0.14, 0.14, [0, 0, f"{sg} * (d / 2 - 0.07)"], "wood", MID, count="form == 3 || form == 2 ? 0 : 2", grain="x"), box(0.14, 0.14, "d - 0.28", [f"{sg} * (w / 2 - 0.07)", 0, 0], "wood", MID, count="form == 3 || form == 2 ? 0 : 2", grain="z"), lathe([["w / 2 - 0.16", 0], ["w / 2", 0], ["w / 2", 0.14], ["w / 2 - 0.16", 0.14], ["w / 2 - 0.16", 0]], [0, 0, 0], "wood", MID, when="form == 2"),
     *[prism(0.1, [["-d / 2", 0], ["d / 2", 0], ["d / 2", "yb"], [0, "hs - th / cos(sl) - 0.02"], ["-d / 2", "yb"]], [f"{ends} * (w / 2 - 0.05)", 0, 0], "body", ALL, turn=[0, 90, 0], joined=True, count=f"{flat_} && gh > 0.3 ? 2 : 0", let=dict(yb="max(0.01, hs - (d / 2) * tan(sl) - th / cos(sl) - 0.02)"), holes=[[["-gw / 2", "gy"], ["gw / 2", "gy"], ["gw / 2", "gy + gh"], ["-gw / 2", "gy + gh"]]])],
     *[box(a, b, c, [f"{ends} * (w / 2 - {o})", y, z], m, MID, count=f"{flat_} && gh > 0.3 ? 2 : 0") for a, b, c, y, z, m, o in ((0.02, "gh", "gw", "gy", 0, "paper_shoji", "0.06"), (0.14, 0.06, "gw + 0.12", "gy - 0.06", 0, "wood", "0.04"), (0.14, 0.06, "gw + 0.12", "gy + gh", 0, "wood", "0.04"), (0.12, "gh", 0.05, "gy", "gw / 2 + 0.025", "wood", "0.04"), (0.12, "gh", 0.05, "gy", "-gw / 2 - 0.025", "wood", "0.04"), (0.06, 0.025, "gw", "gy + gh * 0.5", 0, "wood", "0.045"))],
     box(0.06, "gh", 0.025, ["(i < 5 ? -1 : 1) * (w / 2 - 0.045)", "gy", "gw * ((i % 5 + 1) / 6 - 0.5)"], "wood", NEAR, count=f"{flat_} && gh > 0.3 ? 10 : 0"),
     box(0.05, 0.12, "2 * max(0.1, (hs - th / cos(sl) - yy - 0.12) / tan(sl)) - 0.05", [f"(i % 2 == 0 ? -1 : 1) * (w / 2 + 0.02)", "yy", 0], "wood", MID, let=dict(yy="i < 2 ? 0 : i < 4 ? gy - 0.18 : gy + gh + 0.06"), count=f"form == 4 && gh > 0.3 ? 6 : 0", grain="z"),
     *[cyl(0.06, "yd + 0.05", [f"{s} * (dw / 2 - 0.02)", 0, "bb - tb * (1 - cos(88 * kd / kk)) - 0.1"], "wood", MID, when="form == 3") for s in (1, -1)], *[tube(0.05, [[f"{s} * (dw / 2 - 0.02)", 0, "bb - 0.02"], [f"{s} * (dw / 2 - 0.02)", "yd * 0.55", "bb - tb * (1 - cos(44 * kd / kk)) + 0.02"], [f"{s} * (dw / 2 - 0.02)", "yd", "bb - tb * (1 - cos(88 * kd / kk)) + 0.02"]], [0, 0, 0], "wood", MID, when="form == 3") for s in (1, -1)],
     tube(0.06, [["-dw / 2 - 0.15", "yd - 0.05", "bb - tb * (1 - cos(88 * kd / kk)) + 0.03"], ["dw / 2 + 0.15", "yd - 0.05", "bb - tb * (1 - cos(88 * kd / kk)) + 0.03"]], [0, 0, 0], "wood", MID, when="form == 3")],
    dict(e_="form == 3 ? 0 : eave", hd="form == 2 ? w / 2 : d / 2", bb="hd + e_", aa="form == 2 ? bb : w / 2 + e_", th="min(thick, hd * 0.2)", tb="form == 2 || form == 3 ? bb - 0.03 : bb - 0.02", hs="h - (form == 2 ? 0.48 : form == 4 ? 0.42 : form == 3 ? 0.4 : 0.15)", sl0="atan2(hs - 0.35, bb)", ye="form == 3 ? 0 : max(th * cos(sl0) + 0.03, th / cos(sl0) + 0.16 - e_ * tan(sl0))", sl="form == 3 ? 20 : atan2(hs - ye, tb)", rl="form == 1 || form == 4 ? aa : form == 2 ? 0 : max(0.02, aa - bb)",
         kk="clamp(round(sqrt(tb * tb + hs * hs) / 0.55), 5, 11)", dw="1.1", kd="max(1, round(kk * atan2(min(0.95, 1.85 / hs), sqrt(1 - pow(min(0.95, 1.85 / hs), 2))) / 88))", yd="hs * sin(88 * kd / kk)", per="max(8, 2 * floor(min(400 / kk, 4 * (aa + bb) / 0.42) / 2))", pa="max(2, round(per / 2 * aa / (aa + bb)))", pb="max(1, per / 2 - pa)", ng="max(3, min(24, round(2 * rl / 0.36)))", ng2="max(2, min(12, round(2 * rl / 1.1)))", nr="max(5, min(16, round((aa + bb) / 0.75)))", gw="form == 4 ? min(2, d * 0.3) : min(1, d * 0.2)", gh="clamp((hs - th / cos(sl)) * 0.3, 0, 1.2)", gy="(hs - th / cos(sl)) * 0.24"),
    over=2.4, below=0.05, loose=True, facts=[fact("slope", "Inclinação", "Slope", "sl", "deg"), fact("straw_t", "Espessura da palha", "Thickness of the straw", "th", "m")])
thatch = eval(re.sub(r"\bue\(((?:[^()]|\([^()]*\))*)\)", lambda m: "(" + UP(m[1]) + f" - th * 1.02 * (form == 3 ? sin(88 * ({m[1]})) : cos(sl)))", re.sub(r"\bie\(((?:[^()]|\([^()]*\))*)\)", lambda m: f"(form == 3 ? 1 - cos(88 * ({m[1]})) : ({m[1]}))", repr(thatch))))

ALL_OF = [thatch]
if __name__ == "__main__":
    save(*ALL_OF)
