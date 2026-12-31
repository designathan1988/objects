"""Writes objects/materials.json: the game's own 91 names of today (their colours untouched) and the studio's new ones.
Usage: python tools/make_materials.py"""
import json, os, re, tempfile
try:
    import fcntl
    only = open(os.path.join(tempfile.gettempdir(), "city_materials.lock"), "w")
    fcntl.flock(only, fcntl.LOCK_EX)  # let go when this ends: several people may add materials at once
except ImportError:  # Windows
    pass

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
today = json.load(open(os.path.join(ROOT, "reference", "today_furniture.json"), encoding="utf8"))["palette"]
# texture set: metres a picture covers, roughness, metal
SETS = {"wood_oak": 1.83, "wood_walnut": 1.8, "wood_figured": 1.0, "wood_fine": 1.0, "floor_planks": 1.7, "cloth_weave": 0.3, "cloth_linen": 0.25, "granite": 0.38, "concrete": 1.6, "render": 1.2,
        "asphalt": 2.0, "grass": 1.6, "metal_brushed": 0.35, "paint_rolled": 0.45, "floor_porcelain": 1.2, "paving": 1.6, "paper_edge": 0.12, "brick": 1.05, "block": 2.4, "rubble": 2.0, "ashlar": 2.0, "marble": 1.6, "marble_dark": 1.6, "travertine": 1.2, "terrazzo": 0.6, "gravel": 1.5, "carpet": 0.8, "tile_barrel": 3.2, "tile_roman": 2.9, "slate": 3.0, "scales": 1.8, "thatch": 2.0, "cobble": 1.5, "mosaic": 3.0, "paver": 2.2, "bark": 1.5, "ceiling_tile": 3.75, "moss": 1.2, "soil": 1.5, "rock": 2.0, "tactile": 1.0, "corrugated": 0.608, "ripple": 1.6, "foliage": 0.45, "parquet_herringbone": 1.44, "parquet_squares": 1.2, "tread_plate": 0.5, "tile_small": 0.6}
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
BRIGHT = {"brass": "#cbaa62", "gold": "#e9c670"}  # a metal has no colour of its own but what it mirrors: with the flat colour of the palette it came out olive
materials = []
for p in today:
    pictures, rough, metal = OWN.get(p["name"], FINISH.get(p["finish"], (None, 0.6, 0)))
    family = "fabric" if p["name"] in ("fabric", "linen", "cushion", "red", "duvet", "throw") else "metal" if p["name"] in ("steel", "chrome", "brass", "gold", "inox") else FAMILY.get(p["finish"]) if p["name"] in LABEL else None
    materials.append(entry(p["name"], p["finish"], BRIGHT.get(p["name"], p["rgb"]), pictures, rough, metal, family, LABEL.get(p["name"]), **({"sheen": 0.4} if family == "fabric" else {})))

