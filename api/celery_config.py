from celery import Celery
celery = Celery(
    "job_tracker",
    broker="redis://localhost:6379/0",
    backend="redis://localhost:6379/0",
    include=["tasks"]
)
celery.conf.update(
    task_track_started=True,
    timezone="Asia/Kolkata",
    enable_utc=True
)
from celery.schedules import crontab
celery.conf.beat_schedule = {
    "check-stale-applications-daily": {
        "task": "tasks.check_stale_applications",
        "schedule": crontab(hour=9, minute=0),
    },
}