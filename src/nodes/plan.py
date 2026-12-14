
import json

from langchain_core.messages import HumanMessage, SystemMessage

from src.config import get_settings
from src.llm import get_llm
from src.prompts.plan import SEARCH_PLAN_PROMPT
from src.schemas import SearchPlan, SearchQuery
from src.state import AgentState


def plan_node(state: AgentState) -> dict:
    """Generate a structured search plan."""

    settings = get_settings()
    request = state["request"]

    context = {
        "hiring_request": request.model_dump(mode="json"),
        "target_postings": settings.target_postings,
        "search_days": settings.search_days,
        "maximum_queries": 3,
    }

    model = get_llm().with_structured_output(SearchPlan)

    result = model.invoke([
        SystemMessage(content=SEARCH_PLAN_PROMPT),
        HumanMessage(content=json.dumps(context)),
    ])

    if not isinstance(result, SearchPlan):
        raise ValueError("Invalid search plan")

    # Preserve the original role as the primary query.
    primary_title = " ".join(
        value for value in [
            request.seniority,
            request.role,
        ] if value
    )

    titles = [primary_title]

    for query in result.queries:
        title = query.title.strip()

        if title:
            titles.append(title)

    # Remove duplicate search titles.
    unique_titles = []
    seen = set()

    for title in titles:
        key = title.casefold()

        if key not in seen:
            seen.add(key)
            unique_titles.append(title)

    # Enforce the original location and search constraints.
    queries = [
        SearchQuery(
            title=title,
            location=request.location,
            country_code=request.country_code,
            days=settings.search_days,
        )
        for title in unique_titles[:3]
    ]

    search_plan = SearchPlan(
        queries=queries,
        target_postings=settings.target_postings,
        rationale=result.rationale,
        assumptions=result.assumptions,
    )

    return {
        "search_plan": search_plan,
        "assumptions": [
            assumption
            for assumption in dict.fromkeys(result.assumptions)
            if assumption not in state.get("assumptions", [])
        ],
        "status": "processing",
    }
