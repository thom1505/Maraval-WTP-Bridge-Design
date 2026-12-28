import json
import math
import unittest
from pathlib import Path
import layout_transfer as m

class TrialTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c=json.loads((m.R22/"R10"/"trial_inputs.json").read_text())
        cls.base=m.baseline(m.R22/"R22"/"layout_18_coordinates.csv",cls.c)

    def test_section(self):
        a,y,i=m.section(self.c)
        self.assertAlmostEqual(a,.51)
        self.assertTrue(0<y<m.DEPTH and i>0)

    def test_candidates_stay_in_flange_band(self):
        y0=m.DEPTH-self.c["bottom_flange_thickness_m"]
        half=self.c["bottom_flange_width_m"]*500
        for name,points,shape,rise in m.candidates(self.c):
            self.assertEqual(len(points),18)
            self.assertAlmostEqual(sum(x for x,y in points),0)
            for x,y in points:
                self.assertGreaterEqual((y-rise-y0)*1000+1e-8,m.COVER+m.DIAMETER/2)
                self.assertGreaterEqual((m.DEPTH-y)*1000+1e-8,m.COVER+m.DIAMETER/2)
                self.assertLessEqual(abs(x)+m.COVER+m.DIAMETER/2,half+1e-8)
            for i,(x,y) in enumerate(points):
                for u,v in points[i+1:]:
                    self.assertGreaterEqual(math.hypot(x-u,(y-v)*1000)-m.DIAMETER+1e-8,m.CLEAR)

    def test_polynomial_extrema(self):
        low,high=m.extrema([0.,-1.,1.],0.,1.)
        self.assertAlmostEqual(low[0],-.25)
        self.assertAlmostEqual(low[1],.5)
        self.assertAlmostEqual(high[0],0.)

    def test_stress_matches_dense_sampling(self):
        a,ybar,ii=m.section(self.c)
        ystrand=sum(y for x,y in self.base)/18
        for shape,rise in [("straight",0.),("linear",.05),("parabolic",.05),("harped",.05)]:
            result=m.stress_screen(self.c,self.base,shape,rise,3600.,.6,12.24)
            vals=[]
            for n in range(12501):
                x=n/1000
                if shape=="straight": f=0
                elif shape=="linear": f=1-2*x/m.L
                elif shape=="parabolic": f=(1-2*x/m.L)**2
                else: f=max(0.,1-4*x/m.L)
                p=3600*min(x/.6,1)
                for w in (12.24,12.24+self.c["wet_slab_kN_per_m"]):
                    moment=w*x*(m.L-x)/2
                    for y in (0.,m.DEPTH):
                        vals.append((p/a+(p*(ystrand-rise*f-ybar)-moment)*(y-ybar)/ii)/1000)
            self.assertAlmostEqual(result["min_stress_MPa"],min(vals),places=5)
            self.assertAlmostEqual(result["compression_MPa"],max(vals),places=5)

    def test_zero_force_rejected(self):
        with self.assertRaises(ValueError):
            m.stress_screen(self.c,self.base,"straight",0.,0.,.6,12.24)

if __name__=="__main__": unittest.main()
