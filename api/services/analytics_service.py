from models.job import JobApplication, ApplicationStatus
from extensions import db
class AnalyticsService:
    @staticmethod
    def get_total_applications(user_id):
        return JobApplication.query.filter_by(
            user_id=user_id
        ).count()

    @staticmethod
    def get_response_rate(user_id):
        total = JobApplication.query.filter_by(
            user_id=user_id
        ).count()

        interviews = JobApplication.query.filter_by(
            user_id=user_id,
            status=ApplicationStatus.INTERVIEW
        ).count()

        if total == 0:
            return 0

        return round((interviews / total) * 100, 2)

    @staticmethod
    def get_best_day_to_apply(user_id):
        applications = JobApplication.query.filter_by(
            user_id=user_id
        ).all()

        if not applications:
            return None

        day_counts = {}

        for application in applications:
            day = application.applied_date.strftime("%A")

            day_counts[day] = day_counts.get(day, 0) + 1

        best_day = max(day_counts, key=day_counts.get)

        return {
            "day": best_day,
            "applications": day_counts[best_day]
        }

    @staticmethod
    def get_time_in_stage(user_id):
        applications = JobApplication.query.filter_by(
            user_id=user_id
        ).all()

        stage_days = {}

        for application in applications:
            stage = application.status.value

            updated_date = application.updated_at.date()
            applied_date = application.applied_date

            days = (updated_date - applied_date).days

            stage_days.setdefault(stage, []).append(days)

        result = {}

        for stage, days_list in stage_days.items():
            result[stage] = round(
                sum(days_list) / len(days_list), 2
            )

        return result
    @staticmethod
    def get_status_counts(user_id):
        result = {}

        for status in ApplicationStatus:
            count = JobApplication.query.filter_by(
                user_id=user_id,
                status=status
            ).count()

            result[status.value] = count

        return result
    @staticmethod
    def get_all_analytics(user_id):
        return {
            "total_applications": AnalyticsService.get_total_applications(user_id),
            "response_rate": AnalyticsService.get_response_rate(user_id),
            "best_day_to_apply": AnalyticsService.get_best_day_to_apply(user_id),
            "time_in_stage": AnalyticsService.get_time_in_stage(user_id),
            "applications_by_status": AnalyticsService.get_status_counts(user_id)
        }