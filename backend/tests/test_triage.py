from app.triage import classify_triage


def test_emergency_triage():
    result = classify_triage(
        {
            "primary_symptom": "chest pain",
            "severity": 8,
            "duration_hours": 2,
            "related_symptoms": ["shortness of breath"],
        }
    )
    assert result.urgency == "er"


def test_urgent_triage():
    result = classify_triage(
        {
            "primary_symptom": "high fever",
            "severity": 6,
            "duration_hours": 24,
            "related_symptoms": [],
        }
    )
    assert result.urgency == "urgent"


def test_routine_triage():
    result = classify_triage(
        {
            "primary_symptom": "back pain",
            "severity": 4,
            "duration_hours": 48,
            "related_symptoms": [],
        }
    )
    assert result.urgency == "routine"


def test_no_appointment_triage():
    result = classify_triage(
        {
            "primary_symptom": "seasonal allergies",
            "severity": 1,
            "duration_hours": 6,
            "related_symptoms": ["runny nose"],
        }
    )
    assert result.urgency == "no_appointment"
