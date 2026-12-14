from datetime import date

import pytest
from pydantic import ValidationError

from autopilot.models import GoldenAction, Registry, Status, Tier
from autopilot.registry import (
    SEED_PATH,
    check_plan_against_registry,
    load_registry,
    load_tracking_plan,
    seed_csv,
)

FULL = {
    "id": "TEST-01",
    "name": "Test action",
    "agent": "agent_a",
    "skill": "skill_a",
    "tier": "activation",
    "event_name": "Agent Run Completed",
    "owner": "owner_a",
    "status": "defined",
}


def test_committed_registry_and_plan_are_valid():
    registry = load_registry()
    plan = load_tracking_plan()
    assert check_plan_against_registry(registry, plan) == []
    assert len(registry.golden_actions) == 19


def test_seed_csv_is_up_to_date():
    assert SEED_PATH.read_text(encoding="utf-8") == seed_csv(load_registry())


def test_proposed_needs_little():
    GoldenAction(id="CAPA-01", name="NC created")


@pytest.mark.parametrize("bad_id", ["capa-01", "CAPA-1", "CAPA01", "TOOLONGID-01", ""])
def test_bad_ids_rejected(bad_id):
    with pytest.raises(ValidationError):
        GoldenAction(id=bad_id, name="x")


@pytest.mark.parametrize("level", [0, 6, -1])
def test_depth_level_range(level):
    with pytest.raises(ValidationError):
        GoldenAction(id="CAPA-01", name="x", depth_level=level)


@pytest.mark.parametrize("name", ["agent run completed", "Completed", "Agent_Run_Completed"])
def test_event_name_must_be_title_case_object_action(name):
    with pytest.raises(ValidationError):
        GoldenAction(id="CAPA-01", name="x", event_name=name)


def test_defined_requires_full_definition():
    GoldenAction(**FULL)
    for missing in ("tier", "agent", "skill", "event_name", "owner"):
        data = {k: v for k, v in FULL.items() if k != missing}
        with pytest.raises(ValidationError):
            GoldenAction(**data)


def test_validated_requires_lift_and_date():
    data = {**FULL, "status": "validated"}
    with pytest.raises(ValidationError):
        GoldenAction(**data)
    ok = GoldenAction(**data, measured_lift=2.4, last_validated=date(2026, 12, 1))
    assert ok.status is Status.VALIDATED and ok.tier is Tier.ACTIVATION


def test_proposed_cannot_carry_lift():
    with pytest.raises(ValidationError):
        GoldenAction(id="CAPA-01", name="x", measured_lift=2.0)


def test_unknown_field_rejected():
    with pytest.raises(ValidationError):
        GoldenAction(id="CAPA-01", name="x", colour="red")


def test_duplicate_ids_rejected():
    a = GoldenAction(id="CAPA-01", name="x")
    with pytest.raises(ValidationError):
        Registry(version=1, golden_actions=[a, a])


def test_required_properties_snake_case_and_not_core():
    with pytest.raises(ValidationError):
        GoldenAction(id="CAPA-01", name="x", required_properties=["OutputFormat"])
    registry = Registry(
        version=1,
        golden_actions=[GoldenAction(id="CAPA-01", name="x", required_properties=["user_id"])],
    )
    assert check_plan_against_registry(registry, load_tracking_plan())
