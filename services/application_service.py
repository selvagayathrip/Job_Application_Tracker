
import os
import logging
from flask import current_app
from extensions import db
from models.job import JobApplication, ApplicationStatus
from exceptions.application_exceptions import (
    ApplicationNotFound,
    DuplicateApplication
)

logger = logging.getLogger(__name__)


class ApplicationService:

    # CREATE
    @staticmethod
    def create_application(data):

        company = data["company"]
        role = data["role"]
        user_id = data["user_id"]

        existing = JobApplication.query.filter_by(
            company=company,
            role=role,
            user_id=user_id
        ).first()

        if existing:
            logger.warning("Duplicate application detected")
            raise DuplicateApplication(
                f"{company} - {role} already exists"
            )

        status = data.get("status", "APPLIED")

        if isinstance(status, str):
            status = ApplicationStatus(status)

        application = JobApplication(
            company=company,
            role=role,
            status=status,
            applied_date=data.get("applied_date"),
            notes=data.get("notes"),
            user_id=user_id
        )

        db.session.add(application)
        db.session.commit()

        logger.info("Application created: %s", application.id)

        return application

    # GET BY ID
    @staticmethod
    def get_application(application_id, user_id=None):

        application = db.session.get(
            JobApplication, application_id
        )

        if application is None:
            raise ApplicationNotFound(
                f"Application {application_id} not found"
            )

        if user_id is not None and application.user_id != user_id:
            raise ApplicationNotFound(
                f"Application {application_id} not found"
            )

        return application

    # UPDATE
    @staticmethod
    def update_application(application_id, data, user_id=None):

        application = ApplicationService.get_application(
            application_id, user_id
        )

        company = data.get("company", application.company)
        role = data.get("role", application.role)

        existing = JobApplication.query.filter(
            JobApplication.company == company,
            JobApplication.role == role,
            JobApplication.user_id == application.user_id,
            JobApplication.id != application_id
        ).first()

        if existing:
            raise DuplicateApplication(
                f"{company} - {role} already exists"
            )

        allowed_fields = [
            "company",
            "role",
            "status",
            "applied_date",
            "notes"
        ]

        for field in allowed_fields:
            if field in data:
                value = data[field]

                if field == "status" and isinstance(value, str):
                    value = ApplicationStatus(value)

                setattr(application, field, value)

        db.session.commit()

        logger.info("Application updated: %s", application_id)

        return application

    # DELETE
    @staticmethod
    def delete_application(application_id, user_id=None):

        application = ApplicationService.get_application(
            application_id, user_id
        )

        if application.resume_path:

            file_path = os.path.join(
                current_app.config["UPLOAD_FOLDER"],
                application.resume_path
            )

            if os.path.exists(file_path):
                os.remove(file_path)
                logger.info("Resume file deleted: %s", file_path)

        db.session.delete(application)
        db.session.commit()

        logger.info("Application deleted: %s", application_id)

        return True

    # LIST
    @staticmethod
    def list_applications(user_id=None, status=None):

        query = JobApplication.query

        if user_id is not None:
            query = query.filter_by(user_id=user_id)

        if status is not None:
            if isinstance(status, str):
                status = ApplicationStatus(status)

            query = query.filter_by(status=status)

        applications = query.all()

        logger.info("Retrieved %s applications", len(applications))

        return applications