wood = lambda n, rgb, s, pt, en, rough=0.48, **k: entry(n, "wood", rgb, s, rough, 0, "wood", (pt, en), coat=0.12, **k)
cloth = lambda n, rgb, pt, en, s="cloth_weave": entry(n, "plaster", rgb, s, 0.92, 0, "fabric", (pt, en), sheen=0.5)
paint = lambda n, rgb, pt, en, rough=0.38: entry(n, "paint", rgb, None, rough, 0, "paint", (pt, en), coat=0.15)
metal = lambda n, rgb, pt, en, rough=0.36, s=None, m=1: entry(n, "metal", rgb, s, rough, m, "metal", (pt, en))
stone = lambda n, f, rgb, s, pt, en, rough: entry(n, f, rgb, s, rough, 0, "stone", (pt, en))
materials += [
    wood("oak_natural", "#b98f60", "wood_oak", "Carvalho natural", "Natural oak"), wood("oak_pale", "#d3b58c", "wood_oak", "Carvalho claro", "Pale oak"), wood("oak_smoked", "#6d5139", "wood_oak", "Carvalho defumado", "Smoked oak"),
    wood("walnut_warm", "#6f472b", "wood_walnut", "Nogueira", "Walnut"), wood("cherry", "#96532f", "wood_fine", "Cerejeira", "Cherry"), wood("teak", "#a9743f", "wood_figured", "Teca", "Teak"), wood("pine", "#d6ae78", "wood_figured", "Pinus", "Pine"),
    wood("maple", "#dcc39c", "wood_fine", "Bordo", "Maple"), wood("ebonised", "#2c2623", "wood_oak", "Preto ebanizado", "Ebonised"), wood("weathered", "#93887a", "wood_figured", "Madeira cinza do tempo", "Weathered wood", 0.8),
    entry("painted_white", "paint", "#e9e7e0", "wood_fine", 0.5, 0, "wood", ("Madeira pintada de branco", "White painted wood"), coat=0.1, detail=0.12, normal=0.3), entry("painted_sage", "paint", "#8b9c86", "wood_fine", 0.5, 0, "wood", ("Madeira pintada de sálvia", "Sage painted wood"), coat=0.1, detail=0.2, normal=0.35),
    entry("painted_navy", "paint", "#33475c", "wood_fine", 0.5, 0, "wood", ("Madeira pintada de azul", "Navy painted wood"), coat=0.1, detail=0.2, normal=0.35),
    paint("lacquer_white", "#ecebe6", "Laca branca", "White lacquer"), paint("lacquer_graphite", "#3b4043", "Laca grafite", "Graphite lacquer"), paint("lacquer_sage", "#93a58f", "Laca sálvia", "Sage lacquer"), paint("lacquer_terracotta", "#a9593d", "Laca terracota", "Terracotta lacquer"),
    cloth("cloth_petrol", "#2f7284", "Azul petróleo", "Petrol blue"), cloth("cloth_navy", "#2b3b56", "Azul-marinho", "Navy"), cloth("cloth_mustard", "#d99b3c", "Mostarda", "Mustard"), cloth("cloth_sand", "#cbbba0", "Areia", "Sand"), cloth("cloth_graphite", "#4c5257", "Grafite", "Graphite"),
    cloth("cloth_terracotta", "#b35d3f", "Terracota", "Terracotta"), cloth("cloth_olive", "#77794f", "Oliva", "Olive"), cloth("cloth_cream", "#e6ddcb", "Creme", "Cream"), cloth("cloth_wine", "#782537", "Vinho", "Wine"), cloth("cloth_blush", "#cf9d8d", "Rosa seco", "Blush"),
    entry("graphite", "metal", "#4a5055", None, 0.48, 0.12, "metal", ("Alumínio grafite", "Graphite aluminium")), entry("alu_white", "paint", "#eceeed", None, 0.35, 0, "metal", ("Alumínio branco", "White aluminium")), metal("alu_natural", "#b7bbbd", "Alumínio natural", "Natural aluminium", 0.34, "metal_brushed"),
    entry("alu_bronze", "metal", "#5f4a38", None, 0.42, 0.3, "metal", ("Alumínio bronze", "Bronze aluminium")), entry("iron_black", "metal", "#292b2d", None, 0.55, 0.1, "metal", ("Ferro preto", "Black iron")), metal("steel_brushed", "#bfc3c5", "Aço escovado", "Brushed steel", 0.32, "metal_brushed"),
    entry("glass", "glass", "#dfeae8", None, 0.02, 0, "glass", ("Vidro incolor", "Clear glass"), alpha=0.16), entry("glass_blue", "glass", "#31566b", None, 0.02, 0, "glass", ("Vidro azulado", "Blue glass"), alpha=0.55), entry("glass_smoke", "glass", "#3d4142", None, 0.02, 0, "glass", ("Vidro fumê", "Smoked glass"), alpha=0.6),
    entry("glass_frosted", "glass", "#e7efee", None, 0.55, 0, "glass", ("Vidro jateado", "Frosted glass"), alpha=0.72), entry("glass_edge", "glass", "#6fa598", None, 0.08, 0, alpha=0.8), entry("gasket", "none", "#17191a", None, 0.85, 0),
    stone("granite_grey", "stone", "#a9a8a4", "granite", "Granito cinza", "Grey granite", 0.35), stone("granite_beige", "stone", "#c4b096", "granite", "Granito bege", "Beige granite", 0.35), stone("granite_black", "stone", "#3a3a3b", "granite", "Granito preto", "Black granite", 0.3),
    stone("concrete_fair", "concrete", "#b3b0a8", "concrete", "Concreto aparente", "Fair-faced concrete", 0.8), stone("concrete_formed", "concrete", "#aeaaa0", "concrete", "Concreto com marcas da fôrma", "Board-marked concrete", 0.8), stone("concrete_dark", "concrete", "#7f7e7a", "concrete", "Concreto escuro", "Dark concrete", 0.8), entry("stone", "stone", "#c2b9a8", "concrete", 0.6, 0),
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
    entry("lacquer_blue", "paint", "#3d6582", None, 0.38, 0, "paint", ("Laca azul", "Blue lacquer"), coat=0.15), entry("lacquer_black", "paint", "#262829", None, 0.35, 0, "paint", ("Laca preta", "Black lacquer"), coat=0.2), entry("galvanised", "metal", "#a4a9ab", "metal_brushed", 0.5, 0.8, "metal", ("Galvanizado", "Galvanised")), entry("copper", "metal", "#c4835d", None, 0.35, 1, "metal", ("Cobre", "Copper")),
    entry("lamp_strip", "none", "#fff1d6", None, 0.5, 0, glow=1.0), entry("led_red", "none", "#e8261c", None, 0.4, 0, glow=0.13),
    entry("roof_clay", "roofing", "#a8573a", "tile_barrel", 0.8, 0, "roofing", ("Telha de barro", "Clay tile")), entry("roof_clay_aged", "roofing", "#7d5444", "tile_barrel", 0.85, 0, "roofing", ("Telha de barro envelhecida", "Weathered clay tile")), entry("roof_clay_pale", "roofing", "#c79a78", "tile_barrel", 0.8, 0, "roofing", ("Telha palha", "Straw-coloured tile")), entry("roof_concrete", "roofing", "#6f7275", "tile_roman", 0.75, 0, "roofing", ("Telha de concreto cinza", "Grey concrete tile")), entry("roof_concrete_red", "roofing", "#9a5a45", "tile_roman", 0.75, 0, "roofing", ("Telha de concreto terracota", "Terracotta concrete tile")), entry("roof_slate", "slate", "#4a4f55", "slate", 0.6, 0, "roofing", ("Ardósia", "Slate")), entry("roof_shingle", "roofing", "#5a4b41", "slate", 0.9, 0, "roofing", ("Telha shingle marrom", "Brown shingle")), entry("roof_scales", "slate", "#5b6470", "scales", 0.55, 0, "roofing", ("Escamas de ardósia", "Slate scales")), entry("roof_scales_copper", "roofing", "#6d9b86", "scales", 0.6, 0.2, "roofing", ("Escamas de cobre patinado", "Aged copper scales")), entry("roof_thatch", "roofing", "#8a7452", "thatch", 0.98, 0, "roofing", ("Sapê", "Thatch")),
    entry("sheet_galvanised", "roofing", "#a9adae", "corrugated", 0.42, 0.7, "sheet", ("Telha metálica", "Metal sheet")), entry("sheet_white", "roofing", "#dfe1de", "corrugated", 0.45, 0.1, "sheet", ("Telha sanduíche branca", "White metal sheet")), entry("sheet_graphite", "roofing", "#44494c", "corrugated", 0.45, 0.2, "sheet", ("Telha metálica grafite", "Graphite metal sheet")), entry("sheet_fibre", "roofing", "#9c9a92", "corrugated", 0.9, 0, "sheet", ("Fibrocimento", "Fibre cement")), entry("sheet_green", "roofing", "#4f6f5c", "corrugated", 0.45, 0.1, "sheet", ("Telha metálica verde", "Green metal sheet")),
    entry("cobble", "stone", "#7f7b75", "cobble", 0.85, 0, "paving", ("Paralelepípedo", "Granite setts")), entry("mosaic_light", "stone", "#c9c3b6", "mosaic", 0.8, 0, "paving", ("Pedra portuguesa clara", "Light stone mosaic")), entry("mosaic_dark", "stone", "#3f4143", "mosaic", 0.8, 0, "paving", ("Pedra portuguesa preta", "Black stone mosaic")), entry("paver_red", "brick", "#9c6656", "paver", 0.85, 0, "paving", ("Tijolo de piso", "Brick paver")), entry("paver_grey", "concrete", "#8e8e8a", "paver", 0.85, 0, "paving", ("Bloco intertravado cinza", "Grey block paver")),
    entry("bark", "wood", "#6b5a48", "bark", 0.95, 0), entry("soil", "none", "#4a372a", "soil", 0.98, 0), entry("moss", "none", "#4c6a2c", "moss", 0.98, 0), entry("hedge_body", "none", "#4a6829", "foliage", 0.8, 0), entry("rock", "stone", "#6d6a64", "rock", 0.9, 0), entry("ceiling_mineral", "panel", "#eceae4", "ceiling_tile", 0.95, 0), entry("tactile_yellow", "tile", "#d9b13a", "tactile", 0.7, 0, "tactile", ("Amarelo", "Yellow")), entry("tactile_red", "tile", "#8f3f35", "tactile", 0.7, 0, "tactile", ("Vermelho", "Red")), entry("tactile_grey", "tile", "#7d8083", "tactile", 0.7, 0, "tactile", ("Cinza", "Grey")),
    entry("water", "glass", "#5fa3b0", "ripple", 0.05, 0, alpha=0.62), entry("leaf_hedge", "none", "#55752f", "foliage", 0.62, 0, "leaf", ("Verde folha", "Leaf green")), entry("leaf_deep", "none", "#3a5a2c", "foliage", 0.6, 0, "leaf", ("Verde escuro", "Deep green")), entry("leaf_lime", "none", "#86983f", "foliage", 0.62, 0, "leaf", ("Verde limão", "Lime green")), entry("leaf_wine", "none", "#6b3038", "foliage", 0.6, 0, "leaf", ("Vinho", "Wine red")), entry("flower_pink", "none", "#d06a8c", None, 0.6, 0, "flower", ("Rosa", "Pink")), entry("flower_yellow", "none", "#e3b53a", None, 0.6, 0, "flower", ("Amarela", "Yellow")), entry("flower_white", "none", "#efece4", None, 0.6, 0, "flower", ("Branca", "White")), entry("flower_red", "none", "#b8322f", None, 0.6, 0, "flower", ("Vermelha", "Red")),
    entry("parquet_oak", "wood", "#a9835a", "parquet_herringbone", 0.45, 0, "parquet", ("Espinha de peixe, carvalho", "Herringbone, oak")), entry("parquet_walnut", "wood", "#6d4a33", "parquet_herringbone", 0.42, 0, "parquet", ("Espinha de peixe, nogueira", "Herringbone, walnut")), entry("parquet_pale", "wood", "#c9b393", "parquet_herringbone", 0.5, 0, "parquet", ("Espinha de peixe, claro", "Herringbone, pale")), entry("parquet_blocks", "wood", "#96653d", "parquet_squares", 0.4, 0, "parquet", ("Tacos em quadrados", "Parquet squares")), entry("parquet_blocks_dark", "wood", "#5d3c2a", "parquet_squares", 0.4, 0, "parquet", ("Tacos escuros", "Dark parquet squares")),
    entry("vinyl_grey", "vinyl_tile", "#a8a6a0", "wood_fine", 0.55, 0, "vinyl", ("Vinílico cinza", "Grey vinyl")), entry("vinyl_oak", "vinyl_tile", "#b08a63", "wood_oak", 0.55, 0, "vinyl", ("Vinílico carvalho", "Oak vinyl")), entry("vinyl_walnut", "vinyl_tile", "#6b4b36", "wood_walnut", 0.55, 0, "vinyl", ("Vinílico nogueira", "Walnut vinyl")), entry("vinyl_blue", "vinyl_sheet", "#5c7f96", None, 0.55, 0, "vinyl", ("Vinílico azul liso", "Plain blue vinyl")),
    entry("ceramic_white", "ceramic", "#e9e8e3", None, 0.22, 0, "ceramic", ("Cerâmica branca", "White ceramic")), entry("ceramic_sand", "ceramic", "#cdbb9d", "concrete", 0.35, 0, "ceramic", ("Cerâmica areia", "Sand ceramic"), detail=0.5), entry("ceramic_grey", "ceramic", "#8f918f", "concrete", 0.4, 0, "ceramic", ("Cerâmica cinza", "Grey ceramic"), detail=0.6), entry("ceramic_terracotta", "quarry_tile", "#a5593f", "concrete", 0.6, 0, "ceramic", ("Lajotão", "Quarry tile"), detail=0.6), entry("ceramic_green", "ceramic", "#5d8474", None, 0.2, 0, "ceramic", ("Cerâmica verde", "Green ceramic")), entry("ceramic_blue", "ceramic", "#3f658a", None, 0.2, 0, "ceramic", ("Cerâmica azul", "Blue ceramic")), entry("ceramic_black", "ceramic", "#2b2d2f", None, 0.25, 0, "ceramic", ("Cerâmica preta", "Black ceramic")),
    entry("marble_warm", "stone", "#cfccc6", "marble", 0.18, 0, "stone", ("Mármore creme", "Cream marble")), entry("terrazzo_green", "terrazzo", "#6f8078", "terrazzo", 0.25, 0, "stone", ("Granilite verde", "Green terrazzo")), entry("terrazzo_dark", "terrazzo", "#4b4c4e", "terrazzo", 0.25, 0, "stone", ("Granilite escuro", "Dark terrazzo")), entry("vinyl_honey", "vinyl_tile", "#9f7a55", "wood_oak", 0.55, 0, "vinyl", ("Vinílico mel", "Honey vinyl")),
    entry("grout_grey", "none", "#8d8b85", None, 0.9, 0, "grout", ("Rejunte cinza", "Grey grout")), entry("grout_white", "none", "#dcdad3", None, 0.9, 0, "grout", ("Rejunte branco", "White grout")), entry("grout_dark", "none", "#3a3a39", None, 0.9, 0, "grout", ("Rejunte grafite", "Graphite grout")),
    entry("person", "none", "#8f9aa0", None, 0.9, 0),
]
who = {"poly": "Poly Haven", "acg": "ambientCG (Lennart Demes)"}
licences = [dict(what=f"textures/{o}_*.jpg", source=f"https://polyhaven.com/a/{s}", licence="CC0-1.0", holder=h) for o, s, h in (
    ("wood_oak", "oak_veneer_01", "Jenelle van Heerden, Poly Haven"), ("wood_walnut", "walnut_veneer", "Jenelle van Heerden, Poly Haven"), ("wood_figured", "teak_veneer", "Jenelle van Heerden, Poly Haven"), ("wood_fine", "white_maple_veneer", "Jenelle van Heerden, Poly Haven"), ("floor_planks", "wood_floor", "Dimitrios Savva, Poly Haven"))]
