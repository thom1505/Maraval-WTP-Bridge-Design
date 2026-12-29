"""Idealized continuous transverse deck on three rigid vertical supports.

Trial screening only. The independent placement maxima give an upper bound
within this model, not a bound on actual bridge response.
"""
import csv
import importlib.util
import math
from pathlib import Path

HERE=Path(__file__).resolve().parent
RESEARCH=HERE.parent
S=1.2
DECK_WIDTH=3.3
WHEEL_SPACING=6*.3048
LANE_WIDTH=10*.3048
EDGE_SETBACK=.3048  # assumed from physical deck edge, curb geometry unknown
SUPPORTS=(-S,0.,S)


def reactions(x):
    """Reaction fractions for a unit transverse point load at x.

    Uniform EI continuous beam, rigid bilateral supports at -S, 0, +S.
    The middle reaction is the force-method redundant.
    """
    if not math.isfinite(x) or abs(x)>DECK_WIDTH/2+1e-10:
        raise ValueError("Load outside trial deck")
    if x < -S:
        middle=3*(x+S)/(2*S)
    elif x > S:
        middle=3*(S-x)/(2*S)
    else:
        a=S-abs(x)
        length=2*S
        middle=a*(3*length**2-4*a*a)/length**3
    return ((S-x)/(2*S)-middle/2,middle,(x+S)/(2*S)-middle/2)


def lane_reactions(center):
    left,right=center-LANE_WIDTH/2,center+LANE_WIDTH/2
    if left < -DECK_WIDTH/2-1e-10 or right > DECK_WIDTH/2+1e-10:
        raise ValueError("Lane outside deck")
    knots=sorted({left,right,*(x for x in SUPPORTS if left<x<right)})
    total=[0.,0.,0.]
    # Two-point Gauss integration is exact for the cubic influence functions.
    for a,b in zip(knots,knots[1:]):
        mid=(a+b)/2
        half=(b-a)/2
        for x in (mid-half/math.sqrt(3),mid+half/math.sqrt(3)):
            for i,r in enumerate(reactions(x)):
                total[i]+=half*r/LANE_WIDTH
    return tuple(total)


def wheel_reactions(center):
    a=reactions(center-WHEEL_SPACING/2)
    b=reactions(center+WHEEL_SPACING/2)
    return tuple((x+y)/2 for x,y in zip(a,b))


def polynomial_value(c,x):
    value=0.
    for v in reversed(c):
        value=value*x+v
    return value


def derivative(c):
    return [i*c[i] for i in range(1,len(c))]


def interpolate_polynomial(values):
    """Coefficients on [0,1] from equally spaced values."""
    n=len(values)-1
    result=[0.]*(n+1)
    for i,y in enumerate(values):
        xi=i/n
        poly=[1.]
        for j in range(n+1):
            if i==j:
                continue
            xj=j/n
            nxt=[0.]*(len(poly)+1)
            for k,c in enumerate(poly):
                nxt[k]+=-xj*c/(xi-xj)
                nxt[k+1]+=c/(xi-xj)
            poly=nxt
        for k,c in enumerate(poly):
            result[k]+=y*c
    return result


def roots_unit(c):
    """Real polynomial roots on [0,1], using derivative partitions."""
    scale=max((abs(v) for v in c),default=0.)
    if scale==0:
        return []
    c=[v/scale for v in c]
    while len(c)>1 and abs(c[-1])<1e-11:
        c.pop()
    if len(c)<=1:
        return []
    cuts=sorted({0.,1.,*roots_unit(derivative(c))})
    roots=[x for x in cuts if abs(polynomial_value(c,x))<1e-10]
    for a,b in zip(cuts,cuts[1:]):
        fa,fb=polynomial_value(c,a),polynomial_value(c,b)
        if fa*fb>=0:
            continue
        for _ in range(60):
            m=(a+b)/2
            fm=polynomial_value(c,m)
            if fa*fm<=0:
                b=m
            else:
                a,fa=m,fm
        roots.append((a+b)/2)
    return sorted(set(roots))


def extrema(function,index,lo,hi,knots,degree):
    cuts=sorted({lo,hi,*(v for v in knots if lo<v<hi)})
    candidates=[]
    for a,b in zip(cuts,cuts[1:]):
        values=[function(a+(b-a)*i/degree)[index] for i in range(degree+1)]
        coeff=interpolate_polynomial(values)
        for t in [0.,1.,*roots_unit(derivative(coeff))]:
            x=a+(b-a)*t
            candidates.append((function(x)[index],x))
    return min(candidates),max(candidates)


def placements():
    wheel_limit=DECK_WIDTH/2-EDGE_SETBACK-WHEEL_SPACING/2
    lane_limit=(DECK_WIDTH-LANE_WIDTH)/2
    if min(wheel_limit,lane_limit)<=0:
        raise ValueError("Trial load does not fit the deck")
    wheel_knots=[x+d for x in SUPPORTS for d in (-WHEEL_SPACING/2,WHEEL_SPACING/2)]
    lane_knots=[x+d for x in SUPPORTS for d in (-LANE_WIDTH/2,LANE_WIDTH/2)]
    return [(extrema(wheel_reactions,i,-wheel_limit,wheel_limit,wheel_knots,3),
             extrema(lane_reactions,i,-lane_limit,lane_limit,lane_knots,4))
            for i in range(3)]


def load_r09():
    p=RESEARCH/"R22"/"revisions"/"R09"/"hl93_screen.py"
    spec=importlib.util.spec_from_file_location("r09",p)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def illustrative_mu(span,live):
    # R32 interior-girder permanent loads and trial Strength I factors.
    return 1.25*(11.25+5.76+2.)*span**2/8+1.5*2.07*span**2/8+1.75*live


def calculate():
    r09=load_r09()
    with (RESEARCH/"R41"/"lrfd_trial_checks.csv").open(newline="") as f:
        resistance={float(r["span_m"]):float(r["phi_Mn_kNm"]) for r in csv.DictReader(f)}
    dist=placements()
    rows=[]
    for span in (15.,20.,25.):
        live=r09.envelope_at(span,span/2,"moment")
        global_live=live["live_with_IM_and_MP"]
        for i,((wmin,wmax),(lmin,lmax)) in enumerate(dist):
            bound=r09.MP*((1+r09.IM)*wmax[0]*live["axle_static"]+lmax[0]*live["lane"])
            # R32 interior-girder dead loads, used here for every girder as a comparator.
            mu=illustrative_mu(span,bound)
            rows.append(dict(span_m=span,girder=("left","centre","right")[i],
                wheel_share_min=wmin[0],wheel_share_max=wmax[0],wheel_center_at_max_m=wmax[1],
                lane_share_min=lmin[0],lane_share_max=lmax[0],lane_center_at_max_m=lmax[1],
                global_live_kNm=global_live,independent_max_live_bound_kNm=bound,
                equivalent_live_share_bound=bound/global_live,
                illustrative_Mu_kNm=mu,historical_phi_Mn_kNm=resistance[span],
                illustrative_ratio=mu/resistance[span]))
    return rows


def main():
    rows=calculate()
    with (HERE/"transverse_results.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(f"{r['span_m']:g} m {r['girder']}: share bound {r['equivalent_live_share_bound']:.3f}, "
              f"trial ratio {r['illustrative_ratio']:.3f}")


if __name__=="__main__":
    main()
