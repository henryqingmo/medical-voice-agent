from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from sqlalchemy.orm import Session

from .config import settings
from .database import Base, engine, get_db
from .models import Appointment, Conversation, Patient
from .notifications import (
    build_confirmation_message,
    send_email_confirmation,
    send_sms_confirmation,
)
from .schemas import (
    AppointmentAdminView,
    AppointmentRequest,
    AppointmentResponse,
    ConversationAdminView,
    ConversationTurnRequest,
    ConversationTurnResponse,
    StartSessionRequest,
    StartSessionResponse,
    TriageResult,
)
from .services import FIELD_QUESTIONS, find_missing_fields, process_turn, schedule_appointment, start_session

Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.app_name)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allow_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def healthcheck():
    return {"status": "ok", "service": settings.app_name}


@app.post(f"{settings.api_prefix}/voice/sessions/start", response_model=StartSessionResponse)
def api_start_session(payload: StartSessionRequest, db: Session = Depends(get_db)):
    session = start_session(db, payload.model_dump())
    return StartSessionResponse(
        session_id=session.id,
        message="Hello, I can help triage your symptoms and schedule care.",
        next_question=FIELD_QUESTIONS["primary_symptom"],
    )


@app.post(
    f"{settings.api_prefix}/voice/sessions/{{session_id}}/turn",
    response_model=ConversationTurnResponse,
)
def api_process_turn(session_id: str, payload: ConversationTurnRequest, db: Session = Depends(get_db)):
    result = process_turn(db, session_id, payload.transcript, payload.extracted_data)
    if not result:
        raise HTTPException(status_code=404, detail="Session not found")

    conversation, missing, triage = result
    pending = find_missing_fields(conversation.collected_data)

    return ConversationTurnResponse(
        session_id=session_id,
        message=(triage.recommended_action if triage else FIELD_QUESTIONS[missing[0]]),
        pending_fields=pending,
        triage_result=(
            TriageResult(
                urgency=triage.urgency,
                rationale=triage.rationale,
                recommended_action=triage.recommended_action,
            )
            if triage
            else None
        ),
    )


@app.post(
    f"{settings.api_prefix}/voice/sessions/{{session_id}}/schedule",
    response_model=AppointmentResponse,
)
def api_schedule_appointment(session_id: str, payload: AppointmentRequest, db: Session = Depends(get_db)):
    appointment = schedule_appointment(db, session_id, payload.mode)
    if not appointment:
        raise HTTPException(status_code=400, detail="Appointment cannot be scheduled for this session")

    conversation = db.get(Conversation, session_id)
    patient = db.get(Patient, conversation.patient_id) if conversation and conversation.patient_id else None
    message = build_confirmation_message(appointment.scheduled_for, appointment.urgency)
    send_sms_confirmation(patient.phone if patient else None, message)
    send_email_confirmation(
        patient.email if patient else None,
        subject="Appointment Confirmation",
        content=message,
    )

    return AppointmentResponse(
        appointment_id=appointment.id,
        scheduled_for=appointment.scheduled_for,
        urgency=appointment.urgency,
        mode=appointment.mode,
    )


@app.get(f"{settings.api_prefix}/admin/conversations", response_model=list[ConversationAdminView])
def api_admin_conversations(db: Session = Depends(get_db)):
    conversations = db.scalars(select(Conversation).order_by(Conversation.updated_at.desc())).all()
    return conversations


@app.get(f"{settings.api_prefix}/admin/appointments", response_model=list[AppointmentAdminView])
def api_admin_appointments(db: Session = Depends(get_db)):
    appointments = db.scalars(select(Appointment).order_by(Appointment.scheduled_for.desc())).all()
    return appointments
