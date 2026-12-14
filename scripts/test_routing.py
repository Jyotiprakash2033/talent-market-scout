
from src.config import get_settings
from src.graph import route_after_filter
from src.schemas import JobPosting
from src.state import create_initial_state


settings = get_settings()


def make_state(
    relevant_count,
    retries,
    calls,
    http_status=None,
):

    state = create_initial_state(
        "Data Analyst, Bangalore"
    )

    state["relevant_postings"] = [
        JobPosting(
            id=f"test-{i}",
            title="Data Analyst",
            source="test",
        )
        for i in range(relevant_count)
    ]

    state["search_retry_count"] = retries
    state["jobs_api_calls"] = calls

    if http_status is not None:
        state["search_history"] = [
            {"http_status": http_status}
        ]

    return state


tests = [
    (
        "Sufficient postings",
        make_state(settings.min_postings, 0, 4),
        "extract",
    ),
    (
        "Insufficient postings",
        make_state(10, 0, 4),
        "broaden",
    ),
    (
        "First expansion completed",
        make_state(20, 1, 7),
        "broaden",
    ),
    (
        "Retry limit reached",
        make_state(
            20,
            settings.max_search_retries,
            7,
        ),
        "extract",
    ),
    (
        "API budget exhausted",
        make_state(
            20,
            0,
            settings.max_jobs_api_calls_per_run,
        ),
        "extract",
    ),
    (
        "Empty results after maximum retries",
        make_state(
            0,
            settings.max_search_retries,
            8,
        ),
        "extract",
    ),
    (
        "API rate limit",
        make_state(10, 0, 2, 429),
        "extract",
    ),
]


for name, state, expected in tests:

    result = route_after_filter(state)

    assert result == expected, (
        f"{name}: expected {expected}, got {result}"
    )

    print(f"PASSED: {name} -> {result}")


print("\nAll conditional routing tests passed.")