licences += [dict(what=f"textures/{o}_*.jpg", source=f"https://ambientcg.com/a/{s}", licence="CC0-1.0", holder=who["acg"]) for o, s in (("cloth_weave", "Fabric030"), ("brick", "Bricks059"), ("block", "Bricks066"), ("rubble", "Bricks075A"), ("ashlar", "Bricks076A"), ("marble", "Marble012"), ("marble_dark", "Marble016"), ("travertine", "Travertine009"), ("terrazzo", "Terrazzo005"), ("gravel", "Gravel022"), ("carpet", "Carpet016"), ("tread_plate", "DiamondPlate008C"), ("tile_barrel", "RoofingTiles014A"), ("tile_roman", "RoofingTiles012A"), ("slate", "RoofingTiles003"), ("scales", "RoofingTiles001"), ("thatch", "ThatchedRoof001A"), ("cobble", "PavingStones070"), ("mosaic", "PavingStones147"), ("paver", "PavingStones092"), ("bark", "Bark012"), ("ceiling_tile", "OfficeCeiling001"), ("moss", "Moss002"), ("soil", "Ground048"), ("rock", "Rock030"), ("tactile", "TactilePaving002"), ("cloth_linen", "Fabric066"), ("granite", "Granite002A"), ("concrete", "Concrete034"), ("paving", "Concrete034"), ("render", "Plaster001"), ("asphalt", "Asphalt031"), ("grass", "Grass005"), ("metal_brushed", "Metal009"))]
licences += [dict(what="textures/block_39x19_*.jpg, twist_*.jpg, checks_red_*.jpg, checks_blue_*.jpg, rink_floor_*.jpg, horse_*.jpg, saddle_*.jpg, strands_*.jpg, card_mesh.png, card_foam_*.png, paint_rolled_*.jpg, floor_porcelain_*.jpg, tile_small_*.jpg, paper_edge_*.jpg, corrugated_*.jpg, parquet_*.jpg (from wood_oak), food_*.jpg, bale_*.jpg, laid_stone_*.jpg, bulbs*.jpg, fair_*.jpg, creases_*.jpg, foliage_*.jpg, ripple_*.jpg, card_*.png", source="made by the scripts tools/make_*textures.py, tools/make_parquet.py, tools/make_lawn_card.py, tools/make_water_cards.py, tools/make_leaves.py and tools/make_plants.py", licence="CC0-1.0", holder="this project"),
             dict(what="studio/skies/day.jpg", source="https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky", licence="CC0-1.0", holder="Greg Zaal, Jarod Guest, Poly Haven"), dict(what="studio/skies/night.jpg", source="made by tools/make_textures.py, tools/make_leaves.py and tools/make_plants.py", licence="CC0-1.0", holder="this project"),
             dict(what="studio/vendor/three (the studio page only)", source="https://github.com/mrdoob/three.js, 0.178.0", licence="MIT", holder="three.js authors"), dict(what="recipes and pictures of the objects", source="made for this project", licence="the project's own", holder="the game's owner")]
