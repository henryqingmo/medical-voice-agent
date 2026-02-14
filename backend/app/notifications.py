from datetime import datetime


def send_sms_confirmation(phone: str | None, content: str) -> bool:
    if not phone:
        return False
    print(f"[SMS -> {phone}] {content}")
    return True


def send_email_confirmation(email: str | None, subject: str, content: str) -> bool:
    if not email:
        return False
    print(f"[EMAIL -> {email}] {subject}: {content}")
    return True


def build_confirmation_message(appointment_time: datetime, urgency: str) -> str:
    return (
        f"Your {urgency} appointment is scheduled for "
        f"{appointment_time.strftime('%Y-%m-%d %H:%M')}"
    )
