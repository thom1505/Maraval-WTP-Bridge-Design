"""Research-only elastic flange/web force balance. No shear resistance check."""
import argparse
import csv
import itertools
import json
import math
from pathlib import Path

HERE=Path(__file__).resolve().parent
R22=HERE.parent/"R22"/"revisions"
R25=HERE.parent/"R25"/"strand_schedule.csv"
L=25.
DEPTH=1.6
END=3.
N=18
SCHEDULES=("fully_bonded","top0_bottom4_delay1.5","top0_bottom8_delay1.5","top0_bottom8_delay0.5")


def properties(c):
    t=c["top_flange_thickness_m"]; b=c["bottom_flange_thickness_m"]
    rects=[(c["top_flange_width_m"],0.,t),(c["web_width_m"],t,DEPTH-b),
           (c["bottom_flange_width_m"],DEPTH-b,DEPTH)]
    A=sum(w*(z-a) for w,a,z in rects)
    y=sum(w*(z-a)*(z+a)/2 for w,a,z in rects)/A
    I=sum(w*(z-a)**3/12+w*(z-a)*((z+a)/2-y)**2 for w,a,z in rects)
    Ab=c["bottom_flange_width_m"]*b
    Q=Ab*(DEPTH-b/2-y)
    return A,y,I,Ab,Q,c["web_width_m"]


def inputs(root=R22, schedules=R25):
    c=json.loads((root/"R10"/"trial_inputs.json").read_text())
    with (root/"R22"/"layout_18_coordinates.csv").open(newline="") as f:
        y0=DEPTH-c["bottom_flange_thickness_m"]
        coords=[(float(r["x_from_web_center_mm"]),y0+float(r["y_from_flange_top_mm"])/1000) for r in csv.DictReader(f)]
        ys=[y for x,y in coords]
    if len(ys)!=N or min(ys)<y0 or max(ys)>DEPTH:
        raise ValueError("All trial strands must be in the bottom flange")
    with schedules.open(newline="") as f: rows=list(csv.DictReader(f))
    groups={}
    for name in SCHEDULES:
        selected=[r for r in rows if r["schedule"]==name]
        ds=[float(r["debond_m"]) for r in selected]
        if len(ds)!=N or min(ds)<0: raise ValueError("Invalid schedule")
        for row,(x,y) in zip(selected,coords):
            if abs(float(row["x_mm"])-x)>1e-5 or abs(float(row["y_from_top_mm"])-1000*y)>1e-5:
                raise ValueError("R25 and R22 strand coordinates differ")
        # Pairing is by strand order in the R22 and R25 coordinate files.
        groups[name]=list(zip(ds,ys))
    return c,groups


def active(x,points,force,lt):
    if lt<=0 or force<=0: raise ValueError("Positive force and length required")
    p=pe=0.
    for delay,y in points:
        v=force/len(points)*min(1.,max(0.,(x-delay)/lt))
        p+=v;pe+=v*y
    return p,pe


def resultants(x,c,points,force,lt,w):
    A,y,I,Ab,Q,bw=properties(c)
    p,py=active(x,points,force,lt)
    M=w*x*(L-x)/2
    Nb=p*Ab/A+(py-p*y-M)*Q/I
    return p,Nb


def interval(c,points,force,lt,w,lo,hi):
    A,y,I,Ab,Q,bw=properties(c)
    mid=(lo+hi)/2
    dp=dpy=0.
    for delay,ys in points:
        if delay<mid<delay+lt:
            dp+=force/len(points)/lt
            dpy+=force/len(points)/lt*ys
    def q(x):
        # Positive q acts in +x on the bottom-flange concrete free body.
        return dp*(Ab/A-1)+(dpy-dp*y-w*(L/2-x))*Q/I
    return q(lo),q(hi),bw


def absolute_integral(q0,q1,dx):
    if q0*q1>=0: return dx*(abs(q0)+abs(q1))/2
    return dx*(q0*q0+q1*q1)/(2*(abs(q0)+abs(q1)))


