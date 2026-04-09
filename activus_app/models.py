from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


PLACEHOLDER_NOTES = {"", "-", "n/a", "none"}


class SignalType(str, Enum):
    ARRIVED = "arrived"
    DEPARTED = "departed"


class VisitStatus(str, Enum):
    ACTIVE = "active"
    COMPLETED = "completed"


class IncidentStatus(str, Enum):
    OPEN = "open"
    RESOLVED = "resolved"
    ESCALATED = "escalated"


@dataclass(slots=True)
class Property:
    property_id: str
    name: str
    slack_key: str
    sheet_id: str
    branch: str


@dataclass(slots=True)
class Technician:
    technician_id: str
    name: str
    slack_user_id: str


@dataclass(slots=True)
class ServiceRow:
    unit_id: str
    service_date: str
    service_type: str
    target_pests: str
    performed_by: str
    service_performed: str
    tech_notes: str

    @property
    def notes_missing(self) -> bool:
        return self.tech_notes.strip().lower() in PLACEHOLDER_NOTES


@dataclass(slots=True)
class SlackSignal:
    channel: str
    user_id: str
    signal_type: SignalType
    property_key: str
    technician_id: str
    occurred_at: datetime
    raw_text: str


@dataclass(slots=True)
class VisitSession:
    visit_id: str
    property_id: str
    technician_id: str
    arrived_at: datetime
    departed_at: datetime | None = None
    status: VisitStatus = VisitStatus.ACTIVE


@dataclass(slots=True)
class ComplianceIncident:
    incident_id: str
    visit_id: str
    property_id: str
    technician_id: str
    missing_units: list[str]
    missing_count: int
    status: IncidentStatus
    reminder_sent_at: datetime
    due_at: datetime
    escalated_at: datetime | None = None
    resolved_at: datetime | None = None
    resolution_notes: str | None = None


@dataclass(slots=True)
class DashboardSummary:
    total_visits: int = 0
    compliant_visits: int = 0
    visits_with_incidents: int = 0
    open_incidents: int = 0
    escalated_incidents: int = 0
    resolved_incidents: int = 0
    technician_incident_counts: dict[str, int] = field(default_factory=dict)
