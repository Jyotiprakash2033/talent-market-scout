
import math

from collections import defaultdict
from statistics import median

from src.schemas import (
    CompensationAnalysis,
    JobPosting,
    PostingExtraction,
    SalaryObservation,
    SalaryStatistics,
)


ANNUAL_FACTORS = {
    "hourly": 2080,
    "daily": 260,
    "weekly": 52,
    "monthly": 12,
    "annual": 1,
}


def percentile(
    values: list[float],
    fraction: float,
) -> float:
    """Calculate an inclusive interpolated percentile."""

    if not values:
        raise ValueError("Empty percentile dataset")

    ordered = sorted(values)

    position = (len(ordered) - 1) * fraction

    lower = math.floor(position)
    upper = math.ceil(position)

    if lower == upper:
        return ordered[lower]

    weight = position - lower

    return (
        ordered[lower]
        + weight * (
            ordered[upper] - ordered[lower]
        )
    )


def valid_bounds(
    minimum: float | None,
    maximum: float | None,
) -> bool:

    values = [
        value
        for value in (minimum, maximum)
        if value is not None
    ]

    if not values:
        return False

    if any(
        not math.isfinite(value) or value <= 0
        for value in values
    ):
        return False

    if (
        minimum is not None
        and maximum is not None
        and minimum > maximum
    ):
        return False

    return True


def build_observation(
    posting_id,
    minimum,
    maximum,
    currency,
    period,
    source,
    estimated,
) -> SalaryObservation | None:

    if not valid_bounds(minimum, maximum):
        return None

    # One-sided ranges cannot produce a midpoint.
    if minimum is None or maximum is None:
        return None

    currency = (currency or "").strip().upper()

    if (
        len(currency) != 3
        or not currency.isascii()
        or not currency.isalpha()
    ):
        return None

    factor = ANNUAL_FACTORS.get(period)

    if factor is None:
        return None

    annual_min = minimum * factor
    annual_max = maximum * factor

    midpoint = annual_min / 2 + annual_max / 2

    if not all(
        math.isfinite(value)
        for value in (
            annual_min,
            annual_max,
            midpoint,
        )
    ):
        return None

    return SalaryObservation(
        posting_id=posting_id,
        currency=currency,
        annual_min=annual_min,
        annual_max=annual_max,
        annual_midpoint=midpoint,
        source=source,
        estimated=estimated,
    )


def analyse_compensation(
    postings: list[JobPosting],
    extractions: list[PostingExtraction],
) -> CompensationAnalysis:

    extraction_map = {
        item.posting_id: item
        for item in extractions
    }

    observations = []
    disclosed_count = 0

    seen_ids = set()
    limitations = []

    for posting in postings:

        if posting.id in seen_ids:
            continue

        seen_ids.add(posting.id)

        extraction = extraction_map.get(
            posting.id
        )

        extracted_salary = (
            extraction.salary
            if extraction is not None
            else None
        )

        observation = None

        # Prefer explicit compensation from the
        # original posting text.
        if extracted_salary is not None:

            salary = extracted_salary

            if valid_bounds(
                salary.salary_min,
                salary.salary_max,
            ):
                disclosed_count += 1

                observation = build_observation(
                    posting_id=posting.id,
                    minimum=salary.salary_min,
                    maximum=salary.salary_max,
                    currency=salary.currency,
                    period=salary.salary_period,
                    source=salary.source,
                    estimated=False,
                )

        # Fall back to provider fields only when
        # no extracted salary is available.
        elif valid_bounds(
            posting.salary_min,
            posting.salary_max,
        ):

            if posting.salary_is_predicted is False:
                disclosed_count += 1

            observation = build_observation(
                posting_id=posting.id,
                minimum=posting.salary_min,
                maximum=posting.salary_max,
                currency=posting.currency,
                period=posting.salary_period,
                source="provider",
                estimated=posting.salary_is_predicted,
            )

        if observation is not None:
            observations.append(observation)

    # Keep estimated and unverified salaries separate
    # from employer-disclosed salary statistics.
    groups = defaultdict(list)

    for observation in observations:

        if observation.estimated is False:

            groups[observation.currency].append(
                observation.annual_midpoint
            )

    statistics = []

    for currency, values in sorted(groups.items()):

        statistics.append(
            SalaryStatistics(
                currency=currency,
                sample_size=len(values),
                minimum=round(min(values), 2),
                maximum=round(max(values), 2),
                median=round(median(values), 2),
                percentile_25=round(
                    percentile(values, 0.25), 2
                ),
                percentile_75=round(
                    percentile(values, 0.75), 2
                ),
            )
        )

    total = len(seen_ids)

    estimated_count = sum(
        item.estimated is True
        for item in observations
    )

    unverified_count = sum(
        item.estimated is None
        for item in observations
    )

    disclosure_rate = (
        round(disclosed_count / total * 100, 2)
        if total
        else 0.0
    )

    if not statistics:

        limitations.append(
            "No comparable employer-disclosed salary "
            "observations were available."
        )

    if disclosure_rate < 30:

        limitations.append(
            "Salary disclosure is limited; compensation "
            "findings may not represent the wider market."
        )

    if estimated_count or unverified_count:

        limitations.append(
            "Estimated and unverified provider salaries "
            "are excluded from employer-disclosed "
            "salary statistics."
        )

    if len(statistics) > 1:

        limitations.append(
            "Multiple currencies were analysed separately; "
            "no currency conversion was performed."
        )

    if any(
        item.sample_size < 5
        for item in statistics
    ):
        limitations.append(
            "Some salary groups contain fewer than "
            "five comparable observations."
        )

    limitations.extend([
        "Salary ranges are represented by their midpoints.",
        "One-sided salary ranges are excluded from "
        "midpoint statistics.",
        "Annualisation assumes 2080 hours, 260 working "
        "days or 52 weeks per year where applicable.",
    ])

    return CompensationAnalysis(
        total_relevant_postings=total,

        postings_with_disclosed_salary=disclosed_count,

        disclosure_rate_pct=disclosure_rate,

        valid_salary_observations=len(observations),

        estimated_salary_observations=estimated_count,

        unverified_salary_observations=unverified_count,

        statistics=statistics,

        observations=observations,

        limitations=limitations,
    )
