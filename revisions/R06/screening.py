"""Exploratory rectangular-channel checks for R05 hydrograph peaks.

No bridge backwater, losses, skew, tailwater or overtopping are represented.
Results are not design water levels or evidence of bridge adequacy.
"""
import csv
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
G = 9.81
N = 0.035
S = 0.005
WIDTHS = (15, 20, 25, 30)


def manning_flow(width, depth, roughness=N, slope=S):
    if width <= 0 or depth < 0 or roughness <= 0 or slope <= 0:
        raise ValueError("Invalid rectangular-channel input")
    area = width * depth
    radius = area / (width + 2 * depth)
    return area * radius ** (2 / 3) * math.sqrt(slope) / roughness


def normal_depth(width, flow):
    if flow <= 0 or width <= 0:
        raise ValueError("Positive flow and width required")
    lo, hi = 0.0, 1.0
    while manning_flow(width, hi) < flow:
        hi *= 2
    for _ in range(100):
        mid = (lo + hi) / 2
        if manning_flow(width, mid) < flow:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def main():
    with (HERE / "r05_summary.csv").open(newline="") as f:
        scenarios = list(csv.DictReader(f))
    if len(scenarios) != 36 or len({r["scenario"] for r in scenarios}) != 36:
        raise ValueError("Expected 36 unique R05 scenarios")
    results = []
    for row in scenarios:
        q = float(row["peak_m3_s"])
        for width in WIDTHS:
            depth = normal_depth(width, q)
            velocity = q / (width * depth)
            froude = velocity / math.sqrt(G * depth)
            critical = ((q / width) ** 2 / G) ** (1 / 3)
            residual = abs(manning_flow(width, depth) - q) / q
            if residual > 1e-10 or not all(map(math.isfinite, (depth, velocity, froude, critical))):
                raise ArithmeticError("Numerical check failed")
            results.append(dict(
                scenario=row["scenario"], peak_m3_s=q, assumed_width_m=width,
                normal_depth_m=depth, velocity_m_s=velocity, froude=froude,
                critical_depth_m=critical, roughness_n=N, energy_slope=S,
                relative_flow_residual=residual))
    with (HERE / "screening_results.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(results[0]))
        writer.writeheader()
        writer.writerows(results)
    print(f"{len(scenarios)} R05 scenarios, {len(results)} width checks passed")
    for r in results:
        if r["scenario"] == "reference_150mm_120min":
            print("Width {assumed_width_m} m: y={normal_depth_m:.3f} m, "
                  "V={velocity_m_s:.3f} m/s, Fr={froude:.3f}".format(**r))


if __name__ == "__main__":
    main()
