"""Research-only trial strand layouts and elastic transfer/wet stress screen."""
import argparse
import csv
import itertools
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
R22 = HERE.parent / "R22" / "revisions"
L = 25.0
DEPTH = 1.6
DIAMETER = 15.2
COVER = 50.0
CLEAR = 20.0
RISES = (0., .025, .05, .075, .10, .15, .20)
LENGTHS = (.6, 1.2, 1.5)
FORCES = (3200., 3600.)
SHAPES = ("linear", "parabolic", "harped")


def section(c):
    t, b = c["top_flange_thickness_m"], c["bottom_flange_thickness_m"]
    rects = [(c["top_flange_width_m"], 0., t),
             (c["web_width_m"], t, DEPTH-b),
             (c["bottom_flange_width_m"], DEPTH-b, DEPTH)]
    area = sum(w*(z-a) for w,a,z in rects)
    y = sum(w*(z-a)*(z+a)/2 for w,a,z in rects)/area
    inertia = sum(w*(z-a)**3/12 + w*(z-a)*((z+a)/2-y)**2 for w,a,z in rects)
    return area, y, inertia


def baseline(path, c):
    y0 = DEPTH - c["bottom_flange_thickness_m"]
    with path.open(newline="", encoding="utf-8-sig") as f:
        return [(float(r["x_from_web_center_mm"]), y0+float(r["y_from_flange_top_mm"])/1000)
                for r in csv.DictReader(f)]


def candidates(c):
    # All generated paths stay in the rectangular bottom flange cover band.
    # A common vertical translation preserves same-section spacing.
    y0 = DEPTH-c["bottom_flange_thickness_m"]
    maxx = c["bottom_flange_width_m"]*500 - COVER-DIAMETER/2
    for nrows, count in ((2,9),(3,6)):
        for pitch in (40.,50.):
            xs = [(i-(count-1)/2)*pitch for i in range(count)]
            if max(map(abs,xs)) > maxx: continue
            for heights in itertools.combinations(range(60, 191, 10), nrows):
                if min(b-a for a,b in zip(heights,heights[1:])) < DIAMETER+CLEAR:
                    continue
                points = [(x, y0+h/1000) for h in heights for x in xs]
                for rise in RISES:
                    if min(heights)-1000*rise < COVER+DIAMETER/2-1e-8:
                        continue
                    if max(heights) > 1000*c["bottom_flange_thickness_m"]-COVER-DIAMETER/2+1e-8:
                        continue
                    for shape in (("straight",) if rise == 0 else SHAPES):
                        name = f"{nrows}x{count}_p{pitch:g}_h{'-'.join(map(str,heights))}_{shape}_{rise*1000:g}"
                        yield name, points, shape, rise


def add(a,b):
    return [ (a[i] if i<len(a) else 0.) + (b[i] if i<len(b) else 0.)
             for i in range(max(len(a),len(b))) ]


def scale(a,k):
    return [v*k for v in a]


def multiply(a,b):
    out = [0.]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b): out[i+j] += x*y
    return out


def value(p,x):
    v=0.
    for c in reversed(p): v=v*x+c
    return v


def extrema(p,lo,hi):
    # Polynomial degree at most three on each transfer/profile interval.
    d = [i*p[i] for i in range(1,len(p))]+[0.,0.,0.]
    c,b,a=d[:3]
    roots=[]
    if abs(a)<1e-14:
        if abs(b)>1e-14: roots=[-c/b]
    elif b*b-4*a*c >= 0:
        disc=math.sqrt(b*b-4*a*c)
        roots=[(-b-disc)/(2*a),(-b+disc)/(2*a)]
    pts=[lo,hi]+[x for x in roots if lo<x<hi]
    vals=[(value(p,x),x) for x in pts]
    return min(vals),max(vals)


def rise_poly(shape,rise,mid):
    if shape=="straight": return [0.]
    if shape=="linear": return scale([1.,-2/L],rise)
    if shape=="parabolic": return scale(multiply([1.,-2/L],[1.,-2/L]),rise)
    if shape=="harped": return scale([1.,-4/L],rise) if mid<L/4 else [0.]
    raise ValueError("Unknown shape")


