import csv
import math
import unittest
from pathlib import Path
from compatibility import (steel_stress,concrete_resultant,flexural_compatibility,
    trial_layout,sectional_shear,section_loads,ROOT)

class CompatibilityTests(unittest.TestCase):
    def test_steel_law(self):
        self.assertAlmostEqual(steel_stress(.002,1860),390)
        self.assertAlmostEqual(steel_stress(.035,1860),1860)
        with self.assertRaises(ValueError): steel_stress(.04,1860)

    def test_concrete_resultant(self):
        C,y=concrete_resultant(100,.002,1500,35)
        # Parabolic stress distribution has area 2/3 and centroid 3/8 of c.
        self.assertAlmostEqual(C,.85*35*1500*100*2/3)
        self.assertAlmostEqual(y,37.5)

    def test_rupture_equilibrium(self):
        r=flexural_compatibility(2400,1630,1500,200,35,1200,1860)
        self.assertEqual(r["failure_mode"],"strand_rupture")
        self.assertAlmostEqual(r["strand_strain"],.035)
        self.assertLess(r["top_concrete_strain"],.003)
        self.assertLess(abs(r["force_residual_N"]),1e-6)
        self.assertGreater(r["phi_Mn_kNm"],0)

    def test_concrete_control(self):
        r=flexural_compatibility(2400,1630,1500,200,35,1200,1860,eps_pu=.05)
        self.assertEqual(r["failure_mode"],"concrete_control")
        self.assertAlmostEqual(r["top_concrete_strain"],.003)
        self.assertLess(r["strand_strain"],.05)
        self.assertLess(abs(r["force_residual_N"]),1e-6)

    def test_invalid_and_slab_limit(self):
        self.assertEqual(flexural_compatibility(2400,1630,1500,200,35,1900,1860)["status"],
                         "invalid_material_inputs")
        self.assertEqual(flexural_compatibility(100000,1630,1500,10,35,1200,1860)["status"],
                         "compression_outside_slab_model")

    def test_layout_geometry(self):
        for n in (17,18,19,20):
            r=trial_layout(n)
            self.assertEqual(len(r["coords"]),n)
            self.assertLess(abs(r["centroid_error_mm"]),2)
            for i,a in enumerate(r["coords"]):
                x,y=a["x_from_web_center_mm"],a["y_from_flange_top_mm"]
                self.assertLessEqual(abs(x)+7.6+50,375+1e-8)
                self.assertGreaterEqual(y-7.6,50-1e-8)
                self.assertLessEqual(y+7.6+50,250+1e-8)
                for b in r["coords"][:i]:
                    self.assertGreaterEqual(math.hypot(x-b["x_from_web_center_mm"],
                        y-b["y_from_flange_top_mm"]),35.2-1e-8)

    def test_shear_formula(self):
        r=sectional_shear(1000,700,1467,150,45,2400,1200,.7,300000)
        self.assertGreater(r["phi_Vn_kN"],0)
        self.assertAlmostEqual(r["beta"],4.8/(1+750*r["eps_used"]))
        self.assertAlmostEqual(r["theta_deg"],29+3500*r["eps_used"])
        self.assertLessEqual(r["phi_Vn_kN"],.9*r["cap_kN"])

    def test_sampled_convergence(self):
        with (ROOT/"shear_sampling_check.csv").open() as f: rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),3)
        self.assertTrue(all(r["invalid"]=="0" for r in rows))
        self.assertLess(abs(float(rows[-1]["max_sampled_DCR"])-float(rows[0]["max_sampled_DCR"])),.005)

if __name__=="__main__": unittest.main()
