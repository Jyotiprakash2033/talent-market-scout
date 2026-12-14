
from src.state import create_initial_state
from src.nodes.analyse import analyse_node
from src.nodes.report import report_node
from src.reporting.validation import validate_report
from src.reporting.exporters import render_json, render_markdown

from src.schemas import (
    HiringRequest,
    JobPosting,
    PostingExtraction,
    MarketReport,
)


def posting(posting_id, salary=False):

    return JobPosting(
        id=posting_id,
        title="Data Analyst",
        company=f"Employer {posting_id}",
        location="Bangalore",
        description="Python and SQL required.",
        salary_min=500000 if salary else None,
        salary_max=700000 if salary else None,
        currency="INR" if salary else None,
        salary_period="annual" if salary else "unknown",
        salary_is_predicted=False if salary else None,
    )


def merge_updates(state, updates):

    additive_fields = {
        "warnings",
        "errors",
        "assumptions",
        "search_history",
        "clarification_history",
    }

    for key, value in updates.items():

        if key in additive_fields:
            state[key] = state.get(key, []) + value
        else:
            state[key] = value


def generate_report(
    collected,
    relevant,
    extracted,
    errors=None,
    calls=0,
):

    state = create_initial_state(
        "Data Analyst, Bangalore"
    )

    state["request"] = HiringRequest(
        role="Data Analyst",
        location="Bangalore",
        country_code="in",
    )

    state["postings"] = collected
    state["relevant_postings"] = relevant
    state["extracted_postings"] = extracted
    state["search_retry_count"] = 2
    state["jobs_api_calls"] = calls
    state["errors"] = errors or []

    merge_updates(
        state,
        analyse_node(state),
    )

    report_update = report_node(state)

    assert report_update["status"] == "completed", (
        report_update
    )

    report = report_update["report"]

    validate_report(report)

    return report


def recommendation(report, category):

    return next(
        item
        for item in report.hiring_recommendations
        if item.category == category
    )


def main():

    # Test 1: Empty dataset.

    report = generate_report(
        collected=[],
        relevant=[],
        extracted=[],
    )

    analysis = report.market_analysis

    assert len(report.evidence) == 0
    assert analysis.demand.total_relevant_postings == 0
    assert analysis.compensation.statistics == []
    assert analysis.skills.analysed_postings == 0
    assert analysis.confidence.overall.level == "Low"

    assert "No relevant postings" in report.brief_summary

    assert (
        "does not establish an absence of market demand"
        in report.brief_summary
    )

    print("PASSED: Empty dataset produces transparent report")

    assert {
        item.category
        for item in report.market_insights
    } == {
        "demand",
        "compensation",
        "skills",
    }

    assert len(report.hiring_recommendations) == 3

    assert all(
        item.evidence_count == 0
        for item in report.market_insights
    )

    assert all(
        item.evidence_count == 0
        for item in report.hiring_recommendations
    )

    print("PASSED: Mandatory report sections preserved")

    assert report.hiring_outlook.classification == "Competitive"
    assert report.hiring_outlook.confidence == "Low"
    assert "cautious" in report.hiring_outlook.reason

    print("PASSED: Empty evidence does not imply favourable hiring")

    # Test 2: Collected postings but none relevant.

    report = generate_report(
        collected=[
            posting("a"),
            posting("b"),
        ],
        relevant=[],
        extracted=[],
        calls=2,
    )

    assert report.run_notes.total_collected_postings == 2
    assert report.run_notes.relevant_postings == 0
    assert report.run_notes.analysed_postings == 0
    assert report.evidence == []

    print("PASSED: Zero relevant postings distinguished from zero collected")

    # Test 3: Complete acquisition failure.

    report = generate_report(
        collected=[],
        relevant=[],
        extracted=[],
        errors=[
            "Jobs API returned HTTP 503 after 3 attempts."
        ],
        calls=3,
    )

    assert report.run_notes.errors
    assert "503" in report.run_notes.errors[0]
    assert report.run_notes.jobs_api_calls == 3
    assert report.market_analysis.confidence.overall.level == "Low"

    print("PASSED: Acquisition failure retained in run notes")

    # Test 4: Single posting.

    single = posting(
        "single",
        salary=True,
    )

    report = generate_report(
        collected=[single],
        relevant=[single],
        extracted=[
            PostingExtraction(
                posting_id=single.id,
                technical_skills=["Python", "SQL"],
            )
        ],
        calls=1,
    )

    stats = (
        report.market_analysis.compensation.statistics[0]
    )

    assert stats.sample_size == 1
    assert stats.median == 600000
    assert stats.percentile_25 == 600000
    assert stats.percentile_75 == 600000

    assert (
        "1 relevant posting across 1 identifiable employer"
        in report.brief_summary
    )

    assert "available in INR" in report.brief_summary

    print("PASSED: Single observation handled correctly")

    salary_recommendation = recommendation(
        report,
        "compensation",
    )

    assert salary_recommendation.confidence == "Low"

    assert "before setting" in (
        salary_recommendation.recommendation
    )

    print("PASSED: Low-confidence salary recommendation withheld")

    # Test 5: Complete extraction failure.

    relevant = [
        posting("a"),
        posting("b"),
        posting("c"),
    ]

    report = generate_report(
        collected=relevant,
        relevant=relevant,
        extracted=[],
        calls=1,
    )

    assert report.run_notes.relevant_postings == 3
    assert report.run_notes.analysed_postings == 0

    assert (
        report.market_analysis.skills.extraction_coverage_pct
        == 0.0
    )

    assert (
        "No postings were successfully analysed"
        in report.brief_summary
    )

    assert recommendation(
        report,
        "skills",
    ).confidence == "Low"

    print("PASSED: Complete extraction failure handled")

    # Test 6: Partial extraction and missing salary.

    report = generate_report(
        collected=relevant,
        relevant=relevant,
        extracted=[
            PostingExtraction(
                posting_id="a",
                technical_skills=["Python"],
            )
        ],
        calls=1,
    )

    skills = report.market_analysis.skills

    assert skills.analysed_postings == 1

    assert abs(
        skills.extraction_coverage_pct - 33.33
    ) < 0.02

    assert skills.technical_skills[0].posting_count == 1
    assert skills.technical_skills[0].percentage == 100.0

    print("PASSED: Partial extraction denominator preserved")

    assert report.market_analysis.compensation.statistics == []

    assert recommendation(
        report,
        "compensation",
    ).confidence == "Low"

    assert "before setting" in recommendation(
        report,
        "compensation",
    ).recommendation

    print("PASSED: Missing salary evidence handled")

    # Test 7: Report export and schema round-trip.

    json_output = render_json(report)

    restored = MarketReport.model_validate_json(
        json_output
    )

    validate_report(restored)

    assert restored == report

    markdown_output = render_markdown(report)

    assert isinstance(markdown_output, str)
    assert len(markdown_output) > 0

    print("PASSED: Limited-evidence report exports correctly")

    print("\nAll 11 limited-evidence checks passed.")


if __name__ == "__main__":

    main()
