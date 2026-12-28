"""Historical FHWA example benchmarks for research; not a design check."""
import argparse
import csv
import itertools
from pathlib import Path

HERE=Path(__file__).resolve().parent
KSI_MPA=6.894757293168
DB_MM=15.2
AREA_MM2=140.
DEPTH_M=1.6
N=18
LOSS_FACTOR=.8
SCHEDULES=("fully_bonded","top0_bottom4_delay1.5","top0_bottom8_delay1.5","top0_bottom8_delay0.5")
STATIONS=(.4,.6,.912,1.5,2.1,3.,4.,5.,6.,8.,12.5)
POLICIES=("bonded_vs_debonded","factor2_for_all_if_debonded")


def length_m(fps_mpa,fpe_mpa,db_mm,kappa):
    """Historical US example equation evaluated with stresses in ksi."""
    if min(fps_mpa,fpe_mpa,db_mm,kappa)<=0 or fps_mpa<fpe_mpa:
        raise ValueError("Invalid stress or strand input")
    return kappa*((fps_mpa-(2/3)*fpe_mpa)/KSI_MPA)*(db_mm/25.4)*.0254


def transfer_m(db_mm):
    if db_mm<=0: raise ValueError("Positive diameter required")
    return 60*db_mm/1000


def area_benchmark(force_kN,steel_stress_MPa):
    if force_kN<=0 or not 0<steel_stress_MPa<=20*KSI_MPA+1e-8:
        raise ValueError("Stress must be positive and at most the historical 20 ksi cap")
    return .04*force_kN*1000/steel_stress_MPa


def schedules(path):
    with path.open(newline="",encoding="utf-8-sig") as f:
        rows=list(csv.DictReader(f))
    result={}
    for name in SCHEDULES:
        selected=[float(r["debond_m"]) for r in rows if r["schedule"]==name]
        if len(selected)!=N or min(selected)<0: raise ValueError("Invalid R25 schedule "+name)
        result[name]=[(d,selected.count(d)) for d in sorted(set(selected))]
    return result


def run(groups):
    lengths=[]; cases=[]; detail=[]; zone=[]
    lt=transfer_m(DB_MM)
    for force in (3200.,3600.):
        fpe=LOSS_FACTOR*force*1000/(N*AREA_MM2)
        for fps,k in itertools.product((1600.,1750.,1860.),(1.6,2.)):
            ld=length_m(fps,fpe,DB_MM,k)
            if ld<lt: raise ValueError("Development length shorter than transfer length")
            lengths.append(dict(force_kN=force,assumed_fpe_MPa=round(fpe,6),
                assumed_fps_MPa=fps,kappa=k,transfer_m=round(lt,6),development_m=round(ld,6)))
        for fs in (100.,120.,20*KSI_MPA):
            zone.append(dict(assumed_transfer_force_kN=force,benchmark_force_kN=.04*force,
                assumed_steel_stress_MPa=round(fs,6),
                benchmark_vertical_area_mm2=round(area_benchmark(force,fs),3),
                historical_zone_from_end_m=DEPTH_M/4))
        for (name,rows),fps,policy in itertools.product(groups.items(),(1600.,1750.,1860.),POLICIES):
            fpe=LOSS_FACTOR*force*1000/(N*AREA_MM2)
            any_delay=any(d>0 for d,n in rows)
            for x in STATIONS:
                full=transfer=0
                for delay,n in rows:
                    k=2. if delay>0 or (any_delay and policy=="factor2_for_all_if_debonded") else 1.6
                    ld=length_m(fps,fpe,DB_MM,k)
                    available=max(0.,x-delay)
                    tr=available+1e-9>=lt
                    dv=available+1e-9>=ld
                    transfer+=n*tr;full+=n*dv
                    detail.append(dict(schedule=name,force_kN=force,assumed_fps_MPa=fps,
                        policy=policy,station_from_end_m=x,delay_m=delay,strands=n,kappa=k,
                        available_bond_m=round(available,6),transfer_length_m=round(lt,6),
                        development_length_m=round(ld,6),full_transfer_length_met=tr,
                        full_development_length_met=dv))
                cases.append(dict(schedule=name,force_kN=force,assumed_fpe_MPa=round(fpe,6),
                    assumed_fps_MPa=fps,policy=policy,station_from_end_m=x,
                    strands_meeting_transfer_length=transfer,strands_meeting_development_length=full,
                    area_meeting_development_mm2=full*AREA_MM2))
    return lengths,cases,detail,zone


def write(path,rows):
    with path.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--schedules",type=Path,default=HERE.parent/"R25"/"strand_schedule.csv")
    p.add_argument("--out",type=Path,default=HERE)
    a=p.parse_args();results=run(schedules(a.schedules));a.out.mkdir(parents=True,exist_ok=True)
    for f,rows in zip(("length_sensitivity.csv","station_summary.csv","group_detail.csv","end_zone_benchmark.csv"),results):
        write(a.out/f,rows)
    print("Rows:",*[len(r) for r in results])

if __name__=="__main__": main()
