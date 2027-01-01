#!/usr/bin/env python3
"""Sample size per arm for detecting a proceed-rate drop between two arms.

Normal approximation for two independent proportions, equal group sizes,
two-sided alpha. Example headline case: proceed rate 0.80 -> 0.60 at
alpha 0.05 and power 0.80 requires 82 participants per arm.

Usage:
    python3 scripts/power_analysis.py [--baseline 0.80] [--target 0.60]
                                      [--alpha 0.05] [--power 0.80]

The implementation lives in crypto_kiosk_warning_lab.cli so the installed
``crypto-kiosk-warning-lab power`` command behaves identically.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from crypto_kiosk_warning_lab.cli import power_main  # noqa: E402


def main() -> int:
    return power_main(prog="python3 scripts/power_analysis.py")


if __name__ == "__main__":
    raise SystemExit(main())
