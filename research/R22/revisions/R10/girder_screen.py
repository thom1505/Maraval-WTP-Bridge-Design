"""R10 illustrative staged elastic stress and demand screening, SI units."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def properties(rectangles):
    """Rectangle tuples (width, top y, bottom y); y increases downward."""
    if not rectangles or any(b <= 0 or hi <= lo for b, lo, hi in rectangles):
        raise ValueError("Positive rectangle dimensions required")
    area = sum(b * (hi - lo) for b, lo, hi in rectangles)
    ybar = sum(b * (hi - lo) * (hi + lo) / 2
               for b, lo, hi in rectangles) / area
    inertia = sum(b * (hi - lo)**3 / 12 +
                  b * (hi - lo) * ((hi + lo) / 2 - ybar)**2
                  for b, lo, hi in rectangles)
    return area, ybar, inertia


def sections(c):
    d = c["girder_depth_m"]
    t = c["top_flange_thickness_m"]
    b = c["bottom_flange_thickness_m"]
    if t <= 0 or b <= 0 or t + b >= d:
        raise ValueError("Invalid flange or web depth")
    rects = [(c["top_flange_width_m"], 0, t),
             (c["web_width_m"], t, d - b),
             (c["bottom_flange_width_m"], d - b, d)]
    n = c["slab_to_girder_modulus_ratio"]
    if n <= 0:
        raise ValueError("Positive modulus ratio required")
    slab = (n * c["slab_trial_effective_width_m"], -c["slab_thickness_m"], 0)
    return properties(rects), properties(rects + [slab])


def prestress_stress_MPa(section, y, force, strand_y):
    """Compression positive, prestress applied to bare girder."""
    area, ybar, inertia = section
    return (force / area + force * (strand_y - ybar) * (y - ybar) / inertia) / 1000


def bending_stress_MPa(section, y, moment):
    """Sagging moment gives compression above the centroid."""
    _, ybar, inertia = section
    return -moment * (y - ybar) / inertia / 1000


def uniform_moment(w, span):
    if span <= 0 or w < 0:
        raise ValueError("Positive span and nonnegative load required")
    return w * span**2 / 8


def uniform_reaction(w, span):
    return w * span / 2


def screen(c, row, share):
    if not 0 <= share <= 1:
        raise ValueError("Live share must be between zero and one")
    span = float(row["span_m"])
    if span <= 0:
        raise ValueError("Positive span required")
    girder, composite = sections(c)
    depth = c["girder_depth_m"]
    strand = c["strand_centroid_from_girder_top_m"]
    if not 0 <= strand <= depth:
        raise ValueError("Strand centroid outside girder")
    pt = c["trial_transfer_prestress_kN"]
    pe = c["trial_effective_prestress_kN"]
    if not 0 < pe <= pt:
        raise ValueError("Require 0 < effective prestress <= transfer prestress")
    wg = c["girder_self_weight_kN_per_m"]
    ws = c["wet_slab_kN_per_m"]
    wb = c["barriers_kN_per_m"]
    ww = c["surfacing_kN_per_m"]
    if min(wg, ws, wb, ww) < 0:
        raise ValueError("Nonnegative permanent loads required")
    # Moments at the same midspan section. R09 live includes IM and MP.
    mg = uniform_moment(wg, span)
    mpre = uniform_moment(wg + ws, span)
    mpost = uniform_moment(wb + ww, span)
    reported = float(row["live_midspan_kNm_IM"]) * c["single_lane_presence_factor"]
    if "live_midspan_kNm_IM_MP" in row:
        reported = float(row["live_midspan_kNm_IM_MP"])
    mlive = share * reported
    vlive = share * float(row["left_live_kN_IM_MP"])
    dc = wg + ws + wb
    factors = c["strength_I_factors"]
    factored_m = (factors["DC"] * uniform_moment(dc, span) +
                  factors["DW"] * uniform_moment(ww, span) +
                  factors["LL_IM"] * mlive)
    factored_v = (factors["DC"] * uniform_reaction(dc, span) +
                  factors["DW"] * uniform_reaction(ww, span) +
                  factors["LL_IM"] * vlive)

    result = {"span_m": span, "assumed_live_share": share,
              "transfer_prestress_kN": pt, "effective_prestress_kN": pe,
              "midspan_live_moment_kNm": mlive,
              "support_live_reaction_kN": vlive,
              "illustrative_strength_I_midspan_Mu_kNm": factored_m,
              "illustrative_strength_I_support_Vu_kN": factored_v}
    for label, y in (("top", 0), ("bottom", depth)):
        transfer = prestress_stress_MPa(girder, y, pt, strand) + bending_stress_MPa(girder, y, mg)
        wet = prestress_stress_MPa(girder, y, pt, strand) + bending_stress_MPa(girder, y, mpre)
        permanent = (prestress_stress_MPa(girder, y, pe, strand) +
                     bending_stress_MPa(girder, y, mpre) +
                     bending_stress_MPa(composite, y, mpost))
        service = permanent + bending_stress_MPa(composite, y, mlive)
        result.update({f"transfer_{label}_MPa": transfer,
                       f"wet_deck_{label}_MPa": wet,
                       f"service_permanent_{label}_MPa": permanent,
                       f"service_with_live_{label}_MPa": service})
    slab_top = -c["slab_thickness_m"]
    result["slab_top_postcomposite_with_live_MPa"] = (
        c["slab_to_girder_modulus_ratio"] *
        bending_stress_MPa(composite, slab_top, mpost + mlive))
    result["transfer_bottom_compression_over_fci"] = result["transfer_bottom_MPa"] / c["girder_transfer_strength_MPa"]
    result["service_top_compression_over_fc"] = result["service_with_live_top_MPa"] / c["girder_concrete_strength_MPa"]
    # Conditional rectangular-block estimate, valid only within the slab.
    # Strand stress at nominal resistance is an input, not a code calculation.
    aps = c["trial_strand_area_mm2"]
    fps = c["assumed_strand_stress_at_nominal_MPa"]
    fc = c["slab_concrete_strength_MPa"]
    alpha = c["assumed_compression_block_factor"]
    phi = c["assumed_flexural_resistance_factor"]
    width_mm = 1000 * c["slab_trial_effective_width_m"]
    if min(aps, fps, fc, alpha, phi, width_mm) <= 0 or alpha > 1 or phi > 1:
        raise ValueError("Invalid trial flexural parameters")
    a_mm = aps * fps / (alpha * fc * width_mm)
    result["trial_block_depth_mm"] = a_mm
    within_slab = a_mm <= 1000 * c["slab_thickness_m"]
    result["block_within_slab"] = within_slab
    if within_slab:
        d_mm = 1000 * (c["slab_thickness_m"] + strand)
        if a_mm / 2 >= d_mm:
            raise ValueError("Invalid flexural lever arm")
        mn = aps * fps * (d_mm - a_mm / 2) / 1e6
        phi_mn = phi * mn
        result["conditional_Mn_kNm"] = mn
        result["conditional_phi_Mn_kNm"] = phi_mn
        result["conditional_Mu_over_phi_Mn"] = factored_m / phi_mn
    else:
        result["conditional_Mn_kNm"] = ""
        result["conditional_phi_Mn_kNm"] = ""
        result["conditional_Mu_over_phi_Mn"] = ""
    return result


def main():
    c = json.loads((ROOT / "trial_inputs.json").read_text(encoding="utf-8"))
    with (ROOT / "r09_hl93_global_effects.csv").open(newline="", encoding="utf-8") as f:
        loads = list(csv.DictReader(f))
    results = [screen(c, row, share) for row in loads for share in c["assumed_global_live_shares"]]
    with (ROOT / "girder_screen_results.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)
    girder, composite = sections(c)
    print(f"Bare girder A={girder[0]:.4f} m2, I={girder[2]:.5f} m4")
    print(f"Composite transformed A={composite[0]:.4f} m2, I={composite[2]:.5f} m4")
    print(f"Wrote {len(results)} trial cases; no capacity verification performed")


if __name__ == "__main__":
    main()

