
from types import SimpleNamespace
from unittest.mock import Mock, patch

from src.config import get_settings
from src.state import create_initial_state

from src.nodes.intake import validate_requirements
from src.nodes.fetch import fetch_node

from src.schemas import (
    HiringRequest,
    SearchPlan,
    SearchQuery,
    JobPosting,
)


def make_request():

    return HiringRequest(
        role="Software Engineer",
        seniority="Senior",
        location="Austin, Texas, United States",
        country_code="us",
        currency="USD",
    )


def make_state():

    state = create_initial_state(
        "Engineer, Texas"
    )

    state["request"] = make_request()

    state["search_plan"] = SearchPlan(
        queries=[
            SearchQuery(
                title="Senior Software Engineer",
                location="Austin, Texas, United States",
                country_code="us",
                days=30,
            )
        ],
        target_postings=1,
        rationale="Controlled test search.",
    )

    return state


VALID_ARGS = {
    "title": "Senior Software Engineer",
    "location": "Austin, Texas, United States",
    "country_code": "us",
    "cursor": None,
}


def tool_response(args):

    return SimpleNamespace(
        tool_calls=[
            {
                "name": "search_jobs",
                "args": args,
            }
        ]
    )


def run_fetch(responses):

    settings = get_settings()

    model = Mock()

    bound_model = model.bind_tools.return_value

    bound_model.invoke.side_effect = responses

    provider_response = {
        "postings": [
            JobPosting(
                id="test-job-1",
                title="Senior Software Engineer",
                company="Test Employer",
                location="Austin, Texas",
                source="test",
            ).model_dump(mode="json")
        ],
        "cursor": None,
        "request_count": 1,
        "warnings": [],
    }

    with (
        patch.object(
            settings,
            "max_jobs_api_calls_per_run",
            1,
        ),
        patch.object(
            settings,
            "llm_max_retries",
            2,
        ),
        patch(
            "src.nodes.fetch.get_llm",
            return_value=model,
        ),
        patch(
            "src.nodes.fetch.search_jobs",
        ) as search_mock,
    ):

        search_mock.invoke.return_value = (
            provider_response
        )

        result = fetch_node(
            make_state()
        )

        assert search_mock.invoke.call_count == 1

        assert (
            search_mock.invoke.call_args.args[0]
            == VALID_ARGS
        )

    assert result["jobs_api_calls"] == 1

    assert len(result["postings"]) == 1

    assert not result.get("errors", []), (
        result.get("errors", [])
    )

    return (
        result,
        bound_model.invoke.call_count,
    )


def main():

    # 1. Duplicate seniority normalization.

    request = make_request()

    request.role = "Senior Software Engineer"

    normalized, questions = validate_requirements(
        request
    )

    assert normalized.role == "Software Engineer"

    assert normalized.seniority == "Senior"

    assert not questions

    print("PASSED: Duplicate seniority removed")

    # 2. Repeated seniority prefixes.

    request.role = "Senior Senior Software Engineer"

    normalized, _ = validate_requirements(
        request
    )

    assert normalized.role == "Software Engineer"

    print("PASSED: Repeated seniority normalized")

    # 3. Distinct role names preserved.

    request.role = "Software Engineer"

    normalized, _ = validate_requirements(
        request
    )

    assert normalized.role == "Software Engineer"

    print("PASSED: Valid role preserved")

    # 4. Normal model-driven selection.

    result, calls = run_fetch([
        tool_response(VALID_ARGS)
    ])

    assert calls == 1

    assert not any(
        "selection fallback" in warning
        for warning in result["warnings"]
    )

    print("PASSED: Valid model-driven search")

    # 5. Invalid location recovered through retry.

    invalid_args = {
        **VALID_ARGS,
        "location": "Austin, TX",
    }

    result, calls = run_fetch([
        tool_response(invalid_args),
        tool_response(VALID_ARGS),
    ])

    assert calls == 2

    assert any(
        "outside the search plan" in warning
        for warning in result["warnings"]
    )

    print("PASSED: Invalid selection recovered")

    # 6. All model selections are outside the plan.

    result, calls = run_fetch([
        tool_response(invalid_args),
        tool_response(invalid_args),
        tool_response(invalid_args),
    ])

    assert calls == 3

    assert any(
        "selection fallback" in warning
        for warning in result["warnings"]
    )

    print("PASSED: Approved query fallback")

    # 7. Model returns no tool calls.

    result, calls = run_fetch([
        SimpleNamespace(tool_calls=[]),
        SimpleNamespace(tool_calls=[]),
        SimpleNamespace(tool_calls=[]),
    ])

    assert calls == 3

    assert any(
        "selection fallback" in warning
        for warning in result["warnings"]
    )

    print("PASSED: Missing tool calls recovered")

    # 8. Model service failures.

    result, calls = run_fetch([
        RuntimeError("Controlled model failure"),
        RuntimeError("Controlled model failure"),
        RuntimeError("Controlled model failure"),
    ])

    assert calls == 3

    assert any(
        "selection fallback" in warning
        for warning in result["warnings"]
    )

    print("PASSED: Model failure recovery")

    print("PASSED: Unapproved arguments never executed")

    print("PASSED: Jobs API budget preserved")

    print("\nAll 10 search selection checks passed.")


if __name__ == "__main__":

    main()
