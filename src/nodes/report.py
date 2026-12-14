
from datetime import datetime, timezone

from src.config import get_settings

from src.reporting.insights import (
    build_brief_summary,
    build_market_insights,
)

from src.reporting.recommendations import (
    build_recommendations,
)

from src.reporting.outlook import (
    build_hiring_outlook,
)

from src.reporting.validation import validate_report

from src.schemas import (
    EvidenceReference,
    MarketReport,
    RunNotes,
)

from src.state import AgentState


def report_node(state: AgentState) -> dict:
    """Assemble and validate the final market report."""

    settings = get_settings()

    analysis = state.get("market_analysis")

    if analysis is None:

        return {
            "status": "failed",
            "errors": [
                "Market analysis is unavailable."
            ],
        }

    request = state["request"]

    postings = state.get(
        "relevant_postings", []
    )

    try:

        summary = build_brief_summary(
            request,
            analysis,
        )

        insights = build_market_insights(
            analysis,
            postings,
        )

        recommendations = build_recommendations(
            request,
            analysis,
            postings,
        )

        outlook = build_hiring_outlook(
            analysis
        )

        evidence = [
            EvidenceReference(
                posting_id=posting.id,
                title=posting.title,
                company=posting.company,
                location=posting.location,
                source_url=posting.source_url,
                created_at=posting.created_at,
                source=posting.source,
            )
            for posting in postings
        ]

        notes = RunNotes(
            original_request=state["raw_request"],

            clarification_history=state.get(
                "clarification_history", []
            ),

            assumptions=list(dict.fromkeys(
                state.get("assumptions", [])
            )),

            search_history=state.get(
                "search_history", []
            ),

            warnings=list(dict.fromkeys(
                state.get("warnings", [])
            )),

            errors=list(dict.fromkeys(
                state.get("errors", [])
            )),

            limitations=list(dict.fromkeys(
                analysis.limitations
                + outlook.limitations
            )),

            total_collected_postings=len(
                state.get("postings", [])
            ),

            relevant_postings=len(postings),

            analysed_postings=(
                analysis.skills.analysed_postings
            ),

            jobs_api_calls=state.get(
                "jobs_api_calls", 0
            ),

            search_expansions=state.get(
                "search_retry_count", 0
            ),

            llm_model=settings.llm_model,

            jobs_provider=settings.jobs_provider,
        )

        report = MarketReport(
            generated_at=datetime.now(
                timezone.utc
            ),

            hiring_request=request,

            brief_summary=summary,

            market_insights=insights,

            hiring_recommendations=recommendations,

            hiring_outlook=outlook,

            market_analysis=analysis,

            run_notes=notes,

            evidence=evidence,
        )

        validate_report(report)

    except (ValueError, TypeError) as error:

        return {
            "report": None,
            "status": "failed",
            "errors": [
                f"Report validation failed: {error}"
            ],
        }

    return {
        "report": report,
        "status": "completed",
    }
