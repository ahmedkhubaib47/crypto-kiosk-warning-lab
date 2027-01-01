import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from crypto_kiosk_warning_lab import ARMS, PERSONAS  # noqa: E402
from crypto_kiosk_warning_lab.simulation import (  # noqa: E402
    OUTCOME_PROBS,
    run_simulation,
)


class TestAssumptions(unittest.TestCase):
    def test_outcome_probabilities_sum_to_one(self):
        for persona in PERSONAS:
            for arm in ARMS:
                self.assertAlmostEqual(
                    sum(OUTCOME_PROBS[persona][arm]), 1.0, places=9,
                    msg=f"{persona}/{arm}")


class TestSimulation(unittest.TestCase):
    def test_deterministic_for_fixed_seed(self):
        first = run_simulation(n_per_cell=50, seed=7)
        second = run_simulation(n_per_cell=50, seed=7)
        self.assertEqual(first, second)

    def test_structure_and_rates(self):
        summary = run_simulation(n_per_cell=100, seed=11)
        self.assertEqual(summary["total_trials"], 100 * 4 * 4)
        self.assertEqual(sorted(summary["arms"]), ["A", "B", "C", "D"])
        for entry in summary["arms"].values():
            total = (entry["proceed_rate"] + entry["pause_rate"]
                     + entry["abandon_rate"])
            self.assertAlmostEqual(total, 1.0, places=3)
            self.assertGreater(entry["mean_time_seconds"], 0)
            self.assertGreaterEqual(entry["comprehension_pass_rate"], 0.0)
            self.assertLessEqual(entry["comprehension_pass_rate"], 1.0)
        self.assertEqual(
            summary["arms"]["A"]["legitimate_extra_time_vs_arm_a_seconds"], 0.0)

    def test_rejects_non_positive_n(self):
        with self.assertRaises(ValueError):
            run_simulation(n_per_cell=0)


if __name__ == "__main__":
    unittest.main()
