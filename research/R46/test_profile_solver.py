import math
import tempfile
import unittest
from pathlib import Path
from profile_solver import Section, G, solve_step, profile, read_sections


def rectangle(name,chain,bed=0.,n=.035):
    return Section(name,chain,n,((0.,bed+5),(0.,bed),(10.,bed),(10.,bed+5)))


class ProfileTests(unittest.TestCase):
    def test_rectangle_geometry(self):
        a,p,t=rectangle("A",0).geometry(2.)
        self.assertAlmostEqual(a,20.)
        self.assertAlmostEqual(p,14.)
        self.assertAlmostEqual(t,10.)

    def test_trapezoid_partial(self):
        s=Section("T",0,.03,((0,4),(2,0),(8,0),(10,4)))
        a,p,t=s.geometry(2)
        self.assertAlmostEqual(a,14.)
        self.assertAlmostEqual(p,6+2*math.sqrt(5))
        self.assertAlmostEqual(t,8.)

    def test_uniform_flow(self):
        sections=[rectangle("U",0,.2),rectangle("M",100,.1),rectangle("D",200,0.)]
        a,p,_=sections[-1].geometry(2.)
        q=a*(a/p)**(2/3)*math.sqrt(.001)/.035
        rows=profile(sections,q,2.)
        for row in rows:
            self.assertAlmostEqual(row["water_surface_m"]-row["min_bed_m"],2.,places=7)
            self.assertLess(row["froude"],1)
            if row["energy_residual_m"] is not None:
                self.assertLess(abs(row["energy_residual_m"]),1e-8)

    def test_backwater(self):
        u=rectangle("U",0,.1)
        d=rectangle("D",100,0)
        stage,residual=solve_step(u,d,3.,15.)
        self.assertGreater(stage,.1)
        self.assertLess(abs(residual),1e-8)
        self.assertLess(u.hydraulics(stage,15.)["froude"],1)

    def test_invalid_inputs(self):
        s=rectangle("A",0)
        for stage in (0.,5.,float("nan")):
            with self.assertRaises(ValueError):
                s.geometry(stage)
        with self.assertRaises(ValueError):
            s.hydraulics(2.,-1)
        with self.assertRaises(ValueError):
            Section("bad",0,.03,((0,4),(1,0),(2,2),(3,1),(4,4)))
        with self.assertRaises(ValueError):
            solve_step(s,rectangle("D",100),.1,100.)
        with self.assertRaises(ValueError):
            solve_step(s,rectangle("D",0),2.,10.)

    def test_csv_metadata(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"sections.csv"
            p.write_text("section_id,chainage_m,station_m,elevation_m,manning_n\n"
                         "A,0,0,5,.03\nA,1,5,0,.03\nA,0,10,5,.03\n")
            with self.assertRaises(ValueError):
                read_sections(p)


if __name__=="__main__":
    unittest.main()
