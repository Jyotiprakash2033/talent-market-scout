
from src.reporting.insights import format_amount

from src.schemas import (
    HiringRequest,
    HiringRecommendation,
    JobPosting,
    MarketAnalysis,
)


COUNTRY_CURRENCIES = {
    "in": "INR",
    "us": "USD",
    "gb": "GBP",
    "uk": "GBP",
    "ca": "CAD",
    "au": "AUD",
    "de": "EUR",
    "fr": "EUR",
    "sg": "SGD",
    "ae": "AED",
}


def build_title_recommendation(
    request: HiringRequest,
    analysis: MarketAnalysis,
    postings: list[JobPosting],
) -> HiringRecommendation:

    requested_title = " ".join(
        value
        for value in [
            request.seniority,
            request.role,
        ]
        if value
    ) or "Requested role"

    evidence_ids = sorted({
        posting.id
        for posting in postings
    })

    if not evidence_ids:

        return HiringRecommendation(
            category="job_title",

            recommendation=(
                f"Retain the requested title "
                f"'{requested_title}' until additional "
                f"market evidence is available."
            ),

            rationale=(
                "No relevant postings were available "
                "to support alternative job titles."
            ),

            confidence="Low",

            evidence_count=0,
        )

    observed_titles = ", ".join(
        item.title
        for item in analysis.demand.common_titles[:3]
    )

    return HiringRecommendation(
        category="job_title",

        recommendation=(
            f"Use '{requested_title}' as the primary "
            f"advertised job title. Consider relevant "
            f"market title variants as additional "
            f"search keywords."
        ),

        rationale=(
            f"Observed titles include {observed_titles}. "
            f"Keep the advertised responsibilities "
            f"aligned with the original hiring request."
        ),

        confidence=analysis.confidence.demand.level,

        evidence_count=len(evidence_ids),

        evidence_ids=evidence_ids,
    )


def build_compensation_recommendation(
    request: HiringRequest,
    analysis: MarketAnalysis,
) -> HiringRecommendation:

    compensation = analysis.compensation

    preferred_currency = (
        request.currency
        or COUNTRY_CURRENCIES.get(
            (request.country_code or "").lower()
        )
        or ""
    ).upper().strip()

    selected = next(
        (
            item
            for item in compensation.statistics
            if item.currency == preferred_currency
        ),
        None,
    )

    # Use the only available currency when no
    # preferred currency can be established.
    if (
        selected is None
        and not preferred_currency
        and len(compensation.statistics) == 1
    ):
        selected = compensation.statistics[0]

    if selected is None:

        return HiringRecommendation(
            category="compensation",

            recommendation=(
                "Obtain additional comparable "
                "compensation evidence before setting "
                "an advertised salary range."
            ),

            rationale=(
                "No suitable employer-disclosed "
                "salary benchmark was available "
                "in the relevant currency."
            ),

            confidence="Low",

            evidence_count=0,
        )

    confidence = next(
        (
            item.assessment.level
            for item in analysis.confidence.compensation
            if item.currency == selected.currency
        ),
        "Low",
    )

    evidence_ids = sorted({
        observation.posting_id
        for observation in compensation.observations
        if (
            observation.currency == selected.currency
            and observation.estimated is False
        )
    })

    if confidence == "Low":

        return HiringRecommendation(
            category="compensation",

            recommendation=(
                "Treat available salary observations "
                "as preliminary evidence. Obtain "
                "additional comparable disclosures "
                "before setting a hiring budget."
            ),

            rationale=(
                f"Only {selected.sample_size} comparable "
                f"{selected.currency} salary observations "
                f"were available. Evidence confidence "
                f"is insufficient for a reliable "
                f"salary recommendation."
            ),

            confidence="Low",

            evidence_count=len(evidence_ids),

            evidence_ids=evidence_ids,
        )

    lower = format_amount(
        selected.percentile_25
    )

    upper = format_amount(
        selected.percentile_75
    )

    midpoint = format_amount(
        selected.median
    )

    return HiringRecommendation(
        category="compensation",

        recommendation=(
            f"Use {selected.currency} {lower} to "
            f"{upper} annually as an initial "
            f"compensation positioning benchmark, "
            f"subject to role scope and internal "
            f"pay constraints."
        ),

        rationale=(
            f"The observed median annualised salary "
            f"midpoint is {selected.currency} "
            f"{midpoint}, based on "
            f"{selected.sample_size} comparable "
            f"observations. The recommended benchmark "
            f"uses the observed middle 50%."
        ),

        confidence=confidence,

        evidence_count=len(evidence_ids),

        evidence_ids=evidence_ids,
    )


def build_skills_recommendation(
    analysis: MarketAnalysis,
) -> HiringRecommendation:

    skills = analysis.skills

    top_skills = skills.technical_skills[:5]

    if not top_skills:
        top_skills = skills.non_technical_skills[:3]

    if not top_skills:

        return HiringRecommendation(
            category="skills",

            recommendation=(
                "Define essential skills using the "
                "actual role responsibilities and "
                "obtain additional market evidence."
            ),

            rationale=(
                "No usable skill observations "
                "were available."
            ),

            confidence="Low",

            evidence_count=0,
        )

    skill_names = ", ".join(
        item.skill
        for item in top_skills
    )

    evidence_ids = sorted({
        posting_id
        for item in top_skills
        for posting_id in item.evidence_ids
    })

    return HiringRecommendation(
        category="skills",

        recommendation=(
            f"Consider prioritising {skill_names} "
            f"when defining and reviewing the job "
            f"requirements. Distinguish essential "
            f"skills from desirable skills."
        ),

        rationale=(
            f"These are among the most frequently "
            f"observed skills across "
            f"{skills.analysed_postings} successfully "
            f"analysed postings. Market frequency "
            f"alone does not establish that a skill "
            f"is essential."
        ),

        confidence=analysis.confidence.skills.level,

        evidence_count=len(evidence_ids),

        evidence_ids=evidence_ids,
    )


def build_recommendations(
    request: HiringRequest,
    analysis: MarketAnalysis,
    postings: list[JobPosting],
) -> list[HiringRecommendation]:

    return [
        build_title_recommendation(
            request,
            analysis,
            postings,
        ),

        build_compensation_recommendation(
            request,
            analysis,
        ),

        build_skills_recommendation(
            analysis,
        ),
    ]
