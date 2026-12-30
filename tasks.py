
import os
from PyPDF2 import PdfReader

from api.celery_config import celery
from api.app import app
from extensions import db
from models.job import JobApplication


@celery.task
def test_celery_task():
    print("Celery background task is running!")
    return "SUCCESS"


@celery.task
def parse_resume_task(application_id):

    with app.app_context():

        application = db.session.get(JobApplication, application_id)

        if not application or not application.resume_path:
            return "Resume or application not found"

        file_path = os.path.join(
            app.config["UPLOAD_FOLDER"],
            application.resume_path
        )

        reader = PdfReader(file_path)

        resume_text = ""

        for page in reader.pages:
            resume_text += page.extract_text() or ""

        skills_list = [
            "Python", "Java", "Flask", "Django",
            "SQL", "PostgreSQL", "HTML", "CSS",
            "JavaScript", "React"
        ]

        extracted_skills = [
            skill for skill in skills_list
            if skill.lower() in resume_text.lower()
        ]

        application.resume_text = resume_text
        application.extracted_skills = extracted_skills

        db.session.commit()

        return {
            "application_id": application_id,
            "extracted_skills": extracted_skills
        }
from datetime import datetime, timedelta
from api.services.email_service import send_stale_application_alert


@celery.task
def check_stale_applications():

    with app.app_context():

        cutoff_date = datetime.utcnow() - timedelta(days=14)

        stale_applications = JobApplication.query.filter(
            JobApplication.updated_at <= cutoff_date
        ).all()

        sent_count = 0

        for application in stale_applications:
            if send_stale_application_alert(
                application.user,
                application
            ):
                sent_count += 1

        return {
            "stale_applications": len(stale_applications),
            "alerts_sent": sent_count
        }
