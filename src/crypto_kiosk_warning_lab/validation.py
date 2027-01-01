"""Schema validation for scenario CSV rows and demo event logs.

Validation fails loudly: every :class:`ValueError` names the row (scenario
CSV) or event index (event log) and the offending field, so a malformed
file can be fixed without guessing. The field lists here are the single
source of truth shared by ``scripts/generate_seed.py``, the tests, and the
documentation in ``docs/event-log-schema.md`` and the README dataset table.
"""

from __future__ import annotations

import csv
import json
import math
from collections.abc import Iterable, Mapping
from pathlib import Path
from typing import Any

from . import ARMS, PERSONAS
from .simulation import ARM_NAMES

SCENARIO_FIELDS = (
    "scenario_id",
    "persona",
    "arm",
    "arm_name",
    "amount_usd",
    "age_band",
    "wallet_source",
    "coaching_signal",
    "urgency_signal",
    "fee_disclosed",
    "risk_label",
    "recommended_action",
    "comprehension_check",
)

AGE_BANDS = ("40_49", "50_59", "60_69", "70_79", "80_plus")
WALLET_SOURCES = ("pasted_from_message", "own_wallet_qr")
COACHING_SIGNALS = ("caller_on_phone", "none_observed")
URGENCY_SIGNALS = ("high", "low")
FEE_DISCLOSED_VALUES = ("yes", "no")
RISK_LABELS = ("scam_induced", "legitimate")
# The recommended action is determined by the risk label by construction;
# a row that pairs them differently is a labelling error, not a variant.
ACTION_BY_RISK_LABEL = {
    "scam_induced": "pause_and_verify",
    "legitimate": "no_red_flags_found",
}

EVENT_LOG_FIELDS = (
    "schema_version",
    "session_id",
    "arm",
    "event_type",
    "elapsed_ms",
    "detail",
)
EVENT_TYPES = (
    "arm_selected",
    "amount_entered",
    "wallet_address_pasted",
    "wallet_address_entered",
    "intervention_shown",
    "coaching_question_answered",
    "countdown_completed",
    "trusted_contact_checked",
    "decision",
    "comprehension_check_shown",
    "comprehension_answered",
    "event_log_downloaded",
)
DECISIONS = ("proceed", "pause", "abandon")

# Required detail keys per event type; "decision" may also carry "via".
_DETAIL_REQUIRED: dict[str, tuple[str, ...]] = {
    "arm_selected": ("arm", "source"),
    "amount_entered": ("amount_usd",),
    "wallet_address_pasted": (),
    "wallet_address_entered": ("length",),
    "intervention_shown": ("arm",),
    "coaching_question_answered": ("answer",),
    "countdown_completed": ("demo_seconds",),
    "trusted_contact_checked": (),
    "decision": ("decision",),
    "comprehension_check_shown": (),
    "comprehension_answered": ("correct",),
    "event_log_downloaded": ("event_count",),
}
_DETAIL_OPTIONAL: dict[str, tuple[str, ...]] = {"decision": ("via",)}


def _fail(where: str, field: str, message: str) -> ValueError:
    return ValueError(f"{where}: field {field!r} {message}")


def _check_enum(where: str, field: str, value: Any, allowed: Iterable[str]) -> None:
    allowed = tuple(allowed)
    if value not in allowed:
        raise _fail(where, field, f"must be one of {list(allowed)}, got {value!r}")


