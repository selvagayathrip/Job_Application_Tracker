
import math

from extensions import db
from models.job import JobApplication, ApplicationStatus
from exceptions.application_exceptions import (
    ApplicationNotFound,
    DuplicateApplication
)


class ApplicationService:

    @staticmethod
    def _to_status(value):
        if isinstance(value, ApplicationStatus):
            return value

        try:
            return ApplicationStatus[value.upper()]
        except (KeyError, AttributeError):
            raise ValueError(f"Invalid status: {value}")

    @staticmethod
    def _check_duplicate(user_id, company, role, exclude_id=None):
        query = JobApplication.query.filter_by(
            user_id=user_id,
            company=company,
            role=role
        )

        if exclude_id is not None:
            query = query.filter(
                JobApplication.id != exclude_id
            )

        if query.first():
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
            notes=data.get("notes"),
            resume_path=data.get("resume_path"),
            user_id=data["user_id"]
        )

        db.session.add(application)
        db.session.commit()
        return application

    @staticmethod
    def get_application(application_id, user_id=None):
        query = JobApplication.query.filter_by(id=application_id)

        if user_id is not None:
            query = query.filter_by(user_id=user_id)

        application = query.first()

        if application is None:
            raise ApplicationNotFound()

        return application

    @staticmethod
    def update_application(application_id, data, user_id=None):
        application = ApplicationService.get_application(
            application_id, user_id
        )

        company = data.get("company", application.company)
        role = data.get("role", application.role)

        ApplicationService._check_duplicate(
            application.user_id,
            company,
            role,
            exclude_id=application.id
        )

        for field in ("company", "role", "notes", "resume_path"):
            if field in data:
                setattr(application, field, data[field])

        if "status" in data:
            application.status = ApplicationService._to_status(
                data["status"]
            )

        db.session.commit()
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
    def list_applications(
        user_id=None, status=None, page=1, per_page=10
    ):
        query = JobApplication.query

        if user_id is not None:
            query = query.filter_by(user_id=user_id)

        if status:
            query = query.filter_by(
                status=ApplicationService._to_status(status)
            )

        total = query.count()

        applications = (
            query.order_by(JobApplication.id)
            .offset((page - 1) * per_page)
            .limit(per_page)
            .all()
        )

        total_pages = math.ceil(total / per_page) if total else 0

        return applications, total, total_pages

    @staticmethod
    def get_application_stats(user_id):
        stats = {
            status.name: 0
            for status in ApplicationStatus
        }

        results = (
            db.session.query(
                JobApplication.status,
                db.func.count(JobApplication.id)
            )
            .filter_by(user_id=user_id)
            .group_by(JobApplication.status)
            .all()
        )

        for status, count in results:
            stats[status.value] = count

        return stats
