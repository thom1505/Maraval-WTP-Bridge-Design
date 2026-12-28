"""Apply R19 midspan envelope shares to the unchanged R16 trial girder only."""
import csv,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
for revision in ("R15","R16"):
    sys.path.insert(0,str(ROOT.parent/revision))
from concrete_strength_screen import material_case
from tension_screen import screen
from run_distribution import write,SPANS


def main():
    c=json.loads((ROOT.parent/"R10/trial_inputs.json").read_text())
    opts=json.loads((ROOT.parent/"R15/trial_inputs.json").read_text())
    c,_=material_case(c,opts)
    with (ROOT/"distribution_results.csv").open() as f:
        source=list(csv.DictReader(f))
    rows=[]
    for L in SPANS:
        candidates=[r for r in source if float(r["span_m"])==L]
        worst=max(candidates,key=lambda r:float(r["equivalent_share"]))
        share=float(worst["equivalent_share"])
        for label,s in (("R16_35_percent",.35),("R16_45_percent",.45),("R19_trial_max",share)):
            r=screen(L,.5,s,c)
            rows.append(dict(span_m=L,case=label,share=s,
                service_III_bottom_tension_MPa=r["service_III_bottom_tension_MPa"],
                service_III_top_tension_MPa=r["service_III_top_tension_MPa"],
                trial_girder_depth_m=c["girder_depth_m"],transfer_force_kN=c["trial_transfer_prestress_kN"],
                source_girder=worst["girder_number"] if label=="R19_trial_max" else "",
                source_lane_center_m=worst["lane_center_m"] if label=="R19_trial_max" else ""))
    write("stress_implications.csv",rows)
    for r in rows:
        if r["case"]=="R19_trial_max":
            print(f"{r['span_m']:g} m: share {r['share']:.4f}, bottom tension {r['service_III_bottom_tension_MPa']:.3f} MPa")


if __name__=="__main__":
    main()
