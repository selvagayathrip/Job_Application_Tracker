from tests.factories import UserFactory, ApplicationFactory
from extensions import db
from models.job import User, JobApplication, ApplicationStatus
from api.services.application_service import ApplicationService
from exceptions.application_exceptions import (
    ApplicationNotFound,
    DuplicateApplication
)
# Test all CRUD operations
def test_crud(test_app):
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
            # Test duplicate application error
            try:
                ApplicationService.create_application({
                    "company": "TCS",
                    "role": "Python Developer",
                    "user_id": user.id
                })
                assert False, "DuplicateApplication not raised"
            except DuplicateApplication:
                pass
                
            # Test application update
            updated = ApplicationService.update_application(
                application.id,
                {
                    "company": "Infosys",
                    "status": "INTERVIEW"
                }
            )
            assert updated.company == "Infosys"
            assert updated.status == ApplicationStatus.INTERVIEW
            # Test application listing
            applications = ApplicationService.list_applications(
                user_id=user.id
            )
            assert len(applications[0]) == 1
            # Test application deletion
            assert ApplicationService.delete_application(
                application.id
            ) is True
            # Test application not found after deletion
            try:
                ApplicationService.get_application(application.id)
                assert False, "ApplicationNotFound not raised"
            except ApplicationNotFound:
                pass
        finally:
            # Clean up test data
            db.session.rollback()
            JobApplication.query.filter_by(
                user_id=user.id
            ).delete(synchronize_session=False)
            db.session.delete(user)
            db.session.commit()
# Test factory data creation
def test_factory(test_app):
    with test_app.app_context():
        user = UserFactory()
        application = ApplicationFactory(user=user)
        assert user.id is not None
        assert application.id is not None
        assert application.user_id == user.id
# Test application creation
def test_create(test_app):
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
# Test application retrieval
def test_get(test_app):
    with test_app.app_context():
        user = UserFactory()
        application = ApplicationFactory(user=user)
        result = ApplicationService.get_application(application.id)
        assert result.id == application.id
        assert result.company == application.company
# Test application update
def test_update(test_app):
    with test_app.app_context():
        user = UserFactory()
        application = ApplicationFactory(user=user)
        updated = ApplicationService.update_application(
            application.id,
            {"company": "Infosys"}
        )
        assert updated.company == "Infosys"
        assert updated.role == "Python Developer"
# Test application deletion
def test_delete(test_app):
    with test_app.app_context():
        user = UserFactory()
        application = ApplicationFactory(user=user)
        result = ApplicationService.delete_application(application.id)
        assert result is True
        # Check application not found after deletion
        try:
            ApplicationService.get_application(application.id)
            assert False, "ApplicationNotFound not raised"
        except ApplicationNotFound:
            assert True
# Test duplicate application during update
def test_dup_update(test_app):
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
# Test application not found error
def test_not_found(test_app):
    with test_app.app_context():
        try:
            ApplicationService.get_application(99999)
            assert False
        except ApplicationNotFound:
            assert True
# Test duplicate application creation
def test_duplicate(test_app):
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
# Test role update
def test_role(test_app):
    with test_app.app_context():
        user = UserFactory()
        application = ApplicationFactory(user=user)
        updated = ApplicationService.update_application(
            application.id,
            {"role": "Backend Developer"}
        )
        assert updated.role == "Backend Developer"
# Test status update
def test_status(test_app):
    with test_app.app_context():
        user = UserFactory()
        application = ApplicationFactory(user=user)
        updated = ApplicationService.update_application(
            application.id,
            {"status": "INTERVIEW"}
        )
        assert updated.status == ApplicationStatus.INTERVIEW
# Test listing applications
def test_list(test_app):
    with test_app.app_context():
        user = UserFactory()
        ApplicationFactory(user=user)
        ApplicationFactory(user=user)
        result = ApplicationService.list_applications(user_id=user.id)
        assert len(result[0]) == 2
# Test listing applications by user
def test_user_list(test_app):
    with test_app.app_context():
        user = UserFactory()
        ApplicationFactory(user=user)
        result = ApplicationService.list_applications(user_id=user.id)
        assert len(result[0]) == 1
# Test filtering applications by status
def test_status_list(test_app):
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
# Test deleting a non-existing application
def test_delete_missing(test_app):
    with test_app.app_context():
        try:
            ApplicationService.delete_application(99999)
            assert False
        except ApplicationNotFound:
            assert True
# Test creating application with notes
def test_create_notes(test_app):
    with test_app.app_context():
        user = UserFactory()
        application = ApplicationService.create_application({
            "company": "Amazon",
            "role": "Developer",
            "notes": "Applied online",
            "user_id": user.id
        })
        assert application.notes == "Applied online"
# Test updating application notes
def test_notes(test_app):
    with test_app.app_context():
        user = UserFactory()
        application = ApplicationFactory(user=user)
        updated = ApplicationService.update_application(
            application.id,
            {"notes": "Interview scheduled"}
        )
        assert updated.notes == "Interview scheduled"
# Test deleting application without resume
def test_no_resume(test_app):
    with test_app.app_context():
        user = UserFactory()
        application = ApplicationFactory(
            user=user,
            resume_path=None
        )
        assert ApplicationService.delete_application(application.id)
# Test default application status
def test_default(test_app):
    with test_app.app_context():
        user = UserFactory()
        application = ApplicationService.create_application({
            "company": "Infosys",
            "role": "Python Developer",
            "user_id": user.id
        })
        assert application.status == ApplicationStatus.APPLIED
# Test company remains unchanged during role update
def test_keep_company(test_app):
    with test_app.app_context():
        user = UserFactory()
        application = ApplicationFactory(user=user, company="TCS")
        updated = ApplicationService.update_application(
            application.id,
            {"role": "Software Engineer"}
        )
        assert updated.company == "TCS"
# Test creating application with phone screen status
def test_phone_status(test_app):
    with test_app.app_context():
        user = UserFactory()
        application = ApplicationService.create_application({
            "company": "Wipro",
            "role": "Developer",
            "status": "PHONE_SCREEN",
            "user_id": user.id
        })
        assert application.status == ApplicationStatus.PHONE_SCREEN
# Test role remains unchanged during company update
def test_keep_role(test_app):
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

