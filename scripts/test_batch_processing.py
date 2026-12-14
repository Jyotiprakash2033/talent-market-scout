
import json

from unittest.mock import patch, MagicMock

from src.config import get_settings

from src.nodes.extract import extract_node
from src.nodes.analyse import analyse_node

from src.schemas import (
    JobPosting,
    PostingExtraction,
    ExtractionBatch,
)

from src.state import create_initial_state


TOTAL_POSTINGS = 225


postings = [
    JobPosting(
        id=f"job-{i}",
        title="Data Analyst",
        company=f"Company {i % 15}",
        description="Python, SQL and PostgreSQL required.",
        salary_min=50000 + i * 100,
        salary_max=70000 + i * 100,
        currency="USD",
        salary_period="annual",
        salary_is_predicted=False,
        source="test",
    )
    for i in range(TOTAL_POSTINGS)
]


def mock_extract(messages):
    """Return deterministic structured model responses."""

    payload = json.loads(messages[-1].content)

    return ExtractionBatch(
        results=[
            PostingExtraction(
                posting_id=posting["posting_id"],
                technical_skills=[
                    "Python",
                    "SQL",
                    "Postgres",
                    "PostgreSQL",
                ],
            )
            for posting in payload["postings"]
        ]
    )


def run_batch_test(batch_size):

    state = create_initial_state(
        "Data Analyst, Bangalore"
    )

    state["relevant_postings"] = postings

    model = MagicMock()

    model.with_structured_output.return_value = model

    model.invoke.side_effect = mock_extract

    settings = get_settings()

    previous_batch_size = settings.batch_size

    try:

        settings.batch_size = batch_size

        with patch(
            "src.nodes.extract.get_llm",
            return_value=model,
        ):

            extraction_result = extract_node(state)

    finally:

        settings.batch_size = previous_batch_size

    assert not extraction_result["errors"]

    assert not extraction_result["warnings"]

    state.update(extraction_result)

    assert len(
        state["extracted_postings"]
    ) == TOTAL_POSTINGS

    expected_calls = (
        TOTAL_POSTINGS + batch_size - 1
    ) // batch_size

    assert model.invoke.call_count == expected_calls

    analysis = analyse_node(state)["market_analysis"]

    print(
        f"PASSED: {TOTAL_POSTINGS} postings, "
        f"batch size {batch_size}, "
        f"{expected_calls} batches"
    )

    return analysis


# Process identical evidence with different batch sizes.
first = run_batch_test(20)

second = run_batch_test(50)


# Verify that batch size does not change statistics.
assert first.skills == second.skills

assert first.compensation == second.compensation

assert first.confidence == second.confidence

assert first.demand.model_dump(
    exclude={"analysis_timestamp"}
) == second.demand.model_dump(
    exclude={"analysis_timestamp"}
)

assert first.skills.analysed_postings == 225

assert first.skills.extraction_coverage_pct == 100

assert first.skills.unique_technical_skills == 3

for skill in first.skills.technical_skills:

    assert skill.posting_count == 225

    assert skill.percentage == 100


print("PASSED: Batch-size-independent aggregation")

print("PASSED: Skill alias deduplication across batches")

print("\nAll batch processing tests passed.")
