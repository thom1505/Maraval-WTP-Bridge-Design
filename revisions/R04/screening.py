import csv, math
from pathlib import Path
out=Path(__file__).parent
A=13.1076; L=7330; S=590.41/L
print('Kirpich minutes:',0.01947*L**.77*S**-.385)
def capacity(b,y,n=.035,s=.005):
    a=b*y
    return a*(a/(b+2*y))**(2/3)*math.sqrt(s)/n
def depth(b,q):
    lo,hi=0.,100.
    for _ in range(80):
        m=(lo+hi)/2
        if capacity(b,m)<q: lo=m
        else: hi=m
    return (lo+hi)/2
with (out/'hydraulic_scenarios.csv').open('w',newline='') as f:
    writer=csv.writer(f); writer.writerow(['intensity_mm_h','runoff_coefficient','uplift_fraction','discharge_m3_s','width_m','normal_depth_m','velocity_m_s','soffit_above_bed_m','deck_above_bed_m'])
    for i in [50,75,100,125,150,200]:
        for c in [.4,.6,.8]:
            for uplift in [0,.2,.4]:
                q=.278*c*i*A*(1+uplift)
                for b in [15,20,25,30]:
                    y=depth(b,q); writer.writerow([i,c,uplift,round(q,3),b,round(y,3),round(q/(b*y),3),round(y+1,3),round(y+2.4,3)])
print('Generated 216 hypothetical scenarios')
