from __future__ import annotations

from dataclasses import asdict

from activus_app.models import ComplianceIncident, DashboardSummary, Property, Technician, VisitSession


class InMemoryRepository:
    def __init__(self) -> None:
        self.properties: dict[str, Property] = {}
        self.properties_by_key: dict[str, Property] = {}
        self.technicians: dict[str, Technician] = {}
        self.technicians_by_slack_user: dict[str, Technician] = {}
        self.visits: dict[str, VisitSession] = {}
        self.incidents: dict[str, ComplianceIncident] = {}

    def add_property(self, property_record: Property) -> None:
        self.properties[property_record.property_id] = property_record
        self.properties_by_key[property_record.slack_key] = property_record

    def add_technician(self, technician: Technician) -> None:
        self.technicians[technician.technician_id] = technician
        self.technicians_by_slack_user[technician.slack_user_id] = technician

    def add_visit(self, visit: VisitSession) -> None:
        self.visits[visit.visit_id] = visit

    def save_incident(self, incident: ComplianceIncident) -> None:
        self.incidents[incident.incident_id] = incident

    def get_property_by_key(self, property_key: str) -> Property | None:
        return self.properties_by_key.get(property_key)

    def get_technician_by_id(self, technician_id: str) -> Technician | None:
        return self.technicians.get(technician_id)

    def get_technician_by_slack_user(self, slack_user_id: str) -> Technician | None:
        return self.technicians_by_slack_user.get(slack_user_id)

    def find_active_visit(self, property_id: str, technician_id: str) -> VisitSession | None:
        for visit in self.visits.values():
            if (
                visit.property_id == property_id
                and visit.technician_id == technician_id
                and visit.departed_at is None
            ):
                return visit
        return None

    def list_open_incidents(self) -> list[ComplianceIncident]:
        return [incident for incident in self.incidents.values() if incident.status.value == "open"]

    def dashboard_summary(self) -> DashboardSummary:
        summary = DashboardSummary()
        summary.total_visits = len(self.visits)
        incidents_by_visit = {incident.visit_id for incident in self.incidents.values()}
        summary.visits_with_incidents = len(incidents_by_visit)
        summary.compliant_visits = summary.total_visits - summary.visits_with_incidents

        for incident in self.incidents.values():
            summary.technician_incident_counts[incident.technician_id] = (
                summary.technician_incident_counts.get(incident.technician_id, 0) + 1
            )
            if incident.status.value == "open":
                summary.open_incidents += 1
            elif incident.status.value == "escalated":
                summary.escalated_incidents += 1
            elif incident.status.value == "resolved":
                summary.resolved_incidents += 1

        return summary

    def serialize(self) -> dict[str, object]:
        return {
            "properties": [asdict(item) for item in self.properties.values()],
            "technicians": [asdict(item) for item in self.technicians.values()],
            "visits": [asdict(item) for item in self.visits.values()],
            "incidents": [asdict(item) for item in self.incidents.values()],
        }
