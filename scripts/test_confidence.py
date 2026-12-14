
from src.analysis.confidence import (
    assess_confidence,
    analyse_confidence,
    assess_individual_skill,
)

from src.analysis.demand import analyse_demand
from src.analysis.compensation import analyse_compensation
from src.analysis.skills import analyse_skills

from src.schemas import (
    JobPosting,
    PostingExtraction,
    SkillFrequency,
)

from datetime import datetime, timezone


def evaluate(count, coverage):

    return assess_confidence(
        evidence_count=count,
        coverage_pct=coverage,
        high_count=50,
        medium_count=15,
        high_coverage=80,
        medium_coverage=50,
        context="Controlled test",
    )


# Test 1: High confidence.
assert evaluate(80, 90).level == "High"

print("PASSED: High confidence")


# Test 2: Medium confidence.
assert evaluate(25, 70).level == "Medium"

print("PASSED: Medium confidence")


# Test 3: Insufficient evidence.
assert evaluate(5, 100).level == "Low"

print("PASSED: Small sample confidence")


# Test 4: Low coverage despite large sample.
assert evaluate(100, 20).level == "Low"

print("PASSED: Low coverage confidence")


# Test 5: Threshold boundaries.
assert evaluate(50, 80).level == "High"
assert evaluate(15, 50).level == "Medium"

print("PASSED: Confidence threshold boundaries")


# Test 6: Individual skill confidence.
skill = SkillFrequency(
    skill="Python",
    posting_count=25,
    percentage=50,
)

assessment = assess_individual_skill(skill, 95)

assert assessment.level == "High"

print("PASSED: Individual skill confidence")


# Test 7: Empty dataset.
empty = analyse_confidence(
    demand=analyse_demand([]),
    compensation=analyse_compensation([], []),
    skills=analyse_skills([], []),
)

assert empty.demand.level == "Low"
assert empty.skills.level == "Low"
assert empty.overall.level == "Low"
assert not empty.compensation

print("PASSED: Empty evidence confidence")


# Test 8: Strong evidence across all categories.
now = datetime.now(timezone.utc)

postings = [
    JobPosting(
        id=str(i),
        title="Data Analyst",
        company=f"Company {i % 10}",
        created_at=now,
        salary_min=50000,
        salary_max=70000,
        currency="USD",
        salary_period="annual",
        salary_is_predicted=False,
        source="test",
    )
    for i in range(60)
]

extractions = [
    PostingExtraction(
        posting_id=str(i),
        technical_skills=["Python", "SQL"],
    )
    for i in range(60)
]

result = analyse_confidence(
    demand=analyse_demand(postings, now=now),
    compensation=analyse_compensation(postings, []),
    skills=analyse_skills(postings, extractions),
)

assert result.demand.level == "High"
assert result.skills.level == "High"
assert result.compensation[0].assessment.level == "High"
assert result.overall.level == "High"

print("PASSED: Combined high confidence")


# Test 9: Missing compensation.
no_salary = [
    job.model_copy(
        update={
            "salary_min": None,
            "salary_max": None,
        }
    )
    for job in postings
]

result = analyse_confidence(
    demand=analyse_demand(no_salary, now=now),
    compensation=analyse_compensation(no_salary, []),
    skills=analyse_skills(no_salary, extractions),
)

assert result.demand.level == "High"
assert result.skills.level == "High"
assert result.overall.level == "Low"

print("PASSED: Missing compensation limitation")


print("\nAll confidence analysis tests passed.")
