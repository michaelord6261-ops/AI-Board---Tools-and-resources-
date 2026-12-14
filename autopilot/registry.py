"""Load the registry and tracking plan, and export the registry as a warehouse seed."""

from __future__ import annotations

import csv
import io
from pathlib import Path

import yaml

from autopilot.models import Registry, TrackingPlan

ROOT = Path(__file__).resolve().parents[1]
REGISTRY_PATH = ROOT / "warehouse" / "registry" / "golden_actions.yaml"
TRACKING_PLAN_PATH = ROOT / "warehouse" / "registry" / "tracking_plan.yaml"
SEED_PATH = ROOT / "warehouse" / "seeds" / "golden_action_registry.csv"

SEED_COLUMNS = [
    "id",
    "name",
    "product",
    "agent",
    "skill",
    "tier",
    "depth_level",
    "event_name",
    "required_properties",
    "owner",
    "status",
    "measured_lift",
    "last_validated",
    "source",
]


def load_registry(path: Path = REGISTRY_PATH) -> Registry:
    return Registry.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))


def load_tracking_plan(path: Path = TRACKING_PLAN_PATH) -> TrackingPlan:
    return TrackingPlan.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))


def check_plan_against_registry(registry: Registry, plan: TrackingPlan) -> list[str]:
    """Cross-checks between the two files."""
    errors: list[str] = []
    events = {a.event_name for a in registry.golden_actions if a.event_name}
    if len(events) > plan.max_events:
        errors.append(f"{len(events)} distinct events exceeds the cap of {plan.max_events}")
    core = plan.core()
    for a in registry.golden_actions:
        unknown = [p for p in a.required_properties if p in core]
        if unknown:
            errors.append(f"{a.id}: {unknown} are core properties; do not repeat them")
        clash = [p for p in a.required_properties if p in plan.forbidden_property_names]
        if clash:
            errors.append(f"{a.id}: forbidden property names {clash}")
    return errors


def seed_csv(registry: Registry) -> str:
    """Dialect-neutral CSV seed for the warehouse golden_action_registry table."""
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(SEED_COLUMNS)
    for a in registry.golden_actions:
        row = a.model_dump(mode="json")
        row["required_properties"] = "|".join(a.required_properties)
        writer.writerow(["" if row[c] is None else row[c] for c in SEED_COLUMNS])
    return buf.getvalue()
