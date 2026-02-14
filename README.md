# Medical Voice Agent

Conversational voice AI system for hospital appointment scheduling with symptom-based triage.

## What this MVP includes
- Voice-session API workflow for symptom collection with targeted follow-up prompts.
- Rule-based triage classification (`no_appointment`, `routine`, `urgent`, `er`).
- Appointment scheduling workflow for routine/urgent outcomes.
- SMS/email confirmation hooks (console-backed adapters; replace with Twilio/SendGrid).
- Admin APIs to review conversations, triage context, and appointment records.
- React admin dashboard for basic operational visibility.

## Tech stack
- Backend: FastAPI + SQLAlchemy
- Database: SQLite by default (switchable to PostgreSQL via `DATABASE_URL`)
- Frontend: React + Vite
- Triage: Deterministic rule engine (`backend/app/triage.py`)

## Project structure
- `/backend/app/main.py`: API entrypoint
- `/backend/app/services.py`: conversation flow + scheduling logic
- `/backend/app/triage.py`: urgency classification rules
- `/backend/app/models.py`: persistence models
- `/frontend/src/App.jsx`: admin dashboard UI

## Local run
### 1) Backend
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

API docs: `http://localhost:8000/docs`

### 2) Frontend
```bash
cd frontend
npm install
npm run dev
```

Dashboard: `http://localhost:5173`

## Example API flow
```bash
# Start session
curl -X POST http://localhost:8000/api/voice/sessions/start \
  -H "Content-Type: application/json" \
  -d '{"full_name":"Jane Doe","phone":"+15551234567","email":"jane@example.com"}'

# Send turn with extracted fields
curl -X POST http://localhost:8000/api/voice/sessions/<session_id>/turn \
  -H "Content-Type: application/json" \
  -d '{
    "transcript":"I have chest pain for 2 hours and feel shortness of breath",
    "extracted_data":{
      "primary_symptom":"chest pain",
      "onset":"2 hours ago",
      "severity":8,
      "location":"chest",
      "duration_hours":2,
      "related_symptoms":["shortness of breath"]
    }
  }'
```

## Important safety note
This project is a prototype and not a substitute for licensed clinical judgment. Production healthcare deployment requires medical governance, legal/compliance review, robust validation, and secure HIPAA-compliant infrastructure.
