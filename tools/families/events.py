"""city.events, what gathers a crowd: stage, tents, circus, tickets. Usage: python tools/families/events.py"""
import math

from lib import *
from farm import hoop, lean, slopes
from leisure_b import D, H, M, METAL, W, fore, side
from facade import S
from parts import on
from ride_roller_coaster import facing

TARP = lambda id, pt, en, d, when=None: stuff(id, pt, en, d, "tarp fabric", when)
PAINT = lambda id, pt, en, d, when=None: stuff(id, pt, en, d, "paint metal", when)
BULBS = ["bulb_amber", "led_red", "led_green", "led_blue", "bulb_rose"]
cs = lambda a: f"{math.cos(math.radians(a)):.5f}"
sn = lambda a: f"{math.sin(math.radians(a)):.5f}"
which = lambda k: f"(({k}) % 2 == 0 ? -1 : 1)"


def truss(axis, long, at, m, many="1", own=None, s="0.3", when=None, faces=2):
    """Square trusses of tube, `long` from `at` along x, y or z: four chords and the lacing between them, in pieces of about 2.5 m, on `faces` of them. `kk` tells which one."""
    put = {"x": lambda a, b, c: [a, b, c], "y": lambda a, b, c: [b, a, c], "z": lambda a, b, c: [b, c, a]}[axis]
    pieces, half = f"clamp(round(({long}) / 2.5), 1, 7)", f"({s}) / 2"
    chord = [f"{which('i')} * {half}", f"(i % 4 < 2 ? -1 : 1) * {half}"]
    out = [bar(0.024, [put(0, *chord), put(long, *chord)], at, m, MID, let=dict(kk="floor(i / 4)", **(own or {})), count=f"({many}) * 4", when=when), bar(0.07, [put(0, 0, 0), put(long, 0, 0)], at, m, FAR, let=dict(kk="i", **(own or {})), count=many, when=when)]
    laced = dict(kk=f"floor(i / ({faces} * {pieces}))", **(own or {}), j_=f"i % ({faces} * {pieces})", f_=f"j_ < {pieces} ? 1 : -1", pl_=f"({long}) / {pieces}", o_=f"j_ % {pieces} * pl_")
    lace = lambda t, way: put(f"o_ + pl_ * {t}", f"{way} * {half}", f"f_ * {half}")
    out.append(bar(0.011, [lace(t, w) for t, w in ((0, -1), (0.25, 1), (0.5, -1), (0.75, 1), (1, -1))], at, m, NEAR, let=laced, count=f"({many}) * {faces} * {pieces}", when=when))
    out.append(bar(0.013, [lace(0, -1), lace(0.5, 1), lace(1, -1)], at, m, [1, 1], let=laced, count=f"({many}) * {faces} * {pieces}", when=when))
    return out


def pleats(long, tall, at, m, many="1", yaw="0", **k):
    """Hanging cloth in soft folds, in pieces of about 1.2 m along x from the middle `at`; `kk` tells which cloth. Flat from afar."""
    x, y, z = at
    n = f"max(1, round(({long}) / 1.2))"
    fold = ((-0.5, 0.012), (-0.33, 0.045), (-0.17, 0.0), (0, 0.045), (0.17, 0.0), (0.33, 0.045), (0.5, 0.012))
    let = dict(kk=f"floor(i / {n})", pw_=f"({long}) / {n}", u_=f"-({long}) / 2 + pw_ * (i % {n} + 0.5)")
    kw = dict(let=let, count=f"({many}) * {n}", **k)
    return [prism(tall, [[f"pw_ * {t}", -d] for t, d in fold] + [[f"pw_ * {t}", 0.014 - d] for t, d in fold[::-1]], [f"({x}) + u_ * cos({yaw})", f"({y}) + ({tall}) / 2", f"({z}) - u_ * sin({yaw})"], m, NEAR, turn=[-90, yaw, 0], **kw), box("pw_", tall, 0.03, [f"({x}) + u_ * cos({yaw})", y, f"({z}) - u_ * sin({yaw})"], m, FROM_MID, turn=[0, yaw, 0], hide="top bottom left right", **kw)]


# ------------------------------------------------------------------ stage
tx = "(tw_ / 2 - 0.2)"  # the towers beside the deck


def par(many, x, y, z, tilt):
    """Lamps hung under a truss, each with its lens."""
    face = [x, f"({y}) + 0.243 * cos({tilt}) - 0.002", f"({z}) + 0.243 * sin({tilt})"]
    return [box(0.19, 0.24, 0.19, [x, f"({y}) + 0.12 * cos({tilt}) - 0.12", f"({z}) + 0.12 * sin({tilt})"], "plastic_black", NEAR, count=many, turn=[tilt, 0, 0], round=0.005), box(0.2, 0.24, 0.2, [x, f"{y} - 0.24", z], "plastic_black", [1, 1], count=many), box(0.165, 0.004, 0.165, face, ["led_red", "led_blue", "lamp_strip", "led_green", "bulb_amber"], NEAR, count=many, turn=[tilt, 0, 0]),
            bar(0.012, [[-0.12, 0, 0], [-0.12, 0.2, 0], [0.12, 0.2, 0], [0.12, 0, 0]], [x, f"({y}) - 0.1", z], "iron_black", NEAR, count=many)]


SKY = (("screen_blue", ((-0.49, 0.02), (0.49, 0.02), (0.49, 0.3), (0.2, 0.52), (-0.12, 0.22), (-0.49, 0.46))), ("screen_orange", ((-0.49, 0.02), (0.3, 0.02), (-0.05, 0.3), (-0.3, 0.12), (-0.49, 0.22))), ("screen_sun", tuple((0.24 + 0.085 * math.cos(math.radians(a)), 0.72 + 0.151 * math.sin(math.radians(a))) for a in range(0, 360, 24))))


def wall_of_light(w, h, y, z, cols, rows):
    """A wall of LED panels with an invented landscape on it: `y` its foot, `z` its face."""
    return [box(w, h, 0.12, [0, y, f"{z} - 0.06"], "plastic_black", ALL, round=0.004), box(f"{w} - 0.02", f"{h} - 0.02", 0.004, [0, f"{y} + 0.01", f"{z} + 0.0015"], "screen_deep", ALL, hide="back"), *[prism(0.003, [[f"({w}) * {a}", f"({h}) * {b}"] for a, b in pts], [0, y, f"{z} + {0.0045 + 0.0012 * n:.4f}"], m, ALL) for n, (m, pts) in enumerate(SKY)],
            box(0.003, f"{h} - 0.02", 0.001, [f"-({w}) / 2 + ({w}) * (i + 1) / ({cols})", f"{y} + 0.01", f"{z} + 0.0095"], "shadow_gap", NEAR, count=f"({cols}) - 1", hide="back"), box(f"{w} - 0.02", 0.003, 0.001, [0, f"{y} + ({h}) * (i + 1) / ({rows})", f"{z} + 0.0095"], "shadow_gap", NEAR, count=f"({rows}) - 1", hide="back")]


