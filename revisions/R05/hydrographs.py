"""Exploratory triangular unit hydrograph, not a calibrated design flood."""
import csv, math
from pathlib import Path
AREA=13.1076
TC=0.01947*7330**0.77*(590.41/7330)**(-0.385)
CNS={'lower':78.12698739662486,'reference':81.00747657847356,'upper':85.37813177088101}
def runoff(p,cn):
    s=25400/cn-254
    return max(p-.2*s,0)**2/(p+.8*s) if p>0 else 0

def main():
    rows=[]; series=[]; dt=60
    for name,cn in CNS.items():
      for p in (100,150,200,250):
       for duration in (60,120,360):
        # Uniform rainfall, incremental cumulative CN losses, 1 minute blocks.
        excess=[runoff(p*(i+1)/duration,cn)-runoff(p*i/duration,cn) for i in range(duration)]
        tp=(.5+.6*TC)*60
        tb=2.67*tp
        uh=[max(0,min(t/tp,(tb-t)/(tb-tp))) for t in range(0,math.ceil(tb/dt)*dt+dt,dt)]
        norm=sum(uh)*dt
        uh=[v*AREA*1000/norm for v in uh]
        q=[0.]*(duration+len(uh)-1)
        for i,e in enumerate(excess):
         for j,u in enumerate(uh): q[i+j]+=e*u
        volume=sum(q)*dt; expected=runoff(p,cn)*AREA*1000
        assert math.isclose(volume,expected,rel_tol=1e-10)
        key=f'{name}_{p}mm_{duration}min'
        rows.append([key,cn,p,duration,TC,runoff(p,cn),max(q),q.index(max(q)),volume,expected])
        series.extend([key,i,v] for i,v in enumerate(q))
    for file,header,data in [('summary.csv',['scenario','cn','rain_mm','duration_min','tc_min','runoff_mm','peak_m3_s','peak_min','volume_m3','expected_m3'],rows),('hydrographs.csv',['scenario','minute','direct_runoff_m3_s'],series)]:
      with (Path(__file__).parent/file).open('w',newline='') as f:
       w=csv.writer(f);w.writerow(header);w.writerows(data)
    print(f'{len(rows)} scenarios; volume checks passed; Tc={TC:.3f} min')
if __name__=='__main__':main()
