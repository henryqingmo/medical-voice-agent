from datetime import datetime
from typing import Any

from pydantic import BaseModel, EmailStr, Field


class StartSessionRequest(BaseModel):
    full_name: str | None = None
    phone: str | None = None
    email: EmailStr | None = None


class StartSessionResponse(BaseModel):
    session_id: str
    message: str
    next_question: str


class ConversationTurnRequest(BaseModel):
    transcript: str
    extracted_data: dict[str, Any] = Field(default_factory=dict)


class TriageResult(BaseModel):
    urgency: str
    rationale: str
    recommended_action: str


class ConversationTurnResponse(BaseModel):
    session_id: str
    message: str
    pending_fields: list[str]
    triage_result: TriageResult | None = None


class AppointmentRequest(BaseModel):
    mode: str = "in_person"


class AppointmentResponse(BaseModel):
    appointment_id: int
    scheduled_for: datetime
    urgency: str
    mode: str


class ConversationAdminView(BaseModel):
    id: str
    status: str
    collected_data: dict[str, Any]
    started_at: datetime
    updated_at: datetime


class AppointmentAdminView(BaseModel):
    id: int
    conversation_id: str
    urgency: str
    scheduled_for: datetime
    status: str
