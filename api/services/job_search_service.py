import requests

from api.dto.job_suggestion import JobSuggestion


class JobSearchService:

    API_URL = "https://jobicy.com/api/jobs"

    @staticmethod
    def search_jobs(keyword="python", location="india"):

        params = {
            "tag": keyword,
            "geo": location,
            "count": 5
        }

        response = requests.get(
            JobSearchService.API_URL,
            params=params,
            timeout=15
        )

        response.raise_for_status()

        data = response.json()

        jobs = []

        for job in data.get("jobs", []):

            suggestion = JobSuggestion(
                title=job.get("jobTitle"),
                company=job.get("companyName"),
                location=job.get("jobGeo"),
                salary_min=job.get("annualSalaryMin"),
                salary_max=job.get("annualSalaryMax"),
                job_url=job.get("url")
            )

            jobs.append(suggestion.to_dict())

        return jobs