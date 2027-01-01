import copy
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from generate_seed import build_rows  # noqa: E402

from crypto_kiosk_warning_lab.validation import (  # noqa: E402
    load_event_log,
    load_scenarios,
    summarise_event_log,
    validate_event_log,
    validate_scenario_rows,
)


def valid_event(**overrides):
    event = {
        "schema_version": "1.0",
        "session_id": "demo-session",
        "arm": "B",
        "event_type": "decision",
        "elapsed_ms": 1000,
        "detail": {"decision": "pause"},
    }
    event.update(overrides)
    return event


class TestScenarioValidation(unittest.TestCase):
    def test_seed_dataset_validates(self):
        rows = load_scenarios(ROOT / "data" / "seed_scenarios.csv")
        self.assertEqual(len(rows), 96)
        self.assertEqual(len(validate_scenario_rows(build_rows())), 96)

    def test_bad_value_names_row_and_field(self):
        rows = build_rows()
        rows[3] = dict(rows[3], arm="E")
        with self.assertRaisesRegex(ValueError, r"scenario row 4.*'arm'"):
            validate_scenario_rows(rows)

    def test_arm_name_must_match_arm(self):
        rows = build_rows()
        rows[0] = dict(rows[0], arm_name="direct_question")
        with self.assertRaisesRegex(ValueError, r"'arm_name'"):
            validate_scenario_rows(rows)

    def test_action_must_match_risk_label(self):
        rows = build_rows()
        rows[0] = dict(rows[0], recommended_action="no_red_flags_found")
        with self.assertRaisesRegex(ValueError, r"'recommended_action'"):
            validate_scenario_rows(rows)

    def test_missing_and_extra_fields_fail(self):
        rows = build_rows()
        incomplete = dict(rows[0])
        del incomplete["persona"]
        with self.assertRaisesRegex(ValueError, r"missing fields \['persona'\]"):
            validate_scenario_rows([incomplete])
        with self.assertRaisesRegex(ValueError, r"unexpected fields"):
            validate_scenario_rows([dict(rows[0], notes="x")])

    def test_duplicate_id_and_bad_amount_fail(self):
        rows = build_rows()
        with self.assertRaisesRegex(ValueError, r"'scenario_id' is duplicated"):
            validate_scenario_rows([rows[0], rows[0]])
        with self.assertRaisesRegex(ValueError, r"'amount_usd'"):
            validate_scenario_rows([dict(rows[0], amount_usd=-5)])
        with self.assertRaisesRegex(ValueError, r"no rows"):
            validate_scenario_rows([])


class TestEventLogValidation(unittest.TestCase):
    def test_sample_log_validates_and_summarises(self):
        events = load_event_log(ROOT / "examples" / "sample_event_log.json")
        summary = summarise_event_log(events)
        self.assertEqual(summary["event_count"], 8)
        self.assertEqual(summary["arms_seen"], ["B"])
        self.assertEqual(summary["wallet_pastes"], 1)
        self.assertEqual(summary["first_decision"], "abandon")
        self.assertIsNone(summary["comprehension_correct"])

    def test_first_decision_is_the_outcome(self):
        events = [
            valid_event(detail={"decision": "proceed"}),
            valid_event(elapsed_ms=2000,
                        detail={"decision": "abandon", "via": "cancel_button"}),
        ]
        summary = summarise_event_log(validate_event_log(events))
        self.assertEqual(summary["first_decision"], "proceed")
        self.assertEqual(summary["decision_events"], 2)

    def test_bad_event_names_index_and_field(self):
        events = [valid_event(), valid_event(arm="Z")]
        with self.assertRaisesRegex(ValueError, r"event 1.*'arm'"):
            validate_event_log(events)

    def test_detail_keys_are_exact_per_event_type(self):
        with self.assertRaisesRegex(ValueError, r"'detail'.*missing keys"):
            validate_event_log([valid_event(detail={})])
        with self.assertRaisesRegex(ValueError, r"'detail'.*unexpected keys"):
            validate_event_log(
                [valid_event(detail={"decision": "pause", "wallet": "x"})])

    def test_field_types_are_checked(self):
        cases = [
            valid_event(schema_version="2.0"),
            valid_event(session_id=""),
            valid_event(elapsed_ms=-1),
            valid_event(elapsed_ms=True),
            valid_event(event_type="amount_entered",
                        detail={"amount_usd": 0}),
            valid_event(event_type="comprehension_answered",
                        detail={"correct": "yes"}),
            valid_event(event_type="wallet_address_entered",
                        detail={"length": -1}),
        ]
        for event in cases:
            with self.subTest(event=event):
                with self.assertRaises(ValueError):
                    validate_event_log([copy.deepcopy(event)])

    def test_log_must_be_a_non_empty_array(self):
        with self.assertRaisesRegex(ValueError, r"JSON array"):
            validate_event_log({"event_type": "decision"})
        with self.assertRaisesRegex(ValueError, r"no events"):
            validate_event_log([])


if __name__ == "__main__":
    unittest.main()
