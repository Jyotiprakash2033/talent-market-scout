
from contextlib import ExitStack
from unittest.mock import Mock, patch

import httpx

from src.config import get_settings
from src.nodes.fetch import fetch_node
from src.state import create_initial_state

from src.schemas import (
    HiringRequest,
    JobPosting,
    SearchPlan,
    SearchQuery,
)


def posting(posting_id):

    return JobPosting(
        id=posting_id,
        title="Data Analyst",
        company="Test Employer",
        location="Bangalore",
        description=f"Python and SQL role {posting_id}",
    )


def make_state():

    state = create_initial_state(
        "Data Analyst, Bangalore"
    )

    state["request"] = HiringRequest(
        role="Data Analyst",
        location="Bangalore",
        country_code="in",
    )

    state["search_plan"] = SearchPlan(
        queries=[
            SearchQuery(
                title="Data Analyst",
                location="Bangalore",
                country_code="in",
                days=30,
            )
        ],
        target_postings=100,
        rationale="Controlled acquisition test.",
    )

    return state


def http_error(status):

    request = httpx.Request(
        "GET",
        "https://example.com/search",
    )

    response = httpx.Response(
        status,
        request=request,
    )

    return httpx.HTTPStatusError(
        "Controlled API failure",
        request=request,
        response=response,
    )


def success(postings):

    return {
        "postings": [
            item.model_dump(mode="json")
            for item in postings
        ],
        "cursor": None,
        "warnings": [],
        "request_count": 1,
    }


def execute(state, responses, budget=10):

    settings = get_settings()

    model = Mock()

    model.invoke.return_value = Mock(
        tool_calls=[
            {
                "name": "search_jobs",
                "args": {
                    "title": "Data Analyst",
                    "location": "Bangalore",
                    "country_code": "in",
                    "cursor": None,
                },
            }
        ]
    )

    llm = Mock()

    llm.bind_tools.return_value = model

    with ExitStack() as stack:

        for name, value in {
            "max_jobs_api_calls_per_run": budget,
            "max_search_retries": 2,
            "api_max_retries": 2,
        }.items():

            stack.enter_context(
                patch.object(
                    settings,
                    name,
                    value,
                )
            )

        stack.enter_context(
            patch(
                "src.nodes.fetch.get_llm",
                return_value=llm,
            )
        )

        tool = stack.enter_context(
            patch("src.nodes.fetch.search_jobs")
        )

        tool.invoke.side_effect = responses

        stack.enter_context(
            patch("src.utils.api_retry.time.sleep")
        )

        output = fetch_node(state)

        return output, tool.invoke.call_count


def main():

    state = make_state()

    output, count = execute(
        state,
        [
            http_error(503),
            success([posting("new")]),
        ],
    )

    assert output["jobs_api_calls"] == 2
    assert count == 2
    assert len(output["postings"]) == 1

    print("PASSED: Fetch recovers from transient failure")

    assert [
        entry["status"]
        for entry in output["search_history"]
    ] == ["failed", "success"]

    print("PASSED: Failed and recovered attempts recorded")

    state = make_state()

    state["postings"] = [
        posting("existing")
    ]

    output, count = execute(
        state,
        [http_error(429)],
    )

    assert count == 1
    assert output["jobs_api_calls"] == 1

    assert [
        item.id
        for item in output["postings"]
    ] == ["existing"]

    print("PASSED: Rate limit preserves collected postings")

    assert any(
        entry.get("http_status") == 429
        for entry in output["search_history"]
    )

    print("PASSED: Rate limit exposed to graph routing")

    state = make_state()

    # With a total budget of 3 and three search rounds,
    # the initial round permits only one request.
    output, count = execute(
        state,
        [http_error(503)],
        budget=3,
    )

    assert count == 1
    assert output["jobs_api_calls"] == 1

    print("PASSED: Search-round budget respected")

    assert output["search_cursors"] == {}

    print("PASSED: Budget-limited transient failure preserves query")

    state = make_state()

    state["jobs_api_calls"] = 3

    output, count = execute(
        state,
        [],
        budget=3,
    )

    assert count == 0
    assert output["jobs_api_calls"] == 3

    print("PASSED: Exhausted total budget prevents acquisition")

    state = make_state()

    state["postings"] = [
        posting("existing")
    ]

    output, count = execute(
        state,
        [
            http_error(500),
            http_error(500),
            http_error(500),
        ],
    )

    assert count == 3
    assert output["jobs_api_calls"] == 3

    assert [
        item.id
        for item in output["postings"]
    ] == ["existing"]

    assert len(output["errors"]) > 0

    print("PASSED: Retry exhaustion preserves partial evidence")

    print("\nAll 8 fetch recovery checks passed.")


if __name__ == "__main__":

    main()
