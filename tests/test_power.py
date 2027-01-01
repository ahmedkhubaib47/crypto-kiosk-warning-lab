import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from crypto_kiosk_warning_lab.power import (  # noqa: E402
    effect_size_table,
    sample_size_per_arm,
)


class TestPower(unittest.TestCase):
    def test_headline_case(self):
        # 0.80 -> 0.60, alpha 0.05 two-sided, power 0.80.
        self.assertEqual(sample_size_per_arm(0.80, 0.60), 82)

    def test_smaller_effect_needs_more_people(self):
        self.assertGreater(sample_size_per_arm(0.80, 0.75),
                           sample_size_per_arm(0.80, 0.60))

    def test_table_is_monotone(self):
        rows = effect_size_table(0.80)
        sizes = [row["n_per_arm"] for row in rows]
        self.assertEqual(sizes, sorted(sizes, reverse=True))
        for row in rows:
            self.assertEqual(row["n_total_four_arms"], 4 * row["n_per_arm"])

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            sample_size_per_arm(0.80, 0.80)
        with self.assertRaises(ValueError):
            sample_size_per_arm(1.20, 0.60)


if __name__ == "__main__":
    unittest.main()
