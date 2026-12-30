import logging
from flask import render_template, current_app
from flask_mail import Message
from extensions import mail
logger = logging.getLogger(__name__)
def send_weekly_digest(user, applications):
    try:
        html_content = render_template(
            "emails/weekly_digest.html",
            username=user.email,
            applications=applications
        )
        message = Message(
            subject="Your Weekly Job Application Digest",
            recipients=[user.email],
            html=html_content
        )
        mail.send(message)
        logger.info(
            "Weekly digest email sent successfully to %s",
            user.email
        )
        return True
    except Exception:
        logger.exception("Failed to send weekly digest email")
        return False
def send_interview_reminder(user, application):
    try:
        html_content = render_template(
            "emails/interview_reminder.html",
            username=user.email,
            company=application.company,
            role=application.role,
            interview_at=application.interview_at
        )

        message = Message(
            subject="Interview Reminder - Job Tracker",
            recipients=[user.email],
            html=html_content
        )

        mail.send(message)

        logger.info(
            "Interview reminder sent to %s",
            user.email
        )
        return True

    except Exception:
        logger.exception("Failed to send interview reminder")
        return False
def send_stale_application_alert(user, application):
    try:
        html_content = render_template(
            "emails/stale_application.html",
            username=user.email,
            company=application.company,
            role=application.role,
            status=application.status.value
        )

        message = Message(
            subject="Stale Application Alert - Job Tracker",
            recipients=[user.email],
            html=html_content
        )

        mail.send(message)

        logger.info("Stale application alert sent to %s", user.email)
        return True

    except Exception:
        logger.exception("Failed to send stale application alert")
        return False