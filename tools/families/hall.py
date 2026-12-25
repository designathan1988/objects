"""What the halls share, those of culture, of worship and of sport: leaning boards, curtains that open, candles, crosses, discs and bars. Writes nothing by itself."""
from office import *

CLOTHS = lambda d, pt="Tecido", en="Fabric", id="cloth", when=None: stuff(id, pt, en, d, "fabric leather", when)
ride = riding


def tilt(w, long, thick, x, y0, z0, s, off, lean, m, lv=MID, shape=box, **k):
    """A board that leans back by `lean` degrees with others: (y0, z0) is the foot of the leaning plane, `s` how far up it the board's middle is, `off` how far in front of it. It is `long` up the slope."""
    return shape(w, long, thick, [x, v(y0, f"({s}) * cos({lean})", f"({off}) * sin({lean})", f"-({long}) / 2"), v(z0, f"-({s}) * sin({lean})", f"({off}) * cos({lean})")], m, lv, turn=[neg(lean), 0, 0], **k)


def lying(r, long, at, m, lv=MID, top=None, **k):
    """A cylinder that lies along x; `at` is its middle."""
    return cyl(r, long, [at[0], v(at[1], f"-({long}) / 2"), at[2]], m, lv, top=top, turn=[0, 0, 90], **k)


def facing(r, long, at, m, lv=MID, top=None, **k):
    """A cylinder that points to the front (z); `at` is its middle."""
    return cyl(r, long, [at[0], v(at[1], f"-({long}) / 2"), at[2]], m, lv, top=top, turn=[90, 0, 0], **k)


def pleat(p, deep, n=6):
    """The outline of one soft fold seen from above (x, -z): `p` wide, its back flat, its front swollen by `deep`."""
    return [[f"({p}) * {-0.5 * math.cos(math.pi * k / n):.4f}", f"-({deep}) * {math.sin(math.pi * k / n) ** 0.8:.4f}"] for k in range(n + 1)]


def drape(id, name, x0, wide, y, tall, z, pleats, m="cloth", halves=2, let=None, count="1", gather=0.034, bow=0.42, seconds=2.4, when="1", lv=MID):
    """A curtain of soft pleats that opens: `halves` is 2 when it parts in the middle, 1 when all goes to the left. x0: its left edge, y: its hem, `pleats` in each half.
    `count` curtains, the c-th at the x0 that speaks of c."""
    per = f"(({pleats}) * {halves})"
    own = dict(c=f"floor(i / {per})", j=f"i % {per}", **(let or {}), pp=f"({wide}) / {per}", way=f"j < ({pleats}) ? 1 : -1" if halves == 2 else "1", q=f"j < ({pleats}) ? j : {per} - 1 - j" if halves == 2 else "j", px=v(x0, "pp * (j + 0.5)"))
    n = f"({when}) ? ({count}) * {per} : 0"
    parts = [upright(pleat("pp", f"pp * ({bow} + 0.12 * rand(i + 5))"), tall, ["px", y, z], m, lv, let=own, count=n, moves=id, grain="y"), box("pp", tall, "pp * 0.5", ["px", y, v(z, "pp * 0.12")], m, FAR, let=own, count=n, moves=id, hide="top bottom left right back" if lv == MID else None)]
    m_own = {a: b for a, b in own.items() if a in ("c", "j", "q", "way", "pp")}
    flat_sum = "(({q}) * (({wide}) / {per} - {gather}))".format(q=f"(i % {per}) < ({pleats}) ? (i % {per}) : {per} - 1 - (i % {per})" if halves == 2 else f"i % {per}", wide=wide, per=per, gather=gather)
    side = f"((i % {per}) < ({pleats}) ? -1 : 1)" if halves == 2 else "-1"
    return parts, dict(id=id, name=two(*name), kind="slide", axis=[1, 0, 0], each=n, open=f"{side} * {flat_sum}", seconds=seconds)


def candle(at, r, tall, count=None, let=None, when=None, lit="1", lv=MID):
    """A wax candle with its wick and its flame, which glows when the object is on."""
    kw = dict(count=count, let=let, when=when)
    x, y, z = at
    return [cyl(r, tall, at, "ivory", lv, round=0.002, **kw), cyl(0.0012, 0.012, [x, v(y, tall), z], "charcoal", NEAR, **kw), lathe([[0, 0], [0.0055, 0.008], [0.0035, 0.022], [0, 0.036]], [x, v(y, tall, 0.008), z], "ember", NEAR, **kw)]


def cross_flat(x, y, z, tall, m, thick=0.004, bar_=0.09, side=False, lv=NEAR, **k):
    """A small Latin cross in relief; y is its foot, z (or x with `side`) the face it lies on."""
    b = f"({tall}) * {bar_}"
    a, c = (b, f"({tall}) * 0.62"), (tall, b)
    size = lambda wide, high: (thick, high, wide) if side else (wide, high, thick)
    return [box(*size(b, tall), [x, y, z], m, lv, round=0.001, **k), box(*size(f"({tall}) * 0.6", b), [x, v(y, f"({tall}) * 0.62"), z], m, lv, round=0.001, **k)]


def discs(n, x, y, z, r, t, m, let=None, lv=MID, moves=None, when=None):
    """Weight discs on a bar along x, one at each place of `n`: a body, a raised hub and a steel sleeve. r and t may speak of i."""
    kw = dict(let=let, count=n, moves=moves, when=when)
    return [lying(r, t, [x, y, z], m, lv, round=0.003, **kw), lying(f"({r}) * 0.42", f"({t}) + 0.006", [x, y, z], m, NEAR, **kw), lying(f"min(0.032, ({r}) * 0.3)", f"({t}) + 0.01", [x, y, z], "steel", NEAR, **kw), box(t, f"({r}) * 1.8", f"({r}) * 1.8", [x, v(y, f"-({r}) * 0.9"), z], m, FAR, **kw)]
