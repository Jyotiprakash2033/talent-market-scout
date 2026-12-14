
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
) -> Literal["broaden", "ready"]:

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

    # Sufficient relevant evidence.
    if relevant_count >= settings.min_postings:
        return "ready"

    # Expansion limit reached.
    if retry_count >= settings.max_search_retries:
        return "ready"

    # API budget exhausted.
    if api_calls >= settings.max_jobs_api_calls_per_run:
        return "ready"

    # Stop after authentication or rate-limit failures.
    for entry in state.get("search_history", []):
        if entry.get("http_status") in {401, 403, 429}:
            return "ready"

    return "broaden"


def ready_node(state: AgentState) -> dict:
    """Temporary endpoint before market analysis."""

    return {
        "status": "completed",
    }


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

    # Register graph nodes.
    workflow.add_node("intake", intake_node)
    workflow.add_node("clarify", clarify_node)
    workflow.add_node("plan", plan_node)
    workflow.add_node("fetch", fetch_node)
    workflow.add_node("filter", filter_node)
    workflow.add_node("broaden", broaden_node)
    workflow.add_node("ready", ready_node)
    workflow.add_node("failed", failed_node)

    workflow.add_edge(START, "intake")

    # Conditional edge 1:
    # Determine whether clarification is required.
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
    # Determine whether sufficient data is available.
    workflow.add_conditional_edges(
        "filter",
        route_after_filter,
        {
            "broaden": "broaden",
            "ready": "ready",
        },
    )

    workflow.add_edge("broaden", "fetch")

    workflow.add_edge("ready", END)
    workflow.add_edge("failed", END)

    serializer = JsonPlusSerializer(
        allowed_msgpack_modules=[
            ("src.schemas", "HiringRequest"),
            ("src.schemas", "ClarificationExchange"),
            ("src.schemas", "SearchQuery"),
            ("src.schemas", "SearchPlan"),
            ("src.schemas", "JobPosting"),
        ]
    )

    checkpointer = MemorySaver(
        serde=serializer
    )

    return workflow.compile(
        checkpointer=checkpointer
    )


graph = build_graph()
