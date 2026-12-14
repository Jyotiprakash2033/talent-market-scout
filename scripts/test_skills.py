
from src.analysis.skills import (
    analyse_skills,
    normalize_skill,
)

from src.schemas import (
    JobPosting,
    PostingExtraction,
)


def make_posting(identifier):

    return JobPosting(
        id=identifier,
        title="Data Analyst",
        source="test",
    )


postings = [
    make_posting("A"),
    make_posting("B"),
    make_posting("C"),
]


extractions = [
    PostingExtraction(
        posting_id="A",
        technical_skills=[
            "Python",
            "SQL",
            "PostgreSQL",
        ],
        non_technical_skills=[
            "Communication skills",
        ],
    ),

    PostingExtraction(
        posting_id="B",
        technical_skills=[
            "Python",
            "Postgres",
        ],
        non_technical_skills=[
            "communication",
        ],
    ),

    PostingExtraction(
        posting_id="C",
        technical_skills=[
            "Python",
            "Python",
            "SQL",
        ],
    ),
]


result = analyse_skills(
    postings,
    extractions,
)

print(result.model_dump_json(indent=2))


frequencies = {
    item.skill: item
    for item in result.technical_skills
}


# Test 1: Skill aliases.
assert normalize_skill("Postgres") == "PostgreSQL"

assert normalize_skill("PowerBI") == "Power BI"

assert normalize_skill("JS") == "JavaScript"

print("PASSED: Skill alias normalisation")


# Test 2: Repeated skills within a posting.
assert frequencies["Python"].posting_count == 3

assert frequencies["Python"].percentage == 100

print("PASSED: Per-posting skill deduplication")


# Test 3: Alias aggregation.
assert frequencies["PostgreSQL"].posting_count == 2

assert frequencies["PostgreSQL"].percentage == 66.67

assert "Postgres" not in frequencies

print("PASSED: Canonical skill aggregation")


# Test 4: Evidence identifiers.
assert frequencies["SQL"].evidence_ids == [
    "A", "C"
]

assert frequencies["Python"].evidence_ids == [
    "A", "B", "C"
]

print("PASSED: Evidence traceability")


# Test 5: Non-technical skills.
assert result.non_technical_skills[0].skill == (
    "Communication"
)

assert (
    result.non_technical_skills[0].posting_count
    == 2
)

print("PASSED: Non-technical skill aggregation")


# Test 6: Partial extraction coverage.
partial = analyse_skills(
    postings + [make_posting("D")],
    extractions,
)

assert partial.total_relevant_postings == 4

assert partial.analysed_postings == 3

assert partial.extraction_coverage_pct == 75

assert partial.technical_skills[0].percentage == 100

print("PASSED: Partial extraction coverage")


# Test 7: Unknown and duplicate extraction IDs.
invalid_extractions = extractions + [
    PostingExtraction(
        posting_id="unknown",
        technical_skills=["Unknown Skill"],
    ),
    extractions[0],
]

validated = analyse_skills(
    postings,
    invalid_extractions,
)

assert validated.analysed_postings == 3

assert validated.technical_skills == (
    result.technical_skills
)

print("PASSED: Invalid and duplicate extraction IDs")


# Test 8: Empty dataset.
empty = analyse_skills([], [])

assert empty.analysed_postings == 0

assert empty.extraction_coverage_pct == 0

assert not empty.technical_skills

print("PASSED: Empty dataset")


# Test 9: Preserve distinct technologies.
assert normalize_skill("Java") != normalize_skill(
    "JavaScript"
)

assert normalize_skill("C") != normalize_skill("C++")

assert normalize_skill("SQL") != normalize_skill(
    "PostgreSQL"
)

print("PASSED: Distinct technology preservation")


print("\nAll skill analysis tests passed.")
