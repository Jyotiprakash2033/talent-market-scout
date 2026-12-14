
from langchain_core.tools import tool

from src.tools.jsearch import JSearchClient


@tool
def search_jobs(
    title: str,
    location: str,
    country_code: str,
    cursor: str | None = None,
) -> dict:
    """
    Search real job postings for a specified role and location.

    Args:
        title: Job title to search for.
        location: Geographical location of the jobs.
        country_code: Two-letter lowercase country code.
        cursor: Pagination cursor from a previous search.
    """

    title = title.strip()
    location = location.strip()
    country_code = country_code.strip().lower()

    if not title or not location:
        raise ValueError("Title and location are required")

    if (
        len(country_code) != 2
        or not country_code.isascii()
        or not country_code.isalpha()
    ):
        raise ValueError("Invalid country code")

    query = f"{title} jobs in {location}"

    client = JSearchClient()

    result = client.search(
        query=query,
        country=country_code,
        cursor=cursor,
    )

    return {
        "query": query,
        "country_code": country_code,
        "postings": [
            posting.model_dump(mode="json")
            for posting in result["postings"]
        ],
        "cursor": result["cursor"],
        "warnings": result["warnings"],
        "request_count": result["request_count"],
    }
