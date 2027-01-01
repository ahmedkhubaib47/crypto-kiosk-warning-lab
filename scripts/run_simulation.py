#!/usr/bin/env python3
"""Run the deterministic agent simulation and print/write the summary.

Usage:
    python3 scripts/run_simulation.py [--n-per-cell 1000] [--seed 20270101]
                                      [--out results/simulation_summary.json]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from crypto_kiosk_warning_lab.simulation import run_simulation  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--n-per-cell", type=int, default=1000,
                        help="trials per persona x arm cell (default 1000)")
    parser.add_argument("--seed", type=int, default=20270101)
    parser.add_argument("--out", type=Path,
                        default=ROOT / "results" / "simulation_summary.json")
    args = parser.parse_args()

    summary = run_simulation(n_per_cell=args.n_per_cell, seed=args.seed)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    print(f"seed={summary['seed']}  trials={summary['total_trials']}  "
          f"({summary['n_per_persona_arm_cell']} per persona x arm cell)")
    print("Synthetic agents under stated assumptions; not human evidence.")
    header = (f"{'arm':<4}{'proceed':>9}{'pause':>8}{'abandon':>9}"
              f"{'mean_s':>9}{'compreh.':>10}{'scam_proc':>11}"
              f"{'legit_aband':>12}{'legit_extra_s':>14}")
    print(header)
    for arm, entry in summary["arms"].items():
        print(f"{arm:<4}{entry['proceed_rate']:>9.3f}{entry['pause_rate']:>8.3f}"
              f"{entry['abandon_rate']:>9.3f}{entry['mean_time_seconds']:>9.1f}"
              f"{entry['comprehension_pass_rate']:>10.3f}"
              f"{entry['scam_persona_proceed_rate']:>11.3f}"
              f"{entry['legitimate_abandon_rate']:>12.3f}"
              f"{entry['legitimate_extra_time_vs_arm_a_seconds']:>14.1f}")
    try:
        shown = args.out.relative_to(ROOT)
    except ValueError:
        shown = args.out
    print(f"wrote {shown}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
