"""Registry and tracking-plan models. The conventions live here and in the YAML files."""

from __future__ import annotations

import re
from datetime import date
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

ID_RE = re.compile(r"^[A-Z]{1,6}-\d{2}$")
# Object-action in Title Case, at least two words, e.g. "Agent Run Completed".
EVENT_NAME_RE = re.compile(r"^[A-Z][A-Za-z0-9]*( [A-Z][A-Za-z0-9]*)+$")
SNAKE_RE = re.compile(r"^[a-z][a-z0-9_]*$")


class Tier(StrEnum):
    ACTIVATION = "activation"
    HABIT = "habit"
    MATURITY = "maturity"


class Status(StrEnum):
    PROPOSED = "proposed"  # idea or imported; not yet defined enough to instrument
    DEFINED = "defined"  # event, properties, owner agreed; ready to instrument
    IN_VALIDATION = "in_validation"
    VALIDATED = "validated"  # passed the lift test; Autopilot may recommend it
    RETIRED = "retired"


# Statuses that must carry a full definition.
DEFINED_OR_LATER = {Status.DEFINED, Status.IN_VALIDATION, Status.VALIDATED, Status.RETIRED}
# Statuses that may carry a measured lift.
MEASURED = {Status.IN_VALIDATION, Status.VALIDATED, Status.RETIRED}


class GoldenAction(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    name: str
    product: str = "IQMP"
    agent: str | None = None
    skill: str | None = None
    tier: Tier | None = None
    depth_level: int | None = Field(default=None, description="Draft maturity level 1 to 5")
    event_name: str | None = None
    required_properties: list[str] = Field(default_factory=list)
    owner: str | None = None
    status: Status = Status.PROPOSED
    measured_lift: float | None = None
    last_validated: date | None = None
    source: str = ""
    notes: str = ""

    @field_validator("id")
    @classmethod
    def _id(cls, v: str) -> str:
        if not ID_RE.match(v):
            raise ValueError(f"id {v!r} must look like CAPA-01")
        return v

    @field_validator("depth_level")
    @classmethod
    def _depth(cls, v: int | None) -> int | None:
        if v is not None and not 1 <= v <= 5:
            raise ValueError("depth_level must be between 1 and 5")
        return v

    @field_validator("event_name")
    @classmethod
    def _event(cls, v: str | None) -> str | None:
        if v is not None and not EVENT_NAME_RE.match(v):
            raise ValueError(f"event_name {v!r} must be Title Case object-action")
        return v

    @field_validator("required_properties")
    @classmethod
    def _props(cls, v: list[str]) -> list[str]:
        bad = [p for p in v if not SNAKE_RE.match(p)]
        if bad:
            raise ValueError(f"required_properties must be snake_case: {bad}")
        if len(set(v)) != len(v):
            raise ValueError("required_properties has duplicates")
        return v

    @model_validator(mode="after")
    def _lifecycle(self) -> GoldenAction:
        if self.status in DEFINED_OR_LATER:
            missing = [
                f
                for f in ("tier", "agent", "skill", "event_name", "owner")
                if getattr(self, f) in (None, "")
            ]
            if missing:
                raise ValueError(f"status {self.status.value} requires {missing}")
        if self.status == Status.VALIDATED and (
            self.measured_lift is None or self.last_validated is None
        ):
            raise ValueError("validated requires measured_lift and last_validated")
        if self.status not in MEASURED and (
            self.measured_lift is not None or self.last_validated is not None
        ):
            raise ValueError(f"status {self.status.value} must not carry lift or validation date")
        if self.measured_lift is not None and self.measured_lift < 0:
            raise ValueError("measured_lift must be >= 0")
        return self


class Registry(BaseModel):
    model_config = ConfigDict(extra="forbid")

    version: int
    golden_actions: list[GoldenAction]

    @model_validator(mode="after")
    def _unique(self) -> Registry:
        ids = [a.id for a in self.golden_actions]
        dupes = sorted({i for i in ids if ids.count(i) > 1})
        if dupes:
            raise ValueError(f"duplicate ids: {dupes}")
        return self

    def by_id(self) -> dict[str, GoldenAction]:
        return {a.id: a for a in self.golden_actions}


class CoreProperty(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    type: str  # string | enum | datetime
    required: bool = True
    nullable: bool = False
    values: list[str] = Field(default_factory=list)
    notes: str = ""

    @model_validator(mode="after")
    def _enum_values(self) -> CoreProperty:
        if self.type not in {"string", "enum", "datetime"}:
            raise ValueError(f"unknown type {self.type!r}")
        if self.type == "enum" and not self.values:
            raise ValueError(f"enum {self.name} needs values")
        return self


class TrackingPlan(BaseModel):
    model_config = ConfigDict(extra="forbid")

    version: int
    max_events: int = 60
    forbidden_property_names: list[str] = Field(default_factory=list)
    core_properties: list[CoreProperty]
    identify_traits: dict[str, list[str]]
    group_traits: dict[str, list[str]]

    def core(self) -> dict[str, CoreProperty]:
        return {p.name: p for p in self.core_properties}
