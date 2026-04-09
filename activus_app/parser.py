from __future__ import annotations

from datetime import datetime

from activus_app.models import SignalType, SlackSignal


class SlackMessageParseError(ValueError):
    pass


def parse_signal(channel: str, user_id: str, text: str, timestamp: str) -> SlackSignal:
    parts = [part.strip() for part in text.split("|")]
    if len(parts) < 3:
        raise SlackMessageParseError("Slack message must match 'ARRIVED|property=...|tech=...' format")

    signal_token = parts[0].strip().lower()
    if signal_token not in {"arrived", "departed"}:
        raise SlackMessageParseError("Signal must start with ARRIVED or DEPARTED")

    values: dict[str, str] = {}
    for item in parts[1:]:
        if "=" not in item:
            continue
        key, value = item.split("=", 1)
        values[key.strip().lower()] = value.strip().lower()

    if "property" not in values or "tech" not in values:
        raise SlackMessageParseError("Slack message must include property and tech values")

    return SlackSignal(
        channel=channel,
        user_id=user_id,
        signal_type=SignalType.ARRIVED if signal_token == "arrived" else SignalType.DEPARTED,
        property_key=values["property"],
        technician_id=values["tech"],
        occurred_at=datetime.fromisoformat(timestamp),
        raw_text=text,
    )
