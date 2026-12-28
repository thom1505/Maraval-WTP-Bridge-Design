"""Trial pretension transfer/profile sensitivity for simply supported girders.

Compression positive. x and y in metres, forces kN, stresses MPa. This is a
one-dimensional elastic study. It cannot check transfer-zone splitting or design.
"""
import json,sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
for rev in ("R09","R10","R13","R14","R15","R16"):
    sys.path.insert(0,str(ROOT.parent/rev))
from concrete_strength_screen import material_case
from girder_screen import sections
from tension_screen import screen

SPANS=(15.,20.,25.,30.)
DEPTHS=(1.2,1.4,1.6,1.8)
FORCES=(2400.,2800.,3200.,3600.,4000.)
TRANSFER_LENGTHS=(.6,.9,1.2,1.5)
PROFILES=(("straight",0.),)+tuple((shape,rise) for shape in
    ("linear","parabolic","harped") for rise in (.1,.2,.3))
DEBOND=((0.,0.),(.25,.5),(.25,1.),(.5,.5),(.5,1.))
GROUP_OFFSET=.08
TRIAL_COVER=.05


def ramp(x,L,debond,length):
    if L<=0 or debond<0 or length<=0 or 2*(debond+length)>L:
        raise ValueError("Invalid symmetric transfer zone")
    x=np.asarray(x,dtype=float)
    if np.any(x<0) or np.any(x>L):
        raise ValueError("Position outside beam")
    return np.clip(np.minimum((x-debond)/length,(L-x-debond)/length),0.,1.)


def rise_shape(x,L,shape):
    distance=np.minimum(np.asarray(x),L-np.asarray(x))
    s=np.clip(1-2*distance/L,0.,1.)
    if shape=="straight":return np.zeros_like(s)
    if shape=="linear":return s
    if shape=="parabolic":return s*s
    if shape=="harped":return np.maximum(0.,1-4*distance/L)
    raise ValueError("Unknown profile")


def groups(x,L,depth,force,shape,rise,lt,fraction,debond):
    """Yield developed horizontal force and vertical centroid from girder top."""
    if not 0<=fraction<1 or force<=0 or rise<0:
        raise ValueError("Invalid strand group")
    x=np.asarray(x,dtype=float)
    base=depth-.17-rise*rise_shape(x,L,shape)
    upper_y=base-fraction*GROUP_OFFSET
    yield (1-fraction)*force*ramp(x,L,0.,lt),upper_y
    if fraction:
        lower_y=base+(1-fraction)*GROUP_OFFSET
        yield fraction*force*ramp(x,L,debond,lt),lower_y


def centroid_clearance(y,c,cover=TRIAL_COVER):
    """Conservative point-centroid check only, not strand layout or code cover."""
    d=c["girder_depth_m"];t=c["top_flange_thickness_m"];b=c["bottom_flange_thickness_m"]
    def width(v):
        return np.where(v<t,c["top_flange_width_m"],
               np.where(v>d-b,c["bottom_flange_width_m"],c["web_width_m"]))
    y=np.asarray(y)
    return bool(np.all((y>=cover)&(y<=d-cover)&
        (np.minimum.reduce([width(y-cover),width(y),width(y+cover)])>=2*cover)))


# Cubic interpolation at four local points is exact for the assumed profiles,
# linear transfer ramps and uniform gravity loads on each interval.
_T=np.array([0.,1/3,2/3,1.])
_VINV=np.linalg.inv(np.vander(_T,4,increasing=True))


def stage_stresses(x,L,c,shape,rise,lt,fraction,debond):
    bare,_=sections(c)
    A,ybar,I=bare
    gs=list(groups(x,L,c["girder_depth_m"],c["trial_transfer_prestress_kN"],
                   shape,rise,lt,fraction,debond))
    force=sum(p for p,y in gs)
    pe=sum(p*(y-ybar) for p,y in gs)
    x=np.asarray(x)
    mg=x*(L-x)/2
    values=[]
    for stage,w in (("transfer",c["girder_self_weight_kN_per_m"]),
                    ("wet",c["girder_self_weight_kN_per_m"]+c["wet_slab_kN_per_m"])):
        for fibre,y in (("top",0.),("bottom",c["girder_depth_m"])):
            values.append((stage,fibre,(force/A+(pe-w*mg)*(y-ybar)/I)/1000))
    return values,gs


