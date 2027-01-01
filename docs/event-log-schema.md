# Event log schema

`demo/kiosk.html` records one JSON object per event and offers the full
session log as a downloadable JSON array (`kiosk-event-log.json`). The
machine-readable schema is `data/event_log_schema.json`.

## Fields

| Field | Type | Meaning |
| --- | --- | --- |
| `schema_version` | string | Always `"1.0"` in v0.1 |
| `session_id` | string | Session identifier; `"demo-session"` in the demo |
| `arm` | string | Intervention arm: `A`, `B`, `C`, or `D` |
| `event_type` | string | One of the event types below |
| `elapsed_ms` | integer | Milliseconds since the page loaded |
| `detail` | object | Event-specific fields (below) |

## Event types

| Event type | When it fires | `detail` fields |
| --- | --- | --- |
| `arm_selected` | Arm chosen by button or `?arm=` parameter | `arm` (A–D), `source` (`button` or `url_parameter`) |
| `amount_entered` | Continue pressed with a valid amount and destination | `amount_usd` (positive number) |
| `wallet_address_pasted` | Text pasted into the wallet field | none |
| `wallet_address_entered` | Wallet field value committed | `length` (non-negative integer) only; the address itself is never logged |
| `intervention_shown` | Arm screen displayed | `arm` (A–D) |
| `coaching_question_answered` | Arm B yes/no answer | `answer` (`yes` or `no`) |
| `countdown_completed` | Arm C countdown finished | `demo_seconds` (positive number; 15 in the demo) |
| `trusted_contact_checked` | Arm D check confirmed | none |
| `decision` | Proceed, pause, or cancel chosen | `decision` (`proceed`, `pause`, or `abandon`); `via` (`cancel_button`) when cancelled |
| `comprehension_check_shown` | Comprehension question displayed | none |
| `comprehension_answered` | Comprehension question answered | `correct` (boolean) |
| `event_log_downloaded` | Log download requested | `event_count` (length of the downloaded array, including this event) |

## Privacy notes

Wallet addresses, names, and contact details are never written to the log.
Amounts appear only as entered in the simulated demo. A human study would
need its own data-management plan under the ethics gate in
`docs/ethics-irb-gate.md`.

## Analysing a log

`scripts/analyze_event_log.py` validates a downloaded log against this
schema and summarises the session (arm, event counts, wallet pastes, first
decision, comprehension result). Schema violations fail naming the event
index (0-based, matching the JSON array) and the field:

```bash
python3 scripts/analyze_event_log.py examples/sample_event_log.json
python3 scripts/analyze_event_log.py path/to/kiosk-event-log.json
```

The same checks are available in Python as
`crypto_kiosk_warning_lab.validation.load_event_log` and
`validate_event_log`. The first `decision` event is the session outcome;
later decision events (for example cancelling after proceeding in the
demo) remain in the log but do not replace it. `event_count` in
`event_log_downloaded` is the length of the downloaded array, including
the download event itself.
