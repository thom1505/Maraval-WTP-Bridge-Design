"""Group each trial by its four transfer lengths to expose sensitivity."""
import csv
from collections import defaultdict
from profile_screen import ROOT
from run_sweep import write
KEYS=("span_m","depth_m","transfer_force_kN","profile","end_rise_m","debond_fraction","debond_length_m")
FLAGS=("zero_transfer_wet_tension","zero_midspan_service_tension","compression_target","centroid_clearance_screen")


def main():
    with (ROOT/"profile_sweep.csv").open() as f:
        rows=list(csv.DictReader(f))
    groups=defaultdict(list)
    for r in rows:groups[tuple(r[k] for k in KEYS)].append(r)
    out=[]
    for key,v in groups.items():
        out.append(dict(zip(KEYS,key),transfer_length_cases=len(v),
            lengths_meeting_all_targets=sum(all(r[k]=="True" for k in FLAGS) for r in v),
            worst_transfer_wet_tension_MPa=max(float(r["transfer_wet_tension_MPa"]) for r in v),
            midspan_service_tension_MPa=max(float(r["midspan_service_tension_MPa"]) for r in v),
            worst_compression_ratio=max(float(r["compression_ratio"]) for r in v)))
    write("robustness.csv",out)
    for L in ("15.0","20.0","25.0","30.0"):
        selected=[r for r in out if r["span_m"]==L]
        n=sum(r["lengths_meeting_all_targets"]==r["transfer_length_cases"] for r in selected)
        print(f"{L} m: {n}/{len(selected)} profile groups meet targets for all four trial lengths")


if __name__=="__main__":main()
