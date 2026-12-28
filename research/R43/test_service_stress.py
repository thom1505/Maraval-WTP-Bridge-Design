import csv
import unittest
from service_stress import HERE,calculate,uniform_moment,summarize


class ServiceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows,cls.fc,cls.slab,cls.fci=calculate()

    def test_uniform(self):
        self.assertAlmostEqual(uniform_moment(10,20,10),500)
        self.assertEqual(uniform_moment(10,20,0),0)
        with self.assertRaises(ValueError):
            uniform_moment(10,20,21)

    def test_r41_midspan(self):
        with (HERE.parent/"R41"/"lrfd_trial_checks.csv").open() as f:
            ref=list(csv.DictReader(f))
        lookup={(float(r["span_m"]),float(r["assumed_live_share"])):r for r in ref}
        for r in self.rows:
            if (r["fiber"] not in ("girder_top","girder_bottom") or r["assumed_loss_fraction"]!=.20 or
                r["live_state"]!="maximum_sagging" or abs(r["station_m"]-r["span_m"]/2)>1e-8):
                continue
            expected=lookup[(r["span_m"],r["assumed_live_share"])]
            side=r["fiber"].split("_")[1]
            self.assertAlmostEqual(r["service_I_MPa"],float(expected[f"service_I_{side}_MPa"]),places=8)
            self.assertAlmostEqual(r["service_III_MPa"],float(expected[f"service_III_{side}_MPa"]),places=8)

    def test_summary(self):
        s=summarize(self.rows,self.fc,self.slab,self.fci)
        self.assertEqual(len(s),108)
        for r in s:
            self.assertLessEqual(r["service_I_MPa_min"],r["service_I_MPa_max"])
            if r["fiber"]=="slab_top":
                self.assertIsNone(r["historical_service_III_tension_limit_MPa"])


if __name__=="__main__":
    unittest.main()
