#!/usr/bin/env python3
"""Validate and summarise a downloaded demo event log.

Usage:
    python3 scripts/analyze_event_log.py path/to/kiosk-event-log.json

The log is checked against docs/event-log-schema.md first; schema
violations fail naming the event index and field. Try it on the bundled
synthetic session: examples/sample_event_log.json.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from crypto_kiosk_warning_lab.cli import analyze_log_main  # noqa: E402


def main() -> int:
    return analyze_log_main(prog="python3 scripts/analyze_event_log.py")


if __name__ == "__main__":
    raise SystemExit(main())
