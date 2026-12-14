
from tempfile import TemporaryDirectory
from uuid import uuid4

from src.config import get_settings
from src.graph import graph
from src.state import create_initial_state

from src.schemas import (
    MarketAnalysis,
    MarketReport,
)

from src.reporting.validation import validate_report
from src.reporting.exporters import export_report


settings = get_settings()


def main():

    # Preserve original configuration.
    original_settings = {
        "target_postings": settings.target_postings,
        "min_postings": settings.min_postings,
        "max_jobs_api_calls_per_run": (
            settings.max_jobs_api_calls_per_run
        ),
    }

    # Use a reduced budget for live integration testing.
    settings.target_postings = 20
    settings.min_postings = 15
    settings.max_jobs_api_calls_per_run = 3

    config = {
        "configurable": {
            "thread_id": str(uuid4()),
        }
    }

    try:

        result = graph.invoke(
            create_initial_state(
                "Data Analyst, Bangalore"
            ),
            config=config,
        )

        print("\n" + "=" * 60)
        print("DATA ACQUISITION RESULTS")
        print("=" * 60)

        print("Status:", result.get("status"))

        print(
            "Collected postings:",
            len(result.get("postings", [])),
        )

        print(
            "Relevant postings:",
            len(result.get("relevant_postings", [])),
        )

        print(
            "API calls:",
            result.get("jobs_api_calls", 0),
        )

        print(
            "Search expansions:",
            result.get("search_retry_count", 0),
        )

        print("\nSearch history:")

        for entry in result.get("search_history", []):
            print(entry)

        print("\nWarnings:")

        for warning in result.get("warnings", []):
            print("-", warning)

        print("\nErrors:")

        for error in result.get("errors", []):
            print("-", error)

        # Test 1: Graph completion.
        assert not result.get("__interrupt__"), (
            "Unexpected clarification interrupt"
        )

        assert result.get("status") == "completed", (
            result.get("errors", [])
        )

        print("\nPASSED: Graph execution completed")

        # Test 2: Bounded acquisition.
        assert (
            result.get("jobs_api_calls", 0)
            <= settings.max_jobs_api_calls_per_run
        )

        assert (
            result.get("search_retry_count", 0)
            <= settings.max_search_retries
        )

        print("PASSED: API and search expansion limits")

        # Test 3: Posting deduplication.
        postings = result.get("postings", [])

        posting_ids = {
            (posting.source, posting.id)
            for posting in postings
        }

        assert len(posting_ids) == len(postings)

        print("PASSED: Posting deduplication")

        # Test 4: Relevance consistency.
        relevant = result.get(
            "relevant_postings", []
        )

        relevant_ids = {
            (posting.source, posting.id)
            for posting in relevant
        }

        assert relevant_ids.issubset(posting_ids)

        assert len(relevant_ids) == len(relevant)

        print("PASSED: Relevant posting consistency")

        # Test 5: Extraction consistency.
        extractions = result.get(
            "extracted_postings", []
        )

        extraction_ids = {
            item.posting_id
            for item in extractions
        }

        valid_ids = {
            posting.id
            for posting in relevant
        }

        assert extraction_ids.issubset(valid_ids)

        assert len(extraction_ids) == len(extractions)

        print("PASSED: Extraction consistency")

        # Test 6: Market analysis.
        analysis = result.get("market_analysis")

        assert isinstance(
            analysis,
            MarketAnalysis,
        )

        assert (
            analysis.demand.total_relevant_postings
            == len(relevant)
        )

        assert (
            analysis.compensation.total_relevant_postings
            == len(relevant)
        )

        assert (
            analysis.skills.analysed_postings
            == len(extractions)
        )

        print("PASSED: Market analysis integration")

        # Test 7: Final report.
        report = result.get("report")

        assert isinstance(
            report,
            MarketReport,
        )

        validate_report(report)

        assert (
            report.run_notes.jobs_api_calls
            == result.get("jobs_api_calls", 0)
        )

        assert (
            report.run_notes.relevant_postings
            == len(relevant)
        )

        assert (
            report.run_notes.total_collected_postings
            == len(postings)
        )

        print("PASSED: Final report generation")

        # Test 8: Checkpoint restoration.
        checkpoint = graph.get_state(config)

        restored_report = checkpoint.values.get(
            "report"
        )

        assert isinstance(
            restored_report,
            MarketReport,
        )

        assert restored_report == report

        print("PASSED: Checkpoint restoration")

        # Test 9: JSON and Markdown exports.
        with TemporaryDirectory() as directory:

            paths = export_report(
                report,
                directory,
            )

            assert paths["json"].exists()

            assert paths["markdown"].exists()

            restored = MarketReport.model_validate_json(
                paths["json"].read_text(
                    encoding="utf-8"
                )
            )

            assert restored == report

            markdown = paths["markdown"].read_text(
                encoding="utf-8"
            )

            assert "## 1. Brief Summary" in markdown

            assert "## 4. Hiring Outlook" in markdown

            assert "## 6. Run Notes" in markdown

            assert "## 7. Supporting Evidence" in markdown

        print("PASSED: JSON and Markdown exports")

        # Test 10: Required output categories.
        assert {
            item.category
            for item in report.market_insights
        } == {
            "demand",
            "compensation",
            "skills",
        }

        assert {
            item.category
            for item in report.hiring_recommendations
        } == {
            "job_title",
            "compensation",
            "skills",
        }

        assert report.hiring_outlook.classification in {
            "Favourable",
            "Competitive",
            "Hard to fill",
        }

        print("PASSED: Required report categories")

        # Display concise final results.
        print("\n" + "=" * 60)
        print("FINAL MARKET REPORT")
        print("=" * 60)

        print("\nBRIEF SUMMARY")
        print(report.brief_summary)

        print("\nMARKET ANALYSIS")

        print(
            "Unique employers:",
            analysis.demand.unique_employers,
        )

        print(
            "Salary disclosure:",
            f"{analysis.compensation.disclosure_rate_pct:.2f}%",
        )

        print(
            "Extraction coverage:",
            f"{analysis.skills.extraction_coverage_pct:.2f}%",
        )

        print(
            "Overall confidence:",
            analysis.confidence.overall.level,
        )

        print("\nTOP TECHNICAL SKILLS")

        for skill in analysis.skills.technical_skills[:5]:

            print(
                f"- {skill.skill}: "
                f"{skill.posting_count} postings "
                f"({skill.percentage:.2f}%)"
            )

        print("\nHIRING RECOMMENDATIONS")

        for item in report.hiring_recommendations:

            print(
                f"\n[{item.category}]"
            )

            print(item.recommendation)

            print(
                f"Confidence: {item.confidence}"
            )

        print("\nHIRING OUTLOOK")

        print(
            report.hiring_outlook.classification
        )

        print(report.hiring_outlook.reason)

        print(
            "\nAll end-to-end integration tests passed."
        )

    finally:

        # Restore production configuration even
        # when execution or assertions fail.
        for key, value in original_settings.items():

            setattr(settings, key, value)


if __name__ == "__main__":

    main()
