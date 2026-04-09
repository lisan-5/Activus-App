from __future__ import annotations

from copy import deepcopy

from activus_app.models import ServiceRow


class MockSheetsGateway:
    def __init__(self, seeded_rows: dict[tuple[str, str], list[ServiceRow]]) -> None:
        self._rows = deepcopy(seeded_rows)

    def get_rows_for_service_date(self, sheet_id: str, service_date: str) -> list[ServiceRow]:
        return deepcopy(self._rows.get((sheet_id, service_date), []))

    def update_note(self, sheet_id: str, service_date: str, unit_id: str, note: str) -> bool:
        rows = self._rows.get((sheet_id, service_date), [])
        for row in rows:
            if row.unit_id == unit_id:
                row.tech_notes = note
                return True
        return False

    def dump_rows(self) -> dict[str, list[dict[str, str]]]:
        response: dict[str, list[dict[str, str]]] = {}
        for key, rows in self._rows.items():
            response[f"{key[0]}::{key[1]}"] = [
                {
                    "unit_id": row.unit_id,
                    "service_date": row.service_date,
                    "service_type": row.service_type,
                    "target_pests": row.target_pests,
                    "performed_by": row.performed_by,
                    "service_performed": row.service_performed,
                    "tech_notes": row.tech_notes,
                }
                for row in rows
            ]
        return response
