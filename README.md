# Activus Technician Note Compliance Prototype

This repo contains a lightweight prototype for the Activus Capital assessment. It demonstrates a real-time compliance layer on top of Slack arrival/departure signals and Google Sheet-style technician notes without changing the property manager experience.

## What is included

- FastAPI prototype with Slack event intake
- In-memory property, technician, visit session, and incident tracking
- Mock Google Sheets adapter that checks scheduled rows for missing tech notes
- Reminder and escalation workflow with a configurable grace period
- Simple reporting endpoints for compliance visibility
- `unittest` coverage for the main operational scenarios

## Run locally

```bash
python -m uvicorn activus_app.api:app --reload
```

Open `http://127.0.0.1:8000/docs` for the interactive API docs.

## Quick demo without running a server

```bash
python demo_walkthrough.py
```

This prints the full seeded flow:

- arrival recorded
- departure check
- technician reminder
- grace-window escalation
- dashboard summary

## Suggested API demo sequence

1. `GET /demo/state`
2. `POST /slack/events` with `ARRIVED | property=oak-meadows | tech=t-100`
3. `POST /slack/events` with `DEPARTED | property=oak-meadows | tech=t-100`
4. `POST /jobs/process-escalations` with `{"current_time": "2026-04-09T10:00:00"}`
5. `GET /dashboard/summary`

## Test

```bash
python -m unittest discover -s tests -v
```
