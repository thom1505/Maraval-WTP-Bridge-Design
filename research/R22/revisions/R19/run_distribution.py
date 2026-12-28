"""Single-lane moving HL-93 trial grillage study. All dimensions are assumed."""
import csv,sys
from pathlib import Path
import numpy as np
from grillage import Grillage
from trial_properties import inputs
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/"R09"))
from hl93_screen import vehicles,envelope_at,LANE,IM,MP,SPANS

CENTERS=(-2.1,-1.05,0.,1.05,2.1)
TRANSVERSE=(.25,.5,1.)
TORSION=(.1,.5,1.)
STIFFNESS_KEYS=("ei_g","gj_g","e_s","g_s","slab_t")


def model(L,n,t,j,depth=None):
    p=inputs(depth)
    return Grillage(L,n,**{k:p[k] for k in STIFFNESS_KEYS},transverse=t,torsion=j)


def interpolate(grid,values,x):
    # values has shape (number of longitudinal nodes, number of girders).
    xx=np.asarray(x)
    inside=(xx>=0)&(xx<=grid[-1])
    ix=np.clip(np.searchsorted(grid,xx,side="right")-1,0,len(grid)-2)
    alpha=(xx-grid[ix])/(grid[ix+1]-grid[ix])
    result=values[ix]*(1-alpha[:,None])+values[ix+1]*alpha[:,None]
    return result*inside[:,None]


def envelope(m,z,center):
    wheel=m.wheel_influence(z,center)
    lane=m.lane_moments(z,center,LANE)
    grid=np.linspace(0,m.L,m.n+1)
    best=np.full(5,-np.inf)
    best_total=np.zeros(5)
    best_start=np.zeros(5)
    best_vehicle=[""]*5
    global_max=-np.inf
    for name,axles in vehicles():
        starts=np.unique(np.array([x-offset for x in grid for offset,_ in axles]))
        # Include either side of entry/exit for local end-deck effects.
        ends=np.array([x-offset for x in (0.,m.L) for offset,_ in axles])
        starts=np.unique(np.concatenate((starts,ends-1e-8,ends+1e-8)))
        vals=np.zeros((len(starts),5))
        for offset,force in axles:
            vals+=force*(1+IM)*interpolate(grid,wheel,starts+offset)
        vals=MP*(vals+lane[None,:])
        totals=vals.sum(axis=1)
        global_max=max(global_max,float(totals.max()))
        for g in range(5):
            k=int(np.argmax(vals[:,g]))
            if vals[k,g]>best[g]:
                best[g]=vals[k,g];best_total[g]=totals[k]
                best_start[g]=starts[k];best_vehicle[g]=name
    return best,best_total,best_start,best_vehicle,global_max


def write(name,rows):
    with (ROOT/name).open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)


def main():
    rows=[]
    for L in SPANS:
        ref=envelope_at(L,L/2,"moment")["live_with_IM_and_MP"]
        for t in TRANSVERSE:
            for j in TORSION:
                m=model(L,24,t,j);z=m.adjoints()
                for center in CENTERS:
                    moments,totals,starts,names,global_max=envelope(m,z,center)
                    for g in range(5):
                        rows.append(dict(span_m=L,mesh_elements=24,transverse_factor=t,torsion_factor=j,
                            lane_center_m=center,girder_number=g+1,midspan_moment_kNm=moments[g],
                            concurrent_total_kNm=totals[g],concurrent_share=moments[g]/totals[g],
                            global_R09_kNm=ref,equivalent_share=moments[g]/ref,
                            governing_vehicle=names[g],vehicle_start_m=starts[g],
                            global_FE_envelope_kNm=global_max,
                            global_reference_error_kNm=abs(global_max-ref)))
    write("distribution_results.csv",rows)
    print(f"{len(rows)} girder envelopes written")
    print("Maximum global moment discrepancy:",max(r["global_reference_error_kNm"] for r in rows),"kNm")
    assert max(r["global_reference_error_kNm"] for r in rows)<1e-4
    for L in SPANS:
        r=[a for a in rows if a["span_m"]==L]
        b=max(r,key=lambda a:a["equivalent_share"])
        print(f"{L:g} m: max equivalent share {b['equivalent_share']:.4f}, girder {b['girder_number']}, "
              f"lane {b['lane_center_m']:g} m, transverse {b['transverse_factor']:g}, torsion {b['torsion_factor']:g}")


if __name__=="__main__":
    main()
