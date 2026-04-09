from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(slots=True)
class OutboundSlackMessage:
    recipient: str
    message_type: str
    text: str
    sent_at: datetime


class MockSlackGateway:
    def __init__(self) -> None:
        self.messages: list[OutboundSlackMessage] = []

    def send_dm(self, slack_user_id: str, text: str, sent_at: datetime) -> None:
        self.messages.append(
            OutboundSlackMessage(
                recipient=slack_user_id,
                message_type="dm",
                text=text,
                sent_at=sent_at,
            )
        )

    def send_channel_message(self, channel: str, text: str, sent_at: datetime) -> None:
        self.messages.append(
            OutboundSlackMessage(
                recipient=channel,
                message_type="channel",
                text=text,
                sent_at=sent_at,
            )
        )

    def serialize(self) -> list[dict[str, str]]:
        return [
            {
                "recipient": item.recipient,
                "message_type": item.message_type,
                "text": item.text,
                "sent_at": item.sent_at.isoformat(),
            }
            for item in self.messages
        ]