arr_x = "(floor(i / arr) == 0 ? -1 : 1) * xs_"
stage = recipe("event_stage", "Event stage", M + "stage with an opening of 8 to 16 m by 6 to 12 m deep in modules of 2.00 x 1.00 m, floor at 1.00 to 1.60 m, aluminium truss of 30 cm, 5 to 8 m clear under the roof, loudspeakers in columns on both sides", ["w", "h", "d + 0.7"],
    [W(13.6, 8, 24), D(7.6, 5, 14), H(7.6, 5.8, 12), length("deck", "Altura do piso", "Deck height", 1.2, 0.6, 1.8), choice("back", "No fundo", "At the back", "screen", ("open", "Aberto", "Open"), ("cloth", "Cortina preta", "Black curtain"), ("screen", "Telão", "Video wall")), switch("sound", "Colunas de som", "Line arrays", True), switch("gear", "Microfone e retornos", "Microphone and monitors", True), TARP("cloth", "Lona da cobertura", "Roof canvas", "tarp_blue"), stuff("skirt", "Saia do palco", "Stage skirt", "tarp_black", "tarp fabric"), METAL("alu_natural", "Treliça", "Truss")],
    [# the deck: modules on legs, a skirt in front and at the sides, steps at one end
     box("bw / nx - 0.008", 0.1, "d / nz - 0.008", ["-bw / 2 + bw * (i % nx + 0.5) / nx", "deck - 0.1", "-d / 2 + d * (floor(i / nx) + 0.5) / nz"], "ply_film", MID, count="nx * nz", hide="bottom", joined=True), box("bw", 0.1, "d", [0, "deck - 0.1", 0], "ply_film", FAR), box("bw + 0.02", 0.12, 0.02, [0, "deck - 0.119", "d / 2 + 0.011"], "metal", MID, round=0.003), box(0.02, 0.12, "d", [f"{side} * (bw / 2 + 0.011)", "deck - 0.119", 0], "metal", MID, count=2, round=0.003),
     box(0.05, "deck - 0.11", 0.05, ["-bw / 2 + 0.15 + (bw - 0.3) * (i % (nx + 1)) / nx", 0, "i > nx ? 0.15 - d / 2 : 0"], "metal", MID, count="2 * nx + 2", hide="top bottom"), pleats("bw - 0.02", "deck - 0.14", [0, 0.015, "d / 2 - 0.05"], "skirt"), pleats("d - 0.12", "deck - 0.14", [f"{which('kk')} * (bw / 2 - 0.05)", 0.015, 0], "skirt", many="2", yaw="(kk == 0 ? -90 : 90)"),
     box(1.1, 0.05, 1.05, ["bw / 2 + 0.6", "deck - 0.05", "stz"], "ply_film", ALL, round=0.004), box(1.02, 0.035, 0.26, ["bw / 2 + 0.6", "deck - (i + 1) * deck / (steps + 1) - 0.035", "stz - 0.66 - 0.27 * i"], "ply_film", MID, count="steps", round=0.003), bar(0.03, [[0, "deck - 0.09", "stz - 0.5"], [0, 0.04, "stz - 0.56 - 0.27 * steps"]], [f"bw / 2 + 0.6 + {side} * 0.48", 0, 0], "metal", MID, count=2), box(0.05, "deck - 0.05", 0.05, [f"bw / 2 + 0.6 + {side} * 0.48", 0, "stz + 0.45"], "metal", MID, count=2),
     tube(0.02, [[0, "deck", "stz + 0.48"], [0, "deck + 1", "stz + 0.48"], [0, "deck + 1", "stz - 0.5"], [0, 1.05, "stz - 0.5 - 0.27 * steps"], [0, 0.12, "stz - 0.5 - 0.27 * steps"]], ["bw / 2 + 1.13", 0, 0], "metal", MID),
     # towers on plates, trusses round the roof and one across for the lamps
     box(0.7, 0.03, 0.7, [f"{side} * {tx}", 0, "(floor(i / 2) / (deep_ - 1) - 0.5) * (d + 0.1)"], "metal", MID, count="2 * deep_"), truss("y", "yr", [f"{which('kk')} * {tx}", 0.03, "(floor(kk / 2) / (deep_ - 1) - 0.5) * (d + 0.1)"], "metal", many="2 * deep_"), truss("x", f"2 * {tx} - 0.3", [f"0.15 - {tx}", "yr - 0.15", "(kk / 2 - 0.5) * (d + 0.1)"], "metal", many="3", faces=1), truss("z", "d - 0.2", [f"{which('kk')} * {tx}", "yr - 0.15", "0.1 - d / 2"], "metal", many="2", faces=1),
     # an arched canvas on three ribs, closed in front by a scrim
     prism("d + 0.5", [[f"{cs(a)} * tw_ / 2", f"yr + 0.06 + {sn(a)} * rise_"] for a in range(0, 181, 15)] + [[f"{cs(a)} * (tw_ / 2 - 0.02)", f"yr + 0.04 + {sn(a)} * (rise_ - 0.01)"] for a in range(180, -1, -15)], [0, 0, 0], "cloth", ALL), bar(0.028, [[f"{cs(a)} * (tw_ / 2 - 0.09)", f"yr + {sn(a)} * (rise_ - 0.03)", 0] for a in range(0, 181, 30)], [0, 0, "(i / 2 - 0.5) * (d + 0.1)"], "metal", NEAR, count=3),
     prism(0.012, [[f"{cs(a)} * (tw_ / 2 - 0.02)", f"yr + 0.05 + {sn(a)} * (rise_ - 0.01)"] for a in range(0, 181, 15)] + [["0.02 - tw_ / 2", "yr - 0.42"], ["-tw_ / 4", "yr - 0.36"], [0, "yr - 0.34"], ["tw_ / 4", "yr - 0.36"], ["tw_ / 2 - 0.02", "yr - 0.42"]], [0, 0, "d / 2 + 0.24"], "cloth", ALL),
     # the back of the stage
     pleats(f"2 * {tx} - 0.36", "yr - deck - 0.34", [0, "deck + 0.02", "-d / 2 + 0.24"], "tarp_black", when="back == 1"),
     on("back == 2", [wall_of_light("sw_", "sh_", "deck + 0.35", "-d / 2 + 0.41", "cols", "rows"), box(0.08, 0.36, 0.3, ["-sw_ / 2 + 0.3 + (sw_ - 0.6) * i / 3", "deck", "-d / 2 + 0.33"], "metal", MID, count=4)]),
     # lamps on the front and on the middle truss
     par("lamps", "-tw_ / 2 + 0.7 + (tw_ - 1.4) * i / (lamps - 1)", "yr - 0.4", "d / 2 + 0.05", "152"), box(0.2, 0.26, 0.2, ["-tw_ / 2 + 0.7 + (tw_ - 1.4) * i / (lamps - 1)", "yr - 0.62", 0], "plastic_black", MID, count="lamps", turn=[-14, 0, 0], round=0.004), box(0.17, 0.004, 0.17, ["-tw_ / 2 + 0.7 + (tw_ - 1.4) * i / (lamps - 1)", "yr - 0.623", 0.033], ["led_blue", "bulb_rose", "lamp_strip"], NEAR, count="lamps", turn=[-14, 0, 0]),
     # two columns of loudspeakers, each box leaning a little more than the one above; the low ones on the ground
     on("sound", [box(0.95, 0.27, 0.6, [arr_x, "yr - 0.45 - 0.29 * (i % arr + 1)", "d / 2 - 0.35 - 0.004 * pow(i % arr, 2.2)"], "plastic_black", MID, count="2 * arr", turn=["pow(i % arr, 1.6) * 0.8", 0, 0], round=0.006), box(0.87, 0.2, 0.012, [arr_x, "yr - 0.415 - 0.29 * (i % arr + 1) - 0.3 * sin(pow(i % arr, 1.6) * 0.8)", "d / 2 - 0.05 - 0.004 * pow(i % arr, 2.2) - 0.3 * (1 - cos(pow(i % arr, 1.6) * 0.8))"], "graphite", NEAR, count="2 * arr", turn=["pow(i % arr, 1.6) * 0.8", 0, 0]),
                  box(0.95, "0.29 * arr", 0.62, [f"{side} * xs_", "yr - 0.45 - 0.29 * arr", "d / 2 - 0.42"], "plastic_black", FAR, count=2), box(1.26, 1.45, 0.8, [f"{side} * xs_", 0, "d / 2 - 0.12"], "plastic_black", FAR, count=2),
                  truss("y", "yr", [f"{which('kk')} * xs_", 0.03, "d / 2 - 1.05"], "metal", many="2"), truss("z", 0.95, [f"{which('kk')} * xs_", "yr - 0.18", "d / 2 - 0.9"], "metal", many="2"), box(0.9, 0.03, 0.9, [f"{side} * xs_", 0, "d / 2 - 1.05"], "metal", MID, count=2),
                  box(0.62, 0.72, 0.8, [f"{side} * xs_ + (i % 4 < 2 ? -0.32 : 0.32)", "floor(i / 4) * 0.73 + 0.005", "d / 2 - 0.12"], "plastic_black", MID, count=8, round=0.006), box(0.55, 0.62, 0.012, [f"{side} * xs_ + (i % 4 < 2 ? -0.32 : 0.32)", "floor(i / 4) * 0.73 + 0.05", "d / 2 + 0.281"], "graphite", NEAR, count=8)]),
     # monitors, a microphone, a riser for the drums
     on("gear", [profile([[-0.24, 0], [0.24, 0], [0.24, 0.38], [0.05, 0.38], [-0.24, 0.1]], 0.62, ["(i - (wedges - 1) / 2) * 1.9", "deck", "d / 2 - 0.55"], "plastic_black", MID, count="wedges", round=0.01), cyl(0.12, 0.015, [0, "deck", "d / 2 - 1.35"], "iron_black", NEAR), cyl(0.011, 1.5, [0, "deck + 0.01", "d / 2 - 1.35"], "iron_black", MID), tube(0.016, [[0, 0, 0], [0, 0.05, 0.15]], [0, "deck + 1.5", "d / 2 - 1.36"], "steel_brushed", MID), cyl(0.022, 0.07, [0, "deck + 1.52", "d / 2 - 1.19"], "graphite", NEAR, top=0.03, turn=[70, 0, 0]),
                 box("min(3, bw * 0.3)", 0.4, "rd_", [0, "deck + 0.001", "-d / 2 + 0.7 + rd_ / 2"], "ply_film", ALL, faces=dict(top="carpet_graphite"), round=0.006), box("min(3, bw * 0.3) + 0.01", 0.05, "rd_ + 0.01", [0, "deck + 0.33", "-d / 2 + 0.7 + rd_ / 2"], "metal", NEAR, round=0.003)])],
    dict(tw_="w - (sound ? 2.6 : 1.5)", bw="tw_ - 0.8", xs_="w / 2 - 0.66", rise_="clamp(tw_ * 0.11, 0.7, 2)", yr="h - rise_ - 0.08", nx="clamp(round(bw / 2.8), 2, 6)", nz="clamp(round(d / 2.6), 2, 4)", steps="max(2, round(deck / 0.2) - 1)", stz="0.02 * d", deep_="d > 9.5 ? 3 : 2", rd_="min(2.2, d * 0.3)", sw_="min(bw * 0.62, (yr - deck - 1.1) * 1.78)", sh_="sw_ / 1.78", cols="max(4, round(sw_ / 0.5))", rows="max(3, round(sh_ / 0.5))", lamps="clamp(round(tw_ / 1.3), 5, 9)", arr="clamp(floor((yr - 2.6) / 0.36), 4, 9)", wedges="max(2, round(bw / 3.4))"),
    clear=dict(front=3), over=0.12, lights=[dict(at=["-tw_ / 2 + tw_ * (i + 0.5) / 4", "yr - 0.8", "d / 2 - 0.2"], count=4, lumens=9000, kelvin="i % 2 == 0 ? 3200 : 9000", cone=70, turn=[25, 0, 0])], anchors=[anchor("singer", "stand", [0, "deck", "d / 2 - 1.7"], 0), anchor("stairs", "walk", ["bw / 2 + 0.6", 0, "stz - 0.75 - 0.27 * steps"], 0)],
    facts=[fact("area", "Área do palco", "Stage area", "bw * d", "m2"), fact("clear", "Altura livre", "Clear height", "yr - deck - 0.7", "m"), fact("lamps", "Refletores", "Lamps", "2 * lamps")])

