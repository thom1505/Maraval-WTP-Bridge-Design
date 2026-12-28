"""R21 conditional midspan resistance and elastic displacement screening.
Research only. SI units are kN, m, MPa and mm for steel detailing quantities.
"""
import csv
import json
import math
import sys
from pathlib import Path
from functools import lru_cache
import numpy as np
from numpy.polynomial.legendre import leggauss
ROOT = Path(__file__).resolve().parent
for rev in ("R09","R10","R13","R15","R20"):
    sys.path.insert(0,str(ROOT.parent/rev))
from hl93_screen import vehicles, envelope_at, LANE, IM, MP
from girder_screen import sections
from deflection_screen import point_midspan, roots, uniform_delta
from concrete_strength_screen import concrete_E_GPa
from profile_screen import load_case, groups

def read_rows(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))

def write_rows(path, rows):
    with path.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

def flexure(c, depth, fps):
    """Rectangular slab compression block only. fps is an input, not a prediction."""
    aps=c["trial_strand_area_mm2"]
    alpha=c["assumed_compression_block_factor"]
    fc=c["slab_concrete_strength_MPa"]
    b=c["slab_trial_effective_width_m"]*1000
    d=(c["slab_thickness_m"]+depth-.17)*1000
    if min(aps,alpha,fc,b,d,fps)<=0: raise ValueError("Positive flexure inputs required")
    a=aps*fps/(alpha*fc*b)
    if a>c["slab_thickness_m"]*1000 or a>=d:
        return a, None, None
    mn=aps*fps*(d-a/2)/1e6
    return a,mn,c["assumed_flexural_resistance_factor"]*mn

def shear_influence(L,x,p):
    if not 0<=x<=L or L<=0: raise ValueError("Invalid section")
    if not 0<=p<=L: return 0.
    return (L-p)/L-(1. if p<x else 0.)

@lru_cache(None)
def shear_live(L,x):
    """Positive shear, full lane loaded. Include both sides of axle crossings."""
    best=-float("inf")
    for name,axles in vehicles():
        starts={t-d for t in (0.,x,L) for d,_ in axles}
        # At the section, shear is discontinuous. Evaluate both limiting sides.
        for s in starts:
            for shift in (-1e-8,0.,1e-8):
                v=sum(p*shear_influence(L,x,s+shift+d) for d,p in axles)
                best=max(best,v)
    return MP*((1+IM)*best+LANE*(L/2-x))

@lru_cache(None)
def live_deflection_ei(L):
    """Maximum truck or tandem plus lane, in kN m^3, before MP and distribution."""
    best=-1.
    for name,axles in vehicles():
        events=sorted({t-d for t in (0.,L/2,L) for d,_ in axles})
        candidates=list(events)
        for lo,hi in zip(events,events[1:]):
            mid=(lo+hi)/2
            a=b=c=0.
            for offset,load in axles:
                pos=mid+offset
                if not 0<pos<L: continue
                if pos<L/2:
                    aa,bb,cc=-12,-24*pos,3*L**2-12*pos**2
                else:
                    rem=L-pos
                    aa,bb,cc=12,-24*rem,12*rem**2-3*L**2
                a+=load*aa
                b+=load*bb
                c+=load*cc
            candidates.extend(mid+u for u in roots(a,b,c) if lo<mid+u<hi)
        axle=max(sum(p*point_midspan(L,s+d) for d,p in axles) for s in candidates)
        # Truck plus lane, or tandem plus lane. IM applies to axles only.
        best=max(best,(1+IM)*axle+LANE*5*L**4/384)
    return MP*best

def integrate_prestress(L,c,shape,rise,lt,section_y,force):
    """Midspan virtual work numerator, kN m^3, symmetric primary moment only."""
    knots=sorted(set([0.,min(lt,L/2),L/4,L/2]))
    nodes,weights=leggauss(8)
    total=0.
    for lo,hi in zip(knots,knots[1:]):
        x=(lo+hi)/2+(hi-lo)*nodes/2
        gs=list(groups(x,L,c["girder_depth_m"],force,shape,rise,lt,0.,0.))
        # Negative bending moment from eccentric prestress, positive downward displacement.
        moment=-sum(p*(y-section_y) for p,y in gs)
        total+=float(np.dot(weights,moment*x))*(hi-lo)/2
    return total

def displacement(L,c,shape,rise,lt,share):
    bare,comp=sections(c)
    opts=json.loads((ROOT.parent/"R15/trial_inputs.json").read_text())
    E=lambda fc: concrete_E_GPa(fc,opts["unit_weight_kN_m3"],opts["aggregate_factor_K1"])*1e6
    ei_b=E(c["girder_transfer_strength_MPa"])*bare[2]
    ei_c=E(c["girder_concrete_strength_MPa"])*comp[2]
    pt=c["trial_transfer_prestress_kN"]
    pe=c["trial_effective_prestress_kN"]
    pre=integrate_prestress(L,c,shape,rise,lt,bare[1],pt)/ei_b
    loss=-integrate_prestress(L,c,shape,rise,lt,comp[1],pt-pe)/ei_c
    selfw=uniform_delta(c["girder_self_weight_kN_per_m"],L,ei_b)
    wet=uniform_delta(c["wet_slab_kN_per_m"],L,ei_b)
    post=uniform_delta(c["barriers_kN_per_m"]+c["surfacing_kN_per_m"],L,ei_c)
    live=share*live_deflection_ei(L)/ei_c
    return dict(transfer_net_mm=1000*(pre+selfw),wet_net_mm=1000*(pre+selfw+wet),
        loss_increment_mm=1000*loss,permanent_net_mm=1000*(pre+selfw+wet+loss+post),
        live_proxy_mm=1000*live,live_over_L800=live/(L/800))

