"""The head of an opening in any form: its outline as points, and the pieces drawn from it. For openings, arcades, vaults, niches, tracery.

    from arches import *
    A = Head("a", "w - 2 * jamb", GOTHIC)             # "a" goes before its names; GOTHIC, MOORISH, CLASSIC, EVERY: lists of forms, or your own tuple
    params: A.choice("pointed"), A.height()           # the form (`form`) and how tall it is for its form (`tall`: 0 low, 0.5 the usual, 1 tall)
    let:    {**..., **A.let, "spring": "h - ar"}      # after all that `w` uses. One form alone (a tuple of one) needs no parameter `form`

It gives these names (p is the prefix): `pa` half the width; `pr` the rise, from the springing to the crown; `px0`..`px12` and `py0`..`py12`, the right
half from its foot (12: the crown, x = 0), y counted from the springing; `pu0`.. and `pv0`..: the way out at each point (mitred), so that the outline
`d` farther out is (px + d * pu, py + d * pv): concentric, as in archivolts (round lobes and ogees it goes out from the middle, or it would fold where they turn). Where a form closes in at its foot (horseshoe, multifoil) `px0` is less
than `pa`: the clear width between the jambs is 2 * px0. The fixed number of points serves every form, for a prism cannot change it.

`rise` gives the rise in metres instead of `tall`; `limits` other bounds of a form (see TALL): a moon gate is a horseshoe up to 1.98;
`legs=False` when no upright follows at its foot (rings round a circle), so that the first point is not mitred with one.
Its forms: round segmental pointed horseshoe pointed_horseshoe ogee trefoil cinquefoil multifoil tudor elliptical parabolic flat triangular.

What it draws. `y` is where the springing lies, `z` the middle of what is drawn, d a distance out of the outline (below 0: into the opening, by little: less than a hundredth of its width under a sharp crown), `down` how far
its legs go down from the springing (0: the head alone), `every` 1, 2, 3, 4 or 6: one point in so many, for the far views (12 is a multiple of all):
    A.line(d, down, every)                            the outline, right foot over the crown to the left one: anticlockwise
    A.band(d0, d1, deep, y, z, m, levels, ...)        a flat ring between two distances: casings, arches, archivolts, reveals (deep = the wall)
    A.sweep(section, y, m, levels, d=...)             a moulding drawn along the outline `d` out: section = [(out, z), ...] anticlockwise, z to the front; keep
                                                      the section near nought and say where it runs with d (the checker's bounds count its reach on every side)
    A.fill(d, deep, y, z, m, levels, ...)             all that lies inside: glass, tympana, blind panels, a leaf's upper part
    A.half(d, deep, gap, y, z, m, levels, ...)        its left and right half (count = 2, copy 0 at the left): the two leaves of a door
    A.wall(across, top, deep, y, m, levels, ...)      the piece of wall over it, up to `top` above the springing, in a rectangular `cut` `across` wide;
                                                      inside="inner": another material for the last 2 cm at the back, where the room is
    A.between(B, d, e, deep, y, z, m, ...)            what lies between this head at d and the head B at e, which is inside it: cusped plates
    A.top(x), A.reach(y)                              formulas: how high it is at x; half its width at the height y (near enough for lobes)
    A.along(d, piece)                                 something small at each point: dog-tooth, beads, studs
    A.stones(d0, d1, deep, y, z, m, levels, each=2)   voussoirs, one for every `each` points, eased and with their joints
And without a head: circle(r, k, x, y), foils(n, r, ...) (a closed ring of n foils: quatrefoils, sexfoils; as an outline or as a hole), jambs(...).
Holes of a prism run anticlockwise too. Extra fields (`when`, `round`, `moves`, `count`, `let`, `turn`, `joined`...) go through."""
import math
from lib import *

NAMES = dict(round=("Pleno", "Round"), segmental=("Abatido", "Segmental"), pointed=("Ogival", "Pointed"), horseshoe=("Ferradura", "Horseshoe"), pointed_horseshoe=("Ferradura apontada", "Pointed horseshoe"),
             ogee=("Conopial", "Ogee"), trefoil=("Trilobado", "Trefoil"), cinquefoil=("Cinco lóbulos", "Cinquefoil"), multifoil=("Polilobado", "Multifoil"), tudor=("Tudor", "Tudor"),
             elliptical=("Elíptico", "Elliptical"), parabolic=("Parabólico", "Parabolic"), flat=("Reto", "Flat"), triangular=("Triangular", "Triangular"))
