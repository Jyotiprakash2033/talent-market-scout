
from src.schemas import (
    JobPosting,
    SalaryExtraction,
)

from src.utils.salary_validation import (
    ParsedSalary,
    parse_salary_evidence,
    validate_salary_values,
)

from src.nodes.extract import (
    validate_salary_evidence,
)


def main():

    valid_cases = [
        (
            "INR 50,000–70,000 per month",
            ParsedSalary(
                50000, 70000, "INR", "monthly"
            ),
        ),
        (
            "₹5,00,000–₹8,00,000 per year",
            ParsedSalary(
                500000, 800000, "INR", "annual"
            ),
        ),
        (
            "6–10 LPA",
            ParsedSalary(
                600000, 1000000, "INR", "annual"
            ),
        ),
        (
            "USD 100k–150k per year",
            ParsedSalary(
                100000, 150000, "USD", "annual"
            ),
        ),
        (
            "GBP 30 per hour",
            ParsedSalary(
                30, 30, "GBP", "hourly"
            ),
        ),
        (
            "Up to INR 800,000 annually",
            ParsedSalary(
                None, 800000, "INR", "annual"
            ),
        ),
        (
            "From INR 600,000 annually",
            ParsedSalary(
                600000, None, "INR", "annual"
            ),
        ),
        (
            "USD 120k annually",
            ParsedSalary(
                120000, 120000, "USD", "annual"
            ),
        ),
    ]

    for text, expected in valid_cases:

        actual = parse_salary_evidence(text)

        assert actual == expected, (
            f"Failed to parse {text}: {actual}"
        )

        print(f"PASSED: {text}")

    invalid_cases = [
        "Competitive salary",
        "3–5 years of experience",
        "$100k per year",
        "INR 50000",
        "50,000 per month",
        "USD 150k–100k per year",
        "USD 100k–EUR 150k annually",
        "6–10 LPA monthly",
        "INR 0 per month",
        "Annual salary INR 50000 monthly",
        "Bonus: INR 50000 per year",
    ]

    for text in invalid_cases:

        assert parse_salary_evidence(text) is None, (
            f"Incorrectly accepted: {text}"
        )

        print(f"PASSED: Rejected {text}")

    evidence = "INR 50,000–70,000 per month"

    assert validate_salary_values(
        evidence,
        50000,
        70000,
        "INR",
        "monthly",
    )

    print("PASSED: Correct extracted values")

    assert not validate_salary_values(
        evidence,
        50000,
        90000,
        "INR",
        "monthly",
    )

    print("PASSED: Incorrect maximum rejected")

    assert not validate_salary_values(
        evidence,
        50000,
        70000,
        "USD",
        "monthly",
    )

    print("PASSED: Incorrect currency rejected")

    assert not validate_salary_values(
        evidence,
        50000,
        70000,
        "INR",
        "annual",
    )

    print("PASSED: Incorrect period rejected")

    assert not validate_salary_values(
        evidence,
        600000,
        840000,
        "INR",
        "annual",
    )

    print("PASSED: Premature annualisation rejected")

    assert not validate_salary_values(
        "Up to INR 800,000 annually",
        800000,
        800000,
        "INR",
        "annual",
    )

    print("PASSED: Invented salary bound rejected")

    posting = JobPosting(
        id="salary-validation-001",
        title="Data Analyst",
        description=(
            "Python and SQL required. "
            "Salary: INR 50,000–70,000 per month."
        ),
    )

    extraction = SalaryExtraction(
        salary_min=50000,
        salary_max=70000,
        currency="INR",
        salary_period="monthly",
        source="description",
        evidence_text=evidence,
    )

    assert validate_salary_evidence(
        extraction,
        posting,
    )

    print("PASSED: Valid grounded salary evidence")

    wrong_amount = extraction.model_copy(
        update={"salary_max": 90000}
    )

    assert not validate_salary_evidence(
        wrong_amount,
        posting,
    )

    print("PASSED: Quotation alone cannot validate false amount")

    fabricated_evidence = extraction.model_copy(
        update={
            "evidence_text":
                "INR 50,000–70,000 per year",
            "salary_period": "annual",
        }
    )

    assert not validate_salary_evidence(
        fabricated_evidence,
        posting,
    )

    print("PASSED: Fabricated quotation rejected")

    wrong_source = extraction.model_copy(
        update={"source": "title"}
    )

    assert not validate_salary_evidence(
        wrong_source,
        posting,
    )

    print("PASSED: Incorrect evidence source rejected")

    print("\nAll 29 salary validation checks passed.")


if __name__ == "__main__":
    main()
