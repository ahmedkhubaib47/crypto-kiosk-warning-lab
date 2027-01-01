import io
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from crypto_kiosk_warning_lab.cli import (  # noqa: E402
    analyze_log_main,
    main,
    power_main,
    simulation_main,
    validate_scenarios_main,
)


def run(func, argv):
    stdout, stderr = io.StringIO(), io.StringIO()
    with redirect_stdout(stdout), redirect_stderr(stderr):
        code = func(argv)
    return code, stdout.getvalue(), stderr.getvalue()


class TestCli(unittest.TestCase):
    def test_power_headline_and_adaptive_table(self):
        code, out, _ = run(power_main, [])
        self.assertEqual(code, 0)
        self.assertIn("required n per arm: 82", out)
        # A lower baseline adapts the table instead of crashing on a
        # target at or above the baseline.
        code, out, _ = run(power_main, ["--baseline", "0.5", "--target", "0.4"])
        self.assertEqual(code, 0)
        self.assertIn("0.45", out)

    def test_power_rejects_nonsense_alpha_and_power(self):
        for argv in (["--alpha", "0.9"], ["--power", "0.3"],
                     ["--baseline", "1.5"], ["--target", "0.80"]):
            with self.subTest(argv=argv):
                with self.assertRaises(SystemExit) as caught:
                    run(power_main, argv)
                self.assertEqual(caught.exception.code, 2)

    def test_simulation_rejects_non_positive_n_without_traceback(self):
        with self.assertRaises(SystemExit) as caught:
            run(simulation_main, ["--n-per-cell", "0"])
        self.assertEqual(caught.exception.code, 2)

    def test_analyze_and_validate_examples(self):
        code, out, _ = run(
            analyze_log_main, [str(ROOT / "examples" / "sample_event_log.json")])
        self.assertEqual(code, 0)
        self.assertIn("first decision: abandon", out)
        code, out, _ = run(
            validate_scenarios_main, [str(ROOT / "data" / "seed_scenarios.csv")])
        self.assertEqual(code, 0)
        self.assertIn("96 scenario rows, schema OK", out)

    def test_missing_file_is_a_clean_error(self):
        with self.assertRaises(SystemExit) as caught:
            run(analyze_log_main, [str(ROOT / "no-such-log.json")])
        self.assertEqual(caught.exception.code, 2)

    def test_dispatch(self):
        code, out, _ = run(main, ["--help"])
        self.assertEqual(code, 0)
        self.assertIn("analyze-log", out)
        code, _, err = run(main, ["bogus"])
        self.assertEqual(code, 2)
        self.assertIn("unknown subcommand", err)


if __name__ == "__main__":
    unittest.main()
