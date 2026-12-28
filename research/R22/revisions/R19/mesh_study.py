"""Mesh sensitivity for two selected trial cases per span."""
import numpy as np
from run_distribution import model,envelope,write,SPANS


def main():
    rows=[]
    for L in SPANS:
        for t,j,center in ((.5,.5,2.1),(.25,.1,2.1)):
            last=None
            for n in (12,24,48,96):
                m=model(L,n,t,j)
                moments,totals,starts,names,gmax=envelope(m,m.adjoints(),center)
                # Exterior girder nearest positive lane centre.
                value=float(moments[4])
                rows.append(dict(span_m=L,transverse_factor=t,torsion_factor=j,lane_center_m=center,
                    elements=n,girder_5_moment_kNm=value,global_envelope_kNm=gmax,
                    relative_change_from_previous="" if last is None else abs(value-last)/abs(value)))
                last=value
    write("mesh_study.csv",rows)
    print("Wrote",len(rows),"mesh checks")


if __name__=="__main__":
    main()
