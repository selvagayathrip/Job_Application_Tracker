
from datetime import date, timedelta

from api.app import app
from extensions import db
from models.job import JobApplication, ApplicationStatus


with app.app_context():

    user_id = 8

    existing_count = JobApplication.query.filter_by(
        user_id=user_id
    ).count()

    remaining = max(0, 50 - existing_count)

    if remaining == 0:
        print("Already 50 applications irukku!")
    else:
        statuses = [
            ApplicationStatus.APPLIED,
            ApplicationStatus.PHONE_SCREEN,
            ApplicationStatus.INTERVIEW,
            ApplicationStatus.OFFER,
            ApplicationStatus.REJECTED
        ]

        today = date.today()
        new_applications = []

        for i in range(remaining):
            application = JobApplication(
                company=f"Analytics Test Company {i + 1}",
                role=f"Python Developer {i + 1}",
                status=statuses[i % len(statuses)],
                applied_date=today - timedelta(days=(i * 3) % 90),
                notes="Created for analytics testing",
                user_id=user_id
            )

            new_applications.append(application)

        db.session.add_all(new_applications)
        db.session.commit()

        print(f"{remaining} applications added successfully!")
        print(f"Total applications: {existing_count + remaining}")
