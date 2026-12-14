
from datetime import timedelta, UTC

from src.analysis.confidence import assess_individual_skill

from src.schemas import (
    HiringRequest,
    JobPosting,
    MarketAnalysis,
    MarketInsight,
)


def format_amount(value: float) -> str:
    """Format compensation values consistently."""

    return f"{value:,.2f}".rstrip("0").rstrip(".")


def build_demand_insights(
    analysis: MarketAnalysis,
    postings: list[JobPosting],
) -> list[MarketInsight]:

    demand = analysis.demand
    confidence = analysis.confidence.demand.level

    evidence_ids = sorted({
        posting.id
        for posting in postings
    })

    if not evidence_ids:

        return [
            MarketInsight(
                category="demand",
                title="Insufficient hiring demand evidence",
                finding=(
                    "No relevant postings were collected. "
                    "Hiring demand cannot be assessed "
                    "from the available sample."
                ),
                confidence="Low",
                evidence_count=0,
                evidence_ids=[],
            )
        ]

    insights = [
        MarketInsight(
            category="demand",
            title="Observed hiring demand",
            finding=(
                f"The collected sample contains "
                f"{demand.total_relevant_postings} "
                f"relevant job postings across "
                f"{demand.unique_employers} identifiable "
                f"employers. These figures represent "
                f"observed demand within the sample."
            ),
            confidence=confidence,
            evidence_count=len(evidence_ids),
            evidence_ids=evidence_ids,
        )
    ]

    # Recency findings.
    if demand.postings_with_date:

        cutoff = (
            demand.analysis_timestamp
            - timedelta(days=7)
        )

        recent_ids = []

        for posting in postings:

            created = posting.created_at

            if created is None:
                continue

            if created.tzinfo is None:
                created = created.replace(
                    tzinfo=UTC
                )

            if (
                cutoff <= created
                <= demand.analysis_timestamp
            ):
                recent_ids.append(posting.id)

        recent_ids = sorted(set(recent_ids))

        insights.append(
            MarketInsight(
                category="demand",
                title="Recent hiring activity",
                finding=(
                    f"{demand.postings_last_7_days} "
                    f"postings were published within "
                    f"the last seven days. Valid posting "
                    f"dates were available for "
                    f"{demand.posting_date_coverage_pct:.2f}% "
                    f"of relevant postings."
                ),
                confidence=confidence,
                evidence_count=len(recent_ids),
                evidence_ids=recent_ids,
            )
        )

    # Highlight observed hiring employers.
    if demand.top_employers:

        top = demand.top_employers[:3]

        employer_names = {
            " ".join(item.employer.casefold().split())
            for item in top
        }

        employer_ids = sorted({
            posting.id
            for posting in postings
            if " ".join(
                (posting.company or "").casefold().split()
            ) in employer_names
        })

        employer_text = ", ".join(
            f"{item.employer} ({item.posting_count})"
            for item in top
        )

        insights.append(
            MarketInsight(
                category="demand",
                title="Observed hiring employers",
                finding=(
                    f"Employers with the highest observed "
                    f"posting counts include "
                    f"{employer_text}. Counts reflect "
                    f"the collected sample."
                ),
                confidence=confidence,
                evidence_count=len(employer_ids),
                evidence_ids=employer_ids,
            )
        )

    return insights


def build_compensation_insights(
    analysis: MarketAnalysis,
) -> list[MarketInsight]:

    compensation = analysis.compensation

    confidence_map = {
        item.currency: item.assessment.level
        for item in analysis.confidence.compensation
    }

    if not compensation.statistics:

        return [
            MarketInsight(
                category="compensation",
                title="Limited compensation evidence",
                finding=(
                    f"Employer-disclosed salary coverage "
                    f"was {compensation.disclosure_rate_pct:.2f}%. "
                    f"No comparable employer-disclosed "
                    f"salary observations were available. "
                    f"A reliable salary benchmark cannot "
                    f"be established from this sample."
                ),
                confidence="Low",
                evidence_count=0,
                evidence_ids=[],
            )
        ]

    insights = []

    for stats in compensation.statistics:

        evidence_ids = sorted({
            observation.posting_id
            for observation in compensation.observations
            if (
                observation.currency == stats.currency
                and observation.estimated is False
            )
        })

        insights.append(
            MarketInsight(
                category="compensation",
                title=(
                    f"Advertised compensation "
                    f"({stats.currency})"
                ),
                finding=(
                    f"The median annualised salary "
                    f"midpoint is {stats.currency} "
                    f"{format_amount(stats.median)}. "
                    f"The middle 50% ranges from "
                    f"{format_amount(stats.percentile_25)} "
                    f"to "
                    f"{format_amount(stats.percentile_75)} "
                    f"{stats.currency} annually, based on "
                    f"{stats.sample_size} comparable "
                    f"salary observations. Overall "
                    f"employer-disclosed salary coverage "
                    f"is "
                    f"{compensation.disclosure_rate_pct:.2f}%."
                ),
                confidence=confidence_map.get(
                    stats.currency,
                    "Low",
                ),
                evidence_count=len(evidence_ids),
                evidence_ids=evidence_ids,
            )
        )

    return insights


