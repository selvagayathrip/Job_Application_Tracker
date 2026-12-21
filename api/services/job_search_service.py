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

        for item in data.get("jobs", []):
            job = JobSuggestion(
                title=item.get("jobTitle"),
                company=item.get("companyName"),
                location=item.get("jobGeo"),
                salary_min=item.get("annualSalaryMin"),
                salary_max=item.get("annualSalaryMax"),
                job_url=item.get("url")
            )

            jobs.append(job.to_dict())

        return jobs