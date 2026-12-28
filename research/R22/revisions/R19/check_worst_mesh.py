"""Refine the governing baseline case found at 24 elements for each span."""
import csv
from run_distribution import ROOT,model,envelope,write,SPANS


def main():
    with (ROOT/"distribution_results.csv").open() as f:
        data=list(csv.DictReader(f))
    out=[]
    for L in SPANS:
        r=max((v for v in data if float(v["span_m"])==L),key=lambda v:float(v["equivalent_share"]))
        t,j,center=map(float,(r["transverse_factor"],r["torsion_factor"],r["lane_center_m"]))
        g=int(r["girder_number"])-1
        first=float(r["midspan_moment_kNm"])
        for n in (24,48,96):
            m=model(L,n,t,j)
            moments,totals,starts,names,gmax=envelope(m,m.adjoints(),center)
            v=float(moments[g])
            out.append(dict(span_m=L,girder=g+1,lane_center_m=center,transverse_factor=t,
                torsion_factor=j,elements=n,moment_kNm=v,equivalent_share=v/gmax,
                relative_difference_from_24=abs(v-first)/abs(first)))
    write("worst_mesh.csv",out)
    print("Largest relative change from 24 to 96 elements:",
          max(r["relative_difference_from_24"] for r in out if r["elements"]==96))


if __name__=="__main__":
    main()
