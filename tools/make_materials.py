"""Writes objects/materials.json: the game's own 91 names of today (their colours untouched) and the studio's new ones.
Usage: python tools/make_materials.py"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
today = json.load(open(os.path.join(ROOT, "reference", "today_furniture.json"), encoding="utf8"))["palette"]
# texture set: metres a picture covers, roughness, metal
SETS = {"wood_oak": 1.83, "wood_walnut": 1.8, "wood_figured": 1.0, "wood_fine": 1.0, "floor_planks": 1.7, "cloth_weave": 0.3, "cloth_linen": 0.25, "granite": 0.38, "concrete": 1.6, "render": 1.2,
        "asphalt": 2.0, "grass": 1.6, "metal_brushed": 0.35, "paint_rolled": 0.45, "floor_porcelain": 1.2, "paving": 1.6, "paper_edge": 0.12, "brick": 1.05, "block": 2.4, "rubble": 2.0, "ashlar": 2.0, "marble": 1.6, "marble_dark": 1.6, "travertine": 1.2, "terrazzo": 0.6, "gravel": 1.5, "carpet": 0.8, "tread_plate": 0.5, "tile_small": 0.6}
FINISH = {"wood": ("wood_fine", 0.5, 0), "plaster": ("cloth_linen", 0.9, 0), "metal": ("metal_brushed", 0.35, 1), "paint": (None, 0.4, 0), "epoxy": (None, 0.12, 0), "none": (None, 0.5, 0), "stone": ("concrete", 0.6, 0), "terrazzo": ("granite", 0.35, 0),
          "laminate": ("wood_fine", 0.4, 0), "porcelain": (None, 0.25, 0), "concrete": ("concrete", 0.85, 0), "emulsion": ("paint_rolled", 0.9, 0), "glass": (None, 0.05, 0)}
OWN = {"oak": ("wood_oak", 0.5, 0), "walnut": ("wood_walnut", 0.45, 0), "cabinet": ("wood_oak", 0.5, 0), "tread": ("wood_oak", 0.5, 0), "tread_dark": ("wood_oak", 0.5, 0), "chrome": (None, 0.12, 1), "mirror": (None, 0.03, 1), "gold": (None, 0.28, 1), "brass": (None, 0.3, 1),
       "leaf": (None, 0.6, 0), "leaf_dark": (None, 0.6, 0), "board": (None, 0.8, 0), "bulb": (None, 0.4, 0), "well": (None, 0.95, 0), "belt": (None, 0.8, 0), "altar": ("concrete", 0.4, 0), "book_page": ("paper_edge", 0.9, 0), "shadow_gap": (None, 1.0, 0)}
FAMILY = {"wood": "wood", "laminate": "wood", "metal": "metal", "paint": "paint", "stone": "stone", "terrazzo": "stone", "concrete": "stone", "glass": "glass"}


def entry(name, finish, rgb, pictures, rough, metal, family=None, label=None, **more):
    m = dict(name=name, finish=finish, rgb=rgb, tile_m=SETS.get(pictures, 1.0), rough=rough, metal=metal,
             maps={k: f"textures/{pictures}_{t}.jpg" for k, t in (("color", "colour"), ("normal", "normal"), ("orm", "orm"))} if pictures else None)
    if family:
        m["family"] = family
    if label:
        m["label"] = dict(pt=label[0], en=label[1])
    return {**m, **more}


LABEL = {"oak": ("Carvalho mel", "Honey oak"), "walnut": ("Nogueira escura", "Dark walnut"), "steel": ("Aço", "Steel"), "chrome": ("Cromado", "Chrome"), "brass": ("Latão", "Brass"), "gold": ("Dourado", "Gold"), "white": ("Branco", "White"), "fabric": ("Cinza azulado", "Blue grey"),
         "linen": ("Linho cru", "Raw linen"), "cushion": ("Areia escura", "Dark sand"), "red": ("Vermelho", "Red"), "duvet": ("Azul claro", "Light blue"), "throw": ("Manta", "Throw"), "inox": ("Inox", "Stainless steel"), "beech": ("Faia", "Beech")}
materials = []
for p in today:
    pictures, rough, metal = OWN.get(p["name"], FINISH.get(p["finish"], (None, 0.6, 0)))
    family = "fabric" if p["name"] in ("fabric", "linen", "cushion", "red", "duvet", "throw") else "metal" if p["name"] in ("steel", "chrome", "brass", "gold", "inox") else FAMILY.get(p["finish"]) if p["name"] in LABEL else None
    materials.append(entry(p["name"], p["finish"], p["rgb"], pictures, rough, metal, family, LABEL.get(p["name"]), **({"sheen": 0.4} if family == "fabric" else {})))

wood = lambda n, rgb, s, pt, en, rough=0.48, **k: entry(n, "wood", rgb, s, rough, 0, "wood", (pt, en), coat=0.12, **k)
cloth = lambda n, rgb, pt, en, s="cloth_weave": entry(n, "plaster", rgb, s, 0.92, 0, "fabric", (pt, en), sheen=0.5)
paint = lambda n, rgb, pt, en, rough=0.38: entry(n, "paint", rgb, None, rough, 0, "paint", (pt, en), coat=0.15)
metal = lambda n, rgb, pt, en, rough=0.36, s=None, m=1: entry(n, "metal", rgb, s, rough, m, "metal", (pt, en))
stone = lambda n, f, rgb, s, pt, en, rough: entry(n, f, rgb, s, rough, 0, "stone", (pt, en))
materials += [
    wood("oak_natural", "#b98f60", "wood_oak", "Carvalho natural", "Natural oak"), wood("oak_pale", "#d3b58c", "wood_oak", "Carvalho claro", "Pale oak"), wood("oak_smoked", "#6d5139", "wood_oak", "Carvalho defumado", "Smoked oak"),
    wood("walnut_warm", "#6f472b", "wood_walnut", "Nogueira", "Walnut"), wood("cherry", "#96532f", "wood_fine", "Cerejeira", "Cherry"), wood("teak", "#a9743f", "wood_figured", "Teca", "Teak"), wood("pine", "#d6ae78", "wood_figured", "Pinus", "Pine"),
    wood("maple", "#dcc39c", "wood_fine", "Bordo", "Maple"), wood("ebonised", "#2c2623", "wood_oak", "Preto ebanizado", "Ebonised"), wood("weathered", "#93887a", "wood_figured", "Madeira cinza do tempo", "Weathered wood", 0.8),
    entry("painted_white", "paint", "#e9e7e0", "wood_fine", 0.5, 0, "wood", ("Madeira pintada de branco", "White painted wood"), coat=0.1, detail=0.22), entry("painted_sage", "paint", "#8b9c86", "wood_fine", 0.5, 0, "wood", ("Madeira pintada de sálvia", "Sage painted wood"), coat=0.1, detail=0.3),
    entry("painted_navy", "paint", "#33475c", "wood_fine", 0.5, 0, "wood", ("Madeira pintada de azul", "Navy painted wood"), coat=0.1, detail=0.3),
    paint("lacquer_white", "#ecebe6", "Laca branca", "White lacquer"), paint("lacquer_graphite", "#3b4043", "Laca grafite", "Graphite lacquer"), paint("lacquer_sage", "#93a58f", "Laca sálvia", "Sage lacquer"), paint("lacquer_terracotta", "#a9593d", "Laca terracota", "Terracotta lacquer"),
    cloth("cloth_petrol", "#2f7284", "Azul petróleo", "Petrol blue"), cloth("cloth_navy", "#2b3b56", "Azul-marinho", "Navy"), cloth("cloth_mustard", "#d99b3c", "Mostarda", "Mustard"), cloth("cloth_sand", "#cbbba0", "Areia", "Sand"), cloth("cloth_graphite", "#4c5257", "Grafite", "Graphite"),
    cloth("cloth_terracotta", "#b35d3f", "Terracota", "Terracotta"), cloth("cloth_olive", "#77794f", "Oliva", "Olive"), cloth("cloth_cream", "#e6ddcb", "Creme", "Cream"), cloth("cloth_wine", "#782537", "Vinho", "Wine"), cloth("cloth_blush", "#cf9d8d", "Rosa seco", "Blush"),
    entry("graphite", "metal", "#4a5055", None, 0.48, 0.12, "metal", ("Alumínio grafite", "Graphite aluminium")), entry("alu_white", "paint", "#eceeed", None, 0.35, 0, "metal", ("Alumínio branco", "White aluminium")), metal("alu_natural", "#b7bbbd", "Alumínio natural", "Natural aluminium", 0.34, "metal_brushed"),
    entry("alu_bronze", "metal", "#5f4a38", None, 0.42, 0.3, "metal", ("Alumínio bronze", "Bronze aluminium")), entry("iron_black", "metal", "#292b2d", None, 0.55, 0.1, "metal", ("Ferro preto", "Black iron")), metal("steel_brushed", "#bfc3c5", "Aço escovado", "Brushed steel", 0.32, "metal_brushed"),
    entry("glass", "glass", "#dfeae8", None, 0.02, 0, "glass", ("Vidro incolor", "Clear glass"), alpha=0.16), entry("glass_blue", "glass", "#31566b", None, 0.02, 0, "glass", ("Vidro azulado", "Blue glass"), alpha=0.55), entry("glass_smoke", "glass", "#3d4142", None, 0.02, 0, "glass", ("Vidro fumê", "Smoked glass"), alpha=0.6),
    entry("glass_frosted", "glass", "#e7efee", None, 0.55, 0, "glass", ("Vidro jateado", "Frosted glass"), alpha=0.72), entry("glass_edge", "glass", "#6fa598", None, 0.08, 0, alpha=0.8), entry("gasket", "none", "#17191a", None, 0.85, 0),
    stone("granite_grey", "stone", "#a9a8a4", "granite", "Granito cinza", "Grey granite", 0.35), stone("granite_beige", "stone", "#c4b096", "granite", "Granito bege", "Beige granite", 0.35), stone("granite_black", "stone", "#3a3a3b", "granite", "Granito preto", "Black granite", 0.3),
    stone("concrete_fair", "concrete", "#b3b0a8", "concrete", "Concreto aparente", "Fair-faced concrete", 0.8), stone("concrete_dark", "concrete", "#7f7e7a", "concrete", "Concreto escuro", "Dark concrete", 0.8), entry("stone", "stone", "#c2b9a8", "concrete", 0.6, 0),
    entry("book", "plaster", "#6b4a3a", "cloth_linen", 0.7, 0), entry("book_teal", "plaster", "#2f8f8a", "cloth_linen", 0.62, 0), entry("book_navy", "plaster", "#24405a", "cloth_linen", 0.62, 0), entry("book_slate", "plaster", "#43505c", "cloth_linen", 0.62, 0),
    entry("book_rust", "plaster", "#c0562f", "cloth_linen", 0.62, 0), entry("book_ochre", "plaster", "#d99a35", "cloth_linen", 0.62, 0), entry("book_bone", "plaster", "#d9d2c3", "cloth_linen", 0.62, 0), entry("book_wine", "plaster", "#75283a", "cloth_linen", 0.62, 0),
    entry("label_cream", "paint", "#efe6cf", None, 0.7, 0), entry("label_gold", "foil", "#e0bb62", None, 0.5, 0.35), entry("felt", "plaster", "#2d2b29", None, 0.98, 0),
    entry("shade_cloth", "plaster", "#f0dfbd", "cloth_linen", 0.95, 0, "fabric", ("Cúpula creme", "Cream shade"), glow=0.6), entry("bulb_warm", "none", "#fff2d8", None, 0.4, 0, glow=1.0),
    # what the studio's own scenes are made of
    entry("wall_paint", "emulsion", "#e8e2d6", "paint_rolled", 0.92, 0, "wall", ("Tinta areia", "Sand paint")), entry("wall_paint_deep", "emulsion", "#8da19b", "paint_rolled", 0.92, 0, "wall", ("Tinta verde-água", "Sea green paint")), entry("wall_render", "stucco", "#dcd4c5", "render", 0.92, 0, "wall", ("Reboco claro", "Pale render")),
    entry("wall_render_deep", "stucco", "#b98a68", "render", 0.92, 0, "wall", ("Reboco terroso", "Earth render")), entry("floor_planks", "laminate", "#b08a62", "floor_planks", 0.42, 0, coat=0.15), entry("floor_porcelain_light", "porcelain", "#d5d0c5", "floor_porcelain", 0.5, 0),
    entry("paving", "concrete", "#b4b0a6", "paving", 0.85, 0, vary=0.12), entry("asphalt", "concrete", "#4b4d4f", "asphalt", 0.92, 0, vary=0.16), entry("grass", "none", "#6d7a48", "grass", 0.95, 0, vary=0.3), entry("kerb", "concrete", "#bdbab1", "concrete", 0.85, 0), entry("road_paint", "paint", "#e9e8e2", None, 0.8, 0),
    # construction
    entry("brick_red", "brick", "#a27c65", "brick", 0.85, 0, "masonry", ("Tijolo aparente", "Exposed brick")), entry("brick_white", "brick", "#dcd6cb", "brick", 0.8, 0, "masonry", ("Tijolo pintado de branco", "White painted brick"), detail=0.55), entry("brick_dark", "brick", "#5b4a43", "brick", 0.85, 0, "masonry", ("Tijolo escuro", "Dark brick")),
    entry("block_grey", "concrete", "#8d8d8b", "block", 0.9, 0, "masonry", ("Bloco de concreto", "Concrete block")), entry("stone_rubble", "stone", "#948972", "rubble", 0.85, 0, "masonry", ("Pedra irregular", "Rubble stone")), entry("stone_ashlar", "stone", "#8b887c", "ashlar", 0.85, 0, "masonry", ("Pedra talhada", "Ashlar stone")),
    entry("wall_white", "emulsion", "#f0eee8", "paint_rolled", 0.92, 0, "wall", ("Tinta branca", "White paint")), entry("wall_grey", "emulsion", "#b4b5b2", "paint_rolled", 0.92, 0, "wall", ("Tinta cinza", "Grey paint")), entry("wall_clay", "emulsion", "#b9775a", "paint_rolled", 0.92, 0, "wall", ("Tinta barro", "Clay paint")), entry("wall_blue", "emulsion", "#4f6b80", "paint_rolled", 0.92, 0, "wall", ("Tinta azul", "Blue paint")), entry("wall_olive", "emulsion", "#7d8264", "paint_rolled", 0.92, 0, "wall", ("Tinta oliva", "Olive paint")),
    stone("marble_white", "stone", "#c9cad0", "marble", "Mármore branco", "White marble", 0.16), stone("marble_black", "stone", "#3d3f3e", "marble_dark", "Mármore preto", "Black marble", 0.14), stone("travertine", "stone", "#dfccac", "travertine", "Travertino", "Travertine", 0.3), stone("terrazzo_light", "terrazzo", "#ccc7c2", "terrazzo", "Granilite claro", "Light terrazzo", 0.25),
    entry("gravel", "stone", "#837f74", "gravel", 0.95, 0, vary=0.1), entry("steel_tread", "metal", "#8b8d90", "tread_plate", 0.4, 0.9), entry("carpet_sand", "fibre", "#bcb094", "carpet", 0.98, 0, "carpet", ("Carpete areia", "Sand carpet")), entry("carpet_graphite", "fibre", "#4c4f54", "carpet", 0.98, 0, "carpet", ("Carpete grafite", "Graphite carpet")),
    entry("tile_white", "wall_tile", "#eceeec", "tile_small", 0.2, 0, "tile", ("Azulejo branco", "White tile")), entry("tile_sea", "wall_tile", "#6fa7a3", "tile_small", 0.2, 0, "tile", ("Azulejo verde-mar", "Sea green tile")), entry("tile_navy", "wall_tile", "#33506e", "tile_small", 0.2, 0, "tile", ("Azulejo azul", "Blue tile")),
    entry("terracotta", "ceramic", "#b8694a", "concrete", 0.8, 0, "clay", ("Barro cozido", "Terracotta"), detail=0.6), entry("clay_white", "ceramic", "#e9e4d8", "concrete", 0.5, 0, "clay", ("Cerâmica branca", "White clay"), detail=0.3), entry("clay_blue", "ceramic", "#3f6d92", None, 0.2, 0, "clay", ("Esmaltado azul", "Blue glaze"), coat=0.6),
    entry("glass_block", "glass", "#b9d6d1", None, 0.12, 0, "glass", ("Vidro esverdeado", "Greenish glass"), alpha=0.8), entry("glass_amber", "glass", "#b9853a", None, 0.05, 0, "glass", ("Vidro âmbar", "Amber glass"), alpha=0.6), entry("glass_ruby", "glass", "#8e2b30", None, 0.05, 0, "glass", ("Vidro rubi", "Ruby glass"), alpha=0.65), entry("glass_green", "glass", "#3f7a52", None, 0.05, 0, "glass", ("Vidro verde", "Green glass"), alpha=0.62), entry("glass_cobalt", "glass", "#2c4f94", None, 0.05, 0, "glass", ("Vidro cobalto", "Cobalt glass"), alpha=0.65),
    entry("screen_mesh", "glass", "#23282a", None, 0.9, 0, alpha=0.42), entry("rubber", "none", "#1c1d1e", None, 0.9, 0), entry("safety_red", "paint", "#a8262b", None, 0.42, 0, "paint", ("Vermelho", "Red")), entry("safety_yellow", "paint", "#e2ae1c", None, 0.42, 0, "paint", ("Amarelo", "Yellow")), entry("safety_green", "paint", "#1f7a4c", None, 0.42, 0, "paint", ("Verde", "Green")), entry("signal_white", "paint", "#f4f4f0", None, 0.5, 0),
    entry("lacquer_blue", "paint", "#3d6582", None, 0.38, 0, "paint", ("Laca azul", "Blue lacquer"), coat=0.15), entry("lacquer_black", "paint", "#262829", None, 0.35, 0, "paint", ("Laca preta", "Black lacquer"), coat=0.2), entry("galvanised", "metal", "#a4a9ab", "metal_brushed", 0.5, 0.8, "metal", ("Galvanizado", "Galvanised")), entry("copper", "metal", "#b06a45", None, 0.35, 1, "metal", ("Cobre", "Copper")),
    entry("lamp_strip", "none", "#fff1d6", None, 0.5, 0, glow=1.0), entry("led_red", "none", "#d8342f", None, 0.4, 0, glow=1.0),
    entry("person", "none", "#8f9aa0", None, 0.9, 0),
]
who = {"poly": "Poly Haven", "acg": "ambientCG (Lennart Demes)"}
licences = [dict(what=f"textures/{o}_*.jpg", source=f"https://polyhaven.com/a/{s}", licence="CC0-1.0", holder=h) for o, s, h in (
    ("wood_oak", "oak_veneer_01", "Jenelle van Heerden, Poly Haven"), ("wood_walnut", "walnut_veneer", "Jenelle van Heerden, Poly Haven"), ("wood_figured", "teak_veneer", "Jenelle van Heerden, Poly Haven"), ("wood_fine", "white_maple_veneer", "Jenelle van Heerden, Poly Haven"), ("floor_planks", "wood_floor", "Dimitrios Savva, Poly Haven"))]
licences += [dict(what=f"textures/{o}_*.jpg", source=f"https://ambientcg.com/a/{s}", licence="CC0-1.0", holder=who["acg"]) for o, s in (("cloth_weave", "Fabric030"), ("brick", "Bricks059"), ("block", "Bricks066"), ("rubble", "Bricks075A"), ("ashlar", "Bricks076A"), ("marble", "Marble012"), ("marble_dark", "Marble016"), ("travertine", "Travertine009"), ("terrazzo", "Terrazzo005"), ("gravel", "Gravel022"), ("carpet", "Carpet016"), ("tread_plate", "DiamondPlate008C"), ("cloth_linen", "Fabric066"), ("granite", "Granite002A"), ("concrete", "Concrete034"), ("paving", "Concrete034"), ("render", "Plaster001"), ("asphalt", "Asphalt031"), ("grass", "Grass005"), ("metal_brushed", "Metal009"))]
licences += [dict(what="textures/paint_rolled_*.jpg, floor_porcelain_*.jpg, tile_small_*.jpg, paper_edge_*.jpg, card_*.png", source="made by tools/make_textures.py", licence="CC0-1.0", holder="this project"),
             dict(what="studio/skies/day.jpg", source="https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky", licence="CC0-1.0", holder="Greg Zaal, Jarod Guest, Poly Haven"), dict(what="studio/skies/night.jpg", source="made by tools/make_textures.py", licence="CC0-1.0", holder="this project"),
             dict(what="studio/vendor/three (the studio page only)", source="https://github.com/mrdoob/three.js, 0.178.0", licence="MIT", holder="three.js authors"), dict(what="recipes and pictures of the objects", source="made for this project", licence="the project's own", holder="the game's owner")]
names = [m["name"] for m in materials]
assert len(set(names)) == len(names), [n for n in names if names.count(n) > 1]
with open(os.path.join(ROOT, "objects", "materials.json"), "w", encoding="utf8") as f:
    f.write('{\n "materials": [\n' + ",\n".join("  " + json.dumps(m, ensure_ascii=False) for m in materials) + '\n ],\n "licences": [\n' + ",\n".join("  " + json.dumps(l, ensure_ascii=False) for l in licences) + "\n ]\n}\n")
print(len(materials), "materials,", len(licences), "licences")