licences += [dict(what="textures/globe_*.jpg", source="drawn by tools/make_globe_texture.py; coasts, lakes and rivers from Natural Earth 1:110m, https://github.com/nvkelso/natural-earth-vector (naturalearthdata.com)", licence="CC0-1.0 (Natural Earth: public domain)", holder="this project; Natural Earth")]
licences += [dict(what="textures/cable_*.jpg, honeycomb_*.jpg, arabesque_*.jpg, arabesque_band_*.jpg, glass_beads_*.jpg, glass_flowers_*.jpg, glass_scroll_*.jpg, card_glass_*.png, card_tile_*.png", source="made by tools/make_openings_textures.py", licence="CC0-1.0", holder="this project")]
licences += [dict(what="textures/carved_foliage_*.jpg, stone_worn_*.jpg, stone_aged_*.jpg, rock_limed_*.jpg (over rock_*.jpg)", source="made by tools/make_openings_textures.py", licence="CC0-1.0", holder="this project")]
licences += [dict(what="textures/monument_*.jpg", source="made by tools/make_monument_textures.py over this list's CC0 stone and brick", licence="CC0-1.0", holder="this project")]
licences += [dict(what="textures/vault_courses_*.jpg, vault_stones_*.jpg, vault_herring_*.jpg, roof_leads_*.jpg, band_checker_*.jpg, fan_panel_*.jpg, vault_plaster_*.jpg, worn_stone_*.jpg, board_marks_*.jpg", source="made by tools/make_vault_textures.py", licence="CC0-1.0", holder="this project")]
licences += [dict(what="textures/washed_marble_*.jpg, weathered_marble_*.jpg, combed_marble_*.jpg, nasrid_*.jpg", source="made by tools/make_columns_textures.py", licence="CC0-1.0", holder="this project")]
licences += [dict(what="textures/bass_back_*.jpg, bass_belly_*.jpg, cello_back_*.jpg, cello_belly_*.jpg, pit_floor_*.jpg", source="made by tools/make_pit_textures.py", licence="CC0-1.0", holder="this project")]
licences += [dict(what="textures/spotted_*.jpg, shark_*.jpg, fish_*.jpg, sea_ground_*.jpg, coral_polyp_*.jpg, coral_arm_*.jpg, card_sea*.png, card_bubbles.png, card_shoal.png", source="made by tools/make_sea_textures.py", licence="CC0-1.0", holder="this project")]
licences += [dict(what="textures/hydraulic_*.jpg, azulejo_*.jpg, mosaic_field_*.jpg, mosaic_meander_*.jpg, mosaic_plait_*.jpg, mosaic_medallion_*.jpg, inlay_*.jpg, tatami_*.jpg, wallpaper_*.jpg, millefleurs_*.jpg, tapestry_border_*.jpg, fresco_*.jpg, sky_painted_*.jpg, prayer_rug_*.jpg, screen_irises_*.jpg, screen_pines_*.jpg, screen_bamboo_*.jpg, card_woven_*.png, card_painted_garland.png, card_lace.png, card_pierced_star.png, card_icon_*.png", source="drawn by tools/make_pattern_textures.py and tools/make_wall_prints.py", licence="CC0-1.0", holder="this project")]
licences += [dict(what="textures/carved_*.png", source="made by tools/carve.py from this project's own drawing", licence="CC0-1.0", holder="this project")]
licences += [dict(what="textures/card_reef_*.png", source="made by tools/make_reef_cards.py from this project's own bodies", licence="CC0-1.0", holder="this project")]
licences += [dict(what="textures/card_gilt_*.png", source="made by tools/make_gilt_cards.py from this project's own bodies", licence="CC0-1.0", holder="this project")]
licences += [dict(what=f"textures/{n}_*.jpg", source=f"https://{'ambientcg' if l.get('from') == 'ambientcg' else 'polyhaven'}.com/a/{l['asset']}", licence="CC0-1.0", holder=l["is"]["holder"]) for n, l in json.load(open(os.path.join(ROOT, "tools", "scans.json"), encoding="utf8")).items()]
_leaves = json.load(open(os.path.join(ROOT, "tools", "leaves.json"), encoding="utf8"))
licences += [dict(what="the leaves, petals and flowers in the pictures card_*.png of tools/make_leaves.py and tools/make_plants.py", source="cut out of photographs by tools/leaf_photos.py: " + ", ".join(l.get("url") or f"https://polyhaven.com/a/{l['asset']}" for l in _leaves), licence="CC0-1.0", holder=", ".join(dict.fromkeys(h for l in _leaves for h in l["holder"].split(", "))) + ", Poly Haven")]
licences += [dict(what="textures/card_wild_*.png", source="set together by tools/growth.py from photographed leaves: " + ", ".join(f"https://polyhaven.com/a/{l['asset']}" for l in json.load(open(os.path.join(ROOT, "tools", "growth.json"), encoding="utf8"))), licence="CC0-1.0", holder=", ".join(sorted({l["holder"] for l in json.load(open(os.path.join(ROOT, "tools", "growth.json"), encoding="utf8"))}))),
             dict(what="textures/chance*.png", source="made by tools/make_chance.py", licence="CC0-1.0", holder="this project"),
             dict(what="addons/objects/shaders/surface.gdshaderinc: hex_grid, hex_layer", source="after https://github.com/mmikk/hextile-demo (Practical Real-Time Hex-Tiling, JCGT 11(2), 2022)", licence="MIT", holder="(c) 2022 mmikk")]
