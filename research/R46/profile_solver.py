"""Restricted steady, subcritical, single-channel standard-step prototype."""
import argparse
import csv
import json
import math
from dataclasses import dataclass
from pathlib import Path

G = 9.81


def finite(value, name):
    try:
        value = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be a number") from exc
    if not math.isfinite(value):
        raise ValueError(f"{name} must be finite")
    return value


@dataclass(frozen=True)
class Section:
    name: str
    chainage: float
    n: float
    points: tuple

    def __post_init__(self):
        if not self.name or not math.isfinite(self.chainage) or not math.isfinite(self.n) or self.n <= 0:
            raise ValueError("Invalid section metadata")
        if len(self.points) < 3 or any(not math.isfinite(v) for p in self.points for v in p):
            raise ValueError("Invalid section points")
        if self.points[-1][0] <= self.points[0][0]:
            raise ValueError("Section must have positive width")
        if any(b[0] < a[0] or a == b for a,b in zip(self.points,self.points[1:])):
            raise ValueError("Stations must be ordered and consecutive points distinct")
        z = [p[1] for p in self.points]
        bottom = z.index(min(z))
        if any(b > a for a,b in zip(z[:bottom],z[1:bottom+1])) or any(
            b < a for a,b in zip(z[bottom:],z[bottom+1:])):
            raise ValueError("Only a single valley with monotone banks is supported")
        if min(z[0],z[-1]) <= min(z):
            raise ValueError("Both banks must rise above the bed")

    @property
    def bed(self):
        return min(z for _,z in self.points)

    @property
    def bank_limit(self):
        return min(self.points[0][1],self.points[-1][1])

    def geometry(self, stage):
        stage=finite(stage,"stage")
        if not self.bed < stage < self.bank_limit:
            raise ValueError(f"{self.name}: stage outside surveyed bank limits")
        area=perimeter=width=0.
        for (x1,z1),(x2,z2) in zip(self.points,self.points[1:]):
            d1,d2=stage-z1,stage-z2
            if d1 <= 0 and d2 <= 0:
                continue
            fraction=1.
            if d1 < 0:
                fraction=d2/(d2-d1)
                d1=0.
            elif d2 < 0:
                fraction=d1/(d1-d2)
                d2=0.
            dx=x2-x1
            area+=dx*fraction*(d1+d2)/2
            perimeter+=math.hypot(dx,z2-z1)*fraction
            width+=dx*fraction
        if min(area,perimeter,width) <= 0:
            raise ValueError("Dry section")
        return area,perimeter,width

    def hydraulics(self, stage, q):
        q=finite(q,"discharge")
        if q <= 0:
            raise ValueError("Discharge must be positive")
        a,p,t=self.geometry(stage)
        r=a/p
        v=q/a
        k=a*r**(2/3)/self.n
        return dict(area=a, perimeter=p, top_width=t, radius=r, velocity=v,
                    froude=v/math.sqrt(G*a/t), friction_slope=(q/k)**2,
                    velocity_head=v*v/(2*G))


