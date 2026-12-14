
from datetime import datetime, timedelta, timezone

from src.analysis.demand import analyse_demand
from src.schemas import JobPosting


now = datetime(
    2026, 12, 14,
    tzinfo=timezone.utc,
)


def make_posting(
    identifier,
    title,
    company,
    age=None,
):

    return JobPosting(
        id=identifier,
        title=title,
        company=company,
        created_at=(
            now - timedelta(days=age)
            if age is not None
            else None
        ),
        source="test",
    )


postings = [
    make_posting(
        "1", "Data Analyst", "Company A", 2
    ),
    make_posting(
        "2", "Data Analyst", "company a", 5
    ),
    make_posting(
        "3", "BI Analyst", "Company B", 10
    ),
    make_posting(
        "4", "Data Analyst", "Company C", 20
    ),
    make_posting(
        "5", "Reporting Analyst", "Company B", 45
    ),
    make_posting(
        "6", "Data Analyst", None
    ),
]


result = analyse_demand(postings, now=now)

print(result.model_dump_json(indent=2))


# Test 1: Total postings.
assert result.total_relevant_postings == 6

print("PASSED: Total posting count")


# Test 2: Employer normalization.
assert result.unique_employers == 3

assert result.top_employers[0].posting_count == 2

print("PASSED: Employer aggregation")


# Test 3: Recency.
assert result.postings_last_7_days == 2

assert result.postings_last_30_days == 4

print("PASSED: Posting recency")


# Test 4: Employer coverage.
assert result.postings_with_employer == 5

assert result.employer_coverage_pct == 83.33

print("PASSED: Employer coverage")


# Test 5: Posting date coverage.
assert result.postings_with_date == 5

assert result.posting_date_coverage_pct == 83.33

print("PASSED: Posting date coverage")


# Test 6: Common titles.
assert result.common_titles[0].title == "Data Analyst"

assert result.common_titles[0].posting_count == 4

print("PASSED: Title aggregation")


# Test 7: Empty dataset.
empty = analyse_demand([], now=now)

assert empty.total_relevant_postings == 0
assert empty.unique_employers == 0
assert empty.employer_coverage_pct == 0
assert empty.posting_date_coverage_pct == 0

print("PASSED: Empty dataset")


# Test 8: Invalid future posting date.
future_posting = make_posting(
    "future",
    "Data Analyst",
    "Company A",
    -1,
)

future = analyse_demand(
    [future_posting],
    now=now,
)

assert future.postings_with_date == 0
assert future.postings_last_7_days == 0
assert future.postings_last_30_days == 0

print("PASSED: Future date exclusion")


print("\nAll demand analysis tests passed.")
