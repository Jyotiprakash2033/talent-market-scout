
import json

from langchain_core.messages import HumanMessage, SystemMessage

from src.config import get_settings
from src.llm import get_llm
from src.prompts.broaden import BROADEN_SYSTEM_PROMPT
from src.schemas import SearchPlan, SearchQuery
from src.state import AgentState


def broaden_node(state: AgentState) -> dict:
    """Expand the search while preserving hiring requirements."""

    settings = get_settings()
    request = state["request"]
    previous_plan = state["search_plan"]

    retry_count = state.get("search_retry_count", 0)

    if retry_count >= settings.max_search_retries:
        return {}

    next_retry = retry_count + 1

    expanded_days = settings.search_days * (
        next_retry + 1
    )

    context = {
        "hiring_request": request.model_dump(mode="json"),
        "previous_plan": previous_plan.model_dump(mode="json"),
        "search_history": state.get("search_history", []),
        "relevant_postings": len(
            state.get("relevant_postings", [])
        ),
        "minimum_postings": settings.min_postings,
        "expanded_days": expanded_days,
        "expansion_attempt": next_retry,
    }

    warnings = []

    try:
        model = get_llm().with_structured_output(
            SearchPlan
        )

        result = model.invoke([
            SystemMessage(
                content=BROADEN_SYSTEM_PROMPT
            ),
            HumanMessage(
                content=json.dumps(context)
            ),
        ])

        if not isinstance(result, SearchPlan):
            raise ValueError("Invalid expanded search plan")

        proposed_queries = result.queries
        rationale = result.rationale

    except Exception as error:

        # Deterministic fallback when the LLM fails.
        proposed_queries = previous_plan.queries

        rationale = (
            "Expanded the date window using the "
            "previous search titles."
        )

        warnings.append(
            f"Search planning fallback used: "
            f"{type(error).__name__}"
        )

    primary_title = " ".join(
        value for value in [
            request.seniority,
            request.role,
        ] if value
    )

    titles = [primary_title]

    titles.extend(
        query.title.strip()
        for query in proposed_queries
        if query.title.strip()
    )

    queries = []
    seen = set()

    for title in titles:

        key = title.casefold()

        if key in seen:
            continue

        seen.add(key)

        queries.append(
            SearchQuery(
                title=title,
                location=request.location,
                country_code=request.country_code,
                days=expanded_days,
            )
        )

        if len(queries) == 3:
            break

    plan = SearchPlan(
        queries=queries,
        target_postings=previous_plan.target_postings,
        rationale=rationale,
        assumptions=[
            f"Expanded posting date window to "
            f"{expanded_days} days."
        ],
    )

    return {
        "search_plan": plan,
        "search_retry_count": next_retry,
        "assumptions": plan.assumptions,
        "warnings": warnings,
        "status": "processing",
    }
