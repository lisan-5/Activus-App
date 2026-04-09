from __future__ import annotations

import json
from datetime import datetime

from activus_app.bootstrap import build_demo_service


def print_step(title: str, payload: object) -> None:
    print(f"\n=== {title} ===")
    print(json.dumps(payload, indent=2, default=str))


def main() -> None:
    service = build_demo_service()

    arrival = service.process_slack_event(
        channel="ops-field-checkins",
        user_id="U_TECH_1",
        text="ARRIVED | property=oak-meadows | tech=t-100",
        timestamp="2026-04-09T09:00:00",
    )
    print_step("Arrival Recorded", arrival)

    departure = service.process_slack_event(
        channel="ops-field-checkins",
        user_id="U_TECH_1",
        text="DEPARTED | property=oak-meadows | tech=t-100",
        timestamp="2026-04-09T09:45:00",
    )
    print_step("Departure Check", departure)

    print_step("Slack Messages After Reminder", service.slack_gateway.serialize())

    resolution = service.process_due_escalations(datetime.fromisoformat("2026-04-09T10:00:00"))
    print_step("Escalation Processing", resolution)

    print_step("Slack Messages After Escalation", service.slack_gateway.serialize())
    print_step("Dashboard Summary", service.dashboard_summary())


if __name__ == "__main__":
    main()
