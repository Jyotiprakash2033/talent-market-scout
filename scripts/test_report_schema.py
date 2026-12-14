
from datetime import datetime, timezone

from pydantic import ValidationError

from src.nodes.analyse import analyse_node

from src.schemas import (
    EvidenceReference,
    HiringRequest,
    JobPosting,
    PostingExtraction,
    MarketInsight,
    HiringRecommendation,
    HiringOutlook,
    RunNotes,
    MarketReport,
)

from src.state import create_initial_state


now = datetime.now(timezone.utc)


request = HiringRequest(
    role="Data Analyst",
    location="Bangalore",
    country_code="in",
)


state = create_initial_state(
    "Data Analyst, Bangalore"
)

state["request"] = request

state["relevant_postings"] = [
    JobPosting(
        id="test-1",
        title="Data Analyst",
        company="Example Company",
        location="Bangalore",
        description="Python and SQL required.",
        created_at=now,
        source="test",
    )
]

state["extracted_postings"] = [
    PostingExtraction(
        posting_id="test-1",
        technical_skills=["Python", "SQL"],
    )
]


analysis = analyse_node(state)["market_analysis"]


report = MarketReport(
    generated_at=now,

    hiring_request=request,

    brief_summary=(
        "The collected sample contains one relevant "
        "Data Analyst posting. Compensation evidence "
        "is unavailable, so conclusions remain limited."
    ),

    market_insights=[
        MarketInsight(
            category="demand",
            title="Observed hiring demand",
            finding="One relevant posting was collected.",
            confidence="Low",
            evidence_count=1,
            evidence_ids=["test-1"],
        ),
        MarketInsight(
            category="compensation",
            title="Limited compensation evidence",
            finding="No disclosed salary was available.",
            confidence="Low",
            evidence_count=0,
        ),
        MarketInsight(
            category="skills",
            title="Observed technical requirements",
            finding="Python and SQL were mentioned.",
            confidence="Low",
            evidence_count=1,
            evidence_ids=["test-1"],
        ),
    ],

    hiring_recommendations=[
        HiringRecommendation(
            category="job_title",
            recommendation="Retain the Data Analyst title.",
            rationale="The title matches the hiring request.",
            confidence="Low",
            evidence_count=1,
            evidence_ids=["test-1"],
        ),
        HiringRecommendation(
            category="compensation",
            recommendation=(
                "Obtain additional compensation evidence "
                "before defining a salary range."
            ),
            rationale="No disclosed salary was available.",
            confidence="Low",
            evidence_count=0,
        ),
        HiringRecommendation(
            category="skills",
            recommendation="Consider Python and SQL.",
            rationale=(
                "Both skills appear in the collected posting."
            ),
            confidence="Low",
            evidence_count=1,
            evidence_ids=["test-1"],
        ),
    ],

    hiring_outlook=HiringOutlook(
        classification="Competitive",
        reason=(
            "A cautious planning classification is used "
            "because evidence is insufficient to establish "
            "actual hiring difficulty."
        ),
        confidence="Low",
        limitations=[
            "Candidate availability is not measured."
        ],
    ),

    market_analysis=analysis,

    run_notes=RunNotes(
        original_request="Data Analyst, Bangalore",
        total_collected_postings=1,
        relevant_postings=1,
        analysed_postings=1,
        jobs_api_calls=0,
        search_expansions=0,
        llm_model="test",
        jobs_provider="test",
        limitations=analysis.limitations,
    ),

    evidence=[
        EvidenceReference(
            posting_id="test-1",
            title="Data Analyst",
            company="Example Company",
            location="Bangalore",
            source="test",
        )
    ],
)


# Test 1: Complete report.
assert report.schema_version == "1.0"

assert len(report.market_insights) == 3

assert len(report.hiring_recommendations) == 3

print("PASSED: Complete report schema")


# Test 2: Required insight categories.
assert {
    insight.category
    for insight in report.market_insights
} == {
    "demand",
    "compensation",
    "skills",
}

print("PASSED: Required insight categories")


# Test 3: Required recommendation categories.
assert {
    item.category
    for item in report.hiring_recommendations
} == {
    "job_title",
    "compensation",
    "skills",
}

print("PASSED: Required recommendation categories")


# Test 4: JSON round-trip.
restored = MarketReport.model_validate_json(
    report.model_dump_json()
)

assert restored == report

print("PASSED: Report JSON serialisation")


# Test 5: Invalid outlook classification.
try:
    HiringOutlook(
        classification="Unknown",
        reason="Invalid classification",
        confidence="Low",
    )

except ValidationError:

    print("PASSED: Invalid outlook rejected")

else:

    raise AssertionError(
        "Invalid outlook classification accepted"
    )


# Test 6: Invalid confidence level.
try:
    MarketInsight(
        category="demand",
        title="Invalid confidence",
        finding="Test finding",
        confidence="Very High",
        evidence_count=1,
    )

except ValidationError:

    print("PASSED: Invalid confidence rejected")

else:

    raise AssertionError(
        "Invalid confidence level accepted"
    )


# Test 7: Invalid expansion count.
invalid_notes = report.run_notes.model_dump()

invalid_notes["search_expansions"] = 3

try:
    RunNotes.model_validate(invalid_notes)

except ValidationError:

    print("PASSED: Invalid expansion count rejected")

else:

    raise AssertionError(
        "Invalid expansion count accepted"
    )


# Test 8: Missing required report section.
invalid_report = report.model_dump()

del invalid_report["hiring_outlook"]

try:
    MarketReport.model_validate(invalid_report)

except ValidationError:

    print("PASSED: Missing report section rejected")

else:

    raise AssertionError(
        "Incomplete report accepted"
    )


print("\nAll report schema tests passed.")
