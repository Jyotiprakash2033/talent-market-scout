
from src.analysis.compensation import (
    analyse_compensation,
    percentile,
)

from src.schemas import (
    JobPosting,
    PostingExtraction,
    SalaryExtraction,
)


def make_posting(
    identifier,
    minimum=None,
    maximum=None,
    period="annual",
    currency="USD",
    estimated=False,
):

    return JobPosting(
        id=identifier,
        title="Data Analyst",
        salary_min=minimum,
        salary_max=maximum,
        salary_period=period,
        currency=currency,
        salary_is_predicted=estimated,
        source="test",
    )


# Test 1: Known salary statistics.
postings = [
    make_posting(str(i), value, value)
    for i, value in enumerate([
        40000,
        50000,
        60000,
        70000,
        80000,
    ])
]

result = analyse_compensation(postings, [])

stats = result.statistics[0]

assert stats.sample_size == 5
assert stats.median == 60000
assert stats.percentile_25 == 50000
assert stats.percentile_75 == 70000

print("PASSED: Median and quartiles")


# Test 2: Mixed salary periods.
mixed = [
    make_posting("1", 50, 50, "hourly"),
    make_posting("2", 5000, 5000, "monthly"),
    make_posting("3", 80000, 80000),
]

result = analyse_compensation(mixed, [])

assert result.statistics[0].median == 80000

assert result.observations[0].annual_midpoint == 104000

assert result.observations[1].annual_midpoint == 60000

print("PASSED: Salary annualisation")


# Test 3: Salary disclosure.
disclosure = [
    make_posting(str(i), 50000, 70000)
    if i < 35
    else make_posting(str(i))
    for i in range(100)
]

result = analyse_compensation(disclosure, [])

assert result.disclosure_rate_pct == 35

assert result.valid_salary_observations == 35

print("PASSED: Salary disclosure rate")


# Test 4: Invalid and incomplete observations.
invalid = [
    make_posting("1", 90000, 50000),
    make_posting("2", -50000, -30000),
    make_posting("3"),
    make_posting("4", None, 90000),
    make_posting(
        "5", 50000, 60000,
        period="unknown",
    ),
    make_posting(
        "6", 50000, 60000,
        currency=None,
    ),
]

result = analyse_compensation(invalid, [])

assert result.valid_salary_observations == 0

assert not result.statistics

print("PASSED: Invalid salary exclusion")


# Test 5: Currency separation.
currencies = [
    make_posting(
        "1", 50000, 60000,
        currency="USD",
    ),
    make_posting(
        "2", 600000, 900000,
        currency="INR",
    ),
]

result = analyse_compensation(currencies, [])

assert len(result.statistics) == 2

assert {
    item.currency
    for item in result.statistics
} == {"USD", "INR"}

print("PASSED: Currency separation")


# Test 6: Estimated and unknown provenance.
estimates = [
    make_posting(
        "1", 50000, 70000,
        estimated=True,
    ),
    make_posting(
        "2", 60000, 80000,
        estimated=None,
    ),
    make_posting(
        "3", 40000, 60000,
        estimated=False,
    ),
]

result = analyse_compensation(estimates, [])

assert result.estimated_salary_observations == 1

assert result.unverified_salary_observations == 1

assert result.statistics[0].sample_size == 1

assert result.statistics[0].median == 50000

print("PASSED: Salary provenance separation")


# Test 7: Prefer extracted compensation.
posting = make_posting(
    "test-1",
    40000,
    60000,
    estimated=True,
)

extraction = PostingExtraction(
    posting_id="test-1",
    salary=SalaryExtraction(
        salary_min=70000,
        salary_max=90000,
        currency="USD",
        salary_period="annual",
        source="description",
        evidence_text="Annual salary USD 70000-90000",
    ),
)

result = analyse_compensation(
    [posting],
    [extraction],
)

assert result.valid_salary_observations == 1

assert result.statistics[0].median == 80000

assert result.disclosure_rate_pct == 100

print("PASSED: Explicit salary prioritisation")


# Test 8: Empty dataset.
result = analyse_compensation([], [])

assert result.disclosure_rate_pct == 0

assert result.valid_salary_observations == 0

assert not result.statistics

print("PASSED: Empty dataset")


# Test 9: Single-value percentile.
assert percentile([60000], 0.25) == 60000

assert percentile([60000], 0.75) == 60000

print("PASSED: Single-value percentiles")


print("\nAll compensation analysis tests passed.")
