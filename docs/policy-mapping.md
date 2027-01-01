# Policy mapping

How the four warning arms relate to the two Georgia policy instruments
named in the README. This mapping is a design aid, not legal advice, and it
does not claim compliance with either instrument.

## Instruments

- **Forsyth County, Georgia ordinance** (adopted February 5, 2026):
  crypto kiosk operators need permits issued through the Sheriff's office,
  surveillance is required, warning signage must be displayed, and banks
  and credit unions are exempt.
- **Georgia HB 945** (in force July 1, 2026): warning requirements,
  transaction limits of $2,500 per day for new customers and $10,000 for
  existing customers, an 18% fee cap, and refund conditions.

## Mapping

| Requirement area | Arm A: banner | Arm B: direct question | Arm C: forced delay | Arm D: trusted contact |
| --- | --- | --- | --- | --- |
| On-screen / posted warnings (Forsyth signage; HB 945 warnings) | Directly implements a warning display | Extends a warning into an interactive question | Adds waiting time after a warning | Adds a human check after a warning |
| Coaching detection | Not addressed | Asks about live phone coaching explicitly | Gives time for coaching to break down, but does not detect it | A trusted contact can surface coaching the user does not report |
| Transaction limits ($2,500 new / $10,000 existing per day, HB 945) | Not addressed; limits are an operator control, not a warning design | Not addressed | Delay complements limits by slowing repeat transactions | Not addressed |
| Fee cap (18%, HB 945) | Not addressed; fee disclosure is shown in the scenario data as `fee_disclosed` | Not addressed | Not addressed | Not addressed |
| Refund conditions (HB 945) | Not addressed | A recorded yes answer could support a later refund claim; the demo logs the answer | Countdown and cancel events create a time-stamped record | A recorded check creates a time-stamped record |
| Permits and surveillance (Forsyth) | Operator-level requirements; outside kiosk screen design | Same | Same | Live support overlaps with surveillance only in that a human is involved |
| Bank / credit union exemption (Forsyth) | Arms are designed for non-exempt kiosk operators | Same | Same | Same |

## Reading the mapping

- Arms A and B speak to the warning requirements both instruments impose.
  Arm B is the only arm that asks about the coaching pattern directly.
- Arm C and arm D go beyond display requirements: they add friction or a
  human check. Whether that extra friction is acceptable for legitimate
  users is an empirical question the protocol in `docs/protocol.md` is
  designed to measure; v0.1 does not answer it.
- Limits, fee caps, refunds, permits, and surveillance are operator or
  regulatory controls. No warning design substitutes for them, and this
  project does not evaluate them.
- Event logs (see `docs/event-log-schema.md`) are the artefact that could
  connect a warning design to refund or complaint processes, because they
  record what was shown, what was answered, and when.
