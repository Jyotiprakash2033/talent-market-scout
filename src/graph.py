
from typing import Literal

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer

from src.config import get_settings
from src.state import AgentState
from src.nodes.intake import intake_node
from src.nodes.clarify import clarify_node


def route_after_intake(
    state: AgentState,
) -> Literal["clarify", "ready", "failed"]:
    """Determine the next step after request interpretation."""

    if not state["needs_clarification"]:
        return "ready"

    settings = get_settings()

    if (
        state.get("clarification_rounds", 0)
        >= settings.max_clarification_rounds
    ):
        return "failed"

    return "clarify"


def ready_node(state: AgentState) -> dict:
    """Temporary endpoint before search planning."""

    return {
        "status": "completed",
    }


def failed_node(state: AgentState) -> dict:
    """Terminate execution when clarification is unsuccessful."""

    return {
        "status": "failed",
        "errors": [
            "Unable to obtain sufficiently clear hiring "
            "requirements within the clarification limit."
        ],
    }


def build_graph():
    """Construct and compile the agent workflow."""

    workflow = StateGraph(AgentState)

    # Register nodes.
    workflow.add_node("intake", intake_node)
    workflow.add_node("clarify", clarify_node)
    workflow.add_node("ready", ready_node)
    workflow.add_node("failed", failed_node)

    # Entry point.
    workflow.add_edge(START, "intake")

    # Conditional routing after intake.
    workflow.add_conditional_edges(
        "intake",
        route_after_intake,
        {
            "clarify": "clarify",
            "ready": "ready",
            "failed": "failed",
        },
    )

    # Revalidate the request after receiving clarification.
    workflow.add_edge("clarify", "intake")

    # Terminal nodes.
    workflow.add_edge("ready", END)
    workflow.add_edge("failed", END)

    # Allow trusted schemas during checkpoint deserialisation.
    serializer = JsonPlusSerializer(
        allowed_msgpack_modules=[
            ("src.schemas", "HiringRequest"),
            ("src.schemas", "ClarificationExchange"),
            ("src.schemas", "SearchQuery"),
            ("src.schemas", "SearchPlan"),
            ("src.schemas", "JobPosting"),
        ]
    )

    # Preserve execution state between interrupt and resume.
    checkpointer = MemorySaver(serde=serializer)

    return workflow.compile(
        checkpointer=checkpointer
    )


graph = build_graph()
