"""R22 research-only strain compatibility and conditional sectional shear.
Units: mm, MPa, N internally for section resistance; kN and m for load effects.
No code compliance, verified material laws or site detailing is implied.
"""
import csv
import math
import sys
from itertools import product
from pathlib import Path
from functools import lru_cache

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "R21"))
from resistance_screen import load_case, vehicles, LANE, IM, MP, shear_influence
from hl93_screen import influence


def write(name, rows):
    with (ROOT/name).open("w", newline="", encoding="utf-8") as f:
        w=csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def steel_stress(eps, fpu, ep=195000., yield_fraction=.90, rupture_strain=.035):
    """Illustrative bilinear law. Reject strain beyond the assumed rupture limit."""
    fpy=yield_fraction*fpu
    ey=fpy/ep
    if not (0<ey<rupture_strain and 0<=eps<=rupture_strain+1e-12):
        raise ValueError("Outside the trial strand material law")
    eps=min(eps,rupture_strain)
    if eps<=ey: return ep*eps
    return fpy+(fpu-fpy)*(eps-ey)/(rupture_strain-ey)


def concrete_resultant(c, eps_top, b, fc, eps0=.002):
    """Parabolic-plateau concrete law, slab only. Return C and depth of C."""
    if c<=0 or eps_top<=0: return 0.,0.
    # Integrate in y from the extreme compression fibre to the neutral axis.
    # Split at the transition to the plateau so Simpson is exact for each piece.
    split=c*max(0.,1-eps0/eps_top)
    def stress(y):
        e=eps_top*(1-y/c)
        r=min(1.,max(0.,e/eps0))
        return .85*fc*(2*r-r*r)
    force=moment=0.
    for a,z in ((0.,split),(split,c)):
        if z<=a: continue
        m=(a+z)/2
        for y,w in ((a,1),(m,4),(z,1)):
            f=stress(y)*b*(z-a)*w/6
            force+=f
            # y*stress is cubic on the parabolic segment.
            moment+=f*y
    return force, moment/force if force else 0.


def flexural_compatibility(aps, d, b, slab_t, fc, fpe, fpu,
                           eps_dec=.0002, eps_cu=.003, phi=.9, eps_pu=.035, ep=195000., yield_fraction=.90):
    """Bonded strand, slab-only nonlinear compression and bilinear trial steel.
    Checks concrete crushing and strand rupture as separate limiting conditions.
    """
    if min(aps,d,b,slab_t,fc,fpe,fpu,eps_cu,phi,eps_pu,ep,yield_fraction)<=0 or eps_dec<0:
        raise ValueError("Positive section and material inputs required")
    if fpe>=fpu or phi>1:
        return {"status":"invalid_material_inputs"}
    initial=fpe/ep+eps_dec
    if initial>=eps_pu: return {"status":"strain_outside_model"}
    # At this c the concrete reaches eps_cu at the same time as strand rupture.
    c_switch=eps_cu*d/(eps_pu-initial+eps_cu)
    hi=min(slab_t,d*(1-1e-10))
    def state(c,mode):
        if mode=="concrete_control":
            ec=eps_cu
            es=initial+ec*(d/c-1)
        else:
            es=eps_pu
            ec=(eps_pu-initial)*c/(d-c)
        fs=steel_stress(es,fpu,ep,yield_fraction,eps_pu)
        C,yc=concrete_resultant(c,ec,b,fc)
        return C-aps*fs,ec,es,fs,C,yc
    # If equilibrium needs a deeper block than the slab, stop.
    if c_switch>hi:
        mode="strand_rupture"
        upper=hi
    elif state(c_switch,"concrete_control")[0]>=0:
        mode="strand_rupture"
        upper=c_switch
    else:
        mode="concrete_control"
        upper=hi
    lower=c_switch if mode=="concrete_control" else 1e-9
    if state(upper,mode)[0]<0:
        return {"status":"compression_outside_slab_model"}
    for _ in range(90):
        mid=(lower+upper)/2
        if state(mid,mode)[0]>0: upper=mid
        else: lower=mid
    c=(lower+upper)/2
    residual,ec,es,fs,C,yc=state(c,mode)
    mn=aps*fs*(d-yc)/1e6
    return dict(status="solved_trial",failure_mode=mode,neutral_axis_mm=c,
                compression_centroid_mm=yc,top_concrete_strain=ec,strand_strain=es,
                fps_MPa=fs,force_residual_N=residual,Mn_kNm=mn,phi_Mn_kNm=phi*mn)


