
from src.schemas import (
    CompensationAnalysis,
    CompensationConfidence,
    ConfidenceAssessment,
    DemandAnalysis,
    MarketConfidence,
    SkillsAnalysis,
    SkillFrequency,
)


CONFIDENCE_RANK = {
    "Low": 0,
    "Medium": 1,
    "High": 2,
}


def assess_confidence(
    evidence_count: int,
    coverage_pct: float,
    high_count: int,
    medium_count: int,
    high_coverage: float,
    medium_coverage: float,
    context: str,
) -> ConfidenceAssessment:
    """Assign confidence using deterministic thresholds."""

    if (
        evidence_count >= high_count
        and coverage_pct >= high_coverage
    ):
        level = "High"

    elif (
        evidence_count >= medium_count
        and coverage_pct >= medium_coverage
    ):
        level = "Medium"

    else:
        level = "Low"

    return ConfidenceAssessment(
        level=level,
        evidence_count=evidence_count,
        coverage_pct=round(coverage_pct, 2),
        reason=(
            f"{context}: {evidence_count} supporting "
            f"observations with {coverage_pct:.2f}% "
            f"evidence coverage."
        ),
    )


def assess_demand(
    demand: DemandAnalysis,
) -> ConfidenceAssessment:

    coverage = min(
        demand.employer_coverage_pct,
        demand.posting_date_coverage_pct,
    )

    return assess_confidence(
        evidence_count=demand.total_relevant_postings,
        coverage_pct=coverage,
        high_count=50,
        medium_count=15,
        high_coverage=80,
        medium_coverage=50,
        context="Demand and employer analysis",
    )


def assess_compensation(
    compensation: CompensationAnalysis,
) -> list[CompensationConfidence]:

    assessments = []

    total = compensation.total_relevant_postings

    for stats in compensation.statistics:

        # Use comparable observations in this currency,
        # rather than disclosure across all currencies.
        coverage = (
            stats.sample_size / total * 100
            if total
            else 0.0
        )

        assessment = assess_confidence(
            evidence_count=stats.sample_size,
            coverage_pct=coverage,
            high_count=20,
            medium_count=5,
            high_coverage=40,
            medium_coverage=15,
            context=f"{stats.currency} compensation",
        )

        assessments.append(
            CompensationConfidence(
                currency=stats.currency,
                assessment=assessment,
            )
        )

    return assessments


def assess_skills(
    skills: SkillsAnalysis,
) -> ConfidenceAssessment:

    return assess_confidence(
        evidence_count=skills.analysed_postings,
        coverage_pct=skills.extraction_coverage_pct,
        high_count=50,
        medium_count=15,
        high_coverage=90,
        medium_coverage=70,
        context="Skill requirements analysis",
    )


def assess_individual_skill(
    skill: SkillFrequency,
    extraction_coverage_pct: float,
) -> ConfidenceAssessment:

    return assess_confidence(
        evidence_count=skill.posting_count,
        coverage_pct=extraction_coverage_pct,
        high_count=20,
        medium_count=5,
        high_coverage=90,
        medium_coverage=70,
        context=f"{skill.skill} demand",
    )


def analyse_confidence(
    demand: DemandAnalysis,
    compensation: CompensationAnalysis,
    skills: SkillsAnalysis,
) -> MarketConfidence:

    demand_confidence = assess_demand(demand)

    compensation_confidence = assess_compensation(
        compensation
    )

    skills_confidence = assess_skills(skills)

    levels = [
        demand_confidence.level,
        skills_confidence.level,
    ]

    if compensation_confidence:

        levels.extend(
            item.assessment.level
            for item in compensation_confidence
        )

    else:
        # Missing compensation limits the
        # completeness of the overall market report.
        levels.append("Low")

    overall_level = min(
        levels,
        key=lambda level: CONFIDENCE_RANK[level],
    )

    overall_coverage = min(
        demand_confidence.coverage_pct,
        skills_confidence.coverage_pct,
        max(
            (
                item.assessment.coverage_pct
                for item in compensation_confidence
            ),
            default=0.0,
        ),
    )

    return MarketConfidence(
        demand=demand_confidence,

        compensation=compensation_confidence,

        skills=skills_confidence,

        overall=ConfidenceAssessment(
            level=overall_level,
            evidence_count=demand.total_relevant_postings,
            coverage_pct=overall_coverage,
            reason=(
                "Overall report confidence uses the "
                "weakest major evidence category. "
                "Missing compensation limits report "
                "completeness. Confidence is heuristic "
                "and does not measure candidate supply."
            ),
        ),
    )
