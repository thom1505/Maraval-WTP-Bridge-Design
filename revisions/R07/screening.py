"""Illustrative, lossless rectangular contraction screen. Not a bridge model."""
import csv
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
G = 9.81
N = 0.035
S = 0.005
OPENINGS = (15, 20, 25, 30)
APPROACH_WIDTHS = (30, 40, 50)


def flow(width, depth):
    if width <= 0 or depth < 0:
        raise ValueError("Invalid rectangular section")
    area = width * depth
    return area * (area / (width + 2 * depth)) ** (2 / 3) * math.sqrt(S) / N


def normal_depth(width, q):
    if width <= 0 or q <= 0:
        raise ValueError("Width and flow must be positive")
    lo, hi = 0.0, 1.0
    while flow(width, hi) < q:
        hi *= 2
    for _ in range(100):
        mid = (lo + hi) / 2
        if flow(width, mid) < q:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def evaluate(q, opening, approach):
    if opening <= 0 or opening > approach:
        raise ValueError("Opening must be positive and no wider than approach")
    y = normal_depth(approach, q)
    v = q / (approach * y)
    yc = ((q / opening) ** 2 / G) ** (1 / 3)
    energy = y + v * v / (2 * G)
    minimum = 1.5 * yc
    return dict(approach_depth_m=y, approach_velocity_m_s=v,
                approach_froude=v / math.sqrt(G * y),
                approach_energy_m=energy, throat_critical_depth_m=yc,
                throat_min_energy_m=minimum, energy_margin_m=energy - minimum)


def main():
    with (ROOT / "r05_summary.csv").open(newline="") as f:
        scenarios = list(csv.DictReader(f))
    if len(scenarios) != 36 or len({r["scenario"] for r in scenarios}) != 36:
        raise ValueError("Expected 36 unique R05 scenarios")
    rows = []
    for scenario in scenarios:
        q = float(scenario["peak_m3_s"])
        for approach in APPROACH_WIDTHS:
            for opening in OPENINGS:
                if opening > approach:
                    continue
                result = evaluate(q, opening, approach)
                if not math.isclose(flow(approach, result["approach_depth_m"]), q, rel_tol=1e-10):
                    raise ArithmeticError("Manning residual too large")
                rows.append(dict(scenario=scenario["scenario"], peak_m3_s=q,
                                 assumed_approach_width_m=approach,
                                 assumed_opening_width_m=opening, **result))
    with (ROOT / "energy_screen.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Completed {len(rows)} hypothetical energy screens")
    for row in rows:
        if row["scenario"] == "reference_150mm_120min" and row["assumed_approach_width_m"] == 40:
            print(f"Opening {row['assumed_opening_width_m']} m, "
                  f"energy margin {row['energy_margin_m']:.3f} m")


if __name__ == "__main__":
    main()