EVERY = tuple(NAMES)
GOTHIC, MOORISH, CLASSIC = ("pointed", "ogee", "trefoil", "tudor"), ("horseshoe", "pointed_horseshoe", "multifoil", "pointed"), ("round", "segmental", "elliptical", "flat")
# the rise of each form, in halves of its width: lowest, usual, tallest
TALL = dict(round=(1, 1, 1), segmental=(0.2, 0.42, 0.8), pointed=(1.2, 1.7321, 2.8), horseshoe=(1.2, 1.45, 1.65), pointed_horseshoe=(1.5, 1.8, 2.3), ogee=(1.1, 1.6, 2.4), trefoil=(0.85, 1.0, 1.4), cinquefoil=(0.85, 1.0, 1.4),
            multifoil=(0.85, 1.0, 1.4), tudor=(0.45, 0.7, 1.0), elliptical=(0.3, 0.55, 0.85), parabolic=(0.8, 1.6, 3.0), flat=(0.25, 0.25, 0.25), triangular=(0.45, 0.9, 1.8))
FOILED = ("trefoil", "cinquefoil", "multifoil")
num = lambda v: f"{v:.5f}".rstrip("0").rstrip(".") if abs(v) > 5e-6 else "0"


def lobes(n, turn_, size, per, start=0.0, end=360.0):
    """Points of `n` lobes whose centres stand `turn_` degrees apart on a circle, all within radius 1; `size`: how much larger a lobe is than half
    the way to its neighbour (1.05 shallow cusps, 1.5 deep ones). `per`: how many stretches to a lobe. Runs from `start` to `end`, anticlockwise."""
    b = math.radians(turn_ / 2)
    c = 1 / (1 + size * math.sin(b))
    f = 1 - c
    cusp = c * math.cos(b) + math.sqrt(f * f - (c * math.sin(b)) ** 2)  # how far the cusps are from the middle
    half = math.degrees(math.atan2(cusp * math.sin(b), cusp * math.cos(b) - c))  # what a lobe turns, each way
    out = []
    for k in range(n):
        middle = k * turn_
        for j in range(per + 1):
            a = -half + 2 * half * j / per
            if start - 1e-6 <= middle + a * turn_ / (2 * half) <= end + 1e-6 and not (j == per and (k < n - 1 or end >= 360)):
                t = math.radians(middle + a)
                out.append((c * math.cos(math.radians(middle)) + f * math.cos(t), c * math.sin(math.radians(middle)) + f * math.sin(t)))
    return out


