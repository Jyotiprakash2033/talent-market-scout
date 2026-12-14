
import json
import math

from datetime import datetime, timezone
from unittest.mock import Mock, patch

from src.config import get_settings
from src.state import create_initial_state

from src.nodes.extract import extract_node
from src.nodes.analyse import analyse_node

from src.schemas import (
    HiringRequest,
    JobPosting,
    PostingExtraction,
    ExtractionBatch,
    SalaryExtraction,
)


TOTAL_POSTINGS = 225


def make_postings():

    postings = []

    now = datetime.now(timezone.utc)

    for index in range(TOTAL_POSTINGS):

        postings.append(
            JobPosting(
                id=f"job-{index:03d}",
                title="Data Analyst",
                company=f"Employer {index % 25}",
                location="Bangalore",
                description=(
                    "Python and SQL required. "
                    "Communication skills required. "
                    "Annual salary: INR 600000-900000."
                ),
                created_at=now,
                source="test",
            )
        )

    return postings


def mock_extraction(messages):
    """Simulate structured LLM extraction."""

    human_message = messages[-1]

    if isinstance(human_message, tuple):

        content = human_message[1]

    elif isinstance(human_message, dict):

        content = human_message["content"]

    elif isinstance(human_message, str):

        content = human_message

    else:

        content = human_message.content

    payload = json.loads(content)

    results = []

    for posting in payload["postings"]:

        posting_id = posting.get(
            "id",
            posting.get("posting_id"),
        )

        assert posting_id is not None

        results.append(
            PostingExtraction(
                posting_id=posting_id,
                technical_skills=[
                    "Python",
                    "SQL",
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
                    evidence_text=(
                        "Annual salary: INR 600000-900000"
                    ),
                ),
            )
        )

    return ExtractionBatch(
        results=results,
    )


def run_batch_test(postings, batch_size):

    settings = get_settings()

    original_batch_size = settings.batch_size

    settings.batch_size = batch_size

    try:

        state = create_initial_state(
            "Data Analyst, Bangalore"
        )

        state["request"] = HiringRequest(
            role="Data Analyst",
            location="Bangalore",
            country_code="in",
        )

        state["postings"] = postings
        state["relevant_postings"] = postings

        structured_model = Mock()

        structured_model.invoke.side_effect = (
            mock_extraction
        )

        mock_model = Mock()

        mock_model.with_structured_output.return_value = (
            structured_model
        )

        with patch(
            "src.nodes.extract.get_llm",
            return_value=mock_model,
        ):

            extraction_result = extract_node(state)

        assert not extraction_result.get("errors", []), (
            extraction_result.get("errors", [])
        )

        assert not extraction_result.get("warnings", []), (
            extraction_result.get("warnings", [])
        )

        extracted = extraction_result[
            "extracted_postings"
        ]

        assert len(extracted) == TOTAL_POSTINGS

        assert {
            item.posting_id
            for item in extracted
        } == {
            posting.id
            for posting in postings
        }

        assert all(
            item.salary is not None
            for item in extracted
        )

        expected_batches = math.ceil(
            TOTAL_POSTINGS / batch_size
        )

        actual_batches = (
            structured_model.invoke.call_count
        )

        assert actual_batches == expected_batches, (
            f"Expected {expected_batches} batches, "
            f"received {actual_batches}"
        )

        state["extracted_postings"] = extracted

        analysis_result = analyse_node(state)

        analysis = analysis_result[
            "market_analysis"
        ]

        assert analysis.demand.total_relevant_postings == (
            TOTAL_POSTINGS
        )

        assert analysis.skills.analysed_postings == (
            TOTAL_POSTINGS
        )

        assert analysis.skills.extraction_coverage_pct == (
            100.0
        )

        assert (
            analysis.compensation.valid_salary_observations
            == TOTAL_POSTINGS
        )

        print(
            f"PASSED: {TOTAL_POSTINGS} postings "
            f"with batch size {batch_size} "
            f"using {actual_batches} model calls"
        )

        return analysis

    finally:

        settings.batch_size = original_batch_size


def main():

    postings = make_postings()

    first = run_batch_test(
        postings,
        batch_size=20,
    )

    second = run_batch_test(
        postings,
        batch_size=50,
    )

    # Demand results must be independent of batch size.
    assert first.demand.model_dump(
        exclude={"analysis_timestamp"}
    ) == second.demand.model_dump(
        exclude={"analysis_timestamp"}
    )

    print("PASSED: Demand aggregation independent of batch size")

    # Compensation must aggregate all observations,
    # not averages of individual batch statistics.
    assert first.compensation == second.compensation

    statistics = first.compensation.statistics[0]

    assert statistics.sample_size == TOTAL_POSTINGS

    assert statistics.median == 750000

    assert statistics.percentile_25 == 750000

    assert statistics.percentile_75 == 750000

    print("PASSED: Compensation aggregation independent of batch size")

    # Skill frequencies and evidence must remain identical.
    assert first.skills == second.skills

    technical = {
        item.skill: item
        for item in first.skills.technical_skills
    }

    assert technical["Python"].posting_count == (
        TOTAL_POSTINGS
    )

    assert technical["SQL"].percentage == 100.0

    assert len(
        technical["Python"].evidence_ids
    ) == TOTAL_POSTINGS

    print("PASSED: Skill aggregation independent of batch size")

    assert first.confidence == second.confidence

    print("PASSED: Confidence independent of batch size")

    print("\nAll 6 batch processing checks passed.")


if __name__ == "__main__":

    main()
