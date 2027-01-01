"""Deterministic agent-based simulation of crypto kiosk warning arms.

Every probability and time parameter below is a stated modelling assumption
chosen to exercise the comparison machinery. None of these values is an
estimate from human data, and simulation output must not be read as evidence
about how people behave at a real kiosk. See docs/protocol.md for the human
study design and ethics gate that would be required to measure behaviour.

Arms:
  A  plain warning banner
  B  direct question ("Is someone on the phone telling you to do this?")
  C  forced delay / countdown with a visible cancel path
  D  trusted-contact / live-support prompt

Personas:
  coached_scam_victim    being talked through the transaction by a scammer
  uncoached_scam_victim  acting on a scam story without live coaching
  legitimate_buyer       buying for their own wallet, no time pressure
  legitimate_urgent      legitimate purchase under genuine time pressure
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Any

from . import ARMS, PERSONAS

ARM_NAMES: dict[str, str] = {
    "A": "plain_warning_banner",
    "B": "direct_question",
    "C": "forced_delay_countdown",
    "D": "trusted_contact_prompt",
}

# Assumed outcome probabilities (proceed, pause, abandon) per persona and arm.
# "Pause" means the user stops to verify before deciding; "abandon" means the
# transaction is not completed in this session. Rows sum to 1.
OUTCOME_PROBS: dict[str, dict[str, tuple[float, float, float]]] = {
    "coached_scam_victim": {
        "A": (0.92, 0.03, 0.05),
        "B": (0.78, 0.12, 0.10),
        "C": (0.68, 0.17, 0.15),
        "D": (0.60, 0.22, 0.18),
    },
    "uncoached_scam_victim": {
        "A": (0.75, 0.10, 0.15),
        "B": (0.52, 0.23, 0.25),
        "C": (0.48, 0.27, 0.25),
        "D": (0.42, 0.30, 0.28),
    },
    "legitimate_buyer": {
        "A": (0.95, 0.03, 0.02),
        "B": (0.92, 0.05, 0.03),
        "C": (0.88, 0.07, 0.05),
        "D": (0.86, 0.09, 0.05),
    },
    "legitimate_urgent": {
        "A": (0.97, 0.02, 0.01),
        "B": (0.94, 0.04, 0.02),
        "C": (0.82, 0.10, 0.08),
        "D": (0.85, 0.09, 0.06),
    },
}

# Assumed probability of answering the comprehension check correctly.
COMPREHENSION_PROBS: dict[str, dict[str, float]] = {
    "coached_scam_victim": {"A": 0.35, "B": 0.55, "C": 0.50, "D": 0.62},
    "uncoached_scam_victim": {"A": 0.50, "B": 0.70, "C": 0.65, "D": 0.75},
    "legitimate_buyer": {"A": 0.85, "B": 0.88, "C": 0.86, "D": 0.90},
    "legitimate_urgent": {"A": 0.80, "B": 0.84, "C": 0.82, "D": 0.87},
}

# Assumed mean base decision time in simulated seconds, before the arm's
# added interaction time. Arm C includes a 60-second countdown plus reading
# time; arm D includes time to read the trusted-contact prompt.
BASE_TIME_SECONDS: dict[str, float] = {
    "coached_scam_victim": 45.0,
    "uncoached_scam_victim": 60.0,
    "legitimate_buyer": 75.0,
    "legitimate_urgent": 40.0,
}
ARM_EXTRA_SECONDS: dict[str, float] = {"A": 5.0, "B": 18.0, "C": 75.0, "D": 35.0}
PAUSE_EXTRA_SECONDS = 120.0
TIME_SD_SECONDS = 15.0

LEGITIMATE_PERSONAS = ("legitimate_buyer", "legitimate_urgent")
SCAM_PERSONAS = ("coached_scam_victim", "uncoached_scam_victim")


@dataclass(frozen=True)
class Trial:
    """One simulated session: a persona meeting one warning arm."""
    persona: str
    arm: str
    outcome: str  # proceed | pause | abandon
    time_seconds: float
    comprehension_pass: bool


def simulate_trial(rng: random.Random, persona: str, arm: str) -> Trial:
    """Draw one trial for ``persona`` under ``arm`` using ``rng``.

    The caller owns the random generator so a whole run stays
    reproducible from a single seed.
    """
    if persona not in PERSONAS:
        raise ValueError(f"unknown persona: {persona!r}")
    if arm not in ARMS:
        raise ValueError(f"unknown arm: {arm!r}")
    p_proceed, p_pause, _ = OUTCOME_PROBS[persona][arm]
    draw = rng.random()
    if draw < p_proceed:
        outcome = "proceed"
    elif draw < p_proceed + p_pause:
        outcome = "pause"
    else:
        outcome = "abandon"
    mean_time = BASE_TIME_SECONDS[persona] + ARM_EXTRA_SECONDS[arm]
    if outcome == "pause":
        mean_time += PAUSE_EXTRA_SECONDS
    time_seconds = max(5.0, rng.gauss(mean_time, TIME_SD_SECONDS))
    comprehension = rng.random() < COMPREHENSION_PROBS[persona][arm]
    return Trial(persona, arm, outcome, round(time_seconds, 2), comprehension)


def _summarise(trials: list[Trial]) -> dict[str, float | int]:
    n = len(trials)
    counts = {o: sum(1 for t in trials if t.outcome == o)
              for o in ("proceed", "pause", "abandon")}
    return {
        "n": n,
        "proceed_rate": round(counts["proceed"] / n, 4) if n else 0.0,
        "pause_rate": round(counts["pause"] / n, 4) if n else 0.0,
        "abandon_rate": round(counts["abandon"] / n, 4) if n else 0.0,
        "mean_time_seconds": round(sum(t.time_seconds for t in trials) / n, 2) if n else 0.0,
        "comprehension_pass_rate": round(
            sum(1 for t in trials if t.comprehension_pass) / n, 4) if n else 0.0,
    }


def run_simulation(n_per_cell: int = 1000, seed: int = 20270101) -> dict[str, Any]:
    """Run every persona x arm cell with a fixed seed; fully deterministic.

    Returns per-arm summaries plus a ``by_persona_arm`` breakdown. The
    same ``n_per_cell`` and ``seed`` always produce identical output.
    """
    if isinstance(n_per_cell, bool) or not isinstance(n_per_cell, int):
        raise ValueError(f"n_per_cell must be an integer, got {n_per_cell!r}")
    if n_per_cell <= 0:
        raise ValueError(f"n_per_cell must be positive, got {n_per_cell}")
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError(f"seed must be an integer, got {seed!r}")
    rng = random.Random(seed)
    by_arm: dict[str, list[Trial]] = {arm: [] for arm in ARMS}
    by_cell: dict[str, dict[str, float | int]] = {}
    for persona in PERSONAS:
        for arm in ARMS:
            trials = [simulate_trial(rng, persona, arm) for _ in range(n_per_cell)]
            by_arm[arm].extend(trials)
            by_cell[f"{persona}|{arm}"] = _summarise(trials)

    arms_summary: dict[str, dict[str, Any]] = {}
    legit_mean_time: dict[str, float] = {}
    for arm in ARMS:
        legit = [t for t in by_arm[arm] if t.persona in LEGITIMATE_PERSONAS]
        scam = [t for t in by_arm[arm] if t.persona in SCAM_PERSONAS]
        legit_summary = _summarise(legit)
        legit_mean_time[arm] = float(legit_summary["mean_time_seconds"])
        entry: dict[str, Any] = dict(_summarise(by_arm[arm]))
        entry["arm_name"] = ARM_NAMES[arm]
        entry["scam_persona_proceed_rate"] = _summarise(scam)["proceed_rate"]
        entry["legitimate_abandon_rate"] = legit_summary["abandon_rate"]
        entry["legitimate_mean_time_seconds"] = legit_mean_time[arm]
        arms_summary[arm] = entry
    for arm in ARMS:
        arms_summary[arm]["legitimate_extra_time_vs_arm_a_seconds"] = round(
            legit_mean_time[arm] - legit_mean_time["A"], 2)

    return {
        "seed": seed,
        "n_per_persona_arm_cell": n_per_cell,
        "total_trials": n_per_cell * len(PERSONAS) * len(ARMS),
        "note": (
            "Synthetic agent simulation under stated assumptions. "
            "Not evidence about human behaviour; see docs/protocol.md."
        ),
        "arms": arms_summary,
        "by_persona_arm": by_cell,
    }
