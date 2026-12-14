
from datetime import datetime, timezone

from src.nodes.analyse import analyse_node

from src.schemas import (
    JobPosting,
    PostingExtraction,
)

from src.state import create_initial_state


now = datetime.now(timezone.utc)

state = create_initial_state(
    "Data Analyst, Bangalore"
)

state["relevant_postings"] = [
    JobPosting(
        id=str(i),
        title="Data Analyst",
        company=f"Company {i % 5}",
        created_at=now,
        salary_min=600000,
        salary_max=900000,
        currency="INR",
        salary_period="annual",
        salary_is_predicted=False,
        source="test",
    )
    for i in range(60)
]

state["extracted_postings"] = [
    PostingExtraction(
        posting_id=str(i),
        technical_skills=[
            "Python",
            "SQL",
            "Postgres",
        ],
        non_technical_skills=[
            "Communication",
        ],
    )
    for i in range(60)
]


result = analyse_node(state)

analysis = result["market_analysis"]


assert analysis.demand.total_relevant_postings == 60

assert analysis.demand.unique_employers == 5

print("PASSED: Integrated demand analysis")


assert analysis.compensation.statistics[0].median == 750000

assert analysis.compensation.disclosure_rate_pct == 100

print("PASSED: Integrated compensation analysis")


assert analysis.skills.analysed_postings == 60

assert analysis.skills.extraction_coverage_pct == 100

assert analysis.skills.unique_technical_skills == 3

print("PASSED: Integrated skills analysis")


assert analysis.confidence.overall.level == "High"

print("PASSED: Integrated confidence scoring")


restored = type(analysis).model_validate_json(
    analysis.model_dump_json()
)

assert restored == analysis

print("PASSED: Market analysis serialisation")


# Test empty market evidence.
empty_state = create_initial_state(
    "Specialised Engineer"
)

empty_result = analyse_node(empty_state)

empty = empty_result["market_analysis"]

assert empty.demand.total_relevant_postings == 0

assert not empty.compensation.statistics

assert not empty.skills.technical_skills

assert empty.confidence.overall.level == "Low"

print("PASSED: Empty market evidence")


print("\nAll integrated analysis tests passed.")
