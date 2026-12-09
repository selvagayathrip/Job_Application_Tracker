
from api.app import app
from extensions import db
from models.job import User, JobApplication
from services.job_services import (
    add_job,
    get_job_by_id,
    update_job,
    delete_job
)
def test_job_crud():
    with app.app_context():

        old_user = User.query.filter_by(
            email="pytest_user@example.com"
        ).first()

        if old_user:
            JobApplication.query.filter_by(
                user_id=old_user.id
            ).delete(synchronize_session=False)

            db.session.delete(old_user)
            db.session.commit()

        user = User(
            username="pytest_user",
            email="pytest_user@example.com",
            password_hash="test_hash"
        )

        db.session.add(user)
        db.session.commit()

        try:
            job = add_job("TCS", "Python Developer", "APPLIED", user.id)

            assert job.id is not None
            assert job.company == "TCS"

            found_job = get_job_by_id(job.id)
            assert found_job.role == "Python Developer"

            updated_job = update_job(
                job.id,
                company="Infosys",
                status="INTERVIEW"
            )

            assert updated_job.company == "Infosys"
            assert updated_job.status.value == "INTERVIEW"

            assert delete_job(job.id) is True
            assert get_job_by_id(job.id) is None

        finally:
            db.session.rollback()

            JobApplication.query.filter_by(
                user_id=user.id
            ).delete(synchronize_session=False)

            db.session.delete(user)
            db.session.commit()
