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
    """Participants per arm to detect baseline_rate -> target_rate.

    Rates must lie in (0, 1) and differ. ``alpha`` is the two-sided
    significance level and must lie in (0, 0.5); ``power`` must lie in
    (0.5, 1) and exceed ``alpha``. Values outside those ranges describe
    a test nobody would run, so they are rejected rather than sized.
    """
    for name, value in (("baseline_rate", baseline_rate),
                        ("target_rate", target_rate)):
        if isinstance(value, bool) or not 0.0 < value < 1.0:
            raise ValueError(
                f"{name} must be a probability between 0 and 1, got {value!r}")
    if isinstance(alpha, bool) or not 0.0 < alpha < 0.5:
        raise ValueError(
            f"alpha must be between 0 and 0.5 (two-sided), got {alpha!r}")
    if isinstance(power, bool) or not 0.5 < power < 1.0:
        raise ValueError(f"power must be between 0.5 and 1, got {power!r}")
    if power <= alpha:
        raise ValueError(
            f"power ({power}) must exceed alpha ({alpha})")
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
) -> list[dict[str, float | int]]:
    """Sample sizes for a series of target rates below ``baseline_rate``.

    Each target must be a probability in (0, 1) strictly below the
    baseline; a target at or above the baseline is not a drop and is
    rejected instead of producing a negative or infinite row.
    """
    if not targets:
        raise ValueError("targets must contain at least one target rate")
    for target in targets:
        if isinstance(target, bool) or not 0.0 < target < 1.0:
            raise ValueError(
                f"each target must be a probability between 0 and 1, "
                f"got {target!r}")
        if target >= baseline_rate:
            raise ValueError(
                f"each target must be below baseline_rate "
                f"({baseline_rate}), got {target!r}")
    rows: list[dict[str, float | int]] = []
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