# ------------------------------------------------------------------ party tent
HAT = ((1, 0), (0.74, 0.083), (0.52, 0.265), (0.33, 0.5), (0.17, 0.751), (0.035, 1.0))  # share of the half width, share of the height: a witch's hat
FINE_HAT = tuple((round(1 - 0.965 * k / 10, 4), round((k / 10) ** 1.9, 4)) for k in range(11))  # the same curve in smaller steps, for a tent of few modules
CELL = lambda n: dict(cell=f"floor(i / {n})", q_=f"i % {n}", mx_="-wt / 2 + mw * (cell % nmx + 0.5)", mz_="-dt_ / 2 + md * (floor(cell / nmx) + 0.5)")
SIDE4 = dict(a_="q_ % 2 == 0 ? mw / 2 : md / 2", b_="q_ % 2 == 0 ? md / 2 : mw / 2")  # a side of a module: half its width, how far out it stands
RIM = dict(front_="i < 2 * vx", f_="front_ ? floor(i / vx) : floor((i - 2 * vx) / vz)", j_="front_ ? i % vx : (i - 2 * vx) % vz", vw="front_ ? wt / vx : dt_ / vz", yaw_="front_ ? f_ * 180 : 90 + f_ * 180", u_="(front_ ? wt : dt_) * ((j_ + 0.5) / (front_ ? vx : vz) - 0.5)", out_="front_ ? dt_ / 2 : wt / 2")  # one scallop of the edge, all round
LEG = dict(front_="i < 2 * nmx + 2", f_="i % 2 == 0 ? 1 : -1", k_="floor((front_ ? i : i - 2 * nmx - 2) / 2)")
PANE = dict(back_="i < nmx", k_="back_ ? i : (i - nmx) % nmz", s_="i < nmx + nmz ? -1 : 1", pw_="back_ ? mw : md")
tent = recipe("tent", "Party tent", M + "tent of 3.00 x 3.00 to 10.00 x 10.00 m per module, clear height of 2.40 to 3.00 m, peak at 4.50 to 6.00 m, scalloped valance of 25 to 30 cm, stakes of 60 cm with a strap at 45 degrees", ["w", "h", "d"],
    [W(7.4, 4.2, 22), D(7.4, 4.2, 16), H(4.9, 3.6, 7.5, "Altura do bico", "Peak height"), choice("form", "Cobertura", "Roof", "peak", ("peak", "Chapéu de bruxa", "Witch's hat"), ("gable", "Duas águas", "Gable")), length("eave", "Pé-direito", "Eaves height", 2.5, 2.1, 3.5, step=0.05), choice("walls", "Fechamento", "Sides", "back", ("none", "Aberta", "Open"), ("back", "Fundo e lados com janela", "Back and sides, with windows"), ("all", "Fechada, com cortina na frente", "Closed, with a curtain in front")), switch("strings", "Luzes por dentro", "Lights inside", True), TARP("cloth", "Lona", "Canvas", "tarp_white"), TARP("edge", "Sanefa", "Valance", "tarp_red"), METAL("alu_white", "Tubos", "Tubes")],
    [*[sheet(0.005, [[f"-a_ * {u0}", f"ye + rt * {y0}", f"b_ * {u0}"], [f"a_ * {u0}", f"ye + rt * {y0}", f"b_ * {u0}"], [f"a_ * {u1}", f"ye + rt * {y1}", f"b_ * {u1}"], [f"-a_ * {u1}", f"ye + rt * {y1}", f"b_ * {u1}"]], ["mx_", 0, "mz_"], "cloth", ALL, let=dict(CELL(4), **SIDE4), count=f"form == 0 && nmx * nmz {few} ? 4 * nmx * nmz : 0", turn=[0, "q_ * 90", 0]) for hat, few in ((FINE_HAT, "< 4"), (HAT, "> 3")) for (u0, y0), (u1, y1) in zip(hat, hat[1:])],
     # the pole under each peak, held by crossed cables; its cap and pennant
     on("form == 0", [bar(0.006, [[0, "ye + 0.33", 0], ["(q_ % 2 == 0 ? -1 : 1) * (mw / 2 - 0.07)", "ye - 0.045", "(q_ < 2 ? 1 : -1) * (md / 2 - 0.07)"]], ["mx_", 0, "mz_"], "steel", NEAR, let=CELL(4), count="4 * nmx * nmz"), cyl(0.045, "h - 0.55 - ye - 0.3", ["-wt / 2 + mw * (i % nmx + 0.5)", "ye + 0.3", "-dt_ / 2 + md * (floor(i / nmx) + 0.5)"], "metal", MID, count="nmx * nmz"), lathe([["mw * 0.022 + 0.03", -0.03], ["mw * 0.022 + 0.03", 0.02], [0.03, 0.1], [0.03, 0.2], [0, 0.22]], ["-wt / 2 + mw * (i % nmx + 0.5)", "h - 0.5", "-dt_ / 2 + md * (floor(i / nmx) + 0.5)"], "edge", ALL, count="nmx * nmz"), cyl(0.012, 0.3, ["-wt / 2 + mw * (i % nmx + 0.5)", "h - 0.3", "-dt_ / 2 + md * (floor(i / nmx) + 0.5)"], "metal", MID, count="nmx * nmz"),
                      prism(0.004, [[0.01, -0.1], [0.36, 0.01], [0.01, 0.12]], ["-wt / 2 + mw * (i % nmx + 0.5)", "h - 0.125", "-dt_ / 2 + md * (floor(i / nmx) + 0.5)"], "edge", MID, count="nmx * nmz", turn=[0, 20, 0])]),
     on("form == 1", [slopes("dt_ / 2 + 0.02", "ye", "0", "h - 0.03", "wt", "cloth", along="x", t="0.01"), bar(0.03, [[0, "ye - 0.06", "dt_ / 2 - 0.05"], [0, "h - 0.1", 0], [0, "ye - 0.06", "0.05 - dt_ / 2"]], ["-wt / 2 + 0.05 + (wt - 0.1) * i / nmx", 0, 0], "metal", MID, count="nmx + 1"), bar(0.022, [["-wt / 2 + 0.05", 0, 0], ["wt / 2 - 0.05", 0, 0]], [0, "h - 0.1", 0], "metal", MID), profile([["-dt_ / 2", "ye"], ["dt_ / 2", "ye"], [0, "h - 0.045"]], 0.008, [f"{side} * (wt / 2 - 0.012)", 0, 0], "cloth", ALL, count=2), bar(0.02, [["-wt / 2 + 0.05", 0, 0], ["wt / 2 - 0.05", 0, 0]], [0, "(ye + h) / 2 - 0.09", f"{side} * dt_ / 4"], "metal", NEAR, count=2)]),
     # the frame at the eaves and its legs on plates
     bar(0.034, [["-wt / 2 + 0.05", 0, 0], ["wt / 2 - 0.05", 0, 0]], [0, "ye - 0.045", "-dt_ / 2 + 0.05 + (dt_ - 0.1) * i / nmz"], "metal", ALL, count="nmz + 1"), bar(0.034, [[0, 0, "0.05 - dt_ / 2"], [0, 0, "dt_ / 2 - 0.05"]], ["-wt / 2 + 0.05 + (wt - 0.1) * i / nmx", "ye - 0.0455", 0], "metal", ALL, count="nmx + 1"),
     box(0.075, "ye - 0.08", 0.075, ["(front_ ? -wt / 2 + 0.05 + (wt - 0.1) * k_ / nmx : f_ * (wt / 2 - 0.05))", 0.01, "(front_ ? f_ * (dt_ / 2 - 0.05) : -dt_ / 2 + 0.05 + (dt_ - 0.1) * (k_ + 1) / nmz)"], "metal", ALL, let=LEG, count="legs", round=0.006), box(0.24, 0.012, 0.24, ["(front_ ? -wt / 2 + 0.05 + (wt - 0.1) * k_ / nmx : f_ * (wt / 2 - 0.05))", 0, "(front_ ? f_ * (dt_ / 2 - 0.05) : -dt_ / 2 + 0.05 + (dt_ - 0.1) * (k_ + 1) / nmz)"], "steel", MID, let=LEG, count="legs", round=0.003),
     # the valance in waves
     prism(0.006, [*[[f"vw * {0.5 * math.cos(math.radians(a)):.4f}", f"-0.17 + 0.1 * {math.sin(math.radians(a)):.4f}"] for a in range(180, 361, 30)], ["vw * 0.5", 0], ["-vw * 0.5", 0]], ["cos(yaw_) * u_ + sin(yaw_) * (out_ + 0.004)", "ye + 0.01", "cos(yaw_) * (out_ + 0.004) - sin(yaw_) * u_"], ["edge", "cloth"], MID, let=RIM, count="2 * vx + 2 * vz", pick="i % 2", turn=[0, "yaw_", 0]), box("i < 2 ? wt : 0.008", 0.13, "i < 2 ? 0.008 : dt_", ["i < 2 ? 0 : (i == 2 ? -1 : 1) * wt / 2", "ye - 0.12", "i < 2 ? (i == 0 ? -1 : 1) * dt_ / 2 : 0"], "edge", FAR, count=4),
     # straps down to stakes at the corners
     bar(0.012, [[0, "ye - 0.06", 0], ["(i % 2 == 0 ? -1 : 1) * 0.62", 0.12, "(i < 2 ? 1 : -1) * 0.62"]], [f"{side} * wt / 2", 0, f"{fore} * dt_ / 2"], "strap_orange", ALL, count=4), tube(0.014, [[0, 0, 0], ["(i % 2 == 0 ? -1 : 1) * -0.06", 0.3, "(i < 2 ? 1 : -1) * -0.06"]], [f"{side} * (wt / 2 + 0.66)", -0.05, f"{fore} * (dt_ / 2 + 0.66)"], "steel", MID, count=4), box(0.05, 0.09, 0.05, [f"{side} * (wt / 2 + 0.3)", "ye * 0.5 - 0.05", f"{fore} * (dt_ / 2 + 0.3)"], "steel", NEAR, count=4, round=0.004),
     # the sides: cloth with arched windows of clear film, a curtain in front
     on("walls > 0", [prism(0.006, [["-pw_ / 2", 0.03], ["pw_ / 2", 0.03], ["pw_ / 2", "ye - 0.08"], ["-pw_ / 2", "ye - 0.08"]], ["back_ ? -wt / 2 + pw_ * (k_ + 0.5) : s_ * (wt / 2 - 0.004)", 0, "back_ ? 0.004 - dt_ / 2 : -dt_ / 2 + pw_ * (k_ + 0.5)"], "cloth", ALL, let=PANE, count="nmx + 2 * nmz", turn=[0, "back_ ? 0 : 90", 0],
                            holes=[[["-pw_ * 0.3", 0.85], ["pw_ * 0.3", 0.85], ["pw_ * 0.3", "ye - 0.85"], ["pw_ * 0.21", "ye - 0.56"], [0, "ye - 0.44"], ["-pw_ * 0.21", "ye - 0.56"], ["-pw_ * 0.3", "ye - 0.85"]]]), box("back_ ? pw_ * 0.6 : 0.002", "ye - 1.29", "back_ ? 0.002 : pw_ * 0.6", ["back_ ? -wt / 2 + pw_ * (k_ + 0.5) : s_ * (wt / 2 - 0.009)", 0.85, "back_ ? 0.009 - dt_ / 2 : -dt_ / 2 + pw_ * (k_ + 0.5)"], "film_wrap", ALL, let=PANE, count="nmx + 2 * nmz"),
                      box("back_ ? 0.025 : 0.004", "ye - 1.29", "back_ ? 0.004 : 0.025", ["back_ ? -wt / 2 + pw_ * (k_ + 0.5) : s_ * (wt / 2 - 0.0115)", 0.85, "back_ ? 0.0115 - dt_ / 2 : -dt_ / 2 + pw_ * (k_ + 0.5)"], "cloth", MID, let=PANE, count="nmx + 2 * nmz")]),
     on("walls == 2", [pleats("wt / 2 - 0.12", "ye - 0.14", ["(kk == 0 ? -1 : 1) * (wt / 4 - 0.02)", 0.03, "dt_ / 2 - 0.1"], "cloth", many="2", moves="curtain")]),
     # a cord of lamps under each ridge
     on("strings", [tube(0.004, [[f"wt * {t / 8 - 0.5}", f"-0.55 * {4 * t / 8 * (1 - t / 8):.4f}", 0] for t in range(9)], [0, "ye - 0.1", "-dt_ / 2 + md * (i + 0.5)"], "plastic_black", MID, count="nmz"), lathe([[0, -0.105], [0.036, -0.07], [0.012, 0]], ["wt * (u_ - 0.5)", "ye - 0.1 - 2.2 * u_ * (1 - u_)", "-dt_ / 2 + md * (floor(i / nlamp) + 0.5)"], "bulb_warm", MID, let=dict(u_="(i % nlamp + 0.5) / nlamp"), count="nmz * nlamp")])],
    dict(wt="w - 1.4", dt_="d - 1.4", ye="min(eave, h - 1)", rt="h - 0.5 - ye", nmx="max(1, round(wt / 5.6))", nmz="form == 0 ? max(1, round(dt_ / 5.6)) : max(1, round(dt_ / 4))", mw="wt / nmx", md="dt_ / nmz", legs="2 * nmx + 2 + 2 * (nmz - 1)", vx="max(4, round(wt / 0.5))", vz="max(4, round(dt_ / 0.5))", nlamp="clamp(round(wt), 4, 12)"),
    below=0.07, over=0.05, moving=[dict(id="curtain", name=two("Cortina da frente", "Front curtain"), kind="slide", axis=["i < n / 2 ? -1 : 1", 0, 0], each="walls == 2 ? 2 * max(1, round((wt / 2 - 0.12) / 1.2)) : 0", open="(i < n / 2 ? i : n - 1 - i) * (wt / 2 - 0.12) / (n / 2) * 0.8", seconds=2)],
    lights=[dict(at=["-wt / 2 + mw * (i % nmx + 0.5)", "ye - 0.75", "-dt_ / 2 + md * (floor(i / nmx) + 0.5)"], count="min(8, nmx * nmz)", lumens=1500, kelvin=2700, when="strings")], anchors=[anchor("in", "stand", [0, 0, 0], 0)], facts=[fact("area", "Área coberta", "Covered area", "wt * dt_", "m2"), fact("seats", "Pessoas sentadas à mesa", "People seated at tables", "floor(wt * dt_ / 1.3)")])

