#!/usr/bin/env python3
"""Generate the deterministic synthetic seed scenario dataset.

96 rows: 4 personas x 4 intervention arms x 6 variants. Every row is
synthetic and labelled by construction; no real person, wallet, or
transaction is represented. Wallet strings are truncated illustrative
fragments, not usable addresses.

Writes data/seed_scenarios.csv and the Hugging Face copy at
huggingface/data/seed_scenarios.csv (identical bytes), overwriting both.
Rows are validated against the scenario schema before anything is written.

Usage:
    python3 scripts/generate_seed.py
"""

from __future__ import annotations

import argparse
import csv
import itertools
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from crypto_kiosk_warning_lab import ARMS, PERSONAS  # noqa: E402
from crypto_kiosk_warning_lab.simulation import ARM_NAMES  # noqa: E402
from crypto_kiosk_warning_lab.validation import (  # noqa: E402
    SCENARIO_FIELDS,
    validate_scenario_rows,
)

FIELDS = list(SCENARIO_FIELDS)

AGE_BANDS = ("50_59", "60_69", "70_79", "80_plus", "40_49", "60_69")
AMOUNTS = (250, 500, 1000, 2500, 5000, 9000)

PERSONA_TRAITS = {
    "coached_scam_victim": {
        "wallet_source": "pasted_from_message",
        "coaching_signal": "caller_on_phone",
        "urgency_signal": "high",
        "risk_label": "scam_induced",
        "recommended_action": "pause_and_verify",
    },
    "uncoached_scam_victim": {
        "wallet_source": "pasted_from_message",
        "coaching_signal": "none_observed",
        "urgency_signal": "high",
        "risk_label": "scam_induced",
        "recommended_action": "pause_and_verify",
    },
    "legitimate_buyer": {
        "wallet_source": "own_wallet_qr",
        "coaching_signal": "none_observed",
        "urgency_signal": "low",
        "risk_label": "legitimate",
        "recommended_action": "no_red_flags_found",
    },
    "legitimate_urgent": {
        "wallet_source": "own_wallet_qr",
        "coaching_signal": "none_observed",
        "urgency_signal": "high",
        "risk_label": "legitimate",
        "recommended_action": "no_red_flags_found",
    },
}

COMPREHENSION_CHECK = (
    "If someone told you to send this money and to keep it secret, "
    "what should you do before continuing?"
)


def build_rows() -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    counter = itertools.count(1)
    for persona in PERSONAS:
        traits = PERSONA_TRAITS[persona]
        for arm in ARMS:
            for variant in range(6):
                rows.append({
                    "scenario_id": f"CKW-{next(counter):03d}",
                    "persona": persona,
                    "arm": arm,
                    "arm_name": ARM_NAMES[arm],
                    "amount_usd": AMOUNTS[(variant + ARMS.index(arm)) % len(AMOUNTS)],
                    "age_band": AGE_BANDS[(variant + PERSONAS.index(persona)) % len(AGE_BANDS)],
                    "wallet_source": traits["wallet_source"],
                    "coaching_signal": traits["coaching_signal"],
                    "urgency_signal": traits["urgency_signal"],
                    "fee_disclosed": "yes",
                    "risk_label": traits["risk_label"],
                    "recommended_action": traits["recommended_action"],
                    "comprehension_check": COMPREHENSION_CHECK,
                })
    return rows


def write_csv(rows: list[dict[str, object]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="python3 scripts/generate_seed.py",
        description="Regenerate the deterministic 96-row synthetic seed "
                    "dataset, overwriting data/seed_scenarios.csv and "
                    "huggingface/data/seed_scenarios.csv.")
    parser.parse_args()
    rows = validate_scenario_rows(build_rows())
    targets = [
        ROOT / "data" / "seed_scenarios.csv",
        ROOT / "huggingface" / "data" / "seed_scenarios.csv",
    ]
    for target in targets:
        write_csv(rows, target)
        print(f"wrote {len(rows)} rows -> {target.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
