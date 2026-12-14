
import json

from unittest.mock import Mock, patch

from src.config import get_settings

from src.nodes.extract import extract_node

from src.schemas import (
    JobPosting,
    PostingExtraction,
    ExtractionBatch,
    SalaryExtraction,
)


def make_posting(
    posting_id: str,
) -> JobPosting:

    return JobPosting(
        id=posting_id,
        title="Data Analyst",
        description=(
            "Python and SQL required. "
            "Salary: INR 50,000–70,000 per month."
        ),
    )


def main():

    postings = [
        make_posting("job-a"),
        make_posting("job-b"),
        make_posting("job-c"),
    ]

    invalid_salary = SalaryExtraction(
        salary_min=50000,
        salary_max=90000,
        currency="INR",
        salary_period="monthly",
        source="description",
        evidence_text=(
            "INR 50,000–70,000 per month"
        ),
    )

    first_response = ExtractionBatch(
        results=[
            PostingExtraction(
                posting_id="job-a",
                technical_skills=[
                    "Python",
                    "SQL",
                    "Python",
                ],
                salary=invalid_salary,
            ),
            PostingExtraction(
                posting_id="job-b",
                technical_skills=["SQL"],
            ),
        ]
    )

    recovery_response = ExtractionBatch(
        results=[
            PostingExtraction(
                posting_id="job-c",
                technical_skills=["Python"],
            )
        ]
    )

    structured = Mock()

    structured.invoke.side_effect = [
        first_response,
        recovery_response,
    ]

    fake_llm = Mock()

    fake_llm.with_structured_output.return_value = (
        structured
    )

    settings = get_settings()

    with patch.object(
        settings,
        "batch_size",
        20,
    ), patch.object(
        settings,
        "llm_max_retries",
        2,
    ), patch(
        "src.nodes.extract.get_llm",
        return_value=fake_llm,
    ):

        output = extract_node(
            {
                "relevant_postings": postings,
            }
        )

    extracted = output["extracted_postings"]

    assert len(extracted) == 3

    assert structured.invoke.call_count == 2

    print("PASSED: Extraction recovers missing posting")

    second_call = (
        structured.invoke.call_args_list[1]
    )

    messages = second_call.args[0]

    payload = json.loads(
        messages[-1][1]
    )

    assert [
        posting["posting_id"]
        for posting in payload["postings"]
    ] == ["job-c"]

    print("PASSED: Only missing posting retried")

    first = extracted[0]

    assert first.posting_id == "job-a"

    assert first.salary is None

    print("PASSED: Invalid salary excluded")

    assert set(first.technical_skills) == {
        "Python",
        "SQL",
    }

    assert len(first.technical_skills) == 2

    print("PASSED: Valid skills preserved and deduplicated")

    assert len(output["warnings"]) > 0

    print("PASSED: Recovery warnings recorded")

    empty = extract_node(
        {"relevant_postings": []}
    )

    assert empty["extracted_postings"] == []

    print("PASSED: Empty extraction handled")

    print(
        "\nAll 6 extraction recovery checks passed."
    )


if __name__ == "__main__":

    main()
