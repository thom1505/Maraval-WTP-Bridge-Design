"""Conceptual straight-leg geometry and historical area benchmark, not detailing."""
import argparse
import csv
import itertools
import json
import math
from pathlib import Path

HERE=Path(__file__).resolve().parent
R22=HERE.parent/"R22"/"revisions"
DEPTH=1600.
COVER=50.
CLEAR=20.
STRAND_D=15.2
DIAMETERS=(10.,12.,16.)
COUNTS=(3,4,5,6)
PLACEMENTS=("web_outer","web_inner","flange_220","flange_260","flange_300")
KSI_MPA=6.894757293168


def point_segment(p,a,b):
    dx,dy=b[0]-a[0],b[1]-a[1]
    t=max(0.,min(1.,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/(dx*dx+dy*dy))) if dx or dy else 0.
    return math.hypot(p[0]-a[0]-t*dx,p[1]-a[1]-t*dy)


def cross(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])


def intersect(a,b,c,d):
    eps=1e-8
    x,y,z,w=cross(a,b,c),cross(a,b,d),cross(c,d,a),cross(c,d,b)
    if x*y<0 and z*w<0: return True
    return any(abs(v)<eps and point_segment(p,u,t)<eps for v,p,u,t in
               ((x,c,a,b),(y,d,a,b),(z,a,c,d),(w,b,c,d)))


def segment_distance(a,b,c,d):
    if intersect(a,b,c,d): return 0.
    return min(point_segment(a,c,d),point_segment(b,c,d),
               point_segment(c,a,b),point_segment(d,a,b))


def inside(p,poly):
    x,y=p; flag=False
    for a,b in zip(poly,poly[1:]+poly[:1]):
        if (a[1]>y)!=(b[1]>y) and x<a[0]+(y-a[1])*(b[0]-a[0])/(b[1]-a[1]):
            flag=not flag
    return flag


def polygon(c):
    t=c["top_flange_thickness_m"]*1000
    b=DEPTH-c["bottom_flange_thickness_m"]*1000
    a=c["top_flange_width_m"]*500
    z=c["bottom_flange_width_m"]*500
    w=c["web_width_m"]*500
    return [(-a,0),(a,0),(a,t),(w,t),(w,b),(z,b),(z,DEPTH),
            (-z,DEPTH),(-z,b),(-w,b),(-w,t),(-a,t)]


def cover(a,b,poly,r):
    if not inside(a,poly) or not inside(b,poly): return -r
    dist=min(segment_distance(a,b,u,v) for u,v in zip(poly,poly[1:]+poly[:1]))
    return dist-r


def legs(c,place,d):
    r=d/2
    if place.startswith("web"):
        x=c["web_width_m"]*500-COVER-r-(0 if place=="web_outer" else 7)
        y0=COVER+r; y1=DEPTH-COVER-r
    else:
        x=float(place.split("_")[1])
        y0=DEPTH-c["bottom_flange_thickness_m"]*1000+COVER+r
        y1=DEPTH-COVER-r
    return [((-x,y0),(-x,y1)),((x,y0),(x,y1))]


def read_inputs(root):
    c=json.loads((root/"R10"/"trial_inputs.json").read_text())
    with (root/"R22"/"layout_18_coordinates.csv").open(newline="",encoding="utf-8-sig") as f:
        y0=DEPTH-1000*c["bottom_flange_thickness_m"]
        pts=[(float(r["x_from_web_center_mm"]),y0+float(r["y_from_flange_top_mm"]))
             for r in csv.DictReader(f)]
    if len(pts)!=18: raise ValueError("Expected 18 strands")
    return c,pts


def run(c,pts):
    poly=polygon(c); geometry=[]; benchmarks=[]
    for place,d,n in itertools.product(PLACEMENTS,DIAMETERS,COUNTS):
        segs=legs(c,place,d); r=d/2
        cv=min(cover(a,b,poly,r) for a,b in segs)
        sc=min(point_segment(p,a,b)-r-STRAND_D/2 for a,b in segs for p in pts)
        leg_gap=segment_distance(*segs[0],*segs[1])-d
        stations=[60+i*(280/(n-1)) for i in range(n)]
        end_clear=min(stations)-r
        station_clear=280/(n-1)-d
        area=2*n*math.pi*d*d/4
        label=f"{place}_d{d:g}_n{n}"
        geometry.append(dict(option=label,placement=place,bar_d_mm=d,ties_in_trial_zone=n,
            first_station_mm=60,last_station_mm=340,station_spacing_mm=round(280/(n-1),3),
            min_section_cover_mm=round(cv,3),min_strand_clear_mm=round(sc,3),
            leg_to_leg_clear_mm=round(leg_gap,3),end_face_clear_mm=round(end_clear,3),
            longitudinal_clear_mm=round(station_clear,3),
            geometric_screen_met=cv>=COVER-1e-8 and sc>=CLEAR-1e-8 and leg_gap>=CLEAR-1e-8 and end_clear>=COVER-1e-8 and station_clear>=CLEAR-1e-8,
            assumed_two_leg_area_mm2=round(area,3)))
        for force,fs in itertools.product((3200.,3600.),(100.,120.,20*KSI_MPA)):
            demand=.04*force
            cap=area*fs/1000
            benchmarks.append(dict(option=label,assumed_transfer_force_kN=force,
                assumed_steel_stress_MPa=round(fs,6),historical_benchmark_kN=demand,
                nominal_two_leg_force_kN=round(cap,3),nominal_ratio=round(cap/demand,6),
                nominal_area_benchmark_met=cap>=demand,anchorage_verified=False))
    return geometry,benchmarks


def write(path,rows):
    with path.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--inputs",type=Path,default=HERE.parent/"R22"/"revisions")
    p.add_argument("--out",type=Path,default=HERE)
    a=p.parse_args();c,pts=read_inputs(a.inputs);g,b=run(c,pts)
    a.out.mkdir(parents=True,exist_ok=True)
    write(a.out/"geometry_screen.csv",g);write(a.out/"historical_benchmark.csv",b)
    print(f"{len(g)} conceptual options, {len(b)} benchmark cases")

if __name__=="__main__": main()
