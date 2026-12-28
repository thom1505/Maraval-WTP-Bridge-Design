import unittest
import math
from resistance_screen import (flexure,load_case,sections,integrate_prestress,
    shear_influence,shear_live,live_deflection_ei,uniform_delta,point_midspan,displacement)

class TestScreen(unittest.TestCase):
    def test_flexure(self):
        c=load_case(1.6,3600)
        a,m,p=flexure(c,1.6,1600)
        self.assertAlmostEqual(a,86.05042016806723)
        self.assertAlmostEqual(p,.9*m)
        self.assertIsNone(flexure(c,1.6,10000)[1])
        with self.assertRaises(ValueError): flexure(c,1.6,-1)
    def test_uniform_virtual_work(self):
        # Integral of uniform-load moment times the midspan unit-load moment.
        import numpy as np
        from numpy.polynomial.legendre import leggauss
        L=25.; w=12.; z,q=leggauss(8)
        x=(z+1)*L/4
        val=float(np.dot(q,w*x*(L-x)/2*x))*L/4
        self.assertAlmostEqual(val,5*w*L**4/384,places=7)
        self.assertAlmostEqual(uniform_delta(w,L,2e6),val/2e6,places=10)
    def test_prestress_virtual_work(self):
        # Long transfer ramp excluded from the constant-eccentricity identity.
        c=load_case(1.6,3600); L=25.; y=sections(c)[0][1]
        v=integrate_prestress(L,c,'straight',0.,1e-8,y,3600)
        self.assertAlmostEqual(v,-3600*(1.6-.17-y)*L**2/8,places=4)
    def test_shear_jump(self):
        self.assertAlmostEqual(shear_influence(25,2,2)-shear_influence(25,2,2-1e-8),1,places=8)
        self.assertGreater(shear_live(25.,1.5),0)
    def test_deflection(self):
        L=25.
        self.assertAlmostEqual(point_midspan(L,L/2),L**3/48)
        self.assertGreater(live_deflection_ei(L),0)
        c=load_case(1.6,3600)
        d=displacement(L,c,'linear',.2,.9,.4946278643387963)
        self.assertGreater(d['live_proxy_mm'],0)
        self.assertLess(d['transfer_net_mm'],0)
    def test_no_negative_stirrup(self):
        import csv
        from pathlib import Path
        path=Path(__file__).with_name('trial_screen.csv')
        with path.open() as f:
            for r in csv.DictReader(f):
                if r['required_Av_per_s_mm2_per_mm']:
                    self.assertGreaterEqual(float(r['required_Av_per_s_mm2_per_mm']),0)
                self.assertTrue(math.isfinite(float(r['Mu_mid_kNm'])))

if __name__=='__main__': unittest.main()
