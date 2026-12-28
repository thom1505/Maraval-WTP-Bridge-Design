"""R14 idealised long-term camber sensitivity, not a time-step design model."""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "R13"))
from deflection_screen import screen as elastic_screen
from girder_screen import sections, prestress_stress_MPa, bending_stress_MPa


def screen(span, loss_fraction, phi_pre, phi_post, girder, elastic_opts, opts):
    """Apply assumed creep amplification to staged elastic components."""
    if not (0 <= loss_fraction < 1 and phi_pre >= 0 and phi_post >= 0):
        raise ValueError("Invalid loss fraction or creep coefficient")
    pt = girder["trial_transfer_prestress_kN"]
    aps = girder["trial_strand_area_mm2"]
    ep = opts["assumed_strand_E_GPa"]
    eci = elastic_opts["transfer_E_GPa"]
    if pt <= 0 or aps <= 0 or ep <= 0 or eci <= 0:
        raise ValueError("Positive prestress, area and moduli required")
    c = dict(girder)
    c["trial_effective_prestress_kN"] = pt * (1 - loss_fraction)
    r = elastic_screen(span, opts["service_E_GPa"], 1, c, elastic_opts, truck=0)
    pre = (r["transfer_prestress_mm"] + r["self_weight_mm"] +
           r["wet_deck_increment_mm"])
    post = (r["post_composite_loss_increment_mm"] +
            r["superimposed_dead_increment_mm"])
    elastic = pre + post
    creep = phi_pre * pre + phi_post * post
    # Separate first-order diagnostic at midspan, not fed into assumed loss.
    bare, _ = sections(c)
    strand_y = c["strand_centroid_from_girder_top_m"]
    moment = c["girder_self_weight_kN_per_m"] * span**2 / 8
    fcgp = (prestress_stress_MPa(bare, strand_y, pt, strand_y) +
            bending_stress_MPa(bare, strand_y, moment))
    creep_stress_proxy = (ep / eci) * max(0, fcgp) * phi_pre
    loss = pt * loss_fraction
    return {
        "span_m": span, "assumed_loss_fraction": loss_fraction,
        "assumed_phi_pre": phi_pre, "assumed_phi_post": phi_post,
        "service_E_GPa": opts["service_E_GPa"],
        "transfer_P_kN": pt, "effective_P_kN": pt - loss,
        "assumed_loss_kN": loss, "equivalent_strand_loss_MPa": loss * 1000 / aps,
        "transfer_concrete_stress_at_strand_MPa": fcgp,
        "creep_only_stress_loss_proxy_MPa": creep_stress_proxy,
        "elastic_precomposite_mm": pre, "elastic_postcomposite_mm": post,
        "elastic_permanent_net_mm": elastic,
        "creep_increment_pre_mm": phi_pre * pre,
        "creep_increment_post_mm": phi_post * post,
        "long_term_net_proxy_mm": elastic + creep,
    }


def main():
    c = json.loads((ROOT.parent / "R10" / "trial_inputs.json").read_text())
    e = json.loads((ROOT.parent / "R13" / "trial_inputs.json").read_text())
    o = json.loads((ROOT / "trial_inputs.json").read_text())
    rows = [screen(span, loss, phi["pre"], phi["post"], c, e, o)
            for span in o["spans_m"] for loss in o["loss_fractions"]
            for phi in o["creep_scenarios"]]
    with (ROOT / "long_term_sensitivity.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote {len(rows)} long-term sensitivity cases.")


if __name__ == "__main__":
    main()

