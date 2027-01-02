"""Exploratory loss-formulation sensitivity. Uses ideal rectangular sections.
Run after compare_r58f.py. This is not a replication of the HEC-RAS solver.
"""
import csv, math, sys
from pathlib import Path

G, Q, N = 9.81, 108.694, 0.035
BOUNDARY = 1.7286326453921501

def hydraulic(y, b):
    area = b*y
    v = Q/area
    radius = area/(b+2*y)
    k = area*radius**(2/3)/N
    return v*v/(2*G), (Q/k)**2, k

def solve(rows, friction, transition):
    depths = [0.0]*len(rows)
    stages = [0.0]*len(rows)
    stages[-1] = BOUNDARY
    for i in range(len(rows)-2, -1, -1):
        u, d = rows[i], rows[i+1]
        bu, bd = float(u["width_m"]), float(d["width_m"])
        zu, zd = float(u["bed_relative_m"]), float(d["bed_relative_m"])
        dx = float(d["distance_from_upstream_m"])-float(u["distance_from_upstream_m"])
        hd, sd, kd = hydraulic(stages[i+1]-zd, bd)
        def residual(y):
            hu, su, ku = hydraulic(y, bu)
            hf = dx*((su+sd)/2 if friction == "arithmetic_slope" else (2*Q/(ku+kd))**2)
            c = ((0.3 if bd<bu else 0.5 if bd>bu else 0.0) if transition=="width_change"
                 else (0.3 if hd>hu else 0.5))
            return zu+y+hu-stages[i+1]-hd-hf-c*abs(hd-hu)
        lo = (Q**2/(G*bu**2))**(1/3)*(1+1e-7)
        hi = max(30.0, (stages[i+1]-zd)*5, lo*5)
        if residual(lo)*residual(hi)>0: raise ValueError("Root not bracketed")
        for _ in range(100):
            mid=(lo+hi)/2
            if residual(lo)*residual(mid)<=0: hi=mid
            else: lo=mid
        stages[i]=zu+(lo+hi)/2
    return stages

def main():
    path=Path(sys.argv[1])
    with path.open(newline="",encoding="utf-8") as f: allrows=list(csv.DictReader(f))
    out=[]
    for case in ["B01","B02"]:
        rows=sorted((r for r in allrows if r["case_id"]==case),
                    key=lambda r:float(r["distance_from_upstream_m"]))
        if len(rows)!=121: raise ValueError("Expected 121 sections")
        for friction in ("arithmetic_slope","average_conveyance"):
            for trans in ("width_change","velocity_head"):
                ws=solve(rows,friction,trans)
                hec=[float(r["hecras_ws_m"]) for r in rows]
                py=[float(r["python_ws_m"]) for r in rows]
                err=[a-b for a,b in zip(ws,hec)]
                out.append({"case_id":case,"friction":friction,"transition":trans,
                            "rmse_vs_hecras_m":math.sqrt(sum(e*e for e in err)/len(err)),
                            "max_abs_vs_hecras_m":max(map(abs,err)),
                            "max_abs_vs_r58c_python_m":max(abs(a-b) for a,b in zip(ws,py))})
    with path.with_name("sensitivity_metrics.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
    for row in out: print(row)

if __name__=="__main__": main()
