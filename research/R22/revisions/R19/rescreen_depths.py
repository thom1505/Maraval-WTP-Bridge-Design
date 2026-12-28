"""Recompute grillage shares for each depth and rescreen trial prestress forces.

Service checks apply at midspan only. Transfer/wet checks sample 0.1, 0.25 and 0.5 L.
"""
import csv,json,sys
from pathlib import Path
from run_distribution import model,envelope,write,SPANS,CENTERS,TRANSVERSE,TORSION
ROOT=Path(__file__).resolve().parent
for rev in ("R15","R16"):
    sys.path.insert(0,str(ROOT.parent/rev))
from concrete_strength_screen import material_case
from tension_screen import screen
DEPTHS=(1.2,1.4,1.6,1.8)
FORCES=(2400.,2800.,3200.,3600.,4000.)


def main():
    raw=json.loads((ROOT.parent/"R10/trial_inputs.json").read_text())
    opts=json.loads((ROOT.parent/"R15/trial_inputs.json").read_text())
    shares=[];results=[]
    for L in SPANS:
        for depth in DEPTHS:
            best=None
            for t in TRANSVERSE:
                for j in TORSION:
                    m=model(L,24,t,j,depth)
                    z=m.adjoints()
                    for center in CENTERS:
                        moments,totals,starts,names,gmax=envelope(m,z,center)
                        g=int(moments.argmax())
                        if best is None or moments[g]>best["moment_kNm"]:
                            best=dict(span_m=L,depth_m=depth,share=float(moments[g]/gmax),
                                moment_kNm=float(moments[g]),global_kNm=gmax,girder=g+1,
                                lane_center_m=center,transverse_factor=t,torsion_factor=j)
            shares.append(best)
            for force in FORCES:
                c=dict(raw,girder_depth_m=depth,strand_centroid_from_girder_top_m=depth-.17,
                    trial_transfer_prestress_kN=force,trial_effective_prestress_kN=.8*force)
                c,_=material_case(c,opts)
                r=screen(L,.5,best["share"],c)
                stages=[screen(L,f,0,c) for f in (.1,.25,.5)]
                transfer_wet_tension=max(0.,max(-v[f"{s}_{f}_compression_MPa"]
                    for v in stages for s in ("transfer","wet") for f in ("top","bottom")))
                transfer_wet_comp=max(v[f"{s}_{f}_compression_MPa"]
                    for v in stages for s in ("transfer","wet") for f in ("top","bottom"))
                permanent_comp=max(r[f"permanent_{f}_compression_MPa"] for f in ("top","bottom"))
                service_comp=max(r[f"service_I_{f}_compression_MPa"] for f in ("top","bottom"))
                service_tension=max(r["service_III_top_tension_MPa"],r["service_III_bottom_tension_MPa"],
                    -r["permanent_top_compression_MPa"],-r["permanent_bottom_compression_MPa"],0.)
                ratio=max(transfer_wet_comp/(.6*c["girder_transfer_strength_MPa"]),
                    permanent_comp/(.45*c["girder_concrete_strength_MPa"]),
                    service_comp/(.6*c["girder_concrete_strength_MPa"]))
                results.append(dict(span_m=L,depth_m=depth,transfer_force_kN=force,
                    effective_force_kN=.8*force,trial_max_share=best["share"],
                    midspan_service_III_tension_MPa=service_tension,
                    sampled_transfer_wet_tension_MPa=transfer_wet_tension,
                    illustrative_compression_ratio=ratio,
                    zero_midspan_service_tension=service_tension<=1e-8,
                    illustrative_compression_screen=ratio<=1+1e-8,
                    zero_transfer_wet_tension=transfer_wet_tension<=1e-8))
    write("depth_shares.csv",shares)
    write("rescreened_alternatives.csv",results)
    for L in SPANS:
        rows=[r for r in results if r["span_m"]==L]
        two=[r for r in rows if r["zero_midspan_service_tension"] and r["illustrative_compression_screen"]]
        all3=[r for r in two if r["zero_transfer_wet_tension"]]
        print(f"{L:g} m: {len(two)}/20 meet midspan service and compression, {len(all3)}/20 also meet transfer/wet target")


if __name__=="__main__":
    main()
