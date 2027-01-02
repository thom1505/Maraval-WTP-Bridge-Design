"""Independent numerical checks of critical-energy minimization and width roots."""
from geometry_experiment import ecrit,threshold,area,top,G
from scipy.optimize import minimize_scalar
import numpy as np
def main():
 for q in (30.,100.,250.):
  for b in (5.,15.,30.,60.):
   prev=float('inf')
   for z in (0.,.5,.75,1.,2.,3.):
    ec=ecrit(q,b,z)
    opt=minimize_scalar(lambda y:y+q*q/(2*G*area(y,b,z)**2),
                        bounds=(1e-4,100),method='bounded',options={'xatol':1e-10})
    assert opt.success and abs(opt.fun-ec)<1e-8
    assert ec<prev
    prev=ec
 for q,E in ((50.,2.),(100.,3.),(250.,5.)):
  for z in (0.,.75,2.,3.):
   b=threshold(q,E,z)
   if b>0: assert abs(ecrit(q,b,z)-E)<1e-8
 print('Critical-energy minimization, monotonicity and threshold checks passed.')
if __name__=='__main__':main()