# ------------------------------------------------------------------ circus
BIG_TOP = ((1, 0), (0.78, 0.12), (0.52, 0.33), (0.28, 0.6), (0.1, 0.87), (0.02, 1))  # share of the radius, share of the height: canvas hung from the masts
SHELL = [[f"rt * {a} + 0.012", f"hw + rise_ * {b}"] for a, b in BIG_TOP] + [[f"rt * {a}", f"hw + rise_ * {b} - 0.03"] for a, b in BIG_TOP[::-1]]
END = dict(e_="i < n / 2 ? 0 : 1", k_="i % (n / 2)", an="e_ * 180 - 90 + (k_ + 0.5) * sweep_", ex="e_ == 0 ? ls / 2 : -ls / 2")  # a stretch of the round ends: its middle at `an` degrees from +x towards -z
LONG = dict(f_="i < n / 2 ? 1 : -1", xk="-ls / 2 + st_ * (i % (n / 2) + 0.5)")  # a stretch of the two long sides
JOINT = dict(e_="i < n / 2 ? 0 : 1", an="e_ * 180 - 90 + (i % (n / 2)) * 2 * sweep_", ex="e_ == 0 ? ls / 2 : -ls / 2")
SEAM = dict(f_="i < n / 2 ? 1 : -1", xk="-ls / 2 + st_ * 2 * (i % (n / 2) + 1)")
STRIPES = ["cloth", "second"]
circus = recipe("circus_tent", "Circus tent", M + "circus of 16 to 44 m with 2 or 4 masts of 9 to 16 m, side wall of 3 to 4 m, side poles every 3 m, stakes 1.50 to 2.00 m from the canvas, ring of 13 m in the large ones and smaller in the small ones", ["w", "h", "2 * rt + 3.6 + 1.4"],
    [W(25, 14, 44), D(17, 11, 30), H(10.5, 7, 16, "Altura das bandeiras", "Height to the flags"), TARP("cloth", "Lona", "Canvas", "tarp_red"), TARP("second", "Listras", "Stripes", "tarp_white"), PAINT("masts", "Mastros", "Masts", "safety_yellow"), switch("bulbs", "Lâmpadas na borda", "Lamps along the edge", True), switch("ring", "Picadeiro e arquibancada", "Ring and seats", True)],
    [# the canvas: striped sectors at the two ends, striped lengths between
     *[lathe(points, ["ex", 0, "zc"], STRIPES, lv, let=END, count="2 * ns", pick="i % 2", sweep="sweep_", turn=[0, "an - sweep_ / 2", 0]) for points, lv in ((SHELL, NEAR), ([*SHELL[:6], ["rt * 0.05", "hw"]], [1, 1]))],
     *[lathe(points, ["ex", 0, "zc"], tones, FAR, let=dict(e_="i < n / 2 ? 0 : 1", an="e_ * 180 - 90 + (i % (n / 2) + 0.5) * 2 * sweep_", ex="e_ == 0 ? ls / 2 : -ls / 2"), count="ns", pick="i % 2", sweep="2 * sweep_", turn=[0, "an - sweep_", 0]) for points, tones in (([SHELL[0], SHELL[2], SHELL[5], ["rt * 0.05", "hw"]], STRIPES), ([["rt - 0.05", 0.03], ["rt - 0.05", "hw + 0.02"], ["rt - 0.3", "hw + 0.02"]], STRIPES[::-1]))],
     *[prism("st_", [[f"{way} * ({a})", b] for a, b in SHELL[::int(way)]], ["-ls / 2 + st_ * (i + 0.5)", 0, "zc"], STRIPES, MID, count="nl", pick="i % 2", turn=[0, -90, 0]) for way in ("1", "-1")], prism("st_", [SHELL[0], SHELL[2], SHELL[5], *[[f"-({a})", b] for a, b in (SHELL[5], SHELL[2], SHELL[0])]], ["-ls / 2 + st_ * (i + 0.5)", 0, "zc"], STRIPES, FAR, count="nl", pick="i % 2", turn=[0, -90, 0]),
     # the wall under it, open at the entrance
     *[lathe(points, ["ex", 0, "zc"], STRIPES, lv, let=END, count="2 * ns", pick="i % 2 + 1", sweep="sweep_", turn=[0, "an - sweep_ / 2", 0]) for points, lv in (([["rt - 0.05", 0.03], ["rt - 0.05", "hw + 0.02"], ["rt - 0.06", "hw + 0.02"], ["rt - 0.06", 0.03], ["rt - 0.05", 0.03]], NEAR), ([["rt - 0.05", 0.03], ["rt - 0.05", "hw + 0.02"], ["rt - 0.06", "hw + 0.02"]], [1, 1]), ([["rt + 0.02", "hw - 0.36"], ["rt + 0.02", "hw + 0.01"], ["rt", "hw + 0.01"]], [1, 1]))], box("ls", 0.37, 0.02, [0, "hw - 0.36", f"zc + {side} * (rt + 0.02)"], "cloth", FROM_MID, count=2), box("st_", "hw - 0.01", 0.01, ["xk", 0.03, "zc + f_ * (rt - 0.055)"], STRIPES, ALL, let=LONG, count="2 * nl", pick="i % 2 + 1", when="f_ < 0 || abs(xk) > dw / 2", hide="top bottom left right"),
     # a valance in scallops
     prism(0.01, [*[[f"rt * tan(sweep_ / 2) * {math.cos(math.radians(a)):.4f}", f"-0.3 + 0.2 * {math.sin(math.radians(a)):.4f}"] for a in range(180, 361, 30)], ["rt * tan(sweep_ / 2)", 0], ["-rt * tan(sweep_ / 2)", 0]], ["ex + (rt + 0.02) * cos(an)", "hw + 0.01", "zc - (rt + 0.02) * sin(an)"], STRIPES[::-1], NEAR, let=END, count="2 * ns", pick="i % 2 + 1", turn=[0, "an + 90", 0]),
     prism(0.01, [*[[f"st_ / 2 * {math.cos(math.radians(a)):.4f}", f"-0.3 + 0.2 * {math.sin(math.radians(a)):.4f}"] for a in range(180, 361, 30)], ["st_ / 2", 0], ["-st_ / 2", 0]], ["xk", "hw + 0.01", "zc + f_ * (rt + 0.02)"], STRIPES[::-1], NEAR, let=LONG, count="2 * nl", pick="i % 2 + 1"),
     tube(0.05, [["-ls / 2", 0, 0], ["ls / 2", 0, 0]], [0, "yp - 0.01", "zc"], "rope_sisal", MID),
     # masts through the canvas, a collar and a flag on each; a cable from one to the next
     cyl(0.11, "h - 0.7", ["-ls / 2 + ls * i / (nm - 1)", 0, "zc"], "masts", MID, count="nm", top=0.07), box(0.18, "h - 0.7", 0.18, ["-ls / 2 + ls * i / (nm - 1)", 0, "zc"], "masts", FAR, count="nm", hide="bottom"), lathe([["rt * 0.02 + 0.09", -0.12], ["rt * 0.02 + 0.09", 0.05], [0.09, 0.2], [0.08, 0.2]], ["-ls / 2 + ls * i / (nm - 1)", "yp", "zc"], "second", NEAR, count="nm"), box("rt * 0.03 + 0.14", 0.25, "rt * 0.03 + 0.14", ["-ls / 2 + ls * i / (nm - 1)", "yp - 0.1", "zc"], "second", [1, 1], count="nm"), cyl(0.02, 0.72, ["-ls / 2 + ls * i / (nm - 1)", "h - 0.72", "zc"], "steel", MID, count="nm"), prism(0.006, [[0.01, -0.62], [1.15, -0.3], [0.01, 0]], ["-ls / 2 + ls * i / (nm - 1)", "h - 0.02", "zc"], ["second", "masts"], ALL, count="nm", turn=[0, 24, 0]),
     # poles at the edge, each with its rope and stake
     cyl(0.045, "hw", ["ex + (rt - 0.01) * cos(an)", 0, "zc - (rt - 0.01) * sin(an)"], "masts", NEAR, let=JOINT, count="ns + 2"), bar(0.012, [["ex + rt * cos(an)", "hw - 0.02", "zc - rt * sin(an)"], ["ex + (rt + 1.6) * cos(an)", 0.12, "zc - (rt + 1.6) * sin(an)"]], [0, 0, 0], "rope_sisal", MID, let=JOINT, count="ns + 2"), cyl(0.025, 0.4, ["ex + (rt + 1.62) * cos(an)", -0.15, "zc - (rt + 1.62) * sin(an)"], "steel", NEAR, let=JOINT, count="ns + 2"),
     cyl(0.045, "hw", ["xk", 0, "zc + f_ * (rt - 0.01)"], "masts", NEAR, let=SEAM, count="nl - 2"), bar(0.012, [["xk", "hw - 0.02", "zc + f_ * rt"], ["xk", 0.12, "zc + f_ * (rt + 1.6)"]], [0, 0, 0], "rope_sisal", MID, let=SEAM, count="nl - 2", when="f_ < 0 || abs(xk) > dw / 2 + 0.3"), cyl(0.025, 0.4, ["xk", -0.15, "zc + f_ * (rt + 1.62)"], "steel", NEAR, let=SEAM, count="nl - 2", when="f_ < 0 || abs(xk) > dw / 2 + 0.3"),
     # the way in: a porch with a star over it, a curtain that opens
     slopes("dw / 2 + 0.25", "hw - 1.05", "0", "hw - 0.32", 2.2, "cloth", at=(0, "zc + rt + 1.06"), t="0.012"), prism(0.02, [["-dw / 2 - 0.3", "hw - 1.35"], ["dw / 2 + 0.3", "hw - 1.35"], ["dw / 2 + 0.3", "hw - 1.02"], [0, "hw - 0.28"], ["-dw / 2 - 0.3", "hw - 1.02"]], [0, 0, "zc + rt + 2.17"], "second", ALL), prism(0.03, [[f"{0.3 if k % 2 == 0 else 0.13} * {cs(90 + k * 36)}", f"{0.3 if k % 2 == 0 else 0.13} * {sn(90 + k * 36)}"] for k in range(10)], [0, "hw - 0.86", "zc + rt + 2.19"], "masts", ALL),
     cyl(0.05, "hw - 1.1", [f"{side} * (dw / 2 + 0.2)", 0, "zc + rt + 2.1"], "masts", MID, count=2), pleats("dw / 2 + 0.05", "hw - 0.5", ["(kk == 0 ? -1 : 1) * dw / 4", 0.03, "zc + rt - 0.12"], "tarp_yellow", many="2", moves="curtain"), box(0.09, 0.09, 0.03, ["(i - 4) / 4 * (dw / 2 + 0.16)", "hw - 1.27", "zc + rt + 2.19"], BULBS, MID, count=9, pick="i", round=0.01),
     # lamps along the edge
     on("bulbs", [box(0.085, 0.11, 0.085, ["ex + (rt + 0.07) * cos(an)", "hw - 0.03", "zc - (rt + 0.07) * sin(an)"], BULBS, MID, let=dict(e_="i < n / 2 ? 0 : 1", an="e_ * 180 - 90 + (i % (n / 2)) * sweep_", ex="e_ == 0 ? ls / 2 : -ls / 2"), count="2 * ns + 2", pick="i"), box(0.085, 0.11, 0.085, ["-ls / 2 + st_ * (i % (nl - 1) + 1)", "hw - 0.03", "zc + (i < nl - 1 ? 1 : -1) * (rt + 0.07)"], BULBS, MID, count="2 * nl - 2", pick="i")]),
     # sawdust, the kerb of the ring, benches in steps at both ends
     on("ring", [cyl("rr_", 0.02, [0, 0, "zc"], "sand_loose", MID), lathe([["rr_", 0], ["rr_ + 0.35", 0], ["rr_ + 0.35", 0.42], ["rr_", 0.42], ["rr_", 0]], [0, 0, "zc"], ["cloth", "second"], NEAR, count=16, pick="i % 2", sweep=22.5, turn=[0, "i * 22.5", 0]),
                 lathe([p for k in range(4) for p in ([f"rs_ + {k} * tr_", 0.42 * k + 0.01], [f"rs_ + {k} * tr_", 0.42 * (k + 1)])] + [["rs_ + 4 * tr_", 1.68], ["rs_ + 4 * tr_", 0.01]], ["i == 0 ? ls / 2 : -ls / 2", 0, "zc"], "lacquer_blue", NEAR, count=2, sweep=150, turn=[0, "i == 0 ? -75 : 105", 0])])],
    dict(wt="w - 3.6", rt="min((d - 3.6) / 2, (wt - 5) / 2)", ls="wt - 2 * rt", zc="0 - 0.7", hw="clamp(h * 0.33, 3.1, 4.2)", yp="h - 1.25", rise_="yp - hw", ns="2 * clamp(round(3.1416 * rt / 3), 4, 10)", sweep_="180 / ns", nl="2 * clamp(round(ls / 3), 2, 6)", st_="ls / nl", dw="2 * st_", nm="ls > 14 ? 3 : 2", rr_="clamp(min(rt * 0.55, rt - 3), 1.6, 6.5)", rs_="clamp(rt * 0.5, 1.6, 9)", tr_="(rt - 0.5 - rs_) / 4"),
    below=0.17, over=0.06, loose=True, clear=dict(front=3), moving=[dict(id="curtain", name=two("Cortina da entrada", "Entrance curtain"), kind="slide", axis=["i == 0 ? -1 : 1", 0, 0], each=2, open="dw / 2 - 0.12", seconds=2)],
    lights=[dict(at=["-ls / 2 + ls * i / (nm - 1)", "hw + 0.5", "zc + 0.6"], count="nm", lumens=6000, kelvin=3000), dict(at=[0, "hw - 1.4", "zc + rt + 1.4"], lumens=2500, kelvin=2700)], anchors=[anchor("in", "stand", [0, 0, "zc + rt - 2"], 180), anchor("door", "walk", [0, 0, "zc + rt + 3"], 180)],
    facts=[fact("area", "Área coberta", "Covered area", "3.1416 * rt * rt + 2 * rt * ls", "m2"), fact("people", "Público, cerca de", "Audience, about", "round((3.1416 * rt * rt + 2 * rt * ls) * 1.1 / 10) * 10")])

