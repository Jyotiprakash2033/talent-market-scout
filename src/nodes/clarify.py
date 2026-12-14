
from langgraph.types import interrupt

from src.schemas import ClarificationExchange
from src.state import AgentState


def clarify_node(state: AgentState) -> dict:
    """Pause execution and collect clarification from the user."""

    questions = state["questions"]
    current_round = state.get("clarification_rounds", 0)

    # Pause execution until the application submits an answer.
    answer = interrupt({
        "type": "clarification",
        "status": "awaiting_clarification",
        "questions": questions,
        "reason": state.get("clarification_reason", ""),
        "round": current_round + 1,
    })

    # Execution resumes with the value passed through Command.
    if isinstance(answer, str):
        answer_text = answer.strip()
    else:
        answer_text = ""

    exchange = ClarificationExchange(
        questions=questions,
        answers=answer_text,
    )

    updates = {
        "clarification_history": [exchange],
        "clarification_rounds": current_round + 1,
        "questions": [],
        "status": "processing",
    }

    if not answer_text:
        updates["warnings"] = [
            "An empty or invalid clarification response was received."
        ]

    return updates
