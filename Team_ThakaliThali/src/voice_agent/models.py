from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any
from uuid import uuid4


class Intent(str, Enum):
    UNKNOWN = "unknown"
    ORDER_STATUS = "order_status"
    COMPLAINT = "complaint_registration"


class CallStep(str, Enum):
    GREETING = "greeting"
    WAITING_FOR_LANGUAGE = "waiting_for_language"
    WAITING_FOR_INTENT = "waiting_for_intent"
    WAITING_FOR_ORDER_ID = "waiting_for_order_id"
    PROVIDING_ORDER_STATUS = "providing_order_status"
    WAITING_FOR_COMPLAINT = "waiting_for_complaint"
    WAITING_FOR_CONFIRMATION = "waiting_for_confirmation"
    COMPLAINT_REGISTERED = "complaint_registered"
    ESCALATED = "escalated"
    DONE = "done"


@dataclass(slots=True)
class ConversationTurn:
    role: str
    text: str
    language: str = "en"
    created_at: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )


@dataclass(slots=True)
class NLUResult:
    raw_text: str
    intent: Intent = Intent.UNKNOWN
    language: str = "en"
    order_id: str | None = None
    complaint_text: str | None = None
    wants_human: bool = False
    confirmation: bool | None = None
    sentiment: str = "neutral"
    entities: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class ComplaintRecord:
    complaint_id: str
    session_id: str
    language: str
    order_id: str | None
    description: str
    sentiment: str
    created_at: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )


@dataclass(slots=True)
class OrderRecord:
    order_id: str
    customer_phone: str | None
    status: str
    eta: str
    summary: str


@dataclass(slots=True)
class AgentResponse:
    session_id: str
    text: str
    language: str
    step: CallStep
    audio_path: str | None = None
    end_call: bool = False
    escalate: bool = False
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class SessionState:
    session_id: str = field(default_factory=lambda: str(uuid4()))
    step: CallStep = CallStep.GREETING
    language: str = "en"
    intent: Intent = Intent.UNKNOWN
    order_id: str | None = None
    complaint_text: str | None = None
    sentiment: str = "neutral"
    wants_human: bool = False
    caller_phone: str | None = None
    history: list[ConversationTurn] = field(default_factory=list)

    def add_user_turn(self, text: str, language: str) -> None:
        self.history.append(ConversationTurn(role="user", text=text, language=language))

    def add_agent_turn(self, text: str, language: str) -> None:
        self.history.append(
            ConversationTurn(role="assistant", text=text, language=language)
        )
