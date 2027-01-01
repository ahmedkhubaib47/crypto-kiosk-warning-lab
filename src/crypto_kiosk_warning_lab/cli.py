"""Command-line interface: simulation, power analysis, and data checks.

Installed as the ``crypto-kiosk-warning-lab`` console script with four
subcommands (``simulation``, ``power``, ``analyze-log``,
``validate-scenarios``). The wrappers in ``scripts/`` call the same
functions so the no-install quickstart and the installed command behave
identically. Invalid arguments exit with status 2 and a message naming
the problem, never a traceback.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from pathlib import Path

from .power import effect_size_table, sample_size_per_arm
from .simulation import run_simulation
from .validation import load_event_log, load_scenarios, summarise_event_log


def _simulation_parser(prog: str) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog=prog,
        description="Run the deterministic agent simulation and print/write "
                    "the summary. Synthetic agents under stated assumptions; "
                    "not human evidence.",
    )
    parser.add_argument("--n-per-cell", type=int, default=1000,
                        help="trials per persona x arm cell (default 1000)")
    parser.add_argument("--seed", type=int, default=20270101,
                        help="random seed (default 20270101)")
    parser.add_argument("--out", type=Path, default=None,
                        help="where to write the JSON summary "
                             "(default results/simulation_summary.json)")
    return parser


def simulation_main(argv: Sequence[str] | None = None,
                    default_out: Path | None = None,
                    prog: str = "crypto-kiosk-warning-lab simulation") -> int:
    """Run the simulation; ``default_out`` lets scripts/ anchor the path."""
    parser = _simulation_parser(prog)
    args = parser.parse_args(argv)
    out = args.out or default_out or Path("results/simulation_summary.json")
    try:
        summary = run_simulation(n_per_cell=args.n_per_cell, seed=args.seed)
    except ValueError as error:
        parser.error(str(error))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    print(f"seed={summary['seed']}  trials={summary['total_trials']}  "
          f"({summary['n_per_persona_arm_cell']} per persona x arm cell)")
    print("Synthetic agents under stated assumptions; not human evidence.")
    header = (f"{'arm':<4}{'proceed':>9}{'pause':>8}{'abandon':>9}"
              f"{'mean_s':>9}{'compreh.':>10}{'scam_proc':>11}"
              f"{'legit_aband':>12}{'legit_extra_s':>14}")
    print(header)
    for arm, entry in summary["arms"].items():
        print(f"{arm:<4}{entry['proceed_rate']:>9.3f}{entry['pause_rate']:>8.3f}"
              f"{entry['abandon_rate']:>9.3f}{entry['mean_time_seconds']:>9.1f}"
              f"{entry['comprehension_pass_rate']:>10.3f}"
              f"{entry['scam_persona_proceed_rate']:>11.3f}"
              f"{entry['legitimate_abandon_rate']:>12.3f}"
              f"{entry['legitimate_extra_time_vs_arm_a_seconds']:>14.1f}")
    try:
        shown = out.resolve().relative_to(Path.cwd())
    except ValueError:
        shown = out
    print(f"wrote {shown}")
    return 0


def _power_parser(prog: str) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog=prog,
        description="Sample size per arm for detecting a proceed-rate drop "
                    "between two arms. Normal approximation for two "
                    "independent proportions, equal group sizes, two-sided "
                    "alpha. Headline case: 0.80 -> 0.60 at alpha 0.05 and "
                    "power 0.80 needs 82 per arm.",
    )
    parser.add_argument("--baseline", type=float, default=0.80,
                        help="baseline proceed rate in (0, 1) (default 0.80)")
    parser.add_argument("--target", type=float, default=0.60,
                        help="target proceed rate in (0, 1), different from "
                             "baseline (default 0.60)")
    parser.add_argument("--alpha", type=float, default=0.05,
                        help="two-sided significance level in (0, 0.5) "
                             "(default 0.05)")
    parser.add_argument("--power", type=float, default=0.80,
                        help="statistical power in (0.5, 1) (default 0.80)")
    return parser


def power_main(argv: Sequence[str] | None = None,
               prog: str = "crypto-kiosk-warning-lab power") -> int:
    """Print the required sample size and an effect-size table.

    Table rows are targets below the baseline in 0.05 steps, so the table
    adapts when a lower baseline is given instead of failing on a target
    at or above it.
    """
    parser = _power_parser(prog)
    args = parser.parse_args(argv)
    try:
        n = sample_size_per_arm(args.baseline, args.target, args.alpha, args.power)
        table_targets = tuple(
            round(args.baseline - 0.05 * step, 10)
            for step in range(1, 7)
            if args.baseline - 0.05 * step > 0
        )
        rows = effect_size_table(args.baseline, targets=table_targets,
                                 alpha=args.alpha, power=args.power)
    except ValueError as error:
        parser.error(str(error))
    print(f"baseline={args.baseline:.2f} target={args.target:.2f} "
          f"alpha={args.alpha} (two-sided) power={args.power}")
    print(f"required n per arm: {n}")
    print(f"two-arm total: {2 * n}   four-arm total (equal arms): {4 * n}")
    print()
    print(f"Effect-size table at baseline {args.baseline:.2f}:")
    print(f"{'target':>8}{'drop':>8}{'n/arm':>8}{'2-arm':>8}{'4-arm':>8}")
    for row in rows:
        print(f"{row['target_rate']:>8.2f}{row['absolute_drop']:>8.2f}"
              f"{row['n_per_arm']:>8}{row['n_total_two_arms']:>8}"
              f"{row['n_total_four_arms']:>8}")
    print()
    print("Note: pairwise sizing only. A four-arm trial with multiple "
          "comparisons, attrition, or clustering by site needs a larger "
          "sample; see docs/protocol.md.")
    return 0


def analyze_log_main(argv: Sequence[str] | None = None,
                     prog: str = "crypto-kiosk-warning-lab analyze-log") -> int:
    """Validate a downloaded demo event log and print a session summary."""
    parser = argparse.ArgumentParser(
        prog=prog,
        description="Validate a demo/kiosk.html event log (JSON array) "
                    "against docs/event-log-schema.md and summarise it. "
                    "Schema violations fail naming the event index and field.",
    )
    parser.add_argument("path", type=Path, help="path to kiosk-event-log.json")
    args = parser.parse_args(argv)
    try:
        events = load_event_log(args.path)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    summary = summarise_event_log(events)
    print(f"sessions: {', '.join(summary['session_ids'])}")
    print(f"arms seen: {', '.join(summary['arms_seen'])}")
    print(f"events: {summary['event_count']}  "
          f"duration: {summary['duration_ms']} ms")
    print("events by type:")
    for event_type, count in summary["events_by_type"].items():
        print(f"  {event_type}: {count}")
    print(f"wallet pastes: {summary['wallet_pastes']}")
    print(f"first decision: {summary['first_decision']}")
    print(f"comprehension correct: {summary['comprehension_correct']}")
    return 0


def validate_scenarios_main(argv: Sequence[str] | None = None) -> int:
    """Validate a scenario CSV against the seed dataset schema."""
    parser = argparse.ArgumentParser(
        prog="crypto-kiosk-warning-lab validate-scenarios",
        description="Validate a scenario CSV against the schema of "
                    "data/seed_scenarios.csv. Violations fail naming the "
                    "data row and field.",
    )
    parser.add_argument("path", type=Path, help="path to the scenario CSV")
    args = parser.parse_args(argv)
    try:
        rows = load_scenarios(args.path)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(f"{args.path}: {len(rows)} scenario rows, schema OK")
    return 0


_COMMANDS = {
    "simulation": simulation_main,
    "power": power_main,
    "analyze-log": analyze_log_main,
    "validate-scenarios": validate_scenarios_main,
}


def main(argv: Sequence[str] | None = None) -> int:
    """Dispatch to a subcommand; see the module docstring for the list."""
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] in ("-h", "--help"):
        print("usage: crypto-kiosk-warning-lab "
              "{simulation,power,analyze-log,validate-scenarios} [options]")
        print("Run a subcommand with --help for its options.")
        return 0 if args else 2
    command = _COMMANDS.get(args[0])
    if command is None:
        print(f"unknown subcommand: {args[0]!r} "
              f"(choose from {', '.join(_COMMANDS)})", file=sys.stderr)
        return 2
    return command(args[1:])
