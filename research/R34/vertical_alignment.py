"""Illustrative vertical alignment screen. No hydraulic or survey design approval."""
import csv
import json
import math
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
WATER = (16.5, 18.0, 19.5, 21.0)
FREEBOARD = (0.5, 1.0, 1.5)
RUN = (10.0, 20.0, 30.0)
DEPTH = 1.4


def trial(water, freeboard, depth, left, right, run):
    values = (water, freeboard, depth, left, right, run)
    if not all(math.isfinite(v) for v in values):
        raise ValueError("Inputs must be finite")
    if freeboard < 0 or depth <= 0 or run <= 0:
        raise ValueError("Freeboard must be nonnegative; depth and run must be positive")
    top = water + freeboard + depth
    return {
        "water_m": water, "freeboard_m": freeboard, "depth_m": depth,
        "approach_run_m": run, "left_proxy_m": left, "right_proxy_m": right,
        "minimum_structural_top_m": top, "soffit_m": top - depth,
        "left_grade_pct": 100 * (top - left) / run,
        "right_grade_pct": 100 * (right - top) / run,
    }


def read_proxies():
    with (HERE.parent / "R30" / "road_label_profile.csv").open(newline="", encoding="utf-8") as f:
        labels = {int(r["label_id"]): float(r["printed_level_m"]) for r in csv.DictReader(f)}
    return labels[4], labels[7]


def main():
    left, right = read_proxies()
    rows = [trial(w, f, DEPTH, left, right, r) for w, f, r in product(WATER, FREEBOARD, RUN)]
    with (HERE / "vertical_sensitivity.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        for row in rows:
            writer.writerow({k: f"{v:.3f}" for k, v in row.items()})
    print(f"Wrote {len(rows)} illustrative cases")


if __name__ == "__main__":
    main()
