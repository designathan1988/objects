"""Writes objects/index.json, the studio's list of what exists, and studio/catalogue.json, the whole list with what is still to come.
Usage: python tools/build_index.py"""
import csv, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GROUPS = {"build.monuments": "Monumentos", "build.fortress": "Castelos e fortes", "build.future": "Futuro", "interior.period": "Épocas e culturas", "interior.crafts": "Ofícios antigos", "city.industry": "Indústria pesada",
          "build.walls": "Paredes", "build.doors": "Portas", "build.windows": "Janelas", "build.facade": "Fachada", "build.structure": "Estrutura", "build.stairs": "Escadas e elevadores", "build.guards": "Guarda-corpos", "build.roofs": "Telhados", "build.roof_gear": "Sobre o telhado", "build.finishes": "Acabamentos", "build.systems": "Instalações", "build.lot_access": "Acesso ao lote", "build.lot_leisure": "Lazer do lote", "build.lot_special": "Lote especial", "build.fences": "Cercas e muros",
          "interior.living": "Sala", "interior.dining": "Jantar", "interior.kitchen": "Cozinha", "interior.bedroom": "Quarto", "interior.kids": "Infantil", "interior.bathroom": "Banheiro", "interior.laundry": "Lavanderia", "interior.lighting": "Iluminação", "interior.decor": "Decoração", "interior.electronics": "Eletrônicos", "interior.office": "Escritório", "interior.school": "Escola", "interior.health": "Saúde", "interior.shop": "Loja", "interior.restaurant": "Restaurante", "interior.hotel_bank": "Hotel e banco", "interior.worship": "Culto", "interior.culture": "Cultura", "interior.sport": "Esporte", "interior.industry": "Indústria", "interior.security_transit": "Segurança e embarque", "interior.beauty_pets": "Beleza e pets",
          "city.street": "Rua", "city.lamps": "Postes de luz", "city.signals": "Sinalização", "city.barriers": "Barreiras", "city.transit": "Ônibus e metrô", "city.rail": "Trilhos", "city.bridges": "Pontes", "city.park": "Parque", "city.sport": "Esporte na cidade", "city.water": "Água", "city.power": "Energia", "city.telecom": "Telefonia", "city.waste": "Lixo", "city.works": "Obras", "city.waterfront": "Orla", "city.airport": "Aeroporto", "city.farm": "Campo", "city.events": "Eventos", "city.rides": "Parque de diversões",
          "nature.trees": "Árvores", "nature.plants": "Plantas", "nature.ground": "Terreno"}


INSIDE = {"partition_drywall", "partition_folding", "partition_glass", "partition_office", "partition_toilet", "half_wall", "skirting", "slat_panel", "boiserie", "wainscot", "crown_moulding", "acoustic_panel", "wall_paper", "door_paper", "accordion_door", "mezzanine", "spiral_stair"}
OPEN = {"ac_condenser", "ac_window", "gas_cage", "generator", "meter_panel", "camera", "intercom"}


def sheltered(r):
    """Whether a thing stands under a roof as it comes: rain, moss and runs do not reach it there. The game says so for each thing it places; this is only how it is shown by itself."""
    return r["id"] not in OPEN and (r["group"].startswith("interior.") or r["place"] in ("floor", "surface", "wall", "ceiling") or r.get("against") == "inside" or r.get("rest") == "ceiling" or r["group"] == "build.finishes" or r["id"] in INSIDE)


def aloft(r):
    """Whether its foot stands off the ground: no water rises in it."""
    return r["place"] in ("facade", "roof", "wall", "ceiling", "surface") or r["group"] == "build.windows" or r.get("rest") == "top"


def main():
    sys.path.insert(0, ROOT)
    from check_objects import limits  # how many triangles each may have near, medium and far: the finish of the mesh fills what a recipe leaves
    rows, objects = list(csv.DictReader(open(os.path.join(ROOT, "reference", "objects.csv"), encoding="utf-8-sig"), delimiter=";")), []
    for place, _, files in sorted(os.walk(os.path.join(ROOT, "objects", "objects"))):
        for name in sorted(files):
            path = os.path.join(place, name)
            r = json.load(open(path, encoding="utf8"))
            objects.append(dict(id=r["id"], name=r["name"], group=r["group"], place=r["place"], path=os.path.relpath(path, ROOT).replace(os.sep, "/"), picture=f"objects/pictures/{r['id']}.png", most=list(limits(r["group"], r["id"])), **({"sheltered": True} if sheltered(r) else {}), **({"aloft": True} if aloft(r) else {})))
    order, INDEX = list(dict.fromkeys(r["group"] for r in rows)), os.path.join(ROOT, "objects", "index.json")
    objects.sort(key=lambda o: order.index(o["group"]))
    json.dump(dict(groups=[dict(id=g, name=GROUPS[g], total=sum(r["group"] == g for r in rows)) for g in order], objects=objects), open(INDEX + ".new", "w", encoding="utf8"), ensure_ascii=False, indent=1)
    os.replace(INDEX + ".new", INDEX)  # never half a file for whoever reads it meanwhile
    print(len(objects), "objects in the index")


if __name__ == "__main__":
    main()