licences += [dict(what="textures/tile_joints_*.jpg, reed_face_*.jpg, reed_ends_*.jpg, palm_fibre_*.jpg, palm_moss_*.jpg, house_panels_*.jpg, gilt_scroll_*.jpg, gilt_dents_*.jpg, gable_lower_*.jpg, gable_upper_*.jpg", source="made by tools/make_roof_textures.py", licence="CC0-1.0", holder="this project")]
licences += [dict(what="textures/printed_ribbons_*.jpg, pebbles_set_*.jpg", source="made by tools/make_wall_skins.py", licence="CC0-1.0", holder="this project")]
licences += [dict(what="textures/wicker_weave_*.jpg", source="made by tools/make_wicker_textures.py", licence="CC0-1.0", holder="this project"), dict(what="textures/card_lawn.png", source="made by tools/make_lawn_card.py", licence="CC0-1.0", holder="this project"), dict(what="textures/litter_leaves_*.jpg", source="made by tools/make_leaf_litter.py", licence="CC0-1.0", holder="this project"), dict(what="textures/popcorn_*.jpg", source="made by tools/make_popcorn_texture.py", licence="CC0-1.0", holder="this project"), dict(what="textures/card_sward_*.png", source="made by tools/make_sward.py", licence="CC0-1.0", holder="this project"), dict(what="textures/wind_ripples_*.jpg", source="made by tools/make_sand_texture.py", licence="CC0-1.0", holder="this project")]
_measures = os.path.join(ROOT, "tools", "families", "measures")
for _f in sorted(os.listdir(_measures)):  # bodies measured by tools/sculpt.py on models of a free licence: the numbers and the pictures
    _n, _s = _f[:-5], json.load(open(os.path.join(_measures, _f), encoding="utf8"))["source"]
    _ours = "this project's own" in _s
    _free = "CC0" if _ours else re.search(r", (?:Sketchfab|Poly Haven), (CC0|CC BY 4\.0), http", _s).group(1)
    licences.append(dict(what=f"textures/carved_{_n}.png, {_n}_*.jpg, card_{_n}.png and tools/families/measures/{_f}", source="measured by tools/sculpt.py on: " + _s, licence={"CC0": "CC0-1.0", "CC BY 4.0": "CC-BY-4.0"}.get(_free, _free), holder="this project" if _ours else _s.split(", ")[-4]))
