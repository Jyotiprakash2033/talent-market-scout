
from src.nodes.extract import (
    extract_node,
    validate_salary_evidence,
)
from src.schemas import (
    JobPosting,
    SalaryExtraction,
)
from src.state import create_initial_state


state = create_initial_state(
    "Data Analyst, Bangalore"
)

state["relevant_postings"] = [
    JobPosting(
        id="test-1",
        title="Data Analyst",
        description=(
            "Required skills: Python, SQL and Power BI. "
            "Strong communication skills are required. "
            "Annual salary: INR 600000-900000."
        ),
        source="test",
    ),
    JobPosting(
        id="test-2",
        title="Data Analyst",
        description=(
            "Experience with PostgreSQL and Python. "
            "Python experience is essential. "
            "Salary based on experience."
        ),
        source="test",
    ),
    JobPosting(
        id="test-3",
        title="Data Analyst",
        description=(
            "SQL and Tableau experience required. "
            "Hourly compensation: USD 50 per hour."
        ),
        source="test",
    ),
    JobPosting(
        id="test-4",
        title="Data Analyst",
        description=(
            "Experience managing projects with a "
            "USD 1000000 project budget. "
            "Required skills: Excel and communication. "
            "Compensation is not disclosed."
        ),
        source="test",
    ),
]


result = extract_node(state)

extracted = {
    item.posting_id: item
    for item in result["extracted_postings"]
}

print("\nExpected extractions: 4")
print("Actual extractions:", len(extracted))
print("Extracted IDs:", list(extracted.keys()))
print("Warnings:", result.get("warnings", []))
print("Errors:", result.get("errors", []))

for item in extracted.values():
    print(item.model_dump_json(indent=2))

assert len(extracted) == 4, (
    f"Expected 4 extractions, received {len(extracted)}"
)

for item in extracted.values():
    print("\n" + item.model_dump_json(indent=2))


# Test 1: Annual compensation.
first = extracted["test-1"]

assert first.salary is not None
assert first.salary.salary_min == 600000
assert first.salary.salary_max == 900000
assert first.salary.currency == "INR"
assert first.salary.salary_period == "annual"

assert {"python", "sql", "power bi"}.issubset({
    skill.casefold()
    for skill in first.technical_skills
})

print("\nPASSED: Annual salary and skills")


# Test 2: Missing compensation and repeated skills.
second = extracted["test-2"]

assert second.salary is None

skills = [
    skill.casefold()
    for skill in second.technical_skills
]

assert skills.count("python") == 1

print("PASSED: Missing salary and duplicate skills")


# Test 3: Hourly compensation.
third = extracted["test-3"]

assert third.salary is not None
assert third.salary.salary_min == 50
assert third.salary.salary_max == 50
assert third.salary.currency == "USD"
assert third.salary.salary_period == "hourly"

print("PASSED: Hourly salary")


# Test 4: Unrelated monetary information.
assert extracted["test-4"].salary is None

print("PASSED: Project budget excluded")


# Test 5: Fabricated evidence.
fabricated_salary = SalaryExtraction(
    salary_min=2000000,
    salary_max=3000000,
    currency="INR",
    salary_period="annual",
    source="description",
    evidence_text="Annual salary: INR 2000000-3000000",
)

assert not validate_salary_evidence(
    fabricated_salary,
    state["relevant_postings"][0],
)

print("PASSED: Fabricated evidence rejected")


# Test 6: Reversed salary range.
reversed_salary = SalaryExtraction(
    salary_min=900000,
    salary_max=600000,
    currency="INR",
    salary_period="annual",
    source="description",
    evidence_text="Annual salary: INR 600000-900000.",
)

assert not validate_salary_evidence(
    reversed_salary,
    state["relevant_postings"][0],
)

print("PASSED: Reversed salary range rejected")


print("\nWarnings:", result["warnings"])
print("Errors:", result["errors"])

assert not result["errors"]

print("\nAll extraction tests passed.")
