# Ethics and IRB gate

This project is at the simulation stage. Nothing in v0.1 involves human
participants, real money, real wallets, or real transactions.

## Gate

No recruitment, no human data collection, and no field deployment of any
warning arm until all of the following hold:

1. An institutional review board or equivalent ethics body has approved a
   written protocol covering the items below.
2. The protocol, outcomes, and analysis plan are recorded before data
   collection begins.
3. Consent materials state plainly that the kiosk is simulated and that no
   money moves.

## Issues the protocol must address

- **Older-adult recruitment.** The population most affected by kiosk scams
  is also the population the study most needs to include. Recruitment must
  avoid pressure, allow a trusted person to be present, use large-print
  materials, and screen for capacity to consent without excluding people
  merely for age.
- **Deception and simulated coaching.** Testing a coached-victim scenario
  requires some form of scripted pressure. The protocol must justify the
  minimum deception needed, cap its intensity and duration, give an
  unambiguous stop signal, and debrief every participant, including
  explaining the scam pattern in plain language.
- **Distress.** Participants may recognise a real experience of their own
  in the scenario. The protocol needs a distress plan, a pause/stop rule,
  and signposting to support and reporting channels.
- **No real money.** Simulated balances only. Participants must never be
  asked to use their own funds, cards, wallets, or credentials, and the
  study must not collect wallet addresses.
- **Privacy.** Event logs record decisions and timings, not wallet
  addresses or contact details. Any trusted-contact step in a study uses a
  study-provided contact, not the participant's family.
- **Wording.** Materials never describe a transaction as free of risk; the
  strongest permitted wording is "no red flags found". Participants must
  not leave believing a warning screen can certify a transaction.
- **Benefit and burden.** Legitimate-user friction is measured and
  reported, so a design that protects by blocking everyone is visible as
  such rather than counted as a success.

## What simulation can and cannot do

Agent simulation under stated assumptions can check code, compare measures,
and size a study. It cannot establish that any arm changes human
behaviour, reduces losses, or is acceptable to older adults. Those claims
require the approved human study described in `docs/protocol.md`.
