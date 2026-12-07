
from models.job import Job
from api.app import db


def add_job(company_name, job_role, status, applied_date):

    new_job = Job(
        company_name=company_name,
        job_role=job_role,
        status=status,
        applied_date=applied_date
    )

    db.session.add(new_job)
    db.session.commit()

    return new_job


def get_all_jobs():
    return Job.query.all()


def get_job_by_id(job_id):
    return Job.query.get(job_id)


def delete_job(job_id):

    job = Job.query.get(job_id)

    if job:
        db.session.delete(job)
        db.session.commit()
        return True

    return False