licences += [dict(what="textures/carousel_horse_*_colour.jpg", source="the paint of tools/sculpt.py over the measured carousel horse", licence="CC-BY-4.0", holder="see carousel_horse.json"), dict(what="textures/card_icon_*.png", source="cut by tools/make_icons.py from photographs of paintings: Cleveland Museum of Art 1966.237.a, 1966.237.b, 1966.237.c, 1952.111, 2010.154, https://clevelandart.org/art/1966.237.a", licence="CC0-1.0", holder="Cleveland Museum of Art")]
licences += [dict(what="textures/wool_*.jpg, canvas_*.jpg, pile_*.jpg", source="cut by tools/make_museum_prints.py from photographs of works of the Cleveland Museum of Art: tapestries 1960.176.1, 1960.176.2, 1952.544.2, 1952.544.4, 1942.824; paintings 1958.32, 1967.19, 2018.258, 1987.136, 1947.209, 1975.20; carpets 2015.61, 2008.223, https://clevelandart.org/art/1958.32", licence="CC0-1.0", holder="Cleveland Museum of Art")]
extra = os.path.join(ROOT, "tools", "materials")  # what a family needs besides: one file each, {"materials": [[name, finish, rgb, set, rough, metal, family, [pt, en], {more}]]}
for f in sorted(os.listdir(extra)) if os.path.isdir(extra) else []:
    for m in json.load(open(os.path.join(extra, f), encoding="utf8"))["materials"]:
        materials.append(entry(*m[:6], m[6] if len(m) > 6 else None, m[7] if len(m) > 7 else None, **(m[8] if len(m) > 8 else {})))
