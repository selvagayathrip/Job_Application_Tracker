
from datetime import date
from api.app import app
from extensions import db
from models.job import User, JobApplication, ApplicationStatus
from services.application_service import ApplicationService
from exceptions.application_exceptions import (
    ApplicationNotFound,
    DuplicateApplication
)


def test_application_service_crud():

    with app.app_context():

        email = "service_test@example.com"

        old_user = User.query.filter_by(email=email).first()

        if old_user:
            JobApplication.query.filter_by(
                user_id=old_user.id
            ).delete(synchronize_session=False)
            db.session.delete(old_user)
            db.session.commit()

        user = User(
            username="service_test",
            email=email,
            password_hash="test_hash"
        )

        db.session.add(user)
        db.session.commit()

        try:
            # CREATE
            application = ApplicationService.create_application({
                "company": "TCS",
                "role": "Python Developer",
                "status": "APPLIED",
                "user_id": user.id
            })

            assert application.id is not None
            assert application.company == "TCS"

            # GET
            found = ApplicationService.get_application(
                application.id
            )

            assert found.role == "Python Developer"

            # DUPLICATE
            try:
                ApplicationService.create_application({
                    "company": "TCS",
                    "role": "Python Developer",
                    "user_id": user.id
                })
                assert False, "DuplicateApplication not raised"
            except DuplicateApplication:
                pass

            # UPDATE
            updated = ApplicationService.update_application(
                application.id,
                {
                    "company": "Infosys",
                    "status": "INTERVIEW"
                }
            )

            assert updated.company == "Infosys"
            assert updated.status == ApplicationStatus.INTERVIEW

            # LIST
            applications = ApplicationService.list_applications(
                user_id=user.id
            )

            assert len(applications) == 1

            # DELETE
            assert ApplicationService.delete_application(
                application.id
            ) is True

            # NOT FOUND
            try:
                ApplicationService.get_application(
                    application.id
                )
                assert False, "ApplicationNotFound not raised"
            except ApplicationNotFound:
                pass

        finally:
            db.session.rollback()

            JobApplication.query.filter_by(
                user_id=user.id
            ).delete(synchronize_session=False)

            db.session.delete(user)
            db.session.commit()
