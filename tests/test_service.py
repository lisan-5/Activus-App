from __future__ import annotations

import unittest
from datetime import datetime

from activus_app.bootstrap import build_demo_service
from activus_app.parser import SlackMessageParseError, parse_signal


class ComplianceServiceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.service = build_demo_service()

    def test_departure_with_missing_notes_sends_reminder(self) -> None:
        self.service.process_slack_event(
            channel="ops-field-checkins",
            user_id="U_TECH_1",
            text="ARRIVED | property=oak-meadows | tech=t-100",
            timestamp="2026-04-09T09:00:00",
        )
        result = self.service.process_slack_event(
            channel="ops-field-checkins",
            user_id="U_TECH_1",
            text="DEPARTED | property=oak-meadows | tech=t-100",
            timestamp="2026-04-09T09:45:00",
        )

        self.assertEqual(result["status"], "reminder_sent")
        self.assertEqual(result["missing_units"], ["101"])
        self.assertEqual(len(self.service.slack_gateway.messages), 1)
        self.assertEqual(self.service.slack_gateway.messages[0].message_type, "dm")

    def test_incident_resolves_if_notes_are_completed_within_grace_period(self) -> None:
        self.service.process_slack_event(
            channel="ops-field-checkins",
            user_id="U_TECH_1",
            text="ARRIVED | property=oak-meadows | tech=t-100",
            timestamp="2026-04-09T09:00:00",
        )
        departure = self.service.process_slack_event(
            channel="ops-field-checkins",
            user_id="U_TECH_1",
            text="DEPARTED | property=oak-meadows | tech=t-100",
            timestamp="2026-04-09T09:45:00",
        )

        self.service.sheets_gateway.update_note(
            sheet_id="sheet_oak_meadows",
            service_date="2026-04-09",
            unit_id="101",
            note="barrier applied",
        )

        result = self.service.process_due_escalations(datetime.fromisoformat("2026-04-09T09:56:00"))
        self.assertEqual(result["resolved_incident_ids"], [departure["incident_id"]])
        self.assertEqual(result["escalated_incident_ids"], [])

    def test_incident_escalates_if_notes_stay_blank(self) -> None:
        self.service.process_slack_event(
            channel="ops-field-checkins",
            user_id="U_TECH_1",
            text="ARRIVED | property=oak-meadows | tech=t-100",
            timestamp="2026-04-09T09:00:00",
        )
        departure = self.service.process_slack_event(
            channel="ops-field-checkins",
            user_id="U_TECH_1",
            text="DEPARTED | property=oak-meadows | tech=t-100",
            timestamp="2026-04-09T09:45:00",
        )

        result = self.service.process_due_escalations(datetime.fromisoformat("2026-04-09T10:00:00"))
        self.assertEqual(result["escalated_incident_ids"], [departure["incident_id"]])
        self.assertEqual(result["resolved_incident_ids"], [])
        self.assertEqual(len(self.service.slack_gateway.messages), 2)
        self.assertEqual(self.service.slack_gateway.messages[1].message_type, "channel")

    def test_departure_with_complete_notes_stays_compliant(self) -> None:
        self.service.process_slack_event(
            channel="ops-field-checkins",
            user_id="U_TECH_2",
            text="ARRIVED | property=dallas-green | tech=t-200",
            timestamp="2026-04-09T11:00:00",
        )
        result = self.service.process_slack_event(
            channel="ops-field-checkins",
            user_id="U_TECH_2",
            text="DEPARTED | property=dallas-green | tech=t-200",
            timestamp="2026-04-09T11:30:00",
        )

        self.assertEqual(result["status"], "compliant")
        self.assertEqual(result["missing_units"], [])
        self.assertEqual(len(self.service.slack_gateway.messages), 0)

    def test_dashboard_summary_counts_incidents(self) -> None:
        self.service.process_slack_event(
            channel="ops-field-checkins",
            user_id="U_TECH_1",
            text="ARRIVED | property=oak-meadows | tech=t-100",
            timestamp="2026-04-09T09:00:00",
        )
        self.service.process_slack_event(
            channel="ops-field-checkins",
            user_id="U_TECH_1",
            text="DEPARTED | property=oak-meadows | tech=t-100",
            timestamp="2026-04-09T09:45:00",
        )

        summary = self.service.dashboard_summary()
        self.assertEqual(summary["total_visits"], 1)
        self.assertEqual(summary["visits_with_incidents"], 1)
        self.assertEqual(summary["open_incidents"], 1)
        self.assertEqual(summary["technician_incident_counts"]["t-100"], 1)

    def test_parser_rejects_bad_slack_message_format(self) -> None:
        with self.assertRaises(SlackMessageParseError):
            parse_signal(
                channel="ops-field-checkins",
                user_id="U_TECH_1",
                text="hello from the field",
                timestamp="2026-04-09T09:00:00",
            )


if __name__ == "__main__":
    unittest.main()