names = [m["name"] for m in materials]
assert len(set(names)) == len(names), [n for n in names if names.count(n) > 1]
# every picture must have a licence: one that no line above names is said aloud
import fnmatch, re
named = [w for l in licences for w in re.sub(r" \([^)]*\)", "", l["what"].replace("textures/", "")).split(", ")]
orphans = sorted({f.rsplit("_", 1)[0] for f in os.listdir(os.path.join(ROOT, "objects", "textures")) if not any(fnmatch.fnmatch(f, w) for w in named)})
if orphans: print("WITHOUT A LICENCE:", ", ".join(orphans))
# ------------------------------------------------------------------ what time does to a material that stands outside (the layered shader and the finish of the mesh)
# how: grime in hollows, runs, damp foot, moss, lichen, bare edges, washed where it rains, unevenness of tone. wear: metres of rounding, of what breaks off, of unevenness. A material that says it itself (tools/scans.json) is left alone.
_how = lambda *h, damp_m=0.5, **k: dict(how=list(h), damp_m=damp_m, **k)
AGES = {
    "old": (_how(.60, .35, .50, .28, .40, .35, .30, .45, damp_m=.8), dict(round=.010, chip=.030, uneven=.006)),
    "carved": (_how(.75, .25, .35, .20, .40, .30, .30, .35, damp_m=.6), dict(round=.005, chip=.010)),
    "rock": (_how(.60, .15, .30, .32, .50, .20, .30, .50, damp_m=.4), dict(round=.02)),
    "city": (_how(.34, .30, .34, .07, .06, .25, .22, .22, damp_m=.35), dict(round=.012, chip=.010)),
    "brick": (_how(.34, .22, .36, .07, .06, .20, .20, .20, damp_m=.45), dict(round=.006, chip=.006)),
    "render": (_how(.30, .34, .40, .05, .03, .15, .18, .16, damp_m=.45), dict(round=.010, chip=.008)),
    "polished": (_how(.16, .10, .10, 0, 0, .08, .06, .10, damp_m=.2), dict(round=.004)),
    "roof": (_how(.32, .05, 0, .16, .24, .10, .10, .50), dict(round=.004)),
    "painted": (_how(.24, .30, .32, .03, .02, .12, .14, .12, damp_m=.35), dict(round=.004, chip=.003)),
    "used": (_how(.26, .10, .14, 0, .02, .16, .08, .10, damp_m=.2), {}),
    "ground": (_how(.34, 0, 0, .10, .06, .15, .15, .30), dict(round=.010, chip=.006)),
}
EARTHEN = r"terracotta$|clay_white$|tile_old$|rammed_|cut_andesite|cut_granite|trullo_|reef_rock$"  # burnt and beaten earth and cut rock stand in the open like stone, whatever their finish is called
RULES_ = [  # the first that fits: names, which age, how its picture is laid
    (r"rammed_|terracotta$|clay_white$|tile_old$", "city", "hex"), (r"cut_andesite|cut_granite|trullo_|reef_rock$", "rock", "hex"), (r"brick_(fire|buff|umber)$", "brick", "plain"),
    (r"(worn|aged)_|blocks_|long_|schist|ashlar_|castle_(green|wet|ochre|grey)$|dressed_g|recess_shade|sandstone|limestone|istrian|stone_(rubble|ashlar|worn|aged)|adobe|mud_|plaster_old|vault_|brick_(venice|sand)|mortar_rough|limewash", "old", "plain"), (r"carved_|cornice_|marble_(combed|aged|washed|weathered)", "carved", "plain"),
    (r"rock|cliff_|pebble|crushed", "rock", "hex"), (r"gravel|asphalt$", "ground", "hex"), (r"cobble|paving|paver|kerb", "ground", "plain"), (r"granite|marble_(white|warm|ivory|rose|black|verde)", "polished", "hex"), (r"marble|travertine", "polished", "plain"),
    (r"concrete_(fair|dark|formed|white_smooth)$|shaft$", "city", "hex"), (r"concrete_|block_", "city", "plain"), (r"brick_(red|white|dark)", "brick", "plain"), (r"wall_render|plaster_(blue|rose)|stucco_", "render", "hex"), (r"roof_|tile_plain|shake_|straw_|fibre_grey|asia_|scales_", "roof", "plain"),
]
SCANNED = [  # photographs in true colours (tools/scans.json) in place of drawn or bleached pictures; each material keeps its own colour
    (r"shake_", "scan_shingles", 0), (r"roof_(slate|shingle)$", "scan_slate", 0), (r"tile_plain", "scan_flat_tile", 0), (r"leather_", "scan_leather", 0),
    (r"terracotta$|clay_white$|tile_old$|rammed_|cut_andesite$", "scan_stone_fine", .5),
    (r"concrete_formed$", "scan_concrete_fair", .02), (r"concrete_(fair|dark)$|shaft$", "scan_cement", .3), (r"kerb$", "scan_grain", .5), (r"sandstone(_light|_red)?$|limestone(_grey)?$", "scan_stone_fine", .3), (r"wall_render|limewash$|plaster_(old|blue|rose)$|vault_plaster", "scan_render", .3), (r"aged_", "scan_dressed", .2),
    (r"brick_red$", "scan_brick_red", 0), (r"brick_dark$", "scan_brick_dark", 0), (r"brick_white$", "scan_brick_white", 0), (r"rock(_grey|_dark|_ochre|_red|_pale|_brown)?$", "scan_rock", .4), (r"stone_rubble$", "scan_rubble", .08), (r"stone_ashlar$", "scan_ashlar", 0), (r"cobble$", "scan_cobble", .3), (r"gravel$", "scan_gravel", .6),
]
import re as _re
_scans = json.load(open(os.path.join(ROOT, "tools", "scans.json"), encoding="utf8"))
for m in materials:
    for rule, scan, spin in SCANNED:
        if _re.match(rule, m["name"]) and "is" in _scans[scan]:
            told, line = _scans[scan]["is"], _scans[scan]
            m["maps"] = {k: f"textures/{scan}_{v}.jpg" for k, v in (("color", "colour"), ("normal", "normal"), ("orm", "orm"))}
            m.update(tile_m=told["tile_m"], own=told["own"], surface={"kind": line["kind"], "spin": spin, **({"courses": told["courses"]} if "courses" in told else {})})
            m.pop("detail", None), m.pop("normal", None)
            break