def midspan_mu(L, depth, force):
    c=load_case(depth,force)
    from hl93_screen import envelope_at
    share=moment_share(L,depth)
    wg=c["girder_self_weight_kN_per_m"]+c["wet_slab_kN_per_m"]+c["barriers_kN_per_m"]
    return (1.25*wg+1.5*c["surfacing_kN_per_m"])*L**2/8+1.75*share*envelope_at(L,L/2,"moment")["live_with_IM_and_MP"]


@lru_cache(None)
def moment_share(L,d):
    with (ROOT.parent/"R19"/"depth_shares.csv").open() as f:
        for r in csv.DictReader(f):
            if float(r["span_m"])==L and float(r["depth_m"])==d:
                return float(r["share"])
    raise ValueError("No R19 share for this span and depth")


def flexure_sweep():
    L=25.; depth=1.6; force=3600.
    c=load_case(depth,force)
    d=(c["slab_thickness_m"]+depth-.17)*1000
    mu=midspan_mu(L,depth,force)
    rows=[]
    for area,fpu,loss,dec in product((2400.,2380.,2520.,2660.),(1770.,1860.,1960.),
                                      (.15,.20,.30),(0.,.0002,.0004)):
        fpt=force*1000/area
        fpe=(1-loss)*fpt
        s=flexural_compatibility(area,d,1500.,200.,35.,fpe,fpu,dec)
        rows.append(dict(area_mm2=area,fpu_trial_MPa=fpu,loss_fraction=loss,
            decompression_strain_trial=dec,release_stress_MPa=fpt,effective_stress_MPa=fpe,
            release_below_fpu=fpt<fpu,Mu_kNm=mu,
            status=s["status"],neutral_axis_mm=s.get("neutral_axis_mm"),
            failure_mode=s.get("failure_mode"),compression_centroid_mm=s.get("compression_centroid_mm"),
            top_concrete_strain=s.get("top_concrete_strain"),strand_strain=s.get("strand_strain"),
            fps_MPa=s.get("fps_MPa"),force_residual_N=s.get("force_residual_N"),
            phi_Mn_kNm=s.get("phi_Mn_kNm"),
            DCR=mu/s["phi_Mn_kNm"] if "phi_Mn_kNm" in s else None))
    write("flexure_sensitivity.csv",rows)


