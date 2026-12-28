"""Historical AASHTO LRFD worked-example cross-check, not a compliance design.

Adapted to SI units. See README for scope, source and assumptions.
"""
import csv
import importlib.util
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARCHIVE = HERE.parent / "R22" / "revisions"
KSI_MPA = 6.894757293


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def rectangular_flexure(aps, dp, b, slab, fc, fpe, fpu, fpy, phi=0.9):
    if not all(math.isfinite(v) and v > 0 for v in (aps,dp,b,slab,fc,fpe,fpu,fpy,phi)):
        raise ValueError("Positive finite inputs required")
    if fpe < 0.5*fpu or fpy > fpu or phi > 1:
        raise ValueError("Outside assumed bonded-tendon approximation")
    beta = max(.65, .85 - .05*max(0, fc/KSI_MPA-4))
    k = 2*(1.04-fpy/fpu)
    if k <= 0:
        raise ValueError("Invalid assumed steel parameter")
    c = aps*fpu/(.85*fc*beta*b + k*aps*fpu/dp)
    if c > slab or c >= dp:
        raise ValueError("Neutral axis outside slab; flanged analysis required")
    fps = fpu*(1-k*c/dp)
    a = beta*c
    mn = aps*fps*(dp-a/2)/1e6
    return dict(beta1=beta, c_mm=c, a_mm=a, fps_MPa=fps, Mn_kNm=mn,
                phi_Mn_kNm=phi*mn, c_over_dp=c/dp)


def calculate():
    r10 = module("r10", ARCHIVE/"R10"/"girder_screen.py")
    r09 = module("r09", ARCHIVE/"R09"/"hl93_screen.py")
    c = json.loads((ARCHIVE/"R10"/"trial_inputs.json").read_text())
    c.update(slab_trial_effective_width_m=1.2, wet_slab_kN_per_m=5.76,
             surfacing_kN_per_m=2.5875*1.2/1.5)
    aps = c["trial_strand_area_mm2"]
    dp = 1000*(c["slab_thickness_m"]+c["strand_centroid_from_girder_top_m"])
    fpu = 1860.
    fpe = 1000*c["trial_effective_prestress_kN"]/aps
    flex = rectangular_flexure(aps,dp,1200,200,c["slab_concrete_strength_MPa"],
                                fpe,fpu,.9*fpu)
    (ag, yb, ig), (ac, yc, ic) = r10.sections(c)
    sb = ig/(c["girder_depth_m"]-yb)
    sbc = ic/(c["girder_depth_m"]-yc)
    p = c["trial_effective_prestress_kN"]
    e = c["strand_centroid_from_girder_top_m"]-yb
    fc = c["girder_concrete_strength_MPa"]
    fr = .24*math.sqrt(fc/KSI_MPA)*KSI_MPA
    rows = []
    for span in (15.,20.,25.):
        live = r09.envelope_at(span,span/2,"moment")["live_with_IM_and_MP"]
        reaction = r09.envelope_at(span,0,"left_reaction")["live_with_IM_and_MP"]
        mnc = (c["girder_self_weight_kN_per_m"]+c["wet_slab_kN_per_m"])*span**2/8
        mpost = (c["barriers_kN_per_m"]+c["surfacing_kN_per_m"])*span**2/8
        bottom_permanent = (p/ag+p*e/sb-mnc/sb-mpost/sbc)/1000
        # Positive bending adds bottom tension to the permanent stress.
        additional = (fr+bottom_permanent)*1000*sbc
        mcr = mnc+mpost+additional
        for share in (.35,.45,.55):
            loads = dict(span_m=span, live_midspan_kNm_IM=live/1.2, live_midspan_kNm_IM_MP=live,
                         left_live_kN_IM=reaction/1.2, left_live_kN_IM_MP=reaction)
            s = r10.screen(c,loads,share)
            mu = s["illustrative_strength_I_midspan_Mu_kNm"]
            live_m = share*live
            service = {}
            for label,y in (("top",0),("bottom",c["girder_depth_m"])):
                perm = s[f"service_permanent_{label}_MPa"]
                dl = s[f"service_with_live_{label}_MPa"]-perm
                service[f"service_III_{label}_MPa"] = perm+.8*dl
            req = min(1.2*mcr,1.33*mu) if mcr > 0 else None
            rows.append(dict(span_m=span, assumed_live_share=share, **flex,
                Mu_midspan_kNm=mu, Mu_over_phi_Mn=mu/flex["phi_Mn_kNm"],
                Mcr_midspan_kNm=mcr, minimum_required_kNm=req,
                minimum_reinforcement_ratio=flex["phi_Mn_kNm"]/req if req else None,
                transfer_top_MPa=s["transfer_top_MPa"],
                transfer_bottom_MPa=s["transfer_bottom_MPa"],
                transfer_compression_limit_MPa=.6*c["girder_transfer_strength_MPa"],
                permanent_top_MPa=s["service_permanent_top_MPa"],
                permanent_bottom_MPa=s["service_permanent_bottom_MPa"],
                service_I_top_MPa=s["service_with_live_top_MPa"],
                service_I_bottom_MPa=s["service_with_live_bottom_MPa"],
                service_I_compression_limit_MPa=.6*fc,
                permanent_compression_limit_MPa=.45*fc,
                service_III_tension_limit_MPa=-.19*math.sqrt(fc/KSI_MPA)*KSI_MPA,
                **service))
    return rows


if __name__ == "__main__":
    rows=calculate()
    with (HERE/"lrfd_trial_checks.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    for r in rows:
        print(f'{r["span_m"]:g} m / {r["assumed_live_share"]:.0%}: '
              f'Mu/phiMn={r["Mu_over_phi_Mn"]:.3f}, c/dp={r["c_over_dp"]:.3f}')
