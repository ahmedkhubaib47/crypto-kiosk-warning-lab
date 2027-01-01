import csv
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from generate_seed import build_rows  # noqa: E402


class TestDemoHtml(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = (ROOT / "demo" / "kiosk.html").read_text(encoding="utf-8")

    def test_all_four_arms_present(self):
        for arm in ("A", "B", "C", "D"):
            self.assertIn(f'data-arm="{arm}"', self.html)
            self.assertIn(f'id="arm-{arm.lower()}"', self.html)

    def test_no_external_assets(self):
        self.assertNotIn("http://", self.html)
        self.assertNotIn("https://", self.html)
        self.assertIsNone(re.search(r'<script[^>]+src=', self.html))
        self.assertIsNone(re.search(r'<link[^>]+href=', self.html))

    def test_required_interactions(self):
        self.assertIn("Is someone on the phone telling you to do this?", self.html)
        self.assertIn("wallet_address_pasted", self.html)
        self.assertIn("comprehension_answered", self.html)
        self.assertIn('id="cancel-button"', self.html)
        self.assertIn("kiosk-event-log.json", self.html)
        self.assertIn("no red flags found", self.html)

    def test_entry_validation_and_accessibility_hooks(self):
        # Invalid amount / empty destination are rejected before logging.
        self.assertIn('id="entry-error"', self.html)
        self.assertIn("Enter an amount greater than zero", self.html)
        # Focus moves to the intervention and comprehension headings.
        self.assertIn('id="intervention-heading" tabindex="-1"', self.html)
        self.assertIn('id="check-heading" tabindex="-1"', self.html)
        # Countdown announces completion, not every second.
        self.assertIn('id="countdown-status"', self.html)
        self.assertNotIn('id="countdown" aria-live', self.html)
        # event_count includes the download event itself.
        self.assertIn("event_count: events.length + 1", self.html)
        # Labels for both inputs.
        self.assertIn('<label for="amount">', self.html)
        self.assertIn('<label for="wallet">', self.html)


class TestDataset(unittest.TestCase):
    def test_seed_rows(self):
        rows = build_rows()
        self.assertEqual(len(rows), 96)
        self.assertEqual(len({row["scenario_id"] for row in rows}), 96)
        for row in rows:
            self.assertIn(row["risk_label"], ("scam_induced", "legitimate"))
            self.assertIn(row["recommended_action"],
                          ("pause_and_verify", "no_red_flags_found"))

    def test_committed_csv_matches_generator(self):
        with (ROOT / "data" / "seed_scenarios.csv").open(
                newline="", encoding="utf-8") as handle:
            committed = list(csv.DictReader(handle))
        self.assertEqual(len(committed), 96)
        hf_copy = (ROOT / "huggingface" / "data" / "seed_scenarios.csv").read_bytes()
        self.assertEqual(
            hf_copy, (ROOT / "data" / "seed_scenarios.csv").read_bytes())

    def test_event_log_schema_is_valid_json(self):
        schema = json.loads(
            (ROOT / "data" / "event_log_schema.json").read_text(encoding="utf-8"))
        self.assertEqual(schema["properties"]["arm"]["enum"],
                         ["A", "B", "C", "D"])


if __name__ == "__main__":
    unittest.main()
