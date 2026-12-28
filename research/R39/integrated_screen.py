"""Conditional screening of inherited R32 flexure and R35 straight grades.

No hydraulic, structural code, or construction approval is calculated.
"""
import csv
import math
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "R32" / "trial_screen.csv"


def grade_interval(water, freeboard, depth, left, right, left_run, right_run, grade_pct):
    values = (water, freeboard, depth, left, right, left_run, right_run, grade_pct)
    if not all(isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x) for x in values):
        raise ValueError("All values must be finite numbers")
    if freeboard < 0 or min(depth, left_run, right_run, grade_pct) <= 0:
        raise ValueError("Invalid freeboard, depth, run or grade")
    g = grade_pct / 100
    clearance = water + freeboard + depth
    lower = max(clearance, left - g * left_run, right - g * right_run)
    upper = min(left + g * left_run, right + g * right_run)
    return clearance, lower, upper, lower <= upper + 1e-9, max(0.0, lower - upper)


def read_structure(path=SOURCE):
    with path.open(newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    result = []
    seen = set()
    for row in rows:
        key = (float(row["span_m"]), float(row["assumed_live_share"]))
        if key in seen:
            raise ValueError("Duplicate span/share in source")
        seen.add(key)
        if row["flexure_status"] != "solved_trial":
            raise ValueError("Unsolved source case requires review")
        mu = float(row["trial_midspan_Mu_kNm"])
        resistance = float(row["model_phi_Mn_kNm"])
        if not all(math.isfinite(x) and x > 0 for x in (mu, resistance)):
            raise ValueError("Invalid source demand or resistance")
        result.append((key[0], key[1], mu, resistance))
    if not result:
        raise ValueError("No source cases")
    return result


def calculate(structure):
    rows = []
    # All levels and criteria below are hypothetical, including the two tie labels.
    for (span, share, mu, resistance), water, run in product(
        structure, (16.5, 18.0, 19.5, 21.0), (20.0, 30.0, 40.0)
    ):
        clearance, lower, upper, exists, gap = grade_interval(
            water, 1.0, 1.4, 17.532, 17.663, run, run, 8.0
        )
        ratio = mu / resistance
        flex = ratio <= 1.0
        rows.append(dict(
            span_m=span, assumed_live_share=share,
            trial_midspan_Mu_kNm=mu, model_phi_Mn_kNm=resistance,
            midspan_ratio=ratio, hypothetical_water_m=water,
            assumed_freeboard_m=1.0, assumed_depth_m=1.4,
            hypothetical_left_tie_m=17.532, hypothetical_right_tie_m=17.663,
            assumed_run_each_m=run, assumed_grade_pct=8.0,
            clearance_top_m=clearance, interval_lower_m=lower, interval_upper_m=upper,
            grade_clearance_interval_exists=exists, interval_gap_m=gap,
            midspan_model_ratio_le_1=flex,
            both_arithmetic_screens_met=exists and flex
        ))
    return rows


def main():
    rows = calculate(read_structure())
    with (HERE / "integrated_cases.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        for row in rows:
            writer.writerow({k: round(v, 6) if isinstance(v, float) else v for k, v in row.items()})
    print(f"{len(rows)} hypothetical cases, {sum(r['both_arithmetic_screens_met'] for r in rows)} meet both arithmetic screens.")
    print("No case is a completed or approved bridge design.")


if __name__ == "__main__":
    main()
