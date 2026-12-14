
from pydantic import ValidationError

from src.schemas import (
    SalaryExtraction,
    PostingExtraction,
    ExtractionBatch,
)


# Test 1: Complete extraction
posting = PostingExtraction(
    posting_id="test-1",
    technical_skills=[
        "Python",
        "SQL",
        "Power BI",
    ],
    non_technical_skills=[
        "Communication",
    ],
    salary=SalaryExtraction(
        salary_min=600000,
        salary_max=900000,
        currency="INR",
        salary_period="annual",
        source="description",
        evidence_text="Annual salary: INR 600000-900000",
    ),
)

assert posting.salary.salary_min == 600000

print("PASSED: Complete extraction")


# Test 2: Missing salary
missing_salary = PostingExtraction(
    posting_id="test-2",
    technical_skills=["Python"],
)

assert missing_salary.salary is None

print("PASSED: Missing salary")


# Test 3: Single salary bound
single_bound = SalaryExtraction(
    salary_max=1200000,
    currency="INR",
    salary_period="annual",
    source="description",
    evidence_text="Salary up to INR 1200000 annually",
)

assert single_bound.salary_min is None
assert single_bound.salary_max == 1200000

print("PASSED: Single salary bound")


# Test 4: Invalid negative salary
try:
    SalaryExtraction(
        salary_min=-50000,
        source="description",
        evidence_text="Invalid salary",
    )

except ValidationError:
    print("PASSED: Negative salary rejected")

else:
    raise AssertionError(
        "Negative salary was accepted"
    )


# Test 5: Batch serialisation
batch = ExtractionBatch(
    results=[
        posting,
        missing_salary,
    ]
)

restored = ExtractionBatch.model_validate_json(
    batch.model_dump_json()
)

assert restored == batch

print("PASSED: Batch serialisation")


print("\nExample extraction:")
print(posting.model_dump_json(indent=2))

print("\nAll extraction schema tests passed.")
