
from unittest.mock import patch

import httpx

from src.tools.jsearch import JSearchClient
from src.utils.api_retry import ProviderResponseError


def make_client():

    # Construct a controlled client without requiring
    # real API credentials.
    client = JSearchClient.__new__(JSearchClient)

    client.url = "https://example.com/search-v2"
    client.headers = {"Accept": "application/json"}
    client.timeout = 30

    return client


def search(payload):

    response = httpx.Response(
        200,
        json=payload,
        request=httpx.Request(
            "GET",
            "https://example.com/search-v2",
        ),
    )

    with patch("src.tools.jsearch.httpx.Client") as mocked:

        mocked.return_value.__enter__.return_value.get.return_value = (
            response
        )

        return make_client().search(
            query="Data Analyst jobs in Bangalore",
            country="in",
        )


def expect_invalid(payload):

    try:
        search(payload)

    except ProviderResponseError:
        return

    raise AssertionError(
        "Malformed provider response accepted."
    )


def main():

    valid_job = {
        "job_id": "test-job-001",
        "job_title": "Data Analyst",
        "employer_name": "Test Employer",
        "job_location": "Bangalore",
        "job_description": "Python and SQL required.",
        "job_min_salary": 500000,
        "job_max_salary": 700000,
        "job_salary_currency": "INR",
        "job_salary_period": "YEAR",
        "job_apply_link": "https://example.com/job",
    }

    result = search({
        "status": "OK",
        "data": {
            "jobs": [valid_job],
            "cursor": "next-page",
        },
    })

    assert len(result["postings"]) == 1
    assert result["postings"][0].id == "test-job-001"
    assert result["postings"][0].salary_period == "annual"
    assert result["cursor"] == "next-page"

    print("PASSED: Valid provider response parsed")

    result = search({
        "status": "OK",
        "data": {
            "jobs": [],
            "cursor": None,
        },
    })

    assert result["postings"] == []
    assert result["request_count"] == 1

    print("PASSED: Valid empty response accepted")

    expect_invalid({
        "status": "OK",
        "data": {},
    })

    print("PASSED: Missing jobs field rejected")

    expect_invalid({
        "status": "OK",
        "data": {"jobs": None},
    })

    print("PASSED: Null jobs field rejected")

    expect_invalid({
        "status": "OK",
        "data": {"jobs": "invalid"},
    })

    print("PASSED: Invalid jobs collection rejected")

    expect_invalid({
        "status": "ERROR",
        "data": {"jobs": []},
    })

    print("PASSED: Unsuccessful provider status rejected")

    expect_invalid({
        "status": "OK",
        "data": [],
    })

    print("PASSED: Invalid response data rejected")

    expect_invalid([])

    print("PASSED: Invalid top-level response rejected")

    result = search({
        "status": "OK",
        "data": {
            "jobs": [
                valid_job,
                {"job_title": ""},
                "invalid posting",
            ],
        },
    })

    assert len(result["postings"]) == 1
    assert len(result["warnings"]) == 2

    print("PASSED: Malformed postings skipped individually")

    result = search({
        "status": "OK",
        "data": {
            "jobs": [valid_job],
            "cursor": {"invalid": True},
        },
    })

    assert result["cursor"] is None
    assert result["warnings"]

    print("PASSED: Invalid pagination cursor handled")

    result = search({
        "status": "OK",
        "data": {
            "jobs": [],
            "cursor": "   ",
        },
    })

    assert result["cursor"] is None

    print("PASSED: Blank pagination cursor normalized")

    response = httpx.Response(
        200,
        content=b"not valid JSON",
        request=httpx.Request(
            "GET",
            "https://example.com/search-v2",
        ),
    )

    with patch("src.tools.jsearch.httpx.Client") as mocked:

        mocked.return_value.__enter__.return_value.get.return_value = (
            response
        )

        try:

            make_client().search(
                query="Data Analyst",
                country="in",
            )

        except ProviderResponseError:
            pass

        else:
            raise AssertionError(
                "Invalid JSON accepted."
            )

    print("PASSED: Invalid JSON rejected")

    print("\nAll 12 JSearch response checks passed.")


if __name__ == "__main__":
    main()
