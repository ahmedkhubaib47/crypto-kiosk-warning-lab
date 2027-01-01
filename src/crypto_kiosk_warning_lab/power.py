"""Sample-size calculation for a two-arm proceed-rate comparison.

Normal approximation for two independent proportions with equal group sizes
(pooled variance under the null, unpooled under the alternative), two-sided
alpha. Standard library only; quantiles come from statistics.NormalDist.
"""

from __future__ import annotations

import math
from statistics import NormalDist

_NORM = NormalDist()


def sample_size_per_arm(
    baseline_rate: float,
    target_rate: float,
    alpha: float = 0.05,
    power: float = 0.80,
) -> int:
    """Participants per arm to detect baseline_rate -> target_rate."""
    for name, value in (("baseline_rate", baseline_rate),
                        ("target_rate", target_rate),
                        ("alpha", alpha), ("power", power)):
        if not 0.0 < value < 1.0:
            raise ValueError(f"{name} must be between 0 and 1, got {value}")
    if baseline_rate == target_rate:
        raise ValueError("baseline_rate and target_rate must differ")
    z_alpha = _NORM.inv_cdf(1.0 - alpha / 2.0)
    z_power = _NORM.inv_cdf(power)
    p_bar = (baseline_rate + target_rate) / 2.0
    numerator = (
        z_alpha * math.sqrt(2.0 * p_bar * (1.0 - p_bar))
        + z_power * math.sqrt(
            baseline_rate * (1.0 - baseline_rate)
            + target_rate * (1.0 - target_rate)
        )
    ) ** 2
    return math.ceil(numerator / (baseline_rate - target_rate) ** 2)


def effect_size_table(
    baseline_rate: float = 0.80,
    targets: tuple[float, ...] = (0.75, 0.70, 0.65, 0.60, 0.55, 0.50),
    alpha: float = 0.05,
    power: float = 0.80,
) -> list[dict]:
    rows = []
    for target in targets:
        n = sample_size_per_arm(baseline_rate, target, alpha, power)
        rows.append({
            "baseline_rate": baseline_rate,
            "target_rate": target,
            "absolute_drop": round(baseline_rate - target, 4),
            "n_per_arm": n,
            "n_total_two_arms": 2 * n,
            "n_total_four_arms": 4 * n,
        })
    return rows
