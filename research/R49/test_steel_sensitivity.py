import unittest
from steel_sensitivity import flexural_steel,PHI,FC,FY,B


class SteelTests(unittest.TestCase):
    def test_equilibrium(self):
        for mu in (10.,20.,35.,50.):
            r=flexural_steel(mu)
            a,d,area=r["block_depth_mm"],r["effective_depth_mm"],r["required_As_mm2_per_m"]
            self.assertAlmostEqual(PHI*area*FY*(d-a/2)/1e6,mu,places=9)
            self.assertAlmostEqual(area*FY,.85*FC*B*a,places=6)

    def test_invalid(self):
        for mu in (-1.,float("nan"),1000.):
            with self.assertRaises(ValueError):
                flexural_steel(mu)
        with self.assertRaises(ValueError):
            flexural_steel(20,h=40,cover=50)

    def test_increasing_demand(self):
        self.assertGreater(flexural_steel(35)["required_As_mm2_per_m"],
                           flexural_steel(20)["required_As_mm2_per_m"])


if __name__=="__main__":
    unittest.main()
