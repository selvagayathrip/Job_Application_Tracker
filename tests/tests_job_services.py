from datetime import date

from tests.factories import UserFactory
from models.job import JobApplication, ApplicationStatus
from api.services.job_services import (
    add_job,
    get_all_jobs,
    get_jobs_by_status,
    get_job_by_id,
    update_job,
    delete_job
)


def create_user():
    return UserFactory()


# 1. Add job successfully
def test_add_job(test_app):
    user = create_user()

    job = add_job(
        "Google", "Python Developer", "APPLIED", user.id
    )

    assert job.id is not None
    assert job.company == "Google"


# 2. Get all jobs
def test_get_all_jobs(test_app):
    user = create_user()

    add_job("Google", "Developer", "APPLIED", user.id)
    add_job("Amazon", "Tester", "INTERVIEW", user.id)

    jobs = get_all_jobs()

    assert len(jobs) == 2


# 3. Get jobs by status
def test_get_jobs_by_status(test_app):
    user = create_user()

    add_job("Google", "Developer", "APPLIED", user.id)
    add_job("Amazon", "Tester", "INTERVIEW", user.id)

    jobs = get_jobs_by_status("APPLIED")

    assert len(jobs) == 1
    assert jobs[0].company == "Google"


# 4. Get job by ID
def test_get_job_by_id(test_app):
    user = create_user()

    job = add_job("Google", "Developer", "APPLIED", user.id)

    result = get_job_by_id(job.id)

    assert result is not None
    assert result.company == "Google"


# 5. Get invalid job ID
def test_get_job_by_id_not_found(test_app):
    result = get_job_by_id(999)

    assert result is None


# 6. Update company
def test_update_job_company(test_app):
    user = create_user()

    job = add_job("Google", "Developer", "APPLIED", user.id)

    updated = update_job(job.id, company="Microsoft")

    assert updated.company == "Microsoft"


# 7. Update role
def test_update_job_role(test_app):
    user = create_user()

    job = add_job("Google", "Developer", "APPLIED", user.id)

    updated = update_job(job.id, role="Python Engineer")

    assert updated.role == "Python Engineer"


# 8. Update status
def test_update_job_status(test_app):
    user = create_user()

    job = add_job("Google", "Developer", "APPLIED", user.id)

    updated = update_job(job.id, status="INTERVIEW")

    assert updated.status == ApplicationStatus.INTERVIEW


# 9. Update notes
def test_update_job_notes(test_app):
    user = create_user()

    job = add_job("Google", "Developer", "APPLIED", user.id)

    updated = update_job(job.id, notes="Technical interview")

    assert updated.notes == "Technical interview"


# 10. Update non-existing job
def test_update_job_not_found(test_app):
    result = update_job(999, company="Google")

    assert result is None


# 11. Delete job successfully
def test_delete_job(test_app):
    user = create_user()

    job = add_job("Google", "Developer", "APPLIED", user.id)

    result = delete_job(job.id)

    assert result is True
    assert get_job_by_id(job.id) is None


# 12. Delete non-existing job
def test_delete_job_not_found(test_app):
    result = delete_job(999)

    assert result is False