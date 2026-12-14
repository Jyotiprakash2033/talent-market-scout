
from uuid import uuid4

from src.config import get_settings
from src.graph import graph
from src.state import create_initial_state


settings = get_settings()

# Temporary smoke-test configuration.
settings.max_jobs_api_calls_per_run = 3
settings.target_postings = 20
settings.min_postings = 15

config = {
    "configurable": {
        "thread_id": str(uuid4()),
    }
}

state = create_initial_state(
    "Data Analyst in Bangalore, India"
)

result = graph.invoke(
    state,
    config=config,
)

assert not result.get("__interrupt__"), (
    "Unexpected clarification request"
)

print("\n" + "=" * 50)
print("DATA ACQUISITION RESULTS")
print("=" * 50)

print("Status:", result.get("status"))
print("Collected postings:", len(result.get("postings", [])))
print(
    "Relevant postings:",
    len(result.get("relevant_postings", [])),
)
print("API calls:", result.get("jobs_api_calls"))
print("Search expansions:", result.get("search_retry_count"))

print("\nSearch history:")

for entry in result.get("search_history", []):
    print(entry)

print("\nWarnings:")

for warning in result.get("warnings", []):
    print("-", warning)

print("\nErrors:")

for error in result.get("errors", []):
    print("-", error)

assert result["status"] == "completed"

assert result["jobs_api_calls"] <= 3

assert (
    result["search_retry_count"]
    <= settings.max_search_retries
)

assert len(result["relevant_postings"]) <= len(
    result["postings"]
)

assert result["postings"], "No postings retrieved"

analysis = result["market_analysis"]

assert analysis is not None

assert (
    analysis.demand.total_relevant_postings
    == len(result["relevant_postings"])
)

print("\nMARKET ANALYSIS")

print(analysis.model_dump_json(indent=2))

print("\nMarket analysis integration PASSED.")

print("\nIntegrated market analysis test PASSED.")
