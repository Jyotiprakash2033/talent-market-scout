
from datetime import datetime, timezone

from src.nodes.analyse import analyse_node
from src.nodes.report import report_node

from src.reporting.validation import validate_report

from src.schemas import (
    HiringRequest,
    JobPosting,
    PostingExtraction,
    ClarificationExchange,
    MarketReport,
)

from src.state import create_initial_state


now = datetime.now(timezone.utc)

state = create_initial_state(
    "Engineer, Texas"
)

state["request"] = HiringRequest(
    role="Software Engineer",
    seniority="Senior",
    location="Austin, Texas",
    country_code="us",
)

state["clarification_history"] = [
    ClarificationExchange(
        questions=[
            "What type of engineer?",
            "Which city in Texas?",
            "What seniority level?",
        ],
        answers=(
            "Senior Software Engineer "
            "in Austin, Texas."
        ),
    )
]

state["assumptions"] = [
    "Annual compensation is used for comparison."
]

state["jobs_api_calls"] = 3

state["search_retry_count"] = 1

state["postings"] = [
    JobPosting(
        id=f"test-{i}",
        title="Senior Software Engineer",
        company=f"Company {i % 10}",
        location="Austin, Texas",
        created_at=now,
        salary_min=100000,
        salary_max=140000,
        currency="USD",
        salary_period="annual",
        salary_is_predicted=False,
        source_url=f"https://example.com/jobs/{i}",
        source="test",
    )
    for i in range(30)
]

state["relevant_postings"] = list(
    state["postings"]
)

state["extracted_postings"] = [
    PostingExtraction(
        posting_id=f"test-{i}",
        technical_skills=[
            "Python",
            "SQL",
            "Docker",
        ],
    )
    for i in range(30)
]

state.update(
    analyse_node(state)
)

result = report_node(state)

assert result["status"] == "completed", result

report = result["report"]


# Test 1: Final report assembly.
assert isinstance(report, MarketReport)

print("PASSED: Final report assembly")


# Test 2: Required categories.
assert len(report.hiring_recommendations) == 3

assert {
    item.category
    for item in report.market_insights
} == {
    "demand",
    "compensation",
    "skills",
}

print("PASSED: Required report sections")


# Test 3: Clarification history.
assert len(
    report.run_notes.clarification_history
) == 1

assert report.run_notes.original_request == (
    "Engineer, Texas"
)

print("PASSED: Clarification history preservation")


# Test 4: Operational information.
assert report.run_notes.jobs_api_calls == 3

assert report.run_notes.search_expansions == 1

assert report.run_notes.relevant_postings == 30

assert report.run_notes.analysed_postings == 30

print("PASSED: Run notes accuracy")


# Test 5: Evidence validation.
validate_report(report)

assert len(report.evidence) == 30

print("PASSED: Final evidence validation")


# Test 6: JSON round-trip.
restored = MarketReport.model_validate_json(
    report.model_dump_json()
)

assert restored == report

print("PASSED: Final report serialisation")


# Test 7: Invalid evidence identifier.
invalid = report.model_copy(deep=True)

invalid.market_insights[0].evidence_ids.append(
    "unknown-posting"
)

try:

    validate_report(invalid)

except ValueError:

    print("PASSED: Unknown evidence rejected")

else:

    raise AssertionError(
        "Unknown evidence was accepted"
    )


# Test 8: Incorrect evidence count.
invalid = report.model_copy(deep=True)

invalid.market_insights[0].evidence_count += 1

try:

    validate_report(invalid)

except ValueError:

    print("PASSED: Incorrect evidence count rejected")

else:

    raise AssertionError(
        "Incorrect evidence count was accepted"
    )


# Test 9: Empty market evidence.
empty = create_initial_state(
    "Specialised Engineer, Austin"
)

empty["request"] = state["request"]

empty.update(
    analyse_node(empty)
)

empty_result = report_node(empty)

assert empty_result["status"] == "completed"

assert not empty_result["report"].evidence

assert (
    empty_result["report"]
    .market_analysis.confidence.overall.level
    == "Low"
)

print("PASSED: Limited-evidence report")


# Test 10: Missing market analysis.
missing = create_initial_state(
    "Data Analyst, Bangalore"
)

failed = report_node(missing)

assert failed["status"] == "failed"

print("PASSED: Missing analysis handled")


print("\nBRIEF SUMMARY")
print(report.brief_summary)

print("\nHIRING OUTLOOK")
print(report.hiring_outlook.classification)

print("\nAll final report tests passed.")
