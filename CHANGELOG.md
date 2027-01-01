# Changelog

## Unreleased

- `pyproject.toml` packaging (src layout, no runtime dependencies) with a
  `crypto-kiosk-warning-lab` console script (`simulation`, `power`,
  `analyze-log`, `validate-scenarios`); the `scripts/` wrappers call the
  same code.
- Input validation in `crypto_kiosk_warning_lab.validation`: scenario CSV
  rows and demo event logs fail loudly naming the row/event and field.
  `scripts/analyze_event_log.py` validates and summarises a downloaded
  log; `examples/sample_event_log.json` is a synthetic session to try.
- Power analysis rejects out-of-range alpha/power values, and its
  effect-size table adapts to the chosen baseline instead of failing when
  a default target is at or above it. Invalid CLI arguments now exit with
  a message instead of a traceback.
- Demo fixes: invalid amount or empty destination is rejected before
  anything is logged; switching arms resets the intervention; focus moves
  to the intervention and comprehension headings; the countdown announces
  completion instead of every second; `event_count` includes the download
  event itself.
- Issue and pull-request templates and a code of conduct.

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
