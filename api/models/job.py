from datetime import date
from enum import Enum
from extensions import db
class ApplicationStatus(Enum):
    APPLIED = "APPLIED"
    PHONE_SCREEN = "PHONE_SCREEN"
    INTERVIEW = "INTERVIEW"12
    OFFER = "OFFER"
    REJECTED = "REJECTED"
class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    applications = db.relationship(
        "JobApplication",
        backref="user",
        lazy=True
    )


# Job Application table
class JobApplication(db.Model):
    __tablename__ = "job_applications"

    id = db.Column(db.Integer, primary_key=True)
    company = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(100), nullable=False)

    status = db.Column(
        db.Enum(ApplicationStatus, name="application_status"),
        nullable=False,
        default=ApplicationStatus.APPLIED
    )
    applied_date = db.Column(db.Date, default=date.today)
    notes = db.Column(db.Text)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )
    def __repr__(self):
        return f"<JobApplication {self.company}>"