def screen(c,points,force,lt,w):
    if len(points)!=N or lt<=0 or w<=0 or force<=0 or max(d for d,y in points)+lt>=L/2:
        raise ValueError("Invalid symmetric trial inputs")
    knots=sorted({0.,END,L/2,*(d for d,y in points),*(d+lt for d,y in points)})
    segments=[]; end_signed=end_abs=0.
    for lo,hi in zip(knots,knots[1:]):
        q0,q1,bw=interval(c,points,force,lt,w,lo,hi)
        signed=(hi-lo)*(q0+q1)/2
        absolute=absolute_integral(q0,q1,hi-lo)
        if hi<=END+1e-9: end_signed+=signed;end_abs+=absolute
        segments.append(dict(start_m=lo,end_m=hi,q_start_kN_m=q0,q_end_kN_m=q1,
                             abs_integral_kN=absolute,signed_integral_kN=signed))
    def peak(rows):
        return max(((abs(r[key]),r[pos],r[key]) for r in rows
                    for key,pos in (("q_start_kN_m","start_m"),("q_end_kN_m","end_m"))),
                   key=lambda t:t[0])
    e=peak([s for s in segments if s["end_m"]<=END+1e-9]); f=peak(segments)
    summary=dict(end_peak_abs_q_kN_m=e[0],end_peak_x_m=e[1],end_peak_signed_q_kN_m=e[2],
                 end_peak_avg_shear_MPa=e[0]/bw/1000,end_signed_transfer_kN=end_signed,
                 end_abs_transfer_kN=end_abs,half_peak_abs_q_kN_m=f[0],half_peak_x_m=f[1])
    return summary,segments


def run(c,groups):
    cases=[]; segments=[]
    A,*_=properties(c)
    for (name,pts),force,lt,weight,stage in itertools.product(groups.items(),(3200.,3600.),
                 (.6,1.2,1.5),(c["girder_self_weight_kN_per_m"],24*A),("transfer","wet")):
        w=weight+(c["wet_slab_kN_per_m"] if stage=="wet" else 0.)
        result,parts=screen(c,pts,force,lt,w)
        tag=dict(schedule=name,force_kN=force,transfer_length_m=lt,
                 self_weight_kN_m=round(weight,6),stage=stage)
        cases.append(dict(**tag,**{k:round(v,6) for k,v in result.items()}))
        for row in parts: segments.append(dict(**tag,**{k:round(v,6) for k,v in row.items()}))
    envelopes=[]
    for name,stage in itertools.product(SCHEDULES,("transfer","wet")):
        subset=[r for r in cases if r["schedule"]==name and r["stage"]==stage]
        r=max(subset,key=lambda a:a["end_peak_abs_q_kN_m"])
        envelopes.append(dict(schedule=name,stage=stage,cases=len(subset),
            end_peak_abs_q_kN_m=r["end_peak_abs_q_kN_m"],end_peak_avg_shear_MPa=r["end_peak_avg_shear_MPa"],
            governing_x_m=r["end_peak_x_m"],force_kN=r["force_kN"],
            transfer_length_m=r["transfer_length_m"],self_weight_kN_m=r["self_weight_kN_m"],
            max_end_abs_transfer_kN=max(v["end_abs_transfer_kN"] for v in subset)))
    return cases,segments,envelopes


def write(path,rows):
    with path.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--inputs",type=Path,default=R22);p.add_argument("--schedules",type=Path,default=R25)
    p.add_argument("--out",type=Path,default=HERE)
    a=p.parse_args();c,g=inputs(a.inputs,a.schedules);cases,parts,env=run(c,g)
    a.out.mkdir(parents=True,exist_ok=True)
    for f,rows in (("case_summary.csv",cases),("flow_segments.csv",parts),("envelopes.csv",env)):
        write(a.out/f,rows)
    print(f"{len(cases)} cases, {len(parts)} segments, {len(env)} envelopes")

if __name__=="__main__": main()
