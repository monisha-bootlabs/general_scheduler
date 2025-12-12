import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


def send_email(subject: str, body: str, recipients: list):
    """
    Sends an email using SMTP.
    """
    SMTP_HOST = "smtp.gmail.com"
    SMTP_PORT = 587
    SENDER_EMAIL = "daraniswar.nexitence@gmail.com"
    SENDER_PASSWORD = "ytatnzvygnkhojus"    # Use App Password (not login password)

    # Create multipart message
    msg = MIMEMultipart()
    msg["From"] = SENDER_EMAIL
    msg["To"] = ", ".join(recipients)
    msg["Subject"] = subject

    msg.attach(MIMEText(body, "plain"))

    try:
        server = smtplib.SMTP(SMTP_HOST, SMTP_PORT)
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.sendmail(SENDER_EMAIL, recipients, msg.as_string())
        server.quit()

        return {"status": "success"}

    except Exception as e:
        return {"status": "error", "message": str(e)}


def send_email_job(job_id: int, payload: dict):
    """Wrapper for scheduler execution"""

    subject = payload.get("subject", "No Subject")
    body = payload.get("body", "No Message")
    recipients = payload.get("recipients", [])

    return send_email(subject, body, recipients)
