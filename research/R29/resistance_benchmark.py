"""Conditional horizontal-shear resistance arithmetic, not a design check."""
import argparse
import csv
import itertools
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
R22=HERE.parent/"R22"/"revisions"
KSI_MPA=6.894757293168
C_MPA=.4*KSI_MPA
K2_MPA=1.5*KSI_MPA
K1=.25
MU=1.4
KD=1.
FY=(400.,60*KSI_MPA)
DENSITIES=(0.,400.,800.,1200.,1600.,2400.,4000.)
# Independent hypothetical force allocations, not R28 demand or verified forces.
PPS=(0.,1280.,1440.,2560.,2880.)
LENGTHS=(.9144,3.)


def resistance(area_mm2,steel_mm2,fy_mpa,fc_mpa,transferred_kN):
    if min(area_mm2,fy_mpa,fc_mpa)<=0 or min(steel_mm2,transferred_kN)<0:
        raise ValueError("Invalid resistance inputs")
    if fy_mpa>60*KSI_MPA+1e-8: raise ValueError("Historical yield stress cap exceeded")
    steel_term=steel_mm2*fy_mpa-.04*transferred_kN*1000
    raw=KD*(C_MPA*area_mm2+MU*steel_term)/1000
    cap1=K1*fc_mpa*area_mm2/1000
    cap2=K2_MPA*area_mm2/1000
    # Do not credit a negative residual steel term in this simplified screen.
    valid=steel_term>=-1e-8 and raw>=0
    return dict(residual_steel_force_kN=steel_term/1000,raw_nominal_kN=raw,
                cap_concrete_kN=cap1,cap_absolute_kN=cap2,
                conditional_nominal_kN=min(raw,cap1,cap2) if valid else "",
                nonnegative_steel_term=valid)


def run(c):
    bw=c["web_width_m"];fc=c["girder_concrete_strength_MPa"];rows=[]
    for length,pps,density,fy in itertools.product(LENGTHS,PPS,DENSITIES,FY):
        area=bw*length*1e6;steel=density*length
        r=resistance(area,steel,fy,fc,pps)
        rows.append(dict(assumed_region_length_m=length,assumed_transferred_kN=pps,
            assumed_steel_density_mm2_m=density,assumed_fy_MPa=round(fy,6),
            assumed_fc_MPa=fc,interface_area_mm2=round(area,3),assumed_steel_mm2=round(steel,3),
            **{k:round(v,6) if isinstance(v,float) else v for k,v in r.items()}))
    return rows


def write(path,rows):
    with path.open("w",newline="",encoding="utf-8") as fp:
        w=csv.DictWriter(fp,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--inputs",type=Path,default=R22/"R10"/"trial_inputs.json")
    p.add_argument("--out",type=Path,default=HERE);a=p.parse_args()
    rows=run(json.loads(a.inputs.read_text()));a.out.mkdir(parents=True,exist_ok=True)
    write(a.out/"resistance_cases.csv",rows)
    print(f"{len(rows)} conditional resistance cases")
if __name__=="__main__": main()
