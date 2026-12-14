"""Report registry actions that have no matching events in the data."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field

from autopilot.models import Registry


@dataclass
class CoverageReport:
    seen: Counter = field(default_factory=Counter)
    no_events: list[str] = field(default_factory=list)  # defined, but no events in the data
    not_instrumentable: list[str] = field(default_factory=list)  # no event_name defined yet
    unknown_ids: list[str] = field(default_factory=list)  # in the data, not in the registry

    def render(self) -> str:
        lines = [
            f"Actions with events in the data: {len(self.seen)}",
            f"Actions defined but with NO events: {len(self.no_events)}",
            *[f"  - {i}" for i in self.no_events],
            f"Actions with no event defined yet (cannot be instrumented): "
            f"{len(self.not_instrumentable)}",
            *[f"  - {i}" for i in self.not_instrumentable],
            f"Golden action IDs in the data but not in the registry: {len(self.unknown_ids)}",
            *[f"  - {i}" for i in self.unknown_ids],
        ]
        return "\n".join(lines)


def coverage(registry: Registry, events: list[dict]) -> CoverageReport:
    seen = Counter(
        (e.get("properties") or {}).get("golden_action_id")
        for e in events
        if (e.get("properties") or {}).get("golden_action_id")
    )
    report = CoverageReport(seen=seen)
    known = registry.by_id()
    for action in registry.golden_actions:
        if not action.event_name:
            report.not_instrumentable.append(action.id)
        elif action.id not in seen:
            report.no_events.append(action.id)
    report.unknown_ids = sorted(i for i in seen if i not in known)
    return report
