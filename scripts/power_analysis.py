#!/usr/bin/env python3
"""Sample size per arm for detecting a proceed-rate drop between two arms.

Normal approximation for two independent proportions, equal group sizes,
two-sided alpha. Example headline case: proceed rate 0.80 -> 0.60 at
alpha 0.05 and power 0.80.

Usage:
    python3 scripts/power_analysis.py [--baseline 0.80] [--target 0.60]
                                      [--alpha 0.05] [--power 0.80]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from crypto_kiosk_warning_lab.power import (  # noqa: E402
    effect_size_table,
    sample_size_per_arm,
)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=float, default=0.80)
    parser.add_argument("--target", type=float, default=0.60)
    parser.add_argument("--alpha", type=float, default=0.05)
    parser.add_argument("--power", type=float, default=0.80)
    args = parser.parse_args()

    n = sample_size_per_arm(args.baseline, args.target, args.alpha, args.power)
    print(f"baseline={args.baseline:.2f} target={args.target:.2f} "
          f"alpha={args.alpha} (two-sided) power={args.power}")
    print(f"required n per arm: {n}")
    print(f"two-arm total: {2 * n}   four-arm total (equal arms): {4 * n}")
    print()
    print(f"Effect-size table at baseline {args.baseline:.2f}:")
    print(f"{'target':>8}{'drop':>8}{'n/arm':>8}{'2-arm':>8}{'4-arm':>8}")
    for row in effect_size_table(args.baseline, alpha=args.alpha, power=args.power):
        print(f"{row['target_rate']:>8.2f}{row['absolute_drop']:>8.2f}"
              f"{row['n_per_arm']:>8}{row['n_total_two_arms']:>8}"
              f"{row['n_total_four_arms']:>8}")
    print()
    print("Note: pairwise sizing only. A four-arm trial with multiple "
          "comparisons, attrition, or clustering by site needs a larger "
          "sample; see docs/protocol.md.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
