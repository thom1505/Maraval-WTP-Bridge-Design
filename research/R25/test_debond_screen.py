import json
import unittest
import debond_screen as s

class DebondTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c=json.loads((s.m.R22/"R10"/"trial_inputs.json").read_text())
        cls.pts=s.m.baseline(s.m.R22/"R22"/"layout_18_coordinates.csv",cls.c)
        cls.schedules=dict(s.schedules(cls.pts))

    def test_schedule_counts_and_symmetry(self):
        self.assertEqual(len(self.schedules),117)
        for delays in self.schedules.values():
            d={(round(x,6),y):v for (x,y),v in zip(self.pts,delays)}
            for (x,y),v in d.items(): self.assertEqual(d[(-x,y)],v)

    def test_force_ramp(self):
        delays=self.schedules["top0_bottom8_delay1.5"]
        p,_=s.state(0,self.pts,delays,3600,.6)
        self.assertEqual(p,0)
        p,_=s.state(.6,self.pts,delays,3600,.6)
        self.assertAlmostEqual(p,2000)
        p,_=s.state(2.1,self.pts,delays,3600,.6)
        self.assertAlmostEqual(p,3600)

    def test_fully_bonded_matches_r24(self):
        for force in s.m.FORCES:
            for lt in s.m.LENGTHS:
                a=s.stress(self.c,self.pts,self.schedules["fully_bonded"],force,lt,12.24)
                b=s.m.stress_screen(self.c,self.pts,"straight",0,force,lt,12.24)
                self.assertAlmostEqual(a["tension_MPa"],b["tension_MPa"],places=9)
                self.assertAlmostEqual(a["compression_MPa"],b["compression_MPa"],places=9)

    def test_piecewise_extrema_against_sampling(self):
        delays=self.schedules["top0_bottom8_delay1.5"]
        a=s.stress(self.c,self.pts,delays,3600,.6,12.24)
        A,ybar,I=s.m.section(self.c)
        low=0.; high=0.
        xs=sorted({i*s.m.L/2/25000 for i in range(25001)}|set(delays)|{d+.6 for d in delays})
        for x in xs:
            p,py=s.state(x,self.pts,delays,3600,.6)
            for w in (12.24,12.24+self.c["wet_slab_kN_per_m"]):
                moment=w*x*(s.m.L-x)/2
                for y in (0.,s.m.DEPTH):
                    v=(p/A+(py-p*ybar-moment)*(y-ybar)/I)/1000
                    low=min(low,v);high=max(high,v)
        self.assertAlmostEqual(a["tension_MPa"],-low,places=5)
        self.assertAlmostEqual(a["compression_MPa"],high,places=5)

    def test_gradient(self):
        a=s.stress(self.c,self.pts,self.schedules["fully_bonded"],3600,.6,12.24)
        self.assertAlmostEqual(a["peak_force_gradient_kN_m"],6000)
        b=s.stress(self.c,self.pts,self.schedules["top0_bottom8_delay1.5"],3600,.6,12.24)
        self.assertAlmostEqual(b["peak_force_gradient_kN_m"],2000/.6)

if __name__=="__main__": unittest.main()
