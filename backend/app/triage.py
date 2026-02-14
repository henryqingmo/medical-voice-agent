from dataclasses import dataclass


@dataclass
class TriageDecisionResult:
    urgency: str
    rationale: str
    recommended_action: str


EMERGENCY_KEYWORDS = {
    "chest pain",
    "shortness of breath",
    "difficulty breathing",
    "fainting",
    "seizure",
    "stroke",
    "slurred speech",
    "severe bleeding",
    "suicidal",
}


URGENT_KEYWORDS = {
    "high fever",
    "persistent vomiting",
    "dehydration",
    "worsening pain",
    "infection",
}


def classify_triage(data: dict) -> TriageDecisionResult:
    symptom = str(data.get("primary_symptom", "")).lower()
    related = [str(item).lower() for item in data.get("related_symptoms", [])]
    severity = int(data.get("severity", 0))
    duration_hours = int(data.get("duration_hours", 0))

    if severity >= 9 or symptom in EMERGENCY_KEYWORDS or any(k in related for k in EMERGENCY_KEYWORDS):
        return TriageDecisionResult(
            urgency="er",
            rationale="Symptoms indicate possible life-threatening condition.",
            recommended_action="Advise immediate emergency department visit or call 911.",
        )

    if severity >= 7 or duration_hours >= 72 or symptom in URGENT_KEYWORDS or any(k in related for k in URGENT_KEYWORDS):
        return TriageDecisionResult(
            urgency="urgent",
            rationale="Symptoms require rapid clinical assessment.",
            recommended_action="Book same-day/next-day urgent appointment.",
        )

    if severity <= 2 and duration_hours <= 24 and symptom in {"runny nose", "mild sore throat", "seasonal allergies"}:
        return TriageDecisionResult(
            urgency="no_appointment",
            rationale="Symptoms appear mild and self-limited.",
            recommended_action="Provide self-care guidance and safety-net advice.",
        )

    return TriageDecisionResult(
        urgency="routine",
        rationale="Non-emergent symptoms still warrant outpatient follow-up.",
        recommended_action="Book routine appointment within the week.",
    )
