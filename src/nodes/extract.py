
import json
import math

from langchain_core.messages import HumanMessage, SystemMessage

from src.config import get_settings
from src.llm import get_llm
from src.prompts.extract import EXTRACTION_SYSTEM_PROMPT
from src.schemas import (
    ExtractionBatch,
    JobPosting,
    PostingExtraction,
    SalaryExtraction,
)
from src.state import AgentState
from src.utils.salary_validation import validate_salary_values
from src.utils.structured_recovery import recover_batch


MAX_DESCRIPTION_LENGTH = 12000


def normalize_evidence(text: str) -> str:
    """Normalize whitespace for evidence comparison."""

    return " ".join(text.casefold().split())



def validate_salary_evidence(
    salary: SalaryExtraction,
    posting: JobPosting,
) -> bool:

    if salary.salary_min is None and salary.salary_max is None:
        return False

    for amount in (
        salary.salary_min,
        salary.salary_max,
    ):

        if amount is not None:

            if not math.isfinite(amount) or amount <= 0:
                return False

    if (
        salary.salary_min is not None
        and salary.salary_max is not None
        and salary.salary_min > salary.salary_max
    ):

        return False

    if salary.source == "title":

        source_text = posting.title

    elif salary.source == "description":

        source_text = (
            posting.description[:MAX_DESCRIPTION_LENGTH]
        )

    else:

        return False

    evidence = normalize_evidence(
        salary.evidence_text
    )

    normalized_source = normalize_evidence(
        source_text
    )

    # Stage 1: Verify that the quotation exists.
    if not evidence or evidence not in normalized_source:
        return False

    # Stage 2: Verify the extracted salary fields.
    return validate_salary_values(
        evidence_text=salary.evidence_text,
        salary_min=salary.salary_min,
        salary_max=salary.salary_max,
        currency=salary.currency,
        salary_period=salary.salary_period,
    )



def clean_skills(skills: list[str]) -> list[str]:
    """Remove empty and repeated skill names."""

    cleaned = []
    seen = set()

    for skill in skills:

        skill = " ".join(skill.split())

        if not skill:
            continue

        key = skill.casefold()

        if key not in seen:
            seen.add(key)
            cleaned.append(skill)

    return cleaned



def extract_node(
    state: AgentState,
) -> dict:

    settings = get_settings()

    postings = state.get(
        "relevant_postings",
        [],
    )

    extracted: list[PostingExtraction] = []

    warnings: list[str] = []

    if not postings:

        return {
            "extracted_postings": [],
            "warnings": [
                "No relevant postings available for extraction."
            ],
        }

    structured_llm = (
        get_llm().with_structured_output(
            ExtractionBatch
        )
    )

    posting_map = {
        posting.id: posting
        for posting in postings
    }

    def invoke_batch(
        batch: list[JobPosting],
    ) -> list[PostingExtraction]:

        payload = [
            {
                "posting_id": posting.id,
                "title": posting.title,
                "description": (
                    posting.description[
                        :MAX_DESCRIPTION_LENGTH
                    ]
                ),
            }
            for posting in batch
        ]

        response = structured_llm.invoke(
            [
                (
                    "system",
                    EXTRACTION_SYSTEM_PROMPT,
                ),
                (
                    "human",
                    json.dumps(
                        {"postings": payload},
                        ensure_ascii=False,
                    ),
                ),
            ]
        )

        validated = (
            ExtractionBatch.model_validate(
                response
            )
        )

        return validated.results

    for start in range(
        0,
        len(postings),
        settings.batch_size,
    ):

        batch = postings[
            start:start + settings.batch_size
        ]

        batch_number = (
            start // settings.batch_size
        ) + 1

        recovery = recover_batch(
            items=batch,
            invoke=invoke_batch,
            input_id=lambda posting: posting.id,
            result_id=lambda result: result.posting_id,
            max_retries=settings.llm_max_retries,
        )

        warnings.extend(
            f"Extraction batch {batch_number}: {warning}"
            for warning in recovery.warnings
        )

        for result in recovery.results:

            posting = posting_map[
                result.posting_id
            ]

            salary = result.salary

            if salary is not None:

                if not validate_salary_evidence(
                    salary,
                    posting,
                ):

                    warnings.append(
                        "Rejected invalid salary evidence "
                        f"for posting {posting.id}."
                    )

                    salary = None

            technical_skills = clean_skills(
                result.technical_skills
            )

            non_technical_skills = clean_skills(
                result.non_technical_skills
            )

            extracted.append(
                result.model_copy(
                    update={
                        "technical_skills":
                            technical_skills,
                        "non_technical_skills":
                            non_technical_skills,
                        "salary": salary,
                    }
                )
            )

    if len(extracted) < len(postings):

        warnings.append(
            f"Extraction completed for "
            f"{len(extracted)} of "
            f"{len(postings)} relevant postings."
        )

    return {
        "extracted_postings": extracted,
        "warnings": warnings,
    }
