
from typing import Annotated, Literal, TypedDict
from operator import add

from src.schemas import (
    HiringRequest,
    ClarificationExchange,
    MarketAnalysis,
    MarketReport,
    PostingExtraction,
    SearchPlan,
    JobPosting,
)


class AgentState(TypedDict, total=False):
    """Shared state for the Talent Market Scout workflow."""

    # Original user input
    raw_request: str
    request: HiringRequest

    # Clarification
    needs_clarification: bool
    clarification_reason: str
    questions: list[str]
    clarification_rounds: int

    # Extraction
    extracted_postings: list[PostingExtraction]

    # Job search
    jobs_api_calls: int
    search_history: Annotated[list[dict], add]
    search_cursors: dict[str, str | None]

    clarification_history: Annotated[
        list[ClarificationExchange], add
    ]

    # Search planning
    search_plan: SearchPlan
    search_retry_count: int

    # Report
    report: MarketReport | None

    # Data collection
    postings: list[JobPosting]
    relevant_postings: list[JobPosting]
    relevance_cache: dict[str, bool]

    # Execution notes
    assumptions: Annotated[list[str], add]
    warnings: Annotated[list[str], add]
    errors: Annotated[list[str], add]

    # Market analysis
    market_analysis: MarketAnalysis | None

    # Execution status
    status: Literal[
        "processing",
        "awaiting_clarification",
        "completed",
        "failed",
    ]


def create_initial_state(raw_request: str) -> AgentState:
    """Create the initial state for a new agent execution."""

    if not raw_request.strip():
        raise ValueError("Hiring request cannot be empty")

    return AgentState(
        report=None,
        market_analysis=None,
        jobs_api_calls=0,
        search_history=[],
        search_cursors={},
        raw_request=raw_request.strip(),
        request=HiringRequest(),
        needs_clarification=False,
        clarification_reason="",
        extracted_postings=[],
        questions=[],
        clarification_rounds=0,
        clarification_history=[],
        search_retry_count=0,
        postings=[],
        relevant_postings=[],
        relevance_cache={},
        assumptions=[],
        warnings=[],
        errors=[],
        status="processing",
    )
