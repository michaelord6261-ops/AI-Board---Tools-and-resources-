"""Command line: python -m autopilot <command>."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from pydantic import ValidationError

from autopilot.events import read_events, validate_event
from autopilot.registry import (
    SEED_PATH,
    check_plan_against_registry,
    load_registry,
    load_tracking_plan,
    seed_csv,
)
from autopilot.report import coverage


def cmd_validate(_: argparse.Namespace) -> int:
    try:
        registry = load_registry()
        plan = load_tracking_plan()
    except (ValidationError, ValueError) as exc:
        print(f"INVALID\n{exc}")
        return 1
    errors = check_plan_against_registry(registry, plan)
    if errors:
        print("INVALID\n" + "\n".join(f"  {e}" for e in errors))
        return 1
    by_status: dict[str, int] = {}
    for a in registry.golden_actions:
        by_status[a.status.value] = by_status.get(a.status.value, 0) + 1
    print(f"OK: {len(registry.golden_actions)} golden actions {by_status}")
    return 0


def cmd_validate_events(args: argparse.Namespace) -> int:
    registry, plan = load_registry(), load_tracking_plan()
    bad = 0
    total = 0
    for line_no, event in read_events(Path(args.file)):
        total += 1
        for err in validate_event(event, plan, registry):
            bad += 1
            print(f"line {line_no}: {err}")
    print(f"{total} events checked, {bad} problems")
    return 1 if bad else 0


def cmd_report(args: argparse.Namespace) -> int:
    registry = load_registry()
    events = [e for _, e in read_events(Path(args.file))] if args.file else []
    print(coverage(registry, events).render())
    return 0


def cmd_export_seed(args: argparse.Namespace) -> int:
    fresh = seed_csv(load_registry())
    if args.check:
        current = SEED_PATH.read_text(encoding="utf-8") if SEED_PATH.exists() else ""
        if current != fresh:
            print(f"{SEED_PATH} is out of date: run `python -m autopilot export-seed`")
            return 1
        print("seed is up to date")
        return 0
    SEED_PATH.parent.mkdir(parents=True, exist_ok=True)
    SEED_PATH.write_text(fresh, encoding="utf-8")
    print(f"wrote {SEED_PATH}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="autopilot")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("validate", help="validate the registry and tracking plan").set_defaults(
        func=cmd_validate
    )
    p = sub.add_parser("validate-events", help="validate a JSON Lines file of events")
    p.add_argument("file")
    p.set_defaults(func=cmd_validate_events)
    p = sub.add_parser("report", help="registry actions with no matching events")
    p.add_argument("file", nargs="?", help="JSON Lines events; omit to see what is missing")
    p.set_defaults(func=cmd_report)
    p = sub.add_parser("export-seed", help="write the warehouse seed CSV")
    p.add_argument("--check", action="store_true", help="fail if the seed is stale")
    p.set_defaults(func=cmd_export_seed)
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
