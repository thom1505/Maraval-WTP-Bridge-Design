"""Elastic staged service stress sensitivity for the R32 trial girder.

Compression is positive. Historical limits are illustrative only.
"""
import csv
import importlib.util
import json
import math
from pathlib import Path

HERE=Path(__file__).resolve().parent
ARCHIVE=HERE.parent/"R22"/"revisions"
KSI_MPA=6.894757293


def load_module(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def uniform_moment(w,span,x):
    if not all(math.isfinite(v) for v in (w,span,x)) or w<0 or span<=0 or not 0<=x<=span:
        raise ValueError("Invalid uniform-load inputs")
    return w*x*(span-x)/2


def calculate():
    r09=load_module("r09",ARCHIVE/"R09"/"hl93_screen.py")
    r10=load_module("r10",ARCHIVE/"R10"/"girder_screen.py")
    c=json.loads((ARCHIVE/"R10"/"trial_inputs.json").read_text())
    c.update(slab_trial_effective_width_m=1.2,wet_slab_kN_per_m=5.76,
             surfacing_kN_per_m=2.5875*1.2/1.5)
    girder,composite=r10.sections(c)
    strand=c["strand_centroid_from_girder_top_m"]
    pt=c["trial_transfer_prestress_kN"]
    pe=c["trial_effective_prestress_kN"]
    wg=c["girder_self_weight_kN_per_m"]
    ws=c["wet_slab_kN_per_m"]
    wp=c["barriers_kN_per_m"]+c["surfacing_kN_per_m"]
    fc=c["girder_concrete_strength_MPa"]
    rows=[]
    for span in (15.,20.,25.):
        for i in range(201):
            x=span*i/200
            live=r09.envelope_at(span,x,"moment")["live_with_IM_and_MP"]
            mg=uniform_moment(wg,span,x)
            mnc=uniform_moment(wg+ws,span,x)
            mpost=uniform_moment(wp,span,x)
            for share in (.35,.45,.55):
                for loss in (.15,.20,.25,.30):
                    pe=pt*(1-loss)
                    for live_state,ml in (("off",0.),("maximum_sagging",share*live)):
                        for fiber,y in (("girder_top",0.),("girder_bottom",c["girder_depth_m"]),
                                        ("slab_top",-c["slab_thickness_m"])):
                            if fiber=="slab_top":
                                perm=c["slab_to_girder_modulus_ratio"]*r10.bending_stress_MPa(composite,y,mpost)
                                live_stress=c["slab_to_girder_modulus_ratio"]*r10.bending_stress_MPa(composite,y,ml)
                                transfer=wet=None
                            else:
                                transfer=r10.prestress_stress_MPa(girder,y,pt,strand)+r10.bending_stress_MPa(girder,y,mg)
                                wet=r10.prestress_stress_MPa(girder,y,pt,strand)+r10.bending_stress_MPa(girder,y,mnc)
                                perm=(r10.prestress_stress_MPa(girder,y,pe,strand)+
                                      r10.bending_stress_MPa(girder,y,mnc)+
                                      r10.bending_stress_MPa(composite,y,mpost))
                                live_stress=r10.bending_stress_MPa(composite,y,ml)
                            rows.append(dict(span_m=span,assumed_live_share=share,assumed_loss_fraction=loss,
                                live_state=live_state,station_m=x,fiber=fiber,transfer_MPa=transfer,
                                wet_deck_MPa=wet,permanent_MPa=perm,service_I_MPa=perm+live_stress,
                                service_III_MPa=perm+.8*live_stress,
                                half_permanent_plus_live_MPa=.5*perm+live_stress))
    return rows,fc,c["slab_concrete_strength_MPa"],c["girder_transfer_strength_MPa"]


def summarize(rows,fc,slab_fc,fci):
    result=[]
    for span in (15.,20.,25.):
        for share in (.35,.45,.55):
            for loss in (.15,.20,.25,.30):
                for fiber in ("girder_top","girder_bottom","slab_top"):
                    subset=[r for r in rows if r["span_m"]==span and
                            r["assumed_live_share"]==share and r["assumed_loss_fraction"]==loss and r["fiber"]==fiber]
                    out=dict(span_m=span,assumed_live_share=share,assumed_loss_fraction=loss,fiber=fiber)
                    for key in ("transfer_MPa","wet_deck_MPa","permanent_MPa","service_I_MPa",
                                "service_III_MPa","half_permanent_plus_live_MPa"):
                        valid=[r for r in subset if r[key] is not None]
                        for label,fn in (("min",min),("max",max)):
                            peak=fn(valid,key=lambda r:r[key]) if valid else None
                            out[f"{key}_{label}"]=peak[key] if peak else None
                            out[f"{key}_{label}_station_m"]=peak["station_m"] if peak else None
                            out[f"{key}_{label}_live_state"]=peak["live_state"] if peak else None
                    girder=fiber!="slab_top"
                    out.update(historical_transfer_compression_limit_MPa=.6*fci if girder else None,
                        historical_permanent_compression_limit_MPa=.45*fc if girder else None,
                        historical_service_I_compression_limit_MPa=.6*(fc if girder else slab_fc),
                        historical_half_permanent_plus_live_limit_MPa=.4*fc if girder else None,
                        historical_service_III_tension_limit_MPa=-.19*math.sqrt(fc/KSI_MPA)*KSI_MPA if girder else None)
                    result.append(out)
    return result


def main():
    rows,fc,slab_fc,fci=calculate()
    summary=summarize(rows,fc,slab_fc,fci)
    with (HERE/"stress_summary.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(summary[0]));w.writeheader();w.writerows(summary)
    print(f"Computed {len(rows)} trial fibre/station cases and {len(summary)} summaries.")


if __name__=="__main__":
    main()
