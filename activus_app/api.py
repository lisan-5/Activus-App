from __future__ import annotations

from datetime import datetime

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from activus_app.bootstrap import build_demo_service


app = FastAPI(
    title="Activus Note Compliance Prototype",
    version="0.1.0",
    description="Prototype for real-time technician note compliance and accountability",
)

service = build_demo_service()


class SlackEventRequest(BaseModel):
    channel: str
    user_id: str
    text: str
    timestamp: str


class NotesUpdateRequest(BaseModel):
    property_key: str
    service_date: str
    unit_id: str
    note: str


class DueEscalationRequest(BaseModel):
    current_time: str


@app.get("/health")
def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/slack/events")
def receive_slack_event(request: SlackEventRequest) -> dict[str, object]:
    try:
        return service.process_slack_event(
            channel=request.channel,
            user_id=request.user_id,
            text=request.text,
            timestamp=request.timestamp,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/jobs/process-escalations")
def process_escalations(request: DueEscalationRequest) -> dict[str, object]:
    try:
        current_time = datetime.fromisoformat(request.current_time)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="current_time must be ISO-8601") from exc
    return service.process_due_escalations(current_time=current_time)


@app.post("/demo/notes/update")
def update_demo_note(request: NotesUpdateRequest) -> dict[str, object]:
    property_record = service.repository.get_property_by_key(request.property_key)
    if property_record is None:
        raise HTTPException(status_code=404, detail="Unknown property key")

    updated = service.sheets_gateway.update_note(
        sheet_id=property_record.sheet_id,
        service_date=request.service_date,
        unit_id=request.unit_id,
        note=request.note,
    )
    if not updated:
        raise HTTPException(status_code=404, detail="Unit row not found")
    return {"updated": True}


@app.get("/dashboard/summary")
def dashboard_summary() -> dict[str, object]:
    return service.dashboard_summary()


@app.get("/demo/state")
def demo_state() -> dict[str, object]:
    return {
        "repository": service.repository.serialize(),
        "sheet_rows": service.sheets_gateway.dump_rows(),
        "outbound_slack_messages": service.slack_gateway.serialize(),
    }
