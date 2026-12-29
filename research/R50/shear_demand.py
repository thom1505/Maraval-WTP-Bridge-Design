"""One-way transverse shear demand at trial cuts of the R48 beam model."""
import math
from service_check import HERE, r49, write_csv

r48 = r49.r48
HALF = r49.HALF
WEB_HALF = .15 / 2  # R49 trial web width, m
FLANGE_HALF = .75 / 2  # trial flange width, m
D = .142  # R49 effective depth, m


def unit_shear(t, x, load_left=None):
    """Left free-body shear for a downward unit load. Cuts at supports are excluded."""
    if not -HALF <= t <= HALF or any(abs(t-s) < 1e-10 for s in r48.SUPPORTS):
        raise ValueError("Cut must be within deck and away from idealized supports")
    if load_left is None:
        load_left = x < t
    return sum(r for s, r in zip(r48.SUPPORTS, r48.reactions(x)) if s < t) - int(load_left)


def uniform_shear(t):
    knots = sorted({-HALF, HALF, t, *r48.SUPPORTS})
    total = 0.
    for a, b in zip(knots, knots[1:]):
        mid, half = (a+b)/2, (b-a)/2
        total += half * (unit_shear(t, mid-half/math.sqrt(3)) +
                         unit_shear(t, mid+half/math.sqrt(3)))
    return total


def wheel_shear(t, center, flags=None):
    h = r48.WHEEL_SPACING / 2
    xs = (center-h, center+h)
    if flags is None:
        flags = tuple(x < t for x in xs)
    return sum(unit_shear(t, x, flag) for x, flag in zip(xs, flags))


def wheel_extrema(t):
    h = r48.WHEEL_SPACING / 2
    limit = HALF - r48.EDGE_SETBACK - h
    knots = sorted({-limit, limit, *(v for s in (*r48.SUPPORTS, t)
                                  for v in (s-h, s+h) if -limit < v < limit)})
    candidates = [(wheel_shear(t, -limit), -limit), (wheel_shear(t, limit), limit)]
    # Shear jumps at a wheel crossing the cut. Use each interval's one-sided limits.
    for a, b in zip(knots, knots[1:]):
        mid = (a+b)/2
        flags = (mid-h < t, mid+h < t)
        vals = [wheel_shear(t, a+(b-a)*i/3, flags) for i in range(4)]
        coeff = r48.interpolate_polynomial(vals)
        for u in (0., 1., *r48.roots_unit(r48.derivative(coeff))):
            c = a+(b-a)*u
            candidates.append((wheel_shear(t, c, flags), c))
    return min(candidates), max(candidates)


def probes():
    for i, support in enumerate(r48.SUPPORTS):
        for direction in (-1, 1):
            for label, distance in (("flange face", FLANGE_HALF),
                                    ("face plus d", FLANGE_HALF+D)):
                t = support + direction * distance
                if -HALF < t < HALF:
                    yield f"girder {i+1}, {'left' if direction < 0 else 'right'}, {label}", t


def calculate():
    rows = []
    for name, t in probes():
        low, high = wheel_extrema(t)
        integral = uniform_shear(t)
        dead = (1.25*r49.SLAB + 1.5*r49.SURFACING)*integral
        for width in r49.STRIP_WIDTHS:
            factor = 1.75*(1+r49.IM)*r49.MP*r49.WHEEL/width
            rows.append(dict(probe=name, transverse_cut_m=t, strip_width_m=width,
                factored_dead_kN_per_m=dead,
                lower_kN_per_m=dead+factor*min(0., low[0]),
                upper_kN_per_m=dead+factor*max(0., high[0]),
                wheel_center_lower_m=low[1], wheel_center_upper_m=high[1]))
    return rows


def main():
    rows = calculate()
    write_csv(HERE / "shear_demand.csv", rows)
    for width in r49.STRIP_WIDTHS:
        group = [r for r in rows if r["strip_width_m"] == width]
        print(width, min(r["lower_kN_per_m"] for r in group),
              max(r["upper_kN_per_m"] for r in group))


if __name__ == "__main__":
    main()