import glob as _glob
_out, _in = {}, {}  # in how many objects of the open air, and of rooms, each material is named
for _f in _glob.glob(os.path.join(ROOT, "objects", "objects", "*", "*.json")):
    _t = open(_f, encoding="utf8").read()
    _where = _in if "/interior/" in _f.replace(os.sep, "/") else _out
    for _n in set(_re.findall(r'"([a-z][a-z0-9_]+)(?:#[0-9a-fA-F]{6})?"', _t)):
        _where[_n] = _where.get(_n, 0) + 1
for m in materials:
    if m.get("weather") or not m.get("maps"):
        continue
    if m["finish"] in ("metal", "wood", "paint", "emulsion", "panel") and _out.get(m["name"], 0) > 2 * _in.get(m["name"], 0):
        m["weather"], m["wear"] = AGES["painted" if m["finish"] == "emulsion" else "used"][0], m.get("wear") or AGES["painted" if m["finish"] == "emulsion" else "used"][1]
        m.setdefault("surface", {"kind": "plain"}), m.setdefault("own", "#bcbcbc")
        continue
    if m["finish"] not in ("stone", "concrete", "brick", "stucco", "roofing", "slate") and not _re.match(EARTHEN, m["name"]):
        continue
    for rule, age, laid in RULES_:
        if _re.match(rule, m["name"]):
            m["weather"], m["wear"] = AGES[age][0], m.get("wear") or AGES[age][1]
            m.setdefault("surface", {"kind": laid}), m.setdefault("own", "#bcbcbc")  # its picture is neutral: 0.5 in linear light
            break
for m in materials:
    if m["name"] == "pine":  # the figure of teak is not that of pine
        m["maps"], m["tile_m"] = {k: f"textures/wood_oak_{v}.jpg" for k, v in (("color", "colour"), ("normal", "normal"), ("orm", "orm"))}, SETS["wood_oak"]
for m in materials:  # board-marked concrete keeps its edges
    if m["name"] == "concrete_formed":
        m["wear"] = dict(round=.005, chip=.004)
for m in materials:  # leaves and flowers are lit as the body they make together (the finish of the mesh)
    if m.get("family", "").split(" ")[0] in ("leaf", "flower", "crown", "plume"):
        m["soft"], m["rough"] = "crown", max(m["rough"], 0.85)
BOOK = os.path.join(ROOT, "objects", "materials.json")
with open(BOOK + ".new", "w", encoding="utf8") as f:
    f.write('{\n "materials": [\n' + ",\n".join("  " + json.dumps(m, ensure_ascii=False) for m in materials) + '\n ],\n "licences": [\n' + ",\n".join("  " + json.dumps(l, ensure_ascii=False) for l in licences) + "\n ]\n}\n")
os.replace(BOOK + ".new", BOOK)
print(len(materials), "materials,", len(licences), "licences")
