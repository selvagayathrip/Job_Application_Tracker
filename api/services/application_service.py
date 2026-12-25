
import math
import os
import logging
from datetime import datetime, timedelta

from extensions import db
from models.job import JobApplication, ApplicationStatus
from exceptions.application_exceptions import (
    ApplicationNotFound,
    DuplicateApplication
)
from api.services.slack_service import send_slack_notification
from api.services.webhook_service import send_webhook


logger = logging.getLogger(__name__)


class ApplicationService:

    @staticmethod
    def _to_status(value):
        if isinstance(value, ApplicationStatus):
            return value

        try:
            return ApplicationStatus[value.upper()]
        except (KeyError, AttributeError):
            raise ValueError("Invalid application status")

    @staticmethod
    def _check_duplicate(user_id, company, role, exclude_id=None):
        application = JobApplication.query.filter_by(
            user_id=user_id,
            company=company,
            role=role
        )

        if exclude_id:
            application = application.filter(
                JobApplication.id != exclude_id
            )

        if application.first():
            raise DuplicateApplication()

    @staticmethod
    def create_application(data):
        ApplicationService._check_duplicate(
            data["user_id"],
            data["company"],
            data["role"]
        )

        application = JobApplication(
            company=data["company"],
            role=data["role"],
            status=ApplicationService._to_status(
                data.get("status", "APPLIED")
            ),
            applied_date=data.get("applied_date"),
            notes=data.get("notes"),
            interview_at=data.get("interview_at"),
            resume_path=data.get("resume_path"),
            user_id=data["user_id"]
        )

        db.session.add(application)
        db.session.commit()

        return application

    @staticmethod
    def get_application(application_id, user_id=None):
        application = JobApplication.query.filter_by(
            id=application_id
        )

        if user_id is not None:
            application = application.filter_by(user_id=user_id)

        result = application.first()

        if result is None:
            raise ApplicationNotFound()

        return result

    @staticmethod
    def update_application(application_id, data, user_id=None):
        application = ApplicationService.get_application(
            application_id, user_id
        )

        old_status = application.status

        company = data.get("company", application.company)
        role = data.get("role", application.role)

        ApplicationService._check_duplicate(
            application.user_id,
            company,
            role,
            application.id
        )

        if "company" in data:
            application.company = data["company"]

        if "role" in data:
            application.role = data["role"]

        if "notes" in data:
            application.notes = data["notes"]

        if "resume_path" in data:
            application.resume_path = data["resume_path"]

        if "applied_date" in data:
            application.applied_date = data["applied_date"]

        if "interview_at" in data:
            application.interview_at = data["interview_at"]
            application.reminder_sent = False

        if "status" in data:
            application.status = ApplicationService._to_status(
                data["status"]
            )

            if application.status == ApplicationStatus.INTERVIEW:
                application.reminder_sent = False

        db.session.commit()

        # Send webhook whenever application status changes
        if old_status != application.status:
            webhook_url = os.getenv("WEBHOOK_URL")

            if webhook_url:
                payload = {
                    "event": "application.status_changed",
                    "application_id": application.id,
                    "company": application.company,
                    "role": application.role,
                    "old_status": old_status.value,
                    "status": application.status.value,
                    "user_id": application.user_id
                }

                try:
                    send_webhook(webhook_url, payload)
                    logger.info("Webhook sent successfully")
                except Exception:
                    logger.exception("Webhook delivery failed")

        # Send Slack notification when status changes to OFFER
        if (
            old_status != ApplicationStatus.OFFER
            and application.status == ApplicationStatus.OFFER
        ):
            message = (
                "New Job Offer!\n"
                f"Company: {application.company}\n"
                f"Role: {application.role}\n"
                "Status: OFFER"
            )

            send_slack_notification(message)

        return application

    @staticmethod
    def delete_application(application_id, user_id=None):
        application = ApplicationService.get_application(
            application_id, user_id
        )

        db.session.delete(application)
        db.session.commit()

        return True

    @staticmethod
    def list_applications(user_id=None, status=None, page=1, per_page=10):
        query = JobApplication.query

        if user_id is not None:
            query = query.filter_by(user_id=user_id)

        if status:
            query = query.filter_by(
                status=ApplicationService._to_status(status)
            )

        total = query.count()

        applications = query.order_by(
            JobApplication.id
        ).offset(
            (page - 1) * per_page
        ).limit(per_page).all()

        total_pages = math.ceil(total / per_page) if total > 0 else 0

        return applications, total, total_pages

    @staticmethod
    def get_recently_updated_applications(user_id):
        last_week = datetime.utcnow() - timedelta(days=7)

        applications = JobApplication.query.filter(
            JobApplication.user_id == user_id,
            JobApplication.updated_at >= last_week
        ).order_by(
            JobApplication.updated_at.desc()
        ).all()

        return applications

    @staticmethod
    def get_application_stats(user_id):
        stats = {}

        for status in ApplicationStatus:
            stats[status.name] = 0

        results = db.session.query(
            JobApplication.status,
            db.func.count(JobApplication.id)
        ).filter_by(
            user_id=user_id
        ).group_by(
            JobApplication.status
        ).all()

        for status, count in results:
            stats[status.value] = count

        return stats
