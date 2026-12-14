
from src.schemas import MarketReport


def validate_report(report: MarketReport) -> None:
    """Validate report categories, counts and evidence references."""

    evidence_ids = {
        item.posting_id
        for item in report.evidence
    }

    if len(evidence_ids) != len(report.evidence):
        raise ValueError(
            "Duplicate evidence registry entries"
        )

    required_insights = {
        "demand",
        "compensation",
        "skills",
    }

    actual_insights = {
        item.category
        for item in report.market_insights
    }

    if actual_insights != required_insights:
        raise ValueError(
            "Missing required market insight categories"
        )

    required_recommendations = {
        "job_title",
        "compensation",
        "skills",
    }

    actual_recommendations = {
        item.category
        for item in report.hiring_recommendations
    }

    if (
        actual_recommendations != required_recommendations
        or len(report.hiring_recommendations) != 3
    ):
        raise ValueError(
            "Invalid hiring recommendation categories"
        )

    items = (
        report.market_insights
        + report.hiring_recommendations
    )

    for item in items:

        identifiers = set(item.evidence_ids)

        if not identifiers.issubset(evidence_ids):
            raise ValueError(
                "Unknown supporting evidence identifier"
            )

        if len(identifiers) != len(item.evidence_ids):
            raise ValueError(
                "Duplicate supporting evidence identifiers"
            )

        if item.evidence_count != len(identifiers):
            raise ValueError(
                "Supporting evidence count mismatch"
            )

    analysis = report.market_analysis
    notes = report.run_notes

    if (
        analysis.demand.total_relevant_postings
        != len(evidence_ids)
    ):
        raise ValueError(
            "Demand and evidence registry count mismatch"
        )

    if notes.relevant_postings != len(evidence_ids):
        raise ValueError(
            "Run notes and evidence count mismatch"
        )

    if notes.total_collected_postings < notes.relevant_postings:
        raise ValueError(
            "Relevant count exceeds collected postings"
        )

    if notes.analysed_postings > notes.relevant_postings:
        raise ValueError(
            "Analysed count exceeds relevant postings"
        )

    if (
        notes.analysed_postings
        != analysis.skills.analysed_postings
    ):
        raise ValueError(
            "Skill extraction count mismatch"
        )

    if (
        analysis.compensation.total_relevant_postings
        != notes.relevant_postings
    ):
        raise ValueError(
            "Compensation analysis count mismatch"
        )

    if (
        analysis.skills.total_relevant_postings
        != notes.relevant_postings
    ):
        raise ValueError(
            "Skills analysis count mismatch"
        )

    for observation in analysis.compensation.observations:

        if observation.posting_id not in evidence_ids:
            raise ValueError(
                "Unknown compensation evidence identifier"
            )

    frequencies = (
        analysis.skills.technical_skills
        + analysis.skills.non_technical_skills
    )

    for skill in frequencies:

        identifiers = set(skill.evidence_ids)

        if len(identifiers) != len(skill.evidence_ids):

            raise ValueError(
                "Duplicate skill evidence identifiers"
            )

        if skill.posting_count > analysis.skills.analysed_postings:

            raise ValueError(
                "Skill count exceeds analysed postings"
            )

        if not identifiers.issubset(evidence_ids):
            raise ValueError(
                "Unknown skill evidence identifier"
            )

        if skill.posting_count != len(identifiers):
            raise ValueError(
                "Skill evidence count mismatch"
            )

        expected_percentage = (
            round(
                skill.posting_count
                / analysis.skills.analysed_postings
                * 100,
                2,
            )
            if analysis.skills.analysed_postings
            else 0.0
        )

        if abs(
            skill.percentage - expected_percentage
        ) > 0.01:

            raise ValueError(
                "Skill percentage mismatch"
            )
