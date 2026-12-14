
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


def frequency_map(frequencies):

    return {
        item.skill: item
        for item in frequencies
    }


def main():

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
                "Data Visualization",
                "Excel",
                "Advanced Excel",
                "Communication",
            ],
            non_technical_skills=[
                "collaboration",
            ],
        ),
        PostingExtraction(
            posting_id="B",
            technical_skills=[
                "Python3",
                "Microsoft Excel",
                "PowerBI",
            ],
            non_technical_skills=[
                "Data Visualisation",
                "Communication skills",
                "Collaboration",
            ],
        ),
        PostingExtraction(
            posting_id="C",
            technical_skills=[
                "python",
                "Data Visualisation",
                "Power BI",
                "SQL",
                "PostgreSQL",
            ],
            non_technical_skills=[
                "Data Visualization",
                "PowerBI",
                "COLLABORATION",
            ],
        ),
    ]

    result = analyse_skills(
        postings,
        extractions,
    )

    technical = frequency_map(
        result.technical_skills
    )

    non_technical = frequency_map(
        result.non_technical_skills
    )

    # Test 1: Canonical spelling variants.

    assert normalize_skill(
        "Data Visualisation"
    ) == "Data Visualization"

    assert normalize_skill(
        "Google Big Query"
    ) == "BigQuery"

    print("PASSED: Expanded canonical aliases")

    # Test 2: Global cross-category deduplication.

    assert "Data Visualization" in technical

    assert "Data Visualization" not in non_technical

    assert technical[
        "Data Visualization"
    ].posting_count == 3

    print("PASSED: Global cross-category deduplication")

    # Test 3: Unique supporting evidence.

    assert technical[
        "Data Visualization"
    ].evidence_ids == [
        "A", "B", "C"
    ]

    assert technical[
        "Data Visualization"
    ].percentage == 100.0

    print("PASSED: Cross-category evidence union")

    # Test 4: Correct technical classification.

    assert "Power BI" in technical

    assert "Power BI" not in non_technical

    assert technical[
        "Power BI"
    ].posting_count == 2

    print("PASSED: Known technical classification")

    # Test 5: Correct non-technical classification.

    assert "Communication" not in technical

    assert non_technical[
        "Communication"
    ].posting_count == 2

    assert non_technical[
        "Communication"
    ].evidence_ids == ["A", "B"]

    print("PASSED: Known non-technical classification")

    # Test 6: Consistent capitalization.

    assert non_technical[
        "Collaboration"
    ].posting_count == 3

    assert "collaboration" not in non_technical

    print("PASSED: Consistent skill capitalization")

    # Test 7: Preserve specific skill distinctions.

    assert technical[
        "Microsoft Excel"
    ].posting_count == 2

    assert technical[
        "Advanced Excel"
    ].posting_count == 1

    assert "SQL" in technical

    assert "PostgreSQL" in technical

    print("PASSED: Distinct competencies preserved")

    # Test 8: Alias deduplication.

    assert technical[
        "Python"
    ].posting_count == 3

    assert "Python3" not in technical

    print("PASSED: Alias frequency aggregation")

    # Test 9: Categories must not overlap.

    assert not (
        set(technical) & set(non_technical)
    )

    print("PASSED: Mutually exclusive skill categories")

    # Test 10: Unknown skill classification.

    unknown = analyse_skills(
        postings,
        [
            PostingExtraction(
                posting_id="A",
                technical_skills=[
                    "Custom Analysis Method"
                ],
            ),
            PostingExtraction(
                posting_id="B",
                non_technical_skills=[
                    "Custom Analysis Method"
                ],
            ),
            PostingExtraction(
                posting_id="C",
                non_technical_skills=[
                    "custom analysis method"
                ],
            ),
        ],
    )

    assert unknown.technical_skills == []

    assert len(
        unknown.non_technical_skills
    ) == 1

    assert unknown.non_technical_skills[
        0
    ].posting_count == 3

    print("PASSED: Unknown skill majority classification")

    # Test 11: Deterministic tie resolution.

    tied = analyse_skills(
        postings,
        [
            PostingExtraction(
                posting_id="A",
                technical_skills=[
                    "Custom Skill"
                ],
            ),
            PostingExtraction(
                posting_id="B",
                non_technical_skills=[
                    "Custom Skill"
                ],
            ),
        ],
    )

    assert len(tied.technical_skills) == 1

    assert tied.non_technical_skills == []

    assert tied.technical_skills[
        0
    ].posting_count == 2

    print("PASSED: Deterministic category tie resolution")

    # Test 12: Result ordering remains stable.

    reversed_result = analyse_skills(
        list(reversed(postings)),
        list(reversed(extractions)),
    )

    assert reversed_result == result

    print("PASSED: Deterministic aggregation ordering")

    # Test 13: Evidence remains within valid limits.

    for skill in (
        result.technical_skills
        + result.non_technical_skills
    ):

        assert skill.posting_count == len(
            set(skill.evidence_ids)
        )

        assert skill.posting_count <= (
            result.analysed_postings
        )

        assert 0 <= skill.percentage <= 100

    print("PASSED: Skill evidence and frequency integrity")

    # Test 14: Classification conflicts disclosed.

    assert any(
        "both technical and" in limitation
        for limitation in result.limitations
    )

    print("PASSED: Classification resolution disclosed")

    print(
        "\nAll 14 skill normalization checks passed."
    )


if __name__ == "__main__":

    main()