def trial_layout(n=18, width=750., thickness=250., cover=50., diameter=15.2,
                 clear=20., pitch=40., target_from_top=80.):
    """Conservative rectangular flange grid, symmetry about web centreline."""
    if n<=0 or pitch<diameter+clear: raise ValueError("Invalid grid")
    edge=cover+diameter/2
    if 2*edge>min(width,thickness): return None
    ys=[]
    y=edge
    while y<=thickness-edge+1e-9:
        ys.append(y); y+=pitch
    maxrow=int((width-2*edge)//pitch)+1
    best=None
    for counts in product(range(maxrow+1),repeat=len(ys)):
        if sum(counts)!=n: continue
        mean=sum(k*y for k,y in zip(counts,ys))/n
        score=(round(abs(mean-target_from_top),6),sum(k*(y-mean)**2 for k,y in zip(counts,ys)),sum(k*k for k in counts))
        if best is None or score<best[0]: best=(score,counts,mean)
    if best is None: return None
    _,counts,mean=best
    coords=[]
    for row,(k,y) in enumerate(zip(counts,ys),1):
        for j in range(k):
            coords.append(dict(row=row,x_from_web_center_mm=(j-(k-1)/2)*pitch,
                               y_from_flange_top_mm=y))
    return dict(counts=counts,centroid_from_top=mean,coords=coords,
                centroid_error_mm=mean-target_from_top)


def layout_sweep():
    rows=[]
    for n in (17,18,19,20):
        a=trial_layout(n)
        if a:
            rows.append(dict(strands=n,area_mm2=n*140,rows_used=sum(k>0 for k in a["counts"]),
                row_counts="/".join(map(str,a["counts"])),
                centroid_from_flange_top_mm=a["centroid_from_top"],
                centroid_error_mm=a["centroid_error_mm"]))
    write("layout_summary.csv",rows)
    a=trial_layout(18)
    write("layout_18_coordinates.csv",a["coords"])


def sectional_shear(M,V,dv,bw,fc,aps,fpo,avs,act,ep=195000.,ec=32000.,fy=420.,phi=.9):
    """Conditional simplified strain branch with assumed minimum transverse steel.
    M kNm, V kN, dv/bw mm, areas mm2, avs mm2/mm.
    """
    if min(dv,bw,fc,aps,ep,ec,fy,phi)<=0 or min(fpo,avs,act)<0:
        raise ValueError("Invalid shear inputs")
    v=abs(V)
    numerator=(max(abs(M)*1e6/dv,v*1000)+v*1000)-aps*fpo
    denominator=ep*aps+(ec*act if numerator<0 else 0.)
    raw=numerator/denominator
    eps=max(-.0004,raw)
    if eps>.006:
        return dict(status="strain_outside_trial_range",eps_raw=raw)
    beta=4.8/(1+750*eps)
    theta=29+3500*eps
    vc=.083*beta*math.sqrt(fc)*bw*dv/1000
    vs=avs*fy*dv/math.tan(math.radians(theta))/1000
    cap=.25*fc*bw*dv/1000
    resistance=phi*min(vc+vs,cap)
    return dict(status="conditional_min_steel_branch",eps_raw=raw,eps_used=eps,beta=beta,
                theta_deg=theta,Vc_kN=vc,Vs_kN=vs,cap_kN=cap,phi_Vn_kN=resistance,
                DCR=v/resistance)


@lru_cache(None)
def section_loads(share, subdivisions=32):
    """Concurrent positive M,V at the trial left section, sampled axle translations."""
    L=25.; depth=1.6
    c=load_case(depth,3600.)
    dv=.9*(c["slab_thickness_m"]+depth-.17)*1000
    x=dv/1000
    w=1.25*(c["girder_self_weight_kN_per_m"]+c["wet_slab_kN_per_m"]+c["barriers_kN_per_m"])+1.5*c["surfacing_kN_per_m"]
    md=w*x*(L-x)/2
    vd=w*(L/2-x)
    rows=[]
    for name,axles in vehicles():
        events=sorted({t-offset for t in (0.,x,L) for offset,_ in axles})
        starts=set(events)
        for a,b in zip(events,events[1:]):
            starts.update(a+(b-a)*i/subdivisions for i in range(1,subdivisions))
        for e in events:
            starts.update((e-1e-7,e+1e-7))
        for start in sorted(starts):
            m=sum(p*influence(L,x,start+o,"moment") for o,p in axles)
            v=sum(p*shear_influence(L,x,start+o) for o,p in axles)
            mu=md+1.75*share*MP*((1+IM)*m+LANE*x*(L-x)/2)
            vu=vd+1.75*share*MP*((1+IM)*v+LANE*(L/2-x))
            if vu>0: rows.append((mu,vu,name,start))
    return dv,rows


def shear_sweep():
    c=load_case(1.6,3600.)
    bare_area_mm2=(c["top_flange_width_m"]*c["top_flange_thickness_m"]+
        c["web_width_m"]*(1.6-c["top_flange_thickness_m"]-c["bottom_flange_thickness_m"])+
        c["bottom_flange_width_m"]*c["bottom_flange_thickness_m"])*1e6
    rows=[]
    for share,fpo,avs in product((.35,.45,.55),(1000.,1200.,1400.),(.4,.7,1.0,1.4)):
        dv,loads=section_loads(share)
        best=None
        invalid=0
        for mu,vu,name,start in loads:
            s=sectional_shear(mu,vu,dv,150.,45.,2400.,fpo,avs,.5*bare_area_mm2)
            if "DCR" not in s:
                invalid+=1
                continue
            if best is None or s["DCR"]>best[0]["DCR"]:
                best=(s,mu,vu,name,start)
        if best is None:
            rows.append(dict(share=share,fpo_trial_MPa=fpo,Av_per_s_mm2_mm=avs,status="no_valid_sample",
                Mu_kNm=None,Vu_kN=None,eps_used=None,beta=None,theta_deg=None,phi_Vn_kN=None,DCR=None,
                vehicle=None,start_m=None,invalid_samples=invalid))
        else:
            s,mu,vu,name,start=best
            rows.append(dict(share=share,fpo_trial_MPa=fpo,Av_per_s_mm2_mm=avs,status=s["status"],
                Mu_kNm=mu,Vu_kN=vu,eps_used=s["eps_used"],beta=s["beta"],theta_deg=s["theta_deg"],
                phi_Vn_kN=s["phi_Vn_kN"],DCR=s["DCR"],vehicle=name,start_m=start,invalid_samples=invalid))
    write("shear_sensitivity.csv",rows)


def layout_resistance():
    c=load_case(1.6,3600.)
    mu=midspan_mu(25.,1.6,3600.)
    rows=[]
    for n in (17,18,19,20):
        layout=trial_layout(n)
        if layout is None: continue
        # Flange top is 250 mm above girder bottom.
        d=200.+1600.-250.+layout["centroid_from_top"]
        area=140.*n
        fpt=3600.*1000/area
        s=flexural_compatibility(area,d,1500.,200.,35.,.8*fpt,1860.,.0002)
        rows.append(dict(strands=n,area_mm2=area,d_mm=d,release_stress_MPa=fpt,
            effective_stress_MPa=.8*fpt,status=s["status"],failure_mode=s.get("failure_mode"),
            fps_MPa=s.get("fps_MPa"),phi_Mn_kNm=s.get("phi_Mn_kNm"),Mu_kNm=mu,
            DCR=mu/s["phi_Mn_kNm"] if "phi_Mn_kNm" in s else None))
    write("layout_resistance.csv",rows)


def sampling_check():
    c=load_case(1.6,3600.)
    dv=.9*(200.+1600.-170.)
    act=(.75*.2+.15*(1.6-.2-.25)+.75*.25)*1e6*.5
    rows=[]
    for subdivisions in (8,32,128):
        _,loads=section_loads(.45,subdivisions)
        valid=[]
        for mu,vu,name,start in loads:
            r=sectional_shear(mu,vu,dv,150.,45.,2400.,1200.,.7,act)
            if "DCR" in r: valid.append((r["DCR"],mu,vu,name,start))
        if valid:
            dcr,mu,vu,name,start=max(valid)
            rows.append(dict(subdivisions=subdivisions,samples=len(loads),invalid=len(loads)-len(valid),
                max_sampled_DCR=dcr,Mu_kNm=mu,Vu_kN=vu,vehicle=name,start_m=start))
    write("shear_sampling_check.csv",rows)


def material_sensitivity():
    mu=midspan_mu(25.,1.6,3600.)
    rows=[]
    for epspu,fy_fraction in product((.02,.035,.05),(.85,.90,.95)):
        s=flexural_compatibility(2400.,1630.,1500.,200.,35.,1200.,1860.,
            .0002,eps_pu=epspu,yield_fraction=fy_fraction)
        rows.append(dict(rupture_strain_trial=epspu,yield_fraction_trial=fy_fraction,
            status=s["status"],failure_mode=s.get("failure_mode"),
            fps_MPa=s.get("fps_MPa"),top_concrete_strain=s.get("top_concrete_strain"),
            phi_Mn_kNm=s.get("phi_Mn_kNm"),
            DCR=mu/s["phi_Mn_kNm"] if "phi_Mn_kNm" in s else None))
    write("material_law_sensitivity.csv",rows)


if __name__=="__main__":
    flexure_sweep()
    layout_sweep()
    shear_sweep()
    layout_resistance()
    sampling_check()
    material_sensitivity()
    print("R22 trial flexure, section layout and shear sensitivity outputs written.")
