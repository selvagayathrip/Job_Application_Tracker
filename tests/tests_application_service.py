from tests.factories import UserFactory, ApplicationFactory
from datetime import date
from extensions import db
from unittest.mock import patch
from models.job import User, JobApplication, ApplicationStatus
from services.application_service import ApplicationService
from exceptions.application_exceptions import (
    ApplicationNotFound,
    DuplicateApplication
)

def test_application_service_crud(test_app):

    with test_app.app_context():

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
def test_factories_create_data(test_app):
    with test_app.app_context():
        user = UserFactory() 
        application = ApplicationFactory(user=user)
        assert user.id is not None
        assert application.id is not None
        assert application.user_id == user.id
def test_create_application_success(test_app):
    with test_app.app_context():
        user = UserFactory()

        application = ApplicationService.create_application({
            "company": "Google",
            "role": "Python Developer",
            "user_id": user.id
        })

        assert application.company == "Google"
        assert application.role == "Python Developer"
        assert application.user_id == user.id
def test_get_application_success(test_app):
    with test_app.app_context():
        user = UserFactory()
        application = ApplicationFactory(user=user)

        result = ApplicationService.get_application(application.id)

        assert result.id == application.id
        assert result.company == application.company
def test_update_application_success(test_app):
    with test_app.app_context():
        user = UserFactory()
        application = ApplicationFactory(user=user)

        updated = ApplicationService.update_application(
            application.id,
            {"company": "Infosys"}
        )

        assert updated.company == "Infosys"
        assert updated.role == "Python Developer"
def test_delete_application_success(test_app):
    with test_app.app_context():
        user = UserFactory()
        application = ApplicationFactory(user=user)

        result = ApplicationService.delete_application(application.id)

        assert result is True

        try:
            ApplicationService.get_application(application.id)
            assert False, "ApplicationNotFound not raised"
        except ApplicationNotFound:
            assert True
def test_duplicate_application_update(test_app):
    with test_app.app_context():
        user = UserFactory()

        first = ApplicationFactory(
            user=user,
            company="Google"
        )

        second = ApplicationFactory(
            user=user,
            company="Infosys"
        )

        try:
            ApplicationService.update_application(
                second.id,
                {"company": "Google"}
            )
            assert False, "DuplicateApplication not raised"

        except DuplicateApplication:
            assert True

# 8. Get application - not found
def test_get_application_not_found(test_app):
    with test_app.app_context():
        try:
            ApplicationService.get_application(99999)
            assert False
        except ApplicationNotFound:
            assert True


# 9. Duplicate application creation
def test_duplicate_application(test_app):
    with test_app.app_context():
        user = UserFactory()
        ApplicationFactory(user=user, company="Google")

        try:
            ApplicationService.create_application({
                "company": "Google",
                "role": "Python Developer",
                "user_id": user.id
            })
            assert False
        except DuplicateApplication:
            assert True


# 10. Update application role
def test_update_role(test_app):
    with test_app.app_context():
        user = UserFactory()
        application = ApplicationFactory(user=user)

        updated = ApplicationService.update_application(
            application.id, {"role": "Backend Developer"}
        )
        assert updated.role == "Backend Developer"


# 11. Update application status
def test_update_status(test_app):
    with test_app.app_context():
        user = UserFactory()
        application = ApplicationFactory(user=user)

        updated = ApplicationService.update_application(
            application.id, {"status": "INTERVIEW"}
        )
        assert updated.status == ApplicationStatus.INTERVIEW


# 12. List all applications
def test_list_applications(test_app):
    with test_app.app_context():
        user = UserFactory()
        ApplicationFactory(user=user)
        ApplicationFactory(user=user)

        result = ApplicationService.list_applications()
        assert len(result) == 2


# 13. List by user
def test_list_by_user(test_app):
    with test_app.app_context():
        user = UserFactory()
        ApplicationFactory(user=user)

        result = ApplicationService.list_applications(user_id=user.id)
        assert len(result) == 1


# 14. List by status
def test_list_by_status(test_app):
    with test_app.app_context():
        user = UserFactory()
        ApplicationFactory(user=user, status=ApplicationStatus.APPLIED)

        result = ApplicationService.list_applications(
            status="APPLIED"
        )
        assert len(result) == 1


# 15. Delete application not found
def test_delete_not_found(test_app):
    with test_app.app_context():
        try:
            ApplicationService.delete_application(99999)
            assert False
        except ApplicationNotFound:
            assert True


# 16. Create with notes
def test_create_with_notes(test_app):
    with test_app.app_context():
        user = UserFactory()
        application = ApplicationService.create_application({
            "company": "Amazon",
            "role": "Developer",
            "notes": "Applied online",
            "user_id": user.id
        })
        assert application.notes == "Applied online"


# 17. Update notes
def test_update_notes(test_app):
    with test_app.app_context():
        user = UserFactory()
        application = ApplicationFactory(user=user)

        updated = ApplicationService.update_application(
            application.id, {"notes": "Interview scheduled"}
        )
        assert updated.notes == "Interview scheduled"


# 18. Delete application without resume
def test_delete_without_resume(test_app):
    with test_app.app_context():
        user = UserFactory()
        application = ApplicationFactory(user=user, resume_path=None)

        assert ApplicationService.delete_application(application.id)


# 19. Create with default status
def test_default_status(test_app):
    with test_app.app_context():
        user = UserFactory()
        application = ApplicationService.create_application({
            "company": "Infosys",
            "role": "Python Developer",
            "user_id": user.id
        })
        assert application.status == ApplicationStatus.APPLIED


# 20. Update keeps existing company
def test_update_keeps_company(test_app):
    with test_app.app_context():
        user = UserFactory()
        application = ApplicationFactory(user=user, company="TCS")

        updated = ApplicationService.update_application(
            application.id, {"role": "Software Engineer"}
        )
        assert updated.company == "TCS"


# 21. Create with phone screen status
def test_create_phone_screen_status(test_app):
    with test_app.app_context():
        user = UserFactory()
        application = ApplicationService.create_application({
            "company": "Wipro",
            "role": "Developer",
            "status": "PHONE_SCREEN",
            "user_id": user.id
        })
        assert application.status == ApplicationStatus.PHONE_SCREEN


# 22. Update keeps existing role
def test_update_keeps_role(test_app):
    with test_app.app_context():
        user = UserFactory()
        application = ApplicationFactory(
            user=user, role="Python Developer"
        )

        updated = ApplicationService.update_application(
            application.id, {"company": "Accenture"}
        )
        assert updated.role == "Python Developer"
