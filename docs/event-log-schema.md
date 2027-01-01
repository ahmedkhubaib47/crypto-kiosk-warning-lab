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
| `arm_selected` | Arm chosen by button or `?arm=` parameter | `arm`, `source` |
| `amount_entered` | Continue pressed on the entry screen | `amount_usd` |
| `wallet_address_pasted` | Text pasted into the wallet field | none |
| `wallet_address_entered` | Wallet field value committed | `length` only; the address itself is never logged |
| `intervention_shown` | Arm screen displayed | `arm` |
| `coaching_question_answered` | Arm B yes/no answer | `answer` |
| `countdown_completed` | Arm C countdown finished | `demo_seconds` |
| `trusted_contact_checked` | Arm D check confirmed | none |
| `decision` | Proceed, pause, or cancel chosen | `decision`; `via` when cancelled |
| `comprehension_check_shown` | Comprehension question displayed | none |
| `comprehension_answered` | Comprehension question answered | `correct` (boolean) |
| `event_log_downloaded` | Log download requested | `event_count` |

## Privacy notes

Wallet addresses, names, and contact details are never written to the log.
Amounts appear only as entered in the simulated demo. A human study would
need its own data-management plan under the ethics gate in
`docs/ethics-irb-gate.md`.
