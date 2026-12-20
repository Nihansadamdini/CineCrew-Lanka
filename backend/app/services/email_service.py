import smtplib
from email.message import EmailMessage

from app.core.config import settings


def send_email(to: str, subject: str, body: str) -> None:
    """Sends an email. If SMTP is not configured, prints it in the terminal (development)."""
    if not settings.SMTP_HOST:
        print("\n========== EMAIL (console mode, SMTP not configured) ==========")
        print(f"To: {to}\nSubject: {subject}\n\n{body}")
        print("===============================================================\n")
        return

    message = EmailMessage()
    message["From"] = settings.SMTP_FROM
    message["To"] = to
    message["Subject"] = subject
    message.set_content(body)

    with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=10) as server:
        server.starttls()
        if settings.SMTP_USER:
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
        server.send_message(message)