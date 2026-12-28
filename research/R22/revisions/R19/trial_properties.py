"""Reproduce R15 concrete properties and derive trial grillage stiffnesses."""
import json,math
from pathlib import Path
from grillage import rectangle_j
ROOT=Path(__file__).resolve().parent
KSI_MPA=6.894757293168
KCF_KN_M3=4.4482216152605/.3048**3


def properties(rects):
    A=sum(b*(hi-lo) for b,lo,hi in rects)
    y=sum(b*(hi**2-lo**2)/2 for b,lo,hi in rects)/A
    I=sum(b*(hi**3-lo**3)/3 for b,lo,hi in rects)-A*y*y
    return A,y,I


def inputs(depth=None):
    c=json.loads((ROOT.parent/"R10/trial_inputs.json").read_text())
    o=json.loads((ROOT.parent/"R15/trial_inputs.json").read_text())
    wc=o["unit_weight_kN_m3"]/KCF_KN_M3
    def E(fc):
        return 120000*o["aggregate_factor_K1"]*wc**2*(fc/KSI_MPA)**.33*KSI_MPA*1000
    eg,es=E(c["girder_concrete_strength_MPa"]),E(c["slab_concrete_strength_MPa"])
    d,t,b=(c["girder_depth_m"] if depth is None else depth),c["top_flange_thickness_m"],c["bottom_flange_thickness_m"]
    wt,ww,wb=c["top_flange_width_m"],c["web_width_m"],c["bottom_flange_width_m"]
    rects=[(wt,0,t),(ww,t,d-b),(wb,d-b,d)]
    rects.append((es/eg*c["slab_trial_effective_width_m"],-c["slab_thickness_m"],0))
    _,_,I=properties(rects)
    J=rectangle_j(wt,t)+rectangle_j(ww,d-t-b)+rectangle_j(wb,b)
    nu=.2  # trial Poisson ratio
    return dict(ei_g=eg*I,gj_g=eg/(2*(1+nu))*J,e_s=es,g_s=es/(2*(1+nu)),
                slab_t=c["slab_thickness_m"],eg=eg,es=es,composite_I=I,approx_girder_J=J,nu=nu)
