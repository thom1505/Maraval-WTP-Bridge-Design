import csv
import json
import unittest
from pathlib import Path
import girder_screen as g

ROOT = Path(__file__).resolve().parent


class GirderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c = json.loads((ROOT / "trial_inputs.json").read_text(encoding="utf-8"))
        with (ROOT / "r09_hl93_global_effects.csv").open(newline="", encoding="utf-8") as f:
            cls.rows = list(csv.DictReader(f))

    def test_rectangle(self):
        a, y, i = g.properties([(2, 0, 1)])
        self.assertAlmostEqual(a, 2)
        self.assertAlmostEqual(y, 0.5)
        self.assertAlmostEqual(i, 2 / 12)

    def test_section_and_weight(self):
        bare, comp = g.sections(self.c)
        self.assertAlmostEqual(bare[0], 0.45)
        self.assertAlmostEqual(comp[0], 0.75)
        self.assertAlmostEqual(bare[0] * 25, self.c["girder_self_weight_kN_per_m"])
        self.assertGreater(comp[2], bare[2])

    def test_stress_signs(self):
        section = (1, 0.5, 1 / 12)
        self.assertGreater(g.bending_stress_MPa(section, 0, 100), 0)
        self.assertLess(g.bending_stress_MPa(section, 1, 100), 0)
        self.assertGreater(g.prestress_stress_MPa(section, 1, 100, 0.8),
                           g.prestress_stress_MPa(section, 0, 100, 0.8))

    def test_r09_baseline_and_loads(self):
        self.assertEqual(len(self.rows), 4)
        for row in self.rows:
            span = float(row["span_m"])
            total = sum(self.c[k] for k in ("girder_self_weight_kN_per_m",
                        "wet_slab_kN_per_m", "barriers_kN_per_m", "surfacing_kN_per_m"))
            self.assertAlmostEqual(g.uniform_moment(total, span) * 5,
                                   float(row["dead_midspan_kNm"]))
            low = g.screen(self.c, row, 0.25)
            high = g.screen(self.c, row, 0.45)
            self.assertGreater(high["illustrative_strength_I_midspan_Mu_kNm"],
                               low["illustrative_strength_I_midspan_Mu_kNm"])
            self.assertGreater(high["illustrative_strength_I_support_Vu_kN"],
                               low["illustrative_strength_I_support_Vu_kN"])

    def test_block_and_invalid_inputs(self):
        r = g.screen(self.c, self.rows[1], 0.35)
        self.assertTrue(r["block_within_slab"])
        self.assertAlmostEqual(r["conditional_phi_Mn_kNm"],
                               0.9 * r["conditional_Mn_kNm"])
        c = dict(self.c, trial_strand_area_mm2=100000)
        self.assertFalse(g.screen(c, self.rows[1], 0.35)["block_within_slab"])
        with self.assertRaises(ValueError):
            g.screen(self.c, self.rows[1], 1.1)


if __name__ == "__main__":
    unittest.main()