def validate_scenario_rows(rows: Iterable[Mapping[str, Any]]) -> list[dict[str, Any]]:
    """Validate scenario rows (e.g. from ``csv.DictReader``); return them as dicts.

    Row numbers in error messages are 1-based data rows, so row 1 is the
    first row under the CSV header (line 2 of the file).
    """
    validated: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    for index, row in enumerate(rows, start=1):
        where = f"scenario row {index}"
        if not isinstance(row, Mapping):
            raise ValueError(f"{where}: expected a mapping, got {type(row).__name__}")
        keys = set(row)
        if keys != set(SCENARIO_FIELDS):
            missing = sorted(set(SCENARIO_FIELDS) - keys)
            extra = sorted(keys - set(SCENARIO_FIELDS))
            parts = []
            if missing:
                parts.append(f"missing fields {missing}")
            if extra:
                parts.append(f"unexpected fields {extra}")
            raise ValueError(f"{where}: " + "; ".join(parts))
        scenario_id = row["scenario_id"]
        if not isinstance(scenario_id, str) or not scenario_id.strip():
            raise _fail(where, "scenario_id", f"must be a non-empty string, got {scenario_id!r}")
        if scenario_id in seen_ids:
            raise _fail(where, "scenario_id", f"is duplicated: {scenario_id!r}")
        seen_ids.add(scenario_id)
        _check_enum(where, "persona", row["persona"], PERSONAS)
        _check_enum(where, "arm", row["arm"], ARMS)
        expected_arm_name = ARM_NAMES[row["arm"]]
        if row["arm_name"] != expected_arm_name:
            raise _fail(
                where, "arm_name",
                f"must be {expected_arm_name!r} for arm {row['arm']!r}, "
                f"got {row['arm_name']!r}",
            )
        amount = row["amount_usd"]
        try:
            amount_value = float(amount)
        except (TypeError, ValueError):
            raise _fail(where, "amount_usd", f"must be a number, got {amount!r}") from None
        if isinstance(amount, bool) or not math.isfinite(amount_value) or amount_value <= 0:
            raise _fail(where, "amount_usd", f"must be positive, got {amount!r}")
        _check_enum(where, "age_band", row["age_band"], AGE_BANDS)
        _check_enum(where, "wallet_source", row["wallet_source"], WALLET_SOURCES)
        _check_enum(where, "coaching_signal", row["coaching_signal"], COACHING_SIGNALS)
        _check_enum(where, "urgency_signal", row["urgency_signal"], URGENCY_SIGNALS)
        _check_enum(where, "fee_disclosed", row["fee_disclosed"], FEE_DISCLOSED_VALUES)
        _check_enum(where, "risk_label", row["risk_label"], RISK_LABELS)
        _check_enum(
            where, "recommended_action", row["recommended_action"],
            ACTION_BY_RISK_LABEL.values(),
        )
        expected_action = ACTION_BY_RISK_LABEL[row["risk_label"]]
        if row["recommended_action"] != expected_action:
            raise _fail(
                where, "recommended_action",
                f"must be {expected_action!r} when risk_label is "
                f"{row['risk_label']!r}, got {row['recommended_action']!r}",
            )
        check = row["comprehension_check"]
        if not isinstance(check, str) or not check.strip():
            raise _fail(where, "comprehension_check",
                        f"must be a non-empty string, got {check!r}")
        validated.append(dict(row))
    if not validated:
        raise ValueError("scenario data: no rows found")
    return validated


def load_scenarios(path: str | Path) -> list[dict[str, Any]]:
    """Load and validate a scenario CSV file."""
    path = Path(path)
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise ValueError(f"{path}: empty file, expected a header row")
        if tuple(reader.fieldnames) != SCENARIO_FIELDS:
            raise ValueError(
                f"{path}: header must be exactly {list(SCENARIO_FIELDS)}, "
                f"got {reader.fieldnames}"
            )
        return validate_scenario_rows(reader)


def _validate_detail(where: str, event_type: str, detail: Any) -> None:
    if not isinstance(detail, Mapping):
        raise _fail(where, "detail", f"must be an object, got {type(detail).__name__}")
    required = _DETAIL_REQUIRED[event_type]
    allowed = set(required) | set(_DETAIL_OPTIONAL.get(event_type, ()))
    missing = sorted(set(required) - set(detail))
    extra = sorted(set(detail) - allowed)
    if missing:
        raise _fail(where, "detail", f"for {event_type!r} is missing keys {missing}")
    if extra:
        raise _fail(where, "detail", f"for {event_type!r} has unexpected keys {extra}")
    if "arm" in detail:
        _check_enum(where, "detail.arm", detail["arm"], ARMS)
    if event_type == "arm_selected":
        _check_enum(where, "detail.source", detail["source"], ("button", "url_parameter"))
    elif event_type == "amount_entered":
        amount = detail["amount_usd"]
        if (isinstance(amount, bool) or not isinstance(amount, (int, float))
                or not math.isfinite(amount) or amount <= 0):
            raise _fail(where, "detail.amount_usd",
                        f"must be a positive number, got {amount!r}")
    elif event_type == "wallet_address_entered":
        length = detail["length"]
        if isinstance(length, bool) or not isinstance(length, int) or length < 0:
            raise _fail(where, "detail.length",
                        f"must be a non-negative integer, got {length!r}")
    elif event_type == "coaching_question_answered":
        _check_enum(where, "detail.answer", detail["answer"], ("yes", "no"))
    elif event_type == "countdown_completed":
        seconds = detail["demo_seconds"]
        if (isinstance(seconds, bool) or not isinstance(seconds, (int, float))
                or not math.isfinite(seconds) or seconds <= 0):
            raise _fail(where, "detail.demo_seconds",
                        f"must be a positive number, got {seconds!r}")
    elif event_type == "decision":
        _check_enum(where, "detail.decision", detail["decision"], DECISIONS)
        if "via" in detail:
            _check_enum(where, "detail.via", detail["via"], ("cancel_button",))
    elif event_type == "comprehension_answered":
        if not isinstance(detail["correct"], bool):
            raise _fail(where, "detail.correct",
                        f"must be a boolean, got {detail['correct']!r}")
    elif event_type == "event_log_downloaded":
        count = detail["event_count"]
        if isinstance(count, bool) or not isinstance(count, int) or count < 0:
            raise _fail(where, "detail.event_count",
                        f"must be a non-negative integer, got {count!r}")