def evaluate(L,depth,force,share,shape,rise,lt):
    c=load_case(depth,force)
    f=c["assumed_strand_stress_at_nominal_MPa"]
    aps=c["trial_strand_area_mm2"]
    fpt=force*1000/aps
    a,mn,phi_mn=flexure(c,depth,f)
    live=envelope_at(L,L/2,"moment")["live_with_IM_and_MP"]*share
    wg=c["girder_self_weight_kN_per_m"]+c["wet_slab_kN_per_m"]+c["barriers_kN_per_m"]
    ww=c["surfacing_kN_per_m"]
    mu=1.25*wg*L**2/8+1.5*ww*L**2/8+1.75*live
    # Trial critical section measured from support centre, not bearing face.
    d=(c["slab_thickness_m"]+depth-.17)*1000
    dv=.9*d
    x=dv/1000
    if x>=L/2: raise ValueError("Trial shear section outside half span")
    vdead=(1.25*wg+1.5*ww)*(L/2-x)
    bw=c["web_width_m"]*1000
    fc=c["girder_concrete_strength_MPa"]
    # Trial MCFT-form coefficients. beta and theta require a real strain-based check.
    vc=.083*2*math.sqrt(fc)*bw*dv/1000
    cap=.25*fc*bw*dv/1000
    fy=420.
    phi=.9
    theta=35.
    rows=[]
    for shear_share in (.25,.35,.45,.55):
        vu=vdead+1.75*shear_share*shear_live(L,x)
        required=max(0.,(vu/phi-vc)*1000/(fy*dv/math.tan(math.radians(theta))))
        rows.append(dict(span_m=L,depth_m=depth,transfer_kN=force,profile=shape,rise_m=rise,
            midspan_moment_share=share,trial_shear_share=shear_share,Mu_mid_kNm=mu,
            block_a_mm=a,phi_Mn_trial_kNm=phi_mn,flexure_DCR=None if phi_mn is None else mu/phi_mn,
            release_steel_MPa=fpt,assumed_fps_MPa=f,steel_stress_consistency=fpt<=f,
            equivalent_140mm2_strands=aps/140,trial_shear_x_m=x,Vu_trial_kN=vu,
            Vc_trial_kN=vc,nominal_shear_cap_kN=cap,required_Av_per_s_mm2_per_mm=
            None if vu/phi>cap else required,shear_cap_exceeded=vu/phi>cap,
            **displacement(L,c,shape,rise,lt,share)))
    return rows

def main():
    shares={(float(r["span_m"]),float(r["depth_m"])):float(r["share"])
        for r in read_rows(ROOT.parent/"R19"/"depth_shares.csv")}
    rows=[]
    for (L,d),share in shares.items():
        for force in (2400.,2800.,3200.,3600.,4000.):
            rows.extend(evaluate(L,d,force,share,"linear",.2,.9))
    write_rows(ROOT/"trial_screen.csv",rows)
    print(f"Wrote {len(rows)} conditional trial cases.")
if __name__=="__main__": main()

def sensitivity():
    """Illustrative discrete strand counts and assumed nominal steel stress."""
    c=load_case(1.6,3600)
    share=.4946278643387963
    L=25.
    live=envelope_at(L,L/2,"moment")["live_with_IM_and_MP"]*share
    wg=c["girder_self_weight_kN_per_m"]+c["wet_slab_kN_per_m"]+c["barriers_kN_per_m"]
    mu=1.25*wg*L**2/8+1.5*c["surfacing_kN_per_m"]*L**2/8+1.75*live
    rows=[]
    for area,n in [(2400.,None)]+[(140.*n,n) for n in (17,18,19,20)]:
        for fps in (1400.,1500.,1600.,1700.,1800.):
            trial=dict(c,trial_strand_area_mm2=area)
            a,m,p=flexure(trial,1.6,fps)
            fpt=3600*1000/area
            rows.append(dict(trial_area_mm2=area,assumed_count=n,assumed_area_per_strand_mm2=140,
                assumed_fps_MPa=fps,release_steel_MPa=fpt,effective_steel_MPa=.8*fpt,
                fps_at_least_release=fps>=fpt,block_a_mm=a,Mu_kNm=mu,phi_Mn_trial_kNm=p,
                arithmetic_DCR=None if p is None else mu/p))
    write_rows(ROOT/"strand_sensitivity.csv",rows)

if __name__=="__main__":
    sensitivity()

def shear_sensitivity():
    L=25.; d=1.6
    c=load_case(d,3600)
    dv=.9*(c["slab_thickness_m"]+d-.17)*1000
    x=dv/1000
    wg=c["girder_self_weight_kN_per_m"]+c["wet_slab_kN_per_m"]+c["barriers_kN_per_m"]
    vu=(1.25*wg+1.5*c["surfacing_kN_per_m"])*(L/2-x)+1.75*.45*shear_live(L,x)
    bw=c["web_width_m"]*1000
    fc=c["girder_concrete_strength_MPa"]
    cap=.25*fc*bw*dv/1000
    rows=[]
    for beta in (1.,2.,3.):
        for theta in (25.,35.,45.):
            vc=.083*beta*math.sqrt(fc)*bw*dv/1000
            req=max(0.,(vu/.9-vc)*1000/(420*dv/math.tan(math.radians(theta))))
            rows.append(dict(beta_trial=beta,theta_deg_trial=theta,Vu_kN=vu,Vc_kN=vc,
                cap_kN=cap,required_Av_per_s_mm2_per_mm=None if vu/.9>cap else req))
    write_rows(ROOT/"shear_sensitivity.csv",rows)

if __name__=="__main__": shear_sensitivity()
