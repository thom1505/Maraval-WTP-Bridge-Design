"""Fictional section sensitivity using the R05 hypothetical peak scenarios."""
import csv
from itertools import product
from normal_depth import HERE, solve

# Artificial local elevations, unrelated to the Maraval survey datum.
POINTS = [(-26., 8.), (-10., 0.), (10., 0.), (26., 8.)]


def cases():
    source = HERE.parents[1] / "revisions" / "R05" / "summary.csv"
    with source.open(newline="", encoding="utf-8") as f:
        peaks = sorted(csv.DictReader(f), key=lambda r: float(r["peak_m3_s"]))
    if len(peaks) != 36:
        raise ValueError("Expected 36 R05 scenarios")
    selected = [peaks[i] for i in (0, 17, 35)]
    rows = []
    for r, n, slope in product(selected, (.03, .045, .06), (.001, .003, .006)):
        q = float(r["peak_m3_s"])
        rows.append(dict(scenario=r["scenario"], hypothetical_q_m3_s=q, synthetic_n=n,
                         synthetic_energy_slope=slope, **solve(POINTS, q, n, slope)))
    return rows


if __name__ == "__main__":
    rows = cases()
    with (HERE / "synthetic_sensitivity.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} fictional cases; {sum(r['stage_m'] is None for r in rows)} exceed section range")
