# Crypto Kiosk Warning Lab

[![CI](https://github.com/ahmedkhubaib47/crypto-kiosk-warning-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/ahmedkhubaib47/crypto-kiosk-warning-lab/actions/workflows/ci.yml)

A simulated crypto kiosk for comparing four warning interventions, with a
deterministic agent-based simulation, a sample-size calculator for a future
human study, and a synthetic seed scenario dataset.

**Author:** Ahmed Khubaib — MS in Quantitative Risk Analysis and Management, Georgia State University (expected May 2027); BSc (Hons) Management Science, LUMS

## Why this exists

Crypto kiosks are a documented channel for scam-induced payments. The FBI
Internet Crime Complaint Center (IC3) reported more than 13,400 crypto
kiosk complaints and more than $388 million in losses in 2025, with more
than half of complainants over 50. Georgia policy has started to respond:
Forsyth County adopted a kiosk ordinance on February 5, 2026 (operator
permits through the Sheriff's office, surveillance, warning signage, banks
and credit unions exempt), and Georgia HB 945 takes effect July 1, 2026
(warning requirements, $2,500 per day new-customer and $10,000 existing-
customer limits, an 18% fee cap, and refund conditions).

Warnings are required, but which warning design actually changes behaviour
at the screen — and at what cost to legitimate users — is an empirical
question. This lab builds the apparatus to ask it properly.

## The four arms

| Arm | Design |
| --- | --- |
| A | Plain warning banner |
| B | Direct question: "Is someone on the phone telling you to do this?" |
| C | Forced delay / countdown with a visible cancel path |
| D | Trusted-contact / live-support prompt |

## Quickstart

Python 3.10 or later, standard library only. No installation step.

```bash
python3 scripts/generate_seed.py     # regenerate the 96-row seed dataset
python3 scripts/run_simulation.py    # agent simulation -> results/simulation_summary.json
python3 scripts/power_analysis.py    # sample size per arm + effect-size table
python3 -m unittest discover -s tests -v
```

Open `demo/kiosk.html` in any browser for the simulated kiosk. It is a
single file with no external assets; select an arm with the buttons or
with a query parameter such as `demo/kiosk.html?arm=B`. The cancel button
stays visible throughout, pasting a wallet address triggers a warning, a
comprehension check follows a proceed decision, and the session event log
downloads as JSON (schema: `docs/event-log-schema.md`). Use made-up text
for the destination address; never enter a real wallet address.

Installing the package is optional. `pip install -e .` provides the same
commands as one console script, plus the importable
`crypto_kiosk_warning_lab` package:

```bash
crypto-kiosk-warning-lab simulation     # same as scripts/run_simulation.py
crypto-kiosk-warning-lab power          # same as scripts/power_analysis.py
crypto-kiosk-warning-lab analyze-log examples/sample_event_log.json
crypto-kiosk-warning-lab validate-scenarios data/seed_scenarios.csv
```

## Simulation output (v0.1, seed 20270101)

1,000 trials per persona × arm cell, 16,000 trials in total. Personas:
coached scam victim, uncoached scam victim, legitimate buyer, legitimate
urgent. Every parameter is a stated assumption in
`src/crypto_kiosk_warning_lab/simulation.py`.

| Arm | Proceed | Pause | Abandon | Mean time (s) | Comprehension pass | Scam-persona proceed | Legitimate abandon | Legitimate extra time vs A (s) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 0.902 | 0.047 | 0.051 | 65.4 | 0.622 | 0.839 | 0.013 | 0.0 |
| B | 0.795 | 0.112 | 0.093 | 86.4 | 0.753 | 0.659 | 0.024 | 15.9 |
| C | 0.707 | 0.157 | 0.136 | 148.3 | 0.719 | 0.573 | 0.073 | 77.2 |
| D | 0.683 | 0.168 | 0.149 | 110.4 | 0.784 | 0.512 | 0.064 | 37.4 |

Read this table as a check that the machinery runs and reports the
intended trade-off (protection against scam-persona proceeds versus
legitimate-user friction), not as a finding. The ordering is largely built
into the assumptions. See Limitations.

## Power analysis

`scripts/power_analysis.py` uses the normal approximation for two
independent proportions (equal group sizes, two-sided alpha). Headline
case: detecting a proceed-rate drop from 0.80 to 0.60 at alpha 0.05 and
power 0.80 requires **82 participants per arm** (164 for two arms, 328
across four equal arms, before attrition or multiple-comparison
adjustment). A smaller drop, 0.80 to 0.70, requires 294 per arm. The
script prints the full effect-size table and accepts `--baseline`,
`--target`, `--alpha`, and `--power`.

## Dataset

`data/seed_scenarios.csv` holds 96 synthetic, labelled scenario rows
(4 personas × 4 arms × 6 variants), generated deterministically by
`scripts/generate_seed.py`. No real person, wallet, or transaction is
represented.

| Column | Meaning |
| --- | --- |
| `scenario_id` | `CKW-001` to `CKW-096` |
| `persona` | One of the four synthetic personas |
| `arm`, `arm_name` | Intervention arm A–D and its design name |
| `amount_usd` | Simulated transaction amount |
| `age_band` | Simulated user age band |
| `wallet_source` | `pasted_from_message` or `own_wallet_qr` |
| `coaching_signal` | `caller_on_phone` or `none_observed` |
| `urgency_signal` | `high` or `low` |
| `fee_disclosed` | Whether the fee was disclosed (`yes` in v0.1) |
| `risk_label` | `scam_induced` or `legitimate`, by construction |
| `recommended_action` | `pause_and_verify` or `no_red_flags_found` |
| `comprehension_check` | The comprehension question text |

The seed dataset is published on Hugging Face:
https://huggingface.co/datasets/akhubaib47/crypto-kiosk-warning-lab
(card and identical data copy in `huggingface/`). A
Hugging Face Space wrapping `demo/kiosk.html` is a possible future demo
route; it is not part of v0.1.

## Worked example: adapt it to your own warning

1. **Your own wording.** Copy `demo/kiosk.html` and edit the arm section
   you want to change (`id="arm-a"` to `id="arm-d"`). For example, replace
   the arm B question text inside `id="arm-b"` with your candidate wording,
   keep the yes/no buttons and their `id`s, and open the file with
   `?arm=B`. The event log records the same event types, so sessions stay
   comparable. Keep the wording rule: never describe a transaction as
   free of risk; the strongest permitted wording is "no red flags found".
2. **Analyse a session log.** Download the log from the demo, then:

   ```bash
   python3 scripts/analyze_event_log.py path/to/kiosk-event-log.json
   ```

   The log is validated against `docs/event-log-schema.md` first;
   violations fail naming the event index and field. The summary reports
   the arm, event counts, wallet pastes, the first decision (the session
   outcome), and the comprehension result. A synthetic session to try
   immediately is in `examples/sample_event_log.json`.
3. **Your own scenarios.** Build a CSV with the columns in the Dataset
   table below and check it before use:

   ```bash
   crypto-kiosk-warning-lab validate-scenarios your_scenarios.csv
   ```

   (or `crypto_kiosk_warning_lab.validation.load_scenarios` in Python).
   Violations fail naming the data row and field.
4. **Your own assumptions.** Persona and arm parameters live in
   `src/crypto_kiosk_warning_lab/simulation.py` (`OUTCOME_PROBS`,
   `COMPREHENSION_PROBS`, decision-time parameters). Edit them, rerun
   `scripts/run_simulation.py`, and state the rationale for the new
   values; they remain assumptions, not estimates. Adding a persona or
   arm also means extending `PERSONAS`/`ARMS` in
   `src/crypto_kiosk_warning_lab/__init__.py`, `ARM_NAMES`, the demo
   sections, and the schema enums, then regenerating the dataset and
   results.

## Design and methods

- **Demo** (`demo/kiosk.html`): vanilla HTML/CSS/JavaScript, large text,
  keyboard-focus visible, arm selectable by button or `?arm=`, wallet
  paste warning, arm C countdown shortened to 15 seconds for the demo,
  always-visible cancel, JSON event log download. Wallet addresses are
  never logged.
- **Simulation** (`src/crypto_kiosk_warning_lab/simulation.py`): each
  persona × arm cell has assumed proceed/pause/abandon probabilities, a
  comprehension-pass probability, and decision-time parameters (base time
  by persona, added time by arm, extra time when pausing). A fixed seed
  makes every run reproducible.
- **Metrics**: proceed, pause, and abandon rates; mean time to decision in
  simulated seconds; comprehension pass rate; scam-persona proceed rate;
  legitimate friction as legitimate abandon rate and legitimate mean time
  relative to arm A.
- **Power** (`src/crypto_kiosk_warning_lab/power.py`): normal
  approximation, pooled variance under the null, quantiles from
  `statistics.NormalDist`.

## Documentation

- `docs/protocol.md` — experiment protocol and human study design.
- `docs/policy-mapping.md` — arms mapped to Georgia HB 945 and the Forsyth
  County ordinance.
- `docs/ethics-irb-gate.md` — ethics/IRB gate before any human study.
- `docs/event-log-schema.md` — event log fields and privacy notes;
  machine-readable schema in `data/event_log_schema.json`.

## Limitations

- **Simulation is not evidence.** Agent parameters are assumptions, not
  estimates from human data. Nothing here shows that any arm changes real
  behaviour or reduces real losses. A human study needs ethics/IRB
  approval first; see `docs/ethics-irb-gate.md`.
- Personas are coarse. Real users vary in digital literacy, trust,
  eyesight, language, and pressure in ways four personas cannot capture.
- Decision times are simulated seconds from assumed distributions, not
  measured timings.
- The demo countdown is shortened to 15 seconds; a deployed delay is a
  policy and usability decision this project does not settle.
- The seed dataset is synthetic and labelled by construction. It is for
  building and testing analysis code, not for training a detector.
- Wording rule: materials never describe a transaction as free of risk.
  The strongest permitted wording is "no red flags found".

## Related work and policy

- FBI Internet Crime Complaint Center (IC3), 2025 crypto kiosk complaint
  and loss figures cited above.
- Forsyth County, Georgia, crypto kiosk ordinance, adopted February 5,
  2026: Sheriff-issued operator permits, surveillance, warning signage,
  bank and credit union exemption.
- Georgia HB 945, in force July 1, 2026: warnings, $2,500/day
  new-customer and $10,000 existing-customer limits, 18% fee cap, refund
  conditions.
- `docs/policy-mapping.md` maps each arm to these requirements and marks
  which requirements (limits, fee cap, permits, surveillance) no warning
  design addresses.

## Licensing

Code is under the MIT License (`LICENSE`). The seed dataset is under
CC BY 4.0 (see `huggingface/README.md`).

## How to cite

See `CITATION.cff`. Suggested citation: Ahmed Khubaib, *Crypto Kiosk
Warning Lab*, version 0.1.0, 2027.
