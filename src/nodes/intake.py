
import json

from langchain_core.messages import HumanMessage, SystemMessage

from src.llm import get_llm
from src.prompts.intake import INTAKE_SYSTEM_PROMPT
from src.schemas import ClarificationResult
from src.state import AgentState


def intake_node(state: AgentState) -> dict:
    """Interpret the hiring request and identify ambiguity."""

    clarification_history = [
        exchange.model_dump(mode="json")
        for exchange in state.get("clarification_history", [])
    ]

    context = {
        "original_request": state["raw_request"],
        "clarification_history": clarification_history,
    }

    structured_llm = get_llm().with_structured_output(
        ClarificationResult
    )

    messages = [
        SystemMessage(content=INTAKE_SYSTEM_PROMPT),
        HumanMessage(content=json.dumps(context)),
    ]

    result = structured_llm.invoke(messages)

    if not isinstance(result, ClarificationResult):
        raise ValueError("Invalid intake response")

    # Independently validate essential requirements.
    questions = list(result.questions)
    fallback_questions = []

    if not result.request.role or not result.request.role.strip():
        fallback_questions.append(
            "What job role are you looking to hire for?"
        )

    if not result.request.location or not result.request.location.strip():
        fallback_questions.append(
            "Which city, region or country should the search cover?"
        )

    country_code = (result.request.country_code or "").strip()

    if (
        len(country_code) != 2
        or not country_code.isascii()
        or not country_code.isalpha()
    ):
        if result.request.location:
            fallback_questions.append(
                "Which country should the search cover?"
            )
    else:
        result.request.country_code = country_code.lower()

    needs_clarification = (
        result.needs_clarification
        or bool(fallback_questions)
        or bool(questions)
    )

    if not questions:
        questions = fallback_questions

    if needs_clarification and not questions:
        questions = [
            "Could you provide more specific hiring requirements?"
        ]

    questions = list(dict.fromkeys(questions))[:3]

    existing_assumptions = state.get("assumptions", [])

    new_assumptions = [
        assumption
        for assumption in dict.fromkeys(result.assumptions)
        if assumption not in existing_assumptions
    ]

    return {
        "request": result.request,
        "needs_clarification": needs_clarification,
        "clarification_reason": result.reason,
        "questions": questions if needs_clarification else [],
        "assumptions": new_assumptions,
        "status": "processing",
    }
