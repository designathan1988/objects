"""The bathroom's metal, glass, mirrors and paper: showers, cabinet, mirror, rails, dryers and dispensers. Usage: python tools/families/bathroom2.py
The helpers for curved ware come from bathroom.py. What hangs on the wall begins at y = 0 of the object; `mount` says how high that is."""
from bathroom import *

UP = lambda d, lo, hi, pt="Altura do piso", en="Height from the floor", when=None: length("up", pt, en, d, lo, hi, step=0.01, when=when)
GLASS = stuff("glass", "Vidro", "Glass", "glass", "glass")
disc = lambda r, t, x, y, z, m, lv=NEAR, **k: cyl(r, t, [x, v(y, f"-({t}) / 2"), z], m, lv, turn=[90, 0, 0], **k)  # a round that faces the room; z: its middle

# ------------------------------------------------------------------ showers
TRAY = length("tray", "Altura da base", "Tray height", 0.05, 0.03, 0.2, step=0.01)
HEADS = (("rain", "Ducha", "Rain head"), ("electric", "Chuveiro elétrico", "Electric shower"))


def tray(half, deep):
    """A shower tray with its rim, its sunken floor and its drain."""
    edge, inner = Rect(half, deep, "0.03"), Rect(f"{half} - 0.045", f"{deep} - 0.045", "0.04")
    return [plate(edge, "tray", 0, "ware", MID, hole=inner, round=0.008), box(f"2 * ({half})", "tray - 0.006", f"2 * ({deep})", [0, 0, 0], "ware", FAR, hide="bottom"), plate(inner, "tray - 0.02", 0.001, "ware", o="0.008"), box(0.11, 0.003, 0.11, [0, "tray - 0.019", 0], "metal", NEAR, hide="bottom", round=0.001), box(0.08, 0.0012, 0.006, [0, "tray - 0.016", "(i - 2.5) * 0.014"], "shadow_gap", NEAR, count=6, hide="bottom")]


def rain(x, top, z):
    """A flat round head on an arm out of the wall (z), and its mixer 1.10 m up."""
    zh = v(z, 0.36)
    return [disc(0.03, 0.008, x, v(top, -0.02), v(z, 0.005), "metal"), tube(0.011, [[x, v(top, -0.02), z], [x, v(top, -0.02), zh], [x, v(top, -0.075), zh]], [0, 0, 0], "metal", ALL, bend=0.04), cyl(0.018, 0.02, [x, v(top, -0.093), zh], "metal", NEAR), cyl(0.12, 0.009, [x, v(top, -0.102), zh], "metal", ALL, round=0.003), cyl(0.108, 0.002, [x, v(top, -0.1035), zh], "rubber", NEAR, hide="top"),
            disc(0.075, 0.01, x, 1.1, v(z, 0.006), "metal", ALL, round=0.003), disc(0.026, 0.045, x, 1.1, v(z, 0.0335), "metal", NEAR, round=0.004), box(0.012, 0.085, 0.012, [x, 1.09, v(z, 0.05)], "metal", MID, round=0.004)]


def electric(x, top, z):
    """The electric shower: a white pot on an arm, its slide switch, its wire and the tap 1.10 m up."""
    zh = v(z, 0.32)
    return [disc(0.03, 0.008, x, v(top, -0.02), v(z, 0.005), "plastic_white"), tube(0.012, [[x, v(top, -0.02), z], [x, v(top, -0.02), v(zh, -0.05)], [x, v(top, -0.05), zh]], [0, 0, 0], "plastic_white", MID, bend=0.03), box(0.024, 0.024, 0.3, [x, v(top, -0.032), v(z, 0.15)], "plastic_white", FAR),
            lathe([[0, 0], [0.088, 0], [0.098, 0.022, 0.012], [0.09, 0.06, 0.03], [0.05, 0.095, 0.03], [0.026, 0.115], [0.022, 0.13], [0, 0.13]], [x, v(top, -0.175), zh], "plastic_white", MID), cyl(0.088, 0.12, [x, v(top, -0.175), zh], "plastic_white", FAR, top=0.05), cyl(0.08, 0.004, [x, v(top, -0.1785), zh], "plastic_grey", NEAR, hide="top"), cyl(0.003, 0.0015, [v(x, "(i < 6 ? 0.03 : 0.058) * cos(i * 60 + (i < 6 ? 0 : 30))"), v(top, -0.1798), v(zh, "(i < 6 ? 0.03 : 0.058) * sin(i * 60 + (i < 6 ? 0 : 30))")], "shadow_gap", NEAR, count=12, hide="top"),
            box(0.05, 0.014, 0.006, [x, v(top, -0.14), v(zh, 0.094)], "plastic_grey", NEAR, round=0.002), box(0.012, 0.02, 0.01, [v(x, -0.012), v(top, -0.143), v(zh, 0.099)], "plastic_red", NEAR, round=0.002),
            box(0.075, 0.115, 0.012, [v(x, 0.13), v(top, -0.11), v(z, 0.0065)], "plastic_white", NEAR, round=0.003), tube(0.004, [[v(x, 0.03), v(top, -0.09), v(zh, -0.02)], [v(x, 0.07), v(top, -0.13), v(z, "0.14")], [v(x, 0.13), v(top, -0.06), v(z, 0.014)]], [0, 0, 0], "plastic_white", NEAR, bend=0.05),
            disc(0.034, 0.008, x, 1.1, v(z, 0.005), "metal"), disc(0.012, 0.04, x, 1.1, v(z, 0.028), "metal"), box(0.075, 0.014, 0.014, [x, 1.093, v(z, 0.054)], "metal", MID, round=0.005), box(0.014, 0.075, 0.0135, [x, 1.0625, v(z, 0.054)], "metal", MID, round=0.005)]


def hand_shower(x, y, z):
    """A hand shower in its rest and its hose down to the elbow 1 m up."""
    return [disc(0.022, 0.03, x, y, v(z, 0.0155), "metal"), tube(0.011, [[x, v(y, -0.09), v(z, 0.035)], [x, v(y, 0.06), v(z, 0.055)], [x, v(y, 0.1), v(z, 0.075)]], [0, 0, 0], "metal", ALL, bend=0.04), cyl(0.043, 0.014, [x, v(y, 0.105), v(z, 0.088)], "metal", ALL, turn=[65, 0, 0], round=0.004),
            disc(0.022, 0.008, v(x, -0.05), 1.0, v(z, 0.005), "metal"), tube(0.0065, [[x, v(y, -0.09), v(z, 0.035)], [x, 0.85, v(z, 0.04)], [v(x, -0.03), 0.76, v(z, 0.04)], [v(x, -0.055), 0.85, v(z, 0.04)], [v(x, -0.05), 1, v(z, 0.03)], [v(x, -0.05), 1, v(z, 0.006)]], [0, 0, 0], "metal", ALL, bend=0.05)]


def corner_shelf(x, y, z, way):
    """A quarter-round shelf in the corner with shampoo on it. x, z: the corner; way: 1 where it opens to +x."""
    turn = f"({way}) > 0 ? -90 : 180"
    flasks = dict(pick="i", let=dict(rb="0.021 + 0.006 * rand(i + 3)", hb="0.12 + 0.05 * rand(i + 11)"), count=6)
    stand, inks = [v(x, f"({way}) * (0.045 + 0.055 * (i % 3) - 0.02 * (i % 3 == 2))"), v(y, "0.0085 + 0.3 * floor(i / 3)"), v(z, "i % 3 == 0 ? 0.11 : i % 3 == 1 ? 0.06 : 0.05")], ["plastic_white", "plastic_green", "plastic_orange", "plastic_blue", "plastic_red", "plastic_white"]
    return [lathe([[0, 0], [0.2, 0], [0.2, 0.008], [0, 0.008]], [x, v(y, "i * 0.3"), z], "glass_frosted", ALL, sweep=90, turn=[0, turn, 0], count=2), lathe([[0.194, 0.028], [0.2, 0.028], [0.2, 0.034], [0.194, 0.034], [0.194, 0.028]], [x, v(y, "i * 0.3"), z], "metal", NEAR, sweep=90, turn=[0, turn, 0], count=2),
            lathe([[0, 0], ["rb", 0], ["rb", "hb * 0.8", 0.008], ["rb * 0.55", "hb * 0.86"], ["rb * 0.55", "hb"], [0, "hb"]], stand, inks, NEAR, **flasks), cyl("rb", "hb * 0.94", stand, inks, FROM_MID, **flasks)]


