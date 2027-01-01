#!/usr/bin/env python3
"""Run the deterministic agent simulation and print/write the summary.

Usage:
    python3 scripts/run_simulation.py [--n-per-cell 1000] [--seed 20270101]
                                      [--out results/simulation_summary.json]

The implementation lives in crypto_kiosk_warning_lab.cli so the installed
``crypto-kiosk-warning-lab simulation`` command behaves identically; this
wrapper only anchors the default output path to the repository root.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from crypto_kiosk_warning_lab.cli import simulation_main  # noqa: E402


def main() -> int:
    return simulation_main(
        default_out=ROOT / "results" / "simulation_summary.json",
        prog="python3 scripts/run_simulation.py")


if __name__ == "__main__":
    raise SystemExit(main())