def shape(form, n):
    """The forms that are one drawing, made wider and taller: (x, y) from (1, 0) to (0, 1), both in shares."""
    u = [k / n for k in range(n + 1)]
    if form in ("trefoil", "cinquefoil", "multifoil"):
        turn_, size = dict(trefoil=(90, 1.22), cinquefoil=(45, 1.2), multifoil=(30, 1.4))[form]
        per = n * turn_ / 90
        assert per == int(per) and per % 2 == 0, f"{form}: {n} points do not fall on its cusps"
        return lobes(int(90 / turn_) + 1, turn_, size, int(per), 0, 90)
    if form == "elliptical":
        return [(math.cos(math.pi / 2 * t), math.sin(math.pi / 2 * t)) for t in u]
    if form == "parabolic":
        return [(1 - t, 1 - (1 - t) ** 2) for t in u]
    if form == "triangular":
        return [(1 - t, t) for t in u]
    if form == "flat":
        return [(1, 0)] + [(1 - (k - 1) / (n - 1), 1) for k in range(1, n + 1)]
    if form == "ogee":
        bez = lambda p, t: tuple(sum(c * q[a] for c, q in zip(((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3), p)) for a in (0, 1))
        low, high = ((1, 0), (1, 0.34), (0.80, 0.56), (0.5, 0.70)), ((0.5, 0.70), (0.26, 0.812), (0.09, 0.87), (0, 1))
        return [bez(low, 2 * t) if t <= 0.5 else bez(high, 2 * t - 1) for t in u]
    if form == "tudor":  # a small arc at the haunch, then a long flat one that meets its fellow at a point
        r1, a1, r2 = 0.35, 50.0, 2.2
        cx, cy = 1 - r1 - (r2 - r1) * math.cos(math.radians(a1)), -(r2 - r1) * math.sin(math.radians(a1))
        end, m = math.degrees(math.acos(-cx / r2)), max(1, round(n * 5 / 12))
        p = [(1 - r1 + r1 * math.cos(math.radians(a1 * k / m)), r1 * math.sin(math.radians(a1 * k / m))) for k in range(m)] + [(cx + r2 * math.cos(math.radians(a1 + (end - a1) * k / (n - m))), cy + r2 * math.sin(math.radians(a1 + (end - a1) * k / (n - m)))) for k in range(n - m + 1)]
        return [(x, y / p[-1][1]) for x, y in p]


class Head:
    def __init__(self, p, w, forms=EVERY, form="form", tall="tall", rise=None, n=12, limits=None, legs=True):
        self.p, self.n, self.forms, self.form, self.tall = p, n, tuple(forms), form, tall
        one = len(self.forms) == 1
        pick = lambda say: say(self.forms[0]) if one else " : ".join([f"{form} == {k} ? {say(f)}" for k, f in enumerate(self.forms[:-1])] + [say(self.forms[-1])])
        same = lambda say: say(self.forms[0]) if len({say(f) for f in self.forms}) == 1 else pick(say)
        a, r = p + "a", p + "r"
        def rises(f):
            low, usual, high = {**TALL, **(limits or {})}[f]
            if low == high:
                return f"{a} * {num(low)}"
            if rise is not None:
                return f"clamp({rise}, {a} * {num(low)}, {a} * {num(high)})"
            return f"{a} * ({tall} < 0.5 ? {num(low)} + {num(2 * (usual - low))} * {tall} : {num(2 * usual - high)} + {num(2 * (high - usual))} * {tall})"
        let = {a: f"({w}) / 2", r: same(rises)}
        # what the arcs of each form need: the radius `q`, where the right arc is centred (`c` across, `o` up), its first and last angle
        q, c, o, s, e = (p + v for v in ("q", "c", "o", "s", "e"))
        arcs = [f for f in self.forms if f in ("round", "segmental", "pointed", "horseshoe", "pointed_horseshoe")]
        sn = 0.374607  # the sine of 22 degrees: how far a pointed horseshoe goes on below its middle
        if arcs:
            only_ = lambda t, other: same(lambda f: t.get(f, other))
            let[q] = only_(dict(round=a, segmental=f"({a} * {a} + {r} * {r}) / (2 * {r})", pointed=f"({a} * {a} + {r} * {r}) / (2 * {a})", horseshoe=a, pointed_horseshoe=f"(({r} * {sn} + {a}) - sqrt(({r} * {sn} + {a}) * ({r} * {sn} + {a}) - {sn * sn:.6f} * ({r} * {r} + {a} * {a}))) / {sn * sn:.6f}"), a)
            let[c] = only_(dict(pointed=f"{a} - {q}", pointed_horseshoe=f"{a} - {q}"), "0")
            let[o] = only_(dict(segmental=f"{r} - {q}", horseshoe=f"{r} - {a}", pointed_horseshoe=f"{q} * {sn}"), "0")
            let[s] = only_(dict(segmental=f"atan2({q} - {r}, {a})", horseshoe=f"-atan2({o}, sqrt({a} * {a} - {o} * {o}))", pointed_horseshoe="-22"), "0")
            let[e] = only_(dict(pointed=f"atan2({r}, -{c})", pointed_horseshoe=f"atan2({r} - {o}, -{c})"), "90")
        drawn = {f: shape(f, n) for f in self.forms if f not in arcs}
        for k in range(n + 1):
            t = num(k / n)
            angle_ = f"({s} + ({e} - {s}) * {t})" if 0 < k < n else s if k == 0 else e
            let[f"{p}x{k}"] = "0" if k == n else same(lambda f: f"{c} + {q} * cos({angle_})" if f in arcs else f"{a} * {num(drawn[f][k][0])}")
            let[f"{p}y{k}"] = "0" if k == 0 else r if k == n else same(lambda f: f"{o} + {q} * sin({angle_})" if f in arcs else f"{r} * {num(drawn[f][k][1])}")
        for k in range(n):  # which way each stretch looks
            x0, y0, x1, y1 = f"{p}x{k}", f"{p}y{k}", f"{p}x{k + 1}", f"{p}y{k + 1}"
            long_ = f"sqrt(({x1} - {x0}) * ({x1} - {x0}) + ({y1} - {y0}) * ({y1} - {y0}))"
            let[f"{p}f{k}"], let[f"{p}g{k}"] = f"({y1} - {y0}) / {long_}", f"({x0} - {x1}) / {long_}"
        for k in range(n + 1):
            if k == n:
                let[f"{p}u{k}"], let[f"{p}v{k}"] = "0", f"1 / max({p}g{n - 1}, 0.48)"
            else:
                (f0, g0), f1, g1 = (("1", "0") if legs else (f"{p}f0", f"{p}g0")) if k == 0 else (f"{p}f{k - 1}", f"{p}g{k - 1}"), f"{p}f{k}", f"{p}g{k}"
                dot = f"max(1 + {f0} * {f1} + {g0} * {g1}, 0.3)"
                let[f"{p}u{k}"], let[f"{p}v{k}"] = f"({f0} + {f1}) / {dot}", f"({g0} + {g1}) / {dot}"
                foiled = [j for j, f in enumerate(self.forms) if f in FOILED + ("ogee",)]
                if foiled:  # out from the middle instead: a ring round lobes would fold over at every cusp, and round an ogee where it turns hollow
                    far, test = f"sqrt({p}x{k} * {p}x{k} + {p}y{k} * {p}y{k})", None if one else " || ".join(f"{form} == {j}" for j in foiled)
                    for name, axis in (("u", "x"), ("v", "y")):
                        let[f"{p}{name}{k}"] = f"{p}{axis}{k} / {far}" if one else f"{test} ? {p}{axis}{k} / {far} : {let[f'{p}{name}{k}']}"
        self.let = let

    # -------------------------------------------------------------- its parameters
    def choice(self, default, pt="Forma do arco", en="Form of the arch", when=None):
        return choice(self.form, pt, en, default, *[(f, *NAMES[f]) for f in self.forms], when=when)

    def height(self, default=0.5, pt="Arco baixo ou alto", en="Low or tall arch", when=None):
        free = [k for k, f in enumerate(self.forms) if TALL[f][0] != TALL[f][2]]
        c = None if len(free) == len(self.forms) else " || ".join(f"{self.form} == {k}" for k in free)
        return ratio(self.tall, pt, en, default, when=f"({when}) && ({c})" if when and c else when or c)

    def is_(self, form):
        return f"{self.form} == {self.forms.index(form)}" if form in self.forms and len(self.forms) > 1 else str(int(form in self.forms))

    # -------------------------------------------------------------- outlines
    def at(self, k, d="0", side=1):
        p, m = self.p, "" if side > 0 else "-"
        if str(d) in ("0", "0.0"):
            return ["0" if k == self.n else f"{m}{p}x{k}", f"{p}y{k}"]
        return ["0" if k == self.n else f"{m}({p}x{k} + ({d}) * {p}u{k})", f"{p}y{k} + ({d}) * {p}v{k}"]

    def right(self, d="0", every=1):
        return [self.at(k, d) for k in range(0, self.n + 1, every)]

    def line(self, d="0", down="0", every=1):
        q = self.right(d, every) + [self.at(k, d, -1) for k in range(self.n - every, -1, -every)]
        if str(down) not in ("0", "0.0"):
            foot = self.at(0, d)[0]
            q = [[foot, f"-({down})"]] + q + [[f"-({foot})", f"-({down})"]]
        return q

    def top(self, x, every=1):
        """The height of the outline above the springing at `x` from the middle: a long formula, for a `let` of a part. Whatever stands under an arch ends there."""
        p, k = self.p, list(range(0, self.n + 1, every))
        return " + ".join(f"({p}y{b} - {p}y{a}) * ({p}x{b} > {p}x{a} ? 1 : clamp(({p}x{a} - abs({x})) / max({p}x{a} - {p}x{b}, 0.000001), 0, 1))" for a, b in zip(k, k[1:]))

    def reach(self, y, every=1):
        """Half its width at the height `y` above the springing (`px0` below it, 0 above the crown): tiers of a vault, bars across, what is lined up in it."""
        p, k = self.p, list(range(0, self.n + 1, every))
        return f"{p}x0 + " + " + ".join(f"({p}x{b} - {p}x{a}) * clamp((({y}) - {p}y{a}) / max({p}y{b} - {p}y{a}, 0.000001), 0, 1)" for a, b in zip(k, k[1:]))

    def along(self, d, piece, each=1, orders="1", first=0, crown=True):
        """Something at every point, both sides: `piece(x, y, a, let, count)` gives a part, `a` being the way out in degrees from +x. With `orders` (a formula)
        it is repeated in `o` = 0, 1, ... and d may use `o`. Copy 0 is at the left, as leaves are; `crown=False` leaves the top one out. For beads, dog-tooth, studs, crockets, lamps."""
        out = []
        for k in range(first, self.n + (1 if crown else 0), each):
            crown = k == self.n
            let = dict(s="1" if crown else "i % 2 == 0 ? -1 : 1", o="i" if crown else "floor(i / 2)")
            a = "90" if crown else f"(s > 0 ? 1 : -1) * atan2({self.p}v{k}, {self.p}u{k}) + (s > 0 ? 0 : 180)"
            out.append(piece("0" if crown else f"s * ({self.p}x{k} + ({d}) * {self.p}u{k})", f"{self.p}y{k} + ({d}) * {self.p}v{k}", a, let, f"{orders}" if crown else f"2 * ({orders})"))
        return out

    # -------------------------------------------------------------- pieces
    def band(self, d0, d1, deep, y, z, m, levels=MID, down="0", every=1, x="0", **k):
        return prism(deep, self.line(d1, down, every) + self.line(d0, down, every)[::-1], [x, y, z], m, levels, **k)

    def sweep(self, section, y, m, levels=NEAR, d="0", down="0.002", every=1, x="0", z="0", **k):
        path = [[*q, 0] for q in self.line(d, down, every)]
        return part("tube", m, levels, [x, y, z], points=[list(q) for q in section], path=path, **k)

    def fill(self, d, deep, y, z, m, levels=MID, down="0", every=1, x="0", **k):
        return prism(deep, self.line(d, down, every), [x, y, z], m, levels, **k)

    def half(self, d, deep, gap, y, z, m, levels=MID, down="0", every=1, side=None, x="0", **k):
        """The right half, or both with `count` 2: a copy turned round is the left one, so what is drawn must be the same on both faces."""
        d_ = self.right(d, every)
        cut_ = [[f"({gap})", f"-({down})"]] + ([[d_[0][0], f"-({down})"]] if str(down) not in ("0", "0.0") else [])
        crown = [[f"({gap})", d_[-1][1]]]
        body = d_[:-1] + crown
        one = {} if side == 1 else dict(count=2, turn=[0, "i == 0 ? 180 : 0", 0])
        return prism(deep, cut_ + body, [x, y, z], m, levels, **{**one, **k})

    def wall(self, across, top, deep, y, m, levels=ALL, every=1, z="0", x="0", d="0", **k):
        """Two halves, so that nothing is thinner than nought where the crown touches the top of the cut."""
        q = self.right(d, every)
        when = "1" if "flat" not in self.forms else f"!({self.is_('flat')})"
        if "when" in k:
            when = f"({when}) && ({k.pop('when')})" if when != "1" else k.pop("when")
        side = f"max(({across}) / 2, {q[0][0]}) + 0.002"  # a hair into the wall, or a horseshoe would touch the edge
        if "inside" in k:  # the last 2 cm in the finish of the room's side
            inner = k.pop("inside")
            return [self.wall(across, top, f"{deep} - 0.02", y, m, levels, every, f"{z} + 0.01", x, d, **k, **({} if when == "1" else dict(when=when))), self.wall(across, top, 0.02, y, inner, levels, every, f"{z} + 0.01 - ({deep}) / 2", x, d, **k, **({} if when == "1" else dict(when=when)))]
        return prism(deep, [[side, 0], [side, f"max({top}, {q[-1][1]})"], [0, f"max({top}, {q[-1][1]})"]] + q[::-1], [x, y, z], m, levels, count=2, turn=[0, "i * 180", 0], joined=True, **({} if when == "1" else dict(when=when)), **k)

    def between(self, other, d, e, deep, y, z, m, levels=NEAR, every=1, x="0", **k):
        return prism(deep, self.line(d, "0", every) + other.line(e, "0", every)[::-1], [x, y, z], m, levels, **k)

    def stones(self, d0, d1, deep, y, z, m, levels=NEAR, each=2, joint=0.004, x="0", **k):
        """Two parts for every stone of the right half (count 2: the copy turned round is on the left), and none at the crown where `each` leaves none."""
        out = []
        for a in range(0, self.n, each):
            b = min(a + each, self.n)
            inner, outer = [self.at(j, d0) for j in range(a, b + 1)], [self.at(j, d1) for j in range(a, b + 1)]
            lean = lambda q, r, s: [f"{q[0]} + {s} * {joint} * ({r[0]} - ({q[0]})) / sqrt(pow(abs({r[0]} - ({q[0]})), 2) + pow(abs({r[1]} - ({q[1]})), 2) + 0.000001)", f"{q[1]} + {s} * {joint} * ({r[1]} - ({q[1]})) / sqrt(pow(abs({r[0]} - ({q[0]})), 2) + pow(abs({r[1]} - ({q[1]})), 2) + 0.000001)"]
            inner[0], outer[0] = lean(inner[0], inner[1], 0.5), lean(outer[0], outer[1], 0.5)
            inner[-1], outer[-1] = lean(inner[-1], inner[-2], 0.5), lean(outer[-1], outer[-2], 0.5)
            out.append(prism(deep, outer + inner[::-1], [x, y, z], m, levels, count=2, turn=[0, "i * 180", 0], **k))
        return out


def circle(r, k=24, x="0", y="0", start=0.0):
    """A ring of `k` points, anticlockwise: the outline of a disc, or the hole of one."""
    return [[f"{x} + ({r}) * {num(math.cos(math.radians(start + 360 * j / k)))}", f"{y} + ({r}) * {num(math.sin(math.radians(start + 360 * j / k)))}"] for j in range(k)]


def foils(n, r, per=5, size=1.25, turn=90.0, x="0", y="0"):
    """A closed ring of `n` foils (3 trefoil, 4 quatrefoil, 6 sexfoil) within the radius `r`, one of them `turn` degrees from +x. n is a plain number."""
    p = lobes(n, 360 / n, size, per, -180)
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    return [[f"{x} + ({r}) * {num(a * c - b * s)}", f"{y} + ({r}) * {num(a * s + b * c)}"] for a, b in p]


def jambs(half_, thick, h, deep, y, z, m, levels=ALL, **k):
    """The two uprights under a head: their inner faces `half_` from the middle."""
    return box(thick, h, deep, [f"(i == 0 ? -1 : 1) * (({half_}) + ({thick}) / 2)", y, z], m, levels, **{**dict(count=2, hide="top bottom", grain="y"), **k})


if __name__ == "__main__":  # every form at its lowest, usual and tallest, inside and out: nothing folds, all runs the right way
    import recipe as R
    for n in (12, 24):
        for f in EVERY:
            for tall in (0, 0.5, 1):
                for wide in (0.3, 1.5, 6.0):
                    names = dict(tall=tall)
                    for a, b in Head("a", str(wide), (f,), n=n).let.items():
                        names[a] = R.value(b, names)
                    A = Head("a", str(wide), (f,), n=n)
                    for d in (-0.12 / n * wide, 0, 0.12 * wide):
                        q = [[R.value(str(v), names) for v in p] for p in A.line(str(d))]
                        assert R.area(q) > 0, (f, tall, d, "runs the wrong way")
                        cross = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
                        for i in range(len(q) - 1):
                            for j in range(i + 2, len(q) - 1):
                                a, b, c, e = q[i], q[i + 1], q[j], q[j + 1]
                                assert not (cross(a, b, c) * cross(a, b, e) < -1e-12 and cross(c, e, a) * cross(c, e, b) < -1e-12), (f, tall, wide, d, i, j, "crosses itself")
                    for share in (0.15, 0.5, 0.85):
                        x = names["ax0"] * share
                        y = R.value(A.top(str(x)), names)
                        q = [(names[f"ax{k}"], names[f"ay{k}"]) for k in range(n + 1)]
                        true = [b + (d - b) * (a - x) / (a - c) for (a, b), (c, d) in zip(q, q[1:]) if a >= x > c]
                        assert f in FOILED or any(abs(y - v) < 1e-4 for v in true), (f, tall, share, y, true)
                        if f not in FOILED and f != "flat":
                            assert abs(R.value(A.reach(str(y)), names) - x) < 1e-3 * wide, (f, tall, share, "reach")
                    assert abs(names["ay%d" % n] - names["ar"]) < 1e-6 and abs(names["ax%d" % n]) < 1e-6, f
                    assert max(names[f"ax{k}"] for k in range(n + 1)) <= names["aa"] + 1e-6 and max(names[f"ay{k}"] for k in range(n + 1)) <= names["ar"] + 1e-6, (f, tall, "leaves its width")
    print(len(EVERY), "forms: no fault")
