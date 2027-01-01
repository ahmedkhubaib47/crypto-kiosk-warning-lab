# Changelog

## 0.1.0 — 2027-01-01

Initial local release.

- Single-file simulated kiosk demo (`demo/kiosk.html`) with four warning
  arms, wallet-paste warning, comprehension check, always-visible cancel,
  and downloadable JSON event log.
- Deterministic agent-based simulation over four synthetic personas with
  stated behavioural assumptions; summary written to
  `results/simulation_summary.json`.
- Power-analysis script (normal approximation, two proportions); headline
  case 0.80 to 0.60 proceed rate at alpha 0.05, power 0.80 gives 82
  participants per arm.
- 96-row synthetic seed scenario dataset, generated deterministically, with
  a Hugging Face dataset card and data copy under `huggingface/`.
- Protocol, policy-mapping, ethics/IRB gate, and event-log schema
  documentation.
- Unit tests covering simulation determinism, power calculation, demo HTML
  structure, and dataset integrity.
