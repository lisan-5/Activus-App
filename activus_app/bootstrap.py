from __future__ import annotations

from activus_app.models import Property, ServiceRow, Technician
from activus_app.repository import InMemoryRepository
from activus_app.service import ComplianceService
from activus_app.sheet_gateway import MockSheetsGateway
from activus_app.slack_gateway import MockSlackGateway


def build_demo_service() -> ComplianceService:
    repository = InMemoryRepository()

    repository.add_property(
        Property(
            property_id="prop_001",
            name="Oak Meadows",
            slack_key="oak-meadows",
            sheet_id="sheet_oak_meadows",
            branch="Austin",
        )
    )
    repository.add_property(
        Property(
            property_id="prop_002",
            name="Dallas Green",
            slack_key="dallas-green",
            sheet_id="sheet_dallas_green",
            branch="Dallas",
        )
    )

    repository.add_technician(
        Technician(
            technician_id="t-100",
            name="Alex Ruiz",
            slack_user_id="U_TECH_1",
        )
    )
    repository.add_technician(
        Technician(
            technician_id="t-200",
            name="Jordan Cole",
            slack_user_id="U_TECH_2",
        )
    )

    seeded_rows = {
        ("sheet_oak_meadows", "2026-04-09"): [
            ServiceRow(
                unit_id="101",
                service_date="2026-04-09",
                service_type="weekly",
                target_pests="roaches",
                performed_by="Alex Ruiz",
                service_performed="baseboard treatment",
                tech_notes="",
            ),
            ServiceRow(
                unit_id="102",
                service_date="2026-04-09",
                service_type="weekly",
                target_pests="ants",
                performed_by="Alex Ruiz",
                service_performed="inspection",
                tech_notes="vacant",
            ),
            ServiceRow(
                unit_id="103",
                service_date="2026-04-09",
                service_type="weekly",
                target_pests="spiders",
                performed_by="Jordan Cole",
                service_performed="barrier treatment",
                tech_notes="-",
            ),
        ],
        ("sheet_dallas_green", "2026-04-09"): [
            ServiceRow(
                unit_id="201",
                service_date="2026-04-09",
                service_type="specialty",
                target_pests="bed bugs",
                performed_by="Jordan Cole",
                service_performed="follow-up treatment",
                tech_notes="no live activity seen",
            )
        ],
    }

    return ComplianceService(
        repository=repository,
        sheets_gateway=MockSheetsGateway(seeded_rows),
        slack_gateway=MockSlackGateway(),
        grace_period_minutes=10,
    )
