from __future__ import annotations

from dataclasses import asdict
from datetime import datetime, timedelta
from uuid import uuid4

from activus_app.models import ComplianceIncident, IncidentStatus, SignalType, VisitSession, VisitStatus
from activus_app.parser import parse_signal
from activus_app.repository import InMemoryRepository
from activus_app.sheet_gateway import MockSheetsGateway
from activus_app.slack_gateway import MockSlackGateway


class ComplianceService:
    def __init__(
        self,
        repository: InMemoryRepository,
        sheets_gateway: MockSheetsGateway,
        slack_gateway: MockSlackGateway,
        ops_channel: str = "ops-note-escalations",
        grace_period_minutes: int = 10,
    ) -> None:
        self.repository = repository
        self.sheets_gateway = sheets_gateway
        self.slack_gateway = slack_gateway
        self.ops_channel = ops_channel
        self.grace_period = timedelta(minutes=grace_period_minutes)

    def process_slack_event(self, channel: str, user_id: str, text: str, timestamp: str) -> dict[str, object]:
        signal = parse_signal(channel=channel, user_id=user_id, text=text, timestamp=timestamp)
        property_record = self.repository.get_property_by_key(signal.property_key)
        if property_record is None:
            raise ValueError(f"Unknown property key: {signal.property_key}")

        technician = self.repository.get_technician_by_id(signal.technician_id)
        if technician is None:
            technician = self.repository.get_technician_by_slack_user(signal.user_id)
        if technician is None:
            raise ValueError(f"Unknown technician: {signal.technician_id}")

        if signal.signal_type == SignalType.ARRIVED:
            visit = VisitSession(
                visit_id=f"visit_{uuid4().hex[:10]}",
                property_id=property_record.property_id,
                technician_id=technician.technician_id,
                arrived_at=signal.occurred_at,
            )
            self.repository.add_visit(visit)
            return {
                "event": "arrival_recorded",
                "visit_id": visit.visit_id,
                "property_id": property_record.property_id,
                "technician_id": technician.technician_id,
            }

        visit = self.repository.find_active_visit(property_record.property_id, technician.technician_id)
        if visit is None:
            raise ValueError("Departure received without an active visit")

        visit.departed_at = signal.occurred_at
        visit.status = VisitStatus.COMPLETED
        service_date = signal.occurred_at.date().isoformat()

        missing_rows = [
            row
            for row in self.sheets_gateway.get_rows_for_service_date(property_record.sheet_id, service_date)
            if row.notes_missing and row.performed_by.strip().lower() == technician.name.strip().lower()
        ]
        if not missing_rows:
            return {
                "event": "departure_recorded",
                "visit_id": visit.visit_id,
                "status": "compliant",
                "missing_units": [],
            }

        incident = ComplianceIncident(
            incident_id=f"inc_{uuid4().hex[:10]}",
            visit_id=visit.visit_id,
            property_id=property_record.property_id,
            technician_id=technician.technician_id,
            missing_units=[row.unit_id for row in missing_rows],
            missing_count=len(missing_rows),
            status=IncidentStatus.OPEN,
            reminder_sent_at=signal.occurred_at,
            due_at=signal.occurred_at + self.grace_period,
        )
        self.repository.save_incident(incident)
        self.slack_gateway.send_dm(
            technician.slack_user_id,
            (
                f"Missing tech notes detected for {property_record.name}. "
                f"Please complete notes for units: {', '.join(incident.missing_units)} "
                f"within {int(self.grace_period.total_seconds() // 60)} minutes to avoid escalation."
            ),
            sent_at=signal.occurred_at,
        )
        return {
            "event": "departure_recorded",
            "visit_id": visit.visit_id,
            "status": "reminder_sent",
            "incident_id": incident.incident_id,
            "missing_units": incident.missing_units,
        }

    def process_due_escalations(self, current_time: datetime) -> dict[str, object]:
        escalated: list[str] = []
        resolved: list[str] = []
        for incident in self.repository.list_open_incidents():
            if current_time < incident.due_at:
                continue

            property_record = self.repository.properties[incident.property_id]
            technician = self.repository.technicians[incident.technician_id]
            service_date = incident.reminder_sent_at.date().isoformat()
            remaining_missing = [
                row.unit_id
                for row in self.sheets_gateway.get_rows_for_service_date(property_record.sheet_id, service_date)
                if row.notes_missing and row.performed_by.strip().lower() == technician.name.strip().lower()
            ]

            if not remaining_missing:
                incident.status = IncidentStatus.RESOLVED
                incident.resolved_at = current_time
                incident.resolution_notes = "Technician completed notes inside the grace window"
                resolved.append(incident.incident_id)
                continue

            incident.status = IncidentStatus.ESCALATED
            incident.escalated_at = current_time
            incident.missing_units = remaining_missing
            incident.missing_count = len(remaining_missing)
            escalated.append(incident.incident_id)
            self.slack_gateway.send_channel_message(
                self.ops_channel,
                (
                    f"Escalation: {technician.name} still has missing notes at {property_record.name}. "
                    f"Open units: {', '.join(remaining_missing)}."
                ),
                sent_at=current_time,
            )

        return {"escalated_incident_ids": escalated, "resolved_incident_ids": resolved}

    def dashboard_summary(self) -> dict[str, object]:
        return asdict(self.repository.dashboard_summary())
