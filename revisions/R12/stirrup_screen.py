"""R12 conditional vertical-stirrup demand sensitivity; not a code design."""
import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def screen(vu_kN, theta_deg, concrete_fraction, inputs):
    """Solve a simplified truss relation using explicitly assumed parameters."""
    phi = inputs["assumed_phi"]
    fy = inputs["assumed_fy_MPa"]
    dv = inputs["assumed_dv_mm"]
    diameter = inputs["trial_bar_diameter_mm"]
    legs = inputs["trial_vertical_legs"]
    if not (vu_kN >= 0 and 0 < phi <= 1 and fy > 0 and dv > 0
            and diameter > 0 and legs > 0 and 0 < theta_deg < 90
            and 0 <= concrete_fraction <= 1):
        raise ValueError("Invalid demand or trial parameters")
    # Vp is assumed zero. Vc is a hypothetical fraction of Vu/phi.
    nominal_required = vu_kN / phi
    vc = concrete_fraction * nominal_required
    vs = max(0.0, nominal_required - vc)
    cot_theta = 1 / math.tan(math.radians(theta_deg))
    av_per_s = vs * 1000 / (fy * dv * cot_theta)
    av = legs * math.pi * diameter**2 / 4
    spacing = av / av_per_s if av_per_s > 0 else None
    return {
        "Vu_kN": vu_kN, "phi_trial": phi, "theta_deg_trial": theta_deg,
        "Vc_fraction_of_Vu_over_phi": concrete_fraction, "Vc_trial_kN": vc,
        "Vp_trial_kN": 0.0, "Vs_required_kN": vs,
        "Av_over_s_required_mm2_per_mm": av_per_s,
        "Av_over_s_required_mm2_per_m": av_per_s * 1000,
        "trial_Av_mm2": av,
        "demand_only_spacing_mm": spacing if spacing is not None else "",
    }


def main():
    inputs = json.loads((ROOT / "trial_inputs.json").read_text(encoding="utf-8"))
    with (ROOT.parent / "R11" / "shear_screen_results.csv").open(
            newline="", encoding="utf-8") as f:
        demands = list(csv.DictReader(f))
    rows = []
    for demand in demands:
        for theta in inputs["trial_theta_deg"]:
            for fraction in inputs["trial_concrete_fractions"]:
                result = screen(float(demand["factored_max_abs_kN"]), theta, fraction, inputs)
                rows.append({
                    "span_m": demand["span_m"],
                    "section_from_left_m": demand["section_from_left_m"],
                    "assumed_live_share": demand["assumed_live_share"],
                    **result,
                })
    with (ROOT / "stirrup_sensitivity.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} conditional cases. No code compliance or spacing checks.")


if __name__ == "__main__":
    main()
