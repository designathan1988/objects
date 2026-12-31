"""A bust on its socle. Usage: python3 tools/families/busts.py"""
from lib import *
from period import H, M
from sculpted import measured, source_of
from walls_fine import STONE

bust = recipe("bust", "Bust", M + "life size heads of 24 cm from chin to crown on a turned socle, 55 to 75 cm in all; half size on shelves, twice in parks. Measured on: " + source_of("roman_head"), ["h * 0.53", "h", "h * 0.59"],
    [H(0.62, 0.2, 2.4), choice("foot", "Base", "Foot", "turned", ("turned", "Torneada", "Turned"), ("block", "Bloco", "Block")), STONE("marble_white"), STONE("marble_white", "Base", "Foot", "second")],
    [measured("roman_head", "h"), lathe([["h * 0.05", "h * 0.205"], ["h * 0.110", "h * 0.205"], ["h * 0.110", "h * 0.155"], ["h * 0.128", "h * 0.150"], ["h * 0.134", "h * 0.135"], ["h * 0.128", "h * 0.120"], ["h * 0.110", "h * 0.113"], ["h * 0.114", "h * 0.098"], ["h * 0.150", "h * 0.072"], ["h * 0.184", "h * 0.062"], ["h * 0.196", "h * 0.040"], ["h * 0.190", "h * 0.012"], ["h * 0.180", 0], [0, 0]][::-1], ["-h * 0.025", 0, "-h * 0.01"], "second", ALL, when="foot == 0"), box("h * 0.24", "h * 0.20", "h * 0.24", ["-h * 0.025", 0, "-h * 0.01"], "second", ALL, when="foot == 1", round=0.004)],
    {}, mount=0, fixed="xz", over=0.02, loose=True)

if __name__ == "__main__":
    save(bust)
