
from src.nodes.plan import plan_node
from src.schemas import HiringRequest
from src.state import create_initial_state


requests = [
    HiringRequest(
        role="Data Analyst",
        location="Bangalore",
        country_code="in",
    ),
    HiringRequest(
        role="Software Engineer",
        seniority="Senior",
        location="Austin, Texas",
        country_code="us",
    ),
]

for request in requests:
    print("\n" + "=" * 50)

    state = create_initial_state(request.role)
    state["request"] = request

    result = plan_node(state)
    plan = result["search_plan"]

    assert 1 <= len(plan.queries) <= 3

    for query in plan.queries:
        assert query.location == request.location
        assert query.country_code == request.country_code

    print(plan.model_dump_json(indent=2))

    print("\nPASSED")

print("\nAll search planning tests passed.")
