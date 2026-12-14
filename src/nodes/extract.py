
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


MAX_DESCRIPTION_LENGTH = 12000


def normalize_evidence(text: str) -> str:
    """Normalize whitespace for evidence comparison."""

    return " ".join(text.casefold().split())


def validate_salary_evidence(
    salary: SalaryExtraction,
    posting: JobPosting,
) -> bool:
    """Check basic validity and source-text grounding."""

    if salary.salary_min is None and salary.salary_max is None:
        return False

    values = [
        value
        for value in [
            salary.salary_min,
            salary.salary_max,
        ]
        if value is not None
    ]

    if any(
        not math.isfinite(value) or value <= 0
        for value in values
    ):
        return False

    if (
        salary.salary_min is not None
        and salary.salary_max is not None
        and salary.salary_min > salary.salary_max
    ):
        return False

    if salary.source == "title":
        source_text = posting.title

    else:
        source_text = posting.description[
            :MAX_DESCRIPTION_LENGTH
        ]

    evidence = normalize_evidence(
        salary.evidence_text
    )

    if not evidence:
        return False

    return evidence in normalize_evidence(source_text)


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


def extract_node(state: AgentState) -> dict:
    """Extract market information from relevant postings."""

    settings = get_settings()

    postings = state.get("relevant_postings", [])

    extracted = []
    warnings = []
    errors = []

    if not postings:
        return {
            "extracted_postings": [],
            "warnings": [
                "No relevant postings available for extraction."
            ],
            "status": "processing",
        }

    model = get_llm().with_structured_output(
        ExtractionBatch
    )

    batch_size = settings.batch_size

    for start in range(0, len(postings), batch_size):

        batch = postings[start:start + batch_size]

        batch_number = start // batch_size + 1

        context = {
            "postings": [
                {
                    "posting_id": job.id,
                    "title": job.title,
                    "description": job.description[
                        :MAX_DESCRIPTION_LENGTH
                    ],
                }
                for job in batch
            ]
        }

        try:
            result = model.invoke([
                SystemMessage(
                    content=EXTRACTION_SYSTEM_PROMPT
                ),
                HumanMessage(
                    content=json.dumps(
                        context,
                        ensure_ascii=False,
                    )
                ),
            ])

            if not isinstance(result, ExtractionBatch):
                raise ValueError(
                    "Invalid structured extraction response"
                )

        except Exception as error:

            errors.append(
                f"Extraction batch {batch_number} failed: "
                f"{type(error).__name__}"
            )

            continue

        valid_postings = {
            job.id: job
            for job in batch
        }

        seen_ids = set()

        for item in result.results:

            posting_id = item.posting_id

            if posting_id not in valid_postings:

                warnings.append(
                    "Unknown posting ID returned "
                    "by extraction model."
                )

                continue

            if posting_id in seen_ids:

                warnings.append(
                    "Duplicate posting extraction ignored."
                )

                continue

            seen_ids.add(posting_id)

            posting = valid_postings[posting_id]

            salary = item.salary

            if salary is not None:

                if not validate_salary_evidence(
                    salary,
                    posting,
                ):
                    warnings.append(
                        f"Invalid salary evidence rejected "
                        f"for {posting_id}."
                    )

                    salary = None

            extracted.append(
                PostingExtraction(
                    posting_id=posting_id,
                    technical_skills=clean_skills(
                        item.technical_skills
                    ),
                    non_technical_skills=clean_skills(
                        item.non_technical_skills
                    ),
                    salary=salary,
                )
            )

        missing_ids = (
            set(valid_postings) - seen_ids
        )

        if missing_ids:

            warnings.append(
                f"Batch {batch_number}: "
                f"{len(missing_ids)} postings "
                f"missing extraction results."
            )

    if len(extracted) < len(postings):

        warnings.append(
            f"Extraction coverage: {len(extracted)} "
            f"of {len(postings)} relevant postings."
        )

    return {
        "extracted_postings": extracted,
        "warnings": warnings,
        "errors": errors,
        "status": "processing",
    }