today_head = [cyl(0.04, 0.004, [0, "tray + 0.004", 0], "metal"), box(0.14, 0.14, 0.05, [0, 1.03, "-d / 2 + 0.025"], "metal", round=0.01), box(0.03, 0.03, 0.34, [0, "h - 0.035", "-d / 2 + 0.17"], "metal"), cyl(0.11, 0.012, [0, "h - 0.1", "-d / 2 + 0.33"], "metal"), cyl(0.014, 0.08, [0, "h - 0.095", "-d / 2 + 0.33"], "metal")]
pane = "min(d - 0.06, 0.75)"
shower = recipe("shower", "Shower", M + "area of 80 cm to 1.20 m a side, base of 3 to 15 cm, shower outlet at 2.00-2.20 m, valve at 1.00-1.10 m, tempered glass of 8 mm up to 1.90 m; electric shower of 20 cm on an arm of 30 to 40 cm", ["w", "h", "d"],
    [W(0.9, 0.7, 1.8), D(0.9, 0.7, 1.4), H(2.1, 2, 2.4), TRAY, choice("head", "Saída de água", "Shower head", "electric", *HEADS), switch("hand", "Ducha de mão", "Hand shower", True), switch("things", "Prateleira de canto", "Corner shelf", True), switch("screen_", "Painel de vidro", "Glass panel", True), {**GLASS, "when": "screen_"}, WARE("Base", "Tray", kinds="ceramic stone"), CHROME()],
    plain_today([tray("w / 2", "d / 2"), on("head == 0", rain("0", "h", "-d / 2")), on("head == 1", electric("0", "h", "-d / 2")), on("hand", hand_shower("0.2", 1.5, "-d / 2")), on("things", corner_shelf("-w / 2 + 0.001", 1.05, "-d / 2 + 0.001", "1")),
     on("screen_", [box(0.008, "1.9 - tray", pane, ["w / 2 - 0.022", "tray + 0.004", f"-d / 2 + 0.004 + ({pane}) / 2"], "glass", ALL, round=0.001), box(0.022, "1.9 - tray", 0.022, ["w / 2 - 0.022", "tray + 0.002", "-d / 2 + 0.0115"], "metal", ALL, round=0.002), box(0.022, 0.014, f"({pane}) - 0.02", ["w / 2 - 0.022", "tray + 0.001", f"-d / 2 + 0.024 + (({pane}) - 0.02) / 2"], "metal", ALL, round=0.002),
      tube(0.008, [["w / 2 - 0.022", 1.915, f"-d / 2 + ({pane}) - 0.08"], ["-w / 2 + 0.4", 1.915, "-d / 2 + 0.001"]], [0, 0, 0], "metal", ALL), disc(0.024, 0.008, "-w / 2 + 0.4", 1.915, "-d / 2 + 0.005", "metal", MID), box(0.024, 0.04, 0.03, ["w / 2 - 0.022", 1.885, f"-d / 2 + ({pane}) - 0.08"], "metal", NEAR, round=0.003)])],
        box("w", "tray + 0.004", "d", [0, 0, 0], "ware", round=0.01), box("w - 0.1", 0.004, "d - 0.1", [0, "tray + 0.001", 0], "ware"), *today_head, box(0.008, "1.9 - tray", pane, ["w / 2 - 0.012", "tray", f"-d / 2 + ({pane}) / 2"], "glass", when="screen_"), box(0.02, "1.9 - tray", 0.02, ["w / 2 - 0.012", "tray", f"-d / 2 + ({pane})"], "metal", when="screen_")),
    against="inside", beside=True, clear=dict(front=0.6), today=dict(kind="shower", set=dict(w=0.9, d=0.9, h=2.1)),
    anchors=[anchor("stand", "stand", [0, "tray", 0.05], 180), anchor("tap", "hand", [0, 1.1, "-d / 2 + 0.05"], 0), anchor("water", "water", [0, 1.1, "-d / 2"], 0), anchor("power", "power", [0.13, "h - 0.06", "-d / 2"], 0, when="head == 1")])

fs, W2 = "(side == 0 ? 1 : -1)", "(w - 0.05)"  # fs: the side away from the wall
gy, gh, zf = "tray + 0.02", "h - tray - 0.055", "(d / 2 - 0.035)"
leaf = dict(let=dict(k="nl == 1 ? i * 2 + 1 : i + 1"), count="nl", when="door == 0")
lead = "(k == 1 ? 1 : -1)"  # the side a sliding leaf closes on: its stile and its knob
lx, lw = f"{fs} * (-{W2} / 2 + pw * (k + 0.5) - {lead} * 0.023)", "(pw + 0.014)"  # it covers the fixed pane by 3 cm
hx = f"{fs} * (-{W2} / 2 + fixed_w)"  # where the hinged door hangs
shower_box = recipe("shower_box", "Glass shower enclosure", "NBR 14207 (shower enclosure with tempered safety glass). Market sizes: glass of 8 mm at 1.85-2.00 m high, door of 55 to 75 cm, leaves that overlap by 5 cm, base of 3 to 15 cm", ["w", "head_ > 0 ? 2.15 : h", "d"],
    [W(1.2, 0.8, 2.4), D(0.9, 0.75, 1.4), length("h", "Altura do vidro", "Glass height", 1.9, 1.8, 2.1, "y"), choice("plan", "Lugar", "Place", "corner", ("corner", "De canto, dois lados de vidro", "In a corner, two glass sides"), ("front", "Entre paredes, só a frente", "Between walls, front only")), choice("side", "Parede lateral", "Side wall", "left", ("left", "À esquerda", "Left"), ("right", "À direita", "Right")), choice("door", "Porta", "Door", "slide", ("slide", "De correr", "Sliding"), ("hinge", "De abrir", "Hinged")), choice("head_", "Chuveiro dentro", "Shower inside", "electric", ("none", "Sem", "None"), *HEADS), GLASS, WARE("Base", "Tray", kinds="ceramic stone"), METAL("alu_natural", "Perfis e metais", "Profiles and fittings")],
    [tray("w / 2", "d / 2"),
     # the front: its rails, then what slides or swings
     on("door == 0", [box("w - 0.01", 0.04, 0.045, [0, "h - 0.04", zf], "metal", ALL, round=0.002), box("w - 0.01", 0.018, 0.045, [0, "tray + 0.0005", zf], "metal", ALL, round=0.002), box("pw + 0.03", f"{gh} + 0.006", 0.008, [f"{fs} * (-{W2} / 2 + pw * (nl == 1 ? 0.5 : i * 3 + 0.5))", f"{gy} - 0.004", f"{zf} - 0.011"], "glass", ALL, count="nl", round=0.001)]),
     box(lw, gh, 0.008, [lx, gy, f"{zf} + 0.011"], "glass", ALL, moves="leaf", round=0.001, **leaf), box(lw, 0.016, 0.014, [lx, f"{gy} - 0.0005", f"{zf} + 0.011"], "metal", NEAR, moves="leaf", round=0.002, **leaf), box(0.014, gh, 0.014, [f"{lx} + {fs} * {lead} * ({lw} / 2 + 0.0065)", gy, f"{zf} + 0.011"], "metal", ALL, moves="leaf", round=0.002, **leaf),
     disc(0.028, 0.03, f"{lx} + {fs} * {lead} * (pw / 2 - 0.05)", "1.05", f"{zf} + 0.0305", "metal", MID, moves="leaf", round=0.005, **leaf),
     on("door == 1", [box("fixed_w - 0.004", f"{gh} + 0.03", 0.008, [f"{fs} * (-{W2} / 2 + fixed_w / 2)", f"{gy} - 0.012", zf], "glass", ALL, when="fixed_w > 0.05", round=0.001), box("fixed_w", 0.014, 0.022, [f"{fs} * (-{W2} / 2 + fixed_w / 2)", "tray + 0.0005", zf], "metal", MID, when="fixed_w > 0.05", round=0.002),
      box(f"{W2} - fixed_w - 0.012", f"{gh} + 0.024", 0.008, [f"{hx} + {fs} * ({W2} - fixed_w) / 2", f"{gy} - 0.006", zf], "glass", ALL, moves="swing", round=0.001), box(0.09, 0.055, 0.02, [f"{hx} + {fs} * 0.02", f"i == 0 ? {gy} + 0.16 : h - 0.28", zf], "metal", MID, count=2, moves="swing", round=0.003),
      tube(0.009, [[f"{hx} + {fs} * ({W2} - fixed_w - 0.07)", 0.9, f"{zf} + {sg} * 0.004"], [f"{hx} + {fs} * ({W2} - fixed_w - 0.07)", 0.9, f"{zf} + {sg} * 0.045"], [f"{hx} + {fs} * ({W2} - fixed_w - 0.07)", 1.2, f"{zf} + {sg} * 0.045"], [f"{hx} + {fs} * ({W2} - fixed_w - 0.07)", 1.2, f"{zf} + {sg} * 0.004"]], [0, 0, 0], "metal", MID, count=2, moves="swing", bend=0.015),
      box("w - 0.05", 0.022, 0.022, [0, "h - 0.0225", zf], "metal", ALL, round=0.002)]),
     box(0.024, "h - tray - 0.001", 0.03, [f"{fs} * -(w / 2 - 0.0125)", "tray", f"{zf} - 0.001"], "metal", ALL, round=0.002),
     box(0.024, "h - tray - 0.001", 0.03, [f"{fs} * (w / 2 - 0.0125)", "tray", f"{zf} - 0.001"], "metal", ALL, round=0.002),
     on("plan == 0", [box(0.008, f"{gh} + 0.006", "d - 0.075", [f"{fs} * (w / 2 - 0.0165)", f"{gy} - 0.004", -0.014], "glass", ALL, round=0.001), box(0.03, 0.018, "d - 0.09", [f"{fs} * (w / 2 - 0.0165)", "tray + 0.0005", -0.014], "metal", ALL, round=0.002), box(0.03, 0.04, "d - 0.09", [f"{fs} * (w / 2 - 0.0165)", "h - 0.04", -0.014], "metal", ALL, round=0.002), box(0.024, "h - tray - 0.001", 0.02, [f"{fs} * (w / 2 - 0.0165)", "tray", "-d / 2 + 0.0105"], "metal", ALL, round=0.002)]),
     on("head_ == 1", rain("0", "2.15", "-d / 2")), on("head_ == 2", electric("0", "2.15", "-d / 2")), on("head_ > 0", corner_shelf(f"{fs} * -(w / 2 - 0.001)", 1.05, "-d / 2 + 0.001", fs))],
    dict(tray="0.05", nl="w > 1.6 ? 2 : 1", pw=f"{W2} / (nl * 2)", fixed_w=f"{W2} < 0.8 ? 0 : {W2} - min(0.7, {W2} * 0.6)"), against="inside", beside=True, over=0.05, clear=dict(front=0.7),
    moving=[dict(id="leaf", name=two("Porta de correr", "Sliding door"), kind="slide", axis=[1, 0, 0], each="nl", open=f"{fs} * (i == 0 ? -1 : 1) * (pw - 0.03)", seconds=1.1, when="door == 0"), dict(id="swing", name=two("Porta", "Door"), kind="hinge", axis=[0, 1, 0], at=[hx, 0, zf], open=f"{fs} * -90", seconds=0.9, when="door == 1")],
    anchors=[anchor("stand", "stand", [0, "tray", 0], 180), anchor("in", "stand", [f"{fs} * w / 4", 0, "d / 2 + 0.4"], 180), anchor("tap", "hand", [0, 1.1, "-d / 2 + 0.05"], 0, when="head_ > 0"), anchor("water", "water", [0, 1.1, "-d / 2"], 0)], facts=[fact("door", "Vão da porta", "Door opening", f"door == 0 ? nl * (pw - 0.03) : {W2} - fixed_w - 0.012", "m")])