def solve_step(up, down, down_stage, q):
    """Find a subcritical root with friction only, using alpha=1."""
    length=down.chainage-up.chainage
    if length <= 0:
        raise ValueError("Sections must have increasing downstream chainage")
    hd=down.hydraulics(down_stage,q)
    if hd["froude"] >= 1:
        raise ValueError("Downstream boundary must be subcritical")
    energy_down=down_stage+hd["velocity_head"]

    def residual(stage):
        h=up.hydraulics(stage,q)
        return (stage+h["velocity_head"]-energy_down
                -length*(h["friction_slope"]+hd["friction_slope"])/2),h

    # Include surveyed vertex elevations and small offsets to avoid
    # treating a top-width discontinuity as a continuous Froude interval.
    lo,hi=up.bed,up.bank_limit
    eps=max(1e-9,(hi-lo)*1e-9)
    levels=sorted({lo+eps,hi-eps,*(z for _,z in up.points if lo+eps < z < hi-eps)})
    stages=set(levels)
    for a,b in zip(levels,levels[1:]):
        for i in range(1,65):
            stages.add(a+(b-a)*i/65)
    roots=[]
    last=None
    for stage in sorted(stages):
        f,h=residual(stage)
        if h["froude"] >= 1:
            last=None
            continue
        if abs(f) <= 1e-10:
            roots.append(stage)
        elif last is not None and f*last[1] < 0:
            a,fa=last[0],last[1]
            b=stage
            for _ in range(90):
                mid=(a+b)/2
                fm,hm=residual(mid)
                if hm["froude"] >= 1:
                    raise ValueError("Subcritical bracket crosses critical flow")
                if abs(fm) <= 1e-10:
                    break
                if fa*fm <= 0:
                    b=mid
                else:
                    a,fa=mid,fm
            if abs(residual(mid)[0]) > 1e-8:
                raise ValueError("Energy solution did not converge")
            roots.append(mid)
        last=(stage,f)
    unique=[]
    for root in sorted(roots):
        if not unique or abs(root-unique[-1]) > 1e-6:
            unique.append(root)
    if len(unique) != 1:
        raise ValueError(f"{up.name}: found {len(unique)} subcritical roots within banks")
    return unique[0],residual(unique[0])[0]


def read_sections(path):
    groups={}
    with open(path,newline="",encoding="utf-8-sig") as f:
        reader=csv.DictReader(f)
        required={"section_id","chainage_m","station_m","elevation_m","manning_n"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError("Missing cross-section CSV columns")
        for r in reader:
            name=r["section_id"].strip()
            chain=finite(r["chainage_m"],"chainage")
            n=finite(r["manning_n"],"Manning n")
            if name not in groups:
                groups[name]=(chain,n,[])
            old_chain,old_n,points=groups[name]
            if (chain,n)!=(old_chain,old_n):
                raise ValueError("Inconsistent section metadata")
            points.append((finite(r["station_m"],"station"),finite(r["elevation_m"],"elevation")))
    sections=sorted((Section(k,c,n,tuple(p)) for k,(c,n,p) in groups.items()),key=lambda s:s.chainage)
    if len(sections)<2 or any(a.chainage>=b.chainage for a,b in zip(sections,sections[1:])):
        raise ValueError("At least two distinct section chainages are required")
    return sections


def profile(sections,q,down_stage):
    if len(sections)<2:
        raise ValueError("At least two sections required")
    q=finite(q,"discharge")
    down_stage=finite(down_stage,"downstream stage")
    results=[]
    stage=down_stage
    for i in range(len(sections)-1,-1,-1):
        section=sections[i]
        residual=None
        if i<len(sections)-1:
            stage,residual=solve_step(section,sections[i+1],stage,q)
        h=section.hydraulics(stage,q)
        if h["froude"] >= 1:
            raise ValueError("Boundary is not subcritical")
        results.append(dict(section_id=section.name,chainage_m=section.chainage,
            water_surface_m=stage,min_bed_m=section.bed,area_m2=h["area"],
            velocity_mps=h["velocity"],froude=h["froude"],
            friction_slope=h["friction_slope"],energy_residual_m=residual))
    return list(reversed(results))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sections",required=True)
    parser.add_argument("--scenario",required=True)
    parser.add_argument("--out",required=True)
    args=parser.parse_args()
    with open(args.scenario,encoding="utf-8") as f:
        config=json.load(f)
    if not isinstance(config.get("vertical_datum"), str) or not config["vertical_datum"].strip():
        raise ValueError("A named vertical datum is required")
    if not isinstance(config.get("source"), str) or not config["source"].strip():
        raise ValueError("A source description is required")
    if Path(args.out).resolve() in (Path(args.sections).resolve(), Path(args.scenario).resolve()):
        raise ValueError("Output must differ from input files")
    rows=profile(read_sections(args.sections),config["discharge_m3s"],config["downstream_stage_m"])
    with open(args.out,"w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote {len(rows)} sections to {args.out}")


if __name__=="__main__":
    main()
