"""Separate equilibrium implementation for trial HL-93 simple-span moments.

The continuous rear-axle spacing and translation are searched at vertices of
piecewise-linear regions. No R09 influence-line function is used in this solver.
"""
import csv
import importlib.util
import math
from pathlib import Path

HERE=Path(__file__).resolve().parent
KIP=4.4482216152605
FT=.3048
LANE=.64*KIP/FT
IM=.33
MP=1.2


def moment_equilibrium(span,cut,loads):
    """Moment at a cut from the left reaction and loads to the left."""
    if not math.isfinite(span) or not math.isfinite(cut) or span<=0 or not 0<=cut<=span:
        raise ValueError("Invalid span or cut")
    loads=list(loads)
    if any(not math.isfinite(p) or not math.isfinite(z) or p<0 for p,z in loads):
        raise ValueError("Invalid loads")
    active=[(p,min(span,max(0,z))) for p,z in loads if -1e-10<=z<=span+1e-10]
    ra=sum(p*(span-z)/span for p,z in active)
    return ra*cut-sum(p*(cut-z) for p,z in active if z<cut)


def arrangements(span,cut,mode):
    """Generate all event vertices for translation and variable rear spacing."""
    if mode=="forward":
        axles=((8*KIP,0.,0.),(32*KIP,14*FT,0.),(32*KIP,14*FT,1.))
    elif mode=="reverse":
        axles=((32*KIP,0.,0.),(32*KIP,0.,1.),(8*KIP,14*FT,1.))
    else:
        raise ValueError("Unknown direction")
    # Each line is t = boundary - offset - slope * spacing.
    lines=[(boundary-a,-b) for _,a,b in axles for boundary in (0.,cut,span)]
    spacings={14*FT,30*FT}
    for i,(a,b) in enumerate(lines):
        for c,d in lines[i+1:]:
            if b!=d:
                v=(c-a)/(b-d)
                if 14*FT<=v<=30*FT:
                    spacings.add(v)
    for spacing in sorted(spacings):
        for t in sorted({a+b*spacing for a,b in lines}):
            yield [(p,t+a+b*spacing) for p,a,b in axles]


def axle_peak(span,cut):
    if not math.isfinite(span) or not math.isfinite(cut) or span<=0 or not 0<=cut<=span:
        raise ValueError("Invalid span or cut")
    best=0.
    for mode in ("forward","reverse"):
        for loads in arrangements(span,cut,mode):
            best=max(best,moment_equilibrium(span,cut,loads))
    # A fixed tandem requires only translation events.
    for boundary in (0.,cut,span):
        for offset in (0.,4*FT):
            t=boundary-offset
            best=max(best,moment_equilibrium(span,cut,[(25*KIP,t),(25*KIP,t+4*FT)]))
    return best


def live_moment(span,cut):
    axle=axle_peak(span,cut)
    # Integrate the uniform lane load using its reaction and left-hand load.
    lane=(LANE*span/2)*cut-LANE*cut**2/2
    return MP*((1+IM)*axle+lane)


def compare():
    path=HERE.parent/"R22"/"revisions"/"R09"/"hl93_screen.py"
    spec=importlib.util.spec_from_file_location("r09",path)
    r09=importlib.util.module_from_spec(spec);spec.loader.exec_module(r09)
    rows=[]
    for span in (15.,20.,25.):
        for i in range(201):
            x=span*i/200
            ref=live_moment(span,x)
            old=r09.envelope_at(span,x,"moment")["live_with_IM_and_MP"]
            rows.append(dict(span_m=span,station_m=x,equilibrium_kNm=ref,
                r09_kNm=old,difference_kNm=ref-old))
    return rows


def summaries(rows):
    result=[]
    for span in sorted({r["span_m"] for r in rows}):
        subset=[r for r in rows if r["span_m"]==span]
        worst=max(subset,key=lambda r:abs(r["difference_kNm"]))
        result.append(dict(span_m=span,station_count=len(subset),
            max_abs_difference_kNm=abs(worst["difference_kNm"]),
            worst_station_m=worst["station_m"],
            count_over_tolerance=sum(abs(r["difference_kNm"])>1e-7 for r in subset)))
    return result


def main():
    rows=compare()
    with (HERE/"station_comparison.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    summary=summaries(rows)
    with (HERE/"verification_summary.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(summary[0]));w.writeheader();w.writerows(summary)
    print(f"{len(rows)} station comparisons")
    for span in (15.,20.,25.):
        subset=[r for r in rows if r["span_m"]==span]
        worst=max(subset,key=lambda r:abs(r["difference_kNm"]))
        print(f"{span:g} m: maximum absolute difference {abs(worst['difference_kNm']):.3e} kNm at {worst['station_m']:.4f} m")


if __name__=="__main__":
    main()
