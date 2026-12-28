import json
import unittest
import resistance_benchmark as r

class ResistanceTests(unittest.TestCase):
    def test_published_example(self):
        # Hovell et al. example uses 252 in², 5.36 in², 60 ksi and 1,232 kip.
        a=r.resistance(252*645.16,5.36*645.16,60*r.KSI_MPA,
                       13.8*r.KSI_MPA,1232*4.4482216152605)
        self.assertAlmostEqual(a["raw_nominal_kN"]/4.4482216152605,482.048,places=3)
        self.assertAlmostEqual(a["conditional_nominal_kN"]/4.4482216152605,378,places=3)

    def test_units_and_caps(self):
        a=r.resistance(100000,10000,400,45,0)
        self.assertEqual(a["conditional_nominal_kN"],min(a["cap_concrete_kN"],a["cap_absolute_kN"]))

    def test_negative_residual_excluded(self):
        a=r.resistance(100000,0,400,45,2880)
        self.assertFalse(a["nonnegative_steel_term"])
        self.assertEqual(a["conditional_nominal_kN"],"")

    def test_invalid_strength(self):
        with self.assertRaises(ValueError): r.resistance(100,10,500,45,0)
        with self.assertRaises(ValueError): r.resistance(0,10,400,45,0)

    def test_case_count(self):
        rows=r.run({"web_width_m":.15,"girder_concrete_strength_MPa":45})
        self.assertEqual(len(rows),140)
        self.assertEqual(sum(not x["nonnegative_steel_term"] for x in rows),16)
        for x in rows:
            if x["nonnegative_steel_term"]:
                self.assertLessEqual(x["conditional_nominal_kN"],x["cap_absolute_kN"]+1e-6)

if __name__=="__main__": unittest.main()
