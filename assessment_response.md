# Activus Assessment Submission Draft

## Recommendation

Build a lightweight event-driven compliance service that listens to Slack arrival and departure messages, maps them to the right property sheet, checks the technician notes in real time, and closes the loop with direct reminders and ops escalation.

## Proposed stack

- `Python + FastAPI`
- Slack Events API and Slack Web API
- Google Sheets API
- `Postgres`
- Background jobs for grace-period rechecks and escalation

## Delivery timing

- Demoable prototype: `2-4 days`
- Production-ready v1: `1-2 weeks`
- Reporting and hardening: additional `1-2 weeks`
