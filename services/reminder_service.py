import logging
from datetime import datetime, timedelta

from apscheduler.schedulers.background import BackgroundScheduler
from models.job import JobApplication, ApplicationStatus
from services.email_service import send_interview_reminder

logger = logging.getLogger(__name__)

scheduler = BackgroundScheduler()


def send_interview_reminders(app):
    with app.app_context():
        now = datetime.now()

        applications = JobApplication.query.filter(
            JobApplication.status == ApplicationStatus.INTERVIEW,
            JobApplication.interview_at > now,
            JobApplication.interview_at <= now + timedelta(hours=24),
            JobApplication.reminder_sent.is_(False)
        ).all()

        for application in applications:
            if send_interview_reminder(
                application.user,
                application
            ):
                application.reminder_sent = True

        from extensions import db
        db.session.commit()


def start_scheduler(app):
    if not scheduler.running:
        scheduler.add_job(
            send_interview_reminders,
            "interval",
            minutes=5,
            args=[app],
            id="interview_reminders",
            replace_existing=True
        )
        scheduler.start()
        logger.info("Interview reminder scheduler started")