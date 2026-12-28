import unittest
from lrfd_example_check import rectangular_flexure, calculate, KSI_MPA


class ExampleTests(unittest.TestCase):
    def test_fhwa_rectangular_example(self):
        # FHWA PSC example 5.5.1: 6.73 in², 74.5 in, 111 in, 4 ksi.
        r=rectangular_flexure(6.73*25.4**2,74.5*25.4,111*25.4,8*25.4,
                             4*KSI_MPA,162.83*KSI_MPA,270*KSI_MPA,243*KSI_MPA)
        self.assertAlmostEqual(r["c_mm"]/25.4,5.55,delta=.02)
        self.assertAlmostEqual(r["fps_MPa"]/KSI_MPA,264.4,delta=.2)

    def test_limits(self):
        with self.assertRaises(ValueError):
            rectangular_flexure(2400,1230,1200,200,35,800,1860,1674)

    def test_grid_and_equilibrium(self):
        rows=calculate()
        self.assertEqual(len(rows),9)
        for r in rows:
            self.assertLess(r["c_mm"],200)
            self.assertAlmostEqual(2400*r["fps_MPa"],.85*35*1200*r["a_mm"],places=5)
            self.assertGreater(r["minimum_required_kNm"],0)


if __name__=="__main__":
    unittest.main()
