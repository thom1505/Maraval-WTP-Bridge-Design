"""R25 research-only selective debonding screen for the R22 straight layout."""
import argparse
import csv
import itertools
import json
import math
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"R24"))
import layout_transfer as m


def schedules(points):
    # Select symmetric outer pairs within each row. Pair order has no effect
    # on the one-dimensional stress model.
    rows=sorted(set(y for x,y in points))
    if len(rows)!=2: raise ValueError("Expected two R22 rows")
    pairs=[]
    for y in rows:
        pos=sorted((i for i,(x,z) in enumerate(points) if z==y and x>0),
                   key=lambda i:-points[i][0])
        neg={round(-x,6):i for i,(x,z) in enumerate(points) if z==y and x<0}
        pairs.append([(i,neg[round(points[i][0],6)]) for i in pos])
    if [len(p) for p in pairs]!=[4,5]: raise ValueError("Unexpected R22 row counts")
    yield "fully_bonded", [0.]*len(points)
    for top,bottom in itertools.product(range(5),range(6)):
        if top+bottom==0: continue
        for length in (.25,.5,1.,1.5):
            delays=[0.]*len(points)
            for row,n in ((0,top),(1,bottom)):
                for pair in pairs[row][:n]:
                    for i in pair: delays[i]=length
            yield f"top{2*top}_bottom{2*bottom}_delay{length:g}",delays


def rate(x,start,lt):
    return min(1.,max(0.,(x-start)/lt))


def state(x,points,delays,force,lt):
    forces=[force/len(points)*rate(x,d,lt) for d in delays]
    p=sum(forces)
    pe=sum(f*y for f,(u,y) in zip(forces,points))
    return p,pe


def stress(c,points,delays,force,lt,weight):
    if len(points)!=18 or len(delays)!=18 or force<=0 or lt<=0 or weight<=0:
        raise ValueError("Invalid trial inputs")
    if min(delays)<0 or max(delays)+lt>=m.L/2:
        raise ValueError("Transfer ramps must finish before midspan")
    A,ybar,I=m.section(c)
    knots=sorted({0.,m.L/2,*delays,*(d+lt for d in delays)})
    low=(math.inf,0.,"",""); high=(-math.inf,0.,"","")
    for lo,hi in zip(knots,knots[1:]):
        mid=(lo+hi)/2
        p=[0.,0.]; pe=[0.,0.]
        for (x,y),start in zip(points,delays):
            if mid<start: q=[0.,0.]
            elif mid<start+lt: q=[-force/len(points)*start/lt,force/len(points)/lt]
            else: q=[force/len(points),0.]
            p=m.add(p,q); pe=m.add(pe,m.scale(q,y-ybar))
        for stage,w in (("transfer",weight),("wet",weight+c["wet_slab_kN_per_m"])):
            moment=[0.,w*m.L/2,-w/2]
            net=m.add(pe,m.scale(moment,-1))
            for fibre,y in (("top",0.),("bottom",m.DEPTH)):
                poly=m.scale(m.add(m.scale(p,1/A),m.scale(net,(y-ybar)/I)),.001)
                mn,mx=m.extrema(poly,lo,hi)
                if mn[0]<low[0]: low=(mn[0],mn[1],stage,fibre)
                if mx[0]>high[0]: high=(mx[0],mx[1],stage,fibre)
    # Aggregate force gradient is a 1D proxy, not a splitting/bursting stress.
    grad=max(sum(force/len(points)/lt for d in delays if d<(a+b)/2<d+lt)
             for a,b in zip(knots,knots[1:]))
    return dict(tension_MPa=max(0.,-low[0]),min_stress_MPa=low[0],min_x_m=low[1],
                min_stage=low[2],min_fibre=low[3],compression_MPa=high[0],
                max_x_m=high[1],max_stage=high[2],max_fibre=high[3],
                peak_force_gradient_kN_m=grad)


def run(c,points):
    A,_,_=m.section(c)
    weights=(c["girder_self_weight_kN_per_m"],24*A)
    summaries=[]; cases=[]; coords=[]; profiles=[]
    for name,delays in schedules(points):
        wt=wc=wg=0.; governing=None
        for force,lt,w in itertools.product(m.FORCES,m.LENGTHS,weights):
            result=stress(c,points,delays,force,lt,w)
            cases.append(dict(schedule=name,force_kN=force,transfer_length_m=lt,
                              self_weight_kN_m=round(w,6),**result))
            if governing is None or result["tension_MPa"]>wt:
                wt=result["tension_MPa"]; governing=(force,lt,w,result)
            wc=max(wc,result["compression_MPa"])
            wg=max(wg,result["peak_force_gradient_kN_m"])
        nt=sum(d>0 and y==min(z for x,z in points) for (x,y),d in zip(points,delays))
        nb=sum(d>0 for d in delays)-nt
        force,lt,w,g=governing
        summaries.append(dict(schedule=name,debond_top=nt,debond_bottom=nb,
            delay_m=max(delays),worst_tension_MPa=round(wt,6),worst_compression_MPa=round(wc,6),
            peak_force_gradient_kN_m=round(wg,6),tension_target_met=wt<=1e-8,
            compression_target_met=wc<=.6*c["girder_transfer_strength_MPa"]+1e-8,
            governing_force_kN=force,governing_transfer_length_m=lt,
            governing_weight_kN_m=round(w,6),governing_x_m=g["min_x_m"],
            governing_stage=g["min_stage"],governing_fibre=g["min_fibre"]))
        for i,((x,y),d) in enumerate(zip(points,delays),1):
            coords.append(dict(schedule=name,strand=i,x_mm=x,y_from_top_mm=round(y*1000,6),debond_m=d))
        if name in ("fully_bonded","top0_bottom8_delay1.5"):
            for j in range(201):
                x=3*j/200
                p,pe=state(x,points,delays,3600.,.6)
                profiles.append(dict(schedule=name,station_m=round(x,6),active_force_kN=round(p,6),
                                     active_centroid_mm=round(pe/p*1000,6) if p else ""))
    summaries.sort(key=lambda r:(not r["compression_target_met"],r["worst_tension_MPa"],
                                 r["debond_top"]+r["debond_bottom"],r["delay_m"]))
    return summaries,cases,coords,profiles


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--inputs",type=Path,default=m.R22/"R10"/"trial_inputs.json")
    p.add_argument("--layout",type=Path,default=m.R22/"R22"/"layout_18_coordinates.csv")
    p.add_argument("--out",type=Path,default=HERE)
    a=p.parse_args(); c=json.loads(a.inputs.read_text()); pts=m.baseline(a.layout,c)
    results=run(c,pts);a.out.mkdir(parents=True,exist_ok=True)
    for name,rows in zip(("schedule_summary.csv","stress_cases.csv","strand_schedule.csv","force_profiles.csv"),results):
        m.write(a.out/name,rows)
    print("Schedules:",len(results[0]),"stress cases:",len(results[1]))

if __name__=="__main__": main()
