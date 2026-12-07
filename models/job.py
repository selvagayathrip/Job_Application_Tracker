
from extensions import db

class Job(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    company_name = db.Column(db.String(100), nullable=False)
    job_role = db.Column(db.String(100), nullable=False)
    status = db.Column(db.String(50), default="Applied")
    applied_date = db.Column(db.String(20))

    def __repr__(self):
        return f"<Job {self.company_name}>"
