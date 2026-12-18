
class JobSuggestion:

    def __init__(
        self,
        title,
        company,
        location,
        salary_min=None,
        salary_max=None,
        job_url=None
    ):
        self.title = title
        self.company = company
        self.location = location
        self.salary_min = salary_min
        self.salary_max = salary_max
        self.job_url = job_url

    def to_dict(self):
        return {
            "title": self.title,
            "company": self.company,
            "location": self.location,
            "salary_min": self.salary_min if self.salary_min is not None else "Not disclosed",
            "salary_max": self.salary_max if self.salary_max is not None else "Not disclosed",
            "job_url": self.job_url
        }