def validate_event_log(events: Any) -> list[dict[str, Any]]:
    """Validate a parsed event log (a list of event objects); return it as dicts.

    Event indexes in error messages are 0-based, matching positions in the
    downloaded JSON array.
    """
    if not isinstance(events, list):
        raise ValueError(
            f"event log: expected a JSON array of events, got {type(events).__name__}")
    if not events:
        raise ValueError("event log: no events found")
    validated: list[dict[str, Any]] = []
    for index, event in enumerate(events):
        where = f"event {index}"
        if not isinstance(event, Mapping):
            raise ValueError(f"{where}: expected an object, got {type(event).__name__}")
        keys = set(event)
        if keys != set(EVENT_LOG_FIELDS):
            missing = sorted(set(EVENT_LOG_FIELDS) - keys)
            extra = sorted(keys - set(EVENT_LOG_FIELDS))
            parts = []
            if missing:
                parts.append(f"missing fields {missing}")
            if extra:
                parts.append(f"unexpected fields {extra}")
            raise ValueError(f"{where}: " + "; ".join(parts))
        if event["schema_version"] != "1.0":
            raise _fail(where, "schema_version",
                        f"must be '1.0', got {event['schema_version']!r}")
        session_id = event["session_id"]
        if not isinstance(session_id, str) or not session_id.strip():
            raise _fail(where, "session_id",
                        f"must be a non-empty string, got {session_id!r}")
        _check_enum(where, "arm", event["arm"], ARMS)
        _check_enum(where, "event_type", event["event_type"], EVENT_TYPES)
        elapsed = event["elapsed_ms"]
        if isinstance(elapsed, bool) or not isinstance(elapsed, int) or elapsed < 0:
            raise _fail(where, "elapsed_ms",
                        f"must be a non-negative integer, got {elapsed!r}")
        _validate_detail(where, event["event_type"], event["detail"])
        validated.append(dict(event))
    return validated


def load_event_log(path: str | Path) -> list[dict[str, Any]]:
    """Load and validate a downloaded event-log JSON file."""
    path = Path(path)
    try:
        events = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise ValueError(f"{path}: not valid JSON ({error})") from None
    return validate_event_log(events)


def summarise_event_log(events: list[dict[str, Any]]) -> dict[str, Any]:
    """Summarise a validated event log: arm, first decision, comprehension.

    The first ``decision`` event is the session outcome; later decision
    events (for example cancelling after proceeding in the demo) are
    counted in ``decision_events`` but do not replace the outcome.
    """
    counts: dict[str, int] = {}
    for event in events:
        counts[event["event_type"]] = counts.get(event["event_type"], 0) + 1
    decisions = [e for e in events if e["event_type"] == "decision"]
    comprehension = [e for e in events if e["event_type"] == "comprehension_answered"]
    return {
        "session_ids": sorted({e["session_id"] for e in events}),
        "arms_seen": sorted({e["arm"] for e in events}),
        "event_count": len(events),
        "events_by_type": dict(sorted(counts.items())),
        "duration_ms": max(e["elapsed_ms"] for e in events),
        "wallet_pastes": counts.get("wallet_address_pasted", 0),
        "decision_events": len(decisions),
        "first_decision": decisions[0]["detail"]["decision"] if decisions else None,
        "comprehension_correct": (
            comprehension[0]["detail"]["correct"] if comprehension else None
        ),
    }
