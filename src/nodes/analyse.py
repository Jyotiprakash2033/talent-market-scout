
from src.analysis.demand import analyse_demand
from src.analysis.compensation import analyse_compensation
from src.analysis.skills import analyse_skills
from src.analysis.confidence import analyse_confidence

from src.config import get_settings
from src.schemas import MarketAnalysis
from src.state import AgentState


def analyse_node(state: AgentState) -> dict:
    """Calculate market statistics and evidence confidence."""

    settings = get_settings()

    postings = state.get("relevant_postings", [])

    extractions = state.get("extracted_postings", [])

    # Calculate independent market statistics.
    demand = analyse_demand(postings)

    compensation = analyse_compensation(
        postings,
        extractions,
    )

    skills = analyse_skills(
        postings,
        extractions,
    )

    confidence = analyse_confidence(
        demand=demand,
        compensation=compensation,
        skills=skills,
    )

    limitations = [
        "The analysis represents a sample of retrieved "
        "job postings, not the entire labour market.",

        "Job postings measure observed employer demand, "
        "not candidate availability or actual time-to-hire.",

        "Confidence levels are heuristic assessments "
        "of evidence coverage and sample size.",
    ]

    if not postings:

        limitations.append(
            "No relevant market evidence was available."
        )

    elif len(postings) < settings.min_postings:

        limitations.append(
            f"Only {len(postings)} relevant postings "
            f"were collected against a minimum target "
            f"of {settings.min_postings}."
        )

    if state.get("search_retry_count", 0) > 0:

        limitations.append(
            "The search was broadened to improve "
            "evidence coverage. The accepted posting "
            "date window may exceed the original window."
        )

    if state.get("errors"):

        limitations.append(
            "One or more processing errors occurred. "
            "The analysis uses the available evidence."
        )

    limitations.extend(compensation.limitations)

    limitations.extend(skills.limitations)

    # Preserve order while removing repeated limitations.
    limitations = list(dict.fromkeys(limitations))

    analysis = MarketAnalysis(
        demand=demand,
        compensation=compensation,
        skills=skills,
        confidence=confidence,
        limitations=limitations,
    )

    return {
        "market_analysis": analysis,
        "status": "processing",
    }