def build_skill_insights(
    analysis: MarketAnalysis,
) -> list[MarketInsight]:

    skills = analysis.skills

    insights = []

    categories = [
        (
            "Technical",
            skills.technical_skills[:5],
        ),
        (
            "Non-technical",
            skills.non_technical_skills[:3],
        ),
    ]

    for label, frequencies in categories:

        for skill in frequencies:

            confidence = assess_individual_skill(
                skill,
                skills.extraction_coverage_pct,
            )

            insights.append(
                MarketInsight(
                    category="skills",
                    title=f"{label} skill: {skill.skill}",
                    finding=(
                        f"{skill.skill} appears in "
                        f"{skill.posting_count} of "
                        f"{skills.analysed_postings} "
                        f"successfully analysed postings "
                        f"({skill.percentage:.2f}%)."
                    ),
                    confidence=confidence.level,
                    evidence_count=skill.posting_count,
                    evidence_ids=skill.evidence_ids,
                )
            )

    if not insights:

        insights.append(
            MarketInsight(
                category="skills",
                title="Insufficient skill evidence",
                finding=(
                    "No relevant postings were successfully "
                    "analysed for skill requirements."
                    if skills.analysed_postings == 0
                    else
                    "No usable skill observations were identified "
                    "in the successfully analysed postings. "
                    "Skill requirements cannot be reliably inferred "
                    "from the collected evidence."
                ),
                confidence="Low",
                evidence_count=0,
                evidence_ids=[],
            )
        )

    return insights


def build_market_insights(
    analysis: MarketAnalysis,
    postings: list[JobPosting],
) -> list[MarketInsight]:

    return (
        build_demand_insights(
            analysis,
            postings,
        )
        + build_compensation_insights(
            analysis,
        )
        + build_skill_insights(
            analysis,
        )
    )


def build_brief_summary(
    request: HiringRequest,
    analysis: MarketAnalysis,
) -> str:
    """Generate a three-sentence evidence-based summary."""

    demand = analysis.demand
    compensation = analysis.compensation
    skills = analysis.skills

    role = " ".join(
        value
        for value in [
            request.seniority,
            request.role,
        ]
        if value
    ) or "Requested role"

    location = request.location or "requested market"

    overall_confidence = (
        analysis.confidence.overall.level.lower()
    )

    # Explicit fallback when no relevant evidence exists.
    if demand.total_relevant_postings == 0:

        return (
            f"No relevant postings were retrieved for "
            f"{role} in {location} within the "
            f"configured search limits. "
            f"Available evidence is insufficient to "
            f"assess hiring demand, compensation "
            f"or skill requirements. "
            f"Overall report confidence is low, "
            f"and the absence of collected postings "
            f"does not establish an absence of "
            f"market demand."
        )

    posting_label = (
        "posting"
        if demand.total_relevant_postings == 1
        else "postings"
    )

    employer_label = (
        "employer"
        if demand.unique_employers == 1
        else "employers"
    )

    sentence_one = (
        f"The collected sample for {role} in "
        f"{location} contains "
        f"{demand.total_relevant_postings} relevant "
        f"{posting_label} across "
        f"{demand.unique_employers} identifiable "
        f"{employer_label}."
    )

    top_skills = skills.technical_skills[:3]

    if top_skills:

        names = ", ".join(
            item.skill
            for item in top_skills
        )

        sentence_two = (
            f"The leading observed technical "
            f"requirements include {names}."
        )

    elif skills.analysed_postings == 0:

        sentence_two = (
            "No postings were successfully analysed "
            "for skill requirements."
        )

    else:

        sentence_two = (
            "Usable technical skill evidence "
            "is unavailable."
        )

    currency_count = len(
        compensation.statistics
    )

    if currency_count == 1:

        currency = (
            compensation.statistics[0].currency
        )

        sentence_three = (
            f"Comparable compensation evidence "
            f"is available in {currency}, with "
            f"{overall_confidence} overall "
            f"report confidence."
        )

    elif currency_count > 1:

        sentence_three = (
            f"Comparable compensation evidence "
            f"is available in {currency_count} "
            f"separate currency groups, with "
            f"{overall_confidence} overall "
            f"report confidence."
        )

    else:

        sentence_three = (
            "Comparable employer-disclosed compensation "
            "is unavailable, limiting salary guidance; "
            f"overall report confidence is "
            f"{overall_confidence}."
        )

    return f"{sentence_one} {sentence_two} {sentence_three}"
