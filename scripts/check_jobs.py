
import httpx

from src.config import get_settings


def main():
    settings = get_settings()

    if (
        not settings.jsearch_api_key
        or not settings.jsearch_api_key.get_secret_value().strip()
    ):
        raise ValueError("JSEARCH_API_KEY is missing")

    url = (
        settings.jsearch_base_url.rstrip("/")
        + "/search-v2"
    )

    headers = {
        "x-api-key": (
            settings.jsearch_api_key.get_secret_value()
        ),
        "Accept": "application/json",
    }

    searches = [
        ("Data Analyst jobs in Bangalore", "in"),
        ("Software Engineer jobs in Austin, Texas", "us"),
    ]

    with httpx.Client(
        timeout=settings.request_timeout
    ) as client:

        for query, country in searches:
            print("\n" + "=" * 50)
            print("Query:", query)

            params = {
                "query": query,
                "country": country,
                "language": "en",
                "num_pages": 1,
            }

            try:
                response = client.get(
                    url,
                    headers=headers,
                    params=params,
                )

                print("HTTP status:", response.status_code)

                response.raise_for_status()

                payload = response.json()

                if payload.get("status") != "OK":
                    print("Unexpected API response status")
                    continue

                data = payload.get("data", {})
                jobs = data.get("jobs", [])

                print("Postings retrieved:", len(jobs))
                print("Data fields:", list(data.keys()))

                salary_count = sum(
                    any(
                        job.get(field) is not None
                        for field in (
                            "job_min_salary",
                            "job_max_salary",
                            "job_salary",
                            "job_salary_string",
                        )
                    )
                    for job in jobs
                )

                print(
                    "Postings with salary fields:",
                    salary_count,
                )

                for job in jobs[:3]:
                    print("\nTitle:", job.get("job_title"))
                    print("Employer:", job.get("employer_name"))
                    print("Location:", job.get("job_location"))
                    print("Salary:", job.get("job_salary"))
                    print("Minimum:", job.get("job_min_salary"))
                    print("Maximum:", job.get("job_max_salary"))
                    print("Period:", job.get("job_salary_period"))
                    print("Posted:", job.get("job_posted_at"))

            except httpx.HTTPStatusError as error:
                print(
                    "API error:",
                    error.response.status_code,
                )

            except httpx.RequestError as error:
                print("Connection error:", type(error).__name__)

            except ValueError:
                print("Invalid JSON response")


if __name__ == "__main__":
    main()
