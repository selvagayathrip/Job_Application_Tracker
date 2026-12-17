
from tests.factories import UserFactory, ApplicationFactory
from extensions import db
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
            application = ApplicationService.create_application({
                "company": "TCS",
                "role": "Python Developer",
                "status": "APPLIED",
                "user_id": user.id
            })

            assert application.id is not None
            assert application.company == "TCS"

            found = ApplicationService.get_application(application.id)
            assert found.role == "Python Developer"

            try:
                ApplicationService.create_application({
                    "company": "TCS",
                    "role": "Python Developer",
                    "user_id": user.id
                })
                assert False, "DuplicateApplication not raised"
            except DuplicateApplication:
                pass

            updated = ApplicationService.update_application(
                application.id,
                {
                    "company": "Infosys",
                    "status": "INTERVIEW"
                }
            )

            assert updated.company == "Infosys"
            assert updated.status == ApplicationStatus.INTERVIEW

            applications = ApplicationService.list_applications(
                user_id=user.id
            )
            assert len(applications[0]) == 1

            assert ApplicationService.delete_application(
                application.id
            ) is True

            try:
                ApplicationService.get_application(application.id)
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
        ApplicationFactory(user=user, company="Google")
        second = ApplicationFactory(user=user, company="Infosys")

        try:
            ApplicationService.update_application(
                second.id,
                {"company": "Google"}
            )
            assert False, "DuplicateApplication not raised"
        except DuplicateApplication:
            assert True


def test_get_application_not_found(test_app):
    with test_app.app_context():
        try:
            ApplicationService.get_application(99999)
            assert False
        except ApplicationNotFound:
            assert True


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


def test_update_role(test_app):
    with test_app.app_context():
        user = UserFactory()
        application = ApplicationFactory(user=user)

        updated = ApplicationService.update_application(
            application.id,
            {"role": "Backend Developer"}
        )
        assert updated.role == "Backend Developer"


def test_update_status(test_app):
    with test_app.app_context():
        user = UserFactory()
        application = ApplicationFactory(user=user)

        updated = ApplicationService.update_application(
            application.id,
            {"status": "INTERVIEW"}
        )
        assert updated.status == ApplicationStatus.INTERVIEW


def test_list_applications(test_app):
    with test_app.app_context():
        user = UserFactory()
        ApplicationFactory(user=user)
        ApplicationFactory(user=user)

        result = ApplicationService.list_applications(user_id=user.id)
        assert len(result[0]) == 2


def test_list_by_user(test_app):
    with test_app.app_context():
        user = UserFactory()
        ApplicationFactory(user=user)

        result = ApplicationService.list_applications(user_id=user.id)
        assert len(result[0]) == 1


def test_list_by_status(test_app):
    with test_app.app_context():
        user = UserFactory()
        ApplicationFactory(
            user=user,
            status=ApplicationStatus.APPLIED
        )

        result = ApplicationService.list_applications(
            user_id=user.id,
            status="APPLIED"
        )
        assert len(result[0]) == 1


def test_delete_not_found(test_app):
    with test_app.app_context():
        try:
            ApplicationService.delete_application(99999)
            assert False
        except ApplicationNotFound:
            assert True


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


def test_update_notes(test_app):
    with test_app.app_context():
        user = UserFactory()
        application = ApplicationFactory(user=user)

        updated = ApplicationService.update_application(
            application.id,
            {"notes": "Interview scheduled"}
        )
        assert updated.notes == "Interview scheduled"


def test_delete_without_resume(test_app):
    with test_app.app_context():
        user = UserFactory()
        application = ApplicationFactory(
            user=user,
            resume_path=None
        )
        assert ApplicationService.delete_application(application.id)


def test_default_status(test_app):
    with test_app.app_context():
        user = UserFactory()
        application = ApplicationService.create_application({
            "company": "Infosys",
            "role": "Python Developer",
            "user_id": user.id
        })
        assert application.status == ApplicationStatus.APPLIED


def test_update_keeps_company(test_app):
    with test_app.app_context():
        user = UserFactory()
        application = ApplicationFactory(user=user, company="TCS")

        updated = ApplicationService.update_application(
            application.id,
            {"role": "Software Engineer"}
        )
        assert updated.company == "TCS"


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


def test_update_keeps_role(test_app):
    with test_app.app_context():
        user = UserFactory()
        application = ApplicationFactory(
            user=user,
            role="Python Developer"
        )

        updated = ApplicationService.update_application(
            application.id,
            {"company": "Accenture"}
        )
        assert updated.role == "Python Developer"
