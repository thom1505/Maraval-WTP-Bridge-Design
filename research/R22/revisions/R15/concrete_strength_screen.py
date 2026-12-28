"""R15 strength-based concrete properties and revised trial response."""
import csv
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
for revision in ("R14", "R13"):
    sys.path.insert(0, str(ROOT.parent / revision))
from long_term_screen import screen as long_term_screen
from deflection_screen import screen as elastic_screen, truck_peak
from girder_screen import sections, screen as girder_stress_screen

KSI_TO_MPA = 6.894757293168
KCF_TO_KN_M3 = 4.4482216152605 / 0.3048**3


def concrete_E_GPa(fc_MPa, unit_weight_kN_m3, k1):
    """Historical AASHTO equation in US units, converted to GPa."""
    fc_ksi = fc_MPa / KSI_TO_MPA
    wc_kcf = unit_weight_kN_m3 / KCF_TO_KN_M3
    if not all(math.isfinite(x) for x in (fc_ksi, wc_kcf, k1)):
        raise ValueError("Finite concrete properties required")
    if not (0 < fc_ksi <= 15 and 0.090 <= wc_kcf <= 0.155 and k1 > 0):
        raise ValueError("Outside the historical equation's screening range")
    return 120000 * k1 * wc_kcf**2 * fc_ksi**0.33 * KSI_TO_MPA / 1000


def material_case(original, opts):
    c = dict(original)
    w, k1 = opts["unit_weight_kN_m3"], opts["aggregate_factor_K1"]
    eg = concrete_E_GPa(c["girder_concrete_strength_MPa"], w, k1)
    et = concrete_E_GPa(c["girder_transfer_strength_MPa"], w, k1)
    es = concrete_E_GPa(c["slab_concrete_strength_MPa"], w, k1)
    c["slab_to_girder_modulus_ratio"] = es / eg
    bare, _ = sections(c)
    c["girder_self_weight_kN_per_m"] = bare[0] * w
    c["wet_slab_kN_per_m"] = (c["slab_trial_effective_width_m"] *
                               c["slab_thickness_m"] * w)
    return c, {"girder_E_GPa": eg, "transfer_E_GPa": et, "slab_E_GPa": es,
               "slab_to_girder_E_ratio": es / eg}



def compression_screen(c, row, share):
    """Historical FHWA example compression limits, midspan only."""
    r = girder_stress_screen(c, row, share)
    transfer = max(0, r["transfer_top_MPa"], r["transfer_bottom_MPa"])
    permanent = max(0, r["service_permanent_top_MPa"], r["service_permanent_bottom_MPa"])
    service = max(0, r["service_with_live_top_MPa"], r["service_with_live_bottom_MPa"])
    # Historical illustrative limits for a solid, fully prestressed member.
    fci_required = transfer / 0.60
    fc_required = max(permanent / 0.45, service / 0.60)
    return {
        "span_m": float(row["span_m"]), "assumed_live_share": share,
        "transfer_compression_MPa": transfer,
        "permanent_compression_MPa": permanent,
        "service_compression_MPa": service,
        "trial_fci_MPa": c["girder_transfer_strength_MPa"],
        "trial_fc_MPa": c["girder_concrete_strength_MPa"],
        "compression_only_fci_required_MPa": fci_required,
        "compression_only_fc_required_MPa": fc_required,
        "transfer_compression_utilisation": fci_required / c["girder_transfer_strength_MPa"],
        "service_compression_utilisation": fc_required / c["girder_concrete_strength_MPa"],
    }


def main():
    original = json.loads((ROOT.parent / "R10" / "trial_inputs.json").read_text())
    elastic_opts = json.loads((ROOT.parent / "R13" / "trial_inputs.json").read_text())
    long_opts = json.loads((ROOT.parent / "R14" / "trial_inputs.json").read_text())
    opts = json.loads((ROOT / "trial_inputs.json").read_text())
    c, props = material_case(original, opts)
    e = dict(elastic_opts, transfer_E_GPa=props["transfer_E_GPa"])
    l = dict(long_opts, service_E_GPa=props["girder_E_GPa"])
    rows = []
    for span in long_opts["spans_m"]:
        truck = truck_peak(span)[0]
        immediate = elastic_screen(span, props["girder_E_GPa"], 2, c, e, truck)
        for loss in long_opts["loss_fractions"]:
            for phi in long_opts["creep_scenarios"]:
                r = long_term_screen(span, loss, phi["pre"], phi["post"], c, e, l)
                rows.append({
                    **props, "unit_weight_kN_m3": opts["unit_weight_kN_m3"],
                    "girder_self_weight_kN_per_m": c["girder_self_weight_kN_per_m"],
                    "wet_slab_kN_per_m": c["wet_slab_kN_per_m"],
                    "two_lane_live_midspan_proxy_mm": immediate["live_midspan_proxy_mm"],
                    **r,
                })
    with (ROOT / "strength_based_sensitivity.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    with (ROOT.parent / "R10" / "r09_hl93_global_effects.csv").open(newline="") as f:
        loads = list(csv.DictReader(f))
    checks = [compression_screen(c, row, share)
              for row in loads for share in c["assumed_global_live_shares"]]
    with (ROOT / "compression_screen.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=checks[0].keys())
        w.writeheader()
        w.writerows(checks)
    print(f"Wrote {len(rows)} response and {len(checks)} compression-only cases.")


if __name__ == "__main__":
    main()

