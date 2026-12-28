"""R16 uncracked elastic tensile-stress and cracking indicators."""
import csv
import json
import math
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "R15"))
from concrete_strength_screen import material_case, KSI_TO_MPA
from girder_screen import sections, prestress_stress_MPa, bending_stress_MPa
from hl93_screen import envelope_at, SPANS

SECTION_FRACTIONS = (0.1, 0.25, 0.5)
LIVE_SHARES = (0.25, 0.35, 0.45)


def historical_tension_limits(fc):
    if not 0 < fc / KSI_TO_MPA <= 15:
        raise ValueError("Outside normal-weight historical formula range")
    scale = math.sqrt(fc / KSI_TO_MPA) * KSI_TO_MPA
    # Normal-weight lambda = 1; all three historical coefficients use ksi.
    return 0.19 * scale, 0.0948 * scale, 0.24 * scale


@lru_cache(maxsize=None)
def live_moment(span, x):
    return envelope_at(span, x, "moment")["live_with_IM_and_MP"]


def uniform_moment(w, span, x):
    if span <= 0 or not 0 <= x <= span:
        raise ValueError("Invalid section")
    return w * x * (span - x) / 2


def screen(span, fraction, share, c):
    if span <= 0 or not 0 < fraction < 1 or not 0 <= share <= 1:
        raise ValueError("Invalid span, section or share")
    x = span * fraction
    bare, composite = sections(c)
    depth = c["girder_depth_m"]
    strand = c["strand_centroid_from_girder_top_m"]
    pt, pe = c["trial_transfer_prestress_kN"], c["trial_effective_prestress_kN"]
    wg, ws = c["girder_self_weight_kN_per_m"], c["wet_slab_kN_per_m"]
    post = c["barriers_kN_per_m"] + c["surfacing_kN_per_m"]
    mg = uniform_moment(wg, span, x)
    mw = uniform_moment(wg + ws, span, x)
    mp = uniform_moment(post, span, x)
    ml = share * live_moment(span, x)
    moderate, severe, fr = historical_tension_limits(c["girder_concrete_strength_MPa"])
    row = {"span_m": span, "section_from_left_m": x, "section_fraction": fraction,
           "assumed_live_share": share, "live_moment_kNm_IM_MP": ml,
           "historical_bottom_moderate_limit_MPa": moderate,
           "historical_bottom_severe_limit_MPa": severe,
           "historical_fr_MPa": fr}
    for label, y in (("top", 0.0), ("bottom", depth)):
        transfer = (prestress_stress_MPa(bare, y, pt, strand) +
                    bending_stress_MPa(bare, y, mg))
        wet = (prestress_stress_MPa(bare, y, pt, strand) +
               bending_stress_MPa(bare, y, mw))
        permanent = (prestress_stress_MPa(bare, y, pe, strand) +
                     bending_stress_MPa(bare, y, mw) +
                     bending_stress_MPa(composite, y, mp))
        service_i = permanent + bending_stress_MPa(composite, y, ml)
        service_iii = permanent + bending_stress_MPa(composite, y, 0.8 * ml)
        tension = max(0.0, -service_iii)
        row.update({
            f"transfer_{label}_compression_MPa": transfer,
            f"wet_{label}_compression_MPa": wet,
            f"permanent_{label}_compression_MPa": permanent,
            f"service_I_{label}_compression_MPa": service_i,
            f"service_III_{label}_compression_MPa": service_iii,
            f"service_III_{label}_tension_MPa": tension,
            f"service_III_{label}_tension_over_fr": tension / fr,
        })
    bottom = row["service_III_bottom_tension_MPa"]
    row["bottom_no_tension_target_met"] = bottom <= 1e-9
    row["bottom_conditional_moderate_limit_met"] = bottom <= moderate
    row["bottom_conditional_severe_limit_met"] = bottom <= severe
    row["service_III_max_tension_over_fr"] = max(
        row["service_III_top_tension_over_fr"], row["service_III_bottom_tension_over_fr"])
    return row


def main():
    c = json.loads((ROOT.parent / "R10" / "trial_inputs.json").read_text())
    o = json.loads((ROOT.parent / "R15" / "trial_inputs.json").read_text())
    c, _ = material_case(c, o)
    rows = [screen(l, f, s, c) for l in SPANS for f in SECTION_FRACTIONS for s in LIVE_SHARES]
    with (ROOT / "tension_screen_results.csv").open("w", newline="") as stream:
        w = csv.DictWriter(stream, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote {len(rows)} uncracked elastic tension screens.")


if __name__ == "__main__":
    main()

