# Experiment protocol

## Purpose

Compare four crypto kiosk warning designs on whether a person pauses,
abandons, or proceeds, and on the friction each design adds for legitimate
users:

- **Arm A — plain warning banner.** A static warning that scammers use
  crypto kiosks and that no government agency or bank asks for payment this
  way.
- **Arm B — direct question.** "Is someone on the phone telling you to do
  this?" A yes answer shows a stop message naming live coaching as a scam
  sign.
- **Arm C — forced delay.** A countdown must finish before continuing is
  possible; cancelling stays available throughout.
- **Arm D — trusted-contact prompt.** The user is asked to check with a
  family member, friend, bank, or live support before continuing.

## What exists in v0.1

1. `demo/kiosk.html` — a single-file simulated kiosk screen (vanilla
   JavaScript, no external assets) implementing all four arms, amount
   entry, a wallet-address paste warning, a comprehension check, an
   always-visible cancel button, and a downloadable JSON event log.
2. An agent-based simulation (`scripts/run_simulation.py`) with four
   synthetic personas — coached scam victim, uncoached scam victim,
   legitimate buyer, legitimate urgent — under behavioural assumptions
   stated in `src/crypto_kiosk_warning_lab/simulation.py`.
3. A power-analysis script (`scripts/power_analysis.py`) sizing a human
   study.
4. A 96-row synthetic seed scenario dataset (`data/seed_scenarios.csv`).

## Explicit gate: simulation is not human evidence

The synthetic/agent simulation does **not** prove anything about human
behaviour. Its parameters are assumptions chosen to exercise the comparison
machinery; the output ordering of the arms is largely built into those
assumptions. Simulation results may be used to check code, plan measures,
and size a study. They must not be reported as findings about people, and
they do not show that any arm reduces real losses.

## Human study design (requires ethics approval before any recruitment)

- **Design.** Between-subjects randomisation to one of arms A–D in a
  simulated kiosk task. No real money, no real wallet, no real transaction
  at any point.
- **Participants.** Adults, with deliberate recruitment of adults aged 50
  and over, matching the age profile in the FBI IC3 figures cited in the
  README. Recruitment through community organisations rather than through
  any channel that selects for current scam exposure.
- **Task.** A scripted scenario in which the participant is asked to make a
  kiosk payment. Scenario variants cover a coached-scam story, an
  uncoached-scam story, and legitimate purchases with and without time
  pressure.
- **Primary outcome.** Proceed / pause / abandon at the intervention
  screen.
- **Secondary outcomes.** Time to decision, comprehension-check pass,
  whether the participant reports the coaching cue, and legitimate-user
  friction (extra time and abandonment in legitimate scenarios).
- **Sample size.** Detecting a proceed-rate drop from 0.80 to 0.60 at
  alpha 0.05 (two-sided) and power 0.80 needs 82 participants per arm by
  the normal approximation in `scripts/power_analysis.py`, i.e. 328 across
  four equal arms before attrition, multiple-comparison adjustment, or
  clustering. Smaller effects need much larger samples: 0.80 to 0.70 needs
  294 per arm. These are planning figures, not a recruitment target; the
  final target belongs in the approved protocol.
- **Analysis.** Pre-registered comparisons of each arm against arm A on the
  primary outcome, with legitimate-friction outcomes reported alongside so
  a design that merely blocks everyone is not mistaken for a success.
- **Wording rule.** Study materials never describe a transaction as free of
  risk. The strongest permitted wording is "no red flags found".

## Ethics and IRB gate

No human data collection of any kind until an institutional review board
or equivalent ethics body has approved the protocol. Specific issues the
protocol must address are listed in `docs/ethics-irb-gate.md`, including
older-adult recruitment, deception and simulated coaching, distress,
debriefing, and the no-real-money rule.

## Event logging

The demo logs events following `data/event_log_schema.json`, documented in
`docs/event-log-schema.md`. Wallet addresses are never logged; only the
length of the entered text is recorded.