# ------------------------------------------------------------------ ticket stand
wx_ = lambda k: f"(-wb / 2 + wb * (({k}) + 0.5) / wins)"


def word(text, cap, y, z, m="safety_yellow"):
    """A word of raised letters in the middle of a board."""
    gap, out = 0.3, []
    whole = sum(S[c][0] for c in text) + gap * (len(text) - 1)
    at = -whole / 2
    for c in text:
        out += [tube(None, [[f"({cap}) * {at + a:.4f}", f"({cap}) * {b:.4f}", 0] for a, b in stroke], [0, y, z], m, MID, points=facing(stroke, 0.052, 0.03, 0.02)) for stroke in S[c][1]]
        at += S[c][0] + gap
    return out


ticket = recipe("ticket_stand", "Ticket stand", M + "ticket window of 1.20 to 1.60 m per attendant, counter of 30 cm at 1.00 m, glass with a money slot and speaking hole, door of 80 cm behind, queue with posts every 1.50 m", ["w", "h", "d + (queue ? 2.15 : 0.84)"],
    [W(2.4, 1.7, 6), D(1.7, 1.4, 2.6), H(3.5, 3.1, 4.4), switch("queue", "Fila com cordas", "Queue ropes", True), switch("bulbs", "Lâmpadas em volta da placa", "Lamps round the sign", True), TARP("cloth", "Toldo", "Awning", "tarp_red"), TARP("second", "Listras do toldo", "Awning stripes", "tarp_white"), PAINT("board", "Cabine", "Booth", "lacquer_white"), PAINT("trim", "Molduras", "Trim", "safety_red")],
    [box("wb + 0.1", 0.1, "d + 0.1", [0, 0, "zb"], "concrete_fair", ALL, round=0.012), box("wb - 0.1", 0.01, "d - 0.1", [0, 0.1, "zb"], "floor_planks", NEAR, hide="bottom"),
     # the walls: the front with a window for each seller, the back with its door
     prism(0.05, [["-wb / wins / 2", 0.1], ["wb / wins / 2", 0.1], ["wb / wins / 2", "yr"], ["-wb / wins / 2", "yr"]], [wx_("i"), 0, "zf - 0.025"], "board", ALL, count="wins", holes=[[["-ww / 2", 1.04], ["ww / 2", 1.04], ["ww / 2", 1.85], ["ww * 0.3", 2.03], [0, 2.08], ["-ww * 0.3", 2.03], ["-ww / 2", 1.85]]], joined=True), box(0.05, "yr - 0.1", "d - 0.1", [f"{side} * (wb / 2 - 0.025)", 0.1, "zb"], "board", ALL, count=2, hide="front back", joined=True),
     prism(0.05, [["-wb / 2", 0.1], ["-0.42", 0.1], [-0.42, 2.1], [0.42, 2.1], [0.42, 0.1], ["wb / 2", 0.1], ["wb / 2", "yr"], ["-wb / 2", "yr"]], [0, 0, "zb - d / 2 + 0.025"], "board", ALL, joined=True), box(0.82, 1.98, 0.04, [0, 0.11, "zb - d / 2 + 0.02"], "trim", ALL, round=0.004, moves="door"), cyl(0.022, 0.05, [0.32, 1.07, "zb - d / 2 - 0.025"], "steel_brushed", NEAR, turn=[90, 0, 0], round=0.004, moves="door"), box(0.62, 0.7, 0.006, [0, "0.3 + 0.95 * i", "zb - d / 2 - 0.002"], "board", NEAR, count=2, moves="door", round=0.002),
     box("wb * 0.09", 0.72, 0.02, ["-wb / 2 + wb * (i + 0.5) / 5", 0.25, "zf + 0.006"], "trim", FAR, count=5), box(0.1, "yr - 0.1", 0.1, [f"{side} * (wb / 2 - 0.02)", 0.1, f"zb + {fore} * (d / 2 - 0.02)"], "trim", ALL, count=4, round=0.006), box("wb + 0.06", 0.14, 0.02, [0, 0.1, "zf + 0.012"], "trim", MID, round=0.003), box("wb / slats - 0.012", 0.72, 0.014, ["-wb / 2 + wb * (i + 0.5) / slats", 0.25, "zf + 0.006"], ["trim", "board"], NEAR, count="slats", pick="i % 2", round=0.003),
     # glass with its mouth and its tray, the counter on brackets
     prism(0.008, [["-ww / 2 + 0.003", 1.05], ["ww / 2 - 0.003", 1.05], ["ww / 2 - 0.003", 1.85], ["ww * 0.3", 2.025], [0, 2.075], ["-ww * 0.3", 2.025], ["0.003 - ww / 2", 1.85]], [wx_("i"), 0, "zf - 0.03"], "glass", ALL, count="wins", holes=[[["-0.15", 1.07], [0.15, 1.07], [0.15, 1.17], [0.1, 1.21], [-0.1, 1.21], [-0.15, 1.17]]]), hoop(0.07, 0.008, [wx_("i"), 1.5, "zf - 0.024"], "steel_brushed", NEAR, count="wins", turn=[90, 0, 0]), box("wb + 0.02", 0.045, 0.34, [0, 1.0, "zf + 0.1"], "trim", ALL, round=0.008), box(0.3, 0.006, 0.2, [wx_("i"), 1.043, "zf - 0.01"], "steel_brushed", NEAR, count="wins", round=0.002), prism(0.04, [[0, 0], [0, -0.24], [0.22, 0]], ["-wb / 2 + 0.1 + (wb - 0.2) * i / wins", 1.0, "zf + 0.01"], "trim", MID, count="wins + 1", turn=[0, -90, 0]),
     prism(0.022, [["-ww / 2 - 0.07", 1.0], ["ww / 2 + 0.07", 1.0], ["ww / 2 + 0.07", 1.88], ["ww * 0.33", 2.09], [0, 2.15], ["-ww * 0.33", 2.09], ["-ww / 2 - 0.07", 1.88]], [wx_("i"), 0, "zf + 0.012"], "trim", MID, count="wins", holes=[[["-ww / 2", 1.04], ["ww / 2", 1.04], ["ww / 2", 1.85], ["ww * 0.3", 2.03], [0, 2.08], ["-ww * 0.3", 2.03], ["-ww / 2", 1.85]]]),
     # inside: a stool, a till, a roll of tickets
     cyl(0.17, 0.05, [wx_("i"), 0.68, "zb - 0.05"], "plastic_black", NEAR, count="wins", round=0.012), cyl(0.025, 0.58, [wx_("i"), 0.11, "zb - 0.05"], "steel_brushed", NEAR, count="wins"), cyl(0.19, 0.02, [wx_("i"), 0.11, "zb - 0.05"], "steel_brushed", NEAR, count="wins"), box("wb - 0.12", 0.03, 0.4, [0, 0.98, "zf - 0.27"], "oak_natural", MID), box(0.3, 0.12, 0.26, [wx_("i") + " - 0.22", 1.01, "zf - 0.28"], "graphite", NEAR, count="wins", round=0.01), cyl(0.07, 0.05, [wx_("i") + " + 0.24", 1.01, "zf - 0.26"], "pack_rose", NEAR, count="wins"),
     # a striped awning with scallops, then the roof
     sheet(0.006, [["-aw / 2", 0, 0], ["aw / 2", 0, 0], ["aw / 2", 0.34, -0.62], ["-aw / 2", 0.34, -0.62]], ["-wb / 2 - 0.05 + aw * (i + 0.5)", 2.16, "zf + 0.64"], ["cloth", "second"], ALL, count="ns", pick="i % 2"), prism(0.006, [*[[f"aw * {0.5 * math.cos(math.radians(a)):.4f}", f"-0.1 + 0.08 * {math.sin(math.radians(a)):.4f}"] for a in range(180, 361, 30)], ["aw * 0.5", 0.004], ["-aw * 0.5", 0.004]], ["-wb / 2 - 0.05 + aw * (i + 0.5)", 2.16, "zf + 0.643"], ["cloth", "second"], MID, count="ns", pick="i % 2"), bar(0.012, [[0, -0.42, "-0.6"], [0, -0.005, 0.0]], [f"{side} * (wb / 2 + 0.03)", 2.16, "zf + 0.62"], "steel_brushed", MID, count=2),
     box("wb + 0.24", 0.1, "d + 0.24", [0, "yr", "zb"], "trim", ALL, round=0.01), box("wb + 0.1", 0.05, "d + 0.1", [0, "yr + 0.1", "zb"], "board", ALL, round=0.006),
     # the sign: a great ticket with its notches, a star and two rows of holes
     prism(0.07, [["-tk", 0], ["-0.12", 0], ["-0.08", 0.05], [0.08, 0.05], [0.12, 0], ["tk", 0], ["tk", "th * 0.34"], ["tk - 0.07", "th * 0.4"], ["tk - 0.07", "th * 0.6"], ["tk", "th * 0.66"], ["tk", "th"], ["-tk", "th"], ["-tk", "th * 0.66"], ["0.07 - tk", "th * 0.6"], ["0.07 - tk", "th * 0.4"], ["-tk", "th * 0.34"]], [0, "yr + 0.15", "zf - 0.05"], "safety_yellow", ALL), prism(0.012, [["0.16 - tk", 0.09], ["tk - 0.16", 0.09], ["tk - 0.16", "th - 0.09"], ["0.16 - tk", "th - 0.09"]], [0, "yr + 0.15", "zf - 0.012"], "trim", ALL),
     *word("TICKETS", "min(th * 0.42, tk * 0.27)", "yr + 0.15 + th * 0.29", "zf + 0.002"), box(0.05, "th - 0.05", 0.3, [f"{side} * tk * 0.6", "yr + 0.15", "zf - 0.23"], "trim", NEAR, count=2),
     on("bulbs", [box(0.045, 0.045, 0.045, ["(0.09 - tk) + (2 * tk - 0.18) * (i % nl_) / (nl_ - 1)", "yr + 0.15 + (i < nl_ ? 0.035 : th - 0.075)", "zf - 0.003"], "bulb_amber", NEAR, count="2 * nl_", when="abs(i % nl_ - (nl_ - 1) / 2) > 0.6 || i >= nl_"), box("wb * 0.5", 0.03, 0.08, [0, "yr - 0.032", "zb"], "lamp_strip", NEAR)]),
     # the queue: posts on round feet with ropes between them
     on("queue", [cyl(0.15, 0.03, ["(floor(i / 2) - np / 2) * 1.05", 0, "zf + 0.85 + 0.95 * (i % 2)"], "brass", MID, count="2 * np + 2", round=0.008), cyl(0.024, 0.92, ["(floor(i / 2) - np / 2) * 1.05", 0.02, "zf + 0.85 + 0.95 * (i % 2)"], "brass", MID, count="2 * np + 2"), box(0.07, 0.98, 0.07, ["(floor(i / 2) - np / 2) * 1.05", 0, "zf + 0.85 + 0.95 * (i % 2)"], "brass", FAR, count="2 * np + 2", hide="bottom"), ball(0.045, ["(floor(i / 2) - np / 2) * 1.05", 0.96, "zf + 0.85 + 0.95 * (i % 2)"], "brass", NEAR, count="2 * np + 2"),
                  tube(0.02, [[-0.525, 0, 0], [-0.3, -0.16, 0], [0, -0.22, 0], [0.3, -0.16, 0], [0.525, 0, 0]], ["(floor(i / 2) - np / 2 + 0.5) * 1.05", 0.88, "zf + 0.85 + 0.95 * (i % 2)"], "cloth_wine", MID, count="2 * np", bend=0.2)])],
    dict(wb="w - 0.3", zb="queue ? -0.93 : -0.27", zf="zb + d / 2", yr="h - 0.98", wins="max(1, round(wb / 1.35))", ww="min(0.95, wb / wins * 0.68)", slats="max(8, round(wb / 0.15))", ns="max(5, 2 * round(wb / 0.7) + 1)", aw="(wb + 0.1) / ns", tk="min(1.4, wb * 0.42)", th="0.8", nl_="max(5, round(tk * 2 / 0.2))", np="max(1, floor((wb - 0.1) / 1.05))"),
    clear=dict(front=0.8, back=0.9), over=0.12, loose=True, moving=[dict(id="door", name=two("Porta", "Door"), kind="hinge", axis=[0, 1, 0], at=[-0.41, 0, "zb - d / 2 + 0.002"], open=100, seconds=1)],
    lights=[dict(at=[0, "yr - 0.1", "zb"], lumens=900, kelvin=3500), dict(at=[0, "yr + 0.5", "zf + 0.4"], lumens=600, kelvin=2700, when="bulbs")], anchors=[anchor("seller", "sit", [wx_("i"), 0.73, "zb - 0.05"], 0, count="wins"), anchor("buyer", "stand", [wx_("i"), 0, "zf + 0.45"], 180, count="wins")], facts=[fact("windows", "Guichês", "Windows", "wins")])

if __name__ == "__main__":
    save(*map(lean, (stage, tent, circus, ticket)))
