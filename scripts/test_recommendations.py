
from datetime import datetime, timedelta, timezone

from src.nodes.analyse import analyse_node

from src.reporting.recommendations import (
    build_recommendations,
)

from src.reporting.outlook import (
    build_hiring_outlook,
)

from src.schemas import (
    HiringRequest,
    JobPosting,
    PostingExtraction,
)

from src.state import create_initial_state


now = datetime.now(timezone.utc)

request = HiringRequest(
    role="Data Analyst",
    location="Bangalore",
    country_code="in",
)


def make_state(
    count,
    employers,
    age=2,
    salary=True,
):

    state = create_initial_state(
        "Data Analyst, Bangalore"
    )

    state["request"] = request

    state["relevant_postings"] = [
        JobPosting(
            id=f"test-{i}",
            title="Data Analyst",
            company=f"Company {i % employers}",
            created_at=now - timedelta(days=age),
            salary_min=600000 if salary else None,
            salary_max=900000 if salary else None,
            currency="INR",
            salary_period="annual",
            salary_is_predicted=False,
            source="test",
        )
        for i in range(count)
    ]

    state["extracted_postings"] = [
        PostingExtraction(
            posting_id=f"test-{i}",
            technical_skills=[
                "Python",
                "SQL",
                "Power BI",
            ],
        )
        for i in range(count)
    ]

    return state


def evaluate(state):

    analysis = analyse_node(
        state
    )["market_analysis"]

    recommendations = build_recommendations(
        state["request"],
        analysis,
        state["relevant_postings"],
    )

    outlook = build_hiring_outlook(
        analysis
    )

    return recommendations, outlook


state = make_state(60, 30)

recommendations, outlook = evaluate(state)


# Test 1: All recommendation categories.
assert {
    item.category
    for item in recommendations
} == {
    "job_title",
    "compensation",
    "skills",
}

print("PASSED: Required recommendation categories")


# Test 2: Salary recommendation grounding.
salary = next(
    item
    for item in recommendations
    if item.category == "compensation"
)

assert "750,000" in salary.recommendation

assert salary.evidence_count == 60

print("PASSED: Evidence-backed salary benchmark")


# Test 3: Evidence consistency.
valid_ids = {
    job.id
    for job in state["relevant_postings"]
}

for item in recommendations:

    assert set(item.evidence_ids).issubset(
        valid_ids
    )

    assert item.evidence_count == len(
        set(item.evidence_ids)
    )

print("PASSED: Recommendation evidence validation")


# Test 4: High observed competition.
assert outlook.classification == "Hard to fill"

assert outlook.confidence == "Medium"

print("PASSED: Hard-to-fill outlook")


# Test 5: Lower observed competition.
state = make_state(
    count=30,
    employers=3,
    age=20,
)

_, outlook = evaluate(state)

assert outlook.classification == "Favourable"

print("PASSED: Favourable outlook")


# Test 6: Competitive outlook.
state = make_state(
    count=30,
    employers=15,
)

_, outlook = evaluate(state)

assert outlook.classification == "Competitive"

print("PASSED: Competitive outlook")


# Test 7: Missing compensation.
state = make_state(
    count=30,
    employers=15,
    salary=False,
)

recommendations, _ = evaluate(state)

salary = next(
    item
    for item in recommendations
    if item.category == "compensation"
)

assert salary.confidence == "Low"

assert salary.evidence_count == 0

assert "750,000" not in salary.recommendation

print("PASSED: Missing salary recommendation")


# Test 8: Insufficient salary evidence.
state = make_state(
    count=2,
    employers=2,
)

recommendations, outlook = evaluate(state)

salary = next(
    item
    for item in recommendations
    if item.category == "compensation"
)

assert salary.confidence == "Low"

assert "750,000" not in salary.recommendation

assert outlook.classification == "Competitive"

assert outlook.confidence == "Low"

print("PASSED: Insufficient evidence safeguards")


# Test 9: Empty evidence.
state = make_state(
    count=0,
    employers=1,
)

recommendations, outlook = evaluate(state)

assert len(recommendations) == 3

assert all(
    item.confidence == "Low"
    for item in recommendations
)

assert outlook.confidence == "Low"

print("PASSED: Empty evidence handling")


# Test 10: Requested currency mismatch.
state = make_state(
    count=60,
    employers=30,
)

state["request"] = request.model_copy(
    update={"currency": "USD"}
)

recommendations, _ = evaluate(state)

salary = next(
    item
    for item in recommendations
    if item.category == "compensation"
)

assert salary.evidence_count == 0

assert salary.confidence == "Low"

print("PASSED: Currency mismatch safeguard")


print("\nAll recommendation and outlook tests passed.")
