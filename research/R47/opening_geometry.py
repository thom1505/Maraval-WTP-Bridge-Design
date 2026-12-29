"""Geometric bridge-opening screen at externally supplied water levels."""
import argparse
import csv
import json
import math
from bisect import bisect_right
from pathlib import Path


def number(value, name):
    try:
        value=float(value)
    except (TypeError,ValueError) as exc:
        raise ValueError(f"{name} must be numeric") from exc
    if not math.isfinite(value):
        raise ValueError(f"{name} must be finite")
    return value


def points(values, name):
    if not isinstance(values,list) or len(values)<2:
        raise ValueError(f"{name} needs at least two points")
    if any(not isinstance(p,(list,tuple)) or len(p)!=2 for p in values):
        raise ValueError(f"{name} points must be station/elevation pairs")
    result=[(number(p[0],name),number(p[1],name)) for p in values]
    if any(b[0]<=a[0] for a,b in zip(result,result[1:])):
        raise ValueError(f"{name} stations must be strictly increasing")
    return result


def interpolate(line,x):
    i=min(max(bisect_right([p[0] for p in line],x)-1,0),len(line)-2)
    (a,za),(b,zb)=line[i:i+2]
    return za+(zb-za)*(x-a)/(b-a)


def opening(bed,soffit,stage,road_crest=None):
    """Integrate a piecewise-linear opening under a horizontal water level."""
    bed=points(bed,"bed")
    soffit=points(soffit,"soffit")
    stage=number(stage,"stage")
    if road_crest is not None:
        road_crest=number(road_crest,"road crest")
    left,right=soffit[0][0],soffit[-1][0]
    if bed[0][0]>left or bed[-1][0]<right:
        raise ValueError("Bed must cover the entire specified opening")
    xs=sorted({left,right,*(x for x,z in bed+soffit if left<x<right)})
    # Split at all crossings so clipped depths are linear on each interval.
    cuts=set(xs)
    for a,b in zip(xs,xs[1:]):
        ba,bb=interpolate(bed,a),interpolate(bed,b)
        sa,sb=interpolate(soffit,a),interpolate(soffit,b)
        for f0,f1 in [(ba-stage,bb-stage),(sa-stage,sb-stage),(ba-sa,bb-sb)]:
            if f0*f1<0:
                cuts.add(a+(b-a)*(-f0)/(f1-f0))
    cuts=sorted(cuts)
    free=opened=contact=0.
    for a,b in zip(cuts,cuts[1:]):
        def depths(x):
            z=interpolate(bed,x)
            s=interpolate(soffit,x)
            return max(0.,stage-z),max(0.,min(stage,s)-z)
        fa,oa=depths(a)
        fb,ob=depths(b)
        free+=(b-a)*(fa+fb)/2
        opened+=(b-a)*(oa+ob)/2
        mid=(a+b)/2
        z,s=interpolate(bed,mid),interpolate(soffit,mid)
        if stage>=s and s>z:
            contact+=b-a
    clearance=min(z for _,z in soffit)-stage
    return dict(stage_m=stage,opening_width_m=right-left,
                min_soffit_m=min(z for _,z in soffit),
                min_soffit_minus_stage_m=clearance,
                uncapped_wetted_area_m2=free,geometric_open_area_m2=opened,
                area_above_soffit_m2=max(0.,free-opened),
                contact_or_submerged_width_m=contact,
                road_crest_minus_stage_m=None if road_crest is None else road_crest-stage)


def run(config):
    for key in ("vertical_datum","source"):
        if not isinstance(config.get(key),str) or not config[key].strip():
            raise ValueError(f"{key} is required")
    stages=config.get("stage_m")
    if not isinstance(stages,list) or not stages:
        raise ValueError("At least one externally supplied stage is required")
    return [opening(config["bed"],config["soffit"],s,config.get("road_crest_m")) for s in stages]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input",required=True)
    p.add_argument("--out",required=True)
    a=p.parse_args()
    if Path(a.input).resolve()==Path(a.out).resolve():
        raise ValueError("Output must differ from input")
    rows=run(json.loads(Path(a.input).read_text(encoding="utf-8")))
    with open(a.out,"w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote {len(rows)} geometric checks")


if __name__=="__main__":
    main()
