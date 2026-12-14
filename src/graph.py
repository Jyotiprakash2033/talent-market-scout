
from typing import Literal

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer

from src.config import get_settings
from src.state import AgentState

from src.nodes.intake import intake_node
from src.nodes.clarify import clarify_node
from src.nodes.plan import plan_node
from src.nodes.fetch import fetch_node
from src.nodes.filter import filter_node
from src.nodes.broaden import broaden_node
from src.nodes.extract import extract_node
from src.nodes.analyse import analyse_node
from src.nodes.report import report_node


def route_after_intake(
    state: AgentState,
) -> Literal["clarify", "plan", "failed"]:

    if not state["needs_clarification"]:
        return "plan"

    if (
        state.get("clarification_rounds", 0)
        >= get_settings().max_clarification_rounds
    ):
        return "failed"

    return "clarify"


def route_after_filter(
    state: AgentState,
) -> Literal["broaden", "extract"]:

    settings = get_settings()

    relevant_count = len(
        state.get("relevant_postings", [])
    )

    retry_count = state.get(
        "search_retry_count", 0
    )

    api_calls = state.get(
        "jobs_api_calls", 0
    )

    if relevant_count >= settings.min_postings:
        return "extract"

    if retry_count >= settings.max_search_retries:
        return "extract"

    if api_calls >= settings.max_jobs_api_calls_per_run:
        return "extract"

    for entry in state.get("search_history", []):

        if entry.get("http_status") in {
            401, 403, 429
        }:
            return "extract"

    return "broaden"


def failed_node(state: AgentState) -> dict:

    return {
        "status": "failed",
        "errors": [
            "Unable to obtain sufficiently clear hiring "
            "requirements within the clarification limit."
        ],
    }


def build_graph():

    workflow = StateGraph(AgentState)

    # Register all workflow nodes.
    workflow.add_node("intake", intake_node)
    workflow.add_node("clarify", clarify_node)
    workflow.add_node("plan", plan_node)
    workflow.add_node("fetch", fetch_node)
    workflow.add_node("filter", filter_node)
    workflow.add_node("broaden", broaden_node)
    workflow.add_node("extract", extract_node)
    workflow.add_node("analyse", analyse_node)
    workflow.add_node("report", report_node)
    workflow.add_node("failed", failed_node)

    workflow.add_edge(START, "intake")

    # Conditional edge 1:
    # Human-in-the-loop clarification.
    workflow.add_conditional_edges(
        "intake",
        route_after_intake,
        {
            "clarify": "clarify",
            "plan": "plan",
            "failed": "failed",
        },
    )

    workflow.add_edge("clarify", "intake")

    workflow.add_edge("plan", "fetch")

    workflow.add_edge("fetch", "filter")

    # Conditional edge 2:
    # Evidence sufficiency and bounded expansion.
    workflow.add_conditional_edges(
        "filter",
        route_after_filter,
        {
            "broaden": "broaden",
            "extract": "extract",
        },
    )

    workflow.add_edge("broaden", "fetch")

    # Analysis and final report generation.
    workflow.add_edge("extract", "analyse")

    workflow.add_edge("analyse", "report")

    workflow.add_edge("report", END)

    workflow.add_edge("failed", END)

    # Explicit checkpoint deserialisation allowlist.
    schema_names = [
        "HiringRequest",
        "ClarificationExchange",
        "SearchQuery",
        "SearchPlan",
        "JobPosting",
        "SalaryExtraction",
        "PostingExtraction",
        "ExtractionBatch",
        "EmployerCount",
        "TitleCount",
        "DemandAnalysis",
        "SalaryObservation",
        "SalaryStatistics",
        "CompensationAnalysis",
        "SkillFrequency",
        "SkillsAnalysis",
        "ConfidenceAssessment",
        "CompensationConfidence",
        "MarketConfidence",
        "MarketAnalysis",
        "EvidenceReference",
        "MarketInsight",
        "HiringRecommendation",
        "HiringOutlook",
        "RunNotes",
        "MarketReport",
    ]

    serializer = JsonPlusSerializer(
        allowed_msgpack_modules=[
            ("src.schemas", name)
            for name in schema_names
        ]
    )

    checkpointer = MemorySaver(
        serde=serializer
    )

    return workflow.compile(
        checkpointer=checkpointer
    )


graph = build_graph()
