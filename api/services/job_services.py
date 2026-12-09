
from models.job import JobApplication, ApplicationStatus
from extensions import db


# Add a new job application
def add_job(company, role, status, user_id, applied_date=None, notes=None):
    new_job = JobApplication(
        company=company,
        role=role,
        status=ApplicationStatus(status),
        user_id=user_id,
        applied_date=applied_date,
        notes=notes
    )
    db.session.add(new_job)
    db.session.commit()
    return new_job


# Get all job applications
def get_all_jobs():
    return JobApplication.query.all()


# Get jobs by status
def get_jobs_by_status(status):
    return JobApplication.query.filter_by(
        status=ApplicationStatus(status)
    ).all()


# Get job by ID
def get_job_by_id(job_id):
    return db.session.get(JobApplication, job_id)


# Update a job application
def update_job(job_id, company=None, role=None, status=None, notes=None):
    job = db.session.get(JobApplication, job_id)

    if job:
        if company is not None:
            job.company = company
        if role is not None:
            job.role = role
        if status is not None:
            job.status = ApplicationStatus(status)
        if notes is not None:
            job.notes = notes

        db.session.commit()
        return job

    return None


# Delete a job application
def delete_job(job_id):
    job = db.session.get(JobApplication, job_id)

    if job:
        db.session.delete(job)
        db.session.commit()
        return True

    return False
