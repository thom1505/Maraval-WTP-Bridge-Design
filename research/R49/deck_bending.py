"""Conditional transverse deck bending on the R48 continuous beam."""
import csv
import importlib.util
from pathlib import Path

HERE=Path(__file__).resolve().parent
p=HERE.parent/"R48"/"transverse_screen.py"
spec=importlib.util.spec_from_file_location("r48",p)
r48=importlib.util.module_from_spec(spec)
spec.loader.exec_module(r48)

HALF=r48.DECK_WIDTH/2
KIP=4.4482216152605
WHEEL=16*KIP
IM=.33
MP=1.2
SLAB=24*.20                  # kN/m², trial R32 slab
SURFACING=2.07/1.2           # kN/m², trial R32 interior strip
STRIP_WIDTHS=(1.,1.5,2.)     # trial longitudinal distribution widths, m


def moment(t,x):
    """Sagging moment at transverse cut t for a downward unit load at x."""
    if not -HALF<=t<=HALF:
        raise ValueError("Cut outside deck")
    return sum(r*(t-s) for s,r in zip(r48.SUPPORTS,r48.reactions(x)) if s<t)-max(0.,t-x)


def uniform_integral(t):
    """Integral of the unit-load moment over the full deck, m²."""
    cuts=sorted({-HALF,HALF,t,*r48.SUPPORTS})
    result=0.
    for a,b in zip(cuts,cuts[1:]):
        mid,half=(a+b)/2,(b-a)/2
        result+=half*(moment(t,mid-half/3**.5)+moment(t,mid+half/3**.5))
    return result


def wheel_effect(t,center):
    h=r48.WHEEL_SPACING/2
    return moment(t,center-h)+moment(t,center+h)


def section(t):
    limit=HALF-r48.EDGE_SETBACK-r48.WHEEL_SPACING/2
    knots=[x+d for x in (*r48.SUPPORTS,t)
           for d in (-r48.WHEEL_SPACING/2,r48.WHEEL_SPACING/2)]
    low,high=r48.extrema(lambda c:(wheel_effect(t,c),),0,-limit,limit,knots,3)
    integral=uniform_integral(t)
    return dict(t=t,dead_integral=integral,live_low=low,live_high=high)


def demand(section,width):
    if width<=0:
        raise ValueError("Positive longitudinal strip width required")
    dead=1.25*SLAB*section["dead_integral"]+1.5*SURFACING*section["dead_integral"]
    factor=1.75*(1+IM)*MP*WHEEL/width
    low,clow=section["live_low"]
    high,chigh=section["live_high"]
    return dict(station_m=section["t"],strip_width_m=width,
        factored_dead_kNm_per_m=dead,
        lower_kNm_per_m=dead+factor*min(0.,low),
        upper_kNm_per_m=dead+factor*max(0.,high),
        wheel_center_for_lower_m=clow,wheel_center_for_upper_m=chigh)


def calculate():
    sections=[section(round(-HALF+2*HALF*i/330,10)) for i in range(331)]
    return [demand(s,w) for w in STRIP_WIDTHS for s in sections]


def reference_sections():
    # Historic FHWA interior negative-moment offset, capped at 15 inches.
    offset=min(.75/3,15*.0254)
    web_half=.15/2
    return [("left bay midpoint",-.6),("right bay midpoint",.6),
            ("left outer girder, inward", -1.2+offset),
            ("centre girder, left", -offset),("centre girder, right",offset),
            ("right outer girder, inward",1.2-offset),
            ("left exterior web face",-1.2-web_half),
            ("right exterior web face",1.2+web_half)]


def main():
    rows=calculate()
    with (HERE/"bending_envelopes.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    summary=[]
    for width in STRIP_WIDTHS:
        group=[r for r in rows if r["strip_width_m"]==width]
        pos=max(group,key=lambda r:r["upper_kNm_per_m"])
        neg=min(group,key=lambda r:r["lower_kNm_per_m"])
        summary.append(dict(strip_width_m=width,positive_kNm_per_m=pos["upper_kNm_per_m"],
            positive_station_m=pos["station_m"],negative_kNm_per_m=neg["lower_kNm_per_m"],
            negative_station_m=neg["station_m"]))
    with (HERE/"bending_summary.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(summary[0]))
        w.writeheader()
        w.writerows(summary)
    checks=[dict(section_name=name,**demand(section(t),1.5)) for name,t in reference_sections()]
    with (HERE/"reference_sections.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(checks[0]))
        w.writeheader()
        w.writerows(checks)
    for r in summary:
        print(f"{r['strip_width_m']:g} m: {r['positive_kNm_per_m']:.2f} / "
              f"{r['negative_kNm_per_m']:.2f} kN m/m")


if __name__=="__main__":
    main()
