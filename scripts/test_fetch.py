
from src.config import get_settings
from src.nodes.fetch import fetch_node
from src.schemas import HiringRequest, SearchPlan, SearchQuery
from src.state import create_initial_state


settings = get_settings()

# Temporary test configuration.
settings.max_jobs_api_calls_per_run = 3

state = create_initial_state("Data Analyst, Bangalore")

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
    target_postings=20,
    rationale="Test live data acquisition.",
)

result = fetch_node(state)

postings = result["postings"]

print("\nUnique postings:", len(postings))
print("API calls:", result["jobs_api_calls"])
print("Search history:", result["search_history"])
print("Warnings:", result["warnings"])
print("Errors:", result["errors"])

assert result["jobs_api_calls"] <= 1

assert len(postings) == len({
    (job.source, job.id)
    for job in postings
})

assert postings, "No postings collected"

for posting in postings[:3]:
    print("\nTitle:", posting.title)
    print("Employer:", posting.company)
    print("Location:", posting.location)

print("\nFetch node smoke test PASSED.")
