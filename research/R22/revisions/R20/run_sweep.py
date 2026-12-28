"""Generate R20 trial stress envelopes. Run from any directory."""
import csv
from profile_screen import *
from itertools import product


def write(name,rows):
    with (ROOT/name).open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)


def main():
    with (ROOT.parent/"R19/depth_shares.csv").open() as f:
        shares={(float(r["span_m"]),float(r["depth_m"])):float(r["share"]) for r in csv.DictReader(f)}
    rows=[]
    for L,depth,force in product(SPANS,DEPTHS,FORCES):
        c=load_case(depth,force)
        share=shares[L,depth]
        for (shape,rise),lt,(fraction,debond) in product(PROFILES,TRANSFER_LENGTHS,DEBOND):
            r=evaluate(L,c,share,shape,rise,lt,fraction,debond)
            rows.append(dict(span_m=L,depth_m=depth,transfer_force_kN=force,
                profile=shape,end_rise_m=rise,transfer_length_m=lt,debond_fraction=fraction,
                debond_length_m=debond,trial_midspan_share=share,**r))
    write("profile_sweep.csv",rows)
    summaries=[]
    for L in SPANS:
        v=[r for r in rows if r["span_m"]==L]
        both=[r for r in v if r["zero_midspan_service_tension"] and r["compression_target"]]
        all3=[r for r in both if r["zero_transfer_wet_tension"] and r["centroid_clearance_screen"]]
        summaries.append(dict(span_m=L,cases=len(v),service_and_compression=len(both),
            all_study_targets=len(all3),
            minimum_transfer_tension_among_service_compression_MPa=
            min((r["transfer_wet_tension_MPa"] for r in both),default="")))
    write("summary.csv",summaries)
    print(f"Wrote {len(rows)} trial profiles")
    for r in summaries:print(r)


if __name__=="__main__":main()
