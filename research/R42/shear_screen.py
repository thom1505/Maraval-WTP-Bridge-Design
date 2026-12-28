"""Conditional sectional shear sensitivity. SI units, no code compliance claim."""
import csv
import math
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "R32" / "trial_screen.csv"


def sectional_screen(vu, fc, bv, dv, av, fy, spacing, theta, phi):
    """Vertical stirrups; zero concrete and vertical prestress credit.

    Units kN, MPa and mm. Theta is an imposed sensitivity input, not an MCFT
    solution. The result is not a design resistance or reinforcement schedule.
    """
    values=(vu,fc,bv,dv,av,fy,spacing,theta,phi)
    if not all(isinstance(v,(int,float)) and not isinstance(v,bool) and
               math.isfinite(v) and v>0 for v in values):
        raise ValueError("Positive finite inputs required")
    if theta>=90 or phi>1:
        raise ValueError("Require 0 < theta < 90 and 0 < phi <= 1")
    cot=1/math.tan(math.radians(theta))
    vs=av*fy*dv*cot/spacing/1000
    cap=.25*fc*bv*dv/1000
    nominal=min(vs,cap)
    required_spacing=av*fy*dv*cot*phi/(1000*vu)
    return dict(cot_theta=cot, Vs_kN=vs, nominal_cap_kN=cap,
                factored_screen_kN=phi*nominal, demand_ratio=vu/(phi*nominal),
                max_spacing_zero_Vc_mm=required_spacing,
                demand_above_factored_cap=vu>phi*cap)


def calculate():
    with SOURCE.open(newline="",encoding="utf-8-sig") as f:
        source=list(csv.DictReader(f))
    if len(source)!=9:
        raise ValueError("Expected nine R32 trial cases")
    rows=[]
    av=2*math.pi*12**2/4
    # All section, steel and angle values are unverified trial assumptions.
    # d_e = 1230 mm and total h = 1400 mm in the R32 trial section.
    dv=max(.9*1230,.72*1400)
    for r,theta,spacing in product(source,(30.,35.,40.,45.),(150.,200.,250.,300.)):
        vu=float(r["trial_support_Vu_kN"])
        s=sectional_screen(vu,45.,150.,dv,av,420.,spacing,theta,.9)
        rows.append(dict(span_m=float(r["span_m"]),assumed_live_share=float(r["assumed_live_share"]),
            support_reaction_proxy_kN=vu,trial_fc_MPa=45.,trial_web_mm=150.,
            trial_dv_mm=dv,trial_Av_mm2=av,trial_fy_MPa=420.,trial_phi=.9,
            assumed_theta_deg=theta,trial_spacing_mm=spacing,**s))
    return rows


def main():
    rows=calculate()
    with (HERE/"shear_sensitivity.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader();w.writerows(rows)
    print(f"Wrote {len(rows)} conditional shear comparisons. No construction design is established.")


if __name__=="__main__":
    main()
