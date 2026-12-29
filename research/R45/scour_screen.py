"""Conditional HEC-18 clear-water contraction sensitivity, not a site design."""
import csv
import itertools
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def positive(*values):
    if any(not math.isfinite(v) or v <= 0 for v in values):
        raise ValueError("Inputs must be finite and positive")


def critical_velocity(depth_m, d50_m):
    """HEC-18 eq. 4.2, SI. Noncohesive material only."""
    positive(depth_m, d50_m)
    return 6.19 * depth_m**(1/6) * d50_m**(1/3)


def clear_water_depth(q_m3s, width_m, d50_m):
    """HEC-18 eq. 6.4, SI, for the applicable clear-water condition."""
    positive(q_m3s, width_m, d50_m)
    if d50_m < 0.0002:
        raise ValueError("Below HEC-18 suggested D50 lower limit; review material")
    dm = 1.25 * d50_m
    return (0.025 * q_m3s**2 / (dm**(2/3) * width_m**2))**(3/7)


def evaluate(q, width, depth, d50, approach_width=20., approach_depth=2.):
    positive(q, width, depth, d50, approach_width, approach_depth)
    if d50 < .0002:
        raise ValueError("D50 below screening limit")
    # All flow is assumed in the rectangular approach and contracted opening.
    v1 = q / (approach_width * approach_depth)
    vc = critical_velocity(approach_depth, d50)
    v2 = q / (width * depth)
    if math.isclose(v1, vc, rel_tol=1e-9):
        regime = "boundary"
    elif v1 < vc:
        regime = "clear-water candidate"
    else:
        regime = "live-bed candidate"
    y2 = clear_water_depth(q, width, d50) if regime == "clear-water candidate" else None
    return dict(q_m3s=q, opening_width_m=width, existing_depth_m=depth,
                assumed_d50_mm=d50*1000, approach_width_m=approach_width,
                approach_depth_m=approach_depth, approach_velocity_mps=v1,
                critical_velocity_mps=vc, opening_velocity_mps=v2,
                regime=regime, equilibrium_depth_m=y2,
                positive_contraction_scour_m=max(0., y2-depth) if y2 is not None else None)


def cases():
    return [evaluate(q,w,y,d/1000) for q,w,y,d in
            itertools.product((25.,50.,100.),(10.,12.5,15.),(1.,2.,3.),(.5,5.,50.))]


def main():
    rows = cases()
    with (HERE/"hypothetical_sensitivity.csv").open("w",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"{len(rows)} hypothetical cases")
    for regime in ("clear-water candidate","live-bed candidate","boundary"):
        print(regime, sum(r["regime"]==regime for r in rows))


if __name__ == "__main__":
    main()
