"""Irregular stones that fit one another: rows of half-shifted stones whose shared corners are pushed about, so that every joint has the same width.
`crazy(wide, deep, nx, nz, cx, cz, joint, high, at_y, m, lv, on)` gives the part; it draws `(nx + 1) * nz` copies."""
from lib import *


def crazy(wide, deep, nx, nz, cx, cz, joint, high, y, m, lv=MID, on="1", when=None, seed=0, **k):
    X = lambda b, q: f"({cx}) * ({q} / 2 + ({q} > 0 && {q} < 2 * ({nx}) ? 0.36 * (rand(({b}) * 131 + {q} + {seed}) - 0.5) : 0))"
    Z = lambda b, q: f"({cz}) * ({b} + ({b} > 0 && {b} < {nz} ? 0.42 * (rand(({b}) * 131 + {q} + {seed + 5000}) - 0.5) : 0))"
    names = dict(c_=f"i % (({nx}) + 1)", r_=f"floor(i / (({nx}) + 1))", o_="r_ % 2", qa="max(0, 2 * c_ - o_)", qc=f"min(2 * ({nx}), 2 * c_ + 2 - o_)", qm="2 * c_ + 1 - o_", mid="qc - qa > 1.5 ? 1 : 0")
    for n, b in (("0", "r_"), ("1", "r_ + 1")):
        for p in "ac":
            names[f"x{p}{n}"], names[f"z{p}{n}"] = X(f"({b})", f"q{p}"), Z(f"({b})", f"q{p}")
        names[f"xm{n}"], names[f"zm{n}"] = f"mid ? {X(f'({b})', 'qm')} : (xa{n} + xc{n}) / 2", f"mid ? {Z(f'({b})', 'qm')} : (za{n} + zc{n}) / 2"
    names["gx"], names["gz"] = "(xa0 + xm0 + xc0 + xa1 + xm1 + xc1) / 6", "(za0 + zm0 + zc0 + za1 + zm1 + zc1) / 6"
    point = lambda p: [f"(x{p} - gx) * fx", f"-(z{p} - gz) * fz"]
    names["fx"], names["fz"] = f"1 - {joint} / max({joint} * 2, xc0 / 2 + xc1 / 2 - xa0 / 2 - xa1 / 2)", f"1 - {joint} / max({joint} * 2, zm1 - zm0)"
    return upright([point(p) for p in ("a1", "m1", "c1", "c0", "m0", "a0")], high, [f"-({wide}) / 2 + gx", y, f"-({deep}) / 2 + gz"], m, lv, let=names, count=f"({on}) ? (({nx}) + 1) * ({nz}) : 0", when=f"(c_ < {nx} || o_ == 1)" + (f" && ({when})" if when else ""), **k)
