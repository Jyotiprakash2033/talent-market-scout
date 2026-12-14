
from datetime import datetime, timezone

from src.nodes.analyse import analyse_node

from src.reporting.insights import (
    build_market_insights,
    build_brief_summary,
)

from src.schemas import (
    HiringRequest,
    JobPosting,
    PostingExtraction,
)

from src.state import create_initial_state


now = datetime.now(timezone.utc)

state = create_initial_state(
    "Data Analyst, Bangalore"
)

state["request"] = HiringRequest(
    role="Data Analyst",
    location="Bangalore",
    country_code="in",
)

state["relevant_postings"] = [
    JobPosting(
        id=f"test-{i}",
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
    for i in range(20)
]

state["extracted_postings"] = [
    PostingExtraction(
        posting_id=f"test-{i}",
        technical_skills=[
            "Python",
            "SQL",
        ],
        non_technical_skills=[
            "Communication",
        ],
    )
    for i in range(20)
]

analysis = analyse_node(
    state
)["market_analysis"]

insights = build_market_insights(
    analysis,
    state["relevant_postings"],
)

summary = build_brief_summary(
    state["request"],
    analysis,
)


print("\nBRIEF SUMMARY")
print(summary)

print("\nMARKET INSIGHTS")

for insight in insights:

    print(f"\n{insight.title}")
    print(insight.finding)
    print("Confidence:", insight.confidence)
    print("Evidence count:", insight.evidence_count)


# Test 1: Required insight categories.
assert {
    insight.category
    for insight in insights
} == {
    "demand",
    "compensation",
    "skills",
}

print("\nPASSED: Required insight categories")


# Test 2: Evidence identifiers.
valid_ids = {
    posting.id
    for posting in state["relevant_postings"]
}

for insight in insights:

    assert set(insight.evidence_ids).issubset(
        valid_ids
    )

print("PASSED: Evidence identifier validity")


# Test 3: Evidence counts.
for insight in insights:

    assert insight.evidence_count == len(
        set(insight.evidence_ids)
    )

print("PASSED: Evidence count consistency")


# Test 4: Demand statistics.
demand = next(
    item
    for item in insights
    if item.title == "Observed hiring demand"
)

assert demand.evidence_count == 20

assert "20 relevant job postings" in demand.finding

print("PASSED: Grounded demand statistics")


# Test 5: Salary statistics.
salary = next(
    item
    for item in insights
    if item.category == "compensation"
)

assert "750,000" in salary.finding

assert salary.evidence_count == 20

print("PASSED: Grounded compensation statistics")


# Test 6: Skill frequencies.
python_insight = next(
    item
    for item in insights
    if item.title == "Technical skill: Python"
)

assert python_insight.evidence_count == 20

assert "100.00%" in python_insight.finding

print("PASSED: Grounded skill frequencies")


# Test 7: Brief summary.
assert "20 relevant postings" in summary

assert "5 identifiable employers" in summary

assert "Python" in summary

assert summary.endswith(".")

print("PASSED: Brief summary generation")


# Test 8: Empty evidence.
empty_state = create_initial_state(
    "Specialised Engineer"
)

empty_analysis = analyse_node(
    empty_state
)["market_analysis"]

empty_insights = build_market_insights(
    empty_analysis,
    [],
)

assert len(empty_insights) == 3

assert all(
    item.confidence == "Low"
    for item in empty_insights
)

assert all(
    item.evidence_count == 0
    for item in empty_insights
)

print("PASSED: Empty evidence handling")


# Test 9: Missing compensation.
state["relevant_postings"] = [
    job.model_copy(
        update={
            "salary_min": None,
            "salary_max": None,
        }
    )
    for job in state["relevant_postings"]
]

no_salary_analysis = analyse_node(
    state
)["market_analysis"]

no_salary_insights = build_market_insights(
    no_salary_analysis,
    state["relevant_postings"],
)

salary = next(
    item
    for item in no_salary_insights
    if item.category == "compensation"
)

assert salary.evidence_count == 0

assert salary.confidence == "Low"

assert "cannot be established" in salary.finding

print("PASSED: Missing compensation disclosure")


print("\nAll market insight tests passed.")
