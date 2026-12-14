
from src.nodes.broaden import broaden_node
from src.schemas import HiringRequest, SearchPlan, SearchQuery
from src.state import create_initial_state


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
    rationale="Initial search",
)

# Test both permitted expansion rounds.
for expected_retry in (1, 2):

    result = broaden_node(state)

    state.update(result)

    plan = state["search_plan"]

    assert state["search_retry_count"] == expected_retry

    assert all(
        query.location == "Bangalore"
        for query in plan.queries
    )

    assert all(
        query.country_code == "in"
        for query in plan.queries
    )

    assert all(
        query.days == 30 * (expected_retry + 1)
        for query in plan.queries
    )

    print(f"\nExpansion {expected_retry}")
    print(plan.model_dump_json(indent=2))
    print("PASSED")


# A third expansion must not execute.
result = broaden_node(state)

assert result == {}

print("\nThird expansion blocked.")
print("All search broadening tests passed.")
