
from src.schemas import (
    HiringOutlook,
    MarketAnalysis,
)


def build_hiring_outlook(
    analysis: MarketAnalysis,
) -> HiringOutlook:
    """Generate a directional, demand-based outlook."""

    demand = analysis.demand

    confidence = analysis.confidence.demand.level

    limitations = [
        "Job postings measure observed employer demand "
        "rather than available candidate supply.",

        "Actual hiring difficulty, applicant quality "
        "and time-to-hire are not directly measured.",

        "The outlook uses heuristic competition "
        "thresholds rather than a calibrated "
        "labour market prediction model.",
    ]

    if confidence == "Low":

        return HiringOutlook(
            classification="Competitive",

            reason=(
                "Competitive is used as a cautious "
                "planning default because the available "
                "demand evidence is insufficient to "
                "establish the actual competitive "
                "conditions."
            ),

            confidence="Low",

            limitations=limitations,
        )

    recent_share = (
        demand.postings_last_7_days
        / demand.postings_with_date
        if demand.postings_with_date
        else 0.0
    )

    # Strong observed employer competition.
    if (
        demand.total_relevant_postings >= 50
        and demand.unique_employers >= 25
        and recent_share >= 0.50
    ):

        classification = "Hard to fill"

        reason = (
            f"The sample contains "
            f"{demand.total_relevant_postings} "
            f"relevant postings across "
            f"{demand.unique_employers} identifiable "
            f"employers, with "
            f"{recent_share * 100:.2f}% of dated "
            f"postings published within seven days. "
            f"This suggests substantial observed "
            f"employer competition, although actual "
            f"candidate scarcity is unknown."
        )

    # Lower observed employer competition.
    elif (
        demand.unique_employers <= 5
        and recent_share < 0.25
    ):

        classification = "Favourable"

        reason = (
            f"The collected sample contains "
            f"{demand.unique_employers} identifiable "
            f"employers, with "
            f"{recent_share * 100:.2f}% of dated "
            f"postings published within seven days. "
            f"Observed employer competition appears "
            f"relatively limited within this sample, "
            f"but candidate availability remains unknown."
        )

    else:

        classification = "Competitive"

        reason = (
            f"The sample contains "
            f"{demand.total_relevant_postings} "
            f"relevant postings across "
            f"{demand.unique_employers} identifiable "
            f"employers. Observed hiring activity "
            f"supports planning for employer competition, "
            f"but does not establish actual "
            f"candidate scarcity."
        )

    # Demand evidence alone cannot establish
    # actual hiring difficulty with high confidence.
    return HiringOutlook(
        classification=classification,

        reason=reason,

        confidence="Medium",

        limitations=limitations,
    )
