
import httpx
from pydantic import ValidationError

from src.config import get_settings
from src.schemas import JobPosting
from src.utils.api_retry import ProviderResponseError

def normalize_period(value: str | None) -> str:
    """Convert provider salary periods into internal values."""

    periods = {
        "HOUR": "hourly",
        "HOURLY": "hourly",
        "DAY": "daily",
        "DAILY": "daily",
        "WEEK": "weekly",
        "WEEKLY": "weekly",
        "MONTH": "monthly",
        "MONTHLY": "monthly",
        "YEAR": "annual",
        "YEARLY": "annual",
        "ANNUAL": "annual",
    }

    return periods.get(
        str(value or "").upper().strip(),
        "unknown",
    )


def normalize_job(job: dict) -> JobPosting:
    """Convert a JSearch result into our internal schema."""

    return JobPosting(
        id=job.get("job_uid") or job.get("job_id") or "",
        title=job.get("job_title") or "",
        company=job.get("employer_name"),
        location=job.get("job_location"),
        description=job.get("job_description") or "",
        salary_min=job.get("job_min_salary"),
        salary_max=job.get("job_max_salary"),
        currency=job.get("job_salary_currency"),
        salary_period=normalize_period(
            job.get("job_salary_period")
        ),
        salary_is_predicted=None,
        created_at=job.get(
            "job_posted_at_datetime_utc"
        ),
        source_url=job.get("job_apply_link"),
        source="jsearch",
        employment_type=job.get("job_employment_type"),
    )


class JSearchClient:
    """HTTP client for the JSearch jobs API."""

    def __init__(self):
        settings = get_settings()

        if (
            not settings.jsearch_api_key
            or not settings.jsearch_api_key
            .get_secret_value().strip()
        ):
            raise ValueError("JSEARCH_API_KEY is missing")

        self.url = (
            settings.jsearch_base_url.rstrip("/")
            + "/search-v2"
        )

        self.headers = {
            "x-api-key": (
                settings.jsearch_api_key.get_secret_value()
            ),
            "Accept": "application/json",
        }

        self.timeout = settings.request_timeout


    def search(
        self,
        query: str,
        country: str,
        cursor: str | None = None,
    ) -> dict:
        """Retrieve one page of real job postings."""

        params = {
            "query": query,
            "country": country.lower(),
            "language": "en",
            "num_pages": 1,
        }

        if cursor:
            params["cursor"] = cursor

        with httpx.Client(timeout=self.timeout) as client:

            response = client.get(
                self.url,
                headers=self.headers,
                params=params,
            )

            response.raise_for_status()

            try:

                payload = response.json()

            except ValueError:

                raise ProviderResponseError(
                    "Provider returned invalid JSON."
                ) from None

        if not isinstance(payload, dict):

            raise ProviderResponseError(
                "Invalid provider response structure."
            )

        if payload.get("status") != "OK":

            raise ProviderResponseError(
                "Unexpected JSearch API status."
            )

        data = payload.get("data")

        if not isinstance(data, dict):

            raise ProviderResponseError(
                "Invalid JSearch response data."
            )

        jobs = data.get("jobs")

        if not isinstance(jobs, list):

            raise ProviderResponseError(
                "Invalid jobs response."
            )

        postings = []
        warnings = []

        for job in jobs:

            if not isinstance(job, dict):

                warnings.append(
                    "Invalid posting skipped."
                )

                continue

            try:

                postings.append(
                    normalize_job(job)
                )

            except (
                ValidationError,
                TypeError,
                ValueError,
            ):

                warnings.append(
                    "A malformed posting was skipped."
                )

        next_cursor = data.get("cursor")

        if next_cursor is not None:

            if not isinstance(next_cursor, str):

                warnings.append(
                    "Invalid pagination cursor ignored."
                )

                next_cursor = None

            else:

                next_cursor = (
                    next_cursor.strip() or None
                )

        return {
            "postings": postings,
            "cursor": next_cursor,
            "warnings": warnings,
            "request_count": 1,
        }
