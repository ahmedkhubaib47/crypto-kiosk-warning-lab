---
license: cc-by-4.0
task_categories:
  - text-classification
language:
  - en
size_categories:
  - n<1K
pretty_name: Crypto Kiosk Warning Lab seed scenarios
tags:
  - fraud-prevention
  - crypto-kiosk
  - synthetic
  - warning-interventions
---

# Crypto Kiosk Warning Lab — seed scenarios

96 synthetic, labelled scenario rows for comparing crypto kiosk warning
interventions. Prepared for `akhubaib47/crypto-kiosk-warning-lab` as the
dataset companion to the code repository of the same name.

**Author:** Ahmed Khubaib — MS in Quantitative Risk Analysis and Management, Georgia State University (expected May 2027); BSc (Hons) Management Science, LUMS

## Contents

`data/seed_scenarios.csv`: 4 personas (coached scam victim, uncoached scam
victim, legitimate buyer, legitimate urgent) × 4 intervention arms (plain
warning banner, direct question, forced delay/countdown, trusted-contact
prompt) × 6 variants. Rows are generated deterministically by
`scripts/generate_seed.py` in the code repository.

Columns: `scenario_id`, `persona`, `arm`, `arm_name`, `amount_usd`,
`age_band`, `wallet_source`, `coaching_signal`, `urgency_signal`,
`fee_disclosed`, `risk_label` (`scam_induced` or `legitimate`),
`recommended_action` (`pause_and_verify` or `no_red_flags_found`), and
`comprehension_check`.

## Provenance and limits

Every row is synthetic and labelled by construction. No real person,
wallet, or transaction is represented, and no human behaviour was
measured. The dataset is for building and testing analysis code and for
planning a human study, not for training a detector and not as evidence
about people. Materials never describe a transaction as free of risk; the
strongest permitted wording is "no red flags found".

Context: the FBI IC3 reported more than 13,400 crypto kiosk complaints and
more than $388 million in losses in 2025, with more than half of
complainants over 50. Georgia HB 945 (in force July 1, 2026) and the
Forsyth County ordinance (adopted February 5, 2026) set warning and
operator requirements that the four arms are mapped against in the code
repository's `docs/policy-mapping.md`.

## Licensing

Dataset: CC BY 4.0, as declared in the card metadata. Code in the
companion repository: MIT. This split is the recommended arrangement,
pending the author's final call.

## Future demo

A Hugging Face Space wrapping the single-file kiosk simulator
(`demo/kiosk.html` in the code repository) is a possible future option. It
is not part of this dataset release.
