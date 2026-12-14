from pathlib import Path

import pytest

from autopilot.events import read_events, validate_event
from autopilot.models import GoldenAction, Registry
from autopilot.registry import load_tracking_plan
from autopilot.report import coverage

FIXTURE = Path(__file__).parent / "fixtures" / "events_synthetic.jsonl"

ACTION = GoldenAction(
    id="TEST-01",
    name="Test action",
    agent="agent_a",
    skill="skill_a",
    tier="activation",
    event_name="Agent Run Completed",
    owner="owner_a",
    status="defined",
    required_properties=["output_format"],
)
REGISTRY = Registry(
    version=1,
    golden_actions=[
        ACTION,
        GoldenAction(
            id="TEST-02",
            name="Defined, no events",
            **{
                "agent": "agent_a",
                "skill": "skill_b",
                "tier": "habit",
                "event_name": "Skill Reused",
                "owner": "owner_a",
                "status": "defined",
            },
        ),
    ],
)
PLAN = load_tracking_plan()


def good_event() -> dict:
    _, event = next(read_events(FIXTURE))
    event["properties"]["output_format"] = "pdf"
    return event


def test_good_event_passes():
    assert validate_event(good_event(), PLAN, REGISTRY) == []


def test_missing_core_property():
    e = good_event()
    del e["properties"]["account_id"]
    assert any("account_id" in err for err in validate_event(e, PLAN, REGISTRY))


def test_nullable_property_may_be_null_but_not_absent_is_ok():
    e = good_event()
    e["properties"]["recommendation_id"] = None
    assert validate_event(e, PLAN, REGISTRY) == []


def test_bad_enum_and_timestamp():
    e = good_event()
    e["properties"]["outcome"] = "finished"
    e["properties"]["timestamp"] = "2026-11-02T09:15:00+01:00"
    errors = validate_event(e, PLAN, REGISTRY)
    assert any("outcome" in x for x in errors)
    assert any("timestamp" in x for x in errors)


def test_recommended_source_needs_recommendation_id():
    e = good_event()
    e["properties"]["source"] = "recommended"
    assert any("recommendation_id" in x for x in validate_event(e, PLAN, REGISTRY))


def test_forbidden_personal_property_rejected():
    e = good_event()
    e["properties"]["email"] = "x@example.com"
    assert any("forbidden" in x for x in validate_event(e, PLAN, REGISTRY))


@pytest.mark.parametrize("name", ["agent run completed", "Completed"])
def test_event_name_convention(name):
    e = good_event()
    e["event"] = name
    assert any("Title Case" in x for x in validate_event(e, PLAN, REGISTRY))


def test_registry_cross_checks():
    e = good_event()
    e["event"] = "Skill Reused"
    e["properties"]["tier"] = "habit"
    del e["properties"]["output_format"]
    errors = validate_event(e, PLAN, REGISTRY)
    assert any("expects event" in x for x in errors)
    assert any("is tier" in x for x in errors)
    assert any("output_format" in x for x in errors)


def test_unknown_golden_action():
    e = good_event()
    e["properties"]["golden_action_id"] = "NOPE-99"
    assert any("not in registry" in x for x in validate_event(e, PLAN, REGISTRY))


def test_coverage_report():
    events = [e for _, e in read_events(FIXTURE)]
    events.append({"event": "X Y", "properties": {"golden_action_id": "NOPE-99"}})
    report = coverage(REGISTRY, events)
    assert report.no_events == ["TEST-02"]
    assert report.unknown_ids == ["NOPE-99"]
    assert report.seen["TEST-01"] == 2


def test_report_flags_actions_with_no_event_defined():
    registry = Registry(version=1, golden_actions=[GoldenAction(id="CAPA-01", name="x")])
    report = coverage(registry, [])
    assert report.not_instrumentable == ["CAPA-01"]
