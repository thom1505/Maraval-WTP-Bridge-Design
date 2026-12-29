"""Illustrative flexural steel demand from sampled factored slab moments.

No bar schedule or code compliance is established.
"""
import csv
import math
from pathlib import Path

HERE=Path(__file__).resolve().parent
# Trial assumptions, including identical cover on both faces.
H=200.
COVER=50.
BAR_DIAMETER=16.
FC=35.
FY=420.
ES=200000.
PHI=.9
BETA1=.8
EPS_C=.003
B=1000.


def flexural_steel(mu_kNm_per_m, h=H, cover=COVER, diameter=BAR_DIAMETER,
                   fc=FC, fy=FY, es=ES, phi=PHI, beta=BETA1):
    vals=(mu_kNm_per_m,h,cover,diameter,fc,fy,es,phi,beta)
    if any(not math.isfinite(v) for v in vals) or mu_kNm_per_m<0 or min(vals[1:])<=0:
        raise ValueError("Invalid trial flexural inputs")
    if phi>1 or beta>1:
        raise ValueError("Invalid trial stress block factors")
    d=h-cover-diameter/2
    if d<=0:
        raise ValueError("Invalid effective depth")
    # Mu = phi * 0.85 fc b a (d - a/2), smaller root.
    disc=d*d-2*mu_kNm_per_m*1e6/(phi*.85*fc*B)
    if disc<0:
        raise ValueError("No real singly reinforced stress-block solution")
    # Stable form of d - sqrt(disc).
    a=(d*d-disc)/(d+math.sqrt(disc))
    c=a/beta
    if c>=d:
        raise ValueError("Tension-steel assumption fails")
    strain=math.inf if c==0 else EPS_C*(d-c)/c
    if strain<fy/es:
        raise ValueError("Yield assumption fails")
    return dict(effective_depth_mm=d,block_depth_mm=a,
                required_As_mm2_per_m=.85*fc*B*a/fy,
                steel_strain=strain)


def main():
    with (HERE/"bending_summary.csv").open(newline="") as f:
        rows=list(csv.DictReader(f))
    out=[]
    for r in rows:
        for face,key in (("bottom","positive_kNm_per_m"),("top","negative_kNm_per_m")):
            mu=abs(float(r[key]))
            out.append(dict(strip_width_m=float(r["strip_width_m"]),tension_face=face,
                sampled_Mu_kNm_per_m=mu,**flexural_steel(mu)))
    with (HERE/"steel_sensitivity.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    for r in out:
        print(f"{r['strip_width_m']:g} m / {r['tension_face']}: "
              f"{r['required_As_mm2_per_m']:.1f} mm²/m")


if __name__=="__main__":
    main()