# ------------------------------------------------------------------ cabinet and mirror
cw, ch = "((w - 0.004) / nd)", "(h / (rows + 1) - 0.02)"  # a door's width, the room over a shelf
hinge_left = "(nd == 1 || {k} % 2 == 0)"
door_x = f"-w / 2 + 0.002 + {cw} * (i + 0.5)"
cell = lambda k: dict(c=f"{k} % nd", r=f"floor({k} / nd)", x0=f"-w / 2 + 0.002 + {cw} * c", y0="r == 0 ? 0.0185 : h * r / (rows + 1) + 0.0165")  # shelf k: its left and its board
stock = ["plastic_white", "plastic_green", "glass_amber", "plastic_blue", "plastic_orange", "ceramic_sand"]
bathroom_cabinet = recipe("bathroom_cabinet", "Bathroom cabinet", M + "wall cabinet of 40 cm to 1.50 m by 60 to 80 cm high and 12 to 18 cm deep, centre of the mirror at 1.60 m above the floor, doors of 30 to 50 cm, shelves every 18 to 25 cm", ["w", "h", "d"],
    [W(0.8, 0.35, 2), D(0.15, 0.12, 0.25), H(0.7, 0.45, 1.1), UP(1.25, 0.9, 1.6), choice("doors", "Portas", "Doors", "mirror", ("mirror", "Com espelho", "Mirror"), ("plain", "Lisas", "Plain"), ("open", "Sem portas", "None")), ratio("full", "Quanto está cheio", "How full", 0.75), switch("lamp", "Luz embutida", "Built-in light", True), CABINET("lacquer_white"), {**FRONT("oak_natural", "Portas lisas", "Plain doors"), "when": "doors == 1"}],
    [carcass("w", "h", "(doors == 2 ? d : d - 0.021)", (0, 0, "doors == 2 ? 0 : -0.0105"), shelves="rows", columns="nd", open_front=True),
     on("doors < 2", [box(f"{cw} - 0.003", "h - 0.003", 0.018, [door_x, 0.0015, "d / 2 - 0.009"], "front", ALL, count="nd", when="doors == 1", round=0.0015, grain="y", moves="door"), box(f"{cw} - 0.003", "h - 0.003", 0.014, [door_x, 0.0015, "d / 2 - 0.0125"], "body", ALL, count="nd", when="doors == 0", round=0.001, moves="door"), box(f"{cw} - 0.004", "h - 0.004", 0.004, [door_x, 0.002, "d / 2 - 0.0033"], "mirror_clean", ALL, count="nd", when="doors == 0", round=0.0012, moves="door"),
      cyl(0.013, 0.009, [f"-w / 2 + 0.002 + {cw} * (floor(i / 2) + ({hinge_left.format(k='floor(i / 2)')} ? 0.012 / {cw} : 1 - 0.012 / {cw}))", "i % 2 == 0 ? 0.09 : h - 0.1", "d / 2 - 0.03"], "steel", NEAR, count="nd * 2", hide="top bottom")]),
     # what stands on the shelves: bottles, a cup with brushes, boxes, rolled towels
     lathe([[0, 0], ["rb", 0], ["rb", "tall * 0.78", 0.006], ["rb * 0.6", "tall * 0.85"], ["rb * 0.6", "tall"], [0, "tall"]], [f"x0 + 0.045 + ({cw} - 0.09) * u", "y0", "-0.02 + 0.02 * rand(i + 5)"], stock, NEAR, let=dict(q="floor(i / 3)", **cell("q"), u="(i % 3) * 0.17", rb="0.015 + 0.008 * rand(i * 3 + 1)", tall=f"{ch} * (0.5 + 0.28 * rand(i * 3 + 2))"), count="nd * (rows + 1) * 3", when="rand(i + 40) < full && q % 3 != 1", pick="floor(rand(i * 5 + 7) * 5.99)"),
     box("0.05 + 0.02 * rand(i + 60)", f"{ch} * (0.42 + 0.25 * rand(i + 70))", 0.05, [f"x0 + {cw} - 0.075", "y0", "-0.015"], ["paper_white", "plastic_blue", "cardboard", "plastic_green"], NEAR, let=cell("i"), count="nd * (rows + 1)", when="rand(i + 90) < full && i % 3 != 1", pick="floor(rand(i + 80) * 3.99)", round=0.002),
     cyl(0.032, "d - 0.06", [f"x0 + {cw} * 0.5 + (q % 3 == 2 ? 0 : q % 3 - 0.5) * 0.066", "y0 + 0.032 + (q % 3 == 2 ? 0.056 : 0) - (d - 0.06) / 2", -0.012], ["cloth_cream", "cloth_blush", "cloth_sand"], NEAR, let=dict(q="i % 3", k="floor(i / 3)", **cell("k")), count="nd * (rows + 1) * 3", when="(q + 0.5) / 3 < full && k % 3 == 1", pick="i", turn=[90, 0, 0], round=0.008),
     on("lamp", [box("w - 0.06", 0.008, 0.02, [0, -0.009, "d / 2 - 0.05"], "lamp_strip", MID, round=0.002), box("w - 0.05", 0.004, 0.03, [0, -0.0045, "d / 2 - 0.05"], "alu_white", NEAR)])],
    dict(nd="max(1, round(w / 0.42))", rows="max(1, round(h / 0.23) - 1)"), against="inside", mount="up", clear=dict(front=0.6), moving=[dict(id="door", name=two("Portas", "Doors"), kind="hinge", axis=[0, 1, 0], each="nd", at=[f"-w / 2 + 0.002 + {cw} * ({hinge_left.format(k='i')} ? i : i + 1)", 0, "d / 2 - 0.001"], open=f"(nd > 2 ? 84 : 95) * ({hinge_left.format(k='i')} ? -1 : 1)", seconds=0.7, when="doors < 2")],
    lights=[dict(at=[0, -0.09, "d / 2 - 0.05"], lumens=350, kelvin=5000, cone=160, when="lamp")],
    anchors=[anchor("open", "hand", [0, "h * 0.3", "d / 2"], 0), anchor("stand", "stand", [0, "0 - up", "d / 2 + 0.45"], 180), anchor("power", "power", [0, "h / 2", "-d / 2"], 0, when="lamp")], facts=[fact("doors", "Portas", "Doors", "doors == 2 ? 0 : nd"), fact("shelves", "Prateleiras", "Shelves", "rows * nd")])