def stress_screen(c, points, shape, rise, force, lt, weight):
    if len(points)!=18 or not 0<lt<L/2 or force<=0 or weight<=0:
        raise ValueError("Invalid trial inputs")
    A,ybar,I=section(c)
    ystrand=sum(y for x,y in points)/len(points)
    lo_min=(math.inf,0.,'','')
    hi_max=(-math.inf,0.,'','')
    knots=sorted(set((0.,lt,L/4,L/2)))
    for lo,hi in zip(knots,knots[1:]):
        mid=(lo+hi)/2
        p=[0.,force/lt] if mid<lt else [force]
        e=add([ystrand-ybar],scale(rise_poly(shape,rise,mid),-1))
        pe=multiply(p,e)
        for stage,w in (("transfer",weight),("wet",weight+c["wet_slab_kN_per_m"])):
            moment=[0.,w*L/2,-w/2]
            net=add(pe,scale(moment,-1))
            for fibre,y in (("top",0.),("bottom",DEPTH)):
                poly=scale(add(scale(p,1/A),scale(net,(y-ybar)/I)),.001)
                low,high=extrema(poly,lo,hi)
                if low[0]<lo_min[0]: lo_min=(low[0],low[1],stage,fibre)
                if high[0]>hi_max[0]: hi_max=(high[0],high[1],stage,fibre)
    return dict(tension_MPa=max(0.,-lo_min[0]), min_stress_MPa=lo_min[0],
                min_x_m=lo_min[1], min_stage=lo_min[2], min_fibre=lo_min[3],
                compression_MPa=hi_max[0], max_x_m=hi_max[1],
                max_stage=hi_max[2], max_fibre=hi_max[3])


def write(path,rows):
    with path.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)


def run(c,base):
    A,_,_=section(c)
    weights=(c["girder_self_weight_kN_per_m"],24*A)
    options=[("R22_straight",base,"straight",0.)]+list(candidates(c))
    summary=[]; detail=[]
    for name,points,shape,rise in options:
        worst_t=0.; worst_c=0.; record=None
        for force,lt,weight in itertools.product(FORCES,LENGTHS,weights):
            s=stress_screen(c,points,shape,rise,force,lt,weight)
            row=dict(layout=name,shape=shape,rise_mm=rise*1000,force_kN=force,
                     transfer_length_m=lt,self_weight_kN_m=weight,**s)
            detail.append(row)
            if s["tension_MPa"]>worst_t or record is None:
                worst_t=s["tension_MPa"];record=row
            worst_c=max(worst_c,s["compression_MPa"])
        spacing=min(math.hypot(x-u,(y-v)*1000)-DIAMETER
                    for i,(x,y) in enumerate(points) for u,v in points[i+1:])
        summary.append(dict(layout=name,shape=shape,rise_mm=round(rise*1000,3),
             strands=len(points),centroid_from_top_mm=round(sum(y for x,y in points)/len(points)*1000,3),
             same_section_clear_mm=round(spacing,3),worst_tension_MPa=round(worst_t,6),
             worst_compression_MPa=round(worst_c,6),
             tension_target_met=worst_t<=1e-8,
             compression_target_met=worst_c<=.6*c["girder_transfer_strength_MPa"]+1e-8,
             tension_case_force_kN=record["force_kN"],tension_case_length_m=record["transfer_length_m"],
             tension_case_weight_kN_m=round(record["self_weight_kN_m"],6)))
    summary.sort(key=lambda r:(not r["compression_target_met"],r["worst_tension_MPa"],r["worst_compression_MPa"],r["rise_mm"]))
    return summary,detail


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--inputs",type=Path,default=R22/"R10"/"trial_inputs.json")
    p.add_argument("--layout",type=Path,default=R22/"R22"/"layout_18_coordinates.csv")
    p.add_argument("--out",type=Path,default=HERE)
    a=p.parse_args(); c=json.loads(a.inputs.read_text()); base=baseline(a.layout,c)
    summary,detail=run(c,base); a.out.mkdir(parents=True,exist_ok=True)
    write(a.out/"layout_summary.csv",summary); write(a.out/"stress_cases.csv",detail)
    coords=[]
    for name,points,shape,rise in [("R22_straight",base,"straight",0.)]+list(candidates(c)):
        for i,(x,y) in enumerate(points,1):
            coords.append(dict(layout=name,strand=i,x_mm=x,midspan_y_from_top_mm=round(y*1000,6),
                               end_y_from_top_mm=round((y-rise)*1000,6)))
    write(a.out/"strand_coordinates.csv",coords)
    print(f"{len(summary)} layouts, {len(detail)} stress cases, {len(coords)} strand coordinates")


if __name__=="__main__": main()
