
from collections import Counter
from datetime import datetime, timedelta, timezone

from src.schemas import (
    DemandAnalysis,
    EmployerCount,
    JobPosting,
    TitleCount,
)


def percentage(
    numerator: int,
    denominator: int,
) -> float:

    if denominator == 0:
        return 0.0

    return round(
        numerator / denominator * 100,
        2,
    )


def normalize_name(value: str) -> str:

    return " ".join(
        value.casefold().split()
    )


def analyse_demand(
    postings: list[JobPosting],
    now: datetime | None = None,
) -> DemandAnalysis:
    """Calculate demand metrics from relevant postings."""

    now = now or datetime.now(timezone.utc)

    if now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)

    total = len(postings)

    employer_counts = Counter()
    title_counts = Counter()

    employer_names = {}
    title_names = {}

    postings_with_employer = 0
    postings_with_date = 0

    last_7_days = 0
    last_30_days = 0

    cutoff_7 = now - timedelta(days=7)
    cutoff_30 = now - timedelta(days=30)

    unknown_employers = {
        "",
        "unknown",
        "confidential",
        "not disclosed",
        "n/a",
        "none",
    }

    for posting in postings:

        # Employer aggregation.
        employer = (posting.company or "").strip()

        employer_key = normalize_name(employer)

        if employer_key not in unknown_employers:

            postings_with_employer += 1

            employer_counts[employer_key] += 1

            employer_names.setdefault(
                employer_key,
                employer,
            )

        # Job title aggregation.
        title = posting.title.strip()

        if title:

            title_key = normalize_name(title)

            title_counts[title_key] += 1

            title_names.setdefault(
                title_key,
                title,
            )

        # Posting recency.
        created = posting.created_at

        if created is not None:

            if created.tzinfo is None:
                created = created.replace(
                    tzinfo=timezone.utc
                )

            # Future dates are treated as invalid.
            if created > now:
                continue

            postings_with_date += 1

            if created >= cutoff_7:
                last_7_days += 1

            if created >= cutoff_30:
                last_30_days += 1

    top_employers = [
        EmployerCount(
            employer=employer_names[key],
            posting_count=count,
        )
        for key, count in sorted(
            employer_counts.items(),
            key=lambda item: (-item[1], item[0]),
        )[:10]
    ]

    common_titles = [
        TitleCount(
            title=title_names[key],
            posting_count=count,
        )
        for key, count in sorted(
            title_counts.items(),
            key=lambda item: (-item[1], item[0]),
        )[:10]
    ]

    return DemandAnalysis(
        total_relevant_postings=total,

        unique_employers=len(employer_counts),

        postings_with_employer=postings_with_employer,

        employer_coverage_pct=percentage(
            postings_with_employer,
            total,
        ),

        top_employers=top_employers,

        common_titles=common_titles,

        postings_last_7_days=last_7_days,

        postings_last_30_days=last_30_days,

        postings_with_date=postings_with_date,

        posting_date_coverage_pct=percentage(
            postings_with_date,
            total,
        ),

        analysis_timestamp=now,
    )
