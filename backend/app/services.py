import uuid
from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import Appointment, Conversation, Patient, TriageDecision
from .triage import classify_triage

REQUIRED_FIELDS = [
    "primary_symptom",
    "onset",
    "severity",
    "location",
    "duration_hours",
    "related_symptoms",
]

FIELD_QUESTIONS = {
    "primary_symptom": "What is your main symptom today?",
    "onset": "When did this start?",
    "severity": "On a scale of 0 to 10, how severe is it?",
    "location": "Where is the symptom located?",
    "duration_hours": "How long has this been going on (in hours)?",
    "related_symptoms": "Do you have any related symptoms such as fever, dizziness, or nausea?",
}


def _normalize_data(data: dict) -> dict:
    if "related_symptoms" in data and isinstance(data["related_symptoms"], str):
        data["related_symptoms"] = [part.strip() for part in data["related_symptoms"].split(",") if part.strip()]
    return data


def find_missing_fields(collected_data: dict) -> list[str]:
    missing: list[str] = []
    for field in REQUIRED_FIELDS:
        value = collected_data.get(field)
        if value is None or value == "" or value == []:
            missing.append(field)
    return missing


def start_session(db: Session, patient_payload: dict) -> Conversation:
    patient = None
    if patient_payload.get("full_name"):
        patient = Patient(
            full_name=patient_payload["full_name"],
            phone=patient_payload.get("phone"),
            email=patient_payload.get("email"),
        )
        db.add(patient)
        db.flush()

    session_id = str(uuid.uuid4())
    conversation = Conversation(
        id=session_id,
        patient_id=patient.id if patient else None,
        status="active",
        collected_data={},
        turns=[],
    )
    db.add(conversation)
    db.commit()
    db.refresh(conversation)
    return conversation


def process_turn(db: Session, session_id: str, transcript: str, extracted_data: dict):
    conversation = db.get(Conversation, session_id)
    if not conversation:
        return None

    payload = _normalize_data(extracted_data.copy())
    merged = {**(conversation.collected_data or {}), **payload}

    turns = list(conversation.turns or [])
    turns.append({"speaker": "patient", "text": transcript, "timestamp": datetime.utcnow().isoformat()})

    missing = find_missing_fields(merged)
    triage_record = None
    if missing:
        next_field = missing[0]
        reply = FIELD_QUESTIONS[next_field]
    else:
        decision = classify_triage(merged)
        triage_record = TriageDecision(
            conversation_id=session_id,
            urgency=decision.urgency,
            rationale=decision.rationale,
            recommended_action=decision.recommended_action,
        )
        db.add(triage_record)
        conversation.status = "triaged"
        reply = decision.recommended_action

    turns.append({"speaker": "agent", "text": reply, "timestamp": datetime.utcnow().isoformat()})

    conversation.collected_data = merged
    conversation.turns = turns
    conversation.updated_at = datetime.utcnow()
    db.commit()

    if triage_record:
        db.refresh(triage_record)

    return conversation, missing, triage_record


def get_latest_triage(db: Session, session_id: str) -> TriageDecision | None:
    stmt = (
        select(TriageDecision)
        .where(TriageDecision.conversation_id == session_id)
        .order_by(TriageDecision.created_at.desc())
        .limit(1)
    )
    return db.execute(stmt).scalar_one_or_none()


def schedule_appointment(db: Session, session_id: str, mode: str) -> Appointment | None:
    conversation = db.get(Conversation, session_id)
    if not conversation:
        return None

    triage = get_latest_triage(db, session_id)
    if not triage or triage.urgency in {"er", "no_appointment"}:
        return None

    now = datetime.utcnow().replace(minute=0, second=0, microsecond=0)
    if triage.urgency == "urgent":
        scheduled_for = now + timedelta(hours=4)
    else:
        scheduled_for = now + timedelta(days=3)

    appointment = Appointment(
        patient_id=conversation.patient_id,
        conversation_id=session_id,
        urgency=triage.urgency,
        scheduled_for=scheduled_for,
        mode=mode,
        status="scheduled",
    )
    conversation.status = "scheduled"
    db.add(appointment)
    db.commit()
    db.refresh(appointment)
    return appointment