def pane_(grow, t, o, m, lv=MID, hole=None, **k):
    """The mirror's outline `grow` larger, t thick, its middle o in front of the mirror's back, leaning with it; `hole`: a ring, that much smaller inside."""
    ring = lambda g: [[f"{q} * (w / 2 + {g})", f"{r} * (hh / 2 + {g})", f"max(0.001, cr + {g})"] for q, r in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    return prism(t, ring(f"({grow})"), [0, f"hh / 2 * cos(tilt) - ({o}) * sin(tilt)", f"-deep / 2 + 0.03 + hh / 2 * sin(tilt) + ({o}) * cos(tilt)"], m, lv, turn=["tilt", 0, 0], **({"holes": [ring(f"({hole})")]} if hole else {}), **k)


bathroom_mirror = recipe("bathroom_mirror", "Bathroom mirror", M + "mirror of 40 cm to 1.50 m, 4 to 6 mm thick, bottom at 1.00-1.15 m above the counter, centre at 1.60 m; NBR 9050 (2004): upright mirror with its bottom at up to 0.90 m and its top at 1.80 m or more, or tilted 10° with its bottom at up to 1.10 m", ["w", "hh * cos(tilt)", "deep"],
    [W(0.6, 0.35, 2.4), H(0.8, 0.35, 1.8, when="shape != 1"), UP(1.1, 0.3, 1.5, "Altura da base", "Height of its foot"), choice("shape", "Formato", "Shape", "square", ("square", "Retangular", "Rectangular"), ("round", "Redondo", "Round"), ("pill", "Pontas redondas", "Round ends")), length("rim_", "Largura da moldura", "Frame width", 0.012, 0, 0.06, step=0.002), angle("tilt", "Inclinação (NBR 9050: 10°)", "Lean", 0, 0, 12), choice("light", "Luz", "Light", "back", ("none", "Sem", "None"), ("back", "Atrás do espelho", "Behind the mirror"), ("front", "Faixa na frente", "Band on the front")), stuff("frame", "Moldura", "Frame", "iron_black", "metal wood paint", "rim_ > 0.005")],
    [pane_("-0.002 - (rim_ > 0.005 ? 0.002 : 0)", 0.005, "0.0095", "mirror_clean", ALL, round="rim_ > 0.005 ? 0 : 0.0015"), pane_("-0.012", 0.006, "0.003", "plastic_grey", NEAR), pane_("0", 0.022, "0.006", "frame", ALL, hole="0 - rim_", round=0.002, when="rim_ > 0.005"),
     pane_("-0.03", 0.014, "-0.0075", "lamp_cool", MID, hole="-0.045", when="light == 1"), pane_("-0.03 - rim_", 0.0012, "0.0125", "lamp_cool", MID, hole="-0.05 - rim_", when="light == 2"),
     tube(0.007, [[f"{sx} * w * 0.28", "hh * cos(tilt) * (i < 2 ? 0.2 : 0.8)", "-deep / 2 + 0.001"], [f"{sx} * w * 0.28", "hh * cos(tilt) * (i < 2 ? 0.2 : 0.8)", "-deep / 2 + 0.032 + hh * cos(tilt) * (i < 2 ? 0.2 : 0.8) * tan(tilt)"]], [0, 0, 0], "steel", NEAR, count=4)],
    dict(hh="shape == 1 ? w : h", cr="shape == 0 ? min(0.02, rim_ + 0.004) : min(w, hh) / 2 - 0.001", deep="0.05 + hh * sin(tilt)"), against="inside", mount="up", fixed="z", clear=dict(front=0.6),
    lights=[dict(at=["i < 2 ? (i * 2 - 1) * (light == 1 ? w / 2 + 0.015 : w / 2 + 0.03) : 0", "hh * cos(tilt) * (i < 2 ? 0.5 : i == 2 ? -0.02 : 1.02)", "-deep / 2 + 0.05 + hh * (i < 2 ? 0.5 : i == 2 ? 0 : 1) * sin(tilt)"], count="light == 1 ? 4 : 2", lumens="light == 1 ? 200 : 450", kelvin=5000, when="light > 0")],
    anchors=[anchor("stand", "stand", [0, "0 - up", "deep / 2 + 0.6"], 180), anchor("power", "power", [0, "hh / 2", "-deep / 2"], 0, when="light > 0")])

# ------------------------------------------------------------------ rails
BAR = "-d / 2 + 0.07"


def draped(x, top, z, wide, front, back, m, r=0.012, **k):
    """A folded towel over a bar: two thicknesses, the upper one narrower, and the woven band near its hem."""
    out = []
    for f, t, o in ((1, 0.012, 0), (0.56, 0.01, 0.0125)):
        a, b = f"{r + 0.001 + o}", f"{r + 0.001 + o + t}"
        drop, rise = f"({front}) - {o * 2}", f"({back}) - {o * 2}"
        out.append(profile([[b, f"-({drop})", 0.004], [b, b, b], [f"-{b}", b, b], [f"-{b}", f"-({rise})", 0.004], [f"-{a}", f"-({rise})"], [f"-{a}", a, a], [a, a, a], [a, f"-({drop})"]], f"({wide}) * {f}", [v(x, f"-({wide}) * {(1 - f) / 2}"), top, z], m, MID, round=0.004, **k))
        out += [box(f"({wide}) * {f} - 0.002", 0.012, 0.0016, [v(x, f"-({wide}) * {(1 - f) / 2}"), v(top, f"-({drop}) + 0.05 + 0.022 * {j}"), v(z, b)], "band", NEAR, **k) for j in (0, 1)]
    return out + [box(wide, front, 0.04, [x, v(top, f"-({front})"), z], m, FAR, **k)]


towel = "min(0.42, (w - 0.1) / max(towels, 1) - 0.02)"
tx = f"(i - (towels - 1) / 2) * ({towel} + 0.02)"
rung = "0.05 + (h - 0.1) * i / (nr - 1)"
towel_rail = recipe("towel_rail", "Towel rail", M + "bar of 40 to 90 cm, 7 to 12 cm from the wall at 1.20-1.40 m above the floor, ring of 18 to 22 cm, ladder of 50 cm by 60 cm at 1.60 m with rungs every 10 to 14 cm; folded towel 30 to 42 cm wide", ["form == 2 ? 0.24 : w", "h", "d"],
    [W(0.6, 0.35, 1.2, when="form != 2"), length("d", "Distância da parede", "Reach from the wall", 0.12, 0.1, 0.25, "z"), H(0.6, 0.45, 1.6), UP(0.72, 0.1, 1.2, "Altura do ponto mais baixo", "Height of its lowest point"), choice("form", "Tipo", "Kind", "bar", ("bar", "Uma barra", "One bar"), ("double", "Duas barras", "Two bars"), ("ring", "Argola", "Ring"), ("ladder", "Escada", "Ladder")), count("towels", "Toalhas", "Towels", 1, 0, 3), CLOTH("cloth_cream", "Toalha", "Towel"), stuff("band", "Barrado", "Towel band", "cloth_petrol", "fabric", "towels > 0"), CHROME()],
    [on("form < 2", [tube(0.01, [["-w / 2 + 0.012", "h - 0.025 - 0.11 * i", f"{BAR} + (d - 0.09) * i"], ["w / 2 - 0.012", "h - 0.025 - 0.11 * i", f"{BAR} + (d - 0.09) * i"]], [0, 0, 0], "metal", ALL, count="form + 1"), disc(0.024, 0.008, f"{sx} * (w / 2 - 0.024)", "h - 0.025 - 0.11 * floor(i / 2)", "-d / 2 + 0.0045", "metal", MID, count="2 * (form + 1)", round=0.002),
                     tube(0.009, [[0, 0, "-d / 2 + 0.002"], [0, 0, f"{BAR} + (d - 0.09) * floor(i / 2)"]], [f"{sx} * (w / 2 - 0.024)", "h - 0.025 - 0.11 * floor(i / 2)", 0], "metal", MID, count="2 * (form + 1)")]),
     on("form < 2", [draped(tx, "h - 0.025 - 0.11 * (form == 1 ? i % 2 : 0)", f"{BAR} + (d - 0.09) * (form == 1 ? i % 2 : 0)", towel, "min(h - 0.03, 0.72) - 0.11 * (form == 1 ? i % 2 : 0)", "min(h - 0.03, 0.72) * 0.72 - 0.11 * (form == 1 ? i % 2 : 0)", "cloth", count="towels")]),
     on("form == 2", [disc(0.026, 0.01, 0, "h - 0.028", "-d / 2 + 0.0055", "metal", MID, round=0.003), tube(0.009, [[0, "h - 0.028", "-d / 2 + 0.002"], [0, "h - 0.028", BAR]], [0, 0, 0], "metal", MID), ball(0.014, [0, "h - 0.028", BAR], "metal"), tube(0.0065, [[f"{a} * 0.1", f"h - 0.128 + {b} * 0.1", BAR] for a, b in ((-1, 1), (-1, -1), (1, -1), (1, 1), (-1, 1))], [0, 0, 0], "metal", ALL, bend=0.0999),
                      draped("0", "h - 0.228", BAR, "0.17", "min(h - 0.25, 0.42)", "min(h - 0.25, 0.42) * 0.85", "cloth", r=0.009, when="towels > 0")]),
     on("form == 3", [tube(0.014, [[f"{sg} * (w / 2 - 0.014)", 0.012, BAR], [f"{sg} * (w / 2 - 0.014)", "h - 0.012", BAR]], [0, 0, 0], "metal", ALL, count=2), tube(0.009, [["-w / 2 + 0.014", rung, BAR], ["w / 2 - 0.014", rung, BAR]], [0, 0, 0], "metal", ALL, count="nr"), cyl(0.0145, 0.012, [f"{sx} * (w / 2 - 0.014)", "i < 2 ? 0 : h - 0.012", BAR], "metal", NEAR, count=4, round=0.004),
                      tube(0.008, [[f"{sx} * (w / 2 - 0.014)", "i < 2 ? 0.1 : h - 0.1", "-d / 2 + 0.002"], [f"{sx} * (w / 2 - 0.014)", "i < 2 ? 0.1 : h - 0.1", BAR]], [0, 0, 0], "metal", MID, count=4), disc(0.02, 0.006, f"{sx} * (w / 2 - 0.014)", "i < 2 ? 0.1 : h - 0.1", "-d / 2 + 0.0035", "metal", NEAR, count=4),
                      draped("0", "0.05 + (h - 0.1) * k / (nr - 1)", BAR, "w - 0.11", "min(0.05 + (h - 0.1) * k / (nr - 1) - 0.012, (h - 0.1) / max(towels, 1) * 0.86)", "min(0.05 + (h - 0.1) * k / (nr - 1) - 0.012, (h - 0.1) / max(towels, 1) * 0.7)", "cloth", r=0.01, count="min(towels, ceil(h / 0.5))", let=dict(k="nr - 1 - i * max(1, round((nr - 1) / max(towels, 1)))"))])],
    dict(nr="max(4, round((h - 0.1) / 0.13) + 1)"), against="inside", mount="up", loose=True, over=0.03, clear=dict(front=0.4), anchors=[anchor("towel", "hand", [0, "h - 0.05", "d / 2"], 0), anchor("stand", "stand", [0, "0 - up", "d / 2 + 0.35"], 180)], facts=[fact("bars", "Barras", "Bars", "form == 3 ? nr : form == 1 ? 2 : 1")])

ends = lambda x, y, count, **k: [disc(0.036, 0.004, x, y, "-dd / 2 + 0.0025", "metal", ALL, count=count, round=0.001, **k)]


def bent_bar(path, bend, when, m="metal", more="0", **k):
    """A round bar, square from afar: one of three sides would look half as thick."""
    r = v("thick / 2", more)
    return [tube(r, path, [0, 0, 0], m, MID, bend=bend, when=when, **k), bar(f"({r}) * 0.92", path, [0, 0, 0], m, FAR, bend=bend, when=when, **k)]


grab_bar = recipe("grab_bar", "Grab bar", "NBR 9050: bar 3 to 4.5 cm in diameter, at least 4 cm from the wall, strength of 150 kg, axis at 75 cm above the floor beside the toilet, 80 cm long or more; vertical bar of 70 cm; hinged bar beside a toilet with no side wall", ["form == 1 ? 0.076 : form == 3 ? 0.1 : w", "form == 0 ? 0.076 : form == 3 ? 0.26 : h", "dd"],
    [W(0.8, 0.4, 1.4, "Comprimento horizontal", "Horizontal length", when="form == 0 || form == 2"), H(0.7, 0.4, 1.2, "Comprimento vertical", "Vertical length", when="form == 1 || form == 2"), length("d", "Avanço da barra articulada", "Reach of the folding bar", 0.7, 0.55, 0.9, "z", when="form == 3"), choice("form", "Tipo", "Kind", "straight", ("straight", "Reta", "Straight"), ("upright", "Vertical", "Vertical"), ("ell", "Em L", "L-shaped"), ("fold", "Articulada", "Folding")), length("thick", "Diâmetro", "Diameter", 0.035, 0.03, 0.045, step=0.001), UP(0.75, 0.4, 1.4, "Altura do eixo horizontal", "Height of the horizontal axis"), METAL("steel_brushed", "Barra", "Bar"), stuff("grip", "Pega antiderrapante", "Grip", "plastic_grey", "plastic metal")],
    [bent_bar([["-w / 2 + 0.038", 0.038, "-dd / 2 + 0.003"], ["-w / 2 + 0.038", 0.038, "bz"], ["w / 2 - 0.038", 0.038, "bz"], ["w / 2 - 0.038", 0.038, "-dd / 2 + 0.003"]], 0.035, "form == 0"), ends(f"{sg} * (w / 2 - 0.038)", 0.038, 2, when="form == 0"),
     bent_bar([[0, 0.038, "-dd / 2 + 0.003"], [0, 0.038, "bz"], [0, "h - 0.038", "bz"], [0, "h - 0.038", "-dd / 2 + 0.003"]], 0.035, "form == 1"), ends("0", "i == 0 ? 0.038 : h - 0.038", 2, when="form == 1"),
     bent_bar([["-w / 2 + 0.038", "h - 0.038", "-dd / 2 + 0.003"], ["-w / 2 + 0.038", "h - 0.038", "bz"], ["-w / 2 + 0.038", 0.038, "bz"], ["w / 2 - 0.038", 0.038, "bz"], ["w / 2 - 0.038", 0.038, "-dd / 2 + 0.003"]], 0.04, "form == 2"), ends("i == 1 ? w / 2 - 0.038 : -w / 2 + 0.038", "i == 0 ? h - 0.038 : 0.038", 2, when="form == 2"),
     bent_bar([["(form == 1 ? 0 : -min(0.16, w * 0.25)) + (form == 2 ? 0.05 : 0)", "form == 1 ? h * 0.32 : 0.038", "bz"], ["(form == 1 ? 0 : min(0.16, w * 0.25)) + (form == 2 ? 0.05 : 0)", "form == 1 ? h * 0.68 : 0.038", "bz"]], None, "form < 3", "grip", "0.0012"),
     disc(0.0055, 0.002, "sxx + 0.026 * cos(45 + 90 * (i % 4))", "syy + 0.026 * sin(45 + 90 * (i % 4))", "-dd / 2 + 0.0055", "steel", let=dict(e="floor(i / 4)", sxx="form == 1 ? 0 : form == 2 ? (e == 0 ? -1 : 1) * (w / 2 - 0.038) : (e == 0 ? -1 : 1) * (w / 2 - 0.038)", syy="form == 1 ? (e == 0 ? 0.038 : h - 0.038) : form == 2 ? (e == 0 ? h - 0.038 : 0.038) : 0.038"), count=8, when="form < 3"),
     on("form == 3", [box(0.1, 0.26, 0.008, [0, 0, "-dd / 2 + 0.0045"], "metal", ALL, round=0.002), box(0.012, 0.2, 0.06, [f"{sg} * 0.032", 0.03, "-dd / 2 + 0.0385"], "metal", ALL, count=2, round=0.003), cyl(0.008, 0.084, [0, "0.19 - 0.042", "-dd / 2 + 0.05"], "steel", MID, turn=[0, 0, 90]), disc(0.0055, 0.002, f"{sx} * 0.043", "i < 2 ? 0.012 : 0.248", "-dd / 2 + 0.0095", "steel", count=4),
      bent_bar([[0, 0.19, "-dd / 2 + 0.034"], [0, 0.19, "dd / 2 - thick / 2"], [0, 0.05, "dd / 2 - thick / 2"], [0, 0.05, "-dd / 2 + 0.09"], [0, 0.17, "-dd / 2 + 0.075"]], 0.045, None, moves="arm"), bent_bar([[0, 0.19, "dd / 2 - 0.3"], [0, 0.19, "dd / 2 - 0.1"]], None, None, "grip", "0.0012", moves="arm")])],
    dict(dd="form == 3 ? d : 0.08 + thick / 2", bz="-dd / 2 + 0.044 + thick / 2"), against="inside", mount="form == 3 ? up - 0.19 : form == 1 ? up : up - 0.038", loose=True, over=0.03, clear=dict(front=0.5), moving=[dict(id="arm", name=two("Barra", "Bar"), kind="hinge", axis=[1, 0, 0], at=[0, 0.19, "-dd / 2 + 0.05"], open=-86, seconds=0.9, when="form == 3")],
    anchors=[anchor("grip", "hand", [0, "form == 1 ? h / 2 : form == 3 ? 0.19 : 0.038", "bz"], 0)], facts=[fact("load", "Carga", "Load", 150, "kg")])

# ------------------------------------------------------------------ dryers and dispensers
CASE = lambda d, pt="Corpo", en="Body": stuff("case", pt, en, d, "plastic metal paint ceramic")
SOFTBOX = Dee("p", "bw / 2", "d / 2", "min(0.05, d * 0.4)", 30, "d / 2")  # a case that swells to the front, flat on the wall


def shell(low, high, when):
    """The case itself: soft at its foot and its head, seamless in front."""
    k = dict(when=when)
    return [skin(SOFTBOX, [["-rd", low], ["-rd * 0.3", v(low, "rd * 0.25"), "rd * 0.5"], [0, v(low, "rd * 1.4"), "rd * 2"], [0, v(high, "-rd * 1.6"), "rd * 2"], ["-rd * 0.35", v(high, "-rd * 0.25"), "rd * 0.5"], ["-rd", high]], "case", MID, **k), plate(SOFTBOX, 0.004, v(low, 0.0002), "case", NEAR, o="0.0005 - rd", **k), plate(SOFTBOX, 0.004, v(high, -0.0042), "case", MID, o="0.0005 - rd", **k), plate(SOFTBOX, f"({high}) - ({low})", low, "case", FAR, **k)]


hand_dryer = recipe("hand_dryer", "Hand dryer", M + "wall dryer of 24 to 32 cm by 22 to 35 cm and 14 to 20 cm deep, air outlet at 1.00-1.20 m above the floor (NBR 9050: controls between 80 cm and 1.20 m); blade dryer of 30 cm by 65 cm and 22 to 25 cm deep, 1,600 W", ["bw", "hh", "d"],
    [length("w", "Largura", "Width", 0.27, 0.22, 0.36, "x"), D(0.17, 0.14, 0.26), H(0.28, 0.22, 0.75), choice("form", "Tipo", "Kind", "auto", ("auto", "Automático", "Automatic"), ("button", "Com botão e bico", "With button and nozzle"), ("blade", "De lâmina", "Blade")), UP(1.05, 0.8, 1.2, "Altura da saída de ar", "Height of the air outlet"), CASE("steel_brushed"), METAL("chrome", "Bico e botão", "Nozzle and button", when="form == 1")],
    [shell("0.012", "hh", "form < 2"), box("bw * 0.62", 0.014, "d * 0.62", [0, 0.0, "-d * 0.12"], "plastic_black", NEAR, when="form < 2", round=0.003),
     on("form == 0", [box("bw * 0.34", 0.006, 0.05, [0, -0.0035, "d * 0.06"], "shadow_gap", NEAR), box("bw * 0.34", 0.022, 0.004, [0, "hh * 0.2", "d / 2 - 0.0012"], "screen_dark", MID, round=0.001), cyl(0.0035, 0.002, ["bw * 0.1", "hh * 0.2 + 0.01", "d / 2 + 0.0012"], "led_blue", NEAR, turn=[90, 0, 0]), box("bw * 0.5", 0.003, 0.002, [0, "hh * 0.66 + 0.012 * i", "d / 2 - 0.0002"], "shadow_gap", NEAR, count=4)]),
     on("form == 1", [tube(0.024, [[0, 0.03, "d / 2 - 0.03"], [0, 0.03, "d / 2 + 0.028"], [0, -0.008, "d / 2 + 0.034"]], [0, 0, 0], "metal", MID, bend=0.02, moves="nozzle"), disc(0.032, 0.006, 0, 0.03, "d / 2 + 0.003", "metal", NEAR, round=0.002), cyl(0.019, 0.001, [0, -0.0092, "d / 2 + 0.0338"], "shadow_gap", NEAR, hide="top", moves="nozzle"),
                      disc(0.036, 0.008, 0, "hh * 0.62", "d / 2 + 0.002", "metal", MID, round=0.002), disc(0.027, 0.014, 0, "hh * 0.62", "d / 2 + 0.011", "metal", MID, round=0.004, moves="push")]),
     # the blade: one outline with its slot, open at both sides
     on("form == 2", [profile([["-d / 2", 0.03], ["-d / 2 + 0.03", 0, 0.03], ["d / 2 - 0.07", 0, 0.05], ["d / 2 - 0.004", 0.16, 0.12], ["d / 2", "hh - 0.05", 0.05], ["d / 2 - 0.022", "hh - 0.03", 0.012], ["sz0 + 0.03", "hh - 0.045", 0.01], ["sz0 + 0.024", "hh - 0.29", 0.02], ["sz0 - 0.024", "hh - 0.29", 0.02], ["sz0 - 0.032", "hh", 0.012], ["-d / 2", "hh"]], "bw", [0, 0, 0], "case", MID, round=0.006), box("bw", "hh", "d * 0.9", [0, 0, 0], "case", FAR),
                      box("bw - 0.03", 0.006, 0.002, [0, "hh - 0.075", "sz0 + (i == 0 ? -0.0286 : 0.0285)"], "led_blue", NEAR, count=2), box("bw - 0.03", 0.0022, 0.0022, [0, "hh - 0.09", "sz0 + (i == 0 ? -0.0282 : 0.0282)"], "shadow_gap", NEAR, count=2), box("bw - 0.012", 0.008, 0.046, [0, "hh - 0.2895", "sz0"], "rubber", NEAR), box("bw * 0.3", 0.018, 0.003, [0, "hh * 0.7", "d / 2 - 0.0008"], "screen_dark", NEAR, round=0.001)])],
    dict(bw="form == 2 ? max(w, 0.28) : w", hh="form == 2 ? max(h, 0.62) : min(h, 0.36)", rd="min(0.03, d * 0.2)", sz0="0.03", **SOFTBOX.sums()), against="inside", mount="form == 2 ? up - max(h, 0.62) : up", over=0.07, clear=dict(front=0.5),
    moving=[dict(id="nozzle", name=two("Bico", "Nozzle"), kind="hinge", axis=[0, 0, 1], at=[0, 0.032, 0], open=180, seconds=0.8, when="form == 1"), dict(id="push", name=two("Botão", "Button"), kind="slide", axis=[0, 0, -1], open=0.006, seconds=0.2, when="form == 1")],
    lights=[dict(at=[0, "form == 2 ? hh - 0.08 : -0.03", "form == 2 ? sz0 : d * 0.1"], lumens=60, kelvin=9000, cone=120, when="form != 1")],
    anchors=[anchor("hands", "hand", [0, "form == 2 ? hh - 0.12 : -0.12", "form == 2 ? sz0 : d * 0.2"], 0), anchor("stand", "stand", [0, "0 - (form == 2 ? up - hh : up)", "d / 2 + 0.35"], 180), anchor("power", "power", [0, "hh / 2", "-d / 2"], 0)], facts=[fact("power", "Potência", "Power", "form == 2 ? 1600 : 1800", "W")])

DISH = Rect("bw / 2 - 0.004", "d / 2 - 0.01", "min(0.038, d / 2 - 0.0101)", ("0", "0.008"))
soap_dispenser = recipe("soap_dispenser", "Soap dispenser", M + "wall soap dispenser of 10 to 14 cm by 18 to 28 cm and 9 to 12 cm deep for 400 to 1,000 ml, at 1.00-1.20 m above the floor (NBR 9050: between 80 cm and 1.20 m); bottle of 250 to 400 ml; dish of 12 to 15 cm", ["bw", "hh", "d"],
    [length("w", "Largura", "Width", 0.12, 0.09, 0.18, "x"), D(0.11, 0.09, 0.14), H(0.22, 0.16, 0.3, when="form < 2"), choice("form", "Tipo", "Kind", "wall", ("wall", "Reservatório de parede", "Wall dispenser"), ("bottle", "Frasco com válvula na prateleira", "Pump bottle on a shelf"), ("dish", "Prato com sabonete", "Dish with a bar of soap")), only("form != 1", ratio("full", "Quanto está cheio", "How full", 0.7)), UP(1.05, 0.8, 1.2), CASE("lacquer_white", "Corpo", "Body"), stuff("soap", "Sabonete", "Soap", "glass_green", "glass", "form < 2"), CHROME("Válvula e suporte", "Pump and bracket")],
    [on("form == 0", [shell("0.026", "hh", "1")]), on("form == 0", [box("bw * 0.24", "(hh - 0.026) * 0.5", 0.003, [0, "0.026 + (hh - 0.026) * 0.24", "d / 2 - 0.0008"], "shadow_gap", ALL, round=0.001), box("bw * 0.24 - 0.006", "max(0.002, (hh - 0.026) * 0.5 - 0.006) * max(full, 0.02)", 0.0012, [0, "0.026 + (hh - 0.026) * 0.24 + 0.003", "d / 2 + 0.0012"], "soap", ALL),
       profile([["d / 2 - 0.004", 0.0], ["d / 2 + 0.008", 0.004, 0.004], ["d / 2 + 0.012", 0.03, 0.004], ["d / 2 + 0.006", 0.034, 0.002], ["d / 2 - 0.004", 0.013, 0.006], ["0.02", 0.016], ["0.02", 0.009], ["d / 2 - 0.02", 0.004, 0.01]], "bw * 0.6", [0, 0, 0], "metal", MID, round=0.002, moves="lever"), box("bw * 0.6", 0.03, 0.01, [0, 0.002, "d / 2 + 0.004"], "metal", FAR, moves="lever"), [prism(0.0008, q, ["0", 0.017, "d / 2 + 0.0112"], "shadow_gap", NEAR, turn=[-6, 0, 0], moves="lever") for q in ([[-0.012, 0.003], [0, -0.004], [0.012, 0.003], [0.012, 0.0055], [0, -0.0015], [-0.012, 0.0055]],)], cyl(0.007, 0.022, [0, 0.004, "-d * 0.02"], "plastic_white", NEAR, top=0.01), cyl(0.006, 0.0015, [0, "hh - 0.003", 0], "shadow_gap", NEAR, hide="bottom")]),
     on("form == 1", [box("bw", 0.01, "d - 0.004", [0, 0, 0.002], "metal", ALL, round=0.002), box("bw * 0.6", 0.036, 0.006, [0, 0.0102, "-d / 2 + 0.0035"], "metal", NEAR, round=0.002), tube(0.003, [["-bw / 2 + 0.006", 0.0095, "-d / 2 + 0.012"], ["-bw / 2 + 0.006", 0.04, "-d / 2 + 0.012"], ["-bw / 2 + 0.006", 0.04, "d / 2 - 0.006"], ["bw / 2 - 0.006", 0.04, "d / 2 - 0.006"], ["bw / 2 - 0.006", 0.04, "-d / 2 + 0.012"], ["bw / 2 - 0.006", 0.0095, "-d / 2 + 0.012"]], [0, 0, 0], "metal", ALL, bend=0.02),
       lathe([[0, 0], ["br", 0, 0.004], ["br", "hh - 0.085", 0.02], ["br * 0.42", "hh - 0.06", 0.006], ["br * 0.42", "hh - 0.052"], [0, "hh - 0.052"]], [0, 0.0102, 0.006], "case", ALL), lathe([["br + 0.0006", "(hh - 0.09) * 0.25"], ["br + 0.0006", "(hh - 0.09) * 0.8"]], [0, 0.0102, 0.006], "soap", ALL), cyl("br * 0.46", 0.014, [0, "hh - 0.043", 0.006], "metal", NEAR, round=0.002), cyl(0.004, 0.022, [0, "hh - 0.03", 0.006], "metal", NEAR, moves="pump"),
       cyl(0.011, 0.007, [0, "hh - 0.0085", 0.006], "metal", NEAR, round=0.002, moves="pump"), tube(0.004, [[0, "hh - 0.005", 0.006], [0, "hh - 0.0055", "br + 0.012"], [0, "hh - 0.015", "br + 0.016"]], [0, 0, 0], "metal", NEAR, bend=0.006, moves="pump"), cyl("br * 0.4", 0.05, [0, "hh - 0.052", 0.006], "metal", FROM_MID, top=0.008), box(0.009, 0.008, "br + 0.018", [0, "hh - 0.009", "0.006 + (br + 0.01) / 2"], "metal", FROM_MID, moves="pump")]),
     on("form == 2", [disc(0.022, 0.007, 0, 0.018, "-d / 2 + 0.004", "metal", ALL, round=0.002), tube(0.006, [[0, 0.018, "-d / 2 + 0.004"], [0, 0.0135, "-d / 2 + 0.024"]], [0, 0, 0], "metal", MID), tube(0.004, [[f"{a} * (bw / 2 - 0.0105)", 0.013, f"0.008 + {b} * (d / 2 - 0.0165)"] for a, b in ((1, -1), (1, 1), (-1, 1), (-1, -1), (1, -1))], [0, 0, 0], "metal", ALL, bend=0.03),
       skin(DISH, [["-0.028", 0.006], ["-0.014", 0.008, 0.01], [0, 0.028, 0.004], [-0.004, 0.028, 0.003], [-0.016, 0.013, 0.01], ["-0.03", 0.011]], "case", ALL), plate(DISH, 0.005, 0.0062, "case", ALL, o="-0.0275"),
       puff("bw * 0.56", "0.012 + 0.02 * full", "d * 0.42", [0, 0.0112, 0.008], "ceramic_sand", ALL, round=0.009, crown=0.003)])],
    dict(bw="w", hh="form == 2 ? 0.045 : h", rd="0.016", br="min(0.034, bw * 0.3)", **SOFTBOX.sums()), against="inside", mount="up", over=0.02, clear=dict(front=0.4),
    moving=[dict(id="lever", name=two("Alavanca", "Lever"), kind="slide", axis=[0, 0, -1], open=0.012, seconds=0.25, when="form == 0"), dict(id="pump", name=two("Válvula", "Pump"), kind="slide", axis=[0, -1, 0], open=0.012, seconds=0.25, when="form == 1")],
    anchors=[anchor("soap", "hand", [0, 0.01, "d / 2"], 0), anchor("stand", "stand", [0, "0 - up", "d / 2 + 0.35"], 180)])

zr = "0.006"  # where the roll's axis stands
paper_holder = recipe("paper_holder", "Paper holder", M + "roll of 10 cm by 10 to 12 cm, jumbo roll of 18 to 26 cm in a case of 28 cm, interfolded towel of 21 to 23 cm in a case of 26 to 30 cm by 30 to 40 cm; NBR 9050: paper between 1.00 and 1.20 m above the floor, in line with the rim of the toilet", ["bw", "hh", "d"],
    [length("w", "Largura", "Width", 0.16, 0.14, 0.4, "x"), length("d", "Profundidade", "Depth", 0.14, 0.13, 0.17, "z"), only("form != 1", H(0.15, 0.13, 0.42)), choice("form", "Tipo", "Kind", "roll", ("roll", "Rolo comum", "Single roll"), ("jumbo", "Rolo jumbo", "Jumbo roll"), ("towel", "Toalha interfolhada", "Folded towels")), ratio("full", "Papel", "Paper", 0.85), switch("flap", "Tampa sobre o rolo", "Cover over the roll", True, when="form == 0"), UP(1.05, 0.5, 1.2), only("form != 0", CASE("lacquer_white", "Caixa", "Case")), only("form == 0", CHROME("Suporte", "Bracket"))],
    [on("form == 0", [box("bw - 0.004", 0.045, 0.006, [0, "hh - 0.052", "-d / 2 + 0.0035"], "metal", ALL, round=0.002), box(0.006, 0.068, "d / 2 + 0.01", ["-bw / 2 + bw / nr * i + (i == 0 ? 0.004 : i == nr ? -0.004 : 0)", "ry - 0.012", "-d / 4 + 0.0085"], "metal", ALL, count="nr + 1", round=0.002), cyl(0.008, "bw - 0.014", [0, "ry - (bw - 0.014) / 2", zr], "metal", NEAR, turn=[0, 0, 90]),
       lathe([[0.019, "-0.05"], ["pr", "-0.05", 0.002], ["pr", "0.05", 0.002], [0.019, "0.05"], [0.019, "-0.05"]], ["-bw / 2 + bw / nr * (i + 0.5)", "ry", zr], "paper_white", ALL, count="nr", turn=[0, 0, 90]), lathe([[0.0185, "0.0495"], [0.0185, "-0.0495"]], ["-bw / 2 + bw / nr * (i + 0.5)", "ry", zr], "cardboard", NEAR, count="nr", turn=[0, 0, 90]),
       box(0.098, "ry + 0.004", 0.001, ["-bw / 2 + bw / nr * (i + 0.5)", -0.004, f"{zr} + pr - 0.0004"], "paper_white", ALL, count="nr"),
       lathe([["cr2", "-(bw - 0.002) / 2"], ["cr2", "(bw - 0.002) / 2"], ["cr2 - 0.0016", "(bw - 0.002) / 2"], ["cr2 - 0.0016", "-(bw - 0.002) / 2"], ["cr2", "-(bw - 0.002) / 2"]], [0, "ry", zr], "metal", ALL, sweep=118, turn=[0, -106, 90], when="flap", moves="flap")]),
     # the jumbo case: a drum on the wall, a front that opens downwards, a window that tells what is left
     on("form == 1", [disc("bw / 2 - 0.0065", 0.004, 0, "bw / 2", "-d / 2 + 0.0025", "case", ALL), lathe([["bw / 2 - 0.004", 0], ["bw / 2 - 0.004", "d - 0.03"], ["bw / 2 - 0.007", "d - 0.03"], ["bw / 2 - 0.007", 0], ["bw / 2 - 0.004", 0]], [0, "bw / 2", "-d / 2 + 0.0005"], "case", ALL, turn=[90, 0, 0]),
       lathe([[0.02, 0], ["jr", 0, 0.003], ["jr", 0.095, 0.003], [0.02, 0.095], [0.02, 0]], [0, "bw / 2", "-d / 2 + 0.012"], "paper_white", NEAR, turn=[90, 0, 0]), disc(0.018, "d - 0.05", 0, "bw / 2", "-0.022", "plastic_grey"), disc("bw / 2", 0.028, 0, "bw / 2", "d / 2 - 0.0145", "case", ALL, round=0.01, moves="case"), box("bw * 0.56", 0.03, "d - 0.036", [0, -0.002, "-0.0175"], "case", ALL, round=0.006), box("0.1", 0.075, 0.001, [0, -0.07, "-0.02"], "paper_white", ALL), box("0.12", 0.004, "d * 0.4", [0, -0.0045, "-0.02"], "steel", NEAR),
       lathe([["bw * 0.19", 0], ["bw * 0.4", 0], ["bw * 0.4", 0.0015], ["bw * 0.19", 0.0015], ["bw * 0.19", 0]], [0, "bw / 2", "d / 2 - 0.0006"], "glass_smoke", ALL, sweep=55, turn=[90, 0, 20], moves="case"), disc(0.0065, 0.003, 0, "bw - 0.022", "d / 2 + 0.0004", "shadow_gap", moves="case")]),
     on("form == 2", [box("bw", "hh - 0.012", 0.004, [0, 0.012, "-d / 2 + 0.0025"], "case", ALL), box(0.003, "hh - 0.012", "d - 0.012", [f"{sg} * (bw / 2 - 0.0016)", 0.012, "-0.002"], "case", ALL, count=2), box("bw - 0.006", 0.003, "d - 0.012", [0, "hh - 0.003", -0.002], "case", ALL), box("bw - 0.006", 0.003, "d * 0.4", [0, 0.012, f"{sg} * (d * 0.3 - 0.006) - 0.002"], "case", ALL, count=2),
       box("bw - 0.0005", "hh - 0.0125", 0.012, [0, 0.0125, "d / 2 - 0.0065"], "case", ALL, round=0.005, moves="case"), box("bw * 0.1", "hh * 0.36", 0.0012, [0, "hh * 0.3", "d / 2 - 0.0001"], "glass_smoke", NEAR, moves="case"), disc(0.0065, 0.003, 0, "hh - 0.03", "d / 2 + 0.0004", "shadow_gap", moves="case"),
       box("bw - 0.05", 0.0022, "d * 0.6", ["0.002 * rand(i)", "0.018 + 0.0052 * i", -0.012], "paper_white", NEAR, count="max(2, round((hh - 0.06) / 0.0052 * full))", hide="left right back"), sheet(0.0008, [["-bw / 2 + 0.035", -0.045, 0.018], ["bw / 2 - 0.035", -0.052, 0.02], ["bw / 2 - 0.035", 0.02, -0.004], ["-bw / 2 + 0.035", 0.02, -0.004]], [0, 0, 0], "paper_white", ALL)])],
    dict(bw="form == 0 ? w : max(w, 0.26)", hh="form == 0 ? min(h, 0.17) : form == 1 ? bw : max(h, 0.34)", nr="max(1, floor(bw / 0.135))", pr="0.024 + 0.033 * full", ry="hh - 0.066", cr2="0.0625", jr="0.03 + (bw / 2 - 0.045) * full"), against="inside", mount="up", over=0.08, clear=dict(front=0.3),
    moving=[dict(id="flap", name=two("Tampa", "Cover"), kind="hinge", axis=[1, 0, 0], at=[0, "ry", zr], open=-60, seconds=0.4, when="form == 0 && flap"), dict(id="case", name=two("Frente", "Front"), kind="hinge", axis=[1, 0, 0], at=[0, "form == 1 ? 0.01 : 0.0125", "d / 2 - 0.013"], open=85, seconds=0.8, when="form > 0")],
    anchors=[anchor("paper", "hand", [0, 0, "d / 2"], 0)], facts=[fact("rolls", "Rolos", "Rolls", "form == 0 ? nr : form == 1 ? 1 : 0")])

if __name__ == "__main__":
    save(shower, shower_box, bathroom_cabinet, bathroom_mirror, towel_rail, grab_bar, hand_dryer, soap_dispenser, paper_holder)