def polynomial_extrema(coeff):
    """Return minimum, its local coordinate, and maximum for each cubic."""
    c0,c1,c2,c3=coeff
    a,b,d=3*c3,2*c2,c1
    scale=np.maximum(1.,np.max(np.abs(coeff),axis=0))
    eps=1e-11*scale
    quad=np.abs(a)>eps
    linear=(~quad)&(np.abs(b)>eps)
    disc=b*b-4*a*d
    root=np.sqrt(np.maximum(0.,disc))
    safe_a=np.where(quad,2*a,1.)
    r1=np.where(quad,(-b+root)/safe_a,np.where(linear,-d/np.where(linear,b,1.),-1.))
    r2=np.where(quad,(-b-root)/safe_a,-1.)
    valid1=((quad&(disc>=0))|linear)&(r1>0)&(r1<1)
    valid2=quad&(disc>=0)&(r2>0)&(r2<1)
    ts=np.stack([np.zeros_like(c0),np.ones_like(c0),
                 np.where(valid1,r1,0.),np.where(valid2,r2,0.)])
    v=((c3[None,:]*ts+c2[None,:])*ts+c1[None,:])*ts+c0[None,:]
    ix=v.argmin(axis=0)
    return v[ix,np.arange(len(c0))],ts[ix,np.arange(len(c0))],v.max(axis=0)


def stage_screen(L,c,shape,rise,lt,fraction,debond,step=.05):
    if step<=0:raise ValueError("Positive clearance sampling step required")
    # Symmetry restricts the study to the first half of the beam.
    knots=np.unique(np.clip([0.,lt,debond,debond+lt,L/4,L/2],0,L/2))
    lo,hi=knots[:-1],knots[1:]
    xx=lo[:,None]+(hi-lo)[:,None]*_T[None,:]
    values,_=stage_stresses(xx.ravel(),L,c,shape,rise,lt,fraction,debond)
    candidates=[]
    comp=-np.inf
    for stage,fibre,v in values:
        coeff=_VINV@v.reshape(-1,4).T
        low,t,high=polynomial_extrema(coeff)
        ix=int(low.argmin())
        candidates.append((max(0.,-float(low[ix])),float(lo[ix]+t[ix]*(hi[ix]-lo[ix])),stage,fibre))
        comp=max(comp,float(high.max()))
    tension=max(candidates,key=lambda a:a[0])
    # Clearance is only a sampled centroid check, not strand detailing.
    xc=np.unique(np.concatenate((np.linspace(0,L/2,int(np.ceil(L/2/step))+1),knots)))
    gs=list(groups(xc,L,c["girder_depth_m"],c["trial_transfer_prestress_kN"],
                   shape,rise,lt,fraction,debond))
    cover_ok=all(centroid_clearance(y,c) for p,y in gs)
    return dict(transfer_wet_tension_MPa=tension[0],tension_x_m=tension[1],
                tension_stage=tension[2],tension_fibre=tension[3],
                transfer_wet_compression_MPa=comp,centroid_clearance_screen=cover_ok)


def service_screen(L,c,share):
    r=screen(L,.5,share,c)
    tension=max(0.,r["service_III_top_tension_MPa"],r["service_III_bottom_tension_MPa"],
        -r["permanent_top_compression_MPa"],-r["permanent_bottom_compression_MPa"])
    permanent=max(r[f"permanent_{f}_compression_MPa"] for f in ("top","bottom"))
    service=max(r[f"service_I_{f}_compression_MPa"] for f in ("top","bottom"))
    return tension,permanent,service


def evaluate(L,c,share,shape,rise,lt,fraction,debond,step=.05):
    stage=stage_screen(L,c,shape,rise,lt,fraction,debond,step)
    tension,perm,service=service_screen(L,c,share)
    ratio=max(stage["transfer_wet_compression_MPa"]/(.6*c["girder_transfer_strength_MPa"]),
        perm/(.45*c["girder_concrete_strength_MPa"]),service/(.6*c["girder_concrete_strength_MPa"]))
    return dict(**stage,midspan_service_tension_MPa=tension,compression_ratio=ratio,
        zero_transfer_wet_tension=stage["transfer_wet_tension_MPa"]<=1e-7,
        zero_midspan_service_tension=tension<=1e-7,
        compression_target=ratio<=1+1e-7)


def load_case(depth,force):
    raw=json.loads((ROOT.parent/"R10/trial_inputs.json").read_text())
    opts=json.loads((ROOT.parent/"R15/trial_inputs.json").read_text())
    c=dict(raw,girder_depth_m=depth,strand_centroid_from_girder_top_m=depth-.17,
        trial_transfer_prestress_kN=force,trial_effective_prestress_kN=.8*force)
    return material_case(c,opts)[0]


if __name__=="__main__":
    from run_sweep import main
    main()
