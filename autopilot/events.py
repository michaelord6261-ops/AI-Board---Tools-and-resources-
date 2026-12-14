"""Validate tracked events against the tracking plan and the registry."""

from __future__ import annotations

import json
from collections.abc import Iterator
from datetime import datetime, timedelta
from pathlib import Path

from autopilot.models import EVENT_NAME_RE, Registry, TrackingPlan


def _is_utc_timestamp(value: object) -> bool:
    if not isinstance(value, str):
        return False
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return False
    return parsed.utcoffset() == timedelta(0)


def validate_event(event: dict, plan: TrackingPlan, registry: Registry) -> list[str]:
    """Return a list of problems with one event; empty means it conforms."""
    errors: list[str] = []
    name = event.get("event")
    props = event.get("properties")
    if not isinstance(name, str) or not EVENT_NAME_RE.match(name):
        errors.append(f"event name {name!r} must be Title Case object-action")
    if not isinstance(props, dict):
        return [*errors, "properties must be an object"]

    for bad in sorted(set(props) & set(plan.forbidden_property_names)):
        errors.append(f"forbidden property {bad!r}: use IDs, not personal details")

    for prop in plan.core_properties:
        present = prop.name in props
        value = props.get(prop.name)
        if not present or (value is None and not prop.nullable):
            if prop.required and not (present and prop.nullable):
                errors.append(f"missing required property {prop.name!r}")
            continue
        if value is None:
            continue
        if prop.type == "enum" and value not in prop.values:
            errors.append(f"{prop.name}={value!r} not in {prop.values}")
        elif prop.type == "string" and not isinstance(value, str):
            errors.append(f"{prop.name} must be a string")
        elif prop.type == "datetime" and not _is_utc_timestamp(value):
            errors.append(f"{prop.name}={value!r} must be an ISO 8601 UTC timestamp")

    if props.get("source") == "recommended" and not props.get("recommendation_id"):
        errors.append("source 'recommended' requires recommendation_id")

    action = registry.by_id().get(props.get("golden_action_id"))
    if action is None:
        errors.append(f"golden_action_id {props.get('golden_action_id')!r} not in registry")
    else:
        if action.event_name and name != action.event_name:
            errors.append(f"{action.id} expects event {action.event_name!r}, got {name!r}")
        if action.tier and props.get("tier") != action.tier.value:
            errors.append(
                f"{action.id} is tier {action.tier.value}, event says {props.get('tier')!r}"
            )
        for needed in action.required_properties:
            if needed not in props:
                errors.append(f"{action.id} requires property {needed!r}")
    return errors


def read_events(path: Path) -> Iterator[tuple[int, dict]]:
    """Yield (line number, event) from a JSON Lines file."""
    with path.open(encoding="utf-8") as fh:
        for n, line in enumerate(fh, start=1):
            if line.strip():
                yield n, json.loads(line)
