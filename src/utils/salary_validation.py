
"""
Deterministic validation of salary information extracted by an LLM.

The validator accepts explicitly supported salary expressions.
Ambiguous or unsupported expressions are rejected conservatively.
"""

import math
import re
from dataclasses import dataclass


@dataclass(frozen=True)
class ParsedSalary:

    minimum: float | None
    maximum: float | None
    currency: str
    period: str


CURRENCY_MAP = {
    "inr": "INR",
    "₹": "INR",
    "rs": "INR",
    "rs.": "INR",
    "usd": "USD",
    "us$": "USD",
    "gbp": "GBP",
    "£": "GBP",
    "eur": "EUR",
    "€": "EUR",
    "cad": "CAD",
    "ca$": "CAD",
    "aud": "AUD",
    "au$": "AUD",
    "sgd": "SGD",
    "aed": "AED",
}


MULTIPLIERS = {
    "": 1,
    "k": 1_000,
    "thousand": 1_000,
    "lakh": 100_000,
    "lakhs": 100_000,
    "lac": 100_000,
    "lacs": 100_000,
    "lpa": 100_000,
    "crore": 10_000_000,
    "crores": 10_000_000,
    "million": 1_000_000,
    "m": 1_000_000,
}


PERIOD_MAP = {
    "hour": "hourly",
    "hr": "hourly",
    "hourly": "hourly",
    "day": "daily",
    "daily": "daily",
    "week": "weekly",
    "weekly": "weekly",
    "month": "monthly",
    "mo": "monthly",
    "monthly": "monthly",
    "year": "annual",
    "yr": "annual",
    "annum": "annual",
    "annual": "annual",
    "annually": "annual",
    "yearly": "annual",
}


CURRENCY_PATTERN = (
    r"INR|USD|GBP|EUR|CAD|AUD|SGD|AED|"
    r"US\$|CA\$|AU\$|Rs\.?|₹|£|€"
)

NUMBER_PATTERN = (
    r"(?:\d{1,3}(?:,\d{2})*,\d{3}"
    r"|\d{1,3}(?:,\d{3})+|\d+)"
    r"(?:\.\d+)?"
)

SCALE_PATTERN = (
    r"thousand|million|crores?|lakhs?|lacs?|lpa|k|m"
)

PERIOD_PATTERN = (
    r"hourly|daily|weekly|monthly|annually|annual|yearly|"
    r"hour|hr|day|week|month|mo|year|yr|annum"
)


SALARY_PATTERN = re.compile(
    rf"""
    ^
    (?:
        (?:base\s+salary|salary|pay|compensation|
           annual\s+salary|monthly\s+salary)
        \s*[:=]?\s*
    )?
    (?P<bound>up\s+to|from|at\s+least|starting\s+at)?
    \s*
    (?P<currency1>{CURRENCY_PATTERN})?
    \s*
    (?P<amount1>{NUMBER_PATTERN})
    \s*
    (?P<scale1>{SCALE_PATTERN})?
    \s*
    (?:
        (?:-|–|—|to)
        \s*
        (?P<currency2>{CURRENCY_PATTERN})?
        \s*
        (?P<amount2>{NUMBER_PATTERN})
        \s*
        (?P<scale2>{SCALE_PATTERN})?
    )?
    \s*
    (?P<currency3>{CURRENCY_PATTERN})?
    \s*
    (?:
        (?:per\s+|/|a\s+)?
        (?P<period>{PERIOD_PATTERN})
    )?
    \s*[.]?
    $
    """,
    re.IGNORECASE | re.VERBOSE,
)


def normalize_amount(
    amount: str,
    scale: str | None,
) -> float:

    numeric_value = float(
        amount.replace(",", "")
    )

    multiplier = MULTIPLIERS[
        (scale or "").lower()
    ]

    return numeric_value * multiplier


def parse_salary_evidence(
    evidence_text: str,
) -> ParsedSalary | None:

    text = " ".join(
        evidence_text.split()
    )

    match = SALARY_PATTERN.fullmatch(text)

    if match is None:
        return None

    fields = match.groupdict()

    scale1 = fields["scale1"]
    scale2 = fields["scale2"]

    # A shared suffix applies to both ends:
    # 6-10 LPA or USD 100-150k.
    if fields["amount2"]:

        if scale1 is None and scale2:

            scale1 = scale2

        elif scale1 and scale2 is None:

            scale2 = scale1

    scales = {
        scale.lower()
        for scale in (scale1, scale2)
        if scale
    }

    currencies = {
        CURRENCY_MAP[value.lower()]
        for value in (
            fields["currency1"],
            fields["currency2"],
            fields["currency3"],
        )
        if value
    }

    # LPA means lakhs per annum.
    if "lpa" in scales:
        currencies.add("INR")

    if len(currencies) != 1:
        return None

    currency = next(iter(currencies))

    period_text = fields["period"]

    period = (
        PERIOD_MAP[period_text.lower()]
        if period_text
        else None
    )

    if "lpa" in scales:

        if period not in {None, "annual"}:
            return None

        period = "annual"

    if period is None:

        lower_text = text.lower()

        if lower_text.startswith("annual salary"):
            period = "annual"

        elif lower_text.startswith("monthly salary"):
            period = "monthly"

    if period is None:
        return None

    # Reject contradictory explicit period labels.
    if (
        text.lower().startswith("annual salary")
        and period != "annual"
    ):
        return None

    if (
        text.lower().startswith("monthly salary")
        and period != "monthly"
    ):
        return None

    try:

        amount1 = normalize_amount(
            fields["amount1"],
            scale1,
        )

        amount2 = (
            normalize_amount(
                fields["amount2"],
                scale2,
            )
            if fields["amount2"]
            else None
        )

    except (ValueError, OverflowError, KeyError):

        return None

    for amount in (amount1, amount2):

        if amount is not None:

            if not math.isfinite(amount) or amount <= 0:
                return None

    bound = (
        fields["bound"].lower()
        if fields["bound"]
        else None
    )

    if amount2 is not None:

        if bound or amount2 < amount1:
            return None

        minimum = amount1
        maximum = amount2

    elif bound == "up to":

        minimum = None
        maximum = amount1

    elif bound in {
        "from",
        "at least",
        "starting at",
    }:

        minimum = amount1
        maximum = None

    else:

        minimum = amount1
        maximum = amount1

    return ParsedSalary(
        minimum=minimum,
        maximum=maximum,
        currency=currency,
        period=period,
    )


def amounts_match(
    extracted: float | None,
    expected: float | None,
) -> bool:

    if extracted is None or expected is None:

        return extracted is None and expected is None

    if not math.isfinite(extracted):
        return False

    return math.isclose(
        extracted,
        expected,
        rel_tol=0,
        abs_tol=0.01,
    )


def validate_salary_values(
    evidence_text: str,
    salary_min: float | None,
    salary_max: float | None,
    currency: str | None,
    salary_period: str,
) -> bool:

    parsed = parse_salary_evidence(
        evidence_text
    )

    if parsed is None:
        return False

    normalized_currency = (
        currency.strip().upper()
        if currency
        else None
    )

    normalized_period = (
        salary_period.strip().lower()
    )

    return (
        amounts_match(
            salary_min,
            parsed.minimum,
        )
        and amounts_match(
            salary_max,
            parsed.maximum,
        )
        and normalized_currency == parsed.currency
        and normalized_period == parsed.period
    )
