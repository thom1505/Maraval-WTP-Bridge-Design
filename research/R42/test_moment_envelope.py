import unittest
from moment_envelope import factored_moment,calculate


class MomentTests(unittest.TestCase):
    def test_uniform(self):
        w=1.25*19.01+1.5*2.07
        self.assertAlmostEqual(factored_moment(15,7.5,0,.45),w*15**2/8)
        self.assertEqual(factored_moment(15,0,0,.45),0)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            factored_moment(15,16,0,.45)

    def test_grid(self):
        rows=calculate()
        self.assertEqual(len(rows),9)
        for r in rows:
            self.assertGreaterEqual(r["sampled_peak_Mu_kNm"],r["midspan_Mu_kNm"]-1e-9)
            self.assertGreater(r["sampled_peak_ratio"],0)


if __name__=="__main__":
    unittest.main()
