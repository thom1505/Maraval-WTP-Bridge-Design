"""Conditional straight-grade alignment envelope. Preliminary screening only."""
import argparse
import csv
import json
import math
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent


def envelope(water, freeboard, depth, left, right, left_run, right_run, grade_pct):
    vals = (water, freeboard, depth, left, right, left_run, right_run, grade_pct)
    if not all(isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) for v in vals):
        raise ValueError("All numerical inputs must be finite")
    if freeboard < 0 or min(depth, left_run, right_run, grade_pct) <= 0:
        raise ValueError("Freeboard must be nonnegative; depth, runs and grade must be positive")
    g = grade_pct / 100
    clearance_top = water + freeboard + depth
    lower = max(clearance_top, left - g * left_run, right - g * right_run)
    upper = min(left + g * left_run, right + g * right_run)
    feasible = lower <= upper + 1e-9
    return {
        "water_m": water, "freeboard_m": freeboard, "depth_m": depth,
        "left_tie_m": left, "right_tie_m": right,
        "left_run_m": left_run, "right_run_m": right_run, "grade_limit_pct": grade_pct,
        "clearance_top_m": clearance_top, "interval_lower_m": lower,
        "interval_upper_m": upper, "interval_exists": feasible,
        "interval_gap_m": max(0, lower - upper),
        "left_run_at_clearance_top_m": abs(clearance_top - left) / g,
        "right_run_at_clearance_top_m": abs(clearance_top - right) / g,
    }


def checked_inputs(data):
    # Metadata declarations require human verification outside this script.
    for key in ("survey", "hydraulics", "criteria"):
        section = data.get(key, {})
        if not isinstance(section, dict) or section.get("reviewed") is not True:
            raise ValueError(f"{key}: documented review is required")
        if not isinstance(section.get("source"), str) or not section["source"].strip():
            raise ValueError(f"{key}: source reference is required")
    s, h, c = (data[k] for k in ("survey", "hydraulics", "criteria"))
    if not isinstance(s.get("datum_id"), str) or not s["datum_id"].strip() or s["datum_id"] != h.get("datum_id"):
        raise ValueError("Survey and hydraulic datum identifiers must match")
    if not isinstance(s.get("benchmark_id"), str) or not s["benchmark_id"].strip():
        raise ValueError("Survey benchmark identifier is required")
    fields = ((h, "design_water_m"), (c, "freeboard_m"), (c, "structural_depth_m"),
              (s, "left_tie_m"), (s, "right_tie_m"), (s, "left_run_m"),
              (s, "right_run_m"), (c, "grade_limit_pct"))
    if any(k not in obj for obj, k in fields):
        raise ValueError("Missing numerical input")
    return envelope(*(obj[k] for obj, k in fields))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--inputs", type=Path, help="Reviewed input JSON; otherwise generate synthetic cases")
    args = parser.parse_args()
    if args.inputs:
        try:
            result = checked_inputs(json.loads(args.inputs.read_text(encoding="utf-8")))
        except (ValueError, TypeError, KeyError, OSError) as exc:
            parser.error(str(exc))
        print(json.dumps(result, indent=2))
        print("Screen only. Metadata and engineering decisions require independent verification.")
        return
    with (HERE.parent / "R30" / "road_label_profile.csv").open(newline="", encoding="utf-8") as f:
        labels = {int(row["label_id"]): float(row["printed_level_m"]) for row in csv.DictReader(f)}
    rows = [envelope(w, 1.0, 1.4, labels[4], labels[7], run, run, g)
            for w, run, g in product((16.5, 18.0, 19.5, 21.0), (10., 20., 30.), (5., 8., 10.))]
    with (HERE / "alignment_envelope.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        for row in rows:
            writer.writerow({k: f"{v:.3f}" if isinstance(v, float) else v for k, v in row.items()})
    print(f"Wrote {len(rows)} illustrative cases")


if __name__ == "__main__":
    main()
