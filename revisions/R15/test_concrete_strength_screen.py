import csv
import json
import unittest
from pathlib import Path
from concrete_strength_screen import concrete_E_GPa, material_case, compression_screen, KCF_TO_KN_M3

ROOT = Path(__file__).resolve().parent
C = json.loads((ROOT.parent / "R10" / "trial_inputs.json").read_text())
O = json.loads((ROOT / "trial_inputs.json").read_text())


class ConcreteTests(unittest.TestCase):
    def test_known_unit_conversion(self):
        value = concrete_E_GPa(6.894757293168 * 4, KCF_TO_KN_M3 * 0.15, 1)
        expected = 120000 * 0.15**2 * 4**0.33 * 6.894757293168 / 1000
        self.assertAlmostEqual(value, expected)

    def test_strength_scaling(self):
        a = concrete_E_GPa(35, 24, 1)
        b = concrete_E_GPa(45, 24, 1)
        self.assertAlmostEqual(b / a, (45 / 35)**0.33)

    def test_material_consistency(self):
        c, p = material_case(C, O)
        self.assertAlmostEqual(c["girder_self_weight_kN_per_m"], 0.45 * 24)
        self.assertAlmostEqual(c["wet_slab_kN_per_m"], 0.2 * 1.5 * 24)
        self.assertAlmostEqual(c["slab_to_girder_modulus_ratio"], p["slab_E_GPa"] / p["girder_E_GPa"])
        self.assertLess(p["transfer_E_GPa"], p["girder_E_GPa"])
        self.assertEqual(C["girder_self_weight_kN_per_m"], 11.25)

    def test_compression_limits(self):
        c, _ = material_case(C, O)
        with (ROOT.parent / "R10" / "r09_hl93_global_effects.csv").open() as f:
            row = next(r for r in csv.DictReader(f) if float(r["span_m"]) == 20)
        r = compression_screen(c, row, 0.35)
        self.assertAlmostEqual(r["compression_only_fci_required_MPa"],
                               r["transfer_compression_MPa"] / 0.60)
        self.assertAlmostEqual(r["compression_only_fc_required_MPa"],
                               max(r["permanent_compression_MPa"] / 0.45,
                                   r["service_compression_MPa"] / 0.60))

    def test_range_guards(self):
        for args in [(0, 24, 1), (45, 30, 1), (45, 24, 0), (float("nan"), 24, 1)]:
            with self.assertRaises(ValueError):
                concrete_E_GPa(*args)


if __name__ == "__main__":
    unittest.main()
